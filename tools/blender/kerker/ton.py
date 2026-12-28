# Modellieren wie mit Ton: Körper aus weich verschmolzenen Formen (Abstandsfeld), Falten und Warzen echt in der Form.
from kit import *
from kit import _bm
from skimage.measure import marching_cubes
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k): return -smin(-a,-b,k)
def drehung(rot): return np.array(Euler(rad(*rot)).to_matrix())
def ell(c,r,rot=(0,0,0)):
    """Ellipsoid"""
    c=np.array(c,float);r=np.array(r if hasattr(r,'__len__') else (r,)*3,float);R=drehung(rot);m=r.max()
    def f(P):
        q=(P-c)@R;a=np.linalg.norm(q/r,axis=-1);b=np.linalg.norm(q/r**2,axis=-1);return np.where(b>1e-9,a*(a-1)/np.maximum(b,1e-9),-r.min())
    return f,c-m,c+m
def seil_(pts,rad_,n=0):
    """dicker Schlauch mit wechselndem Radius; Eintrag (breit, hoch) macht ihn flach (Hochachse z)"""
    L=[list(p)+[q if not hasattr(q,'__len__') else q[0]] for p,q in zip(pts,rad_)];C=spline(L,n or (len(pts)-1)*6+1);lo=(C[:,:3]-C[:,3:4]).min(0);hi=(C[:,:3]+C[:,3:4]).max(0)
    def f(P):
        d=None
        for a,b in zip(C[:-1],C[1:]):
            u=b[:3]-a[:3];w=P-a[:3];t=np.clip((w@u)/max(u@u,1e-12),0,1);e=np.linalg.norm(w-t[...,None]*u,axis=-1)-(a[3]+(b[3]-a[3])*t);d=e if d is None else np.minimum(d,e)
        return d
    return f,lo,hi
def quader(c,s,r=.01,rot=(0,0,0)):
    c=np.array(c,float);s=np.array(s,float)/2-r;R=drehung(rot);m=np.linalg.norm(s)+r
    def f(P): q=np.abs((P-c)@R)-s;return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    return f,c-m,c+m
def reifen(c,R_,r,rot=(0,0,0),sy=1.):
    c=np.array(c,float);R=drehung(rot);m=R_*max(1,sy)+r
    def f(P): q=(P-c)@R;return np.hypot(np.hypot(q[...,0],q[...,1]/sy)-R_,q[...,2])-r
    return f,c-m,c+m
class Ton:
    def __init__(s,lo,hi,h=.01):
        s.h=h;s.lo=np.array(lo,float);n=np.ceil((np.array(hi)-s.lo)/h).astype(int)+1;s.n=n;g=[s.lo[i]+np.arange(n[i])*h for i in range(3)];s.P=np.stack(np.meshgrid(*g,indexing='ij'),-1).astype(np.float32);s.d=np.full(n,1.,np.float32)
    def _cut(s,lo,hi,k):
        a=np.clip(np.floor((lo-k-s.h*3-s.lo)/s.h).astype(int),0,s.n);b=np.clip(np.ceil((hi+k+s.h*3-s.lo)/s.h).astype(int)+1,0,s.n);return tuple(slice(x,y) for x,y in zip(a,b))
    def plus(s,F,k=.04):
        f,lo,hi=F;q=s._cut(lo,hi,k);s.d[q]=smin(s.d[q],f(s.P[q]).astype(np.float32),k);return s
    def minus(s,F,k=.01):
        f,lo,hi=F;q=s._cut(lo,hi,k);s.d[q]=smax(s.d[q],-f(s.P[q]).astype(np.float32),k);return s
    def beide(s,fn,k=.04,minus=False):
        """fn(vz) liefert eine Form; wird links (+1) und rechts (-1) gesetzt"""
        for v in(1,-1): (s.minus if minus else s.plus)(fn(v),k)
        return s
    def drauf(s,fn): m=np.abs(s.d)<.06;s.d[m]+=fn(s.P[m]).astype(np.float32);return s
    def rau(s,amp,sk,seed=0,wo=None):
        """gleichmäßiges Rauschen auf die Oberfläche"""
        from scipy.ndimage import gaussian_filter as gf
        r=np.random.default_rng(seed).standard_normal(s.n).astype(np.float32);r=gf(r,sk/s.h);r/=r.std();s.d+=r*amp*(wo(s.P) if wo else 1);return s
    def haut(s,n,wo,seed=0,abst=.05):
        """zufällige Punkte auf der Oberfläche (für Warzen, Moos): wo(P)->Wahrheit"""
        i=np.argwhere(np.abs(s.d)<s.h*.6);P=s.lo+i*s.h;P=P[wo(P)];r=np.random.default_rng(seed);r.shuffle(P);o=[]
        for p in P:
            if all(np.linalg.norm(p-q)>abst for q in o): o.append(p)
            if len(o)>=n: break
        return o
    def norm(s,p):
        i=np.clip(((np.array(p)-s.lo)/s.h).astype(int),1,s.n-2);d=s.d;g=np.array([d[i[0]+1,i[1],i[2]]-d[i[0]-1,i[1],i[2]],d[i[0],i[1]+1,i[2]]-d[i[0],i[1]-1,i[2]],d[i[0],i[1],i[2]+1]-d[i[0],i[1],i[2]-1]]);return g/(np.linalg.norm(g)+1e-9)
    def netz(s,glatt=2):
        from scipy.ndimage import gaussian_filter as gf
        d=gf(s.d,.6) if glatt else s.d;v,f,_,_=marching_cubes(np.pad(d,1,constant_values=1.),0.);v=(v-1)*s.h+s.lo
        me=bpy.data.meshes.new('t');me.from_pydata(v.tolist(),[],f.tolist());bm=bmesh.new();bm.from_mesh(me);bpy.data.meshes.remove(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        # lose Krümel weg
        for _ in range(glatt): bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bm.normal_update();return bm
def tau(pts,r,dreh=26.,n=0,res=6,lagen=3,zu=False):
    """geschlagenes Seil aus Litzen; dreh = Umdrehungen je Meter"""
    n=n or max(12,int(sum((Vector(b)-Vector(a)).length for a,b in zip(pts[:-1],pts[1:]))/r*1.3));C=[Vector(p) for p in spline([tuple(p) for p in pts],n)];L=[[] for _ in range(lagen)];up=Vector((0,0,1));w=0
    for i in range(n):
        d=(C[min(n-1,i+1)]-C[max(0,i-1)]).normalized();u=up-d*up.dot(d)
        if u.length<.05: u=Vector((0,1,0))-d*d.y
        u.normalize();v=u.cross(d);up=u;w+=(C[i]-C[i-1]).length*dreh if i else 0
        for k in range(lagen): a=math.tau*(k/lagen+w);L[k].append(C[i]+(u*math.cos(a)+v*math.sin(a))*r*.52)
    return join(*[tube(l,[r*.56]*n,n=n,res=res) for l in L])
