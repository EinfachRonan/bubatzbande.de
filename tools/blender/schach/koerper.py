# Schlagabtausch-Kämpfer, Schritt 1: Körper aus MPFB (CC0-Mesh) holen, in Ruhepose drehen, Fäuste schließen, Proportionen stilisieren.
# Aufruf: python koerper.py <ausgabeordner>   (braucht bpy + MPFB als Extension, siehe blender-workflow.md)
import bpy, sys, math, numpy as np
OUT=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

# gender, age, muscle, weight, proportions ; Dicke Rumpf/Arme/Beine ; Handgröße, Fußgröße ; Beinlänge
CH={
 'p':dict(m=(.75,.42,.55,.45,.6), arm=1.12,leg=1.12,hand=1.25,foot=1.3,legl=.92,sh=.98),
 'n':dict(m=(1.,.5,.8,.45,.8),    arm=1.12,leg=1.08,hand=1.2,foot=1.25,legl=1.02,sh=1.08),
 'b':dict(m=(.9,.55,.45,.35,.7),  arm=1.0,leg=1.0,hand=1.2,foot=1.15,legl=1.05,sh=.98),
 'r':dict(m=(1.,.55,1.,.8,.7),    arm=1.4,leg=1.35,hand=1.5,foot=1.55,legl=.84,sh=1.3),
 'q':dict(m=(0.,.5,.6,.42,.9),    arm=1.08,leg=1.05,hand=1.15,foot=1.15,legl=1.12,sh=1.02),
 'k':dict(m=(1.,.62,.85,.62,.8),  arm=1.18,leg=1.12,hand=1.25,foot=1.3,legl=1.0,sh=1.16)}
KEEP={'Root':'root','pelvis':'pelvis','spine_01':'spine','spine_02':'spine','spine_03':'chest','neck_01':'neck','head':'head'}
for s in 'lr':
    for a,b in (('clavicle','clav'),('upperarm','uarm'),('lowerarm','farm'),('hand','hand'),('thigh','thigh'),('calf','shin'),('foot','foot'),('ball','toe')): KEEP[f'{a}_{s}']=f'{b}_{s}'
    for f in ('index','middle','ring','pinky','thumb'):
        for i in '123': KEEP[f'{f}_0{i}_{s}']=f'hand_{s}'
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def nrm(v): return v/np.linalg.norm(v)
def frame(d,u): d=nrm(d);u=nrm(u-d*(u@d));return np.stack([d,u,np.cross(d,u)],1)

for t,c in CH.items():
    d=TargetService.get_default_macro_info_dict();d['gender'],d['age'],d['muscle'],d['weight'],d['proportions']=c['m'];d['cupsize']=.35
    d['race']={'asian':.5,'caucasian':.5,'african':0.}
    ob=HumanService.create_human(macro_detail_dict=d);rig=HumanService.add_builtin_rig(ob,'game_engine')
    TargetService.bake_targets(ob)
    me=ob.data;V=np.array([v.co for v in me.vertices]);gn=[g.name for g in ob.vertex_groups];B=list(rig.data.bones);bi={b.name:i for i,b in enumerate(B)}
    Wt=np.zeros((len(V),len(B)));grp={'body':set(),'helper-tights':set()}
    for v in me.vertices:
        for g in v.groups:
            n=gn[g.group]
            if n in bi: Wt[v.index,bi[n]]=g.weight
            elif n in grp and g.weight>.5: grp[n].add(v.index)
    Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-9)
    H=np.array([b.head_local for b in B]);par=[bi[b.parent.name] if b.parent else -1 for b in B]
    P=lambda n:H[bi[n]]
    R=[np.eye(3) for _ in B]
    for s,sg in (('l',1),('r',-1)):
        ad=nrm(np.array([sg*math.sin(math.radians(48)),0,-math.cos(math.radians(48))]))
        ud=P('lowerarm_'+s)-P('upperarm_'+s);fd=P('hand_'+s)-P('lowerarm_'+s);el=np.cross(ud,fd)          # Beugeachse Ellbogen
        Ru=frame(ad,np.cross(ad,[0,-1,0])*1.)@frame(ud,el).T
        # Beugeachse muss nach dem Drehen so liegen, dass Beugen nach vorn geht
        def fr(d0,ax): return frame(d0,ax)
        tgt=np.cross(ad,np.array([0,-1.,0]))
        Ru=fr(ad,tgt)@fr(ud,el).T; Rf=fr(ad,tgt)@fr(fd,el).T
        hf=P('middle_01_'+s)-P('hand_'+s);ac=P('index_01_'+s)-P('pinky_01_'+s)
        Rh=fr(ad,np.array([0,-1.,0]))@fr(hf,ac).T
        R[bi['upperarm_'+s]]=Ru;R[bi['hand_'+s]]=Rh
        # Unterarm: halbe Verdrehung zur Hand
        q=Rh@Rf.T;ang=math.atan2((np.cross(np.array([0,-1.,0]),q@np.array([0,-1.,0]))@ad),(np.array([0,-1.,0])@(q@np.array([0,-1.,0]))));R[bi['lowerarm_'+s]]=rot(ad,ang*.5)@Rf
        ax=nrm(ac);mid=P('middle_02_'+s)-P('middle_01_'+s);m3=P('middle_03_'+s)-P('middle_02_'+s);sgn=1 if np.cross(mid,m3)@ax>0 else -1
        full=(74,86,52) if s=='r' else (42,50,30)
        for f,k in (('index',.95),('middle',1.),('ring',1.03),('pinky',1.05)):
            acc=0
            for i in (1,2,3):
                nm=f'{f}_0{i}_{s}';cur=(P(f'{f}_02_{s}')-P(f'{f}_01_{s}'));acc+=math.radians(full[i-1])*k
                R[bi[nm]]=Rh@rot(ax*sgn,acc-math.radians(22))
        pn=np.cross(ax*sgn,nrm(hf)) # Richtung Handfläche
        for i,a in ((1,20),(2,45),(3,75)):
            th=nrm(P(f'thumb_02_{s}')-P(f'thumb_01_{s}'));axT=nrm(np.cross(th,pn*.8+-ax*.7+nrm(hf)*.2));R[bi[f'thumb_0{i}_{s}']]=Rh@rot(axT,math.radians(a if s=='r' else a*.45))
        # Beine gerade nach unten, Füße nach vorn
        for a,b_ in (('thigh','calf'),('calf','foot')):
            dd=P(f'{b_}_{s}')-P(f'{a}_{s}');R[bi[f'{a}_{s}']]=frame(np.array([sg*.05,0,-1.]),np.array([0,-1.,0]))@frame(dd,np.array([0,-1.,0])).T
    SL=np.ones(len(B));ST=np.ones(len(B))   # Länge / Dicke
    for b in B:
        n=b.name;i=bi[n]
        if n[:5] in('upper','lower'): ST[i]=c['arm']
        if n[:5] in('thigh','calf_'): ST[i]=c['leg'];SL[i]=c['legl']
        if n[:5] in('foot_','ball_'): SL[i]=ST[i]=c['foot']
        if n[:4]=='clav': SL[i]=c['sh'];ST[i]=1.
        if any(n.startswith(x) for x in('hand','index','middle','ring','pinky','thumb')): SL[i]=ST[i]=c['hand']
        if n in('spine_02','spine_03'): ST[i]=1+(c['sh']-1)*.7
    N=np.zeros_like(H);Mx=[None]*len(B)
    for i,b in enumerate(B):
        ax=nrm(np.array(b.tail_local)-H[i]);S=ST[i]*np.eye(3)+(SL[i]-ST[i])*np.outer(ax,ax);Mx[i]=R[i]@S
        p=par[i];N[i]=H[i] if p<0 else N[p]+Mx[p]@(H[i]-H[p])
    out=np.zeros_like(V)
    for i in range(len(B)):
        w=Wt[:,i:i+1]
        if w.any(): out+=w*((V-H[i])@Mx[i].T+N[i])
    names=['root','pelvis','spine','chest','neck','head']+[f'{x}_{s}' for s in'lr' for x in('clav','uarm','farm','hand','thigh','shin','foot','toe')]
    W2=np.zeros((len(V),len(names)));J=np.zeros((len(names),3))
    inv={}
    for b in B:
        k=names.index(KEEP[b.name]);W2[:,k]+=Wt[:,bi[b.name]]
        if k not in inv: inv[k]=1;J[k]=N[bi[b.name]]
    grip={s:(N[bi['index_02_'+s]]+N[bi['pinky_02_'+s]]+N[bi['index_01_'+s]]+N[bi['pinky_01_'+s]])/4 for s in 'lr'}
    # Flächen: Hülle (tights) für Rumpf/Beine/Arme, echter Körper für Hände, Füße, Hals
    fs={}
    for g,vs in grp.items(): fs[g]=[tuple(p.vertices) for p in me.polygons if all(v in vs for v in p.vertices)]
    gz=out[[i for i in grp['body']],2].min();out[:,2]-=gz;J[:,2]-=gz
    for s in grip: grip[s][2]-=gz
    np.savez(f'{OUT}/k_{t}.npz',V=out,W=W2,J=J,names=names,Fb=np.array(fs['body']),Ft=np.array(fs['helper-tights']),gl=grip['l'],gr=grip['r'])
    print(t,'Höhe',out[list(grp['body']),2].max(),'Kinnhöhe ca',J[5][2],len(fs['body']),len(fs['helper-tights']))
    bpy.data.objects.remove(ob);bpy.data.objects.remove(rig)
