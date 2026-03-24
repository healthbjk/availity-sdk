from __future__ import annotations

from functools import cached_property

from availity._http import HttpTransport
from availity.auth.base import AuthProvider
from availity.auth.oauth2 import OAuth2Provider
from availity.resources.attachments import AttachmentsResource
from availity.resources.claim_status import ClaimStatusResource
from availity.resources.coverages import CoveragesResource
from availity.resources.payers import PayersResource
from availity.resources.providers import ProvidersResource
from availity.resources.service_reviews import ServiceReviewsResource
from availity.resources.spaces import SpacesResource


class AvailityClient:
    """Main client for interacting with Availity APIs.

    Usage:
        client = AvailityClient(client_id="...", client_secret="...")
        response = client.coverages.check_eligibility(request)
    """

    def __init__(
        self,
        client_id: str | None = None,
        client_secret: str | None = None,
        *,
        auth: AuthProvider | None = None,
        base_url: str = "https://api.availity.com",
        timeout: float = 30.0,
        max_retries: int = 3,
    ) -> None:
        if auth is not None:
            self._auth = auth
        elif client_id and client_secret:
            self._auth = OAuth2Provider(
                client_id=client_id,
                client_secret=client_secret,
                base_url=base_url,
            )
        else:
            raise ValueError("Provide either (client_id, client_secret) or an auth provider")

        self._transport = HttpTransport(
            base_url=base_url,
            auth=self._auth,
            timeout=timeout,
            max_retries=max_retries,
        )

    @cached_property
    def coverages(self) -> CoveragesResource:
        """Eligibility and benefits (270/271)."""
        return CoveragesResource(self._transport)

    @cached_property
    def claim_statuses(self) -> ClaimStatusResource:
        """Claim status (276/277)."""
        return ClaimStatusResource(self._transport)

    @cached_property
    def service_reviews(self) -> ServiceReviewsResource:
        """Prior authorization (278)."""
        return ServiceReviewsResource(self._transport)

    @cached_property
    def payers(self) -> PayersResource:
        """Payer lookup."""
        return PayersResource(self._transport)

    @cached_property
    def providers(self) -> ProvidersResource:
        """Provider lookup."""
        return ProvidersResource(self._transport)

    @cached_property
    def attachments(self) -> AttachmentsResource:
        """Claim attachments."""
        return AttachmentsResource(self._transport)

    @cached_property
    def spaces(self) -> SpacesResource:
        """Spaces and navigation."""
        return SpacesResource(self._transport)

    def close(self) -> None:
        """Close the underlying HTTP transport."""
        self._transport.close()

    def __enter__(self) -> AvailityClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
