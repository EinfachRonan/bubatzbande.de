# Stadtbewohner von Himmelsrast (ersetzen die alten fünf Auftraggeber). Aufruf: python3 stadt.py <name> [nur]
# Jede Figur ein Satz: Sonne als König, Fuchs mit zu großem Rucksack, Pilz als Braumeister, Schmied mit Glutmaske, Jägerin mit Hirschschädel.
from wucht import *
from helden import JN,JF,JB,hut_mantel,rock2,haende,scheibe,bart_
from bande2 import wolfskopf
RING=lambda r,z,n=33,ry=None:([(math.sin(a)*r,-math.cos(a)*(ry or r),z) for a in np.linspace(0,math.tau,n)[:-1]],[(math.sin(a),-math.cos(a),0) for a in np.linspace(0,math.tau,n)[:-1]])
def reif(r,z,b,d,ry=None): P,N_=RING(r,z,33,ry);return leiste(P,N_,b,d,True)
def koenig():
    """König Aurelio: geschlossener Goldhelm mit Sonnengesicht, Strahlenkranz hinter dem Kopf, weißer Bart, blauer Mantel, Sonnenzepter"""
    F=Fein('koenig',1.03);J=JW;rig(F,J);W=(.62,.60,.56);G=HGOLD;B=(.020,.085,.34);LI=(1.,.62,.08);M=lok(F,(0,-.03,1.775),1.44);r=random.Random(3)
    T=Ton((-.16,-.19,-.20),(.16,.17,.18),.0042);T.plus(ell((0,0,.030),(.112,.118,.112)),0).plus(seil_([(0,0,.02),(0,0,-.085)],[.108,.094]),.03).plus(seil_([(0,-.098,.040),(0,-.122,-.015),(0,-.118,-.030)],[.012,.020,.014]),.02).minus(quader((0,0,-.22),(1,1,.24),0),.004)
    T.beide(lambda k:ell((k*.046,-.112,.022),(.030,.030,.0125),(0,0,k*-10)),.006,True);F.add(M(T.netz(1)),'platte_','head',tint=W,ang=60)
    F.add(M(sph(.096,1,1,.7,20,12)),'platte_','head',tint=(.015,.012,.02));F.add(M(join(*[tr(sph(.018,1.25,.5,.62,14,10),(k*.046,-.098,.022)) for k in(1,-1)])),'glut','head',tint=LI)
    F.add(M(join(reif(.114,.058,.014,.012,.120),leiste([(0,-.120,.06),(0,-.108,.105),(0,-.060,.142),(0,0,.150),(0,.070,.136),(0,.114,.08)],[(0,-1,.1),(0,-.7,.7),(0,-.3,1),(0,0,1),(0,.4,1),(0,1,.3)],.013,.011),*[leiste([(k*.018,-.120,.046),(k*.050,-.116,.050),(k*.088,-.088,.040),(k*.094,-.084,.010)],[(0,-1,0),(k*.2,-1,0),(k*.7,-.7,0),(k*.8,-.6,0)],.009,.012) for k in(1,-1)])),'bronze','head',tint=G,ang=36)
    S=[]   # Strahlenkranz
    for i in range(13):
        a=math.radians(-120+20*i);l=.135 if i%2==0 else .085;S.append(tr(prism([(-.026,.0),(.026,0),(.015,l*.62),(0,l),(-.015,l*.62)],.020,.004,2,.006),(math.sin(a)*.150,.060,.035+math.cos(a)*.150),(0,math.degrees(a),0)))
    Wn=np.linspace(-2.15,2.15,31);S.append(leiste([(math.sin(a)*.150,.060,.035+math.cos(a)*.150) for a in Wn],[(0,-1,0)]*31,.020,.016));F.add(M(join(*S)),'bronze','head',tint=(.80,.44,.08),ang=32);F.add(M(raute((0,-.124,.075),(0,-1,.25),.046,.062,.018)[0]),'glut','head',tint=LI,ang=25)
    L=[]
    for x,z0,l,b in((-.066,-.050,.10,.026),(.066,-.050,.10,.026),(-.040,-.062,.16,.030),(.040,-.062,.16,.030),(0,-.064,.215,.034),(-.020,-.055,.19,.026),(.020,-.055,.19,.026)): y=-.096+abs(x)*.5;L.append(([(x,y+.010,z0),(x*1.08,y-.016,z0-l*.25),(x,y-.024,z0-l*.55),(x*.7,y-.018,z0-l*.82),(x*.3,y-.004,z0-l)],b))
    bart_(F,M,L,[(.78,.76,.72),(.90,.88,.84),(.62,.60,.58)])
    K=rumpf2(1.03,1.04,1.06);F.add(K.netz(1),'tuch','chest',tint=(.025,.050,.14),wf=rumpf_w,ang=75);T,BV=brust(F,1.03,1.04,1.06,tint=W);kragen2(F,.140,1.545,.036,.028,G);emblem(F,aufprall(BV,(0,-1,1.31),(0,1,0))[0]+Vector((0,-.012,0)),.092,LI,G,blatt_=10);guertel2(F,.222,.186,1.04,.05,.038,.026,G);F.add(raute((0,-.222,1.0),(0,-1,0),.072,.10,.028)[0],'glut','pelvis',tint=LI,ang=25)
    schurz(F,[(16,70,1.,.012),(-70,-16,1.,.012),(78,140,.9,.0),(-140,-78,.9,.0)],W,G,l=.32,rx=.212,ry=.178);rock2(F,[(-15,15,1.,.0),(148,212,1.,.0)],B,G,.50,rx=.206,ry=.176)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.025,.045,.12));schiene(F,k,W,G);knie(F,k,W,G);stiefel2(F,k,W,G);arm2(F,k,tint=B);s,e=[paar(J[x],k) for x in('sh','el')];ring2(F,s,e,.80,.102,'uarm.'+q,tint=G);armschiene(F,k,W,G);faust2(F,k,(.030,.060,.18),'ledern');schulter2(F,k,W,G,r=(.178,.182,.175));schulter2(F,k,B,G,r=(.130,.142,.128),kipp=8,sp=.03,b=.016,d=.014,hoch=.085)
    prof=[(1.510,.225,.185,.03),(1.450,.325,.235,.02),(1.33,.380,.260,.03),(1.05,.415,.295,.045),(.75,.455,.340,.06),(.45,.505,.390,.07),(.14,.570,.455,.08)];umhang2(F,prof,lambda t:74+14*t,lambda t:286-14*t,B,G,am=.060,fal=(5,.5),wf=mantel_w(1.45,.0),b=.028,d=.018)
    L=[]
    for lage,(rx,ry,z,l,b) in enumerate(((.255,.210,1.525,.13,.060),(.195,.165,1.585,.10,.052))):
        n_=12-lage*2
        for i in range(n_): a=math.radians(44+14*lage+i*((272-28*lage)/(n_-1)));d=Vector((math.sin(a),-math.cos(a),0));p=Vector((d.x*rx,.02+d.y*ry,z-.030*max(0,math.cos(a))));L.append(([p-d*.05+Vector((0,0,.012)),p+Vector((0,0,.022)),p+d*l*.55+Vector((0,0,-.012)),p+d*l*.80+Vector((0,0,-l*.45)),p+d*l*.82+Vector((0,0,-l*.75))],b))
    zotten(F,L,'zotte','chest',[(.80,.78,.74),(.70,.68,.66),(.88,.86,.82)],3)
    g=griff(F);gr='grip.R';A=[lathe([(0,-.42),(.026,-.41),(.034,-.38),(.018,-.34),(.019,.0),(.018,.40),(.036,.43),(.044,.47),(.026,.50)],14,n=20),tr(lathe([(.062,-.016),(.084,-.016),(.084,.016),(.062,.016)],24),(0,0,.595),(90,0,0))]
    for i in range(8): a=i*45;A.append(tr(prism([(-.018,.080),(.018,.080),(0,.150 if i%2==0 else .120)],.022,.003,2),(0,0,.595),(0,a,0)))
    F.add(g(join(*A)),'bronze',gr,tint=G,ang=36);F.add(g(tr(sph(.060,1,.55,1,20,14),(0,0,.595))),'glut',gr,tint=LI);return F
def don():
    """Händler Fennek: Fuchs in türkiser Jacke, riesiger Rucksack mit Deckenrolle, Laterne und Kram, Geldbeutel"""
    F=Fein('don',.97);J=dict(JN);rig(F,J);OR=(.66,.22,.035);HE=(.80,.72,.60);TK=(.020,.26,.27);LE=(.26,.115,.045);G=HGOLD;SE=(.70,.52,.26);LI=(1.,.66,.14);r=random.Random(5)
    t,M=wolfskopf(F,(0,-.035,1.765),1.40,seed=7,wucht=True,rueck=OR,hell=HE,mittel=(.74,.30,.06),auge=(.10,.42,.30))
    K=rumpf2(.92,.98,1.0);F.add(K.netz(1),'tuch','chest',tint=(.62,.54,.42),wf=rumpf_w,ang=75);T,BV=brust(F,.92,.98,1.0,tint=TK,m='ledern',dick=.014,unten=1.03);A=[]
    for i in range(4): p,n=aufprall(BV,(.0,-1,1.10+.082*i),(0,1,0));A.append(tr(sph(.019,1,.7,1,12,8),p))
    F.add(join(*A),'bronze','chest',tint=G,wf=rumpf_w);guertel2(F,.200,.170,1.03,.0,.040,.024,LE,'ledern');F.add(leiste([(-.050,-.200,.98),(-.050,-.200,1.08),(.050,-.200,1.08),(.050,-.200,.98)],[(0,-1,0)]*4,.014,.022,True),'bronze','pelvis',tint=G,ang=34);rock2(F,[(12,72,1.,.0),(-72,-12,1.,.0),(80,172,1.15,.0),(-172,-80,1.15,.0)],TK,G,.36,rx=.200,ry=.172,raus=.14)
    # Halstuch
    T=Ton((-.30,-.34,1.34),(.30,.30,1.68),.0085);T.plus(seil_([(.16,-.12,1.52),(.19,.03,1.56),(0,.18,1.58),(-.19,.03,1.56),(-.16,-.12,1.52),(0,-.215,1.475),(.16,-.12,1.52)],[.050,.055,.058,.055,.050,.056,.050]),0).plus(seil_([(.03,-.225,1.47),(.055,-.245,1.39),(.075,-.225,1.33)],[.036,.040,.016]),.02);F.add(T.netz(1),'tuch','chest',tint=(.62,.10,.050),ang=75)
    for k in(1,-1):
        bein2(F,k,tint=(.16,.095,.050),J=J,r=(.108,.084,.088,.064));stiefel2(F,k,LE,G,'ledern',J);schiene(F,k,LE,G,'ledern',J,.098);arm2(F,k,tint=(.62,.54,.42),r=(.088,.078,.062),J=J);armschiene(F,k,LE,G,'ledern',J,.100,.076,.03);faust2(F,k,(.10,.050,.030),'zotte',1.42,J)
        P=[(k*.13,-.158,1.20),(k*.150,-.185,1.34),(k*.165,-.120,1.50),(k*.160,.03,1.575),(k*.150,.16,1.50)];F.add(leiste(P,[(0,-1,0),(0,-1,.2),(0,-.6,.8),(0,0,1),(0,.6,.8)],.026,.018),'ledern','chest',tint=(.17,.075,.03),ang=40)
    # Rucksack
    b='chest';T=Ton((-.34,.08,.92),(.34,.60,1.86),.0095);T.plus(quader((0,.335,1.32),(.46,.30,.60),.085),0).plus(ell((0,.345,1.60),(.215,.150,.115)),.05);T.drauf(lambda P:.006*np.sin(P[...,2]*34+P[...,0]*9));F.add(T.netz(1),'ledern',b,tint=(.42,.21,.085),ang=75)
    S=lambda u,v:Vector((L_(-.235,.235,u),.335+.19*math.cos((u-.5)*.9)+.004,L_(1.62,1.36-.05*(1-abs(u-.5)*2),v)));setz(F,platte(S,18,8,.022,'ourl',.015,.013,Vector((0,.3,1.5))),b,(.30,.14,.055),G,'ledern')
    for x in(-.13,.13): F.add(leiste([(x,.535,1.56),(x,.555,1.40),(x,.525,1.12)],[(0,1,0)]*3,.022,.014),'ledern',b,tint=(.13,.055,.025));F.add(leiste([(x-.03,.562,1.36),(x-.03,.562,1.42),(x+.03,.562,1.42),(x+.03,.562,1.36)],[(0,1,0)]*4,.009,.014,True),'bronze',b,tint=G,ang=34)
    F.add(tr(lathe([(0,-.33),(.075,-.33),(.098,-.315),(.098,.315),(.075,.33),(0,.33)],20),(0,.34,1.745),(0,90,0)),'tuch',b,tint=(.52,.095,.050),ang=40);F.add(join(*[tr(lathe([(.094,-.022),(.108,-.022),(.108,.022),(.094,.022)],20),(x,.34,1.745),(0,90,0)) for x in(-.18,.18)]),'ledern',b,tint=(.13,.055,.025));F.add(join(*[tr(lathe([(.0,-.003),(.062,-.003),(.062,.004),(.040,.004),(.036,-.0),(.018,0),(.012,.006),(0,.006)],18),(x*.331,.34,1.745),(0,90*x,0)) for x in(-1,1)]),'tuch',b,tint=SE)
    for k,(z,s,c) in zip((1,-1),((1.18,1.,(.50,.30,.10)),(1.16,.9,(.13,.22,.34)))): F.add(tr(box(.11,.20,.24,.030,3),(k*.262,.34,z)),'ledern',b,tint=c,ang=60);F.add(tr(box(.125,.215,.07,.016,2),(k*.264,.34,z+.11)),'ledern',b,tint=LE,ang=50);F.add(tr(sph(.016,.8,1,1,10,7),(k*.330,.34,z+.085)),'bronze',b,tint=G)
    for x,a,c in((-.16,-10,(.72,.60,.38)),(-.10,6,(.66,.54,.33))): F.add(tr(lathe([(0,-.20),(.030,-.20),(.032,.20),(.018,.20),(.016,.17),(0,.17)],12),(x,.20,1.83),(-12,a,0)),'tuch',b,tint=c)
    c=Vector((.300,.10,1.50));F.add(tube([(.20,.20,1.70),(.27,.13,1.72),(.300,.10,1.66)],[.012,.012,.010],n=12,res=8),'bronze',b,tint=(.16,.13,.11));F.add(tr(join(lathe([(0,.125),(.018,.12),(.050,.085),(.058,.070),(.058,.062)],12),lathe([(.058,-.070),(.058,-.082),(.034,-.095),(0,-.095)],12),*[tr(box(.010,.010,.14,.002),(math.sin(w)*.050,math.cos(w)*.050,0)) for w in np.linspace(0,math.tau,7)[:-1]]),c),'bronze',b,tint=G,ang=36);F.add(tr(sph(.040,1,1,1.35,16,12),c),'glut',b,tint=LI)
    # Geldbeutel in der linken Hand
    p=Vector(paar(J['ha'],1));S=Ton((p.x-.17,p.y-.19,p.z-.36),(p.x+.17,p.y+.15,p.z+.14),.0070);c=p+Vector((0,-.02,-.18));S.plus(ell(tuple(c),(.118,.110,.112)),0).plus(seil_([tuple(c+Vector((0,0,.07))),tuple(p+Vector((0,0,-.04))),tuple(p+Vector((0,0,.070)))],[.058,.028,.060]),.05);S.drauf(lambda P:.006*np.sin(np.arctan2(P[...,0]-p.x,P[...,1]-p.y)*9)*np.clip((P[...,2]-c.z)*10,0,1));F.add(S.netz(1),'ledern','grip.L',tint=SE,ang=75);F.add(tr(lathe([(0,.006),(.030,.006),(.034,.012),(.046,.012),(.048,0),(0,0)],20),c+Vector((0,-.108,0)),(90,0,0)),'bronze','grip.L',tint=(1.,.62,.16),ang=40)
    # buschiger Schwanz
    L=[]
    for i in range(9): a=i/9*math.tau;d=Vector((math.cos(a),0,math.sin(a)));L.append(([Vector((0,.20,.92))+d*.03,Vector((.02,.36,.80))+d*.085,Vector((.04,.50,.74))+d*.110,Vector((.05,.62,.84))+d*.075,Vector((.05,.70,1.0))+d*.01],.058))
    zotten(F,L,'zotte','pelvis',[OR,(.74,.29,.06),(.54,.16,.025)],4);L=[]
    for i in range(6): a=i/6*math.tau;d=Vector((math.cos(a),0,math.sin(a)));L.append(([Vector((.047,.57,.80))+d*.080,Vector((.05,.655,.90))+d*.062,Vector((.05,.72,1.04))],.046))
    zotten(F,L,'zotte','pelvis',[HE],5);return F
def kraeuterkoenig():
    """Braumeister Morchel: freundlicher Pilz mit riesigem rotem Hut, Glimmaugen, langem Bart, Schürze und Kochlöffel"""
    F=Fein('kraeuterkoenig',.94);J=JB;rig(F,J);CR=(.74,.62,.44);RO=(.56,.055,.040);PF=(.15,.050,.17);LE=(.30,.145,.060);G=HGOLD;LI=(.30,.85,1.);M=lok(F,(0,-.03,1.735),1.40);r=random.Random(4)
    T=Ton((-.15,-.17,-.20),(.15,.15,.14),.0045);T.plus(ell((0,0,.0),(.100,.100,.105)),0).plus(ell((0,-.02,-.055),(.096,.090,.075)),.03).plus(ell((0,-.104,-.022),(.026,.026,.022)),.012).beide(lambda k:ell((k*.040,-.098,.022),(.020,.018,.024)),.008,True);F.add(M(T.netz(1)),'hautm','head',tint=CR,ang=75);F.add(M(join(*[tr(sph(.0175,1,.7,1.2,16,12),(k*.040,-.086,.022)) for k in(1,-1)])),'glut','head',tint=LI)
    F.add(M(tr(lathe([(0,.235),(.050,.226),(.110,.200),(.170,.145),(.212,.075),(.222,.030),(.205,.012),(.150,.030),(.090,.045),(0,.045)],40,n=44),(0,0,.052),(-7,0,0))),'platte_','head',tint=RO,ang=60);F.add(M(join(*[tr(box(.085,.006,.022,.002),(math.sin(a)*.150,-math.cos(a)*.150,.076),(0,-8,math.degrees(a)-90)) for a in np.linspace(0,math.tau,37)[:-1]])),'hautm','head',tint=(.86,.74,.54));A=[]
    for az,e,s in((-18,34,.040),(28,52,.030),(62,26,.036),(-62,50,.034),(-100,24,.040),(110,48,.038),(150,22,.034),(-150,44,.042),(180,70,.030),(8,76,.026),(-40,14,.024),(34,18,.024),(-128,10,.022),(84,6,.022)):
        a,t_=math.radians(az),e/90;pr=[(0,.235),(.050,.226),(.110,.200),(.170,.145),(.212,.075),(.222,.030)][::-1];q=t_*5;i=min(4,int(q));f=q-i;ra,z=L_(pr[i][0],pr[i+1][0],f),L_(pr[i][1],pr[i+1][1],f);tx,tz=pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1];n=Vector((math.sin(a)*tz,-math.cos(a)*tz,-tx)).normalized()
        b_=sph(s,1,1,.34,16,10);b_.transform(Matrix.Translation(Vector((0,0,.052)))@Matrix.Rotation(math.radians(-7),4,'X')@Matrix.Translation(Vector((math.sin(a)*ra,-math.cos(a)*ra,z)))@n.to_track_quat('Z','Y').to_matrix().to_4x4());A.append(b_)
    F.add(M(join(*A)),'hautm','head',tint=(.92,.86,.74),ang=70);L=[]
    for x,z0,l,b in((-.072,-.040,.13,.026),(.072,-.040,.13,.026),(-.050,-.052,.19,.030),(.050,-.052,.19,.030),(-.026,-.058,.24,.032),(.026,-.058,.24,.032),(0,-.060,.28,.034)): y=-.092+abs(x)*.5;L.append(([(x,y+.010,z0),(x*1.15,y-.022,z0-l*.25),(x*1.1,y-.034,z0-l*.55),(x*.8,y-.030,z0-l*.82),(x*.45,y-.040,z0-l)],b))
    for k in(1,-1): L.append(([(k*.004,-.108,-.046),(k*.034,-.118,-.050),(k*.066,-.100,-.060),(k*.094,-.082,-.050),(k*.112,-.072,-.026)],.022))
    bart_(F,M,L,[(.70,.66,.58),(.82,.78,.70),(.56,.52,.46)])
    K=rumpf2(1.0,1.14,1.28);F.add(K.netz(1),'tuch','chest',tint=PF,wf=rumpf_w,ang=75)
    def Sb(u,v): a=math.radians(L_(-62,62,u));z=L_(1.34,.62,v);q=1+.18*math.sin(min(1,v*1.25)*math.pi);return Vector((math.sin(a)*(.200*q+.045*v),-math.cos(a)*(.190*q+.055*v)-.030,z-.05*(1-abs(u-.5)*2)*v**4))
    def bw(c): t=max(0,min(1,(1.0-c.z)/.22))*.75;return {'chest':max(0,min(1,(c.z-1.12)/.2)),'pelvis':(1-t)*(1-max(0,min(1,(c.z-1.12)/.2))),'thigh.'+('L' if c.x>0 else 'R'):t} if c.z<1.32 else {'chest':1}
    setz(F,platte(Sb,24,24,.016,'ourl',.015,.013,Vector((0,0,1.))),'chest',LE,G,'ledern',wf=bw);guertel2(F,.262,.258,1.03,.0,.030,.020,(.12,.055,.030),'ledern',cy=-.018);rock2(F,[(66,120,1.,.0),(-120,-66,1.,.0),(126,234,1.,.0)],PF,G,.52,rx=.235,ry=.215,raus=.16);kragen2(F,.150,1.53,.044,.030,(.24,.085,.27),'tuch')
    for k in(1,-1):
        bein2(F,k,tint=(.085,.040,.085),J=J);stiefel2(F,k,LE,G,'ledern',J);arm2(F,k,tint=PF,r=(.104,.096,.086),J=J);e,w=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));D=achse(e,w);l=(e-w).length;q='L' if k>0 else 'R';S=um(lambda v:.100+.045*v,lambda v:.100+.045*v,-180,180,l*.60,.0,0.,D);setz(F,platte(S,32,8,.014,'u',.018,.014,e.lerp(w,.5),True),'farm.'+q,PF,G,'tuch');haende(F,k,J,CR,g=1.5)
        x=k*.232;c=Vector((x,-.115,.985));F.add(tr(lathe([(0,-.075),(.046,-.070),(.056,-.030),(.040,.015),(.020,.035),(.020,.060)],14,n=14),c),'glut','pelvis',tint=(.20,.95,.55) if k>0 else (.95,.25,.75));F.add(tr(lathe([(0,.056),(.026,.056),(.024,.092),(0,.094)],10),c),'ledern','pelvis',tint=(.42,.22,.09));F.add(tr(lathe([(.022,.030),(.032,.032),(.032,.050),(.022,.052)],12),c),'bronze','pelvis',tint=G)
    g=griff(F);gr='grip.R';S=Ton((-.16,-.12,.44),(.16,.12,.86),.0062);S.plus(ell((0,0,.66),(.112,.075,.140)),0).minus(ell((0,-.060,.67),(.092,.065,.118)),.008).plus(seil_([(0,0,.46),(0,0,.56)],[.026,.034]),.03);F.add(g(S.netz(1)),'ledern',gr,tint=(.50,.27,.10),ang=70);F.add(g(tube([(0,0,-.52),(.008,0,-.2),(-.006,0,.15),(0,0,.50)],[.024,.022,.022,.026],n=22,res=10)),'ledern',gr,tint=(.44,.23,.085));F.add(g(tr(sph(.086,1,.35,1.25,18,12),(0,-.022,.67))),'glut',gr,tint=LI);return F
def marwin():
    """Schmiedemeister Brokk: Arme wie Ambosse, Schweißermaske mit Glutschlitz, geflochtener Kupferbart, Lederschürze, Hammer"""
    F=Fein('marwin',.96);J=JF;rig(F,J);HA=(.52,.25,.14);ST=(.15,.165,.20);LE=(.20,.085,.038);ME=(.62,.30,.085);KU=(.60,.19,.035);LI=(1.,.36,.03);M=lok(F,(0,-.03,1.745),1.46);r=random.Random(6)
    T=Ton((-.15,-.16,-.20),(.15,.15,.15),.0045);T.plus(ell((0,.006,.008),(.096,.104,.108)),0).plus(ell((0,-.01,-.06),(.086,.082,.070)),.03);F.add(M(T.netz(1)),'hautm','head',tint=HA,ang=75);F.add(M(join(*[tr(sph(.030,.5,1,1.25,12,10),(k*.104,.010,-.005)) for k in(1,-1)])),'hautm','head',tint=HA)
    T=Ton((-.16,-.20,-.13),(.16,.16,.18),.0042);T.plus(ell((0,.000,.030),(.118,.124,.116)),0).minus(ell((0,.0,.020),(.104,.110,.104)),.002).plus(quader((0,-.096,.0),(.205,.070,.190),.030),.02).minus(quader((0,-.030,-.02),(.150,.120,.150),.02),.004).minus(quader((0,.10,-.10),(.5,.30,.18),0),.004).minus(quader((0,-.140,.028),(.130,.10,.040),.008),.003).minus(quader((0,0,-.19),(1,1,.20),0),.004);F.add(M(T.netz(1)),'platte_','head',tint=ST,ang=55);F.add(M(tr(box(.140,.014,.050,.004),(0,-.112,.028))),'glut','head',tint=LI)
    F.add(M(join(leiste([(-.074,-.134,.002),(-.074,-.134,.054),(.074,-.134,.054),(.074,-.134,.002)],[(0,-1,0)]*4,.011,.010,True),leiste([(0,-.128,.085),(0,-.100,.122),(0,-.04,.146),(0,.03,.146),(0,.09,.115)],[(0,-1,.3),(0,-.7,.7),(0,-.2,1),(0,.2,1),(0,.8,.6)],.016,.010),*[tr(lathe([(0,.016),(.020,.016),(.026,.008),(.028,0),(0,0)],14),(k*.116,-.020,.018),(0,90*k,0)) for k in(1,-1)],*[tr(sph(.009,1,.7,1,10,7),(k*.085,-.131,z)) for k in(1,-1) for z in(-.060,.078)])),'bronze','head',tint=ME,ang=36);L=[]
    for x,z0,l,b in((-.070,-.060,.10,.028),(.070,-.060,.10,.028),(-.040,-.078,.13,.030),(.040,-.078,.13,.030),(0,-.082,.15,.032)): y=-.088+abs(x)*.45;L.append(([(x,y+.010,z0),(x*1.1,y-.018,z0-l*.25),(x*1.0,y-.026,z0-l*.55),(x*.7,y-.022,z0-l*.82),(x*.35,y-.012,z0-l)],b))
    for k in(1,-1): L+=[([(k*.030,-.100,-.10-.045*i),(k*.050,-.122,-.120-.045*i),(k*.034,-.126,-.150-.045*i),(k*.018,-.110,-.168-.045*i)],.026) for i in range(4)]
    bart_(F,M,L,[KU,(.72,.27,.055),(.44,.12,.022)],wf=lambda c:{'head':.5,'jaw':.5} if c.z>1.56 else {'chest':.7,'head':.3});F.add(M(join(*[tr(lathe([(.016,-.014),(.028,-.014),(.028,.014),(.016,.014)],12),(k*.026,-.108,-.300)) for k in(1,-1)])),'bronze','chest',tint=ME)
    K=rumpf2(1.14,1.10,1.10);F.add(K.netz(1),'hautm','chest',tint=HA,wf=rumpf_w,ang=75)
    def Sb(u,v): a=math.radians(L_(-60,60,u));z=L_(1.42,.58,v);w=.78+.22*min(1,v*3.2);return Vector((math.sin(a)*(.235*w+.040*v),-math.cos(a)*(.196+.055*v)-.018-.030*math.sin(min(1,v*1.6)*math.pi),z-.04*(1-abs(u-.5)*2)*v**4))
    def bw(c): t=max(0,min(1,(1.0-c.z)/.22))*.75;h=max(0,min(1,(c.z-1.12)/.2));return {'chest':h,'pelvis':(1-t)*(1-h),'thigh.'+('L' if c.x>0 else 'R'):t}
    setz(F,platte(Sb,24,26,.018,'ourl',.018,.015,Vector((0,0,1.))),'chest',LE,ME,'ledern',wf=bw)
    for k in(1,-1): F.add(leiste([(k*.125,-.205,1.405),(k*.150,-.120,1.53),(k*.140,.02,1.585),(k*.05,.17,1.45),(k*-.10,.185,1.22)],[(0,-1,.1),(0,-.5,.9),(0,0,1),(0,1,.3),(0,1,0)],.028,.016),'ledern','chest',tint=(.12,.050,.024),ang=40)
    guertel2(F,.250,.218,1.03,.0,.040,.026,(.12,.050,.024),'ledern',cy=-.016);F.add(tr(box(.125,.030,.105,.014,2),(0,-.286,1.03)),'bronze','pelvis',tint=ME,ang=40);F.add(tr(sph(.026,1,.6,1,14,10),(0,-.306,1.03)),'glut','pelvis',tint=LI);rock2(F,[(70,125,1.,.0),(-125,-70,1.,.0),(130,230,1.,.0)],(.095,.080,.085),ME,.30,rx=.225,ry=.195,raus=.10)
    F.add(tr(join(box(.035,.035,.20,.006),tr(box(.035,.10,.045,.008),(0,0,.10))),(-.262,-.06,.93),(0,0,15)),'platte_','pelvis',tint=ST);F.add(tr(box(.10,.10,.13,.022,3),(.262,-.06,.95),(0,0,-20)),'ledern','pelvis',tint=(.32,.15,.06),ang=60)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.085,.080,.095),J=J);schiene(F,k,ST,ME,J=J);stiefel2(F,k,LE,ME,'ledern',J,1.05);arm2(F,k,'hautm',HA,r=(.126,.112,.090),J=J,muskel=1.);e,w=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));armschiene(F,k,LE,ME,'ledern',J,.140,.104,.02);faust2(F,k,(.13,.060,.030),'ledern',1.75,J)
    schulter2(F,1,ST,ME,J=J,r=(.185,.190,.180),kipp=22);schulter2(F,1,ST,ME,J=J,r=(.135,.150,.130),kipp=6,sp=.03,b=.018,d=.015,hoch=.085);s,e=[paar(J[x],-1) for x in('sh','el')];ring2(F,s,e,.55,.142,'uarm.R',.024,.016,ME)
    g=griff(F);gr='grip.R';F.add(g(tube([(0,0,-.34),(0,0,0),(0,0,.52)],[.026,.024,.028],n=16,res=10)),'ledern',gr,tint=(.30,.14,.055));F.add(g(tr(join(box(.40,.19,.20,.030,3)),(0,0,.58))),'platte_',gr,tint=ST,ang=30);F.add(g(tr(join(*[tr(box(.045,.215,.225,.016,2),(x*.155,0,0)) for x in(-1,1)],tr(box(.075,.215,.225,.016,2))),(0,0,.58))),'bronze',gr,tint=ME,ang=36);F.add(g(join(*[raute((x*.078,-.100,.58),(0,-1,0),.050,.090,.014)[0] for x in(-1,1)],*[raute((x*.078,.100,.58),(0,1,0),.050,.090,.014)[0] for x in(-1,1)])),'glut',gr,tint=LI,ang=25);F.add(g(tr(sph(.040,1,1,.9,12,8),(0,0,-.36))),'bronze',gr,tint=ME);return F
def allan():
    """Jägerin Ylva: heller Hirschschädel als Maske, Geweih, tiefe Kapuze, Fellkragen, langer Umhang, Runenspeer"""
    F=Fein('allan',1.02);J=JN;rig(F,J);KN=(.80,.74,.62);KP=(.050,.105,.19);RS=(.46,.13,.045);LE=(.16,.075,.040);G=(.50,.30,.13);FE=(.34,.32,.33);LI=(.25,.85,1.);M=lok(F,(0,-.03,1.755),1.40);r=random.Random(8)
    T=Ton((-.16,-.18,-.22),(.16,.20,.18),.0048);T.plus(ell((0,.016,.020),(.120,.126,.126)),0).plus(seil_([(0,.10,.10),(0,.155,.06),(0,.175,.0)],[.060,.040,.012]),.04).plus(seil_([(0,.03,-.05),(0,.03,-.17)],[.112,.118]),.05).minus(ell((0,-.110,-.030),(.082,.100,.125)),.012);F.add(M(T.netz(1)),'tuch','head',tint=KP,ang=75);F.add(M(sph(.088,1,.9,1.1,18,12)),'tuch','head',tint=(.010,.012,.018))
    T=Ton((-.13,-.26,-.19),(.13,.04,.14),.0036);T.plus(ell((0,-.070,.030),(.078,.050,.060)),0).plus(seil_([(0,-.085,.030),(0,-.118,-.040),(0,-.140,-.105),(0,-.146,-.135)],[.058,.042,.031,.022]),.03).beide(lambda k:ell((k*.050,-.088,.004),(.028,.026,.020)),.015).beide(lambda k:ell((k*.042,-.122,.022),(.0235,.030,.0195),(0,0,k*-20)),.006,True).beide(lambda k:ell((k*.011,-.172,-.118),(.0075,.022,.018)),.004,True).minus(ell((0,-.045,-.03),(.060,.045,.10)),.01);F.add(M(T.netz(1)),'hautm','head',tint=KN,ang=70);F.add(M(join(*[tr(sph(.0125,1.1,.7,1,14,10),(k*.040,-.100,.022)) for k in(1,-1)])),'glut','head',tint=LI);A=[]
    for k in(1,-1):
        A.append(tube([(k*.048,-.050,.080),(k*.095,-.030,.140),(k*.165,.000,.200),(k*.190,-.030,.290),(k*.150,-.060,.365)],[.019,.018,.016,.012,.002],n=26,res=9));A+=[tube([p,q,s_],[w,w*.8,.002],n=9,res=7) for p,q,s_,w in(((k*.090,-.032,.135),(k*.092,-.085,.175),(k*.075,-.115,.215),.014),((k*.160,-.002,.195),(k*.215,.005,.225),(k*.262,-.010,.285),.013),((k*.188,-.020,.265),(k*.225,-.045,.300),(k*.240,-.060,.350),.010))]
    F.add(M(join(*A)),'horn','head',tint=(.46,.32,.19),ang=70);F.add(M(raute((0,-.116,.066),(0,-1,.35),.034,.050,.014)[0]),'glut','head',tint=LI,ang=25)
    K=rumpf2(.88,.94,.90);F.add(K.netz(1),'tuch','chest',tint=(.040,.055,.085),wf=rumpf_w,ang=75);T,BV=brust(F,.88,.94,.90,tint=LE,m='ledern',dick=.014,unten=1.03)
    P=[];N_=[]
    for t in np.linspace(0,1,12):
        p,n=aufprall(BV,(L_(-.15,.14,t),-1,L_(1.44,1.07,t)),(0,1,0))
        if p: P.append(p);N_.append(n if n.y<0 else -n)
    F.add(leiste(P,N_,.024,.016),'ledern','chest',tint=(.30,.14,.055),wf=rumpf_w,ang=40);scheibe(F,-.0,-.190,1.265,.050,G,0,LI);guertel2(F,.194,.162,1.035,.05,.034,.022,RS,'ledern');F.add(raute((0,-.196,.99),(0,-1,0),.060,.085,.024)[0],'glut','pelvis',tint=LI,ang=25);schurz(F,[(12,64,1.,.0),(-64,-12,1.,.0),(72,140,.9,.0),(-140,-72,.9,.0)],LE,G,'ledern',.190,.160,l=.30);rock2(F,[(-13,13,1.,.0),(146,214,1.,.0)],RS,G,.44,rx=.188,ry=.160,raus=.12)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=(.055,.060,.080),J=J,r=(.104,.080,.084,.062));schiene(F,k,LE,G,'ledern',J,.098);knie(F,k,LE,G,'ledern',J,.16,.21,.045);stiefel2(F,k,LE,G,'ledern',J);arm2(F,k,tint=(.055,.075,.12),r=(.086,.076,.060),J=J);armschiene(F,k,LE,G,'ledern',J,.100,.076,.04);faust2(F,k,(.10,.050,.030),'ledern',1.42,J)
    prof=[(1.500,.200,.170,.03),(1.440,.290,.210,.02),(1.33,.335,.235,.03),(1.10,.365,.270,.045),(.80,.400,.310,.06),(.48,.445,.360,.07),(.20,.500,.410,.08)];umhang2(F,prof,lambda t:70+14*t,lambda t:290-14*t,KP,G,am=.060,fal=(6,.5),wf=mantel_w(1.45,.2),b=.020,d=.014);L=[]
    for lage,(rx,ry,z,l,b) in enumerate(((.240,.200,1.500,.17,.060),(.185,.160,1.560,.13,.052))):
        n_=14-lage*2
        for i in range(n_): a=math.radians(26+14*lage+i*((308-28*lage)/(n_-1)));d=Vector((math.sin(a),-math.cos(a),0));p=Vector((d.x*rx,.02+d.y*ry,z-.040*max(0,math.cos(a))));L.append(([p-d*.05+Vector((0,0,.012)),p+Vector((0,0,.022)),p+d*l*.50+Vector((0,0,-.020)),p+d*l*.74+Vector((0,0,-l*.50)),p+d*l*.72+Vector((0,0,-l*.90))],b))
    zotten(F,L,'zotte','chest',[FE,(.44,.42,.42),(.24,.225,.24)],3)
    g=griff(F);gr='grip.R';F.add(g(tube([(0,0,-.80),(.008,0,-.3),(-.006,0,.2),(0,0,.62)],[.018,.021,.020,.022],n=24,res=9)),'ledern',gr,tint=(.24,.12,.05));F.add(g(prism([(-.030,.60),(-.075,.72),(-.045,.90),(0,1.08),(.045,.90),(.075,.72),(.030,.60)],.036,.012,2)),'hautm',gr,tint=KN,ang=28);F.add(g(join(*[lathe([(.020,z-.016),(.034,z-.012),(.034,z+.012),(.020,z+.016)],10) for z in(.60,.55,-.12,.12)])),'bronze',gr,tint=G,ang=34);F.add(g(raute((0,-.020,.76),(0,-1,0),.050,.130,.014)[0]),'glut',gr,tint=LI,ang=25);zotten(F,[([g_ for g_ in (Vector(paar(J['ha'],-1))+Vector((x*.02,-.56,0)),Vector(paar(J['ha'],-1))+Vector((x*.05,-.56,-.06)),Vector(paar(J['ha'],-1))+Vector((x*.07,-.55,-.13)),Vector(paar(J['ha'],-1))+Vector((x*.06,-.55,-.20)))],.020) for x in(-1,0,1)],'zotte',gr,[RS,(.60,.20,.06)],2);return F
ALLE=dict(koenig=koenig,don=don,kraeuterkoenig=kraeuterkoenig,marwin=marwin,allan=allan)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in ALLE] or ALLE: reset();fertig(ALLE[n](),34000,1536,16)
