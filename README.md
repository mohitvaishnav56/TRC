# TRC — The Reusable Chat Service

TRC is a reusable, application-agnostic messaging backend built with Python and FastAPI.

It aims to provide a flexible communication infrastructure that can be integrated into different applications without being tightly coupled to their business logic or domain models.

## Project Status

TRC is currently under active development. The application foundation, centralized configuration, exception handling, logging, PostgreSQL integration, and database migration infrastructure have been implemented.

## Project Goals

- Provide a reusable and application-agnostic messaging backend.
- Support real-time communication through WebSockets.
- Support direct and group conversations.
- Enable generic mentions of users, tasks, projects, and other application-specific entities.
- Maintain clear separation between business logic and infrastructure.
- Provide a modular, maintainable, and extensible architecture.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.15 | Primary programming language |
| FastAPI | Web framework |
| Uvicorn | ASGI server |
| Pydantic | Data validation |
| Pydantic Settings | Application configuration |
| PostgreSQL | Relational database |
| SQLAlchemy 2.x | Asynchronous ORM and database management |
| Psycopg 3 | PostgreSQL driver |
| Alembic | Database schema migrations |
| uv | Dependency and environment management |
| Ruff | Linting and formatting |
| mypy | Static type checking |
| pytest | Testing framework |

## Getting Started

### Prerequisites

- Python 3.15
- uv
- Git
- An accessible PostgreSQL database

### Installation

Clone the repository:

```bash
git clone https://github.com/mohitvaishnav56/TRC.git
cd TRC
```

Install project dependencies:

```bash
uv sync --locked
```

Create the environment configuration file:

```bash
cp .env.example .env
```

### Environment Configuration

TRC uses centralized, environment-based configuration through Pydantic Settings.

A valid PostgreSQL connection URL is required.

```dotenv
DATABASE_URL=postgresql://username:password@localhost:5432/trc_db
```

Replace the placeholder values with your database credentials.

Both local and remotely hosted PostgreSQL databases are supported.

Refer to `.env.example` for all available configuration options.

Never commit actual credentials or sensitive environment variables to version control.

### Running the Application

Start the development server:

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

TRC verifies PostgreSQL connectivity during application startup. If the database connection cannot be established, application startup fails.

## API Documentation

FastAPI provides automatically generated interactive API documentation.

| Documentation | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI Schema | http://127.0.0.1:8000/openapi.json |

## System Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application liveness check |
| GET | `/ready` | Application readiness and database connectivity check |

The liveness endpoint remains independent of external dependencies.

The readiness endpoint returns HTTP 200 when PostgreSQL is available and HTTP 503 when the database is unavailable.

Application-specific API endpoints will be versioned under `/api/v1`.

## Database Architecture

TRC uses asynchronous SQLAlchemy with PostgreSQL and Psycopg 3.

The database infrastructure includes:

- Application-scoped asynchronous database engine.
- SQLAlchemy-managed connection pooling.
- Asynchronous session factory.
- Request-scoped database sessions through dependency injection.
- Shared declarative base for ORM models.
- Explicit transaction management.
- Startup connectivity verification.
- Graceful database engine disposal during shutdown.
- Database readiness checks with bounded timeouts.

## Database Migrations

Alembic is used to manage database schema evolution.

The migration environment supports:

- Centralized database configuration.
- Synchronous migration execution using Psycopg 3.
- Online and offline migration modes.
- Independent migration engine with `NullPool`.
- Automatic migration engine cleanup.
- ORM metadata integration for migration autogeneration.

Inspect the current database revision:

```bash
uv run alembic current
```

Inspect migration history:

```bash
uv run alembic history
```

The migration infrastructure is configured. Initial schema migrations will be introduced alongside the first ORM models.

## Project Structure

```text
TRC/
├── alembic/
│   ├── versions/
│   ├── env.py
│   ├── README
│   └── script.py.mako
├── app/
│   ├── api/
│   │   ├── schemas/
│   │   │   └── error.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   └── router.py
│   │   ├── __init__.py
│   │   ├── dependencies.py
│   │   ├── exception_handlers.py
│   │   ├── health.py
│   │   └── router.py
│   ├── core/
│   │   ├── config.py
│   │   ├── exceptions.py
│   │   ├── lifespan.py
│   │   └── logging.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── engine.py
│   │   └── session.py
│   └── main.py
├── .env.example
├── .gitignore
├── .python-version
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

## Development Roadmap

### Application Foundation

- [x] Project initialization
- [x] Dependency management
- [x] Centralized application configuration
- [x] Application factory
- [x] Application lifespan management
- [x] API routing and versioning
- [x] Health and readiness endpoints
- [x] Global exception handling
- [x] Centralized logging

### Database Integration

- [x] PostgreSQL integration
- [x] Asynchronous database engine
- [x] Database session factory
- [x] Database session dependency injection
- [x] Declarative model infrastructure
- [x] Database lifecycle management
- [x] Alembic migration infrastructure
- [x] Database readiness integration
- [ ] Initial ORM models
- [ ] Initial database schema migrations
- [ ] Repository layer

### Messaging and Communication

- [ ] Authentication and authorization integration
- [ ] Conversation management
- [ ] Conversation participant management
- [ ] Message management
- [ ] Message pagination
- [ ] Real-time communication through WebSockets
- [ ] Generic entity mentions
- [ ] Message attachments
- [ ] Message delivery and read status

### Additional Infrastructure

- [ ] Redis integration
- [ ] User presence management
- [ ] Real-time event distribution
- [ ] Object storage integration
- [ ] Background task processing, where required

### Testing and Deployment

- [ ] Unit testing
- [ ] Integration testing
- [ ] API testing
- [ ] WebSocket testing
- [ ] Containerization
- [ ] CI/CD pipeline
- [ ] Production deployment configuration

## Development Principles

- Application-agnostic design.
- Separation of concerns.
- Explicit dependency management.
- Modular architecture.
- Centralized configuration.
- Consistent error handling.
- Secure handling of sensitive information.
- Incremental development without unnecessary complexity.

## Author

Mohit Vaishnav

---

TRC — The Reusable Chat Service