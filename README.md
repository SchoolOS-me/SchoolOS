# SchoolOS – School Management System

KCS is a **multi-tenant School Management System (SMS)** backend built using Django.  
It is designed as a **SaaS-ready platform**, where multiple schools operate on a single deployment while keeping data logically isolated.

This project focuses on **strong foundations first** — authentication, tenancy, and domain separation — before feature expansion.

---

## 🎯 Project Goals

- Build a scalable backend for managing schools
- Support multiple schools (tenants) in one system
- Keep authentication and authorization simple but extensible
- Avoid early technical debt by making correct architectural decisions

---

## 🏗 Architecture Overview

### Multi-Tenancy Model
- **Single database**
- Each school is a tenant
- All non-platform users belong to exactly one school
- Platform-level users (`SUPER_ADMIN`) are not tied to any school

Data isolation is enforced at the application level using `school_id`.

---

### Authentication & Users
- Custom Django User model
- Email-based login
- One primary role per user:
  - `SUPER_ADMIN` – platform owner
  - `SCHOOL_ADMIN` – manages a school
  - `TEACHER`
  - `STUDENT`
  - `PARENT`

Roles are intentionally simple to avoid permission complexity in early stages.

---

## Project structure

The repository contains a Django backend in `packages/backend` and a React/Vite frontend in `packages/frontend`. The complete structure is documented in [PROJECT_STRUCTURE.md](./PROJECT_STRUCTURE.md), with the generated file inventory in [PROJECT_STRUCTURE_AUDIT.md](./PROJECT_STRUCTURE_AUDIT.md) and cleanup decisions in [PHASE1_CLEANUP_REPORT.md](./PHASE1_CLEANUP_REPORT.md).

## Local development

The intended local runtime is PostgreSQL plus the Django REST API and React frontend. The legacy worker, GraphQL, Contentful, and CDK paths are not part of the application runtime; retained deployment code is documented as a migration blocker.

Backend:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r packages/backend/requirements.txt
cd packages/backend
python manage.py check
python manage.py migrate
python manage.py runserver 0.0.0.0:5001
```

Frontend, after installing the chosen workspace dependencies:

```bash
cd packages/frontend
npm run dev
```

Verification commands:

```bash
cd packages/backend
python manage.py test
python manage.py makemigrations --check --dry-run
```

The host checkout used for this cleanup does not include Python 3.11 or Node/pnpm; install those toolchains before running the commands above. See `status.md` for verification results and remaining migration blockers.

