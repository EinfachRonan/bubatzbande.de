# Helden (Ritter, Magier, Barbar, Schurkin) und Gegner (Skelett, Ghul, Schwarzer Ritter, Kultist)
from koenig import *
import waffen as W
def muskel(a,b,r,k=1.): a,b=V(*a),V(*b);return tube([a,a.lerp(b,.35),a.lerp(b,.7),b],[r*.6,r*k,r*.85,r*.5],n=9,res=10)
def halte(F,L,seite='R',g=None,rot=(90,0,0)):
    g=g or V(-.315 if seite=='R' else .315,-.04,.8)
    for bm,m,t,a in L: F.add(tr(bm,g,rot),m,'grip.'+seite,tint=t,ang=a)
def leib(F,m=1.,tint=(1,.68,.5),kopf=True,w=1.,vox=.0125,dec=.5,stoff='fleisch',arme=True):
    M=[tr(sph(.125,1.12*w,.82,1.),(0,.0,1.0)),tr(sph(.125*(.6+.4*m),1.1*w,.8,1.2),(0,.0,1.16)),tr(sph(.155*(.7+.3*m),1.15*w,.76,.95),(0,.015,1.35)),tube([(0,.02,1.42),(0,.005,1.52),(0,-.01,1.6)],[.085*(.6+.4*m),.062*(.5+.5*m),.056],n=7)]
    for k in(-1,1):
        M+=[tr(sph(.088*m,1.1,.62,.85),(k*.075,-.075,1.35)),tr(sph(.078*m,1,1,1.05),(k*.2,.01,1.42)),muskel((k*.04,.02,1.52),(k*.21,.01,1.45),.058*m)]
        if arme: M+=[muskel((k*.21,.0,1.42),(k*.27,.02,1.15),.064*m,1.1),muskel((k*.215,.04,1.4),(k*.275,.055,1.16),.048*m),muskel((k*.27,.025,1.17),(k*.31,-.02,.88),.053*m,1.12)]
        M+=[muskel((k*.1,.0,.97),(k*.115,-.02,.51),.098*(.75+.25*m),1.08),muskel((k*.115,.0,.52),(k*.115,.02,.1),.066*(.8+.2*m),1.12),tr(sph(.05),(k*.115,-.02,.51)),tr(sph(.09,1,1,.9),(k*.07,.05,.95))]
        M+=[tr(sph(.03*m,1.05,.6,.8),(k*.034,-.098*(.8+.2*m),1.24-j*.055)) for j in range(3)] if m>1.1 else []
    bd=rough_(fuse(M,vox,3,dec),.003,14,2);B=[(n,F.bones[n][1],F.bones[n][2]) for n in F.order if n.split('.')[0] in('pelvis','spine','chest','neck','uarm','farm','thigh','shin')]
    def wf(c):
        R={};k='.L' if c.x>0 else '.R'
        for n,h,t in B:
            q=n.split('.')[0]
            if '.' in n and not n.endswith(k): continue
            if q in('uarm','farm') and (abs(c.x)<.13 or c.z<.8): continue
            if q in('thigh','shin') and c.z>1.0: continue
            d=t-h;u=max(0,min(1,(c-h).dot(d)/max(d.length_squared,1e-9)));R[n]=1/((c-h-d*u).length+.015)**4
        return R or {'chest':1}
    F.add(bd,stoff,'chest',tint=tint,ang=80,wf=wf);F.wf=wf
    if kopf: gesicht(F,tint)
def gesicht(F,tint,bart=None,augen=(.12,.1,.09),z=1.6):
    H=[tr(sph(.082,.9,1.12,1.05),(0,.0,z+.1)),tr(sph(.06,.98,.95,1.05),(0,-.035,z+.03)),tube([(-.05,-.075,z+.112),(0,-.09,z+.106),(.05,-.075,z+.112)],[.012,.015,.012],n=7),tube([(0,-.09,z+.1),(0,-.108,z+.066),(0,-.092,z+.056)],[.01,.014,.012],n=7),tr(sph(.026,1.2,.9,.8),(0,-.07,z-.018)),tube([(-.024,-.086,z+.026),(0,-.094,z+.028),(.024,-.086,z+.026)],[.006,.0085,.006],n=7)]+[tr(sph(.026,1,.8,.8),(k*.045,-.06,z+.062)) for k in(-1,1)]+[tr(sph(.02,.4,.9,1.3),(k*.077,.005,z+.075)) for k in(-1,1)]
    cut=[tr(sph(.018,1.2,.7,.75),(k*.032,-.096,z+.087)) for k in(-1,1)]
    F.add(rough_(fuse(H,.0065,3,.6,cut),.0015,30,2),'fleisch','head',tint=tint,ang=80)
    for k in(-1,1): F.add(tr(sph(.0125,1.1,.8,.85,12,8),(k*.032,-.077,z+.087)),'bein','head',tint=(.8,.78,.74));F.add(tr(sph(.0062,1,.5,1,8,6),(k*.031,-.087,z+.087)),'leder','head',tint=augen)
def platte(F,S,G,T,visier=True,auge=None,feder=(.6,.05,.06)):
    """komplette Plattenrüstung; S Stahl, G Zierrat, T Wappenrock"""
    F.add(tr(lathe([(.135,1.03),(.14,1.1),(.158,1.2),(.18,1.32),(.17,1.42),(.105,1.485)],32,1.06,.8,0,360,.009,16),(0,.01,0)),'metall','chest',tint=S,ang=45);F.add(tube([(0,-.128,1.06),(0,-.142,1.2),(0,-.152,1.33),(0,-.125,1.44)],[(.004,.006),(.01,.013),(.012,.015),(.004,.006)],n=16,res=8),'metall','chest',tint=G)
    F.add(tr(lathe([(.108,1.478),(.114,1.487),(.108,1.496)],32,1.06,.8),(0,.01,0)),'metall','chest',tint=G);F.add(tr(lathe([(.085,1.46),(.08,1.5),(.076,1.56)],24,1,1,0,360,.006),(0,.005,0)),'metall','neck',tint=S)
    F.add(tr(lathe([(.14,-.03),(.153,-.025),(.153,.025),(.14,.03)],30,1.06,.82),(0,.005,1.03)),'leder','pelvis',tint=(.2,.11,.07));F.add(tr(box(.075,.02,.06,.007),(0,-.13,1.03)),'metall','pelvis',tint=G)
    F.add(tr(lathe([(.143,1.02),(.155,.96),(.172,.87)],30,1.06,.86,0,360,.008,8),(0,.005,0)),'metall','pelvis',tint=S)
    if T:
        fr=ragged(.092,.1,1.0,.5,0,0,14,16,3,0,.01,.04,-.4)
        for y,k in((-.158,1),(.16,-1)): F.add(tr(fr.copy(),(0,y,0)),'stoff','pelvis',tint=T,ang=70,wf=lambda c:{'pelvis':max(.02,(c.z-.55)*2.1),'thigh.L':max(.02,.45-(c.z-.55)*.9+c.x),'thigh.R':max(.02,.45-(c.z-.55)*.9-c.x)})
    F.pairadd(lambda:join(*[tr(lathe([(.01,.075),(.055,.067),(.09,.036),(.103,-.01),(.104,-.035)],22,1.,1.1,0,360,.007,9),(.222+i*.014,.005,1.43+z),(0,26,0),(r/.11,)*3) for i,(r,z) in enumerate(((.112,0),(.098,-.045),(.085,-.085)))]),'metall','uarm',tint=S,ang=45)
    F.pairadd(lambda:tr(lathe([(.104,-.043),(.111,-.036),(.104,-.029)],22,1.,1.1),(.222,.005,1.43),(0,26,0)),'metall','uarm',tint=G)
    F.pairadd(lambda:tube([(.215,.01,1.38),(.245,.02,1.27),(.27,.03,1.15)],[.056,.054,.05],n=9,res=16),'metall','uarm',tint=S);F.pairadd(lambda:tr(sph(.058,.95,1.1,.95,16,12),(.272,.03,1.145)),'metall','farm',tint=G)
    F.pairadd(lambda:tr(lathe([(.034,-.12),(.041,-.09),(.054,.03),(.056,.1)],18,1,1.05,0,360,.006,9),(.292,.006,1.0),(-10,-8,0)),'metall','farm',tint=S)
    F.pairadd(lambda:join(tr(lathe([(.04,.06),(.05,.1),(.062,.13)],16,1,1.1,0,360,.005,6),(.31,-.03,.79),(-6,-4,0)),tr(sph(.047,.75,1.05,1.,14,10),(.325,-.035,.825))),'metall','hand',tint=S)
    F.pairadd(lambda:bonehand(),'leder','hand',tint=(.14,.1,.09))
    F.pairadd(lambda:tr(lathe([(.09,.05),(.094,-.05),(.082,-.22),(.07,-.36)],20,1,1.06,0,360,.007,12),(.104,-.004,.9),(1,1.5,0)),'metall','thigh',tint=S)
    F.pairadd(lambda:join(tr(sph(.07,.95,1.05,.9,16,12),(.115,-.02,.5)),tr(prism([(-.03,-.05),(.0,-.065),(.03,-.05),(.05,0),(.03,.05),(0,.065),(-.03,.05),(-.05,0)],.02,.007,2),(.115,-.09,.505))),'metall','shin',tint=G)
    F.pairadd(lambda:tr(lathe([(.046,-.2),(.053,-.13),(.068,.02),(.066,.13)],20,1,1.08,0,360,.007,10),(.115,.008,.31)),'metall','shin',tint=S)
    F.pairadd(lambda:join(tr(sph(.056,.9,1.1,.9,14,10),(.115,.015,.075)),*[tr(lathe([(.001,.045),(.03,.038),(.052,.014),(.058,-.03)],14,1.,.75,0,360,.005,7),(.12,-.04-.04*i,.045-.008*i),(16,0,0),(1-.07*i,)*3) for i in range(4)]),'metall','foot',tint=S)
    # Helm
    hz=1.6;F.add(tr(lathe([(.09,-.045),(.1,.0),(.103,.07),(.1,.13),(.082,.175),(.045,.205),(.001,.215)],30,.94,1.16,0,360,.006,22),(0,-.0,hz)),'metall','head',tint=S,ang=45)
    F.add(tube([(0,-.119,hz+.085),(0,-.112,hz+.15),(0,-.06,hz+.208),(0,.03,hz+.215),(0,.105,hz+.15),(0,.12,hz+.05)],[.007,.009,.012,.013,.01,.006],n=22,res=8),'metall','head',tint=G)
    F.add(join(tr(lathe([(.107,-.008),(.112,-.004),(.112,.006),(.107,.01)],30,.94,1.16,-70,70),(0,-.002,hz+.112)),tr(lathe([(.107,-.008),(.112,-.004),(.112,.006),(.107,.01)],30,.94,1.16,-70,70),(0,-.002,hz+.075)),tr(prism([(-.012,-.1),(.012,-.1),(.009,.0),(-.009,.0)],.016,.004,1),(0,-.123,hz+.072),(-3,0,0))),'metall','head',tint=G)
    F.add(tr(lathe([(.1055,-.012),(.1055,.012)],26,.94,1.17,-58,58),(0,-.001,hz+.094)),'licht' if auge else 'leder','head',tint=auge or (.01,.01,.012),wear=0)
    F.add(join(*[tr(sph(.0062,1,.7,1,8,6),(math.sin(math.radians(a))*.099,-math.cos(math.radians(a))*.121,hz+z)) for a in(-34,-24,-14,14,24,34) for z in(.03,.008,-.014)]),'leder','head',tint=(.02,.02,.02))
    if feder:
        fe=[tube([(0,.05,hz+.2),(k*.02,.09,hz+.3),(k*.035,.19,hz+.32),(k*.03,.28,hz+.2),(k*.02,.31,hz+.06)],[(.012,.012),(.022,.034),(.026,.04),(.02,.034),.003],n=20,res=9) for k in(-1,0,1)];F.add(rough_(join(*fe),.02,38,4),'stoff','head',tint=feder,ang=20)
def umhang(F,t,w0=.18,w1=.3,z1=.16,holes=-.4,tear=.03,seed=2): F.add(ragged(w0,w1,1.47,z1,.12,.22,26,24,seed,.09,.022,tear,holes),'stoff','chest',tint=t,wf=cw(F,(1.47,z1)),ang=75)
def ritter(dunkel=False,held=True):
    F=Fig('schwarzritter' if dunkel else 'ritter',1.08 if dunkel else 1.);rig(F,cape=True)
    if dunkel:
        platte(F,(.17,.16,.19),(.42,.1,.08),(.16,.02,.03),auge=(1.,.14,.05),feder=None);umhang(F,(.1,.02,.03),tear=.09,holes=-.4)
        for k in(-1,1): F.add(tube([(k*.08,.0,1.74),(k*.17,.0,1.8),(k*.2,-.03,1.95)],[.026,.02,.001],n=9,res=8),'bein','head',tint=(.2,.15,.14))
        F.pairadd(lambda:join(*[spike((.24,y,1.5),(.6,y*3,1),.13,.018) for y in(-.04,.05)]),'metall','uarm',tint=(.2,.18,.2));halte(F,[(tr(b,sc=1.25),m,(.3,.27,.3) if m=='metall' else t,a) for b,m,t,a in W.schwert(1)])
    else:
        platte(F,(.64,.66,.72),(1.,.7,.26),(.12,.2,.55));umhang(F,(.12,.18,.5));halte(F,W.schwert(2))
        for bm,m,t,a in W.schild(): F.add(tr(bm,(.42,-.03,.94),(0,0,82)),m,'farm.L',tint=t,ang=a)
    return F
def robe(F,T,G,T2):
    def rock():
        b=lathe([(.135,1.06),(.15,.95),(.2,.6),(.265,.25),(.31,.035)],54,1.05,.92,0,360,.0,22)
        for v in b.verts:
            a=math.atan2(v.co.x,-v.co.y);t=max(0,(1.0-v.co.z));k=1+t*(.085*math.sin(a*9+v.co.z*2)+.045*math.sin(a*17+1));v.co.x*=k;v.co.y*=k
        return solid(b,.008)
    def wf(c):
        t=max(0,min(1,(1.02-c.z)/.9));s=max(0,min(1,c.x*4+.5));f=max(0,min(1,.5-c.y*2.2));return {'pelvis':1.02-t*.62,'thigh.L':t*.42*s,'thigh.R':t*.42*(1-s),'shin.L':t*t*.26*s,'shin.R':t*t*.26*(1-s)}
    F.add(rock(),'stoff','pelvis',tint=T,ang=75,wf=wf,tintf=lambda c:(1,1,1) if c.z>.1 else tuple(g/max(t,.02) for g,t in zip(G,T)))
    F.add(tr(lathe([(.14,1.0),(.146,1.12),(.168,1.28),(.17,1.4),(.1,1.49)],30,1.06,.8,0,360,.008,16),(0,.01,0)),'stoff','chest',tint=T,ang=60)
    F.add(tr(ragged(.075,.085,1.44,.3,0,0,8,26,6,0,.004,.01,-.5),(0,-.155,0)),'stoff','pelvis',tint=T2,ang=70,wf=lambda c:{'chest':1} if c.z>1.12 else dict(wf(c),**({'spine':(c.z-.95)*4} if c.z>.95 else {})))
    F.add(tr(lathe([(.145,-.025),(.158,-.02),(.158,.02),(.145,.025)],30,1.06,.86),(0,.0,1.04)),'leder','pelvis',tint=(.24,.13,.07));F.add(tr(lathe([(0,-.012),(.034,-.01),(.034,.01),(0,.012)],16),(0,-.142,1.04),(90,0,0)),'metall','pelvis',tint=G)
    F.pairadd(lambda:tr(sph(.028,1,.8,1.4,10,8),(.12,-.11,.97)),'licht','pelvis',tint=(.2,.8,.5));F.pairadd(lambda:tube([(.205,.01,1.45),(.245,.02,1.3),(.272,.03,1.15)],[.072,.066,.062],n=9,res=16),'stoff','uarm',tint=T);F.pairadd(lambda:tr(sph(.079,1,1,.95,14,10),(.203,.01,1.435)),'stoff','uarm',tint=T)
    def aerm():
        b=tube([(.27,.03,1.17),(.292,.01,1.0),(.31,-.02,.86)],[.058,.072,.1],n=13,res=20,cap=False);return solid(b,.006)
    F.pairadd(aerm,'stoff','farm',tint=T);F.pairadd(lambda:tube([(.309,-.018,.868),(.311,-.021,.85)],[.104,.106],n=3,res=20,cap=False),'metall','farm',tint=G)
    F.pairadd(lambda:tr(sph(.075,.85,1.5,.6,14,10),(.115,-.05,.045)),'leder','foot',tint=(.16,.09,.07))
    F.add(tr(lathe([(.2,-.05),(.21,-.03),(.17,.04),(.11,.075)],30,1.08,.82,0,360,.01,8),(0,.01,1.44)),'stoff','chest',tint=T2,ang=60);F.add(tr(lathe([(.206,-.058),(.216,-.05),(.21,-.035)],30,1.08,.82),(0,.01,1.44)),'metall','chest',tint=G)
def kapuze(F,T,tief=.13,spitze=.12):
    vs=[];fs=[];nu,nv=22,14
    for i in range(nv+1):
        t=i/nv
        for j in range(nu+1):
            a=math.radians(-150+300*j/nu);r=.112*(1-.12*t);y=-tief+t*(tief+.1);sp=max(0,math.cos(a));k=1-(max(0,t-.62)/.38)**2*.92
            vs.append((math.sin(a)*r*k*.98,y+(spitze*sp*t**3)+(.03*(1-sp) if t<.2 else 0)*0,1.69+math.cos(a)*r*1.18*k+.0*t+.018*sp*(1-t)))
    for i in range(nv):
        for j in range(nu): q=i*(nu+1)+j;fs.append((q,q+1,q+nu+2,q+nu+1))
    import kit;F.add(solid(kit._bm(vs,fs),.011),'stoff','head',tint=T,ang=75);F.add(tr(lathe([(.17,-.05),(.15,.02),(.1,.085),(.085,.12)],28,1.08,.9,0,360,.012,10),(0,.02,1.47)),'stoff','neck',tint=T,ang=70)
def magier(kult=False):
    F=Fig('kultist' if kult else 'magier');rig(F,cape=True,jaw=kult);T,G,T2=((.2,.03,.035),(.5,.36,.18),(.05,.03,.035)) if kult else ((.11,.12,.4),(1.,.7,.26),(.3,.12,.5))
    robe(F,T,G,T2);umhang(F,T2 if not kult else (.09,.02,.025),.19,.32,.1,-.4,.09 if kult else .02,8);kapuze(F,T if not kult else (.13,.025,.03),.125 if not kult else .1)
    if kult:
        headbones(F,(.75,.68,.55),sc=.98,z=1.59,eye=(1.,.25,.05),y=.02);F.pairadd(bonehand,'bein','hand',tint=(.75,.68,.55));halte(F,[(b,m,(1.,.2,.05) if m=='licht' else tuple(x*.5 for x in t),a) for b,m,t,a in W.stab(1)])
    else:
        gesicht(F,(1.,.74,.6),augen=(.1,.3,.6));F.pairadd(bonehand,'fleisch','hand',tint=(1.,.74,.6));bt=[tube([(x,-.075+abs(x)*.5,1.605+abs(x)*.5),(x*.9,-.115,1.53),(x*.6,-.135,1.42),(x*.2,-.14,1.27-.0*abs(x))],[.02,.026,.02,.002],n=14,res=8) for x in(-.05,-.028,0,.028,.05)]+[tube([(k*.005,-.1,1.638),(k*.035,-.102,1.63),(k*.062,-.095,1.585)],[.009,.011,.002],n=8,res=7) for k in(-1,1)]
        F.add(rough_(join(*bt),.006,60,3),'stoff','head',tint=(.86,.86,.88),ang=30);F.add(join(*[tube([(k*.015,-.093,1.706),(k*.04,-.097,1.716),(k*.062,-.08,1.705)],[.006,.009,.003],n=7,res=6) for k in(-1,1)]),'stoff','head',tint=(.86,.86,.88));halte(F,W.stab(2))
    return F
def pelz(P,r,t,F,b,seed=3,amp=.03): F.add(rough_(fuse([tr(sph(r,1,1,.85,8,6),p) for p in P],r*.27,1,.6),amp,46,seed),'stoff',b,tint=t,ang=20)
def barbar():
    F=Fig('barbar',1.1);rig(F);leib(F,1.42,(1.,.68,.5),w=1.12);sk=(1.,.68,.5);F.pairadd(bonehand,'fleisch','hand',tint=sk,ang=80);f=(.34,.24,.15)
    F.add(tr(lathe([(.15,-.045),(.172,-.04),(.172,.04),(.15,.045)],30,1.08,.84),(0,.0,1.0)),'leder','pelvis',tint=(.3,.16,.08));s,j,a,b=skull(1.7);F.add(tr(join(s,j,a),(0,-.145,.955),(8,0,0),.62),'bein','pelvis',tint=(.85,.76,.58),ang=60)
    for k in range(9):
        a=math.radians(k*40);p=ragged(.062,.058,1.0,.56,0,0,7,10,10+k,0,.006,.1,-.4);tr(p,(0,-.158,0));q=Matrix.Rotation(a,4,'Z');p.transform(q);sx=math.sin(a);F.add(p,'leder' if k%2 else 'stoff','pelvis',tint=(.28,.15,.08) if k%2 else (.4,.09,.06),ang=70,wf=lambda c:{'pelvis':max(.05,(c.z-.55)*2.),'thigh.L':max(.02,.45-(c.z-.6)*.9+c.x*1.5),'thigh.R':max(.02,.45-(c.z-.6)*.9-c.x*1.5)})
    pelz([(math.sin(a)*.21,.02+math.cos(a)*.115,1.49+.02*math.cos(a)) for a in np.linspace(-2.5,2.5,17)],.062,f,F,'chest',3,.05)
    F.add(join(tube([(.16,-.13,1.46),(.02,-.17,1.3),(-.13,-.13,1.08)],[(.028,.009)]*3,n=15,res=8,up=(0,-1,0)),tube([(.16,.12,1.46),(.0,.145,1.28),(-.13,.12,1.08)],[(.028,.009)]*3,n=15,res=8,up=(0,1,0))),'leder','chest',tint=(.24,.13,.07));F.add(tr(lathe([(0,-.012),(.045,-.01),(.05,0),(.045,.01),(0,.012)],16),(.0,-.176,1.3),(84,0,0)),'metall','chest',tint=(1.,.65,.25))
    F.add(tr(join(*[tr(lathe([(.01,.075),(.055,.067),(.09,.036),(.108,-.02)],20,1.,1.1,0,360,.008,9),(-.245-i*.018,.005,1.44-.055*i),(0,-28,0),(1.08-.14*i,)*3) for i in(0,1)])),'metall','uarm.R',tint=(.42,.4,.42));F.add(join(*[spike((-.28,y,1.51),(-.7,y*3,1),.12,.02) for y in(-.05,.0,.05)]),'bein','uarm.R',tint=(.8,.7,.5))
    F.pairadd(lambda:tr(lathe([(.05,-.1),(.066,-.05),(.086,.06),(.088,.09)],18,1,1.05,0,360,.008,8),(.292,.008,1.0),(-10,-8,0)),'leder','farm',tint=(.28,.15,.08));F.pairadd(lambda:join(*[tr(lathe([(r,-.008),(r+.007,-.006),(r+.007,.006),(r,.008)],18,1,1.05),(.292+z*.13,.008+z*.17,1.0+z),(-10,-8,0)) for z,r in((-.07,.064),(.0,.077),(.07,.088))]),'metall','farm',tint=(.6,.45,.25))
    F.pairadd(lambda:tr(lathe([(.056,-.26),(.062,-.16),(.082,.0),(.088,.06)],18,1,1.1,0,360,.01,9),(.115,.01,.34)),'leder','shin',tint=(.26,.15,.09));F.pairadd(lambda:tr(sph(.08,.8,1.55,.62,14,10),(.117,-.05,.048)),'leder','foot',tint=(.2,.11,.07))
    for k,q in((1,'L'),(-1,'R')): pelz([(k*.115+math.sin(a)*.078,.01+math.cos(a)*.085,.41) for a in np.linspace(0,2*math.pi,10)[:-1]],.034,f,F,'shin.'+q,5,.026)
    # Hörnerhelm, Bart, Zöpfe
    F.add(tr(lathe([(.093,.0),(.096,.05),(.083,.105),(.045,.14),(.001,.148)],26,.95,1.14,0,360,.008,16),(0,.0,1.7)),'metall','head',tint=(.45,.42,.42));F.add(join(tr(lathe([(.095,-.014),(.104,-.012),(.104,.014),(.095,.016)],26,.95,1.14),(0,0,1.704)),tube([(0,-.115,1.7),(0,-.1,1.79),(0,-.02,1.853),(0,.09,1.79),(0,.11,1.7)],[(.012,.006)]*5,n=17,res=6),tr(prism([(-.013,0),(.013,0),(.01,-.075),(0,-.085),(-.01,-.075)],.012,.003,1),(0,-.116,1.7),(6,0,0))),'metall','head',tint=(.85,.6,.28))
    F.pairadd(lambda:tube([(.085,.0,1.73),(.17,.0,1.75),(.225,-.03,1.84),(.215,-.07,1.96)],[.033,.031,.022,.001],n=18,res=10),'bein','grip' if 0 else 'uarm') if 0 else [F.add(tube([(k*.085,.0,1.73),(k*.17,.0,1.75),(k*.225,-.03,1.84),(k*.215,-.07,1.96)],[.033,.031,.022,.001],n=18,res=10),'bein','head',tint=(.82,.72,.54)) for k in(-1,1)]
    ba=[tube([(x,-.07+abs(x)*.6,1.61+abs(x)*.9),(x*1.05,-.115,1.55),(x*.7,-.135,1.47),(x*.45,-.135,1.4)],[.021,.03,.024,.003],n=13,res=8) for x in(-.062,-.036,-.012,.012,.036,.062)]+[tube([(k*.004,-.1,1.638),(k*.04,-.104,1.625),(k*.06,-.115,1.56),(k*.055,-.13,1.5)],[.01,.014,.011,.003],n=10,res=7) for k in(-1,1)];F.add(rough_(join(*ba),.006,55,3),'stoff','head',tint=(.62,.25,.08),ang=30)
    halte(F,W.axt(2));return F
def schurkin():
    F=Fig('schurkin',.97);rig(F,cape=True);leib(F,.86,(.17,.13,.16),kopf=False,w=.95,stoff='leder');gesicht(F,(1.,.72,.58),augen=(.35,.7,.25));L=(.2,.14,.17);R=(.5,.09,.14)
    F.add(tr(lathe([(.118,1.0),(.112,1.1),(.13,1.2),(.152,1.31),(.15,1.4),(.09,1.475)],30,1.04,.86,0,360,.008,16),(0,-.0,0)),'leder','chest',tint=L,ang=50);F.add(join(*[tube([(-.028,-.128-.006*i,1.16+i*.05),(.028,-.128-.006*i,1.19+i*.05)],.0045,n=3,res=6) for i in range(4)]+[tube([(.028,-.129-.006*i,1.16+i*.05),(-.028,-.129-.006*i,1.19+i*.05)],.0045,n=3,res=6) for i in range(4)]),'leder','chest',tint=(.6,.45,.3))
    F.add(rough_(tr(sph(.077,.98,1.14,.82,20,14),(0,-.028,1.625)),.005,30,4),'stoff','head',tint=R,ang=60)
    for z,t,w in((1.02,(.3,.17,.1),.128),(.965,R,.136)): F.add(tr(lathe([(w,-.018),(w+.01,-.016),(w+.01,.016),(w,.018)],30,1.06,.9),(0,.0,z),(0,5 if z>1 else -7,0)),'leder','pelvis',tint=t)
    F.add(tr(box(.05,.018,.045,.006),(0,-.128,1.02)),'metall','pelvis',tint=(1.,.7,.3));F.add(join(*[tr(box(.06,.045,.075,.012),(x,y,.96),(0,0,r)) for x,y,r in((.125,-.07,50),(-.135,-.05,-60),(.13,.08,120))]),'leder','pelvis',tint=(.3,.17,.1))
    for k in range(3):
        p=ragged(.055,.05,.97,.62,0,0,7,10,20+k,0,.006,.05,-.4);tr(p,(0,-.135,0));p.transform(Matrix.Rotation(math.radians((k-1)*62+180),4,'Z'));F.add(p,'leder','pelvis',tint=L,ang=70)
    F.pairadd(lambda:join(*[tr(lathe([(.01,.07),(.05,.062),(.08,.034),(.09,-.015)],18,1.,1.1,0,360,.007,8),(.2+i*.016,.005,1.415-.045*i),(0,26,0),(.9-.12*i,)*3) for i in(0,1)]),'leder','uarm',tint=R,ang=50)
    F.pairadd(lambda:tr(lathe([(.036,-.11),(.042,-.07),(.055,.06),(.056,.09)],16,1,1.05,0,360,.006,8),(.292,.008,1.0),(-10,-8,0)),'leder','farm',tint=R);F.pairadd(lambda:join(*[tr(lathe([(r,-.006),(r+.005,-.005),(r+.005,.005),(r,.006)],16,1,1.05),(.292+z*.13,.008+z*.17,1.0+z),(-10,-8,0)) for z,r in((-.06,.046),(.0,.054),(.06,.059))]),'metall','farm',tint=(.75,.6,.35));F.pairadd(bonehand,'leder','hand',tint=(.13,.1,.11))
    F.pairadd(lambda:tr(lathe([(.048,-.3),(.05,-.2),(.066,-.02),(.07,.1),(.076,.12)],18,1,1.1,0,360,.008,12),(.115,.008,.38)),'leder','shin',tint=(.15,.1,.1));F.pairadd(lambda:tr(sph(.066,.85,1.7,.62,14,10),(.117,-.045,.042)),'leder','foot',tint=(.13,.09,.09))
    kapuze(F,(.12,.1,.14),.115,.07);umhang(F,(.12,.1,.14),.15,.24,.5,-.4,.06,12);halte(F,W.dolch(2));halte(F,W.dolch(2),'L');return F
def skelett():
    F=Fig('skelett',1.);rig(F,jaw=True);B=(.82,.74,.58);skeleton(F,B);headbones(F,B,eye=(1.,.35,.06));R=(.4,.3,.24)
    F.add(tr(lathe([(.1,.0),(.103,.05),(.088,.1),(.05,.135),(.001,.142)],20,.95,1.14,0,360,.008,12),(0,.01,1.735),(-5,3,0)),'metall','head',tint=R);F.add(tr(lathe([(.102,-.01),(.112,-.006),(.112,.008),(.102,.012)],20,.95,1.14),(0,.01,1.738),(-5,3,0)),'metall','head',tint=(.5,.36,.22))
    F.add(tr(lathe([(.01,.075),(.055,.067),(.09,.036),(.105,-.02)],16,1.,1.1,0,360,.007,8),(-.222,.005,1.42),(0,-26,0)),'metall','uarm.R',tint=R);F.add(tube([(-.13,-.11,1.45),(.0,-.135,1.3),(.13,-.1,1.12)],[(.02,.006)]*3,n=12,res=6,up=(0,-1,0)),'leder','chest',tint=(.24,.14,.09));F.add(tube([(-.13,.1,1.45),(.0,.12,1.3),(.13,.08,1.12)],[(.02,.006)]*3,n=12,res=6,up=(0,1,0)),'leder','chest',tint=(.24,.14,.09))
    F.add(tr(lathe([(.13,-.022),(.14,-.02),(.14,.02),(.13,.022)],24,1.04,.72),(0,0,1.01)),'leder','pelvis',tint=(.22,.13,.08))
    for y,k in((-.105,31),(.11,32)): F.add(tr(ragged(.085,.07,1.0,.6,0,0,9,10,k,0,.01,.12,-.4),(0,y,0)),'stoff','pelvis',tint=(.27,.19,.13),ang=70,wf=lambda c:{'pelvis':max(.05,(c.z-.55)*2.1),'thigh.L':max(.02,.45-(c.z-.55)*.9+c.x),'thigh.R':max(.02,.45-(c.z-.55)*.9-c.x)})
    halte(F,[(b,m,(.45,.36,.3) if m=='metall' else t,a) for b,m,t,a in W.schwert(1)[:3]]);return F
def ghul():
    J2=dict(J,sh=(.2,-.12,1.25),el=(.3,-.1,.93),wr=(.33,-.26,.67),ha=(.335,-.33,.56),knee=(.15,-.14,.52),hip=(.1,.05,.86),ank=(.13,.06,.12),toe=(.14,-.12,.03));F=Fig('ghul',1.);rig(F,jaw=True,J=J2)
    for b,h,t in(('pelvis',(0,.05,.88),(0,.03,.98)),('spine',(0,.03,.98),(0,0,1.12)),('chest',(0,0,1.12),(0,-.1,1.3)),('neck',(0,-.12,1.3),(0,-.22,1.34)),('head',(0,-.22,1.34),(0,-.3,1.5)),('jaw',(0,-.24,1.36),(0,-.38,1.28))): F.bones[b]=(F.bones[b][0],V(*h),V(*t))
    T=(.62,.68,.55);M=[tr(sph(.115,1.1,.85,.9),(0,.04,.92)),tr(sph(.09,1.05,.9,1.3),(0,.02,1.05)),tr(sph(.15,1.12,.95,.95),(0,-.04,1.2),(30,0,0)),tube([(0,-.08,1.28),(0,-.18,1.33),(0,-.25,1.38)],[.075,.055,.052],n=7)]+[tr(sph(.026,1,1.4,1),(0,.1-.035*i,.98+.06*i)) for i in range(6)]
    for k in(-1,1): M+=[tr(sph(.062),(k*.2,-.1,1.26)),muskel((k*.05,-.08,1.3),(k*.2,-.1,1.28),.05),muskel((k*.2,-.12,1.25),(k*.3,-.1,.93),.046,1.1),muskel((k*.3,-.1,.95),(k*.33,-.26,.67),.041,1.15),muskel((k*.1,.04,.88),(k*.15,-.13,.52),.075,1.1),muskel((k*.15,-.12,.54),(k*.13,.06,.12),.05,1.2),tr(sph(.045),(k*.15,-.13,.52)),tube([(k*.142,-.03,.3),(k*.132,.045,.14),(k*.132,.03,.05)],[.04,.032,.036],n=6)]
    M+=[tube([(k*.03,-.165+.012*i,1.22-.042*i),(k*(.12-.008*i),-.115+.01*i,1.215-.042*i),(k*(.142-.012*i),.0,1.22-.042*i)],.012,n=7,res=6) for k in(-1,1) for i in range(4)]+[tr(sph(.115,1.02,.9,1.1),(0,-.0,1.12))]
    bd=rough_(fuse(M,.0125,3,.5),.006,20,2);NB=[(n,F.bones[n][1],F.bones[n][2]) for n in F.order if n.split('.')[0] in('pelvis','spine','chest','neck','uarm','farm','thigh','shin')]
    def wf(c):
        R={};k='.L' if c.x>0 else '.R'
        for n,h,t in NB:
            q=n.split('.')[0]
            if '.' in n and not n.endswith(k): continue
            if q in('uarm','farm') and abs(c.x)<.15: continue
            if q in('thigh','shin') and c.z>.96: continue
            d=t-h;u=max(0,min(1,(c-h).dot(d)/max(d.length_squared,1e-9)));R[n]=1/((c-h-d*u).length+.015)**4
        return R
    F.add(bd,'fleisch','chest',tint=T,ang=80,wf=wf,tintf=lambda c:(1,1,1) if noise.noise(c*7)<.25 else (.8,.45,.42))
    o=V(0,-.27,1.36);H=[tr(sph(.085,.92,1.15,1.),o+V(0,.0,.06)),tr(sph(.055,1,1.,.9),o+V(0,-.06,.01)),tube([o+V(-.055,-.07,.07),o+V(0,-.09,.06),o+V(.055,-.07,.07)],[.014,.013,.014],n=7)];cut=[tr(sph(.021,1.1,1.,.95),o+V(k*.034,-.1,.043)) for k in(-1,1)]+[tr(sph(.009,.8,1.5,1.4),o+V(k*.01,-.118,.015)) for k in(-1,1)]
    F.add(rough_(fuse(H,.0068,3,.6,cut),.004,26,6),'fleisch','head',tint=T,ang=80);F.add(join(*[tube([o+V(k*.075,.0,.05),o+V(k*.12,.03,.07),o+V(k*.15,.07,.12)],[(.022,.01),(.018,.007),.001],n=8,res=7) for k in(-1,1)]),'fleisch','head',tint=T)
    F.add(fuse([tube([o+V(k*.06,.0,.0),o+V(k*.05,-.05,-.055),o+V(k*.02,-.105,-.075),o+V(0,-.11,-.075)],[.018,.017,.015,.015],n=9) for k in(-1,1)],.0075,2,.6),'fleisch','jaw',tint=T,ang=80)
    F.add(join(*[tube([o+V(x,-.112+x*x*22,-.018),o+V(x,-.115+x*x*22,-.052)],[.0055,.0006],n=4,res=5) for x in np.linspace(-.04,.04,9)]),'bein','head',tint=(.8,.72,.5));F.add(join(*[tube([o+V(x,-.1+x*x*22,-.066),o+V(x,-.1+x*x*22,-.03)],[.0055,.0006],n=4,res=5) for x in np.linspace(-.036,.036,8)]),'bein','jaw',tint=(.8,.72,.5));F.add(tr(sph(.04,1,1.4,.8,10,8),o+V(0,-.05,-.035)),'fleisch','head',tint=(.3,.03,.03))
    for k in(-1,1): F.add(tr(sph(.0095,u=10,v=8),o+V(k*.033,-.084,.043)),'licht','head',tint=(.65,1.,.2))
    def krallen():
        L=[];x,y,z=J2['ha']
        for i in range(4): e=(i-1.5)*.024;L.append(tube([(x+e*.6,y+.045,z+.07),(x+e,y-.0,z+.01),(x+e*1.2,y-.02,z-.05),(x+e*1.2,y-.005,z-.075)],[.0165,.013,.0105,.008],n=10,res=7))
        return join(*L,tube([(x-.03,y+.04,z+.06),(x-.05,y,z+.0),(x-.045,y-.02,z-.03)],[.015,.012,.007],n=7,res=7),tr(sph(.033,1,.9,1.2,8,6),(x,y+.05,z+.08)))
    F.pairadd(krallen,'fleisch','hand',tint=(.5,.5,.42),ang=70);F.pairadd(lambda:join(*[tube([(J2['ha'][0]+(i-1.5)*.0288,J2['ha'][1]-.006,J2['ha'][2]-.07),(J2['ha'][0]+(i-1.5)*.03,J2['ha'][1]-.01,J2['ha'][2]-.11),(J2['ha'][0]+(i-1.5)*.03,J2['ha'][1]+.02,J2['ha'][2]-.16)],[.0085,.0065,.0005],n=7,res=6) for i in range(4)]),'bein','hand',tint=(.2,.15,.13))
    F.pairadd(lambda:tr(sph(.055,.85,1.9,.55,12,8),(.135,-.04,.04)),'fleisch','foot',tint=T);F.add(tr(lathe([(.125,-.03),(.14,-.02),(.14,.02),(.125,.03)],24,1.04,.86),(0,.045,.9)),'leder','pelvis',tint=(.2,.13,.09))
    for y,k in((-.075,41),(.16,42)): F.add(tr(ragged(.1,.075,.9,.52,0,0,9,10,k,0,.01,.14,-.4),(0,y,0)),'stoff','pelvis',tint=(.24,.16,.12),ang=70,wf=lambda c:{'pelvis':max(.05,(c.z-.45)*2.1),'thigh.L':max(.02,.45-(c.z-.5)*.9+c.x),'thigh.R':max(.02,.45-(c.z-.5)*.9-c.x)})
    return F
ALLE=dict(ritter=(ritter,.8),magier=(magier,.8),barbar=(barbar,.8),schurkin=(schurkin,.8),skelett=(skelett,.42),ghul=(ghul,.5),schwarzritter=(lambda:ritter(True),.42),kultist=(lambda:magier(True),.45))
if __name__=='__main__':
    for n in sys.argv[1:] or ALLE:
        reset();f,d=ALLE[n];F=f();F.build(dec=d);export(f'{OUT}/{n}.glb',[F.arm,F.ob]);shot(f'/tmp/kz/{n}.jpg',[F.ob],views=((-28,4),(150,8)),res=(390,560),zoom=2.7,samples=16,foc=(0,0,1.02*F.S,1.12*F.S))
