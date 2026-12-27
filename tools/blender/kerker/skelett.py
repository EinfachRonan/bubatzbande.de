# Menschliches Knochengerüst (Knochen des Rigs) und Skelett-Teile, dazu Schädel.
from kit import *
J=dict(hip=(.1,0,.93),knee=(.115,-.015,.5),ank=(.115,.02,.09),toe=(.125,-.14,.03),sh=(.2,.01,1.43),el=(.27,.03,1.14),wr=(.31,-.02,.88),ha=(.315,-.04,.8))
def rig(F,cape=False,jaw=False,J=J):
    F.bone('root',None,(0,0,0),(0,0,.1));F.bone('pelvis','root',(0,0,.95),(0,0,1.06));F.bone('spine','pelvis',(0,0,1.06),(0,0,1.24));F.bone('chest','spine',(0,.0,1.24),(0,.01,1.46));F.bone('neck','chest',(0,.01,1.48),(0,0,1.57));F.bone('head','neck',(0,0,1.57),(0,-.01,1.8))
    if jaw: F.bone('jaw','head',(0,.01,1.625),(0,-.09,1.56))
    F.pair('uarm','chest',J['sh'],J['el']);F.pair('farm','uarm.',J['el'],J['wr']);F.pair('hand','farm.',J['wr'],J['ha'])
    F.pair('thigh','pelvis',J['hip'],J['knee']);F.pair('shin','thigh.',J['knee'],J['ank']);F.pair('foot','shin.',J['ank'],J['toe'])
    F.pair('grip','hand.',J['ha'],(J['ha'][0],-.3,J['ha'][2]))
    if cape: F.bone('cape1','chest',(0,.13,1.45),(0,.17,1.05));F.bone('cape2','cape1',(0,.17,1.05),(0,.2,.65));F.bone('cape3','cape2',(0,.2,.65),(0,.22,.2))
def skull(q=1.,teeth=True):
    """Schädel, Mitte des Hirnschädels bei (0,0,.105), Kinn unten bei etwa -.045. Rückgabe: Schädel, Kiefer, Zähne oben, Zähne unten"""
    b=[tr(sph(.078,.93,1.16,1.),(0,.012,.12)),tr(sph(.05,1.08,1.25,.85),(0,-.005,.07)),tr(sph(.05,1.1,.8,.62),(0,-.045,.118)),tr(sph(.043,1.02,.8,.95),(0,-.05,.042))]
    b+=[tube([(k*.014,-.084,.1),(k*.043,-.079,.116),(k*.07,-.052,.122)],[.0125,.0135,.012],res=8) for k in(-1,1)]          # Brauenwulst
    b+=[tube([(k*.03,-.077,.056),(k*.052,-.066,.062),(k*.069,-.038,.068),(k*.071,.0,.074)],[.013,.0135,.0095,.007],res=8) for k in(-1,1)]   # Jochbogen
    b+=[tube([(0,-.077,.112),(0,-.093,.09)],[.011,.008],res=8)]+[tube([(-.026,-.066,.022),(0,-.083,.02),(.026,-.066,.022)],.0135,res=8)]
    cut=[tr(sph(.0245,1.,1.1,.92),(k*.034,-.084,.088),(0,k*12,0)) for k in(-1,1)]+[tr(sph(.0245,.82,1.3,.8),(k*.032,-.058,.088)) for k in(-1,1)]
    cut+=[tr(prism([(-.0135,-.014),(-.003,-.017),(0,-.011),(.003,-.017),(.0135,-.014),(.0,.021)],.05),(0,-.09,.064))]+[tr(sph(.024,.7,1.5,.9),(k*.069,-.012,.092)) for k in(-1,1)]
    s=rough_(fuse(b,.0052*q,3,.62,cut),.0022,34,3)
    jw=[tube([(k*.05,.0,.06),(k*.049,-.012,.006),(k*.037,-.052,-.022),(k*.016,-.084,-.029),(0,-.088,-.029)],[(.007,.016),(.009,.019),(.011,.0145),.0145,.0145],n=16,res=8) for k in(-1,1)]
    j=rough_(fuse(jw,.0055*q,2,.6),.0018,36,5);tt=[[],[]]
    if teeth:
        for r in(0,1):
            for i in range(10):
                x=-.0325+i*.0072
                if random.random()<.12: continue
                y=-.0885+x*x*19+(.004 if r else 0);l=random.uniform(.013,.018)*(1.25 if i in(2,7) else 1);tt[r].append(tr(box(.0066,.0066,l,.0014,1,.75 if r else 1.2),(x,y,.006 if r==0 else -.011),(random.uniform(-6,6),random.uniform(-5,5),math.degrees(x*28))))
    return s,j,(join(*tt[0]) if tt[0] else None),(join(*tt[1]) if tt[1] else None)
def headbones(F,tint,z=1.6,sc=1.12,eye=(1.,.25,.05),y=-.0,q=1.,tone=None):
    s,j,a,b=skull(q);k=dict(loc=(0,y,z),sc=sc)
    dk=lambda c:(1,1,1) if (Vector((abs(c.x),c.y,c.z))-Vector((.034*sc,y-.07*sc,z+.088*sc))).length>.0265*sc else (.12,.09,.09)
    F.add(tr(s,**k),'bein','head',tint=tint,tintf=dk,ang=60);jb='jaw' if 'jaw' in F.bones else 'head';F.add(tr(j,**k),'bein',jb,tint=tint,ang=60)
    yl=(tint[0]*.95,tint[1]*.82,tint[2]*.6)
    if a: F.add(tr(a,**k),'bein','head',tint=yl)
    if b: F.add(tr(b,**k),'bein',jb,tint=yl)
    if eye:
        for m in(-1,1): F.add(tr(sph(.0068*sc,u=10,v=8),(m*.033*sc,y-.056*sc,z+.088*sc)),'licht','head',tint=eye)
def longbone(a,b,r,knob=1.7,bend=(0,0,0),res=8,two=0.):
    a,b=Vector(a),Vector(b);d=b-a;m=(a+b)/2+Vector(bend);L=[]
    for o in ([0] if not two else (-two,two)):
        s=Vector((o,o*.4,0));L.append(tube([a+s,a+d*.1+s,m+s*1.3,b-d*.1+s,b+s],[r*knob*.8,r*1.12,r*.85,r*1.1,r*knob*.75],n=11,res=res))
    q=d.normalized();
    for p,k in((a,1),(b,-1)):
        for e in(-1,1): L.append(tr(sph(r*knob*.72,u=8,v=6),p+Vector((e*r*.75,0,0))+q*k*r*.3))
    return join(*L)
def skeleton(F,tint=(.86,.78,.62),ribs=True,feet=True,hands=True,arms=True,J=J,legs=True):
    T=dict(tint=tint,ang=60);v=[]
    for i,(z,b) in enumerate([(1.0,'pelvis'),(1.05,'spine'),(1.1,'spine'),(1.15,'spine'),(1.2,'spine'),(1.25,'chest'),(1.3,'chest'),(1.35,'chest'),(1.4,'chest'),(1.45,'chest'),(1.5,'neck'),(1.54,'neck'),(1.58,'neck')]):
        y=.035+.02*math.sin((z-1)*6);k=.8 if z>1.46 else 1;w=join(tr(lathe([(0,-.017),(.026,-.017),(.021,0),(.026,.017),(0,.017)],10),(0,y,z)),tube([(0,y+.02,z),(0,y+.058,z-.018)],[.009,.005],n=3,res=6),tube([(-.045,y+.02,z),(0,y+.01,z),(.045,y+.02,z)],[.004,.009,.004],n=5,res=6));F.add(tr(w,(0,0,z*(1-k)),sc=(k,k,k)) if k!=1 else w,'bein',b,**T)
    if ribs:
        for i in range(9):
            z=1.445-i*.031;w=.085+.062*math.sin(min(1,(i+1)/6)*math.pi/2)-max(0,i-6)*.012;dp=.105+.02*min(i,4)/4;dr=.05+i*.008;fl=i>6
            def rib(z=z,w=w,dp=dp,dr=dr,fl=fl,i=i):
                p=[(.015,.05,z+.012),(w*.72,.068,z+.008),(w,.0,z-dr*.4),(w*.82,-dp*.62,z-dr*.85)]
                if not fl: p.append((.02,-dp*.93,z-dr*.78+.012))
                return tube(p,[(.0055,.007)]*2+[(.0055,.0095)]*(len(p)-3)+[(.0045,.007)],n=15 if not fl else 11,res=6)
            for s in(0,1): F.add(mirror(rib()) if s else rib(),'bein','chest',**T)
        F.add(tr(prism([(-.024,.075),(.024,.075),(.018,.03),(.021,-.04),(.012,-.085),(0,-.11),(-.012,-.085),(-.021,-.04),(-.018,.03)],.014,.004,2),(0,-.112,1.35),(-7,0,0)),'bein','chest',**T)
        F.pairadd(lambda:tube([(.02,-.105,1.44),(.09,-.085,1.462),(.185,.0,1.465)],[.009,.0075,.011],n=9,res=7),'bein','X' if 0 else 'uarm',soft=['chest'],**T) if 0 else [F.add(mirror(c) if s else c,'bein','chest',**T) for s in(0,1) for c in [tube([(.02,-.105,1.44),(.09,-.085,1.462),(.185,.0,1.465)],[.009,.0075,.011],n=9,res=7)]]
        for s in(0,1):
            c=tr(prism([(.0,.075),(.075,.09),(.088,.055),(.04,.0),(.02,-.085),(.0,-.06)],.012,.004,1),(.07,.07,1.36),(-6,0,14));F.add(mirror(c) if s else c,'bein','chest',**T)
    pel=[tube([(k*.02,.055,1.0),(k*.085,.05,1.03),(k*.128,-.005,1.015),(k*.11,-.055,.975)],[(.012,.022),(.012,.034),(.011,.03),(.012,.014)],n=12,res=8) for k in(-1,1)]+[tube([(k*.1,-.045,.965),(k*.075,-.035,.915),(k*.03,-.058,.9),(0,-.062,.905)],[.018,.021,.013,.013],n=10,res=8) for k in(-1,1)]+[tube([(0,.05,1.02),(0,.062,.95),(0,.04,.89)],[(.04,.018),(.026,.014),.006],res=8)]
    F.add(rough_(fuse(pel,.0085,2,.6),.003,30,2),'bein','pelvis',**T)
    if arms:
        F.pairadd(lambda:longbone(J['sh'],J['el'],.0165),'bein','uarm',**T);F.pairadd(lambda:longbone(Vector(J['el'])+Vector((0,0,-.012)),J['wr'],.0105,1.7,two=.013),'bein','farm',**T)
    if hands: F.pairadd(lambda:bonehand(J),'bein','hand',**T)
    if legs:
        F.pairadd(lambda:longbone(J['hip'],J['knee'],.022,1.7,(.01,-.012,0)),'bein','thigh',**T);F.pairadd(lambda:join(longbone(Vector(J['knee'])+Vector((0,0,-.02)),J['ank'],.0185,1.7,(0,-.01,0)),longbone(Vector(J['knee'])+Vector((.028,.015,-.04)),Vector(J['ank'])+Vector((.022,.01,0)),.008,1.5),tr(sph(.026,.95,.6,1.1,10,8),Vector(J['knee'])+Vector((0,-.035,.0)))),'bein','shin',**T)
    if feet: F.pairadd(lambda:bonefoot(J),'bein','foot',**T)
def bonehand(J=J):
    """Faust: Finger um einen Griff geschlossen (Griffachse = y)"""
    x,y,z=J['ha'];L=[]
    for i in range(4):
        fy=y-.036+i*.024+.004;o=.004*(1 if i in(1,2) else 0)
        L.append(tube([(x,y*.6+fy*.4,z+.062),(x+.02,fy,z+.025)],[.0085,.0085],n=4,res=6))
        L.append(tube([(x+.02,fy,z+.028),(x+.026+o,fy,z+.004),(x+.016,fy,z-.021)],[.0092,.0078,.0082],n=6,res=6));L.append(tube([(x+.016,fy,z-.022),(x-.008,fy,z-.027),(x-.019,fy,z-.012)],[.0082,.0068,.005],n=6,res=6))
    L.append(tube([(x-.012,y*.6-.02,z+.055),(x-.026,y-.035,z+.02),(x-.012,y-.05,z-.004)],[.0095,.009,.005],n=7,res=6));L.append(tr(sph(.026,1,.85,.7,8,6),(x,y+.01,z+.07)));return join(*L)
def bonefoot(J=J):
    x,y,z=J['ank'];L=[tr(sph(.032,.85,1.1,.85,10,8),(x,y+.018,z-.035)),tr(sph(.03,.95,1.1,.8,10,8),(x,y-.025,z-.018))]
    for i in range(5):
        fx=x-.03+i*.015;ln=.155-abs(i-1)*.012;L.append(tube([(x+(fx-x)*.5,y-.03,z-.03),(fx,y-.1,z-.05),(fx,y-ln,z-.072),(fx,y-ln-.022,z-.078)],[.011,.0085,.0095,.005],n=9,res=6))
    return join(*L)
