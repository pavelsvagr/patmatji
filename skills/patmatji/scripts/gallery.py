#!/usr/bin/env python3
"""Vyrobí přehled všech šablon jako jednu HTML stránku a otevře ji v prohlížeči.

Použití:
  python3 gallery.py [--no-open] [EPIZODA ...]

Bez argumentů ukáže všechny šablony. S názvy epizod (první část id, třeba
`gallery.py dilna gril`) jen šablony z nich.

Stránka se uloží do ~/.patmatji/templates.html vedle stažených snímků, takže
obrázky zůstávají mimo repozitář. U každé šablony je vidět výřez (ztmavené
okraje se při renderu oříznou), id, pozice textu a popis.
"""
import html
import json
import subprocess
import sys

from paths import HOME, TEMPLATES_JSON

CSS = """
body{margin:0;padding:16px;background:#16161a;color:#e8e8ea;font:14px/1.4 system-ui,sans-serif}
h1{font-size:18px;margin:0 0 4px}
p.sum{margin:0 0 16px;color:#a0a0a8}
h2{font-size:15px;margin:24px 0 8px;color:#f2c94c}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.card{background:#22222a;border-radius:8px;overflow:hidden}
.card.missing .img{aspect-ratio:16/9;display:grid;place-items:center;color:#f66}
.img{position:relative;overflow:hidden;line-height:0}
.img img{width:100%;height:auto}
.crop{position:absolute;box-shadow:0 0 0 2000px rgba(0,0,0,.6);outline:1px solid #f2c94c}
.meta{padding:8px 10px}
.id{font:12px ui-monospace,monospace;color:#f2c94c;user-select:all}
.pos{float:right;font:12px ui-monospace,monospace;color:#a0a0a8}
.desc{margin-top:4px}
"""


def card(t):
    x0, y0, x1, y1 = (float(v) for v in t["crop"].split(","))
    exists = (HOME / t["file"]).exists()
    if exists:
        img = (
            f'<img loading="lazy" src="{html.escape(t["file"])}" alt="">'
            f'<div class="crop" style="left:{x0:.1%};top:{y0:.1%};'
            f'width:{x1 - x0:.1%};height:{y1 - y0:.1%}"></div>'
        )
    else:
        img = "snímek není stažený"
    return (
        f'<div class="card{"" if exists else " missing"}"><div class="img">{img}</div>'
        f'<div class="meta"><span class="pos">text: {html.escape(" ".join(t["pos"]))}</span>'
        f'<span class="id">{html.escape(t["id"])}</span>'
        f'<div class="desc">{html.escape(t["desc"])}</div></div></div>'
    )


def main():
    only = {a for a in sys.argv[1:] if not a.startswith("--")}
    templates = json.loads(TEMPLATES_JSON.read_text())
    groups = {}
    for t in templates:
        groups.setdefault(t["id"].rsplit("-", 1)[0], []).append(t)
    unknown = only - set(groups)
    if unknown:
        sys.exit(f"Neznámá epizoda: {', '.join(sorted(unknown))}. Známé: {', '.join(groups)}")
    if only:
        groups = {k: v for k, v in groups.items() if k in only}
        templates = [t for v in groups.values() for t in v]
    parts = [
        '<!doctype html><html lang="cs"><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>patmatji šablony</title><style>{CSS}</style>",
        f'<h1>patmatji šablony</h1><p class="sum">{len(templates)} šablon, {len(groups)} epizod</p>',
    ]
    for name, items in groups.items():
        items.sort(key=lambda t: t["t"])
        parts.append(f'<h2>{html.escape(name)} ({len(items)})</h2><div class="grid">')
        parts.extend(card(t) for t in items)
        parts.append("</div>")
    out = HOME / "templates.html"
    out.write_text("\n".join(parts))
    print(out)
    if "--no-open" not in sys.argv:
        show(out)


def show(path):
    opener = "open" if sys.platform == "darwin" else "xdg-open"
    try:
        subprocess.run([opener, str(path)], check=True)
    except (OSError, subprocess.CalledProcessError):
        try:
            import webbrowser

            webbrowser.open(path.as_uri())
        except Exception:
            print("Stránku se nepodařilo otevřít, otevři ji ručně.", file=sys.stderr)


if __name__ == "__main__":
    main()
