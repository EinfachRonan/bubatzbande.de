# Alles, was in der Oberwelt steht: Bäume, Steine, Häuser, Ruinen. Gleiche Formensprache wie die Figuren: geschnitzte Blätter, Messing, Mond.
# Aufruf: python3 natur.py [namen]  -> OUT/natur.glb; jede Form ein Netz, Bäume zusätzlich als <name>_f (für die Ferne)
from stil import *
from kit import _bm
A={}
def ding(d=1.,ao=1.2):
    def g(f): A[f.__name__]=(f,d,ao);return f
    return g
LAUB=((.30,.36,.07),(.42,.40,.08),(.52,.36,.06),(.24,.31,.08));TANNE=((.05,.15,.095),(.075,.19,.10),(.11,.22,.10));RINDE=(.20,.12,.075);STEIN=(.52,.49,.47);PUTZ=(.74,.64,.49);FACH=(.13,.07,.045);DACH=(.42,.095,.05);DACH2=(.12,.10,.17);MOOS=(.20,.27,.06)
def krone(L,c,r,rz,n,l,w,seg=2,ab=.55,lagen=4,k=None):
    """Blattkugel: überlappende Kränze geschnitzter Blätter von oben nach unten"""
    for i in range(lagen):
        t=(i+.35)/lagen;a=t*math.pi*.62;ring(L,(c[0],c[1],c[2]+math.cos(a)*rz),math.sin(a)*r+.05,math.sin(a)*r+.05,max(4,round(n*(.35+math.sin(a)*.75))),l,w,ab+(1-t)*1.1,ver=(i*.37)%1,k=k,seg=seg,bieg=.3)
def wurzeln(r,h,n=5,seed=1,raus=2.1,res=6):
    q=random.Random(seed);return [tube([(math.cos(a)*r*.4,math.sin(a)*r*.4,h),(math.cos(a)*r*.95,math.sin(a)*r*.95,h*.35),(math.cos(a)*r*raus,math.sin(a)*r*raus,-.06)],[r*.5,r*.42,r*.13],n=4,res=res) for a in [i/n*6.283+q.uniform(-.3,.3) for i in range(n)]]
def puschel(r,n=13,seed=1,u=9,v=6,gr=.56,flach=.84):
    """Laubballen: ein weicher Kern mit runden Buckeln, ruhige große Form wie aus Ton"""
    q=random.Random(seed);L=[sph(r*.84,1,1,flach,u+2,v+1)]
    for i in range(n):
        z=1-1.62*(i+.5)/n;w=i*2.39996+seed;c=math.sqrt(max(0,1-z*z));g=r*gr*q.uniform(.82,1.18);L.append(tr(sph(g,1,1,.92,u,v),(math.cos(w)*c*r*.70,math.sin(w)*c*r*.70,z*r*.70*flach)))
    return join(*L)
def lichtlauf(z0,z1,u=.50,o=1.22):
    """Laub unten satt und dunkel, oben hell"""
    def f(co): t=min(1,max(0,(co.z-z0)/(z1-z0)));k=u+(o-u)*t*t*(3-2*t);return (k,k*(.90+.10*t),k*(1.18-.18*t))
    return f
@ding(1.,1.2)
def eiche():
    F=Fig('eiche');T=[tube([(0,0,-.2),(.08,.02,.8),(-.07,.06,1.8),(.05,0,3.0)],[.46,.31,.25,.17],n=8,res=9)]+wurzeln(.44,.6,5,1,2.0)
    P=[(1.18,.05,3.10,1.06),(-1.10,.50,3.35,1.02),(-.10,-1.05,2.95,.98),(.12,.30,4.35,1.22)]
    for x,y,z,r in P[:3]: T.append(tube([(0,0,1.8),(x*.45,y*.45,2.4),(x*.85,y*.85,z)],[.17,.13,.08],n=5,res=6))
    F.add(join(*T),'holz',None,tint=RINDE,ang=60)
    for i,(x,y,z,r) in enumerate(P): F.add(tr(puschel(r,10,i+2),(x,y,z)),'feder',None,tint=LAUB[i],ang=180,wear=.3,tintf=lichtlauf(2.1,5.3))
    return F
@ding(1.,1.2)
def eiche_f():
    F=Fig('eiche_f');F.add(tube([(0,0,-.2),(0,0,1.6),(.05,0,3.1)],[.38,.27,.17],n=3,res=5),'holz',None,tint=RINDE)
    for i,(x,y,z,r) in enumerate([(1.18,.05,3.10,1.20),(-1.10,.50,3.35,1.16),(-.10,-1.05,2.95,1.12),(.12,.30,4.35,1.38)]): F.add(rough_(tr(sph(r,1,1,.86,9,6),(x,y,z)),.16,1.6,i),'feder',None,tint=LAUB[i],ang=180,wear=0,tintf=lichtlauf(2.1,5.3))
    return F
def rock(r,h,l,seed,seg=27):
    """Tannenstufe: glockiger Rock mit runden Zipfeln am Saum"""
    b=lathe([(r*.52,.10*h),(r*.90,-.02*h),(r,.05*h),(r*.86,.22*h),(r*.52,.50*h),(r*.22,.80*h),(.03,h)],seg)
    for v in b.verts:
        d=math.hypot(v.co.x,v.co.y);k=(d/r)**2;w=math.atan2(v.co.y,v.co.x)*l+seed;c=.5+.5*math.cos(w);f=1-.20*k*(1-c)**1.5;v.co.x*=f;v.co.y*=f;v.co.z+=h*.13*k*(1-c)
    return b
@ding(1.,1.)
def fichte():
    """Tanne: fünf dicke Röcke mit runden Zipfeln"""
    F=Fig('fichte');F.add(join(tube([(0,0,-.2),(.02,0,1.2),(0,0,3.)],[.34,.25,.12],n=5,res=8),*wurzeln(.33,.4,4,3,1.8)),'holz',None,tint=(.17,.09,.06),ang=60)
    for i in range(5): z=1.05+i*.82;r=1.62*(1-i/6.1);F.add(tr(rock(r,1.65-.10*i,9-i,i*1.7),(0,0,z),(0,0,i*23)),'feder',None,tint=TANNE[i%3],ang=70,wear=.3,tintf=lichtlauf(z-.1,z+1.2,.58,1.2))
    return F
@ding(1.,1.)
def fichte_f():
    F=Fig('fichte_f');F.add(tube([(0,0,-.2),(0,0,1.9)],[.31,.2],n=2,res=5),'holz',None,tint=(.17,.09,.06))
    for i in range(4): z=1.05+i*1.05;r=1.62*(1-i/4.9);F.add(tr(lathe([(r*.55,.05),(r*.94,.05),(.06,1.75)],9),(0,0,z),(0,0,i*21)),'feder',None,tint=TANNE[i%3],ang=70,wear=0,tintf=lichtlauf(z-.1,z+1.2,.58,1.2))
    return F
@ding(1.,1.4)
def totbaum():
    F=Fig('totbaum');T=[tube([(0,0,-.2),(.1,.04,.9),(-.06,.1,2.),(.18,0,3.2),(.1,.1,4.1)],[.33,.22,.17,.1,.02],n=9,res=8)]+wurzeln(.33,.5,5,8,2.6)
    for a,z,l,u in ((.4,1.7,1.4,.9),(2.3,2.2,1.5,.6),(4.2,2.7,1.2,.8),(5.4,1.95,1.,.25),(3.2,3.2,.8,.6)):
        d=V(math.cos(a),math.sin(a),0);p=V(0,.05,z);T.append(tube([p,p+d*l*.45+V(0,0,u*.25),p+d*l*.8+V(0,0,u*.8),p+d*l+V(0,0,u*.65)],[.1,.07,.045,.006],n=7,res=6));T.append(tube([p+d*l*.5+V(0,0,u*.3),p+d*l*.62+V(-d.y,d.x,0)*.3+V(0,0,u*.75),p+d*l*.6+V(-d.y,d.x,0)*.55+V(0,0,u*.7)],[.045,.03,.004],n=5,res=5))
    F.add(join(*T),'holz',None,tint=(.17,.135,.13),ang=60);L=Laub((MOOS,(.15,.19,.08)),2)
    for a,z,l in ((.4,2.15,1.),(2.3,2.45,1.1),(4.2,3.1,.8)):
        for i in range(4): L.add((math.cos(a)*l*(.45+.15*i),.05+math.sin(a)*l*(.45+.15*i),z-.08+i*.06),(0,0,-1),(math.cos(a),math.sin(a),.2),.55-.07*i,.06,seg=2)
    L.in_(F,None);return F
@ding(1.,1.4)
def totbaum_f():
    F=Fig('totbaum_f');T=[tube([(0,0,-.2),(-.02,.1,2.),(.1,.1,4.)],[.27,.17,.03],n=4,res=5)]
    for a,z,l,u in ((.4,1.7,1.4,.9),(2.3,2.2,1.5,.6),(4.2,2.7,1.2,.8)): d=V(math.cos(a),math.sin(a),0);p=V(0,.05,z);T.append(tube([p,p+d*l*.6+V(0,0,u*.5),p+d*l+V(0,0,u*.65)],[.1,.06,.01],n=3,res=4))
    F.add(join(*T),'holz',None,tint=(.17,.135,.13),ang=60);return F
def hut(r,h,seg=20): return lathe([(.001,h),(r*.42,h*.93),(r*.78,h*.62),(r*.98,h*.18),(r,.0),(r*.93,-h*.07),(r*.55,h*.1),(r*.16,h*.16)],seg)
@ding(1.,1.6)
def riesenpilz():
    F=Fig('riesenpilz');s=[(0,0,0),(.12,.05,1.1),(-.04,.08,2.2)];F.add(tube([(0,0,-.2),(.02,0,.25),(.12,.05,1.1),(-.04,.08,2.35)],[.42,.33,.22,.25],n=8,res=11),'feder',None,tint=(.70,.62,.48),ang=80);F.add(tr(hut(1.45,.95,22),(-.04,.08,2.15),(6,-5,0)),'schale',None,tint=(.55,.075,.04),ang=60)
    r=random.Random(3);D=[]
    H=tr(hut(1.45,.95,22),(-.04,.08,2.15),(6,-5,0))
    for i in range(13): a=i*2.4;q=.25+.9*math.sqrt((i+.5)/13);p,n=auf(H,(-.04+math.cos(a)*q,.08+math.sin(a)*q,5),(-.04+math.cos(a)*q,.08+math.sin(a)*q,1));b=sph(r.uniform(.08,.16),1,1,.35,8,5);b.transform(Matrix.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4());D.append(b)
    F.add(join(*D),'feder',None,tint=(.88,.80,.62));L=Laub(((.62,.52,.38),(.72,.62,.46)),3);ring(L,(.0,.08,1.95),.22,.22,11,.36,.09,.6,seg=2);L.in_(F,None)
    F.add(join(*[tr(prism([(.26,.0),(1.25,-.06),(1.3,.02),(.3,.17)],.02),(-.04,.08,2.13),(0,0,i*30)) for i in range(12)]),'feder',None,tint=(.80,.62,.40));F.add(join(tr(hut(.3,.22,12),(.62,-.3,.32)),tr(hut(.2,.16,10),(.5,-.62,.2))),'schale',None,tint=(.55,.075,.04));F.add(join(tube([(.55,-.25,-.1),(.62,-.3,.38)],[.09,.07],n=3,res=7),tube([(.5,-.6,-.1),(.5,-.62,.24)],[.06,.05],n=3,res=6)),'feder',None,tint=(.70,.62,.48));return F
@ding(1.,1.6)
def riesenpilz_f():
    F=Fig('riesenpilz_f');F.add(tube([(0,0,-.2),(.1,.05,1.1),(-.04,.08,2.3)],[.36,.23,.24],n=3,res=6),'feder',None,tint=(.70,.62,.48));F.add(tr(lathe([(.001,.95),(.9,.75),(1.45,.1),(1.3,-.02),(.2,.1)],10),(-.04,.08,2.15),(6,-5,0)),'schale',None,tint=(.56,.10,.06),ang=60);return F
@ding(1.,.9)
def busch():
    F=Fig('busch');LB=LAUB
    for i,(x,y,r) in enumerate(((0,0,.52),(.46,.13,.36),(-.40,.20,.38))): F.add(tr(puschel(r,7,i+4,7,5),(x,y,r*.55)),'feder',None,tint=LB[i%len(LB)],ang=180,wear=.3,tintf=lichtlauf(0,.95))
    F.add(join(*[tr(sph(.055,u=6,v=4),(math.cos(i*2.4)*(.25+.045*i),math.sin(i*2.4)*(.25+.03*i)-.12,.86-.055*i-(.1 if i%3==0 else 0))) for i in range(8)]),'schale',None,tint=(.75,.06,.07));return F
@ding(1.,.5)
def farn():
    F=Fig('farn');L=Laub(((.14,.28,.07),(.20,.34,.08)),5)
    for i in range(9): a=i*2.4;d=V(math.cos(a),math.sin(a),0);L.add(d*.05,d*.75+V(0,0,1.35-.07*i),V(0,0,1)-d*.8,.95-.03*i,.115,seg=4,bieg=.34)
    L.in_(F,None);return F
@ding(1.,.5)
def schilf():
    F=Fig('schilf');L=Laub(((.32,.36,.12),(.42,.40,.15)),5)
    for i in range(9): a=i*2.4;d=V(math.cos(a),math.sin(a),0);L.add(d*(.05+.03*i),d*.22+V(0,0,1),d*-1+V(0,0,.2),1.35-.07*i,.045,seg=3,bieg=.2)
    L.in_(F,None);F.add(join(*[tr(tube([(0,0,0),(.01,0,.12),(0,0,.27)],[.02,.034,.016],n=4,res=6),(x,y,z)) for x,y,z in((.06,.05,1.42),(-.12,.1,1.22),(.1,-.16,1.12))]),'feder',None,tint=(.20,.09,.04));F.add(join(*[tube([(x*.5,y*.5,0),(x,y,z)],.011,n=2,res=4) for x,y,z in((.06,.05,1.44),(-.12,.1,1.24),(.1,-.16,1.14))]),'feder',None,tint=(.35,.36,.14));return F
@ding(1.,.4)
def pilze():
    F=Fig('pilze');S=[];H=[]
    for x,y,h,r in ((0,0,.3,.14),(.2,.08,.2,.1),(-.14,.14,.17,.085),(.06,-.19,.13,.075),(-.2,-.08,.22,.09)): S.append(tube([(x*.8,y*.8,-.04),(x,y,h)],[r*.36,r*.26],n=3,res=6));H.append(tr(hut(r,r*.85,10),(x,y,h-.02)))
    F.add(join(*S),'feder',None,tint=(.75,.68,.52));F.add(join(*H),'licht',None,tint=(.12,.55,.42),wear=0);return F
@ding(1.,.4)
def blumen():
    F=Fig('blumen');L=Laub(((.90,.62,.14),(.86,.80,.66),(.50,.20,.45)),5);S=[]
    for i in range(7):
        a=i*2.4;x,y=math.cos(a)*(.08+.05*i),math.sin(a)*(.08+.05*i);h=.42-.03*(i%4);S.append(tube([(x*.6,y*.6,-.03),(x,y,h)],.009,n=2,res=4))
        for j in range(5): b=j/5*6.283+i;L.add((x,y,h),(math.cos(b),math.sin(b),.45),(0,0,1),.145,.062,k=i%3,seg=2)
    F.add(join(*S),'feder',None,tint=(.20,.30,.08));L.in_(F,None);return F
def felsb(sx,sy,sz,seed,sub=1,**k): return stone(sx,sy,sz,seed,20,.06,sub,.02,**k)
@ding(1.,1.2)
def fels_a():
    F=Fig('fels_a');gr=lambda c:(1,1,1) if c.z<.75 else (.72,.80,.42);F.add(join(tr(felsb(2.0,1.7,1.5,3),(0,0,.45)),tr(felsb(1.1,1.,.9,5),(.85,-.35,.2)),tr(felsb(.7,.7,.55,7),(-.75,-.6,.12))),'fels',None,tint=STEIN,ang=32,tintf=gr);return F
@ding(1.,.8)
def fels_b():
    F=Fig('fels_b');F.add(join(tr(felsb(1.2,1.0,.8,13),(0,0,.22)),tr(felsb(.55,.5,.4,15),(.55,-.4,.08))),'fels',None,tint=STEIN,ang=32);return F
@ding(1.,1.6)
def nadel():
    F=Fig('nadel');F.add(join(tr(felsb(2.0,1.7,4.6,23),(0,0,1.7),(4,-5,0)),tr(felsb(1.3,1.2,2.5,25),(.95,-.3,.75),(-5,9,0)),tr(felsb(1.1,1.,1.5,27),(-.95,-.4,.4))),'fels',None,tint=(.50,.47,.52),ang=32);return F
def kris(h,r,s=6): return lathe([(r*.7,0),(r,h*.2),(r*.86,h*.72),(.001,h)],s)
@ding(1.,.8)
def kristall():
    F=Fig('kristall');F.add(join(tr(kris(1.5,.2),(0,0,-.1),(5,6,0)),tr(kris(1.,.15),(.24,-.05,-.08),(8,26,20)),tr(kris(.85,.14),(-.22,.06,-.08),(-6,-28,0)),tr(kris(.6,.11),(.02,-.26,-.06),(32,0,0))),'licht',None,tint=(.16,.32,.62),ang=10,wear=0);F.add(join(tr(felsb(.9,.8,.4,31),(0,0,.05)),tr(felsb(.4,.4,.3,33),(.4,.2,.05))),'fels',None,tint=(.42,.40,.48),ang=32);return F
@ding(1.,.8)
def grab():
    F=Fig('grab');F.add(tr(lanzett(.72,1.15,.17,4),(0,0,-.05),(4,2,0)),'fels',None,tint=(.56,.54,.52),ang=30);F.add(tr(tr(mond(.17,.03),(0,0,0),(0,-90,0)),(.01,-.13,.68),(4,2,0)),'metall',None,tint=(.42,.36,.2));F.add(tr(box(.95,.42,.16,.03,1),(0,0,.04)),'fels',None,tint=STEIN);L=Laub((MOOS,),3);[L.add((-.3+.1*i,-.12,.12),(0,-.3,1),(0,-1,.3),.22,.035,seg=1) for i in range(6)];L.in_(F,None);return F
def saeulenstamm(h,r=.36,seg=14): return lathe([(r*1.5,-.1),(r*1.5,.16),(r*1.25,.2),(r*1.3,.32),(r,.42),(r*.94,h)],seg)
@ding(1.,1.4)
def saeule():
    F=Fig('saeule');c=saeulenstamm(3.4)
    for v in c.verts:
        if v.co.z>3.: v.co.z+=math.sin(math.atan2(v.co.y,v.co.x)*2+1)*.35+v.co.x*.5
    F.add(c,'fels',None,tint=(.66,.61,.54),ang=40);F.add(tr(lathe([(.02,3.3),(.32,3.35)],10),(0,0,-.05)),'fels',None,tint=(.5,.46,.42));F.add(reif((0,0,.5),.35,.03,.03,seg=14),'metall',None,tint=MESSING);L=Laub((MOOS,(.28,.33,.09)),7)
    for i in range(16): a=i*.42;L.add((math.cos(a)*.36,math.sin(a)*.36,.45+i*.17),(math.cos(a)*.5,math.sin(a)*.5,-1),(math.cos(a),math.sin(a),.4),.26,.09,seg=2)
    L.in_(F,None);F.add(tr(felsb(.6,.5,.4,43),(.7,-.4,.1)),'fels',None,tint=(.6,.56,.5));return F
def quader(L,W,seed=1,h=.42,th=.5,b=.8,v=.05):
    """Mauer aus einzelnen Quadern: L = Liste je Reihe [(x0,x1)]"""
    r=random.Random(seed);o=[]
    for i,(x0,x1) in enumerate(L):
        x=x0-(b*.5 if i%2 else 0)
        while x<x1-.05:
            a=max(x0,x);e=min(x1,x+b*r.uniform(.85,1.12))
            if e-a>.16: o.append(tr(box(e-a-.03,th+r.uniform(-.03,.03),h-.03,.035,1),((a+e)/2,r.uniform(-.02,.02),h*(i+.5)-.06),(0,0,r.uniform(-1,1))))
            x=e if e<x1 else x1
    return join(*o)
@ding(1.,1.2)
def mauerrest():
    F=Fig('mauerrest');F.add(quader([(-1.7,1.7),(-1.7,1.7),(-1.7,1.2),(-1.7,.6),(-1.5,-.2),(-1.4,-.6)],1,4),'fels',None,tint=(.60,.55,.49),ang=35,tintf=lambda c:(1,1,1) if noise.noise(c*1.3)<.15 else (.75,.82,.55));L=Laub((MOOS,(.28,.33,.09)),7)
    for i in range(12): L.add((-1.1+.21*i,-.27,1.6-.1*i),(0,-.2,-1),(0,-1,.3),.3,.1,seg=2)
    L.in_(F,None);F.add(join(tr(felsb(.5,.45,.35,45),(1.6,-.6,.1)),tr(felsb(.35,.35,.25,46),(1.1,-.8,.06))),'fels',None,tint=(.58,.53,.47));return F
@ding(1.,1.4)
def bogen():
    F=Fig('bogen');T=(.64,.58,.51);Q=[]
    for k in(-1,1): Q.append(tr(quader([(-.45,.45)]*6,1,5+k,.44,.8,.95),(k*1.75,0,0)))
    r=1.75
    for i in range(11): a=math.radians(8+i*16.4);Q.append(tr(box(.5,.78,.62,.04,1),(math.cos(a)*r*1.02,0,2.55+math.sin(a)*r*1.12),(0,90-math.degrees(a)+0,0)))
    F.add(join(*Q),'fels',None,tint=T,ang=35);a,b=fenster(.34,.62,.1);F.add(tr(a,(0,-.42,4.32)),'metall',None,tint=MESSING);F.add(tr(b,(0,-.45,4.32)),'licht',None,tint=LICHT,wear=0);L=Laub((MOOS,(.28,.33,.09)),7)
    for i in range(14): a=math.radians(20+i*7);L.add((math.cos(a)*2.05,-.4,2.55+math.sin(a)*2.2),(0,-.1,-1),(0,-1,.2),.45,.12,seg=2)
    L.in_(F,None);return F
@ding(1.,2.)
def thronruine():
    """Orgrimms Platz: eingestürzter Thronsaal mit zerbrochenem Steinthron, Strebepfeilern und zerrissenen Bannern"""
    F=Fig('thronruine');W=(.60,.55,.50);h=lambda x:2.2+2.6*max(0,1-abs(x)/3.9)**.7+.5*math.sin(x*5.1)*(abs(x)>1.4);Q=[];r=random.Random(9)
    for i in range(9):
        z=.28+i*.56
        for j in range(8):
            x=-3.55+(j+(i%2)*.5)*.95
            if x>3.7 or z>h(x) or (abs(x)<.62 and 2.9<z<4.3): continue
            Q.append(tr(box(.92,.72+r.uniform(-.05,.05),.54,.045,1),(x,.55+r.uniform(-.03,.03),z),(0,r.uniform(-1.2,1.2),r.uniform(-1.5,1.5))))
    for k in(-1,1):
        for i in range(6-(k>0)*2): Q.append(tr(box(.78-.05*i,1.25-.12*i,.56,.05,1),(k*2.75,.25+.03*i,.28+i*.56),(0,0,r.uniform(-3,3))))
    F.add(join(*Q),'fels',None,tint=W,ang=35);F.add(tr(bogenrohr(1.35,1.75,.12,5,7),(0,.25,2.75)),'fels',None,tint=(.45,.41,.38))
    # Stufen und Thron, die Lehne schräg abgebrochen
    F.add(join(tr(box(3.2,1.5,.24,.05,1),(0,-.35,.1)),tr(box(2.3,1.1,.24,.05,1),(0,-.2,.33)),tr(box(1.3,.95,.5,.05,1),(0,-.15,.68)),tr(prism([(-.68,0),(.68,0),(.68,1.5),(.38,1.95),(.1,1.72),(-.18,2.05),(-.42,1.5),(-.68,1.3)],.28,.04,1),(0,.18,.85)),*[tr(box(.26,.95,.5,.05,1),(k*.6,-.18,1.1)) for k in(-1,1)],*[tr(sph(.17,1,1,1,10,7),(k*.6,-.62,1.36)) for k in(-1,1)]),'fels',None,tint=(.40,.38,.42),ang=35)
    F.add(join(tr(reif((0,0,0),.24,.04,.05,seg=18),(0,.02,1.72),(90,0,0)),*[tr(prism([(-.05,0),(.05,0),(0,.2)],.05),(math.sin(a)*.25,.0,1.72+math.cos(a)*.25),(0,math.degrees(a),0)) for a in np.linspace(0,math.tau,9)[:-1]]),'metall',None,tint=MESSING);F.add(tr(lathe([(0,.03),(.2,.02),(.2,-.02),(0,-.03)],18),(0,.02,1.72),(90,0,0)),'licht',None,tint=(1.,.42,.10),wear=0)
    # Banner, Schwerter im Boden, Trümmer
    for k,l in((-1,2.),(1,1.5)):
        F.add(tr(tube([(-.55,0,0),(.55,0,0)],.05,n=2,res=6),(k*1.65,.0,3.35 if k<0 else 2.9)),'holz',None,tint=FACH);F.add(tr(bahn(.44,.40,l,.03,zack=.35,bieg=.06),(k*1.65,-.02,3.33 if k<0 else 2.88),(0,k*3,0)),'stoff',None,tint=(.40,.035,.04));F.add(tr(tr(prism([(0,-.22),(.17,0),(0,.22),(-.17,0)],.03),(0,0,0)),(k*1.65,-.09,2.5 if k<0 else 2.2)),'metall',None,tint=MESSING)
    for x,y,w,q in((-2.3,-1.0,10,14),(2.35,-1.1,-16,-20)): F.add(tr(join(blade([(0,.07),(1.0,.06),(1.05,.05)],.03),tr(box(.42,.07,.07,.01,1),(0,0,1.1)),tr(lathe([(.03,0),(.03,.3),(.06,.34),(0,.4)],8),(0,0,1.12))),(x,y,-.05),(w,q,20)),'metall',None,tint=(.46,.44,.45),ang=30)
    F.add(join(tr(felsb(.8,.7,.5,51),(-3.0,-1.1,.12)),tr(felsb(.6,.5,.4,52),(3.1,-1.2,.1)),tr(box(.9,.6,.5,.05,1),(1.75,-1.0,.16),(12,20,35))),'fels',None,tint=STEIN);L=Laub((MOOS,(.28,.33,.09)),5)
    for i in range(16): x=-3.4+i*.45;L.add((x,.16,min(4.9,h(x))-.1),(r.uniform(-.2,.2),-.1,-1),(0,-1,.2),r.uniform(.35,.8),.12,seg=2)
    L.in_(F,None);return F
@ding(1.,1.6)
def mondtor():
    """Steinkreis der Mondklippen: zwei Steine, Deckstein mit Messingmond"""
    F=Fig('mondtor');F.add(join(*[tr(felsb(1.15,1.,4.6,61+k),(k*1.9,0,1.8),(0,k*-2,0)) for k in(-1,1)],tr(felsb(5.6,1.15,.95,65),(0,0,4.3))),'fels',None,tint=(.55,.53,.60),ang=32);F.add(tr(tr(mond(.55,.09),(0,0,0),(0,-90,0)),(0,-.62,4.3)),'metall',None,tint=MESSING);F.add(join(*[tr(lathe([(.0,.02),(.11,.0),(.0,-.02)],8),(k*1.9,-.55,z),(90,0,0)) for k in(-1,1) for z in(1.2,1.8,2.4,3.)]),'licht',None,tint=(.35,.55,1.),wear=0);return F
@ding(1.,1.6)
def netzbaum():
    """Nyxaras Grund: zwei bleiche Bäume, dazwischen ein großes Spinnennetz mit Kokons"""
    F=Fig('netzbaum');T=[]
    for k in(-1,1): T+= [tube([(k*2.6,0,-.2),(k*2.75,.1,1.4),(k*2.2,0,3.2),(k*1.,0,4.4),(k*-.1,0,4.75)],[.36,.25,.2,.13,.04],n=11,res=8)]+[tr(b,(k*2.6,0,0)) for b in wurzeln(.34,.5,4,k+5)]
    F.add(join(*T),'holz',None,tint=(.42,.38,.36),ang=60);S=[];c=V(0,0,2.5);E=[V(-2.45,0,.9),V(-2.6,0,2.1),V(-2.1,0,3.3),V(-.9,0,4.35),V(.9,0,4.35),V(2.1,0,3.3),V(2.6,0,2.1),V(2.45,0,.9),V(1.,0,.05),V(-1.,0,.05)]
    for e in E: S.append(tube([c,e],.014,n=2,res=3))
    for t in(.22,.42,.62,.82): S.append(tube([c.lerp(e,t*(1 if i%2 else .94)) for i,e in enumerate(E+[E[0]])],.011,n=21,res=3))
    F.add(join(*S),'feder',None,tint=(.85,.86,.92));F.add(join(*[tr(sph(.17,1,1,1.6,8,6),(x,-.05,z)) for x,z in((-1.2,1.5),(.9,3.),(1.5,1.2))]),'feder',None,tint=(.78,.76,.72));return F
@ding(1.,2.)
def kraehenbaum():
    """Corvins Baum: riesig, kahl, voller Käfige und Krähen"""
    F=Fig('kraehenbaum');T=[tube([(0,0,-.3),(.2,.1,1.6),(-.2,.2,3.4),(.3,0,5.4),(.1,.1,7.2)],[.95,.62,.5,.3,.05],n=11,res=11)]+wurzeln(.95,1.1,7,2,2.4,7);E=[]
    for a,z,l,u in ((.3,3.2,3.,1.4),(1.9,3.9,2.6,1.7),(3.4,3.3,3.1,1.1),(4.6,4.2,2.6,1.4),(5.5,5.,2.,1.2)):
        d=V(math.cos(a),math.sin(a),0);p=V(0,.1,z);q=p+d*l+V(0,0,u*.7);E.append(q);T.append(tube([p,p+d*l*.4+V(0,0,u*.2),p+d*l*.75+V(0,0,u*.8),q],[.3,.2,.12,.03],n=8,res=7))
        for s in(-1,1): T.append(tube([p+d*l*.55+V(0,0,u*.5),p+d*l*.7+V(-d.y,d.x,0)*s*.6+V(0,0,u*1.1),p+d*l*.72+V(-d.y,d.x,0)*s*1.1+V(0,0,u*1.2)],[.09,.06,.01],n=5,res=5))
    F.add(join(*T),'holz',None,tint=(.075,.055,.06),ang=60);K=[]
    for i,q in enumerate(E[:4]):
        z=q.z-1.5;c=V(q.x*.93,q.y*.93,z);K.append(tube([c+V(0,0,.75),V(q.x*.93,q.y*.93,q.z+.02)],.02,n=2,res=4));K+=[reif(c+V(0,0,h),r,.02,.02,seg=12) for h,r in((-.4,.3),(.15,.34))]
        for j in range(7): a=j/7*6.283;K.append(tube([c+V(math.cos(a)*.31,math.sin(a)*.31,-.4),c+V(math.cos(a)*.35,math.sin(a)*.35,.15),c+V(math.cos(a)*.16,math.sin(a)*.16,.62),c+V(0,0,.75)],.014,n=5,res=4))
        F.add(tr(sph(.13,u=8,v=6),c+V(0,0,-.12)),'licht',None,tint=(1.,.28,.08),wear=0)
    F.add(join(*K),'metall',None,tint=(.42,.30,.14));B=[]
    for i,(x,y,z) in enumerate([tuple(E[0]*.98+V(0,0,.1)),tuple(E[2]*.99+V(0,0,.1)),(.1,.1,7.2),tuple(E[4]*.97+V(0,0,.15))]): w=i*70;B+= [tr(sph(.17,.8,1.5,.85,10,7),(x,y,z+.18),(-18,0,w)),tr(sph(.1,u=8,v=6),V(x,y,z+.36)+Matrix.Rotation(math.radians(w),3,'Z')@V(0,-.22,0)),tr(lathe([(.045,0),(.001,.17)],6),V(x,y,z+.35)+Matrix.Rotation(math.radians(w),3,'Z')@V(0,-.3,0),(95,0,w)),tr(blatt(.42,.12,.02),V(x,y,z+.2)+Matrix.Rotation(math.radians(w),3,'Z')@V(0,.12,0),(-14,0,w))]
    F.add(join(*B),'schale',None,tint=(.02,.02,.028));return F
# ---------------- Dorf ----------------
def dach(b,t,h,ue=.45,n=9,m=9,farbe=DACH,seed=1,F=None,z=0,kurve_=.25):
    """Satteldach aus geschnitzten Schindeln, First in x-Richtung"""
    L=Laub((farbe,mix(farbe,(.05,.03,.03),.3),mix(farbe,(.8,.5,.3),.16)),seed);T=t+ue;W=b+ue
    for s in(-1,1):
        for i in range(n):
            u=(i+1.25)/n;q=math.hypot(h,T);o=.075
            for j in range(m+(i%2)):
                x=-W+(j+(.5 if i%2==0 else 0))*2*W/m;L.add((x,s*(T*(1-u)+h/q*o),z+h*u+T/q*o),(0,s*T/n,-h/n+.06),(0,s*h,T),q/n*1.7,W/m*1.2,seg=2,bieg=-.05,spitz=.7)
        bm=_bm([(-W,0,z+h),(W,0,z+h),(W,s*T,z),(-W,s*T,z)],[(0,1,2,3)]);F.add(solid(bm,.06),'holz',None,tint=mix(farbe,(.03,.02,.02),.6))
    L.in_(F,None);F.add(tube([(-W-.1,0,z+h+.1),(0,0,z+h+.02),(W+.1,0,z+h+.1)],[.12,.1,.12],n=7,res=7),'holz',None,tint=FACH);F.add(join(*[tr(tr(mond(.2,.05),(0,0,0),(0,-90,0)),(k*(W+.06),0,z+h+.42),(0,0,90)) for k in(-1,1)]),'metall',None,tint=MESSING)
def giebel(b,t,h,z,th=.12): return join(*[tr(prism([(-t,0),(t,0),(0,h)],th),(k*b,0,z),(0,0,90)) for k in(-1,1)])
def haus(name,b,t,h,dh,farbe,putz,seed,schorn=True,schild=None):
    F=Fig(name);r=random.Random(seed);F.add(quader([(-b-.06,b+.06)]*2,1,seed,.36,t*2+.12,.9),'fels',None,tint=STEIN,ang=35);F.add(tr(box(b*2,t*2,h,.03,1),(0,0,.6+h/2)),'stoff',None,tint=putz);F.add(giebel(b-.06,t,dh*.96,.6+h),'stoff',None,tint=putz);z=z1=.6+h;B=[]
    for x in(-b,b):
        for y in(-t,t): B.append(tr(box(.24,.24,h+.05,.03,1),(x,y,.6+h/2)))
    for s in(-1,1): B+=[tr(box(b*2+.2,.2,.2,.03,1),(0,s*t,z)),tr(box(b*2+.2,.18,.16,.02,1),(0,s*t,.66)),tr(box(.2,t*2+.2,.2,.03,1),(s*b,0,z)),tr(box(.18,t*2,.16,.02,1),(s*b,0,.66)),tube([(s*b,-t*.92,z+.05),(s*b,-t*.3,z+dh*.6)],.07,n=2,res=4),tube([(s*b,t*.92,z+.05),(s*b,t*.3,z+dh*.6)],.07,n=2,res=4),tr(box(.14,.16,dh*.8,.02,1),(s*b,0,z+dh*.4))]
    for x in(-b*.42,b*.42): B+=[tr(box(.16,.14,h,.02,1),(x,t+.0,.6+h/2))]
    B+=[tube([(-b*.95,t+.02,.8),(-b*.46,t+.02,z-.1)],.07,n=2,res=4),tube([(b*.95,t+.02,.8),(b*.46,t+.02,z-.1)],.07,n=2,res=4)]
    # Tür und Fenster vorne
    tx=-b*.32;F.add(tr(lanzett(1.05,1.85,.12,4),(tx,-t-.02,.36)),'holz',None,tint=(.30,.12,.06),ang=30);F.add(tr(bogenrohr(1.1,1.95,.07,4,6),(tx,-t-.06,.36)),'holz',None,tint=FACH);F.add(join(tr(sph(.05,u=8,v=5),(tx+.34,-t-.12,1.2)),*[tr(box(.62,.03,.07),(tx-.12,-t-.09,q)) for q in(.75,1.5)]),'metall',None,tint=MESSING);F.add(tr(box(1.5,.75,.3,.05,1),(tx,-t-.4,.12)),'fels',None,tint=STEIN)
    X,Y=[],[]
    for x,y,q,w in ((b*.45,-t,1.25,0),(-b*.0,t,1.25,180),(b,0,1.3,90),(-b,.0,1.3,-90),(b,0,z+.35,90),(-b,0,z+.35,-90)):
        f,g=fenster(.55,.95,.12);[tr(q_,(0,-.05,0)) for q_ in(f,g)];[tr(q_,(x,y,q),(0,0,w)) for q_ in(f,g)];X.append(f);Y.append(g)
    F.add(join(*X),'holz',None,tint=FACH);F.add(join(*Y),'licht',None,tint=(1.,.60,.22),wear=0);F.add(join(*B),'holz',None,tint=FACH,ang=35)
    # Blumenkasten, Laterne, Fensterladen
    F.add(tr(box(.95,.24,.2,.02,1),(b*.45,-t-.2,1.08)),'holz',None,tint=(.30,.12,.06));L=Laub(((.85,.5,.12),(.62,.10,.12),(.25,.33,.08)),seed)
    for i in range(12): L.add((b*.45-.42+i*.076,-t-.2+r.uniform(-.06,.06),1.16),(r.uniform(-.4,.4),-.5,1),(0,-1,.6),.2,.06,seg=1)
    L.in_(F,None);dach(b,t,dh,F=F,z=z1+.08,farbe=farbe,seed=seed,n=7,m=8)
    if schorn: F.add(tr(quader([(-.36,.36)]*6,1,seed+3,.34,.7,.5),(b*.45,t*.42,z1+dh*.35)),'fels',None,tint=STEIN,ang=35)
    if schild: schild(F,b,t,z1)
    return F
@ding(1.,2.2)
def haus_a(): return haus('haus_a',3.3,2.7,2.5,2.7,DACH,PUTZ,3)
@ding(1.,2.2)
def haus_b(): return haus('haus_b',2.7,2.4,2.3,2.5,DACH2,(.66,.60,.55),8)
@ding(1.,2.2)
def schmiede():
    F=Fig('schmiede');b,t=3.2,2.4;F.add(quader([(-b,b)]*8,1,4,.38,.5,.95) if 0 else tr(quader([(-b,b)]*8,1,4,.38,.5,.95),(0,t-.25,0)),'fels',None,tint=(.42,.39,.40),ang=35);F.add(tr(quader([(-t,t-.5)]*8,1,6,.38,.5,.95),(-b+.25,0,0),(0,0,90)),'fels',None,tint=(.42,.39,.40),ang=35);F.add(tr(box(b*2,t*2,.16,.04,1),(0,0,.04)),'fels',None,tint=(.36,.33,.33))
    F.add(join(*[tr(box(.28,.28,3.1,.04,1),(x,y,1.5)) for x,y in((b-.2,-t+.2),(-b+.3,-t+.2),(b-.2,t-.4),(.2,-t+.2))],tr(box(b*2+.2,.24,.26,.03,1),(0,-t+.2,3.05)),*[tube([(x+.1,-t+.2,2.3),(x+.65,-t+.2,2.95)],.07,n=2,res=4) for x in(-b+.3,.2)]),'holz',None,tint=FACH);dach(b,t,2.1,F=F,z=3.1,farbe=(.10,.095,.12),seed=5,n=7,m=8);F.add(giebel(b-.05,t,2.,3.1),'holz',None,tint=(.17,.085,.05))
    # Esse mit Glut, Amboss, Blasebalg, Hammer und Amboss als Schild
    F.add(join(tr(quader([(-.8,.8)]*3,1,7,.36,1.3,.8),(-1.7,1.1,0)),tr(quader([(-.45,.45)]*12,1,8,.4,.8,.6),(-1.7,1.6,1.0))),'fels',None,tint=(.34,.31,.32),ang=35);F.add(tr(sph(.55,1.1,.8,.32,12,6),(-1.7,1.0,1.02)),'licht',None,tint=(1.,.26,.05),wear=0)
    F.add(tr(join(tr(prism([(-.5,.62),(-.24,.5),(-.16,.3),(-.26,.0),(.26,.0),(.16,.3),(.24,.5),(.36,.5),(.36,.72),(-.42,.72)],.28,.02,1),(0,0,.42)),tr(lathe([(.36,0),(.33,.46)],10),(0,0,0))),(.9,-.3,.1)),'metall',None,tint=(.30,.30,.34));F.add(tr(lathe([(0,-.05),(.44,-.05),(.46,.0),(.44,.05),(0,.05)],20),(1.8,-t-.35,2.33),(90,0,0)),'holz',None,tint=(.24,.12,.07));F.add(join(tr(reif((0,0,0),.43,.06,.03,seg=20),(1.8,-t-.35,2.33),(90,0,0)),tr(tr(box(.36,.14,.17,.02,1),(0,0,.17)),(1.8,-t-.42,2.33),(0,38,0)),tr(tr(box(.07,.09,.5,.01,1),(0,0,-.09)),(1.8,-t-.42,2.33),(0,38,0))),'metall',None,tint=MESSING);F.add(tube([(1.8,-t+.2,3.),(1.8,-t-.35,3.02),(1.8,-t-.35,2.75)],.035,n=5,res=5),'metall',None,tint=(.2,.2,.22));F.add(join(tr(box(.7,.5,.5,.03,1),(2.4,1.2,.35)),tr(lathe([(.3,0),(.36,.35),(.3,.7),(.0,.7)],12),(2.3,.2,.1))),'holz',None,tint=(.24,.12,.07));return F
@ding(1.,2.4)
def turm():
    """Wachturm von Eichenfurt mit Uhr und Leuchtfeuer: Wahrzeichen, von überall zu sehen"""
    F=Fig('turm');F.add(tr(box(4.1,4.1,7.6,.06,1,.86),(0,0,3.8)),'fels',None,tint=(.66,.59,.50),ang=30)
    Q=[]
    for i in range(9):
        w=2.06-.032*i*1.0
        for k in(-1,1):
            for j in(-1,1): Q.append(tr(box(.6 if i%2 else .38,.38 if i%2 else .6,.4,.04,1),(k*(w-.1),j*(w-.1),.35+i*.82)))
    F.add(join(*Q),'fels',None,tint=(.50,.45,.41),ang=35);F.add(join(*[tr(box(4.0-.0*i,4.0,.24,.05,1),(0,0,z)) for i,z in enumerate((7.6,))],tr(box(4.5,4.5,.5,.08,1),(0,0,.1))),'fels',None,tint=(.48,.43,.40));F.add(tr(lanzett(1.25,2.2,.14,5),(0,-2.05,.3),(-2,0,0)),'holz',None,tint=(.30,.12,.06));F.add(tr(bogenrohr(1.32,2.3,.1,5,7),(0,-2.1,.3),(-2,0,0)),'metall',None,tint=MESSING)
    X,Y=[],[]
    for w in(0,90,180,270):
        f,g=fenster(.55,1.25,.14);M=Matrix.Rotation(math.radians(w),4,'Z')@Matrix.Translation((0,-1.92,3.9));f.transform(M);g.transform(M);X.append(f);Y.append(g)
        z=tr(lathe([(.74,-.08),(.86,-.08),(.86,.08),(.74,.08)],24),(0,0,0),(90,0,0));u=tr(lathe([(.0,.02),(.76,.02),(.76,-.02),(.0,-.02)],24),(0,0,0),(90,0,0));M=Matrix.Rotation(math.radians(w),4,'Z')@Matrix.Translation((0,-1.83,6.55));z.transform(M);u.transform(M);X.append(z);F.add(u,'feder',None,tint=(.86,.80,.66));c=join(tr(box(.08,.05,.62,.01,1),(0,-.06,.2),(0,18,0)),tr(box(.08,.05,.44,.01,1),(.14,-.06,.06),(0,75,0)),*[tr(box(.05,.03,.13),(math.sin(a)*.62,-.05,math.cos(a)*.62),(0,math.degrees(a),0)) for a in [i/12*6.283 for i in range(12)]]);c.transform(M);F.add(c,'schale',None,tint=AUBERGINE)
    F.add(join(*X),'metall',None,tint=MESSING);F.add(join(*Y),'licht',None,tint=(1.,.60,.22),wear=0)
    F.add(join(*[tr(box(.36,.36,2.5,.04,1),(x,y,8.9)) for x in(-1.5,1.5) for y in(-1.5,1.5)],tr(box(3.7,3.7,.26,.04,1),(0,0,10.2)),*[tr(box(3.0,.12,.12),(0,y,8.35)) for y in(-1.5,1.5)],*[tr(box(.12,3.0,.12),(x,0,8.35)) for x in(-1.5,1.5)]),'holz',None,tint=FACH);F.add(tr(join(lathe([(0,0),(.5,.0),(.3,.12),(.22,.45),(.5,.68),(.95,.95),(1.02,1.1),(.9,1.1),(.45,.8),(0,.75)],16),*[tr(prism([(-.09,0),(.09,0),(0,.32)],.06),(math.sin(a)*.98,-math.cos(a)*.98,1.05),(0,0,math.degrees(a))) for a in np.linspace(0,math.tau,9)[:-1]]),(0,0,7.72)),'metall',None,tint=(.24,.20,.18),ang=40);F.add(join(*[tr(blatt(l,.24,.12,.0,.35,3),(math.sin(a)*q,-math.cos(a)*q,8.55),(90,0,a*57)) for a,q,l in((0,.0,1.35),(1.3,.32,.95),(2.6,.35,1.05),(3.9,.34,.9),(5.2,.33,1.1))],tr(sph(.62,1,1,.4,12,6),(0,0,8.6))),'licht',None,tint=(1.,.42,.08),wear=0);L=Laub((DACH,mix(DACH,(.05,.03,.03),.3),mix(DACH,(.8,.5,.3),.16)),4)
    for i in range(9):
        t=i/9;r=2.75*(1-t)**1.25+.06;ring(L,(0,0,10.35+t*4.6+.45),r*.8,r*.8,max(6,round(24*(1-t)+4)),.95,.30*(1-t*.5),.32+.5*(1-t)**2,ver=i%2*.5,seg=2)
    L.in_(F,None);F.add(tr(lathe([(2.35,0),(1.2,1.8),(.35,3.6),(.06,4.9)],16),(0,0,10.3)),'holz',None,tint=mix(DACH,(.03,.02,.02),.5));F.add(join(tube([(0,0,14.9),(0,0,16.2)],[.09,.04],n=3,res=7),tr(sph(.17,u=10,v=7),(0,0,15.3)),tr(tr(mond(.5,.08),(0,0,0),(0,-90,0)),(0,0,16.6))),'metall',None,tint=MESSING);return F
@ding(1.,1.2)
def brunnen():
    F=Fig('brunnen');Q=[]
    for i in range(3):
        for j in range(12): a=(j+i%2*.5)/12*6.283;Q.append(tr(box(.54,.32,.3,.04,1),(math.sin(a)*1.0,-math.cos(a)*1.0,.12+i*.31),(0,0,math.degrees(a))))
    F.add(join(*Q),'fels',None,tint=(.62,.57,.52),ang=35);F.add(tr(lathe([(.0,.55),(.9,.55)],16),(0,0,0)),'schale',None,tint=(.05,.12,.16));F.add(join(*[tr(box(.18,.18,2.3,.03,1),(k*1.05,0,1.7)) for k in(-1,1)],tube([(-1.15,0,2.2),(1.15,0,2.2)],.08,n=2,res=8)),'holz',None,tint=FACH);dach(1.05,.75,.75,F=F,z=2.75,farbe=DACH,seed=7,n=3,m=6,ue=.25);F.add(join(tr(lathe([(.16,0),(.2,.3),(.17,.3),(.13,.03),(0,.03)],12),(0,0,1.35)),tube([(-.18,0,1.62),(0,0,1.82),(.18,0,1.62)],.015,n=7,res=4)),'metall',None,tint=MESSING);F.add(join(tube([(0,0,1.8),(0,0,2.2)],.022,n=2,res=5),*[tr(reif((0,0,0),.085,.025,.02,seg=10),(x,0,2.2),(0,90,0)) for x in(-.08,0,.08)]),'leder',None,tint=(.5,.36,.2));return F
def ware(F,seed):
    r=random.Random(seed)
@ding(1.,1.2)
def stand():
    F=Fig('stand');F.add(join(tr(box(2.6,1.1,.12,.02,1),(0,0,.95)),tr(box(2.5,.08,.8,.02,1),(0,-.5,.5)),*[tr(box(.12,.12,2.5 if y>0 else 2.15,.02,1),(k*1.25,y*.5,1.2 if y>0 else 1.05)) for k in(-1,1) for y in(-1,1)]),'holz',None,tint=(.26,.13,.075));A_,B_=[],[]
    for i in range(7): x=-1.5+i*.43;p=[(x,.75,2.55),(x+.43,.75,2.55),(x+.43,0,2.5),(x+.43,-.95,2.05),(x+.215,-1.0,1.78),(x,-.95,2.05),(x,0,2.5)];(A_ if i%2 else B_).append(solid(_bm(p,[(0,1,2,6),(6,2,3,5),(5,3,4)]),.03))
    F.add(join(*A_),'stoff',None,tint=(.62,.07,.06));F.add(join(*B_),'stoff',None,tint=(.82,.74,.58));F.add(join(*[tr(box(.62,.5,.2,.02,1),(x,-.05,1.1)) for x in(-.85,0,.85)]),'holz',None,tint=(.36,.2,.1));r=random.Random(5);F.add(join(*[tr(sph(.085,1,1,.95,7,5),(-.85+r.uniform(-.24,.24),-.05+r.uniform(-.18,.18),1.24)) for _ in range(11)]),'schale',None,tint=(.60,.09,.05));F.add(join(*[tr(sph(.08,1,1,1.2,7,5),(r.uniform(-.24,.24),-.05+r.uniform(-.18,.18),1.24)) for _ in range(11)]),'feder',None,tint=(.80,.52,.10));F.add(join(*[tr(lathe([(.05,0),(.07,.05),(.07,.16),(.025,.2),(.03,.27)],8),(.65+i*.14,-.05+(i%2)*.16,1.18)) for i in range(4)]),'licht',None,tint=(.25,.75,.35),wear=0);return F
@ding(1.,1.)
def wagen():
    F=Fig('wagen');F.add(join(tr(box(2.3,1.1,.1,.02,1),(0,0,.72)),*[tr(box(2.3,.07,.42,.02,1),(0,y,.95)) for y in(-.55,.55)],tr(box(.07,1.1,.42,.02,1),(1.15,0,.95)),*[tube([(-1.1,y,.72),(-2.5,y*.8,.55)],[.05,.035],n=2,res=6) for y in(-.4,.4)]),'holz',None,tint=(.30,.15,.08));W=[]
    for y in(-.68,.68): W.append(tr(lathe([(.46,-.05),(.55,-.05),(.55,.05),(.46,.05),(.46,-.05)],18),(.25,y,.53),(90,0,0)));W+=[tr(box(.05,.05,.95),(.25,y,.53),(0,i*45,0)) for i in range(4)];W.append(tr(lathe([(.001,-.1),(.09,-.09),(.09,.09),(.001,.1)],10),(.25,y,.53),(90,0,0)))
    F.add(join(*W),'holz',None,tint=FACH);L=Laub(((.72,.54,.2),(.62,.44,.14)),3)
    for i in range(34): r=random.Random(i);L.add((r.uniform(-.95,.95),r.uniform(-.42,.42),.95+r.uniform(0,.35)),(r.uniform(-1,1),r.uniform(-1,1),.35),(0,0,1),.6,.07,seg=1)
    L.in_(F,None);F.add(tr(sph(.62,1.6,.75,.6,10,6),(0,0,1.0)),'feder',None,tint=(.5,.36,.12));return F
@ding(1.,.8)
def laterne():
    F=Fig('laterne');F.add(join(tube([(0,0,-.1),(0,0,2.5)],[.075,.055],n=3,res=8),tube([(0,0,2.45),(0,-.28,2.72),(0,-.62,2.62)],[.05,.045,.03],n=9,res=7),lathe([(.17,-.05),(.17,.12),(.09,.24)],10)),'metall',None,tint=(.16,.15,.17));F.add(tr(join(reif((0,0,-.36),.13,.025,.02,seg=6),lathe([(.19,-.04),(.05,.12),(.02,.2)],6),*[tube([(math.sin(a)*.14,math.cos(a)*.14,-.36),(math.sin(a)*.16,math.cos(a)*.16,-.03)],.012,n=2,res=4) for a in [i/6*6.283+.52 for i in range(6)]]),(0,-.62,2.38)),'metall',None,tint=MESSING);F.add(tr(lathe([(.0,-.34),(.1,-.33),(.125,-.05),(.0,-.04)],8),(0,-.62,2.38)),'licht',None,tint=(1.,.62,.24),wear=0);return F
@ding(1.,.8)
def wegweiser():
    F=Fig('wegweiser');F.add(join(tube([(0,0,-.1),(.02,0,1.2),(0,0,2.5)],[.1,.085,.075],n=4,res=8),*[tr(prism([(-.15,0),(.95,0),(1.18,.15),(.95,.3),(-.15,.3)],.07,.015,1),(0,-.02,z),(0,k,w)) for z,w,k in((2.0,8,2),(1.6,172,-3),(1.2,-70,1))]),'holz',None,tint=(.36,.2,.11));F.add(tr(tr(mond(.16,.04),(0,0,0),(0,-90,0)),(0,0,2.72)),'metall',None,tint=MESSING);return F
@ding(1.,.8)
def feuer():
    F=Fig('feuer');F.add(join(*[tr(felsb(.34,.3,.28,70+i%4,0),(math.sin(a)*.62,math.cos(a)*.62,.06),(0,0,math.degrees(a))) for i,a in enumerate([i/9*6.283 for i in range(9)])]),'fels',None,tint=STEIN);F.add(join(*[tube([(math.sin(a)*.42,math.cos(a)*.42,.04),(-math.sin(a)*.05,-math.cos(a)*.05,.5)],[.07,.05],n=2,res=6) for a in [i/5*6.283 for i in range(5)]]),'holz',None,tint=(.12,.07,.05));F.add(tr(sph(.36,1,1,.3,10,5),(0,0,.04)),'licht',None,tint=(1.,.28,.05),wear=0);F.add(join(tr(tube([(-.65,0,0),(.65,0,0)],.17,n=2,res=8),(0,1.5,.17),(0,0,8)),tr(tube([(-.6,0,0),(.6,0,0)],.16,n=2,res=8),(1.55,.1,.16),(0,0,82))),'holz',None,tint=(.30,.17,.10));return F
@ding(1.,1.)
def zelt():
    F=Fig('zelt');S=(.62,.52,.36);v=[(-1.5,-1.2,0),(1.5,-1.2,0),(1.5,1.4,0),(-1.5,1.4,0),(0,-1.4,2.1),(0,1.4,1.9),(-.7,-1.25,1.0),(.7,-1.25,1.0)];F.add(solid(_bm(v,[(0,3,5,6),(6,5,4),(1,7,5,2),(7,4,5),(3,2,5)]),.03),'stoff',None,tint=S);F.add(solid(_bm([(-1.5,-1.22,0),(-.75,-1.3,0),(-.35,-1.36,1.35),(0,-1.42,2.08),(-.72,-1.27,1.)],[(0,1,2,3,4)]),.03),'stoff',None,tint=(.5,.08,.06));F.add(join(tube([(0,-1.4,-.1),(0,-1.42,2.35)],.045,n=2,res=6),tube([(0,1.4,-.1),(0,1.4,2.1)],.045,n=2,res=6)),'holz',None,tint=FACH);F.add(tr(box(.9,1.7,.14,.05,1),(.3,.2,.08)),'feder',None,tint=(.40,.12,.10));return F
@ding(1.,.6)
def zaun():
    F=Fig('zaun');r=random.Random(2);F.add(join(*[tr(prism([(-.075,-.15),(.075,-.15),(.075,.95),(0,1.08),(-.075,.95)],.06,.01,1),(x,0,0),(r.uniform(-4,4),r.uniform(-3,3),0)) for x in(-1.1,-.68,-.25,.2,.62,1.05)],*[tr(box(2.55,.05,.1,.01,1),(0,.06,z),(0,r.uniform(-1,1),0)) for z in(.35,.75)]),'holz',None,tint=(.42,.27,.16));return F
@ding(1.,.6)
def heu():
    F=Fig('heu');F.add(tr(lathe([(.0,-.6),(.66,-.6),(.72,-.4),(.72,.4),(.66,.6),(.0,.6)],16),(0,0,.66),(90,0,0)),'feder',None,tint=(.62,.45,.15),ang=40);F.add(join(*[tr(reif((0,0,z),.71,.035,.025,seg=16),(0,0,.66),(90,0,0)) for z in(-.3,.3)]),'leder',None,tint=(.3,.16,.08));L=Laub(((.78,.6,.24),(.66,.48,.16)),3)
    for i in range(26): r=random.Random(i);a=r.uniform(0,6.28);k=1 if i%2 else -1;q=r.uniform(.1,.62);L.add((math.cos(a)*q,k*.6,.66+math.sin(a)*q),(math.cos(a),k*.5,math.sin(a)),(0,k,0),.22,.03,seg=1)
    L.in_(F,None);return F
@ding(1.,.5)
def kuerbis():
    F=Fig('kuerbis');b=sph(.34,1,1,.8,24,9)
    for v in b.verts: a=math.atan2(v.co.y,v.co.x);k=1-.09*abs(math.cos(a*4));v.co.x*=k;v.co.y*=k
    F.add(tr(b,(0,0,.24)),'schale',None,tint=(.72,.25,.03),ang=80);F.add(tube([(0,0,.46),(.02,0,.58),(.1,0,.64)],[.05,.04,.045],n=5,res=6),'feder',None,tint=(.25,.27,.1));return F
@ding(1.,.6)
def fass():
    F=Fig('fass');F.add(lathe([(.0,.0),(.3,.0),(.38,.42),(.3,.88),(.27,.88),(.27,.82),(.0,.82)],14,n=0),'holz',None,tint=(.34,.18,.09),ang=40);F.add(join(*[reif((0,0,z),r,.035,.012,seg=14) for z,r in((.14,.325),(.42,.375),(.72,.33))]),'metall',None,tint=(.40,.32,.2));return F
@ding(1.,.6)
def kiste():
    F=Fig('kiste');F.add(tr(box(.72,.72,.68,.02,1),(0,0,.34)),'holz',None,tint=(.40,.23,.12));B=[]
    for k in(-1,1): B+=[tr(box(.78,.78,.09,.015,1),(0,0,.34+k*.3)),tr(box(.09,.78,.6),(k*.34,0,.34)),tr(box(.05,.05,.85),(0,k*.375,.34),(0,48,0))]
    F.add(join(*B),'holz',None,tint=(.27,.14,.075));return F
@ding(1.,.8)
def vogelscheuche():
    F=Fig('vogelscheuche');F.add(join(tube([(0,0,-.1),(0,0,1.9)],.05,n=2,res=6),tube([(-.85,0,1.45),(.85,0,1.4)],.04,n=2,res=6)),'holz',None,tint=FACH);F.add(lathe([(.16,1.5),(.2,1.2),(.34,.75)],12,1,.7),'stoff',None,tint=(.20,.22,.34));F.add(tr(sph(.17,1,1,1.1,10,7),(0,0,1.75)),'stoff',None,tint=(.72,.6,.4));F.add(tr(lathe([(.36,0),(.17,.05),(.12,.3),(.0,.34)],12),(0,0,1.85),(6,4,0)),'holz',None,tint=(.55,.40,.16));return F
@ding(1.,1.4)
def bruecke():
    """Holzbrücke mit Bogen, Länge 12 in x; Laufhöhe siehe KZ.hoehe"""
    F=Fig('bruecke');zb=lambda x:1.35+.75*(1-(x/6.2)**2);P=[]
    for i in range(27): x=-6.1+i*.47;P.append(tr(box(.42,3.3,.11,.015,1),(x,0,zb(x)-.06),(0,math.degrees(math.atan(1.5*x/38.4)),0)))
    F.add(join(*P),'holz',None,tint=(.40,.25,.15));B=[]
    for s in(-1,1):
        B.append(tube([(x,s*1.5,zb(x)-.22) for x in(-6.2,-3,0,3,6.2)],[(.11,.14)]*5,n=9,res=6));B.append(tube([(x,s*1.72,zb(x)+.95) for x in(-6.2,-3,0,3,6.2)],.07,n=9,res=7));B+=[tr(box(.15,.15,1.25,.02,1),(x,s*1.72,zb(x)+.35)) for x in(-6.1,-3.6,-1.2,1.2,3.6,6.1)];B+=[tr(box(.3,.3,3.2,.03,1),(x,s*1.4,zb(x)-1.8)) for x in(-3.2,3.2)]
    F.add(join(*B),'holz',None,tint=FACH);F.add(join(*[tr(join(lathe([(.11,0),(.13,.2),(.03,.32)],8),reif((0,0,.0),.11,.02,.02,seg=8)),(x,s*1.72,zb(x)+1.0)) for x in(-6.1,6.1) for s in(-1,1)]),'metall',None,tint=MESSING);return F
if __name__=='__main__':
    nur=sys.argv[1:];reset();obs=[]
    for n,(f,d,ao) in A.items():
        if nur and n not in nur: continue
        F=f();F.build(ao=ao,samples=16,lo=.3,dec=d);F.ob.location=(0,0,0);obs.append(F.ob);F.ob.hide_render=True
    if not nur: bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/natur.blend')
    if not nur: export(f'{OUT}/natur.glb',obs)
    # Übersicht
    sc=bpy.context.scene;x=0
    for o in obs: o.hide_render=False
    import json;json.dump({o.name:len(o.data.polygons) for o in obs},open(f'{OUT}/natur.json','w'))
    if '--bild' in os.environ.get('KZ_BILD','--bild'):
        cols=9 if not nur else 4;obs=[o for o in obs if nur or not o.name.endswith('_f')]
        for i,o in enumerate(obs): w=max(o.dimensions.x,o.dimensions.y,o.dimensions.z);s=3.4/w;o.scale=(s,)*3;o.location=((i%cols)*4.3,-(0),-(i//cols)*4.6);o.rotation_euler=(0,0,math.radians(24))
        bpy.context.view_layer.update();shot('/tmp/kz/natur.jpg',obs,views=((0,6),),res=(1900,1500),samples=12,zoom=3.)
