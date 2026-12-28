# Gegner der Oberwelt. Jeder hat einen eigenen Umriss und eine eigene Art, sich zu bewegen.
from stil import *
from kit import _bm
from helden import bauen
JF=dict(J,sh=(.19,-.1,1.24),el=(.33,-.02,.98),wr=(.37,-.24,.76),ha=(.375,-.32,.66),knee=(.15,-.14,.5),hip=(.1,.05,.84),ank=(.13,.05,.1),toe=(.14,-.12,.03))
@eigen(licht=(1.,.12,.10),PFLAUME=(.62,.09,.07),BRAUN=(.86,.82,.76),AUBERGINE=(.50,.15,.13),CREME=(.90,.87,.82),GREIGE=(.78,.74,.70),GRAU=(.60,.57,.56),MESSING=(.62,.64,.68))
def fledder():
    """Albino-Fledermaus, weißes Fell und rote Haut: riesige Ohren, Flughaut zwischen Arm und Hüfte, geduckt und schnell"""
    F=Fig('fledder',1.);m=dict(pelvis=((0,.05,.86),(0,.03,.97)),spine=((0,.03,.97),(0,0,1.1)),chest=((0,0,1.1),(0,-.1,1.28)),neck=((0,-.12,1.28),(0,-.2,1.33)),head=((0,-.2,1.33),(0,-.28,1.5)),jaw=((0,-.2,1.35),(0,-.36,1.28)));rig(F,kiefer=True,J=JF,mitte=m);B=mix(PFLAUME,BRAUN,.97);D=AUBERGINE
    F.add(fuse([tr(sph(.12,1.05,.95,1.),(0,.03,.92)),tr(sph(.15,1.12,.95,1.05),(0,-.04,1.13),(24,0,0)),tr(sph(.08),(0,-.13,1.26)),tube([(0,-.1,1.24),(0,-.18,1.32),(0,-.25,1.4)],[.09,.075,.07],n=6)],.018,3,.6),'feder','chest',tint=B,soft=['pelvis','spine','chest','neck'],ang=70)
    L=Laub([B,mix(B,GRAU,.5),CREME],3)
    for z,y,rx,ry,n,l in((1.27,-.1,.14,.12,14,.17),(1.19,-.06,.17,.155,16,.17),(1.1,-.01,.165,.15,15,.17),(1.0,.02,.14,.13,14,.17)): ring(L,(0,y,z),rx,ry,n,l,.05,.42,ver=(z*37)%1)
    L.in_(F,'chest',soft=['spine','chest']);L=Laub([CREME,GREIGE],5);ring(L,(0,-.13,1.3),.115,.1,13,.16,.044,.7);L.in_(F,'neck',soft=['neck','chest'])
    # Kopf: kurze Schnauze, Blattnase, Ohren
    o=V(0,-.27,1.42);F.add(fuse([tr(sph(.09,1.02,1.05,.92),o),tr(sph(.055,1.05,1.1,.8),o+V(0,-.075,-.03)),tr(sph(.04,1.5,.8,.7),o+V(0,-.05,.035))],.012,4,.6),'feder','head',tint=B,ang=70);auge(F,(.046,o.y-.085,o.z+.018),.0165,None,li=(1.,.35,.12));F.add(join(leg(blatt(.085,.024,.014,.0),o+V(0,-.13,-.03),(0,-.15,1),(0,-1,0)),*[tr(sph(.012,1,.7,.8,8,6),o+V(k*.014,-.135,-.03)) for k in(-1,1)]),'schale','head',tint=mix(PFLAUME,CREME,.25))
    for k in(-1,1):
        q=o+V(k*.05,.02,.055);F.add(leg(blatt(.36,.092,.026,-.16,.45,6),q,(k*.55,.12,1),(k*.12,-1,.1)),'schale','head',tint=D,ang=30);F.add(leg(blatt(.28,.058,.02,-.15,.45,6),q+V(k*.02,-.022,.03),(k*.55,.12,1),(k*.12,-1,.1)),'feder','head',tint=mix(PFLAUME,CREME,.35),ang=30);F.add(join(reif(q+V(k*.075,.015,.13),.035,.006,.008,rot=(8,k*28,0),seg=12) if 0 else tr(lathe([(.02,-.004),(.028,-.004),(.028,.004),(.02,.004),(.02,-.004)],12),q+V(k*.135,.0,.1),(0,90,20))),'metall','head',tint=MESSING)
    L=Laub([mix(B,GRAU,.5),B],7);ring(L,o+V(0,.03,.04),.075,.06,9,.13,.036,.6,70,290);L.in_(F,'head');F.add(fuse([tube([o+V(k*.05,.0,-.05),o+V(k*.035,-.07,-.085),o+V(0,-.105,-.085)],[.018,.017,.016],n=8) for k in(-1,1)],.008,2,.6),'feder','jaw',tint=B,ang=70);F.add(tr(sph(.045,1,1.2,.5,10,7),o+V(0,-.05,-.058)),'schale','head',tint=(.09,.01,.02))
    F.add(join(*[tube([o+V(k*x,-.118+x*2,-.045),o+V(k*x,-.122+x*2,-.075),o+V(k*x*.95,-.112+x*2,-.075-l)],[.008,.007,.001],n=5,res=6) for k in(-1,1) for x,l in((.03,.045),(.012,.012))]),'bein','head',tint=CREME)
    # Arme mit Flughaut
    F.pairadd(lambda:join(glied(JF['sh'],JF['el'],.045,.034),gelenk(JF['el'],.04)),'schale','uarm',tint=D);F.pairadd(lambda:glied(JF['el'],JF['wr'],.036,.03,1.25),'schale','farm',tint=D)
    def haut():
        P=[[V(.2,-.06,1.2),V(.14,.02,1.08),V(.13,.05,.95),V(.13,.06,.82)],[V(.27,-.03,1.09),V(.25,.07,.98),V(.24,.12,.86),V(.21,.14,.72)],[V(.33,.0,.98),V(.36,.12,.88),V(.36,.18,.78),V(.31,.17,.62)],[V(.35,-.11,.87),V(.4,.05,.78),V(.41,.13,.68),V(.37,.12,.55)],[V(.37,-.24,.75),V(.42,-.08,.68),V(.43,.02,.6),V(.4,-.0,.5)]]
        vs=[];m=7
        for r in P: vs+=[V(*p) for p in spline(r,m)]
        for i in range(5): vs[i*m+m-1].z+=.05 if i%2 else -.02
        return solid(subsurf(_bm(vs,[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(4) for j in range(m-1)]),1),.008)
    F.pairadd(haut,'schale','uarm',tint=PFLAUME,soft=['uarm.L','farm.L','chest'],ang=60)
    def finger():
        x,y,z=JF['ha'];L=[tr(sph(.034,1,.9,1.2,8,6),(x,y+.05,z+.07))]
        for i in range(3): e=(i-1)*.034;L.append(tube([(x+e*.6,y+.04,z+.05),(x+e,y-.03,z+.0),(x+e*1.2,y-.045,z-.07)],[.018,.0155,.012],n=7,res=7))
        return join(*L)
    F.pairadd(finger,'schale','hand',tint=D,ang=70);F.pairadd(lambda:join(*[tube([(JF['ha'][0]+(i-1)*.041,JF['ha'][1]-.045,JF['ha'][2]-.065),(JF['ha'][0]+(i-1)*.043,JF['ha'][1]-.04,JF['ha'][2]-.12),(JF['ha'][0]+(i-1)*.043,JF['ha'][1]+.01,JF['ha'][2]-.18)],[.0125,.01,.001],n=7,res=6) for i in range(3)]),'bein','hand',tint=CREME)
    F.pairadd(lambda:join(glied(JF['hip'],JF['knee'],.075,.045),gelenk(JF['knee'],.046)),'feder','thigh',tint=B);F.pairadd(lambda:glied(JF['knee'],JF['ank'],.044,.03,1.2),'schale','shin',tint=D);F.pairadd(lambda:kralle_fuss(JF,1.),'schale','foot',tint=D)
    for q,k in(('L',1),('R',-1)): L=Laub([B,GREIGE],9);ring(L,(k*.12,.0,.74),.08,.09,9,.16,.046,.35,runter=(k*.1,-.5,-1));L.in_(F,'thigh.'+q)
    return F
def spinnenrig(F,A,k=1.):
    """acht Beine: A = [(winkel, hüfte, knie(raus,hoch), knöchel(raus,hoch), fuß)]"""
    F.bone('root',None,(0,0,0),(0,0,.1));F.bone('body','root',(0,0,.42*k),(0,-.3*k,.42*k));F.bone('abd','body',(0,.2*k,.5*k),(0,.7*k,.6*k))
    for i,w in enumerate(A):
        for q,s in(('L',1),('R',-1)):
            a=math.radians(w);d=V(math.cos(a)*0+math.sin(math.radians(w))*s,-math.cos(math.radians(w)),0)
            P=[V(0,-.02,.42)*k+d*.14*k,V(0,0,.86)*k+d*.42*k,V(0,0,.34)*k+d*.78*k,d*.98*k];F.bone(f'la{i}{q}','body',P[0],P[1]);F.bone(f'lb{i}{q}',f'la{i}{q}',P[1],P[2]);F.bone(f'lc{i}{q}',f'lb{i}{q}',P[2],P[3])
    for q,s in(('L',1),('R',-1)): F.bone('fang'+q,'body',(s*.06*k,-.24*k,.42*k),(s*.05*k,-.32*k,.28*k));F.bone('palp'+q,'body',(s*.1*k,-.22*k,.4*k),(s*.14*k,-.4*k,.3*k))
def bein_spinne(F,i,q,r,k,farbe,g,blatt_=None):
    P=[F.bones[f'l{c}{i}{q}'][1:] for c in 'abc'];F.add(join(glied(*P[0],r*1.1,r*.95),gelenk(P[0][1],r*1.12,u=10)),'schale',f'la{i}{q}',tint=farbe);F.add(join(glied(*P[1],r*.95,r*.7),gelenk(P[1][1],r*.85,u=10)),'schale',f'lb{i}{q}',tint=farbe)
    a,b=P[2];F.add(tube([a,a.lerp(b,.5),b],[r*.72,r*.5,.003],n=6,res=8),'schale',f'lc{i}{q}',tint=farbe);m=P[1][0].lerp(P[1][1],.5);d=(P[1][1]-P[1][0]).normalized()
    F.add(tr(lathe([(r*.8,-r*.5),(r*1.05,-r*.45),(r*1.05,r*.45),(r*.8,r*.5)],12),m,tuple(math.degrees(v) for v in d.to_track_quat('Z','Y').to_euler())),'metall',f'lb{i}{q}',tint=g)
    if blatt_: L=Laub(blatt_,i+7);ring(L,P[0][0].lerp(P[0][1],.72),r*.8,r*.8,7,r*4.4,r*1.25,.5,runter=(P[0][0]-P[0][1]));L.in_(F,f'la{i}{q}')
@eigen(licht=(1.,.85,.10),AUBERGINE=(.80,.44,.015),BRAUN=(.36,.012,.012),OCKER=(.50,.03,.015),MESSING=(.02,.018,.02),PFLAUME=(.02,.018,.02),DUNKEL=(.03,.01,.01),CREME=(.03,.025,.03))
def spinnling():
    """Wespengelbe Jungspinne: kirschroter Tropfen-Hinterleib mit Warnmuster, Eikokons und vier Augen"""
    F=Fig('spinnling',.62);spinnenrig(F,(38,72,108,146));N=mix(BRAUN,OCKER,.3);M=lambda b:tr(b,(0,.40,.66),(-24,0,0))
    b=sph(.30,1.,1.28,.95,26,18)
    for v in b.verts: k=1-.32*max(0,v.co.y/.38);v.co.x*=k;v.co.z*=k
    F.add(M(b),'schale','abd',tint=N);F.add(tube([(0,.04,.47),(0,.12,.52),(0,.18,.57)],[.06,.04,.06],n=6,res=10),'schale','abd',tint=PFLAUME)
    # Warnmuster: Bänder und Zacken auf dem Rücken
    for i,(y,r) in enumerate(((-.2,.262),(-.03,.300),(.15,.262),(.28,.155))): F.add(M(tr(lathe([(r-.02,-.028),(r+.006,-.022),(r+.012,0),(r+.006,.022),(r-.02,.028)],26,1.,.95),(0,y,0),(90,0,0))),'schale','abd',tint=AUBERGINE if i%2 else PFLAUME)
    F.add(M(join(*[tr(lathe([(.034,0),(.024,.05),(.001,.12)],8),(math.sin(a)*.2,y,math.cos(a)*.24),(0,math.degrees(a),0)) for y,n in((-.12,3),(.07,3)) for a in np.linspace(-.8,.8,n)])),'bein','abd',tint=AUBERGINE);L=Laub([PFLAUME,AUBERGINE],4)
    for i in range(3): ring(L,(0,.62+.03*i,.77+.02*i),.10-.03*i,.10-.03*i,8,.17,.032,.6,runter=(0,1,.35))
    L.in_(F,'abd');F.add(join(*[tr(sph(.06,1,1,1.25,10,7),(k*x,y,z),(20,k*14,0)) for k,x,y,z in((1,.17,.62,.52),(-1,.18,.60,.54),(1,.05,.70,.50))]),'stoff','abd',tint=(.86,.84,.78))
    F.add(join(tr(sph(.15,1.05,1.15,.82,16,11),(0,-.05,.45)),tr(sph(.105,1.05,1,.9,14,9),(0,-.2,.47))),'schale','body',tint=AUBERGINE);F.add(join(*[tr(reif((0,0,0),.142-.014*i,.010,.012,seg=18),(0,.04-.07*i,.455),(90,0,0)) for i in range(2)]),'schale','body',tint=MESSING);L=Laub([PFLAUME,N],6);ring(L,(0,-.1,.55),.075,.075,8,.13,.032,.9,60,300);L.in_(F,'body')
    for x,z,r in((.047,.505,.036),(.093,.485,.022),(.028,.565,.020)): auge(F,(x,-.285+abs(x)*.6+(z-.5)*.9*(z>.5),z),r,PFLAUME if r>.03 else None,li=(1.,.35,.12),bone='body')
    for q,s in(('L',1),('R',-1)): F.add(tube([(s*.05,-.26,.43),(s*.075,-.34,.37),(s*.055,-.37,.28),(s*.02,-.34,.21)],[.034,.031,.020,.001],n=11,res=8),'bein','fang'+q,tint=CREME);F.add(tube([(s*.1,-.22,.4),(s*.15,-.34,.42),(s*.14,-.42,.3)],[.022,.022,.012],n=8,res=6),'schale','palp'+q,tint=PFLAUME)
    for i in range(4):
        for q in 'LR': bein_spinne(F,i,q,.036,1,AUBERGINE,MESSING)
    return F
def robe(F,T,S,u=.31):
    def r():
        b=lathe([(.14,1.06),(.16,.95),(.205,.6),(.26,.25),(u,.04)],45,1.05,.92,0,360,0,18)
        for v in b.verts: a=math.atan2(v.co.x,-v.co.y);t=max(0,1-v.co.z);k=1+t*.09*math.sin(a*9);v.co.x*=k;v.co.y*=k
        return solid(b,.01)
    def wf(c): t=max(0,min(1,(1.02-c.z)/.9));s=max(0,min(1,c.x*4+.5));return {'pelvis':1.02-t*.62,'thigh.L':t*.42*s,'thigh.R':t*.42*(1-s),'shin.L':t*t*.26*s,'shin.R':t*t*.26*(1-s)}
    F.add(r(),'stoff','pelvis',tint=T,ang=70,wf=wf,tintf=lambda c:(1,1,1) if c.z>.115 else tuple(a/max(b,.01) for a,b in zip(S,T)));return wf
@eigen(licht=(.25,.75,1.),PFLAUME=(.035,.16,.42),BRAUN=(.86,.86,.85),GREIGE=(.70,.71,.74),DUNKEL=(.16,.17,.21),CREME=(.90,.90,.88),NACHT=(.62,.63,.66),AUBERGINE=(.02,.05,.13),OCKER=(.10,.10,.12),MESSING=(.68,.71,.78))
def eulmagus():
    """Schnee-Eule als Eismagier in Blau und Silber: runder Gesichtsschleier, Robe, Runenbuch und Kristallstab"""
    F=Fig('eulmagus',1.);rig(F,umhang=True,kiefer=False);T=PFLAUME;B=mix(BRAUN,GREIGE,.35);robe(F,T,CREME)
    F.add(tr(lathe([(.14,1.0),(.155,1.12),(.18,1.28),(.17,1.4),(.09,1.49)],24,1.06,.84,0,360,0,12),(0,.01,0)),'stoff','chest',tint=T,ang=60);L=Laub([CREME,GREIGE,CREME],3);ring(L,(0,0,1.36),.18,.15,17,.2,.052,.4);ring(L,(0,0,1.43),.15,.13,15,.18,.05,.62,ver=.5);L.in_(F,'chest')
    F.add(tr(bahn(.055,.075,.8,zack=.15),(0,-.185,1.12),(-6,0,0)),'stoff','pelvis',tint=NACHT,wf=lambda c:{'chest':1} if c.z>1.08 else {'pelvis':max(.2,(c.z-.3)*1.4),'thigh.L':.2,'thigh.R':.2});F.add(tr(borte(.055,.075,.8,.15),(0,-.185,1.12),(-6,0,0)),'feder','pelvis',tint=CREME,wf=lambda c:{'chest':1} if c.z>1.08 else {'pelvis':max(.2,(c.z-.3)*1.4),'thigh.L':.2,'thigh.R':.2});F.add(tr(tr(mond(.045,.016),(0,0,0),(0,-90,0)),(0,-.225,.6)),'metall','pelvis',tint=MESSING)
    # Kopf
    z=1.67;F.add(join(tr(sph(.135,1.08,.98,1.,18,13),(0,0,z))),'feder','head',tint=B);
    for k in(-1,1):
        L=Laub([CREME,GREIGE],5+k);c=V(k*.058,-.105,z+.012)
        for i in range(13): a=i/13*2*math.pi;d=V(math.cos(a),0,math.sin(a));L.add(c+d*.035,d+V(0,.22+.25*max(0,k*d.x),0),(0,-1,0),.088,.026)
        L.in_(F,'head');L=Laub([B,DUNKEL],8);
        for i in range(4): L.add((k*(.06+.012*i),-.08+.03*i,z+.105),(k*(.5+.1*i),.1+.1*i,1),(k*-.2,-1,0),.19-.02*i,.032)
        L.in_(F,'head')
    auge(F,(.058,-.125,z+.012),.03,AUBERGINE,li=(1.,.42,.16),dreh=(0,0,8));F.add(tube([(0,-.13,z+.005),(0,-.175,z-.02),(0,-.165,z-.06)],[(.022,.02),(.018,.018),.001],n=8,res=8),'bein','head',tint=OCKER)
    L=Laub([B,DUNKEL,B],9);ring(L,(0,0,z+.03),.125,.115,12,.16,.05,.4,60,300);ring(L,(0,0,z-.05),.12,.115,12,.17,.05,.6,50,310,ver=.5);ring(L,(0,.01,z+.1),.075,.075,8,.14,.045,.55,70,290);L.in_(F,'head')
    def arm(): return solid(tube([(.2,.01,1.43),(.25,.02,1.25),(.272,.03,1.14),(.295,.0,1.0),(.312,-.03,.86)],[.078,.07,.068,.085,.12],n=17,res=16,cap=False),.009)
    F.pairadd(lambda:tr(sph(.088,1.05,1,.9,14,10),(.198,.01,1.425)),'stoff','uarm',tint=T);F.add(tube([(0,.0,1.42),(0,0,1.6)],[.085,.09],n=4,res=14),'feder','neck',tint=B);L=Laub([CREME,B],15);ring(L,(0,0,1.53),.115,.105,14,.15,.045,.75);L.in_(F,'neck')
    for p in F.parts:
        if p['bone']=='head': tr(p['bm'],(0,.01,1.55*(1-1.22)),(0,0,0),1.22)
    F.pairadd(arm,'stoff','uarm',tint=T,soft=['uarm.L','farm.L'],ang=70);F.pairadd(lambda:tube([(.311,-.028,.872),(.313,-.032,.852)],[.126,.128],n=3,res=18,cap=False),'feder','farm',tint=CREME);F.pairadd(lambda:hand(g=1.),'schale','hand',tint=OCKER,ang=60);F.pairadd(lambda:kralle_fuss(g=1.),'schale','foot',tint=OCKER)
    # Kristallstab rechts, Runenbuch links
    kr=lambda l,r:lathe([(.001,0),(r,l*.32),(r*.8,l*.62),(.001,l)],6,n=0);s=[(tube([(0,0,-.72),(0,0,.0),(0,0,.58)],[.013,.016,.015],n=5,res=9),'holz',DUNKEL,60),(join(*[tube([(math.sin(a)*.014,-math.cos(a)*.014,.54),(math.sin(a)*.085,-math.cos(a)*.085,.63),(math.sin(a)*.09,-math.cos(a)*.09,.74),(math.sin(a)*.04,-math.cos(a)*.04,.84)],[.014,.013,.010,.002],n=12,res=7) for a in(0,2.09,4.19)],reif((0,0,.54),.015,.028,.014,seg=12),reif((0,0,-.66),.013,.03,.008,seg=12)),'metall',MESSING,40),(join(tr(kr(.30,.055),(0,0,.60)),tr(kr(.14,.026),(.04,0,.60),(0,24,0)),tr(kr(.14,.026),(-.03,.03,.60),(-20,-20,0))),'licht',(.30,.75,1.),25)];halte(F,s)
    F.add(join(*[tr(box(.15,.022,.24,.006,1),(.315+k*.07,-.1,.86),(0,0,k*16)) for k in(-1,1)]),'leder','grip.L',tint=NACHT);F.add(join(*[tr(box(.135,.02,.22),(.315+k*.066,-.114,.86),(0,0,k*16)) for k in(-1,1)]),'feder','grip.L',tint=CREME);ru=[]
    for k in(-1,1):
        for P in(((-.03,.05),(.0,.085),(.03,.05),(0,.015),(-.03,.05)),((0,.0),(0,-.07)),((-.03,-.03),(.03,-.05))): ru.append(tr(tube([(x,0,z) for x,z in P],.0045,n=len(P)*2,res=5,up=(0,1,0)),(.315+k*.066,-.127,.86),(0,0,k*16)))
    F.add(join(*ru),'licht','grip.L',tint=(.25,.70,1.),wear=0);return F
JG=dict(J,sh=(.3,.01,1.4),el=(.39,.03,1.1),wr=(.43,-.03,.84),ha=(.435,-.05,.75),hip=(.15,0,.86),knee=(.17,-.02,.47),ank=(.17,.02,.09),toe=(.18,-.14,.03))
@eigen(licht=(1.,.16,.04),MESSING=(.55,.36,.14),STAHL=(.34,.35,.39),NACHT=(.05,.055,.075),PFLAUME=(.26,.022,.025),GREIGE=(.13,.12,.12),CREME=(.72,.66,.54),AUBERGINE=(.035,.033,.04),OCKER=(.16,.07,.035))
def raubritter():
    """Raubritter: schwerer dunkler Plattenpanzer, Topfhelm mit glühendem Sehschlitz und rotem Federbusch, Drachenschild, Langschwert, zerfetzter Umhang"""
    F=Fig('raubritter',1.08);rig(F,umhang=True,J=JG);S=STAHL;D=AUBERGINE;K=mix(STAHL,NACHT,.55)
    # Kettenhemd, Brustplatte mit Grat, Bauchreifen
    F.add(tr(lathe([(.17,.84),(.19,.95),(.20,1.08),(.245,1.28),(.22,1.42),(.10,1.5)],26,1.06,.86),(0,0,0)),'schale','chest',tint=D,wf=lambda c:{'chest':1} if c.z>1.15 else {'chest':.4,'spine':.4,'pelvis':.2})
    br=lathe([(.215,1.10),(.245,1.16),(.272,1.28),(.255,1.38),(.17,1.46),(.13,1.47)],32,1.08,.92)
    for v in br.verts:
        if v.co.y<0: v.co.y-=.045*max(0,1-abs(v.co.x)/.14)
    F.add(solid(br,.014),'metall','chest',tint=S,ang=40);F.add(join(*[tr(lathe([(r-.012,-.036),(r+.010,-.034),(r+.016,.0),(r-.004,.036)],30,1.08,.90),(0,0,z)) for r,z in((.212,1.07),(.206,1.01),(.203,.95))]),'metall','spine',tint=K,ang=40);F.add(join(reif((0,0,1.465),.135,.02,.014,1.08,.92,seg=26),reif((0,0,1.115),.222,.012,.012,1.08,.92,seg=30)),'metall','chest',tint=MESSING)
    w=lambda b,z,k=1:heften(b,sph(.272,1.08,1.06,1.,24,16).copy() if 0 else tr(sph(.272,1.08,1.05,1.,24,16),(0,0,1.28)),(0,-1,z),(0,0,z));F.add(w(join(prism([(-.05,-.06),(0,-.10),(.05,-.06),(.055,.055),(0,.075),(-.055,.055)],.03,.006,1)),1.29),'stoff','chest',tint=PFLAUME)
    # Topfhelm: Kreuz aus Messing, Atemlöcher, Sehschlitz, Federbusch
    h=1.49;he=lathe([(.128,.0),(.140,.05),(.138,.17),(.130,.225),(.105,.262),(.0,.285)],28,.96,1.08)
    for v in he.verts:
        if v.co.y<0: v.co.y-=.030*max(0,1-abs(v.co.x)/.10)*(v.co.z<.25)
    F.add(tr(he,(0,0,h)),'metall','head',tint=S,ang=42);F.add(tr(join(tr(box(.030,.03,.225,.006,1),(0,-.172,.105),(-2,0,0)),*[tr(box(.125,.024,.026,.006,1),(k*.062,-.158,.178),(0,0,k*17)) for k in(-1,1)],*[tr(box(.125,.024,.022,.006,1),(k*.062,-.158,.128),(0,0,k*17)) for k in(-1,1)],reif((0,0,.012),.130,.014,.012,.96,1.10,seg=28),*[tr(sph(.009,u=8,v=5),(math.sin(a)*.138,-math.cos(a)*.150,.225)) for a in np.linspace(1.,5.28,9)]),(0,0,h)),'metall','head',tint=MESSING);F.add(tr(join(*[tr(box(.105,.02,.022),(k*.066,-.153,.153),(0,0,k*17)) for k in(-1,1)]),(0,0,h)),'licht','head',tint=(1.,.16,.04),wear=0);F.add(tr(join(*[tr(sph(.0085,1,.7,1,7,5),(k*(.045+.026*i),-.148+.012*i,.045+.026*j),(0,0,0)) for k in(-1,1) for i in range(3) for j in range(3)]),(0,0,h)),'schale','head',tint=RUSS)
    F.add(tr(lathe([(.022,0),(.034,.02),(.020,.05),(.026,.07)],12),(0,.02,h+.275)),'metall','head',tint=MESSING);L=Laub([PFLAUME,mix(PFLAUME,RUSS,.4),(.42,.05,.04)],4)
    for i in range(9): L.add((0,.02+.006*i,h+.335-.004*i),(.03*(i%3-1),.35+.13*i,1.1-.13*i),(0,-1,.7),.30+.012*i,.044,bieg=.55)
    L.in_(F,'head');F.add(tube([(0,.0,1.42),(0,0,1.56)],[.105,.095],n=4,res=16),'schale','neck',tint=D)
    # Schultern mit drei Schichten, ein Dorn
    def schulter():
        P=[]
        for i in range(3): P.append(tr(lathe([(.150-.012*i+.0,-.055),(.156-.012*i,-.04),(.135-.012*i,.035),(.075,.085),(.0,.10)] if i==0 else [(.150-.010*i,-.055),(.155-.010*i,-.045),(.142-.010*i,.02)],22,1.,1.05),(.325+.028*i,.01,1.42-.062*i),(0,24+7*i,0)))
        return join(*P)
    F.pairadd(schulter,'metall','uarm',tint=S,ang=42);F.pairadd(lambda:join(tr(reif((0,0,-.05),.153,.008,.010,1.,1.05,seg=22),(.325,.01,1.42),(0,24,0)),tr(lathe([(.035,0),(.030,.02),(.016,.07),(.001,.15)],10),(.36,.01,1.50),(0,24,0))),'metall','uarm',tint=MESSING)
    F.pairadd(lambda:join(glied(JG['sh'],JG['el'],.075,.06)),'schale','uarm',tint=D);F.pairadd(lambda:join(gelenk(JG['el'],.078),tr(lathe([(.03,-.02),(.075,-.01),(.0,.05)],14),(.415,.07,1.10),(-90,0,0))),'metall','farm',tint=K);F.pairadd(lambda:tr(lathe([(.058,-.13),(.070,-.12),(.088,.05),(.094,.09),(.080,.10)],20),(.412,-.002,.985),(-13,-8,0)),'metall','farm',tint=S,ang=42);F.pairadd(lambda:tr(reif((0,0,.09),.088,.009,.008),(.412,-.002,.985),(-13,-8,0)),'metall','farm',tint=MESSING);F.pairadd(lambda:hand(JG,1.35),'metall','hand',tint=K,ang=50)
    F.pairadd(lambda:glied(JG['hip'],JG['knee'],.105,.075),'schale','thigh',tint=D);F.pairadd(lambda:tr(lathe([(.085,-.16),(.098,-.14),(.122,.05),(.115,.11)],20),(.158,-.008,.70),(-2,-3,0)),'metall','thigh',tint=S,ang=42);F.pairadd(lambda:join(gelenk((.17,-.03,.47),.092),tr(lathe([(.04,-.01),(.09,.0),(.05,.035),(.001,.085)],14),(.17,-.085,.47),(90,0,0))),'metall','shin',tint=K);F.pairadd(lambda:tr(lathe([(.062,-.27),(.074,-.24),(.098,.02),(.090,.08)],20),(.17,.0,.36)),'metall','shin',tint=S,ang=42)
    F.pairadd(lambda:join(*[tr(sph(.075-.007*i,1.05,.95,.85,14,8),(.175,-.0-.062*i,.052-.006*i)) for i in range(4)]),'metall','foot',tint=K,ang=60)
    # Wappenrock, Gürtel, Umhang
    rock(F,6,.10,.115,.44,.93,.215,.19,PFLAUME,MESSING,5,.22,.12,None);F.add(reif((0,0,.925),.222,.026,.014,1.04,.90,seg=26),'leder','pelvis',tint=OCKER);F.add(tr(box(.075,.03,.07,.008,1),(0,-.21,.925)),'metall','pelvis',tint=MESSING)
    fl=bahn(.19,.31,1.12,.012,zack=.0);r=random.Random(3)
    fl=subsurf(fl,1)
    for v in fl.verts:
        t=min(1,-v.co.z*1.4);v.co.y+=.030*t*math.sin(v.co.x*36)-.55*v.co.x**2*(1-.3*t)
        if v.co.z<-.80: v.co.z+=.20*abs(math.sin(v.co.x*31+1.3))*min(1,(-.80-v.co.z)*5)
    F.add(tr(fl,(0,.285,1.42)),'stoff','cape1',tint=(.34,.030,.028),wf=umhangw(F));L=Laub([(.12,.10,.10),(.19,.165,.15)],6);ring(L,(0,.02,1.45),.19,.18,16,.17,.05,.75,65,295);L.in_(F,'chest')
    # Langschwert mit Scharten, Drachenschild links
    s=[(tube([(0,0,-.17),(0,0,.09)],[.018,.017],n=3,res=10),'leder',OCKER,60),(join(tr(lathe([(0,-.035),(.03,-.02),(.036,0),(.03,.02),(0,.03)],12),(0,0,-.20)),tube([(-.17,0,.075),(-.09,0,.105),(0,0,.10),(.09,0,.105),(.17,0,.075)],[(.016,.018),(.014,.016),(.022,.022),(.014,.016),(.016,.018)],n=17,res=9)),'metall',MESSING,45),(tr(blade([(0,.040),(.1,.042),(.75,.036),(.92,.030),(1.04,.001)],.013,.35),(0,0,.12)),'metall',(.60,.61,.65),25)];halte(F,s)
    o=[(-.215,.24),(-.12,.285),(0,.30),(.12,.285),(.215,.24),(.225,.05),(.17,-.17),(.08,-.33),(0,-.41),(-.08,-.33),(-.17,-.17),(-.225,.05)];sc=prism(o,.03,.006,1);bmesh.ops.triangulate(sc,faces=sc.faces[:]);bmesh.ops.subdivide_edges(sc,edges=[e for e in sc.edges if e.calc_length()>.09],cuts=2);bmesh.ops.triangulate(sc,faces=sc.faces[:]);C=lambda b:(([setattr(v.co,'y',v.co.y+v.co.x**2*1.5) for v in b.verts]),tr(b,(.53,-.10,.86),(0,0,62)))[1]
    F.add(C(sc),'holz','farm.L',tint=(1,1,1),tintf=lambda c:PFLAUME,ang=40);F.add(C(join(tube([(x,-.005,z) for x,z in o+[o[0]]],.014,n=60,res=7,up=(0,1,0),cap=False),tr(sph(.055,1,.7,1,14,9),(0,-.02,.03)),*[tr(prism([(-.028,.05),(.028,.05),(.016,.0),(.0,-l)],.016,.004,1),(math.sin(a)*.02,-.018,.03+math.cos(a)*.02),(0,math.degrees(a)+180,0)) for a,l in((0,.17),(math.pi,.27),(1.57,.13),(-1.57,.13))])),'metall','farm.L',tint=MESSING,ang=45);return F
JS=dict(J,sh=(.19,.0,1.42),el=(.33,.02,1.18),wr=(.40,-.06,.95),ha=(.41,-.09,.87),hip=(.085,0,.9))
@eigen(licht=(1.,.45,.05),BRAUN=(.33,.20,.10),CREME=(.62,.47,.26),OCKER=(.78,.55,.16),PFLAUME=(.10,.17,.20),NACHT=(.07,.10,.12),DUNKEL=(.055,.035,.025))
def strohwart():
    """Vogelscheuche der Felder: Rupfensack-Kopf mit Kürbisglut, breiter geflickter Hut, Flickenmantel, Stroh quillt aus allen Öffnungen, Sense"""
    F=Fig('strohwart',1.04);rig(F,kiefer=True,umhang=True,J=JS);S_=[OCKER,mix(OCKER,CREME,.5),(.60,.38,.10)]
    def stroh(b,c,rx,ry,n,l,runter=(0,0,-1),raus=.35,w=.014,sd=1,**k):
        L=Laub(S_,sd);[ring(L,c,rx*q,ry*q,n,l*(1.15-.2*q),w,raus*q,ver=q,runter=runter,seg=2) for q in(1.,.55)];L.in_(F,b,**k)
    F.add(tube([(0,.02,.2),(0,.02,1.62)],.026,n=5,res=8),'holz','spine',tint=DUNKEL)
    F.add(rough_(lathe([(.10,.92),(.135,1.0),(.15,1.12),(.185,1.28),(.17,1.40),(.08,1.47)],22,1.05,.80),.012,9,2),'stoff','chest',tint=PFLAUME,soft=['pelvis','spine','chest'],ang=60)
    stroh('neck',(0,0,1.50),.09,.08,15,.22,raus=1.2,sd=3)
    # Mantelschöße in Fetzen, Flicken, Strick
    for i,(a,l,w) in enumerate(((-150,.62,.10),(-105,.70,.10),(-60,.58,.09),(-22,.46,.07),(22,.50,.07),(60,.62,.09),(105,.66,.10),(150,.72,.10),(180,.60,.09))):
        q=math.radians(a);b=bahn(w,w*1.25,l,.010,seed=i)
        for v in b.verts: v.co.z+=.13*abs(math.sin(v.co.x*38+i))*max(0,(-v.co.z/l-.75)*4)
        b.transform(Matrix.Rotation(q,4,'Z')@Matrix.Translation((0,-.135-.008*(i%2),1.0))@Matrix.Rotation(math.radians(-13),4,'X'));F.add(b,'stoff','pelvis',tint=PFLAUME if i%2 else mix(PFLAUME,NACHT,.6),wf=rockgewicht(1.0,.35),ang=60)
    K=lathe([(.10,.92),(.135,1.0),(.15,1.12),(.185,1.28),(.17,1.40),(.08,1.47)],22,1.05,.80)
    for (x,z,w,h_,t,r_) in((.075,1.30,.09,.10,(.45,.10,.06),12),(-.08,1.18,.08,.075,OCKER,-9),(.03,1.09,.075,.07,(.30,.36,.14),20)):
        F.add(heften(tr(box(w,.012,h_,.004,1),(0,-.004,0),(0,r_,0)),K,(x,-1,z),(x,0,z)),'stoff','chest',tint=t);F.add(heften(tr(join(*[tr(box(.018,.010,.005),(sx*w/2,-.012,-h_/2+h_*(i+.5)/3)) for sx in(-1,1) for i in range(3)],*[tr(box(.005,.010,.018),(-w/2+w*(i+.5)/3,-.012,sz*h_/2)) for sz in(-1,1) for i in range(3)]),(0,0,0),(0,r_,0)),K,(x,-1,z),(x,0,z)),'schale','chest',tint=CREME)
    F.add(join(*[tr(reif((0,0,0),.148,.012,.012,1.05,.82,seg=22),(0,0,.985+.024*i),(3*(-1)**i,2,0)) for i in range(2)],tube([(.05,-.13,.99),(.07,-.16,.90),(.06,-.17,.78)],.012,n=8,res=6),tube([(.04,-.13,.99),(.02,-.17,.88),(.03,-.17,.82)],.012,n=8,res=6)),'leder','pelvis',tint=CREME)
    # Kopf: Sack, oben faltig, unten am Hals abgebunden; Gesicht ausgeschnitten mit Glut
    z=1.66;sack=sph(.135,1.03,1.,1.08,28,20)
    for v in sack.verts:
        a=math.atan2(v.co.x,-v.co.y);t=max(0,-v.co.z/.14);v.co*=1+.045*math.sin(a*7)*t
    F.add(tr(rough_(sack,.008,14,3),(0,-.01,z)),'stoff','head',tint=CREME,ang=80);F.add(join(reif((0,0,1.535),.082,.014,.014,seg=18),reif((0,0,1.555),.080,.010,.010,seg=18)),'leder','head',tint=BRAUN)
    Ko=tr(sph(.137,1.03,1.,1.08,28,20),(0,-.01,z));g=lambda b,x,zz:heften(b,Ko,(x,-1,zz),(x*.2,0,zz-.02))
    F.add(join(*[g(prism([(-.040,.012),(.036*1,.030),(.030,-.020),(-.012,-.032)] if k>0 else [(.040,.012),(-.036,.030),(-.030,-.020),(.012,-.032)][::-1],.012),k*-.055 if 0 else k*.055,z+.022) for k in(-1,1)],g(prism([(-.012,-.01),(.012,-.01),(0,.018)],.012),0,z-.026)),'licht','head',tint=(1.,.45,.05),wear=0)
    mu=[(-.085,.020),(-.055,-.004),(-.030,.010),(0,-.012),(.030,.010),(.055,-.004),(.085,.020),(.06,-.032),(.03,-.020),(0,-.042),(-.03,-.020),(-.06,-.032)];m=prism(mu,.012);bmesh.ops.triangulate(m,faces=m.faces[:])
    for v in m.verts: x=v.co.x;v.co.y+=x*x*3.4
    F.add(tr(m,(0,-.139,z-.066),(-14,0,0)),'licht','head',tint=(1.,.45,.05),wear=0);F.add(join(*[g(tr(box(.008,.010,.045),(0,-.006,0),(0,9*(-1)**i,0)),-.105+.0*i,z+.05-.03*i) for i in range(3)]),'schale','head',tint=DUNKEL)
    # Hut
    hu=lathe([(.108,.0),(.13,-.008),(.31,-.040),(.318,-.030),(.30,-.018),(.135,.022),(.122,.05),(.112,.13),(.085,.22),(.040,.30),(.0,.31)],34,1.,1.,0,360,0,16)
    for v in hu.verts: r_=math.hypot(v.co.x,v.co.y);a=math.atan2(v.co.x,-v.co.y);v.co.z+=max(0,r_-.13)*(.30*math.sin(a*2+.6)+.12*math.sin(a*5));t=max(0,v.co.z-.1);v.co.y+=t*t*2.4;v.co.x+=t*t*1.0
    H=lambda b:tr(b,(0,.0,z+.075),(-9,5,0));F.add(H(solid(hu,.008) if 0 else hu),'leder','head',tint=BRAUN,ang=60);F.add(H(reif((0,0,.05),.121,.018,.010,seg=24)),'stoff','head',tint=(.45,.10,.06));L=Laub(S_,8);[L.add((.115+.004*i,-.02+.012*i,.09),(.5+.1*i,.1,1),(1,0,0),.17,.012,seg=2) for i in range(4)];L.add((-.12,-.03,.05),(-.5,.15,1.),(-.4,-1,0),.26,.03);A_=[]
    for i,b in L.g.items(): [H(q) for q in b]
    L.in_(F,'head');stroh('head',(0,.0,z+.10),.118,.115,17,.17,raus=.55,sd=5)
    # Arme: Querholz-Ärmel, Strohhände mit Zweigfingern
    F.pairadd(lambda:tube([(.15,.0,1.43),(.25,.01,1.33),(.33,.02,1.19),(.37,-.02,1.06)],[.075,.075,.066,.088],n=14,res=14,cap=False),'stoff','uarm',tint=PFLAUME,soft=['uarm.L','farm.L'],ang=70);F.pairadd(lambda:join(glied(JS['el'],JS['wr'],.026,.022),tr(reif((0,0,0),.028,.014,.012,seg=12),(.375,-.03,1.03),(-18,-16,0))),'holz','farm',tint=BRAUN)
    F.pairadd(lambda:hand(JS,1.05,.0085),'holz','hand',tint=BRAUN,ang=60)
    for q,k in(('L',1),('R',-1)): stroh('farm.'+q,(k*.37,-.02,1.07),.062,.062,13,.20,runter=(k*.28,-.33,-1),raus=.45,sd=9)
    # Beine: ein Hosenbein, ein Pfahl
    F.pairadd(lambda:tube([(.09,0,.95),(.10,-.01,.7),(.112,-.02,.48),(.118,.0,.27)],[.080,.075,.064,.080],n=14,res=14,cap=False),'stoff','thigh',tint=mix(BRAUN,DUNKEL,.4),soft=['thigh.L','shin.L'],ang=70);F.pairadd(lambda:tube([(.115,.0,.36),(.118,.02,.0)],[.026,.020],n=3,res=8),'holz','shin',tint=BRAUN);F.pairadd(lambda:tr(rough_(box(.13,.27,.09,.035,2,.8),.008,9,3),(.125,-.05,.045)),'leder','foot',tint=DUNKEL)
    for q,k in(('L',1),('R',-1)): stroh('shin.'+q,(k*.117,.0,.29),.058,.058,13,.19,raus=.45,sd=12)
    # Sense
    P=[(0,0),(.12,.055),(.30,.085),(.50,.045),(.66,-.06),(.74,-.17),(.62,-.095),(.46,-.03),(.28,-.005),(.10,-.02),(0,-.05)]
    s=[(tube([(0,.03,-.55),(0,.0,-.1),(0,-.02,.45),(0,.03,1.0)],[.017,.019,.018,.017],n=14,res=9),'holz',BRAUN,60),(tr(prism([(x,q) for x,q in P],.020,.007,1),(0,.03,1.0),(0,0,-90)),'metall',(.50,.50,.50),25),(join(*[reif((0,.03,.94+.04*i),.016,.013,.012,seg=10) for i in range(3)],tube([(0,.0,.22),(.0,-.09,.24),(.0,-.14,.20)],.014,n=7,res=7)),'leder',CREME,50)];halte(F,s);return F
@eigen(licht=(1.,.30,.05),BRAUN=(.17,.085,.045),DUNKEL=(.045,.028,.022),CREME=(.86,.78,.60),PFLAUME=(.42,.17,.13),OCKER=(.30,.16,.075),MESSING=(.34,.33,.35))
def keiler():
    """Wilder Keiler: mächtiger Buckel mit Borstenkamm, vier Hauer, vernarbte Schnauze, gesprengte Eisenkette um den Hals"""
    F=Fig('keiler',1.);b=F.bone;b('root',None,(0,0,0),(0,0,.1));b('pelvis','root',(0,.42,.62),(0,.1,.66));b('chest','pelvis',(0,.08,.68),(0,-.3,.72));b('neck','chest',(0,-.32,.72),(0,-.5,.66));b('head','neck',(0,-.52,.66),(0,-.95,.50));b('jaw','head',(0,-.60,.52),(0,-.92,.42));b('tail','pelvis',(0,.68,.72),(0,.86,.66))
    for q,k in(('L',1),('R',-1)): b('va.'+q,'chest',(k*.19,-.24,.60),(k*.20,-.22,.32));b('vb.'+q,'va.'+q,(k*.20,-.22,.32),(k*.20,-.25,.05));b('ha.'+q,'pelvis',(k*.17,.42,.60),(k*.19,.36,.36));b('hb.'+q,'ha.'+q,(k*.19,.38,.36),(k*.19,.46,.05))
    def W(c):
        y=c.y;t=max(0,min(1,(.30-y)/.30));n=max(0,min(1,(-.40-y)/.16));return {'pelvis':1-t,'chest':t*(1-n),'neck':n}
    T=[tr(sph(.27,1.,1.25,1.02),(0,.30,.66)),tr(sph(.315,.98,1.15,1.1),(0,-.12,.74)),tr(sph(.22,.95,1.2,1.05),(0,-.44,.70)),tr(sph(.2,1,1.4,.8),(0,.1,.55))]+[tr(sph(.15,.85,1.1,1.35),(k*.17,-.22,.58)) for k in(-1,1)]+[tr(sph(.165,.8,1.15,1.3),(k*.155,.42,.58)) for k in(-1,1)]
    fell_=lambda c:tuple(Vector((1,1,1)).lerp(Vector((1.9,1.8,1.6)),max(0,min(1,(.55-c.z)*4))));F.add(fuse(T,.022,5,.7),'feder','chest',tint=BRAUN,wf=W,ang=75,tintf=fell_)
    # Kopf: Keil, Rüssel, Wangen
    F.add(fuse([tr(sph(.17,1.,1.15,1.05),(0,-.62,.65)),tube([(0,-.62,.66),(0,-.78,.58),(0,-.95,.505)],[.155,.115,.083],n=9,res=14),*[tr(sph(.075,.9,1.2,.9),(k*.085,-.68,.56)) for k in(-1,1)],*[tr(sph(.045,1,1.5,.8),(k*.075,-.72,.70),(-25,0,0)) for k in(-1,1)]],.013,4,.6),'feder','head',tint=mix(BRAUN,DUNKEL,.25),ang=75)
    F.add(tr(lathe([(0,.03),(.060,.03),(.082,.018),(.086,-.01),(.070,-.03)],22,1.08,.86),(0,-.965,.497),(118,0,0) if 0 else (72,0,0)),'schale','head',tint=PFLAUME);F.add(join(*[tr(sph(.018,.8,.6,1.2,8,6),(k*.030,-1.0,.505)) for k in(-1,1)]),'schale','head',tint=DUNKEL);F.add(tube([(0,-.60,.52),(0,-.76,.455),(0,-.90,.43)],[(.095,.05),(.070,.040),(.045,.026)],n=8,res=12),'feder','jaw',tint=mix(BRAUN,DUNKEL,.4))
    F.add(join(*[tube([(k*.062,-.84,.46),(k*.125,-.89,.47),(k*.150,-.915,.56),(k*.120,-.90,.67)],[.030,.030,.022,.001],n=14,res=10) for k in(-1,1)]),'bein','jaw',tint=CREME);F.add(join(*[tube([(k*.075,-.79,.53),(k*.12,-.82,.555),(k*.135,-.81,.62),(k*.115,-.785,.68)],[.024,.022,.015,.001],n=11,res=9) for k in(-1,1)]),'bein','head',tint=mix(CREME,OCKER,.3))
    auge(F,(.092,-.742,.655),.0225,DUNKEL,li=(1.,.30,.05),dreh=(0,0,45))
    for k in(-1,1): F.add(leg(blatt(.24,.075,.022,-.18,.42,5),(k*.12,-.54,.75),(k*.75,.30,.75),(k*.2,-1,.2)),'feder','head',tint=BRAUN,ang=30);F.add(leg(blatt(.17,.044,.018,-.18,.42,5),(k*.135,-.558,.77),(k*.75,.28,.75),(k*.2,-1,.2)),'schale','head',tint=PFLAUME,ang=30)
    # Borsten: Kamm auf dem Rücken, zottiges Fell in Lagen
    L=Laub([DUNKEL,(.075,.045,.032),OCKER],3)
    for y0,b0,n in((-.60,'neck',4),(-.38,'chest',8),(.02,'pelvis',10)):
        for i in range(n):
            y=y0+i*.056;z=.80+.29*math.sin(max(0,min(1,(y+.72)/1.25))*math.pi)**.75-.05*max(0,y)
            for e in(-1,0,1): L.add((e*.045,y,z-.06-abs(e)*.03),(e*.28,.62,1.),(0,-1,.5),.23+.07*math.sin((y+.7)*2.6),.022,seg=2,bieg=.3)
        L.in_(F,b0)
    L=Laub([BRAUN,mix(BRAUN,OCKER,.5),mix(BRAUN,DUNKEL,.5)],5)
    for y,z,rx,rz,n,l in((-.52,.70,.20,.21,15,.20),(-.36,.72,.26,.27,17,.24),(-.18,.74,.305,.33,19,.26),(.02,.72,.295,.32,18,.25),(.22,.69,.27,.29,17,.24),(.42,.66,.245,.26,15,.22)):
        for i in range(n):
            a=math.radians(-150+300*(i+.5*(int(y*50)%2))/n)
            u=Vector((math.sin(a)*rx,0,math.cos(a)*rz))*1.09;q=Vector((math.sin(a)/rx,0,math.cos(a)/rz)).normalized();L.add(Vector((0,y,z))+u*.97,Vector((0,1,-.28))+q*.24,q,l,.050,bieg=.25)
    L.in_(F,'chest',wf=W);L=Laub([BRAUN,DUNKEL],7)
    for k in(-1,1):
        for i in range(6): L.add((k*(.125+.004*i),-.66+.035*i,.60-.025*i),(k*.35,.7,-.75),(k,-.3,0),.16,.034)
    for i in range(7): L.add((-.06+.02*i,-.70+.02*abs(i-3),.44),(0,.5,-1),(0,-1,0),.14,.022,seg=2)
    L.in_(F,'head')
    # Beine
    def bein(v,q,k):
        A=F.bones[v+'a.'+q];B=F.bones[v+'b.'+q];F.add(glied(A[1],A[2],.092 if v=='h' else .082,.05,1.05),'feder',v+'a.'+q,tint=BRAUN);F.add(join(glied(B[1],B[2]+Vector((0,0,.05)),.052,.036,1.05),gelenk(tuple(B[1]),.052)),'feder',v+'b.'+q,tint=mix(BRAUN,DUNKEL,.55));x,y,_=B[2];F.add(join(*[tr(prism([(-.024,0),(.024,0),(.019,.075),(-.013,.08)],.115,.010,2),(x+e*.027,y-.03,0),(0,0,e*5)) for e in(-1,1)]),'bein',v+'b.'+q,tint=(.10,.07,.055));L=Laub([DUNKEL,BRAUN],4);ring(L,(x,y,.17),.040,.040,9,.12,.026,.5);L.in_(F,v+'b.'+q)
    for q,k in(('L',1),('R',-1)): bein('v',q,k);bein('h',q,k)
    F.add(tube([(0,.66,.74),(0,.75,.74),(.03,.80,.67),(.0,.83,.59)],[.026,.018,.014,.010],n=12,res=8),'feder','tail',tint=BRAUN);L=Laub([DUNKEL],2);ring(L,(0,.83,.60),.010,.010,7,.13,.018,.35);L.in_(F,'tail')
    # Eisenkragen mit Dornen, Kettenrest, Narbe
    R_=lambda b:tr(b,(0,-.415,.70),(78,0,0));F.add(R_(reif((0,0,0),.262,.034,.016,.98,1.03,seg=30)),'metall','neck',tint=MESSING);F.add(R_(join(*[tr(lathe([(.030,0),(.022,.03),(.001,.115)],9),(math.sin(a)*.275,-math.cos(a)*.285,0),(90,0,math.degrees(a))) for a in np.linspace(0,math.tau,10)[:-1]])),'metall','neck',tint=(.45,.45,.47));F.add(join(*[tr(tube([(math.cos(a)*.020,0,math.sin(a)*.033) for a in np.linspace(0,math.tau,13)],.0085,n=14,res=6,up=(0,1,0),cap=False),(.20,-.45,.46-.052*i),(0,0,90*(i%2)+20)) for i in range(5)]),'metall','neck',tint=MESSING);return F
JP=dict(hip=(.085,0,.30),knee=(.10,-.02,.18),ank=(.10,.0,.07),toe=(.105,-.09,.03),sh=(.20,-.02,.56),el=(.30,-.02,.44),wr=(.34,-.07,.34),ha=(.345,-.09,.29))
@eigen(licht=(.30,1.,.80),PFLAUME=(.13,.20,.50),CREME=(.83,.78,.66),OCKER=(.20,.62,.60),BRAUN=(.55,.44,.32),DUNKEL=(.035,.045,.10))
def pilzling():
    """Kleiner Hüpfpilz: tiefblaue Kappe mit leuchtenden Tupfen und Lamellen, pausbackiges Gesicht, Stummelbeine, Sporenbeutel"""
    F=Fig('pilzling',1.05);m=dict(pelvis=((0,0,.28),(0,0,.38)),spine=((0,0,.38),(0,0,.48)),chest=((0,0,.48),(0,0,.62)),neck=((0,0,.62),(0,0,.70)),head=((0,0,.70),(0,0,1.0)),jaw=((0,-.12,.50),(0,-.22,.46)));rig(F,kiefer=True,J=JP,mitte=m)
    k_=fuse([tr(sph(.20,1.05,1.,.98),(0,0,.40)),tube([(0,0,.42),(0,0,.62),(0,.0,.80)],[.185,.150,.125],n=7,res=18),tr(sph(.055,1,.8,.8),(.085,-.150,.47)),tr(sph(.055,1,.8,.8),(-.085,-.150,.47))],.016,4,.8);F.add(k_,'feder','chest',tint=CREME,soft=['pelvis','spine','chest','neck'],ang=80,tintf=lambda c:(1,1,1) if c.z>.36 else (.82,.74,.66))
    # Manschette (Ring am Stiel) in Fransen
    L=Laub([CREME,BRAUN],3);ring(L,(0,0,.705),.135,.13,17,.13,.036,.75);L.in_(F,'neck')
    # Kappe: Oberseite, Unterseite mit Lamellen
    def kappe(r,h,q=0):
        b=lathe([(.0,h),(r*.30,h*.97),(r*.60,h*.80),(r*.84,h*.50),(r*.97,h*.17),(r,.0),(r*.96,-h*.10),(r*.88,-h*.06)],40,1.,1.)
        for v in b.verts: a=math.atan2(v.co.x,-v.co.y);d=math.hypot(v.co.x,v.co.y)/r;v.co.z+=.022*math.sin(a*3+1)*d**3+.012*math.sin(a*7)*d**4
        return b
    H=lambda b:tr(b,(0,.01,.80),(-7,4,0));ka=H(kappe(.40,.34));F.add(ka.copy(),'schale','head',tint=(1,1,1),ang=70,tintf=lambda c:tuple(Vector(DUNKEL).lerp(Vector(PFLAUME),max(0,min(1,(c.z-.80)*4.5)))));F.add(H(lathe([(.09,.015),(.20,.035),(.33,.010),(.365,-.012)],40)),'feder','head',tint=OCKER);F.add(H(join(*[tr(box(.27,.008,.045),(math.sin(a)*.225,-math.cos(a)*.225,.0),(0,4,math.degrees(a)+90)) for a in np.linspace(0,math.tau,33)[:-1]])),'licht','head',tint=(.16,.55,.50),wear=0)
    r=random.Random(5);T=[]
    for a,e,s in((-.35,1.05,.075),(.75,.95,.055),(1.7,1.1,.065),(2.7,.85,.075),(3.9,1.05,.06),(4.9,.9,.07),(.2,.42,.060),(2.2,.40,.048),(4.3,.45,.055),(-.95,1.25,.038),(.35,1.28,.036),(3.3,1.25,.04)):
        d=Vector((math.sin(a)*math.sin(e),-math.cos(a)*math.sin(e),math.cos(e)));p,n=auf(ka,Vector((0,.01,.80))+d*2,Vector((0,.01,.82)));b=tr(sph(s,1,1,.34,14,8));M=n.to_track_quat('Z','Y').to_matrix().to_4x4();M.translation=p;b.transform(M);T.append(b)
    F.add(join(*T),'licht','head',tint=(.30,1.,.80),wear=0)
    # Gesicht
    for k in(-1,1): F.add(tr(sph(.040,.85,.6,1.15,14,10),(k*.072,-.158,.585)),'schale','chest',tint=DUNKEL);F.add(tr(sph(.014,1,.6,1,8,6),(k*.064,-.182,.605)),'licht','chest',tint=(1.,1.,.9),wear=0);F.add(tube([(k*.035,-.165,.655),(k*.075,-.168,.648),(k*.112,-.140,.665)],[.004,.012,.004],n=8,res=6),'feder','chest',tint=BRAUN)
    F.add(tr(sph(.050,1.25,.55,.62,16,10),(0,-.185,.490)),'schale','chest',tint=(.10,.02,.05));F.add(join(*[tr(lathe([(.013,0),(.0,-.034)],7),(x,-.207,.512)) for x in(-.026,.026)]),'bein','chest',tint=(.95,.93,.85));F.add(tr(sph(.040,1.25,.5,.42,14,8),(0,-.180,.462)),'feder','jaw',tint=CREME)
    # Ärmchen, Füße
    F.pairadd(lambda:join(glied(JP['sh'],JP['el'],.046,.036),gelenk(JP['el'],.040)),'feder','uarm',tint=CREME);F.pairadd(lambda:glied(JP['el'],JP['wr'],.038,.034,1.2),'feder','farm',tint=CREME);F.pairadd(lambda:join(tr(sph(.050,1,1,1.05,12,8),(.345,-.085,.31)),*[tube([(.345+(i-1)*.030,-.095,.295),(.347+(i-1)*.036,-.115,.260),(.345+(i-1)*.036,-.105,.232)],[.019,.017,.011],n=6,res=7) for i in range(3)]),'feder','hand',tint=OCKER)
    F.pairadd(lambda:glied(JP['hip'],JP['ank'],.070,.050),'feder','thigh',tint=BRAUN);F.pairadd(lambda:join(tr(sph(.075,1,1.45,.72,14,9),(.105,-.035,.052)),*[tr(sph(.026,1,1.1,.85,8,6),(.105+(i-1)*.043,-.135,.028)) for i in range(3)]),'feder','foot',tint=OCKER)
    # Sporenbeutel am Gurt, kleine Pilze auf der Kappe
    F.add(tube([(-.19,-.02,.46),(-.12,-.165,.385),(.0,-.215,.345),(.12,-.175,.325),(.20,-.05,.33),(.13,.16,.36),(-.08,.19,.42),(-.19,-.02,.46)],[(.007,.014)]*8,n=40,res=7),'leder','chest',tint=(.22,.10,.05));F.add(tr(fuse([sph(.075,1,.85,1.05),tr(sph(.035),(0,0,.075))],.012,3,.8),(.215,-.055,.29)),'leder','pelvis',tint=(.42,.20,.08));F.add(tr(reif((0,0,.055),.034,.008,.010,seg=12),(.215,-.055,.29)),'metall','pelvis',tint=(.8,.52,.2))
    for x,y,s in((-.22,.10,1.),(-.27,.02,.65)): p,n=auf(ka,(x,y,2),(x,y,.7));F.add(tube([p,p+n*.06*s+Vector((0,0,.03*s))],.014*s,n=3,res=7),'feder','head',tint=CREME);F.add(tr(lathe([(0,.05),(.035,.035),(.05,0),(.02,.004)],14),p+n*.06*s+Vector((0,0,.03*s)),(0,-20,0),s),'schale','head',tint=(.62,.12,.10))
    return F
JW=dict(hip=(.19,.02,.74),knee=(.23,-.05,.42),ank=(.23,.02,.12),toe=(.25,-.16,.03),sh=(.38,.0,1.38),el=(.56,.04,.94),wr=(.60,-.08,.50),ha=(.61,-.12,.38))
@eigen(licht=(1.,.62,.08),BRAUN=(.21,.115,.060),DUNKEL=(.075,.042,.026),OCKER=(.48,.30,.12),PFLAUME=(.13,.24,.045),CREME=(.30,.42,.09))
def wurzelschrat():
    """Wurzelschrat: gebückter Riese aus verdrehten Wurzeln, Geweih aus Ästen, Moosrücken, glühendes Harzherz im offenen Brustkorb"""
    F=Fig('wurzelschrat',1.18);m=dict(pelvis=((0,.02,.76),(0,.03,.90)),spine=((0,.03,.90),(0,.0,1.08)),chest=((0,.0,1.08),(0,-.04,1.42)),neck=((0,-.10,1.42),(0,-.18,1.48)),head=((0,-.18,1.48),(0,-.26,1.75)),jaw=((0,-.22,1.50),(0,-.38,1.42)));rig(F,kiefer=True,J=JW,mitte=m);r=random.Random(12)
    def strang(P,R0,n=4,dreh=1.6,d=.55,sd=0,seg=18):
        """verdrehte Wurzelstränge um eine Achse"""
        A=[];C=spline([tuple(p) for p in P],seg);m_=len(C);R_=np.interp(np.linspace(0,1,m_),np.linspace(0,1,len(R0)),R0)
        for i in range(n):
            q=[];w=[]
            for j,c in enumerate(C):
                t=(Vector(C[min(m_-1,j+1)])-Vector(C[max(0,j-1)])).normalized();u=t.cross(Vector((0,1,.13))).normalized();v=t.cross(u);a=i/n*math.tau+dreh*j/m_*2.+sd;o=R_[j]*.52;q.append(Vector(c)+(u*math.cos(a)+v*math.sin(a))*o);w.append(R_[j]*d*(1+.18*math.sin(j*.9+i*2)))
            A.append(tube(q,w,n=seg,res=8))
        return A
    # Rumpf: Rippen aus Wurzeln, hinten geschlossen
    F.add(rough_(fuse([tr(sph(.23,1.1,.85,.75),(0,.06,.82)),tr(sph(.26,1.35,.72,1.),(0,.13,1.25)),tr(sph(.17,2.1,.9,.75),(0,.03,1.40)),tube([(0,.08,.85),(0,.12,1.1)],[.19,.21],n=4)],.025,3,.7),.022,7,2),'holz','chest',tint=DUNKEL,soft=['pelvis','spine','chest'],ang=60)
    R=[]
    for k in(-1,1):
        for i in range(5): z=.98+.095*i;w=.265+.035*math.sin(i*.8);R.append(tube([(k*.10,.22,z+.05),(k*w,.08,z+.03),(k*w*.92,-.13,z),(k*(.075+.018*(i%2)),-.235,z-.045)],[.055,.052,.044,.018],n=15,res=8))
    F.add(join(*R),'holz','chest',tint=BRAUN,ang=60);F.add(tr(rough_(sph(.115,1,.85,1.2,16,12),.012,12,1),(0,-.10,1.17)),'licht','chest',tint=(1.,.52,.06),wear=0);F.add(join(*strang([(0,.0,.88),(0,-.10,1.00),(.01,-.13,1.10)],[.10,.05,.03],3,1.2,.5,1,10)),'holz','spine',tint=BRAUN)
    F.add(join(*strang([(-.30,.0,.86),(0,-.13,.80),(.30,.0,.86)],[.10,.12,.10],4,2.,.55,2)),'holz','pelvis',tint=BRAUN,ang=60)
    # Kopf: Baumstumpf-Gesicht, Bart aus Wurzeln, Astgeweih
    z=1.60;F.add(rough_(fuse([tr(sph(.15,1.05,1.,1.15),(0,-.21,z)),tr(sph(.06,1.9,.8,.6),(0,-.335,z+.065)),tube([(0,-.33,z+.04),(0,-.42,z-.03),(0,-.41,z-.07)],[.035,.04,.03],n=6,res=9),tube([(0,-.06,1.42),(0,-.17,1.54)],[.13,.12],n=4)],.014,2,.7),.014,11,4),'holz','head',tint=BRAUN,ang=60,soft=['neck','head'])
    for k in(-1,1): F.add(tr(sph(.030,1.25,.7,.85,12,8),(k*.066,-.352,z+.018),(0,k*-14,0)),'licht','head',tint=(1.,.62,.08),wear=0)
    A=[]
    for i in range(11): a=-1.15+i*.23;x=math.sin(a)*.115;y=-.22-math.cos(a)*.125;l=.20+.12*math.cos(a*1.3)+r.uniform(-.03,.04);A.append(tube([(x,y,z-.10),(x*1.05,y-.03,z-.10-l*.4),(x*.9+r.uniform(-.03,.03),y+.0,z-.10-l*.8),(x*.8+r.uniform(-.04,.04),y+.03,z-.10-l)],[.026,.022,.013,.002],n=11,res=6))
    F.add(join(*A),'holz','jaw',tint=OCKER,ang=60);G=[]
    for k in(-1,1):
        G+=[tube([(k*.08,-.17,z+.13),(k*.19,-.14,z+.30),(k*.24,-.10,z+.50),(k*.38,-.08,z+.66)],[.040,.034,.026,.004],n=15,res=8),tube([(k*.17,-.14,z+.27),(k*.31,-.17,z+.32),(k*.42,-.16,z+.42)],[.026,.020,.003],n=9,res=7),tube([(k*.235,-.105,z+.46),(k*.18,-.08,z+.60),(k*.20,-.06,z+.72)],[.020,.015,.002],n=9,res=7),tube([(k*.29,-.09,z+.57),(k*.40,-.12,z+.58),(k*.48,-.12,z+.63)],[.016,.012,.002],n=8,res=6)]
    F.add(join(*G),'holz','head',tint=OCKER,ang=60);L=Laub([PFLAUME,CREME],6)
    for k in(-1,1):
        for x,y,q in((.38,-.08,.64),(.41,-.16,.41),(.20,-.06,.69),(.47,-.12,.62),(.27,-.1,.54)):
            for i in range(3): L.add((k*x,y,z+q),(k*r.uniform(.0,1.),r.uniform(-.7,.7),r.uniform(-.3,.9)),(0,-1,.5),.12,.036)
    L.in_(F,'head')
    # Moosrücken und Schultern
    L=Laub([PFLAUME,CREME,(.09,.16,.035)],7)
    for i in range(4): ring(L,(0,.09,1.55-.10*i),.23+.055*i,.13+.05*i,17,.22,.07,.45,72,288,ver=.5*(i%2))
    L.in_(F,'chest')
    for q,k in(('L',1),('R',-1)): L=Laub([PFLAUME,CREME,(.09,.16,.035)],8);[ring(L,(k*(.38+.03*i),.01,1.50-.07*i),.10+.03*i,.12+.02*i,11,.21,.06,.5,ver=.5*(i%2),runter=(k*.45,0,-1)) for i in range(3)];L.in_(F,'uarm.'+q)
    H=[];St=[]
    for x,y,q,s in((-.16,.22,1.50,1.1),(-.09,.27,1.43,.8),(.20,.25,1.42,1.),(-.42,.10,1.50,.8)): St.append(tube([(x,y,q),(x*1.03,y+.03,q+.09*s)],.017*s,n=3,res=7));H.append(tr(lathe([(0,.055),(.045,.04),(.068,0),(.02,.008)],16),(x*1.03,y+.03,q+.085*s),(-12,8,0),s))
    F.add(join(*St),'feder','chest',tint=(.80,.74,.60));F.add(join(*H),'schale','chest',tint=(.70,.22,.05))
    # Arme und Beine aus Strängen, Wurzelfinger
    for q,k in(('L',1),('R',-1)):
        f=lambda n:Vector((JW[n][0]*k,*JW[n][1:]));F.add(join(*strang([f('sh'),f('sh').lerp(f('el'),.5)+Vector((k*.02,0,0)),f('el')],[.15,.115,.10],5,1.5*k,.52,1)),'holz','uarm.'+q,tint=BRAUN,ang=60);F.add(join(*strang([f('el'),f('el').lerp(f('wr'),.45)+Vector((k*.03,.02,0)),f('wr')],[.10,.145,.115],6,1.7*k,.46,2),gelenk(tuple(f('el')),.10)),'holz','farm.'+q,tint=mix(BRAUN,OCKER,.25),ang=60)
        A=[tr(sph(.105,1,.9,1.,12,8),f('ha')+Vector((0,.02,.03)))]
        for i in range(4): e=(i-1.5)*.052;A.append(tube([f('ha')+Vector((e*.8,.0,.0)),f('ha')+Vector((e*1.3+k*.01,-.055,-.10)),f('ha')+Vector((e*1.5,-.03,-.20)),f('ha')+Vector((e*1.3,.02,-.27))],[.042,.036,.026,.003],n=12,res=8))
        A.append(tube([f('ha')+Vector((-k*.08,-.02,.03)),f('ha')+Vector((-k*.15,-.08,-.04)),f('ha')+Vector((-k*.12,-.10,-.13))],[.036,.030,.003],n=9,res=8));F.add(join(*A),'holz','hand.'+q,tint=BRAUN,ang=60)
        F.add(join(*strang([f('hip'),f('hip').lerp(f('knee'),.5)+Vector((k*.02,-.02,0)),f('knee')],[.155,.125,.10],5,1.4*k,.52,3)),'holz','thigh.'+q,tint=BRAUN,ang=60);F.add(join(*strang([f('knee'),f('knee').lerp(f('ank'),.5),f('ank')],[.10,.125,.12],5,1.3*k,.5,4,12)),'holz','shin.'+q,tint=mix(BRAUN,DUNKEL,.35),ang=60);x,y,_=f('ank')
        F.add(join(tr(sph(.125,1,1.1,.75,12,8),(x,y-.02,.08)),*[tube([(x,y-.02,.10),(x+math.sin(a)*.14,y-.02-math.cos(a)*.15,.07),(x+math.sin(a)*.23,y-.02-math.cos(a)*.25,.012)],[.062,.045,.008],n=8,res=7) for a in(-1.1,-.4,.3,1.0,2.4,3.6)]),'holz','foot.'+q,tint=mix(BRAUN,DUNKEL,.35),ang=60);L=Laub([PFLAUME,CREME],9);ring(L,(k*.23,-.05,.50),.105,.105,10,.19,.052,.4);L.in_(F,'shin.'+q)
    return F
ALLE=dict(fledder=(fledder,.75),spinnling=(spinnling,.75),eulmagus=(eulmagus,.75),raubritter=(raubritter,.75),strohwart=(strohwart,.8),keiler=(keiler,.75),pilzling=(pilzling,.8),wurzelschrat=(wurzelschrat,.7))
if __name__=='__main__': bauen(ALLE,sys.argv[1:])
