/* MonoMint flagship games — the hub and the phone page read ONE data file.
   Source: /flagship-games.json (id, rank, status, nameKo, nameEn, tagline, url, tags).
   status 'live' + url -> a real link. Anything else -> a disabled card with a visible
   "준비중" badge, an icon and text; no <a href> is ever created for it.
   GA4 (existing property G-SLP33NQ8TS): select_app { app, source },
   share_result { app: 'flagship', source }, load_error { app: 'flagship' } when the
   data file fails (with one retry button). No personal data, no new storage. */
(function () {
  'use strict';
  var DATA_URL = '/flagship-games.json';
  var hubGrid = document.getElementById('flagshipGrid');
  var phoneList = document.getElementById('flagshipList');
  if (!hubGrid && !phoneList) return;

  var ICONS = {
    'orbit-merge': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="3"/><ellipse cx="12" cy="12" rx="10" ry="4.4"/><circle cx="21.2" cy="8.8" r="1.3" fill="currentColor" stroke="none"/></svg>',
    'queenraged': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 18.5h16"/><path d="M5.2 16 4 7l5 3.8L12 4.5l3 6.3L20 7l-1.2 9z"/></svg>',
    'pushover': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 8h11"/><path d="m11.5 5 3.5 3-3.5 3"/><path d="M20 16H9"/><path d="m12.5 13-3.5 3 3.5 3"/></svg>'
  };
  var ICON_DEFAULT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="m9 12 2.2 2.2L15.5 10"/></svg>';
  var ICON_PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M8 5.5v13l10.5-6.5z"/></svg>';
  var ICON_CLOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.2"/><path d="M12 7.8V12l2.8 1.8"/></svg>';
  var ICON_LOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true" focusable="false"><rect x="5.5" y="11" width="13" height="9" rx="2.2"/><path d="M8.5 11V8.5a3.5 3.5 0 0 1 7 0V11"/></svg>';

  var T = {
    ko: {
      live: '지금 플레이', soon: '준비중', soonNote: '곧 열립니다',
      play: '바로 한 판', copied: '링크를 복사했습니다.',
      shareFail: '공유를 열지 못했어요. 주소창의 주소를 복사해 주세요.',
      loadFail: '주력 게임 목록을 불러오지 못했어요.', retry: '다시 불러오기',
      tagsLabel: '태그'
    },
    en: {
      live: 'Play now', soon: 'Coming soon', soonNote: 'Opens after launch',
      play: 'Play now', copied: 'Link copied.',
      shareFail: 'Could not share. Copy the address from the bar.',
      loadFail: 'Could not load the flagship games.', retry: 'Try again',
      tagsLabel: 'Tags'
    }
  };

  var games = null;
  var painted = false;

  function lang() { return document.documentElement.lang === 'en' ? 'en' : 'ko'; }
  function t(key) { return T[lang()][key]; }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function obj(v) { return v && typeof v === 'object' ? v : {}; }
  function pick(v) { var o = obj(v); return String(o[lang()] || o.ko || o.en || ''); }
  function tagsOf(g) {
    var o = obj(g.tags);
    var arr = o[lang()] || o.ko || o.en || [];
    return Array.isArray(arr) ? arr : [];
  }
  function isLive(g) { return !!(g && g.status === 'live' && typeof g.url === 'string' && g.url.trim() !== ''); }
  function iconOf(g) { return ICONS[g.id] || ICON_DEFAULT; }
  function mainName(g) { return lang() === 'en' ? (g.nameEn || g.nameKo || '') : (g.nameKo || g.nameEn || ''); }
  function otherName(g) { return lang() === 'en' ? (g.nameKo || '') : (g.nameEn || ''); }
  function subName(g) {
    var o = otherName(g);
    return o && o !== mainName(g)
      ? '<span class="fs-sub" lang="' + (lang() === 'en' ? 'ko' : 'en') + '">' + esc(o) + '</span>' : '';
  }
  function track(name, params) {
    try { if (typeof window.gtag === 'function') window.gtag('event', name, params); } catch (e) {}
  }
  function sorted(list) {
    return list.filter(function (g) { return g && typeof g === 'object' && g.id; })
      .slice().sort(function (a, b) { return (Number(a.rank) || 99) - (Number(b.rank) || 99); });
  }

  /* ---------- hub: three cards in #flagshipGrid ---------- */
  function renderHub(list) {
    if (!hubGrid) return;
    hubGrid.setAttribute('aria-busy', 'false');
    hubGrid.textContent = '';
    var primaryDone = false;
    list.forEach(function (g, i) {
      var live = isLive(g);
      var rank = ('0' + (Number(g.rank) || i + 1)).slice(-2);
      var el;
      if (live) {
        el = document.createElement('a');
        el.className = 'flagship-card is-live';
        el.href = g.url;
        el.addEventListener('click', function () {
          track('select_app', { app: g.id, source: 'hub' });
        });
      } else {
        el = document.createElement('article');
        el.className = 'flagship-card is-soon';
        el.setAttribute('aria-disabled', 'true');
      }
      el.setAttribute('data-game', g.id);
      el.setAttribute('data-status', live ? 'live' : 'coming_soon');
      if (live && !primaryDone) { el.className += ' is-primary'; primaryDone = true; }
      if (!painted) { el.className += ' fs-in'; el.style.setProperty('--i', String(i)); }

      var badge = live
        ? '<span class="fs-badge fs-badge--live">' + ICON_PLAY + esc(t('live')) + '</span>'
        : '<span class="fs-badge fs-badge--soon">' + ICON_CLOCK + esc(t('soon')) + '</span>';
      var tags = tagsOf(g).map(function (x) { return '<li>#' + esc(x) + '</li>'; }).join('');
      var cta = live
        ? '<span class="fs-cta"><span class="fs-cta-txt">' + esc(t('play')) + '</span> <span aria-hidden="true">→</span></span>'
        : '<button type="button" class="fs-cta fs-cta--soon" disabled aria-disabled="true" aria-label="' +
          esc(mainName(g) + ' — ' + t('soon')) + '">' + esc(t('soon') + ' · ' + t('soonNote')) + '</button>';

      el.innerHTML =
        '<div class="fs-top"><span class="fs-rank">No.' + rank + '</span>' + badge + '</div>' +
        '<span class="fs-icon" aria-hidden="true">' + iconOf(g) + '</span>' +
        '<h3 class="fs-name">' + esc(mainName(g)) + subName(g) + '</h3>' +
        '<p class="fs-tagline">' + esc(pick(g.tagline)) + '</p>' +
        (tags ? '<ul class="fs-tags" aria-label="' + esc(t('tagsLabel')) + '">' + tags + '</ul>' : '') +
        cta;
      hubGrid.appendChild(el);
    });
    painted = true;
  }

  /* ---------- phone: three big buttons in #flagshipList ---------- */
  function renderPhone(list) {
    if (!phoneList) return;
    phoneList.setAttribute('aria-busy', 'false');
    phoneList.textContent = '';
    list.forEach(function (g) {
      var live = isLive(g);
      var el;
      if (live) {
        el = document.createElement('a');
        el.className = 'game is-live';
        el.href = g.url;
        el.addEventListener('click', function () {
          track('select_app', { app: g.id, source: 'phone' });
        });
        el.innerHTML =
          '<span class="icon" aria-hidden="true">' + iconOf(g) + '</span>' +
          '<span class="body"><span class="name">' + esc(mainName(g)) + subName(g) + '</span>' +
          '<span class="tagline">' + esc(pick(g.tagline)) + '</span>' +
          '<span class="state state--live">' + ICON_PLAY + esc(t('live')) + '</span></span>' +
          '<span class="arrow" aria-hidden="true">›</span>';
      } else {
        el = document.createElement('button');
        el.type = 'button';
        el.className = 'game is-soon';
        el.disabled = true;
        el.setAttribute('aria-disabled', 'true');
        el.setAttribute('aria-label', mainName(g) + ' — ' + t('soon'));
        el.innerHTML =
          '<span class="icon" aria-hidden="true">' + iconOf(g) + '</span>' +
          '<span class="body"><span class="name">' + esc(mainName(g)) + subName(g) + '</span>' +
          '<span class="tagline">' + esc(pick(g.tagline)) + '</span>' +
          '<span class="state state--soon">' + ICON_CLOCK + esc(t('soon') + ' · ' + t('soonNote')) + '</span></span>' +
          '<span class="arrow" aria-hidden="true">' + ICON_LOCK + '</span>';
      }
      el.setAttribute('data-game', g.id);
      el.setAttribute('data-status', live ? 'live' : 'coming_soon');
      phoneList.appendChild(el);
    });
  }

  /* 1223-4: a failed load always offers one next step */
  function retryButton(cls) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = cls;
    b.textContent = t('retry');
    b.addEventListener('click', function () { load(); });
    return b;
  }

  function showMessage(text) {
    if (hubGrid) {
      hubGrid.setAttribute('aria-busy', 'false');
      hubGrid.textContent = '';
      var p1 = document.createElement('p');
      p1.className = 'fs-msg';
      p1.setAttribute('role', 'status');
      p1.textContent = text;
      hubGrid.appendChild(p1);
      hubGrid.appendChild(retryButton('btn btn--ghost fs-retry'));
    }
    if (phoneList) {
      phoneList.setAttribute('aria-busy', 'false');
      phoneList.textContent = '';
      var p2 = document.createElement('p');
      p2.className = 'game-msg';
      p2.setAttribute('role', 'status');
      p2.textContent = text;
      phoneList.appendChild(p2);
      phoneList.appendChild(retryButton('game-retry'));
    }
  }

  function render() {
    if (!games) return;
    var list = sorted(games);
    if (hubGrid) renderHub(list);
    if (phoneList) renderPhone(list);
  }

  /* ---------- share button (same copy-to-clipboard fallback as the invite page) ---------- */
  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '-1000px';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return fallbackCopy(text); });
    }
    return Promise.resolve(fallbackCopy(text));
  }
  function say(text) {
    var box = document.getElementById('flagshipShareMsg');
    if (!box) return;
    box.textContent = text;
    box.hidden = false;
    clearTimeout(box._timer);
    box._timer = setTimeout(function () { box.hidden = true; }, 2600);
  }
  function sharePage(source) {
    var url = location.origin + location.pathname;
    function done() { track('share_result', { app: 'flagship', source: source }); }
    function fallback() {
      copyText(url).then(function (ok) {
        if (ok) { done(); say(t('copied')); }
        else { say(t('shareFail')); }
      });
    }
    if (navigator.share) {
      navigator.share({ title: document.title, url: url }).then(function () { done(); }, function (err) {
        if (err && err.name === 'AbortError') return;
        fallback();
      });
      return;
    }
    fallback();
  }
  Array.prototype.forEach.call(document.querySelectorAll('[data-share-page]'), function (btn) {
    var source = btn.getAttribute('data-share-page') === 'phone' ? 'phone' : 'hub';
    btn.addEventListener('click', function () { sharePage(source); });
  });

  /* ---------- KR/EN switch on the hub re-paints the cards ---------- */
  if (window.MutationObserver) {
    new MutationObserver(function () { if (games) render(); })
      .observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  }

  /* ---------- load the one data file ---------- */
  function load() {
    if (!window.fetch) { showMessage(t('loadFail')); return; }
    window.fetch(DATA_URL, { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (!data || !Array.isArray(data.games)) throw new Error('flagship-games.json has no games[]');
        games = data.games;
        render();
      })
      .catch(function () { track('load_error', { app: 'flagship' }); showMessage(t('loadFail')); });
  }
  load();
})();
