# MT5 VPS sync API (v0.2)

## Connector request

POST /v1/sync/{account_id} with Authorization: Bearer <connector-token> and JSON:

~~~json
{
  "history_cursor": "2026-12-29T00:00:00Z",
  "account": {"login":"demo-account","server":"broker-server","currency":"USD",
              "balance":10000.0,"equity":10025.5,"margin":100.0,"free_margin":9925.5},
  "deals": [{"ticket":123456,"position_id":123450,"symbol":"XAUUSD","type":"buy",
             "volume":0.01,"price":2620.5,"profit":4.2,"commission":-0.1,
             "swap":0.0,"time":"2026-12-29T03:15:00Z"}],
  "orders": [],
  "positions": []
}
~~~

Tickets are stored as strings. Deals and orders are upserted by (account_id, ticket),
so replaying an overlapping history window does not create duplicates. Partial closes
remain separate deal tickets and can be grouped by position_id. The positions array
is a complete current snapshot and replaces the previous snapshot for that account.

## Authentication

For one development connector, set RFX_CONNECTOR_TOKEN to a long random secret.
For multiple accounts, set RFX_CONNECTOR_TOKENS to comma-separated account_id=token
pairs. When the mapping is set, it takes precedence over the single-token fallback.
Never commit real tokens.

## VPS deployment notes

- Run MT5 Desktop and the connector EA on Windows VPS; keep the terminal logged in.
- Configure the EA to send HTTPS requests to the public API endpoint.
- Use a reverse proxy with TLS, firewall restrictions, backups, and token rotation.
- Use a demo account first. This endpoint is ingestion-only and cannot execute trades.
- This scaffold uses SQLite. A public multi-user service should move to PostgreSQL
  and add migrations, account ownership, retention, and operational monitoring.

## Current limitation

The API contract is implemented as an initial backend milestone. The MQL5 EA,
durable sync cursor/retry queue, Android client, VPS deployment automation, and
end-to-end testing against a live MT5 terminal are still pending. This is not yet
a working 24/7 production sync service.
