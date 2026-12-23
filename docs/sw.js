// Mein Wortschatz offline worker. Version: cb3f1b9e4b32
// The app and its data are kept on the device, so it opens and works without internet.
// AI, GitHub and LanguageTool requests always go straight to the network.
const V = 'mw-cb3f1b9e4b32', LIB = 'mw-lib-2';
const CORE = ["./", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png", "icons/favicon-32.png", "grammar.json?v=26", "extras.json?v=26", "dict.json?v=26"];
const SCOPE = new URL(self.registration.scope);
const isShell = u => u.origin === SCOPE.origin && (u.pathname === SCOPE.pathname || u.pathname === SCOPE.pathname + 'index.html');
self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const c = await caches.open(V);
    for (const u of CORE) {
      // data files carry their version in the address: reuse a copy an older version of the app already has
      if (u.includes('?v=')) { const old = await caches.match(u); if (old) { await c.put(u, old); continue; } }
      const res = await fetch(new Request(u, { cache: 'reload' }));
      if (!res.ok) throw new Error('could not fetch ' + u);
      await c.put(u, res);
    }
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', e => {
  // only this app's old caches (other sites on the same github.io address keep theirs)
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('mw-') && k !== V && k !== LIB).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
const LIBS = /^(cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)$/;
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || r.url.includes('/version.txt')) return;
  const u = new URL(r.url);
  if (u.origin === self.location.origin) {
    if (r.mode === 'navigate') {
      // the page: try the network for a fresh version (3 s), otherwise the copy on the device
      e.respondWith((async () => {
        const c = await caches.open(V);
        const net = fetch(r).then(res => {
          if (!res.ok) throw res;
          // only the app page itself replaces the offline copy (not a data file or README opened in a tab)
          if (isShell(u) && (res.headers.get('content-type') || '').includes('text/html')) c.put('./', res.clone());
          return res;
        });
        const late = new Promise(res => setTimeout(res, 3000)).then(() => isShell(u) ? c.match('./') : null);
        try { return (await Promise.race([net, late])) || await net; }
        catch (err) {
          // another address inside the app's folder that failed (mistyped, or offline): go to the app itself,
          // because the app's relative links only work from its own folder
          if (!isShell(u)) return Response.redirect(SCOPE.href, 302);
          return (await c.match('./')) || (err instanceof Response ? err : Response.error());
        }
      })());
      return;
    }
    // data files carry their version in the address, so the copy on the device is always right;
    // offline with a version the device never got, an older copy is better than nothing
    e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); } return res; })
      .catch(() => caches.match(r, { ignoreSearch: true }).then(h => h || Response.error()))));
    return;
  }
  if (LIBS.test(u.hostname)) {
    // libraries and fonts: kept after the first good download (they load with CORS, so a failed one is never kept)
    e.respondWith(caches.open(LIB).then(c => c.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; }))));
  }
});
