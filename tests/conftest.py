from pathlib import Path

import pytest

from bjfood.restaurants import parse_restaurants

ROOT = Path(__file__).resolve().parents[1]

# FAKE terms only: this file is public.
FAKE_RULES = {
    "replace": [["Hotel Foo Bar", "โรงแรม"], ["รถเหมาคุณบี", "รถเหมา"]],
    "drop_rows_containing": ["จ่ายค่ารถ"],
    "forbidden": ["คุณบี", "9,999"],
}


@pytest.fixture
def rules():
    return {k: [list(x) if isinstance(x, list) else x for x in v] for k, v in FAKE_RULES.items()}


@pytest.fixture(scope="session")
def restaurants():
    return parse_restaurants((ROOT / "data" / "restaurants.md").read_text(encoding="utf-8"))
