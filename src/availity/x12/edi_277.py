from __future__ import annotations


from availity.models.claim_status import ClaimDetail, ClaimStatusResponse
from availity.models.common import PayerRef, ProviderRef
from availity.x12.segments import find_segments, parse_edi


class ClaimStatus277Parser:
    """Parses an X12 277 claim status response into structured data."""

    def __init__(self, raw_edi: str) -> None:
        self._raw = raw_edi
        self._segments = parse_edi(raw_edi)

    def parse(self) -> ClaimStatusResponse:
        """Parse the 277 EDI into a ClaimStatusResponse."""
        payer = self._parse_payer()
        provider = self._parse_provider()
        claims = self._parse_claims()
        patient_last, patient_first = self._parse_patient_name()

        return ClaimStatusResponse(
            statusCode="4",
            payer=payer,
            provider=provider,
            claims=claims,
            patientLastName=patient_last,
            patientFirstName=patient_first,
        )

    def _parse_payer(self) -> PayerRef | None:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] == "PR":
                payer_id = str(seg.elements[8]) if len(seg.elements) > 8 else ""
                return PayerRef(payerId=payer_id)
        return None

    def _parse_provider(self) -> ProviderRef | None:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] in ("41", "1P"):
                npi = str(seg.elements[8]) if len(seg.elements) > 8 else ""
                return ProviderRef(npi=npi)
        return None

    def _parse_patient_name(self) -> tuple[str | None, str | None]:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] == "IL":
                last = str(seg.elements[2]) if len(seg.elements) > 2 else None
                first = str(seg.elements[3]) if len(seg.elements) > 3 else None
                return last, first
        return None, None

    def _parse_claims(self) -> list[ClaimDetail]:
        claims: list[ClaimDetail] = []

        # Find STC segments (Status Information)
        for seg in find_segments(self._segments, "STC"):
            if not seg.elements:
                continue

            # STC01 is a composite: category:code:entity
            status_info = seg.elements[0]
            if isinstance(status_info, list):
                category_code = status_info[0] if len(status_info) > 0 else None
                status_code = status_info[1] if len(status_info) > 1 else None
            else:
                category_code = status_info
                status_code = None

            claim = ClaimDetail(
                statusCategoryCode=category_code,
                claimStatusCode=status_code,
                claimAmount=str(seg.elements[3]) if len(seg.elements) > 3 else None,
                paidAmount=str(seg.elements[4]) if len(seg.elements) > 4 else None,
            )
            claims.append(claim)

        return claims
