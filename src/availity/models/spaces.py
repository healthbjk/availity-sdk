from __future__ import annotations

from pydantic import Field

from availity.models.common import AvailityModel


class Space(AvailityModel):
    """Availity Space configuration."""

    id: str
    name: str
    description: str | None = None
    short_name: str | None = Field(None, alias="shortName")
    payer_ids: list[str] = Field(default_factory=list, alias="payerIds")
    type: str | None = None
    is_active: bool | None = Field(None, alias="isActive")
    url: str | None = None
    metadata: dict | None = None  # type: ignore[type-arg]


class SpacesEnvelope(AvailityModel):
    """Top-level envelope for spaces API response."""

    spaces: list[Space] = Field(default_factory=list)
    count: int | None = None
    offset: int | None = None
    limit: int | None = None
