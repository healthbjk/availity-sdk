from __future__ import annotations

from pydantic import Field

from availity.models.common import AvailityModel


class Payer(AvailityModel):
    """Payer details."""

    id: str
    name: str
    short_name: str | None = Field(None, alias="shortName")
    trading_partner_id: str | None = Field(None, alias="tradingPartnerId")
    supports_eligibility: bool | None = Field(None, alias="supportsEligibility")
    supports_claim_status: bool | None = Field(None, alias="supportsClaimStatus")
    supports_authorizations: bool | None = Field(None, alias="supportsAuthorizations")
    supports_attachments: bool | None = Field(None, alias="supportsAttachments")
    phone: str | None = None
    state: str | None = None


class PayersEnvelope(AvailityModel):
    """Top-level envelope for payers API response."""

    payers: list[Payer] = Field(default_factory=list)
    count: int | None = None
    offset: int | None = None
    limit: int | None = None
