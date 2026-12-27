# Boss 3: Grolmak, der Bergbrecher (Steingolem mit Lavakern)
from skelett import *
JG=dict(hip=(.2,.02,.74),knee=(.24,-.03,.43),ank=(.25,.0,.14),toe=(.26,-.2,.05),sh=(.45,.0,1.36),el=(.6,.03,.98),wr=(.64,-.03,.62),ha=(.65,-.05,.5))
def golem():
    F=Fig('golem',2.05);rig(F,jaw=True,J=JG);R=(.62,.58,.55);D=(.4,.37,.36);n=[0]
    for b,h,t in(('pelvis',(0,0,.78),(0,0,.9)),('spine',(0,0,.88),(0,0,1.05)),('chest',(0,0,1.03),(0,0,1.4)),('neck',(0,-.1,1.42),(0,-.16,1.5)),('head',(0,-.14,1.47),(0,-.2,1.7)),('jaw',(0,-.17,1.5),(0,-.33,1.42))): F.bones[b]=(F.bones[b][0],V(*h),V(*t))
    moss=lambda c:(1,1,1) if noise.noise(c*4.5+V(3,1,0))*.7+(c.z-1.1)*.55<.22 else (.62,.8,.38)
    def st(b,p,s,rot=(0,0,0),m='fels',t=R,bev=.05,pair=0,sd=None):
        n[0]+=1;q=sd or n[0]
        f=lambda:tr(stone(*s,seed=q,n=26,bev=bev,sub=2 if max(s)>.2 else 1,rough=.016),p,rot);k=dict(tint=t,ang=32,tintf=moss)
        if pair: F.pairadd(f,m,b,**k)
        else: F.add(f(),m,b,**k)
    glow=(1.,.33,.04);L_=dict(tint=(.9,.35,.12),uvs=2.6,wear=0);co=lambda b,p,r,s=(1,1,1):F.add(tr(sph(r,*s,14,10),p),*(('licht',b) if b=='head' else ('glut',b)),**(dict(tint=glow) if b=='head' else L_))
    # Rumpf
    st('pelvis',(0,.02,.8),(.44,.34,.24),(4,0,0));st('pelvis',(0,-.15,.76),(.2,.13,.24),(8,0,0),t=D);st('spine',(0,.03,.97),(.36,.3,.2),m='glut')
    st('chest',(.2,-.03,1.2),(.42,.46,.42),(0,10,-8));st('chest',(-.21,-.02,1.21),(.42,.46,.44),(4,-12,10));st('chest',(0,.13,1.28),(.56,.4,.46),(-12,0,0))
    st('chest',(.19,-.2,1.32),(.32,.2,.27),(14,8,-14));st('chest',(-.2,-.19,1.32),(.33,.2,.26),(12,-8,16));st('chest',(.13,-.18,1.08),(.24,.16,.2),(-12,0,-12),t=D);st('chest',(-.14,-.17,1.08),(.24,.16,.2),(-10,0,14),t=D);st('chest',(0,-.2,1.41),(.24,.18,.13),(20,0,0),t=D)
    co('chest',(0,-.1,1.21),.155);co('spine',(0,.0,.96),.13);co('chest',(0,0,1.42),.13);co('pelvis',(0,0,.86),.12)
    # Kern-Splitter vor der Brust
    F.add(tr(stone(.12,.09,.17,seed=77,n=10,bev=.03,sub=0,rough=.0),(0,-.25,1.22),(5,0,8)),'licht','chest',tint=(1.,.5,.1),ang=10)
    # Kopf: Brauenplatte, Wangen, Kiefer, Hörner aus Stein
    st('head',(0,-.14,1.6),(.27,.28,.22));st('head',(0,-.27,1.655),(.29,.12,.085),(16,0,0),t=D);st('head',(.095,-.25,1.545),(.11,.13,.1),(0,0,-12));st('head',(-.095,-.25,1.545),(.11,.13,.1),(0,0,12));st('head',(0,-.29,1.575),(.065,.09,.12),(-6,0,0))
    st('jaw',(0,-.235,1.455),(.25,.2,.095),(6,0,0),t=D)
    for k in(-1,1):
        co('head',(k*.07,-.277,1.607),.024,(1.25,.8,.75));F.add(tube([(k*.11,-.12,1.69),(k*.2,-.13,1.76),(k*.23,-.2,1.88)],[.05,.036,.004],n=8,res=6),'fels','head',tint=D,ang=20)
        for i in(0,1): F.add(tr(stone(.034,.034,.07,seed=80+i,n=12,bev=.05,sub=0),(k*(.04+.045*i),-.315+.02*i,1.515),(0,0,20*i)),'bein','jaw',tint=(.5,.45,.4),ang=20)
    # Arme: Schulterblock, Oberarm, riesiger Unterarm, Faust
    st('uarm',(.47,.0,1.42),(.38,.4,.32),(0,18,0),pair=1);st('uarm',(.54,.0,1.18),(.21,.23,.29),(0,-14,0),pair=1,m='glut');st('uarm',(.52,-.03,1.56),(.2,.25,.15),(0,24,10),pair=1,t=D)
    st('farm',(.61,.0,.93),(.28,.3,.24),(0,-6,0),pair=1);st('farm',(.64,-.01,.74),(.33,.35,.28),(0,-4,20),pair=1);st('farm',(.74,.02,.86),(.13,.27,.3),(0,-8,0),pair=1,t=D)
    st('hand',(.65,-.03,.54),(.27,.3,.2),pair=1)
    for i in range(3): st('hand',(.65+(i-1)*.092,-.13,.45),(.088,.13,.13),(20,0,0),pair=1);st('hand',(.65+(i-1)*.092,-.08,.375),(.082,.14,.09),(-14,0,0),pair=1,t=D)
    st('hand',(.51,-.09,.47),(.1,.15,.11),(20,0,-24),pair=1)
    F.pairadd(lambda:join(tr(sph(.11,u=12,v=8),(.6,.01,1.05)),tr(sph(.12,u=12,v=8),(.42,0,1.33))),'glut','uarm',**L_);F.pairadd(lambda:join(tr(sph(.12,u=12,v=8),(.64,0,.63)),tr(sph(.115,u=12,v=8),(.63,0,.84))),'glut','farm',**L_)
    # Beine
    st('thigh',(.215,.0,.63),(.26,.29,.27),pair=1);st('shin',(.24,.0,.33),(.29,.31,.28),pair=1);st('shin',(.24,-.14,.44),(.18,.12,.17),(-8,0,0),pair=1,t=D);st('foot',(.25,-.05,.09),(.31,.4,.18),pair=1,t=D)
    for i in range(3): st('foot',(.25+(i-1)*.1,-.26,.06),(.095,.14,.11),pair=1)
    F.pairadd(lambda:tr(sph(.105,u=12,v=8),(.23,0,.48)),'glut','shin',**L_);F.pairadd(lambda:tr(sph(.09,u=12,v=8),(.25,0,.17)),'glut','foot',**L_)
    # Kristalle auf dem Rücken
    r=random.Random(4)
    for i in range(13):
        a=(i-6)/6;p=V(a*.36+r.uniform(-.04,.04),.2+r.uniform(-.03,.08)-abs(a)*.08,1.4+r.uniform(-.14,.08)-abs(a)*.06);l=r.uniform(.16,.4)*(1.15-abs(a)*.5);w=l*.17
        c=lathe([(0,-l*.2),(w,0),(w*.85,l*.72),(0,l)],6);F.add(tr(c,p,(-r.uniform(18,48),a*42+r.uniform(-8,8),r.uniform(0,60))),'licht' if i%3==0 else 'fels','chest',tint=(1.,.36,.05) if i%3==0 else (.24,.2,.22),ang=12)
    # Ketten der alten Fesseln
    def ring(p,r1,r0,rot): return tr(tube([(math.cos(t)*r1,0,math.sin(t)*r1*1.35) for t in np.linspace(0,2*math.pi,15)],r0,n=15,res=6,cap=False,up=(0,1,0)),p,rot)
    F.pairadd(lambda:tr(lathe([(.19,-.035),(.205,-.03),(.205,.03),(.19,.035)],20,1.02,1.08),(.645,0,.66),(0,-5,0)),'metall','farm',tint=(.34,.3,.28))
    F.add(join(*[ring((.82,0,.64-i*.052),.026,.009,(0,0,90*(i%2))) for i in range(6)]),'metall','farm.L',tint=(.34,.3,.28));F.add(join(*[ring((-.82,0,.64-i*.052),.026,.009,(0,0,90*(i%2))) for i in range(3)]),'metall','farm.R',tint=(.34,.3,.28))
    return F
if __name__=='__main__':
    reset();F=golem();F.build(ao=.35);export(OUT+'/golem.glb',[F.arm,F.ob]);shot('/tmp/kz/golem.jpg',[F.ob],views=((-28,4),(12,6),(155,10)),zoom=3.2)
