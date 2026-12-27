# Schlagabtausch: Bewegungen per Code. Hände und Füße über Zwei-Knochen-IK, Umhang/Haare/Schal über eine kleine Seil-Simulation.
import numpy as np, math, bpy
from mathutils import Matrix
from form import nrm,sm
FPS=30;rad=math.radians
def Rx(a): c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def ypr(v): y,p,r=[rad(x) for x in v];return Rz(y)@Rx(p)@Ry(r)     # Drehung links, Neigung vor, Neigung zur Seite
def frame(d,u): d=nrm(d);u=np.asarray(u,float);u=nrm(u-d*(u@d));return np.stack([d,u,np.cross(d,u)],1)
def mini(a,b):
    a,b=nrm(a),nrm(b);v=np.cross(a,b);c=a@b
    if c<-.9999: return Rx(math.pi)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
SG={'l':1,'r':-1}
# Pose: pel (rechts/links, vor, hoch) in Beinlängen; prot/ch/hd = (Drehung, Neigung vor, Seite) in Grad
# R/L = Handziel ab Schulter (außen, vor, hoch) in Armlängen; Wd = Waffenrichtung (außen, vor, hoch); Lw = linke Hand an der Waffe
# fR/fL = Fuß (außen, vor, hoch, Zehen runter in Grad)
NULL=dict(pel=(0,0,-.04),prot=(0,0,0),sp=(0,0,0),ch=(0,0,0),hd=(0,0,0),R=(.3,.2,-.8),L=(.3,.2,-.8),Wd=(0,1,.1),fR=(.05,-.12,0,0),fL=(.05,.12,0,0),Lw=0.,eR=(.7,-.6,-.5),eL=(.7,-.6,-.5))
WACHE={
 'p':dict(pel=(0,.0,-.15),prot=(-24,10,0),ch=(-10,10,0),hd=(28,-12,0),R=(.05,.62,-.28),Wd=(-.25,.85,.45),L=(-.05,.72,-.12),fR=(.16,-.30,0,0),fL=(.10,.26,0,0)),
 'n':dict(pel=(0,0,-.10),prot=(-26,4,0),ch=(-12,4,0),hd=(34,-4,0),R=(.22,.10,-.70),Wd=(-.22,1,.06),L=(.10,.62,-.38),fR=(.12,-.30,0,0),fL=(.08,.24,0,0)),
 'b':dict(pel=(0,0,-.05),prot=(-10,2,0),ch=(-6,2,0),hd=(14,2,0),R=(.42,.66,-.26),Wd=(-.02,.26,.96),L=(.10,.55,-.52),fR=(.06,-.14,0,0),fL=(.04,.12,0,0)),
 'r':dict(pel=(0,0,-.14),prot=(-16,6,0),ch=(-8,4,0),hd=(20,-4,0),R=(.10,.30,-.66),Wd=(-.14,1,.02),L=(0,.6,-.5),Lw=.36,fR=(.22,-.24,0,0),fL=(.20,.20,0,0)),
 'q':dict(pel=(0,0,-.06),prot=(-22,0,2),ch=(-10,0,-2),hd=(28,2,0),R=(.12,.55,-.42),Wd=(-.25,.78,.58),L=(.55,.05,-.62),fR=(.08,-.22,0,0),fL=(.03,.20,0,0)),
 'k':dict(pel=(0,0,-.05),prot=(-12,-2,0),ch=(-6,0,0),hd=(16,2,0),R=(.20,.50,-.50),Wd=(-.10,.42,.90),L=(.42,.18,-.68),fR=(.14,-.14,0,0),fL=(.12,.14,0,0))}
def K(t,**k): return (t,k)
CLIPS={
 'p':{'schlag':(.38,[K(0,ch=(-34,-4,0),R=(.35,-.15,.45),Wd=(.1,-.3,.95),L=(.0,.85,.0)),K(.07,ch=(26,20,0),prot=(-8,14,0),R=(-.05,.96,.06),Wd=(-.1,1,.1),L=(.4,-.1,-.5),pel=(0,.10,-.17)),K(.17,ch=(30,24,0),R=(-.32,.75,-.40),Wd=(-.5,.7,-.5),L=(.4,-.2,-.5),pel=(0,.10,-.18)),K(.38)]),
      'spezial':(.60,[K(0),K(.07,prot=(0,14,0),ch=(0,16,0),hd=(0,-14,0),R=(-.42,.56,-.12),Wd=(0,.1,1),L=(-.42,.56,-.16),pel=(0,0,-.24)),K(.34,prot=(0,14,0),ch=(0,16,0),hd=(0,-14,0),R=(-.42,.56,-.12),Wd=(0,.1,1),L=(-.42,.56,-.16),pel=(0,0,-.24)),K(.60)]),
      'ulti':(1.0,[K(0),K(.10,prot=(0,6,0),ch=(0,8,0),hd=(0,-8,0),R=(-.44,.56,.02),Wd=(0,0,1),L=(-.40,.60,-.10),pel=(0,0,-.20)),K(.45,prot=(0,6,0),ch=(0,8,0),hd=(0,-8,0),R=(-.44,.56,.02),Wd=(0,0,1),L=(-.40,.60,-.10),pel=(0,0,-.24)),K(.62,prot=(0,-6,0),ch=(0,-10,0),hd=(0,4,0),R=(.80,.35,.25),Wd=(.4,.5,.7),L=(.80,.35,.25),pel=(0,0,-.10)),K(1.0)])},
 'n':{'schlag':(.50,[K(0,pel=(0,-.02,-.08),prot=(-30,-6,0),fL=(.02,.35,.32,-10),L=(.5,-.1,-.5)),K(.09,pel=(0,.10,-.03),prot=(6,-20,0),ch=(14,-10,0),hd=(-10,18,0),fL=(-.05,1.02,.62,-35),R=(.45,-.25,-.55),L=(.6,.2,-.2)),K(.20,pel=(0,.10,-.03),prot=(6,-18,0),ch=(14,-8,0),hd=(-10,16,0),fL=(-.05,.98,.52,-30),R=(.45,-.25,-.55),L=(.6,.2,-.2)),K(.34,fL=(.05,.42,.08,0),pel=(0,.04,-.10)),K(.50)]),
      'spezial':(.80,[K(0,pel=(0,0,-.26),prot=(-20,24,0),R=(.3,-.3,-.5)),K(.10,pel=(0,0,.02),prot=(-10,10,0),fR=(.1,-.45,.30,50),fL=(.05,.30,.45,20),R=(.35,-.1,.55),Wd=(-.1,.75,-.6),L=(.6,.3,.3)),K(.60,pel=(0,0,.0),prot=(0,34,0),fR=(.1,-.50,.40,60),fL=(.05,.25,.45,20),R=(.0,.55,.30),Wd=(-.1,.75,-.62),L=(.6,-.2,.4)),K(.74,pel=(0,.0,-.34),prot=(0,34,0),R=(.0,.75,-.35),Wd=(-.1,1,-.14),fR=(.2,-.40,0,20),fL=(.15,.35,0,0)),K(.80,pel=(0,.0,-.32),prot=(0,30,0),R=(.0,.70,-.40),Wd=(-.1,1,-.10),fR=(.2,-.40,0,20),fL=(.15,.35,0,0))]),
      'ulti':(1.45,[K(0),K(.10,pel=(0,0,.02),prot=(0,-6,24),ch=(0,0,-18),fL=(.98,.10,.78,-10),fR=(-.10,0,0,18),R=(.75,.1,.1),Wd=(.8,.3,.2),L=(.3,.5,-.1),hd=(20,0,-10)),K(1.25,pel=(0,0,.02),prot=(0,-6,24),ch=(0,0,-18),fL=(.98,.10,.78,-10),fR=(-.10,0,0,18),R=(.75,.1,.1),Wd=(.8,.3,.2),L=(.3,.5,-.1),hd=(20,0,-10)),K(1.45)])},
 'b':{'schlag':(.34,[K(0,ch=(-22,0,0),R=(.25,.35,-.05),Wd=(0,.75,.65),L=(.0,.7,-.2)),K(.06,ch=(16,10,0),R=(-.05,.92,-.02),Wd=(-.05,1,.08),L=(.35,.2,-.4),pel=(0,.08,-.07)),K(.15,ch=(14,8,0),R=(-.02,.86,-.06),Wd=(-.05,1,.20),L=(.35,.2,-.4),pel=(0,.06,-.07)),K(.34)]),
      'spezial':(.60,[K(0,ch=(-46,0,0),R=(.65,.0,-.05),Wd=(.9,.2,.4),L=(-.3,.6,-.1)),K(.12,ch=(24,8,0),R=(-.05,.92,.0),Wd=(-.3,1,.1),L=(.75,.2,.0),pel=(0,.08,-.08)),K(.26,ch=(46,8,0),R=(-.45,.75,.0),Wd=(-.9,.5,.2),L=(.85,-.05,.05),pel=(0,.06,-.09)),K(.60)]),
      'ulti':(1.6,[K(0),K(.10,prot=(-24,4,0),ch=(-10,6,0),hd=(30,0,0),pel=(0,.05,-.14),R=(-.02,.66,-.18),Wd=(-.12,1,.02),Lw=-.42,fR=(.12,-.42,0,0),fL=(.08,.30,0,0)),K(1.42,prot=(-24,0,0),ch=(-10,2,0),hd=(30,2,0),pel=(0,-.02,-.12),R=(-.02,.66,-.18),Wd=(-.12,1,.02),Lw=-.42,fR=(.12,-.42,0,0),fL=(.08,.30,0,0)),K(1.6)])},
 'r':{'schlag':(.62,[K(0,pel=(0,.03,-.16),R=(.10,.34,-.62)),K(.05,pel=(0,-.12,-.16),prot=(-22,-8,0),ch=(-14,-10,0),hd=(26,8,0),R=(.20,.02,-.50),Wd=(-.12,1,.42)),K(.20,pel=(0,-.09,-.17),prot=(-20,-2,0),ch=(-12,-4,0),R=(.18,.10,-.56),Wd=(-.12,1,.24)),K(.62)]),
      'spezial':(.80,[K(0,pel=(0,0,-.02),prot=(-10,-10,0),fR=(.22,.10,.45,0),R=(.35,.2,.35),Wd=(0,.5,.85),L=(.4,.3,.5),Lw=0),K(.09,pel=(0,.04,-.36),prot=(0,30,0),ch=(0,20,0),hd=(0,-24,0),fR=(.28,.12,0,0),fL=(.26,-.10,0,0),R=(.34,.62,-.30),Wd=(.25,1,-.10),L=(-.02,.80,-.72),Lw=0),K(.42,pel=(0,.04,-.36),prot=(0,30,0),ch=(0,20,0),hd=(0,-24,0),fR=(.28,.12,0,0),fL=(.26,-.10,0,0),R=(.34,.62,-.30),Wd=(.25,1,-.10),L=(-.02,.80,-.72),Lw=0),K(.80)]),
      'ulti':(1.3,[K(0),K(.14,ch=(20,-10,0),hd=(0,-20,0),L=(.15,.25,.95),Lw=0,pel=(0,0,-.08)),K(.70,ch=(20,-12,0),hd=(0,-22,0),L=(.12,.15,.97),Lw=0,pel=(0,0,-.07)),K(.88,ch=(8,22,0),prot=(-8,16,0),hd=(6,-14,0),L=(.05,.92,-.30),Lw=0,pel=(0,.08,-.24)),K(1.05,ch=(8,20,0),prot=(-8,14,0),hd=(6,-12,0),L=(.05,.90,-.32),Lw=0,pel=(0,.08,-.23)),K(1.3)])},
 'q':{'schlag':(.32,[K(0,ch=(-44,0,0),R=(.45,.10,.45),Wd=(.5,-.2,.85),L=(.2,.6,-.2)),K(.07,ch=(18,10,0),R=(-.05,.90,.02),Wd=(-.2,1,.05),L=(.6,-.1,-.4),pel=(0,.10,-.10)),K(.15,ch=(38,12,0),R=(-.50,.62,-.40),Wd=(-.9,.4,-.35),L=(.7,-.2,-.35),pel=(0,.10,-.11)),K(.32)]),
      'spezial':(.50,[K(0,prot=(-40,10,0),ch=(-20,6,0),hd=(44,-6,0),R=(.35,-.20,-.10),Wd=(-.2,1,.1),L=(.0,.8,-.1),pel=(0,-.04,-.16)),K(.10,prot=(-4,20,0),ch=(20,10,0),hd=(-8,-18,0),R=(-.02,.97,.0),Wd=(-.05,1,.0),L=(.6,-.5,-.2),pel=(0,.22,-.24),fL=(.05,.55,0,0),fR=(.10,-.50,0,20)),K(.24,prot=(-4,20,0),ch=(20,10,0),hd=(-8,-18,0),R=(-.02,.95,-.02),Wd=(-.05,1,.0),L=(.6,-.5,-.2),pel=(0,.20,-.23),fL=(.05,.55,0,0),fR=(.10,-.50,0,20)),K(.50)]),
      'ulti':(1.0,[K(0,ch=(-44,0,0),R=(.45,.10,.45),Wd=(.5,-.2,.85)),K(.10,ch=(36,10,0),R=(-.45,.68,-.30),Wd=(-.9,.5,-.3),L=(.7,-.2,-.3),pel=(0,.06,-.10)),K(.26,ch=(40,4,0),R=(-.40,.45,.35),Wd=(-.8,.1,.7),L=(.7,-.2,-.3)),K(.36,ch=(-34,10,0),R=(.55,.60,-.35),Wd=(.9,.5,-.3),L=(.3,.5,-.2),pel=(0,.08,-.12)),K(.50,ch=(0,-14,0),hd=(0,6,0),R=(.12,.15,.92),Wd=(0,-.1,1),L=(.5,.0,-.5),pel=(0,0,-.02)),K(.60,ch=(0,24,0),prot=(-10,14,0),R=(-.02,.85,-.42),Wd=(-.05,.85,-.55),L=(.6,-.4,-.2),pel=(0,.12,-.22)),K(.74,ch=(0,22,0),prot=(-10,14,0),R=(-.02,.84,-.44),Wd=(-.05,.85,-.55),L=(.6,-.4,-.2),pel=(0,.12,-.22)),K(1.0)])},
 'k':{'schlag':(.56,[K(0,ch=(-46,-4,0),prot=(-30,0,0),hd=(50,0,0),R=(.60,-.10,.50),Wd=(.5,-.3,.8),L=(.1,.6,-.3)),K(.09,ch=(16,18,0),prot=(4,10,0),hd=(-8,-12,0),R=(-.05,.90,-.05),Wd=(-.3,.95,.05),L=(.6,-.1,-.4),pel=(0,.12,-.14)),K(.21,ch=(38,20,0),prot=(8,12,0),hd=(-20,-12,0),R=(-.45,.65,-.50),Wd=(-.9,.35,-.5),L=(.7,-.2,-.35),pel=(0,.12,-.15)),K(.56)]),
      'spezial':(.90,[K(0),K(.14,ch=(0,-12,0),hd=(0,-12,0),R=(.15,.35,.80),Wd=(0,.05,1),L=(.70,.35,.25),pel=(0,0,.0)),K(.55,ch=(0,-14,0),hd=(0,-14,0),R=(.15,.32,.84),Wd=(0,.05,1),L=(.74,.32,.30),pel=(0,0,.01)),K(.90)]),
      'ulti':(1.1,[K(0,ch=(0,20,0),hd=(0,10,0),R=(-.1,.60,-.45),L=(-.1,.60,-.45),pel=(0,0,-.22)),K(.18,ch=(0,-18,0),prot=(0,-6,0),hd=(0,-10,0),R=(.85,.15,.20),Wd=(.5,.2,.85),L=(.85,.15,.15),pel=(0,0,-.10),fR=(.28,-.06,0,0),fL=(.28,.06,0,0)),K(.70,ch=(0,-20,0),prot=(0,-6,0),hd=(0,-14,0),R=(.86,.12,.26),Wd=(.5,.2,.85),L=(.86,.12,.22),pel=(0,0,-.09),fR=(.28,-.06,0,0),fL=(.28,.06,0,0)),K(1.1)])}}
HIT=(.32,[K(0),K(.05,prot=(6,-14,4),ch=(10,-22,6),hd=(-6,-20,8),pel=(0,-.10,-.10),L=(.5,.35,.0)),K(.14,prot=(4,-10,3),ch=(8,-14,4),hd=(-4,6,4),pel=(0,-.08,-.12),L=(.5,.35,-.1)),K(.32)])
TOD=(.95,[K(0),K(.08,prot=(8,-18,4),ch=(10,-26,6),hd=(0,-26,8),pel=(0,-.16,-.10),R=(.7,.3,.2),L=(.7,.3,.25),Lw=0),
   K(.34,prot=(12,-48,6),ch=(8,-14,4),hd=(0,6,6),pel=(0,-.55,-.50),R=(.8,.2,.35),L=(.8,.25,.4),Lw=0,fR=(.15,-.02,0,-20),fL=(.10,.30,.05,-25)),
   K(.52,prot=(14,-84,4),ch=(4,-6,2),hd=(10,-4,6),pel=(0,-.80,-.86),R=(.85,.1,.25),Wd=(.9,.3,.2),L=(.9,.05,.3),Lw=0,fR=(.22,.10,.0,-30),fL=(.14,.10,.16,-20)),
   K(.62,prot=(14,-80,4),ch=(4,2,2),hd=(12,8,6),pel=(0,-.80,-.82),R=(.85,.1,.15),Wd=(.9,.3,.2),L=(.9,.05,.2),Lw=0,fR=(.24,.10,.02,-35),fL=(.16,.10,.10,-20)),
   K(.95,prot=(14,-86,4),ch=(4,-4,2),hd=(14,-4,8),pel=(0,-.80,-.87),R=(.88,.1,.1),Wd=(.9,.3,.1),L=(.92,.05,.12),Lw=0,fR=(.26,.10,.02,-40),fL=(.18,.12,.04,-30))])
def sieg(t):
    a=dict(pel=(0,0,-.02),prot=(-8,-4,0),ch=(-6,-8,0),hd=(12,-6,0),R=(.18,.18,.95),Wd=(0,.05,1),L=(.42,.0,-.52),eL=(1,-.5,.2),Lw=0,fR=(.12,-.08,0,0),fL=(.10,.10,0,0))
    b=dict(a,R=(.20,.16,.90),pel=(0,0,-.05));return (1.3,[K(0),K(.16,pel=(0,0,-.20),R=(.1,.6,-.4),Lw=0),K(.36,**a),K(.8,**b),K(1.3,**a)])

class Rig:
    def __init__(s,t,P,PAR,names):
        s.t=t;s.P=P;s.PAR=PAR;s.names=names;s.legL=np.linalg.norm(P['thigh_l']-P['shin_l'])+np.linalg.norm(P['shin_l']-P['foot_l']);s.armL=np.linalg.norm(P['uarm_l']-P['farm_l'])+np.linalg.norm(P['farm_l']-P['hand_l'])
        s.order=[];
        def go(n):
            s.order.append(n);[go(c) for c in names if PAR.get(c)==n]
        go('root')
    def pose(s,q):
        P=s.P;R={'root':np.eye(3)};X={'root':P['root'].copy()}
        A=s.legL;yaw=lambda v:np.array([v[0],-v[1],v[2]])
        R['pelvis']=ypr(q['prot']);X['pelvis']=P['pelvis']+yaw(q['pel'])*A
        at=lambda n:X[s.PAR[n]]+R[s.PAR[n]]@(P[n]-P[s.PAR[n]])
        X['spine']=at('spine');R['spine']=R['pelvis']@ypr(np.array(q['sp'])+np.array(q['ch'])*.45);X['chest']=at('chest');R['chest']=R['pelvis']@ypr(np.array(q['sp'])+np.array(q['ch']))
        X['neck']=at('neck');R['neck']=R['chest']@ypr(np.array(q['hd'])*.4);X['head']=at('head');R['head']=R['chest']@ypr(np.array(q['hd']))
        for d in 'rl':
            sg=SG[d];c,u,fa,h='clav_'+d,'uarm_'+d,'farm_'+d,'hand_'+d;tg=np.array(q[d.upper()],float)
            up=np.clip(tg[2]+.1,0,1);R[c]=R['chest']@Ry(-sg*rad(26)*up)@Rz(-sg*rad(10)*max(0,tg[1]-.6)*2);X[c]=at(c);X[u]=at(u)
            T=X[u]+R['chest']@np.array([sg*tg[0],-tg[1],tg[2]])*s.armL
            if d=='l' and abs(q['Lw'])>.01:
                k=min(1,abs(q['Lw'])/.3);gw=X['weapon']+R['hand_r']@np.array([0,-q['Lw'],-.14 if s.t=='r' else 0])*s.sk;T=T*(1-k)+(gw-R['chest']@np.array([0,0,0]))*k
            a=np.linalg.norm(P[fa]-P[u]);b=np.linalg.norm(P[h]-P[fa]);v=T-X[u];D=np.clip(np.linalg.norm(v),abs(a-b)+.02,(a+b)*.985);v=nrm(v);e=q['e'+d.upper()];pol=R['chest']@np.array([sg*e[0],-e[1],e[2]]);pol=nrm(pol-v*(pol@v))
            ca=(a*a+D*D-b*b)/(2*a*D);E=X[u]+v*a*ca+pol*a*math.sqrt(max(0,1-ca*ca));H=X[u]+v*D;d0=nrm(P[fa]-P[u]);f0=nrm(P[h]-P[fa]);back=np.array([0,1.,0])
            R[u]=frame(E-X[u],pol)@frame(d0,back).T;R[fa]=frame(H-E,pol)@frame(f0,back).T;X[fa]=E;X[h]=H;fd=nrm(H-E)
            if d=='r':
                w=np.array(q['Wd'],float);w=nrm(np.array([sg*w[0],-w[1],w[2]]));w2=nrm(w-fd*(w@fd)*.0)
                # Faustachse = Waffenrichtung, Finger grob in Unterarmrichtung
                R[h]=frame(w2,fd if abs(fd@w2)<.97 else fd+np.array([0,0,-.3]))@frame(np.array([0,-1.,0]),f0).T;X['weapon']=X[h]+R[h]@(P['weapon']-P[h])
            else: R[h]=R[fa].copy()
        for d in'lr':
            sg=SG[d];h,k,fo,to='thigh_'+d,'shin_'+d,'foot_'+d,'toe_'+d;X[h]=at(h);f=np.array(q['f'+d.upper()],float);T=P[fo]+np.array([sg*f[0],-f[1],f[2]])*A;pit=rad(f[3])
            if pit>0: T=T+np.array([0,0,1])*(P[fo][1]-P[to][1])*math.sin(pit)   # auf den Ballen
            a=np.linalg.norm(P[k]-P[h]);b=np.linalg.norm(P[fo]-P[k]);v=T-X[h];D=np.clip(np.linalg.norm(v),.15*A,(a+b)*.995);v=nrm(v);pol=Rz(rad(q['prot'][0])*.5)@np.array([sg*.18,-1,0.25]);pol=nrm(pol-v*(pol@v));ca=(a*a+D*D-b*b)/(2*a*D)
            E=X[h]+v*a*ca+pol*a*math.sqrt(max(0,1-ca*ca));H=X[h]+v*D;fw=np.array([0,-1.,0]);R[h]=frame(E-X[h],pol)@frame(P[k]-P[h],fw).T;R[k]=frame(H-E,pol)@frame(P[fo]-P[k],fw).T;X[k]=E;X[fo]=H
            R[fo]=Rz(sg*rad(8))@Rx(pit);R[to]=Rz(sg*rad(8))@Rx(max(-.5,min(0,pit))*.0+(0 if pit<=0 else 0));X[to]=at(to)
        for n in s.order:
            if n not in R: R[n]=R[s.PAR[n]].copy();X[n]=X[s.PAR[n]]+R[s.PAR[n]]@(P[n]-P[s.PAR[n]])
        return R,X
    def kette(s,Rs,Xs,loop,wind,steif):
        P=s.P;N=len(Rs);dt=1/FPS
        for ch,end,st in ((['cape1','cape2','cape3'],'cape_e',.05),(['tl1','tl2'],'tl_e',steif),(['tr1','tr2'],'tr_e',steif)):
            par=s.PAR[ch[0]];pts=ch+[end];off=[P[a]-P[par] for a in pts];ln=[np.linalg.norm(P[pts[i+1]]-P[pts[i]]) for i in range(len(ch))]
            if ln[0]<.08: continue
            rest=lambda i,j:Xs[i][par]+Rs[i][par]@off[j];p=[rest(0,j) for j in range(len(pts))];v=[np.zeros(3) for _ in pts];seq=(list(range(N-1))*3+[N-1]) if loop else [0]*12+list(range(N))
            res={}
            for z_,i in enumerate(seq):
                for sub in(0,1):
                    p[0]=rest(i,0)
                    for j in range(1,len(pts)):
                        old=p[j].copy();fl=.35*math.sin(z_*.9+j*1.1)*np.linalg.norm(wind);acc=np.array([0,0,-9.8*.9])+wind*(1+.25*j)+np.array([fl*.5,fl*.2,fl*.6]);v[j]=v[j]*.86+acc*dt/2;n=p[j]+v[j]*dt/2;n+=(rest(i,j)-n)*st
                        yb=Xs[i]['pelvis'][1]+(P[pts[j]][1]-P['pelvis'][1])*.62
                        lie=Xs[i]['pelvis'][2]<P['pelvis'][2]*.5
                        if n[1]<yb and not lie: n[1]=yb
                        n[2]=max(n[2],.03);d=n-p[j-1];n=p[j-1]+nrm(d)*ln[j-1];v[j]=(n-old)/(dt/2);p[j]=n
                res[i]=[x.copy() for x in p]
            if loop: res[N-1]=res[0]
            for i in range(N):
                Rp=Rs[i][par]
                for j,n in enumerate(ch): d0=P[pts[j+1]]-P[n];Rs[i][n]=mini(Rp@d0,res[i][j+1]-res[i][j])@Rp;Xs[i][n]=res[i][j]
def misch(a,b,k):
    o={}
    for n in a: o[n]=np.array(a[n],float)*(1-k)+np.array(b[n],float)*k if n!='Lw' else a[n]*(1-k)+b[n]*k
    return o
def alle(t,arm,P,PAR,names,tip):
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    s=Rig(t,P,PAR,names);s.sk=1.;W=dict(NULL);W.update(WACHE[t]);schw={'p':.9,'n':1.,'b':.8,'r':1.5,'q':.85,'k':1.25}[t]
    def poses(dur,keys):
        ks=[(a,{**W,**b}) for a,b in keys];out=[]
        for i in range(round(dur*FPS)+1):
            x=min(i/FPS,dur);j=max(k for k in range(len(ks)) if ks[k][0]<=x+1e-6)
            if j==len(ks)-1: out.append(ks[-1][1]);continue
            u=(x-ks[j][0])/(ks[j+1][0]-ks[j][0]);out.append(misch(ks[j][1],ks[j+1][1],1-(1-u)**2.2 if j==0 else u*u*(3-2*u)))
        return out
    def idle():
        n=round(1.8*schw*FPS);o=[]
        for i in range(n+1):
            a=i/n*2*math.pi;q={k:np.array(v,float) if k!='Lw' else v for k,v in W.items()};b=math.sin(a);c=math.sin(a-.7);q['pel']=q['pel']+[.012*math.sin(a),0,-.012*(1+b)];q['ch']=q['ch']+[1.5*c,-2.4*b,0];q['hd']=q['hd']+[-1.5*c,1.8*c,1.2*math.sin(a)]
            q['R']=q['R']+[0,.012*c,.026*b];q['L']=q['L']+[.012*b,.02*c,.030*c]
            if t=='p': q['Wd']=q['Wd']+[.12*math.sin(2*a),0,.10*b]
            if t in'bk': q['Wd']=q['Wd']+[.03*c,.03*b,0]
            o.append(q)
        return o
    lauf={'p':(.50,.42,16),'n':(.54,.44,12),'b':(.58,.30,8),'r':(.76,.30,8),'q':(.54,.40,10),'k':(.66,.36,6)}[t]
    def gehen(dx,dy):   # dx: seitlich (+ = links der Figur), dy: vor
        T_,Am,lean=lauf;n=round(T_*FPS);Am=Am*(1 if dy>0 else .72);o=[];du=.40 if t not in'rk' else .52
        for i in range(n+1):
            f=i/n;q={k:np.array(v,float) if k!='Lw' else v for k,v in W.items()}
            for d,ph in(('r',0.),('l',.5)):
                sg=SG[d];g=(f+ph)%1
                if g<du: k=1-2*g/du;h=0;pt=22*sm(.65,1,g/du) if dy>0 else 8*sm(.7,1,g/du)
                else:
                    u=(g-du)/(1-du);k=-1+2*(u*u*(3-2*u));h=math.sin(math.pi*u)*(.30 if dy>0 else .15)*(1.0 if t not in 'rb' else .7);pt=(46*math.sin(math.pi*min(1,u*1.3))**1. if dy>0 and u<.77 else 10*math.sin(math.pi*u))-14*sm(.75,1,u)*(dy>0)
                q['f'+d.upper()]=np.array([sg*dx*k*Am*.8+.07,dy*k*Am,h,pt])
            a=2*math.pi*f;up=abs(math.sin(a+.4)) ;q['pel']=np.array([.02*math.sin(a),.02*dy,-.11+.055*up]);q['prot']=np.array([W['prot'][0]*(.25 if dy>0 else .6)+12*math.cos(a)*abs(dy),lean*dy*.9+(3 if dy<=0 else 0),dx*7])
            q['ch']=np.array([W['ch'][0]*.4-16*math.cos(a)*abs(dy),lean*.35*dy,0]);q['hd']=np.array([-(q['prot'][0]+q['ch'][0])*.95,-lean*1.05*dy,-dx*4])
            sw=math.cos(a);q['L']=np.array(W['L'],float)*.45+np.array([.25,.15+.42*sw*(1 if dy>0 else .4),-.42+.12*abs(sw)])*.55;q['R']=q['R']+[0,-.07*sw,.03*math.sin(2*a)]
            if t=='r': q['L']=np.array(W['L'],float)
            if t=='n' and dy>0: q['Wd']=np.array([-.14,1,.02])
            o.append(q)
        s.v=2*Am*s.legL/(du*T_);return o
    def luft():
        n=18;o=[]
        for i in range(n+1): a=i/n*2*math.pi;q=dict(W);q.update(pel=(0,0,.02),prot=(W['prot'][0]*.5,8,0),fL=(.06,.22,.34+.02*math.sin(a),24),fR=(.08,-.28,.20-.02*math.sin(a),42),L=(.62,.15,.10+.04*math.sin(a)));o.append(q)
        return o
    C=CLIPS[t];L=[('stehen',idle(),1,(0,0,0)),('vor',gehen(0,1),1,(0,15,2)),('zurueck',gehen(0,-1),1,(0,-3,1)),('links',gehen(1,0),1,(-8,3,1)),('rechts',gehen(-1,0),1,(8,3,1)),('luft',luft(),1,(0,2,9))]
    gehen(0,1);print(t,'Schrittempo',round(s.v,2))
    for n in('schlag','spezial','ulti'): L.append((n,poses(*C[n]),0,(0,3,0)))
    L+=[('treffer',poses(*HIT),0,(0,-6,0)),('tod',poses(*TOD),0,(0,2,0)),('sieg',poses(*sieg(t)),0,(3,4,0))]
    if t=='b':
        q=C['ulti'][1][1][1];n=12;o=[]
        for i in range(n+1): a=i/n*2*math.pi;x={**W,**q};x['pel']=np.array(x['pel'])+[0,.012*math.sin(a),.006*math.sin(2*a)];x['ch']=np.array(x['ch'])+[0,1.5*math.sin(a),0];o.append(x)
        L.append(('halten',o,1,(0,14,2)))
    pb=arm.pose.bones
    for b in pb: b.rotation_mode='QUATERNION'
    for name,ps,loop,wind in L:
        RX=[s.pose(q) for q in ps];Rs=[r for r,_ in RX];Xs=[x for _,x in RX]
        if loop: Rs[-1],Xs[-1]=dict(Rs[0]),dict(Xs[0])
        s.kette(Rs,Xs,loop,np.array(wind,float),.10 if t in'bq' else .04)
        act=bpy.data.actions.new(name);arm.animation_data_create();arm.animation_data.action=act;last={}
        for i,(R,X) in enumerate(zip(Rs,Xs)):
            for n in names:
                if n in('root','tip','weapon'): continue
                l=R[PAR[n]].T@R[n];qn=Matrix(l.tolist()).to_quaternion()
                if n in last and last[n].dot(qn)<0: qn.negate()
                last[n]=qn.copy();pb[n].rotation_quaternion=qn;pb[n].keyframe_insert('rotation_quaternion',frame=i)
            pb['pelvis'].location=(X['pelvis']-P['pelvis']).tolist();pb['pelvis'].keyframe_insert('location',frame=i)
        act.use_fake_user=True
