"""
Typed exceptions raised by pure functions.
The route handler (I/O boundary) catches these and maps them to HTTP status codes.
"""


class ValidationError(ValueError):
    """Raised when input data fails validation rules."""


class NotFoundError(LookupError):
    """Raised when a requested resource does not exist."""
