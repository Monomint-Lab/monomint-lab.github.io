#!/usr/bin/env python3
"""Flagship 3 games — data source, hub cards, phone buttons, meta, GA4, a11y.

    python3 tools/qa_flagship.py          # local: static + Chromium on a local server
    python3 tools/qa_flagship.py --live   # HTTP only: live hub, phone, JSON, JS answer 200
    python3 tools/qa_flagship.py --json   # machine-readable result

What it holds down:
  1. flagship-games.json is the ONE source: id, rank, status (live | coming_soon),
     nameKo, nameEn, tagline, url, tags. live needs a 200 URL; coming_soon has no URL.
  2. Hub (#flagshipGrid) and phone (#flagshipList) render from that file through the
     same /assets/flagship.js:
       live        -> a real <a href> to the game
       coming_soon -> NO link anywhere; aria-disabled + disabled button + visible
                      "준비중" badge with an icon and text (never colour alone)
  3. Meta / OG / Twitter copy on both pages names the three flagship games.
  4. GA4: clicking a live card/button sends select_app { app, source } (hub | phone),
     the share button sends share_result { app: 'flagship', source }. Nothing else.
  5. 390/320/1280: no sideways scroll, 44px touch targets, text contrast >= 4.5:1
     (UI/badge >= 3:1), prefers-reduced-motion switches transitions off.
  6. Single-source proof: swapping the JSON (status/url/name fed by route) repaints
     both the hub and the phone page with no HTML edit.

Exit codes: 0 pass · 1 P0 failure · 2 could not observe (no Playwright, server error).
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
LIVE_BASE = "https://monomint-lab.github.io"
DATA_PATH = os.path.join(ROOT, "flagship-games.json")
EXPECT_IDS = ("orbit-merge", "queenraged", "pushover")
VIEWPORTS = ((390, 844), (320, 640), (1280, 900))
MOBILE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
             "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
LIB_DIRS = (
    "/workspace/.libs/usr/lib/x86_64-linux-gnu",
    "/workspace/tmp/libfix/root/usr/lib/x86_64-linux-gnu",
)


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
    req = urllib.request.Request(url, headers={"User-Agent": "MonoMint-QA/1.0 (+tools/qa_flagship.py)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, ""
    except urllib.error.HTTPError as e:
        return e.code, str(e)
    except Exception as e:
        return None, str(e)


def load_games():
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


def static_checks(failures, detail):
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    phone = open(os.path.join(ROOT, "phone", "index.html"), encoding="utf-8").read()
    sw = open(os.path.join(ROOT, "sw.js"), encoding="utf-8").read()

    try:
        data = load_games()
    except Exception as e:
        failures.append("flagship-games.json unreadable: %s" % e)
        return []

    games = data.get("games")
    if not isinstance(games, list):
        failures.append("flagship-games.json has no games[]")
        return []
    if len(games) != 3:
        failures.append("flagship-games.json has %d games, expected 3" % len(games))

    ids, ranks = [], []
    for g in games:
        gid = g.get("id")
        label = gid or "?"
        for key in ("id", "rank", "status", "nameKo", "nameEn", "tagline", "url", "tags"):
            if key not in g:
                failures.append("%s: missing field %s" % (label, key))
        if not isinstance(gid, str) or not re.match(r"^[a-z0-9][a-z0-9-]*$", gid or ""):
            failures.append("%r: id is not a slug" % gid)
        ids.append(gid)
        ranks.append(g.get("rank"))
        if g.get("status") not in ("live", "coming_soon"):
            failures.append("%s: status %r is not live | coming_soon" % (label, g.get("status")))
        for k in ("nameKo", "nameEn"):
            if not isinstance(g.get(k), str) or not g.get(k).strip():
                failures.append("%s: %s is empty" % (label, k))
        tg = g.get("tagline")
        if not isinstance(tg, dict) or not str(tg.get("ko", "")).strip() or not str(tg.get("en", "")).strip():
            failures.append("%s: tagline needs non-empty ko and en" % label)
        tags = g.get("tags")
        if not isinstance(tags, dict):
            failures.append("%s: tags needs ko[] and en[]" % label)
        else:
            for lang in ("ko", "en"):
                arr = tags.get(lang)
                if not isinstance(arr, list) or not arr or not all(isinstance(x, str) and x.strip() for x in arr):
                    failures.append("%s: tags.%s must be a non-empty list of strings" % (label, lang))
        url = g.get("url")
        if g.get("status") == "live":
            if not isinstance(url, str) or not (url.startswith("/") or url.startswith("https://")):
                failures.append("%s: a live game needs a /path or https:// url" % label)
            else:
                code, err = http_status(LIVE_BASE + url if url.startswith("/") else url)
                detail.setdefault("http", []).append({"url": url, "status": code})
                if code != 200:
                    failures.append("%s: live url %s -> %s %s" % (label, url, code or "no response", (err or "")[:80]))
        elif g.get("status") == "coming_soon":
            if str(url or "").strip():
                failures.append("%s: coming_soon must not carry a url yet (got %r)" % (label, url))
    if len(set(ids)) != len(ids):
        failures.append("flagship-games.json has duplicate ids: %r" % ids)
    if sorted(x for x in ranks if isinstance(x, int)) != [1, 2, 3]:
        failures.append("flagship-games.json ranks must be 1, 2, 3 (got %r)" % ranks)
    for want in EXPECT_IDS:
        if want not in ids:
            failures.append("flagship-games.json is missing game id %s" % want)

    # Hub wiring + meta copy
    if 'id="flagshipGrid"' not in html:
        failures.append("index.html is missing #flagshipGrid")
    if 'src="/assets/flagship.js?v=' not in html:
        failures.append("index.html does not load /assets/flagship.js")
    if 'data-share-page="hub"' not in html:
        failures.append("index.html is missing the share button")
    meta = re.search(r'<meta name="description" content="([^"]+)"', html)
    og = re.search(r'<meta property="og:description" content="([^"]+)"', html)
    tw = re.search(r'<meta name="twitter:description" content="([^"]+)"', html)
    ogt = re.search(r'<meta property="og:title" content="([^"]+)"', html)
    for pos, rx in (("meta description", meta), ("og:description", og), ("twitter:description", tw), ("og:title", ogt)):
        text = rx.group(1) if rx else ""
        for g in games:
            if g.get("nameKo") and g["nameKo"] not in text:
                failures.append("index.html %s does not name %s" % (pos, g["nameKo"]))
    en_title = re.search(r"var EN_TITLE = '([^']+)'", html)
    en_desc = re.search(r"var EN_DESC = '([^']+)'", html)
    for pos, rx in (("EN_TITLE", en_title), ("EN_DESC", en_desc)):
        text = (rx.group(1) if rx else "").replace("\\u2014", "—")
        for g in games:
            if g.get("nameEn") and g["nameEn"] not in text:
                failures.append("index.html %s does not name %s" % (pos, g["nameEn"]))

    # Phone wiring + meta copy + retained home-screen guide
    if 'id="flagshipList"' not in phone:
        failures.append("phone/index.html is missing #flagshipList")
    if 'src="/assets/flagship.js?v=' not in phone:
        failures.append("phone/index.html does not load /assets/flagship.js")
    if 'data-share-page="phone"' not in phone:
        failures.append("phone/index.html is missing the share button")
    if "G-SLP33NQ8TS" not in phone:
        failures.append("phone/index.html has no GA4 G-SLP33NQ8TS (select_app would be lost)")
    pmeta = re.search(r'<meta name="description" content="([^"]+)"', phone)
    pog = re.search(r'<meta property="og:description" content="([^"]+)"', phone)
    ptw = re.search(r'<meta name="twitter:description" content="([^"]+)"', phone)
    pot = re.search(r'<meta property="og:title" content="([^"]+)"', phone)
    for pos, rx in (("meta description", pmeta), ("og:description", pog), ("twitter:description", ptw), ("og:title", pot)):
        text = rx.group(1) if rx else ""
        for g in games:
            if g.get("nameKo") and g["nameKo"] not in text:
                failures.append("phone/index.html %s does not name %s" % (pos, g["nameKo"]))
    if "홈 화면에 추가" not in phone or "안드로이드" not in phone or "아이폰" not in phone:
        failures.append("phone/index.html lost the home-screen guide")

    # One JS file, one cache version, precached by the service worker
    m_hub = re.search(r'<script src="/assets/hub\.js\?v=([\d.]+)"', html)
    m_flag = re.search(r'<script src="/assets/flagship\.js\?v=([\d.]+)"', html)
    m_phone = re.search(r'<script src="/assets/flagship\.js\?v=([\d.]+)"', phone)
    sw_ver = re.search(r"var VERSION = '([\d.]+)'", sw)
    if not m_hub or not sw_ver or m_hub.group(1) != sw_ver.group(1):
        failures.append("index.html hub.js ?v does not match sw.js VERSION")
    if not m_flag or not m_phone or m_flag.group(1) != m_phone.group(1):
        failures.append("hub and phone load different flagship.js versions")
    elif ("'/assets/flagship.js?v=%s'" % m_flag.group(1)) not in sw:
        failures.append("sw.js SHELL does not precache flagship.js?v=%s" % m_flag.group(1))
    if "'/flagship-games.json'" not in sw:
        failures.append("sw.js does not cache /flagship-games.json")
    return games


JS_ITEMS = r"""
(sel) => {
  const root = document.querySelector(sel);
  if (!root) return null;
  const sec = root.closest('section') || root;
  const items = Array.from(root.querySelectorAll('[data-game]')).map(el => {
    const a = el.tagName === 'A';
    const btn = el.tagName === 'BUTTON' ? el : el.querySelector('button');
    const badge = el.querySelector('.fs-badge, .state');
    return {
      tag: el.tagName, game: el.getAttribute('data-game'), status: el.getAttribute('data-status'),
      href: a ? el.getAttribute('href') : null,
      ariaDisabled: el.getAttribute('aria-disabled'),
      btnDisabled: btn ? !!btn.disabled : null,
      btnAriaDisabled: btn ? btn.getAttribute('aria-disabled') : null,
      btnText: btn ? btn.innerText.trim() : '',
      anchorCount: el.querySelectorAll('a[href]').length,
      badgeText: badge ? badge.innerText.trim() : '',
      badgeHasSvg: !!(badge && badge.querySelector('svg')),
      hasIcon: !!el.querySelector('.fs-icon svg, .icon svg'),
      name: ((el.querySelector('.fs-name, .name') || {}).innerText || '').trim(),
      tagline: ((el.querySelector('.fs-tagline, .tagline') || {}).innerText || '').trim(),
      text: (el.innerText || '').replace(/\s+/g, ' ').trim(),
      box: { w: Math.round(el.getBoundingClientRect().width), h: Math.round(el.getBoundingClientRect().height) }
    };
  });
  const small = Array.from(sec.querySelectorAll('a[href], button')).filter(el => el.getClientRects().length)
    .map(el => {
      const r = el.getBoundingClientRect();
      return (r.height < 44 || r.width < 44)
        ? { tag: el.tagName, cls: String(el.className), h: Math.round(r.height), w: Math.round(r.width),
            text: (el.innerText || '').trim().slice(0, 24) } : null;
    }).filter(Boolean);
  return {
    items: items, small: small, busy: root.getAttribute('aria-busy'),
    scroll: [document.documentElement.scrollWidth, window.innerWidth],
    anchors: Array.from(sec.querySelectorAll('a[href]')).map(a => a.getAttribute('href'))
  };
}
"""

JS_CONTRAST = r"""
(sel) => {
  function parse(c) {
    const m = String(c || '').match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(',').map(s => parseFloat(s));
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  }
  function lum(c) {
    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  }
  function ratio(a, b) {
    const la = lum(a), lb = lum(b), hi = Math.max(la, lb), lo = Math.min(la, lb);
    return (hi + 0.05) / (lo + 0.05);
  }
  function bgOf(el) {
    const layers = [];
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const c = parse(getComputedStyle(cur).backgroundColor);
      if (c && c.a > 0) layers.push(c);
      if (c && c.a === 1) break;
      cur = cur.parentElement;
    }
    let out = { r: 255, g: 255, b: 255 };
    for (let i = layers.length - 1; i >= 0; i--) {
      const c = layers[i];
      out = { r: c.r * c.a + out.r * (1 - c.a), g: c.g * c.a + out.g * (1 - c.a), b: c.b * c.a + out.b * (1 - c.a) };
    }
    return out;
  }
  const root = document.querySelector(sel);
  if (!root) return [];
  const map = [
    ['.fs-name', 4.5], ['.fs-sub', 4.5], ['.fs-tagline', 4.5], ['.fs-tags li', 4.5],
    ['.fs-rank', 4.5], ['.fs-badge', 4.5], ['.fs-cta', 4.5],
    ['.name', 4.5], ['.tagline', 4.5], ['.state', 4.5], ['.icon', 3.0]
  ];
  const out = [];
  for (const [s, need] of map) {
    for (const el of root.querySelectorAll(s)) {
      if (!el.getClientRects().length) continue;
      const fg = parse(getComputedStyle(el).color);
      if (!fg) continue;
      const bg = bgOf(el);
      const f = { r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a) };
      const r = ratio(f, bg);
      out.push({ sel: s, text: (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 24),
                 ratio: Math.round(r * 100) / 100, need: need });
    }
  }
  return out;
}
"""

JS_GA = r"""
(sel) => {
  window.__ev = [];
  window.gtag = function () { window.__ev.push(Array.prototype.slice.call(arguments)); };
  document.addEventListener('click', function stop(e) {
    e.preventDefault();
    document.removeEventListener('click', stop, false);
  }, false);
  const live = document.querySelector(sel + ' a[data-game]');
  if (live) live.click();
  const soon = document.querySelector(sel + ' [data-status="coming_soon"]');
  if (soon) {
    const b = soon.querySelector('button');
    if (b) b.click(); else soon.click();
  }
  return { ev: window.__ev, path: location.pathname };
}
"""

JS_SHARE = r"""
() => {
  window.__ev = [];
  window.gtag = function () { window.__ev.push(Array.prototype.slice.call(arguments)); };
  const btn = document.querySelector('[data-share-page]');
  if (btn) btn.click();
  return { ev: window.__ev };
}
"""

STUB_SHARE = r"""
try {
  Object.defineProperty(navigator, 'share', {
    value: function (data) { window.__shared = data; return Promise.resolve(); },
    configurable: true
  });
} catch (e) {}
"""


def start_local_server():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d/" % srv.server_address[1]


def wait_items(page, sel):
    page.wait_for_function(
        "(sel) => document.querySelectorAll(sel + ' [data-game]').length > 0", arg=sel, timeout=15000)


def open_ctx(browser, base, path, w, h, query="", reduced=False, init_js=None):
    ctx = browser.new_context(
        viewport={"width": w, "height": h}, locale="ko-KR",
        user_agent=None if w > 400 else MOBILE_UA,
        reduced_motion="reduce" if reduced else "no-preference",
        service_workers="block")
    if init_js:
        ctx.add_init_script(init_js)
    ctx.route(re.compile(r".*/Monomint\.[^/]+/.*"),
              lambda r: r.fulfill(status=200, content_type="text/html", body="<!doctype html><title>stub</title>"))
    page = ctx.new_page()
    errors = []
    page.on("console", lambda m: errors.append(m.text[:160]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)[:160]))
    page.goto(base + path + query, wait_until="load", timeout=45000)
    return ctx, page, errors


def check_items(items, games, failures, where, lang="ko"):
    by_id = dict((it["game"], it) for it in items)
    if len(items) != len(games):
        failures.append("%s shows %d flagship items, expected %d" % (where, len(items), len(games)))
    live_urls = set()
    for g in games:
        it = by_id.get(g["id"])
        if not it:
            failures.append("%s: game %s is not rendered" % (where, g["id"]))
            continue
        name = g["nameKo"] if lang == "ko" else g["nameEn"]
        tagline = g["tagline"][lang]
        if name not in it["text"]:
            failures.append("%s/%s: name %r missing from card text" % (where, g["id"], name))
        if tagline not in it["text"]:
            failures.append("%s/%s: tagline %r missing from card text" % (where, g["id"], tagline))
        if not it["hasIcon"]:
            failures.append("%s/%s: game icon missing" % (where, g["id"]))
        if g["status"] == "live" and g.get("url"):
            live_urls.add(g["url"])
            if it["tag"] != "A" or it["href"] != g["url"]:
                failures.append("%s/%s: live game should be <a href=%r>, got %s %r"
                                % (where, g["id"], g["url"], it["tag"], it["href"]))
            if it["ariaDisabled"] == "true":
                failures.append("%s/%s: live game is marked aria-disabled" % (where, g["id"]))
            if it["box"]["h"] < 44:
                failures.append("%s/%s: live card is only %dpx tall" % (where, g["id"], it["box"]["h"]))
        else:
            if it["tag"] == "A" or it["href"] or it["anchorCount"] != 0:
                failures.append("%s/%s: coming_soon must have no link (tag=%s href=%r anchors=%d)"
                                % (where, g["id"], it["tag"], it["href"], it["anchorCount"]))
            if it["ariaDisabled"] != "true":
                failures.append("%s/%s: coming_soon is missing aria-disabled=\"true\"" % (where, g["id"]))
            if it["btnDisabled"] is not True or it["btnAriaDisabled"] != "true":
                failures.append("%s/%s: coming_soon needs a disabled button with aria-disabled (disabled=%r aria=%r)"
                                % (where, g["id"], it["btnDisabled"], it["btnAriaDisabled"]))
            if it["btnText"] and len(it["btnText"]) < 2:
                failures.append("%s/%s: coming_soon button has no text" % (where, g["id"]))
            if not it["badgeHasSvg"]:
                failures.append("%s/%s: coming_soon badge has no icon (state must not be colour alone)" % (where, g["id"]))
            soon_word = "준비중" if lang == "ko" else "Coming soon"
            if soon_word not in it["text"]:
                failures.append("%s/%s: coming_soon text does not say %r" % (where, g["id"], soon_word))



def browser_checks(base, games, failures, warnings, detail):
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        raise ObservationError("playwright not importable: %s" % e)
    pw = sync_playwright().start()
    try:
        browser = pw.chromium.launch(args=["--no-sandbox"])

        # 1. Hub + phone at 390 / 320 / 1280: render, states, taps, overflow, contrast
        for path, sel, name in (("/", "#flagshipGrid", "hub"), ("/phone/", "#flagshipList", "phone")):
            for w, h in VIEWPORTS:
                if name == "phone" and w == 1280:
                    continue  # phone page is a phone screen; 390/320 are the contract
                ctx, page, errors = open_ctx(browser, base, path, w, h)
                wait_items(page, sel)
                st = page.evaluate(JS_ITEMS, sel)
                key = "%s-%d" % (name, w)
                detail.setdefault("views", {})[key] = {"items": len(st["items"]), "scroll": st["scroll"],
                                                       "small": st["small"]}
                check_items(st["items"], games, failures, key)
                if st["busy"] != "false":
                    failures.append("%s: aria-busy is still %r after render" % (key, st["busy"]))
                if st["scroll"][0] > st["scroll"][1] + 1:
                    failures.append("%s: horizontal overflow %d > %d" % (key, st["scroll"][0], st["scroll"][1]))
                for s in st["small"]:
                    failures.append("%s: touch target below 44px: %s %dx%d %r" % (key, s["tag"], s["w"], s["h"], s["text"]))
                live_urls = set(g["url"] for g in games if g["status"] == "live" and g.get("url"))
                # #flagship is the flagship cards only. The hub's toolbox / all-tools CTA
                # row (.hero-more) is a sibling right below the section, so any anchor
                # other than a live flagship game here is a stray link.
                for href in st["anchors"]:
                    if href not in live_urls:
                        failures.append("%s: unexpected anchor href %r in flagship section" % (key, href))
                contrast = page.evaluate(JS_CONTRAST, sel)
                low = [c for c in contrast if c["ratio"] < c["need"]]
                detail["views"][key]["contrast_min"] = min([c["ratio"] for c in contrast] or [0])
                if low:
                    for c in low[:4]:
                        failures.append("%s: contrast %.2f < %.1f on %s %r" % (key, c["ratio"], c["need"], c["sel"], c["text"]))
                if errors:
                    failures.append("%s console errors: %s" % (key, " | ".join(errors[:3])))
                ctx.close()

        # 2. English mode + live language switch repaint on the hub
        ctx, page, errors = open_ctx(browser, base, "/", 390, 844, query="?lang=en")
        wait_items(page, "#flagshipGrid")
        st = page.evaluate(JS_ITEMS, "#flagshipGrid")
        check_items(st["items"], games, failures, "hub-390-en", lang="en")
        meta_en = page.evaluate("() => (document.querySelector('meta[name=\"description\"]') || {}).content || ''")
        for g in games:
            if g["nameEn"] not in meta_en:
                failures.append("hub EN meta description does not name %s" % g["nameEn"])
        page.click('[data-setlang="ko"]')
        page.wait_for_timeout(350)
        st2 = page.evaluate(JS_ITEMS, "#flagshipGrid")
        check_items(st2["items"], games, failures, "hub-390-ko-after-switch", lang="ko")
        if errors:
            failures.append("hub EN console errors: %s" % " | ".join(errors[:3]))
        ctx.close()

        # 3. GA4: live click sends select_app {app, source}; coming_soon sends nothing
        for path, sel, surface in (("/", "#flagshipGrid", "hub"), ("/phone/", "#flagshipList", "phone")):
            ctx, page, errors = open_ctx(browser, base, path, 390, 844)
            wait_items(page, sel)
            res = page.evaluate(JS_GA, sel)
            ev = res["ev"]
            sel_events = [e for e in ev if len(e) >= 3 and e[0] == "event" and e[1] == "select_app"]
            live_games = [g for g in games if g["status"] == "live" and g.get("url")]
            if len(sel_events) != 1:
                failures.append("%s: expected 1 select_app event, got %d (%r)" % (surface, len(sel_events), ev))
            elif live_games:
                params = sel_events[0][2] or {}
                if params.get("app") != live_games[0]["id"] or params.get("source") != surface:
                    failures.append("%s: select_app params are %r, expected app=%s source=%s"
                                    % (surface, params, live_games[0]["id"], surface))
            if errors:
                failures.append("%s GA console errors: %s" % (surface, " | ".join(errors[:3])))
            ctx.close()

        # 4. Share button: uses navigator.share when present, sends share_result, no personal data
        for path, surface in (("/", "hub"), ("/phone/", "phone")):
            ctx, page, errors = open_ctx(browser, base, path, 390, 844, init_js=STUB_SHARE)
            wait_items(page, "#flagshipGrid" if surface == "hub" else "#flagshipList")
            page.evaluate(JS_SHARE)
            page.wait_for_timeout(200)
            res = page.evaluate("() => ({ ev: window.__ev, shared: window.__shared || null })")
            ev = res["ev"]
            shares = [e for e in ev if len(e) >= 3 and e[0] == "event" and e[1] == "share_result"]
            if not res["shared"] or not str(res["shared"].get("url", "")).endswith("/phone/" if surface == "phone" else "/"):
                failures.append("%s: share button did not open share with the clean page url (%r)" % (surface, res["shared"]))
            if len(shares) != 1 or (shares[0][2] or {}).get("source") != surface:
                failures.append("%s: share_result event is %r" % (surface, shares))
            elif set((shares[0][2] or {}).keys()) - {"app", "source"}:
                failures.append("%s: share_result carries extra params %r" % (surface, shares[0][2]))
            if errors:
                failures.append("%s share console errors: %s" % (surface, " | ".join(errors[:3])))
            ctx.close()

        # 5. prefers-reduced-motion: transitions off in both pages
        for path, sel in (("/", "#flagshipGrid"), ("/phone/", "#flagshipList")):
            ctx, page, errors = open_ctx(browser, base, path, 390, 844, reduced=True)
            wait_items(page, sel)
            dur = page.evaluate("(sel) => { const el = document.querySelector(sel + ' [data-game]');"
                                " const cs = getComputedStyle(el);"
                                " return [cs.transitionDuration, cs.animationDuration]; }", sel)
            if any(x.split(",")[0].strip() not in ("0s", "0ms") for x in dur):
                failures.append("%s: reduced-motion still animates (%r)" % (path, dur))
            ctx.close()

        # 6. Single-source proof: feed a changed JSON through a route and watch both pages follow
        #    All three are live now, so the flip goes the other way: a renamed name
        #    must follow and two live games must drop back to coming_soon without a
        #    link (test data only — the real flagship-games.json is untouched).
        changed = json.loads(json.dumps(load_games()))
        for g in changed["games"]:
            if g["id"] == "orbit-merge":
                g["nameKo"], g["nameEn"] = "별수없다 테스트", "Starstuck test"
            if g["id"] == "queenraged":
                g["status"] = "coming_soon"
                g["url"] = ""
            if g["id"] == "pushover":
                g["status"] = "coming_soon"
                g["url"] = ""
        for path, sel in (("/", "#flagshipGrid"), ("/phone/", "#flagshipList")):
            ctx, page, errors = open_ctx(browser, base, path, 390, 844)
            ctx.route("**/flagship-games.json",
                      lambda r: r.fulfill(status=200, content_type="application/json",
                                          body=json.dumps(changed, ensure_ascii=False)))
            page.goto(base + path.lstrip("/"), wait_until="load", timeout=45000)
            wait_items(page, sel)
            st = page.evaluate(JS_ITEMS, sel)
            by = dict((it["game"], it) for it in st["items"])
            if (by.get("orbit-merge") or {}).get("name", "").find("별수없다 테스트") < 0:
                failures.append("data-flip %s: renamed game did not follow the JSON" % path)
            q = by.get("queenraged") or {}
            if q.get("status") != "coming_soon" or q.get("anchorCount") != 0:
                failures.append("data-flip %s: queenraged should become coming_soon (status=%r anchors=%r)"
                                % (path, q.get("status"), q.get("anchorCount")))
            p = by.get("pushover") or {}
            if p.get("status") != "coming_soon" or p.get("anchorCount") != 0:
                failures.append("data-flip %s: pushover should become coming_soon (status=%r anchors=%r)"
                                % (path, p.get("status"), p.get("anchorCount")))
            ctx.close()

        browser.close()
    finally:
        pw.stop()


def live_checks(failures, detail):
    for url in (LIVE_BASE + "/", LIVE_BASE + "/phone/", LIVE_BASE + "/flagship-games.json",
                LIVE_BASE + "/assets/flagship.js"):
        code, err = http_status(url)
        detail.setdefault("http", []).append({"url": url, "status": code})
        if code != 200:
            failures.append("live %s -> %s %s" % (url, code or "no response", (err or "")[:80]))
    for url, needles in ((LIVE_BASE + "/", ('id="flagshipGrid"', "/assets/flagship.js")),
                         (LIVE_BASE + "/phone/", ('id="flagshipList"', "/assets/flagship.js"))):
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    url, headers={"User-Agent": "MonoMint-QA/1.0 (+tools/qa_flagship.py)"}),
                    timeout=20) as r:
                body = r.read().decode("utf-8", "replace")
            for n in needles:
                if n not in body:
                    failures.append("live %s does not contain %s" % (url, n))
        except Exception as e:
            failures.append("live %s could not be read: %s" % (url, str(e)[:80]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    prepare_env()
    started = time.time()
    failures, warnings, detail = [], [], {}
    try:
        games = static_checks(failures, detail)
        if args.live:
            live_checks(failures, detail)
        else:
            srv, base = start_local_server()
            try:
                browser_checks(base, games, failures, warnings, detail)
            finally:
                srv.shutdown()
    except ObservationError as e:
        print("FAIL (observation): %s" % e)
        return 2
    detail["seconds"] = round(time.time() - started, 1)
    if args.json:
        print(json.dumps({"pass": not failures, "failures": failures, "warnings": warnings,
                          "detail": detail}, ensure_ascii=False, indent=2))
    else:
        print("MonoMint flagship 3 QA (%s) — %.1fs" % ("live" if args.live else "local", detail["seconds"]))
        for k, v in (detail.get("views") or {}).items():
            print("  %-10s items=%s scroll=%s contrast_min=%s small=%d"
                  % (k, v.get("items"), v.get("scroll"), v.get("contrast_min"), len(v.get("small") or [])))
        for f in failures:
            print("  P0  %s" % f)
        for w in warnings:
            print("  P1  %s" % w)
        print("RESULT: %s" % ("PASS" if not failures else "FAIL"))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
