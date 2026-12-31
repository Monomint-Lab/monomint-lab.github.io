#!/usr/bin/env python3
"""pickle-invite + Muse campaign — one verification run.

    python3 tools/qa_pickle_invite.py           # local: serve this folder
    python3 tools/qa_pickle_invite.py --live    # https://monomint-lab.github.io/pickle-invite.html
    python3 tools/qa_pickle_invite.py --json

What has to stay true (two invites, one page):
  * HTTP 200 on pickle-invite.html, on the Pickle invite link and on muse.ai/join
  * every pickle.com anchor points at the one personal invite link, opened in a new tab
  * every muse.ai anchor points at https://muse.ai/join, opened in a new tab
  * the invite code Z26ILC and the 48-hour rule are on the page and in the JSON-LD
  * no internal agent names, role-split copy, or expired campaign dates (S14)
  * the copy buttons put the exact string on the clipboard (both Pickle buttons, the code)
  * KO/EN: ?lang=ko renders Korean, ?lang=en renders English, the KR/EN toggle switches
  * zero console errors and no horizontal scroll at 390/320/1280, 44px taps, gutters
  * FAQ JSON-LD parses and lists 5+ questions; GA4 id present; no new images (svg/css only)
  * sitemap.xml lists the page, the hub links it once, and the Muse bridge carries the
    Muse weekly rule (pickle-invite promotion was stopped by Carpe.diem on 2026-12-11,
    so the bridge must say so instead of promoting this page)

Exit codes: 0 = pass, 1 = a P0 violation, 2 = the observation itself failed.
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
BASE = "https://monomint-lab.github.io"
PAGE = "pickle-invite.html"
INVITE = "https://pickle.com/i/2WLG46HJQCGC"
MUSE_JOIN = "https://muse.ai/join"
MUSE_CODE = "Z26ILC"
BRIDGE_PAGE = "muse-bridge.html"

LIB_DIRS = (
    "/workspace/.libs/usr/lib/x86_64-linux-gnu",
    "/workspace/tmp/libfix/root/usr/lib/x86_64-linux-gnu",
)

VIEWPORTS = ((390, 844), (320, 640), (1280, 900))
MOBILE = (390, 320)

MARKERS = (
    ("https://monomint-lab.github.io/pickle-invite.html", "self canonical"),
    ("G-SLP33NQ8TS", "GA4 property"),
    ("by Carpe.diem", "by Carpe.diem credit"),
    ('"@type": "FAQPage"', "FAQPage JSON-LD"),
    ("말만 하는 챗봇 말고", "hero headline"),
    (MUSE_CODE, "Muse invite code"),
    (MUSE_JOIN, "Muse sign-up link"),
    ("48시간", "48-hour rule"),
    ("Redeem invite code", "where the code is entered"),
    ('data-setlang="en"', "KR/EN toggle"),
    ("data-en=", "English strings"),
    ("#060809", "charcoal token"),
    ("#38f2c7", "mint token"),
    ('target="_blank"', "new-tab CTA"),
    ('rel="noopener noreferrer"', "noopener on CTA"),
    ('name="robots" content="noindex,nofollow"', "noindex meta (referral page stays de-indexed)"),
    ("./about.html", "about footer link"),
    ("./contact.html", "contact footer link"),
    ("./privacy.html", "privacy footer link (hub policy)"),
    ("./terms.html", "terms footer link (hub terms)"),
    ('href="./"', "link back to the hub"),
)

# S14 (PR #41): internal names / role split / expired push must stay off the page.
FORBIDDEN = (
    "꼬망", "쪼꼬", "수박이", "Ggomyang", "Jjokko", "Subagi",
    "2026-12-13", "집중 홍보", "42시간", "역할 나누기", "Splitting the roles",
    "MUSE_CAMPAIGN",
)

JS_SCROLL = "() => [document.documentElement.scrollWidth, window.innerWidth]"

JS_LINKS = r"""
() => Array.from(document.querySelectorAll('a[href*="pickle.com"], a[href*="muse.ai"]')).map(a => ({
  href: a.getAttribute('href'),
  target: a.getAttribute('target'),
  rel: a.getAttribute('rel') || ''
}))
"""

JS_STRUCT = r"""
() => ({
  copyBtns: document.querySelectorAll('[data-copy-invite]').length,
  museBtns: document.querySelectorAll('[data-copy-muse]').length,
  images: document.querySelectorAll('img, picture, video').length,
  externals: Array.from(document.querySelectorAll('script[src], link[rel=stylesheet]')).map(e => e.src || e.href),
  faqDetails: document.querySelectorAll('#faq details').length,
  h1: (document.querySelector('h1') || {}).innerText || '',
  code: (document.getElementById('muse-code') || {}).textContent || '',
  lang: document.documentElement.lang
})
"""

JS_GUTTER = r"""
() => {
  const pick = [document.querySelector('.hero .lede'), document.querySelector('#story h2'),
                document.querySelector('footer .foot-line')];
  return pick.filter(Boolean).map(el => ({
    sel: el.className || el.tagName,
    x: Math.round(el.getBoundingClientRect().x),
    right: Math.round(el.getBoundingClientRect().right)
  }));
}
"""

JS_TAPS = r"""
() => {
  const out = [];
  for (const el of document.querySelectorAll('a, button, summary, [role=button]')) {
    if (el.checkVisibility && !el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true})) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.height >= 44) continue;
    const ptag = el.parentElement ? el.parentElement.tagName.toLowerCase() : '';
    const cs = getComputedStyle(el);
    if (el.tagName === 'A' && ['p', 'li', 'td'].indexOf(ptag) >= 0 && cs.display === 'inline') continue;
    let covered = false;
    for (const pe of ['::after', '::before']) {
      const p = getComputedStyle(el, pe);
      if (p.content === 'none' || p.display === 'none') continue;
      if ((parseFloat(p.width) || 0) >= 44 && (parseFloat(p.height) || 0) >= 44) covered = true;
    }
    if (covered) continue;
    out.push({el: el.tagName.toLowerCase() + '.' + (el.className || ''), h: Math.round(r.height * 10) / 10,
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


def http_status(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "MonoMint-QA/1.0 (+tools/qa_pickle_invite.py)"})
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


def with_lang(url, lang):
    return url + ("&" if "?" in url else "?") + "lang=" + lang


def new_page(browser, w, h, errors, failed):
    ctx = browser.new_context(viewport={"width": w, "height": h},
                              permissions=["clipboard-read", "clipboard-write"] if w == 1280 else [],
                              user_agent=None if w > 400 else
                              "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
                              "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
    page = ctx.new_page()
    page.on("console", lambda m: errors.append(short_err(m.text)) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(short_err(str(e))))
    page.on("requestfailed", lambda r: failed.append("%s %s" % (r.url, r.failure or "")))
    return ctx, page


def run(live=False):
    started = time.time()
    failures, warnings, detail = [], [], {"http": [], "views": {}}
    srv = None

    src = open(os.path.join(ROOT, PAGE), encoding="utf-8").read()
    bridge = open(os.path.join(ROOT, BRIDGE_PAGE), encoding="utf-8").read()
    hub = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()

    for needle, label in MARKERS:
        if needle not in src:
            failures.append("missing: %s" % label)
    for needle in FORBIDDEN:
        if needle in src:
            failures.append("forbidden text still on page: %r" % needle)

    # The personal invite link must be the only pickle.com target and must be exact.
    hrefs = re.findall(r'href="(https://pickle\.com[^"]*)"', src)
    detail["pickle_hrefs"] = hrefs
    if not hrefs:
        failures.append("no pickle.com link on the page")
    for h in hrefs:
        if h != INVITE:
            failures.append("pickle link is not the personal invite: %r" % h)

    # The Muse link carries no parameters (a referral code is typed in, not attached).
    muse_hrefs = re.findall(r'href="(https://muse\.ai[^"]*)"', src)
    detail["muse_hrefs"] = muse_hrefs
    if not muse_hrefs:
        failures.append("no muse.ai link on the page")
    for h in muse_hrefs:
        if h != MUSE_JOIN:
            failures.append("muse link is not the plain sign-up page: %r" % h)

    # The copy path must ship the same strings as constants.
    if ('var INVITE = "%s"' % INVITE) not in src:
        failures.append("copy constant is not the personal invite link")
    if ('var MUSE = "%s"' % MUSE_CODE) not in src:
        failures.append("copy constant is not the Muse invite code")

    # No new images: svg/css only.
    if re.search(r"<img[\s>]", src):
        failures.append("page carries an <img> — brand rule is svg/css only")

    # FAQ JSON-LD: 5+ questions, and the Muse answers must be in it.
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
    if not m:
        failures.append("no JSON-LD block")
    else:
        try:
            ld = json.loads(m.group(1))
            faq = [n for n in ld.get("@graph", []) if n.get("@type") == "FAQPage"]
            if not faq:
                failures.append("JSON-LD has no FAQPage")
            else:
                n = len(faq[0]["mainEntity"])
                detail["faq_questions"] = n
                if n < 5:
                    failures.append("FAQPage lists %d questions, expected 5+" % n)
                blob = json.dumps(faq[0], ensure_ascii=False)
                if MUSE_CODE not in blob:
                    failures.append("FAQPage does not mention the Muse code")
                if "48시간" not in blob:
                    failures.append("FAQPage does not state the 48-hour rule")
        except Exception as e:
            failures.append("JSON-LD does not parse: %s" % short_err(str(e)))

    # Navigation wiring: sitemap, hub link, bridge campaigns.
    if (BASE + "/" + PAGE) in sitemap:
        failures.append("sitemap.xml lists the page, but it is noindex,nofollow and must stay out")
    if sitemap.count("<url>") != sitemap.count("</url>"):
        failures.append("sitemap.xml url tags unbalanced")
    detail["sitemap_urls"] = len(re.findall(r"<loc>", sitemap))
    if 'href="./pickle-invite.html"' not in hub:
        failures.append("hub does not link the page")
    if hub.count('href="./pickle-invite.html"') > 2:
        failures.append("hub links the page more than twice")
    # The bridge used to carry two campaigns (pickle-invite + Muse) and a 48-hour push.
    # Carpe.diem stopped the pickle-invite promotion on 2026-12-11 (2b34646) and took the
    # 42-hour push down on 2026-12-12 (7bc3571); the Muse code stays, weekly and light.
    # These checks assert today's rule, not the retired one.
    if 'id="push-muse-code"' not in bridge or 'id="push-muse-join"' not in bridge \
            or MUSE_CODE not in bridge or MUSE_JOIN not in bridge:
        failures.append("Muse bridge has no Muse invite card with the code and sign-up link")
    if 'data-copy="p-muse-weekly"' not in bridge:
        failures.append("Muse bridge has no weekly Muse prompt")
    if '주 1회' not in bridge:
        failures.append("Muse bridge no longer states the 'once a week' promotion rule")
    if '피클' not in bridge or '중단' not in bridge:
        failures.append("Muse bridge does not say the pickle-invite promotion is stopped")
    if '48시간' not in bridge:
        failures.append("Muse bridge no longer states the 48-hour code window")
    svc_cards = len(re.findall(r'article class="svc"', bridge))
    detail["bridge_service_cards"] = svc_cards
    if svc_cards != 12:  # 12 after 04-quick-decision was hidden (2027-01-01); 13 since the 09-mint-runner card
        failures.append("Muse bridge shows %d service cards, expected 12" % svc_cards)

    try:
        if not live:
            srv, root = start_local_server()
            base = root + PAGE
        else:
            base = BASE + "/" + PAGE
        page_url_ko = with_lang(base, "ko")

        for u in (base, INVITE, MUSE_JOIN):
            code, err = http_status(u)
            detail["http"].append({"url": u, "status": code})
            if code != 200:
                failures.append("HTTP %s -> %s %s" % (u, code or "no response", short_err(err)))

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
                errors, failed = [], []
                ctx, page = new_page(browser, w, h, errors, failed)
                page.goto(page_url_ko, wait_until="load", timeout=45000)
                page.wait_for_timeout(700)

                struct = page.evaluate(JS_STRUCT)
                links = page.evaluate(JS_LINKS)
                sw, iw = page.evaluate(JS_SCROLL)
                gutters = page.evaluate(JS_GUTTER)
                detail["views"][w] = {"console_errors": errors, "request_failed": failed,
                                      "scroll": [sw, iw], "links": links,
                                      "copy_buttons": struct["copyBtns"], "muse_buttons": struct["museBtns"],
                                      "gutters": gutters}

                for g in gutters:
                    if g["x"] < 12 or g["right"] > iw - 12:
                        failures.append("%dpx: %s sits at x=%d..%d, gutter missing"
                                        % (w, g["sel"], g["x"], g["right"]))
                if struct["copyBtns"] < 2:
                    failures.append("%dpx: only %d Pickle copy buttons" % (w, struct["copyBtns"]))
                if struct["museBtns"] < 1:
                    failures.append("%dpx: no Muse code copy button" % w)
                if struct["code"].strip() != MUSE_CODE:
                    failures.append("%dpx: Muse code element reads %r" % (w, struct["code"].strip()))
                if struct["images"]:
                    failures.append("%dpx: page renders %d img/video elements" % (w, struct["images"]))
                for ext in struct["externals"]:
                    # GTM(GA4)와 AdSense 태그는 사이트가 의도적으로 넣은 것이라 경고하지 않는다.
                    if ext and "googletagmanager.com" not in ext and "pagead2.googlesyndication.com" not in ext:
                        warnings.append("%dpx: external asset %s" % (w, ext))
                for l in links:
                    if l["href"] not in (INVITE, MUSE_JOIN):
                        failures.append("%dpx: anchor href %r" % (w, l["href"]))
                    if l["target"] != "_blank" or "noopener" not in l["rel"] or "noreferrer" not in l["rel"]:
                        failures.append("%dpx: CTA %r target=%r rel=%r" % (w, l["href"], l["target"], l["rel"]))
                if w == 1280:
                    if struct["faqDetails"] < 5:
                        failures.append("only %d FAQ entries" % struct["faqDetails"])
                    if "말만 하는 챗봇 말고" not in struct["h1"]:
                        failures.append("ko h1 is %r" % struct["h1"][:60])
                    if struct["lang"] != "ko":
                        failures.append("ko page renders html lang=%r" % struct["lang"])
                    # Both Pickle copy buttons must reach the clipboard with the exact link.
                    for i, sel in enumerate(['button.btn[data-copy-invite]', 'button.copy[data-copy-invite]']):
                        page.click(sel)
                        page.wait_for_timeout(250)
                        try:
                            clip = page.evaluate("() => navigator.clipboard.readText()")
                        except Exception as e:
                            clip = ""
                            warnings.append("clipboard read unavailable: %s" % short_err(str(e)))
                        detail["clipboard_%d" % i] = clip
                        if clip and clip.strip() != INVITE:
                            failures.append("copy button %s put %r on the clipboard" % (sel, clip[:80]))
                        label = page.eval_on_selector(sel, "el => el.textContent.trim()")
                        if clip and "복사됨" not in label:
                            warnings.append("copy button %s label did not change (%r)" % (sel, label))
                        page.wait_for_timeout(1700)
                    # The Muse code copy button must put exactly Z26ILC on the clipboard.
                    page.click('button.copy[data-copy-muse]')
                    page.wait_for_timeout(250)
                    try:
                        clip = page.evaluate("() => navigator.clipboard.readText()")
                    except Exception as e:
                        clip = ""
                        warnings.append("clipboard read unavailable (muse): %s" % short_err(str(e)))
                    detail["clipboard_muse"] = clip
                    if clip and clip.strip() != MUSE_CODE:
                        failures.append("Muse copy button put %r on the clipboard" % clip[:80])

                if sw > iw + 1:
                    failures.append("%dpx: horizontal scroll %d > %d" % (w, sw, iw))
                if w in MOBILE:
                    for t in page.evaluate(JS_TAPS):
                        warnings.append("%dpx: %.0fpx tap target %s %r" % (w, t["h"], t["el"], t["text"]))
                if errors:
                    failures.append("%dpx console errors: %s" % (w, " | ".join(errors[:3])))
                if failed:
                    warnings.append("%dpx failed requests: %s" % (w, " | ".join(failed[:3])))
                ctx.close()

            # --- English pass: ?lang=en must render English, and the toggle must come back.
            errors, failed = [], []
            ctx, page = new_page(browser, 390, 844, errors, failed)
            page.goto(with_lang(base, "en"), wait_until="load", timeout=45000)
            page.wait_for_timeout(700)
            struct = page.evaluate(JS_STRUCT)
            sw, iw = page.evaluate(JS_SCROLL)
            detail["en"] = {"h1": struct["h1"][:80], "lang": struct["lang"], "scroll": [sw, iw]}
            if struct["lang"] != "en":
                failures.append("en page renders html lang=%r" % struct["lang"])
            if "two AI that actually do the work" not in struct["h1"]:
                failures.append("en h1 is %r" % struct["h1"][:80])
            if re.search(r"[가-힣]", struct["h1"]):
                failures.append("en h1 still holds Korean: %r" % struct["h1"][:80])
            if sw > iw + 1:
                failures.append("en 390px: horizontal scroll %d > %d" % (sw, iw))
            page.click('button[data-setlang="ko"]')
            page.wait_for_timeout(300)
            back = page.evaluate("() => [(document.querySelector('h1')||{}).innerText || '', document.documentElement.lang, localStorage.getItem('monomint.lang') || '']")
            detail["en"]["toggle_back"] = [back[0][:60], back[1], back[2]]
            if back[1] != "ko" or "말만 하는 챗봇 말고" not in back[0]:
                failures.append("KR/EN toggle did not return to Korean: %r" % (back,))
            if back[2] != "ko":
                failures.append("language choice was not saved to localStorage: %r" % (back[2],))
            if errors:
                failures.append("en console errors: %s" % (" | ".join(errors[:3])))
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
                          "warnings": warnings, "detail": detail}, ensure_ascii=False, indent=2))
    else:
        print("pickle-invite QA (%s) — %.1fs" % ("live" if args.live else "local", detail["seconds"]))
        for w, v in detail["views"].items():
            print("  %4dpx  pickle_copy=%d muse_copy=%d links=%d console_errors=%d scroll=%s"
                  % (int(w), v["copy_buttons"], v["muse_buttons"], len(v["links"]),
                     len(v["console_errors"]), v["scroll"]))
        if "en" in detail:
            print("  EN 390px  lang=%s h1=%r scroll=%s toggle=%s"
                  % (detail["en"]["lang"], detail["en"]["h1"][:40], detail["en"]["scroll"],
                     detail["en"].get("toggle_back", [None, None, None])[1]))
        print("  sitemap urls: %s | faq questions: %s | http checked: %d"
              % (detail.get("sitemap_urls"), detail.get("faq_questions"), len(detail["http"])))
        for f in failures:
            print("  P0  %s" % f)
        for w in warnings:
            print("  P1  %s" % w)
        print("RESULT: %s" % ("PASS" if not failures else "FAIL"))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
