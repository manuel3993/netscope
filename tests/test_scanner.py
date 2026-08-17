"""Tests for TCP scan behavior using mocked sockets."""

from __future__ import annotations

import socket

import pytest

from netscope.scanner import TCPScanner


class ConnectedSocket:
    """Minimal context manager that represents a successful connection."""

    def __enter__(self) -> "ConnectedSocket":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        return False


def test_scan_reports_open_closed_and_filtered_ports(monkeypatch) -> None:
    def fake_connection(address, timeout):
        _host, port = address
        if port == 80:
            return ConnectedSocket()
        if port == 81:
            raise ConnectionRefusedError()
        raise socket.timeout()

    monkeypatch.setattr("netscope.scanner.socket.create_connection", fake_connection)
    scanner = TCPScanner(timeout=0.5, workers=3)

    results = scanner.scan([82, 80, 81], ["127.0.0.1"])

    assert [result.port for result in results] == [80, 81, 82]
    assert [result.state for result in results] == ["open", "closed", "filtered"]
    assert results[0].service == "http"


def test_scan_uses_second_address_when_first_fails(monkeypatch) -> None:
    def fake_connection(address, timeout):
        host, _port = address
        if host == "192.0.2.1":
            raise ConnectionRefusedError()
        return ConnectedSocket()

    monkeypatch.setattr("netscope.scanner.socket.create_connection", fake_connection)

    result = TCPScanner().scan_port(443, ["192.0.2.1", "192.0.2.2"])

    assert result.state == "open"
    assert result.service == "https"


def test_scan_reports_error_without_addresses() -> None:
    result = TCPScanner().scan([80], [])[0]

    assert result.state == "error"
    assert result.error == "No resolved address."


def test_scan_rejects_invalid_port() -> None:
    with pytest.raises(ValueError):
        TCPScanner().scan([0], ["127.0.0.1"])
