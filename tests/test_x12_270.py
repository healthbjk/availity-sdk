from datetime import date

from availity.models.coverages import CoverageRequest
from availity.x12.edi_270 import Eligibility270Builder
from availity.x12.segments import parse_edi


class TestEligibility270Builder:
    def _make_request(self) -> CoverageRequest:
        return CoverageRequest(
            payerId="BCBS",
            providerNpi="1234567890",
            providerLastName="Jones",
            memberId="MEM001",
            patientBirthDate="1990-01-15",
            patientLastName="Smith",
            patientFirstName="John",
            patientGender="M",
            serviceType=["30"],
            asOfDate="2024-01-15",
        )

    def test_build_segments(self):
        builder = Eligibility270Builder(self._make_request())
        segments = builder.build_segments()

        # Check that we have the expected segment types
        seg_ids = [s.segment_id for s in segments]
        assert "BHT" in seg_ids
        assert "HL" in seg_ids
        assert "NM1" in seg_ids
        assert "DMG" in seg_ids
        assert "EQ" in seg_ids

    def test_payer_nm1(self):
        builder = Eligibility270Builder(self._make_request())
        segments = builder.build_segments()

        nm1_payer = [s for s in segments if s.segment_id == "NM1" and s.elements[0] == "PR"]
        assert len(nm1_payer) == 1
        assert nm1_payer[0].elements[7] == "PI"
        assert nm1_payer[0].elements[8] == "BCBS"

    def test_provider_nm1(self):
        builder = Eligibility270Builder(self._make_request())
        segments = builder.build_segments()

        nm1_provider = [s for s in segments if s.segment_id == "NM1" and s.elements[0] == "1P"]
        assert len(nm1_provider) == 1
        assert nm1_provider[0].elements[8] == "1234567890"

    def test_subscriber_nm1(self):
        builder = Eligibility270Builder(self._make_request())
        segments = builder.build_segments()

        nm1_sub = [s for s in segments if s.segment_id == "NM1" and s.elements[0] == "IL"]
        assert len(nm1_sub) == 1
        assert nm1_sub[0].elements[2] == "Smith"
        assert nm1_sub[0].elements[3] == "John"
        assert nm1_sub[0].elements[8] == "MEM001"

    def test_to_edi_produces_valid_string(self):
        builder = Eligibility270Builder(self._make_request())
        edi = builder.to_edi("SENDER01", "RECEIVER01")

        # Should be parseable
        segments = parse_edi(edi)

        # Check envelope
        seg_ids = [s.segment_id for s in segments]
        assert seg_ids[0] == "ISA"
        assert seg_ids[1] == "GS"
        assert seg_ids[2] == "ST"
        assert seg_ids[-1] == "IEA"
        assert seg_ids[-2] == "GE"
        assert seg_ids[-3] == "SE"

        # ST should reference 270
        st = [s for s in segments if s.segment_id == "ST"][0]
        assert st.elements[0] == "270"
