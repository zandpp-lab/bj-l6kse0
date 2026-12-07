"""Usage: git ls-files | python audit.py  — fail if any tracked file contains a forbidden string."""
import sys
from pathlib import Path

from bjfood.redact import find_forbidden, load_rules

ROOT = Path(__file__).resolve().parent


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rules = load_rules(ROOT / "redact.local.json")
    names = [n.strip() for n in sys.stdin if n.strip()]
    hits = []
    for name in names:
        try:
            text = (ROOT / name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        found = find_forbidden(text, rules)
        if found:
            hits.append(f"{name}: {found}")
    print(f"scanned {len(names)} tracked files")
    if hits:
        print("FORBIDDEN:\n  " + "\n  ".join(hits))
        sys.exit(1)
    print("clean")


if __name__ == "__main__":
    main()
