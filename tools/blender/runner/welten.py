# Die drei Welten des Schatzrenners als Streckenstücke von 16 m. Licht ist fertig in die Punktfarben gebacken (Cycles),
# das Spiel zeichnet sie ohne Lampen. Aufruf: python3 welten.py hoehle|wald|burg <variante 0..> [bild]
# Strecke läuft nach +Y, Mitte x=0, Laufbahn x -2,2 bis 2,2. Glühpunkte (Fackeln, Kristalle) landen in <name>.json.
import json
from werk import *
from kit import _bm
from kobolde import reifen_,muenze
from dinge import brett,kette,pilz,moos,rinde,HOLZ,EISEN,GOLD
L=16.;GLUEH=[];LAMPEN=[]
def glueh(p,f,g=1.,flacker=0): GLUEH.append([round(float(x),2) for x in p]+[f,g,flacker])
def lampe(p,f,e,r=.12): LAMPEN.append((tuple(p),tuple(hx(f)),e,r))
def gitterflaeche(f,nu,nv): return _bm([f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)],[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)])
def per(x,y,z=0,s=1.,seed=0): 
    """Rauschen, das sich nach 16 m wiederholt"""
    a=y/L*math.tau;return noise.noise(Vector((x*s+seed*3.7,math.cos(a)*L/math.tau*s,math.sin(a)*L/math.tau*s+z*s*.9)))
def bahn(F,r,farben_,fuge,rand,b0=.42,tief=.02,unruhe=1.,spalt=.035,hoch=.05):
    """Pflaster, jede Spur eigene Steinreihen, dazwischen ein dunkler Streifen zur Orientierung"""
    F.add(gitterflaeche(lambda u,v:(-2.5+5*u,L*v,-.045+.012*per(-2.5+5*u,L*v,0,2.)),22,64),fuge,glatt=80,ziel=0,fleck=.5)
    for s in(-1,0,1):
        y=0.;reihe=0
        while y<L-.05:
            d=min(L-y,r.uniform(.8,1.25)*b0);d=L-y if L-y-d<b0*.5 else d;k=r.choice((2,2,3)) if b0<.6 else r.choice((1,2));c=sorted([0,1]+[(i+1)/k+r.uniform(-.08,.08)*unruhe for i in range(k-1)])
            for a,e in zip(c[:-1],c[1:]):
                x0,x1=-.58+1.16*a+spalt/2,-.58+1.16*e-spalt/2;q=box(x1-x0,d-spalt,.10,.020,1);bmesh.ops.subdivide_edges(q,edges=[g for g in q.edges if g.calc_length()>.34],cuts=1,use_grid_fill=True);rough_(q,.010*unruhe,5,r.randrange(99));f=hx(r.choice(farben_))*r.uniform(.86,1.14);F.add(tr(q,(s*1.25+(x0+x1)/2,y+d/2,hoch-.10+r.uniform(-tief,0)-.0),(r.uniform(-1,1)*unruhe,r.uniform(-1,1)*unruhe,0)),lambda P,f=f:np.tile(f,(len(P),1)),glatt=50,ziel=46)
            y+=d;reihe+=1
    for k in(1,-1):   # Randsteine
        y=0.
        while y<L-.05:
            d=min(L-y,r.uniform(.5,.85));d=L-y if L-y-d<.35 else d;q=box(.30,d-.04,.26,.045,2);rough_(q,.022*unruhe,3.5,r.randrange(99));f=hx(r.choice(rand))*r.uniform(.88,1.12);F.add(tr(q,(k*2.10+k*.08,y+d/2,.02),(0,0,r.uniform(-2,2)*unruhe)),lambda P,f=f:np.tile(f,(len(P),1)),glatt=50,ziel=70);y+=d
def kristall(F,p,s,n,f,r,licht='5af0ff'):
    for i in range(n):
        a=r.uniform(0,math.tau);w=0 if i==0 else r.uniform(18,46);h=s*(1 if i==0 else r.uniform(.4,.75));q=h*.17;b,fn=facetten(lathe([(q*.8,-.05),(q,h*.18),(q*.92,h*.72),(0,h)],6),*f,seed=i);F.add(tr(b,p,(w*math.sin(a),w*math.cos(a),r.uniform(0,60))),fn,m='licht',glatt=5,ziel=0,richt=False)
    glueh((p[0],p[1],p[2]+s*.45),licht,s*1.7)
def fass(F,p,s=1.,rot=(0,0,0)):
    F.add(tr(lathe([(0,0),(.20,0),(.245,.16),(.26,.30),(.245,.44),(.20,.60),(0,.60)],14),p,rot,s),('55402c','a07444'),glatt=50)
    for z,q in((.10,.235),(.48,.243)): F.add(tr(tr(reifen_((q,q),.018,14,5),(0,0,z)),p,rot,s),EISEN,glatt=80)
def goldhaufen(F,p,s,r):
    b=lathe([(s,0),(s*.78,s*.16),(s*.45,s*.34),(0,s*.46)],16,n=8);rough_(b,s*.08,4/s*.5,3);F.add(tr(b,p),('b86a12','f0a828'),glatt=40)
    for i in range(int(20*s/.5)): a=r.uniform(0,math.tau);d=r.uniform(0,1)**.6;F.add(tr(muenze(.06,.02),(p[0]+math.cos(a)*d*s,p[1]+math.sin(a)*d*s,p[2]+s*.47*(1-d**1.3)+.015),(r.uniform(-40,40),r.uniform(-40,40),0)),('ffc838','ffe68a'),glatt=35)
    for i in range(3): a=r.uniform(0,math.tau);b,f=facetten(lathe([(0,.05),(.05,.05),(.08,.02),(0,-.07)],6),*r.choice((('8a0a46','ff8ac8'),('0a4a9a','8ad8ff'),('0a7a5a','9affd0'))),seed=i);F.add(tr(b,(p[0]+math.cos(a)*s*.5,p[1]+math.sin(a)*s*.5,p[2]+s*.36),(20,30,0)),f,glatt=5,ziel=0,richt=False)
    glueh((p[0],p[1],p[2]+s*.5),'ffc040',s*1.5)
def truhe(F,p,dreh):
    T=lambda b:tr(b,p,(0,0,dreh))
    F.add(T(tr(box(.86,.52,.42,.03,2),(0,0,.22))),('5a2f16','96592c'),glatt=40);b=lathe([(.27,-.43),(.27,.43)],14,a0=-90,a1=90,th=.03);F.add(T(tr(b,(0,.26,.62),(0,90,0))),('6a3a1c','a8683a'),glatt=50)
    for x in(-.28,.28): F.add(T(tr(box(.085,.55,.45,.012,1),(x,0,.22))),('c8861c','ffcf52'))
    F.add(T(tr(box(.17,.04,.19,.012,1),(0,-.28,.36))),('e8a021','ffe27a'));goldhaufen(F,T(_bm([(0,0,.36)],[])).verts[0].co if 0 else (p[0],p[1],p[2]+.34),.30,random.Random(2))
def lore(F,p,dreh,r):
    T=lambda b:tr(b,p,(0,0,dreh));V=[]
    b=box(.78,1.15,.60,.04,2,1.25);F.add(T(tr(b,(0,0,.62))),('3c4454','8490a4'),glatt=40);F.add(T(tr(box(1.06,1.52,.07,.02,1),(0,0,.93))),('6a3a1c','a8683a'),glatt=40);goldhaufen(F,(p[0],p[1],p[2]+.93),.50,r)
    for x in(-.34,.34):
        for y in(-.36,.36): F.add(T(tr(lathe([(0,-.05),(.17,-.05),(.19,-.02),(.17,.05),(0,.06)],14),(x,y,.19),(0,90 if x>0 else -90,0))),EISEN,glatt=40)
def laterne(F,p,f=('ffcf6a','fff3c4'),licht='ffa040',e=26):
    x,y,z=p;F.add(tr(lathe([(0,0),(.11,0),(.12,.03),(.10,.05)],8),p),EISEN);F.add(tr(lathe([(.085,.04),(.10,.14),(.08,.25)],8),p),f,m='licht');F.add(tr(lathe([(.13,.24),(.10,.29),(.03,.36),(0,.37)],8),p),EISEN)
    for i in range(4): a=i*math.pi/2+.4;F.add(tube([(x+math.cos(a)*.10,y+math.sin(a)*.10,z+.04),(x+math.cos(a)*.10,y+math.sin(a)*.10,z+.25)],.010,n=2,res=4),EISEN)
    glueh((x,y,z+.15),licht,1.5,1);lampe((x,y,z-.1),licht,e)
# ------------------------------------------------------------------ Mooshöhle
def hoehle(v):
    F=Ding(f'hoehle{v}');r=random.Random(11+v)
    bahn(F,r,('6e665a','7c7263','635c52','837662'),('2a2a1c','3a4a22'),('585248','6a6254','5a6a3a'))
    def wand(u,t,k=1):   # Tunnelröhre mit Beulen
        a=math.radians(-34+248*u);y=L*t;R=4.5+.62*per(math.cos(a)*4,y,math.sin(a)*4,.42)+.34*per(math.cos(a)*4,y,math.sin(a)*4,1.1);return (math.cos(a)*R*1.02,y,1.35+math.sin(a)*R*1.16)
    F.add(gitterflaeche(wand,44,46),lambda P:(lambda m,h:(hx('3c3a40')*(1-h)+hx('5c5650')*h)*(1-m)+hx('3f5a34')*m)(np.clip(rausch(P,.9,3)*2.2+.30,0,.8)[:,None],np.clip(P[:,2]/6+rausch(P,1.7)*.8,0,1)[:,None]),glatt=80,ziel=0)
    F.add(gitterflaeche(lambda u,t:(-4.6+9.2*u,L*t,-.06+.10*per(-4.6+9.2*u,L*t,0,1.1)*min(1,max(0,abs(-4.6+9.2*u)-2.3)*2)),30,40),lambda P:hx('4a4238')*(1-(q:=np.clip(rausch(P,1.3)*2+.35,0,1)[:,None]))+hx('4a6a2c')*q,glatt=80,ziel=0)
    for k in(1,-1):   # Felsen am Fuß der Wand
        for i in range(8): y=(i+.5)*2+r.uniform(-.5,.5);s=r.uniform(.8,1.5);F.add(tr(stone(s*1.1,s*1.25,s*1.1,r.randrange(999),24,.08,1,.02),(k*r.uniform(3.3,3.7),y,s*.28),(0,0,r.uniform(0,360))),('3e3a3c','7a7264'),glatt=42,ziel=260,fleck=.3);moos(F,[((k*r.uniform(2.85,3.4),y+r.uniform(-.4,.4),s*.62),r.uniform(.22,.42))],i,('355e22','86b83e'))
        for i in range(5): y=r.uniform(.4,15.6);pilz(F,(k*r.uniform(2.5,2.8),y,.02),r.uniform(1.3,2.6),('b8402a','ff8250'))
        for i in range(9): y=r.uniform(.2,15.8);F.add(tr(stone(.3,.3,.22,i+50,12,.1,0),(k*r.uniform(2.45,2.85),y,.05),(0,0,r.uniform(0,90))),('4a4644','857c6c'),glatt=35)
    for y in(4.,12.):   # Stützrahmen
        for k in(1,-1): F.add(tr(brett(4.9,.30,.30,int(y)+k,.03),(k*2.78,y,2.3),(0,90,0)),('4c3a2a','94744e'),glatt=45);F.add(tube([(k*2.72,y,3.35),(k*1.85,y,4.45)],[.10,.10],n=3,res=6),('4c3a2a','94744e'),glatt=45);F.add(tr(box(.36,.36,.10,.02,1),(k*2.78,y,3.3)),EISEN);F.add(tr(stone(.62,.62,.34,int(y)+k,20,.08,0),(k*2.80,y,.12)),('58544e','8a8272'),glatt=35)
        F.add(tr(brett(6.3,.34,.34,int(y)+9,.03),(0,y,4.62)),('55402c','a08058'),glatt=45);F.add(tube([(1.62*(1 if y<8 else -1),y,4.5),(1.62*(1 if y<8 else -1),y,4.12)],.014,n=2,res=5),EISEN)
        s=1 if y<8 else -1;laterne(F,(1.62*s,y,3.76),e=60);laterne(F,(-2.50*s,y-.02,2.35),e=40);F.add(tube([(-2.66*s,y,2.80),(-2.50*s,y,2.84),(-2.50*s,y,2.70)],.018,n=5,res=5),EISEN)
    P=[(3.0,1.6),(-3.1,7.9),(3.1,9.6),(-3.0,15.0)] if v==0 else [(-3.0,2.0),(3.1,6.6),(-3.1,10.2),(3.0,14.6)]
    for i,(x,y) in enumerate(P): kristall(F,(x,y,.35),r.uniform(1.1,1.7),6,(('0a7ab0','8ff6ff'),('8a1ab8','ff9aff'))[(i+v)%2],r,('3ad8ff','e070ff')[(i+v)%2])
    for k in(1,-1):
        for i in range(3): y=r.uniform(1,15);z=r.uniform(4.2,5.4);kristall(F,(k*r.uniform(3.2,3.7),y,z-.9),.55,4,('0a7ab0','8ff6ff'),r)
    if v==0: lore(F,(-3.05,5.3,0),8,r);fass(F,(2.85,6.2,0),1.25);fass(F,(3.3,6.9,0),1.15);fass(F,(2.9,7.3,.28),1.0,(0,90,70))
    else: truhe(F,(2.95,4.9,.05),-28);goldhaufen(F,(-2.95,13.0,0),.62,r);fass(F,(-2.9,6.3,0),1.25);fass(F,(-3.2,5.5,0),1.1)
    for i in range(9):   # Ranken von der Decke
        x,y=r.uniform(-2.6,2.6),r.uniform(0,16);z=5.7-.12*x*x;l=r.uniform(.5,1.3);F.add(tube([(x,y,z),(x+.06,y,z-l*.5),(x-.03,y,z-l)],[(.035,.02),(.03,.02),(.004,.004)],n=7,res=5),('7fae3c','35551e'))
    return F,dict(himmel=(.030,.055,.060),sonne=None,hell=5.2)
# ------------------------------------------------------------------ Dunkelwald
def wald(v):
    F=Ding(f'wald{v}');r=random.Random(31+v)
    bahn(F,r,('6a6a72','777684','5c5e68','7f7a86'),('1e2a1c','3a4a26'),('4a4e58','5c6270','42583e'),.52,.03,1.5,.055)
    F.add(gitterflaeche(lambda u,t:((-13+10.7*u),L*t,-.05+max(0,(1-u))**1.3*2.2+.32*per(-13+10.7*u,L*t,0,.6)*min(1,(1-u)*4)),26,40),lambda P:hx('1c3a26')*(1-(q:=np.clip(rausch(P,1.1)+.5,0,1)[:,None]))+hx('3c6a34')*q,glatt=80,ziel=0)
    F.add(gitterflaeche(lambda u,t:(13-10.7*u,L*t,-.05+max(0,(1-u))**1.3*2.2+.32*per(13-10.7*u,L*t,0,.6)*min(1,(1-u)*4)),26,40),lambda P:hx('1c3a26')*(1-(q:=np.clip(rausch(P,1.1)+.5,0,1)[:,None]))+hx('3c6a34')*q,glatt=80,ziel=0)
    boden=lambda x,y:-.05+max(0,(abs(x)-2.3)/10.7)**1.3*2.2
    def baum(x,y,h,d,nah=True):
        k=1 if x>0 else -1;z=boden(x,y)-.1;b=r.uniform(-.5,.5);P=[(x,y,z),(x+.10*b,y+.1,z+h*.25),(x-k*.3+b*.4,y,z+h*.6),(x-k*.9+b*.5,y+.2,z+h)];t=tube(P,[d*1.35,d*.82,d*.68,d*.4],n=16 if nah else 8,res=12 if nah else 7);rough_(t,d*.22,2.2,r.randrange(99));F.add(t,('2e1f1c','6a4a3a'),glatt=80,ziel=420 if nah else 110,fleck=.4)
        if nah:
            for i in range(5): a=i*1.257+b;F.add(tube([(x+math.cos(a)*d*.5,y+math.sin(a)*d*.5,z+h*.10),(x+math.cos(a)*d*1.5,y+math.sin(a)*d*1.5,z+.16),(x+math.cos(a)*d*2.5,y+math.sin(a)*d*2.5,z-.02)],[d*.42,d*.28,.03],n=7,res=7),('2a1c1a','5c4034'),glatt=80)
            for i in range(3): a=r.uniform(-.8,.8);q=Vector(P[2]).lerp(Vector(P[3]),i*.45);e=q+Vector((-k*r.uniform(1.0,1.9),a*1.6,r.uniform(.3,.9)));F.add(tube([q,q.lerp(e,.5)+Vector((0,0,.15)),e],[d*.34,d*.22,d*.08],n=6,res=6),('2e1f1c','5c4034'),glatt=80)
        for i in range(6 if nah else 3):
            a=r.uniform(0,math.tau);R_=r.uniform(.5,1.5);s=r.uniform(1.0,1.6)*(1 if nah else 1.5);b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=3 if nah else 2,radius=s);b=tr(b,sc=(1,1,.62));rough_(b,s*.34,1.9/s,r.randrange(99));F.add(tr(b,(P[3][0]+math.cos(a)*R_,P[3][1]+math.sin(a)*R_,P[3][2]+r.uniform(-.3,1.1))),('163c3a','3f8a5c') if i%2 else ('1a3244','35707a'),glatt=35,ziel=300 if nah else 110)
    for y,k in((1.6,1),(5.4,-1),(9.4,1),(13.5,-1)): baum(k*r.uniform(3.9,4.5)*1.,y,r.uniform(6.3,7.6),r.uniform(.40,.55))
    for k in(1,-1):
        for i in range(5): baum(k*r.uniform(6.5,11.5),1.6+i*3.2+r.uniform(-1,1),r.uniform(6,9),r.uniform(.28,.42),False)
        for i in range(16):   # Grasbüschel und Farne
            x,y=k*r.uniform(2.5,5.0),r.uniform(.2,15.8);z=boden(x,y)
            for j in range(5): a=r.uniform(0,math.tau);h=r.uniform(.25,.55);F.add(tube([(x,y,z),(x+math.cos(a)*.10,y+math.sin(a)*.10,z+h*.7),(x+math.cos(a)*.28,y+math.sin(a)*.28,z+h)],[(.035,.008),(.030,.008),(.003,.002)],n=5,res=4),('1f4a2c','6fb060'))
        for i in range(4):   # Leuchtpilze in Gruppen
            x,y=k*r.uniform(2.55,3.3),i*4+r.uniform(.6,3.4);z=boden(x,y)
            for j in range(4): pilz(F,(x+r.uniform(-.3,.3),y+r.uniform(-.3,.3),z-.02),r.uniform(1.3,3.4)*(1.3 if j==0 else .8),(('0a9ac8','9af6ff'),('7a3ae0','e0a8ff'))[(i+v+(k>0))%2],'cfe8f0',None,'licht')
            glueh((x,y,z+.3),('40d8ff','b070ff')[(i+v+(k>0))%2],1.7);lampe((x,y,z+.75),('40d8ff','b070ff')[(i+v+(k>0))%2],9)
        for i in range(4): s=r.uniform(.5,1.1);x,y=k*r.uniform(2.9,4.6),r.uniform(0,16);F.add(tr(stone(s*1.2,s,s*.9,r.randrange(999),22,.08,1),(x,y,boden(x,y)+s*.2)),('3a4048','7a8490'),glatt=42,ziel=220);moos(F,[((x,y,boden(x,y)+s*.58),s*.38)],i,('1f5a40','6fc088'))
    def steinlaterne(x,y):
        for w,h,z in((.42,.16,.08),(.20,.62,.45),(.40,.10,.80)): F.add(tr(box(w,w,h,.02,1),(x,y,z)),('4a5058','8c949c'),glatt=40)
        F.add(tr(box(.24,.24,.26,.02,1),(x,y,.98)),('ffb850','fff0b8'),m='licht')
        for a,b in((1,1),(1,-1),(-1,1),(-1,-1)): F.add(tr(box(.06,.06,.28,.008,1),(x+a*.14,y+b*.14,.98)),('4a5058','8c949c'))
        F.add(tr(lathe([(.36,0),(.33,.06),(.10,.24),(0,.32)],4),(x,y,1.12),(0,0,45)),('4a5058','98a0a8'),glatt=30);glueh((x,y,.98),'ffb050',1.6,1);lampe((x*.97,y-.3,1.05),'ffa850',26);lampe((x*.90,y,1.5),'ffa850',14)
    steinlaterne(-2.72,3.2 if v==0 else 7.6);steinlaterne(2.72,11.3 if v==0 else 15.0)
    for y0,k in(((7.2,1),(13.4,-1)) if v==0 else ((2.2,-1),(8.4,1))):   # Zaunstück
        for i in range(4): F.add(tube([(k*2.75,y0+i*.75,-.05),(k*(2.78+r.uniform(-.05,.05)),y0+i*.75,r.uniform(.8,1.05))],[.065,.05],n=3,res=6),('3a281e','7a5a42'),glatt=50)
        for z in(.38,.72): F.add(tr(brett(2.5,.05,.12,int(y0*3+z*9),.01),(k*2.74,y0+1.12,z),(r.uniform(-3,3),0,90)),('3a281e','8a684a'),glatt=45)
    return F,dict(himmel=(.045,.075,.14),sonne=((.35,.25,-1.),(.50,.68,1.),2.2),hell=2.5)
# ------------------------------------------------------------------ Glutfestung
def burg(v):
    F=Ding(f'burg{v}');r=random.Random(51+v);ST=('3a3238','857068')
    bahn(F,r,('66666e','74727a','5a5a64','7c7678'),('1c1416','2a1c1c'),('50505a','64626a'),.86,.008,.45,.03)
    F.add(tr(box(5.5,L,.9,0),(0,L/2,-.52)),('1e181c','3a3034'),ziel=0)   # Brückenkörper
    for k in(1,-1):
        y=0.
        while y<L-.05:   # Brüstung aus Quadern mit Zinnen
            for z,h in((.20,.38),(.57,.34)): q=box(.42,.97,h,.03,2);rough_(q,.016,3,r.randrange(99));F.add(tr(q,(k*2.48,y+.5+(.0 if z<.3 else 0),z)),lambda P,f=r.uniform(.85,1.15):np.tile(hx('6c6870')*f,(len(P),1)),glatt=45,ziel=80)
            if int(y)%2==0 and not(3<=y%8<5): q=box(.44,.72,.44,.04,2);rough_(q,.02,3,r.randrange(99));F.add(tr(q,(k*2.48,y+.5,.95)),('504e58','908c94'),glatt=45,ziel=90)
            y+=1.
        for y in(4.,12.):   # Pfeiler mit Banner, Feuerschale
            for z,w,h in((.5,1.0,1.1),(2.35,.78,2.7),(3.85,1.02,.34),(4.15,.84,.30)):
                q=box(w,w,h,.05,2);bmesh.ops.subdivide_edges(q,edges=[e for e in q.edges if e.calc_length()>.6],cuts=3,use_grid_fill=True);rough_(q,.022,2.4,r.randrange(99));F.add(tr(q,(k*2.95,y,z)),('44424c','868088'),glatt=45,ziel=260,fleck=.25)
            for z in(1.55,2.25,2.95): F.add(tr(box(.80,.80,.035,.0),(k*2.95,y,z)),'2a2024')
            F.add(tr(lathe([(0,0),(.16,.02),(.34,.20),(.40,.34),(.34,.34),(.0,.26)],14),(k*2.95,y,4.28)),EISEN,m='metall',glatt=50)
            for i in range(7): a=i*.9;q=.20*(i%3)/2;F.add(tr(lathe([(0,0),(.12,.10),(.09,.28),(0,.52+.12*(i%2))],7,n=6),(k*2.95+math.cos(a)*q,y+math.sin(a)*q,4.52)),('ffdc5a','ff5a14'),m='licht',glatt=60)
            glueh((k*2.95,y,4.85),'ff8a30',3.,1);lampe((k*2.35,y-.3,4.7),'ff8a3a',95,.25)
            # Banner hängt zur Bahn hin an einer Stange, schaut dem Spieler entgegen
            F.add(tube([(k*2.95,y-.44,3.50),(k*1.95,y-.44,3.50)],.030,n=3,res=7),GOLD,m='metall');F.add(tr(sph(.06,1,1,1,8,6),(k*1.93,y-.44,3.50)),GOLD,m='metall')
            n,m=12,7;vs=[]
            for i in range(n):
                for j in range(m): u=j/(m-1)*2-1;t=i/(n-1);vs.append((k*2.32+u*.30,y-.45+.05*math.sin(t*5+u*2),3.48-1.55*t-(.20*(1-abs(u)) if i==n-1 else 0)*(-1)**0))
            F.add(solid(_bm(vs,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]),.02),lambda P,k=k:np.where((np.abs(np.abs(P[:,0]-k*2.32)-.30)<.07)[:,None],hx('ffb83a'),hx('b01c1c')*(1-np.clip((P[:,2]-1.9)/1.6,0,1)[:,None])+hx('e8402c')*np.clip((P[:,2]-1.9)/1.6,0,1)[:,None]),glatt=80)
            F.add(tr(prism([(-.15,-.10),(.15,-.10),(.19,.12),(.085,.03),(0,.17),(-.085,.03),(-.19,.12)],.03,.006),(k*2.32,y-.515,2.72)),('ffc23a','ffe68a'))
        for y0 in(4.,12.): n=9;[F.add((lambda R:(R.transform(Matrix.Translation((k*2.90,y0+.45+7.1*(i+.5)/n/1.,2.9-1.3*math.sin(math.pi*(i+.5)/n)))@Matrix.Rotation(math.radians(-math.cos(math.pi*(i+.5)/n)*26),4,'X')@Matrix.Rotation(math.pi/2*(i%2),4,'Y')),R)[1])(reifen_((.13,.44),.045,12,5)),EISEN,m='metall',glatt=80) for i in range(n) if 0<=y0+.45+7.1*(i+.5)/n<L or 1]
        # Felsnadeln und ferne Türme im Lavasee
        for i in range(4): x,y=k*r.uniform(6.,11),i*4+r.uniform(.5,3);h=r.uniform(4,8);q=stone(r.uniform(1.6,2.6),r.uniform(1.6,2.6),h,r.randrange(999),26,.06,1,.03);F.add(tr(q,(x,y,-4+h*.4)),lambda P:hx('ff5a1a')*.5*(t:=np.clip((-1.6-P[:,2])/1.6,0,1)[:,None])+hx('3c3036')*(1-t),glatt=40,ziel=240)
        x,y=k*(8.6 if (k>0)==(v==0) else 11.2),(6. if k>0 else 11.);R_=1.5
        b=lathe([(R_*1.2,-4),(R_,-2),(R_*.94,3.2),(R_*1.22,3.6),(R_*1.22,4.4),(0,4.4)],14);F.add(tr(b,(x,y,0)),('2a2026','6a565a'),glatt=40,ziel=0);F.add(tr(lathe([(R_*1.35,4.4),(R_*.7,6.2),(0,8.2)],14),(x,y,0)),('5a1a1c','b03a2c'),glatt=40)
        for i in range(7): a=i*.9+.3;z=-2+i*.85;F.add(tr(box(.30,.12,.62,.03,1),(x+math.sin(a)*R_*.97,y-math.cos(a)*R_*.97,z),(0,0,math.degrees(a))),('ffb040','ffe69a'),m='licht')
    # Lavasee
    for k in(1,-1): F.add(gitterflaeche(lambda u,t:(k*(2.3+13*u),L*t,-3.2+.12*per(k*(2.3+13*u),L*t,0,.9)),26,32),lambda P:(lambda q:hx('5a1008')*(1-q)+hx('ff6a14')*q+hx('ffd040')*np.clip(q-.62,0,1)*.9)(np.clip(.5+1.1*np.array([per(p[0],p[1],0,.55,2)+.6*per(p[0],p[1],0,1.4,5) for p in P]),0,1)[:,None]),m='licht',glatt=80,ziel=0)
    return F,dict(himmel=(.105,.075,.135),sonne=((-.5,.45,-.8),(1.,.66,.52),1.5),hell=2.1)
def baue(name,v,bild=False):
    leer();GLUEH.clear();LAMPEN.clear();STARK[0]=5. if name!='burg' else 3.2
    F,W=dict(hoehle=hoehle,wald=wald,burg=burg)[name](v);o=F.eins();sc=bpy.context.scene;print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),'Dreiecke',len(o.data.vertices),'Punkte')
    G=farben(o,'Grund')[:,:3].copy();li=np.zeros(len(G),bool)
    for p in o.data.polygons:
        if o.data.materials[p.material_index].name.startswith('licht'): li[list(p.vertices)]=True
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*W['himmel'],1);w.node_tree.nodes['Background'].inputs[1].default_value=3.
    if W['sonne']: d,f,e=W['sonne'];l=bpy.data.lights.new('s','SUN');l.energy=e;l.color=f;l.angle=.15;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);lo.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
    for s in(-1,0,1):   # Nachbarstücke, damit das Licht an den Nähten stimmt
        if s: q=bpy.data.objects.new('nb',o.data.copy());q.location=(0,s*L,0);sc.collection.objects.link(q)
        for p,f,e,rr in LAMPEN:
            if -6<p[1]+s*L<L+6: l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=f;l.shadow_soft_size=rr;lo=bpy.data.objects.new('l',l);lo.location=(p[0],p[1]+s*L,p[2]);sc.collection.objects.link(lo)
    sc.cycles.max_bounces=3;sc.cycles.sample_clamp_indirect=3.
    C=nachbar_glatt(o,backen(o,'COMBINED','Back',90)[:,:3],1);C=1-np.exp(-C*W['hell']);C=np.where(li[:,None],np.clip(G*1.05,0,1),C);print('mittlere Helligkeit Boden',C[(np.abs(o_:=np.array([q.co for q in o.data.vertices]))[:,0]<2)&(np.abs(o_[:,2])<.1)].mean(0).round(3))
    fertig_farbe(o,C)
    for q in list(sc.objects):
        if q!=o: bpy.data.objects.remove(q)
    for p in o.data.polygons: p.material_index=0
    while len(o.data.materials)>1: o.data.materials.pop(index=len(o.data.materials)-1)
    raus(o.name,normalen=False);json.dump(GLUEH,open(f'{OUT}/{o.name}.json','w'))
    if bild:
        m=material('zeig');nt=m.node_tree;nt.nodes.clear();a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Farbe';g=nt.nodes.new('ShaderNodeGamma');g.inputs[1].default_value=2;e=nt.nodes.new('ShaderNodeEmission');z=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(a.outputs[0],g.inputs[0]);nt.links.new(g.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],z.inputs[0]);o.data.materials[0]=m
        for s in(-1,1,2): q=bpy.data.objects.new('nb',o.data);q.location=(0,s*L,0);sc.collection.objects.link(q)
        w.node_tree.nodes['Background'].inputs[1].default_value=1;zeig(o.name,[((0,-4.6,3.3),(0,4,.9))],(560,900),hinten=W['himmel'],hell=.25,sonne=0,proben=4,brenn=24)
if __name__=='__main__': baue(sys.argv[1],int(sys.argv[2]),'bild' in sys.argv)
