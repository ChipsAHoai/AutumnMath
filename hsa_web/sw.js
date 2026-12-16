// Lets the app open with no connection. Always tries the network first so updates show up right
// away, and falls back to the saved copy when offline. Google API calls are never cached.
const CACHE = 'hsa-receipts-v1';
const SHELL = ['./', 'index.html', 'style.css', 'config.js', 'manifest.webmanifest', 'icons/icon-180.png',
  'icons/icon-192.png', 'js/model.js', 'js/parser.js', 'js/pdf.js', 'js/db.js', 'js/google.js',
  'js/uploader.js', 'js/ocr.js', 'js/lock.js', 'js/app.js'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  const ownFile = url.origin === location.origin && url.pathname.startsWith(new URL('./', location).pathname);
  const textReader = url.hostname === 'cdn.jsdelivr.net';
  if (!ownFile && !textReader) return;
  e.respondWith(
    fetch(e.request).then(res => {
      if (res.ok) {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(ownFile ? new Request(url.origin + url.pathname) : e.request, copy));
      }
      return res;
    }).catch(() => caches.match(ownFile ? url.origin + url.pathname : e.request)
      .then(hit => hit || (e.request.mode === 'navigate' ? caches.match('./') : Response.error())))
  );
});
