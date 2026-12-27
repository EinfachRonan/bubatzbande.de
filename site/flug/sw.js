// Offline-Speicher für Überflieger (nur GitHub-Pages-App). Große Dateien mit ?v= kommen direkt aus dem Speicher:
// ändert sich modelle.js, dann ?v= in index.html UND hier hochzählen. Der Spielstand liegt getrennt davon im Gerät (localStorage).
const C = 'uf-2', GROSS = ['three.min.js?v=128', 'modelle.js?v=2'];
const FILES = ['./', 'index.html', 'grafik.js?v=032', 'welt.js?v=032', 'spiel.js?v=032', 'manifest.webmanifest', 'lilita.woff2', 'nunito.woff2', 'flieger-1.png', 'flieger-2.png', 'flieger-3.png', 'flieger-4.png', 'icon-180.png', 'icon-192.png', 'icon-512.png'].concat(GROSS);
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(FILES.map(f => new Request(f, { cache: f.includes('?v=') ? 'default' : 'no-cache' })))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('uf-') && k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const netz = () => fetch(e.request, { cache: 'no-cache' }).then(r => { if (r.ok) { const k = r.clone(); caches.open(C).then(c => c.put(e.request, k)); } return r; });
  if (u.search.startsWith('?v=')) { e.respondWith(caches.match(e.request).then(r => r || netz())); return; }
  // Erst das Netz (für Updates), sonst der Speicher
  e.respondWith(netz().catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || (e.request.mode === 'navigate' ? caches.match('index.html') : Response.error()))));
});
