#!/usr/bin/env python3
"""Muse bridge — one verification run for muse-bridge.html.

    python3 tools/qa_muse_bridge.py           # local: serve this folder
    python3 tools/qa_muse_bridge.py --live    # https://monomint-lab.github.io/muse-bridge.html
    python3 tools/qa_muse_bridge.py --json

What has to stay true for Meta Muse to use the page:
  * HTTP 200 on the page, and every one of the thirteen tool URLs still answers 200
  * robots.txt allows the path (a Disallow would blind Muse's crawler)
  * <meta name="robots" content="noindex, follow"> present, no noindex on the hub
  * zero console errors and no horizontal scroll at 390/320/1280
  * all thirteen cards, all the prompts, the JSON fact sheet and its JSON-LD parse
  * the copy buttons actually put the card URL on the clipboard

Exit codes: 0 = pass, 1 = a P0 violation, 2 = the observation itself failed.
Needs Python 3 and Playwright (sync API, Chromium).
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
LIVE_PAGE = "https://monomint-lab.github.io/muse-bridge.html"
LIVE_BASE = "https://monomint-lab.github.io"
PAGE_NAME = "muse-bridge.html"

LIB_DIRS = (
    "/workspace/.libs/usr/lib/x86_64-linux-gnu",
    "/workspace/tmp/libfix/root/usr/lib/x86_64-linux-gnu",
)

VIEWPORTS = ((390, 844), (320, 640), (1280, 900))
MOBILE = (390, 320)

# Card order follows the hub: five games, then eight tools.
EXPECT_URLS = (
    "/Monomint.Web-Arcade/apps/01-orbit-merge/",
    "/Monomint.Web-Arcade/apps/03-five-sec/",
    "/Monomint.Web-Arcade/apps/07-sequence-memory/",
    "/Monomint.Web-Arcade/apps/08-dodge-rush/",
    "/Monomint.Web-Arcade/apps/09-mint-runner/",
    "/Monomint.Services/apps/02-salary-2027/",
    "/Monomint.Web-Arcade/apps/04-quick-decision/",
    "/Monomint.Services/apps/05-prompt-builder/",
    "/Monomint.Services/apps/06-exam-maker/",
    "/Monomint.Tools/",
    "/Monomint.Tools-1/",
    "/Monomint.Services/apps/meeting-cost/",
    "/Monomint.Services/apps/10-severance-leave/",
)

EXPECT_PROMPTS = ("p-instagram", "p-threads", "p-research", "p-head", "p-dev-1line", "p-dev-2line", "p-dev-3line",
                  "p-dev-4line", "p-muse-weekly")

MARKERS = (
    ('<meta name="robots" content="noindex, follow">', "noindex, follow meta"),
    ('rel="canonical" href="https://monomint-lab.github.io/muse-bridge.html"', "self canonical"),
    ('"@type": "ItemList"', "ItemList JSON-LD"),
    ("by Carpe.diem", "by Carpe.diem credit"),
    ("회원가입도 앱 설치도 없습니다", "no-signup promise"),
    ("금지 표현", "banned-expression section"),
    ('id="dev"', "development intake section"),
    ("쪼꼬 개발 투입 규칙", "development rules heading"),
    ('id="team"', "team pipeline section"),
    ("7단계 파이프라인", "7-stage pipeline heading"),
    ("통계집계", "statistics stage named"),
    ("수박이", "Mac mini bot named as a stage owner"),
    ("Monomint-Lab/Monomint.Services", "tool repo named"),
    ("/Monomint.Services/apps/02-salary-2027/", "tool 02 on the toolbox origin"),
    ("KO/EN 자동 전환", "new-app language rule"),
    ("mission-05-prompt-builder", "development mission 1"),
    ("mission-06-exam-maker", "development mission 2"),
    ("mission-09-mint-dungeon", "development mission 3"),
    ("mission-10-severance-leave", "development mission 4 (severance/leave calculator)"),
    ("10-severance-leave", "severance calculator slug"),
    ("/Monomint.Services/apps/10-severance-leave/", "severance calculator path on the toolbox origin"),
    ("중장기 프로젝트 Phase 1", "mission 3 phase scoping note"),
    ("3호(<code>09-mint-dungeon</code>)는 <b>보류</b>", "mission 3 hold note"),
    ('id="promo"', "promotion principle section (2026-12-12)"),
    ("홍보 원칙 — 우리 서비스 중심", "promotion heading"),
    ("주 1회 가볍게", "Muse code cadence: once a week, light touch"),
    ("신규 가입자가 가입한 뒤 48시간", "Muse code condition is the new signup's 48 hours"),
    ("기간 한정 캠페인 없음", "no time-limited campaign for the code"),
    ('id="channels"', "communication-channel rule callout"),
    ("소통 채널은 둘로 고정", "channel unification rule"),
    ('id="window-rule"', "single-window (꼬망) principle block"),
    ("창구 통일 원칙", "single-window principle named"),
    ("컨트롤타워", "control tower (꼬망) named as the only window"),
    ("[꼬망확인필요]", "Notion [꼬망확인필요] status named as the route"),
    ("쪼꼬·수박이·새로 합류하는 에이전트는", "agents other than 꼬망 covered by the rule"),
    ("업무 규칙 — 창구는 하나, 꼬망", "single-window rule repeated in the work-rule section"),
    ("서비스·개발 지시는 꼬망이 총괄", "role split: service/development orders are 꼬망's"),
    ("홍보는 Carpe.diem이 쪼꼬에게 직접 지시할 수 있습니다", "exception: the owner may order promotion to 쪼꼬 directly"),
    ("[Carpe.diem직접지시]", "owner-direct-order line named"),
    ("1시간 주기로", "owner-direct orders collected every hour by 꼬망"),
    ("📣 뮤즈 ↔ 꼬망 협업 브릿지", "Notion hub named as the planning/report channel"),
    ("tools/monomint/inbox.json", "inbox.json named as the code channel"),
    ("피클 초대 홍보는 2026-12-11부로 중단", "Pickle promotion stop note in the promotion rules"),
    ('id="push-games"', "promotion card: games portal"),
    ('id="push-tools"', "promotion card: tools portal"),
    ("Z26ILC", "Muse invite code"),
    ("https://muse.ai/join", "Muse sign-up link"),
    ("Redeem invite code", "where the Muse code is entered"),
    ("반응 기반 카피 개선 루프", "winning copy rules section on the page"),
    ("Winning Copy Rules", "winning copy rules named"),
    ("첫 줄 훅", "winning copy fields: hook / tone / format / CTA position"),
    ("안 먹힌 패턴은 규칙에 넣지 않고 버립니다", "losing patterns are dropped"),
    ("G-SLP33NQ8TS", "GA4 id on the page"),
    ("ca-pub-4329093663684341", "AdSense publisher id on the page"),
)

JS_SCROLL = "() => [document.documentElement.scrollWidth, window.innerWidth]"

# The shell's 18px gutter is easy to lose when a section sets `padding: x 0 y`
# after `.shell` — that silently puts body copy against the screen edge.
JS_GUTTER = r"""
() => {
  const pick = [document.querySelector('.hero > .lede'), document.querySelector('#services h2'),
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

JS_STRUCT = r"""
() => ({
  cards: Array.from(document.querySelectorAll('article.svc')).map(c => ({
    id: c.id,
    url: (c.querySelector('.url-row code') || {}).textContent || '',
    tags: c.querySelectorAll('.tag').length
  })),
  prompts: Array.from(document.querySelectorAll('pre[id]')).map(p => p.id),
  sheetLen: (document.getElementById('facts') || {}).textContent.length || 0,
  robots: (document.querySelector('meta[name=robots]') || {}).content || ''
})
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
    req = urllib.request.Request(url, headers={"User-Agent": "MonoMint-QA/1.0 (+tools/qa_muse_bridge.py)"})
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
    failures, warnings, detail = [], [], {"http": [], "views": {}}
    base = LIVE_PAGE if live else None
    srv = None

    src = open(os.path.join(ROOT, PAGE_NAME), encoding="utf-8").read()

    for needle, label in MARKERS:
        if needle not in src:
            failures.append("missing: %s" % label)
    for u in EXPECT_URLS:
        if (LIVE_BASE + u) not in src:
            failures.append("tool URL not on the page: %s" % u)
    for pid in EXPECT_PROMPTS:
        if 'id="%s"' % pid not in src:
            failures.append("prompt missing: %s" % pid)

    # 2026-12-11: the Pickle invite campaign was stopped by the owner. The page
    # must not hand it back to Muse — no invite link, no landing card, no prompt.
    if "pickle.com" in src:
        failures.append("Pickle invite link is still on the bridge (promotion stopped 2026-12-11)")
    for gone in ('id="pickle-invite"', 'id="p-pickle-invite"', 'id="push-pickle"', 'data-copy="push-pickle"'):
        if gone in src:
            failures.append("stopped Pickle promo block still on the page: %s" % gone)
    # 2026-12-12: the owner took the 42-hour push campaign down. It must not
    # come back — the code is a once-a-week, no-deadline mention now.
    for gone in ('id="push48"', 'id="p-push48"', 'id="muse-invite"', 'id="p-muse-invite"',
                 'href="#campaign"', 'id="campaign"'):
        if gone in src:
            failures.append("removed 42-hour campaign block still on the page: %s" % gone)

    # JSON-LD and fact sheet must parse.
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
    if not m:
        failures.append("no JSON-LD block")
    else:
        try:
            ld = json.loads(m.group(1))
            n = len(ld["@graph"][1]["itemListElement"])
            detail["jsonld_items"] = n
            if n != len(EXPECT_URLS):
                failures.append("JSON-LD lists %d services, expected %d" % (n, len(EXPECT_URLS)))
        except Exception as e:
            failures.append("JSON-LD does not parse: %s" % short_err(str(e)))
    fm = re.search(r'<pre id="facts">(.*?)</pre>', src, re.S)
    if not fm:
        failures.append("no fact sheet")
    else:
        try:
            sheet = json.loads(fm.group(1).replace("&quot;", '"').replace("&amp;", "&")
                               .replace("&lt;", "<").replace("&gt;", ">"))
            detail["sheet_services"] = len(sheet["services"])
            if len(sheet["services"]) != len(EXPECT_URLS):
                failures.append("fact sheet lists %d services, expected %d" % (len(sheet["services"]), len(EXPECT_URLS)))
            dev = sheet.get("development") or {}
            team = dev.get("team") or {}
            pipeline = team.get("pipeline") or []
            detail["sheet_team"] = [p.get("stage") for p in pipeline]
            if len(pipeline) != 7:
                failures.append("fact sheet team.pipeline has %d stages, expected 7" % len(pipeline))
            elif [p.get("step") for p in pipeline] != list(range(1, 8)):
                failures.append("fact sheet team.pipeline steps are %r" % [p.get("step") for p in pipeline])
            repos = team.get("repos") or {}
            for key, want in (("web-arcade", "Monomint-Lab/Monomint.Web-Arcade"),
                              ("services", "Monomint-Lab/Monomint.Services")):
                if (repos.get(key) or {}).get("repo") != want:
                    failures.append("fact sheet team.repos.%s is %r, expected %r"
                                    % (key, (repos.get(key) or {}).get("repo"), want))
            # 2026-12-12: the owner confirmed the role split — 서비스·개발 = 꼬망 총괄,
            # 홍보 = Carpe.diem이 쪼꼬에게 직접 지시(착수 전 [Carpe.diem직접지시] 1줄, 꼬망 1시간 수합).
            role = str(team.get("role_split") or "")
            if "promotion" not in role or "꼬망" not in role or "owner" not in role:
                failures.append("fact sheet team.role_split does not carry the service/promotion split: %r" % role)
            direct = str(team.get("owner_direct_order") or "")
            if "[Carpe.diem직접지시]" not in direct or "1시간" not in direct:
                failures.append("fact sheet team.owner_direct_order is %r, expected the [Carpe.diem직접지시] line and the hourly collection" % direct)
            missions = dev.get("missions") or []
            detail["sheet_missions"] = [m.get("app") for m in missions]
            if not missions or missions[0].get("app") != "05-prompt-builder":
                failures.append("fact sheet has no 05-prompt-builder mission")
            by_app = {m.get("app"): m for m in missions}
            for app, want in (("05-prompt-builder", "Monomint-Lab/Monomint.Services"),
                              ("06-exam-maker", "Monomint-Lab/Monomint.Services"),
                              ("09-mint-dungeon", "Monomint-Lab/Monomint.Web-Arcade"),
                              ("10-severance-leave", "Monomint-Lab/Monomint.Services")):
                got = (by_app.get(app) or {}).get("repo")
                if got != want:
                    failures.append("fact sheet mission %s repo is %r, expected %r" % (app, got, want))
            if "06-exam-maker" not in by_app:
                failures.append("fact sheet has no 06-exam-maker mission")
            elif by_app["06-exam-maker"].get("status") != "live":
                failures.append("fact sheet 06-exam-maker status is %r, expected live after the 2026-12-11 merge"
                                % by_app["06-exam-maker"].get("status"))
            if "09-mint-dungeon" not in by_app:
                failures.append("fact sheet has no 09-mint-dungeon mission")
            else:
                m3 = by_app["09-mint-dungeon"]
                if m3.get("status") != "planned":
                    failures.append("fact sheet 09-mint-dungeon status is %r, expected planned"
                                    % m3.get("status"))
                if m3.get("storage_key") != "monomint.dungeon.v1":
                    failures.append("fact sheet 09-mint-dungeon storage_key is %r" % m3.get("storage_key"))
            if "10-severance-leave" not in by_app:
                failures.append("fact sheet has no 10-severance-leave mission")
            else:
                m4 = by_app["10-severance-leave"]
                if m4.get("status") != "live":
                    failures.append("fact sheet 10-severance-leave status is %r, expected live after the 2026-12-13 merge"
                                    % m4.get("status"))
                if m4.get("storage_key") != "monomint.severance.v1":
                    failures.append("fact sheet 10-severance-leave storage_key is %r" % m4.get("storage_key"))
                if m4.get("guide_rule") and "2,500+" not in str(m4.get("guide_rule")):
                    failures.append("fact sheet 10-severance-leave guide_rule lacks the 2,500+ rule")
            if dev.get("one_line_brief_for") != "10-severance-leave":
                failures.append("fact sheet one_line_brief_for is %r, expected 10-severance-leave (mission 4, 2026-12-12)"
                                % dev.get("one_line_brief_for"))
            head = (dev.get("required_head") or {})
            for key, needle in (("ga4", "G-SLP33NQ8TS"), ("adsense_meta", "ca-pub-4329093663684341")):
                if needle not in str(head.get(key, "")):
                    failures.append("fact sheet required_head.%s does not carry %s" % (key, needle))
            ads = ((sheet.get("ops") or {}).get("adsense") or {})
            if not ads.get("publisher"):
                failures.append("fact sheet has no AdSense status block")
            promo = sheet.get("promotion") or {}
            detail["sheet_promotion"] = bool(promo)
            if not promo:
                failures.append("fact sheet has no promotion block")
            else:
                if "2026-12-12" not in str(promo.get("decided", "")):
                    failures.append("promotion.decided is %r, expected 2026-12-12" % promo.get("decided"))
                code = promo.get("muse_code") or {}
                if code.get("code") != "Z26ILC":
                    failures.append("promotion muse code is %r" % code.get("code"))
                if code.get("join") != "https://muse.ai/join":
                    failures.append("promotion muse join is %r" % code.get("join"))
                if "48 hours" not in str(code.get("condition", "")):
                    failures.append("promotion muse condition does not state the 48-hour signup rule")
                if "week" not in str(code.get("cadence", "")):
                    failures.append("promotion muse cadence is %r, expected once a week" % code.get("cadence"))
                items = promo.get("items") or {}
                for key, want in (("games", "https://monomint-lab.github.io/Monomint.Web-Arcade/"),
                                  ("tools", "https://monomint-lab.github.io/Monomint.Services/")):
                    if items.get(key) != want:
                        failures.append("promotion.items.%s is %r, expected %r" % (key, items.get(key), want))
                if "2026-12-11" not in str(promo.get("stopped", "")):
                    failures.append("promotion has no stopped-Pickle note")
                rules = promo.get("rules") or []
                if not any("주 1회" in r for r in rules):
                    failures.append("promotion rules do not carry the once-a-week code rule")
                wc = promo.get("winning_copy_rules") or {}
                if not wc:
                    failures.append("promotion has no winning_copy_rules block (반응 기반 카피 개선 루프)")
                else:
                    if wc.get("cadence") != "weekly":
                        failures.append("winning_copy_rules.cadence is %r, expected weekly" % wc.get("cadence"))
                    rec = wc.get("record") or {}
                    if "뮤즈 작업 기록" not in str(rec.get("where", "")):
                        failures.append("winning_copy_rules.record.where is %r, expected 뮤즈 작업 기록" % rec.get("where"))
                    fields = " ".join(str(f) for f in (rec.get("fields") or []))
                    for want in ("hook", "format", "CTA"):
                        if want not in fields:
                            failures.append("winning_copy_rules.record.fields lacks %r" % want)
                    if "drop" not in str((wc.get("curate") or {}).get("rule", "")):
                        failures.append("winning_copy_rules.curate.rule does not say losing patterns are dropped")
                    if "#promo" not in str(wc.get("sync", "")):
                        failures.append("winning_copy_rules.sync does not point back at #promo")
                ch = promo.get("channels") or {}
                if "Notion" not in str(ch.get("planning_instructions_questions_reports", "")):
                    failures.append("promotion.channels does not name Notion for planning/reports")
                if "GitHub" not in str(ch.get("code_submission_and_execution", "")):
                    failures.append("promotion.channels does not name GitHub for code submission")
                if "inbox.json" not in str(ch.get("code_submission_and_execution", "")):
                    failures.append("promotion.channels does not name inbox.json")
                # 2026-12-12: the owner made 꼬망 the one window for every
                # question and report. It must stay in the machine sheet too.
                single = str(ch.get("single_window", ""))
                if "꼬망" not in single or "control tower" not in single:
                    failures.append("promotion.channels.single_window does not name 꼬망 as the control tower")
                if "[꼬망확인필요]" not in single:
                    failures.append("promotion.channels.single_window does not name the [꼬망확인필요] route")
                if "pull request" not in single and "PR" not in single:
                    failures.append("promotion.channels.single_window does not name the PR route")
                if "owner" not in single:
                    failures.append("promotion.channels.single_window does not say agents must not ask the owner directly")
            if sheet.get("campaigns"):
                failures.append("fact sheet still carries a campaigns list (42-hour campaign removed 2026-12-12)")
            if "push_48h" in sheet:
                failures.append("fact sheet still carries push_48h (42-hour campaign removed 2026-12-12)")
        except Exception as e:
            failures.append("fact sheet does not parse: %s" % short_err(str(e)))

    try:
        if not live:
            srv, root = start_local_server()
            base = root + PAGE_NAME

        # HTTP: the page itself.
        code, err = http_status(base)
        detail["http"].append({"url": base, "status": code})
        if code != 200:
            failures.append("HTTP page -> %s %s" % (code or "no response", short_err(err)))

        # Every tool URL, against production (they live in sibling repos).
        for u in EXPECT_URLS:
            code, err = http_status(LIVE_BASE + u)
            detail["http"].append({"url": LIVE_BASE + u, "status": code})
            if code != 200:
                failures.append("tool %s -> %s %s" % (u, code or "no response", short_err(err)))

        # robots.txt must not close the path to a crawler.
        code, err = http_status(LIVE_BASE + "/robots.txt")
        if code == 200:
            req = urllib.request.Request(LIVE_BASE + "/robots.txt", headers={"User-Agent": "MonoMint-QA/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                robots = r.read().decode("utf-8", "replace")
            disallow = [l for l in robots.splitlines()
                        if l.strip().lower().startswith("disallow") and l.strip().split(":", 1)[1].strip() not in ("", "/")]
            detail["robots_disallow"] = disallow
            # A Disallow blocks only when its path is a prefix of the page path;
            # "Disallow: /muse-bridge.html.tpl" must not fail the page itself.
            def _blocks(rule):
                path = rule.strip().split(":", 1)[1].strip()
                return path == "/" or ("/muse-bridge.html").startswith(path)
            if any(_blocks(l) for l in disallow):
                failures.append("robots.txt blocks the bridge: %s" % [l for l in disallow if _blocks(l)])
        else:
            failures.append("robots.txt -> %s" % code)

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
                                          permissions=["clipboard-read", "clipboard-write"] if w == 1280 else [],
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

                struct = page.evaluate(JS_STRUCT)
                sw, iw = page.evaluate(JS_SCROLL)
                gutters = page.evaluate(JS_GUTTER)
                detail["views"][w] = {"console_errors": errors, "request_failed": failed,
                                      "scroll": [sw, iw], "cards": len(struct["cards"]),
                                      "gutters": gutters}
                for g in gutters:
                    if g["x"] < 12 or g["right"] > iw - 12:
                        failures.append("%dpx: %s sits at x=%d..%d, gutter missing"
                                        % (w, g["sel"], g["x"], g["right"]))
                if w == 1280:
                    detail["struct"] = struct
                    if len(struct["cards"]) != len(EXPECT_URLS):
                        failures.append("page shows %d service cards, expected %d" % (len(struct["cards"]), len(EXPECT_URLS)))
                    for c in struct["cards"]:
                        if not c["url"].startswith(LIVE_BASE + "/"):
                            failures.append("card %s url not absolute: %r" % (c["id"], c["url"]))
                        if c["tags"] < 5:
                            failures.append("card %s has %d hashtags, expected 5+" % (c["id"], c["tags"]))
                    if struct["sheetLen"] < 2000:
                        failures.append("fact sheet looks empty (%d chars)" % struct["sheetLen"])
                    if "noindex" not in struct["robots"]:
                        failures.append("robots meta is %r" % struct["robots"])
                    # The copy button must actually reach the clipboard.
                    page.click('button.copy[data-copy="url-01"]')
                    page.wait_for_timeout(250)
                    try:
                        clip = page.evaluate("() => navigator.clipboard.readText()")
                    except Exception as e:
                        clip = ""
                        warnings.append("clipboard read unavailable: %s" % short_err(str(e)))
                    detail["clipboard"] = clip
                    if clip and EXPECT_URLS[0] not in clip:
                        failures.append("copy button put %r on the clipboard" % clip[:80])

                if sw > iw + 1:
                    failures.append("%dpx: horizontal scroll %d > %d" % (w, sw, iw))
                if w in MOBILE:
                    taps = page.evaluate(JS_TAPS)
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
                          "warnings": warnings, "detail": detail}, ensure_ascii=False, indent=2))
    else:
        print("Muse bridge QA (%s) — %.1fs" % ("live" if args.live else "local", detail["seconds"]))
        for w, v in detail["views"].items():
            print("  %4dpx  cards=%d  console_errors=%d  scroll=%s"
                  % (int(w), v["cards"], len(v["console_errors"]), v["scroll"]))
        print("  http checked: %d" % len(detail["http"]))
        for f in failures:
            print("  P0  %s" % f)
        for w in warnings:
            print("  P1  %s" % w)
        print("RESULT: %s" % ("PASS" if not failures else "FAIL"))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
