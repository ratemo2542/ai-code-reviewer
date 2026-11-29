from pathlib import Path

import pytest

from ai_code_reviewer.scanner import collect_python_files, review_path


def test_scans_python_files_and_skips_cache(tmp_path: Path):
    (tmp_path / "app.py").write_text("eval(x)\n", encoding="utf-8")
    cache = tmp_path / "__pycache__"
    cache.mkdir()
    (cache / "ignored.py").write_text("eval(x)\n", encoding="utf-8")
    assert len(collect_python_files(tmp_path)) == 1
    assert review_path(tmp_path)[0].rule_id == "SEC001"


def test_rejects_non_python_file(tmp_path: Path):
    target = tmp_path / "notes.txt"
    target.write_text("hello", encoding="utf-8")
    with pytest.raises(ValueError):
        collect_python_files(target)


def test_rejects_symlink(tmp_path: Path):
    target = tmp_path / "source.py"
    target.write_text("pass", encoding="utf-8")
    link = tmp_path / "link.py"
    link.symlink_to(target)
    with pytest.raises(ValueError):
        collect_python_files(link)
