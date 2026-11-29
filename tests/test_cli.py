import json

from ai_code_reviewer.cli import main


def test_cli_json_report(tmp_path, monkeypatch):
    source = tmp_path / "sample.py"
    source.write_text("eval(value)\n", encoding="utf-8")
    report = tmp_path / "report.json"
    monkeypatch.setattr(
        "sys.argv",
        [
            "ai-reviewer",
            str(source),
            "--format",
            "json",
            "--output",
            str(report),
            "--fail-on",
            "high",
        ],
    )
    assert main() == 1
    assert json.loads(report.read_text(encoding="utf-8"))["finding_count"] == 1
