from __future__ import annotations

from datetime import date

from pydantic import Field

from availity.models.common import AvailityModel


class AttachmentRequest(AvailityModel):
    """Request model for submitting a claim attachment."""

    payer_id: str = Field(..., alias="payerId")
    provider_npi: str = Field(..., alias="providerNpi")
    member_id: str = Field(..., alias="memberId")
    patient_last_name: str = Field(..., alias="patientLastName")
    patient_first_name: str = Field(..., alias="patientFirstName")
    claim_number: str | None = Field(None, alias="claimNumber")
    control_number: str | None = Field(None, alias="controlNumber")
    attachment_type: str = Field(..., alias="attachmentType")
    service_date: date | None = Field(None, alias="serviceDate")
    notes: str | None = None


class Attachment(AvailityModel):
    """Attachment response details."""

    id: str | None = None
    status: str | None = None
    attachment_type: str | None = Field(None, alias="attachmentType")
    file_name: str | None = Field(None, alias="fileName")
    created_date: str | None = Field(None, alias="createdDate")
    payer_id: str | None = Field(None, alias="payerId")
    control_number: str | None = Field(None, alias="controlNumber")


class AttachmentsEnvelope(AvailityModel):
    """Top-level envelope for attachments API response."""

    attachments: list[Attachment] = Field(default_factory=list)
    count: int | None = None
