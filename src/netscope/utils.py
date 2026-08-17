"""Input validation and parsing helpers."""

from __future__ import annotations

import re

PORT_MIN = 1
PORT_MAX = 65535
WORKER_MIN = 1
WORKER_MAX = 512
TIMEOUT_MAX = 60.0
_PORT_ITEM = re.compile(r"^(?P<start>\d+)(?:\s*-\s*(?P<end>\d+))?$")


class ValidationError(ValueError):
    """Raised when a command-line value is invalid."""


def validate_host(value: str) -> str:
    """Validate and normalize a hostname or IP address string."""
    host = value.strip()
    if not host:
        raise ValidationError("Host cannot be empty.")
    if len(host) > 253:
        raise ValidationError("Host cannot exceed 253 characters.")
    if any(character.isspace() for character in host):
        raise ValidationError("Host cannot contain whitespace.")
    return host


def _validate_port(port: int) -> int:
    if not PORT_MIN <= port <= PORT_MAX:
        raise ValidationError(
            f"Port {port} is outside the allowed range {PORT_MIN}-{PORT_MAX}."
        )
    return port


def parse_ports(value: str) -> list[int]:
    """Parse comma-separated port numbers and inclusive ranges.

    For example, ``22,80,8000-8002`` becomes ``[22, 80, 8000, 8001, 8002]``.
    Duplicates are removed and the resulting list is sorted.
    """
    if not value or not value.strip():
        raise ValidationError("At least one port or range is required.")

    ports: set[int] = set()
    for raw_item in value.split(","):
        item = raw_item.strip()
        match = _PORT_ITEM.fullmatch(item)
        if match is None:
            raise ValidationError(
                f"Invalid port specification '{item}'. Use 80 or 8000-8100."
            )

        start = _validate_port(int(match.group("start")))
        end_text = match.group("end")
        end = _validate_port(int(end_text)) if end_text is not None else start
        if start > end:
            raise ValidationError(f"Invalid range '{item}': start must not exceed end.")
        ports.update(range(start, end + 1))

    return sorted(ports)


def validate_timeout(value: float) -> float:
    """Validate a positive, bounded socket timeout."""
    if not 0 < value <= TIMEOUT_MAX:
        raise ValidationError(f"Timeout must be greater than 0 and at most {TIMEOUT_MAX}.")
    return value


def validate_workers(value: int) -> int:
    """Validate the number of concurrent worker threads."""
    if not WORKER_MIN <= value <= WORKER_MAX:
        raise ValidationError(
            f"Workers must be between {WORKER_MIN} and {WORKER_MAX}."
        )
    return value
