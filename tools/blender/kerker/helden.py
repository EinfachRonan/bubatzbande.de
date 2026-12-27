# Zwei neue Helden neben Vesper (Nachtfalter) und Cantor (Hirsch): Kampan, der Glockenwächter (Hirschkäfer) und Bordun, der Pauker (Dachs)
from stil import *
JK=dict(J,sh=(.235,.01,1.42),el=(.33,.03,1.13),wr=(.37,-.02,.87),ha=(.375,-.04,.785),hip=(.115,0,.9),knee=(.135,-.02,.49),ank=(.135,.02,.09),toe=(.145,-.14,.03))
def kampan():
    F=Fig('kampan',1.);rig(F,umhang=True,J=JK);N=NACHT;D=AUBERGINE
    # Rumpf: Bauchringe wie bei Käfern, Brustpanzer mit Grat, darüber Blattkragen
    F.add(join(*[reif((0,.0,.93+i*.062),.115+.011*i,.024,.03,1.08,.86,seg=22) for i in range(5)],tr(sph(.13,1.05,.85,1.1),(0,0,1.02))),'schale','spine',tint=D,soft=['pelvis','spine','chest'],ang=50)
    F.add(tr(lathe([(.09,1.14),(.165,1.19),(.215,1.28),(.225,1.37),(.17,1.46),(.08,1.5)],28,1.06,.84,0,360,0,18),(0,.01,0)),'schale','chest',tint=N,ang=60);F.add(tube([(0,-.165,1.17),(0,-.197,1.28),(0,-.198,1.37),(0,-.14,1.46)],[(.014,.01),(.026,.014),(.026,.014),(.01,.008)],n=15,res=8),'metall','chest',tint=MESSING);F.add(tr(mond(.055,.02),(0,-.215,1.3),(0,-90,0)),'licht','chest',tint=LICHT,wear=0)
    L=Laub([CREME,GREIGE,CREME],3);ring(L,(0,.005,1.405),.215,.185,20,.19,.052,.38);ring(L,(0,.005,1.46),.175,.148,18,.17,.048,.62,ver=.5);ring(L,(0,.0,1.505),.105,.1,14,.13,.038,.85);L.in_(F,'chest')
    # Deckflügel als Rückenpanzer, darunter Hautflügel wie ein Umhang
    def deck():
        b=sph(.3,.62,.5,1.55,18,16);bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,-.0,0),plane_no=(0,-1,0),clear_outer=True);solid(b,.014);return tr(b,(.135,.12,1.06),(9,-7,-14))
    F.pairadd(deck,'schale','chest' if 0 else 'uarm',tint=N) if 0 else [F.add(mirror(deck()) if s else deck(),'schale','chest',tint=N,ang=60) for s in(0,1)]
    D1=deck();M=heften(mond(.085,.016),D1,(.17,.6,1.22),(.16,.1,1.2))
    for q in(M,): F.add(mirror(q.copy()),'metall','chest',tint=MESSING);F.add(q,'metall','chest',tint=MESSING)
    fl=bahn(.13,.24,.95,.01,zack=.12);s=borte(.13,.24,.95,.12);F.add(tr(fl,(0,.2,1.12)),'stoff','cape1',tint=PFLAUME,wf=umhangw(F,1.35));F.add(tr(s,(0,.2,1.12)),'feder','cape1',tint=CREME,wf=umhangw(F,1.35))
    # Schultern: Messingglocken mit Klöppel, darunter Blätter
    F.pairadd(lambda:tr(glocke(.135,.19,24),(.275,.01,1.36),(0,24,0)),'metall','uarm',tint=MESSING,ang=45);F.pairadd(lambda:tr(join(reif((0,0,.03),.122,.012,.012),reif((0,0,.125),.084,.008,.01)),(.275,.01,1.36),(0,24,0)),'metall','uarm',tint=mix(MESSING,BRAUN,.55))
    F.pairadd(lambda:tr(join(*[fenster(.036,.07,.02)[1] if 0 else tr(fenster(.03,.055,.02)[1],(0,-.098,.045)).copy() for _ in(0,)]),(.275,.01,1.36),(0,24,0)),'licht','uarm',tint=LICHT,wear=0)
    # Arme
    F.pairadd(lambda:join(glied(JK['sh'],JK['el'],.056,.046),gelenk(JK['el'],.052)),'schale','uarm',tint=D);F.pairadd(lambda:join(glied(JK['el'],JK['wr'],.052,.043,1.25),*[tube([(.375,.05+.0*i,1.06-.05*i),(.4,.09,1.05-.05*i)],[.012,.001],n=4,res=6) for i in range(3)]),'schale','farm',tint=N)
    for q in('L','R'):
        L=Laub([CREME,GREIGE],7);k=1 if q=='L' else -1;ring(L,(k*.36,-.005,.93),.045,.05,9,.085,.028,.5,runter=(0,0,-1));L.in_(F,'farm.'+q)
    F.pairadd(lambda:hand(JK,1.12),'schale','hand',tint=D,ang=60)
    # Hüfte und Beine
    F.add(tr(join(reif((0,0,0),.15,.035,.014,1.08,.86)),(0,0,.965)),'leder','pelvis',tint=OCKER);F.add(tr(glocke(.045,.07,14),(0,-.155,.915)),'metall','pelvis',tint=MESSING)
    rock(F,7,.075,.1,.36,.95,.165,.14,PFLAUME,CREME,3,.2,.2,None)
    F.pairadd(lambda:join(glied(JK['hip'],JK['knee'],.085,.062),gelenk(JK['knee'],.066,(1,1,1.05))),'schale','thigh',tint=D);F.pairadd(lambda:join(glied(JK['knee'],JK['ank'],.064,.045,1.2)),'schale','shin',tint=N);F.pairadd(lambda:tr(prism([(-.05,-.06),(0,-.09),(.05,-.06),(.055,.03),(0,.09),(-.055,.03)],.03,.01,2),(.135,-.082,.51),(-6,0,0)),'metall','shin',tint=MESSING)
    for q in('L','R'):
        L=Laub([CREME,GREIGE],9);k=1 if q=='L' else -1;ring(L,(k*.135,.015,.2),.05,.052,10,.11,.034,.55);L.in_(F,'shin.'+q)
    F.pairadd(lambda:kralle_fuss(JK,1.25),'schale','foot',tint=D)
    # Kopf: Hirschkäfer mit großem Zangengeweih
    hz=1.64;F.add(join(tr(sph(.105,1.05,1.05,.92,20,14),(0,-.01,hz+.02)),tr(sph(.07,1.1,1,.7),(0,-.075,hz-.03)),tube([(0,.01,1.48),(0,0,1.56)],[.06,.055],n=4)),'schale','head',tint=N,soft=None,ang=60)
    F.add(leg(blatt(.17,.034,.02,.35),(0,-.075,hz+.115),(0,-.55,-.8),(0,-1,.5)),'metall','head',tint=MESSING);auge(F,(.082,-.062,hz+.015),.04,D,dreh=(0,0,50))
    F.pairadd(lambda:tube([(.045,-.08,hz+.09),(.12,-.13,hz+.19),(.19,-.16,hz+.36),(.13,-.2,hz+.52),(.035,-.215,hz+.58)],[(.036,.03),(.04,.031),(.034,.026),(.024,.019),.002],n=22,res=9),'schale','head',tint=mix(BRAUN,AUBERGINE,.3)) if 0 else [F.add(tube([(k*.045,-.08,hz+.09),(k*.12,-.13,hz+.19),(k*.19,-.16,hz+.36),(k*.13,-.2,hz+.52),(k*.035,-.215,hz+.58)],[(.036,.03),(.04,.031),(.034,.026),(.024,.019),.002],n=22,res=9),'schale','head',tint=mix(BRAUN,DUNKEL,.3),ang=60) for k in(-1,1)]
    for k in(-1,1):
        F.add(join(tube([(k*.17,-.155,hz+.3),(k*.1,-.17,hz+.33),(k*.05,-.18,hz+.38)],[.024,.018,.001],n=8,res=7),tube([(k*.17,-.175,hz+.42),(k*.11,-.19,hz+.43),(k*.08,-.2,hz+.46)],[.017,.012,.001],n=7,res=7)),'schale','head',tint=mix(BRAUN,DUNKEL,.3),ang=60);F.add(join(reif((k*.09,-.11,hz+.15),.036,.014,.012,rot=(16,k*32,0),seg=14)),'metall','head',tint=MESSING)
        F.add(join(tube([(k*.05,-.11,hz-.02),(k*.12,-.19,hz-.0),(k*.17,-.24,hz+.05)],[.01,.008,.007],n=9,res=6),tr(sph(.02,1.3,.6,1,8,6),(k*.18,-.25,hz+.06))),'schale','head',tint=BRAUN)
    L=Laub([CREME,GREIGE],11)
    for i in range(9): a=math.radians(-100+25*i+180);L.add((math.sin(a)*.085,-math.cos(a)*.08,hz+.075),(math.sin(a)*.55,-math.cos(a)*.55,-.75),(math.sin(a),-math.cos(a),.6),.13,.04)
    L.in_(F,'head')
    for p in F.parts:
        if p['bone']=='head': tr(p['bm'],(0,0,1.56*(1-1.18)),(0,0,0),1.18)
    return F
JB=dict(J,sh=(.29,-.0,1.36),el=(.41,.02,1.06),wr=(.455,-.05,.79),ha=(.46,-.075,.7),hip=(.15,0,.8),knee=(.18,-.03,.45),ank=(.18,.02,.1),toe=(.19,-.16,.03))
def dachskopf(F,z,y,s=1.,F1=CREME,F2=AUBERGINE,F3=GRAU):
    q=lambda bm:tr(bm,(0,y,z),(0,0,0),s);K=fuse([tr(sph(.13,1.05,1.,.92),(0,.02,.0)),tr(sph(.085,.95,1.3,.78),(0,-.12,-.035)),tr(sph(.055,.95,1.2,.8),(0,-.21,-.045)),*[tr(sph(.07,1,1.,.9),(k*.07,-.05,-.03)) for k in(-1,1)],*[tr(sph(.045,.9,1.4,.6),(k*.05,-.09,.055)) for k in(-1,1)]],.0085,8,.8)
    def tf(c):
        x=abs(c.x)/s;yy=(c.y-y)/s;b=.052+max(0,yy+.1)*.16
        return F1 if x<b*.45 else F2 if x<b*1.4 and (c.z-z)/s>-.05+.0*yy else F1
    F.add(q(K),'feder','head',tint=(1,1,1),tintf=tf,ang=70);F.add(q(join(tr(sph(.03,1.25,.9,.85,12,9),(0,-.275,-.035)))),'schale','head',tint=RUSS);F.add(q(tube([(-.05,-.2,-.085),(0,-.245,-.082),(.05,-.2,-.085)],.005,n=7,res=5)),'schale','head',tint=RUSS)
    auge(F,(.062*s,y-.108*s,z+.03*s),.024*s,None);F.add(q(join(*[tr(sph(.045,1,.55,1.,12,8),(k*.115,.02,.09),(0,k*25,0)) for k in(-1,1)])),'feder','head',tint=F2);F.add(q(join(*[tr(sph(.03,1,.5,1.,10,7),(k*.118,-.002,.088),(0,k*25,0)) for k in(-1,1)])),'feder','head',tint=F1)
    F.add(q(join(*[tube([(k*.03,-.225,-.075),(k*.032,-.235,-.105),(k*.03,-.232,-.13)],[.011,.009,.001],n=5,res=6) for k in(-1,1)])),'bein','head',tint=CREME)
def bordun():
    F=Fig('bordun',1.06);m=dict(pelvis=((0,0,.82),(0,0,.95)),spine=((0,0,.95),(0,0,1.12)),chest=((0,0,1.12),(0,.0,1.4)),neck=((0,-.03,1.4),(0,-.06,1.48)),head=((0,-.06,1.48),(0,-.1,1.7)));rig(F,umhang=False,J=JB,mitte=m)
    F.add(fuse([tr(sph(.23,1.08,.95,1.02),(0,-.01,.98)),tr(sph(.235,1.12,.88,.9),(0,.01,1.24)),tr(sph(.14,1.2,1,.8),(0,-.02,1.42))],.02,4,.6),'feder','chest',tint=GRAU,soft=['pelvis','spine','chest'],ang=70)
    # Weste, Schärpe, Bauchlatz
    L=Laub([CREME,GREIGE,CREME],2)
    for i in range(6): ring(L,(0,-.0,1.36-i*.075),.17+.03*min(i,2),.2+.022*min(i,3),5,.13,.046,.22,-34,34,ver=.5 if i%2 else 0)
    L.in_(F,'chest',soft=['pelvis','spine','chest'])
    for s in(-1,1):
        v=lathe([(.285,.875),(.282,.98),(.275,1.12),(.283,1.26),(.255,1.38),(.17,1.45)],26,1.04,.93,38,176,.018,16);v=v if s>0 else mirror(v);F.add(v,'stoff','chest',tint=NACHT,soft=['pelvis','spine','chest'],ang=60)
        b=tube([(s*.172,-.2,.84),(s*.18,-.205,1.0),(s*.18,-.208,1.14),(s*.185,-.206,1.27),(s*.165,-.18,1.38),(s*.1,-.12,1.46)],[(.017,.012)]*6,n=21,res=6);F.add(b,'feder','chest',tint=CREME,soft=['pelvis','spine','chest']);F.add(join(*[tr(join(lathe([(0,-.012),(.02,-.01),(.024,0),(.02,.01),(0,.014)],12)),(s*.215,-.2,1.03+i*.1),(80,0,s*36)) for i in range(3)]),'metall','chest',tint=MESSING)
    F.add(tr(join(*[reif((0,0,k*.036),.245+.004*abs(k),.02,.02,1.04,.96,(k*3,0,0),26) for k in(-1,0,1)]),(0,-.005,.86)),'leder','pelvis',tint=OCKER);F.add(join(tr(bahn(.05,.07,.42,zack=.2),(.16,-.215,.86),(-8,0,20)),tr(bahn(.045,.06,.32,zack=.2),(.09,-.235,.86),(-10,0,10))),'stoff','pelvis',tint=OCKER,wf=rockgewicht(.86,.4))
    # große Pauke auf dem Rücken
    q=lambda b:tr(b,(0,.36,1.16),(78,0,0));F.add(q(lathe([(.235,-.13),(.26,-.05),(.265,.05),(.24,.14)],28)),'holz','chest',tint=PFLAUME);F.add(q(join(lathe([(0,.15),(.2,.148),(.225,.13)],28),lathe([(.22,-.12),(.2,-.14),(0,-.14)],28))),'feder','chest',tint=CREME)
    F.add(q(join(reif((0,0,.13),.228,.022,.024,seg=28),reif((0,0,-.12),.224,.022,.024,seg=28))),'metall','chest',tint=MESSING);p=lambda t,z,o:(math.cos(t)*o,math.sin(t)*o,z);F.add(q(join(*[tube([p(i/10*6.283,-.11,.252),p((i+.5)/10*6.283,.0,.278),p((i+1)/10*6.283,.12,.252)],.008,n=5,res=5) for i in range(10)])),'leder','chest',tint=CREME);F.add(q(tr(mond(.1,.02),(0,0,.165),(90,0,0) if 0 else (-90,0,0))),'stoff','chest',tint=PFLAUME)
    F.add(join(*[tube([(s*.2,-.2,.9),(s*.09,-.268,1.08),(-s*.08,-.262,1.27),(-s*.23,-.09,1.45),(-s*.2,.16,1.38)],[(.03,.01)]*5,n=21,res=7,up=(0,-1,0)) for s in(1,)]),'leder','chest',tint=BRAUN,soft=['spine','chest'])
    # Schultern: Fellblätter, zwei Farben
    for q_,k in(('L',1),('R',-1)):
        L=Laub([GRAU,DUNKEL,GREIGE],21);c=V(k*.3,.0,1.4)
        for j in range(4): ring(L,c+V(k*.03*j,0,-.058*j),.115+.012*j,.13+.008*j,12,.17,.05,.36,ver=.5*(j%2),k=(lambda a,j=j:2 if j==0 else 0 if j<3 else 1),runter=(k*.45,0,-1))
        L.in_(F,'uarm.'+q_);L=Laub([GRAU,GREIGE],23);ring(L,(k*.43,-.01,.95),.07,.075,11,.12,.04,.4,runter=(k*.15,-.2,-1));ring(L,(k*.415,.01,1.03),.07,.075,11,.12,.04,.4,ver=.5,runter=(k*.15,-.2,-1));L.in_(F,'farm.'+q_)
        L=Laub([GRAU,DUNKEL],25)
        for j in range(2): ring(L,(k*.175,-.01,.56-j*.09),.095,.1,12,.15,.046,.32,ver=.5*j)
        L.in_(F,'thigh.'+q_)
    F.pairadd(lambda:glied(JB['sh'],JB['el'],.095,.075),'feder','uarm',tint=GRAU);F.pairadd(lambda:glied(JB['el'],JB['wr'],.082,.062,1.2),'feder','farm',tint=GRAU);F.pairadd(lambda:join(*[reif((.452-.004*i,-.045+.012*i,.81+i*.034),.062+.003*i,.014,.014,rot=(-14,-9,0),seg=16) for i in range(3)]),'leder','farm',tint=OCKER);F.pairadd(lambda:hand(JB,1.5),'feder','hand',tint=AUBERGINE,ang=60)
    F.pairadd(lambda:glied(JB['hip'],JB['knee'],.125,.085),'stoff','thigh',tint=PFLAUME);F.pairadd(lambda:glied(JB['knee'],JB['ank'],.082,.066,1.1),'feder','shin',tint=GRAU);F.pairadd(lambda:join(*[reif((.18,.005+.004*i,.17+i*.042),.066+.002*i,.018,.014,seg=16) for i in range(4)]),'leder','shin',tint=OCKER);F.pairadd(lambda:pfote(JB,1.2),'feder','foot',tint=AUBERGINE);F.pairadd(lambda:krallen(JB,1.2),'bein','foot',tint=CREME)
    # Kopf mit Blesse, Mähne im Nacken
    dachskopf(F,1.6,-.12,1.12);L=Laub([GRAU,GREIGE,CREME],31);ring(L,(0,-.04,1.5),.15,.15,17,.17,.05,.7,ver=.5);ring(L,(0,-.03,1.58),.125,.11,11,.17,.048,.55,60,300);ring(L,(0,-.05,1.68),.08,.06,8,.16,.044,.5,80,280);L.in_(F,'neck',soft=['neck','head']);return F
ALLE=dict(kampan=(kampan,1.),bordun=(bordun,1.))
def bauen(alle,namen):
    for n in namen or alle:
        reset();f,d=alle[n][:2];F=f();fertig(F,d);export(f'{OUT}/{n}.glb',[F.arm,F.ob]);H=max((F.ob.matrix_world@Vector(c)).z for c in F.ob.bound_box);shot(f'/tmp/kz/{n}.jpg',[F.ob],views=((-24,5),(150,8)),res=(560,680),samples=10,zoom=3.5)
if __name__=='__main__': bauen(ALLE,sys.argv[1:])
