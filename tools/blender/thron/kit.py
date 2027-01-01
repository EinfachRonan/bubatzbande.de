"""Königsgold: Baukasten für vorgerenderte Figuren (Blender als Python-Modul, Cycles, CPU).
Vorne = -Y, oben = +Z. Alles wird als Bild mit durchsichtigem Hintergrund gerendert,
im Spiel laufen nur Bilder - kein 3D auf dem Handy."""
import bpy, bmesh, math, random
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix, Euler, noise

MATS = {}

def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = 40; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 4; sc.cycles.use_adaptive_sampling = True
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    sc.render.use_persistent_data = True
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (.36, .38, .52, 1); bg.inputs[1].default_value = .75
    return sc

def licht(key=3.3, rim=3.6, fill=.8):
    def sun(n, rot, e, col, ang):
        l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.color = col; l.angle = radians(ang)
        o = bpy.data.objects.new(n, l); o.rotation_euler = [radians(a) for a in rot]; bpy.context.collection.objects.link(o); return o
    sun('key', (42, 0, -38), key, (1, .93, .8), 12)
    sun('fill', (60, 0, 60), fill, (.6, .7, 1), 40)
    sun('rimL', (-62, 0, 32), rim, (.72, .82, 1), 8)
    sun('rimR', (-58, 0, -40), rim * .7, (1, .72, .45), 8)

def kamera(elev=28, skala=5, ziel=(0, 0, 2), w=448, h=512, azi=0):
    sc = bpy.context.scene
    c = bpy.data.objects.get('cam')
    if not c:
        c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c
    c.data.type = 'ORTHO'; c.data.ortho_scale = skala  # laengere Bildseite
    e, a = radians(elev), radians(azi); d = 40
    z = Vector(ziel)
    c.location = z + Vector((sin(a) * cos(e) * d, -cos(a) * cos(e) * d, sin(e) * d))
    c.rotation_euler = Euler((pi / 2 - e, 0, a))
    c.data.clip_end = 200
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    return c

def srgb(h):
    if not isinstance(h, str): return tuple(h) if len(h) == 4 else tuple(h) + (1,)
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in v) + (1,)

def misch(a, b, t):
    A, B = srgb(a), srgb(b); return tuple(x + (y - x) * t for x, y in zip(A, B))

def mat(col, rough=.7, metal=0, kante=.35, fleck=.18, skala=3, glut=0, sss=0, stoff=0, lack=0, dunkel=.55, alpha=1, relief=0, rskala=12):
    """Material mit hellen Kanten (Bevel-Knoten), dunklen Ecken (AO), leichten Flecken."""
    key = (col if isinstance(col, str) else tuple(col), rough, metal, kante, fleck, skala, glut, sss, stoff, lack, dunkel, alpha, relief, rskala)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); p = N.new('ShaderNodeBsdfPrincipled'); L.new(p.outputs[0], out.inputs[0])
    base = srgb(col)
    def mix(fac, a, b, typ='MIX'):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = typ; x.clamp_result = False
        for i, v in ((0, fac), (6, a), (7, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            elif isinstance(v, tuple): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[2]
    co = base
    tc = N.new('ShaderNodeTexCoord')
    if fleck:
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = skala; nz.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], nz.inputs['Vector'])
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65; L.new(nz.outputs[0], r.inputs[0])
        d = tuple(c * (1 - fleck * 1.6) for c in base[:3]) + (1,); h = tuple(min(1, c * (1 + fleck)) for c in base[:3]) + (1,)
        co = mix(r.outputs[0], d, h)
    if dunkel:
        ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .35; ao.samples = 6
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .15; r.color_ramp.elements[1].position = .8
        r.color_ramp.elements[0].color = (1 - dunkel, (1 - dunkel) * .92, 1 - dunkel * .85, 1); L.new(ao.outputs['AO'], r.inputs[0])
        co = mix(1.0, co, r.outputs[0], 'MULTIPLY')
    if kante:
        bv = N.new('ShaderNodeBevel'); bv.samples = 5; bv.inputs['Radius'].default_value = .035
        g = N.new('ShaderNodeNewGeometry'); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'
        L.new(bv.outputs[0], dt.inputs[0]); L.new(g.outputs['Normal'], dt.inputs[1])
        r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .995; r.inputs['From Max'].default_value = .86; r.inputs['To Max'].default_value = kante; L.new(dt.outputs['Value'], r.inputs[0])
        hell = tuple(min(1, c * 1.5 + .16) for c in base[:3]) + (1,)
        co = mix(r.outputs[0], co, hell)
    if isinstance(co, tuple): p.inputs['Base Color'].default_value = co
    else: L.new(co, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if relief:
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = rskala; nz.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = relief; bp.inputs['Distance'].default_value = .05; L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.12, .05, .03); p.inputs['Subsurface Scale'].default_value = .6
    if stoff: p.inputs['Sheen Weight'].default_value = stoff * .25; p.inputs['Sheen Roughness'].default_value = .4
    if lack: p.inputs['Coat Weight'].default_value = lack; p.inputs['Coat Roughness'].default_value = .1
    if glut: p.inputs['Emission Color'].default_value = base; p.inputs['Emission Strength'].default_value = glut
    if alpha < 1: p.inputs['Alpha'].default_value = alpha
    MATS[key] = m
    return m

GOLD = lambda: mat('#eda827', .34, 1, .5, .12, 5, dunkel=.65)
def metall(r=0):
    return [mat('#8d949e', .42, 1, .6, .25, 6), mat('#dfe7f2', .24, 1, .5, .12, 6), mat('#eda827', .34, 1, .5, .12, 5, dunkel=.65), mat('#ffbe2e', .22, 1, .7, .05, 5, dunkel=.6)][r]
def edel(col, glut=.9): return mat(misch(col, '#000000', .35), .08, 0, .5, .05, 4, glut=glut * .55, lack=.8, dunkel=.4)

def leer(name='e', ort=(0, 0, 0), eltern=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = ort; o.parent = eltern; return o

def netz(verts, faces, m=None, glatt=True, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0), fase=0, unterteil=0, wink=40):
    me = bpy.data.meshes.new('n'); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return setz(me, m, glatt, eltern, ort, rot, fase, unterteil, wink)

def setz(me, m, glatt=True, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0), fase=0, unterteil=0, wink=40):
    o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    o.location = ort; o.rotation_euler = [radians(a) for a in rot]; o.parent = eltern
    if glatt:
        for p in me.polygons: p.use_smooth = True
    if fase:
        b = o.modifiers.new('b', 'BEVEL'); b.width = fase; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = radians(wink); b.harden_normals = False
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    if unterteil:
        s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = unterteil
    return o

def kasten(g, m, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, fase=.04, oben=1, obeny=None, sch=0):
    """Kasten, oben verjuengt, optional geschert"""
    x, y, z = [a / 2 for a in g]; oy = oben if obeny is None else obeny
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * oben + sch, -y * oy, z), (x * oben + sch, -y * oy, z), (x * oben + sch, y * oy, z), (-x * oben + sch, y * oy, z)]
    return netz(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, True, eltern, ort, rot, fase)

def kugel(r, m, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, seg=28, form=None):
    r = (r, r, r) if isinstance(r, (int, float)) else r
    v, f, n = [], [], seg // 2
    for i in range(n + 1):
        t = pi * i / n
        for j in range(seg):
            a = 2 * pi * j / seg; q = Vector((sin(t) * cos(a), sin(t) * sin(a), cos(t)))
            if form: q = Vector(form(q))
            v.append((q.x * r[0], q.y * r[1], q.z * r[2]))
    for i in range(n):
        for j in range(seg): f.append((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))
    return netz(v, f, m, True, eltern, ort, rot)

def dreh(profil, m, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, seg=36, welle=None, fase=0, sx=1, sy=1, zu=True):
    """Drehkoerper aus (radius, hoehe); welle(a, h) -> Radiusfaktor fuer Falten"""
    v, f = [], []
    for i, (r, z) in enumerate(profil):
        for j in range(seg):
            a = 2 * pi * j / seg; k = welle(a, i / (len(profil) - 1)) if welle else 1
            v.append((cos(a) * r * k * sx, sin(a) * r * k * sy, z))
    for i in range(len(profil) - 1):
        for j in range(seg): f.append((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))
    if zu:
        f.append(tuple(range(seg))[::-1]); f.append(tuple((len(profil) - 1) * seg + j for j in range(seg)))
    return netz(v, f, m, True, eltern, ort, rot, fase)

def rohr(pkt, rad, m, eltern=None, seg=10, ort=(0, 0, 0), rot=(0, 0, 0), glatt=4, platt=1):
    """Rohr entlang Punkten (Catmull-Rom), rad = Zahl oder Liste"""
    P = [Vector(p) for p in pkt]; n = len(P); R = [rad] * n if isinstance(rad, (int, float)) else list(rad)
    Q, S = [], []
    for i in range(n - 1):
        a, b_, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for k in range(glatt):
            t = k / glatt
            Q.append(.5 * ((2 * b_) + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3)); S.append(R[i] + (R[i + 1] - R[i]) * t)
    Q.append(P[-1]); S.append(R[-1])
    v, f, up = [], [], None
    for i, q in enumerate(Q):
        t = (Q[min(i + 1, len(Q) - 1)] - Q[max(0, i - 1)]).normalized()
        if up is None: up = Vector((0, -1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))
        sd = t.cross(up); sd = sd.normalized() if sd.length > 1e-6 else Vector((1, 0, 0)); up = sd.cross(t).normalized()
        for j in range(seg):
            a = 2 * pi * j / seg; v.append(q + (sd * cos(a) + up * sin(a) * platt) * max(S[i], .001))
    k = len(Q)
    for i in range(k - 1):
        for j in range(seg): f.append((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))
    f.append(tuple(range(seg))[::-1]); f.append(tuple((k - 1) * seg + j for j in range(seg)))
    return netz(v, f, m, True, eltern, ort, rot)

def ringe(R, r, m, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, seg=40, s2=12, sz=1):
    v, f = [], []
    for i in range(seg):
        a = 2 * pi * i / seg
        for j in range(s2):
            b = 2 * pi * j / s2; q = R + r * cos(b); v.append((cos(a) * q, sin(a) * q, r * sin(b) * sz))
    for i in range(seg):
        for j in range(s2): f.append((i * s2 + j, ((i + 1) % seg) * s2 + j, ((i + 1) % seg) * s2 + (j + 1) % s2, i * s2 + (j + 1) % s2))
    return netz(v, f, m, True, eltern, ort, rot)

def platte(umriss, dicke, m, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, fase=.03, woelb=0):
    """Umriss (x, z) nach vorn (-Y) extrudiert, optional gewoelbt um die Hochachse"""
    n = len(umriss)
    if not woelb:
        v = [(x, -dicke / 2, z) for x, z in umriss] + [(x, dicke / 2, z) for x, z in umriss]
        return netz(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, True, eltern, ort, rot, fase)
    bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in umriss]; bm.faces.new(vs)
    xs = [x for x, _ in umriss]; zs = [z for _, z in umriss]
    for k in range(1, 9):
        x = min(xs) + (max(xs) - min(xs)) * k / 9
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
        z = min(zs) + (max(zs) - min(zs)) * k / 9
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    zm = (max(zs) + min(zs)) / 2
    for q in bm.verts: q.co.y = woelb * (q.co.x ** 2 + .5 * (q.co.z - zm) ** 2)
    me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free()
    o = setz(me, m, True, eltern, ort, rot)
    s = o.modifiers.new('d', 'SOLIDIFY'); s.thickness = dicke; s.offset = 0
    if fase:
        b = o.modifiers.new('b', 'BEVEL'); b.width = fase; b.segments = 2; b.angle_limit = radians(50)
    return o

def klumpen(teile, m, voxel=.06, glatt=6, form=None, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0)):
    """Verschmilzt Kugeln/Kapseln zu einer weichen Form. teile: (art, ...) k=(ort, radius3), s=(a, b, ra, rb)"""
    obs = []
    for t in teile:
        if t[0] == 'k': obs.append(kugel(t[2], None, t[1], seg=20, rot=t[3] if len(t) > 3 else (0, 0, 0)))
        else:
            a, b, ra, rb = Vector(t[1]), Vector(t[2]), t[3], t[4]
            obs.append(rohr([a, (a + b) / 2, b], [ra, (ra + rb) / 2, rb], None, seg=16)); obs.append(kugel(ra, None, a, seg=16)); obs.append(kugel(rb, None, b, seg=16))
    bpy.context.view_layer.update()
    bm = bmesh.new()
    for o in obs:
        tmp = o.data.copy(); tmp.transform(o.matrix_world); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free()
    for o in obs: bpy.data.objects.remove(o)
    o = bpy.data.objects.new('k', me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = glatt; s.factor = .5
    dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    if form:
        nn = [v.normal.copy() for v in me2.vertices]
        for v, n in zip(me2.vertices, nn): v.co = form(v.co.copy(), n)
    me2.materials.clear()
    return setz(me2, m, True, eltern, ort, rot)

def tuch(fn, m, nu=28, nv=22, dicke=.05, eltern=None, ort=(0, 0, 0), rot=(0, 0, 0)):
    """Stoffbahn: fn(u, v) in 0..1 -> Punkt"""
    v = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = netz(v, f, m, True, eltern, ort, rot)
    if dicke:
        s = o.modifiers.new('d', 'SOLIDIFY'); s.thickness = dicke; s.offset = 0
    return o

def stein(r, m, ort=(0, 0, 0), rot=(0, 0, 0), eltern=None, f=6):
    """geschliffener Edelstein, zeigt nach -Y"""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    pr = [(.55, 1), (1, .35), (1, .1), (.0, -.9)]
    v, fa = [], []
    for q, y in pr:
        for j in range(f): a = 2 * pi * (j + .5) / f; v.append((cos(a) * q * r[0], -y * r[1], sin(a) * q * r[2]))
    for i in range(3):
        for j in range(f): fa.append((i * f + j, i * f + (j + 1) % f, (i + 1) * f + (j + 1) % f, (i + 1) * f + j))
    fa.append(tuple(range(f)))
    return netz(v, fa, m, False, eltern, ort, rot)

def zotteln(wurzeln, m1, m2, eltern=None, seed=1, platt=.6):
    """dicke Haarbueschel: (wurzel, richtung, laenge, dicke, haengen)"""
    rd = random.Random(seed)
    for i, (w, d, l, r, h) in enumerate(wurzeln):
        w, d = Vector(w), Vector(d).normalized(); p = [w]; q = w.copy(); dd = d.copy()
        sw = Vector((rd.uniform(-.25, .25), rd.uniform(-.1, .1), 0))
        for k in range(1, 5): dd = (dd + Vector((0, 0, -h * .4)) + sw * (.5 if k < 3 else -.7)).normalized(); q = q + dd * l / 4; p.append(q)
        rohr(p, [r * .75, r * 1.05, r * .9, r * .55, .012], m2 if rd.random() < .33 else m1, eltern, 8, platt=platt, glatt=3)

def alle(): return [o for o in bpy.context.scene.objects if o.type == 'MESH']
def kinder(o):
    r = [o]
    for c in o.children: r += kinder(c)
    return r
def zeige(sichtbar, schatten=True):
    """nur diese Objekte im Bild, der Rest wirft hoechstens Schatten"""
    S = set(sichtbar)
    for o in alle(): o.visible_camera = o in S; o.hide_render = not (schatten or o in S)

def render(pfad, samples=None):
    sc = bpy.context.scene
    if samples: sc.cycles.samples = samples
    sc.render.filepath = pfad; bpy.ops.render.render(write_still=True)

def rahmen(obs, elev=20, azi=0, rand=1.14, w=112, h=112):
    """Kamera so stellen, dass die Objekte das Bild fuellen"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = kamera(elev, 1, (0, 0, 0), w, h, azi); bpy.context.view_layer.update()
    R = c.matrix_world.to_3x3().inverted(); lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in obs:
        if o.type != 'MESH': continue
        ev = o.evaluated_get(dg); mw = R @ o.matrix_world.to_3x3(); t = R @ o.matrix_world.translation
        for v in ev.data.vertices:
            p = mw @ v.co + t; lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    mid = R.inverted() @ ((lo + hi) / 2); g = hi - lo
    return kamera(elev, max(g.x / min(1, w / h), g.y / min(1, h / w)) * rand, mid, w, h, azi)
def fort(r):
    for o in kinder(r): bpy.data.objects.remove(o)
