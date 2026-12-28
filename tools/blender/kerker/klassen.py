# Die vier Klassen: Magier, Assassine, Kämpfer, Tank. Alle ohne offenes Gesicht (Helm, Maske, Hut), klare Umrisse, je ein Leuchtakzent.
# Aufruf: python3 klassen.py <name> [nur|ohne]
from helden import *
JT=dict(JW,sh=(.375,.01,1.48),el=(.520,.045,1.15),wr=(.620,-.03,.87),ha=(.650,-.06,.755),hip=(.155,0,.92),knee=(.215,-.03,.52),ank=(.255,.02,.13),toe=(.275,-.16,.04))
def zug(BV,P,b,d,von=-1,zu=False,n=1):
    """Leiste durch die Punkte (x,z), von vorne (oder hinten) auf eine Oberfläche gelegt"""
    L=[];N_=[]
    if zu: P=list(P)+[P[0]]
    for (x0,z0),(x1,z1) in zip(P[:-1],P[1:]):
        for t in np.linspace(0,1,n+1)[:-1]:
            p,m=aufprall(BV,(L_(x0,x1,t),von,L_(z0,z1,t)),(0,-von,0))
            if p: L.append(p);N_.append(m if m.y*von>0 else -m)
    if not zu:
        p,m=aufprall(BV,(P[-1][0],von,P[-1][1]),(0,-von,0))
        if p: L.append(p);N_.append(m if m.y*von>0 else -m)
    return leiste(L,N_,b,d,zu)
def augen(F,x,y,z,b,h,licht,kipp=12,bone='head'):
    F.add(join(*[tr(sph(b,1,.35,h/b,14,10),(k*x,y,z),(0,k*kipp,k*8)) for k in(1,-1)]),'glut',bone,tint=licht,ang=80)
def tank():
    """Granitwächter: Steinplatten mit dicken Bronzekanten, T-Visier, Turmschild und Streitkolben, grünes Licht"""
    F=Fein('tank',1.0);J=JT;rig(F,J);ST=(.105,.100,.104);DU=(.050,.048,.052);G=BRONZE;LI=(.16,1.,.05);b=1.28
    K=rumpf2(b,1.18,1.12);F.add(K.netz(1),'tuch','chest',tint=(.022,.022,.026),wf=rumpf_w,ang=75);T,BV=brust(F,b,1.18,1.12,tint=ST,dick=.012,hals=.145);kragen2(F,.168,1.570,.040,.032,G,dip=.0)
    p,n=aufprall(BV,(0,-1,1.365),(0,1,0));emblem(F,p+Vector((0,-.004,0)),.100,LI,G)
    # Helm
    H=Ton((-.20,-.23,1.56),(.20,.22,2.06),.0045);H.plus(seil_([(0,0,1.655),(0,-.004,1.80)],[.142,.146]),0).plus(ell((0,-.002,1.835),(.146,.156,.150)),.02).drauf(lambda P:-.012*np.exp(-(P[...,0]/.016)**2)*(P[...,1]<0));H.minus(quader((0,0,1.50),(1,1,.24),0),.004)
    H.minus(quader((0,-.17,1.690),(.022,.20,.175),.004),.004);H.beide(lambda k:quader((k*.058,-.17,1.798),(.082,.20,.030),.006,(0,k*-12,0)),.004,True);h=H.netz(1);HV=flaeche(h);F.add(h,'platte_','head',tint=ST,ang=60)
    F.add(tr(sph(.128,1,1.02,1.25,24,16),(0,.004,1.765)),'glut','head',tint=(.035,.30,.012),ang=80)
    V=[(.020,1.605),(.020,1.752),(.040,1.772),(.100,1.786),(.106,1.842),(.050,1.834),(0,1.862)];O=V+[(-x,z) for x,z in V[-2::-1]];F.add(zug(HV,O,.0135,.017,n=4),'bronze','head',tint=G,ang=34)
    F.add(leiste([(0,-math.cos(a)*.158,1.836+math.sin(a)*.154) for a in np.linspace(.42,2.6,16)],[(0,-math.cos(a),math.sin(a)) for a in np.linspace(.42,2.6,16)],.020,.024),'bronze','head',tint=G,ang=34);A,B=raute((0,-.160,1.900),(0,-1,.38),.062,.090,.024,rand=.012);F.add(A,'glut','head',tint=LI,ang=25);F.add(B,'bronze','head',tint=G,ang=34)
    W=np.linspace(-math.pi,math.pi,33)[:-1];F.add(leiste([(math.sin(a)*.143,-math.cos(a)*.145,1.640) for a in W if abs(a)>.22],[(math.sin(a),-math.cos(a),0) for a in W if abs(a)>.22],.017,.015),'bronze','head',tint=G,ang=34)
    guertel2(F,.250,.205,1.045,.080,.040,.030,G);schurz(F,[(10,62,1.,.016),(-62,-10,1.,.016),(58,122,.82,.004),(-122,-58,.82,.004),(130,230,1.,.004)],ST,G,rx=.240,ry=.195,l=.34,b=.020,raus=.125)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=DU,J=J,r=(.140,.108,.114,.080),m='platte_');schiene(F,k,ST,G,J=J,r=.126);knie(F,k,ST,G,J=J,b=.250,h=.320,t=.070);stiefel2(F,k,ST,G,J=J,g=1.22);arm2(F,k,'platte_',DU,(.108,.094,.080),J);s,e,w=[paar(J[x],k) for x in('sh','el','wr')];ring2(F,s,e,.80,.122,'uarm.'+q,.020,.015,tint=G);armschiene(F,k,ST,G,J=J,r0=.136,r1=.106,sp=.06,b=.020);faust2(F,k,ST,g=1.85,J=J);S,c=schulter2(F,k,ST,G,J=J,r=(.215,.220,.205),kipp=20,sp=.06,b=.028,d=.024,grat=.05)
    # Streitkolben
    g=griff(F);gr='grip.R';F.add(g(lathe([(0,-.22),(.030,-.22),(.032,.1),(.036,.42)],14,n=12)),'ledern',gr,tint=(.10,.05,.028));F.add(g(join(*[lathe([(.028,z-.026),(.050,z-.016),(.050,z+.016),(.028,z+.026)],16) for z in(-.20,.12,.40)],lathe([(0,.90),(.030,.87),(.056,.82),(.040,.79)],12))),'bronze',gr,tint=G,ang=34);F.add(g(lathe([(.040,.42),(.095,.47),(.105,.61),(.095,.75),(.045,.81)],8)),'platte_',gr,tint=ST,ang=30)
    F.add(g(join(*[(lambda m:(m.transform(Matrix.Rotation(i/6*math.tau,4,'Z')),m)[1])(tr(prism([(-.07,.46),(.05,.49),(.095,.61),(.05,.73),(-.07,.76)],.030,.006,2),(.105,0,0))) for i in range(6)])),'bronze',gr,tint=G,ang=30);F.add(g(join(*[(lambda m:(m.transform(Matrix.Rotation((i+.5)/6*math.tau,4,'Z')),m)[1])(tr(sph(.026,.7,1,1.6,10,8),(.100,0,.61))) for i in range(6)])),'glut',gr,tint=LI,ang=60)
    # Turmschild an der linken Hand
    x0,y0,z0=J['ha'];cz=.84
    def SS(u,v): x=(u*2-1);w=.335*(1-.10*v)*(1 if v<.72 else 1-((v-.72)/.28)**2*.62);z=.62-1.22*v+.050*(1-abs(x))*(1-v)**3-.05*(1-abs(x))*v**4;return Vector((x0+.02+x*w,y0-.200+.105*x*x-.020*(1-abs(x)),cz+z))
    setz(F,platte(SS,26,36,.030,'ourl',.036,.026,Vector((x0,y0+.6,cz))),'grip.L',ST,G,ang=40)
    F.add(leiste([SS(.5,v)+Vector((0,-.004,0)) for v in np.linspace(.04,.97,20)],[(0,-1,0)]*20,.024,.022),'bronze','grip.L',tint=G,ang=34);F.add(leiste([SS(u,.40)+Vector((0,-.004,0)) for u in np.linspace(.04,.96,20)],[(0,-1,0)]*20,.024,.020),'bronze','grip.L',tint=G,ang=34)
    F.add(tr(lathe([(0,.055),(.10,.045),(.165,.018),(.170,-.02)],28),SS(.5,.40),(90,0,0)),'platte_','grip.L',tint=DU,ang=40);emblem(F,SS(.5,.40)+Vector((0,-.050,0)),.105,LI,G,n=(0,-1,0),bone='grip.L')
    F.add(tube([(x0,y0-.17,cz+.12),(x0,y0-.02,cz+.05),(x0,y0,cz-.09),(x0,y0-.02,cz-.2),(x0,y0-.17,cz-.26)],.022,n=16,res=8),'ledern','grip.L',tint=(.09,.045,.026));return F
def kaempfer():
    """Glutlöwe: roter Gladiator, geschlossener Helm mit hohem Federkamm, eine riesige Löwenschulter, nackter Schwertarm, Großschwert mit Glutrinne"""
    F=Fein('kaempfer',1.0);J=dict(JW,sh=(.320,.01,1.48),el=(.450,.045,1.15),wr=(.535,-.03,.86),ha=(.560,-.06,.75));rig(F,J);RO=(.36,.022,.016);DR=(.115,.012,.012);G=HGOLD;HA=(.50,.255,.150);LE=(.13,.055,.028);LI=(1.,.26,.02);ST=(.20,.175,.165)
    K=rumpf2(1.10,1.05,.96);F.add(K.netz(1),'ledern','chest',tint=(.055,.026,.018),wf=rumpf_w,ang=75);T,BV=brust(F,1.10,1.05,.96,tint=RO,hals=.125,unten=1.13);kragen2(F,.142,1.555,.034,.028,G,dip=.02)
    F.add(zug(BV,[(-.225,1.42),(-.12,1.27),(0,1.20),(.12,1.27),(.225,1.42)],.018,.016,n=4),'bronze','chest',tint=G,wf=rumpf_w,ang=34);p,n=aufprall(BV,(0,-1,1.355),(0,1,0));A,B=raute(p+Vector((0,-.008,0)),(0,-1,.06),.100,.130,.034,rand=.016);F.add(A,'glut','chest',tint=LI,ang=25);F.add(B,'bronze','chest',tint=G,ang=34)
    H=Ton((-.19,-.24,1.54),(.19,.24,2.02),.0045);H.plus(seil_([(0,.004,1.690),(0,0,1.80)],[.118,.128]),0).plus(ell((0,.006,1.825),(.130,.148,.128)),.02).plus(seil_([(0,.10,1.70),(0,.150,1.625)],[.080,.060]),.05)
    H.beide(lambda k:seil_([(k*.082,-.062,1.740),(k*.062,-.092,1.640),(k*.038,-.105,1.590)],[.058,.050,.024]),.03);H.drauf(lambda P:-.010*np.exp(-(P[...,0]/.013)**2)*(P[...,1]<0)*(P[...,2]>1.74));H.minus(quader((0,-.13,1.640),(.030,.22,.200),.004),.004);H.beide(lambda k:quader((k*.056,-.16,1.775),(.076,.22,.034),.008,(0,k*-14,0)),.004,True);h=H.netz(1);HV=flaeche(h);F.add(h,'platte_','head',tint=RO,ang=60)
    F.add(tr(sph(.112,1,1.05,1.3,24,16),(0,.006,1.745)),'tuch','head',tint=(.008,.006,.006),ang=80);augen(F,.050,-.112,1.770,.024,.011,LI,-14)
    V=[(.019,1.600),(.019,1.742),(.030,1.752),(.086,1.766),(.092,1.802),(.040,1.794),(0,1.782)];F.add(zug(HV,V+[(-x,z) for x,z in V[-2::-1]],.0115,.015,n=4),'bronze','head',tint=G,ang=34)
    W=np.linspace(.35,2.75,18);F.add(leiste([(0,.006-math.cos(a)*.150,1.826+math.sin(a)*.130) for a in W],[(0,-math.cos(a),math.sin(a)) for a in W],.022,.030),'bronze','head',tint=G,ang=34)
    zotten(F,[([(0,.006-math.cos(a)*r_,1.828+math.sin(a)*r_*.88) for r_ in(.150,.225,.285)]+[(s*.012,.006-math.cos(a-.10)*.315+.05,1.828+math.sin(a-.10)*.300)],.036) for s,a in zip([1,-1]*8,np.linspace(.80,2.95,13))],'zotte','head',[(.46,.030,.018),(.62,.075,.020),(.30,.016,.014)],4)
    guertel2(F,.220,.178,1.05,.06,.040,.028,G);A,B=raute((0,-.222,1.015),(0,-1,0),.080,.105,.030,rand=.014);F.add(A,'glut','pelvis',tint=LI,ang=25);F.add(B,'bronze','pelvis',tint=G,ang=34)
    schurz(F,[(a,a+27,1.+.12*(abs(a+13)<30),.006*(i%2)) for i,a in enumerate(range(-117,117,29))],LE,G,'ledern',l=.30,b=.012,rx=.205,ry=.165);schurz(F,[(-13,13,1.35,.018),(120,240,1.5,.0)],DR,G,'tuch',l=.36,sp=.05)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,'hautm' if 0 else 'tuch',(.050,.020,.018),J=J);schiene(F,k,RO,G,J=J);knie(F,k,RO,G,J=J);stiefel2(F,k,LE,G,'ledern',J=J);s,e,w=[paar(J[x],k) for x in('sh','el','wr')]
        if k<0:   # Schwertarm nackt mit Riemen
            arm2(F,k,'hautm',HA,(.106,.092,.074),J,1.5);ring2(F,s,e,.42,.118,'uarm.'+q,.026,.012,LE,'ledern');ring2(F,s,e,.62,.114,'uarm.'+q,.014,.012,G);schulter2(F,k,LE,G,'ledern',J=J,r=(.135,.145,.130),kipp=26,sp=.03,b=.018,d=.015)
        else:
            arm2(F,k,'ledern',(.060,.028,.020),J=J);S,c=schulter2(F,k,RO,G,J=J,r=(.205,.210,.195),kipp=20,sp=.06,b=.028,d=.022);S2,c2=schulter2(F,k,DR,G,J=J,r=(.170,.178,.160),kipp=6,sp=.03,b=.020,d=.018,hoch=.085,th=(18,78));ring2(F,s,e,.80,.108,'uarm.'+q,tint=G)
            for a in(-34,0,34): v=Vector((math.cos(math.radians(a))*.75,math.sin(math.radians(a)),.62)).normalized();o=Vector(s)+Vector((.03,0,.03));F.add(tube([o+v*.185,o+v*.250+Vector((0,0,.012)),o+v*.315+Vector((0,0,.045))],[.034,.024,.002],n=10,res=10),'bronze','uarm.'+q,tint=G,ang=60)
        armschiene(F,k,RO,G,J=J,r0=.118,r1=.090);faust2(F,k,LE,'ledern',1.60,J)
    prof=[(1.500,.200,.170,.03),(1.42,.270,.215,.03),(1.15,.300,.245,.045),(.85,.340,.285,.06),(.62,.390,.330,.08)];umhang2(F,prof,lambda t:112+10*t,lambda t:262-10*t,RO,G,am=.05,fal=(4,.5),wf=mantel_w(1.45,.0),b=.020)
    g=griff(F);gr='grip.R';F.add(g(lathe([(0,-.24),(.024,-.24),(.030,-.05),(.026,.14)],14,n=14)),'ledern',gr,tint=(.09,.035,.022));F.add(g(join(tr(lathe([(0,-.05),(.045,-.02),(.050,.015),(.026,.045)],10),(0,0,-.27)),leiste([(-.235,0,.235),(-.150,0,.165),(0,0,.145),(.150,0,.165),(.235,0,.235)],[(0,-1,0)]*5,.034,.040,prof=((-1,-1),(-1,.45),(-.58,1),(.58,1),(1,.45),(1,-1))))),'bronze',gr,tint=G,ang=34)
    O=[(-.082,.17),(-.092,.40),(-.080,.95),(-.092,1.12),(0,1.36),(.092,1.12),(.080,.95),(.092,.40),(.082,.17)];F.add(g(prism(O,.046,.014,2)),'platte_',gr,tint=ST,ang=30)
    for y in(-1,1): F.add(g(leiste([(0,y*.022,z) for z in np.linspace(.24,1.10,12)],[(0,y,0)]*12,.018,.008)),'glut',gr,tint=LI,ang=34)
    F.add(g(join(*[raute((0,y*.040,.165),(0,y,0),.075,.090,.026)[0] for y in(-1,1)])),'glut',gr,tint=LI,ang=25);return F
def assassine():
    """Nachtfalke: tiefe Kapuze, glatte Maske mit schmalen Leuchtaugen, geteilter Schal, zwei gebogene Klingen, Violett und Silber"""
    F=Fein('assassine',.98);J=dict(JN,sh=(.235,.01,1.45),el=(.340,.045,1.16),wr=(.410,-.03,.90),ha=(.430,-.06,.795));rig(F,J);VI=(.050,.022,.105);DU=(.020,.016,.034);LE=(.045,.034,.060);SI=(.40,.37,.46);LI=(1.,.06,.62);SC=(.27,.022,.20)
    K=rumpf2(.82,.90,.84);F.add(K.netz(1),'tuch','chest',tint=DU,wf=rumpf_w,ang=75);T,BV=brust(F,.82,.90,.84,tint=VI,m='ledern',dick=.012,unten=1.10)
    F.add(zug(BV,[(-.17,1.43),(0,1.16),(.17,1.43)],.014,.013,n=8),'bronze','chest',tint=SI,wf=rumpf_w,ang=34);F.add(zug(BV,[(-.125,1.255),(0,1.105),(.125,1.255)],.011,.012,n=6),'bronze','chest',tint=SI,wf=rumpf_w,ang=34);p,n=aufprall(BV,(0,-1,1.315),(0,1,0));A,B=raute(p+Vector((0,-.006,0)),(0,-1,.05),.062,.105,.028,rand=.011);F.add(A,'glut','chest',tint=LI,ang=25);F.add(B,'bronze','chest',tint=SI,ang=34)
    # Kopf: Maske in der Kapuze
    c=Vector((0,-.012,1.745));H=Ton((-.16,-.20,1.58),(.16,.14,1.92),.0042);H.plus(ell(c+Vector((0,0,.02)),(.098,.112,.118)),0).plus(seil_([c+Vector((0,-.070,-.045)),c+Vector((0,-.096,-.098))],[.056,.026]),.05).drauf(lambda P:-.012*np.exp(-(P[...,0]/.010)**2)*(P[...,1]<-.05));H.beide(lambda k:ell(c+Vector((k*.046,-.118,.028)),(.036,.024,.013),(0,k*-16,0)),.006,True);h=H.netz(1);HV=flaeche(h);F.add(h,'platte_','head',tint=(.30,.28,.36),ang=70)
    augen(F,.045,-.112,1.772,.030,.0095,LI,-16);F.add(zug(HV,[(-.074,1.700),(-.030,1.672),(0,1.655),(.030,1.672),(.074,1.700)],.006,.007,n=4),'bronze','head',tint=SI,ang=34)
    U=Ton((-.24,-.27,1.52),(.24,.28,2.04),.0060);U.plus(ell((0,.018,1.790),(.158,.172,.172)),0).plus(seil_([(0,.10,1.88),(0,.175,1.845),(0,.225,1.760)],[.105,.066,.020]),.06).plus(seil_([(0,.02,1.66),(0,.03,1.58)],[.150,.165]),.05)
    U.minus(ell((0,-.030,1.765),(.128,.150,.146)),.012).minus(ell((0,-.170,1.755),(.108,.135,.140)),.016).minus(quader((0,0,1.44),(1,1,.24),0),.006);u=U.netz(1);F.add(u,'tuch','head',tint=VI,wf=lambda c_:{'head':min(1,max(0,(c_.z-1.56)/.12)),'chest':1-min(1,max(0,(c_.z-1.56)/.12))},ang=75)
    W=np.linspace(-2.80,2.80,29);UV=[];N_=[]
    for a in W:
        d=Vector((math.sin(a),0,math.cos(a)));o=Vector((0,-.110,1.760));r_=.124+.026*max(0,math.cos(a))**2;UV.append(o+Vector((d.x*r_,-.050*max(0,math.cos(a))-.012+.05*max(0,-math.cos(a)),d.z*r_*1.12)));N_.append(d+Vector((0,-1.1,0)))
    F.add(leiste(UV,N_,.0190,.016),'bronze','head',tint=SI,ang=34)
    # Schal um den Hals, zwei lange Enden
    T=Ton((-.26,-.28,1.40),(.26,.26,1.68),.008);T.plus(seil_([(0,-.150,1.510),(.130,-.10,1.530),(.160,.03,1.55),(0,.13,1.57),(-.160,.03,1.55),(-.130,-.10,1.530),(0,-.150,1.510)],[.052]*7),0);F.add(T.netz(1),'tuch','chest',tint=SC,ang=75)
    for s in(-1,1):
        def Sb(u,v,s=s): x=s*(.085+.13*v**1.2)+(u-.5)*.150*(1+.25*v);return Vector((x,.165+.16*v+.030*math.sin(v*7+s)*v,1.545-.86*v-(.07 if .3<u<.7 else 0)*v**6))
        setz(F,platte(Sb,8,26,.012,'url',.010,.009,Vector((0,-1,1.2))),'cape1',SC,(.46,.06,.42),'tuch','tuch',wf=mantel_w(1.45,.0))
    guertel2(F,.178,.148,1.045,.045,.030,.022,SI);guertel2(F,.190,.158,.985,.02,.020,.016,LE,'ledern');rock2(F,[(24,70,1.15,.0),(-70,-24,1.15,.0),(78,150,1.6,.0),(-150,-78,1.6,.0)],VI,SI,.30,rx=.182,ry=.150,raus=.10,sp=.09,b=.011)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=DU,J=J,r=(.096,.076,.080,.058));schiene(F,k,LE,SI,'ledern',J,.094);knie(F,k,VI,SI,'ledern',J,.145,.215,.045);stiefel2(F,k,LE,SI,'ledern',J,.92);arm2(F,k,tint=DU,r=(.074,.064,.052),J=J);s,e,w=[paar(J[x],k) for x in('sh','el','wr')];armschiene(F,k,VI,SI,'ledern',J,.094,.068,.07,.013);ring2(F,s,e,.70,.084,'uarm.'+q,.012,.010,SI);faust2(F,k,LE,'ledern',1.28,J)
        for i,(r_,ho,ki) in enumerate(((.122,.0,34),(.102,.040,20))): schulter2(F,k,VI if i==0 else LE,SI,'ledern',J,(r_*1.02,r_*1.05,r_*.95),ki,.050,.014,.012,hoch=ho)
        F.add(tube([Vector(e)+Vector((k*.045,.060,.0)),Vector(e)+Vector((k*.075,.130,.035)),Vector(e)+Vector((k*.080,.190,.100))],[(.026,.016),(.020,.012),(.002,.002)],n=10,res=8),'bronze','farm.'+q,tint=SI,ang=50)
    for k in(-1,1):
        g=griff(F,k);R_=(90,0,0) if k<0 else (-78,0,0);gr='grip.'+('R' if k<0 else 'L')
        O=[(-.030,.09),(-.052,.20),(-.048,.34),(-.010,.48),(.075,.62),(.036,.47),(.024,.34),(.026,.20),(.030,.09)];F.add(g(prism(O,.026,.009,2),R_),'platte_',gr,tint=(.34,.32,.42),ang=30);F.add(g(leiste([(-.032,0,.10),(-.054,0,.20),(-.050,0,.34),(-.012,0,.48),(.073,0,.62)],[(-1,0,0),(-1,0,0),(-1,0,.2),(-1,0,.6),(-1,0,.8)],.008,.009),R_),'glut',gr,tint=LI,ang=34)
        F.add(g(join(tube([(-.090,0,.125),(-.045,0,.085),(0,0,.078),(.045,0,.085),(.080,0,.045)],[(.006,.010),(.016,.018),(.024,.022),(.016,.018),(.006,.010)],n=15,res=8),tr(sph(.028,1,1,.9,12,8),(0,0,-.095))),R_),'bronze',gr,tint=SI,ang=40);F.add(g(lathe([(0,-.08),(.021,-.08),(.024,0),(.021,.08),(0,.08)],12,n=8),R_),'ledern',gr,tint=LE)
    return F
def magier():
    """Sternenweber: breiter Spitzhut, dunkles Gesicht mit Leuchtaugen, hoher Kragen, lange Robe in Blau und Elfenbein, Stab mit schwebender Kugel"""
    F=Fein('magier',.99);J=JN;rig(F,J);BL=(.022,.070,.30);NA=(.012,.024,.105);EL=(.60,.52,.40);G=HGOLD;LI=(.05,.62,1.);HO=(.15,.070,.035)
    K=rumpf2(.84,.95,.95);F.add(K.netz(1),'tuch','chest',tint=NA,wf=rumpf_w,ang=75);T,BV=brust(F,.84,.95,.95,tint=BL,m='tuch',dick=.010,unten=1.03);F.add(zug(BV,[(-.150,1.46),(-.055,1.28),(-.050,1.06)],.016,.013,n=6),'bronze','chest',tint=G,wf=rumpf_w,ang=34);F.add(zug(BV,[(.150,1.46),(.055,1.28),(.050,1.06)],.016,.013,n=6),'bronze','chest',tint=G,wf=rumpf_w,ang=34)
    p,n=aufprall(BV,(0,-1,1.365),(0,1,0));emblem(F,p+Vector((0,-.012,0)),.058,LI,G,blatt_=6,spitz=True)
    F.add(tr(sph(.112,1,1.05,1.18,24,16),(0,-.006,1.735)),'tuch','head',tint=(.006,.007,.014),ang=80);augen(F,.046,-.117,1.748,.019,.027,LI,10)
    # Halstuch über dem Kinn
    T=Ton((-.24,-.26,1.46),(.24,.24,1.74),.0075);T.plus(seil_([(0,-.115,1.600),(.105,-.07,1.615),(.125,.03,1.63),(0,.10,1.64),(-.125,.03,1.63),(-.105,-.07,1.615),(0,-.115,1.600)],[.056]*7),0);F.add(T.netz(1),'tuch','head',tint=EL,wf=lambda c_:{'head':.45,'chest':.55},ang=75)
    # Hut: Krempe und geknickte Spitze
    M=lambda b_:tr(b_,(0,.004,1.838),(-7,0,0));Kr=lambda u,v:(lambda a:Vector((math.sin(a)*L_(.112,.330,v),-math.cos(a)*L_(.118,.320,v),.012+.030*math.sin(v*2.4)-.055*v**2*(1-.5*math.cos(2*a))+.02*v*math.sin(3*a))))(math.radians(L_(-180,180,u)));p1,r1=platte(Kr,48,8,.018,'u',.018,.017,Vector((0,0,-1)),True);F.add(M(p1),'tuch','head',tint=BL,ang=70);F.add(M(r1),'bronze','head',tint=G,ang=34)
    HT=Ton((-.20,-.22,-.03),(.22,.44,.62),.0060);HT.plus(seil_([(0,0,-.01),(0,.004,.10),(0,.030,.25),(.006,.10,.375),(.020,.215,.440),(.035,.330,.405)],[.128,.118,.086,.058,.036,.012]),0).minus(quader((0,0,-.16),(1,1,.30),0),.004).drauf(lambda P:.0045*np.sin(P[...,2]*46+P[...,1]*30)*(P[...,2]>.12));F.add(M(HT.netz(1)),'tuch','head',tint=BL,ang=75)
    W=np.linspace(-math.pi,math.pi,33)[:-1];F.add(M(leiste([(math.sin(a)*.127,-math.cos(a)*.127,.050) for a in W],[(math.sin(a),-math.cos(a),.12) for a in W],.034,.014,True)),'bronze','head',tint=G,ang=34);A,B=raute((0,-.146,.062),(0,-1,.05),.070,.095,.030,rand=.013);F.add(M(A),'glut','head',tint=LI,ang=25);F.add(M(B),'bronze','head',tint=G,ang=34);F.add(M(tr(kristall_(.10,.026,6),(.036,.345,.330))),'glut','head',tint=LI,ang=20)
    # hoher Kragen hinten
    S=um(lambda v:L_(.235,.150,v),lambda v:L_(.215,.130,v),62,298,lambda u:1.735+.05*math.cos((u-.5)*6.28),1.49);setz(F,platte(S,30,10,.014,'our',.015,.013,Vector((0,0,1.6))),'chest',NA,G,'tuch')
    guertel2(F,.188,.160,1.035,.05,.034,.024,G);rock2(F,[(12,78,1.,.006),(-78,-12,1.,.006),(84,146,1.,.006),(-146,-84,1.,.006),(150,210,1.,.006)],BL,G,.66,rx=.190,ry=.158,raus=.20,sp=.05,b=.017);rock2(F,[(-15,15,.98,-.008)],EL,G,.66,rx=.190,ry=.160,raus=.165,sp=.07)
    for k in(1,-1):
        q='L' if k>0 else 'R';bein2(F,k,tint=NA,J=J,r=(.098,.076,.080,.060));stiefel2(F,k,HO,G,'ledern',J);e,w=Vector(paar(J['el'],k)),Vector(paar(J['wr'],k));arm2(F,k,tint=NA,r=(.080,.068,.055),J=J);D=achse(e,w);l=(e-w).length
        S=um(lambda v:.080+.080*v**1.5,lambda v:.080+.080*v**1.5,-180,180,l*1.02,lambda u:-.030-.085*(.5-.5*math.cos((u*2-1)*math.pi)),0.,D);setz(F,platte(S,36,12,.012,'u',.018,.015,e.lerp(w,.5),True),'farm.'+q,BL,G,'tuch');haende(F,k,J,(.055,.040,.060),'ledern',1.35,offen=k>0);schulter2(F,k,BL,G,'tuch',J,(.150,.160,.135),30,.06,.018,.016);schulter2(F,k,EL,G,'tuch',J,(.112,.124,.100),16,.035,.014,.012,hoch=.052)
    prof=[(1.490,.170,.160,.03),(1.40,.240,.200,.03),(1.10,.290,.245,.045),(.78,.330,.285,.06),(.46,.385,.335,.07),(.18,.440,.395,.08)];umhang2(F,prof,lambda t:88+10*t,lambda t:272-10*t,NA,G,am=.05,fal=(5,.5),wf=mantel_w(1.45,.0))
    g=griff(F);gr='grip.R';F.add(g(tube([(0,0,-.74),(.008,0,-.3),(0,0,.1),(-.006,0,.40),(0,0,.60)],[.018,.022,.021,.024,.028],n=24,res=10)),'ledern',gr,tint=HO);Wk=np.linspace(-2.55,2.55,24);F.add(g(join(leiste([(math.sin(a)*.150,0,.80-math.cos(a)*.150) for a in Wk],[(math.sin(a),0,-math.cos(a)) for a in Wk],.017,.016,prof=((-1,-1),(-1,.45),(-.58,1),(.58,1),(1,.45),(1,-1))),*[lathe([(.022,z-.024),(.040,z-.014),(.040,z+.014),(.022,z+.024)],14) for z in(.60,.16,-.13)],tr(lathe([(0,-.08),(.022,-.045),(.032,-.01),(.022,.03)],10),(0,0,-.72)))),'bronze',gr,tint=G,ang=34)
    F.add(g(tr(sph(.076,1,1,1,20,14),(0,0,.80))),'glut',gr,tint=LI,ang=80);F.add(g(join(*[tr(kristall_(.095,.020,5),(math.sin(a)*.150,0,.80-math.cos(a)*.150),(0,-math.degrees(a)+180,0)) for a in(-2.75,2.75)])),'glut',gr,tint=LI,ang=20);return F
KL_=dict(tank=tank,kaempfer=kaempfer,assassine=assassine,magier=magier)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in KL_] or KL_: reset();fertig(KL_[n](),46000,2048,16)
