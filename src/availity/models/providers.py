from __future__ import annotations

from pydantic import Field

from availity.models.common import Address, AvailityModel


class Provider(AvailityModel):
    """Provider details."""

    id: str | None = None
    npi: str
    last_name: str | None = Field(None, alias="lastName")
    first_name: str | None = Field(None, alias="firstName")
    organization_name: str | None = Field(None, alias="organizationName")
    tax_id: str | None = Field(None, alias="taxId")
    taxonomy_code: str | None = Field(None, alias="taxonomyCode")
    specialty: str | None = None
    address: Address | None = None
    phone: str | None = None


class ProvidersEnvelope(AvailityModel):
    """Top-level envelope for providers API response."""

    providers: list[Provider] = Field(default_factory=list)
    count: int | None = None
    offset: int | None = None
    limit: int | None = None
