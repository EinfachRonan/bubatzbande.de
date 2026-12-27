# Der Kerker: fünf Räume mit Gängen, Requisiten, gebackenes Licht (Lightmap), dazu Kollisionskarte und Lichtliste für das Spiel.
# Blender: x rechts, y = Norden, z hoch. Im Spiel: x, y = z, z = -y.
import json, sys, time
from skelett import *
R=dict( # x0,y0,x1,y1,Höhe
 halle=(-11,-10,11,10,7.),thron=(-14,14,14,36,9.),krypta=(-31,-9,-15,9,5.),schmiede=(15,-9,31,9,6.2),biblio=(-11,-27,11,-14,5.6),
 gN=(-2,10,2,14,4.4),gW=(-15,-2,-11,2,4.4),gO=(11,-2,15,2,4.4),gS=(-2,-14,2,-10,4.4),gKa=(-25,9,-21,22,4.4),gKb=(-21,18,-14,22,4.4),gSa=(21,9,25,22,4.4),gSb=(14,18,21,22,4.4))
OX,OY,W_,H_=-32,-28,64,65
H=np.zeros((H_,W_));Z=np.full((H_,W_),-1)
for i,(n,(a,b,c,d,h)) in enumerate(R.items()): H[b-OY:d-OY,a-OX:c-OX]=h;Z[b-OY:d-OY,a-OX:c-OX]=i
LAVA=(26,-7,30,7)
BLOCK=[];LIGHT=[];SOLID=[]
def blk(x,y,rx,ry): BLOCK.append((x,y,rx,ry))
class Welt(Fig):
    def __init__(s): super().__init__('kerker')
W=Welt();T=lambda bm,m,t=(1,1,1),a=35,**k:W.add(bm,m,None,tint=t,ang=a,**k)
def quad(p,q,r,s,nx=1,ny=1):
    P=[V(*v) for v in(p,q,r,s)];vs=[P[0].lerp(P[1],i/nx).lerp(P[3].lerp(P[2],i/nx),j/ny) for j in range(ny+1) for i in range(nx+1)]
    import kit;return kit._bm(vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)])
FLAT=[]
def flat(bm,m,t=(1,1,1)): FLAT.append((bm,m,t))
def huelle():
    at=lambda x,y:H[y,x] if 0<=x<W_ and 0<=y<H_ else 0
    # Boden und Decke je Raum
    for n,(a,b,c,d,h) in R.items():
        if n=='schmiede':
            la,lb,lc,ld=LAVA
            for q in((a,b,la,d),(lc,b,c,d),(la,b,lc,lb),(la,ld,lc,d)): flat(quad((q[0],q[1],0),(q[2],q[1],0),(q[2],q[3],0),(q[0],q[3],0)),'boden')
        else: flat(quad((a,b,0),(c,b,0),(c,d,0),(a,d,0)),'boden')
        flat(quad((a,d,h),(c,d,h),(c,b,h),(a,b,h)),'grotte')
    # Wände aus der Höhenkarte
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
        E={}
        for y in range(H_):
            for x in range(W_):
                a=H[y,x];b=at(x+dx,y+dy)
                if a>b: E.setdefault((x if dx else y,b,a),[]).append(y if dx else x)
        for (k,b,a),L in E.items():
            L.sort();s=L[0];p=s
            for v in L[1:]+[None]:
                if v is not None and v==p+1: p=v;continue
                if dx: X=k+OX+(1 if dx>0 else 0);u0,u1=s+OY,p+1+OY;q=[(X,u0,b),(X,u1,b),(X,u1,a),(X,u0,a)]
                else: Y=k+OY+(1 if dy>0 else 0);u0,u1=s+OX,p+1+OX;q=[(u0,Y,b),(u1,Y,b),(u1,Y,a),(u0,Y,a)]
                if (dx<0) or (dy>0): q=[q[1],q[0],q[3],q[2]] if 0 else q
                bm=quad(*q);bm.normal_update();f=next(iter(bm.faces)) if 0 else list(bm.faces)[0]
                if f.normal.x*dx+f.normal.y*dy>0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
                flat(bm,'mauer')
                if b==0 and (u1-u0)>1:
                    # Sockel und Gesims
                    n=(-dx,-dy);cx=(q[0][0]+q[1][0])/2;cy=(q[0][1]+q[1][1])/2;l=u1-u0;rot=90 if dx else 0
                    T(tr(box(l,.24,.42,.05,1),(cx+n[0]*.07,cy+n[1]*.07,.21),(0,0,rot)),'mauer',(.75,.75,.78));T(tr(box(l,.3,.24,.06,1),(cx+n[0]*.1,cy+n[1]*.1,a-.12),(0,0,rot)),'mauer',(.7,.7,.72))
                s=p=v
def saeule(x,y,h,r=.55,m='mauer',block=True):
    T(tr(box(r*2.6,r*2.6,.35,.06,2),(x,y,.175)),'mauer',(.8,.8,.82));T(tr(lathe([(r*1.25,.35),(r*1.25,.45),(r*1.08,.55),(r*1.14,.65),(r,.78),(r*.94,h*.5),(r,h-1.15),(r*1.12,h-1.05),(r*1.05,h-.95),(r*1.35,h-.55),(r*1.45,h-.45)],20),(x,y,0)),m,(.95,.95,.97));T(tr(box(r*3.1,r*3.1,.45,.07,2),(x,y,h-.23)),'mauer',(.78,.78,.8))
    if block: blk(x,y,r*1.2,r*1.2)
def pilaster(x,y,h,rot):
    T(tr(join(tr(box(.9,.44,.5,.05,1),(0,.2,.25)),tr(box(.66,.34,h-.9,.05,1),(0,.15,h/2)),tr(box(.95,.5,.4,.08,1,1.12),(0,.22,h-.35))),(x,y,0),(0,0,rot)),'mauer',(.85,.85,.88))
def bogen(cx,cy,w,h,tief,rot):
    """Türbogen aus Keilsteinen: Öffnung w breit, h hoch"""
    L=[];r=w/2;k=h-r*.55
    for i in range(11):
        a0=math.pi*i/11;a=a0+math.pi/22;q=1.12 if i==5 else 1.;L.append(tr(box(.52*q,tief,r*.4,.04,1,1.12),(-math.cos(a)*(r+.2)*1.,0,k+math.sin(a)*(r*.55+.24)),(0,math.degrees(a)-90,0)))
    for s in(-1,1):
        for i in range(int(k/.55)): L.append(tr(box(.5 if i%2 else .62,tief*(1.04 if i%2 else 1),.54,.045,1),(s*(r+.12),0,.27+i*.55)))
    T(tr(join(*L),(cx,cy,0),(0,0,rot)),'mauer',(.9,.88,.86))
def rippe(a,b,h,w=.4,d=.55,m='mauer',sag=.0): # Balken unter der Decke
    a,b=V(*a),V(*b);c=(a+b)/2;l=(b-a).length;T(tr(box(l,w,d,.05,1),(c.x,c.y,h-d/2),(0,0,math.degrees(math.atan2(b.y-a.y,b.x-a.x)))),m,(.75,.75,.76) if m=='mauer' else (.42,.28,.18))
def fackel(x,y,n,z=2.5,c=(1.,.52,.2),e=1.):
    """Wandfackel; n = Richtung in den Raum"""
    r=math.degrees(math.atan2(n[1],n[0]))+90
    T(tr(join(tr(box(.16,.05,.34,.02,1),(0,-.03,-.1)),tube([(0,-.04,-.16),(0,-.2,-.2),(0,-.27,-.06)],.018,n=8,res=6),tr(lathe([(.03,-.1),(.06,-.02),(.085,.06),(.078,.06),(.05,-.02)],10),(0,-.27,0))),(x,y,z),(0,0,r)),'metall',(.3,.27,.26));T(tr(tube([(0,-.27,-.12),(0,-.27,.1)],[.028,.036],n=3,res=7),(x,y,z),(0,0,r)),'holz',(.35,.22,.14))
    LIGHT.append(dict(p=[x+n[0]*.27,y+n[1]*.27,z+.22],c=c,e=e,t='fackel'))
def schale(x,y,c=(1.,.5,.18),e=1.6,z=0):
    T(tr(lathe([(.12,0),(.3,.02),(.26,.09),(.09,.16),(.07,.6),(.1,.68),(.3,.8),(.44,1.),(.46,1.05),(.4,1.02),(.2,.86),(0,.84)],16),(x,y,z)),'metall',(.27,.25,.25));T(tr(rough_(sph(.33,1,1,.35,12,7),.09,9,int(x*7+y)),(x,y,z+.98)),'glut',(.3,.2,.15),uvs=2.5);LIGHT.append(dict(p=[x,y,z+1.25],c=c,e=e,t='schale'));blk(x,y,.42,.42)
def kerzen(x,y,z,n=5,s=0):
    r=random.Random(s+int(x*31+y*17));
    for i in range(n):
        a=r.uniform(0,6.28);d=r.uniform(.0,.16);h=r.uniform(.07,.22);px,py=x+math.cos(a)*d,y+math.sin(a)*d;T(tr(lathe([(.03,0),(.026,h*.8),(.022,h),(0,h-.006)],8),(px,py,z)),'stoff',(.85,.75,.55));T(tr(sph(.009,1,1,2.4,6,5),(px,py,z+h+.022)),'licht',(1.,.6,.2),wear=0)
    LIGHT.append(dict(p=[x,y,z+.38],c=(1.,.58,.26),e=.28,t='kerze'))
def geroell(x,y,n,rad,s0=0,m='fels',t=(.55,.52,.5)):
    r=random.Random(s0+int(x*13+y*7))
    for i in range(n):
        a=r.uniform(0,6.28);d=rad*math.sqrt(r.random());s=r.uniform(.12,.42)*(1.2-d/rad*.6);T(tr(stone(s,s*r.uniform(.7,1.2),s*r.uniform(.5,.8),seed=s0+i,n=12,bev=.05,sub=0,rough=.0),(x+math.cos(a)*d,y+math.sin(a)*d,s*.22),(r.uniform(-20,20),r.uniform(-20,20),r.uniform(0,360))),m,t,24)
def knochen(x,y,n=6,s0=0):
    r=random.Random(s0+int(x*11+y*5));random.seed(s0+3);B=(.75,.68,.54);s,j,a,b=skull(2.);T(tr(join(s,a) if a else s,(x,y,.02),(r.uniform(-60,-20),r.uniform(-20,20),r.uniform(0,360)),1.15),'bein',B,60)
    for i in range(n): a=r.uniform(0,6.28);d=r.uniform(.15,.6);T(tr(longbone((0,-.2,0),(0,.2,0),.014,1.7,res=6),(x+math.cos(a)*d,y+math.sin(a)*d,.03),(0,0,r.uniform(0,360))),'bein',B,60)
def fass(x,y,s=1,rot=None):
    q=lambda b:tr(b,(x,y,0),(0,0,x*40),s) if rot is None else tr(tr(b,(0,0,-.5)),(x,y,.36*s),(90,0,rot),s);T(q(lathe([(0,.04),(.29,.04),(.3,.0),(.36,.3),(.38,.5),(.36,.7),(.3,1.),(.29,.96),(0,.96)],16)),'holz',(.55,.34,.2),50);T(q(join(*[lathe([(r,z-.03),(r+.012,z-.03),(r+.012,z+.03),(r,z+.03)],16) for r,z in((.325,.12),(.366,.34),(.366,.66),(.325,.88))])),'metall',(.35,.3,.28));blk(x,y,.38*s,.38*s)
def kiste(x,y,s=.8,rot=0,z=0):
    L=[box(s*.94,s*.94,s*.94)]+[tr(box(s,.09*s,.13*s,.01,1),(0,k*s*.47,h*s*.43)) for k in(-1,1) for h in(-1,1)]+[tr(box(.09*s,s,.13*s,.01,1),(k*s*.47,0,h*s*.43)) for k in(-1,1) for h in(-1,1)]+[tr(box(.12*s,.12*s,s,.01,1),(a*s*.46,b*s*.46,0)) for a in(-1,1) for b in(-1,1)];T(tr(join(*L),(x,y,z+s/2),(0,0,rot)),'holz',(.5,.33,.2));blk(x,y,s*.55,s*.55) if z==0 else None
def banner(x,y,n,z,w,h,t,s):
    from koenig import ragged
    r=math.degrees(math.atan2(n[1],n[0]))+90;T(tr(ragged(w/2,w/2,0,-h,0,0,12,16,s,0,.02,.05,-.4),(x+n[0]*.12,y+n[1]*.12,z),(0,0,r)),'stoff',t,70);T(tr(tube([(-w*.6,0,0),(w*.6,0,0)],.03,n=2,res=8),(x+n[0]*.12,y+n[1]*.12,z),(0,0,r)),'metall',(.6,.42,.2))
    c=tr(prism([(0,-.3),(.12,-.16),(.27,-.2),(.2,0),(.3,.22),(.1,.14),(0,.33),(-.1,.14),(-.3,.22),(-.2,0),(-.27,-.2),(-.12,-.16)],.02),(x+n[0]*.17,y+n[1]*.17,z-h*.4),(0,0,r),w/1.1);T(c,'stoff',(.95,.66,.25))
def ketten(x,y,z,l):
    T(join(*[tr(tube([(math.cos(t)*.035,0,math.sin(t)*.055) for t in np.linspace(0,2*math.pi,9)],.011,n=9,res=5,cap=False,up=(0,1,0)),(x,y,z-i*.088),(0,0,90*(i%2))) for i in range(int(l/.088))]),'metall',(.3,.26,.24),60)
def statue(x,y,rot,s=1.25):
    import figuren;F=figuren.ritter(True);T(tr(box(1.1,1.1,.9,.08,2),(x,y,.45),(0,0,rot)),'mauer',(.8,.8,.82));blk(x,y,.6,.6)
    for p in F.parts:
        if p['m']=='leder' and len(p['bm'].verts)<200: continue
        o=_dec(p['bm'],.24);T(tr(o,(x,y,.9),(0,0,rot),s),'fels',(.62,.6,.6),45)
def _dec(bm,r):
    import kit
    if len(bm.faces)<100: return bm
    o=kit._ob(bm);d=o.modifiers.new('d','DECIMATE');d.ratio=r;bpy.context.view_layer.update();return kit._back(o)
def sarg(x,y,rot=0,offen=False):
    q=lambda b:tr(b,(x,y,0),(0,0,rot));T(q(join(tr(box(1.25,2.5,.2,.05,1),(0,0,.1)),tr(box(1.02,2.25,.66,.04,1,1.06),(0,0,.5)))),'mauer',(.85,.85,.88))
    d=join(tr(box(1.2,2.45,.16,.05,1),(0,0,.0)),tr(tube([(0,.95,.1),(0,.5,.14),(0,-.9,.1)],[(.2,.14),(.27,.16),(.14,.1)],n=12,res=10),(0,0,0)),tr(sph(.14,1,1.15,.9,12,8),(0,.98,.16)),tr(prism([(-.035,-.75),(.035,-.75),(.035,.25),(.16,.25),(.16,.31),(.035,.31),(.035,.5),(-.035,.5),(-.035,.31),(-.16,.31),(-.16,.25),(-.035,.25)],.05,.01),(0,.0,.3),(-90,0,0)))
    T(q(tr(d,(.62,.1,.62),(0,38,9)) if offen else tr(d,(0,0,.93))),'fels',(.7,.68,.68),40);blk(x,y,1.25 if rot==90 else .66,.66 if rot==90 else 1.25)
def regal(x,y,rot,w=2.6,h=3.2,s=0):
    r=random.Random(s+int(x*9+y*3));L=[tr(box(.09,.5,h,.01,1),(k*(w/2-.045),0,h/2)) for k in(-1,1)]+[tr(box(w,.05,h),(0,.22,h/2)),tr(box(w+.14,.6,.14,.03,1),(0,0,h))]+[tr(box(w-.1,.46,.05),(0,0,.1+i*(h-.2)/6)) for i in range(7)];q=lambda b:tr(b,(x,y,0),(0,0,rot));T(q(join(*L)),'holz',(.42,.26,.16))
    C=[(.45,.1,.08),(.12,.2,.34),(.13,.28,.16),(.4,.27,.1),(.24,.12,.28),(.3,.22,.15)];B={}
    for i in range(6):
        px=-w/2+.1
        while px<w/2-.16:
            bw=r.uniform(.035,.085);bh=r.uniform(.26,.42)
            if r.random()<.16: px+=r.uniform(.05,.3);continue
            B.setdefault(r.randrange(6),[]).append(tr(box(bw,.28,bh,.0),(px+bw/2,-.04-r.uniform(0,.05),.125+i*(h-.2)/6+bh/2),(0,r.uniform(-3,3) if r.random()<.8 else 12,0)));px+=bw+.004
    for k,b in B.items(): T(q(join(*b)),'leder',C[k])
    blk(x,y,(w/2+.05) if rot%180==0 else .32,.32 if rot%180==0 else (w/2+.05))
def tisch(x,y,rot=0,w=2.2,d=1.):
    T(tr(join(tr(box(w,d,.1,.02,1),(0,0,.86)),*[tr(box(.13,.13,.82,.02,1),(a*(w/2-.15),b*(d/2-.13),.41)) for a in(-1,1) for b in(-1,1)],tr(box(w-.3,.08,.1,.01,1),(0,0,.25))),(x,y,0),(0,0,rot)),'holz',(.48,.3,.18));blk(x,y,(w/2) if rot%180==0 else d/2,(d/2) if rot%180==0 else w/2)
def bauen():
    random.seed(5);huelle()
    F=(1.,.52,.2);B=(.3,.55,1.);G=(.35,1.,.5);RT=(1.,.3,.12)
    # Türbögen
    for x,y,rot in((0,10,0),(0,14,0),(0,-10,0),(0,-14,0),(-11,0,90),(-15,0,90),(11,0,90),(15,0,90),(-23,9,0),(23,9,0),(-14,20,90),(14,20,90)): bogen(x,y,3.5,4.15,.62,rot)
    # --- Säulenhalle
    for x in(-5.8,5.8):
        for y in(-6,0,6): saeule(x,y,7,.6)
        rippe((x,-10,0),(x,10,0),7)
    for y in(-6,0,6): rippe((-11,y,0),(11,y,0),7);[pilaster(s*11,y,7,90 if s>0 else -90) for s in(-1,1) if y]
    for x,y,n in((-10.95,-4,(1,0)),(-10.95,4,(1,0)),(10.95,-4,(-1,0)),(10.95,4,(-1,0)),(-4,9.95,(0,-1)),(4,9.95,(0,-1)),(-4,-9.95,(0,1)),(4,-9.95,(0,1))): fackel(x,y,n)
    for x in(-7.4,7.4): banner(x,9.95,(0,-1),5.6,1.5,3.1,(.42,.035,.05),int(x));banner(x,-9.95,(0,1),5.6,1.5,3.1,(.42,.035,.05),int(x)+3)
    T(tr(quad((-1.5,-9.6,.012),(1.5,-9.6,.012),(1.5,9.6,.012),(-1.5,9.6,.012)),(0,0,0)),'stoff',(.36,.03,.045));T(join(*[quad((s*1.5-.09,-9.6,.016),(s*1.5+.09,-9.6,.016),(s*1.5+.09,9.6,.016),(s*1.5-.09,9.6,.016)) for s in(-1,1)]),'stoff',(.8,.5,.16))
    schale(-3.3,3.,F,1.5);schale(3.3,-3.,F,1.5);geroell(-9.4,8.6,14,1.1,3);geroell(9.6,-8.8,10,.9,9);knochen(8.8,8.4,7,1);knochen(-9.,-8.3,6,2);fass(9.9,8.9);fass(9.1,9.3,.9);fass(10.1,7.7,1,30);kiste(-10,-8.9,.9,12);kiste(-9.1,-9.3,.7,40);kiste(-10,-9,.6,30,.9)
    for x,y in((-2.6,8),(2.6,-8)): ketten(x,y,7,2.2)
    # --- Thronsaal
    for x in(-9,9):
        for y in(18.5,25,31.5): saeule(x,y,9,.72)
        rippe((x,14,0),(x,36,0),9,.5,.7)
    for y in(18.5,25,31.5): rippe((-14,y,0),(14,y,0),9,.5,.7)
    for i,(w,d) in enumerate(((9,5.4),(7.6,4.3),(6.2,3.2))): T(tr(box(w,d,.2,.03,1),(0,36-d/2,.1+i*.2)),'mauer',(.8,.8,.84))
    blk(0,33.4,4.6,2.8)
    th=[tr(box(1.7,1.4,.55,.06,2),(0,0,.28)),tr(box(1.8,.36,3.,.07,2,.8),(0,.6,1.6)),*[tr(box(.28,1.25,.8,.05,2),(k*.78,0,.85)) for k in(-1,1)],*[tube([(k*.62,.62,2.9),(k*.9,.6,3.5),(k*.72,.5,4.2)],[.14,.1,.004],n=9,res=8) for k in(-1,1)],*[tube([(k*.24,.62,3.),(k*.3,.6,3.6),(k*.2,.55,4.5)],[.12,.085,.004],n=9,res=8) for k in(-1,1)]];T(tr(join(*th),(0,34.6,.6)),'fels',(.36,.33,.37),35);T(tr(box(1.25,.95,.12,.05,2),(0,34.5,1.2)),'stoff',(.42,.03,.06))
    for k in(-1,1): s,j,a,b=skull(1.8);T(tr(join(s,j),(k*.78,33.98,1.72),(0,0,0),1.7),'bein',(.72,.64,.5),60)
    for k in(-1,1): schale(k*4.2,31.6,RT,2.2,0);statue(k*12.3,16.2,k*-0,1.3);statue(k*12.3,33.8,0,1.3);schale(k*5.5,20,F,1.7)
    for x,y,n in((-13.95,26,(1,0)),(13.95,26,(-1,0)),(-6,14.05,(0,1)),(6,14.05,(0,1)),(-7,35.95,(0,-1)),(7,35.95,(0,-1)),(-13.95,31,(1,0)),(13.95,31,(-1,0))): fackel(x,y,n,2.8)
    for x in(-4.2,4.2): banner(x,35.95,(0,-1),7.8,2.,4.6,(.3,.02,.05),int(x)+20)
    for y in(23,28.6): banner(-13.95,y,(1,0),7.4,1.7,4.,(.3,.02,.05),int(y));banner(13.95,y,(-1,0),7.4,1.7,4.,(.3,.02,.05),int(y)+1)
    T(quad((-1.7,14.4,.012),(1.7,14.4,.012),(1.7,30.6,.012),(-1.7,30.6,.012)),'stoff',(.3,.02,.045));T(join(*[quad((s*1.7-.1,14.4,.016),(s*1.7+.1,14.4,.016),(s*1.7+.1,30.6,.016),(s*1.7-.1,30.6,.016)) for s in(-1,1)]),'stoff',(.8,.5,.16));geroell(-12.5,24,12,1.,30);geroell(12.4,22.8,9,.9,40);knochen(-6,34,8,5);knochen(6.8,33.6,8,6)
    # --- Krypta
    for x in(-27.6,-19):
        for y in(-6,-2.2,6): sarg(x,y,0,offen=(x<-20 and y==-2.2) or (x>-20 and y==6))
    for y in(-4.2,4.2): rippe((-31,y,0),(-15,y,0),5,.45,.5);[pilaster(x,y,5,r) for x,r in((-31,-90),(-15,90))]
    for x in(-26,-20.6): rippe((x,-9,0),(x,9,0),5,.45,.5)
    for x,y,n in((-30.95,1.6,(1,0)),(-30.95,-6.6,(1,0)),(-15.05,-6.4,(-1,0)),(-15.05,6.4,(-1,0)),(-23,-8.95,(0,1)),(-27.5,8.95,(0,-1))): fackel(x,y,n,2.3,(.4,1.,.55),.9)
    for x,y in((-29.6,-8),(-16.4,-8.2),(-29.9,7.7),(-25.2,-7.6)): kerzen(x,y,0,7,2)
    for i,(x,y) in enumerate(((-30,4),(-16.2,3.4),(-24.6,-8),(-30,-3.8),(-21.8,-8.2))): knochen(x,y,9,20+i)
    geroell(-30,8.2,10,.8,60);saeule(-23.3,2.6,5,.5)
    # --- Schmiede mit Lava
    la,lb,lc,ld=LAVA;blk((la+lc)/2,0,(lc-la)/2+.3,(ld-lb)/2+.3)
    for i in range(int((ld-lb)/.8)+1):
        y=lb+.2+i*.8
        for x in(la,lc): T(tr(stone(.62,.86,.5,seed=100+i+(50 if x==lc else 0),n=16,bev=.06,sub=0,rough=0),(x,min(y,ld),.12)),'fels',(.5,.45,.43),25)
    for i in range(6):
        for y in(lb,ld): T(tr(stone(.86,.62,.5,seed=160+i+(9 if y==ld else 0),n=16,bev=.06,sub=0,rough=0),(la+.2+i*.74,y,.12)),'fels',(.5,.45,.43),25)
    for q in((la,lb,la,ld),(lc,lb,lc,ld),(la,lb,lc,lb),(la,ld,lc,ld)): flat(quad((q[0],q[1],-1.2),(q[2],q[3],-1.2),(q[2],q[3],0),(q[0],q[1],0)),'grotte',(1.,.8,.7))
    for y in(-4.5,0,4.5): LIGHT.append(dict(p=[28,y,.9],c=(1.,.33,.07),e=2.4,t='lava'))
    for y in(-4.5,4.5): rippe((15,y,0),(31,y,0),6.2,.45,.6);[pilaster(x,y,6.2,r) for x,r in((31,90),(15,-90))]
    # Esse
    T(tr(join(tr(box(3.2,1.7,1.05,.07,2),(0,0,.52)),tr(box(3.4,1.9,.18,.04,1),(0,0,1.1)),*[tr(box(.45,.5,1.5,.05,1),(k*1.3,.55,1.9)) for k in(-1,1)],tr(box(3.2,1.7,1.6,.08,1,.45),(0,.1,3.4)),tr(box(1.3,.75,2.2,.05,1),(0,.1,5.2))),(19.6,7.9,0)),'mauer',(.8,.76,.74));blk(19.6,7.9,1.75,1.);T(tr(rough_(sph(1.,1.25,.6,.22,18,8),.1,4,3),(19.6,7.75,1.2)),'glut',(.3,.2,.15),uvs=1.6);LIGHT.append(dict(p=[19.6,7.3,1.75],c=(1.,.42,.1),e=2.,t='schale'))
    for x,y,n in((15.05,-6.6,(1,0)),(15.05,6.4,(1,0)),(21,-8.95,(0,1)),(25.5,8.95,(0,-1)),(30.95,8,(-1,0)),(30.95,-8,(-1,0))): fackel(x,y,n,2.5)
    tisch(17.6,-8.2,0,2.6,.9);kiste(23.6,-8.2,.9,10);kiste(24.6,-8.3,.7,35);fass(16,-7.2);fass(22.4,-8.3);fass(24,8.2)
    import waffen
    T(tr(join(tr(box(2.6,.12,.14,.02,1),(0,0,1.9)),tr(box(2.6,.12,.14,.02,1),(0,0,1.)),*[tr(box(.14,.16,2.2,.02,1),(k*1.25,0,1.1)) for k in(-1,1)]),(15.35,4.0-.6,0),(0,0,90)),'holz',(.42,.27,.17));blk(15.3,3.4,.25,1.3)
    for i,L in enumerate((waffen.schwert(1),waffen.axt(1),waffen.schwert(1),waffen.axt(2))):
        for bm,m,t,a in L: T(tr(tr(bm,(0,-.14,1.35),(180 if i%2==0 else 0,0,0)),(15.35,2.55+i*.55,.35 if i%2==0 else 0),(0,0,90)),m,t,a)
    for x,y in((18,5),(21.4,5.6),(24.4,-5.6)): ketten(x,y,6.2,2.4)
    geroell(30.4,8.3,8,.5,70);geroell(16,8.2,8,.6,75)
    # --- Bibliothek
    for x in(-9.3,-6.5,-3.7,3.7,6.5,9.3): regal(x,-26.65,180,2.6,3.6,int(x*3))
    for y in(-24.2,-21.4,-18.6): regal(-10.65,y,-90,2.6,3.6,int(y));regal(10.65,y,90,2.6,3.6,int(y)+5)
    for x in(-5,5): regal(x,-20.6,0,3.,2.4,int(x)+40);regal(x,-20.05,180,3.,2.4,int(x)+50);rippe((x,-27,0),(x,-14,0),5.6,.35,.45,'holz')
    for y in(-23.5,-20.5,-17.5): rippe((-11,y,0),(11,y,0),5.6,.35,.45,'holz')
    tisch(0,-24.9,0,2.8,1.1);kerzen(-1.1,-24.9,.91,5,1);kerzen(1.1,-24.7,.91,4,4)
    for i in range(4): T(tr(box(.32,.42,.07,.008,1),(-.2+i*.05,-24.9,.95+i*.072),(0,0,i*23)),'leder',((.4,.1,.08),(.12,.2,.34),(.3,.2,.1),(.2,.1,.3))[i])
    for i,(x,c) in enumerate(((.55,(.2,.9,.4)),(.78,(.7,.2,1.)),(.35,(1.,.3,.15)))): T(tr(lathe([(0,0),(.07,.005),(.085,.06),(.04,.13),(.022,.17),(.022,.22),(.03,.23)],12),(x,-25.15+i*.09,.91)),'licht',tuple(v*.45 for v in c))
    for x,y,n in((-7.5,-14.05,(0,-1)),(7.5,-14.05,(0,-1)),(-10.95,-16.2,(1,0)),(10.95,-16.2,(-1,0)),(0,-26.95,(0,1))): fackel(x,y,n,2.5 if y>-26 else 3.2,(.45,.55,1.),1.1)
    for x,y in((-8,-22.8),(8,-22.8),(-2.6,-26.2),(2.6,-26.2)): kerzen(x,y,0,8,9)
    T(quad((-2.4,-24,.012),(2.4,-24,.012),(2.4,-15,.012),(-2.4,-15,.012)),'stoff',(.1,.09,.28))
    # Gänge
    for x,y,n in((-1.95,12,(1,0)),(1.95,-12,(-1,0)),(-13,1.95,(0,-1)),(13,-1.95,(0,1)),(-24.95,14,(1,0)),(24.95,14,(-1,0)),(-19,21.95,(0,-1)),(19,21.95,(0,-1))): fackel(x,y,n,2.3,e=.9)
    for x,y in((-24.2,20.8),(24.2,20.8)): geroell(x,y,9,.7,80);knochen(x+(1 if x<0 else -1),y,5,30)
def einzeln():
    """bewegliche Teile (nicht mitgebacken)"""
    import waffen;O=[]
    def ob(n,L,ao=.4):
        F=Fig(n);[F.add(bm,m,None,tint=t,ang=a) for bm,m,t,a in L];F.build(ao=ao,samples=24);O.append(F.ob)
    I=(.34,.31,.3);ob('gitter',[(join(*[tube([(x,0,.02),(x,0,.25),(x,0,3.9)],[.004,.045,.045],n=6,res=7) for x in np.linspace(-1.65,1.65,10)],*[tr(box(3.5,.09,.11,.015,1),(0,0,z)) for z in(.7,1.6,2.5,3.4)]),'metall',I,40),(join(*[tr(sph(.045,1,.8,1,7,5),(x,-.05,z)) for x in np.linspace(-1.65,1.65,10) for z in(.7,1.6,2.5,3.4)]),'metall',(.5,.4,.3),50),(tr(join(*skull(1.8)[:2]),(0,-.09,1.98),(0,0,0),1.9),'metall',(.8,.55,.25),60)])
    def deckel(r0): return tr(lathe([(r0,-.72),(r0,.72)],14,1,1,90,270,.05),(0,0,0),(0,90,0))
    dk=[];n=12
    for i in range(n): a0=math.pi*i/n;a1=math.pi*(i+1)/n;am=(a0+a1)/2;dk.append(tr(box(1.4,.115,.045,.008,1),(0,-math.cos(am)*.4,math.sin(am)*.4*.8),(math.degrees(math.pi/2-am),0,0)))
    bd=lambda x,w=.1:tube([(x,-math.cos(a)*.425,math.sin(a)*.425*.8) for a in np.linspace(0,math.pi,15)],[(w*.5,.014)]*15,n=15,res=8,up=(1,0,0)) if 0 else join(*[tr(box(w,.125,.03,.006,1),(x,-math.cos(math.pi*(i+.5)/n)*.428,math.sin(math.pi*(i+.5)/n)*.428*.8),(math.degrees(math.pi/2-math.pi*(i+.5)/n),0,0)) for i in range(n)])
    ob('truhe_deckel',[(tr(join(*dk,*[tr(prism([(math.cos(a)*.4,math.sin(a)*.32) for a in np.linspace(0,math.pi,12)],.05),(k*.69,0,0),(0,0,90)) for k in(-1,1)]),(0,-.42,0)),'holz',(.5,.3,.17),40),(tr(join(bd(-.62),bd(0,.14),bd(.62)),(0,-.42,0)),'metall',(.85,.58,.26),40),(tr(join(tr(box(.24,.06,.26,.015,2),(0,-.44,.0))),(0,-.42,0)),'metall',(.95,.68,.3),40)])
    ob('truhe',[(join(*[tr(box(1.4,.05,.16,.008,1),(0,k*.4,.1+i*.165)) for k in(-1,1) for i in range(4)],*[tr(box(.05,.8,.64,.008,1),(k*.69,0,.35)) for k in(-1,1)],tr(box(1.4,.8,.05),(0,0,.05))),'holz',(.5,.3,.17),40),(join(*[tr(box(w,.05,.68,.01,1),(x,k*.425,.34)) for x,w in((-.62,.1),(0,.14),(.62,.1)) for k in(-1,1)],*[tr(box(1.48,.03,.07,.008,1),(0,k*.43,z)) for z in(.05,.65) for k in(-1,1)],*[tr(box(.03,.88,.07,.008,1),(k*.72,0,z)) for z in(.05,.65) for k in(-1,1)]),'metall',(.85,.58,.26),40),(tr(box(1.25,.7,.04),(0,0,.5)),'licht',(1.,.62,.18),40)])
    A=[(.0,.62),(.6,.6),(.62,.52)];ob('amboss',[(tr(stone(1.,1.,.75,seed=5,n=26,bev=.05,sub=1),(0,0,.34)),'fels',(.55,.5,.5),30),(join(tr(box(.34,.72,.16,.03,2,.8),(0,0,.78)),tr(box(.22,.4,.2,.03,2),(0,0,.92)),tr(box(.36,.8,.18,.025,2),(0,0,1.1)),tube([(0,-.38,1.11),(0,-.56,1.12),(0,-.8,1.17)],[(.16,.08),(.11,.07),.004],n=10,res=12)),'metall',(.42,.42,.46),35),(join(*[tr(prism([(-.012,-.09),(.012,-.09),(.012,.0),(.06,.05),(.05,.07),(.0,.03),(-.05,.07),(-.06,.05),(-.012,.0)],.02),(math.sin(a)*.53,-math.cos(a)*.53,.4),(0,0,math.degrees(a)),1.7) for a in np.linspace(0,2*math.pi,7)[:-1]]),'licht',(1.,.4,.08),40)])
    ob('schrein',[(join(lathe([(0,0),(.62,0),(.62,.16),(.5,.2),(.5,.34),(.34,.42),(.24,.55),(.2,.95),(.24,1.1),(.42,1.22),(.46,1.3),(.4,1.3),(.3,1.24),(0,1.22)],8)),'mauer',(.85,.85,.88),30),(join(*[tube([(math.cos(a)*.42,math.sin(a)*.42,1.26),(math.cos(a)*.5,math.sin(a)*.5,1.5),(math.cos(a)*.3,math.sin(a)*.3,1.8)],[.05,.04,.003],n=9,res=7) for a in np.linspace(.4,.4+2*math.pi,5)[:-1]]),'bein',(.5,.44,.38),50)])
    ob('kristall',[(join(waffen.kristall(.5,.13),*[tr(waffen.kristall(.26,.06),(math.cos(a)*.13,math.sin(a)*.13,-.09),(math.sin(a)*-28,math.cos(a)*28,0)) for a in np.linspace(0,2*math.pi,5)[:-1]]),'licht',(1,1,1),10)])
    return O
def main():
    t0=time.time();q='schnell' in sys.argv;reset();O=einzeln();export(OUT+'/teile.glb',O);reset();bauen()
    for bm,m,t in FLAT: T(bm,m,t,wear=0)
    # alles zu einem Netz, ohne AO-Durchgang (das Licht wird richtig gebacken)
    obs=[]
    for p in W.parts:
        bm=p['bm'];bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);big=p['m'] in('mauer','boden','grotte')
        if not any(p['bm'] is f[0] for f in FLAT): bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.normal_update();uv=bm.loops.layers.uv.new('UV');t=TILE[p['m']]/p['uvs'];sd=0 if big and any(p['bm'] is f[0] for f in FLAT) else random.random()
        for f in bm.faces:
            n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
            for l in f.loops:
                c=l.vert.co;l[uv].uv=((c.y,c.z) if a==0 else (c.x,c.z) if a==1 else (c.x,c.y));l[uv].uv=(l[uv].uv[0]/t+sd,l[uv].uv[1]/t+sd*.7)
        cur=[]
        for v in bm.verts:
            k=0
            for e in v.link_edges: d=e.other_vert(v).co-v.co;k-=v.normal.dot(d)/max(d.length,1e-6)
            cur.append(k/max(1,len(v.link_edges)))
        me=bpy.data.meshes.new('k');bm.to_mesh(me)
        for g in me.polygons: g.use_smooth=True
        me.set_sharp_from_angle(angle=math.radians(p['ang']));c=me.attributes.new('Col','FLOAT_COLOR','POINT')
        for i in range(len(me.vertices)): w=1+max(-.4,min(.45,cur[i]*1.2))*p['wear']*(p['m']!='licht');c.data[i].color=(*(min(1,x*w) for x in p['tint']),1)
        me.materials.append(mat(p['m']));ob=bpy.data.objects.new('k',me);bpy.context.scene.collection.objects.link(ob);obs.append(ob)
    bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();ob=obs[0];ob.name='kerker';me=ob.data
    uq=[];mp=[]
    for m in me.materials:
        if m.name not in uq: uq.append(m.name)
        mp.append(uq.index(m.name))
    ix=[mp[g.material_index] for g in me.polygons];me.materials.clear();[me.materials.append(bpy.data.materials[u]) for u in uq];me.polygons.foreach_set('material_index',ix)
    print('Kerker Dreiecke',sum(len(g.vertices)-2 for g in me.polygons),uq,round(time.time()-t0),'s',flush=True)
    lm=me.uv_layers.new(name='LM');me.uv_layers.active=lm;me.uv_layers['UV'].active_render=True
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0006,margin_method='FRACTION',area_weight=0.);bpy.ops.object.mode_set(mode='OBJECT');print('UV',round(time.time()-t0),flush=True)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background')
    if bg: bg.inputs[1].default_value=0
    sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=4;sc.cycles.glossy_bounces=0;sc.cycles.use_light_tree=True;sc.cycles.sample_clamp_indirect=3
    for l in LIGHT:
        d=bpy.data.lights.new('l','POINT');d.energy=l['e']*(150 if l['t']!='lava' else 210);d.color=l['c'];d.shadow_soft_size=.16 if l['t']!='lava' else .9;o=bpy.data.objects.new('l',d);o.location=l['p'];sc.collection.objects.link(o)
    # Leuchtendes beim Backen aus (die Punktlichter machen das Licht); Flammenschale soll keinen Schatten werfen
    for m in bpy.data.materials:
        b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Strength'].default_value=0
        for l in list(m.node_tree.links):
            if l.to_socket==b.inputs['Emission Strength'] or l.to_socket==b.inputs['Metallic']: m.node_tree.links.remove(l)
        b.inputs['Metallic'].default_value=0
    S=1024 if q else 2048;im=bpy.data.images.new('LM',S,S,float_buffer=True);im.colorspace_settings.name='Non-Color'
    for m in me.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n
    sc.render.bake.target='IMAGE_TEXTURES';sc.render.bake.margin=0;sc.cycles.samples=24 if q else 72
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});print('gebacken',round(time.time()-t0),flush=True)
    A=np.zeros(S*S*4,np.float32);im.pixels.foreach_get(A);A=A.reshape(S,S,4);np.save('/tmp/kz/lm.npy',A.astype(np.float16))
    # nach Räumen zerlegen
    z=np.array([g.center[:2] for g in me.polygons]);zi=np.zeros(len(z),int)
    for i,(x,y) in enumerate(z): zi[i]=0 if abs(x)<=11.6 and abs(y)<=12 else 1 if y>12 and abs(x)<14.6 else 2 if x<0 and y>-12 else 3 if y>-12 else 4
    at=me.attributes.new('zone','INT','FACE');at.data.foreach_set('value',zi);out=[]
    for k,n in enumerate(('halle','thron','krypta','schmiede','biblio')):
        bm=bmesh.new();bm.from_mesh(me);la=bm.faces.layers.int['zone'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[la]!=k],context='FACES');m2=bpy.data.meshes.new(n);bm.to_mesh(m2);bm.free();[m2.materials.append(m) for m in me.materials]
        m2.attributes.remove(m2.attributes['zone']);m2.color_attributes.active_color=m2.color_attributes['Col'];o=bpy.data.objects.new('z_'+n,m2);sc.collection.objects.link(o);out.append(o)
    export(OUT+'/kerker.glb',out)
    # Kollisionsraster 0,5 m
    g=np.zeros((H_*2,W_*2),int);yy,xx=np.mgrid[0:H_*2,0:W_*2];cx=OX+.25+xx*.5;cy=OY+.25+yy*.5;g=(np.repeat(np.repeat(H,2,0),2,1)>0).astype(int)
    for x,y,rx,ry in BLOCK: g[(abs(cx-x)<rx+.1)&(abs(cy-y)<ry+.1)]=0
    json.dump(dict(ox=OX,oy=OY,w=W_*2,h=H_*2,raster=[''.join(map(str,r)) for r in g],raeume={k:list(v) for k,v in R.items()},licht=[dict(p=[round(v,2) for v in l['p']],c=l['c'],e=l['e'],t=l['t']) for l in LIGHT],lava=LAVA,block=[[round(v,2) for v in b] for b in BLOCK]),open(OUT+'/kerker.json','w'),separators=(',',':'));print('fertig',round(time.time()-t0),flush=True)
main()
