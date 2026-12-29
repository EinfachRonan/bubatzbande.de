# Untergrund der Oberwelt, gemalt statt fotografiert: Gras, Weg (runde Platten), Laubstreu. Aufruf: python3 bodentex.py <ausgabeordner>
import sys;from tex import *
def stufen(g,n,weich=.18):
    """weiche Farbflächen wie mit dem breiten Pinsel"""
    t=g*n;i=np.floor(t);f=t-i;return (i+ss(.5-weich,.5+weich,f))/n
def bild(n,c,q=84): Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(f'{OUT}/{n}-f.webp',quality=q,method=5)
def gras():
    g=np.clip((noise(M,3.0,2,18,201)-.5)*1.5+.5,0,1);k=np.clip((noise(M,2.6,8,46,202)-.5)*1.5+.5,0,1);c=mixc([.60,.72,.52],[.98,.99,.74],stufen(g*.62+k*.38,4,.3))
    r=rng(203)
    for _ in range(420):
        px,py=r.integers(M),r.integers(M);l=int(r.uniform(9,19));w=r.uniform(-.5,.5);R_=l+3;jj,ii=np.mgrid[-R_:R_+1,-R_:R_+1];m=np.zeros(ii.shape)
        for a in(w-.5,w,w+.5): u=(ii*np.sin(a)-jj*np.cos(a))/l;v=(ii*np.cos(a)+jj*np.sin(a))/l;m=np.maximum(m,ss(.03,-.03,np.abs(v)-.12*(1-u))*(u>0)*(u<1))
        Y,X=(py+jj)%M,(px+ii)%M;c[Y,X]*=(1+(.13 if r.random()>.45 else -.13)*m)[...,None]
    bild('gras',c*.92)
def weg():
    a,b,i=worley(M,70,231);r=rng(212).random((70,3))[i];g=noise(M,3.0,2,24,213);d=gf(b-a,5,mode='wrap')+(noise(M,2.4,6,60,214)-.5)*.004;st=ss(.010,.021,d);kup=ss(.012,.085,d)
    c=mixc([.60,.57,.56],[.86,.80,.70],r[...,1])*(.90+.10*r[...,0:1]);c=c*(.80+.20*kup+.16*(stufen(g,4)-.5))[...,None]
    y,x=np.mgrid[0:M,0:M];licht=gf(st,3,mode='wrap');kante=np.clip(np.roll(licht,(-5,-5),(0,1))-np.roll(licht,(5,5),(0,1)),-1,1);c=c*(1+.16*kante*st)[...,None]
    fuge=mixc([.36,.37,.38],[.46,.46,.42],g);c=mixc(fuge,c,st);save('weg',c*.95,kup*.8+g*.06,2.0,.88,q=84)
def laub():
    r=rng(221);e=np.clip((noise(M,3.0,2,18,222)-.5)*1.5+.5,0,1);im=mixc([.26,.17,.10],[.38,.25,.13],stufen(e,4,.3))
    F=np.array([(.80,.36,.08),(.90,.54,.12),(.68,.22,.08),(.62,.52,.14),(.86,.44,.10)])
    for n in range(190):
        px,py,w,l=r.random(),r.random(),r.uniform(0,6.283),r.uniform(.036,.056);R_=int(l*M*1.2)+4;cx,cy=int(px*M),int(py*M);jj,ii=np.mgrid[-R_:R_+1,-R_:R_+1];u=(ii*np.cos(w)+jj*np.sin(w))/M/l;v=(-ii*np.sin(w)+jj*np.cos(w))/M/l
        f=lambda dv,s:ss(s,-s,np.abs(v+dv)-.52*np.clip(1-u*u,0,1)**.7*(1-.22*u));m=f(0,.03);sh=f(.10,.10)*.35;c=F[r.integers(5)]*r.uniform(.82,1.10)*(1+.10*np.tanh(v*9)-.20*ss(.045,.0,np.abs(v))*(np.abs(u)<.8))[...,None];Y_,X_=(cy+jj)%M,(cx+ii)%M;z=im[Y_,X_]*(1-sh[...,None]);im[Y_,X_]=z*(1-m[...,None])+c*m[...,None]
    bild('laub',im)
gras();weg();laub()
