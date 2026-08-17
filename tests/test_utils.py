"""Tests for input parsing and validation."""

import pytest

from netscope.utils import (
    ValidationError,
    parse_ports,
    validate_host,
    validate_timeout,
    validate_workers,
)


def test_parse_ports_expands_ranges_sorts_and_removes_duplicates() -> None:
    assert parse_ports("443,80,20-22,22") == [20, 21, 22, 80, 443]


@pytest.mark.parametrize("value", ["", "80,,443", "abc", "0", "65536", "100-1"])
def test_parse_ports_rejects_invalid_values(value: str) -> None:
    with pytest.raises(ValidationError):
        parse_ports(value)


def test_validate_host_normalizes_whitespace_at_edges() -> None:
    assert validate_host("  127.0.0.1  ") == "127.0.0.1"


@pytest.mark.parametrize("value", ["", "host name"])
def test_validate_host_rejects_empty_or_whitespace(value: str) -> None:
    with pytest.raises(ValidationError):
        validate_host(value)


@pytest.mark.parametrize("value", [0.0, -1.0, 61.0])
def test_validate_timeout_rejects_out_of_range_values(value: float) -> None:
    with pytest.raises(ValidationError):
        validate_timeout(value)


@pytest.mark.parametrize("value", [0, 513])
def test_validate_workers_rejects_out_of_range_values(value: int) -> None:
    with pytest.raises(ValidationError):
        validate_workers(value)
