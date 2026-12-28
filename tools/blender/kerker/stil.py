# Formensprache nach Vesper und Cantor: geschnitzte Blätter mit Mittelgrat, polierte Glieder mit Kugelgelenken, Messing, Mond, Orgelpfeifen, leuchtende Lanzettfenster.
from kit import *
# Farben (linear): eine Hauptfarbe je Figur, dazu ein bis zwei aus dieser Reihe
CREME=(.62,.53,.40);GREIGE=(.40,.34,.28);GRAU=(.27,.23,.25);PFLAUME=(.17,.055,.095);AUBERGINE=(.045,.026,.05);BRAUN=(.17,.075,.04);DUNKEL=(.07,.035,.025);NACHT=(.024,.04,.105);OCKER=(.45,.24,.07);MESSING=(.80,.52,.20);STAHL=(.55,.56,.60);RUSS=(.022,.02,.026);LICHT=(1.,.72,.38);TINTE=(.02,.035,.05)
def mix(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
J=dict(hip=(.1,0,.93),knee=(.115,-.02,.5),ank=(.115,.02,.09),toe=(.125,-.14,.03),sh=(.2,.01,1.43),el=(.27,.03,1.14),wr=(.31,-.02,.88),ha=(.315,-.04,.8))
def eigen(licht=None,**P):
    """Eigene Farbwelt je Figur: überschreibt die Grundfarben nur für diese eine Baufunktion (z. B. BRAUN=...), damit sich keine zwei Figuren ähneln"""
    def d(f):
        def g(*a,**k):
            W=(f.__globals__,globals());alt=[{n:w[n] for n in P if n in w} for w in W]
            for w in W: w.update(P)
            try: F=f(*a,**k)
            finally:
                for w,o in zip(W,alt): w.update(o)
            if licht:
                for p in F.parts:
                    if p['m']=='licht': p['tint']=licht
            return F
        return g
    return d
def rig(F,umhang=False,kiefer=False,J=J,mitte=None):
    M=dict(pelvis=((0,0,.95),(0,0,1.06)),spine=((0,0,1.06),(0,0,1.24)),chest=((0,0,1.24),(0,.01,1.46)),neck=((0,.01,1.48),(0,0,1.57)),head=((0,0,1.57),(0,-.01,1.8)),jaw=((0,.01,1.625),(0,-.09,1.56)));M.update(mitte or {})
    F.bone('root',None,(0,0,0),(0,0,.1))
    for n,p in (('pelvis','root'),('spine','pelvis'),('chest','spine'),('neck','chest'),('head','neck')): F.bone(n,p,*M[n])
    if kiefer: F.bone('jaw','head',*M['jaw'])
    F.pair('uarm','chest',J['sh'],J['el']);F.pair('farm','uarm.',J['el'],J['wr']);F.pair('hand','farm.',J['wr'],J['ha']);F.pair('thigh','pelvis',J['hip'],J['knee']);F.pair('shin','thigh.',J['knee'],J['ank']);F.pair('foot','shin.',J['ank'],J['toe']);F.pair('grip','hand.',J['ha'],(J['ha'][0],J['ha'][1]-.26,J['ha'][2]));F.J=J
    if umhang: F.bone('cape1','chest',(0,.13,1.45),(0,.17,1.05));F.bone('cape2','cape1',(0,.17,1.05),(0,.2,.65));F.bone('cape3','cape2',(0,.2,.65),(0,.22,.2))
# ---------------- Blätter ----------------
def blatt(l,w,th=.012,bieg=.18,spitz=.62,seg=4):
    """geschnitztes Blatt: wächst entlang +y, Oberseite +z mit Mittelgrat, Spitze nach unten gebogen"""
    vs=[(0,0,0)];fs=[];st=[];n=seg
    for i in range(1,n+1):
        t=i/(n+1);q=t/spitz if t<spitz else 1-(t-spitz)/(1-spitz);b=w*(1-(1-q)**1.9);y=t*l;z=-bieg*l*t*t;st.append(len(vs));vs+=[(-b,y,z-th*.25),(0,y,z+th*(.55+.45*q)),(b,y,z-th*.25),(0,y,z-th*.5)]
    vs.append((0,l,-bieg*l*1.05));e=len(vs)-1;a=st[0]
    for k in range(4): fs.append((0,a+(k+1)%4,a+k))
    for i in range(n-1):
        for k in range(4): fs.append((st[i]+k,st[i]+(k+1)%4,st[i+1]+(k+1)%4,st[i+1]+k))
    for k in range(4): fs.append((st[-1]+k,st[-1]+(k+1)%4,e))
    return _bm(vs,fs)
from kit import _bm
def leg(bm,p,d,n):
    """legt ein Teil mit +y nach d und +z nach n an die Stelle p"""
    d=Vector(d).normalized();n=Vector(n);n=(n-d*n.dot(d)).normalized();x=d.cross(n);bm.transform(Matrix.Translation(p)@Matrix((x,d,n)).transposed().to_4x4());return bm
class Laub:
    """sammelt Blätter in Farbgruppen, damit benachbarte Blätter leicht verschieden sind"""
    def __init__(s,farben,seed=1): s.f=farben;s.g={};s.r=random.Random(seed)
    def add(s,p,d,n,l,w,k=None,**o):
        i=s.r.randrange(len(s.f)) if k is None else k;v=s.r.uniform(.88,1.12);dr=Vector((s.r.uniform(-.1,.1),s.r.uniform(-.1,.1),s.r.uniform(-.06,.06)));s.g.setdefault(i,[]).append(leg(blatt(l*v,w*v,**o),p,Vector(d)+dr,n))
    def in_(s,F,bone,m='feder',**k):
        for i,L in s.g.items(): F.add(join(*L),m,bone,tint=s.f[i],ang=k.get('ang',24),**{a:b for a,b in k.items() if a!='ang'})
        s.g={}
def ring(L,c,rx,ry,n,l,w,raus=.35,a0=0,a1=360,ver=0.,k=None,runter=(0,0,-1),**o):
    """Blattkranz um eine Ellipse; raus = wie weit die Spitzen abstehen; Winkel 0 = vorne"""
    c=Vector(c);voll=a1-a0>=359;R=Vector(runter).normalized();b=R.to_track_quat('-Z','Y') if abs(R.z+1)>1e-4 else None
    for i in range(n):
        a=math.radians(a0+(a1-a0)*((i+ver)/n if voll else i/max(1,n-1)));u=Vector((math.sin(a)*rx,-math.cos(a)*ry,0));q=Vector((math.sin(a)/max(rx,1e-3),-math.cos(a)/max(ry,1e-3),0)).normalized()
        if b: u=b@u;q=b@q
        L.add(c+u,R+q*raus,q-R*raus,l,w,k(math.degrees(a)) if callable(k) else k,**o)
def fell(L,prof,n,l,w,raus=.3,sx=1.,sy=.85,cy=0.,a0=0,a1=360,**o):
    """mehrere Kränze: prof = [(z, radius)], von oben nach unten; untere zuerst liegen darunter"""
    for i,(z,r) in enumerate(prof): ring(L,(0,cy,z),r*sx,r*sy,max(5,int(n*r/prof[0][1])),l,w,raus,a0,a1,ver=(i%2)*.5,**o)
def glied(a,b,r0,r1,bauch=1.12,res=10):
    a,b=V(*a),V(*b);return tube([a,a.lerp(b,.3),a.lerp(b,.75),b],[r0*.8,r0*bauch,r1*1.05,r1*.82],n=9,res=res)
def gelenk(p,r,s=(1,1,1),u=12): return tr(sph(r,*s,u,int(u*.7)),p)
def reif(p,r,h=.02,d=.012,sx=1.,sy=1.,rot=(0,0,0),seg=20): return tr(lathe([(r,-h),(r+d*.7,-h),(r+d,-h*.6),(r+d,h*.6),(r+d*.7,h),(r,h)],seg,sx,sy),p,rot)
def hand(J=J,g=1.,d=.0105):
    """kräftige Faust um einen Griff (Griffachse y)"""
    x,y,z=J['ha'];L=[tr(sph(.036*g,.8,1.15,1.,10,8),(x-.002,y+.004,z+.052*g))]
    for i in range(3):
        fy=y+(-.032+i*.032)*g;L.append(tube([(x+.012*g,fy,z+.056*g),(x+.034*g,fy,z+.018*g),(x+.024*g,fy,z-.028*g),(x-.012*g,fy,z-.034*g),(x-.024*g,fy,z-.012*g)],[d*1.2*g,d*1.5*g,d*1.35*g,d*1.2*g,d*.6*g],n=9,res=7))
    L.append(tube([(x-.016*g,y-.012*g,z+.056*g),(x-.034*g,y-.04*g,z+.02*g),(x-.012*g,y-.056*g,z-.012*g)],[d*1.3*g,d*1.3*g,d*.7*g],n=7,res=7));return join(*L)
def kralle_fuss(J=J,g=1.,n=3):
    x,y,z=J['ank'];L=[tr(sph(.036*g,1,1.1,.9,10,8),(x,y,z-.02))]
    for i in range(n): e=(i-(n-1)/2)*.055*g;L.append(tube([(x+e*.3,y-.01,z-.03),(x+e*.9,y-.075*g,z-.035),(x+e*1.4,y-.14*g,z-.062),(x+e*1.55,y-.2*g,.006)],[.021*g,.02*g,.017*g,.002],n=9,res=7))
    L.append(tube([(x,y+.01,z-.03),(x,y+.07*g,z-.055),(x,y+.115*g,.006)],[.018*g,.015*g,.002],n=6,res=7));return join(*L)
def huf(J=J,g=1.):
    x,y,z=J['ank'];return join(*[tr(prism([(-.028*g,0),(.028*g,0),(.022*g,.075*g),(-.016*g,.08*g)],.12*g,.012,2),(x+k*.03*g,y-.035,0),(0,0,k*5)) for k in(-1,1)])
def pfote(J=J,g=1.):
    x,y,z=J['ank'];return join(tr(sph(.07*g,.9,1.45,.62,14,9),(x,y-.055*g,.043*g)),*[tr(sph(.03*g,.9,1.3,.85,8,6),(x+(i-1)*.042*g,y-.145*g,.027*g)) for i in range(3)])
def krallen(J=J,g=1.,l=.05):
    x,y,z=J['ank'];return join(*[tube([(x+(i-1)*.042*g,y-.17*g,.03*g),(x+(i-1)*.044*g,y-.2*g,.028*g),(x+(i-1)*.046*g,y-.2*g-l*.5,.004)],[.013*g,.01*g,.001],n=5,res=6) for i in range(3)])
# ---------------- Schmuck ----------------
def lanzettform(w,h,n=5):
    """Spitzbogen-Umriss (x,z), unten gerade"""
    o=[(-w/2,0),(w/2,0)];r=w*1.05;zz=h-w*.95
    for i in range(n+1): a=math.acos(.525)*0+i/n*math.acos(1-.5/1.05);o.append((-w/2-r*0+(w/2)*2-r+math.cos(a)*r,zz+math.sin(a)*r))
    for i in range(n-1,-1,-1): a=i/n*math.acos(1-.5/1.05);o.append((-((w/2)*2-r+math.cos(a)*r-w/2),zz+math.sin(a)*r))
    return o
def lanzett(w,h,th=.02,n=5): return prism(lanzettform(w,h,n),th)
def bogenrohr(w,h,d,n=6,res=8):
    """runder Rahmen genau um ein Lanzettfenster"""
    o=lanzettform(w,h,n);o=o[1:]+[o[0]];m=len(o);k=o.index(max(o,key=lambda p:p[1]));A=o[:k+1];B=o[k:];f=lambda L:tube([(x,0,z) for x,z in L],d,n=len(L),res=res,up=(0,1,0));return join(f(A),f(B),f([o[-1],o[0]]),*[tr(sph(d if isinstance(d,float) else d[0],u=res,v=max(4,res-2)),(x,0,z)) for x,z in(o[0],o[-1],o[k])])
def fenster(w,h,th=.03,rahmen=.18):
    """Messingrahmen und Leuchtscheibe eines Lanzettfensters (Vorderseite -y)"""
    f=lanzett(w*(1+rahmen*2),h*(1+rahmen*1.4),th);tr(f,(0,0,-h*rahmen*.6));i=tr(lanzett(w,h,th*.5),(0,-th*.42,0));return f,i
def pfeife(r,h,m=None):
    """Orgelpfeife: Fuß, Labium-Fenster, Rohr. Rückgabe Stahl, Messing, Licht; steht auf z=0, Fenster nach -y"""
    f=h*.24;s=lathe([(r*.32,0),(r,f),(r,f+r*.3),(r,h-r*.3),(r*1.1,h-r*.3),(r*1.12,h),(r*.86,h),(r*.86,h-r*1.2),(0,h-r*1.2)],14);rg=join(reif((0,0,f),r,r*.22,r*.2,seg=14),reif((0,0,f+r*3.4),r,r*.16,r*.16,seg=14))
    a,b=fenster(r*1.05,r*2.3,r*.5);return s,join(rg,tr(a,(0,-r*.86,f+r*.55))),tr(b,(0,-r*.93,f+r*.55))
def pfeifen(F,bone,L,s=STAHL,m=MESSING,li=LICHT,sc=1.):
    """L = [(ort, rot, radius, höhe)]"""
    A=[[],[],[]]
    for p,rot,r,h in L:
        for k,b in enumerate(pfeife(r,h)): A[k].append(tr(b,p,rot,sc))
    F.add(join(*A[0]),'metall',bone,tint=s,ang=40);F.add(join(*A[1]),'metall',bone,tint=m,ang=35);F.add(join(*A[2]),'licht',bone,tint=li,wear=0)
def mond(r,th=.012,dick=.42):
    o=[];n=12
    for i in range(n+1): a=math.radians(-125+250*i/n+180);o.append((math.cos(a)*r,math.sin(a)*r))
    a0=math.radians(-125+180);x0=math.cos(a0)*r;y0=math.sin(a0)*r;cx=r*dick;R=math.hypot(x0-cx,y0);b0=math.atan2(y0,x0-cx);b1=-b0
    b0=b0%(2*math.pi);b1=b1%(2*math.pi)
    for i in range(1,n): b=b1+(b0-b1)*i/n;o.append((cx+math.cos(b)*R,math.sin(b)*R))
    return prism(o,th)
def glocke(r,h,seg=22,th=None):
    p=[(r*.12,h),(r*.42,h*.97),(r*.56,h*.86),(r*.62,h*.6),(r*.7,h*.32),(r*.86,h*.12),(r*1.,h*.02),(r*1.02,-h*.03)];p+=[(r*.93,-h*.03),(r*.76,h*.14),(r*.6,h*.36),(r*.5,h*.8),(0,h*.84)];return lathe(p,seg)
def auge(F,p,r,rand=AUBERGINE,li=LICHT,s=(1,1,1),bone='head',dreh=(0,0,0),blick=0.):
    for k in(-1,1):
        q=(k*p[0],p[1],p[2]);F.add(tr(sph(r,*s,16,12),q),'licht',bone,tint=li,wear=0)
        if rand: F.add(tr(lathe([(r*.96,-.12*r),(r*1.17,-.1*r),(r*1.2,.1*r),(r*1.0,.22*r)],18),(q[0]-k*r*.1*0,q[1]+r*.12,q[2]),(90+dreh[0],0,k*dreh[2])),'schale',bone,tint=rand)
        if blick: F.add(tr(sph(r*blick,1,.5,1,8,6),(q[0]*(1-.04),q[1]-r*.86*s[1],q[2])),'schale',bone,tint=RUSS)
def rockgewicht(z0=1.0,z1=.5):
    def f(c):
        t=max(0,min(1,(z0-c.z)/(z0-z1)));s=max(0,min(1,c.x*5+.5));return {'pelvis':1.03-t*.62,'thigh.L':t*.6*s,'thigh.R':t*.6*(1-s)}
    return f
def bahn(w0,w1,l,th=.012,zack=0,bieg=0.,n=8,seed=0):
    """Stoffbahn von z=0 nach -l, unten spitz oder gezackt"""
    vs=[];fs=[];m=6;r=random.Random(seed)
    for i in range(n+1):
        t=i/n;w=w0+(w1-w0)*t
        for j in range(m+1):
            u=j/m*2-1;e=(1-abs(u))*zack*l*max(0,t-.5)*2 if zack>0 else 0;vs.append((u*w,math.sin(u*2.6+t*2)*.006-bieg*t*t*l,-t*l-e))
    for i in range(n):
        for j in range(m): q=i*(m+1)+j;fs.append((q,q+m+1,q+m+2,q+1))
    return solid(_bm(vs,fs),th)
def borte(w0,w1,l,zack=0,bieg=0.,d=.011):
    """Saum passend zu bahn()"""
    def p(u,t): w=w0+(w1-w0)*t;e=(1-abs(u))*zack*l*max(0,t-.5)*2;return (u*w,math.sin(u*2.6+t*2)*.006-bieg*t*t*l,-t*l-e)
    return tube([p(-1,t) for t in np.linspace(0,1,6)]+[p(u,1) for u in(-.6,-.2,.2,.6)]+[p(1,t) for t in np.linspace(1,0,6)],[(d,d*1.1)]*16,n=26,res=5,up=(0,1,0))
def rock(F,n,w0,w1,l,z,rx,ry,farbe,saum,seed=0,zack=.18,raus=.24,motiv=None,a0=0):
    """Rock aus einzelnen Blütenblatt-Bahnen mit Saum"""
    A=[];B=[];C=[]
    for i in range(n):
        a=math.radians(a0+360*i/n);M=Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-(rx*abs(math.sin(a))+ry*abs(math.cos(a)))/(abs(math.sin(a))+abs(math.cos(a)))-(.012 if i%2 else 0),z))@Matrix.Rotation(-raus,4,'X');b=bahn(w0,w1,l,zack=zack);b.transform(M);A.append(b);s=borte(w0,w1,l,zack=zack);s.transform(M);B.append(s)
        if motiv: c=tr(mond(w1*.38),(0,-.012,-l*.8),(0,-90,0));c.transform(M);C.append(c)
    W=rockgewicht(z,z-l*1.1);F.add(join(*A),'stoff','pelvis',tint=farbe,wf=W,ang=50);F.add(join(*B),'feder','pelvis',tint=saum,wf=W,ang=50)
    if C: F.add(join(*C),'metall','pelvis',tint=motiv,wf=W)
def umhangw(F,z=1.45):
    def w(c):
        t=max(0,min(1,(z-c.z)/1.25))*3;R={}
        for i,b in enumerate(('cape1','cape2','cape3')): R[b]=max(0,1-abs(t-.35-i))
        R['chest']=max(0,1-t*2.4);return R
    return w
def halte(F,T,seite='R',rot=(90,0,0),sc=1.):
    """Waffe (steht aufrecht auf +z, Griff bei 0) in die Faust"""
    g=V(*F.J['ha']);g.x*=-1 if seite=='R' else 1
    for bm,m,t,a in T: F.add(tr(bm,g,rot,sc),m,'grip.'+seite,tint=t,ang=a,wear=0 if m=='licht' else 1)
def auf(flaeche,von,nach):
    """Punkt und Normale, wo ein Strahl eine Form trifft (Schmuck sitzt dann wirklich auf)"""
    from mathutils.bvhtree import BVHTree
    v=Vector(von);d=(Vector(nach)-v).normalized();p,n,_,_=BVHTree.FromBMesh(flaeche).ray_cast(v,d);n=n if n.dot(d)<0 else -n;return p,n
def heften(bm,flaeche,von,nach,oben=(0,0,1)):
    """setzt ein Teil (Vorderseite -y, oben +z) bündig auf eine Fläche"""
    p,n=auf(flaeche,von,nach);y=-n;z=Vector(oben);z=(z-y*z.dot(y)).normalized();x=y.cross(z);bm.transform(Matrix.Translation(p)@Matrix((x,y,z)).transposed().to_4x4());return bm
def fertig(F,d=1.,ao=.35,**k): return F.build(dec=d,ao=ao,samples=24,lo=.34,**k)
