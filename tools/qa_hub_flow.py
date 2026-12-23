#!/usr/bin/env python3
"""Hub flow check (1223-6, 여왕2): the soft-card hub in light and dark, Korean and
English, at 320 / 390 / 1280, plus the three flagship challenge links on the
live arcade.

    python3 tools/qa_hub_flow.py          # hub from a local server, games live
    python3 tools/qa_hub_flow.py --live   # hub and games both from production

Hub (FAIL): one main action only (exactly one .is-primary card, no solid button),
three live flagship links matching flagship-games.json, no old names or
"coming soon" text, no sideways scroll, no console errors, taps >= 44px and text
contrast >= 4.5:1 inside the header, hero and flagship section, and the page
really is light or dark as the device asks.

Game entry (WARN only): each flagship link opened on the live arcade at 390px,
with load time, console errors, sideways scroll and a 44px control on screen.

Challenge links (WARN only, the games live in another repository): opening
each game with ?t= (and ?d=today for the two daily games) loads without console
errors, and 별수없다 / 킹받는 퀸 show the friend's number. 썸 밀당 sends a first
visitor through its tutorial first by design, so only its errors are checked.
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
  const scope = Array.from(document.querySelectorAll('header.top, .hero, #flagship'));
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

        # hub card -> live game first screen (390px, light, Korean): load time,
        # errors, sideways scroll and one visible control to press. WARN only.
        JS_ENTRY = r"""
() => {
  const n = performance.getEntriesByType('navigation')[0] || {};
  const btns = Array.from(document.querySelectorAll('button, a.btn, [role=button]')).filter(b => {
    const r = b.getBoundingClientRect(); const cs = getComputedStyle(b);
    return r.width >= 44 && r.height >= 44 && r.top < innerHeight && r.bottom > 0 && cs.visibility !== 'hidden' && cs.display !== 'none';
  });
  return {dcl: Math.round(n.domContentLoadedEventEnd || 0), load: Math.round(n.loadEventEnd || 0),
          scroll: [document.documentElement.scrollWidth, innerWidth], press: btns.length};
}
"""
        for url in want:
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR")
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append(str(e)))
            label = url.rstrip("/").split("/")[-1]
            try:
                page.goto(LIVE_BASE.rstrip("/") + url, wait_until="load", timeout=45000)
                page.wait_for_timeout(1200)
                e = page.evaluate(JS_ENTRY)
                rows.append("  entry %-16s dcl=%dms load=%dms press44=%d scroll=%s errors=%d"
                            % (label, e["dcl"], e["load"], e["press"], e["scroll"], len(errs)))
                if errs:
                    warns.append("entry %s: console %s" % (label, short(errs[0])))
                if e["scroll"][0] > e["scroll"][1] + 1:
                    warns.append("entry %s: scroll %d in %d" % ((label,) + tuple(e["scroll"])))
                if not e["press"]:
                    warns.append("entry %s: no 44px control on the first screen" % label)
            except Exception as ex:
                warns.append("entry %s: could not observe (%s)" % (label, short(ex)))
            ctx.close()

        # challenge links on the live arcade
        today = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")
        game = LIVE_BASE + "Monomint.Web-Arcade/apps/"
        checks = (
            ("별수없다 ?t=1234", game + "01-orbit-merge/?t=1234", "#dareLine", ("1,234", "1234")),
            ("킹받는 퀸 ?d&t=75", game + "19-queenraged/?d=%s&t=75" % today, "#bannerMsg", ("1:15", "75", "1분 15초", "15")),
            ("썸 밀당 ?d&t=5", game + "20-pushover/?d=%s&t=5" % today, None, None),
        )
        for label, url, sel, needles in checks:
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR")
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append(str(e)))
            note = ""
            try:
                page.goto(url, wait_until="load", timeout=45000)
                page.wait_for_timeout(2000)
                if sel:
                    txt = page.locator(sel).first.inner_text(timeout=3000).strip()
                    note = repr(txt[:50])
                    if not any(n in txt for n in needles):
                        warns.append("challenge %s: %s shows %r" % (label, sel, txt[:60]))
            except Exception as e:
                warns.append("challenge %s: could not observe (%s)" % (label, short(e)))
            if errs:
                warns.append("challenge %s: console %s" % (label, short(errs[0])))
            rows.append("  challenge %-18s errors=%d %s" % (label, len(errs), note))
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
