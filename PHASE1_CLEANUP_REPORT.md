# SchoolOS Phase 1 Cleanup Report

Updated: 2026-12-11
Branch: `chore/phase1-architecture-cleanup`

## Result

SchoolOS now has a REST-only Django application boundary and a React/Vite frontend boundary. The cleanup preserved database migrations, tenant/security code, existing domain models, and financial records. No database tables, migrations, deployed resources, secrets, or cloud state were deleted.

## Retired successfully

- GraphQL schema, resolvers, mutations, Relay helpers, GraphQL tests, and schema-download tooling.
- Channels, ASGI, backend WebSocket consumers, and the notification broadcast signal that depended on them.
- Celery, Celery Beat, Flower, Celery CDK workers, worker scripts, and direct runtime dependencies.
- Redis backend/Compose wiring and backend `REDIS_CONNECTION`; the deployed Redis cloud construct remains unwired to avoid destroying resources.
- Contentful webhook, startup synchronization, Celery task, serializer, and management command from Django.
- Backend PDM configuration and lockfiles; `packages/backend/requirements.txt` is authoritative.
- Explicitly declared `setuptools<81` because the retained `django-hosts` runtime imports `pkg_resources`.
- Unreferenced backend file-watching dependencies: `watchfiles` and `watchdog`.
- Restored the existing pytest factory fixture wiring and retained tenant test factories; the tenant, notification, email, and common regression subset passes against PostgreSQL.

Email delivery is now synchronous through the existing renderer and Django mail API. Opaque IDs and REST choice-field conversion remain supported through `common/global_ids.py` and `common/rest/`.

## Retained with evidence

| Component | Reason retained |
| --- | --- |
| Stripe / dj-stripe | Existing fee/payment/subscription models, migrations, webhooks, and access behavior depend on it. Removing it requires a finance-data migration and an explicit replacement billing policy. |
| Separate workers | `serverless.yml` still deploys scheduled task handlers and Contentful synchronization; removing it requires moving those jobs and validating production event behavior. |
| Contentful package | Workers still import Contentful and its migration package. Django runtime hooks are removed, but deleting the package would break the worker deployment until that migration is completed. |
| AWS CDK | Infrastructure and CI stacks still own deployment orchestration. Source removal would remove the supported deployment path without a replacement. No cloud resources were destroyed. |
| Custom CLI | CI/CD and deployment stacks still invoke `pnpm saas ...` commands. |
| Nx | Existing CI, package targets, and infrastructure workflows still invoke `pnpm nx ...`; replacement scripts must be created before removal. |
| Docusaurus | Existing docs deployment still builds and publishes the internal documentation site. Markdown project documentation has been added, but replacing the deployed docs site needs a migration of its links and publishing path. |

## Dependency changes

Removed from backend authoritative dependencies: GraphQL/Graphene, Channels/Daphne/Uvicorn, Celery/Beat/Flower, Redis/Django-Redis, and unused file-watching packages. Added missing dependencies used by retained code/tests: `six`, `pydantic`, and `calleee`; constrained Sentry to the compatible `1.x` line already specified by the project.

## Database and security impact

- Migration files and historical model fields were preserved.
- `makemigrations --check --dry-run` reported no model changes.
- Tenant context, role permissions, JWT authentication, CSRF, and CORS configuration were not removed.
- Stripe records and subscription history remain intact.
- No destructive migration, reset, truncate, cloud deletion, or secret exposure was performed.

## Verification

Passed:

```bash
python3 -m compileall -q packages/backend packages/workers
docker compose config --quiet
git diff --check
/tmp/schoolos-phase1-venv/bin/pip check
PYTHONPATH=packages/backend /tmp/schoolos-phase1-venv/bin/python manage.py check
PYTHONPATH=packages/backend /tmp/schoolos-phase1-venv/bin/python manage.py makemigrations --check --dry-run
```

Backend pytest collection passes. The focused tenant model/token suite passes (**11 passed**), and the tenant/common/email regression subset passes (**19 passed**) against local PostgreSQL. After restoring the missing tenant/user fixtures, a clean targeted finance run reaches the tests but remains **4 passed, 6 failed** because the legacy admin-host routing and dj-stripe mock/API-key setup are not aligned with the current local environment. Billing production code was not changed as part of this cleanup. The OpenAI Pydantic response model passes with Pydantic 1.x on the available Python 3.12 runtime; the earlier failure is isolated to unsupported Python 3.14 behavior. A release run should still use the project’s supported Python 3.11 interpreter.

The authoritative requirements install was attempted on Python 3.12; the pinned `aiohttp==3.8.4` requires a native build and the environment has no C compiler. Frontend lint, type-check, production build, and tests remain unverified because Node/pnpm are unavailable and the repository currently contains both a root pnpm workspace and a separate frontend npm lockfile. See [PROJECT_STRUCTURE.md](./PROJECT_STRUCTURE.md), [PROJECT_STRUCTURE_AUDIT.md](./PROJECT_STRUCTURE_AUDIT.md), and [status.md](./status.md) for the complete inventory and remaining decisions.

## Simplified local commands

Backend:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r packages/backend/requirements.txt
docker compose up -d db stripemock
cd packages/backend
python manage.py migrate
python manage.py runserver 0.0.0.0:5001
```

Frontend, using its current package-local lockfile until the package-manager boundary is resolved:

```bash
cd packages/frontend
npm ci
npm run dev
```
