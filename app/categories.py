"""
Pure category functions — no I/O, no classes, no side effects.
Takes data in, returns data out. Raises on failure.
"""
from app.errors import ValidationError
from app.types import Category

DEFAULT_COLOR = "#6B7280"


def validate_category(data: dict) -> dict:
    name = (data.get("name") or "").strip()
    if not name:
        raise ValidationError("name is required")

    color = (data.get("color") or DEFAULT_COLOR).strip()

    return {
        "name":  name,
        "color": color,
    }


def format_category(row) -> Category:
    return Category(
        id=row["id"],
        name=row["name"],
        color=row["color"],
    )
