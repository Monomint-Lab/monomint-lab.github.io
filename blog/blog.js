/* MonoMint blog — listing language + filters, and the tool-CTA event.
   No framework, no dependency, no network. Runs on /blog/ and on every post. */
(function () {
  var KEY_LANG = 'monomint.blog.lang';      // listing language (ko|en)
  var KEY_FILTER = 'monomint.blog.filter';  // {"cat":"...","lang":"..."}

  function read(key, fallback) {
    try { return localStorage.getItem(key) || fallback; } catch (e) { return fallback; }
  }
  function write(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* private mode: ignore */ }
  }
  function setLang(lang) {
    document.documentElement.lang = lang;
    document.querySelectorAll('[data-setlang]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-setlang') === lang));
      b.classList.toggle('is-on', b.getAttribute('data-setlang') === lang);
    });
    document.querySelectorAll('[data-en]').forEach(function (el) {
      var ko = el.getAttribute('data-ko');
      if (ko === null) { el.setAttribute('data-ko', el.innerHTML); }
      var en = el.getAttribute('data-en');
      if (el.hasAttribute('data-en-html')) { el.innerHTML = lang === 'en' ? en : el.getAttribute('data-ko'); }
      else { el.textContent = lang === 'en' ? en : el.getAttribute('data-ko'); }
    });
    document.querySelectorAll('[data-en-aria]').forEach(function (el) {
      if (!el.hasAttribute('data-ko-aria')) { el.setAttribute('data-ko-aria', el.getAttribute('aria-label') || ''); }
      el.setAttribute('aria-label', lang === 'en' ? el.getAttribute('data-en-aria') : el.getAttribute('data-ko-aria'));
    });
  }

  // ---------- listing: language switch ----------
  var langs = document.querySelectorAll('[data-setlang]');
  if (langs.length) {
    var urlLang = (/[?&]lang=(en|ko)/.exec(location.search) || [])[1];
    var start = urlLang || read(KEY_LANG, document.documentElement.lang === 'en' ? 'en' : 'ko');
    setLang(start);
    langs.forEach(function (b) {
      b.addEventListener('click', function () {
        var lang = b.getAttribute('data-setlang');
        write(KEY_LANG, lang);
        setLang(lang);
        var u = new URL(location.href);
        u.searchParams.set('lang', lang);
        history.replaceState(null, '', u);
      });
    });
  }

  // ---------- listing: category / language filters ----------
  var list = document.getElementById('post-list');
  if (list) {
    var state = { cat: 'all', lang: 'all' };
    try { state = Object.assign(state, JSON.parse(read(KEY_FILTER, '{}'))); } catch (e) { /* ignore */ }
    var chips = Array.prototype.slice.call(document.querySelectorAll('[data-filter]'));
    var count = document.getElementById('post-count');

    // A chip with no listed post behind it (an empty category or language) is hidden,
    // and a saved filter pointing at one falls back to 전체. Counted from the rendered
    // cards, so a new post brings its chip back on the next load with no other edit.
    var posts = Array.prototype.slice.call(list.querySelectorAll('.post'));
    chips.forEach(function (c) {
      var k = c.getAttribute('data-filter');
      var v = c.getAttribute('data-value');
      var matched = posts.filter(function (p) {
        return v === 'all' || p.getAttribute('data-' + k) === v;
      }).length;
      c.hidden = matched === 0;
      if (!matched && state[k] === v) { state[k] = 'all'; }
    });

    function apply() {
      var shown = 0;
      list.querySelectorAll('.post').forEach(function (p) {
        var ok = (state.cat === 'all' || p.getAttribute('data-cat') === state.cat) &&
                 (state.lang === 'all' || p.getAttribute('data-lang') === state.lang);
        p.hidden = !ok;
        if (ok) { shown++; }
      });
      chips.forEach(function (c) {
        var k = c.getAttribute('data-filter');
        c.setAttribute('aria-pressed', String(state[k] === c.getAttribute('data-value')));
      });
      var empty = document.getElementById('post-empty');
      if (empty) { empty.hidden = shown !== 0; }
      if (count) {
        var ko = document.documentElement.lang !== 'en';
        count.textContent = ko ? shown + '편' : shown + (shown === 1 ? ' post' : ' posts');
      }
      write(KEY_FILTER, JSON.stringify(state));
    }

    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        state[c.getAttribute('data-filter')] = c.getAttribute('data-value');
        apply();
      });
    });
    apply();
  }

  // ---------- tool CTA click (GA4) ----------
  document.querySelectorAll('[data-cta="tool"]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (typeof window.gtag === 'function') {
        window.gtag('event', 'blog_cta_click', {
          tool: a.getAttribute('data-tool') || '',
          slug: a.getAttribute('data-slug') || '',
          pos: a.getAttribute('data-pos') || ''
        });
      }
    });
  });
})();
