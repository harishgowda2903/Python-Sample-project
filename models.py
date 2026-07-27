"""
models.py  --  Domain models
=================================================================
CONCEPTS DEMONSTRATED HERE:
  * Dataclasses        -> @dataclass turns a class into a data container
  * OOP                -> classes, encapsulation, methods, inheritance (Enum)
  * Type hints         -> every field and method is annotated
  * Enums              -> a controlled set of allowed values
  * Modules            -> this file is a *module*; other files `import models`

A "model" is the in-memory representation of one row of data (one To-Do task).
Keep it separate from the API layer so the same object can be reused anywhere.
"""

from __future__ import annotations  # lets us reference types before they exist

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional


# ----------------------------------------------------------------------
# ENUMS  (OOP: `Status` inherits from `Enum`)
# An Enum restricts a value to a fixed set of named options. Trying to set
# an invalid status becomes impossible instead of being a silent typo bug.
# ----------------------------------------------------------------------
class Status(str, Enum):
    """Lifecycle of a task. Inheriting from `str` makes it JSON-friendly."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# ----------------------------------------------------------------------
# HELPER FUNCTION  (Functions: small, reusable, single responsibility)
# ----------------------------------------------------------------------
def _now() -> datetime:
    """Return the current UTC time. Centralised so every timestamp is consistent."""
    return datetime.now(timezone.utc)


# ----------------------------------------------------------------------
# DATACLASS  (Dataclasses + OOP + type hints all at once)
# `@dataclass` auto-generates __init__, __repr__, __eq__ for us, so we only
# describe the *fields*. `field(default_factory=...)` gives each instance its
# own fresh default (never share a mutable default between instances!).
# ----------------------------------------------------------------------
@dataclass
class Task:
    """One To-Do item."""

    title: str                                   # required field
    description: str = ""                        # field with a default
    status: Status = Status.TODO
    priority: Priority = Priority.MEDIUM
    due_date: Optional[datetime] = None          # Optional == "datetime or None"

    # Auto-generated fields use default_factory so they compute per-instance:
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    created_at: datetime = field(default_factory=_now)
    updated_at: datetime = field(default_factory=_now)

    # ---- METHODS (OOP: behaviour that belongs with the data) ----
    def mark_done(self) -> None:
        """Encapsulated state change: flip status and bump the timestamp."""
        self.status = Status.DONE
        self.touch()

    def touch(self) -> None:
        """Update the 'last modified' timestamp."""
        self.updated_at = _now()

    def to_dict(self) -> dict[str, Any]:
        """Serialise to a plain dict (datetimes -> ISO strings) for JSON/files."""
        data = asdict(self)
        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        data["due_date"] = self.due_date.isoformat() if self.due_date else None
        # Enums serialise to their .value because they subclass str/Enum:
        data["status"] = self.status.value
        data["priority"] = self.priority.value
        return data

    # ---- CLASSMETHOD (alternative constructor: build a Task from a dict) ----
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        """Rebuild a Task from stored JSON. Used when loading the file."""
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            status=Status(data.get("status", "todo")),
            priority=Priority(data.get("priority", "medium")),
            due_date=(
                datetime.fromisoformat(data["due_date"])
                if data.get("due_date")
                else None
            ),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
        )
