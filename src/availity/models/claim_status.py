from __future__ import annotations

from datetime import date

from pydantic import Field

from availity.models.common import AsyncStatus, AvailityModel, PayerRef, ProviderRef


class ClaimStatusRequest(AvailityModel):
    """Request model for claim status inquiry (276)."""

    payer_id: str = Field(..., alias="payerId")
    provider_npi: str = Field(..., alias="providerNpi")
    provider_tax_id: str | None = Field(None, alias="providerTaxId")
    provider_last_name: str | None = Field(None, alias="providerLastName")
    subscriber_member_id: str = Field(..., alias="subscriberMemberId")
    patient_last_name: str = Field(..., alias="patientLastName")
    patient_first_name: str = Field(..., alias="patientFirstName")
    patient_birth_date: date = Field(..., alias="patientBirthDate")
    service_date_from: date | None = Field(None, alias="serviceDateFrom")
    service_date_to: date | None = Field(None, alias="serviceDateTo")
    claim_amount: str | None = Field(None, alias="claimAmount")
    tracking_number: str | None = Field(None, alias="trackingNumber")


class ClaimDetail(AvailityModel):
    """Individual claim detail from status response."""

    claim_status: str | None = Field(None, alias="claimStatus")
    claim_status_code: str | None = Field(None, alias="claimStatusCode")
    status_category: str | None = Field(None, alias="statusCategory")
    status_category_code: str | None = Field(None, alias="statusCategoryCode")
    tracking_number: str | None = Field(None, alias="trackingNumber")
    payer_claim_id: str | None = Field(None, alias="payerClaimId")
    claim_amount: str | None = Field(None, alias="claimAmount")
    paid_amount: str | None = Field(None, alias="paidAmount")
    check_number: str | None = Field(None, alias="checkNumber")
    check_date: date | None = Field(None, alias="checkDate")
    service_date_from: date | None = Field(None, alias="serviceDateFrom")
    service_date_to: date | None = Field(None, alias="serviceDateTo")
    message: str | None = None


class ClaimStatusResponse(AsyncStatus):
    """Response model for claim status response (277)."""

    payer: PayerRef | None = None
    provider: ProviderRef | None = None
    claims: list[ClaimDetail] = Field(default_factory=list)
    patient_last_name: str | None = Field(None, alias="patientLastName")
    patient_first_name: str | None = Field(None, alias="patientFirstName")


class ClaimStatusesEnvelope(AvailityModel):
    """Top-level envelope for claim statuses API response."""

    claim_statuses: list[ClaimStatusResponse] = Field(default_factory=list, alias="claimStatuses")
    count: int | None = None
