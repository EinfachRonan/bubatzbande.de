# Heldenqualität wie bei Vesper und Cantor: dichtes Modell mit gerechneten Oberflächen, gebacken auf ein leichtes Modell mit eigenen Texturen.
from ton import *
def spitz(me):
    """Kanten und Vertiefungen wie "Pointiness" in Cycles (0,5 = flach), aber als Eckwert: beim Backen liefert der Knoten sonst nur Unsinn"""
    n=len(me.vertices);P=np.empty(n*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.empty(n*3,np.float32);me.vertex_normals.foreach_get('vector',N);N=N.reshape(-1,3);E=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',E);a,b=E.reshape(-1,2).T
    d=P[b]-P[a];d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9);S=np.zeros((n,3));np.add.at(S,a,d);np.add.at(S,b,-d);c=np.maximum(np.bincount(a,minlength=n)+np.bincount(b,minlength=n),1);r=np.arccos(np.clip((N*(S/c[:,None])).sum(1),-1,1))/np.pi
    m=r.copy();np.add.at(m,a,r[b]);np.add.at(m,b,r[a]);return (m/(c+1)).astype(np.float32)
class Fein(Fig):
    """Teile wie bei Fig, m = Oberfläche aus OBER; q(co) = Musterkoordinaten"""
    def add(s,bm,m,bone,tint=(1,1,1),q=None,leicht=None,**k): super().add(bm,m,bone,tint,**k);s.parts[-1].update(q=q,leicht=leicht);return s
    def bau(s,leicht=False):
        """leicht: nur die von Hand vereinfachten Teile (Haare, Fell), sonst None"""
        S=s.S;obs=[]
        for p in s.parts:
            bm=p['leicht'] if leicht else p['bm']
            if bm is None: obs.append(None);continue
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.normal_update();me=bpy.data.meshes.new('t');bm.to_mesh(me)
            for q in me.polygons: q.use_smooth=True
            me.set_sharp_from_angle(angle=math.radians(p['ang']));ob=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(ob);me.materials.append(ober(p['m']))
            T=me.attributes.new('T','FLOAT_COLOR','POINT');Q=me.attributes.new('Q','FLOAT_VECTOR','POINT');t=p['tint'];sd=random.random()*9
            for i,v in enumerate(me.vertices):
                f=p['tintf'](v.co) if p['tintf'] else (1,1,1);T.data[i].color=(t[0]*f[0],t[1]*f[1],t[2]*f[2],1);Q.data[i].vector=p['q'](v.co) if p['q'] else v.co+Vector((sd,0,0))
            me.attributes.new('SPITZ','FLOAT','POINT').data.foreach_set('value',spitz(me))
            G={}
            def put(i,b,w):
                if b not in G: G[b]=ob.vertex_groups.new(name=b)
                G[b].add([i],w,'REPLACE')
            seg={b:(s.bones[b][1],s.bones[b][2]) for b in s.bones};cache={}
            for i,v in enumerate(me.vertices):
                if p['wf']: W=p['wf'](v.co)
                elif p['soft']:
                    W={}
                    for b in p['soft']:
                        h,tt=seg[b];d=tt-h;k=max(0,min(1,(v.co-h).dot(d)/max(d.length_squared,1e-9)));W[b]=1/((v.co-h-d*k).length+.02)**4
                else: W={p['bone']:1}
                top=sorted(W.items(),key=lambda x:-x[1])[:4];su=sum(x[1] for x in top) or 1
                for b,w in top:
                    if w/su>.012: put(i,b,w/su)
            me.transform(Matrix.Scale(S,4));obs.append(ob)
        if not leicht: s.teile=obs
        return obs
    def skelett(s,ob):
        S=s.S;ad=bpy.data.armatures.new(s.name+'_R');arm=bpy.data.objects.new(s.name+'_R',ad);bpy.context.scene.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT')
        for b in s.order:
            p,h,_=s.bones[b];e=ad.edit_bones.new(b);e.head=h*S;e.tail=h*S+Vector((0,.05,0));e.roll=0
            if p: e.parent=ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT');ob.parent=arm;m=ob.modifiers.new('a','ARMATURE');m.object=arm;s.arm=arm;return arm
# ---------------- Oberflächen ----------------
class N:
    """kleiner Helfer, um Materialknoten wie Formeln zu schreiben"""
    def __init__(s,nt): s.nt=nt
    def n(s,t,**k):
        x=s.nt.nodes.new('ShaderNode'+t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.nt.links.new(v,i)
        elif v is not None: i.default_value=v
    def m(s,op,a,b=None,c=None,cl=False):
        x=s.n('Math',operation=op,use_clamp=cl)
        for i,v in enumerate((a,b,c)): s.set(x.inputs[i],v)
        return x.outputs[0]
    def att(s,n): return s.n('Attribute',attribute_name=n)
    def noise(s,sc,vec=None,det=3,ro=.55,dist=0): x=s.n('TexNoise');s.set(x.inputs['Vector'],vec);x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=ro;x.inputs['Distortion'].default_value=dist;return x.outputs[0]
    def vor(s,sc,vec=None,f='F1',o=0,rnd=1.): x=s.n('TexVoronoi',feature=f);s.set(x.inputs['Vector'],vec);x.inputs['Scale'].default_value=sc;x.inputs['Randomness'].default_value=rnd;return x.outputs[o]
    def step(s,a,b,v): x=s.n('MapRange',interpolation_type='SMOOTHSTEP');s.set(x.inputs[0],v);x.inputs[1].default_value=a;x.inputs[2].default_value=b;return x.outputs[0]
    def mix(s,f,a,b,art='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=art);x.clamp_factor=True;s.set(x.inputs[0],f)
        for i,v in((6,a),(7,b)): s.set(x.inputs[i],v if isinstance(v,bpy.types.NodeSocket) else (*v,1))
        return x.outputs[2]
    def grau(s,v): x=s.n('CombineColor');[s.set(x.inputs[i],v) for i in range(3)];return x.outputs[0]
    def skal(s,vec,xyz): x=s.n('Mapping');s.set(x.inputs[0],vec);x.inputs['Scale'].default_value=xyz;return x.outputs[0]
OBER={}
def ober(name):
    """Material mit Ausgängen farbe, rau, metall, hoehe, licht; beim Backen einzeln abgegriffen"""
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();k=N(nt);T=k.att('T').outputs[0];Q=k.att('Q').outputs[1];pt=k.att('SPITZ').outputs[2];ao=k.n('AmbientOcclusion',samples=8,only_local=True);ao.inputs['Distance'].default_value=.16;ao.name='AOK';ao=ao.outputs[1]
    kante=k.step(.515,.60,pt);tief=k.step(.49,.42,pt);r=dict(farbe=T,rau=.7,metall=0.,hoehe=0.,licht=None,relief=.004);r.update(OBER[name](k,T,Q,pt,ao,kante,tief))
    f=r['farbe'];f=k.mix(k.m('MULTIPLY',k.m('SUBTRACT',1.,ao,cl=True),r.get('ao',.75)),f,k.mix(1.,f,(.22,.16,.2),'MULTIPLY'))
    bp=k.n('Bump');bp.inputs['Distance'].default_value=r['relief'];bp.inputs['Strength'].default_value=1;k.set(bp.inputs['Height'],r['hoehe'])
    b=k.n('BsdfPrincipled');k.set(b.inputs['Base Color'],f);k.set(b.inputs['Roughness'],r['rau']);k.set(b.inputs['Metallic'],r['metall']);k.set(b.inputs['Normal'],bp.outputs[0])
    if r['licht'] is not None: k.set(b.inputs['Emission Color'],r['licht']);b.inputs['Emission Strength'].default_value=2.2
    out=k.n('OutputMaterial');nt.links.new(b.outputs[0],out.inputs[0]);cc=k.n('CombineColor');k.set(cc.inputs[0],ao);k.set(cc.inputs[1],r['rau']);k.set(cc.inputs[2],r['metall'])
    for nm,s_ in(('color',f),('orm',cc.outputs[0]),('emit',r['licht'] if r['licht'] is not None else (0,0,0))):
        e=k.n('Emission');e.name='B_'+nm;k.set(e.inputs[0],s_ if isinstance(s_,bpy.types.NodeSocket) else (*s_,1))
    b.name='B_echt';out.name='AUS';return m
def art(f): OBER[f.__name__]=f;return f
@art
def kroete(k,T,Q,pt,ao,ka,ti):
    """feuchte Krötenhaut: feine Zellen, dunkle Flecken kommen über die Farbe"""
    z=k.vor(120,Q,'SMOOTH_F1');g=k.noise(7,Q,4);f=k.noise(34,Q,3);c=k.mix(k.step(.35,.7,g),k.mix(1.,T,(.72,.68,.74),'MULTIPLY'),k.mix(1.,T,(1.3,1.35,1.2),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',k.step(.5,.66,f),.25),c,k.mix(1.,T,(1.5,1.25,.9),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ka,.35),c,k.mix(1.,T,(1.5,1.3,1.1),'MULTIPLY'))
    return dict(farbe=c,rau=k.m('ADD',.3,k.m('MULTIPLY',f,.22)),hoehe=k.m('ADD',k.m('MULTIPLY',k.step(.75,.0,z),.8),k.m('MULTIPLY',f,.6)),relief=.0035)
@art
def schuppe(k,T,Q,pt,ao,ka,ti):
    """trockene Schildkrötenhaut: Schuppenplatten mit dunklen Fugen"""
    q=k.skal(Q,(1,1,1.25));z=k.vor(34,q,'DISTANCE_TO_EDGE');z2=k.vor(95,q,'DISTANCE_TO_EDGE');g=k.noise(6,Q,4);n=k.noise(60,Q,3);fug=k.step(-.02,.14,z);c=k.mix(fug,k.mix(1.,T,(.62,.60,.56),'MULTIPLY'),k.mix(k.step(.3,.75,g),k.mix(1.,T,(.8,.9,.75),'MULTIPLY'),k.mix(1.,T,(1.35,1.2,.95),'MULTIPLY')));c=k.mix(k.m('MULTIPLY',ka,.5),c,k.mix(1.,T,(1.8,1.7,1.4),'MULTIPLY'))
    return dict(farbe=c,rau=k.m('ADD',.62,k.m('MULTIPLY',n,.25)),hoehe=k.m('ADD',k.m('MULTIPLY',fug,.7),k.m('ADD',k.m('MULTIPLY',k.step(0,.12,z2),.35),k.m('MULTIPLY',n,.35))),relief=.006)
@art
def bronze(k,T,Q,pt,ao,ka,ti):
    """alte Glockenbronze: grüne Patina in Vertiefungen und Läufen, blanke Kanten"""
    g=k.noise(3.2,Q,5,.62,.6);l=k.noise(5,k.skal(Q,(6,6,.8)),4);n=k.noise(38,Q,4);dell=k.vor(17,Q,'SMOOTH_F1');pa=k.m('ADD',k.m('ADD',k.m('MULTIPLY',g,.75),k.m('MULTIPLY',l,.45)),k.m('MULTIPLY',ti,.2));pa=k.m('ADD',pa,k.m('MULTIPLY',ti,.5));pa=k.m('SUBTRACT',pa,k.m('MULTIPLY',ka,.9));pa=k.step(.58,.75,k.m('ADD',pa,k.m('MULTIPLY',k.m('SUBTRACT',n,.5),.35)))
    gr=k.mix(n,(.045,.15,.12),(.19,.38,.29));me=k.mix(k.step(.35,.7,g),k.mix(1.,T,(.62,.55,.5),'MULTIPLY'),T);me=k.mix(k.m('MULTIPLY',ka,.7),me,(.95,.68,.34));return dict(farbe=k.mix(pa,me,gr),rau=k.m('ADD',.33,k.m('ADD',k.m('MULTIPLY',pa,.45),k.m('MULTIPLY',n,.12))),metall=k.m('SUBTRACT',1.,pa),hoehe=k.m('ADD',k.m('MULTIPLY',dell,.8),k.m('ADD',k.m('MULTIPLY',pa,.35),k.m('MULTIPLY',n,.3))),relief=.007,ao=.6)
@art
def eisen(k,T,Q,pt,ao,ka,ti):
    g=k.noise(5,Q,4);n=k.noise(45,Q,4);ro=k.step(.56,.72,k.m('ADD',k.m('MULTIPLY',g,.8),k.m('ADD',k.m('MULTIPLY',ti,.4),k.m('MULTIPLY',n,.25))));d=k.vor(22,Q,'SMOOTH_F1');c=k.mix(k.m('MULTIPLY',ka,.8),T,(.72,.7,.68));return dict(farbe=k.mix(ro,c,k.mix(n,(.12,.045,.02),(.32,.13,.05))),rau=k.m('ADD',.38,k.m('MULTIPLY',ro,.42)),metall=k.m('SUBTRACT',1.,ro),hoehe=k.m('ADD',d,k.m('MULTIPLY',n,.5)),relief=.006)
@art
def messing(k,T,Q,pt,ao,ka,ti):
    g=k.noise(9,Q,4);n=k.noise(60,Q,3);c=k.mix(k.step(.3,.75,g),k.mix(1.,T,(.7,.62,.55),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ti,.8),c,(.1,.06,.03));c=k.mix(k.m('MULTIPLY',ka,.6),c,(1.,.82,.5));return dict(farbe=c,rau=k.m('ADD',.24,k.m('MULTIPLY',g,.2)),metall=1.,hoehe=n,relief=.0015)
@art
def holz(k,T,Q,pt,ao,ka,ti):
    """Maserung entlang der z-Achse der Musterkoordinaten"""
    q=k.skal(Q,(22,22,1.5));a=k.noise(1.6,q,5,.6,.8);b=k.noise(5,q,3);ri=k.step(.44,.5,b);c=k.mix(k.step(.3,.7,a),k.mix(1.,T,(.5,.45,.42),'MULTIPLY'),k.mix(1.,T,(1.25,1.15,1.05),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ka,.55),c,k.mix(1.,T,(2.2,1.9,1.5),'MULTIPLY'));return dict(farbe=c,rau=k.m('ADD',.52,k.m('MULTIPLY',a,.25)),hoehe=k.m('ADD',a,k.m('MULTIPLY',ri,.35)),relief=.005)
@art
def ebenholz(k,T,Q,pt,ao,ka,ti):
    a=k.noise(1.6,k.skal(Q,(26,26,1.6)),4);c=k.mix(a,k.mix(1.,T,(.6,.55,.55),'MULTIPLY'),k.mix(1.,T,(1.5,1.35,1.25),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ka,.45),c,(.3,.2,.15));return dict(farbe=c,rau=k.m('ADD',.2,k.m('MULTIPLY',a,.15)),hoehe=a,relief=.0015)
@art
def elfen(k,T,Q,pt,ao,ka,ti):
    a=k.noise(1.4,k.skal(Q,(14,14,2)),4);g=k.noise(12,Q,3);c=k.mix(a,k.mix(1.,T,(.74,.62,.46),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ti,.7),c,(.2,.11,.05));return dict(farbe=c,rau=k.m('ADD',.34,k.m('MULTIPLY',g,.2)),hoehe=a,relief=.003)
@art
def leder(k,T,Q,pt,ao,ka,ti):
    z=k.vor(70,Q,'DISTANCE_TO_EDGE');g=k.noise(6,Q,4);n=k.noise(28,Q,4,.65);c=k.mix(k.step(.3,.7,g),k.mix(1.,T,(.62,.58,.56),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ka,.6),c,k.mix(1.,T,(2.3,2.,1.7),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',k.step(.6,.72,n),.3),c,k.mix(1.,T,(1.7,1.5,1.3),'MULTIPLY'));return dict(farbe=c,rau=k.m('ADD',.48,k.m('MULTIPLY',n,.25)),hoehe=k.m('ADD',k.step(0,.09,z),n),relief=.004)
def gewebe(k,Q,s):
    x=k.n('SeparateXYZ');k.set(x.inputs[0],Q);u=k.m('SINE',k.m('MULTIPLY',x.outputs[0],s));v=k.m('SINE',k.m('MULTIPLY',x.outputs[1],s));return k.m('MULTIPLY',u,v),x.outputs[0],x.outputs[1]
@art
def leinen(k,T,Q,pt,ao,ka,ti):
    w,_,_=gewebe(k,Q,900);g=k.noise(4,Q,5);n=k.noise(18,Q,4);c=k.mix(k.step(.3,.72,g),k.mix(1.,T,(.62,.56,.46),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ka,.4),c,k.mix(1.,T,(1.5,1.45,1.35),'MULTIPLY'));return dict(farbe=c,rau=.92,hoehe=k.m('ADD',k.m('MULTIPLY',w,.18),n),relief=.004)
@art
def karo(k,T,Q,pt,ao,ka,ti):
    """Schottenkaro: T ist der Grund, dazu dunkle Balken, helle und goldene Fäden. Q.xy in Metern auf dem Stoff"""
    w,x,y=gewebe(k,Q,1100)
    def b(c,m,h,o=0): return k.m('LESS_THAN',k.m('ABSOLUTE',k.m('SUBTRACT',k.m('FRACT',k.m('ADD',k.m('DIVIDE',c,m),o)),.5)),h)
    M=.105;du=k.m('MULTIPLY',k.m('ADD',b(x,M,.2),b(y,M,.2)),.5);he=k.m('MULTIPLY',k.m('ADD',b(x,M,.022,.5),b(y,M,.022,.5)),.62);ro=k.m('MULTIPLY',k.m('ADD',b(x,M,.03),b(y,M,.03)),.55);c=k.mix(du,T,(.012,.02,.03));c=k.mix(ro,c,(.62,.16,.04));c=k.mix(he,c,(.85,.72,.36));g=k.noise(9,Q,4);c=k.mix(k.step(.35,.75,g),k.mix(1.,c,(.7,.7,.72),'MULTIPLY'),c);c=k.mix(k.m('MULTIPLY',ka,.3),c,k.mix(.5,c,(.75,.7,.6)));return dict(farbe=c,rau=.9,hoehe=k.m('ADD',k.m('MULTIPLY',w,.25),k.noise(20,Q,3)),relief=.003)
@art
def tau_(k,T,Q,pt,ao,ka,ti):
    n=k.noise(3,k.skal(Q,(40,40,40)),4);g=k.noise(8,Q,3);c=k.mix(n,k.mix(1.,T,(.55,.48,.4),'MULTIPLY'),k.mix(1.,T,(1.3,1.25,1.15),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',k.step(.55,.75,g),.35),c,k.mix(1.,T,(.6,.62,.5),'MULTIPLY'));return dict(farbe=c,rau=.93,hoehe=n,relief=.006,ao=.9)
@art
def moos(k,T,Q,pt,ao,ka,ti):
    n=k.noise(70,Q,4,.7);g=k.noise(12,Q,3);c=k.mix(k.step(.3,.7,n),k.mix(1.,T,(.35,.4,.3),'MULTIPLY'),k.mix(1.,T,(1.7,1.6,1.1),'MULTIPLY'));return dict(farbe=k.mix(k.m('MULTIPLY',g,.5),c,k.mix(1.,T,(1.3,1.,.4),'MULTIPLY')),rau=.95,hoehe=n,relief=.016)
@art
def horn(k,T,Q,pt,ao,ka,ti):
    a=k.noise(1.6,k.skal(Q,(9,9,14)),5,.62);g=k.noise(9,Q,4);c=k.mix(a,k.mix(1.,T,(.45,.38,.3),'MULTIPLY'),k.mix(1.,T,(1.3,1.2,1.05),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ka,.5),c,k.mix(1.,T,(1.5,1.4,1.25),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ti,.8),c,k.mix(1.,T,(.22,.15,.1),'MULTIPLY'));return dict(farbe=c,rau=k.m('ADD',.45,k.m('MULTIPLY',g,.3)),hoehe=k.m('ADD',a,k.m('MULTIPLY',g,.4)),relief=.007)
@art
def wolle(k,T,Q,pt,ao,ka,ti):
    n=k.noise(55,Q,4,.7);c=k.mix(n,k.mix(1.,T,(.5,.48,.48),'MULTIPLY'),k.mix(1.,T,(1.4,1.3,1.2),'MULTIPLY'));return dict(farbe=c,rau=.96,hoehe=n,relief=.012)
@art
def nass(k,T,Q,pt,ao,ka,ti):
    """Kehlsack und Mundinneres: gespannt, glänzend, mit feinen Adern"""
    a=k.step(.0,.035,k.vor(7,k.skal(Q,(1,1,1)),'DISTANCE_TO_EDGE'));g=k.noise(6,Q,3,.5,1.);c=k.mix(g,k.mix(1.,T,(.8,.62,.55),'MULTIPLY'),k.mix(1.,T,(1.15,1.05,.9),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',k.m('SUBTRACT',1.,a),.35),c,k.mix(1.,T,(.75,.28,.25),'MULTIPLY'));return dict(farbe=c,rau=.2,hoehe=k.m('MULTIPLY',a,-.4),relief=.002)
@art
def licht(k,T,Q,pt,ao,ka,ti): return dict(farbe=T,rau=.4,licht=T,ao=0.)
@art
def iris(k,T,Q,pt,ao,ka,ti):
    """Q.xy = Stelle auf dem Auge (-1..1), waagrechte Pupille"""
    x=k.n('SeparateXYZ');k.set(x.inputs[0],Q);u,v=x.outputs[0],x.outputs[1];r=k.m('SQRT',k.m('ADD',k.m('MULTIPLY',u,u),k.m('MULTIPLY',v,v)));pu=k.m('SQRT',k.m('ADD',k.m('POWER',k.m('ABSOLUTE',k.m('DIVIDE',u,k.m('SUBTRACT',.5,x.outputs[2]))),2.),k.m('POWER',k.m('ABSOLUTE',k.m('DIVIDE',v,k.m('ADD',.17,x.outputs[2]))),2.)));f=k.noise(16,k.skal(Q,(1,3,1)),4,.7);c=k.mix(k.step(.35,.65,f),k.mix(1.,T,(.5,.32,.16),'MULTIPLY'),k.mix(1.,T,(1.3,1.25,.9),'MULTIPLY'));c=k.mix(k.step(.8,.94,r),c,(.02,.012,.01));p=k.step(1.12,.94,pu);c=k.mix(k.step(1.4,1.05,pu),c,(1.,.8,.3));c=k.mix(p,c,(.004,.004,.006));return dict(farbe=c,rau=.06,licht=k.mix(1.,c,(.5,.5,.5),'MULTIPLY'),ao=.3)
# ---------------- Backen ----------------
def schatten(L,nt,g=1024,proben=40):
    """Umgebungsschatten der zusammengesetzten Figur als Bild; danach dürfen die Teile zum Backen auseinander"""
    sc=bpy.context.scene;sc.cycles.samples=proben;w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.17;im=bpy.data.images.new('AO',g,g,alpha=False,float_buffer=False);im.colorspace_settings.name='Non-Color';t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nt.nodes.active=t
    bpy.ops.object.select_all(action='DESELECT');L.select_set(True);bpy.context.view_layer.objects.active=L;b=sc.render.bake;b.use_selected_to_active=False;b.margin=8;bpy.ops.object.bake(type='AO');P=np.empty(g*g*4,np.float32);im.pixels.foreach_get(P);nt.nodes.remove(t);return np.clip(P.reshape(g,g,4)[...,0],0,1)
def weich(A,n=1):
    for _ in range(n): A=(A*4+np.roll(A,1,0)*2+np.roll(A,-1,0)*2+np.roll(A,1,1)*2+np.roll(A,-1,1)*2+np.roll(A,(1,1),(0,1))+np.roll(A,(1,-1),(0,1))+np.roll(A,(-1,1),(0,1))+np.roll(A,(-1,-1),(0,1)))/16
    return A
def gross(A,g):
    from PIL import Image
    return np.asarray(Image.fromarray(A).resize((g,g),Image.BILINEAR))
def fuellen(P,m):
    """leere Bildpunkte (Strahl daneben, Ränder zwischen den Inseln) aus der Nachbarschaft auffüllen"""
    m=m.astype(np.float32)[...,None];S=[(P*m,m)]
    while S[-1][0].shape[0]%2==0:
        a,b=S[-1];a,b=[x.reshape(x.shape[0]//2,2,x.shape[1]//2,2,-1).sum((1,3)) for x in(a,b)];q=np.maximum(b,1.);S.append((a/q,b/q))
    a,b=S[-1];U=np.where(b>1e-6,a/np.maximum(b,1e-6),(P*m).sum((0,1))/max(m.sum(),1.))
    for a,b in S[-2::-1]: U=np.repeat(np.repeat(U,2,0),2,1);U=np.where(b>1e-4,a/np.maximum(b,1e-6),U)
    return U
def auseinander(o,v):
    """jedes Teil steht beim Backen allein, sonst färben Nachbarn ab und die Ränder fransen aus"""
    me=o.data;n=len(me.vertices);t=np.empty(n,np.int32);me.attributes['TEIL'].data.foreach_get('value',t);P=np.empty(n*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);P[:,0]+=v*(t%12)*4.;P[:,1]+=v*(t//12)*4.;me.vertices.foreach_set('co',P.ravel());me.update()
def gesicht_gross(F,L,f=1.55):
    """mehr Bildpunkte für den Kopf"""
    me=L.data;t=np.empty(len(me.vertices),np.int32);me.attributes['TEIL'].data.foreach_get('value',t);kopf=np.array([p['bone'] in('head','jaw') for p in F.parts]);li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);u=np.empty(len(li)*2,np.float32);me.uv_layers.active.data.foreach_get('uv',u);u=u.reshape(-1,2);u[kopf[t[li]]]*=f;me.uv_layers.active.data.foreach_set('uv',u.ravel())
def backe(F,ziel=34000,gr=2048,sm=16,pfad=None,vor=None):
    """dichtes Modell -> leichtes Modell mit Texturen color, normal, orm, emit"""
    import time;t0=time.time();obs=F.bau();sc=bpy.context.scene;tri=[sum(len(q.vertices)-2 for q in o.data.polygons) for o in obs];ges=sum(tri);print(F.name,'dicht',ges,flush=True)
    # jedes Teil passend verkleinern: große ruhige Teile stärker, kleine kaum
    fest=F.bau(True);ziel-=sum(sum(len(q.vertices)-2 for q in o.data.polygons) for o in fest if o);w=[0 if o else 1e9 if t<3000 and (p['m']=='bronze' or p['dec']>=1.4) else t**.62*p['dec']*(3.6 if p['m']=='bronze' else 1.) for t,p,o in zip(tri,F.parts,fest)];lo_,hi_=0,1e6
    for _ in range(50):
        c=(lo_+hi_)/2;s=sum(min(t,c*x) for t,x in zip(tri,w))
        if s<ziel: lo_=c
        else: hi_=c
    low=[]
    def nummer(o,i): o.data.attributes.new('TEIL','INT','POINT').data.foreach_set('value',np.full(len(o.data.vertices),i,np.int32))
    for i,(o,t,x,fe) in enumerate(zip(obs,tri,w,fest)):
        nummer(o,i)
        if fe: nummer(fe,i);low.append(fe);continue
        n=o.copy();n.data=o.data.copy();sc.collection.objects.link(n);q=min(1,lo_*x/t)
        if q<.98:
            d=n.modifiers.new('d','DECIMATE');d.ratio=q;d.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=n;bpy.ops.object.select_all(action='DESELECT');n.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
        low.append(n)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in low];bpy.context.view_layer.objects.active=low[0];bpy.ops.object.join();L=low[0];L.name=F.name
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();H=obs[0];H.name='dicht'
    for a in list(L.data.attributes):
        if a.name in('T','Q','SPITZ'): L.data.attributes.remove(a)
    for q in L.data.polygons: q.use_smooth=True
    L.data.set_sharp_from_angle(angle=math.radians(62))
    if vor: vor(H);print('Vorschau',round(time.time()-t0),flush=True)
    bpy.ops.object.select_all(action='DESELECT');L.select_set(True);bpy.context.view_layer.objects.active=L;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0025,margin_method='FRACTION',area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT');gesicht_gross(F,L);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin=.0025,margin_method='FRACTION',rotate=True);bpy.ops.object.mode_set(mode='OBJECT');print('UV',round(time.time()-t0),'leicht',sum(len(q.vertices)-2 for q in L.data.polygons),flush=True)
    L.data.materials.clear();m=bpy.data.materials.new(F.name);m.use_nodes=True;nt=m.node_tree;L.data.materials.append(m)
    for q in L.data.polygons: q.material_index=0
    bs=nt.nodes['Principled BSDF'];I={}
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=False;H.hide_render=True;AO_=weich(schatten(L,nt),2);print('Schatten',round(time.time()-t0),flush=True);H.hide_render=False;auseinander(H,1);auseinander(L,1);sc.render.bake.use_selected_to_active=True;sc.render.bake.cage_extrusion=.022;sc.render.bake.max_ray_distance=.055;sc.render.bake.margin=6;H.select_set(True)
    mats=[x.material for x in H.material_slots]
    for nm,typ,sp,g in(('color','EMIT',sm,gr),('orm','EMIT',sm//2,gr//2),('emit','EMIT',4,gr//2),('normal','NORMAL',12,gr if gr>=2048 else 1024)):
        im=bpy.data.images.new(f'{F.name}_{nm}',g,g,alpha=False,float_buffer=False)
        if nm in('orm','normal'): im.colorspace_settings.name='Non-Color'
        t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nt.nodes.active=t;I[nm]=t
        for q in mats: q.node_tree.links.new(q.node_tree.nodes['B_echt' if typ=='NORMAL' else 'B_'+nm].outputs[0],q.node_tree.nodes['AUS'].inputs[0])
        sc.cycles.samples=sp;bpy.context.view_layer.objects.active=L;bpy.ops.object.bake(type=typ)
        if nm in('color','orm','normal'):
            P=np.empty(g*g*4,np.float32);im.pixels.foreach_get(P);P=P.reshape(g,g,4);da=P[...,:3].max(-1)>.004
            if nm=='normal': P[~da]=(.5,.5,1,1)
            else: P[...,:3]=fuellen(P[...,:3],da)
        if nm=='normal': im.pixels.foreach_set(P.ravel());im.update()
        if nm in('color','orm'):
            A=gross(AO_,g)[...,None]
            if nm=='color': A=A**1.25;P[...,:3]*=A+(1-A)*np.array((.30,.24,.29),np.float32)
            else: P[...,0]*=A[...,0]
            im.pixels.foreach_set(P.ravel());im.update()
        im.pack();print('gebacken',nm,round(time.time()-t0),flush=True)
    for q in mats: q.node_tree.links.new(q.node_tree.nodes['B_echt'].outputs[0],q.node_tree.nodes['AUS'].inputs[0])
    auseinander(L,-1);L.data.attributes.remove(L.data.attributes['TEIL']);nt.links.new(I['color'].outputs[0],bs.inputs['Base Color']);sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(I['orm'].outputs[0],sp.inputs[0]);nt.links.new(sp.outputs[1],bs.inputs['Roughness']);nt.links.new(sp.outputs[2],bs.inputs['Metallic']);nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(I['normal'].outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal']);nt.links.new(I['emit'].outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1
    bpy.data.objects.remove(H);F.ob=L;F.skelett(L);bpy.ops.object.select_all(action='DESELECT');L.select_set(True);F.arm.select_set(True)
    if pfad: bpy.ops.export_scene.gltf(filepath=pfad,export_format='GLB',use_selection=True,export_image_format='AUTO',export_animations=False,export_yup=True,export_def_bones=False,export_vertex_color='NONE');print('fertig',pfad,round(time.time()-t0),flush=True)
    return L
def schau(ob,pfad,views=((-26,.5,3.),(154,.5,3.),(-32,.8,1.3),(20,.45,1.4)),res=(560,700),samples=10):
    """vier Ansichten wie im Vergleichsbild mit Vesper und Cantor"""
    from PIL import Image
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.render.resolution_x,s.render.resolution_y=res;s.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.52,.56,1);X=[]
    for r,e,c in(((50,0,-35),3.2,(1,.93,.82)),((60,0,150),2.5,(.75,.85,1))):
        L=bpy.data.lights.new('l','SUN');L.energy=e;L.color=c;o=bpy.data.objects.new('l',L);o.rotation_euler=rad(*r);s.collection.objects.link(o);X.append(o)
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;c.data.lens=70;X.append(c);P=np.array([v.co for v in ob.data.vertices]);lo,hi=P.min(0),P.max(0);h=max(hi[2]-lo[2],(hi[0]-lo[0])*1.2);W=Image.new('RGB',(res[0]*len(views),res[1]))
    for i,(a,z,d) in enumerate(views):
        t=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]+(hi[2]-lo[2])*z));a=math.radians(a);c.location=t+Vector((math.sin(a),-math.cos(a),.14))*d*h;c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=f'/tmp/kz/_s{os.getpid()}.png';bpy.ops.render.render(write_still=True);W.paste(Image.open(s.render.filepath).convert('RGB'),(i*res[0],0))
    W.save(pfad,quality=88);[bpy.data.objects.remove(o) for o in X]
