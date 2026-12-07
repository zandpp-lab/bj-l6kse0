from bjfood.zones import AREA_ZONE, ZONES, day_zones


def test_every_catalog_area_is_mapped(restaurants):
    missing = sorted({r["area"] for r in restaurants} - set(AREA_ZONE))
    assert missing == []


def test_zone_ids_valid():
    ids = {z["id"] for z in ZONES}
    assert set(AREA_ZONE.values()) <= ids


def _day(items):
    return {"items": items}


def test_day_zones_from_restaurants_and_activities(restaurants):
    by = {r["id"]: r for r in restaurants}
    day = _day([
        {"rid": 110, "text": "เช้า"},                       # Tuanjiehu -> hotel
        {"rid": None, "text": "~10:00 วัดลามะ Lama Temple"},  # keyword -> dcn
        {"rid": 7, "text": "ข้าวเที่ยง"},                    # Yonghegong -> dcn
    ])
    assert day_zones(day, by) == ["dcn", "hotel"]


def test_far_zone_never_returned(restaurants):
    by = {r["id"]: r for r in restaurants}
    assert day_zones(_day([{"rid": 70, "text": ""}]), by) == ["hotel"]  # Dajiaoting = far


def test_outskirts(restaurants):
    by = {r["id"]: r for r in restaurants}
    day = _day([{"rid": 19, "text": ""}, {"rid": None, "text": "บ่าย: พระราชวังฤดูร้อน Summer Palace (颐和园)"}])
    assert day_zones(day, by) == ["out", "hotel"]
