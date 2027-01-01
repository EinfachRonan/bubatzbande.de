#!/usr/bin/env python3
"""Baut aus site/thron/index.html die Offline-App von Königsgold nach site/kg/.

Die Offline-App läuft ohne bubatzbande.de (z. B. auf GitHub Pages) und nach dem
ersten Öffnen auch komplett ohne Internet. Der Spielstand bleibt auf dem Gerät.
Wird automatisch im GitHub-Pages-Workflow ausgeführt, kann aber auch von Hand
laufen: python3 scripts/kg_offline.py
"""
import hashlib
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'site' / 'thron' / 'index.html'
OUT = ROOT / 'site' / 'kg'

s = SRC.read_text(encoding='utf-8')
# Kein Konto-System: bb.js weglassen
s = re.sub(r'<script src="\.\./bb\.js[^"]*"></script>', '', s)
# Kein Link zur Startseite
s = s.replace("location.href = '../'", "toast('Offline-App – Spielstand sichern unter 🏆 Trophäen')")
head = ('<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="apple-touch-icon" href="icon-180.png">\n'
        '<meta name="apple-mobile-web-app-title" content="Königsgold">\n'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black">\n'
        '<meta name="theme-color" content="#120a20">\n')
s = s.replace('</title>', '</title>\n' + head, 1)
s = s.replace('</body>', "<script>if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});</script>\n</body>", 1)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'index.html').write_text(s, encoding='utf-8')
# Bilder (aus Blender), Schriften und Musik mitnehmen
for o in ('bilder', 'schrift', 'musik'):
    if (SRC.parent / o).exists():
        shutil.rmtree(OUT / o, ignore_errors=True)
        shutil.copytree(SRC.parent / o, OUT / o)
dat = sorted(p for o in ('bilder', 'schrift', 'musik') for p in (OUT / o).rglob('*') if p.suffix in ('.webp', '.js', '.woff2', '.mp3'))
mus = [p.relative_to(OUT).as_posix() for p in dat]
(OUT / 'manifest.webmanifest').write_text(json.dumps({
    'name': 'Königsgold', 'short_name': 'Königsgold', 'start_url': './', 'scope': './',
    'display': 'standalone', 'background_color': '#120a20', 'theme_color': '#120a20',
    'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
              {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]
}, ensure_ascii=False, indent=2), encoding='utf-8')
ver = hashlib.sha1(s.encode() + b''.join(p.read_bytes() for p in dat)).hexdigest()[:10]
(OUT / 'sw.js').write_text(f"""// Offline-Speicher für Königsgold – Version {ver}
const C = 'kg-{ver}', FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'].concat({json.dumps(mus)});
self.addEventListener('install', e => {{ e.waitUntil(caches.open(C).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
// Erst das Netz versuchen (für Updates), sonst aus dem Speicher – so läuft es auch ohne Internet
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => {{ const k = r.clone(); caches.open(C).then(c => c.put(e.request, k)); return r; }})
    .catch(() => caches.match(e.request, {{ ignoreSearch: true }}).then(r => r || caches.match('index.html'))));
}});
""", encoding='utf-8')
print('Offline-App gebaut:', OUT, ver)
