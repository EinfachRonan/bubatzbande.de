# KERKERZEIT – Baukasten für Blender (bpy, ohne Fenster).
# Figuren bestehen aus vielen Teilen; jedes Teil hängt an einem Knochen (starr) oder an mehreren (weich).
# Alle Knochen zeigen in +Y mit Rollwinkel 0: ihre Achsen sind die Weltachsen. Dadurch lassen sich Posen im Spiel einfach als Winkel schreiben.
# Blender: Z oben, Figur schaut nach -Y (im Spiel: Y oben, schaut nach +Z).
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
TEX=os.environ.get('KZ_TEX','/tmp/kz/tex');OUT=os.environ.get('KZ_OUT','/tmp/kz/out');os.makedirs(OUT,exist_ok=True)
TILE=dict(bein=.35,metall=.6,stoff=.5,leder=.4,fels=1.1,glut=1.1,haut=.55,holz=.6,fleisch=.5,mauer=2.4,boden=2.6,grotte=3.,licht=1.)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);random.seed(7)
def V(*a): return Vector(a[0] if len(a)==1 else a)
def rad(*a): return tuple(math.radians(x) for x in a)
def mat(name):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Col'
    if name=='licht':
        nt.links.new(at.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=4;return m
    src='fels' if name=='glut' else name
    def im(k,nc):
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{TEX}/{src}-{k}.webp' if k!='e' else f'{TEX}/glut-e.webp',check_existing=True)
        if nc: t.image.colorspace_settings.name='Non-Color'
        return t
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs['Factor'].default_value=1
    nt.links.new(im('f',0).outputs[0],mx.inputs[6]);nt.links.new(at.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    o=im('o',1);sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(o.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],b.inputs['Roughness']);nt.links.new(sp.outputs[2],b.inputs['Metallic'])
    nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(im('n',1).outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    if name=='glut': nt.links.new(im('e',0).outputs[0],b.inputs['Emission Color']);mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=5;nt.links.new(at.outputs[1],mu.inputs[0]);nt.links.new(mu.outputs[0],b.inputs['Emission Strength'])
    return m
# ---------------- Formen: liefern bmesh ----------------
def _bm(vs,fs):
    bm=bmesh.new();v=[bm.verts.new(p) for p in vs]
    for f in fs:
        try: bm.faces.new([v[i] for i in f])
        except ValueError: pass
    bm.normal_update();return bm
def box(sx,sy,sz,bev=.0,seg=2,taper=1.,cuts=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        k=taper if v.co.z>0 else 1;v.co=Vector((v.co.x*sx*k,v.co.y*sy*k,v.co.z*sz))
    if cuts: bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    if bev:
        es=[e for e in bm.edges if e.calc_face_angle(0)>.6];bmesh.ops.bevel(bm,geom=es,offset=bev,segments=seg,profile=.6,affect='EDGES')
    return bm
def sph(r=1.,sx=1.,sy=1.,sz=1.,u=20,v=14):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r)
    for q in bm.verts: q.co=Vector((q.co.x*sx,q.co.y*sy,q.co.z*sz))
    return bm
def spline(pts,n):
    """Catmull-Rom durch alle Punkte (beliebige Dimension)"""
    P=np.array([list(p) for p in pts],float);k=len(P)
    if k==2: return np.linspace(P[0],P[1],n)
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for t in np.linspace(0,k-1,n):
        i=min(int(t),k-2);f=t-i;a,b,c,d=Q[i:i+4];o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def tube(pts,rad_,n=0,res=10,flat=1.,up=(0,0,1),cap=True,sharp=0.):
    """Schlauch entlang einer Kurve. rad_: Zahl oder Liste (je Punkt), Einträge auch (breit, tief)"""
    k=len(pts);R=[(r,r*flat) if not isinstance(r,(tuple,list)) else r for r in (rad_ if isinstance(rad_,(list,tuple)) and len(rad_)==k else [rad_]*k)]
    n=n or (k-1)*4+1;C=spline([tuple(p)+tuple(r) for p,r in zip(pts,R)],n);vs=[];up=Vector(up)
    for i in range(n):
        a=C[max(0,i-1)][:3];b=C[min(n-1,i+1)][:3];d=Vector(b-a).normalized();u=up-d*up.dot(d)
        if u.length<.05: u=Vector((0,1,0))-d*d.y
        u.normalize();w=u.cross(d);up=u
        for j in range(res):
            t=2*math.pi*j/res;c,s=math.cos(t),math.sin(t)
            if sharp: k_=1-sharp*(math.cos(2*t)*.5+.5) if abs(c)<abs(s) else 1;s*=k_
            vs.append(Vector(C[i][:3])+w*c*max(C[i][3],1e-4)+u*s*max(C[i][4],1e-4))
    fs=[(i*res+j,i*res+(j+1)%res,(i+1)*res+(j+1)%res,(i+1)*res+j) for i in range(n-1) for j in range(res)]
    if cap:
        for e,o in ((0,1),(n-1,0)):
            vs.append(Vector(C[e][:3]));q=len(vs)-1
            fs+=[((e*res+(j+1)%res,e*res+j,q) if o else (e*res+j,e*res+(j+1)%res,q)) for j in range(res)]
    return _bm(vs,fs)
def lathe(prof,seg=28,sx=1.,sy=1.,a0=0.,a1=360.,th=0.,n=0):
    """Drehkörper aus (radius, z); a0..a1 offener Winkel (0 = vorne), th = Blechdicke"""
    pr=spline(prof,n) if n else np.array(prof,float);full=a1-a0>=359.9;m=seg if full else seg+1;vs=[];fs=[]
    for r,z in pr:
        for j in range(m):
            t=math.radians(a0+(a1-a0)*j/seg);vs.append(Vector((math.sin(t)*r*sx,-math.cos(t)*r*sy,z)))
    for i in range(len(pr)-1):
        for j in range(seg):
            a,b=i*m+j,i*m+(j+1)%m;fs.append((a,b,b+m,a+m))
    bm=_bm(vs,fs);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5);return solid(bm,th) if th else bm
def solid(bm,th):
    bm.normal_update();bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=th);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return bm
def prism(out,th,bev=0.,seg=1,ridge=0.):
    """flache Form aus Umriss (x,z), Dicke in y; ridge = Mittelgrat (Klinge)"""
    bm=bmesh.new();a=[bm.verts.new((x,-th/2,z)) for x,z in out];f=bm.faces.new(a);r=bmesh.ops.extrude_face_region(bm,geom=[f])
    for v in r['geom']:
        if isinstance(v,bmesh.types.BMVert): v.co.y+=th
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.6],offset=bev,segments=seg,affect='EDGES')
    return bm
def blade(prof,th,fuller=.0,wave=0.):
    """Klinge entlang +z: prof = [(z, halbbreite)], Querschnitt Raute mit Hohlkehle"""
    vs=[];fs=[];m=8
    for i,(z,w) in enumerate(prof):
        t=th*min(1,w/(max(p[1] for p in prof)*.6)+.05);f=t*(1-fuller);x0=math.sin(z*14)*wave
        for x,y in ((-w,0),(-w*.45,-t),(0,-f),(w*.45,-t),(w,0),(w*.45,t),(0,f),(-w*.45,t)): vs.append((x+x0,y,z))
    for i in range(len(prof)-1):
        for j in range(m): fs.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    fs+=[tuple(range(m))[::-1],tuple(range((len(prof)-1)*m,len(prof)*m))];bm=_bm(vs,fs);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return bm
def stone(sx,sy,sz,seed=0,n=22,bev=.05,sub=1,rough=.02):
    """gebrochener Felsblock: Hülle aus Zufallspunkten, Kanten gebrochen, leicht verwittert"""
    r=random.Random(seed);bm=bmesh.new()
    for _ in range(n):
        d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)));d/=max(abs(c) for c in d)**.75*d.length**.25;bm.verts.new((d.x*sx/2,d.y*sy/2,d.z*sz/2))
    h=bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    m=min(sx,sy,sz);bmesh.ops.dissolve_limit(bm,angle_limit=.22,verts=bm.verts[:],edges=bm.edges[:]);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev*m,segments=1,affect='EDGES',clamp_overlap=True)
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    for _ in range(sub): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>m*.22],cuts=1)
    bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.normal_update();rough_(bm,rough*m*5,2.2/m,seed);return bm
def rough_(bm,amp,scale,seed=0,fn=None):
    bm.normal_update();o=Vector((seed*3.1,seed*1.7,seed*.9));N=[v.normal.copy() for v in bm.verts]
    for v,n in zip(bm.verts,N):
        d=noise.noise(v.co*scale+o)*amp+noise.noise(v.co*scale*2.6+o)*amp*.45
        v.co+=n*d*(fn(v.co) if fn else 1)
    return bm
def tr(bm,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
    if isinstance(sc,(int,float)): sc=(sc,)*3
    M=Matrix.Translation(loc)@Euler(rad(*rot)).to_matrix().to_4x4()@Matrix.Diagonal((*sc,1));bm.transform(M)
    if sc[0]*sc[1]*sc[2]<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    return bm
def join(*bms):
    o=bmesh.new()
    for b in bms:
        me=bpy.data.meshes.new('t');b.to_mesh(me);b.free();o.from_mesh(me);bpy.data.meshes.remove(me)
    return o
def mirror(bm):
    c=bm.copy();return tr(c,sc=(-1,1,1))
def _ob(bm):
    me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o);return o
def _back(o):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bm=bmesh.new();bm.from_mesh(me);bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return bm
def fuse(bms,vox,smooth=4,dec=1.,cut=(),fac=.5):
    """verschmilzt Teile zu einer Haut (Voxel-Remesh), zieht Löcher ab, glättet, reduziert"""
    o=_ob(join(*bms));m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox
    if smooth: s=o.modifiers.new('s','SMOOTH');s.iterations=smooth;s.factor=fac
    kill=[]
    for c in cut:
        k=_ob(c);k.hide_render=True;b=o.modifiers.new('b','BOOLEAN');b.operation='DIFFERENCE';b.solver='EXACT';b.object=k;kill.append(k)
    if cut:
        m=o.modifiers.new('r2','REMESH');m.mode='VOXEL';m.voxel_size=vox;s=o.modifiers.new('s2','SMOOTH');s.iterations=2;s.factor=.5
    if dec<1: d=o.modifiers.new('d','DECIMATE');d.ratio=dec
    bpy.context.view_layer.update();r=_back(o)
    for k in kill: bpy.data.objects.remove(k)
    return r
def subsurf(bm,l=1):
    o=_ob(bm);m=o.modifiers.new('s','SUBSURF');m.levels=l;bpy.context.view_layer.update();return _back(o)
# ---------------- Figur ----------------
class Fig:
    def __init__(s,name,scale=1.): s.name=name;s.S=scale;s.bones={};s.parts=[];s.order=[]
    def bone(s,n,parent,head,tail=None): s.bones[n]=(parent,Vector(head),Vector(tail) if tail else Vector(head)+Vector((0,0,-.1)));s.order.append(n)
    def pair(s,n,parent,head,tail):
        for q,k in (('L',1),('R',-1)):
            p=parent+q if parent.endswith('.') else parent;f=lambda a:(a[0]*k,a[1],a[2]);s.bone(n+'.'+q,p,f(head),f(tail))
    def add(s,bm,m,bone,tint=(1,1,1),ang=38,soft=None,tintf=None,wf=None,wear=1.,uvs=1.,glow=None,dec=1.):
        """bone: starrer Knochen; soft: Liste von Knochen (nach Abstand gewichtet); tintf(co)->Farbfaktor"""
        s.parts.append(dict(bm=bm,m=m,bone=bone,tint=tint,ang=ang,soft=soft,tintf=tintf,wf=wf,wear=wear,uvs=uvs,glow=glow,dec=dec));return s
    def pairadd(s,fn,m,bone,**k):
        """fn() baut die linke Seite (+x); rechte Seite gespiegelt"""
        s.add(fn(),m,bone+'.L',**k)
        if k.get('soft'): k=dict(k,soft=[b.replace('.L','.R') for b in k['soft']])
        s.add(mirror(fn()),m,bone+'.R',**k)
    def build(s,ao=.5,samples=48,lo=.28,dec=1.,mindec=160):
        S=s.S;obs=[];names=s.order;arm=None
        for p in s.parts:
            bm=p['bm']
            if dec*p['dec']<1 and len(bm.faces)>mindec:
                o=_ob(bm);d=o.modifiers.new('d','DECIMATE');d.ratio=dec*p['dec'];bpy.context.view_layer.update();bm=_back(o)
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.normal_update();me=bpy.data.meshes.new(s.name);uv=bm.loops.layers.uv.new('UV');t=TILE[p['m']]/p['uvs']
            sd=random.random()
            for f in bm.faces:
                n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
                for l in f.loops:
                    c=l.vert.co*S;l[uv].uv=((c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y));l[uv].uv=(l[uv].uv[0]/t+sd,l[uv].uv[1]/t+sd*.7)
            # Kantenabrieb: herausstehende Punkte heller, Kehlen dunkler
            bm.normal_update();cur=[]
            for v in bm.verts:
                k=0
                for e in v.link_edges: d=e.other_vert(v).co-v.co;k-=v.normal.dot(d)/max(d.length,1e-6)
                cur.append(k/max(1,len(v.link_edges)))
            bm.to_mesh(me)
            for q in me.polygons: q.use_smooth=True
            me.set_sharp_from_angle(angle=math.radians(p['ang']))
            ob=bpy.data.objects.new(s.name,me);bpy.context.scene.collection.objects.link(ob);me.materials.append(mat(p['m']))
            tn=me.attributes.new('T','FLOAT_COLOR','POINT');T=p['tint']
            for i,v in enumerate(me.vertices):
                f=p['tintf'](v.co) if p['tintf'] else (1,1,1);w=1+max(-.45,min(.6,cur[i]*1.4))*p['wear']*(0 if p['m']=='licht' else 1);tn.data[i].color=(T[0]*f[0]*w,T[1]*f[1]*w,T[2]*f[2]*w,p['glow'](v.co) if p['glow'] else 1)
            if names:
                G={}
                def put(i,b,w):
                    if b not in G: G[b]=ob.vertex_groups.new(name=b)
                    G[b].add([i],w,'REPLACE')
                for i,v in enumerate(me.vertices):
                    if p['wf']: W=p['wf'](v.co)
                    elif p['soft']:
                        W={}
                        for b in p['soft']:
                            _,h,tt=s.bones[b];d=tt-h;k=max(0,min(1,(v.co-h).dot(d)/max(d.length_squared,1e-9)));W[b]=1/((v.co-h-d*k).length+.012)**5
                    else: W={p['bone']:1}
                    top=sorted(W.items(),key=lambda x:-x[1])[:4];su=sum(x[1] for x in top) or 1
                    for b,w in top:
                        if w/su>.01: put(i,b,w/su)
                for v in me.vertices: v.co*=S
            else:
                for v in me.vertices: v.co*=S
            obs.append(ob)
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        ob=obs[0];bpy.context.view_layer.objects.active=ob
        if len(obs)>1: bpy.ops.object.join()
        ob.name=s.name;me=ob.data
        # Verschattung in die Vertexfarben backen
        sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples
        if not sc.world: sc.world=bpy.data.worlds.new('w')
        sc.world.light_settings.distance=ao*S
        c=me.color_attributes.new('Col','FLOAT_COLOR','POINT');me.color_attributes.active_color=c
        sc.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='AO')
        n=len(me.vertices);A=np.zeros(n*4);c.data.foreach_get('color',A);A=A.reshape(-1,4);T=np.zeros(n*4);me.attributes['T'].data.foreach_get('color',T);T=T.reshape(-1,4)
        a=np.clip(A[:,0],0,1);lit=np.zeros(n,bool);li=[i for i,m in enumerate(me.materials) if m.name=='licht']
        for q in me.polygons:
            if q.material_index in li: lit[list(q.vertices)]=True
        f=lo+(1-lo)*a**1.15;f[lit]=1;T[:,:3]*=f[:,None];T=np.clip(T,0,1)
        c.data.foreach_set('color',T.ravel());me.attributes.remove(me.attributes['T'])
        # gleiche Materialien zusammenlegen
        uniq=[]; mp=[]
        for m in me.materials:
            if m.name not in uniq: uniq.append(m.name)
            mp.append(uniq.index(m.name))
        ix=[mp[q.material_index] for q in me.polygons];me.materials.clear()
        for u in uniq: me.materials.append(bpy.data.materials[u])
        me.polygons.foreach_set('material_index',ix)
        if names:
            ad=bpy.data.armatures.new(s.name+'_R');arm=bpy.data.objects.new(s.name+'_R',ad);sc.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT')
            for b in names:
                p,h,_=s.bones[b];e=ad.edit_bones.new(b);e.head=h*S;e.tail=h*S+Vector((0,.05,0));e.roll=0
                if p: e.parent=ad.edit_bones[p]
            bpy.ops.object.mode_set(mode='OBJECT');ob.parent=arm;m=ob.modifiers.new('a','ARMATURE');m.object=arm
        s.ob=ob;s.arm=arm;print(s.name,'Dreiecke',sum(len(q.vertices)-2 for q in me.polygons),'Punkte',n,'Materialien',uniq,flush=True);return ob
def export(path,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_image_format='NONE',export_vertex_color='NAME',export_vertex_color_name='Col',export_all_vertex_colors=False,export_animations=False,export_yup=True,export_def_bones=False)
def shot(path,obs,views=((-25,8),(155,8)),res=(520,640),samples=24,foc=None,zoom=3.):
    """Vorschau: mehrere Ansichten nebeneinander"""
    if os.environ.get('KZ_OHNEBILD'): return
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=res
    P=[o.matrix_world@Vector(c) for o in obs for c in o.bound_box];lo=Vector(map(min,zip(*P)));hi=Vector(map(max,zip(*P)));c=(lo+hi)/2;R=max(hi.z-lo.z,(hi.x-lo.x)*res[1]/res[0])*.5
    if foc: c,R=Vector(foc[:3]),foc[3]
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=60
    sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(.05,.06,.08,1);bg.inputs[1].default_value=1.3
    L=[]
    for a,e,col,p in ((40,45,(1,.75,.5),1.),(-70,25,(.5,.65,1),.5),(190,40,(1,.5,.25),1.3)):
        l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA'));sc.collection.objects.link(l);l.data.energy=p*95*R*R;l.data.size=R;l.data.color=col;L.append((l,a,e))
    ims=[];s_=os.path.basename(path)
    for i,(yaw,el) in enumerate(views):
        def at(a,e,d): a,e=math.radians(a),math.radians(e);return c+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d
        cam.location=at(yaw,el,R*zoom*1.15);cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
        for l,a,e in L: l.location=at(yaw+a,e,R*3);l.rotation_euler=(c-l.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'/tmp/kz/_{s_}{i}.png';bpy.ops.render.render(write_still=True);ims.append(sc.render.filepath)
    from PIL import Image
    I=[Image.open(p).convert('RGB') for p in ims];W=Image.new('RGB',(sum(i.width for i in I),I[0].height));x=0
    for i in I: W.paste(i,(x,0));x+=i.width
    W.save(path,quality=88)
    for l,_,_ in L: bpy.data.objects.remove(l)
    bpy.data.objects.remove(cam)
