# RFX Architecture

## Product direction

RFX is an Android APK built with Flutter. The user's preferred connection method is an MT5 investor password (read-only). The user should not need to run a PC, MT5 Desktop, EA, or personal VPS.

Important distinction: an investor password grants read-only account access, but it is not a universal HTTP API. A backend still needs a compatible MT5 connector. The most practical general approach is a server-side MT5 terminal logged in with the investor password and a local adapter that reads data from that terminal. This removes the EA and the user's own PC, but it does not remove the need for a server-side MT5 runtime.

## Components

1. **RFX Android APK (Flutter)** — journal, dashboard, analytics, calendar, strategy and psychology tracking. It must never ask for the master trading password.
2. **RFX Backend API (FastAPI)** — account linking, encrypted credential handling, sync status, normalized trade history, and app-facing read APIs.
3. **MT5 Investor Adapter (planned)** — runs in the backend environment, launches/controls an MT5 terminal using the investor password, and reads account history and state through a supported terminal integration. It must be read-only and expose no trade execution capability.
4. **Database** — SQLite for local development; PostgreSQL for a hosted multi-user deployment.
5. **Optional direct broker integration** — only if HFM or another broker provides an officially supported account-data API and authorizes its use. Do not reverse-engineer or assume a generic MT5 broker API exists.

## Target data flow

```text
RFX Android APK
  -> HTTPS RFX Backend
  -> MT5 Investor Adapter (server-side terminal, read-only login)
  -> Broker MT5 trade server
  -> normalized deal history / account snapshots
  -> database
  -> RFX Android APK
```

The user does not run MT5 Desktop or an EA. The backend host must keep the MT5 runtime available for scheduled/continuous synchronization. MT5 investor access is read-only and cannot place or modify trades.

## Free-hosting constraint

The app code and backend software can be free/open-source. A reliable 24/7 MT5 runtime is a separate infrastructure requirement. Free application hosts commonly sleep, restrict background processes, or do not provide Windows desktop runtime support. Therefore:
- Do not promise 24/7 investor-password sync on a free host until an actual provider has been tested.
- Do not store broker passwords in plaintext, source control, app logs, or ordinary preferences.
- If no suitable free runtime exists, keep local journal and manual MT5 statement import available at no cost.
- Never silently fall back to a paid service or trial that later bills the user.

## Sync requirements

- Link accounts by broker, exact MT5 server name, login number, and a revocable investor password.
- Validate credentials server-side before marking an account connected.
- Store credentials only using server-side encryption with a key outside the database; never return the password to the APK after submission.
- Use the MT5 deal ticket as an idempotency key scoped to the account.
- Import historical deals, then poll an overlapping time window to recover missed updates.
- Represent partial closes as individual deals and group them by position identifier for position-level reporting.
- Sync open positions and pending orders as replaceable snapshots; preserve deal history independently.
- Include balance, equity, margin, free margin, and floating P/L snapshots when available.
- Store timestamps in UTC and display WIB (Asia/Jakarta) by default.
- Expose last successful sync time, next sync time, and connection/error state in the app.

## Security

- Investor password only; never request or store the master password.
- Read-only adapter only. No order placement, modification, or close functions.
- Encrypt broker credentials at rest and use TLS in transit.
- Redact passwords, tokens, and full account identifiers from logs.
- Support unlinking an account and deleting its stored credentials.
- Develop and validate using an HFM demo account first.

## Delivery sequence

1. Fix Flutter build and preserve manual journal functionality.
2. Confirm exact HFM MT5 server compatibility and investor-password login behavior.
3. Prototype a server-side MT5 investor adapter and test history retrieval.
4. Add secure account-linking and sync-status APIs.
5. Connect the Flutter APK to account linking and imported trade history.
6. Evaluate genuinely free hosting for the required MT5 runtime.
7. Add recovery, multi-account support, analytics, backup/restore, and release testing.

## Current implementation status

The current Flutter app is a local/manual journal. The FastAPI service is an early authenticated ingestion scaffold originally designed for an EA connector. The investor-password adapter, encrypted credential store, account-linking API, app-to-backend sync, and production hosting are not implemented yet. The existing EA ingestion endpoint may remain as an optional fallback, but it is not the primary product path.
