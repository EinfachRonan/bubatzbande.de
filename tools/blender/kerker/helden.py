# Die Bubatzbande im wuchtigen Heldenstil. Aufruf: python3 helden.py <name> [nur]
from wucht import *
from bande2 import wolfskopf
def doener(F,g,gr,gross=1.):
    r=random.Random(6);A=[]
    for i in range(6):
        z=.25+.112*i;R_=(.098,.112,.106,.110,.098,.074)[i]*gross;T_=Ton((-.16,-.16,-.09),(.16,.16,.09),.0070);T_.plus(ell((0,0,0),(R_,R_*.97,.062)),0)
        for j in range(6): a=j/6*math.tau+r.uniform(-.3,.3);T_.plus(ell((math.sin(a)*R_*.74,math.cos(a)*R_*.74,r.uniform(-.018,.018)),(.046,.046,.036),(r.uniform(-25,25),r.uniform(-25,25),0)),.018)
        T_.rau(.0030,.014,i);A.append(tr(T_.netz(1),(0,0,z),(r.uniform(-6,6),r.uniform(-6,6),r.uniform(0,360))))
    F.add(g(join(*A)),'fleisch',gr,ang=75);F.add(g(join(*[tr(lathe([(0,-.007),(.088*gross,-.007),(.096*gross,0),(.088*gross,.007),(0,.007)],16),(.008*(-1)**i,.006,.306+.112*i),(5*(-1)**i,4,0)) for i in(0,2,4)])),'nass',gr,tint=(.20,.46,.05));F.add(g(join(*[tr(lathe([(0,-.007),(.086*gross,-.007),(.092*gross,0),(.086*gross,.007),(0,.007)],16),(.006*(-1)**i,-.006,.306+.112*i),(-5*(-1)**i,4,0)) for i in(1,3)])),'nass',gr,tint=(.78,.16,.07))
    F.add(g(lathe([(.016,.10),(.016,.92),(.030,.935),(.024,1.02),(.0,1.20)],8)),'platte_',gr,tint=(.52,.52,.56),ang=25)
    F.add(g(join(lathe([(0,-.165),(.030,-.160),(.042,-.135),(.030,-.108),(.020,-.10)],10),lathe([(.024,.085),(.060,.095),(.092,.120),(.096,.140),(.074,.158),(.030,.165)],12),*[tr(prism([(-.020,.0),(.020,.0),(.014,.055),(0,.100),(-.014,.055)],.020,.004,2),(math.sin(a)*.090,-math.cos(a)*.090,.128),(0,0,math.degrees(a))) for a in np.linspace(0,math.tau,5)[:-1]])),'bronze',gr,tint=HGOLD,ang=30);F.add(g(lathe([(0,-.11),(.027,-.11),(.030,0),(.027,.09),(0,.09)],12,n=8)),'ledern',gr,tint=(.10,.035,.02))
def artur():
    """Artur King Kebab: Wolfskönig, roter Umhang mit dicker Goldkante, Pelzkragen, Zackenkrone, riesiger Dönerspieß"""
    F=Fein('artur',1.0);rig(F,JW);ROT=(.34,.016,.018);DR=(.16,.010,.014);ST=(.105,.055,.040);BR=(.15,.082,.048);G=HGOLD
    t,M=wolfskopf(F,(0,-.035,1.800),1.46,seed=2,wucht=True,rueck=(.105,.098,.104),hell=(.56,.52,.48));krone2(F,M,(0,.026,.090),.066,.066,.088,8,G,kipp=(-10,0,0))
    K=rumpf2();F.add(K.netz(1),'tuch','chest',tint=(.05,.014,.016),wf=rumpf_w,ang=75);T,BV=brust(F,tint=ST);kragen2(F,.135,1.545,.030,.024,G)
    p,n=aufprall(BV,(0,-1,1.355),(0,1,0));emblem(F,p+n*.004 if n.y<0 else p-n*.004,.078,(1.,.10,.04),G,blatt_=6)
    for k in(1,-1):   # breite Zierleisten auf der Brust
        L=[];N_=[]
        for x,z in((.045,1.095),(.105,1.165),(.165,1.260),(.205,1.350)):
            q,m_=aufprall(BV,(k*x,-1,z),(0,1,0))
            if q: L.append(q);N_.append(m_ if m_.y<0 else -m_)
        F.add(leiste(L,N_,.011,.010),'bronze','chest',tint=G,wf=rumpf_w,ang=34)
    guertel2(F,.212,.172,1.045,.070,.036,.026,G);F.add(raute((0,-.205,1.005),(0,-1,0),.070,.095,.028)[0],'glut','pelvis',tint=(1.,.10,.04),ang=25)
    schurz(F,[(12,66,1.,.012),(-66,-12,1.,.012),(62,120,.80,.0),(-120,-62,.80,.0)],ST,G,l=.31);schurz(F,[(-15,15,1.18,-.012),(125,235,1.1,.0)],ROT,G,'tuch',l=.36,sp=.05)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.055,.018,.018));schiene(F,k,ST,G);knie(F,k,ST,G);stiefel2(F,k,ST,G);arm2(F,k,tint=(.13,.012,.016));s,e,w=[paar(JW[x],k) for x in('sh','el','wr')];ring2(F,s,e,.80,.100,'uarm.'+q,tint=G);armschiene(F,k,ST,G);faust2(F,k,(.125,.115,.120),'zotte');schulter2(F,k,ST,G)
        x,y,z=paar(JW['ha'],k);F.add(join(*[tube([(x-k*.030,y+(-.055+i*.037),z-.030),(x-k*.056,y+(-.055+i*.037),z-.016),(x-k*.060,y+(-.055+i*.037),z+.014)],[.013,.010,.001],n=7,res=7) for i in range(4)]),'horn','hand.'+q,tint=(.05,.045,.045))
    # Umhang liegt hinter den Schulterplatten
    prof=[(1.520,.200,.165,.030),(1.470,.300,.215,.030),(1.38,.345,.240,.035),(1.12,.370,.275,.045),(.80,.400,.310,.06),(.48,.445,.350,.07),(.20,.500,.400,.08)];pt=umhang2(F,prof,lambda t:78+16*t,lambda t:282-16*t,ROT,G,am=.060,fal=(5,.5),th=.020,b=.024,d=.016,wf=mantel_w(1.45,.0))
    # Pelzkragen aus dicken Zotten
    L=[];r=random.Random(3)
    for lage,(rx,ry,z,l,b) in enumerate(((.235,.190,1.540,.150,.056),(.175,.150,1.600,.125,.050))):
        n_=12-lage*2
        for i in range(n_):
            a=math.radians(40+18*lage+i*((280-36*lage)/(n_-1)));d=Vector((math.sin(a),-math.cos(a),0));p=Vector((d.x*rx,.02+d.y*ry,z-.030*max(0,math.cos(a))));L.append(([p-d*.05+Vector((0,0,.012)),p+Vector((0,0,.022)),p+d*l*.55+Vector((0,0,-.012)),p+d*l*.80+Vector((r.uniform(-.015,.015),0,-l*.62))],b))
    zotten(F,L,'zotte','chest',[BR,(.22,.125,.072),(.115,.062,.038)],3)
    for k in(1,-1): F.add(tr(lathe([(0,.026),(.022,.024),(.028,.012),(.050,.012),(.056,.022),(.068,.018),(.070,.0),(0,-.004)],20),(k*.150,-.185,1.475),(78,0,k*22)),'bronze','chest',tint=G,ang=34)
    doener(F,griff(F),'grip.R',1.05);return F
from bande1 import wuchs,kappe_haar
from bande3 import auf_mantel
JN=dict(JW,hip=(.118,0,.95),knee=(.150,-.03,.54),ank=(.172,.02,.13),toe=(.19,-.16,.04),sh=(.245,.01,1.46),el=(.355,.04,1.16),wr=(.430,-.03,.89),ha=(.452,-.06,.785))   # schlank
JF=dict(JW,sh=(.350,.01,1.47),el=(.490,.045,1.14),wr=(.575,-.03,.85),ha=(.600,-.06,.735),hip=(.145,0,.92),knee=(.190,-.03,.52),ank=(.220,.02,.13))   # Schmied
JB=dict(JW,sh=(.290,.01,1.45),el=(.420,.04,1.14),wr=(.505,-.03,.87),ha=(.530,-.06,.76),hip=(.145,0,.92),knee=(.180,-.03,.52),ank=(.205,.02,.13))   # Bauch
def maehne(F,M,farben,W,seed=1,m='zotte',bone='head',wf=None):
    """Frisur aus wenigen großen Büscheln: W = [(az,el,l,fluss(p,q),heben,b)]"""
    r=random.Random(seed);G={}
    for i,(az,el,l,f,he,b) in enumerate(W):
        P=wuchs(az,el,l,f,he,.45,7,1.05);up=(P[0]-Vector((0,.016,.034))).normalized();A=lambda n,res:tube(P,[(b*x,b*x*.55) for x in(.75,1.08,1.12,1.,.78,.46,.03)],n=n,res=res,up=tuple(up));G.setdefault(farben[r.randrange(len(farben))],[]).append((A(13,9),A(7,5)))
    for c,X in G.items(): F.add(M(join(*[x[0] for x in X])),m,bone,tint=c,ang=80,wf=wf,leicht=M(join(*[x[1] for x in X])))
def bart_(F,M,L,farben,seed=1,wf=None): zotten(F,L,'zotte','head',farben,seed,M,wf=wf or (lambda c:{'head':.5,'jaw':.5}))
def hut_mantel(F,z=1.50,rx=.205,ry=.175,b=.055,tint=(.03,.03,.04),m='tuch',hinten=.02):
    """zurückgeschlagene Kapuze als dicker Wulst"""
    T=Ton((-.36,-.32,1.30),(.36,.36,1.74),.0095);T.plus(seil_([(.075,-ry-.015,z-.085),(rx*.80,-ry*.55,z-.02),(rx,.02,z+.015),(rx*.72,ry*.80,z+.045),(0,ry+hinten,z+.06),(-rx*.72,ry*.80,z+.045),(-rx,.02,z+.015),(-rx*.80,-ry*.55,z-.02),(-.075,-ry-.015,z-.085)],[b*.45,b*.85,b,b*1.15,b*1.3,b*1.15,b,b*.85,b*.45]),0);T.drauf(lambda P:.006*np.sin(np.arctan2(P[...,0],P[...,1])*9+P[...,2]*30));F.add(T.netz(1),m,'chest',tint=tint,ang=75)
def scheibe(F,x,y,z,r,tint=HGOLD,k=0,licht=None,bone='chest'):
    F.add(tr(lathe([(0,r*.40),(r*.36,r*.36),(r*.46,r*.20),(r*.76,r*.20),(r*.84,r*.36),(r,r*.28),(r*1.02,0),(0,-.004)],22),(x,y,z),(80,0,k)),'bronze',bone,tint=tint,ang=34)
    if licht: F.add(tr(sph(r*.38,1,1,.7,14,9),(x,y-r*.36,z),(80,0,k)),'glut',bone,tint=licht)
def rock2(F,L,tint,rand,l,m='tuch',rx=.205,ry=.170,zo=1.03,raus=.14,sp=.05,b=.015,mr='bronze'): schurz(F,L,tint,rand,m,rx,ry,zo,l,raus,sp,b,.013,mr)
def haende(F,k,J,tint,m='hautm',g=1.45,offen=False): faust(F,k,J,g,m,tint,offen,.0056)
def kristall_(l,b,s=6): return lathe([(0,0),(b*.72,l*.10),(b,l*.42),(b*.80,l*.68),(0,l)],s)
def mollymann():
    """Mr. Mollymann: Kristallmagier mit großer Lockenpracht, Sternenumhang, weiten Ärmeln und Stab mit violettem Riesenkristall"""
    F=Fein('mollymann',.97);J=JN;rig(F,J);HA=(.70,.38,.235);HB=(.125,.048,.018);BL=(.020,.062,.26);DB=(.018,.030,.115);VI=(.42,.10,1.);G=HGOLD;c=(0,-.030,1.745)
    t,M=kopf(F,c=c,s=1.42,ton=HA,auge=(.115,.045,.018),brauen=(.055,.024,.012),mund='lach',lid=.0215,brauform=(.75,4),kiefer=.95,kinn=.95,braue=.7,braudick=1.4,wange=1.15);r=random.Random(3);kappe_haar(F,M,HB,1.10,lambda x,y,z:-(z-.050+np.clip(y+.055,0,1)*1.25-np.abs(x)*.15));Gk={}
    n=0;Q=[]
    while n<900:   # dicke Schnecken-Locken
        n+=1;az=r.uniform(-180,180);el=r.uniform(-42 if abs(az)>88 else 6 if abs(az)>62 else 34,90);a,e=math.radians(az),math.radians(el);d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));p=Vector((d.x*.100,.016+d.y*.116,.036+d.z*.106))
        if any((p-q).length<.040 for q in Q): continue
        Q.append(p);u=d.orthogonal().normalized();v=d.cross(u);w=r.uniform(0,6.28);s=r.choice((-1,1));R0=r.uniform(.021,.026);P=[p+(u*math.cos(w+s*q*1.55*math.tau)+v*math.sin(w+s*q*1.55*math.tau))*R0*(1-.80*q)+d*(-.004+.026*q) for q in np.linspace(0,1,13)];b=R0*.46;Gk.setdefault((HB,(.21,.085,.030),(.078,.030,.014))[r.randrange(3)],[]).append((tube(P,[b*.6]+[b]*11+[b*.6],n=26,res=8),tube(P[::2],[b*.7]+[b]*5+[b*.6],n=10,res=5)))
    for f,X in Gk.items(): F.add(M(join(*[x[0] for x in X])),'zotte','head',tint=f,ang=80,leicht=M(join(*[x[1] for x in X])))
    K=rumpf2(.86,.95,.95);F.add(K.netz(1),'tuch','chest',tint=DB,wf=rumpf_w,ang=75);T,BV=brust(F,.86,.95,.95,tint=(.060,.055,.125),dick=.012,unten=1.02);kragen2(F,.125,1.545,.030,.024,G,dip=.03);p,q=aufprall(BV,(0,-1,1.30),(0,1,0));F.add(raute(p+Vector((0,-.012,0)),(0,-1,.05),.115,.175,.038)[0],'glut','chest',tint=(.05,.16,1.),ang=25);F.add(raute(p+Vector((0,-.012,0)),(0,-1,.05),.115,.175,.038,rand=.018)[1],'bronze','chest',tint=G,ang=34)
    guertel2(F,.190,.160,1.035,.06,.032,.024,G);rock2(F,[(14,74,1.,.0),(-74,-14,1.,.0),(82,140,1.,.0),(-140,-82,1.,.0),(148,212,1.,.0)],BL,G,.62,rx=.190,ry=.158,raus=.20,sp=.05);rock2(F,[(-13,13,1.,-.010)],DB,G,.60,rx=.190,ry=.160,raus=.17,sp=.06)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.035,.030,.055),J=J,r=(.098,.076,.080,.060));stiefel2(F,k,(.085,.038,.022),G,'ledern',J);e,w=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));arm2(F,k,tint=DB,r=(.080,.068,.055),J=J);D=achse(e,w);l=(e-w).length
        S=um(lambda v:.078+.075*v**1.5,lambda v:.078+.075*v**1.5,-180,180,l*1.02,lambda u:-.030-.075*(.5-.5*math.cos((u*2-1)*math.pi)),0.,D);setz(F,platte(S,36,12,.012,'u',.017,.014,e.lerp(w,.5),True),'farm.'+q,BL,G,'tuch');haende(F,k,J,HA,g=1.35,offen=k>0);schulter2(F,k,(.060,.055,.125),G,J=J,r=(.125,.135,.120),kipp=24,sp=.04,b=.018,d=.015)
    prof=[(1.500,.155,.145,.03),(1.440,.235,.190,.03),(1.35,.285,.220,.03),(1.10,.325,.265,.045),(.78,.365,.300,.06),(.46,.420,.350,.07),(.18,.480,.410,.08)];w=mantel_w(1.45,.0);pt=umhang2(F,prof,lambda t:74+12*t,lambda t:286-12*t,BL,G,am=.060,fal=(5,.5),wf=w);hut_mantel(F,tint=(.026,.075,.30),rx=.185,ry=.165);A=[];Q=[]
    stern=lambda r1,z=5,d=.012:prism([((r1 if i%2==0 else r1*.42)*math.sin(i*math.pi/z),(r1 if i%2==0 else r1*.42)*math.cos(i*math.pi/z)) for i in range(z*2)],d)
    for i in range(500):
        u,v=r.uniform(.05,.95),r.uniform(.16,.90);p=pt(u,v)
        if all((p-x).length>.135 for x in Q): Q.append(p);n=(pt(min(1,u+.02),v)-pt(max(0,u-.02),v)).cross(pt(u,min(1,v+.02))-pt(u,max(0,v-.02))).normalized();n=n if n.dot(Vector((p.x,p.y-.02,0)))>0 else -n;b=stern(.036 if len(Q)%3 else .024,d=.020);b.transform(Matrix.Translation(p+n*.018)@n.to_track_quat('-Y','Z').to_matrix().to_4x4()@Matrix.Rotation(r.uniform(0,2),4,'Y'));A.append(b)
    F.add(join(*A),'bronze','cape1',tint=(.85,.52,.15),wf=w,ang=30,dec=2.)
    for k in(1,-1): scheibe(F,k*.100,-.190,1.435,.040,G,k*18)
    g=griff(F);gr='grip.R';F.add(g(tube([(0,0,-.72),(.008,0,-.3),(0,0,.1),(-.006,0,.40),(0,0,.58)],[.018,.022,.021,.024,.030],n=24,res=10)),'ledern',gr,tint=(.17,.080,.038));F.add(g(join(*[tube([(math.sin(a)*.026,-math.cos(a)*.026,.50),(math.sin(a)*.105,-math.cos(a)*.105,.60),(math.sin(a)*.125,-math.cos(a)*.125,.73),(math.sin(a)*.075,-math.cos(a)*.075,.88)],[(.020,.016),(.024,.018),(.019,.014),(.003,.003)],n=16,res=8) for a in(0,1.571,3.142,4.712)],*[lathe([(.022,z-.022),(.036,z-.014),(.036,z+.014),(.022,z+.022)],14) for z in(.50,.13,-.13)],tr(lathe([(0,-.075),(.020,-.045),(.030,-.01),(.022,.03)],10),(0,0,-.70)))),'bronze',gr,tint=G,ang=34)
    F.add(g(join(tr(kristall_(.46,.076),(0,0,.555)),*[tr(kristall_(l,b,5),(math.sin(a)*.030,-math.cos(a)*.030,.57),(math.cos(a)*w_,math.sin(a)*w_,20*a)) for a,l,b,w_ in((.6,.22,.034,26),(2.5,.26,.036,22),(4.3,.19,.032,30))])),'glut',gr,tint=VI,ang=18);p=paar(J['ha'],1);F.add(join(tr(kristall_(.15,.034),(p[0]-.02,p[1]-.16,p[2]-.03),(14,10,0)),tr(kristall_(.08,.018,5),(p[0]+.055,p[1]-.17,p[2]-.01),(-10,20,0))),'glut','grip.L',tint=VI,ang=18);return F
def fokuhila():
    """Fokuhilamann: Schmied, riesiger Oberkörper, nackte Muskelarme, Lederschürze mit Stahlrand, blonder Fokuhila, Schmiedehammer mit Glut"""
    F=Fein('fokuhila',1.05);J=JF;rig(F,J);HA=(.68,.355,.205);BL=(.68,.40,.095);ST=(.095,.090,.092);RO=(.42,.185,.062);AP=(.235,.095,.034);LI=(1.,.30,.03);c=(0,-.035,1.770)
    t,M=kopf(F,c=c,s=1.44,ton=HA,auge=(.20,.13,.05),brauen=(.36,.18,.040),bart=(.50,.29,.12),stoppel=.35,mund='lach',lid=.0092,brauform=(-.55,-10),kiefer=1.12,kinn=1.20,nase=1.04,braue=1.4,braudick=1.5);kappe_haar(F,M,BL);r=random.Random(8);W=[]
    for az,el in[(a,e) for e,L in((33,(-64,-44,-24,-6,12,30,48,66)),(50,(-80,-56,-32,-10,12,34,58,82)),(68,(-110,-70,-35,0,35,70,110)),(84,(-120,0,120))) for a in L]: a=math.radians(az);W.append((az,el,r.uniform(.13,.17),lambda p,q,a=a,el=el,w=r.uniform(-.35,.35):(math.sin(a)*.55+.25+w,.85,(.45 if el<45 else .15)-1.6*q),.50 if el<45 else .28,.028))
    for az,el in[(a,e) for e,L in((48,(98,130,160,190,220,262)),(30,(76,102,130,160,190,220,248,284)),(12,(84,108,136,164,192,220,248,276))) for a in L]: a=math.radians(az);W.append((az,el,.17,lambda p,q,a=a:(math.sin(a)*.15,.30,-1.),.30,.032))
    maehne(F,M,[BL,(.82,.54,.17),(.52,.28,.055)],W,2);W=[]
    for i,(az,el) in enumerate([(a,e) for e,L in((6,(112,138,164,190,216,244)),(-18,(125,155,185,215,240))) for a in L]): a=math.radians(az);W.append((az,el,.27,lambda p,q,a=a,i=i:(math.sin(a)*(.25+1.2*max(0,q-.6)),.35+1.2*max(0,q-.6),-1.+1.8*max(0,q-.65)),.32,.036))
    maehne(F,M,[BL,(.82,.54,.17),(.52,.28,.055)],W,3,wf=lambda c:{'head':1} if c.z>1.66 else {'head':max(0,(c.z-1.48)/.18),'chest':1-max(0,(c.z-1.48)/.18)})
    K=rumpf2(1.22,1.12,1.06);F.add(K.netz(1),'tuch','chest',tint=(.040,.032,.032),wf=rumpf_w,ang=75);T,BV=brust(F,1.22,1.12,1.06,tint=ST,dick=.015,hals=.13,unten=1.12);kragen2(F,.150,1.555,.036,.028,RO,dip=.02)
    aw=lambda c:rumpf_w(c) if c.z>.95 else {'pelvis':max(.25,1-(.95-c.z)*1.7),'thigh.'+('L' if c.x>0 else 'R'):min(.75,(.95-c.z)*1.7)};S=um(lambda v:L_(.232,.262,v),lambda v:.218+.10*v**1.4,lambda v:0,0,0)if 0 else None
    def Sf(u,v):
        z=L_(1.385,.47,v)-.05*(1-abs(u*2-1))*(v**3);h=min(1,max(0,(1.17-z)/.12));w=math.radians(L_(37,66,h))*(u*2-1);rx=L_(.255,.235,min(1,max(0,(1.38-z)/.3)))+.14*max(0,1.0-z);ry=.232+.15*max(0,1.0-z);return Vector((math.sin(w)*rx,-math.cos(w)*ry,z))
    setz(F,platte(Sf,28,40,.016,'ourl',.020,.016,Vector((0,0,.95))),'chest',AP,ST,'ledern','platte_',wf=aw);emblem(F,(0,-.250,1.235),.070,LI,RO,blatt_=6,spitz=True)
    for k in(1,-1):
        P=[];N_=[]
        for x,y0,z in((.130,-1,1.375),(.150,-1,1.44),(.165,-1,1.50)):
            p,n=aufprall(BV,(k*x,y0,z),(0,1,0))
            if p: P.append(p);N_.append(n if n.y<0 else -n)
        for y in(-.06,.0,.07):
            p,n=aufprall(BV,(k*.165,y,2),(0,0,-1))
            if p: P.append(p);N_.append(Vector((0,0,1)))
        F.add(leiste(P,N_,.030,.016),'ledern','chest',tint=(.115,.048,.022),ang=34);scheibe(F,k*.130,-.238,1.375,.036,RO,k*10)
    guertel2(F,.232,.232,1.01,.0,.038,.024,(.095,.042,.022),'ledern',cy=-.005);F.add(leiste([(-.055,-.250,.965),(-.055,-.250,1.055),(.055,-.250,1.055),(.055,-.250,.965)],[(0,-1,0)]*4,.014,.022,True),'bronze','pelvis',tint=RO,ang=34);schurz(F,[(80,130,.8,.0),(-130,-80,.8,.0),(140,220,.8,.0)],ST,RO,rx=.225,ry=.185,l=.28)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.060,.045,.038),J=J,r=(.130,.098,.104,.072));schiene(F,k,ST,RO,J=J,r=.116);knie(F,k,ST,RO,J=J);stiefel2(F,k,ST,RO,J=J,g=1.10);arm2(F,k,'hautm',HA,(.104,.092,.074),J,1.6);s,e,w=[paar(J[x],k) for x in('sh','el','wr')];armschiene(F,k,(.085,.040,.024),RO,'ledern',J,.120,.094);ring2(F,s,e,.70,.118,'uarm.'+q,.024,.012,(.085,.040,.024),'ledern');faust2(F,k,(.075,.036,.022),'ledern',1.75,J)
        schulter2(F,k,ST,RO,J=J,r=(.185,.190,.180),kipp=22,sp=.03,b=.024,d=.020);c0=Vector(paar(J['sh'],k));Mn=Matrix.Translation(c0+Vector((k*.03,0,.02)))@Matrix.Rotation(math.radians(k*22),4,'Y');F.add(join(*[(lambda b:(b.transform(Mn),b)[1])(tr(sph(.020,1,1,.8,12,8),(k*.178*math.cos(math.radians(a))*math.sin(1.25),.188*math.sin(math.radians(a))*math.sin(1.25),.180*math.cos(1.25)))) for a in(-60,-20,20,60)]),'bronze','uarm.'+q,tint=RO,ang=60)
    g=griff(F);gr='grip.R';F.add(g(lathe([(0,-.34),(.034,-.34),(.040,-.31),(.030,-.26),(.028,.1),(.032,.40),(.036,.62)],14,n=20)),'ledern',gr,tint=(.150,.070,.032));F.add(g(join(*[lathe([(.028,z-.024),(.044,z-.016),(.044,z+.016),(.028,z+.024)],14) for z in(-.16,.14,.50)])),'bronze',gr,tint=RO,ang=34);F.add(g(tr(box(.36,.225,.225,.022,3),(0,0,.67))),'platte_',gr,tint=ST,ang=34)
    for s in(-1,1): F.add(g(tr(box(.085,.285,.285,.030,3),(s*.205,0,.67))),'platte_',gr,tint=(.13,.125,.125),ang=34);F.add(g(leiste([(s*.158,y,z+.67) for y,z in((-.134,-.134),(.134,-.134),(.134,.134),(-.134,.134))],[(0,y,z) for y,z in((-1,-1),(1,-1),(1,1),(-1,1))],.018,.020,True)),'bronze',gr,tint=RO,ang=34);F.add(g(tr(raute((0,0,0),(0,-1,0),.13,.15,.030)[0],(0,s*0+(-.114 if s<0 else .114),.67),(0,0,0 if s<0 else 180))),'glut',gr,tint=LI,ang=25)
    return F
def nille():
    """Kleine Nille: schlanker Schurke mit Kapuze, schwarzem Zottelhaar, Lederschichten und zwei krummen Klingen mit türkisem Licht"""
    F=Fein('nille',.96);J=JN;rig(F,J);HA=(.54,.285,.170);B=(.0065,.0065,.009);LE=(.105,.050,.027);DL=(.050,.028,.020);TU=(.022,.045,.050);G=(.52,.30,.12);LI=(.03,.95,.85);c=(0,-.035,1.745)
    t,M=kopf(F,c=c,s=1.40,ton=HA,auge=(.16,.075,.025),brauen=(.012,.009,.009),bart=(.045,.028,.020),stoppel=.85,mund='grins',lid=.0088,brauform=(-.75,-13),kiefer=1.06,kinn=1.10,nase=1.03,braue=1.35,braudick=1.5,wange=1.1);kappe_haar(F,M,B);r=random.Random(5);W=[]
    for az,el in[(a,e) for e,L in((34,(-64,-44,-24,-4,16,36,56)),(50,(-80,-56,-32,-8,16,40,62,84)),(68,(-110,-70,-30,10,50,90,130)),(84,(-120,0,120))) for a in L]: a=math.radians(az);W.append((az,el,r.uniform(.12,.18),lambda p,q,a=a,el=el,w=r.uniform(-.55,.55):(math.sin(a)*.65+.25+w,.80,(.55 if el<45 else .30)-1.5*q),.54 if el<45 else .36,.023))
    for az,el in[(a,e) for e,L in((48,(98,130,160,190,220,262)),(28,(76,100,126,152,178,204,230,258,284)),(10,(84,110,136,162,188,214,240,274)),(-8,(110,140,170,200,230))) for a in L]: a=math.radians(az);W.append((az,el,r.uniform(.14,.19),lambda p,q,a=a:(math.sin(a)*(.25+1.4*max(0,q-.55)),.55+1.*max(0,q-.55),-1.+1.1*max(0,q-.6)),.36,.027))
    W.append((-20,36,.15,lambda p,q:(-.8+.3*q,-.5+.3*q,.5-2.4*q),.75,.015));maehne(F,M,[B,(.010,.010,.015),(.0045,.0045,.006)],W,2)
    bart_(F,M,[([(x,-.100+abs(x)*.5,-.088),(x*.95,-.108+abs(x)*.5,-.104),(x*.8,-.106+abs(x)*.5,-.122),(x*.5,-.098,-.146)],.013) for x in(-.024,-.008,.008,.024)],[(.016,.012,.012)])
    K=rumpf2(.86,.92,.90);F.add(K.netz(1),'tuch','chest',tint=TU,wf=rumpf_w,ang=75);T,BV=brust(F,.86,.92,.90,tint=LE,m='ledern',dick=.012,unten=1.04)
    for z0,z1,t_ in((1.46,1.10,DL),(1.30,1.02,(.075,.038,.023))):   # Riemen quer
        P=[];N_=[]
        for u in np.linspace(0,1,14):
            p,n=aufprall(BV,(L_(-.20,.19,u),-1,L_(z0,z1,u)),(0,1,0))
            if p: P.append(p);N_.append(n if n.y<0 else -n)
        F.add(leiste(P,N_,.024,.014),'ledern','chest',tint=t_,wf=rumpf_w,ang=34)
    p,n=aufprall(BV,(-.035,-1,1.315),(0,1,0));emblem(F,p+Vector((0,-.018,0)),.045,LI,G,blatt_=5,spitz=False);guertel2(F,.182,.152,1.035,.03,.034,.020,DL,'ledern');F.add(leiste([(-.045,-.180,.985),(-.045,-.180,1.055),(.045,-.180,1.055),(.045,-.180,.985)],[(0,-1,0)]*4,.012,.018,True),'bronze','pelvis',tint=G,ang=34);rock2(F,[(20,75,1.,.0),(-75,-20,1.,.0),(85,150,1.25,.0),(-150,-85,1.25,.0)],DL,LE,.27,'ledern',.182,.150,1.02,.09,.07,.014,'ledern')
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.034,.034,.040),J=J,r=(.098,.076,.080,.060));schiene(F,k,LE,G,'ledern',J,.094);knie(F,k,LE,G,'ledern',J,.15,.20,.04);stiefel2(F,k,DL,G,'ledern',J,.94);arm2(F,k,tint=TU,r=(.076,.066,.054),J=J);s,e,w=[paar(J[x],k) for x in('sh','el','wr')];armschiene(F,k,LE,G,'ledern',J,.092,.070,.05,.014);ring2(F,e,w,.55,.092,'farm.'+q,.013,.010,DL,'ledern');faust2(F,k,DL,'ledern',1.30,J)
        if k<0: schulter2(F,k,LE,G,'ledern',J,(.140,.150,.140),24,.045,.018,.015);schulter2(F,k,DL,G,'ledern',J,(.112,.122,.105),12,.03,.015,.013,hoch=.060)
    prof=[(1.480,.180,.160,.02),(1.40,.230,.195,.02),(1.15,.250,.225,.03),(.90,.280,.255,.05),(.66,.320,.295,.07)];umhang2(F,prof,lambda t:100+16*t,lambda t:260-16*t,(.024,.030,.038),DL,am=.05,fal=(4,.5),mr='ledern',wf=mantel_w(1.45,.0));hut_mantel(F,1.495,.180,.160,.060,(.034,.044,.052),hinten=.035)
    T=Ton((-.24,-.27,1.36),(.24,.24,1.64),.008);T.plus(seil_([(.0,-.165,1.475),(.130,-.10,1.505),(.150,.03,1.53),(0,.13,1.55),(-.150,.03,1.53),(-.130,-.10,1.505),(.0,-.165,1.475)],[.040]*7),0);T.drauf(lambda P:.005*np.sin(P[...,2]*90+np.arctan2(P[...,0],P[...,1])*3));F.add(T.netz(1),'tuch','chest',tint=(.030,.175,.165),ang=75)
    for k in(-1,1):
        g=griff(F,k);R_=(90,0,0) if k<0 else (-78,0,0);gr='grip.'+('R' if k<0 else 'L');s=k
        def kl(z,b,d): return Vector((.0,0,0))
        O=[(-.034,.09),(-.044,.20),(-.030,.32),(.022,.43),(.082,.50),(.040,.40),(.030,.30),(.032,.20),(.034,.09)];F.add(g(prism(O,.024,.008,2),R_),'platte_',gr,tint=(.42,.44,.48),ang=30);F.add(g(leiste([(-.036,0,.10),(-.046,0,.20),(-.032,0,.32),(.020,0,.432),(.080,0,.50)],[(-1,0,0),(-1,0,0),(-1,0,.4),(-1,0,.9),(-1,0,1.)],.007,.008),R_),'glut',gr,tint=LI,ang=34)
        F.add(g(join(tube([(-.085,0,.115),(-.045,0,.082),(0,0,.078),(.045,0,.082),(.085,0,.050)],[(.010,.014),(.016,.018),(.024,.022),(.016,.018),(.010,.014)],n=15,res=8),tr(sph(.028,1,1,.9,12,8),(0,0,-.095))),R_),'bronze',gr,tint=G,ang=40);F.add(g(lathe([(0,-.08),(.021,-.08),(.024,0),(.021,.08),(0,.08)],12,n=8),R_),'ledern',gr,tint=DL)
    return F
def koenig():
    """König von Deutschland: runder Bauch, großer Bart in dicken Strähnen, hohe Krone, Leopardenmantel mit Goldrand, Zepter"""
    F=Fein('koenig',1.0);J=JB;rig(F,J);HA=(.62,.33,.21);GB=(.38,.33,.29);G=HGOLD;DK=(.045,.040,.048);LI=(1.,.42,.03);c=(0,-.035,1.755)
    t,M=kopf(F,c=c,s=1.44,ton=HA,auge=(.10,.085,.055),brauen=(.26,.21,.18),mund='ernst',lid=.0092,brauform=(-.7,-10),kiefer=1.1,kinn=1.05,nase=1.14,braue=1.5,braudick=1.8);kappe_haar(F,M,(.20,.15,.12));r=random.Random(4);W=[]
    for e,L in((40,(90,120,150,180,210,240,270)),(20,(78,104,130,156,182,208,234,260,282)),(0,(96,122,148,174,200,226,252))):
        for az in L: a=math.radians(az);W.append((az,e,.20,lambda p,q,a=a:(math.sin(a)*(.15+1.2*max(0,q-.7)),.30,-1.+1.2*max(0,q-.7)),.30,.029))
    maehne(F,M,[(.24,.18,.145),(.33,.27,.23),(.17,.125,.10)],W,2);krone2(F,M,(0,.016,.080),.092,.106,.125,8,G,LI,(-5,0,0),.016);L=[]
    for x,z0,l,b in((-.062,-.045,.10,.022),(.062,-.045,.10,.022),(-.048,-.075,.13,.026),(.048,-.075,.13,.026),(-.027,-.090,.16,.028),(.027,-.090,.16,.028),(0,-.094,.19,.030)): y=-.098+abs(x)*.72;L.append(([(x*.97,y+.012,z0),(x*1.06,y-.012,z0-l*.25),(x*1.0,y-.020,z0-l*.55),(x*.72,y-.016,z0-l*.82),(x*.45,y-.004,z0-l)],b))
    for k in(1,-1): L.append(([(k*.003,-.108,-.046),(k*.022,-.112,-.050),(k*.044,-.100,-.062),(k*.064,-.086,-.082),(k*.070,-.086,-.108)],.015))
    bart_(F,M,L,[GB,(.50,.45,.40),(.30,.255,.22)])
    K=rumpf2(1.02,1.12,1.22);F.add(K.netz(1),'tuch','chest',tint=(.05,.03,.03),wf=rumpf_w,ang=75);T,BV=brust(F,1.02,1.12,1.22,tint=DK);emblem(F,aufprall(BV,(0,-1,1.27),(0,1,0))[0]+Vector((0,-.012,0)),.090,LI,G,blatt_=8);guertel2(F,.240,.222,1.02,.05,.038,.026,G,cy=-.014);F.add(raute((0,-.262,.985),(0,-1,0),.075,.10,.028)[0],'glut','pelvis',tint=LI,ang=25);schurz(F,[(14,70,1.,.0),(-70,-14,1.,.0),(78,140,1.,.0),(-140,-78,1.,.0)],DK,G,rx=.232,ry=.205,l=.32);rock2(F,[(-14,14,1.,.0),(148,212,1.,.0)],(.30,.015,.018),G,.42,rx=.225,ry=.205)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.05,.035,.035),J=J);schiene(F,k,DK,G,J=J);knie(F,k,DK,G,J=J);stiefel2(F,k,DK,G,J=J);arm2(F,k,tint=(.24,.014,.018),J=J);armschiene(F,k,DK,G,J=J);haende(F,k,J,HA)
    prof=[(1.500,.230,.185,.03),(1.440,.330,.235,.02),(1.32,.385,.265,.03),(1.05,.420,.300,.045),(.75,.460,.345,.06),(.45,.510,.395,.07),(.16,.570,.455,.08)];w=mantel_w(1.45,.35);r=random.Random(9);FL=[]
    from mathutils.kdtree import KDTree
    m_,pt=mantel(prof,lambda t:46+38*t,lambda t:314-38*t,nu=170,nv=110,am=.055,fal=(5,.5),seed=3,th=.022)
    for i in range(3000):
        p=pt(r.random(),r.random())
        if all((p-q).length>.100 for q,_ in FL): FL.append((p,r.uniform(.85,1.2)))
    kd=KDTree(len(FL));[kd.insert(p,i) for i,(p,_) in enumerate(FL)];kd.balance()
    def leo(c):
        p,i,d=kd.find(c);R_=.034*FL[i][1];e=c-p;a=math.atan2(e.z,e.x+e.y);d*=1+.16*math.sin(a*3+i);return (.36,.17,.06) if d<R_*.58 else (.028,.018,.016) if d<R_*1.08 and math.sin(a*2+i*1.7)>-.80 else (.70,.52,.30)
    F.add(m_,'zotte','cape1',tint=(1,1,1),tintf=leo,wf=w,ang=75,dec=1.5);P=[pt(*q) for q in [(0,j/30) for j in range(31)]+[(i/80,1.) for i in range(81)]+[(1.,1-j/30) for j in range(31)]];F.add(leiste(P,[Vector((p.x,p.y-.02,0)) for p in P],.024,.018),'bronze','cape1',tint=G,wf=w,ang=34,dec=1.6);L=[]
    for lage,(rx,ry,z,l,b) in enumerate(((.265,.215,1.520,.150,.062),(.200,.165,1.585,.120,.054))):
        n_=13-lage*2
        for i in range(n_): a=math.radians(34+16*lage+i*((292-32*lage)/(n_-1)));d=Vector((math.sin(a),-math.cos(a),0));p=Vector((d.x*rx,.02+d.y*ry,z-.035*max(0,math.cos(a))));L.append(([p-d*.05+Vector((0,0,.012)),p+Vector((0,0,.022)),p+d*l*.55+Vector((0,0,-.012)),p+d*l*.80+Vector((0,0,-l*.45)),p+d*l*.82+Vector((0,0,-l*.75))],b))
    zotten(F,L,'zotte','chest',[(.72,.55,.33),(.66,.48,.27),(.055,.036,.028)],3)
    for k in(1,-1): scheibe(F,k*.150,-.255,1.42,.055,G,k*16,LI)
    g=griff(F);gr='grip.R';F.add(g(join(lathe([(0,-.40),(.026,-.39),(.034,-.36),(.018,-.32),(.019,.0),(.018,.34),(.036,.37),(.044,.41),(.026,.44)],14,n=20),*[tr(prism([(-.026,0),(-.012,.034),(-.034,.066),(0,.054),(.034,.066),(.012,.034),(.026,0)],.020,.004),(0,0,.575),(0,0,w_)) for w_ in(0,90)],*[tr(leiste([(math.sin(a)*.078,0,math.cos(a)*.078) for a in np.linspace(0,math.tau,25)[:-1]],[(math.sin(a),0,math.cos(a)) for a in np.linspace(0,math.tau,25)[:-1]],.011,.012,True),(0,0,.505),(0,0,w_)) for w_ in(0,90)])),'bronze',gr,tint=G,ang=36);F.add(g(tr(sph(.068,1,1,1,24,16),(0,0,.505))),'glut',gr,tint=LI);return F
def don():
    """DonPatron: breiter Händler, zurückgekämmtes schwarzes Haar, dicker Schnauzer, roter Mantel mit Goldrand, praller Geldsack"""
    F=Fein('don',.98);J=JB;rig(F,J);HA=(.56,.28,.155);RO=(.30,.010,.022);G=HGOLD;SW=(.050,.030,.034);HB=(.0075,.005,.0045);LI=(.10,1.,.25);c=(0,-.035,1.750)
    t,M=kopf(F,c=c,s=1.43,ton=HA,auge=(.13,.06,.022),brauen=(.014,.009,.008),bart=(.05,.028,.020),stoppel=.35,mund='zahn',lid=.0095,brauform=(-.25,-5),kiefer=1.15,kinn=1.15,nase=1.12,braue=1.3,braudick=1.6,wange=1.15);kappe_haar(F,M,HB);W=[]
    for e,L in((33,(-62,-42,-21,0,21,42,62)),(52,(-80,-50,-20,10,40,75)),(72,(-110,-40,30,100))):
        for az in L: a=math.radians(az);W.append((az,e,.18,lambda p,q,a=a:(math.sin(a)*.12,1.,.30-1.1*q),.22,.028))
    for e,L in((46,(98,130,160,190,220,262)),(26,(80,104,130,156,182,208,234,258,280)),(6,(90,114,138,162,186,210,234,258,270))):
        for az in L: a=math.radians(az);W.append((az,e,.17,lambda p,q,a=a:(math.sin(a)*(.08+1.7*max(0,q-.62)),.45+.7*max(0,q-.6),-.9+1.8*max(0,q-.64)),.22,.027))
    maehne(F,M,[HB,(.014,.009,.0075),(.005,.0035,.003)],W,2);L=[]
    for k in(1,-1): L.append(([(k*.002,-.110,-.042),(k*.020,-.115,-.047),(k*.044,-.102,-.055),(k*.066,-.086,-.046),(k*.076,-.080,-.022)],.017))
    L+=[([(x,-.098+abs(x)*.5,-.086),(x,-.110+abs(x)*.5,-.104),(x*.7,-.108,-.124),(x*.3,-.098,-.152)],.015) for x in(-.017,0,.017)];bart_(F,M,L,[(.010,.0065,.006)])
    K=rumpf2(1.0,1.10,1.16);F.add(K.netz(1),'tuch','chest',tint=(.045,.022,.024),wf=rumpf_w,ang=75);T,BV=brust(F,1.0,1.10,1.16,tint=SW,m='ledern');Z=[]
    for z in(1.10,1.19,1.28,1.37):
        P=[];N_=[]
        for x in np.linspace(-.095,.095,9):
            p,n=aufprall(BV,(x,-1,z+.030*(1-abs(x)/.095)*-1+.02),(0,1,0));P.append(p);N_.append(n if n.y<0 else -n)
        Z.append(leiste(P,N_,.011,.011))
    F.add(join(*Z),'bronze','chest',tint=G,wf=rumpf_w,ang=34);guertel2(F,.226,.208,1.02,.0,.036,.022,(.085,.038,.020),'ledern',cy=-.012);F.add(leiste([(-.055,-.244,.970),(-.055,-.244,1.070),(.055,-.244,1.070),(.055,-.244,.970)],[(0,-1,0)]*4,.015,.022,True),'bronze','pelvis',tint=G,ang=34);F.add(raute((0,-.240,1.02),(0,-1,0),.045,.06,.022)[0],'glut','pelvis',tint=LI,ang=25);rock2(F,[(12,72,1.,.0),(-72,-12,1.,.0),(80,150,1.1,.0),(-150,-80,1.1,.0)],RO,G,.50,rx=.224,ry=.198,raus=.17)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.040,.030,.032),J=J);stiefel2(F,k,(.055,.026,.018),G,'ledern',J=J);schiene(F,k,(.055,.026,.018),G,'ledern',J=J);arm2(F,k,tint=RO,r=(.098,.086,.072),J=J);e,w=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));D=achse(e,w);l=(e-w).length;S=um(lambda v:L_(.108,.092,v),lambda v:L_(.108,.092,v),-180,180,l*.42,lambda u:-.012,0.,D);setz(F,platte(S,32,8,.014,'ou',.016,.014,e.lerp(w,.5),True),'farm.'+q,SW,G,'tuch');haende(F,k,J,HA)
        S=um(lambda v:.150+.055*v,lambda v:.150+.055*v,(18 if k>0 else -165),(165 if k>0 else -18),lambda u:1.690-.02*u*0,1.515,.02);setz(F,platte(S,22,8,.016,'ourl',.015,.013,Vector((0,.02,1.6))),'chest',RO,G,'tuch')
    prof=[(1.510,.225,.185,.03),(1.450,.315,.230,.02),(1.33,.365,.255,.03),(1.05,.400,.290,.045),(.75,.440,.335,.06),(.45,.490,.385,.07),(.22,.535,.430,.08)];umhang2(F,prof,lambda t:48+38*t,lambda t:312-38*t,RO,G,am=.055,fal=(5,.5),wf=mantel_w(1.45,.35),b=.024,d=.018)
    for k in(1,-1): scheibe(F,k*.150,-.245,1.435,.052,G,k*16)
    p=Vector(paar(J['ha'],1));S=Ton((p.x-.22,p.y-.24,p.z-.46),(p.x+.22,p.y+.20,p.z+.16),.0075);c=p+Vector((0,-.02,-.24));S.plus(ell(tuple(c),(.165,.155,.150)),0).plus(seil_([tuple(c+Vector((0,0,.10))),tuple(p+Vector((0,0,-.05))),tuple(p+Vector((0,0,.075)))],[.075,.032,.072]),.06);S.drauf(lambda P:.008*np.sin(np.arctan2(P[...,0]-p.x,P[...,1]-p.y)*9)*np.clip((P[...,2]-c.z)*8,0,1));F.add(S.netz(1),'ledern','grip.L',tint=(.60,.33,.075),ang=75);F.add(leiste([(p.x+math.sin(a)*.046,p.y+math.cos(a)*.046,p.z-.045) for a in np.linspace(0,math.tau,21)[:-1]],[(math.sin(a),math.cos(a),0) for a in np.linspace(0,math.tau,21)[:-1]],.013,.012,True),'ledern','grip.L',tint=(.16,.07,.03));r=random.Random(2)
    MU=lambda q,rot,s=1.:tr(lathe([(0,.004),(.020,.004),(.022,.008),(.030,.008),(.032,.003),(.032,-.003),(.030,-.008),(.022,-.008),(.020,-.004),(0,-.004)],18),tuple(q),rot,s);F.add(join(*[MU(p+Vector((r.uniform(-.045,.045),r.uniform(-.045,.045),.080+r.uniform(0,.018))),(r.uniform(-60,60),r.uniform(-60,60),0)) for _ in range(8)],MU(c+Vector((0,-.160,0)),(90,0,0),2.)),'bronze','grip.L',tint=(1.,.62,.16),ang=40);return F
def kraeuterkoenig():
    """Kräuterkönig: hochgewachsener blasser Elf, langes Goldhaar, große Blätterkrone, grüne Robe mit Blattplatten, Kräuterstab"""
    F=Fein('kraeuterkoenig',1.05);J=JN;rig(F,J);HA=(.56,.53,.40);GR=(.022,.125,.034);DG=(.016,.062,.024);BL=(.72,.50,.19);G=HGOLD;LI=(.35,1.,.10);BT=(.075,.27,.030);c=(0,-.030,1.750)
    from stil import blatt,leg
    t,M=kopf(F,c=c,s=1.38,ton=HA,rot=.45,auge=(.10,.22,.05),brauen=(.40,.27,.11),mund='ernst',ohr='spitz',lid=.0098,brauform=(-.35,-4),kiefer=.88,kinn=.92,nase=.92,braue=1.0,braudick=1.2,wange=1.05);kappe_haar(F,M,BL);r=random.Random(4);W=[]
    for e,L in((36,(-52,-30,-10,10,30,52)),(60,(-70,-25,25,70))):
        for az in L: a=math.radians(az);s=1 if az>0 else -1;W.append((az,e,.27,lambda p,q,s=s:(s*(.75-.75*q),.45,-.55-1.3*q),.12,.022))
    for e,L in((44,(96,130,160,190,220,264)),(24,(78,102,128,154,180,206,232,258,282)),(4,(104,130,156,182,208,234,256))):
        for az in L: a=math.radians(az);W.append((az,e,.33,lambda p,q,a=a:(math.sin(a)*.16,.24,-1.),.26,.027))
    maehne(F,M,[BL,(.85,.65,.32),(.55,.35,.12)],W,2,wf=lambda c:{'head':1} if c.z>1.64 else {'head':max(0,(c.z-1.46)/.18),'chest':1-max(0,(c.z-1.46)/.18)})
    c0=Vector((0,.014,.078));B=lambda p,d,n,l,b,t_=.010:leg(blatt(l,b,t_,.22,.5,6),p,d,n);A=[];Bg=[]
    for i,a in enumerate(np.linspace(0,math.tau,15)[:-1]): q=Vector((math.sin(a),-math.cos(a),0));f=1+.45*max(0,math.cos(a));(A if i%2==0 else Bg).append(B(c0+Vector((q.x*.092,q.y*.108,.004)),(q.x*.30,q.y*.30,1.),q,(.125 if i%2==0 else .090)*f,.028))
    Wn=np.linspace(0,math.tau,33)[:-1];A.append(leiste([c0+Vector((math.sin(a)*.094,-math.cos(a)*.110,0)) for a in Wn],[(math.sin(a),-math.cos(a),0) for a in Wn],.017,.012,True));F.add(M(join(*A)),'bronze','head',tint=G,ang=40);F.add(M(join(*Bg)),'ledern','head',tint=BT,ang=45);F.add(M(raute(c0+Vector((0,-.120,.018)),(0,-1,.1),.036,.055,.014)[0]),'glut','head',tint=LI,ang=25)
    K=rumpf2(.86,.94,.92);F.add(K.netz(1),'tuch','chest',tint=DG,wf=rumpf_w,ang=75);T,BV=brust(F,.86,.94,.92,tint=GR,m='ledern',dick=.012,unten=1.03);kragen2(F,.122,1.550,.026,.020,G,dip=.03);emblem(F,aufprall(BV,(0,-1,1.33),(0,1,0))[0]+Vector((0,-.010,0)),.062,LI,G,blatt_=6,spitz=False);A=[]
    for k in(1,-1):
        for i in range(3): p,n=aufprall(BV,(k*(.030+.026*i),-1,1.10+.060*i),(0,1,0));A.append(B(p+Vector((0,-.006,0)),(k*.9,0,.9),(0,-1,0),.115,.026,.012))
    F.add(join(*A),'bronze','chest',tint=G,wf=rumpf_w,ang=40);guertel2(F,.186,.156,1.035,.05,.026,.020,G);rock2(F,[(12,66,1.,.0),(-66,-12,1.,.0),(74,130,1.,.0),(-130,-74,1.,.0),(138,222,1.,.0)],GR,G,.78,rx=.186,ry=.156,raus=.20,sp=.09);rock2(F,[(-11,11,1.,-.012)],DG,G,.74,rx=.186,ry=.158,raus=.17,sp=.08)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.045,.042,.028),J=J,r=(.098,.076,.080,.060));stiefel2(F,k,(.085,.050,.022),G,'ledern',J,.95);arm2(F,k,tint=DG,r=(.080,.068,.055),J=J);e,w=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));D=achse(e,w);l=(e-w).length;S=um(lambda v:.078+.060*v**1.5,lambda v:.078+.060*v**1.5,-180,180,l*1.02,lambda u:-.030-.090*(.5-.5*math.cos((u*2-1)*math.pi)),0.,D);setz(F,platte(S,36,12,.012,'u',.016,.013,e.lerp(w,.5),True),'farm.'+q,GR,G,'tuch');haende(F,k,J,HA,g=1.30)
        s=Vector(paar(J['sh'],k));L=[]
        for i,(a,z,ll) in enumerate(((-55,.045,.20),(-18,.060,.23),(18,.060,.23),(55,.045,.20),(0,.085,.17))): w_=math.radians(a);d=Vector((k*math.cos(w_),math.sin(w_),-.75 if i<4 else -.25));L.append(B(s+Vector((k*(-.02 if i<4 else -.01),0,z)),d,(k*.6,math.sin(w_)*.4,1),ll,.062,.020))
        F.add(join(*L[:4]),'ledern','uarm.'+q,tint=BT,wf=lambda p,q=q:{'chest':.4,'uarm.'+q:.6},ang=45);F.add(L[4],'bronze','uarm.'+q,tint=G,wf=lambda p,q=q:{'chest':.4,'uarm.'+q:.6},ang=45)
        S=um(lambda v:.135+.050*v,lambda v:.135+.050*v,(30 if k>0 else -170),(170 if k>0 else -30),lambda u:1.700,1.515,.02);setz(F,platte(S,22,8,.014,'orl',.013,.012,Vector((0,.02,1.6))),'chest',GR,G,'tuch')
    prof=[(1.500,.155,.145,.03),(1.440,.235,.190,.03),(1.35,.285,.220,.03),(1.10,.325,.265,.045),(.78,.365,.305,.06),(.46,.420,.360,.07),(.10,.500,.440,.09)];w=mantel_w(1.45,.0);pt=umhang2(F,prof,lambda t:76+12*t,lambda t:284-12*t,GR,G,am=.060,fal=(5,.5),wf=w);A=[]
    for i in range(11):
        u=.06+i*.088;p=pt(u,.88);n=(pt(u+.02,.88)-pt(u-.02,.88)).cross(pt(u,.90)-pt(u,.86)).normalized();n=n if n.dot(Vector((p.x,p.y-.02,0)))>0 else -n;s=n.cross(Vector((0,0,1)));A+=[B(p+n*.014,Vector((0,0,1))*1.+s*x,n,.13,.032,.012) for x in(-.7,.0,.7)]
    F.add(join(*A),'bronze','cape1',tint=G,wf=w,ang=40,dec=1.5);g=griff(F);gr='grip.R';F.add(g(join(tube([(0,0,-.80),(.010,0,-.3),(-.008,0,.2),(0,0,.60)],[.020,.025,.023,.030],n=24,res=9),*[tube([(0,0,.52),(math.sin(a)*.085,math.cos(a)*.085,.64),(math.sin(a+.5)*.100,math.cos(a+.5)*.100,.78),(math.sin(a+1.2)*.03,math.cos(a+1.2)*.03,.91)],[.024,.022,.017,.004],n=16,res=8) for a in(0,2.1,4.2)])),'ledern',gr,tint=(.24,.125,.050));F.add(g(tr(sph(.055,1,1,1.25,18,12),(0,0,.73))),'glut',gr,tint=LI);F.add(g(join(*[B(Vector((math.sin(a)*.03,math.cos(a)*.03,.53+.03*(i%2))),(math.sin(a),math.cos(a),.35),(0,0,1),.15,.040,.012) for i,a in enumerate(np.linspace(0,math.tau,8)[:-1])])),'ledern',gr,tint=BT,ang=45);return F
def marwin():
    """Marwin der Pionier: Tüftler mit dicker Schutzbrille, Nietenumhang, Messingplatten und mächtigem Schraubenschlüssel"""
    F=Fein('marwin',.98);J=JN;rig(F,J);HA=(.68,.37,.225);BL=(.64,.35,.080);GR=(.050,.125,.030);LE=(.150,.066,.030);ME=(.72,.36,.090);LI=(1.,.55,.08);HE=(.42,.33,.20);c=(0,-.030,1.745)
    t,M=kopf(F,c=c,s=1.42,ton=HA,auge=(.12,.14,.06),brauen=(.36,.18,.05),mund='lach',lid=.0125,brauform=(.30,0),kiefer=1.0,kinn=1.05,braudick=1.4,wange=1.05);kappe_haar(F,M,BL);r=random.Random(6);W=[]
    for e,L in((33,(-62,-40,-18,6,30,54)),(52,(-80,-48,-16,16,48,80)),(74,(-110,-30,50,130))):
        for az in L: a=math.radians(az);W.append((az,e,.14,lambda p,q,a=a,w=r.uniform(-.3,.3):(math.sin(a)*.9+.35+w,.55,.05-1.4*q),.30,.026))
    for e,L in((46,(98,130,160,190,220,262)),(26,(76,102,128,154,180,206,232,258,284)),(6,(86,110,134,158,182,206,230,254,274))):
        for az in L: a=math.radians(az);W.append((az,e,.15,lambda p,q,a=a:(math.sin(a)*(.1+2.0*max(0,q-.55)),.30+1.*max(0,q-.6),-1.+2.*max(0,q-.6)),.30,.026))
    maehne(F,M,[BL,(.80,.50,.14),(.46,.23,.05)],W,2);B=lambda b:M(tr(b,(0,.004,.086),(-20,0,0)));Wn=np.linspace(0,math.tau,37)[:-1];F.add(B(leiste([(math.sin(a)*.100,.012-math.cos(a)*.116,0) for a in Wn],[(math.sin(a),-math.cos(a),0) for a in Wn],.018,.010,True)),'ledern','head',tint=LE,ang=34)
    F.add(B(join(*[tr(lathe([(.030,-.012),(.046,-.012),(.050,.006),(.046,.034),(.036,.038),(.034,.018)],20),(k*.047,-.118,.0),(90,0,k*18)) for k in(1,-1)],tr(box(.030,.020,.018,.005,2),(0,-.134,.0)))),'bronze','head',tint=ME,ang=34);F.add(B(join(*[tr(sph(.036,1,1,.35,18,10),(k*.054,-.140,.0),(90,0,k*18)) for k in(1,-1)])),'glut','head',tint=(.02,.22,.20))
    K=rumpf2(.90,.96,.95);F.add(K.netz(1),'tuch','chest',tint=HE,wf=rumpf_w,ang=75);T,BV=brust(F,.90,.96,.95,tint=(.075,.090,.036),m='ledern',dick=.012,unten=1.04);A=[]
    for i in range(4):
        for k in(1,-1): p,n=aufprall(BV,(k*.045,-1,1.10+.085*i),(0,1,0));A.append(tr(sph(.017,1,.7,1,10,7),p))
    F.add(join(*A),'bronze','chest',tint=ME,wf=rumpf_w);za=lambda r1,r2,n:[((r1 if (i//2)%2 else r2)*math.sin(i/(n*4)*math.tau),(r1 if (i//2)%2 else r2)*math.cos(i/(n*4)*math.tau)) for i in range(n*4)];p,n=aufprall(BV,(0,-1,1.33),(0,1,0));F.add(tr(prism(za(.060,.080,8),.028,.005),p+Vector((0,-.010,0))),'bronze','chest',tint=ME,ang=30);F.add(tr(sph(.032,1,.8,1,16,10),p+Vector((0,-.020,0))),'glut','chest',tint=LI);guertel2(F,.196,.164,1.03,.0,.038,.022,LE,'ledern');F.add(leiste([(-.050,-.194,.98),(-.050,-.194,1.08),(.050,-.194,1.08),(.050,-.194,.98)],[(0,-1,0)]*4,.013,.020,True),'bronze','pelvis',tint=ME,ang=34);rock2(F,[(14,70,1.,.0),(-70,-14,1.,.0),(78,138,1.,.0),(-138,-78,1.,.0)],LE,ME,.26,'ledern',.196,.164,1.01,.09,.03)
    for x,y,w in((-.155,-.140,42),(.155,-.140,-42)): F.add(tr(join(box(.105,.065,.110,.016,3)),(x,y,.945),(0,0,w)),'ledern','pelvis',tint=(.20,.090,.040),ang=60);F.add(tr(join(tr(box(.115,.075,.040,.010,2),(0,-.004,.045)),),(x,y,.945),(0,0,w)),'ledern','pelvis',tint=LE,ang=50);F.add(tr(sph(.014,1,.8,1,10,7),(x+math.sin(math.radians(w))*.040,y-math.cos(math.radians(w))*.040,.965)),'bronze','pelvis',tint=ME)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.150,.100,.055),J=J,r=(.105,.082,.086,.064));schiene(F,k,LE,ME,'ledern',J,.098);knie(F,k,LE,ME,'ledern',J,.16,.21,.045);stiefel2(F,k,LE,ME,'ledern',J);arm2(F,k,tint=HE,r=(.086,.076,.060),J=J);armschiene(F,k,(.62,.33,.095),(.30,.15,.06),'bronze',J,.100,.076,.04);faust2(F,k,LE,'ledern',1.45,J)
    prof=[(1.500,.200,.170,.03),(1.440,.300,.215,.02),(1.33,.345,.240,.03),(1.10,.375,.270,.045),(.88,.400,.300,.06),(.68,.425,.330,.07)];w=mantel_w(1.45,.35);pt=umhang2(F,prof,lambda t:36+34*t,lambda t:324-34*t,GR,LE,am=.050,fal=(5,.5),wf=w,mr='ledern',b=.022,d=.014);A=[];Q=[]
    for i in range(700):
        p=pt(r.uniform(.05,.95),r.uniform(.12,.90))
        if all((p-q).length>.105 for q in Q): Q.append(p);A.append(tr(sph(.0165,1,1,1,10,7),p+Vector((p.x,p.y-.03,0)).normalized()*.010))
    F.add(join(*A),'bronze','cape1',tint=ME,wf=w,dec=1.8);hut_mantel(F,1.505,.195,.170,.056,(.060,.155,.040),'tuch');scheibe(F,0,-.225,1.415,.056,ME)
    g=griff(F);gr='grip.R';S=Ton((-.17,-.05,-.32),(.17,.05,.66),.0068);S.plus(quader((0,0,.12),(.052,.036,.74),.012),0).plus(ell((0,0,.50),(.125,.030,.115)),.03).minus(quader((0,0,.605),(.090,.12,.170),.006),.004).plus(ell((0,0,-.24),(.062,.026,.062)),.02).minus(ell((0,0,-.24),(.030,.08,.030)),.003);F.add(g(S.netz(1)),'platte_',gr,tint=(.26,.26,.28),ang=50);F.add(g(join(*[lathe([(.026,z-.024),(.044,z-.016),(.044,z+.016),(.026,z+.024)],8) for z in(-.14,.14,.33)])),'bronze',gr,tint=ME,ang=34);F.add(g(lathe([(0,-.10),(.034,-.10),(.036,0),(.034,.10),(0,.10)],12,n=6)),'ledern',gr,tint=LE)
    return F
def allan():
    """Allan: grauer Wolf, Hauptmann der Wache; dunkle Platten, grüner Mantel mit Nieten, Breitschwert, Narbe"""
    F=Fein('allan',1.0);J=JW;rig(F,J);ST=(.085,.092,.108);GR=(.026,.115,.034);G=(.58,.30,.085);LI=(.20,1.,.16);RK=(.155,.165,.190);r=random.Random(3)
    t,M=wolfskopf(F,(0,-.035,1.795),1.46,seed=5,wucht=True,rueck=RK,hell=(.62,.63,.66),narbe=True);K=rumpf2(1.04,1.04,1.);F.add(K.netz(1),'tuch','chest',tint=(.03,.035,.035),wf=rumpf_w,ang=75);T,BV=brust(F,1.04,1.04,1.,tint=ST);kragen2(F,.140,1.545,.036,.028,G);emblem(F,aufprall(BV,(0,-1,1.32),(0,1,0))[0]+Vector((0,-.010,0)),.074,LI,G,blatt_=4)
    guertel2(F,.216,.176,1.045,.05,.036,.026,G);schurz(F,[(10,64,1.1,.012),(-64,-10,1.1,.012),(60,122,.80,.0),(-122,-60,.80,.0),(130,230,.9,.0)],ST,G,l=.32)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.032,.038,.036));schiene(F,k,ST,G);knie(F,k,ST,G);stiefel2(F,k,ST,G);arm2(F,k,tint=(.035,.045,.040));s,e,w=[paar(JW[x],k) for x in('sh','el','wr')];ring2(F,s,e,.80,.100,'uarm.'+q,tint=G);armschiene(F,k,ST,G);faust2(F,k,(.165,.175,.200),'zotte')
        if k>0: schulter2(F,k,ST,G,r=(.180,.185,.180));schulter2(F,k,ST,G,r=(.135,.145,.130),kipp=8,sp=.03,b=.018,d=.015,hoch=.085)
    def Sm(u,v): a=math.radians(L_(-38,196,u));q=L_(.55,1.,v);return Vector((-.060-math.cos(a)*(.215+.165*v)*(1 if math.cos(a)>0 else .4),.015+math.sin(a)*-1*(-(.165+.10*v)),1.60-.085*v-.255*v*v))
    prof=[(1.500,.215,.175,.03),(1.440,.310,.225,.02),(1.33,.365,.250,.03),(1.10,.385,.280,.045),(.80,.410,.315,.06),(.50,.450,.355,.07),(.26,.490,.395,.08)];w=mantel_w(1.45,.35);pt=umhang2(F,prof,lambda t:112+0*t,lambda t:322-46*t,GR,G,am=.055,fal=(5,.5),wf=w,b=.024,d=.016);A=[]
    for u in np.linspace(.03,.97,22): p=pt(u,.90);A.append(tr(sph(.016,1,1,1,10,7),p+Vector((p.x,p.y-.03,0)).normalized()*.012))
    F.add(join(*A),'bronze','cape1',tint=G,wf=w);hut_mantel(F,1.515,.220,.185,.062,(.034,.145,.042));scheibe(F,-.125,-.225,1.425,.054,G,-14,LI);scheibe(F,.125,-.225,1.425,.054,G,14,LI)
    g=griff(F);gr='grip.R';F.add(g(prism([(-.055,.14),(-.062,.55),(-.058,.88),(0,1.04),(.058,.88),(.062,.55),(.055,.14)],.034,.013,2),(0,0,0)),'platte_',gr,tint=(.40,.42,.46),ang=28);F.add(g(join(tr(box(.24,.052,.052,.012,2),(0,0,.125)),*[tr(box(.045,.066,.075,.012,2),(s*.120,0,.125)) for s in(-1,1)],tr(sph(.038,1,1,.9,12,8),(0,0,-.125)))),'bronze',gr,tint=G,ang=36);F.add(g(raute((0,-.030,.125),(0,-1,0),.050,.060,.016)[0]),'glut',gr,tint=LI,ang=25);F.add(g(lathe([(0,-.10),(.025,-.10),(.028,0),(.025,.10),(0,.10)],12,n=8)),'ledern',gr,tint=(.075,.035,.020));return F
ALLE=dict(artur=artur,mollymann=mollymann,fokuhila=fokuhila,nille=nille,koenig=koenig,don=don,kraeuterkoenig=kraeuterkoenig,marwin=marwin,allan=allan)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in ALLE] or ALLE: reset();fertig(ALLE[n](),32000,2048 if n in('artur','mollymann','fokuhila','nille') else 1024,16)
