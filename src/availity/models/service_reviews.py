from __future__ import annotations

from datetime import date

from pydantic import Field

from availity.models.common import AsyncStatus, AvailityModel, PayerRef, ProviderRef


class ServiceReviewRequest(AvailityModel):
    """Request model for prior authorization (278)."""

    payer_id: str = Field(..., alias="payerId")
    request_type_code: str = Field(..., alias="requestTypeCode")
    service_type_code: str | None = Field(None, alias="serviceTypeCode")
    provider_npi: str = Field(..., alias="providerNpi")
    provider_last_name: str | None = Field(None, alias="providerLastName")
    provider_first_name: str | None = Field(None, alias="providerFirstName")
    provider_tax_id: str | None = Field(None, alias="providerTaxId")
    member_id: str = Field(..., alias="memberId")
    patient_last_name: str = Field(..., alias="patientLastName")
    patient_first_name: str = Field(..., alias="patientFirstName")
    patient_birth_date: date = Field(..., alias="patientBirthDate")
    patient_gender: str | None = Field(None, alias="patientGender")
    diagnosis_codes: list[str] = Field(default_factory=list, alias="diagnosisCodes")
    procedure_codes: list[str] = Field(default_factory=list, alias="procedureCodes")
    place_of_service: str | None = Field(None, alias="placeOfService")
    service_date_from: date | None = Field(None, alias="serviceDateFrom")
    service_date_to: date | None = Field(None, alias="serviceDateTo")
    quantity: str | None = None
    facility_npi: str | None = Field(None, alias="facilityNpi")
    facility_name: str | None = Field(None, alias="facilityName")


class ServiceReviewResponse(AsyncStatus):
    """Response model for prior authorization response (278)."""

    payer: PayerRef | None = None
    provider: ProviderRef | None = None
    reference_number: str | None = Field(None, alias="referenceNumber")
    request_type: str | None = Field(None, alias="requestType")
    decision: str | None = None
    decision_reason: str | None = Field(None, alias="decisionReason")
    effective_date: date | None = Field(None, alias="effectiveDate")
    expiration_date: date | None = Field(None, alias="expirationDate")
    service_date_from: date | None = Field(None, alias="serviceDateFrom")
    service_date_to: date | None = Field(None, alias="serviceDateTo")
    approved_quantity: str | None = Field(None, alias="approvedQuantity")
    message: str | None = None


class ServiceReviewsEnvelope(AvailityModel):
    """Top-level envelope for service reviews API response."""

    service_reviews: list[ServiceReviewResponse] = Field(default_factory=list, alias="serviceReviews")
    count: int | None = None
