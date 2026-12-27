# Texturen fuer die Friedhof-Map (Erntezeit). Alles kachelbar, komplett per Code, keine fremden Bilder.
import numpy as np, cv2, sys, os
from scipy.spatial import cKDTree
OUT=sys.argv[1] if len(sys.argv)>1 else 'tex'
os.makedirs(OUT,exist_ok=True)
R=np.random.default_rng(7)
def noise(n,beta=2.,lo=1,hi=1e9,sx=1,sy=1,seed=0):
    r=np.random.default_rng(seed);fx=np.fft.fftfreq(n)*n*sx;fy=np.fft.fftfreq(n)*n*sy
    k=np.hypot(fx[None],fy[:,None]);a=np.where((k>=lo)&(k<=hi),1/np.maximum(k,1)**(beta/2+.5),0)
    f=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*a).real;f=(f-f.mean())/f.std();return f.astype(np.float32)
def u01(f,k=2.2): return np.clip(f/k*.5+.5,0,1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def wblur(a,s):
    p=int(s*3)+2;b=cv2.copyMakeBorder(a.astype(np.float32),p,p,p,p,cv2.BORDER_WRAP);return cv2.GaussianBlur(b,(0,0),s)[p:-p,p:-p]
def worley(n,cnt,seed,k=2,wx=None,wy=None,jit=None):
    r=np.random.default_rng(seed);p=r.random((cnt,2))*n if jit is None else jit
    y,x=np.mgrid[0:n,0:n].astype(np.float64);x=x+(0 if wx is None else wx);y=y+(0 if wy is None else wy)
    d,i=cKDTree(p%n,boxsize=n).query(np.stack([x%n,y%n],-1).reshape(-1,2)%n,k=k,workers=2)
    return d.reshape(n,n,k).astype(np.float32),i.reshape(n,n,k)
def mix(a,b,t): return a+(b-a)*t[...,None]
C=lambda h:np.array([int(h[i:i+2],16)/255 for i in (1,3,5)],np.float32)
def save(name,col,h,rough,strength,metal=0,s2=512):
    # h in Pixelhoehe
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*strength;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*strength
    l=np.sqrt(dx*dx+dy*dy+1);nrm=np.stack([-dx/l,dy/l,1/l],-1)*.5+.5
    ao=np.clip(1-np.maximum(wblur(h,6)-h,0)*.22*strength-np.maximum(wblur(h,18)-h,0)*.10*strength,.25,1)
    orm=np.stack([ao,np.clip(rough,0.04,1)*np.ones_like(h),np.ones_like(h)*metal],-1)
    col=np.clip(col*(.55+.45*ao[...,None]),0,1)
    w=lambda f,a,q:cv2.imwrite(f'{OUT}/{f}.webp',(a[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
    w(f'fh-{name}-farbe',col,80);w(f'fh-{name}-normal',nrm,78);w(f'fh-{name}-orm',cv2.resize(orm.astype(np.float32),(s2,s2),interpolation=cv2.INTER_AREA),76)

def mauer():
    n=1024;wx=noise(n,2.4,2,40,seed=1)*3.2+noise(n,1.2,20,200,seed=2)*1.0;wy=noise(n,2.4,2,40,seed=3)*3.2+noise(n,1.2,20,200,seed=4)*1.0
    y,x=np.mgrid[0:n,0:n].astype(np.float32);X=(x+wx)%n;Y=(y+wy)%n
    hs=np.array([88,64,110,72,96,60,104,78,92,70,102,88]);hs=hs*n/hs.sum();ys=np.r_[0,np.cumsum(hs)]
    H=np.zeros((n,n),np.float32);ID=np.zeros((n,n),int);D=np.zeros((n,n),np.float32);k=0
    for r in range(len(hs)):
        m=(Y>=ys[r])&(Y<ys[r+1]);ws=[]
        while sum(ws)<n: ws.append(R.uniform(.9,2.3)*hs[r])
        ws=np.array(ws)*n/sum(ws);xs=np.r_[0,np.cumsum(ws)];off=R.uniform(0,n);xx=(X+off)%n;c=np.clip(np.searchsorted(xs,xx,side='right')-1,0,len(ws)-1)
        d=np.minimum(np.minimum(xx-xs[c],xs[c+1]-xx),np.minimum(Y-ys[r],ys[r+1]-Y))
        # runde Ecken
        ex=np.minimum(xx-xs[c],xs[c+1]-xx);ey=np.minimum(Y-ys[r],ys[r+1]-Y);rr=20.;q=np.hypot(np.maximum(rr-ex,0),np.maximum(rr-ey,0));d=np.where((ex<rr)&(ey<rr),rr-q,d)
        D[m]=d[m];ID[m]=(k+c)[m];k+=len(ws)
    e=ss(4.5,17,D);rnd=R.random((k,4)).astype(np.float32)
    face=noise(n,2.0,4,300,seed=5)*1.8+noise(n,.8,60,400,seed=6)*.7
    H=e*(9+rnd[ID,0]*6)+face*e+(1-e)*noise(n,.8,60,400,seed=7)*.8
    pits,_=worley(n,2600,8);H-=np.clip(3.2-pits[...,0],0,3)*e*.8
    base=mix(C('#8b8578')[None,None],C('#6f6c66'),rnd[ID,1]);base=mix(base,C('#9b8a6c'),ss(.62,1,rnd[ID,2])*.7);base=mix(base,C('#5a5652'),ss(.75,1,rnd[ID,3])*.7)
    col=base*(1+.10*face[...,None]*.6)*(1+.09*noise(n,1.6,3,60,seed=9)[...,None])
    mort=C('#a09a8a')*(1+.09*noise(n,.7,40,400,seed=10)[...,None]);col=mix(mort*.78,col,e)
    dirt=ss(.2,1.7,noise(n,2.2,1,30,sx=.5,sy=2.2,seed=11));col=mix(col,C('#3b3833'),dirt*.5)
    moss=ss(.55,1.5,noise(n,1.9,2,120,seed=12)+(1-e)*.7);col=mix(col,C('#4c5530'),moss*.6);H+=moss*1.2
    li,_=worley(n,240,13,wx=noise(n,1.5,8,120,seed=14)*7);L=ss(9,4,li[...,0])*ss(-.2,.8,noise(n,2,2,20,seed=15));col=mix(col,C('#b4b29a'),L*.55)
    save('mauer',col,H,.86+.1*(1-e)-.08*dirt,.55)
def stein():
    n=1024;f=noise(n,2.1,3,400,seed=21);g=noise(n,.9,60,480,seed=22);H=f*1.4+g*.8
    p,_=worley(n,1500,23);H-=np.clip(4-p[...,0],0,4)*.9
    col=mix(C('#8f8c84')[None,None]*np.ones((n,n,1),np.float32),C('#75736e'),u01(noise(n,2,2,60,seed=24)));col*=1+.06*g[...,None]
    st=ss(.0,1.6,noise(n,2.0,2,200,sx=1,sy=6,seed=25));col=mix(col,C('#3a3935'),st*.42)
    mo=ss(.7,1.7,noise(n,1.8,2,160,seed=26));col=mix(col,C('#525b36'),mo*.55);H+=mo
    wx=noise(n,1.4,8,160,seed=27)*6
    for s,c,cc,r in((28,170,'#b9b7a2',15),(29,60,'#a8803c',10),(30,90,'#8d9a86',18)):
        li,i=worley(n,c,s,wx=wx,wy=np.roll(wx,300,0));rr=r*(.5+np.random.default_rng(s).random(c)[i[...,0]]);L=ss(rr,rr*.6,li[...,0]);col=mix(col,C(cc),L*.55);H+=L*.9
    save('stein',col,H,.82+.08*u01(g)-.1*st,.62)
def schiefer():
    n=1024;rows=12;rh=n/rows;w=noise(n,2,2,60,seed=41);y,x=np.mgrid[0:n,0:n].astype(np.float32);X=x+w*2;H=np.zeros((n,n),np.float32);tone=np.zeros((n,n),np.float32);gap=np.zeros((n,n),np.float32)
    for r in range(rows):
        c=14;cw=n/c;off=(r%2)*cw/2;xx=(X+off)%n;i=(xx//cw).astype(int)%c;q=np.random.default_rng(400+r).random((c,3)).astype(np.float32)
        yy=(y-r*rh-(q[i,0]-.5)*9)%n;m=yy<rh
        t=yy/rh;ex=np.minimum(xx%cw,cw-xx%cw);h=t*9+q[i,1]*3-ss(5,0,ex)*7+(q[i,2]-.5)*(xx%cw-cw/2)*.06
        H[m]=h[m];tone[m]=q[i,1][m];gap[m]=(ss(3.5,0,ex)+ss(.06,0,t))[m]
    g=noise(n,1.2,20,400,seed=42);H+=g*.6
    col=mix(C('#3c4048')[None,None],C('#565a62'),tone)*(1+.08*g[...,None]);col=mix(col,C('#5e5348'),ss(.8,1,tone)*.5);col=mix(col,C('#15161a'),np.clip(gap,0,1)*.8)
    mo=ss(.7,1.7,noise(n,1.9,2,150,seed=43));col=mix(col,C('#474f2e'),mo*.5);H+=mo*2
    save('schiefer',col,H,.62+.25*mo+.08*u01(g),.75)
def rinde():
    n=512;w=noise(n,2,2,40,seed=51)*8;f=noise(n,1.7,3,200,sx=1,sy=6,seed=52);f=np.take_along_axis(f,((np.arange(n)[None]+w).astype(int))%n,1)
    r=1-np.abs(f)/1.2;H=-np.clip(r,0,1)**2*9+noise(n,1,30,250,seed=53)*.8
    k=ss(-7,0,H);col=mix(C('#1e1915')[None,None],C('#6a5f52'),k)*(1+.1*noise(n,1.2,10,250,seed=54)[...,None]);mo=ss(.5,1.6,noise(n,2,2,60,seed=55));col=mix(col,C('#4d5731'),mo*.55)
    save('rinde',col,H,.93,.9,s2=256)
def holz():
    n=1024;c=7;cw=n/c;y,x=np.mgrid[0:n,0:n].astype(np.float32);i=(x//cw).astype(int);q=np.random.default_rng(61).random((c,4)).astype(np.float32);ex=np.minimum(x%cw,cw-x%cw)
    g=np.stack([np.roll(noise(n,1.5,3,900,sx=1,sy=22,seed=62),int(s*n),0) for s in q[:,0]],0);gr=np.take_along_axis(g,i[None],0)[0]
    H=ss(0,7,ex)*7+gr*1.3+q[i,1]*4;kn,ki=worley(n,16,63);K=ss(20,4,kn[...,0]*(1+.12*gr));H-=K*3
    col=mix(C('#6d5f4e')[None,None],C('#4d4236'),q[i,2]);col=mix(col,C('#7d776b'),ss(-.2,1.6,noise(n,2,2,60,sy=3.3,seed=64))*.6)*(1+.15*gr[...,None]);col=mix(col,C('#251d16'),K*.8);col=mix(col,C('#120e0b'),ss(4,0,ex))
    save('holz',col,H,.84+.06*gr*.3,.75)
def strokes(img,hm,n,cnt,cols,ln,th,seed,zb,ang=None):
    r=np.random.default_rng(seed)
    for k in range(cnt):
        x,y=r.random(2)*n;a=r.uniform(0,6.283);l=r.uniform(*ln);b=r.uniform(-.7,.7);c=cols[r.integers(len(cols))]*r.uniform(.7,1.25);t=int(r.integers(th[0],th[1]+1))
        P=[(x,y)]
        for s in range(3):P.append((P[-1][0]+np.cos(a+b*s)*l/3,P[-1][1]+np.sin(a+b*s)*l/3))
        P=np.array(P);z=zb+k/cnt*4
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                Q=P+[ox,oy]
                if Q[:,0].max()<-4 or Q[:,0].min()>n+4 or Q[:,1].max()<-4 or Q[:,1].min()>n+4:continue
                q=np.round(Q*16).astype(np.int32)[:,None];cv2.polylines(img,[q],False,c.tolist(),t,cv2.LINE_AA,4);cv2.polylines(hm,[q],False,float(z),t,cv2.LINE_AA,4)
def gras():
    n=1024;col=(mix(C('#2f2a1c')[None,None]*np.ones((n,n,1),np.float32),C('#3d3a22'),u01(noise(n,1.6,3,200,seed=71)))).astype(np.float32).copy();H=noise(n,1.8,4,200,seed=72).copy()
    G=[C(h) for h in('#3b4a22','#4a5828','#5a6330','#33421f','#6b6a3a','#77704a')]
    strokes(col,H,n,9000,[g*.6 for g in G],(14,34),(1,2),73,2);strokes(col,H,n,9000,G,(14,40),(1,2),74,5)
    strokes(col,H,n,700,[C('#8a7d55'),C('#776a48')],(16,44),(1,1),75,9)
    r=np.random.default_rng(76)
    for k in range(150):
        x,y=r.random(2)*n;a=r.uniform(0,360);s=r.uniform(7,14);c=(C(['#6b3d1c','#7d4e22','#54301a','#8a6a2c'][k%4])*r.uniform(.7,1.1))
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                if -20<x+ox<n+20 and -20<y+oy<n+20:
                    ce=(int(x+ox),int(y+oy));cv2.ellipse(col,ce,(int(s),int(s*.55)),a,0,360,c.tolist(),-1,cv2.LINE_AA);cv2.ellipse(H,ce,(int(s),int(s*.55)),a,0,360,11.,-1,cv2.LINE_AA)
                    d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])*s;cv2.line(col,(int(ce[0]-d[0]),int(ce[1]-d[1])),(int(ce[0]+d[0]),int(ce[1]+d[1])),(c*.6).tolist(),1,cv2.LINE_AA)
    save('gras',col,wblur(H,.7),.92,.38)
def weg():
    n=1024;H=noise(n,1.9,3,120,seed=81)*2.2;col=mix(C('#4a4034')[None,None]*np.ones((n,n,1),np.float32),C('#5f5444'),u01(noise(n,1.6,2,200,seed=82)));col=col*(1+.07*noise(n,.6,80,500,seed=83)[...,None])
    for cnt,rad,seed,hh in((9000,5.0,84,3),(1600,11,85,5.5),(230,20,86,8)):
        w=noise(n,1.4,10,160,seed=seed+20)*rad*.18;d,i=worley(n,cnt,seed,wx=w,wy=np.roll(w,200,1));q=np.random.default_rng(seed).random((cnt,3)).astype(np.float32)[i[...,0]]
        r=np.minimum(rad*(.45+.55*q[...,0]),(d[...,1]+d[...,0])*.47)*(q[...,2]>.35);t=np.clip(1-(d[...,0]/np.maximum(r,1e-3))**2,0,1);m=ss(0,.12,t);H=H*(1-m)+m*(H*.4+np.sqrt(t)*hh*(.6+q[...,0]*.6)+1)
        c=mix(C('#7a756a'),C('#948973'),q[...,1]);c=mix(c,C('#56524c'),ss(.7,1,q[...,0]));col=mix(col,c*(1+.06*noise(n,.8,50,500,seed=seed+9)[...,None]),m)
    save('weg',col,H,.88,.6)
def erde():
    n=512;d,i=worley(n,700,91,wx=noise(n,1.5,5,90,seed=92)*4);q=np.random.default_rng(91).random(700).astype(np.float32)[i[...,0]];H=np.sqrt(np.clip(1-(d[...,0]/(9+8*q))**2,0,1))*7*q+noise(n,1.4,4,250,seed=93)*2
    col=mix(C('#2b2119')[None,None],C('#4c3b2b'),u01(H,9))*(1+.08*noise(n,.8,20,250,seed=94)[...,None]);save('erde',col,H,.95,.7,s2=256)
def karte(name,rgba,q=88): cv2.imwrite(f'{OUT}/fh-{name}.webp',np.dstack([rgba[...,2::-1],rgba[...,3:]]),[cv2.IMWRITE_WEBP_QUALITY,q])
def bleed(rgb,a):
    m=(a>8).astype(np.float32)
    for s in(2,5,14,40):
        w=cv2.GaussianBlur(m,(0,0),s);b=cv2.GaussianBlur(rgb*m[...,None],(0,0),s)/np.maximum(w,1e-4)[...,None];k=((m==0)&(w>1e-3));rgb=np.where(k[...,None],b,rgb);m=np.where(k,1,m)
    return rgb
def nadel():
    # Fichtenast: Stamm links Mitte, zeigt nach rechts, 1024x512
    W,Hh=1024,512;im=np.zeros((Hh,W,3),np.float32);a=np.zeros((Hh,W),np.float32);r=np.random.default_rng(101)
    def ln(p,q,c,t):
        P=(np.array([p,q])*16).round().astype(np.int32);cv2.line(im,tuple(map(int,P[0])),tuple(map(int,P[1])),c.tolist(),t,cv2.LINE_AA,4);cv2.line(a,tuple(map(int,P[0])),tuple(map(int,P[1])),255,t,cv2.LINE_AA,4)
    G=[C(h)*255 for h in('#2c3d22','#384c26','#46592e','#24341c','#566838')]
    def twig(p,ang,L,dep,w):
        s=np.array(p,float);st=6;N=max(2,int(L/st))
        pts=[s.copy()]
        for i in range(N):
            ang+=r.normal(0,.03);s=s+np.array([np.cos(ang),np.sin(ang)])*st;pts.append(s.copy())
        for i in range(N): ln(pts[i],pts[i+1],C('#3a2c1e')*255*r.uniform(.8,1.2),max(1,int(w*(1-i/N))))
        if dep>0:
            for i in range(3 if dep>1 else 2,N,6 if dep>1 else 6):
                t=i/N;lr=(1-t)**.75*L*(.34 if dep>1 else .30)*r.uniform(.75,1.15)
                for sd in(-1,1):
                    if lr>14: twig(pts[i],ang+sd*r.uniform(.75,1.0),lr,dep-1,w*.5)
        for i in range(N):
            for sd in(-1,1):
                for _ in range(3):
                    q=pts[i]+(pts[i+1]-pts[i])*r.random();an=ang+sd*r.uniform(.45,1.05);l=r.uniform(9,17);ln(q,q+np.array([np.cos(an),np.sin(an)])*l,G[r.integers(5)]*r.uniform(.75,1.2),1 if r.random()<.6 else 2)
    twig((6,Hh/2),0,960,2,9)
    a=np.clip(a*1.25,0,255);im=bleed(im,a);karte('nadel',np.dstack([np.clip(im,0,255),a]).astype(np.uint8))
def efeu():
    n=512;im=np.zeros((n,n,3),np.float32);a=np.zeros((n,n),np.float32);r=np.random.default_rng(111)
    shp=np.array([(0,-1),(.28,-.45),(.95,-.35),(.55,.1),(.6,.65),(.15,.45),(0,.75),(-.15,.45),(-.6,.65),(-.55,.1),(-.95,-.35),(-.28,-.45)])
    for k in range(330):
        t=k/330;x=n/2+r.normal(0,.19)*n;y=n*(.08+r.random()*.84);s=r.uniform(16,31)
        if not(s<x<n-s and s<y<n-s) or abs(x-n/2)>n*.44*np.sin(np.pi*np.clip(y/n,.12,.9))**.5+10:continue
        an=r.uniform(-.8,.8)+np.pi;ca,sa=np.cos(an),np.sin(an);P=shp*s@np.array([[ca,sa],[-sa,ca]])+[x,y];c=C(['#2c3d1c','#3a4c22','#48582b','#24341a','#5b4a28'][min(4,int(r.random()*4.3))])*255*(.45+.65*t)*r.uniform(.85,1.15)
        q=(P*16).round().astype(np.int32);cv2.fillPoly(im,[q],c.tolist(),cv2.LINE_AA,4);cv2.fillPoly(a,[q],255,cv2.LINE_AA,4)
        for j in(0,2,10):cv2.line(im,(int(x),int(y)),tuple(P[j].astype(int).tolist()),np.minimum(c*1.45,255).tolist(),1,cv2.LINE_AA)
    im=bleed(im,a);karte('efeu',np.dstack([np.clip(im,0,255),a]).astype(np.uint8))
def fenster():
    # Bleiglas: Spitzbogen-Bahn mit Rauten, Medaillons und Bordueren (eigenes Muster)
    W,Hh=512,1024;y,x=np.mgrid[0:Hh,0:W].astype(np.float32);r=np.random.default_rng(121);u=(x-W/2)/64;v=y/64
    a=u+v*.62;b=u-v*.62;ia=np.floor(a).astype(int);ib=np.floor(b).astype(int);da=np.minimum(a%1,1-a%1);db=np.minimum(b%1,1-b%1);d=np.minimum(da,db)*50
    pal=[C(h) for h in('#7a1420','#16306e','#b07a18','#1d5a3a','#c9b98a','#4a2060','#a8471a','#2a5a86')]
    idx=((ia*7+ib*13)%4);tab=np.array([pal[4],pal[7],pal[4],pal[2]]);rn=r.random((64,64))[ia%64,ib%64];col=tab[idx]*(.72+.5*rn[...,None]).astype(np.float32)
    bx=np.minimum(x,W-1-x);bo=bx<58;seg=np.floor(y/52).astype(int);bc=np.array([pal[0],pal[1]])[seg%2]*(.75+.5*r.random(64)[seg%64])[...,None];col=np.where(bo[...,None],bc,col);d=np.where(bo,np.minimum(np.minimum(y%52,52-y%52),np.minimum(bx,58-bx)),np.minimum(d,bx-58))
    for cy,cc in((230,0),(520,1),(810,0)):
        rr=np.hypot(x-W/2,y-cy);an=np.arctan2(y-cy,x-W/2);k=np.floor(an/(np.pi/4)+.0).astype(int);pt=np.minimum((an/(np.pi/4))%1,1-(an/(np.pi/4))%1)*np.pi/4*rr
        rose=62+34*np.abs(np.cos(an*4));
        for rad0,rad1,c in((108,142,None),(30,108,1),(0,30,2)):
            m=(rr>=rad0)&(rr<rad1)
            if c is None: cl=np.array([pal[0],pal[2]])[(k+cc)%2]*(.8+.4*r.random(8)[k%8])[...,None]
            elif c==1: cl=np.where((rr<rose)[...,None],pal[2+cc*4]*1.1,pal[1] if cc==0 else pal[3])*(.75+.4*r.random(8)[k%8])[...,None]
            else: cl=np.ones((Hh,W,3),np.float32)*pal[0 if cc else 4]
            dd=np.minimum(rr-rad0,rad1-rr) if rad0>0 else rad1-rr
            if c!=2: dd=np.minimum(dd,pt)
            if c==1: dd=np.minimum(dd,np.abs(rr-rose)*.8)
            col=np.where(m[...,None],cl,col);d=np.where(m,dd,d)
        ed=np.abs(rr-142);d=np.minimum(d,ed)
    g=noise(1024,1.6,3,200,seed=122)[:, :512];col=col*(1+.13*g[...,None]);lead=ss(5,2.6,d);col=mix(np.clip(col,0,1),C('#0b0b0c'),lead)
    cv2.imwrite(f'{OUT}/fh-glas.webp',(np.clip(col,0,1)[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82])
def schrift():
    # 4x4 eingemeisselte Inschriften (weisse Flaeche = kein Effekt, dunkel = Kerbe) mit Lichtkante, als RGBA
    from PIL import Image,ImageDraw,ImageFont
    import glob
    fs=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if any(k in f for k in('LiberationSerif-Bold.','DejaVuSerif-Bold.','Tinos-Bold.','Caladea-Bold.','EBGaramond','Gelasio-Bold.'))];F=sorted(fs,key=lambda f:'Liberation' not in f)[0]
    N=['Heinrich Moosbacher|1841 – 1902','Agathe Krähwinkel|1866 – 1931','Familie Dornfelder|1879','Korbinian Rübsam|1850 – 1917','Walburga Steinöl|1838 – 1899','Ottokar Ackermann|1871 – 1944','Zenzi Haferkamp|1890 – 1912','Hier ruht|Bauer Knoll|† 1888','Emmerich Sensenmayr|1829 – 1901','Ludwina Gruber|1855 – 1923','Unvergessen|1884 – 1919','Balthasar Kuhn|1844 – 1908','Theres Wiesentau|1861 – 1937','Ruhe sanft|1873 – 1940','Jakob Rabenalt|1832 – 1896','Er hat gut|geerntet|1859 – 1926']
    S=1024;m=Image.new('L',(S,S),0);D=ImageDraw.Draw(m)
    for i,t in enumerate(N):
        L=t.split('|');cx=(i%4)*256+128;cy=(i//4)*256;q=[]
        for l in L:
            w=l.split(' ');q+= [' '.join(w[:-1]),w[-1]] if len(l)>13 and '–' not in l else [l]
        D.line([(cx,cy+22),(cx,cy+74)],fill=255,width=9);D.line([(cx-17,cy+38),(cx+17,cy+38)],fill=255,width=9)
        y=cy+92
        for l in q:
            s=40
            while ImageFont.truetype(F,s).getlength(l)>226:s-=1
            f=ImageFont.truetype(F,s);D.text((cx,y),l,font=f,fill=255,anchor='mt');y+=s+8
    a=np.asarray(m,np.float32)/255;wear=ss(-1.6,-.2,noise(S,1.6,4,200,seed=131));a=a*(.72+.28*wear);hi=np.clip(np.roll(np.roll(a,2,0),2,1)-a,0,1)
    al=np.clip(a*.97+hi*.55,0,1);c=np.where((hi>a*.5)[...,None],C('#c9c5b8')*255,C('#1c1a17')*255);karte('schrift',np.dstack([c,al*255]).astype(np.uint8),86)
fns=dict(mauer=mauer,stein=stein,schiefer=schiefer,rinde=rinde,holz=holz,gras=gras,weg=weg,erde=erde,nadel=nadel,efeu=efeu,fenster=fenster,schrift=schrift)
for k in (sys.argv[2].split(',') if len(sys.argv)>2 else fns): fns[k]();print(k,flush=True)
