from unittest.mock import MagicMock, patch

import httpx
import pytest

from availity._polling import poll_until_complete, STATUS_COMPLETE, STATUS_IN_PROCESS
from availity.exceptions import PollingTimeoutError


class TestPolling:
    def test_immediate_complete(self):
        transport = MagicMock()
        transport.get.return_value = MagicMock(
            json=lambda: {"statusCode": STATUS_COMPLETE, "data": "result"}
        )

        result = poll_until_complete(transport, "/v1/coverages/123")
        assert result["statusCode"] == STATUS_COMPLETE
        assert transport.get.call_count == 1

    @patch("availity._polling.time.sleep")
    def test_polls_until_complete(self, mock_sleep):
        responses = [
            MagicMock(json=lambda: {"statusCode": STATUS_IN_PROCESS}),
            MagicMock(json=lambda: {"statusCode": STATUS_IN_PROCESS}),
            MagicMock(json=lambda: {"statusCode": STATUS_COMPLETE, "data": "done"}),
        ]
        transport = MagicMock()
        transport.get.side_effect = responses

        result = poll_until_complete(transport, "/v1/test/123", interval=1.0)
        assert result["statusCode"] == STATUS_COMPLETE
        assert transport.get.call_count == 3
        assert mock_sleep.call_count == 2

    @patch("availity._polling.time.sleep")
    def test_timeout_raises(self, mock_sleep):
        transport = MagicMock()
        transport.get.return_value = MagicMock(
            json=lambda: {"statusCode": STATUS_IN_PROCESS}
        )

        with pytest.raises(PollingTimeoutError):
            poll_until_complete(transport, "/v1/test/123", max_attempts=3, interval=0.1)

    def test_rejected_returns_data(self):
        transport = MagicMock()
        transport.get.return_value = MagicMock(
            json=lambda: {"statusCode": "5", "error": "rejected"}
        )

        result = poll_until_complete(transport, "/v1/test/123")
        assert result["statusCode"] == "5"

    def test_nested_status_code(self):
        transport = MagicMock()
        transport.get.return_value = MagicMock(
            json=lambda: {"coverages": [{"statusCode": "4", "plans": []}]}
        )

        result = poll_until_complete(transport, "/v1/coverages/123")
        assert result["coverages"][0]["statusCode"] == "4"
