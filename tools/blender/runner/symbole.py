# Symbole und Porträts fürs Menü, aus denselben Modellen gerendert (durchsichtiger Hintergrund). Aufruf: python3 symbole.py <ziel-ordner> <name ...>
import sys
from werk import *
import dinge,kobolde
from PIL import Image
Z=sys.argv[1]
for n in sys.argv[2:]:
    leer();kob=n in kobolde.WER;F=kobolde.WER[n]() if kob else dinge.waechter('moos') if n=='waechter' else dinge.WER[n]();o=F.eins();ao_rein(o,.6,.3);sc=bpy.context.scene;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    P=np.array([v.co for v in o.data.vertices]);a,b=P.min(0),P.max(0);c=(a+b)/2;s=max(b-a)*1.32
    if kob: c=np.array([0,0,.84 if n!='funkel' else .92]);s=1.30 if n!='funkel' else 1.5
    if n=='balken': c=np.array([0,0,1.35]);s=1.75
    if n=='waechter': c=np.array([0,-.1,1.22]);s=1.45
    d=Vector((-.34,-1.,.20)).normalized();zeig('sym_'+n,[(tuple(Vector(c)+d*s*2.35),tuple(c))],(256,256),proben=24,brenn=85,hell=.9,sonne=3.4);im=Image.open(f'/tmp/kr/_sym_{n}0.png').convert('RGBA');im.resize((192,192) if kob else (112,112),Image.LANCZOS).save(f'{Z}/{n}.webp',quality=88)
