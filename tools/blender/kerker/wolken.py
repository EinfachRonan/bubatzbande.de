# Die Wolkeninseln: alles, was auf den schwebenden Inseln steht. Baut auf natur.py auf (gleiche Formensprache, neue Farben und neue Bauten).
# Aufruf: python3 wolken.py [namen]  -> OUT/natur.glb und OUT/natur.blend; Bäume zusätzlich als <name>_f (für die Ferne)
import natur
from natur import *
from kit import _bm
from ton import Ton,ell;from ton import quader as quader_
ALT=dict(A);A.clear()
WEISS=(1.45,1.40,1.30);BLAU=(.045,.15,.40);BLAU2=(.030,.085,.26);SAND=(.72,.54,.31);EIS=(.42,.86,1.30);BASALT=(.085,.075,.085);GLUTF=(1.,.30,.04)
def neu(name,alt,mach=None,**farben):
    """Form aus natur.py mit anderen Farben; mach(teil) darf einzelne Teile ändern"""
    f,d,ao=ALT[alt]
    def g():
        w={k:getattr(natur,k) for k in farben}
        for k,v in farben.items(): setattr(natur,k,v)
        try: F=f()
        finally:
            for k,v in w.items(): setattr(natur,k,v)
        F.name=name
        for p in F.parts:
            if mach: mach(p)
        return F
    A[name]=(g,d,ao)
def heller(faktor,nur='fels'):
    def m(p):
        if p['m']==nur: p['tint']=tuple(min(1,a*b) for a,b in zip(p['tint'],faktor))
    return m
# ---------------- Bäume je Insel ----------------
def dunkelgruen(c):
    def m(p):
        if p['m']=='feder' and p['tint'] in((.13,.16,.035),(.028,.07,.05)): p['tint']=c
    return m
AHORN=((.72,.16,.035),(.85,.34,.05),(.60,.075,.030),(.90,.50,.08));KIRSCH=((.86,.42,.52),(.92,.60,.66),(.74,.28,.42),(.95,.76,.78));SCHNEE=((.62,.76,.84),(.80,.88,.93),(.42,.62,.74))
neu('ahorn','eiche',dunkelgruen((.40,.08,.02)),LAUB=AHORN,RINDE=(.13,.075,.055));neu('ahorn_f','eiche_f',LAUB=AHORN,RINDE=(.13,.075,.055))
neu('kirsche','eiche',dunkelgruen((.50,.16,.25)),LAUB=KIRSCH,RINDE=(.12,.07,.075));neu('kirsche_f','eiche_f',LAUB=KIRSCH,RINDE=(.12,.07,.075))
neu('schneetanne','fichte',dunkelgruen((.20,.36,.44)),TANNE=SCHNEE);neu('schneetanne_f','fichte_f',TANNE=SCHNEE)
def leucht(p):
    if p['m']=='schale': p['tint']=(.075,.07,.42)
    elif p['m']=='feder' and p['tint']==(.88,.80,.62): p['m']='licht';p['tint']=(.10,.80,.85)
    elif p['m']=='feder' and p['tint']==(.80,.62,.40): p['m']='licht';p['tint']=(.12,.42,.62)
    elif p['m']=='feder': p['tint']=(.42,.40,.60)
neu('leuchtpilz','riesenpilz',leucht)
def leucht_f(p):
    if p['m']=='schale': p['tint']=(.09,.12,.52)
    else: p['tint']=(.42,.40,.60)
neu('leuchtpilz_f','riesenpilz_f',leucht_f)
def asche(p):
    if p['m']=='holz': p['tint']=(.045,.036,.040)
    else: p['tint']=(.40,.10,.03);p['tintf']=None
neu('aschbaum','totbaum',asche);neu('aschbaum_f','totbaum_f',asche)
neu('dornbaum','totbaum',lambda p:p.update(tint=(.20,.10,.24)) if p['m']=='holz' else p.update(tint=(.42,.18,.62),tintf=None));neu('dornbaum_f','totbaum_f',lambda p:p.update(tint=(.20,.10,.24)))
neu('busch','busch',None,LAUB=((.16,.36,.08),(.22,.44,.10),(.10,.27,.09),(.30,.48,.12)));neu('farn','farn',lambda p:None);neu('pilze','pilze',lambda p:None);neu('blumen','blumen',lambda p:None)
@ding(1.,1.2)
def palme():
    F=Fig('palme');P=[(0,0,-.2),(.10,0,1.2),(.36,0,2.6),(.85,.05,3.9)];F.add(join(tube(P,[.27,.19,.16,.13],n=10,res=9),*[tr(lathe([(.15,0),(.235-.005*i,.10),(.15,.16)],9),(.012*i+.0048*i*i,0,.1+i*.31),(0,3+i*1.6,0)) for i in range(12)]),'holz',None,tint=(.36,.22,.12),ang=50);L=Laub(((.20,.38,.10),(.30,.46,.12),(.42,.46,.13)),5)
    for i in range(11): a=i*2.4;d=V(math.cos(a),math.sin(a),0);L.add((.85+d.x*.06,.05+d.y*.06,3.92),d*.9+V(0,0,.55-.09*(i%4)),V(0,0,1)-d*.4,1.75-.1*(i%3),.34,seg=5,bieg=.62)
    L.in_(F,None);F.add(join(*[tr(sph(.14,1,1,1.1,8,6),(.85+math.cos(a)*.18,.05+math.sin(a)*.18,3.76)) for a in(.4,2.5,4.6)]),'holz',None,tint=(.30,.15,.07));return F
@ding(1.,1.2)
def palme_f():
    F=Fig('palme_f');F.add(tube([(0,0,-.2),(.36,0,2.6),(.85,.05,3.9)],[.24,.16,.12],n=3,res=5),'holz',None,tint=(.36,.22,.12));L=Laub(((.24,.40,.10),(.34,.46,.12)),5)
    for i in range(7): a=i*.9;d=V(math.cos(a),math.sin(a),0);L.add((.85,.05,3.92),d*.9+V(0,0,.4),V(0,0,1)-d*.4,1.7,.40,seg=2,bieg=.6)
    L.in_(F,None);return F
@ding(1.,1.)
def kaktus():
    F=Fig('kaktus');rip=lambda P,r:tube(P,r,n=9,res=10);F.add(join(rip([(0,0,-.1),(0,0,.4),(0,0,1.7),(0,0,2.35)],[.27,.31,.28,.10]),rip([(.2,0,.9),(.62,0,.95),(.72,0,1.4),(.72,0,1.85)],[.15,.17,.17,.07]),rip([(-.2,0,.65),(-.55,.05,.7),(-.64,.05,1.1),(-.64,.05,1.4)],[.13,.15,.15,.06])),'schale',None,tint=(.13,.32,.13),ang=70);r=random.Random(3);L=Laub(((.86,.78,.55),),2)
    for i in range(34): a=i*2.4;z=.2+i*.058;L.add((math.cos(a)*.29,math.sin(a)*.29,z),(math.cos(a),math.sin(a),.35),(0,0,1),.12,.012,seg=1)
    L.in_(F,None);L=Laub(((.90,.22,.30),(.95,.42,.30)),4);[L.add((0,0,2.33),(math.cos(i*1.05),math.sin(i*1.05),.9),(0,0,1),.17,.055,seg=1) for i in range(6)];L.in_(F,None);return F
# ---------------- Steine und Kristalle ----------------
neu('fels_a','fels_a',None);neu('fels_b','fels_b',None);neu('kristall','kristall',lambda p:p.update(tint=(.46,.16,.86)) if p['m']=='licht' else None);neu('nadel','nadel',heller((.95,.85,1.25)))
def _basalt(L,seed):
    r=random.Random(seed);B=[];G=[]
    for x,y,h,q in L:
        k=r.uniform(-4,4);B.append(tr(lathe([(q,-.3),(q*.98,h-.05),(q*.86,h),(0,h+.01)],6),(x,y,0),(k*.5,k,r.uniform(0,60))));G.append(tr(lathe([(q*1.012,h*.30),(q*1.012,h*.30+.035)],6),(x,y,0)))
    return B,G
@ding(1.,1.2)
def basalt():
    """Basaltsäulen mit Glut in den Fugen"""
    F=Fig('basalt');B,G=_basalt([(0,0,2.9,.44),(.76,.1,2.2,.42),(-.72,.22,1.8,.44),(.34,-.66,1.45,.42),(-.42,-.58,1.05,.42),(.30,.74,2.45,.42),(1.12,-.56,.75,.40),(-1.12,-.36,.6,.40)],4);F.add(join(*B),'fels',None,tint=BASALT,ang=25);F.add(join(*[tr(box(.05,.05,h,.0,1),(x,y,h*.5)) for x,y,h in((.38,.05,1.7),(-.36,.14,1.3),(.02,-.42,1.0),(.60,-.30,.9),(-.62,-.22,.65))]),'licht',None,tint=GLUTF,wear=0);return F
@ding(1.,1.)
def lavafels():
    F=Fig('lavafels');F.add(join(tr(felsb(1.9,1.6,1.4,71),(0,0,.4)),tr(felsb(.9,.8,.7,73),(.95,-.4,.15))),'fels',None,tint=BASALT,ang=32);F.add(join(tr(felsb(1.62,1.72,.10,75),(0,0,.46),(8,-6,0)),tr(felsb(.62,.96,.07,77),(.95,-.4,.24),(-6,9,20))),'licht',None,tint=GLUTF,wear=0,ang=40);return F
@ding(1.,1.2)
def eiszacken():
    """Eisspitzen, innen leuchtend"""
    F=Fig('eiszacken');F.add(join(*[tr(kris(h,r,6),(x,y,-.15),(a,b,0)) for h,r,x,y,a,b in((3.4,.46,0,0,3,4),(2.3,.36,.62,-.1,6,20),(2.0,.34,-.56,.1,-4,-22),(1.5,.28,.12,-.60,26,4),(1.2,.24,-.35,-.48,20,-20))]),'schale',None,tint=EIS,ang=10);F.add(join(*[tr(kris(h,r,5),(x,y,-.1),(a,b,0)) for h,r,x,y,a,b in((1.1,.12,.36,-.52,24,18),(.9,.10,-.62,-.32,22,-30),(.8,.10,.86,-.30,10,32))]),'licht',None,tint=(.25,.62,1.),ang=10,wear=0);F.add(tr(felsb(1.7,1.4,.45,81),(0,0,.02)),'fels',None,tint=(.80,.88,.95),ang=32);return F
@ding(1.,2.)
def eiskrone():
    """Wahrzeichen der Eisinsel: ein Kranz riesiger Eisspitzen um einen leuchtenden Kern"""
    F=Fig('eiskrone');Z=[];r=random.Random(5)
    for i in range(9):
        a=math.radians(150+i*30);h=(7.5,5.2,9.4,6.,11.5,6.4,8.8,5.,7.)[i];Z.append(tr(kris(h,h*.115,6),(math.cos(a)*3.6,math.sin(a)*3.6,-.6),(math.sin(a)*-13,math.cos(a)*13,r.uniform(0,60))))
        Z.append(tr(kris(h*.45,h*.07,6),(math.cos(a+.24)*4.3,math.sin(a+.24)*4.3,-.4),(math.sin(a)*-26,math.cos(a)*26,0)))
    F.add(join(*Z),'schale',None,tint=EIS,ang=10);F.add(join(*[tr(kris(h,.26,6),(x,y,-.2),(q,w,0)) for h,x,y,q,w in((3.2,0,1.4,4,0),(2.,.6,1.1,10,16),(1.7,-.6,1.2,8,-18))]),'licht',None,tint=(.25,.62,1.),ang=10,wear=0);F.add(join(tr(lathe([(3.1,-.4),(3.1,.10),(2.9,.18),(0,.18)],16)),tr(felsb(1.9,1.6,.7,83),(0,1.3,.1))),'fels',None,tint=(.78,.87,.95),ang=30);return F
# ---------------- Ruinen der Wüste ----------------
neu('saeule','saeule',lambda p:p.update(tint=SAND) if p['m']=='fels' else None);neu('mauerrest','mauerrest',lambda p:p.update(tint=SAND,tintf=None) if p['m']=='fels' else p.update(tint=(.55,.44,.16)) if p['m']=='feder' else None);neu('bogen','bogen',lambda p:p.update(tint=SAND) if p['m']=='fels' else None);neu('grab','grab',None);neu('thronruine','thronruine',heller((1.2,1.0,.68)))
@ding(1.,1.2)
def obelisk():
    F=Fig('obelisk');F.add(join(tr(box(1.5,1.5,.4,.05,1),(0,0,.1)),tr(box(1.15,1.15,.35,.05,1),(0,0,.45)),tr(box(.80,.80,4.4,.04,1,.66),(0,0,2.8))),'fels',None,tint=SAND,ang=30);F.add(tr(lathe([(.40,0),(0,.62)],4),(0,0,5.0),(0,0,45)),'metall',None,tint=MESSING,ang=20);F.add(join(*[tr(prism([(-.11,0),(0,-.15),(.11,0),(0,.15)],.05),(math.sin(a)*(.385-.031*(z-.6)),-math.cos(a)*(.385-.031*(z-.6)),z),(0,0,math.degrees(a))) for a in(0,1.5708,3.1416,4.712) for z in(1.5,2.2,2.9,3.6)]),'licht',None,tint=(1.,.62,.12),wear=0);return F
@ding(1.,2.2)
def pyramide():
    """Stufentempel: Wahrzeichen der Wüsteninsel"""
    F=Fig('pyramide');Q=[tr(box(15-i*2.6,15-i*2.6,1.55,.10,1,.96),(0,0,.6+i*1.5)) for i in range(5)]+[tr(box(2.3,.95,.32,.03,1),(0,-7.95+i*.433,.25+i*.5)) for i in range(15)]+[tr(box(.55,.7,.75,.05,1),(k*1.5,-7.75+i*1.30,.8+i*1.5)) for k in(-1,1) for i in range(5)];F.add(join(*Q),'fels',None,tint=SAND,ang=30);F.add(join(*[tr(box(15.06-i*2.6-.55,15.06-i*2.6-.55,.16,.03,1),(0,0,1.28+i*1.5)) for i in range(5)]),'fels',None,tint=(.56,.38,.20),ang=30)
    F.add(join(tr(box(3.2,3.2,2.0,.08,1),(0,.3,8.6)),tr(box(3.9,3.9,.4,.06,1),(0,.3,9.75)),*[tr(lathe([(.30,0),(.22,.15),(.20,1.7),(.30,1.9)],10),(x,-1.75,7.7)) for x in(-1.4,-.7,.7,1.4)],tr(box(3.6,.9,.3,.04,1),(0,-1.75,9.7))),'fels',None,tint=(.80,.62,.38),ang=30);F.add(tr(lathe([(2.1,0),(1.5,.7),(0,2.1)],4),(0,.3,9.95),(0,0,45)),'metall',None,tint=MESSING,ang=20);F.add(tr(lanzett(1.0,1.6,.1,4),(0,-1.36,7.7)),'licht',None,tint=(1.,.55,.10),wear=0);F.add(tr(lathe([(0,.10),(.42,.07),(.46,0),(0,-.02)],20),(0,-2.24,9.75),(90,0,0)),'licht',None,tint=(1.,.62,.12),wear=0);return F
# ---------------- Sturmspitze und Dornengrund ----------------
neu('mondtor','mondtor',heller((.85,.80,1.25)));neu('netzbaum','netzbaum',lambda p:p.update(tint=(.24,.13,.28)) if p['m']=='holz' else None);neu('kraehenbaum','kraehenbaum',None)
@ding(1.,1.8)
def sturmnadel():
    """hohe Nadel mit Blitzfänger und schwebenden Ringen"""
    F=Fig('sturmnadel');F.add(join(tr(felsb(3.2,2.9,2.6,91),(0,0,.7)),tr(lathe([(1.15,0),(.85,3.),(.62,7.5),(.40,10.5)],8),(0,0,.6))),'fels',None,tint=(.30,.27,.44),ang=28);F.add(join(*[tr(reif((0,0,0),q,.10,.10,seg=26),(0,0,z),(w,8,0)) for q,z,w in((1.9,5.2,8),(1.55,7.6,-10),(1.15,9.8,6))],tube([(0,0,10.8),(0,0,14.)],[.16,.03],n=4,res=7),*[tr(tube([(0,0,0),(.5,0,.5),(.75,0,1.3)],[.10,.08,.01],n=6,res=6),(0,0,10.9),(0,0,i*90)) for i in range(4)]),'metall',None,tint=MESSING);F.add(join(tr(kris(1.5,.34,6),(0,0,11.0)),*[tr(prism([(-.12,0),(0,-.3),(.12,0),(0,.3)],.08),(math.sin(a)*(.92-.075*z),-math.cos(a)*(.92-.075*z),z+.6),(0,0,math.degrees(a))) for a in(0,2.094,4.189) for z in(2.6,4.,6.4,8.6)]),'licht',None,tint=(.55,.40,1.),wear=0,ang=15);return F
# ---------------- Himmelsrast, die Stadt ----------------
def runddach(F,r,h,z,farbe=BLAU,seed=1,n=6,schwung=1.25):
    L=Laub((farbe,mix(farbe,(.02,.03,.08),.35),mix(farbe,(.45,.65,.9),.18)),seed)
    for i in range(n): t=i/n;q=r*(1-t)**schwung+.05;ring(L,(0,0,z+t*h+h/n*.55),q*.80,q*.80,max(6,round(r*9*(1-t)+4)),h/n*1.75,r*.125*(1-t*.45),.30+.55*(1-t)**2,ver=i%2*.5,seg=2)
    L.in_(F,None);F.add(tr(lathe([(r*.86,-.05),(r*.5,h*.36),(r*.18,h*.72),(.04,h)],18),(0,0,z)),'holz',None,tint=mix(farbe,(.02,.02,.03),.4))
    F.add(join(tube([(0,0,z+h-.1),(0,0,z+h+.75)],[.07,.025],n=3,res=7),tr(sph(.13,u=10,v=7),(0,0,z+h+.18)),tr(lathe([(0,.0),(.10,.16),(0,.42)],4),(0,0,z+h+.62))),'metall',None,tint=MESSING)
def rundwand(F,r,h,z0=0,farbe=WEISS): F.add(tr(lathe([(r*1.10,-.3),(r*1.10,.42),(r*1.02,.5)],24),(0,0,z0)),'fels',None,tint=(.50,.50,.56),ang=35);F.add(tr(lathe([(r,.4),(r*.95,h)],24),(0,0,z0)),'stoff',None,tint=farbe,ang=60);F.add(join(*[tr(reif((0,0,z),r*q,.07,.05,seg=24),(0,0,z0)) for z,q in((.56,1.0),(h-.04,.955))]),'metall',None,tint=MESSING)
def tuer(F,r,z=.35,w=1.05): F.add(tr(lanzett(w,1.95,.14,5),(0,-r-.02,z)),'holz',None,tint=(.10,.16,.30),ang=30);F.add(tr(bogenrohr(w*1.08,2.05,.08,5,7),(0,-r-.05,z)),'metall',None,tint=MESSING);F.add(tr(sph(.055,u=8,v=5),(w*.3,-r-.12,z+.95)),'metall',None,tint=MESSING);F.add(join(tr(box(1.7,.9,.3,.05,1),(0,-r-.35,.10)),tr(box(1.4,.6,.25,.05,1),(0,-r-.2,.28))),'fels',None,tint=(.58,.58,.64))
def rundfenster(F,r,L,g=(.52,1.0)):
    X,Y=[],[]
    for w,z in L:
        f,k=fenster(g[0],g[1],.12);M_=Matrix.Rotation(math.radians(w),4,'Z')@Matrix.Translation((0,-r-.01,z));f.transform(M_);k.transform(M_);X.append(f);Y.append(k)
    F.add(join(*X),'metall',None,tint=MESSING);F.add(join(*Y),'licht',None,tint=(1.,.66,.28),wear=0)
@ding(1.,2.2)
def haus_a():
    """rundes Stadthaus mit großem blauem Spitzdach und kleinem Erkerturm"""
    F=Fig('haus_a');rundwand(F,2.55,3.1);tuer(F,2.5);rundfenster(F,2.47,[(48,1.35),(-48,1.35),(110,1.35),(-110,1.35),(180,1.35)]);runddach(F,3.35,3.9,3.05,BLAU,3,6)
    G_=Fig('x');rundwand(G_,1.05,4.9);runddach(G_,1.50,2.4,4.85,BLAU2,5,5);rundfenster(G_,1.0,[(20,3.3),(140,3.3)],(.36,.8))
    for p in G_.parts: p['bm'].transform(Matrix.Translation((2.1,1.2,0)))
    F.parts+=G_.parts;L=Laub(((.86,.42,.52),(.95,.76,.78),(.22,.36,.10)),4);r=random.Random(2)
    for i in range(26): a=math.radians(28+i*1.6);L.add((math.sin(a)*2.72,-math.cos(a)*2.72,1.08),(r.uniform(-.5,.5),-.4,.9),(math.sin(a),-math.cos(a),.4),.24,.07,seg=1)
    L.in_(F,None);return F
@ding(1.,2.2)
def haus_b():
    """schlankes Doppelhaus: Kuppel und Balkon"""
    F=Fig('haus_b');rundwand(F,2.1,4.6,farbe=(1.42,1.30,1.12));tuer(F,2.06,w=.95);rundfenster(F,2.03,[(60,1.4),(-60,1.4),(180,1.4),(0,3.2),(72,3.2),(-72,3.2),(180,3.2)])
    F.add(tr(lathe([(2.35,-.05),(2.30,.45),(2.0,1.15),(1.4,1.75),(.6,2.1),(0,2.2)],24),(0,0,4.6)),'schale',None,tint=BLAU,ang=60);F.add(join(*[tr(tube([(math.sin(a)*2.36,-math.cos(a)*2.36,.0),(math.sin(a)*2.33,-math.cos(a)*2.33,.45),(math.sin(a)*2.03,-math.cos(a)*2.03,1.16),(math.sin(a)*1.42,-math.cos(a)*1.42,1.77),(0,0,2.22)],.055,n=11,res=5),(0,0,4.6)) for a in np.linspace(0,math.tau,9)[:-1]],tr(reif((0,0,4.62),2.28,.12,.10,seg=24)),tr(sph(.22,u=10,v=7),(0,0,6.95)),tube([(0,0,6.9),(0,0,7.9)],[.08,.02],n=3,res=6),*[tube([(math.sin(a)*2.55,-math.cos(a)*2.55,2.75),(math.sin(a)*2.55,-math.cos(a)*2.55,3.3)],.035,n=2,res=5) for a in np.linspace(-.8,.8,9)],tube([(math.sin(a)*2.55,-math.cos(a)*2.55,3.32) for a in np.linspace(-.85,.85,9)],.05,n=15,res=6)),'metall',None,tint=MESSING)
    F.add(join(*[tr(box(.62,.62,.16,.03,1),(math.sin(a)*2.32,-math.cos(a)*2.32,2.70),(0,0,math.degrees(a))) for a in np.linspace(-.8,.8,7)]),'fels',None,tint=(.58,.58,.64));return F
@ding(1.,2.2)
def schmiede():
    return neu_schmiede()
def neu_schmiede():
    f=ALT['schmiede'][0];w=natur.dach
    def d2(b,t,h,**k): k['farbe']=(.16,.055,.045);w(b,t,h,**k)
    natur.dach=d2
    try: F=f()
    finally: natur.dach=w
    for p in F.parts:
        if p['m']=='fels' and p['tint'][0]>.38: p['tint']=(.66,.63,.60)
    return F
@ding(1.,2.4)
def turm():
    """Sternwarte: hoher weißer Turm mit Goldring und drei Dächern, von überall zu sehen"""
    F=Fig('turm');rundwand(F,2.05,8.4);tuer(F,2.0,w=1.15);rundfenster(F,1.96,[(0,3.6),(90,3.6),(180,3.6),(-90,3.6)],(.5,1.2));rundfenster(F,1.92,[(45,6.2),(135,6.2),(-135,6.2),(-45,6.2)],(.5,1.2));F.add(join(tr(lathe([(1.95,7.9),(2.85,8.6),(2.85,8.95),(1.8,8.95)],24)),tr(lathe([(1.45,8.9),(1.40,11.0)],20))),'stoff',None,tint=WEISS,ang=40)
    F.add(join(reif((0,0,8.78),2.86,.14,.07,seg=28),reif((0,0,11.0),1.42,.10,.08,seg=22),*[tube([(math.sin(a)*2.7,-math.cos(a)*2.7,8.95),(math.sin(a)*2.7,-math.cos(a)*2.7,9.65)],.04,n=2,res=5) for a in np.linspace(0,math.tau,17)[:-1]],reif((0,0,9.68),2.67,.045,.07,seg=28)),'metall',None,tint=MESSING);G_=Fig('x');rundfenster(G_,1.40,[(i*60,9.4) for i in range(6)],(.46,1.1));F.parts+=G_.parts;runddach(F,2.15,4.8,10.95,BLAU,4,7,1.35)
    F.add(join(*[tr(reif((0,0,0),q,.09,.09,seg=30),(0,0,17.6),(w,k,0)) for q,w,k in((1.15,90,0),(.92,24,62))]),'metall',None,tint=MESSING);F.add(tr(sph(.36,u=14,v=10),(0,0,17.6)),'licht',None,tint=(.35,.72,1.),wear=0)
    G_=Fig('x');rundwand(G_,.80,6.2);runddach(G_,1.15,2.1,6.15,BLAU2,8,5)
    for p in G_.parts: p['bm'].transform(Matrix.Translation((1.95,.9,0)))
    F.parts+=G_.parts;return F
@ding(1.,1.6)
def windrad():
    """Windmühle der Blütenwiesen"""
    F=Fig('windrad');F.add(tr(lathe([(2.0,-.3),(1.95,.5),(1.5,3.4),(1.25,5.2)],10)),'stoff',None,tint=WEISS,ang=30);F.add(tr(lathe([(2.12,-.3),(2.10,.55),(1.98,.62)],10)),'fels',None,tint=(.50,.50,.56),ang=30);tuer(F,1.88,.3,.9);runddach(F,1.72,1.9,5.15,(.60,.12,.10),3,4);rundfenster(F,1.50,[(0,3.1),(90,2.4),(-90,2.4)],(.42,.8));c=V(0,-1.75,4.75);H_,S_=[tube([(0,-.9,4.75),(0,-1.95,4.75)],[.16,.13],n=2,res=8)],[]
    for i in range(4):
        M_=Matrix.Translation(c)@Matrix.Rotation(math.radians(28+i*90),4,'Y');b=join(tr(box(.13,.10,3.7,.01,1),(0,0,1.95)),*[tr(box(.95,.05,.06),(.42,0,.9+j*.55)) for j in range(6)],tr(box(.06,.05,2.9),(.90,0,2.25)));b.transform(M_);H_.append(b);s=solid(_bm([(.06,.05,.82),(.90,.05,.82),(.90,.05,3.68),(.06,.05,3.68)],[(0,1,2,3)]),.03);s.transform(M_);S_.append(s)
    F.add(join(*H_),'holz',None,tint=FACH);F.add(join(*S_),'stoff',None,tint=(.88,.80,.62));return F
@ding(1.,2.)
def himmelstor():
    """Mitte der Stadt: schwebender Kristall im goldenen Ring über einem Brunnenbecken"""
    F=Fig('himmelstor');F.add(join(tr(lathe([(2.1,-.2),(2.1,.30),(1.95,.40),(1.70,.40),(1.62,.16),(0,.14)],28)),tr(lathe([(.62,.1),(.52,.5),(.40,.9),(.70,1.12),(.70,1.24),(0,1.26)],16))),'fels',None,tint=(.72,.70,.72),ang=35);F.add(tr(lathe([(0,.30),(1.70,.30)],28)),'schale',None,tint=(.05,.30,.48));F.add(join(tr(lathe([(1.22,-.09),(1.42,-.09),(1.42,.09),(1.22,.09)],36),(0,0,2.75),(90,0,0)),*[tr(prism([(-.11,0),(.11,0),(0,.46)],.12,.01,1),(math.sin(a)*1.40,0,2.75+math.cos(a)*1.40),(0,math.degrees(a),0)) for a in np.linspace(0,math.tau,13)[:-1]],reif((0,0,.36),2.02,.06,.06,seg=30),reif((0,0,1.20),.70,.05,.04,seg=18)),'metall',None,tint=MESSING);F.add(tr(lathe([(0,-.85),(.44,.0),(.30,.42),(0,.95)],6),(0,0,2.70)),'licht',None,tint=(.25,.66,1.),wear=0,ang=10);return F
@ding(1.,1.2)
def stand():
    F=ALT['stand'][0]()
    for p in F.parts:
        if p['m']=='stoff' and p['tint'][0]<.7: p['tint']=(.06,.20,.50)
        elif p['m']=='stoff': p['tint']=(.88,.84,.74)
    return F
@ding(1.,.9)
def laterne():
    """Kristalllampe"""
    F=Fig('laterne');F.add(join(tr(lathe([(.20,-.1),(.20,.14),(.10,.24),(.06,.5),(.055,2.2),(.09,2.3)],10)),tube([(0,0,2.25),(0,-.06,2.62),(0,-.34,2.74),(0,-.56,2.52)],[.05,.045,.04,.03],n=9,res=6)),'metall',None,tint=(.16,.18,.26));F.add(join(reif((0,-.56,2.44),.09,.03,.03,seg=10),reif((0,0,.5),.06,.04,.03,seg=10),reif((0,0,2.0),.055,.04,.03,seg=10)),'metall',None,tint=MESSING);F.add(tr(lathe([(0,-.24),(.13,0),(.09,.14),(0,.22)],6),(0,-.56,2.20)),'licht',None,tint=(.45,.78,1.),wear=0,ang=10);return F
@ding(1.,1.)
def pfosten():
    """Brückenpfosten mit Seil bis zum nächsten Pfosten (Abstand 3)"""
    F=Fig('pfosten');F.add(join(tr(box(.24,.24,1.45,.03,1,.85),(0,0,.45))),'fels',None,tint=(.70,.67,.64),ang=30);F.add(tr(lathe([(.17,0),(.19,.10),(.05,.30),(0,.32)],4),(0,0,1.16),(0,0,45)),'metall',None,tint=MESSING);F.add(tube([(0,0,1.02),(.75,0,.80),(1.5,0,.72),(2.25,0,.80),(3.,0,1.02)],.035,n=9,res=5),'leder',None,tint=(.42,.30,.16));return F
@ding(.30,2.2)
def luftschiff():
    """Handelsschiff am Steg: Holzrumpf unter einem gestreiften Ballon"""
    F=Fig('luftschiff');B=tr(sph(1.,2.05,2.05,5.2,28,22),(0,0,0),(90,0,0));A_=[];st=lambda c:(1,1,1) if (math.floor((math.atan2(c.x,c.z)+math.pi)/math.tau*12))%2 else (6.5,3.9,1.75);F.add(tr(B,(0,0,6.6)),'stoff',None,tint=(.13,.20,.50),tintf=lambda c:(1,1,1) if (math.floor((math.atan2(c.x,c.z-6.6)+math.pi)/math.tau*16))%2 else (5.6,3.5,1.35),ang=80)
    T_=Ton((-1.6,-3.9,-.4),(1.6,3.9,2.4),.07);T_.plus(ell((0,0,1.9),(1.25,3.5,1.75)),0).minus(quader_((0,0,2.75),(4,9,1.9),.02),.05).minus(ell((0,0,2.1),(1.05,3.15,1.35)),.05);F.add(T_.netz(1),'holz',None,tint=(.34,.17,.085),ang=60);F.add(join(*[tube([(k*1.16*math.sqrt(max(0,1-(y/3.42)**2)),y,1.86) for y in np.linspace(-3.4,3.4,17)],.10,n=33,res=6) for k in(-1,1)],tube([(0,-3.4,1.8),(0,-4.3,2.25),(0,-5.0,2.9)],[.13,.09,.04],n=7,res=7)),'holz',None,tint=FACH)
    F.add(join(*[tube([(k*1.05,y,1.9),(k*1.75,y*1.25,5.6)],.035,n=2,res=4) for k in(-1,1) for y in(-2.3,-.8,.8,2.3)]),'leder',None,tint=(.42,.30,.16));F.add(join(*[tr(reif((0,0,0),2.05*math.sqrt(1-(y/5.2)**2)+.0,.10,.05,seg=28),(0,y,6.6),(90,0,0)) for y in(-3.4,-1.2,1.2,3.4)],*[tr(lathe([(0,.5),(.5,0),(.55,-.2),(0,-.1)],12),(0,k*5.1,6.6),(k*-90,0,0)) for k in(-1,1)]),'metall',None,tint=MESSING);F.add(join(*[tr(prism([(0,-.7),(1.9,-.3),(2.2,.9),(0,.7)],.07),(0,4.3,6.6),(0,w,90)) for w in(0,90,180,270)]),'stoff',None,tint=(.62,.10,.08));F.add(join(*[tr(sph(.13,u=8,v=6),(k*1.0,-2.7,2.15)) for k in(-1,1)]),'licht',None,tint=(1.,.66,.28),wear=0);return F
@ding(1.,2.4)
def insel():
    """schwebendes Felsstück für die Ferne, oben Wiese mit zwei Bäumen"""
    F=Fig('insel');T_=[tr(stone(5.6,5.0,3.4,101,26,.10,1,.03),(0,0,-1.6)),tr(stone(3.9,3.4,3.6,102,24,.10,1,.03),(.3,.1,-3.9)),tr(stone(2.1,1.9,3.2,103,22,.08,1,.03),(-.1,.3,-6.1)),tr(stone(1.2,1.1,2.0,104,20,.06,1,.03),(2.0,-.6,-3.6)),tr(stone(1.0,1.0,1.8,105,20,.06,1,.03),(-1.8,.9,-4.0))];F.add(join(*T_),'fels',None,tint=(.50,.46,.50),ang=32);F.add(tr(rough_(sph(2.95,1.02,.92,.17,22,9),.10,1.4,3),(0,0,-.02)),'feder',None,tint=(.26,.42,.12),ang=70)
    for x,y,r,c in((-.9,.4,.85,AHORN[1]),(.9,-.3,.70,KIRSCH[0]),(.2,1.1,.6,(.30,.44,.10))): F.add(tube([(x,y,.1),(x,y,1.3)],[.14,.09],n=2,res=6),'holz',None,tint=(.16,.09,.06));F.add(rough_(tr(sph(r,1,1,.9,9,7),(x,y,1.5+r*.5)),.10,1.8,int(r*10)),'feder',None,tint=c,ang=80)
    return F
from kit import _bm
for n_ in('wagen','wegweiser','feuer','zelt','zaun','fass','kiste','heu','vogelscheuche','kuerbis','schilf'): neu(n_,n_,None)
if __name__=='__main__':
    nur=[a for a in sys.argv[1:]];reset();obs=[]
    for n,(f,d,ao) in A.items():
        if nur and n not in nur: continue
        F=f();F.build(ao=ao,samples=16,lo=.3,dec=d);F.ob.location=(0,0,0);F.ob.name=n;obs.append(F.ob);F.ob.hide_render=True
    if not nur: bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/natur.blend');export(f'{OUT}/natur.glb',obs)
    print({o.name:len(o.data.polygons) for o in obs})
    for o in obs: o.hide_render=False
    cols=8 if not nur else 5;obs=[o for o in obs if nur or not o.name.endswith('_f')]
    for i,o in enumerate(obs): w=max(o.dimensions.x,o.dimensions.y,o.dimensions.z);s=3.7/w;o.scale=(s,)*3;o.location=((i%cols)*4.3,0,-(i//cols)*4.6);o.rotation_euler=(0,0,math.radians(24))
    bpy.context.view_layer.update();shot('/tmp/kz/natur.jpg',obs,views=((0,6),),res=(1900,1500) if not nur else (1600,1000),samples=10,zoom=3.)
