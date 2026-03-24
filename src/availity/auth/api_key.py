from __future__ import annotations

import httpx

from availity.auth.base import AuthProvider


class ApiKeyProvider(AuthProvider):
    """API key authentication provider."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def get_headers(self) -> dict[str, str]:
        return {"X-Api-Key": self._api_key}

    def refresh_if_needed(self, client: httpx.Client) -> None:
        pass  # API keys don't expire
