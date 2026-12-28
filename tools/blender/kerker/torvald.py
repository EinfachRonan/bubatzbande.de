# TORVALD, der Schildkrötenritter: uralter Kämpfer mit eisenbeschlagenem Buckelpanzer, Runenrissen, Moos, Seil, Wappenschurz und Kriegshammer.
import os
from fein import *
from kit import _bm
from grumm import reif_,GOLD
HK=1.17
OLIV=(.115,.125,.052);HELLO=(.40,.37,.20);BRONZE=(.50,.27,.10);HANF=(.50,.36,.19);LEIN=(.56,.49,.36);PANZ=(.50,.34,.15);HOLZ=(.12,.062,.032);EISEN=(.17,.17,.185);MOOS=(.12,.19,.035);HORNK=(.17,.13,.085)
G=dict(sh=(.33,-.15,1.10),el=(.545,-.10,.85),wr=(.50,-.34,.68),ha=(.50,-.43,.635),hip=(.19,.0,.56),knee=(.225,-.075,.34),ank=(.225,.01,.11),toe=(.23,-.16,.03))
RC=Vector((0,.0,.99));AX=Vector((0,.80,.60)).normalized();GM=Matrix((Vector((1,0,0)),Vector((0,-.60,.80)),AX)).transposed().to_4x4();GM.translation=RC   # lokales y zeigt nach oben-vorn, z in den Panzer
PROF=[(.600,-.015),(.622,.02),(.606,.075),(.572,.15),(.530,.225),(.474,.30),(.402,.37),(.312,.43),(.205,.472),(.10,.494),(.0,.500)]
_P=spline(PROF,90)
def rz(z): i=int(np.argmin(np.abs(_P[:,1]-z)+(_P[:,0]<.1)*0));return float(_P[i][0])
def auf_g(a,z,h=0.):
    """Punkt und Normale auf dem Panzer; Winkel 0 = oben, z = Höhe ab Rand"""
    r=rz(z);dr=(rz(z+.02)-rz(z-.02))/.04;n=Vector((math.sin(a),math.cos(a),-dr)).normalized();p=Vector((math.sin(a)*r,math.cos(a)*r,z))+n*h;return GM@p,(GM.to_3x3()@n).normalized(),(GM.to_3x3()@Vector((math.cos(a),-math.sin(a),0))),p
def leg_g(bm,a,z,h=0.):
    """Teil (Vorderseite -y, oben +z) auf den Panzer legen, oben = zur Krone"""
    p,n,s,_=auf_g(a,z,h);y=-n;x=s*-1;zz=x.cross(y);bm.transform(Matrix.Translation(p)@Matrix((x,y,zz)).transposed().to_4x4());return bm
def paar(p,k): return (p[0]*k,p[1],p[2])
def koerper(h=.0085):
    t=Ton((-.72,-.86,-.02),(.72,.42,1.52),h);t.plus(ell((0,-.02,.88),(.33,.26,.40)),0).plus(ell((0,.0,.62),(.30,.24,.20)),.08)
    # Hals mit Ringfalten
    t.plus(seil_([(0,-.12,1.10),(0,-.26,1.20),(0,-.40,1.275),(0,-.52,1.305)],[.155,.125,.105,.10]),.07)
    HA=lambda P:np.sin(((P[...,1]+.10)*-.80+(P[...,2]-1.1)*.55)*128+1.6*np.sin(P[...,0]*17));t.drauf(lambda P:-.0065*HA(P)*((P[...,1]<-.17)&(P[...,1]>-.50)&(P[...,2]>1.04)&(np.abs(P[...,0])<.17)))
    # Kopf: Schädeldach, Schnabel, Kiefer, Wangen
    t.plus(ell((0,-.585,1.335),(.118,.150,.098)),.05).plus(ell((0,-.685,1.315),(.080,.095,.070)),.05).plus(seil_([(0,-.74,1.335),(0,-.785,1.305),(0,-.795,1.262)],[.042,.030,.010]),.03).plus(ell((0,-.615,1.255),(.098,.135,.048)),.035)
    t.beide(lambda k:seil_([(k*.045,-.755,1.375),(k*.098,-.665,1.402),(k*.112,-.545,1.395)],[.017,.031,.020]),.025).beide(lambda k:ell((k*.100,-.52,1.30),(.050,.07,.055)),.04)
    t.beide(lambda k:ell((k*.098,-.660,1.342),(.036,)*3),.014,True).beide(lambda k:ell((k*.020,-.785,1.335),(.0075,.012,.008)),.008,True)
    x,y,z=[t.P[...,i] for i in range(3)];zm=1.268+.9*np.maximum(0,np.abs(x)-.02)**2-.05*np.clip((-.70-y)*3,0,1);t.d-=(np.exp(-((z-zm)/.013)**2)*(y<-.56)*(t.d<.03)*.005).astype(np.float32);t.d=smax(t.d,-np.maximum(np.maximum(np.abs(z-zm)-.0065,-(t.d+.055)),y+.555).astype(np.float32),.008)
    for k in(1,-1):
        t.plus(seil_([(k*.24,-.08,1.08),paar(G['sh'],k),paar((.47,-.13,.99),k),paar(G['el'],k)],[.14,.135,.105,.085]),.07).plus(seil_([paar(G['el'],k),paar((.545,-.20,.78),k),paar(G['wr'],k)],[.088,.112,.078]),.035)
        t.plus(seil_([paar(G['hip'],k),paar(G['knee'],k),paar(G['ank'],k),paar((.225,-.01,.03),k)],[.175,.135,.128,.140]),.06).plus(ell((k*.228,-.055,.045),(.145,.155,.060)),.04)
        # Knie- und Ellbogenfalten
        t.drauf(lambda P,k=k:-.005*np.sin(P[...,2]*120+2*np.sin(P[...,0]*22))*np.exp(-((P[...,2]-.30)/.09)**2)*(np.abs(P[...,0]-k*.225)<.17)*(P[...,2]<.5))
        hx,hy,hz=k*G['ha'][0],G['ha'][1],G['ha'][2];t.plus(ell((hx+k*.012,hy+.012,hz+.028),(.062,.080,.052)),.04)
        for i in range(3):
            fy=hy-.052+i*.052;t.plus(seil_([(hx+k*.045,fy,hz+.045),(hx+k*.070,fy,hz-.002),(hx+k*.045,fy,hz-.050),(hx-k*.005,fy,hz-.060),(hx-k*.040,fy,hz-.040)],[.026,.027,.026,.024,.018]),.013)
        t.plus(seil_([(hx-k*.02,hy-.02,hz+.055),(hx-k*.062,hy-.055,hz+.035),(hx-k*.058,hy-.075,hz-.008)],[.027,.026,.018]),.014)
    t.minus(quader((0,0,-.05),(2,2,.1),.0),.012);t.rau(.0022,.02,6);t.rau(.003,.05,7);return t.netz(2)
def hautfarbe(c):
    x,y,z=c;n=noise.noise(Vector((x*5,y*5,z*5)));o=Vector(OLIV)*(1+.35*n);hell=0
    if z>1.04 and y<-.15: hell=max(0,min(1,(1.262-z+(.0 if y>-.52 else .012)+n*.03)*22))*(1 if y<-.5 else max(0,min(1,(1.17-(y+.26)*.6-z)*14)))*max(0,min(1,(z-1.05)*9))*max(0,min(1,(.27-abs(x))*12))
    elif abs(x)>.40: hell=max(0,min(1,(.12-abs(abs(x)-.50)-.02+n*.05)*10))*max(0,min(1,(-.22-y)*6))*.55
    o=o.lerp(Vector(HELLO),hell*.85)
    # gelbe Streifen am Kopf, wie bei alten Sumpfschildkröten
    if y<-.30 and z>1.24:
        s=math.sin((z-1.33+.12*(y+.6))*150+abs(x)*24);b=max(0,min(1,(s-.62)*5))*max(0,min(1,(abs(x)-.045)*30));o=o.lerp(Vector((.52,.40,.09)),b*.8)
    if y<-.715 and z>1.2: o=o.lerp(Vector(HORNK)*1.3,max(0,min(1,(-.715-y)*24)))
    zm=1.268+.9*max(0,abs(x)-.02)**2-.05*max(0,min(1,(-.70-y)*3))
    if y<-.555 and abs(z-zm)<.0075: o=o.lerp(Vector((.06,.02,.018)),.85)
    if z<.10: o=o.lerp(Vector((.07,.055,.03)),(.10-z)*7)
    return tuple(o)
def haut_w(F):
    seg={b:(F.bones[b][1],F.bones[b][2]) for b in F.bones}
    def w(c):
        x,y,z=c;q='.L' if x>0 else '.R';R={'pelvis':.26,'spine':.27,'chest':.26,'neck':.11,'neck2':.10,'head':.11,'uarm'+q:.11,'farm'+q:.095,'hand'+q:.07,'thigh'+q:.14,'shin'+q:.125,'foot'+q:.10};W={}
        for b,r in R.items():
            h,t=seg[b];d=t-h;k=max(0,min(1,(c-h).dot(d)/max(d.length_squared,1e-9)));W[b]=1/(max(.012,(c-h-d*k).length-r+.03)+.018)**3.4
        zm=1.268+.9*max(0,abs(x)-.02)**2-.05*max(0,min(1,(-.70-y)*3))
        if y<-.53 and z<zm and z>1.15 and abs(x)<.14: j=max(0,min(1,(-.53-y)/.06));s=sum(W.values());W={b:v*(1-j) for b,v in W.items()};W['jaw']=s*j
        return W
    return w
def platte(a0,a1,z0,z1,hoch=.034,fuge=.011,spitze=.0,n=9):
    """gewölbte Hornplatte zwischen zwei Winkeln und Höhen, mit Wachstumsringen"""
    vs=[];fs=[];m=n
    for j in range(m+1):
        for i in range(n+1):
            u,v=i/n*2-1,j/m*2-1;zz=z0+(z1-z0)*(j/m);r=max(.05,rz(zz));kn=.10*(1-v*v)*(1 if spitze>=0 else -1);f=fuge/r;a=a0+f+(a1-a0-2*f)*(i/n)+(kn*(a1-a0)*u if 0 else 0);e=max(abs(u),abs(v));rd=min(1,(1-e)/.17);h=hoch*(rd*(2-rd))*.62+hoch*.55*(1-min(1,(u*u+v*v)*.8))+.0042*math.cos(e*26)*(e<.86);p,_,_,_=auf_g(a,max(-.01,zz+(fuge if j==0 else -fuge if j==m else 0)),h-.006);vs.append(p)
    for j in range(m):
        for i in range(n): q=j*(n+1)+i;fs.append((q,q+1,q+n+2,q+n+1))
    b=_bm(vs,fs);b.normal_update()
    for f in b.faces:
        if f.normal.dot(f.calc_center_median()-(RC+AX*.12))<0: f.normal_flip()
    return b
def panzer_bau(F):
    g=lambda b:(b.transform(GM@Matrix.Rotation(math.pi,4,'Z')),b)[1]
    P=[(r,z) for r,z in _P];inn=[(max(0,r-.035-.012*(z<.12)),z-.02 if z>.4 else z) for r,z in P if r>.03];inn[0]=(P[0][0]-.03,-.012);F.add(g(lathe(P,96)),'horn','chest',tint=(.095,.062,.030),ang=60,dec=1.3);bi=g(lathe(inn[::3]+[(0,.47)],64));bmesh.ops.reverse_faces(bi,faces=bi.faces[:]);F.add(bi,'horn','chest',tint=(.16,.10,.05),dec=.35)
    # Randplatten, zwei Ringe Hauptplatten, Krone
    r=random.Random(5);T=lambda n:(PANZ[0]*n*.80,PANZ[1]*n*.92,PANZ[2]*n*.95)
    for z0,z1,n,h,o in((.085,.235,12,.040,.0),(.235,.405,8,.050,.5)):
        for i in range(n): a=(i+o)/n*math.tau;F.add(platte(a,a+math.tau/n,z0,z1,h),'horn','chest',tint=T(r.uniform(.72,1.12)),ang=70,dec=.9)
    for i in range(5): a=i/5*math.tau;F.add(platte(a,a+math.tau/5,.405,.492,.040),'horn','chest',tint=T(r.uniform(.85,1.1)),ang=70,dec=.8)
    F.add(g(lathe([(.175,.462),(.165,.500),(.13,.522),(.07,.536),(0,.540)],40)),'horn','chest',tint=T(1.05),ang=60);F.add(g(join(lathe([(.080,.52),(.080,.545),(.055,.560),(.050,.60),(0,.60)],24))),'messing','chest',tint=GOLD,ang=50)
    # eiserner Randbeschlag mit Nieten, Buckelspitzen, Messingkante
    F.add(g(lathe([(.578,-.022),(.610,-.026),(.632,-.004),(.640,.028),(.628,.070),(.606,.086),(.596,.078)],96)),'eisen','chest',tint=(.23,.235,.25),dec=1.2);F.add(g(join(lathe([(.602,.076),(.616,.080),(.616,.092),(.598,.096)],96),lathe([(.604,-.030),(.618,-.026),(.622,-.014),(.606,-.014)],96))),'messing','chest',tint=GOLD,ang=50)
    N=[]
    for i in range(24): p,no,_,_=auf_g(i/24*math.tau,.035,.026);M=no.to_track_quat('Z','Y').to_matrix().to_4x4();M.translation=p;b=lathe([(.021,-.006),(.019,.006),(.010,.014),(0,.016)],12);b.transform(M);N.append(b)
    F.add(join(*N),'messing','chest',tint=GOLD,ang=50);N=[];K=[]
    for z,n,o,l in((.325,8,1.,.15),(.450,5,.5,.12)):
        for i in range(n):
            p,no,_,_=auf_g((i+o)/n*math.tau,z,.040)
            M=no.to_track_quat('Z','Y').to_matrix().to_4x4();M.translation=p;b=lathe([(.050,-.02),(.050,.004),(.034,.014),(.030,.022)],18);b.transform(M);K.append(b);b=lathe([(.031,.0),(.027,l*.35),(.016,l*.72),(.001,l)],14,n=16);b.transform(M);N.append(b)
    F.add(join(*K),'messing','chest',tint=GOLD,ang=50);F.add(join(*N),'eisen','chest',tint=(.30,.30,.32),ang=50)
    C=GM@Vector((0,0,.60))
    vs=[];b=box(.98,.115,.125,.016,2,1.,0);bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if e.calc_length()>.4],cuts=12)
    for v in b.verts: v.co.z+=.035*math.cos(v.co.x*3.1)-.035;v.co.y*=1-.16*abs(v.co.x)
    rough_(b,.004,9,3);F.add(tr(b,C+Vector((0,0,.0))),'holz','chest',tint=HOLZ,q=lambda v:Vector((v.y,v.z,v.x)),ang=45);F.add(tr(join(*[tr(box(.045,.135,.146,.006,2),(x,0,.035*math.cos(x*3.1)-.035)) for x in(-.33,-.12,.12,.33)],*[tr(sph(.013,1,.6,1,8,6),(x,-.070,.035*math.cos(x*3.1)-.035+k*.04)) for x in(-.33,-.12,.12,.33) for k in(-1,1)],*[tr(sph(.013,1,.6,1,8,6),(x,.070,.035*math.cos(x*3.1)-.035+k*.04)) for x in(-.33,-.12,.12,.33) for k in(-1,1)]),C+Vector((0,0,.0))),'eisen','chest',tint=EISEN,ang=40)
    for k,q_ in((1,'L'),(-1,'R')):
        o=C+Vector((k*.45,0,-.065));b_='lat.'+q_;F.add(join(*[tr(reifen_oval(.013,.021,.0045),o+Vector((0,0,-.012-i*.032)),(0,0,90*(i%2))) for i in range(4)],tr(reif_((0,0,0),.020,.005,16),o+Vector((0,0,-.145)),(90,0,0))),'eisen',b_,tint=EISEN)
        o=o+Vector((0,0,-.30));F.add(tr(join(lathe([(0,.135),(.018,.13),(.028,.105),(.070,.082),(.078,.07),(.066,.066),(0,.066)],8),lathe([(0,-.068),(.062,-.068),(.072,-.055),(.066,-.045),(0,-.045)],8),*[tube([(math.sin(a)*.061,math.cos(a)*.061,-.05),(math.sin(a)*.061,math.cos(a)*.061,.07)],.0062,n=3,res=6) for a in np.linspace(0,math.tau,9)[:-1]]),o),'eisen',b_,tint=EISEN,ang=35);F.add(tr(lathe([(0,-.045),(.052,-.045),(.052,.066),(0,.066)],8),o),'licht',b_,tint=(1.,.50,.13),ang=30)
    # Runenrisse: glühen auf, wenn sich Wucht staut
    r=random.Random(4);R=[(2.35,-.01)];a,z=2.35,-.01
    while z<.36: z+=r.uniform(.028,.05);a+=r.choice((-1,1))*r.uniform(.03,.085)-.006;R.append((a,z))
    def riss(L,b0,b1):
        vs=[];fs=[];n=len(L)
        for i,(a,z) in enumerate(L):
            w=(b0+(b1-b0)*i/(n-1))*(1.25 if i%2 else .8)
            for d,h in((-w,.022),(-w*.5,.046),(w*.5,.046),(w,.022)): p,_,_,_=auf_g(a+d/max(.1,rz(max(0,z))),z,h);vs.append(p)
        for i in range(n-1):
            for j in range(3): fs.append((i*4+j,i*4+j+1,i*4+j+5,i*4+j+4))
        b=_bm(vs,fs);bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);f0=b.faces[0] if 0 else None;return b
    B=[riss(R,.019,.006)]
    for i,s in((3,1),(5,-1),(8,1)):
        if i<len(R):
            L=[R[i]];a,z=R[i]
            for j in range(4): a+=s*r.uniform(.05,.09);z+=r.uniform(-.012,.03);L.append((a,z))
            B.append(riss(L,.011,.003))
    b=join(*B);b.normal_update()
    for f in b.faces:
        if f.normal.dot(f.calc_center_median()-(RC+AX*.25))<0: f.normal_flip()
    F.add(b,'licht','chest',tint=(1.,.45,.08),ang=80)
def reifen_oval(x,z,d): return tube([(math.cos(a)*x,0,math.sin(a)*z) for a in np.linspace(0,math.tau,17)],d,n=20,res=6,up=(0,1,0),cap=False)
def moosbau(F):
    # Moospolster oben auf Glocke und Joch, dazu Pilze und Farnspitzen
    T=Ton((-.62,-.42,.95),(.62,.86,1.78),.0095);r=random.Random(11);L=[];n=0
    while n<150:
        a=r.gauss(.0,.55)+r.choice((0,0,.45));z=r.uniform(.12,.47);p,no,_,_=auf_g(a,z,.02);
        if no.z<.35 or noise.noise(p*4.2+Vector((3,1,0)))<-.02: n+=1;continue
        s=r.uniform(.022,.046);T.plus(ell(p-no*.006,(s,s,s*.62),tuple(math.degrees(x) for x in no.to_track_quat('Z','Y').to_euler())),.022);L.append((p,no));n+=1
    T.rau(.0045,.011,2);F.add(T.netz(1),'moos','chest',tint=MOOS,ang=80,tintf=lambda v:(1+.5*noise.noise(v*9),1+.25*noise.noise(v*9),1),dec=.8)
    r=random.Random(3);H=[];S=[];pk=[l for l in L if l[1].z>.6]
    for i in range(4):
        p,no=pk[(i*7+5)%len(pk)];h=r.uniform(.035,.07);d=(no+Vector((r.uniform(-.3,.3),r.uniform(-.3,.3),1))).normalized();e=p+no*.01+d*h;s=r.uniform(.022,.040);S.append(tube([p,p.lerp(e,.5)+Vector((.004,0,0)),e],[.010,.0075,.007],n=7,res=8));M=d.to_track_quat('Z','Y').to_matrix().to_4x4();M.translation=e;b=lathe([(0,.62*s),(.45*s,.55*s),(.85*s,.25*s),(1.*s,-.08*s),(.9*s,-.14*s),(.3*s,.02*s),(0,.02*s)],18);b.transform(M);H.append(b)
    F.add(join(*S),'elfen','chest',tint=(.66,.56,.40));F.add(join(*H),'nass','chest',tint=(.52,.13,.04),ang=60)
def panzerfarbe(c):
    x,z=abs(c.x),c.z;g=x*1.2
    for a,k in((.72,.35),(.87,-.25),(1.02,.3)): g=min(g,abs(z-a-k*x**1.5+.004*math.sin(x*40)))
    n=noise.noise(Vector((c.x*7,c.y*7,c.z*7)));f=max(0,min(1,(g-.004)/.03));m=max(0,min(1,(g-.045+n*.05)*18));o=Vector((.13,.075,.03)).lerp(Vector(PANZ)*(1+n*.4),f);return tuple(o.lerp(Vector((.20,.115,.05)),m*.75))
def torvald():
    F=Fein('torvald',HK);b=F.bone;b('root',None,(0,0,0),(0,0,.1));b('pelvis','root',(0,0,.56),(0,-.01,.68));b('spine','pelvis',(0,-.01,.70),(0,-.02,.86));b('chest','spine',(0,-.02,.88),(0,-.04,1.06));b('neck','chest',(0,-.14,1.11),(0,-.30,1.22));b('neck2','neck',(0,-.31,1.225),(0,-.46,1.29));b('head','neck2',(0,-.48,1.30),(0,-.68,1.33));b('jaw','head',(0,-.52,1.27),(0,-.7,1.245));b('bart','jaw',(0,-.66,1.21),(0,-.66,1.02))
    F.pair('uarm','chest',G['sh'],G['el']);F.pair('farm','uarm.',G['el'],G['wr']);F.pair('hand','farm.',G['wr'],G['ha']);F.pair('thigh','pelvis',G['hip'],G['knee']);F.pair('shin','thigh.',G['knee'],G['ank']);F.pair('foot','shin.',G['ank'],G['toe']);F.pair('grip','hand.',G['ha'],(G['ha'][0],G['ha'][1]-.2,G['ha'][2]));C=GM@Vector((0,0,.60));F.pair('lat','chest',(C.x+.45,C.y,C.z-.065),(C.x+.45,C.y,C.z-.4));b('tuch','pelvis',(0,-.25,.62),(0,-.27,.35));b('tuch2','pelvis',(0,.2,.6),(0,.22,.35))
    K=koerper();F.add(K,'schuppe','chest',tintf=hautfarbe,wf=haut_w(F),ang=70,dec=1.25)
    # Augen: klein, müde, wach
    for k in(1,-1):
        c=Vector((k*.094,-.662,1.340));r=.0325;D=Vector((k*.72,-.68,.05)).normalized();X=D.cross(Vector((0,0,1))).normalized();Y=X.cross(D);Y=Y if Y.z>0 else -Y;F.add(tr(sph(r,1,1,1,26,18),c),'iris','head',tint=(.80,.52,.10),q=lambda v,c=c,X=X,Y=Y,D=D,r=r:Vector((((v-c).dot(X))/r*1.15,((v-c).dot(Y))/r*1.15,.13)) if (v-c).dot(D)>0 else Vector((3,3,0)),ang=80)
        l=Ton((c.x-.06,c.y-.06,c.z-.06),(c.x+.06,c.y+.06,c.z+.06),.0026);l.plus(ell(c,(.0395,)*3),0).minus(ell(c,(.0320,)*3),0).minus(ell(tuple(c+D*.036-Vector((0,0,.0035))),(.040,.040,.0165),(0,k*-6,math.degrees(math.atan2(D.x,-D.y)))),.005);l.drauf(lambda P,c=c:-.0011*np.sin((P[...,2]-c.z)*620));F.add(l.netz(1),'schuppe','head',tint=(.13,.12,.055),ang=70)
    # Krallen
    kr=[]
    for k in(1,-1):
        hx,hy,hz=k*G['ha'][0],G['ha'][1],G['ha'][2];F.add(join(*[tube([(hx-k*.034,hy-.052+i*.052,hz-.046),(hx-k*.056,hy-.054+i*.052,hz-.028),(hx-k*.062,hy-.056+i*.052,hz-.002)],[.0165,.013,.002],n=8,res=9) for i in range(3)],tube([(hx-k*.058,hy-.074,hz-.002),(hx-k*.050,hy-.088,hz-.026),(hx-k*.034,hy-.094,hz-.044)],[.0165,.013,.002],n=8,res=9)),'horn','hand.'+('L' if k>0 else 'R'),tint=HORNK)
        F.add(join(*[tr(sph(.036,1,1.15,.85,14,10),(k*(.228+(i-1.5)*.070),-.185+.018*abs(i-1.5)**2,.034),(18,0,-(i-1.5)*13*-1)) for i in range(4)]),'horn','foot.'+('L' if k>0 else 'R'),tint=HORNK)
    # Bauchpanzer: Platten mit Fugen
    t=Ton((-.34,-.42,.50),(.34,.0,1.24),.0075);t.plus(ell((0,-.035,.87),(.335,.275,.385)),0).minus(ell((0,.02,.87),(.32,.265,.37)),.02).minus(quader((0,.17,.9),(1,.5,1),.0),.02);P=t.P;x,z=np.abs(P[...,0]),P[...,2];t.d=smax(t.d,((x/.265)**4+((z-.86)/.325)**4-1).astype(np.float32)*.07,.02);g=np.minimum(x*1.2,9);
    for a,c in((.72,.35),(.87,-.25),(1.02,.3)): g=np.minimum(g,np.abs(z-a-c*x**1.5+.004*np.sin(x*40)))
    t.d+=(.013*np.exp(-(g/.0065)**2)).astype(np.float32);w=np.sin(np.minimum(g,.1)*400)*.0008*(g>.012);t.d+=w.astype(np.float32);F.add(t.netz(1),'horn','chest',tint=(1,1,1),tintf=panzerfarbe,wf=lambda c:{'chest':max(0,min(1,(c.z-.72)*4)),'spine':1-max(0,min(1,(c.z-.72)*4))},ang=60)
    panzer_bau(F);moosbau(F)
    # Seil: dreifach um die Hüfte, Schlinge über die Schulter, Knoten mit zwei Enden
    for i in range(3): F.add(tau([(math.sin(a)*(.325-.004*i),-math.cos(a)*(.268-.004*i)-.01,.585+i*.036+.012*math.sin(a*2+i)) for a in np.linspace(0,math.tau,17)],.0195,14,n=96,res=6),'tau_','pelvis',tint=HANF,dec=1.9)
    F.add(tau([(.15,-.265,.66),(.10,-.325,.80),(.0,-.345,.92),(-.13,-.32,1.02),(-.25,-.245,1.10),(-.30,-.13,1.17)],.019,14,n=54,res=6),'tau_','chest',tint=HANF,dec=1.7)
    F.add(join(tau([(.085,-.30,.66),(.13,-.335,.665),(.165,-.31,.625),(.13,-.29,.59),(.09,-.315,.62),(.12,-.35,.65)],.019,14,n=40),tau([(.115,-.335,.63),(.13,-.355,.52),(.12,-.35,.41),(.135,-.345,.33)],.0175,14,n=36),tau([(.145,-.325,.63),(.18,-.335,.55),(.185,-.33,.47)],.0175,14,n=24),*[tube([V(*e),V(*e)+Vector((math.cos(q)*.014,math.sin(q)*.014,-.03)),V(*e)+Vector((math.cos(q)*.022,math.sin(q)*.018,-.062))],[.006,.005,.0025],n=5,res=5) for e in((.135,-.345,.335),(.185,-.33,.475)) for q in np.linspace(0,math.tau,10)[:-1]]),'tau_','tuch',tint=HANF,dec=1.4)
    # Leinenschurz
    for vorn in(1,-1):
        vs=[];fs=[];nx,nz=44,34
        for j in range(nz+1):
            t_=j/nz
            for i in range(nx+1):
                u=i/nx*2-1;wd=.155+.035*t_;f=.012*math.sin(u*8+t_*2.4)*(.3+t_)+.006*math.sin(u*17+1);y=-(math.sqrt(max(0,1-(u*wd/.34)**2))*.262)-.03-f-.035*t_;zz=.60-.315*t_-(.022*math.sin(u*5)+.008*math.sin(u*13+1))*t_**4;vs.append(Vector((u*wd,(y if vorn>0 else -y-.02),zz)))
        for j in range(nz):
            for i in range(nx): q=j*(nx+1)+i;fs.append((q,q+nx+1,q+nx+2,q+1) if vorn>0 else (q,q+1,q+nx+2,q+nx+1))
        def saum(v): t_=(.60-v.z)/.315;return (.30,.045,.03) if .74<t_<.86 else (.30,.045,.03) if .895<t_<.92 else (LEIN[0]*(1-.35*max(0,t_-.6)),LEIN[1]*(1-.4*max(0,t_-.6)),LEIN[2]*(1-.5*max(0,t_-.6)))
        for _ in range(0): pass
        bm=solid(_bm(vs,fs),.009);F.add(bm,'leinen','tuch' if vorn>0 else 'tuch2',tintf=saum,ang=60)
    # Bandagen an Unterarm, Schienbein
    for k in(1,-1):
        q='L' if k>0 else 'R';A=Vector(paar((.545,-.205,.785),k));B=Vector(paar((.505,-.325,.69),k));M=(B-A).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();F.add(join(*[(lambda b:(b.transform(Matrix.Translation(A.lerp(B,t))@M@Euler((.16*(-1)**i,.08*(i%3-1),i)).to_matrix().to_4x4()),b)[1])(lathe([(r-.004,-.021),(r+.004,-.019),(r+.0075,0),(r+.004,.019),(r-.004,.021)],30)) for i,(t,r) in enumerate(((-.05,.116),(.18,.115),(.40,.109),(.62,.100),(.84,.091),(1.03,.083)))]),'leinen','farm.'+q,tint=LEIN,ang=60)
    # Moosbart und Brauen
    r=random.Random(8);A=[]
    for i in range(46):
        a=r.uniform(-1.25,1.25);x=math.sin(a)*.080;y=-.655-.075*math.cos(a)+r.uniform(-.0,.05);l=r.uniform(.10,.23)*(1-.25*abs(a));p=Vector((x,y,1.222+.012*abs(a)));A.append(tube([p,p+Vector((r.uniform(-.012,.012),-.012,-l*.35)),p+Vector((r.uniform(-.02,.02)-x*.2,.004,-l*.7)),p+Vector((r.uniform(-.025,.025)-x*.4,.02,-l))],[.0115,.0135,.0095,.002],n=11,res=6))
    F.add(join(*A),'moos','bart',tint=(.36,.40,.20),ang=80,wf=lambda c:{'jaw':max(0,min(1,(c.z-1.15)*12)),'bart':1-max(0,min(1,(c.z-1.15)*12))});A=[]
    for k in(1,-1):
        for i in range(13): t_=i/12;p=Vector((k*(.050+.060*t_),-.752+.17*t_,1.392+.022*math.sin(t_*3)));A.append(tube([p,p+Vector((k*.018,-.014,.004)),p+Vector((k*r.uniform(.03,.05),-.018,-r.uniform(.012,.04)))],[.0095,.008,.0015],n=7,res=6))
    F.add(join(*A),'moos','head',tint=(.36,.40,.20),ang=80)
    # Klöppel
    w=lambda b:tr(b,G['ha'] if 0 else (-G['ha'][0],G['ha'][1],G['ha'][2]),(90,0,0));gr='grip.R'
    sh=lathe([(0,-.36),(.026,-.36),(.031,-.33),(.028,-.28),(.026,.0),(.030,.30),(.038,.60),(.040,.66)],16,n=0);F.add(w(sh),'holz',gr,tint=HOLZ,q=lambda v:Vector((v.x,v.z,-v.y)));F.add(w(join(*[tr(reif_((0,0,0),.0275,.0105,16),(0,0,-.13+i*.021),(7*(-1)**i,4,0)) for i in range(13)])),'leder',gr,tint=(.13,.06,.03))
    kopf=lambda x0,x1,r0,r1:tr(lathe([(0,x0),(r0*.9,x0),(r0,x0+.012),(r0,x0+.045),(r0*.80,x0+.06),(r1*.80,x1-.06),(r1,x1-.045),(r1,x1-.012),(r1*.9,x1),(0,x1)],8),(0,0,.80),(0,90,0))
    F.add(w(kopf(-.255,.255,.125,.125)),'eisen',gr,tint=(.25,.25,.27),ang=35);F.add(w(join(tr(box(.17,.20,.23,.018,2),(0,0,.80)),lathe([(.044,.60),(.056,.61),(.052,.68)],16),lathe([(.052,.915),(.044,.95),(.020,1.02),(.001,1.10)],12))),'eisen',gr,tint=EISEN,ang=40)
    F.add(w(join(*[tr(tr(lathe([(.120,-.010),(.133,-.007),(.133,.007),(.120,.010)],8),(0,0,0),(0,90,0)),(x,0,.80)) for x in(-.205,.205)],*[tr(sph(.014,1,.7,1,10,7),(x,y,.80+z)) for x in(-.06,.06) for y in(-.102,.102) for z in(-.085,.085)],tr(reif_((0,0,0),.032,.012,18),(0,0,-.40),(90,0,0)),lathe([(.026,-.365),(.036,-.36),(.036,-.32),(.028,-.315)],16))),'messing',gr,tint=GOLD,ang=40);F.add(w(tau([(math.cos(a)*(.045),math.sin(a)*(.045),.475+a*.0032) for a in np.linspace(0,math.tau*3.2,34)],.0105,20,n=80,res=5)),'tau_',gr,tint=HANF)
    F.add(w(join(*[tr(prism([(-.034,0),(0,-.050),(.034,0),(0,.050)],.02),(0,s_*.103,.80)) for s_ in(-1,1)],*[tr(prism([(-.045,0),(0,-.045),(.045,0),(0,.045)],.012),(s_*.256,0,.80),(0,0,90)) for s_ in(-1,1)])),'licht',gr,tint=(1.,.45,.08),ang=30)
    return F
if __name__=='__main__':
    reset();F=torvald()
    if 'nur' in sys.argv:
        obs=F.bau();bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();print('tri',len(obs[0].data.polygons));schau(obs[0],'/tmp/kz/vg/torvald_n.jpg',samples=6)
    else: backe(F,46000,2048,16,OUT+'/torvald-roh.glb',vor=lambda H:schau(H,'/tmp/kz/vg/torvald_h.jpg'));schau(F.ob,'/tmp/kz/vg/torvald_l.jpg')
