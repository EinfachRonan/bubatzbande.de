# KERKERZEIT – die Wolkeninseln als Karte: neun Inseln, Felsstege, Untergrund, Kollision und wo was steht. Nur numpy, kein Blender.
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
def linie(K):
    """Weg als Punktliste im Raster, dicht"""
    o=[]
    for a,b in zip(K[:-1],K[1:]):
        n=int(np.hypot(*(b-a))*3)+2;o+=[a+(b-a)*t for t in np.linspace(0,1,n,endpoint=False)]
    return np.array(o)
# ---------------- Inseln: Mitte, Radius, Höhe, Hügeligkeit ----------------
INS=dict(stadt=(0,-8,36,14.,.5),bluete=(14,-90,39,13.,1.6),herbst=(-90,-82,43,15.,3.2),pilz=(-103,16,42,12.5,2.2),dorn=(-94,106,38,14.,2.6),eis=(4,103,43,18.,3.4),sturm=(110,100,37,22.,3.),lava=(104,6,42,15.,2.6),wueste=(110,-92,41,13.,1.8))
ZN=list(INS);rand_=rausch(N,30,1,4)*9+rausch(N,8,2,2)*1.4
SD=np.stack([r-np.hypot(X-a,Y-b) for a,b,r,_,_ in INS.values()])+rand_;SD[0]-=rand_*.5;zone=SD.argmax(0);sd=SD.max(0)
W=np.exp((SD-sd)/5.);W/=W.sum(0);w={k:W[i] for i,k in enumerate(ZN)}
WEGE=[[(0,-24),(0,-16),(-5.5,-10),(0,-3),(0,18),(3,40),(6,62),(8,84),(5,98)],[(0,-3),(22,-5),(44,-2),(66,4),(86,8),(100,4)],[(0,-24),(2,-46),(8,-66),(12,-86)],[(0,-3),(-22,-4),(-44,2),(-66,10),(-86,16),(-100,16)],[(12,-86),(38,-94),(62,-98),(88,-96),(106,-99)],[(12,-86),(-14,-98),(-40,-96),(-64,-86),(-88,-80)],[(-100,16),(-108,42),(-102,68),(-94,88),(-94,102)],[(8,84),(34,100),(62,108),(86,106),(102,102)],[(100,4),(106,32),(116,58),(110,82),(102,102)],[(100,4),(116,-24),(114,-46),(95,-68),(92,-92)],[(-88,-80),(-90,-56),(-104,-32),(-106,-8),(-100,16)],[(-94,102),(-66,112),(-40,112),(-14,104),(5,98)],[(0,-24),(-14,-21),(-29,-34)]]
WK=[kurve(p) for p in WEGE];wegr=np.min([abstand(k) for k in WK],0);wegd=wegr+rausch(N,7,5,2)*.5
platz=lambda x,y,r,b=6:ss(r+b,r,np.hypot(X-x,Y-y))
# ---------------- Höhe ----------------
f1=rausch(N,46,21,4);f2=rausch(N,16,22,3);h=sum(w[k]*(z+f1*q*2.1+f2*q*.45) for k,(_,_,_,z,q) in INS.items())
st=2.6;kl=np.clip(f1*.5+.5,0,1)*9;h+=(w['sturm']+w['eis']*.6)*((np.floor(kl/st)+ss(.6,1.,kl/st%1))*st-3.5)
BOSS=dict(corvin=(-98,-99),nyxara=(-98,118),grollgar=(114,-101),glutkoloss=(116,8),atropos=(114,107))
plaetze=[(0,-10,27,14.),(-98,-99,13,None),(-98,118,14,None),(114,-101,15,None),(116,8,13,15.),(114,107,15,None),(4,118,12,None),(114,-78,12,None),(10,-84,9,None),(-88,-78,7,None),(-101,14,8,None),(98,2,7,None),(4,92,7,None),(96,100,6,None),(-93,98,6,None),(92,-96,7,None)]
for x,y,r,z in plaetze:
    m=platz(x,y,r,7);z=z if z is not None else float((h*m).sum()/m.sum());h=h*(1-m)+z*m
wm=ss(5.5,1.4,wegd);h=h*(1-wm)+gf(h,8)*wm;h=gf(h,1.2)
# Steilrand ins Wolkenmeer, dazwischen Felsstege auf geglätteter Weghöhe
RAND=ss(-2.6,.2,sd);innen=h.copy();h=h*RAND+(-4)*(1-RAND)
wh=np.zeros((N,N));steg=[]
from scipy.ndimage import gaussian_filter1d as g1
for K in WK:
    P=linie(K);i=np.clip(((P+G)*2).astype(int),0,N-1);z=innen[i[:,1],i[:,0]].copy();q=sd[i[:,1],i[:,0]];off=q<2.5;ii=np.arange(len(z))
    if off.any() and not off.all(): z[off]=np.interp(ii[off],ii[~off],z[~off])
    z=g1(z,12,mode='nearest');wh[i[:,1],i[:,0]]=z;steg.append((P,z,q))
_,(jy,jx)=edt(wh==0,return_indices=True);wh=wh[jy,jx];bs=ss(4.3,3.0,wegr+rausch(N,5,9,2)*.35)*ss(1.5,-1.,sd);h=np.maximum(h*(1-bs),0)+wh*bs-4*(1-bs)*(h<=-3.9)
h=np.where((bs<=0)&(RAND<=0),-4,np.maximum(h,-4));brueck=(wegr<2.35)&(sd<2.5)
gy,gx=np.gradient(h,.5);steil=np.hypot(gx,gy)
# Lavabecken
lava=np.zeros((N,N));LB=[(84,-14,5.5),(122,-14,5.),(92,26,6.),(126,26,4.5),(80,6,3.6),(108,-26,4.),(110,34,3.6)]
for x,y,r in LB: lava=np.maximum(lava,ss(.6,-.4,np.hypot(X-x,Y-y)-r+rausch(N,8,31,3)*2.2))
lava*=ss(3.2,4.6,wegd)*ss(4,6,sd);lava*=1-platz(116,8,13,2);h-=ss(0,1,gf(lava,1.6))*.55
riss=ss(.055,.015,np.abs(rausch(N,11,33,3)))*w['lava']*ss(2.2,3.4,wegd)*ss(2,5,sd)*ss(.0,.35,rausch(N,24,34,2)+.25);riss=np.maximum(riss,ss(.05,.012,np.abs(rausch(N,9,36,2)))*platz(116,8,12,3)*.9)
# ---------------- Dinge ----------------
SOL=dict(ahorn=.42,kirsche=.42,schneetanne=.36,leuchtpilz=.42,aschbaum=.34,dornbaum=.34,palme=.32,kaktus=.42,busch=0,farn=0,pilze=0,blumen=0,schilf=0,fels_a=.95,fels_b=.62,nadel=1.15,kristall=.55,basalt=1.35,lavafels=1.15,eiszacken=.95,obelisk=.78,sturmnadel=1.7,grab=.34,saeule=.5,heu=.72,wegweiser=.16,laterne=.16,feuer=.55,himmelstor=2.15,zelt=1.5,kraehenbaum=.95,fass=.36,kiste=.38,kuerbis=.24,vogelscheuche=.2,turm=2.3,haus_a=2.85,haus_b=2.4,windrad=2.15,pfosten=0,insel=0,luftschiff=0)
KAST=dict(schmiede=(3.2,2.4),stand=(1.35,.7),wagen=(1.35,.75),mauerrest=(1.7,.4),zaun=(1.25,.12),thronruine=(3.6,1.1),pyramide=(7.7,7.7),bogen=None,mondtor=None,netzbaum=None,eiskrone=None)
POST=dict(bogen=[(-1.75,0,.55),(1.75,0,.55)],mondtor=[(-1.9,0,.6),(1.9,0,.6)],netzbaum=[(-2.6,0,.45),(2.6,.0,.45)],eiskrone=[(math.cos(math.radians(150-360+i*30+(0)))*3.6,math.sin(math.radians(150-360+i*30))*3.6,1.) for i in range(9)]+[(0,1.4,1.2)])
GROSS=('turm','haus_a','haus_b','windrad')
D={};blk=np.zeros((N,N),bool);wand=np.zeros((N,N),bool);frei=np.zeros((N,N),bool);belegt=[]
idx=lambda x,y:(min(N-1,max(0,int((y+G)*2))),min(N-1,max(0,int((x+G)*2))))
def runde(x,y,r,ziel=blk):
    if r<=0: return
    a,b=idx(x-r-1,y-r-1),idx(x+r+1,y+r+1);s=(slice(a[0],b[0]+1),slice(a[1],b[1]+1));m=np.hypot(X[s]-x,Y[s]-y)<r+.12;ziel[s]|=m
def setz(n,x,y,rot=0.,s=1.,hoch=0.):
    """rot in Grad gegen den Uhrzeigersinn, 0 = Vorderseite nach Süden"""
    D.setdefault(n,[]).append([round(x,2),round(y,2),round(rot%360),round(s,2)]+([round(hoch,2)] if hoch else []));c,q=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    if n in SOL:
        runde(x,y,SOL[n]*s)
        if n in GROSS: runde(x,y,SOL[n]*s,wand)
    elif n in POST:
        for px,py,pr in POST[n]: runde(x+(px*c-py*q)*s,y+(px*q+py*c)*s,pr*s);runde(x+(px*c-py*q)*s,y+(px*q+py*c)*s,pr*s,wand)
    elif KAST.get(n):
        a,b=KAST[n];r=math.hypot(a,b)*s+1;i,j=idx(x-r,y-r),idx(x+r,y+r);S=(slice(i[0],j[0]+1),slice(i[1],j[1]+1));dx,dy=X[S]-x,Y[S]-y;m=(np.abs(dx*c+dy*q)<a*s+.1)&(np.abs(-dx*q+dy*c)<b*s+.1);blk[S]|=m
        if n not in('zaun','stand','wagen','mauerrest'): wand[S]|=m
    belegt.append((x,y,max(SOL.get(n,1.5)*s,.3)+(9 if n=='pyramide' else 1.2 if n in KAST else 0)))
# ---------------- Himmelsrast ----------------
def zurmitte(x,y,cx=0,cy=-10): return math.degrees(math.atan2(cx-x,-(cy-y)))
FEUERN=[]
def feuer(n,x,y,zelt=None):
    setz('feuer',x,y);FEUERN.append(n)
    if zelt is not None: r=math.radians(zelt);setz('zelt',x+math.sin(r)*3.4,y-math.cos(r)*3.4,zelt+180)
setz('himmelstor',0,-10,8)
for n,x,y in (('haus_a',-14.5,2.5),('haus_b',-21,-11.5),('haus_a',-15,-31),('haus_b',12,-29),('haus_a',21.5,-20),('haus_b',10.5,8.5)): setz(n,x,y,zurmitte(x,y),1.08)
setz('schmiede',18.5,1.,zurmitte(18.5,1.));setz('turm',-7.5,14,zurmitte(-7.5,14),1.15);setz('luftschiff',-35.5,-32.5,-40,1.,16.4)
for x,y,r in ((-7,-3.5,40),(7.4,-16.5,215),(-9.,-17.,125)): setz('stand',x,y,r)
setz('wagen',9.5,-1.2,65);setz('wagen',-22.,-24.,20)
for x,y in ((-3.2,-1.2),(4.,-1.8),(-5.2,-19.),(4.4,-21.),(12.5,-8.5),(-13.,-7.5),(2.4,18.),(25,-7.4),(-27,-5.6),(-2.4,-34),(-17,-20)): setz('laterne',x,y,zurmitte(x,y))
for n,x,y,s in (('fass',14.4,-1.8,1),('fass',15.1,-2.4,.9),('kiste',-9.4,-1.7,1),('kiste',-10,-2.6,.8),('fass',-7.1,-20.,1),('kiste',9.4,-18.2,1),('kiste',18.6,-15.6,1),('fass',-16.6,-8.4,1),('kiste',-23.6,-27.5,1.1),('kiste',-24.6,-26.4,.8),('fass',-21.,-29.6,1)): setz(n,x,y,R.uniform(0,360),s)
feuer('Himmelsrast',3.8,-29.5);setz('wegweiser',2.6,13.,0);setz('wegweiser',-2.6,-36,180);setz('wegweiser',23,-7.5,90);setz('wegweiser',-24,-1.4,270)
# ---------------- Blütenwiesen: Windmühlen, Zäune, Heu ----------------
def zaunzug(P):
    for a,b in zip(P[:-1],P[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,round(L/2.5));w0=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n):
            t=(i+.5)/n;x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
            if wegd[idx(x,y)]>3. and sd[idx(x,y)]>2 and R.random()>.15: setz('zaun',x,y,w0,L/n/2.5)
feuer('Blütenwiesen',6,-80,60);setz('windrad',24,-76,-30,1.2);setz('windrad',-10,-76,35,1.1);setz('windrad',32,-112,-140,1.15);setz('haus_a',24,-104,-60,.95);setz('wagen',20,-94,20)
for a,b,c,e in ((-14,-120,8,-104),(26,-94,42,-82)):
    zaunzug([(a,b),(c,b),(c,e),(a,e),(a,b)])
    for _ in range(4): setz('heu',R.uniform(a+3,c-3),R.uniform(b+3,e-3),R.uniform(0,360),R.uniform(.85,1.2))
    setz('vogelscheuche',(a+c)/2,(b+e)/2,R.uniform(0,360))
# ---------------- Herbsthain ----------------
feuer('Herbsthain',-83,-74,40);setz('kraehenbaum',-98,-104.5,0,1.25)
for i in range(9): a=i/9*2*math.pi+.5;setz('grab',-98+math.cos(a)*(12+i%3),-99+math.sin(a)*(12+i%2*2),math.degrees(a)+90,R.uniform(.9,1.3))
for i in range(10): x,y=R.uniform(-112,-66),R.uniform(-74,-52);setz('kuerbis',x,y,R.uniform(0,360),R.uniform(.7,1.6)) if wegd[idx(x,y)]>2.5 and sd[idx(x,y)]>3 else None
# ---------------- Leuchtwald ----------------
feuer('Leuchtwald',-95,10,120);setz('mondtor',-118,18,90,1.05)
for i in range(6): a=i/6*2*math.pi+.3;setz('leuchtpilz',-118+math.cos(a)*7.5,18+math.sin(a)*7.5,R.uniform(0,360),1.5) if i not in(0,5) else None
# ---------------- Dornengrund: Netzbäume im Kreis ----------------
for i in range(8):
    a=i/8*2*math.pi+.35
    if abs(math.degrees(a)%360-285)>28: setz('netzbaum',-98+math.cos(a)*15.,118+math.sin(a)*15.,math.degrees(a)+90,R.uniform(1.,1.2))
feuer('Dornengrund',-86,97,200)
# ---------------- Eiszacken ----------------
setz('eiskrone',4,122,0,1.25);feuer('Eiszacken',11,90,150)
for i in range(7): a=math.radians(200+i*23);setz('eiszacken',4+math.cos(a)*17,117+math.sin(a)*15,R.uniform(0,360),R.uniform(.9,1.3)) if abs(i-3)>1 else None
# ---------------- Glutkessel ----------------
feuer('Glutkessel',92,0,290)
for i in range(12):
    a=i/12*2*math.pi+.26
    if wegd[idx(116+math.cos(a)*14.5,8+math.sin(a)*14.5)]>3.4: setz('basalt',116+math.cos(a)*14.5,8+math.sin(a)*14.5,R.uniform(0,360),R.uniform(.8,1.5))
# ---------------- Sandruinen ----------------
setz('pyramide',114,-76,0,1.2);feuer('Sandruinen',88,-88,60)
for y in (-94,-101,-108):
    for k in(-1,1): setz('saeule',114+k*11,y,R.uniform(0,360),R.uniform(1.,1.25))
for x,y in ((106.5,-88.5),(121.5,-88.5),(104,-114),(124,-114)): setz('obelisk',x,y,0,1.1)
setz('bogen',99,-98,90,1.25)
for x,y,r in ((92,-112,20),(97,-116,95),(132,-92,85),(131,-104,98),(98,-84,5),(84,-104,60)): setz('mauerrest',x,y,r,1.15)
# ---------------- Sturmspitze ----------------
for i in range(6): a=i/6*2*math.pi+.52;setz('mondtor',114+math.cos(a)*13,107+math.sin(a)*13,math.degrees(a)+90,1.15) if wegd[idx(114+math.cos(a)*13,107+math.sin(a)*13)]>2.6 else None
for x,y,s in ((130,118,1.3),(122,84,1.),(98,122,1.1)): setz('sturmnadel',x,y,R.uniform(0,360),s)
for i in range(9): a=i/9*2*math.pi;setz('kristall',114+math.cos(a)*16.6,107+math.sin(a)*16.6,R.uniform(0,360),R.uniform(.8,1.4)) if wegd[idx(114+math.cos(a)*16.6,107+math.sin(a)*16.6)]>2.6 else None
feuer('Sturmspitze',94,95,20)
for x,y,r in ((4,58,0),(-60,13,280),(62,0,80),(10,-62,180),(-34,-92,270),(56,-93,90),(-98,-42,0),(-104,60,0),(112,-34,180),(112,66,0),(50,100,90),(-50,107,90)):
    j=idx(x,y)
# Geländer an den Stegen
for P,z,q in steg:
    i=0;nx=9
    while i<len(P):
        if q[i]<1.2:
            e=i
            while e<len(P) and np.hypot(*(P[e]-P[i]))<3: e+=1
            if e>=len(P): break
            d_=(P[e]-P[i])/np.hypot(*(P[e]-P[i]));o=np.array([-d_[1],d_[0]])*2.55;rw=math.degrees(math.atan2(d_[1],d_[0]))
            for k in(-1,1): a=P[i]+o*k;setz('pfosten',a[0],a[1],rw)
            i=e
        else: i+=1
# ferne Schwebefelsen am Himmel
for i in range(60):
    x,y=R.uniform(-158,158),R.uniform(-158,158)
    if sd[idx(x,y)]<-9 and wegr[idx(x,y)]>9 and all(math.hypot(x-p[0],y-p[1])>30 for p in D.get('insel',[])): setz('insel',x,y,R.uniform(0,360),R.uniform(.7,2.1),R.uniform(14,40))
# ---------------- Natur streuen ----------------
def ok(x,y,r,weg,nah=1.):
    j=idx(x,y)
    if wegd[j]<weg+r or sd[j]<2.2+r*.6 or lava[j]>.02 or np.hypot(x,y+10)<25+r and zone[j]==0 and r>1: return False
    for p in plaetze[1:]:
        if math.hypot(x-p[0],y-p[1])<p[2]*.8+r*.5: return False
    return all((x-a)**2+(y-b)**2>(r+c)**2*nah for a,b,c in belegt if abs(x-a)<11 and abs(y-b)<11)
def streu(n,anz,zo,r,weg=1.8,s=(.8,1.25),max_steil=.75,kl=0,nah=1.):
    c=0;m=[ZN.index(z) for z in zo];pc=rausch(N,22,700+len(D),2)
    for _ in range(anz*40):
        if c>=anz: break
        k=INS[zo[_%len(zo)]];x,y=k[0]+R.uniform(-1,1)*(k[2]+6),k[1]+R.uniform(-1,1)*(k[2]+6)
        if max(abs(x),abs(y))>154: continue
        j=idx(x,y)
        if zone[j] not in m or steil[j]>max_steil or kl and pc[j]<kl-.5+R.random()*.5 or not ok(x,y,r,weg,nah): continue
        setz(n,x,y,R.uniform(0,360),R.uniform(*s));c+=1
streu('kirsche',62,['bluete','stadt'],2.6,2.2,(.85,1.4));streu('ahorn',118,['herbst'],1.8,1.7,(.85,1.5));streu('ahorn',9,['stadt','bluete'],2.6,2.2,(.8,1.2));streu('leuchtpilz',84,['pilz'],1.6,1.7,(.7,2.1));streu('dornbaum',80,['dorn'],1.8,1.6,(.9,1.5));streu('leuchtpilz',14,['dorn'],1.5,1.6,(.6,1.1))
streu('schneetanne',88,['eis'],1.6,1.7,(.8,1.6));streu('eiszacken',26,['eis'],1.6,1.8,(.5,1.1),1.2);streu('aschbaum',46,['lava'],1.7,1.6,(.8,1.3));streu('basalt',30,['lava'],1.9,2.,(.6,1.5),1.2);streu('lavafels',26,['lava'],1.6,1.8,(.6,1.3),1.2)
streu('palme',40,['wueste'],1.8,1.8,(.9,1.5));streu('kaktus',34,['wueste'],1.2,1.5,(.7,1.4));streu('nadel',16,['sturm'],2.4,2.4,(.7,1.5),1.6);streu('kristall',40,['sturm'],1.,1.4,(.5,1.2),1.2);streu('dornbaum',22,['sturm'],1.8,1.7,(.8,1.3));streu('kristall',12,['dorn','pilz'],1.,1.4,(.4,.8))
streu('fels_a',56,['bluete','herbst','pilz','wueste','sturm','dorn'],1.5,1.8,(.6,1.5),1.3);streu('fels_b',80,['bluete','herbst','pilz','wueste','eis','sturm','dorn','stadt'],1.,1.2,(.5,1.4),1.3);streu('saeule',14,['wueste','sturm'],1.2,1.8,(.8,1.2));streu('grab',14,['dorn','herbst'],1.4,1.8,(.8,1.2))
streu('busch',170,['bluete','herbst','stadt','pilz'],.8,1.,(.7,1.35),.9,nah=.5);streu('farn',190,['pilz','herbst','dorn'],.5,.7,(.7,1.3),.9,nah=.3);streu('pilze',150,['pilz','dorn','herbst'],.4,.6,(.7,1.6),nah=.3);streu('blumen',250,['bluete','stadt','bluete'],.5,.6,(.8,1.3),nah=.3)
# ---------------- Kollision: 0 frei, 1 fest (auch für Geschosse), 2 Abgrund, Lava, zu steil ----------------
kol=np.zeros((N,N),np.uint8);kol[((sd<1.1)&~brueck)|((steil>1.35)&~brueck)|(lava>.45)|(np.maximum(np.abs(X),np.abs(Y))>156)]=2;kol[blk&~brueck]=1
from scipy.ndimage import label
lb,_=label(kol==0);dl=lb[idx(0,-24)];kol[(kol==0)&(lb!=dl)]=2;print('frei',(kol==0).mean().round(3),{k:len(v) for k,v in D.items()},sum(map(len,D.values())))
print('erreichbar',{k:round(float(((kol==0)&(zone==i)).sum()/4)) for i,k in enumerate(ZN)},{k:int(kol[idx(*v)]) for k,v in BOSS.items()},[int(kol[idx(p[0]+1.5,p[1])]) for p in D['feuer']])
# ---------------- Untergrund ----------------
n3=rausch(N,9,51,3);weg=ss(2.5,1.5,wegd+n3*.35);dpl=np.hypot(X,Y+10);weg=np.maximum(weg,ss(14.5,12.5,dpl+n3*1.6)*(zone==0));aus=ss(1.4,-.6,sd)
fel=np.clip(ss(.62,1.05,steil+n3*.12),0,1);fel=np.maximum(fel,aus);fel=np.maximum(fel,(w['sturm']*.8+w['lava']*.55)*ss(.05,.5,rausch(N,14,52,3)))
for k,r in (('grollgar',14),('atropos',12),('glutkoloss',12)): x,y=BOSS[k];weg=np.maximum(weg,platz(x,y,r,4)*ss(-.55,.15,rausch(N,8,53,2))*(.8 if k!='glutkoloss' else 0))
laub=np.clip(w['herbst']*1.1+w['pilz']*.45+w['dorn']*.7,0,1)*ss(-.5,.35,rausch(N,12,54,3)+.15);weg*=1-fel*.5;laub*=(1-weg);S=np.stack([weg,fel*(1-weg),laub*(1-fel)],2)
FARB=dict(stadt=(.40,.56,.24),bluete=(.46,.62,.22),herbst=(.68,.44,.17),pilz=(.20,.42,.44),dorn=(.40,.30,.48),eis=(.88,.93,1.),sturm=(.47,.42,.66),lava=(.24,.20,.21),wueste=(.93,.76,.50))
F=sum(w[k][...,None]*np.array(FARB[k]) for k in ZN)*(1+rausch(N,30,55,3)[...,None]*.14+n3[...,None]*.05)
VIEL=dict(stadt=.9,bluete=1.,herbst=.85,pilz=.75,dorn=.6,eis=0,sturm=.45,lava=0,wueste=0);kahl=np.isin(zone,[ZN.index(k) for k in('eis','lava','wueste')])
gras=np.clip(1-weg*1.6-fel*1.4,0,1)*ss(.6,2.,sd)*(.72+.28*ss(-.4,.3,rausch(N,10,56,2)))*sum(w[k]*VIEL[k] for k in ZN);gras*=1-laub*.45;gras[kahl]=0
for x,y,r,_ in plaetze[1:]: gras*=1-platz(x,y,r*.55,r*.4)*.75
M=np.stack([gras,np.clip(np.maximum(lava,riss),0,1),np.where(kahl,1.,np.clip(.25+.25*w['bluete']+.3*rausch(N,16,57,2),0,.75))],2);M[blk,0]=0
im=lambda a,n,q=90,s=None,ll=False:(lambda i:(i.resize((s,s),Image.LANCZOS) if s else i).save(f'{OUT}/{n}.webp',quality=q,method=6,lossless=ll))(Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)[::-1]))
im(S,'boden-s',92);im(F,'boden-c',88,320);im(M,'boden-m',92)
# ---------------- Übersichtskarte (gezeichnet) ----------------
schum=np.clip(.92+(gx*-.5+gy*.5)*.5,.5,1.25)[...,None];K=F*1.12;K=K*(1-S[...,2:]*.3)+np.array([.36,.22,.12])*S[...,2:]*.3;fz=np.where(w['lava'][...,None]>.5,np.array([.17,.14,.15]),np.array([.52,.48,.50]));K=K*(1-S[...,1:2])+fz*S[...,1:2];K=K*schum;K=K*(1-weg[...,None])+np.array([.86,.75,.55])*weg[...,None]
gl=np.clip(np.maximum(lava,riss*.8),0,1)[...,None];K=K*(1-gl)+np.array([1.,.45,.08])*gl
wn_=rausch(N,26,61,4)*.5+.5;wo=np.array([.60,.72,.86])*(1-wn_[...,None])+np.array([.93,.95,.98])*wn_[...,None];sch=ss(-14,0,np.roll(np.roll(np.maximum(sd,np.where(bs>.5,1,-99)),-8,0),8,1))[...,None];wo=wo*(1-sch*.35);land=np.maximum(ss(-1.6,-.2,sd),ss(.4,.6,bs))[...,None];K=K*land+wo*(1-land)
BF=dict(ahorn=((.80,.32,.10),1.9),kirsche=((.93,.60,.68),1.8),schneetanne=((.62,.76,.86),1.4),leuchtpilz=((.36,.40,.86),1.6),dornbaum=((.40,.24,.46),1.),aschbaum=((.22,.15,.15),.9),palme=((.36,.52,.20),1.5),kaktus=((.24,.46,.22),.8),nadel=((.58,.54,.74),1.5),haus_a=((.16,.32,.62),3.6),haus_b=((.22,.42,.74),3.),schmiede=((.42,.20,.18),3.2),turm=((.92,.80,.44),3.),windrad=((.78,.28,.24),2.4),thronruine=((.8,.7,.45),3.2),saeule=((.85,.8,.7),.9),kristall=((.66,.42,.95),.9),kraehenbaum=((.14,.10,.10),3.),netzbaum=((.85,.85,.88),1.6),mondtor=((.80,.78,.95),1.5),fels_a=((.56,.53,.52),1.),eiszacken=((.62,.85,1.),1.4),basalt=((.12,.10,.11),1.5),sturmnadel=((.60,.48,.92),2.4),himmelstor=((.35,.72,1.),2.4),eiskrone=((.70,.90,1.),4.6),obelisk=((.96,.84,.52),1.1))
for n,(c,r) in BF.items():
    for q in D.get(n,[]):
        x,y,s=q[0],q[1],q[3];i,j=idx(x-r*s-1,y-r*s-1),idx(x+r*s+1,y+r*s+1);z=(slice(i[0],j[0]+1),slice(i[1],j[1]+1));dd=np.hypot(X[z]-x,Y[z]-y);sh=ss(r*s+.4,r*s-.2,np.hypot(X[z]-x-.5,Y[z]-y+.6))[...,None];K[z]=K[z]*(1-sh*.4);a=ss(r*s,r*s-.5,dd)[...,None];K[z]=K[z]*(1-a)+np.array(c)*(1.1-.35*(dd/(r*s))[...,None])*a
q=np.maximum(np.abs(X-114),np.abs(Y+76))/9.2;stf=np.clip(np.ceil(q*5)/5,0,1);K=np.where((q<1)[...,None],np.array([.98,.84,.55])*(1.12-.5*stf[...,None])*np.where((np.abs(X-114)>np.abs(Y+76))&(X>114),.82,1.)[...,None],K)
im(K,'karte',84)
# ---------------- Raus damit ----------------
H1=map_coordinates(h,[(np.arange(2*G+1))[:,None].repeat(2*G+1,1)*2-.5,(np.arange(2*G+1))[None].repeat(2*G+1,0)*2-.5],order=1,mode='nearest');hq=np.clip((H1+4)*1000,0,65535).astype('<u2')
b64=lambda a:base64.b64encode(a.tobytes()).decode()
def rle(a):
    f=a.ravel();o=[];i=np.flatnonzero(np.diff(f))+1;e=np.concatenate([[0],i,[len(f)]])
    for q,z in zip(e[:-1],e[1:]): o.append([int(f[q]),int(z-q)])
    return o
lz=rle(np.where(wand,1,0));kz=rle(kol);zz=rle(zone[::2,::2]);fl=lambda L:[v for p in L for v in p]
J=dict(g=G,h=b64(hq),kol=fl(kz),wand=fl(lz),zone=fl(zz),zn=ZN,dinge=D,feuern=FEUERN,lava=[[x,y,r] for x,y,r in LB],wege=[[[round(float(a),1),round(float(b),1)] for a,b in k[::6]] for k in WK])
json.dump(J,open(f'{OUT}/welt.json','w'),separators=(',',':'));np.save(f'{OUT}/h.npy',H1);print(os.path.getsize(f'{OUT}/welt.json')//1024,'KB','h',h.min().round(1),h.max().round(1))
