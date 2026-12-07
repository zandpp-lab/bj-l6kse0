import json
from pathlib import Path

import pytest

from bjfood.plan import parse_plan

FIXTURE = Path(__file__).parent / "fixtures" / "plan_sample.json"


@pytest.fixture
def parsed(restaurants, rules):
    rows = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return parse_plan(rows, restaurants, rules)


def test_days_and_dates(parsed):
    days, _ = parsed
    assert [(d["n"], d["date"]) for d in days] == [(1, "2026-12-24"), (2, "2026-12-25")]


def test_day1_items(parsed):
    items = parsed[0][0]["items"]
    assert [i["text"] for i in items][0] == "เช็คอิน โรงแรม"
    assert items[0]["kind"] == "activity" and items[0]["slot"] is None
    crayfish = items[1]
    assert (crayfish["kind"], crayfish["rid"], crayfish["slot"], crayfish["time"], crayfish["backup"]) == ("meal", 48, "เย็น", "20:00", False)
    assert crayfish["detail"] == "东直门内大街5-10号"
    assert crayfish["note"].startswith("~¥128/คน")
    assert (items[2]["rid"], items[2]["backup"]) == (75, True)
    assert len(items) == 3


def test_day2_redaction_drop_and_slots(parsed):
    items = parsed[0][1]["items"]
    texts = [i["text"] for i in items]
    assert texts[0] == "ออกจากโรงแรม 06:30 (รถเหมา)"
    assert not any("9,999" in t or "คุณบี" in t for t in texts)
    temple = items[1]
    assert (temple["kind"], temple["slot"], temple["rid"]) == ("activity", "เช้า", None)
    assert (items[2]["kind"], items[2]["rid"], items[2]["slot"]) == ("meal", 7, "เที่ยง")
    assert items[3]["slot"] == "บ่าย"
    assert items[4]["slot"] == "บ่าย"  # inherits previous slot


def test_unmatched_lists_meal_word_lines(parsed):
    assert parsed[1] == ["เช้า: Temple of Heaven (天坛) สถานที่หลักเปิด 8:00"]


def test_bad_header_raises(restaurants, rules):
    with pytest.raises(ValueError):
        parse_plan([["Day", "Date", "Activity"]], restaurants, rules)
