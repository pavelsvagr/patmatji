#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Vykreslí text do obrázku ve stylu Pat a Mat memes.

Použití:
  uv run render.py --image frame.jpg --caption "b|Drž piču ti říkám" --out meme.jpg
  uv run render.py --image f.jpg --crop 0.2,0,0.9,1 --caption "t|Vidíš to?" --caption "b|I hlavu máš ve tvaru píče"

--caption "POZICE|TEXT", lze opakovat. Pozice je mřížka 3x3:
  tl t tr / l c r / bl b br   (t = nahoře, b = dole, l = vlevo, r = vpravo, c = střed)
--crop x0,y0,x1,y1 v podílech šířky a výšky (výřez před vykreslením textu).
--style plain | impact | bar | random
  plain  = bílý tučný text s tenkým obrysem (nejčastější styl originálů)
  impact = verzálky fontem Impact se silným obrysem
  bar    = černý text na bílém pruhu nad obrázkem (jen první popisek, ostatní jako plain)
--crusty = zhorší kvalitu, aby meme vypadal stokrát přeposlaný.
"""
import argparse
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTS = {
    "plain": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "impact": [
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/Library/Fonts/Impact.ttf",
        "/usr/share/fonts/truetype/msttcorefonts/Impact.ttf",
        "C:/Windows/Fonts/impact.ttf",
    ],
}
WIDTH = 900  # šířka výstupu v px


def load_font(style, size):
    for path in FONTS.get(style, []) + FONTS["plain"]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise SystemExit("Nenašel jsem žádný použitelný font, doplň cestu do FONTS v render.py.")


def wrap(draw, text, font, max_w):
    lines = []
    for para in text.split("\\n"):
        cur = ""
        for word in para.split():
            trial = f"{cur} {word}".strip()
            if cur and draw.textlength(trial, font=font) > max_w:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        lines.append(cur)
    return lines


def fit(draw, text, style, max_w, max_h, start):
    """Zmenšuje písmo, dokud se text nevejde do boxu."""
    size = start
    while True:
        font = load_font(style, size)
        lines = wrap(draw, text, font, max_w)
        line_h = int(size * 1.18)
        widest = max(draw.textlength(l, font=font) for l in lines)
        if (widest <= max_w and line_h * len(lines) <= max_h) or size <= 18:
            return font, lines, line_h
        size -= 2


def draw_caption(img, pos, text, style):
    draw = ImageDraw.Draw(img)
    W, H = img.size
    if style == "impact":
        text = text.upper()
    col = "l" if "l" in pos else "r" if "r" in pos else "c"
    row = "t" if "t" in pos else "b" if "b" in pos else "m"
    margin = int(W * 0.035)
    max_w = int(W * (0.9 if col == "c" else 0.46))
    max_h = int(H * (0.36 if row != "m" else 0.5))
    start = int(W * (0.085 if style == "impact" else 0.07))
    font, lines, line_h = fit(draw, text, style, max_w, max_h, start)
    block_h = line_h * len(lines)
    y = {"t": margin, "b": H - margin - block_h, "m": (H - block_h) // 2}[row]
    cx = {"l": margin + max_w // 2, "c": W // 2, "r": W - margin - max_w // 2}[col]
    stroke = max(2, font.size // (9 if style == "impact" else 14))
    for line in lines:
        w = draw.textlength(line, font=font)
        draw.text((cx - w / 2, y), line, font=font, fill="white", stroke_width=stroke, stroke_fill="black")
        y += line_h


def add_bar(img, text):
    W, H = img.size
    probe = ImageDraw.Draw(img)
    font, lines, line_h = fit(probe, text, "plain", int(W * 0.92), int(H * 0.5), int(W * 0.055))
    pad = int(W * 0.03)
    bar_h = line_h * len(lines) + 2 * pad
    out = Image.new("RGB", (W, H + bar_h), "white")
    out.paste(img, (0, bar_h))
    d = ImageDraw.Draw(out)
    y = pad
    for line in lines:
        d.text((pad, y), line, font=font, fill="black")
        y += line_h
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--caption", action="append", default=[], help='"POZICE|TEXT"')
    ap.add_argument("--crop")
    ap.add_argument("--style", default="random", choices=["plain", "impact", "bar", "random"])
    ap.add_argument("--crusty", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    img = Image.open(args.image).convert("RGB")
    if args.crop:
        x0, y0, x1, y1 = (float(v) for v in args.crop.split(","))
        W, H = img.size
        img = img.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    img = img.resize((WIDTH, round(img.height * WIDTH / img.width)), Image.LANCZOS)

    style = args.style
    if style == "random":
        style = random.choices(["plain", "impact"], weights=[3, 1])[0]
    captions = [c.split("|", 1) for c in args.caption]
    for c in captions:
        if len(c) != 2:
            raise SystemExit('Popisek musí mít tvar "POZICE|TEXT".')
    if style == "bar" and captions:
        bar_text = captions.pop(0)[1]
        for pos, text in captions:
            draw_caption(img, pos, text, "plain")
        img = add_bar(img, bar_text)
    else:
        for pos, text in captions:
            draw_caption(img, pos, text, style)

    if args.crusty:
        small = img.resize((img.width // 2, img.height // 2), Image.BILINEAR)
        img = small.resize(img.size, Image.BILINEAR)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=38 if args.crusty else 90)
    print(out)


if __name__ == "__main__":
    main()
