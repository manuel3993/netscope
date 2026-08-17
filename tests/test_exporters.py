"""Tests for report export formats."""

import csv
import json

from netscope.exporters import export_csv, export_json
from netscope.models import DNSResult, PortResult, ScanReport


def make_report() -> ScanReport:
    """Create deterministic data for exporter tests."""
    return ScanReport(
        host="127.0.0.1",
        scanned_at="2026-01-01T00:00:00+00:00",
        timeout=1.0,
        workers=10,
        dns=DNSResult("127.0.0.1", "127.0.0.1", ["127.0.0.1"]),
        ports=[
            PortResult(80, "open", "http"),
            PortResult(81, "closed", "unknown"),
        ],
        duration_seconds=0.1,
    )


def test_export_json_writes_complete_report(tmp_path) -> None:
    destination = export_json(make_report(), tmp_path / "reports" / "scan.json")

    content = json.loads(destination.read_text(encoding="utf-8"))
    assert content["host"] == "127.0.0.1"
    assert content["summary"]["open"] == 1
    assert content["ports"][0]["service"] == "http"


def test_export_csv_writes_one_row_per_port(tmp_path) -> None:
    destination = export_csv(make_report(), tmp_path / "scan.csv")

    with destination.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    assert len(rows) == 2
    assert rows[0]["port"] == "80"
    assert rows[1]["state"] == "closed"
