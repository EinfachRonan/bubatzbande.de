# Bubatzbande, Teil 1: die spielbaren Helden Kleine Nille, Fokuhilamann, Mr. Mollymann (nach site/bande/img)
from mensch import *
from kit import _bm
SK=(Vector((0,.016,.034)),Vector((.080,.098,.090)))
def wurzel(az,el,k=1.): a,e=math.radians(az),math.radians(el);n=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));p=SK[0]+Vector((n.x*SK[1].x,n.y*SK[1].y,n.z*SK[1].z))*k;return p,Vector((n.x/SK[1].x,n.y/SK[1].y,n.z/SK[1].z)).normalized()
def wuchs(az,el,l,fluss,heben=.6,steif=.55,n=7,raus=1.09,schwer=.0):
    """Strähne wächst aus dem Kopf und biegt sich in Richtung fluss, ohne den Kopf zu durchdringen"""
    p,no=wurzel(az,el,.97);d=(no*heben+Vector(fluss(p,0) if callable(fluss) else fluss).normalized()*(1-heben)).normalized();P=[p];s=l/(n-1)
    for i in range(n-1):
        f=Vector(fluss(P[-1],i/(n-1)) if callable(fluss) else fluss);d=(d*steif+f.normalized()*(1-steif)+Vector((0,0,-schwer*i/n))).normalized();q=P[-1]+d*s;e=q-SK[0];m=math.sqrt((e.x/SK[1].x)**2+(e.y/SK[1].y)**2+(e.z/SK[1].z)**2)
        if m<raus and q.z>-.09: q=SK[0]+e*(raus/m)
        P.append(q)
    return P
def kappe_haar(F,M,farbe,k=1.075,grenze=None):
    """Haaransatz: dunkle Schale unter den Strähnen"""
    t=Ton((-.11,-.12,-.13),(.11,.15,.15),.0045);t.plus(ell(tuple(SK[0]),tuple(SK[1]*k)),0);g=grenze or (lambda x,y,z:-(z-.052+np.clip(y+.055,0,1)*1.05-np.abs(x)*.12));t.d=smax(t.d,g(t.P[...,0],t.P[...,1],t.P[...,2]).astype(np.float32),.006);F.add(M(t.netz(1)),'haar','head',tint=tuple(c*.55 for c in farbe),ang=80)
def haare(F,M,L,farben,seed=1,bone='head',wf=None):
    r=random.Random(seed);G=[[] for _ in farben]
    for P,b,*fl in L: u=tuple((P[0]-SK[0]).normalized());f=fl[0] if fl else .42;G[r.randrange(len(farben))].append((straehne(P,b,f,n=len(P)*2+1,res=7,up=u),straehne(grob(P,5),b*1.03,f*1.05,n=5,res=4,up=u)))
    for g,c in zip(G,farben):
        if g: F.add(M(join(*[x[0] for x in g])),'haar',bone,tint=c,ang=80,wf=wf,leicht=M(join(*[x[1] for x in g])))
def lederrock(F,m,tint,z0=1.0,l=.30,n=7,seed=1,b=.075,saum_=None,bone_w=None):
    from stil import rockgewicht
    r=random.Random(seed)
    for i in range(n):
        a=math.radians(-180+360*(i+.5)/n);t=Ton((-b*1.5,-.03,-l-.03),(b*1.5,.03,.02),.006);t.plus(quader((0,0,-l/2),(b*1.9,.013,l),.006),0);t.drauf(lambda P,i=i:.004*np.sin(P[...,0]*48+i)*np.clip(-P[...,2]*4,0,1));q=t.netz(1);M=Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-.158-(.010 if i%2 else 0),z0))@Matrix.Rotation(math.radians(-13+r.uniform(-2,2)),4,'X');q.transform(M);F.add(q,m,'pelvis',tint=tint,wf=rockgewicht(z0,z0-l*1.3),ang=60)
def nille():
    """Kleine Nille: Schurke mit schwarzem, zerzaustem Haar, Dreitagebart und schiefem Grinsen; Kapuzenmantel, Lederriemen, zwei Dolche"""
    F=Fein('nille',.98);rig(F);B=(.012,.011,.013);LE=(.075,.036,.020);ST=(.028,.030,.034);HA=(.50,.27,.165)
    t,M=kopf(F,ton=HA,auge=(.16,.075,.025),brauen=(.010,.008,.008),bart=(.045,.028,.020),stoppel=.80,mund='grins',lid=.0088,brauform=(-.75,-13),kiefer=1.06,kinn=1.08,nase=1.03,braue=1.35,braudick=1.35,wange=1.1)
    # Kinnbart und Schnurrbart: kurze Haare
    zone=lambda P:(P[:,1]<-.040)&(((P[:,2]<-.080)&(P[:,2]>-.135)&(np.abs(P[:,0])<.028+.25*(-.080-P[:,2])))|((np.abs(P[:,2]+.0450-.12*np.abs(P[:,0]))<.0050)&(np.abs(P[:,0])<.030)&(np.abs(P[:,0])>.002)));fellen(F,t,'head',900,.0024,zone,lambda p:(p.x*2.5,-.15,-1),.011,.0012,(.014,.010,.009),'haar',3,.10,M=M,ng=4,dec=.6)
    kappe_haar(F,M,B);r=random.Random(5);L=[]
    for i in range(230):
        az=r.uniform(-180,180);v=abs(az)<68;el=r.uniform(27 if v else -30 if abs(az)>95 else 8,89);a=math.radians(az);w=r.uniform(-.35,.35)
        if v: L.append((wuchs(az,el,r.uniform(.12,.17),lambda p,q,a=a,w=w:(math.sin(a)*.7+.28+w,.95,.55-1.7*q),.62,.50,raus=1.17),r.uniform(.0085,.0125)))
        else: L.append((wuchs(az,el,r.uniform(.10,.165),lambda p,q,a=a,w=w:(math.sin(a)*.18+w*.5+.25*math.sin(a)*max(0,q-.7)*3,.42+w*.4,-1.05+.5*max(0,q-.6)),.30,.45,raus=1.13),r.uniform(.0085,.0125)))
    for az,l in((-38,.120),(-24,.105),(-12,.075),(30,.085),(44,.105)): L.append((wuchs(az,34,l,lambda p,q,s=math.copysign(1,az):(s*(.9-.5*q),-.35+.4*q,.35-1.9*q),.75,.6,raus=1.13),.0070))
    haare(F,M,L,[B,(.020,.019,.024),(.008,.008,.009)],2)
    # Kleidung
    K=rumpf(1.02,.98,.98);K.drauf(lambda P:falten(P,.0045,(40,14),1));K.minus(quader((0,0,.80),(1,1,.12),0),.01);TK=K.netz(1);BV=flaeche(TK);F.add(TK,'leinen','chest',tint=ST,wf=rumpf_w,ang=75)
    W=rumpf(1.09,1.12,1.10);W.minus(quader((0,0,1.54),(1,1,.17),0),.01).minus(quader((0,0,.86),(1,1,.16),0),.01);W.minus(seil_([(0,-.24,1.50),(0,-.24,1.30),(0,-.24,1.10)],[.085,.05,.018]),.01).beide(lambda k:ell((k*.255,.0,1.40),(.085,.13,.12)),.01,True);W.drauf(lambda P:falten(P,.003,(26,10),4));W=W.netz(1);WV=flaeche(W);F.add(W,'leder','chest',tint=LE,wf=rumpf_w,ang=70)
    # Schnürung, Riemen, Schnallen
    A=[]
    for i in range(5):
        z=1.04+.055*i;w=.018+.008*i
        for s in(-1,1): p,_=aufprall(WV,(s*w*1.5,-.6,z),(0,1,0));q,_=aufprall(WV,(-s*w*1.5,-.6,z+.045),(0,1,0));A.append(tube([p+Vector((0,-.002,0)),(p+q)/2+Vector((0,-.012,0)),q+Vector((0,-.002,0))],.0042,n=8,res=6)) if p and q else None
    F.add(join(*A),'leder','chest',tint=(.20,.11,.055),wf=rumpf_w)
    from grumm import band
    P,N_=band(F,W.copy() if W.is_valid else rumpf(1.09,1.12,1.10).netz(1),[(.17,.02,1.47),(.15,-.10,1.40),(.05,-.16,1.27),(-.07,-.15,1.13),(-.16,-.05,1.02)],.026,.009,'leder',(.045,.022,.013),'chest',rumpf_w,ab=.006,n=46)
    p,no=P[17],N_[17];Q=no.to_track_quat('-Y','Z').to_matrix().to_4x4();Q.translation=p+no*.018;b=join(reifen_eck(.030,.026,.0055),tube([(0,-.006,0),(.034,-.008,.0)],.004,n=4,res=6));b.transform(Q@Matrix.Rotation(math.radians(48),4,'Y'));F.add(b,'messing','chest',tint=(.48,.30,.12),wf=rumpf_w)
    guertel(F,.985,.166,.138,.027);schnalle(F,(0,-.152,.985),.070,.058,(.48,.30,.12),m='messing')
    for x,y,w in((-.13,-.085,38),(.12,-.095,-34),(.165,.02,-85)): c=Ton((-.05,-.04,-.06),(.05,.04,.05),.004);c.plus(quader((0,0,-.012),(.066,.038,.070),.012),0);c.plus(quader((0,-.010,.012),(.072,.030,.034),.010),.0);F.add(tr(c.netz(1),(x,y-.02*(y<0),.945),(0,0,w)),'leder','pelvis',tint=(.13,.062,.032));F.add(tr(sph(.007,1,.7,1,8,6),(x+math.sin(math.radians(w))*.032,y-.02*(y<0)-math.cos(math.radians(w))*.032,.950)),'messing','pelvis',tint=(.5,.32,.13))
    lederrock(F,'leder',(.050,.026,.017),.985,.27,8,2,.066)
    for k in(1,-1):
        bein(F,k,m='leinen',tint=(.030,.027,.028),stiefel=(.062,.030,.018),schaft=.46);stulpe(F,k,.455,.090,tint=(.095,.046,.025));q='L' if k>0 else 'R'
        for z in(.20,.33): F.add(tr(join(reif_((0,0,0),.074+.010*(z>.3),.007,30),tr(reifen_eck(.013,.012,.003),(k*.05,-.062-.008*(z>.3),0),(0,0,k*38))),(k*.123,.012,z)),'leder','shin.'+q,tint=(.03,.016,.011))
        aermel(F,k,tint=ST);x0,x1=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));d=(x1-x0).normalized();Mv=d.to_track_quat('Z','Y').to_matrix().to_4x4()
        # Armschiene mit Platten und Riemen
        S=lambda b,t_,Mv=Mv,x0=x0,x1=x1:(b.transform(Matrix.Translation(x0.lerp(x1,t_))@Mv),b)[1];F.add(S(lathe([(.066,-.085),(.073,-.08),(.068,.0),(.060,.075),(.055,.08),(.050,.078)],36),.56),'leder','farm.'+q,tint=LE,ang=60)
        for t_,r_ in((.28,.074),(.55,.069),(.84,.062)): F.add(S(lathe([(r_-.004,-.011),(r_+.006,-.009),(r_+.006,.009),(r_-.004,.011)],32),t_),'leder','farm.'+q,tint=(.035,.018,.012));F.add(S(join(*[tr(sph(.0065,1,1,.7,8,6),(math.cos(a)*(r_+.007),math.sin(a)*(r_+.007),0)) for a in np.linspace(0,math.tau,7)[:-1]]),t_),'messing','farm.'+q,tint=(.50,.32,.13))
        faust(F,k,m='leder',tint=(.040,.022,.016),g=1.0);faust(F,k,m='haut',tint=HA,g=.955) if 0 else None
        # Schulterleder
        for i in range(3): r_=.105-.004*i;b=lathe([(r_-.012,-.050),(r_,-.046),(r_-.004,.0),(r_*.72,.045),(r_*.3,.062),(0,.064)] if i==0 else [(r_-.010,-.052),(r_,-.048),(r_-.004,-.012),(r_-.012,.0)],30,1.,1.06);F.add(tr(b,(k*(.225+.020*i),.012,1.425-.050*i),(0,k*(28+5*i),0)),'leder','uarm.'+q,tint=(.105,.050,.028) if i%2==0 else LE,ang=60)
    # Kapuzenmantel, Kapuze im Nacken
    C=(.020,.021,.025);prof=[(1.50,.105,.100,.02),(1.45,.200,.135,.02),(1.36,.262,.172,.02),(1.15,.262,.200,.03),(.80,.285,.225,.04),(.42,.325,.255,.05)];m_,pt=mantel(prof,lambda t:62+34*t,lambda t:298-34*t,am=.055,fal=(8,.5),seed=1);F.add(m_,'samt','cape1',tint=C,wf=mantel_w(),ang=70,dec=1.1);F.add(join(saum(pt,t=1.),saum(pt,u=0.),saum(pt,u=1.)),'leder','cape1',tint=(.05,.03,.02),wf=mantel_w())
    H=Ton((-.24,-.21,1.38),(.24,.27,1.66),.0075);H.plus(seil_([(.095,-.135,1.455),(.150,-.02,1.500),(.125,.105,1.535),(0,.155,1.545),(-.125,.105,1.535),(-.150,-.02,1.500),(-.095,-.135,1.455)],[.014,.030,.046,.056,.046,.030,.014]),0).plus(ell((0,.165,1.475),(.105,.050,.085)),.05).minus(ell((0,.035,1.60),(.095,.095,.075)),.03);H.drauf(lambda P:.0035*np.sin(np.arctan2(P[...,0],P[...,1])*7+P[...,2]*60));H.rau(.0025,.02,3);F.add(H.netz(1),'samt','chest',tint=(.030,.031,.036),ang=75)
    F.add(tr(join(reif_((0,0,0),.018,.006,20),tr(sph(.011,1,.6,1,10,7),(0,0,0))),(0,-.158,1.435),(80,0,0)),'messing','chest',tint=(.50,.32,.13));F.add(tau([(-.075,-.142,1.45),(0,-.163,1.432),(.075,-.142,1.45)],.007,34,res=5),'leder','chest',tint=(.09,.045,.025))
    # Dolche: rechts nach vorn, links im Rückgriff
    for k in(-1,1):
        g=griff(F,k);R_=(90,0,0) if k<0 else (-78,0,0);gr='grip.'+('R' if k<0 else 'L');F.add(g(tr(blade([(0,.020),(.05,.023),(.20,.0215),(.29,.013),(.345,.0008)],.0075,.45),(0,0,.095)),R_),'eisen',gr,tint=(.62,.63,.66),ang=22);F.add(g(join(tube([(-.072,.006,.105),(-.038,0,.083),(0,0,.080),(.038,0,.083),(.072,.006,.105)],[(.008,.010),(.010,.012),(.017,.017),(.010,.012),(.008,.010)],n=17,res=9),tr(sph(.017,1,1,.9,14,9),(0,0,-.078)),tr(lathe([(.014,-.012),(.018,-.008),(.018,.004),(.014,.008)],16),(0,0,-.058))),R_),'messing',gr,tint=(.66,.44,.17),ang=45);F.add(g(join(lathe([(0,-.062),(.0125,-.062),(.0145,0),(.0125,.075),(0,.075)],16),*[reif_((0,0,-.045+.0145*i),.0125,.0045,14) for i in range(8)]),R_),'leder',gr,tint=(.030,.017,.012))
    return F
def fokuhila():
    """Fokuhilamann: Schmied mit blonder Löwenmähne vorn kurz, hinten lang; nackte Muskelarme, rostige Platten, Lederschürze, riesiger Schmiedehammer"""
    JF=dict(J,sh=(.265,.01,1.43),el=(.375,.035,1.14),wr=(.42,-.03,.88),ha=(.43,-.055,.785),hip=(.115,0,.93),knee=(.135,-.02,.51),ank=(.14,.02,.10),toe=(.15,-.15,.03))
    F=Fein('fokuhila',1.05);rig(F,JF);HA=(.66,.36,.22);BL=(.62,.37,.095);PL=(.045,.043,.045);AP=(.20,.088,.035)
    t,M=kopf(F,c=(0,-.014,1.735),s=1.17,ton=HA,auge=(.20,.13,.05),brauen=(.34,.18,.045),bart=(.50,.29,.12),stoppel=.45,mund='zahn',lid=.0088,brauform=(-.6,-11),kiefer=1.10,kinn=1.25,nase=1.04,braue=1.5,braudick=1.5,wange=1.0)
    kappe_haar(F,M,BL);r=random.Random(8);L=[]
    for i in range(200):
        az=r.uniform(-180,180);v=abs(az)<78;el=r.uniform(27 if v else -5 if abs(az)>95 else 6,88);a=math.radians(az);w=r.uniform(-.25,.25)
        if v: L.append((wuchs(az,el,r.uniform(.13,.19),lambda p,q,a=a,w=w:(math.sin(a)*(.25+.9*q)+.22+w,.95,.85-2.3*q),.66,.48,raus=1.20),r.uniform(.0110,.0160),.45))
        else: L.append((wuchs(az,el,r.uniform(.14,.20),lambda p,q,a=a,w=w:(math.sin(a)*(.12+1.1*max(0,q-.65))+w*.5,.30+w,-1.+1.9*max(0,q-.70)),.30,.45,raus=1.16),r.uniform(.011,.016),.45))
    for i in range(36): az=r.choice((-1,1))*r.uniform(62,104);L.append((wuchs(az,r.uniform(2,44),r.uniform(.12,.18),lambda p,q,s=math.copysign(1,az):(s*(.05+.9*max(0,q-.7)),.75,-.75+1.4*max(0,q-.72)),.25,.42,raus=1.14),r.uniform(.011,.015),.45))
    haare(F,M,L,[BL,(.76,.50,.16),(.46,.25,.055)],2);L=[]
    for i in range(62):   # hinten lang
        az=r.uniform(108,252);l=r.uniform(.24,.35);a=math.radians(az);L.append((wuchs(az,r.uniform(-22,30),l,lambda p,q,a=a,w=r.uniform(-1,1):(math.sin(a)*.28+.35*math.sin(q*9+w*3)*.6,.30+.9*max(0,q-.72)*3,-1+1.6*max(0,q-.70)*3),.35,.55,n=9,raus=1.12),r.uniform(.013,.019),.48))
    haare(F,M,L,[BL,(.76,.50,.16),(.46,.25,.055)],3,wf=lambda c:{'head':1} if c.z>1.66 else {'head':max(0,(c.z-1.50)/.16),'chest':1-max(0,(c.z-1.50)/.16)})
    # Rumpf, dunkles Hemd mit Kragen
    K=rumpf(1.30,1.22,1.12);K.drauf(lambda P:falten(P,.004,(38,13),2));K.minus(quader((0,0,.80),(1,1,.12),0),.01).minus(seil_([(0,-.20,1.58),(0,-.17,1.47)],[.055,.012]),.012);F.add(K.netz(1),'leinen','chest',tint=(.030,.028,.030),wf=rumpf_w,ang=75)
    for k in(1,-1): c=_bm([(k*.012,-.150,1.435),(k*.085,-.105,1.490),(k*.115,-.02,1.525),(k*.085,.06,1.555),(k*.080,.055,1.605),(k*.108,-.03,1.580),(k*.095,-.125,1.535),(k*.060,-.175,1.445)],[(0,1,6,7),(1,2,5,6),(2,3,4,5)]);c=subsurf(solid(c,.012),2);F.add(c,'leder','chest',tint=(.040,.036,.038),ang=70)
    # Brustplatte aus Schuppenbändern
    for i,(z,sx,sy,h) in enumerate(((1.375,1.02,.98,.060),(1.285,1.0,.99,.058),(1.20,.93,.93,.055),(1.12,.88,.88,.052),(1.05,.86,.86,.045))):
        b=lathe([(.232,-h),(.246,-h*.9),(.250,0),(.238,h*.85),(.226,h)],64,sx,.80*sy);F.add(rough_(tr(b,(0,.0,z),(-4,0,0)),.0025,14,i),'rohr','chest',tint=PL,wf=rumpf_w,ang=50)
        F.add(tr(join(*[tr(sph(.0095,1,1,.8,9,6),(math.sin(a)*.250*sx,-math.cos(a)*.250*.80*sy,-h*.55)) for a in np.linspace(0,math.tau,21)[:-1]]),(0,0,z),(-4,0,0)),'messing','chest',tint=(.45,.30,.14),wf=rumpf_w)
    # Lederschürze mit Trägern
    W=Ton((-.24,-.36,.42),(.24,-.06,1.42),.0075);W.d=np.maximum(np.maximum(np.abs(np.hypot(W.P[...,0]/1.25,(W.P[...,1]+.0)/1.)-(.213+.050*np.clip((1.0-W.P[...,2]),0,1)))-.0085,W.P[...,1]+.06),np.maximum(np.abs(W.P[...,0])-np.where(W.P[...,2]>1.12,.135,np.minimum(.205,.135+(1.12-W.P[...,2])*.6)),np.maximum(W.P[...,2]-1.375,.47+.10*np.abs(W.P[...,0])*0-W.P[...,2]))).astype(np.float32)
    W.drauf(lambda P:.0065*np.sin(P[...,0]*36+1.5*np.sin(P[...,2]*7))*np.clip((1.02-P[...,2])*2.2,0,1)+.0012*np.sin(P[...,2]*60+5*np.sin(P[...,0]*20)));W.rau(.0018,.03,4);W=W.netz(1);WV=flaeche(W);aw=lambda c:rumpf_w(c) if c.z>.95 else {'pelvis':max(.25,1-(.95-c.z)*1.7),'thigh.L':min(.7,(.95-c.z)*1.6)*max(0,min(1,c.x*5+.5)),'thigh.R':min(.7,(.95-c.z)*1.6)*max(0,min(1,.5-c.x*5))}
    F.add(W,'leder','chest',tint=AP,wf=aw,ang=60);st=[]
    for pts in([(-.128,1.36),(-.045,1.355),(.045,1.355),(.128,1.36)],[(-.128,1.36),(-.124,1.12),(-.185,1.02),(-.192,.75),(-.192,.50)],[(.128,1.36),(.124,1.12),(.185,1.02),(.192,.75),(.192,.50)],[(-.192,.49),(0,.485),(.192,.49)]):
        C=spline(pts,int(sum(math.dist(a,b) for a,b in zip(pts[:-1],pts[1:]))/.022))
        for a,b in zip(C[:-1],C[1:]):
            p,_=aufprall(WV,(a[0],-1,a[1]),(0,1,0));q,_=aufprall(WV,(a[0]*.35+b[0]*.65-(a[0]-a[0]),-1,a[1]*.35+b[1]*.65),(0,1,0))
            if p and q: st.append(tube([p,(p+q)/2+Vector((0,-.004,0)),q],.0028,n=5,res=5))
    F.add(join(*st),'leinen','chest',tint=(.55,.36,.18),wf=aw,dec=.5)
    F.add(tr(rough_(box(.15,.012,.13,.004,2,1.,6),.002,20,1),(.0,-.232,.80),(-4,0,0)),'leder','pelvis',tint=(.15,.065,.028),wf=aw)
    from grumm import band
    Kb=rumpf(1.42,1.36,1.2);Kb.d-=.012;Kb=Kb.netz(1)
    for k in(1,-1): band(F,Kb,[(k*.105,-.235,1.345),(k*.135,-.16,1.445),(k*.150,-.02,1.52),(k*.140,.13,1.45),(k*.10,.20,1.30),(k*.02,.21,1.12)],.027,.011,'leder',(.115,.050,.024),'chest',rumpf_w,ab=.004,n=44);spange(F,(k*.108,-.262,1.350),.036,n=(k*.18,-1,.12),m='messing',tint=(.72,.46,.17))
    guertel(F,.985,.198,.172,.034,.012,tint=(.055,.028,.018));schnalle(F,(.0,-.205,.985),.10,.076,(.60,.40,.16),m='messing')
    # Werkzeug am Gürtel: Zange
    F.add(join(*[tube([(.205,-.04+s*.018,.99),(.215,-.04+s*.010,.90),(.218,-.04-s*.006,.82),(.216,-.04-s*.020,.775),(.215,-.04-s*.003,.735)],[.007,.007,.009,.008,.006],n=16,res=8) for s in(-1,1)],tr(sph(.012,1,1,1,10,7),(.219,-.04,.825))),'eisen','pelvis',tint=(.20,.20,.21))
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,JF,'leinen',(.055,.045,.040),(.122,.088,.074),(.050,.026,.017),.44,sg=1.14);stulpe(F,k,.43,.103,tint=(.08,.038,.021),x=k*.139)
        for i in range(3): F.add(tr(lathe([(.094-.006*i,-.050),(.104-.006*i,-.046),(.106-.006*i,0),(.098-.006*i,.046),(.090,.05)],34,1,1.02,-100,100,.004),(k*.140,.004,.36-.085*i)),'rohr','shin.'+q,tint=PL,ang=50)
        # Muskelarm
        S,E,Wr=[Vector(paar(JF[n],k)) for n in('sh','el','wr')];x0,x1=sorted((k*.12,k*.56));A=Ton((x0,-.20,.80),(x1,.20,1.60),.007);A.plus(seil_([(k*.15,.01,1.43),S,E,Wr],[.085,.078,.056,.044]),0).plus(ell(S+Vector((k*.012,.0,-.03)),(.088,.094,.110),(0,k*-18,0)),.03).plus(ell(S.lerp(E,.50)+Vector((-k*.004,-.026,0)),(.058,.058,.088),(0,k*-20,0)),.03).plus(ell(S.lerp(E,.46)+Vector((k*.012,.034,0)),(.056,.050,.098),(0,k*-20,0)),.03).plus(ell(E.lerp(Wr,.26)+Vector((k*.012,-.006,0)),(.062,.060,.088),(0,k*-9,0)),.035).plus(ell(E.lerp(Wr,.24)+Vector((-k*.018,.002,0)),(.046,.052,.080)),.03)
        A.drauf(lambda P:.0022*np.exp(-((P[...,1]-.004)/.010)**2)*(P[...,2]>1.17));A.rau(.0009,.012,5);F.add(A.netz(1),'haut','uarm.L',tint=HA,wf=arm_w(k,JF),ang=78,tintf=lambda c:(1-.42*max(0,noise.noise(c*9+Vector((3,0,1)))-.12)*2.4,)*3)
        # Handschuh mit Stulpe
        d=(Wr-E).normalized();Mv=d.to_track_quat('Z','Y').to_matrix().to_4x4();Gs=lambda b,t_,Mv=Mv,E=E,Wr=Wr:(b.transform(Matrix.Translation(E.lerp(Wr,t_))@Mv),b)[1];F.add(Gs(rough_(lathe([(.074,-.080),(.086,-.078),(.082,-.03),(.066,.045),(.060,.075),(.050,.075)],36,n=30),.003,16,2),.66),'leder','farm.'+q,tint=(.040,.026,.020),ang=60);F.add(Gs(join(*[lathe([(r_-.004,-.010),(r_+.008,-.008),(r_+.008,.008),(r_-.004,.010)],32) for r_ in(.080,)],*[tr(sph(.008,1,1,.8,8,6),(math.cos(a)*.088,math.sin(a)*.088,0)) for a in np.linspace(0,math.tau,9)[:-1]]),.46),'messing','farm.'+q,tint=(.45,.30,.14));faust(F,k,JF,1.22,'leder',(.045,.029,.022))
        # Schulterplatten, vierfach geschoben
        for i in range(4): r_=.150-.006*i;b=lathe([(r_-.014,-.062),(r_+.002,-.058),(r_,-.02),(r_*.88,.035),(r_*.55,.078),(r_*.2,.094),(0,.096)] if i==0 else [(r_-.012,-.058),(r_+.002,-.054),(r_,-.016),(r_-.010,.004)],36,.95,1.02);R_=(0,k*(20+7*i),0);p=(k*(.262+.020*i),.010,1.462-.052*i);F.add(tr(rough_(b,.0025,14,i+k),p,R_),'rohr','uarm.'+q,tint=PL,ang=50);F.add(tr(join(*[tr(sph(.0095,1,1,.8,8,6),(math.sin(a)*(r_+.002)*.95,-math.cos(a)*(r_+.002)*1.02,-.042)) for a in np.linspace(.2,math.tau+.2,13)[:-1]]),p,R_),'messing','uarm.'+q,tint=(.45,.30,.14))
    # kurzer Rückenmantel aus grobem Leder
    prof=[(1.44,.175,.155,.02),(1.36,.245,.210,.02),(1.10,.262,.225,.03),(.80,.285,.245,.05),(.56,.310,.265,.06)];m_,pt=mantel(prof,lambda t:128+10*t,lambda t:232-10*t,nu=50,am=.035,fal=(9,.5),seed=2,th=.013);F.add(m_,'leder','cape1',tint=(.070,.034,.020),wf=mantel_w(),ang=65)
    # Schmiedehammer
    g=griff(F);gr='grip.R';F.add(g(lathe([(0,-.30),(.022,-.30),(.027,-.27),(.022,-.20),(.021,.1),(.025,.40),(.028,.62)],18,n=30)),'holz',gr,tint=(.135,.065,.030),q=lambda v:Vector((v.x,v.z,-v.y)));F.add(g(join(*[tr(reif_((0,0,0),.0225,.0075,16),(0,0,-.12+.0165*i),(5*(-1)**i,3,0)) for i in range(15)])),'leder',gr,tint=(.045,.024,.016))
    pr=lambda L_:tr(lathe(L_,8),(0,0,.66),(0,90,0));K1=pr([(0,-.215),(.098,-.215),(.112,-.200),(.112,-.135),(.084,-.105),(.080,.105),(.112,.135),(.112,.200),(.098,.215),(0,.215)]);bmesh.ops.triangulate(K1,faces=K1.faces[:]);bmesh.ops.subdivide_edges(K1,edges=[e for e in K1.edges if e.calc_length()>.05],cuts=2);F.add(g(rough_(K1,.0055,13,5)),'rohr',gr,tint=(.095,.092,.095),ang=32);F.add(g(join(tr(box(.115,.185,.185,.012,2),(0,0,.66)),lathe([(.032,.53),(.046,.535),(.040,.60)],18),lathe([(.046,.74),(.034,.765),(.030,.80),(0,.805)],18))),'eisen',gr,tint=(.20,.19,.19),ang=40)
    F.add(g(join(*[tr(sph(.012,1,1,.7,9,6),(x,s*.094,.66+z),(90,0,0)) for s in(-1,1) for x in(-.038,.038) for z in(-.068,.068)],*[tr(lathe([(.115,-.010),(.121,-.008),(.121,.008),(.115,.010)],8),(x,0,.66),(0,90,0)) for x in(-.166,.166)])),'messing',gr,tint=(.58,.37,.14),ang=40);F.add(g(join(*[tr(prism([(-.030,.0),(0,-.048),(.030,0),(0,.048)],.010),(0,s*.095,.66)) for s in(-1,1)])),'licht',gr,tint=(1.,.36,.05));return F
def mollymann():
    """Mr. Mollymann: überdrehter Kristallmagier mit brauner Lockenpracht, Sternenumhang, Steppwams mit Goldborten, Stab mit violettem Riesenkristall"""
    F=Fein('mollymann',.97);rig(F);HA=(.68,.38,.24);HB=(.115,.045,.018);BL=(.020,.060,.26);BD=(.045,.055,.115);VI=(.42,.10,1.)
    t,M=kopf(F,ton=HA,auge=(.115,.045,.018),brauen=(.055,.024,.012),mund='lach',lid=.0215,brauform=(.75,4),kiefer=.95,kinn=.95,nase=1.0,braue=.7,braudick=1.35,wange=1.15)
    kappe_haar(F,M,HB,1.08,lambda x,y,z:-(z-.050+np.clip(y+.055,0,1)*1.25-np.abs(x)*.15));r=random.Random(3);G=[[],[],[]]
    for i in range(350):
        az=r.uniform(-180,180);el=r.uniform(-45 if abs(az)>88 else 4 if abs(az)>62 else 26,90);p,n=wurzel(az,el,1.02);l=r.uniform(.050,.092);d=(n+Vector((0,.0,-.35*r.random()))).normalized();u=d.orthogonal().normalized();v=d.cross(u);w=r.uniform(0,6.28);tu=r.uniform(2.1,2.9)*r.choice((-1,1));R0=r.uniform(.0085,.0120);P=[]
        for j in range(25): q=j/24;a=w+q*tu*math.tau;R_=R0*(1-.35*q);P.append(p+d*l*(q**.85)+(u*math.cos(a)+v*math.sin(a))*R_+Vector((0,0,-.030*q*q)))
        b=r.uniform(.0036,.0050);G[r.randrange(3)].append((tube(P,[b*.8]+[b]*21+[b*.8,b*.5,b*.1],n=42,res=6),tube(grob(P,13),[b*1.15]*11+[b*.8,b*.15],n=13,res=3)))
    for g_,c in zip(G,(HB,(.19,.080,.030),(.070,.028,.013))): F.add(M(join(*[x[0] for x in g_])),'haar','head',tint=c,ang=80,leicht=M(join(*[x[1] for x in g_])))
    # Steppwams: Rauten im Ton
    K=rumpf(1.0,1.0,1.0);K.minus(quader((0,0,.80),(1,1,.12),0),.01);K.d-=.008
    def rauten(P):
        a=np.arctan2(P[...,0],-P[...,1])*.17;u=np.abs(((a+P[...,2])*15)%1-.5);v=np.abs(((a-P[...,2])*15)%1-.5);return .010*np.exp(-(np.minimum(.5-u,.5-v)/.075)**2)*((P[...,2]<1.42)&(np.abs(P[...,0])<.23))
    K.drauf(rauten);KN=K.netz(1);BV=flaeche(KN);F.add(KN,'leder','chest',tint=BD,wf=rumpf_w,ang=75)
    # Goldknöpfe in den Kreuzungen, Mittelborte, Kragen, Wappen
    A=[]
    for i in range(-3,4):
        for j in range(7):
            x=i*.0575+(j%2)*.029;z=1.03+j*.0585;p,n=aufprall(BV,(x,-1,z),(0,1,0))
            if p and abs(x)>.025: A.append(tr(sph(.0062,1,1,1,8,6),p+n*.001))
    F.add(join(*A),'gold','chest',tint=GOLD,wf=rumpf_w);F.add(zier(BV,[[(x,z) for z in np.linspace(.98,1.45,20)] for x in(-.016,.016)],r=.0062,ab=.004),'gold','chest',tint=GOLD,wf=rumpf_w)
    for k in(1,-1): c=subsurf(solid(_bm([(k*.010,-.142,1.430),(k*.070,-.100,1.480),(k*.098,-.015,1.515),(k*.070,.060,1.540),(k*.074,.062,1.605),(k*.104,-.018,1.595),(k*.086,-.112,1.565),(k*.034,-.158,1.478)],[(0,1,6,7),(1,2,5,6),(2,3,4,5)]),.011),2);F.add(c,'samt','chest',tint=(.030,.050,.17),ang=70);F.add(tube([(k*.034,-.166,1.478),(k*.088,-.119,1.568),(k*.110,-.018,1.600),(k*.078,.068,1.610)],.0062,n=24,res=7),'gold','chest',tint=GOLD)
    raute=lambda s:[(0,-s*1.5),(s*.95,-s*.1),(s*.55,s*.9),(0,s*1.25),(-s*.55,s*.9),(-s*.95,-s*.1)];p,n=aufprall(BV,(0,-1,1.275),(0,1,0));F.add(tr(prism(raute(.060),.018,.004,1),p+Vector((0,-.012,0)),(-3,0,0)),'gold','chest',tint=GOLD,ang=40);cr=lathe([(0,-.080),(.036,-.012),(.030,.040),(0,.062)],6,1.,.55);F.add(tr(cr,p+Vector((0,-.022,.004))),'kristall','chest',tint=(.06,.16,1.),ang=25)
    # Rockschöße in Blau mit Goldsaum
    from stil import rockgewicht
    for i in range(6):
        a=math.radians(-150+60*i);T_=Ton((-.13,-.04,-.42),(.13,.04,.03),.0065);X_,Z_=T_.P[...,0],T_.P[...,2];T_.d=np.maximum(np.abs(T_.P[...,1]+.010*np.sin(X_*30+i))-.0065,np.maximum(np.abs(X_)-(.082-.09*Z_*.35),np.maximum(Z_,-Z_-.34-.05*(1-np.abs(X_)*8)))).astype(np.float32);b=T_.netz(1);Mx=Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-.150-(.012 if i%2 else 0),.985))@Matrix.Rotation(math.radians(-12),4,'X');b.transform(Mx);F.add(b,'samt','pelvis',tint=BL if i%2 else (.028,.045,.15),wf=rockgewicht(.98,.55),ang=65);c=tube([(-.086,-.012,-.02),(-.094,-.012,-.20),(-.098,-.012,-.335),(-.05,-.012,-.362),(0,-.012,-.385),(.05,-.012,-.362),(.098,-.012,-.335),(.094,-.012,-.20),(.086,-.012,-.02)],(.0065),n=44,res=7);c.transform(Mx);F.add(c,'gold','pelvis',tint=GOLD,wf=rockgewicht(.98,.55))
    guertel(F,.985,.166,.140,.024,.009,tint=(.10,.045,.022));spange(F,(0,-.156,.985),.040,'pelvis');F.add(tr(sph(.014,1,1,.8,14,9),(0,-.172,.989),(90,0,0)),'kristall','pelvis',tint=VI)
    for x,y,c,s in((-.135,-.10,(.12,1.,.45),1.),(.140,-.095,(1.,.25,.55),.9)): F.add(tr(lathe([(0,-.045),(.024,-.045),(.031,-.03),(.031,.0),(.013,.022),(.011,.040),(0,.040)],20),(x,y-.02,.925),(0,0,0),s),'kristall','pelvis',tint=c);F.add(tr(join(lathe([(.012,.028),(.016,.031),(.016,.038),(.012,.041)],14),lathe([(0,.040),(.010,.040),(.012,.056),(0,.058)],12)),(x,y-.02,.925),(0,0,0),s),'leder','pelvis',tint=(.20,.10,.05))
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,m='leinen',tint=(.055,.050,.075),stiefel=(.085,.040,.024),schaft=.43);stulpe(F,k,.43,.088,'samt',BL);F.add(tr(reif_((0,0,0),.104,.007,34),(k*.123,-.002,.468)),'gold','shin.'+q,tint=GOLD)
        aermel(F,k,m='samt',tint=(.026,.042,.14),r=(.068,.064,.054),weit=.012);x0,x1=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));Mv=(x1-x0).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();S=lambda b,t_,Mv=Mv,x0=x0,x1=x1:(b.transform(Matrix.Translation(x0.lerp(x1,t_))@Mv),b)[1];F.add(S(lathe([(.063,-.07),(.076,-.066),(.070,.0),(.066,.055),(.074,.075),(.060,.075)],36,n=24),.70),'leder','farm.'+q,tint=BD,ang=60);F.add(S(join(reif_((0,0,-.068),.074,.006,34),reif_((0,0,.072),.071,.006,34),*[tube([(math.cos(a)*.074,math.sin(a)*.074,-.06),(math.cos(a+.45)*.071,math.sin(a+.45)*.071,.0),(math.cos(a)*.071,math.sin(a)*.071,.06)],.0036,n=9,res=6) for a in np.linspace(0,math.tau,7)[:-1]]),.70),'gold','farm.'+q,tint=GOLD);faust(F,k,m='haut',tint=HA,g=.96,offen=k>0)
    # Sternenumhang
    prof=[(1.510,.115,.108,.02),(1.478,.225,.155,.015),(1.405,.312,.200,.01),(1.20,.360,.232,.02),(.88,.375,.262,.03),(.52,.405,.300,.045),(.20,.450,.345,.06)];m_,pt=mantel(prof,lambda t:20+70*t**1.2,lambda t:340-70*t**1.2,nu=130,nv=70,am=.075,fal=(9,.5),seed=1);w=mantel_w();F.add(m_,'samt','cape1',tint=BL,wf=w,ang=70,dec=1.3,tintf=lambda c:(1-.35*max(0,(.5-c.z)*1.6),)*3);F.add(join(saum(pt,t=1.,n=110),saum(pt,u=0.),saum(pt,u=1.),saum(pt,t=0.,n=50)),'gold','cape1',tint=GOLD,wf=w)
    def stern(r1,r2,z=5,d=.006): return prism([((r1 if i%2==0 else r2)*math.sin(i*math.pi/z),(r1 if i%2==0 else r2)*math.cos(i*math.pi/z)) for i in range(z*2)],d)
    A=[];P_=[]
    for i in range(900):
        u,v=r.random(),r.uniform(.10,.95);p=pt(u,v)
        if all((p-q).length>.072 for q in P_): P_.append(p);n=(pt(min(1,u+.01),v)-pt(max(0,u-.01),v)).cross(pt(u,min(1,v+.01))-pt(u,max(0,v-.01))).normalized();n=n if n.dot(Vector((p.x,p.y-.03,0)))>0 else -n;b=stern(.0165,.0066) if i%3 else stern(.0100,.0035,4);b.transform(Matrix.Translation(p+n*.009)@n.to_track_quat('-Y','Z').to_matrix().to_4x4()@Matrix.Rotation(r.uniform(0,2),4,'Y'));A.append(b)
        if len(A)>150: break
    F.add(join(*A),'gold','cape1',tint=(.95,.66,.22),wf=w,ang=30,dec=2.)
    for k in(1,-1): spange(F,(k*.082,-.176,1.405),.042,n=(k*.3,-1,.25))
    F.add(tube([(-.075,-.190,1.400),(0,-.196,1.378),(.075,-.190,1.400)],[.009]*3,n=14,res=8),'gold','chest',tint=GOLD);F.add(tr(prism(raute(.019),.012,.002),(0,-.202,1.355)),'gold','chest',tint=GOLD)
    H=Ton((-.24,-.21,1.38),(.24,.27,1.66),.0075);H.plus(seil_([(.100,-.120,1.465),(.150,-.02,1.500),(.125,.105,1.530),(0,.155,1.540),(-.125,.105,1.530),(-.150,-.02,1.500),(-.100,-.120,1.465)],[.014,.030,.046,.056,.046,.030,.014]),0).plus(ell((0,.165,1.465),(.105,.050,.085)),.05).minus(ell((0,.035,1.60),(.095,.095,.075)),.03);H.drauf(lambda P:.0035*np.sin(np.arctan2(P[...,0],P[...,1])*7+P[...,2]*60));F.add(H.netz(1),'samt','chest',tint=(.026,.072,.30),ang=75)
    # Kristallstab
    g=griff(F);gr='grip.R';F.add(g(tube([(0,0,-.72),(.006,0,-.3),(0,0,.1),(-.005,0,.45),(0,0,.62)],[.013,.017,.016,.018,.022],n=30,res=12)),'holz',gr,tint=(.17,.085,.042),q=lambda v:Vector((v.x,v.z,-v.y)))
    F.add(g(join(*[tube([(math.sin(a)*.018,-math.cos(a)*.018,.55),(math.sin(a+.5)*.070,-math.cos(a+.5)*.070,.64),(math.sin(a+1.)*.082,-math.cos(a+1.)*.082,.74),(math.sin(a+1.4)*.052,-math.cos(a+1.4)*.052,.83),(math.sin(a+1.5)*.066,-math.cos(a+1.5)*.066,.875)],[.012,.013,.011,.009,.002],n=24,res=8) for a in(0,1.571,3.142,4.712)],reif_((0,0,.555),.020,.012,22),reif_((0,0,.50),.017,.006,22),reif_((0,0,.10),.016,.006,20),reif_((0,0,-.10),.016,.006,20),tr(lathe([(0,-.075),(.010,-.04),(.018,-.01),(.014,.03)],14),(0,0,-.70)))),'gold',gr,tint=GOLD,ang=50)
    kr=lambda l,b,s=6:lathe([(0,0),(b*.72,l*.10),(b,l*.42),(b*.80,l*.68),(0,l)],s);F.add(g(join(tr(kr(.40,.052),(0,0,.595)),*[tr(kr(l,b,5),(math.sin(a)*.026,-math.cos(a)*.026,.605),(math.cos(a)*w_,math.sin(a)*w_,20*a)) for a,l,b,w_ in((.6,.20,.023,20),(2.5,.24,.025,17),(4.3,.17,.021,24))])),'kristall',gr,tint=VI,ang=18)
    # kleiner Splitter schwebt über der linken Hand
    p=paar(J['ha'],1);F.add(join(tr(kr(.095,.019),(p[0]-.02,p[1]-.13,p[2]-.03),(14,10,0)),tr(kr(.05,.010,5),(p[0]+.035,p[1]-.15,p[2]-.01),(-10,20,0)),tr(kr(.04,.008,5),(p[0]-.06,p[1]-.12,p[2]+.025),(10,-24,0))),'kristall','grip.L',tint=VI,ang=18);return F
ALLE=dict(nille=nille,fokuhila=fokuhila,mollymann=mollymann)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in ALLE] or ALLE: reset();fertig(ALLE[n]())
