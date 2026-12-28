# KERKERZEIT – kachelbare PBR-Texturen (Farbe, Normal, ORM) komplett gerechnet. Stil: geschnitzt, glatt, matt, wie bei Vesper und Cantor.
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
# ---- Figuren: Grauwerte um ~0.85, die Farbe kommt aus den Vertexfarben ----
def glatt(name,s,rough,metal=0.,fleck=.16,ader=.0,strich=0.,n=2.2):
    """ruhige Oberfläche: weiche Flecken, wenige feine Adern, kaum Körnung"""
    g=noise(N,2.6,1,60,s);k=noise(N,2.,6,120,s+1);h=g*.5+k*.3;c=.84+fleck*(g-.5)*2+fleck*.5*(k-.5)
    if ader: a=np.abs(warp(noise(N,2.4,2,30,s+2),40,s+3)-.5);v=ss(0,.02,a);h=h+v*.12;c=c*(1-ader*(1-v))
    if strich: f=noise(N,1.6,3,220,s+4,7,.4);h=h+f*strich;c=c+(f-.5)*strich*.9
    c=np.clip(c,0,1);w=ss(.55,.8,g)[...,None];col=mixc([1,.985,.96],[.95,.93,.98],w)*c[...,None];save(name,col,h,n,np.clip(rough+.22*(k-.5),0,1),metal,ao=np.ones((N,N)),q=80)
def holz():
    g=noise(N,1.7,2,160,61,6,.35);r=np.sin(noise(N,2.3,1,14,62,4,.5)*26)*.5+.5;h=r*.25+g*.35;c=.78+.09*r+.2*(g-.5);save('holz',mixc([.9,.86,.84],[1,.98,.95],r)*c[...,None],h,2.6,.55+.2*g,ao=np.ones((N,N)),q=80)
def fels():
    g=noise(N,2.2,2,120,44);k=noise(N,1.4,16,220,45);h=g*.7+k*.12;c=.7+.34*(g-.5)+.1*(k-.5);save('fels',c,h,3.4,.82,ao=np.ones((N,N)),q=80)
def glut():
    g=noise(N,2.3,1,40,47);r=np.abs(np.sin(warp(noise(N,2.4,1,10,48),60,49)*22));e=np.clip(ss(.35,.75,g)*.7+(1-r)**3*.6,0,1)
    im=np.stack([np.clip(e*1.35,0,1),np.clip(e*1.05-.16,0,1),np.clip(e*.95-.5,0,1)],2);Image.fromarray((im*255).astype(np.uint8)).save(f'{OUT}/glut-e.webp',quality=84,method=5)
# ---- Umgebung: echte Farben, 1024 ----
M=1024
def bricks(seed,rows,cols,gap,bev):
    r=rng(seed);y,x=np.mgrid[0:M,0:M]/M
    x=(x+(noise(M,2.6,2,30,seed+1)-.5)*.012)%1;y=(y+(noise(M,2.6,2,30,seed+2)-.5)*.01)%1
    row=np.minimum((y*rows).astype(int),rows-1);fy=y*rows-row;dist=np.minimum(fy,1-fy)/rows;idn=np.zeros((M,M),int);dx=np.zeros((M,M))
    for k in range(rows):
        w=r.uniform(.7,1.3,cols);e=np.concatenate([[0],np.cumsum(w)/w.sum()]);s=r.random();m=row==k;xx=(x[m]+s)%1
        c=np.clip(np.searchsorted(e,xx,side='right')-1,0,cols-1);dx[m]=np.minimum(xx-e[c],e[c+1]-xx);idn[m]=k*cols+c
    d=np.minimum(dist,dx);return ss(gap,gap+bev,d),idn,d
def mauer():
    b,i,d=bricks(101,6,3,.004,.02);v=rng(102).random((400,3))[i];g=noise(M,2.4,2,120,103);k=noise(M,1.8,12,300,104)
    h=b*.7+g*.22*b+k*.05+v[...,0]*.1*b;c=mixc([.47,.42,.43],[.66,.6,.55],v[...,1]);c=mixc(c,[.42,.35,.42],(v[...,2]>.8)*.55);c=c*(.84+.32*g+.1*(k-.5))[...,None]
    rand=ss(.02,.05,d);c=mixc(np.minimum(c*1.16,1),c,rand);c=mixc([.37,.315,.335],c,b);save('mauer',c*.9,h,2.7,np.clip(.8-.08*b+.1*(g-.5),0,1),q=80)
def boden():
    y,x=np.mgrid[0:M,0:M]/M;K=4;u=x*K%1-.5;v=y*K%1-.5;ix=(x*K).astype(int);iy=(y*K).astype(int);d=.5-np.maximum(np.abs(u),np.abs(v));b=ss(.012,.045,d);w=rng(112).random((K,K,3))[iy,ix];g=noise(M,2.4,2,140,113);k=noise(M,1.7,14,300,114)
    dk=((ix+iy)%2)==0;c=np.where(dk[...,None],np.array([.25,.2,.27]),np.array([.55,.49,.45]));c=c*(.82+.3*g+.22*(w[...,:1][...,0]-.5)+.1*(k-.5))[...,None];r=np.hypot(u,v);t=np.arctan2(v,u);R=ss(.34,.332,r)
    mond=np.clip(ss(.215,.207,r)-ss(.182,.174,np.hypot(u-.085,v)),0,1);blatt=ss(.0,.012,.235*np.abs(np.cos(t*4))**.7-r*.98)*ss(.03,.04,r);rg=np.clip(ss(.30,.294,r)-ss(.272,.266,r),0,1)
    wh=((ix//2+iy//2)%2)==0;mot=np.where(wh,mond,blatt)*1.;mot=np.maximum(mot,rg)*dk*R;c=mixc(c,np.array([.66,.52,.3])*(.86+.24*g)[...,None],mot*.9);c=mixc([.13,.1,.13],c,b)
    h=b*.55+g*.16*b+k*.04-mot*.05+w[...,1]*.07*b;save('boden',c*.92,h,4.2,np.clip(.62-.16*mot+.14*(g-.5)+.12*(1-b),0,1),q=80)
def grotte():
    # Nachthimmel-Gewölbe: tiefblauer Putz mit goldenen Sternen
    y,x=np.mgrid[0:M,0:M]/M;g=noise(M,2.4,1,60,123);k=noise(M,1.6,10,260,124);c=mixc([.075,.085,.17],[.13,.12,.24],np.clip(g*1.2-.1,0,1))*(.86+.28*k)[...,None];h=g*.4+k*.08;st=np.zeros((M,M));r=rng(125);P=[]
    while len(P)<26:
        p=r.random(2)
        if all(np.hypot(*((p-q+.5)%1-.5))>.13 for q in P): P.append(p)
    for n_,p in enumerate(P):
        u=(x-p[0]+.5)%1-.5;v=(y-p[1]+.5)%1-.5;s=r.uniform(.011,.02);q=np.hypot(u,v);t=np.arctan2(v,u)+n_;e=s*(.42+.58*np.abs(np.cos(t*2.5))**5);st=np.maximum(st,ss(.0015,-.0015,q-e))
    c=mixc(c,np.array([.82,.64,.34]),st*.95);save('grotte',c,h+st*.04,3.,np.clip(.85-.4*st,0,1),q=82)
if __name__=='__main__':
    glatt('feder',11,.7,fleck=.13,ader=.12,n=.8);glatt('schale',21,.36,fleck=.1,n=.45);glatt('metall',31,.32,1.,fleck=.1,strich=.12,n=.6);glatt('stoff',41,.9,fleck=.14,n=1.6);glatt('leder',51,.62,fleck=.18,ader=.1,n=1.2);glatt('bein',71,.5,fleck=.1,strich=.12,n=.9)
    for f in (holz,fels,glut,mauer,boden,grotte): f()
