# KERKERZEIT – kachelbare PBR-Texturen (Farbe, Normal, ORM) komplett aus Rauschen gerechnet.
# Aufruf: python3 tex.py <ausgabeordner>
import numpy as np, sys, os
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, map_coordinates
OUT=sys.argv[1];os.makedirs(OUT,exist_ok=True)
def rng(s): return np.random.default_rng(s)
def noise(n,beta=2.,lo=1,hi=1e9,seed=0,ax=1.,ay=1.):
    """kachelbares 1/f-Rauschen (über FFT), 0..1; ax/ay strecken es in eine Richtung"""
    f=np.fft.fftfreq(n)*n;fx,fy=np.meshgrid(f*ax,f*ay);r=np.hypot(fx,fy);r[0,0]=1
    a=np.where((r>=lo)&(r<=hi),r**(-beta/2-.5),0);a[0,0]=0
    z=np.fft.ifft2(np.fft.fft2(rng(seed).standard_normal((n,n)))*a).real
    z=(z-z.mean())/z.std();return np.clip(z*.2+.5,0,1)
def worley(n,k,seed=0,jx=1.,ay=1.):
    p=rng(seed).random((k,2));P=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]);P2=P*[1,ay]
    y,x=np.mgrid[0:n,0:n]/n;d,i=cKDTree(P2).query(np.stack([x.ravel(),y.ravel()*ay],1),k=2)
    return d[:,0].reshape(n,n),d[:,1].reshape(n,n),(i[:,0]%k).reshape(n,n)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def warp(h,amt,seed):
    n=h.shape[0];y,x=np.mgrid[0:n,0:n].astype(float)
    return map_coordinates(h,[y+(noise(n,2.5,2,40,seed)-.5)*amt,x+(noise(n,2.5,2,40,seed+1)-.5)*amt],order=1,mode='wrap')
def normal(h,s):
    n=h.shape[0];dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s*n/512;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s*n/512
    v=np.stack([-dx,dy,np.ones_like(h)],2);v/=np.linalg.norm(v,axis=2,keepdims=True);return v*.5+.5
def cav(h,s=6): return np.clip(1+(h-gf(h,s,mode='wrap'))*3.2,.25,1.25)
def mixc(a,b,t): t=t[...,None] if np.ndim(t)==2 else t;return np.asarray(a)*(1-t)+np.asarray(b)*t
def save(name,col,h,s,rough,metal=0.,ao=None,q=84):
    n=h.shape[0];col=np.asarray(col,float)
    if col.ndim==2: col=np.repeat(col[...,None],3,2)
    im=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
    im(col).save(f'{OUT}/{name}-f.webp',quality=q,method=5);im(normal(h,s)).save(f'{OUT}/{name}-n.webp',quality=q+4,method=5)
    ao=cav(h,8) if ao is None else ao
    orm=np.stack([np.clip(ao,0,1),np.broadcast_to(rough,h.shape),np.broadcast_to(metal,h.shape)],2)
    im(orm).resize((n//2,n//2),Image.LANCZOS).save(f'{OUT}/{name}-o.webp',quality=q,method=5)

N=512
# ---- Figuren: Grauwerte um ~0.8, die Farbe kommt aus den Vertexfarben ----
def bone():
    g=noise(N,2.2,2,200,1);f=noise(N,1.2,20,250,2,3.,.6);d1,d2,_=worley(N,900,3);pit=ss(.006,.012,d1)
    cr=np.abs(warp(noise(N,2.4,3,60,4),30,5)-.5);crack=ss(0,.006,cr)
    h=g*.5+f*.25+pit*.14+crack*.2;c=.62+.3*g+.12*(f-.5);c*=.72+.28*pit;c*=.45+.55*crack
    save('bein',mixc([.62,.47,.3],[1,.97,.9],np.clip(c,0,1)),h,5,.62+.25*(1-g))
def metal():
    g=noise(N,2,2,200,11);d1,_,_=worley(N,130,12);dent=gf(np.minimum(d1*9,1),3,mode='wrap')
    sc=np.zeros((N,N));r=rng(13)
    for _ in range(170):
        x,y=r.random(2)*N;a=r.normal(.6,.5);L=int(r.uniform(15,130));t=np.arange(L);sc[(y+np.sin(a)*t).astype(int)%N,(x+np.cos(a)*t).astype(int)%N]=r.uniform(.4,1)
    sc=gf(sc,.55,mode='wrap')*1.6;dirt=ss(.5,.72,noise(N,1.8,3,200,14))
    h=dent*.35+g*.12-sc*.16+dirt*.05;c=.74+.2*g+sc*.25;c=mixc(np.stack([c,c,c],2),[.36,.27,.2],dirt*.55)
    save('metall',c,h,5,np.clip(.3+.22*g+dirt*.35-sc*.1,0,1),np.clip(1-dirt*.55,0,1))
def cloth():
    y,x=np.mgrid[0:N,0:N];w=64;a=np.sin(x*2*np.pi*w/N);b=np.sin(y*2*np.pi*w/N);chk=((x*w*2//N+y*w*2//N)%2)
    we=np.where(chk,np.abs(a),np.abs(b));g=noise(N,2,2,120,21);f=noise(N,.6,60,256,22)
    h=we*.3+g*.55+f*.1;c=.55+.2*we+.35*(g-.3)+.1*f;save('stoff',c,h,3.6,.9)
def leather():
    d1,d2,_=worley(N,1500,31);cell=ss(0,.012,d2-d1);g=noise(N,2,2,150,32);cr=ss(0,.012,np.abs(warp(noise(N,2.2,4,60,33),25,34)-.5))
    h=cell*.25+g*.4+cr*.2;c=.5+.2*cell+.35*(g-.3);c*=.6+.4*cr;save('leder',c,h,4.2,np.clip(.72-.25*g+.1*(1-cell),0,1))
def rock():
    d1,d2,i=worley(N,46,41);d1w=warp(d2-d1,28,42);fac=rng(43).random(46)[i];cr=ss(0,.035,d1w);g=noise(N,1.9,2,250,44);f=noise(N,1.1,20,256,45)
    h=cr*.35+g*.8+f*.22+fac*.1;c=.32+.5*g+.22*(f-.5)+.1*fac;c*=.55+.45*cr
    save('fels',mixc([.62,.58,.55],[1,.99,.96],np.clip(c,0,1))*np.clip(c,.1,1)[...,None]**.5*1.05,h,7,.9)
def ember():
    # Lavarisse passend zum Fels: gleiche Bruchlinien wie rock()
    d1,d2,i=worley(N,46,41);d=warp(d2-d1,28,42);m=ss(.42,.62,noise(N,2.2,1,30,47));e=np.exp(-(d/.012)**2)+.45*np.exp(-(d/.045)**2);e=np.clip(e*(.25+.95*m),0,1)
    c=np.stack([np.clip(e*1.5,0,1),np.clip(e*1.15-.25,0,1),np.clip(e*1.1-.72,0,1)],2);Image.fromarray((c*255).astype(np.uint8)).save(f'{OUT}/glut-e.webp',quality=86,method=5)
def hide():
    d1,d2,i=worley(N,420,51,ay=.62);dome=1-np.clip(d1*17,0,1)**2;edge=ss(0,.014,d2-d1);g=noise(N,2,2,120,52);v=rng(53).random(420)[i]
    h=gf(dome*.5*edge+edge*.2,1,mode='wrap')+g*.3;c=.35+.3*edge+.22*v+.3*(g-.4);save('haut',c,h,5.5,np.clip(.55-.18*edge+.2*g,0,1))
def wood():
    g=noise(N,1.7,2,220,61,5,.35);r=np.abs(np.sin((noise(N,2.2,1,20,62,4,.5)*14)));f=noise(N,.8,30,256,63,6,.3)
    h=r*.3+g*.4+f*.25;c=.35+.2*r+.4*g+.2*(f-.5);save('holz',c,h,4.4,.8)
def flesh():
    g=noise(N,2.1,2,200,71);d1,d2,_=worley(N,2600,72);p=ss(0,.008,d2-d1);v=ss(0,.02,np.abs(warp(noise(N,2.5,2,30,73),40,74)-.5));f=noise(N,2.2,3,80,75)
    h=g*.45+p*.12-v*.1;c=mixc([.62,.5,.5],[1,.96,.9],g);c=mixc(c,[.5,.36,.42],(1-v)*.45);c=mixc(c,[.55,.3,.26],ss(.58,.75,f)*.4);save('fleisch',c*(.85+.15*p)[...,None],h,3.6,np.clip(.52+.25*g,0,1))

# ---- Umgebung: echte Farben, 1024 ----
M=1024
def bricks(seed,rows,cols,gap,bev,jit=.0,off=.5):
    """Mauerwerk mit unregelmäßigen Breiten: Abstand zur Fuge + Steinnummer"""
    r=rng(seed);y,x=np.mgrid[0:M,0:M]/M
    x=(x+(noise(M,2.4,2,60,seed+1)-.5)*.022)%1;y=(y+(noise(M,2.4,2,60,seed+2)-.5)*.016)%1
    row=np.minimum((y*rows).astype(int),rows-1);fy=y*rows-row;dist=np.minimum(fy,1-fy)/rows;idn=np.zeros((M,M),int)
    dx=np.zeros((M,M))
    for k in range(rows):
        w=r.uniform(.65,1.35,cols);e=np.concatenate([[0],np.cumsum(w)/w.sum()]);s=r.random();m=row==k;xx=(x[m]+s)%1
        c=np.clip(np.searchsorted(e,xx,side='right')-1,0,cols-1);dx[m]=np.minimum(xx-e[c],e[c+1]-xx);idn[m]=k*cols+c
    d=np.minimum(dist,dx);return ss(gap,gap+bev,d),idn,d
def wall():
    b,i,d=bricks(101,8,4,.004,.012);v=rng(102).random((400,3))[i];g=noise(M,1.9,2,400,103);f=noise(M,1.1,40,512,104);chip=ss(.60,.72,noise(M,1.7,6,200,105))
    h=b*.62+g*.45*b+f*.16+v[...,0]*.12*b-chip*.18*b;l=.3+.36*g+.16*(f-.5)+.22*(v[...,1]-.5)
    c=mixc([.36,.34,.33],[.66,.62,.56],np.clip(l*1.3,0,1));c=mixc(c,c*[1.12,.96,.82],v[...,2]*.7);c=mixc(np.array([.4,.375,.35])*(.55+.6*g)[...,None],c,b)
    moss=ss(.55,.72,noise(M,2.2,2,120,106))*(1-b*.55);c=mixc(c,[.17,.21,.1],moss*.6);c*=(.45+.55*cav(h,7))[...,None]
    save('mauer',c*.85,h,6,np.clip(.86-.15*(1-b)+.1*f,0,1),q=80)
def floor():
    b,i,d=bricks(111,5,4,.003,.009);v=rng(112).random((400,3))[i];g=noise(M,2,2,400,113);f=noise(M,1.1,40,512,114)
    cr=ss(0,.008,np.abs(warp(noise(M,2.5,2,40,115),50,116)-.5));cr=np.maximum(cr,(v[...,0]<.6).astype(float));wet=ss(.52,.68,noise(M,2.4,1,30,117))
    h=b*.5+g*.3*b+f*.1-(1-cr)*.25+v[...,1]*.1*b;l=.28+.36*g+.14*(f-.5)+.2*(v[...,1]-.5)
    c=mixc([.26,.25,.26],[.54,.5,.46],np.clip(l*1.25,0,1))*(.62+.38*b)[...,None]*(.6+.4*cr)[...,None];c=mixc(c,c*.6,wet*.8);c*=(.4+.6*cav(h,7))[...,None]
    save('boden',c*.9,h,5.5,np.clip(.82-.5*wet*b+.08*f,0,1),q=80)
def plaster():
    d1,d2,i=worley(M,70,121);e=warp(d2-d1,60,122);cr=ss(0,.03,e);v=rng(123).random(70)[i];g=noise(M,1.8,2,400,124);f=noise(M,1.1,30,512,125)
    h=cr*.35+g*1.+f*.22+v*.2;l=.15+.6*g+.2*(f-.5)+.15*v;c=mixc([.17,.155,.15],[.5,.45,.4],np.clip(l,0,1))*(.5+.5*cr)[...,None]*cav(h,9)[...,None]
    save('grotte',c,h,10,.93,q=80)
for f in (ember,bone,metal,cloth,leather,rock,hide,wood,flesh,wall,floor,plaster): f()
