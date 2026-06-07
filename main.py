import argparse
import sys
from pathlib import Path

from apache_log_parser.parsers.apache_log_parser import ApacheLogParser
from apache_log_parser.repositories.geo_ip_country_lookup import GeoIpCountryLookup
from apache_log_parser.repositories.report_writer import write_report
from apache_log_parser.services.server_log_breakdown_report import (
    FIELD_DEFINITIONS,
    ServerLogBreakdownReport,
)

PROJECT_ROOT = Path(__file__).resolve().parent
GEOIP_DATABASE = PROJECT_ROOT / "data" / "GeoLite2-Country.mmdb"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "apache_log_breakdown"

DEFAULT_FIELDS = list(FIELD_DEFINITIONS)


def _parse_fields(value: str) -> list[str]:
    fields = [field.strip() for field in value.split(",") if field.strip()]
    unknown = [field for field in fields if field not in FIELD_DEFINITIONS]
    if unknown:
        raise argparse.ArgumentTypeError(
            f"Unknown field(s): {', '.join(unknown)}. "
            f"Available fields: {', '.join(FIELD_DEFINITIONS)}"
        )
    return fields


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Produce a percentage breakdown of an Apache log by Country, OS, and Browser."
    )
    parser.add_argument("log_file", type=Path, help="Path to the log file to analyze")
    parser.add_argument(
        "--format",
        choices=["apache"],
        default="apache",
        help="Log format to parse (default: apache)",
    )
    parser.add_argument(
        "--report-type",
        choices=["full", "top5"],
        default="top5",
        help="Report strategy: full breakdown or top 5 + Other (default: top5)",
    )
    parser.add_argument(
        "--fields",
        type=_parse_fields,
        default=DEFAULT_FIELDS,
        help=f"Comma-separated dimensions to break down (default: {','.join(DEFAULT_FIELDS)})",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    geo_lookup = GeoIpCountryLookup(GEOIP_DATABASE)
    parser = ApacheLogParser(geo_lookup)

    records = []
    skipped = 0
    with args.log_file.open(encoding="utf-8") as log_file:
        for line in log_file:
            record = parser.parse(line)
            if record is not None:
                records.append(record)
            else:
                skipped += 1

    if skipped:
        print(f"Skipped {skipped} malformed line(s)", file=sys.stderr)

    report = ServerLogBreakdownReport(records, fields=args.fields, report_type=args.report_type).render()
    output_path = write_report(report, OUTPUT_DIR)
    print(f"Report written to {output_path}")


if __name__ == "__main__":
    main()
