from fastapi import APIRouter, HTTPException, status
from typing import List

from app.database import SessionDep
from app.models import Task
from app.schemas import TaskCreate, TaskUpdate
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
