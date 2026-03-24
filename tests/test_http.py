import httpx
import pytest

from availity._http import HttpTransport
from availity.auth.api_key import ApiKeyProvider
from availity.exceptions import (
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    RateLimitError,
    ServerError,
    ValidationError,
)


def _make_transport(handler):
    """Create an HttpTransport with a mocked httpx.Client."""
    auth = ApiKeyProvider("test-key")
    mock_transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=mock_transport)
    return HttpTransport(
        "https://api.availity.com",
        auth,
        timeout=5.0,
        max_retries=1,
        client=client,
    )


class TestHttpTransport:
    def test_get_success(self):
        def handler(request):
            return httpx.Response(200, json={"payers": []})

        transport = _make_transport(handler)
        resp = transport.get("/v1/payers")
        assert resp.status_code == 200
        assert resp.json() == {"payers": []}
        transport.close()

    def test_post_success(self):
        def handler(request):
            return httpx.Response(200, json={"coverages": []})

        transport = _make_transport(handler)
        resp = transport.post("/v1/coverages", json={"payerId": "BCBS"})
        assert resp.status_code == 200
        transport.close()

    def test_401_raises_authentication_error(self):
        def handler(request):
            return httpx.Response(401, text="Unauthorized")

        transport = _make_transport(handler)
        with pytest.raises(AuthenticationError):
            transport.get("/v1/test")
        transport.close()

    def test_403_raises_authorization_error(self):
        def handler(request):
            return httpx.Response(403, text="Forbidden")

        transport = _make_transport(handler)
        with pytest.raises(AuthorizationError):
            transport.get("/v1/test")
        transport.close()

    def test_404_raises_not_found(self):
        def handler(request):
            return httpx.Response(404, text="Not found")

        transport = _make_transport(handler)
        with pytest.raises(NotFoundError):
            transport.get("/v1/test")
        transport.close()

    def test_400_raises_validation_error(self):
        def handler(request):
            return httpx.Response(400, text="Bad request")

        transport = _make_transport(handler)
        with pytest.raises(ValidationError):
            transport.post("/v1/test", json={})
        transport.close()

    def test_429_raises_rate_limit_error(self):
        def handler(request):
            return httpx.Response(429, text="Too many requests", headers={"Retry-After": "60"})

        transport = _make_transport(handler)
        with pytest.raises(RateLimitError) as exc_info:
            transport.get("/v1/test")
        assert exc_info.value.retry_after == 60.0
        transport.close()

    def test_500_raises_server_error(self):
        def handler(request):
            return httpx.Response(500, text="Internal error")

        transport = _make_transport(handler)
        with pytest.raises(ServerError):
            transport.get("/v1/test")
        transport.close()

    def test_auth_headers_injected(self):
        captured_headers = {}

        def handler(request):
            captured_headers.update(dict(request.headers))
            return httpx.Response(200, json={})

        transport = _make_transport(handler)
        transport.get("/v1/test")
        assert captured_headers["x-api-key"] == "test-key"
        transport.close()
