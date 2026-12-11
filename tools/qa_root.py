#!/usr/bin/env python3
"""MonoMint studio root hub — one verification run for index.html.

    python3 tools/qa_root.py          # local: serve this folder over http.server
    python3 tools/qa_root.py --live   # https://monomint-lab.github.io/
    python3 tools/qa_root.py --json

Checks the things this hub has to keep true: the eight tool cards, every card
link answering 200, no console errors, no horizontal scroll at 390/320/1280,
44px tap targets, and the markers that must never disappear (two Naver
ownership metas, the Google verification file, GA4, canonical, sitemap,
robots).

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

# Cards the hub must publish, in order. 5 arcade tools + 3 standalone services.
EXPECT_CARDS = (
    ("No.01", "/Monomint.Web-Arcade/apps/01-orbit-merge/"),
    ("No.02", "/Monomint.Web-Arcade/apps/02-salary-2027/"),
    ("No.03", "/Monomint.Web-Arcade/apps/03-five-sec/"),
    ("No.04", "/Monomint.Web-Arcade/apps/04-quick-decision/"),
    ("No.05", "/Monomint.Tools/"),
    ("No.06", "/Monomint.ReviewReply/"),
    ("No.07", "/Monomint.ClipBrief/"),
    ("No.08", "/Monomint.Web-Arcade/apps/05-prompt-builder/"),
)

# Markers that must survive any hub edit.
MARKERS = (
    ('naver-site-verification" content="628981e2', "Naver ownership meta #1"),
    ('naver-site-verification" content="4683ecd7', "Naver ownership meta #2"),
    ('googletagmanager.com/gtag/js?id=G-SLP33NQ8TS', "GA4 G-SLP33NQ8TS"),
    ("gtag('config', 'G-SLP33NQ8TS')", "GA4 config"),
    ('rel="canonical" href="https://monomint-lab.github.io/"', "canonical"),
    ('"@type": "ItemList"', "ItemList JSON-LD"),
    ("by Carpe.diem", "by Carpe.diem credit"),
)

STATIC_FILES = ("index.html", "favicon.svg", "sitemap.xml", "robots.txt",
                "googled476ad45cfa77f72.html")

JS_CARDS = r"""
() => Array.from(document.querySelectorAll('#tools article.card')).map(c => ({
  no: (c.querySelector('.no') || {}).textContent || '',
  h3: (c.querySelector('h3') || {}).textContent || '',
  links: Array.from(c.querySelectorAll('a.chip')).map(a => a.getAttribute('href'))
}))
"""

JS_SCROLL = r"""
() => [document.documentElement.scrollWidth, window.innerWidth]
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
                ctx = browser.new_context(viewport={"width": w, "height": h},
                                          user_agent=None if w > 400 else
                                          "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
                                          "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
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
            print("  %4dpx  cards=%d  console_errors=%d  scroll=%s"
                  % (int(w), v["cards"], len(v["console_errors"]), v.get("scroll")))
        print("  http checked: %d" % len(detail["http"]))
        for f in failures:
            print("  P0  %s" % f)
        for w in warnings:
            print("  P1  %s" % w)
        print("RESULT: %s" % ("PASS" if not failures else "FAIL"))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
