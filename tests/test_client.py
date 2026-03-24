import pytest

from availity.client import AvailityClient
from availity.auth.api_key import ApiKeyProvider
from availity.resources.coverages import CoveragesResource
from availity.resources.claim_status import ClaimStatusResource
from availity.resources.service_reviews import ServiceReviewsResource
from availity.resources.payers import PayersResource
from availity.resources.providers import ProvidersResource
from availity.resources.attachments import AttachmentsResource
from availity.resources.spaces import SpacesResource


def test_client_requires_auth():
    with pytest.raises(ValueError, match="Provide either"):
        AvailityClient()


def test_client_with_credentials(respx_mock):
    client = AvailityClient(client_id="id", client_secret="secret")
    assert client._auth is not None
    client.close()


def test_client_with_auth_provider():
    auth = ApiKeyProvider("test-key")
    client = AvailityClient(auth=auth)
    assert client._auth is auth
    client.close()


def test_client_resources():
    auth = ApiKeyProvider("test-key")
    client = AvailityClient(auth=auth)

    assert isinstance(client.coverages, CoveragesResource)
    assert isinstance(client.claim_statuses, ClaimStatusResource)
    assert isinstance(client.service_reviews, ServiceReviewsResource)
    assert isinstance(client.payers, PayersResource)
    assert isinstance(client.providers, ProvidersResource)
    assert isinstance(client.attachments, AttachmentsResource)
    assert isinstance(client.spaces, SpacesResource)

    client.close()


def test_client_context_manager():
    auth = ApiKeyProvider("test-key")
    with AvailityClient(auth=auth) as client:
        assert isinstance(client.coverages, CoveragesResource)


def test_cached_property_returns_same_instance():
    auth = ApiKeyProvider("test-key")
    client = AvailityClient(auth=auth)
    assert client.coverages is client.coverages
    client.close()
