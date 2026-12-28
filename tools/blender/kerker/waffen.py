# Waffen und Fäuste: Griffmitte bei 0, Waffe zeigt nach +z. Jede Liste: (form, material, farbe, kantenwinkel)
from stil import *
def griff(z0,z1,r=.016,n=6,t=OCKER):
    return [(tube([(0,0,z0),(0,0,(z0+z1)/2),(0,0,z1)],[r,r*1.1,r],n=5,res=10),'leder',DUNKEL,50),(join(*[reif((0,0,z0+(z1-z0)*(i+.5)/n),r*.95,(z1-z0)/n*.33,.005,seg=10) for i in range(n)]),'leder',t,50)]
def kloeppel(st=1):
    """Kampans Glockenklöppel: Holzstiel mit Hanfseil, schwerer Eisenkopf, je Stufe mehr Glut"""
    L=[(lathe([(0,-.36),(.026,-.36),(.031,-.33),(.028,-.28),(.026,0),(.030,.30),(.038,.62)],14,n=0),'holz',(.24,.13,.06),50)]+griff(-.14,.13,.027,10,(.13,.06,.03));k=1+.06*(st-1)
    L.append((tr(lathe([(.030,.40),(.050,.41),(.054,.44),(.046,.47),(.046,.55),(.062,.60),(.096*k,.68),(.132*k,.77),(.146*k,.84),(.137*k,.91),(.098*k,.975),(.062,1.0),(.058,1.03),(.072,1.055),(.070,1.095),(.040,1.125),(0,1.13)],24,n=46),(0,0,0)),'metall',(.20,.20,.23),50))
    L.append((join(*[tr(reif((0,0,.84+d),.143*k,.009,.012,seg=26),(0,0,0)) for d in(-.022,.022)],reif((0,0,-.37),.024,.014,.014,seg=14)),'metall',(.42,.40,.42),45))
    L.append((join(*[tube([(math.cos(a+i)*.052,math.sin(a+i)*.052,.475+a*.0045) for a in np.linspace(0,math.tau*2.4,26)],.011,n=40,res=5) for i in(0,)]),'leder',(.62,.45,.22),60))
    L.append((join(*[leg(blatt(.07+.012*st,.026,.01,.0),(math.sin(a)*.146*k,-math.cos(a)*.146*k,.80-.02),(0,0,1),(math.sin(a),-math.cos(a),0)) for a in np.linspace(0,math.tau,5+st*2)[:-1]]),'licht',(1.,.50,.12),30))
    if st>1: L.append((tr(reif((0,0,.985),.075,.016,.016,seg=22),(0,0,0)),'metall',MESSING,40))
    if st>2: L.append((join(*[tr(lathe([(.022,0),(.016,.025),(.001,.085)],8),(math.cos(a)*.13*k,math.sin(a)*.13*k,.90),(0,60,math.degrees(a))) for a in np.linspace(0,math.tau,9)[:-1]]),'metall',MESSING,40))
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
    if k=='kampan':
        G=(.13,.19,.07);B=(.62,.54,.38);sc=[leg(blatt(.05,.04,.014,.0),(math.sin(a)*(.047+.010*i),.10+.035*i,-math.cos(a)*(.047+.010*i)),(0,-1,0),(math.sin(a),0,-math.cos(a))) for i in range(3) for a in np.linspace(.3*(i%2),math.tau+.3*(i%2),9)[:-1]]
        return [H(G),arm(.050,.080,'schale',G),(join(*sc),'schale',mix(G,(.45,.46,.16),.35),40),(tr(join(*[tr(reif((0,0,0),.066+.004*i,.018,.011,seg=18),(0,0,.24+i*.036),(6*(-1)**i,4*(i%3-1),0)) for i in range(5)]),(0,0,0),(-90,0,0)),'stoff',B,50)]
    if k=='bordun':
        O=(.72,.17,.035);D=(.07,.03,.03);C=(.86,.62,.34);fl=[tr(sph(1,1,1,1,10,7),(math.sin(a)*r_,y,-math.cos(a)*r_),(0,0,0),(.026,.045,.022)) for a,y,r_ in((.5,.15,.036),(-.7,.22,.044),(2.6,.17,.038),(.2,.33,.056),(-1.9,.30,.050))]
        fi=[tube([(x*.4,-.03,-.01),(x,-.10,-.006),(x*1.5,-.165,.012)],[.017,.014,.012],n=8,res=8) for x in(-.045,-.016,.016,.045)]+[tube([(.03,.0,.0),(.075,-.03,.01),(.095,-.075,.02)],[.017,.014,.012],n=8,res=8)]
        ku=[tr(sph(.0185,1,1,.8,9,7),p) for p in((-.068,-.168,.013),(-.025,-.170,.013),(.025,-.170,.013),(.068,-.168,.013),(.097,-.08,.021))]
        return [(tr(sph(1,1,1,1,14,10),(0,0,0),(0,0,0),(.058,.062,.036)),'schale',C,60),arm(.045,.078,'schale',O),(join(*fl),'schale',D,60),(join(*fi),'schale',C,60),(join(*ku),'schale',mix(C,(1,.8,.5),.5),60),(tr(tr(reif((0,0,.40),.075,.02,.03,seg=20),(0,0,0)),(0,0,0),(-90,0,0)),'stoff',(.03,.17,.13),50)]
    if k=='vesper': return [H(AUBERGINE),arm(.04,.055,'schale',AUBERGINE),(tr(reif((0,0,.13),.042,.014,.012),(0,0,0),(-90,0,0)),'schale',PFLAUME,50)]+blaetter([CREME,GREIGE],.2,.045,10,.13,.036,5)
    return [H(RUSS),arm(.036,.05,'feder',BRAUN),(tr(lathe([(.05,-.2),(.075,-.1),(.098,.02),(.1,.05),(.088,.05),(.06,-.08)],18,1,1),(0,.2,0),(90,0,0)),'stoff',NACHT,60),(tr(reif((0,0,0),.095,.018,.014,seg=18),(0,.155,0),(90,0,0)),'feder',CREME,50)]
def main():
    reset();O=[]
    def ob(n,L,ao=.12):
        F=Fig(n);[F.add(bm,m,None,tint=t,ang=a,wear=0 if m=='licht' else 1) for bm,m,t,a in L];F.build(ao=ao,samples=24,lo=.4);O.append(F.ob)
    for st in(1,2,3): ob(f'kloeppel{st}',kloeppel(st));ob(f'mondklaue{st}',mondklaue(st));ob(f'taktstab{st}',taktstab(st))
    for k in('kampan','bordun','vesper','cantor'): ob('faust_'+k,faust(k))
    export(OUT+'/waffen.glb',O);x=-1.6
    for o in O: o.location.x=x;x+=.34 if o.name!='schild' else .5
    bpy.context.view_layer.update();shot('/tmp/kz/waffen.jpg',O,views=((-20,6),),res=(1500,460),samples=10,zoom=6)
if __name__=='__main__': main()
