# RFX Trading Journal

A free, open-source trading journal for MT5 traders. The project is being built in stages, starting with a reliable MT5 data connector and a local-first journal.

> **Status:** Initial project scaffold. The Android app and MT5 Expert Advisor are not yet release-ready; backend ingestion is an early scaffold, not production-ready.

## Project goals

- Automatically import MT5 deals, orders, positions, and account snapshots through an MT5 Desktop/VPS Expert Advisor.
- Keep trade history idempotent and recoverable; support partial closes and updates.
- Provide a journal, performance dashboard, analytics, calendar, strategy and psychology tracking.
- Support multiple MT5 accounts without storing the broker's master password.
- Keep the core stack free and self-hostable.

## Architecture

```text
MT5 Desktop / VPS
  └── RFX Connector EA (.mq5)
        └── Authenticated HTTP API
              └── FastAPI backend
                    └── SQLite (development) / PostgreSQL (deployment)
                          └── Flutter Android app
```

MT5 Android cannot run Expert Advisors. Automatic MT5 synchronization therefore requires MT5 Desktop running on a PC or VPS. The Android app can view and manage journal data independently once it is synced.

## Repository layout

- `backend/` — FastAPI service with authenticated MT5 sync ingestion (SQLite scaffold).
- `mt5/` — MQL5 connector EA.
- `mobile/` — Flutter Android client (scaffold to follow).
- `docs/` — architecture, setup, API, and sync documentation.

## Development milestones

1. [In progress] Define data contract and secure ingestion API (initial endpoint implemented).
2. Implement MT5 connector, account registration, and reliable sync.
3. Build local-first Android journal and dashboard.
4. Add analytics, calendar, strategy and psychology trackers.
5. Add risk controls, optional AI analysis, backup/restore, and tests.
6. Build and validate Android APK and EA on an MT5 demo account.

## Quick start (backend)

Requirements: Python 3.11+.

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API health endpoint: `GET /health`. Sync endpoint: `POST /v1/sync/{account_id}`. See [docs/api-sync.md](docs/api-sync.md) for the request contract and VPS notes.

## Safety and limitations

- This software is a journal and analytics tool, not a trade execution system.
- Never provide an MT5 master password to the connector.
- Use a demo account during development and validate all imported values against MT5 history.
- Risk metrics are informational and do not guarantee trading outcomes.
- A continuously running VPS or hosted server may have a cost; the software itself is intended to remain free and self-hostable.

## License

MIT. See [LICENSE](LICENSE).
