"""Tests for epictl package."""

import pytest
import typer
from typer.testing import CliRunner

from epictl.cli import app


def test_cli_help_exit_zero():
    """Invoking CLI with --help shows help and exits 0."""
    runner = CliRunner()
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "test-command" in result.output


def test_cli_command_runs():
    """Test command with --test-command option prints and exits 0."""
    runner = CliRunner()
    result = runner.invoke(app, ["--test-command", "hello"])
    assert result.exit_code == 0
    assert "Running command: hello" in result.output
