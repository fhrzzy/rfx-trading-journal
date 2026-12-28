# RFX Trading Journal

A free, open-source MT5 trading journal designed as a responsive web app / Progressive Web App (PWA), accessible from Android, tablet, and desktop browsers.

> **Status:** Early development. The FastAPI backend has an initial authenticated MT5 sync ingestion endpoint and SQLite persistence scaffold. The MQL5 Connector EA and Web/PWA frontend are not yet implemented or release-ready.

## Goals

- Import MT5 deals, orders, open positions, and account snapshots.
- Make sync idempotent and recoverable, including partial closes and reconnects.
- Provide journal, dashboard, analytics, calendar, strategy and psychology tracking.
- Support multiple MT5 accounts without storing broker master passwords.
- Keep the software free and open-source, with no mandatory subscription.

## Architecture

```text
MT5 Desktop on PC or hosted Windows VPS
  -> RFX Connector EA (.mq5)
  -> HTTPS authenticated Sync API
  -> FastAPI backend + database
  -> RFX Web/PWA on Android or desktop
```

Opening the RFX website on Android does not itself connect to MT5. Automatic sync needs an MT5 runtime with the RFX EA (or a future supported broker/server integration). MT5 Android cannot run Expert Advisors.

## Zero-cost policy

Manual history import is the no-hosting fallback. For 24/7 cloud Auto-Sync, RFX will evaluate free hosting options, but will not promise permanently free Windows VPS capacity until compatibility, uptime, trial limits, and billing requirements are verified. The software itself will not require a paid subscription.

## Repository

- `backend/` — FastAPI ingestion API and SQLite development persistence.
- `docs/` — architecture and sync protocol.
- `mt5/` — planned MQL5 Connector EA.
- `web/` — planned responsive PWA frontend.

## Milestones

1. [In progress] Secure sync API and data contract.
2. Build and test the MT5 Connector EA using a demo account.
3. Build the responsive Web/PWA and manual import flow.
4. Add journal, dashboard, analytics, calendar, strategy and psychology tools.
5. Evaluate free hosting for optional cloud Auto-Sync.
6. Test recovery, security, backups, and release readiness.

## Backend quick start

Requirements: Python 3.11+.

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Health: `GET /health`
- Sync ingestion: `POST /v1/sync/{account_id}`
- API contract: [docs/api-sync.md](docs/api-sync.md)

## Safety

- RFX is a journal and analytics tool, not a trade execution system.
- Never send the MT5 master password to RFX.
- Use a demo account during development and verify imported values against MT5.
- Metrics are informational and do not guarantee trading outcomes.

## License

MIT. See [LICENSE](LICENSE).
