/* MonoMint hub 2.0 — search, favourites, recent, install, offline (PRD §6-1).
   The twelve static cards stay exactly as written (D17); this file only adds to
   them. No framework, no network calls besides /apps.json on the same origin.
   Saved on this device only:
     monomint.favs.v1    ["slug", …]              favourites, in the order added
     monomint.recent.v1  [{"slug":…,"ts":…}, …]   newest first, at most 8 */
(function () {
  'use strict';
  var FAVS = 'monomint.favs.v1';
  var RECENT = 'monomint.recent.v1';
  var RECENT_MAX = 8;
  var doc = document;
  var root = doc.documentElement;

  var T = {
    ko: {
      add: '즐겨찾기에 추가', remove: '즐겨찾기에서 빼기',
      total: '게임·도구 {n}개', shown: '{n}개 중 {m}개',
      noFav: '아직 즐겨찾기가 없어요. 카드 오른쪽 위 별을 눌러 추가하세요.',
      noHit: '맞는 도구가 없어요. 다른 말로 찾아보세요.',
      game: '게임', tool: '도구'
    },
    en: {
      add: 'Add to favourites', remove: 'Remove from favourites',
      total: '{n} games & tools', shown: '{m} of {n}',
      noFav: 'No favourites yet. Tap the star at the top right of a card.',
      noHit: 'Nothing matches. Try another word.',
      game: 'Game', tool: 'Tool'
    }
  };
  function lang() { return root.lang === 'en' ? 'en' : 'ko'; }
  function t(key, vars) {
    var s = T[lang()][key];
    if (vars) Object.keys(vars).forEach(function (k) { s = s.replace('{' + k + '}', vars[k]); });
    return s;
  }
  function $(id) { return doc.getElementById(id); }
  function load(key) {
    try { var v = JSON.parse(localStorage.getItem(key) || '[]'); return Array.isArray(v) ? v : []; }
    catch (e) { return []; }
  }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {}
  }
  function norm(s) { return String(s || '').toLowerCase().replace(/\s+/g, ' ').trim(); }

  /* ---------- catalogue: from the static cards, then apps.json tags ---------- */
  var cards = Array.prototype.slice.call(doc.querySelectorAll('#tools article.card[data-slug]'));
  if (!cards.length) return;
  var apps = {};
  cards.forEach(function (card) {
    var h3 = card.querySelector('h3');
    var no = card.querySelector('.no span');
    var desc = card.querySelector('.desc');
    var open = card.querySelector('a.chip--open');
    var kind = card.getAttribute('data-kind') || 'tool';
    var ko = h3 ? (h3.dataset.ko || h3.textContent) : '';
    apps[card.getAttribute('data-slug')] = {
      card: card, kind: kind,
      name: { ko: ko.trim(), en: ((h3 && h3.getAttribute('data-en')) || ko).trim() },
      href: open ? open.getAttribute('href') : '#tools',
      hay: norm([ko, h3 && h3.getAttribute('data-en'),
        no && (no.dataset.ko || no.textContent), no && no.getAttribute('data-en'),
        desc && (desc.dataset.ko || desc.textContent), desc && desc.getAttribute('data-en'),
        T.ko[kind], T.en[kind]].join(' '))
    };
  });
  function known(slug) { return Object.prototype.hasOwnProperty.call(apps, slug); }

  if (window.fetch) {
    fetch('/apps.json', { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (!data || !Array.isArray(data.apps)) return;
        data.apps.forEach(function (a) {
          if (!a || !known(a.slug)) return;
          var tags = a.tags || {};
          apps[a.slug].hay += ' ' + norm([].concat(tags.ko || [], tags.en || []).join(' '));
        });
        if (query) applyFilter();
      })['catch'](function () {});
  }

  /* ---------- favourites + recent ---------- */
  var favs = load(FAVS).filter(function (s) { return typeof s === 'string' && known(s); });
  var recent = load(RECENT).filter(function (r) { return r && known(r.slug) && typeof r.ts === 'number'; }).slice(0, RECENT_MAX);

  var STAR = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3.2l2.7 5.5 6 .9-4.35 4.25 1.03 6-5.38-2.83-5.38 2.83 1.03-6L3.3 9.6l6-.9z"/></svg>';
  cards.forEach(function (card) {
    var b = doc.createElement('button');
    b.type = 'button';
    b.className = 'fav';
    b.innerHTML = STAR;
    b.setAttribute('data-fav', card.getAttribute('data-slug'));
    card.appendChild(b);
  });

  function isFav(slug) { return favs.indexOf(slug) >= 0; }
  function toggleFav(slug) {
    if (isFav(slug)) favs = favs.filter(function (s) { return s !== slug; });
    else favs.push(slug);
    save(FAVS, favs);
    render();
  }
  function touch(slug) {
    if (!known(slug)) return;
    recent = [{ slug: slug, ts: Date.now() }].concat(recent.filter(function (r) { return r.slug !== slug; })).slice(0, RECENT_MAX);
    save(RECENT, recent);
  }

  doc.addEventListener('click', function (ev) {
    var el = ev.target;
    var fav = el.closest && el.closest('button.fav');
    if (fav) { toggleFav(fav.getAttribute('data-fav')); return; }
    var a = el.closest && el.closest('a[href]');
    if (!a) return;
    var host = a.closest('[data-slug]');
    if (host) touch(host.getAttribute('data-slug'));
  });
  doc.addEventListener('auxclick', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    var host = a && a.closest('[data-slug]');
    if (host) touch(host.getAttribute('data-slug'));
  });

  function listItems(ul, slugs) {
    ul.textContent = '';
    slugs.forEach(function (slug) {
      var app = apps[slug];
      var li = doc.createElement('li');
      var a = doc.createElement('a');
      a.className = 'mine-link';
      a.href = app.href;
      a.setAttribute('data-slug', slug);
      var k = doc.createElement('span');
      k.className = 'mine-kind';
      k.textContent = t(app.kind);
      var n = doc.createElement('span');
      n.textContent = app.name[lang()];
      a.appendChild(k);
      a.appendChild(n);
      li.appendChild(a);
      ul.appendChild(li);
    });
  }

  function renderMine() {
    var box = $('mine');
    if (!box) return;
    var r = recent.map(function (x) { return x.slug; });
    $('mineFavs').hidden = !favs.length;
    $('mineRecent').hidden = !r.length;
    listItems($('favList'), favs);
    listItems($('recentList'), r);
    box.hidden = !favs.length && !r.length;
  }

  /* ---------- search + filter ---------- */
  var input = $('hubSearch');
  var query = '';
  var filter = 'all';
  var chips = Array.prototype.slice.call(doc.querySelectorAll('[data-hubfilter]'));

  function applyFilter() {
    var words = norm(query).split(' ').filter(Boolean);
    var shown = 0;
    cards.forEach(function (card) {
      var slug = card.getAttribute('data-slug');
      var app = apps[slug];
      var ok = (filter === 'all' || (filter === 'fav' ? isFav(slug) : app.kind === filter)) &&
        words.every(function (w) { return app.hay.indexOf(w) >= 0; });
      card.hidden = !ok;
      if (ok) shown++;
    });
    Array.prototype.forEach.call(doc.querySelectorAll('#tools .group-head'), function (g) {
      var any = false, el = g.nextElementSibling;
      while (el && !el.classList.contains('group-head')) {
        if (el.matches('article.card') && !el.hidden) any = true;
        el = el.nextElementSibling;
      }
      g.hidden = !any;
    });
    var total = cards.length;
    var filtered = filter !== 'all' || words.length > 0;
    $('hubCount').textContent = filtered ? t('shown', { n: total, m: shown }) : t('total', { n: total });
    var empty = $('hubEmpty');
    empty.hidden = shown > 0;
    $('hubEmptyText').textContent = filter === 'fav' && !favs.length && !words.length ? t('noFav') : t('noHit');
  }

  function setFilter(f) {
    filter = f;
    chips.forEach(function (c) { c.setAttribute('aria-pressed', c.getAttribute('data-hubfilter') === f ? 'true' : 'false'); });
    applyFilter();
  }
  chips.forEach(function (c) {
    c.addEventListener('click', function () { setFilter(c.getAttribute('data-hubfilter')); });
  });
  function reset() {
    query = '';
    if (input) input.value = '';
    setFilter('all');
  }
  if (input) {
    input.addEventListener('input', function () { query = input.value; applyFilter(); });
    input.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape') { ev.preventDefault(); reset(); }
    });
  }
  var resetBtn = $('hubReset');
  if (resetBtn) resetBtn.addEventListener('click', function () { reset(); if (input) input.focus(); });
  doc.addEventListener('keydown', function (ev) {
    if (ev.key !== '/' || ev.metaKey || ev.ctrlKey || ev.altKey || !input) return;
    var tag = (ev.target.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' || ev.target.isContentEditable) return;
    ev.preventDefault();
    input.focus();
    try { input.scrollIntoView({ block: 'center' }); } catch (e) {}
  });

  /* ---------- labels that follow the KR/EN switch ---------- */
  function relabel() {
    var L = lang();
    if (input) input.placeholder = input.getAttribute(L === 'en' ? 'data-en-ph' : 'data-ko-ph') || '';
    Array.prototype.forEach.call(doc.querySelectorAll('button.fav'), function (b) {
      var slug = b.getAttribute('data-fav');
      var on = isFav(slug);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.setAttribute('aria-label', (on ? t('remove') : t('add')) + ': ' + apps[slug].name[L]);
      b.title = on ? t('remove') : t('add');
    });
  }
  function render() { relabel(); renderMine(); applyFilter(); }
  if (window.MutationObserver) {
    new MutationObserver(render).observe(root, { attributes: true, attributeFilter: ['lang'] });
  }
  var clear = $('recentClear');
  if (clear) clear.addEventListener('click', function () { recent = []; save(RECENT, recent); renderMine(); });

  /* ---------- install ---------- */
  var standalone = (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
  var installBtn = $('installBtn');
  var iosHint = $('iosHint');
  var deferred = null;
  var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (installBtn && !standalone) {
    window.addEventListener('beforeinstallprompt', function (ev) {
      ev.preventDefault();
      deferred = ev;
      installBtn.hidden = false;
    });
    window.addEventListener('appinstalled', function () { installBtn.hidden = true; deferred = null; });
    if (ios) installBtn.hidden = false;
    installBtn.addEventListener('click', function () {
      if (deferred) {
        deferred.prompt();
        deferred.userChoice.then(function () { deferred = null; installBtn.hidden = true; });
      } else if (iosHint) {
        iosHint.hidden = !iosHint.hidden;
        installBtn.setAttribute('aria-expanded', iosHint.hidden ? 'false' : 'true');
      }
    });
  }

  /* ---------- service worker + update toast ---------- */
  var secure = location.protocol === 'https:' || /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  if ('serviceWorker' in navigator && secure) {
    var toast = $('swToast');
    var reloading = false;
    var showToast = function (worker) {
      if (!toast || !navigator.serviceWorker.controller) return;
      toast.hidden = false;
      $('swReload').onclick = function () { reloading = true; worker.postMessage({ type: 'SKIP_WAITING' }); };
    };
    navigator.serviceWorker.addEventListener('controllerchange', function () {
      if (reloading) location.reload();
    });
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('/sw.js', { scope: '/' }).then(function (reg) {
        if (reg.waiting) showToast(reg.waiting);
        reg.addEventListener('updatefound', function () {
          var w = reg.installing;
          if (!w) return;
          w.addEventListener('statechange', function () { if (w.state === 'installed') showToast(w); });
        });
      })['catch'](function () {});
    });
  }

  render();
})();
