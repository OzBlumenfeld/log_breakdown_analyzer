from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedRecord:
    """A single parsed and enriched log line, holding only the fields the report needs."""

    country: str
    operating_system: str
    browser: str
