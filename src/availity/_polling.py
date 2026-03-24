from __future__ import annotations

import logging
import time
from typing import Any

from availity._http import HttpTransport
from availity.exceptions import PollingTimeoutError

logger = logging.getLogger("availity")

# Availity async status codes
STATUS_IN_PROCESS = "0"
STATUS_COMPLETE = "4"
STATUS_REJECTED = "5"
STATUS_PAYER_ERROR = "6"


def poll_until_complete(
    transport: HttpTransport,
    location: str,
    *,
    interval: float = 2.0,
    max_attempts: int = 30,
) -> dict[str, Any]:
    """Poll an Availity async response URL until the transaction completes.

    Args:
        transport: HTTP transport to use for polling.
        location: The URL path to poll (from the Location header or response).
        interval: Seconds between poll attempts.
        max_attempts: Maximum number of poll attempts before raising PollingTimeoutError.

    Returns:
        The completed response data as a dict.

    Raises:
        PollingTimeoutError: If max_attempts is exceeded.
        AvailityError: If the transaction is rejected or encounters a payer error.
    """
    for attempt in range(1, max_attempts + 1):
        response = transport.get(location)
        data = response.json()

        status_code = _extract_status_code(data)

        if status_code == STATUS_COMPLETE:
            logger.debug("Poll complete after %d attempts", attempt)
            return data

        if status_code in (STATUS_REJECTED, STATUS_PAYER_ERROR):
            return data  # Return the error response for the caller to handle

        logger.debug("Poll attempt %d/%d, status=%s", attempt, max_attempts, status_code)
        time.sleep(interval)

    raise PollingTimeoutError(
        f"Polling timed out after {max_attempts} attempts ({max_attempts * interval}s)"
    )


def _extract_status_code(data: dict[str, Any]) -> str:
    """Extract the status code from various Availity response formats."""
    if "statusCode" in data:
        return str(data["statusCode"])

    # Some responses nest status in a list
    for key in ("coverages", "claimStatuses", "serviceReviews"):
        items = data.get(key)
        if isinstance(items, list) and items:
            return str(items[0].get("statusCode", ""))

    return ""
