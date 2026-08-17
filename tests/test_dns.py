"""Tests for DNS resolution without external network access."""

import socket

from netscope.dns import resolve_dns


def test_resolve_dns_collects_unique_addresses(monkeypatch) -> None:
    records = [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "example.test", ("192.0.2.10", 0)),
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.10", 0)),
        (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("2001:db8::10", 0, 0, 0)),
    ]
    monkeypatch.setattr("netscope.dns.socket.getaddrinfo", lambda *args, **kwargs: records)

    result = resolve_dns("example.test")

    assert result.error is None
    assert result.canonical_name == "example.test"
    assert result.addresses == ["192.0.2.10", "2001:db8::10"]


def test_resolve_dns_returns_error_model_when_lookup_fails(monkeypatch) -> None:
    def fail_lookup(*args, **kwargs):
        raise socket.gaierror(-2, "Name or service not known")

    monkeypatch.setattr("netscope.dns.socket.getaddrinfo", fail_lookup)

    result = resolve_dns("missing.test")

    assert result.addresses == []
    assert result.error is not None
    assert "DNS resolution failed" in result.error
