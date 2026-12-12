# SchoolOS Status

Updated: 2026-12-12

## Phase 1

The repository now contains only `packages/backend` and `packages/frontend`. Contentful, CDK/infra, internal tooling, workers, Nx, Docusaurus, GraphQL, Celery, WebSockets, Redis runtime wiring, and Stripe runtime integration were retired under explicit authorization.

School fee collection remains Django-native through `FeePayment`; historical dj-stripe migration compatibility is retained and documented. Authentication, tenant isolation, role permissions, school data, academic data, attendance, dashboards, fee records, and migration history are preserved.

## Verification

- Backend compileall: passed.
- Django `check`: passed.
- `makemigrations --check --dry-run`: passed with no model changes; database-history validation needs PostgreSQL.
- `git diff --check`: passed.
- Frontend verification: not run locally because Node/npm/pnpm are unavailable; CI workflow added at `.github/workflows/frontend.yml`.
- Backend database tests: **21 passed** against fresh PostgreSQL after the retired Stripe/worker tests were removed.

## Local commands

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r packages/backend/requirements.txt
docker compose up -d db
python packages/backend/manage.py migrate
python packages/backend/manage.py runserver 0.0.0.0:5001
```

```bash
pnpm frontend:install
pnpm frontend:lint
pnpm frontend:type-check
pnpm frontend:build
```
