"""Safe filesystem traversal and review orchestration."""

from pathlib import Path

from ai_code_reviewer.models import Finding
from ai_code_reviewer.rules import review_source

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
    "build",
    "dist",
}
MAX_FILE_BYTES = 1_000_000


def collect_python_files(target: Path) -> list[Path]:
    if target.is_symlink():
        raise ValueError("Refusing to scan a symlink.")
    if target.is_file():
        if target.suffix != ".py":
            raise ValueError("Target file must have a .py extension.")
        return [target]
    if not target.is_dir():
        raise ValueError(f"Target does not exist or is not a regular file/directory: {target}")
    return sorted(
        path
        for path in target.rglob("*.py")
        if not path.is_symlink() and not any(part in SKIP_DIRS for part in path.parts)
    )


def review_path(target: Path) -> list[Finding]:
    findings: list[Finding] = []
    for file_path in collect_python_files(target):
        try:
            if file_path.stat().st_size > MAX_FILE_BYTES:
                findings.append(
                    Finding(
                        "SCAN001",
                        "medium",
                        "File exceeds the 1 MB scan limit.",
                        str(file_path),
                        1,
                        "Review this file separately or split it into smaller modules.",
                    )
                )
                continue
            source = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            findings.append(
                Finding(
                    "SCAN002",
                    "low",
                    f"Could not read file: {exc}.",
                    str(file_path),
                    1,
                    "Check file permissions and ensure UTF-8 encoding.",
                )
            )
            continue
        findings.extend(review_source(source, str(file_path)))
    return findings
