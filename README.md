# ProtegoCore (Step 5 API Demo)

This repository provides a deterministic ProtegoCore API with persistence, orchestration, and observability for demo and due diligence.

## SSOT & Governance
- The Single Source of Truth (SSOT) is `docs/SSOT_ProtegoCore_v1.0.1.md`.
- Precedence rule: SSOT overrides any subordinate document if conflicts exist.
- Proposed changes require a version bump (e.g., v1.0.2) and an updated SSOT.

## File tree
```
.
├── Dockerfile
├── README.md
├── alembic
│   ├── env.py
│   └── versions
│       └── 0001_init.py
├── alembic.ini
├── docker-compose.yml
├── mypy.ini
├── pyproject.toml
├── ruff.toml
├── .pre-commit-config.yaml
├── .env.example
├── scripts
│   └── seed_dev_data.py
├── src
│   └── protegocore
│       ├── __init__.py
│       ├── adapters
│       │   ├── __init__.py
│       │   ├── payments
│       │   │   ├── __init__.py
│       │   │   ├── interface.py
│       │   │   └── mock_provider.py
│       │   ├── redis_lock.py
│       │   └── storage
│       │       ├── __init__.py
│       │       ├── repositories.py
│       │       ├── session.py
│       │       └── sqlalchemy_models.py
│       ├── api
│       │   ├── main.py
│       │   ├── routes.py
│       │   └── schemas.py
│       ├── config
│       │   ├── __init__.py
│       │   └── thresholds.py
│       ├── core
│       │   ├── __init__.py
│       │   ├── decision_engine.py
│       │   ├── nudging.py
│       │   └── orchestration.py
│       ├── domain
│       │   ├── __init__.py
│       │   ├── errors.py
│       │   └── types.py
│       ├── observability
│       │   ├── __init__.py
│       │   ├── logging.py
│       │   └── metrics.py
│       ├── schemas.py
│       └── utils
│           ├── __init__.py
│           ├── idempotency.py
│           └── money.py
└── tests
    ├── conftest.py
    ├── integration
    │   ├── test_api_deposit_flow.py
    │   └── test_partial_timeout_flow.py
    ├── property
    │   └── test_allocation_invariants.py
    ├── unit
    │   ├── test_decision_engine.py
    │   └── test_orchestration.py
    ├── test_health.py
    ├── test_repositories.py
    └── test_smoke.py
```

## Requirements
- Python 3.12
- Docker + docker-compose

## Local setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

## Run with Docker
```bash
docker-compose up --build
```

Health check:
```bash
curl http://localhost:8000/health
```

Metrics endpoint:
```bash
curl http://localhost:8000/metrics
```

API key (required for non-health endpoints):
```bash
export PROTEGO_API_KEYS=dev-key
```

## Migrations
```bash
alembic upgrade head
```

## Seed sample data
```bash
python scripts/seed_dev_data.py
```

## Architecture (high level)
```
HTTP API -> TransactionManager -> DecisionEngine -> PaymentProvider
                         |               |
                         |               +-> Deterministic decisioning
                         |
                         +-> Ledger + behavioral events + compensation records
```

## Idempotency flow
- If `Idempotency-Key` header is present, it is used as the ledger idempotency key.
- If absent, a deterministic key is derived from the request body.
- The request body hash is persisted with the ledger; replays with different bodies return `409`.

## Demo mode
Enable with `PROTEGO_DEMO_MODE=true` to force provider success, cap amounts, and mask sensitive features.

## Example curl calls
### Approved
```bash
curl -X POST http://localhost:8000/v1/transactions/deposit \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: dev-key' \
  -H 'Idempotency-Key: idem-001' \
  -d '{"user_id":"user-1","amount":"12.34","ts_ms":1710000000000,"mcc":"7995","merchant_ref":"merchant_tx_123"}'
```

### Rejected (cooldown)
```bash
curl -X POST http://localhost:8000/v1/transactions/deposit \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: dev-key' \
  -d '{"user_id":"user-1","amount":"12.34","ts_ms":1710000000000,"mcc":"7995","merchant_ref":"merchant_tx_456"}'
```

### Replay idempotente
```bash
curl -X POST http://localhost:8000/v1/transactions/deposit \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: dev-key' \
  -H 'Idempotency-Key: idem-001' \
  -d '{"user_id":"user-1","amount":"12.34","ts_ms":1710000000000,"mcc":"7995","merchant_ref":"merchant_tx_123"}'
```

## Reconciliation worker
```bash
python -m protegocore.workers.reconciliation
```

## Audit export (read-only)
```bash
curl -X GET 'http://localhost:8000/v1/audit/ledger?user_id=user-1' \
  -H 'X-API-Key: dev-key'
```

## Tests
```bash
pytest
```

## Linting & type checks
```bash
ruff check .
ruff format .
mypy src
```

## Pre-commit
```bash
pre-commit install
pre-commit run --all-files
```

## Notes
The decision engine is deterministic; payment orchestration and reconciliation are mocked for demo purposes only.

## Security & IP Considerations
- Decision engine is isolated and deterministic with no external calls.
- Idempotency keys and ledger records provide an auditable trail.
- API key middleware enforces basic access control for non-public endpoints.
- Demo mode is isolated from production behavior and capped by environment settings.
- No secrets are committed to the repository; all sensitive configs are environment-driven.
- Threshold values are proprietary and environment-specific, controlled via configuration.
