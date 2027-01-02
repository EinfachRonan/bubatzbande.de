# SCHATZRENNER – Baukasten für Blender (bpy, ohne Fenster). Formen und „Ton“ kommen aus ../kerker/kit.py und ton.py.
# Alles wird über Punktfarben gefärbt, es gibt keine Bildtexturen. Farben stehen als Wurzel in der Datei (feinere Abstufung im
# Dunkeln), das Spiel quadriert sie wieder. Materialien: matt, metall, licht. Blender: Z oben, Gesicht nach -Y.
import os,sys
os.environ.setdefault('KZ_OUT','/tmp/kr/kz');sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','kerker'))
from ton import *
from kit import _bm
OUT=os.environ.get('KR_OUT','/tmp/kr/roh');os.makedirs(OUT,exist_ok=True)
def hx(h): return np.array([(c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4))])
def leer(): bpy.ops.wm.read_factory_settings(use_empty=True);random.seed(7);np.random.seed(7)
def material(n):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Grund'
    if n=='licht': nt.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=STARK[0];b.inputs['Base Color'].default_value=(0,0,0,1)
    else: nt.links.new(a.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.38 if n=='metall' else .8;b.inputs['Metallic'].default_value=.35 if n=='metall' else 0
    return m
STARK=[1.]
def tris(bm): return sum(len(f.verts)-2 for f in bm.faces)
def rausch(P,sk,seed=0): return np.array([noise.noise(Vector(p)*sk+Vector((seed*7.3,seed*3.1,0))) for p in P])
class Ding:
    """sammelt Teile und macht daraus ein einziges Netz mit Punktfarben (und Knochengewichten)"""
    def __init__(s,name,J=None): s.name=name;s.J=J;s.T=[];s.arm=None
    def add(s,bm,farbe,bone=None,m='matt',ziel=520,ver=0.,fleck=0.,glatt=50,w=None,richt=True):
        """farbe: Hex, (hex,hex) = unten/oben, oder fn(P)->Nx3. ziel: höchstens so viele Dreiecke. ver: Farbverlauf unten dunkler. fleck: Rauschen"""
        me=bpy.data.meshes.new('t')
        if richt:   # Außenseiten: fern vom Nullpunkt irrt sich recalc_face_normals, darum erst in die Mitte schieben
            c=sum((v.co for v in bm.verts),Vector())/max(1,len(bm.verts));bmesh.ops.translate(bm,vec=-c,verts=bm.verts[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
            if all(len(e.link_faces)==2 for e in bm.edges) and bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
            bmesh.ops.translate(bm,vec=c,verts=bm.verts[:])
        bm.normal_update();bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
        n=sum(len(p.vertices)-2 for p in me.polygons)
        if ziel and n>ziel:
            d=o.modifiers.new('d','DECIMATE');d.ratio=ziel/n;me2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me2;me=me2
        P=np.array([v.co for v in me.vertices]);z=P[:,2];t=((z-z.min())/max(z.max()-z.min(),1e-6))[:,None]
        if callable(farbe): C=np.array(farbe(P),float)
        elif isinstance(farbe,(tuple,list)): C=hx(farbe[0])*(1-t)+hx(farbe[1])*t
        else: C=np.tile(hx(farbe),(len(P),1))
        if ver: C=C*(1-ver+ver*1.25*t)
        if fleck: C=C*(1+fleck*rausch(P,9,len(s.T))[:,None]*1.8)
        C=np.clip(C,0,1);a=me.color_attributes.new('Grund','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.hstack([C,np.ones((len(C),1))]).ravel().astype(np.float32))
        me.materials.clear();me.materials.append(material(m));me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(glatt))
        if s.J:
            W=w(P) if w else s.gew(P,bone if isinstance(bone,(list,tuple)) else [bone])
            for b in W:
                g=o.vertex_groups.new(name=b)
                for i,x in enumerate(W[b]):
                    if x>.01: g.add([i],float(x),'REPLACE')
        s.T.append(o);return o
    def gew(s,P,B):
        if len(B)==1: return {B[0]:np.ones(len(P))}
        D=[]
        for b in B:
            a=np.array(s.J[b][0],float);e=np.array(s.J[b][1],float);u=e-a;t=np.clip((P-a)@u/max(u@u,1e-9),0,1);D.append(np.linalg.norm(P-a-t[:,None]*u,axis=1)+1e-3)
        W=1/np.array(D)**6;W/=W.sum(0);return {b:W[i] for i,b in enumerate(B)}
    def eins(s):
        for o in bpy.context.scene.objects: o.select_set(False)
        for o in s.T: o.select_set(True)
        bpy.context.view_layer.objects.active=s.T[0]
        if len(s.T)>1: bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active;o.name=o.data.name=s.name;s.T=[o];s.o=o;return o
def farben(o,n): a=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes[n].data.foreach_get('color',a);return a.reshape(-1,4)
def setz_farben(o,n,C):
    a=o.data.color_attributes.get(n) or o.data.color_attributes.new(n,'FLOAT_COLOR','POINT');a.data.foreach_set('color',C.astype(np.float32).ravel())
def backen(o,art,n='Back',proben=48,abst=.5):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=proben;sc.cycles.use_denoising=False;sc.render.bake.target='VERTEX_COLORS'
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.light_settings.distance=abst
    if n not in o.data.color_attributes: o.data.color_attributes.new(n,'FLOAT_COLOR','POINT')
    o.data.color_attributes.active_color=o.data.color_attributes[n]
    for q in sc.objects: q.select_set(q==o)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type=art);return farben(o,n)
def nachbar_glatt(o,C,runden=1):
    """Rauschen aus dem Backen entlang der Kanten glätten"""
    E=np.array([e.vertices[:] for e in o.data.edges]);
    for _ in range(runden):
        S=C.copy();N=np.ones((len(C),1))
        for a,b in((0,1),(1,0)): np.add.at(S,E[:,a],C[E[:,b]]);np.add.at(N,E[:,a],1)
        C=S/N
    return C
def ao_rein(o,staerke=.75,abst=.35):
    """Umgebungsschatten in die Farbe rechnen, Ergebnis als Wurzel in „Farbe“"""
    A=nachbar_glatt(o,backen(o,'AO','Back',32,abst)[:,:1],1);G=farben(o,'Grund');li=np.zeros(len(G),bool)
    for p in o.data.polygons:
        if o.data.materials[p.material_index].name.startswith('licht'): li[list(p.vertices)]=True
    k=np.where(li[:,None],1,1-staerke+staerke*np.clip(A*1.08,0,1));fertig_farbe(o,G[:,:3]*k)
def fertig_farbe(o,C):
    setz_farben(o,'Farbe',np.hstack([np.sqrt(np.clip(C,0,1)),np.ones((len(C),1))]))
    for n in('Grund','Back'):
        if n in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes[n])
    o.data.color_attributes.active_color=o.data.color_attributes['Farbe'];o.data.color_attributes.render_color_index=0
def raus(name,normalen=True,clips=False):
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_normals=normalen,export_texcoords=False,export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True,export_all_vertex_colors=False,export_animations=clips,export_animation_mode='ACTIONS' if clips else 'ACTIVE_ACTIONS',export_force_sampling=True,export_frame_step=1,export_optimize_animation_size=True,export_skins=True,export_yup=True,export_image_format='NONE',export_def_bones=False)
    print(name,os.path.getsize(f'{OUT}/{name}.glb')//1024,'KB')
def zeig(name,kams,groesse=(420,520),hinten=(.10,.12,.15),proben=20,sonne=3.,brenn=50,hell=.7):
    """Vorschau rendern (Farbe gamma-dekodiert): kams = [(Ort, Ziel)]"""
    from PIL import Image
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=proben;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.render.resolution_x,sc.render.resolution_y=groesse
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*hinten,1);w.node_tree.nodes['Background'].inputs[1].default_value=hell*6
    for m in bpy.data.materials:
        nt=m.node_tree;a=next((q for q in nt.nodes if q.type=='VERTEX_COLOR'),None)
        if a and a.layer_name=='Grund':
            a.layer_name='Farbe';g=nt.nodes.new('ShaderNodeGamma');g.inputs[1].default_value=2;l=[k.to_socket for k in a.outputs[0].links];nt.links.new(a.outputs[0],g.inputs[0])
            for s in l: nt.links.new(g.outputs[0],s)
    l=bpy.data.lights.new('s','SUN');l.energy=sonne;l.angle=.2;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);B=[]
    for i,(p,z) in enumerate(kams):
        c=bpy.data.cameras.new('c');c.lens=brenn;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);co.location=p;d=Vector(z)-Vector(p);co.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.camera=co
        lo.rotation_euler=(d.normalized()+Vector((.55,0,-.75))).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'/tmp/kr/_{name}{i}.png';bpy.ops.render.render(write_still=True);B.append(Image.open(f'/tmp/kr/_{name}{i}.png').convert('RGB'));bpy.data.objects.remove(co)
    bpy.data.objects.remove(lo);W=Image.new('RGB',(sum(b.width for b in B),B[0].height));x=0
    for b in B: W.paste(b,(x,0));x+=b.width
    W.save(f'/tmp/kr/{name}.jpg',quality=88)

def facetten(bm,f0,f1,seed=1):
    """jede Fläche bekommt einen eigenen Farbton (Edelsteine, Kristalle); gibt (Netz, Farbfunktion)"""
    bmesh.ops.split_edges(bm,edges=bm.edges[:]);r=random.Random(seed);bm.verts.index_update();T=np.zeros(len(bm.verts))
    for f in bm.faces:
        t=min(1,max(0,.5+.42*f.normal.z-.25*f.normal.y*0+r.uniform(-.28,.28)))
        for v in f.verts: T[v.index]=t
    A,B=hx(f0),hx(f1);return bm,lambda P:A*(1-T[:,None])+B*T[:,None]
