from __future__ import annotations

from abc import ABC, abstractmethod

import httpx


class AuthProvider(ABC):
    """Abstract base class for authentication providers."""

    @abstractmethod
    def get_headers(self) -> dict[str, str]:
        """Return authorization headers."""

    @abstractmethod
    def refresh_if_needed(self, client: httpx.Client) -> None:
        """Refresh credentials if they are expired or about to expire."""
