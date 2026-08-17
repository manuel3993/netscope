"""NetScope: educational TCP network analysis for authorized environments."""

from netscope.models import DNSResult, PortResult, ScanReport
from netscope.scanner import TCPScanner

__all__ = ["DNSResult", "PortResult", "ScanReport", "TCPScanner"]
__version__ = "1.0.0"
