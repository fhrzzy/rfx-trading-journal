# RFX Architecture

## Product direction

RFX is a responsive web application / Progressive Web App (PWA). Users can open it in an Android browser and optionally install it to their home screen. A native Android app is not the first delivery target.

The project targets zero mandatory subscription fees. A continuously running cloud MT5 runtime is not guaranteed to be available for free; hosting must be validated against current free-tier limits before promising 24/7 sync. Manual MT5 history import remains the no-hosting fallback.

## Components

1. **MT5 Connector EA** — an MQL5 Expert Advisor that runs inside MT5 Desktop. It reads account metadata, deal history, open positions, pending orders, and account snapshots. It sends data to RFX over HTTPS. It does not place or modify trades.
2. **RFX Sync API** — FastAPI service that authenticates connector requests, validates payloads, and stores data.
3. **Database** — SQLite for local development and single-user testing; PostgreSQL for a hosted multi-user deployment.
4. **RFX Web/PWA** — responsive journal, dashboard, analytics, calendar, strategy and psychology tracking.
5. **Optional cloud runtime** — a Windows VPS or other supported MT5 hosting environment can run MT5 and the EA continuously. If a genuinely free and sufficiently reliable provider cannot be verified, users can run MT5 on their own PC or use manual history import.

## Data flow

```text
MT5 Desktop on PC or hosted Windows VPS
  -> RFX Connector EA
  -> HTTPS + per-account connector token
  -> FastAPI Sync API
  -> Database
  -> RFX Web/PWA on Android, tablet, or desktop
```

MT5 Android cannot run Expert Advisors. Browser access to RFX does not itself provide access to MT5 account data; a connector or a supported broker/server integration is still required.

## Sync requirements

- Identify each account using a stable RFX account ID plus broker/server metadata.
- Use the MT5 deal ticket as an idempotency key scoped to the account.
- Send an overlap window and durable history cursor so retries after outages do not lose transactions.
- Represent partial closes as individual deals and group them by position identifier for position-level reporting.
- Sync open positions and pending orders as replaceable snapshots; preserve deal history independently.
- Include account balance, equity, margin, free margin, and floating P/L snapshots when available.
- Store timestamps in UTC and display WIB (Asia/Jakarta) by default.
- Detect connector heartbeat and expose last successful sync time and connection state in the UI.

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
3. Web/PWA shell, account connection status, and manual history import.
4. Journal views, dashboard metrics, analytics, calendar, strategy and psychology features.
5. Deployment evaluation for genuinely free hosting and optional cloud MT5 runtime.
6. Security, recovery, backup/restore, and release testing.

## Cost policy

The RFX software is intended to be free and open-source. Do not claim that 24/7 cloud Auto-Sync is free until a provider's current terms, Windows/MT5 compatibility, uptime limits, and billing requirements have been verified. If free cloud hosting is unavailable, keep manual import available at no cost.
