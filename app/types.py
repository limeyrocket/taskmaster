"""
Data shape declarations — TypedDict only.
All types must be JSON-serializable (json.dumps-able).
No methods. No mutable state. Data only.
"""
from typing import Literal, Optional, TypedDict


class Category(TypedDict):
    id: int
    name: str
    color: str


class Task(TypedDict):
    id: int
    title: str
    description: str
    priority: Literal["low", "medium", "high"]
    category_id: Optional[int]
    category_name: Optional[str]
    category_color: Optional[str]
    done: bool
    created_at: str  # ISO 8601 string — always JSON-serializable
