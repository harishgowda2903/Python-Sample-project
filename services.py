"""
services.py  --  Business logic layer
=================================================================
CONCEPTS DEMONSTRATED HERE:
  * Functions / methods -> each does one clear job
  * OOP                 -> TaskService wraps the repository and adds rules
  * Async basics        -> service methods are async and await the repo
  * Type hints          -> full annotations for editor help + safety

The service sits between the API (main.py) and storage (storage.py).
Rule of thumb: the API layer handles HTTP; the service layer handles *logic*;
the storage layer handles *persistence*. Each layer only knows the one below it.
"""

from __future__ import annotations

from typing import Optional

from exceptions import ValidationError
from models import Priority, Status, Task
from schemas import TaskCreate, TaskUpdate
from storage import TaskRepository


class TaskService:
    def __init__(self, repo: TaskRepository) -> None:
        self._repo = repo

    async def list_tasks(
        self,
        status: Optional[Status] = None,
        priority: Optional[Priority] = None,
    ) -> list[Task]:
        """Return all tasks, optionally filtered. Filtering is done in Python
        here for simplicity (a real DB would filter in the query)."""
        tasks = await self._repo.list()
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        if priority is not None:
            tasks = [t for t in tasks if t.priority == priority]
        # Sort: highest priority first, then newest first.
        order = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}
        return sorted(tasks, key=lambda t: (order[t.priority], -t.created_at.timestamp()))

    async def get_task(self, task_id: str) -> Task:
        return await self._repo.get(task_id)   # raises TaskNotFound if missing

    async def create_task(self, data: TaskCreate) -> Task:
        # Example of a business rule Pydantic can't express on its own:
        if data.title.strip().lower() == "untitled":
            raise ValidationError("Task title 'untitled' is not allowed.")
        task = Task(
            title=data.title.strip(),
            description=data.description,
            priority=data.priority,
            due_date=data.due_date,
        )
        return await self._repo.add(task)

    async def update_task(self, task_id: str, data: TaskUpdate) -> Task:
        task = await self._repo.get(task_id)
        # Apply only the fields the client actually sent (partial update):
        if data.title is not None:
            task.title = data.title.strip()
        if data.description is not None:
            task.description = data.description
        if data.status is not None:
            task.status = data.status
        if data.priority is not None:
            task.priority = data.priority
        if data.due_date is not None:
            task.due_date = data.due_date
        task.touch()                            # method call updates timestamp
        return await self._repo.update(task)

    async def complete_task(self, task_id: str) -> Task:
        task = await self._repo.get(task_id)
        task.mark_done()                        # OOP: behaviour lives on the model
        return await self._repo.update(task)

    async def delete_task(self, task_id: str) -> None:
        await self._repo.delete(task_id)
