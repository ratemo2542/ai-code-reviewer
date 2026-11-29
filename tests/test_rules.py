from ai_code_reviewer.rules import review_source


def test_detects_eval_and_shell_true():
    findings = review_source("eval(user_input)\nsubprocess.run(cmd, shell=True)\n", "sample.py")
    assert {item.rule_id for item in findings} >= {"SEC001", "SEC004"}


def test_detects_mutable_default_and_broad_exception():
    findings = review_source("def f(items=[]):\n    try:\n        pass\n    except Exception:\n        pass\n")
    assert {item.rule_id for item in findings} >= {"BUG001", "QUAL001"}


def test_clean_source_has_no_findings():
    assert review_source("def add(a, b):\n    return a + b\n") == []


def test_syntax_error_is_reported():
    findings = review_source("def broken(:\n")
    assert findings[0].rule_id == "PARSE001"
