# SchoolOS Project Structure Audit

Generated: 2026-12-12

## Package boundary

The only package directories currently present are:

```text
packages/
├── backend/
└── frontend/
```

Retired package paths are absent from the worktree: `contentful`, `infra`, `internal`, `workers`, and `backend/infra`.

## Backend tree

```text
packages/backend/
├── apps/
│   ├── accounts/
│   ├── academics/
│   ├── attendance/
│   ├── content/
│   ├── dashboard/
│   ├── finances/
│   ├── integrations/
│   ├── multitenancy/
│   ├── notifications/
│   └── schools/
├── common/
├── config/
├── migrations-compatible finance history/
├── scripts/runtime/
├── templates/
├── tests/
├── Dockerfile
├── manage.py
├── pyproject.toml
├── requirements.txt
└── conftest.py
```

## Frontend tree

```text
packages/frontend/
├── public/
├── src/
│   ├── api/
│   ├── components/
│   ├── config/
│   ├── layout/
│   ├── modules/
│   ├── pages/
│   ├── theme/
│   └── router.tsx
├── package.json
├── tsconfig*.json
├── vite.config.ts
└── eslint.config.js
```

## Retired-reference audit

Repository-wide search found no remaining references to retired package paths, Nx, CDK, serverless, Contentful, worker event buses, Redis connection variables, Stripe runtime variables, Stripe mock, or LocalStack outside this audit/report history.

## Compatibility exception

`dj-stripe` remains in backend requirements and installed apps solely because `apps/finances/migrations/0001_initial.py` depends on its historical migration state. The current runtime no longer exposes Stripe URLs, webhooks, subscription services, payment-intent administration, or Stripe environment configuration.

## Verification commands

```bash
python3 -m compileall -q packages/backend
PYTHONPATH=packages/backend DJANGO_SECRET_KEY=phase1-local-test ENVIRONMENT_NAME=local python packages/backend/manage.py check
PYTHONPATH=packages/backend DJANGO_SECRET_KEY=phase1-local-test ENVIRONMENT_NAME=local python packages/backend/manage.py makemigrations --check --dry-run
git diff --check
```

Frontend commands are defined in `.github/workflows/frontend.yml`; local execution remains pending availability of Node and pnpm.

Backend verification on 2026-12-12: 21 tests passed against fresh PostgreSQL; Django checks and migration consistency checks passed.
