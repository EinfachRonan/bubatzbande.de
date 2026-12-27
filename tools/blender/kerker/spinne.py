# Boss 2: Nyxara, die Schattenweberin (und kleine Spinnen: gleiches Modell, vereinfacht)
from kit import *
ANG=(32,66,108,146);HIP=(.4,.36,.34,.36);LEN=((.62,.95,.62),(.6,.9,.6),(.6,.9,.6),(.64,1.,.66))
def spinne(small=False):
    F=Fig('spinnling' if small else 'spinne',.3 if small else 1.);q=.6 if small else 1
    C=(.2,.15,.24);D=(.085,.065,.1);G=(.75,.12,1.) if not small else (.95,.25,.1)
    F.bone('root',None,(0,0,0),(0,0,.1));F.bone('body','root',(0,0,1.05),(0,-.4,1.05));F.bone('abd','body',(0,.36,1.1),(0,1.5,1.35))
    F.pair('fang','body',(.1,-.55,1.0),(.09,-.62,.6));F.pair('palp','body',(.2,-.5,1.),(.3,-.95,.75))
    # Vorderkörper
    b=[tr(sph(.36,1.02,1.28,.62),(0,-.06,1.08)),tr(sph(.25,1.05,1.,.8),(0,-.4,1.1)),tr(sph(.17,1.2,1,.9),(0,-.12,1.24))]+[tr(sph(.13,1,1,.9),(math.sin(math.radians(a))*r*k,-math.cos(math.radians(a))*r,1.02)) for a,r in zip(ANG,HIP) for k in(-1,1)]
    b+=[tr(sph(.12,.9,1.1,1.),(k*.1,-.52,1.02)) for k in(-1,1)];F.add(rough_(fuse(b,.022 if not small else .05,5,.5),.018,7,1),'haut','body',tint=C,ang=70)
    # Hinterleib
    ab=[tr(sph(.62,.95,1.15,.9),(0,1.02,1.35)),tr(sph(.36,.9,1.,.85),(0,.56,1.2)),tr(sph(.24),(0,1.68,1.22))];a_=rough_(fuse(ab,.036 if not small else .09,6,.6),.035,4,2)
    F.add(a_,'haut','abd',tint=C,ang=70,tintf=lambda c:(1+.9*max(0,noise.noise(c*3)),1,1.1) )
    if not small:
        # leuchtende Zeichnung: liegt knapp über der Haut
        def on(x,y,o=.012):
            d=Vector((x,(y-1.02)/1.15*.95,0));z=math.sqrt(max(0,.62**2-(x/.95)**2-((y-1.02)/1.15)**2))*.9;return Vector((x,y,1.35+z+o))
        from skelett import skull
        for k in(-1,1):
            for i,(y,l) in enumerate(((.72,.16),(.92,.3),(1.14,.32),(1.36,.24),(1.54,.13))): F.add(tube([on(k*.035,y),on(k*l*.5,y+.06),on(k*l,y+.02),on(k*l*1.25,y-.08)],[.017,.022,.013,.003],n=14,res=6),'licht','abd',tint=G)
        F.add(tube([on(0,.6),on(0,.9),on(0,1.3),on(0,1.66)],[.006,.02,.022,.004],n=20,res=6),'licht','abd',tint=G)
        for k in(-1,1):
            for i in range(5):
                y=.68+i*.21;x=.42-abs(i-1.6)*.05;p=on(k*x,y,-.05);F.add(tube([p,p+Vector((k*.16,.05,.16)),p+Vector((k*.2,.2,.36-abs(i-2)*.05))],[.055,.03,.002],n=9,res=8),'bein','abd',tint=(.16,.12,.15))
        for k,x,l in((1,.07,.42),(-1,.07,.42),(1,.18,.3),(-1,.18,.3),(1,.27,.18),(-1,.27,.18)): F.add(tube([(k*x,-.36,1.27-x*.25),(k*x*1.5,-.4,1.27+l*.45),(k*x*1.7,-.22,1.27+l)],[.04,.024,.002],n=9,res=8),'bein','body',tint=(.2,.15,.18))
    # Augen, Giftzähne, Taster
    for x,y,z,r in((.055,-.655,1.17,.045),(.15,-.6,1.2,.036),(.1,-.6,1.27,.026),(.21,-.5,1.25,.024)):
        for k in(-1,1): F.add(tr(sph(r,u=12,v=8),(k*x,y,z)),'licht','body',tint=G)
    F.pairadd(lambda:join(tr(sph(.105,.85,.9,1.35,14,10),(.1,-.63,.93)),),'haut','fang',tint=C);F.pairadd(lambda:tube([(.1,-.66,.84),(.1,-.76,.7),(.075,-.7,.5),(.05,-.62,.42)],[.05,.04,.022,.002],n=12,res=10),'bein','fang',tint=(.13,.08,.08))
    F.pairadd(lambda:tube([(.2,-.5,1.02),(.33,-.75,1.1),(.33,-.98,.88),(.28,-1.08,.7)],[.05,.045,.036,.012],n=13,res=8),'haut','palp',tint=C)
    # Beine
    for i,(a,r,L) in enumerate(zip(ANG,HIP,LEN)):
        for s,k in(('L',1),('R',-1)):
            u=Vector((math.sin(math.radians(a))*k,-math.cos(math.radians(a)),0));h=u*r+V(0,0,1.02);kn=u*(r+.62)+V(0,0,1.78);an=u*(r+1.28)+V(0,0,.98);ft=u*(r+1.5)+V(0,0,0)
            n=f'{i}.{s}';F.bone('la'+n,'body',h,kn);F.bone('lb'+n,'la'+n,kn,an);F.bone('lc'+n,'lb'+n,an,ft)
            w=Vector((-u.y,u.x,0));res=10 if not small else 6
            F.add(tube([h,h.lerp(kn,.3)+V(0,0,.05),h.lerp(kn,.75)+V(0,0,.03),kn],[(.07,.08),(.095,.105),(.07,.08),(.058,.06)],n=13 if not small else 5,res=res),'haut','la'+n,tint=C)
            F.add(tube([kn,kn.lerp(an,.25)+u*.03,an],[(.062,.066),(.068,.075),(.042,.045)],n=11 if not small else 4,res=res),'haut','lb'+n,tint=C)
            F.add(tube([an,an.lerp(ft,.4)+u*.05,ft],[(.044,.046),(.038,.042),.004],n=11 if not small else 4,res=res),'bein','lc'+n,tint=(.15,.1,.13))
            if not small:
                for p,b in((kn,'lb'),(an,'lc')): F.add(tr(sph(.075 if p is kn else .056,1,1,1,12,8),p),'haut',b+n,tint=D)
                # Borsten und Dornen
                L_=[]
                for t in np.linspace(.12,.92,9):
                    p=h.lerp(kn,t)+V(0,0,.08);L_.append(tube([p,p+V(0,0,.09)+u*.05,p+V(0,0,.17)+u*.12],[.016,.01,.001],n=5,res=5))
                F.add(join(*L_),'bein','la'+n,tint=(.12,.09,.12));L_=[]
                for t in np.linspace(.08,.85,9):
                    for e in(-1,1): p=kn.lerp(an,t)+w*e*.04;L_.append(tube([p,p+w*e*.06+V(0,0,.05)+u*.05,p+w*e*.08+V(0,0,.02)+u*.14],[.013,.008,.001],n=5,res=5))
                p=kn+V(0,0,.03);L_.append(tube([p,p+V(0,0,.14)-u*.02,p+V(0,0,.26)+u*.06],[.04,.022,.001],n=7,res=7));F.add(join(*L_),'bein','lb'+n,tint=(.12,.09,.12))
                F.add(tube([kn.lerp(an,.12)+V(0,0,.07)+u*.03,kn.lerp(an,.7)+V(0,0,.05)+u*.02],[.012,.004],n=5,res=5),'licht','lb'+n,tint=G)
    return F
if __name__=='__main__':
    reset();a=spinne();a.build(ao=.6);export(OUT+'/spinne.glb',[a.arm,a.ob]);shot('/tmp/kz/spinne.jpg',[a.ob],views=((-28,14),(10,8),(150,22)),zoom=2.4)
    b=spinne(True);b.build(ao=.6);export(OUT+'/spinnling.glb',[b.arm,b.ob])
