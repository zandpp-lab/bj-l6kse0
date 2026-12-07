"""Local-only redaction rules for the public site."""
import json
from pathlib import Path

REQUIRED_KEYS = ("replace", "drop_rows_containing", "forbidden")


class RedactError(Exception):
    pass


def load_rules(path):
    p = Path(path)
    if not p.exists():
        raise RedactError(f"{p} not found: redaction rules are required (local-only file)")
    rules = json.loads(p.read_text(encoding="utf-8"))
    for key in REQUIRED_KEYS:
        if key not in rules:
            raise RedactError(f"{p}: missing key '{key}'")
    return rules


def should_drop(text, rules):
    return any(k in text for k in rules["drop_rows_containing"])


def redact(text, rules):
    for old, new in rules["replace"]:
        text = text.replace(old, new)
    return text


def find_forbidden(text, rules):
    terms = [old for old, _ in rules["replace"]] + list(rules["forbidden"])
    return [t for t in terms if t in text]
