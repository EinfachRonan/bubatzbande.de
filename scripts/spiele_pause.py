#!/usr/bin/env python3
"""Ersetzt beim Deploy die Seiten aller pausierten Spiele durch scripts/pause.html.

Welche Spiele pausieren, steht in site/spiele-aktiv.js (false = Pause).
Läuft NUR in den Deploy-Workflows (STRATO + GitHub Pages) auf deren Arbeitskopie, nie committen:
der echte Spiele-Code bleibt im Repo, und beim nächsten Deploy mit true ist das Spiel wieder da.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'
MIT = {'thron': ['kg']}              # Königsgold: die Offline-App pausiert mit
BLEIBT = {'ernte/studio'}            # Charakter-Studio ist kein Spiel

txt = (SITE / 'spiele-aktiv.js').read_text(encoding='utf-8')
aktiv = json.loads(re.search(r'window\.AKTIV\s*=\s*(\{.*?\})\s*;', txt, re.S).group(1))
if not all(isinstance(v, bool) for v in aktiv.values()):
    sys.exit('spiele-aktiv.js: nur true oder false erlaubt')
fehlt = [d for d in aktiv if not (SITE / d / 'index.html').is_file()]
if fehlt:
    sys.exit('spiele-aktiv.js: kein Spiel unter site/ für ' + ', '.join(fehlt))

vorlage = (ROOT / 'scripts' / 'pause.html').read_text(encoding='utf-8')
aus = [d for d, an in aktiv.items() if not an]
n = 0
for d in aus:
    for ordner in [d] + MIT.get(d, []):
        for f in sorted((SITE / ordner).rglob('*.html')):
            rel = f.parent.relative_to(SITE)
            if rel.as_posix() in BLEIBT:
                continue
            f.write_text(vorlage.replace('{{ROOT}}', '../' * len(rel.parts)), encoding='utf-8')
            n += 1
print(f'{len(aus)} Spiele pausiert ({n} Seiten):', ', '.join(aus) or '–')
