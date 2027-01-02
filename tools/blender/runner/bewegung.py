# Bewegungen als Winkelkurven. Alle Knochen haben Weltachsen: x = nicken (negativ = Bein/Arm nach vorn, Oberkörper nach hinten),
# y = zur Seite kippen, z = drehen. Winkel in Grad.
import bpy,math
import numpy as np
from mathutils import Euler,Matrix,Vector
S=math.sin;C=math.cos;TAU=math.tau
def lr(f):
    """f(k,phase) je Seite; rechts läuft eine halbe Runde versetzt"""
    return f
def lauf(t):
    w=t*TAU;P={};P['pelvis']=(10,0,8*S(w));P['spine']=(8,0,-7*S(w));P['chest']=(8,3*S(w),-12*S(w));P['head']=(-20+3*C(2*w),0,10*S(w))
    for k,q,f in((1,'L',w),(-1,'R',w+math.pi)):
        P['thigh.'+q]=(-22+58*C(f),0,0);P['shin.'+q]=(18+92*max(0,S(f+.25))**1.3,0,0);P['foot.'+q]=(-8+34*max(0,C(f-.2)),0,0)
        P['uarm.'+q]=(8-52*C(f),-k*16,0);P['farm.'+q]=(-72-16*C(f),0,k*10);P['hand.'+q]=(0,0,0)
        P['ohr.'+q]=(0,k*(16+12*C(2*w-.8)),k*26);P['ohr2.'+q]=(0,k*(8+18*C(2*w-1.7)),k*22)
    z=8*C(2*w-.9);P['zip1']=(46+z,0,5*S(w));P['zip2']=(18+14*C(2*w-1.9),0,8*S(w-.6));P['zip3']=(10+20*C(2*w-2.9),0,10*S(w-1.2));P['hut1']=(-14+9*C(2*w-1.2),0,0);P['hut2']=(-12+15*C(2*w-2.2),0,0)
    return P,.050*abs(S(w+.35)),True
def stand(t):
    w=t*TAU;a=S(w);b=S(2*w);P={'pelvis':(2,0,0),'spine':(2+1.5*a,0,0),'chest':(1+2*a,0,0),'head':(-3-2*a,4*S(w+.6),8*S(w))}
    for k,q in((1,'L'),(-1,'R')): P['uarm.'+q]=(4+3*a,-k*(4+2*a),0);P['farm.'+q]=(-22-3*a,0,0);P['thigh.'+q]=(-4,-k*5,0);P['shin.'+q]=(6,0,0);P['foot.'+q]=(-2,k*5,k*14);z=max(0,1-abs(t-.55)*14)*(k>0);P['ohr.'+q]=(0,k*(-4+4*a),0);P['ohr2.'+q]=(0,k*(-6+5*b+26*z),0)
    P['zip1']=(6+2*a,0,0);P['zip2']=(2+3*a,0,0);P['zip3']=(4*a,0,0);P['hut1']=(2*a,2*S(w+1),0);P['hut2']=(4*a,5*S(w+.5),0);return P,0,True
def sprung(t):
    w=t*TAU;f=S(w);P={'pelvis':(14,0,0),'spine':(6,0,0),'chest':(4,0,0),'head':(-22,0,0),'thigh.L':(-88+4*f,0,0),'shin.L':(70,0,0),'foot.L':(14,0,0),'thigh.R':(18-5*f,0,0),'shin.R':(78,0,0),'foot.R':(30,0,0),'uarm.L':(40,-62+6*f,0),'farm.L':(-40,0,0),'uarm.R':(-96,48-6*f,0),'farm.R':(-36,0,0)}
    for k,q in((1,'L'),(-1,'R')): P['ohr.'+q]=(0,-k*(26+5*f),k*10);P['ohr2.'+q]=(0,-k*(22+9*S(w-.8)),k*8)
    P['zip1']=(74+6*f,0,0);P['zip2']=(16+10*S(w-.7),0,0);P['zip3']=(8+14*S(w-1.4),0,0);P['hut1']=(16,0,0);P['hut2']=(20+8*f,0,0);return P,.10,False
def rutsch(t):
    w=t*TAU;f=S(w);P={'pelvis':(-52,0,10),'spine':(12,0,0),'chest':(14,0,-6),'head':(34,0,0),'thigh.L':(-44+2*f,0,0),'shin.L':(8,0,0),'foot.L':(-14,0,0),'thigh.R':(-64,10,0),'shin.R':(98,0,0),'foot.R':(0,0,0),'uarm.L':(64,-52,0),'farm.L':(-24,0,0),'uarm.R':(-50,58+5*f,0),'farm.R':(-30,0,0)}
    for k,q in((1,'L'),(-1,'R')): P['ohr.'+q]=(0,k*(22+5*f),k*34);P['ohr2.'+q]=(0,k*(14+8*S(w-.8)),k*22)
    P['zip1']=(92,0,0);P['zip2']=(14+6*f,0,0);P['zip3']=(10+8*f,0,0);P['hut1']=(-22,0,0);P['hut2']=(-20+6*f,0,0);return P,0,True
def e(t): return t*t*(3-2*t)
def misch(A,B,x): return {b:tuple(a*(1-x)+c*x for a,c in zip(A.get(b,(0,0,0)),B.get(b,(0,0,0)))) for b in set(A)|set(B)}
def sturz(t):
    """gegen ein Hindernis: zurückgeworfen, sitzt benommen auf dem Hosenboden"""
    A,_,_=lauf(.1);B={'pelvis':(-34,0,0),'spine':(-10,0,0),'chest':(-14,0,0),'head':(-26,0,0),'thigh.L':(-70,-14,0),'thigh.R':(-58,16,0),'shin.L':(26,0,0),'shin.R':(44,0,0),'uarm.L':(-84,-50,0),'uarm.R':(-76,52,0),'farm.L':(-20,0,0),'farm.R':(-24,0,0),'zip1':(-30,0,0),'hut1':(-20,0,0),'hut2':(-26,0,0),'ohr.L':(0,-30,-20),'ohr.R':(0,30,20)}
    w=t*18;q=max(0,t-.45);D={'pelvis':(-8,0,0),'spine':(12,0,0),'chest':(12,0,0),'head':(10+5*C(w),14*S(w),0),'thigh.L':(-82,-24,0),'thigh.R':(-82,24,0),'shin.L':(10,0,0),'shin.R':(18,0,0),'foot.L':(-16,0,0),'foot.R':(-16,0,0),'uarm.L':(22,-22,0),'uarm.R':(22,22,0),'farm.L':(-20,0,0),'farm.R':(-20,0,0),'zip1':(20,0,0),'hut1':(8,10*S(w),0),'hut2':(14,16*S(w),0),'ohr.L':(0,38,0),'ohr.R':(0,-38,0),'ohr2.L':(0,30,0),'ohr2.R':(0,-30,0)}
    P=misch(A,B,e(min(1,t/.16)));P=misch(P,D,e(min(1,max(0,t-.22)/.25)));return P,.30*S(min(1,t/.46)*math.pi),True
def jubel(t):
    w=t*TAU;h=max(0,S(2*w));P={'pelvis':(4-6*h,0,0),'spine':(-4,0,0),'chest':(-8,0,8*S(w)),'head':(-12,8*S(2*w),0)}
    for k,q in((1,'L'),(-1,'R')): P['uarm.'+q]=(-10,-k*(84+14*S(4*w)),0);P['farm.'+q]=(-10,-k*34,0);P['thigh.'+q]=(-10-34*h,-k*10,0);P['shin.'+q]=(16+56*h,0,0);P['foot.'+q]=(20*h,k*6,k*10);P['ohr.'+q]=(0,-k*(-8+34*h),0);P['ohr2.'+q]=(0,-k*(-10+30*max(0,S(2*w-.8))),0)
    P['zip1']=(10+46*h,0,0);P['zip2']=(20*h,0,0);P['zip3']=(20*h,0,0);P['hut1']=(0,8*S(2*w),0);P['hut2']=(-20*h,14*S(2*w-.6),0);return P,.16*h,True
KOBOLD=dict(lauf=(lauf,16,1),stand=(stand,60,1),sprung=(sprung,16,1),rutsch=(rutsch,16,1),sturz=(sturz,40,0),jubel=(jubel,32,1))
def stampf(t):
    """Steinwächter: schwer, Arme schwingen, Oberkörper rollt"""
    w=t*TAU;P={'pelvis':(4,5*S(w),8*S(w)),'chest':(8,-6*S(w),-14*S(w)),'head':(-6,3*S(w),8*S(w))}
    for k,q,f in((1,'L',w),(-1,'R',w+math.pi)): P['thigh.'+q]=(-6+30*C(f),0,0);P['shin.'+q]=(8+40*max(0,S(f+.3)),0,0);P['foot.'+q]=(0,0,0);P['uarm.'+q]=(-6-34*C(f),-k*6,0);P['farm.'+q]=(-26-12*C(f),0,0)
    return P,0,True
WAECHTER=dict(gehen=(stampf,32,1))
SOHLE=[(0,.085,-.072),(0,-.20,-.072)]
def pose(a,P,z=0,boden=False,J=None,VATER=None,sohle=None):
    M={}
    for b in a.pose.bones: b.rotation_mode='QUATERNION';b.rotation_quaternion=Euler([math.radians(x) for x in (P or {}).get(b.name,(0,0,0))]).to_quaternion();b.location=(0,0,0)
    if P is None: return 0
    if boden:   # tiefster Punkt auf den Boden
        def kopf(b):
            if b in M: return M[b]
            p=Vector(J[b][0]);R=Euler([math.radians(x) for x in P.get(b,(0,0,0))]).to_matrix();v=VATER.get(b)
            if v: o,Q=kopf(v);M[b]=(o+Q@(p-Vector(J[v][0])),Q@R)
            else: M[b]=(p,R)
            return M[b]
        L=[]
        for q in 'LR':
            o,R=kopf('foot.'+q);L+=[(o+R@Vector(s)).z for s in sohle or SOHLE]
        o,R=kopf('pelvis');L.append(o.z-.145 if not sohle else 9);z-=min(L)
    return z
def alle(a,J,VATER,CL,sohle=None,fps=32):
    sc=bpy.context.scene;sc.render.fps=fps;a.animation_data_create()
    for n,(f,N,zu) in CL.items():
        ac=bpy.data.actions.new(n);ac.use_fake_user=True;a.animation_data.action=ac;alt={}
        for i in range(N+1):
            P,z,bo=f((i%N if zu else i)/N);z=pose(a,P,z,bo,J,VATER,sohle)
            for b in a.pose.bones:
                q=b.rotation_quaternion
                if b.name in alt and alt[b.name].dot(q)<0: b.rotation_quaternion=-q
                alt[b.name]=b.rotation_quaternion.copy();b.keyframe_insert('rotation_quaternion',frame=i)
            r=a.pose.bones['root'];r.location=(0,0,z);r.keyframe_insert('location',frame=i)
    a.animation_data.action=None
