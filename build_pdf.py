"""
build_pdf.py  --  Generate the beginner's technical guide as a real PDF.

WHY THIS SCRIPT EXISTS
    The document content also lives in How_This_Project_Works.html (which you can
    open and "Save as PDF" from any browser). This script produces the same guide
    as an actual .pdf file using the `reportlab` library.

HOW TO RUN IT (from inside the project folder, venv active):
    pip install reportlab
    python build_pdf.py

    -> creates: How_This_Project_Works.pdf
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted,
    HRFlowable,
)

OUTPUT = "How_This_Project_Works.pdf"

# ----------------------------------------------------------------------
# Styles
# ----------------------------------------------------------------------
styles = getSampleStyleSheet()
INK = colors.HexColor("#1a1a2e")
ACCENT = colors.HexColor("#2563eb")
CODE_BG = colors.HexColor("#f6f8fa")
NOTE_BG = colors.HexColor("#eef6ff")

styles.add(ParagraphStyle("H1", parent=styles["Title"], textColor=INK,
                          fontSize=24, spaceAfter=2))
styles.add(ParagraphStyle("Sub", parent=styles["Normal"], textColor=colors.HexColor("#555"),
                          fontSize=11, spaceAfter=14))
styles.add(ParagraphStyle("H2", parent=styles["Heading1"], textColor=ACCENT,
                          fontSize=16, spaceBefore=18, spaceAfter=6))
styles.add(ParagraphStyle("H3", parent=styles["Heading2"], textColor=INK,
                          fontSize=12.5, spaceBefore=10, spaceAfter=4))
styles.add(ParagraphStyle("Body", parent=styles["Normal"], fontSize=10.5,
                          leading=15, spaceAfter=6, alignment=TA_LEFT))
styles.add(ParagraphStyle("Note", parent=styles["Body"], backColor=NOTE_BG,
                          borderColor=ACCENT, borderWidth=0, leftIndent=8,
                          borderPadding=8, spaceBefore=6, spaceAfter=10))
CODE = ParagraphStyle("Code", parent=styles["Code"], fontSize=8.6, leading=11,
                      backColor=CODE_BG, borderColor=colors.HexColor("#e2e8f0"),
                      borderWidth=0.5, borderPadding=7, spaceBefore=4, spaceAfter=10)


def P(text, style="Body"):
    return Paragraph(text, styles[style])


def code(text):
    return Preformatted(text.strip("\n"), CODE)


def note(text):
    return Paragraph(text, styles["Note"])


def rule():
    return HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e2e8f0"),
                      spaceBefore=6, spaceAfter=6)


story = []
S = story.append

# ---- Title ----
S(P("To-Do REST API", "H1"))
S(P("A Beginner's Technical Guide — what this project is, how it works, "
    "and how to build it from scratch.", "Sub"))
S(note("<b>Who this is for:</b> someone who knows a little Python and wants to "
       "understand what a 'web API' really is by building a small, real one. "
       "Every step explains the <i>why</i>, not just the <i>what</i>."))

# ---- 1 ----
S(P("1. What is this project?", "H2"))
S(P("This project is a <b>To-Do list service</b>. It has no screen or buttons. "
    "Instead it is a <b>program that other programs talk to</b> to create, read, "
    "update and delete to-do tasks. Think of it as the engine behind a to-do app: "
    "a phone app would be the face, and this is the part that stores the tasks and "
    "enforces the rules. That engine is called an <b>API</b>."))

# ---- 2 ----
S(P("2. What is an API (and a REST API)?", "H2"))
S(P("<b>API</b> means <i>Application Programming Interface</i> — a set of agreed "
    "'doors' (called <i>endpoints</i>) a program opens so other programs can ask it "
    "to do things."))
S(note("<b>Restaurant analogy.</b> The <i>menu</i> is the API (it lists what you can "
       "order). The <i>waiter</i> carries your order to the kitchen and brings food "
       "back. You never enter the kitchen. An API is that menu + waiter for software."))
S(P("<b>REST</b> is a popular style for that menu: you act on <i>things</i> (here, "
    "'tasks') using standard HTTP verbs."))
verbs = [
    ["Verb", "Means", "Example here"],
    ["GET", "Read / fetch", "Get all tasks, or one task"],
    ["POST", "Create", "Add a new task"],
    ["PATCH", "Partly update", "Change a task's title"],
    ["DELETE", "Remove", "Delete a task"],
]
t = Table(verbs, colWidths=[70, 130, 230])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
    ("TEXTCOLOR", (0, 0), (-1, 0), INK),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))
S(t)
S(Spacer(1, 6))

# ---- 3 ----
S(P("3. What is FastAPI, and why use it?", "H2"))
S(P("<b>FastAPI</b> is a Python library that does the heavy lifting of building an "
    "API. You write plain Python functions; it turns them into web endpoints. We "
    "chose it because: it uses <b>type hints</b> to validate incoming data for free; "
    "it <b>writes interactive documentation</b> for you at <font face='Courier'>/docs</font>; "
    "and it is <b>async-ready and fast</b>, handling many requests at once."))

# ---- 4 ----
S(P("4. The big picture: how one request flows", "H2"))
S(P("The project is split into <b>layers</b>. Each file has one job and only talks "
    "to the layer directly below it. This is the most important idea in the project."))
S(code(
    "A phone app / browser / curl\n"
    "        |  \"POST /tasks  {title: 'Buy milk'}\"\n"
    "        v\n"
    "  main.py      -> API LAYER    (FastAPI endpoints, HTTP status codes)\n"
    "        |\n"
    "        v\n"
    "  services.py  -> LOGIC LAYER  (business rules, sorting)\n"
    "        |\n"
    "        v\n"
    "  storage.py   -> DATA LAYER   (reads / writes the file)\n"
    "        |\n"
    "        v\n"
    "  tasks_data.json  (the saved data)"
))
S(note("<b>Why layers?</b> If you later store tasks in a real database instead of a "
       "file, you only rewrite <font face='Courier'>storage.py</font>. Nothing else "
       "changes. That separation keeps bigger programs maintainable."))

# ---- 5 ----
S(P("5. Before you start (prerequisites)", "H2"))
S(P("&bull; Python 3.9 or newer (<font face='Courier'>python --version</font>).<br/>"
    "&bull; A text editor such as VS Code.<br/>"
    "&bull; A terminal (PowerShell, or Terminal on Mac/Linux).<br/>"
    "&bull; Basic Python: variables, functions, classes."))

# ---- 6 ----
S(P("6. Build it from scratch, step by step", "H2"))

S(P("Step 1 &mdash; Make a project folder and a virtual environment", "H3"))
S(P("A <b>virtual environment (venv)</b> is a private copy of Python for this project "
    "so its libraries never clash with other projects."))
S(code("mkdir todo-api\ncd todo-api\npython -m venv .venv\n\n"
       ".venv\\Scripts\\activate      # Windows PowerShell\n"
       "# source .venv/bin/activate  # Mac / Linux"))

S(P("Step 2 &mdash; Install the libraries with pip", "H3"))
S(P("<font face='Courier'>pip</font> is Python's package installer. List the "
    "dependencies in <font face='Courier'>requirements.txt</font>, then install:"))
S(code("fastapi==0.111.0\nuvicorn[standard]==0.30.1\npydantic==2.7.4\n"
       "httpx==0.27.0\npytest==8.2.2"))
S(code("pip install -r requirements.txt"))

S(P("Step 3 &mdash; Define the data: models.py", "H3"))
S(P("Decide what a task <i>is</i>. A <b>dataclass</b> is a shortcut for a class that "
    "holds data. <b>Enums</b> keep a status to a fixed set of values (no typos)."))
S(code(
    "from dataclasses import dataclass, field\n"
    "from enum import Enum\n"
    "import uuid\n\n"
    "class Status(str, Enum):\n"
    "    TODO = 'todo'\n"
    "    IN_PROGRESS = 'in_progress'\n"
    "    DONE = 'done'\n\n"
    "@dataclass\n"
    "class Task:\n"
    "    title: str\n"
    "    status: Status = Status.TODO\n"
    "    id: str = field(default_factory=lambda: uuid.uuid4().hex)\n\n"
    "    def mark_done(self):        # behaviour with the data (OOP)\n"
    "        self.status = Status.DONE"
))

S(P("Step 4 &mdash; Define the API's data shapes: schemas.py", "H3"))
S(P("<b>Pydantic</b> models describe exactly what JSON the API accepts and returns. "
    "FastAPI uses them to validate input and build the docs page."))
S(code(
    "from pydantic import BaseModel, Field\n\n"
    "class TaskCreate(BaseModel):            # what the client SENDS\n"
    "    title: str = Field(..., min_length=1, max_length=200)\n\n"
    "class TaskOut(BaseModel):               # what the API RETURNS\n"
    "    id: str\n"
    "    title: str\n"
    "    status: str"
))

S(P("Step 5 &mdash; Define custom errors: exceptions.py", "H3"))
S(P("Instead of a vague error, make meaningful error <i>types</i>. The API layer "
    "later turns each type into the right HTTP status code."))
S(code(
    "class AppError(Exception):\n"
    "    http_status = 400\n\n"
    "class TaskNotFound(AppError):\n"
    "    http_status = 404\n"
    "    def __init__(self, task_id):\n"
    "        super().__init__(f\"Task '{task_id}' not found.\")"
))

S(P("Step 6 &mdash; Save and load data: storage.py", "H3"))
S(P("This layer reads and writes a JSON file (<b>file handling</b>). It uses "
    "<b>async</b> and a lock so two requests can't corrupt the file at once."))
S(code(
    "import json, asyncio\n"
    "from pathlib import Path\n\n"
    "class TaskRepository:\n"
    "    def __init__(self, path='tasks_data.json'):\n"
    "        self._path = Path(path)\n"
    "        self._lock = asyncio.Lock()     # one writer at a time\n\n"
    "    def _write(self, tasks):\n"
    "        with open(self._path, 'w', encoding='utf-8') as f:  # auto-closes\n"
    "            json.dump(tasks, f, indent=2)"
))
S(note("<b>Async in one line:</b> <font face='Courier'>async def</font> lets the "
       "server pause a slow task (disk/network) and serve other requests meanwhile, "
       "instead of freezing."))

S(P("Step 7 &mdash; Add the rules: services.py", "H3"))
S(P("The service layer holds <b>business logic</b> &mdash; rules that aren't about "
    "HTTP or files, e.g. rejecting a task titled 'untitled'."))
S(code(
    "class TaskService:\n"
    "    def __init__(self, repo):\n"
    "        self._repo = repo\n\n"
    "    async def create_task(self, data):\n"
    "        if data.title.strip().lower() == 'untitled':\n"
    "            raise ValidationError(\"Title 'untitled' is not allowed.\")\n"
    "        task = Task(title=data.title.strip())\n"
    "        return await self._repo.add(task)"
))

S(P("Step 8 &mdash; Build the API: main.py", "H3"))
S(P("Finally, the endpoints. Each is an <font face='Courier'>async def</font> with a "
    "decorator mapping it to a URL and verb. FastAPI reads the type hints to validate "
    "input and shape output."))
S(code(
    "from fastapi import FastAPI, status, Response\n\n"
    "app = FastAPI(title='To-Do REST API')\n\n"
    "@app.post('/tasks', status_code=201)\n"
    "async def create_task(payload: TaskCreate):\n"
    "    task = await service.create_task(payload)\n"
    "    return TaskOut(**task.to_dict())\n\n"
    "@app.delete('/tasks/{task_id}', status_code=204)\n"
    "async def delete_task(task_id: str):\n"
    "    await service.delete_task(task_id)\n"
    "    return Response(status_code=204)   # 204 = success, no body"
))
S(P("One <b>exception handler</b> catches every <font face='Courier'>AppError</font> "
    "and converts it to a clean JSON error &mdash; so the logic and storage layers "
    "never need to know anything about HTTP."))

# ---- 7 ----
S(P("7. Run it and try it out", "H2"))
S(code("uvicorn main:app --reload"))
S(P("<font face='Courier'>uvicorn</font> is the server. <font face='Courier'>main:app</font> "
    "means 'the <font face='Courier'>app</font> object inside "
    "<font face='Courier'>main.py</font>'. <font face='Courier'>--reload</font> restarts "
    "on code changes. Then try it three ways:"))
S(P("&bull; <b>Docs UI:</b> open <font face='Courier'>http://127.0.0.1:8000/docs</font> "
    "and click 'Try it out'.<br/>"
    "&bull; <b>Command line:</b> <font face='Courier'>curl</font> the endpoints.<br/>"
    "&bull; <b>Tests:</b> <font face='Courier'>pytest -v</font> runs the whole app in memory."))

# ---- 8 ----
S(P("8. Where each Python concept shows up", "H2"))
concepts = [
    ["Concept", "Where to see it"],
    ["Syntax", "f-strings, comprehensions, 'with' blocks - throughout"],
    ["OOP", "Classes with data + methods: Task, TaskService, error classes"],
    ["Functions", "Every service method and endpoint"],
    ["Modules", "Project split into files; 'from models import Task'"],
    ["Virtual environments", "Step 1 - python -m venv .venv"],
    ["pip", "Step 2 - pip install -r requirements.txt"],
    ["Exception handling", "exceptions.py + global handler in main.py"],
    ["File handling", "storage.py - open(), json.load/dump"],
    ["Async basics", "async def endpoints + asyncio.Lock"],
    ["Type hints", "Everywhere; they drive validation and docs"],
    ["Dataclasses", "@dataclass class Task in models.py"],
]
t2 = Table(concepts, colWidths=[130, 300])
t2.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
S(t2)
S(Spacer(1, 6))

# ---- 9 ----
S(P("9. Common errors and how to fix them", "H2"))
S(P("<b>'uvicorn is not recognized'</b> &mdash; the venv isn't active or deps aren't "
    "installed. Re-activate and run <font face='Courier'>pip install -r requirements.txt</font>, "
    "or use <font face='Courier'>python -m uvicorn main:app --reload</font>."))
S(P("<b>'ModuleNotFoundError: No module named main'</b> &mdash; you're not inside the "
    "project folder. <font face='Courier'>cd</font> into it first."))
S(note("<b>'AssertionError: Status code 204 must not have a response body'</b> &mdash; a "
       "204 response can't return a body. If you annotate the delete function with "
       "<font face='Courier'>-&gt; None</font>, FastAPI treats that as a body. "
       "<b>Fix:</b> remove the <font face='Courier'>-&gt; None</font> annotation and "
       "return <font face='Courier'>Response(status_code=204)</font>."))

# ---- 10 ----
S(P("10. What to build next", "H2"))
S(P("&bull; Add <font face='Courier'>PUT /tasks/{id}</font> to fully replace a task.<br/>"
    "&bull; Add pagination to the list endpoint (?limit, ?offset).<br/>"
    "&bull; Swap the JSON file for SQLite (aiosqlite) &mdash; only storage.py changes.<br/>"
    "&bull; Add user accounts and login (authentication)."))

S(Spacer(1, 10))
S(rule())
S(P("Companion guide to the project in D:\\Projects\\Python Sample project.", "Sub"))


def main():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="To-Do REST API - Beginner's Technical Guide",
    )
    doc.build(story)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
