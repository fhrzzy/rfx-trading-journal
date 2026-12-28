# Architecture

## Components

1. **MT5 Connector EA** runs in MT5 Desktop or on a VPS. It reads account metadata, open positions, pending orders, and deal history using MQL5 APIs.
2. **FastAPI ingestion service** authenticates connector requests and validates payloads before persistence.
3. **Database** stores accounts, sync cursors, deals, orders, position snapshots, and journal annotations. SQLite is suitable for local development; PostgreSQL is recommended for multi-user hosted deployments.
4. **Flutter Android client** presents the journal and analytics. It must not require broker credentials.

## Sync design

- Each account is identified by a stable connector-generated ID plus broker/server metadata.
- Deals are uniquely keyed by account and MT5 deal ticket. Repeated delivery must be safe (upsert/idempotent insert).
- The connector sends a rolling overlap window and a durable history cursor so temporary network failures do not lose trades.
- Partial closes are represented as individual deals and grouped by position identifier for position-level reporting.
- Open positions and pending orders are snapshots, not substitutes for deal history.
- All timestamps are stored in UTC; the client displays WIB (Asia/Jakarta) by default.

## Security

- Use a dedicated per-connector token; never collect or store the MT5 master password.
- Require HTTPS outside localhost, redact tokens from logs, validate payload sizes and numeric ranges, and rotate/revoke tokens.
- Start with demo accounts. Do not add trade execution endpoints to the journal API.

## Initial implementation scope

The first backend milestone exposes a health check only. Authenticated ingestion, persistence, migrations, and the EA protocol will be added after the payload contract is tested.
