"""Tests for known-service identification."""

from netscope.services import identify_service


def test_identify_service_returns_known_service() -> None:
    assert identify_service(443) == "https"


def test_identify_service_returns_unknown_for_unmapped_port() -> None:
    assert identify_service(49152) == "unknown"
