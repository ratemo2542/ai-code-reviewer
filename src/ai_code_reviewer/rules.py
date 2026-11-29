"""Deterministic Python source checks."""

import ast
import re

from ai_code_reviewer.models import Finding

PATTERNS = (
    (
        "SEC001",
        "high",
        r"\beval\s*\(",
        "Avoid eval(); validate input and use explicit operations.",
    ),
    (
        "SEC002",
        "high",
        r"\bexec\s*\(",
        "Avoid exec(); use explicit, constrained operations.",
    ),
    (
        "SEC003",
        "high",
        r"pickle\.loads?\s*\(",
        "Never unpickle data from untrusted sources.",
    ),
    (
        "SEC004",
        "high",
        r"shell\s*=\s*True",
        "Pass an argument list to subprocess instead of shell=True.",
    ),
    (
        "SEC005",
        "medium",
        r"verify\s*=\s*False",
        "Keep TLS certificate verification enabled.",
    ),
    (
        "SEC006",
        "high",
        r"yaml\.load\s*\(",
        "Use yaml.safe_load for untrusted YAML.",
    ),
)
SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


class _AstChecks(ast.NodeVisitor):
    def __init__(self, path: str) -> None:
        self.path = path
        self.findings: list[Finding] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        defaults = node.args.defaults + [item for item in node.args.kw_defaults if item is not None]
        for default in defaults:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.findings.append(
                    Finding(
                        "BUG001",
                        "medium",
                        "Mutable default argument.",
                        self.path,
                        default.lineno,
                        "Use None as the default and create the mutable value inside the function.",
                    )
                )
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None or (isinstance(node.type, ast.Name) and node.type.id == "Exception"):
            self.findings.append(
                Finding(
                    "QUAL001",
                    "low",
                    "Broad exception handler.",
                    self.path,
                    node.lineno,
                    "Catch the specific exception types you can handle.",
                )
            )
        self.generic_visit(node)


def review_source(source: str, path: str = "<string>") -> list[Finding]:
    """Review Python source without executing it."""
    findings: list[Finding] = []
    for rule_id, severity, pattern, suggestion in PATTERNS:
        for number, line in enumerate(source.splitlines(), start=1):
            if re.search(pattern, line):
                findings.append(
                    Finding(
                        rule_id,
                        severity,
                        f"Potential risk: {rule_id}.",
                        path,
                        number,
                        suggestion,
                    )
                )
    try:
        tree = ast.parse(source, filename=path)
    except SyntaxError as exc:
        findings.append(
            Finding(
                "PARSE001",
                "medium",
                f"Could not parse Python source: {exc.msg}.",
                path,
                exc.lineno or 1,
                "Fix syntax errors before relying on automated review.",
            )
        )
    else:
        visitor = _AstChecks(path)
        visitor.visit(tree)
        findings.extend(visitor.findings)
    return sorted(
        findings,
        key=lambda item: (item.line, -SEVERITY_ORDER[item.severity], item.rule_id),
    )
