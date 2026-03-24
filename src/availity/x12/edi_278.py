from __future__ import annotations

from availity.models.service_reviews import ServiceReviewRequest, ServiceReviewResponse
from availity.models.common import PayerRef, ProviderRef
from availity.x12.envelope import X12Envelope
from availity.x12.segments import Segment, find_segments, parse_edi


class ServiceReview278Builder:
    """Builds an X12 278 prior authorization request from structured data."""

    def __init__(self, request: ServiceReviewRequest) -> None:
        self._request = request

    def build_segments(self) -> list[Segment]:
        """Generate the inner segments for a 278 request."""
        r = self._request
        segments: list[Segment] = []

        # BHT - Beginning of Hierarchical Transaction
        segments.append(Segment("BHT", [
            "0007",  # Structure code
            "11",    # Purpose: Request
            "",      # Reference ID
            "",      # Date
            "",      # Time
        ]))

        # HL - Utilization Management Organization (Payer) - Level 1
        segments.append(Segment("HL", ["1", "", "20", "1"]))

        # NM1 - Payer
        segments.append(Segment("NM1", [
            "X3", "2", "", "", "", "", "", "PI", r.payer_id,
        ]))

        # HL - Requester (Provider) - Level 2
        segments.append(Segment("HL", ["2", "1", "21", "1"]))

        # NM1 - Requesting provider
        segments.append(Segment("NM1", [
            "1P",
            "1" if r.provider_last_name else "2",
            r.provider_last_name or "",
            r.provider_first_name or "",
            "",
            "",
            "",
            "XX",
            r.provider_npi,
        ]))

        # REF - Provider Tax ID
        if r.provider_tax_id:
            segments.append(Segment("REF", ["TJ", r.provider_tax_id]))

        # HL - Subscriber - Level 3
        segments.append(Segment("HL", ["3", "2", "22", "1"]))

        # TRN - Trace
        segments.append(Segment("TRN", ["1", "1", "9AVAILITY"]))

        # NM1 - Subscriber
        segments.append(Segment("NM1", [
            "IL", "1",
            r.patient_last_name,
            r.patient_first_name,
            "",
            "",
            "",
            "MI",
            r.member_id,
        ]))

        # DMG - Demographics
        segments.append(Segment("DMG", [
            "D8",
            r.patient_birth_date.strftime("%Y%m%d"),
            r.patient_gender or "",
        ]))

        # HL - Patient Event - Level 4
        segments.append(Segment("HL", ["4", "3", "EV", "1"]))

        # UM - Health Care Services Review Information
        segments.append(Segment("UM", [
            r.request_type_code,
            r.service_type_code or "",
            "",  # Level of service
            "",  # Facility code
        ]))

        # Facility info
        if r.facility_npi:
            segments.append(Segment("NM1", [
                "FA", "2",
                r.facility_name or "",
                "",
                "",
                "",
                "",
                "XX",
                r.facility_npi,
            ]))

        # HI - Diagnosis codes
        for i, dx in enumerate(r.diagnosis_codes[:12]):  # Max 12 per X12 spec
            qualifier = "ABK" if i == 0 else "ABF"  # Principal vs other
            segments.append(Segment("HI", [[qualifier, dx]]))

        # SV1 - Procedure codes
        for proc in r.procedure_codes:
            segments.append(Segment("SV1", [
                ["HC", proc],
                "",  # Amount
                "UN",  # Unit
                r.quantity or "1",
            ]))

        # DTP - Service dates
        if r.service_date_from:
            date_str = r.service_date_from.strftime("%Y%m%d")
            if r.service_date_to:
                date_str += "-" + r.service_date_to.strftime("%Y%m%d")
                segments.append(Segment("DTP", ["472", "RD8", date_str]))
            else:
                segments.append(Segment("DTP", ["472", "D8", date_str]))

        return segments

    def to_edi(
        self,
        sender_id: str,
        receiver_id: str,
        *,
        control_number: str = "000000001",
    ) -> str:
        """Build complete 278 EDI string with envelope."""
        envelope = X12Envelope(
            sender_id=sender_id,
            receiver_id=receiver_id,
            transaction_set_code="278",
            control_number=control_number,
        )
        return envelope.wrap(self.build_segments())


class ServiceReview278Parser:
    """Parses an X12 278 response into structured data."""

    def __init__(self, raw_edi: str) -> None:
        self._raw = raw_edi
        self._segments = parse_edi(raw_edi)

    def parse(self) -> ServiceReviewResponse:
        """Parse the 278 response EDI into a ServiceReviewResponse."""
        payer = self._parse_payer()
        provider = self._parse_provider()
        decision, reason = self._parse_decision()
        ref_number = self._parse_reference_number()

        return ServiceReviewResponse(
            statusCode="4",
            payer=payer,
            provider=provider,
            decision=decision,
            decisionReason=reason,
            referenceNumber=ref_number,
        )

    def _parse_payer(self) -> PayerRef | None:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] in ("X3", "PR"):
                payer_id = str(seg.elements[8]) if len(seg.elements) > 8 else ""
                return PayerRef(payerId=payer_id)
        return None

    def _parse_provider(self) -> ProviderRef | None:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] == "1P":
                npi = str(seg.elements[8]) if len(seg.elements) > 8 else ""
                return ProviderRef(npi=npi)
        return None

    def _parse_decision(self) -> tuple[str | None, str | None]:
        for seg in find_segments(self._segments, "HCR"):
            if seg.elements:
                decision = str(seg.elements[0])
                reason = str(seg.elements[1]) if len(seg.elements) > 1 else None
                return decision, reason
        return None, None

    def _parse_reference_number(self) -> str | None:
        for seg in find_segments(self._segments, "REF"):
            if seg.elements and seg.elements[0] == "BB":
                return str(seg.elements[1]) if len(seg.elements) > 1 else None
        return None
