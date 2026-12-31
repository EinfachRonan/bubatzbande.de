"""python3 umgebung.py <ziel> name[,name]   Boeden (nahtlos), Podest, Deko, Halle, Burg fuer Koenigsgold"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
Z, NA = sys.argv[1], sys.argv[2].split(','); os.makedirs(Z, exist_ok=True)
rd = random.Random(11); U = rd.uniform

# ---------- nahtlose Boeden: Steine liegen auf einem Torus (Seite L), Kopien ringsum ----------
def zellen(n, L, seed, ruhe=3):
    r = random.Random(seed); P = [(r.uniform(0, L), r.uniform(0, L)) for _ in range(n)]
    def poly(i):
        x, y = P[i]; q = [(x - L / 2, y - L / 2), (x + L / 2, y - L / 2), (x + L / 2, y + L / 2), (x - L / 2, y + L / 2)]
        for j, (a, b) in enumerate(P):
            for ox in (-L, 0, L):
                for oy in (-L, 0, L):
                    if j == i and ox == oy == 0: continue
                    a2, b2 = a + ox, b + oy; nx, ny = a2 - x, b2 - y; d = (nx * (a2 + x) + ny * (b2 + y)) / 2
                    out = []
                    for k in range(len(q)):
                        p1, p2 = q[k], q[(k + 1) % len(q)]; s1, s2 = nx * p1[0] + ny * p1[1] - d, nx * p2[0] + ny * p2[1] - d
                        if s1 <= 0: out.append(p1)
                        if s1 * s2 < 0: t = s1 / (s1 - s2); out.append((p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t))
                    q = out
        return q
    for _ in range(ruhe):
        Q = [poly(i) for i in range(n)]; P[:] = [(sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)) for q in Q]
    return [poly(i) for i in range(n)]
def stueck(q, fuge, h, m, L, r, fase=.05, kipp=.02):
    cx = sum(p[0] for p in q) / len(q); cy = sum(p[1] for p in q) / len(q); of = (r.uniform(-50, 50), r.uniform(-50, 50)); pts = []
    n = len(q)
    for k in range(n):
        a, b = q[k], q[(k + 1) % n]; ln = math.dist(a, b)
        if ln < .05: continue
        for t in ([0, .33, .66] if ln > .5 else [0]):
            x, y = a[0] + (b[0] - a[0]) * t - cx, a[1] + (b[1] - a[1]) * t - cy; d = math.hypot(x, y) or 1; f = max(.1, (d - fuge * r.uniform(.8, 1.6)) / d); pts.append((x * f, y * f))
    n = len(pts); kx, ky = r.uniform(-kipp, kipp), r.uniform(-kipp, kipp)
    v = [(x + of[0], y + of[1], -.4) for x, y in pts] + [(x + of[0], y + of[1], h + x * kx + y * ky) for x, y in pts]
    o = netz(v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, True, None, (cx - of[0], cy - of[1], 0), fase=fase)
    for ox in (-L, 0, L):
        for oy in (-L, 0, L):
            if (ox or oy) and -1.6 < cx + ox < L + 1.6 and -1.6 < cy + oy < L + 1.6:
                c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location.x += ox; c.location.y += oy
    return cx, cy
def kopien(f, x, y, L):
    for ox in (-L, 0, L):
        for oy in (-L, 0, L):
            if -1 < x + ox < L + 1 and -1 < y + oy < L + 1: f(x + ox, y + oy)
def schaedel(x, y, z, s, a, m, k=0):
    e = leer('s', (x, y, z), None); e.rotation_euler = (radians(-50 + k), 0, a); e.scale = (s,) * 3
    kugel((.5, .55, .48), m, (0, .05, .1), eltern=e, seg=20); kasten((.5, .4, .32), m, (0, -.28, -.22), eltern=e, fase=.1, oben=1.15)
    d = mat('#120c10', .9, kante=0, fleck=0)
    for q in (-1, 1): kugel((.14, .1, .15), d, (q * .19, -.45, .04), eltern=e, seg=12)
    kasten((.08, .06, .12), d, (0, -.5, -.13), eltern=e, fase=.02); return e
def knochen(x, y, z, l, a, m):
    e = leer('k', (x, y, z)); e.rotation_euler = (0, 0, a); r = .055
    rohr([(-l / 2, 0, 0), (0, 0, .02), (l / 2, 0, 0)], [r, r * .75, r], m, e, 8)
    for q in (-1, 1):
        for w in (-1, 1): kugel(r * 1.35, m, (q * l / 2, w * r, 0), eltern=e, seg=10)
    return e
def boden(i):
    sc = neu(); L = 8; sc.cycles.samples = 48
    bpy.data.worlds[-1].node_tree.nodes['Background'].inputs[1].default_value = .55
    for n, rot, e, col, an in (('key', (50, 0, -40), 2.6, (1, .95, .86), 6), ('f', (55, 0, 140), .5, (.6, .7, 1), 30)):
        l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.color = col; l.angle = radians(an); o = bpy.data.objects.new(n, l); o.rotation_euler = [radians(a) for a in rot]; sc.collection.objects.link(o)
    r = random.Random(20 + i); bein = mat('#b8ab90', .7, relief=.4)
    def st(c, rel=.55): return mat(misch(c, '#000000', r.choice([0, .1, .2, .3])), .82, 0, .22, .3, r.choice([2, 3]), relief=rel, rskala=r.choice([5, 7]), dunkel=.6)
    grund = lambda c, g=0: kasten((L * 3, L * 3, .1), mat(c, .95, kante=0, fleck=.3 if not g else 0, dunkel=0 if g else .5, glut=g), (L / 2, L / 2, -.3), fase=0)
    if i == 0:   # Gruft: grosse Platten im Verband, Moos in den Fugen
        grund('#1d2018')
        for y in range(5):
            x = (y % 2) * .8; h = L / 5
            while x < L + (y % 2) * .8 - .01:
                w = min(r.choice([1.6, 1.6, 2.4]), L + (y % 2) * .8 - x); 
                if L + (y % 2) * .8 - x - w < .8: w = L + (y % 2) * .8 - x
                stueck([(x, y * h), (x + w, y * h), (x + w, y * h + h), (x, y * h + h)], .055, r.uniform(0, .07), st(r.choice(['#626878', '#565c6e', '#6c7080'])), L, r); x += w
        moos = mat('#4d6a2c', .95, stoff=.6, fleck=.35, relief=.8, rskala=18)
        for _ in range(46):
            y = r.randrange(5) * L / 5 + r.uniform(-.09, .09); x = r.uniform(0, L); s = r.uniform(.05, .17); kopien(lambda a, b: kugel((s * 1.7, s * .8, .06), moos, (a, b, .02), seg=12), x, y, L)
    if i == 1:   # Katakomben: Sandstein, Knochen, Schaedel im Boden
        grund('#3a2c1c')
        for q in zellen(34, L, 5): stueck(q, .06, r.uniform(0, .08), st(r.choice(['#96784f', '#87693f', '#a3875c'])), L, r, .07)
        for _ in range(9): 
            x, y, a, l = r.uniform(0, L), r.uniform(0, L), r.uniform(0, 6), r.uniform(.4, .7); kopien(lambda p, q: knochen(p, q, .1, l, a, bein), x, y, L)
        for _ in range(3): x, y, a = r.uniform(0, L), r.uniform(0, L), r.uniform(-.8, .8); kopien(lambda p, q: schaedel(p, q, .15, .42, a, bein), x, y, L)
    if i == 2:   # Totenreich: dunkler Schiefer, gruen gluehende Risse
        grund('#1f9a6a', .8)
        for k, q in enumerate(zellen(40, L, 9)): stueck(q, .035 if k % 3 else .06, r.uniform(0, .1), st(r.choice(['#33504e', '#2b4446', '#3b5a54'])), L, r, .05)
    if i == 3:   # Hoelle: Basalt ueber Lava
        grund('#ff4a0c', 1.6)
        for k, q in enumerate(zellen(38, L, 14)): stueck(q, .05 if k % 4 else .13, r.uniform(0, .14), st(r.choice(['#4a3230', '#3b2828', '#563a34']), .9), L, r, .07, .05)
    kamera(90, L, (L / 2, L / 2, 0), 768, 768); sc.render.film_transparent = False
    sc.cycles.use_denoising = True; render(f'{Z}/boden{i}.png')

# ---------- Podest (Radius 52 im Spiel = 5.2 hier) ----------
def podest():
    sc = neu(); licht(3, 1.6, .7); sc.cycles.samples = 64; r = random.Random(4)
    def kranz(ri, ra, z0, z1, n, cols, ver=0, fuge=.05):
        for k in range(n):
            a0, a1 = (k + ver) / n * 2 * pi, (k + 1 + ver) / n * 2 * pi; f = fuge / ra; z = z1 + r.uniform(-.03, .03); q = []
            for j in range(5): a = a0 + f + (a1 - a0 - 2 * f) * j / 4; q.append((cos(a) * ra, sin(a) * ra))
            for j in range(5): a = a1 - f - (a1 - a0 - 2 * f) * j / 4; q.append((cos(a) * (ri + fuge), sin(a) * (ri + fuge)))
            m = mat(misch(r.choice(cols), '#000000', r.choice([0, .12, .22])), .8, 0, .3, .28, r.choice([2, 3]), relief=.5, rskala=r.choice([5, 7]))
            nn = len(q); netz([(x, y, z0) for x, y in q] + [(x, y, z) for x, y in q], [tuple(range(nn))[::-1], tuple(range(nn, 2 * nn))] + [(i, (i + 1) % nn, nn + (i + 1) % nn, nn + i) for i in range(nn)], m, True, fase=.05)
    gr = ['#6d6a7c', '#62606f', '#777487']; dreh([(5.1, 0), (5.1, .1)], mat('#17141c', .9), seg=64); dreh([(4.2, 0), (4.2, .5)], mat('#17141c', .9), seg=64)
    kranz(4.15, 5.2, 0, .32, 26, gr); kranz(3.2, 4.25, 0, .66, 20, gr, .4)
    dreh([(3.2, 0), (3.2, .7)], mat('#3c2454', .45, 0, .2, .3, 2, lack=.3), seg=80)
    g = GOLD(); ringe(3.12, .075, g, (0, 0, .72), seg=90); ringe(2.35, .04, g, (0, 0, .7), seg=80); ringe(4.18, .045, g, (0, 0, .5), seg=90)
    for k in range(16):
        a = k / 16 * 2 * pi; e = leer('r', (cos(a) * 2.74, sin(a) * 2.74, .71)); e.rotation_euler = (0, 0, a + pi / 2)
        if k % 2: stein((.13, .05, .19), edel('#c0182c' if k % 4 == 1 else '#2a62e0', .8), rot=(-90, 0, 0), eltern=e, ort=(0, 0, .04)); ringe(.2, .03, g, eltern=e, seg=20)
        else: platte([(-.2, -.12), (.2, -.12), (.26, .16), (.1, .02), (0, .2), (-.1, .02), (-.26, .16)], .05, g, rot=(-90, 0, 0), eltern=e, fase=.01)
    kamera(62, 11.4, (0, 0, 0), 912, 912); render(f'{Z}/podest.png')

def teppich():  # Laeufer, senkrecht nahtlos
    sc = neu(); licht(2.8, .8, .8); sc.cycles.samples = 48; g = GOLD(); L = 4
    kasten((2.1, L * 3, .06), mat('#8f1522', .95, stoff=1, fleck=.22, relief=.25, rskala=40, dunkel=0), (0, 0, 0), fase=.02)
    for q in (-1, 1): kasten((.09, L * 3, .05), g, (q * .9, 0, .03), fase=.02); kasten((.04, L * 3, .05), g, (q * .74, 0, .03), fase=.01)
    for y in range(-3, 4):
        platte([(0, .5), (.34, 0), (0, -.5), (-.34, 0)], .03, g, (0, y * 2, .04), (-90, 0, 0), fase=.01); platte([(0, .4), (.27, 0), (0, -.4), (-.27, 0)], .05, mat('#5c0b18', .9, dunkel=0), (0, y * 2, .04), (-90, 0, 0), fase=.01)
        kugel((.07, .07, .04), g, (0, y * 2 + 1, .04), seg=12)
    kamera(90, L, (0, 0, 0), 220, 384); render(f'{Z}/teppich.png')

# ---------- Deko ----------
ST = lambda c='#6d6a7c': mat(c, .82, 0, .4, .28, 2, relief=.55, rskala=6)
EI = lambda: mat('#4a4650', .4, 1, .7, .25, 6)
BE = lambda: mat('#d9ccac', .65, 0, .4, .22, 4, sss=.1)
def d_feuer():
    dreh([(.62, 0), (.66, .14), (.5, .2), (.4, .3), (.34, 1.5), (.44, 1.62), (.6, 1.7), (.6, 1.8)], ST(), seg=8)
    e = EI(); dreh([(.3, 1.78), (.66, 1.95), (.8, 2.35), (.74, 2.36), (.55, 2.05), (.2, 2.0)], e, seg=20); ringe(.79, .06, GOLD(), (0, 0, 2.34))
    for k in range(8): a = k / 8 * 2 * pi; dreh([(.06, 0), (.07, .12), (.001, .36)], e, (cos(a) * .8, sin(a) * .8, 2.34), seg=8)
    for k in range(9): a = k * .7; kugel((.2, .2, .14), mat('#ff5a10', .8, fleck=0, kante=0, dunkel=0, glut=2.2) if k % 2 else mat('#2a1a16', .9), (cos(a) * .4, sin(a) * .4, 2.24), seg=10)
def d_saeule(b=0):
    m = ST(); kasten((1.7, 1.7, .4), m, (0, 0, .2), fase=.06); kasten((1.4, 1.4, .24), m, (0, 0, .5), fase=.05)
    H = 2.2 if b else 4.6; dreh([(.58, .6), (.54, 1), (.5, H)], ST('#767386'), seg=48, welle=lambda a, t: 1 - .07 * abs(sin(a * 6)))
    if b:
        klumpen([('k', (0, 0, H), (.5, .5, .3)), ('k', (.2, 0, H + .3), (.24, .3, .3))], m, .07, 2, lambda c, n: c + n * noise.noise(c * 3) * .12)
        for x, y, s in ((1.2, -.5, .36), (-1.1, -.7, .28), (.8, -1.1, .22)): klumpen([('k', (x, y, s * .7), (s, s * .9, s * .75))], m, .07, 1, lambda c, n: c + n * noise.noise(c * 3) * .12)
    else:
        kasten((1.3, 1.3, .22), m, (0, 0, H + .1), fase=.05); kasten((1.7, 1.7, .32), m, (0, 0, H + .36), fase=.05); ringe(.55, .07, GOLD(), (0, 0, H - .15))
def d_schaedel():
    r = random.Random(3); b = BE()
    for x, y, z, s, a in ((-.6, .1, .3, .75, .4), (.55, .2, .3, .72, -.5), (0, -.45, .32, .82, .05), (0, .25, .82, .74, -.15)): schaedel(x, y, z, s, a, b, 40)
    for k in range(7): knochen(r.uniform(-1.1, 1.1), r.uniform(-.9, .3), .07, .8, r.uniform(0, 3), b)
def d_knochen():
    r = random.Random(8)
    for k in range(5): knochen(r.uniform(-.5, .5), r.uniform(-.5, .5), .07 + k * .05, .8, r.uniform(0, 3), BE())
def d_grab():
    m = ST('#77788a'); kasten((1.6, .7, .3), m, (0, 0, .15), fase=.05); a = [(-.58, 0), (.58, 0), (.58, 1.4)] + [(.58 * cos(t * pi / 10), 1.4 + .5 * sin(t * pi / 10)) for t in range(1, 10)] + [(-.58, 1.4)]
    platte(a, .34, m, (0, 0, .3), (4, 4, 0), fase=.06); d = mat('#2c2a34', .9)
    kasten((.12, .06, .9), d, (-.08, -.2, 1.35), (4, 4, 0), fase=.01); kasten((.5, .06, .12), d, (-.08, -.2, 1.55), (4, 4, 0), fase=.01)
    mo = mat('#4d6a2c', .95, stoff=.6, fleck=.35, relief=.8, rskala=18)
    for x, y, s in ((-.6, -.35, .2), (.5, -.4, .26), (.1, -.42, .16)): kugel((s * 1.4, s, s * .6), mo, (x, y, .1), seg=12)
def d_kerzen():
    w = mat('#e9dcb8', .5, sss=.3, fleck=.08)
    for x, y, h in ((-.35, 0, .9), (.3, .15, 1.25), (.1, -.35, .55), (-.1, .4, .7)): dreh([(.24, 0), (.17, .1), (.16, h), (.1, h + .02)], w, (x, y, 0), seg=16, welle=lambda a, t: 1 + .06 * sin(a * 5 + t * 6)); rohr([(x, y, h), (x, y, h + .08), (x + .02, y, h + .14)], .015, mat('#201510', .9), seg=6)
def gold_haufen(n=170, R=1.9, H=1.1, seed=2):
    r = random.Random(seed); g = GOLD(); klumpen([('k', (0, 0, 0), (R * .86, R * .7, H * .86))], g, .1, 3)
    for _ in range(n):
        a, d = r.uniform(0, 2 * pi), r.random() ** .55 * R; z = H * math.sqrt(max(0, 1 - (d / R) ** 2)) * .92; dreh([(.17, -.03), (.19, -.02), (.19, .02), (.17, .03), (.13, .03), (.12, .015)], g, (cos(a) * d, sin(a) * d * .82, z), (r.uniform(-50, 50), r.uniform(-50, 50), 0), seg=16)
    for k, c in enumerate(('#d01a30', '#2a62e0', '#1fa050', '#a040e0')): a = k * 1.7 - 2.2; stein((.2, .14, .2), edel(c), (cos(a) * R * .55, sin(a) * R * .5, H * .85), (r.uniform(-40, 0), r.uniform(-40, 40), 0))
def d_gold(): gold_haufen()
def d_muenze():
    g = GOLD(); dreh([(.8, -.11), (.92, -.08), (.92, .08), (.8, .11), (.76, .11), (.74, .05)], g, rot=(90, 0, 0), seg=48); dreh([(.75, -.07), (.75, .07)], mat('#d98f14', .4, 1, .2, .1), rot=(90, 0, 0), seg=40)
    platte([(-.42, -.3), (.42, -.3), (.52, .3), (.22, .02), (0, .42), (-.22, .02), (-.52, .3)], .12, g, (0, -.1, 0), fase=.03)
def truhe(auf):
    h, e, g = mat('#6e4020', .6, 0, .4, .3, 5, relief=.4), EI(), GOLD(); kasten((2.4, 1.5, 1.1), h, (0, 0, .6), fase=.05)
    for x in (-1.05, 0, 1.05): kasten((.22, 1.58, 1.16), g, (x, 0, .6), fase=.03)
    kasten((2.5, 1.6, .16), g, (0, 0, .1), fase=.03); kasten((2.5, 1.6, .14), g, (0, 0, 1.12), fase=.03)
    d = leer('d', (0, .75, 1.2)); d.rotation_euler = (radians(-78 if auf else 0), 0, 0); pr = lambda r: [(cos(a * pi / 14) * r, sin(a * pi / 14) * r * .8) for a in range(15)]
    for x, w, m, r in ((0, 2.36, h, .75), (-1.05, .22, g, .8), (0, .22, g, .8), (1.05, .22, g, .8)): platte(pr(r), w, m, (x, -.75, 0), (0, 0, 90), d, .03)
    kasten((.5, .14, .5), g, (0, -.84, 1.1 if not auf else .85), fase=.05); kugel((.09, .06, .12), mat('#1a1210', .9), (0, -.92, 1.08 if not auf else .85), seg=12)
    if auf:
        r = random.Random(5); klumpen([('k', (0, 0, 1.05), (1.05, .62, .5))], g, .08, 2)
        for _ in range(60): x, y = r.uniform(-1, 1), r.uniform(-.6, .55); dreh([(.15, -.03), (.17, 0), (.15, .03)], g, (x, y, 1.12 + .42 * math.sqrt(max(0, 1 - x * x * .95 - y * y * 2))), (r.uniform(-50, 50), r.uniform(-50, 50), 0), seg=14)
def d_burg():
    m, d, g = ST('#8d8a9c'), mat('#3a4f9a', .6, 0, .5, .25, 3), GOLD(); f = mat('#ffc24a', .5, kante=0, fleck=0, dunkel=0, glut=1.6)
    def turm(x, y, r, h, s=1):
        dreh([(r * 1.12, 0), (r, .3), (r, h), (r * 1.22, h + .2), (r * 1.22, h + .45)], m, (x, y, 0), seg=20)
        for k in range(8): a = k / 8 * 2 * pi; kasten((r * .42, r * .3, .22), m, (x + cos(a) * r * 1.08, y + sin(a) * r * 1.08, h + .54), (0, 0, math.degrees(a) + 90), fase=.03)
        dreh([(r * 1.05, h + .4), (r * .95, h + .5), (.03, h + .5 + r * 2.6 * s)], d, (x, y, 0), seg=20); kugel(.08, g, (x, y, h + .5 + r * 2.6 * s))
        kasten((.2, .1, .4), f, (x, y - r, h * .72), fase=.04)
    kasten((3.4, 1.4, 1.7), m, (0, .2, .85), fase=.05)
    for x in range(-3, 4): kasten((.3, 1.45, .26), m, (x * .5, .2, 1.82), fase=.03)
    turm(-1.9, -.1, .62, 2.3); turm(1.9, -.1, .62, 2.3); turm(-.95, .9, .5, 3.1); turm(.95, .9, .5, 3.1); turm(0, 1.1, .78, 3.7, 1.05)
    platte([(-.5, 0), (.5, 0), (.5, .75)] + [(.5 * cos(t * pi / 8), .75 + .45 * sin(t * pi / 8)) for t in range(1, 8)] + [(-.5, .75)], .2, mat('#5a3418', .7, relief=.4), (0, -.5, 0), fase=.03)
    for q in (-1, 1): platte([(-.2, 0), (0, -.18), (.2, 0), (.2, .9), (-.2, .9)], .04, mat('#b01c2c', .8, stoff=.6), (q * 1.1, -.56, .7), fase=.01)
DEKO = dict(feuer=(d_feuer, 30, 160, 256), saeule=(d_saeule, 30, 192, 448), bruch=(lambda: d_saeule(1), 30, 256, 288), schaedel=(d_schaedel, 30, 192, 160), knochen=(d_knochen, 50, 128, 112), grab=(d_grab, 30, 144, 192), kerzen=(d_kerzen, 30, 128, 160), goldhaufen=(d_gold, 26, 288, 192), muenze=(d_muenze, 8, 96, 96), truhe=(lambda: truhe(0), 26, 256, 224), truhe_auf=(lambda: truhe(1), 26, 256, 300), burg=(d_burg, 14, 420, 460))
def deko(n):
    sc = neu(); licht(3.4, 3.2, .9); sc.cycles.samples = 48; f, el, w, h = DEKO[n]; f(); rahmen(alle(), el, 0, 1.04, w, h); render(f'{Z}/{n}.png')

# ---------- Thronsaal als Hintergrund fuers Menue ----------
def halle():
    sc = neu(); sc.cycles.samples = 96; sc.render.film_transparent = False; g = GOLD()
    bpy.data.worlds[-1].node_tree.nodes['Background'].inputs[0].default_value = (.04, .035, .07, 1); bpy.data.worlds[-1].node_tree.nodes['Background'].inputs[1].default_value = .55
    st = [ST(c) for c in ('#5a566a', '#504c60', '#656176')]; r = random.Random(6)
    for y in range(-4, 9):
        for x in range(-8, 9): kasten((1.94, 1.94, .3), r.choice(st), (x * 2, y * 2, -.15), fase=.05)
    for z in range(17):
        for x in range(-8, 9): kasten((2.36, .6, 1.16), r.choice(st), (x * 2.4 + (z % 2) * 1.2, 15, z * 1.2 + .6), fase=.06)
    for q in (-1, 1):
        for y in (-1, 4, 9, 13):
            x = q * 5.6; m = st[0]; kasten((1.9, 1.9, .5), m, (x, y, .25), fase=.07); dreh([(.72, .5), (.66, 1), (.6, 7.5)], st[2], (x, y, 0), seg=48, welle=lambda a, t: 1 - .07 * abs(sin(a * 6))); ringe(.7, .09, g, (x, y, .8)); ringe(.66, .09, g, (x, y, 6.6)); kasten((1.9, 1.9, .5), m, (x, y, 7.7), fase=.06)
        for y in (1.5, 6.5, 11.5):
            x = q * 5.6; bogen = [(x + 0, y - 2.5 + 5 * t / 12, 7.9 + 1.7 * sin(pi * t / 12)) for t in range(13)]; rohr(bogen, .42, st[1], seg=8)
        # Banner
        for x, y in ((q * 3.1, 14.6),):
            rohr([(x - 1.05, y - .1, 8.1), (x, y - .1, 8.1), (x + 1.05, y - .1, 8.1)], .07, g)
            tuch(lambda u, v, x=x, y=y: (x - .9 + 1.8 * u, y - .08 - .12 * sin(u * 9 + v * 2), 8.05 - v * (4.6 + .8 * (1 - abs(u * 2 - 1)))), mat('#8f1522', .9, stoff=1, fleck=.15), dicke=.05)
            platte([(-.5, -.3), (.5, -.3), (.62, .36), (.25, .05), (0, .5), (-.25, .05), (-.62, .36)], .06, g, (x, y - .3, 5.8), fase=.02)
        for y in (3, 10):
            e = leer('b', (q * 3.4, y, 0)); n0 = set(bpy.context.scene.objects); d_feuer()
            for o in set(bpy.context.scene.objects) - n0:
                if not o.parent: o.parent = e
            l = bpy.data.lights.new('f', 'POINT'); l.energy = 520; l.color = (1, .55, .22); l.shadow_soft_size = .5; o = bpy.data.objects.new('f', l); o.location = (q * 3.4, y - .2, 3.6); sc.collection.objects.link(o)
        n0 = set(bpy.context.scene.objects); gold_haufen(120, 1.8, 1.0, 3 + q); e = leer('g', (q * 3.2, 12.4, 0))
        for o in set(bpy.context.scene.objects) - n0:
            if not o.parent and o is not e: o.parent = e
    # Rosettenfenster
    fw = mat('#5f86ff', .3, kante=0, fleck=0, dunkel=0, glut=1.5); dreh([(1.7, 0), (1.7, .1)], fw, (0, 14.7, 8.2), (90, 0, 0), seg=40); ringe(1.75, .2, st[2], (0, 14.6, 8.2), (90, 0, 0)); 
    for k in range(6): a = k * pi / 3; rohr([(0, 14.55, 8.2), (cos(a) * .9, 14.55, 8.2 + sin(a) * .9), (cos(a) * 1.75, 14.55, 8.2 + sin(a) * 1.75)], .07, st[2])
    ringe(.7, .08, g, (0, 14.5, 8.2), (90, 0, 0))
    te = mat('#8f1522', .95, stoff=1, fleck=.2, relief=.3, rskala=30); kasten((2.6, 26, .06), te, (0, 2, .04), fase=.02)
    for q in (-1, 1): kasten((.12, 26, .06), g, (q * 1.12, 2, .06), fase=.02)
    for k in range(3): kasten((6 - k * .9, 3 - k * .7, .36), st[2], (0, 13 + k * .3, .18 + k * .36), fase=.06)
    kasten((2.4, 3, .05), te, (0, 12.9, 1.1), fase=.02)
    l = bpy.data.lights.new('m', 'SPOT'); l.energy = 5200; l.color = (.6, .72, 1); l.spot_size = radians(60); l.shadow_soft_size = .8; o = bpy.data.objects.new('m', l); o.location = (0, 2, 13); o.rotation_euler = (radians(38), 0, 0); sc.collection.objects.link(o)
    c = kamera(90, 1, (0, 0, 0), 1600, 1000); c.data.type = 'PERSP'; c.data.lens = 26; c.location = (0, -8.5, 3.6); c.rotation_euler = (radians(92), 0, 0); render(f'{Z}/halle.png')

for n in NA:
    if n.startswith('boden'): boden(int(n[5]))
    elif n in DEKO: deko(n)
    else: globals()[n]()
    print('ok', n, flush=True)
