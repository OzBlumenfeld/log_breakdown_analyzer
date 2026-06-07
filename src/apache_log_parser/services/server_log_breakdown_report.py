from collections import Counter

from apache_log_parser.models.parsed_record import ParsedRecord

# Maps a CLI-facing field name to (display label, ParsedRecord field name).
# To report a new dimension: add the field to ParsedRecord, populate it during
# parsing/enrichment, then add a matching entry here.
FIELD_DEFINITIONS = {
    "country": ("Country", "country"),
    "os": ("OS", "operating_system"),
    "browser": ("Browser", "browser"),
}

TOP_N = 5
OTHER_LABEL = "Other"


class ServerLogBreakdownReport:
    """Renders the percentage breakdown of parsed records across the selected dimensions."""

    def __init__(self, records: list[ParsedRecord], fields: list[str], report_type: str):
        self._records = records
        self._fields = fields
        self._report_type = report_type

    def render(self) -> str:
        return "\n\n".join(
            self._render_dimension(*FIELD_DEFINITIONS[field]) for field in self._fields
        )

    def _render_dimension(self, label: str, field: str) -> str:
        total = len(self._records)
        counts = Counter(getattr(record, field) for record in self._records)
        lines = [f"{label}:"]
        for value, count in self._entries(counts, total):
            lines.append(f"{value} {count / total * 100:.2f}%")
        return "\n".join(lines)

    def _entries(self, counts: Counter, total: int) -> list[tuple[str, int]]:
        if self._report_type == "top5" and len(counts) > TOP_N:
            top = counts.most_common(TOP_N)
            other_count = total - sum(count for _, count in top)
            return top + [(OTHER_LABEL, other_count)]
        return counts.most_common()
