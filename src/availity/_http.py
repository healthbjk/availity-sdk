from __future__ import annotations

import logging
from typing import Any

import httpx

from availity.auth.base import AuthProvider
from availity.exceptions import (
    AuthenticationError,
    AuthorizationError,
    AvailityError,
    NotFoundError,
    RateLimitError,
    ServerError,
    ValidationError,
)

logger = logging.getLogger("availity")


class HttpTransport:
    """Synchronous HTTP transport wrapping httpx with auth, retry, and error mapping."""

    def __init__(
        self,
        base_url: str,
        auth: AuthProvider,
        *,
        timeout: float = 30.0,
        max_retries: int = 3,
        client: httpx.Client | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._auth = auth
        self._timeout = timeout
        self._max_retries = max_retries
        self._client = client or httpx.Client(timeout=timeout)

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        url = f"{self._base_url}{path}"

        self._auth.refresh_if_needed(self._client)
        merged_headers = {**self._auth.get_headers(), **(headers or {})}

        last_exc: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                response = self._client.request(
                    method,
                    url,
                    params=params,
                    json=json,
                    data=data,
                    headers=merged_headers,
                )
                self._raise_for_status(response)
                return response
            except (httpx.TimeoutException, ServerError, RateLimitError) as exc:
                last_exc = exc
                if attempt < self._max_retries:
                    logger.warning("Request to %s failed (attempt %d/%d): %s", path, attempt, self._max_retries, exc)
                    continue
                raise

        raise last_exc or AvailityError("Request failed")  # pragma: no cover

    def get(self, path: str, *, params: dict[str, Any] | None = None) -> httpx.Response:
        return self.request("GET", path, params=params)

    def post(
        self,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        return self.request("POST", path, json=json, data=data, headers=headers)

    def close(self) -> None:
        self._client.close()

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        status = response.status_code
        if status < 400:
            return

        text = response.text
        if status == 400 or status == 422:
            raise ValidationError(f"Validation error ({status}): {text}")
        if status == 401:
            raise AuthenticationError(f"Authentication failed: {text}")
        if status == 403:
            raise AuthorizationError(f"Authorization failed: {text}")
        if status == 404:
            raise NotFoundError(f"Not found: {text}")
        if status == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitError(
                f"Rate limited: {text}",
                retry_after=float(retry_after) if retry_after else None,
            )
        if status >= 500:
            raise ServerError(f"Server error ({status}): {text}")

        raise AvailityError(f"HTTP {status}: {text}")
