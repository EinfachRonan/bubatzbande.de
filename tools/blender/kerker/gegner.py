# Gegner: die Verstummten der Abtei. Jeder hat einen eigenen Umriss und eine eigene Art, sich zu bewegen.
from stil import *
from kit import _bm
from helden import bauen
@eigen(licht=(.45,1.,.35),BRAUN=(.60,.42,.22),DUNKEL=(.03,.03,.04),CREME=(.85,.80,.68))
def metronom():
    """Bemalte Spielzeugpuppe (heller Ahorn, roter Lack) mit Metronom als Kopf (Pyramide), Aufziehschlüssel im Rücken, fällt in Einzelteile"""
    F=Fig('metronom',1.);rig(F,kiefer=True);H=BRAUN;K=(.52,.025,.02)
    for i,(z,r) in enumerate(((1.0,.045),(1.07,.05),(1.14,.05),(1.21,.045))): F.add(tr(sph(r,1.,1,.62,12,8),(0,.015,z)),'holz',('pelvis','spine','spine','spine')[i],tint=K if i%2 else H)
    F.add(tube([(0,.01,.96),(0,.02,1.12),(0,.01,1.28)],.026,n=7,res=10),'holz','spine',tint=DUNKEL);F.add(join(tube([(0,.01,1.44),(0,0,1.6)],[.042,.036],n=4,res=12),reif((0,0,1.53),.036,.014,.014,seg=14)),'holz','neck',tint=K)
    F.add(tr(lathe([(.05,1.22),(.12,1.26),(.165,1.33),(.17,1.4),(.12,1.46),(.04,1.48)],18,1.08,.78),(0,.01,0)),'holz','chest',tint=H,ang=60);a,b=fenster(.075,.15,.03);F.add(tr(a,(0,-.128,1.275)),'metall','chest',tint=MESSING);F.add(tr(b,(0,-.13,1.275)),'licht','chest',tint=LICHT,wear=0)
    F.add(tr(join(tr(lathe([(.012,0),(.012,.1)],8),(0,0,0),(-90,0,0)),*[tr(lathe([(.028,-.01),(.055,-.01),(.055,.01),(.028,.01),(.028,-.01)],14),(k*.05,.13,0),(90,0,0)) for k in(-1,1)]),(0,.13,1.33)),'metall','chest',tint=MESSING,ang=40)
    F.add(tr(lathe([(.05,.9),(.13,.92),(.15,.98),(.09,1.03)],16,1.05,.85),(0,0,0)),'holz','pelvis',tint=H,ang=60);F.add(join(*[tr(reif((0,.01,1.262+.055*i),.128+.036*math.sin((i+.6)*.95),.009,.006,1.08,.78,seg=20)) for i in range(4)]),'holz','chest',tint=K);F.add(tr(lathe([(.135,1.0),(.165,.93),(.20,.84),(.205,.80),(.19,.80),(.15,.92)],24,1.05,.9,0,360,0,10)),'stoff','pelvis',tint=K);F.add(join(*[tr(sph(.018,u=8,v=6),(math.sin(a)*.207,-math.cos(a)*.18,.81)) for a in np.linspace(0,math.tau,13)[:-1]]),'metall','pelvis',tint=MESSING)
    F.pairadd(lambda:tr(sph(.062,u=12,v=8),(.2,.01,1.42)),'holz','uarm',tint=K);F.pairadd(lambda:join(glied(J['sh'],J['el'],.036,.03),gelenk(J['el'],.04)),'holz','uarm',tint=H);F.pairadd(lambda:join(glied(J['el'],J['wr'],.033,.028,1.3),reif((.297,-.005,.95),.03,.012,.01,rot=(-10,-8,0),seg=12)),'holz','farm',tint=H);F.pairadd(lambda:hand(g=1.),'holz','hand',tint=K,ang=60)
    F.pairadd(lambda:join(glied(J['hip'],J['knee'],.05,.038),gelenk(J['knee'],.047)),'holz','thigh',tint=H);F.pairadd(lambda:join(glied(J['knee'],J['ank'],.04,.03,1.3)),'holz','shin',tint=H);F.pairadd(lambda:join(gelenk(J['ank'],.04),tr(prism([(-.05,0),(.05,0),(.036,.06),(-.036,.06)],.24,.012,2),(.12,-.055,0))),'holz','foot',tint=K)
    # Kopf: Metronomgehäuse, Skala, Pendel am Kiefer-Knochen
    z=1.575;g=box(.27,.2,.42,.016,2,.42);F.add(tr(g,(0,0,z+.21)),'holz','head',tint=K,ang=40);F.add(join(tr(box(.32,.25,.045,.014,2),(0,0,z)),tr(box(.14,.115,.03,.01,2),(0,0,z+.425)),tr(lathe([(.018,0),(.03,.02),(.012,.045),(.001,.085)],10),(0,0,z+.435))),'metall','head',tint=MESSING)
    w=8.5;F.add(tr(prism([(-.082,.05),(.082,.05),(.042,.36),(-.042,.36)],.014,.004,1),(0,-.092,z),(w,0,0)) if 0 else tr(prism([(-.088,-.155),(.088,-.155),(.044,.155),(-.044,.155)],.012,.004,1),(0,-.079,z+.215),(-11,0,0)),'feder','head',tint=CREME);F.add(join(*[tr(box(.05-.004*i,.006,.007),(0,-.106+.0095*i*1.05,z+.12+.045*i),(-11,0,0)) for i in range(5)]),'schale','head',tint=AUBERGINE)
    for k in(-1,1): F.add(tr(sph(.021,1,.5,1.35,12,8),(k*.036,-.097,z+.175)),'licht','head',tint=(1.,.35,.12),wear=0)
    F.bones['jaw']=('head',V(0,-.13,z+.03),V(0,-.13,z+.3));F.add(tube([(0,-.132,z+.02),(0,-.1,z+.2),(0,-.07,z+.4),(0,-.055,z+.5)],.0075,n=7,res=7),'metall','jaw',tint=STAHL);F.add(tr(prism([(-.032,-.03),(.032,-.03),(.02,.035),(-.02,.035)],.028,.006,2),(0,-.082,z+.335),(-11,0,0)),'metall','jaw',tint=MESSING)
    # Geigenbogen als Klinge
    s=[(tube([(0,0,-.1),(0,-.0,.1),(0,-.035,.5),(0,-.02,.92)],[.014,.013,.011,.008],n=15,res=8),'holz',DUNKEL,60),(tr(blade([(0,.007),(.06,.02),(.7,.018),(.83,.001)],.006),(0,.028,.06),(0,0,90)),'metall',STAHL,25),(tr(box(.03,.06,.09,.008,1),(0,.018,.02)),'schale',AUBERGINE,40),(tr(box(.024,.055,.05,.006,1),(0,.008,.9)),'metall',MESSING,40)];halte(F,s);return F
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
def geigenform(l,w,th,taille=.6):
    o=[];n=26
    for i in range(n+1):
        t=i/n;r=(.80 if t<.5 else 1.)*math.sin(math.pi*min(1,t*1.0))**.45;c=1-(1-taille)*math.exp(-((t-.47)/.085)**2)*1.15;o.append((w*r*c,l*(t-.5)))
    P=[(x,z) for x,z in o]+[(-x,z) for x,z in o[::-1][1:-1]];return prism(P,th,min(.014,th*.2),2)
def geige(F,bone,p,rot,l,w,th,farbe,sc=1.,loch=LICHT,steg=True):
    M=lambda b:tr(b,p,rot,sc);F.add(M(geigenform(l,w,th)),'holz',bone,tint=farbe,ang=40)
    for y in(-1,1): F.add(M(tr(join(tube([(x,0,z) for x,z in [q for q in _geigenrand(l,w*1.0)]],(.012 if w<.3 else .02),n=60,res=6,cap=False,up=(0,1,0))),(0,y*th*.5,0))),'holz',bone,tint=DUNKEL,ang=60)
    ff=[tube([(k*w*.42,-th*.53,l*.10),(k*w*.34,-th*.53,l*.06),(k*w*.44,-th*.53,-.02*l),(k*w*.36,-th*.53,-l*.1),(k*w*.46,-th*.53,-l*.12)],[(w*.03,.008)]+[(w*.045,.008)]*3+[(w*.03,.008)],n=17,res=6,up=(0,1,0)) for k in(-1,1)];F.add(M(join(*ff)),'licht',bone,tint=loch,wear=0)
    if steg: F.add(M(join(*[tube([(x*w*.16,-th*.62,-l*.34),(x*w*.13,-th*.95,-l*.02),(x*w*.07,-th*.66,l*.5)],w*.012+.0012,n=7,res=5) for x in(-1,-.33,.33,1)])),'metall',bone,tint=STAHL);F.add(M(join(tr(prism([(-w*.24,-.0),(w*.24,0),(w*.18,th*.42),(-w*.18,th*.42)],w*.05,.004,1),(0,-th*.5,-l*.02),(90,0,0)) if 0 else tr(box(w*.5,th*.42,w*.06,.004,1),(0,-th*.72,-l*.02)),tr(prism([(-w*.1,0),(w*.1,0),(w*.2,l*.2),(-w*.2,l*.2)],.02,.004,1),(0,-th*.6,-l*.42)))),'schale',bone,tint=AUBERGINE)
def _geigenrand(l,w,taille=.6):
    o=[];n=26
    for i in range(n+1): t=i/n;r=(.80 if t<.5 else 1.)*math.sin(math.pi*t)**.45;c=1-(1-taille)*math.exp(-((t-.47)/.085)**2)*1.15;o.append((w*r*c,l*(t-.5)))
    return o+[(-x,z) for x,z in o[::-1][1:]]
def bein_spinne(F,i,q,r,k,farbe,g,blatt_=None):
    P=[F.bones[f'l{c}{i}{q}'][1:] for c in 'abc'];F.add(join(glied(*P[0],r*1.1,r*.95),gelenk(P[0][1],r*1.12,u=10)),'schale',f'la{i}{q}',tint=farbe);F.add(join(glied(*P[1],r*.95,r*.7),gelenk(P[1][1],r*.85,u=10)),'schale',f'lb{i}{q}',tint=farbe)
    a,b=P[2];F.add(tube([a,a.lerp(b,.5),b],[r*.72,r*.5,.003],n=6,res=8),'schale',f'lc{i}{q}',tint=farbe);m=P[1][0].lerp(P[1][1],.5);d=(P[1][1]-P[1][0]).normalized()
    F.add(tr(lathe([(r*.8,-r*.5),(r*1.05,-r*.45),(r*1.05,r*.45),(r*.8,r*.5)],12),m,tuple(math.degrees(v) for v in d.to_track_quat('Z','Y').to_euler())),'metall',f'lb{i}{q}',tint=g)
    if blatt_: L=Laub(blatt_,i+7);ring(L,P[0][0].lerp(P[0][1],.72),r*.8,r*.8,7,r*4.4,r*1.25,.5,runter=(P[0][0]-P[0][1]));L.in_(F,f'la{i}{q}')
@eigen(licht=(1.,.85,.10),AUBERGINE=(.80,.44,.015),BRAUN=(.36,.012,.012),OCKER=(.50,.03,.015),MESSING=(.02,.018,.02),PFLAUME=(.02,.018,.02),DUNKEL=(.03,.01,.01),CREME=(.03,.025,.03))
def geigling():
    """Kirschrote kleine Geige mit wespengelben Beinen auf acht Beinen, die Schnecke ist der Kopf"""
    F=Fig('geigling',.62);spinnenrig(F,(38,72,108,146));N=mix(BRAUN,OCKER,.3)
    geige(F,'abd',(0,.36,.56),(-72,0,0),.72,.235,.15,N) if 0 else geige(F,'abd',(0,.32,.62),(-66,0,0),.78,.25,.15,N)
    F.add(join(tr(sph(.14,1.,1.15,.8,14,10),(0,-.06,.45)),tr(sph(.09,1,1,.85,12,8),(0,-.2,.46))),'schale','body',tint=AUBERGINE);F.add(join(*[tr(reif((0,0,0),.128-.012*i,.010,.012,seg=18),(0,.03-.07*i,.455),(90,0,0)) for i in range(3)]),'schale','body',tint=MESSING)
    for x,z,r in((.045,.5,.03),(.085,.47,.018),(.025,.555,.018)): auge(F,(x,-.262+abs(x)*.7+(z-.5)*.9*(z>.5),z),r,None,li=(1.,.35,.12),bone='body')
    F.add(tube([(0,.0,.56),(0,-.03,.72),(0,-.06,.84),(0,-.13,.87),(0,-.14,.8),(0,-.1,.8)],[.03,.028,.03,.03,.024,.012],n=19,res=9),'holz','body',tint=N);F.add(join(*[tr(sph(.018,1.6,1,.7,8,6),(k*.05,-.045+.0*i,.73+i*.05)) for k in(-1,1) for i in range(2)]),'schale','body',tint=AUBERGINE)
    for q,s in(('L',1),('R',-1)): F.add(tube([(s*.05,-.26,.43),(s*.065,-.33,.36),(s*.03,-.34,.27)],[.026,.022,.001],n=8,res=7),'bein','fang'+q,tint=CREME);F.add(tube([(s*.1,-.22,.4),(s*.15,-.34,.42),(s*.14,-.42,.3)],[.02,.02,.012],n=8,res=6),'schale','palp'+q,tint=PFLAUME)
    for i in range(4):
        for q in 'LR': bein_spinne(F,i,q,.034,1,AUBERGINE,MESSING)
    return F
def robe(F,T,S,u=.31):
    def r():
        b=lathe([(.14,1.06),(.16,.95),(.205,.6),(.26,.25),(u,.04)],45,1.05,.92,0,360,0,18)
        for v in b.verts: a=math.atan2(v.co.x,-v.co.y);t=max(0,1-v.co.z);k=1+t*.09*math.sin(a*9);v.co.x*=k;v.co.y*=k
        return solid(b,.01)
    def wf(c): t=max(0,min(1,(1.02-c.z)/.9));s=max(0,min(1,c.x*4+.5));return {'pelvis':1.02-t*.62,'thigh.L':t*.42*s,'thigh.R':t*.42*(1-s),'shin.L':t*t*.26*s,'shin.R':t*t*.26*(1-s)}
    F.add(r(),'stoff','pelvis',tint=T,ang=70,wf=wf,tintf=lambda c:(1,1,1) if c.z>.115 else tuple(a/max(b,.01) for a,b in zip(S,T)));return wf
@eigen(licht=(.25,.75,1.),PFLAUME=(.035,.16,.42),BRAUN=(.86,.86,.85),GREIGE=(.70,.71,.74),DUNKEL=(.16,.17,.21),CREME=(.90,.90,.88),NACHT=(.62,.63,.66),AUBERGINE=(.02,.05,.13),OCKER=(.10,.10,.12),MESSING=(.68,.71,.78))
def eulchor():
    """Schnee-Eule als Chorknabe in Eisblau und Silber: runder Gesichtsschleier, Robe, Notenbuch und Leuchterstab"""
    F=Fig('eulchor',1.);rig(F,umhang=True,kiefer=False);T=PFLAUME;B=mix(BRAUN,GREIGE,.35);robe(F,T,CREME)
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
    # Leuchterstab rechts, Notenbuch links
    a,b=fenster(.06,.13,.045);s=[(tube([(0,0,-.72),(0,0,.0),(0,0,.62)],[.013,.015,.013],n=5,res=9),'holz',DUNKEL,60),(tr(tr(mond(.13,.024,.4),(0,0,0),(0,-90,0)),(0,0,.76)),'metall',MESSING,35),(tr(a,(0,0,.7)),'metall',MESSING,35),(join(tr(b.copy(),(0,.04,.7)),tr(b,(0,0,.7))),'licht',(1.,.3,.12),30),(reif((0,0,.6),.014,.025,.012,seg=12),'metall',MESSING,40)];halte(F,s)
    F.add(join(*[tr(box(.15,.022,.24,.006,1),(.315+k*.07,-.1,.86),(0,0,k*16)) for k in(-1,1)]),'leder','grip.L',tint=NACHT);F.add(join(*[tr(box(.135,.02,.22),(.315+k*.066,-.114,.86),(0,0,k*16)) for k in(-1,1)]),'feder','grip.L',tint=CREME);F.add(join(*[tr(box(.1,.004,.006),(.315+k*.066,-.126,.79+.035*i),(0,0,k*16)) for k in(-1,1) for i in range(5)]),'schale','grip.L',tint=AUBERGINE);return F
JG=dict(J,sh=(.3,.01,1.4),el=(.39,.03,1.1),wr=(.43,-.03,.84),ha=(.435,-.05,.75),hip=(.15,0,.86),knee=(.17,-.02,.47),ank=(.17,.02,.09),toe=(.18,-.14,.03))
@eigen(licht=(1.,.24,.03),MESSING=(.50,.10,.035),BRAUN=(.055,.052,.058),PFLAUME=(.10,.095,.10),NACHT=(.045,.042,.045),GREIGE=(.42,.07,.02),CREME=(.5,.1,.03),AUBERGINE=(.028,.025,.028),DUNKEL=(.62,.55,.42),OCKER=(.2,.05,.03))
def gloeckner():
    """Rußschwarze Eisenglocke mit Glut im Inneren: der Helm ist eine Glocke mit Lichtschlitz, Körper aus schwerem Panzer"""
    F=Fig('gloeckner',1.08);rig(F,umhang=True,J=JG);D=AUBERGINE;M=mix(MESSING,BRAUN,.93);M2=mix(MESSING,BRAUN,.15)
    F.add(tr(glocke(.31,.62,30),(0,.0,.9),(0,0,0),(1.05,.88,1)),'metall','chest',tint=M,ang=50,wf=lambda c:{'chest':1} if c.z>1.15 else {'chest':.5,'spine':.35,'pelvis':.15});F.add(join(*[reif((0,0,.9+h*.62),.31*f,.014,.014,1.05,.88,seg=30) for h,f in((.04,1.0),(.17,.83),(.5,.63))]),'metall','chest',tint=M2,wf=lambda c:{'chest':1} if c.z>1.15 else {'chest':.5,'spine':.35,'pelvis':.15})
    A=[];B=[]
    for a in(-38,0,38): x,y=fenster(.06,.16,.03);R=Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation((0,-.205,1.05))@Matrix.Rotation(math.radians(-12),4,'X');x.transform(R);y.transform(R);A.append(x);B.append(y)
    F.add(join(*A),'metall','chest',tint=MESSING);F.add(join(*B),'licht','chest',tint=(1.,.38,.12),wear=0);F.add(join(*[tr(lathe([(.022,0),(.015,.04),(.001,.12)],8),(math.sin(a)*.20,-math.cos(a)*.17,1.42),(math.degrees(math.cos(a))*.85,math.degrees(math.sin(a))*.85,0)) for a in np.linspace(0,math.tau,11)[:-1]]),'metall','chest',tint=M2)
    # Helm
    h=1.5;F.add(tr(glocke(.165,.36,26),(0,0,h)),'metall','head',tint=M,ang=50);F.add(join(reif((0,0,h+.02),.16,.014,.014,seg=26),reif((0,0,h+.215),.098,.009,.01,seg=22),tr(lathe([(.02,0),(.042,.02),(.02,.05),(.03,.075),(.001,.12)],12),(0,0,h+.35))),'metall','head',tint=M2);x,y=[],[]
    for k in(-1,1): a,b=fenster(.036,.085,.03);R=Matrix.Rotation(math.radians(k*24),4,'Z')@Matrix.Translation((0,-.117,h+.08))@Matrix.Rotation(math.radians(-13),4,'X');a.transform(R);b.transform(R);x.append(a);y.append(b)
    F.add(join(*x),'metall','head',tint=MESSING);F.add(join(*y),'licht','head',tint=(1.,.3,.1),wear=0)
    for k in(-1,1): F.add(tube([(k*.09,.0,h+.25),(k*.2,.01,h+.29),(k*.28,-.02,h+.42),(k*.24,-.05,h+.54)],[.036,.034,.024,.001],n=16,res=9),'schale','head',tint=DUNKEL)
    # Glieder
    F.pairadd(lambda:tr(glocke(.16,.2,22),(.34,.01,1.33),(0,26,0)),'metall','uarm',tint=M,ang=50);F.pairadd(lambda:tr(reif((0,0,.02),.155,.014,.014),(.34,.01,1.33),(0,26,0)),'metall','uarm',tint=M2);F.pairadd(lambda:join(glied(JG['sh'],JG['el'],.075,.06),gelenk(JG['el'],.07)),'schale','uarm',tint=D);F.pairadd(lambda:join(glied(JG['el'],JG['wr'],.068,.055,1.25)),'schale','farm',tint=D);F.pairadd(lambda:tr(lathe([(.06,-.12),(.075,-.09),(.088,.06),(.08,.09)],18),(.41,-.0,.98),(-12,-8,0)),'metall','farm',tint=M,ang=50);F.pairadd(lambda:hand(JG,1.3),'schale','hand',tint=D,ang=60)
    F.pairadd(lambda:join(glied(JG['hip'],JG['knee'],.11,.075),gelenk(JG['knee'],.082)),'schale','thigh',tint=D);F.pairadd(lambda:tr(lathe([(.06,-.24),(.072,-.2),(.095,.02),(.082,.08)],18),(.17,.0,.36)),'metall','shin',tint=M,ang=50);F.pairadd(lambda:join(tr(sph(.085,.85,1.5,.75,14,9),(.175,-.05,.05))),'schale','foot',tint=D);rock(F,8,.085,.1,.42,.95,.23,.2,NACHT,GREIGE,5,.2,.16,None);fl=bahn(.17,.27,1.05,.012,zack=.14);F.add(tr(fl,(0,.33,1.36)),'stoff','cape1',tint=PFLAUME,wf=umhangw(F));F.add(tr(borte(.17,.27,1.05,.14),(0,.33,1.36)),'feder','cape1',tint=GREIGE,wf=umhangw(F))
    # Klöppel als Streitkolben
    s=[(tube([(0,0,-.16),(0,0,.3),(0,0,.72)],[.02,.022,.026],n=5,res=10),'metall',mix(STAHL,RUSS,.5),50),(lathe([(.026,.6),(.05,.64),(.1,.74),(.115,.84),(.085,.94),(.03,.98),(.001,1.03)],16),'metall',M2,50),(join(*[reif((0,0,-.1+.05*i),.021,.018,.007,seg=12) for i in range(5)]),'leder',OCKER,50)];halte(F,s);return F
ALLE=dict(metronom=(metronom,.8),fledder=(fledder,.75),geigling=(geigling,.7),eulchor=(eulchor,.75),gloeckner=(gloeckner,.8))
if __name__=='__main__': bauen(ALLE,sys.argv[1:])
