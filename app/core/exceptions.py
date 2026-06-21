class AppException(Exception):
    """Base class for all application-level exceptions."""

    def __init__(self, detail: str):
        self.detail = detail


class NotFoundError(AppException):
    """Raised when a requested resource does not exist."""
    pass


class ForbiddenError(AppException):
    """Raised when a user lacks permission for an action."""
    pass


class ConflictError(AppException):
    """Raised when an action conflicts with existing state (e.g. duplicates)."""
    pass