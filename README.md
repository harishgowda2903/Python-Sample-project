# To-Do REST API — Python Fundamentals, End to End

A small but complete **FastAPI** project built as a learning tool. Every Python
concept you listed is demonstrated in real, running code and pointed to below.

The code is heavily commented — open each file and read top to bottom. This
README is the step-by-step guide: how to set the project up, run it, and where
each concept lives.

---

## 1. The files (and which concept each one teaches)

| File | Concepts it demonstrates |
|------|--------------------------|
| `models.py` | Dataclasses, OOP, Enums, Type hints, Modules |
| `schemas.py` | Type hints, OOP (Pydantic), API contracts |
| `exceptions.py` | Exception handling, OOP (inheritance) |
| `storage.py` | **File handling**, **Async basics**, Exceptions |
| `services.py` | Functions, OOP, Async, Type hints |
| `main.py` | **REST API (FastAPI)**, Async, Exception handling |
| `test_api.py` | Functions, testing, Exceptions |
| `requirements.txt` | **pip**, reproducible installs |

The project uses a **layered design** — each layer only talks to the one below it:

```
HTTP request
   │
   ▼
main.py      (REST layer   — FastAPI endpoints, HTTP status codes)
   │
   ▼
services.py  (logic layer  — business rules)
   │
   ▼
storage.py   (data layer   — reads/writes a JSON file)
   │
   ▼
tasks_data.json   (the "database", created on first write)
```

Why bother with layers? You can swap the JSON file for a real database by
rewriting only `storage.py`. Nothing else changes. That separation *is* the
lesson.

---

## 2. Step-by-step: from zero to a running API

### Step 0 — Have Python 3.10+ installed
```bash
python --version      # should say 3.10 or newer (we use `list[int]` style hints)
```

### Step 1 — Create a **virtual environment**
A venv is an isolated Python just for this project, so its packages never
clash with other projects or your system Python.

```bash
# from inside the project folder:
python -m venv .venv
```

Activate it:
```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Windows (cmd)
.venv\Scripts\activate.bat
# macOS / Linux
source .venv/bin/activate
```
Your prompt now shows `(.venv)`. To leave later: `deactivate`.

### Step 2 — Install dependencies with **pip**
`pip` is Python's package installer. `requirements.txt` pins exact versions so
the install is reproducible on any machine.

```bash
pip install -r requirements.txt
```

### Step 3 — Run the API server
`uvicorn` is the ASGI server that runs async FastAPI apps. `main:app` means
"the `app` object inside `main.py`". `--reload` restarts on code changes.

```bash
uvicorn main:app --reload
```
You should see: `Uvicorn running on http://127.0.0.1:8000`.

### Step 4 — Open the interactive docs
Go to **http://127.0.0.1:8000/docs**. FastAPI auto-generates a Swagger UI from
your type hints and schemas. You can create and delete tasks right there — no
extra tools needed.

### Step 5 — Try it from the command line
```bash
# create a task
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Learn FastAPI", "priority": "high"}'

# list tasks
curl http://127.0.0.1:8000/tasks

# complete a task (use the id returned above)
curl -X POST http://127.0.0.1:8000/tasks/<ID>/complete

# delete it
curl -X DELETE http://127.0.0.1:8000/tasks/<ID>
```

### Step 6 — Run the tests
```bash
pytest -v
```
The tests spin up the whole app in-process and exercise every endpoint,
including the 404 and validation error paths.

---

## 3. The API at a glance (REST design)

REST maps HTTP *verbs* onto actions against *resources* (here, `tasks`):

| Method | Path | Meaning | Success code |
|--------|------|---------|--------------|
| `GET` | `/tasks` | list all (filter by `?status=` / `?priority=`) | 200 |
| `POST` | `/tasks` | create one | 201 |
| `GET` | `/tasks/{id}` | read one | 200 |
| `PATCH` | `/tasks/{id}` | partial update | 200 |
| `POST` | `/tasks/{id}/complete` | mark done | 200 |
| `DELETE` | `/tasks/{id}` | remove | 204 |
| `GET` | `/health` | server liveness | 200 |

Error responses are consistent JSON, e.g. a missing id returns
`404` with `{"error": "TaskNotFound", "detail": "..."}`.

---

## 4. Concept-by-concept map (where to look)

**Syntax** — Idiomatic Python throughout: f-strings, list/dict comprehensions
(`[t for t in tasks if ...]` in `services.py`), `with` blocks, ternary
expressions, keyword arguments.

**OOP** — Classes with data + behaviour: `Task` (`models.py`) holds fields and
methods like `mark_done()`; `TaskRepository`, `TaskService` encapsulate their
own state; the exception classes form an inheritance tree.

**Functions** — Small single-purpose functions: `_now()` in `models.py`,
`get_service()` in `main.py`, every service method. Note default arguments and
type-annotated signatures.

**Modules** — The project is split into importable modules. See any
`from models import Task` line — that is one module using another.

**Virtual Environments** — Step 1 above (`python -m venv .venv`). Keeps this
project's packages isolated.

**pip** — Step 2 (`pip install -r requirements.txt`). Installs FastAPI,
uvicorn, pydantic, pytest.

**Exception Handling** — Custom exception hierarchy in `exceptions.py`;
`try/except ... raise ... from exc` in `storage.py`; one global handler in
`main.py` turns each error type into the right HTTP status.

**File Handling** — `storage.py` uses `open(...)` inside `with` blocks,
`json.load` / `json.dump`, and an atomic `os.replace` so the file is never left
half-written.

**Async basics** — `async def` endpoints in `main.py`; `await`ed service and
repo calls; an `asyncio.Lock` in `storage.py` prevents concurrent writes from
corrupting the file.

**Type hints** — Everywhere: `-> Task`, `Optional[datetime]`, `list[TaskOut]`,
`dict[str, Any]`. FastAPI and Pydantic turn these hints into automatic
validation and documentation.

**Dataclasses** — `@dataclass class Task` in `models.py`, including
`field(default_factory=...)` for per-instance defaults and a `@classmethod`
alternative constructor.

---

## 5. What to try next
- Add a `PUT /tasks/{id}` full-replace endpoint.
- Add pagination to `GET /tasks` (`?limit=` / `?offset=`).
- Replace `storage.py`'s JSON file with SQLite using `aiosqlite` — notice how
  no other file needs to change.
