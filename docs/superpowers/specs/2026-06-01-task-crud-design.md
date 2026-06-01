# Task CRUD API - Design Specification

**Date:** 2026-06-01
**Status:** Approved
**Stack:** FastAPI + SQLModel + PostgreSQL (Docker)

---

## 1. Overview

Dockerized FastAPI application providing RESTful CRUD API for Task/Item management with PostgreSQL database.

## 2. Technology Stack

| Component | Choice |
|-----------|--------|
| API Framework | FastAPI |
| ORM/Validation | SQLModel (SQLAlchemy + Pydantic) |
| Database | PostgreSQL 16 |
| ASGI Server | Uvicorn |
| Database Driver | psycopg2-binary |

## 3. Project Structure

```
/home/deploy/projects/test-fastapi/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app, startup/shutdown events
│   ├── database.py       # Engine, session setup
│   ├── models.py          # SQLModel entity definitions
│   ├── schemas.py         # Pydantic schemas (Create, Update, Public)
│   ├── crud.py            # CRUD helper functions
│   └── routers/
│       ├── __init__.py
│       └── tasks.py       # Task endpoints
└── tests/
    └── test_tasks.py      # Basic CRUD tests
```

## 4. Data Model: Task

| Field | Type | Constraints |
|-------|------|-------------|
| id | int \| None | PK, auto-increment |
| title | str | Required, indexed |
| description | str \| None | Optional |
| is_completed | bool | Default: False |
| created_at | datetime | Auto-set on create |
| updated_at | datetime | Auto-update on modify |

**SQLModel Definition:**
```python
class Task(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: str | None = Field(default=None)
    is_completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

## 5. API Endpoints

| Method | Endpoint | Description | Request Body | Response |
|--------|----------|-------------|--------------|----------|
| POST | `/tasks/` | Create task | TaskCreate | TaskPublic |
| GET | `/tasks/` | List tasks | - | list[TaskPublic] |
| GET | `/tasks/{task_id}` | Get single task | - | TaskPublic |
| PATCH | `/tasks/{task_id}` | Update task | TaskUpdate | TaskPublic |
| DELETE | `/tasks/{task_id}` | Delete task | - | {"ok": true} |

### Query Parameters for List Endpoint
- `offset: int = 0` - Pagination offset
- `limit: int = 100` - Pagination limit (max 100)

### Error Handling
- 404 Not Found for non-existent task_id on GET/PATCH/DELETE

## 6. Docker Architecture

### Services
1. **postgres** - PostgreSQL 16
   - Port: 5432
   - Environment: POSTGRES_USER=postgres, POSTGRES_PASSWORD=postgres, POSTGRES_DB=tasksdb
   - Volume: postgres_data for persistence

2. **app** - FastAPI application
   - Port: 8000
   - Depends on: postgres
   - Command: uvicorn app.main:app --host 0.0.0.0 --port 8000

### Database Connection
```
postgresql://postgres:postgres@postgres:5432/tasksdb
```

## 7. Implementation Notes

### Session Management
- Sync session per request pattern
- `get_session()` dependency for FastAPI
- `SessionDep = Annotated[Session, Depends(get_session)]` type alias

### CRUD Patterns
- Create: `session.add()` → `session.commit()` → `session.refresh()`
- Read: `session.get()` for single, `select(Model).offset().limit()` for list
- Update: `sqlmodel_update(model_dump(exclude_unset=True))` for partial update
- Delete: `session.delete()` → `session.commit()`

### Startup
- `SQLModel.metadata.create_all(engine)` on startup event to create tables

## 8. Acceptance Criteria

- [ ] Docker compose up creates PostgreSQL and FastAPI services
- [ ] POST /tasks/ creates a new task and returns it with id
- [ ] GET /tasks/ returns list of tasks with pagination
- [ ] GET /tasks/{id} returns single task or 404
- [ ] PATCH /tasks/{id} updates only provided fields
- [ ] DELETE /tasks/{id} removes task and returns {"ok": true}
- [ ] Data persists in PostgreSQL volume across restarts