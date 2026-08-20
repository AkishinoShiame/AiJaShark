"""Tests for the aijashark CLI."""

from aijashark.cli import main


def test_main_prints_recommendations(capsys):
    exit_code = main(["--name", "Alice", "--break-minutes", "45", "--liked-cuisine", "thai"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Recommendations for Alice" in captured.out


def test_main_returns_error_when_no_feasible_option(capsys):
    exit_code = main(["--break-minutes", "1"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "No feasible recommendations" in captured.out
