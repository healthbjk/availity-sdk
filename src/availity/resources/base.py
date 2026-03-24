from __future__ import annotations

from typing import Any, TypeVar

import httpx
from pydantic import BaseModel

from availity._http import HttpTransport
from availity._polling import poll_until_complete

T = TypeVar("T", bound=BaseModel)


class BaseResource:
    """Base class for API resource classes."""

    BASE_PATH: str = ""

    def __init__(self, transport: HttpTransport) -> None:
        self._transport = transport

    def _get(self, path: str, *, params: dict[str, Any] | None = None) -> httpx.Response:
        return self._transport.get(path, params=params)

    def _post(
        self,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        return self._transport.post(path, json=json, data=data, headers=headers)

    def _poll_response(
        self,
        response: httpx.Response,
        *,
        interval: float = 2.0,
        max_attempts: int = 30,
    ) -> dict[str, Any]:
        """Poll an async response using the Location header or response URL."""
        location = response.headers.get("Location")
        if not location:
            return response.json()

        return poll_until_complete(
            self._transport,
            location,
            interval=interval,
            max_attempts=max_attempts,
        )
