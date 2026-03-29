"""
Pure function tests for task logic — zero mocks, zero I/O.
assert f(input) == expected_output
"""
import pytest
from app.errors import ValidationError
from app.tasks import validate_task, format_task, sort_tasks, filter_tasks


# ---------------------------------------------------------------------------
# validate_task
# ---------------------------------------------------------------------------

def test_validate_task_returns_clean_dict():
    result = validate_task({"title": "Buy milk", "priority": "high"})
    assert result["title"] == "Buy milk"
    assert result["priority"] == "high"
    assert result["description"] == ""
    assert result["category_id"] is None


def test_validate_task_strips_whitespace():
    result = validate_task({"title": "  Buy milk  ", "priority": "medium"})
    assert result["title"] == "Buy milk"


def test_validate_task_defaults_priority_to_medium():
    result = validate_task({"title": "Buy milk"})
    assert result["priority"] == "medium"


def test_validate_task_raises_when_title_missing():
    with pytest.raises(ValidationError, match="title"):
        validate_task({"priority": "high"})


def test_validate_task_raises_when_title_blank():
    with pytest.raises(ValidationError, match="title"):
        validate_task({"title": "   ", "priority": "high"})


def test_validate_task_raises_on_invalid_priority():
    with pytest.raises(ValidationError, match="priority"):
        validate_task({"title": "Buy milk", "priority": "urgent"})


def test_validate_task_accepts_category_id():
    result = validate_task({"title": "Task", "category_id": "3"})
    assert result["category_id"] == 3


def test_validate_task_coerces_empty_category_id_to_none():
    result = validate_task({"title": "Task", "category_id": ""})
    assert result["category_id"] is None


# ---------------------------------------------------------------------------
# format_task
# ---------------------------------------------------------------------------

class FakeRow(dict):
    """Mimics asyncpg.Record enough for format_task."""
    pass


def _make_row(**kwargs):
    from datetime import datetime, timezone
    defaults = {
        "id": 1,
        "title": "Buy milk",
        "description": "",
        "priority": "medium",
        "category_id": None,
        "category_name": None,
        "category_color": None,
        "done": False,
        "created_at": datetime(2025, 1, 1, tzinfo=timezone.utc),
    }
    return FakeRow({**defaults, **kwargs})


def test_format_task_shapes_row_to_typed_dict():
    row = _make_row(id=5, title="Write tests", priority="high", done=True)
    task = format_task(row)
    assert task["id"] == 5
    assert task["title"] == "Write tests"
    assert task["priority"] == "high"
    assert task["done"] is True
    assert isinstance(task["created_at"], str)  # JSON-serializable


def test_format_task_created_at_is_iso_string():
    from datetime import datetime, timezone
    row = _make_row(created_at=datetime(2025, 6, 15, 12, 0, 0, tzinfo=timezone.utc))
    task = format_task(row)
    assert task["created_at"] == "2025-06-15T12:00:00+00:00"


# ---------------------------------------------------------------------------
# sort_tasks
# ---------------------------------------------------------------------------

def _tasks(*priorities):
    return [{"id": i, "title": f"t{i}", "priority": p, "done": False}
            for i, p in enumerate(priorities)]


def test_sort_tasks_by_priority_orders_high_first():
    tasks = _tasks("low", "high", "medium")
    result = sort_tasks(tasks, "priority")
    assert [t["priority"] for t in result] == ["high", "medium", "low"]


def test_sort_tasks_by_title_alphabetical():
    tasks = [{"id": 1, "title": "Zebra", "priority": "low"},
             {"id": 2, "title": "Apple", "priority": "low"},
             {"id": 3, "title": "Mango", "priority": "low"}]
    result = sort_tasks(tasks, "title")
    assert [t["title"] for t in result] == ["Apple", "Mango", "Zebra"]


def test_sort_tasks_unknown_key_falls_back_to_created():
    tasks = _tasks("high", "low")
    result = sort_tasks(tasks, "nonexistent")
    assert result[0]["id"] == 0  # original insertion order preserved


# ---------------------------------------------------------------------------
# filter_tasks
# ---------------------------------------------------------------------------

def _rich_tasks():
    return [
        {"id": 1, "title": "A", "priority": "high",   "category_id": 1, "done": False},
        {"id": 2, "title": "B", "priority": "low",    "category_id": 2, "done": True},
        {"id": 3, "title": "C", "priority": "medium", "category_id": 1, "done": False},
        {"id": 4, "title": "D", "priority": "high",   "category_id": 2, "done": True},
    ]


def test_filter_tasks_by_priority():
    result = filter_tasks(_rich_tasks(), {"priority": "high"})
    assert len(result) == 2
    assert all(t["priority"] == "high" for t in result)


def test_filter_tasks_by_category_id():
    result = filter_tasks(_rich_tasks(), {"category_id": "1"})
    assert len(result) == 2
    assert all(t["category_id"] == 1 for t in result)


def test_filter_tasks_by_done():
    result = filter_tasks(_rich_tasks(), {"done": "true"})
    assert len(result) == 2
    assert all(t["done"] is True for t in result)


def test_filter_tasks_combined():
    result = filter_tasks(_rich_tasks(), {"priority": "high", "done": "true"})
    assert len(result) == 1
    assert result[0]["id"] == 4


def test_filter_tasks_empty_filters_returns_all():
    result = filter_tasks(_rich_tasks(), {})
    assert len(result) == 4


def test_filter_tasks_no_match_returns_empty():
    result = filter_tasks(_rich_tasks(), {"priority": "nonexistent"})
    assert result == []
