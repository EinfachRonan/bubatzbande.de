# Vier Bosse: Corvin (Krähenabt), Nyxara (Harfenweberin), Orgrimm (wandelnde Orgel), Atropos (Totenkopfschwärmer)
from stil import *
from kit import _bm
from gegner import spinnenrig,bein_spinne,robe,geigenform
from helden import bauen
ROT=(1.,.3,.1)
@eigen(licht=(1.,.60,.14),PFLAUME=(.50,.008,.015),NACHT=(.78,.72,.62),RUSS=(.30,.0,.01),CREME=(.92,.90,.86),GREIGE=(.86,.83,.78),MESSING=(.92,.62,.16))
def corvin():
    """Krähe als Kardinal: scharlachrote Robe, pechschwarzes Federkleid, Bischofsmütze aus Orgelpfeifen, Schwert in Form eines Kirchenfensters. Schwachstelle: Lichtherz auf der Brust"""
    j=dict(J,sh=(.24,.01,1.44),el=(.34,.03,1.14),wr=(.385,-.03,.88),ha=(.39,-.05,.79));F=Fig('corvin',1.72);rig(F,umhang=True,kiefer=True,J=j);S=(.012,.012,.018);D=(.016,.02,.035);T=mix(PFLAUME,RUSS,.25);robe(F,T,MESSING,.36)
    F.add(tr(lathe([(.15,1.0),(.17,1.14),(.215,1.3),(.2,1.42),(.1,1.5)],26,1.06,.84,0,360,0,14),(0,.01,0)),'stoff','chest',tint=T,ang=60)
    # Federmantel aus drei Lagen
    L=Laub([S,D,(.03,.03,.05)],3)
    for i in range(5): ring(L,(0,.03,1.44-i*.12),.2+.045*i,.17+.035*i,19+2*i,.3,.062,.24,48,312,ver=.5*(i%2))
    L.in_(F,'chest',wf=lambda c:{'chest':max(0,1-(1.44-c.z)*1.3),'cape1':max(0,1-abs(1.0-c.z)*2)*.9,'cape2':max(0,.75-c.z)*1.6})
    L=Laub([S,D],4)
    for i in range(3): ring(L,(0,.05,.86-i*.17),.33+.02*i,.29+.02*i,17,.32,.07,.14,95,265,ver=.5*(i%2))
    L.in_(F,'cape2',wf=lambda c:{'cape1':max(0,(c.z-.55)*2.2),'cape2':max(0,1-abs(c.z-.6)*2),'cape3':max(0,(.55-c.z)*2)})
    L=Laub([CREME,GREIGE],5);ring(L,(0,.0,1.42),.19,.165,17,.2,.052,.5);ring(L,(0,.0,1.49),.13,.12,15,.18,.05,.75,ver=.5);L.in_(F,'chest')
    a,b=fenster(.085,.17,.05);F.add(tr(a,(0,-.222,1.18),(6,0,0)),'metall','chest',tint=MESSING);F.add(tr(b,(0,-.225,1.18),(6,0,0)),'licht','chest',tint=ROT,wear=0)
    # Stola mit Mond
    for k in(-1,1): F.add(join(tr(bahn(.05,.062,.95,.014,zack=.12),(k*.105,-.215,1.12),(-7,0,k*8))),'stoff','pelvis',tint=NACHT,wf=lambda c:{'chest':1} if c.z>1.06 else {'pelvis':max(.2,(c.z-.2)*1.3),'thigh.L':.3*(c.x>0)+.05,'thigh.R':.3*(c.x<0)+.05});F.add(tr(borte(.05,.062,.95,.12),(k*.105,-.215,1.12),(-7,0,k*8)),'metall','pelvis',tint=MESSING,wf=lambda c:{'chest':1} if c.z>1.06 else {'pelvis':max(.2,(c.z-.2)*1.3),'thigh.L':.3*(c.x>0)+.05,'thigh.R':.3*(c.x<0)+.05})
    # Kopf mit langem Schnabel
    z=1.69;F.add(fuse([tr(sph(.105,.95,1.12,1.),(0,-.01,z)),tr(sph(.07,.95,1.1,.85),(0,-.09,z-.015)),tube([(0,0,1.46),(0,-.0,1.62)],[.085,.08],n=4)],.012,3,.6),'feder','head',tint=S,ang=70,soft=['neck','head'])
    F.add(tube([(0,-.12,z+.01),(0,-.24,z+.005),(0,-.36,z-.03),(0,-.45,z-.1)],[(.05,.036),(.04,.034),(.026,.024),.001],n=17,res=12),'schale','head',tint=(.05,.042,.045));F.add(tube([(0,-.11,z-.045),(0,-.24,z-.05),(0,-.36,z-.075)],[(.042,.02),(.032,.017),.002],n=11,res=10),'schale','jaw',tint=(.05,.042,.045));F.add(tr(reif((0,0,0),.044,.012,.008,1.05,.8,seg=16),(0,-.175,z),(90,0,0)),'metall','head',tint=MESSING)
    auge(F,(.076,-.085,z+.028),.022,MESSING,li=ROT,dreh=(0,0,55));L=Laub([S,D],6);ring(L,(0,.0,z-.05),.095,.1,13,.19,.046,.5,45,315);ring(L,(0,.01,z+.03),.09,.1,12,.19,.046,.42,60,300,ver=.5);ring(L,(0,.01,z+.09),.06,.07,8,.17,.044,.4,70,290);L.in_(F,'head')
    F.add(tr(lathe([(.09,0),(.115,.01),(.118,.05),(.098,.055)],22,.95,1.06),(0,.0,z+.06),(-6,0,0)),'metall','head',tint=MESSING);pfeifen(F,'head',[((math.sin(a)*.094,-math.cos(a)*.1,z+.1),(-6-math.cos(a)*6,math.degrees(math.sin(a))*.17,math.degrees(a)*.6),.02,.34-.115*abs(a)**1.15) for a in np.linspace(-1.35,1.35,7)],li=LICHT)
    # Schultern, Ärmel, Krallen
    for q,k in(('L',1),('R',-1)):
        L=Laub([S,D],8)
        for i in range(4): ring(L,(k*(.235+.022*i),.01,1.45-.05*i),.09+.012*i,.105+.01*i,11,.24,.056,.4,ver=.5*(i%2),runter=(k*.5,0,-1))
        L.in_(F,'uarm.'+q)
    F.pairadd(lambda:solid(tube([(.24,.01,1.42),(.3,.02,1.25),(.342,.03,1.13),(.37,-.0,1.0),(.386,-.03,.87)],[.08,.074,.074,.1,.145],n=17,res=18,cap=False),.011),'stoff','uarm',tint=T,soft=['uarm.L','farm.L'],ang=70);F.pairadd(lambda:tube([(.386,-.028,.885),(.388,-.032,.86)],[.15,.153],n=3,res=20,cap=False),'metall','farm',tint=MESSING);F.pairadd(lambda:hand(j,1.2),'schale','hand',tint=(.05,.042,.045),ang=60);F.pairadd(lambda:kralle_fuss(j,1.3),'schale','foot',tint=(.05,.042,.045))
    # Richtschwert: durchbrochene Klinge mit Fenstern
    s=[(tube([(0,0,-.2),(0,0,.16)],[.018,.02],n=4,res=10),'leder',OCKER,60),(tr(lathe([(.001,-.05),(.035,-.03),(.045,0),(.03,.03),(.018,.04)],12),(0,0,-.23)),'metall',MESSING,40),(tube([(-.17,0,.22),(-.09,0,.165),(0,0,.18),(.09,0,.165),(.17,0,.22)],[(.012,.014),(.022,.024),(.03,.03),(.022,.024),(.012,.014)],n=17,res=9),'metall',MESSING,50),(tr(blade([(0,.05),(.1,.062),(.8,.06),(1.0,.052),(1.18,.001)],.017),(0,0,.2)),'metall',STAHL,25)]
    A,B=[],[]
    for i in range(3): a,b=fenster(.042-.004*i,.15,.046);A.append(tr(a,(0,0,.3+i*.23)));B+=[tr(b.copy(),(0,.04,.3+i*.23)),tr(b,(0,0,.3+i*.23))]
    s+=[(join(*A),'metall',MESSING,35),(join(*B),'licht',ROT,30)];halte(F,s);return F
@eigen(licht=(.30,1.,.62),PFLAUME=(.015,.34,.17),MESSING=(.82,.86,.88),BRAUN=(.80,.80,.78),DUNKEL=(.55,.57,.58),GRAU=(.35,.85,.55),CREME=(.88,.92,.86))
def nyxara():
    """Smaragdgrüne Juwelenspinne, deren silberne Harfe aus dem Hinterleib wächst. Schwachstelle: leuchtender Klangkörper"""
    F=Fig('nyxara',2.75);spinnenrig(F,(34,68,106,146));D=(.008,.085,.055);H=mix(BRAUN,DUNKEL,.3)
    F.add(fuse([tr(sph(.17,1.05,1.2,.78),(0,-.05,.44)),tr(sph(.12,1.1,1,.85),(0,-.21,.45))],.02,3,.7),'schale','body',tint=D,ang=70)
    # Hinterleib: polierter Tropfen mit Blattschuppen und Lichtband
    M=lambda b:tr(b,(0,.42,.62),(-14,0,0));F.add(M(sph(.27,1.,1.3,.88,26,18)),'schale','abd',tint=D);F.add(tube([(0,.05,.47),(0,.14,.5),(0,.2,.54)],[.06,.045,.07],n=6,res=12),'schale','abd',tint=PFLAUME)
    L=Laub([PFLAUME,mix(PFLAUME,GRAU,.4),D],3)
    for i in range(5):
        y=.68-i*.0-(.0);
    for i,(yy,r) in enumerate(((.17,.17),(.3,.245),(.43,.27),(.56,.24),(.68,.16))): ring(L,(0,yy,.62+(yy-.42)*.24),r*1.0,r*.88,15,.2,.056,.3,ver=.5*(i%2),runter=(0,1,.22),k=lambda a:0 if abs(abs(a%360-180)-180)>60 else 1)
    L.in_(F,'abd')
    A,B=[],[]
    for k in(-1,1):
        for i in range(3): a,b=fenster(.06-.008*i,.15-.02*i,.03);R=Matrix.Translation((k*.292,.32+.13*i,.60+.035*i))@Matrix.Rotation(math.radians(k*90),4,'Z')@Matrix.Rotation(math.radians(0),4,'X');a.transform(R);b.transform(R);A.append(a);B.append(b)
    F.add(join(*A),'metall','abd',tint=MESSING);F.add(join(*B),'licht','abd',tint=LICHT,wear=0)
    # Harfe auf dem Rücken
    P=[(0,.2,.8),(0,.12,1.1),(0,.2,1.36),(0,.36,1.32),(0,.52,1.38),(0,.72,1.26),(0,.8,1.2)];F.add(tube(P,[(.034,.04),(.03,.036),(.04,.046),(.034,.038),(.034,.038),(.03,.034),(.026,.03)],n=33,res=11,up=(1,0,0)),'metall','abd',tint=MESSING);F.add(tube([(0,.2,.82),(0,.46,.9),(0,.68,1.02),(0,.8,1.2)],[(.05,.045),(.062,.05),(.052,.045),(.03,.03)],n=17,res=11,up=(1,0,0)),'holz','abd',tint=H)
    F.add(join(tr(sph(.05,u=12,v=9),(0,.8,1.2)),tube([(0,.2,1.36),(0,.1,1.42),(0,.06,1.36),(0,.1,1.32)],[.034,.028,.022,.012],n=13,res=9)),'metall','abd',tint=MESSING);C=spline(P[2:],12);U=spline([(0,.22,.84),(0,.46,.92),(0,.68,1.03),(0,.79,1.18)],12);F.add(join(*[tube([V(*C[i]),V(*U[i])],.0045,n=2,res=5) for i in range(1,11)]),'licht','abd',tint=(1.,.62,.3),wear=0)
    # Kopf: viele Augen, Kragen, Mondstirn
    for x,y,z_,r in((.05,-.315,.485,.034),(.115,-.262,.5,.021),(.034,-.29,.545,.02),(.085,-.24,.55,.015)): auge(F,(x,y,z_),r,D if r>.03 else None,li=ROT,bone='body',dreh=(0,0,20))
    F.add(tr(mond(.075,.016,.45),(0,-.225,.6),(-28,-90,0)),'metall','body',tint=MESSING);F.add(join(*[tr(sph(.026-.004*(i%2),1,1,1,10,7),(math.sin(a)*.17,-.07+.02*(i%2),.455+math.cos(a)*.125)) for i,a in enumerate(np.linspace(-2.2,2.2,15))]),'metall','body',tint=MESSING)
    for q,s in(('L',1),('R',-1)): F.add(tube([(s*.06,-.28,.42),(s*.085,-.37,.36),(s*.07,-.41,.27),(s*.03,-.38,.19)],[.036,.034,.024,.001],n=13,res=10),'bein','fang'+q,tint=CREME);F.add(tr(reif((s*.078,-.345,.38),.034,.012,.01,rot=(50,0,0),seg=14)),'metall','fang'+q,tint=MESSING);F.add(tube([(s*.1,-.24,.42),(s*.17,-.37,.46),(s*.18,-.47,.36),(s*.15,-.5,.25)],[.024,.024,.02,.012],n=13,res=8),'schale','palp'+q,tint=PFLAUME)
    for i in range(4):
        for q in 'LR': bein_spinne(F,i,q,.03,1,D,MESSING,[PFLAUME,mix(PFLAUME,GRAU,.35)])
    return F
JO=dict(hip=(.2,.02,.72),knee=(.24,-.03,.42),ank=(.25,.0,.12),toe=(.26,-.2,.05),sh=(.46,.0,1.34),el=(.61,.03,.96),wr=(.65,-.03,.62),ha=(.66,-.05,.5))
@eigen(licht=(1.,.78,.36),BRAUN=(.80,.74,.62),DUNKEL=(.035,.20,.24),OCKER=(.05,.30,.34),MESSING=(.95,.66,.18),STAHL=(.80,.82,.86),GREIGE=(.05,.26,.30),CREME=(.92,.90,.84),GRAU=(.04,.20,.24))
def orgrimm():
    """Wandelnde Barockorgel, weiß lackiert mit Gold und Petrol: Prospekt als Brust, Pfeifen auf Schultern und Rücken, Holzfäuste. Schwachstelle: Rosettenfenster"""
    F=Fig('orgrimm',2.05);m=dict(pelvis=((0,0,.74),(0,0,.88)),spine=((0,0,.88),(0,0,1.02)),chest=((0,0,1.02),(0,0,1.4)),neck=((0,-.1,1.42),(0,-.16,1.5)),head=((0,-.14,1.47),(0,-.2,1.7)),jaw=((0,-.17,1.5),(0,-.33,1.42)));rig(F,kiefer=True,J=JO,mitte=m);H=BRAUN;H2=DUNKEL;K=mix(BRAUN,OCKER,.92)
    def kasten(b,p,s,rot=(0,0,0),t=H,tp=1.,bev=.025): F.add(tr(box(*s,bev,2,tp),p,rot),'holz',b,tint=t,ang=40)
    # Gehäuse
    kasten('pelvis',(0,.01,.78),(.42,.32,.2),t=H2);kasten('spine',(0,.01,.92),(.34,.28,.16),t=K);kasten('chest',(0,.03,1.2),(.66,.44,.44));kasten('chest',(0,.02,1.0),(.56,.4,.07),t=K);kasten('chest',(0,.02,1.43),(.74,.5,.07),t=K);kasten('chest',(0,.02,1.49),(.6,.42,.05),t=H2)
    # Manual (Tasten) am Bauch, Pedale am Becken
    F.add(join(*[tr(box(.036,.13,.03,.005,1),(-.234+.039*i,-.235,1.005),(8,0,0)) for i in range(13)]),'bein','chest',tint=CREME);F.add(join(*[tr(box(.022,.08,.03,.004,1),(-.215+.039*i,-.215,1.028),(8,0,0)) for i in range(12) if i%7 not in(2,6)]),'schale','chest',tint=RUSS)
    # Rosette
    c=V(0,-.2,1.235);q=lambda b:tr(b,c,(90,0,0));F.add(q(lathe([(.115,-.01),(.15,.0),(.155,.03),(.135,.05),(.112,.03)],28)),'metall','chest',tint=MESSING,ang=50);F.add(q(lathe([(0,.012),(.115,.012)],28)),'licht','chest',tint=(1.,.5,.2),wear=0);Z=[tube([(0,0,.02),(math.cos(a)*.115,math.sin(a)*.115,.02)],.008,n=2,res=6) for a in np.linspace(0,2*math.pi,9)[:-1]]+[tr(lathe([(.034,-.006),(.046,-.006),(.046,.008),(.034,.008)],14),(math.cos(a)*.074,math.sin(a)*.074,.02)) for a in np.linspace(.39,2*math.pi+.39,9)[:-1]]+[tr(sph(.026,1,1,.6,10,7),(0,0,.022))];F.add(q(join(*Z)),'metall','chest',tint=MESSING)
    pfeifen(F,'chest',[((k*(.2+.052*i),-.215,1.045),(0,0,0),.022,.34-.045*i) for k in(-1,1) for i in range(3)])
    # Pfeifenwald auf Rücken und Schultern, zur Mitte hin höher
    P=[((x,.1+.0*abs(x),1.49),(-5,x*16,0),.045-.012*abs(x),.62-abs(x)*.75) for x in np.linspace(-.3,.3,7)]+[((x,.19,1.46),(-11,x*20,0),.05,.8-abs(x)*.8) for x in np.linspace(-.25,.25,6)];pfeifen(F,'chest',P)
    for q_,k in(('L',1),('R',-1)): pfeifen(F,'uarm.'+q_,[((k*(.44+.07*i),.02+.05*(i%2),1.5-.03*i),(-4,k*(14+9*i),0),.033,.34-.06*i) for i in range(3)])
    # Balg am Rücken
    F.add(join(*[tr(box(.5-.05*(i%2),.055,.4-.04*(i%2),.018,1),(0,.27+.05*i,1.18)) for i in range(4)]),'leder','chest',tint=OCKER);kasten('chest',(0,.47,1.18),(.5,.04,.42),t=H2,bev=.012)
    # Kopf: Spitzgiebel mit Augenfenstern, Kiefer aus Tasten
    z=1.6;F.add(tr(prism([(-.15,-.1),(.15,-.1),(.15,.06),(0,.24),(-.15,.06)],.26,.016,2),(0,-.19,z)),'holz','head',tint=H,ang=40);F.add(join(*[tr(box(.035,.3,.265,.01,1),(k*.082,-.19,z+.158),(0,-k*39.8,0)) for k in(-1,1)],tr(lathe([(.02,0),(.034,.02),(.014,.05),(.001,.12)],10),(0,-.19,z+.235)),tr(box(.33,.29,.035,.008,1),(0,-.19,z-.085))),'metall','head',tint=MESSING)
    x,y=[],[]
    for k in(-1,1): a,b=fenster(.05,.11,.03);x.append(tr(a,(k*.068,-.322,z-.035)));y.append(tr(b,(k*.068,-.326,z-.035)))
    F.add(join(*x),'metall','head',tint=MESSING);F.add(join(*y),'licht','head',tint=ROT,wear=0);F.add(tr(mond(.035,.02),(0,-.325,z+.13),(0,-90,0)),'metall','head',tint=MESSING);F.add(join(*[tr(box(.03,.03,.05,.005,1),(-.102+.034*i,-.31,z-.122)) for i in range(7)]),'bein','head',tint=CREME);kasten('jaw',(0,-.2,z-.185),(.27,.25,.055),t=H2,bev=.014);F.add(join(*[tr(box(.03,.03,.045,.005,1),(-.102+.034*i,-.31,z-.145)) for i in range(7)]),'bein','jaw',tint=CREME);F.add(tube([(0,-.03,1.4),(0,-.12,1.52)],[.13,.11],n=4,res=14),'leder','neck',tint=OCKER)
    # Arme: Balken mit Messingbändern, Faust aus Holzblöcken
    F.pairadd(lambda:tr(sph(.15,1,1.05,1,18,13),(.46,0,1.34)),'holz','uarm',tint=K);F.pairadd(lambda:tr(reif((0,0,0),.152,.02,.014,seg=24),(.46,0,1.34),(0,60,0)),'metall','uarm',tint=MESSING);F.pairadd(lambda:tr(box(.2,.21,.32,.03,2),(.53,.015,1.16),(0,-21,0)),'holz','uarm',tint=H,ang=40);F.pairadd(lambda:gelenk(JO['el'],.115,u=16),'leder','farm',tint=OCKER)
    F.pairadd(lambda:tr(box(.27,.29,.34,.035,2,.8),(.632,.0,.77),(0,172,0)),'holz','farm',tint=H,ang=40);F.pairadd(lambda:join(*[tr(box(.29-.02*i,.31-.02*i,.04,.012,2),(.645-.012*i,.0,.68+.16*i),(0,-7,0)) for i in(0,1)]),'metall','farm',tint=MESSING,ang=40)
    for q_,k in(('L',1),('R',-1)): pfeifen(F,'farm.'+q_,[((k*(.77),.0+.075*(i-1),.66),(0,-k*4,k*90),.028,.34+.05*(i==1)) for i in range(3)])
    F.pairadd(lambda:join(tr(box(.26,.28,.16,.03,2),(.65,-.03,.53)),*[tr(box(.076,.12,.12,.018,2),(.65+(i-1)*.086,-.15,.47),(14,0,0)) for i in range(3)],*[tr(box(.072,.14,.09,.018,2),(.65+(i-1)*.086,-.1,.39),(-10,0,0)) for i in range(3)],tr(box(.09,.15,.1,.018,2),(.505,-.1,.48),(18,0,-20))),'holz','hand',tint=K,ang=40)
    # Beine
    F.pairadd(lambda:tr(box(.24,.26,.27,.035,2),(.21,.0,.6)),'holz','thigh',tint=H,ang=40);F.pairadd(lambda:gelenk(JO['knee'],.11,u=16),'leder','shin',tint=OCKER);F.pairadd(lambda:tr(box(.27,.29,.27,.03,2,.8),(.245,.0,.27),(180,0,0) if 0 else (0,0,0)),'holz','shin',tint=H,ang=40);F.pairadd(lambda:join(tr(box(.29,.31,.045,.012,2),(.245,0,.17)),tr(box(.25,.27,.04,.012,2),(.21,0,.7))),'metall','shin',tint=MESSING,ang=40);F.pairadd(lambda:tr(box(.32,.42,.13,.035,2,.86),(.25,-.05,.066)),'holz','foot',tint=H2,ang=40)
    a,b=[],[]
    for k in(-1,1): A_,B_=fenster(.07,.15,.03);F.add(tr(A_,(k*.245,-.142,.24),(0,0,0)),'metall','shin.'+('L' if k>0 else 'R'),tint=MESSING);F.add(tr(B_,(k*.245,-.145,.24)),'licht','shin.'+('L' if k>0 else 'R'),tint=(1.,.5,.2),wear=0)
    # Blattschnitzwerk
    L=Laub([MESSING],3)
    for k in(-1,1):
        for i in range(5): L.add((k*(.34+.004*i),-.2,1.06+.075*i),(k*.55,-.25,1),(k*.3,-1,.1),.15,.036)
        for i in range(4): L.add((k*(.04+.0*i+.075*i),-.24,1.43),(k*.9,-.1,.42),(0,-1,.3),.13,.032)
    L.in_(F,'chest','metall');L=Laub([GREIGE,CREME,GRAU],5);ring(L,(0,.02,.72),.24,.19,18,.26,.07,.2);L.in_(F,'pelvis');return F
JA=dict(J,sh=(.24,.0,1.44),el=(.36,.03,1.15),wr=(.43,-.05,.9),ha=(.44,-.08,.8),hip=(.11,0,.92),knee=(.15,-.1,.52),ank=(.14,.06,.12),toe=(.15,-.12,.03))
def fluegel(u,v):
    """Vorderflügel eines Schwärmers in der Ebene (raus, hoch): u 0..1 nach außen, v 0..1 von Vorder- zu Hinterkante"""
    o=V(.08+1.32*u,0,1.36+.82*u**.8*(1-.18*u));h=V(.06+1.02*u+.16*math.sin(u*3.1),0,1.22-.75*math.sin(min(1,u*1.15)*math.pi*.5)+.95*u**3.2);z=.022*math.cos(u*math.pi*7)*(v**3)*(u>.2);return o.lerp(h,v)+V(0,.07*math.sin(v*math.pi)*(1-u*.4)+.16*u*u,z)
@eigen(licht=(.72,.25,1.),OCKER=(.95,.50,.015),BRAUN=(.30,.10,.01),PFLAUME=(.20,.04,.34),CREME=(.94,.92,.86))
def atropos():
    """Totenkopfschwärmer: dunkles Gegenstück zu Vesper. Schwachstelle: glühender Schädel auf der Brust"""
    F=Fig('atropos',1.78);m=dict(jaw=((0,-.03,1.6),(0,-.12,1.55)));rig(F,kiefer=True,J=JA,mitte=m)
    for q,s in(('L',1),('R',-1)): F.bone('wa'+q,'chest',(s*.08,.13,1.36),(s*.45,.16,1.6));F.bone('wb'+q,'wa'+q,(s*.5,.17,1.55),(s*.95,.24,1.8));F.bone('wc'+q,'wb'+q,(s*.95,.25,1.7),(s*1.4,.32,1.9))
    for i in range(4): F.bone(f'tail{i}','pelvis' if i==0 else f'tail{i-1}',(0,.1+.13*i,.95-.13*i),(0,.23+.13*i,.82-.13*i))
    D=(.022,.016,.028);G=OCKER;S=(.018,.013,.018);T_=mix(OCKER,BRAUN,.2)
    F.add(fuse([tr(sph(.15,1.02,.85,.9),(0,.01,1.0)),tr(sph(.19,1.15,.88,1.02),(0,.02,1.32)),tube([(0,.01,1.05),(0,.0,1.25)],[.11,.13],n=4)],.02,3,.7),'schale','chest',tint=D,soft=['pelvis','spine','chest'],ang=70);F.add(join(*[reif((0,.01,1.02+.05*i),.125+.008*i,.018,.018,1.05,.86,seg=22) for i in range(4)]),'schale','spine',tint=PFLAUME,soft=['pelvis','spine'])
    # Pelzkragen aus Blättern, vorne die Schädelzeichnung
    L=Laub([S,D,mix(S,BRAUN,.6)],3)
    for i in range(4): ring(L,(0,.01,1.42-.075*i),.215-.01*max(0,i-1),.18-.006*i,19,.21,.056,.4,ver=.5*(i%2))
    L.in_(F,'chest');L=Laub([G,T_],4);ring(L,(0,.01,1.48),.17,.145,18,.2,.052,.68);ring(L,(0,.0,1.53),.11,.1,14,.16,.045,.85,ver=.5);L.in_(F,'chest')
    sk=prism([(-.075,.06),(-.045,.1),(0,.112),(.045,.1),(.075,.06),(.078,.01),(.058,-.03),(.04,-.045),(.038,-.085),(0,-.095),(-.038,-.085),(-.04,-.045),(-.058,-.03),(-.078,.01)],.04,.012,2);w=lambda b:tr(b,(0,-.225,1.27),(5,0,0),1.25);F.add(w(sk),'bein','chest',tint=CREME);F.add(w(join(*[tr(sph(.023,1.05,.6,1.1,12,9),(k*.032,-.016,.022)) for k in(-1,1)],leg(blatt(.036,.012,.01,0),(0,-.02,-.03),(0,0,1),(0,-1,0)),*[tr(box(.006,.02,.03),(x,-.014,-.07)) for x in(-.02,0,.02)])),'licht','chest',tint=ROT,wear=0)
    # Kopf: Falteraugen, Fühler, Rüssel als Kiefer
    z=1.67;F.add(fuse([tr(sph(.1,1.,1.05,.98),(0,-.01,z)),tr(sph(.06,1,1.1,.8),(0,-.08,z-.04)),tube([(0,0,1.48),(0,0,1.62)],[.08,.08],n=4)],.012,3,.6),'schale','head',tint=D,ang=70,soft=['neck','head']);auge(F,(.073,-.066,z+.02),.044,PFLAUME,li=ROT,dreh=(0,0,42));L=Laub([G,S,T_],6);ring(L,(0,.0,z+.06),.085,.085,11,.15,.044,.45,55,305);ring(L,(0,.01,z-.02),.09,.095,12,.17,.046,.55,55,305,ver=.5);L.add((-.02,-.085,z+.1),(-.1,-.35,1),(0,-1,.2),.16,.034);L.add((.02,-.085,z+.1),(.1,-.35,1),(0,-1,.2),.16,.034);L.in_(F,'head')
    F.add(join(*[tube([(k*.018,-.1,z-.06),(k*.03,-.15,z-.12),(k*.028,-.16,z-.2),(k*.012,-.13,z-.25)],[.024,.022,.016,.001],n=11,res=8) for k in(-1,1)]),'bein','jaw',tint=CREME)
    for k in(-1,1):
        C=spline([(k*.04,-.04,z+.09),(k*.13,-.08,z+.26),(k*.3,-.07,z+.38),(k*.46,-.02,z+.38)],20);F.add(tube([V(*c) for c in C[::3]],[.016,.015,.014,.013,.011,.009,.004],n=20,res=7),'schale','head',tint=PFLAUME);Z=[]
        for i in range(2,19):
            d=V(*C[min(19,i+1)])-V(*C[i-1]);d.normalize();s_=math.sin(i/19*math.pi)**.6*.13+.02;n=V(-d.z*k,0,d.x*k).normalized()
            for g in(1,-1): Z.append(leg(blatt(s_,.009,.007,.12,.4,2),C[i],n*g+d*.7,(0,-1,0)))
        F.add(join(*Z),'feder','head',tint=T_)
    # Arme, Beine
    for q,k in(('L',1),('R',-1)):
        L=Laub([S,mix(S,BRAUN,.6)],8);ring(L,(k*.245,.0,1.46),.09,.1,11,.2,.052,.5,runter=(k*.6,0,-1));ring(L,(k*.275,.005,1.4),.09,.1,11,.2,.052,.4,ver=.5,runter=(k*.5,0,-1));L.in_(F,'uarm.'+q);L=Laub([G,T_],9);ring(L,(k*.42,-.035,.97),.05,.055,10,.13,.036,.5,runter=(k*.2,-.25,-1));L.in_(F,'farm.'+q);L=Laub([S,mix(S,BRAUN,.6)],10);ring(L,(k*.12,-.01,.9),.12,.12,12,.24,.06,.25);ring(L,(k*.13,-.03,.8),.11,.11,12,.22,.056,.25,ver=.5);L.in_(F,'thigh.'+q);L=Laub([G,T_],11);ring(L,(k*.143,.03,.24),.046,.05,10,.12,.034,.55);L.in_(F,'shin.'+q)
    F.pairadd(lambda:join(glied(JA['sh'],JA['el'],.06,.046),gelenk(JA['el'],.053)),'schale','uarm',tint=D);F.pairadd(lambda:join(glied(JA['el'],JA['wr'],.05,.04,1.3)),'schale','farm',tint=D)
    def klaue():
        x,y,z=JA['ha'];L=[tr(sph(.042,1,.9,1.2,10,7),(x-.004,y+.02,z+.06))]
        for i in range(4): e=(i-1.5)*.03;L.append(tube([(x+e*.7,y+.02,z+.05),(x+e*1.2,y-.035,z-.01),(x+e*1.5,y-.045,z-.09),(x+e*1.5,y+.01,z-.2)],[.018,.017,.014,.001],n=11,res=7))
        L.append(tube([(x-.03,y-.0,z+.06),(x-.075,y-.03,z+.0),(x-.07,y-.03,z-.09)],[.018,.016,.001],n=8,res=7));return join(*L)
    F.pairadd(klaue,'schale','hand',tint=D,ang=70);F.pairadd(lambda:join(glied(JA['hip'],JA['knee'],.09,.055),gelenk(JA['knee'],.06)),'schale','thigh',tint=D);F.pairadd(lambda:glied(JA['knee'],JA['ank'],.054,.036,1.25),'schale','shin',tint=D);F.pairadd(lambda:kralle_fuss(JA,1.3),'schale','foot',tint=D)
    # Hinterleib: gestreift wie bei Vesper, läuft in einen Dorn aus
    for i in range(4):
        r=(.125,.115,.088,.055)[i];p=V(0,.1+.13*i,.95-.13*i);d=V(0,1,-1).normalized();f=lambda b:leg(tr(b,(0,0,0),(-90,0,0)),p,d,(0,1,1));F.add(f(lathe([(r*.7,-.03),(r,.03),(r*1.02,.1),(r*.86,.16),(r*.5,.2)],20)),'schale',f'tail{i}',tint=D);F.add(f(reif((0,0,.055),r*1.0,.017,.014,seg=20)),'feder',f'tail{i}',tint=G);L=Laub([S,T_],14+i);ring(L,p+d*.02,r*1.0,r*1.0,10,.13-.012*i,.036,.4,runter=d);L.in_(F,f'tail{i}')
    F.add(tube([V(0,.56,.49),V(0,.68,.38),V(0,.74,.22)],[.036,.024,.001],n=9,res=9),'bein','tail3',tint=CREME)
    # Flügel: Fläche, Adern, Saum, Augenflecken
    def wf(k):
        q='L' if k>0 else 'R'
        def f(c): x=abs(c.x);a=max(0,min(1,(x-.36)/.3));b=max(0,min(1,(x-.82)/.3));return {'wa'+q:1-a,'wb'+q:a*(1-b),'wc'+q:b} if x>.12 else {'wa'+q:.75,'chest':.25}
        return f
    nu,nv=26,10;vs=[fluegel(i/nu,j/nv) for i in range(nu+1) for j in range(nv+1)];fl=_bm(vs,[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]);solid(fl,.01)
    def farbe(c):
        # nächster Punkt im Gitter reicht für Bänder und Flecken
        b=min(range(len(vs)),key=lambda i:(vs[i].x-abs(c.x))**2+(vs[i].z-c.z)**2);u,v=(b//(nv+1))/nu,(b%(nv+1))/nv
        return S if v>.88 or u>.93 else G if v>.74 else mix(PFLAUME,D,.35) if v>.56 else mix(T_,BRAUN,.5) if (u*5)%1<.55 else mix(BRAUN,D,.45)
    hf=[(.06,.15,1.2),(.42,.24,1.1),(.7,.27,.86),(.74,.25,.6),(.52,.22,.5),(.36,.19,.34),(.2,.17,.62)];n_=30;R_=spline(hf,n_);hv=[V(.08,.15,1.14)]+[V(*p)+V(0,0,(.028 if i%4<2 else -.01)*(i>6)) for i,p in enumerate(R_)];
    ri=[hv[0].lerp(p,t) for p in hv[1:] for t in(.35,.7,.88,1.)];vz=[hv[0]]+ri;ff=[]
    for i in range(n_-1): a,b=1+i*4,1+(i+1)*4;ff.append((0,b,a));ff+=[(a+t,b+t,b+t+1,a+t+1) for t in range(3)]
    def hfarbe(c):
        d=(V(abs(c.x),c.y,c.z)-hv[0]);m_=min(range(n_),key=lambda i:-(R_[i][0]-.08)*d.x/max(1e-6,math.hypot(R_[i][0]-.08,R_[i][2]-1.14))-(R_[i][2]-1.14)*d.z/max(1e-6,math.hypot(R_[i][0]-.08,R_[i][2]-1.14)));t=math.hypot(d.x,d.z)/max(1e-6,math.hypot(R_[m_][0]-.08,R_[m_][2]-1.14));return S if t>.94 else G if t>.8 else D if t>.66 else G
    for k in(-1,1):
        a=fl.copy() if k>0 else mirror(fl);F.add(a,'feder','chest',tint=(1,1,1),tintf=farbe,wf=wf(k),ang=60);b=solid(_bm(vz,ff),.009);b=b if k>0 else mirror(b);F.add(b,'feder','chest',tint=(1,1,1),tintf=hfarbe,wf=wf(k),ang=60)
        A=[];g=lambda b:b if k>0 else mirror(b);v0=[fluegel(i/8,0) for i in range(9)];A.append(tube(v0,[.036,.034,.03,.027,.024,.02,.016,.012,.004],n=25,res=8))
        for w0,w1 in((.0,.22),(.0,.42),(.04,.62),(.1,.8),(.2,.94)): A.append(tube([fluegel(w0+(w1-w0)*t,min(1,t**1.1*.98)*(1 if w1<.9 else .55)) for t in(0,.25,.5,.75,1)],[.014,.013,.011,.009,.003],n=13,res=6))
        F.add(g(join(*A)),'schale','chest',tint=S,wf=wf(k),ang=60);p=fluegel(.62,.36);B=lambda r,y,t_,m_='schale',**o:F.add(g(tr(tr(lathe([(0,-.008),(r,-.008),(r,.008),(0,.008)],22),(0,0,0),(90,0,0)),p+V(0,y,0),(0,0,6))),m_,'chest',tint=t_,wf=wf(k),**o)
        B(.13,.0,S);B(.108,-.006,CREME,'feder');B(.085,-.012,PFLAUME,'feder');F.add(g(tr(tr(mond(.058,.03),(0,0,0),(0,-90,0)),p+V(0,-.012,0),(0,0,6))),'licht','chest',tint=ROT,wf=wf(k),wear=0)
    return F
ALLE=dict(corvin=(corvin,.8),nyxara=(nyxara,.85),orgrimm=(orgrimm,.8),atropos=(atropos,.8))
if __name__=='__main__': bauen(ALLE,sys.argv[1:])
