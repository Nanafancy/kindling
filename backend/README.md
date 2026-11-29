# Kindling API MVP

This FastAPI service implements local campaign setup and policy quoting:

- `POST /campaigns` creates a campaign record in SQLite for local development.
- `GET /campaigns` and `GET /campaigns/{id}` return campaign state.
- `POST /sponsor/quote` checks pause state, schedule, allowlists, and spend caps.
- `POST /campaigns/{id}/pause` pauses or resumes a campaign.
- `GET /campaigns/{id}/usage` reports locally indexed spend and quote failures.
- `GET /docs` serves the interactive OpenAPI documentation.

Amounts are positive integer units of the campaign token; the API does not
convert between token precision formats. Quote checks do not reserve budget or
spend funds. Usage records are not accepted from public API requests; the
internal store has a hook for a future verified on-chain usage indexer.

This MVP uses local SQLite and is not connected to Soroban or Stellar Horizon.
It does not implement sponsor authentication, API keys, rate limiting, SEP-10,
fee-bump construction, transaction submission, or production abuse controls.
Do not expose it as a production relayer.

## Run locally

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

By default, the database is written to `backend/kindling.sqlite3`. Set
`KINDLING_DATABASE_PATH` to choose another SQLite file. Run tests from this
directory or the repository root with `python -m pytest`.
