class AppError(Exception):
    """Base class for all domain errors raised by the business layer."""

    def __init__(self, message: str = "Application error") -> None:
        self.message = message
        super().__init__(message)


class ConflictError(AppError):
    """Raised when a resource already exists (e.g. email already registered)."""

    def __init__(self, message: str = "Conflict") -> None:
        super().__init__(message)


class UnauthorizedError(AppError):
    """Raised when authentication fails (wrong credentials or invalid token)."""

    def __init__(self, message: str = "Unauthorized") -> None:
        super().__init__(message)


class ForbiddenError(AppError):
    """Raised when the user lacks permission for the requested action."""

    def __init__(self, message: str = "Forbidden") -> None:
        super().__init__(message)


class NotFoundError(AppError):
    """Raised when a requested object does not exist."""

    def __init__(self, message: str = "Not found") -> None:
        super().__init__(message)


class ExternalServiceError(AppError):
    """Raised when an external service (e.g. OpenRouter) returns an error."""

    def __init__(self, message: str = "External service error") -> None:
        super().__init__(message)
