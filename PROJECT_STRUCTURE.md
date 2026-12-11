# SchoolOS Project Structure

This is the maintained high-level structure for the current modular-monolith cleanup. The generated file inventory is in [PROJECT_STRUCTURE_AUDIT.md](./PROJECT_STRUCTURE_AUDIT.md), and the implementation/verification summary is in [PHASE1_CLEANUP_REPORT.md](./PHASE1_CLEANUP_REPORT.md).

```text
SchoolOS/
├── packages/
│   ├── backend/                 Django REST API, domain apps, migrations, tests
│   │   ├── apps/                accounts, schools, academics, attendance,
│   │   │                         dashboard, finances, content, and integrations
│   │   ├── common/              shared models, ACL, REST helpers, storage
│   │   ├── config/              settings, WSGI, API and admin routers
│   │   ├── infra/               backend CDK stacks used by deployment
│   │   ├── scripts/             runtime, migration, static-build and test scripts
│   │   ├── templates/           Django/admin templates
│   │   └── requirements.txt     authoritative Python dependency target
│   ├── frontend/                React/Vite school-management UI
│   │   ├── src/api/             REST API clients
│   │   ├── src/modules/         role-based dashboards and management pages
│   │   ├── src/pages/            login, profile, settings and onboarding
│   │   ├── src/router.tsx       browser routes
│   │   └── public/               static branding assets
│   ├── workers/                 separate Python async worker package and AWS handlers
│   ├── infra/                   shared AWS CDK libraries used by deployment
│   ├── contentful/              Contentful migrations/scripts used by workers
│   └── internal/
│       ├── cli/                  custom SaaS deployment CLI
│       ├── core/                 shared boilerplate tooling
│       ├── docs/                 Docusaurus documentation site
│       ├── ssm-editor/            AWS SSM helper
│       ├── status-dashboard/      internal deployment status UI
│       └── tools/                 Nx generators/executors
├── .github/                      CI workflows and issue templates
├── docker-compose*.yml            local/CI service orchestration
├── package.json                  root JavaScript workspace metadata
├── pnpm-workspace.yaml           root workspace declaration
├── pnpm-lock.yaml                root lockfile
├── patches/                      package patches
├── PROJECT_STRUCTURE.md          maintained high-level structure
├── PROJECT_STRUCTURE_AUDIT.md    complete generated file inventory and audit leads
└── PHASE1_CLEANUP_REPORT.md      implementation, retention, and verification report
```

## Current application flow

`React route → frontend REST client → Django URL → DRF view → serializer → service/model → PostgreSQL`

The backend now loads REST application paths only. Stripe and historical finance models remain temporarily because their data-preserving replacement has not been implemented.

## Cleanup order and retained blockers

1. Establish a runnable baseline and resolve the frontend package-manager boundary.
2. Extract/retain payment-history and subscription behavior before removing Stripe SDK code.
3. Confirm tenant and role checks independently of the retired GraphQL/middleware paths.
4. Retire the remaining separate workers only after checking AWS event handlers and data-processing jobs.
5. Retire CDK, Contentful, custom CLI, Nx, and Docusaurus only after deployment/CI ownership is migrated.

## Confirmed non-runtime or retired paths

- Backend GraphQL, Channels, WebSocket, Celery/Beat/Flower, and Redis runtime paths are removed.
- The backend Contentful webhook, startup sync, task, and management command are removed; the separate Contentful package remains because workers still use it.
- Stripe is still active for financial records, migrations, webhooks, and access behavior.
- Workers, CDK, Nx, the custom CLI, Docusaurus, the status dashboard, and Contentful are not unused: compose, CI, deployment, or worker references still point to them. They require an ownership/migration decision before removal.

No database tables, migration files, deployed resources, secrets, or cloud state should be removed. Celery/Redis runtime code has been retired without deleting existing cloud resources; remaining workers are a separate retirement decision because AWS event-bus code still references them.
