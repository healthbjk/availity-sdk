from __future__ import annotations

from datetime import date, datetime

from availity.models.coverages import Benefit, CoverageResponse, Plan
from availity.models.common import PatientRef, PayerRef, ProviderRef, SubscriberRef
from availity.x12.segments import find_segments, parse_edi


class Eligibility271Parser:
    """Parses an X12 271 eligibility response into structured data."""

    def __init__(self, raw_edi: str) -> None:
        self._raw = raw_edi
        self._segments = parse_edi(raw_edi)

    def parse(self) -> CoverageResponse:
        """Parse the 271 EDI into a CoverageResponse."""
        payer = self._parse_payer()
        provider = self._parse_provider()
        subscriber = self._parse_subscriber()
        patient = self._parse_patient()
        plans = self._parse_plans()
        benefits = self._parse_benefits()

        return CoverageResponse(
            statusCode="4",
            payer=payer,
            requesting_provider=provider,
            subscriber=subscriber,
            patient=patient,
            plans=plans,
            benefits=benefits,
        )

    def _parse_payer(self) -> PayerRef | None:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] == "PR":
                payer_id = str(seg.elements[8]) if len(seg.elements) > 8 else ""
                name = str(seg.elements[2]) if len(seg.elements) > 2 else None
                return PayerRef(payerId=payer_id, payerName=name)
        return None

    def _parse_provider(self) -> ProviderRef | None:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] == "1P":
                npi = str(seg.elements[8]) if len(seg.elements) > 8 else ""
                last = str(seg.elements[2]) if len(seg.elements) > 2 else None
                first = str(seg.elements[3]) if len(seg.elements) > 3 else None
                return ProviderRef(npi=npi, lastName=last, firstName=first)
        return None

    def _parse_subscriber(self) -> SubscriberRef | None:
        for seg in find_segments(self._segments, "NM1"):
            if seg.elements and seg.elements[0] == "IL":
                member_id = str(seg.elements[8]) if len(seg.elements) > 8 else ""
                last = str(seg.elements[2]) if len(seg.elements) > 2 else None
                first = str(seg.elements[3]) if len(seg.elements) > 3 else None
                return SubscriberRef(memberId=member_id, lastName=last, firstName=first)
        return None

    def _parse_patient(self) -> PatientRef | None:
        sub = self._parse_subscriber()
        if not sub:
            return None

        birth_date = date.today()
        for seg in find_segments(self._segments, "DMG"):
            if len(seg.elements) >= 2:
                try:
                    birth_date = datetime.strptime(str(seg.elements[1]), "%Y%m%d").date()
                except ValueError:
                    pass
                break

        return PatientRef(
            firstName=sub.first_name or "",
            lastName=sub.last_name or "",
            birthDate=birth_date,
        )

    def _parse_plans(self) -> list[Plan]:
        plans: list[Plan] = []
        for seg in find_segments(self._segments, "EB"):
            if seg.elements and seg.elements[0] == "1":  # Active coverage
                plan = Plan(
                    status="Active",
                    coverage_type=str(seg.elements[1]) if len(seg.elements) > 1 else None,
                    name=str(seg.elements[3]) if len(seg.elements) > 3 else None,
                )
                plans.append(plan)
        return plans

    def _parse_benefits(self) -> list[Benefit]:
        benefits: list[Benefit] = []
        for seg in find_segments(self._segments, "EB"):
            benefit = Benefit(
                service_type_code=str(seg.elements[1]) if len(seg.elements) > 1 else None,
                coverage_level=str(seg.elements[2]) if len(seg.elements) > 2 else None,
                in_plan_network=str(seg.elements[5]) if len(seg.elements) > 5 else None,
                amount=str(seg.elements[6]) if len(seg.elements) > 6 else None,
            )
            benefits.append(benefit)
        return benefits
