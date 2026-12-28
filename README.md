# RFX Trading Journal

A free, open-source trading journal planned as an Android APK built with Flutter.

> **Status:** Early development. The current APK source contains a local/manual journal UI. The FastAPI service has an initial authenticated ingestion scaffold. MT5 investor-password login, server-side MT5 adapter, encrypted account linking, and production Auto-Sync are not implemented yet.

## Product direction

The preferred user experience is:
- Android APK only for the trader.
- Link MT5 using broker, exact server, account number, and investor (read-only) password.
- No EA and no personal PC required for the user.
- Automatically import deals and refresh journal statistics when the backend connector is available.
- Never request the MT5 master password and never execute trades.

## Important limitation

An investor password is read-only access, not a universal broker REST API. A backend still needs a compatible server-side MT5 runtime/adapter or an official broker data API. This can remove the user's PC and EA, but it does not automatically remove server hosting. A reliable, always-on MT5 runtime has not yet been verified as free. RFX will not claim free 24/7 Auto-Sync until it has been tested without hidden trials or future billing.

## Planned architecture

```text
RFX Android APK
  -> HTTPS RFX Backend
  -> server-side MT5 Investor Adapter (read-only)
  -> broker MT5 server
  -> normalized history and snapshots
  -> database
  -> Android journal and analytics
```

The existing EA ingestion endpoint is retained as an optional technical fallback, not the primary connection path.

## Features

- Manual trade journal and local dashboard.
- Planned: automatic MT5 deal history sync, open positions, balance/equity snapshots.
- Planned: XAUUSD analytics, session WIB, strategy tagging (SMC/ICT), notes and psychology tracking.
- Planned: multi-account support, backup/restore, and sync recovery.

## Repository

- `backend/` — FastAPI ingestion scaffold.
- `docs/` — architecture and investor-sync contract.
- `mobile/` — Flutter Android APK source.
- `mt5/` — optional legacy EA connector path, if present.

## Development

Backend requirements: Python 3.11+.

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Health: `GET /health`
- Legacy connector ingestion: `POST /v1/sync/{account_id}`
- Investor sync design: [docs/api-sync.md](docs/api-sync.md)

## Security

- Never send the MT5 master password to RFX.
- Use investor/read-only access only.
- Do not claim a connection is active until the broker login and first history import succeed.
- Use a demo account during development and verify imported values against MT5.
- RFX is a journal and analytics tool, not a trading bot.
