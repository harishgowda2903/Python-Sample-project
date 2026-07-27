"""
exceptions.py  --  Custom exception hierarchy
=================================================================
CONCEPTS DEMONSTRATED HERE:
  * Exception Handling -> defining our own exception TYPES
  * OOP                -> inheritance: a small class tree of errors

WHY custom exceptions?
Instead of raising a generic `Exception("not found")` deep inside the service
layer, we raise a *meaningful* type like `TaskNotFound`. The API layer (main.py)
then catches these specific types and turns each into the right HTTP status
code (404, 409, ...). The business logic stays free of HTTP details.
"""

from __future__ import annotations


class AppError(Exception):
    """Base class for every error our application raises on purpose.

    Catching `AppError` catches all of our custom errors at once, while each
    subclass lets us react differently when we need to.
    """
    #: default HTTP status the API layer will use for this error family
    http_status: int = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)   # store the message on the base Exception
        self.message = message


class TaskNotFound(AppError):
    """Raised when a task id does not exist."""
    http_status = 404

    def __init__(self, task_id: str) -> None:
        super().__init__(f"Task '{task_id}' was not found.")
        self.task_id = task_id


class ValidationError(AppError):
    """Raised for business-rule violations Pydantic can't express."""
    http_status = 422


class StorageError(AppError):
    """Raised when reading/writing the data file fails."""
    http_status = 500
