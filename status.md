# SchoolOS Status

Updated: 2026-12-11

## Phase 1 cleanup status

The Phase 1 cleanup is being performed on branch `chore/phase1-architecture-cleanup`. Existing user changes are preserved. No database tables, migration files, deployed resources, or secrets have been removed.

The host checkout does not provide Node/pnpm or Python 3.11. Verification used an isolated Python 3.14 environment with compatibility overrides; the supported Python 3.11 dependency installation and frontend toolchain still need to run in CI or a development environment. The root pnpm workspace also does not contain a `packages/frontend` importer, while the frontend has a separate `package-lock.json`; this package-manager boundary must be resolved before dependency lockfiles are changed.

The complete inventory and implementation report are documented in `PROJECT_STRUCTURE.md`, `PROJECT_STRUCTURE_AUDIT.md`, and `PHASE1_CLEANUP_REPORT.md`.

The unused Django WebSocket app, GraphQL schema/support surface, and Contentful webhook/startup sync path are now removed. Stripe remains temporarily because the finance models and migration history are dj-stripe-backed.

Active REST code uses only Django REST Framework paths. Reusable choice-field and opaque-ID helpers live under `common/rest` and `common/global_ids.py`.

Celery and Redis runtime wiring is now retired: email delivery is synchronous, Celery services/stacks/scripts are removed, Redis is no longer part of Docker Compose or backend environment wiring, and the direct requirements were removed. Backend PDM configuration and lockfiles were removed; `packages/backend/requirements.txt` is now authoritative.

## Phase 1 verification

- `python3 -m compileall -q packages/backend packages/workers`: passed.
- `docker compose config --quiet`: passed, with existing unset `PROJECT_NAME` and obsolete Compose `version` warnings.
- Django system check: passed in the isolated verification environment.
- `makemigrations --check --dry-run`: no model changes detected; PostgreSQL history validation was unavailable in the sandbox.
- Backend pytest collection: passed; database-backed tests could not execute because PostgreSQL was unavailable.
- Frontend lint, type-check, build, and tests: blocked because Node/npm/pnpm are not installed.
- Backend dependency installation: verified in an isolated pip environment using the authoritative requirements file; Python 3.11 and frontend toolchain verification remain environment blockers.

## Current architecture

The repository is a monorepo containing a Django backend, React/Vite frontend, Python workers, and AWS/CDK infrastructure. The active product flow is primarily:

`React route -> frontend api client -> Django app URL -> DRF view -> serializer -> model/manager/service -> database or integration`

The frontend has role-based dashboard routes and a shared `apiFetch` that attaches JWT and CSRF headers and attempts refresh on `401`. The backend exposes domain URL groups for auth, schools, academics, attendance, finances, dashboard, and content. Multi-tenancy is intended to be enforced with school/tenant context.

REST is the supported client API contract. GraphQL and WebSocket application code has been removed; no public or internal GraphQL endpoint remains.

## Findings to fix

### Resolved — unsafe default permissions

DRF now defaults to `IsAuthenticated`; login, token login, password reset, CSRF, branding, and explicitly public content endpoints declare their public permission behavior. Add a production settings test that guards this default.

### Resolved — authentication bypass can be enabled by configuration

Removed `VITE_DISABLE_AUTH_HEADER` and the corresponding frontend bypass logic. Backend views no longer infer an auth bypass from global permission configuration.

### Resolved — bootstrap and imported credentials are risky

Removed implicit bootstrap-user creation from school creation. School creation now requires the authenticated super-admin as tenant creator. Bulk-imported teachers receive an unusable password rather than a predictable credential; provisioning should be completed through the existing password-reset/invite process.

### P1 — tenant boundary needs systematic coverage

The code has tenant helpers and tenant context enforcement, but tenant isolation must be verified endpoint-by-endpoint, including object detail URLs, bulk import, reports, subscriptions, and admin actions. Add shared authorization test fixtures and cross-school denial tests.

### Resolved — configuration and repository hygiene

Removed the tracked `packages/backend/secrets.json` and added it to `.gitignore`. Any credentials that were real must still be rotated and removed from repository history. Non-local settings now require `DJANGO_SECRET_KEY`; local defaults remain development-only. Production should additionally set explicit hosts, origins, secure cookies, and HTTPS settings.

### P2 — flow consistency and maintainability

- `config/urls_api.py` should continue to be the only public API router; keep route registration REST-only.
- Dashboard URLs are registered with both slash and no-slash variants; choose one canonical API convention and redirect/reject the other consistently.
- Business logic is currently concentrated in large views such as the schools import flow. Extract parsing, validation, persistence, and provisioning into separate services with transaction/idempotency tests.
- Replace remaining boilerplate documentation/tooling for retired integrations as part of the Nx/Docusaurus retirement.

## Recommended implementation order

1. Make backend authorization default-deny and lock down environment-based bypasses.
3. Audit/rotate tracked secrets and production security settings.
4. Replace bootstrap/predictable credentials with invite-based provisioning.
5. Build tenant-isolation tests around every protected domain endpoint.
6. Refactor bulk-import workflows into parser, validator, CRUD, and provisioning services.
7. Keep REST as the only supported API boundary and add endpoint-level authorization coverage.

## Verification status

- Repository structure and request/auth flow reviewed.
- Documentation added: `AGENTS.md` and `status.md`.
- Django system and migration checks passed in the isolated verification environment; full database-backed tests remain pending a PostgreSQL-backed environment.
