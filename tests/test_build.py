import json

import pytest

import build
from bjfood.render import render_site
from conftest import ROOT

MINI = {
    "built": "2026-12-07 00:00", "categories": [], "zones": [], "restaurants": [],
    "days": [{"n": 1, "date": "2026-12-24", "title": "t", "zones": [], "items": []}],
}


def test_render_injects_everything(tmp_path):
    version = render_site(MINI, ROOT / "site_src", tmp_path)
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    for marker in ("/*__DATA__*/", "/*__LOGIC__*/", "/*__APP__*/"):
        assert marker not in html
    assert '"date":"2026-12-24"' in html
    assert "function beijingNow" in html and "renderPlan" in html
    assert f"bj-{version}" in (tmp_path / "sw.js").read_text(encoding="utf-8")
    for name in ("manifest.json", "icon.svg", "robots.txt", ".nojekyll"):
        assert (tmp_path / name).exists()
    assert 'name="robots" content="noindex' in html


def test_render_escapes_closing_script(tmp_path):
    data = dict(MINI, built="</script><b>")
    render_site(data, ROOT / "site_src", tmp_path)
    assert "</script><b>" not in (tmp_path / "index.html").read_text(encoding="utf-8")


def test_check_output_flags_forbidden(tmp_path, rules):
    (tmp_path / "index.html").write_text("ok Hotel Foo Bar", encoding="utf-8")
    with pytest.raises(build.BuildError):
        build.check_output(tmp_path, rules)
    (tmp_path / "index.html").write_text("ok", encoding="utf-8")
    build.check_output(tmp_path, rules)


REAL_PLAN = ROOT / "data" / "plan.json"
REAL_RULES = ROOT / "redact.local.json"
needs_real = pytest.mark.skipif(not (REAL_PLAN.exists() and REAL_RULES.exists()), reason="local-only data missing")


@needs_real
def test_build_data_real():
    from bjfood.redact import load_rules, find_forbidden
    rules = load_rules(REAL_RULES)
    data, unmatched = build.build_data(
        (ROOT / "data" / "restaurants.md").read_text(encoding="utf-8"),
        json.loads(REAL_PLAN.read_text(encoding="utf-8")),
        json.loads((ROOT / "data" / "day_titles.json").read_text(encoding="utf-8")),
        rules,
    )
    assert len(data["days"]) == 8 and len(data["restaurants"]) == 115
    assert all(r["zone"] for r in data["restaurants"])
    meals = [i for d in data["days"] for i in d["items"] if i["kind"] == "meal"]
    assert len(meals) == 23
    by_date = {d["date"]: d for d in data["days"]}
    assert by_date["2026-12-27"]["zones"] == ["dcn", "hotel"]
    assert by_date["2026-12-26"]["zones"] == ["out", "hotel"]
    assert len(unmatched) == 3
    assert find_forbidden(json.dumps(data, ensure_ascii=False), rules) == []


@needs_real
def test_build_data_missing_title_raises():
    from bjfood.redact import load_rules
    with pytest.raises(build.BuildError):
        build.build_data(
            (ROOT / "data" / "restaurants.md").read_text(encoding="utf-8"),
            json.loads(REAL_PLAN.read_text(encoding="utf-8")),
            {},
            load_rules(REAL_RULES),
        )
