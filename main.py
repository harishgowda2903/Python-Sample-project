"""
main.py  --  FastAPI application (the REST API)
=================================================================
CONCEPTS DEMONSTRATED HERE:
  * REST API (FastAPI) -> GET/POST/PATCH/DELETE endpoints
  * Async basics       -> every endpoint is `async def`
  * Exception Handling -> one handler maps our AppError -> HTTP responses
  * Type hints         -> params + return types drive validation & docs
  * Modules            -> this file wires together every other module

RUN IT:
    uvicorn main:app --reload
Then open http://127.0.0.1:8000/docs for interactive Swagger UI.

REST recap (the "verbs"):
    GET    /tasks        -> list          (read many)
    POST   /tasks        -> create        (add one)
    GET    /tasks/{id}   -> read one
    PATCH  /tasks/{id}   -> partial update
    POST   /tasks/{id}/complete -> action
    DELETE /tasks/{id}   -> remove
"""

from __future__ import annotations

from typing import Optional

from fastapi import Depends, FastAPI, Query, Request, Response, status
from fastapi.responses import JSONResponse

from exceptions import AppError
from models import Priority, Status
from schemas import TaskCreate, TaskList, TaskOut, TaskUpdate
from services import TaskService
from storage import TaskRepository

# ----------------------------------------------------------------------
# App + dependency wiring
# ----------------------------------------------------------------------
app = FastAPI(
    title="To-Do REST API",
    version="1.0.0",
    description="A teaching project that maps Python fundamentals to a real API.",
)

# Build the layers once and reuse them (simple singleton dependency injection).
_repo = TaskRepository("tasks_data.json")
_service = TaskService(_repo)


def get_service() -> TaskService:
    """FastAPI 'dependency': anything that needs the service asks for it here.
    In tests you can override this to inject a fake service."""
    return _service


# ----------------------------------------------------------------------
# GLOBAL EXCEPTION HANDLER
# Any AppError raised anywhere below becomes a clean JSON error with the
# right status code. This is why the service/storage layers never import
# FastAPI -- the HTTP mapping lives here in one place.
# ----------------------------------------------------------------------
@app.exception_handler(AppError)
async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.http_status,
        content={"error": exc.__class__.__name__, "detail": exc.message},
    )


# ----------------------------------------------------------------------
# ENDPOINTS
# ----------------------------------------------------------------------
@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    """Liveness probe -- handy for checking the server is up."""
    return {"status": "ok"}


@app.get("/tasks", response_model=TaskList, tags=["tasks"])
async def list_tasks(
    status_filter: Optional[Status] = Query(None, alias="status"),
    priority: Optional[Priority] = None,
    service: TaskService = Depends(get_service),
) -> TaskList:
    tasks = await service.list_tasks(status=status_filter, priority=priority)
    items = [TaskOut(**t.to_dict()) for t in tasks]
    return TaskList(count=len(items), items=items)


@app.post("/tasks", response_model=TaskOut,
          status_code=status.HTTP_201_CREATED, tags=["tasks"])
async def create_task(
    payload: TaskCreate,                         # FastAPI validates the JSON body
    service: TaskService = Depends(get_service),
) -> TaskOut:
    task = await service.create_task(payload)
    return TaskOut(**task.to_dict())


@app.get("/tasks/{task_id}", response_model=TaskOut, tags=["tasks"])
async def get_task(
    task_id: str,
    service: TaskService = Depends(get_service),
) -> TaskOut:
    task = await service.get_task(task_id)       # raises TaskNotFound -> 404
    return TaskOut(**task.to_dict())


@app.patch("/tasks/{task_id}", response_model=TaskOut, tags=["tasks"])
async def update_task(
    task_id: str,
    payload: TaskUpdate,
    service: TaskService = Depends(get_service),
) -> TaskOut:
    task = await service.update_task(task_id, payload)
    return TaskOut(**task.to_dict())


@app.post("/tasks/{task_id}/complete", response_model=TaskOut, tags=["tasks"])
async def complete_task(
    task_id: str,
    service: TaskService = Depends(get_service),
) -> TaskOut:
    task = await service.complete_task(task_id)
    return TaskOut(**task.to_dict())


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT,
            tags=["tasks"])
async def delete_task(
    task_id: str,
    service: TaskService = Depends(get_service),
):
    # NOTE: no `-> None` return annotation here. FastAPI would turn that
    # annotation into a response body, which a 204 "No Content" status forbids
    # (raising: "Status code 204 must not have a response body").
    # Instead we return an explicit empty Response with the 204 status.
    await service.delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
