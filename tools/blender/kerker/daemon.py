# Boss 4: Vharok, der Glutdämon
from skelett import *
JD=dict(hip=(.13,.02,.92),knee=(.17,-.1,.55),ank=(.18,.08,.17),toe=(.19,-.1,.04),sh=(.3,.03,1.45),el=(.41,.09,1.12),wr=(.45,-.03,.84),ha=(.455,-.07,.74))
def muscle(a,b,r,k=1.,**q):
    a,b=V(*a),V(*b);return tube([a,a.lerp(b,.35),a.lerp(b,.7),b],[r*.6,r*k,r*.85,r*.5],n=9,res=10)
def daemon():
    F=Fig('daemon',1.92);rig(F,jaw=True,J=JD);F.bones['head']=('neck',V(0,-.06,1.62),V(0,-.14,1.8));F.bones['jaw']=('head',V(0,-.06,1.66),V(0,-.2,1.58));F.bones['neck']=('chest',V(0,.02,1.5),V(0,-.05,1.62))
    F.pair('wa','chest',(.1,.14,1.42),(.42,.36,1.86));F.pair('wb','wa.',(.42,.36,1.86),(.95,.42,2.05));F.pair('wc','wb.',(.95,.42,2.05),(1.5,.4,1.5))
    for i in range(4): F.bone(f'tail{i}','pelvis' if i==0 else f'tail{i-1}',(0,.1+.17*i,.9-.17*i+.02*i*i),(0,.27+.17*i,.73-.17*i+.03*i*i))
    S=(.42,.1,.07);K=(.12,.07,.075);G=(1.,.36,.05)
    tf=lambda c:tuple(a*(1-t)+b*t for a,b,t in zip((1,1,1),(.3,.55,.8),(max(0,min(1,(.75-c.z)*1.6+max(0,abs(c.x)-.33)*3)),)*3))
    M=[tr(sph(.17,1.12,.8,1.),(0,.0,1.02)),tr(sph(.2,1.1,.78,1.),(0,.02,1.2)),tr(sph(.23,1.2,.8,.85),(0,.03,1.38)),tube([(0,.04,1.45),(0,.0,1.58),(0,-.05,1.68)],[.13,.1,.085],n=9)]
    for k in(-1,1):
        M+=[tr(sph(.125,1.15,.62,.85),(k*.11,-.115,1.38),(10,0,k*14)),tr(sph(.13,1.,1.,1.),(k*.3,.02,1.46)),muscle((k*.06,.02,1.6),(k*.31,.04,1.5),.095),muscle((k*.2,.09,1.42),(k*.13,.07,1.1),.11),muscle((k*.31,.0,1.45),(k*.41,.05,1.14),.098,1.1),muscle((k*.33,.08,1.42),(k*.42,.13,1.14),.075),muscle((k*.41,.08,1.16),(k*.45,-.03,.84),.082,1.1),
            muscle((k*.13,.0,.98),(k*.17,-.08,.56),.135,1.1),muscle((k*.14,.08,.98),(k*.17,-.03,.56),.1),muscle((k*.17,-.07,.58),(k*.18,.08,.18),.085,1.15),tr(sph(.07),(k*.17,-.11,.55)),tube([(k*.177,.02,.34),(k*.181,.06,.2),(k*.183,.05,.1)],[.066,.056,.06],n=6),tr(sph(.105,1,1,.9),(k*.09,.09,.94))]
        M+=[tr(sph(.052,1.05,.7,.8),(k*.052,-.142,1.24-j*.082)) for j in range(4)]
    body=rough_(fuse(M,.0165,3,.42),.008,13,1);L=['pelvis','spine','chest','neck','head']+[a+q for a in('uarm','farm','thigh','shin') for q in('.L','.R')]
    def w(c,s=F):
        W={};k='.L' if c.x>0 else '.R'
        B=['pelvis','spine','chest','neck']+([a+k for a in('uarm','farm')] if abs(c.x)>.2 and c.z>.75 else [])+([a+k for a in('thigh','shin')] if c.z<1.02 else [])
        for b in B:
            _,h,t=s.bones[b];d=t-h;q=max(0,min(1,(c-h).dot(d)/max(d.length_squared,1e-9)));W[b]=1/((c-h-d*q).length+.02)**4
        return W
    GL=lambda c:max(0,min(1,1.25-abs(c.z-1.33)*3.2-abs(c.x)*1.1+noise.noise(c*6)*.55)) if c.y<.05 else max(0,min(.7,.5-abs(c.x)*3+noise.noise(c*5)*.5)) if c.z>1 else max(0,noise.noise(c*5)*.8-.1)
    GA=lambda c:max(0,min(1,noise.noise(c*6)*1.2))
    F.add(body,'glut','chest',tint=S,ang=80,wf=w,tintf=tf,uvs=1.5,glow=GL)
    # Kopf
    H=[tr(sph(.092,.95,1.12,1.),(0,-.08,1.74)),tr(sph(.062,1.05,1.25,.72),(0,-.17,1.7)),tube([(-.075,-.13,1.775),(0,-.175,1.755),(.075,-.13,1.775)],[.028,.03,.028],n=9)]+[tube([(k*.05,-.17,1.7),(k*.083,-.1,1.705),(k*.09,-.03,1.72)],[.03,.03,.02],n=7) for k in(-1,1)]
    cut=[tr(sph(.026,1.25,1.2,.7),(k*.043,-.186,1.738),(0,k*-22,0)) for k in(-1,1)]+[tr(sph(.01,.8,1.4,1.),(k*.016,-.245,1.71)) for k in(-1,1)]
    F.add(rough_(fuse(H,.0068,3,.6,cut),.005,24,3),'glut','head',tint=S,ang=80,uvs=2,glow=lambda c:.0 if c.z<1.79 else .5)
    F.add(rough_(fuse([tube([(k*.075,-.05,1.665),(k*.068,-.13,1.62),(k*.03,-.215,1.61),(0,-.225,1.612)],[(.02,.03),.026,.025,.026],n=11) for k in(-1,1)]+[tr(sph(.05,1,1.4,.4),(0,-.14,1.62))],.0075,3,.6),.004,24,5),'glut','jaw',tint=(.3,.08,.06),ang=80,uvs=2,glow=GA)
    F.add(spk(0,-.235,1.6,-.03,-.09),'bein','jaw',tint=K)
    T=[];U=[]
    for i in range(12):
        x=-.052+i*.0095;y=-.232+x*x*22;l=.045 if i in(2,9) else .024;T.append(tube([(x,y,1.672),(x,y-.004,1.672-l*.6),(x,y+.003,1.672-l)],[.0065,.005,.0005],n=5,res=6));U.append(tube([(x*.9,y+.012,1.628),(x*.9,y+.008,1.628+l*.5),(x*.9,y+.016,1.628+l*.9)],[.006,.0045,.0005],n=5,res=6))
    F.add(join(*T),'bein','head',tint=(.85,.75,.55));F.add(join(*U),'bein','jaw',tint=(.85,.75,.55));F.add(tr(sph(.045,1,1.7,.55),(0,-.13,1.655)),'licht','head',tint=(1.,.28,.03))
    for k in(-1,1):
        F.add(tr(sph(.0145,1.5,.8,.75,12,8),(k*.043,-.178,1.738),(0,k*-22,0)),'licht','head',tint=(1.,.75,.2))
        # Hörner geringelt
        P=[(k*.07,-.07,1.8),(k*.16,-.04,1.87),(k*.255,-.02,1.92),(k*.29,-.09,2.05),(k*.23,-.18,2.16)];n=46;h=tube(P,[.043,.044,.036,.022,.001],n=n,res=12)
        for i,v in enumerate(h.verts):
            ring=min(i//12,n-1);t=ring/n;c=spline(P,n)[ring];v.co=V(*c)+(v.co-V(*c))*(1+.14*(1-t)*math.sin(ring*1.9))
        F.add(h,'bein','head',tint=K,tintf=lambda c:(1+max(0,c.z-1.98)*14,1+max(0,c.z-1.98)*6,1+max(0,c.z-1.98)*3),ang=50)
        F.add(tube([(k*.085,-.02,1.76),(k*.13,.05,1.78),(k*.15,.14,1.83)],[.024,.018,.001],n=8,res=8),'bein','head',tint=K)
        for i in range(3): F.add(tube([(k*(.045+.018*i),-.1+.03*i,1.63),(k*(.055+.025*i),-.1+.04*i,1.58),(k*(.06+.03*i),-.06+.05*i,1.55)],[.014,.01,.001],n=6,res=7),'bein','jaw',tint=K)
    for i in range(9):
        z=1.8-i*.095;y=.03+.13*math.sin(min(1,i/4)*math.pi/2)+(.0 if i<6 else -.02*(i-5));b='head' if i==0 else 'neck' if i<3 else 'chest' if i<6 else 'spine' if i<8 else 'pelvis';l=.13-abs(i-3)*.012;F.add(tube([(0,y-.03,z),(0,y+l*.5,z+.03),(0,y+l,z+.085)],[(.022,.034),(.014,.024),.001],n=8,res=8),'bein',b,tint=K)
    # Obsidianplatten Schulter/Unterarm/Schienbein, Glutader in der Brust
    F.pairadd(lambda:join(*[tr(stone(.2-.03*i,.22-.03*i,.075,seed=30+i,n=18,bev=.05,sub=1),(.31+.032*i,.03,1.575-.062*i),(0,30+10*i,0)) for i in range(3)]+[tube([(.33+.03*i,-.05+.08*i,1.58),(.38+.03*i,-.06+.09*i,1.68),(.36+.03*i,-.04+.1*i,1.79-.05*i)],[.032,.02,.001],n=8,res=8) for i in(0,1)]),'fels','uarm',tint=(.17,.13,.14),ang=28)
    F.pairadd(lambda:join(*[tr(stone(.13,.075,.13,seed=40+i,n=16,bev=.05,sub=1),(.47+.008*i,.06-.045*i,1.06-.095*i),(-20,0,40)) for i in range(3)]+[tube([(.46,.1,1.1),(.49,.2,1.12),(.5,.27,1.2)],[.035,.02,.001],n=7,res=8)]),'fels','farm',tint=(.17,.13,.14),ang=28)
    F.pairadd(lambda:join(*[tr(stone(.12-.02*i,.07,.13,seed=50+i,n=16,bev=.05,sub=1),(.172,-.15+.055*i,.56-.11*i),(24,0,0)) for i in range(3)]),'fels','shin',tint=(.17,.13,.14),ang=28)
    # Hände, Hufe
    def hand():
        x,y,z=JD['ha'];L=[tr(sph(.058,.85,1.,1.1,12,8),(x,y+.02,z+.05))];C=[]
        for i in range(4):
            fy=y-.055+i*.034;L.append(tube([(x+.01,fy*.7+y*.3,z+.06),(x+.04,fy,z+.02),(x+.03,fy,z-.025),(x-.012,fy,z-.036)],[.019,.02,.018,.014],n=10,res=8))
        L.append(tube([(x-.02,y-.02,z+.05),(x-.05,y-.055,z+.01),(x-.02,y-.075,z-.02)],[.02,.019,.013],n=8,res=8));return fuse(L,.0095,2,.6)
    F.pairadd(hand,'haut','hand',tint=(.14,.07,.07),ang=70)
    F.pairadd(lambda:join(*[tube([(JD['ha'][0]-.008,JD['ha'][1]-.055+i*.034,.705),(JD['ha'][0]-.045,JD['ha'][1]-.06+i*.036,.71),(JD['ha'][0]-.062,JD['ha'][1]-.06+i*.036,.745)],[.014,.01,.001],n=7,res=7) for i in range(4)]),'bein','hand',tint=K)
    F.pairadd(lambda:join(*[tr(box(.062,.2,.11,.018,2,.62),(.185+e*.034,-.03,.055),(0,0,-e*5)) for e in(-1,1)]+[tr(sph(.066,1,1.1,.8,14,10),(.182,.02,.12))]),'haut','foot',tint=K)
    # Schweif
    P=[(0,.08,.94),(0,.27,.76),(0,.44,.62),(0,.61,.54),(0,.8,.54)];F.add(tube(P,[.075,.056,.042,.03,.018],n=30,res=12),'glut','tail0',soft=['tail0','tail1','tail2','tail3'],tint=(.3,.08,.06),uvs=2,glow=GA);F.add(tr(prism([(0,-.03),(.06,.02),(.03,.05),(0,.18),(-.03,.05),(-.06,.02)],.02,.006,1),(0,.79,.54),(-90,0,0)),'bein','tail3',tint=K)
    # Flügel: Arm, Finger, zerfetzte Haut
    def wing():
        A,B,C=V(.1,.14,1.42),V(.42,.36,1.86),V(.95,.42,2.05);tips=[V(1.62,.4,1.62),V(1.36,.46,1.12),V(.98,.46,.88),V(.55,.42,.86)];return A,B,C,tips
    A,B,C,tips=wing()
    ww=lambda s:(lambda c:(lambda x:{'wa'+s:max(.001,1-abs(x-.2)/.28) if x>.2 else 1,'wb'+s:max(.001,1-abs(x-.62)/.36),'wc'+s:max(.001,min(1,(x-.62)/.4))})(abs(c.x)))
    for s,sg in(('.L',1),('.R',-1)):
        f=lambda b:mirror(b) if sg<0 else b
        F.add(f(tube([A,A.lerp(B,.5)+V(0,.02,.03),B],[.052,.045,.036],n=9)),'glut','wa'+s,tint=S,uvs=2,glow=GA);F.add(f(tube([B,B.lerp(C,.5)+V(0,0,.03),C],[.036,.029,.026],n=9)),'glut','wb'+s,tint=(.3,.08,.06),uvs=2,glow=GA)
        F.add(f(join(*[tube([C,C.lerp(t,.5)+(t-V(.6,.4,1.2))*.1,t],[.022,.015,.003],n=12,res=8) for t in tips])),'haut','wc'+s,wf=ww(s),tint=K);F.add(f(tube([C,C+V(.02,-.03,.09),C+V(-.03,-.08,.19)],[.026,.018,.001],n=8,res=8)),'bein','wc'+s,tint=K)
        rays=[(C,t) for t in tips]+[(B,V(.2,.26,.95))];vs=[];fs=[];nu,nv=9,14
        def pt(i,t):
            o,e=rays[i];return o.lerp(e,t)+(e-V(.6,.4,1.2))*.4*t*(1-t)*(1 if i<4 else 0)
        idx={}
        for i in range(4):
            for a in range(nu+1):
                for b in range(nv+1):
                    u=a/nu;t=b/nv;t2=t*(1-.24*math.sin(u*math.pi)*(t**2)) - (0.05*max(0,noise.noise(V(u*9,i*3.,1)))*t**6)
                    p=pt(i,t2).lerp(pt(i+1,t2),u)+V(0,.05*math.sin(u*math.pi)*t,0);idx[i,a,b]=len(vs);vs.append(p)
        for i in range(4):
            for a in range(nu):
                for b in range(nv):
                    if noise.noise(V(a*.55+i*4,b*.42,2))>9: continue
                    fs.append((idx[i,a,b],idx[i,a+1,b],idx[i,a+1,b+1],idx[i,a,b+1]))
        import kit;m=kit._bm(vs,fs);bmesh.ops.remove_doubles(m,verts=m.verts[:],dist=.0015);m=solid(m,.005)
        F.add(f(m),'haut','wb'+s,wf=ww(s),tint=(.34,.07,.05),tintf=lambda c:(1.25-.6*max(0,1.5-c.z),)+(1.,1.),ang=80,wear=.2)
    # Lendenschurz aus Ketten und Leder
    from koenig import ragged
    F.add(tr(lathe([(.17,-.03),(.19,-.025),(.19,.025),(.17,.03)],30,1.08,.86),(0,.01,1.0)),'leder','pelvis',tint=(.2,.12,.08));s_,j_,_,_=skull(1.7,False);F.add(tr(join(s_,j_),(0,-.18,.95),(8,0,0),.7),'bein','pelvis',tint=(.7,.6,.45),ang=60)
    F.add(tr(ragged(.1,.09,.99,.45,0,0,12,14,9,0,.014,.1,-.3),(0,-.165,0)),'leder','pelvis',tint=(.2,.1,.07),ang=70,wf=lambda c:{'pelvis':max(.05,(c.z-.45)*1.8),'thigh.L':max(.02,.5-(c.z-.45)),'thigh.R':max(.02,.5-(c.z-.45))})
    # Glutklinge
    g=V(-.455,-.07,.74);P=lambda bm:tr(bm,g,(90,0,0));e=[(-.05,.16),(-.1,.24),(-.075,.4),(-.12,.5),(-.09,.72),(-.14,.84),(-.1,1.05),(-.02,1.36),(.03,1.42),(.045,1.2),(.1,1.08),(.06,.9),(.09,.72),(.055,.55),(.08,.4),(.05,.24),(.05,.16)]
    F.add(P(rough_(prism(e,.045,.014,1),.004,20,3)),'fels','grip.R',tint=(.15,.12,.13),ang=20);F.add(P(tube([(-.0,0,.2),(-.02,0,.4),(.0,0,.6),(-.03,0,.85),(-.01,0,1.1),(.005,0,1.33)],[(.014,.026),(.02,.029),(.013,.029),(.021,.029),(.013,.028),.003],n=30,res=8,up=(0,1,0))),'licht','grip.R',tint=G)
    F.add(P(join(tube([(-.2,0,.23),(-.1,0,.13),(0,0,.12),(.1,0,.13),(.2,0,.23)],[.002,.026,.035,.026,.002],n=17),tube([(0,0,-.28),(0,0,-.22),(0,0,.12)],[.036,.02,.022],n=13),tube([(0,0,-.27),(0,0,-.38)],[.02,.001],n=5))),'metall','grip.R',tint=(.25,.2,.2))
    return F
def spk(x,y,z,dy,dz): return tube([(x,y,z),(x,y+dy*.6,z+dz*.5),(x,y+dy,z+dz)],[.02,.013,.001],n=7,res=8)
if __name__=='__main__':
    reset();F=daemon();F.build(ao=.4);export(OUT+'/daemon.glb',[F.arm,F.ob]);shot('/tmp/kz/daemon.jpg',[F.ob],views=((-28,4),(8,4),(160,8)),zoom=2.6,res=(640,640))
