from __future__ import annotations

from datetime import datetime

from availity.x12.segments import Segment


class X12Envelope:
    """Wraps X12 transaction segments in ISA/GS/ST...SE/GE/IEA envelope."""

    def __init__(
        self,
        sender_id: str,
        receiver_id: str,
        transaction_set_code: str,
        *,
        sender_qualifier: str = "ZZ",
        receiver_qualifier: str = "ZZ",
        version: str = "005010X279A1",
        control_number: str = "000000001",
    ) -> None:
        self.sender_id = sender_id
        self.receiver_id = receiver_id
        self.transaction_set_code = transaction_set_code
        self.sender_qualifier = sender_qualifier
        self.receiver_qualifier = receiver_qualifier
        self.version = version
        self.control_number = control_number

    def wrap(self, inner_segments: list[Segment]) -> str:
        """Wrap inner segments in ISA/GS/ST...SE/GE/IEA envelope and return EDI string."""
        now = datetime.now()
        date_str = now.strftime("%y%m%d")
        time_str = now.strftime("%H%M")

        # Segment count includes ST and SE
        segment_count = len(inner_segments) + 2

        isa = Segment("ISA", [
            "00",
            "          ",  # Auth info (10 chars)
            "00",
            "          ",  # Security info (10 chars)
            self.sender_qualifier,
            self.sender_id.ljust(15),
            self.receiver_qualifier,
            self.receiver_id.ljust(15),
            date_str,
            time_str,
            "^",  # Repetition separator
            "00501",
            self.control_number.zfill(9),
            "0",  # Ack requested
            "P",  # Production
            ":",  # Component separator
        ])

        gs = Segment("GS", [
            self._functional_id(),
            self.sender_id,
            self.receiver_id,
            now.strftime("%Y%m%d"),
            time_str,
            self.control_number,
            "X",
            self.version,
        ])

        st = Segment("ST", [
            self.transaction_set_code,
            self.control_number.zfill(4),
            self.version,
        ])

        se = Segment("SE", [
            str(segment_count),
            self.control_number.zfill(4),
        ])

        ge = Segment("GE", ["1", self.control_number])
        iea = Segment("IEA", ["1", self.control_number.zfill(9)])

        all_segments = [isa, gs, st, *inner_segments, se, ge, iea]
        return "\n".join(seg.render() for seg in all_segments)

    def _functional_id(self) -> str:
        """Return the GS01 functional identifier code for the transaction set."""
        mapping = {
            "270": "HS",
            "271": "HB",
            "276": "HR",
            "277": "HN",
            "278": "HI",
        }
        return mapping.get(self.transaction_set_code, "HS")
