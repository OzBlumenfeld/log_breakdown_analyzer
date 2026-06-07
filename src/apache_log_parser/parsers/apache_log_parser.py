import re

from apache_log_parser.models.parsed_record import ParsedRecord
from apache_log_parser.parsers.log_parser import LogParser
from apache_log_parser.parsers.user_agent_parser import parse_client_info
from apache_log_parser.repositories.geo_ip_country_lookup import GeoIpCountryLookup


class ApacheLogParser(LogParser):
    """Parses lines in the Apache combined log format and enriches them with country/OS/browser."""

    # ip ... [timestamp] "request" status size "referrer" "user_agent"
    _LINE_PATTERN = re.compile(
        r'^(?P<ip>\S+) \S+ \S+ \[[^\]]+\] "[^"]*" \d+ \S+ "[^"]*" "(?P<user_agent>[^"]*)"'
    )

    def __init__(self, geo_lookup: GeoIpCountryLookup):
        self._geo_lookup = geo_lookup

    def parse(self, line: str) -> ParsedRecord | None:
        match = self._LINE_PATTERN.match(line)
        if not match:
            return None

        country = self._geo_lookup.lookup(match.group("ip"))
        client_info = parse_client_info(match.group("user_agent"))
        return ParsedRecord(
            country=country,
            operating_system=client_info.operating_system,
            browser=client_info.browser,
        )
