# Schlagabtausch: Baukasten für Formen (Schläuche, Hüllen, Tücher, Klingen) – alles mit Knochengewichten und Palettenfeld
import numpy as np, math, bpy
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector
SKIN,A,B,METAL,GOLD,LEATHER,HAIR,GLOW,EYEW,IRIS,DARK,UNDER,BLUSH,WOOD,WHITE,LINING=range(16)
def nrm(v): v=np.asarray(v,float);return v/max(1e-12,np.linalg.norm(v))
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def cat(P,n):
    P=np.asarray(P,float);m=len(P)
    if m==2: return P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for t in np.linspace(0,m-1-1e-9,n):
        i=int(t);f=t-i;a,b,c,d=Q[i:i+4];o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def grid(nu,nv,cu=False):
    F=[]
    for j in range(nv-1):
        for i in range(nu if cu else nu-1):
            a=j*nu+i;b=j*nu+(i+1)%nu;F.append((a,b,b+nu,a+nu))
    return F
def decimate(V,F,ratio):
    me=bpy.data.meshes.new('x');me.from_pydata(V.tolist(),[],[tuple(map(int,f)) for f in F]);o=bpy.data.objects.new('x',me);bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('d','DECIMATE');m.ratio=ratio;dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg).to_mesh()
    V2=np.array([v.co for v in e.vertices]);F2=[tuple(p.vertices) for p in e.polygons];bpy.data.objects.remove(o);return V2,F2
class Fig:
    def __init__(s,bones): s.bones=bones;s.bi={b:i for i,b in enumerate(bones)};s.V=[];s.F=[];s.S=[];s.W=[];s.H=[];s.n=0;s.kd=None;s.shade=[]
    def near(s,V,k=6):
        o=np.zeros((len(V),len(s.bones)))
        for i,v in enumerate(V):
            tot=0
            for co,j,d in s.kd.find_n(v,k): w=1/(d+.004)**2;o[i]+=w*s.kW[j];tot+=w
            o[i]/=tot
        return o
    def setnear(s,V,W): s.kd=KDTree(len(V));[s.kd.insert(v,i) for i,v in enumerate(V)];s.kd.balance();s.kW=W
    def wts(s,V,w):
        if isinstance(w,str):
            if w=='near': return s.near(V)
            o=np.zeros((len(V),len(s.bones)));o[:,s.bi[w]]=1;return o
        if isinstance(w,np.ndarray): return w
        d=w(V);o=np.zeros((len(V),len(s.bones)))
        for k,x in d.items(): o[:,s.bi[k]]+=x
        return o/np.maximum(o.sum(1,keepdims=True),1e-9)
    def add(s,V,F,slot,w='near',hard=False,shade=0.,zu=False):
        V=np.asarray(V,float)
        if zu:   # geschlossene Form: Flächen müssen nach außen zeigen
            m=V.mean(0);vol=sum(np.dot(V[q[0]]-m,np.cross(V[q[i]]-m,V[q[i+1]]-m)) for q in F for i in range(1,len(q)-1))
            if vol<0: F=[tuple(q[::-1]) for q in F]
        s.V.append(V);s.F+= [tuple(int(i)+s.n for i in f) for f in F];s.S+=(list(slot) if hasattr(slot,'__len__') else [slot]*len(F));s.H+=[hard]*len(F);s.W.append(s.wts(V,w));s.shade.append(np.full(len(V),shade));s.n+=len(V);return V
    # Schlauch entlang eines Pfads. r: (rx,ry) je Stützpunkt; ref: Richtung für rx
    def tube(s,P,r,slot,w='near',seg=12,n=None,ref=(1,0,0),cap=(1,1),p=2.,hard=False,shade=0.,twist=0,X=None):
        P=np.asarray(P,float);r=np.array([(a,a) if np.isscalar(a) else a for a in r],float);n=n or max(2,len(P)*3-2);seg=max(5,round(seg*.8));n=max(len(P),round(n*.85)) if n>5 else n
        C=cat(P,n);Rr=np.maximum(cat(r,n) if len(r)>1 else np.repeat(r,n,0),1e-4);T=np.gradient(C,axis=0);V=[];ref=np.asarray(ref,float)
        rings=[]
        for i in range(n):
            t=nrm(T[i]);x=ref-t*(ref@t);x=nrm(x) if np.linalg.norm(x)>1e-3 else nrm(np.cross(t,[0,1,.1]));y=np.cross(t,x);rings.append((C[i],x,y,t,Rr[i]))
        def ring(c,x,y,rr,f=1.):
            a=np.arange(seg)/seg*2*math.pi+twist;ca,sa=np.cos(a),np.sin(a);k=(np.abs(ca)**p+np.abs(sa)**p)**(-1/p);return c+f*(np.outer(ca*k*rr[0],x)+np.outer(sa*k*rr[1],y))
        R=[]
        if cap[0]:
            c,x,y,t,rr=rings[0];h=min(rr)*cap[0]
            for a in (15,45,72): R.append(ring(c-t*h*math.cos(math.radians(a)),x,y,rr,math.sin(math.radians(a))))
        for c,x,y,t,rr in rings: R.append(ring(c,x,y,rr))
        if cap[1]:
            c,x,y,t,rr=rings[-1];h=min(rr)*cap[1]
            for a in (72,45,15): R.append(ring(c+t*h*math.cos(math.radians(a)),x,y,rr,math.sin(math.radians(a))))
        V=np.vstack(R);F=grid(seg,len(R),True)
        F.append(tuple(range(seg))[::-1]);m=(len(R)-1)*seg;F.append(tuple(range(m,m+seg)))
        if X is not None: V=X(V)
        return s.add(V,F,slot,w,hard,shade,True)
    # Tuch/Platte: fn(u,v)->Punkt, mit Dicke
    def sheet(s,fn,nu,nv,th,slot,w='near',back=None,cu=False,hard=False,shade=0.,uv=(0,1,0,1),out=None,mitte=None):
        us=np.linspace(uv[0],uv[1],nu,endpoint=not cu);vs=np.linspace(uv[2],uv[3],nv);G=np.array([[fn(u,v) for u in us] for v in vs])
        du=np.gradient(G,axis=1) if not cu else (np.roll(G,-1,1)-np.roll(G,1,1));dv=np.gradient(G,axis=0);N=np.cross(du,dv);N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
        T=G+N*th/2;U=G-N*th/2;V=np.vstack([T.reshape(-1,3),U.reshape(-1,3)]);m=nu*nv;f=grid(nu,nv,cu);F=list(f)+[tuple(i+m for i in q[::-1]) for q in f];S=[slot]*len(f)+[slot if back is None else back]*len(f)
        if back is not None and back!=slot:   # Außenseite bestimmen: weg von der Körperachse (oder Richtung 'out')
            q=G-mitte if mitte is not None else G*[1,1,0] if out is None else np.broadcast_to(np.asarray(out,float),G.shape)
            if (N*q).sum()<0: S=S[len(f):]+S[:len(f)]
        def edge(a,b): F.append((b,a,a+m,b+m));S.append(slot)
        for i in range(nu if cu else nu-1): j=(i+1)%nu;edge(i,j);k=(nv-1)*nu;edge(k+j,k+i)
        if not cu:
            for j in range(nv-1): edge((j+1)*nu,j*nu);edge(j*nu+nu-1,(j+1)*nu+nu-1)
        return s.add(V,F,S,w,hard,shade)
    # Kugelförmiges, verformbar
    def ball(s,c,r,slot,w='near',nu=18,nv=12,X=None,R=None,p=2.,hard=False,shade=0.):
        if nu<26: nu=max(6,round(nu*.8));nv=max(5,round(nv*.8))
        r=np.array([r]*3 if np.isscalar(r) else r,float);V=[]
        for j in range(nv):
            b=math.pi*(j+.5)/nv
            for i in range(nu):
                a=i/nu*2*math.pi;d=np.array([math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),-math.cos(b)]);d=d*(np.abs(d)**p).sum()**(-1/p);V.append(d*r)
        V=np.array(V);F=grid(nu,nv,True);F.append(tuple(range(nu))[::-1]);m=(nv-1)*nu;F.append(tuple(range(m,m+nu)))
        if X: V=X(V)
        if R is not None: V=V@np.asarray(R).T
        return s.add(V+np.asarray(c),F,slot,w,hard,shade,True)
    # Quader mit gerundeten Kanten (Fase)
    def box(s,c,h,slot,w='near',R=None,bev=.2,X=None,shade=0.):
        h=np.asarray(h,float);b=min(h)*bev;V=[];ix={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for ax in range(3):
                        v=np.array([sx,sy,sz])*(h-b);v[ax]+=[sx,sy,sz][ax]*b;ix[(sx,sy,sz,ax)]=len(V);V.append(v)
        F=[]
        def q(L):
            P=np.array([V[i] for i in L]);c0=P.mean(0);n=np.cross(P[1]-P[0],P[2]-P[1]);F.append(tuple(L) if n@c0>0 else tuple(L[::-1]))
        for ax in range(3):
            o=[a for a in range(3) if a!=ax]
            for sg in(-1,1):
                L=[]
                for u,v in((-1,-1),(1,-1),(1,1),(-1,1)): k=[0,0,0];k[ax]=sg;k[o[0]]=u;k[o[1]]=v;L.append(ix[(*k,ax)])
                q(L)
        for ax in range(3):
            o=[a for a in range(3) if a!=ax]
            for u in(-1,1):
                for v in(-1,1):
                    k0=[0]*3;k0[ax]=-1;k0[o[0]]=u;k0[o[1]]=v;k1=list(k0);k1[ax]=1;q([ix[(*k0,o[0])],ix[(*k1,o[0])],ix[(*k1,o[1])],ix[(*k0,o[1])]])
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1): q([ix[(sx,sy,sz,a)] for a in range(3)])
        V=np.array(V)
        if X: V=X(V)
        if R is not None: V=V@np.asarray(R).T
        return s.add(V+np.asarray(c),F,slot,w,True,shade,True)
    # Hülle aus der Körperoberfläche
    def shell(s,V,F,W,mask,off,slot,smooth=0,rim=True,shade=0.):
        F=[f for f in F if all(mask[i] for i in f)]
        if not F: return
        u=sorted({i for f in F for i in f});m={a:i for i,a in enumerate(u)};F=[tuple(m[i] for i in f) for f in F];X=V[u].copy();w=W[u]
        nb=[set() for _ in u];ec={}
        for f in F:
            for a,b in zip(f,f[1:]+f[:1]): nb[a].add(b);nb[b].add(a);ec[(a,b)]=1
        for _ in range(smooth): X=np.array([X[i]*.5+.5*np.mean([X[j] for j in nb[i]],0) for i in range(len(X))])
        N=np.zeros_like(X)
        for f in F:
            n=np.cross(X[f[1]]-X[f[0]],X[f[2]]-X[f[0]])
            for i in f: N[i]+=n
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);O=X+N*(off(V[u])[:,None] if callable(off) else off)
        be=[(a,b) for (a,b) in ec if (b,a) not in ec]
        if rim and be:
            n0=len(O);bs=sorted({a for e in be for a in e});mp={a:n0+i for i,a in enumerate(bs)};O=np.vstack([O,X[bs]-N[bs]*.004]);w=np.vstack([w,w[bs]]);F=F+[(b,a,mp[a],mp[b]) for a,b in be]
        s.add(O,F,slot,w,False,shade);return O
    # Klinge: Querschnitt Raute mit Mittelgrat; Achse d, flache Seite n
    def blade(s,P,wd,th,slot,w,d_flat,edge=None,shade=0.):
        P=np.asarray(P,float);T=np.gradient(P,axis=0);V=[]
        for i in range(len(P)):
            t=nrm(T[i]);x=np.asarray(d_flat,float);x=nrm(x-t*(x@t));y=np.cross(t,x);V+=[P[i]+x*wd[i],P[i]+y*th[i],P[i]-x*wd[i],P[i]-y*th[i]]
        F=grid(4,len(P),True);F.append((3,2,1,0));m=4*(len(P)-1);F.append((m,m+1,m+2,m+3));return s.add(np.array(V),F,slot,w,True,shade,True)
    def mesh(s): return np.vstack(s.V),s.F,np.array(s.S),np.vstack(s.W),s.H
    def build(s,name,ao=28,arm=None,yshade=.12):
        V,F,S,W,H=s.mesh();me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],F);ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
        bvh=BVHTree.FromPolygons([Vector(v) for v in V],F);rng=np.random.default_rng(3);D=rng.normal(size=(ao,3));D/=np.linalg.norm(D,axis=1,keepdims=True)
        nor=np.array([v.normal for v in me.vertices]);occ=np.zeros(len(V));sz=np.ptp(V[:,2])
        for i in range(len(V)):
            n=nor[i];o=Vector(V[i]+n*.006);c=0;tt=0
            for d in D:
                k=d@n
                if k<0: d=-d;k=-k
                tt+=k;h=bvh.ray_cast(o,Vector(d),.35)
                if h[0] is not None: c+=k*(1-h[3]/.35)
            occ[i]=c/tt
        sh=np.concatenate(s.shade);z=(V[:,2]-V[:,2].min())/sz;val=np.clip(1-occ*1.05-(1-z)*yshade-sh,0.02,.98)
        uv=me.uv_layers.new(name='UVMap');li=0
        for p in me.polygons:
            p.use_smooth=True
            for l in p.loop_indices: uv.data[l].uv=((S[p.index]+.5)/16,val[me.loops[l].vertex_index])
        me.set_sharp_from_angle(angle=math.radians(50))
        mat=bpy.data.materials.get('fig') or bpy.data.materials.new('fig');mat.use_backface_culling=True;me.materials.append(mat)
        if arm:
            W[W<.03]=0
            for i in range(len(W)):
                k=np.argsort(W[i])[:-4];W[i,k]=0
            W/=W.sum(1,keepdims=True)
            for j,b in enumerate(s.bones):
                ix=np.nonzero(W[:,j])[0]
                if len(ix):
                    g=ob.vertex_groups.new(name=b)
                    for i in ix: g.add([int(i)],float(W[i,j]),'REPLACE')
            ob.parent=arm;ob.modifiers.new('a','ARMATURE').object=arm
        return ob
