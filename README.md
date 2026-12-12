# SchoolOS

SchoolOS is a multi-tenant school management system with a Django REST backend and React/Vite frontend.

## Structure

- `packages/backend` — authentication, schools, academics, attendance, dashboards, finances, content/contact, tenancy, migrations, and tests.
- `packages/frontend` — role-based school-management UI and REST API clients.

See [PROJECT_STRUCTURE.md](./PROJECT_STRUCTURE.md), [PROJECT_STRUCTURE_AUDIT.md](./PROJECT_STRUCTURE_AUDIT.md), and [PHASE1_CLEANUP_REPORT.md](./PHASE1_CLEANUP_REPORT.md).

## Local development

Backend:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r packages/backend/requirements.txt
docker compose up -d db
python packages/backend/manage.py migrate
python packages/backend/manage.py runserver 0.0.0.0:5001
```

Frontend:

```bash
pnpm frontend:install
pnpm frontend:dev
```

The application does not require AWS, Stripe, Contentful, Redis, a worker process, or a custom CLI for local development. Historical finance migrations retain their compatibility dependency; fee collection and payment records remain in the Django database.
