"""Regenerate the two public pages: python -m pip install PyYAML Pillow && python _tools/build.py"""
from pathlib import Path
from html import escape
from hashlib import sha256
from io import BytesIO
import yaml
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]


def data(name):
    return yaml.safe_load((ROOT / "_data" / f"{name}.yml").read_text(encoding="utf-8"))


def entries(folder):
    records = []
    for path in (ROOT / folder).rglob("*.md"):
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        records.append(yaml.safe_load("\n".join(lines[1:lines.index("---", 1)])))
    return sorted(records, key=lambda record: str(record["date"]), reverse=True)


def a(label, url):
    return f'<a href="{escape(str(url), quote=True)}">{escape(label)}</a>'


def thumb(path, size, alt, lazy=False):
    with Image.open(ROOT / path.lstrip("/")) as original:
        img = ImageOps.exif_transpose(original)
        img.thumbnail(size, Image.Resampling.LANCZOS)
        buf = BytesIO()
        img.save(buf, "WEBP", quality=81)
    blob = buf.getvalue()
    dest = Path("assets/images/thumbs") / f"{Path(path).stem}-{sha256(blob).hexdigest()[:8]}.webp"
    (ROOT / dest).parent.mkdir(exist_ok=True)
    (ROOT / dest).write_bytes(blob)
    loading = ' loading="lazy"' if lazy else ""
    return f'<img src="{dest.as_posix()}" width="{img.width}" height="{img.height}" alt="{escape(alt)}"{loading}>'


def paper(p, featured=False):
    authors = []
    for author in p["authors"]:
        name = author.rstrip("*#")
        info = author_info.get(name, {})
        label = escape(info.get("name", name))
        if info.get("url"):
            label = a(info.get("name", name), info["url"])
        if name == "Weidong Shao":
            label = f"<u>{label}</u>"
        elif info.get("bold"):
            label = f"<strong>{label}</strong>"
        marks = author[len(name):]
        if marks:
            label += f"<sup>{escape(marks)}</sup>"
        authors.append(label)
    links = " · ".join(a(k, v["url"] if isinstance(v, dict) else v) for k, v in (p.get("links") or {}).items())
    pic = thumb(p["cover"], (340, 220), "", True) if featured and p.get("cover") else ""
    detail = ""
    if not featured and p.get("abstract"):
        detail = f'<details><summary>Abstract</summary><p>{p["abstract"]}</p></details>'
    return f'''<article class="paper">{pic}<div><h3>{escape(p["title"])}</h3>
<div>{", ".join(authors)}</div><div><i>{p.get("pub_pre", "")}{p["pub"]}{p.get("pub_post", "")}</i>, {p["pub_date"]} {p.get("pub_last", "")}</div>
{links}{detail}</div></article>'''


def section(title, body):
    return f"<section><h2>{escape(title)}</h2>{body}</section>"


def page(file, title, body):
    (ROOT / file).write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><link rel="stylesheet" href="assets/css/academic.css"></head>
<body><main>{body}</main></body></html>
''', encoding="utf-8")


profile = data("profile")
display = data("display")["homepage"]
author_info = data("authors")
papers = entries("_publications")
name = profile["primary_name"]
portrait = thumb(profile["portrait_url"], (280, 320), name) if profile.get("portrait_url") else ""
positions = "<br>".join(escape(p["name"]) for p in profile["positions"])
contact = a(profile["email"], "mailto:" + profile["email"])
accounts = [("Google Scholar", "gscholar", "https://scholar.google.com/citations?user="),
            ("GitHub", "github", "https://github.com/"), ("ORCID", "orcid", "https://orcid.org/"),
            ("ResearchGate", "researchgate", "https://www.researchgate.net/profile/"), ("CV", "cv_link", "")]
links = " · ".join(a(label, prefix + profile[key]) for label, key, prefix in accounts if profile.get(key))
home = f'''<header>{portrait}<div><h1>{escape(name)} <small lang="zh">{escape(profile.get("secondary_name", ""))}</small></h1>
<p>{positions}</p><div>{contact}</div><div>{links}</div></div></header>'''
home += section("About Me", profile["short_bio"])
selected = [p for p in papers if p.get("selected")]
legend = '<p class="note"><sup>*</sup> Equal contribution · <sup>#</sup> Corresponding author</p>'
if display.get("show_selected_publications") and selected:
    home += section("Selected Publications", "".join(paper(p, True) for p in selected) + legend)
home += a("All publications →", "publications.html")
if display.get("show_experience"):
    for key in ("experience", "education"):
        rows = "".join(f'<li>{r["position"]}, {r["name"]} <span>({r["date"]})</span></li>' for r in profile.get(key, []))
        if rows:
            home += section(key.title(), "<ul>" + rows + "</ul>")
page("index.html", name, home)
archive = a("← " + name, "index.html") + "<h1>Publications</h1>"
for year in dict.fromkeys(str(p["date"])[:4] for p in papers):
    archive += section(year, "".join(paper(p) for p in papers if str(p["date"]).startswith(year)))
page("publications.html", "Publications · " + name, archive + legend)
