"""Build docs/ from data/restaurants.md + data/plan.json (local) + redact.local.json (local)."""
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

from bjfood.plan import parse_plan
from bjfood.redact import RedactError, find_forbidden, load_rules
from bjfood.render import render_site
from bjfood.restaurants import CATEGORIES, parse_restaurants
from bjfood.zones import AREA_ZONE, ZONES, day_zones

ROOT = Path(__file__).resolve().parent
EXPECTED_RESTAURANTS = 115
EXPECTED_DAYS = 8


class BuildError(Exception):
    pass


def build_data(md_text, plan_rows, titles, rules):
    restaurants = parse_restaurants(md_text)
    if len(restaurants) != EXPECTED_RESTAURANTS:
        raise BuildError(f"expected {EXPECTED_RESTAURANTS} restaurants, got {len(restaurants)}")
    missing = sorted({r["area"] for r in restaurants} - set(AREA_ZONE))
    if missing:
        raise BuildError("areas missing from AREA_ZONE: " + ", ".join(missing))
    for r in restaurants:
        r["zone"] = AREA_ZONE[r["area"]]

    days, unmatched = parse_plan(plan_rows, restaurants, rules)
    if len(days) != EXPECTED_DAYS:
        raise BuildError(f"expected {EXPECTED_DAYS} days, got {len(days)}")
    planned = {i["rid"] for d in days for i in d["items"] if i["rid"]}
    lost = [f"#{r['id']} {r['zh']}" for r in restaurants if r["plan_label"] and r["id"] not in planned]
    if lost:
        raise BuildError("📅 restaurants not found in plan: " + "; ".join(lost))

    by_id = {r["id"]: r for r in restaurants}
    for d in days:
        if d["date"] not in titles:
            raise BuildError(f"no title for {d['date']} in data/day_titles.json")
        d["title"] = titles[d["date"]]
        d["zones"] = day_zones(d, by_id)

    data = {
        "built": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "categories": CATEGORIES,
        "zones": ZONES,
        "restaurants": restaurants,
        "days": days,
    }
    return data, unmatched


def check_output(out_dir, rules):
    hits = []
    for p in sorted(Path(out_dir).rglob("*")):
        if p.is_file():
            found = find_forbidden(p.read_text(encoding="utf-8"), rules)
            if found:
                hits.append(f"{p.name}: {found}")
    if hits:
        raise BuildError("forbidden strings in output: " + "; ".join(hits))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rules = load_rules(ROOT / "redact.local.json")
    plan_path = ROOT / "data" / "plan.json"
    if not plan_path.exists():
        raise BuildError("data/plan.json not found: export Plan!A3:E200 from the sheet first")
    data, unmatched = build_data(
        (ROOT / "data" / "restaurants.md").read_text(encoding="utf-8"),
        json.loads(plan_path.read_text(encoding="utf-8")),
        json.loads((ROOT / "data" / "day_titles.json").read_text(encoding="utf-8")),
        rules,
    )
    out = ROOT / "docs"
    version = render_site(data, ROOT / "site_src", out)
    try:
        check_output(out, rules)
    except BuildError:
        shutil.rmtree(out)
        raise
    meals = sum(1 for d in data["days"] for i in d["items"] if i["kind"] == "meal")
    print(f"OK version={version} restaurants={len(data['restaurants'])} days={len(data['days'])} meals={meals}")
    for t in unmatched:
        print(f"  info: meal-word line without a restaurant (shown as activity): {t[:70]}")


if __name__ == "__main__":
    try:
        main()
    except (BuildError, RedactError, ValueError) as e:
        print(f"BUILD FAILED: {e}")
        sys.exit(1)
