# SchoolOS Engineering Guide

SchoolOS is a two-package application:

- `packages/backend`: Django REST API, domain apps, migrations, and tests.
- `packages/frontend`: React/Vite client.

The backend flow is:

`URL -> REST view -> serializer -> service/manager -> model/database`

Preserve authentication, JWT validation, tenant isolation, role permissions, CSRF/CORS protections, school data, fee records, database constraints, and migration history. Never reset, truncate, or destructively migrate a database.

Use `packages/backend/requirements.txt` for Python dependencies. Use pnpm for the frontend. Root commands are standard scripts in `package.json`; no custom CLI, Nx, CDK, workers, Contentful, GraphQL, Celery, WebSockets, or Redis runtime is required.

Run focused checks before handoff:

```bash
python packages/backend/manage.py check
python packages/backend/manage.py makemigrations --check --dry-run
python -m pytest -q packages/backend
pnpm frontend:lint
pnpm frontend:type-check
pnpm frontend:build
```
