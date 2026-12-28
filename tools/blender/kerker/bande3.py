# Bubatzbande, Teil 3: König von Deutschland, DonPatron, Kräuterkönig, Marwin der Pionier (Leute im Dorf)
from mensch import *
from kit import _bm
from bande1 import wuchs,wurzel,kappe_haar,haare,lederrock
from bande2 import krone,panzer_gold
def ranken_rock(F,farben,l=.42,n=7,m='samt',tint=GOLD,r=.0055,z0=.985,ab=.158,spir=True,mat='gold'):
    from stil import rockgewicht
    for i in range(n):
        a=math.radians(-180+360/n*(i+.5));T_=Ton((-.13,-.04,-l-.07),(.13,.04,.03),.0070);X_,Z_=T_.P[...,0],T_.P[...,2];T_.d=np.maximum(np.abs(T_.P[...,1]+.008*np.sin(X_*32+i))-.0065,np.maximum(np.abs(X_)-(.080-.10*Z_*.35),np.maximum(Z_,-Z_-l+.045-.045*(1-np.abs(X_)*9)))).astype(np.float32);b=T_.netz(1);Mx=Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-ab-(.012 if i%2 else 0),z0))@Matrix.Rotation(math.radians(-12),4,'X');b.transform(Mx);w=rockgewicht(.98,.50);F.add(b,m,'pelvis',tint=farben[i%len(farben)],wf=w,ang=65)
        sp=[tube([(-.080,-.012,-.02),(-.092,-.012,-l*.55),(-.096,-.012,-l+.03),(0,-.012,-l-.02),(.096,-.012,-l+.03),(.092,-.012,-l*.55),(.080,-.012,-.02)],r,n=40,res=6)]+([tube([(x,-.0125,z) for x,z in spirale(k*.040,-l+.085,.026,k,0,1.3,k)],.0036,n=24,res=6) for k in(1,-1)] if spir else []);c=join(*sp);c.transform(Mx);F.add(c,mat,'pelvis',tint=tint,wf=w)
def auf_mantel(pt,L,r=.0048,ab=.0095):
    A=[]
    for U,V_ in L:
        P=[]
        for u,v in zip(U,V_): p=pt(min(1,max(0,u)),min(1,max(0,v)));P.append(p+Vector((p.x,p.y-.03,0)).normalized()*ab)
        A.append(tube(P,[r*.5]+[r]*(len(P)-2)+[r*.35],n=len(P)*2,res=6))
    return join(*A)
def koenig():
    """Der König von Deutschland: grauer Bart, strenger Blick, Zackenkrone, Leopardenfell über schwarz-goldenem Panzer, Zepter"""
    F=Fein('koenig',1.02);rig(F);HA=(.58,.32,.21);GB=(.30,.25,.21);DK=(.030,.028,.034)
    t,M=kopf(F,ton=HA,auge=(.10,.085,.055),brauen=(.20,.15,.12),bart=(.26,.21,.18),stoppel=.6,mund='ernst',lid=.0092,brauform=(-.7,-10),kiefer=1.1,kinn=1.05,nase=1.12,braue=1.5,braudick=1.7)
    zone=lambda P:(P[:,2]>-.150)&(((P[:,2]<-.062-.25*(P[:,1]+.09).clip(0,1))&(P[:,1]<.0)&((np.abs(P[:,0])>.018)|(P[:,2]<-.080)))|((np.abs(P[:,2]+.044-.10*np.abs(P[:,0]))<.0065)&(np.abs(P[:,0])<.036)&(P[:,1]<-.05))|((np.abs(P[:,0])>.056)&(P[:,1]<.010)&(P[:,2]<.0)))
    fellen(F,t,'jaw',420,.0070,zone,lambda p:(p.x*-.6+(.6 if p.x>0 else -.6)*(p.z>-.055),-.25,-1),lambda p:.030+.055*max(0,min(1,(-.060-p.z)*28))*(1 if abs(p.x)<.05 else .5),lambda p:.0036+.0022*(p.z<-.07),lambda p:GB if int(p.x*900+p.z*700)%3 else (.46,.41,.36),'haar',3,.35,.8,M=M,ng=7,dec=.6,wf=lambda c:{'head':.55,'jaw':.45} if c.z>1.56 else {'jaw':.5,'chest':.2,'head':.3})
    H=(.17,.115,.080);kappe_haar(F,M,H);r=random.Random(4);L=[]
    for i in range(230):
        az=r.uniform(-180,180);v=abs(az)<62;a=math.radians(az);w=r.uniform(-.2,.2);L.append((wuchs(az,r.uniform(28 if v else -25 if abs(az)>95 else 8,88),r.uniform(.12,.17) if v else r.uniform(.15,.24),(lambda p,q,a=a,w=w:(math.sin(a)*1.1+w,.6,-.1-1.1*q)) if v else (lambda p,q,a=a,w=w:(math.sin(a)*.15+w+.35*math.sin(q*8+w*9)*.5,.25+w,-1.)),.28,.45,n=8,raus=1.10),r.uniform(.0085,.0125)))
    haare(F,M,L,[H,(.26,.19,.14),(.36,.31,.27)],2);krone(F,M,(0,.014,.088),.088,.104,.098,steine=(1.,.32,.03),kipp=(-5,0,0),n=9)
    K=rumpf(1.12,1.10,1.10);K.minus(quader((0,0,.80),(1,1,.12),0),.01);K.drauf(lambda P:falten(P,.003,(30,12),1));K=K.netz(1);BV=flaeche(K);F.add(K,'samt','chest',tint=DK,wf=rumpf_w,ang=70);F.add(panzer_gold(F,K,BV),'gold','chest',tint=GOLD,wf=rumpf_w);p,n=aufprall(BV,(0,-1,1.29),(0,1,0));F.add(tr(lathe([(0,-.040),(.030,-.008),(.026,.022),(0,.040)],6,1,.5),p),'gold','chest',tint=GOLD,ang=30)
    ranken_rock(F,[DK,(.045,.036,.030)]);guertel(F,.985,.176,.150,.030,.011,tint=(.085,.040,.020));spange(F,(0,-.170,.985),.048,'pelvis')
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,m='leinen',tint=(.035,.030,.030),stiefel=(.060,.030,.018),schaft=.44);stulpe(F,k,.44,.090,'gold',(.55,.30,.09));aermel(F,k,m='samt',tint=(.040,.034,.036),r=(.076,.068,.056),weit=.008);faust(F,k,m='haut',tint=HA,g=.98);x0,x1=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));Mv=(x1-x0).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();b=join(lathe([(.064,-.07),(.076,-.066),(.070,.0),(.066,.055),(.074,.075),(.060,.075)],36,n=22));b.transform(Matrix.Translation(x0.lerp(x1,.68))@Mv);F.add(b,'gold','farm.'+q,tint=(.60,.34,.10),ang=60)
    # Leopardenfell-Mantel
    prof=[(1.462,.225,.165,.015),(1.445,.280,.190,.012),(1.405,.335,.222,.01),(1.20,.372,.248,.02),(.88,.395,.280,.03),(.52,.430,.320,.05),(.14,.480,.380,.07)];m_,pt=mantel(prof,lambda t:22+70*t**1.1,lambda t:338-70*t**1.1,nu=170,nv=110,am=.070,fal=(9,.5),seed=3,th=.014);w=mantel_w();r=random.Random(9);FL=[]
    for i in range(4000):
        p=pt(r.random(),r.random())
        if all((p-q).length>.052 for q,_ in FL): FL.append((p,r.uniform(.8,1.2)))
    from mathutils.kdtree import KDTree
    kd=KDTree(len(FL));[kd.insert(p,i) for i,(p,_) in enumerate(FL)];kd.balance()
    def leo(c):
        p,i,d=kd.find(c);R_=.0165*FL[i][1];e=c-p;a=math.atan2(e.z,e.x+e.y);d*=1+.18*math.sin(a*3+i);G_=Vector((.62,.46,.28)) if abs(c.x)<.6 else 0
        if d<R_*.62: return (.34,.17,.065)
        if d<R_*1.12 and math.sin(a*2+i*1.7)>-.80: return (.022,.014,.012)
        return tuple(G_)
    F.add(m_,'pelz','cape1',tint=(1,1,1),tintf=leo,wf=w,ang=75,dec=1.5);H_=Ton((-.42,-.30,1.24),(.42,.32,1.66),.0085);H_.plus(seil_([(.075,-.200,1.350),(.175,-.140,1.430),(.270,.0,1.450),(.165,.135,1.495),(0,.170,1.515),(-.165,.135,1.495),(-.270,.0,1.450),(-.175,-.140,1.430),(-.075,-.200,1.350)],[.030,.048,.060,.060,.062,.060,.060,.048,.030]),0);leo2=lambda c:(.022,.014,.012) if noise.noise(c*42)>.30 else (.66,.50,.31);F.add(H_.netz(1),'pelz','chest',tintf=leo2,ang=75);fellen(F,H_,'chest',520,.0175,lambda P:P[:,2]>1.31,lambda P:(P.x*1.5,P.y*1.2-.05,-.75),.052,.0085,lambda P:(.022,.014,.012) if noise.noise(P*30)>.26 else (.66,.50,.31),'pelz',3,.45,.5,ng=6,dec=.7)
    for k in(1,-1): spange(F,(k*.100,-.236,1.375),.044,n=(k*.2,-1,.2))
    g=griff(F);gr='grip.R';F.add(g(join(lathe([(0,-.42),(.018,-.415),(.024,-.39),(.013,-.36),(.0135,.0),(.013,.36),(.024,.38),(.030,.41),(.020,.435)],22,n=50),tr(reif_((0,0,0),.055,.0075,30),(0,0,.495),(90,0,0)),tr(reif_((0,0,0),.055,.0075,30),(0,0,.495),(90,0,90)),*[tr(prism([(-.020,0),(-.008,.030),(-.026,.055),(0,.046),(.026,.055),(.008,.030),(.020,0)],.012,.002),(0,0,.550),(0,0,w)) for w in(0,90)])),'gold',gr,tint=GOLD,ang=45);F.add(g(tr(sph(.047,1,1,1,24,16),(0,0,.495))),'kristall',gr,tint=(1.,.25,.02));return F
def don():
    """DonPatron: Händler mit zurückgekämmtem Haar, Schnauz- und Kinnbart, bordeauxroter Mantel, Geldsack"""
    F=Fein('don',1.);rig(F);HA=(.52,.27,.155);RO=(.20,.008,.018);SW=(.022,.018,.020);HB=(.022,.013,.010)
    t,M=kopf(F,ton=HA,auge=(.13,.06,.022),brauen=(.018,.010,.008),bart=(.05,.028,.020),stoppel=.35,mund='zahn',lid=.0095,brauform=(-.25,-5),kiefer=1.15,kinn=1.15,nase=1.10,braue=1.3,braudick=1.5,wange=1.15)
    fellen(F,t,'head',520,.0032,lambda P:(np.abs(P[:,2]+.0430-.16*np.abs(P[:,0]))<.0058)&(np.abs(P[:,0])<.034)&(np.abs(P[:,0])>.0015)&(P[:,1]<-.05),lambda p:(math.copysign(1.,p.x),0,-.35+18*max(0,abs(p.x)-.020)),lambda p:.017+.25*max(0,abs(p.x)-.022),.0019,HB,'haar',3,.22,M=M,ng=5,dec=.6);fellen(F,t,'jaw',420,.0036,lambda P:(P[:,2]<-.083)&(P[:,2]>-.132)&(np.abs(P[:,0])<.021)&(P[:,1]<-.05),lambda p:(-p.x*6,-.35,-1),lambda p:.018+.4*max(0,-.098-p.z),.0019,HB,'haar',4,.2,M=M,ng=5,dec=.6)
    kappe_haar(F,M,HB);r=random.Random(4);L=[]
    for i in range(230):
        az=r.uniform(-180,180);v=abs(az)<62;a=math.radians(az);w=r.uniform(-.12,.12);el=r.uniform(29 if v else -28 if abs(az)>95 else 8,88);L.append((wuchs(az,el,r.uniform(.15,.20),lambda p,q,a=a,w=w:(math.sin(a)*.20+w,1.,.55-1.4*q),.45,.45,raus=1.11) if v else wuchs(az,el,r.uniform(.12,.20),lambda p,q,a=a,w=w:(math.sin(a)*(.10+1.1*max(0,q-.7)),.60+w,-.80+1.7*max(0,q-.68)),.25,.45,raus=1.12),r.uniform(.0085,.0120)))
    haare(F,M,L,[HB,(.040,.024,.017),(.014,.009,.008)],2)
    K=rumpf(1.06,1.08,1.14);K.minus(quader((0,0,.80),(1,1,.12),0),.01);K.drauf(lambda P:falten(P,.0025,(30,12),1));K=K.netz(1);BV=flaeche(K);F.add(K,'samt','chest',tint=(.035,.022,.022),wf=rumpf_w,ang=70);Z=[]
    for k in(1,-1): Z+=[[(k*x,z) for x,z in P] for P in(((.018,1.44),(.018,1.20),(.018,1.0)),((.018,1.38),(.060,1.40),(.095,1.36),(.075,1.33),(.018,1.335)),((.018,1.29),(.065,1.31),(.105,1.27),(.080,1.24),(.018,1.245)),((.018,1.20),(.060,1.22),(.095,1.18),(.070,1.15),(.018,1.155)))]
    F.add(zier(BV,[spline([(x,z) for x,z in P],18) for P in Z],r=.0052,ab=.003),'gold','chest',tint=GOLD,wf=rumpf_w)
    ranken_rock(F,[RO,(.030,.018,.020)],l=.36);guertel(F,.985,.180,.156,.030,.011,tint=(.050,.024,.016));schnalle(F,(0,-.176,.985),.088,.066,stein=(.1,1.,.3))
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,m='leinen',tint=SW,stiefel=(.050,.022,.015),schaft=.46);stulpe(F,k,.46,.092,'samt',RO);aermel(F,k,m='samt',tint=(.13,.008,.014),r=(.080,.070,.058),weit=.018);x0,x1=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));Mv=(x1-x0).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();b=lathe([(.070,-.060),(.090,-.055),(.094,.02),(.080,.060),(.062,.060)],36,n=20);b.transform(Matrix.Translation(x0.lerp(x1,.72))@Mv);F.add(b,'samt','farm.'+q,tint=SW,ang=60);b=join(reif_((0,0,-.054),.090,.0060,34),*[tr(sph(.0085,1,1,1,9,7),(math.cos(a)*.094,math.sin(a)*.094,.0)) for a in np.linspace(0,math.tau,6)[:-1]]);b.transform(Matrix.Translation(x0.lerp(x1,.72))@Mv);F.add(b,'gold','farm.'+q,tint=GOLD);faust(F,k,m='haut',tint=HA,g=1.02)
        b=join(*[reif_((0,0,0),.0145,.0040,16)]);p=paar(J['ha'],k);F.add(tr(b,(p[0]+k*.036,p[1]-.036,p[2]+.002),(0,20,0)),'gold','hand.'+q,tint=GOLD)
        c=subsurf(solid(_bm([(k*.020,-.190,1.400),(k*.085,-.140,1.480),(k*.115,-.02,1.530),(k*.085,.075,1.555),(k*.120,.100,1.655),(k*.165,-.01,1.640),(k*.150,-.140,1.590),(k*.085,-.215,1.470)],[(0,1,6,7),(1,2,5,6),(2,3,4,5)]),.013),2);F.add(c,'samt','chest',tint=RO,ang=70);F.add(tube([(k*.022,-.200,1.398),(k*.087,-.225,1.470),(k*.155,-.146,1.592),(k*.171,-.01,1.645),(k*.124,.106,1.660)],.0068,n=26,res=7),'gold','chest',tint=GOLD)
    prof=[(1.505,.120,.112,.02),(1.475,.235,.165,.015),(1.405,.325,.212,.01),(1.20,.365,.240,.02),(.88,.385,.268,.03),(.52,.410,.300,.05),(.24,.450,.340,.06)];m_,pt=mantel(prof,lambda t:28+64*t**1.1,lambda t:332-64*t**1.1,nu=120,nv=64,am=.070,fal=(9,.5),seed=5,th=.012);w=mantel_w();F.add(m_,'samt','cape1',tint=RO,wf=w,ang=70,dec=1.2);F.add(join(saum(pt,t=1.,n=100,r=(.012,.008)),saum(pt,u=0.),saum(pt,u=1.),saum(pt,t=.92,n=100,r=(.005,.004))),'gold','cape1',tint=GOLD,wf=w)
    for k in(1,-1): spange(F,(k*.108,-.196,1.392),.044,n=(k*.25,-1,.2))
    # Geldsack in der linken Hand, Münzen
    p=Vector(paar(J['ha'],1));S=Ton((p.x-.17,p.y-.17,p.z-.36),(p.x+.17,p.y+.17,p.z+.12),.0062);c=p+Vector((0,-.01,-.19));S.plus(ell(tuple(c),(.125,.118,.115)),0).plus(seil_([tuple(c+Vector((0,0,.08))),tuple(p+Vector((0,0,-.03))),tuple(p+Vector((0,0,.055)))],[.060,.026,.050]),.05);S.drauf(lambda P:.0055*np.sin(np.arctan2(P[...,0]-p.x,P[...,1]-p.y)*11)*np.clip((P[...,2]-c.z)*9,0,1));F.add(S.netz(1),'leder','grip.L',tint=(.62,.36,.08),ang=75);F.add(tau([(p.x+math.sin(a)*.036,p.y+math.cos(a)*.036,p.z-.030) for a in np.linspace(0,math.tau,13)],.0075,30,res=5),'leder','grip.L',tint=(.16,.07,.03));r=random.Random(2);MU=lambda q,rot:tr(join(lathe([(0,-.0025),(.0165,-.0025),(.0185,0),(.0165,.0025),(0,.0025)],20),reif_((0,0,0),.0145,.0030,20)),tuple(q),rot);F.add(join(*[MU(p+Vector((r.uniform(-.036,.036),r.uniform(-.036,.036),.058+r.uniform(0,.012))),(r.uniform(-60,60),r.uniform(-60,60),0)) for _ in range(9)],*[MU(c+Vector((.0,-.122,0))+Vector((0,.0,.0)),(90,0,0))]),'gold','grip.L',tint=(1.,.70,.20),ang=40);return F
def kraeuterkoenig():
    """Der Kräuterkönig: blasser Elf mit goldblondem Haar, Blätterkrone, grüne Robe mit goldenem Laub, Kräuterstab"""
    F=Fein('kraeuterkoenig',1.04);rig(F);HA=(.56,.52,.40);GR=(.018,.085,.026);DG=(.012,.045,.018);BL=(.66,.47,.20)
    t,M=kopf(F,ton=HA,rot=.45,auge=(.10,.22,.05),brauen=(.34,.23,.10),mund='ernst',ohr='spitz',lid=.0098,brauform=(-.35,-4),kiefer=.88,kinn=.92,nase=.92,braue=1.0,braudick=1.0,wange=1.05);kappe_haar(F,M,BL);r=random.Random(4);L=[]
    for i in range(250):
        az=r.uniform(-180,180);v=abs(az)<58;a=math.radians(az);w=r.uniform(-.15,.15);s=1 if az>4 else -1;l=r.uniform(.30,.42) if not v else r.uniform(.24,.36);L.append((wuchs(az,r.uniform(30 if v else -20 if abs(az)>95 else 10,88),l,(lambda p,q,s=s,w=w,a=a:(s*(.55-.5*q)+w*.6+.18*math.sin(q*9+w*20),.75,-.25-1.5*q)) if v else (lambda p,q,a=a,w=w:(math.sin(a)*.10+w+.28*math.sin(q*9+w*20),.22,-1.)),.30,.62 if v else .42,n=10,raus=1.06 if v else 1.09),r.uniform(.0080,.0115),.4))
    hw=lambda c:{'head':1} if c.z>1.64 else {'head':max(0,(c.z-1.48)/.16),'chest':1-max(0,(c.z-1.48)/.16)};haare(F,M,L,[BL,(.80,.62,.32),(.48,.31,.12)],2,wf=hw)
    from stil import Laub
    def laub(p,d,n,l,b): 
        from stil import leg,blatt
        return leg(blatt(l,b,.0045,.22,.5,6),p,d,n)
    A=[];B=[];c0=Vector((0,.014,.082))
    for i in range(40):
        a=i/40*math.tau;q=Vector((math.sin(a),-math.cos(a),0));p=c0+Vector((q.x*.086,q.y*.103,0));v=(i*7)%5;f=1+.5*max(0,math.cos(a));(A if i%2 else B).append(laub(p+Vector((0,0,.004*v)),(q.x*.45+q.y*(.5 if i%2 else -.5),q.y*.45-q.x*(.5 if i%2 else -.5),1.),q,(.052+.010*v)*f,.0125))
    for a in np.linspace(0,math.tau,10)[:-1]: q=Vector((math.sin(a),-math.cos(a),0));f=1+.45*max(0,math.cos(a));p=c0+Vector((q.x*.088,q.y*.105,0));A.append(tube([p,p+q*.012+Vector((0,0,.045*f)),p+q*.004+Vector((0,0,.095*f))],[.0050,.0042,.0008],n=10,res=7));[A.append(laub(p+q*.008+Vector((0,0,z*f)),(q.y*s,-q.x*s,.9),q,.034,.0095)) for z in(.035,.058) for s in(-1,1)]
    ri=tube([c0+Vector((math.sin(a)*.0865,-math.cos(a)*.1035,.004*math.sin(a*9))) for a in np.linspace(0,math.tau,40)],.0072,n=80,res=8);F.add(M(join(ri,*A)),'gold','head',tint=GOLD,ang=45);F.add(M(join(*B)),'leder','head',tint=(.075,.23,.030),ang=45)
    K=rumpf(.98,1.,.96);K.minus(quader((0,0,.80),(1,1,.12),0),.01);K.drauf(lambda P:falten(P,.0025,(30,12),1));K=K.netz(1);BV=flaeche(K);F.add(K,'samt','chest',tint=DG,wf=rumpf_w,ang=70);Z=[[(k*.014,z) for z in np.linspace(.98,1.45,20)] for k in(1,-1)];F.add(zier(BV,Z,r=.0052,ab=.003),'gold','chest',tint=GOLD,wf=rumpf_w);A=[]
    for k in(1,-1):
        for i in range(6):
            z=1.06+.062*i;p,n=aufprall(BV,(k*(.030+.010*i),-1,z),(0,1,0))
            if p: A.append(laub(p+n*.003,(k*.8,0,.8),n,.055,.014))
    F.add(join(*A),'gold','chest',tint=GOLD,wf=rumpf_w,ang=40);ranken_rock(F,[GR,DG],l=.72,n=7,spir=False);guertel(F,.985,.162,.138,.022,.009,tint=(.10,.050,.022));spange(F,(0,-.153,.985),.036,'pelvis')
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,m='leinen',tint=(.045,.040,.028),stiefel=(.060,.038,.018),schaft=.40);aermel(F,k,m='samt',tint=GR,r=(.070,.066,.056),weit=.045);faust(F,k,m='haut',tint=HA,g=.95);p=Vector(paar(J['wr'],k));d=(Vector(paar(J['wr'],k))-Vector(paar(J['el'],k))).normalized();b=reif_((0,0,0),.098,.0065,36);b.transform(Matrix.Translation(p+d*.004)@d.to_track_quat('Z','Y').to_matrix().to_4x4());F.add(b,'gold','farm.'+q,tint=GOLD) if 0 else None
        c=subsurf(solid(_bm([(k*.012,-.150,1.420),(k*.070,-.105,1.480),(k*.100,-.015,1.515),(k*.070,.060,1.540),(k*.085,.075,1.625),(k*.125,-.015,1.615),(k*.110,-.125,1.565),(k*.048,-.172,1.470)],[(0,1,6,7),(1,2,5,6),(2,3,4,5)]),.011),2);F.add(c,'samt','chest',tint=GR,ang=70);F.add(tube([(k*.048,-.180,1.470),(k*.113,-.132,1.567),(k*.131,-.015,1.620),(k*.088,.081,1.630)],.0060,n=24,res=7),'gold','chest',tint=GOLD)
    prof=[(1.505,.115,.108,.02),(1.475,.228,.158,.015),(1.405,.312,.200,.01),(1.20,.350,.228,.02),(.88,.372,.260,.03),(.52,.405,.300,.05),(.12,.460,.370,.07)];m_,pt=mantel(prof,lambda t:24+66*t**1.1,lambda t:336-66*t**1.1,nu=130,nv=70,am=.075,fal=(9,.5),seed=6);w=mantel_w();F.add(m_,'samt','cape1',tint=GR,wf=w,ang=70,dec=1.2);F.add(join(saum(pt,t=1.,n=110,r=(.012,.008)),saum(pt,u=0.),saum(pt,u=1.)),'gold','cape1',tint=GOLD,wf=w);A=[]
    r=random.Random(3);Q=[]
    def auf(u,v,wi,l=.052,b=.0145):
        p=pt(u,v);n=(pt(min(1,u+.01),v)-pt(max(0,u-.01),v)).cross(pt(u,min(1,v+.01))-pt(u,max(0,v-.01))).normalized();n=n if n.dot(Vector((p.x,p.y-.03,0)))>0 else -n;s=n.cross(Vector((0,0,1))).normalized();A.append(laub(p+n*.010,tuple(Vector((0,0,1))*math.cos(wi)+s*math.sin(wi)),tuple(n),l,b))
    for i in range(700):
        u,v=r.random(),r.uniform(.08,.80);p=pt(u,v)
        if all((p-q).length>.105 for q in Q): Q.append(p);auf(u,v,r.uniform(-1.2,1.2),.045,.012)
    for i in range(36): auf((i+.5)/36,.955,.75 if i%2 else -.75,.062,.017)
    F.add(join(*A),'gold','cape1',tint=GOLD,wf=w,ang=40,dec=1.5)
    for k in(1,-1): spange(F,(k*.080,-.188,1.400),.040,n=(k*.3,-1,.25))
    # Stab mit Kräuterkrone
    g=griff(F);gr='grip.R';F.add(g(tr(join(tube([(0,0,-.80),(.008,0,-.3),(-.006,0,.2),(0,0,.62)],[.014,.018,.017,.020],n=34,res=11),*[tube([(0,0,.55),(math.sin(a)*.06,math.cos(a)*.06,.66),(math.sin(a+.6)*.075,math.cos(a+.6)*.075,.77),(math.sin(a+1.4)*.02,math.cos(a+1.4)*.02,.87)],[.015,.013,.010,.002],n=20,res=8) for a in(0,2.1,4.2)]),(0,0,0),(0,0,0)),(90,0,0)),'holz',gr,tint=(.22,.12,.050),q=lambda v:Vector((v.x,v.z,-v.y)));F.add(g(tr(sph(.034,1,1,1.25,18,12),(0,0,.72))),'licht',gr,tint=(.45,1.,.12));A=[laub(Vector((math.sin(a)*.03,math.cos(a)*.03,.60+.035*(i%6))),(math.sin(a),math.cos(a),.9),(math.sin(a)*-.5,math.cos(a)*-.5,1),.085,.024) for i,a in enumerate(np.linspace(0,math.tau*3,18))];F.add(g(join(*A)),'leder',gr,tint=(.090,.28,.035),ang=45);return F
def marwin():
    """Marwin der Pionier: blonder Tüftler mit Schutzbrille, grüner Nietenumhang, Werkzeuggürtel, Schraubenschlüssel"""
    F=Fein('marwin',.98);rig(F);HA=(.66,.38,.24);BL=(.56,.32,.090);GR=(.040,.085,.022);LE=(.115,.052,.026)
    t,M=kopf(F,ton=HA,auge=(.12,.14,.06),brauen=(.30,.16,.05),mund='zahn',lid=.0115,brauform=(.10,0),kiefer=1.0,kinn=1.0,nase=1.,braue=1.0,braudick=1.2,wange=1.05);kappe_haar(F,M,BL);r=random.Random(6);L=[]
    for i in range(230):
        az=r.uniform(-180,180);v=abs(az)<62;a=math.radians(az);w=r.uniform(-.3,.3);L.append((wuchs(az,r.uniform(28 if v else -30 if abs(az)>95 else 5,88),r.uniform(.09,.13),(lambda p,q,a=a,w=w:(math.sin(a)*1.1+.35+w,.45,.7-2.4*q)) if v else (lambda p,q,a=a,w=w:(math.sin(a)*(.1+1.6*max(0,q-.62))+w,.30+w,-1.+1.7*max(0,q-.62))),.45,.45,raus=1.12),r.uniform(.0085,.0125)))
    haare(F,M,L,[BL,(.72,.46,.15),(.40,.21,.05)],2)
    # Schutzbrille auf der Stirn
    B=lambda b:M(tr(b,(0,.004,.074),(-24,0,0)));F.add(B(lathe([(1.0,-.013),(1.055,-.012),(1.055,.012),(1.0,.013)],50) if 0 else tr(lathe([(1.08,-.011),(1.12,-.010),(1.12,.010),(1.08,.011)],60),(0,.012,0),(0,0,0),(.084,.100,1))),'leder','head',tint=LE);F.add(B(join(*[tr(lathe([(.019,-.006),(.0285,-.010),(.0300,.004),(.0270,.020),(.0215,.022),(.0205,.012)],28),(k*.031,-.106,.0),(90,0,k*14)) for k in(1,-1)],tr(box(.018,.010,.010,.003,2),(0,-.112,.0)))),'messing','head',tint=(.70,.44,.16),ang=45);F.add(B(join(*[tr(sph(.0215,1,1,.35,20,10),(k*.031,-.118,.0),(90,0,k*14)) for k in(1,-1)])),'nass','head',tint=(.020,.035,.030))
    K=rumpf(1.02,1.02,1.);K.minus(quader((0,0,.80),(1,1,.12),0),.01);K.drauf(lambda P:falten(P,.0040,(34,13),1));F.add(K.netz(1),'leinen','chest',tint=(.36,.29,.19),wf=rumpf_w,ang=75);W=rumpf(1.07,1.12,1.10);W.minus(quader((0,0,1.55),(1,1,.18),0),.01).minus(quader((0,0,.86),(1,1,.16),0),.01).minus(seil_([(0,-.24,1.48),(0,-.24,1.36)],[.085,.02]),.01).beide(lambda k:ell((k*.255,.0,1.40),(.085,.13,.12)),.01,True);W.drauf(lambda P:.006*np.exp(-(P[...,0]/.0035)**2)*(P[...,1]<0));W=W.netz(1);WV=flaeche(W);F.add(W,'leder','chest',tint=(.055,.075,.028),wf=rumpf_w,ang=70);A=[]
    for i in range(6):
        for k in(1,-1): p,n=aufprall(WV,(k*.026,-1,1.04+.052*i),(0,1,0));A.append(tr(sph(.0085,1,.6,1,10,7),p)) if p else None
    F.add(join(*A),'messing','chest',tint=(.70,.44,.16),wf=rumpf_w);guertel(F,.985,.174,.148,.032,.011,tint=LE);schnalle(F,(0,-.166,.985),.080,.064,m='messing');lederrock(F,'leder',(.060,.075,.030),.985,.26,8,3,.072)
    for x,y,w in((-.13,-.095,38),(.13,-.095,-38),(.170,.02,-85),(-.170,.02,85)): c=Ton((-.05,-.04,-.07),(.05,.04,.05),.004);c.plus(quader((0,0,-.014),(.070,.042,.080),.012),0).plus(quader((0,-.010,.014),(.076,.034,.036),.010),0);F.add(tr(c.netz(1),(x,y-.02*(y<0),.940),(0,0,w)),'leder','pelvis',tint=LE)
    F.add(join(*[tr(lathe([(0,-.05),(.0065,-.05),(.0065,.05),(.012,.055),(.012,.10),(0,.105)],10),(.135+.022*i,-.125+.02*i,.975),(10,-8+8*i,0)) for i in(-1,0,1)]),'holz','pelvis',tint=(.34,.17,.07))
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,m='leinen',tint=(.105,.075,.045),stiefel=(.080,.038,.020),schaft=.45);stulpe(F,k,.45,.090,tint=LE);aermel(F,k,m='leinen',tint=(.36,.29,.19),r=(.078,.070,.056));x0,x1=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));Mv=(x1-x0).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();b=lathe([(.062,-.08),(.074,-.076),(.066,.03),(.060,.078),(.050,.08)],36,n=20);b.transform(Matrix.Translation(x0.lerp(x1,.60))@Mv);F.add(b,'messing','farm.'+q,tint=(.62,.38,.14),ang=60);faust(F,k,m='leder',tint=(.095,.045,.024),g=1.0)
    prof=[(1.505,.118,.110,.02),(1.478,.250,.172,.015),(1.415,.350,.220,.01),(1.20,.395,.245,.02),(.90,.420,.268,.03),(.62,.445,.295,.05)];m_,pt=mantel(prof,lambda t:16+62*t**1.1,lambda t:344-62*t**1.1,nu=110,nv=52,am=.060,fal=(8,.5),seed=7,th=.012);w=mantel_w();F.add(m_,'leder','cape1',tint=GR,wf=w,ang=70,dec=1.2);F.add(join(saum(pt,t=1.,n=90),saum(pt,u=0.),saum(pt,u=1.)),'leder','cape1',tint=(.15,.075,.035),wf=w);r=random.Random(2);A=[];Q=[]
    for i in range(800):
        p=pt(r.random(),r.uniform(.06,.96))
        if all((p-q).length>.062 for q in Q): Q.append(p);A.append(tr(sph(.0066,1,1,1,8,6),p+Vector((p.x,p.y-.03,0)).normalized()*.010))
    F.add(join(*A),'messing','cape1',tint=(.80,.52,.18),wf=w,dec=1.8);spange(F,(0,-.198,1.425),.044,m='messing',tint=(.80,.50,.18));H=Ton((-.24,-.21,1.36),(.24,.27,1.66),.0080);H.plus(seil_([(.060,-.160,1.440),(.155,-.05,1.495),(.130,.105,1.530),(0,.155,1.545),(-.130,.105,1.530),(-.155,-.05,1.495),(-.060,-.160,1.440)],[.016,.034,.046,.056,.046,.034,.016]),0);F.add(H.netz(1),'leder','chest',tint=(.050,.100,.030),ang=75)
    # großer Schraubenschlüssel, Zahnrad als Anhänger
    g=griff(F);gr='grip.R';S=Ton((-.10,-.03,-.24),(.10,.03,.52),.0050);S.plus(quader((0,0,.10),(.030,.018,.60),.008),0).plus(ell((0,0,.40),(.070,.0150,.066)),.02).minus(quader((0,0,.455),(.052,.08,.090),.004),.003).plus(ell((0,0,-.18),(.034,.013,.034)),.015).minus(ell((0,0,-.18),(.016,.05,.016)),.002);F.add(g(S.netz(1)),'eisen',gr,tint=(.40,.40,.42),ang=60);F.add(g(join(*[reif_((0,0,-.06+.0165*i),.0165,.0060,14) for i in range(9)])),'leder',gr,tint=LE)
    za=[((.030 if (i//2)%2 else .038)*math.sin(i/32*math.tau),(.030 if (i//2)%2 else .038)*math.cos(i/32*math.tau)) for i in range(32)];F.add(tr(join(prism(za,.010,.0015),tr(sph(.010,1,.8,1,10,7),(0,0,0))),(-.115,-.190,.915),(0,0,-20)),'messing','pelvis',tint=(.75,.47,.17),ang=35);return F
ALLE=dict(koenig=koenig,don=don,kraeuterkoenig=kraeuterkoenig,marwin=marwin)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in ALLE] or ALLE: reset();fertig(ALLE[n](),36000,1024,12)
