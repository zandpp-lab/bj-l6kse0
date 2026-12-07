import json

import pytest

from bjfood.redact import RedactError, find_forbidden, load_rules, redact, should_drop


def test_load_rules_missing_file_raises(tmp_path):
    with pytest.raises(RedactError):
        load_rules(tmp_path / "nope.json")


def test_load_rules_missing_key_raises(tmp_path):
    p = tmp_path / "r.json"
    p.write_text(json.dumps({"replace": []}), encoding="utf-8")
    with pytest.raises(RedactError):
        load_rules(p)


def test_load_rules_ok(tmp_path, rules):
    p = tmp_path / "r.json"
    p.write_text(json.dumps(rules, ensure_ascii=False), encoding="utf-8")
    assert load_rules(p) == rules


def test_redact_replaces_all_terms(rules):
    assert redact("เช็คอิน Hotel Foo Bar (รถเหมาคุณบี)", rules) == "เช็คอิน โรงแรม (รถเหมา)"


def test_should_drop(rules):
    assert should_drop("จ่ายค่ารถเหมาคุณบี 9,999 หยวน", rules)
    assert not should_drop("ออกจากโรงแรม 06:30", rules)


def test_find_forbidden_includes_replace_sources(rules):
    assert find_forbidden("x Hotel Foo Bar y 9,999", rules) == ["Hotel Foo Bar", "9,999"]
    assert find_forbidden("clean text", rules) == []
