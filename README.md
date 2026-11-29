# AI Code Reviewer

A local-first Python review assistant. It combines deterministic AST and source-pattern checks with an optional provider interface. The scanner works offline and never uploads code.

## Checks
- Dangerous dynamic execution (eval/exec)
- Shell execution with shell=True
- Unsafe pickle deserialization
- Disabled TLS verification
- Risky YAML loading
- Mutable default arguments
- Broad exception handling

Findings include rule ID, severity, path, line, and a remediation hint. This is a starter reviewer, not a replacement for tests, type checking, SAST, or human review.

## Install
Python 3.10+.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    ai-reviewer ./src

Windows PowerShell: .venv\Scripts\Activate.ps1

## Usage
    ai-reviewer ./src
    ai-reviewer ./src --format json --output review.json
    ai-reviewer ./src --fail-on high

Exit codes: 0 no findings at or above threshold; 1 threshold reached; 2 invalid input or execution error.

The scanner handles Python files recursively and skips virtual environments, VCS metadata, caches, and build directories. Symlinks are not followed. Files over 1 MB are skipped with a finding.

## AI provider status
The provider contract is an extension point only. No network provider is enabled in this release, so source code stays local. Any future provider must be opt-in and document data retention and transmission.

## Development
    python -m pip install -e ".[dev]"
    ruff check .
    ruff format --check .
    pytest

Treat findings as review prompts, not proof of exploitability. Never execute untrusted code to review it. MIT licensed.
