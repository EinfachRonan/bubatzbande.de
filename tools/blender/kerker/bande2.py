# Bubatzbande, Teil 2: die Wölfe Artur (Held) und Allan (Hauptmann der Wache)
from mensch import *
from kit import _bm
from bande1 import lederrock
def wolfskopf(F,c=(0,-.02,1.735),s=1.16,rueck=(.085,.078,.080),hell=(.50,.46,.42),mittel=(.22,.20,.195),auge=(.85,.48,.04),narbe=False,seed=2,wucht=False):
    """Wolfskopf mit gemaltem und echtem Fell; Schnauze nach -y"""
    M=lok(F,c,s);t=Ton((-.17,-.28,-.24),(.17,.18,.18),.0042);p=t.plus;p(ell((0,.010,.030),(.082,.095,.080)),0);p(ell((0,-.045,-.005),(.070,.070,.066)),.04)
    p(seil_([(0,-.070,.004),(0,-.130,-.012),(0,-.190,-.026),(0,-.222,-.030)],[.050,.0385,.0315,.024]),.035);p(ell((0,-.090,.040),(.036,.045,.022)),.03)
    for k in(1,-1):
        p(ell((k*.062,-.035,-.030),(.040,.046,.050)),.035);p(ell((k*.020,-.175,-.040),(.0185,.045,.021)),.018);p(seil_([(k*.012,-.105,.040),(k*.040,-.088,.052),(k*.070,-.050,.050)],[.011,.0145,.010]),.02)
    p(seil_([(0,-.060,-.052),(0,-.130,-.060),(0,-.186,-.060)],[.034,.0235,.0165]),.016)
    t.beide(lambda k:ell((k*.047,-.092,.026),(.0205,.016,.0115),(0,k*-16,k*-28)),.010,True)
    x,y,z=[t.P[...,i] for i in range(3)];zm=-.0475+.10*np.clip(-.13-y,0,1)+.16*np.clip(y+.105,0,1)+1.2*np.clip(np.abs(x)-.032,0,1);t.d+=(np.exp(-((z-zm)/.0032)**2)*.0085*(y<-.055)*(y>-.222)*(np.abs(x)>.006)).astype(np.float32)
    p(seil_([(0,.050,-.26),(0,.030,-.13),(0,.010,-.02)],[.082,.076,.070]),.05)
    t.d-=(np.exp(-((np.abs(x)-.016)/.004)**2)*np.exp(-((z-.004)/.006)**2)*0).astype(np.float32);TM=t.netz(1)
    def farbe(P):
        x,y,z=P;ax=abs(x);h=0.
        if y<-.085 and z<.004+.35*max(0,-.11-y): h=max(h,min(1,(.004-z+.02)*30))
        h=max(h,min(1,max(0,(ax-.030)/.02))*min(1,max(0,(.004-z)/.02))*(1 if y<.02 else max(0,1-(y-.02)*18)))
        h=max(h,min(1,max(0,(-.055-z)/.02))*(1 if y<.0 else max(0,1-y*14)))
        br=math.exp(-((ax-.038)/.018)**2-((z-.064)/.011)**2)*(y<-.03);h=max(h,br*.8)
        o=Vector(rueck).lerp(Vector(hell),h)
        if y<-.09 and ax<.017 and z>-.012: o=o.lerp(Vector(rueck)*.6,.8)
        m=math.exp(-((ax-.050)/.022)**2-((z-.026)/.014)**2)*(y<-.04);o=o.lerp(Vector((.030,.027,.030)),min(1,m*1.2))
        if y<-.055 and abs(z-(-.0475+.10*max(0,-.13-y)+.16*max(0,y+.105)))<.0052: o=Vector((.020,.012,.012))
        return tuple(o)
    f0=lambda v:farbe((v-Vector(c))/s);F.add(M(TM),'pelz','head',tintf=f0,ang=80,dec=1.4,wf=lambda v:{'head':1} if v.z>c[2]-.10*s else {'head':max(0,min(1,(v.z-c[2]+.20*s)*8)),'neck':1-max(0,min(1,(v.z-c[2]+.20*s)*8))})
    # Nase, Augen, Lider
    n=Ton((-.03,-.262,-.055),(.03,-.19,.012),.002);n.plus(ell((0,-.225,-.016),(.0185,.0175,.0145)),0).plus(ell((0,-.232,-.026),(.010,.010,.013)),.008).beide(lambda k:ell((k*.0105,-.239,-.018),(.0050,.008,.0040),(0,k*24,k*20)),.003,True);F.add(M(n.netz(1)),'nass','head',tint=(.020,.016,.018),ang=75)
    for k in(1,-1):
        e=Vector((k*.0465,-.0795,.0245));r=.0180;D=Vector((k*.42,-1,.03)).normalized();X=D.cross(Vector((0,0,1))).normalized();Y=X.cross(D);F.add(M(tr(sph(r,1,1,1,28,20),e)),'augapfel','head',tint=auge,q=lambda v,e=e,X=X,Y=Y,D=D:(lambda p:Vector(((p-e).dot(X)/r*.86,(p-e).dot(Y)/r*.86,0)) if (p-e).dot(D)>0 else Vector((3,3,0)))((v-Vector(c))/s),ang=80)
        l=Ton(tuple(e-Vector((.034,)*3)),tuple(e+Vector((.034,)*3)),.0015);l.plus(ell(e,(.0214,)*3),0).minus(ell(e,(.0178,)*3),0).minus(ell(tuple(e+D*.0195+Vector((0,0,-.0026))),(.0220,.022,.0080),(0,k*-19,math.degrees(math.atan2(D.x,-D.y)))),.002);F.add(M(l.netz(1)),'pelz','head',tint=(.022,.019,.021),ang=70)
    # Ohren: Tüte mit hellem Innenfell
    for k in(1,-1):
        O=Ton((-.075,-.05,-.03),(.075,.055,.185),.0040);O.plus(seil_([(0,.004,-.01),(0,.006,.055),(k*.006,.010,.115),(k*.012,.012,.160)],[.044,.040,.022,.004]),0);O.d=smax(O.d,((np.abs(O.P[...,1]-.004)-.021)).astype(np.float32),.02);O.minus(seil_([(k*-.004,-.022,.012),(k*-.002,-.020,.060),(k*.006,-.012,.118)],[.031,.026,.010]),.006);b=O.netz(1);Mx=Matrix.Translation((k*.058,.018,.078))@Euler(rad(-6,k*15,k*-20)).to_matrix().to_4x4();b.transform(Mx);F.add(M(b),'pelz','head',tint=rueck,ang=75,tintf=None)
        A=[];r_=random.Random(3)
        for i in range(24): u=r_.uniform(-1,1);q=Vector((u*.026,-.006,.006+r_.uniform(0,.05)));A.append(tube([q,q+Vector((u*.004,-.010,.020)),q+Vector((-u*.010,-.008,.050))],[(.0045,.003),(.0042,.0025),(.0004,.0004)],n=6,res=5))
        b=join(*A);b.transform(Mx);F.add(M(b),'pelz','head',tint=hell,ang=75)
    # Fellbüschel: kurz im Gesicht, lang an Wangen, Hals und Nacken
    def richt(P): return (P.x*(1.6 if P.y<.02 else .6),1.0 if P.z>-.05 else .25,-.35-(1.6 if P.z<-.03 else 0))
    fc=lambda P:tuple(round(q*w,2) for q in farbe(P) for w in(1,)) ;st=lambda P:tuple(Vector(rueck).lerp(Vector(hell),round(max(0,min(1,(farbe(P)[1]-rueck[1])/(hell[1]-rueck[1])))*4)/4))
    ln=lambda P:.027+.055*min(1,max(0,(abs(P.x)-.045)/.03))*(P.z<.02)*(1 if P.y>-.07 else .4)+.040*min(1,max(0,(-.05-P.z)/.05))+.030*(P.y>.03)
    wo=lambda P:((P[:,1]>-.080)|(P[:,2]<-.075))&~((np.hypot((np.abs(P[:,0])-.047)/1.5,P[:,2]-.026)<.021)&(P[:,1]<-.03))&(P[:,2]>-.215)&~((P[:,1]<-.14))
    if wucht:   # wenige große, spitze Büschel: Backenbart, Kehle, Mähne im Nacken
        from wucht import zotten
        L=[];H=[]
        for k in(1,-1):
            for x,y,z,dx,dy,dz,l,b,hh in((.052,-.030,.034,.62,.75,.05,.075,.019,0),(.062,-.040,.004,.80,.62,-.30,.105,.026,1),(.062,-.052,-.034,.66,.52,-.75,.110,.027,1),(.046,-.066,-.066,.34,.30,-1.,.105,.025,1),(.066,.010,.030,.55,.85,-.35,.095,.026,0),(.072,.012,-.020,.60,.80,-.75,.115,.030,0),(.070,-.004,-.068,.46,.40,-1.,.115,.030,1),(.046,.060,.052,.35,1.,-.30,.100,.028,0),(.054,.064,.000,.42,.95,-.75,.115,.031,0),(.060,.056,-.060,.40,.70,-1.,.115,.032,0)):
                d=Vector((k*dx,dy,dz)).normalized();p=Vector((k*x,y,z));n=Vector((k*x,y-.01,z*.5)).normalized();L.append(([p-n*.016-d*.012,p+n*.006+d*l*.25,p+n*.010+d*l*.55,p+n*.002+d*l*.82,p-n*.002+d*l+Vector((0,0,.010))],b));H.append(hh)
        for x,y,z,l,b,hh in((0,.078,.070,.095,.028,0),(0,.092,.018,.115,.032,0),(0,.090,-.045,.115,.034,0),(0,-.080,-.078,.125,.036,1),(.034,-.074,-.074,.120,.034,1),(-.034,-.074,-.074,.120,.034,1)): d=Vector((0,1.,-.75)).normalized() if y>0 else Vector((0,.15,-1));p=Vector((x,y,z));n=Vector((0,1 if y>0 else -1,.1));L.append(([p-n*.016-d*.012,p+n*.006+d*l*.25,p+n*.010+d*l*.55,p+n*.002+d*l*.82,p+d*l],b));H.append(hh)
        w_=lambda v:{'head':1} if v.z>c[2]-.10*s else {'head':max(0,min(1,(v.z-c[2]+.22*s)*7)),'neck':1-max(0,min(1,(v.z-c[2]+.22*s)*7))}
        for h_,f_ in((0,[tuple(x*1.15 for x in rueck),tuple(x*.85 for x in rueck)]),(1,[hell,tuple(x*.80 for x in hell)])): zotten(F,[l for l,h in zip(L,H) if h==h_],'zotte','head',f_,seed,M,wf=w_)
    else: fellen(F,t,'head',1150,.0088,wo,richt,ln,lambda P:.0040+.085*(ln(P)-.022),st,'pelz',seed,.42,.6,M=M,ng=6,flach=.40,dec=.6,wf=lambda v:{'head':1} if v.z>c[2]-.10*s else {'head':max(0,min(1,(v.z-c[2]+.22*s)*7)),'neck':1-max(0,min(1,(v.z-c[2]+.22*s)*7))})
    A=[]
    for k in(1,-1):
        for i in range(5): y0=-.135-.014*i;q=Vector((k*(.030-.0012*i),y0,-.030));A.append(tube([q,q+Vector((k*.030,.010,-.004)),q+Vector((k*.062,.030,-.016))],[.0009,.0008,.0003],n=6,res=4))
    F.add(M(join(*A)),'haar','head',tint=(.03,.028,.03));F.add(M(join(*[tube([(k*.0245,-.186,-.044),(k*.0255,-.190,-.052),(k*.0245,-.189,-.062)],[.0042,.0036,.0004],n=6,res=7) for k in(1,-1)])),'elfen','head',tint=(.92,.88,.78));return t,M
def krone(F,M,c,rx,ry,h,steine=(.9,.02,.03),kipp=(0,0,0),n=8,bone='head',tint=GOLD):
    """goldene Zackenkrone mit Lilien, Bögen und Edelsteinen"""
    g=lambda b:M(tr(b,c,kipp));P=lambda a,z,r=1.:Vector((math.sin(a)*rx*r,-math.cos(a)*ry*r,z));A=[tr(lathe([(.965,-.013),(1.03,-.013),(1.045,-.009),(1.02,-.004),(1.02,.013),(1.045,.018),(1.03,.022),(.965,.022)],72),(0,0,0),(0,0,0),(rx,ry,1))]
    for i in range(n):
        a=i/n*math.tau;hh=h*(1. if i%2==0 else .72);A.append(tube([P(a-.30,.018),P(a-.17,hh*.36,1.02),P(a-.05,hh*.55,1.05),P(a,hh*.98,1.09)],[.0050,.0054,.0060,.0012],n=16,res=8));A.append(tube([P(a+.30,.018),P(a+.17,hh*.36,1.02),P(a+.05,hh*.55,1.05),P(a,hh*.98,1.09)],[.0050,.0054,.0060,.0012],n=16,res=8))
        for s in(-1,1): A.append(tube([P(a+s*.05,hh*.52,1.05),P(a+s*.17,hh*.66,1.08),P(a+s*.21,hh*.54,1.10),P(a+s*.14,hh*.48,1.09)],[.0044,.0046,.0038,.0016],n=14,res=7))
        A.append(tr(sph(.0078,1,1,1,12,8),P(a,hh*.99,1.09)));A.append(tr(sph(.0054,1,1,1,10,7),P(a+math.pi/n,.030,1.03)));q=Vector((math.sin(a),-math.cos(a),0)).to_track_quat('-Y','Z').to_matrix().to_4x4();b=prism([(-.013,0),(0,-.017),(.013,0),(0,.021)],.008,.0015);b.transform(Matrix.Translation(P(a,hh*.44,1.05))@q);A.append(b)
    F.add(g(join(*A)),'gold',bone,tint=tint,ang=45,dec=1.4);B=[]
    for i in range(n*2): a=i/n/2*math.tau;B.append(tr(sph(.0062 if i%2 else .0088,1,1,1,12,8),P(a,.0045,1.03)))
    F.add(g(join(*B)),'kristall',bone,tint=steine)
def panzer_gold(F,K,BV,tint=GOLD,grund=(.085,.050,.022),m='gold'):
    """reich verzierter Brustpanzer: Ranken in Gold auf dunklem Grund"""
    Z=[]
    for k in(1,-1):
        Z+=[spirale(k*.080,1.345,.042,k,0,1.5,k),spirale(k*.062,1.235,.036,-k,0,1.4,k),spirale(k*.115,1.180,.026,k,1.,1.3,k),spirale(k*.045,1.120,.026,k,2.,1.3,k),[(k*.012,1.045),(k*.050,1.075),(k*.098,1.120),(k*.128,1.200),(k*.120,1.275),(k*.142,1.345)],[(k*.010,1.42),(k*.048,1.405),(k*.100,1.408),(k*.150,1.385)],[(k*.010,1.020),(k*.06,1.028),(k*.13,1.052)]]
    Z+=[[(0,z) for z in np.linspace(1.02,1.42,14)]];return zier(BV,Z,r=.0058,ab=.003,res=7)
def artur():
    """Artur King Kebab: Wolfskönig in goldgeranktem Rot, Pelzkragen, Zackenkrone; kämpft mit dem Dönerspieß"""
    JA=dict(J,sh=(.245,.01,1.43),el=(.340,.035,1.14),wr=(.385,-.03,.89),ha=(.395,-.055,.80));F=Fein('artur',1.03);rig(F,JA,extra=(('schwanz','pelvis',(0,.13,.96),(0,.32,.62)),('schwanz2','schwanz',(0,.32,.62),(0,.42,.36))));ROT=(.30,.012,.014);DR=(.15,.008,.012);FELL=(.085,.078,.080);BR=(.115,.060,.034)
    t,M=wolfskopf(F);krone(F,M,(0,.022,.093),.066,.070,.088,kipp=(-9,0,0))
    # Untergewand, Goldpanzer
    K=rumpf(1.16,1.10,1.05);K.drauf(lambda P:falten(P,.0035,(38,13),2));K.minus(quader((0,0,.80),(1,1,.12),0),.01);F.add(K.netz(1),'leinen','chest',tint=(.055,.012,.014),wf=rumpf_w,ang=75)
    W=rumpf(1.21,1.22,1.13);W.minus(quader((0,0,1.56),(1,1,.21),0),.01).minus(quader((0,0,.90),(1,1,.18),0),.008).beide(lambda k:ell((k*.285,.0,1.40),(.095,.14,.13)),.01,True).minus(seil_([(0,-.24,1.52),(0,-.24,1.44)],[.075,.03]),.01);W.beide(lambda k:ell((k*.080,-.120,1.330),(.070,.040,.060)),.02);W=W.netz(1);BV=flaeche(W);F.add(W,'gold','chest',tint=(.36,.17,.05),wf=rumpf_w,ang=65);F.add(panzer_gold(F,W,BV),'gold','chest',tint=(1.,.72,.26),wf=rumpf_w,dec=1.3)
    p,n=aufprall(BV,(0,-1,1.300),(0,1,0));F.add(tr(prism([(0,-.056),(.030,-.012),(.022,.026),(0,.046),(-.022,.026),(-.030,-.012)],.016,.004,1),p),'gold','chest',tint=GOLD,ang=40);F.add(tr(lathe([(0,-.034),(.019,-.004),(.015,.016),(0,.028)],7,1,.6),p+Vector((0,-.010,0))),'kristall','chest',tint=(1.,.05,.04),ang=25)
    # Tassetten und Rockbahnen
    from stil import rockgewicht
    for i in range(7):
        a=math.radians(-180+360/7*(i+.5));T_=Ton((-.13,-.04,-.46),(.13,.04,.03),.0068);X_,Z_=T_.P[...,0],T_.P[...,2];T_.d=np.maximum(np.abs(T_.P[...,1]+.008*np.sin(X_*32+i))-.0065,np.maximum(np.abs(X_)-(.078-.10*Z_*.35),np.maximum(Z_,-Z_-.40+.04*np.cos(X_*30)*0-.045*(1-np.abs(X_)*9)))).astype(np.float32);b=T_.netz(1);Mx=Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-.166-(.012 if i%2 else 0),.985))@Matrix.Rotation(math.radians(-12),4,'X');b.transform(Mx);w=rockgewicht(.98,.50);F.add(b,'samt','pelvis',tint=ROT if i%2 else DR,wf=w,ang=65)
        sp=[tube([(-.080,-.012,-.02),(-.090,-.012,-.22),(-.095,-.012,-.395),(0,-.012,-.440),(.095,-.012,-.395),(.090,-.012,-.22),(.080,-.012,-.02)],.0062,n=44,res=7),*[tube([(x,-.0125,z) for x,z in spirale(k*.040,-.33,.026,k,0,1.3,k)],.0036,n=26,res=6) for k in(1,-1)],tube([(0,-.0125,-.41),(0,-.0125,-.28),(0,-.0125,-.18)],[.0050,.0040,.0010],n=8,res=6)];c=join(*sp);c.transform(Mx);F.add(c,'gold','pelvis',tint=GOLD,wf=w)
    guertel(F,.990,.182,.155,.032,.011,tint=(.075,.032,.018));spange(F,(0,-.176,.990),.052,'pelvis');F.add(tr(sph(.017,1,1,.8,14,9),(0,-.195,.993),(90,0,0)),'kristall','pelvis',tint=(1.,.05,.04))
    F.add(join(*[tr(sph(.0085,1,.7,1,9,6),(math.sin(a)*.193,-math.cos(a)*.166,.990)) for a in np.linspace(.45,5.83,17)]),'gold','pelvis',tint=GOLD)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,JA,'leinen',(.050,.020,.018),(.110,.078,.066),(.075,.030,.018),.45,sg=1.06);stulpe(F,k,.45,.094,'pelz',BR)
        F.add(tr(lathe([(.078,-.13),(.092,-.12),(.094,.02),(.086,.085),(.060,.115)],34,1,1.02,-95,95,.005),(k*.1235,.002,.305)),'gold','shin.'+q,tint=(.36,.17,.05),ang=55);F.add(tr(join(*[tube([(math.sin(a)*.0975,-math.cos(a)*.0985,z) for a,z in P_],.0048,n=24,res=6) for P_ in([(0,-.115),(0,.0),(0,.10)],[(-1.5,-.115),(0,-.125),(1.5,-.115)],[(-1.4,.05),(-.5,.085),(0,.05),(.5,.085),(1.4,.05)],[(-1.2,-.06),(-.6,-.01),(0,-.06),(.6,-.01),(1.2,-.06)])]),(k*.1235,.002,.305)),'gold','shin.'+q,tint=GOLD)
        aermel(F,k,JA,'samt',DR,(.080,.070,.058));x0,x1=Vector(paar(JA['el'],k)),Vector(paar(JA['wr'],k));Mv=(x1-x0).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();S=lambda b,t_,Mv=Mv,x0=x0,x1=x1:(b.transform(Matrix.Translation(x0.lerp(x1,t_))@Mv),b)[1];F.add(S(lathe([(.066,-.085),(.080,-.082),(.076,.0),(.066,.070),(.072,.086),(.056,.086)],38,n=26),.60),'gold','farm.'+q,tint=(.36,.17,.05),ang=60);F.add(S(join(reif_((0,0,-.080),.079,.0065,36),reif_((0,0,.084),.069,.0065,34),*[tube([(math.cos(a+da)*.080*(1-.12*(z+.07)/.14),math.sin(a+da)*.080*(1-.12*(z+.07)/.14),z) for da,z in((0,-.07),(.35,-.02),(-.1,.03),(.0,.075))],.0042,n=18,res=6) for a in np.linspace(0,math.tau,7)[:-1]]),.60),'gold','farm.'+q,tint=GOLD);faust(F,k,JA,1.13,'pelz',(.10,.092,.095))
        A=[]   # Krallen
        x,y,z=paar(JA['ha'],k)
        for i in range(4): fy=y+(-.036+i*.0245)*1.13;A.append(tube([(x-k*.018,fy,z-.022),(x-k*.034,fy,z-.014),(x-k*.040,fy,z+.004)],[.0080,.0062,.0008],n=7,res=7))
        F.add(join(*A),'horn','hand.'+q,tint=(.035,.030,.030))
    # Prunkmantel
    prof=[(1.462,.215,.155,.015),(1.445,.270,.180,.012),(1.400,.325,.210,.01),(1.20,.372,.245,.02),(.88,.395,.280,.03),(.52,.425,.320,.05),(.16,.475,.370,.07)];m_,pt=mantel(prof,lambda t:24+72*t**1.1,lambda t:336-72*t**1.1,nu=130,nv=70,am=.080,fal=(9,.5),seed=2,th=.012);w=mantel_w();F.add(m_,'samt','cape1',tint=ROT,wf=w,ang=70,dec=1.2,tintf=lambda c:(1-.35*max(0,(.5-c.z)*1.6),)*3);F.add(join(saum(pt,t=1.,n=110,r=(.014,.009)),saum(pt,u=0.,r=(.012,.008)),saum(pt,u=1.,r=(.012,.008)),saum(pt,t=.93,n=110,r=(.006,.005))),'gold','cape1',tint=GOLD,wf=w)
    def aufm(L):
        A=[]
        for U,V_ in L:
            P=[]
            for u,v in zip(U,V_): p=pt(min(1,max(0,u)),min(1,max(0,v)));d=Vector((p.x,p.y-.03,0)).normalized();P.append(p+d*.0095)
            A.append(tube(P,[.0025]+[.0048]*(len(P)-2)+[.0016],n=len(P)*2,res=6))
        return join(*A)
    L=[]
    for i in range(11):
        u=.06+.088*i
        for sp in(1,-1): S_=spirale(0,0,1.,sp,math.pi/2*0,1.5,sp);L.append(([u+x*.015+sp*.017 for x,_ in S_],[.835-z*.027 for _,z in S_]))
        L.append(([u]*6,list(np.linspace(.915,.70,6))));L.append(([u-.02,u,u+.02],[.735,.700,.735]))
    F.add(aufm(L),'gold','cape1',tint=GOLD,wf=w,dec=1.2)
    # Pelzkragen
    H=Ton((-.36,-.27,1.30),(.36,.30,1.66),.0085);H.plus(seil_([(.085,-.185,1.395),(.185,-.105,1.440),(.245,.02,1.455),(.150,.130,1.490),(0,.165,1.510),(-.150,.130,1.490),(-.245,.02,1.455),(-.185,-.105,1.440),(-.085,-.185,1.395)],[.034,.050,.058,.060,.062,.060,.058,.050,.034]),0);b=H.netz(1);F.add(b,'pelz','chest',tint=BR,ang=75);r=random.Random(1);fellen(F,H,'chest',520,.0175,lambda P:P[:,2]>1.36,lambda P:(P.x*1.5,P.y*1.2-.05,-.75),.062,.0085,lambda P:BR if (int(P.x*400)+int(P.y*300))%3 else (.21,.120,.068),'pelz',3,.45,.5,ng=6,dec=.7)
    for k in(1,-1): spange(F,(k*.092,-.226,1.388),.046,n=(k*.2,-1,.2))
    F.add(join(*[tr(tube([(math.cos(a)*.0125,0,math.sin(a)*.0085) for a in np.linspace(0,math.tau,11)],.0032,n=12,res=6,up=(0,1,0),cap=False),(x,-.236-.004*math.cos(x*16),1.372+abs(x)*.16-.012),(0,0 if i%2 else 0,0 if i%2 else 90)) for i,x in enumerate(np.linspace(-.070,.070,9))]),'gold','chest',tint=GOLD)
    # Schwanz
    q=Ton((-.12,.05,.26),(.12,.56,1.02),.009);q.plus(seil_([(0,.12,.96),(0,.27,.80),(0,.36,.60),(0,.42,.40),(0,.44,.33)],[.030,.052,.062,.048,.012]),0);wf=lambda c:{'schwanz':max(0,min(1,(c.z-.50)*5)),'schwanz2':1-max(0,min(1,(c.z-.50)*5))};F.add(q.netz(1),'pelz','schwanz',tint=FELL,wf=wf);fellen(F,q,'schwanz',220,.020,lambda P:P[:,2]<.93,lambda P:(P.x,.35,-1),.075,.0095,lambda P:FELL if P.z>.46 else (.42,.40,.37),'pelz',4,.35,.5,wf=wf,dec=.7)
    # Dönerspieß: goldener Griff, Fleischscheiben, Stahlspitze
    g=griff(F);gr='grip.R';F.add(g(join(lathe([(0,-.130),(.020,-.128),(.027,-.112),(.020,-.094),(.014,-.086)],24),lathe([(.017,.070),(.040,.078),(.052,.090),(.056,.100),(.048,.110),(.026,.118),(.030,.135),(.020,.150)],32),*[tube([(math.sin(a)*.046,-math.cos(a)*.046,.100),(math.sin(a)*.078,-math.cos(a)*.078,.090),(math.sin(a)*.092,-math.cos(a)*.092,.112),(math.sin(a)*.080,-math.cos(a)*.080,.126)],[.009,.0085,.0070,.002],n=14,res=8) for a in(0,math.pi/2,math.pi,3*math.pi/2)])),'gold',gr,tint=GOLD,ang=50);F.add(g(join(lathe([(0,-.088),(.0165,-.088),(.0195,-.01),(.0175,.072),(0,.072)],20),*[tr(reif_((0,0,-.078+.0165*i),.0175,.0055,18),(0,0,0),(4*(-1)**i,3,0)) for i in range(10)])),'leder',gr,tint=(.075,.030,.017));F.add(g(lathe([(.0125,.12),(.0125,.94),(.0165,.955),(.0120,1.02),(.0008,1.13)],16)),'eisen',gr,tint=(.62,.62,.64),ang=35)
    A=[]
    r=random.Random(6)
    for i in range(9):
        z=.205+.079*i;R_=.076+.012*math.sin(i*1.9)-.0022*i+(.0 if i<8 else -.016);T_=Ton((-.12,-.12,-.065),(.12,.12,.065),.0058);T_.plus(ell((r.uniform(-.006,.006),r.uniform(-.006,.006),0),(R_,R_*.96,.043)),0)
        for j in range(7): a=j/7*math.tau+r.uniform(-.3,.3);T_.plus(ell((math.sin(a)*R_*.78,math.cos(a)*R_*.78,r.uniform(-.013,.013)),(.032,.032,.025),(r.uniform(-25,25),r.uniform(-25,25),0)),.016)
        T_.rau(.0040,.0095,i);A.append(tr(T_.netz(1),(0,0,z),(r.uniform(-7,7),r.uniform(-7,7),r.uniform(0,360))))
    F.add(g(join(*A)),'fleisch',gr,ang=70);A=[]
    for i in range(8): z=.245+.079*i;a=r.uniform(0,6);A.append(tr(lathe([(0,-.005),(.058,-.005),(.064,0),(.058,.005),(0,.005)],14),(math.sin(a)*.012,math.cos(a)*.012,z),(r.uniform(-9,9),r.uniform(-9,9),0)))
    F.add(g(join(*A[::2])),'nass',gr,tint=(.20,.42,.045));F.add(g(join(*A[1::2])),'nass',gr,tint=(.72,.60,.55));return F
def allan():
    """Allan King Kebab: Wolf, Hauptmann der Wache; grüner Nietenmantel, dunkler Plattenpanzer"""
    JA=dict(J,sh=(.245,.01,1.43),el=(.340,.035,1.14),wr=(.385,-.03,.89),ha=(.395,-.055,.80));F=Fein('allan',1.02);rig(F,JA);GR=(.045,.085,.016);PL=(.070,.072,.080)
    t,M=wolfskopf(F,rueck=(.060,.060,.066),hell=(.42,.42,.42),auge=(.75,.62,.06),seed=7);K=rumpf(1.16,1.10,1.05);K.minus(quader((0,0,.80),(1,1,.12),0),.01);F.add(K.netz(1),'leder','chest',tint=(.030,.028,.030),wf=rumpf_w,ang=75);W=rumpf(1.21,1.22,1.13);W.minus(quader((0,0,1.56),(1,1,.21),0),.01).minus(quader((0,0,.90),(1,1,.18),0),.008).beide(lambda k:ell((k*.285,.0,1.40),(.095,.14,.13)),.01,True).beide(lambda k:ell((k*.080,-.120,1.330),(.070,.040,.060)),.02)
    for z in(1.24,1.16,1.09): W.drauf(lambda P,z=z:.006*np.exp(-((P[...,2]-z-.25*np.abs(P[...,0]))/.0045)**2))
    W=W.netz(1);BV=flaeche(W);F.add(W,'rohr','chest',tint=PL,wf=rumpf_w,ang=65);Z=[[(k*x,z) for x,z in ((.012,1.40),(.06,1.375),(.11,1.33),(.145,1.26))] for k in(1,-1)]+[[(0,z) for z in np.linspace(1.03,1.41,14)]]+[spirale(k*.060,1.325,.028,k,0,1.3,k) for k in(1,-1)];F.add(zier(BV,Z,r=.0052,ab=.003),'messing','chest',tint=GOLD,wf=rumpf_w)
    guertel(F,.990,.182,.155,.030,.011,tint=(.075,.038,.020));schnalle(F,(0,-.172,.990),.080,.064);lederrock(F,'leder',(.045,.060,.020),.985,.33,8,3,.075)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein(F,k,JA,'leinen',(.032,.032,.028),(.110,.078,.066),(.060,.032,.020),.45,sg=1.06);stulpe(F,k,.45,.094,tint=(.080,.044,.024));F.add(tr(lathe([(.078,-.13),(.092,-.12),(.094,.02),(.086,.085),(.060,.115)],34,1,1.02,-95,95,.005),(k*.1235,.002,.305)),'rohr','shin.'+q,tint=PL,ang=55);aermel(F,k,JA,'leinen',(.035,.045,.024),(.080,.070,.058));x0,x1=Vector(paar(JA['el'],k)),Vector(paar(JA['wr'],k));Mv=(x1-x0).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();S=lambda b,t_,Mv=Mv,x0=x0,x1=x1:(b.transform(Matrix.Translation(x0.lerp(x1,t_))@Mv),b)[1];F.add(S(lathe([(.066,-.085),(.080,-.082),(.076,.0),(.066,.070),(.072,.086),(.056,.086)],38,n=26),.60),'rohr','farm.'+q,tint=PL,ang=60);F.add(S(join(reif_((0,0,-.080),.079,.0065,36),reif_((0,0,.084),.069,.0065,34)),.60),'messing','farm.'+q,tint=GOLD);faust(F,k,JA,1.13,'pelz',(.085,.085,.09))
    prof=[(1.505,.125,.118,.02),(1.475,.245,.175,.015),(1.405,.335,.222,.01),(1.20,.375,.250,.02),(.88,.395,.280,.03),(.52,.420,.310,.05),(.20,.455,.350,.06)];m_,pt=mantel(prof,lambda t:20+66*t**1.1,lambda t:340-66*t**1.1,nu=120,nv=66,am=.065,fal=(8,.5),seed=4,th=.013);w=mantel_w();F.add(m_,'leder','cape1',tint=GR,wf=w,ang=70,dec=1.2);F.add(join(saum(pt,t=1.,n=100),saum(pt,u=0.),saum(pt,u=1.),saum(pt,t=.27,n=90,r=(.007,.005))),'messing','cape1',tint=GOLD,wf=w);r=random.Random(2);A=[];Q=[]
    for i in range(900):
        u,v=r.random(),r.uniform(.06,.96);p=pt(u,v)
        if all((p-q).length>.060 for q in Q): Q.append(p);A.append(tr(sph(.0068,1,1,1,8,6),p+Vector((p.x,p.y-.03,0)).normalized()*.010))
    F.add(join(*A),'messing','cape1',tint=GOLD,wf=w,dec=1.8);H=Ton((-.26,-.23,1.36),(.26,.29,1.68),.0085);H.plus(seil_([(.090,-.165,1.440),(.175,-.06,1.495),(.140,.110,1.535),(0,.165,1.550),(-.140,.110,1.535),(-.175,-.06,1.495),(-.090,-.165,1.440)],[.020,.036,.050,.058,.050,.036,.020]),0);H.drauf(lambda P:.0035*np.sin(np.arctan2(P[...,0],P[...,1])*7+P[...,2]*60));F.add(H.netz(1),'leder','chest',tint=(.040,.072,.016),ang=75)
    for k in(1,-1): spange(F,(k*.088,-.215,1.405),.040,n=(k*.2,-1,.2))
    F.add(tube([(-.08,-.222,1.402),(0,-.228,1.380),(.08,-.222,1.402)],.0085,n=14,res=8),'messing','chest',tint=GOLD)
    # Hellebarde
    g=griff(F);gr='grip.R';F.add(g(lathe([(0,-.85),(.016,-.85),(.019,-.1),(.018,.78),(0,.78)],14,n=20),(28,0,0) if 0 else (90,0,0)),'holz',gr,tint=(.14,.070,.034),q=lambda v:Vector((v.x,v.z,-v.y)));F.add(g(join(tr(blade([(0,.030),(.12,.034),(.30,.001)],.012,.3),(0,0,.86)),tr(prism([(.02,-.05),(.10,-.11),(.19,-.14),(.225,-.02),(.205,.10),(.115,.075),(.02,.05)],.018,.005,1),(0,0,.80)),tr(prism([(-.02,-.03),(-.15,-.045),(-.10,.0),(-.02,.03)],.016,.004,1),(0,0,.80)),lathe([(.024,.70),(.030,.71),(.030,.87),(.022,.89)],16))),'eisen',gr,tint=(.50,.50,.53),ang=30);return F
ALLE=dict(artur=artur,allan=allan)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in ALLE] or ALLE: reset();fertig(ALLE[n](),58000 if n=='artur' else 40000,2048 if n=='artur' else 1024,16)
