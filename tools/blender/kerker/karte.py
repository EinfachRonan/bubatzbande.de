# KERKERZEIT – die Oberwelt als Karte: Höhen, Wege, Fluss, Untergrund, Kollision und wo was steht. Nur numpy, kein Blender.
# Aufruf: python3 karte.py <ausgabe-ordner>  -> welt.json (Spiel), bau.json (für licht.py), boden-*.webp
# Achsen wie in Blender: x = Osten, y = Norden (im Spiel z = -y). Die Karte geht von -160 bis 160.
import numpy as np, json, sys, base64, math, random, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates, distance_transform_edt as edt
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/kz/welt';os.makedirs(OUT,exist_ok=True)
G=160;N=G*4;R=random.Random(11)                       # Raster .5 m
def rausch(n,zelle,seed,okt=4):
    r=np.random.default_rng(seed);z=np.zeros((n,n));a=1.;s=0.
    for o in range(okt):
        k=max(3,int(2*G/zelle*2**o)+3);g=r.random((k,k));y,x=np.mgrid[0:n,0:n]/n*(k-3)+1;z+=a*map_coordinates(g,[y,x],order=3,mode='nearest');s+=a;a*=.5
    return z/s*2-1
xs=(np.arange(N)+.5)/2-G;X,Y=np.meshgrid(xs,xs)           # Zeile = y
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def kurve(P,n=24):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(len(P)-1):
        a,b,c,d=Q[i:i+4]
        for f in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o+[P[-1]])
def abstand(K):
    m=np.ones((N,N),bool)
    for a,b in zip(K[:-1],K[1:]):
        n=int(np.hypot(*(b-a))*3)+2
        for t in np.linspace(0,1,n):
            p=a+(b-a)*t;i=int((p[0]+G)*2);j=int((p[1]+G)*2)
            if 0<=i<N and 0<=j<N: m[j,i]=0
    return edt(m)/2
# ---------------- Gebiete ----------------
ZONEN=dict(dorf=(0,-10,27),felder=(12,-92,1),kraehen=(112,-110,1),pilz=(-106,-96,1),wald=(-104,8,1),nyx=(-112,110,1),ruinen=(4,110,1),moor=(108,0,1),klippen=(112,110,1))
ZN=list(ZONEN);wx=rausch(N,62,1,4)*46;wy=rausch(N,62,2,4)*46
d=np.stack([np.hypot(X+wx-a,Y+wy-b)-(0 if k!='dorf' else -2) for k,(a,b,_) in ZONEN.items()]);d[0]=np.hypot(X-0,Y+10)+18
zone=d.argmin(0)
W=np.exp(-(d-d.min(0))/7.);W/=W.sum(0);w={k:W[i] for i,k in enumerate(ZN)}
# ---------------- Wege und Fluss ----------------
WEGE=[[(0,-24),(0,-10),(1,16),(9,40),(6,72),(4,96)],[(0,-10),(26,-9),(56,-2),(84,4),(104,-2)],[(0,-24),(3,-48),(12,-76),(14,-104)],[(0,-10),(-26,-6),(-40,0),(-66,6),(-96,8)],[(9,44),(38,62),(70,82),(94,96),(108,104)],[(11,-74),(44,-84),(76,-98),(100,-108)],[(-80,8),(-92,40),(-96,76),(-108,98)],[(6,-60),(-20,-72),(-46,-78),(-76,-88),(-98,-94)]]
WK=[kurve(p) for p in WEGE];wegd=np.min([abstand(k) for k in WK],0)+rausch(N,7,5,2)*.5
FL=kurve([(-62,170),(-52,118),(-38,72),(-44,30),(-38,0),(-46,-36),(-44,-78),(-62,-118),(-58,-170)]);fld=abstand(FL)+rausch(N,18,6,2)*1.1
BR=[((-38.6,.2),6),((-44.6,-77.6),4)]                     # Brücken: Ort, Richtung in Grad
platz=lambda x,y,r,b=6:ss(r+b,r,np.hypot(X-x,Y-y))
# ---------------- Höhe ----------------
f1=rausch(N,60,21,4);f2=rausch(N,18,22,3);h=np.full((N,N),1.7)
h+=w['felder']*(1.2+f1*2.2+f2*.5)+w['pilz']*(1.6+f1*3+f2*1.1)+w['wald']*(2.2+f1*4+f2*1.2)+w['nyx']*(3.5+f1*4+f2*1.)+w['ruinen']*(5.2+f1*2+f2*.5)+w['moor']*(-1.0+f1*.5+f2*1.5)+w['dorf']*(.2+f2*.1)
kl=(f1*.5+.5)*13+f2*2.2;st=4.2;kl=np.floor(kl/st)*st+ss(.55,1.,kl/st%1)*st;h+=w['klippen']*(5+kl)
h+=w['kraehen']*(2.5+f2*.8)+11*np.exp(-((X-112)**2+(Y+112)**2)/(2*17**2))
rnd=np.maximum(np.abs(X),np.abs(Y))+rausch(N,26,23,3)*7;berg=ss(138,156,rnd);h+=berg*(17+f1*9+f2*5)
plaetze=[(0,-10,25,1.9),(4,112,19,None),(112,110,15,None),(-112,112,15,None),(112,-112,9,None),(14,-108,8,None),(-104,-96,9,None),(-104,10,9,None),(106,0,8,1.3),(9,42,5,None)]
for x,y,r,z in plaetze:
    m=platz(x,y,r,9);z=z if z is not None else float((h*m).sum()/m.sum());h=h*(1-m)+z*m
wm=ss(5.5,1.4,wegd);h=h*(1-wm)+gf(h,9)*wm
ufer=ss(17,4.5,fld);h=h*(1-ufer)+(1.1+.25*f2)*ufer;bett=ss(4.0,1.6,fld);h=h*(1-bett)+(-1.5)*bett
damm=ss(5.,2.4,wegd)*(1-ss(8,5,fld));h=np.maximum(h,.75*damm+h.min()*(1-damm));h=gf(h,1.1);WASSER=0.;gy,gx=np.gradient(h,.5);steil=np.hypot(gx,gy)
# ---------------- Dinge ----------------
SOL=dict(eiche=.42,fichte=.36,totbaum=.34,riesenpilz=.42,busch=0,farn=0,schilf=0,pilze=0,blumen=0,fels_a=.95,fels_b=.62,nadel=1.15,kristall=.55,grab=.34,saeule=.5,heu=.72,wegweiser=.16,laterne=.16,feuer=.55,brunnen=1.15,zelt=1.5,kraehenbaum=.95,fass=.36,kiste=.38,kuerbis=.24,vogelscheuche=.2)
KAST=dict(haus_a=(3.3,2.7),haus_b=(2.7,2.4),schmiede=(3.2,2.4),turm=(2.05,2.05),stand=(1.35,.7),wagen=(1.35,.75),mauerrest=(1.7,.4),zaun=(1.25,.12),thronruine=(3.6,1.1),bogen=None,mondtor=None,netzbaum=None)
POST=dict(bogen=[(-1.75,0,.55),(1.75,0,.55)],mondtor=[(-1.9,0,.6),(1.9,0,.6)],netzbaum=[(-2.6,0,.45),(2.6,.0,.45)])
D={};blk=np.zeros((N,N),bool);wand=np.zeros((N,N),bool);frei=np.zeros((N,N),bool);belegt=[]
idx=lambda x,y:(min(N-1,max(0,int((y+G)*2))),min(N-1,max(0,int((x+G)*2))))
def runde(x,y,r,ziel=blk):
    if r<=0: return
    a,b=idx(x-r-1,y-r-1),idx(x+r+1,y+r+1);s=(slice(a[0],b[0]+1),slice(a[1],b[1]+1));m=np.hypot(X[s]-x,Y[s]-y)<r+.12;ziel[s]|=m
def setz(n,x,y,rot=0.,s=1.,hoch=0.):
    """rot in Grad gegen den Uhrzeigersinn, 0 = Vorderseite nach Süden"""
    D.setdefault(n,[]).append([round(x,2),round(y,2),round(rot%360),round(s,2)]+([round(hoch,2)] if hoch else []));c,q=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    if n in SOL: runde(x,y,SOL[n]*s)
    elif n in POST:
        for px,py,pr in POST[n]: runde(x+(px*c-py*q)*s,y+(px*q+py*c)*s,pr*s);runde(x+(px*c-py*q)*s,y+(px*q+py*c)*s,pr*s,wand)
    elif KAST.get(n):
        a,b=KAST[n];r=math.hypot(a,b)*s+1;i,j=idx(x-r,y-r),idx(x+r,y+r);S=(slice(i[0],j[0]+1),slice(i[1],j[1]+1));dx,dy=X[S]-x,Y[S]-y;m=(np.abs(dx*c+dy*q)<a*s+.1)&(np.abs(-dx*q+dy*c)<b*s+.1);blk[S]|=m
        if n not in('zaun','stand','wagen','mauerrest'): wand[S]|=m
    belegt.append((x,y,max(SOL.get(n,1.5)*s,.3)+(1.2 if n in KAST else 0)))
# Dorf Eichenfurt: Häuser rund um den Platz, Front zur Mitte
def zurmitte(x,y,cx=0,cy=-10): return math.degrees(math.atan2(cx-x,-(cy-y)))
for n,x,y in (('haus_a',-14,1.5),('haus_b',-19,-13),('haus_a',-14.5,-25),('haus_b',12.5,-27),('haus_a',20,-20),('haus_b',10.5,7)): setz(n,x,y,zurmitte(x,y))
setz('schmiede',17.5,1.,zurmitte(17.5,1.));setz('turm',-5.5,9.5,zurmitte(-5.5,9.5)+8);setz('brunnen',0,-10,20)
for x,y,r in ((-7,-3.5,40),(7.4,-16.5,215),(-8.,-17.,140)): setz('stand',x,y,r)
setz('wagen',9.5,-2.2,65);setz('wagen',-23.,-20.5,20)
for x,y in ((-3.4,-2.2),(4.,-3.6),(-4.6,-19.),(4.4,-21.),(12.5,-7.),(-12.5,-8.5),(1.9,20.),(26,-6.4),(-28,-3.4),(-1.9,-33)): setz('laterne',x,y,zurmitte(x,y))
for n,x,y,s in (('fass',14.4,-1.8,1),('fass',15.1,-2.4,.9),('kiste',-9,-1.7,1),('kiste',-9.7,-2.5,.8),('fass',-6.1,-18.8,1),('kiste',9,-18,1),('kiste',20.6,-14.6,1),('fass',-16.6,-9.2,1),('heu',23.5,-13.,.9),('kuerbis',-10.4,-21.6,1),('kuerbis',-9.9,-22.3,.7),('kuerbis',9.6,3.4,1.1)): setz(n,x,y,R.uniform(0,360),s)
setz('feuer',3.8,-29.5);setz('wegweiser',2.4,13.5,0);setz('wegweiser',-2.6,-37,180);setz('wegweiser',23,-11.5,90)
# Brücken
for (x,y),a in BR: setz('bruecke',x,y,a)
# Felder: Zäune, Heu, Vogelscheuchen
def zaunzug(P):
    for a,b in zip(P[:-1],P[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,round(L/2.5));w0=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n):
            t=(i+.5)/n;x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
            if wegd[idx(x,y)]>3. and R.random()>.13: setz('zaun',x,y,w0,L/n/2.5)
FELD=[(-18,-58,-52,-38),(26,-58,58,-34),(24,-104,58,-72),(-26,-128,-2,-92),(26,-134,60,-112)];FELD[0]=(-32,-66,-8,-42)
weizen=np.zeros((N,N))
for a,b,c,e in FELD:
    zaunzug([(a,b),(c,b),(c,e),(a,e),(a,b)]);m=ss(0,1.6,np.minimum(np.minimum(X-a-1.2,c-X-1.2),np.minimum(Y-b-1.2,e-Y-1.2)));gas=ss(.5,1.1,np.abs((X-(a+c)/2+rausch(N,20,41,2)*2)));weizen=np.maximum(weizen,m*gas)
    for _ in range(5): setz('heu',R.uniform(a+3,c-3),R.uniform(b+3,e-3),R.uniform(0,360),R.uniform(.85,1.2))
    setz('vogelscheuche',(a+c)/2+R.uniform(3,6),(b+e)/2+R.uniform(-3,3),R.uniform(0,360))
setz('wagen',18.5,-84,20);setz('haus_b',20.5,-106,-70);setz('fass',17.5,-103,0);setz('kiste',17.8,-109.6,20);setz('feuer',10,-108)
weizen*=ss(2.4,3.6,wegd)
# Krähenhöhe
setz('kraehenbaum',112,-116.5,0,1.25)
for i in range(9): a=i/9*2*math.pi+.5;setz('grab',112+math.cos(a)*(12+i%3),-112+math.sin(a)*(12+i%2*2),math.degrees(a)+90,R.uniform(.9,1.3))
for i in range(5): a=i/5*2*math.pi+.2;setz('saeule',112+math.cos(a)*9.6,-112+math.sin(a)*9.6,R.uniform(0,360),.8)
setz('feuer',88,-101)
# Burgruine
for y in (98,104,110,116):
    for k in(-1,1): setz('saeule',4+k*7,y,R.uniform(0,360),R.uniform(.9,1.15))
setz('thronruine',4,125.5,0,1.25);setz('bogen',4,91,0,1.35);setz('bogen',-9.5,108,90,1.1);setz('bogen',17.5,108,90,1.1)
for x,y,r in ((-9,97,90),(-9.4,118,88),(17,98,92),(17.3,118,90),(-4,91.4,2),(12,91.2,-3),(-3,124,10),(11,124,-8)): setz('mauerrest',x,y,r,1.15)
for i in range(26):
    x,y=R.uniform(-34,-13),R.uniform(92,126);x=x if i%2 else 8-x
    if wegd[idx(x,y)]>3: setz('grab',round(x/3)*3+R.uniform(-.3,.3),round(y/4)*4+R.uniform(-.3,.3),R.uniform(-9,9),R.uniform(.85,1.2))
setz('feuer',-.5,84);setz('laterne',.6,89,0);setz('laterne',7.4,89,0)
# Spinnengrund: Netzbäume im Kreis
for i in range(7):
    a=i/7*2*math.pi+.35
    if abs(math.degrees(a)%360-285)>28: setz('netzbaum',-112+math.cos(a)*15.5,112+math.sin(a)*15.5,math.degrees(a)+90,R.uniform(1.,1.2))
setz('feuer',-99,82)
# Mondklippen: Steinkreis
for i in range(6): a=i/6*2*math.pi+.52;setz('mondtor',112+math.cos(a)*12.5,110+math.sin(a)*12.5,math.degrees(a)+90,1.15)
for i in range(9): a=i/9*2*math.pi;setz('kristall',112+math.cos(a)*17,110+math.sin(a)*17,R.uniform(0,360),R.uniform(.8,1.4))
setz('feuer',89,92)
# Lagerfeuer und Zelte
for x,y,r in ((84,9,200),(-80,13,170),(-86,-85,200),(9,47,160)): setz('feuer',x,y);setz('zelt',x+math.sin(math.radians(r))*3.4,y-math.cos(math.radians(r))*3.4,r+180)
setz('wegweiser',5.4,45,20);setz('wegweiser',8,-70,180);setz('wegweiser',-78,10.6,270);setz('wegweiser',87,1,90);setz('wegweiser',-78,-85,250)
# ---------------- Natur streuen ----------------
def ok(x,y,r,weg,nah=1.):
    j=idx(x,y)
    if wegd[j]<weg+r or fld[j]<5+r or h[j]<.35 or weizen[j]>.05 or np.hypot(x,y+10)<27+r: return False
    for p in plaetze[1:]:
        if math.hypot(x-p[0],y-p[1])<p[2]+r*.5: return False
    return all((x-a)**2+(y-b)**2>(r+c)**2*nah for a,b,c in belegt if abs(x-a)<9 and abs(y-b)<9)
def streu(n,anz,zo,r,weg=1.8,s=(.8,1.25),max_steil=.75,kl=0,wasser=False,nah=1.):
    c=0;m=[ZN.index(z) for z in zo] if zo else None;pc=rausch(N,22,700+len(D),2)
    for _ in range(anz*14):
        if c>=anz: break
        x,y=R.uniform(-150,150),R.uniform(-150,150);j=idx(x,y)
        if m and zone[j] not in m or steil[j]>max_steil or kl and pc[j]<kl-.5+R.random()*.5 or not ok(x,y,r,weg,nah): continue
        setz(n,x,y,R.uniform(0,360),R.uniform(*s));c+=1
streu('riesenpilz',85,['pilz'],1.5,1.6,(.65,1.5));streu('fichte',235,['wald','nyx'],1.45,1.6,(.8,1.45));streu('eiche',190,['wald','pilz','nyx'],1.9,1.8,(.8,1.35))
streu('eiche',75,['felder','kraehen','ruinen','dorf'],3.2,2.5,(.85,1.4));streu('fichte',85,['ruinen','klippen'],1.8,1.8,(.8,1.4),.95);streu('totbaum',90,['moor','kraehen'],2.1,1.6,(.8,1.35));streu('nadel',26,['klippen'],2.4,2.4,(.7,1.7),1.6)
streu('kristall',34,['klippen'],1.,1.4,(.5,1.1),1.2);streu('fels_a',95,None,1.5,1.8,(.6,1.6),1.3);streu('fels_b',130,None,1.,1.2,(.5,1.4),1.3);streu('grab',26,['ruinen','moor'],1.4,1.8,(.8,1.2))
streu('busch',330,['felder','wald','pilz','nyx','ruinen','dorf','kraehen'],.8,1.,(.7,1.35),.9,nah=.5);streu('farn',330,['wald','pilz','nyx','moor'],.5,.7,(.7,1.3),.9,nah=.3);streu('pilze',150,['pilz','wald'],.4,.6,(.7,1.5),nah=.3);streu('blumen',230,['felder','dorf','ruinen','klippen'],.5,.6,(.8,1.3),nah=.3)
# Bäume auch auf dem Randgebirge (nur Kulisse)
for _ in range(1500):
    a=R.uniform(-156,156);b=R.choice((-1,1))*R.uniform(141,155);x,y=(a,b) if R.random()<.5 else (b,a);j=idx(x,y)
    if steil[j]<1.25 and fld[j]>7 and all((x-p)**2+(y-q)**2>(2.4+c)**2 for p,q,c in belegt if abs(x-p)<6 and abs(y-q)<6): setz('fichte' if y>20 or x<-60 else 'totbaum' if x>100 else 'eiche',x,y,R.uniform(0,360),R.uniform(.9,1.6))
# Schilf an flachem Wasser
c=0
for _ in range(60000):
    if c>=420: break
    x,y=R.uniform(-145,145),R.uniform(-145,145);j=idx(x,y)
    if -.35<h[j]<.45 and wegd[j]>2.4 and (zone[j]==ZN.index('moor') or fld[j]<9): setz('schilf',x,y,R.uniform(0,360),R.uniform(.7,1.3));c+=1
# ---------------- Kollision: 0 frei, 1 fest (auch für Geschosse), 2 Wasser/zu steil ----------------
kol=np.zeros((N,N),np.uint8);kol[(h<WASSER-.28)|(steil>1.25)|(rnd>146)|(np.maximum(np.abs(X),np.abs(Y))>153)]=2
for (x,y),a in BR:
    c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a));u=(X-x)*c_+(Y-y)*s_;v=-(X-x)*s_+(Y-y)*c_;kol[(np.abs(u)<6.4)&(np.abs(v)<1.55)]=0;kol[(np.abs(u)<6.2)&(np.abs(v)>=1.55)&(np.abs(v)<1.95)]=1
kol[blk]=1
# Nur was vom Dorf aus erreichbar ist, bleibt frei
from scipy.ndimage import label
lb,_=label(kol==0);dl=lb[idx(0,-24)];kol[(kol==0)&(lb!=dl)]=2;print('frei',(kol==0).mean().round(3),{k:len(v) for k,v in D.items()},sum(map(len,D.values())))
# ---------------- Untergrund ----------------
n3=rausch(N,9,51,3);weg=ss(2.5,1.5,wegd+n3*.35);dpl=np.hypot(X,Y+10);weg=np.maximum(weg,ss(14.5,12.5,dpl+n3*1.6));weg=np.maximum(weg,ss(3.4,2.2,np.hypot(X-3.8,Y+29.5)+n3))
fel=np.clip(ss(.62,1.05,steil+n3*.12)+berg*ss(.35,.7,steil),0,1);fel=np.maximum(fel,w['klippen']*ss(.05,.5,rausch(N,14,52,3))*.85);rp=platz(4,110,15,5)*ss(-.35,.25,rausch(N,8,53,2));weg=np.maximum(weg,rp);mp=platz(112,110,12,4);weg=np.maximum(weg,mp*.9)
laub=np.clip(w['wald']+w['nyx']+w['pilz']*.8+w['moor']*.75+w['kraehen']*.35,0,1)*ss(-.5,.35,rausch(N,12,54,3)+.15);laub=np.maximum(laub,ss(1.05,.3,h))
weg*=1-fel*.6;laub*=(1-weg);S=np.stack([weg,fel*(1-weg),laub*(1-fel)],2)
FARB=dict(dorf=(.42,.50,.20),felder=(.58,.52,.19),kraehen=(.44,.38,.24),pilz=(.33,.42,.27),wald=(.27,.41,.18),nyx=(.24,.36,.30),ruinen=(.42,.48,.28),moor=(.30,.34,.19),klippen=(.36,.42,.42))
F=sum(w[k][...,None]*np.array(FARB[k]) for k in ZN)*(1+rausch(N,30,55,3)[...,None]*.18+n3[...,None]*.06)
# trockener Buckel unter dem Lager im Moor, sonst steht das Feuer im Wasser
huegel=ss(9.,4.8,np.hypot(X-83.4,Y-10.6));h=np.maximum(h,h*(1-huegel)+.55*huegel)
gras=np.clip(1-weg*1.6-fel*1.4-ss(.55,.1,h)*1.,0,1)*(1-ss(10,16,berg*20))*(.72+.28*ss(-.4,.3,rausch(N,10,56,2)));gras*=1-laub*.45
for x,y,r,_ in plaetze[1:]: gras*=1-platz(x,y,r*.55,r*.4)*.75
hoh=w['felder']*.35+w['moor']*.5+w['klippen']*.2;M=np.stack([gras,weizen,np.clip(.35+hoh+.3*rausch(N,16,57,2),0,1)],2);M[blk]=0
im=lambda a,n,q=90,s=None,ll=False:(lambda i:(i.resize((s,s),Image.LANCZOS) if s else i).save(f'{OUT}/{n}.webp',quality=q,method=6,lossless=ll))(Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)[::-1]))
im(S,'boden-s',92);im(F,'boden-c',88,320);im(M,'boden-m',90)
# Karte für die Übersicht (gezeichnet, mit Schummerung)
schum=np.clip(.86+(gx*-.5+gy*.5)*.55,.45,1.25)[...,None];K=F*1.15;K=K*(1-S[...,2:]*.35)+np.array([.21,.20,.10])*S[...,2:]*.35;K=K*(1-S[...,1:2])+np.array([.47,.44,.42])*S[...,1:2];K=K*(1-weizen[...,None]*.7)+np.array([.80,.62,.24])*weizen[...,None]*.7;K=K*schum;K=K*(1-weg[...,None])+np.array([.80,.68,.47])*weg[...,None]
wa=ss(.05,-.1,h)[...,None];K=K*(1-wa)+np.array([.25,.40,.45])*wa
BF=dict(eiche=((.33,.40,.14),1.9),fichte=((.17,.29,.17),1.4),totbaum=((.36,.29,.23),.9),riesenpilz=((.70,.30,.22),1.5),nadel=((.62,.60,.62),1.5),haus_a=((.62,.24,.16),3.4),haus_b=((.62,.24,.16),3.),schmiede=((.35,.30,.30),3.2),turm=((.75,.55,.25),2.4),thronruine=((.8,.7,.45),3.2),saeule=((.85,.8,.7),.9),kristall=((.55,.75,1.),.9),kraehenbaum=((.14,.10,.10),3.),netzbaum=((.85,.85,.88),1.6),mondtor=((.85,.82,.9),1.5),fels_a=((.52,.49,.47),1.))
for n,(c,r) in BF.items():
    for q in D.get(n,[]):
        x,y,s=q[0],q[1],q[3];i,j=idx(x-r*s-1,y-r*s-1),idx(x+r*s+1,y+r*s+1);z=(slice(i[0],j[0]+1),slice(i[1],j[1]+1));dd=np.hypot(X[z]-x,Y[z]-y);sh=ss(r*s+.4,r*s-.2,np.hypot(X[z]-x-.5,Y[z]-y+.6))[...,None];K[z]=K[z]*(1-sh*.4);a=ss(r*s,r*s-.5,dd)[...,None];K[z]=K[z]*(1-a)+np.array(c)*(1.1-.35*(dd/(r*s))[...,None])*a
for (x,y),a in BR:
    c_,s_=math.cos(math.radians(a)),math.sin(math.radians(a));u=(X-x)*c_+(Y-y)*s_;v=-(X-x)*s_+(Y-y)*c_;K[(np.abs(u)<6)&(np.abs(v)<1.6)]=(.52,.36,.22)
im(K,'karte',84)
# ---------------- Raus damit ----------------
H1=map_coordinates(h,[(np.arange(2*G+1))[:,None].repeat(2*G+1,1)*2-.5,(np.arange(2*G+1))[None].repeat(2*G+1,0)*2-.5],order=1,mode='nearest');hq=np.clip((H1+4)*1000,0,65535).astype('<u2')
b64=lambda a:base64.b64encode(a.tobytes()).decode()
def rle(a):
    f=a.ravel();o=[];i=np.flatnonzero(np.diff(f))+1;e=np.concatenate([[0],i,[len(f)]])
    for q,z in zip(e[:-1],e[1:]): o.append([int(f[q]),int(z-q)])
    return o
lz=rle(np.where(wand,1,0));kz=rle(kol);zz=rle(zone[::2,::2]);fl=lambda L:[v for p in L for v in p]
J=dict(g=G,h=b64(hq),kol=fl(kz),wand=fl(lz),zone=fl(zz),zn=ZN,dinge=D,bruecken=[[x,y,a] for (x,y),a in BR],wasser=WASSER,wege=[[[round(float(a),1),round(float(b),1)] for a,b in k[::6]] for k in WK])
json.dump(J,open(f'{OUT}/welt.json','w'),separators=(',',':'));np.save(f'{OUT}/h.npy',H1);print(os.path.getsize(f'{OUT}/welt.json')//1024,'KB','h',h.min().round(1),h.max().round(1))
