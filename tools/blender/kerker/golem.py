# Steinwesen der Wolkeninseln: Glutling (Lava), Frostling (Eis) und der Boss Glutkoloss. Große glatte Brocken, dazwischen leuchtende Fugen.
# Aufruf: python3 golem.py <name> [nur|ohne]
from klassen import *
from natur import felsb,kris
JG=dict(JW,hip=(.205,0,.70),knee=(.255,-.05,.42),ank=(.275,.02,.13),toe=(.295,-.18,.04),sh=(.440,-.02,1.36),el=(.620,.02,.98),wr=(.700,-.10,.62),ha=(.715,-.15,.47))
FUGE=[.94]
def kiesel(s,seed):
    """runder, ruhiger Brocken: dicker Quader mit sehr weichen Kanten und nur einer leichten Delle"""
    s=[x*FUGE[0] for x in s];m=min(s);return rough_(box(*s,m*.36,4),m*.075,2.2/m*.45,seed)
def golem(name,ST,ST2,LI,AU,kern=1.,spitzen='basalt',boss=False):
    FUGE[0]=.94 if spitzen!='basalt' else .85
    F=Fein(name,1.95 if boss else .84);J=JG;rig(F,J,umhang=False);r=random.Random(7 if boss else 3)
    def brocken(p,s,bone,seed,rot=(0,0,0),t=ST,m='platte_'): F.add(tr(kiesel(s,seed),p,rot),m,bone,tint=t,ang=62)
    def glut_(p0,p1,q,bone): F.add(tube([p0,p1],[q,q*.92],n=6,res=12),'glut',bone,tint=LI,ang=70)
    # Rumpf: Brustblock, Rückenbuckel, Becken, dazwischen glühender Kern
    F.add(tr(sph(.27 if spitzen!='basalt' else .31,1.,.86,1.15,18,14),(0,.02,1.06)),'glut','spine',tint=LI,ang=80);brocken((0,.05,1.36),(1.02,.72,.62),'chest',11,(8,0,0));brocken((0,.24,1.50),(.78,.50,.50),'chest',12,(-16,0,20),ST2);brocken((-.22,-.24,1.46),(.46,.28,.40),'chest',13,(10,0,-8));brocken((.23,-.24,1.45),(.46,.28,.42),'chest',14,(10,0,9))
    brocken((0,.02,.80),(.62,.50,.32),'pelvis',15);brocken((-.21,-.12,1.02),(.26,.26,.24),'spine',16,(0,10,0),ST2);brocken((.21,-.10,1.00),(.27,.26,.26),'spine',17,(0,-10,0),ST2);brocken((0,.20,1.04),(.44,.24,.34),'spine',18,(0,0,0),ST2)
    # Herz in der Brust: große Raute, dicker Steinrahmen
    A,B=raute((0,-.395,1.36),(0,-1,.12),.20*kern,.25*kern,.07,rand=.030);F.add(A,'glut','chest',tint=LI,ang=25);F.add(B,'platte_','chest',tint=ST2,ang=34)
    # Kopf: tief zwischen den Schultern, schwere Braue, Kiefer als eigener Stein
    brocken((0,-.20,1.70),(.40,.38,.30),'head',21,(6,0,0));brocken((0,-.350,1.782),(.42,.17,.110),'head',22,(14,0,0),ST2);brocken((0,-.27,1.545),(.34,.28,.13),'jaw',23,(4,0,0),ST2);F.add(tr(sph(.150,1.1,.95,.85,18,12),(0,-.255,1.655)),'platte_','head',tint=tuple(c*.30 for c in ST),ang=80);augen(F,.082,-.388,1.690,.056,.022,AU,-16);F.add(tr(box(.17,.03,.022,.004,1),(0,-.392,1.612)),'glut','head',tint=LI,ang=40)
    # Hörner oder Kristallkrone
    if spitzen=='basalt':
        for k in(1,-1): F.add(tube([(k*.13,-.16,1.83),(k*.24,-.15,1.93),(k*.30,-.21,2.06),(k*.28,-.30,2.16)],[.070,.058,.040,.006],n=12,res=9),'platte_','head',tint=ST2,ang=40);F.add(tube([(k*.262,-.170,1.985),(k*.297,-.205,2.060)],[.052,.046],n=3,res=9),'glut','head',tint=LI,ang=60)
        for x,y,h,q,a,b in((-.26,.30,.46,.105,-24,-18),(.02,.38,.62,.125,-30,2),(.29,.28,.42,.100,-22,20),(-.10,.44,.34,.080,-52,-8),(.17,.44,.30,.078,-54,12)):
            dr=r.uniform(0,60);F.add(tr(lathe([(q,-.18),(q,h-.05),(q*.82,h),(0,h+.01)],6),(x,y,1.58),(a,b,dr)),'platte_','chest',tint=ST,ang=25);F.add(tr(lathe([(q*1.05,h*.52),(q*1.05,h*.52+.035)],6),(x,y,1.58),(a,b,dr)),'glut','chest',tint=LI,ang=25)
    else:
        for x,y,h,q,a,b in((-.10,-.12,.26,.050,6,-16),(.10,-.12,.24,.048,6,16),(0,-.12,.36,.062,2,0)): F.add(tr(kris(h,q,6),(x,y,1.79),(a,b,0)),'glut','head',tint=LI,ang=15)
        for x,y,h,q,a,b in((-.28,.26,.62,.095,-20,-30),(.02,.36,.86,.120,-30,2),(.30,.26,.58,.092,-20,30),(-.12,.42,.50,.075,-54,-14),(.19,.42,.44,.072,-54,16)): F.add(tr(kris(h,q,6),(x,y,1.52),(a,b,r.uniform(0,60))),'platte_' if x==.02 or abs(x)>.25 else 'glut','chest',tint=(.40,.70,.95) if x==.02 or abs(x)>.25 else LI,ang=15)
    for k in(1,-1):
        q='L' if k>0 else 'R';s,e,w,h=[Vector(paar(J[x],k)) for x in('sh','el','wr','ha')];hp,kn,an=[Vector(paar(J[x],k)) for x in('hip','knee','ank')]
        dk=1. if spitzen!='basalt' else 1.22;glut_(s,e,.125*dk,'uarm.'+q);glut_(e,w,.120*dk,'farm.'+q);glut_(hp,kn,.115*dk,'thigh.'+q);glut_(kn,an,.105*dk,'shin.'+q)
        brocken(s+Vector((k*.06,.01,.10)),(.52,.52,.42),'uarm.'+q,31+k,(0,k*18,0));brocken(s+Vector((k*.09,.0,.245)),(.36,.40,.18),'uarm.'+q,33+k,(0,k*24,0),ST2);brocken(s.lerp(e,.72),(.30,.32,.26),'uarm.'+q,35+k,(0,k*22,0),ST2)
        brocken(e.lerp(w,.52),(.44,.46,.40),'farm.'+q,37+k,(-14,k*10,0));brocken(e.lerp(w,.10)+Vector((k*.05,.10,.02)),(.24,.24,.22),'farm.'+q,39+k,(0,0,0),ST2)
        # Faust: Handblock, drei dicke Finger, Daumen
        brocken(h+Vector((0,.01,.02)),(.38,.36,.26),'hand.'+q,41+k)
        for i in range(3): brocken(h+Vector((k*(-.115+.115*i),-.165,-.075)),(.125,.20,.22),'hand.'+q,43+i+k*3,(16,0,0),ST2)
        brocken(h+Vector((-k*.20,-.05,-.04)),(.13,.22,.16),'hand.'+q,49+k,(0,0,k*30),ST2)
        brocken(hp.lerp(kn,.45),(.34,.36,.34),'thigh.'+q,51+k,(0,k*8,0));brocken(kn.lerp(an,.45)+Vector((0,-.01,0)),(.31,.34,.30),'shin.'+q,53+k);brocken(kn+Vector((0,-.13,.03)),(.21,.13,.19),'shin.'+q,55+k,(0,0,0),ST2)
        brocken(an+Vector((k*.01,-.08,-.035)),(.36,.50,.18),'foot.'+q,57+k)
        for i in(-1,1): brocken(an+Vector((k*.01+i*.09,-.34,-.055)),(.16,.18,.13),'foot.'+q,59+i+k*2,(0,0,0),ST2)
        if boss: # Schulterzacken und Armreifen aus glühendem Metall
            for i,(a,l) in enumerate(((-26,.34),(4,.44),(34,.32))): o=s+Vector((k*.16,(i-1)*.17,.24));F.add(tr(lathe([(.095,-.10),(.080,l*.35),(0,l)],7),o,(0,k*(26+abs(a)*.4),0)),'platte_','uarm.'+q,tint=ST,ang=25);F.add(tr(lathe([(.094,.035),(.094,.075)],7),o,(0,k*(26+abs(a)*.4),0)),'glut','uarm.'+q,tint=LI,ang=25)
            ring2(F,e,w,.80,.215,'farm.'+q,.050,.040,BRONZE)
    if boss: krone2(F,lambda b:tr(b,(0,-.18,1.80),(8,0,0)),(0,0,0),.215,.205,.15,8,BRONZE,LI)
    return F
WER=dict(glutling=lambda:golem('glutling',(.075,.045,.085),(.17,.095,.13),(1.,.26,.02),(1.,.70,.12)),frostling=lambda:golem('frostling',(.16,.42,.80),(.62,.86,1.),(.06,.60,1.),(.55,.97,1.),spitzen='eis'),glutkoloss=lambda:golem('glutkoloss',(.060,.032,.070),(.15,.070,.095),(1.,.20,.012),(1.,.70,.14),1.35,boss=True))
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a in WER]: reset();fertig(WER[n](),30000 if n!='glutkoloss' else 46000,1536 if n!='glutkoloss' else 2048,16)
