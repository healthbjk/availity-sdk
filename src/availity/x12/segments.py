from __future__ import annotations

from dataclasses import dataclass, field

from availity.exceptions import X12ParseError


@dataclass
class Segment:
    """Represents a single X12 EDI segment (e.g., ISA, NM1, DTP).

    Elements can be simple strings or lists of strings (for composite/component elements).
    """

    segment_id: str
    elements: list[str | list[str]] = field(default_factory=list)

    def render(
        self,
        element_sep: str = "*",
        component_sep: str = ":",
        segment_term: str = "~",
    ) -> str:
        """Render this segment to an X12 EDI string."""
        parts = [self.segment_id]
        for elem in self.elements:
            if isinstance(elem, list):
                parts.append(component_sep.join(elem))
            else:
                parts.append(elem)
        return element_sep.join(parts) + segment_term

    @classmethod
    def parse(
        cls,
        raw: str,
        element_sep: str = "*",
        component_sep: str = ":",
    ) -> Segment:
        """Parse a raw X12 segment string into a Segment object."""
        raw = raw.strip().rstrip("~")
        if not raw:
            raise X12ParseError("Empty segment")

        parts = raw.split(element_sep)
        segment_id = parts[0]
        elements: list[str | list[str]] = []

        for part in parts[1:]:
            if component_sep in part:
                elements.append(part.split(component_sep))
            else:
                elements.append(part)

        return cls(segment_id=segment_id, elements=elements)


def parse_edi(
    raw_edi: str,
    segment_term: str = "~",
    element_sep: str = "*",
    component_sep: str = ":",
) -> list[Segment]:
    """Parse a complete X12 EDI string into a list of Segments."""
    segments = []
    for line in raw_edi.split(segment_term):
        line = line.strip()
        if line:
            segments.append(Segment.parse(line, element_sep, component_sep))
    return segments


def find_segments(segments: list[Segment], segment_id: str) -> list[Segment]:
    """Find all segments with the given segment ID."""
    return [s for s in segments if s.segment_id == segment_id]


def find_segment(segments: list[Segment], segment_id: str) -> Segment | None:
    """Find the first segment with the given segment ID."""
    for s in segments:
        if s.segment_id == segment_id:
            return s
    return None
