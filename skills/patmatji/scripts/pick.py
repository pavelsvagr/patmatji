#!/usr/bin/env python3
"""Náhodný výběr pro /patmatji. Vypisuje JSON, cesty jsou absolutní.

  pick.py auto            30 % náhodný meme z Redditu, jinak šablony na nový meme
  pick.py reddit          jeden náhodný hotový meme z databáze
  pick.py templates [-n]  n náhodných šablon (výchozí 4) + ukázky hlášek z databáze
  pick.py examples [-n]   jen n náhodných hlášek z databáze (výchozí 15)
"""
import argparse
import json
import random
import re
from paths import HOME, TEMPLATES_JSON

REDDIT_SHARE = 0.3
# Memes mířící na etnikum, orientaci apod. se z náhodného výběru vynechávají.
BLOCK_RE = re.compile(
    r"cik[aá]n|cig[aá]n|vietnam|rákosn|\bnegr\w{0,2}\b|nigg|\bžid|buzn|buzer|osv[ěe]tim",
    re.I,
)


def load(path):
    return json.loads(path.read_text()) if path.exists() else []


def reddit_pool():
    seen = set()
    pool = []
    for e in load(HOME / "reddit" / "index.json"):
        text = (e.get("text") or "").strip()
        key = re.sub(r"\W+", "", text.lower())[:40]
        if len(text) < 4 or key in seen or BLOCK_RE.search(text) or e.get("exclude"):
            continue
        seen.add(key)
        pool.append(e)
    return pool


def examples(n):
    texts = [e["text"] for e in reddit_pool() if len(e["text"]) <= 70]
    return random.sample(texts, min(n, len(texts)))


def pick_reddit():
    e = random.choice(reddit_pool())
    return {
        "mode": "reddit",
        "image": str(HOME / "reddit" / e["file"]),
        "text": e["text"],
        "source": e["permalink"],
    }


def pick_templates(n):
    templates = [t for t in load(TEMPLATES_JSON) if (HOME / t["file"]).exists()]
    chosen = random.sample(templates, min(n, len(templates)))
    for t in chosen:
        t["image"] = str(HOME / t.pop("file"))
        t.pop("video", None)
        t.pop("t", None)
    return {"mode": "new", "templates": chosen, "examples": examples(15)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["auto", "reddit", "templates", "examples"])
    ap.add_argument("-n", type=int)
    args = ap.parse_args()
    if not reddit_pool() and not pick_templates(1)["templates"]:
        print(json.dumps({"mode": "setup", "home": str(HOME)}))
        return
    if args.what == "auto":
        args.what = "reddit" if random.random() < REDDIT_SHARE and reddit_pool() else "templates"
    if args.what == "reddit":
        out = pick_reddit()
    elif args.what == "templates":
        out = pick_templates(args.n or 4)
    else:
        out = examples(args.n or 15)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
