// Offline-Speicher für Kerkerzeit (nur GitHub-Pages-App). Modelle, Texturen und Schriften kommen direkt aus dem Speicher:
// ändert sich etwas in m/ oder t/, dann C hochzählen. Spielstand und Einstellungen liegen getrennt im Gerät (localStorage).
const C = 'kz-030';
const CODE = ["./", "index.html", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png", "GLTFLoader.js", "SkeletonUtils.js", "figuren.js", "held.js", "kampf.js", "klang.js", "mechanik.js", "meshopt_decoder.js", "spiel.js", "three.min.js", "welt.js"];
const GROSS = ["alegreya-sans-latin-500.woff2", "alegreya-sans-latin-800.woff2", "m/atropos.glb", "m/bordun.glb", "m/cantor.glb", "m/corvin.glb", "m/eulchor.glb", "m/fledder.glb", "m/geigling.glb", "m/gloeckner.glb", "m/kampan.glb", "m/kerker.glb", "m/kerker.json", "m/metronom.glb", "m/nyxara.glb", "m/orgrimm.glb", "m/teile.glb", "m/vesper.glb", "m/waffen.glb", "pirata-one-latin-400.woff2", "t/bein-f.webp", "t/bein-n.webp", "t/bein-o.webp", "t/boden-f.webp", "t/boden-n.webp", "t/boden-o.webp", "t/feder-f.webp", "t/feder-n.webp", "t/feder-o.webp", "t/fels-f.webp", "t/fels-n.webp", "t/fels-o.webp", "t/glut-e.webp", "t/grotte-f.webp", "t/grotte-n.webp", "t/grotte-o.webp", "t/holz-f.webp", "t/holz-n.webp", "t/holz-o.webp", "t/leder-f.webp", "t/leder-n.webp", "t/leder-o.webp", "t/licht.webp", "t/mauer-f.webp", "t/mauer-n.webp", "t/mauer-o.webp", "t/metall-f.webp", "t/metall-n.webp", "t/metall-o.webp", "t/schale-f.webp", "t/schale-n.webp", "t/schale-o.webp", "t/stoff-f.webp", "t/stoff-n.webp", "t/stoff-o.webp"];
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(CODE.concat(GROSS).map(f => new Request(f, { cache: 'no-cache' })))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('kz-') && k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const netz = () => fetch(e.request, { cache: 'no-cache' }).then(r => { if (r.ok) { const k = r.clone(); caches.open(C).then(c => c.put(e.request, k)); } return r; });
  if (/\/(m|t)\/|\.woff2$/.test(u.pathname)) { e.respondWith(caches.open(C).then(c => c.match(e.request)).then(r => r || netz())); return; }
  // Code erst aus dem Netz (für Updates), sonst aus dem Speicher
  e.respondWith(netz().catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || (e.request.mode === 'navigate' ? caches.match('index.html') : Response.error()))));
});
