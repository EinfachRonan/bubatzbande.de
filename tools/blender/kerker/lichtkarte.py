# Lichtkarte: Lücken schließen, Rauschen glätten, als sRGB-Bild mit Faktor speichern
import numpy as np,sys
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt
A=np.load(sys.argv[1]).astype(np.float32);m=A[...,3]>.5;L=np.maximum(A[...,:3],0)
if m.mean()<.05: m=L.sum(2)>0
w=m.astype(np.float32);S=.9
B=np.stack([gf(L[...,i]*w,S)/np.maximum(gf(w,S),1e-4) for i in range(3)],2)
ix=edt(~m,return_distances=False,return_indices=True);B=np.where(m[...,None],B,B[ix[0],ix[1]])
mx=2.2;print('Mittel',B[m].mean(0),'99%',np.percentile(B[m],99));v=np.clip(B/mx,0,1)**(1/2.2);v=np.clip(v*255+np.random.default_rng(1).uniform(-.5,.5,v.shape)+.5,0,255).astype(np.uint8)
Image.fromarray(v[::-1]).save(sys.argv[2],quality=88,method=5)
