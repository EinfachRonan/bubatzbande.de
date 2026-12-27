# Schlagabtausch: sechs Anime-Kämpfer (Bauer, Springer, Läufer, Turm, Dame, König). Vorne = -Y, rechte Hand = -X.
import numpy as np, math
from form import *
HOEHE={'p':1.75,'n':2.05,'b':2.3,'r':2.0,'q':2.25,'k':2.6}
BASE=['root','pelvis','spine','chest','neck','head']+[f'{x}_{s}' for s in'lr' for x in('clav','uarm','farm','hand','thigh','shin','foot','toe')]
EXTRA=['weapon','cape1','cape2','cape3','tl1','tl2','tr1','tr2']
SG={'l':1,'r':-1}

def head(f,c,R,eye='mut',iris=1.,brow=1.,mouth='smile',jaw=.42,skin=SKIN,face=True):
    c=np.asarray(c,float)
    def X(V):
        d=V/np.array([.86,.95,1.])/R;z=d[:,2];k=np.maximum(-z,0)
        V=V.copy();V[:,0]*=1-jaw*k**1.7;fr=sm(.1,-.7,d[:,1]);V[:,1]*=1-.10*fr*(1-k*.6);V[:,1]-=R*.05*fr*sm(.45,.95,k);V[:,2]-=R*.06*fr*sm(.4,1,k)
        # Nase, Wangen, Augenhöhle
        nx=d[:,0];V[:,1]-=R*.085*np.exp(-(nx/.09)**2-((z+.30)/.10)**2)*fr
        V[:,1]+=R*.03*np.exp(-((np.abs(nx)-.36)/.2)**2-((z+.06)/.17)**2)*fr
        return V
    V=f.ball(c,(R*.86,R*.95,R),skin,'head',nu=30,nv=22,X=X)
    if not face: return
    F=grid(30,22,True);bv=BVHTree.FromPolygons([Vector(v) for v in V],F)
    def on(x,z,o):
        h=bv.ray_cast(Vector((c[0]+x*R,c[1]-2*R,c[2]+z*R)),Vector((0,1,0)))
        p=np.array(h[0]) if h[0] is not None else c+np.array([x*R,-R*.5,z*R]);return p+np.array([x*.25,-1,0])*o
    def patch(pts,o,slot,rings=3,shade=0.):
        pts=np.array(pts,float);m=pts.mean(0);n=len(pts);V=[on(*m,o)]
        for k in range(1,rings+1): V+=[on(*(m+(p-m)*k/rings),o) for p in pts]
        F=[]
        for i in range(n):
            j=(i+1)%n;F.append((0,1+i,1+j))
            for k in range(rings-1): a=1+k*n;F.append((a+i,a+n+i,a+n+j,a+j))
        V=np.array(V);a,b,d=V[F[0][0]],V[F[0][1]],V[F[0][2]]
        if np.cross(b-a,d-a)[1]>0: F=[q[::-1] for q in F]
        f.add(V,F,slot,'head',False,shade)
    def band(P,w,o,slot):
        P=np.array(P,float);V=[];T=np.gradient(P,axis=0)
        for p,t,a in zip(P,T,w): n=nrm([-t[1],t[0]]);V+=[on(*(p+n*a),o),on(*(p-n*a),o)]
        F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)];V=np.array(V);q=F[len(F)//2]
        if np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]])[1]>0: F=[x[::-1] for x in F]
        f.add(V,F,slot,'head')
    st={'mut':(.17,.155,.04),'streng':(.18,.115,.09),'ruhig':(.18,.10,-.02),'edel':(.185,.13,.07)}[eye];w,h,tilt=st
    for sg in(-1,1):
        ex,ez=.36*sg,-.10
        def top(x): return h*(1-abs(x/w)**2.3)**.6*1.0+tilt*(x/w)*.55
        def bot(x): return -h*.82*(1-abs(x/w)**2.6)**.6+tilt*(x/w)*.35
        xs=np.linspace(-1,1,15)*w*.999
        out=[(x,top(x)) for x in xs]+[(x,bot(x)) for x in xs[::-1][1:-1]]
        q=lambda x,z:(ex+sg*x,ez+z)
        patch([q(*p) for p in out],.0022,EYEW)
        a=np.arange(20)/20*2*math.pi;ir=[( -.012+math.cos(t)*w*.56*iris, math.sin(t)*h*1.02*iris) for t in a];cl=lambda P,s=.97:[(x,min(max(z,bot(x)*s),top(x)*s)) for x,z in P]
        patch([q(*p) for p in cl(ir)],.0036,IRIS)
        pu=[(-.012+math.cos(t)*w*.27*iris,math.sin(t)*h*.56*iris) for t in a];patch([q(*p) for p in cl(pu)],.005,DARK,2)
        patch([(ex-.045+math.cos(t)*w*.17,ez+h*.42+math.sin(t)*h*.24) for t in a[::2]],.0064,WHITE,1)
        patch([(ex+.05+math.cos(t)*w*.09,ez-h*.42+math.sin(t)*h*.13) for t in a[::3]],.0064,WHITE,1)
        L=[q(x,top(x)+.012) for x in xs]+[q(w*1.17,tilt*.6+.045)];band(L,[.012]+[.018+.022*i/14 for i in range(14)]+[.004],.0056,DARK)
        band([q(x,bot(x)) for x in xs[5:]],[.005+.006*i/9 for i in range(10)],.005,DARK)
        bz=h+.13;bw=.035*brow;tl=tilt*1.6+(.03 if eye=='streng' else 0)
        band([q(x,bz+tl*(x/w)-.18*(x/w-.2)**2*.5) for x in np.linspace(-1.1,1.25,9)*w],[bw*k for k in(.75,1,1.05,1,.95,.85,.7,.5,.15)],.006,HAIR)
    if mouth:
        if mouth=='grin': patch([(x,-.60+.05*(x/.17)**2) for x in np.linspace(-.17,.17,9)]+[(x,-.60-.075*(1-(x/.17)**2)+.05*(x/.17)**2) for x in np.linspace(.17,-.17,9)[1:-1]],.003,WHITE,2);band([(x,-.60+.05*(x/.17)**2) for x in np.linspace(-.18,.18,9)],[.004]+[.011]*7+[.004],.0045,DARK);band([(x,-.675+.125*(abs(x)/.17)**2.2) for x in np.linspace(-.17,.17,9)],[.004]+[.008]*7+[.004],.0045,DARK)
        else:
            cu={'smile':.06,'flat':0.,'frown':-.05}[mouth];band([(x,-.60+cu*(x/.13)**2) for x in np.linspace(-.13,.13,9)],[.003,.008,.011,.012,.012,.012,.011,.008,.003],.004,DARK)
    return V

# offene Kugelschale um den Kopf (Kapuze, Helm): Polachse zeigt nach vorn
def cowl(f,c,r,slot,a0=52,back=None,th=.018,X=None,w='head',nu=28,nv=12,tilt=0.):
    c=np.asarray(c,float);r=np.array([r]*3 if np.isscalar(r) else r)
    def fn(u,v):
        b=u*2*math.pi;a=math.radians(a0+(176-a0)*v);d=np.array([math.sin(a)*math.cos(b),-math.cos(a),math.sin(a)*math.sin(b)])*r
        if X: d=X(d,u,v)
        y,z=d[1],d[2];ct,st=math.cos(tilt),math.sin(tilt);return c+np.array([d[0],y*ct-z*st,y*st+z*ct])
    return f.sheet(fn,nu,nv,th,slot,w,None,cu=True) if back in(None,slot) else f.sheet(fn,nu,nv,th,slot,w,back,cu=True,mitte=c)
def rim(f,c,r,slot,a0,rad,w='head',tilt=0.,n=33):
    c=np.asarray(c,float);r=np.array([r]*3 if np.isscalar(r) else r);P=[]
    for u in np.linspace(0,1,n):
        b=u*2*math.pi;a=math.radians(a0);d=np.array([math.sin(a)*math.cos(b),-math.cos(a),math.sin(a)*math.sin(b)])*r;y,z=d[1],d[2];ct,st=math.cos(tilt),math.sin(tilt);P.append(c+np.array([d[0],y*ct-z*st,y*st+z*ct]))
    f.tube(P,[rad]*n,slot,w,seg=6,n=n,cap=(0,0))
def tuft(f,P,w,th,slot=HAIR,wt='head',ref=(1,0,0),n=8,seg=8,shade=0.):
    m=len(P);k=np.linspace(0,1,m);prof=np.array([.75,1,.8,.42,.0])[np.round(k*4).astype(int)] if m==5 else np.interp(k,[0,.3,.7,1],[.75,1,.62,0.])
    return f.tube(P,[(w*a+.001,th*a+.001) for a in prof],slot,wt,seg=seg,n=n,ref=ref,cap=(.5,0),shade=shade)

class Body:
    def __init__(s,t,path):
        d=np.load(f'{path}/k_{t}.npz');s.V=d['V'];s.W0=d['W'];s.J={str(n):j for n,j in zip(d['names'],d['J'])};s.Fb=[tuple(map(int,q)) for q in d['Fb']];s.Ft=[tuple(map(int,q)) for q in d['Ft']];s.g={'l':d['gl'],'r':d['gr']}
        s.names=[str(n) for n in d['names']];s.t=t
    def start(s):
        s.bones=BASE+EXTRA;f=Fig(s.bones);W=np.zeros((len(s.V),len(s.bones)));W[:,:len(BASE)]=s.W0;s.W=W;u=sorted({i for q in s.Ft for i in q});f.setnear(s.V[u],W[u]);s.f=f
        ix={n:i for i,n in enumerate(s.bones)};s.ix=ix;s.arm=W[:,[ix[a] for a in('uarm_l','farm_l','hand_l','uarm_r','farm_r','hand_r')]].sum(1);s.u=np.array(u);return f
    def w(s,*n): return s.W[:,[s.ix[a] for a in n]].sum(1)
    def ell(s,z,dz=.03):
        V=s.V[s.u];m=(np.abs(V[:,2]-z)<dz)&(s.arm[s.u]<.35)&(np.abs(V[:,0])<.4);Q=V[m];return (Q[:,1].max()+Q[:,1].min())/2,np.abs(Q[:,0]).max(),(Q[:,1].max()-Q[:,1].min())/2
    # Gewand: Ringe um den Körper zwischen Höhen, mit Aufweitung
    def robe(s,zs,ex,slot,w='near',th=.014,back=None,gap=None,nu=36,nv=14,fold=0.,nf=9,minr=None,ey=None):
        E=np.array([s.ell(z) if z>s.J['thigh_l'][2]*.98 else s.ell(s.J['thigh_l'][2]) for z in zs]);ex=np.array(ex);ey=ex if ey is None else np.array(ey)
        K=cat(np.column_stack([zs,E[:,0],E[:,1]+ex,E[:,2]+ey]),nv)
        def fn(u,v):
            k=v*(nv-1);i=min(nv-2,int(k));z,cy,rx,ry=K[i]+(K[i+1]-K[i])*(k-i);a=(u*2*math.pi) if gap is None else math.radians(gap/2*(.15+.85*v))+u*(2*math.pi-2*math.radians(gap/2*(.15+.85*v)))
            g=1+fold*v*math.cos(a*nf);x=math.sin(a);y=-math.cos(a);k2=(abs(x)**2.3+abs(y)**2.3)**(-1/2.3);return np.array([x*k2*rx*g,cy+y*k2*ry*g,z])
        return s.f.sheet(fn,nu,nv,th,slot,w,back,cu=gap is None)
    def wskirt(s,top=None,foot=.05,share=.9):
        zt=s.J['pelvis'][2] if top is None else top
        def w(V):
            t=np.clip((zt-V[:,2])/(zt-foot),0,1);L=sm(-.13,.13,V[:,0]);a=sm(0,.38,t)*share;k=sm(.45,1.,t)*.55
            return {'pelvis':1-a,'thigh_l':a*L*(1-k),'thigh_r':a*(1-L)*(1-k),'shin_l':a*L*k,'shin_r':a*(1-L)*k}
        return w
    def seg(s,a,b): return s.J[a],s.J[b]
    def limb(s,a,b,t0,t1,rs,slot,w='near',seg=14,n=None,ref=None,**k):
        A_,B_=s.J[a],s.J[b];ts=np.linspace(t0,t1,len(rs));return s.f.tube([A_+(B_-A_)*t for t in ts],rs,slot,w,seg=seg,n=n,ref=(0,-1,0) if ref is None else ref,**k)
    def hands(s,slot,ratio=.42):
        for d in 'lr':
            m=s.w('hand_'+d)>.35;F=[q for q in s.Fb if all(m[i] for i in q)];u=sorted({i for q in F for i in q});mp={a:i for i,a in enumerate(u)};V,F2=decimate(s.V[u],[tuple(mp[i] for i in q) for q in F],ratio);s.f.add(V,F2,slot,'hand_'+d)
    def boots(s,slot,sole,h=.55,fat=1.,cuff=None,toe=0.):
        f=s.f
        for d in 'lr':
            sg=SG[d];K,Fo,To=s.J['shin_'+d],s.J['foot_'+d],s.J['toe_'+d];r=.062*fat
            top=Fo+(K-Fo)*h;f.tube([top,Fo+(K-Fo)*h*.5,Fo+(K-Fo)*.08,[Fo[0],Fo[1]+.005,.05]],[(r*1.12,r*1.15),(r*1.06,r*1.12),(r*.82,r*.95),(r*.85,r*1.15)],slot,'near',seg=16,n=10,ref=(1,0,0),cap=(.15,.3))
            L=(Fo[1]-To[1]);y0=Fo[1]+.055*fat;y1=To[1]-.085*fat;wd=.056*fat
            f.tube([[Fo[0],y0,.052*fat],[Fo[0],Fo[1]-.02,.066*fat],[Fo[0]+sg*.004,(Fo[1]+To[1])/2-.02,.056*fat],[Fo[0]+sg*.006,To[1]-.03,.044*fat+toe*.3],[Fo[0]+sg*.004,y1,.034*fat+toe]],[(wd*.78,.046*fat),(wd*.9,.062*fat),(wd*1.0,.052*fat),(wd*1.06,.040*fat),(wd*.6,.022*fat)],slot,lambda V,d=d,To=To:{'foot_'+d:sm(To[1]-.03,To[1]+.03,V[:,1]),'toe_'+d:1-sm(To[1]-.03,To[1]+.03,V[:,1])},seg=14,n=12,ref=(1,0,0),cap=(.6,.6),X=lambda V:np.column_stack([V[:,0],V[:,1],np.maximum(V[:,2],.012)]))
            f.tube([[Fo[0],y0+.006,.012],[Fo[0],Fo[1]-.02,.012],[Fo[0]+sg*.005,To[1]-.03,.012],[Fo[0]+sg*.004,y1-.008,.014+toe*.6]],[(wd*.84,.013),(wd*.95,.013),(wd*1.14,.013),(wd*.6,.012)],sole,lambda V,d=d,To=To:{'foot_'+d:sm(To[1]-.03,To[1]+.03,V[:,1]),'toe_'+d:1-sm(To[1]-.03,To[1]+.03,V[:,1])},seg=10,n=10,ref=(1,0,0),cap=(.5,.5),p=3.5)
            if cuff is not None: f.tube([top+[0,0,.012],top-[0,0,.022]],[(r*1.24,r*1.28)]*2,cuff,'near',seg=16,n=3,ref=(1,0,0),cap=(.25,.25))
    def pad(s,d,r,slot,trim,lay=2,out=.03,up=.02,tilt=.5,drop=.045,w='uarm_'):
        f=s.f;sg=SG[d];S=s.J['uarm_'+d]+np.array([sg*out,0,up])
        for l in range(lay):
            c=S+np.array([sg*drop*.75,0,-drop])*l;rr=np.array(r)*(1-.09*l)
            def fn(u,v,c=c,rr=rr):
                a=u*2*math.pi;b=math.radians(6+82*v);q=np.array([math.sin(b)*math.cos(a)*rr[0],math.sin(b)*math.sin(a)*rr[1],math.cos(b)*rr[2]]);ct,st=math.cos(tilt*sg),math.sin(tilt*sg);return c+np.array([q[0]*ct+q[2]*st,q[1],-q[0]*st+q[2]*ct])
            f.sheet(fn,20,7,.012,slot,w+d,cu=True)
            f.tube([fn(u,1.) for u in np.linspace(0,1,25)],[.0095]*25,trim,w+d,seg=6,n=25,cap=(0,0))
        return S

# ---------- Waffen: Griff im Ursprung, f = nach vorn, u = oben, a = rechts ----------
def weapon(f,t,M,w):
    # M(a,f,u) -> Weltpunkt ; ax Achsen
    T=lambda P:np.array([M(*p) for p in P]);X=M(1,0,0)-M(0,0,0);Fd=M(0,1,0)-M(0,0,0);U=M(0,0,1)-M(0,0,0);R=np.stack([X,Fd,U],1)
    tb=lambda P,r,s,**k:f.tube(T(P),r,s,w,ref=X,**k)
    if t=='p':   # Kunai
        tb([(0,-.075,0),(0,.075,0)],[.017,.015],LEATHER,seg=8,cap=(.4,.4))
        for q in(-.045,-.015,.015,.045): tb([(0,q-.007,0),(0,q+.007,0)],[.0205,.0205],B,seg=8,n=2,cap=(.3,.3))
        a=np.linspace(0,2*math.pi,17);tb([(math.cos(x)*.036,-.115+math.sin(x)*.036,0) for x in a],[.0095]*17,METAL,seg=6,n=17,cap=(0,0))
        tb([(0,.07,0),(0,.10,0)],[(.034,.024),(.022,.018)],GOLD,seg=8,n=3)
        f.blade(T([(0,.095,0),(0,.16,0),(0,.23,0),(0,.42,0),(0,.70,0)]),[.022,.075,.088,.055,.001],[.018,.022,.022,.016,.001],METAL,w,X)
        for s in(1,-1): f.blade(T([(0,.15,s*.0225),(0,.26,s*.0235),(0,.40,s*.017)]),[.003,.016,.002],[.003,.004,.002],GLOW,w,X)
        return .7
    if t=='n':   # Lanze
        tb([(0,-.62,0),(0,-.55,0),(0,-.2,0),(0,.16,0)],[.02,.042,.030,.032],WOOD,seg=10,cap=(.8,.2))
        tb([(0,-.10,0),(0,.10,0)],[.0365,.0365],LEATHER,seg=10,n=4,cap=(.1,.1));tb([(0,-.60,0),(0,-.53,0)],[.05,.05],GOLD,seg=10,n=3,cap=(.6,.6))
        tb([(0,.13,0),(0,.17,0),(0,.23,0),(0,.29,0),(0,.36,0)],[.17,.16,.125,.085,.066],METAL,seg=20,n=10,cap=(.05,.05));tb([(0,.125,0),(0,.14,0)],[.175,.175],GOLD,seg=20,n=2,cap=(.06,.06))
        tb([(0,.35,0),(0,.9,0),(0,1.7,0),(0,2.12,0)],[.072,.062,.036,.022],A,seg=12,n=10,cap=(.1,.1))
        # Spiralband
        k=np.linspace(0,1,40);tb([(math.cos(x*17)*(.075-.041*x),.42+1.42*x,math.sin(x*17)*(.075-.041*x)) for x in k],[.0135]*40,B,seg=5,n=40,cap=(.3,.3))
        for q,r in((.38,.084),(1.05,.069),(1.86,.044)): tb([(0,q-.018,0),(0,q+.018,0)],[r,r-.002],GOLD,seg=12,n=3,cap=(.3,.3))
        f.blade(T([(0,1.86,0),(0,1.94,0),(0,2.02,0),(0,2.25,0)]),[.03,.072,.06,.001],[.03,.034,.026,.001],METAL,w,X);tb([(0,1.80,.0),(0,1.84,0)],[.05,.05],GLOW,seg=10,n=2);return 2.25
    if t=='b':   # Mondstab
        tb([(0,-.95,0),(0,-.90,0),(0,.1,0),(0,1.02,0)],[.012,.021,.019,.018],WOOD,seg=8,cap=(.5,.2));tb([(0,-.11,0),(0,.11,0)],[.0235,.0235],LEATHER,seg=8,n=4,cap=(.2,.2));tb([(0,-.95,0),(0,-.88,0)],[.03,.028],GOLD,seg=8,n=3)
        for q in(.16,.95): tb([(0,q-.015,0),(0,q+.015,0)],[.03,.03],GOLD,seg=10,n=3,cap=(.5,.5))
        tb([(0,1.0,0),(0,1.05,0),(0,1.10,0)],[.024,.046,.022],GOLD,seg=10,n=6)
        a=np.linspace(-2.45,2.45,25);tb([(math.sin(x)*.17,1.28-math.cos(x)*.17,0) for x in a],[(.004+.034*math.cos(x/2.45*1.5)**.8,.004+.02*math.cos(x/2.45*1.5)**.8) for x in a],GOLD,seg=8,n=25,cap=(.2,.2))
        f.ball(M(0,1.29,0),.066,GLOW,w,nu=12,nv=8);
        for s in(-1,1): tb([(s*.09,1.09,0),(s*.10,1.02,.0),(s*.10,.93,0)],[.004,.004,.004],GOLD,seg=5,n=4);f.ball(M(s*.10,.90,0),(.018,.018,.026),B,w,nu=8,nv=6)
        return 1.29
    if t=='r':   # Handkanone als Turm
        tb([(0,-.02,-.10),(0,.0,.02)],[(.024,.034)]*2,LEATHER,seg=10,n=4);tb([(0,-.14,.10),(0,-.12,.10),(0,.10,.10),(0,.62,.10),(0,.78,.10)],[.04,.10,.125,.105,.112],METAL,seg=18,n=14,cap=(.8,.05))
        f.ball(M(0,-.20,.10),.038,GOLD,w,nu=10,nv=8)
        for q,r in((-.02,.137),(.28,.128),(.56,.12)): tb([(0,q-.022,.10),(0,q+.022,.10)],[r,r],GOLD,seg=18,n=3,cap=(.2,.2))
        tb([(0,.77,.10),(0,.80,.10),(0,.90,.10)],[.115,.15,.15],METAL,seg=18,n=5,cap=(.05,.02));tb([(0,.895,.10),(0,.906,.10)],[.105,.105],GLOW,seg=16,n=2,cap=(.05,.05))
        for i in range(6): a=i*math.pi/3;f.box(M(math.cos(a)*.128,.945,.10+math.sin(a)*.128),(.036,.052,.026),METAL,w,R=R@np.array([[math.sin(a),0,math.cos(a)],[0,1,0],[-math.cos(a),0,math.sin(a)]]),bev=.25)
        tb([(0,.05,.21),(0,.05,.25)],[.03,.018],GOLD,seg=8,n=3);tb([(0,.05,.25),(0,.0,.29),(0,-.03,.28)],[.006,.006,.005],WOOD,seg=5,n=5);f.ball(M(0,-.035,.283),.013,GLOW,w,nu=8,nv=5)
        tb([(0,.36,-.02),(0,.36,-.12)],[(.026,.03)]*2,WOOD,seg=8,n=3);return 1.02
    if t=='q':   # Schwert
        tb([(0,-.11,0),(0,.075,0)],[(.019,.016)]*2,LEATHER,seg=8,n=4)
        for q in np.linspace(-.09,.05,5): tb([(0,q-.006,0),(0,q+.006,0)],[(.0225,.0195)]*2,B,seg=8,n=2,cap=(.3,.3))
        f.ball(M(0,-.145,0),(.034,.034,.034),GOLD,w,nu=10,nv=8);f.ball(M(0,-.182,0),.014,GLOW,w,nu=8,nv=6)
        for s in(-1,1): tb([(0,.095,0),(s*.09,.10,0),(s*.16,.15,0),(s*.175,.225,0)],[(.024,.024),(.021,.019),(.016,.014),(.003,.003)],GOLD,seg=8,n=9,cap=(.2,0))
        f.ball(M(0,.10,0),(.045,.04,.034),GOLD,w,nu=12,nv=8,R=None);f.ball(M(0,.105,.03),.018,GLOW,w,nu=8,nv=6);f.ball(M(0,.105,-.03),.018,GLOW,w,nu=8,nv=6)
        f.blade(T([(0,.11,0),(0,.2,0),(0,.34,0),(0,.9,0),(0,1.06,0),(0,1.2,0)]),[.034,.043,.037,.034,.026,.001],[.012,.0125,.012,.0095,.008,.001],METAL,w,X)
        for s in(1,-1): f.blade(T([(0,.16,s*.0105),(0,.24,s*.0118),(0,.88,s*.0088),(0,1.0,s*.007)]),[.003,.010,.007,.001],[.002,.0034,.003,.001],GLOW,w,X)
        return 1.2
    if t=='k':   # Zepter
        tb([(0,-.30,0),(0,-.24,0),(0,.0,0),(0,.62,0)],[.016,.030,.026,.024],GOLD,seg=10,cap=(.8,.2));tb([(0,-.10,0),(0,.10,0)],[.0315,.0315],LEATHER,seg=10,n=4,cap=(.2,.2));f.ball(M(0,-.31,0),.04,GLOW,w,nu=10,nv=8)
        for q in(.16,.40,.62): tb([(0,q-.02,0),(0,q,0),(0,q+.02,0)],[.028,.044,.028],GOLD,seg=10,n=5)
        f.ball(M(0,.82,0),.115,METAL,w,nu=16,nv=12)
        for i in range(6):
            a=i*math.pi/3;c,s=math.cos(a),math.sin(a);f.sheet(lambda u,v:M(c*(.085+.10*math.sin(math.pi*v)**.8*u),.66+.32*v,s*(.085+.10*math.sin(math.pi*v)**.8*u)),3,9,.026,GOLD,w,hard=True)
        tb([(0,.96,0),(0,1.0,0)],[.03,.03],GOLD,seg=8,n=2);f.box(M(0,1.09,0),(.024,.105,.022),GOLD,w,R=R,bev=.3);f.box(M(0,1.105,0),(.072,.024,.022),GOLD,w,R=R,bev=.3);f.ball(M(0,1.105,0),(.03,.03,.034),GLOW,w,nu=8,nv=6);return 1.2

# ---------- Die sechs ----------
def fig(t,path):
    b=Body(t,path);f=b.start();J=b.J;V,W=b.V,b.W;C=J['head'].copy();sh=J['uarm_l'][2];hip=J['thigh_l'][2];z=V[:,2];arm=b.arm
    legs=b.w('thigh_l','thigh_r','shin_l','shin_r');torso=(arm<.5);tail={}
    zone={'p':(hip+.02,sh-.03,0),'n':(hip+.04,sh-.03,0),'b':(-1,sh-.05,1),'r':(hip+.08,sh-.03,0),'q':(hip+.17,sh-.12,0),'k':(hip+.13,sh-.03,0)}[t]
    def verdeckt(q):
        q=list(q);zz=z[q];return (arm[q].max()<.02 and zz.min()>zone[0] and zz.max()<zone[1]) or (t=='b' and legs[q].mean()>.6 and zz.min()>.42)
    def skin(slotT,slotA,slotL):
        s=lambda q:slotA if arm[list(q)].mean()>.5 else (slotL if (legs[list(q)].mean()>.6) else slotT);F=[q for q in b.Ft if b.w('head')[list(q)].mean()<.3 and not verdeckt(q)];u=sorted({i for q in F for i in q});m={a:i for i,a in enumerate(u)};f.add(V[u],[tuple(m[i] for i in q) for q in F],[s(q) for q in F],W[u])
    def neck(slot=SKIN,r=.052): f.tube([J['neck']-[0,.0,.05],J['neck']+[0,0,.02],C+[0,.012,.06]],[r*1.25,r,r],slot,'near',seg=14,n=6)
    R={'p':.172,'n':.160,'b':.158,'r':.160,'q':.158,'k':.162}[t];hc=C+np.array([0,-.010 if t!='r' else -.03,R*.93])
    onb=lambda P,o:np.array(P)
    if t=='p':
        skin(UNDER,UNDER,A);b.hands(LEATHER);neck(UNDER)
        tm=(arm<.8)&(b.w('neck','head')<.5)&(z>hip-.02);f.shell(V,b.Ft,W,tm,.016,A,smooth=2)
        # überkreuzte Jacke: Kanten
        def surf(x,zz,o):
            cy,rx,ry=b.ell(zz);return [x,cy-ry*math.sqrt(max(.05,1-(x/(rx*1.02))**2.4))-o,zz]
        zt=sh-.03
        for sg in(1,-1): f.tube([surf(sg*x,zz,.034+(.010 if sg>0 else 0)) for x,zz in((.105,zt+.05),(.075,zt-.02),(.02,zt-.12),(-.05,zt-.21),(-.105,zt-.29))],[(.022,.014)]*5,B,'near',seg=8,n=14,ref=(1,0,1),cap=(.4,.4))
        b.robe([hip+.135,hip+.10,hip+.06],[.024,.030,.026],LEATHER,th=.02,nv=5)
        f.box([.0,b.ell(hip+.10)[0]-b.ell(hip+.10)[2]-.045,hip+.10],(.034,.016,.028),GOLD,'pelvis',bev=.35)
        b.robe([hip+.09,hip+.0,hip-.13,hip-.23],[.018,.035,.06,.075],A,b.wskirt(hip+.12,foot=hip-.55),back=LINING,gap=34,fold=.03,nf=8)
        for d in'lr':
            for i in range(5): t0=.18+i*.145;b.limb('farm_'+d,'hand_'+d,t0,t0+.15,[(.056-.0036*i,.056-.0036*i)]*2,[B,WHITE][i%2],n=3,seg=12,cap=(.25,.25))
            b.limb('uarm_'+d,'farm_'+d,-.05,.62,[(.066,.07),(.066,.068),(.074,.074)],A,n=8,cap=(.4,.1));b.limb('uarm_'+d,'farm_'+d,.56,.64,[(.079,.079)]*2,B,n=3,cap=(.2,.2))
        b.boots(LEATHER,DARK,h=.62,cuff=B)
        # Kapuze = runder Bauernkopf
        head(f,hc,R,'mut',1.05,1.,'grin')
        for x,l,s_ in((-.55,.30,.06),(-.22,.36,.07),(.1,.31,.075),(.42,.34,.06)):
            tuft(f,[hc+R*np.array([x*.8,-.62,.78]),hc+R*np.array([x*.95,-.93,.62]),hc+R*np.array([x*1.1+.05,-1.0,.40]),hc+R*np.array([x*1.15+.12,-.98,.62-l*1.35])],.044,.016)
        hr=np.array([1.05,1.17,1.13])*R;hcc=hc+[0,.012,.012];cowl(f,hcc,hr,A,46,LINING,tilt=-.06);rim(f,hcc,hr*1.0,A,46,.011,tilt=-.06)
        f.tube([hcc+[0,-.055,hr[2]*.97],hcc+[0,-.055,hr[2]*1.0]],[.001,.001],A,'head',n=2)
        # Stirnband um die Kapuze mit Platte, Knoten hinten
        sb=lambda a,o=0.:hcc+np.array([math.sin(a)*hr[0]*.86*(1+o),-math.cos(a)*hr[1]*.86*(1+o),hr[2]*(.56+.10*math.cos(a))])
        f.tube([sb(a) for a in np.linspace(0,2*math.pi,37)],[(.026,.012)]*37,B,'head',seg=9,n=37,ref=(0,0,1),cap=(0,0))
        for sg in(-1,1): q=sb(math.pi,.04);tuft(f,[q,q+[sg*.03,.035,.012],q+[sg*.055,.05,-.04],q+[sg*.065,.045,-.115]],.026,.008,slot=B,n=8)
        f.ball(sb(math.pi,.05),(.02,.016,.02),B,'head',nu=9,nv=7)
        f.box(sb(0,.10),(.052,.010,.027),GOLD,'head',R=np.array([[1,0,0],[0,.88,-.47],[0,.47,.88]]),bev=.5);f.ball(sb(0,.17),(.014,.010,.016),GLOW,'head',nu=10,nv=6)
        # Schal
        a=np.linspace(0,2*math.pi,25);nk=J['neck']+[0,-.008,.045]
        for i,(r,h,s_) in enumerate(((.104,-.004,.040),(.108,.048,.037))): f.tube([nk+[math.sin(x)*r,-math.cos(x)*r*1.02,h+.012*math.sin(x*2+i*2)+.012*math.cos(x)] for x in a],[(s_,s_*.92)]*25,B,lambda V:{'neck':np.full(len(V),.45),'chest':np.full(len(V),.55)},seg=9,n=25,ref=(0,0,1),cap=(0,0))
        for d in'lr':
            sg=SG[d];p0=nk+[sg*.035,.105,.01];p1=p0+[sg*.035,.05,-.20];p2=p1+[sg*.025,.03,-.23];tail[d]=(p0,p1,p2)
            f.sheet(lambda u,v:p0+(p2-p0)*v+np.array([(u-.5)*(.062+.05*v),.02*math.sin(v*5+sg)+.012*math.cos(u*6),(-.035 if .3<u<.7 else 0)*0+(abs(u-.5)*.09*sm(.8,1,v))]),6,14,.012,B,lambda V,d=d,p0=p0,p2=p2:(lambda q:{'chest':1-sm(0,.14,q),'t'+d+'1':sm(0,.14,q)*(1-sm(.38,.62,q)),'t'+d+'2':sm(.38,.62,q)})((p0[2]-V[:,2])/(p0[2]-p2[2])))
        # Tasche und Rolle hinten (asymmetrisch)
        cy,rx,ry=b.ell(hip+.05);f.box([rx*.95,cy+.035,hip+.02],(.035,.05,.05),LEATHER,'pelvis',bev=.35);f.box([rx*.95+.012,cy+.035,hip+.045],(.032,.053,.028),WOOD,'pelvis',bev=.3)
        f.tube([[-.13,cy+ry+.05,hip+.115],[.13,cy+ry+.05,hip+.115]],[.032,.032],WHITE,'pelvis',seg=12,n=4,ref=(0,0,1),cap=(.05,.05));f.tube([[-.02,cy+ry+.05,hip+.115],[.02,cy+ry+.05,hip+.115]],[.035,.035],B,'pelvis',seg=12,n=2,ref=(0,0,1),cap=(.05,.05))
    if t=='n':
        skin(UNDER,UNDER,UNDER);b.hands(LEATHER);neck(UNDER)
        tm=(arm<.6)&(b.w('neck','head')<.35)&(z>hip+.16);f.shell(V,b.Ft,W,tm,lambda Q:.024+.014*sm(sh-.18,sh-.08,Q[:,2])*(Q[:,1]<0),METAL,smooth=3)
        b.robe([hip+.22,hip+.19],[.042,.044],GOLD,nv=3,th=.02);b.robe([sh+.035,sh+.075,sh+.10],[-.10,-.125,-.12],GOLD,nv=4,th=.02,ey=[-.0,-.02,-.02])
        # Bauchplatten
        for i in range(3): zz=hip+.165-i*.052;b.robe([zz+.03,zz-.022],[.028+.004*i,.036+.006*i],METAL if i%2 else METAL,nv=3,th=.014)
        b.robe([hip+.055,hip+.02],[.045,.047],LEATHER,nv=3,th=.02);cy,rx,ry=b.ell(hip+.04)
        # Wappenrock vorn/hinten + Hüftplatten
        def flap(y0,sgn,wd,l,slot):
            f.sheet(lambda u,v:np.array([(u-.5)*wd*(1+.25*v),y0+sgn*(.012+.05*v+.015*math.cos(u*9)*v),hip+.03-l*v-(.05*(1-abs(2*u-1))*v)]),9,9,.012,slot,b.wskirt(hip+.05,foot=hip-.62,share=.75),LINING,out=(0,sgn,0))
            f.tube([np.array([(u-.5)*wd*1.25,y0+sgn*(.062+.015*math.cos(u*9)),hip+.03-l-(.05*(1-abs(2*u-1)))]) for u in np.linspace(0,1,9)],[.0085]*9,GOLD,b.wskirt(hip+.05,foot=hip-.62,share=.75),seg=6,n=9)
        flap(cy-ry-.035,-1,.17,.40,A);flap(cy+ry+.03,1,.20,.42,A)
        for d in'lr':
            sg=SG[d]
            for i in range(3):
                f.sheet(lambda u,v,i=i:np.array([sg*(rx+.045+.018*i+.02*v)*math.cos((u-.5)*1.9),cy+(ry+.07)*math.sin((u-.5)*1.9),hip+.02-.072*i-.085*v]),9,4,.014,METAL,lambda V,d=d,i=i:{'pelvis':np.full(len(V),1-.25*(i+1)),'thigh_'+d:np.full(len(V),.25*(i+1))})
            S=b.pad(d,(.105,.105,.10),METAL,GOLD,lay=3,out=.015,up=.0)
            b.limb('farm_'+d,'hand_'+d,.12,.86,[(.058,.056),(.052,.05),(.046,.046)],METAL,n=6,cap=(.2,.2));b.limb('farm_'+d,'hand_'+d,.80,.94,[(.047,.047),(.062,.062)],GOLD,n=4,cap=(.2,.2))
            K=J['shin_'+d];f.ball(K+[0,-.045,.0],(.056,.04,.062),METAL,'near',nu=14,nv=10);f.ball(K+[0,-.083,.0],(.02,.012,.026),GOLD,'near',nu=8,nv=6)
            b.limb('thigh_'+d,'shin_'+d,.38,.86,[(.088,.088),(.074,.074)],METAL,ref=(1,0,0),n=5,cap=(.1,.1))
        b.boots(METAL,DARK,h=.80,cuff=GOLD,fat=1.05,toe=.012)
        head(f,hc,R,'streng',.95,1.1,'flat',jaw=.36)
        for x,l in((-.45,.34),(-.12,.42),(.25,.36)): tuft(f,[hc+R*np.array([x*.9,-.6,.8]),hc+R*np.array([x*1.0,-.95,.6]),hc+R*np.array([x*1.15,-1.0,.36]),hc+R*np.array([x*1.3+.08,-.99,.55-l*1.3])],.046,.016)
        # Pferdehelm: Schale, Schnauze als Visier darüber, Ohren, Mähne
        hr=np.array([1.12,1.16,1.14])*R;h2=hc+[0,.014,.010];cowl(f,h2,hr,METAL,60,LINING,tilt=-.10);rim(f,h2,hr,GOLD,60,.0105,tilt=-.10)
        sp=h2+[0,0,hr[2]];S=lambda y,zz:h2+[0,y*R,zz*R]
        f.tube([S(.20,1.02),S(-.35,1.26),S(-.95,1.20),S(-1.42,.98),S(-1.72,.76)],[(.105,.10),(.098,.098),(.072,.080),(.054,.058),(.050,.046)],METAL,'head',seg=18,n=18,cap=(.9,.75),p=2.3)
        f.tube([S(-.52,1.62),S(-1.0,1.66),S(-1.50,1.33),S(-1.76,1.03)],[(.020,.010),(.026,.012),(.022,.010),(.006,.006)],GOLD,'head',seg=8,n=10)
        for sg in(-1,1):
            f.ball(S(-.80,1.42)+[sg*.066,0,0],(.012,.026,.020),GLOW,'head',nu=10,nv=8);f.tube([S(-.62,1.60)+[sg*.062,0,0],S(-.85,1.60)+[sg*.074,0,0],S(-1.05,1.48)+[sg*.064,0,0]],[(.010,.012),(.013,.014),(.004,.004)],GOLD,'head',seg=6,n=7)
            f.ball(S(-1.76,.90)+[sg*.026,0,0],(.009,.007,.009),DARK,'head',nu=8,nv=6);f.tube([S(-1.02,.88)+[sg*.05,0,0],S(-1.40,.80)+[sg*.050,0,0],S(-1.72,.66)+[sg*.034,0,0]],[(.005,.008)]*3,DARK,'head',seg=6,n=6)
            e0=S(.02,1.62)+[sg*.062,0,0];f.tube([e0,e0+[sg*.018,-.012,.075],e0+[sg*.016,-.030,.150]],[(.030,.020),(.030,.018),(.002,.002)],METAL,'head',seg=8,n=8,cap=(.3,0));f.tube([e0+[sg*.006,-.014,.015],e0+[sg*.018,-.028,.075],e0+[sg*.014,-.034,.125]],[(.012,.008),(.016,.008),(.002,.002)],B,'head',seg=6,n=6)
        for i in range(9):
            k=i/8;a=math.radians(100-150*k);p0=h2+np.array([0,math.cos(a)*hr[1]*-1*-1,math.sin(a)*hr[2]])*1.0;p0=h2+np.array([0,hr[1]*math.cos(a),hr[2]*math.sin(a)]);o=np.array([0,math.cos(a),math.sin(a)]);dn=np.array([0,math.sin(a),-math.cos(a)])
            l=.12+.05*math.sin(math.pi*min(1,k*1.1));tuft(f,[p0-o*.02,p0+o*l*.45+dn*l*.1,p0+o*l*.8+dn*l*.5,p0+o*l*.75+dn*l*1.1],.026,.050,ref=(1,0,0))
        p0=h2+[0,hr[1]*.95,-.05];p1=p0+[0,.085,-.20];p2=p1+[0,.02,-.24];tail['l']=(p0,p1,p2);tail['r']=(p0,p1,p2)
        for i,(x,k) in enumerate(((0,1.),(.026,.84),(-.026,.88))): tuft(f,[p0+[x*.4,0,0],p0+[x,.075,-.08],p1+[x*1.4,.01,0],p1+[x*1.6,.02,-.12],p0+(p2-p0)*k+[x*1.2,0,0]],.050,.042,wt=lambda V,p0=p0,p2=p2:(lambda q:{'head':1-sm(0,.16,q),'tl1':sm(0,.16,q)*(1-sm(.38,.62,q)),'tl2':sm(.38,.62,q)})((p0[2]-V[:,2])/(p0[2]-p2[2])),n=14)
        f.tube([p0+[0,.02,-.005],p0+[0,.045,-.022]],[.032,.034],GOLD,'head',seg=10,n=3)
    if t=='b':
        skin(A,A,UNDER);b.hands(SKIN);neck(SKIN,.048)
        ws=b.wskirt(hip+.10,foot=.03)
        b.robe([sh+.02,sh-.10,hip+.20,hip+.10,hip,hip-.3,.30,.05],[-.05,.018,.030,.026,.040,.085,.13,.165],A,lambda V:{k:np.where(V[:,2]>hip+.10,0,1)*x for k,x in ws(V).items()}|{'spine':np.where(V[:,2]>hip+.10,1-sm(hip+.20,hip+.36,V[:,2]),0),'chest':np.where(V[:,2]>hip+.10,sm(hip+.20,hip+.36,V[:,2]),0)},back=LINING,nu=44,nv=26,fold=.055,nf=9,ey=[-.0,.02,.03,.028,.045,.10,.15,.185])
        E=[b.ell(q) if q>hip else b.ell(hip) for q in(hip,)][0]
        # Saum
        def hem(zz,ex,ey,r,slot,fo=.055,n=60):
            cy,rx,ry=b.ell(hip);P=[]
            for u in np.linspace(0,1,n): a=u*2*math.pi;x=math.sin(a);y=-math.cos(a);k=(abs(x)**2.3+abs(y)**2.3)**(-1/2.3);g=1+fo*math.cos(a*9);P.append([x*k*(rx+ex)*g,cy+y*k*(ry+ey)*g,zz])
            f.tube(P,[r]*n,slot,ws,seg=6,n=n,cap=(0,0))
        hem(.055,.168,.188,(.016,.010),GOLD);hem(.125,.158,.177,(.007,.007),GOLD,.050)
        b.robe([hip+.155,hip+.115,hip+.075],[.040,.046,.044],B,nv=4,th=.02,ey=[.045,.05,.05]);cy,rx,ry=b.ell(hip+.115);f.ball([0,cy-ry-.062,hip+.115],(.034,.014,.034),GOLD,'spine',nu=14,nv=8);f.ball([0,cy-ry-.074,hip+.115],(.018,.010,.018),GLOW,'spine',nu=10,nv=6)
        # Stola: zwei Bahnen vorn, folgt Körper und Rock
        zs=[sh+.045,sh-.02,sh-.10,hip+.22,hip+.12,hip,hip-.3,.30,.16]
        for sg in(1,-1):
            P=[]
            for i,zz in enumerate(zs):
                k=b.ell(max(zz,hip));x=sg*[.075,.082,.078,.070,.066,.070,.085,.100,.108][i];o=[-.03,.012,.034,.046,.068,.062,.115,.165,.186][i];rx,ry=k[1]+[-.05,-.02,.02,.03,.04,.045,.09,.13,.15][i],k[2]+o;P.append([x,k[0]-ry*math.sqrt(max(.2,1-(x/rx)**2.3)) if i else k[0]-.02,zz])
            P=cat(P,26);f.sheet(lambda u,v:P[min(25,int(v*25+.5))]+np.array([(u-.5)*.072,-.008,0]),4,26,.010,B,lambda V:(lambda q:{k:x*(V[:,2]<=hip+.10) for k,x in q.items()}|{'spine':(V[:,2]>hip+.10)*(1-sm(hip+.20,hip+.36,V[:,2])),'chest':(V[:,2]>hip+.10)*sm(hip+.20,hip+.36,V[:,2])})(ws(V)))
            for zz in(.30,.24): q=P[np.argmin(np.abs(P[:,2]-zz))];f.box(q+[0,-.017,0],(.036,.006,.010),GOLD,ws,bev=.3)
            q=P[np.argmin(np.abs(P[:,2]-.42))];f.box(q+[0,-.017,0],(.009,.006,.034),GOLD,ws,bev=.3);f.box(q+[0,-.018,.008],(.024,.006,.009),GOLD,ws,bev=.3)
        # Schulterkragen
        def coll(u,v): a=u*2*math.pi;r=.07+.135*v;return np.array([math.sin(a)*(r+.045*v*abs(math.sin(a))),J['neck'][1]+.005-math.cos(a)*(r*.80),sh+.075-.105*v**1.6-.028*v*abs(math.sin(a))])
        f.sheet(coll,36,8,.014,B,'near',LINING,cu=True);f.tube([coll(u,1.) for u in np.linspace(0,1,41)],[.0105]*41,GOLD,'near',seg=6,n=41,cap=(0,0));f.tube([coll(u,.02)+[0,0,.018] for u in np.linspace(0,1,25)],[.018]*25,GOLD,'near',seg=8,n=25,cap=(0,0))
        for d in'lr':
            # weite Ärmel
            U,Fa,H=J['uarm_'+d],J['farm_'+d],J['hand_'+d];ax=nrm(H-Fa)
            f.tube([U,U+(Fa-U)*.6,Fa,Fa+(H-Fa)*.5,Fa+(H-Fa)*.95],[(.075,.072),(.062,.064),(.066,.072),(.085,.105),(.105,.150)],A,'near',seg=18,n=14,ref=(0,-1,0),cap=(.4,0.02),X=None)
            f.tube([H-(H-Fa)*.09,H-(H-Fa)*.03],[(.109,.155)]*2,GOLD,'farm_'+d,seg=18,n=2,ref=(0,-1,0),cap=(.05,.02));f.tube([H-(H-Fa)*.045,H-(H-Fa)*.02],[(.095,.14)]*2,LINING,'farm_'+d,seg=18,n=2,ref=(0,-1,0),cap=(.05,.02))
            b.limb('farm_'+d,'hand_'+d,.80,1.04,[(.034,.034),(.032,.032)],UNDER,n=4)
        b.boots(LEATHER,DARK,h=.4)
        head(f,hc,R,'ruhig',.95,.8,'smile',jaw=.44)
        # Haare: glatt, Mittelscheitel, lange Seiten
        cowl(f,hc+[0,.008,.006],np.array([1.05,1.08,1.07])*R,HAIR,72,HAIR,tilt=.42,th=.012)
        for sg in(-1,1):
            for i,(x,y,l) in enumerate(((.62,-.72,1.15),(.80,-.52,1.7),(.94,-.22,1.95))): p=hc+R*np.array([sg*x*.85,y,.55]);tuft(f,[hc+R*np.array([sg*.10,-.80+.2*i,.98-.05*i]),p+[sg*.012,-.018,0],p+[sg*.022,-.012,-R*l*.55],p+[sg*.016,-.004,-R*l]],.034,.016,ref=(0,1,0),n=12)
        p0=hc+[0,R*.98,.02];tail['l']=tail['r']=(p0,p0+[0,.045,-.22],p0+[0,.05,-.44])
        for x,l in((-.62,.38),(-.35,.43),(0,.46),(.35,.43),(.62,.38)): tuft(f,[p0+[x*R*.9,-abs(x)*.05,.05],p0+[x*R*1.05,.015-abs(x)*.03,-.08],p0+[x*R*1.05,.035,-l*.55],p0+[x*R*.9,.04,-l]],.036,.020,wt=lambda V,p0=p0:(lambda q:{'head':1-sm(0,.2,q),'tl1':sm(0,.2,q)*(1-sm(.4,.7,q)),'tl2':sm(.4,.7,q)})((p0[2]-V[:,2])/.44),n=12)
        # Mitra mit Schlitz
        m0=hc+[0,.012,R*.60]
        def mi(u,v):
            a=u*2*math.pi;x=math.sin(a);y=-math.cos(a);h=.43;zz=h*v;r=np.interp(v,[0,.12,.45,.72,1],[1.10,1.10,1.20,.92,.06]);ry=np.interp(v,[0,.12,.45,.72,1],[1.12,1.10,1.02,.70,.10]);return m0+np.array([x*r*R,y*ry*R+.02*v,zz])
        f.sheet(mi,32,16,.014,A,'head',cu=True)
        f.tube([mi(u,.05) for u in np.linspace(0,1,41)],[(.026,.010)]*41,GOLD,'head',seg=8,n=41,ref=(0,0,1),cap=(0,0))
        f.tube([mi(0,v)-[0,.006,0] for v in np.linspace(.08,.96,12)],[(.020,.007)]*12,GOLD,'head',seg=8,n=12);f.tube([mi(u,.44)-[0,.004,0] for u in np.linspace(-.13,.13,11)],[(.018,.007)]*11,GOLD,'head',seg=8,n=11,ref=(0,0,1));f.ball(mi(0,.44)-[0,.012,0],(.022,.012,.028),GLOW,'head',nu=10,nv=8)
        f.tube([mi(u,.62+.24*(u-.06)/.2)*1.0 -[0,.004,0] for u in np.linspace(.05,.16,9)],[(.004,.004)]+[(.012,.010)]*7+[(.003,.003)],DARK,'head',seg=6,n=9,ref=(0,0,1))
        f.ball(m0+[0,.02,.445],.032,GOLD,'head',nu=12,nv=9)
    if t=='r':
        skin(UNDER,UNDER,UNDER);b.hands(METAL,.42);neck(UNDER,.08)
        cy,rx,ry=b.ell(sh-.12)
        # Turm-Rumpf aus Quadersteinen
        T=lambda zz:np.interp(zz,[hip+.02,hip+.10,sh-.12,sh+.06],[.95,.92,1.12,.98])
        X0,Y0=rx*.93,ry*1.16;wt=lambda V:{'spine':1-sm(hip+.10,hip+.24,V[:,2]),'chest':sm(hip+.10,hip+.24,V[:,2])}
        el=lambda a,zz,o:np.array([math.sin(a)*(X0*T(zz)+o),cy-math.cos(a)*(Y0*T(zz)+o),zz])
        f.sheet(lambda u,v:el(u*2*math.pi,hip+.04+(sh+.05-hip-.04)*v,0),36,10,.02,LINING,wt,cu=True)
        rows=5;h=(sh+.045-hip-.05)/rows;nb=11
        for r in range(rows):
            for i in range(nb):
                a0=(i+.5*(r%2))/nb*2*math.pi;da=2*math.pi/nb*.47;z0=hip+.05+h*(r+.5);n0=len(f.V)
                front=abs((a0+math.pi)%(2*math.pi)-math.pi)
                if front<.5 and r in(2,3): continue
                f.box((0,0,0),(1,1,1),METAL if (i*7+r*3)%5 else A,wt,bev=.12,X=lambda Q:np.array([el(a0+q[0]*da,z0+q[2]*h*.45,.012+.022*q[1]) for q in Q]),shade=.05*((i*5+r*3)%3))
        # Wappen: Tor
        z1=hip+.05+h*3;f.tube([el(0,z1-h*.95,.03),el(0,z1+h*.35,.034),el(0,z1+h*.85,.03)],[(.082,.02),(.082,.022),(.05,.018)],GOLD,wt,seg=14,n=8,p=3,cap=(.2,.6));f.tube([el(0,z1-h*.80,.048),el(0,z1+h*.30,.052),el(0,z1+h*.62,.048)],[(.055,.012),(.055,.013),(.03,.010)],DARK,wt,seg=12,n=7,p=3)
        for x in(-.028,0,.028): f.tube([el(0,z1-h*.78,.062)+[x,0,0],el(0,z1+h*.42,.066)+[x,0,0]],[.0055]*2,GLOW,wt,seg=6,n=4)
        for zz in(hip+.045,sh+.055): f.tube([el(a,zz,.024) for a in np.linspace(0,2*math.pi,41)],[(.020,.018)]*41,GOLD,wt,seg=8,n=41,cap=(0,0))
        b.robe([hip+.05,hip+.0,hip-.05],[.045,.055,.05],LEATHER,nv=4,th=.03);cy2,rx2,ry2=b.ell(hip);f.box([0,cy2-ry2-.075,hip],(.055,.022,.045),GOLD,'pelvis',bev=.35);f.box([0,cy2-ry2-.095,hip],(.026,.012,.020),GLOW,'pelvis',bev=.35)
        for i in range(8):
            a=(i+.5)/8*2*math.pi;x,y=math.sin(a),-math.cos(a);Q=np.array([[math.cos(a),-x*0,0],[0,1,0],[0,0,1]]);R2=np.array([[math.cos(a),-math.sin(a)*-1*-1,0],[math.sin(a),math.cos(a),0],[0,0,1]])
            for j in(0,1): f.box([x*(rx2+.075+.02*j),cy2+y*(ry2+.085+.02*j),hip-.075-.095*j],(.088,.020,.058),METAL if j==0 else A,b.wskirt(hip+.03,foot=hip-.42,share=.8),R=R2,bev=.35)
        for d in'lr':
            sg=SG[d];U=J['uarm_'+d];pd='uarm_'+d
            # Schulter = kleiner Turm
            ax=nrm(np.array([sg*.42,0,.9]));c=U+[sg*.045,0,.005]
            f.tube([c-ax*.09,c-ax*.02,c+ax*.075,c+ax*.10],[.125,.135,.118,.142],METAL,pd,seg=18,n=9,ref=(0,-1,0),cap=(.4,.02));f.tube([c+ax*.085,c+ax*.107],[.150,.150],GOLD,pd,seg=18,n=3,ref=(0,-1,0),cap=(.1,.02));f.tube([c-ax*.10,c-ax*.075],[.136,.140],GOLD,pd,seg=18,n=3,ref=(0,-1,0),cap=(.1,.1))
            e1=np.array([0,-1.,0]);e2=np.cross(ax,e1)
            for i in range(6): a=i*math.pi/3;o=e1*math.cos(a)+e2*math.sin(a);tt=np.cross(ax,o);f.box(c+ax*.140+o*.118,(.040,.026,.036),METAL,pd,R=np.stack([tt,o,ax],1),bev=.25)
            b.limb('uarm_'+d,'farm_'+d,.35,1.02,[(.080,.080),(.078,.078)],LINING,n=5);b.limb('farm_'+d,'hand_'+d,.10,.92,[(.088,.088),(.100,.100),(.094,.094)],METAL,n=7,seg=16,cap=(.2,.15))
            for q in(.12,.90): b.limb('farm_'+d,'hand_'+d,q-.045,q+.045,[(.104,.104)]*2,GOLD,n=3,seg=16,cap=(.2,.2))
            b.limb('thigh_'+d,'shin_'+d,.25,.88,[(.125,.125),(.105,.105)],METAL,ref=(1,0,0),n=5,seg=16,cap=(.15,.15));K=J['shin_'+d];f.box(K+[0,-.085,.0],(.066,.034,.060),GOLD,'near',bev=.4)
        b.boots(METAL,DARK,h=.86,fat=1.62,cuff=GOLD)
        # Helm: runder Turm mit Sehschlitz, Glutaugen
        hc=C+np.array([0,-.012,.115]);r0=.148
        f.tube([hc+[0,0,-.135],hc+[0,0,-.06],hc+[0,0,.09],hc+[0,0,.125]],[r0*1.02,r0,r0*.97,r0*1.12],METAL,'head',seg=24,n=12,ref=(1,0,0),cap=(.1,.02))
        f.tube([hc+[0,0,.115],hc+[0,0,.140]],[r0*1.17]*2,GOLD,'head',seg=24,n=3,ref=(1,0,0),cap=(.08,.02));f.tube([hc+[0,0,-.135],hc+[0,0,-.110]],[r0*1.10]*2,GOLD,'head',seg=24,n=3,ref=(1,0,0),cap=(.08,.08))
        for i in range(7): a=(i+.5)*2*math.pi/7;f.box(hc+[math.sin(a)*r0*1.02,-math.cos(a)*r0*1.02,.185],(.040,.026,.048),METAL,'head',R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]),bev=.25)
        cl=lambda a,zz,o:hc+np.array([math.sin(a)*(r0+o),-math.cos(a)*(r0+o),zz])
        f.tube([cl(a,.012,.0) for a in np.linspace(-1.02,1.02,15)],[(.032,.010)]*15,DARK,'head',seg=8,n=15,ref=(0,0,1),p=3.);
        for sg in(-1,1): f.tube([cl(sg*q,-.004+.026*(q-.16)/.4,.012) for q in np.linspace(.16,.62,7)],[(.007,.005),(.017,.007),(.021,.008),(.020,.008),(.016,.007),(.010,.006),(.003,.004)],GLOW,'head',seg=8,n=7,ref=(0,0,1))
        f.tube([cl(a,.056-.02*math.cos(a*1.4),.012) for a in np.linspace(-1.1,1.1,15)],[(.015,.014)]*15,GOLD,'head',seg=8,n=15,ref=(0,0,1));f.tube([cl(0,.05,.014),cl(0,-.03,.026),cl(0,-.105,.016)],[(.016,.014),(.015,.014),(.022,.012)],GOLD,'head',seg=8,n=8)
        for sg in(-1,1):
            for q in range(3): f.tube([cl(sg*(.30+.20*q),-.040,.002),cl(sg*(.30+.20*q),-.088,.004)],[(.007,.005)]*2,DARK,'head',seg=6,n=3)
        f.setcape=1;cape(b,f,sh+.02,.24,.30,.34,B,LINING,.085)
    if t=='q':
        skin(UNDER,UNDER,UNDER);b.hands(UNDER);neck(SKIN,.043)
        tm=torso&(z>hip+.13)&(z<sh-.03);f.shell(V,b.Ft,W,tm,.014,A,smooth=4);tm=torso&(z>hip+.30)&(z<sh+.015);f.shell(V,b.Ft,W,tm,.020,METAL,smooth=5)
        zz=hip+.31;b.robe([zz+.012,zz-.012],[.024,.024],GOLD,nv=3,th=.012);cy,rx,ry=b.ell(sh-.09);f.ball([0,cy-ry-.028,sh-.07],(.026,.012,.032),GLOW,'chest',nu=10,nv=8);f.ball([0,cy-ry-.020,sh-.07],(.036,.012,.043),GOLD,'chest',nu=12,nv=8)
        b.robe([hip+.17,hip+.135,hip+.095],[.022,.030,.034],GOLD,nv=4,th=.016);cy,rx,ry=b.ell(hip+.13);f.ball([0,cy-ry-.045,hip+.135],(.030,.012,.030),GLOW,'pelvis',nu=10,nv=8)
        ws=b.wskirt(hip+.10,foot=.02,share=.85);ex=[.026,.050,.105,.175,.245];ey=[.03,.06,.125,.205,.29];zs=[hip+.115,hip+.02,hip-.25,.33,.05]
        b.robe(zs,ex,A,ws,back=LINING,gap=95,nu=44,nv=20,fold=.05,nf=10,ey=ey)
        cyh,rxh,ryh=b.ell(hip)
        def sk(a,zz,o=0.):
            i=np.interp(zz,zs[::-1],np.arange(5)[::-1]);x_=np.interp(i,range(5),ex);y_=np.interp(i,range(5),ey);e=b.ell(max(zz,hip));x=math.sin(a);y=-math.cos(a);k=(abs(x)**2.3+abs(y)**2.3)**(-1/2.3);v=i/4;g=1+.05*v*math.cos(a*10);return np.array([x*k*(e[1]+x_+o)*g,e[0]+y*k*(e[2]+y_+o)*g,zz])
        for sg in(1,-1):
            f.tube([sk(sg*math.radians(47.5*(.15+.85*v)),hip+.115+(.05-hip-.115)*v,.004) for v in np.linspace(0,1,14)],[(.013,.012)]*14,GOLD,ws,seg=6,n=14)
        g=math.radians(47.5);f.tube([sk(a,.055,.004) for a in np.linspace(g,2*math.pi-g,60)],[(.012,.013)]*60,GOLD,ws,seg=6,n=60)
        # kurzer Überrock aus Zacken
        for i in range(9):
            a=g*.62+(2*math.pi-1.24*g)*i/8;f.sheet(lambda u,v,a=a:sk(a+(u-.5)*.62*(1-.86*v**1.6),hip+.10-.29*v,.020+.012*math.sin(math.pi*u)),5,7,.012,B,ws,LINING)
        def coll(u,v): a=math.radians(38)+u*(2*math.pi-math.radians(76));r=.062+.075*v**1.3;return np.array([math.sin(a)*r,J['neck'][1]+.012-math.cos(a)*r*.95,sh+.045+.165*v*(.62+.38*math.sin(math.pi*u))])
        f.sheet(coll,20,7,.010,B,'chest',GOLD);f.tube([coll(u,1.) for u in np.linspace(0,1,24)],[.008]*24,GOLD,'chest',seg=6,n=24)
        for d in'lr':
            sg=SG[d];b.pad(d,(.078,.080,.072),METAL,GOLD,lay=2,out=.008,up=.004);S_=J['uarm_'+d];f.tube([S_+[sg*.03,0,.05],S_+[sg*.075,.008,.115],S_+[sg*.085,.02,.18]],[(.022,.018),(.017,.013),(.001,.001)],GOLD,'uarm_'+d,seg=8,n=8)
            b.limb('farm_'+d,'hand_'+d,.10,.90,[(.044,.046),(.040,.042),(.034,.036)],METAL,n=6,cap=(.2,.2));b.limb('farm_'+d,'hand_'+d,.04,.13,[(.056,.056),(.047,.047)],GOLD,n=3,cap=(.2,.2))
            K=J['shin_'+d];f.ball(K+[0,-.040,.020],(.036,.026,.048),GOLD,'near',nu=10,nv=8)
        b.boots(METAL,DARK,h=.92,fat=.86,cuff=GOLD)
        head(f,hc,R,'edel',1.02,.75,'smile',jaw=.46)
        # Haare
        cowl(f,hc+[0,.008,.008],np.array([1.06,1.10,1.08])*R,HAIR,70,HAIR,tilt=.40,th=.012)
        for sg,x,l,wd in((-1,.30,.62,.050),(-1,.62,.95,.046),(1,.10,.42,.046),(1,.44,.72,.052),(1,.74,1.1,.042)): tuft(f,[hc+R*np.array([.05*sg,-.72,1.0]),hc+R*np.array([sg*x*.7,-.98,.74]),hc+R*np.array([sg*x*1.12,-.98,.42]),hc+R*np.array([sg*(x*1.25+.05),-.86,.72-l])],wd,.017,n=11)
        for sg in(-1,1): tuft(f,[hc+R*np.array([sg*.75,-.62,.5]),hc+R*np.array([sg*.98,-.62,0]),hc+R*np.array([sg*.99,-.58,-.8]),hc+R*np.array([sg*.84,-.60,-1.65])],.030,.020,ref=(0,1,0),n=12)
        p0=hc+[0,R*.9,.02]
        for d in'lr':
            sg=SG[d];a0=p0+[sg*.055,0,.02];a1=a0+[sg*.045,.10,-.30];a2=a1+[sg*.02,.07,-.36];tail[d]=(a0,a1,a2);wt=lambda V,d=d,a0=a0,a2=a2:(lambda q:{'head':1-sm(0,.16,q),'t'+d+'1':sm(0,.16,q)*(1-sm(.36,.62,q)),'t'+d+'2':sm(.36,.62,q)})((a0[2]-V[:,2])/(a0[2]-a2[2]))
            for x,y,l,wd in((0,0,1,.060),(.055,-.03,.86,.048),(-.04,.02,.93,.052),(.03,.035,.78,.045)):
                P=[a0+[sg*x*.5,y*.3,.03],a0+[sg*(x+.02),.06+y,-.10],a1+[sg*x,y,0],a1+[sg*(x*1.1+.02),y+.045,-.16],a0+(a2-a0)*l+[sg*x*1.1,y+.03,0]];tuft(f,P,wd,.032,wt=wt,n=16)
        # Krone
        k0=hc+[0,.004,R*.80];rk=R*.80
        def kr(u,v): a=u*2*math.pi;n_=8;pk=abs(((u*n_+.5)%1)-.5)*2;h=.055+.105*(1-pk)**1.2;h*=1.+.28*max(0,math.cos(a));r=rk*(1+.32*v*(h/.15));return k0+np.array([math.sin(a)*r,-math.cos(a)*r*1.04,h*v])
        f.sheet(kr,64,5,.012,GOLD,'head',cu=True);f.tube([kr(u,.10)*1. for u in np.linspace(0,1,49)],[(.016,.011)]*49,GOLD,'head',seg=8,n=49,ref=(0,0,1),cap=(0,0))
        for i in range(8): p=kr(i/8,1.);f.ball(p+[0,0,.010],.0175,WHITE if i else GLOW,'head',nu=10,nv=7)
        for i in range(8): p=kr(i/8,.33);o=nrm((p-k0)*[1,1,0]);f.ball(p+o*.010,(.010,.010,.013),GLOW if i%2==0 else B,'head',nu=8,nv=6)
    if t=='k':
        skin(UNDER,UNDER,UNDER);b.hands(LEATHER);neck(SKIN,.056)
        tm=(arm<.6)&(b.w('neck','head')<.4)&(z>hip+.10);f.shell(V,b.Ft,W,tm,lambda Q:.024+.012*sm(sh-.2,sh-.08,Q[:,2])*(Q[:,1]<0),METAL,smooth=4)
        cy,rx,ry=b.ell(sh-.10);
        # Löwen-Wappen (Sonne) auf der Brust
        for i in range(8): a=i*math.pi/4;p=np.array([math.sin(a),0,math.cos(a)]);f.tube([[p[0]*.03,cy-ry-.046,sh-.12+p[2]*.03],[p[0]*.078,cy-ry-.044,sh-.12+p[2]*.078]],[(.014,.008),(.001,.003)],GOLD,'chest',seg=6,n=3,ref=(p[2],0,-p[0]))
        f.ball([0,cy-ry-.046,sh-.12],(.038,.016,.038),GOLD,'chest',nu=14,nv=8);f.ball([0,cy-ry-.060,sh-.12],(.018,.010,.018),GLOW,'chest',nu=10,nv=6)
        b.robe([hip+.15,hip+.10,hip+.05],[.045,.055,.050],LEATHER,nv=4,th=.022);cy,rx,ry=b.ell(hip+.10);f.box([0,cy-ry-.075,hip+.10],(.05,.018,.042),GOLD,'pelvis',bev=.4);f.ball([0,cy-ry-.095,hip+.10],(.020,.010,.020),GLOW,'pelvis',nu=10,nv=6)
        ws=b.wskirt(hip+.08,foot=hip-.65,share=.85);b.robe([hip+.07,hip,hip-.20,hip-.42],[.035,.05,.085,.115],A,ws,back=LINING,gap=40,nu=40,nv=12,fold=.045,nf=9,ey=[.04,.06,.10,.13])
        cyh,rxh,ryh=b.ell(hip)
        def hm(a,o=0): x=math.sin(a);y=-math.cos(a);k=(abs(x)**2.3+abs(y)**2.3)**(-1/2.3);g=1+.045*math.cos(a*9);return np.array([x*k*(rxh+.115+o)*g,cyh+y*k*(ryh+.13+o)*g,hip-.415])
        f.tube([hm(a) for a in np.linspace(math.radians(20),2*math.pi-math.radians(20),50)],[(.020,.013)]*50,GOLD,ws,seg=6,n=50,ref=(0,0,1))
        for d in'lr':
            sg=SG[d];b.pad(d,(.118,.118,.105),METAL,GOLD,lay=3,out=.015,up=-.01)
            b.limb('farm_'+d,'hand_'+d,.10,.88,[(.062,.060),(.058,.056),(.050,.050)],METAL,n=6,cap=(.2,.2));b.limb('farm_'+d,'hand_'+d,.82,.95,[(.052,.052),(.068,.068)],GOLD,n=4,cap=(.2,.2));b.limb('farm_'+d,'hand_'+d,.05,.14,[(.070,.070)]*2,GOLD,n=3,cap=(.2,.2))
            K=J['shin_'+d];f.ball(K+[0,-.05,.0],(.058,.040,.066),GOLD,'near',nu=12,nv=9)
        b.boots(METAL,DARK,h=.84,fat=1.12,cuff=GOLD)
        head(f,hc,R,'streng',.82,1.5,None,jaw=.30)
        # Haare und Bart
        cowl(f,hc+[0,.010,.004],np.array([1.07,1.12,1.08])*R,HAIR,74,HAIR,tilt=.40,th=.014)
        for sg in(-1,1):
            for x,y,l,wd in((.90,-.45,1.35,.040),(.98,-.05,1.65,.046),(.88,.40,1.75,.050)): tuft(f,[hc+R*np.array([sg*x*.92,y,.45]),hc+R*np.array([sg*x*1.10,y,.0]),hc+R*np.array([sg*x*1.16,y+.05,-.55]),hc+R*np.array([sg*(x*1.0+.12),y+.08,.35-l])],wd,.026,ref=(0,1,0),n=10)
        for i,(x,l,wd) in enumerate(((0,1.02,.060),(-.26,.90,.052),(.26,.90,.052),(-.50,.70,.046),(.50,.70,.046),(-.68,.42,.040),(.68,.42,.040))): tuft(f,[hc+R*np.array([x*.92,-.80+abs(x)*.42,-.52+abs(x)*.42]),hc+R*np.array([x*.92,-1.02+abs(x)*.36,-.78+abs(x)*.24]),hc+R*np.array([x*.70,-1.06+abs(x)*.28,-.95-l*.45]),hc+R*np.array([x*.36,-.98+abs(x)*.12,-.72-l])],wd,.030,n=11)
        for sg in(-1,1): tuft(f,[hc+R*np.array([sg*.02,-1.05,-.46]),hc+R*np.array([sg*.20,-1.07,-.50]),hc+R*np.array([sg*.42,-.98,-.60]),hc+R*np.array([sg*.58,-.88,-.52])],.022,.022,ref=(0,0,1),n=9)
        # Krone mit Bügeln und Kreuz
        k0=hc+[0,.008,R*.72];rk=R*.93
        def kr(u,v): a=u*2*math.pi;n_=6;pk=abs(((u*n_+.5)%1)-.5)*2;h=.075+.085*(1-pk)**1.4;r=rk*(1+.16*v*(h/.15));return k0+np.array([math.sin(a)*r,-math.cos(a)*r*1.05,h*v])
        f.sheet(kr,60,5,.016,GOLD,'head',cu=True);f.tube([kr(u,.10) for u in np.linspace(0,1,49)],[(.024,.015)]*49,WHITE,'head',seg=8,n=49,ref=(0,0,1),cap=(0,0))
        f.ball(k0+[0,0,.075],(rk*.94,rk*.98,.092),B,'head',nu=20,nv=12)
        for i in range(3): a=i*math.pi/3;f.tube([k0+np.array([math.sin(a)*rk*1.06*math.cos(q),-math.cos(a)*rk*1.10*math.cos(q),.095+.105*math.sin(q)]) for q in np.linspace(0,math.pi,17)],[(.013,.010)]*17,GOLD,'head',seg=6,n=17,ref=(math.cos(a),math.sin(a),0))
        for i in range(6): f.ball(kr(i/6,1.)+[0,0,.006],.016,GOLD,'head',nu=8,nv=6);p=kr((i+.5)/6,.55);o=nrm((p-k0)*[1,1,0]);f.ball(p+o*.011,(.014,.014,.016),GLOW,'head',nu=8,nv=6)
        q=k0+[0,0,.205];f.ball(q,.028,GOLD,'head',nu=10,nv=8);f.box(q+[0,0,.088],(.017,.014,.068),GOLD,'head',bev=.35);f.box(q+[0,0,.100],(.050,.014,.017),GOLD,'head',bev=.35);f.ball(q+[0,-.012,.100],(.015,.010,.015),GLOW,'head',nu=8,nv=6)
        cape(b,f,sh+.03,.21,.34,.05,B,LINING,.10,trim=WHITE)
        # Pelzkragen
        a=np.linspace(math.radians(6),2*math.pi-math.radians(6),19);P=[np.array([math.sin(x)*(.128+.045*abs(math.sin(x))),J['neck'][1]+.02-math.cos(x)*(.150 if math.cos(x)>0 else .120),sh+.088-.060*max(0,math.cos(x))+.012*max(0,-math.cos(x))]) for x in a]
        f.tube(P,[(.030,.028)]+[(.050,.044)]*17+[(.030,.028)],WHITE,'near',seg=10,n=26,ref=(0,0,1))
        for i,x in enumerate(np.linspace(1,17,11)): p=cat(P,19)[int(x)];o=nrm((p-[0,J['neck'][1],p[2]]));f.ball(p+o*.034+[0,0,.022-.018*(i%2)],(.0055,.0055,.013),DARK,'near',nu=6,nv=5)
    b.tail=tail;return b,f

def cape(b,f,top,w0,w1,zend,slot,back,yb,trim=GOLD):
    J=b.J;y0=J['chest'][1]+yb
    cy,rx,ry=b.ell(J['uarm_l'][2]-.08);y0=cy+ry+.035
    def fn(u,v):
        s=(u-.5)*2;wd=w0+(w1-w0)*v**.8;zz=top+(zend-top)*v;return np.array([s*wd,y0+.03+yb*1.9*sm(0,.45,v)+.05*v-.085*s*s*(1-.55*v)+.022*v*math.cos(s*9),zz-.02*s*s*(1-v)])
    zs=[top,top+(zend-top)*.33,top+(zend-top)*.66,zend];b.cape=[fn(.5,v) for v in(0.04,.36,.68,1.)]
    def w(V):
        q=(top-V[:,2])/(top-zend);a=sm(.0,.12,q);m1=sm(.30,.48,q);m2=sm(.60,.80,q);return {'chest':1-a,'cape1':a*(1-m1),'cape2':a*m1*(1-m2),'cape3':a*m1*m2}
    b.f.sheet(fn,22,20,.016,slot,w,back,out=(0,1,0));f.tube([fn(u,1.) for u in np.linspace(0,1,34)],[(.020,.016)]*34,trim,w,seg=6,n=34,ref=(0,0,1))
    for s in(-1,1): f.tube([fn(.5+.5*s,v) for v in np.linspace(.02,1,16)],[(.012,.012)]*16,trim,w,seg=6,n=16)
