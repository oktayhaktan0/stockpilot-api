# StockPilot API

[![CI](https://github.com/oktayhaktan0/stockpilot-api/actions/workflows/ci.yml/badge.svg)](https://github.com/oktayhaktan0/stockpilot-api/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-production--minded-009688)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-2F855A.svg)](LICENSE)

**StockPilot is a concurrency-safe inventory reservation service for commerce applications.** It demonstrates a clean FastAPI architecture, PostgreSQL row locking, idempotent writes and production-oriented engineering practices.

## Capabilities

- Atomic stock reservations protected by database row locks
- Idempotency keys for safe client retries
- Clear `404` and `409` domain error semantics
- Fully typed SQLAlchemy 2.0 models and Pydantic contracts
- Interactive OpenAPI and ReDoc documentation
- Docker Compose environment with PostgreSQL and Redis
- Strict linting, type checking and an 85% test coverage gate

## Request flow

```text
Client
  │ POST /v1/reservations + Idempotency-Key
  ▼
FastAPI route
  ▼
InventoryService ───► Existing reservation? ───► Return same result
  │
  ▼
SELECT product FOR UPDATE
  │
  ├── insufficient stock ───► 409 Conflict
  └── reserve + commit ─────► 201 Created
```

The service layer depends on a repository protocol instead of SQLAlchemy directly. This keeps the central inventory rules deterministic and independently testable.

## Quick start

### Docker

```bash
git clone https://github.com/oktayhaktan0/stockpilot-api.git
cd stockpilot-api
docker compose up --build
```

The API is available at:

- OpenAPI UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- Health check: [http://localhost:8000/health](http://localhost:8000/health)

### Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn app.main:app --reload
```

## Example reservation

```bash
curl -X POST http://localhost:8000/v1/reservations \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: checkout-2026-0001" \
  -d '{
    "product_id": "2a7d6d63-07d1-42dd-ad81-2ccfdb7ed609",
    "quantity": 2
  }'
```

Calling the endpoint again with the same idempotency key returns the existing reservation without decrementing inventory twice.

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `APP_ENV` | `development` | Runtime environment name |
| `DATABASE_URL` | local PostgreSQL | SQLAlchemy async connection URL |
| `REDIS_URL` | local Redis | Cache and rate-limit backend |
| `API_KEY` | development value | Placeholder for service authentication |

## Quality checks

```bash
ruff check .
ruff format --check .
mypy app
pytest
```

The GitHub Actions workflow executes the same checks on every push and pull request.

## Production checklist

- Apply schema migrations before application rollout.
- Replace the development API key with a proper identity provider.
- Configure request limits and distributed tracing at the edge.
- Tune database pool limits for the deployment size.
- Export service, database and reservation-conflict metrics.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Security reports should follow [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).

---

Built and maintained by [Oktay Haktan](https://github.com/oktayhaktan0).
