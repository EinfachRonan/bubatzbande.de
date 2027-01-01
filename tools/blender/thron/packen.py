"""python3 packen.py <render-ordner> <site/thron/bilder>   alles zuschneiden, zu Bildboegen packen (webp) + daten.js"""
import sys, os, glob, json, math, random
from PIL import Image, ImageFilter, ImageChops
import numpy as np
Q, Z = sys.argv[1], sys.argv[2]; os.makedirs(Z + '/k', exist_ok=True); D = {}
def lade(p, f=1):
    a = Image.open(p).convert('RGBA')
    if f != 1:  # vormultipliziert verkleinern, damit keine dunklen Raender entstehen
        a = a.convert('RGBa').resize((round(a.width * f), round(a.height * f)), Image.LANCZOS).convert('RGBA')
    return a
def schnitt(a):
    b = a.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox() or (0, 0, 1, 1); return a.crop(b), b
def bogen(teile, breite):  # Regalpacker; teile: [(schluessel, bild)] -> bild, {schluessel: (x, y)}
    P, x, y, h = {}, 0, 0, 0
    for k, a in sorted(teile, key=lambda t: -t[1].height):
        if x + a.width + 2 > breite: x, y, h = 0, y + h + 2, 0
        P[k] = (x, y); x += a.width + 2; h = max(h, a.height)
    o = Image.new('RGBA', (breite, y + h))
    for k, a in teile: o.paste(a, P[k])
    return o, P
def web(a, n, q=84): a.save(f'{Z}/{n}.webp', quality=q, method=6, alpha_quality=88)
# --- Gegner ---
L = dict(skel=(3.4, 176, 1.15), zomb=(3.0, 160, 1.0), bat=(2.9, 152, 1.05), ghost=(2.9, 152, 1.05), ghoul=(3.2, 168, .95), knight=(3.4, 176, 1.15), mummy=(3.0, 160, 1.0), wraith=(3.1, 160, 1.1), golem=(4.6, 240, 1.3), necro=(3.4, 176, 1.2), hound=(3.4, 176, .8),
    boss=(6.6, 320, 1.9), bplague=(5.2, 256, 1.5), bvamp=(6.0, 288, 2.0), blich=(5.8, 288, 2.0), bdrag=(7.4, 352, 1.5))
def gegner(namen, datei, f, br):
    T, M = [], {}
    for n in namen:
        for r in 'vh':
            for i in range(12): a, b = schnitt(lade(f'{Q}/geg/{n}_{r}{i}.png', f)); T.append(((n, r, i), a)); M[n, r, i] = b
    o, P = bogen(T, br); web(o, datei, 84); A = {k: a for k, a in T}
    for n in namen:
        sk, px, zm = L[n]; mx, my = px * f / 2, px * f / 2 + zm * math.cos(math.radians(30)) * px * f / sk
        D.setdefault('g', {})[n] = dict(b=datei, p=round(px * f / sk, 2), **{r: [[*P[n, r, i], A[n, r, i].width, A[n, r, i].height, round(M[n, r, i][0] - mx, 1), round(M[n, r, i][1] - my, 1)] for i in range(12)] for r in 'vh'})
gegner([n for n in L if n[0] != 'b' or n == 'bat'], 'gegner', .8, 2000)
for n in ('boss', 'bplague', 'bvamp', 'blich', 'bdrag'): gegner([n], n, .9, 1800)
# --- Koenig: jede Schicht einzeln (es werden nur die angelegten geladen) ---
D['k'] = {}
for p in glob.glob(f'{Q}/lay/*.png'):
    n = os.path.basename(p)[:-4]; a, b = schnitt(lade(p)); a.save(f'{Z}/k/{n}.webp', quality=84, method=6, alpha_quality=88); D['k'][n] = [b[0], b[1]]
# --- Symbole und Ausruestung ---
def gitter(pfade, datei, g, sp):
    o = Image.new('RGBA', (g * sp, g * math.ceil(len(pfade) / sp))); N = {}
    for i, p in enumerate(pfade): a = lade(p); a.thumbnail((g - 2, g - 2), Image.LANCZOS); o.paste(a, (i % sp * g + (g - a.width) // 2, i // sp * g + (g - a.height) // 2)); N[os.path.basename(p)[:-4]] = i
    web(o, datei, 86); D[datei] = dict(g=g, s=sp, n=N)
gitter(sorted(p for p in glob.glob(f'{Q}/sym/*.png') if 'fx_' not in p), 'symbole', 96, 10); gitter(sorted(glob.glob(f'{Q}/icons/*.png')), 'ruestung', 128, 14)
# --- Deko + Zauber-Teile ---
T, M = [], {}
for p in sorted(glob.glob(f'{Q}/sym/fx_*.png')) + [f'{Q}/umg/{n}.png' for n in 'feuer saeule bruch schaedel knochen grab kerzen goldhaufen muenze truhe truhe_auf burg'.split()]:
    a, _ = schnitt(lade(p)); T.append((os.path.basename(p)[:-4], a))
o, P = bogen(T, 1100); web(o, 'deko', 86); D['d'] = {k: [*P[k], a.width, a.height] for k, a in T}
# --- Boeden: Glut lebendig machen (nahtloses Rauschen), Podest, Teppich, Halle ---
rs = np.random.RandomState(3)
def rausch(n, k):
    s = np.zeros((n, n)); X, Y = np.meshgrid(np.arange(n) / n, np.arange(n) / n)
    for _ in range(14): i, j = rs.randint(-k, k + 1, 2); s += np.sin(2 * np.pi * (i * X + j * Y) + rs.rand() * 7)
    s = (s - s.min()) / (s.max() - s.min()); return s
for i in range(4):
    a = np.asarray(Image.open(f'{Q}/umg/boden{i}.png').convert('RGB')).astype(float); n = a.shape[0]
    if i >= 2:
        sat = (a.max(2) - a.min(2)) / 255; m = np.clip((sat - .22) / .25, 0, 1)[..., None]; r = rausch(n, 5)[..., None]; r2 = rausch(n, 3)[..., None]
        glut = a * (.35 + .8 * r) + (np.array([255, 190, 60]) if i == 3 else np.array([120, 255, 190])) * (np.clip(r - .62, 0, 1) * 1.6); a = a * (1 - m) + glut * m
        w = np.asarray(Image.fromarray(np.tile((m[..., 0] * r[..., 0] * 255).astype('uint8'), (3, 3))).filter(ImageFilter.GaussianBlur(11)))[n:2 * n, n:2 * n, None] / 255.
        a += w * (np.array([255, 90, 20]) if i == 3 else np.array([40, 200, 130])) * .55
    a *= .86 + .28 * rausch(n, 2)[..., None]; web(Image.fromarray(np.clip(a, 0, 255).astype('uint8')), f'boden{i}', 90)
web(schnitt(lade(f'{Q}/umg/burg.png'))[0], 'burg', 86); web(schnitt(lade(f'{Q}/umg/krone.png'))[0], 'krone', 88); web(lade(f'{Q}/umg/podest.png'), 'podest', 86); web(Image.open(f'{Q}/umg/teppich.png').convert('RGB'), 'teppich', 84)
# Halle: Flammen aus weichen Leuchtpunkten in die Feuerschalen malen
h = np.asarray(Image.open(f'{Q}/umg/halle.png').convert('RGB')).astype(float); Y, X = np.mgrid[0:h.shape[0], 0:h.shape[1]]; r = random.Random(5)
def punkt(x, y, rad, c, a):
    global h
    d = np.clip(1 - np.hypot(X - x, Y - y) / rad, 0, 1)[..., None] ** 1.6 * a; h = 255 - (255 - h) * (1 - d * np.array(c) / 255)
for x, y, g in ((468, 668, 1), (592, 618, .64), (1018, 618, .64), (1152, 668, 1)):
    punkt(x, y - 60 * g, 230 * g, (255, 130, 40), .42)
    for k in range(46): t = k / 46; punkt(x + math.sin(k * 2.4) * 34 * g * (1 - t) * (.4 + r.random()), y - t * (90 + 70 * r.random()) * g, (30 * (1 - t) + 7) * g, (255, 225, 140) if t < .25 else (255, 160, 45) if t < .6 else (240, 80, 20), .5 * (1 - t * .5))
Image.fromarray(np.clip(h, 0, 255).astype('uint8')).save(f'{Z}/halle.webp', quality=84, method=6)
open(f'{Z}/daten.js', 'w').write('// erzeugt von tools/blender/thron/packen.py\nconst BD=' + json.dumps(D, separators=(',', ':')) + ';\n')
