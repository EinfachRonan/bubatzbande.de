# Hindernisse, Sammelsachen, Welt-Tor und der Steinwächter. Aufruf: python3 dinge.py <name ...|alle> [bild]
# Maße: eine Spur ist 1,25 m breit. Zum Drüberspringen höchstens 0,72 m hoch, zum Drunterrutschen Unterkante bei 1,02 m.
from werk import *
from kit import _bm
import bewegung
from kobolde import rig,muenze,reifen_,verlauf
HOLZ=('57402c','a07c54');EISEN=('4a5160','9aa4b4');GOLD=('e8a021','ffd75a')
def brett(l,b,h,seed=0,bev=.012):
    """Brett entlang x, leicht krumm, Enden ausgefranst"""
    r=random.Random(seed);bm=box(l,b,h,bev,1,cuts=0);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).x)>l*.5],cuts=4);return rough_(bm,.012,3.1,seed)
def kette(a,b,f=EISEN,r=.044,d=.011,F=None):
    a,b=Vector(a),Vector(b);n=max(2,int((a-b).length/(r*1.35)))
    for i in range(n): R=reifen_((r*.62,r),d,8,4);R.transform(Matrix.Translation(a.lerp(b,(i+.5)/n))@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()@Matrix.Rotation(math.pi/2*(i%2),4,'Y'));F.add(R,f,m='metall',glatt=80)
def pilz(F,p,s,hut=('c8442e','ff8a5a'),stiel='f1e2c4',punkte='fff3d8',m='matt'):
    F.add(tr(lathe([(.030,0),(.022,.05),(.026,.10)],9,n=5),p,sc=s),stiel);F.add(tr(lathe([(.0,.088),(.055,.084),(.082,.098),(.072,.132),(.040,.158),(0,.166)],14,n=11),p,(6,4,0),s),hut,m=m,glatt=80)
    if punkte:
        for a,z in((.3,.140),(2.4,.135),(4.3,.142)): F.add(tr(sph(.013,1,1,.5,7,5),Vector(p)+Vector((math.sin(a)*.058,math.cos(a)*.058,z))*s,sc=s),punkte)
def kessel():
    F=Ding('kessel');F.add(lathe([(0,.10),(.20,.105),(.36,.20),(.415,.36),(.385,.50),(.345,.565),(.365,.60),(.405,.620),(.400,.660),(.350,.665),(.330,.630),(.330,.58),(0,.575)],30,n=34),('1d2130','4c5468'),m='metall',glatt=60,ziel=1400)
    F.add(tr(reifen_((.392,.392),.030,30,7),(0,0,.642)),('6a7488','a8b4c8'),m='metall',glatt=80)
    b=lathe([(0,.622),(.18,.618),(.338,.606)],24);rough_(b,.016,7,2);F.add(b,lambda P:hx('b02cff')*(1-np.clip(np.hypot(P[:,0],P[:,1])/.33,0,1))[:,None]+hx('ff6ad0')*np.clip(np.hypot(P[:,0],P[:,1])/.33,0,1)[:,None],m='licht',glatt=80)
    for x,y,r in((.10,-.12,.060),(-.14,.02,.048),(.03,.14,.040),(-.05,-.19,.034),(.20,.05,.036)): F.add(tr(sph(r,1,1,.8,10,7),(x,y,.622)),('ff7ae0','ffd6ff'),m='licht')
    for k in(1,-1):
        F.add(tr(reifen_((.075,.075),.016,16,6),(k*.445,0,.47),(0,90,14*k)),EISEN,m='metall',glatt=80);F.add(tr(sph(.045,1,1,1,10,7),(k*.408,0,.535)),EISEN,m='metall')
    for a in(30,150,270): c,s=math.cos(math.radians(a)),math.sin(math.radians(a));F.add(tube([(c*.24,s*.24,.17),(c*.31,s*.31,.08),(c*.34,s*.34,0)],[.050,.038,.046],n=6,res=7),EISEN,m='metall')
    for i in range(5): a=i*1.256+.3;F.add(tube([(math.cos(a)*.06,math.sin(a)*.06,.07),(math.cos(a)*.38,math.sin(a)*.38,.030)],[.036,.043],n=4,res=7),('3a1a0c','7a4420'))
    for i in range(7): a=i*.9;r=.10+.07*(i%3);F.add(tr(lathe([(0,0),(.045,.03),(.034,.08),(0,.15+.03*(i%2))],7,n=6),(math.cos(a)*r,math.sin(a)*r,.02)),('ffe066','ff6a1a'),m='licht')
    r=random.Random(1)
    for i in range(9): a=i*.698;F.add(tr(stone(.15,.12,.11,i,14,.10,0),(math.cos(a)*.43,math.sin(a)*.43,.035),(0,0,math.degrees(a)+90)),('4a5058','8a929a'),glatt=35)
    return F
def rinde(l,r,seed,hohl=True):
    """Baumstamm entlang x mit Rindenfurchen und Schnittflächen"""
    n,m=max(8,int(l*9)),22;vs=[]
    for i in range(n):
        x=-l/2+l*i/(n-1)
        for j in range(m): a=math.tau*j/m;q=r*(1+.10*noise.noise(Vector((x*.9,math.cos(a)*1.4,math.sin(a)*1.4+seed)))+.07*abs(math.sin(a*5.5+noise.noise(Vector((x*1.5,seed,a)))*1.6)));vs.append((x,math.cos(a)*q,math.sin(a)*q))
    return _bm(vs,[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n-1) for j in range(m)])
def moos(F,P0,seed=0,f=('3c6a2a','8cc04a')):
    r=random.Random(seed)
    for p,s in P0: b=tr(sph(s,1,.9,.42,10,7),p,(r.uniform(-15,15),r.uniform(-15,15),r.uniform(0,90)));rough_(b,s*.25,5/s*.3,seed);F.add(b,f,glatt=80)
def stamm(l=1.16,name='stamm'):
    F=Ding(name);r=.25;b=rinde(l,r,3);F.add(tr(b,(0,0,r+.01)),lambda P:(hx('3b2314')+(hx('8a5a34')-hx('3b2314'))*np.clip((P[:,2])/.52+rausch(P,7)*.5,0,1)[:,None]),glatt=80,ziel=1300 if l<2 else 2600)
    for k in(1,-1):
        for i,(q,f) in enumerate(((.245,'d9a866'),(.195,'b9803f'),(.145,'e0b272'),(.09,'b9803f'),(.045,'e0b272'))): F.add(tr(lathe([(q,0),(0,.0005)],20),(k*(l/2-.012+.004*i),0,r+.01),(0,k*90,0)),f)
    F.add(tube([(.20*l,-.10,.42),(.25*l,-.16,.56),(.24*l,-.20,.66)],[.075,.055,.050],n=6,res=9),('5a3820','8a5a34'));F.add(tr(lathe([(.045,0),(0,.001)],9),(.24*l,-.202,.662),(20,0,0)),'e0b272')
    R=random.Random(5);moos(F,[((R.uniform(-.45,.45)*l,R.uniform(-.13,.10),.49+R.uniform(-.02,.015)),R.uniform(.09,.15)) for _ in range(int(6*l))],3)
    for x,y,s in((-.34,-.12,1.25),(-.24,-.16,.85),(.36,.02,1.0),(.02,-.15,.7)): pilz(F,(x*l,y,.47),s,('1f9fb8','8ff4ff'),'dff6f2',None,'licht')
    for x in(-.38,.38):
        F.add(tr(stone(.20,.16,.15,int(x*9+9),14,.1,0),(x*l,-.27,.05)),('4a5058','8a929a'),glatt=35);F.add(tr(stone(.18,.18,.13,int(x*9+30),14,.1,0),(x*l,.27,.05)),('4a5058','8a929a'),glatt=35)
    return F
def querstamm(): return stamm(4.25,'querstamm')
def stachel():
    """spanischer Reiter: Balken mit angespitzten Pfählen und Eisenspitzen"""
    F=Ding('stachel');F.add(tr(brett(1.14,.13,.13,2,.018),(0,0,.36)),HOLZ,glatt=45)
    for i,x in enumerate((-.46,-.28,-.10,.08,.26,.45)):
        for k in(1,-1): a=k*(40+3*math.sin(i*4));M=Matrix.Translation((x+.045*k,0,.36))@Matrix.Rotation(math.radians(a),4,'X');b=tube([(0,0,-.46),(0,0,.30)],[.040,.036],n=4,res=7);b.transform(M);F.add(b,('4a2a14','b07a44'),glatt=50);b=lathe([(.046,.28),(.050,.31),(.030,.36),(0,.47)],7);b.transform(M);F.add(b,('7a8496','eaf1fb'),m='metall',glatt=30)
    for x in(-.37,.0,.36): F.add(tr(box(.050,.155,.155,.010,1),(x,0,.36)),EISEN,m='metall');F.add(tr(sph(.018,1,1,1,8,6),(x,-.082,.36)),GOLD,m='metall')
    F.add(tr(prism([(-.13,-.10),(.13,-.10),(.14,.06),(0,.17),(-.14,.06)],.030,.008),(0,-.20,.33),(12,4,0)),('7c1d1a','e04434'));F.add(tr(box(.030,.016,.110,.004),(0,-.226,.355),(12,4,0)),'ffe9b8');F.add(tr(box(.030,.016,.030,.004),(0.005,-.208,.265),(12,4,0)),'ffe9b8')
    return F
def balken():
    """Stollenbalken an Ketten mit Warnschild"""
    F=Ding('balken')
    for i,(z,y) in enumerate(((1.10,0),(1.27,.02),(1.43,-.01))): F.add(tr(brett(1.20-.04*i,.20,.155,i+4,.016),(.01*i,y,z),(0,(-1.2,1.0,-.6)[i],0)),HOLZ,glatt=45)
    for x in(-.46,.46):
        F.add(tr(box(.075,.26,.50,.012,1),(x,0,1.27)),EISEN,m='metall')
        for z in(1.10,1.27,1.43): F.add(tr(sph(.022,1,.8,1,8,6),(x,-.135,z)),GOLD,m='metall')
        kette((x,0,1.52),(x*1.02,0,3.55),F=F)
    F.add(tr(prism([(-.21,-.16),(.21,-.16),(0,.20)],.034,.014,2),(0,-.145,1.285),(0,180,3)),('c8231c','ff5a3c'));F.add(tr(prism([(-.135,-.115),(.135,-.115),(0,.118)],.016,.006),(0,-.166,1.290),(0,180,3)),('ffd75a','fff0b0'))
    F.add(tr(prism([(-.035,.02),(.035,.02),(0,-.05)],.016,.003),(0,-.178,1.285)),'2a1408');F.add(tr(box(.030,.016,.06,.003),(0,-.178,1.33)),'2a1408')
    for x in(-.25,.22): F.add(tr(lathe([(.045,0),(.05,.02),(.042,.09),(.02,.11),(0,.115)],10),(x,-.05,1.505)),('ffd27a','fff3c8') if x>0 else ('7a8496','c8d2e0'),m='licht' if x>0 else 'metall')
    return F
def ast():
    """dicke Wurzel, die über den Weg wächst, mit Flechten und Laterne"""
    F=Ding('ast')
    def w(pts,r,f=('3a2418','8a6038'),n=22,res=11): b=tube(pts,r,n=n,res=res);rough_(b,.035,5.,len(pts));F.add(b,f,glatt=80,ziel=760)
    w([(-.60,.05,-.05),(-.62,.03,.60),(-.50,0,1.16),(0,-.03,1.25),(.50,0,1.18),(.63,.02,.62),(.60,.06,-.05)],[.16,.10,.115,.125,.120,.095,.15],n=30);w([(-.58,.06,.35),(-.45,.10,1.02),(.10,.10,1.34),(.45,.05,1.45),(.72,.02,1.75)],[.05,.065,.085,.06,.012]);w([(.57,.04,.3),(.54,-.06,1.10),(.1,-.12,1.34),(-.30,-.05,1.50),(-.66,.0,1.86)],[.04,.055,.075,.055,.012])
    for s in(-1,1): w([(s*.60,0,.10),(s*.50,-.18,.02),(s*.47,-.32,-.03)],[.085,.055,.015],n=8,res=8)
    moos(F,[((-.32,-.03,1.36),.13),((.05,.0,1.43),.15),((.34,.02,1.37),.12),((-.52,0,1.22),.10)],2,('2f6a4a','7fd08a'))
    for i,x in enumerate((-.38,-.26,.30,.42)): F.add(tube([(x,-.03,1.14),(x+.01,-.04,1.08),(x-.008,-.03,1.03-.02*(i%2))],[(.030,.009),(.024,.008),(.002,.002)],n=6,res=6),('8fd89a','3f8a5a'))
    F.add(tube([(0,-.10,1.20),(0,-.12,1.13)],.008,n=3,res=5),'4a5160');F.add(tr(lathe([(0,0),(.060,.0),(.066,.018),(.050,.026)],8),(0,-.12,1.0)),GOLD,m='metall');F.add(tr(lathe([(.046,0),(.052,.05),(.040,.095)],8),(0,-.12,1.022)),('6af0ff','d8ffff'),m='licht');F.add(tr(lathe([(.060,0),(.050,.020),(.014,.045),(0,.047)],8),(0,-.12,1.105)),GOLD,m='metall')
    for x,y,s in((-.55,-.10,1.1),(.60,-.08,.9)): pilz(F,(x,y,.62),s,('1f9fb8','8ff4ff'),'dff6f2',None,'licht')
    return F
def gitter():
    """Fallgitter, halb heruntergelassen"""
    F=Ding('gitter')
    for x in(-.47,-.235,0,.235,.47): F.add(tr(box(.052,.052,1.50,.010,1),(x,0,1.96)),EISEN,m='metall');F.add(tr(lathe([(.045,0),(.052,-.04),(0,-.19)],6),(x,0,1.215)),('ff9a3a','9aa4b4'),m='metall',glatt=20)
    for z in(1.33,1.66,1.99,2.32): F.add(tr(box(1.16,.040,.060,.010,1),(0,-.02,z)),EISEN,m='metall')
    for z in(1.33,1.66,1.99):
        for x in(-.47,-.235,0,.235,.47): F.add(tr(sph(.030,1,.7,1,8,6),(x,-.045,z)),GOLD,m='metall')
    F.add(tr(prism([(math.sin(a)*.17,math.cos(a)*.20) for a in np.linspace(0,math.tau,9)[:-1]],.045,.012),(0,-.07,1.665)),('7c1d1a','d8392c'));F.add(tr(prism([(-.075,-.05),(.075,-.05),(.10,.07),(.045,.02),(0,.09),(-.045,.02),(-.10,.07)],.025,.006),(0,-.10,1.66)),GOLD,m='metall')
    for x in(-.42,.42): kette((x,0,2.70),(x,0,4.1),F=F,r=.045,d=.012)
    return F
# ---------------- Sammelsachen (Mitte im Nullpunkt) ----------------
def gold():
    F=Ding('gold');r,d=.205,.062;b=lathe([(0,d*.24),(r*.72,d*.24),(r*.78,d*.55),(r*.94,d*.55),(r,d*.3),(r,-d*.3),(r*.94,-d*.55),(r*.78,-d*.55),(r*.72,-d*.24),(0,-d*.24)],22);F.add(tr(b,(0,0,0),(90,0,0)),GOLD,m='metall',glatt=35,ziel=0)
    for k in(1,-1): F.add(tr(prism([(-.085,-.062),(.085,-.062),(.108,.060),(.050,.010),(0,.088),(-.050,.010),(-.108,.060)],.022,.006),(0,-k*.020,0)),('ffe27a','fff6c8'),m='metall',glatt=20)
    return F
def edelstein():
    F=Ding('edelstein');b,f=facetten(lathe([(0,-.22),(.11,-.07),(.215,.075),(.12,.17),(0,.17)],8),'8a0a56','ffb0e0');F.add(b,f,m='licht',glatt=5,ziel=0,richt=False);return F
def magnet():
    F=Ding('magnet');P=[(-.15,0,.20),(-.15,0,.0),(-.106,0,-.106),(0,0,-.15),(.106,0,-.106),(.15,0,0),(.15,0,.20)];b=tube(P[1:-1],[(.062,.050)]*5,n=17,res=8,up=(0,1,0));F.add(b,('a3122a','ff4a5c'),glatt=50)
    for k in(1,-1): F.add(tube([(k*.15,0,-.005),(k*.15,0,.085)],[(.062,.050)]*2,n=3,res=8,up=(0,1,0)),('d0223a','ff4a5c'),glatt=50);F.add(tube([(k*.15,0,.085),(k*.15,0,.185)],[(.066,.054)]*2,n=3,res=8,up=(0,1,0)),('b8c2d2','ffffff'),m='metall',glatt=50);F.add(tr(prism([(-.022,.0),(.006,.0),(-.006,.045),(.030,.045),(-.018,.13),(-.004,.066),(-.034,.066)],.02,.003),(k*.15,0,.205)),'9fe8ff',m='licht')
    return F
def goldregen():
    """zwei Münzen übereinander, dahinter ein Strahlenkranz"""
    F=Ding('goldregen');st=[(math.sin(i*math.pi/10)*(.27 if i%2==0 else .17),math.cos(i*math.pi/10)*(.27 if i%2==0 else .17)) for i in range(20)];F.add(tr(prism(st,.03,.005),(0,.055,0)),('ff8a1a','ffd24a'),m='licht',glatt=20)
    for x,z,y in((-.065,.050,.0),(.065,-.050,-.05)): r,d=.145,.055;F.add(tr(lathe([(0,d*.24),(r*.72,d*.24),(r*.78,d*.55),(r*.94,d*.55),(r,d*.3),(r,-d*.4)],20),(x,y,z),(90,0,0)),GOLD,m='metall',glatt=35);F.add(tr(prism([(-.06,-.044),(.06,-.044),(.076,.042),(.035,.007),(0,.062),(-.035,.007),(-.076,.042)],.018,.004),(x,y-.022,z)),'fff6c8',m='metall',glatt=20)
    return F
def schild():
    F=Ding('schild');U=[(-.18,.17),(0,.215),(.18,.17),(.185,0),(.12,-.13),(0,-.225),(-.12,-.13),(-.185,0)];F.add(prism(U,.060,.016,2),GOLD,m='metall',glatt=40);F.add(tr(prism([(x*.78,z*.78) for x,z in U],.075,.010,2)),('1a56c8','5ab4ff'),glatt=40)
    for k in(1,-1): F.add(tr(prism([(math.sin(i*math.pi/5)*(.085 if i%2==0 else .038),math.cos(i*math.pi/5)*(.085 if i%2==0 else .038)) for i in range(10)],.018,.004),(0,k*.040,0)),'fff6c8',m='licht',glatt=20)
    return F
def rakete():
    F=Ding('rakete');F.add(lathe([(0,-.20),(.088,-.20),(.100,-.14),(.100,.10),(.085,.115)],18,n=14),('c8231c','ff5a3c'),glatt=50);F.add(lathe([(.125,.10),(.120,.125),(.05,.25),(0,.31)],18),GOLD,m='metall',glatt=50)
    for z in(-.13,.06): F.add(tr(reifen_((.101,.101),.013,20,6),(0,0,z)),GOLD,m='metall',glatt=80)
    F.add(tr(prism([(math.sin(i*math.pi/5)*(.060 if i%2==0 else .027),math.cos(i*math.pi/5)*(.060 if i%2==0 else .027)) for i in range(10)],.02,.004),(0,-.100,-.035)),'fff6c8',glatt=20)
    for i in range(3): F.add(tr(prism([(.09,-.05),(.20,-.20),(.20,-.27),(.09,-.19)],.022,.005),(0,0,0),(0,0,90+120*i)),('1a56c8','5ab4ff'),glatt=30)
    F.add(lathe([(.060,-.20),(.072,-.26),(.045,-.34),(0,-.43)],10),('ffe066','ff7a1a'),m='licht',glatt=80);return F
def tor():
    """Runentor zwischen den Welten, 5,6 m breit"""
    F=Ding('tor');r=random.Random(2);ST=('4d5563','a3adba')
    for k in(1,-1):
        z=0
        for i,h in enumerate((.62,.52,.58,.50,.55)): b=.92-.05*i;q=stone(b,.95-.05*i,h*1.05,i+k*7+9,26,.07,1,.012);F.add(tr(q,(k*2.72,0,z+h/2),(0,0,r.uniform(-5,5))),ST,glatt=40,ziel=420);z+=h
        for i,z in enumerate((.62,1.18,1.72)): F.add(tr(prism([(-.07,-.13),(0,-.17),(.07,-.13),(.07,.02),(0,.14),(-.07,.02)],.03,.005),(k*2.72,-.50+.03*i,z)),('2ab8ff','c8f6ff'),m='licht')
    n=9
    for i in range(n): a=math.pi*(i+.5)/n;q=stone(.98,.86,1.02,40+i,26,.07,1,.012);F.add(tr(q,(math.cos(a)*2.72,0,2.72+math.sin(a)*1.9),(0,-math.degrees(a)+90,0)),ST,glatt=40,ziel=420);F.add(tr(prism([(-.05,-.09),(.05,-.09),(.05,.03),(0,.10),(-.05,.03)],.03,.004),(math.cos(a)*2.66,-.46,2.72+math.sin(a)*1.84),(0,-math.degrees(a)+90,0)),('2ab8ff','c8f6ff'),m='licht')
    F.add(tr(lathe([(0,.30),(.20,.12),(.20,-.12),(0,-.32)],6),(0,-.46,4.72)),('ff9a1a','fff0b0'),m='licht',glatt=10);moos(F,[((-2.9,-.2,2.75),.3),((2.5,-.25,3.3),.28),((1.2,-.2,5.05),.34),((-1.5,-.1,4.95),.30)],4)
    return F
# ---------------- Steinwächter ----------------
JW=dict(root=((0,0,0),(0,0,.1)),pelvis=((0,0,.55),(0,0,.7)),chest=((0,0,.72),(0,0,1.1)),head=((0,-.10,1.28),(0,-.10,1.6)))
for k,q in((1,'L'),(-1,'R')): JW.update({'uarm.'+q:((k*.36,0,1.14),(k*.46,0,.85)),'farm.'+q:((k*.46,0,.82),(k*.50,-.06,.5)),'thigh.'+q:((k*.17,0,.55),(k*.19,0,.33)),'shin.'+q:((k*.19,0,.33),(k*.20,0,.10)),'foot.'+q:((k*.20,0,.10),(k*.2,-.1,.05))})
VW=dict(pelvis='root',chest='pelvis',head='chest')
for q in 'LR': VW.update({'uarm.'+q:'chest','farm.'+q:'uarm.'+q,'thigh.'+q:'pelvis','shin.'+q:'thigh.'+q,'foot.'+q:'shin.'+q})
def waechter(art):
    A,B,LI,LI2,MO=dict(moos=(('3f5148','93a88c'),('566a58','b5c8a4'),'1ec8a0','c8fff0',('3c7a2a','9ad050')),wald=(('3a3048','8478a4'),('4c4060','a89cc8'),'2aa8ff','d0f4ff',('2f6a6a','6fd8c0')),glut=(('2c2228','6a5456'),('3c2c30','8a6a64'),'ff5a10','ffe080',None))[art]
    F=Ding('waechter_'+art,JW)
    def st(p,s,b,seed,rot=(0,0,0),f=A): q=box(*s,min(s)*.30,3);rough_(q,min(s)*.07,2./min(s)*.5,seed);F.add(tr(q,p,rot),f,b,glatt=62,ziel=230)
    def gl(p,q,r,b): F.add(tube([p,q],r,n=3,res=9),LI,b,m='licht',glatt=80)
    F.add(tr(sph(.20,1,.85,1.2,12,9),(0,0,.80)),LI,'chest',m='licht');st((0,.01,.60),(.44,.34,.24),'pelvis',1);st((0,.02,1.06),(.74,.50,.50),'chest',2,(6,0,0));st((-.17,-.20,1.10),(.33,.20,.34),'chest',3,(6,0,-6),B);st((.17,-.20,1.09),(.33,.20,.36),'chest',4,(6,0,7),B);st((0,.20,1.20),(.52,.28,.34),'chest',5,(-12,0,0),B);st((0,-.13,.80),(.30,.14,.20),'chest',6,(0,0,0),B)
    F.add(tr(lathe([(0,.13),(.085,.02),(.0,-.15)],4),(0,-.305,1.07),(0,0,0),(1,.45,1)),LI2,'chest',m='licht',glatt=10)
    # Kopf: schwere Braue, glühende Augen, Kiefer
    st((0,-.14,1.44),(.38,.34,.30),'head',7);st((0,-.30,1.525),(.42,.14,.11),'head',8,(10,0,0),B);st((0,-.25,1.315),(.32,.24,.12),'head',9,(0,0,0),B)
    for k in(1,-1): F.add(tr(box(.095,.05,.055,.014,1),(k*.090,-.315,1.440),(0,k*14,0)),LI2,'head',m='licht');st((k*.20,-.10,1.60),(.11,.13,.24),'head',11+k,(0,k*24,0),B)
    F.add(tr(box(.20,.03,.022,.005),(0,-.345,1.365)),LI,'head',m='licht')
    for k in(1,-1):
        q='L' if k>0 else 'R';st((k*.43,0,1.20),(.36,.38,.32),'uarm.'+q,20+k,(0,k*16,0));st((k*.45,0,1.37),(.24,.28,.12),'uarm.'+q,22+k,(0,k*20,0),B);gl((k*.43,0,1.1),(k*.47,0,.80),.085,'uarm.'+q);st((k*.455,0,.93),(.21,.23,.17),'uarm.'+q,24+k,(0,0,0),B)
        gl((k*.465,0,.84),(k*.50,-.05,.55),.080,'farm.'+q);st((k*.495,-.03,.67),(.29,.31,.27),'farm.'+q,26+k,(-8,0,0));st((k*.51,-.07,.44),(.30,.30,.20),'farm.'+q,28+k,(0,0,0),B)
        for i in range(3): st((k*(.42+.085*i),-.20,.40),(.080,.13,.15),'farm.'+q,30+i+k*3,(14,0,0))
        gl((k*.17,0,.58),(k*.19,0,.33),.085,'thigh.'+q);st((k*.185,-.01,.44),(.23,.25,.18),'thigh.'+q,40+k,(0,0,0),B);gl((k*.19,0,.33),(k*.20,0,.12),.075,'shin.'+q);st((k*.195,0,.25),(.25,.27,.17),'shin.'+q,42+k);st((k*.20,-.06,.075),(.29,.40,.14),'foot.'+q,44+k,(0,0,0),B)
    if MO:
        r=random.Random(3)
        for p,s,b in(((-.44,0,1.44),.15,'uarm.R'),((.1,.20,1.38),.17,'chest'),((-.14,.22,1.37),.13,'chest'),((.03,-.10,1.60),.13,'head'),((.50,-.02,.82),.08,'farm.L')): q=tr(sph(s,1,.95,.42,10,7),p);rough_(q,s*.22,2.6,2);F.add(q,MO,b,glatt=80)
    else:
        for x,y,h in((-.14,.24,.26),(.06,.28,.36),(.20,.22,.22)): F.add(tr(lathe([(.075,-.05),(.060,h*.6),(0,h)],6),(x,y,1.32),(-24,x*60,0)),A,'chest',glatt=20);F.add(tr(lathe([(.066,h*.30),(.066,h*.30+.03)],6),(x,y,1.32),(-24,x*60,0)),LI,'chest',m='licht',glatt=20)
    return F
WER={f.__name__:f for f in(kessel,stamm,querstamm,stachel,balken,ast,gitter,gold,edelstein,magnet,goldregen,schild,rakete,tor)}
GOL=('moos','wald','glut')
def rig_w(o,clips=True): a=rig(JW,VW);o.parent=a;m=o.modifiers.new('a','ARMATURE');m.object=a;bewegung.alle(a,JW,VW,bewegung.WAECHTER,[(0,.13,-.1),(0,-.25,-.1)]);bewegung.pose(a,None);return a
if __name__=='__main__':
    L=[a for a in sys.argv[1:] if a!='bild'];L=[*WER,*GOL] if L==['alle'] else L
    for n in L:
        leer();F=waechter(n) if n in GOL else WER[n]();o=F.eins();ao_rein(o,.7,.30);print(F.name,sum(len(p.vertices)-2 for p in o.data.polygons),'Dreiecke')
        if n in GOL: rig_w(o)
        raus(F.name,clips=n in GOL)
        if 'bild' in sys.argv:
            lo=np.array([v.co for v in o.data.vertices]);a,b=lo.min(0),lo.max(0);c=(a+b)/2
            if n in('balken','gitter'): c[2]=1.6;b[2]=2.1;a[2]=1.
            s=max(b-a)*1.75+.1;zeig(F.name,[((c[0]-s*.35,c[1]-s,c[2]+s*.35),tuple(c))],(360,360),proben=10)
