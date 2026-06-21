# Task & Issue Tracker API

A backend REST API for managing projects, tasks, and team collaboration with role-based access control. Built with FastAPI, PostgreSQL, and SQLAlchemy.

## Features

- **Authentication** — Email/password registration and login with JWT-based sessions, bcrypt password hashing
- **Projects** — Full CRUD; creator is automatically assigned as project admin
- **Role-based access control** — Per-project roles (`admin`, `member`, `viewer`) via a dedicated membership table, not a global user role
- **Tasks** — Full CRUD nested under projects, with cursor-based pagination and filtering by status/assignee
- **Comments** — Threaded under tasks, with an owner-or-admin delete policy
- **Centralized error handling** — Custom domain exceptions mapped to consistent JSON error responses
- **Automated tests** — ~28 pytest tests covering CRUD operations and permission boundaries, run against an isolated test database

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Auth | python-jose (JWT), passlib + bcrypt |
| Testing | pytest, httpx, FastAPI TestClient |
| Local environment | Docker / Docker Compose |
| Dependency management | uv |

## Project Structure
app/

├── core/

│   ├── deps.py          # Current-user auth dependency

│   ├── exceptions.py    # Custom domain exceptions

│   └── security.py      # Password hashing, JWT creation/verification

├── models/               # SQLAlchemy ORM models

├── schemas/              # Pydantic request/response schemas

├── routers/               # API route handlers

├── database.py            # Engine/session setup

└── main.py                 # App entrypoint, router + exception registration

alembic/                     # Database migrations

tests/                        # pytest suite

docker-compose.yml             # Local PostgreSQL container

## Data Model

- **User** — account with hashed credentials
- **Project** — a container for tasks, owned by a user
- **ProjectMember** — links a User to a Project with a specific role (admin/member/viewer); this is what makes roles per-project rather than global
- **Task** — belongs to a project, optionally assigned to a user, has a status (`todo` / `in_progress` / `done`)
- **Comment** — belongs to a task, written by a user

## Getting Started

### Prerequisites
- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- Docker Desktop

### Setup

1. Clone the repo and install dependencies:
```bash
   uv sync
```

2. Start PostgreSQL:
```bash
   docker compose up -d
```

3. Create a `.env` file in the project root:
DATABASE_URL=postgresql://tracker_user:tracker_pass@localhost:5432/task_tracker

SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30

4. Run database migrations:
```bash
   uv run alembic upgrade head
```

5. Start the server:
```bash
   uv run uvicorn app.main:app --reload
```

6. Open interactive API docs at `http://127.0.0.1:8000/docs`

### Running Tests

Create a separate test database (one-time setup):
```bash
docker exec -it task_tracker_db psql -U tracker_user -d task_tracker -c "CREATE DATABASE task_tracker_test;"
```

Run the suite:
```bash
uv run pytest -v
```

Tests run against an isolated database that's created and torn down per test, so they never touch development data.

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Create a new user |
| POST | `/auth/login` | Authenticate, receive a JWT |
| GET | `/auth/me` | Get the current authenticated user |
| POST | `/projects` | Create a project (creator becomes admin) |
| GET | `/projects` | List projects you're a member of |
| GET / PATCH / DELETE | `/projects/{id}` | Manage a single project (admin-only for write) |
| POST / GET | `/projects/{id}/members` | Add or list project members and roles |
| PATCH / DELETE | `/projects/{id}/members/{user_id}` | Update or remove a member's role |
| POST / GET | `/projects/{id}/tasks` | Create or list tasks (supports `status`, `assignee_id`, `cursor`, `limit` filters) |
| GET / PATCH / DELETE | `/projects/{id}/tasks/{task_id}` | Manage a single task |
| POST / GET | `/projects/{id}/tasks/{task_id}/comments` | Add or list comments on a task |
| DELETE | `/projects/{id}/tasks/{task_id}/comments/{comment_id}` | Delete a comment (author or project admin only) |

## Design Notes

- **Per-project roles, not global roles** — a user can be an admin on one project and a viewer on another, modeled via a dedicated `ProjectMember` join table rather than a single role field on `User`.
- **Cursor-based pagination** over offset-based — stays consistent under concurrent writes and doesn't degrade in performance as result sets grow, since it avoids scanning past skipped rows.
- **Centralized exception handling** — custom exceptions (`NotFoundError`, `ForbiddenError`, `ConflictError`) are translated to HTTP responses in one place, keeping route handlers focused on logic rather than error formatting.
- **Environment-based configuration** — all secrets and connection details are read from environment variables, so the same code runs against a local Docker database in development and a managed database (e.g. AWS RDS) in production without changes.