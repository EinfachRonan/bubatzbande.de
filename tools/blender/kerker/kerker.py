# Die versunkene Abtei: fünf Räume mit Gängen, Requisiten, gebackenes Licht (Lightmap), dazu Kollisionskarte und Lichtliste für das Spiel.
# Blender: x rechts, y = Norden, z hoch. Im Spiel: x, y = z, z = -y.
import json, sys, time
from stil import *
from kit import _bm
STEIN=(.60,.53,.49);STEIN2=(.33,.26,.31);STEIN3=(.44,.38,.37);MOND=(1.,.80,.50);BLAU=(.46,.60,1.)
R=dict( # x0,y0,x1,y1,Höhe
 halle=(-11,-10,11,10,7.),thron=(-14,14,14,36,9.),krypta=(-31,-9,-15,9,5.),schmiede=(15,-9,31,9,6.2),biblio=(-11,-27,11,-14,5.6),
 gN=(-2,10,2,14,4.4),gW=(-15,-2,-11,2,4.4),gO=(11,-2,15,2,4.4),gS=(-2,-14,2,-10,4.4),gKa=(-25,9,-21,22,4.4),gKb=(-21,18,-14,22,4.4),gSa=(21,9,25,22,4.4),gSb=(14,18,21,22,4.4))
OX,OY,W_,H_=-32,-28,64,65
H=np.zeros((H_,W_));Z=np.full((H_,W_),-1)
for i,(n,(a,b,c,d,h)) in enumerate(R.items()): H[b-OY:d-OY,a-OX:c-OX]=h;Z[b-OY:d-OY,a-OX:c-OX]=i
LAVA=(26,-7,30,7)
BLOCK=[];LIGHT=[];SOLID=[]
def blk(x,y,rx,ry): BLOCK.append((x,y,rx,ry))
HOCH=[]  # Säulen und hohe Möbel: hier darf die Kamera nicht durch
def buch(b,h,t):
    """Buchrücken: nur die Seiten, die man im Regal sieht"""
    bm=box(b,t,h);bm.normal_update();bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.y>.5 or f.normal.z<-.5],context='FACES');return bm
class Welt(Fig):
    def __init__(s): super().__init__('kerker')
W=Welt();T=lambda bm,m,t=(1,1,1),a=35,**k:W.add(bm,m,None,tint=t,ang=a,**k)
def quad(p,q,r,s,nx=1,ny=1):
    P=[V(*v) for v in(p,q,r,s)];vs=[P[0].lerp(P[1],i/nx).lerp(P[3].lerp(P[2],i/nx),j/ny) for j in range(ny+1) for i in range(nx+1)]
    return _bm(vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)])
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
                    T(tr(box(l,.24,.46,.06,2),(cx+n[0]*.07,cy+n[1]*.07,.23),(0,0,rot)),'fels',STEIN2);T(tr(box(l,.16,.09,.03,1),(cx+n[0]*.07,cy+n[1]*.07,.52),(0,0,rot)),'metall',MESSING) if l>3 else 0;T(tr(box(l,.34,.3,.08,2),(cx+n[0]*.1,cy+n[1]*.1,a-.15),(0,0,rot)),'fels',STEIN2)
                s=p=v
def laub(L,m='feder',a=26):
    for i,x in L.g.items(): T(join(*x),m,L.f[i],a)
    L.g={}
def kapitell(x,y,z,r,n=14,h=.5):
    """Blattkranz unter der Decke, wie der Kragen der Figuren"""
    L=Laub([STEIN,CREME,STEIN3],int(x*7+y*3)+99)
    for i in range(2): ring(L,(x,y,z-.24*i),r*(1.32-.2*i),r*(1.32-.2*i),n,h,r*.26,.62,ver=.5*i,runter=(0,0,1),th=.045,seg=3)
    laub(L)
def saeule(x,y,h,r=.55,m='fels',block=True):
    """Bündelpfeiler: Kern mit vier runden Diensten, Messingringe, Blattkapitell"""
    T(tr(box(r*2.5,r*2.5,.34,.08,2),(x,y,.17)),'fels',STEIN2);T(tr(lathe([(r*1.15,.34),(r*1.22,.45),(r*1.05,.58),(r*.8,.7),(r*.76,h-1.2),(r*.95,h-.95)],18),(x,y,0)),m,STEIN3)
    for i in range(4): a=math.pi/4+i*math.pi/2;T(tr(tube([(math.cos(a)*r*.72,math.sin(a)*r*.72,.5),(math.cos(a)*r*.72,math.sin(a)*r*.72,h-1.1)],r*.3,n=2,res=12),(x,y,0)),m,STEIN)
    T(join(*[reif((x,y,z),r*1.02,.06,.04,seg=22) for z in(.78,h*.52,h-1.22)]),'metall',MESSING);kapitell(x,y,h-1.12,r);T(tr(box(r*3.2,r*3.2,.34,.09,2),(x,y,h-.18)),'fels',STEIN2)
    if block: blk(x,y,r*1.2,r*1.2);HOCH.append((x,y,r*1.1,r*1.1))
def pilaster(x,y,h,rot):
    q=lambda b:tr(b,(x,y,0),(0,0,rot));T(q(join(tr(box(.95,.46,.55,.07,2),(0,.2,.27)),tr(box(1.,.52,.32,.08,2),(0,.22,h-.42)))),'fels',STEIN2);T(q(join(*[tube([(k*.2,.2,.5),(k*.2,.2,h-.6)],.14,n=2,res=12) for k in(-1,0,1)])),'fels',STEIN);T(q(join(*[tr(box(.78,.42,.09,.03,1),(0,.17,z)) for z in(.95,h*.55)])),'metall',MESSING)
    L=Laub([STEIN,CREME],int(x+y)+50)
    for i in range(5): u=(i-2)*.17;p=V(x,y,0)+Matrix.Rotation(math.radians(rot),3,'Z')@V(u,.36,h-1.05);d=Matrix.Rotation(math.radians(rot),3,'Z')@V(u*.8,.35,1);L.add(p,d,Matrix.Rotation(math.radians(rot),3,'Z')@V(0,1,-.2),.5,.11,th=.04,seg=3)
    laub(L)
def spitz(w,k,hh,n=9):
    """Punkte eines Spitzbogens: halbe Breite w, Kämpferhöhe k, Scheitel hh (linke Hälfte, von unten nach oben)"""
    return [(-w*math.cos(t*math.pi/2)**.8,k+(hh-k)*math.sin(t*math.pi/2)**1.0*(1-.0*t)) for t in np.linspace(0,1,n)]
def bogen(cx,cy,w,h,tief,rot):
    """Spitzbogen-Tor: Zwickel füllen die Ecken, Messingkante, Blätter außen herum"""
    q=lambda b:tr(b,(cx,cy,0),(0,0,rot));k=2.5;P=spitz(w/2,k,h,10)
    z=[(-2.02,k),(P[0][0],k)]+P[1:]+[(0,4.42),(-2.02,4.42)];Z=prism(z,tief*.8);T(q(Z.copy()),'fels',STEIN3);T(q(tr(Z,sc=(-1,1,1))),'fels',STEIN3)
    for s in(-1,1): T(q(join(tr(box(.42,tief*1.05,.5,.07,2),(s*(w/2+.08),0,.25)),tube([(s*(w/2+.06),0,.4),(s*(w/2+.06),0,k)],(.17,tief*.42),n=2,res=10),tr(box(.46,tief*1.1,.22,.07,2),(s*(w/2+.08),0,k)))),'fels',STEIN)
    R=[(x-.05,z_) for x,z_ in P]+[(-x+.05,z_) for x,z_ in P[::-1][1:]]
    for y in(-1,1): T(q(tube([(x,y*tief*.42,z_) for x,z_ in R],.07,n=len(R),res=8,up=(0,1,0))),'metall',MESSING)
    L=Laub([STEIN,CREME,STEIN3],int(cx*3+cy)+70);M=Matrix.Rotation(math.radians(rot),3,'Z')
    for y in(-1,1):
        for i in range(1,len(R)-1):
            d=V(R[i+1][0]-R[i-1][0],0,R[i+1][1]-R[i-1][1]);o=V(-d.z,0,d.x).normalized();L.add(V(cx,cy,0)+M@V(R[i][0]+o.x*.05,y*tief*.45,R[i][1]+o.z*.05),M@(o+V(0,y*.35,0)),M@V(0,y,0),.34,.09,th=.035,seg=3)
    laub(L);T(q(tr(mond(.2,.1),(0,-tief*.5,h+.42 if h+.6<4.4 else h-.0),(0,-90,0))),'metall',MESSING);T(q(tr(mond(.2,.1),(0,tief*.5,h),(0,-90,0))),'metall',MESSING)
def rippe(a,b,h,w=.4,d=.55,m='fels',sag=.0):
    """Rippe unter dem Sternengewölbe, mit Messingknopf in der Mitte"""
    a,b=V(*a),V(*b);c=(a+b)/2;l=(b-a).length;r=math.degrees(math.atan2(b.y-a.y,b.x-a.x));T(tr(box(l,w*.8,d*.62,.07,2),(c.x,c.y,h-d*.31),(0,0,r)),m,STEIN2 if m=='fels' else BRAUN);T(tr(box(l,w*.34,d*.3,.05,2),(c.x,c.y,h-d*.7),(0,0,r)),m,STEIN if m=='fels' else mix(BRAUN,OCKER,.3))
    T(tr(lathe([(0,-.16),(.1,-.13),(.17,-.03),(.15,.04)],14),(c.x,c.y,h-d*.85)),'metall',MESSING)
def fackel(x,y,n,z=2.5,c=(1.,.58,.26),e=1.):
    """Wandleuchter: Messingsichel hält einen Blütenkelch; n = Richtung in den Raum"""
    r=math.degrees(math.atan2(n[1],n[0]))+90;q=lambda b:tr(b,(x,y,z),(0,0,r))
    T(q(join(tr(box(.17,.06,.42,.025,1),(0,-.03,-.12)),tube([(0,-.05,-.28),(0,-.2,-.32),(0,-.29,-.2),(0,-.27,-.06)],[.02,.028,.026,.03],n=7,res=6),tr(lathe([(.03,-.08),(.07,-.04),(.085,.04),(.07,.05),(.03,-.02)],12),(0,-.27,0)))),'metall',MESSING);T(q(tr(mond(.17,.03,.5),(0,-.275,.06),(0,-90,0))),'metall',MESSING)
    L=Laub([MESSING],3);ring(L,(0,-.27,-.05),.05,.05,6,.17,.045,.6,runter=(0,0,1),seg=3);T(q(join(*L.g[0])),'metall',MESSING,26);LIGHT.append(dict(p=[x+n[0]*.27,y+n[1]*.27,z+.22],c=c,e=e,t='fackel'))
def schale(x,y,c=(1.,.55,.22),e=1.6,z=0):
    T(tr(lathe([(.14,0),(.3,.02),(.26,.1),(.09,.18),(.075,.55),(.12,.62),(.09,.68),(.3,.8),(.44,1.),(.46,1.06),(.4,1.02),(.2,.86),(0,.84)],18),(x,y,z)),'metall',mix(MESSING,BRAUN,.35));L=Laub([MESSING],5);ring(L,(x,y,z+.72),.16,.16,9,.42,.1,.75,runter=(0,0,1),seg=3);T(join(*L.g[0]),'metall',MESSING,26)
    T(tr(sph(.36,1,1,.3,14,7),(x,y,z+.98)),'glut',(.5,.32,.2),uvs=2.);LIGHT.append(dict(p=[x,y,z+1.25],c=c,e=e,t='schale'));blk(x,y,.42,.42)
def kerzen(x,y,z,n=5,s=0):
    r=random.Random(s+int(x*31+y*17))
    for i in range(n):
        a=r.uniform(0,6.28);d=r.uniform(.0,.17);h=r.uniform(.08,.26);px,py=x+math.cos(a)*d,y+math.sin(a)*d;T(tr(lathe([(.034,0),(.03,h*.8),(.026,h),(0,h-.006)],9),(px,py,z)),'feder',CREME,50);T(tr(sph(.011,1,1,2.6,6,5),(px,py,z+h+.028)),'licht',(1.,.62,.26),wear=0)
    LIGHT.append(dict(p=[x,y,z+.38],c=(1.,.62,.32),e=.3,t='kerze'))
def mondfenster(x,y,n,w=1.5,h=3.4,z=1.7,c=MOND,e=1.5):
    """großes Lanzettfenster: Messingmaßwerk, drei Bahnen, Mond im Scheitel; leuchtet in den Raum"""
    r=math.degrees(math.atan2(n[1],n[0]))+90;q=lambda b:tr(b,(x+n[0]*.02,y+n[1]*.02,z),(0,0,r))
    T(q(bogenrohr(w*1.12,h*1.06,(.16,.17),9)),'fels',STEIN);T(q(tr(bogenrohr(w*.99,h*.985,(.05,.09),8,6),(0,-.08,0))),'metall',MESSING);T(q(tr(lanzett(w,h,.03,9),(0,-.02,0))),'licht',tuple(v*.42 for v in c),wear=0);A=[]
    for k in(-1,1): A.append(tube([(k*w*.17,-.06,0),(k*w*.17,-.06,h*.62)],(.028,.05),n=2,res=8))
    for k in(-1,0,1): A.append(tr(bogenrohr(w*.31,h*.62,(.022,.045),4,5),(k*w*.335,-.06,.02)))
    A+=[tube([(-w*.5,-.06,h*f),(w*.5,-.06,h*f)],(.02,.04),n=2,res=6) for f in(.22,.42)];T(q(join(*A)),'metall',MESSING);T(q(tr(mond(w*.17,.07,.45),(0,-.07,h*.76),(0,-90,0))),'metall',MESSING);T(q(tr(box(w*1.45,.42,.18,.05,2),(0,-.12,-.1))),'fels',STEIN2)
    L=Laub([STEIN,CREME],int(x*3+y));M=Matrix.Rotation(math.radians(r),3,'Z')
    for i in range(7): u=(i-3)/3;L.add(V(x,y,z)+M@V(u*w*.62,-.16,-.2),M@V(u*.35,-.18,-1),M@V(0,-1,-.1),.38,.1,th=.035,seg=3)
    laub(L);LIGHT.append(dict(p=[x+n[0]*.75,y+n[1]*.75,z+h*.5],c=c,e=e,t='fenster'))
def wandorgel(x,y,n,w=2.,h=3.4,z=.0,k=7):
    """Pfeifenfeld an der Wand: Holzkasten unten, Pfeifen zur Mitte höher"""
    r=math.degrees(math.atan2(n[1],n[0]))+90;q=lambda b:tr(b,(x,y,z),(0,0,r));T(q(join(tr(box(w,.5,.9,.05,2),(0,-.25,.45)),tr(box(w+.16,.62,.12,.04,2),(0,-.27,.94)))),'holz',BRAUN);T(q(tr(box(w+.12,.58,.14,.04,2),(0,-.26,.07))),'holz',DUNKEL)
    A=[[],[],[]]
    for i in range(k):
        u=(i-(k-1)/2)/((k-1)/2);hh=(h-1.)*(1-.42*abs(u)**1.2)
        for j,b in enumerate(pfeife(w/k*.42,hh)): A[j].append(tr(b,(u*(w*.5-w/k*.5),-.28,1.)))
    T(q(join(*A[0])),'metall',STAHL,40);T(q(join(*A[1])),'metall',MESSING);T(q(join(*A[2])),'licht',tuple(v*.6 for v in LICHT),wear=0)
    for s in(-1,1): a,b=fenster(.3,.55,.06);T(q(tr(a,(s*w*.25,-.51,.2))),'metall',MESSING);T(q(tr(b,(s*w*.25,-.52,.2))),'licht',tuple(v*.5 for v in LICHT),wear=0)
    blk(*((x,y-n[1]*-.3) if n[1] else (x+n[0]*.3,y)),*((w/2,.32) if n[1] else (.32,w/2)))
def geroell(x,y,n,rad,s0=0,m='fels',t=STEIN3):
    """verwehtes Laub, dazu ein paar weiche Steine"""
    r=random.Random(s0+int(x*13+y*7));L=Laub([(.30,.13,.06),(.40,.21,.07),(.20,.075,.085),(.36,.29,.2)],s0+1)
    for i in range(max(3,n//3)):
        a=r.uniform(0,6.28);d=rad*math.sqrt(r.random())*.8;s=r.uniform(.16,.42)*(1.2-d/rad*.6);T(tr(stone(s,s*r.uniform(.7,1.2),s*r.uniform(.5,.8),seed=s0+i,n=12,bev=.1,sub=0,rough=.0),(x+math.cos(a)*d,y+math.sin(a)*d,s*.2),(r.uniform(-20,20),r.uniform(-20,20),r.uniform(0,360))),m,t,30)
    for i in range(n*3): a=r.uniform(0,6.28);d=rad*1.5*math.sqrt(r.random());b=r.uniform(0,6.28);L.add((x+math.cos(a)*d,y+math.sin(a)*d,.025+r.uniform(0,.05)*(1.5-d/rad)),(math.cos(b),math.sin(b),r.uniform(-.02,.28)),(r.uniform(-.3,.3),r.uniform(-.3,.3),1),r.uniform(.16,.3),r.uniform(.045,.08),seg=2)
    laub(L)
def knochen(x,y,n=6,s0=0):
    """zerbrochene Pfeifen und Laub"""
    r=random.Random(s0+int(x*11+y*5));A=[[],[],[]]
    for i in range(max(2,n//3)):
        a=r.uniform(0,6.28);d=r.uniform(.1,.55);R_=r.uniform(.06,.1)
        for j,b in enumerate(pfeife(R_,r.uniform(.6,1.1))): A[j].append(tr(b,(x+math.cos(a)*d,y+math.sin(a)*d,R_*1.05),(90,0,r.uniform(0,360))))
    T(join(*A[0]),'metall',STAHL,40);T(join(*A[1]),'metall',MESSING);T(join(*A[2]),'schale',RUSS);geroell(x,y,max(3,n//2),.5,s0+5)
def fass(x,y,s=1,rot=None):
    """Pauke: stehend oder umgefallen"""
    q=lambda b:tr(b,(x,y,0),(0,0,x*40),s) if rot is None else tr(tr(b,(0,0,-.4)),(x,y,.4*s),(90,0,rot),s);T(q(lathe([(.33,.05),(.39,.25),(.4,.42),(.38,.62),(.35,.76)],22)),'holz',PFLAUME if (int(x*3+y)%2) else NACHT,50);T(q(join(lathe([(0,.78),(.32,.775),(.35,.755)],22),lathe([(.34,.05),(.3,.03),(0,.03)],22))),'feder',CREME,50);T(q(join(reif((0,0,.74),.35,.035,.035,seg=22),reif((0,0,.07),.335,.035,.035,seg=22))),'metall',MESSING)
    p=lambda t,z,o:(math.cos(t)*o,math.sin(t)*o,z);T(q(join(*[tube([p(i/8*6.283,.1,.375),p((i+.5)/8*6.283,.41,.418),p((i+1)/8*6.283,.71,.385)],.012,n=5,res=5) for i in range(8)])),'leder',CREME);blk(x,y,.42*s,.42*s)
def kiste(x,y,s=.8,rot=0,z=0):
    L=[box(s*.94,s*.94,s*.94)]+[tr(box(s,.09*s,.13*s,.02,2),(0,k*s*.47,h*s*.43)) for k in(-1,1) for h in(-1,1)]+[tr(box(.09*s,s,.13*s,.02,2),(k*s*.47,0,h*s*.43)) for k in(-1,1) for h in(-1,1)]+[tr(box(.12*s,.12*s,s,.02,2),(a*s*.46,b*s*.46,0)) for a in(-1,1) for b in(-1,1)];q=lambda b:tr(b,(x,y,z+s/2),(0,0,rot));T(q(join(*L)),'holz',mix(BRAUN,OCKER,.3));T(q(join(*[tr(tr(mond(s*.17,.03),(0,-s*.485,0),(0,-90,0)),(0,0,0),(0,0,90*i)) for i in range(4)])),'metall',MESSING);blk(x,y,s*.55,s*.55) if z==0 else None
def banner(x,y,n,z,w,h,t,s):
    """Stoffbahn mit Saum, Mond und Blattreihe"""
    r=math.degrees(math.atan2(n[1],n[0]))+90;q=lambda b,o=.14:tr(b,(x+n[0]*o,y+n[1]*o,z),(0,0,r));T(q(tr(bahn(w/2,w/2,h,.025,zack=.16,n=10),(0,0,0))),'stoff',t,60);T(q(borte(w/2,w/2,h,.16,d=.035)),'feder',CREME,60);T(q(tr(mond(w*.27,.03,.42),(0,-.03,-h*.38),(0,-90,0)),.185),'metall',MESSING);T(q(join(tube([(-w*.62,0,.03),(w*.62,0,.03)],.035,n=2,res=9),*[tr(sph(.07,u=10,v=7),(k*w*.64,0,.03)) for k in(-1,1)])),'metall',MESSING)
    L=Laub([CREME,MESSING],3)
    for i in range(5): u=(i-2)*w*.17;L.add((u,-.03,-h*.68),(u*.5,-.02,-1),(0,-1,0),h*.13,w*.055,th=.02,k=0,seg=3)
    T(q(join(*L.g[0]),.19),'feder',CREME,26)
def glockenseil(x,y,z,l,r=.3):
    """Glocke am Seil, Oberkante z"""
    T(tube([(x,y,z),(x,y,z-l)],.022,n=2,res=7),'leder',OCKER);T(tr(glocke(r,r*1.5,20),(x,y,z-l-r*1.5)),'metall',MESSING,45);T(join(tr(sph(r*.2,u=10,v=7),(x,y,z-l-r*1.5)),tr(sph(r*.16,u=8,v=6),(x,y,z-l+.02))),'metall',mix(MESSING,BRAUN,.5));T(join(reif((x,y,z-l-r*1.42),r*.98,r*.06,r*.06,seg=20)),'metall',mix(MESSING,BRAUN,.5))
def ketten(x,y,z,l): glockenseil(x,y,z,l,.24)
def kokon(x,y,z,l,h=1.5,c=(1.,.7,.42)):
    """Blattkokon an einem Seidenseil, innen glimmt es"""
    T(tube([(x,y,z),(x,y,z-l)],.03,n=2,res=7),'feder',CREME);o=z-l;T(tr(lathe([(0,0),(.1,-.08),(.3,-h*.4),(.33,-h*.62),(.2,-h*.9),(0,-h)],14),(x,y,o)),'licht',tuple(v*.30 for v in c),60,wear=0);L=Laub([CREME,GREIGE,GRAU],int(x*5+y))
    for i in range(5): t=i/5;ring(L,(x,y,o-.02-h*t*.85),.1+.26*math.sin(math.pi*min(1,t*1.1+.05)),.1+.26*math.sin(math.pi*min(1,t*1.1+.05)),10,h*.42,.165,.1,ver=.5*(i%2),th=.03,seg=3)
    laub(L)
def statue(x,y,rot,s=1.25):
    """steinerner Glockenwächter auf einem Sockel"""
    import helden;F=helden.kampan();T(tr(box(1.15,1.15,.9,.12,3),(x,y,.45),(0,0,rot)),'fels',STEIN2);T(tr(box(1.22,1.22,.08,.03,1),(x,y,.8),(0,0,rot)),'metall',MESSING);blk(x,y,.6,.6)
    for p in F.parts:
        if p['bone'] in('cape1',) and p['m']=='feder': continue
        T(tr(_dec(p['bm'],.16),(x,y,.9),(0,0,rot),s),'fels' if p['m']!='licht' else 'licht',STEIN if p['m']!='licht' else (1.,.55,.25),45)
def _dec(bm,r):
    import kit
    if len(bm.faces)<100: return bm
    o=kit._ob(bm);d=o.modifiers.new('d','DECIMATE');d.ratio=r;bpy.context.view_layer.update();return kit._back(o)
def sarg(x,y,rot=0,offen=False):
    """Steintruhe mit Blattdeckel und Mond"""
    q=lambda b:tr(b,(x,y,0),(0,0,rot));T(q(join(tr(box(1.25,2.5,.2,.07,2),(0,0,.1)),tr(box(1.02,2.25,.66,.07,2,1.06),(0,0,.5)))),'fels',STEIN3)
    for k in(-1,1):
        for i in range(4): a,b=fenster(.2,.36,.05);R_=Matrix.Translation((k*.54,-.75+.5*i,.3))@Matrix.Rotation(math.radians(k*90),4,'Z');a.transform(R_);b.transform(R_);T(q(a),'metall',MESSING);T(q(b),'licht',tuple(v*.3 for v in BLAU),wear=0)
    d=tr(box(1.2,2.45,.16,.06,2),(0,0,0));L=Laub([STEIN,CREME,STEIN3],int(x+y)+9)
    for i in range(6):
        for k in(-1,1): L.add((k*.04,.75-.32*i,.08),(k*1.,-.65,.12),(0,0,1),.5,.13,th=.05,seg=3)
    f=(lambda b:q(tr(b,(.62,.1,.62),(0,38,9)))) if offen else (lambda b:q(tr(b,(0,0,.93))))
    T(f(d),'fels',STEIN2);[T(f(join(*z)),'fels',L.f[i],26) for i,z in L.g.items()];T(f(tr(mond(.22,.08),(0,1.0,.12),(-90,0,90))),'metall',MESSING);blk(x,y,1.25 if rot==90 else .66,.66 if rot==90 else 1.25)
def regal(x,y,rot,w=2.6,h=3.2,s=0):
    """Notenregal mit Spitzgiebel"""
    r=random.Random(s+int(x*9+y*3));L=[tr(box(.11,.5,h,.02,2),(k*(w/2-.05),0,h/2)) for k in(-1,1)]+[tr(box(w,.05,h),(0,.22,h/2)),tr(box(w+.16,.62,.16,.05,2),(0,0,h))]+[tr(box(w-.1,.46,.06,.01,1),(0,0,.1+i*(h-.2)/6)) for i in range(7)];q=lambda b:tr(b,(x,y,0),(0,0,rot));T(q(join(*L)),'holz',BRAUN);T(q(tr(prism([(-w*.36,0),(w*.36,0),(0,.62)],.14,.03,2),(0,-.1,h+.06))),'holz',DUNKEL);T(q(join(tr(mond(.15,.05),(0,-.19,h+.27),(0,-90,0)),*[tr(sph(.07,u=10,v=7),(k*(w/2),-.1,h+.14)) for k in(-1,1)])),'metall',MESSING)
    C=[PFLAUME,NACHT,OCKER,BRAUN,CREME,GRAU];B={}
    for i in range(6):
        px=-w/2+.12
        while px<w/2-.18:
            bw=r.uniform(.05,.11);bh=r.uniform(.26,.42)
            if r.random()<.14: px+=r.uniform(.05,.3);continue
            B.setdefault(r.randrange(6),[]).append(tr(buch(bw,bh,.28),(px+bw/2,-.04-r.uniform(0,.05),.125+i*(h-.2)/6+bh/2),(0,r.uniform(-3,3) if r.random()<.8 else 12,0)));px+=bw+.004
    for k,b in B.items(): T(q(join(*b)),'leder',C[k])
    blk(x,y,(w/2+.05) if rot%180==0 else .32,.32 if rot%180==0 else (w/2+.05));HOCH.append((x,y,(w/2) if rot%180==0 else .28,.28 if rot%180==0 else (w/2)))
def tisch(x,y,rot=0,w=2.2,d=1.):
    T(tr(join(tr(box(w,d,.12,.035,2),(0,0,.86)),*[tr(lathe([(.09,0),(.06,.08),(.09,.3),(.05,.5),(.1,.76),(.07,.82)],12),(a*(w/2-.17),b*(d/2-.15),0)) for a in(-1,1) for b in(-1,1)],tr(box(w-.3,.08,.1,.02,1),(0,0,.25))),(x,y,0),(0,0,rot)),'holz',mix(BRAUN,OCKER,.25));blk(x,y,(w/2) if rot%180==0 else d/2,(d/2) if rot%180==0 else w/2)
def pult(x,y,rot):
    """Notenpult aus Messing mit aufgeschlagenem Blatt"""
    q=lambda b:tr(b,(x,y,0),(0,0,rot));T(q(join(lathe([(.2,0),(.16,.03),(.03,.07),(.022,.6),(.04,.64),(.02,1.1)],14),tr(mond(.2,.03),(0,-.06,1.2),(-20,-90,0)))),'metall',MESSING);T(q(join(*[tr(box(.27,.02,.38,.006,1),(k*.13,-.1,1.32),(-20,0,k*8)) for k in(-1,1)])),'feder',CREME);T(q(join(*[tr(box(.2,.008,.008),(k*.13,-.125+.0*i,1.2+.05*i-.0),(-20,0,k*8)) for k in(-1,1) for i in range(0)] or [tr(box(.5,.05,.03,.008,1),(0,-.06,1.13),(-20,0,0))])),'metall',MESSING)
def cello(x,y,rot,s=1.):
    from gegner import geigenform,_geigenrand
    q=lambda b:tr(tr(b,(0,0,.78),(-10,0,0)),(x,y,0),(0,0,rot),s);T(q(geigenform(1.15,.34,.2)),'holz',mix(BRAUN,OCKER,.4),40);T(q(join(*[tr(tube([(a,0,b) for a,b in _geigenrand(1.15,.34)],.02,n=60,res=6,cap=False,up=(0,1,0)),(0,k*.1,0)) for k in(-1,1)])),'holz',DUNKEL)
    T(q(join(tr(box(.08,.06,1.1,.015,1),(0,-.12,.75)),tr(sph(.07,1,1.1,1,10,8),(0,-.12,1.34)),tr(box(.2,.05,.03),(0,-.13,-.1)))),'schale',AUBERGINE);T(q(join(*[tube([(k*.02,-.15,1.2),(k*.03,-.17,-.1),(k*.02,-.12,-.45)],.004,n=3,res=5) for k in(-1.5,-.5,.5,1.5)])),'metall',STAHL);T(q(join(*[tube([(k*.13,-.105,.1),(k*.1,-.105,.06),(k*.14,-.105,-.02),(k*.11,-.105,-.1),(k*.15,-.105,-.13)],.013,n=13,res=6) for k in(-1,1)])),'licht',tuple(v*.6 for v in LICHT),wear=0);blk(x,y,.35,.35)
def teppich(x0,y0,x1,y1,t=PFLAUME,quer=False):
    T(quad((x0,y0,.012),(x1,y0,.012),(x1,y1,.012),(x0,y1,.012)),'stoff',t);d=.1;T(join(*[quad((a,y0+.12,.016),(a+d,y0+.12,.016),(a+d,y1-.12,.016),(a,y1-.12,.016)) for a in(x0+.12,x1-.12-d)],*[quad((x0+.12,b,.017),(x1-.12,b,.017),(x1-.12,b+d,.017),(x0+.12,b+d,.017)) for b in(y0+.12,y1-.12-d)]),'feder',CREME);n=max(1,int((y1-y0)/2.4));A=[]
    for i in range(n): A.append(tr(mond((x1-x0)*.16,.01),((x0+x1)/2,y0+(i+.5)*(y1-y0)/n,.016),(-90,0,90)))
    T(join(*A),'metall',MESSING)
def grosse_orgel():
    """Hauptorgel an der Stirnwand des Orgelsaals"""
    x,y=0,36.;A=[[],[],[]]
    T(join(tr(box(8.8,1.6,1.5,.08,2),(x,y-.8,1.35)),tr(box(9.1,1.75,.22,.08,2),(x,y-.85,2.15)),tr(box(2.6,.8,1.05,.06,2),(x,y-2.0,1.1))),'holz',BRAUN);T(join(*[tr(box(.5,.9,5.6,.08,2),(k,y-.5,4.2)) for k in(-4.4,-1.75,1.75,4.4)]),'holz',DUNKEL)
    for cx,w,n,h in((0,3.,7,5.9),(-3.08,2.2,6,4.4),(3.08,2.2,6,4.4)):
        for i in range(n):
            u=(i-(n-1)/2)/((n-1)/2);hh=h*(1-.3*abs(u)**1.3)
            for j,b in enumerate(pfeife(w/n*.43,hh)): A[j].append(tr(b,(cx+u*(w/2-w/n/2),y-.95-.25*(1-abs(u)),2.24)))
    T(join(*A[0]),'metall',STAHL,40);T(join(*A[1]),'metall',MESSING);T(join(*A[2]),'licht',tuple(v*.7 for v in LICHT),wear=0)
    T(join(*[tr(prism([(-.32,0),(.32,0),(0,.95)],.5,.05,2),(k,y-.5,7.)) for k in(-4.4,-1.75,1.75,4.4)]),'holz',BRAUN);T(join(tr(mond(.55,.12,.45),(0,y-.9,8.35),(0,-90,0)),*[tr(sph(.12,u=12,v=8),(k,y-.5,8.05)) for k in(-4.4,-1.75,1.75,4.4)]),'metall',MESSING)
    for j in range(3): T(join(*[tr(box(.062,.24,.05,.008,1),(-1.12+.07*i,y-2.36+.16*j,1.6+.12*j)) for i in range(33)]),'bein',CREME);T(join(*[tr(box(.036,.15,.05,.006,1),(-1.085+.07*i,y-2.3+.16*j,1.635+.12*j)) for i in range(32) if i%7 not in(2,6)]),'schale',RUSS)
    T(tr(box(1.3,.5,.12,.04,2),(0,y-3.1,1.05)),'leder',PFLAUME);T(join(*[tr(lathe([(.07,.6),(.05,.7),(.08,.85),(.05,1.)],10),(a*.5,y-3.1+b*.15,0)) for a in(-1,1) for b in(-1,1)]),'holz',DUNKEL)
    L=Laub([MESSING],2)
    for k in(-1,1):
        for i in range(9): L.add((k*(.3+.45*i),y-1.7,2.2),(k*1.,-.25,.55),(0,-1,.2),.5,.12,th=.04,seg=3)
    laub(L,'metall');LIGHT.append(dict(p=[-2.6,y-2.1,3.4],c=(1.,.68,.36),e=1.7,t='fenster'));LIGHT.append(dict(p=[2.6,y-2.1,3.4],c=(1.,.68,.36),e=1.7,t='fenster'))
def bauen():
    random.seed(5);huelle()
    F=(1.,.58,.26);RT=(1.,.40,.18);LI=(.72,.62,1.)
    for x,y,rot in((0,10,0),(0,14,0),(0,-10,0),(0,-14,0),(-11,0,90),(-15,0,90),(11,0,90),(15,0,90),(-23,9,0),(23,9,0),(-14,20,90),(14,20,90)): bogen(x,y,3.4,4.0,.62,rot)
    # --- Kreuzgang (Säulenhalle)
    for x in(-5.8,5.8):
        for y in(-6,0,6): saeule(x,y,7,.6)
        rippe((x,-10,0),(x,10,0),7)
    for y in(-6,0,6): rippe((-11,y,0),(11,y,0),7);[pilaster(s*11,y,7,90 if s>0 else -90) for s in(-1,1) if y]
    for x,n in((-10.98,(1,0)),(10.98,(-1,0))):
        for y in(-3.6,3.6): mondfenster(x,y,n,1.5,3.5,2.)
    for x,y,n in((-3.2,9.95,(0,-1)),(3.2,9.95,(0,-1)),(-3.2,-9.95,(0,1)),(3.2,-9.95,(0,1)),(-10.95,-8.,(1,0)),(10.95,7.8,(-1,0))): fackel(x,y,n)
    for x,t in((-7.6,NACHT),(7.6,PFLAUME)): banner(x,9.95,(0,-1),5.9,1.5,3.2,t,1);banner(x,-9.95,(0,1),5.9,1.5,3.2,PFLAUME if t==NACHT else NACHT,2)
    teppich(-1.5,-9.6,1.5,9.6,PFLAUME);schale(-3.3,3.,F,1.5);schale(3.3,-3.,F,1.5);geroell(-9.4,8.4,12,1.1,3) if 0 else geroell(-8.2,9.1,7,.6,3);geroell(9.6,-7.4,7,.7,9);knochen(8.6,8.6,7,1);fass(9.9,8.9);fass(9.0,9.3,.8);fass(10.1,7.4,1,30);kiste(-10,-8.9,.9,12);kiste(-9.1,-9.3,.7,40);kiste(-10,-9,.6,30,.9)
    for x,y in((-2.6,8),(2.6,-8)): ketten(x,y,7,1.7)
    for x,y in((-8.3,0.),(8.3,0.)): glockenseil(x,y,7,1.3,.42)
    # --- Orgelsaal
    for x in(-9,9):
        for y in(18.5,25,31.5): saeule(x,y,9,.72)
        rippe((x,14,0),(x,36,0),9,.5,.7)
    for y in(18.5,25,31.5): rippe((-14,y,0),(14,y,0),9,.5,.7)
    for i,(w,d) in enumerate(((9.6,5.4),(9.2,4.3),(8.9,3.2))): T(tr(box(w,d,.2,.05,2),(0,36-d/2,.1+i*.2)),'fels',(STEIN2,STEIN3,STEIN2)[i])
    blk(0,33.4,4.8,2.8);HOCH.append((0,35,4.6,1.1));grosse_orgel()
    for k in(-1,1): schale(k*4.2,31.2,RT,1.9,0);statue(k*12.3,16.2,0,1.25);statue(k*12.3,33.8,0,1.25);schale(k*5.5,20,F,1.7)
    for x,n in((-13.98,(1,0)),(13.98,(-1,0))):
        for y in(28.3,): mondfenster(x,y,n,1.9,4.6,2.2,MOND,1.9)
        mondfenster(x,22.9 if 0 else 23.6,n,1.5,4.,2.4,MOND,1.4)
    for x,y,n in((-13.95,31.6,(1,0)),(13.95,31.6,(-1,0)),(-6,14.05,(0,1)),(6,14.05,(0,1)),(-7,35.95,(0,-1)),(7,35.95,(0,-1))): fackel(x,y,n,2.8)
    for x in(-9.4,9.4): banner(x,35.95,(0,-1),7.6,1.8,4.4,NACHT,4)
    teppich(-1.7,14.4,1.7,30.4,NACHT);geroell(-12.3,24.8,8,.8,30);geroell(12.2,22.2,7,.7,40);knochen(-6.6,33.9,8,5);knochen(7.2,33.6,8,6)
    for x in(-5,5): glockenseil(x,22,9,2.,.55);glockenseil(x,28.3,9,2.6,.4)
    # --- Kokongarten (Krypta)
    for x in(-27.6,-19):
        for y in(-6,-2.2,6): sarg(x,y,0,offen=(x<-20 and y==-2.2) or (x>-20 and y==6))
    for y in(-4.2,4.2): rippe((-31,y,0),(-15,y,0),5,.45,.5);[pilaster(x,y,5,r) for x,r in((-31,-90),(-15,90))]
    for x in(-26,-20.6): rippe((x,-9,0),(x,9,0),5,.45,.5)
    for x,y,n in((-30.95,1.9,(1,0)),(-30.95,-6.6,(1,0)),(-15.05,-6.4,(-1,0)),(-15.05,6.4,(-1,0))): fackel(x,y,n,2.3,F,.8)
    mondfenster(-23.3,-8.98,(0,1),1.7,2.7,1.2,LI,1.5);mondfenster(-28.6,8.98,(0,-1),1.3,2.6,1.3,LI,1.2);mondfenster(-17.6,8.98,(0,-1),1.3,2.6,1.3,LI,1.2)
    for i,(x,y,l,h) in enumerate(((-29.4,-3.4,1.,1.2),(-25.4,-5.2,.7,1.1),(-24.6,5.6,.6,1.3),(-21.6,-3.4,.8,1.),(-16.6,.2+3,.7,1.2),(-29.6,5.4,.9,1.4),(-20.8,7.4,.5,1.1),(-17.2,-7.8,.6,1.3))): kokon(x,y,5,l,h,(1.,.7,.42) if i%2 else (.8,.68,1.));
    for x,y in((-24.6,5.6),(-25.4,-5.2),(-29.6,5.4)): LIGHT.append(dict(p=[x,y,2.6],c=(1.,.66,.4),e=.55,t='fenster'))
    for x,y in((-29.6,-8),(-16.4,-8.2),(-29.9,7.7),(-25.2,-7.6)): kerzen(x,y,0,7,2)
    for i,(x,y) in enumerate(((-30,4),(-16.2,3.4),(-30,-4.6),(-21.4,-7.6))): geroell(x,y,7,.7,20+i)
    saeule(-23.3,2.6,5,.5)
    # --- Glockengießerei
    la,lb,lc,ld=LAVA;blk((la+lc)/2,0,(lc-la)/2+.3,(ld-lb)/2+.3)
    for y in(lb-.12,ld+.12): T(tr(box(lc-la+.9,.5,.42,.09,2),((la+lc)/2,y,.12)),'fels',STEIN2);T(tr(box(lc-la+.6,.12,.06,.02,1),((la+lc)/2,y,.35)),'metall',MESSING)
    for x in(la-.12,lc+.12): T(tr(box(.5,ld-lb+.5,.42,.09,2),(x,0,.12)),'fels',STEIN2);T(tr(box(.12,ld-lb+.3,.06,.02,1),(x,0,.35)),'metall',MESSING)
    for q in((la,lb,la,ld),(lc,lb,lc,ld),(la,lb,lc,lb),(la,ld,lc,ld)): flat(quad((q[0],q[1],-1.2),(q[2],q[3],-1.2),(q[2],q[3],0),(q[0],q[1],0)),'fels',STEIN2)
    for y in(-4.5,0,4.5): LIGHT.append(dict(p=[28,y,.9],c=(1.,.42,.12),e=2.2,t='lava'))
    for y in(-4.5,4.5): rippe((15,y,0),(31,y,0),6.2,.45,.6);[pilaster(x,y,6.2,r) for x,r in((31,90),(15,-90))]
    glockenseil(28,-2.6,6.2,.6,1.05);glockenseil(28,2.8,6.2,1.1,.8)
    T(tr(join(tr(box(3.2,1.7,1.05,.1,2),(0,0,.52)),tr(box(3.4,1.9,.18,.06,2),(0,0,1.1)),*[tr(box(.45,.5,1.5,.08,2),(k*1.3,.55,1.9)) for k in(-1,1)],tr(box(3.2,1.7,1.6,.12,2,.45),(0,.1,3.4)),tr(box(1.3,.75,2.2,.08,2),(0,.1,5.2))),(19.6,7.9,0)),'fels',STEIN3);T(tr(join(tr(box(3.3,1.8,.14,.04,1),(0,.05,2.62)),tr(mond(.34,.1,.45),(0,-.62,3.3),(-20,-90,0))),(19.6,7.9,0)),'metall',MESSING);blk(19.6,7.9,1.75,1.);HOCH.append((19.6,7.9,1.7,1.));T(tr(sph(1.,1.25,.6,.2,18,8),(19.6,7.75,1.2)),'glut',(.5,.32,.2),uvs=1.6);LIGHT.append(dict(p=[19.6,7.3,1.75],c=(1.,.48,.16),e=2.,t='schale'))
    for x,y,r in((16.3,-3.6,.62),(17.7,-4.4,.42)): T(tr(glocke(r,r*1.5,26),(x,y,.04)),'metall',MESSING,45);T(join(*[reif((x,y,.04+r*1.5*f),r*g,r*.04,r*.05,seg=26) for f,g in((.06,.98),(.3,.71))]),'metall',mix(MESSING,BRAUN,.5));blk(x,y,r,r)
    for x,y,n in((15.05,-6.6,(1,0)),(15.05,6.4,(1,0)),(21,-8.95,(0,1)),(30.95,8,(-1,0)),(30.95,-8,(-1,0))): fackel(x,y,n,2.5)
    mondfenster(26.6,8.98,(0,-1),1.5,3.,1.8,MOND,1.2);mondfenster(27.5,-8.98,(0,1),1.5,3.,1.8,MOND,1.2)
    tisch(17.6,-8.2,0,2.6,.9);kiste(23.6,-8.2,.9,10);kiste(24.6,-8.3,.7,35);fass(16,-7.2) if 0 else None;fass(22.4,-8.3);fass(24,8.2)
    import waffen
    T(tr(join(tr(box(2.6,.12,.14,.03,2),(0,0,1.9)),tr(box(2.6,.12,.14,.03,2),(0,0,1.)),*[tr(box(.14,.16,2.2,.03,2),(k*1.25,0,1.1)) for k in(-1,1)]),(15.35,4.0-.6,0),(0,0,90)),'holz',BRAUN);blk(15.3,3.4,.25,1.3)
    for i,L in enumerate((waffen.stimmgabel(1),waffen.hammer(1),waffen.stimmgabel(3),waffen.hammer(2))):
        for bm,m,t,a in L: T(tr(tr(bm,(0,-.18,1.15),(0,0,0)),(15.35,2.5+i*.6,.0),(0,0,90)),m,t,a)
    geroell(30.4,8.3,6,.5,70);geroell(16,8.2,6,.6,75)
    # --- Notenarchiv
    for x in(-9.3,-6.5,-3.7,3.7,6.5,9.3): regal(x,-26.65,180,2.6,3.6,int(x*3))
    for y in(-24.2,-21.4,-18.6): regal(-10.65,y,-90,2.6,3.6,int(y));regal(10.65,y,90,2.6,3.6,int(y)+5)
    for x in(-5,5): regal(x,-20.6,0,3.,2.4,int(x)+40);regal(x,-20.05,180,3.,2.4,int(x)+50);rippe((x,-27,0),(x,-14,0),5.6,.35,.45,'holz')
    for y in(-23.5,-20.5,-17.5): rippe((-11,y,0),(11,y,0),5.6,.35,.45,'holz')
    tisch(0,-24.9,0,2.8,1.1);kerzen(-1.1,-24.9,.92,5,1);kerzen(1.1,-24.7,.92,4,4);mondfenster(0,-26.98,(0,1),1.9,3.3,1.5,MOND,1.6)
    for i in range(4): T(tr(box(.32,.42,.07,.012,1),(-.2+i*.05,-24.9,.96+i*.072),(0,0,i*23)),'leder',(PFLAUME,NACHT,OCKER,BRAUN)[i])
    pult(-1.6,-22.9,150);pult(1.7,-22.8,-150);cello(-8.6,-15.2,-160,1.);cello(-7.5,-15.0,165,.8)
    for x,y,n in((-5.5,-14.05,(0,-1)),(5.5,-14.05,(0,-1)),(-10.95,-16.2,(1,0)),(10.95,-16.2,(-1,0))): fackel(x,y,n,2.5,F,1.)
    for x,y in((-8,-22.8),(8,-22.8),(-2.6,-26.2),(2.6,-26.2)): kerzen(x,y,0,8,9)
    teppich(-2.4,-24,2.4,-15,NACHT)
    # Gänge
    for x,y,n in((-1.95,12,(1,0)),(1.95,-12,(-1,0)),(-13,1.95,(0,-1)),(13,-1.95,(0,1)),(-24.95,14,(1,0)),(24.95,14,(-1,0)),(-19,21.95,(0,-1)),(19,21.95,(0,-1))): fackel(x,y,n,2.3,e=.9)
    for x,y in((-24.2,20.8),(24.2,20.8)): geroell(x,y,7,.7,80);knochen(x+(1 if x<0 else -1),y,5,30)
def kristall(l,r):
    p=[(math.cos(i/6*6.283)*r,math.sin(i/6*6.283)*r) for i in range(6)];return _bm([(x*.62,y*.62,-l*.3) for x,y in p]+[(x,y,l*.12) for x,y in p]+[(0,0,l*.62),(0,0,-l*.42)],[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12) for i in range(6)]+[((i+1)%6,i,13) for i in range(6)])
def einzeln():
    """bewegliche Teile (nicht mitgebacken)"""
    O=[]
    def ob(n,L,ao=.4):
        F=Fig(n);[F.add(bm,m,None,tint=t,ang=a) for bm,m,t,a in L];F.build(ao=ao,samples=24,lo=.4);O.append(F.ob)
    # Tor: Orgelpfeifen als Gitterstäbe, Mond in der Mitte
    A=[[],[],[]]
    for i,x in enumerate(np.linspace(-1.55,1.55,9)):
        for j,b in enumerate(pfeife(.115,3.75-.13*abs(i-4))): A[j].append(tr(b,(x,0,.06)))
    M=join(tr(mond(.62,.12,.42),(0,-.19,2.35),(0,-90,0)),*[tr(box(3.5,.1,.13,.03,2),(0,-.12,z)) for z in(1.45,3.2)],tr(box(3.5,.3,.12,.03,2),(0,0,.06)));ob('gitter',[(join(*A[0]),'metall',STAHL,40),(join(*A[1],M),'metall',MESSING,40),(join(*A[2]),'licht',tuple(v*.6 for v in LICHT),30)])
    # Truhe: Instrumentenkoffer mit Blattbeschlag
    n=12;q=lambda b:tr(b,(0,-.42,0));D_=[tr(box(1.4,.115,.05,.012,1),(0,-math.cos(math.pi*(i+.5)/n)*.4,math.sin(math.pi*(i+.5)/n)*.32),(math.degrees(math.pi/2-math.pi*(i+.5)/n),0,0)) for i in range(n)]
    bd=lambda x,w=.1:join(*[tr(box(w,.125,.035,.01,1),(x,-math.cos(math.pi*(i+.5)/n)*.43,math.sin(math.pi*(i+.5)/n)*.43*.8),(math.degrees(math.pi/2-math.pi*(i+.5)/n),0,0)) for i in range(n)])
    L=Laub([MESSING],3)
    for k in(-1,1):
        for i in range(4): L.add((k*(.12+.0*i),-.05-.0*i-.09*i+.22,.345-.02*i),(k*1,-.55,.05),(0,-.2,1),.3,.07,th=.025,seg=3)
    ob('truhe_deckel',[(q(join(*D_,*[tr(prism([(math.cos(a)*.4,math.sin(a)*.32) for a in np.linspace(0,math.pi,12)],.05),(k*.69,0,0),(0,0,90)) for k in(-1,1)])),'holz',PFLAUME,40),(q(join(bd(-.62),bd(.62),*L.g[0])),'metall',MESSING,35),(q(join(tr(mond(.14,.05,.45),(0,-.45,.02),(0,-90,0)),tr(box(.1,.05,.12,.02,2),(0,-.44,-.02)))),'metall',MESSING,35)])
    W_=[];X_=[]
    for x in(-.36,0,.36): a,b=fenster(.16,.34,.04);W_.append(tr(a,(x,-.43,.13)));X_.append(tr(b,(x,-.436,.13)))
    ob('truhe',[(join(*[tr(box(1.4,.05,.16,.012,1),(0,k*.4,.1+i*.165)) for k in(-1,1) for i in range(4)],*[tr(box(.05,.8,.64,.012,1),(k*.69,0,.35)) for k in(-1,1)],tr(box(1.4,.8,.05),(0,0,.05))),'holz',PFLAUME,40),(join(*W_,*[tr(box(w,.05,.68,.015,2),(x,k*.425,.34)) for x,w in((-.64,.12),(.64,.12)) for k in(-1,1)],*[tr(box(1.48,.04,.08,.015,2),(0,k*.43,z)) for z in(.05,.65) for k in(-1,1)],*[tr(box(.04,.88,.08,.015,2),(k*.72,0,z)) for z in(.05,.65) for k in(-1,1)],*[tr(sph(.07,u=10,v=7),(a*.66,b*.38,.03)) for a in(-1,1) for b in(-1,1)]),'metall',MESSING,40),(join(*X_),'licht',LICHT,40),(tr(box(1.25,.7,.04),(0,0,.5)),'licht',(1.,.62,.18),40)])
    # Amboss auf umgedrehter Glocke
    ob('amboss',[(tr(glocke(.5,.72,26),(0,0,0)),'metall',mix(MESSING,BRAUN,.35),45),(join(reif((0,0,.05),.49,.03,.03,seg=26),reif((0,0,.24),.36,.02,.02,seg=26),reif((0,0,.5),.31,.02,.02,seg=26)),'metall',MESSING,40),(join(tr(box(.34,.6,.14,.04,2,.8),(0,0,.74)),tr(box(.2,.36,.2,.04,2),(0,0,.88)),tr(box(.36,.78,.17,.035,2),(0,0,1.05)),tube([(0,-.36,1.06),(0,-.56,1.08),(0,-.8,1.15)],[(.16,.08),(.11,.07),.004],n=10,res=12)),'metall',(.36,.37,.42),35),(join(*[tr(fenster(.075,.16,.02)[1],(math.sin(a)*.345,-math.cos(a)*.345,.3),(14,0,math.degrees(a))) for a in np.linspace(0,2*math.pi,7)[:-1]]),'licht',(1.,.5,.16),40)])
    # einzelne Pfeife für Cantors Pfeifengasse
    p_=pfeife(.2,2.4);ob('pfeife',[(p_[0],'metall',STAHL,40),(p_[1],'metall',MESSING,35),(p_[2],'licht',LICHT,30)])
    # Schrein: Säule mit Blütenkelch, darin eine Mondsichel
    L=Laub([CREME,GREIGE],6);ring(L,(0,0,.98),.2,.2,11,.44,.11,.55,runter=(0,0,1),th=.03);ring(L,(0,0,.92),.17,.17,11,.4,.11,.85,ver=.5,runter=(0,0,1),th=.03)
    ob('schrein',[(join(lathe([(0,0),(.6,0),(.6,.14),(.48,.2),(.46,.32),(.3,.42)],8),lathe([(.2,.4),(.17,.5),(.16,.85),(.24,1.0),(0,1.0)],14)),'fels',STEIN3,35),(join(*[tube([(math.cos(a)*.18,math.sin(a)*.18,.42),(math.cos(a)*.16,math.sin(a)*.16,.95)],.05,n=2,res=8) for a in np.linspace(0,2*math.pi,7)[:-1]]),'fels',STEIN,50),(join(reif((0,0,.17),.56,.03,.03,seg=8),reif((0,0,.68),.2,.03,.02,seg=18),tr(mond(.24,.05,.45),(0,0,1.52),(0,-90,0)),tube([(0,0,1.0),(0,0,1.3)],.025,n=2,res=8)),'metall',MESSING,40)]+[(join(*x),'feder',L.f[i],26) for i,x in L.g.items()])
    L=Laub([MESSING],7);ring(L,(0,0,-.2),.05,.05,6,.2,.05,.6,runter=(0,0,1),seg=3);ob('kristall',[(kristall(.5,.13),'licht',(1,1,1),10),(join(*L.g[0]),'metall',MESSING,26)])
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
        d=bpy.data.lights.new('l','POINT');d.energy=l['e']*(150 if l['t']!='lava' else 210);gr=l['t']=='fenster';d.color=l['c'];d.shadow_soft_size=.5 if gr else .16 if l['t']!='lava' else .9;o=bpy.data.objects.new('l',d);o.location=l['p'];sc.collection.objects.link(o)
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
    json.dump(dict(ox=OX,oy=OY,w=W_*2,h=H_*2,raster=[''.join(map(str,r)) for r in g],raeume={k:list(v) for k,v in R.items()},licht=[dict(p=[round(v,2) for v in l['p']],c=l['c'],e=l['e'],t=l['t']) for l in LIGHT],lava=LAVA,hoch=[[round(v,2) for v in b] for b in HOCH]),open(OUT+'/kerker.json','w'),separators=(',',':'));print('fertig',round(time.time()-t0),flush=True)
main()
