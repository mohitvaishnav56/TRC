# TRC — The Reusable Chat Service

TRC is a reusable, application-agnostic messaging backend built with Python and FastAPI.

The project aims to provide a modular messaging service that can be integrated into different applications without introducing dependencies on their business logic.

## Project Status

🚧 Under active development.

## Implemented Features

- Centralized, environment-based configuration
- Application factory pattern
- Application lifecycle management
- Versioned API routing structure
- Health and preliminary readiness endpoints
- Global exception handling
- Standardized error responses
- Structured JSON and text logging
- Dependency management using uv

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.15 | Programming language |
| FastAPI | API framework |
| Pydantic | Configuration and validation |
| SQLAlchemy | Database URL validation and planned ORM integration |
| Uvicorn | ASGI server |
| uv | Dependency management |
| Ruff | Linting and formatting |
| mypy | Static type checking |
| pytest | Testing framework |

## Getting Started

### Prerequisites

- Python 3.15
- uv
- Git

### Installation

```bash
git clone https://github.com/mohitvaishnav56/TRC.git
cd TRC
uv sync --locked
```

### Environment Configuration

```bash
cp .env.example .env
```

Update the environment variables according to your requirements.

### Run the Application

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at `http://127.0.0.1:8000`.

## Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application liveness |
| GET | `/ready` | Preliminary application readiness |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc documentation |
| GET | `/openapi.json` | OpenAPI specification |

## Project Structure

```text
TRC/
├── app/
│   ├── api/
│   │   ├── schemas/
│   │   │   └── error.py
│   │   ├── v1/
│   │   │   └── router.py
│   │   ├── exception_handlers.py
│   │   ├── health.py
│   │   └── router.py
│   ├── core/
│   │   ├── config.py
│   │   ├── exceptions.py
│   │   ├── lifespan.py
│   │   └── logging.py
│   └── main.py
├── .env.example
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

## Development Roadmap

- [x] Project initialization
- [x] Dependency management
- [x] Centralized configuration
- [x] Application foundation
- [x] API routing structure
- [x] Global exception handling infrastructure
- [x] Centralized logging infrastructure
- [ ] PostgreSQL integration
- [ ] Database migrations
- [ ] Redis integration
- [ ] Authentication and authorization
- [ ] Conversation management
- [ ] Message management
- [ ] Real-time messaging using WebSockets
- [ ] Generic entity mentions
- [ ] File attachments
- [ ] Automated testing
- [ ] Deployment configuration

## Design Principles

- Application-agnostic architecture
- Separation of concerns
- Loose coupling
- Modular and extensible design
- Configuration-driven behaviour
- Secure defaults
- Maintainability and testability

## Author

**Mohit Vaishnav**

[GitHub](https://github.com/mohitvaishnav56)