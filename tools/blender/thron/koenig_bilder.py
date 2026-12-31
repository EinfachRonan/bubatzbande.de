"""python3 koenig_bilder.py <ziel> <teil/anzahl> icons|schichten|gross"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koenig import *
Z, T, ART = sys.argv[1], [int(x) for x in sys.argv[2].split('/')], sys.argv[3]
os.makedirs(Z, exist_ok=True)
N = dict(krone=8, zepter=6, robe=7, umhang=5, stiefel=5, amulett=5, ring=5)
FN = dict(krone=krone, zepter=zepter, robe=robe, umhang=umhang, stiefel=stiefel, amulett=amulett, ring=ring)
jobs = [(s, v, r) for s in N for v in range(N[s]) for r in range(4)]
if len(sys.argv) > 4: jobs = [j for j in jobs if j[0] in sys.argv[4].split(',')]
if ART == 'gross':  # grosse Krone fuer Titel und Vorspann
    neu(); licht(); bpy.context.scene.cycles.samples = 48; krone(0, 3); rahmen(alle(), 12, 0, 1.04, 640, 640); render(f'{Z}/krone.png'); jobs = []
if ART in ('icons', 'gross'):
    for s, v, r in jobs[T[0]::T[1]]:
        neu(); licht(); bpy.context.scene.cycles.samples = 24
        o = FN[s](v, r, True) if s in ('amulett', 'ring') else FN[s](v, r)
        if s == 'umhang': kragen(v, r)
        if s == 'zepter': o.rotation_euler = (0, radians(38), 0)
        rahmen(alle(), {'krone': 14, 'ring': 12, 'stiefel': 24, 'amulett': 0, 'zepter': 0}.get(s, 16), {'stiefel': 38, 'ring': 24}.get(s, 0), 1.06, 128, 128)
        if s == 'zepter':
            c = rahmen(kinder(bpy.data.objects['zkopf']), 0, 0, 1.75, 128, 128); g = c.data.ortho_scale * .19; c.location.x -= g; c.location.z -= g
        render(f'{Z}/{s}{r}_{v}.png')
else:
    # Bildausschnitt je Schicht (Anteil vom Bild: links, rechts, unten, oben), spart Rechenzeit
    B = dict(krone=(.2, .8, .66, 1), zepter=(.55, 1, .1, .95), robe=(.05, .95, .02, .82), umhang=(.02, .98, .02, .78), kragen=(.15, .85, .45, .82), stiefel=(.2, .8, 0, .36), amulett=(.25, .75, .22, .76), ring=(.12, .5, .3, .6))
    jobs = [('basis', n, 0) for n in ('thron', 'kittel', 'fuss', 'kopf', 'glatze', 'handL', 'handR')] + jobs + [('kragen', v, r) for v in range(5) for r in range(4)]
    for s, v, r in jobs[T[0]::T[1]]:
        if os.path.exists(f'{Z}/{s}_{v}_{r}.png' if s != 'basis' else f'{Z}/{v}.png'): continue
        neu(); licht(); sc = kamera(26, 5.7, (0, -.1, 2.32)) and bpy.context.scene; sc.cycles.samples = 32
        th = thron(); ki = kittel() if s != 'robe' and v != 'kittel' else None; ko = kopf() if v != 'kopf' else None
        if s == 'basis': o = th if v == 'thron' else dict(kittel=kittel, fuss=fuss_nackt, kopf=kopf, glatze=glatze, handL=lambda: hand_('L'), handR=lambda: hand_('R'))[v]()
        else: o = kragen(v, r) if s == 'kragen' else FN[s](v, r)
        if s == 'basis' and v == 'thron': fort(ki); fort(ko)
        zeige([q for q in kinder(o) if q.type == 'MESH'], s not in ('zepter', 'umhang'))  # Stab und Umhang ohne Koerperschatten, sonst werden sie schwarz
        if s in B: b = B[s]; sc.render.use_border = True; sc.render.use_crop_to_border = False; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b
        render(f'{Z}/{s}_{v}_{r}.png' if s != 'basis' else f'{Z}/{v}.png')
