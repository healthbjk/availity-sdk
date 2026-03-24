from __future__ import annotations

from availity.models.claim_status import ClaimStatusRequest, ClaimStatusResponse, ClaimStatusesEnvelope
from availity.resources.base import BaseResource


class ClaimStatusResource(BaseResource):
    """Claim status (276/277) resource."""

    BASE_PATH = "/availity/v1/claim-statuses"

    def check_status(
        self,
        request: ClaimStatusRequest,
        *,
        poll: bool = True,
        poll_interval: float = 2.0,
        poll_max_attempts: int = 30,
    ) -> ClaimStatusResponse:
        """Submit a claim status inquiry (276) and return the response (277).

        Args:
            request: Claim status request data.
            poll: If True, automatically poll until the response is complete.
            poll_interval: Seconds between poll attempts.
            poll_max_attempts: Maximum number of poll attempts.

        Returns:
            The claim status response.
        """
        response = self._post(
            self.BASE_PATH,
            json=request.model_dump(by_alias=True, exclude_none=True),
        )

        if poll:
            data = self._poll_response(
                response,
                interval=poll_interval,
                max_attempts=poll_max_attempts,
            )
            envelope = ClaimStatusesEnvelope.model_validate(data)
            if envelope.claim_statuses:
                return envelope.claim_statuses[0]
            return ClaimStatusResponse.model_validate(data)

        return ClaimStatusResponse.model_validate(response.json())

    def get(self, response_id: str) -> ClaimStatusResponse:
        """Retrieve a previously submitted claim status response by ID."""
        response = self._get(f"{self.BASE_PATH}/{response_id}")
        return ClaimStatusResponse.model_validate(response.json())
