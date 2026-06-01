# Task CRUD API Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dockerized FastAPI CRUD API for Task entity with PostgreSQL persistence

**Architecture:** FastAPI + SQLModel (ORM+validation) + PostgreSQL via docker-compose. Sync session-per-request pattern with dependency injection.

**Tech Stack:** FastAPI, SQLModel, PostgreSQL 16, psycopg2-binary, Uvicorn

---

## File Structure

| File | Purpose |
|------|---------|
| `docker-compose.yml` | PostgreSQL + App services |
| `Dockerfile` | Python app container |
| `requirements.txt` | Python dependencies |
| `app/__init__.py` | Package marker |
| `app/main.py` | FastAPI app, startup/shutdown, route registration |
| `app/database.py` | Engine, session setup |
| `app/models.py` | SQLModel Task entity |
| `app/schemas.py` | Pydantic schemas (Create, Update, Public) |
| `app/crud.py` | CRUD helper functions |
| `app/routers/__init__.py` | Router package marker |
| `app/routers/tasks.py` | Task endpoints |
| `tests/__init__.py` | Test package marker |
| `tests/test_tasks.py` | CRUD tests |

---

## Task 1: Project Setup (Files)

**Files:**
- Create: `requirements.txt`
- Create: `Dockerfile`
- Create: `docker-compose.yml`

- [ ] **Step 1: Create requirements.txt**

```
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
sqlmodel>=0.0.22
psycopg2-binary>=2.9.9
pytest>=8.0.0
httpx>=0.27.0
```

- [ ] **Step 2: Create Dockerfile**

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 3: Create docker-compose.yml**

```yaml
version: '3.8'
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: tasksdb
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:postgres@postgres:5432/tasksdb
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./app:/app/app

volumes:
  postgres_data:
```

- [ ] **Step 4: Commit**

```bash
git add requirements.txt Dockerfile docker-compose.yml
git commit -m "feat: add project setup files"
```

---

## Task 2: App Package Structure

**Files:**
- Create: `app/__init__.py`
- Create: `app/database.py`
- Create: `app/models.py`

- [ ] **Step 1: Create app/__init__.py**

```python
"""Task CRUD API application."""
```

- [ ] **Step 2: Create app/database.py**

```python
import os
from sqlmodel import Session, create_engine
from typing import Annotated
from fastapi import Depends

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/tasksdb"
)

engine = create_engine(DATABASE_URL, echo=True)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
```

- [ ] **Step 3: Create app/models.py**

```python
from sqlmodel import Field, SQLModel
from datetime import datetime
from typing import Optional


class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    description: Optional[str] = Field(default=None)
    is_completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

- [ ] **Step 4: Commit**

```bash
git add app/__init__.py app/database.py app/models.py
git commit -m "feat: add app package structure and database setup"
```

---

## Task 3: Schemas

**Files:**
- Create: `app/schemas.py`

- [ ] **Step 1: Create app/schemas.py**

```python
from sqlmodel import Field, SQLModel
from datetime import datetime
from typing import Optional


class TaskBase(SQLModel):
    title: str = Field(index=True)
    description: Optional[str] = Field(default=None)
    is_completed: bool = Field(default=False)


class TaskCreate(TaskBase):
    pass


class TaskUpdate(SQLModel):
    title: Optional[str] = Field(default=None)
    description: Optional[str] = Field(default=None)
    is_completed: Optional[bool] = Field(default=None)


class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

- [ ] **Step 2: Commit**

```bash
git add app/schemas.py
git commit -m "feat: add Pydantic schemas for Task"
```

---

## Task 4: CRUD Helpers

**Files:**
- Create: `app/crud.py`

- [ ] **Step 1: Create app/crud.py**

```python
from sqlmodel import select
from sqlalchemy.orm import Session
from typing import Optional, List

from app.models import Task
from app.schemas import TaskCreate, TaskUpdate


def create_task(session: Session, task_data: TaskCreate) -> Task:
    task = Task.model_validate(task_data)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def get_task(session: Session, task_id: int) -> Optional[Task]:
    return session.get(Task, task_id)


def get_tasks(session: Session, offset: int = 0, limit: int = 100) -> List[Task]:
    return session.exec(select(Task).offset(offset).limit(limit)).all()


def update_task(session: Session, task_id: int, task_data: TaskUpdate) -> Optional[Task]:
    task = session.get(Task, task_id)
    if not task:
        return None
    task.sqlmodel_update(task_data.model_dump(exclude_unset=True))
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def delete_task(session: Session, task_id: int) -> bool:
    task = session.get(Task, task_id)
    if not task:
        return False
    session.delete(task)
    session.commit()
    return True
```

- [ ] **Step 2: Commit**

```bash
git add app/crud.py
git commit -m "feat: add CRUD helper functions"
```

---

## Task 5: Task Router (API Endpoints)

**Files:**
- Create: `app/routers/__init__.py`
- Create: `app/routers/tasks.py`

- [ ] **Step 1: Create app/routers/__init__.py**

```python
"""Task router."""
```

- [ ] **Step 2: Create app/routers/tasks.py**

```python
from fastapi import APIRouter, HTTPException, status
from typing import List

from app.database import SessionDep
from app.schemas import Task, TaskCreate, TaskUpdate
from app import crud

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_data: TaskCreate, session: SessionDep):
    return crud.create_task(session, task_data)


@router.get("/", response_model=List[Task])
def list_tasks(session: SessionDep, offset: int = 0, limit: int = 100):
    return crud.get_tasks(session, offset=offset, limit=limit)


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, session: SessionDep):
    task = crud.get_task(session, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: int, task_data: TaskUpdate, session: SessionDep):
    task = crud.update_task(session, task_id, task_data)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/{task_id}")
def delete_task(task_id: int, session: SessionDep):
    success = crud.delete_task(session, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"ok": True}
```

- [ ] **Step 3: Commit**

```bash
git add app/routers/__init__.py app/routers/tasks.py
git commit -m "feat: add Task API endpoints"
```

---

## Task 6: Main Application

**Files:**
- Create: `app/main.py`

- [ ] **Step 1: Create app/main.py**

```python
from fastapi import FastAPI
from sqlmodel import SQLModel

from app.database import engine
from app.routers.tasks import router as tasks_router


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def shutdown_db():
    engine.dispose()


app = FastAPI(title="Task CRUD API", version="1.0.0")


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.on_event("shutdown")
def on_shutdown():
    shutdown_db()


app.include_router(tasks_router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

- [ ] **Step 2: Commit**

```bash
git add app/main.py
git commit -m "feat: add FastAPI main application"
```

---

## Task 7: Tests

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/test_tasks.py`

- [ ] **Step 1: Create tests/__init__.py**

```python
"""Tests package."""
```

- [ ] **Step 2: Create tests/test_tasks.py**

```python
import pytest
from httpx import AsyncClient, ASGITransport
from sqlmodel import SQLModel

from app.main import app
from app.database import engine


@pytest.fixture(autouse=True)
def setup_db():
    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)


@pytest.fixture
def client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_create_task(client):
    response = await client.post("/tasks/", json={"title": "Test Task"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["is_completed"] is False
    assert "id" in data


@pytest.mark.asyncio
async def test_list_tasks(client):
    await client.post("/tasks/", json={"title": "Task 1"})
    await client.post("/tasks/", json={"title": "Task 2"})
    response = await client.get("/tasks/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_get_task(client):
    create_response = await client.post("/tasks/", json={"title": "Get Me"})
    task_id = create_response.json()["id"]
    response = await client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Get Me"


@pytest.mark.asyncio
async def test_get_task_not_found(client):
    response = await client.get("/tasks/9999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_task(client):
    create_response = await client.post("/tasks/", json={"title": "Old Title"})
    task_id = create_response.json()["id"]
    response = await client.patch(f"/tasks/{task_id}", json={"title": "New Title", "is_completed": True})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Title"
    assert data["is_completed"] is True


@pytest.mark.asyncio
async def test_delete_task(client):
    create_response = await client.post("/tasks/", json={"title": "Delete Me"})
    task_id = create_response.json()["id"]
    response = await client.delete(f"/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    get_response = await client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404
```

- [ ] **Step 3: Commit**

```bash
git add tests/__init__.py tests/test_tasks.py
git commit -m "feat: add CRUD tests"
```

---

## Task 8: Verify Implementation

**Files:**
- None (verification only)

- [ ] **Step 1: Build and start services**

```bash
docker compose up --build -d
```

- [ ] **Step 2: Wait for services to be healthy**

```bash
docker compose ps
```

Expected output: Both postgres and app should show "Up" status.

- [ ] **Step 3: Check health endpoint**

```bash
curl http://localhost:8000/health
```

Expected: `{"status":"healthy"}`

- [ ] **Step 4: Run CRUD tests**

```bash
docker compose exec app pytest /app/tests/test_tasks.py -v
```

Expected: All tests pass.

- [ ] **Step 5: Manual API verification**

```bash
# Create task
curl -X POST http://localhost:8000/tasks/ -H "Content-Type: application/json" -d '{"title":"My First Task","description":"Test description"}'

# List tasks
curl http://localhost:8000/tasks/

# Get single task (replace ID)
curl http://localhost:8000/tasks/1

# Update task
curl -X PATCH http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d '{"is_completed":true}'

# Delete task
curl -X DELETE http://localhost:8000/tasks/1
```

- [ ] **Step 6: Tear down**

```bash
docker compose down -v
```

---

## Spec Coverage Checklist

- [x] PostgreSQL 16 with docker-compose
- [x] FastAPI + SQLModel stack
- [x] Task entity with all fields (id, title, description, is_completed, created_at, updated_at)
- [x] CRUD endpoints (POST, GET, GET/{id}, PATCH, DELETE)
- [x] Pagination on list endpoint (offset, limit)
- [x] 404 handling for non-existent tasks
- [x] Persistent volume for PostgreSQL
- [x] Health check endpoint
- [x] Unit tests for all CRUD operations

---

**Plan complete and saved to `docs/superpowers/plans/2026-06-01-task-crud-plan.md`.**

Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach?