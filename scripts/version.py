#!/usr/bin/env python3
"""Setzt eine der beiden Startseiten ein: python3 scripts/version.py a   (oder b)
Kopiert versionen/<a|b>/ nach site/ und trägt den Namen der Seite überall ein.
Anderer Name: --name "Neuer Name" --os "Neuer Name 98" (os = Name des PCs, nur Version a). --ziel: anderer Ordner zum Testen."""
import argparse, json, pathlib, re, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
a = argparse.ArgumentParser(); a.add_argument('version', choices=['a', 'b']); a.add_argument('--name'); a.add_argument('--os'); a.add_argument('--ziel', default=str(ROOT / 'site'))
a = a.parse_args(); src = ROOT / 'versionen' / a.version; ziel = pathlib.Path(a.ziel)
S = json.loads((src / 'seite.json').read_text('utf-8')); name = a.name or S['name']; pc = a.os or S.get('os', name)
for f in sorted(src.rglob('*')):
    if f.is_dir() or f.name == 'seite.json': continue
    z = ziel / f.relative_to(src); z.parent.mkdir(parents=True, exist_ok=True)
    if f.suffix in ('.html', '.json', '.css', '.js'):
        z.write_text(f.read_text('utf-8').replace('%NAME%', name).replace('%OS%', pc), 'utf-8')
    else: shutil.copyfile(f, z)
b = ziel / 'bb.js'; t, n = re.subn(r"const SEITE = '[^']*'", lambda _: "const SEITE = '" + name.replace("'", "’") + "'", b.read_text('utf-8'), count=1)
assert n == 1; b.write_text(t, 'utf-8')
print(f'Version {a.version} als „{name}“ in {ziel}')
