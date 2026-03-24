from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from availity._http import HttpTransport
from availity.auth.base import AuthProvider

FIXTURES = Path(__file__).parent / "fixtures"


class MockAuthProvider(AuthProvider):
    def get_headers(self) -> dict[str, str]:
        return {"Authorization": "Bearer test-token"}

    def refresh_if_needed(self, client):
        pass


@pytest.fixture
def mock_auth() -> MockAuthProvider:
    return MockAuthProvider()


@pytest.fixture
def mock_transport(mock_auth: MockAuthProvider) -> HttpTransport:
    return HttpTransport(
        base_url="https://api.availity.com",
        auth=mock_auth,
        timeout=5.0,
        max_retries=1,
    )


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())
