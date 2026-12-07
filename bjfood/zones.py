"""Group areas into zones for 'other restaurants near today's plan'."""

ZONES = [
    {"id": "dcn", "label": "ตงเฉิงเหนือ (วัดลามะ · Guijie · Dongsi)"},
    {"id": "wfj", "label": "Wangfujing / พระราชวังต้องห้าม"},
    {"id": "qm", "label": "Qianmen / เทียนถาน"},
    {"id": "out", "label": "นอกเมือง (Mutianyu · Summer Palace)"},
    {"id": "hotel", "label": "Sanlitun / Gongti (รอบโรงแรม)"},
    {"id": "far", "label": "อื่น ๆ (ไกล)"},
]
HOTEL = "hotel"
NOT_NEARBY = {"far"}

_GROUPS = {
    "hotel": ["Sanlitun", "Gongti", "Tuanjiehu", "Dongdaqiao", "Liangmaqiao", "Chaowai", "Chaoyangmen",
              "Hujialou", "Hongmiao", "Jianwai", "Jianguomen", "Dawanglu", "Dongsanhuan N", "Chunxiu Rd",
              "工体东路20号", "Ritan Park"],
    "dcn": ["Yonghegong", "Lama Temple", "Ditan Park", "Dongzhimen", "东直门内大街5-10号", "Guijie", "Dongsi",
            "Dongsi Shitiao", "Jiaodaokou", "Xinzhong St (Dongcheng)", "Andelu"],
    "wfj": ["Wangfujing", "Forbidden City", "Donghuamen", "Dengshikou", "Xizongbu", "Beizongbu", "Chongwenmen",
            "Jinyu Hutong"],
    "qm": ["Qianmen", "Qianmen / Dashilar (ตามชีท)", "Hepingmen", "Temple of Heaven N Gate"],
    "out": ["Mutianyu", "Summer Palace"],
    "far": ["Xinjiekou", "Xizhimen", "Ping'anli", "Xidan", "Mudanyuan", "Bird's Nest", "Yayuncun", "Ciyunsi",
            "Panjiayuan", "Dajiaoting"],
}
AREA_ZONE = {area: zone for zone, areas in _GROUPS.items() for area in areas}

ACTIVITY_KEYWORDS = [
    ("Mutianyu", "out"), ("Summer Palace", "out"),
    ("Lama Temple", "dcn"), ("Yonghegong", "dcn"),
    ("Temple of Heaven", "qm"), ("Qianmen", "qm"), ("Xi Xing Long Jie", "qm"), ("Yangmeizhu", "qm"),
    ("Tiananmen", "wfj"), ("Forbidden City", "wfj"), ("Wangfujing", "wfj"),
]


def day_zones(day, restaurants_by_id):
    found = {HOTEL}
    for item in day["items"]:
        if item["rid"]:
            found.add(AREA_ZONE[restaurants_by_id[item["rid"]]["area"]])
        else:
            found.update(z for kw, z in ACTIVITY_KEYWORDS if kw in item["text"])
    found -= NOT_NEARBY
    return [z["id"] for z in ZONES if z["id"] in found]
