"""Write the static site into docs/."""
import hashlib
import json
import shutil
from pathlib import Path

STATIC = ["manifest.json", "icon.svg", "robots.txt"]


def _inject(template, marker, content):
    if template.count(marker) != 1:
        raise ValueError(f"marker {marker} must appear exactly once")
    return template.replace(marker, content)


def render_site(data, src_dir, out_dir):
    src, out = Path(src_dir), Path(out_dir)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (src / "index.html").read_text(encoding="utf-8")
    html = _inject(html, "/*__DATA__*/null", payload)
    html = _inject(html, "/*__LOGIC__*/", (src / "logic.js").read_text(encoding="utf-8"))
    html = _inject(html, "/*__APP__*/", (src / "app.js").read_text(encoding="utf-8"))
    version = hashlib.sha256(html.encode("utf-8")).hexdigest()[:10]
    sw = _inject((src / "sw.js").read_text(encoding="utf-8"), "__VERSION__", version)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "index.html").write_text(html, encoding="utf-8", newline="\n")
    (out / "sw.js").write_text(sw, encoding="utf-8", newline="\n")
    for name in STATIC:
        shutil.copyfile(src / name, out / name)
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return version
