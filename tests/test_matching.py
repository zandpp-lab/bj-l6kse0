import pytest

from bjfood.matching import candidate_tokens, match_text, normalize, split_name


def test_normalize_strips_ascii_and_unifies_parens():
    assert normalize("河沿肉饼BeijingPie（前门店）") == "河沿肉饼(前门店)"


def test_split_name():
    assert split_name("馅老满·生春阁(慕田峪店)") == ("馅老满", "慕田峪店")
    assert split_name("羊城美食") == ("羊城美食", "")
    assert split_name("(雍和宫)") == ("", "雍和宫")


def test_candidate_tokens_skips_non_cjk():
    assert candidate_tokens("เช้า:豆汁+焦圈 老磁器口豆汁店(天坛店) — ~¥20") == ["豆汁", "焦圈", "老磁器口豆汁店(天坛店)"]


@pytest.mark.parametrize("text,expected", [
    ("เย็น (~20:00): เครย์ฟิช 胡大饭馆(簋街五店) Huda Restaurant — 东直门内大街5-10号", 48),
    ("เย็น (สำรอง): อาหารหูหนาน 匠熙小馆(三里屯店) — 朝阳区长虹路", 75),
    ("เช้า (~8:00): อาหารเช้า 南城香·现炒社区食堂(春平广场店) ร้านลุงแว่น — 工体东路20号1层", 33),
    ("เย็น (~17:00): ห่านย่าง + นกพิราบ 潭月烧鹅(三里屯太古里店) — 太古里北区 B1", 16),
    ("ข้าวเที่ยง (~11:00): เกี๊ยว 馅老满·生春阁(慕田峪店) — 渤海镇长城景区", 19),
    ("ข้าวเที่ยง: เป็ดย่าง + อาหารปักกิ่ง 紫光园·烤鸭·小馆(雍和宫店) — 雍和宫大街163号", 7),
    ("เช้า: อาหารเช้าจีนแบบโรงอาหารชุมชน 南城香(春秀路店)", 111),
    ("เย็น: อาหารซุนเต๋อ 粤京熹·手工顺德菜(总店) — 广渠东路168号 สั่ง 桑拿鸡", 70),
    ("เช้า (ก่อนเข้า Temple of Heaven):豆汁+焦圈 老磁器口豆汁店(天坛店) — 天坛路", 115),
    ("เย็น (สำรอง): หม้อไก่กวางตุ้ง 桑拿鸡 羊城美食·粤菜鸡煲(工体店) — 北京东城区", 63),
    ("เช้า (~7:30): พายเนื้อ 河沿肉饼(前门店) ก่อนไปเทียนอันเหมิน", 26),
    ("เย็น (~16:30) สำรอง ถ้า 27/12 ไม่ได้กิน: เป็ดปักกิ่ง 四季民福烤鸭店(东四十条店)", 3),
    ("เช้า: Temple of Heaven (天坛) สถานที่หลักเปิด 8:00", None),
    ("เย็น: ร้านลับ 不存在的饭店(某店)", None),
])
def test_match_text_real_plan_lines(restaurants, text, expected):
    assert match_text(text, restaurants) == expected
