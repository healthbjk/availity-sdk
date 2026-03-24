from __future__ import annotations


class AvailityError(Exception):
    """Base exception for all SDK errors."""


class AuthenticationError(AvailityError):
    """OAuth2 token request failed (401, invalid credentials)."""


class AuthorizationError(AvailityError):
    """Insufficient permissions (403)."""


class NotFoundError(AvailityError):
    """Resource not found (404)."""


class ValidationError(AvailityError):
    """Request validation failed (400/422)."""

    def __init__(self, message: str, errors: list[dict] | None = None) -> None:
        super().__init__(message)
        self.errors = errors or []


class RateLimitError(AvailityError):
    """Rate limit exceeded (429)."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class PollingTimeoutError(AvailityError):
    """Polling for async response exceeded max attempts."""


class ServerError(AvailityError):
    """Availity returned a 5xx error."""


class X12ParseError(AvailityError):
    """Failed to parse X12 EDI content."""
