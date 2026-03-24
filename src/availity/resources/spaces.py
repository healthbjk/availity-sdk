from __future__ import annotations

from availity.models.spaces import Space, SpacesEnvelope
from availity.resources.base import BaseResource


class SpacesResource(BaseResource):
    """Spaces and navigation resource."""

    BASE_PATH = "/availity/v1/spaces"

    def list(
        self,
        *,
        offset: int = 0,
        limit: int = 50,
    ) -> SpacesEnvelope:
        """List spaces."""
        response = self._get(
            self.BASE_PATH,
            params={"offset": offset, "limit": limit},
        )
        return SpacesEnvelope.model_validate(response.json())

    def get(self, space_id: str) -> Space:
        """Get a specific space by ID."""
        response = self._get(f"{self.BASE_PATH}/{space_id}")
        return Space.model_validate(response.json())

    def search(self, *, name: str | None = None, payer_id: str | None = None, limit: int = 50) -> SpacesEnvelope:
        """Search spaces by name or payer ID."""
        params: dict[str, str | int] = {"limit": limit}
        if name:
            params["name"] = name
        if payer_id:
            params["payerId"] = payer_id
        response = self._get(self.BASE_PATH, params=params)
        return SpacesEnvelope.model_validate(response.json())
