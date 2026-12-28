# RFX MT5 Investor Sync (design v0.3)

## Goal

The Android user links an MT5 account with broker, exact server name, login number, and investor (read-only) password. RFX backend validates the credentials through a supported MT5 adapter, imports deal history, and refreshes account data. The Android app never connects to the broker directly and never receives the stored password back.

## Important technical constraint

An MT5 investor password is an access level, not a universal REST API. A generic FastAPI server cannot fetch account deals merely because it has the login and investor password. RFX needs one of:

1. A server-side MT5 terminal plus a supported local adapter. This does not require the user's PC or an EA, but it does require a compatible always-on server runtime.
2. An official broker account-data API explicitly supported by the broker.
3. An external hosted MT5 connector service. This must be separately evaluated for cost, data security, and read-only scope; paid services are not acceptable as a default for this project.

Do not implement a fake "connected" state or claim HFM compatibility before a real demo-account test.

## Proposed account-link API

- `POST /v1/accounts` — submit broker, server, login, and investor password over HTTPS; validate before saving.
- `GET /v1/accounts` — list linked accounts with masked login, connection status, and last sync time.
- `POST /v1/accounts/{account_id}/sync` — request a sync if the server runtime is available.
- `DELETE /v1/accounts/{account_id}` — unlink and delete encrypted credentials.
- `GET /v1/accounts/{account_id}/deals` — paginated normalized deal history.
- `GET /v1/accounts/{account_id}/snapshot` — current balance, equity, margin, positions, and pending orders.

These are design endpoints only; they are not implemented yet.

## Normalized deal model

Each deal should include:
- ticket and position identifier
- symbol, deal type, entry/exit classification
- volume, price, profit, commission, swap, fee, net P/L
- broker execution time (stored UTC)
- optional comment and magic number

Use (account_id, ticket) as the idempotency key. Partial closes remain separate deals and can be grouped by position identifier. Keep deal history separate from current open-position snapshots.

## Security requirements

- Investor password only; never ask for the master password.
- TLS for every public request.
- Encrypt credentials at rest using a managed secret/key outside the database.
- Never log request bodies containing credentials.
- Mask account numbers in logs and app screens.
- Rate-limit login attempts and protect account-link endpoints against abuse.
- Delete encrypted credentials when an account is unlinked.
- Do not expose any trade execution endpoint.

## Existing implementation

The existing `POST /v1/sync/{account_id}` endpoint is an ingestion scaffold for an external connector/EA and remains available for development. It does not perform investor-password login itself. The account-link endpoints and MT5 investor adapter described above are planned work, not working functionality.
