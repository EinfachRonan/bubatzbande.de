# Friedhof-Map fuer Erntezeit, komplett per Code in Blender (bpy). Koordinaten wie im Spiel: x rechts, y hoch, z nach vorn.
# Aufruf: python3 friedhof_modelle.py <ausgabe.glb> [schnell]
import bpy,bmesh,sys,math,random
import numpy as np
from mathutils import Vector,Matrix,noise as MN
from mathutils.geometry import delaunay_2d_cdt
OUT=sys.argv[1];FAST='schnell' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
rnd=random.Random(5);pi=math.pi;sin,cos=math.sin,math.cos
TILE=dict(mauer=3.,stein=1.7,schiefer=2.7,holz=1.5,rinde=1.,erde=1.6,eisen=1.,farbe=1.,glas=1.,glut=1.,flamme=1.,uhr=1.,efeu=1.,nadel=1.)
MATS={}
def mat(n):
    if n not in MATS: MATS[n]=bpy.data.materials.new(n)
    return MATS[n]
class G:
    """Sammelt Teile je Material: Punkte, Flaechen, UV je Ecke, Farbe je Flaeche, evtl. eigene Normalen."""
    def __init__(s,name): s.name=name;s.p={}
    def add(s,m,V,F,uv=None,col=None,ang=35,N=None):
        s.p.setdefault((m,ang),[]).append((np.array(V,float).reshape(-1,3),F,uv,col,N))
def nrm(v): v=np.asarray(v,float);return v/max(np.linalg.norm(v),1e-9)
def autouv(P,t):
    n=np.zeros(3)
    for i in range(len(P)): n+=np.cross(P[i]-P[0],P[(i+1)%len(P)]-P[0])
    n=nrm(n)
    if abs(n[1])>.97: return [(p[0]/t,-p[2]/t) for p in P]
    u=nrm(np.cross([0,1,0],n));v=np.cross(n,u);return [(p@u/t,p@v/t) for p in P]
def xf(V,pos=(0,0,0),ry=0,rx=0,rz=0,s=1):
    V=np.array(V,float).reshape(-1,3)*s
    for a,ax in((rz,2),(rx,0),(ry,1)):
        if a:
            c,q=cos(a),sin(a);M={0:[[1,0,0],[0,c,-q],[0,q,c]],1:[[c,0,q],[0,1,0],[-q,0,c]],2:[[c,-q,0],[q,c,0],[0,0,1]]}[ax];V=V@np.array(M).T
    return V+np.array(pos)
def box(g,m,w,h,d,x,y,z,ry=0,rx=0,rz=0,b=.02,col=None,taper=1.,ang=35):
    """Quader mit gefaster Kante; y ist die Mitte."""
    b=min(b,w*.3,h*.3,d*.3);V=[];X,Y,Z=w/2,h/2,d/2
    idx={}
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):
                k=taper if sy>0 else 1
                for a in range(3):
                    o=[X*k,Y,Z*k]
                    for c in range(3):
                        if c!=a:o[c]-=b
                    idx[(sx,sy,sz,a)]=len(V);V.append((sx*o[0],sy*o[1],sz*o[2]))
    F=[]
    def q(*k):F.append([idx[i] for i in k])
    for s in(-1,1):
        q(*[(s,a,c,0) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))][::1 if s>0 else -1]);q(*[(a,s,c,1) for a,c in((-1,-1),(-1,1),(1,1),(1,-1))][::1 if s>0 else -1]);q(*[(a,c,s,2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))][::1 if s>0 else -1])
    V=np.array(V)
    for s in(-1,1):
        for t in(-1,1):
            for f in([(s,t,-1,0),(s,t,1,0),(s,t,1,1),(s,t,-1,1)],[(s,-1,t,0),(s,1,t,0),(s,1,t,2),(s,-1,t,2)],[(-1,s,t,1),(1,s,t,1),(1,s,t,2),(-1,s,t,2)]):
                I=[idx[i] for i in f];P=V[I];n=np.cross(P[1]-P[0],P[2]-P[0])
                F.append(I if n@P.mean(0)>0 else I[::-1])
            for r in(-1,1):
                I=[idx[(s,t,r,a)] for a in range(3)];P=V[I];n=np.cross(P[1]-P[0],P[2]-P[0]);F.append(I if n@P.mean(0)>0 else I[::-1])
    g.add(m,xf(V,(x,y,z),ry,rx,rz),F,None,col,ang)
def lathe(g,m,prof,x=0,y=0,z=0,n=12,col=None,rx=0,rz=0,ry=0,uvs=1,fn=None,ang=40,cap=True,s=1):
    """prof: [(r,y)...]"""
    V=[];F=[];U=[];R=max(p[0] for p in prof);ku=max(1,round(2*pi*R/TILE[m]*uvs));L=0
    for j,(r,h) in enumerate(prof):
        for i in range(n):
            a=i/n*2*pi;k=fn(a,h) if fn else 1;V.append((cos(a)*r*k,h,-sin(a)*r*k))
    for j in range(len(prof)-1):
        d=math.hypot(prof[j+1][0]-prof[j][0],prof[j+1][1]-prof[j][1])/TILE[m]*uvs
        for i in range(n):
            k=(i+1)%n;F.append([j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i]);U.append([(i/n*ku,L),((i+1)/n*ku,L),((i+1)/n*ku,L+d),(i/n*ku,L+d)])
        L+=d
    if cap:
        for j,rv in((0,1),(len(prof)-1,0)):
            if prof[j][0]>1e-3:
                I=[j*n+i for i in range(n)];I=I[::-1] if rv else I;F.append(I);U.append([(V[i][0]/TILE[m],V[i][2]/TILE[m]) for i in I])
    g.add(m,xf(V,(x,y,z),ry,rx,rz,s),F,U,col,ang)
def tube(g,m,P,R,n=6,col=None,ang=60,capend=True,uvs=1):
    P=[np.array(p,float) for p in P];V=[];F=[];U=[];up=np.array([.3,1,.2]);L=0;ku=max(1,round(2*pi*max(R)/TILE[m]*uvs))
    prev=None
    for i,p in enumerate(P):
        d=nrm(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);a=nrm(np.cross(d,up if prev is None else prev)) if prev is None else nrm(prev-d*(prev@d));prev=a;b=np.cross(d,a)
        for k in range(n):t=k/n*2*pi;V.append(p+(a*cos(t)+b*sin(t))*R[i])
    for i in range(len(P)-1):
        l=np.linalg.norm(P[i+1]-P[i])/TILE[m]*uvs
        for k in range(n):q=(k+1)%n;F.append([i*n+k,i*n+q,(i+1)*n+q,(i+1)*n+k]);U.append([(k/n*ku,L),((k+1)/n*ku,L),((k+1)/n*ku,L+l),(k/n*ku,L+l)])
        L+=l
    if capend:
        I=[(len(P)-1)*n+k for k in range(n)];F.append(I);U.append([(0,0)]*n);I=[k for k in range(n)][::-1];F.append(I);U.append([(0,0)]*n)
    g.add(m,V,F,U,col,ang)
def arch(cx,a,y0,h,n=7):
    """Spitzbogen von links unten ueber die Spitze nach rechts unten (nur Bogen)."""
    R=(a*a+h*h)/(2*a);t1=math.asin(min(1,h/R));L=[(cx-a+R-R*cos(t),y0+R*sin(t)) for t in np.linspace(0,t1,n)];return L+[(2*cx-x,y) for x,y in L[-2::-1]]
def lanz(cx,a,sill,spring,h,n=7): return [(cx-a,sill)]+arch(cx,a,spring,h,n)+[(cx+a,sill)]
def inside(p,poly):
    x,y=p;c=False;j=len(poly)-1
    for i in range(len(poly)):
        if (poly[i][1]>y)!=(poly[j][1]>y) and x<(poly[j][0]-poly[i][0])*(y-poly[i][1])/(poly[j][1]-poly[i][1])+poly[i][0]:c=not c
        j=i
    return c
def dens(poly,step):
    r=[]
    for i,p in enumerate(poly):
        q=poly[(i+1)%len(poly)];k=max(1,int(math.dist(p,q)/step+.5));r+=[(p[0]+(q[0]-p[0])*t/k,p[1]+(q[1]-p[1])*t/k) for t in range(k)]
    return r
def ccw(P): return P if sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))>0 else P[::-1]
def fill(outer,holes,step):
    outer=ccw(dens(outer,step));holes=[ccw(dens(h,step))[::-1] for h in holes];V=[];E=[]
    for L in [outer]+holes:
        b=len(V);V+=L;E+=[(b+i,b+(i+1)%len(L)) for i in range(len(L))]
    xs=[p[0] for p in outer];ys=[p[1] for p in outer];mn=step*.45
    A=np.array(V)
    for x in np.arange(min(xs)+step/2,max(xs),step):
        for y in np.arange(min(ys)+step/2,max(ys),step):
            if np.hypot(A[:,0]-x,A[:,1]-y).min()>mn and inside((x,y),outer) and not any(inside((x,y),h) for h in holes):V.append((x,y))
    r=delaunay_2d_cdt([Vector(v) for v in V],E,[],1,1e-5)
    v2=[(p.x,p.y) for p in r[0]];T=[]
    for f in r[2]:
        c=(sum(v2[i][0] for i in f)/3,sum(v2[i][1] for i in f)/3)
        if inside(c,outer) and not any(inside(c,h) for h in holes):
            a,b,d=[v2[i] for i in f];T.append(list(f) if (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])>0 else list(f)[::-1])
    return v2,T,outer,holes
def panel(g,m,outer,holes,t,O,ry=0,step=1.,mr=None,ang=35,edge=True):
    """Wand mit Loechern in der x-y-Ebene, Dicke t um die Mitte, Vorderseite +z, dann um O gedreht/verschoben."""
    v,T,o,hs=fill(outer,holes,step);n=len(v)
    V=[(a,b,t/2) for a,b in v]+[(a,b,-t/2) for a,b in v];F=T+[[i+n for i in f[::-1]] for f in T];g.add(m,xf(V,O,ry),F,None,None,ang)
    for L,mm in([(o,m)] if edge else [])+[(h,mr or m) for h in hs]:
        V=[];F=[]
        for i,p in enumerate(L):V+=[(p[0],p[1],t/2),(p[0],p[1],-t/2)]
        k=len(L)
        for i in range(k):j=(i+1)%k;F.append([i*2,i*2+1,j*2+1,j*2])
        g.add(mm,xf(V,O,ry),F,None,None,ang)
def band(g,m,path,o0,o1,z0,z1,O,ry=0,closed=False,ang=30):
    """Leiste entlang eines Pfads (links herum = aussen), Querschnitt o0..o1 (seitlich) x z0..z1."""
    P=np.array(path,float);n=len(P);N=[]
    for i in range(n):
        a=P[i-1] if(i or closed) else P[i];b=P[(i+1)%n] if(i<n-1 or closed) else P[i];d1=nrm(P[i]-a) if (i or closed) else None;d2=nrm(b-P[i]) if(i<n-1 or closed) else None
        d1=d2 if d1 is None else d1;d2=d1 if d2 is None else d2;t=nrm(d1+d2);k=1/max(.5,t@d1);N.append(np.array([-t[1],t[0]])*k)
    V=[]
    for i in range(n):
        a=P[i]+N[i]*o0;b=P[i]+N[i]*o1;V+=[(a[0],a[1],z1),(b[0],b[1],z1),(b[0],b[1],z0),(a[0],a[1],z0)]
    F=[]
    for i in range(n if closed else n-1):
        j=(i+1)%n
        for k in range(4):q=(k+1)%4;F.append([i*4+k,j*4+k,j*4+q,i*4+q])
    if not closed:F+=[[0,1,2,3],[(n-1)*4+k for k in(3,2,1,0)]]
    V=np.array(V);c=V.mean(0)
    # Orientierung pruefen
    f=F[0];nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn[2]<0:F=[f[::-1] for f in F]
    g.add(m,xf(V,O,ry),F,None,None,ang)
def flat2(g,m,poly,z,O,ry=0,uvf=None,double=False,step=9):
    v,T,_,_=fill(poly,[],step);V=[(a,b,z) for a,b in v];U=[[uvf(*v[i]) for i in f] for f in T] if uvf else None
    g.add(m,xf(V,O,ry),T,U)
    if double:F=[f[::-1] for f in T];g.add(m,xf(V,O,ry),F,[[uvf(*v[i]) for i in f] for f in F] if uvf else None)
def slope(g,m,A,B,Cc,D,nu,nv,sag=0,t=.12,under=None):
    """Dachflaeche A-B (Traufe) D-C (First) mit Durchhang."""
    A,B,Cc,D=[np.array(p,float) for p in(A,B,Cc,D)];n=nrm(np.cross(B-A,D-A));V=[];W=[]
    for j in range(nv+1):
        for i in range(nu+1):
            u,v=i/nu,j/nv;p=(A*(1-u)+B*u)*(1-v)+(D*(1-u)+Cc*u)*v;w=MN.noise(Vector((p[0]*.35,p[1]*.35,p[2]*.35)))*.06-sag*sin(pi*u)*sin(pi*v);V.append(p+n*w);W.append(p+n*(w-t))
    f=lambda i,j:j*(nu+1)+i;F=[[f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)] for j in range(nv) for i in range(nu)]
    L=np.linalg.norm(D-A);W0=np.linalg.norm(B-A);T=TILE[m];U=[[(i/nu*W0/T,j/nv*L/T),((i+1)/nu*W0/T,j/nv*L/T),((i+1)/nu*W0/T,(j+1)/nv*L/T),(i/nu*W0/T,(j+1)/nv*L/T)] for j in range(nv) for i in range(nu)]
    g.add(m,V,F,U,None,50);mu=under or m;Tu=TILE[mu];U2=[[(b/Tu*T,a/Tu*T) for a,b in q[::-1]] for q in U];g.add(mu,W,[q[::-1] for q in F],U2,None,50)
    k=len(V);X=np.array(V+W);E=[]
    for i in range(nu):E.append([f(i,0),k+f(i,0),k+f(i+1,0),f(i+1,0)][::-1]);E.append([f(i,nv),f(i+1,nv),k+f(i+1,nv),k+f(i,nv)][::-1])
    for j in range(nv):E.append([f(0,j),f(0,j+1),k+f(0,j+1),k+f(0,j)][::-1]);E.append([f(nu,j),k+f(nu,j),k+f(nu,j+1),f(nu,j+1)][::-1])
    g.add(m,X,E)
def efeu(g,O,ry,w,h,n,seed):
    """Efeu-Karten auf einer Wandflaeche, dichter unten."""
    r=random.Random(seed);V=[];F=[];U=[];N=[]
    nn=xf([(0,0,1)],(0,0,0),ry)[0]
    for i in range(n):
        x=r.uniform(-w/2,w/2)*(1-.25*r.random());env=h*(.55+.45*MN.noise(Vector((x*.9,seed*3.1,0))));y=env*r.random()**1.35;s=r.uniform(.42,.75);a=r.uniform(-.7,.7);k=len(V)
        P=xf([(-s/2,-s/2,0),(s/2,-s/2,0),(s/2,s/2,0),(-s/2,s/2,0)],(0,0,0),0,r.uniform(-.3,.12),a)+[x,max(.2,y),r.uniform(.03,.16)]
        V+=list(xf(P,O,ry));F.append([k,k+1,k+2,k+3]);U.append([(0,0),(1,0),(1,1),(0,1)]);N+=[nrm(nn+np.array([r.uniform(-.4,.4),r.uniform(.0,.6),r.uniform(-.4,.4)]))]*4
    g.add('efeu',V,F,U,None,180,N)

# ---------------------------------------------------------------- KIRCHE
CZ=-32.
def lanzette(g,O,ry,a=.6,sill=3.,spring=5.2,h=1.15,t=.5,glas=True):
    P=lanz(0,a,sill,spring,h)
    for z0,z1,o in((t/2-.04,t/2+.07,.2),(-t/2-.05,-t/2+.04,.16)): band(g,'stein',P,.0,o,z0,z1,O,ry)
    box(g,'stein',2*a+.55,.16,.34,*xf([(0,sill-.07,t/2+.02)],O,ry)[0],ry=ry,rx=.28);box(g,'stein',2*a+.4,.1,.3,*xf([(0,sill-.05,-t/2)],O,ry)[0],ry=ry)
    if glas:
        H=spring+h-sill;f=lambda x,y:((x+a)/(2*a),(y-sill)/H)
        flat2(g,'glas',P,.0,O,ry,f,True)
        for y in np.arange(sill+.55,spring+h*.6,.55):box(g,'eisen',2*a,.03,.03,*xf([(0,y,.04)],O,ry)[0],ry=ry,b=.004)
        box(g,'eisen',.035,H-.1,.03,*xf([(0,sill+H/2-.05,.05)],O,ry)[0],ry=ry,b=.004)
def strebe(g,x,z,ry,w=.75,h=7.2,d=.95):
    O=(x,0,z);f=lambda *p:xf([p],O,ry)[0]
    y=0
    for hh,dd in((2.9,d),(h-3.3,d*.68)):
        box(g,'mauer',w,hh,dd,*f(0,y+hh/2,dd/2),ry=ry,b=.03);y+=hh
        # schraege Abdeckung
        V=[(-w/2-.05,0,dd+.06),(w/2+.05,0,dd+.06),(w/2+.05,.09,dd+.06),(-w/2-.05,.09,dd+.06),(-w/2-.05,.62,0),(w/2+.05,.62,0),(-w/2-.05,0,0),(w/2+.05,0,0)]
        g.add('stein',xf(np.array(V)+[0,y,0],O,ry),[[0,1,2,3],[3,2,5,4],[6,0,3,4],[1,7,5,2]]);y+=.0
    box(g,'stein',w+.16,.5,d+.14,*f(0,.25,(d+.02)/2),ry=ry,b=.05)
def quader(g,x,z,y1,sx,sz,y0=.62):
    y=y0;k=0
    while y<y1-.2:
        h=rnd.uniform(.32,.44);a,b=(.62,.36) if k%2 else(.36,.62);box(g,'stein',a,h-.02,b,x-sx*(a/2-.035),y+h/2,z-sz*(b/2-.035),b=.025);y+=h;k+=1
def kirche():
    g=G('kirche');zf=CZ+12;zb=CZ-12
    # Fassade mit Portal und Rosette
    por=[(-1.5,0)]+arch(0,1.5,2.35,1.95,9)+[(1.5,0)];ro=[(1.3*cos(t),8.35+1.3*sin(t)) for t in np.linspace(0,2*pi,28,endpoint=False)]
    out=[(-6.25,0)]+por+[(6.25,0),(6.25,9.),(0,14.1),(-6.25,9.)]
    panel(g,'mauer',out,[ro],.5,(0,0,zf),0,.95)
    for i,(o0,o1,z1) in enumerate(((.0,.2,.16),(.2,.42,.30),(.42,.62,.42))):band(g,'stein',por,o0,o1,.1,.25+z1,(0,0,zf))
    for s in(-1,1):
        for o,z in((.31,.62),(.52,.72)):
            lathe(g,'stein',[(.13,0),(.13,.12),(.085,.2),(.08,2.1),(.12,2.16),(.15,2.32),(.15,2.4)],s*(1.5+o),.0,zf+z-.02,10)
    band(g,'stein',ro,.0,.26,-.27,.36,(0,0,zf),closed=True);band(g,'stein',ro,-.09,.02,-.08,.1,(0,0,zf),closed=True)
    # Masswerk
    for k in range(8):
        a=k*pi/4;box(g,'stein',.085,.92,.14,cos(a)*.82,8.35+sin(a)*.82,zf,rz=a-pi/2,b=.02)
        b=a+pi/8;c=[(cos(b)*.98+.21*cos(t),8.35+sin(b)*.98+.21*sin(t)) for t in np.linspace(0,2*pi,12,endpoint=False)];band(g,'stein',c,.0,.055,-.06,.06,(0,0,zf),closed=True)
    c=[(.36*cos(t),8.35+.36*sin(t)) for t in np.linspace(0,2*pi,16,endpoint=False)];band(g,'stein',c,-.04,.06,-.07,.08,(0,0,zf),closed=True)
    flat2(g,'glas',ro,0,(0,0,zf-.06),0,lambda x,y:(.5+x/1.3*.277,1-(520-(y-8.35)/1.3*142)/1024),True)
    # Rueckwand, Laengswaende
    panel(g,'mauer',[(-6.25,0),(6.25,0),(6.25,9),(0,14.1),(-6.25,9)],[],.5,(0,0,zb),pi,1.1)
    wz=[CZ-8+i*5.2 for i in range(4)]
    for s in(-1,1):
        O=(s*6,0,CZ);ry=s*pi/2;hs=[lanz(-s*(z-CZ),.6,3.,5.2,1.15) for z in wz]
        panel(g,'mauer',[(-12.24,0),(12.24,0),(12.24,9.05),(-12.24,9.05)],hs,.5,O,ry,.95,'stein')
        for z in wz:lanzette(g,(s*6,0,z),ry)
        for z in(CZ-10.6,CZ-5.4,CZ-.2,CZ+5,CZ+10.2):strebe(g,s*6.24,z,ry)
        # Sockel, Traufgesims mit Konsolen
        for a,b in((zb-.3,zf+.3),):box(g,'stein',.16,.62,b-a,s*6.3,.31,(a+b)/2,b=.05)
        box(g,'stein',.34,.24,24.7,s*6.34,8.82,CZ,b=.06)
        for z in np.arange(zb+.6,zf,1.15):box(g,'stein',.2,.24,.2,s*6.33,8.58,z,b=.04)
        box(g,'stein',.12,.18,24,s*5.72,2.62,CZ,b=.04)
        # Fassade: Sockel, Eckquader, Eckstreben
        box(g,'stein',3.9,.62,.16,s*4.25,.31,zf+.31,b=.05);quader(g,s*6.28,zf+.28,8.6,s,1);quader(g,s*6.28,zb-.28,8.6,s,-1)
        # Giebel-Abdeckung
        L=math.hypot(6.9,5.6);a=math.atan2(5.6,6.9);box(g,'stein',L,.2,.7,s*3.42,11.62,zf+.02,rz=-s*a,b=.05);box(g,'stein',.6,.5,.8,s*6.6,9.0,zf+.02,b=.07)
    box(g,'stein',12.5,.16,.16,0,6.35,zf+.3,b=.05)
    lathe(g,'stein',[(.16,0),(.2,.1),(.1,.2),(.09,.5)],0,14.45,zf,8);box(g,'stein',.17,1.25,.15,0,15.4,zf,b=.03);box(g,'stein',.8,.17,.15,0,15.55,zf,b=.03)
    # Dach
    for s in(-1,1):
        A=(s*6.95,8.75,CZ+s*12.1);B=(s*6.95,8.75,CZ-s*12.1);slope(g,'schiefer',A,B,(0,14.45,CZ-s*12.1),(0,14.45,CZ+s*12.1),16,7,.14,.12,'holz')
    for z in np.arange(zb+.1,zf-.3,.52):lathe(g,'schiefer',[(.15,0),(.14,.54)],0,14.46,z+.54,8,rx=-pi/2,cap=False)
    # Dachstuhl
    for z in(CZ-9,CZ-4.5,CZ,CZ+4.5,CZ+9):
        box(g,'holz',11.6,.3,.26,0,8.75,z,b=.03);box(g,'holz',.24,5.2,.22,0,11.4,z,b=.02)
        for s in(-1,1):
            a=math.atan2(5.5,6.7);box(g,'holz',7.9,.24,.2,s*3.05,11.35,z,rz=-s*a,b=.02);box(g,'holz',3.1,.18,.16,s*1.25,10.1,z,rz=s*.9,b=.02);box(g,'holz',1.9,.2,.2,s*5.05,8.0,z,rz=s*.85,b=.02);lathe(g,'stein',[(.06,0),(.2,.3),(.22,.42)],s*5.6,7.05,z,8)
    # Fussboden: einzelne Platten
    for i in range(12):
        off=rnd.random()*.6;z=zb+.3-off
        while z<zf+.2:
            l=rnd.uniform(1.0,1.7);z0=max(z,zb+.25);z1=min(z+l,zf+.25)
            if z1-z0>.15:box(g,'stein',.945,.06,z1-z0-.025,-5.27+i*.957,.012+rnd.uniform(-.008,.01),(z0+z1)/2,b=.012,rz=rnd.uniform(-.004,.004))
            z+=l
    box(g,'stein',3.9,.16,.6,0,.02,zf+.4,b=.04)
    # Baenke
    for i in range(6):
        for s in(-1,1):
            z=CZ+8-i*2.4;x=s*2.9;box(g,'holz',3.6,.07,.5,x,.47,z,b=.015);box(g,'holz',3.6,.5,.06,x,.86,z+.27,rx=.12,b=.012);box(g,'holz',3.6,.07,.12,x,1.12,z+.31,b=.02)
            for t in(-1,1):
                P=[(-.27,0),(.36,0),(.4,1.08),(.33,1.2),(.24,1.16),(.18,.62),(-.24,.56)];panel(g,'holz',P,[],.08,(x+t*1.8,0,z),-pi/2,.5)
    # Altar mit Decke, Kerzen, Kreuz
    z=CZ-9.5;box(g,'stein',2.7,.86,1.0,0,.5,z,b=.03);box(g,'stein',3.1,.14,1.3,0,1.0,z,b=.04);box(g,'stein',4.6,.14,2.6,0,.05,z,b=.04)
    for s in(-1,0,1):panel(g,'stein',[(-.33,.2),(.33,.2),(.33,.82),(-.33,.82)],[],.05,(s*.86,0,z+.51),0,.7)
    box(g,'farbe',3.14,.02,.55,0,1.08,z,b=.005,col=(.62,.58,.5));box(g,'farbe',.012,.34,.55,1.58,.92,z,b=.003,col=(.62,.58,.5));box(g,'farbe',.012,.34,.55,-1.58,.92,z,b=.003,col=(.62,.58,.5))
    for x in(-1.3,-1.08,1.12,1.34,-1.42):kerze(g,x,1.09,z+rnd.uniform(-.2,.2),rnd.uniform(.12,.3))
    for x,zz in((-2.7,z+.9),(2.7,z+.9)):
        lathe(g,'eisen',[(.2,0),(.2,.04),(.03,.1),(.025,1.2),(.12,1.24),(.12,1.27)],x,.05,zz,8);kerze(g,x,1.32,zz,.34,.05)
    # Kreuz an der Rueckwand (ueber der Dreschmaschine)
    box(g,'holz',.2,3.0,.14,0,6.2,zb+.36,b=.02);box(g,'holz',1.7,.2,.14,0,6.9,zb+.37,b=.02)
    # Kronleuchter am Licht (0,6,CZ+4)
    c=[(.95*cos(t),.95*sin(t)) for t in np.linspace(0,2*pi,24,endpoint=False)];V0=G('x');band(V0,'eisen',c,-.02,.03,-.04,.04,(0,0,0),closed=True)
    for k,L in V0.p.items():
        for V,F,U,co,N in L:g.add('eisen',xf(V,(0,5.62,CZ+4),0,-pi/2),F,U,co,k[1])
    for k in range(8):
        a=k*pi/4;kerze(g,.95*cos(a),5.68,CZ+4+.95*sin(a),.18)
        if k%2==0:tube(g,'eisen',[(.95*cos(a),5.65,CZ+4+.95*sin(a)),(0,7.1,CZ+4)],[.012,.012],4)
    tube(g,'eisen',[(0,5.5,CZ+4),(0,8.7,CZ+4)],[.02,.02],5)
    efeu(g,(6.27,0,CZ+7.6),pi/2,3.6,5.5,70,3);efeu(g,(-6.27,0,CZ-2.8),-pi/2,3.8,6.4,90,4);efeu(g,(4.6,0,zf+.33),0,2.2,5.2,46,9)
    return g
def kerze(g,x,y,z,h=.2,r=.032):
    lathe(g,'farbe',[(r*1.25,0),(r*1.05,.02),(r,h*.9),(r*.8,h)],x,y,z,7,col=(.78,.7,.52));lathe(g,'flamme',[(.004,0),(.016,.025),(.012,.05),(.001,.085)],x,y+h,z,6,cap=False)
def turm():
    g=G('turm');z=CZ-15.;b=3.;H=22.
    for k in range(4):
        ry=k*pi/2;O=xf([(0,0,b-.25)],(0,0,z),ry)[0]
        hs=[lanz(s*.95,.52,15.3,17.3,.95) for s in(-1,1)] if k!=2 or 1 else []
        lo=[] if k==0 else [lanz(0,.26,y,y+1.1,.5,5) for y in(3.6,9.6)]
        panel(g,'mauer',[(-b,0),(b,0),(b,H),(-b,H)],hs+lo,.5,O,ry,1.15,'stein')
        for s in(-1,1):
            P=lanz(s*.95,.52,15.3,17.3,.95);band(g,'stein',P,0,.18,.2,.33,O,ry)
            for y in np.arange(15.45,17.75,.3):box(g,'holz',1.02,.05,.34,*xf([(s*.95,y,-.02)],O,ry)[0],ry=ry,rx=.7,b=.01)
        flat2(g,'farbe',[(-2.4,14.8),(2.4,14.8),(2.4,18.6),(-2.4,18.6)],-.22,O,ry)
        for P in lo:band(g,'stein',P,0,.14,.2,.31,O,ry);flat2(g,'farbe',P,-.1,O,ry)
        for y,e in((.35,.34),(8.2,.2),(14.6,.24),(18.75,.24)):box(g,'stein',2*b+e*1.2,.7 if y<1 else .22,.3,*xf([(0,y,.25)],O,ry)[0],ry=ry,b=.06)
        box(g,'stein',2*b+.75,.42,.55,*xf([(0,H-.1,.28)],O,ry)[0],ry=ry,b=.1)
        for x in np.arange(-2.6,2.7,.65):box(g,'stein',.24,.32,.34,*xf([(x,H-.45,.36)],O,ry)[0],ry=ry,b=.05)
        # Uhr
        if k!=2:
            c=[(.98*cos(t),20.25+.98*sin(t)) for t in np.linspace(0,2*pi,28,endpoint=False)];flat2(g,'uhr',c,.31,O,ry,lambda x,y:(x,y));band(g,'stein',c,-.02,.2,.2,.42,O,ry,closed=True)
            for i in range(12):
                a=i*pi/6;box(g,'eisen',.05 if i%3 else .08,.17,.02,*xf([(.79*sin(a),20.25+.79*cos(a),.33)],O,ry)[0],ry=ry,rz=-a,b=.004)
            for a,l in((-.35,.5),(1.15,.74)):box(g,'eisen',.055,l,.02,*xf([(.5*l*sin(a),20.25+.5*l*cos(a),.345)],O,ry)[0],ry=ry,rz=-a,b=.004)
    for sx in(-1,1):
        for sz in(-1,1):quader(g,sx*(b+.03),z+sz*(b+.03),21.4,sx,sz,.75)
    # Helm: Quadrat -> Achteck -> Spitze
    prof=[(3.55,21.98,0.),(3.05,22.6,.25),(2.45,23.9,.7),(1.95,25.6,1.),(1.42,27.6,1.),(.92,29.5,1.),(.42,31.4,1.),(.04,32.9,1.)];V=[]
    for r,y,o in prof:
        for i in range(16):
            a=i*pi/8;sq=1/max(abs(cos(a)),abs(sin(a)));oc=1/cos((a+pi/8)%(pi/4)-pi/8);V.append((r*(sq*(1-o)+oc*o)*cos(a),y,-r*(sq*(1-o)+oc*o)*sin(a)+z))
    F=[];U=[];L=0;T=TILE['schiefer']
    for j in range(len(prof)-1):
        d=math.hypot(prof[j+1][0]-prof[j][0],prof[j+1][1]-prof[j][1])/T
        for i in range(16):
            k=(i+1)%16;F.append([j*16+i,j*16+k,(j+1)*16+k,(j+1)*16+i]);w0=prof[j][0]*pi/8/T;w1=prof[j+1][0]*pi/8/T;c=i*.37;U.append([(c-w0/2,L),(c+w0/2,L),(c+w1/2,L+d),(c-w1/2,L+d)])
        L+=d
    g.add('schiefer',V,F,U,None,30)
    lathe(g,'eisen',[(.05,0),(.24,.12),(.24,.3),(.05,.44),(.035,2.1)],0,32.7,z,8);box(g,'eisen',.9,.07,.05,0,34.2,z,b=.01)
    efeu(g,(3.03,0,z),pi/2,5,7.5,110,6);efeu(g,(-3.03,0,z),-pi/2,5,6,80,7)
    return g

# ---------------------------------------------------------------- MAUERRING + TOR
def pfeiler(g,x,z,w=.72,h=1.75,kugel=False):
    box(g,'stein',w+.14,.34,w+.14,x,.17,z,b=.05);box(g,'mauer',w,h-.3,w,x,(h-.3)/2+.25,z,b=.03);box(g,'stein',w+.2,.14,w+.2,x,h+.02,z,b=.04);box(g,'stein',w+.06,.26,w+.06,x,h+.2,z,b=.02,taper=.25)
    if kugel:lathe(g,'stein',[(.1,0),(.12,.1),(.07,.16),(.2,.27),(.27,.45),(.24,.62),(.12,.75),(.0,.78)],x,h+.28,z,12,cap=False)
def ring():
    g=G('ring')
    def wand(x1,z1,x2,z2):
        L=math.hypot(x2-x1,z2-z1);ry=0 if z1==z2 else pi/2;n=max(1,int(L/1.1));c=((x1+x2)/2,(z1+z2)/2)
        out=[(-L/2,0),(L/2,0)]+[(L/2-L*i/n,1.08+rnd.uniform(-.03,.03)) for i in range(n+1)];panel(g,'mauer',out,[],.5,(c[0],0,c[1]),ry,1.0)
        box(g,'stein',L,.3,.62,c[0],.13,c[1],ry=ry,b=.05)
        t=-L/2
        while t<L/2-.2:
            l=min(rnd.uniform(.7,1.15),L/2-t)
            if rnd.random()>.05:box(g,'stein',l-.025,.15,.66,*xf([(t+l/2,1.15+rnd.uniform(-.012,.012),rnd.uniform(-.02,.02))],(c[0],0,c[1]),ry)[0],ry=ry+rnd.uniform(-.015,.015),rz=rnd.uniform(-.02,.02),b=.035)
            t+=l
        k=max(1,round(L/8.8))
        for i in range(k+1):
            p=xf([(-L/2+L*i/k,0,0)],(c[0],0,c[1]),ry)[0]
            if abs(p[2]-40)<.1 and abs(p[0])<3:continue
            pfeiler(g,p[0],p[2])
        for i in range(max(1,int(L/14))):
            s=rnd.choice((-1,1));p=xf([(rnd.uniform(-L/2+2,L/2-2),0,s*.27)],(c[0],0,c[1]),ry)[0];efeu(g,p,ry+(0 if s>0 else pi),rnd.uniform(1.6,3.2),1.5,22,rnd.randrange(999))
    for w in((-38,40,-2.5,40),(2.5,40,38,40),(-38,-6,-6.5,-6),(6.5,-6,38,-6),(-38,-6,-38,10),(-38,14,-38,40),(38,-6,38,10),(38,14,38,40)):wand(*w)
    # Friedhofstor
    for s in(-1,1):
        pfeiler(g,s*2.6,40,.85,2.9,True)
        # Torfluegel, offen
        x=s*2.12;f=lambda t,y:(x-s*.12*t/2.1,y,39.7-t)
        for t in np.arange(0,2.11,.15):
            h=2.0+.55*(t/2.1)**2;tube(g,'eisen',[f(t,.12),f(t,h)],[.013,.013],4);lathe(g,'eisen',[(.013,0),(.032,.05),(.001,.17)],*f(t,h),4,cap=False)
        for y in(.2,1.0,1.85):tube(g,'eisen',[f(0,y),f(2.1,y)],[.022,.022],4)
    for r0,y0 in((.0,3.0),(.34,3.0)):
        P=[(2.25*cos(t),y0+r0+1.15*sin(t),40) for t in np.linspace(0,pi,20)];tube(g,'eisen',P,[.026]*20,5)
    for i in range(1,19):
        t=i/19*pi;tube(g,'eisen',[(2.25*cos(t),3+1.15*sin(t),40),(2.25*cos(t),3.34+1.15*sin(t),40)],[.012]*2,4)
    for s in(-1,1):spirale(g,(s*1.2,3.35,40),s,.42);spirale(g,(s*.55,3.62,40),-s,.3)
    box(g,'eisen',.06,1.0,.05,0,4.95,40,b=.01);box(g,'eisen',.55,.06,.05,0,5.1,40,b=.01)
    return g
def spirale(g,c,s,r):
    P=[];R=[]
    for i in range(22):
        t=i/21;a=t*3.6*pi/1.4;q=r*(1-t*.86);P.append((c[0]+s*q*cos(a),c[1]+q*sin(a),c[2]));R.append(.014)
    tube(g,'eisen',P,R,4)

# ---------------------------------------------------------------- GRUFT
def gruft():
    g=G('gruft');X,Z=26.,28.;b=2.5
    por=lanz(0,.75,0,1.75,.75,6);panel(g,'mauer',[(-b,0),(b,0),(b,3.6),(-b,3.6)],[],.3,(X,0,Z-b+.15),pi,.8)
    for s in(-1,1):panel(g,'mauer',[(-b,0),(b,0),(b,3.6),(-b,3.6)],[lanz(0,.35,1.5,2.3,.5,5)],.3,(X+s*(b-.15),0,Z),s*pi/2,.8,'stein');band(g,'stein',lanz(0,.35,1.5,2.3,.5,5),0,.16,.1,.23,(X+s*(b-.15),0,Z),s*pi/2);flat2(g,'farbe',lanz(0,.35,1.5,2.3,.5,5),0,(X+s*(b-.15),0,Z),s*pi/2)
    panel(g,'mauer',[(-b,0),(-.75,0)]+por[1:-1]+[(.75,0),(b,0),(b,3.6),(-b,3.6)],[],.3,(X,0,Z+b-.15),0,.7);band(g,'stein',por,0,.22,.1,.27,(X,0,Z+b-.15))
    for i,(w,d) in enumerate(((5.7,4.6),(5.4,4.0))):box(g,'stein',w,.09,1.6-i*.35,X,.045+i*.09,Z+b+.75-i*.12,b=.025)
    for s in(-1,1):
        for x in(1.0,2.2):
            lathe(g,'stein',[(.27,0),(.27,.1),(.21,.18),(.2,.24),(.215,1.2),(.175,2.75),(.2,2.8),(.18,2.86),(.25,3.02),(.27,3.05),(.27,3.14)],X+s*x,.2,Z+b+.6,14)
        box(g,'stein',.2,.42,5.05,X+s*(b+.02),.21,Z,b=.05)
    box(g,'stein',5.6,.34,6.1,X,3.55,Z+.35,b=.05);box(g,'stein',5.9,.16,6.4,X,3.8,Z+.35,b=.05)
    for x in np.arange(-2.6,2.7,.4):box(g,'stein',.17,.12,.12,X+x,3.67,Z+b+.95,b=.02)
    # Giebel + Dach
    panel(g,'stein',[(-2.8,0),(2.8,0),(0,1.35)],[],.4,(X,3.88,Z+b+.75),0,.6);panel(g,'mauer',[(-2.8,0),(2.8,0),(0,1.35)],[],.3,(X,3.88,Z-b+.1),pi,.8)
    for s in(-1,1):slope(g,'schiefer',(X+s*3.05,3.86,Z+.35+s*3.25),(X+s*3.05,3.86,Z+.35-s*3.25),(X,5.42,Z+.35-s*3.25),(X,5.42,Z+.35+s*3.25),8,4,.03,.1)
    box(g,'stein',.2,.2,6.5,X,5.45,Z+.35,b=.06);box(g,'stein',.16,.95,.14,X,6.0,Z+3.4,b=.03);box(g,'stein',.6,.15,.14,X,6.12,Z+3.4,b=.03)
    c=[(.34*cos(t),.52+.34*sin(t)) for t in np.linspace(0,2*pi,16,endpoint=False)];band(g,'stein',c,-.03,.09,.18,.27,(X,3.88,Z+b+.75),closed=True)
    # Bronzetuer
    flat2(g,'farbe',por,-.02,(X,0,Z+b-.15),0)
    for s in(-1,1):
        P=[(s*.03,.2),(s*.72,.2)]+[(p[0],p[1]) for p in (por[1:8] if s<0 else por[7:-1])][::1];P=[(s*.03,.2),(s*.72,.2),(s*.72,1.75)]+[(s*abs(x),y) for x,y in arch(0,.72,1.75,.7,6)[1:6]]
        P[-1]=(s*.03,P[-1][1]);panel(g,'eisen',P,[],.07,(X,0,Z+b-.12),0,.5)
        for y0,y1 in((.35,1.0),(1.12,1.72)):band(g,'eisen',[(s*.13,y0),(s*.62,y0),(s*.62,y1),(s*.13,y1)][::s],0,.045,.03,.06,(X,0,Z+b-.12),closed=True)
        c=[(s*.09+.055*cos(t),1.06+.055*sin(t)) for t in np.linspace(0,2*pi,10,endpoint=False)];band(g,'eisen',c,0,.014,.05,.075,(X,0,Z+b-.12),closed=True)
        lathe(g,'stein',[(.17,0),(.17,.08),(.07,.15),(.09,.22),(.24,.42),(.27,.6),(.2,.68),(.25,.74),(.23,.78)],X+s*2.35,.18,Z+b+1.25,12)
    efeu(g,(X-2.53,0,Z-.6),-pi/2,3.4,4.2,60,21);efeu(g,(X+2.53,0,Z-1.2),pi/2,2.4,4,40,22);efeu(g,(X-1.9,0,Z+2.53),0,1.0,3.6,18,23)
    return g

# ---------------------------------------------------------------- GAERTNEREI
TON=(.42,.17,.09)
def topf(g,x,y,z,s=1,rz=0,pfl=True):
    lathe(g,'farbe',[(.09,0),(.13,.2),(.155,.2),(.155,.25),(.125,.25),(.115,.2)],x,y,z,10,col=TON if rnd.random()<.8 else (.3,.13,.08),rz=rz,s=s,cap=False)
    if not rz:lathe(g,'farbe',[(.12,0),(.0,.02)],x,y+.2*s,z,8,col=(.06,.04,.03),s=s,cap=False)
def schuppen():
    g=G('schuppen');X,Z=-30.,-20.
    for O,ry in(((X,0,Z-2.5),0),((X-2.5,0,Z),pi/2),((X+2.5,0,Z),-pi/2)):
        n=17
        for i in range(n):
            w=5/n;x=-2.5+w*(i+.5);h=(3.3 if ry==0 else 3.08+.26*(.5-x/5*(1 if ry>0 else -1))*1.0)+rnd.uniform(-.02,.02);box(g,'holz',w-.004,h-.04,.045,*xf([(x,h/2+.02,rnd.uniform(-.008,.008))],O,ry)[0],ry=ry,rz=rnd.uniform(-.006,.006),b=.006)
        for y in(.5,2.55):box(g,'holz',5,.13,.06,*xf([(0,y,-.055 if ry==0 else .055)],O,ry)[0],ry=ry,b=.01)
    for sx in(-1,1):
        for sz in(-1,1):box(g,'holz',.16,3.05,.16,X+sx*2.46,1.52,Z+sz*2.44,b=.015)
    box(g,'holz',5.1,.18,.14,X,2.98,Z+2.46,b=.015)
    for x in np.arange(-2.4,2.5,.96):box(g,'holz',.09,.14,5.9,X+x,3.12,Z+.05,rx=.055,b=.01)
    slope(g,'schiefer',(X-2.95,3.02,Z+3.0),(X+2.95,3.02,Z+3.0),(X+2.95,3.36,Z-2.95),(X-2.95,3.36,Z-2.95),8,8,.07,.05,'holz')
    # Pflanztisch
    for i in range(4):box(g,'holz',4,.05,.215,X,1.115,Z-2.24+i*.225,b=.008)
    for sx in(-1.9,0,1.9):
        for sz in(-2.2,-1.55):box(g,'holz',.1,1.1,.1,X+sx,.55,Z+sz,b=.01)
    box(g,'holz',3.9,.05,.6,X,.32,Z-1.9,b=.01)
    for i in range(9):topf(g,X-1.75+i*.2+rnd.uniform(-.03,.03) if i<4 else X+.75+(i-4)*.24,1.14,Z-1.95+rnd.uniform(-.16,.14),rnd.uniform(.7,1.05))
    for i in range(8):topf(g,X-1.6+i*.42,.345,Z-1.9+rnd.uniform(-.1,.1),rnd.uniform(1,1.5))
    for i in range(4):topf(g,X+2.05,.02+i*.07,Z-.4,1.5)
    topf(g,X+1.7,.12,Z+.4,1.4,rz=1.45)
    # Giesskanne, Saecke, Schubkarre, Geraete
    for k in(0,1):lathe(g,'farbe',[(.15,0),(.15,.27),(.13,.3)],X-2.1+k*.5,.02,Z-.75-k*.1,12,col=(.13,.16,.15));tube(g,'farbe',[(X-1.97+k*.5,.08,Z-.75-k*.1),(X-1.7+k*.5,.33,Z-.62-k*.1)],[.022,.014],6,col=(.13,.16,.15));P=[(X-2.1+k*.5+.13*cos(t),.28+.17*sin(t),Z-.75-k*.1) for t in np.linspace(0,pi,9)];tube(g,'farbe',P,[.012]*9,5,col=(.13,.16,.15))
    for i,(x,y,r) in enumerate(((1.6,.14,.1),(1.68,.38,-.2),(1.1,.14,.4))):
        lathe(g,'farbe',[(.02,-.42),(.17,-.38),(.2,-.2),(.21,.15),(.18,.36),(.04,.42)],X+x,y,Z+1.35,9,rz=pi/2,ry=r,col=(.23,.18,.11),fn=lambda a,h:1+.12*sin(a*3+h*9)*(.7+.3*cos(a)))
    kx,kz=X-1.2,Z+1.6;V=[(-.3,.62,-.55),(.3,.62,-.55),(.36,.66,.5),(-.36,.66,.5),(-.17,.3,-.3),(.17,.3,-.3),(.2,.3,.25),(-.2,.3,.25)]
    F=[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]];gr=(.11,.17,.1);g.add('farbe',xf(V,(kx,0,kz),.5),F+[f[::-1] for f in F],None,gr)
    for s in(-1,1):tube(g,'holz',[xf([(s*.08,.24,-.75)],(kx,0,kz),.5)[0],xf([(s*.3,.55,.4)],(kx,0,kz),.5)[0],xf([(s*.32,.68,1.0)],(kx,0,kz),.5)[0]],[.025]*3,5);tube(g,'eisen',[xf([(s*.25,.45,.3)],(kx,0,kz),.5)[0],xf([(s*.27,0,.4)],(kx,0,kz),.5)[0]],[.016]*2,4)
    lathe(g,'eisen',[(.05,-.04),(.2,-.04),(.2,.04),(.05,.04)],*xf([(0,.2,-.75)],(kx,0,kz),.5)[0],12,rz=pi/2,ry=.5)
    for x,a in((-2.3,.1),(-2.22,.05),(2.28,-.08)):spaten(g,X+x,Z+1.9 if x>0 else Z+.6+x*.3,a)
    # Holzstapel an der Seite
    for r in range(4):
        for i in range(8-r):lathe(g,'rinde',[(.12,0),(.12,.95)],X+3.4,.13+r*.21,Z-1.7+i*.245+r*.12,7,rz=pi/2+.0,uvs=1.5)
    return g
def spaten(g,x,z,a=.0,y=0,rz=0,ry=0):
    tube(g,'holz',[(x,y+.35,z),(x+a,y+1.35,z-.1)],[.018,.018],6);box(g,'eisen',.2,.34,.02,x-a*.35,y+.2,z+.02,b=.004);box(g,'holz',.16,.035,.035,x+a,y+1.37,z-.1,b=.01)

# ---------------------------------------------------------------- BAUKASTEN: GRABSTEINE
def rau(V,amp,f=3.,seed=0,chip=0):
    o=[]
    for p in V:
        q=Vector((p[0]*f+seed*7.3,p[1]*f,p[2]*f));n=MN.noise_vector(q)*amp+MN.noise_vector(q*3.1)*amp*.45;p=np.array(p)+np.array(n);o.append(p)
    return np.array(o)
def platte(g,out,t,seed=0,step=.11,b=.022,amp=.008,y=0,z=0,m='stein'):
    """Steinplatte mit gefasten, angeschlagenen Kanten (Vorderseite +z)."""
    v,T,o,_=fill(out,[],step);n=len(v);A=np.array(o);k=len(o)
    inn=[]
    for i in range(k):
        d1=nrm(A[i]-A[i-1]);d2=nrm(A[(i+1)%k]-A[i]);tt=nrm(d1+d2);inn.append(A[i]-np.array([tt[1],-tt[0]])*b*(1+.8*MN.noise(Vector((A[i][0]*9+seed,A[i][1]*9,2)))))
    mp={(round(p[0],5),round(p[1],5)):i for i,p in enumerate(o)};V2=[]
    for p in v:
        i=mp.get((round(p[0],5),round(p[1],5)));V2.append(tuple(inn[i]) if i is not None else p)
    V=[];F=[];U=[];S=TILE[m];us=seed*.37
    for s in(1,-1):
        base=len(V);V+=[(p[0],p[1],s*t/2) for p in V2]
        for f in T:q=f if s>0 else f[::-1];F.append([base+i for i in q]);U.append([((s*V2[i][0])/S+us,V2[i][1]/S) for i in q])
    e=len(V);V+=[(p[0],p[1],t/2-b) for p in o]+[(p[0],p[1],-t/2+b) for p in o];L=0
    I=[]
    for i,p in enumerate(o):I.append(next(j for j,q in enumerate(v) if abs(q[0]-p[0])<1e-4 and abs(q[1]-p[1])<1e-4))
    for i in range(k):
        j=(i+1)%k;d=math.dist(o[i],o[j])/S
        for a,bb,w0,w1 in((I[i],I[j],0,b),):pass
        F.append([I[j],I[i],e+i,e+j][::1]);U.append([(L+d,0),(L,0),(L,b/S),(L+d,b/S)]);F.append([e+j,e+i,e+k+i,e+k+j]);U.append([(L+d,b/S),(L,b/S),(L,(t-b)/S),(L+d,(t-b)/S)]);F.append([e+k+j,e+k+i,n+I[i],n+I[j]]);U.append([(L+d,(t-b)/S),(L,(t-b)/S),(L,t/S),(L+d,t/S)]);L+=d
    V=rau(V,amp,3.2,seed)+[0,y,z];V[:,1]=np.maximum(V[:,1],-.2);
    # Aussenrichtung der Kanten sicherstellen
    c=np.array([np.mean([p[0] for p in out]),np.mean([p[1] for p in out])+y,z])
    g.add(m,V,F,U,None,42)
def bogen(w,h,r,n=9): return [(w,-.15)]+[(w*cos(t),h-r+r*sin(t)) for t in np.linspace(0,pi,n)]+[(-w,-.15)]
def kit():
    K=[]
    def k(n):g=G(n);K.append(g);return g
    g=k('g_rund');platte(g,bogen(.36,.98,.3),.17,1);box(g,'stein',.92,.16,.36,0,.05,0,b=.03)
    g=k('g_spitz');platte(g,[(.33,-.15)]+arch(0,.33,.62,.5,7)[::-1]+[(-.33,-.15)],.16,2);box(g,'stein',.86,.2,.36,0,.06,0,b=.03);box(g,'stein',.05,.2,.05,0,1.2,0,b=.01);box(g,'stein',.16,.05,.05,0,1.23,0,b=.01)
    g=k('g_schulter');platte(g,[(.37,-.15),(.37,.72),(.29,.74),(.27,.84)]+[(.22*cos(t),.84+.2*sin(t)) for t in np.linspace(.15,pi-.15,7)]+[(-.27,.84),(-.29,.74),(-.37,.72),(-.37,-.15)],.17,3);box(g,'stein',.98,.18,.4,0,.06,0,b=.03);box(g,'stein',.84,.1,.3,0,.18,0,b=.03)
    g=k('g_breit');platte(g,[(.62,0),(.62,.78),(.5,.86),(.2,.92),(0,1.04),(-.2,.92),(-.5,.86),(-.62,.78),(-.62,0)],.2,4,y=.2);box(g,'stein',1.5,.24,.46,0,.1,0,b=.035)
    for s in(-1,1):lathe(g,'stein',[(.075,0),(.075,.06),(.05,.1),(.05,.72),(.075,.78),(.075,.84)],s*.68,.22,.02,9)
    g=k('g_bruch');platte(g,[(.36,-.15),(.36,.34),(.22,.46),(.1,.41),(-.06,.58),(-.19,.55),(-.36,.71),(-.36,-.15)],.17,5,amp=.012);box(g,'stein',.92,.16,.36,0,.05,0,b=.03)
    h=G('x');platte(h,[(.33,0),(.33,.2),(.2,.38),(-.05,.44),(-.27,.35),(-.3,.12),(-.12,-.02),(.08,.05)],.17,6,amp=.012)
    for q,L in h.p.items():
        for V,F,U,c,N in L:g.add('stein',xf(V,(.28,.1,.52),.5,-1.38),F,U,c,q[1])
    def kreuz(g,y0,h,arm,w,t,seed,klee=True):
        a=w/2;yb=y0+h*.66;e=.035 if klee else 0
        P=[(a*1.15,y0),(a,yb-a),(arm-.05,yb-a),(arm-.03,yb-a-e),(arm+e,yb-a*.5),(arm+e,yb+a*.5),(arm-.03,yb+a+e),(arm-.05,yb+a),(a,yb+a),(a,y0+h-.05),(a+e,y0+h-.03),(a*.5,y0+h+e)];platte(g,P+[(-x,y) for x,y in P[::-1]],t,seed,.14,.018,.006)
    g=k('k_stein');box(g,'stein',.62,.2,.5,0,.08,0,b=.035);box(g,'stein',.46,.2,.36,0,.26,0,b=.035);kreuz(g,.34,1.02,.32,.15,.13,7)
    g=k('k_kelt');box(g,'stein',.72,.26,.54,0,.1,0,b=.04,taper=.88);kreuz(g,.2,1.4,.4,.17,.15,8,False);c=[(.3*cos(t),1.124+.3*sin(t)) for t in np.linspace(0,2*pi,22,endpoint=False)];band(g,'stein',c,-.045,.045,-.05,.05,(0,0,0),closed=True)
    g=k('k_eisen');box(g,'stein',.42,.24,.34,0,.08,0,b=.04);box(g,'eisen',.045,1.15,.03,0,.76,0,b=.008);box(g,'eisen',.62,.045,.03,0,1.02,0,b=.008)
    for sx in(-1,1):
        for sy in(-1,1):
            P=[(sx*(.03+.17*sin(t*pi/2)),1.02+sy*(.03+.17*(1-cos(t*pi/2))),0) for t in(0,.3,.6,1.)];tube(g,'eisen',P,[.009]*4,4)
        lathe(g,'eisen',[(.001,-.05),(.04,0),(.001,.05)],sx*.34,1.02,0,6,cap=False)
    lathe(g,'eisen',[(.001,-.05),(.04,0),(.001,.05)],0,1.37,0,6,cap=False);panel(g,'eisen',[(-.15,.55),(.15,.55),(.15,.76),(0,.8),(-.15,.76)],[],.02,(0,0,.025),0,.3)
    g=k('obelisk');box(g,'stein',.95,.2,.95,0,.08,0,b=.04);box(g,'stein',.76,.55,.76,0,.45,0,b=.03);box(g,'stein',.86,.1,.86,0,.76,0,b=.03);box(g,'stein',.5,1.55,.5,0,1.58,0,b=.025,taper=.66);box(g,'stein',.33,.26,.33,0,2.48,0,b=.01,taper=.06)
    engel(k('engel'))
    g=k('einfassung')
    for s in(-1,1):box(g,'stein',.11,.2,1.85,s*.48,.06,1.12,b=.025)
    box(g,'stein',1.07,.2,.11,0,.06,2.05,b=.025)
    g=k('huegel');V=[];F=[];nx,nz=7,11
    for j in range(nz+1):
        for i in range(nx+1):
            u,v=i/nx*2-1,j/nz*2-1;h=max(0,1-abs(u)**2.6)*max(0,1-abs(v)**4);V.append((u*.52,.17*h**.6*(1+.3*MN.noise(Vector((u*3,v*4,1))))-.025,1.1+v*1.0))
    F=[[j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1] for j in range(nz) for i in range(nx)];g.add('erde',V,F,None,None,80)
    for i in range(16):
        x,z=rnd.uniform(-.4,.4),rnd.uniform(.3,1.9);r=rnd.uniform(.03,.07);lathe(g,'erde',[(.0,-r),(r,-r*.3),(r*.8,r*.5),(.0,r*.8)],x,.13,z,5,cap=False)
    g=k('grablicht');lathe(g,'glut',[(.036,.012),(.043,.05),(.043,.13),(.036,.15)],0,0,0,9,cap=False);lathe(g,'farbe',[(.045,0),(.045,.015),(.036,.02)],0,0,0,9,col=(.35,.26,.1));lathe(g,'farbe',[(.045,.148),(.045,.165),(.028,.19),(.012,.2)],0,0,0,9,col=(.35,.26,.1))
    g=k('blumen');lathe(g,'farbe',[(.05,0),(.085,.08),(.07,.2),(.09,.24)],0,0,0,9,col=(.2,.2,.19))
    for i in range(8):
        a=rnd.uniform(0,6.28);r=rnd.uniform(.02,.15);x,z,y=r*cos(a),r*sin(a),.36+rnd.uniform(-.06,.1);tube(g,'farbe',[(x*.2,.2,z*.2),(x,y,z)],[.005,.004],3,col=(.05,.09,.03));q=rnd.random();c=(.38,.03,.03) if q<.45 else (.5,.45,.36) if q<.8 else(.24,.13,.05);lathe(g,'farbe',[(.0,-.02),(.032,.0),(.038,.022),(.012,.032)],x,y,z,6,col=c,cap=False)
        tube(g,'farbe',[(x*.5,.28,z*.5),(x*1.4+.01,.31,z*1.4)],[.013,.002],3,col=(.05,.1,.035))
    g=k('laterne')
    lathe(g,'eisen',[(.2,0),(.2,.07),(.15,.12),(.13,.3),(.08,.4),(.075,.55),(.055,.62),(.04,2.55),(.07,2.6),(.04,2.66),(.05,2.78),(.17,2.86),(.17,2.88)],0,0,0,10)
    for s in(-1,1):spirale(g,(s*.17,2.5,0),s,.13)
    for i in range(4):
        a=i*pi/2+pi/4;tube(g,'eisen',[(cos(a)*.15,2.88,sin(a)*.15),(cos(a)*.2,3.3,sin(a)*.2)],[.012,.012],4)
    lathe(g,'eisen',[(.24,3.29),(.25,3.32),(.13,3.44),(.06,3.48),(.05,3.54),(.0,3.62)],0,0,0,4,ry=pi/4,ang=20)
    g=k('zaun')      # 1 m breit, wird gestreckt
    for i in range(6):
        x=-.5+(i+.5)/6;tube(g,'eisen',[(x,.04,0),(x,1.96,0)],[.017,.017],4,ang=30,capend=False);lathe(g,'eisen',[(.012,1.95),(.038,2.02),(.03,2.06),(.001,2.2)],x,0,0,4,cap=False)
        if i%2==0:c=[(x+1/12+.062*cos(t),1.72+.062*sin(t),0) for t in np.linspace(0,2*pi,9)];tube(g,'eisen',c,[.009]*9,3,capend=False)
    for y in(.25,1.6,1.84):tube(g,'eisen',[(-.5,y,0),(.5,y,0)],[.026,.026],4,ang=30,capend=False)
    g=k('pfosten');box(g,'stein',.36,.3,.36,0,.12,0,b=.04);box(g,'stein',.26,2.25,.26,0,1.12,0,b=.03);box(g,'stein',.38,.1,.38,0,2.3,0,b=.03);box(g,'stein',.32,.2,.32,0,2.44,0,b=.02,taper=.2)
    g=k('holzzaun')
    box(g,'holz',.13,1.4,.13,0,.65,0,b=.02,rz=.02)
    for y in(.45,.98):box(g,'holz',.05,.13,2.56,.07,y,1.25,b=.012,rx=.006)
    g=k('bank')
    for s in(-1,1):box(g,'stein',.16,.44,.44,s*.6,.2,0,b=.03)
    box(g,'stein',1.65,.11,.52,0,.46,0,b=.03)
    g=k('sarg');P=[(-.2,0),(.2,0),(.36,1.35),(.24,1.95),(-.24,1.95),(-.36,1.35)]
    h=G('x');panel(h,'holz',P,[],.34,(0,0,0),0,.6);panel(h,'holz',[(x*1.08,y*1.02-.02) for x,y in P],[],.05,(.13,.05,.21),0,.6)
    for q,L in h.p.items():
        for V,F,U,c,N in L:g.add(q[0],xf(V,(0,.2,1),0,-pi/2),F,U,c,q[1])
    spaten(g,.75,.7,.12);
    for i in range(3):
        g2=k('tot%d'%(i+1));baum(g2,random.Random(70+i),5.2,.27,[8,6,5][i])
    g=k('eiche');baum(g,random.Random(91),8.2,.62,9,True)
    fichte(k('fichte1'),random.Random(31),9.,16,8,2);fichte(k('fichte2'),random.Random(32),8.2,13,7,2);fichte(k('fichtefern'),random.Random(33),9.,10,6,1)
    return K
def engel(g):
    """Trauernder Engel mit Kapuze auf Sockel."""
    S=0;box(g,'stein',1.15,.22,1.15,0,.09,0,b=.05);box(g,'stein',.86,.86,.86,0,.62,0,b=.035);box(g,'stein',1.0,.12,1.0,0,1.1,0,b=.04);box(g,'stein',.8,.1,.8,0,1.2,0,b=.04)
    t=G('t');n=48
    prof=[(.0,0),(.36,.0),(.35,.12),(.3,.4),(.25,.75),(.205,1.0),(.2,1.1),(.225,1.28),(.235,1.4),(.2,1.5),(.1,1.57),(.08,1.62),(.0,1.63)]
    def f(a,h):
        k=max(0,1-h/1.45);return 1+.11*k**.7*(sin(a*9+2*sin(h*2.2))+.5*sin(a*17+h*3))+(.10*k*max(0,cos(a+pi/2)))
    P=[]
    for i in range(len(prof)-1):
        for q in range(4):P.append((prof[i][0]+(prof[i+1][0]-prof[i][0])*q/4,prof[i][1]+(prof[i+1][1]-prof[i][1])*q/4))
    lathe(t,'stein',P,0,0,0,n,fn=f)
    # Kopf mit Kapuze, nach vorn geneigt
    def ell(c,r,rx=0,seg=14):lathe(t,'stein',[(max(1e-3,sin(a)),-cos(a)) for a in np.linspace(.02,pi-.02,seg)],0,0,0,20);L=t.p[('stein',40)];V,F,U,co,N=L[-1];L[-1]=(xf(V*np.array(r),c,0,rx),F,U,co,N)
    ell((0,1.72,.07),(.128,.17,.15),.45);ell((0,1.685,.135),(.085,.115,.09),.5);ell((0,1.55,-.01),(.17,.13,.14),.2)
    for s in(-1,1):
        tube(t,'stein',[(s*.2,1.42,0),(s*.29,1.2,.05),(s*.27,1.06,.14)],[.085,.09,.1],12);tube(t,'stein',[(s*.27,1.06,.13),(s*.14,1.16,.25),(s*.035,1.27,.285)],[.1,.075,.042],12)
        tube(t,'stein',[(s*.2,1.08,.17),(s*.19,.8,.17),(s*.2,.58,.13)],[.075,.065,.02],8)
        tube(t,'stein',[(s*.03,1.24,.28),(s*.012,1.4,.27)],[.038,.018],8)
        # Fluegel aus Federn
        for row,(cnt,l0,y0,o) in enumerate(((9,1.15,1.42,.0),(8,.72,1.44,.035),(7,.4,1.46,.065))):
            for i in range(cnt):
                u=i/(cnt-1);a=.10+u*.62;x=s*(.06+u*.34);y=y0+.30*sin(u*1.9);l=l0*(1-.42*u);c=np.array([x+s*sin(a)*l*.5*.45,y-cos(a)*l*.5,-.2-o*1.0-.05*sin(u*3)])
                ell(tuple(c),(.062,l*.55,.022));L=t.p[('stein',40)];V,F,U,co,N=L[-1];L[-1]=(xf(V-c,c,0,0,s*a*.55),F,U,co,N)
        tube(t,'stein',[(s*.05,1.35,-.15),(s*.18,1.62,-.22),(s*.34,1.76,-.24),(s*.42,1.68,-.23)],[.05,.055,.05,.03],10)
    ob=to_obj(t,False);m=ob.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.014;m=ob.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=2;m=ob.modifiers.new('d','DECIMATE');m.ratio=.05
    e=bpy.context.evaluated_depsgraph_get();me=ob.evaluated_get(e).to_mesh();V=np.array([(v.co.x,v.co.z,-v.co.y) for v in me.vertices]);F=[list(p.vertices) for p in me.polygons];print('engel',len(F))
    T=TILE['stein'];U=[]
    for f in F:
        q=V[f];nn=np.abs(np.cross(q[1]-q[0],q[2]-q[0]));U.append([(p[2]/T,p[1]/T) if nn[0]>nn[2]*1.0 else(p[0]/T,p[1]/T) for p in q])
    g.add('stein',V*1.02+[0,1.24,-.02],F,U,None,70);bpy.data.objects.remove(ob)
def baum(g,r,H,R,nb,alt=False):
    def ast(p,d,L,rad,lv):
        n=[8,5,3,2][min(lv,3)];s=[9,5,3,3][min(lv,3)]
        if alt:n+=1
        P=[p];Rr=[rad];q=np.array(p,float);dd=nrm(d)
        for i in range(n):
            w=.16 if lv==0 else .30
            dd=nrm(dd+np.array([r.gauss(0,w),r.gauss(0,w*.7)+(.05 if lv else .12)-(.10 if lv>1 else 0),r.gauss(0,w)]));q=q+dd*L/n;P.append(q.copy());t=(i+1)/n;Rr.append(rad*((1-t)**.8*.82+(.18 if lv<1 else .05)))
        if lv==0:Rr[0]*=1.55;Rr[1]*=1.08
        tube(g,'rinde',P,Rr,s,None,75,False,2 if lv==0 else 1)
        if lv>=3:return
        k=[nb,6 if alt else 5,4 if alt else 3][lv]
        for i in range(k):
            t=(.32 if lv==0 else .22)+.68*(i+r.random()*.6)/k;t=min(t,.98);j=int(t*n);f=t*n-j;c=P[j]*(1-f)+P[min(j+1,n)]*f;rr=Rr[j]*(1-f)+Rr[min(j+1,n)]*f;ax=nrm(P[min(j+1,n)]-P[j]);a=i*2.4+r.random();e=nrm(np.cross(ax,[.31,.2,.9]));e2=np.cross(ax,e);side=e*cos(a)+e2*sin(a);an=r.uniform(.65,1.15);dn=nrm(ax*cos(an)+side*sin(an))
            ast(c,dn,L*(.62 if lv==0 else .55)*(1.12-.6*t)*r.uniform(.8,1.2),min(rr*.62,rad*.5),lv+1)
    ast(np.array([0,-.12,0.]),np.array([r.uniform(-.12,.12),1,r.uniform(-.12,.12)]),H,R,0)
    for i in range(7 if alt else 5):
        a=i/5*2*pi*(5/7 if alt else 1)+r.random()*.6;l=R*r.uniform(2.4,3.8);tube(g,'rinde',[(cos(a)*R*.6,R*1.3,sin(a)*R*.6),(cos(a)*l*.55,R*.35,sin(a)*l*.55),(cos(a+.2)*l,-.08,sin(a+.2)*l)],[R*.42,R*.3,R*.1],6,None,75,False)
    if alt:
        for k in range(4):
            a=k*pi/2+.3;efeu(g,(cos(a)*R*.95,0,-sin(a)*R*.95),a+pi/2,1.1,3.6,17,60+k)
def fichte(g,r,H,wh,per,kr):
    tube(g,'rinde',[(0,-.1,0),(.02,H*.3,0),(0,H*.97,0)],[.2,.14,.015],6,None,75,False);V=[];F=[];U=[];N=[]
    for w in range(wh):
        t=w/(wh-1);y=.75+(H-1.2)*t**.92;L=(2.55*(1-t)**.85+.32)*r.uniform(.9,1.1)
        p=per if t<.8 else max(4,per-2)
        for i in range(p):
            a=(i+r.random()*.5)/p*2*pi+w*1.7;l=L*r.uniform(.8,1.12);up=.35*t-.18+r.uniform(-.1,.1)
            for c in range(kr):
                roll=r.uniform(-.35,.35)+(1.25 if c else 0);W=l*.36;pr=[(0,0),(.55,up*.55+.03),(1.,up-.16)];k=len(V)
                for x,h in pr:
                    for sd in(-1,1):
                        q=np.array([x*l,h*l+sd*W*sin(roll),sd*W*cos(roll)]);q=xf([q],(0,y,0),a)[0];V.append(q);N.append(nrm(np.array([q[0],.9+.25*(q[1]-y),q[2]])))
                for s in range(2):
                    b=k+s*2;F.append([b,b+2,b+3,b+1]);x0,x1=pr[s][0],pr[s+1][0];U.append([(x0,0),(x1,0),(x1,1),(x0,1)])
    k=len(V)
    for a in(0,pi/2,pi/4):
        k=len(V);V+=list(xf([(-.22,H-1.25,0),(.22,H-1.25,0),(.22,H+.1,0),(-.22,H+.1,0)],(0,0,0),a));N+=[nrm((0,1,.0))]*4;F.append([k,k+1,k+2,k+3]);U.append([(.55,0),(.55,1),(1,1),(1,0)])
    g.add('nadel',V,F,U,None,180,N)

# ---------------------------------------------------------------- Blender-Objekte, AO, Export
def to_obj(g,weld=True):
    V=[];F=[];U=[];Cc=[];M=[];S=[];Nn=[];mats=[];cn=False
    for (m,ang),parts in g.p.items():
        if m not in mats:mats.append(m)
        for v,f,u,c,N in parts:
            b=len(V);V+=[(p[0],-p[2],p[1]) for p in v]
            Nn+=[(n[0],-n[2],n[1]) for n in N] if N is not None else [(0,0,0)]*len(v)
            if N is not None:cn=True
            for i,q in enumerate(f):
                F.append([b+j for j in q]);U+=list(u[i]) if u else autouv(v[q],TILE[m]);M.append(mats.index(m));Cc+= [c or(1,1,1)]*len(q);S.append(ang)
    me=bpy.data.meshes.new(g.name);me.from_pydata(V,[],F)
    for m in mats:me.materials.append(mat(m))
    me.polygons.foreach_set('material_index',M);l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',(np.round(np.array(U)*512)/512).astype(np.float32).ravel())
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',np.c_[np.array(Cc,np.float32),np.ones(len(Cc))].astype(np.float32).ravel());me.color_attributes.active_color=ca
    ob=bpy.data.objects.new(g.name,me);bpy.context.scene.collection.objects.link(ob);me.polygons.foreach_set('use_smooth',[True]*len(F))
    # scharfe Kanten nach Winkel je Teil
    me.update();bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces)==2:e.smooth=e.calc_face_angle(0)<math.radians(S[e.link_faces[0].index])
        else:e.smooth=True
    bm.to_mesh(me);bm.free()
    if cn:
        me.update();nn=[me.corner_normals[i].vector.copy() for i in range(len(me.loops))]
        for i,lp in enumerate(me.loops):
            q=Nn[lp.vertex_index]
            if q!=(0,0,0):nn[i]=Vector(q)
        me.normals_split_custom_set(nn)
    ob['nn']=1 if cn else 0;return ob
def ao(ob,boden=True,samples=None,others=(),gr=.55):
    """AO in Eckfarben backen und mit der Grundfarbe verrechnen, unten Schmutz."""
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=samples or(8 if FAST else 48);sc.cycles.device='CPU'
    if not sc.world:sc.world=bpy.data.worlds.new('w')
    sc.world.light_settings.distance=2.6 if len(ob.data.polygons)>6000 or ob.name in('gruft','schuppen','ring') else 1.1
    me=ob.data;n=len(me.loops);c0=np.empty(n*4,np.float32);me.color_attributes['Col'].data.foreach_get('color',c0);c0=c0.reshape(-1,4).copy()
    a=me.color_attributes.new('AO','FLOAT_COLOR','CORNER');me.color_attributes.active_color=a;p=None
    if boden:
        bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.0));p=bpy.context.object
    for o in bpy.data.objects:o.hide_render=not(o==ob or o==p or o in others);o.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    v=np.empty(n*4,np.float32);a.data.foreach_get('color',v);v=v.reshape(-1,4)[:,:3].mean(1)
    li=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',li);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);z=co.reshape(-1,3)[li,2]
    mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi);tot=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',tot);names=np.array([m.name for m in me.materials]);nm=np.repeat(names[mi],tot)
    v=np.clip(v,0,1)**.9;v=.16+.84*v
    dirt=1-(1-gr)*np.exp(-np.maximum(z,0)/.55)*np.isin(nm,['mauer','stein','holz']);v=v*dirt
    emi=np.isin(nm,['glas','glut','flamme','uhr']);v[emi]=1;ef=np.isin(nm,['efeu','nadel']);v[ef]=.45+.55*v[ef]
    if ob.name.startswith('fichte'):
        x=co.reshape(-1,3)[li];rr=np.hypot(x[:,0],x[:,1]);H=9.;v=np.where(nm=='nadel',np.clip(.32+.75*rr/np.maximum(.5,2.6*(1-z/H)**.85),.3,1.05),.55)
    if ob.name.startswith(('tot','eiche')):v=np.where(nm=='rinde',np.clip(v*1.05,.3,1),v)
    c0[:,:3]*=(np.round(v*28)/28)[:,None];me.color_attributes.remove(me.color_attributes['AO']);c=me.color_attributes['Col'];c.data.foreach_set('color',c0.ravel());me.color_attributes.active_color=c
    # dunkle Hohlraeume ("farbe" ohne eigene Farbe) = schwarz
    if p:bpy.data.objects.remove(p)
if __name__=='__main__':
    ST=[kirche(),turm(),ring(),gruft(),schuppen()]
    # Hohlraum-Flaechen in Turm und Gruft schwarz faerben
    for g in ST:
        if g.name in('turm','gruft'):
            for k in list(g.p):
                if k[0]=='farbe':g.p[k]=[(V,F,U,(.012,.012,.014) if c is None else c,N) for V,F,U,c,N in g.p[k]]
    obs=[to_obj(g) for g in ST];kobs=[to_obj(g) for g in kit()]
    for o in obs:ao(o,others=[obs[0],obs[1]] if o in obs[:2] else ())
    for o in kobs:ao(o)
    for o in bpy.data.objects:o.hide_render=False
    for o in obs+kobs:
        o.data.calc_loop_triangles();print('%-12s %6d Dreiecke'%(o.name,len(o.data.loop_triangles)),[m.name for m in o.data.materials])
    bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb','.blend'))
    bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_yup=True,export_apply=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_materials='EXPORT',export_animations=False,export_image_format='NONE')
