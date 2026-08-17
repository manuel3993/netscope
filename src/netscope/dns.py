"""DNS resolution isolated from the scan implementation."""

from __future__ import annotations

import logging
import socket

from netscope.models import DNSResult

logger = logging.getLogger(__name__)


def resolve_dns(host: str) -> DNSResult:
    """Resolve *host* to unique IPv4 and IPv6 addresses.

    Resolution failures are represented in the returned model so callers can
    present a useful error without having to know ``socket.gaierror`` details.
    """
    try:
        records = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except socket.gaierror as error:
        message = f"DNS resolution failed: {error}"
        logger.warning("Could not resolve %s: %s", host, error)
        return DNSResult(
            requested_host=host,
            canonical_name=host,
            addresses=[],
            error=message,
        )

    addresses: list[str] = []
    seen: set[str] = set()
    canonical_name = host
    for _family, _socktype, _protocol, canonical, sockaddr in records:
        if canonical:
            canonical_name = canonical
        address = str(sockaddr[0])
        if address not in seen:
            seen.add(address)
            addresses.append(address)

    if not addresses:
        message = "DNS resolution returned no usable addresses."
        logger.warning("No usable addresses were returned for %s", host)
        return DNSResult(host, canonical_name, [], message)

    logger.debug("Resolved %s to %s", host, ", ".join(addresses))
    return DNSResult(host, canonical_name, addresses)
