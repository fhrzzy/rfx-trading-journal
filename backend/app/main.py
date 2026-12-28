"""RFX MT5 ingestion API. This service never places or modifies broker trades."""
from __future__ import annotations
import json, os, secrets, sqlite3
from pathlib import Path
from typing import Any
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="RFX Trading Journal API", version="0.2.0",
              description="Authenticated ingestion API for the RFX MT5 VPS connector.")

def database_path() -> str:
    url = os.getenv("RFX_DATABASE_URL", "sqlite:///./rfx_trading_journal.db")
    if not url.startswith("sqlite:///"):
        raise RuntimeError("This scaffold currently supports SQLite URLs only.")
    path = url.removeprefix("sqlite:///")
    if path == ":memory:": return path
    target = Path(path)
    if not target.is_absolute():
        target = Path(__file__).resolve().parents[1] / target
    target.parent.mkdir(parents=True, exist_ok=True)
    return str(target)

DB_PATH = database_path()
def connect() -> sqlite3.Connection:
    db = sqlite3.connect(DB_PATH, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db

def init_db() -> None:
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS deals (
          account_id TEXT NOT NULL, ticket TEXT NOT NULL, position_id TEXT,
          payload_json TEXT NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          PRIMARY KEY(account_id,ticket));
        CREATE TABLE IF NOT EXISTS orders (
          account_id TEXT NOT NULL, ticket TEXT NOT NULL, payload_json TEXT NOT NULL,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(account_id,ticket));
        CREATE TABLE IF NOT EXISTS positions (
          account_id TEXT NOT NULL, ticket TEXT NOT NULL, payload_json TEXT NOT NULL,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(account_id,ticket));
        CREATE TABLE IF NOT EXISTS account_snapshots (
          account_id TEXT PRIMARY KEY, payload_json TEXT NOT NULL,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX IF NOT EXISTS idx_deals_position ON deals(account_id,position_id);
        """)

@app.on_event("startup")
def startup() -> None: init_db()

class SyncBatch(BaseModel):
    deals: list[dict[str, Any]] = Field(default_factory=list, max_length=5000)
    orders: list[dict[str, Any]] = Field(default_factory=list, max_length=2000)
    positions: list[dict[str, Any]] = Field(default_factory=list, max_length=2000)
    account: dict[str, Any] | None = None
    history_cursor: str | None = Field(default=None, max_length=128)

    @field_validator("deals")
    @classmethod
    def check_deals(cls, rows):
        if any(row.get("ticket") is None for row in rows):
            raise ValueError("Every deal requires a ticket.")
        return rows

    @field_validator("orders", "positions")
    @classmethod
    def check_tickets(cls, rows):
        if any(row.get("ticket") is None for row in rows):
            raise ValueError("Every order/position requires a ticket.")
        return rows

def verify_connector(account_id: str, authorization: str | None = Header(default=None)) -> None:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Bearer token required")
    supplied = authorization[7:]
    configured = {}
    for item in os.getenv("RFX_CONNECTOR_TOKENS", "").split(","):
        if "=" in item:
            key, value = item.split("=", 1)
            configured[key.strip()] = value.strip()
    fallback = os.getenv("RFX_CONNECTOR_TOKEN", "")
    expected = configured.get(account_id, fallback if not configured else "")
    if not expected or not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=403, detail="Invalid connector credentials")

@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "rfx-trading-journal-api"}

@app.post("/v1/sync/{account_id}", tags=["sync"])
def sync_account(account_id: str, batch: SyncBatch,
                 _: None = Depends(verify_connector)) -> dict[str, Any]:
    if not account_id or len(account_id) > 128:
        raise HTTPException(status_code=400, detail="Invalid account_id")

    def save_rows(db, table, rows, include_position=False):
        for row in rows:
            ticket = str(row["ticket"])
            payload = json.dumps(row, separators=(",", ":"), allow_nan=False)
            if include_position:
                db.execute(f"""INSERT INTO {table}(account_id,ticket,position_id,payload_json)
                VALUES(?,?,?,?) ON CONFLICT(account_id,ticket) DO UPDATE SET
                position_id=excluded.position_id,payload_json=excluded.payload_json,
                updated_at=CURRENT_TIMESTAMP""",
                (account_id,ticket,str(row.get("position_id","")),payload))
            else:
                db.execute(f"""INSERT INTO {table}(account_id,ticket,payload_json)
                VALUES(?,?,?) ON CONFLICT(account_id,ticket) DO UPDATE SET
                payload_json=excluded.payload_json,updated_at=CURRENT_TIMESTAMP""",
                (account_id,ticket,payload))
    try:
        with connect() as db:
            save_rows(db,"deals",batch.deals,True)
            save_rows(db,"orders",batch.orders)
            db.execute("DELETE FROM positions WHERE account_id=?",(account_id,))
            save_rows(db,"positions",batch.positions)
            if batch.account is not None:
                db.execute("""INSERT INTO account_snapshots(account_id,payload_json)
                VALUES(?,?) ON CONFLICT(account_id) DO UPDATE SET
                payload_json=excluded.payload_json,updated_at=CURRENT_TIMESTAMP""",
                (account_id,json.dumps(batch.account,separators=(",",":"),allow_nan=False)))
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail="Invalid numeric or JSON value") from exc
    return {"status":"accepted","account_id":account_id,
            "received":{"deals":len(batch.deals),"orders":len(batch.orders),
                        "positions":len(batch.positions)},
            "history_cursor":batch.history_cursor}
