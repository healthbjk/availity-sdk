from __future__ import annotations

from availity.models.providers import Provider, ProvidersEnvelope
from availity.resources.base import BaseResource


class ProvidersResource(BaseResource):
    """Providers resource."""

    BASE_PATH = "/availity/v1/providers"

    def list(
        self,
        *,
        offset: int = 0,
        limit: int = 50,
    ) -> ProvidersEnvelope:
        """List providers."""
        response = self._get(
            self.BASE_PATH,
            params={"offset": offset, "limit": limit},
        )
        return ProvidersEnvelope.model_validate(response.json())

    def get(self, provider_id: str) -> Provider:
        """Get a specific provider by ID."""
        response = self._get(f"{self.BASE_PATH}/{provider_id}")
        return Provider.model_validate(response.json())

    def search(self, *, npi: str | None = None, name: str | None = None, limit: int = 50) -> ProvidersEnvelope:
        """Search providers by NPI or name."""
        params: dict[str, str | int] = {"limit": limit}
        if npi:
            params["npi"] = npi
        if name:
            params["name"] = name
        response = self._get(self.BASE_PATH, params=params)
        return ProvidersEnvelope.model_validate(response.json())
