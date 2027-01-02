# Die vier Kobolde des Schatzrenners. Jeder hat EINE Idee, die man von hinten sofort sieht (die Kamera läuft hinterher):
# fips = Rucksack voller Gold, nika = Kapuzenumhang mit Ohren, bolko = Ritter aus Küchengeschirr, funkel = riesiger Zauberhut.
# Aufruf: python3 kobolde.py fips|nika|bolko|funkel [bild]
from werk import *
from kit import _bm
import bewegung
J=dict(root=((0,0,0),(0,0,.1)),pelvis=((0,0,.36),(0,0,.44)),spine=((0,0,.44),(0,0,.54)),chest=((0,0,.54),(0,0,.66)),head=((0,0,.67),(0,0,1.0)))
for k,q in((1,'L'),(-1,'R')): J.update({'ohr.'+q:((k*.205,.0,.90),(k*.36,.03,1.0)),'ohr2.'+q:((k*.36,.03,1.0),(k*.55,.06,1.10)),'uarm.'+q:((k*.150,.005,.590),(k*.265,.015,.465)),'farm.'+q:((k*.265,.015,.465),(k*.345,-.03,.34)),'hand.'+q:((k*.345,-.03,.34),(k*.375,-.05,.26)),'thigh.'+q:((k*.085,0,.36),(k*.098,-.012,.215)),'shin.'+q:((k*.098,-.012,.215),(k*.105,.012,.075)),'foot.'+q:((k*.105,.012,.075),(k*.112,-.12,.03))})
J.update({'zip1':((0,.13,.62),(0,.24,.52)),'zip2':((0,.24,.52),(0,.34,.40)),'zip3':((0,.34,.40),(0,.42,.27)),'hut1':((0,.02,1.08),(0,.06,1.28)),'hut2':((0,.06,1.28),(0,.14,1.46))})
VATER=dict(pelvis='root',spine='pelvis',chest='spine',head='chest',zip1='chest',zip2='zip1',zip3='zip2',hut1='head',hut2='hut1')
for q in 'LR': VATER.update({'ohr.'+q:'head','ohr2.'+q:'ohr.'+q,'uarm.'+q:'chest','farm.'+q:'uarm.'+q,'hand.'+q:'farm.'+q,'thigh.'+q:'pelvis','shin.'+q:'thigh.'+q,'foot.'+q:'shin.'+q})
def rig(J,VATER):
    a=bpy.data.armatures.new('Rig');o=bpy.data.objects.new('Rig',a);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
    for b in J: e=a.edit_bones.new(b);e.head=J[b][0];e.tail=Vector(J[b][0])+Vector((0,.06,0));e.roll=0   # alle Achsen = Weltachsen
    for b,v in VATER.items(): a.edit_bones[b].parent=a.edit_bones[v]
    bpy.ops.object.mode_set(mode='OBJECT');return o
def verlauf(a,b,z0,z1,nase=None,rot=.35):
    A,B_=hx(a),hx(b)
    def f(P):
        t=np.clip((P[:,2]-z0)/(z1-z0),0,1)[:,None];C=A*(1-t)+B_*t
        if nase is not None: n=np.clip(1-np.linalg.norm(P-np.array(nase[0]),axis=1)/nase[1],0,1)[:,None];n=np.clip(n*1.5,0,.85);C=C*(1-n)+hx(nase[2])*n
        return C
    return f
def kobold(name,haut,haut2,rosa,auge='ffc62e',bauch=1.,dicke=1.,ohr=1.,nase=1.,braue=-14,bein='5a4030',stiefel='4a2e1e',sohle='2a1c14',hemd='b8a07c',aerm=None,lid=6):
    F=Ding(name,J);h=.0105
    # Kopf: breiter Schädel, kräftiger Kiefer, lange krumme Nase
    T=Ton((-.32,-.50,.60),(.32,.30,1.16),h);T.plus(ell((0,.01,.905),(.232,.212,.190)),0).plus(ell((0,-.035,.785),(.196,.165,.118)),.09).beide(lambda k:ell((k*.125,-.105,.800),(.075,.070,.062)),.05)
    T.beide(lambda k:ell((k*.090,-.175,.975),(.085,.045,.030),(0,k*braue,0)),.035).beide(lambda k:ell((k*.092,-.215,.900),(.066,.040,.058)),.02,True)
    T.plus(seil_([(0,-.17,.900),(0,-.27*nase,.885),(0,-.355*nase,.835),(0,-.375*nase,.775)],[.036,.046,.052,.030]),.035).beide(lambda k:ell((k*.040,-.285*nase,.845),(.032,.036,.026)),.02)
    T.minus(seil_([(-.118,-.150,.770),(-.06,-.225,.738),(.03,-.235,.738),(.125,-.150,.790)],[.007,.013,.013,.006]),.012).plus(ell((0,-.165,.700),(.060,.040,.036)),.04)
    F.add(T.netz(1),verlauf(haut2,haut,.66,.95,((0,-.37*nase,.79),.15,rosa)),'head',ziel=3600,glatt=80)
    F.add(tube([(-.118,-.150,.770),(-.06,-.214,.740),(.03,-.222,.740),(.125,-.150,.790)],[.005,.010,.010,.004],n=12,res=6),'2a1210','head')
    for x,z,l,d in((.055,.745,.034,1),(-.035,.741,.022,1)): F.add(tube([(x,-.214,z-.006),(x+.004,-.224,z+l*.5),(x+.008,-.222,z+l)],[.012,.010,.002],n=5,res=7),'fff2d2','head')
    for k in(1,-1):
        q='L' if k>0 else 'R';M=Vector((k*.092,-.188,.902))
        F.add(tr(sph(.060,1,.72,1.02,18,12),M),'fffdf2','head');r=Vector((k*.085,-1,-.02)).normalized()   # Augapfel, Iris, Pupille, Glanz als Scheiben davor
        def scheibe(rd,v,f,dx=0,dz=0,m='matt'): b=lathe([(rd,0),(rd*.7,rd*.16),(0,rd*.22)],16);b.transform(r.to_track_quat('Z','Y').to_matrix().to_4x4());F.add(tr(b,M+r*v+Vector((dx,0,dz))),f,'head',m=m)
        scheibe(.040,.0395,(auge,'ff8a1a'));scheibe(.021,.0475,'140a06');scheibe(.0095,.0530,'ffffff',-.012,.016)
        F.add(tr(lathe([(.066,-.004),(.065,.016),(.052,.041),(.030,.059),(0,.066)],18,1,.80),M+Vector((0,.002,.004)),(lid,k*braue*.9,0)),haut,'head',glatt=70)   # Lid
        # Ohr: großes spitzes Blatt, innen rosa
        o=ohr;L=[(k*.175,.0,.885),(k*.27,.005,.935+.0*o),(k*.38*(.5+.5*o),.030,1.00),(k*.56*(.4+.6*o),.062,1.10)];B=[q_ for q_ in ('ohr.'+q,'ohr2.'+q)]
        F.add(tube(L,[(.030,.050),(.032,.088*o**.5),(.024,.070*o**.5),(.004,.004)],n=14,res=12),lambda P,k=k:verlauf(haut,rosa,.20,.62)(np.stack([P[:,0]*0,P[:,1],np.abs(P[:,0])],1)),['head']+B,glatt=80,w=lambda P,q=q:ohrgew(P,q))
        L2=[(x,y-.017,z-.004) for x,y,z in L];F.add(tube([L2[0],L2[1],L2[2],tuple(Vector(L2[2]).lerp(Vector(L2[3]),.72))],[(.016,.022),(.018,.060*o**.5),(.014,.044*o**.5),(.002,.003)],n=12,res=10),rosa,B,glatt=80,w=lambda P,q=q:ohrgew(P,q))
    # Körper: Birnenbauch, kurzer Hals
    T=Ton((-.26,-.28,.24),(.26,.26,.74),h);T.plus(ell((0,-.012,.420),(.150*bauch,.135*bauch,.120)),0).plus(ell((0,.0,.560),(.135*dicke,.108*dicke,.105)),.07).plus(ell((0,0,.68),(.075,.070,.07)),.04);F.add(T.netz(1),hemd,['pelvis','spine','chest'],ziel=1100,ver=.35,glatt=80)
    for k in(1,-1):
        q='L' if k>0 else 'R';s,e,w_=[Vector(J[n+q][0]) for n in('uarm.','farm.','hand.')];x0,x1=sorted((k*.08,k*.48))
        # Arm
        T=Ton((x0,-.14,.28),(x1,.12,.68),.0095);T.plus(seil_([s-Vector((k*.04,0,-.005)),s,e,e.lerp(w_,.45),w_],[.056*dicke,.060*dicke,.045*dicke,.048*dicke,.036*dicke]),0);F.add(T.netz(1),verlauf(haut2,haut,.3,.6),['chest','uarm.'+q,'farm.'+q,'hand.'+q],ziel=620,glatt=80)
        if aerm: T=Ton((x0,-.14,.36),(x1,.14,.70),.0095);T.plus(seil_([s-Vector((k*.03,0,-.005)),s,s.lerp(e,.80)],[.066*dicke,.073*dicke,.070*dicke]),0);F.add(T.netz(1),aerm,['chest','uarm.'+q],ziel=380,ver=.3,glatt=80)
        # Hand: große lockere Faust mit drei dicken Fingern und Daumen
        g=1.3;H=w_+Vector((k*.022,-.020,-.060));T=Ton(H-Vector((.13,.14,.13)),H+Vector((.13,.13,.12)),.0075);T.plus(ell(H,(.048*g,.050*g,.050*g),(0,k*12,0)),0)
        for i in range(3): y=(-.034+i*.033)*g;T.plus(seil_([H+Vector((k*.022*g,y,-.010)),H+Vector((k*.024*g,y-.004,-.050*g)),H+Vector((-k*.012*g,y-.006,-.054*g))],[.0205*g,.020*g,.018*g]),.010)
        T.plus(seil_([H+Vector((-k*.022*g,-.030*g,.006)),H+Vector((-k*.040*g,-.052*g,-.018*g)),H+Vector((-k*.022*g,-.058*g,-.044*g))],[.020*g,.019*g,.015*g]),.010);F.add(T.netz(1),verlauf(haut2,haut,.2,.34),'hand.'+q,ziel=620,glatt=80)
        # Bein und großer Stiefel mit umgeschlagenem Schaft
        h_,n,a=[Vector(J[x+q][0]) for x in('thigh.','shin.','foot.')];x0,x1=sorted((k*.005,k*.20));T=Ton((x0-.02,-.13,.05),(x1+.02,.14,.46),.0095);T.plus(seil_([h_+Vector((0,0,.03)),h_.lerp(n,.5),n,a],[.082*dicke,.078*dicke,.058*dicke,.048]),0);F.add(T.netz(1),bein,['pelvis','thigh.'+q,'shin.'+q],ziel=460,ver=.3,glatt=80)
        T=Ton((a.x-.11,-.24,-.02),(a.x+.11,.14,.22),.0085);T.plus(seil_([a+Vector((0,.002,.085)),a],[.058,.062]),0).plus(seil_([(a.x,.032,.050),(a.x+k*.006,-.06,.050),(a.x+k*.014,-.135,.052)],[.055,.060,.064]),.03).plus(ell((a.x+k*.016,-.180,.075),(.040,.040,.036)),.03).minus(quader((a.x,0,-.08),(1,1,.2),0),.003);F.add(T.netz(1),stiefel,['shin.'+q,'foot.'+q],ziel=760,ver=.25,glatt=80)
        F.add(tr(reifen_((.064,.067),.016),(a.x,.012,.158),(0,0,0)),sohle if name!='bolko' else 'c8ccd4','shin.'+q,glatt=80)
        L=[(a.x+k*(.007-.010*math.cos(w))+math.sin(w)*(.066+.006*math.cos(w)),-.070+math.cos(w)*-.152) for w in np.linspace(0,math.tau,21)[:-1]];b=prism(L,.026,.006,1);b.transform(Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,.013),(0,0,0,1))));bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);F.add(b,sohle,'foot.'+q)
    return F
def reifen_(r,d,n=22,res=8,hoch=1.):
    """Ring um z; r = (rx, ry)"""
    vs=[];fs=[]
    for i in range(n):
        a=math.tau*i/n
        for j in range(res): t=math.tau*j/res;vs.append((math.sin(a)*(r[0]+math.cos(t)*d),math.cos(a)*(r[1]+math.cos(t)*d),math.sin(t)*d*hoch))
    for i in range(n):
        for j in range(res): fs.append((i*res+j,i*res+(j+1)%res,(i+1)%n*res+(j+1)%res,(i+1)%n*res+j))
    b=_bm(vs,fs);bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);return b
def ohrgew(P,q):
    x=np.abs(P[:,0]);a=np.clip((x-.19)/.08,0,1);b=np.clip((x-.30)/.14,0,1);return {'head':1-a,'ohr.'+q:a*(1-b),'ohr2.'+q:a*b}
def muenze(r,d): return lathe([(0,d*.35),(r*.74,d*.25),(r*.80,d*.5),(r,d*.4),(r,-d*.5)],11)
def guertel(F,f='3c2415',s='f0b93a',b=1.,z=.455):
    F.add(tr(reifen_((.149*b,.134*b),.017,26,8,1.6),(0,-.010,z)),f,['pelvis','spine'],glatt=80);F.add(tr(prism([(-.034,-.030),(.034,-.030),(.034,.030),(-.034,.030)],.022,.006,2),(0,-.155*b,z)),s,'pelvis',m='metall');F.add(tr(box(.034,.012,.028,.003),(0,-.170*b,z)),f,'pelvis')
def falte(n,a,tief=.012): return lambda w:tief*math.sin(w*n+a)
def zipfel(pts,br,d,farbe,F,bones,n=16,w=None,saum=None):
    """Stoffbahn entlang pts, Breite br (Liste), leicht gewellt"""
    C=spline([tuple(p)+(b,) for p,b in zip(pts,br)],n);m=9;vs=[]
    for i,c in enumerate(C):
        for j in range(m): u=j/(m-1)*2-1;vs.append((c[0]+u*c[3],c[1]+.018*math.cos(u*6+i*.25)*min(1,i/4),c[2]-.03*u*u))
    b=_bm(vs,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]);b=solid(b,d);F.add(b,farbe,bones,glatt=70,ver=.0,w=w)
def zipgew(P):
    t=np.clip((.66-P[:,2])/.40,0,1)*3;W={'chest':np.clip(1-t*2.5,0,1)};r=1-W['chest'];a=np.clip(t-1,0,1);b=np.clip(t-2,0,1);W['zip1']=r*(1-a);W['zip2']=r*a*(1-b);W['zip3']=r*a*b;return W
# ------------------------------------------------------------------ Fips: Schatzjäger
def fips():
    F=kobold('fips','35b3a2','1f7d7c','f08a6c',hemd='e9d9b4',aerm='e9d9b4',bein='6b4a2e',stiefel='7a4424',sohle='c98a4a')
    # Weste mit offener Front
    S=lathe([(.168,.395),(.162,.46),(.155,.55),(.140,.625),(.088,.680)],34,1,.90,38,322,.014,16);F.add(S,('7c3520','b4552c'),['pelvis','spine','chest'],glatt=60)
    F.add(tr(reifen_((.166,.150),.011,30,6,1.5),(0,0,.400)),'f0b93a',['pelvis','spine'],glatt=80) if 0 else None
    guertel(F,b=1.06)
    # roter Schal mit zwei flatternden Enden
    F.add(tr(reifen_((.098,.094),.036,24,10,.85),(0,-.002,.668),(6,0,0)),('b3201f','ea4436'),['chest','head'],glatt=80)
    zipfel([(.085,.05,.675),(.215,.16,.665),(.275,.31,.56),(.285,.44,.40)],[.028,.048,.060,.074],.010,lambda P:verlauf('ffd25a','e23a30',.43,.435)(P),F,None,w=zipgew)
    # Kopf: Lederkappe mit Schutzbrille, die auf der Stirn sitzt
    K=lathe([(.246,.0),(.247,.030),(.236,.090),(.190,.150),(.110,.188),(0,.200)],34,1,.92,n=16);F.add(tr(solid(K,-.014),(0,.022,.955),(-13,0,0)),('6a3a1e','a2622f'),'head',glatt=70)
    for a in(0,60,120): F.add(tr(tube([(math.sin(t)*.243*(math.cos(math.radians(a))),math.sin(t)*.224*math.sin(math.radians(a)),.022+.184*math.cos(t)**.8 if math.cos(t)>0 else .02) for t in np.linspace(-1.5,1.5,13)],.0075,n=17,res=5),(0,.022,.955),(-13,0,0)),'d8a25e','head')
    F.add(tr(reifen_((.250,.230),.016,34,8,1.3),(0,.022,.962),(-13,0,0)),'4a2815','head',glatt=80)
    for k in(1,-1): B=Vector((k*.076,-.200,1.062));F.add(tr(lathe([(.060,0),(.064,.014),(.062,.034),(.050,.040),(.046,.030)],20),B,(62,0,k*14)),'f0b93a','head',m='metall',glatt=50);F.add(tr(lathe([(.049,.026),(.030,.036),(0,.040)],18),B,(62,0,k*14)),('1f6f9c','8fe6ff'),'head',glatt=80)
    F.add(tr(box(.036,.02,.020,.006),(0,-.216,1.076),(-28,0,0)),'f0b93a','head',m='metall')
    # Rucksack: praller Ledersack, oben quillt Gold heraus, Schlafrolle darunter
    ab=len(F.T);T=Ton((-.26,.06,.26),(.26,.50,.92),.011);T.plus(ell((0,.235,.480),(.178,.130,.165)),0).plus(ell((0,.215,.640),(.150,.108,.090)),.08).minus(ell((0,.215,.755),(.118,.082,.080)),.015);T.drauf(lambda P:.006*np.sin(np.arctan2(P[...,0],P[...,1]-.23)*9)*np.clip((.66-P[...,2])*6,0,1));F.add(T.netz(1),('8a4f24','c98443'),'chest',ziel=1700,glatt=80)
    F.add(tr(reifen_((.140,.100),.019,28,8),(0,.217,.708)),'f3d9a0','chest',glatt=80)
    G=ell((0,.215,.705),(.122,.085,.062));T=Ton((-.16,.08,.62),(.16,.34,.82),.011);T.plus(G,0);F.add(T.netz(1),'d9962a','chest',ziel=260,glatt=30,m='metall')
    r=random.Random(4)
    for i in range(20): a=r.uniform(0,math.tau);d=r.uniform(.1,1)**.5;z=.706+.060*(1-d*d)**.5;F.add(tr(muenze(.036,.013),(math.cos(a)*d*.108,.215+math.sin(a)*d*.074,z+.008),(r.uniform(-45,45),r.uniform(-45,45),0)),('ffcf3f','ffe27a'),'chest',m='metall',glatt=40)
    F.add(tr(lathe([(0,.058),(.030,.030),(.040,.0),(0,-.060)],6),(.035,.20,.790),(14,-18,0)),('e0245e','ff8fb0'),'chest',glatt=10)
    F.add(tr(tube([(-.185,0,0),(.185,0,0)],.064,n=3,res=16),(0,.265,.300)),('2f6f8f','49a3c0'),'chest',glatt=50)
    for k in(1,-1):
        F.add(tr(reifen_((.067,.067),.010,18,6),(k*.095,.265,.300),(0,90,0)),'5a3018','chest',glatt=80);F.add(tr(lathe([(0,.006),(.046,.004),(.050,0)],16),(k*.187,.265,.300),(0,k*90,0)),'bfe6ee','chest')
        gurt(F,k) if 0 else F.add(tube([(k*.085,.115,.690),(k*.112,.02,.690),(k*.120,-.085,.600),(k*.130,-.095,.500),(k*.140,.03,.420),(k*.115,.14,.400)],[(.007,.021)]*6,n=18,res=8),'5a3018',['chest','spine'],glatt=60)
        F.add(tr(box(.050,.020,.062,.008),(k*.078,.363,.520),(-8,0,0)),'5a3018','chest');F.add(tr(box(.032,.014,.026,.005),(k*.078,.376,.500),(-8,0,0)),'f0b93a','chest',m='metall')
    gr=Matrix.Translation((0,.10,.50))@Matrix.Diagonal((1.22,1.16,1.14,1))@Matrix.Translation((0,-.10,-.50))
    for o in F.T[ab:]: o.data.transform(gr)
    return F
# ------------------------------------------------------------------ Nika: Schleicherin
def nika():
    F=kobold('nika','9a8fd0','675aa6','ff9ab0',auge='7dffcf',bauch=.84,dicke=.88,ohr=1.12,nase=.88,braue=-20,hemd='3a2c52',aerm='3a2c52',bein='2c2340',stiefel='463362',sohle='1a1426',lid=16)
    guertel(F,'1e1630','c9d2e6',.92)
    # Kapuze (weich, mit Spitze nach hinten) und Halstuch
    T=Ton((-.34,-.30,.60),(.34,.46,1.24),.011);T.plus(ell((0,.045,.915),(.262,.245,.232)),0).plus(seil_([(0,.16,1.03),(0,.28,1.10),(0,.40,1.07)],[.13,.075,.016]),.08).plus(ell((0,.05,.700),(.165,.135,.075)),.08).minus(ell((0,-.20,.865),(.208,.245,.198)),.02).minus(ell((0,.02,.89),(.236,.215,.205)),.005).beide(lambda k:ell((k*.27,-.02,.935),(.075,.058,.064)),.02,True);F.add(T.netz(1),verlauf('3b1f78','7c46d6',.68,1.12),['head'],ziel=3000,glatt=80,w=lambda P:{'chest':np.clip((.74-P[:,2])/.08,0,1),'head':1-np.clip((.74-P[:,2])/.08,0,1)})
    F.add(tube([(math.sin(a)*.213,-.118-.02*math.cos(a)-.04*(1-abs(math.sin(a))),.862+math.cos(a)*.206) for a in np.linspace(0,math.tau,25)],.0135,n=40,res=7,cap=False),'e8b64a',['head'],glatt=80)
    F.add(tr(reifen_((.104,.100),.030,24,10,.9),(0,0,.672),(8,0,0)),('c03a6a','ff6f9c'),['chest','head'],glatt=80)
    # Umhang mit gezacktem Saum
    n,m=15,21;vs=[]
    for i in range(n):
        t=i/(n-1)
        for j in range(m): u=j/(m-1)*2-1;a=u*(1.25+.15*t);r=.135+.150*t**.8+.016*math.sin(u*11)*t;z=.685-.43*t-(.045*abs(math.sin(u*math.pi*2.5)) if i==n-1 else 0);vs.append((math.sin(a)*r*1.08,.005+math.cos(a)*(r+.085*t),z))
    b=solid(_bm(vs,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]),.010);F.add(b,verlauf('e8b64a','8a52e6',.262,.268) if 0 else verlauf('2f1866','7c46d6',.22,.66),None,glatt=70,w=zipgew)
    # zwei gekreuzte Dolche auf dem Rücken, silberne Mondspange
    for k in(1,-1):
        M=lambda b:tr(tr(b,sc=1.3),(k*.01,.262+.016*k,.530),(0,k*42,0))
        F.add(M(tr(blade([(-.20,.004),(-.17,.020),(.0,.026)],.008),(0,0,0))),('8fa0c0','eef4ff'),'chest',m='metall',glatt=25);F.add(M(tr(box(.088,.026,.020,.007),(0,0,.008))),'e8b64a','chest',m='metall');F.add(M(tube([(0,0,.012),(0,0,.105)],.0125,n=6,res=8)),'c03a6a','chest');F.add(M(tr(sph(.019,1,1,1,10,8),(0,0,.115))),'e8b64a','chest',m='metall')
    F.add(tr(prism([(math.sin(a)*.040,math.cos(a)*.040) for a in np.linspace(.6,5.68,14)]+[(math.sin(a)*.028+.010,math.cos(a)*.028) for a in np.linspace(5.3,.98,12)],.014,.003),(0,-.118,.655)),'eef4ff','chest',m='metall')
    return F
# ------------------------------------------------------------------ Bolko: Ritter aus Küchengeschirr
def bolko():
    F=kobold('bolko','d9784a','a34a2e','ff9a70',auge='bfe8ff',bauch=1.20,dicke=1.16,ohr=.92,nase=1.06,braue=-6,hemd='7a8292',aerm='8f98a8',bein='3f4a66',stiefel='6f7888',sohle='343a46')
    STAHL=('7d8798','dfe6f0')
    # Brustblech mit Nieten und Messingrand
    F.add(lathe([(.205,.385),(.212,.43),(.205,.50),(.186,.575),(.150,.640),(.098,.680)],34,1,.93,th=.014,n=18),STAHL,['pelvis','spine','chest'],m='metall',glatt=60);F.add(tr(reifen_((.212,.197),.015,34,8),(0,0,.392)),'e0a23a',['pelvis','spine'],m='metall',glatt=80);F.add(tr(reifen_((.108,.102),.020,26,8),(0,0,.680)),'e0a23a','chest',m='metall',glatt=80)
    F.add(tube([(0,-.198,.40),(0,-.205,.50),(0,-.176,.60)],[(.016,.010)]*3,n=8,res=8),'e0a23a',['spine','chest'],m='metall')
    guertel(F,'5a2f1a','e0a23a',1.48,.425)
    for k in(1,-1):
        q='L' if k>0 else 'R';s=Vector(J['uarm.'+q][0])   # Schultern: umgedrehte Kellen
        b=lathe([(.100,-.045),(.104,-.030),(.090,.022),(.055,.056),(0,.070)],22,n=12);F.add(tr(solid(b,-.012),s+Vector((k*.040,0,.022)),(0,k*34,0)),STAHL,'uarm.'+q,m='metall',glatt=60);F.add(tr(tr(reifen_((.103,.103),.0125,24,7),(0,0,-.040)),s+Vector((k*.040,0,.022)),(0,k*34,0)),'e0a23a','uarm.'+q,m='metall',glatt=80)
        e,w=Vector(J['farm.'+q][0]),Vector(J['hand.'+q][0]);d=(e-w).normalized().to_track_quat('Z','Y').to_matrix().to_4x4();b=lathe([(.056,-.055),(.068,.055)],20,th=.010);b.transform(d);F.add(tr(b,e.lerp(w,.55)),STAHL,'farm.'+q,m='metall',glatt=50)
    # Helm: Kochtopf mit Henkeln, Delle und Federbusch aus einem Pinsel
    M=lambda b:tr(b,(0,.022,1.005),(-9,3,0))
    F.add(M(lathe([(.262,-.035),(.256,.0),(.254,.150),(.240,.178),(.205,.190),(0,.194)],36,1,.94)),STAHL,'head',m='metall',glatt=40);F.add(M(tr(reifen_((.266,.250),.017,36,8),(0,0,-.030))),'e0a23a','head',m='metall',glatt=80)
    for k in(1,-1): F.add(M(tube([(k*.250,-.055,.095),(k*.318,-.050,.100),(k*.318,.050,.100),(k*.250,.055,.095)],.0145,n=14,res=8)),'4a5262','head',m='metall',glatt=80)
    F.add(M(tr(lathe([(.030,0),(.034,.014),(.016,.022),(.016,.050),(.030,.062),(.026,.078),(0,.084)],16),(0,0,.190))),'e0a23a','head',m='metall',glatt=50)
    for i in range(9): a=(i-4)*.15;F.add(M(tube([(math.sin(a)*.015,.0,.262),(math.sin(a)*.10,.05,.345-.02*abs(i-4)),(math.sin(a)*.17,.15,.365-.035*abs(i-4)),(math.sin(a)*.20,.235,.310-.045*abs(i-4))],[.014,.030,.030,.003],n=9,res=7)),('a31420','ff5a4a'),['head'],glatt=80)
    # Schild auf dem Rücken: großer Topfdeckel mit Griff und Stern
    D=lambda b:tr(b,(0,.225,.545),(-97,0,0))
    F.add(D(lathe([(.262,-.012),(.262,.010),(.225,.018),(.160,.052),(.060,.070),(0,.072)],40)),STAHL,'chest',m='metall',glatt=40);F.add(D(tr(reifen_((.258,.258),.019,40,8),(0,0,.0))),'e0a23a','chest',m='metall',glatt=80);F.add(D(tr(reifen_((.158,.158),.010,34,6),(0,0,.053))),'e0a23a','chest',m='metall',glatt=80)
    F.add(D(tr(lathe([(.030,0),(.022,.022),(.040,.040),(.046,.058),(.030,.074),(0,.078)],20),(0,0,.068))),'c0392b','chest',glatt=60)
    for i in range(8): a=i*math.tau/8;F.add(D(tr(sph(.015,1,1,.7,8,6),(math.sin(a)*.208,math.cos(a)*.208,.030))),'e0a23a','chest',m='metall')
    return F
# ------------------------------------------------------------------ Funkel: Zauberer
def funkel():
    F=kobold('funkel','e3b04c','b87a2c','ff8a5c',auge='7ad8ff',bauch=.98,dicke=.95,ohr=1.0,nase=1.12,braue=8,hemd='2f4fb8',aerm=None,bein='2a2f5a',stiefel='8a3a2a',sohle='4a1c16')
    BL=('1d2f86','3d6be8')
    # Robe mit weitem Saum, weicher Faltenwurf
    n,m=15,40;vs=[]
    for i in range(n):
        t=i/(n-1);z=.672-.500*t;r=.092+.115*min(1,t*2.2)**.7+.060*max(0,t-.45)
        for j in range(m): a=math.tau*j/m;q=r+.014*math.sin(a*8)*max(0,t-.35)*1.5;vs.append((math.sin(a)*q,-math.cos(a)*q*.94,z))
    b=_bm(vs,[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]);b=solid(b,.010)
    def rw(P):
        t=np.clip((.40-P[:,2])/.14,0,1)*.62;k=np.clip(P[:,0]/.07,-1,1)*.5+.5;u=np.clip((P[:,2]-.42)/.10,0,1);c=np.clip((P[:,2]-.52)/.08,0,1);return {'pelvis':(1-t)*(1-u),'spine':u*(1-c),'chest':c,'thigh.L':t*k,'thigh.R':t*(1-k)}
    F.add(b,verlauf(BL[0],BL[1],.17,.62),None,glatt=70,w=rw);F.add(tube([(math.sin(a)*.252,-math.cos(a)*.237,.178) for a in np.linspace(0,math.tau,33)],[(.026,.020)]*33,n=44,res=7,cap=False),'f2bd3c',None,glatt=80,w=rw)
    guertel(F,'f2bd3c','ffe9a8',1.43,.452)
    for k in(1,-1):   # Trompetenärmel
        q='L' if k>0 else 'R';s,e,w=[Vector(J[x+q][0]) for x in('uarm.','farm.','hand.')];F.add(solid(tube([s-Vector((k*.035,0,-.01)),s,e,e.lerp(w,.75)],[.066,.074,.070,.092],n=12,res=16,cap=False),.009),BL,['chest','uarm.'+q,'farm.'+q],glatt=70);d=(w-e).normalized();R_=reifen_((.090,.090),.0125,20,7);R_.transform(d.to_track_quat('Z','Y').to_matrix().to_4x4());F.add(tr(R_,e.lerp(w,.75)),'f2bd3c','farm.'+q,glatt=80)
    # Bart: dicke Büschel
    r=random.Random(3)
    for lage in range(3):
        for i in range(8-lage): x=(i-(7-lage)/2)/3.7;l=(.25-.050*lage)*(1-.45*abs(x)**1.5);y=-.190-.012*lage+.085*x*x;z=.752+.010*lage+.050*abs(x);F.add(tube([(x*.145,y,z),(x*.150,y-.040,z-l*.35),(x*.120+r.uniform(-.01,.01),y-.030,z-l*.75),(x*.080,y-.010+r.uniform(-.01,.01),z-l)],[.021,.030,.024,.002],n=9,res=7),('c9d4ea','ffffff'),'head',glatt=80)
    for k in(1,-1): F.add(tube([(k*.012,-.262,.792),(k*.075,-.262,.782),(k*.130,-.220,.752),(k*.165,-.185,.768)],[.016,.027,.020,.002],n=10,res=8),('dfe7f5','ffffff'),'head',glatt=80);F.add(tube([(k*.030,-.222,.975),(k*.095,-.228,1.000),(k*.160,-.190,.990)],[.010,.022,.003],n=8,res=7),'ffffff','head',glatt=80)
    # Hut: breite Krempe, geknickte Spitze mit Stern
    H=lambda b:tr(b,(0,.020,1.010),(-9,0,0))
    vs=[];m=40
    for r_ in(.225,.300,.390): vs+=[(math.sin(a)*r_,-math.cos(a)*r_*.96,(.0 if r_<.25 else .012+.030*math.sin(a*2+.6)*(r_-.22)/.17-.10*(r_-.22))) for a in np.linspace(0,math.tau,m,endpoint=False)]
    K=solid(_bm(vs,[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(2) for j in range(m)]),.018);F.add(H(K),BL,'head',glatt=70)
    F.add(H(tube([(math.sin(a)*.392,-math.cos(a)*.376,.012+.030*math.sin(a*2+.6)-.017) for a in np.linspace(0,math.tau,33)],.0125,n=44,res=7,cap=False)),'f2bd3c','head',glatt=80)
    hw=lambda P:{'head':1-np.clip((P[:,2]-1.10)/.12,0,1),'hut1':np.clip((P[:,2]-1.10)/.12,0,1)*(1-np.clip((P[:,2]-1.28)/.12,0,1)),'hut2':np.clip((P[:,2]-1.10)/.12,0,1)*np.clip((P[:,2]-1.28)/.12,0,1)}
    F.add(H(tube([(0,0,-.005),(0,.0,.10),(.010,.035,.22),(.045,.100,.33),(.115,.170,.40),(.190,.215,.385)],[.236,.198,.138,.088,.048,.010],n=24,res=24)),BL,None,glatt=80,w=hw);F.add(H(tr(reifen_((.226,.222),.024,34,8,1.3),(0,0,.022))),'f2bd3c','head',glatt=80)
    st=lambda R_:[(math.sin(i*math.pi/5)*(R_ if i%2==0 else R_*.45),math.cos(i*math.pi/5)*(R_ if i%2==0 else R_*.45)) for i in range(10)]
    F.add(H(tr(prism(st(.062),.022,.005,2),(.0,.190,.110),(-24,0,0))),'ffe27a','head',m='metall');F.add(H(tr(prism(st(.045),.020,.004,2),(.196,.226,.372),(0,20,0))),'fff3b0','hut2',m='licht')
    for a,z,s in((1.0,.16,.022),(-1.1,.13,.026),(2.2,.20,.020),(-2.3,.055,.022)): rr=.226-.40*z;F.add(H(tr(prism(st(s),.010,.002),(math.sin(a)*rr,-math.cos(a)*rr+z*.10,z),(0,0,math.degrees(a)))),'ffe27a','head' if z<.14 else 'hut1',m='metall')
    # Stab quer über dem Rücken, Kristall in Holzgabel
    S=lambda b:tr(b,(-.01,.262,.560),(0,-38,0));F.add(S(tube([(0,0,-.40),(.008,0,-.1),(-.006,0,.2),(0,0,.36)],[.015,.018,.019,.024],n=14,res=9)),('5a3318','9a6434'),'chest')
    for a in(0,120,240): c,s=math.cos(math.radians(a)),math.sin(math.radians(a));F.add(S(tube([(0,0,.35),(c*.050,s*.050,.40),(c*.056,s*.056,.47),(c*.022,s*.022,.535)],[.018,.016,.012,.003],n=9,res=7)),'9a6434','chest')
    F.add(S(tr(lathe([(0,.075),(.036,.020),(.036,-.020),(0,-.070)],6),(0,0,.465))),('36c8ff','d8fbff'),'chest',m='licht',glatt=10)
    return F
def posen(a,n):
    from PIL import Image
    sc=bpy.context.scene;L=[]
    for c,f in(('lauf',0),('lauf',4),('lauf',8),('lauf',12),('sprung',0),('rutsch',0),('sturz',6),('sturz',36),('jubel',4),('stand',0)):
        a.animation_data.action=bpy.data.actions[c];a.animation_data.action_slot=bpy.data.actions[c].slots[0];sc.frame_set(f);L.append(c)
        zeig(f'{n}_p',[((.0,2.9,1.9),(0,0,.55)),((-3.1,0,.8),(0,0,.55)) if c not in('sturz','jubel','stand') else ((1.2,-2.8,1.),(0,0,.55))],(240,300),proben=6);im=Image.open(f'/tmp/kr/{n}_p.jpg').copy();W=Image.new('RGB',(240,600));W.paste(im.crop((0,0,240,300)),(0,0));W.paste(im.crop((240,0,480,300)),(0,300));L[-1]=W
    X=Image.new('RGB',(240*len(L)//2,1200))
    for i,w in enumerate(L): X.paste(w,(240*(i%5),600*(i//5)))
    X.save(f'/tmp/kr/{n}_posen.jpg')
WER=dict(fips=fips,nika=nika,bolko=bolko,funkel=funkel)
if __name__=='__main__':
    n=sys.argv[1];leer();F=WER[n]();o=F.eins();ao_rein(o,.72,.30);print(n,tris_:=sum(len(p.vertices)-2 for p in o.data.polygons),'Dreiecke')
    a=rig(J,VATER);o.parent=a;m=o.modifiers.new('a','ARMATURE');m.object=a
    bewegung.alle(a,J,VATER,bewegung.KOBOLD)
    bewegung.pose(a,None)
    if 'posen' not in sys.argv: raus(n,clips=True)
    else: posen(a,n)
    if 'bild' in sys.argv:
        k=[((.0,-3.1,.95),(0,0,.66)),((1.9,-2.4,1.0),(0,0,.66)),((1.3,2.8,1.5),(0,0,.66))];zeig(n,k)
