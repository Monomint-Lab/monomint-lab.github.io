#!/usr/bin/env python3
"""Generates /llms.txt — a plain markdown map of the hub for AI crawlers.

    python3 tools/build_llms.py            # rewrite llms.txt
    python3 tools/build_llms.py --check     # exit 1 if llms.txt is stale, missing or inconsistent

Nothing here is written by hand. The sources are the same ones the hub and the
sitemap already use:

  - apps.json          card order, slug, kind (game/tool) and name
  - index.html         each card's open link and its Korean description
                       (only the first sentence goes in), and the page summary
                       from <meta name="description">
  - blog/posts.json    blog post titles, descriptions and slugs

--check also verifies that llms.txt is valid UTF-8, that every app in apps.json
and every post in posts.json has exactly one line, that each app line links the
same address as its hub card (apps.json legacyUrl and the card's Play chip must
agree), and that every link is an absolute https://monomint-lab.github.io URL.
Standard library only.
"""

import argparse
import html as htmllib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://monomint-lab.github.io"
OUT = os.path.join(ROOT, "llms.txt")
APPS_JSON = os.path.join(ROOT, "apps.json")
INDEX_HTML = os.path.join(ROOT, "index.html")
POSTS_JSON = os.path.join(ROOT, "blog", "posts.json")

SECTIONS = (("game", "게임"), ("tool", "도구"))
HUB_PAGES = (("소개", "/about.html"), ("문의", "/contact.html"),
             ("개인정보처리방침", "/privacy.html"), ("이용약관", "/terms.html"))

CARD_RE = re.compile(r'<article class="card" data-slug="([^"]+)"[^>]*>(.*?)</article>', re.S)
DESC_RE = re.compile(r'<p class="desc"[^>]*>(.*?)</p>', re.S)
OPEN_RE = re.compile(r'<a class="chip chip--open" href="([^"]+)"')
META_RE = re.compile(r'<meta name="description" content="([^"]+)"')
LINK_RE = re.compile(r'\]\(([^)]+)\)')


def plain(fragment):
    text = re.sub(r"<[^>]+>", "", fragment)
    return re.sub(r"\s+", " ", htmllib.unescape(text)).strip()


def first_sentence(text):
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    return (m.group(1) if m else text).strip()


def load_cards(index):
    cards = {}
    for slug, body in CARD_RE.findall(index):
        d, o = DESC_RE.search(body), OPEN_RE.search(body)
        cards[slug] = {"desc": plain(d.group(1)) if d else "", "href": o.group(1) if o else ""}
    return cards


def build():
    """Returns (text, problems). problems lists source inconsistencies."""
    problems = []
    index = open(INDEX_HTML, encoding="utf-8").read()
    apps = json.load(open(APPS_JSON, encoding="utf-8"))["apps"]
    posts = [p for p in json.load(open(POSTS_JSON, encoding="utf-8"))["posts"] if not p.get("noindex")]
    cards = load_cards(index)

    meta = META_RE.search(index)
    summary = htmllib.unescape(meta.group(1)).strip() if meta else ""
    if not summary:
        problems.append("index.html has no <meta name=\"description\"> for the summary")

    lines = ["# MonoMint", "", "> " + summary, "",
             "설치·회원가입 없이 브라우저에서 바로 쓰는 무료 게임과 도구를 모은 허브입니다.",
             ""]

    for kind, title in SECTIONS:
        lines += ["## " + title, ""]
        for a in sorted((a for a in apps if a.get("kind") == kind), key=lambda a: a.get("order", 0)):
            card = cards.get(a["slug"])
            if not card:
                problems.append("apps.json %s has no card in index.html" % a["slug"])
                continue
            if card["href"] != a.get("legacyUrl"):
                problems.append("%s: apps.json legacyUrl %r != card link %r"
                                % (a["slug"], a.get("legacyUrl"), card["href"]))
            desc = first_sentence(card["desc"])
            if not desc:
                problems.append("%s: card has no description" % a["slug"])
            lines.append("- [%s](%s%s): %s" % (a["name"]["ko"], BASE, a["legacyUrl"], desc))
        lines.append("")

    lines += ["## 블로그", ""]
    for p in posts:
        lines.append("- [%s](%s/blog/%s/): %s"
                     % (p["title"], BASE, p["slug"], first_sentence(p.get("description", ""))))
    lines.append("")

    lines += ["## Optional", ""]
    lines.append("- [MonoMint 블로그 목록](%s/blog/)" % BASE)
    for name, path in HUB_PAGES:
        lines.append("- [%s](%s%s)" % (name, BASE, path))
    lines.append("")

    return "\n".join(lines), problems


def verify(raw):
    """Checks the written file on its own: UTF-8, links absolute and on the hub origin,
    every app and post present exactly once."""
    problems = []
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return ["llms.txt is not valid UTF-8: %s" % e]
    if text.startswith("\ufeff"):
        problems.append("llms.txt starts with a BOM")
    if not text.startswith("# "):
        problems.append("llms.txt does not open with an H1")
    links = LINK_RE.findall(text)
    for url in links:
        if not url.startswith(BASE + "/"):
            problems.append("link is not an absolute %s URL: %s" % (BASE, url))
    apps = json.load(open(APPS_JSON, encoding="utf-8"))["apps"]
    posts = [p for p in json.load(open(POSTS_JSON, encoding="utf-8"))["posts"] if not p.get("noindex")]
    want = [BASE + a["legacyUrl"] for a in apps] + ["%s/blog/%s/" % (BASE, p["slug"]) for p in posts]
    for url in want:
        n = links.count(url)
        if n != 1:
            problems.append("%s appears %d times in llms.txt (expected 1)" % (url, n))
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    text, problems = build()
    if args.check:
        try:
            raw = open(OUT, "rb").read()
        except FileNotFoundError:
            print("FAIL: llms.txt is missing — run python3 tools/build_llms.py")
            return 1
        problems += verify(raw)
        if raw != text.encode("utf-8"):
            problems.append("llms.txt is stale — run python3 tools/build_llms.py")
        for p in problems:
            print("FAIL: %s" % p)
        print("llms.txt: %s" % ("OK" if not problems else "FAIL"))
        return 1 if problems else 0

    for p in problems:
        print("FAIL: %s" % p)
    if problems:
        return 1
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote llms.txt (%d lines)" % text.count("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
