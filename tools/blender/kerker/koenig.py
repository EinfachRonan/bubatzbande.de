# Boss 1: Morgrath, der Knochenkönig
from skelett import *
def ragged(w0,w1,z0,z1,y0,y1,nx=22,nz=18,seed=0,curve=.06,fold=.018,tear=.12,holes=.1):
    """zerfetzter Umhang/Stoffbahn, hinten (+y)"""
    r=random.Random(seed);vs=[];fs=[]
    for i in range(nz+1):
        t=i/nz
        for j in range(nx+1):
            u=j/nx*2-1;w=w0+(w1-w0)*t;d=noise.noise(Vector((u*3+seed,t*1.3,seed)))
            z=z0+(z1-z0)*t
            if i>nz-5: z+=(noise.noise(Vector((u*7,seed*2.3,0)))*.5+.5)*tear*(i-nz+5)/5*abs(z1-z0)*2
            vs.append((u*w,y0+(y1-y0)*t-curve*u*u*(1.2-t*.6)+math.sin(u*9+d*3)*fold*(.35+t)+d*.02,z))
    for i in range(nz):
        for j in range(nx):
            if i>nz*.45 and noise.noise(Vector((j*.42+seed*5,i*.36,seed)))>.55-holes*(i/nz)*2: continue
            a=i*(nx+1)+j;fs.append((a,a+1,a+nx+2,a+nx+1))
    bm=_bm_(vs,fs);return solid(bm,.008)
def _bm_(v,f):
    import kit;return kit._bm(v,f)
def cw(F,zs):
    """Gewichte für Umhang: von oben nach unten über chest, cape1..3"""
    def f(c):
        N=['chest','cape1','cape2','cape3'];t=max(0,min(3,(zs[0]-c.z)/(zs[0]-zs[1])*3+.35));i=min(2,int(t));k=t-i;return {N[i]:1-k+1e-4,N[i+1]:k+1e-4}
    return f
GOLD=(1.,.68,.22);STEEL=(.42,.44,.5);BLUE=(.15,.55,1.)
def spike(p,d,L,r,res=8): p,d=Vector(p),Vector(d).normalized();return tube([p,p+d*L*.5,p+d*L],[r,r*.6,.001],n=6,res=res)
def koenig():
    F=Fig('koenig',1.86);rig(F,cape=True,jaw=True);B=(.8,.72,.56);skeleton(F,tint=B);headbones(F,B,sc=1.22,z=1.585,eye=(.2,.65,1.))
    # Krone
    cr=lathe([(.094,0),(.1,.004),(.101,.03),(.096,.034),(.09,.03),(.09,.004),(.094,0)],40,1.,1.17);L=[cr]
    for i in range(9):
        a=i/9*2*math.pi;h=.105 if i%3==0 else .07;L.append(tr(prism([(-.022,0),(.022,0),(.013,h*.45),(.017,h*.55),(0,h),(-.017,h*.55),(-.013,h*.45)],.009,.0025,1),(math.sin(a)*.099,-math.cos(a)*.115,.03),(-9*math.cos(a),-9*math.sin(a)*-1,math.degrees(a))))
    F.add(tr(join(*L),(0,.0,1.765),(-7,0,0),(1.1,1.1,1.1)),'metall','head',tint=GOLD)
    for i in range(0,9,3):
        a=i/9*2*math.pi;F.add(tr(sph(.0125,1,.6,1.3,10,8),(math.sin(a)*.112,-math.cos(a)*.132-.0,1.79)),'licht','head',tint=(.12,.45,1.))
    # Brustpanzer: aufgerissen, links offen
    pl=lathe([(.128,1.13),(.15,1.2),(.178,1.31),(.18,1.4),(.13,1.47),(.095,1.485)],30,1.06,.82,-70,175,.012,14);F.add(tr(pl,(0,.012,0)),'metall','chest',tint=STEEL,ang=40)
    F.add(join(*[tr(prism([(-.013,-.012),(.013,-.012),(.013,.012),(-.013,.012)],.012,.003,1),(math.sin(math.radians(a))*.193,.012-math.cos(math.radians(a))*.149,1.37)) for a in range(-60,170,24)]),'metall','chest',tint=GOLD)
    F.add(tr(lathe([(.1,0),(.125,.03),(.13,.09),(.138,.125),(.132,.13),(.12,.09),(.105,.03)],30,1.,.95,40,320),(0,.02,1.45),(-10,0,0)),'metall','chest',tint=STEEL)
    F.add(tr(lathe([(.138,.118),(.146,.128),(.14,.14),(.13,.13)],30,1.,.95,40,320),(0,.02,1.45),(-10,0,0)),'metall','chest',tint=GOLD)
    # Schulterplatten mit Stacheln
    def pauld():
        L=[]
        for i,(r,z) in enumerate(((.118,0),(.104,-.045),(.09,-.088))): L.append(tr(lathe([(.012,.075),(.06,.066),(.095,.035),(.108,-.01),(.11,-.03)],22,1.,1.08,0,360,.008,9),(.225+i*.017,.005,1.445+z),(0,28,0),(r/.11,)*3))
        return join(*L)
    F.pairadd(pauld,'metall','uarm',tint=STEEL);F.pairadd(lambda:join(*[tr(lathe([(.112,-.028),(.118,-.02),(.112,-.012)],22,1.,1.08),(.225+i*.017,.005,1.445+z),(0,28,0),(r/.11,)*3) for i,(r,z) in enumerate(((.118,0),(.104,-.045),(.09,-.088)))]),'metall','uarm',tint=GOLD)
    F.pairadd(lambda:join(*[spike((.25+x,y,1.5+z),(.55+x*2,y*2.2,1),l,.017) for x,y,z,l in((0,0,.01,.17),(.045,-.045,-.02,.11),(.045,.05,-.02,.11),(-.05,-.05,.0,.09),(-.05,.055,.0,.09))]),'metall','uarm',tint=(.3,.3,.34))
    # Armschienen, Handschuhplatte
    F.pairadd(lambda:tr(lathe([(.036,-.11),(.041,-.09),(.05,.03),(.062,.09),(.066,.1)],16,1,1,0,360,.006,8),(.292,.006,1.0),(-10,-8,0)),'metall','farm',tint=STEEL)
    F.pairadd(lambda:join(tr(lathe([(.066,.094),(.071,.1),(.066,.106)],16),(.292,.006,1.0),(-10,-8,0)),spike((.335,.04,1.09),(.4,.5,.8),.1,.014)),'metall','farm',tint=GOLD)
    # Gürtel, Schurz, Beinschienen
    F.add(tr(lathe([(.135,-.03),(.146,-.025),(.146,.025),(.135,.03)],30,1.06,.8),(0,0,1.015)),'leder','pelvis',tint=(.22,.13,.09))
    s,j,a,b=skull(1.7);F.add(tr(join(s,j),(0,-.13,.97),(8,0,0),.62),'metall','pelvis',tint=GOLD,ang=60)
    F.pairadd(lambda:join(*[tr(prism([(-.05,0),(.05,0),(.056,-.1),(0,-.135),(-.056,-.1)],.009,.003,1),(.13+.012*i,-.045+.075*k,1.0-.085*i),(-4*k,-13,68+k*14)) for i in range(2) for k in(0,1)]),'metall','thigh',tint=STEEL)
    fr=ragged(.085,.075,.985,.42,.0,0,10,14,5,.0,.012,.1,.1);F.add(tr(fr,(0,-.115,0)),'stoff','pelvis',tint=(.2,.035,.06),wf=lambda c:{'pelvis':max(0,(c.z-.5)*2),'thigh.L':max(.01,.5-(c.z-.5)),'thigh.R':max(.01,.5-(c.z-.5))},ang=70)
    F.pairadd(lambda:tr(lathe([(.05,-.17),(.054,-.12),(.066,.02),(.075,.12),(.08,.14)],18,1,1.05,-125,125,.007,9),(.115,.008,.3)),'metall','shin',tint=STEEL)
    F.pairadd(lambda:join(tr(prism([(-.045,-.06),(0,-.085),(.045,-.06),(.055,.01),(0,.075),(-.055,.01)],.014,.005,2),(.115,-.072,.5)),spike((.115,-.075,.5),(0,-1,.45),.085,.018)),'metall','shin',tint=GOLD)
    F.pairadd(lambda:tr(lathe([(.03,.05),(.052,.03),(.058,-.03)],14,1.,1.,0,360,.006,6),(.115,0,.085)),'metall','foot',tint=STEEL);F.pairadd(lambda:join(*[tr(lathe([(.001,.04),(.03,.034),(.05,.012),(.056,-.01)],12,1.,.75,0,360,.005,6),(.12,-.05-.04*i,.05-.012*i),(18,0,0),(1-.06*i,)*3) for i in range(3)]),'metall','foot',tint=STEEL)
    # Umhang + Kragenpelz
    F.add(ragged(.2,.36,1.47,.12,.115,.25,40,30,1,.1,.026,.1,-.4),'stoff','chest',tint=(.26,.03,.055),wf=cw(F,(1.47,.12)),ang=75)
    fl=[tr(sph(.05,1.2,1,.8,8,6),(math.sin(a)*.2,.03+math.cos(a)*.085,1.485)) for a in np.linspace(-2.,2.,15)];F.add(rough_(fuse(fl,.014,1,.7),.045,42,3),'stoff','chest',tint=(.1,.09,.09),ang=20)
    # Königsklinge "Grabesschwur"
    g=Vector((-.315,-.04,.8));P=lambda bm,**k:tr(bm,(g.x,g.y,g.z),(90,0,0))
    pr=[(.17,.05),(.21,.06),(.3,.05),(.6,.047),(.9,.052),(1.1,.058),(1.2,.043),(1.32,.001)];zz=[]
    for i in range(len(pr)-1):
        for k in range(6):
            t=k/6;zz.append((pr[i][0]+(pr[i+1][0]-pr[i][0])*t,pr[i][1]+(pr[i+1][1]-pr[i][1])*t-(.008 if (i*6+k)%4==1 and i in(2,3,4) else 0)))
    zz.append(pr[-1]);F.add(P(blade(zz,.0115,.55)),'metall','grip.R',tint=(.5,.53,.6),ang=22)
    F.add(P(join(*[tr(prism([(-.0045,0),(.0045,0),(.0045,.05),(-.0045,.05)] if i%2 else [(0,0),(.012,.02),(0,.045),(-.012,.02)],.0245 if 0 else .013),(0,0,.27+i*.085)) for i in range(9)])),'licht','grip.R',tint=(.1,.5,1.))
    F.add(P(join(tube([(-.17,0,.2),(-.1,0,.165),(0,0,.155),(.1,0,.165),(.17,0,.2)],[.006,.016,.024,.016,.006],n=17,res=10),tr(sph(.03,1,1,1,14,10),(0,0,-.245)),spike((0,0,-.265),(0,0,-1),.05,.014))),'metall','grip.R',tint=GOLD)
    F.add(P(tr(join(*skull(1.8,False)[:2]),(0,-.02,.13),(0,0,0),.5)),'metall','grip.R',tint=GOLD,ang=60);F.add(P(tr(join(*skull(1.8,False)[:2]),(0,.02,.13),(0,0,180),.5)),'metall','grip.R',tint=GOLD,ang=60)
    F.add(P(tube([(0,0,-.225),(0,0,-.05),(0,0,.14)],[.0155,.018,.0165],n=14,res=10)),'leder','grip.R',tint=(.16,.08,.06))
    return F
if __name__=='__main__':
    reset();F=koenig();F.build();export(OUT+'/koenig.glb',[F.arm,F.ob]);shot('/tmp/kz/koenig.jpg',[F.ob],views=((-28,4),(20,10),(160,6)));z=1.67*1.86;shot('/tmp/kz/koenig2.jpg',[F.ob],views=((-30,2),(5,2),(75,5)),foc=(0,0,z,.36))
