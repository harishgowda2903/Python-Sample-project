"""
storage.py  --  Persistence layer (JSON file on disk)
=================================================================
CONCEPTS DEMONSTRATED HERE:
  * File Handling      -> open()/read()/write() with a `with` context manager
  * Async basics       -> `async def` + asyncio.Lock so concurrent requests
                          don't corrupt the file
  * Exception Handling -> try/except that re-raises as our StorageError
  * Type hints, OOP    -> a Repository class encapsulating all disk access

This is deliberately a plain JSON file so the whole thing runs with zero setup
(no database to install). Swapping this class for a real DB later would not
touch any other file -- that is the benefit of isolating storage here.
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Optional

from exceptions import StorageError, TaskNotFound
from models import Task


class TaskRepository:
    """Loads/saves tasks to a JSON file. One instance is shared by the app."""

    def __init__(self, path: str | os.PathLike = "tasks_data.json") -> None:
        self._path = Path(path)
        # An asyncio.Lock ensures only one coroutine writes the file at a time.
        # Without it, two simultaneous requests could interleave writes and
        # corrupt the JSON. This is the essence of safe async I/O.
        self._lock = asyncio.Lock()
        self._cache: dict[str, Task] = {}
        self._loaded = False

    # ---------- FILE HANDLING: read ----------
    def _read_file(self) -> dict[str, Task]:
        """Synchronously read + parse the JSON file into Task objects."""
        if not self._path.exists():
            return {}
        try:
            # `with` guarantees the file is closed even if an error is raised.
            with open(self._path, "r", encoding="utf-8") as f:
                raw = json.load(f)          # parse JSON text -> Python list
        except (OSError, json.JSONDecodeError) as exc:
            # Catch the low-level error and re-raise as OUR domain error.
            raise StorageError(f"Could not read data file: {exc}") from exc
        return {item["id"]: Task.from_dict(item) for item in raw}

    # ---------- FILE HANDLING: write ----------
    def _write_file(self) -> None:
        """Atomically write the in-memory cache back to disk."""
        try:
            tmp = self._path.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump([t.to_dict() for t in self._cache.values()], f, indent=2)
            os.replace(tmp, self._path)     # atomic swap; never a half-written file
        except OSError as exc:
            raise StorageError(f"Could not write data file: {exc}") from exc

    # ---------- ASYNC public API ----------
    async def _ensure_loaded(self) -> None:
        """Load from disk once on first use (lazy initialisation)."""
        if not self._loaded:
            async with self._lock:
                if not self._loaded:               # double-check inside the lock
                    self._cache = self._read_file()
                    self._loaded = True

    async def list(self) -> list[Task]:
        await self._ensure_loaded()
        return list(self._cache.values())

    async def get(self, task_id: str) -> Task:
        await self._ensure_loaded()
        task = self._cache.get(task_id)
        if task is None:
            raise TaskNotFound(task_id)            # bubbles up to the API layer
        return task

    async def add(self, task: Task) -> Task:
        await self._ensure_loaded()
        async with self._lock:                     # serialise the write
            self._cache[task.id] = task
            self._write_file()
        return task

    async def update(self, task: Task) -> Task:
        await self._ensure_loaded()
        async with self._lock:
            self._cache[task.id] = task
            self._write_file()
        return task

    async def delete(self, task_id: str) -> None:
        await self._ensure_loaded()
        async with self._lock:
            if task_id not in self._cache:
                raise TaskNotFound(task_id)
            del self._cache[task_id]
            self._write_file()
