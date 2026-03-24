from __future__ import annotations

from datetime import date

from pydantic import Field

from availity.models.common import AsyncStatus, AvailityModel, PatientRef, PayerRef, ProviderRef, SubscriberRef


class CoverageRequest(AvailityModel):
    """Request model for eligibility inquiry (270)."""

    payer_id: str = Field(..., alias="payerId")
    provider_npi: str = Field(..., alias="providerNpi")
    provider_last_name: str | None = Field(None, alias="providerLastName")
    provider_first_name: str | None = Field(None, alias="providerFirstName")
    provider_tax_id: str | None = Field(None, alias="providerTaxId")
    provider_user_id: str | None = Field(None, alias="providerUserId")
    member_id: str = Field(..., alias="memberId")
    patient_birth_date: date = Field(..., alias="patientBirthDate")
    patient_last_name: str = Field(..., alias="patientLastName")
    patient_first_name: str = Field(..., alias="patientFirstName")
    patient_gender: str | None = Field(None, alias="patientGender")
    subscriber_relationship: str = Field("18", alias="subscriberRelationship")
    service_type: list[str] = Field(default_factory=list, alias="serviceType")
    as_of_date: date | None = Field(None, alias="asOfDate")


class Plan(AvailityModel):
    """Insurance plan details from eligibility response."""

    name: str | None = None
    plan_number: str | None = Field(None, alias="planNumber")
    coverage_type: str | None = Field(None, alias="coverageType")
    status: str | None = None
    group_number: str | None = Field(None, alias="groupNumber")
    group_name: str | None = Field(None, alias="groupName")


class Benefit(AvailityModel):
    """Individual benefit detail."""

    service_type: str | None = Field(None, alias="serviceType")
    service_type_code: str | None = Field(None, alias="serviceTypeCode")
    coverage_level: str | None = Field(None, alias="coverageLevel")
    in_plan_network: str | None = Field(None, alias="inPlanNetwork")
    amount: str | None = None
    percent: str | None = None
    quantity: str | None = None
    time_period: str | None = Field(None, alias="timePeriod")
    description: str | None = None


class CoverageResponse(AsyncStatus):
    """Response model for eligibility response (271)."""

    payer: PayerRef | None = None
    subscriber: SubscriberRef | None = None
    patient: PatientRef | None = None
    requesting_provider: ProviderRef | None = Field(None, alias="requestingProvider")
    plans: list[Plan] = Field(default_factory=list)
    benefits: list[Benefit] = Field(default_factory=list)
    as_of_date: date | None = Field(None, alias="asOfDate")
    customer_id: str | None = Field(None, alias="customerId")


class CoveragesEnvelope(AvailityModel):
    """Top-level envelope for coverages API response."""

    coverages: list[CoverageResponse] = Field(default_factory=list)
    count: int | None = None
