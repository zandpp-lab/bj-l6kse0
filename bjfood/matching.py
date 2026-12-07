"""Match restaurant names written in the plan to catalog entries."""
import re

TOKEN = re.compile(r"[㐀-鿿0-9·()（）]+")
CJK = re.compile(r"[㐀-鿿]")


def normalize(name):
    name = re.sub(r"[A-Za-z\s&]", "", name)
    return name.replace("（", "(").replace("）", ")")


def split_name(name):
    base = re.split(r"[(·]", name, maxsplit=1)[0]
    m = re.search(r"\(([^)]*)\)", name)
    return base, (m.group(1) if m else "")


def candidate_tokens(text):
    return [t for t in TOKEN.findall(text) if CJK.search(t)]


def match_name(token, restaurants):
    t = normalize(token)
    base, branch = split_name(t)
    if not base:
        return None
    exact = [r for r in restaurants if normalize(r["zh"]) == t]
    if len(exact) == 1:
        return exact[0]["id"]
    parts = [(r, split_name(normalize(r["zh"]))) for r in restaurants]
    if branch:
        both = [r for r, (b, br) in parts if b == base and br == branch]
        if len(both) == 1:
            return both[0]["id"]
    same_base = [r for r, (b, _) in parts if b == base]
    if len(same_base) == 1:
        return same_base[0]["id"]
    return None


def match_text(text, restaurants):
    for token in candidate_tokens(text):
        rid = match_name(token, restaurants)
        if rid is not None:
            return rid
    return None
