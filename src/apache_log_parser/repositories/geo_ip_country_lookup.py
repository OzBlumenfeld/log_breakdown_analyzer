from pathlib import Path

import maxminddb

UNKNOWN_COUNTRY = "Unknown"


class GeoIpCountryLookup:
    """Looks up the country a request originated from using a MaxMind GeoLite2-Country database."""

    def __init__(self, database_path: Path | str):
        self._reader = maxminddb.open_database(str(database_path))

    def lookup(self, ip: str) -> str:
        result = self._reader.get(ip)
        if not result:
            return UNKNOWN_COUNTRY
        return result.get("country", {}).get("names", {}).get("en", UNKNOWN_COUNTRY)
