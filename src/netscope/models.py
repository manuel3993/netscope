"""Data models used by NetScope."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class DNSResult:
    """Result of resolving a host name."""

    requested_host: str
    canonical_name: str
    addresses: list[str] = field(default_factory=list)
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)


@dataclass(slots=True)
class PortResult:
    """Observed TCP state for one port."""

    port: int
    state: str
    service: str
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return asdict(self)


@dataclass(slots=True)
class ScanReport:
    """Complete result of a NetScope run."""

    host: str
    scanned_at: str
    timeout: float
    workers: int
    dns: DNSResult
    ports: list[PortResult]
    duration_seconds: float

    @property
    def summary(self) -> dict[str, int]:
        """Count ports by observed state."""
        states = {"open": 0, "closed": 0, "filtered": 0, "error": 0}
        for result in self.ports:
            states[result.state] = states.get(result.state, 0) + 1
        states["scanned"] = len(self.ports)
        return states

    def to_dict(self) -> dict[str, Any]:
        """Return the report in a stable, JSON-serializable shape."""
        return {
            "host": self.host,
            "scanned_at": self.scanned_at,
            "timeout": self.timeout,
            "workers": self.workers,
            "dns": self.dns.to_dict(),
            "ports": [port.to_dict() for port in self.ports],
            "summary": self.summary,
            "duration_seconds": self.duration_seconds,
        }
