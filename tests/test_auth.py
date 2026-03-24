import json
from unittest.mock import MagicMock

import httpx
import pytest

from availity.auth.api_key import ApiKeyProvider
from availity.auth.oauth2 import OAuth2Provider
from availity.exceptions import AuthenticationError


class TestOAuth2Provider:
    def test_get_headers_before_token(self):
        provider = OAuth2Provider("id", "secret")
        assert provider.get_headers() == {}

    def test_refresh_fetches_token(self):
        def handler(request):
            return httpx.Response(200, json={
                "access_token": "test-token-123",
                "expires_in": 300,
                "token_type": "bearer",
            })

        provider = OAuth2Provider("my-id", "my-secret")
        client = httpx.Client(transport=httpx.MockTransport(handler))
        provider.refresh_if_needed(client)
        assert provider.get_headers() == {"Authorization": "Bearer test-token-123"}
        client.close()

    def test_refresh_raises_on_failure(self):
        def handler(request):
            return httpx.Response(401, text="Invalid credentials")

        provider = OAuth2Provider("bad-id", "bad-secret")
        client = httpx.Client(transport=httpx.MockTransport(handler))
        with pytest.raises(AuthenticationError, match="401"):
            provider.refresh_if_needed(client)
        client.close()

    def test_no_refetch_while_valid(self):
        call_count = 0

        def handler(request):
            nonlocal call_count
            call_count += 1
            return httpx.Response(200, json={
                "access_token": "token-1",
                "expires_in": 300,
            })

        provider = OAuth2Provider("id", "secret")
        client = httpx.Client(transport=httpx.MockTransport(handler))
        provider.refresh_if_needed(client)
        provider.refresh_if_needed(client)
        assert call_count == 1
        client.close()


class TestApiKeyProvider:
    def test_get_headers(self):
        provider = ApiKeyProvider("my-api-key")
        assert provider.get_headers() == {"X-Api-Key": "my-api-key"}

    def test_refresh_is_noop(self):
        provider = ApiKeyProvider("key")
        provider.refresh_if_needed(MagicMock())
