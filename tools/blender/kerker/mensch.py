# Baukasten für die Bubatzbande: Köpfe, Haare, Fell, Hände, Mäntel und Rüstungsteile in Heldenqualität (Vorbild: die Karten in site/bande/img).
from fein import *
from kit import _bm
from grumm import reif_,reifen_eck,GOLD
from mathutils.bvhtree import BVHTree
J=dict(hip=(.105,0,.93),knee=(.12,-.02,.51),ank=(.125,.02,.10),toe=(.135,-.15,.03),sh=(.215,.01,1.42),el=(.30,.035,1.14),wr=(.345,-.03,.89),ha=(.355,-.055,.80))
HM=(0,-.012,1.725)   # Mitte des Kopfes
def rig(F,J=J,umhang=True,kiefer=True,extra=()):
    b=F.bone;b('root',None,(0,0,0),(0,0,.1));b('pelvis','root',(0,0,.95),(0,0,1.06));b('spine','pelvis',(0,0,1.06),(0,0,1.24));b('chest','spine',(0,0,1.24),(0,.01,1.46));b('neck','chest',(0,.01,1.48),(0,0,1.58));b('head','neck',(0,0,1.59),(0,-.01,1.85))
    if kiefer: b('jaw','head',(0,.01,1.68),(0,-.09,1.62))
    F.pair('uarm','chest',J['sh'],J['el']);F.pair('farm','uarm.',J['el'],J['wr']);F.pair('hand','farm.',J['wr'],J['ha']);F.pair('thigh','pelvis',J['hip'],J['knee']);F.pair('shin','thigh.',J['knee'],J['ank']);F.pair('foot','shin.',J['ank'],J['toe']);F.pair('grip','hand.',J['ha'],(J['ha'][0],J['ha'][1]-.26,J['ha'][2]));F.J=J
    if umhang: b('cape1','chest',(0,.13,1.45),(0,.17,1.05));b('cape2','cape1',(0,.17,1.05),(0,.2,.65));b('cape3','cape2',(0,.2,.65),(0,.22,.2))
    for e in extra: b(*e)
# ---------------- Oberflächen ----------------
@art
def haut(k,T,Q,pt,ao,ka,ti):
    g=k.noise(7,Q,4);p=k.vor(210,Q,'SMOOTH_F1');n=k.noise(70,Q,3);c=k.mix(k.step(.3,.72,g),k.mix(1.,T,(.86,.80,.80),'MULTIPLY'),k.mix(1.,T,(1.08,1.05,1.0),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ti,.35),c,k.mix(1.,T,(.62,.38,.34),'MULTIPLY'));return dict(farbe=c,rau=k.m('ADD',.40,k.m('MULTIPLY',n,.16)),hoehe=k.m('ADD',k.m('MULTIPLY',p,-.5),k.m('MULTIPLY',n,.4)),relief=.0010,ao=.55)
@art
def augapfel(k,T,Q,pt,ao,ka,ti):
    """Q.xy = Stelle auf dem Auge (-1..1), runde Iris in Farbe T"""
    x=k.n('SeparateXYZ');k.set(x.inputs[0],Q);u,v=x.outputs[0],x.outputs[1];r=k.m('SQRT',k.m('ADD',k.m('MULTIPLY',u,u),k.m('MULTIPLY',v,v)));f=k.noise(14,Q,4,.7);i=k.mix(k.step(.3,.7,f),k.mix(1.,T,(.45,.4,.4),'MULTIPLY'),k.mix(1.,T,(1.5,1.4,1.3),'MULTIPLY'));i=k.mix(k.step(.50,.64,r),i,(.012,.008,.008));c=k.mix(k.step(.62,.68,r),i,(.78,.74,.70));c=k.mix(k.step(.32,.27,r),c,(.003,.003,.004));gl=k.m('SQRT',k.m('ADD',k.m('POWER',k.m('SUBTRACT',u,.17),2.),k.m('POWER',k.m('SUBTRACT',v,.22),2.)));c=k.mix(k.step(.105,.07,gl),c,(1.,1.,1.));return dict(farbe=c,rau=.10,ao=.35)
@art
def haar(k,T,Q,pt,ao,ka,ti):
    a=k.noise(2.2,k.skal(Q,(70,70,9)),4,.6);b=k.noise(6,Q,2);c=k.mix(k.step(.3,.7,a),k.mix(1.,T,(.45,.40,.38),'MULTIPLY'),k.mix(1.,T,(1.55,1.5,1.4),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ka,.55),c,k.mix(1.,T,(2.1,2.0,1.8),'MULTIPLY'));return dict(farbe=c,rau=k.m('ADD',.34,k.m('MULTIPLY',b,.14)),hoehe=a,relief=.0030,ao=.95)
@art
def pelz(k,T,Q,pt,ao,ka,ti):
    a=k.noise(2.4,k.skal(Q,(52,52,16)),5,.65);c=k.mix(k.step(.28,.72,a),k.mix(1.,T,(.50,.48,.48),'MULTIPLY'),k.mix(1.,T,(1.45,1.42,1.38),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ka,.5),c,k.mix(1.,T,(1.7,1.65,1.55),'MULTIPLY'));return dict(farbe=c,rau=.72,hoehe=a,relief=.0040,ao=1.)
@art
def samt(k,T,Q,pt,ao,ka,ti):
    g=k.noise(5,Q,4);n=k.noise(90,Q,3);c=k.mix(k.step(.3,.72,g),k.mix(1.,T,(.62,.58,.60),'MULTIPLY'),k.mix(1.,T,(1.18,1.15,1.12),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',ka,.55),c,k.mix(1.,T,(1.9,1.75,1.7),'MULTIPLY'));return dict(farbe=c,rau=.78,hoehe=n,relief=.0016,ao=.95)
@art
def gold(k,T,Q,pt,ao,ka,ti):
    g=k.noise(8,Q,4);n=k.noise(60,Q,3);d=k.vor(26,Q,'SMOOTH_F1');c=k.mix(k.step(.3,.75,g),k.mix(1.,T,(.74,.62,.5),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ti,.85),c,(.10,.045,.018));c=k.mix(k.m('MULTIPLY',ka,.7),c,(1.,.86,.52));return dict(farbe=c,rau=k.m('ADD',.22,k.m('MULTIPLY',g,.2)),metall=1.,hoehe=k.m('ADD',k.m('MULTIPLY',d,.5),k.m('MULTIPLY',n,.2)),relief=.0022,ao=.8)
@art
def rohr(k,T,Q,pt,ao,ka,ti):
    """alter Plattenstahl: dunkel, abgestoßen, Rost in den Kehlen"""
    g=k.noise(6,Q,5,.62);n=k.noise(34,Q,4,.65);kr=k.step(.60,.66,k.noise(16,k.skal(Q,(1,1,3)),4,.7));ro=k.step(.47,.62,k.m('ADD',k.m('MULTIPLY',g,.75),k.m('MULTIPLY',ti,.5)));c=k.mix(k.m('MULTIPLY',ka,.9),T,(.62,.60,.58));c=k.mix(k.m('MULTIPLY',kr,.6),c,(.42,.40,.39));return dict(farbe=k.mix(k.m('MULTIPLY',ro,.7),c,k.mix(n,(.09,.035,.016),(.26,.10,.035))),rau=k.m('ADD',.42,k.m('ADD',k.m('MULTIPLY',ro,.35),k.m('MULTIPLY',n,.12))),metall=k.m('SUBTRACT',1.,k.m('MULTIPLY',ro,.7)),hoehe=k.m('ADD',n,k.m('MULTIPLY',g,.5)),relief=.0035)
@art
def fleisch(k,T,Q,pt,ao,ka,ti):
    """Dönerfleisch: Schichten, Röstkanten, glänzendes Fett"""
    s=k.noise(3.4,k.skal(Q,(9,9,34)),5,.65);n=k.noise(30,Q,4,.7);c=k.mix(k.step(.30,.70,s),(.17,.030,.010),(.60,.17,.050));c=k.mix(k.step(.62,.72,n),c,(.72,.36,.14));c=k.mix(k.m('MULTIPLY',ka,.75),c,(.07,.018,.008));return dict(farbe=c,rau=k.m('ADD',.20,k.m('MULTIPLY',n,.30)),hoehe=k.m('ADD',k.m('MULTIPLY',s,1.),n),relief=.012,ao=.9)
@art
def kristall(k,T,Q,pt,ao,ka,ti):
    g=k.noise(5,Q,3);c=k.mix(k.step(.25,.75,g),k.mix(1.,T,(.35,.28,.55),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ka,.16),c,k.mix(.5,T,(1.,1.,1.)));return dict(farbe=c,rau=.12,licht=k.mix(1.,c,(.34,.34,.34),'MULTIPLY'),ao=0.)
@art
def leder(k,T,Q,pt,ao,ka,ti):
    z=k.vor(260,Q,'DISTANCE_TO_EDGE');g=k.noise(6,Q,4);n=k.noise(30,Q,4,.65);kr=k.step(.60,.66,k.noise(13,k.skal(Q,(1,1,2.5)),4,.7));c=k.mix(k.step(.3,.7,g),k.mix(1.,T,(.55,.50,.48),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ka,.75),c,k.mix(1.,T,(2.6,2.3,1.9),'MULTIPLY'));c=k.mix(k.m('MULTIPLY',kr,.45),c,k.mix(1.,T,(2.0,1.8,1.5),'MULTIPLY'));return dict(farbe=c,rau=k.m('ADD',.46,k.m('MULTIPLY',n,.25)),hoehe=k.m('ADD',k.m('MULTIPLY',k.step(0,.10,z),.35),n),relief=.0022,ao=.9)
@art
def leinen(k,T,Q,pt,ao,ka,ti):
    g=k.noise(4,Q,5);n=k.noise(18,Q,4);f=k.noise(150,Q,2);c=k.mix(k.step(.3,.72,g),k.mix(1.,T,(.62,.58,.56),'MULTIPLY'),T);c=k.mix(k.m('MULTIPLY',ka,.4),c,k.mix(1.,T,(1.6,1.5,1.4),'MULTIPLY'));return dict(farbe=c,rau=.90,hoehe=k.m('ADD',k.m('MULTIPLY',f,.4),n),relief=.0022,ao=.9)
# ---------------- Kopf ----------------
def V3(*a): return Vector(a)
def lok(F,c,s): return lambda b:tr(b,c,(0,0,0),s)
def kopfform(kiefer=1.,kinn=1.,nase=1.,wange=1.,braue=1.,mund='grins',ohr='rund',mager=0.,h=.0034):
    """menschlicher Kopf um den Ursprung, Gesicht nach -y; Höhe etwa .25"""
    t=Ton((-.15,-.17,-.215),(.15,.13,.15),h);p=lambda *a:t.plus(*a)
    p(ell((0,.016,.034),(.078,.096,.088)),0);p(ell((0,-.030,-.022),(.062,.062,.086)),.045)
    for k in(1,-1):
        p(seil_([(k*.064,.004,-.030),(k*.056*kiefer,-.022,-.082),(k*.026*kinn,-.068,-.101)],[.021,.022*kiefer,.020]),.040);p(ell((k*.049,-.060,-.014),(.023*wange,.021,.016)),.022);p(ell((k*.040,-.060,-.052),(.024,.020,.026)),.045)
        p(seil_([(k*.011,-.088,.034),(k*.038,-.087,.0375),(k*.066,-.060,.028)],[.0085*braue,.0105*braue,.008]),.018)
    p(ell((0,-.080,-.101),(.026*kinn,.018,.019*kinn)),.030);p(ell((0,-.050,.066),(.054,.032,.030)),.05)
    t.beide(lambda k:ell((k*.0325,-.099,.0125),(.0215,.0175,.0130)),.014,True)
    n=nase;p(seil_([(0,-.083,.030),(0,-.0985,.008),(0,-.112-.006*(n-1),-.016),(0,-.1155-.012*(n-1),-.0245)],[.0085,.0088*n,.0112*n,.0126*n]),.013);t.beide(lambda k:ell((k*.0125*n,-.1015,-.0265),(.0085*n,.0112,.0076)),.008);t.beide(lambda k:ell((k*.0068*n,-.108,-.0345),(.0040,.0060,.0040)),.004,True)
    p(ell((0,-.083,-.058),(.034,.023,.027)),.025)
    x,y,z=[t.P[...,i] for i in range(3)]
    if mund=='grins':   # schiefes Grinsen
        zm=-.0605+6.5*x**2+.05*x;f=(y<-.055)&(np.abs(x)<.036);t.d-=(np.exp(-((z-zm-.0062)/.0052)**2)*.0034*f*(1-(np.abs(x)/.036)**2)).astype(np.float32);t.d-=(np.exp(-((z-zm+.0072)/.0060)**2)*.0044*f*(1-(np.abs(x)/.032)**2).clip(0)).astype(np.float32);t.d+=(np.exp(-((z-zm)/.0021)**2)*.0052*(y<-.05)*np.clip(1.2-(np.abs(x)/.036)**4,0,1)).astype(np.float32)
    elif mund=='ernst':
        zm=-.0615-2.*x**2;f=(y<-.055)&(np.abs(x)<.031);t.d-=(np.exp(-((z-zm-.0055)/.005)**2)*.003*f).astype(np.float32);t.d-=(np.exp(-((z-zm+.0070)/.0055)**2)*.0042*f).astype(np.float32);t.d+=(np.exp(-((z-zm)/.0020)**2)*.0050*(y<-.05)*np.clip(1.2-(np.abs(x)/.031)**4,0,1)).astype(np.float32)
    else:   # lachend offen
        w,hh=(.032,.0150) if mund=='lach' else (.030,.0058);zu=-.0530+4.6*x**2;zl=-.0530-2*hh+(15 if mund=='lach' else 9.5)*x**2
        lip=np.maximum(np.maximum(z-zu,zl-z),np.abs(x)-w);t.d-=(np.exp(-((lip-.0045)/.0042)**2)*.0040*(y<-.055)).astype(np.float32);t.d=smax(t.d,-np.maximum(lip,y+.050).astype(np.float32),.003)
    # Lachfalten, Stirnfalten
    for k in(1,-1): xf=k*x-.030-.30*(-.030-z);t.d+=(np.exp(-(xf/.0065)**2)*.0004*(z<-.030)*(z>-.066)*(y<-.05)*(k*x>0)).astype(np.float32)
    t.d+=(np.exp(-((np.abs(x)-.0065)/.0022)**2)*np.exp(-((z-.036)/.012)**2)*.0004*(y<-.07)*braue).astype(np.float32)
    # Ohren
    for k in(1,-1):
        if ohr=='rund': p(ell((k*.083,.014,.002),(.0115,.022,.034),(8,k*-14,k*-22)),.007);t.minus(ell((k*.0935,.007,.006),(.0085,.012,.021),(8,k*-14,k*-22)),.006)
        else: l=.13 if ohr=='spitz' else .20;p(seil_([(k*.076,.012,-.006),(k*(.076+l*.42),.022,.022),(k*(.076+l),.045,.022+l*.42)],[.024,.019,.003]),.010);t.minus(seil_([(k*.090,-.006,.002),(k*(.080+l*.45),.004,.026),(k*(.076+l*.8),.024,.020+l*.33)],[.010,.0095,.003]),.006)
    p(seil_([(0,.018,-.235),(0,.012,-.14),(0,.010,-.05)],[.060,.053,.052]),.03);t.beide(lambda k:seil_([(k*.058,.030,-.055),(k*.040,-.010,-.13),(k*.014,-.040,-.205)],[.012,.013,.012]),.02);t.plus(ell((0,-.036,-.150),(.012,.014,.014)),.018)
    return t
def kopf(F,c=HM,s=1.14,ton=(.62,.36,.24),auge=(.20,.09,.03),brauen=(.05,.03,.02),bart=None,stoppel=0.,mund='grins',lid=.0135,blick=(0,0),brauform=(0.,0.),rau=0.,braudick=1.,rot=1.,**k):
    """setzt Kopf, Augen, Lider, Brauen und Zähne an die Figur"""
    M=lok(F,c,s);t=kopfform(mund=mund,**k);HT=flaeche(t.netz(1))
    if rau: t.rau(rau,.012,3)
    T=Vector(ton)
    def farbe(v):
        p=(v-Vector(c))/s;x,y,z=p;o=T.copy();ro=math.exp(-((abs(x)-.047)/.022)**2-((z+.022)/.022)**2)*.42*(y<-.03)+math.exp(-(x/.016)**2-((z+.022)/.014)**2)*.45*(y<-.09)
        if abs(x)>.078: ro=max(ro,.35)
        o=o.lerp(Vector((T.x*1.06,T.y*.60,T.z*.52)),min(1,ro*rot))
        zm=-.0605+6.5*x*x if mund!='ernst' else -.0615-2*x*x
        li=max(0,1-abs(abs(z-zm)-.007)/.0075)*max(0,1-(abs(x)/.034)**4)*(y<-.072)
        if mund in('lach','zahn'):
            hh=.0150 if mund=='lach' else .0058;zu=-.0530+4.6*x*x;zl=-.0530-2*hh+(15 if mund=='lach' else 9.5)*x*x;l=max(z-zu,zl-z,abs(x)-.031);li=max(0,1-abs(l-.0040)/.0055)*(y<-.066)
            if l<-.0005 and y<-.045: return (.10,.012,.012)
        o=o.lerp(Vector((T.x*.92,T.y*.50,T.z*.50)),li*.8)
        if stoppel and z<.004 and z>-.17:
            f=max(0,min(1,(-.028-z+max(0,abs(x)-.045)*1.6)*38))*max(0,min(1,(z+.155)*20))*(1-li)*(1 if y<.02 else max(0,1-(y-.02)*40));o=o.lerp(Vector(bart or brauen)*1.3,f*stoppel)
        o=o.lerp(T*.55,math.exp(-((abs(x)-.0325)/.022)**2-((z-.013)/.013)**2)*.38*(y<-.05));return tuple(o)
    F.add(M(t.netz(1)),'haut','head',tintf=farbe,q=lambda v:v*1.,ang=80,dec=1.6,wf=lambda v:{'head':1} if v.z>c[2]-.10*s else {'head':max(0,min(1,(v.z-c[2]+.17*s)*9)),'neck':1-max(0,min(1,(v.z-c[2]+.17*s)*9))})
    if mund in('lach','zahn'):
        hh=.0150 if mund=='lach' else .0058;bo=lambda x,z0,h0,y0:tr(box(.0072,.006,h0,.0014,2),(x,y0+7.*x*x,z0+4.6*x*x),(0,0,math.degrees(math.atan(14*x))));F.add(M(join(*[bo((i-3.5)*.0074,-.0585,.0125,-.0775) for i in range(8)],*[])),'elfen','head',tint=(.93,.90,.84),ang=50)
        if mund=='lach': F.add(M(tr(sph(.020,1.05,1.,.42,16,10),(0,-.066,-.0815),(14,0,0))),'nass','head',tint=(.62,.14,.13))
    for k_ in(1,-1):
        e=Vector((k_*.0325,-.0800,.0125));r=.0172;D=Vector((k_*.10+blick[0],-1,blick[1])).normalized();X=D.cross(Vector((0,0,1))).normalized();Y=X.cross(D);w=lambda v,e=e,X=X,Y=Y,D=D:(lambda p:Vector((-(p-e).dot(X)/r*-1.,(p-e).dot(Y)/r,0)) if (p-e).dot(D)>0 else Vector((3,3,0)))((v-Vector(c))/s)
        F.add(M(tr(sph(r,1,1,1,28,20),e)),'augapfel','head',tint=auge,q=w,ang=80)
        l=Ton(tuple(e-Vector((.032,.032,.032))),tuple(e+Vector((.032,.032,.032))),.0014);l.plus(ell(e,(.0203,)*3),0).minus(ell(e,(.0170,)*3),0);l.minus(ell(tuple(e+Vector((k_*.0015,-.019,-.0008))),(.0212,.022,lid*.72),(0,k_*brauform[1],0)),.002);l.minus(quader((0,.055,.01),(.2,.1,.2),0),.001) if 0 else None
        F.add(M(l.netz(1)),'haut','head',tint=tuple(T*.86),ang=70);wi=[];ap=lid*.72
        for i in range(17): a=math.pi*(i/16);q=Vector((k_*.0015+math.cos(a)*.0175,0,-.0008+math.sin(a)*ap));y=-math.sqrt(max(1e-6,.0200**2-q.x**2-min(q.z,.0175)**2));wi.append(e+Vector((q.x,y-.0012,q.z)))
        F.add(M(tube(wi,[.0006]+[.0018]*7+[.0006],n=22,res=6)),'haar','head',tint=(.012,.008,.008));br=[];rr=random.Random(4)
        for i in range(26):
            u=i/25;x0=.010+.053*u;z0=.0335+.010*math.sin(u*2.5)-.010*u*u+brauform[0]*(1-u)*.014;y0=-.0985+.034*u**2.2;d=Vector((k_*(.55+.6*u),.10+.5*u*u,.55*(1-u)-.25));a=Vector((k_*x0,y0,z0+rr.uniform(-.003,.003)+.004));hp,hn=aufprall(HT,(a.x,-.5,a.z),(0,1,0));a=hp+hn*.0008 if hp else a;ln=.014*braudick;hn=hn if hp else Vector((0,-1,0));d=(d-hn*d.dot(hn)).normalized();br.append(tube([a,a+d*ln*.5+hn*.0020,a+d*ln+hn*.0006],[.0014,.0024*braudick,.0004],n=5,res=5))
        F.add(M(join(*br)),'haar','head',tint=brauen,ang=70)
    return t,M
def straehne(P,b,d=.42,n=14,res=7,spitze=.05,up=(0,0,1)):
    """Haarsträhne: flacher, spitz zulaufender Strang"""
    m=len(P);R_=[b*(.75+.35*math.sin(min(1,i/(m-1)*1.5)*math.pi/2))*(1-(i/(m-1))**3)+b*spitze for i in range(m)];return tube(P,[(r,r*d) for r in R_],n=n,res=res,up=up)
def grob(P,m): """m Punkte aus P, für die leichte Fassung einer Strähne""";return [P[round(i*(len(P)-1)/(m-1))] for i in range(m)]
def flaeche(bm): return BVHTree.FromBMesh(bm)
def fellen(F,t,bone,n,abst,wo,richt,laenge,breite,farbe,m='pelz',seed=1,heben=.35,kr=.5,wf=None,M=None,flach=.5,versatz=0.,ng=7,dec=.8,leicht=True):
    """Fell oder Bart: Strähnen auf der Tonoberfläche. richt(p)->Richtung, laenge/breite/farbe Zahl oder Funktion"""
    f=lambda v,*a:v(*a) if callable(v) else v;r=random.Random(seed);G={}
    for p in t.haut(n,wo,seed,abst):
        no=Vector(t.norm(p));p=Vector(p);d=Vector(richt(p));d=(d-no*d.dot(no));d=d.normalized() if d.length>1e-5 else Vector((0,0,-1));s=no.cross(d);d=(d+s*r.uniform(-.28,.28)).normalized();l=f(laenge,p)*r.uniform(.78,1.2);b=f(breite,p)*r.uniform(.85,1.15)
        a=p-no*b*.35+no*versatz;P=[a,a+d*l*.35+no*l*heben*.55,a+d*l*.72+no*l*heben*.62,a+d*l+no*l*heben*(1-kr)*.55+Vector((0,0,-l*.06))];lq=tube([P[0],P[2],P[3]],[(b*1.0,b*flach*1.05),(b*.95,b*.8*flach),(b*.05,b*.05)],n=3,res=3,up=tuple(no));q=tube(P,[(b*.75,b*.75*flach),(b,b*flach),(b*.72,b*.6*flach),(b*.04,b*.04)],n=ng,res=6,up=tuple(no));c=f(farbe,p);G.setdefault(tuple(round(x,3) for x in c),[]).append((q,lq))
    for c,L in G.items():
        b=join(*[x[0] for x in L]);l=join(*[x[1] for x in L]);F.add(M(b) if M else b,m,bone,tint=c,ang=75,wf=wf,dec=dec,leicht=(M(l) if M else l) if leicht else None)
# ---------------- Körperteile ----------------
def paar(p,k): return (p[0]*k,p[1],p[2])
HG=[.14]   # Länge des Handgelenks; bei schrägen Unterarmen kürzer, sonst sticht es durch die Armschiene
def faust(F,k,J=J,g=1.,m='haut',tint=(.62,.36,.24),offen=False,h=.0042):
    """Hand; geschlossen um einen Griff entlang y"""
    x,y,z=paar(J['ha'],k);t=Ton((x-.11*g,y-.12*g,z-.12*g),(x+.11*g,y+.13*g,z+.17*g),h)
    if not offen:
        t.plus(ell((x+k*.010*g,y+.002,z+.045*g),(.027*g,.048*g,.040*g)),0).plus(seil_([(x,y+.005,z+HG[0]*g),(x+k*.004,y+.003,z+.07*g)],[.032*g,.029*g]),.02)
        for i in range(4): fy=y+(-.036+i*.0245)*g;q=1-.10*(i==3);t.plus(seil_([(x+k*.014*g,fy,z+.050*g),(x+k*.040*g,fy,z+.022*g),(x+k*.034*g,fy,z-.018*g),(x+k*.004*g,fy,z-.031*g),(x-k*.022*g,fy,z-.018*g)],[.0130*g*q,.0142*g*q,.0132*g*q,.0125*g*q,.0095*g*q]),.0055)
        t.plus(seil_([(x-k*.006*g,y-.022*g,z+.060*g),(x-k*.032*g,y-.046*g,z+.026*g),(x-k*.022*g,y-.056*g,z-.010*g)],[.0165*g,.0155*g,.0115*g]),.008)
    else:
        t.plus(ell((x,y,z+.02*g),(.020*g,.042*g,.044*g)),0).plus(seil_([(x,y+.005,z+HG[0]*g),(x,y+.003,z+.05*g)],[.032*g,.028*g]),.02)
        for i in range(4): fy=y+(-.033+i*.022)*g;l=(.075,.085,.080,.062)[i]*g;t.plus(seil_([(x,fy,z-.010*g),(x-k*.004*g,fy*1.0+(i-1.5)*.004,z-.010*g-l*.55),(x-k*.022*g,fy+(i-1.5)*.007,z-.010*g-l)],[.0125*g,.0115*g,.0085*g]),.006)
        t.plus(seil_([(x-k*.002*g,y-.030*g,z+.040*g),(x-k*.016*g,y-.066*g,z+.008*g),(x-k*.026*g,y-.074*g,z-.026*g)],[.0165*g,.0135*g,.0095*g]),.008)
    F.add(t.netz(1),m,'hand.'+('L' if k>0 else 'R'),tint=tint,ang=75,dec=1.2);return t
def bein_w(k):
    q='L' if k>0 else 'R'
    def w(c): a=max(0,min(1,(c.z-.42)/.18));b=max(0,min(1,(c.z-.84)/.16));f=max(0,min(1,(.13-c.z)/.07));return {'pelvis':b,'thigh.'+q:(1-b)*a,'shin.'+q:(1-a)*(1-f),'foot.'+q:(1-a)*f}
    return w
def arm_w(k,J=J):
    q='L' if k>0 else 'R';el=J['el'][2];sh=J['sh'][2]
    def w(c): a=max(0,min(1,(c.z-el+.07)/.14));b=max(0,min(1,(J['sh'][0]*.86-abs(c.x))/.07))*max(0,min(1,(c.z-sh+.16)/.1));h=max(0,min(1,(J['wr'][2]+.01-c.z)/.04));return {'chest':b,'uarm.'+q:(1-b)*a,'farm.'+q:(1-a)*(1-h),'hand.'+q:h}
    return w
def rumpf_w(c): a=max(0,min(1,(c.z-1.15)/.14));b=max(0,min(1,(c.z-.98)/.12));return {'chest':a,'spine':(1-a)*b,'pelvis':(1-a)*(1-b)}
def falten(P,amp,f=(26,9),seed=0): return amp*np.sin(P[...,2]*f[0]+2.2*np.sin(P[...,0]*f[1]+seed)+1.7*np.sin(P[...,1]*f[1]*1.2+seed*2))
def bein(F,k,J=J,m='leinen',tint=(.06,.045,.04),r=(.105,.072,.062),stiefel=(.10,.045,.022),schaft=.42,sm='leder',sg=1.):
    q=[paar(J[n],k) for n in('hip','knee','ank')];t=Ton((min(q[0][0],q[2][0])-.18,-.20,.05),(max(q[0][0],q[2][0])+.18,.20,1.04),.0085);t.plus(seil_([(q[0][0]*.85,0,1.0),q[0],((q[0][0]+q[1][0])/2,-.012,.72),q[1],((q[1][0]+q[2][0])/2+k*.004,.018,.34),q[2]],[r[0]*.98,r[0]*1.02,r[0]*.90,r[1],r[2]*1.18,r[2]*.85]),0);t.drauf(lambda P:falten(P,.0052,(34,14),k)*np.clip(1.25-np.abs(P[...,2]-.5)*1.4,.3,1));t.rau(.002,.03,4);F.add(t.netz(1),m,'thigh.L',tint=tint,wf=bein_w(k),ang=75)
    x,y=q[2][0],q[2][1];a=schaft;t=Ton((x-.15*sg,-.27*sg,-.01),(x+.15*sg,.17*sg,a+.05),.0065);t.plus(seil_([(q[1][0]*.4+x*.6,-.002,a),(x,.016,.24),(x,.018,.09)],[.083*sg,.070*sg,.060*sg]),0).plus(ell((x,.030,.050),(.054*sg,.068*sg,.052)),.03).plus(seil_([(x,.0,.062),(x+k*.006,-.085*sg,.050),(x+k*.010,-.155*sg,.036)],[.052*sg,.050*sg,.038*sg]),.03);t.minus(quader((x,-.05,-.05),(1,1,.1),0),.006).minus(quader((x,0,a+.5),(1,1,1),0),.006)
    t.drauf(lambda P:-.0045*np.sin(P[...,2]*95+2.2*np.sin(P[...,0]*22+P[...,1]*13))*np.exp(-((P[...,2]-.15)/.075)**2));t.rau(.0018,.02,6);w=bein_w(k);F.add(t.netz(1),sm,'shin.L',tint=stiefel,wf=w,ang=70);S=Ton((x-.12*sg,-.25*sg,-.01),(x+.12*sg,.14*sg,.05),.006);S.plus(seil_([(x,.035,.014),(x+k*.003,-.05*sg,.012),(x+k*.010,-.155*sg,.012)],[.060*sg,.054*sg,.046*sg]),0).minus(quader((x,0,-.05),(1,1,.1),0),.0).minus(quader((x,0,.525),(1,1,1),0),.003);F.add(S.netz(1),'leder','foot.'+('L' if k>0 else 'R'),tint=(.03,.02,.018));return t
def stulpe(F,k,a=.42,r=.088,m='leder',tint=(.10,.045,.022),z=None,x=None): 
    x=x if x is not None else k*(J['knee'][0]*.4+J['ank'][0]*.6);F.add(tr(lathe([(r-.010,-.055),(r+.004,-.05),(r+.016,.0),(r+.022,.035),(r+.014,.042),(r+.004,.03),(r-.012,-.02)],40),(x,-.002,a)),m,'shin.'+('L' if k>0 else 'R'),tint=tint,ang=60)
def aermel(F,k,J=J,m='leinen',tint=(.1,.1,.1),r=(.078,.066,.052),bis='wr',weit=0.):
    P=[paar(J['sh'],k),tuple(Vector(paar(J['sh'],k)).lerp(Vector(paar(J['el'],k)),.5)+Vector((k*.006,0,0))),paar(J['el'],k)]+([tuple(Vector(paar(J['el'],k)).lerp(Vector(paar(J['wr'],k)),.5)),paar(J['wr'],k)] if bis=='wr' else []);R_=[r[0],r[0]*.98,r[1]]+([r[1]*1.02,r[2]+weit] if bis=='wr' else []);x0,x1=sorted((k*.12,k*.48));t=Ton((x0,-.20,.80),(x1,.20,1.56),.0075);t.plus(seil_([(k*.14,.008,1.415)]+P,[r[0]*.92]+R_),0);t.drauf(lambda Q:falten(Q,.0055,(46,17),k*2)*np.clip(1.3-np.abs(Q[...,2]-J['el'][2])*3.2,.35,1));t.rau(.0018,.025,8);F.add(t.netz(1),m,'uarm.L',tint=tint,wf=arm_w(k,J),ang=75);return t
def rumpf(m1=1.,b=1.,bauch=1.,h=.0085,z0=.86):
    """Oberkörper als Ton; m1 Schulterbreite, b Brusttiefe"""
    t=Ton((-.36,-.27,z0-.06),(.36,.27,1.60),h);t.plus(ell((0,0,.98),(.155*bauch,.125*bauch,.13)),0).plus(ell((0,.0,1.13),(.140*bauch,.112*bauch,.14)),.07).plus(ell((0,.004,1.31),(.180*m1,.130*b,.155)),.07).plus(seil_([(-.185*m1,.008,1.425),(0,.012,1.455),(.185*m1,.008,1.425)],[.066,.075,.066]),.06).beide(lambda k:ell((k*.075*m1,-.070*b,1.345),(.080*m1,.062*b,.068)),.045).plus(seil_([(0,.012,1.45),(0,.008,1.56)],[.078,.064]),.05);return t
def mantel(prof,a0,a1,nu=90,nv=50,fal=(9,.5),am=.03,th=.010,seed=0,kante=None):
    """Umhang um den Körper. prof=[(z,rx,ry,cy)], Winkel 0 = vorne; a0/a1 dürfen Funktionen von t sein. Gibt (bm,punkt(u,t))"""
    C=spline([(z,rx,ry,cy) for z,rx,ry,cy in prof],nv+1);A=a0 if callable(a0) else lambda t:a0;B=a1 if callable(a1) else lambda t:a1
    def pt(u,t):
        j=t*nv;i=min(nv-1,int(j));f=j-i;z,rx,ry,cy=[C[i][q]*(1-f)+C[i+1][q]*f for q in range(4)];a=math.radians(A(t)+(B(t)-A(t))*u);g=am*(t**1.1)*(math.sin(a*fal[0]+seed)+.45*math.sin(a*fal[0]*1.9+1.3+seed));r=1+g/max(rx,.05)*.9;return Vector((math.sin(a)*rx*r,cy-math.cos(a)*ry*r,z+.012*math.sin(a*fal[0]+seed+.6)*t*t))
    vs=[pt(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];fs=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)];b=solid(_bm(vs,fs),th);bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);return b,pt
def mantel_w(oben=1.42,arme=.6):
    def w(c):
        t=max(0,min(1,(oben-c.z)/1.25))*3;s=max(0,min(1,(abs(c.x)-.17)/.12))*max(0,min(1,(c.z-1.0)*4))*arme*max(0,min(1,(.12-c.y)*8));R_={b:max(0,1-abs(t-.35-i))*(1-s) for i,b in enumerate(('cape1','cape2','cape3'))};R_['chest']=max(0,1-t*2.2)*(1-s);R_['uarm.'+('L' if c.x>0 else 'R')]=s;return R_
    return w
def saum(pt,u=None,t=None,r=(.012,.008),n=60,von=0.,bis=1.):
    """Borte entlang einer Kante des Mantels"""
    P=[pt(u,von+(bis-von)*i/n) if u is not None else pt(von+(bis-von)*i/n,t) for i in range(n+1)];Q=[];c=Vector((0,.02,0))
    for p in P: d=Vector((p.x,p.y,0));d=d.normalized() if d.length>1e-4 else Vector((0,-1,0));Q.append(p+d*.006)
    return tube(Q,[r]*len(Q),n=n*2,res=8)
def spirale(x,z,r,dreh=1.,a0=0.,win=1.6,spieg=1):
    return [(x+spieg*math.cos(a0+dreh*q*win*math.tau)*r*(1-q)**.8,z+math.sin(a0+dreh*q*win*math.tau)*r*(1-q)**.8) for q in np.linspace(0,.94,22)]
def aufprall(T,p,d):
    q,n,_,_=T.ray_cast(Vector(p),Vector(d));return (q,n) if q else (None,None)
def zier(T,K,d=(0,1,0),r=.0055,ab=.002,weg=.6,res=6):
    """Goldranken: Kurven (x,z) in Blickrichtung d auf eine Fläche gelegt"""
    A=[];d=Vector(d).normalized();s=d.cross(Vector((0,0,1))).normalized()
    for k in K:
        P=[]
        for x,z in k:
            q,n=aufprall(T,s*x+Vector((0,0,z))-d*weg,d)
            if q: P.append(q-d*ab*0+n*(ab if n.dot(d)<0 else -ab))
        if len(P)>2: A.append(tube(P,[r*.55]+[r]*max(1,len(P)-2)+[r*.6],n=max(8,len(P)*2),res=res))
    return join(*A)
def guertel(F,z,rx,ry,h=.030,d=.010,m='leder',tint=(.10,.045,.022),bone='pelvis',cy=0.,rot=0.,seg=60): F.add(tr(lathe([(1-.02,-h),(1+d*4,-h*.92),(1+d*5,0),(1+d*4,h*.92),(1-.02,h)],seg),(0,cy,z),(rot,0,0),(rx,ry,1)),m,bone,tint=tint,ang=50)
def schnalle(F,p,b,h,tint=GOLD,bone='pelvis',rot=(0,0,0),m='gold',stein=None):
    F.add(tr(join(reifen_eck(b/2,h/2,.007),tube([(0,-.006,-h*.0),(b*.45,-.008,0)],.0045,n=4,res=6)),p,rot),m,bone,tint=tint,ang=45)
    if stein: F.add(tr(sph(h*.25,1,.5,1,14,9),p,rot),'kristall',bone,tint=stein)
def spange(F,p,r,bone='chest',n=(0,-1,.1),wf=None,m='gold',tint=GOLD):
    """große runde Mantelspange"""
    M=Vector(n).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();M.translation=Vector(p);b=join(lathe([(0,.010),(r*.30,.012),(r*.36,.004),(r*.52,.004),(r*.60,.013),(r*.70,.013),(r*.76,.004),(r*.84,.004),(r*.92,.010),(r,.005),(r,-.006),(0,-.006)],40),tr(sph(r*.24,1,1,.7,16,10),(0,0,.012)),*[tr(sph(r*.055,1,1,.8,8,6),(math.cos(a)*r*.44,math.sin(a)*r*.44,.006)) for a in np.linspace(0,math.tau,13)[:-1]]);b.transform(M);F.add(b,m,bone,tint=tint,ang=45,wf=wf,dec=1.4)
def griff(F,k=-1):
    """legt ein Teil, das auf +z steht (Griff bei 0), in die Faust: Klinge zeigt nach vorne (-y)"""
    p=paar(F.J['ha'],k);return lambda b,rot=(90,0,0):tr(b,p,rot)
def fertig(F,ziel=44000,gr=2048,sm=16):
    n=F.name
    if 'nur' in sys.argv:
        obs=F.bau();bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();print('tri',len(obs[0].data.polygons));schau(obs[0],f'/tmp/kz/vg/{n}_n.jpg',views=((-14,.50,2.5),(156,.50,2.5),(-22,.90,.62),(38,.72,1.0)),samples=8)
    elif 'kopfback' in sys.argv:
        F.parts=[p for p in F.parts if p['bone'] in('head','jaw') and p['m'] in('haut','augapfel')];backe(F,int(sys.argv[-1]),512,4);schau(F.ob,f'/tmp/kz/vg/{n}_k{sys.argv[-1]}.jpg',views=((-4,.45,1.6),(35,.45,1.6)),res=(480,480),samples=8)
    elif 'kopf' in sys.argv:
        F.parts=[p for p in F.parts if p['bone'] in('head','jaw')];obs=F.bau();bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();schau(obs[0],f'/tmp/kz/vg/{n}_k.jpg',views=((-4,.45,2.7),(35,.45,2.7)),res=(420,480),samples=8)
    elif 'bild' in sys.argv: obs=F.bau();bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();schau(obs[0],f'/tmp/kz/vg/{n}_b.jpg',views=((-16,.50,2.2),),res=(800,1040),samples=24)
    else:
        backe(F,ziel,gr,sm,OUT+f'/{n}-roh.glb')
        if 'ohne' not in sys.argv: schau(F.ob,f'/tmp/kz/vg/{n}_l.jpg',views=((-14,.50,2.5),(156,.50,2.5),(-22,.90,.62),(38,.72,1.0)),samples=8)
