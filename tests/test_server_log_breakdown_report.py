from apache_log_parser.models.parsed_record import ParsedRecord
from apache_log_parser.services.server_log_breakdown_report import ServerLogBreakdownReport


def _record(country="USA", operating_system="Windows", browser="Chrome") -> ParsedRecord:
    return ParsedRecord(country=country, operating_system=operating_system, browser=browser)


def test_full_report_lists_every_value_sorted_by_frequency_with_two_decimals():
    records = [
        _record(country="USA"),
        _record(country="USA"),
        _record(country="USA"),
        _record(country="UK"),
    ]

    report = ServerLogBreakdownReport(records, fields=["country"], report_type="full").render()

    assert report == "Country:\nUSA 75.00%\nUK 25.00%"


def test_full_report_does_not_group_into_other():
    records = [_record(country=f"Country{i}") for i in range(7)]

    report = ServerLogBreakdownReport(records, fields=["country"], report_type="full").render()

    assert "Other" not in report
    assert report.count("\n") == 7  # header + 7 distinct countries


def test_top5_report_groups_remaining_values_into_other():
    # 6 distinct countries, one per record except "USA" which appears twice.
    records = [_record(country="USA")] * 2 + [_record(country=f"Country{i}") for i in range(5)]

    report = ServerLogBreakdownReport(records, fields=["country"], report_type="top5").render()
    lines = report.splitlines()

    assert lines[0] == "Country:"
    assert len(lines) == 1 + 5 + 1  # header + top 5 + Other
    assert lines[1] == "USA 28.57%"
    assert lines[-1].startswith("Other ")
    # The "Other" bucket holds the single remaining record (1/7 of the total).
    assert lines[-1] == "Other 14.29%"


def test_top5_report_omits_other_when_five_or_fewer_distinct_values():
    records = [_record(country=f"Country{i}") for i in range(5)]

    report = ServerLogBreakdownReport(records, fields=["country"], report_type="top5").render()

    assert "Other" not in report
    assert report.count("\n") == 5  # header + 5 distinct countries


def test_render_only_includes_selected_fields_in_requested_order():
    records = [_record(country="USA", operating_system="Windows", browser="Chrome")]

    report = ServerLogBreakdownReport(records, fields=["browser", "country"], report_type="full").render()

    assert report == "Browser:\nChrome 100.00%\n\nCountry:\nUSA 100.00%"
    assert "OS:" not in report
