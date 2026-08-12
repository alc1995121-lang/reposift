import json
from pathlib import Path

from reposift.cli import main


def test_cli_writes_json(tmp_path: Path, capsys) -> None:
    (tmp_path / "app.py").write_text("def run(): pass", encoding="utf-8")
    output = tmp_path / "context.json"

    exit_code = main([str(tmp_path), "--format", "json", "--output", str(output)])

    assert exit_code == 0
    assert json.loads(output.read_text(encoding="utf-8"))["files"][0]["path"] == "app.py"
    assert "Wrote 1 files" in capsys.readouterr().err


def test_cli_reports_bad_path(capsys) -> None:
    exit_code = main(["missing-repository"])

    assert exit_code == 2
    assert "reposift:" in capsys.readouterr().err
