# Aufruf: python bauen.py <arbeitsordner> [figuren]   -> k_<t>.npz (aus koerper.py) rein, <t>_roh.glb raus
import sys,bpy,math,numpy as np
sys.path.insert(0,__file__.rsplit('/',1)[0])
from form import *;import figuren as Fg
OUT=sys.argv[1];WHO=sys.argv[2] if len(sys.argv)>2 else 'pnbrqk'
try: import bewegung as Bw
except ImportError: Bw=None
def bauen(t):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b,f=Fg.fig(t,OUT);J=b.J
    top=np.vstack(f.V)[:,2].max();k=Fg.HOEHE[t]/top
    # Waffe in die rechte Faust (Ruhepose: nach vorn)
    g=b.g['r'];kw=1/k;M=lambda a,fw,u:g+np.array([-a,-fw,u])*kw;tip=Fg.weapon(f,t,M,'weapon')
    if t=='x': pass
    Vz=lambda x:np.asarray(x,float)*k
    f.V=[v*k for v in f.V]
    bones=[];z=np.array([0,0,1.])
    P={n:Vz(j) for n,j in J.items()};P['weapon']=Vz(g)
    cp=getattr(b,'cape',None)
    if cp is None: c=J['chest']+[0,.12,.05];cp=[c,c-[0,0,.1],c-[0,0,.2],c-[0,0,.3]]
    for i in range(3): P[f'cape{i+1}']=Vz(cp[i])
    P['cape_e']=Vz(cp[3]);tl=b.tail or {}
    for d in'lr':
        q=tl.get(d) or [J['head']+[0,.1,0],J['head']+[0,.1,-.05],J['head']+[0,.1,-.1]]
        P[f't{d}1'],P[f't{d}2'],P[f't{d}_e']=[Vz(x) for x in q]
    PAR={'pelvis':'root','spine':'pelvis','chest':'spine','neck':'chest','head':'neck','cape1':'chest','cape2':'cape1','cape3':'cape2'}
    for d in'lr':
        PAR|={f'clav_{d}':'chest',f'uarm_{d}':f'clav_{d}',f'farm_{d}':f'uarm_{d}',f'hand_{d}':f'farm_{d}',f'thigh_{d}':'pelvis',f'shin_{d}':f'thigh_{d}',f'foot_{d}':f'shin_{d}',f'toe_{d}':f'foot_{d}',f't{d}1':'chest' if t=='p' else 'head',f't{d}2':f't{d}1'}
    PAR['weapon']='hand_r'
    ad=bpy.data.armatures.new('sk');arm=bpy.data.objects.new('sk',ad);bpy.context.scene.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    names=b.bones+['tip'];P['tip']=Vz(M(0,tip,.10 if t=='r' else 0));PAR['tip']='weapon'
    for n in names:   # alle Knochen achsparallel: Drehungen lassen sich dann direkt im Weltraum rechnen
        e=ad.edit_bones.new(n);e.head=Vector(P[n]);e.tail=Vector(P[n]+[0,.05,0]);e.roll=0
        if n in PAR: e.parent=ad.edit_bones[PAR[n]]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob=f.build('figur',arm=arm);ob.data.materials[0].name='fig'
    tri=sum(len(p.vertices)-2 for p in ob.data.polygons)
    if Bw: Bw.alle(t,arm,P,PAR,names,tip)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{t}_roh.glb',export_format='GLB',use_selection=True,export_animations=bool(Bw),export_animation_mode='ACTIONS',export_force_sampling=False,export_optimize_animation_size=True,export_materials='EXPORT',export_normals=True,export_def_bones=False,export_leaf_bone=False)
    print(t,'Dreiecke',tri,'Punkte',f.n,'Skala',round(k,3))
def ich():   # Ich-Sicht: Waffe mit Faust und Unterarm, Griff im Ursprung, vorn = +Y (im Spiel -Z)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for t in'pnbrqk':
        b=Fg.Body(t,OUT);f=b.start();g=b.g['r'];ax=nrm(b.J['hand_r']-b.J['farm_r'])
        tip=Fg.weapon(f,t,lambda a,fw,u:np.array([a,fw,u],float),'weapon')
        ich_arm(b,f,t,'r',g,ax)
        ob=f.build('ich_'+t,yshade=.05)
        e=bpy.data.objects.new('spitze_'+t,None);bpy.context.scene.collection.objects.link(e);e.location=(0,tip,.10 if t=='r' else 0)
    bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=f'{OUT}/ich_roh.glb',export_format='GLB',use_selection=True,export_animations=False)
def ich_arm(b,f,t,d,g,ax,ratio=.7):
    # Hand aus Ruhepose holen: Arm zeigt nach unten-außen, Faustachse nach vorn (-Y). Ziel: Arm kommt von hinten unten.
    m=b.w('hand_'+d)>.35;F=[q for q in b.Fb if all(m[i] for i in q)];u=sorted({i for q in F for i in q});mp={a:i for i,a in enumerate(u)};V,F2=decimate(b.V[u],[tuple(mp[i] for i in q) for q in F],ratio)
    n0=np.array([0,-1.,0]);s0=np.cross(n0,ax);A0=np.stack([n0,ax,s0],1)
    # neue Achsen: Faustachse -> +Y; Armrichtung (zur Hand hin) -> nach oben/vorn
    n1=np.array([0,1.,0]);a1=nrm([-.30,0.,.95]);s1=np.cross(n1,a1);Q=np.stack([n1,a1,s1],1)@A0.T
    sc={'p':1.,'n':.98,'b':.92,'r':.95,'q':.92,'k':1.}[t]
    X=lambda V:(np.asarray(V)-g)@Q.T*sc
    slot={'p':LEATHER,'n':LEATHER,'b':SKIN,'r':METAL,'q':UNDER,'k':LEATHER}[t];f.add(X(V),F2,slot,'weapon')
    h=X(b.J['hand_'+d]);back=nrm([.34,-.86,-.52]) # Unterarm nach hinten rechts unten
    P=lambda q:h+back*q
    T=lambda ps,rs,s,**k:f.tube(ps,rs,s,'weapon',ref=(0,0,1),**k)
    c0=X(b.J['hand_'+d]+ax*.035)
    T([c0,h,P(.05)],[.036*sc*1.1,.036*sc*1.1,.038*sc*1.1],slot if t!='b' else SKIN,seg=14,n=6)
    if t=='p':
        T([P(.03),P(.5)],[.041,.058],UNDER,seg=14,n=4)
        for i in range(6): T([P(.045+i*.055),P(.095+i*.055)],[.049+.002*i]*2,[B,WHITE][i%2],seg=14,n=3,cap=(.25,.25))
        T([P(.38),P(.42),P(.55)],[.070,.075,.085],A,seg=14,n=5)
    if t in'nk':
        T([P(.03),P(.09),P(.30),P(.55)],[.056,.050,.062,.070],METAL,seg=18,n=9,cap=(.2,.2));T([P(.005),P(.05)],[.072,.056],GOLD,seg=18,n=4,cap=(.2,.2));T([P(.16),P(.185)],[.061,.062],GOLD,seg=18,n=3,cap=(.3,.3));T([P(.12),P(.30)],[(.010,.075),(.012,.08)],GOLD,seg=8,n=4,cap=(1,1))
    if t=='b':
        T([P(.0),P(.10)],[.036,.040],UNDER,seg=14,n=4);T([P(.07),P(.22),P(.55)],[(.105,.085),(.085,.075),(.08,.08)],A,seg=20,n=8,cap=(.02,.1));T([P(.055),P(.085)],[(.110,.090)]*2,GOLD,seg=20,n=2,cap=(.02,.02));T([P(.050),P(.06)],[(.096,.077)]*2,LINING,seg=20,n=2,cap=(.05,.05))
    if t=='r':
        T([P(.02),P(.12),P(.55)],[.078,.084,.095],METAL,seg=18,n=6,cap=(.2,.2))
        for q in(.035,.20): T([P(q-.018),P(q+.018)],[.094]*2,GOLD,seg=18,n=3,cap=(.2,.2))
    if t=='q':
        T([P(.03),P(.20),P(.33)],[.040,.046,.054],METAL,seg=16,n=7,cap=(.2,.2));T([P(.02),P(.045)],[.046]*2,GOLD,seg=16,n=3,cap=(.3,.3));T([P(.31),P(.35)],[.057,.066],GOLD,seg=16,n=3,cap=(.2,.2));T([P(.3),P(.55)],[.050,.06],UNDER,seg=14,n=3)
for t in WHO:
    if t in'pnbrqk': bauen(t)
if len(sys.argv)<3 or 'i' in WHO: ich()
