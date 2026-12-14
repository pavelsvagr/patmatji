#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["yt-dlp", "opencv-python-headless", "numpy"]
# ///
"""Stáhne epizody z YouTube a vytáhne z nich kandidáty na meme šablony.

Použití:
  uv run extract_frames.py VIDEO_ID [VIDEO_ID ...] [--out DIR] [--keep-video]
  uv run extract_frames.py --from-templates

První forma hledá nové kandidáty. Druhá jen stáhne přesně ty snímky, které jsou
zapsané v templates.json (pole `video` a `t`), do ~/.patmatji/templates/.

Z každého videa bere snímek každých STEP sekund, zahodí rozmazané (pohyb)
a skoro stejné jako předchozí ponechaný. Ostrost se měří vůči mediánu videa,
takže i měkké nahrávky v nízkém rozlišení dají kandidáty. Výsledek: OUT/<video_id>/<sekunda>.jpg
Ffmpeg není potřeba: stahuje se jen video stopa v mp4.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

from paths import HOME, TEMPLATES_JSON

STEP = 1.0          # vzorkování v sekundách
MIN_SHARP = 0.5     # podíl mediánu ostrosti videa (rozptyl Laplaciánu); pod tím je snímek rozmazaný
MIN_DIFF = 14.0     # průměrný rozdíl 32x32 náhledu oproti poslednímu ponechanému
SKIP_START = 12     # znělka
SKIP_END = 15       # titulky


def download(video_id, dest):
    out = dest / f"{video_id}.mp4"
    if not out.exists():
        subprocess.run(
            [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings",
             "-f", "bv*[height<=720][ext=mp4]/b[ext=mp4]",
             "-o", str(out), f"https://www.youtube.com/watch?v={video_id}"],
            check=True,
        )
    return out


def read_gray(cap, t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, frame = cap.read()
    return (frame, cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)) if ok else (None, None)


def extract(video, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    total = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps
    # První průchod: ostrost každého vzorku, práh je relativní k videu.
    sharp = {}
    t = SKIP_START
    while t < total - SKIP_END:
        _, gray = read_gray(cap, t)
        if gray is not None:
            sharp[t] = cv2.Laplacian(gray, cv2.CV_64F).var()
        t += STEP
    if not sharp:
        cap.release()
        return 0
    limit = MIN_SHARP * float(np.median(list(sharp.values())))
    last = None
    kept = 0
    for t, value in sharp.items():
        if value < limit:
            continue
        frame, gray = read_gray(cap, t)
        if frame is None:
            continue
        small = cv2.resize(gray, (32, 32)).astype(np.float32)
        if last is not None and np.abs(small - last).mean() < MIN_DIFF:
            continue
        last = small
        cv2.imwrite(str(out_dir / f"{int(t):04d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
        kept += 1
    cap.release()
    return kept


def build_templates(data):
    """Vyrobí ~/.patmatji/templates/*.jpg podle templates.json."""
    import json
    import shutil

    templates = json.loads(TEMPLATES_JSON.read_text())
    todo = [t for t in templates if not (data / t["file"]).exists()]
    (data / "templates").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for vid in sorted({t["video"] for t in todo}):
            mine = [t for t in todo if t["video"] == vid]
            local = [data / "frames" / vid / f"{t['t']:04d}.jpg" for t in mine]
            if all(f.exists() for f in local):
                for t, f in zip(mine, local):
                    shutil.copy(f, data / t["file"])
                continue
            try:
                cap = cv2.VideoCapture(str(download(vid, Path(tmp))))
                for t in mine:
                    cap.set(cv2.CAP_PROP_POS_MSEC, t["t"] * 1000)
                    ok, frame = cap.read()
                    if ok:
                        cv2.imwrite(str(data / t["file"]), frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                cap.release()
            except Exception as e:
                print(f"{vid}: selhalo ({e})", flush=True)
    have = sum((data / t["file"]).exists() for t in templates)
    print(f"šablon připraveno {have} z {len(templates)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--from-templates", action="store_true")
    ap.add_argument("--out", default=str(HOME / "frames"))
    ap.add_argument("--keep-video", action="store_true")
    args = ap.parse_args()
    if args.from_templates:
        return build_templates(HOME)
    if not args.ids:
        ap.error("zadej aspoň jedno VIDEO_ID, nebo --from-templates")
    out = Path(args.out)
    with tempfile.TemporaryDirectory() as tmp:
        vdir = out / "_video" if args.keep_video else Path(tmp)
        vdir.mkdir(parents=True, exist_ok=True)
        for vid in args.ids:
            try:
                video = download(vid, vdir)
                print(f"{vid}: {extract(video, out / vid)} snímků", flush=True)
            except Exception as e:
                print(f"{vid}: selhalo ({e})", flush=True)


if __name__ == "__main__":
    main()
