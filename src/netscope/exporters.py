"""Report exporters for JSON and CSV files."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from netscope.models import ScanReport


class ExportError(RuntimeError):
    """Raised when an output report cannot be written."""


def export_json(report: ScanReport, destination: str | Path) -> Path:
    """Write *report* as indented UTF-8 JSON and return its path."""
    path = Path(destination)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except OSError as error:
        raise ExportError(f"Could not write JSON report to '{path}': {error}") from error
    return path


def export_csv(report: ScanReport, destination: str | Path) -> Path:
    """Write one CSV row per scanned port and return the output path."""
    path = Path(destination)
    fieldnames = [
        "host",
        "scanned_at",
        "port",
        "state",
        "service",
        "error",
        "duration_seconds",
    ]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            for port in report.ports:
                writer.writerow(
                    {
                        "host": report.host,
                        "scanned_at": report.scanned_at,
                        "port": port.port,
                        "state": port.state,
                        "service": port.service,
                        "error": port.error or "",
                        "duration_seconds": report.duration_seconds,
                    }
                )
    except OSError as error:
        raise ExportError(f"Could not write CSV report to '{path}': {error}") from error
    return path
