# Waffen und Fäuste: Griffmitte bei 0, Waffe zeigt nach +z. Jede Liste: (form, material, farbe, kantenwinkel)
from stil import *
def griff(z0,z1,r=.016,n=6,t=OCKER):
    return [(tube([(0,0,z0),(0,0,(z0+z1)/2),(0,0,z1)],[r,r*1.1,r],n=5,res=10),'leder',DUNKEL,50),(join(*[reif((0,0,z0+(z1-z0)*(i+.5)/n),r*.95,(z1-z0)/n*.33,.005,seg=10) for i in range(n)]),'leder',t,50)]
def stimmgabel(st=1):
    """Schwert als Stimmgabel: zwei Zinken, dazwischen das Klangfenster"""
    L=griff(-.085,.075);L.append((tr(sph(.03,1,1,1.1,12,8),(0,0,-.115)),'metall',MESSING,40));L.append((tube([(-.11,0,.075),(-.055,0,.1),(0,0,.092),(.055,0,.1),(.11,0,.075)],[(.012,.012),(.017,.017),(.024,.022),(.017,.017),(.012,.012)],n=17,res=9),'metall',MESSING,40));L.append((join(*[tr(sph(.02,u=10,v=7),(k*.115,0,.07)) for k in(-1,1)]),'metall',MESSING,40))
    h=.78+st*.05;w=.036+.004*st
    for k in(-1,1): L.append((tr(blade([(.0,.012),(.05,.02),(h*.55,.021),(h*.86,.018),(h-.02,.001)],.011),(k*w,0,.19)),'metall',STAHL,25))
    L.append((tube([(-w,0,.21),(-w*.75,0,.155),(0,0,.125),(w*.75,0,.155),(w,0,.21)],[(.019,.013)]*5,n=15,res=8,up=(0,1,0)),'metall',STAHL,40));a,b=fenster(w*.9,.13,.026);L+=[(tr(a,(0,0,.19)),'metall',MESSING,35),(tr(b,(0,0,.19)),'licht',LICHT,30)];b2=tr(lanzett(w*.9,.13,.012),(0,.013,.19));L.append((b2,'licht',LICHT,30))
    if st>1:
        for i in range(2): L.append((tr(box(w*2+.03,.034,.016,.004,1),(0,0,.42+i*.2)),'metall',MESSING,35))
        L.append((tr(mond(.05,.02),(0,-.0,.62),(0,-90,0)),'metall',MESSING,35))
    if st>2:
        for k in(-1,1):
            for i in range(4): L.append((leg(blatt(.13,.022,.014,.1),(k*(w+.012),0,.24+i*.13),(k*.55,0,1),(0,-1,0)),'metall',MESSING,24))
    return L
def hammer(st=1):
    """Paukenschlägel: langer Holzstiel, Kopf aus Trommel mit Messingreifen"""
    L=[(tube([(0,0,-.42),(0,0,.1),(0,0,.62)],[.018,.021,.024],n=7,res=10),'holz',BRAUN,50)]+griff(-.2,.12,.022,8);L.append((join(tr(sph(.036,1,1,1,12,8),(0,0,-.44)),reif((0,0,-.4),.02,.018,.01,seg=12),reif((0,0,.2),.022,.014,.01,seg=12)),'metall',MESSING,40))
    r=.13+.012*st;q=lambda b:tr(b,(0,0,.66),(0,90,0));w=.15+.01*st
    L.append((q(lathe([(r*.86,-w),(r,-w*.55),(r*1.04,0),(r,w*.55),(r*.86,w)],20)),'holz',PFLAUME,50));L.append((q(join(lathe([(0,-w-.012),(r*.8,-w-.006),(r*.8,-w+.02)],20),lathe([(r*.8,w-.02),(r*.8,w+.006),(0,w+.012)],20))),'feder',CREME,40))
    L.append((q(join(*[reif((0,0,k*w*.97),r*.8,.02,.022,seg=20) for k in(-1,1)],reif((0,0,0),r*1.02,.022,.012,seg=20))),'metall',MESSING,40));Z=[]
    for i in range(8):
        a=i/8*2*math.pi;b=a+math.pi/8;p=lambda t,z,o=1.03:(math.cos(t)*r*o,math.sin(t)*r*o,z);Z+=[tube([p(a,-w*.95,.86),p((a+b)/2,-w*.5,1.03),p(b,0,1.07)],.006,n=5,res=5),tube([p(b,0,1.07),p((a+b)/2,w*.5,1.03),p(a,w*.95,.86)],.006,n=5,res=5)]
    L.append((q(join(*Z)),'leder',CREME,60));L.append((lathe([(.024,.5),(.05,.53),(.05,.56),(.028,.58)],12),'metall',MESSING,40));L.append((tr(lathe([(.03,.0),(.045,.015),(.02,.05),(.001,.11 if st<3 else .2)],10),(0,0,.66+r*1.0)),'metall',MESSING,40))
    if st>1: L.append((q(join(*[tr(sph(.02,u=8,v=6),(math.cos(a)*r*1.08,math.sin(a)*r*1.08,0)) for a in np.linspace(0,2*math.pi,9)[:-1]])),'licht',LICHT,40))
    if st>2: L.append((q(join(*[tr(lathe([(.02,0),(.016,.02),(.001,.075)],8),(math.cos(a)*r*.6*s,math.sin(a)*r*.6,k*(w+.005)),(0 if k>0 else 180,0,0)) for k in(-1,1) for a in np.linspace(0,2*math.pi,7)[:-1] for s in(1,)])),'metall',MESSING,40))
    return L
def taktstab(st=1):
    """Cantors Stab für die Ich-Ansicht: langer Messingstab, oben ein Kranz aus Orgelpfeifen"""
    L=griff(-.1,.1,.017);L.append((tube([(0,0,-.6),(0,0,0),(0,0,.74)],[.014,.017,.016],n=7,res=10),'metall',mix(MESSING,OCKER,.4),50));L.append((join(tr(sph(.03,1,1,1.3,12,8),(0,0,-.62)),*[reif((0,0,z),.017,.012,.009,seg=12) for z in(-.4,.16,.3,.44,.58)]),'metall',MESSING,40))
    L.append((lathe([(.016,.7),(.05,.74),(.075,.8),(.07,.86),(.03,.87)],16),'holz',BRAUN,45));A=[[],[],[]];n=5+st
    for i in range(n):
        a=i/n*2*math.pi
        for j,b in enumerate(pfeife(.021+.002*st,.24+.05*(i%2)+.03*st)): A[j].append(tr(b,(math.sin(a)*.052,-math.cos(a)*.052,.83),(0,0,math.degrees(a))))
    L+=[(join(*A[0]),'metall',STAHL,40),(join(*A[1]),'metall',MESSING,40),(join(*A[2]),'licht',LICHT,40),(tr(sph(.034+.006*st,1,1,1.5,12,8),(0,0,.96)),'licht',LICHT,40)]
    if st>1: L.append((reif((0,0,.85),.078,.014,.012,seg=18),'metall',MESSING,40))
    return L
def schild():
    """Schild wie ein Kirchenfenster: Holz, Messing, fünf leuchtende Felder. Vorderseite -y"""
    L=[(tr(lanzett(.56,.86,.045,8),(0,0,-.43)),'holz',BRAUN,35),(tr(bogenrohr(.57,.87,(.026,.036),8),(0,0,-.435)),'metall',MESSING,50)]
    A=[];B=[]
    for x,w,h,z in ((0,.1,.42,-.2),(-.155,.085,.27,-.2),(.155,.085,.27,-.2)): a,b=fenster(w,h,.05);A.append(tr(a,(x,-.03,z)));B.append(tr(b,(x,-.036,z)))
    A.append(tr(tr(lathe([(0,-.02),(.07,-.016),(.085,0),(.07,.02),(0,.024)],18),(0,0,0),(90,0,0)),(0,-.035,-.32)));L+=[(join(*A),'metall',MESSING,35),(join(*B),'licht',LICHT,30),(tr(mond(.045,.02),(0,-.066,-.32),(0,-90,0)),'licht',LICHT,30)]
    L.append((join(tube([(-.1,.03,.05),(-.1,.09,.02),(.1,.09,.02),(.1,.03,.05)],.014,n=13,res=7)),'leder',OCKER,60));return L
def mondklaue(st=1):
    """Faustwaffe der Vesper: Mondsichel über den Knöcheln"""
    r=.1+.022*st;L=[(tr(tr(mond(r,.018,.5),(0,0,0),(0,-90,0)),(0,0,.0)),'metall',MESSING if st<3 else STAHL,30)]
    return L
def faust(k):
    """Faust samt Unterarm für die Ich-Ansicht: Griff bei 0 entlang z, Unterarm nach -y ... +y"""
    j=dict(J,ha=(0,0,0));L=[]
    H=lambda t,m='schale':(tr(hand(j,1.05),(0,0,0),(90,0,0)),m,t,60)
    arm=lambda r0,r1,m,t:(tube([(0,.055,0),(0,.16,-.0),(0,.42,-.0)],[r0*.9,r0,r1],n=9,res=14),m,t,60)
    def blaetter(f,y,r,n,l,w,seed=1,raus=.35):
        G=Laub(f,seed);ring(G,(0,y,0),r,r,n,l,w,raus,runter=(0,1,0));return [(join(*x),'feder',f[i],24) for i,x in G.g.items()]
    if k=='kampan': return [H(AUBERGINE),arm(.045,.062,'schale',NACHT),(tr(tr(glocke(.085,.17,18),(0,0,0),(90,0,0)),(0,.24,0)),'metall',MESSING,40)]+blaetter([CREME,GREIGE],.2,.05,9,.12,.035)
    if k=='bordun': return [H(GRAU,'feder'),arm(.056,.078,'feder',GRAU),(tr(join(*[reif((0,0,.1+i*.05),.058+.004*i,.02,.014,seg=16) for i in range(4)]),(0,0,0),(-90,0,0)),'leder',OCKER,50)]+blaetter([GRAU,GREIGE,DUNKEL],.3,.07,10,.14,.045,3)
    if k=='vesper': return [H(AUBERGINE),arm(.04,.055,'schale',AUBERGINE),(tr(reif((0,0,.13),.042,.014,.012),(0,0,0),(-90,0,0)),'schale',PFLAUME,50)]+blaetter([CREME,GREIGE],.2,.045,10,.13,.036,5)
    return [H(RUSS),arm(.036,.05,'feder',BRAUN),(tr(lathe([(.05,-.2),(.075,-.1),(.098,.02),(.1,.05),(.088,.05),(.06,-.08)],18,1,1),(0,.2,0),(90,0,0)),'stoff',NACHT,60),(tr(reif((0,0,0),.095,.018,.014,seg=18),(0,.155,0),(90,0,0)),'feder',CREME,50)]
def main():
    reset();O=[]
    def ob(n,L,ao=.12):
        F=Fig(n);[F.add(bm,m,None,tint=t,ang=a,wear=0 if m=='licht' else 1) for bm,m,t,a in L];F.build(ao=ao,samples=24,lo=.4);O.append(F.ob)
    for st in(1,2,3): ob(f'stimmgabel{st}',stimmgabel(st));ob(f'hammer{st}',hammer(st));ob(f'mondklaue{st}',mondklaue(st));ob(f'taktstab{st}',taktstab(st))
    ob('schild',schild())
    for k in('kampan','bordun','vesper','cantor'): ob('faust_'+k,faust(k))
    export(OUT+'/waffen.glb',O);x=-1.6
    for o in O: o.location.x=x;x+=.34 if o.name!='schild' else .5
    bpy.context.view_layer.update();shot('/tmp/kz/waffen.jpg',O,views=((-20,6),),res=(1500,460),samples=10,zoom=6)
if __name__=='__main__': main()
