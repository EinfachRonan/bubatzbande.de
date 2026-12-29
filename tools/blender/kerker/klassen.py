# Die vier Klassen: Tank = wandelnde Burg (Block), Kämpfer = Löwe (Keil), Assassine = Rabe (Sichel), Magier = Sternenmeister (Kegel).
# Jede hat eigenen Körperbau, einen Blickfang am Kopf, eine erkennbare Rückseite und ruhige Flächen dazwischen.
# Aufruf: python3 klassen.py <name> [nur|ohne]
from helden import *
from kit import _bm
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
HG[0]=.085
class Kl(Fein):
    """Figur mit Helligkeitsverlauf: Füße dunkel und ruhig, Brust und Kopf hell (Lesereihenfolge)"""
    def add(s,bm,m,bone,tint=(1,1,1),tintf=None,**k):
        if tintf is None and not bone.startswith('grip') and m not in('glut','augapfel'):
            tintf=lambda c:((lambda v:(v,v*.99,v*1.02))(.62+.46*max(0,min(1,(c.z-.05)/1.35))))
        return super().add(bm,m,bone,tint,tintf=tintf,**k)
@art
def fell(k,T,Q,pt,ao,ka,ti):
    """ruhiges, gemaltes Haar: breite Licht- und Schattenbahnen statt Rauschen"""
    c=malen(k,T,Q,ka,ti,1.55,.36,(.66,1.18),(.93,1.06),2.2);return dict(farbe=c,rau=.58,hoehe=k.noise(40,Q,2),relief=.0012,ao=1.)
def busch(P,b,flach=.50,n=16,res=10,pr=(.55,1.05,1.10,.80,.03),up=(0,0,1)): return tube([Vector(p) for p in P],[(b*x,b*x*flach) for x in pr],n=n,res=res,up=up,sharp=.35)
def feder(P,b,up=(0,0,1),n=14):
    """breite Feder mit Kiel, spitz zulaufend"""
    P=[Vector(p) for p in P];return join(tube(P,[(b*x,b*.13) for x in(.45,.95,1.,.74,.03)],n=n,res=8,up=up),tube(P,[(b*.10*x,b*.24*x) for x in(1.,1.,.9,.7,.1)],n=n,res=6,up=up))
def sichel(A,I,d,sp=.30):
    """gebogene Fläche zwischen zwei Linien (x,z) mit gleich vielen Punkten, beide Kanten angeschliffen (Prismen mit hohlem Umriss füllt Blender falsch)"""
    vs=[];n=len(A);m=6
    for (ax,az),(ix,iz) in zip(A,I):
        a,i=Vector((ax,0,az)),Vector((ix,0,iz));q=a.lerp(i,sp);w=a.lerp(i,1-sp*.6);D=Vector((0,d/2,0))
        for p in(a,q-D,w-D,i,w+D,q+D): vs.append(p)
    fs=[(k*m+j,k*m+(j+1)%m,(k+1)*m+(j+1)%m,(k+1)*m+j) for k in range(n-1) for j in range(m)]+[tuple(range(m)),tuple((n-1)*m+j for j in range(m))];b=_bm(vs,fs);bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);return b
def stern(r,d=.014,z=5,i=.42): return prism([(math.sin(a)*(r if j%2==0 else r*i),math.cos(a)*(r if j%2==0 else r*i)) for j,a in enumerate(np.linspace(0,math.tau,2*z+1)[:-1])],d,.003,1)
def richte(bm,p,n):
    """legt ein Teil mit Vorderseite -y auf die Stelle p mit Normale n"""
    n=Vector(n).normalized();M=n.to_track_quat('-Y','Z').to_matrix().to_4x4();M.translation=Vector(p);bm.transform(M);return bm
def glatt(a,b,x): t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def kopf_w(o=1.62,u=1.36): return lambda c:(lambda t:{'head':t,'chest':1-t})(glatt(u,o,c.z))
def zinnen(r0,r1,h,n,z,b=.62,b_=.05,phase=0.):
    """Zinnenkranz: n Blöcke auf einem Ring"""
    A=[]
    for i in range(n):
        a=(i+phase)/n*math.tau;rm=(r0+r1)/2;A.append(tr(box(rm*math.tau/n*b,(r1-r0),h,.012,2),(math.sin(a)*rm,-math.cos(a)*rm,z+h/2),(0,0,math.degrees(a))))
    return join(*A)
JB=dict(hip=(.165,.01,.82),knee=(.235,-.04,.47),ank=(.265,.02,.13),toe=(.290,-.18,.04),sh=(.430,.03,1.45),el=(.600,.055,1.10),wr=(.655,-.06,.78),ha=(.672,-.10,.655))
def tank():
    """Burgwächter: eine Burg, die laufen gelernt hat. Turmschultern mit Zinnen, Turmhelm tief im Mauerkragen, Tor als Schild, Mauerblock als Hammer"""
    F=Kl('tank',1.0);J=JB;rig(F,J);ST=(.40,.385,.365);HS=(.62,.585,.52);DU=(.060,.070,.105);G=HGOLD;LI=(.16,1.,.05);GR=(.018,.24,.085);HO=(.135,.062,.028)
    K=Ton((-.66,-.44,.74),(.66,.50,1.74),.0095);K.plus(ell((0,.02,.98),(.255,.205,.17)),0).plus(ell((0,.015,1.16),(.285,.225,.19)),.08).plus(ell((0,.030,1.375),(.400,.270,.225)),.10).plus(ell((0,.150,1.455),(.310,.200,.170)),.10).beide(lambda k:ell((k*.165,-.140,1.375),(.190,.125,.150)),.05);F.add(K.netz(1),'tuch','chest',tint=DU,wf=rumpf_w,ang=75)
    # Brust: zwei glatte Mauerplatten
    K.d-=.020;K.minus(quader((0,0,.85),(3,3,.52),0),.012).minus(ell((0,-.05,1.70),(.20,.20,.19)),.014).beide(lambda k:ell((k*.56,.02,1.42),(.190,.28,.24)),.012,True);n_=K.netz(1);BV=flaeche(n_);F.add(n_,'platte_','chest',tint=ST,wf=rumpf_w,ang=70)
    p,n=aufprall(BV,(0,-1,1.345),(0,1,0));emblem(F,p+Vector((0,-.006,0)),.135,LI,G)
    # Rücken: leuchtendes Kirchenfenster zwischen den Türmen
    bog=lambda b,h,z0:[(-b,z0),(-b,z0+h*.55),(-b*.62,z0+h*.84),(0,z0+h),(b*.62,z0+h*.84),(b,z0+h*.55),(b,z0)];W=bog(.125,.40,1.12);q,m_=aufprall(BV,(0,1,1.36),(0,-1,0));y=q.y+.012
    F.add(tr(prism([(x,z) for x,z in bog(.112,.38,1.13)],.05,.004),(0,y-.018,0)),'glut','chest',tint=(.10,.72,.04),ang=25)
    F.add(leiste([(x,y+.012,z) for x,z in W],[(0,1,0)]*7,.030,.034,True),'bronze','chest',tint=G,ang=34);F.add(join(leiste([(0,y+.010,1.12),(0,y+.010,1.50)],[(0,1,0)]*2,.012,.018),*[leiste([(0,y+.010,1.31),(k*.055,y+.010,1.42),(k*.120,y+.010,1.33)],[(0,1,0)]*3,.011,.016) for k in(1,-1)],leiste([(-.12,y+.010,1.24),(.12,y+.010,1.24)],[(0,1,0)]*2,.011,.016)),'bronze','chest',tint=G,ang=34)
    # Mauerkragen
    Rg=lambda a,r:(math.sin(a)*r,-.030-math.cos(a)*r*.96);F.add(tr(lathe([(.150,-.06),(.225,-.07),(.238,.02),(.232,.085),(.190,.092),(.165,.05)],40),(0,-.035,1.560),(8,0,0),(1.05,1,1)),'platte_','chest',tint=ST,ang=40);W=np.linspace(-math.pi,math.pi,41)[:-1];M=Matrix.Translation((0,-.035,1.560))@Matrix.Rotation(math.radians(8),4,'X');F.add(leiste([M@Vector((math.sin(a)*.247,-math.cos(a)*.236,.050)) for a in W],[M.to_3x3()@Vector((math.sin(a),-math.cos(a),.25)) for a in W],.026,.020,True),'bronze','chest',tint=G,ang=34)
    # Helm als Turm (Turm-Springer vom Schachbrett)
    hc=Vector((0,-.075,0));H=Ton((-.24,-.33,1.52),(.24,.20,2.02),.0045);H.plus(seil_([hc+Vector((0,0,1.60)),hc+Vector((0,.004,1.80))],[.158,.146]),0).minus(quader((0,0,1.965),(1,1,.26),0),.006).minus(quader((0,0,1.44),(1,1,.24),0),.004);H.drauf(lambda P:-.014*np.exp(-(P[...,0]/.018)**2)*(P[...,1]<-.075))
    H.minus(quader(hc+Vector((0,-.17,1.655)),(.026,.20,.150),.004),.004);H.beide(lambda k:quader(hc+Vector((k*.062,-.17,1.745)),(.088,.20,.034),.006,(0,k*-14,0)),.004,True);h=H.netz(1);HV=flaeche(h);F.add(h,'platte_','head',tint=HS,ang=60);F.add(tr(sph(.136,1,1.0,1.2,24,16),hc+Vector((0,.004,1.700))),'glut','head',tint=(.035,.36,.012),ang=80)
    V=[(.022,1.580),(.022,1.706),(.040,1.722),(.106,1.738),(.114,1.796),(.052,1.782),(0,1.758)];F.add(zug(HV,V+[(-x,z) for x,z in V[-2::-1]],.015,.020,n=4),'bronze','head',tint=G,ang=34)
    F.add(tr(lathe([(.140,-.010),(.176,.0),(.184,.022),(.184,.050),(.120,.052),(.110,.020)],32),hc+Vector((0,.004,1.826))),'bronze','head',tint=G,ang=34);F.add(tr(zinnen(.114,.186,.080,7,.0,.70,phase=0.),hc+Vector((0,.004,1.872))),'platte_','head',tint=HS,ang=34);F.add(tr(lathe([(0,.0),(.125,.0),(.125,.02),(0,.03)],20),hc+Vector((0,.004,1.858))),'platte_','head',tint=DU);A,B=raute(hc+Vector((0,-.178,1.850)),(0,-1,.1),.080,.110,.030,rand=.014);F.add(A,'glut','head',tint=LI,ang=25);F.add(B,'bronze','head',tint=G,ang=34)
    # Gürtel, Platten, grünes Banner vorn und hinten
    guertel2(F,.300,.245,1.000,.060,.048,.034,G,cy=.012);schurz(F,[(22,74,1.,.012),(-74,-22,1.,.012),(80,134,.86,.0),(-134,-80,.86,.0)],ST,G,rx=.290,ry=.235,zo=.985,l=.34,b=.024,raus=.12);schurz(F,[(-17,17,1.42,.004),(142,218,1.55,.004)],GR,G,'tuch',rx=.290,ry=.235,zo=.985,l=.34,b=.020,raus=.08,sp=.06)
    for k in(1,-1):
        q='L' if k>0 else 'R';s,e,w=[Vector(paar(J[x],k)) for x in('sh','el','wr')];h_,n,a=[Vector(paar(J[x],k)) for x in('hip','knee','ank')]
        bein2(F,k,tint=DU,J=J,r=(.165,.135,.130,.105),m='platte_')
        # Säulenbeine: nach unten breiter
        S=um(lambda v:.138+.050*v**1.6,lambda v:.142+.050*v**1.6,-180,180,lambda u:.440+.05*max(0,1-abs(u-.5)/.14),.120,a.y-.010,Matrix.Translation((a.x-k*.008,0,0)));setz(F,platte(S,40,12,.018,'ou',.026,.022,Vector((a.x,a.y,.28)),True),'shin.'+q,ST,G);setz(F,raute(n+Vector((k*.012,-.135,.020)),(k*.12,-1,.10),.235,.265,.075,rand=.022),'shin.'+q,HS,G,ang=30);stiefel2(F,k,ST,G,J=J,g=1.45,kappe=False,stulp=False)
        arm2(F,k,'platte_',DU,(.140,.118,.110),J)
        # Riesenstulpen: zum Handgelenk hin dicker
        M=achse(e,w);l=(e-w).length;S=um(lambda v:.128+.062*v**1.3,lambda v:.128+.062*v**1.3,-180,180,lambda u:l*.92+.060*max(0,1-abs(abs(u*2-1)-.5)/.5),-l*.04,0.,M);setz(F,platte(S,40,12,.020,'ou',.028,.024,e.lerp(w,.5),True),'farm.'+q,ST,G);faust2(F,k,HS,g=2.35,J=J)
        # Turmschulter
        gr_=1.0 if k<0 else 1.10;T=Matrix.Translation(s+Vector((k*.055,.0,.030)))@Matrix.Rotation(math.radians(k*24),4,'Y')@Matrix.Scale(gr_,4);wf=lambda p,q=q:{'chest':.45,'uarm.'+q:.55};g=lambda b:(b.transform(T),b)[1]
        F.add(g(lathe([(.150,-.200),(.214,-.215),(.232,-.150),(.226,.02),(.206,.110),(.202,.150),(.120,.155)],36)),'platte_','uarm.'+q,tint=ST,wf=wf,ang=42)
        F.add(g(join(lathe([(.205,-.232),(.246,-.226),(.256,-.200),(.246,-.168),(.205,-.166)],36),lathe([(.180,.120),(.238,.128),(.252,.150),(.252,.182),(.180,.186)],36))),'bronze','uarm.'+q,tint=G,wf=wf,ang=34,dec=1.3)
        F.add(g(lathe([(.150,.175),(.288,.150),(.300,.172),(.276,.205),(.205,.290),(.130,.400),(.062,.505),(.020,.575),(0,.585)],28)),'tuch','uarm.'+q,tint=GR,wf=wf,ang=50);F.add(g(join(tr(leiste([(math.sin(a)*.296,-math.cos(a)*.296,.168) for a in W],[(math.sin(a),-math.cos(a),0) for a in W],.030,.022,True)),lathe([(0,.560),(.034,.568),(.046,.600),(.034,.632),(.012,.650),(0,.700)],14))),'bronze','uarm.'+q,tint=G,wf=wf,ang=45)
        rb=random.Random(4+k);Z=[];Rr=lambda z:L_(.232,.212,glatt(-.15,.11,z))
        for zz,vs in((.075,.0),(.010,26),(-.055,.0),(-.120,26)):
            for i in range(7):
                if rb.random()<.42: a0=i*52+vs;Z.append(platte(um(lambda v:Rr(zz)+.012,lambda v:Rr(zz)+.012,a0+3,a0+44,zz+.026,zz-.026),6,2,.022,'',.01,.01,Vector((0,0,zz)))[0])
        F.add(g(join(*Z)),'platte_','uarm.'+q,tint=HS,wf=wf,ang=34)
        for a_ in(k*90,): b=join(prism(bog(.042,.150,-.105),.040,.004));b=tr(b,(0,-.226,0));b=tr(b,(0,0,0),(0,0,a_));F.add(g(b),'glut','uarm.'+q,tint=LI,wf=wf,ang=25);b=leiste([(x,-.236,z) for x,z in bog(.048,.166,-.112)],[(0,-1,0)]*7,.014,.020,True);F.add(g(tr(b,(0,0,0),(0,0,a_))),'bronze','uarm.'+q,tint=G,wf=wf,ang=34)
    # Hammer: ein Stück Mauer am Stiel
    g=griff(F);gr='grip.R';F.add(g(lathe([(0,-.34),(.036,-.34),(.036,.1),(.040,.52)],14,n=12)),'ledern',gr,tint=HO);F.add(g(join(*[lathe([(.034,z-.030),(.060,z-.018),(.060,z+.018),(.034,z+.030)],16) for z in(-.32,.16,.42)])),'bronze',gr,tint=G,ang=34)
    F.add(g(tr(box(.50,.265,.265,.030,3),(0,0,.62))),'platte_',gr,tint=HS,ang=40);F.add(g(join(*[tr(leiste([(0,-.140,-.140),(0,.140,-.140),(0,.140,.140),(0,-.140,.140)],[(0,-1,-1),(0,1,-1),(0,1,1),(0,-1,1)],.034,.016,True),(x,0,.62)) for x in(-.205,.205)],tr(lathe([(.05,-.02),(.09,.0),(.06,.05),(0,.09)],12),(0,0,.76)))),'bronze',gr,tint=G,ang=34)
    F.add(g(join(*[raute((0,y*.132,.62),(0,y,0),.120,.150,.030)[0] for y in(-1,1)])),'glut',gr,tint=LI,ang=25)
    # Schild: Burgtor mit Fallgitter
    x0,y0,z0=J['ha'];cz=.80;y1=y0-.215
    def S0(u,v,b=.385,o=.60,un=.60): x=(u*2-1);return Vector((x0+.03+x*b*(1 if v<.80 else 1-.30*((v-.80)/.20)**1.6),y1+.115*x*x,cz+L_(o,-un-.05*(1-abs(x)),v)))
    setz(F,platte(S0,28,30,.050,'ourl',.044,.034,Vector((x0,y0+.6,cz))),'grip.L',ST,G,ang=40)
    F.add(join(*[tr(box(.128,.085,.115,.014,2),S0((i+.5)/5,0)+Vector((0,.022,.075)),(0,0,math.degrees(math.atan(.23*((i+.5)/5*2-1)/.385)))) for i in(0,1,2,3,4) if i!=9][::2]),'platte_','grip.L',tint=HS,ang=34)
    To=lambda u,v:S0(L_(.20,.80,u),L_(.16+.10*abs(u*2-1)**2.2,.90,v))+Vector((0,-.050,0))
    for i in range(5): F.add(platte(lambda u,v,i=i:To((i+.06+.88*u)/5,v)+Vector((0,-.004*(i%2),0)),5,20,.022,None or 'o',.001,.001,Vector((x0,y0+.6,cz)))[0],'ledern','grip.L',tint=(HO[0]*(1.25 if i%2 else 1.),HO[1]*(1.25 if i%2 else 1.),HO[2]*1.1),ang=40)
    R=[To(0,v) for v in np.linspace(1,0,12)]+[To(u,0) for u in np.linspace(.08,.92,14)]+[To(1,v) for v in np.linspace(0,1,12)]+[To(u,1) for u in np.linspace(.92,.08,8)];F.add(leiste([p+Vector((0,-.006,0)) for p in R],[(0,-1,0)]*len(R),.026,.030,True),'bronze','grip.L',tint=G,ang=34);F.add(join(*[leiste([To(u,v)+Vector((0,-.010,0)) for u in np.linspace(.0,1,8)],[(0,-1,0)]*8,.018,.020) for v in(.30,.82)]),'bronze','grip.L',tint=G,ang=34)
    F.add(join(*[leiste([S0(u,v)+Vector((0,.030,0)) for u in np.linspace(.03,.97,16)],[(0,1,0)]*16,.030,.024) for v in(.24,.72)],leiste([S0(.5,v)+Vector((0,.030,0)) for v in np.linspace(.04,.96,12)],[(0,1,0)]*12,.030,.020)),'bronze','grip.L',tint=G,ang=34);emblem(F,S0(.5,.48)+Vector((0,-.120,0)),.150,LI,G,n=(0,-1,0),bone='grip.L');F.add(tr(lathe([(0,.05),(.12,.045),(.185,.015),(.190,-.02)],28),S0(.5,.48)+Vector((0,-.070,0)),(90,0,0)),'platte_','grip.L',tint=DU,ang=40);F.add(tube([(x0,y1+.02,cz+.10),(x0,y0-.02,cz+.02),(x0,y0,cz-.14),(x0,y0-.02,cz-.27),(x0,y1+.02,cz-.33)],.026,n=16,res=8),'ledern','grip.L',tint=HO);return F
JK=dict(hip=(.135,0,.96),knee=(.200,-.05,.54),ank=(.235,.02,.13),toe=(.262,-.17,.04),sh=(.345,.01,1.47),el=(.480,.050,1.14),wr=(.560,-.05,.86),ha=(.585,-.085,.745))
def loewenkopf(F,c,s,FE,CR,MA):
    """Löwenkopf: breite kurze Schnauze, schwere Brauen, Mähne aus großen Büscheln (Umriss auch von hinten)"""
    M=lok(F,c,s);t=Ton((-.17,-.24,-.20),(.17,.16,.16),.0040);p=t.plus;p(ell((0,.010,.026),(.088,.096,.082)),0);p(ell((0,-.045,-.012),(.080,.070,.068)),.04);p(seil_([(0,-.060,.040),(0,-.105,.022),(0,-.158,.004)],[.034,.031,.028]),.030);p(ell((0,-.112,-.036),(.050,.058,.036)),.03)
    for k in(1,-1): p(ell((k*.027,-.148,-.034),(.031,.032,.028)),.014);p(ell((k*.066,-.045,-.030),(.036,.044,.044)),.03);p(seil_([(k*.010,-.110,.046),(k*.040,-.096,.066),(k*.080,-.052,.078)],[.013,.019,.012]),.016)
    p(ell((0,-.128,-.080),(.036,.036,.022)),.018);t.beide(lambda k:ell((k*.047,-.100,.034),(.024,.020,.0125),(0,k*-22,k*-24)),.008,True)
    x,y,z=[t.P[...,i] for i in range(3)];zm=-.0600+.55*np.clip(np.abs(x)-.006,0,.05)*0-.10*np.abs(x);t.d+=(np.exp(-((z-zm)/.0036)**2)*.0100*(y<-.085)*(np.abs(x)<.052)).astype(np.float32);t.d+=(np.exp(-(x/.0030)**2)*.0060*(y<-.13)*(z<-.012)*(z>-.060)).astype(np.float32)
    F_,C_=Vector(FE),Vector(CR)
    def farbe(v):
        x,y,z=(v-Vector(c))/s;a=abs(x);h=glatt(.004,-.014,z)*glatt(-.075,-.105,y);h=max(h,glatt(-.050,-.070,z)*glatt(.0,-.05,y));h=max(h,.9*math.exp(-((a-.034)/.020)**2-((z-.012)/.010)**2)*(y<-.06));o=F_.lerp(C_,h);o=o.lerp(F_*.55,math.exp(-((a-.048)/.028)**2-((z-.036)/.017)**2)*(y<-.04)*.85);o=o.lerp(F_*.62,math.exp(-(x/.012)**2)*(z>.06)*.7)
        if y<-.09 and a<.05 and abs(z-(-.060-.10*a))<.0048: o=Vector((.045,.014,.010))
        return tuple(o)
    F.add(M(t.netz(1)),'fell','head',tintf=farbe,ang=80,dec=1.5,wf=lambda v:{'head':1});n=Ton((-.045,-.215,-.035),(.045,-.13,.030),.0024);n.plus(seil_([(-.021,-.172,.006),(0,-.182,.004),(.021,-.172,.006)],[.0125,.015,.0125]),0).plus(ell((0,-.183,-.011),(.010,.009,.012)),.010).beide(lambda k:ell((k*.016,-.190,-.003),(.0065,.008,.0045)),.003,True);F.add(M(n.netz(1)),'nass','head',tint=(.085,.022,.020),ang=75)
    F.add(M(join(*[tr(sph(.0180,1.12,.75,.62,20,14),(k*.0475,-.089,.0310),(0,k*-24,k*-10)) for k in(1,-1)])),'glut','head',tint=(1.,.40,.03),ang=80);F.add(M(join(*[tr(sph(.0065,.60,.6,1.15,12,8),(k*.0455,-.1022,.0310)) for k in(1,-1)])),'nass','head',tint=(.006,.004,.004))
    F.add(M(join(*[tube([(k*.030,-.158,-.052),(k*.031,-.165,-.066),(k*.029,-.163,-.079)],[.0065,.0050,.0008],n=8,res=8) for k in(1,-1)])),'elfen','head',tint=(.85,.80,.66))
    for k in(1,-1):
        e=Ton((min(k*.03,k*.20),-.12,.04),(max(k*.03,k*.20),.06,.21),.0036);e.plus(ell((k*.104,-.072,.118),(.041,.027,.045),(0,k*34,0)),0).minus(ell((k*.107,-.101,.121),(.027,.021,.030),(0,k*34,0)),.006);F.add(M(e.netz(1)),'fell','head',tint=FE,ang=75)
    r=random.Random(3);w=kopf_w(1.66,1.34);L={0:[],1:[],2:[]}
    for y0,r0,l,n,rk,dr,b,f,ph in((-.046,.086,.105,13,-.05,.10,.034,2,0.),(-.012,.098,.180,12,.12,.22,.050,2,.5),(.045,.108,.225,13,.95,.48,.054,1,0.),(.090,.098,.265,12,1.35,.80,.058,1,.5),(.120,.060,.270,8,1.5,1.05,.060,0,0.)):
        for i in range(n):
            a=(i+ph)/n*math.tau;R=Vector((math.sin(a),0,math.cos(a)));u=.5-.5*math.cos(a);l_=l*(1+.22*u)*(1.14 if i%2 else .92)*r.uniform(.95,1.06);o=Vector((0,y0,.020))+R*r0;d=(R+Vector((0,rk,0))).normalized();q=[o-R*.03-Vector((0,rk*.02,0))];tw=Vector((math.cos(a),0,-math.sin(a)))*(.028 if i%2 else -.022)*(1 if rk>.5 else .35)
            for t_ in(.30,.58,.82,1.0): q.append(o+d*l_*t_+Vector((0,(.06 if rk>.5 else -.012)*t_*t_,-dr*l_*t_**2.0))+R*(.045*math.sin(t_*math.pi))+tw*t_**2)
            L[f].append(busch(q,b*r.uniform(.94,1.08),.52,up=tuple(R),pr=(.80,1.12,.92,.50,.02)))
    for i,(x,l) in enumerate(((0,.200),(.034,.165),(-.034,.165),(.066,.130),(-.066,.130))): L[2 if i else 1].append(busch([(x*.7,-.108+abs(x)*.6,-.078),(x,-.122+abs(x)*.6,-.078-l*.35),(x*1.05,-.118+abs(x)*.6,-.078-l*.68),(x*.8,-.100+abs(x)*.6,-.078-l*.9),(x*.5,-.080,-.078-l)],.030,.55,up=(0,-1,0),pr=(.8,1.1,.9,.5,.02)))
    for f,X in L.items(): F.add(M(join(*X)),'fell','head',tintf=lambda v,q=Vector(MA[f]):tuple(q*L_(.42,1.22,glatt(.13,.30,((v-Vector(c))*Vector((1,.6,1)) if 0 else Vector((v.x-c[0],(v.y-c[1])*.6,v.z-c[2]))).length))),wf=w,ang=80,dec=1.1)
def kaempfer():
    """Glutlöwe: Löwenkrieger. Riesige Mähne, blanke Muskelarme, eine Schwertschulter, Champion-Gürtel, Schwanz mit Quaste, Glutschwert"""
    F=Kl('kaempfer',1.0);J=JK;rig(F,J);FE=(.66,.32,.090);CR=(.92,.74,.48);MA=((.30,.028,.012),(.66,.085,.014),(.90,.22,.022));RO=(.62,.030,.020);DR=(.26,.014,.018);G=HGOLD;LE=(.030,.085,.190);LI=(1.,.30,.02);ST=(.46,.46,.50)
    loewenkopf(F,(0,-.060,1.790),1.42,FE,CR,MA)
    K=rumpf2(1.22,1.10,1.);x,y,z=[K.P[...,i] for i in range(3)];f=(y<-.02)&(z<1.27)&(z>.95);K.d+=(f*(np.exp(-(x/.010)**2)*.009+.007*np.exp(-((np.abs(x)-.082)/.016)**2)+.008*sum(np.exp(-((z-q)/.011)**2) for q in(1.045,1.125,1.205))*(np.abs(x)<.085))).astype(np.float32);F_,C_=Vector(FE),Vector(CR);n_=K.netz(1);BK=flaeche(n_)
    F.add(n_,'fell','chest',tintf=lambda c:tuple((F_.lerp(C_,.85*glatt(-.03,-.10,c.y)*glatt(.17,.09,abs(c.x)))).lerp(Vector((.022,.055,.125)),glatt(1.02,1.00,c.z))),wf=rumpf_w,ang=75)
    # Brustgeschirr: kurzer roter Panzer, unten Bauch frei
    T,BV=brust(F,1.22,1.10,1.,tint=RO,hals=.15,unten=1.245,dick=.018);W=np.linspace(-math.pi,math.pi,49)[:-1];P=[];N_=[]
    for a in W:
        q,m=aufprall(BV,(math.sin(a)*.8,-math.cos(a)*.8,1.262),(-math.sin(a),math.cos(a),0))
        if q: P.append(q+Vector((0,0,-.022*max(0,1-abs(a)/.7))));N_.append(Vector((math.sin(a),-math.cos(a),0)))
    F.add(leiste(P,N_,.024,.020,True),'bronze','chest',tint=G,wf=rumpf_w,ang=34);p,n=aufprall(BV,(0,-1,1.375),(0,1,0));A,B=raute(p+Vector((0,-.012,0)),(0,-1,.05),.120,.140,.040,rand=.020);F.add(A,'glut','chest',tint=LI,ang=25);F.add(B,'bronze','chest',tint=G,ang=34)
    for y_ in(-1,1): F.add(zug(BV,[(.27,1.50),(.14,1.44),(.05,1.385)] if y_<0 else [(.24,1.50),(0,1.36),(-.20,1.27)],.024,.014,von=y_,n=6),'ledern','chest',tint=LE,wf=rumpf_w,ang=34)
    # Champion-Gürtel
    F.add(tr(lathe([(1.0,-.075),(1.10,-.070),(1.16,0),(1.10,.070),(1.0,.075)],60),(0,0,1.005),(0,0,0),(.218,.172,1)),'ledern','pelvis',tint=LE,ang=50);F.add(join(*[tr(leiste([(math.sin(a)*.250,-math.cos(a)*.198,z) for a in W],[(math.sin(a),-math.cos(a),0) for a in W],.015,.014,True)) for z in(.945,1.065)]),'bronze','pelvis',tint=G,ang=34)
    F.add(tr(lathe([(0,.040),(.060,.036),(.078,.018),(.112,.016),(.124,.032),(.138,.020),(.140,-.03)],40),(0,-.200,1.000),(90,0,0)),'bronze','pelvis',tint=G,ang=34);F.add(tr(sph(.050,1,.6,1,20,12),(0,-.232,1.000)),'glut','pelvis',tint=LI);F.add(join(*[tr(prism([(-.015,0),(.015,0),(0,.040)],.014,.003),(math.sin(a)*.074,-.226,1.+math.cos(a)*.074),(0,math.degrees(a),0)) for a in np.linspace(0,math.tau,11)[:-1]]),'platte_','pelvis',tint=DR,ang=30)
    schurz(F,[(-20,20,1.55,.016),(150,210,1.40,.006)],RO,G,'tuch',l=.34,sp=.07,rx=.236,ry=.186,zo=.975,b=.018,raus=.11);schurz(F,[(26,62,1.,.0),(-62,-26,1.,.0),(66,104,.92,.0),(-104,-66,.92,.0),(108,146,1.,.0),(-146,-108,1.,.0)],LE,G,'ledern',l=.27,sp=.045,rx=.246,ry=.188,zo=.965,b=.016,raus=.14)
    # Schwanz mit Quaste
    ws=lambda c:(lambda t:{'pelvis':1-t,'cape2':t*(1-glatt(.72,.50,c.z)),'cape3':t*glatt(.72,.50,c.z)})(glatt(.98,.80,c.z));SP=[(0,.140,1.00),(.03,.270,.93),(.10,.360,.75),(.17,.400,.54),(.23,.470,.42)];F.add(tube(SP,[.036,.030,.025,.022,.020],n=26,res=12),'fell','cape2',tint=FE,wf=ws);e=Vector(SP[-1]);d=Vector((.06,.09,-.02));F.add(join(*[busch([e-d*.2,e+d*.4+Vector((math.cos(a)*.030,0,math.sin(a)*.030)),e+d*1.0+Vector((math.cos(a)*.040,0,math.sin(a)*.040)),e+d*1.7+Vector((math.cos(a)*.026,0,math.sin(a)*.026)),e+d*2.4],.036,.6) for a in np.linspace(0,math.tau,7)[:-1]]),'fell','cape3',tint=MA[1],wf=ws,ang=80)
    for k in(1,-1):
        q='L' if k>0 else 'R';s,e,w=[Vector(paar(J[x],k)) for x in('sh','el','wr')];n,a=Vector(paar(J['knee'],k)),Vector(paar(J['ank'],k))
        bein2(F,k,'tuch',(.022,.055,.125),(.134,.106,.100,.074),J=J,fal=.004);arm2(F,k,'fell',FE,(.132,.104,.080),J,1.2)
        # Beinschienen mit Goldspitze, Stiefel als Pranken
        S=um(lambda v:L_(.118,.112,v),lambda v:L_(.122,.116,v),-180,180,lambda u:.470+.085*max(0,1-abs(u-.5)/.16),.150,a.y-.006,Matrix.Translation((a.x-k*.010,0,0)));setz(F,platte(S,40,12,.016,'ou',.022,.018,Vector((a.x,a.y,.3)),True),'shin.'+q,RO,G);T=Ton((a.x-.19,-.36,-.01),(a.x+.19,.17,.24),.0070);T.plus(ell((a.x,a.y,.085),(.098,.115,.085)),0).plus(ell((a.x+k*.012,-.105,.070),(.112,.125,.068)),.05)
        for i in range(4): T.plus(ell((a.x+k*.014+(i-1.5)*.052,-.215+.018*abs(i-1.5),.044),(.031,.058,.042)),.012)
        T.minus(quader((a.x,0,-.10),(1,1,.20),0),.004);F.add(T.netz(1),'fell','foot.'+q,tint=FE,wf=bein_w(k),ang=75);F.add(join(*[tube([(a.x+k*.014+(i-1.5)*.052,-.262+.018*abs(i-1.5),.050),(a.x+k*.014+(i-1.5)*.052,-.292+.018*abs(i-1.5),.040),(a.x+k*.014+(i-1.5)*.052,-.308+.018*abs(i-1.5),.014)],[.014,.011,.002],n=7,res=7) for i in range(4)]),'horn','foot.'+q,tint=(.09,.06,.045))
        ring2(F,n,a,.28,.116,'shin.'+q,.030,.022,G)
        # Unterarme: breite Armreife, Hände als Pranken
        M=achse(e,w);l=(e-w).length;S=um(lambda v:.100+.026*v,lambda v:.100+.026*v,-180,180,lambda u:l*.72+.050*max(0,1-abs(u-.5)/.2),l*.02,0.,M);setz(F,platte(S,40,10,.016,'ou',.022,.018,e.lerp(w,.6),True),'farm.'+q,RO if k>0 else LE,G,'platte_' if k>0 else 'ledern');faust2(F,k,FE,'fell',1.95,J)
        if k<0: ring2(F,s,e,.45,.140,'uarm.'+q,.028,.016,LE,'ledern');ring2(F,s,e,.45,.146,'uarm.'+q,.009,.016,G)
    # Schwertschulter: drei Lagen, oben ein Hornkranz
    k=1;s=Vector(J['sh'])
    for r_,ki,ho,th,c_ in((.225,34,-.045,(30,100),DR),(.232,20,.000,(20,96),RO),(.205,6,.070,(6,78),RO)): schulter2(F,k,c_,G,J=J,r=(r_,r_*1.04,r_*.96),kipp=ki,sp=.06,b=.026,d=.022,hoch=ho,th=th)
    for a in(-50,0,50): v=Vector((math.cos(math.radians(a))*.72,math.sin(math.radians(a)),.70)).normalized();o=s+Vector((.02,0,.085));F.add(tube([o+v*.165,o+v*.245+Vector((0,0,.010)),o+v*.330+Vector((-.02,0,.065))],[.046,.034,.003],n=12,res=12),'bronze','uarm.L',tint=G,ang=60)
    schulter2(F,-1,LE,G,'ledern',J=J,r=(.150,.165,.145),kipp=30,sp=.03,b=.020,d=.016)
    # Glutschwert: breit wie ein Schild
    g=griff(F);gr='grip.R';F.add(g(lathe([(0,-.27),(.028,-.27),(.034,-.05),(.030,.15)],14,n=14)),'ledern',gr,tint=LE);F.add(g(join(tr(lathe([(0,-.065),(.055,-.025),(.060,.018),(.030,.05)],10),(0,0,-.30)),leiste([(-.270,0,.300),(-.215,0,.205),(-.110,0,.160),(0,0,.150),(.110,0,.160),(.215,0,.205),(.270,0,.300)],[(0,-1,0)]*7,.040,.050,prof=((-1,-1),(-1,.45),(-.58,1),(.58,1),(1,.45),(1,-1))))),'bronze',gr,tint=G,ang=34)
    O=[(-.105,.18),(-.125,.42),(-.100,.70),(-.128,1.08),(-.115,1.22),(0,1.44),(.115,1.22),(.128,1.08),(.100,.70),(.125,.42),(.105,.18)];F.add(g(prism(O,.050,.018,2)),'platte_',gr,tint=ST,ang=30);Z=[(0,.24),(.028,.42),(-.030,.60),(.026,.78),(-.022,.96),(0,1.16)]
    for y in(-1,1): F.add(g(leiste([(x,y*.024,z) for x,z in Z],[(0,y,0)]*6,.021,.010)),'glut',gr,tint=LI,ang=34);F.add(g(raute((0,y*.050,.170),(0,y,0),.100,.120,.032)[0]),'glut',gr,tint=LI,ang=25)
    return F
JR=dict(hip=(.105,0,.96),knee=(.145,-.055,.54),ank=(.165,.03,.12),toe=(.180,-.15,.03),sh=(.225,-.02,1.420),el=(.350,.030,1.150),wr=(.430,-.060,.920),ha=(.452,-.090,.820))
def assassine():
    """Nachtrabe: spitze Kapuze, knochenweiße Schnabelmaske, Federmantel mit zwei Schwingen hinten, zwei Sichelklingen"""
    F=Kl('assassine',.98);J=JR;rig(F,J);VI=(.115,.040,.300);DU=(.028,.022,.070);FV=((.060,.028,.190),(.150,.055,.420),(.330,.130,.720));LE=(.048,.036,.110);SI=(.60,.56,.70);KN=(.92,.88,.80);LI=(1.,.05,.60);SC=(.80,.030,.330);c=Vector((0,-.075,1.690))
    K=rumpf2(.78,.88,.78);F.add(K.netz(1),'tuch','chest',tint=DU,wf=rumpf_w,ang=75);T,BV=brust(F,.78,.88,.78,tint=VI,m='ledern',dick=.012,unten=1.09)
    for k in(1,-1): F.add(zug(BV,[(k*.15,1.40),(k*.02,1.27),(-k*.11,1.13)],.020,.013,n=6),'ledern','chest',tint=LE,wf=rumpf_w,ang=34)
    p,n=aufprall(BV,(0,-1,1.285),(0,1,0));A,B=raute(p+Vector((0,-.012,0)),(0,-1,0),.075,.110,.030,rand=.013);F.add(A,'glut','chest',tint=LI,ang=25);F.add(B,'bronze','chest',tint=SI,ang=34)
    # Maske: Rabenschädel mit langem Schnabel
    H=Ton((-.15,-.46,1.46),(.15,.10,1.86),.0042);H.plus(ell(c+Vector((0,-.005,.020)),(.098,.108,.106)),0).plus(seil_([c+Vector((0,-.070,.010)),c+Vector((0,-.150,-.004)),c+Vector((0,-.225,-.040)),c+Vector((0,-.280,-.105)),c+Vector((0,-.298,-.160))],[.070,.052,.036,.020,.004]),.045).beide(lambda k:seil_([c+Vector((k*.016,-.100,.052)),c+Vector((k*.056,-.094,.066)),c+Vector((k*.092,-.040,.082))],[.012,.018,.010]),.018)
    H.beide(lambda k:ell(c+Vector((k*.052,-.106,.030)),(.034,.030,.022),(0,k*-20,k*-14)),.006,True);H.beide(lambda k:ell(c+Vector((k*.040,-.158,.006)),(.007,.024,.006),(14,0,0)),.004,True);x,y,z=[H.P[...,i] for i in range(3)];sn=c.z-.030-.55*np.clip(c.y-.120-y,0,1)**1.35;H.d+=(np.exp(-((z-sn)/.0040)**2)*.0100*(y<c.y-.085)*(y>c.y-.262)).astype(np.float32)
    F.add(H.netz(1),'platte_','head',tintf=lambda q:tuple(Vector(KN).lerp(Vector((.15,.09,.10)),.92*glatt(c.y-.175,c.y-.285,q.y))),ang=70,dec=1.6);F.add(join(*[tr(sph(.034,1,.9,.62,16,10),c+Vector((k*.052,-.080,.030)),(0,k*-20,0)) for k in(1,-1)]),'tuch','head',tint=(.006,.004,.010));augen(F,.054,c.y-.106,c.z+.029,.021,.0100,LI,-20)
    # Kapuze mit Spitze nach vorn und hinten
    U=Ton((-.25,-.34,1.42),(.25,.36,2.04),.0052);U.plus(ell(c+Vector((0,.045,.050)),(.166,.165,.166)),0).plus(seil_([c+Vector((0,-.02,.170)),c+Vector((0,-.125,.170)),c+Vector((0,-.215,.120))],[.095,.062,.012]),.05).plus(seil_([c+Vector((0,.08,.13)),c+Vector((0,.19,.12)),c+Vector((0,.29,.05))],[.115,.070,.012]),.06).plus(seil_([c+Vector((0,.06,-.06)),c+Vector((0,.08,-.20))],[.150,.165]),.05)
    U.minus(ell(c+Vector((0,-.010,.030)),(.128,.150,.138)),.02).minus(ell(c+Vector((0,-.160,-.015)),(.118,.185,.138)),.035).minus(quader((0,0,1.36),(1,1,.24),0),.006);U.drauf(lambda P:.0035*np.sin(P[...,1]*42+P[...,2]*16)*(P[...,1]>c.y+.05));F.add(U.netz(1),'tuch','head',tint=VI,wf=kopf_w(1.62,1.50),ang=75)
    # Schal in Magenta, ein langes Ende
    T=Ton((-.28,-.32,1.34),(.28,.26,1.62),.008);T.plus(seil_([(0,-.185,1.440),(.135,-.13,1.465),(.175,.02,1.49),(0,.13,1.51),(-.175,.02,1.49),(-.135,-.13,1.465),(0,-.185,1.440)],[.052]*7),0);T.drauf(lambda P:.005*np.sin(P[...,2]*70+4*np.arctan2(P[...,0],P[...,1])));F.add(T.netz(1),'tuch','chest',tint=SC,ang=75)
    def Sb(u,v): return Vector((.10+.20*v**1.1+(u-.5)*.150*(1+.35*v)*(1-.5*glatt(.86,1,v)),.170+.130*glatt(0,.12,v)+.20*v+.040*math.sin(v*8)*v,1.525-.80*v-(.09*(1-abs(u-.5)*2))*v**6))
    setz(F,platte(Sb,8,30,.016,'',.010,.009,Vector((0,-1,1.2))),'cape1',SC,SI,'tuch',wf=mantel_w(1.45,.0));F.add(leiste([Sb(u,.86) for u in np.linspace(0,1,7)],[(0,1,0)]*7,.014,.014),'bronze','cape3',tint=SI,wf=mantel_w(1.45,.0),ang=34)
    # Federkragen: drei Lagen über Schultern und Rücken
    r=random.Random(5);L={0:[],1:[],2:[]}
    for zz,rx,ry,l,b,n,f,ph in((1.430,.305,.180,.320,.108,10,0,0.),(1.475,.270,.170,.265,.098,9,1,.5),(1.520,.238,.158,.215,.088,8,2,0.)):
        for i in range(n):
            a=math.radians(L_(38,322,(i+ph*.5)/(n-1+ph*.5)));R=Vector((math.sin(a),-math.cos(a),0));s=abs(math.sin(a));o=Vector((R.x*rx,R.y*ry+.01,zz));l_=l*(1+.22*(1-s))*r.uniform(.93,1.07);ou=.62*s+.30;P=[o-R*.09+Vector((0,0,.030)),o+R*l_*.22*ou+Vector((0,0,-l_*.20)),o+R*l_*.46*ou+Vector((0,0,-l_*.50)),o+R*l_*.62*ou+Vector((0,0,-l_*.80)),o+R*l_*.74*ou+Vector((0,0,-l_*1.06))];P=[P[0]]+[p+R*.026*f+Vector((0,0,.010*f)) for p in P[1:]];L[f].append(feder(P,b,up=tuple(R+Vector((0,0,.5)))))
    wf=lambda c:(lambda s:{'chest':1-s,'uarm.'+('L' if c.x>0 else 'R'):s})(.55*glatt(.20,.34,abs(c.x)))
    for f,X in L.items(): F.add(join(*X),'fell','chest',tint=FV[f],wf=wf,ang=60,dec=1.1)
    # Zwei Schwingen hinten: lange Federn, außen kürzer
    X={0:[],1:[]};wm=mantel_w(1.40,.0)
    for k in(1,-1):
        for i in range(6):
            x0=.028+.036*i;le=1.02-.105*i;y0=.150-.012*i;sp=.045+.050*i;P=[Vector((k*x0,y0,1.40)),Vector((k*(x0+sp*.25),y0+.075,1.40-le*.28)),Vector((k*(x0+sp*.62),y0+.115,1.40-le*.55)),Vector((k*(x0+sp*1.2),y0+.150,1.40-le*.80)),Vector((k*(x0+sp*1.9),y0+.200,1.40-le))];X[i%2].append(tr(feder(P,.090,up=(k*.35,1,.1),n=20),(0,.010*(i%2),0)))
    for f,Y in X.items(): F.add(join(*Y),'fell','cape1',tint=FV[f],wf=wm,ang=60)
    guertel2(F,.170,.142,1.030,.040,.032,.022,LE,'ledern');A,B=raute((0,-.176,1.000),(0,-1,0),.060,.075,.024,rand=.011);F.add(A,'platte_','pelvis',tint=KN,ang=25);F.add(B,'bronze','pelvis',tint=SI,ang=34);schurz(F,[(16,66,1.,.0),(-66,-16,1.35,.0)],VI,SI,'tuch',l=.34,sp=.10,rx=.172,ry=.142,zo=1.01,b=.011,raus=.10)
    for y_,i in((-.128,0),(-.095,1)): F.add(tr(prism([(-.012,.05),(.012,.05),(.016,-.01),(0,-.11),(-.016,-.01)],.012,.003),(.168+.012*i,y_+.02*i,.985),(0,0,50)),'platte_','pelvis',tint=SI,ang=30)
    for k in(1,-1):
        q='L' if k>0 else 'R';s,e,w=[Vector(paar(J[x],k)) for x in('sh','el','wr')];n,a=Vector(paar(J['knee'],k)),Vector(paar(J['ank'],k));bein2(F,k,tint=DU,J=J,r=(.098,.070,.074,.050));arm2(F,k,tint=DU,r=(.070,.058,.046),J=J)
        # Spitze Schienen am Knie, schlanke Stiefel mit Krallenkappe
        S=um(lambda v:L_(.092,.064,v**.8),lambda v:L_(.096,.068,v**.8),-180,180,lambda u:.440+.150*max(0,1-abs(u-.5)/.17)**1.2,.120,a.y-.012,Matrix.Translation((a.x-k*.006,0,0)));setz(F,platte(S,40,12,.012,'o',.013,.012,Vector((a.x,a.y,.3)),True),'shin.'+q,LE,SI,'ledern');T=Ton((a.x-.12,-.36,-.01),(a.x+.12,.14,.22),.0062);T.plus(seil_([(a.x,a.y,.20),(a.x,a.y,.09)],[.064,.070]),0).plus(seil_([(a.x,a.y+.02,.060),(a.x+k*.008,-.08,.062),(a.x+k*.014,-.19,.040),(a.x+k*.012,-.29,.050)],[.058,.064,.046,.006]),.03).minus(quader((a.x,0,-.10),(1,1,.20),0),.004);F.add(T.netz(1),'ledern','foot.'+q,tint=(.034,.024,.046),wf=bein_w(k),ang=75);F.add(join(*[ring_ for ring_ in [leiste([(a.x+k*.012+math.sin(t)*.052,-.175+.006*math.cos(t),.034+math.cos(t)*.052) for t in np.linspace(-1.4,1.4,11)],[(math.sin(t),-.3,math.cos(t)) for t in np.linspace(-1.4,1.4,11)],.012,.010)]]),'bronze','foot.'+q,tint=SI,ang=34)
        M=achse(e,w);l=(e-w).length;S=um(lambda v:L_(.082,.066,v),lambda v:L_(.082,.066,v),-180,180,lambda u:l*.86+.11*max(0,1-abs(abs(u*2-1)-1)/.35),l*.02,0.,M);setz(F,platte(S,36,10,.012,'ou',.013,.012,e.lerp(w,.5),True),'farm.'+q,VI,SI,'ledern');faust2(F,k,LE,'ledern',1.45,J);ring2(F,s,e,.42,.074,'uarm.'+q,.018,.010,LE,'ledern')
    # Sichelklingen
    for k in(-1,1):
        g=griff(F,k);R_=(90,0,0) if k<0 else (-78,0,0);gr='grip.'+('R' if k<0 else 'L');A=[];I=[]
        for t in np.linspace(0,1,11): a=math.radians(L_(205,20,t));A.append((.150+math.cos(a)*.235,.290+math.sin(a)*-.0+.255*math.sin(a)*1.0*(1 if a<math.pi else .9)))
        A=[(-.045,.09),(-.095,.20),(-.110,.33),(-.085,.46),(-.020,.575),(.080,.645),(.215,.655)];I=[(.045,.10),(.015,.205),(-.005,.310),(.006,.415),(.052,.515),(.120,.588),(.222,.650)];K_=lambda P:[tuple(q) for q in spline(P,25)];F.add(g(sichel(K_(A),K_(I),.032,.42),R_),'platte_',gr,tint=(.40,.37,.48),ang=30);F.add(g(leiste([(x-.002,0,z) for x,z in A],[(-1,0,0),(-1,0,0),(-1,0,0),(-1,0,.4),(-.7,0,.8),(-.3,0,1),(0,0,1)],.009,.010),R_),'glut',gr,tint=LI,ang=34)
        F.add(g(join(lathe([(.020,.055),(.048,.066),(.052,.085),(.044,.104),(.020,.110)],12),tr(lathe([(.034,-.012),(.050,-.012),(.050,.012),(.034,.012),(.034,-.012)],20),(0,0,-.150),(90,0,0))),R_),'bronze',gr,tint=SI,ang=40);F.add(g(lathe([(0,-.11),(.023,-.11),(.027,0),(.024,.08),(0,.08)],12,n=8),R_),'ledern',gr,tint=SC)
    return F
JM=dict(hip=(.100,0,.80),knee=(.120,-.02,.46),ank=(.135,.02,.12),toe=(.150,-.16,.04),sh=(.225,.0,1.330),el=(.360,.030,1.060),wr=(.440,-.090,.850),ha=(.458,-.130,.760))
def magier():
    """Sternenmeister: breiter Kegel. Riesiger Sternenhut über den Augen, weißer Rauschebart, Glockenärmel, goldener Planetenring am Rücken, Mondstab"""
    F=Kl('magier',.99);J=JM;rig(F,J);BL=(.030,.150,.620);HB=(.84,.78,.64);NA=(.016,.050,.260);G=HGOLD;LI=(.05,.62,1.);HO=(.135,.062,.030);WE=((.52,.55,.66),(.72,.75,.82),(.86,.88,.92));HA=(.80,.44,.29);c=Vector((0,-.055,1.555))
    K=rumpf2(.80,1.05,1.10);K.P;n_=K.netz(1);n_.transform(Matrix.Translation((0,0,-.12)));wr=lambda p:rumpf_w(Vector((p.x,p.y,p.z+.10)));F.add(n_,'tuch','chest',tint=NA,wf=wr,ang=75)
    # Kopf: Nase, Brauen, Bart; Augen leuchten im Schatten der Krempe
    F.add(tr(sph(.122,1,1.02,1.08,24,16),c),'hautm','head',tintf=lambda p:tuple(Vector(HA).lerp(Vector((.16,.075,.070)),glatt(c.z+.020,c.z+.085,p.z))),ang=80);N_=Ton((-.07,-.29,1.45),(.07,-.09,1.62),.0036);N_.plus(ell(c+Vector((0,-.148,-.004)),(.041,.044,.038)),0).beide(lambda k:ell(c+Vector((k*.030,-.128,-.012)),(.022,.024,.020)),.016).plus(seil_([c+Vector((0,-.115,.040)),c+Vector((0,-.135,.012))],[.018,.024]),.03);F.add(N_.netz(1),'hautm','head',tint=(.90,.42,.28),ang=80);F.add(join(*[tr(sph(.026,1,.8,1,14,10),c+Vector((k*.074,-.088,-.014))) for k in(1,-1)]),'hautm','head',tint=(.88,.42,.29));augen(F,.050,c.y-.112,c.z+.036,.021,.017,LI,6)
    w=kopf_w(1.50,1.24);L={0:[],1:[],2:[]}
    for i,(x,l,f,b) in enumerate(((0,.500,1,.062),(.048,.430,0,.052),(-.048,.440,0,.052),(.086,.340,1,.048),(-.086,.330,1,.048),(.118,.235,0,.042),(-.118,.235,0,.042))):
        s=1 if x>=0 else -1;o=c+Vector((x*.85,-.085+abs(x)*.55,-.055));L[f].append(busch([o,o+Vector((x*.45,-.050,-l*.28)),o+Vector((x*.40,-.075,-l*.56)),o+Vector((x*.05+s*.012,-.085,-l*.82)),o+Vector((-x*.25+s*.045*(i%3-1),-.120,-l))],b,.62,n=20,res=12,up=(0,-1,0)))
    for k in(1,-1):
        L[2].append(busch([c+Vector((k*.004,-.150,-.040)),c+Vector((k*.052,-.166,-.052)),c+Vector((k*.108,-.140,-.086)),c+Vector((k*.150,-.108,-.082)),c+Vector((k*.172,-.090,-.040))],.034,.75,n=20,res=12));L[2].append(busch([c+Vector((k*.018,-.120,.052)),c+Vector((k*.050,-.134,.066)),c+Vector((k*.092,-.120,.076)),c+Vector((k*.128,-.094,.066)),c+Vector((k*.160,-.075,.036))],.021,.8,n=16,res=10))
        for j,(l,b) in enumerate(((.26,.050),(.21,.044))): o=c+Vector((k*(.100-.02*j),.010+.055*j,.030));L[j].append(busch([o,o+Vector((k*.035,.02,-l*.3)),o+Vector((k*.045,.035,-l*.6)),o+Vector((k*.040,.04,-l*.85)),o+Vector((k*.060,.055,-l))],b,.5,up=(k,0,0)))
    for f,X in L.items(): F.add(join(*X),'fell','head',tint=WE[f],wf=w,ang=80,dec=1.1)
    # Hut: riesige Krempe, geknickte Spitze mit Stern
    M=lambda b_:tr(b_,c+Vector((0,.018,.085)),(-9,0,0));Kr=lambda u,v:(lambda a:Vector((math.sin(a)*L_(.118,.440,v),-math.cos(a)*L_(.122,.400,v),.010+.045*math.sin(v*2.2)-.085*v**2*(1-.75*math.cos(2*a))+.020*v*math.sin(3*a+.6))))(math.radians(L_(-180,180,u)));p1,r1=platte(Kr,64,10,.026,'u',.026,.022,Vector((0,0,-1)),True);F.add(M(p1),'tuch','head',tint=BL,ang=70);F.add(M(r1),'bronze','head',tint=G,ang=34)
    HP=[(0,0,-.01),(0,.006,.12),(.004,.030,.27),(.022,.100,.420),(.060,.215,.505),(.105,.330,.470),(.130,.390,.370)];HR=[.142,.130,.098,.072,.054,.034,.010];HT=Ton((-.24,-.24,-.03),(.34,.50,.66),.0068);HT.plus(seil_(HP,HR),0).minus(quader((0,0,-.16),(1,1,.30),0),.004).drauf(lambda P:.0080*np.sin(P[...,2]*30+P[...,1]*22+P[...,0]*8)*(P[...,2]>.15));h=HT.netz(1);HV=flaeche(h);F.add(M(h),'tuch','head',tint=BL,ang=75)
    W=np.linspace(-math.pi,math.pi,41)[:-1];F.add(M(leiste([(math.sin(a)*.146,-math.cos(a)*.146,.062) for a in W],[(math.sin(a),-math.cos(a),.10) for a in W],.040,.016,True)),'bronze','head',tint=G,ang=34);A,B=raute((0,-.168,.075),(0,-1,.05),.090,.115,.036,rand=.016);F.add(M(A),'glut','head',tint=LI,ang=25);F.add(M(B),'bronze','head',tint=G,ang=34);S_=[]
    for a,z,q in((38,.20,.030),(-42,.255,.024),(95,.165,.022),(-100,.18,.028),(150,.235,.032),(205,.165,.024),(20,.335,.020)):
        a=math.radians(a);d=Vector((math.sin(a),-math.cos(a),0));p,n=aufprall(HV,Vector((0,.04,z))+d*.5,-d)
        if p: S_.append(richte(stern(q,.012),p,n if n.dot(d)>0 else -n))
    F.add(M(join(*S_)),'bronze','head',tint=(.78,.48,.13),ang=30);F.add(M(tr(stern(.066,.030,5,.5),(.132,.395,.300),(0,10,60))),'glut','head',tint=LI,ang=25);F.add(M(tube([(.130,.388,.375),(.132,.394,.345)],[.007,.007],n=4,res=6)),'bronze','head',tint=G)
    # Robe: Glocke mit offener Front, helles Untergewand
    # wb gilt nur für den Rock ab zo=1.03 abwärts (oberster Rand liegt unter der Schärpe am Becken); das Oberteil ist ein eigenes Netz mit rumpf_w
    R0=lambda v:.200+.225*v**1.25;R1=lambda v:.180+.215*v**1.25;zo,zu=1.030,.055;fa=lambda S,am:(lambda u,v:(lambda p,a:Vector((p.x*(1+am*v*math.sin(a*7)),p.y*(1+am*v*math.sin(a*7)),p.z)))(S(u,v),math.atan2(S(u,v).x,-S(u,v).y)))
    def wb(c): t=glatt(.98,.62,c.z)*.62;l=glatt(-.10,.10,c.x);u=glatt(.60,.25,c.z)*.45;return {'pelvis':1-t,'thigh.L':t*l*(1-u),'thigh.R':t*(1-l)*(1-u),'shin.L':t*l*u,'shin.R':t*(1-l)*u}
    p,_=platte(fa(um(lambda v:R0(v)-.022,lambda v:R1(v)-.022,-44,44,zo,zu+.010),.0),24,24,.014,'u',.010,.010,Vector((0,0,.5)));F.add(p,'tuch','pelvis',tint=HB,wf=wb,ang=70);S=fa(um(R0,R1,26,334,zo,zu),.040);setz(F,platte(S,90,26,.018,'lru',.024,.020,Vector((0,0,.5))),'pelvis',BL,G,'tuch',wf=wb);T_=[]
    for i,u in enumerate(np.linspace(.07,.93,11)): p=S(u,.80-.10*(i%2));n=Vector((p.x,p.y,.10)).normalized();T_.append(richte(stern(.046 if i%2 else .034,.016),p+n*.012,n))
    F.add(join(*T_),'bronze','pelvis',tint=(.78,.48,.13),wf=wb,ang=30);F.add(leiste([S(u,.915) for u in np.linspace(.015,.985,60)],[Vector((S(u,.915).x,S(u,.915).y,0)) for u in np.linspace(.015,.985,60)],.010,.016),'bronze','pelvis',tint=G,wf=wb,ang=34)
    # Brustteil und Schärpe
    T=rumpf2(.80,1.05,1.10);T.d-=.022;T.minus(quader((0,0,.86),(2,2,.56),0),.01).minus(ell((0,0,1.70),(.13,.12,.17)),.01).beide(lambda k:ell((k*.30,0,1.45),(.09,.20,.16)),.012,True);n_=T.netz(1);n_.transform(Matrix.Translation((0,0,-.12)));F.add(n_,'tuch','chest',tint=BL,wf=wr,ang=70);guertel2(F,.212,.190,1.020,.0,.046,.030,(.40,.020,.030),'tuch',cy=-.004)
    # Buch am Gürtel, kleine Flasche
    F.add(tr(join(box(.070,.175,.215,.012,2)),(.262,-.075,.850),(0,-12,18)),'ledern','pelvis',tint=(.30,.040,.030),ang=50);F.add(tr(box(.050,.165,.198,.004,1),(.262,-.087,.850),(0,-12,18)),'elfen','pelvis',tint=(.80,.70,.50),ang=50);F.add(tr(join(leiste([(.0,-.092,-.03),(0,.09,-.03)],[(1,0,0)]*2,.014,.044),tr(stern(.040,.018),(.042,0,.040),(0,0,90))),(.262,-.075,.850),(0,-12,18)),'bronze','pelvis',tint=G,ang=34)
    for k in(1,-1):
        q='L' if k>0 else 'R';s,e,w_=[Vector(paar(J[x],k)) for x in('sh','el','wr')];bein2(F,k,tint=NA,J=J,r=(.098,.076,.080,.060));stiefel2(F,k,HO,G,'ledern',J,1.10,stulp=False,kappe=False);T=Ton((min(k*.10,k*.52),-.24,.80),(max(k*.10,k*.52),.24,1.52),.0080);T.plus(seil_([s-Vector((k*.08,0,-.02)),s,s.lerp(e,.55),e,e.lerp(w_,.5)],[.105,.118,.108,.098,.090]),0);T.drauf(lambda P:.004*np.sin(P[...,2]*48+P[...,1]*20));F.add(T.netz(1),'tuch','uarm.'+q,tint=BL,wf=arm_w(k,J),ang=75);D=achse(e,w_);l=(e-w_).length
        S=um(lambda v:.098+.100*v**1.35,lambda v:.098+.100*v**1.35,-180,180,l*1.0,lambda u:-.045-.150*(.5-.5*math.cos((u*2-1)*math.pi)),0.,D);setz(F,platte(S,40,14,.016,'u',.026,.020,e.lerp(w_,.5),True),'farm.'+q,BL,G,'tuch');S2=um(lambda v:.080+.095*v**1.35,lambda v:.080+.095*v**1.35,-180,180,l*.8,lambda u:-.030-.130*(.5-.5*math.cos((u*2-1)*math.pi)),0.,D);F.add(platte(S2,32,8,.010,'u',.01,.01,e.lerp(w_,.5),True)[0],'tuch','farm.'+q,tint=HB);haende(F,k,J,HA,'hautm',1.75,offen=k>0);ring2(F,e,w_,.98,.062,'farm.'+q,.018,.012,G)
        schulter2(F,k,NA,G,'tuch',J,(.170,.185,.150),36,.05,.020,.017,hoch=.004)
    # Planetenring am Rücken
    z0,y0,R_=1.215,.285,.310;kr=lambda r,b,d,rot:tr(leiste([(math.sin(a)*r,0,math.cos(a)*r) for a in W],[(math.sin(a),0,math.cos(a)) for a in W],b,d,True),(0,y0,z0),rot);F.add(join(kr(R_,.026,.022,(-8,0,0)),kr(R_*.70,.016,.014,(-8,0,58)),tube([(0,.12,z0-.02),(0,y0,z0)],[.030,.022],n=5,res=10),tr(lathe([(0,.03),(.05,.024),(.066,.0),(.05,-.024),(0,-.03)],16),(0,y0-.03,z0),(90,0,0))),'bronze','chest',tint=G,ang=34);PL=[]
    for a,q in((-55,.052),(40,.040),(128,.060),(-140,.034)): a=math.radians(a);PL.append((Vector((math.sin(a)*R_,y0-math.cos(a)*R_*math.sin(math.radians(8))*-1,z0+math.cos(a)*R_)),q))
    F.add(join(*[tr(sph(q,1,1,1,18,12),p) for p,q in PL[::2]]),'glut','chest',tint=LI);F.add(join(*[tr(sph(q,1,1,1,18,12),p) for p,q in PL[1::2]]),'bronze','chest',tint=(.62,.17,.055));F.add(tr(sph(.075,1,1,1,20,14),(0,y0+.01,z0)),'glut','chest',tint=LI)
    # Mondstab
    g=griff(F);gr='grip.R';F.add(g(tube([(0,0,-.72),(.012,0,-.35),(-.006,0,.05),(.010,0,.36),(0,0,.58)],[.022,.028,.025,.029,.036],n=26,res=12)),'ledern',gr,tint=HO);F.add(g(sichel([(math.sin(a)*.205,.815-math.cos(a)*.205) for a in np.linspace(-2.62,2.62,31)],[(math.sin(a)*.145,.838-math.cos(a)*.150) for a in np.linspace(-2.50,2.50,31)],.062)),'bronze',gr,tint=G,ang=34);F.add(g(join(*[lathe([(.026,z-.030),(.050,z-.018),(.050,z+.018),(.026,z+.030)],14) for z in(.58,.20,-.16)],tr(lathe([(0,-.09),(.026,-.05),(.038,-.01),(.026,.04)],10),(0,0,-.70)))),'bronze',gr,tint=G,ang=34);F.add(g(join(stern(.135,.060,4,.42),tr(stern(.080,.050,4,.45),(0,0,0),(0,45,0)))),'glut',gr,tint=LI,ang=25) if 0 else F.add(g(join(tr(stern(.135,.064,4,.42),(0,0,.865)),tr(stern(.082,.054,4,.48),(0,0,.865),(0,45,0)))),'glut',gr,tint=LI,ang=25);return F
KL_=dict(tank=tank,kaempfer=kaempfer,assassine=assassine,magier=magier)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in KL_] or KL_: reset();fertig(KL_[n](),46000,2048,16)
