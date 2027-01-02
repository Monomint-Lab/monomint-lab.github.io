#!/usr/bin/env python3
"""Hub 2.0 (PWA) checks — manifest, service worker, offline page, apps.json,
search, favourites, recent and install markup on the root hub.

    python3 tools/qa_pwa.py            # local: static checks + Chromium on a local server
    python3 tools/qa_pwa.py --live     # same browser pass against https://monomint-lab.github.io/
    python3 tools/qa_pwa.py --json     # machine-readable result

exit 0 pass · 1 P0 failure · 2 could not observe (no Playwright, server error)
"""
import gzip
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE_BASE = "https://monomint-lab.github.io/"
VIEWPORTS = ((390, 844), (320, 640), (1280, 900))
MOBILE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
             "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
HUB_JS_GZIP_MAX = 25 * 1024
PWA_FILES = ("manifest.webmanifest", "sw.js", "offline.html", "apps.json", "assets/hub.js")


VERBOSE = "--verbose" in sys.argv


def step(msg):
    if VERBOSE:
        print("  .. " + msg, flush=True)


class ObservationError(Exception):
    pass


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def expect_cards():
    """EXPECT_CARDS from tools/qa_root.py, read as text so this file does not import it."""
    src = read("tools/qa_root.py")
    block = re.search(r"EXPECT_CARDS = \((.*?)\n\)", src, re.S).group(1)
    return re.findall(r'\("(No\.\d+)", "([^"]+)"\)', block)


def static_checks(failures, detail):
    html = read("index.html")
    sw = read("sw.js")
    hub = read("assets/hub.js")
    offline = read("offline.html")
    privacy = read("privacy.html")
    sitemap = read("sitemap.xml")

    # manifest
    try:
        man = json.loads(read("manifest.webmanifest"))
    except Exception as e:
        failures.append("manifest.webmanifest is not JSON: %s" % e)
        man = {}
    for k, v in (("start_url", "/"), ("scope", "/"), ("display", "standalone"),
                 ("theme_color", "#060809"), ("background_color", "#060809"), ("short_name", "MonoMint")):
        if man.get(k) != v:
            failures.append("manifest %s is %r, expected %r" % (k, man.get(k), v))
    sizes = dict((i.get("sizes"), i.get("src")) for i in man.get("icons", []))
    for s in ("192x192", "512x512"):
        if not (sizes.get(s) or "").startswith("/Monomint.Web-Arcade/assets/icon-"):
            failures.append("manifest has no %s icon reusing /Monomint.Web-Arcade/assets/icon-*.png" % s)
    if sizes.get("any") != "/favicon.svg":
        failures.append("manifest does not list /favicon.svg")

    # index.html wiring
    if '<link rel="manifest" href="/manifest.webmanifest">' not in html:
        failures.append("index.html does not link the manifest")
    m = re.search(r'<script src="/assets/hub\.js\?v=([\d.]+)" defer></script>', html)
    sw_ver = re.search(r"var VERSION = '([\d.]+)';", sw)
    if not m or not sw_ver:
        failures.append("hub.js script tag or sw.js VERSION missing")
    else:
        detail["version"] = sw_ver.group(1)
        if m.group(1) != sw_ver.group(1):
            failures.append("hub.js ?v=%s does not match sw.js VERSION %s" % (m.group(1), sw_ver.group(1)))
        if "'/assets/hub.js?v=%s'" % sw_ver.group(1) not in sw:
            failures.append("sw.js SHELL does not precache /assets/hub.js?v=%s" % sw_ver.group(1))
    for needle in ('id="hubSearch"', 'data-hubfilter="fav"', 'id="hubCount"', 'aria-live="polite"',
                   'id="mine"', 'id="installBtn"', 'id="iosHint"', 'id="swToast"', 'id="hubEmpty"'):
        if needle not in html:
            failures.append("index.html is missing %s" % needle)

    # apps.json ↔ cards ↔ EXPECT_CARDS
    try:
        apps = json.loads(read("apps.json"))["apps"]
    except Exception as e:
        failures.append("apps.json unreadable: %s" % e)
        apps = []
    slugs = re.findall(r'<article class="card" data-slug="([^"]+)" data-kind="(game|tool)">', html)
    exp = expect_cards()
    detail["apps"] = len(apps)
    if len(apps) != len(exp) or len(slugs) != len(exp):
        failures.append("apps.json has %d apps, index.html %d data-slug cards, qa_root expects %d"
                        % (len(apps), len(slugs), len(exp)))
    kinds = [k for _, k in slugs]
    counts = "게임 %d종과 도구 %d종" % (kinds.count("game"), kinds.count("tool"))
    if counts not in man.get("description", ""):
        failures.append("manifest description does not say %r" % counts)
    for (no, href), a, (slug, kind) in zip(exp, apps, slugs):
        if a.get("no") != no or a.get("legacyUrl") != href:
            failures.append("apps.json %s: no/url %s %s, expected %s %s" % (a.get("slug"), a.get("no"), a.get("legacyUrl"), no, href))
        if a.get("slug") != slug or a.get("kind") != kind:
            failures.append("card %s carries data-slug=%s kind=%s, apps.json says %s %s" % (no, slug, kind, a.get("slug"), a.get("kind")))
        if not a.get("name", {}).get("ko") or not a.get("name", {}).get("en"):
            failures.append("apps.json %s needs name.ko and name.en" % a.get("slug"))

    # service worker safety: only the hub's own paths, only mm-hub-* caches
    for needle, label in (("url.origin !== self.location.origin", "same-origin guard"),
                          ("k.indexOf('mm-hub-') === 0", "deletes only mm-hub-* caches"),
                          ("caches.match('/offline.html')", "offline fallback"),
                          ("SKIP_WAITING", "update hand-off")):
        if needle not in sw:
            failures.append("sw.js: %s missing" % label)
    if re.search(r"HUB_(EXACT|PREFIX)[^;]*'/Monomint", sw):
        failures.append("sw.js claims a /Monomint.* path — other sites must stay untouched")
    shell = re.search(r"var SHELL = \[(.*?)\];", sw, re.S)
    for u in re.findall(r"'([^']+)'", shell.group(1) if shell else ""):
        path = u.split("?")[0].lstrip("/") or "index.html"
        if not os.path.exists(os.path.join(ROOT, path)):
            failures.append("sw.js precaches %s, which is not in the repository" % u)

    # offline page + legal
    for needle, label in (('content="noindex, follow"', "noindex"), ("G-SLP33NQ8TS", "GA4"),
                          ('name="google-adsense-account"', "AdSense meta"), ('data-setlang="en"', "EN switch")):
        if needle not in offline:
            failures.append("offline.html: %s missing" % label)
    if "offline.html" in sitemap:
        failures.append("offline.html must not be in sitemap.xml")
    for key in ("monomint.favs.v1", "monomint.recent.v1"):
        if key not in hub:
            failures.append("hub.js does not use %s" % key)
        if key not in privacy:
            failures.append("privacy.html does not disclose %s" % key)

    # a stray "*/" inside a comment once stopped the worker from installing at all
    import shutil
    import subprocess
    if shutil.which("node"):
        for f in ("sw.js", "assets/hub.js"):
            r = subprocess.run(["node", "--check", os.path.join(ROOT, f)], capture_output=True, text=True)
            if r.returncode != 0:
                failures.append("%s does not parse: %s" % (f, (r.stderr.strip().splitlines() or [""])[-1][:120]))

    gz = len(gzip.compress(hub.encode("utf-8")))
    detail["hub_js_gzip"] = gz
    if gz > HUB_JS_GZIP_MAX:
        failures.append("assets/hub.js is %d bytes gzip, budget %d" % (gz, HUB_JS_GZIP_MAX))


def start_local_server():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=ROOT, **k)

        def log_message(self, fmt, *args):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d/" % srv.server_address[1]


JS_STATE = r"""
() => {
  const vis = (el) => !!el && !el.hidden && el.getClientRects().length > 0;
  const cards = Array.from(document.querySelectorAll('#tools article.card'));
  const favs = Array.from(document.querySelectorAll('button.fav'));
  const small = Array.from(document.querySelectorAll('button.fav, .fchip, .mine-link, .mine-clear, #installBtn'))
    .filter(vis).map(b => b.getBoundingClientRect()).filter(r => r.height < 44 || r.width < 44).length;
  return {
    lang: document.documentElement.lang,
    shown: cards.filter(vis).map(c => c.getAttribute('data-slug')),
    cards: cards.length, stars: favs.length, small: small,
    count: (document.getElementById('hubCount') || {}).textContent || '',
    ph: (document.getElementById('hubSearch') || {}).placeholder || '',
    starLabel: favs.length ? favs[0].getAttribute('aria-label') : '',
    mine: vis(document.getElementById('mine')),
    favList: Array.from(document.querySelectorAll('#favList a')).map(a => a.getAttribute('data-slug')),
    recentList: Array.from(document.querySelectorAll('#recentList a')).map(a => a.getAttribute('data-slug')),
    groups: Array.from(document.querySelectorAll('#tools .group-head')).filter(vis).length,
    empty: vis(document.getElementById('hubEmpty')),
    focused: document.activeElement ? document.activeElement.id : '',
    scroll: [document.documentElement.scrollWidth, window.innerWidth],
    install: vis(document.getElementById('installBtn'))
  };
}
"""


def browser_checks(base, failures, warnings, detail, go_offline=None):
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        raise ObservationError("playwright not importable: %s" % e)
    pw = sync_playwright().start()
    try:
        browser = pw.chromium.launch(args=["--no-sandbox"])

        def fresh(w, h, locale="ko-KR"):
            ctx = browser.new_context(viewport={"width": w, "height": h}, locale=locale,
                                      user_agent=None if w > 400 else MOBILE_UA,
                                      service_workers="allow")
            # card links lead to the other five sites; answer them locally so a click stays cheap
            ctx.route(re.compile(r".*/Monomint\.[^/]+/.*"),
                      lambda r: r.fulfill(status=200, content_type="text/html", body="<!doctype html><title>stub</title>"))
            page = ctx.new_page()
            errors = []
            page.on("console", lambda m: errors.append(m.text[:160]) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)[:160]))
            return ctx, page, errors

        # 1. six views: KO/EN × 390/320/1280
        for w, h in VIEWPORTS:
            for lang in ("ko", "en"):
                ctx, page, errors = fresh(w, h)
                page.goto(base + "?lang=" + lang, wait_until="load", timeout=45000)
                page.wait_for_timeout(500)
                st = page.evaluate(JS_STATE)
                key = "%d%s" % (w, lang)
                step("view " + key)
                detail.setdefault("views", {})[key] = {"shown": len(st["shown"]), "errors": errors,
                                                       "scroll": st["scroll"], "count": st["count"]}
                if st["cards"] != 19 or len(st["shown"]) != 19 or st["stars"] != 19:
                    failures.append("%s: cards %d shown %d stars %d, expected 19/19/19"
                                    % (key, st["cards"], len(st["shown"]), st["stars"]))
                if st["scroll"][0] > st["scroll"][1] + 1:
                    failures.append("%s: horizontal scroll %d > %d" % (key, st["scroll"][0], st["scroll"][1]))
                if st["small"]:
                    failures.append("%s: %d hub 2.0 controls below 44px" % (key, st["small"]))
                if lang == "en" and (not st["ph"].startswith("Search") or not st["starLabel"].startswith("Add to")):
                    failures.append("%s: search/star labels not English: %r %r" % (key, st["ph"], st["starLabel"]))
                if lang == "ko" and (not st["ph"].startswith("도구") or not st["starLabel"].startswith("즐겨찾기")):
                    failures.append("%s: search/star labels not Korean: %r %r" % (key, st["ph"], st["starLabel"]))
                if w < 400 and not st["install"]:
                    failures.append("%s: iPhone browser does not show the home-screen button" % key)
                if errors:
                    failures.append("%s console errors: %s" % (key, " | ".join(errors[:3])))
                ctx.close()

        step("session")
        # 2. search, filters, favourites, recent, offline — one 390px Korean session
        ctx, page, errors = fresh(390, 844)
        page.goto(base, wait_until="load", timeout=45000)
        page.wait_for_timeout(500)
        page.keyboard.press("/")
        st = page.evaluate(JS_STATE)
        if st["focused"] != "hubSearch":
            failures.append("'/' does not focus the search box (focus on %r)" % st["focused"])
        page.fill("#hubSearch", "퇴직금")
        st = page.evaluate(JS_STATE)
        if st["shown"] != ["10-severance-leave"] or "19" not in st["count"] or st["groups"] != 1:
            failures.append("search 퇴직금 shows %r, count %r, groups %d" % (st["shown"], st["count"], st["groups"]))
        page.fill("#hubSearch", "puzzle")
        page.wait_for_timeout(300)  # apps.json tags arrive after the first paint
        st = page.evaluate(JS_STATE)
        if "01-orbit-merge" not in st["shown"]:
            failures.append("search 'puzzle' misses Orbit Merge: %r" % st["shown"])
        page.fill("#hubSearch", "zzzz-nothing")
        st = page.evaluate(JS_STATE)
        if st["shown"] or not st["empty"]:
            failures.append("a search with no match shows %r and empty=%s" % (st["shown"], st["empty"]))
        page.press("#hubSearch", "Escape")
        st = page.evaluate(JS_STATE)
        if len(st["shown"]) != 19 or st["empty"]:
            failures.append("Esc does not bring back all nineteen cards (%d)" % len(st["shown"]))
        page.click('[data-hubfilter="game"]')
        n_game = len(page.evaluate(JS_STATE)["shown"])
        page.click('[data-hubfilter="tool"]')
        n_tool = len(page.evaluate(JS_STATE)["shown"])
        if (n_game, n_tool) != (12, 7):
            failures.append("filters show games %d / tools %d, expected 12 / 7" % (n_game, n_tool))
        page.click('[data-hubfilter="all"]')

        page.click('article[data-slug="02-salary-2027"] button.fav')
        page.click('article[data-slug="01-orbit-merge"] button.fav')
        page.click('article[data-slug="10-severance-leave"] a.chip--open')
        page.wait_for_load_state("load")
        page.goto(base, wait_until="load", timeout=45000)
        page.wait_for_timeout(400)
        st = page.evaluate(JS_STATE)
        detail["mine"] = {"favs": st["favList"], "recent": st["recentList"]}
        if st["favList"] != ["02-salary-2027", "01-orbit-merge"] or not st["mine"]:
            failures.append("favourites after reload: %r (mine shown %s)" % (st["favList"], st["mine"]))
        if st["recentList"][:1] != ["10-severance-leave"]:
            failures.append("recent after opening a card: %r" % st["recentList"])
        page.click('[data-hubfilter="fav"]')
        st = page.evaluate(JS_STATE)
        if sorted(st["shown"]) != ["01-orbit-merge", "02-salary-2027"]:
            failures.append("favourites filter shows %r" % st["shown"])
        page.click('[data-hubfilter="all"]')
        page.click("#recentClear")
        if page.evaluate(JS_STATE)["recentList"]:
            failures.append("'지우기' does not empty the recent list")

        # offline: the hub, a page opened before, and the offline page for a new one
        if base.startswith("http://127.0.0.1") or base.startswith("https://"):
            ready = page.evaluate("() => navigator.serviceWorker ? Promise.race([navigator.serviceWorker.ready.then(() => true),"
                                  " new Promise(r => setTimeout(() => r(false), 10000))]) : false")
            if not ready:
                failures.append("service worker did not become ready")
            page.goto(base + "blog/", wait_until="load", timeout=45000)
            page.goto(base, wait_until="load", timeout=45000)
            page.wait_for_timeout(600)
            controlled = page.evaluate("() => !!navigator.serviceWorker.controller")
            step("offline")
            # Playwright's set_offline does not reach a service worker's own fetches, so
            # locally the server itself goes away: every request then really fails.
            online_errors = len(errors)
            if go_offline:
                go_offline()
            ctx.set_offline(True)
            res = {}
            for path, key in (("", "hub"), ("blog/", "blog"), ("blog/never-opened-page/", "new")):
                try:
                    page.goto(base + path, wait_until="load", timeout=15000)
                    res[key] = page.evaluate("() => (document.querySelector('h1') || {}).textContent || ''")
                except Exception as e:
                    res[key] = "ERR " + str(e)[:80]
            ctx.set_offline(False)
            # GA4/AdSense and the dead server fail while offline; that is expected noise
            offline_noise = errors[online_errors:]
            del errors[online_errors:]
            if offline_noise:
                warnings.append("offline phase: %d expected network errors (GA4/AdSense)" % len(offline_noise))
            detail["offline"] = dict(res, controlled=controlled)
            if not controlled:
                failures.append("the hub is not controlled by its service worker after a reload")
            if "매일의 도구함" not in res.get("hub", ""):
                failures.append("offline hub did not open: %r" % res.get("hub"))
            if not res.get("blog") or res["blog"].startswith("ERR") or "인터넷 연결" in res["blog"]:
                failures.append("offline /blog/ (opened before) did not open: %r" % res.get("blog"))
            if go_offline is None and res.get("new", "").strip() == "404":
                # GitHub Pages' own 404 came back: the worker still had a network (see above),
                # so the fallback was not exercised here — the local run covers it.
                warnings.append("live: offline fallback not verifiable (service worker still online) — run locally")
            elif "인터넷 연결이 끊겼어요" not in res.get("new", ""):
                failures.append("offline unknown page did not fall back to offline.html: %r" % res.get("new"))
        if errors:
            failures.append("session console errors: %s" % " | ".join(errors[:3]))
        ctx.close()
        browser.close()
    finally:
        pw.stop()


def http_ok(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MonoMint-QA/1.0 (+tools/qa_pwa.py)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except Exception as e:
        return getattr(e, "code", None) or 0


def main():
    live = "--live" in sys.argv
    as_json = "--json" in sys.argv
    failures, warnings, detail = [], [], {}
    static_checks(failures, detail)
    srv = None
    code = 0
    try:
        if live:
            base = LIVE_BASE
            for f in PWA_FILES:
                s = http_ok(base + f)
                if s != 200:
                    failures.append("live %s -> %s" % (f, s))
        else:
            srv, base = start_local_server()
        browser_checks(base, failures, warnings, detail,
                       go_offline=(lambda: (srv.shutdown(), srv.server_close())) if srv else None)
        srv = None
    except ObservationError as e:
        failures.append("observation: %s" % e)
        code = 2
    finally:
        if srv:
            srv.shutdown()
    if failures and code == 0:
        code = 1
    if as_json:
        print(json.dumps({"failures": failures, "warnings": warnings, "detail": detail}, ensure_ascii=False, indent=2))
    else:
        print("qa_pwa (%s)" % ("live" if live else "local"))
        print("  hub.js gzip: %s bytes · apps: %s · sw version: %s"
              % (detail.get("hub_js_gzip"), detail.get("apps"), detail.get("version")))
        if detail.get("offline"):
            print("  offline: %s" % detail["offline"])
        for f in failures:
            print("  P0  " + f)
        for w in warnings:
            print("  P1  " + w)
        print("RESULT: %s" % ("PASS" if code == 0 else "FAIL"))
    return code


if __name__ == "__main__":
    sys.exit(main())
