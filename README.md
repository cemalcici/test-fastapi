# Task CRUD API

Dockerized FastAPI + PostgreSQL CRUD API for Task management.

## Tech Stack

- **FastAPI** - Modern Python web framework
- **SQLModel** - SQLAlchemy + Pydantic (ORM & validation)
- **PostgreSQL 16** - Database
- **Uvicorn** - ASGI server
- **pytest** - Testing

## Quick Start

```bash
# Build and start services
docker compose up --build -d

# Run tests
docker compose exec app pytest /app/tests/test_tasks.py -v

# Check health
curl http://localhost:8000/health
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tasks/` | Create a new task |
| GET | `/tasks/` | List all tasks (pagination: `?offset=0&limit=100`) |
| GET | `/tasks/{id}` | Get a single task |
| PATCH | `/tasks/{id}` | Update a task (partial) |
| DELETE | `/tasks/{id}` | Delete a task |
| GET | `/health` | Health check |

## Examples

```bash
# Create task
curl -X POST http://localhost:8000/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title":"My Task","description":"Task description","is_completed":false}'

# List tasks
curl http://localhost:8000/tasks/

# Get single task
curl http://localhost:8000/tasks/1

# Update task
curl -X PATCH http://localhost:8000/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{"is_completed":true}'

# Delete task
curl -X DELETE http://localhost:8000/tasks/1
```

## Environment Variables

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/tasksdb` | PostgreSQL connection string |

## Project Structure

```
.
├── docker-compose.yml    # Services definition
├── Dockerfile            # App container
├── requirements.txt      # Python dependencies
├── pytest.ini            # Pytest config
├── app/
│   ├── main.py           # FastAPI app
│   ├── database.py       # DB session setup
│   ├── models.py         # SQLModel entities
│   ├── schemas.py        # Pydantic schemas
│   ├── crud.py           # CRUD operations
│   └── routers/
│       └── tasks.py      # API endpoints
└── tests/
    └── test_tasks.py     # Test suite
```

## Stop Services

```bash
docker compose down -v   # Remove volumes too
docker compose down       # Keep data
```