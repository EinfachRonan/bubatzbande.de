# Untergrund der Oberwelt: Gras, Weg (Pflaster in Erde), Laubstreu. Aufruf: python3 bodentex.py <ausgabeordner>
import sys;from tex import *
def gras():
    g=noise(M,2.2,2,120,201);f=noise(M,1.3,20,340,202,1.6,.7);p=noise(M,2.5,1,20,203);c=mixc([.62,.66,.50],[1.,.98,.72],np.clip(p*1.3-.15,0,1))*(.62+.34*g+.42*(f-.5)+.2)[...,None];Image.fromarray((np.clip(c*.86,0,1)*255).astype(np.uint8)).save(f'{OUT}/gras-f.webp',quality=80,method=5)
def weg():
    a,b,i=worley(M,150,211);r=rng(212).random((150,3))[i];g=noise(M,2.4,2,120,213);k=noise(M,1.6,14,300,214);d=b-a;da=r[...,0]>.30;st=ss(.006,.03,d)*da;c=mixc([.47,.42,.37],[.66,.59,.50],r[...,1])*(.84+.3*g+.12*(k-.5))[...,None];erde=mixc([.36,.27,.18],[.50,.39,.26],g)*(.86+.3*k)[...,None];c=mixc(erde,c,st);h=st*(.55+.2*r[...,2])+g*.2+k*.07;dun=ss(.0,.012,d)*.35+.65;c=np.where(da[...,None],c*dun[...,None],c);save('weg',c*.95,h,2.6,.85,q=80)
def laub():
    r=rng(221);im=np.zeros((M,M,3));e=noise(M,2.2,2,120,222);im[:]=mixc([.15,.105,.06],[.25,.18,.10],e);y,x=np.mgrid[0:M,0:M]/M
    F=np.array([(.42,.22,.07),(.50,.33,.10),(.34,.15,.06),(.36,.32,.11),(.25,.27,.10),(.46,.27,.12)])
    for n in range(620):
        px,py,w,l=r.random(),r.random(),r.uniform(0,6.283),r.uniform(.028,.055);R_=int(l*M)+3;cx,cy=int(px*M),int(py*M);jj,ii=np.mgrid[-R_:R_+1,-R_:R_+1];u=(ii*np.cos(w)+jj*np.sin(w))/M/l;v=(-ii*np.sin(w)+jj*np.cos(w))/M/l;q=.36*np.clip(1-u*u,0,1)**.8*(1-.25*u);m=ss(.02,-.02,np.abs(v)-q);sh=ss(.12,-.05,np.abs(v+.07)-q)*.45;c=F[r.integers(6)]*r.uniform(.7,1.25)*(1-.35*ss(.05,.0,np.abs(v)))[...,None]*(1+.35*np.sign(v)*.4)[...,None];Y_,X_=(cy+jj)%M,(cx+ii)%M;z=im[Y_,X_]*(1-sh[...,None]);im[Y_,X_]=z*(1-m[...,None])+c*m[...,None]
    Image.fromarray((np.clip(im*1.25,0,1)*255).astype(np.uint8)).save(f'{OUT}/laub-f.webp',quality=80,method=5)
gras();weg();laub()
