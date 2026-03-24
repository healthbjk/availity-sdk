from __future__ import annotations

from availity.models.claim_status import ClaimStatusRequest
from availity.x12.envelope import X12Envelope
from availity.x12.segments import Segment


class ClaimStatus276Builder:
    """Builds an X12 276 claim status request from structured data."""

    def __init__(self, request: ClaimStatusRequest) -> None:
        self._request = request

    def build_segments(self) -> list[Segment]:
        """Generate the inner segments for a 276 transaction."""
        r = self._request
        segments: list[Segment] = []

        # BHT - Beginning of Hierarchical Transaction
        segments.append(Segment("BHT", [
            "0010",  # Structure code
            "13",    # Purpose: Request
            "",      # Reference ID
            "",      # Date
            "",      # Time
        ]))

        # HL - Information Source (Payer) - Level 1
        segments.append(Segment("HL", ["1", "", "20", "1"]))

        # NM1 - Payer
        segments.append(Segment("NM1", [
            "PR", "2", "", "", "", "", "", "PI", r.payer_id,
        ]))

        # HL - Information Receiver (Provider) - Level 2
        segments.append(Segment("HL", ["2", "1", "21", "1"]))

        # NM1 - Provider
        segments.append(Segment("NM1", [
            "41",  # Submitter
            "1" if r.provider_last_name else "2",
            r.provider_last_name or "",
            "",
            "",
            "",
            "",
            "XX",
            r.provider_npi,
        ]))

        # HL - Subscriber - Level 3
        segments.append(Segment("HL", ["3", "2", "22", "0"]))

        # NM1 - Subscriber
        segments.append(Segment("NM1", [
            "IL", "1",
            r.patient_last_name,
            r.patient_first_name,
            "",
            "",
            "",
            "MI",
            r.subscriber_member_id,
        ]))

        # DMG - Demographics
        segments.append(Segment("DMG", [
            "D8",
            r.patient_birth_date.strftime("%Y%m%d"),
        ]))

        # TRN - Trace
        segments.append(Segment("TRN", ["1", "1", "9AVAILITY"]))

        # REF - Claim tracking number
        if r.tracking_number:
            segments.append(Segment("REF", ["1K", r.tracking_number]))

        # DTP - Service date range
        if r.service_date_from:
            date_range = r.service_date_from.strftime("%Y%m%d")
            if r.service_date_to:
                date_range += "-" + r.service_date_to.strftime("%Y%m%d")
                segments.append(Segment("DTP", ["472", "RD8", date_range]))
            else:
                segments.append(Segment("DTP", ["472", "D8", date_range]))

        # AMT - Claim amount
        if r.claim_amount:
            segments.append(Segment("AMT", ["T3", r.claim_amount]))

        return segments

    def to_edi(
        self,
        sender_id: str,
        receiver_id: str,
        *,
        control_number: str = "000000001",
    ) -> str:
        """Build complete 276 EDI string with envelope."""
        envelope = X12Envelope(
            sender_id=sender_id,
            receiver_id=receiver_id,
            transaction_set_code="276",
            control_number=control_number,
        )
        return envelope.wrap(self.build_segments())
