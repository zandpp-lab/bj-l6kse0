from bjfood.restaurants import CATEGORIES


def test_count_and_unique_ids(restaurants):
    assert len(restaurants) == 115
    assert sorted(r["id"] for r in restaurants) == list(range(1, 116))


def test_every_restaurant_has_a_real_category(restaurants):
    ids = {c["id"] for c in CATEGORIES}
    assert len(ids) == 8
    assert all(r["category"] in ids for r in restaurants)


def test_new_section_overrides(restaurants):
    by = {r["id"]: r for r in restaurants}
    assert [by[i]["category"] for i in (110, 111, 112, 113, 114, 115)] == [2, 2, 5, 6, 5, 2]


def test_fields_of_row_3(restaurants):
    r = {r["id"]: r for r in restaurants}[3]
    assert r["zh"] == "四季民福烤鸭店(东四十条店)"
    assert r["en"] == "Siji Minfu (Dongsi Shitiao)"
    assert r["area"] == "Dongsi Shitiao"
    assert r["category"] == 1
    assert r["plan_label"] == "27/12 เย็น ~16:30 (แผน A) หรือ 10:30 (แผน B), 29/12 เย็นสำรอง"
    assert r["amap"] == "https://www.amap.com/place/B000A8WB65"
    assert not r["excluded"] and not r["warn"] and not r["app_only"]


def test_flags(restaurants):
    by = {r["id"]: r for r in restaurants}
    assert by[19]["warn"] is True
    assert by[6]["type_guessed"] is True and by[6]["type"] == "เป็ดปักกิ่ง"
    assert [i for i in sorted(by) if by[i]["excluded"]] == [47, 60, 83]
    assert by[47]["excluded_label"] == "ถูกตัดจากแผน (6/12)"
    assert by[48]["app_only"] is True
    assert by[33]["amap_note"] == "(ใน Amap ชื่อ Dongdaqiao Branch)"
    assert by[93]["zh"] == "Darling U·BAKERY  CAKE COFFEE"


def test_branch_notes_attached(restaurants):
    by = {r["id"]: r for r in restaurants}
    assert by[19]["note"].startswith("ที่อยู่ Dianping")
    assert by[115]["note"].startswith("Dianping ¥20/คน")
    assert by[1]["note"] == ""
