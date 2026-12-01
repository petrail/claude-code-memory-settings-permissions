"""REST servis za zadatke (to-do lista)."""

from fastapi import FastAPI, HTTPException, Response, status

from app.models import Task, TaskCreate, TaskUpdate
from app.storage import TaskStorage

app = FastAPI(title="Zadaci", version="1.0.0")
storage = TaskStorage()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate) -> Task:
    return storage.create(data)


@app.get("/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    return storage.list_all()


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    task = storage.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Zadatak ne postoji")
    return task


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, data: TaskUpdate) -> Task:
    task = storage.update(task_id, data)
    if task is None:
        raise HTTPException(status_code=404, detail="Zadatak ne postoji")
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> Response:
    if not storage.delete(task_id):
        raise HTTPException(status_code=404, detail="Zadatak ne postoji")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
