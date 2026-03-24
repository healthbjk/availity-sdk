import pytest

from availity.exceptions import X12ParseError
from availity.x12.segments import Segment, find_segment, find_segments, parse_edi


class TestSegment:
    def test_render_simple(self):
        seg = Segment("NM1", ["IL", "1", "Smith", "John"])
        assert seg.render() == "NM1*IL*1*Smith*John~"

    def test_render_composite(self):
        seg = Segment("HI", [["ABK", "M54.5"]])
        assert seg.render() == "HI*ABK:M54.5~"

    def test_render_custom_separators(self):
        seg = Segment("TST", ["A", "B"])
        assert seg.render(element_sep="|", segment_term="\n") == "TST|A|B\n"

    def test_parse_simple(self):
        seg = Segment.parse("NM1*IL*1*Smith*John~")
        assert seg.segment_id == "NM1"
        assert seg.elements == ["IL", "1", "Smith", "John"]

    def test_parse_composite(self):
        seg = Segment.parse("HI*ABK:M54.5~")
        assert seg.segment_id == "HI"
        assert seg.elements == [["ABK", "M54.5"]]

    def test_parse_empty_raises(self):
        with pytest.raises(X12ParseError):
            Segment.parse("")

    def test_roundtrip(self):
        original = "NM1*PR*2*Blue Cross****PI*BCBS~"
        seg = Segment.parse(original)
        assert seg.render() == original


class TestParseEdi:
    def test_parse_multiple_segments(self):
        edi = "ISA*00*~GS*HS*~ST*270*~SE*1*~GE*1*~IEA*1*~"
        segments = parse_edi(edi)
        assert len(segments) == 6
        assert segments[0].segment_id == "ISA"
        assert segments[2].segment_id == "ST"


class TestFindSegments:
    def test_find_segments(self):
        segments = [
            Segment("NM1", ["PR", "2", "Payer"]),
            Segment("NM1", ["IL", "1", "Smith"]),
            Segment("DTP", ["291", "D8", "20240101"]),
        ]
        nm1s = find_segments(segments, "NM1")
        assert len(nm1s) == 2

    def test_find_segment(self):
        segments = [
            Segment("BHT", ["0022"]),
            Segment("NM1", ["PR"]),
        ]
        assert find_segment(segments, "BHT") is not None
        assert find_segment(segments, "XYZ") is None
