# ─────────────────────────────────────────────
#  Task 7 – Tests
#  File: test_main.py
#
#  Run with:  pytest test_main.py -v
# ─────────────────────────────────────────────

import pytest
from fastapi.testclient import TestClient
from main import app, _db, _counter

# TestClient lets us call our FastAPI app without a real server
client = TestClient(app)


# ── Helper: reset state between tests ─────────
@pytest.fixture(autouse=True)
def reset_db():
    """Clear in-memory DB before every test."""
    import main
    main._db.clear()
    main._counter = 0
    yield


# ══════════════════════════════════════════════
#  POST /todos  – Create
# ══════════════════════════════════════════════

def test_create_todo_success():
    response = client.post("/todos", json={"title": "Buy milk"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Buy milk"
    assert data["completed"] is False
    assert "created_at" in data


def test_create_todo_with_description():
    response = client.post("/todos", json={"title": "Study", "description": "Read Ch.5"})
    assert response.status_code == 201
    assert response.json()["description"] == "Read Ch.5"


def test_create_todo_missing_title():
    # title is required – should get 422 Unprocessable Entity
    response = client.post("/todos", json={"description": "No title here"})
    assert response.status_code == 422


def test_create_todo_empty_title():
    # min_length=1 on title
    response = client.post("/todos", json={"title": ""})
    assert response.status_code == 422


# ══════════════════════════════════════════════
#  GET /todos  – List
# ══════════════════════════════════════════════

def test_list_todos_empty():
    response = client.get("/todos")
    assert response.status_code == 200
    assert response.json() == []


def test_list_todos_returns_all():
    client.post("/todos", json={"title": "Task A"})
    client.post("/todos", json={"title": "Task B"})
    response = client.get("/todos")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_todos_pagination():
    for i in range(5):
        client.post("/todos", json={"title": f"Task {i}"})
    # skip=2, limit=2 → items 3 and 4
    response = client.get("/todos?skip=2&limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_todos_invalid_limit():
    # limit must be >= 1
    response = client.get("/todos?limit=0")
    assert response.status_code == 422


# ══════════════════════════════════════════════
#  GET /todos/{todo_id}  – Fetch one
# ══════════════════════════════════════════════

def test_get_todo_success():
    client.post("/todos", json={"title": "Fetch me"})
    response = client.get("/todos/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Fetch me"


def test_get_todo_not_found():
    response = client.get("/todos/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# ══════════════════════════════════════════════
#  DELETE /todos/{todo_id}
# ══════════════════════════════════════════════

def test_delete_todo_success():
    client.post("/todos", json={"title": "Delete me"})
    response = client.delete("/todos/1")
    assert response.status_code == 204

    # Verify it's gone
    get_response = client.get("/todos/1")
    assert get_response.status_code == 404


def test_delete_todo_not_found():
    response = client.delete("/todos/999")
    assert response.status_code == 404


# ══════════════════════════════════════════════
#  OpenAPI spec endpoint
# ══════════════════════════════════════════════

def test_openapi_schema_is_accessible():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "Todo API"
    # All 4 routes must be in paths
    assert "/todos" in schema["paths"]
    assert "/todos/{todo_id}" in schema["paths"]


def test_swagger_ui_is_accessible():
    response = client.get("/docs")
    assert response.status_code == 200