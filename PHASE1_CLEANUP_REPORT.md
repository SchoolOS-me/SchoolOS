# SchoolOS Phase 1 Cleanup Report

Updated: 2026-12-12

## Result

The repository has been reduced to the retained Django backend and React/Vite frontend. The explicitly authorized obsolete packages were removed:

- `packages/contentful`
- `packages/infra`
- `packages/internal`
- `packages/workers`
- the remaining backend CDK package under `packages/backend/infra`

No production cloud resources, database tables, applied migrations, secrets, or database contents were deleted.

## Retired runtime and tooling

Removed package/configuration references for Contentful, AWS CDK, the internal CLI, Docusaurus, Nx, separate workers, Celery/Beat/Flower, GraphQL, WebSockets, Redis runtime wiring, and Stripe runtime integration.

The retained finance app now exposes school fee collection and reporting through `FeePayment`. Historical `Product` and `Price` proxy models, the dj-stripe app, and the `dj-stripe` dependency remain only so the existing finance migration graph can load without generating destructive migration changes. No Stripe API, webhook, subscription, or payment-intent runtime is configured.

## Preserved behavior

- Django authentication, JWT validation, tenant isolation, role permissions, CSRF, and CORS configuration remain.
- School, student, academic, attendance, dashboard, contact, and fee-payment APIs remain.
- Fee-payment records, payment history fields, tenant constraints, and migration history remain.
- No database reset, truncate, destructive migration, cloud deletion, or secret publication was performed.
- Local development no longer starts workers, LocalStack, Stripe mock, SSM editor, or any AWS-dependent service.

## Dependency and repository changes

- `packages/backend/requirements.txt` is authoritative; backend PDM files are removed.
- Root JavaScript metadata contains only standard frontend wrapper scripts and pnpm metadata.
- Nx, CDK, internal tooling, Docusaurus, and worker dependencies/configuration were removed.
- Root and frontend npm lockfiles were removed in favor of the authorized pnpm direction; a pnpm lockfile must be generated when pnpm is available.
- CI now contains only backend and frontend verification workflows.

## Verification

Passed:

```bash
python3 -m compileall -q packages/backend
PYTHONPATH=packages/backend DJANGO_SECRET_KEY=phase1-local-test ENVIRONMENT_NAME=local \
  python packages/backend/manage.py check
PYTHONPATH=packages/backend DJANGO_SECRET_KEY=phase1-local-test ENVIRONMENT_NAME=local \
  python packages/backend/manage.py makemigrations --check --dry-run
git diff --check
```

The migration check reports no model changes. Its database-history warning is environmental because no PostgreSQL server was running during the final check.

Frontend lint, type-check, and build were not run locally because Node/npm/pnpm are unavailable in the execution environment. CI now provides the exact pnpm commands in `.github/workflows/frontend.yml`.

Full retained backend verification completed against a fresh PostgreSQL service: **21 tests passed**. Stripe-only tests and SaaS subscription tests were removed as authorized; retained fee-payment behavior remains in application code and migrations.
