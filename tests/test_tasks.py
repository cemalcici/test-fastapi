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
