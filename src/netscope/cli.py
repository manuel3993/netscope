"""Command-line argument definitions for NetScope."""

from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    """Create and return the NetScope command-line parser."""
    parser = argparse.ArgumentParser(
        prog="netscope",
        description=(
            "Educational TCP analysis for hosts you are explicitly authorized to scan."
        ),
        epilog="Example: python -m netscope 127.0.0.1 --ports 22,80,443",
    )
    parser.add_argument("host", help="Authorized hostname or IP address to analyze.")
    parser.add_argument(
        "--ports",
        required=True,
        help="Ports and inclusive ranges, for example: 22,80,443 or 1-1000.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="TCP connection timeout in seconds (default: 1.0).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=100,
        help="Maximum concurrent TCP connection attempts (default: 100).",
    )
    parser.add_argument(
        "--json",
        dest="json_output",
        metavar="PATH",
        help="Write the complete report as JSON to PATH.",
    )
    parser.add_argument(
        "--csv",
        dest="csv_output",
        metavar="PATH",
        help="Write one row per port as CSV to PATH.",
    )
    parser.add_argument(
        "--log-file",
        metavar="PATH",
        help="Write application logs to PATH in addition to standard error.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed diagnostic logging.",
    )
    return parser
