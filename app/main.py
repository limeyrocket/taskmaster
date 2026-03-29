"""
FastAPI application — I/O boundary only.
All DB reads/writes happen here. Pure functions are called for logic.
Route handlers: fetch data → call pure fn → render template.
"""
from contextlib import asynccontextmanager
from typing import Optional

import asyncpg
from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.categories import format_category, validate_category
from app.db import create_pool, run_migrations
from app.errors import NotFoundError, ValidationError
from app.tasks import filter_tasks, format_task, sort_tasks, validate_task

# ---------------------------------------------------------------------------
# App bootstrap
# ---------------------------------------------------------------------------

_pool: asyncpg.Pool | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _pool
    _pool = await create_pool()
    await run_migrations(_pool)
    yield
    await _pool.close()


app = FastAPI(title="Taskmaster", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="app/templates")


# ---------------------------------------------------------------------------
# DB dependency — yields a connection from the pool (context manager)
# ---------------------------------------------------------------------------

async def get_db():
    async with _pool.acquire() as conn:
        yield conn


# ---------------------------------------------------------------------------
# SQL queries
# ---------------------------------------------------------------------------

TASK_SELECT = """
    SELECT t.id, t.title, t.description, t.priority,
           t.category_id, t.done, t.created_at,
           c.name  AS category_name,
           c.color AS category_color
    FROM tasks t
    LEFT JOIN categories c ON c.id = t.category_id
"""

CATEGORY_SELECT = "SELECT id, name, color FROM categories ORDER BY name"


# ---------------------------------------------------------------------------
# Helper — fetch and shape all tasks
# ---------------------------------------------------------------------------

async def _fetch_tasks(conn, filters: dict, sort_by: str) -> list:
    rows = await conn.fetch(TASK_SELECT + " ORDER BY t.created_at DESC")
    tasks = [format_task(r) for r in rows]
    tasks = filter_tasks(tasks, filters)
    return sort_tasks(tasks, sort_by)


async def _fetch_categories(conn) -> list:
    rows = await conn.fetch(CATEGORY_SELECT)
    return [format_category(r) for r in rows]


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def index(
    request: Request,
    priority: str = "all",
    category_id: str = "all",
    sort_by: str = "created",
    conn=Depends(get_db),
):
    filters = {"priority": priority, "category_id": category_id}
    tasks = await _fetch_tasks(conn, filters, sort_by)
    categories = await _fetch_categories(conn)
    return templates.TemplateResponse("index.html", {
        "request":     request,
        "tasks":       tasks,
        "categories":  categories,
        "filters":     {"priority": priority, "category_id": category_id, "sort_by": sort_by},
    })


# --- Task CRUD ---

@app.post("/tasks", response_class=HTMLResponse)
async def create_task(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("medium"),
    category_id: str = Form(""),
    conn=Depends(get_db),
):
    try:
        data = validate_task({
            "title": title, "description": description,
            "priority": priority, "category_id": category_id,
        })
        await conn.execute(
            """INSERT INTO tasks (title, description, priority, category_id)
               VALUES ($1, $2, $3, $4)""",
            data["title"], data["description"], data["priority"], data["category_id"],
        )
    except ValidationError as exc:
        return HTMLResponse(f'<p class="form-error">{exc}</p>', status_code=400)

    tasks = await _fetch_tasks(conn, {}, "created")
    categories = await _fetch_categories(conn)
    return templates.TemplateResponse("partials/task_list.html", {
        "request": request, "tasks": tasks, "categories": categories,
    })


@app.get("/tasks/{task_id}", response_class=HTMLResponse)
async def get_task(request: Request, task_id: int, conn=Depends(get_db)):
    row = await conn.fetchrow(TASK_SELECT + " WHERE t.id = $1", task_id)
    categories = await _fetch_categories(conn)
    return templates.TemplateResponse("partials/task_item.html", {
        "request": request, "task": format_task(row), "categories": categories,
    })


@app.get("/tasks/{task_id}/edit", response_class=HTMLResponse)
async def edit_task_form(request: Request, task_id: int, conn=Depends(get_db)):
    row = await conn.fetchrow(TASK_SELECT + " WHERE t.id = $1", task_id)
    if not row:
        raise NotFoundError(f"task {task_id} not found")
    task = format_task(row)
    categories = await _fetch_categories(conn)
    return templates.TemplateResponse("partials/task_form_inline.html", {
        "request": request, "task": task, "categories": categories,
    })


@app.put("/tasks/{task_id}", response_class=HTMLResponse)
async def update_task(
    request: Request,
    task_id: int,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("medium"),
    category_id: str = Form(""),
    conn=Depends(get_db),
):
    try:
        data = validate_task({
            "title": title, "description": description,
            "priority": priority, "category_id": category_id,
        })
        await conn.execute(
            """UPDATE tasks
               SET title=$1, description=$2, priority=$3, category_id=$4
               WHERE id=$5""",
            data["title"], data["description"], data["priority"], data["category_id"], task_id,
        )
    except ValidationError as exc:
        return HTMLResponse(f'<p class="form-error">{exc}</p>', status_code=400)

    row = await conn.fetchrow(TASK_SELECT + " WHERE t.id = $1", task_id)
    categories = await _fetch_categories(conn)
    return templates.TemplateResponse("partials/task_item.html", {
        "request": request, "task": format_task(row), "categories": categories,
    })


@app.delete("/tasks/{task_id}", response_class=HTMLResponse)
async def delete_task(task_id: int, conn=Depends(get_db)):
    await conn.execute("DELETE FROM tasks WHERE id=$1", task_id)
    return HTMLResponse("")  # HTMX swaps the element out


@app.post("/tasks/{task_id}/toggle", response_class=HTMLResponse)
async def toggle_task(request: Request, task_id: int, conn=Depends(get_db)):
    await conn.execute(
        "UPDATE tasks SET done = NOT done WHERE id=$1", task_id
    )
    row = await conn.fetchrow(TASK_SELECT + " WHERE t.id = $1", task_id)
    categories = await _fetch_categories(conn)
    return templates.TemplateResponse("partials/task_item.html", {
        "request": request, "task": format_task(row), "categories": categories,
    })


# --- Category CRUD ---

@app.post("/categories", response_class=HTMLResponse)
async def create_category(
    request: Request,
    name: str = Form(...),
    color: str = Form("#6B7280"),
    conn=Depends(get_db),
):
    try:
        data = validate_category({"name": name, "color": color})
        await conn.execute(
            "INSERT INTO categories (name, color) VALUES ($1, $2)",
            data["name"], data["color"],
        )
    except ValidationError as exc:
        return HTMLResponse(f'<p class="form-error">{exc}</p>', status_code=400)
    except asyncpg.UniqueViolationError:
        return HTMLResponse('<p class="form-error">Category name already exists.</p>', status_code=400)

    categories = await _fetch_categories(conn)
    return templates.TemplateResponse("partials/category_list.html", {
        "request": request, "categories": categories,
    })


@app.delete("/categories/{category_id}", response_class=HTMLResponse)
async def delete_category(category_id: int, conn=Depends(get_db)):
    await conn.execute("DELETE FROM categories WHERE id=$1", category_id)
    return HTMLResponse("")
