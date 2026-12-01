"""Testovi REST servisa za zadatke."""

import pytest
from fastapi.testclient import TestClient

from app.main import app, storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def prazno_skladiste():
    """Pre svakog testa prazni skladište, da testovi ne zavise jedan od drugog."""
    storage.clear()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task():
    response = client.post("/tasks", json={"title": "Kupiti hleb"})
    assert response.status_code == 201
    task = response.json()
    assert task["id"] == 1
    assert task["title"] == "Kupiti hleb"
    assert task["description"] == ""
    assert task["done"] is False
    assert "created_at" in task


def test_create_task_empty_title():
    response = client.post("/tasks", json={"title": ""})
    assert response.status_code == 422


def test_list_tasks_empty():
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks():
    client.post("/tasks", json={"title": "Prvi"})
    client.post("/tasks", json={"title": "Drugi"})
    response = client.get("/tasks")
    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == ["Prvi", "Drugi"]


def test_get_task():
    client.post("/tasks", json={"title": "Prvi", "description": "Opis"})
    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Prvi"
    assert response.json()["description"] == "Opis"


def test_get_task_not_found():
    response = client.get("/tasks/99")
    assert response.status_code == 404


def test_update_task_done():
    client.post("/tasks", json={"title": "Prvi"})
    response = client.patch("/tasks/1", json={"done": True})
    assert response.status_code == 200
    assert response.json()["done"] is True


def test_update_task_keeps_other_fields():
    client.post("/tasks", json={"title": "Prvi", "description": "Opis"})
    response = client.patch("/tasks/1", json={"title": "Izmenjen"})
    assert response.status_code == 200
    task = response.json()
    assert task["title"] == "Izmenjen"
    assert task["description"] == "Opis"
    assert task["done"] is False


def test_update_task_not_found():
    response = client.patch("/tasks/99", json={"done": True})
    assert response.status_code == 404


def test_delete_task():
    client.post("/tasks", json={"title": "Prvi"})
    response = client.delete("/tasks/1")
    assert response.status_code == 204
    assert client.get("/tasks/1").status_code == 404


def test_delete_task_not_found():
    response = client.delete("/tasks/99")
    assert response.status_code == 404
