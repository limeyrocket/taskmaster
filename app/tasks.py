"""
Pure task functions — no I/O, no classes, no side effects.
Takes data in, returns data out. Raises on failure.
"""
from app.errors import ValidationError
from app.types import Task

# ---------------------------------------------------------------------------
# Constants — dispatch tables, not if/elif chains
# ---------------------------------------------------------------------------

PRIORITY_ORDER: dict[str, int] = {"high": 0, "medium": 1, "low": 2}
VALID_PRIORITIES: frozenset[str] = frozenset(PRIORITY_ORDER.keys())

# Each filter key maps to a predicate factory: value → (task → bool)
FILTER_PREDICATES: dict = {
    "category_id": lambda v: lambda t: t["category_id"] == int(v),
    "priority":    lambda v: lambda t: t["priority"] == v,
    "done":        lambda v: lambda t: t["done"] == (v in (True, "true", "1")),
}

# Each sort key maps to a key function for sorted()
SORT_KEY: dict = {
    "priority": lambda t: (PRIORITY_ORDER.get(t["priority"], 99), t["id"]),
    "created":  lambda t: t["id"],
    "title":    lambda t: t["title"].lower(),
}


# ---------------------------------------------------------------------------
# validate_task — raises ValidationError, returns clean dict
# ---------------------------------------------------------------------------

def validate_task(data: dict) -> dict:
    title = (data.get("title") or "").strip()
    if not title:
        raise ValidationError("title is required")

    priority = data.get("priority") or "medium"
    if priority not in VALID_PRIORITIES:
        raise ValidationError(
            f"priority must be one of: {', '.join(sorted(VALID_PRIORITIES))}"
        )

    raw_category_id = data.get("category_id")
    category_id = int(raw_category_id) if raw_category_id not in (None, "", "None") else None

    return {
        "title":       title,
        "description": (data.get("description") or "").strip(),
        "priority":    priority,
        "category_id": category_id,
    }


# ---------------------------------------------------------------------------
# format_task — shapes asyncpg.Record into Task TypedDict
# ---------------------------------------------------------------------------

def format_task(row) -> Task:
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        priority=row["priority"],
        category_id=row["category_id"],
        category_name=row["category_name"],
        category_color=row["category_color"],
        done=row["done"],
        created_at=row["created_at"].isoformat() if row["created_at"] else None,
    )


# ---------------------------------------------------------------------------
# sort_tasks — dispatch table, never touches if/elif
# ---------------------------------------------------------------------------

def sort_tasks(tasks: list, sort_by: str) -> list:
    key_fn = SORT_KEY.get(sort_by, SORT_KEY["created"])
    return sorted(tasks, key=key_fn)


# ---------------------------------------------------------------------------
# filter_tasks — predicate dispatch table, no if/elif chains
# ---------------------------------------------------------------------------

def filter_tasks(tasks: list, filters: dict) -> list:
    predicates = [
        FILTER_PREDICATES[key](val)
        for key, val in filters.items()
        if key in FILTER_PREDICATES and val not in (None, "", "all")
    ]
    return [t for t in tasks if all(p(t) for p in predicates)]
