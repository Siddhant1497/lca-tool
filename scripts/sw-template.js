/* SustainHub offline service worker (generated at build: the version and file list are filled in by vite.config.ts).
   - App files are precached on install, so every page works offline after the first visit.
   - Pages: network first (always the latest release when online), cached copy offline.
   - Fonts: cached after first use. Supabase and other APIs are never cached. */
const VERSION = '__VERSION__';
const ASSETS = __ASSETS__;
const CACHE = 'sustainhub-' + VERSION;
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(['./', ...ASSETS])).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('sustainhub-') && k !== CACHE && k !== 'sustainhub-fonts').map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    e.respondWith(caches.open('sustainhub-fonts').then(async (c) => (await c.match(req)) || fetch(req).then((r) => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()); return r; })));
    return;
  }
  if (url.origin !== location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((r) => { if (r.ok) caches.open(CACHE).then((c) => c.put('./', r.clone())); return r; }).catch(async () => (await caches.match('./', { ignoreVary: true })) || Response.error()));
    return;
  }
  e.respondWith(caches.match(req, { ignoreSearch: true, ignoreVary: true }).then((hit) => hit || fetch(req).then((r) => { if (r.ok && url.pathname.includes('/assets/')) { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); } return r; })));
});
