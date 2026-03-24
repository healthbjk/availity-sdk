from __future__ import annotations

from availity.models.payers import Payer, PayersEnvelope
from availity.resources.base import BaseResource


class PayersResource(BaseResource):
    """Payers resource."""

    BASE_PATH = "/availity/v1/payers"

    def list(
        self,
        *,
        offset: int = 0,
        limit: int = 50,
    ) -> PayersEnvelope:
        """List available payers."""
        response = self._get(
            self.BASE_PATH,
            params={"offset": offset, "limit": limit},
        )
        return PayersEnvelope.model_validate(response.json())

    def get(self, payer_id: str) -> Payer:
        """Get a specific payer by ID."""
        response = self._get(f"{self.BASE_PATH}/{payer_id}")
        return Payer.model_validate(response.json())

    def search(self, name: str, *, limit: int = 50) -> PayersEnvelope:
        """Search payers by name."""
        response = self._get(
            self.BASE_PATH,
            params={"name": name, "limit": limit},
        )
        return PayersEnvelope.model_validate(response.json())
