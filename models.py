# ─────────────────────────────────────────────
#  Task 7 – Pydantic Models
#  File: models.py
#
#  FastAPI reads these classes and turns them into
#  OpenAPI schemas under components/schemas.
# ─────────────────────────────────────────────

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


# ── Input model (what the client sends) ───────
class TodoCreate(BaseModel):
    """
    Payload required to CREATE a todo.
    The client must NOT send id / created_at — those are server-generated.
    """

    title: str = Field(
        ...,                        # ... means required
        min_length=1,
        max_length=255,
        examples=["Buy groceries"],
        description="Short title of the todo",
    )
    description: Optional[str] = Field(
        default="",
        max_length=1000,
        examples=["Milk, eggs, bread"],
        description="Optional longer description",
    )


# ── Output model (what the server returns) ────
class TodoOut(BaseModel):
    """
    A Todo item as returned by the API.
    Extends TodoCreate with server-generated fields.
    """

    id: int = Field(..., description="Auto-generated unique identifier", examples=[1])
    title: str = Field(..., examples=["Buy groceries"])
    description: str = Field(default="", examples=["Milk, eggs, bread"])
    completed: bool = Field(default=False, description="Has this todo been completed?")
    created_at: datetime = Field(
        ...,
        description="UTC timestamp when the todo was created",
        examples=["2026-06-28T10:00:00Z"],
    )

    # Allows creating TodoOut from ORM objects (future-proofing for SQLAlchemy)
    model_config = {"from_attributes": True}