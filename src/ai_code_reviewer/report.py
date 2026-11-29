"""Text and JSON report formatting."""

import json

from ai_code_reviewer.models import Finding, Severity
from ai_code_reviewer.rules import SEVERITY_ORDER


def render_text(findings: list[Finding]) -> str:
    if not findings:
        return "No findings. This does not guarantee the code is secure or bug-free."
    rows = [
        f"{item.path}:{item.line}: {item.severity.upper()} {item.rule_id} — {item.message}\n"
        f"  Suggestion: {item.suggestion}"
        for item in findings
    ]
    counts = {
        level: sum(item.severity == level for item in findings)
        for level in ("critical", "high", "medium", "low")
    }
    summary = ", ".join(f"{key}={value}" for key, value in counts.items() if value)
    return "\n".join(rows) + f"\n\n{len(findings)} finding(s): {summary}"


def render_json(findings: list[Finding]) -> str:
    return json.dumps(
        {"finding_count": len(findings), "findings": [item.to_dict() for item in findings]},
        indent=2,
    )


def meets_threshold(findings: list[Finding], threshold: Severity) -> bool:
    return any(SEVERITY_ORDER[item.severity] >= SEVERITY_ORDER[threshold] for item in findings)
