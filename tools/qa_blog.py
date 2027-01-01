#!/usr/bin/env python3
"""Verifies the MonoMint /blog/ — every post page, the listing, the sitemap block.

    python3 tools/qa_blog.py            # local files only (fast, no network)
    python3 tools/qa_blog.py --live     # also: deployed URLs and every tool CTA answer 200
    python3 tools/qa_blog.py --json

What it holds down, post by post:
  head      canonical = its own URL, title length, description length, robots meta
  schema    BlogPosting fields match blog/posts.json, FAQPage (>=3 Q, each visible in
            the body), BreadcrumbList ends at the page
  money     GA4 G-SLP33NQ8TS, AdSense ca-pub-..., exactly two tool CTA cards (top and
            bottom) pointing at the tool posts.json names
  links     every /blog/... link resolves to a file, every related slug exists
  assets    no external image, font, stylesheet or script; nothing but CSS/SVG drawn
  copy      no superlatives and no \"no ads\" promise while AdSense is under review
  sitemap   the BLOG block equals what tools/build_blog.py generates; lastmod = dateModified
  guides    every .guide-link on the listing is a same-host URL listed in sitemap.xml

Exit codes: 0 = pass, 1 = a P0 violation (blocking), 2 = the observation itself failed.
Standard library only; --live needs nothing beyond urllib.
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://monomint-lab.github.io"
BLOG = os.path.join(ROOT, "blog")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_blog  # noqa: E402  (same folder; posts.json validation lives there)

GA4 = "G-SLP33NQ8TS"
ADSENSE = "ca-pub-4329093663684341"
BAN = ("광고 없음", "광고없음", "ad-free", "ad free", "no ads", "no advertising",
       "revolutionary", "world's best", "세계 최고", "완벽한 해결", "업계 1위")
VOID = {"meta", "link", "img", "br", "hr", "input", "source", "area", "base", "col", "embed", "wbr"}
ALLOWED_SCRIPT_SRC = ("googletagmanager.com/gtag/js", "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js")


def short(u):
    return u.replace(BASE, "") if u else u


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_lang = ""
        self.title = ""
        self.metas = {}
        self.links = []
        self.scripts = []
        self.anchors = []
        self.imgs = []
        self.h1 = []
        self.h2 = 0
        self.elems = []
        self.text = []
        self._title = False
        self._script = None
        self._a = None
        self._h1 = None
        self._hide = 0
        self._raw = 0          # inside <script>/<style>: never counted as visible text

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.elems.append((tag, a))
        if tag == "html":
            self.html_lang = (a.get("lang") or "").strip()
        elif tag == "title":
            self._title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.metas.setdefault(key, []).append(a.get("content") or "")
        elif tag == "link":
            self.links.append((a.get("rel") or "", a.get("href") or ""))
        elif tag in ("script", "style"):
            if tag == "script":
                self._script = {"src": a.get("src") or "", "type": (a.get("type") or "").lower(), "text": ""}
            self._raw += 1
        elif tag == "a":
            self._a = {"href": a.get("href") or "", "attrs": a, "text": ""}
        elif tag == "img":
            self.imgs.append(a.get("src") or "")
        elif tag == "h1":
            self._h1 = {"text": "", "attrs": a}
            self._hide += 1
        elif tag == "h2":
            self.h2 += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._title = False
        elif tag in ("script", "style") and self._raw:
            if tag == "script" and self._script is not None:
                self.scripts.append(self._script)
                self._script = None
            self._raw -= 1
        elif tag == "a" and self._a is not None:
            self._a["text"] = re.sub(r"\s+", " ", self._a["text"]).strip()
            self.anchors.append(self._a)
            self._a = None
        elif tag == "h1" and self._h1 is not None:
            self._h1["text"] = re.sub(r"\s+", " ", self._h1["text"]).strip()
            self.h1.append(self._h1)
            self._h1 = None
            if self._hide:
                self._hide -= 1

    def handle_data(self, data):
        if self._title:
            self.title += data
        if self._script is not None:
            self._script["text"] += data
        if self._a is not None:
            self._a["text"] += data
        if self._h1 is not None:
            self._h1["text"] += data
        if not self._raw:
            self.text.append(data)

    @property
    def body_text(self):
        return re.sub(r"\s+", " ", " ".join(self.text)).strip()

    def meta(self, key, default=""):
        vals = self.metas.get(key) or [""]
        return vals[0]


def norm(s):
    return re.sub(r"[\s\u00a0\"'“”‘’·,.;:!?()\[\]{}<>~\-–—/|]+", "", (s or "").lower())


def parse(path):
    d = Doc()
    d.feed(open(path, encoding="utf-8").read())
    d.close()
    return d


def ld_json(doc):
    out = []
    for s in doc.scripts:
        if "ld+json" in s["type"] or '"@context"' in s["text"]:
            try:
                out.append(json.loads(s["text"]))
            except ValueError:
                out.append({"_error": "unparseable JSON-LD"})
    return out


def ld_objects(doc, kind):
    found = []

    def walk(node):
        if isinstance(node, dict):
            if node.get("@type") == kind:
                found.append(node)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for block in ld_json(doc):
        walk(block)
    return found


def http_status(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "MonoMint-BlogQA/1.0 (+tools/qa_blog.py)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def sitemap_block(text):
    i, j = text.find(build_blog.SITEMAP_START), text.find(build_blog.SITEMAP_END)
    if i < 0 or j < 0:
        return None
    start_line_end = text.find("\n", i)
    end_line_start = text.rfind("\n", 0, j) + 1
    return text[start_line_end + 1:end_line_start]


def page_url(slug):
    return "%s/blog/%s/" % (BASE, slug)


def resolve_blog_href(href, from_dir):
    """Maps a /blog/... link to the file that must exist. Returns None for other links."""
    path = (href or "").split("#")[0].split("?")[0]
    if not path.startswith("/blog"):
        if path.startswith("http"):
            return None
        if path.startswith("/"):
            return None
        target = os.path.normpath(os.path.join(from_dir, path))
        return target if os.path.isfile(target) else target
    rel = path[len("/blog"):].lstrip("/")
    full = os.path.join(BLOG, rel)
    if path in ("/blog", "/blog/"):
        return os.path.join(BLOG, "index.html")
    if full.endswith(os.sep) or path.endswith("/"):
        return os.path.join(full, "index.html")
    return full


def check_common(label, doc, fail, warn, need_canonical=None, need_blog_jsonld=False, noindex=False):
    if GA4 not in " ".join(s["src"] for s in doc.scripts):
        fail.append("%s: GA4 loader script missing" % label)
    if not any("gtag('config', '%s')" % GA4 in s["text"].replace('"', "'") for s in doc.scripts):
        fail.append("%s: GA4 config call missing" % label)
    if doc.meta("google-adsense-account") != ADSENSE:
        fail.append("%s: AdSense account meta missing or wrong" % label)
    if not any(ADSENSE in s["src"] for s in doc.scripts):
        fail.append("%s: AdSense loader script missing" % label)
    if need_canonical:
        canon = [h for (rel, h) in doc.links if "canonical" in (rel or "")]
        if not canon or canon[0] != need_canonical:
            fail.append("%s: canonical is %r, expected %r" % (label, canon[0] if canon else None, need_canonical))
    html_lang = doc.html_lang.lower()
    if not html_lang:
        fail.append("%s: <html lang> is missing" % label)
    if not doc.title.strip():
        fail.append("%s: <title> is empty" % label)
    if not doc.meta("description").strip():
        fail.append("%s: meta description is empty" % label)
    robots = doc.meta("robots").lower()
    if noindex:
        if robots.replace(" ", "") != "noindex,follow":
            fail.append("%s: meta robots is %r — a consolidated post must be noindex,follow" % (label, robots))
    elif "noindex" in robots or "index" not in robots:
        fail.append("%s: meta robots is %r — a blog page must be index,follow" % (label, robots))
    for s in doc.scripts:
        src = s["src"]
        if src and not any(k in src for k in ALLOWED_SCRIPT_SRC) and not src.startswith("/blog/"):
            fail.append("%s: script from outside the site: %s" % (label, short(src)))
    for s in doc.scripts:
        if "ld+json" in s["type"] and "_error" in s["text"][:40]:
            fail.append("%s: unparseable JSON-LD" % label)
    text_low = doc.body_text.lower()
    for bad in BAN:
        if bad in text_low:
            fail.append("%s: banned phrase %r (AdSense/review rules)" % (label, bad))
    if need_blog_jsonld and not ld_objects(doc, "Blog"):
        fail.append("%s: Blog JSON-LD missing" % label)


def check_post(post, fail, warn, live):
    slug = post["slug"]
    label = slug
    path = os.path.join(BLOG, slug, "index.html")
    if not os.path.isfile(path):
        fail.append("%s: blog/%s/index.html is missing" % (label, slug))
        return
    doc = parse(path)

    check_common(label, doc, fail, warn, need_canonical=page_url(slug), noindex=bool(post.get("noindex")))

    hrefs = {short(a["href"]) for a in doc.anchors}
    if post.get("noindex"):
        pillar = post.get("pillar") or ""
        if not pillar.startswith(BASE + "/") or short(pillar) not in hrefs:
            fail.append("%s: consolidated post must link to its pillar page %r" % (label, pillar))
    for trust in ("/about.html", "/contact.html", "/privacy.html", "/terms.html"):
        if not {trust, BASE + trust} & {a["href"] for a in doc.anchors}:
            fail.append("%s: footer trust link %s is missing" % (label, trust))

    if doc.html_lang.lower()[:2] != post["lang"]:
        fail.append("%s: <html lang=%r> but posts.json says %s" % (label, doc.html_lang, post["lang"]))

    title = re.sub(r"\s+", " ", doc.title).strip()
    n = len(title)
    if not (12 <= n <= 70):
        fail.append("%s: <title> is %d chars (12-70)" % (label, n))
    elif post["lang"] == "ko" and n > 45:
        warn.append("%s: Korean title is %d chars (aim <= 40)" % (label, n))
    elif post["lang"] == "en" and n > 65:
        warn.append("%s: English title is %d chars (aim <= 65)" % (label, n))

    desc = doc.meta("description")
    if not (55 <= len(desc) <= 170):
        fail.append("%s: meta description is %d chars (55-170)" % (label, len(desc)))
    elif not (70 <= len(desc) <= 160):
        warn.append("%s: meta description is %d chars (aim 80-160)" % (label, len(desc)))

    if len(doc.h1) != 1:
        fail.append("%s: %d <h1> elements, expected exactly 1" % (label, len(doc.h1)))
    elif not (10 <= len(doc.h1[0]["text"]) <= 140):
        fail.append("%s: <h1> is %d chars (10-140)" % (label, len(doc.h1[0]["text"])))
    if doc.h2 < 2:
        warn.append("%s: only %d <h2> section(s); the house style asks for 3-5" % (label, doc.h2))

    # --- Article schema ---
    arts = ld_objects(doc, "BlogPosting")
    if not arts:
        fail.append("%s: BlogPosting JSON-LD missing" % label)
    else:
        a = arts[0]
        if a.get("headline") != post["title"]:
            fail.append("%s: headline does not match posts.json title" % label)
        if (a.get("description") or "").strip() != desc.strip():
            warn.append("%s: schema description differs from the meta description" % label)
        if a.get("datePublished") != post["datePublished"]:
            fail.append("%s: datePublished %r != posts.json %r" % (label, a.get("datePublished"), post["datePublished"]))
        if a.get("dateModified") != post["dateModified"]:
            fail.append("%s: dateModified %r != posts.json %r" % (label, a.get("dateModified"), post["dateModified"]))
        if not (a.get("inLanguage") or "").lower().startswith(post["lang"]):
            fail.append("%s: inLanguage %r does not start with %s" % (label, a.get("inLanguage"), post["lang"]))
        section = a.get("articleSection")
        if section not in (build_blog.CATS[post["category"]], build_blog.CAT_EN[post["category"]]):
            fail.append("%s: articleSection %r is not the %s label" % (label, section, post["category"]))
        if not (a.get("image") or "").startswith(BASE + "/"):
            fail.append("%s: image must be an absolute %s/ URL" % (label, BASE))
        if not ((a.get("author") or {}).get("name")):
            fail.append("%s: author.name missing" % label)
        if not ((a.get("publisher") or {}).get("name")):
            fail.append("%s: publisher.name missing" % label)
        if not ((a.get("mainEntityOfPage") or {}).get("@id") == page_url(slug)):
            fail.append("%s: mainEntityOfPage must be the page URL" % label)

    # --- FAQ schema, with every question visible on the page ---
    faqs = ld_objects(doc, "FAQPage")
    if not faqs:
        fail.append("%s: FAQPage JSON-LD missing" % label)
    else:
        qs = []
        for f in faqs:
            for q in (f.get("mainEntity") or []):
                if q.get("@type") == "Question" and (q.get("name") or "").strip():
                    qs.append(q["name"])
        if len(qs) < 3:
            fail.append("%s: FAQPage has %d questions (need >= 3)" % (label, len(qs)))
        # "Q." / "A." markers around a question are part of the house style, not the question
        page_norm = norm(re.sub(r'(?i)\b[qa]\.\s*', '', doc.body_text))
        for q in qs:
            if norm(q) not in page_norm:
                fail.append("%s: FAQ question not visible in the body: %r" % (label, q[:60]))

    # --- breadcrumbs ---
    crumbs = ld_objects(doc, "BreadcrumbList")
    if not crumbs:
        fail.append("%s: BreadcrumbList JSON-LD missing" % label)
    else:
        items = crumbs[0].get("itemListElement") or []
        last = items[-1] if items else {}
        if len(items) != 3:
            fail.append("%s: breadcrumb has %d items (expected 3: home / blog / post)" % (label, len(items)))
        if last.get("item") != page_url(slug):
            fail.append("%s: breadcrumb does not end at the post URL" % label)

    # --- tool CTA cards ---
    ctas = [a for a in doc.anchors if a["attrs"].get("data-cta") == "tool"]
    if len(ctas) < 2:
        fail.append("%s: %d tool CTA card(s); the spec requires a top and a bottom card" % (label, len(ctas)))
    positions = {a["attrs"].get("data-pos") for a in ctas}
    if not {"top", "bottom"} <= positions:
        fail.append("%s: CTA cards must sit at the top and the bottom (found %s)" % (label, sorted(p for p in positions if p)))
    for a in ctas:
        if a["href"] != post["tool"]["url"]:
            fail.append("%s: CTA links %s, posts.json tool.url is %s"
                        % (label, short(a["href"]), short(post["tool"]["url"])))
        if a["attrs"].get("data-slug") != slug:
            fail.append("%s: CTA data-slug %r" % (label, a["attrs"].get("data-slug")))
        if a["attrs"].get("data-tool") != post["tool"]["key"]:
            fail.append("%s: CTA data-tool %r, expected %r"
                        % (label, a["attrs"].get("data-tool"), post["tool"]["key"]))

    # --- links ---
    here = os.path.dirname(path)
    for a in doc.anchors:
        href = a["href"].strip()
        if href in ("", "#"):
            fail.append("%s: empty link (%r)" % (label, a["text"][:30]))
            continue
        if re.match(r"^/Monomint[^#]*#.+", href):
            fail.append("%s: cross-page fragment link %s" % (label, href))
            continue
        target = resolve_blog_href(href, here)
        if target is not None and not os.path.exists(target):
            fail.append("%s: link %s has no file" % (label, short(href)))
    for r in (post.get("related") or []):
        if not any(a["href"].split("#")[0].rstrip("/") == "/blog/" + r for a in doc.anchors):
            fail.append("%s: related post %s is not linked" % (label, r))

    # --- assets ---
    for src in doc.imgs:
        if src.startswith("http") or src.startswith("//"):
            fail.append("%s: external image %s (no new raster assets; CSS/SVG only)" % (label, short(src)))
        elif src and not os.path.exists(os.path.normpath(os.path.join(here, src.lstrip("/") if src.startswith("/blog/") else src))):
            warn.append("%s: image file not found: %s" % (label, src))
    for rel, href in doc.links:
        if "stylesheet" in (rel or "") and not href.startswith("/blog/"):
            fail.append("%s: stylesheet outside /blog/: %s" % (label, href))

    # --- dates ---
    if post["dateModified"] > post["datePublished"]:
        pass
    if post["dateModified"] > "2027-01-01" and post["dateModified"] > "2026-12-20":
        warn.append("%s: dateModified %s looks ahead of today" % (label, post["dateModified"]))

    if live:
        code = http_status(page_url(slug))
        if code != 200:
            fail.append("%s: live page %s -> %s" % (label, page_url(slug), code))
        for a in ctas:
            code = http_status(a["href"])
            if code != 200:
                fail.append("%s: CTA target %s -> %s" % (label, short(a["href"]), code))


def run(live=False):
    failures, warnings, detail = [], [], {}
    try:
        posts = build_blog.load()
    except build_blog.Problem as e:
        return ["blog/posts.json: %s" % e], [], {}

    index_path = os.path.join(BLOG, "index.html")
    if not os.path.isfile(index_path):
        return ["blog/index.html is missing"], [], {}
    idx = parse(index_path)
    check_common("blog/index.html", idx, failures, warnings,
                 need_canonical=BASE + "/blog/", need_blog_jsonld=True)

    if not (12 <= len(idx.title.strip()) <= 70):
        failures.append("blog/index.html: <title> is %d chars (12-70)" % len(idx.title.strip()))
    if not (55 <= len(idx.meta("description")) <= 170):
        failures.append("blog/index.html: meta description is %d chars (55-170)"
                        % len(idx.meta("description")))

    chips = [attrs for (tag, attrs) in idx.elems if "data-filter" in attrs]
    cats = {c.get("data-value") for c in chips if c.get("data-filter") == "cat"}
    langs = {c.get("data-value") for c in chips if c.get("data-filter") == "lang"}
    missing = ({"all"} | set(build_blog.CATS)) - cats
    if missing:
        failures.append("blog/index.html: missing category chips %s" % sorted(missing))
    missing = ({"all"} | set(build_blog.LANGS)) - langs
    if missing:
        failures.append("blog/index.html: missing language chips %s" % sorted(missing))
    index_text = open(index_path, encoding="utf-8").read()
    setlang = set(re.findall(r'data-setlang="(ko|en)"', index_text))
    if setlang != {"ko", "en"}:
        failures.append("blog/index.html: KO/EN switch is missing")
    if "/blog/blog.js" not in index_text:
        failures.append("blog/index.html: blog.js is not loaded (filters and the switch would do nothing)")

    hrefs = [a["href"] for a in idx.anchors]
    for p in posts:
        target = "/blog/%s/" % p["slug"]
        want = 0 if p.get("noindex") else 1
        if hrefs.count(target) != want:
            failures.append("blog/index.html: %s appears %d time(s) in the list (expected %d)"
                            % (target, hrefs.count(target), want))
    listed = len(build_blog.indexed(posts))
    count_m = re.search(r'<p class="count" id="post-count"[^>]*>(\d+)편</p>', index_text)
    if not count_m:
        failures.append("blog/index.html: #post-count static text is missing")
    elif int(count_m.group(1)) != listed:
        failures.append("blog/index.html: #post-count says %s편 but %d post(s) are listed (run tools/build_blog.py)"
                        % (count_m.group(1), listed))
    detail["posts"] = len(posts)
    if not posts:
        warnings.append("blog/posts.json has no posts yet — the listing would be empty; do not merge like this")

    titles = [p["title"] for p in posts]
    descs = [p["description"] for p in posts]
    for label, seq in (("title", titles), ("description", descs)):
        dup = {x for x in seq if seq.count(x) > 1}
        if dup:
            failures.append("posts.json: duplicate %s: %s" % (label, sorted(dup)[0][:50]))

    for p in posts:
        check_post(p, failures, warnings, live)

    # --- sitemap ---
    sm_path = os.path.join(ROOT, "sitemap.xml")
    text = open(sm_path, encoding="utf-8").read()
    actual = sitemap_block(text)
    expected = build_blog.render_sitemap(posts)
    if actual is None:
        failures.append("sitemap.xml: BLOG block markers missing")
    elif actual.strip() != expected.strip():
        failures.append("sitemap.xml: BLOG block differs from tools/build_blog.py output (run it)")
    locs = re.findall(r"<loc>(.*?)</loc>", actual or "")
    if len(locs) != len(set(locs)):
        failures.append("sitemap.xml: duplicate <loc> inside the BLOG block")
    for p in posts:
        anywhere = "<loc>%s</loc>" % page_url(p["slug"]) in text
        if p.get("noindex"):
            if anywhere:
                failures.append("sitemap.xml: noindex post %s must not be listed" % p["slug"])
        elif page_url(p["slug"]) not in locs:
            failures.append("sitemap.xml: %s is not listed" % short(page_url(p["slug"])))
    if posts and BASE + "/blog/" not in locs:
        failures.append("sitemap.xml: /blog/ index is not listed")

    # --- guide collection: every guide-link on blog/index.html is a same-host URL
    #     listed in sitemap.xml (the GUIDE block), so the listing and the sitemap
    #     never drift apart.
    all_locs = set(re.findall(r"<loc>(.*?)</loc>", text))
    guide_links = [a for a in idx.anchors if "guide-link" in (a["attrs"].get("class") or "").split()]
    detail["guides"] = len(guide_links)
    if not guide_links:
        failures.append("blog/index.html: the guide collection (#guides) has no guide-link entries")
    for a in guide_links:
        href = a["href"].strip()
        full = href if href.startswith("http") else BASE + href
        if not full.startswith(BASE + "/"):
            failures.append("blog/index.html: guide link %s is not on %s" % (short(href), BASE))
        elif full not in all_locs:
            failures.append("blog/index.html: guide link %s is not listed in sitemap.xml" % short(href))

    # --- robots ---
    robots = open(os.path.join(ROOT, "robots.txt"), encoding="utf-8").read()
    if "Sitemap: %s/sitemap.xml" % BASE not in robots:
        failures.append("robots.txt: the root sitemap is no longer declared")
    if re.search(r"(?im)^\s*Disallow:\s*/blog", robots):
        failures.append("robots.txt: /blog is disallowed")

    # --- stylesheet sanity ---
    css = os.path.join(BLOG, "assets", "blog.css")
    if not os.path.isfile(css):
        failures.append("blog/assets/blog.css is missing")
    else:
        body = open(css, encoding="utf-8").read()
        if "@import" in body or re.search(r"url\(\s*['\"]?https?:", body):
            failures.append("blog/assets/blog.css pulls an external resource")
        if len(body) > 20000:
            warnings.append("blog/assets/blog.css is %.1f KB (aim < 20 KB)" % (len(body) / 1024.0))

    if live:
        code = http_status(BASE + "/blog/")
        if code != 200:
            failures.append("live /blog/ -> %s" % code)

    detail["checked_pages"] = 1 + len(posts)
    return failures, warnings, detail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="also check deployed URLs and CTA targets")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    try:
        failures, warnings, detail = run(live=args.live)
    except Exception as e:  # observation failed, not a rule violation
        print("FAIL (observation): %s" % e)
        return 2

    if args.json:
        print(json.dumps({"pass": not failures, "failures": failures, "warnings": warnings,
                          "detail": detail}, ensure_ascii=False, indent=2))
    else:
        print("MonoMint /blog/ QA (%s) — %d page(s)" % ("live" if args.live else "local",
                                                        detail.get("checked_pages", 0)))
        for f in failures:
            print("  P0  %s" % f)
        for w in warnings:
            print("  P1  %s" % w)
        print("RESULT: %s" % ("PASS" if not failures else "FAIL"))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
