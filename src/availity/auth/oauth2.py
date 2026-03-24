from __future__ import annotations

import threading
import time

import httpx

from availity.auth.base import AuthProvider
from availity.exceptions import AuthenticationError


class OAuth2Provider(AuthProvider):
    """OAuth2 client-credentials authentication provider."""

    TOKEN_PATH = "/v1/token"
    REFRESH_BUFFER_SECONDS = 30

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        *,
        base_url: str = "https://api.availity.com",
        scope: str = "hipaa",
    ) -> None:
        self._client_id = client_id
        self._client_secret = client_secret
        self._base_url = base_url.rstrip("/")
        self._scope = scope
        self._access_token: str | None = None
        self._expires_at: float = 0.0
        self._lock = threading.Lock()

    def get_headers(self) -> dict[str, str]:
        if self._access_token is None:
            return {}
        return {"Authorization": f"Bearer {self._access_token}"}

    def refresh_if_needed(self, client: httpx.Client) -> None:
        if self._access_token and time.monotonic() < self._expires_at:
            return

        with self._lock:
            # Double-check after acquiring lock
            if self._access_token and time.monotonic() < self._expires_at:
                return
            self._fetch_token(client)

    def _fetch_token(self, client: httpx.Client) -> None:
        response = client.post(
            f"{self._base_url}{self.TOKEN_PATH}",
            data={
                "grant_type": "client_credentials",
                "client_id": self._client_id,
                "client_secret": self._client_secret,
                "scope": self._scope,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

        if response.status_code != 200:
            raise AuthenticationError(
                f"Token request failed with status {response.status_code}: {response.text}"
            )

        data = response.json()
        self._access_token = data["access_token"]
        expires_in = float(data.get("expires_in", 300))
        self._expires_at = time.monotonic() + expires_in - self.REFRESH_BUFFER_SECONDS
