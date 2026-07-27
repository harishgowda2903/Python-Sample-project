"""
schemas.py  --  API request/response contracts (Pydantic)
=================================================================
CONCEPTS DEMONSTRATED HERE:
  * Type hints     -> Pydantic uses them to validate and convert data
  * OOP            -> each schema is a class inheriting from BaseModel
  * Modules        -> imported by main.py

WHY separate `schemas` from `models`?
  - `models.Task`  = how we store/represent data internally.
  - `schemas.*`    = the exact shape of JSON the API accepts and returns.
Keeping them apart means you can change the database without breaking the API
contract, and you never accidentally leak internal fields to the outside world.

FastAPI reads these classes to:
  - validate incoming JSON automatically (returns 422 on bad input),
  - generate interactive docs at /docs,
  - serialise responses.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from models import Priority, Status


# ---- INPUT schema: what the client must send to CREATE a task ----
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200,
                       description="Short name of the task (required).")
    description: str = Field("", max_length=2000)
    priority: Priority = Priority.MEDIUM
    due_date: Optional[datetime] = None


# ---- INPUT schema for UPDATE: every field optional (partial update / PATCH) ----
class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[Status] = None
    priority: Optional[Priority] = None
    due_date: Optional[datetime] = None


# ---- OUTPUT schema: exactly what the API returns for a task ----
class TaskOut(BaseModel):
    id: str
    title: str
    description: str
    status: Status
    priority: Priority
    due_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime


# ---- A tiny wrapper schema for list responses ----
class TaskList(BaseModel):
    count: int
    items: list[TaskOut]
