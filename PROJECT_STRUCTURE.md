# SchoolOS Project Structure

The retained application has only two packages:

```text
SchoolOS/
├── packages/
│   ├── backend/
│   │   ├── apps/          Django domain apps and migrations
│   │   ├── common/        shared models, ACL, REST helpers, storage
│   │   ├── config/        settings, WSGI, host and API routing
│   │   ├── scripts/       runtime, migration, static and test scripts
│   │   ├── templates/     Django/admin templates
│   │   └── requirements.txt
│   └── frontend/
│       ├── src/api/       REST API clients
│       ├── src/modules/   role-based dashboards and school features
│       ├── src/pages/     authentication, profile and onboarding
│       ├── src/router.tsx browser routes
│       └── public/        branding assets
├── docker-compose*.yml
├── package.json
├── .github/workflows/
└── PROJECT_STRUCTURE_AUDIT.md
```

## Runtime flow

`React route -> REST client -> Django URL -> DRF view -> serializer -> service/model -> PostgreSQL`

Retired systems are absent from the package tree and runtime configuration: Contentful, AWS CDK, internal CLI, Docusaurus, Nx, separate workers, GraphQL, Celery, WebSockets, Redis, and Stripe runtime integration. Historical finance migration compatibility is documented in the cleanup report.
