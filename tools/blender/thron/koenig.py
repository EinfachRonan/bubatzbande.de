"""Koenig, Thron und alle Ausruestungen. Jede Schicht wird einzeln gerendert (gleiche Kamera),
das Spiel legt sie uebereinander: thron, umhang, stiefel, robe, kragen, kopf, amulett, krone, zepter, hand, ring."""
from kit import *

HAUT = lambda: mat('#e9a27c', .5, 0, .12, .06, 3, sss=.25, dunkel=.35)
BART = lambda: mat('#f4f1ea', .75, 0, .1, .05, 3, dunkel=.38)
BART2 = lambda: mat('#d3d5de', .75, 0, .1, .05, 3, dunkel=.4)
GEMC = ['#c8ccd4', '#2f86ff', '#b83cff', '#ff2a3e']
AMC = ['#ff2a3e', '#2f86ff', '#22c95c', '#b83cff', '#ffa51c']
ROBE = ['#6d2fc4', '#b8221f', '#2350c8', '#25803c', '#2a2b48', '#e39a14', '#d85a92']
CAPE = ['#5a2596', '#2a7a3c', '#1c3a9c', '#d2431c', '#77767c']
BOOT = ['#6b431f', '#8b93a2', '#642a7c', '#e0a526', '#2c8a48']

def thron():
    r = leer('thron'); H = mat('#4a2a18', .55, 0, .4, .35, 2.2, relief=.25, rskala=7); H2 = mat('#331b10', .6, 0, .35, .3, 2, relief=.25, rskala=7)
    G = GOLD(); P = mat('#8c1622', .85, 0, .15, .1, 3, stoff=.6); P2 = mat('#5f0d18', .85, 0, .1, .1, 3, stoff=.5)
    # Stufe
    St = mat('#5d5668', .85, 0, .5, .3, 3, relief=.4)
    kasten((2.9, 2.3, .16), St, (0, -.2, .08), eltern=r, fase=.05); kasten((2.6, 2.05, .1), G, (0, -.2, .17), eltern=r, fase=.02); kasten((2.52, 2.0, .12), St, (0, -.2, .19), eltern=r, fase=.03)
    kasten((1.7, 1.95, .05), P, (0, -.22, .255), eltern=r, fase=.02)
    for q in (-1, 1): kasten((.06, 1.96, .055), G, (q * .78, -.22, .257), eltern=r, fase=.01)
    # Sitz
    kasten((2.05, 1.7, .5), H, (0, -.1, .98), eltern=r, fase=.06); kasten((2.15, 1.8, .1), G, (0, -.1, 1.24), eltern=r, fase=.03); kasten((2.15, 1.8, .08), G, (0, -.1, .74), eltern=r, fase=.03)
    kugel((.86, .75, .2), P, (0, -.15, 1.32), eltern=r)
    for x in (-.5, 0, .5): stein((.13, .1, .13), edel(['#2f86ff', '#ff2a3e', '#2f86ff'][int(x * 2 + 1)]), (x, -.97, .98), eltern=r); 
    for x in (-.5, 0, .5): ringe(.15, .035, G, (x, -.95, .98), (90, 0, 0), r, 20, 8)
    # Beine: Loewenpranken
    for x in (-.95, .95):
        for y in (-.85, .65):
            rohr([(x, y, .95), (x * 1.04, y - .05, .6), (x, y, .36)], [.17, .12, .15], G, r)
            for k in (-1, 0, 1): kugel((.075, .13, .1), G, (x + k * .1, y - .1, .3), eltern=r, seg=12)
    # Lehne: geschwungener Umriss
    u = [(-1.02, 1.1), (1.02, 1.1), (1.12, 2.6), (1.22, 3.55), (1.02, 3.95), (.72, 3.9), (.5, 4.25), (.2, 4.42), (0, 4.62), (-.2, 4.42), (-.5, 4.25), (-.72, 3.9), (-1.02, 3.95), (-1.22, 3.55), (-1.12, 2.6)]
    platte(u, .26, G, (0, .72, 0), (-5, 0, 0), r, .07)
    platte([(x * .88, 1.1 + (z - 1.1) * .93) for x, z in u], .3, H, (0, .7, .03), (-5, 0, 0), r, .05)
    platte([(x * .72, 1.25 + (z - 1.1) * .82) for x, z in u], .36, P2, (0, .68, .04), (-5, 0, 0), r, .08)
    for i, z in enumerate((1.9, 2.5, 3.1, 3.6)):  # Polster-Knoepfe
        for x in ((-.5, 0, .5) if i % 2 else (-.72, -.25, .25, .72)): kugel((.24, .07, .31), P2, (x * .9, .56 + (z - 1.9) * .09, z), eltern=r, seg=16); kugel(.045, G, (x * .9 + .13, .42 + (z - 1.9) * .09, z + .2), eltern=r, seg=10)
    # Kroenung: Sonne mit Rubin
    for k in range(11):
        a = radians(-10 + k * 20); l = .52 if k % 2 == 0 else .36
        rohr([(cos(a) * .2, .9, 4.35 + sin(a) * .2), (cos(a) * l, .9, 4.35 + sin(a) * l)], [.075, .012], G, r, 6)
    kugel((.3, .16, .3), G, (0, .9, 4.35), eltern=r); stein((.2, .14, .2), edel('#ff2a3e', 1.4), (0, .74, 4.35), eltern=r, f=8)
    for s in (-1, 1):
        kugel(.17, G, (s * 1.12, .88, 4.02), eltern=r); kugel(.07, G, (s * 1.12, .88, 4.22), eltern=r)
        # Armlehnen mit Loewenkopf
        kasten((.3, 1.5, .16), H, (s * 1.12, -.15, 1.86), eltern=r, fase=.05); kasten((.36, 1.5, .07), P, (s * 1.12, -.15, 1.96), eltern=r, fase=.03)
        rohr([(s * 1.14, -.82, 1.2), (s * 1.22, -.95, 1.5), (s * 1.12, -.88, 1.82)], [.11, .1, .13], G, r)
        kugel((.24, .2, .24), G, (s * 1.12, -.98, 1.84), eltern=r); 
        for k in range(9): a = 2 * pi * k / 9; kugel((.09, .08, .09), G, (s * 1.12 + cos(a) * .22, -.93, 1.84 + sin(a) * .22), eltern=r, seg=12)
        kugel((.1, .12, .08), G, (s * 1.12, -1.16, 1.78), eltern=r, seg=12)
        for q in (-1, 1): kugel(.032, edel('#ff2a3e', 1), (s * 1.12 + q * .09, -1.15, 1.9), eltern=r, seg=8)
    return r

def koerper_teile(dick=0, lang=False):
    d = dick
    t = [('k', (0, -.02, 2.0), (.74 + d, .62 + d, .72 + d)), ('k', (0, .06, 2.45), (.66 + d, .46 + d, .48 + d))]
    for s in (-1, 1): t += [('s', (s * .34, -.1, 1.62), (s * .42, -.95, 1.55), .33 + d, .29 + d)]
    return t
def arm(s, r, rh, m, eltern, dick=0, bis=.8):
    a, e, h = Vector((s * .66, .02, 2.66)), Vector((s * 1.06, -.05, 2.2)), Vector((s * 1.1, -.72, 2.12))
    if s > 0: h = Vector((1.1, -.74, 2.22))
    b = e.lerp(h, bis); return rohr([a, a.lerp(e, .55) + Vector((s * .06, 0, .04)), e, e.lerp(b, .5), b], [r * .95, r * 1.08, r, (r + rh) / 2, rh], m, eltern, 16, glatt=6)

def hand(s, eltern, handschuh=None):
    m = handschuh or HAUT(); x = s * 1.1
    if s < 0:
        kugel((.17, .2, .12), m, (x, -.88, 2.1), eltern=eltern)
        for k in range(4): rohr([(x - .12 + k * .08, -1.0, 2.12), (x - .13 + k * .085, -1.13, 2.1), (x - .13 + k * .085, -1.19, 2.0)], [.052, .052, .042], m, eltern, 8)
        rohr([(x + .13, -.88, 2.1), (x + .2, -1.0, 2.05)], [.055, .045], m, eltern, 8)
    else: # Faust um das Zepter
        kugel((.16, .15, .17), m, (x, -.84, 2.24), eltern=eltern)
        for k in range(4): z = 2.36 - k * .085; rohr([(x + .13, -.88, z), (x + .1, -1.09, z), (x - .06, -1.12, z - .01), (x - .12, -1.0, z - .01)], [.055, .06, .055, .045], m, eltern, 8)
        rohr([(x - .12, -.86, 2.38), (x - .06, -1.04, 2.45), (x + .06, -1.09, 2.43)], [.06, .055, .045], m, eltern, 8)

def hand_(q):
    r = leer('hand'); hand(-1 if q == 'L' else 1, r); return r

def kittel():
    r = leer('kittel'); T = mat('#8c7a5e', .95, 0, .15, .25, 5, stoff=.3, relief=.4, rskala=40); D = mat('#6d5d46', .95, 0, .1, .25, 5, relief=.4, rskala=40)
    klumpen(koerper_teile() + [('k', (0, -.35, 1.5), (.66, .7, .24))], T, eltern=r, form=lambda p, n: p + n * .022 * sin(p.x * 16 + p.z * 5))
    for s in (-1, 1):
        arm(s, .25, .2, T, r, bis=.55); arm(s, .15, .12, HAUT(), r, bis=.98)
        rohr([(s * .42, -.98, 1.5), (s * .43, -1.0, 1.05), (s * .44, -1.0, .72)], [.26, .22, .2], D, r, 14)
        rohr([(s * .43, -1.0, .8), (s * .44, -1.0, .36)], [.13, .11], HAUT(), r, 12)
    kasten((.24, .04, .26), mat('#a5562f', .95, 0, .1, .2, 4), (-.42, -.86, 1.86), (-12, 8, 8), r, .02)  # Flicken
    rohr([(cos(a) * .77, -.02 + sin(a) * .66, 1.8) for a in [radians(180 + 15 * k) for k in range(13)]], .05, mat('#c9a86a', .9, 0, .2, .2, 8), r, 8)
    return r
def fuss_nackt():
    r = leer('fuss')
    for s in (-1, 1):
        x = s * .44; kugel((.17, .3, .13), HAUT(), (x, -1.18, .3), eltern=r)
        for k in range(5): kugel(.055 + (.03 if (k == 0) else 0), HAUT(), (x - s * .12 + s * k * .062, -1.45 + k * .02, .27), eltern=r, seg=10)
    return r

def stiefel(v, r_, m=None):
    r = leer('stiefel'); M = metall(r_)
    c = BOOT[v]; L = [mat(c, .5, 0, .35, .25, 4, relief=.2), mat(c, .3, 1, .6, .2, 6), mat(c, .85, 0, .15, .1, 4, stoff=1), mat(c, .22, 1, .6, .1, 5), mat(c, .35, 0, .5, .3, 9, lack=.6, relief=.9, rskala=14)][v]
    for s in (-1, 1):
        x = s * .44
        rohr([(x, -1.0, 1.12), (x, -1.01, .75), (x, -1.03, .4)], [.29, .235, .21], L, r, 18)
        spitz = v in (2, 4)
        kugel((.225, .4, .2), L, (x, -1.2, .34), eltern=r, form=(lambda q: (q.x * (1 - .25 * max(0, -q.y)), q.y, q.z if q.z > -.6 else -.6)))
        if spitz: rohr([(x, -1.5, .3), (x, -1.68, .36), (x, -1.72, .52)], [.12, .07, .02], L, r)
        kasten((.42, .82, .08), mat('#241510', .7) if v != 3 else M, (x, -1.2, .235), eltern=r, fase=.03)
        ringe(.285, .055 if r_ else .035, M if r_ else mat('#c8b28a', .9), (x, -1.0, 1.1), eltern=r)
        if v in (1, 3) or r_ >= 2:  # Schienbeinplatte
            platte([(-.17, -.36), (.17, -.36), (.23, .2), (.12, .34), (0, .44), (-.12, .34), (-.23, .2)], .07, M, (x, -1.27, .78), (0, 0, 0), r, .03, woelb=.9)
            if r_ >= 2: stein((.075, .07, .1), edel(GEMC[r_]), (x, -1.34, .86), eltern=r)
        if v == 4:
            for k in range(3): rohr([(x, -1.22 - k * .1, .5 - k * .03), (x, -1.26 - k * .12, .66 - k * .04)], [.06, .008], mat('#e8d9a0', .5), r, 6)
        if r_ == 3:
            for q in (-1, 1):
                for k in range(3): rohr([(x + q * .2, -.95, .55 + k * .05), (x + q * (.36 + k * .06), -.8, .68 + k * .14)], [.05, .01], GOLD(), r, 6, platt=.4)
        if v == 0 or v == 2: ringe(.235, .035, M, (x, -1.04, .5), eltern=r, s2=8)
    return r

def robe(v, r_):
    r = leer('robe'); c = ROBE[v]; S = mat(c, .8, 0, .18, .08, 2.5, stoff=.7, dunkel=.6); Dk = mat(misch(c, '#000000', .45), .85, 0, .1, .1, 3, stoff=.4)
    M = metall(r_); G = GOLD(); F = mat('#f3eee0', .95, 0, .1, .12, 9, dunkel=.4, relief=.8, rskala=30); FL = mat('#15121a', .95)
    saum = M if r_ else mat(misch(c, '#ffffff', .35), .9)
    def falten(p, n):
        k = max(0, min(1, (1.7 - p.z) / 1.1)); a = math.atan2(p.x, -(p.y + .1))
        return p + Vector((n.x, n.y, n.z * .3)) * (.05 * k * sin(a * 13 + p.z * 1.2) + .014 * sin(p.x * 11 + p.z * 9))
    t = koerper_teile(.03) + [('k', (0, -.4, 1.5), (.7, .72, .26))]
    for s in (-1, 1): t += [('s', (s * .4, -.97, 1.5), (s * .43, -1.0, .72), .33, .33)]
    t += [('s', (0, -.95, 1.45), (0, -.92, .72), .32, .3)]
    klumpen(t, S, voxel=.045, glatt=5, form=falten, eltern=r)
    # Saum unten
    pts = []
    for k in range(25):
        a = pi + pi * k / 24; pts.append((cos(a) * .8, -.95 + sin(a) * .37, .6 + .02 * sin(k * 2.1)))
    if r_ >= 1: rohr(pts, .1 if r_ >= 2 else .055, F if r_ >= 2 else saum, r, 10, platt=1)
    else: rohr(pts, .035, saum, r, 8)
    if r_ >= 2:
        for k in range(2, 24, 3): kugel((.026, .02, .05), FL, (pts[k][0] * 1.02, pts[k][1] - .1, pts[k][2] + (.03 if k % 2 else -.02)), eltern=r, seg=8)
        rohr([(p[0] * .99, p[1], p[2] + .13) for p in pts], .03, M, r, 8)
    # Mittelbahn
    tuch(lambda u, w: ((u - .5) * (.42 + .1 * w), -1.32 + .0 * w + .05 * abs(u - .5) + (.10 if w < .1 else 0) - .02 * sin(u * 9), 1.62 - w * 1.02), Dk, 10, 14, .04, r)
    for q in (-1, 1): rohr([(q * .21, -1.26, 1.62), (q * .235, -1.36, 1.2), (q * .26, -1.35, .62)], .028 + .008 * r_, saum, r, 8)
    if r_ >= 1:
        for k in range(1 + r_): stein((.07 + .012 * r_, .05, .09 + .012 * r_), edel(GEMC[r_]) if r_ > 1 else M, (0, -1.38, 1.36 - k * .24), eltern=r)
    # Aermel mit weiten Stulpen
    for s in (-1, 1):
        arm(s, .29, .3, S, r, bis=.86)
        e = Vector((s * 1.06, -.05, 2.2)); h = Vector((1.1 * s, -.74, 2.22 if s > 0 else 2.12)); m = e.lerp(h, .86); rt = (h - e).to_track_quat('Z', 'Y').to_euler()
        ringe(.27, .075 if r_ >= 2 else .05, F if r_ >= 2 else saum, m, [math.degrees(x) for x in rt], r)
        arm(s, .14, .12, HAUT() if r_ < 3 else M, r, bis=1.02)
    # Guertel
    gz = 1.82; g = [(cos(a) * .8, -.02 + sin(a) * .68, gz - .04 * abs(sin(a))) for a in [radians(180 + 12 * k) for k in range(16)]]
    rohr(g, .07, mat('#3a2212', .6, 0, .4) if r_ < 3 else M, r, 10, platt=.6); 
    ringe(.12, .035, M, (0, -.74, gz - .04), (90, 0, 0), r, 24, 8); stein((.09, .08, .09), edel(GEMC[max(1, r_)]) if r_ else M, (0, -.76, gz - .04), eltern=r)
    # Brustpanzer
    if r_ >= 2:
        platte([(-.52, -.38), (-.3, -.58), (0, -.66), (.3, -.58), (.52, -.38), (.6, .1), (.5, .42), (.2, .5), (-.2, .5), (-.5, .42), (-.6, .1)], .09, M, (0, -.67, 2.38), (-10, 0, 0), r, .04, woelb=.42)
        for q in (-1, 1): rohr([(q * .14, -.72, 2.72), (q * .34, -.7, 2.5), (q * .3, -.72, 2.15), (0, -.78, 1.95)], .03, G if r_ == 3 else metall(1), r, 8)
    # Schulterpanzer: Form je Robe, Metall je Seltenheit
    if r_ >= 1:
        gr = [0, .78, 1, 1.18][r_]
        for s in (-1, 1):
            p = leer('sch', (s * .76, -.04, 2.72), r); p.rotation_euler = (0, s * .55, 0); p.scale = (gr,) * 3
            L = 1 + r_
            for k in range(min(3, L)):
                kugel((.36 - k * .03, .4 - k * .03, .2), M, (s * (.06 + .1 * k), 0, .1 - k * .12), eltern=p, form=lambda q: (q.x, q.y, max(q.z, -.25)))
                ringe(.37 - k * .03, .025, G if r_ != 2 else metall(1), (s * (.06 + .1 * k), 0, .055 - k * .12), eltern=p, s2=8)
            top = (s * .06, -.02, .3)
            if v == 0 and r_ >= 2:
                for k in range(5): a = radians(20 + 35 * k); rohr([(top[0] + cos(a) * .12, -.05, .22 + sin(a) * .1), (top[0] + cos(a) * .3, -.05, .24 + sin(a) * .28)], [.055, .012], M, p, 6)
            if v == 1:
                for k in range(3): rohr([(s * (.02 + k * .13), 0, .26 - k * .05), (s * (.1 + k * .2), -.03, .5 - k * .06), (s * (.12 + k * .25), -.05, .66 - k * .09)], [.08, .05, .006], metall(max(1, r_ - 1)) if r_ < 3 else mat('#3a1416', .4, 1, .6), p, 8)
            if v == 2:
                for k in range(5): a = radians(35 + 28 * k); rohr([(top[0], .02, .2), (top[0] + cos(a) * .34, .06, .2 + sin(a) * .34)], [.06, .075], mat('#8fd6ff', .25, .6, .5, lack=.6), p, 8, platt=.35)
            if v == 3:
                for k in range(4): a = radians(25 + 38 * k); rohr([(top[0], 0, .18), (top[0] + cos(a) * .2, -.04, .22 + sin(a) * .2), (top[0] + cos(a) * .4, .02, .2 + sin(a) * .34)], [.03, .1, .008], mat('#5fc048', .5, 0, .4), p, 8, platt=.3)
            if v == 4: rohr([(top[0] + cos(a) * .22, -.12, .34 + sin(a) * .22) for a in [radians(-40 + 32 * k) * s + (pi if s < 0 else 0) for k in range(9)]], [.01, .035, .055, .07, .075, .07, .055, .035, .01], mat('#e6ecff', .2, 1, .4, glut=.25), p, 8)
            if v == 5:
                kugel((.14, .1, .14), edel('#ffb41c', 1.2), (top[0], -.18, .24), eltern=p)
                for k in range(9): a = radians(40 * k); rohr([(top[0] + cos(a) * .16, -.16, .24 + sin(a) * .16), (top[0] + cos(a) * .31, -.14, .24 + sin(a) * .31)], [.045, .008], G, p, 6)
            if v == 6:
                for q in range(3):
                    for k in range(5): a = radians(72 * k + q * 36); kugel((.09, .05, .11), mat('#ff8fbc', .55, 0, .3, sss=.2), (top[0] + cos(a) * (.15 - q * .05), -.14 - q * .05, .24 + sin(a) * (.15 - q * .05)), (0, 90 - math.degrees(a), 0), p, 12)
            if r_ >= 2 and v in (0, 1, 3): stein((.1, .09, .1), edel(GEMC[r_], 1.4), (s * .1, -.4, .06), eltern=p)
    if r_ == 3:
        for s in (-1, 1): # Knieplatten
            kugel((.24, .14, .22), M, (s * .42, -1.24, 1.42), eltern=r); stein((.09, .08, .09), edel(GEMC[3], 1.3), (s * .42, -1.39, 1.42), eltern=r)
    return r

def umhang(v, r_):
    r = leer('umhang'); c = CAPE[v]; S = mat(c, .85, 0, .15, .1, 2.5, stoff=.7, dunkel=.6) if v != 4 else mat(c, .95, 0, .2, .4, 6, relief=1, rskala=20)
    M = metall(r_)
    def f(u, w, e=0):
        a = (u - .5) * 2; b_ = .8 + .72 * w ** .8 + e; return (a * b_, .42 - .5 * w * abs(a) ** 1.5 - .1 * sin(u * pi * 7) * w - .12 * w, 2.95 - 2.35 * w - .12 * (1 - abs(a)) * w)
    tuch(f, S, 44, 26, .06, r)
    kant = mat('#f3eee0', .95, 0, .1, .12, 9, relief=.8, rskala=30) if r_ >= 2 and v != 4 else M if r_ else mat(misch(c, '#000000', .3), .9)
    for u in (0, 1): rohr([f(u, k / 10) for k in range(11)], .05 + .025 * (r_ >= 2), kant, r, 8)
    rohr([f(k / 24, 1) for k in range(25)], .05 + .025 * (r_ >= 2), kant, r, 8)
    def an(u, w): p = Vector(f(u, w)); return p + Vector((0, -.09, 0))
    rd = random.Random(v * 7 + r_)
    if v == 2:
        for k in range(10 + r_ * 6): u = rd.choice([rd.uniform(.03, .2), rd.uniform(.8, .97)]); kugel(rd.uniform(.022, .045), mat('#fff3b0', .3, glut=2.2), an(u, rd.uniform(.1, .95)), eltern=r, seg=8)
    if v == 3:
        for u in [.02 + .08 * k for k in range(13)]:
            p = Vector(f(u, 1)); rohr([p, p + Vector((.05, -.03, .22)), p + Vector((-.03, -.05, .42 + .1 * sin(u * 40)))], [.12, .09, .008], mat('#ffb52a', .5, glut=1.1), r, 8, platt=.3)
    if v == 1:
        for k in range(9): u = .03 + rd.random() * .16; u = u if k % 2 else 1 - u; p = an(u, .15 + k * .09); rohr([p, p + Vector((.05, -.03, -.09)), p + Vector((.02, 0, -.2))], [.01, .06, .008], mat('#8fdc5a', .6), r, 6, platt=.3)
    if v == 4:
        W = []
        for k in range(70): u = rd.choice([rd.uniform(0, .24), rd.uniform(.76, 1)]); w = rd.uniform(.08, 1); W.append((an(u, w), (rd.uniform(-.3, .3), -.5, -1), .32, .06, .3))
        zotteln(W, mat('#8d8c92', .95, 0, .1, .3, 6), mat('#5c5a62', .95, 0, .1, .3, 6), r)
    return r
def kragen(v, r_):
    r = leer('kragen'); c = CAPE[v]; M = metall(r_)
    if v == 4:
        W = []; rd = random.Random(5)
        for lage in range(3):
            for k in range(22): a = radians(168 + 204 * k / 21); W.append(((cos(a) * (.52 + lage * .09), .0 + sin(a) * (.36 + lage * .05), 2.96 - lage * .09), (cos(a), sin(a) - .2, -.35), .34, .085, .4))
        zotteln(W, mat('#a3a2a8', .95, 0, .1, .3, 6), mat('#66646c', .95, 0, .1, .3, 6), r)
    elif r_ >= 2:
        F = mat('#f3eee0', .95, 0, .1, .1, 9, dunkel=.4); F2 = mat('#ddd6c6', .95, 0, .1, .1, 9, dunkel=.4); W = []
        for lage in range(3):
            for k in range(24): a = radians(172 + 196 * k / 23); W.append(((cos(a) * (.5 + lage * .1), sin(a) * (.34 + lage * .06), 2.98 - lage * .08), (cos(a), sin(a) - .1, -.4), .24, .085, .4))
        zotteln(W, F, F2, r)
    else:
        rohr([(cos(a) * .6, .02 + sin(a) * .42, 2.9) for a in [radians(172 + 196 * k / 14) for k in range(15)]], [.1] * 15, mat(c, .85, 0, .15, .1, 2.5, stoff=.7), r, 12)
    for s in (-1, 1): kugel((.12, .08, .12), M, (s * .52, -.42, 2.78), eltern=r, seg=16); 
    if r_: 
        for s in (-1, 1): stein((.07, .06, .07), edel(GEMC[r_]), (s * .52, -.5, 2.78), eltern=r)
    return r

HZ = 3.32
def kopf(haare=True):
    r = leer('kopf'); H = HAUT(); B, B2 = BART(), BART2()
    klumpen([('k', (0, -.02, HZ), (.52, .5, .56)), ('k', (0, -.25, HZ - .12), (.4, .3, .3)), ('k', (-.3, -.3, HZ - .1), (.17, .16, .15)), ('k', (.3, -.3, HZ - .1), (.17, .16, .15))], H, .05, 5, eltern=r)
    for s in (-1, 1): kugel((.1, .09, .16), H, (s * .54, .0, HZ), (0, s * 12, 0), r)
    R = mat('#e2765c', .45, 0, .1, .05, 3, sss=.3, dunkel=.3)
    kugel((.15, .16, .135), R, (0, -.62, HZ - .03), eltern=r); kugel((.09, .1, .08), R, (-.12, -.55, HZ - .05), eltern=r); kugel((.09, .1, .08), R, (.12, -.55, HZ - .05), eltern=r)
    for s in (-1, 1):
        kugel((.125, .08, .13), mat('#ffffff', .15, 0, 0, 0, dunkel=.25, lack=1), (s * .2, -.455, HZ + .13), eltern=r)
        kugel((.068, .04, .078), mat('#2a6cb8', .2, 0, 0, 0, lack=1), (s * .185, -.52, HZ + .125), eltern=r, seg=16); kugel((.04, .03, .046), mat('#0a0a12', .1, 0, 0, 0, lack=1), (s * .183, -.548, HZ + .125), eltern=r, seg=12)
        kugel(.017, mat('#ffffff', .2, glut=2), (s * .183 - .025, -.578, HZ + .16), eltern=r, seg=8)
        kugel((.145, .09, .075), H, (s * .2, -.46, HZ + .235), (0, s * -14, 0), r)  # Lid
        # buschige Brauen
        zotteln([((s * (.1 + k * .055), -.53 + k * .015, HZ + .27 + .02 * k), (s * 1, -.4, .5 - .1 * k), .22, .062, .35) for k in range(5)], B, B2, r, 3 + s)
    # Haare seitlich
    W = []
    for s in (-1, 1):
        for k in range(9): W.append(((s * .5, .1 - .03 * (k % 3), HZ + .28 - k * .07), (s * 1, -.15, -.5), .5, .1, .55))
    zotteln(W, B, B2, r, 9)
    # Bart in Lagen, unten zuerst
    W = []
    for lage in range(6):
        n = [5, 7, 9, 10, 11, 11][lage]; z = HZ - .62 + lage * .075
        for k in range(n):
            a = (k / (n - 1) - .5) * 2; W.append(((a * (.3 + .035 * lage), -.36 - .12 * (1 - a * a) - .015 * lage + .06 * abs(a), z - .02 * abs(a) + .12 * abs(a) * (lage / 5)), (a * .55, -.55, -.8), [1.05, .98, .85, .72, .55, .4][lage] * (1 - .38 * abs(a)), .115, .3))
    zotteln(W, B, B2, r, 11)
    # Schnurrbart
    for s in (-1, 1):
        for q in range(3): rohr([(s * .03, -.62, HZ - .17 - q * .035), (s * .2, -.66, HZ - .22 - q * .05), (s * .4, -.56, HZ - .24 - q * .05), (s * (.56 - q * .05), -.46, HZ - .12 - q * .08)], [.07, .1, .075, .012], B if q != 1 else B2, r, 10)
    kugel((.13, .05, .05), mat('#7a2a24', .5), (0, -.6, HZ - .3), eltern=r)
    return r
def glatze():
    r = leer('glatze'); W = []; rd = random.Random(4)
    for k in range(34):
        a = 2 * pi * k / 34; e = rd.uniform(.35, .85); W.append(((cos(a) * .42 * cos(e), .02 + sin(a) * .42 * cos(e), HZ + .28 + .3 * sin(e)), (cos(a), sin(a) * .8, .25), .36, .1, .6))
    for k in range(5): W.append((((k - 2) * .08, -.1, HZ + .54), ((k - 2) * .3, -.3, 1), .3, .07, .25))
    zotteln(W, BART(), BART2(), r, 4); return r

def amulett(v, r_, frei=False):
    r = leer('amulett'); M = metall(r_); c = AMC[v]; z = 2.16; y = -1.0
    if not frei:
        for s in (-1, 1):
            K = [(s * .5, -.5, 2.8), (s * .42, -.78, 2.52), (s * .24, -.95, 2.32), (s * .05, y, z + .16)]
            rohr(K, .032 + .006 * r_, M, r, 8)
            for k in range(3): kugel(.055, M, Vector(K[1]).lerp(Vector(K[2]), k / 2.0), eltern=r, seg=10)
    else:
        rohr([(-.05, y, z + .16), (-.38, y, z + .5), (-.42, y, z + .9), (0, y + .05, z + 1.12), (.42, y, z + .9), (.38, y, z + .5), (.05, y, z + .16)], .035, M, r, 8, glatt=6)
    g = .19 + .02 * r_
    kugel((g, .06, g), M, (0, y, z), eltern=r); ringe(g, .035, M, (0, y - .03, z), (90, 0, 0), r, 28, 8)
    E = edel(c, 1.2)
    if v == 0: stein((.14, .12, .14), E, (0, y - .07, z), eltern=r, f=8)
    elif v == 1: stein((.1, .12, .16), E, (0, y - .07, z), eltern=r, f=6)
    elif v == 2: kasten((.18, .12, .2), E, (0, y - .07, z), eltern=r, fase=.04)
    elif v == 3: platte([(0, -.15), (.13, .05), (.07, .13), (0, .08), (-.07, .13), (-.13, .05)], .14, E, (0, y - .07, z), eltern=r, fase=.04)
    else: kugel((.13, .1, .13), E, (0, y - .06, z), eltern=r)
    n = [0, 4, 6, 10][r_]
    for k in range(n):
        a = 2 * pi * k / n + pi / 2; l = .1 + .05 * (r_ == 3) * (k % 2)
        rohr([(cos(a) * g, y, z + sin(a) * g), (cos(a) * (g + l), y, z + sin(a) * (g + l))], [.05, .012], M, r, 6)
    if r_ >= 2: stein((.05, .06, .08), E, (0, y - .02, z - g - .12), eltern=r)
    return r

def ring(v, r_, gross=False):
    r = leer('ring'); M = metall(r_); c = AMC[v]
    if not gross:
        x = -1.23; ringe(.065, .024, M, (x + .085, -1.14, 2.1), (15, 0, 0), r, 18, 8); stein((.06 + .01 * r_, .06, .06 + .01 * r_), edel(c, 1.6), (x + .085, -1.2, 2.16), (-40, 0, 0), r)
        return r
    dreh([(.5, -.12), (.56, -.09), (.58, 0), (.56, .09), (.5, .12), (.46, .08), (.45, 0), (.46, -.08)], M, (0, 0, 0), (90, 0, 0), r, 40, zu=False); 
    kugel((.24, .22, .14), M, (0, 0, .58), eltern=r); E = edel(c, 1)
    o = stein((.22, .26, .22), E, (0, 0, .72), (-90, 0, 0), r, f=[8, 6, 4, 6, 10][v])
    for k in range(4 + r_): a = 2 * pi * k / (4 + r_); rohr([(cos(a) * .18, sin(a) * .18, .56), (cos(a) * .24, sin(a) * .24, .7), (cos(a) * .18, sin(a) * .18, .83)], [.04, .035, .02], M, r, 6)
    if r_ >= 2:
        for s in (-1, 1): stein((.08, .09, .08), E, (s * .4, -.1, .42), (0, 0, 0), r)
    if r_ == 3:
        for s in (-1, 1): rohr([(s * .25, 0, .58), (s * .5, 0, .7), (s * .62, 0, .95)], [.08, .06, .01], M, r, 8)
    return r

def krone(v, r_):
    r = leer('krone', (0, -.02, HZ + .38)); r.rotation_euler = (radians(-7), 0, 0); M = metall(r_); E = lambda q=1.2: edel(GEMC[r_], q) if r_ else M
    T = lambda c: mat(c, .85, 0, .15, .08, 3, stoff=.7); R = .53
    def reif(h=.2, w=1.03): dreh([(R - .04, 0), (R, 0), (R + .035, .02), (R + .02, .05), (R * w, h - .04), (R * w + .035, h - .02), (R * w, h), (R * w - .05, h), (R - .04, 0)], M, eltern=r, seg=48, zu=False)
    def zack(n, h, b_, spitz=None, kugelr=0, off=0, aussen=.06):
        for k in range(n):
            a = 2 * pi * k / n - pi / 2 + off; o = platte([(-b_, 0), (b_, 0), (b_ * .55, h * .5), (0, h), (-b_ * .55, h * .5)], .07, M, (cos(a) * (R + .0), sin(a) * (R + .0), .16), (0, 0, 0), r, .02)
            o.rotation_euler = Euler((aussen * 3, 0, a + pi / 2))
            q_ = R + sin(aussen * 3) * h; p = Vector((cos(a) * q_, sin(a) * q_, .16 + h * cos(aussen * 3)))
            if spitz: stein((.07, .07, .09), spitz, p + Vector((0, 0, .05)), eltern=r)
            elif kugelr: kugel(kugelr, M, p, eltern=r, seg=14)
    def steine(n, g=.075):
        for k in range(n):
            a = 2 * pi * k / n - pi / 2; o = stein((g, .06, g), E(), (cos(a) * (R + .05), sin(a) * (R + .05), .1), eltern=r, f=6 if k % 2 else 8); o.rotation_euler = (0, 0, a + pi / 2)
    if v == 0:
        reif(.22); zack(5 + r_, .3 + .08 * r_, .15, None, .05 + .008 * r_)
        if r_: steine(5 + r_)
        if r_ >= 2: kugel((.47, .47, .34), T(['', '', '#6a1fb0', '#a8121e'][r_]), (0, 0, .2), eltern=r)
        if r_ == 3:
            for k in range(4): a = pi / 4 + k * pi / 2; rohr([(cos(a) * .55, sin(a) * .55, .22), (cos(a) * .52, sin(a) * .52, .55), (cos(a) * .25, sin(a) * .25, .74), (0, 0, .72)], .05, M, r, 8)
            kugel(.12, M, (0, 0, .82), eltern=r); platte([(-.04, 0), (.04, 0), (.04, .1), (.13, .1), (.13, .18), (.04, .18), (.04, .28), (-.04, .28), (-.04, .18), (-.13, .18), (-.13, .1), (-.04, .1)], .07, M, (0, 0, .9), eltern=r, fase=.015); stein(.055, E(2), (0, -.05, 1.04), eltern=r)
    elif v == 1:
        reif(.18); zack(8, .5 + .1 * r_, .1, E(1.5) if r_ else None, .035, aussen=.12)
        if r_ >= 2: zack(8, .25, .08, None, .03, off=pi / 8)
        steine(4, .09)
    elif v == 2:
        A, B = T('#c9242e'), T('#2c5cd0'); reif(.13)
        kugel((.5, .5, .34), A, (0, 0, .12), eltern=r)
        for i, (dx, dy, c) in enumerate(((-1, -.1, A), (1, -.1, B), (.12, -.55, B if r_ % 2 else A), (0, .5, A))):
            P = [(dx * .2, dy * .2, .28), (dx * .5, dy * .5, .6), (dx * .85, dy * .8 - .05, .5), (dx * 1.0, dy * .95 - .1, .12)] if i != 2 else [(0, -.05, .3), (.05, -.1, .75), (.22, -.35, .9), (.3, -.62, .62)]
            rohr(P, [.32, .24, .14, .04], c, r, 16, glatt=6); q = Vector(P[-1]); kugel(.1, GOLD() if r_ >= 2 else M, q + Vector((0, 0, -.06)), eltern=r); kugel((.1, .02, .02), mat('#1a1008', .6), q + Vector((0, -.09, -.08)), eltern=r, seg=8)
        steine(6, .055)
    elif v == 3:
        F = mat('#f4f2ec', .95, 0, .1, .1, 9, dunkel=.4, relief=1, rskala=25); A = T('#c2201f')
        ringe(R - .0, .13, F, (0, 0, .08), eltern=r, sz=1)
        rohr([(0, .02, .08), (0, .04, .42), (.16, .05, .74), (.5, .0, .82), (.8, -.08, .5), (.86, -.1, .22)], [.53, .47, .34, .22, .13, .07], A, r, 22, glatt=7)
        zotteln([((.86, -.1, .18), (cos(a) * cos(e), sin(a) * cos(e), sin(e)), .17, .07, .1) for a in [k * 1.05 for k in range(6)] for e in (-.9, 0, .9)], F, F, r, 5)
        if r_: steine(3 + r_, .075)
        if r_ >= 2: rohr([(-.35 + k * .1, -.44 - .05 * sin(k), .28 + k * .02) for k in range(8)], .025, M, r, 6)
    elif v == 4:
        dreh([(R + .02, -.05), (R + .04, 0), (R + .01, .15), (R * .93, .32), (R * .7, .5), (R * .38, .6), (0.02, .63)], M, eltern=r, seg=40)
        ringe(R + .02, .055, GOLD() if r_ != 2 else metall(1), (0, 0, 0), eltern=r)
        for a in (0, pi / 2): rohr([(cos(a) * (R + .03) * cos(t), sin(a) * (R + .03) * cos(t), .06 + .6 * sin(t)) for t in [pi * k / 12 for k in range(13)]], .045, GOLD() if r_ != 2 else metall(1), r, 8)
        platte([(-.07, .1), (.07, .1), (.05, -.3), (0, -.36), (-.05, -.3)], .06, M, (0, -R - .06, 0), (0, 0, 0), r, .02)
        X = mat('#efe3c2', .4, 0, .3, .25, 5, lack=.3); hl = 1 + .13 * r_
        for s in (-1, 1):
            ringe(.13, .045, GOLD() if r_ else M, (s * .5, 0, .22), (0, 70 * s, 0), r)
            rohr([(s * .48, 0, .22), (s * .78 * hl, -.05, .24), (s * .98 * hl, -.1, .52 * hl), (s * .9 * hl, -.12, .9 * hl)], [.13, .12, .085, .008], X, r, 14, glatt=6)
            if r_ >= 2: ringe(.105, .03, GOLD(), (s * .92 * hl, -.09, .42 * hl), (0, 25 * s, 0), r)
        if r_: stein((.09, .09, .11), E(1.6), (0, -R - .08, .16), eltern=r)
    elif v == 5:
        A = T('#f1e6cc'); B = T('#b8221f' if r_ != 1 else '#2350c8')
        for k in range(5): o = ringe(R - .03 - .045 * abs(k - 2) * .8, .135, A if k % 2 == 0 else B, (0, 0, .02 + k * .1), (8 * (-1) ** k, 9 * (-1) ** k, 0), r)
        kugel((.42, .42, .26), A, (0, 0, .42), eltern=r)
        kugel((.14, .07, .17), M if r_ else GOLD(), (0, -.62, .24), eltern=r); stein((.1, .09, .13), E(1.5), (0, -.69, .24), eltern=r)
        rohr([(0, -.58, .38), (.03, -.6, .75), (.14, -.55, 1.08), (.32, -.5, 1.22)], [.03, .13, .15, .02], T('#ffffff' if r_ < 3 else '#ff5a4a'), r, 12, platt=.3, glatt=6)
        if r_ >= 2: rohr([(cos(a) * (R + .11), sin(a) * (R + .11), .1 + .12 * abs(cos(a * 2))) for a in [radians(180 + 15 * k) for k in range(13)]], .025, M, r, 6)
    elif v == 6:
        W = []; rd = random.Random(4)
        for k in range(30): a = 2 * pi * k / 30; e = rd.uniform(.2, .8); W.append(((cos(a) * .4 * cos(e), sin(a) * .4 * cos(e), -.08 + .3 * sin(e)), (cos(a), sin(a) * .8, .2), .32, .1, .6))
        zotteln(W, BART(), BART2(), r, 4)
        for q in range(1 + (r_ >= 2)): rohr([(cos(a) * (R + .06), sin(a) * (R + .06), .06 + q * .12 + .2 * max(0, -sin(a)) ** 6) for a in [2 * pi * k / 40 for k in range(41)]], .036, M, r, 8, glatt=2)
        for k, s in ((0, 1), (-1, .7), (1, .7), (-2, .5), (2, .5))[:1 + 2 * max(1, r_ - 0) if r_ < 3 else 5]:
            a = -pi / 2 + k * .36; p = (cos(a) * (R + .08), sin(a) * (R + .08), .26 * s + .1); kugel((.13 * s, .05, .17 * s), M, p, eltern=r, seg=16); stein((.095 * s, .09, .13 * s), E(1.6), (p[0], p[1] - .04, p[2]), eltern=r)
    else:
        A = mat('#ffffff', .9, 0, .05, .04, 3, dunkel=.35); dreh([(R + .02, 0), (R + .04, .03), (R + .04, .3), (R, .36)], A, eltern=r, seg=48, welle=lambda a, h: 1 + .012 * sin(a * 22))
        klumpen([('k', (cos(a) * .3, sin(a) * .3, .62), (.33, .33, .28)) for a in [2 * pi * k / 7 for k in range(7)]] + [('k', (0, 0, .75), (.4, .4, .26)), ('k', (0, 0, .4), (.5, .5, .2))], A, .05, 3, eltern=r)
        if r_: ringe(R + .05, .03 + .012 * r_, M, (0, 0, .08), eltern=r)
        if r_ >= 2: steine(6, .07)
        if r_ == 3:
            for s in (-1, 1): platte([(-.05, -.22), (.05, -.22), (.04, .08), (.13, .12), (.13, .3), (.07, .18), (.02, .16), (-.02, .16), (-.07, .18), (-.13, .3), (-.13, .12), (-.04, .08)], .06, M, (s * .1, -.62, .32), (0, s * 28, 0), r, .015)
    return r

def zepter(v, r_):
    r = leer('zepter', (1.1, -1.0, 2.24)); r.rotation_euler = (radians(4), radians(3), 0); M = metall(r_); C = GEMC[r_] if r_ else '#9fb4d8'; E = edel(C, 1.9 if r_ else .6)
    H = mat('#6b431f', .6, 0, .4, .35, 4, relief=.3); holz = v in (2, 3); S = H if holz else M; top = 1.42
    if holz: rohr([(.03, 0, -1.9), (-.03, 0, -1.1), (.03, 0, -.2), (-.02, 0, .6), (0, 0, top)], [.05, .065, .06, .07, .085], S, r, 10)
    else:
        rohr([(0, 0, -1.9), (0, 0, top)], .052, S, r, 12)
        for z in (-1.7, -.9, .32, .9, top - .04): dreh([(.05, -.05), (.095, -.02), (.095, .02), (.05, .05)], GOLD() if r_ >= 1 else M, (0, 0, z), eltern=r, seg=16)
        rohr([(cos(a) * .062, sin(a) * .062, -.32 + a * .02) for a in [k * .8 for k in range(40)]], .018, mat('#5a1020', .7), r, 6, glatt=2)
    kugel(.09, M, (0, 0, -1.92), eltern=r)
    z = top + .26; gr = 1 + .1 * r_; k_ = leer('zkopf', (0, 0, z), r); k_.scale = (gr,) * 3
    if v == 0:
        kugel(.2, E, (0, 0, .04), eltern=k_)
        n = 4 + r_
        for k in range(n): a = 2 * pi * k / n - pi / 2; rohr([(cos(a) * .06, sin(a) * .06, -.24), (cos(a) * .26, sin(a) * .26, -.08), (cos(a) * .23, sin(a) * .23, .14), (cos(a) * .06, sin(a) * .06, .3)], [.05, .045, .04, .02], M, k_, 8)
        kugel(.05, M, (0, 0, .32), eltern=k_)
        if r_ == 3:
            for s in (-1, 1): rohr([(s * .22, 0, -.05), (s * .48, 0, .08), (s * .56, 0, .4)], [.07, .09, .01], M, k_, 8, platt=.35)
    elif v == 1:
        w = .3; platte([(-.06, -.3), (.06, -.3), (.055, -.05), (w, -.09), (w, .09), (.055, .05), (.09, .38), (-.09, .38), (-.055, .05), (-w, .09), (-w, -.09), (-.055, -.05)], .1, M, (0, 0, .06), eltern=k_, fase=.025); stein((.1, .1, .1), E, (0, -.06, .06), eltern=k_)
        if r_ >= 1: ringe(.2, .03, GOLD(), (0, 0, .06), (90, 0, 0), k_)
        if r_ >= 2:
            for p in ((-w, 0, .06), (w, 0, .06), (0, 0, .42)): stein(.07, E, (p[0], -.05, p[2]), eltern=k_)
    elif v == 2:
        for k, (dx, l, w) in enumerate(((0, .62, .14), (-.15, .4, .1), (.15, .44, .1), (.05, .34, .09))[:2 + r_ if r_ < 3 else 4]):
            v_, f = [], []
            for q, h in ((.6, 0), (1, l * .3), (.85, l * .72), (0.01, l)):
                for j in range(6): a = 2 * pi * j / 6; v_.append((cos(a) * w * q, sin(a) * w * q, h))
            for i in range(3):
                for j in range(6): f.append((i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j))
            netz(v_, f, E, False, k_, (dx, -.04 * (k > 0), -.16), (0, dx * 130, 0))
        for s in (-1, 1): rohr([(0, 0, -.3), (s * .2, -.05, -.16), (s * .18, -.08, .1)], [.07, .05, .015], H, k_, 8)
        rohr([(.0, -.05, -.32), (.02, -.18, -.12), (-.03, -.16, .06)], [.06, .045, .015], H, k_, 8)
    elif v == 3:
        W = mat('#ece6d2', .55, 0, .25, .2, 5, dunkel=.75); klumpen([('k', (0, 0, .1), (.24, .25, .22)), ('k', (0, -.1, -.08), (.15, .14, .13))], W, .025, 4, eltern=k_)
        for s in (-1, 1): kugel((.075, .06, .08), mat('#0c0710', .9), (s * .095, -.2, .07), eltern=k_, seg=14); kugel(.04, edel(C if r_ else '#7dff5a', 4), (s * .095, -.235, .07), eltern=k_, seg=10)
        for k in range(4): kasten((.04, .04, .07), W, (-.066 + k * .044, -.225, -.13), eltern=k_, fase=.012)
        ringe(.12, .04, M, (0, 0, -.22), eltern=k_)
        if r_ >= 2:
            for s in (-1, 1): rohr([(s * .18, 0, .22), (s * .4, 0, .34), (s * .4, -.03, .62)], [.07, .06, .008], mat('#4a3a34', .5), k_, 8)
    elif v == 4:
        rohr([(-.27, 0, .1), (-.24, 0, -.12), (0, 0, -.2), (.24, 0, -.12), (.27, 0, .1)], .05, M, k_, 10)
        for x, l in ((-.27, .42), (0, .6), (.27, .42)):
            rohr([(x, 0, -.18 if x == 0 else .05), (x, 0, l - .12)], .045, M, k_, 8); platte([(-.1, 0), (0, .06), (.1, 0), (0, .3)], .06, M, (x, 0, l - .16), eltern=k_, fase=.012)
        stein((.1, .11, .12), E, (0, -.06, -.12), eltern=k_)
    else:
        rohr([(cos(a) * .26, 0, .1 + sin(a) * .26) for a in [radians(50 + 26 * k) for k in range(11)]], [.008, .04, .065, .085, .095, .1, .095, .085, .065, .04, .008], mat('#e6ecff', .18, 1, .4, glut=.35) if r_ < 3 else M, k_, 10, glatt=4)
        p = (.1, -.02, .1); platte([(cos(a) * (.14 if k % 2 == 0 else .06), sin(a) * (.14 if k % 2 == 0 else .06)) for k, a in enumerate([pi / 2 + pi * q / 5 for q in range(10)])], .08, E, p, eltern=k_, fase=.012)
        dreh([(.05, -.05), (.11, 0), (.05, .05)], M, (0, 0, -.22), eltern=k_, seg=16)
    return r
