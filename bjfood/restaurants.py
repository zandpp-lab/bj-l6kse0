"""Parse the restaurant summary markdown into restaurant records."""
import re

CATEGORIES = [
    {"id": 1, "short": "เป็ด", "label": "เป็ดปักกิ่ง / ห่านย่าง / เป็ดขิง"},
    {"id": 2, "short": "ปักกิ่ง", "label": "อาหารปักกิ่ง / ซาลาเปา / เกี๊ยว / ของท้องถิ่น"},
    {"id": 3, "short": "สุกี้/ปิ้งย่าง", "label": "สุกี้หม้อทองแดง / หม้อไฟ / ปิ้งย่าง"},
    {"id": 4, "short": "บะหมี่", "label": "บะหมี่ / ก๋วยเตี๋ยว"},
    {"id": 5, "short": "กวางตุ้ง", "label": "กวางตุ้ง / ฮ่องกง / ซุนเต๋อ / แต้จิ๋ว"},
    {"id": 6, "short": "เสฉวน/หูหนาน", "label": "เสฉวน / หูหนาน / เจียงหู / ปลาย่าง"},
    {"id": 7, "short": "อื่น ๆ", "label": "อาหารจีนอื่น ๆ / ซีฟู้ด / ตะวันตก / ยังไม่ทราบประเภท"},
    {"id": 8, "short": "คาเฟ่", "label": "คาเฟ่ / เบเกอรี่ / ชา / ขนม / เบียร์"},
]
NEW_SECTION_PREFIX = "เพิ่มใหม่จากแผน"
NEW_SECTION = 0
CATEGORY_OVERRIDE = {110: 2, 111: 2, 115: 2, 112: 5, 114: 5, 113: 6}

HEADING = re.compile(r"^## (.+?)(?: \(\d+\))?\s*$")
ROW = re.compile(r"^\| (\d+) \|")
AMAP = re.compile(r"\[Amap\]\((\S+?)\)\s*(.*)$")
NOTE = re.compile(r"^- #(\d+) [^:]*:\s*(.+)$")
MARKS = "📅✖️ "


def _category_for(heading):
    for c in CATEGORIES:
        if heading == c["label"]:
            return c["id"]
    if heading.startswith(NEW_SECTION_PREFIX):
        return NEW_SECTION
    return None


def _row(cells, section):
    num, zh_cell, en, typ, area, source, plan, amap_cell = cells
    rid = int(num)
    category = CATEGORY_OVERRIDE.get(rid) if section == NEW_SECTION else section
    if category is None:
        raise ValueError(f"#{rid} is in the new-items section but has no CATEGORY_OVERRIDE")
    am = AMAP.search(amap_cell)
    return {
        "id": rid,
        "zh": re.search(r"`([^`]+)`", zh_cell).group(1),
        "en": en,
        "type": typ.rstrip("*").strip(),
        "type_guessed": typ.endswith("*"),
        "area": area,
        "source": source,
        "category": category,
        "warn": "⚠" in zh_cell,
        "plan_label": plan.lstrip(MARKS) if plan.startswith("📅") else "",
        "excluded": plan.startswith("✖"),
        "excluded_label": plan.lstrip(MARKS) if plan.startswith("✖") else "",
        "amap": am.group(1) if am else "",
        "amap_note": am.group(2).strip() if am else "",
        "app_only": bool(am) and "surl.amap.com" in am.group(1),
        "note": "",
    }


def parse_restaurants(md_text):
    restaurants, notes, section = [], {}, None
    for line in md_text.splitlines():
        m = HEADING.match(line)
        if m:
            section = _category_for(m.group(1).strip())
            continue
        m = NOTE.match(line)
        if m:
            notes[int(m.group(1))] = m.group(2).strip()
            continue
        if section is None or not ROW.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 8:
            raise ValueError(f"expected 8 cells, got {len(cells)}: {line}")
        restaurants.append(_row(cells, section))
    for r in restaurants:
        r["note"] = notes.get(r["id"], "")
    return restaurants
