from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StrictBool, StringConstraints
from typing_extensions import TypedDict

from database import connect, initialize


@asynccontextmanager
async def lifespan(_app):
    initialize()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Task API",
    version="1.0",
    description="Create, read, update, and delete tasks stored in SQLite.",
    responses={"4XX": {"description": "Request error with a JSON error message"}},
)


Title = Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=1)]


class TaskCreate(BaseModel):
    title: Title


class TaskUpdate(TypedDict, total=False):
    __pydantic_config__ = ConfigDict(extra="forbid")

    title: Title
    done: StrictBool


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    error = exc.errors()[0]
    location = ".".join(str(part) for part in error["loc"])
    return JSONResponse(status_code=400, content={"error": f"{location}: {error['msg']}"})


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


def task_response(row):
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


def sqlite_id(task_id: int):
    return task_id if 1 <= task_id <= 2**63 - 1 else None


def task_not_found():
    return HTTPException(status_code=404, detail="Task not found")


@app.get("/", description="Show the API name, version, and task collection.")
async def root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health", description="Check that the server is running.")
async def health():
    return {"status": "ok"}


@app.get("/tasks", description="List tasks in ID order.")
def list_tasks():
    with connect() as db:
        rows = db.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()
    return [task_response(row) for row in rows]


@app.get("/tasks/{id}", description="Get a task by its numeric ID.")
def get_task(id: int):
    with connect() as db:
        row = db.execute("SELECT id, title, done FROM tasks WHERE id = ?", (sqlite_id(id),)).fetchone()
    if row is None:
        raise task_not_found()
    return task_response(row)


@app.post("/tasks", status_code=201, description="Create a task with a title and mark it as open.")
def create_task(body: TaskCreate):
    with connect() as db:
        created = db.execute("INSERT INTO tasks (title, done) VALUES (?, ?)", (body.title, 0))
        row = db.execute("SELECT id, title, done FROM tasks WHERE id = ?", (created.lastrowid,)).fetchone()
    return task_response(row)


@app.put("/tasks/{id}", description="Change the title, completion status, or both.")
def update_task(id: int, body: Annotated[TaskUpdate, Body(min_length=1)]):
    with connect() as db:
        updated = db.execute(
            "UPDATE tasks SET title = COALESCE(?, title), done = COALESCE(?, done) WHERE id = ?",
            (body.get("title"), body.get("done"), sqlite_id(id)),
        )
        if updated.rowcount == 0:
            raise task_not_found()
        row = db.execute("SELECT id, title, done FROM tasks WHERE id = ?", (sqlite_id(id),)).fetchone()
    return task_response(row)


@app.delete("/tasks/{id}", status_code=204, description="Delete a task by its numeric ID.")
def delete_task(id: int):
    with connect() as db:
        deleted = db.execute("DELETE FROM tasks WHERE id = ?", (sqlite_id(id),))
        if deleted.rowcount == 0:
            raise task_not_found()
    return Response(status_code=204)
