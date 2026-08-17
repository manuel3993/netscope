"""Application orchestration for the NetScope command-line interface."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
from pathlib import Path
import sys
from time import perf_counter
from typing import Sequence

from netscope.cli import build_parser
from netscope.dns import resolve_dns
from netscope.exporters import ExportError, export_csv, export_json
from netscope.models import ScanReport
from netscope.scanner import TCPScanner
from netscope.utils import (
    ValidationError,
    parse_ports,
    validate_host,
    validate_timeout,
    validate_workers,
)


def configure_logging(verbose: bool, log_file: str | None) -> None:
    """Configure console logging and an optional UTF-8 log file."""
    handlers: list[logging.Handler] = [logging.StreamHandler()]
    if log_file:
        try:
            path = Path(log_file)
            path.parent.mkdir(parents=True, exist_ok=True)
            handlers.append(logging.FileHandler(path, encoding="utf-8"))
        except OSError as error:
            raise ExportError(f"Could not configure log file '{log_file}': {error}") from error

    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
        force=True,
    )


def print_summary(report: ScanReport) -> None:
    """Print a compact human-readable result summary."""
    summary = report.summary
    addresses = ", ".join(report.dns.addresses)
    print(f"NetScope report for: {report.host}")
    print(f"Resolved addresses: {addresses}")
    print(
        "Ports scanned: {scanned} | Open: {open} | Closed: {closed} | "
        "Filtered: {filtered} | Errors: {error}".format(**summary)
    )
    print(f"Duration: {report.duration_seconds:.2f} seconds")

    open_ports = [port for port in report.ports if port.state == "open"]
    if not open_ports:
        print("\nNo open TCP ports were found in the requested set.")
        return

    print("\nOpen ports:")
    print("  PORT   SERVICE")
    for port in open_ports:
        print(f"  {port.port:<6} {port.service}")


def main(argv: Sequence[str] | None = None) -> int:
    """Run NetScope and return a process exit code."""
    parser = build_parser()
    arguments = parser.parse_args(argv)

    try:
        host = validate_host(arguments.host)
        ports = parse_ports(arguments.ports)
        timeout = validate_timeout(arguments.timeout)
        workers = validate_workers(arguments.workers)
        configure_logging(arguments.verbose, arguments.log_file)
    except (ValidationError, ExportError) as error:
        parser.error(str(error))

    logger = logging.getLogger(__name__)
    logger.info("Starting authorized TCP scan of %s across %d port(s)", host, len(ports))
    dns_result = resolve_dns(host)
    if dns_result.error:
        print(f"Error: {dns_result.error}", file=sys.stderr)
        return 2

    started = perf_counter()
    scanner = TCPScanner(timeout=timeout, workers=workers)
    results = scanner.scan(ports, dns_result.addresses)
    duration = perf_counter() - started
    report = ScanReport(
        host=host,
        scanned_at=datetime.now(timezone.utc).isoformat(),
        timeout=timeout,
        workers=workers,
        dns=dns_result,
        ports=results,
        duration_seconds=round(duration, 4),
    )

    print_summary(report)
    try:
        if arguments.json_output:
            path = export_json(report, arguments.json_output)
            print(f"JSON report written to: {path}")
        if arguments.csv_output:
            path = export_csv(report, arguments.csv_output)
            print(f"CSV report written to: {path}")
    except ExportError as error:
        logger.error("Export failed: %s", error)
        print(f"Error: {error}", file=sys.stderr)
        return 2

    logger.info("Scan completed in %.2f seconds", duration)
    return 0
