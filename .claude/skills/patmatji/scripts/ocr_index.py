#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["ocrmac"]
# ///
"""Doplní do data/reddit/index.json pole `text` (OCR přes macOS Vision, čeština).

Použití: uv run ocr_index.py [--data DIR]
Jen macOS. Záznamy, které už `text` mají, přeskočí.
"""
import argparse
import json
from pathlib import Path

from ocrmac import ocrmac


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(Path(__file__).resolve().parent.parent / "data" / "reddit"))
    data = Path(ap.parse_args().data)
    index_path = data / "index.json"
    index = json.loads(index_path.read_text())
    done = 0
    for e in index:
        if "text" in e:
            continue
        try:
            res = ocrmac.OCR(str(data / e["file"]), language_preference=["cs-CZ", "en-US"]).recognize()
            # res: [(text, confidence, bbox)], řádky seřadíme shora dolů (bbox má počátek vlevo dole)
            lines = sorted(res, key=lambda r: -(r[2][1] + r[2][3]))
            e["text"] = " / ".join(t for t, conf, _ in lines if conf >= 0.3)
        except Exception as ex:  # poškozený obrázek, gif apod.
            e["text"] = ""
            e["ocr_error"] = str(ex)[:100]
        done += 1
        if done % 50 == 0:
            index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1))
            print(done, flush=True)
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1))
    print(f"hotovo, OCR u {done} obrázků")


if __name__ == "__main__":
    main()
