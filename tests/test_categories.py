"""
Pure function tests for category logic — zero mocks, zero I/O.
"""
import pytest
from app.errors import ValidationError
from app.categories import validate_category, format_category


# ---------------------------------------------------------------------------
# validate_category
# ---------------------------------------------------------------------------

def test_validate_category_returns_clean_dict():
    result = validate_category({"name": "Work", "color": "#FF0000"})
    assert result["name"] == "Work"
    assert result["color"] == "#FF0000"


def test_validate_category_strips_whitespace():
    result = validate_category({"name": "  Personal  "})
    assert result["name"] == "Personal"


def test_validate_category_defaults_color():
    result = validate_category({"name": "Work"})
    assert result["color"] == "#6B7280"


def test_validate_category_raises_when_name_missing():
    with pytest.raises(ValidationError, match="name"):
        validate_category({})


def test_validate_category_raises_when_name_blank():
    with pytest.raises(ValidationError, match="name"):
        validate_category({"name": "   "})


# ---------------------------------------------------------------------------
# format_category
# ---------------------------------------------------------------------------

class FakeRow(dict):
    pass


def test_format_category_shapes_row_to_typed_dict():
    row = FakeRow({"id": 7, "name": "Work", "color": "#A78BFA"})
    cat = format_category(row)
    assert cat["id"] == 7
    assert cat["name"] == "Work"
    assert cat["color"] == "#A78BFA"
