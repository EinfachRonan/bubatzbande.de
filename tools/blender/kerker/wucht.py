# Wuchtiger Heldenstil (Vorlage: vorlagen/stil-steinritter.png): breite Schultern, große Hände und Stiefel, glatte Platten,
# dicke abgeschrägte Bronzeleisten um jedes Teil, wenige große Formen, gemalte Risse und Kantenlichter, ein Leuchtakzent.
from mensch import *
from kit import _bm
JW=dict(hip=(.135,0,.95),knee=(.180,-.03,.54),ank=(.210,.02,.13),toe=(.230,-.16,.04),sh=(.300,.01,1.47),el=(.425,.04,1.15),wr=(.505,-.03,.87),ha=(.530,-.06,.76))
BRONZE=(.44,.205,.070);HGOLD=(.56,.285,.080)
def L_(a,b,t): return a+(b-a)*t
# ---------------- Gemalte Oberflächen ----------------
def malen(k,T,Q,ka,ti,hell=1.45,dunkel=.34,licht=(.70,1.16),fleck=(.86,1.10),sc=3.2):
    """Grundfarbe mit gemaltem Licht von oben, hellen Kanten und dunklen Kehlen"""
    g=k.noise(sc,Q,3);x=k.n('SeparateXYZ');k.set(x.inputs[0],k.n('NewGeometry').outputs['Normal']);nz=k.step(-.9,.95,x.outputs[2]);c=k.mix(k.step(.3,.7,g),k.mix(1.,T,(fleck[0],)*3,'MULTIPLY'),k.mix(1.,T,(fleck[1],)*3,'MULTIPLY'));c=k.mix(1.,c,k.mix(nz,(licht[0]*.96,licht[0]*.94,licht[0]*1.06),(licht[1],licht[1],licht[1]*.97)),'MULTIPLY');c=k.mix(k.m('MULTIPLY',ti,.85),c,k.mix(1.,T,(dunkel,dunkel*.92,dunkel),'MULTIPLY'));return k.mix(k.m('MULTIPLY',ka,.5),c,k.mix(.05,k.mix(1.,T,(hell,)*3,'MULTIPLY'),(1.,.93,.82)))
def risse(k,Q,sc=5.,ab=.56):
    w=k.vor(sc,k.mix(.10,Q,k.n('TexNoise').outputs[1]),'DISTANCE_TO_EDGE');m=k.step(ab,ab+.05,k.noise(2.6,Q,2));return k.m('MULTIPLY',k.step(.026,.002,w),m),k.m('MULTIPLY',k.step(.050,.022,w),m)
@art
def platte_(k,T,Q,pt,ao,ka,ti):
    r,l=risse(k,Q);c=malen(k,T,Q,ka,ti);c=k.mix(k.m('MULTIPLY',l,.08),c,k.mix(1.,T,(1.6,1.55,1.5),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',r,.24),c,k.mix(1.,T,(.25,.23,.25),'MULTIPLY'));return dict(farbe=c,rau=.56,metall=.22,hoehe=k.m('MULTIPLY',r,-1.),relief=.0012,ao=.9)
@art
def bronze(k,T,Q,pt,ao,ka,ti):
    n=k.noise(26,Q,3);c=malen(k,T,Q,ka,ti,1.5,.34,(.70,1.16),(.90,1.06),7.);d=k.step(.68,.72,k.noise(44,Q,2));c=k.mix(k.m('MULTIPLY',d,.08),c,k.mix(1.,T,(.45,.40,.38),'MULTIPLY'));return dict(farbe=c,rau=k.m('ADD',.34,k.m('MULTIPLY',n,.14)),metall=.55,hoehe=k.m('ADD',k.m('MULTIPLY',n,.3),k.m('MULTIPLY',d,-.4)),relief=.0025,ao=.85)
@art
def tuch(k,T,Q,pt,ao,ka,ti):
    c=malen(k,T,Q,ka,ti,1.55,.42,(.66,1.14),(.84,1.10),2.6);return dict(farbe=c,rau=.86,hoehe=k.noise(120,Q,2),relief=.0010,ao=1.)
@art
def ledern(k,T,Q,pt,ao,ka,ti):
    r,l=risse(k,Q,9.,.60);c=malen(k,T,Q,ka,ti,1.5,.40);c=k.mix(k.m('MULTIPLY',r,.22),c,k.mix(1.,T,(.45,.42,.4),'MULTIPLY'));return dict(farbe=c,rau=.62,hoehe=k.m('ADD',k.m('MULTIPLY',r,-.7),k.m('MULTIPLY',k.noise(60,Q,3),.25)),relief=.0030,ao=.95)
@art
def zotte(k,T,Q,pt,ao,ka,ti):
    a=k.noise(2.2,k.skal(Q,(26,26,5)),2,.5);c=malen(k,T,Q,ka,ti,1.7,.34,(.62,1.2),(.95,1.05));c=k.mix(k.step(.42,.62,a),k.mix(1.,c,(.74,.72,.74),'MULTIPLY'),k.mix(1.,c,(1.16,1.14,1.1),'MULTIPLY'));return dict(farbe=c,rau=.60,hoehe=a,relief=.0040,ao=1.)
@art
def hautm(k,T,Q,pt,ao,ka,ti):
    c=malen(k,T,Q,ka,ti,1.25,.62,(.84,1.08),(.95,1.04),5.);return dict(farbe=c,rau=.50,hoehe=k.noise(30,Q,2),relief=.0006,ao=.7)
@art
def glut(k,T,Q,pt,ao,ka,ti):
    g=k.noise(6,Q,3);c=k.mix(k.step(.25,.75,g),k.mix(1.,T,(.45,.42,.5),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ka,.45),c,k.mix(.55,T,(1.,1.,1.)));return dict(farbe=c,rau=.18,licht=k.mix(1.,c,(.62,.62,.62),'MULTIPLY'),ao=.2)
# ---------------- Leisten und Platten ----------------
def leiste(P,Nn,b=.018,d=.016,zu=False,prof=((-1,-.5),(-1,.45),(-.58,1),(.58,1),(1,.45),(1,-.5))):
    """dicke Leiste mit abgeschrägten Kanten entlang P, Oberseite in Richtung der Normalen"""
    Q=[Vector(P[0])];M=[Vector(Nn[0]).normalized()]
    for p,n in zip(P[1:],Nn[1:]):
        if (Vector(p)-Q[-1]).length>1e-4: Q.append(Vector(p));M.append(Vector(n).normalized())
    if zu and (Q[0]-Q[-1]).length<1e-4: Q.pop();M.pop()
    n=len(Q);vs=[];m=len(prof)
    for i in range(n):
        a=Q[i]-Q[i-1] if zu or i else None;c=Q[(i+1)%n]-Q[i] if zu or i<n-1 else None;a=(a or c).normalized();c=(c or a).normalized();N_=M[i];s1=N_.cross(a);s2=N_.cross(c);s=s1+s2;q=s.length_squared;s=s*(2/max(q,1.1))
        for x,y in prof: vs.append(Q[i]+s*x*b+N_*y*d)
    fs=[(i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j) for i in range(n if zu else n-1) for j in range(m)]
    if not zu: fs+=[tuple(range(m)),tuple((n-1)*m+j for j in reversed(range(m)))]
    b_=_bm(vs,fs);bmesh.ops.recalc_face_normals(b_,faces=b_.faces[:]);return b_
def norm_(S,u,v,c=None,e=.004):
    n=(S(min(1,u+e),v)-S(max(0,u-e),v)).cross(S(u,min(1,v+e))-S(u,max(0,v-e)));n=n.normalized() if n.length>1e-12 else Vector((0,-1,0));return n if c is None or n.dot(S(u,v)-c)>=0 else -n
def platte(S,nu=24,nv=16,dick=.014,rand='ourl',b=.018,d=.014,c=None,zu=False,ein=.0):
    """gewölbte Platte S(u,v) mit Dicke; rand: Seiten mit Leiste (o oben, u unten, l/r seitlich). Gibt (Platte, Leiste)"""
    c=c if c is not None else Vector((0,0,S(.5,.5).z));vs=[S(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];b_=_bm(vs,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]);bmesh.ops.remove_doubles(b_,verts=b_.verts[:],dist=1e-5);b_=solid(b_,dick);bmesh.ops.recalc_face_normals(b_,faces=b_.faces[:])
    e=ein;K=dict(o=[(i/nu,e) for i in range(nu+1)],r=[(1-e,j/nv) for j in range(nv+1)],u=[(1-i/nu,1-e) for i in range(nu+1)],l=[(e,1-j/nv) for j in range(nv+1)]);A=[]
    BV=BVHTree.FromBMesh(b_);n=norm_(S,.5,.5,c);p=S(.5,.5);h=BV.ray_cast(p+n*dick*3,-n,dick*6)[0];vor=max(0.,(h-p).dot(n)) if h else 0.   # Leiste liegt auf der Außenhaut, nicht darin
    def zieh(L,z): A.append(leiste([S(*q)+norm_(S,*q,c)*vor for q in L],[norm_(S,*q,c) for q in L],b,d,z))
    if set('ourl')<=set(rand): zieh(sum((K[s] for s in 'orul'),[]),True)
    else:
        for s in rand:
            if s in 'ou' and zu: zieh(K[s],True)
        ket=[s for s in 'orul' if s in rand and not(zu and s in 'ou')]
        if ket:
            i=next((i for i in range(4) if 'orul'[i] in ket and 'orul'[i-1] not in ket),0);R=[]
            for j in range(4):
                s='orul'[(i+j)%4]
                if s in ket: R+=K[s]
                elif R: zieh(R,False);R=[]
            if R: zieh(R,False)
    return b_,join(*A) if A else None
def um(rx,ry,a0,a1,zo,zu_,cy=0.,M=None):
    """Fläche um eine Achse: rx/ry Funktionen von v, zo/zu_ Funktionen von u (oder Zahlen); Winkel 0 = vorne"""
    f=lambda x,*a:x(*a) if callable(x) else x
    def S(u,v):
        a=math.radians(L_(a0,a1,u));p=Vector((math.sin(a)*f(rx,v),cy-math.cos(a)*f(ry,v),L_(f(zo,u),f(zu_,u),v)));return M@p if M else p
    return S
def spitze(z,t,m=.5,w=1.): return lambda u:z-t*max(0,1-abs(u-m)/(.5*w))
def achse(a,b):
    a,b=Vector(a),Vector(b);M=(a-b).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();M.translation=b
    y=M.to_3x3()@Vector((0,-1,0));w=math.atan2(y.x,-y.y);return M@Matrix.Rotation(-w,4,'Z')
def setz(F,PL,bone,tint,rand=BRONZE,m='platte_',mr='bronze',wf=None,ang=40,dec=1.):
    p,r=PL;F.add(p,m,bone,tint=tint,wf=wf,ang=ang,dec=dec)
    if r: F.add(r,mr,bone,tint=rand,wf=wf,ang=34,dec=1.5*dec)
def raute(p,n,b,h,t,oben=(0,0,1),rand=.012):
    """Rautenschild als Pyramide mit Rand; gibt (Fläche, Leiste)"""
    n=Vector(n).normalized();x=Vector(oben).cross(n).normalized();y=n.cross(x);p=Vector(p);E=[p+y*h*.52,p+x*b/2,p-y*h*.48,p-x*b/2];s=p+n*t;b_=_bm([s]+E+[e-n*t*.7 for e in E]+[p-n*t*.7],[(0,1,2),(0,2,3),(0,3,4),(0,4,1)]+[(1+i,5+i,5+(i+1)%4,1+(i+1)%4) for i in range(4)]+[(9,5+i,5+(i+1)%4) for i in range(4)]);bmesh.ops.recalc_face_normals(b_,faces=b_.faces[:]);bmesh.ops.bevel(b_,geom=b_.edges[:],offset=.004,segments=2,affect='EDGES');return b_,leiste(E,[(e-p).normalized()*.55+n for e in E],rand,rand*.9,True)
# ---------------- Körper ----------------
def rumpf2(b=1.,t=1.,bauch=1.,h=.009):
    T=Ton((-.46,-.30,.80),(.46,.30,1.66),h);T.plus(ell((0,0,.99),(.165*bauch,.135*bauch,.120)),0).plus(ell((0,-.02*(bauch-1)*3,1.13),(.158*bauch,.128*bauch,.150)),.07).plus(ell((0,.004,1.345),(.250*b,.165*t,.165)),.08).plus(seil_([(-.250*b,.008,1.460),(0,.014,1.490),(.250*b,.008,1.460)],[.088,.098,.088]),.06).plus(ell((0,-.070*t,1.375),(.205*b,.088*t,.115)),.07).plus(seil_([(0,.014,1.50),(0,.010,1.66)],[.098,.080]),.04);return T
def brust(F,b=1.,t=1.,bauch=1.,tint=(.1,.1,.1),m='platte_',weich=0,dick=.016,hals=.115,wf=rumpf_w,unten=1.03):
    """glatter Brustpanzer über dem Körper"""
    T=rumpf2(b,t,bauch);T.d-=dick;T.minus(quader((0,0,unten-.25),(2,2,.5),0),.012).minus(ell((0,0,1.70),(hals*1.15,hals*1.05,.19)),.01).beide(lambda k:ell((k*.37*b,0,1.43),(.115,.20,.19)),.012,True);n=T.netz(1);F.add(n,m,'chest',tint=tint,wf=wf,ang=70);return T,flaeche(n)
def arm2(F,k,m='tuch',tint=(.05,.05,.06),r=(.096,.080,.066),J=JW,muskel=0.,fal=0.,**kw):
    s,e,w=[Vector(paar(J[n],k)) for n in('sh','el','wr')];x0,x1=sorted((k*.12,k*.66));T=Ton((x0,-.22,.80),(x1,.24,1.62),.0085);T.plus(seil_([s-Vector((k*.05,0,.0)),s,s.lerp(e,.55)+Vector((k*.012,0,0))*muskel,e,e.lerp(w,.35)+Vector((k*.008,0,0)),w],[r[0]*.95,r[0]*(1+.10*muskel),r[0]*(.90+.16*muskel),r[1]*(1-.06*muskel),r[1]*(1.0+.08*muskel),r[2]]),0)
    if fal: T.drauf(lambda P:falten(P,fal,(30,10),k*2))
    F.add(T.netz(1),m,'uarm.L',tint=tint,wf=arm_w(k,J),ang=75,**kw);return T
def bein2(F,k,m='tuch',tint=(.05,.05,.06),r=(.118,.088,.094,.066),J=JW,fal=0.):
    h,n,a=[Vector(paar(J[x],k)) for x in('hip','knee','ank')];x0,x1=sorted((k*-.0,k*.36));T=Ton((x0-.02,-.20,.08),(x1+.02,.22,1.08),.0090);T.plus(seil_([(h.x*.75,0,1.02),h,h.lerp(n,.5)+Vector((k*.010,-.01,0)),n,n.lerp(a,.35)+Vector((k*.012,.022,0)),n.lerp(a,.75),a],[r[0]*.95,r[0]*1.02,r[0]*.94,r[1],r[2],r[3]*1.08,r[3]]),0)
    if fal: T.drauf(lambda P:falten(P,fal,(26,10),k))
    F.add(T.netz(1),m,'thigh.L',tint=tint,wf=bein_w(k),ang=75);return T
def stiefel2(F,k,tint=(.08,.08,.09),rand=BRONZE,m='platte_',J=JW,g=1.,sohle=True,kappe=True,stulp=True):
    a=Vector(paar(J['ank'],k));q='L' if k>0 else 'R';x,y=a.x,a.y;dx=k*.030;T=Ton((x-.17*g,-.34*g,-.01),(x+.17*g,.20,.32),.0075);T.plus(seil_([(x,y,.30),(x,y,.16)],[.082*g,.086*g]),0).plus(seil_([(x,y+.040,.075),(x+dx*.3,y-.07*g,.082),(x+dx*.9,y-.19*g,.062)],[.078*g,.090*g,.078*g]),.035).minus(quader((x,-.05,-.15),(1,1,.35),0),.004).minus(quader((x,0,.80),(1,1,1.),0),.006);F.add(T.netz(1),m,'foot.'+q,tint=tint,wf=bein_w(k),ang=70)
    def um_(z,e): return [Vector((x+dx*max(0,-(math.cos(w)))*.9*0+dx*(.45-.55*math.cos(w-math.pi))+math.sin(w)*(.092*g+e)*(1+.05*math.cos(w)),y-.075*g+math.cos(w)*(.200*g+e),z)) for w in np.linspace(0,math.tau,41)[:-1]]
    if sohle: P=um_(.024,-.004);c=sum(P,Vector())/len(P);F.add(leiste(P,[p-c for p in P],.025,.014,True),'bronze','foot.'+q,tint=rand,ang=34)
    if kappe:   # Leiste quer über den Spann
        P=[Vector((x+dx*.45+math.sin(w)*.100*g,y-.105*g-.012*math.cos(w),.030+math.cos(w)*.148*g)) for w in np.linspace(-1.45,1.45,15)];F.add(leiste(P,[(math.sin(w),-.5,math.cos(w)) for w in np.linspace(-1.45,1.45,15)],.018,.013),'bronze','foot.'+q,tint=rand,ang=34)
    if stulp:
        S=um(lambda v:.092*g+.012*(1-v),lambda v:.095*g+.012*(1-v),-180,180,spitze(.285,-.030),spitze(.205,.028),y,Matrix.Translation((x,0,0)));setz(F,platte(S,40,5,.014,'ou',.016,.014,Vector((x,y,.24)),True),'shin.'+q,tint,rand,m)
def schiene(F,k,tint,rand=BRONZE,m='platte_',J=JW,r=.106,oben=.505):
    """Beinschiene mit Grat"""
    q='L' if k>0 else 'R';n,a=Vector(paar(J['knee'],k)),Vector(paar(J['ank'],k));M=achse(n,a);l=(n-a).length;S=um(lambda v:L_(r,r*.80,v),lambda v:L_(r*1.02,r*.82,v)+.010,-125,125,l*.90,l*.24,.0,M);S2=lambda u,v:S(u,v)+(S(.5,v)-S(.5,v).lerp(Vector((n.lerp(a,v).x,n.lerp(a,v).y,S(.5,v).z)),1)).normalized()*.020*max(0,1-abs(u-.5)/.12)
    setz(F,platte(S2,40,10,.014,'lr',.013,.012,n.lerp(a,.5)),'shin.'+q,tint,rand,m)
def knie(F,k,tint,rand=BRONZE,m='platte_',J=JW,b=.215,h=.275,t=.060):
    n=Vector(paar(J['knee'],k));setz(F,raute(n+Vector((k*.008,-.098,.012)),(k*.14,-1,.08),b,h,t,rand=.016),'shin.'+('L' if k>0 else 'R'),tint,rand,m,ang=30)
def schurz(F,L,tint,rand=BRONZE,m='platte_',rx=.200,ry=.160,zo=1.035,l=.30,raus=.105,sp=.045,b=.016,dick=.014,mr='bronze'):
    """Schoßplatten; L = [(a0,a1,Länge, Versatz)]"""
    for a0,a1,f,v_ in L:
        am=(a0+a1)/2;S=um(lambda v,v_=v_:rx+v_+raus*v**.9,lambda v,v_=v_:ry+v_+raus*.85*v**.9,a0,a1,zo,spitze(zo-l*f,sp));k=1 if am>0 else -1;s=abs(math.sin(math.radians(am)))
        def w(c,k=k,s=s): t=max(0,min(1,(zo-c.z)/.22))*.75;return {'pelvis':1-t,'thigh.'+('L' if c.x>0 else 'R'):t}
        setz(F,platte(S,14,12,dick,'ourl',b,.014),'pelvis',tint,rand,m,mr,wf=w)
def guertel2(F,rx=.205,ry=.165,z=1.045,dip=.055,b=.034,d=.024,tint=BRONZE,m='bronze',weite=.75,bone='pelvis',cy=0.):
    P=[];N_=[]
    for a in np.linspace(-math.pi,math.pi,49)[:-1]: P.append(Vector((math.sin(a)*rx,cy-math.cos(a)*ry,z-dip*max(0,1-abs(a)/weite))));N_.append(Vector((math.sin(a)*ry,-math.cos(a)*rx,0)))
    F.add(leiste(P,N_,b,d,True),m,bone,tint=tint,ang=34,dec=1.4)
def kragen2(F,r=.128,z=1.545,b=.034,d=.026,tint=BRONZE,m='bronze',kipp=-10,dip=.0):
    M=Matrix.Translation((0,.006,z))@Matrix.Rotation(math.radians(kipp),4,'X');W=np.linspace(-math.pi,math.pi,41)[:-1];P=[M@Vector((math.sin(a)*r,-math.cos(a)*r*.98,-dip*max(0,1-abs(a)/.6))) for a in W];F.add(leiste(P,[M.to_3x3()@Vector((math.sin(a),-math.cos(a),.45)) for a in W],b,d,True),m,'chest',tint=tint,ang=34)
def schulter2(F,k,tint,rand=BRONZE,m='platte_',J=JW,r=(.165,.172,.170),kipp=26,sp=.055,b=.022,d=.018,th=(24,104),vor=0.,wo=.0,a=112,hoch=.012,grat=0.):
    """große Schulterplatte: Kuppel mit dicker Leiste rundum und Spitze unten"""
    c=Vector(paar(J['sh'],k))+Vector((k*(.020+wo),vor,hoch));M=Matrix.Translation(c)@Matrix.Rotation(math.radians(k*kipp),4,'Y')
    def S(u,v):
        w=math.radians(L_(-a,a,u))*k;t=math.radians(L_(th[0],th[1],v));s=1+grat*max(0,1-abs(u-.5)/.16);return M@Vector((k*math.cos(w)*math.sin(t)*r[0]*s,math.sin(w)*math.sin(t)*r[1]*k*k,math.cos(t)*r[2]*s-sp*max(0,1-abs(u-.5)/.42)*v**2))
    q='uarm.'+('L' if k>0 else 'R');wf=lambda p:{'chest':.42,q:.58};setz(F,platte(S,36,18,.016,'ourl',b,d,c),q,tint,rand,m,wf=wf);return S,c
def ring2(F,p0,p1,t,r,bone,b=.017,d=.013,tint=BRONZE,m='bronze',dip=0.,wf=None):
    """Reif quer um ein Glied"""
    M=achse(p0,p1);l=(Vector(p0)-Vector(p1)).length*(1-t);W=np.linspace(-math.pi,math.pi,29)[:-1];P=[M@Vector((math.sin(a)*r,-math.cos(a)*r,l+dip*max(0,1-abs(a)/.9))) for a in W];F.add(leiste(P,[M.to_3x3()@Vector((math.sin(a),-math.cos(a),0)) for a in W],b,d,True),m,bone,tint=tint,ang=34,wf=wf)
def armschiene(F,k,tint,rand=BRONZE,m='platte_',J=JW,r0=.112,r1=.082,sp=.050,b=.016):
    q='farm.'+('L' if k>0 else 'R');e,w=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));M=achse(e,w);l=(e-w).length;S=um(lambda v:L_(r0,r1,v**.8),lambda v:L_(r0,r1,v**.8),-180,180,lambda u:l*.90+sp*max(0,1-abs(abs(u*2-1)-(.5))/.5),l*.02,0.,M);setz(F,platte(S,36,10,.013,'ou',b,.014,e.lerp(w,.5),True),q,tint,rand,m)
def faust2(F,k,tint,m='platte_',g=1.52,J=JW): return faust(F,k,J,g,m,tint,h=.0056)
def emblem(F,p,r,licht,rand=BRONZE,n=(0,-1,.05),blatt_=8,spitz=True,bone='chest'):
    """Rosette mit Leuchtfeldern"""
    M=Vector(n).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();M.translation=Vector(p);W=np.linspace(0,math.tau,33)[:-1];A=[leiste([Vector((math.sin(a)*r,math.cos(a)*r,0)) for a in W],[(0,0,1)]*32,r*.13,r*.20,True)];B=[tr(sph(r*.92,1,1,.12,24,10),(0,0,-.002))]
    for i in range(blatt_): a=i/blatt_*math.tau;B.append(tr(sph(r*.23,.75,1.45,.55,12,8),(math.sin(a)*r*.52,math.cos(a)*r*.52,r*.08),(0,0,-math.degrees(a))))
    B.append(tr(sph(r*.15,1,1,.8,12,8),(0,0,r*.10)))
    if spitz:
        for i in range(4): a=i/4*math.tau;A.append(tr(prism([(-r*.20,r*1.05),(0,r*.98),(r*.20,r*1.05),(r*.10,r*1.20),(0,r*1.62),(-r*.10,r*1.20)],r*.22,.003,2),(0,0,0),(-90,0,0)));q=A[-1];q.transform(Matrix.Rotation(-a,4,'Z'))
    for L,m,t in((A,'bronze',rand),(B[1:],'glut',licht),(B[:1],'platte_',(.03,.03,.03))): b=join(*L);b.transform(M);F.add(b,m,bone,tint=t,ang=40,dec=1.4)
def krone2(F,M,c,rx,ry,h,n=8,tint=HGOLD,stein=(1.,.05,.03),kipp=(0,0,0),b=.013,bone='head'):
    g=lambda b_:M(tr(b_,c,kipp));z=lambda u:h*(.30+.70*abs(((u*n)%1)*2-1)**1.15);S=um(lambda v:rx*(1+.16*(1-v)),lambda v:ry*(1+.16*(1-v)),-180,180,z,0.);nu=n*8;p,r=platte(S,nu,5,.009,'u',b*1.35,b*.9,Vector((0,0,h*.3)),True);o=leiste([S(i/nu,0) for i in range(nu)],[norm_(S,max(.002,i/nu),.1,Vector((0,0,h*.3))) for i in range(nu)],b*.62,b*.75,True);F.add(g(p),'bronze',bone,tint=tuple(x*.62 for x in tint),ang=40);F.add(g(join(r,o)),'bronze',bone,tint=tint,ang=34,dec=1.4);K=[];Z=[]
    for i in range(n): p=S(i/n if i else 0,0);Z.append(tr(sph(b*1.05,1,1,1,12,8),p));a=math.radians(L_(-180,180,(i+.5)/n));K.append(tr(lathe([(0,b*.9),(b*.8,b*.35),(b*.95,0),(0,-b*.2)],8),(math.sin(a)*rx*1.06,-math.cos(a)*ry*1.06,h*.14),(90,0,math.degrees(a))))
    F.add(g(join(*Z)),'bronze',bone,tint=tint,ang=60);F.add(g(join(*K)),'glut',bone,tint=stein,ang=30)
def umhang2(F,prof,a0,a1,tint,rand=BRONZE,m='tuch',fal=(5,.5),am=.045,seed=2,th=.018,b=.020,d=.014,wf=None,mr='bronze',seiten='ulr',zack=0.):
    m_,pt=mantel(prof,a0,a1,nu=96,nv=44,am=am,fal=fal,seed=seed,th=th);w=wf or mantel_w();F.add(m_,m,'cape1',tint=tint,wf=w,ang=70,dec=1.2);K=[]
    if 'l' in seiten: K+=[(0,j/34) for j in range(35)]
    if 'u' in seiten: K+=[(i/90,1.) for i in range(91)]
    if 'r' in seiten: K+=[(1.,1-j/34) for j in range(35)]
    P=[pt(*q) for q in K];F.add(leiste(P,[Vector((p.x,p.y-.02,0)) for p in P],b,d),mr,'cape1',tint=rand,wf=w,ang=34,dec=1.6);return pt
def zotten(F,L,m,bone,farben,seed=1,M=None,wf=None,flach=.55):
    """dicke geschwungene Büschel: L = [(Punkte, Breite)]"""
    r=random.Random(seed);G={}
    for i,(P,b) in enumerate(L):
        f=farben[i%len(farben)] if len(farben)<4 else r.choice(farben);n=len(P);R_=[(b*x,b*x*flach) for x in [(.80,1.10,.92,.42,.02) if n==5 else (.70,1.,.82,.05) if n==4 else (.75,1.,.05)][0]];up=Vector(P[0])-Vector(P[-1]);G.setdefault(f,[]).append((tube([Vector(p) for p in P],R_,n=11,res=8),tube([Vector(p) for p in P],R_,n=6,res=5)))
    for c,X in G.items(): a,l=join(*[x[0] for x in X]),join(*[x[1] for x in X]);F.add(M(a) if M else a,m,bone,tint=c,ang=80,wf=wf,leicht=M(l) if M else l)
def schopf(F,M,W,farben,b=.024,seed=1,m='zotte',r=.098,c=(0,.010,.030)):
    """Frisur aus dicken Büscheln: W = [(azimut, höhe, länge, fluss, hub, breite)], Kopfkoordinaten"""
    L=[]
    for az,el,l,fl,hub,q in W:
        a,e=math.radians(az),math.radians(el);n=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));p=Vector(c)+Vector((n.x*r*.90,n.y*r*1.06,n.z*r*1.0));d=Vector(fl);d=(d-n*d.dot(n)*.7).normalized();L.append(([p-n*.012,p+n*hub*.55+d*l*.22,p+n*hub+d*l*.52,p+n*hub*.55+d*l*.82,p-n*hub*.15+d*l+Vector((0,0,-l*.10))],b*q))
    zotten(F,L,m,'head',farben,seed,M)
