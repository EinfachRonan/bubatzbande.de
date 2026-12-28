# BORDUN, der Krötenpfeifer: breit, gehockt, feuchte orangerote Haut mit dunklen Flecken, Kehlsack, Sackpfeife mit drei Bordunpfeifen auf dem Rücken.
from fein import *
from kit import _bm
ORANGE=(.58,.125,.022);FLECK=(.030,.012,.016);BAUCH=(.70,.46,.22);KARO=(.012,.105,.095);ROT=(.42,.03,.025);LEDER=(.10,.042,.02);EBEN=(.035,.022,.02);ELF=(.78,.66,.46);GOLD=(.86,.56,.2)
HB=1.18
GE=dict(sh=(.30,.0,.90),el=(.50,.10,.66),wr=(.50,-.17,.50),ha=(.50,-.25,.44),hip=(.20,.10,.50),knee=(.50,-.17,.55),ank=(.40,.13,.14),toe=(.47,-.18,.03))
KN=['pelvis','spine','chest','neck','head']
def paar(p,k): return (p[0]*k,p[1],p[2])
def maul(x,y): return 1.055+.62*max(0,abs(x)-.03)**2-.02*(y<-.3)
def koerper(h=.0085,warzen=True):
    t=Ton((-.72,-.56,-.02),(.72,.5,1.42),h);g=GE
    t.plus(ell((0,.03,.60),(.335,.30,.30)),0).plus(ell((0,-.05,.54),(.31,.29,.25)),.08).plus(ell((0,.07,.86),(.30,.23,.24)),.14)
    # Kopf: breites Maul, flache Schnauze, dicke Drüsen hinter den Augen
    t.plus(ell((0,-.10,1.12),(.30,.27,.145)),.10).plus(ell((0,-.25,1.10),(.235,.17,.105)),.09).plus(ell((0,-.17,1.005),(.315,.265,.085)),.05)
    t.beide(lambda k:ell((k*.225,.10,1.16),(.085,.15,.065),(-14,0,k*-14)),.05).beide(lambda k:ell((k*.17,-.12,1.225),(.115,.12,.10)),.05)
    for k in(1,-1):
        t.plus(seil_([paar(g['sh'],k),paar((.42,.07,.79),k),paar(g['el'],k)],[.095,.082,.066]),.09).plus(seil_([paar(g['el'],k),paar((.515,-.05,.60),k),paar(g['wr'],k)],[.066,.088,.05]),.035)
        t.plus(seil_([paar(g['hip'],k),paar((.38,-.04,.58),k),paar(g['knee'],k)],[.155,.150,.088]),.07).plus(seil_([paar(g['knee'],k),paar((.475,.02,.36),k),paar(g['ank'],k)],[.085,.098,.052]),.03).plus(seil_([paar(g['ank'],k),paar((.415,.06,.075),k),paar((.44,-.06,.055),k)],[.054,.05,.045]),.03)
        # Hand: Teller, vier Finger mit Haftballen
        hx=k*g['ha'][0];t.plus(ell((hx,-.235,.455),(.062,.055,.036),(-18,0,0)),.04)
        for i,(dx,dy,l) in enumerate(((.085,-.02,.75),(.05,-.105,1.),(-.012,-.12,1.02),(-.075,-.06,.8))):
            a=(hx+k*dx*.35,-.25+dy*.3,.452);b=(hx+k*dx*.85,-.26+dy*.9,.462);c=(hx+k*dx*1.25,-.27+dy*1.45,.415);t.plus(seil_([a,b,c],[.026,.0195,.017]),.022).plus(ell(c,(.032,.032,.024)),.012)
        # Fuß: lange Zehen
        for i in range(5):
            w=math.radians(-48+i*25);l=(.17,.235,.27,.25,.19)[i];o=(k*.44,-.04,.05);p=lambda s,z:(o[0]+k*math.sin(w)*l*s,o[1]-math.cos(w)*l*s,z);t.plus(seil_([o,p(.55,.052),p(1,.022)],[.034,.0225,.018]),.025).plus(ell(p(1.02,.022),(.027,.027,.02)),.012)
    # Augenhöhlen, Nasenlöcher, Trommelfell
    t.beide(lambda k:ell((k*.185,-.145,1.245),(.083,)*3),.012,True).beide(lambda k:ell((k*.235,-.22,1.235),(.085,.07,.052),(0,0,k*35)),.02,True)
    t.beide(lambda k:seil_([(k*.05,-.40,1.155),(k*.062,-.365,1.17)],[.013,.008]),.018,True).beide(lambda k:reifen((k*.293,-.015,1.105),.046,.011,(0,90,k*-8)),.014).beide(lambda k:ell((k*.30,-.015,1.105),(.014,.036,.036)),.012,True)
    # Maulspalt, tief genug, um ihn aufzureißen
    P=t.P;x,y,z=P[...,0],P[...,1],P[...,2];zm=1.055+.62*np.maximum(0,np.abs(x)-.03)**2;tief=.09;sp=np.maximum(np.maximum(np.abs(z-zm)-.0085,-(t.d+tief)),y-.03);lip=np.exp(-((z-zm)/.024)**2)*(y<.02);t.d-=lip.astype(np.float32)*.008*(t.d<.04);t.d=smax(t.d,-sp.astype(np.float32),.012)
    # Hautfalten: Flanken, Armbeuge, Stirn
    fa=lambda P:-.007*np.sin(P[...,2]*95+3*np.sin(P[...,0]*9))*np.exp(-((P[...,2]-.93)/.09)**2)*(np.abs(P[...,0])>.17)*(P[...,1]<.12)-.0045*np.sin(P[...,2]*80+P[...,1]*30)*np.exp(-((P[...,2]-.62)/.12)**2)*(np.abs(P[...,0])>.24)*(np.abs(P[...,0])<.36);t.drauf(fa);t.rau(.0022,.03,4)
    if warzen:
        ob=lambda P:((P[:,1]>.0)&(P[:,2]>.62)&(np.abs(P[:,0])<.36))|((P[:,2]>1.13)&(P[:,1]>-.3))|((np.abs(P[:,0])>.36)&(P[:,2]>.5)&(P[:,1]>-.1))|((np.abs(P[:,0])>.3)&(P[:,2]<.72)&(P[:,2]>.2)&(P[:,1]>-.12)&(P[:,2]>.3))
        r=random.Random(5)
        for i,p in enumerate(t.haut(150,ob,3,.042)):
            if min(np.linalg.norm(p-np.array((k*.185,-.145,1.245))) for k in(1,-1))<.115: continue
            s=r.choice((.013,.016,.021,.030)) if i<95 else .011;t.plus(ell(p,(s,s,s*.85)),.016)
    return t.netz(2)
def flecken(c):
    """Hautfarbe: Rücken orangerot mit dunklen, hell gesäumten Flecken, Bauch sahnig; Maul innen dunkel"""
    x,y,z=c;b=0;n=noise.noise(Vector((x*4.2,y*4.2,z*4.2)))*.12
    hell=max(0,min(1,(-y-.12+n*1.1+(.10 if .3<z<.98 else 0)-abs(x)*.35)*9))*(1 if z<1.04 else 0);hell=max(hell,max(0,min(1,(1.02-z+n*.3)*18))*(z>.93)*(y<-.05)*max(0,min(1,(.30-abs(x))*20)));
    unt=max(0,min(1,(.34-z)*5))*.0
    v=noise.noise(Vector((abs(x)*6.3+(.35 if x>0 else 0),y*6.3+2.1,z*6.3)))+.35*noise.noise(Vector((x*14,y*14,z*14)));f=max(0,min(1,(v-.17)*16));rand=max(0,min(1,(v-.09)*16))*(1-f);st=max(0,min(1,(abs(x)-.30)*30))*.0
    # Streifen über Schenkel und Unterarme
    if abs(x)>.36 and z<.8: s=math.sin(y*30+z*26+n*22);f=max(f*.0,max(0,min(1,(s-.42)*6)));rand=max(0,min(1,(s-.12)*6))*(1-f)
    o=Vector(ORANGE)*(1+n*1.6);o=o.lerp(Vector((.80,.34,.06)),rand*.65);o=o.lerp(Vector(FLECK),f*.985);o=o.lerp(Vector(BAUCH)*(1+n),hell)
    if y<-.0:
        zm=1.055+.62*max(0,abs(x)-.03)**2
        if abs(z-zm)<.0105:
            d=(x/.315)**2+((y+.17)/.265)**2+((z-1.06)/.16)**2
            if d<.93: return (.24,.03,.045)
            o=o.lerp(Vector((.10,.02,.02)),.6)
    if z<.075 or (abs(abs(x)-.5)<.17 and y<-.27 and z<.445): o=o.lerp(Vector((.70,.33,.12)),.45)
    return tuple(o)
def haut_w(F):
    seg={b:(F.bones[b][1],F.bones[b][2]) for b in F.bones}
    def w(c):
        x,y,z=c;q='.L' if x>0 else '.R';W={}
        def ab(b): h,t=seg[b];d=t-h;k=max(0,min(1,(c-h).dot(d)/max(d.length_squared,1e-9)));return (c-h-d*k).length
        L=[b+q for b in('uarm','farm','hand','thigh','shin','foot')]+['pelvis','spine','chest','head']
        R={'pelvis':.24,'spine':.26,'chest':.24,'head':.2,'thigh'+q:.13,'shin'+q:.08,'foot'+q:.05,'uarm'+q:.085,'farm'+q:.075,'hand'+q:.05}
        for b in L: e=max(.012,ab(b)-R[b]+.03) if b in R else .1;W[b]=1/(e+.018)**3.2
        if z<.98: W['head']*=max(0,1-(.98-z)*9)
        if z<.2: W={'foot'+q:1,'shin'+q:max(0,(z-.10)*9)}
        zm=1.055+.62*max(0,abs(x)-.03)**2
        if y<.03 and .93<z<=zm+.0 and abs(x)<.34 and y<-.02+.0:
            j=max(0,min(1,(z-.94)/.045))*max(0,min(1,(-.02-y)/.10));s=sum(W.values())
            for b in W: W[b]*=1-j
            W['jaw']=s*j
        return W
    return w
def bordun():
    F=Fein('bordun',HB);g=GE;b=F.bone
    b('root',None,(0,0,0),(0,0,.1));b('pelvis','root',(0,.06,.50),(0,.05,.62));b('spine','pelvis',(0,.05,.64),(0,.05,.78));b('chest','spine',(0,.06,.80),(0,.04,.95));b('neck','chest',(0,.03,.97),(0,.0,1.03));b('head','neck',(0,.0,1.04),(0,-.16,1.14));b('jaw','head',(0,.03,1.06),(0,-.3,1.0));b('sack','chest',(0,-.20,.93),(0,-.3,.88));b('zunge','head',(0,-.22,1.055),(0,-.35,1.055))
    F.pair('uarm','chest',g['sh'],g['el']);F.pair('farm','uarm.',g['el'],g['wr']);F.pair('hand','farm.',g['wr'],g['ha']);F.pair('grip','hand.',g['ha'],(g['ha'][0],g['ha'][1]-.2,g['ha'][2]));F.pair('thigh','pelvis',g['hip'],g['knee']);F.pair('shin','thigh.',g['knee'],g['ank']);F.pair('foot','shin.',g['ank'],g['toe']);b('balg','chest',(0,.25,.86),(0,.36,.98));b('pf0','balg',(-.10,.34,1.10),(-.4,.4,1.7));b('pf1','balg',(.0,.37,1.14),(0,.5,1.9));b('pf2','balg',(.10,.34,1.10),(.4,.4,1.6))
    K=koerper();F.add(K,'kroete','chest',tintf=flecken,wf=haut_w(F),ang=70,dec=1.35)
    # Schwimmhäute
    for k in(1,-1):
        A=[]
        for i in range(4):
            def z_(i,s): w=math.radians(-48+i*25);l=(.17,.235,.27,.25,.19)[i];return Vector((k*(.44+math.sin(w)*l*s),-.04-math.cos(w)*l*s,.052-.03*max(0,s-.45)))
            vs=[];fs=[];n=6
            for j in range(n+1):
                s=j/n*.86;a,c=z_(i,s),z_(i+1,s)
                for m in range(5): t=m/4;p=a.lerp(c,t);p+=(Vector((k*.44,-.04,.05))-p)*(.24*math.sin(t*math.pi)*s);p.z-=.006*math.sin(t*math.pi);vs.append(p)
            for j in range(n):
                for m in range(4): q=j*5+m;fs.append((q,q+1,q+6,q+5))
            A.append(solid(_bm(vs,fs),.006))
        F.add(join(*A),'nass','foot.'+('L' if k>0 else 'R'),tint=(.62,.2,.06),ang=60)
    # Augen: gewölbt, goldene Iris, Lider aus der Haut
    for k in(1,-1):
        c=Vector((k*.185,-.145,1.245));r=.080;D=Vector((k*.52,-.82,.14)).normalized();X=D.cross(Vector((0,0,1))).normalized();Y=X.cross(D)*-1;Y=Y if Y.z>0 else -Y;F.add(tr(sph(r,1,1,1,36,26),c),'iris','head',tint=(.86,.42,.05),q=lambda v,c=c,X=X,Y=Y,D=D,r=r:Vector((((v-c).dot(X))/r*1.28,((v-c).dot(Y))/r*1.28,0)) if (v-c).dot(D)>0 else Vector((3,3,0)),ang=80)
        lid=Ton((c.x-.13,c.y-.14,c.z-.12),(c.x+.13,c.y+.13,c.z+.13),.005);lid.plus(ell(c,(.0935,.0935,.0935)),0).minus(ell(c,(.0785,)*3),0);lid.minus(ell(tuple(c+D*.085-Vector((0,0,.004))),(.092,.092,.044),(0,0,math.degrees(math.atan2(D.x,-D.y)))),.012);F.add(lid.netz(1),'kroete','head',tintf=lambda v:tuple(Vector(ORANGE).lerp(Vector(FLECK),max(0,min(.85,(v.z-1.275)*16)))),ang=70)
    # Kehlsack
    s=Ton((-.3,-.52,.66),(.3,-.0,1.08),.0085);s.plus(ell((0,-.255,.895),(.205,.135,.125)),0).plus(ell((0,-.21,.97),(.23,.13,.07)),.06);s.drauf(lambda P:-.0035*np.cos(P[...,0]*70)*np.clip((P[...,2]-.86)*7,0,1));F.add(s.netz(2),'nass','sack',tintf=lambda v:tuple(Vector((.80,.50,.20)).lerp(Vector((.78,.27,.07)),max(0,min(1,(v.z-.88)*8)))),wf=lambda c:{'sack':1} if c.z<.93 else {'sack':max(.0,1-(c.z-.93)*16),'jaw':min(1,(c.z-.93)*16)},ang=75)
    # Zunge liegt im Maul
    F.add(tube([(0,-.12,1.052),(0,-.24,1.055),(0,-.33,1.052)],[(.05,.007),(.075,.009),(.05,.007)],n=9,res=12),'nass','zunge',tint=(.55,.09,.11))
    dudelsack(F);kleid(F);return F
def dudelsack(F):
    # Balg: Karostoff, Naht, Quasten
    t=Ton((-.42,.12,.60),(.42,.66,1.30),.0095);t.plus(ell((0,.36,.92),(.27,.15,.20)),0).plus(ell((-.08,.36,1.02),(.17,.12,.12)),.08).plus(ell((.10,.36,1.0),(.15,.12,.12)),.08);t.drauf(lambda P:-.006*np.sin(np.arctan2(P[...,0],P[...,2]-.92)*13+1.3*np.sin(P[...,2]*14))*np.clip(np.hypot(P[...,0],P[...,2]-.92)*5-.35,0,1));t.rau(.003,.045,8);F.add(t.netz(2),'karo','balg',tint=KARO,q=lambda v:Vector((v.x*.9+v.z*.5,v.z*.9-v.x*.5+v.y*.4,0)),ang=75)
    n=[(math.cos(a)*.273,.365+.012*math.sin(3*a),.925+math.sin(a)*.205) for a in np.linspace(0,math.tau,40)];F.add(tube(n,.0115,n=80,res=7),'tau_','balg',tint=(.62,.40,.12))
    fr=[]
    for a in np.linspace(math.radians(188),math.radians(352),24): p=Vector((math.cos(a)*.283,.365,.925+math.sin(a)*.215));d=Vector((math.cos(a),0,math.sin(a)));fr.append(tube([p,p+d*.035+Vector((0,.004,-.006)),p+d*.055+Vector((0,.0,-.03))],[.011,.0095,.012],n=6,res=6))
    F.add(join(*fr),'wolle','balg',tint=(.66,.42,.12))
    # drei Bordunpfeifen: Ebenholz, Elfenbeinringe, Messing, verschieden lang
    for i,(x,ric,l,s) in enumerate(((-.115,(-.50,.13,1.),.74,.95),(.0,(-.05,.22,1.),1.0,1.08),(.115,(.52,.13,1.),.56,.9))):
        o=Vector((x,.365,1.085 if i!=1 else 1.105));d=Vector(ric).normalized();M=d.to_track_quat('Z','Y').to_matrix().to_4x4();setz=lambda b,o=o,M=M,s=s:(b.transform(Matrix.Translation(o)@M@Matrix.Diagonal((s,s,1,1))),b)[1];b=f'pf{i}'
        F.add(setz(lathe([(.034,-.05),(.040,-.02),(.040,.02),(.030,.05),(.030,.07),(.024,.09),(.0235,l*.40),(.031,l*.42),(.0335,l*.46),(.028,l*.50),(.0215,l*.52),(.0215,l*.78),(.029,l*.81),(.033,l*.85),(.030,l*.90),(.039,l*.95),(.047,l*.985),(.047,l),(.030,l),(.026,l*.95),(0,l*.94)],26)),'ebenholz',b,tint=EBEN,ang=42,q=lambda v,M=M:M.to_3x3().transposed()@v)
        F.add(setz(join(*[lathe([(r,z-h),(r+.007,z-h*.8),(r+.011,z),(r+.007,z+h*.8),(r,z+h)],26) for r,z,h in((.031,.06,.014),(.0285,l*.41,.012),(.0275,l*.80,.012),(.0425,l*.965,.02))])),'elfen',b,tint=ELF,ang=50)
        F.add(setz(join(*[lathe([(r,z-h),(r+.004,z-h),(r+.004,z+h),(r,z+h)],26) for r,z,h in((.0235,l*.38,.016),(.0215,l*.535,.022),(.0215,l*.765,.008))],*[tr(reif_((0,0,l*q_),.0245,.0035)) for q_ in(.2,.24,.28,.62,.66)])),'messing',b,tint=GOLD,ang=45)
        F.add(setz(tr(sph(.020,1,1,.35,14,8),(0,0,l*.952))),'licht',b,tint=(1.,.42,.08))
    # Schnüre zwischen den Pfeifen mit Quasten
    p=[Vector((-.115,.365,1.085))+Vector((-.50,.13,1.)).normalized()*.44,Vector((0,.365,1.105))+Vector((-.05,.22,1.)).normalized()*.50,Vector((.115,.365,1.085))+Vector((.52,.13,1.)).normalized()*.36]
    for a,c,w in((0,1,'pf1'),(1,2,'pf1')):
        A,B=p[a],p[c];m=(A+B)/2-Vector((0,-.02,.10));F.add(tau([A,A.lerp(m,.6)-Vector((0,0,.015)),m,B.lerp(m,.6)-Vector((0,0,.015)),B],.0085,30,res=5),'tau_','balg',tint=ROT,wf=lambda v,A=A,B=B,a=a,c=c:{f'pf{a}':max(0,1-(v-A).length*3.4),f'pf{c}':max(0,1-(v-B).length*3.4),'balg':.25});F.add(join(tr(sph(.018,1,1,1,12,8),m-Vector((0,0,.02))),*[tube([m-Vector((0,0,.03)),m+Vector((math.cos(q)*.014,math.sin(q)*.014,-.065)),m+Vector((math.cos(q)*.017,math.sin(q)*.017,-.10))],[.006,.007,.005],n=5,res=5) for q in np.linspace(0,math.tau,9)[:-1]]),'wolle','balg',tint=ROT)
def reif_(p,r,d,seg=22): return tr(lathe([(r-d*.4,-d),(r+d*.6,-d*.7),(r+d,0),(r+d*.6,d*.7),(r-d*.4,d)],seg),p)
def huelle(c,r,raus=.012):
    """Punkt auf dem Bauchoval in Richtung c"""
    return c
def band(F,K,pts,b,d,m,tint,bone,wf=None,q=None,ab=.012,n=40):
    """Riemen, der dem Körper folgt: Punkte werden auf die Oberfläche gezogen"""
    from mathutils.bvhtree import BVHTree
    T=BVHTree.FromBMesh(K);C=[Vector(p) for p in spline(pts,n)];vs=[];fs=[];P=[];Ns=[]
    for c in C: p,no,_,_=T.find_nearest(c);P.append(p);Ns.append(no)
    for _ in range(3): Ns=[(Ns[max(0,i-1)]+Ns[i]*2+Ns[min(n-1,i+1)]).normalized() for i in range(n)];P=[(P[max(0,i-1)]+P[i]*2+P[min(n-1,i+1)])/4 if 0<i<n-1 else P[i] for i in range(n)]
    for i in range(n):
        t=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized();o=Ns[i];w=t.cross(o).normalized()
        for u,h in((-1,0),(-.86,1),(0,1.12),(.86,1),(1,0),(0,-.3)): vs.append(P[i]+w*b*u+o*(ab+d*h))
    for i in range(n-1):
        for j in range(6): fs.append((i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j))
    bm=_bm(vs,fs);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);F.add(bm,m,bone,tint=tint,wf=wf,q=q,ang=40);return P,Ns
def kleid(F):
    R=Ton((-.5,-.5,.2),(.5,.5,1.2),.014);R.plus(ell((0,.03,.60),(.335,.30,.30)),0).plus(ell((0,-.05,.54),(.31,.29,.25)),.08).plus(ell((0,.07,.86),(.30,.23,.24)),.14);R.beide(lambda k:ell((k*.27,.02,.90),(.10,.10,.09)),.09);R=R.netz(1)
    K=koerper(.014,False);WR=haut_w(F);W=lambda c:{b:v for b,v in WR(c).items() if b in('pelvis','spine','chest')} or {'chest':1}
    # Gürtel mit großer Messingschnalle
    ring=[(math.sin(a)*.42,-math.cos(a)*.42,.50+.03*math.cos(a)) for a in np.linspace(math.pi,3*math.pi,30)];band(F,K,ring,.030,.012,'leder',LEDER,'pelvis',lambda c:{'pelvis':1},n=70)
    y=-.352;F.add(join(tr(prism([(-.062,-.045),(.062,-.045),(.062,.045),(-.062,.045)],.014,.010,2),(0,y-.012,.532),(4,0,0)),tr(reifen_eck(.050,.034,.010),(0,y-.022,.532),(4,0,0))),'messing','pelvis',tint=GOLD,ang=45);F.add(tr(sph(.019,1,.6,1,16,10),(0,y-.026,.532)),'licht','pelvis',tint=(1.,.42,.08))
    # Karoschurz vorn und hinten mit Falten und Fransen
    for vorn in(1,-1):
        vs=[];fs=[];nx,nz=36,16;kz=lambda i:i/nx*2-1
        for j in range(nz+1):
            t=j/nz
            for i in range(nx+1):
                u=kz(i);w=.17+.07*t;fal=(abs(((u*4.5)%1)-.5)*2-.5)*.022*(.25+.75*t);r=(.345 if vorn>0 else .315);yb=-(math.cos(u*w/r)*r)+(.0 if vorn>0 else -.0);vs.append(Vector((math.sin(u*w/r)*r*1.02,(yb-.012-fal-.05*t*(1 if vorn>0 else 1.1)-.012)*(1 if vorn>0 else -1)+(.0 if vorn>0 else .05),.505-.245*t-.035*(1-u*u)*t)))
        for j in range(nz):
            for i in range(nx): q=j*(nx+1)+i;fs.append((q,q+nx+1,q+nx+2,q+1) if vorn>0 else (q,q+1,q+nx+2,q+nx+1))
        # Leitlinie für Fransen vor dem Verdicken merken
        U=[Vector(v) for v in vs[-(nx+1):]];w_=lambda c:{'pelvis':1-.5*max(0,min(1,(.5-c.z)*3)),'thigh.L':.5*max(0,min(1,(.5-c.z)*3))*max(0,min(1,c.x*4+.5)),'thigh.R':.5*max(0,min(1,(.5-c.z)*3))*max(0,min(1,.5-c.x*4))};F.add(solid(_bm(vs,fs),.009),'karo','pelvis',tint=KARO,wf=w_,q=lambda v:Vector((v.x,v.z,0)),ang=60);F.add(join(*[tube([p,p+Vector((0,0,-.022)),p+Vector((0,0,-.045))],[.0062,.0055,.0065],n=4,res=5) for p in U]),'wolle','pelvis',tint=(.10,.24,.20),wf=w_)
    # Felltasche mit Quasten
    t=Ton((-.12,-.55,.26),(.12,-.36,.50),.005);t.plus(ell((0,-.445,.395),(.068,.032,.072)),0).minus(quader((0,-.445,.50),(.3,.3,.10)),.01);t.rau(.0026,.007,3);F.add(t.netz(1),'wolle','pelvis',tint=(.62,.55,.46));F.add(join(tr(lathe([(.0,-.018),(.066,-.018),(.071,0),(.066,.018),(0,.018)],28,1,.5),(0,-.445,.452))),'messing','pelvis',tint=GOLD,ang=45)
    F.add(join(*[tube([(x,-.476,.41),(x*1.05,-.486,.36),(x*1.1,-.482,.315)],[.006,.0105,.012],n=7,res=7) for x in(-.034,0,.034)]),'wolle','pelvis',tint=(.03,.022,.022));F.add(join(*[tr(lathe([(0,-.012),(.010,-.012),(.012,0),(.007,.012),(0,.013)],12),(x,-.478,.413)) for x in(-.034,0,.034)]),'messing','pelvis',tint=GOLD)
    # Schulterriemen der Sackpfeife, über Kreuz: einer Leder, einer Karoschärpe mit Brosche
    P,N_=band(F,R,[(.20,.36,.62),(.38,.14,.60),(.36,-.14,.62),(.16,-.32,.67),(-.08,-.32,.75),(-.25,-.18,.86),(-.29,.04,.97),(-.20,.30,1.0)],.052,.014,'karo',(.012,.105,.095),'chest',W,q=lambda v:Vector((v.x*.75+v.z*.66,v.z*.75-v.x*.66,0)),n=64);F.add(join(*[tr(sph(.0,1,1,1,4,3),(9,9,9))]) if 0 else tr(sph(.001,1,1,1,4,3),P[0]),'leder','chest',tint=LEDER)
    p,no=P[26],N_[26];M=(no).to_track_quat('Z','Y').to_matrix().to_4x4();st=lambda b,h=.028:(b.transform(Matrix.Translation(p+no*h)@M),b)[1];F.add(st(join(lathe([(.040,-.006),(.056,-.006),(.060,.002),(.054,.010),(.042,.008)],30),*[tr(sph(.0085,1,1,.8,10,6),(math.cos(a)*.050,math.sin(a)*.050,.008)) for a in np.linspace(0,math.tau,9)[:-1]])),'messing','chest',tint=GOLD,ang=45,wf=W);F.add(st(tr(sph(.036,1,1,.5,20,12),(0,0,.0))),'licht','chest',tint=(1.,.42,.08),wf=W)
    # Spielpfeife hängt an der rechten Hüfte
    c=Vector((-.335,-.16,.50));d=Vector((-.18,-.06,-1));M=d.normalized().to_track_quat('Z','Y').to_matrix().to_4x4();S_=lambda b:(b.transform(Matrix.Translation(c)@M),b)[1];F.add(S_(lathe([(0,-.03),(.016,-.03),(.018,0),(.0125,.02),(.014,.22),(.024,.27),(.034,.285),(.026,.285),(.012,.25),(0,.25)],20)),'ebenholz','pelvis',tint=EBEN,ang=42);F.add(S_(join(lathe([(.017,-.012),(.023,-.008),(.023,.008),(.017,.012)],20),lathe([(.0245,.262),(.034,.266),(.037,.278),(.034,.289),(.026,.287)],20))),'elfen','pelvis',tint=ELF)
    # Lederbinden an Unterarm, Messingringe am Fuß
    for k in(1,-1):
        A=Vector(paar((.512,-.07,.59),k));B=Vector(paar((.502,-.16,.51),k));d=(B-A).normalized();M=d.to_track_quat('Z','Y').to_matrix().to_4x4();q='L' if k>0 else 'R';F.add(join(*[(lambda b:(b.transform(Matrix.Translation(A.lerp(B,t))@M@Euler((.10*(-1)**i,.06,0)).to_matrix().to_4x4()),b)[1])(lathe([(r,-.013),(r+.008,-.011),(r+.011,0),(r+.008,.011),(r,.013)],24)) for i,(t,r) in enumerate(((.0,.083),(.23,.079),(.46,.072),(.7,.063),(.94,.055)))]),'leder','farm.'+q,tint=LEDER,ang=60)
        F.add(tr(reif_((0,0,0),.060,.012,26),paar((.408,.115,.175),k),(12,k*12,0)),'messing','shin.'+q,tint=GOLD)
    # kleine Mütze schräg zwischen den Augen
    H=lambda b:tr(b,(.012,.07,1.243),(-13,12,0),.92);t=Ton((-.2,-.2,-.05),(.2,.2,.16),.006);t.plus(ell((.012,.02,.052),(.135,.135,.042)),0).plus(ell((-.05,.04,.055),(.10,.10,.044)),.03).minus(ell((0,0,.1),(.03,.03,.022)),.05);t.drauf(lambda P:-.0032*np.cos(np.arctan2(P[...,1],P[...,0])*16)*np.clip(np.hypot(P[...,0],P[...,1])*11-.45,0,1));F.add(H(t.netz(2)),'wolle','head',tint=(.014,.085,.078));F.add(H(lathe([(.082,-.012),(.099,-.012),(.104,.006),(.101,.026),(.085,.03)],40)),'karo','head',tint=ROT,q=lambda v:Vector((math.atan2(v.x-.012,v.y-.075)*.1,v.z,0)),ang=50)
    r=random.Random(2);F.add(H(join(tr(sph(.026,1,1,1,14,10),(0,0,.098)),*[(lambda d:tube([Vector((0,0,.098))+d*.016,Vector((0,0,.098))+d*.040],[.0085,.0055],n=3,res=5))(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.3,1))).normalized()) for _ in range(60)])),'wolle','head',tint=ROT)
def reifen_eck(x,z,d): P=[(-x,0,-z),(x,0,-z),(x,0,z),(-x,0,z)];return join(*[tube([P[i],P[(i+1)%4]],d,n=3,res=8) for i in range(4)],*[sph(d,1,1,1,8,6).copy() if 0 else tr(sph(d,1,1,1,8,6),p) for p in P])
if __name__=='__main__':
    reset();F=bordun()
    if 'nur' in sys.argv:
        obs=F.bau();bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();print('tri',len(obs[0].data.polygons));schau(obs[0],'/tmp/kz/vg/bordun_n.jpg',samples=6)
    else: backe(F,36000,2048,16,OUT+'/bordun-roh.glb',vor=lambda H:schau(H,'/tmp/kz/vg/bordun_h.jpg'));schau(F.ob,'/tmp/kz/vg/bordun_l.jpg')
