from availity.exceptions import (
    AuthenticationError,
    AuthorizationError,
    AvailityError,
    NotFoundError,
    PollingTimeoutError,
    RateLimitError,
    ServerError,
    ValidationError,
    X12ParseError,
)


def test_exception_hierarchy():
    """All exceptions inherit from AvailityError."""
    for exc_cls in [
        AuthenticationError,
        AuthorizationError,
        NotFoundError,
        ValidationError,
        RateLimitError,
        PollingTimeoutError,
        ServerError,
        X12ParseError,
    ]:
        assert issubclass(exc_cls, AvailityError)


def test_validation_error_with_errors():
    exc = ValidationError("bad request", errors=[{"field": "payerId", "message": "required"}])
    assert str(exc) == "bad request"
    assert len(exc.errors) == 1
    assert exc.errors[0]["field"] == "payerId"


def test_rate_limit_error_with_retry_after():
    exc = RateLimitError("slow down", retry_after=30.0)
    assert exc.retry_after == 30.0
