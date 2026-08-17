"""Concurrent TCP connect scanner for authorized targets."""

from __future__ import annotations

from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
import logging
import socket

from netscope.models import PortResult
from netscope.services import identify_service
from netscope.utils import PORT_MAX, PORT_MIN, validate_timeout, validate_workers

logger = logging.getLogger(__name__)


class TCPScanner:
    """Perform bounded concurrent TCP connection attempts.

    The scanner only attempts a normal TCP connection. It neither sends payloads
    nor attempts to authenticate to discovered services.
    """

    def __init__(self, timeout: float = 1.0, workers: int = 100) -> None:
        self.timeout = validate_timeout(timeout)
        self.workers = validate_workers(workers)

    def scan(self, ports: Sequence[int], addresses: Sequence[str]) -> list[PortResult]:
        """Scan *ports* against resolved *addresses* concurrently.

        Results retain ascending port order regardless of worker completion
        order. A port is open if any resolved address accepts a connection.
        """
        normalized_ports = sorted(set(ports))
        for port in normalized_ports:
            if not PORT_MIN <= port <= PORT_MAX:
                raise ValueError(f"Port {port} is outside {PORT_MIN}-{PORT_MAX}.")

        if not addresses:
            return [
                PortResult(port, "error", identify_service(port), "No resolved address.")
                for port in normalized_ports
            ]

        worker_count = min(self.workers, len(normalized_ports) or 1)
        with ThreadPoolExecutor(max_workers=worker_count) as executor:
            return list(
                executor.map(
                    lambda port: self.scan_port(port, addresses),
                    normalized_ports,
                )
            )

    def scan_port(self, port: int, addresses: Sequence[str]) -> PortResult:
        """Attempt a TCP connection to *port* on each resolved address."""
        service = identify_service(port)
        saw_refused = False
        saw_timeout = False
        last_error: str | None = None

        for address in addresses:
            try:
                logger.debug("Connecting to %s:%d", address, port)
                with socket.create_connection((address, port), timeout=self.timeout):
                    logger.debug("Port %d is open on %s", port, address)
                    return PortResult(port, "open", service)
            except ConnectionRefusedError:
                saw_refused = True
                logger.debug("Port %d refused a connection on %s", port, address)
            except socket.timeout:
                saw_timeout = True
                logger.debug("Port %d timed out on %s", port, address)
            except OSError as error:
                last_error = str(error) or error.__class__.__name__
                logger.debug("Port %d produced an error on %s: %s", port, address, error)

        if saw_refused:
            return PortResult(port, "closed", service)
        if saw_timeout:
            return PortResult(port, "filtered", service, "Connection timed out.")
        return PortResult(port, "error", service, last_error or "Connection failed.")
