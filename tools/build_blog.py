#!/usr/bin/env python3
"""Generates the /blog/ card list, the hidden state of empty filter chips and
the BLOG block of sitemap.xml from blog/posts.json.

    python3 tools/build_blog.py            # rewrite both generated blocks
    python3 tools/build_blog.py --check     # exit 1 if either block is stale or missing

posts.json is the only source of truth for the listing and the sitemap; the post
pages themselves stay hand-written HTML. Standard library only — nothing is
installed, nothing is compiled, and the site stays plain static files.

Every generated region sits between a START and an END comment in its file, so a
human edit outside those markers is never overwritten.
"""

import argparse
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://monomint-lab.github.io"
POSTS_JSON = os.path.join(ROOT, "blog", "posts.json")
INDEX_HTML = os.path.join(ROOT, "blog", "index.html")
SITEMAP = os.path.join(ROOT, "sitemap.xml")

LIST_START = "<!-- BLOG:LIST:START"
LIST_END = "<!-- BLOG:LIST:END -->"
SITEMAP_START = "<!-- BLOG:START"
SITEMAP_END = "<!-- BLOG:END -->"

CATS = {"finance": "재테크", "contract": "계약", "life": "생활", "global": "글로벌"}
CAT_EN = {"finance": "Money", "contract": "Contracts", "life": "Everyday", "global": "Global"}
LANGS = {"ko": "한국어", "en": "English"}

# One 48x48 stroke icon per category. Inline SVG, so the listing needs no image
# file and no request — the studio rule is CSS/SVG only, never a new raster asset.
ICONS = {
    "finance": '<circle cx="24" cy="24" r="14" fill="none" stroke="currentColor" stroke-width="2.6"/>'
               '<path d="M17 17l7 14 7-14M16.5 26h15M16.5 31h15" fill="none" stroke="currentColor" '
               'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
    "contract": '<rect x="13" y="9" width="22" height="30" rx="3" fill="none" stroke="currentColor" stroke-width="2.6"/>'
                '<path d="M19 17h10M19 23h10M19 29h6" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>',
    "life": '<rect x="9" y="15" width="30" height="20" rx="4" fill="none" stroke="currentColor" stroke-width="2.6"/>'
            '<path d="M9 21h30M31 27h4" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>',
    "global": '<circle cx="24" cy="24" r="14" fill="none" stroke="currentColor" stroke-width="2.6"/>'
              '<path d="M10 24h28M24 10c4.5 5 4.5 23 0 28M24 10c-4.5 5-4.5 23 0 28" fill="none" '
              'stroke="currentColor" stroke-width="2.4"/>',
}

REQUIRED = ("slug", "lang", "category", "title", "description",
            "datePublished", "dateModified", "readMin", "tool")
CHIP_RE = re.compile(r'(<button type="button" class="chip" data-filter="(cat|lang)" data-value="([a-z]+)"[^>]*?)( hidden)?>')
CHIP_FIELD = {"cat": "category", "lang": "lang"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class Problem(Exception):
    pass


def load(path=POSTS_JSON):
    """Reads and structurally checks posts.json. Raises Problem with every fault found."""
    if not os.path.isfile(path):
        raise Problem("missing %s" % os.path.relpath(path, ROOT))
    try:
        raw = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        raise Problem("blog/posts.json is not valid JSON: %s" % e)
    posts = raw.get("posts") if isinstance(raw, dict) else raw
    if not isinstance(posts, list):
        raise Problem("blog/posts.json needs a \"posts\" list (it may be empty while the skeleton is built)")

    faults, seen = [], set()
    for i, p in enumerate(posts):
        where = "posts[%d]" % i
        if not isinstance(p, dict):
            faults.append("%s is not an object" % where)
            continue
        for key in REQUIRED:
            if key not in p or p[key] in ("", None):
                faults.append("%s: missing %s" % (where, key))
        slug = p.get("slug", "")
        if slug:
            where = "post %r" % slug
            if not SLUG_RE.match(slug):
                faults.append("%s: slug must be lowercase letters, digits and single hyphens" % where)
            if slug in seen:
                faults.append("%s: duplicate slug" % where)
            seen.add(slug)
        if p.get("lang") not in LANGS:
            faults.append("%s: lang must be one of %s" % (where, ", ".join(sorted(LANGS))))
        if p.get("category") not in CATS:
            faults.append("%s: category must be one of %s" % (where, ", ".join(sorted(CATS))))
        for key in ("datePublished", "dateModified"):
            if p.get(key) and not DATE_RE.match(p[key]):
                faults.append("%s: %s must be YYYY-MM-DD" % (where, key))
        if p.get("datePublished") and p.get("dateModified") and p["dateModified"] < p["datePublished"]:
            faults.append("%s: dateModified is before datePublished" % where)
        if not isinstance(p.get("readMin"), int) or not 1 <= p.get("readMin", 0) <= 60:
            faults.append("%s: readMin must be an integer 1-60" % where)
        tool = p.get("tool")
        if not isinstance(tool, dict):
            faults.append("%s: tool must be an object with key/name/url" % where)
        else:
            for key in ("key", "name", "url"):
                if not tool.get(key):
                    faults.append("%s: tool.%s is missing" % (where, key))
            url = tool.get("url", "")
            if url and not url.startswith(BASE + "/"):
                faults.append("%s: tool.url must start with %s/ (mLive absolute)" % (where, BASE))
        if not isinstance(p.get("related", []), list):
            faults.append("%s: related must be a list of slugs" % where)
    for p in posts:
        if isinstance(p, dict):
            for r in (p.get("related") or []):
                if r not in seen:
                    faults.append("post %r: related slug %r is not in posts.json" % (p.get("slug"), r))
    if faults:
        raise Problem("\n  ".join(["blog/posts.json has %d problem(s):" % len(faults)] + faults))
    return posts


def indexed(posts):
    """Listed and indexed posts. "noindex": true keeps a page at its URL only."""
    return [p for p in posts if not p.get("noindex")]


def ordered(posts):
    # Newest first; posts sharing a date keep the order they have in posts.json,
    # which is the editorial order (the launch five are all 2026-12-13).
    return sorted(posts, key=lambda p: p["datePublished"], reverse=True)


def esc(text):
    return html.escape(str(text), quote=True)


def card(p):
    lang_label = LANGS[p["lang"]]
    meta = ('<span class="tag cat" data-en="%s">%s</span>'
            '<span class="tag lang" data-en="%s">%s</span>'
            '<time datetime="%s">%s</time><span data-en="%d min">%d분</span>') % (
        esc(CAT_EN[p["category"]]), esc(CATS[p["category"]]),
        esc(lang_label), esc(lang_label),
        esc(p["datePublished"]), esc(p["datePublished"]),
        p["readMin"], p["readMin"])
    return (
        '    <li class="post" data-lang="{lang}" data-cat="{cat}">\n'
        '      <a class="post-link" href="/blog/{slug}/">\n'
        '        <span class="thumb" aria-hidden="true"><svg viewBox="0 0 48 48">{icon}</svg></span>\n'
        '        <span class="post-body-txt">\n'
        '          <span class="post-meta">{meta}</span>\n'
        '          <strong class="post-title">{title}</strong>\n'
        '          <span class="post-desc">{desc}</span>\n'
        '        </span>\n'
        '      </a>\n'
        '    </li>'
    ).format(lang=esc(p["lang"]), cat=esc(p["category"]), slug=esc(p["slug"]),
             icon=ICONS[p["category"]], meta=meta,
             title=esc(p["title"]), desc=esc(p["description"]))


def render_list(posts):
    return "\n".join(card(p) for p in ordered(indexed(posts)))


def sync_chips(text, posts):
    """Marks a filter chip hidden while no listed post matches its category or language.

    Every chip stays in the markup (qa_blog.py requires all of them to exist); one with
    zero posts behind it is only hidden, and the first post added to posts.json puts
    it back on the next run. blog.js runs the same check in the browser.
    """
    rows = indexed(posts)

    def mark(m):
        head, key, value = m.group(1), m.group(2), m.group(3)
        n = sum(1 for p in rows if value == "all" or p.get(CHIP_FIELD[key]) == value)
        return head + (" hidden" if n == 0 else "") + ">"

    return CHIP_RE.sub(mark, text)


COUNT_RE = re.compile(r'(<p class="count" id="post-count"[^>]*>)\d+편(</p>)')


def sync_count(text, posts):
    """Keeps the static listing count in step with the listed posts.

    blog.js rewrites #post-count from the visible cards on load, so a stale number
    is only seen before the script runs (or when it does not). This writes the same
    number into the markup so the first paint, no-JS readers and the live region
    never announce a different count from the cards below.
    """
    n = len(indexed(posts))
    if not COUNT_RE.search(text):
        raise Problem("blog/index.html has no <p class=\"count\" id=\"post-count\">N편</p>")
    return COUNT_RE.sub(lambda m: m.group(1) + ("%d편" % n) + m.group(2), text, count=1)


def render_sitemap(posts):
    rows = ordered(indexed(posts))
    if not rows:
        # Skeleton only: nothing is published, so the sitemap names nothing yet.
        return ""
    blog_last = max(p["dateModified"] for p in rows)
    out = [
        "  <url>",
        "    <loc>%s/blog/</loc>" % BASE,
        "    <lastmod>%s</lastmod>" % blog_last,
        "    <changefreq>weekly</changefreq>",
        "    <priority>0.9</priority>",
        "  </url>",
    ]
    for p in rows:
        out += [
            "  <url>",
            "    <loc>%s/blog/%s/</loc>" % (BASE, p["slug"]),
            "    <lastmod>%s</lastmod>" % p["dateModified"],
            "    <changefreq>monthly</changefreq>",
            "    <priority>0.8</priority>",
            "  </url>",
        ]
    return "\n".join(out)


def replace_block(text, start, end, body, path):
    """Replaces what sits between the two marker lines, keeping the markers themselves."""
    i = text.find(start)
    j = text.find(end)
    if i < 0 or j < 0 or j < i:
        raise Problem("%s: marker %r / %r not found — add both lines once, then rerun"
                      % (os.path.relpath(path, ROOT), start, end))
    line_start = text.rfind("\n", 0, i) + 1            # start of the START marker line
    start_line_end = text.find("\n", i)
    line_end = text.find("\n", j)                       # end of the END marker line
    line_end = len(text) if line_end < 0 else line_end
    marker_a = text[line_start:start_line_end]
    marker_b = text[text.rfind("\n", 0, j) + 1:line_end]
    inner = (body + "\n") if body else ""          # an empty block keeps the two markers adjacent
    return text[:line_start] + marker_a + "\n" + inner + marker_b + text[line_end:]


def current_block(text, start, end):
    i, j = text.find(start), text.find(end)
    if i < 0 or j < 0:
        return None
    return text[i:j + len(end)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if generated blocks are stale")
    args = ap.parse_args()

    try:
        posts = load()
    except Problem as e:
        print("FAIL: %s" % e)
        return 1

    for path, start, end, body, extra, label in (
        (INDEX_HTML, LIST_START, LIST_END, render_list(posts),
         lambda t: sync_count(sync_chips(t, posts), posts), "blog/index.html list"),
        (SITEMAP, SITEMAP_START, SITEMAP_END, render_sitemap(posts), None, "sitemap.xml blog block"),
    ):
        if not os.path.isfile(path):
            print("FAIL: missing %s" % os.path.relpath(path, ROOT))
            return 1
        text = open(path, encoding="utf-8").read()
        try:
            updated = replace_block(text, start, end, body, path)
        except Problem as e:
            print("FAIL: %s" % e)
            return 1
        if extra is not None:
            updated = extra(updated)
        if args.check:
            if updated != text:
                print("FAIL: %s is stale — run python3 tools/build_blog.py" % label)
                return 1
        elif updated != text:
            open(path, "w", encoding="utf-8").write(updated)
            print("wrote %s" % label)

    if args.check:
        print("OK: %d post(s); listing and sitemap match blog/posts.json" % len(indexed(posts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
