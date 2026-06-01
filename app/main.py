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
