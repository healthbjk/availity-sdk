from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class AvailityModel(BaseModel):
    """Base model with camelCase alias support."""

    model_config = ConfigDict(populate_by_name=True)


class PayerRef(AvailityModel):
    id: str = Field(..., alias="payerId")
    name: str | None = Field(None, alias="payerName")


class ProviderRef(AvailityModel):
    npi: str = Field(..., alias="npi")
    last_name: str | None = Field(None, alias="lastName")
    first_name: str | None = Field(None, alias="firstName")
    tax_id: str | None = Field(None, alias="taxId")
    user_id: str | None = Field(None, alias="userId")


class PatientRef(AvailityModel):
    first_name: str = Field(..., alias="firstName")
    last_name: str = Field(..., alias="lastName")
    birth_date: date = Field(..., alias="birthDate")
    gender: str | None = Field(None, alias="gender")
    state: str | None = Field(None, alias="state")


class SubscriberRef(AvailityModel):
    member_id: str = Field(..., alias="memberId")
    first_name: str | None = Field(None, alias="firstName")
    last_name: str | None = Field(None, alias="lastName")
    birth_date: date | None = Field(None, alias="birthDate")
    relationship: str | None = Field(None, alias="subscriberRelationship")


class Address(AvailityModel):
    line1: str | None = Field(None, alias="line1")
    line2: str | None = Field(None, alias="line2")
    city: str | None = Field(None, alias="city")
    state: str | None = Field(None, alias="stateCode")
    zip_code: str | None = Field(None, alias="zipCode")


class ServiceDate(AvailityModel):
    start: date | None = Field(None, alias="from")
    end: date | None = Field(None, alias="to")


class AsyncStatus(AvailityModel):
    """Represents the polling status in Availity async responses."""

    status_code: str | None = Field(None, alias="statusCode")
    status_description: str | None = Field(None, alias="statusDescription")
    id: str | None = None
