"""Tests for top-level command orchestration."""

from netscope.main import main
from netscope.models import DNSResult, PortResult


def test_main_runs_with_mocked_network(monkeypatch, capsys) -> None:
    class FakeScanner:
        def __init__(self, timeout: float, workers: int) -> None:
            assert timeout == 0.2
            assert workers == 2

        def scan(self, ports, addresses):
            assert ports == [80, 443]
            assert addresses == ["127.0.0.1"]
            return [PortResult(80, "open", "http"), PortResult(443, "closed", "https")]

    monkeypatch.setattr(
        "netscope.main.resolve_dns",
        lambda host: DNSResult(host, host, ["127.0.0.1"]),
    )
    monkeypatch.setattr("netscope.main.TCPScanner", FakeScanner)

    exit_code = main(
        [
            "127.0.0.1",
            "--ports",
            "80,443",
            "--timeout",
            "0.2",
            "--workers",
            "2",
        ]
    )

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "Open: 1" in output
    assert "80" in output


def test_main_returns_error_when_dns_fails(monkeypatch) -> None:
    monkeypatch.setattr(
        "netscope.main.resolve_dns",
        lambda host: DNSResult(host, host, [], "DNS resolution failed: simulated"),
    )

    assert main(["missing.test", "--ports", "80"]) == 2
