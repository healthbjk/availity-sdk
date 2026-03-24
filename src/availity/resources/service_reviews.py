from __future__ import annotations

from availity.models.service_reviews import ServiceReviewRequest, ServiceReviewResponse, ServiceReviewsEnvelope
from availity.resources.base import BaseResource


class ServiceReviewsResource(BaseResource):
    """Prior authorization (278) resource."""

    BASE_PATH = "/availity/v2/service-reviews"

    def submit(
        self,
        request: ServiceReviewRequest,
        *,
        poll: bool = True,
        poll_interval: float = 2.0,
        poll_max_attempts: int = 30,
    ) -> ServiceReviewResponse:
        """Submit a prior authorization request (278).

        Args:
            request: Service review request data.
            poll: If True, automatically poll until the response is complete.
            poll_interval: Seconds between poll attempts.
            poll_max_attempts: Maximum number of poll attempts.

        Returns:
            The service review response.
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
            envelope = ServiceReviewsEnvelope.model_validate(data)
            if envelope.service_reviews:
                return envelope.service_reviews[0]
            return ServiceReviewResponse.model_validate(data)

        return ServiceReviewResponse.model_validate(response.json())

    def get(self, response_id: str) -> ServiceReviewResponse:
        """Retrieve a previously submitted service review by ID."""
        response = self._get(f"{self.BASE_PATH}/{response_id}")
        return ServiceReviewResponse.model_validate(response.json())
