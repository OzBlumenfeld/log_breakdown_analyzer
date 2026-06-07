from abc import ABC, abstractmethod

from apache_log_parser.models.parsed_record import ParsedRecord


class LogParser(ABC):
    """Parses a single log line into the metadata the report needs (country, OS, browser, ...)."""

    @abstractmethod
    def parse(self, line: str) -> ParsedRecord | None:
        """Return a ParsedRecord for a well-formed line, or None if the line can't be parsed."""
