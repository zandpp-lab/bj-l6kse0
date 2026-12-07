"""Turn the sheet's Plan tab rows into days and timeline items."""
import re
from datetime import date

from .matching import match_text
from .redact import redact, should_drop

HEADER = ["Day", "Date", "City", "Activity", "Note"]
YEAR = 2026
MONTHS = {"Dec": 12}
MEAL_WORDS = (("ข้าวเที่ยง", "เที่ยง"), ("เที่ยง", "เที่ยง"), ("เช้า", "เช้า"), ("เย็น", "เย็น"))
TIME = re.compile(r"~(\d{1,2}:\d{2})")


def _cell(row, i):
    return row[i].strip() if len(row) > i and row[i] else ""


def _leading_slot(text):
    """Return (slot, starts_with_meal_word)."""
    for prefix, slot in MEAL_WORDS:
        if text.startswith(prefix):
            return slot, True
    if text.startswith("บ่าย"):
        return "บ่าย", False
    return None, False


def _iso(day_month):
    d, mon = day_month.split("-")
    return date(YEAR, MONTHS[mon], int(d)).isoformat()


def parse_plan(rows, restaurants, rules):
    if [c.strip() for c in rows[0][:5]] != HEADER:
        raise ValueError(f"unexpected header: {rows[0][:5]}")
    days, unmatched, slot = [], [], None
    for row in rows[1:]:
        if _cell(row, 0):
            days.append({"n": int(_cell(row, 0)), "date": _iso(_cell(row, 1)), "items": []})
            slot = None
        text, note = _cell(row, 3), _cell(row, 4)
        if not text or not days or should_drop(text, rules) or should_drop(note, rules):
            continue
        text, note = redact(text, rules), redact(note, rules)
        lead, meal_word = _leading_slot(text)
        slot = lead or slot
        rid = match_text(text, restaurants) if meal_word else None
        if meal_word and rid is None:
            unmatched.append(text)
        t = TIME.search(text)
        days[-1]["items"].append({
            "kind": "meal" if rid else "activity",
            "backup": rid is not None and "สำรอง" in text,
            "slot": slot,
            "time": t.group(1) if t else "",
            "text": text,
            "detail": text.split(" — ", 1)[1] if " — " in text else "",
            "note": note,
            "rid": rid,
        })
    return days, unmatched
