"""python3 symbole.py <ziel> <i/n> [name,name]   79 Symbole fuer die Oberflaeche + Zauber-Teile (fx_*)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
Z, T = sys.argv[1], [int(x) for x in sys.argv[2].split('/')]; os.makedirs(Z, exist_ok=True)
# ---- Farben ----
G = lambda: GOLD()
SI = lambda: mat('#c9d2de', .26, 1, .5, .12, 6)
EI = lambda: mat('#6d717d', .4, 1, .7, .2, 6)
HO = lambda: mat('#85522a', .6, 0, .45, .3, 5, relief=.35)
KN = lambda: mat('#e8dcbc', .6, 0, .4, .18, 4, sss=.1)
SW = lambda: mat('#1a1318', .8, kante=0, fleck=0, dunkel=0)
def P(c, r=.45, k=.4, g=0): return mat(c, r, 0, k, .1, 4, lack=.35, glut=g)
GF = lambda: P('#f0ab18', .3, .7, .12)  # helles Gold fuer flache Teile
def Q(c, g=1): return mat(c, .5, kante=0, fleck=0, dunkel=.2, glut=g)
def kr(r, n=32, x=0, z=0): return [(x + cos(k / n * 2 * pi) * r, z + sin(k / n * 2 * pi) * r) for k in range(n)]
def bg(r, a0, a1, n=12, x=0, z=0): return [(x + cos(radians(a0 + (a1 - a0) * k / n)) * r, z + sin(radians(a0 + (a1 - a0) * k / n)) * r) for k in range(n + 1)]
def st(n, R, r, w=90): return [(cos(radians(w + k * 180 / n)) * (r if k % 2 else R), sin(radians(w + k * 180 / n)) * (r if k % 2 else R)) for k in range(2 * n)]
def pl(u, d, m, y=0, **k): return platte(u, d, m, (0, y, 0), **k)
def R3(p, r, m, **k): return rohr([(x, 0, z) if len(q) == 2 else q for q in p for x, z in [(q[0], q[-1])]], r, m, **k)
def flamme(c1='#e8330c', c2='#ff8a14', c3='#ffe066', y=0):
    for s, m, d, o in ((1, Q(c1, .7), .5, 0), (.68, Q(c2, 1), .6, -.16), (.38, Q(c3, 1.3), .7, -.32)):
        u = [(0, -1), (.55, -.85), (.82, -.35), (.72, .15), (.5, .5), (.46, .18), (.3, .1), (.22, .7), (-.08, 1.25), (-.12, .65), (-.45, .3), (-.52, .55), (-.78, .05), (-.8, -.4), (-.52, -.86)]
        platte([(x * s, z * s - (1 - s) * .72) for x, z in u], d, m, (0, y, 0), fase=.12)
def wolke(m, z=0, y=0, s=1): klumpen([('k', (-.6 * s, y, z), (.45 * s,) * 3), ('k', (0, y, z + .22 * s), (.62 * s,) * 3), ('k', (.62 * s, y, z), (.42 * s,) * 3), ('k', (.1 * s, y, z - .15 * s), (.7 * s, .4 * s, .32 * s))], m, .06, 3)
def blitz(m, x=0, z=0, s=1, y=0): platte([(x + a * s, z + b * s) for a, b in ((.25, 1.1), (-.6, -.1), (-.08, -.1), (-.3, -1.1), (.62, .25), (.1, .25), (.55, 1.1))], .3, m, (0, y, 0), fase=.05)
def totenkopf(m, auge):
    kugel((.85, .8, .78), m, (0, 0, .25)); kasten((.82, .6, .55), m, (0, -.22, -.5), fase=.14, oben=1.2)
    for q in (-1, 1): kugel((.25, .2, .26), auge, (q * .33, -.66, .12))
    kasten((.14, .12, .2), auge, (0, -.76, -.2), oben=.3)
    for q in (-.24, 0, .24): kasten((.05, .1, .3), SW(), (q, -.52, -.66), fase=.01)
def kristall(x, z, h, r, m, rot=0, y=0): return dreh([(r * .7, 0), (r, h * .3), (r * .8, h * .72), (.01, h)], m, (x, y, z), (0, rot, 0), seg=6)
def stab(m, a=(-.75, -1.05), b=(.75, 1.05), r=.09): rohr([(a[0], 0, a[1]), ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), (b[0], 0, b[1])], r, m)
def krone(m, s=1, z=0, e=1):
    dreh([(.8 * s, 0), (.86 * s, .3 * s), (.8 * s, .3 * s), (.74 * s, 0)], m, (0, 0, z), zu=False, seg=40); ringe(.83 * s, .08 * s, m, (0, 0, z)); ringe(.86 * s, .06 * s, m, (0, 0, z + .32 * s))
    for k in range(8):
        a = k / 8 * 2 * pi - pi / 2; h = .95 if k % 2 == 0 else .62; o = netz([(-.3 * s, 0, 0), (.3 * s, 0, 0), (0, 0, h * s), (-.3 * s, .1 * s, 0), (.3 * s, .1 * s, 0), (0, .1 * s, h * s)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m, True, None, (cos(a) * .86 * s, sin(a) * .86 * s, z + .3 * s), (0, 0, math.degrees(a) + 90), fase=.02)
        kugel(.09 * s, m, (cos(a) * .84 * s, sin(a) * .84 * s, z + (.33 + h) * s))
        if e and k % 2 == 0: stein((.13 * s, .1, .15 * s), edel('#d01a30' if k % 4 == 0 else '#2a62e0'), (cos(a) * .9 * s, sin(a) * .9 * s, z + .17 * s), (0, 0, math.degrees(a) + 90))
def schwert(sp, x0=-1):
    e = leer('s'); e.rotation_euler = (0, radians(sp * 40), 0)
    platte([(-.13, -.35), (.13, -.35), (.13, 1.1), (0, 1.35), (-.13, 1.1)], .09, SI(), eltern=e, fase=.035); kasten((.62, .16, .13), G(), (0, 0, -.42), eltern=e); rohr([(0, 0, -.45), (0, 0, -.65), (0, 0, -.9)], .08, mat('#5a2a1a', .8, relief=.4), e); kugel(.12, G(), (0, 0, -.97), eltern=e)
def pfeil(m, u=1, z=0): pl([(-.24, -.7 * u + z), (.24, -.7 * u + z), (.24, .1 * u + z), (.62, .1 * u + z), (0, .95 * u + z), (-.62, .1 * u + z), (-.24, .1 * u + z)][::u], .34, m, fase=.06)
def muenze(x=0, z=0, y=0, rot=(90, 0, 0), kr_=1, r=1):
    e = leer('m', (x, y, z)); e.rotation_euler = [radians(a) for a in rot]; dreh([(.84 * r, -.12), (.95 * r, -.08), (.95 * r, .08), (.84 * r, .12), (.78 * r, .12), (.76 * r, .06)], G(), eltern=e, seg=48); dreh([(.77 * r, -.07), (.77 * r, .07)], mat('#d98f14', .4, 1, .2, .1), eltern=e, seg=40)
    if kr_: platte([(-.42, -.3), (.42, -.3), (.52, .3), (.22, .02), (0, .42), (-.22, .02), (-.52, .3)], .12, G(), (0, 0, .1), (-90, 0, 0), e, fase=.03)
def burg():
    m = mat('#8d8a9c', .8, 0, .45, .25, 3, relief=.4); d = P('#3a4f9a', .6)
    kasten((1.3, .6, .9), m, (0, 0, -.45))
    for x, h in ((-.75, 1.25), (.75, 1.25), (0, 1.7)):
        dreh([(.33, -.95), (.3, -.95 + h), (.38, -.9 + h), (.38, -.75 + h)], m, (x, .15 if not x else -.1, 0), seg=16); dreh([(.37, -.78 + h), (.02, -.1 + h)], d, (x, .15 if not x else -.1, 0), seg=16)
    platte([(-.2, -.9), (.2, -.9)] + bg(.2, 0, 180, 8, 0, -.55), .1, HO(), (0, -.36, 0), fase=.02)
def haus():
    kasten((1.4, 1, .95), mat('#d9c08c', .8, relief=.2), (0, 0, -.4)); d = P('#b0282c', .6); netz([(-1, -.75, .05), (1, -.75, .05), (1, .75, .05), (-1, .75, .05), (-.75, 0, .95), (.75, 0, .95)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], d, True, fase=.05)
    kasten((.36, .12, .6), HO(), (-.2, -.5, -.57)); kasten((.32, .1, .3), Q('#ffc24a', .8), (.35, -.5, -.3)); kasten((.24, .24, .6), EI(), (.45, .2, .7))
def text(t, m, s=2.2):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = s; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .14; c.bevel_depth = .05; c.offset = .05; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return setz(me, m, False, rot=(90, 0, 0))
def welle_(m): 
    for k in range(3): rohr([(-1.1 + x * .22, 0, .5 - k * .5 + .16 * sin(x * 1.25)) for x in range(11)], .13, m)
def spirale(m, n=1, r=1, dreh_=1.6, d=.13):
    for j in range(n): rohr([(cos(j / n * 2 * pi + t / 14 * dreh_ * pi * 2) * r * (1 - t / 15), 0, sin(j / n * 2 * pi + t / 14 * dreh_ * pi * 2) * r * (1 - t / 15)) for t in range(15)], [d * (1 - t / 24) for t in range(15)], m)
def pfeilring(m):
    for q in (0, 180): e = leer('p'); e.rotation_euler = (0, radians(q), 0); rohr([(x, 0, z) for x, z in bg(.75, 20, 150)], .16, m, e); platte([(-.36, 0), (.36, 0), (0, -.48)], .3, m, (.75, 0, .3), (0, 8, 0), e, fase=.04)
def herz(c): platte([(sin(t) ** 3 * 1.0, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) / 15) for t in [k / 40 * 2 * pi for k in range(40)]], .5, P(c, .3), fase=.16)
def buch():
    m = P('#8a1c2a', .6); kasten((1.7, .1, 2.1), m, (0, -.2, 0)); kasten((1.7, .1, 2.1), m, (0, .2, 0)); kasten((.12, .5, 2.1), m, (-.82, 0, 0)); kasten((1.6, .34, 1.94), mat('#eadfc0', .9), (0, 0, 0), fase=.01)
    for x, z in ((-.7, .85), (.7, .85), (-.7, -.85), (.7, -.85)): kasten((.34, .14, .34), GF(), (x, -.21, z))
    stein((.3, .14, .3), edel('#2a62e0'), (0, -.3, 0)); ringe(.36, .07, G(), (0, -.26, 0), (90, 0, 0))
def rolle(): 
    m = mat('#e3cf9c', .85, relief=.2); kasten((1.4, .08, 1.7), m, fase=.02)
    for z in (-.9, .9): dreh([(.17, -.85), (.17, .85)], m, (0, 0, z), (0, 90, 0), seg=16); dreh([(.09, -1.05), (.13, -1.0), (.09, -.9), (.09, .9), (.13, 1.0), (.09, 1.05)], G(), (0, 0, z), (0, 90, 0), seg=16)
    for k in range(4): kasten((1.0 if k < 3 else .6, .04, .07), P('#6a4a26'), (0 if k < 3 else -.2, -.06, .5 - k * .32), fase=.01)
def hammer(): stab(HO(), (0, -1.2), (0, .5), .1); kasten((1.5, .7, .75), SI(), (0, 0, .75), fase=.1); kasten((.3, .76, .81), G(), (0, 0, .75)); ringe(.13, .05, G(), (0, 0, -1.1))
def axt(): stab(HO(), (.35, -1.2), (.35, 1.1), .1); platte([(.4, .85), (-.2, 1.05), (-.75, 1), (-.95, .4), (-.75, -.2), (-.2, -.05), (.4, .2)], .22, SI(), fase=.08); kasten((.4, .4, .55), EI(), (.38, 0, .52))
def dreizack():
    stab(G(), (0, -1.3), (0, .1), .09); rohr([(-.6, 0, .75), (-.55, 0, .25), (0, 0, .05), (.55, 0, .25), (.6, 0, .75)], .1, G())
    for x, z in ((-.6, .7), (0, .9), (.6, .7)): stab(G(), (x, .1), (x, z), .09); platte([(-.2, 0), (.2, 0), (0, .5)], .12, G(), (x, 0, z), fase=.03)
def schloss(): kasten((1.4, .6, 1.1), G(), (0, 0, -.35), fase=.12); rohr([(-.45, 0, .1), (-.45, 0, .6), (0, 0, 1.05), (.45, 0, .6), (.45, 0, .1)], .13, SI()); kugel((.17, .1, .17), SW(), (0, -.3, -.25)); kasten((.12, .1, .4), SW(), (0, -.3, -.5))
def zahnrad(): 
    u = []
    for k in range(9):
        a = k / 9 * 360; u += bg(.72, a, a + 16, 2) + bg(1.02, a + 21, a + 35, 2)
    pl(u, .4, EI(), fase=.05); ringe(.42, .1, SI(), (0, -.2, 0), (90, 0, 0)); kugel((.3, .24, .3), SW(), (0, -.05, 0))
def wuerfel():
    e = leer('w'); e.rotation_euler = (radians(24), 0, radians(38)); kasten((1.4, 1.4, 1.4), P('#f4ecdc', .3), eltern=e, fase=.2); r = P('#b01c2c')
    for x, z in ((0, 0),): kugel((.2, .07, .2), r, (x, -.7, z), eltern=e)
    for x, z in ((-.36, -.36), (.36, .36), (-.36, .36), (.36, -.36)): kugel((.07, .15, .15), r, (.7, x, z), eltern=e); kugel((.15, .07, .15), r, (x, -.7, z), eltern=e)
    for x in (-.36, .36): kugel((.15, .15, .07), r, (x, x, .7), eltern=e)
def kiste_(auf=0): kasten((1.7, 1.1, .8), HO(), (0, 0, -.35)); platte([(cos(a * pi / 12) * .56, sin(a * pi / 12) * .6) for a in range(13)], 1.7, HO(), (0, 0, .08), (0, 0, 90)); [platte([(cos(a * pi / 12) * .6, sin(a * pi / 12) * .65) for a in range(13)], .2, G(), (x, 0, .08), (0, 0, 90)) for x in (-.72, .72)]; [kasten((.2, 1.18, .86), G(), (x, 0, -.35)) for x in (-.72, .72)]; kasten((1.76, 1.18, .1), G(), (0, 0, .06)); kasten((.36, .2, .4), G(), (0, -.6, 0)); kugel(.08, SW(), (0, -.71, 0))
def sanduhr():
    g = mat('#bfe0f0', .1, 0, .3, 0, alpha=.45, dunkel=0); dreh([(.6, -.85), (.6, -.6), (.1, 0), (.6, .6), (.6, .85)], g, seg=24); dreh([(.5, -.82), (.45, -.55), (.02, -.2)], P('#f0b83a'), seg=20); dreh([(.02, .02), (.38, .4), (.4, .45)], P('#f0b83a'), seg=20)
    for z in (-.95, .95): dreh([(.75, -.1), (.8, 0), (.75, .1)], G(), (0, 0, z), seg=24)
    for a in (0.5, 2.6, 4.7): rohr([(cos(a) * .68, sin(a) * .68, -.9), (cos(a) * .68, sin(a) * .68, 0), (cos(a) * .68, sin(a) * .68, .9)], .06, G())
def trophaee():
    dreh([(.55, -1), (.6, -.85), (.3, -.75), (.13, -.55), (.13, -.2), (.45, .05), (.72, .5), (.78, 1), (.7, 1), (.6, .6)], G(), seg=32); kugel((.62, .62, .05), mat('#8a5a08', .5, 1), (0, 0, .8))
    for q in (-1, 1): rohr([(q * .7, 0, .85), (q * 1.1, 0, .8), (q * 1.05, 0, .35), (q * .55, 0, .15)], .08, G())
    stein((.24, .12, .24), edel('#d01a30'), (0, -.72, .45))
def baum(): rohr([(0, 0, -1.1), (.05, 0, -.5), (0, 0, .1)], [.24, .16, .12], HO()); klumpen([('k', (-.5, 0, .1), (.5,) * 3), ('k', (.5, 0, .15), (.5,) * 3), ('k', (0, 0, .6), (.6,) * 3), ('k', (0, -.3, .1), (.5,) * 3)], mat('#4c9a34', .8, 0, .4, .25, 4, relief=.6), .06, 2, lambda c, n: c + n * noise.noise(c * 4) * .14); [kugel(.12, G(), p) for p in ((-.55, -.5, .15), (.45, -.55, .3), (0, -.55, .75), (.1, -.75, -.05))]
def stand():
    kasten((1.7, .8, .5), HO(), (0, 0, -.65))
    for x in (-.8, .8): stab(HO(), (x, -.9), (x, .6), .07)
    for k in range(6): c = P('#c02432', .7) if k % 2 else P('#f2ead8', .7); kasten((.34, 1.3, .1), c, (-.85 + k * .34, -.1, .75), (24, 0, 0), fase=.02); kugel((.17, .1, .16), c, (-.85 + k * .34, -.72, .48))
    [muenze(x, -.25, -.1, (15, 0, 0), 0, .25) for x in (-.4, .4)]; stein(.2, edel('#2a62e0'), (0, -.1, -.22))
def oger(m, x): kugel(.36, m, (x, 0, .55)); klumpen([('k', (x, 0, -.35), (.5, .35, .62))], m, .06)
D = dict(
  coin=lambda: muenze(), crown=lambda: krone(G(), 1, -.5), swords=lambda: (schwert(1), schwert(-1)), stall=stand, tree=baum, trophy=trophaee, home=haus,
  pause=lambda: [kasten((.6, .5, 1.9), GF(), (x, 0, 0), fase=.1) for x in (-.5, .5)], play=lambda: pl([(-.65, -1), (1, 0), (-.65, 1)], .5, GF(), fase=.12),
  fire=flamme, snow=lambda: [(rohr([(0, 0, 0), (cos(a) * .5, 0, sin(a) * .5), (cos(a) * 1.1, 0, sin(a) * 1.1)], .1, P('#bfeaff', .2)), [rohr([(cos(a) * .65, 0, sin(a) * .65), (cos(a) * .65 + cos(a + s) * .2, 0, sin(a) * .65 + sin(a + s) * .2), (cos(a) * .65 + cos(a + s) * .4, 0, sin(a) * .65 + sin(a + s) * .4)], .075, P('#7fd0f5', .2)) for s in (-1, 1)]) for a in [k * pi / 3 + pi / 6 for k in range(6)]],
  bolt=lambda: blitz(Q('#ffc814', .55)), ring=lambda: (ringe(.8, .2, Q('#ff6a14', .9), rot=(90, 0, 0)), [platte([(-.16, 0), (.16, 0), (.05, .5)], .2, Q('#ffc02a', 1.1), (cos(a) * .9, 0, sin(a) * .9), (0, 90 - math.degrees(a), 0), fase=.05) for a in [k * pi / 5 for k in range(10)]]),
  blizzard=lambda: (wolke(P('#c9e4f5', .7), .45), [stein((.2, .16, .2), P('#7fd0f5', .15), (x, -.2, z)) for x, z in ((-.6, -.4), (0, -.7), (.6, -.4), (-.3, -1.05), (.35, -1.1))]), storm=lambda: (wolke(P('#77809c', .7), .5), blitz(Q('#ffc814', .6), .05, -.45, .75, -.3)),
  meteor=lambda: (klumpen([('k', (-.4, 0, -.45), (.62,) * 3)], mat('#6a3a22', .8, 0, .5, .3, 4, relief=.6), .06, 2, lambda c, n: c + n * noise.noise(c * 3) * .2), [rohr([(-.4 + x, .1, -.4 + z), (.3 + x, .1, .3 + z), (1.1 + x * 1.2, .1, 1.1 + z * 1.2)], [.3, .2, .02], Q(c, .9)) for x, z, c in ((0, 0, '#ffc02a'), (-.35, .15, '#ff6a14'), (.15, -.35, '#ff6a14'))]),
  orb=lambda: (kugel(.75, mat('#9a3cf0', .08, 0, .2, .4, 2, glut=.4, lack=1), (0, 0, .25)), dreh([(.7, -1), (.72, -.85), (.4, -.65), (.55, -.4), (.42, -.4)], G(), seg=28)),
  skull=lambda: totenkopf(KN(), SW()), poison=lambda: totenkopf(P('#7fc23a', .5), SW()), hammer=hammer, ice=lambda: [kristall(x, -1, h, r, P('#7fd4f7', .12), w) for x, h, r, w in ((0, 2.1, .42, 0), (-.5, 1.4, .32, -16), (.5, 1.5, .32, 14), (-.85, .85, .22, -30), (.85, .85, .22, 28))],
  sun=lambda: (kugel((.6, .4, .6), Q('#ffd23a', .7)), [platte([(-.2, 0), (.2, 0), (0, .48)], .25, G(), (cos(a) * .72, 0, sin(a) * .72), (0, 90 - math.degrees(a), 0), fase=.04) for a in [k * pi / 5 for k in range(10)]]), tornado=lambda: [ringe(.25 + k * .17, .13, P('#dfe8f2' if k % 2 else '#9fb2c8', .5), (.18 * sin(k * 1.4), 0, -1 + k * .42), (8, 6, 0)) for k in range(5)],
  volcano=lambda: (dreh([(1.15, -1), (.75, -.3), (.4, .35), (.28, .35)], mat('#5a4648', .85, 0, .4, .3, 3, relief=.6), seg=24, welle=lambda a, t: 1 + .08 * sin(a * 7)), kugel((.32, .32, .12), Q('#ff7a14', 1.4), (0, 0, .38)), [rohr([(0, -.1, .3), (x * .5, -.4, 0), (x, -.75, -.5)], [.14, .1, .05], Q('#ff6a14', 1.2)) for x in (-.4, .3)], [kugel(r, Q('#ffb02a', 1.2), p) for r, p in ((.16, (-.4, 0, .9)), (.2, (.1, 0, 1.1)), (.13, (.5, 0, .8)))]),
  vortex=lambda: (spirale(P('#9a4cf5', .3, g=.35), 3, 1.1, .8, .17), kugel(.32, SW())), star=lambda: pl(st(5, 1.1, .5), .4, GF(), fase=.1), sparkle=lambda: [platte([(x + a * s, z + b * s) for a, b in st(4, 1, .28)], .3 * s, Q('#ffd84a', .45), fase=.05) for x, z, s in ((-.15, -.1, .9), (.75, .75, .42), (.7, -.8, .34))],
  hourglass=sanduhr, eye=lambda: (klumpen([('k', (0, 0, 0), (1.1, .5, .68))], P('#f4efe6', .25), .05), kugel((.44, .2, .44), P('#2a72d8', .2), (0, -.42, 0)), kugel((.21, .12, .21), SW(), (0, -.58, 0)), rohr([(-1.1, -.1, .05), (0, -.3, .8), (1.1, -.1, .05)], .12, G()), rohr([(-1.1, -.1, -.05), (0, -.3, -.8), (1.1, -.1, -.05)], .12, G())),
  bag=lambda: (klumpen([('k', (0, 0, -.35), (.95, .75, .72)), ('k', (0, 0, .4), (.35, .3, .35))], mat('#a06a34', .8, 0, .4, .25, 4, relief=.3), .06), dreh([(.3, .55), (.55, .95), (.45, .95)], mat('#a06a34', .8), seg=20, welle=lambda a, t: 1 + .12 * sin(a * 6)), ringe(.36, .08, G(), (0, 0, .5)), muenze(0, -.35, -.72, (82, 0, 0), 1, .42)),
  shield=lambda: (platte([(-.85, .9), (0, 1.05), (.85, .9), (.82, -.1), (.5, -.7), (0, -1.1), (-.5, -.7), (-.82, -.1)], .24, SI(), fase=.05, woelb=.18), platte([(-.68, .74), (0, .87), (.68, .74), (.66, -.06), (.4, -.56), (0, -.88), (-.4, -.56), (-.66, -.06)], .16, P('#2d55b8', .4), (0, -.12, 0), fase=.03, woelb=.18), kasten((.2, .1, 1.5), G(), (0, -.22, 0)), kasten((1.1, .1, .2), G(), (0, -.2, .25))),
  heart=lambda: herz('#3fb84a'), hp=lambda: herz('#d8202e'), scroll=rolle, book=buch, boom=lambda: (pl(st(9, 1.15, .62, 80), .2, Q('#ff5a14', .7)), platte(st(9, .82, .42, 70), .3, Q('#ffb02a', .9), (0, -.1, 0)), platte(st(7, .45, .24), .4, Q('#fff2c0', 1), (0, -.2, 0))),
  clover=lambda: ([kugel((.4, .16, .4), P('#3fae3a', .5), (x, 0, z)) for x, z in ((-.4, .1), (.4, .1), (-.4, .75), (.4, .75))], rohr([(0, 0, .4), (.1, 0, -.4), (.35, 0, -1.1)], .09, P('#2f8a2c'))), arrow=lambda: pfeil(P('#48c04a', .35)), castle=burg,
  blood=lambda: dreh([(.02, 1.1), (.22, .6), (.55, .05), (.7, -.4), (.55, -.85), (.02, -1.05)], P('#c0141f', .12), seg=28), twins=lambda: (oger(P('#3a6ad8'), -.42), oger(P('#c02432'), .42)),
  target=lambda: ([dreh([(r, -.08 - k * .05), (r, .08 + k * .05)], P(c, .5), rot=(90, 0, 0), seg=40) for k, (r, c) in enumerate(((1.05, '#c02432'), (.8, '#f4ecdc'), (.55, '#c02432'), (.3, '#f4ecdc')))], stab(HO(), (.05, .05), (.9, .95), .05)), dagger=lambda: schwert(1), axe=axt, trident=dreizack, lock=schloss,
  question=lambda: text('?', P('#c9bfd8', .4), 2.8), check=lambda: R3([(-.8, 0), (-.25, -.65), (.9, .75)], .2, P('#3fc04a', .3), glatt=1), cross=lambda: [R3([(-.75 * q, -.75), (0, 0), (.75 * q, .75)], .21, P('#d8202e', .3)) for q in (-1, 1)],
  warn=lambda: (pl([(-1.1, -.9), (1.1, -.9), (0, 1.05)], .3, GF(), fase=.12), kasten((.2, .1, .75), SW(), (0, -.18, -.05), fase=.03, oben=1.4), kugel(.13, SW(), (0, -.18, -.65))), gear=zahnrad, dice=wuerfel, refresh=lambda: pfeilring(P('#4a9af0', .3)),
  up=lambda: (pfeil(GF(), 1, .25), rohr([(-.95, 0, -.4), (-.95, 0, -1), (0, 0, -1.02), (.95, 0, -1), (.95, 0, -.4)], .13, SI())), down=lambda: (platte([(-.24, .95), (-.24, .15), (-.62, .15), (0, -.65), (.62, .15), (.24, .15), (.24, .95)], .34, GF(), fase=.06), rohr([(-.95, 0, -.4), (-.95, 0, -1), (0, 0, -1.02), (.95, 0, -1), (.95, 0, -.4)], .13, SI())), box=kiste_,
  meat=lambda: (klumpen([('k', (-.25, 0, .25), (.75, .6, .7)), ('k', (.15, 0, -.2), (.45, .4, .45))], mat('#a8562a', .4, 0, .3, .3, 4, lack=.5), .06), rohr([(.2, 0, -.3), (.55, 0, -.65), (.85, 0, -.95)], .11, KN()), kugel(.17, KN(), (.95, 0, -.92)), kugel(.17, KN(), (.8, 0, -1.08))),
  wave=lambda: welle_(P('#3a8cf0', .15)), cloud=lambda: wolke(P('#eef4fb', .8)), wind=lambda: [rohr([(-1.1, 0, z), (0, 0, z), (w, 0, z), (w + .3, 0, z + .25 * s), (w, 0, z + .5 * s), (w - .2, 0, z + .35 * s)], .1, P('#d6e6f2', .4)) for z, w, s in ((.35, .3, 1), (-.05, .7, 1), (-.45, .2, -1))],
  chain=lambda: [ringe(.42, .13, SI(), (x, 0, z), (90, a, 0), seg=30) for x, z, a in ((-.62, .62, 0), (0, 0, 0), (.62, -.62, 0))], gem=lambda: netz([(cos(k * pi / 4) * r, sin(k * pi / 4) * r * .7, z) for r, z in ((.6, .55), (1, .15)) for k in range(8)] + [(0, 0, -1.05)], [tuple(range(8))[::-1]] + [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)] + [(8 + k, 8 + (k + 1) % 8, 16) for k in range(8)], P('#38b6f5', .06), False),
  fountain=lambda: (dreh([(1, -.9), (1.05, -.4), (.88, -.4), (.86, -.6)], mat('#9a98a8', .8, relief=.4), seg=12), kugel((.88, .88, .06), P('#3a9cf0', .05), (0, 0, -.5)), dreh([(.14, -.6), (.12, .2), (.45, .35), (.4, .4)], mat('#9a98a8', .8), seg=16), [rohr([(0, 0, .4), (cos(a) * .35, sin(a) * .35, .9), (cos(a) * .75, sin(a) * .75, -.4)], .06, P('#8fd4ff', .05)) for a in [k * 1.05 for k in range(6)]]),
  wall=lambda: [kasten((.72, .5, .4), P('#b0563a' if (k + z) % 2 else '#96442e', .85), (-.75 + k * .75 + (z % 2) * .2 - .1, 0, -.65 + z * .44), fase=.05) for z in range(4) for k in range(3)], coins=lambda: [muenze(x, z, y, (0, 0, 0), 0, .62) for x, y, n in ((-.5, 0, 4), (.5, .1, 6), (.05, -.6, 2)) for z in [-.9 + j * .25 for j in range(n)]],
  card=lambda: (kasten((1.3, .1, 1.9), P('#f4ecdc'), (-.2, .1, 0), (0, -14, 0)), kasten((1.3, .1, 1.9), P('#f4ecdc'), (.15, -.05, 0), (0, 10, 0)), platte([(0, .45), (.32, 0), (0, -.45), (-.32, 0)], .08, P('#c02432'), (.15, -.13, 0), (0, 10, 0))),
  cactus=lambda: [rohr(p, r, mat('#4aa040', .6, 0, .4, .2, 5, relief=.3)) for p, r in (([(0, 0, -1.1), (0, 0, 0), (0, 0, .9)], [.36, .38, .28]), ([(0, 0, -.2), (-.65, 0, -.1), (-.7, 0, .5)], .2), ([(0, 0, .1), (.65, 0, .15), (.7, 0, .7)], .2))],
  hand=lambda: klumpen([('k', (0, 0, -.45), (.62, .26, .6)), ('s', (.45, 0, -.5), (.95, 0, .05), .2, .15)] + [('s', (x, 0, -.1), (x * 1.25, 0, h), .18, .15) for x, h in ((-.45, .6), (-.15, .9), (.16, .88), (.45, .62))], mat('#f0b48a', .6, 0, .2, .08, 3, sss=.15), .05), pack=lambda: (kasten((1.5, .8, 1.5), mat('#8a5a30', .75, relief=.3), (0, 0, -.2), fase=.22), kasten((1.56, .86, .62), mat('#a87038', .75, relief=.3), (0, -.04, .4), fase=.2), kasten((.8, .3, .6), mat('#a87038', .75), (0, -.45, -.5), fase=.1), kasten((.26, .16, .3), G(), (0, -.5, .1)), rohr([(-.3, 0, .7), (0, 0, 1.1), (.3, 0, .7)], .08, HO())),
  phoenix=lambda: ([platte([(0, -.2), (q * .45, .1), (q * 1.25, .95), (q * 1.05, .2), (q * .95, -.1), (q * .7, -.25), (q * .55, -.5), (0, -.5)][::q], .18, Q('#ff6a14', .6), (0, .1, 0)) for q in (-1, 1)], klumpen([('k', (0, 0, -.15), (.3, .3, .5)), ('k', (0, -.1, .5), (.24,) * 3)], Q('#ffb02a', .5), .05), dreh([(.09, 0), (.005, .3)], P('#ffe8a0'), (0, -.32, .5), (90, 0, 0)), [rohr([(x * .3, 0, -.5), (x * .7, 0, -.9), (x, 0, -1.2)], [.14, .1, .02], Q('#ff4a14', .7)) for x in (-.4, 0, .4)]),
  lava=lambda: (klumpen([('k', (0, 0, -.3), (1.05, .8, .3)), ('k', (-.4, 0, -.1), (.4,) * 3), ('k', (.4, 0, -.15), (.35,) * 3)], Q('#ff6a14', .8), .06), [kugel(r, Q('#ffc83a', 1), p) for r, p in ((.2, (-.35, -.35, .25)), (.15, (.4, -.3, .3)), (.12, (.05, 0, .75)))]), beam=lambda: (rohr([(-1.1, 0, -1.1), (0, 0, 0), (1.1, 0, 1.1)], .2, Q('#fff2b0', 1.2)), [platte(st(4, .5, .13), .2, Q('#ffd84a', .8), (x, -.2, x), fase=.03) for x in (-.6, .5)]),
  anvil=lambda: (kasten((1.0, .7, .3), EI(), (0, 0, -.85), oben=.7), kasten((.5, .5, .6), EI(), (0, 0, -.45)), kasten((1.5, .7, .5), EI(), (.1, 0, .1), fase=.08), dreh([(.26, 0), (.02, .85)], EI(), (-.6, 0, .15), (0, -90, 0), seg=16)),
  # Zauber-Teile
  fx_spitze=lambda: [kristall(x, 0, h, r, mat('#8fdcff', .08, 0, .5, .1, 3, glut=.18, lack=1), w, y) for x, y, h, r, w in ((0, 0, 2.6, .42, 0), (-.5, -.2, 1.7, .32, -14), (.52, -.15, 1.8, .32, 14), (-.95, .1, 1.0, .24, -26), (.95, .1, 1.1, .24, 24), (.15, -.5, 1.0, .28, 4))],
  fx_splitter=lambda: dreh([(.01, -1.6), (.3, -.5), (.36, .3), (.01, 1.3)], mat('#a8e6ff', .06, 0, .6, 0, glut=.35, lack=1), rot=(0, 90, 0), seg=6), fx_hammer=hammer, fx_meteor=lambda: klumpen([('k', (0, 0, 0), (1,) * 3)], mat('#5a2f1e', .85, 0, .6, .35, 3, relief=.7), .06, 1, lambda c, n: c + n * (noise.noise(c * 2.2) * .28 + noise.noise(c * 5) * .1)),
  fx_kugel=lambda: kugel(1, mat('#8a2ff0', .1, 0, .2, .6, 1.6, glut=.5, lack=1)),
)
BL = dict(coin=(0, 0), coins=(28, 0), crown=(16, 0), home=(18, 28), castle=(12, 14), stall=(14, 16), box=(18, 24), fountain=(24, 0), volcano=(16, 0), tornado=(12, 0), sun=(0, 0), wall=(14, 20), anvil=(18, 24), dice=(0, 0), book=(12, -24), orb=(8, 0), gem=(14, 10))
L = sys.argv[3].split(',') if len(sys.argv) > 3 else list(D)
for n in L[T[0]::T[1]]:
    if os.path.exists(f'{Z}/{n}.png') and len(sys.argv) < 4: continue
    sc = neu(); licht(3.6, 3, 1); sc.cycles.samples = 24; D[n](); el, az = BL.get(n, (8, 0 if n.startswith('fx') else 12)); g = 192 if n.startswith('fx') else 96; rahmen(alle(), el, az, 1.06, g, g); render(f'{Z}/{n}.png')
