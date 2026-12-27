# Modelle für ÜBERFLIEGER – komplett per Code in Blender (bmesh) gebaut, AO in Vertexfarben gebacken.
# Blender: Z oben, Nase schaut nach +Y -> three.js: Nase nach -Z.
import bpy,bmesh,math,random,json,base64,sys
import numpy as np
from mathutils import Vector,Matrix,noise
from mathutils.bvhtree import BVHTree
pi=math.pi
def lin(h):
    h=h.lstrip('#');h=h if len(h)==6 else ''.join(x*2 for x in h);v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in v)
class A:
    def __init__(s): s.V=[];s.F=[];s.M=[]     # M: (farbe lin, rough, metal)
    def add(s,bm,col,rough=.7,metal=0,mat=None):
        if mat: bmesh.ops.transform(bm,matrix=mat,verts=bm.verts)
        fl=-1 if mat and mat.determinant()<0 else 1
        bm.verts.ensure_lookup_table();bm.verts.index_update();o=len(s.V);s.V+=[v.co.copy() for v in bm.verts]
        for f in bm.faces:
            s.F.append([v.index+o for v in f.verts][::fl]);c=col
            if callable(col): c=col(f.calc_center_median(),f.normal)
            if isinstance(c,tuple) and isinstance(c[0],(str,tuple)): h,r,m=c
            else: h,r,m=c,rough,metal
            s.M.append((lin(h) if isinstance(h,str) else h,r,m))
        bm.free();return s
    def merge(s,o,mat=None):
        k=len(s.V);s.V+=[(mat@v if mat else v.copy()) for v in o.V];s.F+=[[i+k for i in f] for f in o.F];s.M+=o.M;return s
T=lambda x=0,y=0,z=0:Matrix.Translation((x,y,z))
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z')
S=lambda x,y=None,z=None:Matrix.Diagonal((x,x if y is None else y,x if z is None else z,1))
def box(x,y,z,b=.0,seg=2,sub=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.transform(bm,matrix=S(x,y,z),verts=bm.verts)
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=b,segments=seg,profile=.5,affect='EDGES')
    if sub: bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=sub,use_grid_fill=True)
    bm.normal_update();return bm
def cyl(r,h,n=20,r2=None,b=0,caps=True):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=caps,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if b: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>1],offset=b,segments=2,profile=.5,affect='EDGES')
    bm.normal_update();return bm
def ico(r,s=2):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=s,radius=r);bm.normal_update();return bm
def uvs(r,u=24,v=14):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r);bm.normal_update();return bm
def grid(rings,close=True,cap=True):
    bm=bmesh.new();R=[[bm.verts.new(p) for p in r] for r in rings];n=len(rings[0])
    for a,b in zip(R,R[1:]):
        for i in range(n if close else n-1): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap: bm.faces.new(R[0][::-1]);bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.normal_update();return bm
def torus(R,r,n=40,m=12):
    bm=bmesh.new();V=[[bm.verts.new(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b))) for b in [j/m*2*pi for j in range(m)]] for a in [i/n*2*pi for i in range(n)]]
    for i in range(n):
        for j in range(m): bm.faces.new((V[i][j],V[(i+1)%n][j],V[(i+1)%n][(j+1)%m],V[i][(j+1)%m]))
    bm.normal_update();return bm
def disp(bm,amp,sc,seed=0):
    bm.normal_update()
    for v in bm.verts:
        p=v.co*sc+Vector((seed,seed*1.7,seed*.3));v.co+=v.normal*(noise.noise(p)*amp+noise.noise(p*2.3)*amp*.45)
    bm.normal_update();return bm
def tube(a,b,r,n=8):
    a=Vector(a);b=Vector(b);d=b-a;return cyl(r,d.length,n),T(*((a+b)/2))@d.to_track_quat('Z','Y').to_matrix().to_4x4()

MODELS={}
def out(name,a,ao=1.6,rays=28,ang=42,aomin=.32,ground=False):
    """AO + geglättete Normalen + kompaktes Binärformat"""
    V=a.V;tris=[];fn=[];area=[]
    for f in a.F:
        n=Vector((0,0,0))
        for i in range(1,len(f)-1): n+=(V[f[i]]-V[f[0]]).cross(V[f[i+1]]-V[f[0]])
        area.append(n.length/2);fn.append(n.normalized() if n.length>1e-12 else Vector((0,0,1)))
    key={};vk=[]
    for v in V: vk.append(key.setdefault((round(v.x,4),round(v.y,4),round(v.z,4)),len(key)))
    adj={}
    for fi,f in enumerate(a.F):
        for i in f: adj.setdefault(vk[i],[]).append(fi)
    bvh=BVHTree.FromPolygons(V,a.F);random.seed(3)
    D=[]
    for i in range(rays):
        u=(i+.5)/rays;ph=i*2.39996;r=math.sqrt(u);D.append(Vector((r*math.cos(ph),r*math.sin(ph),math.sqrt(1-u))))
    cs=math.cos(math.radians(ang));aoC={};P=[];N=[];C=[];I=[];ded={}
    def aof(p,n,k):
        if k in aoC: return aoC[k]
        q=n.to_track_quat('Z','Y');o=p+n*.012*max(1,ao/1.6);occ=0
        for d in D:
            dd=q@d;h=bvh.ray_cast(o,dd,ao)
            if h[0] is not None: occ+=1-(h[3]/ao)**1.0*.7
            elif ground and dd.z<0 and -o.z/dd.z<ao*2: occ+=.55
        aoC[k]=max(0,1-occ/rays);return aoC[k]
    for fi,f in enumerate(a.F):
        idx=[]
        for i in f:
            n=Vector((0,0,0))
            for g in adj[vk[i]]:
                if fn[g].dot(fn[fi])>cs: n+=fn[g]*area[g]
            n=n.normalized() if n.length>0 else fn[fi]
            nk=(round(n.x,1),round(n.y,1),round(n.z,1));o=aof(V[i],n,(vk[i],nk))
            (r,g,b),ro,me=a.M[fi];k=aomin+(1-aomin)*o
            al=ro*.49 if not me else .51+ro*.49
            c=(math.sqrt(min(1,r*k)),math.sqrt(min(1,g*k)),math.sqrt(min(1,b*k)),al)
            kk=(vk[i],round(n.x,2),round(n.y,2),round(n.z,2),round(c[0],3),round(c[1],3),round(c[2],3),round(al,2))
            if kk not in ded:
                ded[kk]=len(P);P.append((V[i].x,V[i].z,-V[i].y));N.append((n.x,n.z,-n.y));C.append(c)
            idx.append(ded[kk])
        for i in range(1,len(idx)-1): I+=[idx[0],idx[i],idx[i+1]]
    P=np.array(P,dtype=np.float32);mn=P.min(0);mx=P.max(0);ext=float(max(1e-6,(np.abs(P)).max()))
    b=lambda x:base64.b64encode(x.tobytes()).decode()
    MODELS[name]=dict(e=round(ext,5),n=len(P),p=b((P/ext*32767).round().astype(np.int16)),q=b((np.array(N)*127).round().astype(np.int8)),c=b((np.array(C)*255).round().clip(0,255).astype(np.uint8)),
        i=b(np.array(I,dtype=np.uint16 if len(P)<65536 else np.uint32)),t=0 if len(P)<65536 else 1,mn=[round(float(x),3) for x in mn],mx=[round(float(x),3) for x in mx])
    print(f'{name:14s} v{len(P):6d} t{len(I)//3:6d}',flush=True)

# ================= FLUGZEUGE =================
def interp(keys,t):
    for (a,*va),(b,*vb) in zip(keys,keys[1:]):
        if a<=t<=b:
            k=(t-a)/(b-a);k=k*k*(3-2*k);return [x+(y-x)*k for x,y in zip(va,vb)]
    return list(keys[-1][1:])
def ringpts(y,cz,rx,rz,pw,n): 
    r=[]
    for i in range(n):
        a=i/n*2*pi;c,s=math.cos(a),math.sin(a);e=2/pw
        r.append((rx*abs(c)**e*(1 if c>=0 else -1),y,cz+rz*abs(s)**e*(1 if s>=0 else -1)))
    return r
def wing(root,tip,sweep,span,dih,th,col,n=10,cut=8,x0=.3,round_tip=True,rough=.45,metal=0):
    """Tragfläche rechts: Profil-Loft"""
    prof=[(-.5,.0),(-.42,.05),(-.2,.095),(.1,.12),(.32,.1),(.45,.055),(.5,.0),(.45,-.03),(.3,-.045),(0,-.05),(-.3,-.03)]
    R=[]
    ts=[i/n for i in range(n+1)]+([1.012,1.02] if round_tip else [])
    for t in ts:
        k=min(t,1);c=root+(tip-root)*k
        if round_tip and t>.86: c*=math.sqrt(max(.02,1-((t-.86)/.165)**2))
        x=x0+span*t;y0=sweep*k;z=dih*k
        R.append([(x,y0+py*c,z+pz*c*th/.12) for py,pz in prof])
    return grid(R)
PL=[
 dict(id='p1',L=6.6,keys=[(0,-.05,.10,.12,2.2),(.12,-.02,.2,.3,2.2),(.4,.0,.46,.58,2.6),(.6,.02,.58,.68,2.8),(.8,0,.6,.62,2.4),(.94,-.02,.52,.54,2.2),(1,-.02,.4,.42,2)],
  main='#c8402c',sec='#f3e3c0',trim='#5a3a22',frame='#b98a52',mt='#b8b2a6',wing=(1.5,1.25,-.1,4.4,.32,.13),bi=True,ck=.56),
 dict(id='p2',L=7.4,keys=[(0,.22,.07,.09,2),(.15,.16,.24,.3,2),(.45,.02,.6,.68,2.1),(.68,0,.68,.72,2.1),(.86,-.03,.58,.6,2.1),(.96,-.06,.36,.36,2),(1,-.07,.14,.14,2)],
  main='#1f7f86',sec='#f6f1e4',trim='#f08a24',frame='#9aa3a8',mt='#dfe4e6',wing=(1.7,.75,-.55,5.0,.42,.12),bi=False,ck=.7),
 dict(id='p3',L=6.2,keys=[(0,.2,.16,.18,2.4),(.15,.16,.36,.42,2.6),(.45,.05,.78,.84,3),(.7,.02,.86,.9,3),(.88,0,.76,.78,2.7),(.97,0,.52,.52,2.3),(1,0,.3,.3,2)],
  main='#f5b81f',sec='#e2432f',trim='#2a6fd0',frame='#d9b27c',mt='#f3f3f3',wing=(1.9,1.45,-.12,4.3,.3,.17),bi=False,ck=.62),
 dict(id='p4',L=8.6,keys=[(0,.12,.26,.26,2.2),(.12,.1,.42,.42,2.3),(.45,.02,.6,.6,2.5),(.68,0,.52,.6,2.2),(.86,-.06,.32,.36,2),(.96,-.12,.13,.15,2),(1,-.14,.03,.03,2)],
  main='#2a57b0',sec='#e9edf5',trim='#e6b23c',frame='#7e8896',mt='#c9d2de',wing=(3.0,.8,-1.9,4.0,.14,.09),bi=False,ck=.72)]
def plane(p):
    L=p['L'];yo=lambda t:(t-.52)*L;k=p['keys'];n=26
    prof=lambda t:interp(k,t)
    pw=lambda t:prof(t)[3]
    # --- Rumpf 0: Gerippe
    a=A()
    for i in range(11):
        t=.02+i*.093;cz,rx,rz,w=prof(t);o=ringpts(yo(t),cz,rx,rz,w,18);q=ringpts(yo(t),cz,rx*.82,rz*.82,w,18)
        rr=[[Vector(v)+Vector((0,d,0)) for v in s] for s,d in ((o,-.05),(o,.05),(q,.05),(q,-.05),(o,-.05))]
        a.add(grid(rr,True,False),p['frame'],.75)
    for j in range(8):
        an=j/8*2*pi+.2
        R=[]
        for i in range(23):
            t=.02+i*.93/22;cz,rx,rz,w=prof(t);e=2/w;c,s=math.cos(an),math.sin(an)
            q=Vector((rx*.97*abs(c)**e*(1 if c>0 else -1),yo(t),cz+rz*.97*abs(s)**e*(1 if s>0 else -1)));u=.035
            R.append([q+Vector((u,0,u)),q+Vector((-u,0,u)),q+Vector((-u,0,-u)),q+Vector((u,0,-u))])
        a.add(grid(R),p['frame'],.75)
    a.add(box(.62,1.0,.08,.02),p['trim'],.7,0,T(0,yo(p['ck']),-.12))
    out(p['id']+'_body0',a,1.2)
    # --- Rumpf 1/2
    for tier in (1,2):
        a=A();N=44;R=[]
        for i in range(N+1):
            t=i/N;cz,rx,rz,w=prof(t);R.append(ringpts(yo(t),cz,rx,rz,w,n))
        def col(c,nr,tier=tier):
            t=c.y/L+.52;cz,rx,rz,_=prof(min(1,max(0,t)));h=(c.z-cz)/max(rz,.01)
            seed=noise.cell(Vector((c.x*1.3+9,c.y*1.1,c.z*1.4+3)))
            if tier==1:
                if (int((t+.02)*11)*7+int((h+1)*2)*5+(c.x>0)*3)%5==0: return (p['frame'],.8,0)
                return (p['sec'],.7,0)
            if t>.93 : return (p['trim'],.3,0) if p['id']!='p1' else (p['mt'],.3,1)
            if -.12<h<.1: return (p['trim'],.35,0)
            if h<=-.12: return (p['main'],.32,0) if p['id']!='p4' else (p['mt'],.3,1)
            if p['id']=='p1' and .78<t: return (p['mt'],.32,1)
            return (p['sec'],.32,0) if p['id'] in('p2',) else (p['main'],.32,0)
        a.add(grid(R),col)
        # Nietenreihen/Spanten
        for t in ((.3,.8) if tier==1 else (.22,.36,.8,.9)):
            cz,rx,rz,w=prof(t);rr=[ringpts(yo(t)+d,cz,rx*s,rz*s,w,n) for d,s in ((-.05,.98),(-.035,1.03),(.035,1.03),(.05,.98))]
            a.add(grid(rr,True,False),p['trim'] if tier==1 else p['mt'],.4,0 if tier==1 else 1)
        cz,rx,rz,w=prof(p['ck'])
        # Cockpitrand
        a.add(torus(.42,.09,28,8),p['trim'],.6,0,T(0,yo(p['ck']),cz+rz*.93)@S(1,1.55,1))
        a.add(cyl(.4,.06,24),'#1c1612',.9,0,T(0,yo(p['ck']),cz+rz*.96)@S(1,1.55,1))
        if tier==2:
            for sx in (-1,1):
                for i in range(3): a.add(cyl(.06,.42,10,b=.01),p['mt'],.25,1,T(sx*prof(.84)[1]*.98,yo(.8+.04*i),-.12)@RY(sx*1.9)@RX(.4))
                if p['id'] in('p2','p4'):
                    for i in range(6 if p['id']=='p2' else 3):
                        t=.3+i*.05;cz2,rx2,rz2,_=prof(t);a.add(uvs(.085,12,8),'#0e1a26',.08,0,T(sx*rx2*.93,yo(t),cz2+rz2*.38)@S(.45,1,1.2))
        out(f"{p['id']}_body{tier}",a,1.6)
    # Scheibe (Glas)
    cz,rx,rz,w=prof(p['ck']);a=A()
    R=[[(.40*math.cos(u)*s,yo(p['ck'])+.52+d,cz+rz*.9+.5*math.sin(u)*s) for u in [i/12*pi for i in range(13)]] for d,s in ((.12,1),(-.05,.96),(-.2,.86))]
    a.add(grid(R,False,False),'#cfe8f2',.05);out(p['id']+'_glass',a,.1,4)
    # Flügel
    ro,ti,sw,sp,dih,th=p['wing']
    a=A();a.add(wing(ro*.62,ro*.55,0,sp*.34,.05,th*.6,0,4,round_tip=False),p['frame'],.8)
    for i in range(3): a.add(box(.06,ro*.6,.12,.01),p['trim'],.7,0,T(.5+i*sp*.13,0,.06))
    out(p['id']+'_wing0',a,.8)
    a=A();a.add(wing(ro*.8,ti*.85,sw*.7,sp*.72,dih*.7,th,0,10),lambda c,nr:(p['sec'],.7,0) if int((c.x-.3)/.62)%2 else (p['frame'],.75,0))
    if p['bi']:
        for y in (-.35,.3): a.add(*(lambda t:(t[0],p['trim'],.7,0,t[1]))(tube((sp*.45,y,.1),(.35,y*.6,-.4),.035)))
    out(p['id']+'_wing1',a,1.2)
    a=A()
    def wc(c,nr):
        u=(c.x-.3)/sp
        if u>.86: return (p['trim'],.32,0)
        if .6<u<.68: return (p['sec'] if p['id'] in('p1','p3','p4') else p['trim'],.32,0)
        if p['id']=='p4' and nr.z<0: return (p['mt'],.3,1)
        return (p['main'],.32,0)
    W=wing(ro,ti,sw,sp,dih,th,0,18);a.add(W,wc)
    if p['bi']:
        a.add(wing(ro*.85,ti*.85,sw,sp*.9,dih,th,0,14),wc,mat=T(0,.25,1.25))
        for x in (1.3,sp*.72):
            for y in (-.4,.45): a.add(*(lambda t:(t[0],p['frame'],.6,0,t[1]))(tube((x,y,dih*x/sp+.06),(x,y+.25,dih*x/sp+1.25),.045)))
        for s in ((1.3,sp*.72),(sp*.72,1.3)): a.add(*(lambda t:(t[0],p['mt'],.3,1,t[1]))(tube((s[0],.1,dih*s[0]/sp+.06),(s[1],.3,dih*s[1]/sp+1.25),.014,5)))
        a.add(*(lambda t:(t[0],p['frame'],.6,0,t[1]))(tube((.35,.3,.4),(.55,.35,1.28),.045)))
    else: a.add(wing(ti*.75,ti*.35,-.35 if p['id']!='p3' else 0,.85,.0,th*.8,0,6,x0=0),p['trim'],.32,0,T(.3+sp*.985,sw,dih-.02)@RY(-1.25))
    for u in (.3,.62): a.add(box(.05,ti*.55,.05,.012),p['mt'],.3,1,T(.3+sp*u,sw*u-(ro+(ti-ro)*u)*.36,dih*u+.07))
    out(p['id']+'_wing2',a,1.6)
    # Leitwerk
    for tier in (0,1):
        a=A();cz=prof(.05)[0];k0=.55 if tier==0 else 1;m=(lambda c,nr:(p['frame'],.8,0)) if tier==0 else (lambda c,nr:(p['trim'],.32,0) if abs(c.x)>1.25 or c.z>1.35 else (p['main'],.32,0))
        for sx in (1,-1):
            bm=wing(1.05*k0,.6*k0,-.35 if p['id']!='p1' else -.05,1.6*k0,.08,.1,0,8,x0=.05)
            a.add(bm,m,mat=T(0,yo(.07),cz+.05)@S(sx,1,1))
        a.add(wing(1.25*k0,.6*k0,-.7 if p['id']!='p1' else -.2,1.55*k0,0,.1,0,8,x0=.05),m,mat=T(0,yo(.08),cz+.05)@RY(-pi/2))
        # nach Spiegelung Normalen richten
        for i,f in enumerate(a.F): pass
        out(f"{p['id']}_tail{tier}",a,1.2)
    # Motor
    ny=yo(1);cz=prof(.97)[0];r=prof(.93)[1]
    if p['id']=='p4': ny-=.0
    a=A();a.add(cyl(.12,.3,14,b=.02),p['mt'],.35,1,T(0,ny+.1,cz)@RX(pi/2));out(p['id']+'_mot1',a,.6)
    a=A()
    if p['id'] in('p1','p3'):
        a.add(cyl(r*1.02,.34,28,b=.07),p['trim'] if p['id']=='p3' else p['mt'],.3,0 if p['id']=='p3' else 1,T(0,ny-.1,cz)@RX(pi/2))
        for i in range(7): 
            an=i/7*2*pi;a.add(cyl(.1,.4,10,b=.02),'#3a3632',.45,1,T(math.cos(an)*r*.8,ny+.02,cz+math.sin(an)*r*.8)@RY(-an+pi/2))
    else: a.add(cyl(.2,.4,18,b=.03),p['mt'],.25,1,T(0,ny+.05,cz)@RX(pi/2))
    out(p['id']+'_mot2',a,.8)
    for tier,(Rp,nb) in ((1,(1.0,2)),(2,(1.35,3 if p['id']!='p1' else 4))):
        a=A()
        for i in range(nb):
            ring=[]
            for j in range(9):
                t=j/8;w=.09+.1*math.sin(min(1,t*1.15)*pi*.8);tw=1.0-.75*t;x=.06+Rp*t
                if t>.9:w*=.6
                ring.append([(x,(yy*math.sin(tw)+zz*math.cos(tw)),(yy*math.cos(tw)-zz*math.sin(tw))) for yy,zz in ((-w,0),(0,.022),(w,0),(0,-.022))])
            a.add(grid(ring),(lambda c,nr:('#f2c230',.4,0) if (c.x*c.x+c.z*c.z)**.5>Rp*.88 else (('#7a4e2a',.45,0) if tier==1 else ('#26282c',.3,0))),mat=RY(i/nb*2*pi))
        R=[[(rr*math.cos(u),y,rr*math.sin(u)) for u in [q/18*2*pi for q in range(18)]] for y,rr in ((-.1,.2*tier**.4),(.05,.21*tier**.4),(.2,.17*tier**.4),(.32,.1*tier**.4),(.38,.02))]
        a.add(grid(R),p['trim'] if tier==2 else p['mt'],.25,0 if tier==2 else 1)
        out(f"{p['id']}_prop{tier}",a,.6)
    # Düse unterm Flügel
    a=A();P=[(-1.0,.2),(-.9,.26),(-.4,.38),(.3,.44),(.72,.42),(.86,.37),(.84,.32),(.5,.3)]
    a.add(grid([[(rr*math.cos(u),y,rr*math.sin(u)) for u in [q/26*2*pi for q in range(26)]] for y,rr in P],True,False),lambda c,nr:(p['trim'],.3,0) if c.y>.55 else (p['mt'],.28,1) if c.y<-.5 else (p['main'],.3,0))
    a.add(cyl(.3,.04,24),'#15171b',.4,1,T(0,.45,0)@RX(pi/2))
    for i in range(12): a.add(box(.2,.05,.05,.008),'#9aa4ae',.3,1,RY(i/12*2*pi)@T(.19,.52,0)@RX(.6))
    a.add(cyl(.1,.22,14,.02),'#e8e8e8',.3,0,T(0,.6,0)@RX(-pi/2));a.add(cyl(.19,.1,20),'#241b16',.6,1,T(0,-.96,0)@RX(pi/2))
    a.add(box(.1,.8,.34,.03),p['main'],.35,0,T(0,-.1,.5));out(p['id']+'_jet',a,.8)
    # Tank
    a=A();a.add(uvs(.3,22,12),lambda c,nr:(p['trim'],.3,0) if abs(c.y)<.12 else (p['mt'],.28,1),mat=S(1,3.1,1));a.add(box(.08,.6,.3,.02),p['mt'],.4,1,T(0,0,.35));out(p['id']+'_tank',a,.8)
    # Fahrwerk
    a=A()
    for sx in (-1,1):
        a.add(*(lambda t:(t[0],p['mt'],.35,1,t[1]))(tube((sx*.25,.55,-.35),(sx*.85,.75,-1.12),.05)));a.add(torus(.24,.11,24,10),'#1b1a19',.85,0,T(sx*.93,.75,-1.12)@RY(pi/2));a.add(cyl(.16,.12,16,b=.02),p['trim'],.4,0,T(sx*.93,.75,-1.12)@RY(pi/2))
    a.add(torus(.1,.05,14,8),'#1b1a19',.85,0,T(0,yo(.06),-.32)@RY(pi/2));out(p['id']+'_gear',a,.8)
    p['info']=dict(L=L,ny=round(ny,3),nz=round(cz,3),ck=[round(yo(p['ck']),3),round(prof(p['ck'])[0]+prof(p['ck'])[2],3)],sp=sp,sw=sw,dih=dih,wz=round(-.25 if p['id']=='p1' else -.18 if p['id']!='p4' else -.1,3),nozzle=round(yo(0),3),r=round(prof(.5)[1],3))
for p in PL: plane(p)
# Pilot (eigene Figur: Lederhaube, Brille)
a=A();a.add(uvs(.3,22,16),'#e0a47c',.6,0,T(0,0,.32)@S(.92,.95,1.05))
def cap(c,nr): return ('#6b3f22',.55,0)
bm=uvs(.325,22,16);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,.08,0),plane_no=(0,1,-.45),clear_outer=True);a.add(bm,cap,mat=T(0,-.01,.33)@S(.95,1,1.06))
for sx in (-1,1):
    a.add(torus(.1,.035,20,8),'#d8a63a',.25,1,T(sx*.115,.27,.38)@RX(pi/2)@RY(0));a.add(cyl(.1,.04,18),'#7fd0ea',.05,0,T(sx*.115,.275,.38)@RX(pi/2));a.add(uvs(.09,12,8),'#54301a',.6,0,T(sx*.3,-.02,.28))
a.add(uvs(.06,12,8),'#d8916a',.6,0,T(0,.31,.27));a.add(torus(.33,.03,28,8),'#2c2018',.6,0,T(0,0,.4)@RX(.05))
a.add(box(.16,.02,.035,.01),'#7a2f28',.6,0,T(0,.27,.16));a.add(torus(.2,.09,22,10),'#e8b32c',.8,0,T(0,0,.03));a.add(uvs(.34,18,10),'#7d4c28',.7,0,T(0,-.02,-.22)@S(1.1,.8,.8));out('pilot',a,.6)

# ================= WELT-OBJEKTE =================
def blobtree(name,h,rad,cols,seed,n=6,tall=1):
    random.seed(seed);a=A();R=[]
    for i in range(6):
        t=i/5;R.append([((.32-.18*t)*rad*.35*math.cos(u)*(1.7-t*.7 if i==0 else 1),(.32-.18*t)*rad*.35*math.sin(u)*(1.7 if i==0 else 1),t*h*.55) for u in [q/9*2*pi for q in range(9)]])
    a.add(grid(R),'#5b4330',.95)
    c0=[lin(c) for c in cols]
    def leaf(c,nr):
        k=min(1,max(0,.5+.35*nr.z+noise.noise(c*1.3)*.5));k=round(k*7)/7;return (tuple(x+(y-x)*k for x,y in zip(c0[0],c0[1])),.9,0)
    def leafw(c,nr): return leaf(c,nr)
    for i in range(n):
        an=i*2.4;rr=rad*(.55 if i else 0);z=h*(.62+.3*(i/n))*1.0;s=rad*(.78-.28*i/n)
        bm=ico(s,3);disp(bm,s*.42,2.2/s,seed+i*3.3)
        o=len(a.F);bm2=bm;bmesh.ops.transform(bm2,matrix=T(math.cos(an)*rr,math.sin(an)*rr,z)@S(1,1,.85*tall),verts=bm2.verts);bm2.normal_update()
        bm2.verts.index_update();k=len(a.V);a.V+=[v.co.copy() for v in bm2.verts]
        for f in bm2.faces:
            a.F.append([v.index+k for v in f.verts]);a.M.append(leaf(f.calc_center_median(),f.normal))
    out(name,a,rad*1.1,20,70,.22)
blobtree('baum1',9,3.6,('#2f5a1e','#8fae3a'),2,5)
blobtree('baum2',12,2.6,('#2a5222','#6f9a34'),9,4,1.35)
blobtree('baum3',8,3.4,('#8a4a16','#e0a02e'),5,5)
def pine(name,snow):
    a=A();a.add(cyl(.35,3,9,.25),'#4a3524',.95,0,T(0,0,1.2));random.seed(4)
    for i in range(6):
        t=i/5;r=3.1*(1-t)**.85+.45;z=2+t*8.2;m=22;R=[]
        for rr,dz in ((1,-.55),(.62,.35),(.12,2.1)):
            R.append([(math.cos(q/m*2*pi+i)*r*rr*(1+(.16 if q%2 else -.12)*(rr>.5)+random.uniform(-.06,.06)),math.sin(q/m*2*pi+i)*r*rr*(1+(.16 if q%2 else -.12)*(rr>.5)),z+dz+(.0 if q%2 else .22)*(rr>.5)) for q in range(m)])
        a.add(grid(R,True,True),lambda c,nr:(('#eef4fb',.7,0) if snow and nr.z>.3 and noise.noise(c*1.1)>-.22 else (('#1f3d2b' if snow else '#2c5230'),.9,0)))
    out(name,a,2.6,20,50,.2)
pine('tanne',False);pine('tanneS',True)
def gable(w,d,h,rh,ov,wall,roof,trim,rough=.85,th=.25):
    a=A();bm=bmesh.new();v=[bm.verts.new(p) for p in ((-w/2,-d/2,0),(w/2,-d/2,0),(w/2,-d/2,h),(0,-d/2,h+rh),(-w/2,-d/2,h))];f=bm.faces.new(v);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,d,0),verts=[x for x in r['geom'] if isinstance(x,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=4,use_grid_fill=True);bm.normal_update();a.add(bm,wall,rough)
    sl=math.atan2(rh,w/2);ln_=math.hypot(rh,w/2)+ov
    for sx in (-1,1):
        a.add(box(ln_,d+ov*2,th,.05,1,5),roof,.8,0,T(sx*(w/4+ov*.35*math.cos(sl)),0,h+rh/2-ov*.5*math.sin(sl)+th*.55)@RY(sx*sl))
    return a
def planks(c1,c2,w=.6,ax='x'):
    L1,L2=lin(c1),lin(c2)
    def f(c,nr):
        u=c.x if abs(nr.y)>.5 else c.y;k=noise.cell(Vector((math.floor(u/w)*3.7,1,2)));k=abs(k)%1;return (tuple(x+(y-x)*k for x,y in zip(L1,L2)),.85,0)
    return f
a=gable(11,17,6.5,4.5,.9,planks('#8c2a1d','#a63a28',1.2),planks('#4a4642','#5c5650',1.5),'#eee')
for sy in (-1,1):
    a.add(box(4.6,.2,4.6,.03),'#6b1f16',.85,0,T(0,sy*8.55,2.3))
    for r in (.78,-.78): a.add(box(.3,.26,6.1,.02),'#efe7d6',.8,0,T(0,sy*8.62,2.3)@RY(r))
    for x in (-2.3,2.3): a.add(box(.34,.28,4.8,.02),'#efe7d6',.8,0,T(x,sy*8.62,2.35))
    a.add(box(5,.28,.34,.02),'#efe7d6',.8,0,T(0,sy*8.62,4.7));a.add(box(1.7,.24,1.7,.02),'#efe7d6',.8,0,T(0,sy*8.55,7.6));a.add(box(1.2,.3,1.2,.02),'#1d1712',.8,0,T(0,sy*8.57,7.6))
for x in (-5.5,5.5):
    for y in (-8.5,8.5): a.add(box(.36,.36,6.6,.03),'#efe7d6',.8,0,T(x,y,3.3))
out('scheune',a,4,24,40,.3,True)
a=A();a.add(cyl(2.4,13,30),lambda c,nr:('#b9c0c4',.4,1) if int(c.z*0+0)==0 else 0,.4,1,T(0,0,6.5))
for i in range(9): a.add(torus(2.42,.09,30,6),'#8d969b',.4,1,T(0,0,.8+i*1.45))
bm=uvs(2.45,30,16);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,0,-1),clear_outer=True);a.add(bm,'#c8402c',.45,0,T(0,0,13)@S(1,1,.75));a.add(cyl(.3,.6,12,b=.05),'#8d969b',.4,1,T(0,0,15))
for i in range(14): a.add(box(.7,.07,.07,.01),'#6b7378',.4,1,T(0,-2.55,.8+i*.85))
out('silo',a,3,24,40,.3,True)
def house(name,wall,roof,w=8,d=9,h=5.2,rh=3.6,snow=False,glow=False):
    a=gable(w,d,h,rh,.8,wall,(lambda c,nr:('#f2f6fb',.7,0) if snow and nr.z>.3 else roof if not callable(roof) else roof(c,nr)),'#fff')
    for sy in (-1,1):
        for x in ((-2.2,2.2) if sy<0 else (-2.2,0,2.2)):
            for z in (1.9,4.1):
                a.add(box(1.5,.18,1.5,.03),'#f4efe2',.7,0,T(x,sy*(d/2+.02),z));a.add(box(1.15,.24,1.15,.01),('#ffcf73' if glow else '#24384a'),.1,0,T(x,sy*(d/2+.03),z));a.add(box(.08,.3,1.2,.01),'#f4efe2',.7,0,T(x,sy*(d/2+.03),z))
    for sx in (-1,1):
        for y in (-2.6,0,2.6): a.add(box(.18,1.5,1.5,.03),'#f4efe2',.7,0,T(sx*(w/2+.02),y,2.6));a.add(box(.24,1.15,1.15,.01),('#ffcf73' if glow else '#24384a'),.1,0,T(sx*(w/2+.03),y,2.6))
    a.add(box(1.3,.22,2.4,.04),'#5a3620',.6,0,T(0,-d/2-.05,1.2));a.add(box(1,1,2.6,.06),'#8a5a48',.9,0,T(w*.25,d*.2,h+rh*.8));out(name,a,3,24,40,.3,True)
house('haus1','#efe3c9',planks('#a34a2e','#b75d3c',.8));house('huette',planks('#6d4527','#8a5a33',.6),'#5a3b24',8,9,3.6,4,True,True)
a=A();R=[[(r*math.cos(u),r*math.sin(u),z) for u in [q/12*2*pi for q in range(12)]] for z,r in ((0,3.4),(2,3.1),(6,2.5),(11,2.05),(13,1.95))]
a.add(grid(R),lambda c,nr:('#8f8577',.95,0) if c.z<2 else ('#efe8d8',.85,0));R=[[(r*math.cos(u),r*math.sin(u),z) for u in [q/12*2*pi for q in range(12)]] for z,r in ((12.9,2.5),(13.4,2.45),(15,1.5),(16,.3))]
a.add(grid(R),'#5a3b2a',.8);a.add(cyl(.28,2.2,12),'#3a2a1e',.6,0,T(0,2.4,13.2)@RX(pi/2));a.add(box(1.4,.3,2.6,.05),'#6b3f22',.8,0,T(0,-3.2,1.3));out('muehle',a,3,24,30,.35,True)
a=A();a.add(cyl(.5,.5,14,b=.06),'#6b3f22',.7,0,RX(pi/2))
for i in range(4):
    m=RY(i*pi/2);a.add(box(.24,.2,8.4,.03),'#7a5232',.8,0,m@T(0,0,4.2));
    for j in range(11): a.add(box(1.7,.08,.12,.01),'#8a6240',.8,0,m@T(.75,0,1.6+j*.64))
    a.add(box(.1,.1,6.6,.01),'#8a6240',.8,0,m@T(1.55,0,4.8));a.add(box(1.45,.03,6.2,.0,1,3),'#f1e6cd',.85,0,m@T(.8,-.04,4.75))
out('fluegelrad',a,.8,16)
a=A();a.add(cyl(1.25,1.9,26,b=.1),(lambda c,nr:('#d9b04c',.95,0) if abs(nr.x)<.8 else ('#b98a30',.95,0)),mat=T(0,0,1.2)@RY(pi/2))
for x in (-.5,.5): a.add(torus(1.26,.03,26,6),'#8a6a2c',.9,0,T(x,0,1.2)@RY(pi/2))
out('ballen',a,1.5,18,40,.3,True)
# Heißluftballon
def balloon(name,cs):
    a=A();n=32;P=[(0,.55),(.6,.95),(1.8,2.1),(3.2,3.3),(4.8,4.15),(6.4,4.35),(7.9,3.85),(9.1,2.7),(9.8,1.3),(10,.05)];R=[]
    fine=[]
    for (z1,r1),(z2,r2) in zip(P,P[1:]):
        for k in (0,.5): fine.append((z1+(z2-z1)*k,r1+(r2-r1)*k))
    fine.append(P[-1])
    for z,r in fine: R.append([(r*(1+.035*(1 if q%4 in(1,2,3) else -1))*math.cos(q/n*2*pi),r*(1+.035*(1 if q%4 in(1,2,3) else -1))*math.sin(q/n*2*pi),z+2.6) for q in range(n)])
    a.add(grid(R,True,False),lambda c,nr:(cs[int((math.atan2(c.y,c.x)/(2*pi)+1)*8+1e-3)%len(cs)] if not 6.6<c.z-0<7.6 else cs[-1],.55,0))
    a.add(box(1.5,1.5,1.1,.12,2,2),planks('#8a5c30','#a8743e',.2),.9);a.add(box(1.7,1.7,.16,.06),'#4a2f1c',.7,0,T(0,0,.55))
    for x in (-.65,.65):
        for y in (-.65,.65): a.add(*(lambda t:(t[0],'#3a3028',.8,0,t[1]))(tube((x,y,.5),(x*.75,y*.75,2.7),.03,5)))
    out(name,a,3,20,40,.45)
balloon('ballon1',('#e2432f','#f6e9cf','#f2b52c'));balloon('ballon2',('#2a6fd0','#f6f1e4','#1fa08a'))
# Wolke
def cloud(name,seed,n):
    random.seed(seed);bm=bmesh.new();a=A()
    for i in range(n):
        x=(i/(n-1)-.5)*20+random.uniform(-1,1);s=random.uniform(2.4,3.6)*(1.35-abs(x)/14);b=ico(s,3);disp(b,s*.35,1.6/s,seed+i);bmesh.ops.transform(b,matrix=T(x,random.uniform(-2.5,2.5),s*.55)@S(1,1,.8),verts=b.verts)
        for v in b.verts:
            if v.co.z<0: v.co.z*=.25
        a.add(b,'#ffffff',1)
    out(name,a,4.5,16,80,.55)
cloud('wolke1',3,6);cloud('wolke2',8,4)
# Münze, Kanister, Tor, Schleuder, Rampe
a=A();a.add(cyl(.95,.24,28,b=.07),'#ffc21a',.22,1);a.add(torus(.74,.06,28,8),'#ffd95a',.2,1,T(0,0,.12));a.add(torus(.74,.06,28,8),'#ffd95a',.2,1,T(0,0,-.12))
for z in (.13,-.13):
    R=[(math.cos(pi/2+q*pi/5)*(.5 if q%2==0 else .22),math.sin(pi/2+q*pi/5)*(.5 if q%2==0 else .22)) for q in range(10)];a.add(grid([[(x,y,z-.05) for x,y in R],[(x,y,z+.05) for x,y in R]]),'#ffe27a',.2,1)
b=A();b.merge(a,RX(pi/2));out('muenze',b,.5,14)
a=A();a.add(box(1.3,.6,1.6,.14,3),'#d8342a',.35);a.add(box(.9,.64,.1,.03),'#f6f1e4',.4,0,RY(.8));a.add(box(.9,.64,.1,.03),'#f6f1e4',.4,0,RY(-.8));a.add(box(.7,.16,.14,.04),'#a8231b',.4,0,T(-.1,0,1.02));a.add(box(.14,.16,.3,.03),'#a8231b',.4,0,T(-.38,0,.88));a.add(box(.14,.16,.3,.03),'#a8231b',.4,0,T(.18,0,.88));a.add(cyl(.12,.5,12,b=.03),'#f2c230',.4,0,T(.5,0,.98)@RY(.5));out('kanister',a,.8)
a=A()
for sx in (-1,1):
    for i in range(9): a.add(box(2.6,2.6,3,.18),'#e2432f' if i%2 else '#f7f2e6',.45,0,T(sx*16,0,1.5+i*3))
    a.add(uvs(1.7,20,12),'#f2b52c',.25,1,T(sx*16,0,28.4))
R=[]
for i in range(29):
    u=i/28*pi;R.append([(math.cos(u)*r_,y,24+math.sin(u)*r_*.42) for r_,y in ((14.5,-1.1),(17.3,-1.1),(17.3,1.1),(14.5,1.1))])
bm=grid(R);a.add(bm,lambda c,nr:('#1c1c1e',.5,0) if (int(math.atan2((c.z-24)/.42,c.x)/pi*14)+(math.hypot(c.x,(c.z-24)/.42)>15.9))%2 else ('#f7f2e6',.5,0));out('ziel',a,4,20,40,.4)
def sling():
    a=A()
    for sx in (-1,1):
        R=[]
        for i in range(12):
            t=i/11;x=sx*(5.1+1.1*t**1.4);z=-3+10.5*t;r=.62-.26*t;R.append([(x+r*math.cos(u)*(1+.08*math.sin(u*3+i)),r*math.sin(u),z) for u in [q/14*2*pi for q in range(14)]])
        a.add(grid(R),lambda c,nr:('#7a4e2a',.7,0) if noise.noise(c*.9)>-.1 else ('#8d5f36',.7,0))
        for z in (4.9,5.3,5.7,6.1): a.add(torus(.48,.11,20,8),'#d8342a',.6,0,T(sx*(5.1+1.1*((z+3)/10.5)**1.4),0,z)@RY(sx*.12))
        a.add(uvs(.55,16,10),'#f2b52c',.25,1,T(sx*6.2,0,7.6));a.add(cyl(.62,17,14,.8),'#6a4224',.8,0,T(sx*5.1,0,-11))
    return a
out('schleuder',sling(),2.5,20)
a=A()
for i in range(13): a.add(box(9,1.7,.34,.05),planks('#9a6b3e','#b98650',9) if i%2 else '#a5743f',.85,0,T(0,-1-i*1.75,-.2))
for x in (-4.1,4.1):
    a.add(box(.5,23.5,.5,.06),'#6a4526',.85,0,T(x,-11.5,-.6))
    for i in range(5):
        a.add(box(.55,.55,16,.05),'#7a5230',.85,0,T(x,-1.4-i*5,-8.6));
        if i<4:
            a.add(*(lambda t:(t[0],'#6a4526',.85,0,t[1]))(tube((x,-1.4-i*5,-1.5),(x,-6.4-i*5,-8),.16)))
for i in range(5): a.add(*(lambda t:(t[0],'#6a4526',.85,0,t[1]))(tube((-4.1,-1.4-i*5,-8),(4.1,-1.4-i*5,-1.5),.16)))
for sx in (-1,1):
    a.add(box(.34,23.5,.3,.06),'#efe7d6',.7,0,T(sx*4.3,-11.5,.1))
out('rampe',a,4,20)
# Gerade Startbahn (22 m) und Sprungrampe (18 m, steigt 4,8 m)
def stelzen(a,y0,y1,h,n):
    for x in (-4.1,4.1):
        for i in range(n):
            y=y0+(y1-y0)*i/(n-1);t=h(y);a.add(box(.5,.5,16.2+t,.05),'#7a5230',.85,0,T(x,y,-8.5+t/2))
            if i<n-1:
                y2=y0+(y1-y0)*(i+1)/(n-1);a.add(*(lambda q:(q[0],'#6a4526',.85,0,q[1]))(tube((x,y,-1.4+t),(x,y2,-8),.15)))
    for i in range(n):
        y=y0+(y1-y0)*i/(n-1);t=h(y);a.add(*(lambda q:(q[0],'#6a4526',.85,0,q[1]))(tube((-4.1,y,-8),(4.1,y,-1.4+t),.15)))
a=A()
for i in range(12): a.add(box(9,1.76,.34,.05),planks('#9a6b3e','#b98650',9) if i%2 else '#a5743f',.85,0,T(0,.92+i*1.834,-.2))
for sx in (-1,1):
    a.add(box(.5,22,.5,.06),'#6a4526',.85,0,T(sx*4.1,11,-.6));a.add(box(.34,22,.3,.06),'#efe7d6',.7,0,T(sx*4.3,11,.1))
for i in range(5): a.add(box(.32,2.2,.03),'#f6f1e4',.7,0,T(0,2.4+i*4.3,-.01))
stelzen(a,1.5,20.5,lambda y:0,5);out('bahn',a,4,18)
a=A();H=lambda y:4.8*(y/18)**2
for i in range(18):
    y=.5+i;an=math.atan(9.6*y/324);a.add(box(9,1.06,.34,.05),('#d8342a' if (i//2)%2 else '#f6f1e4') if i>9 else (planks('#9a6b3e','#b98650',9) if i%2 else '#a5743f'),.7,0,T(0,y,H(y)-.2)@RX(an))
    for sx in (-1,1): a.add(box(.34,1.1,.3,.04),'#efe7d6',.7,0,T(sx*4.3,y,H(y)+.1)@RX(an));a.add(box(.5,1.1,.5,.04),'#6a4526',.85,0,T(sx*4.1,y,H(y)-.6)@RX(an))
stelzen(a,1.5,17.4,H,5);out('sprung',a,4,18)
# --- Stadt
a=A()
for i in range(16):
    z=i*4
    for x in (-1,1):
        for y in (-1,1): a.add(box(.24,.24,4,.0),'#f0a81c',.5,0,T(x,y,z+2))
    for k in range(4): 
        m=RZ(k*pi/2);a.add(*(lambda t:(t[0],'#e09612',.5,0,m@t[1]))(tube((-1,-1,z),(1,-1,z+4),.08,4)))
for i in range(13):
    x=-10+i*3.2;a.add(*(lambda t:(t[0],'#f0a81c',.5,0,t[1]))(tube((x,-.7,64),(x+1.6,0,66),.07,4)));a.add(*(lambda t:(t[0],'#f0a81c',.5,0,t[1]))(tube((x+1.6,0,66),(x+3.2,.7,64),.07,4)))
for y in (-.7,.7): a.add(box(42,.2,.2),'#f0a81c',.5,0,T(11,y,64))
a.add(box(42,.2,.2),'#f0a81c',.5,0,T(11,0,66));a.add(box(4,2.4,3,.1),'#8c8c8c',.9,0,T(-9,0,62.6));a.add(box(2.2,2.2,2.6,.1),'#f7f2e6',.5,0,T(1.6,-1.2,62));a.add(box(.12,.12,22),'#222',.6,0,T(26,0,53));a.add(box(3,2,1.2,.1),'#c8402c',.7,0,T(26,0,41.5))
out('kran',a,2,12)
a=A();a.add(cyl(3,4.6,20,b=.08),planks('#7a4a2c','#8d5a38',.5),mat=T(0,0,8.3));a.add(cyl(3.3,2,20,.2),'#5c6670',.6,1,T(0,0,11.6))
for x in (-1.9,1.9):
    for y in (-1.9,1.9): a.add(box(.3,.3,6),'#4c4f54',.5,1,T(x,y,3))
for z in (7,8.4,9.8): a.add(torus(3.03,.07,20,6),'#3e4246',.5,1,T(0,0,z))
out('wasserturm',a,3,18,40,.35,True)
a=A();a.add(box(3,2.2,1.8,.1),'#aeb4b8',.5,1,T(0,0,.9));a.add(cyl(.7,.2,18),'#33373b',.6,0,T(-.6,0,1.85));a.add(cyl(.7,.2,18),'#33373b',.6,0,T(.8,0,1.85));out('klima',a,1.5,14,40,.3,True)
# --- Kinderzimmer (Riesen-Spielzeug)
FC=['#e2432f','#2a6fd0','#f5b81f','#2f9e5b','#8a4fc0','#f07a28']
def glyph(ch):
    G={'A':[(-.3,-.4,-.05,.4),(.3,-.4,.05,.4),(-.18,-.08,.18,-.08)],'B':[(-.24,-.4,-.24,.4),(-.24,.4,.2,.3),(.2,.3,.2,.08),(-.24,.02,.24,-.05),(.24,-.05,.24,-.32),(-.24,-.4,.2,-.36)],'Z':[(-.28,.36,.28,.36),(.28,.36,-.28,-.36),(-.28,-.36,.28,-.36)],'U':[(-.26,.4,-.26,-.3),(-.26,-.33,.26,-.33),(.26,-.3,.26,.4)]};return G[ch]
def klotz(name,ch,c1,c2):
    a=A();a.add(box(10,10,10,.7,3),'#e8c795',.55)
    for k in range(6):
        m=[Matrix(),RZ(pi/2),RZ(pi),RZ(-pi/2),RX(pi/2),RX(-pi/2)][k]
        a.add(box(8.2,.3,8.2,.12),c1,.4,0,m@T(0,-5,0));a.add(box(7.0,.4,7.0,.12),'#fbf4e3',.5,0,m@T(0,-5.02,0))
        for x1,z1,x2,z2 in glyph(ch):
            d=math.hypot(x2-x1,z2-z1);a.add(box(d*7+1,.5,1.1,.2),c2,.4,0,m@T((x1+x2)*3.5,-5.12,(z1+z2)*3.5)@RY(-math.atan2(z2-z1,x2-x1)))
    b=A();b.merge(a,T(0,0,5));out(name,b,5,20,40,.35,True)
klotz('klotzA','A',FC[0],FC[1]);klotz('klotzB','B',FC[1],FC[0]);klotz('klotzZ','Z',FC[3],FC[5]);klotz('klotzU','U',FC[4],FC[2])
def stift(name,c):
    a=A();R=[[(r*math.cos(u),r*math.sin(u),z) for u in [q/6*2*pi for q in range(6)]] for z,r in ((0,2),(12,2),(24,2),(34,2),(39,.72))];a.add(grid(R),lambda q,nr:(c,.35,0) if q.z<34.2 else ('#e8c08a',.8,0))
    a.add(cyl(.72,2,12,.08),'#26262a',.5,0,T(0,0,40));a.add(cyl(2.12,2.6,20,b=.1),'#d8d8d8',.25,1,T(0,0,1.6));a.add(cyl(2.05,2,20,b=.4),'#e98a8a',.8,0,T(0,0,-.2));b=A();b.merge(a,T(0,0,1));out(name,b,4,18,35,.4,True)
stift('stift1',FC[0]);stift('stift2',FC[3]);stift('stift3',FC[2])
a=A();z=0;random.seed(5)
for i in range(5):
    h=random.uniform(2.4,4);w=random.uniform(17,21);d=random.uniform(13,15);r=random.uniform(-.25,.25);m=T(random.uniform(-1,1),0,z+h/2)@RZ(r)
    a.add(box(w,d,h*.78,.1),'#f3ead2',.9,0,m)
    for s in (-1,1): a.add(box(w+.8,d+.6,h*.12,.12),FC[i],.5,0,m@T(0,0,s*h*.44))
    a.add(box(.5,d+.6,h,.2),FC[i],.5,0,m@T(-w/2-.3,0,0));z+=h
out('buecher',a,5,20,40,.35,True)
a=A();a.add(uvs(7,36,22),lambda c,nr:(FC[int((math.atan2(c.y,c.x)/(2*pi)+1)*6+1e-3)%6] if abs(c.z)<6.3 else '#fbf4e3',.3,0),mat=T(0,0,7));out('ball',a,6,20,60,.4,True)
def planet(name,c,ring):
    a=A();c1,c2=lin(c[0]),lin(c[1]);a.add(uvs(6,34,22),lambda p,nr:(tuple(x+(y-x)*min(1,max(0,.5+.9*noise.noise(Vector((p.x*.12,p.y*.12,p.z*.7))))) for x,y in zip(c1,c2)),.5,0))
    if ring:
        R=[[(r*math.cos(u),r*math.sin(u),z) for u in [q/44*2*pi for q in range(44)]] for r,z in ((8,-.15),(10.5,-.1),(10.5,.1),(8,.15),(8,-.15))];a.add(grid(R,True,False),'#f2d9a0',.5,0,RX(.4))
    a.add(cyl(.08,60,6),'#d9d2c4',.8,0,T(0,0,35));out(name,a,4,18,60,.5)
planet('planet1',('#e07b34','#f7c98a'),False);planet('planet2',('#3b7fd0','#9fd6ea'),True);planet('planet3',('#c9483a','#f2a07a'),False)
a=A();R=[[(r*math.cos(u),r*math.sin(u),z) for u in [q/26*2*pi for q in range(26)]] for z,r in ((3,2.4),(6,4),(12,4.8),(18,4.4),(23,2.8),(27,.1))];a.add(grid(R),lambda c,nr:(FC[0],.35,0) if c.z>19 or c.z<5 else ('#f7f2e6',.35,0))
for i in range(4): a.add(box(.8,5,7,.3),FC[1],.4,0,RZ(i*pi/2)@T(0,5.4,4.4)@RX(-.35))
a.add(torus(1.8,.4,24,10),FC[2],.3,1,T(0,4.5,14.5)@RX(pi/2-.05));a.add(cyl(1.7,.4,24),'#8fd4ee',.05,0,T(0,4.5,14.5)@RX(pi/2-.05));a.add(cyl(2.6,2.4,20,1.8),'#4a4d52',.4,1,T(0,0,2));out('rakete',a,5,20,40,.35,True)
# --- Fels
a=A();b=ico(1,3);disp(b,.55,1.3,4);a.add(b,lambda c,nr:('#f2f6fb',.7,0) if nr.z>.55 else ('#66707c',.95,0));out('felsS',a,1,18,28,.4)
a=A();b=ico(1,3);disp(b,.5,1.2,7);a.add(b,'#8d857a',.95);out('fels',a,1,18,28,.4)
a=A()
for i in range(8):
    z=i*3
    r=1.6*(1-i/9)
    for k in range(4): m=RZ(k*pi/2);a.add(*(lambda t:(t[0],'#d8342a' if i%2 else '#f3f3f3',.5,0,m@t[1]))(tube((-r,-r,z),(-r*.88,-r*.88,z+3),.14,5)));a.add(*(lambda t:(t[0],'#d8342a' if i%2 else '#f3f3f3',.5,0,m@t[1]))(tube((-r,-r,z),(r*.88,-r*.88,z+3),.08,4)))
a.add(uvs(.4,12,8),'#ff4030',.3,0,T(0,0,24.4));out('mast',a,2,12)
info={p['id']:p['info'] for p in PL}
open('/home/claude/flug/out/modelle.js','w').write('window.MODELLE='+json.dumps(MODELS,separators=(',',':'))+';window.FLUGINFO='+json.dumps(info)+';\n')
import os;print(os.path.getsize('/home/claude/flug/out/modelle.js')/1e6,'MB')
