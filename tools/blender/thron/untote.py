"""Alle Untoten und Bosse. Jede Figur: bau() -> Gelenke, pose(G, t, art) mit art 'geh' (t 0..1) oder 'hau' (t 0..1)."""
from kit import *
R = radians
KN = lambda: mat('#e9e0c6', .6, 0, .3, .22, 4, dunkel=.75)
KNA = lambda: mat('#cdbf9c', .65, 0, .3, .3, 4, dunkel=.8)
STAHL = lambda: mat('#7f8894', .4, 1, .7, .35, 5)
ROST = lambda: mat('#8d6a52', .6, .7, .7, .5, 5)
LEDER = lambda c='#4a2f1c': mat(c, .65, 0, .3, .25, 4)
AUGE = lambda c, g=6: mat(c, .3, glut=g, fleck=0, kante=0, dunkel=0)
SCHW = lambda: mat('#120c14', .9, 0, 0, 0, dunkel=0)

def rig(hz=1.0, bb=.17, sz=.62, sb=.36, kz=.3, ol=.42, ob=.38, vor=0):
    """hz Huefthoehe, bb Beinabstand, sz Schulter ueber Huefte, sb Schulterbreite, kz Kopf ueber Schulter, ol Oberschenkel, ob Oberarm"""
    G = {}; G['w'] = leer('w'); G['h'] = leer('h', (0, 0, hz), G['w']); G['r'] = leer('r', (0, 0, .05), G['h']); G['k'] = leer('k', (0, 0, sz + kz), G['r'])
    for s, n in ((-1, 'L'), (1, 'R')):
        G['a' + n] = leer('a' + n, (s * sb, 0, sz), G['r']); G['u' + n] = leer('u' + n, (0, 0, -ob), G['a' + n]); G['b' + n] = leer('b' + n, (s * bb, 0, 0), G['h']); G['n' + n] = leer('n' + n, (0, 0, -ol), G['b' + n])
    G['hz'] = hz; return G
def dr(o, x=0, y=0, z=0): o.rotation_euler = (R(x), R(y), R(z))
def gang(G, t, weit=28, knie=45, arm=20, wipp=.05, vor=8, schwank=4):
    a = t * 2 * pi
    for n, p in (('L', 0), ('R', pi)):
        s = sin(a + p); dr(G['b' + n], -weit * s - 4); dr(G['n' + n], 8 + knie * max(0, cos(a + p)) ** 1.5); dr(G['a' + n], arm * s, (-6 if n == 'L' else 6)); dr(G['u' + n], -14)
    G['h'].location.z = G['hz'] - wipp * abs(sin(a)); G['h'].location.x = .03 * sin(a); dr(G['h'], 0, schwank * sin(a), 6 * sin(a)); dr(G['r'], vor, -schwank * sin(a), -9 * sin(a)); dr(G['k'], -vor * .6, 0, 5 * sin(a))
def schlag(t): # Kurve: ausholen -> zuschlagen -> zurueck
    return -min(1, t / .4) if t < .4 else -1 + 2.2 * min(1, (t - .4) / .22) if t < .62 else 1.2 * (1 - (t - .62) / .38)
def hieb(G, t, arme='R', w=95, vor=8):
    s = schlag(t); stand(G)
    for n in arme: dr(G['a' + n], -75 + 70 * s if s < 0 else -75 + 45 * s, 0); G['a' + n].rotation_euler.x = R(-70 - (-s) * w * .8 if s < 0 else -70 + s * 48); dr(G['u' + n], -50 if s < 0 else -10)
    dr(G['r'], vor + 16 * s, 0, 14 * s * (1 if 'R' in arme else -1)); G['h'].location.y = -.1 * max(0, s)
def stand(G):
    dr(G['bL'], -16); dr(G['nL'], 14); dr(G['bR'], 12); dr(G['nR'], 12); dr(G['h']); G['h'].location = (0, 0, G['hz'] - .04); dr(G['aL'], 12, -10); dr(G['uL'], -30); dr(G['k'])

def knochen(a, b_, r, m, e, k=1.7):
    a, b_ = Vector(a), Vector(b_); rohr([a, a.lerp(b_, .25), a.lerp(b_, .75), b_], [r * 1.25, r, r * .95, r * 1.25], m, e, 10)
    d = (b_ - a).normalized(); q = d.cross(Vector((0, 1, 0))); q = q.normalized() if q.length > .1 else Vector((1, 0, 0))
    for p in (a, b_):
        for s in (-1, 1): kugel(r * k * .82, m, p + q * s * r * .75, eltern=e, seg=12)
def schaedel(e, g=1, m=None, auge='#ff7a1a', ort=(0, 0, 0), kiefer=0, zorn=1):
    m = m or KN(); s = leer('sch', ort, e); s.scale = (g,) * 3
    klumpen([('k', (0, .03, .1), (.27, .29, .26)), ('k', (0, -.12, -.02), (.19, .17, .15)), ('k', (-.17, -.13, -.02), (.09, .09, .07)), ('k', (.17, -.13, -.02), (.09, .09, .07))], m, .03, 3, eltern=s)
    for q in (-1, 1):
        kugel((.088, .07, .092), SCHW(), (q * .11, -.225, .06), (0, q * 12 * zorn, 0), s, 16); kugel(.045, AUGE(auge), (q * .105, -.27, .055), eltern=s, seg=12)
        rohr([(q * .02, -.29, .125), (q * .13, -.29, .165 + .01 * zorn), (q * .22, -.2, .15)], [.028, .035, .02], m, s, 8)
    platte([(-.035, -.03), (.035, -.03), (0, .045)], .05, SCHW(), (0, -.285, -.03), eltern=s, fase=0)
    for k in range(5): kasten((.045, .04, .07), m, (-.09 + k * .045, -.265 + abs(k - 2) * .012, -.135), eltern=s, fase=.012, oben=.9)
    j = leer('j', (0, .05, -.12), s); dr(j, 10 + kiefer); rohr([(-.19, .0, 0), (-.16, -.2, -.1), (0, -.3, -.12), (.16, -.2, -.1), (.19, 0, 0)], [.035, .05, .06, .05, .035], m, j, 8)
    for k in range(4): kasten((.04, .035, .055), m, (-.07 + k * .046, -.31 + abs(k - 1.5) * .014, -.06), eltern=j, fase=.01)
    return s
def rippen(e, b_=.27, h=.5, m=None, n=4):
    m = m or KN(); rohr([(0, .08, -.05), (0, .12, h * .5), (0, .06, h + .12)], .05, m, e, 8)
    for k in range(6): kugel((.065, .06, .045), m, (0, .13 - .015 * abs(k - 3), k * h / 5), eltern=e, seg=10)
    for i in range(n):
        z = h * .18 + i * h * .27; w = b_ * (.72 + .13 * i if i < 3 else 1)
        for s in (-1, 1): rohr([(0, .1, z + .04), (s * w * .8, .08, z + .05), (s * w, -.06, z), (s * w * .6, -.2, z - .04), (s * .05, -.22, z - .02)], [.03, .038, .04, .036, .028], m, e, 8)
    rohr([(0, -.23, h * .25), (0, -.23, h)], [.03, .05], m, e, 8, platt=.6)
    for s in (-1, 1): rohr([(0, -.18, h + .06), (s * b_ * 1.25, -.03, h + .1)], .038, m, e, 8)
def becken(e, m=None):
    m = m or KN(); klumpen([('k', (-.13, 0, .02), (.13, .1, .11)), ('k', (.13, 0, .02), (.13, .1, .11)), ('k', (0, .02, -.03), (.1, .09, .09))], m, .03, 3, eltern=e)
def beine_knochen(G, r=.045, l=(.42, .46), m=None):
    m = m or KN()
    for s, n in ((-1, 'L'), (1, 'R')):
        knochen((0, 0, 0), (0, 0, -l[0]), r, m, G['b' + n]); knochen((0, 0, -.02), (0, .02, -l[1]), r * .92, m, G['n' + n]); kugel((.055, .06, .06), m, (0, -.05, 0), eltern=G['n' + n], seg=10)
        for k in (-1, 0, 1): rohr([(0, .04, -l[1] - .02), (k * .06, -.16, -l[1] - .06), (k * .08, -.24, -l[1] - .085)], [.05, .035, .022], m, G['n' + n], 8)
def hand_kn(e, z, m, g=1, kralle=None):
    kugel((.06 * g, .05 * g, .07 * g), m, (0, 0, z), eltern=e, seg=12)
    for k in range(4): rohr([(-.05 * g + k * .033 * g, -.02, z - .04 * g), (-.06 * g + k * .04 * g, -.07 * g, z - .13 * g), (-.055 * g + k * .036 * g, -.1 * g, z - .2 * g)], [.022 * g, .02 * g, .008 if kralle else .015 * g], kralle or m, e, 6)
def schwert(e, z, l=.95, b_=.075, m=None, griff=None, rot=(0, 0, 0)):
    m = m or ROST(); w = leer('sw', (0, -.03, z), e); w.rotation_euler = [R(a) for a in rot]  # Klinge zeigt nach -Y
    q = leer('q', (0, 0, 0), w); q.rotation_euler = (R(90), 0, 0)
    platte([(-b_, .16), (b_, .16), (b_ * .92, l * .8), (0, l), (-b_ * .92, l * .8)], .045, m, eltern=q, fase=.018); rohr([(0, -.028, .18), (0, -.028, l * .82)], .014, SCHW() if l < 1 else m, q, 6)
    kasten((.36 * b_ / .075, .08, .065), griff or m, (0, 0, .13), eltern=q, fase=.02); rohr([(0, 0, -.14), (0, 0, .12)], .032, LEDER(), q, 8); kugel(.05, griff or m, (0, 0, -.16), eltern=q, seg=12); return w
def fetzen(e, m, r=.24, l=.4, n=9, z=0, ry=.2, von=0, bis=360, seed=1):
    rd = random.Random(seed)
    for k in range(n):
        a = R(von + (bis - von) * k / max(1, n - (bis - von < 360))); ll = l * rd.uniform(.7, 1.15); w = 2.6 * r / n + .03
        p = Vector((cos(a) * r, sin(a) * ry, z)); o = Vector((cos(a), sin(a), 0))
        rohr([p, p + o * .05 + Vector((0, 0, -ll * .5)), p + o * (.08 + rd.uniform(-.03, .05)) + Vector((rd.uniform(-.04, .04), 0, -ll))], [w, w * 1.05, w * .25], m, e, 8, platt=.3)

# ---------------------------------------------------------------- Gegner
def skel():
    G = rig(.95, .14, .58, .33, .3); m = KN(); becken(G['h']); rippen(G['r']); schaedel(G['k'], 1.25, zorn=1.3); beine_knochen(G)
    T = mat('#7c2320', .95, 0, .1, .3, 6, stoff=.4); fetzen(G['h'], T, .2, .38, 9, .02, .15); rohr([(cos(a) * .22, sin(a) * .16, .03) for a in [k * pi / 8 for k in range(17)]], .035, LEDER(), G['h'], 8)
    for n in 'LR': knochen((0, 0, 0), (0, 0, -.36), .042, m, G['a' + n]); knochen((0, 0, -.02), (0, 0, -.34), .038, m, G['u' + n]); hand_kn(G['u' + n], -.4, m)
    kugel((.17, .17, .1), ROST(), (-.02, 0, .03), (0, -20, 0), G['aL'], form=lambda q: (q.x, q.y, max(q.z, -.2)))
    schwert(G['uR'], -.42, .95); return G
def skel_p(G, t, art):
    if art == 'geh': gang(G, t, 32, 55, 26, .05, 10); dr(G['aR'], -38 - 12 * sin(t * 2 * pi), 8); dr(G['uR'], -38); 
    else: hieb(G, t)

def fleisch(G, m, teile, voxel=.045, form=None): return klumpen(teile, m, voxel, 5, form=form, eltern=G)
def zomb():
    G = rig(.88, .17, .6, .37, .27); H = mat('#7fae52', .6, 0, .15, .3, 4, sss=.15, dunkel=.6); H2 = mat('#5d8a3c', .6, 0, .15, .3, 4); S = mat('#5a4b6e', .95, 0, .15, .3, 5, relief=.4, rskala=30); HO = mat('#4a3a2c', .95, 0, .15, .3, 5, relief=.3, rskala=30)
    fleisch(G['r'], S, [('k', (0, .02, .18), (.33, .25, .3)), ('k', (0, .05, .5), (.36, .24, .2))]); fetzen(G['r'], S, .31, .28, 11, -.02, .24, seed=3); fleisch(G['h'], HO, [('k', (0, 0, 0), (.29, .22, .17))])
    kugel((.13, .06, .16), mat('#8d1f24', .4, 0, .1, .3), (.13, -.215, .2), eltern=G['r']); [rohr([(.02, -.235, .28 - k * .08), (.13, -.275, .29 - k * .08), (.24, -.22, .28 - k * .08)], .021, KN(), G['r'], 6) for k in range(3)]
    k = G['k']; klumpen([('k', (0, 0, .13), (.3, .29, .3)), ('k', (0, -.1, -.03), (.23, .2, .16))], H, .035, 4, eltern=k)
    for s, g in ((-1, .1), (1, .075)): kugel(g, mat('#f4efc8', .3, 0, 0, .05, lack=1), (s * .12, -.25, .16), eltern=k, seg=16); kugel(g * .42, SCHW(), (s * .12 - .01, -.25 - g * .82, .15), eltern=k, seg=10); rohr([(s * .03, -.3, .27 - .02 * s), (s * .2, -.26, .26 + .03 * s)], .035, H2, k, 8)
    kugel((.14, .07, .095), mat('#3c0f14', .6), (0, -.28, -.04), eltern=k); [kasten((.04, .03, .05), KN(), (x, -.335, z), eltern=k, fase=.01) for x, z in ((-.07, .015), (.03, .02), (.08, .01), (-.02, -.1), (.05, -.095))]
    kugel((.05, .05, .045), H, (0, -.3, .07), eltern=k, seg=12); [kugel((.05, .06, .09), H, (s * .3, 0, .1), eltern=k, seg=12) for s in (-1, 1)]
    zotteln([((cos(a) * .15, .05 + sin(a) * .15, .38), (cos(a), sin(a), .5), .22, .05, .7) for a in [q * 1.1 for q in range(6)]], mat('#2c2620', .9), mat('#3f352b', .9), k)
    for n in 'LR':
        rohr([(0, 0, .04), (0, 0, -.2)], [.14, .125], S, G['a' + n], 12); fetzen(G['a' + n], S, .1, .13, 7, -.16, .1); rohr([(0, 0, -.12), (0, 0, -.38)], [.085, .08], H, G['a' + n], 12); rohr([(0, 0, .03), (0, 0, -.32)], [.085, .068], H, G['u' + n], 12); hand_kn(G['u' + n], -.36, H, 1.35)
        rohr([(0, 0, .02), (0, 0, -.42)], [.14, .12], HO, G['b' + n], 12); rohr([(0, 0, .04), (0, 0, -.25)], [.12, .125], HO, G['n' + n], 12); rohr([(0, 0, -.22), (0, .02, -.4)], .07, H, G['n' + n], 10); kugel((.095, .17, .075), LEDER('#33241a') if n == 'R' else H, (0, -.07, -.41), eltern=G['n' + n])
    return G
def zomb_p(G, t, art):
    if art == 'geh':
        gang(G, t, 20, 26, 0, .035, 10, 8)
        for n, o in (('L', 0), ('R', 2)): dr(G['a' + n], -72 + 9 * sin(t * 2 * pi + o), 0); dr(G['u' + n], -14 + 8 * sin(t * 2 * pi + o))
        dr(G['k'], -6, 12 + 5 * sin(t * 2 * pi), 0)
    else: hieb(G, t, 'LR', 60, 10)

def bat():
    G = {'w': leer('w')}; G['h'] = leer('h', (0, 0, 1.05), G['w']); P = mat('#6d3a9c', .9, 0, .2, .3, 7, stoff=.6); P2 = mat('#3f1f62', .9, 0, .2, .3, 7); M = mat('#a04a7c', .6, 0, .3, .2, 4, sss=.2)
    k = G['h']; kugel((.32, .3, .32), P, eltern=k); rd = random.Random(2)
    zotteln([((cos(a) * cos(e) * .28, sin(a) * .27 * cos(e), sin(e) * .28), (cos(a) * cos(e), sin(a) * cos(e), sin(e) - .7), .17, .06, .2) for a, e in [(rd.uniform(0, 6.28), rd.uniform(-1.2, 1.2)) for _ in range(60)] if not (sin(a) < -.6 and abs(e) < .7)], P, P2, k)
    for s in (-1, 1):
        rohr([(s * .14, 0, .22), (s * .25, -.02, .48), (s * .27, 0, .66)], [.11, .1, .01], P, k, 10, platt=.5); rohr([(s * .15, -.05, .26), (s * .245, -.07, .46), (s * .26, -.05, .58)], [.06, .055, .008], M, k, 8, platt=.4)
        kugel(.085, AUGE('#ffd21f', 3.5), (s * .12, -.25, .07), eltern=k, seg=14); kugel((.03, .03, .05), SCHW(), (s * .115, -.33, .065), eltern=k, seg=8); rohr([(s * .03, -.31, .12), (s * .22, -.24, .2)], .035, P2, k, 8)
        rohr([(s * .06, -.28, -.09), (s * .055, -.31, -.23)], [.032, .004], KN(), k, 8)
        w = leer('fl', (s * .24, .06, .05), k); G['f' + 'LR'[s > 0]] = w; w2 = leer('f2', (s * .5, 0, .16), w); G['g' + 'LR'[s > 0]] = w2
        knochen((0, 0, 0), (s * .5, 0, .16), .036, P2, w); fi = [(s * .55, .03, .22), (s * .52, .02, -.12), (s * .25, .02, -.38)]
        for f in fi: rohr([(0, 0, 0), Vector(f) * .55 + Vector((0, 0, .06)), f], [.034, .025, .008], P2, w2, 8)
        kugel(.05, KN(), (0, -.02, .05), eltern=w2, seg=8)
        def haut(pts, e): netz(pts, [tuple(range(len(pts)))], M, False, e).modifiers.new('d', 'SOLIDIFY').thickness = .02
        haut([(0, 0, 0), fi[0], (s * .42, .03, .0), fi[1], (s * .3, .02, -.17), fi[2]], w2); haut([(0, .0, 0), (s * .5, 0, .16), (s * .75, .02, -.22), (s * .52, .02, -.13), (s * .28, 0, -.3), (s * .1, 0, -.15)], w)
        rohr([(s * .1, 0, -.27), (s * .11, -.05, -.4)], [.035, .015], P2, k, 6)
    kugel((.09, .05, .04), SCHW(), (0, -.285, -.09), eltern=k)
    return G
def bat_p(G, t, art):
    a = t * 2 * pi; s = cos(a)
    if art == 'hau': dr(G['h'], 25 * max(0, schlag(t))); G['h'].location.y = -.2 * schlag(t)
    else: dr(G['h'], 8); G['h'].location.y = 0
    G['h'].location.z = 1.05 - .1 * s
    for n, q in (('L', 1), ('R', -1)): dr(G['f' + n], 0, q * 48 * s, q * 10); dr(G['g' + n], 0, q * 30 * sin(a - .5), 0)

def geistkoerper(e, m, h=1.35, r=.4, seed=1, arme=True, form=None):
    pr = [(.02, h), (r * .45, h - .04), (r * .75, h - .16), (r * .86, h - .36), (r * .84, h - .62), (r * .95, h - .85), (r * 1.1, h - 1.05), (r * 1.2, h - 1.25)]
    v = lambda a, k: 1 + .12 * k ** 2 * sin(a * 7 + seed) + .05 * k * sin(a * 11)
    o = dreh(pr, m, eltern=e, seg=56, welle=v, zu=False)
    n = len(pr); 
    for i, q in enumerate(o.data.vertices): pass
    fetzen(e, m, r * 1.16, .34, 12, h - 1.2, r * 1.16, seed=seed); return o
def ghost():
    G = {'w': leer('w')}; k = G['h'] = leer('h', (0, 0, .42), G['w']); W = mat('#dfe9ff', .8, 0, .15, .1, 3, glut=.22, dunkel=.55); geistkoerper(k, W, 1.4, .42)
    for s in (-1, 1): kugel((.085, .06, .13), SCHW(), (s * .13, -.31, 1.08), (0, s * 12, 0), k); kugel(.035, AUGE('#6fd4ff', 7), (s * .13, -.365, 1.06), eltern=k, seg=10)
    kugel((.085, .05, .13), SCHW(), (0, -.335, .85), eltern=k)
    for s, n in ((-1, 'L'), (1, 'R')):
        a = G['a' + n] = leer('a', (s * .33, -.05, .82), k); rohr([(0, 0, 0), (s * .13, -.18, -.02), (s * .12, -.38, .02), (s * .08, -.5, -.06)], [.14, .13, .1, .03], W, a, 12); fetzen(a, W, .08, .2, 5, -.04, .1, seed=5)
    KE = mat('#5b6473', .4, 1, .6, .3, 5)
    for q in range(9): ringe(.06, .02, KE, (-.42 - .02 * sin(q), -.42 + .02 * q, .76 - q * .085), (90 * (q % 2), 0, 90 * ((q + 1) % 2)), k, 14, 6)
    kugel(.13, KE, (-.43, -.26, -.05), eltern=k); return G
def ghost_p(G, t, art):
    a = t * 2 * pi; G['h'].location.z = .42 + .06 * sin(a); dr(G['h'], 10 if art == 'geh' else 10 + 18 * max(0, schlag(t)), 5 * sin(a), 0); G['h'].location.y = 0 if art == 'geh' else -.16 * schlag(t)
    for n, o in (('L', 0), ('R', 1.5)): dr(G['a' + n], (12 * sin(a + o)) if art == 'geh' else -50 * -min(0, schlag(t)), 0, 8 * cos(a))

def ghoul():
    G = rig(.8, .22, .55, .46, .12, .4, .5); H = mat('#a58a9e', .55, 0, .25, .35, 4, sss=.15, dunkel=.7); D = mat('#6d4f68', .6, 0, .2, .3, 4); K = mat('#2a1c26', .4, 0, .4)
    fleisch(G['r'], H, [('k', (0, .1, .1), (.26, .24, .24)), ('k', (0, .12, .42), (.42, .32, .28)), ('k', (-.4, .02, .5), (.17, .17, .17)), ('k', (.4, .02, .5), (.17, .17, .17))]); fleisch(G['h'], D, [('k', (0, .02, 0), (.27, .2, .17))]); fetzen(G['h'], LEDER('#5a3a28'), .25, .34, 9, 0, .19)
    for q in range(6): z = .68 - q * .13; rohr([(0, .32 + .07 * sin(q * .6), z), (0, .5 + .08 * sin(q * .6), z + .1)], [.06, .006], KN(), G['r'], 8)
    for q in range(3):
        for s in (-1, 1): rohr([(s * .08, -.18 - .02 * q, .2 + q * .1), (s * .28, -.13, .22 + q * .1)], .024, H, G['r'], 6)
    k = G['k']; k.location.y = -.26; klumpen([('k', (0, 0, .08), (.25, .27, .22)), ('k', (0, -.17, -.03), (.18, .19, .12))], H, .03, 4, eltern=k)
    for s in (-1, 1): kugel((.06, .045, .05), AUGE('#ff3b2a', 5), (s * .11, -.235, .11), eltern=k, seg=12); rohr([(s * .03, -.27, .15), (s * .2, -.18, .2)], .04, D, k, 8); rohr([(s * .22, .03, .1), (s * .42, .1, .28), (s * .5, .14, .42)], [.08, .06, .005], H, k, 8, platt=.4)
    kugel((.15, .1, .055), mat('#3c0f14', .5), (0, -.29, -.06), eltern=k); [rohr([(x, -.36 + abs(x) * .4, -.02), (x, -.38 + abs(x) * .4, -.1)], [.022, .003], KN(), k, 6) for x in (-.1, -.05, 0, .05, .1)]; [rohr([(x, -.35 + abs(x) * .4, -.12), (x, -.37 + abs(x) * .4, -.05)], [.02, .003], KN(), k, 6) for x in (-.075, -.025, .025, .075)]
    for n in 'LR':
        rohr([(0, 0, .03), (0, 0, -.25), (0, 0, -.5)], [.14, .115, .085], H, G['a' + n], 12); rohr([(0, 0, .02), (0, 0, -.2), (0, 0, -.5)], [.09, .11, .07], H, G['u' + n], 12); hand_kn(G['u' + n], -.55, D, 2.1, K)
        rohr([(0, 0, .04), (0, 0, -.42)], [.17, .11], H, G['b' + n], 12); rohr([(0, 0, 0), (0, .03, -.32)], [.11, .07], H, G['n' + n], 12); kugel((.1, .2, .06), D, (0, -.08, -.34), eltern=G['n' + n]); [rohr([(x, -.22, -.35), (x * 1.2, -.36, -.385)], [.032, .004], K, G['n' + n], 6) for x in (-.06, 0, .06)]
    return G
def ghoul_p(G, t, art):
    if art == 'geh': gang(G, t, 30, 40, 34, .06, 34, 6); dr(G['k'], -30, 0, 8 * sin(t * 6.28))
    else: hieb(G, t, 'LR', 90, 26); dr(G['k'], -24)

def ritterbein(G, M, g=1):
    for n in 'LR':
        rohr([(0, 0, .03), (0, 0, -.38)], [.13 * g, .105 * g], M, G['b' + n], 14); kugel((.11 * g, .12 * g, .1 * g), M, (0, -.04, 0), eltern=G['n' + n]); rohr([(0, 0, 0), (0, .01, -.4)], [.1 * g, .115 * g], M, G['n' + n], 14); kugel((.11 * g, .2 * g, .085 * g), M, (0, -.08, -.42), eltern=G['n' + n]); ringe(.115 * g, .02, ROST(), (0, 0, -.3), eltern=G['n' + n], s2=6)
def knight():
    G = rig(.92, .17, .6, .42, .3); M = STAHL(); B = mat('#2f4f9c', .9, 0, .15, .2, 5, stoff=.5); GO = mat('#b98a34', .4, 1, .6, .3, 5)
    fleisch(G['r'], M, [('k', (0, 0, .4), (.38, .3, .32)), ('k', (0, 0, .08), (.28, .23, .2))]); ringe(.29, .045, LEDER(), (0, 0, .0), eltern=G['r'], sz=1.3); platte([(-.15, -.3), (0, -.42), (.15, -.3), (.18, .2), (-.18, .2)], .06, B, (0, -.29, .28), (-6, 0, 0), G['r'], .02)
    fetzen(G['h'], B, .27, .42, 10, .04, .22); ritterbein(G, M)
    k = G['k']; dreh([(.24, -.2), (.27, -.12), (.275, .1), (.25, .25), (.15, .34), (.02, .37)], M, eltern=k, seg=32); platte([(-.045, -.2), (.045, -.2), (.045, .3), (-.045, .3)], .04, GO, (0, -.275, 0), eltern=k, fase=.015); kasten((.48, .08, .075), SCHW(), (0, -.245, .06), eltern=k, fase=.01)
    for s in (-1, 1): kugel((.045, .03, .032), AUGE('#5fd0ff', 8), (s * .11, -.29, .06), eltern=k, seg=10); [kugel(.017, SCHW(), (s * (.08 + .05 * q), -.265 + .02 * q, -.09), eltern=k, seg=6) for q in range(3)]
    zotteln([((0, .05 + .02 * q, .36), (0, .5 + .1 * q, 1 - .22 * q), .42, .075, .55) for q in range(6)], B, mat('#6a8ae0', .9), k)
    for n, s in (('L', -1), ('R', 1)):
        for q in range(2): kugel((.2 - .02 * q, .2, .13), M, (s * .04 * (q + 1), 0, .04 - q * .09), eltern=G['a' + n], form=lambda p: (p.x, p.y, max(p.z, -.3)))
        rohr([(0, 0, 0), (0, 0, -.36)], .085, M, G['a' + n], 12); rohr([(0, 0, .02), (0, 0, -.3)], [.09, .105], M, G['u' + n], 12); kugel(.095, M, (0, 0, -.36), eltern=G['u' + n])
    schwert(G['uR'], -.38, 1.05, .08, mat('#b9c2cf', .3, 1, .6, .3), GO)
    sh = leer('schild', (-.05, -.16, -.22), G['uL']); G['sh'] = sh; U = [(-.3, .34), (.3, .34), (.32, 0), (.2, -.28), (0, -.46), (-.2, -.28), (-.32, 0)]
    platte(U, .06, GO, (0, 0, 0), eltern=sh, fase=.02, woelb=.4); platte([(x * .87, z * .87) for x, z in U], .09, B, eltern=sh, fase=.02, woelb=.4); schaedel(sh, .55, KN(), '#5fd0ff', (0, -.08, .02)); return G
def knight_p(G, t, art):
    if art == 'geh': gang(G, t, 24, 36, 10, .04, 6, 4); dr(G['aR'], -30 - 8 * sin(t * 6.28), 8); dr(G['uR'], -30)
    else: hieb(G, t)
    dr(G['aL'], -38, -12); dr(G['uL'], -52); dr(G['sh'], 90 - 8, 0, 0)

def binden(e, m, r0, r1, z0, z1, n, seed=1, ry=1):
    rd = random.Random(seed)
    for k in range(n): t = k / max(1, n - 1); r = r0 + (r1 - r0) * t; o = ringe(r, .032, m, (0, 0, z0 + (z1 - z0) * t), (rd.uniform(-13, 13), rd.uniform(-13, 13), 0), e, 24, 6, sz=1.5); o.scale.y = ry
def mummy():
    G = rig(.88, .16, .58, .36, .28); B = mat('#d9c79a', .95, 0, .3, .2, 6, dunkel=.8, relief=.6, rskala=30); B2 = mat('#b39b69', .95, 0, .3, .25, 6, dunkel=.8, relief=.6, rskala=30); D = mat('#3d3322', .95)
    fleisch(G['r'], D, [('k', (0, 0, .38), (.33, .24, .3)), ('k', (0, 0, .06), (.26, .2, .2))]); binden(G['r'], B, .25, .35, -.04, .3, 6, 1, .78); binden(G['r'], B2, .35, .3, .36, .62, 5, 2, .75); [rohr([(-s * .3, -.2, .1), (0, -.29, .35), (s * .3, -.18, .6)], .05, B, G['r'], 8, platt=.5) for s in (-1, 1)]
    fleisch(G['h'], B2, [('k', (0, 0, 0), (.27, .2, .16))]); k = G['k']; kugel((.27, .27, .29), D, (0, 0, .1), eltern=k); binden(k, B, .2, .275, -.12, .04, 4, 3); binden(k, B2, .27, .16, .18, .34, 4, 4); kugel((.15, .15, .07), B, (0, 0, .36), eltern=k); rohr([(-.27, -.05, .22), (-.1, -.27, .2), (.12, -.28, .02), (.27, -.05, -.04)], .055, B, k, 8, platt=.5)
    kugel(.07, AUGE('#8dff4a', 7), (.12, -.255, .14), eltern=k, seg=14); kugel(.04, AUGE('#8dff4a', 4), (-.12, -.25, .09), eltern=k, seg=10); kugel((.09, .04, .035), SCHW(), (0, -.27, -.06), eltern=k)
    GO = GOLD(); kugel((.1, .05, .12), GO, (0, -.31, .4), eltern=G['r']); kugel((.05, .05, .07), edel('#22b8d0', 1), (0, -.35, .4), eltern=G['r'])
    for n, s in (('L', -1), ('R', 1)):
        rohr([(0, 0, .03), (0, 0, -.38)], .085, D, G['a' + n]); binden(G['a' + n], B, .11, .09, .02, -.33, 6, 5 + s); rohr([(0, 0, 0), (0, 0, -.32)], .07, D, G['u' + n]); binden(G['u' + n], B2, .09, .08, -.02, -.32, 6, 7 + s); hand_kn(G['u' + n], -.38, B, 1.3)
        rohr([(0, 0, .03), (0, 0, -.42)], .1, D, G['b' + n]); binden(G['b' + n], B, .135, .105, .0, -.36, 6, 9 + s); rohr([(0, 0, 0), (0, 0, -.4)], .085, D, G['n' + n]); binden(G['n' + n], B2, .105, .095, -.03, -.36, 6, 11 + s); kugel((.1, .18, .08), B, (0, -.07, -.42), eltern=G['n' + n])
    G['f1'] = leer('f', (-.1, .2, .5), G['r']); tuch(lambda u, w: ((u - .5) * .1 + .05 * sin(w * 9), .02 + .28 * w, -.75 * w), B, 3, 14, .02, G['f1']); G['f2'] = leer('f', (0, 0, -.3), G['uL']); tuch(lambda u, w: ((u - .5) * .09, .05 * sin(w * 8), -.5 * w), B2, 3, 12, .02, G['f2']); return G
def mummy_p(G, t, art):
    zomb_p(G, t, art); a = t * 6.28
    if art == 'geh': dr(G['aL'], -80 + 6 * sin(a)); dr(G['aR'], -48 + 10 * sin(a + 1)); dr(G['bL'], -20 * sin(a)); 
    dr(G['f1'], 10 * sin(a), 0, 12 * cos(a)); dr(G['f2'], 60 + 14 * sin(a))

def wraith():
    G = {'w': leer('w')}; k = G['h'] = leer('h', (0, 0, .4), G['w']); D = mat('#3e2560', .9, 0, .25, .25, 4, stoff=.6); D2 = mat('#6a44a0', .9, 0, .25, .2, 4, stoff=.6); H = mat('#cfd6e6', .6, 0, .1, .1, 3, sss=.1, dunkel=.6)
    dreh([(.15, 1.15), (.24, 1.02), (.2, .82), (.17, .68), (.28, .48), (.38, .2), (.44, -.02)], D, eltern=k, seg=48, welle=lambda a, t: 1 + .1 * t * sin(a * 8), zu=False); fetzen(k, D, .42, .42, 13, .04, .42, seed=6); fetzen(k, D2, .3, .5, 9, .45, .3, seed=8)
    e = G['k'] = leer('k', (0, -.03, 1.36), k); klumpen([('k', (0, 0, .03), (.21, .21, .24)), ('k', (0, -.05, -.13), (.13, .13, .13))], H, .03, 4, eltern=e)
    for s in (-1, 1): kugel((.065, .04, .055), SCHW(), (s * .09, -.185, .06), (0, s * 20, 0), e, 14); kugel(.032, AUGE('#d06bff', 9), (s * .09, -.215, .055), eltern=e, seg=10)
    kugel((.06, .05, .1), SCHW(), (0, -.18, -.12), eltern=e); W, W2 = mat('#eef0fb', .7, 0, .1, .1, 3, glut=.12, dunkel=.5), mat('#b7bce0', .7, 0, .1, .1, 3, dunkel=.5); L = []
    for q in range(26):
        a = R(-20 + 220 * q / 25); L.append(((cos(a) * .17, sin(a) * .17 + .02, .2 - .04 * (q % 3)), (cos(a) * 1.2, .4 + sin(a) * .9, .45), .95 - .15 * (q % 3), .085, .22))
    zotteln(L, W, W2, e, 3)
    for s, n in ((-1, 'L'), (1, 'R')):
        a = G['a' + n] = leer('a', (s * .22, 0, 1.0), k); rohr([(0, 0, 0), (s * .16, -.12, -.1), (s * .2, -.36, -.05)], [.09, .085, .11], D, a, 12); fetzen(a, D, .1, .3, 6, -.05, .1); q = leer('ha', (s * .2, -.38, -.05), a); dr(q, -70); hand_kn(q, -.05, H, 1.7, mat('#1c1026', .4))
    return G
def wraith_p(G, t, art): ghost_p(G, t, art); dr(G['k'], -8, 5 * sin(t * 6.28 + 1), 0)

def golem():
    G = rig(1.05, .36, .85, .82, .2, .45, .62); K, K2 = KN(), KNA(); S = mat('#8b8478', .85, 0, .5, .3, 3, dunkel=.8, relief=.5); GL = AUGE('#ff7a1f', 7)
    def fels(e, c, r, seed, m=None):
        rd = random.Random(seed); return kugel(r, m or S, c, (rd.uniform(0, 90), rd.uniform(0, 90), rd.uniform(0, 90)), e, 14, form=lambda q: Vector((q.x, q.y, q.z)) * (1 + .16 * noise.noise(q * 2.2 + Vector((seed, 0, 0)))) )
    r = G['r']; fels(r, (-.38, .1, .62), (.42, .4, .42), 1); fels(r, (.38, .1, .62), (.42, .4, .42), 2); fels(r, (0, .16, .85), (.42, .36, .34), 3); fels(r, (0, .08, .15), (.42, .36, .36), 4); kugel((.24, .16, .26), GL, (0, -.27, .47), eltern=r)
    for q in range(4):
        z = .2 + q * .17
        for s in (-1, 1): rohr([(s * .55, -.1, z + .06), (s * .4, -.38, z + .02), (s * .06, -.47, z)], [.075, .07, .045], K, r, 10)
    rohr([(0, -.47, .1), (0, -.48, .82)], [.05, .08], K, r, 8); fels(G['h'], (0, 0, -.05), (.4, .32, .26), 5)
    schaedel(G['k'], 1.25, K, '#ff7a1f', (0, -.32, .02)); [rohr([(s * .24, -.24, .22), (s * .5, -.26, .32), (s * .56, -.36, .58)], [.09, .075, .008], K2, G['k'], 8) for s in (-1, 1)]
    for n, s in (('L', -1), ('R', 1)):
        a, u = G['a' + n], G['u' + n]; fels(a, (0, 0, .04), (.34, .34, .32), 6 + s); [rohr([(s * .1 * q, .05, .22), (s * (.1 + .16 * q), .06, .62 - .1 * q)], [.09, .006], K2, a, 8) for q in range(3)]; knochen((0, 0, -.1), (0, 0, -.62), .14, K, a, 1.4)
        fels(u, (0, -.02, -.28), (.27, .28, .36), 10 + s); fels(u, (0, -.06, -.68), (.32, .33, .27), 14 + s); [kugel((.09, .1, .1), K, (-.2 + .135 * q, -.33, -.74), eltern=u, seg=12) for q in range(4)]
        knochen((0, 0, 0), (0, 0, -.42), .13, K, G['b' + n], 1.4); fels(G['n' + n], (0, 0, -.2), (.25, .27, .3), 20 + s); fels(G['n' + n], (0, -.08, -.48), (.29, .36, .16), 24 + s)
    return G
def golem_p(G, t, art):
    if art == 'geh': gang(G, t, 20, 26, 22, .07, 12, 7); dr(G['uL'], -26); dr(G['uR'], -26)
    else: hieb(G, t, 'LR', 100, 10)

def stab_kopf(e, z, c): pass
def necro():
    G = rig(.9, .14, .62, .32, .26); D = mat('#3d2358', .9, 0, .25, .25, 4, stoff=.5); D2 = mat('#23143a', .9, 0, .2, .2, 4); GR = mat('#7be04a', .4, glut=1.4); GO = mat('#b98a34', .4, 1, .6, .3, 5)
    h = G['h']; dreh([(.2, .7), (.3, .58), (.27, .35), (.25, .12), (.32, -.2), (.42, -.6), (.47, -.86)], D, eltern=h, seg=52, welle=lambda a, t: 1 + .09 * t * sin(a * 9), zu=False); fetzen(h, D, .45, .16, 15, -.8, .45, seed=2)
    platte([(-.09, -.8), (.09, -.8), (.07, .3), (-.07, .3)], .03, mat('#7a3ab8', .85, 0, .2), (0, -.335, .02), (-9, 0, 0), h, .01); [platte([(0, .06), (.05, 0), (0, -.06), (-.05, 0)], .03, GR, (0, -.31 - .035 * q, .2 - .22 * q), eltern=h, fase=.005) for q in range(4)]; rohr([(cos(a) * .28, sin(a) * .28, .13) for a in [k * pi / 8 for k in range(17)]], .04, GO, h, 8)
    k = G['k']; schaedel(k, .95, KN(), '#7dff4a', (0, -.03, 0), 6)
    dreh([(.36, -.24), (.37, -.05), (.36, .15), (.3, .34), (.17, .5), (.03, .62)], D, (0, .05, 0), (0, 0, 90), eltern=k, seg=40, welle=lambda a, t: 1, zu=False) if 0 else None
    tuch(lambda u, w: ((.33 - .3 * w ** 2.2) * sin((u - .5) * 4.9), .06 - (.33 - .24 * w ** 2) * cos((u - .5) * 4.9) * -1 + .1 * w ** 2 - (.0), -.28 + .88 * w), D, 26, 16, .06, k); fetzen(G['r'], D2, .36, .3, 12, .66, .27, seed=4)
    for n, s in (('L', -1), ('R', 1)): rohr([(0, 0, .03), (0, 0, -.38)], [.14, .13], D, G['a' + n], 12); rohr([(0, 0, .04), (0, 0, -.28)], [.13, .19], D, G['u' + n], 14); hand_kn(G['u' + n], -.34, KN(), 1.1)
    st = leer('stab', (0, -.05, -.38), G['uR']); G['st'] = st; rohr([(0, 0, -.9), (.03, 0, -.3), (-.02, 0, .4), (0, 0, .95)], .045, LEDER('#4a3a2a'), st, 8); schaedel(st, .75, mat('#a8f07a', .5, 0, .2, .1, glut=.35), '#e6ffd0', (0, -.02, 1.12)); [rohr([(s * .05, 0, .9), (s * .28, 0, 1.05), (s * .24, 0, 1.38)], [.05, .045, .006], LEDER('#4a3a2a'), st, 8) for s in (-1, 1)]
    bu = leer('buch', (0, -.12, -.36), G['uL']); G['bu'] = bu; [kasten((.24, .34, .05), LEDER('#6a1c24'), (s * .12, 0, 0), (0, s * -14, 0), bu, .012) for s in (-1, 1)]; [kasten((.21, .3, .05), mat('#efe2bd', .9), (s * .115, 0, .035), (0, s * -14, 0), bu, .012) for s in (-1, 1)]; return G
def necro_p(G, t, art):
    a = t * 6.28; stand(G); G['h'].location.z = .9 + .03 * sin(a); s = schlag(t) if art == 'hau' else 0; dr(G['h'], 0, 3 * sin(a)); dr(G['r'], 6 + 10 * s, 0, 4 * sin(a)); dr(G['k'], 0, 4 * sin(a)); dr(G['aR'], -32 + 4 * sin(a) + 45 * min(0, s), 12); dr(G['uR'], -46); dr(G['st'], 72 - 45 * min(0, s) + 24 * max(0, s)); dr(G['aL'], -26, -10); dr(G['uL'], -62); dr(G['bu'], 112)

def vierbein(hz, l, b_, ol, vorn=0):
    G = {'w': leer('w')}; G['h'] = leer('h', (0, 0, hz), G['w']); G['hz'] = hz
    for n, x, y in (('vL', -b_, -l), ('vR', b_, -l), ('hL', -b_, l), ('hR', b_, l)): G['b' + n] = leer('b', (x, y, 0), G['h']); G['n' + n] = leer('n', (0, 0, -ol), G['b' + n])
    return G
def trab(G, t, w=34, kn=50, wipp=.07, ph=dict(vL=0, vR=.9, hL=pi, hR=pi + .9)):
    a = t * 6.28
    for n, p in ph.items(): s = sin(a + p); dr(G['b' + n], -w * s); dr(G['n' + n], (1 if n[0] == 'v' else -1) * -8 + kn * max(0, cos(a + p)))
    G['h'].location.z = G['hz'] + wipp * sin(a); dr(G['h'], 6 * cos(a))
def hound():
    G = vierbein(.78, .42, .19, .34); C = mat('#33242a', .75, 0, .35, .35, 5, dunkel=.6, relief=.4); GL = mat('#ff5a1a', .5, glut=3.5, fleck=0, kante=0, dunkel=0); h = G['h']
    klumpen([('k', (0, -.36, .06), (.27, .32, .3)), ('k', (0, .05, .06), (.2, .4, .2)), ('k', (0, .4, .04), (.21, .24, .22)), ('s', (0, -.5, .15), (0, -.72, .36), .2, .17)], C, .035, 4, eltern=h)
    for q in range(4):
        for s in (-1, 1): rohr([(s * .1, -.3 + q * .17, .25), (s * (.24 - .02 * q), -.32 + q * .17, .08), (s * .17, -.3 + q * .16, -.12)], [.012, .026, .01], GL, h, 6)
    k = G['k'] = leer('k', (0, -.78, .42), h); klumpen([('k', (0, 0, 0), (.21, .22, .19)), ('s', (0, -.15, -.03), (0, -.42, -.07), .13, .095)], C, .028, 4, eltern=k)
    for s in (-1, 1): kugel((.045, .05, .04), AUGE('#ffd23a', 8), (s * .12, -.17, .07), eltern=k, seg=10); rohr([(s * .12, .05, .13), (s * .2, .1, .34), (s * .21, .16, .46)], [.08, .06, .005], C, k, 8, platt=.5); [rohr([(s * .07, -.26 - q * .09, -.08), (s * .075, -.27 - q * .09, -.18)], [.024, .003], KN(), k, 6) for q in range(3)]
    j = leer('j', (0, -.08, -.1), k); dr(j, 24); rohr([(0, 0, 0), (0, -.32, 0)], [.1, .06], C, j, 10, platt=.5); kugel((.06, .14, .02), GL, (0, -.2, .045), eltern=j); [rohr([(s * .055, -.24 - q * .05, .02), (s * .055, -.25 - q * .05, .1)], [.02, .003], KN(), j, 6) for s in (-1, 1) for q in range(2)]
    F, F2 = mat('#ff7a1c', .6, glut=2.4, fleck=.3, dunkel=0), mat('#ffd34a', .6, glut=3, dunkel=0); L = []
    for q in range(22): y = -.8 + q * .062; L.append(((.05 * sin(q * 2.4), y + (.1 if q < 5 else 0), .5 - .02 * q if q < 12 else .27), (.4 * sin(q * 1.9), .55, 1), .42 - .008 * q, .1 - .002 * q, -.12))
    zotteln(L, F, F2, h, 4, .7); s_ = G['s'] = leer('s', (0, .58, .12), h); rohr([(0, 0, 0), (0, .2, .1), (0, .36, .3)], [.075, .055, .04], C, s_, 8); zotteln([((0, .34, .28), (cos(a) * .4, .4 + sin(a) * .3, 1), .32, .08, -.1) for a in range(6)], F, F2, s_)
    for n in ('vL', 'vR', 'hL', 'hR'): v = n[0] == 'v'; rohr([(0, 0, .02), (0, 0, -.34)], [.12 if v else .15, .075], C, G['b' + n], 10); rohr([(0, 0, .01), (0, 0 if v else .04, -.34)], [.075, .055], C, G['n' + n], 10); kugel((.08, .12, .055), C, (0, -.05, -.38), eltern=G['n' + n]); [rohr([(x, -.13, -.38), (x, -.2, -.41)], [.022, .003], KN(), G['n' + n], 6) for x in (-.04, 0, .04)]
    return G
def hound_p(G, t, art):
    if art == 'geh': trab(G, t); dr(G['k'], -8 * cos(t * 6.28)); G['h'].location.y = 0
    else: s = schlag(t); trab(G, .1, 10, 10, 0); dr(G['h'], -22 * max(0, s)); G['h'].location.y = -.25 * s; dr(G['k'], 25 * s)
    dr(G['s'], 14 * sin(t * 6.28), 0, 18 * cos(t * 6.28))

# ---------------------------------------------------------------- Bosse
def bosskrone(e, z, r, m, c, n=7, h=.24, y=0):
    o = leer('kr', (0, y, z), e); dreh([(r - .03, 0), (r + .03, .02), (r + .03, .12), (r - .03, .13)], m, eltern=o, seg=36, zu=False)
    for k in range(n): a = 2 * pi * k / n - pi / 2; rohr([(cos(a) * r, sin(a) * r, .08), (cos(a) * r * 1.12, sin(a) * r * 1.12, .12 + h)], [.07, .01], m, o, 8); stein(.045, edel(c, 2), (cos(a) * (r + .03), sin(a) * (r + .03), .07), (0, 0, math.degrees(a) + 90), o)
def cape(e, m, w0, w1, l, y=.2, kant=None, fr=5, z=1.0):
    e = leer('cape', (0, 0, z), e)
    f = lambda u, t: ((u - .5) * 2 * (w0 + (w1 - w0) * t), y + .45 * t * (1 - abs(u - .5)) + .08 * sin(u * pi * fr) * t, -l * t - .1 * t * sin(u * 17) ** 2)
    tuch(f, m, 36, 18, .05, e)
    if kant: rohr([f(k / 24, 1) for k in range(25)], .045, kant, e, 8); [rohr([f(u, k / 8) for k in range(9)], .04, kant, e, 8) for u in (0, 1)]
def boss():
    G = rig(1.55, .28, 1.0, .68, .42, .7, .62); K = KN(); M = mat('#4a4652', .4, 1, .7, .35, 4); GO = GOLD(); RT = mat('#a3161f', .85, 0, .2, .2, 4, stoff=.5)
    b = leer('b', (0, 0, 0), G['h']); b.scale = (1.7,) * 3; becken(b); p = leer('p', (0, 0, 0), G['r']); p.scale = (1.75,) * 3; rippen(p, .28, .5); schaedel(G['k'], 1.95, K, '#ff2a1a', (0, -.05, .1), 8, 1.5); bosskrone(G['k'], .52, .46, GO, '#ff2a3e', 8, .32)
    kugel((.2, .15, .2), AUGE('#ff2a1a', 3), (0, 0, .5), eltern=G['r']); cape(G['r'], RT, .6, 1.05, 2.3, .34, mat('#e8dcc0', .95), z=1.12); fetzen(G['h'], RT, .42, .8, 11, .1, .3); rohr([(cos(a) * .46, sin(a) * .33, .1) for a in [k * pi / 8 for k in range(17)]], .08, M, G['h'], 8); schaedel(G['h'], .7, K, '#ff2a1a', (0, -.36, .08))
    for n, s in (('L', -1), ('R', 1)):
        for q in range(3): kugel((.38 - .05 * q, .37 - .04 * q, .22), M, (s * .09 * q, 0, .12 - q * .13), eltern=G['a' + n], form=lambda v: (v.x, v.y, max(v.z, -.25))); ringe(.375 - .045 * q, .025, GO, (s * .09 * q, 0, .07 - q * .13), eltern=G['a' + n], s2=6)
        [rohr([(s * (.02 + .16 * q), 0, .28 - .05 * q), (s * (.06 + .24 * q), 0, .72 - .14 * q)], [.09, .006], K, G['a' + n], 8) for q in range(3)]
        knochen((0, 0, 0), (0, 0, -.6), .075, K, G['a' + n]); knochen((0, 0, 0), (0, 0, -.55), .068, K, G['u' + n]); rohr([(0, 0, -.12), (0, 0, -.48)], [.13, .16], M, G['u' + n], 12); hand_kn(G['u' + n], -.66, K, 1.8)
        knochen((0, 0, 0), (0, 0, -.7), .085, K, G['b' + n]); knochen((0, 0, 0), (0, 0, -.75), .078, K, G['n' + n]); kugel((.15, .15, .17), M, (0, -.07, 0), eltern=G['n' + n]); rohr([(0, 0, -.18), (0, 0, -.68)], [.13, .16], M, G['n' + n], 12); kugel((.15, .28, .11), M, (0, -.1, -.76), eltern=G['n' + n])
    schwert(G['uR'], -.7, 2.0, .15, mat('#8b95a5', .32, 1, .7, .35, 4), GO); return G
def boss_p(G, t, art): 
    if art == 'geh': gang(G, t, 24, 34, 16, .08, 8, 4); dr(G['aR'], -34 - 8 * sin(t * 6.28), 10); dr(G['uR'], -34)
    else: hieb(G, t, 'R', 105, 6)

def bplague():
    G = rig(1.05, .36, .95, .82, .28, .42, .55); H = mat('#8fae3f', .5, 0, .15, .35, 2.5, sss=.15, dunkel=.6, lack=.3); H2 = mat('#66852a', .55, 0, .15, .3, 3); PU = mat('#e8e05a', .25, 0, .1, .1, glut=.5, lack=1); T = mat('#5e2a66', .9, 0, .2, .25, 4, stoff=.5); GO = mat('#c99a2e', .4, 1, .6, .4, 5)
    fleisch(G['r'], H, [('k', (0, -.12, .15), (.88, .78, .7)), ('k', (0, .05, .72), (.68, .52, .42)), ('k', (-.3, -.35, .68), (.28, .22, .2)), ('k', (.3, -.35, .68), (.28, .22, .2))], .06); kugel((.07, .05, .07), H2, (0, -.89, .08), eltern=G['r'])
    rd = random.Random(8)
    for q in range(24): a, e = rd.uniform(0, 6.28), rd.uniform(-.5, .7); r_ = rd.uniform(.05, .13); kugel(r_, PU, (cos(a) * cos(e) * .86, -.12 + sin(a) * cos(e) * .76, .15 + sin(e) * .68), eltern=G['r'], seg=14)
    rohr([(-.5, -.45, .85), (-.1, -.93, .32), (.42, -.86, -.1)], .02, mat('#3a1420', .6), G['r'], 6); [rohr([(-.34 + q * .13, -.72 - .06 * q + .01 * q * q, .72 - q * .135), (-.24 + q * .13, -.8 - .04 * q, .79 - q * .135)], .018, mat('#3a1420', .6), G['r'], 6) for q in range(6)]
    fleisch(G['h'], T, [('k', (0, 0, -.12), (.72, .6, .3))]); fetzen(G['h'], T, .72, .5, 16, -.12, .6); cape(G['r'], T, .75, 1.1, 1.75, .5, mat('#cfc4a0', .95))
    k = G['k']; klumpen([('k', (0, -.02, .1), (.36, .35, .33)), ('k', (0, -.12, -.12), (.42, .34, .2)), ('k', (-.26, -.2, -.06), (.16, .15, .14)), ('k', (.26, -.2, -.06), (.16, .15, .14))], H, .035, 4, eltern=k); bosskrone(k, .32, .34, GO, '#8dff4a', 7, .26)
    for s in (-1, 1): kugel(.075, AUGE('#f6ff7a', 3.5), (s * .15, -.33, .13), eltern=k, seg=14); kugel(.03, SCHW(), (s * .145, -.405, .12), eltern=k, seg=8); rohr([(s * .04, -.37, .19), (s * .27, -.28, .27)], .05, H2, k, 8); rohr([(s * .12, -.42, -.12), (s * .13, -.45, .03)], [.04, .005], KN(), k, 8)
    kugel((.2, .06, .05), mat('#3c0f14', .5), (0, -.42, -.13), eltern=k); kugel((.09, .09, .07), H2, (0, -.4, .02), eltern=k); kugel(.07, PU, (.24, -.3, -.02), eltern=k, seg=12); kugel(.05, PU, (-.3, -.12, .2), eltern=k, seg=12)
    for n, s in (('L', -1), ('R', 1)):
        rohr([(0, 0, .05), (0, 0, -.28), (0, 0, -.55)], [.3, .26, .19], H, G['a' + n], 16); rohr([(0, 0, 0), (0, 0, -.25), (0, 0, -.48)], [.2, .22, .14], H, G['u' + n], 16); ringe(.17, .05, GO, (0, 0, -.42), eltern=G['u' + n]); hand_kn(G['u' + n], -.58, H, 2.3); [kugel(.07 - .015 * q, PU, (s * .24, -.08 + .1 * q, -.1 - .1 * q), eltern=G['a' + n], seg=12) for q in range(3)]
        rohr([(0, 0, .05), (0, 0, -.42)], [.3, .23], H, G['b' + n], 16); rohr([(0, 0, 0), (0, 0, -.45)], [.23, .2], H, G['n' + n], 16); kugel((.23, .36, .15), LEDER(), (0, -.12, -.52), eltern=G['n' + n])
    w = leer('beil', (0, -.08, -.6), G['uR']); w.rotation_euler = (R(90), 0, 0); rohr([(0, 0, -.3), (0, 0, .95)], .055, LEDER(), w, 10); platte([(.02, .35), (.5, .28), (.6, .62), (.52, 1.02), (.02, .98)], .07, ROST(), (0, 0, 0), eltern=w, fase=.03); [kugel((.05, .045, .09), PU, (.45, -.03, z), eltern=w, seg=10) for z in (.4, .8)]; return G
def bplague_p(G, t, art):
    if art == 'geh': gang(G, t, 16, 20, 14, .06, 2, 8); dr(G['aL'], 12 * sin(t * 6.28), -24); dr(G['aR'], -26 - 10 * sin(t * 6.28), 22); dr(G['uR'], -36); dr(G['uL'], -24)
    else: hieb(G, t, 'R', 100, 2); dr(G['aL'], 0, -26)

def bvamp():
    G = rig(1.5, .2, 1.0, .5, .36, .65, .55); D = mat('#1d1626', .7, 0, .35, .2, 4, stoff=.4); RT = mat('#a80f24', .75, 0, .2, .15, 4, stoff=.7); H = mat('#d9d3e2', .5, 0, .1, .08, 3, sss=.15, dunkel=.55); GO = GOLD(); F = mat('#571a34', .6, 0, .35, .25, 4)
    fleisch(G['r'], D, [('k', (0, 0, .68), (.48, .32, .34)), ('k', (0, 0, .2), (.32, .25, .3))]); platte([(-.12, -.5), (.12, -.5), (.24, .36), (-.24, .36)], .05, RT, (0, -.3, .52), (-6, 0, 0), G['r'], .02); [kugel(.035, GO, (0, -.36 + .02 * q, .72 - .17 * q), eltern=G['r'], seg=10) for q in range(4)]; stein((.08, .07, .1), edel('#ff2a3e', 2), (0, -.36, .93), eltern=G['r'])
    zotteln([((x, -.3, .92), (x * 1.5, -.4, -1), .3, .07, .2) for x in (-.09, 0, .09)], mat('#f2eefc', .9), mat('#d3cbe6', .9), G['r']); fleisch(G['h'], D, [('k', (0, 0, 0), (.32, .25, .2))]); cape(G['r'], D, .5, 1.05, 2.05, .24, GO); cape(G['r'], RT, .47, 1.0, 2.0, .16)
    for s in (-1, 1): platte([(0, -.2), (.3, -.05), (.62, .62), (.3, .42), (.02, .1)] if s > 0 else [(0, -.2), (-.02, .1), (-.3, .42), (-.62, .62), (-.3, -.05)], .06, RT, (s * .16, .2, .95), (-12, 0, s * -18), G['r'], .02, woelb=-.35)
    k = G['k']; klumpen([('k', (0, 0, .08), (.27, .28, .3)), ('k', (0, -.1, -.12), (.17, .17, .16))], H, .03, 4, eltern=k); zotteln([((cos(a) * .2, .02 + sin(a) * .2, .28), (cos(a) * .6, .9 + sin(a) * .3, .35), .5, .11, .35) for a in [q * .42 for q in range(15)]] + [((x, -.2, .3), (x, .8, .8), .4, .09, .35) for x in (-.12, 0, .12)], mat('#17131f', .4, 0, .4, lack=.5), mat('#2e2740', .4, 0, .4, lack=.5), k)
    for s in (-1, 1): kugel((.06, .04, .042), AUGE('#ff1f3a', 9), (s * .11, -.245, .1), (0, s * 14, 0), k, 12); rohr([(s * .03, -.275, .13), (s * .2, -.22, .2)], [.03, .02], mat('#17131f', .4), k, 8); rohr([(s * .25, 0, .05), (s * .4, .08, .22)], [.07, .006], H, k, 8, platt=.5); rohr([(s * .05, -.26, -.13), (s * .05, -.285, -.25)], [.026, .003], KN(), k, 8)
    rohr([(0, -.26, .06), (0, -.32, -.03)], [.03, .045], H, k, 8); kugel((.1, .04, .025), mat('#7a0f1f', .4), (0, -.25, -.13), eltern=k)
    for n, s in (('L', -1), ('R', 1)):
        rohr([(0, 0, .04), (0, 0, -.52)], [.16, .12], D, G['a' + n], 14); rohr([(0, 0, 0), (0, 0, -.42)], [.12, .15], D, G['u' + n], 14); ringe(.145, .04, GO, (0, 0, -.4), eltern=G['u' + n]); hand_kn(G['u' + n], -.5, H, 1.8, mat('#3a0a18', .3)); rohr([(0, 0, .03), (0, 0, -.65)], [.16, .12], D, G['b' + n], 14); rohr([(0, 0, 0), (0, 0, -.7)], [.13, .11], LEDER('#1c1420'), G['n' + n], 14); kugel((.11, .25, .09), LEDER('#1c1420'), (0, -.1, -.74), eltern=G['n' + n])
        w = G['f' + n] = leer('fl', (s * .2, .34, .85), G['r']); P = [(s * .55, .1, .75), (s * 1.6, .16, .55), (s * 1.45, .16, -.15), (s * .95, .14, -.5), (s * .4, .1, -.55)]
        knochen((0, 0, 0), P[0], .06, F, w); [rohr([P[0], Vector(P[0]).lerp(Vector(q), .5) + Vector((0, 0, .1)), q], [.055, .04, .008], F, w, 8) for q in P[1:]]; rohr([P[0], (s * .52, .02, 1.02)], [.05, .004], KN(), w, 8)
        for a, c in zip(P[1:], P[2:]): m_ = (Vector(a) + Vector(c)) / 2 * .86 + Vector(P[0]) * .14; o = netz([P[0], a, m_, c], [(0, 1, 2, 3)], mat('#8d1430', .6, 0, .2, .2, 4), False, w); o.modifiers.new('d', 'SOLIDIFY').thickness = .025
        o = netz([(0, 0, 0), P[0], P[4]], [(0, 1, 2)], mat('#8d1430', .6, 0, .2, .2, 4), False, w); o.modifiers.new('d', 'SOLIDIFY').thickness = .025
    return G
def bvamp_p(G, t, art):
    a = t * 6.28; stand(G); dr(G['bL'], 10); dr(G['nL'], 26); dr(G['bR'], 22); dr(G['nR'], 34); G['h'].location.z = 1.62 + .08 * sin(a); s = schlag(t) if art == 'hau' else 0; dr(G['r'], 6 + 14 * s); dr(G['k'], -4)
    for n, q in (('L', 1), ('R', -1)): dr(G['f' + n], 0, q * (18 * cos(a)), q * 12 * cos(a)); dr(G['a' + n], -30 + 80 * min(0, s) - 25 * max(0, s), -q * (30 + 6 * sin(a))); dr(G['u' + n], -48 + 30 * max(0, s))

def blich():
    G = rig(1.45, .2, 1.0, .5, .36, .6, .55); B = mat('#1f4f96', .85, 0, .25, .2, 4, stoff=.6); B2 = mat('#142b5c', .85, 0, .25, .2, 4, stoff=.5); M = mat('#8fb4d8', .28, 1, .7, .2, 5); E = mat('#7fdcff', .1, 0, .5, .1, 3, glut=1.1, lack=1, dunkel=.2); K = mat('#cfdbe6', .55, 0, .3, .2, 4, dunkel=.75)
    h = G['h']; dreh([(.34, 1.1), (.46, .95), (.38, .6), (.34, .2), (.44, -.3), (.62, -.85), (.75, -1.3)], B, eltern=h, seg=60, welle=lambda a, t: 1 + .08 * t * sin(a * 10), zu=False); fetzen(h, B, .72, .3, 18, -1.24, .72); platte([(-.17, -1.2), (.17, -1.2), (.13, .5), (-.13, .5)], .04, B2, (0, -.52, .0), (-13, 0, 0), h, .012); [platte([(0, .11), (.075, 0), (0, -.11), (-.075, 0)], .06, E, (0, -.43 - .07 * q, .42 - .34 * q), eltern=h, fase=.01) for q in range(5)]
    rohr([(cos(a) * .38, sin(a) * .38, .22) for a in [k * pi / 8 for k in range(17)]], .07, M, h, 8); [rohr([(cos(a) * .76, sin(a) * .76, -1.2), (cos(a) * .86, sin(a) * .86, -1.42)], [.08, .005], E, h, 6) for a in [q * .42 for q in range(15)]]; cape(G['r'], B2, .55, 1.0, 2.15, .32, M)
    k = G['k']; schaedel(k, 1.55, K, '#5fe0ff', (0, -.04, .02), 10, 1.4); bosskrone(k, .36, .36, M, '#5fe0ff', 7, .3); [rohr([(s * .3, 0, .4), (s * .68, .05, .5), (s * .82, 0, .85), (s * .7, -.05, 1.2)], [.11, .1, .07, .006], mat('#2c3e58', .4, 0, .6, .2), k, 12) for s in (-1, 1)]
    for n, s in (('L', -1), ('R', 1)):
        kugel((.33, .32, .2), M, (s * .06, 0, .08), eltern=G['a' + n], form=lambda v: (v.x, v.y, max(v.z, -.25))); [rohr([(s * (q * .13), .02, .2 - .04 * q), (s * (.06 + q * .22), .04, .68 - .13 * q)], [.09, .004], E, G['a' + n], 6) for q in range(3)]
        rohr([(0, 0, .03), (0, 0, -.52)], [.18, .16], B, G['a' + n], 14); rohr([(0, 0, .02), (0, 0, -.42)], [.16, .27], B, G['u' + n], 18); knochen((0, 0, -.2), (0, 0, -.5), .05, K, G['u' + n]); hand_kn(G['u' + n], -.56, K, 1.7)
    st = G['st'] = leer('stab', (0, -.08, -.6), G['uR']); rohr([(0, 0, -1.3), (0, 0, 1.0)], .06, M, st, 10); [rohr([(cos(a) * .07, sin(a) * .07, .95), (cos(a) * .3, sin(a) * .3, 1.15), (cos(a) * .2, sin(a) * .2, 1.55)], [.06, .06, .006], M, st, 8) for a in (0, pi / 2, pi, 1.5 * pi)]
    dreh([(.01, -.3), (.15, 0), (.12, .2), (.01, .48)], E, (0, 0, 1.25), eltern=st, seg=6); so = G['so'] = leer('seele', (0, -.2, -.78), G['uL']); dreh([(.01, -.2), (.13, 0), (.01, .24)], mat('#b8f4ff', .1, glut=3, lack=1), (0, 0, 0), eltern=so, seg=6); return G
def blich_p(G, t, art):
    a = t * 6.28; stand(G); s = schlag(t) if art == 'hau' else 0; G['h'].location.z = 1.52 + .05 * sin(a); dr(G['h'], 0, 2 * sin(a)); dr(G['r'], 4 + 10 * s); dr(G['k'], 0, 0, 5 * sin(a)); dr(G['aR'], -34 + 50 * min(0, s), 16); dr(G['uR'], -42); dr(G['st'], 72 - 48 * min(0, s) + 22 * max(0, s)); dr(G['aL'], -44, -22); dr(G['uL'], -62); G['so'].rotation_euler = (R(106), 0, a)

def bdrag():
    G = vierbein(1.35, .72, .5, .55); K, K2 = KN(), KNA(); GL = AUGE('#ff6a1a', 6); h = G['h']; F = mat('#5a3a34', .7, 0, .35, .35, 4)
    rohr([(0, 1.0, .1), (0, .5, .28), (0, -.2, .32), (0, -.8, .3)], [.1, .13, .14, .12], K, h, 10); [rohr([(0, y, .36), (0, y + .1, .72 - .12 * abs(y))], [.09, .006], K2, h, 8) for y in (-.7, -.4, -.1, .2, .5, .8)]
    for q in range(6):
        y = -.68 + q * .24; w = .56 - .05 * abs(q - 1.5)
        for s in (-1, 1): rohr([(0, y, .32), (s * w * .8, y, .22), (s * w, y - .03, -.1), (s * w * .6, y - .06, -.42), (s * .06, y - .06, -.48)], [.06, .075, .075, .06, .04], K, h, 8)
    kugel((.36, .62, .36), GL, (0, -.15, -.08), eltern=h); kugel((.32, .26, .2), K, (0, .75, .08), eltern=h)
    n1 = G['h1'] = leer('h1', (0, -.8, .32), h); n2 = G['h2'] = leer('h2', (0, -.55, .5), n1); k = G['k'] = leer('k', (0, -.45, .45), n2)
    for e, z in ((n1, (0, -.55, .5)), (n2, (0, -.45, .45))): [kugel((.15, .13, .13), K, Vector(z) * (q / 4), eltern=e, seg=14) for q in range(5)]; [rohr([Vector(z) * (q / 4) + Vector((0, .08, .08)), Vector(z) * (q / 4) + Vector((0, .3, .34))], [.07, .005], K2, e, 8) for q in range(4)]
    klumpen([('k', (0, 0, .05), (.32, .33, .27)), ('s', (0, -.2, 0), (0, -.72, -.08), .22, .15), ('k', (-.24, -.08, .02), (.12, .16, .1)), ('k', (.24, -.08, .02), (.12, .16, .1))], K, .035, 4, eltern=k)
    for s in (-1, 1): kugel((.09, .1, .08), SCHW(), (s * .22, -.24, .12), eltern=k, seg=14); kugel(.055, GL, (s * .24, -.28, .12), eltern=k, seg=10); kugel((.035, .05, .035), SCHW(), (s * .07, -.84, .0), eltern=k, seg=8); rohr([(s * .2, .12, .2), (s * .36, .45, .4), (s * .34, .85, .38), (s * .3, 1.05, .6)], [.12, .1, .07, .005], K2, k, 10); rohr([(s * .29, .1, .02), (s * .5, .32, .02)], [.08, .005], K2, k, 8); [rohr([(s * (.16 - .02 * q), -.4 - .13 * q, -.1), (s * (.16 - .02 * q), -.41 - .13 * q, -.27)], [.035, .003], K, k, 6) for q in range(4)]
    j = G['j'] = leer('j', (0, -.05, -.14), k); rohr([(-.22, 0, 0), (-.16, -.4, -.05), (0, -.72, -.05), (.16, -.4, -.05), (.22, 0, 0)], [.06, .07, .08, .07, .06], K, j, 10); kugel((.12, .36, .04), GL, (0, -.35, -.02), eltern=j); [rohr([(s * .14, -.3 - .14 * q, -.02), (s * .14, -.31 - .14 * q, .13)], [.03, .003], K, j, 6) for s in (-1, 1) for q in range(3)]
    for n in ('vL', 'vR', 'hL', 'hR'): knochen((0, 0, .05), (0, 0, -.55), .1, K, G['b' + n]); knochen((0, 0, 0), (0, 0, -.62), .085, K, G['n' + n]); [rohr([(0, 0, -.62), (x, -.22, -.7), (x * 1.3, -.38, -.74)], [.09, .07, .008], K, G['n' + n], 8) for x in (-.14, 0, .14)]
    s_ = h; y0 = Vector((0, 1.0, .1))
    for q in range(4): e = G['s%d' % q] = leer('s', y0, s_); d = Vector((0, .36, -.04)); r_ = .11 - .02 * q; [kugel(r_, K, d * (i / 3), eltern=e, seg=12) for i in range(4)]; rohr([(0, .1, .05), (0, .24, .28 - .04 * q)], [.06, .005], K2, e, 6); y0 = d; s_ = e
    platte([(0, .3), (.16, 0), (0, -.12), (-.16, 0)], .05, K2, (0, .5, 0), (-90, 0, 0), s_, .02)
    for s, n in ((-1, 'L'), (1, 'R')):
        w = G['f' + n] = leer('fl', (s * .3, -.35, .42), h); P = [(s * .6, .1, .95), (s * 1.75, .3, 1.15), (s * 1.95, .5, .3), (s * 1.45, .65, -.2), (s * .75, .6, -.25)]
        knochen((0, 0, 0), P[0], .085, K, w); [rohr([P[0], Vector(P[0]).lerp(Vector(q), .5) + Vector((0, 0, .12)), q], [.075, .055, .01], K, w, 8) for q in P[1:]]; rohr([P[0], (s * .55, 0, 1.3)], [.06, .004], K2, w, 8)
        for a, c in zip(P[1:], P[2:]): m_ = (Vector(a) + Vector(c)) / 2 * .8 + Vector(P[0]) * .2; o = netz([P[0], a, m_, c], [(0, 1, 2, 3)], F, False, w); o.modifiers.new('d', 'SOLIDIFY').thickness = .025
    return G
def bdrag_p(G, t, art):
    a = t * 6.28; s = schlag(t) if art == 'hau' else 0; trab(G, t if art == 'geh' else .12, 18, 26, .05, dict(vL=0, vR=pi, hL=pi, hR=0)); dr(G['h'], 2 * sin(a) - 8 * min(0, s)); dr(G['h1'], 10 * s + 3 * sin(a)); dr(G['h2'], 18 * s + 4 * sin(a + 1)); dr(G['k'], 26 + 10 * s - 3 * sin(a)); dr(G['j'], 12 + 8 * sin(a) + 24 * abs(s))
    for n, q in (('L', 1), ('R', -1)): dr(G['f' + n], 0, q * (-4 + 14 * cos(a)), q * 8)
    for q in range(4): dr(G['s%d' % q], -4, 0, 14 * sin(a - q * .8))

# Name: (bau, pose, Bildgroesse in Blender-Einheiten, Pixel, Mitte z)
LISTE = {n: (globals()[n], globals()[n + '_p'], *q) for n, q in dict(
    skel=(3.4, 176, 1.15), zomb=(3.0, 160, 1.0), bat=(2.9, 152, 1.05), ghost=(2.9, 152, 1.05), ghoul=(3.2, 168, .95), knight=(3.4, 176, 1.15), mummy=(3.0, 160, 1.0), wraith=(3.1, 160, 1.1), golem=(4.6, 240, 1.3), necro=(3.4, 176, 1.2), hound=(3.4, 176, .8),
    boss=(6.6, 320, 1.9), bplague=(5.2, 256, 1.5), bvamp=(6.0, 288, 2.0), blich=(5.8, 288, 2.0), bdrag=(7.4, 352, 1.5)).items()}
