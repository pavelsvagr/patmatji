#!/usr/bin/env python3
"""Stáhne Pat a Mat memes z Redditu (přes archiv Pullpush) do data/reddit/.

Reddit anonymní .json endpointy blokuje, proto se metadata berou z api.pullpush.io
a obrázky přímo z i.redd.it. Skript je idempotentní: co už je v indexu, přeskočí.

Použití: python3 scrape_reddit.py [--data DIR]
"""
import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.pullpush.io/reddit/search"
UA = "meme-collector/0.1"

# Subreddity, které se berou celé.
FULL_SUBS = ["Patamatmemes"]
# Subreddity prohledávané dotazem.
SEARCH_SUBS = ["czech", "Slovakia", "czechmemes", "Cesko", "okkamaradeczsk", "Duklock"]
QUERIES = ['"pat a mat"', '"pat & mat"', "patamat"]
# Příspěvek z vyhledávání se bere, jen když tohle sedí na titulek.
TITLE_RE = re.compile(r"pat\s*(a|&|&amp;|and|i)?\s*mat", re.I)
# U těchto příspěvků se stahují i obrázky z komentářů (sbírková vlákna).
MIN_COMMENTS_FOR_THREAD = 20

IMG_EXT = {"image/jpg": "jpg", "image/jpeg": "jpeg", "image/png": "png", "image/gif": "gif", "image/webp": "webp"}
IMG_URL_RE = re.compile(r"https?://(?:i|preview)\.redd\.it/([A-Za-z0-9]+\.(?:jpe?g|png|gif|webp))[^\s)\]]*", re.I)


def get(url, binary=False, tries=4):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            wait = 5 * (attempt + 1)
        except Exception:
            wait = 5 * (attempt + 1)
        time.sleep(wait)
    return None


def paginate(kind, **params):
    """Projde všechny výsledky od nejnovějších, stránkuje přes `before`."""
    before = None
    while True:
        q = dict(params, size=100, sort="desc", sort_type="created_utc")
        if before:
            q["before"] = before
        res = get(f"{API}/{kind}/?{urllib.parse.urlencode(q)}")
        rows = (res or {}).get("data") or []
        if not rows:
            return
        yield from rows
        new_before = min(int(r["created_utc"]) for r in rows)
        if new_before == before or len(rows) < 100:
            return
        before = new_before
        time.sleep(1)


def images_of_submission(p):
    """Vrátí seznam (media_id, url) obrázků v příspěvku."""
    out = []
    meta = p.get("media_metadata") or {}
    if p.get("is_gallery") or meta:
        order = [i["media_id"] for i in (p.get("gallery_data") or {}).get("items", [])] or list(meta)
        for mid in order:
            m = meta.get(mid) or {}
            ext = IMG_EXT.get(m.get("m"))
            if m.get("e") in ("Image", "AnimatedImage") and ext:
                out.append((mid, f"https://i.redd.it/{mid}.{ext}"))
    url = html.unescape(p.get("url") or "")
    m = IMG_URL_RE.match(url)
    if m:
        out.append((m.group(1).split(".")[0], f"https://i.redd.it/{m.group(1)}"))
    return out


def images_of_comment(c):
    out = []
    for m in IMG_URL_RE.finditer(html.unescape(c.get("body") or "")):
        out.append((m.group(1).split(".")[0], f"https://i.redd.it/{m.group(1)}"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(Path(__file__).resolve().parent.parent / "data" / "reddit"))
    args = ap.parse_args()
    data = Path(args.data)
    img_dir = data / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    index_path = data / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else []
    seen_media = {e["media_id"] for e in index}
    seen_hash = {e["sha256"] for e in index}

    posts = {}
    for sub in FULL_SUBS:
        for p in paginate("submission", subreddit=sub):
            posts[p["id"]] = p
        print(f"r/{sub}: celkem {len(posts)} příspěvků", file=sys.stderr)
    for sub in SEARCH_SUBS:
        n = 0
        for q in QUERIES:
            for p in paginate("submission", subreddit=sub, q=q):
                if TITLE_RE.search(p.get("title") or "") and p["id"] not in posts:
                    posts[p["id"]] = p
                    n += 1
        print(f"r/{sub}: {n} příspěvků", file=sys.stderr)

    candidates = []  # (media_id, url, meta)
    for p in posts.values():
        base = {
            "subreddit": p.get("subreddit"),
            "post_id": p["id"],
            "post_title": html.unescape(p.get("title") or ""),
            "permalink": "https://www.reddit.com" + (p.get("permalink") or ""),
            "created_utc": int(p["created_utc"]),
        }
        for mid, url in images_of_submission(p):
            candidates.append((mid, url, dict(base, kind="post", score=p.get("score") or 0)))
        if (p.get("num_comments") or 0) >= MIN_COMMENTS_FOR_THREAD:
            n = 0
            for c in paginate("comment", link_id=p["id"]):
                for mid, url in images_of_comment(c):
                    n += 1
                    candidates.append((mid, url, dict(
                        base, kind="comment", score=c.get("score") or 0,
                        permalink="https://www.reddit.com" + (c.get("permalink") or ""),
                    )))
            if n:
                print(f"  vlákno {p['id']} ({base['post_title'][:40]}): {n} obrázků v komentářích", file=sys.stderr)

    added = failed = dup = 0
    for mid, url, meta in candidates:
        if mid in seen_media:
            continue
        seen_media.add(mid)
        blob = get(url, binary=True)
        if not blob or len(blob) < 2000:
            failed += 1
            continue
        sha = hashlib.sha256(blob).hexdigest()
        if sha in seen_hash:
            dup += 1
            continue
        seen_hash.add(sha)
        name = url.rsplit("/", 1)[1]
        (img_dir / name).write_bytes(blob)
        index.append(dict(meta, media_id=mid, file=f"images/{name}", source_url=url, sha256=sha))
        added += 1
        if added % 25 == 0:
            index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1))
        time.sleep(0.2)

    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1))
    print(f"přidáno {added}, duplicit {dup}, nedostupných {failed}, v indexu celkem {len(index)}")


if __name__ == "__main__":
    main()
