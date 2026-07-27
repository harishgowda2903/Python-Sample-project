"""
test_api.py  --  End-to-end tests using FastAPI's TestClient
=================================================================
CONCEPTS DEMONSTRATED HERE:
  * Functions          -> each `test_*` is a function pytest auto-discovers
  * Exception Handling -> we assert the API returns 404 for a missing task
  * Modules            -> imports the `app` object from main.py

RUN IT:
    pytest -v
The TestClient runs the whole async app in-process -- no server needed.
"""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_create_and_get_task():
    r = client.post("/tasks", json={"title": "Write docs", "priority": "high"})
    assert r.status_code == 201
    task = r.json()
    assert task["title"] == "Write docs"
    assert task["status"] == "todo"

    task_id = task["id"]
    r2 = client.get(f"/tasks/{task_id}")
    assert r2.status_code == 200
    assert r2.json()["id"] == task_id


def test_complete_and_list_filter():
    created = client.post("/tasks", json={"title": "Ship it"}).json()
    r = client.post(f"/tasks/{created['id']}/complete")
    assert r.status_code == 200
    assert r.json()["status"] == "done"

    r2 = client.get("/tasks", params={"status": "done"})
    assert r2.status_code == 200
    assert any(t["id"] == created["id"] for t in r2.json()["items"])


def test_update_task():
    created = client.post("/tasks", json={"title": "Draft"}).json()
    r = client.patch(f"/tasks/{created['id']}", json={"title": "Final draft"})
    assert r.status_code == 200
    assert r.json()["title"] == "Final draft"


def test_missing_task_returns_404():
    r = client.get("/tasks/does-not-exist")
    assert r.status_code == 404
    assert r.json()["error"] == "TaskNotFound"


def test_validation_rejects_untitled():
    r = client.post("/tasks", json={"title": "untitled"})
    assert r.status_code == 422


def test_delete_task():
    created = client.post("/tasks", json={"title": "Temp"}).json()
    r = client.delete(f"/tasks/{created['id']}")
    assert r.status_code == 204
    assert client.get(f"/tasks/{created['id']}").status_code == 404
