#!/usr/bin/env python3
"""MonoMint studio root hub — one verification run for index.html.

    python3 tools/qa_root.py          # local: serve this folder over http.server
    python3 tools/qa_root.py --live   # https://monomint-lab.github.io/
    python3 tools/qa_root.py --json

Checks the things this hub has to keep true: the nineteen cards, every card
link answering 200, no console errors, no horizontal scroll at 390/320/1280,
44px tap targets, and the markers that must never disappear (two Naver
ownership metas, the Google verification file, GA4, canonical, sitemap,
robots).

It also holds both languages down: ?lang=en at the same three widths must render
English with the KR/EN switch at 44px and no horizontal scroll, ?lang=ko and a
ko-KR browser must stay Korean word for word, and the switch must survive a
reload through localStorage('monomint.lang').

Exit codes: 0 = pass, 1 = a P0 violation (blocking), 2 = the observation itself
failed. Needs only Python 3 and Playwright (sync API, Chromium).
"""

import argparse
import functools
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE_BASE = "https://monomint-lab.github.io/"

# Any of these Chromium library dirs that exist are appended. On a normal
# machine nothing is added.
LIB_DIRS = (
    "/workspace/.libs/usr/lib/x86_64-linux-gnu",
    "/workspace/tmp/libfix/root/usr/lib/x86_64-linux-gnu",
)

VIEWPORTS = ((390, 844), (320, 640), (1280, 900))
MOBILE = (390, 320)
MOBILE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
             "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")

# Cards the hub must publish, in order: the twelve games, then the seven tools.
# (No.13 Mint Runner was added later and sits with the games, so its number is out of sequence.)
# No.21 Mint Dungeon is held off the hub: its repo (Monomint.Web-Arcade-2) is private while it
# moves into Monomint.Web-Arcade, so the card and its link return after the migration.
# No.23, No.22, No.24, No.25 and No.26 (thin /games/ pages, noindex,follow) are held off the hub too
# until they get real rule text — see HIDDEN_GAMES below. No.23 (빵 굽는 타이밍) came off on
# 2026-12-21 (PR #69), the other four on 2026-12-30 (PR #89); the 2027-01-01 value audit keeps
# all five hidden.
# No.16, No.18 and No.06 (Web-Arcade 12-odd-color · 14-perfect-moment · 04-quick-decision) came
# off the hub on 2027-01-01 (value audit) — see HIDDEN_APPS below. The cards keep their old
# numbers, so the published list is 12 games + 7 tools.
EXPECT_CARDS = (
    ("No.01", "/Monomint.Web-Arcade/apps/01-orbit-merge/"),
    ("No.02", "/Monomint.Web-Arcade/apps/03-five-sec/"),
    ("No.03", "/Monomint.Web-Arcade/apps/07-sequence-memory/"),
    ("No.04", "/Monomint.Web-Arcade/apps/08-dodge-rush/"),
    ("No.13", "/Monomint.Web-Arcade/apps/09-mint-runner/"),
    ("No.14", "/Monomint.Web-Arcade/apps/10-perfect-circle/"),
    ("No.15", "/Monomint.Web-Arcade/apps/11-chosung-speed/"),
    ("No.17", "/Monomint.Web-Arcade/apps/13-perfect-tower/"),
    ("No.19", "/Monomint.Web-Arcade/apps/15-samguk-march/"),
    ("No.20", "/Monomint.Web-Arcade/apps/17-moonlit-parry/"),
    ("No.27", "/Monomint.Web-Arcade/apps/16-card-album/"),
    ("No.28", "/Monomint.Web-Arcade/apps/18-signal-auction/"),
    ("No.05", "/Monomint.Services/apps/02-salary-2027/"),
    ("No.07", "/Monomint.Services/apps/05-prompt-builder/"),
    ("No.08", "/Monomint.Services/apps/06-exam-maker/"),
    ("No.09", "/Monomint.Tools/"),
    ("No.10", "/Monomint.Tools-1/"),
    ("No.11", "/Monomint.Services/apps/meeting-cost/"),
    ("No.12", "/Monomint.Services/apps/10-severance-leave/"),
)

# The two category dividers inside the grid, with the cards each one covers.
EXPECT_GROUPS = (("\uac8c\uc784", 12), ("\ub3c4\uad6c", 7))

# Thin, noindex game pages under /games/ hidden from the hub (2027-01-01 value audit).
# Their files and URLs stay (no deletion; old links still open), but the hub, the phone page,
# apps.json, llms.txt and sitemap.xml must not list them, and each page itself must keep its
# noindex meta and carry no ad or analytics code.
HIDDEN_GAMES = ("/games/bbang-gubneun-taiming/", "/games/dalpaengi-reising-beting/",
                "/games/byeolssias-jeongweon/", "/games/byeolbangul-meoji/",
                "/games/mujigae-dwijibgi-jeongweon/")
# AdSense / GA4 markers that must never show up on a hidden game page.
HIDDEN_GAME_BANNED = ("adsbygoogle", "googlesyndication", "ca-pub-", "googletagmanager", "gtag(")
HIDDEN_NOINDEX = re.compile(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', re.I)

# Web-Arcade apps hidden by the 2027-01-01 value audit. Their files and URLs stay
# (noindex,follow in the arcade repo), but the hub, apps.json and llms.txt must not
# list or link them.
HIDDEN_APPS = ("/Monomint.Web-Arcade/apps/04-quick-decision/",
               "/Monomint.Web-Arcade/apps/12-odd-color/",
               "/Monomint.Web-Arcade/apps/14-perfect-moment/")

# Markers that must survive any hub edit.
MARKERS = (
    ('naver-site-verification" content="628981e2', "Naver ownership meta #1"),
    ('naver-site-verification" content="4683ecd7', "Naver ownership meta #2"),
    ('googletagmanager.com/gtag/js?id=G-SLP33NQ8TS', "GA4 G-SLP33NQ8TS"),
    ("gtag('config', 'G-SLP33NQ8TS')", "GA4 config"),
    ('rel="canonical" href="https://monomint-lab.github.io/"', "canonical"),
    ('"@type": "ItemList"', "ItemList JSON-LD"),
    ("by Carpe.diem", "by Carpe.diem credit"),
    ('data-setlang="en"', "EN half of the language switch"),
    ("monomint.lang", "language storage key"),
)

STATIC_FILES = ("index.html", "favicon.svg", "sitemap.xml", "robots.txt",
                "googled476ad45cfa77f72.html", "about.html", "contact.html",
                "privacy.html", "terms.html", "blog/index.html", "llms.txt")

# The hub's own trust pages (about, contact) and legal documents (privacy, terms).
# Each one has to keep the analytics and ad markers (a policy page is still a
# page Google reads) and point at its sibling.
LEGAL_PAGES = (("about.html", ("contact.html", "about.html")),
               ("contact.html", ("about.html", "contact.html")),
               ("privacy.html", ("terms.html", "privacy.html")),
               ("terms.html", ("privacy.html", "terms.html")))
LEGAL_MARKERS = (
    ("googletagmanager.com/gtag/js?id=G-SLP33NQ8TS", "GA4 tag"),
    ('name="google-adsense-account" content="ca-pub-4329093663684341"', "AdSense meta"),
    ("pagead2.googlesyndication.com/pagead/js/adsbygoogle.js", "AdSense script"),
    ('rel="canonical" href="https://monomint-lab.github.io/', "canonical"),
    ("monomint.lab@gmail.com", "contact email"),
    ("by Carpe.diem", "by Carpe.diem credit"),
)

# Pages this repository owns that belong in sitemap.xml.
# pickle-invite.html is noindex,nofollow and deliberately kept out of the sitemap.
SITEMAP_PAGES = ("https://monomint-lab.github.io/",
                 "https://monomint-lab.github.io/about.html",
                 "https://monomint-lab.github.io/contact.html",
                 "https://monomint-lab.github.io/privacy.html",
                 "https://monomint-lab.github.io/terms.html")
# noindex pages that must NOT be listed in sitemap.xml: the invite page, and the
# guides hidden by the 2027-01-01 value audit (Services 5종 · Web-Arcade 2종).
SITEMAP_ABSENT = ("https://monomint-lab.github.io/pickle-invite.html",
                  "https://monomint-lab.github.io/Monomint.Services/apps/11-life-leak-quiz/guide.html",
                  "https://monomint-lab.github.io/Monomint.Services/apps/13-card-video-maker/guide.html",
                  "https://monomint-lab.github.io/Monomint.Services/apps/14-demo-recorder/guide.html",
                  "https://monomint-lab.github.io/Monomint.Services/apps/15-ai-tool-router/guide.html",
                  "https://monomint-lab.github.io/Monomint.Services/apps/17-mind-tests/guide.html",
                  "https://monomint-lab.github.io/Monomint.Web-Arcade/apps/12-odd-color/guide.html",
                  "https://monomint-lab.github.io/Monomint.Web-Arcade/apps/14-perfect-moment/guide.html")

JS_CARDS = r"""
() => Array.from(document.querySelectorAll('#tools article.card')).map(c => ({
  no: (c.querySelector('.no') || {}).textContent || '',
  h3: (c.querySelector('h3') || {}).textContent || '',
  links: Array.from(c.querySelectorAll('a.chip')).map(a => a.getAttribute('href'))
}))
"""

# The 게임/도구 dividers and how many cards sit under each one.
JS_GROUPS = r"""
() => Array.from(document.querySelectorAll('#tools .group-head')).map(g => {
  let n = 0, el = g.nextElementSibling;
  while (el && !el.classList.contains('group-head')) {
    if (el.matches('article.card')) n++;
    el = el.nextElementSibling;
  }
  const h = (g.querySelector('h3') || {}).textContent || '';
  return { head: h.replace(/\s+/g, ' ').trim(), cards: n };
})
"""

JS_SCROLL = r"""
() => [document.documentElement.scrollWidth, window.innerWidth]
"""

# What both language modes are checked against.
JS_LANGSTATE = r"""
() => ({
  lang: document.documentElement.lang,
  h1: (document.querySelector('h1') || {}).innerText || '',
  faq: ((document.querySelector('.faq summary') || {}).textContent || '').trim(),
  nav: Array.from(document.querySelectorAll('.nav a')).map(a => a.textContent.trim()),
  badges: Array.from(document.querySelectorAll('.only')).map(e => e.textContent.trim()),
  toggle: Array.from(document.querySelectorAll('[data-setlang]')).map(b => ({
    k: b.getAttribute('data-setlang'), pressed: b.getAttribute('aria-pressed'),
    h: Math.round(b.getBoundingClientRect().height), w: Math.round(b.getBoundingClientRect().width)
  })),
  stored: (function(){ try { return localStorage.getItem('monomint.lang'); } catch (e) { return null; } })(),
  urllang: (/[?&]lang=(en|ko)/.exec(location.search) || [])[1] || ''
})
"""

JS_TAPS = r"""
() => {
  const out = [];
  const sel = 'a, button, summary, [role=button]';
  for (const el of document.querySelectorAll(sel)) {
    if (el.checkVisibility && !el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true})) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.height >= 44) continue;                 // a 44px row is enough
    const ptag = el.parentElement ? el.parentElement.tagName.toLowerCase() : '';
    const cs = getComputedStyle(el);
    if (el.tagName === 'A' && ['p', 'li', 'td'].indexOf(ptag) >= 0 && cs.display === 'inline') continue;
    let covered = false;                          // a pseudo-element may widen the hit area
    for (const pe of ['::after', '::before']) {
      const p = getComputedStyle(el, pe);
      if (p.content === 'none' || p.display === 'none') continue;
      if ((parseFloat(p.width) || 0) >= 44 && (parseFloat(p.height) || 0) >= 44) covered = true;
    }
    if (covered) continue;
    out.push({el: el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim()
      ? '.' + el.className.trim().split(/\s+/).join('.') : ''), h: Math.round(r.height * 10) / 10,
      text: ((el.innerText || el.getAttribute('aria-label') || '') + '').trim().replace(/\s+/g, ' ').slice(0, 24)});
  }
  return out;
}
"""


class ObservationError(Exception):
    pass


def prepare_env():
    dirs = [d for d in LIB_DIRS if os.path.isdir(d)]
    if not dirs:
        return
    parts = dirs + [p for p in os.environ.get("LD_LIBRARY_PATH", "").split(":") if p]
    seen, ordered = set(), []
    for p in parts:
        if p not in seen:
            seen.add(p)
            ordered.append(p)
    os.environ["LD_LIBRARY_PATH"] = ":".join(ordered)


def http_status(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "MonoMint-QA/1.0 (+tools/qa_root.py)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, ""
    except urllib.error.HTTPError as e:
        return e.code, str(e)
    except Exception as e:
        return None, str(e)


def short_err(msg):
    return (msg or "").strip().replace("\n", " ")[:160]


def start_local_server():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d/" % srv.server_address[1]


def run(live=False):
    started = time.time()
    failures, warnings, detail = [], [], {"http": [], "cards": [], "views": {}, "markers": []}
    srv = None
    base = LIVE_BASE if live else None
    hangul = re.compile(r"[\uac00-\ud7a3]")

    # 0. Markers + card markup, read from the file itself (also true live via HTTP below).
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    for needle, label in MARKERS:
        ok = needle in html
        detail["markers"].append({"marker": label, "ok": ok})
        if not ok:
            failures.append("missing marker: %s" % label)
    for no, href in EXPECT_CARDS:
        if 'href="%s"' % href not in html:
            failures.append("card %s does not link %s" % (no, href))
    for hidden in HIDDEN_GAMES:
        if hidden in html:
            failures.append("index.html still links hidden noindex game %s" % hidden)
    for hidden in HIDDEN_APPS:
        if hidden in html:
            failures.append("index.html still links hidden app %s" % hidden)

    # The hub's legal pages: markers, sibling links, and the footer links in
    # index.html that have to reach them (the hub used to borrow the arcade's).
    for page, (sibling, self_ref) in LEGAL_PAGES:
        legal = open(os.path.join(ROOT, page), encoding="utf-8").read()
        for needle, label in LEGAL_MARKERS:
            ok = needle in legal
            detail["markers"].append({"marker": "%s: %s" % (page, label), "ok": ok})
            if not ok:
                failures.append("missing marker in %s: %s" % (page, label))
        if 'href="%s"' % sibling not in legal:
            failures.append("%s does not link %s" % (page, sibling))
        if page not in html:
            failures.append("index.html footer does not link ./%s" % page)

    # The phone shortcut page carries the same four trust links in its <footer class="legal">
    # (added 2026-12-30) and, like the hub, must not link the hidden noindex games.
    phone = open(os.path.join(ROOT, "phone", "index.html"), encoding="utf-8").read()
    for page in ("about.html", "contact.html", "privacy.html", "terms.html"):
        if 'href="/%s"' % page not in phone:
            failures.append("phone/index.html does not link /%s" % page)
    for hidden in HIDDEN_GAMES:
        if hidden in phone:
            failures.append("phone/index.html still links hidden noindex game %s" % hidden)

    # Hidden /games/ pages stay reachable at their URL but stay hidden: out of apps.json and
    # llms.txt, no sitemap entry, noindex meta kept on the page, no ad/analytics code on it.
    apps_json = open(os.path.join(ROOT, "apps.json"), encoding="utf-8").read()
    llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
    for hidden in HIDDEN_GAMES:
        slug = hidden.strip("/").split("/")[-1]
        for name, text in (("apps.json", apps_json), ("llms.txt", llms)):
            if hidden in text or slug in text:
                failures.append("%s still lists hidden noindex game %s" % (name, hidden))
        page_path = os.path.join(ROOT, hidden.strip("/"), "index.html")
        if not os.path.isfile(page_path):
            failures.append("hidden game page %s is gone (the URL must keep working)" % hidden)
            continue
        game = open(page_path, encoding="utf-8").read()
        if not HIDDEN_NOINDEX.search(game):
            failures.append("%s lost its noindex robots meta" % hidden)
        for needle in HIDDEN_GAME_BANNED:
            if needle in game:
                failures.append("%s carries ad/tracking code (%s)" % (hidden, needle))

    # Hidden Web-Arcade apps stay in their own repository (live 200, noindex,follow); the
    # root hub's catalog files must not list or link them.
    for hidden in HIDDEN_APPS:
        slug = hidden.strip("/").split("/")[-1]
        for name, text in (("apps.json", apps_json), ("llms.txt", llms)):
            if hidden in text or slug in text:
                failures.append("%s still lists hidden app %s" % (name, hidden))

    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    for loc in SITEMAP_PAGES:
        ok = "<loc>%s</loc>" % loc in sitemap
        detail["markers"].append({"marker": "sitemap: %s" % loc, "ok": ok})
        if not ok:
            failures.append("sitemap.xml is missing %s" % loc)
    for loc in SITEMAP_ABSENT:
        if "<loc>%s</loc>" % loc in sitemap:
            failures.append("sitemap.xml lists noindex page %s" % loc)
    for hidden in HIDDEN_GAMES:
        if "<loc>%s</loc>" % (LIVE_BASE.rstrip("/") + hidden) in sitemap:
            failures.append("sitemap.xml lists hidden noindex game %s" % hidden)

    try:
        if not live:
            srv, base = start_local_server()

        # 1. HTTP — the hub, its static files, and every card link.
        for f in STATIC_FILES:
            code, err = http_status(base + f)
            detail["http"].append({"url": base + f, "status": code})
            if code != 200:
                failures.append("HTTP %s -> %s %s" % (f, code or "no response", short_err(err)))

        # Card links point at sibling repositories, which are not inside this
        # checkout: what has to answer 200 is the path on the production domain,
        # so even a local run resolves them against https://monomint-lab.github.io.
        targets = []
        for _, href in EXPECT_CARDS:
            targets.append(href)
        targets += ["/Monomint.Web-Arcade/", "/Monomint.Tools/guide.html"]
        targets += re.findall(r'href="(/Monomint\.[^"#]+)"', html)
        for t in sorted(set(targets)):
            code, err = http_status(LIVE_BASE.rstrip("/") + t)
            detail["http"].append({"url": LIVE_BASE.rstrip("/") + t, "status": code})
            if code != 200:
                failures.append("link %s -> %s %s" % (t, code or "no response", short_err(err)))

        # 2. Browser observation at three widths.
        try:
            from playwright.sync_api import sync_playwright
        except Exception as e:
            raise ObservationError("playwright not importable: %s" % short_err(str(e)))
        try:
            pw = sync_playwright().start()
        except Exception as e:
            raise ObservationError("playwright start failed: %s" % short_err(str(e)))

        try:
            browser = pw.chromium.launch(args=["--no-sandbox"])
            for w, h in VIEWPORTS:
                # ko-KR: the Korean page is the one this pass has always checked.
                # (A headless browser defaults to en-US, which now means English.)
                ctx = browser.new_context(viewport={"width": w, "height": h}, locale="ko-KR",
                                          user_agent=None if w > 400 else MOBILE_UA)
                page = ctx.new_page()
                errors, failed = [], []
                page.on("console", lambda m: errors.append(short_err(m.text)) if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append(short_err(str(e))))
                page.on("requestfailed", lambda r: failed.append("%s %s" % (r.url, r.failure or "")))
                page.goto(base, wait_until="load", timeout=45000)
                page.wait_for_timeout(700)

                cards = page.evaluate(JS_CARDS)
                detail["views"][w] = {"cards": len(cards), "console_errors": errors,
                                      "request_failed": failed}
                if w == 1280:
                    detail["cards"] = cards
                    got = [(c["no"].strip().split("·")[0].strip(), (c["links"] or [None])[0]) for c in cards]
                    if len(cards) != len(EXPECT_CARDS):
                        failures.append("hub shows %d cards, expected %d" % (len(cards), len(EXPECT_CARDS)))
                    for (eno, ehref), c in zip(EXPECT_CARDS, cards):
                        if c["no"].strip().split("·")[0].strip() != eno:
                            failures.append("card order: expected %s, got %r" % (eno, c["no"].strip()))
                        if ehref not in (c["links"] or []):
                            failures.append("card %s missing link %s (has %s)" % (eno, ehref, c["links"]))
                        if c["no"].count("No.") > 1:
                            failures.append("card %r prints its number line twice" % c["no"].strip()[:40])

                    # The 게임/도구 dividers and what hangs under each of them.
                    groups = page.evaluate(JS_GROUPS)
                    detail["groups"] = groups
                    if len(groups) != len(EXPECT_GROUPS):
                        failures.append("hub shows %d category dividers, expected %d"
                                        % (len(groups), len(EXPECT_GROUPS)))
                    for (wname, wcount), g in zip(EXPECT_GROUPS, groups):
                        if not g["head"].startswith(wname) or g["cards"] != wcount:
                            failures.append("divider %r holds %d cards, expected %s %d"
                                            % (g["head"], g["cards"], wname, wcount))

                    # Navigation must land somewhere: no empty in-page anchors and no
                    # fragment pointing into another page (the arcade portal would have
                    # to define it; #arcade/#calc/#prompt did not and all three died).
                    anchors = page.evaluate(
                        "() => Array.from(document.querySelectorAll('a[href]'))"
                        ".map(a => a.getAttribute('href'))")
                    for href in anchors:
                        if href.startswith("#") and len(href) > 1 and \
                                not page.evaluate("(id) => !!document.getElementById(id)", href[1:]):
                            failures.append("in-page link %s has no target" % href)
                        if re.match(r"^/Monomint[^#]*#.+", href or ""):
                            failures.append("cross-page fragment link %s" % href)

                sw, iw = page.evaluate(JS_SCROLL)
                detail["views"][w]["scroll"] = [sw, iw]
                if sw > iw + 1:
                    failures.append("%dpx: horizontal scroll %d > %d" % (w, sw, iw))

                if w in MOBILE:
                    taps = page.evaluate(JS_TAPS)
                    detail["views"][w]["small_taps"] = taps
                    for t in taps:
                        warnings.append("%dpx: %.0fpx tap target %s %r" % (w, t["h"], t["el"], t["text"]))

                if errors:
                    failures.append("%dpx console errors: %s" % (w, " | ".join(errors[:3])))
                if failed:
                    warnings.append("%dpx failed requests: %s" % (w, " | ".join(failed[:3])))
                ctx.close()

            # 3. English mode — ?lang=en has to hold at every width: English copy,
            #    the KR/EN switch at 44px, no console errors, no horizontal scroll.
            for w, h in VIEWPORTS:
                ctx = browser.new_context(viewport={"width": w, "height": h}, locale="ko-KR",
                                          user_agent=None if w > 400 else MOBILE_UA)
                page = ctx.new_page()
                errors = []
                page.on("console", lambda m: errors.append(short_err(m.text)) if m.type == "error" else None)
                page.on("pageerror", lambda e: errors.append(short_err(str(e))))
                page.goto(base + "?lang=en", wait_until="load", timeout=45000)
                page.wait_for_timeout(700)

                st = page.evaluate(JS_LANGSTATE)
                n_cards = len(page.evaluate(JS_CARDS))
                sw, iw = page.evaluate(JS_SCROLL)
                detail["views"]["%den" % w] = {"lang": st["lang"], "console_errors": errors,
                                               "scroll": [sw, iw], "h1": st["h1"][:70],
                                               "cards": n_cards}
                if n_cards != len(EXPECT_CARDS):
                    failures.append("%dpx EN shows %d cards, expected %d" % (w, n_cards, len(EXPECT_CARDS)))
                if st["lang"] != "en":
                    failures.append("?lang=en at %dpx rendered lang=%r" % (w, st["lang"]))
                if "toolbox" not in st["h1"].lower() or hangul.search(st["h1"]):
                    failures.append("?lang=en at %dpx h1 is not English: %r" % (w, st["h1"][:70]))
                for b in st["toggle"]:
                    if b["h"] < 44 or b["w"] < 44:
                        failures.append("%dpx: %s switch is %dx%d, expected 44x44"
                                        % (w, b["k"].upper(), b["w"], b["h"]))
                pressed = dict((b["k"], b["pressed"]) for b in st["toggle"])
                if pressed.get("en") != "true" or pressed.get("ko") != "false":
                    failures.append("%dpx: switch state in English mode is %r" % (w, pressed))
                if sw > iw + 1:
                    failures.append("%dpx EN: horizontal scroll %d > %d" % (w, sw, iw))
                if errors:
                    failures.append("%dpx EN console errors: %s" % (w, " | ".join(errors[:3])))
                if w == 1280:
                    detail["lang"] = {"faq": st["faq"], "nav": st["nav"], "badges": st["badges"]}
                    if st["faq"] != "Is it really free?":
                        failures.append("English FAQ heading is %r" % st["faq"])
                    if st["nav"][:1] != ["Tools"]:
                        failures.append("English nav is %r" % st["nav"])
                    if "KR only" not in st["badges"] or len(st["badges"]) != 3:
                        failures.append("Korean-only badges in English mode: %r" % st["badges"])
                ctx.close()

            # 3b. The switch itself — EN then KR, then a reload must keep Korean
            #     through localStorage.
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR",
                                      user_agent=MOBILE_UA)
            page = ctx.new_page()
            errors = []
            page.on("console", lambda m: errors.append(short_err(m.text)) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(short_err(str(e))))
            page.goto(base, wait_until="load", timeout=45000)
            page.wait_for_timeout(500)
            start = page.evaluate(JS_LANGSTATE)
            page.click('[data-setlang="en"]')
            page.wait_for_timeout(350)
            en = page.evaluate(JS_LANGSTATE)
            page.click('[data-setlang="ko"]')
            page.wait_for_timeout(350)
            ko = page.evaluate(JS_LANGSTATE)
            page.goto(base, wait_until="load", timeout=45000)
            page.wait_for_timeout(400)
            after = page.evaluate(JS_LANGSTATE)
            detail["switch"] = {"browser": start["lang"], "after_en": en["lang"], "after_ko": ko["lang"],
                                "stored": ko["stored"], "after_reload": after["lang"],
                                "url_after_ko": ko["urllang"]}
            if start["lang"] != "ko":
                warnings.append("a ko-KR browser opened in %r, expected Korean" % start["lang"])
            if en["lang"] != "en" or "toolbox" not in en["h1"].lower():
                failures.append("EN button did not switch the page: %r" % en["h1"][:40])
            if ko["lang"] != "ko" or not hangul.search(ko["h1"]):
                failures.append("KR button did not restore Korean: %r" % ko["h1"][:40])
            if ko["stored"] != "ko":
                failures.append("localStorage monomint.lang is %r after KR" % ko["stored"])
            if after["lang"] != "ko":
                failures.append("reload after KR came back as %r (stored choice ignored)" % after["lang"])
            if ko["urllang"] != "ko":
                failures.append("URL after the KR switch carries lang=%r" % ko["urllang"])
            if errors:
                failures.append("switch console errors: %s" % " | ".join(errors[:3]))
            ctx.close()
            browser.close()
        finally:
            pw.stop()
    finally:
        if srv:
            srv.shutdown()

    detail["seconds"] = round(time.time() - started, 1)
    return failures, warnings, detail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    prepare_env()
    try:
        failures, warnings, detail = run(live=args.live)
    except ObservationError as e:
        print("FAIL (observation): %s" % e)
        return 2

    if args.json:
        print(json.dumps({"pass": not failures, "failures": failures,
                          "warnings": warnings, "detail": detail},
                         ensure_ascii=False, indent=2))
    else:
        mode = "live" if args.live else "local"
        print("MonoMint root hub QA (%s) — %.1fs" % (mode, detail["seconds"]))
        print("  cards: %d / %d expected" % (len(detail["cards"]), len(EXPECT_CARDS)))
        for w, v in detail["views"].items():
            print("  %4s  cards=%s  console_errors=%d  scroll=%s"
                  % (w, v.get("cards", "-"), len(v["console_errors"]), v.get("scroll")))
        print("  http checked: %d" % len(detail["http"]))
        for f in failures:
            print("  P0  %s" % f)
        for w in warnings:
            print("  P1  %s" % w)
        print("RESULT: %s" % ("PASS" if not failures else "FAIL"))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
