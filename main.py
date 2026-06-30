# ─────────────────────────────────────────────
#  Task 7 – Todo API  (FastAPI + OpenAPI/Swagger)
#  File: main.py
# ─────────────────────────────────────────────

from fastapi import FastAPI, HTTPException, Query
from typing import List
from datetime import datetime, timezone

from models import TodoCreate, TodoOut

# ── App instance ──────────────────────────────
app = FastAPI(
    title="Todo API",
    description="A toy Todo API that demonstrates OpenAPI spec auto-generation by FastAPI.",
    version="1.0.0",
    contact={"name": "Intern 7"},
    license_info={"name": "MIT"},
)

# ── In-memory "database" ──────────────────────
# Real projects use SQLAlchemy + PostgreSQL / SQLite.
# We use a plain dict so the focus stays on OpenAPI concepts.
_db: dict[int, dict] = {}
_counter: int = 0


# ══════════════════════════════════════════════
#  ROUTES
# ══════════════════════════════════════════════

# ── 1. List all todos ─────────────────────────
@app.get(
    "/todos",
    response_model=List[TodoOut],
    tags=["todos"],
    summary="List all todos",
    operation_id="list_todos",
)
def list_todos(
    skip: int = Query(default=0, ge=0, description="Records to skip"),
    limit: int = Query(default=10, ge=1, le=100, description="Max records to return"),
):
    """
    Return a paginated list of all todo items.

    - **skip**: how many records to skip from the start (default 0)
    - **limit**: maximum number of records to return (default 10, max 100)
    """
    items = list(_db.values())
    return items[skip : skip + limit]


# ── 2. Create a todo ──────────────────────────
@app.post(
    "/todos",
    response_model=TodoOut,
    status_code=201,
    tags=["todos"],
    summary="Create a new todo",
    operation_id="create_todo",
)
def create_todo(payload: TodoCreate):
    """
    Create a new todo item.

    - **title** (required): short title for the todo
    - **description** (optional): longer details
    """
    global _counter
    _counter += 1
    item = {
        "id": _counter,
        **payload.model_dump(),
        "completed": False,
        "created_at": datetime.now(timezone.utc),
    }
    _db[_counter] = item
    return item


# ── 3. Get a single todo ──────────────────────
@app.get(
    "/todos/{todo_id}",
    response_model=TodoOut,
    tags=["todos"],
    summary="Get a todo by ID",
    operation_id="get_todo",
)
def get_todo(todo_id: int):
    """
    Fetch a single todo item by its **id**.

    Returns 404 if the item does not exist.
    """
    if todo_id not in _db:
        raise HTTPException(
            status_code=404,
            detail=f"Todo with id {todo_id} not found",
        )
    return _db[todo_id]


# ── 4. Delete a todo ──────────────────────────
@app.delete(
    "/todos/{todo_id}",
    status_code=204,
    tags=["todos"],
    summary="Delete a todo by ID",
    operation_id="delete_todo",
)
def delete_todo(todo_id: int):
    """
    Delete a todo item by its **id**.

    Returns 204 (no content) on success.
    Returns 404 if the item does not exist.
    """
    if todo_id not in _db:
        raise HTTPException(
            status_code=404,
            detail=f"Todo with id {todo_id} not found",
        )
    del _db[todo_id]
    # FastAPI automatically returns 204 with no body