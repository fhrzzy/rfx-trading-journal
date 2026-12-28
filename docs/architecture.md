# RFX Architecture

## Product direction

RFX is an Android application distributed as an APK. Flutter is the planned client framework so the same codebase can support Android phones and tablets. A web dashboard is not the primary product target.

The project targets zero mandatory subscription fees. A continuously running cloud MT5 runtime is not guaranteed to be available for free; hosting must be validated against current free-tier limits before promising 24/7 sync. Manual MT5 history import remains the no-hosting fallback.

## Components

1. **RFX Android APK (Flutter)** — journal, dashboard, analytics, calendar, strategy and psychology tracking. The app communicates with RFX backend and does not need broker master credentials.
2. **MT5 Connector EA** — an MQL5 Expert Advisor running inside MT5 Desktop on a PC or hosted Windows VPS. It reads account metadata, deal history, open positions, pending orders, and account snapshots, then sends data to RFX over HTTPS. It does not place or modify trades.
3. **RFX Sync API** — FastAPI service that authenticates connector requests, validates payloads, and stores data.
4. **Database** — SQLite for local development and single-user testing; PostgreSQL for a hosted multi-user deployment.
5. **Optional cloud runtime** — a Windows VPS or other supported MT5 hosting environment can run MT5 and the EA continuously. If a genuinely free and sufficiently reliable provider cannot be verified, users can run MT5 on their own PC or use manual history import.

## Data flow

```text
MT5 Desktop on PC or hosted Windows VPS
  -> RFX Connector EA
  -> HTTPS + per-account connector token
  -> FastAPI Sync API
  -> Database
  -> RFX Android APK (Flutter)
```

MT5 Android cannot run Expert Advisors. Installing RFX on Android does not itself provide access to MT5 account data; automatic sync needs an MT5 runtime with the connector (or a future supported broker/server integration).

## Sync requirements

- Identify each account using a stable RFX account ID plus broker/server metadata.
- Use the MT5 deal ticket as an idempotency key scoped to the account.
- Send an overlap window and durable history cursor so retries after outages do not lose transactions.
- Represent partial closes as individual deals and group them by position identifier for position-level reporting.
- Sync open positions and pending orders as replaceable snapshots; preserve deal history independently.
- Include account balance, equity, margin, free margin, and floating P/L snapshots when available.
- Store timestamps in UTC and display WIB (Asia/Jakarta) by default.
- Detect connector heartbeat and expose last successful sync time and connection state in the app.

## Security

- Never request or store the MT5 master password.
- Use a separate revocable connector token per linked account.
- Require HTTPS outside localhost and redact secrets from logs.
- Validate payload sizes, identifiers, timestamps, and numeric values.
- Do not implement trade execution endpoints.
- Develop and validate using a demo account first.

## Delivery sequence

1. Backend ingestion contract, authentication, idempotent persistence, and tests.
2. MQL5 connector EA and demo-account verification.
3. Flutter Android APK shell, account connection status, and manual history import.
4. Journal views, dashboard metrics, analytics, calendar, strategy and psychology features.
5. Deployment evaluation for genuinely free hosting and optional cloud MT5 runtime.
6. Security, recovery, backup/restore, and release testing.

## Cost policy

The RFX software is intended to be free and open-source. Do not claim that 24/7 cloud Auto-Sync is free until a provider's current terms, Windows/MT5 compatibility, uptime limits, and billing requirements have been verified. If free cloud hosting is unavailable, keep manual import available at no cost.
