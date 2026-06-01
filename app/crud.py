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
