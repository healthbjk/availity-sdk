from __future__ import annotations

from availity.models.coverages import CoverageRequest
from availity.x12.envelope import X12Envelope
from availity.x12.segments import Segment


class Eligibility270Builder:
    """Builds an X12 270 eligibility inquiry from structured data."""

    def __init__(self, request: CoverageRequest) -> None:
        self._request = request

    def build_segments(self) -> list[Segment]:
        """Generate the inner segments for a 270 transaction."""
        r = self._request
        segments: list[Segment] = []

        # BHT - Beginning of Hierarchical Transaction
        segments.append(Segment("BHT", [
            "0022",  # Structure code
            "13",    # Purpose: Request
            "",      # Reference ID
            r.as_of_date.strftime("%Y%m%d") if r.as_of_date else "",
            "",      # Time
            "",      # Transaction type
        ]))

        # HL - Information Source (Payer) - Level 1
        segments.append(Segment("HL", ["1", "", "20", "1"]))

        # NM1 - Payer name
        segments.append(Segment("NM1", [
            "PR",  # Payer
            "2",   # Non-person entity
            "",    # Last name (payer name)
            "",
            "",
            "",
            "",
            "PI",  # Payer ID
            r.payer_id,
        ]))

        # HL - Information Receiver (Provider) - Level 2
        segments.append(Segment("HL", ["2", "1", "21", "1"]))

        # NM1 - Provider name
        provider_type = "1" if r.provider_last_name else "2"
        segments.append(Segment("NM1", [
            "1P",  # Provider
            provider_type,
            r.provider_last_name or "",
            r.provider_first_name or "",
            "",
            "",
            "",
            "XX",  # NPI
            r.provider_npi,
        ]))

        # REF - Provider Tax ID (if provided)
        if r.provider_tax_id:
            segments.append(Segment("REF", ["TJ", r.provider_tax_id]))

        # HL - Subscriber - Level 3
        has_dependent = r.subscriber_relationship != "18"
        segments.append(Segment("HL", [
            "3", "2", "22", "1" if has_dependent else "0",
        ]))

        # TRN - Trace number
        segments.append(Segment("TRN", ["1", "1", "9AVAILITY"]))

        # NM1 - Subscriber
        segments.append(Segment("NM1", [
            "IL",  # Insured
            "1",   # Person
            r.patient_last_name,
            r.patient_first_name,
            "",
            "",
            "",
            "MI",  # Member ID
            r.member_id,
        ]))

        # DMG - Subscriber demographics
        segments.append(Segment("DMG", [
            "D8",
            r.patient_birth_date.strftime("%Y%m%d"),
            r.patient_gender or "",
        ]))

        # DTP - Service date
        if r.as_of_date:
            segments.append(Segment("DTP", [
                "291",  # Plan date
                "D8",
                r.as_of_date.strftime("%Y%m%d"),
            ]))

        # EQ - Eligibility inquiry
        for st in r.service_type or ["30"]:  # Default: health benefit plan coverage
            segments.append(Segment("EQ", [st]))

        return segments

    def to_edi(
        self,
        sender_id: str,
        receiver_id: str,
        *,
        control_number: str = "000000001",
    ) -> str:
        """Build complete 270 EDI string with envelope."""
        envelope = X12Envelope(
            sender_id=sender_id,
            receiver_id=receiver_id,
            transaction_set_code="270",
            control_number=control_number,
        )
        return envelope.wrap(self.build_segments())
