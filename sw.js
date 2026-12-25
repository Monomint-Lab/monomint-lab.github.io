/* MonoMint hub — offline shell (v2.0.0, PRD §6-1).
   Registered by assets/hub.js with scope "/". The origin also serves five other
   sites (/Monomint.xxx/ paths), and some of them register their own, narrower service
   workers; this one never answers for their paths, so their pages behave
   exactly as before. Same-origin GET on the hub's own paths only — GA4 and
   AdSense (other origins) are never cached or touched.
     pages (HTML)  network first → cached copy → /offline.html
     files         cached copy at once, refreshed in the background
   Caches are named "mm-hub-*" so the other sites' caches are never deleted. */
'use strict';
var VERSION = '2.0.11';
var SHELL_CACHE = 'mm-hub-shell-v' + VERSION;
var PAGE_CACHE = 'mm-hub-pages-v1';
var PAGE_MAX = 30;
var SHELL = [
  '/',
  '/offline.html',
  '/apps.json',
  '/flagship-games.json',
  '/assets/hub.js?v=2.0.11',
  '/assets/flagship.js?v=1.2.0',
  '/favicon.svg',
  '/manifest.webmanifest'
];
var HUB_EXACT = ['/', '/index.html', '/offline.html', '/apps.json', '/flagship-games.json', '/manifest.webmanifest',
  '/favicon.svg', '/privacy.html', '/terms.html', '/pickle-invite.html'];
var HUB_PREFIX = ['/assets/', '/blog/'];

function isHubPath(path) {
  if (HUB_EXACT.indexOf(path) >= 0) return true;
  for (var i = 0; i < HUB_PREFIX.length; i++) if (path.indexOf(HUB_PREFIX[i]) === 0) return true;
  return false;
}

self.addEventListener('install', function (ev) {
  ev.waitUntil(caches.open(SHELL_CACHE).then(function (c) {
    return c.addAll(SHELL.map(function (u) { return new Request(u, { cache: 'reload' }); }));
  }));
});

self.addEventListener('activate', function (ev) {
  var keep = [SHELL_CACHE, PAGE_CACHE];
  ev.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) {
      return k.indexOf('mm-hub-') === 0 && keep.indexOf(k) < 0;
    }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('message', function (ev) {
  if (ev.data && ev.data.type === 'SKIP_WAITING') self.skipWaiting();
});

function trim(cache) {
  return cache.keys().then(function (keys) {
    if (keys.length <= PAGE_MAX) return;
    return Promise.all(keys.slice(0, keys.length - PAGE_MAX).map(function (k) { return cache.delete(k); }));
  });
}

function page(req) {
  return fetch(req).then(function (res) {
    if (res && res.ok && res.type === 'basic') {
      var copy = res.clone();
      caches.open(PAGE_CACHE).then(function (c) { return c.put(req, copy).then(function () { return trim(c); }); });
    }
    return res;
  })['catch'](function () {
    return caches.match(req, { ignoreSearch: true }).then(function (hit) {
      return hit || caches.match('/offline.html');
    });
  });
}

function file(req, ev) {
  return caches.match(req).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res && res.ok && res.type === 'basic') {
        var copy = res.clone();
        caches.open(SHELL_CACHE).then(function (c) { return c.put(req, copy); });
      }
      return res;
    });
    if (hit) { ev.waitUntil(net['catch'](function () {})); return hit; }
    return net;
  });
}

self.addEventListener('fetch', function (ev) {
  var req = ev.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin || !isHubPath(url.pathname)) return;
  if (req.mode === 'navigate') { ev.respondWith(page(req)); return; }
  ev.respondWith(file(req, ev));
});
