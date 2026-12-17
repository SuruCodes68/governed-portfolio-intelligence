from typer.testing import CliRunner

from governed_portfolio.cli import app


def test_cli_help_lists_commands():
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "quality" in result.output
    assert "governance" in result.output
    assert "retrieval" in result.output
    assert "export-sample" in result.output