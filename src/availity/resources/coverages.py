from __future__ import annotations

from availity.models.coverages import CoverageRequest, CoverageResponse, CoveragesEnvelope
from availity.resources.base import BaseResource


class CoveragesResource(BaseResource):
    """Eligibility and benefits (270/271) resource."""

    BASE_PATH = "/availity/v1/coverages"

    def check_eligibility(
        self,
        request: CoverageRequest,
        *,
        poll: bool = True,
        poll_interval: float = 2.0,
        poll_max_attempts: int = 30,
    ) -> CoverageResponse:
        """Submit an eligibility inquiry (270) and return the response (271).

        Args:
            request: Eligibility request data.
            poll: If True, automatically poll until the response is complete.
            poll_interval: Seconds between poll attempts.
            poll_max_attempts: Maximum number of poll attempts.

        Returns:
            The eligibility response.
        """
        # Availity coverages endpoint uses form-encoded POST
        response = self._post(
            self.BASE_PATH,
            data=request.model_dump(by_alias=True, exclude_none=True),
        )

        if poll:
            data = self._poll_response(
                response,
                interval=poll_interval,
                max_attempts=poll_max_attempts,
            )
            envelope = CoveragesEnvelope.model_validate(data)
            if envelope.coverages:
                return envelope.coverages[0]
            return CoverageResponse.model_validate(data)

        return CoverageResponse.model_validate(response.json())

    def get(self, response_id: str) -> CoverageResponse:
        """Retrieve a previously submitted coverage response by ID."""
        response = self._get(f"{self.BASE_PATH}/{response_id}")
        return CoverageResponse.model_validate(response.json())

    def list(
        self,
        *,
        offset: int = 0,
        limit: int = 50,
    ) -> CoveragesEnvelope:
        """List coverage responses."""
        response = self._get(
            self.BASE_PATH,
            params={"offset": offset, "limit": limit},
        )
        return CoveragesEnvelope.model_validate(response.json())
