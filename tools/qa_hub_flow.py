#!/usr/bin/env python3
"""Hub flow check (1223-6, 여왕2): the soft-card hub in light and dark, Korean and
English, at 320 / 390 / 1280, plus the three flagship challenge links on the
live arcade.

    python3 tools/qa_hub_flow.py          # hub from a local server, games live
    python3 tools/qa_hub_flow.py --live   # hub and games both from production

Hub (FAIL): one main action only (exactly one .is-primary card, no solid button),
three live flagship links matching flagship-games.json, no old names or
"coming soon" text, no sideways scroll, no console errors, taps >= 44px and text
contrast >= 4.5:1 inside the header, hero, flagship section and the hero CTA row
(.hero-more, which sits outside #flagship so that section holds only game links),
and the page really is light or dark as the device asks.

Round trip (1223-15): at 320 and 390px, one tap on each flagship card of the hub
and of /phone/ must land on that game (FAIL); the game's first screen is then
measured (reach time, console errors, sideways scroll, main control fully on
screen). The share link each game builds (01 ?mode=daily&t=, 19 and 20 ?d=&t=)
is opened by a first-time friend at the same width, in Korean and at 390px also
in English: the friend's number must show (별수없다's daily link draws it on the
board and says it in its live region), with the main control on screen.
Everything after the tap is WARN only, because the games live in another
repository.
"""
import argparse
import datetime
import functools
import json
import os
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE_BASE = "https://monomint-lab.github.io/"
VIEWS = ((320, 640), (390, 844), (1280, 900))
OLD_NAMES = ("Orbit Merge", "ORBIT MERGE", "Queens", "밀치기", "준비중", "준비 중", "Coming soon")

JS_HUB = r"""
() => {
  const vis = el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const lum = c => { const m = c.match(/[\d.]+/g); if (!m) return null; const a = m.length > 3 ? +m[3] : 1;
    const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
    return {L: .2126 * f(+m[0]) + .7152 * f(+m[1]) + .0722 * f(+m[2]), a: a}; };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const b = lum(getComputedStyle(e).backgroundColor);
      if (b && b.a > .5) return b.L; } return lum(getComputedStyle(document.body).backgroundColor).L; };
  const ratio = (a, b) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
  const scope = Array.from(document.querySelectorAll('header.top, .hero, #flagship, .hero-more'));
  const taps = [], low = [];
  scope.forEach(root => root.querySelectorAll('a, button').forEach(el => {
    if (!vis(el)) return; const r = el.getBoundingClientRect();
    if (r.width < 44 || r.height < 44) taps.push((el.id || el.className || el.tagName) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }));
  scope.forEach(root => root.querySelectorAll('*').forEach(el => {
    if (!vis(el)) return;
    const own = Array.from(el.childNodes).some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) return;
    const cs = getComputedStyle(el); const fg = lum(cs.color); if (!fg || fg.a < .5) return;
    const r = ratio(fg.L, bgOf(el));
    if (r < 4.5) low.push(el.textContent.trim().slice(0, 20) + ' ' + r.toFixed(2));
  }));
  const cards = Array.from(document.querySelectorAll('#flagshipGrid a.flagship-card')).map(a => a.getAttribute('href'));
  return {
    primary: document.querySelectorAll('#flagshipGrid .flagship-card.is-primary').length,
    solid: Array.from(document.querySelectorAll('.btn--solid')).filter(vis).length,
    cards: cards, taps: taps, low: low,
    scroll: [document.documentElement.scrollWidth, innerWidth],
    bodyL: bgOf(document.body), lang: document.documentElement.lang,
    text: document.body.innerText
  };
}
"""


def serve():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, "http://127.0.0.1:%d/" % srv.server_address[1]


def short(s):
    s = " ".join(str(s).split())
    return s if len(s) <= 140 else s[:137] + "..."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    args = ap.parse_args()
    data = json.load(open(os.path.join(ROOT, "flagship-games.json"), encoding="utf-8"))
    want = [g["url"] for g in sorted(data["games"], key=lambda g: g.get("rank", 99)) if g.get("status") == "live"]
    srv = None
    base = LIVE_BASE
    if not args.live:
        srv, base = serve()
    fails, warns, rows = [], [], []
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=["--no-sandbox"])
        for scheme in ("light", "dark"):
            for lang in ("ko", "en"):
                for w, h in VIEWS:
                    ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme=scheme,
                                              locale="ko-KR" if lang == "ko" else "en-US")
                    page = ctx.new_page()
                    errs = []
                    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                    page.on("pageerror", lambda e: errs.append(str(e)))
                    page.goto(base + "?lang=" + lang, wait_until="load", timeout=45000)
                    page.wait_for_timeout(900)
                    r = page.evaluate(JS_HUB)
                    tag = "%s %s %d" % (scheme, lang, w)
                    bad = []
                    if r["primary"] != 1:
                        bad.append("%d primary cards" % r["primary"])
                    if r["solid"]:
                        bad.append("%d solid buttons" % r["solid"])
                    if r["cards"] != want:
                        bad.append("flagship links %r" % r["cards"])
                    old = [n for n in OLD_NAMES if n in r["text"]]
                    if old:
                        bad.append("old text %r" % old)
                    if r["scroll"][0] > r["scroll"][1] + 1:
                        bad.append("scroll %d in %d" % tuple(r["scroll"]))
                    if errs:
                        bad.append("console: %s" % short(errs[0]))
                    if r["taps"]:
                        bad.append("tap<44: %s" % ", ".join(r["taps"][:3]))
                    if r["low"]:
                        bad.append("contrast: %s" % ", ".join(r["low"][:3]))
                    if (scheme == "dark") != (r["bodyL"] < 0.2):
                        bad.append("page is not %s (bg L=%.2f)" % (scheme, r["bodyL"]))
                    if r["lang"] != lang:
                        bad.append("lang=%s" % r["lang"])
                    rows.append("  %-14s primary=%d solid=%d cards=%d taps<44=%d low=%d scroll=%s errors=%d %s"
                                % (tag, r["primary"], r["solid"], len(r["cards"]), len(r["taps"]), len(r["low"]),
                                   r["scroll"], len(errs), "ok" if not bad else "FAIL"))
                    fails += ["%s: %s" % (tag, b) for b in bad]
                    ctx.close()

        # 1223-15 round trip: hub or phone card (one tap) -> live game first screen ->
        # the share link that game builds -> a first-time friend opening it at the
        # same width. Hub/phone side FAILs (a card must reach its game); the games
        # live in another repository, so everything after the tap is WARN only.
        JS_GAME = r"""
(sel) => {
  const n = performance.getEntriesByType('navigation')[0] || {};
  const el = sel ? document.querySelector(sel) : null;
  const r = el ? el.getBoundingClientRect() : null;
  return {load: Math.round(n.loadEventEnd || 0), scroll: [document.documentElement.scrollWidth, innerWidth],
          main: r ? [Math.round(r.top), Math.round(r.bottom), innerHeight, r.width > 0 && r.height > 0] : null};
}
"""
        today = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")
        game = LIVE_BASE + "Monomint.Web-Arcade/apps/"
        # (label, hub link, first-screen control, share link the game builds, friend line, needles, receiver control)
        trips = (
            ("별수없다", "/Monomint.Web-Arcade/apps/01-orbit-merge/", "#startBtn",
             game + "01-orbit-merge/?mode=daily&t=1234", "#liveLine", ("1,234", "1234"), "#board"),
            ("킹받는 퀸", "/Monomint.Web-Arcade/apps/19-queenraged/", "#board",
             game + "19-queenraged/?d=%s&t=75" % today, "#bannerMsg", ("1:15", "75", "1분 15초"), "#board"),
            ("썸 밀당", "/Monomint.Web-Arcade/apps/20-pushover/", "#board",
             game + "20-pushover/?d=%s&t=5" % today, "#bannerMsg", ("5",), "#goBtn"),
        )
        live_games = LIVE_BASE.rstrip("/") + "/Monomint.Web-Arcade/"

        def proxy(route):
            # the local hub links to /Monomint.Web-Arcade/...; fetch those from production
            u = route.request.url
            try:
                route.fulfill(response=route.fetch(url=live_games + u.split("/Monomint.Web-Arcade/", 1)[1]))
            except Exception:
                route.abort()

        def watch(page):
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append(str(e)))
            return errs

        def above(m):
            return m and m[3] and m[0] >= 0 and m[1] <= m[2] + 1

        for start in ("", "phone/"):
            for w, h in ((320, 640), (390, 844)):
                for label, href, ctl, share, line, needles, rctl in trips:
                    tag = "%s %s %d" % (start or "hub", label, w)
                    ctx = browser.new_context(viewport={"width": w, "height": h}, locale="ko-KR")
                    page = ctx.new_page()
                    if not args.live:
                        page.route("**/Monomint.Web-Arcade/**", proxy)
                    errs = watch(page)
                    clicks = 0
                    try:
                        page.goto(base + start, wait_until="load", timeout=45000)
                        page.wait_for_timeout(700)
                        hub_errs = len(errs)
                        card = page.locator('#flagshipGrid a[href="{0}"], #flagshipList a[href="{0}"]'.format(href)).first
                        t0 = datetime.datetime.now()
                        with page.expect_navigation(wait_until="load", timeout=45000):
                            card.click(timeout=8000)
                        clicks = 1
                        page.wait_for_timeout(900)
                        ms = int((datetime.datetime.now() - t0).total_seconds() * 1000)
                        g = page.evaluate(JS_GAME, ctl)
                        if "/Monomint.Web-Arcade/" not in page.url or not page.url.rstrip("/").endswith(href.rstrip("/")):
                            fails.append("trip %s: card went to %s" % (tag, page.url))
                        if hub_errs:
                            fails.append("trip %s: console on %s %s" % (tag, start or "hub", short(errs[0])))
                        if len(errs) > hub_errs:
                            warns.append("trip %s: game console %s" % (tag, short(errs[hub_errs])))
                        if g["scroll"][0] > g["scroll"][1] + 1:
                            warns.append("trip %s: game scroll %d in %d" % ((tag,) + tuple(g["scroll"])))
                        if not above(g["main"]):
                            warns.append("trip %s: %s not fully on the first screen %r" % (tag, ctl, g["main"]))
                        rows.append("  trip %-22s taps=%d reach=%dms load=%dms main=%s scroll=%s errors=%d"
                                    % (tag, clicks, ms, g["load"], "on" if above(g["main"]) else "off", g["scroll"], len(errs)))
                    except Exception as ex:
                        fails.append("trip %s: could not reach the game (%s)" % (tag, short(ex)))
                    ctx.close()

                    # the friend who gets the share link: fresh storage, same width
                    if start:
                        continue
                    for lang in (("ko", "en") if w == 390 else ("ko",)):
                        rtag = "friend %s %d %s" % (label, w, lang)
                        ctx = browser.new_context(viewport={"width": w, "height": h}, locale="ko-KR" if lang == "ko" else "en-US")
                        page = ctx.new_page()
                        errs = watch(page)
                        note = ""
                        try:
                            t0 = datetime.datetime.now()
                            page.goto(share + ("&lang=en" if lang == "en" else ""), wait_until="load", timeout=45000)
                            # 별수없다's daily link skips the start screen and draws the friend's
                            # score on the board (canvas); its live region says the same words
                            txt = page.locator(line).first
                            txt.wait_for(state="attached", timeout=5000)
                            for _ in range(25):
                                if any(n in (txt.text_content() or "") for n in needles):
                                    break
                                page.wait_for_timeout(200)
                            seen = int((datetime.datetime.now() - t0).total_seconds() * 1000)
                            page.wait_for_timeout(600)
                            s_txt = (txt.text_content() or "").strip()
                            g = page.evaluate(JS_GAME, rctl)
                            note = repr(s_txt[:48])
                            if not any(n in s_txt for n in needles):
                                warns.append("%s: %s shows %r" % (rtag, line, s_txt[:60]))
                            if not above(g["main"]):
                                warns.append("%s: %s below the first screen %r" % (rtag, rctl, g["main"]))
                            if g["scroll"][0] > g["scroll"][1] + 1:
                                warns.append("%s: scroll %d in %d" % ((rtag,) + tuple(g["scroll"])))
                            rows.append("  %-26s line=%dms main=%s errors=%d %s"
                                        % (rtag, seen, "on" if above(g["main"]) else "off", len(errs), note))
                        except Exception as ex:
                            warns.append("%s: could not observe (%s)" % (rtag, short(ex)))
                        if errs:
                            warns.append("%s: console %s" % (rtag, short(errs[0])))
                        ctx.close()
        browser.close()
    if srv:
        srv.shutdown()
    print("MonoMint hub flow QA (%s)" % ("live" if args.live else "local hub, live games"))
    print("\n".join(rows))
    for x in warns:
        print("WARN  " + x)
    for x in fails:
        print("FAIL  " + x)
    print("RESULT: %s" % ("PASS" if not fails else "FAIL"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
