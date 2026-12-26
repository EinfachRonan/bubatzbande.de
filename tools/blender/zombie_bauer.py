# Zombie-Bauer für ERNTEZEIT – komplett per Code in Blender gebaut.
# Teile mit Drehpunkten passend zu makeHumanoid(): torso (Hüfte), head (Hals), armL/armR (Schulter), legL/legR (Hüfte), hat.
# Blender: Z oben, Gesicht schaut nach -Y (wird im glTF zu +Z vorne / Y oben).
import bpy, bmesh, math, random, sys
from mathutils import Vector, noise
random.seed(7)
OUT='/home/claude/blender/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1

# ---------------- Node-Helfer ----------------
def nd(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items():
        if k.startswith('_'): setattr(n,k[1:],v)
        else: n.inputs[k].default_value=v
    return n
def ln(nt,a,b): nt.links.new(a,b)
def ramp(nt,fac,stops):
    r=nd(nt,'ShaderNodeValToRGB');cr=r.color_ramp
    cr.elements[0].position=stops[0][0];cr.elements[0].color=(*stops[0][1],1)
    cr.elements[1].position=stops[-1][0];cr.elements[1].color=(*stops[-1][1],1)
    for p,c in stops[1:-1]:
        e=cr.elements.new(p);e.color=(*c,1)
    ln(nt,fac,r.inputs['Fac']);return r
def mix(nt,fac,a,b,blend='MIX'):
    m=nd(nt,'ShaderNodeMix',_data_type='RGBA',_blend_type=blend)
    if isinstance(fac,(int,float)): m.inputs['Factor'].default_value=fac
    else: ln(nt,fac,m.inputs['Factor'])
    for slot,v in ((6,a),(7,b)):
        if isinstance(v,tuple): m.inputs[slot].default_value=(*v,1)
        else: ln(nt,v,m.inputs[slot])
    return m.outputs[2]
def math_(nt,op,a,b=None,clamp=False):
    m=nd(nt,'ShaderNodeMath',_operation=op,_use_clamp=clamp)
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): m.inputs[i].default_value=v
        else: ln(nt,v,m.inputs[i])
    return m.outputs[0]
def new_mat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree
    bs=nt.nodes['Principled BSDF'];co=nd(nt,'ShaderNodeTexCoord');xyz=nd(nt,'ShaderNodeSeparateXYZ');ln(nt,co.outputs['Object'],xyz.inputs[0])
    return m,nt,bs,co.outputs['Object'],xyz
def noiseT(nt,vec,scale,detail=6,rough=.6,dist=0.):
    n=nd(nt,'ShaderNodeTexNoise',Scale=scale,Detail=detail,Roughness=rough,Distortion=dist);ln(nt,vec,n.inputs['Vector']);return n
def voro(nt,vec,scale,feat='F1'):
    v=nd(nt,'ShaderNodeTexVoronoi',Scale=scale,_feature=feat);ln(nt,vec,v.inputs['Vector']);return v
def bump(nt,bs,h,strength=.3,dist=.02):
    b=nd(nt,'ShaderNodeBump',Strength=strength,Distance=dist);ln(nt,h,b.inputs['Height']);ln(nt,b.outputs['Normal'],bs.inputs['Normal'])

# ----- Haut: blassgrau-grün, fleckig, Adern, Wunden, Blut -----
def skin_color(nt,vec,xyz,blood_mouth=False):
    n=noiseT(nt,vec,18,8)
    base=ramp(nt,n.outputs['Fac'],[(0.3,(.1,.115,.085)),(.5,(.19,.205,.15)),(.72,(.27,.27,.2))]).outputs[0]
    br=noiseT(nt,vec,4,5);base=mix(nt,math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',br.outputs['Fac'],.56),.6),base,(.13,.07,.11))
    ve=noiseT(nt,vec,9,4,.5,6.)
    vl=math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',ve.outputs['Fac'],.5)),.012)
    c=mix(nt,math_(nt,'MULTIPLY',vl,.7),base,(.18,.1,.16))
    wv=voro(nt,vec,7)
    wound=math_(nt,'LESS_THAN',wv.outputs['Distance'],.09)
    wn=noiseT(nt,vec,40,4)
    c=mix(nt,wound,c,ramp(nt,wn.outputs['Fac'],[(.35,(.08,.005,.005)),(.65,(.32,.02,.02))]).outputs[0])
    bl=noiseT(nt,vec,5,6,.7)
    blood=math_(nt,'GREATER_THAN',bl.outputs['Fac'],.64)
    c=mix(nt,math_(nt,'MULTIPLY',blood,.85),c,(.12,.008,.006))
    dirt=noiseT(nt,vec,3,4)
    c=mix(nt,math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',dirt.outputs['Fac'],.5),.6),c,(.06,.045,.025))
    return c,wound,wn

def finish(nt,bs,color,rough,hgt,bstr=.35):
    ln(nt,color,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=rough
    if hgt is not None: bump(nt,bs,hgt,bstr)

# ---------------- Geometrie-Helfer ----------------
def skin_mesh(name,verts,edges,radii,sub=2,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,edges,[]);ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    sk=ob.modifiers.new('skin','SKIN');sk.use_smooth_shade=smooth
    for v,r in zip(me.skin_vertices[0].data,radii): v.radius=r
    me.skin_vertices[0].data[0].use_root=True
    ob.modifiers.new('sub','SUBSURF').levels=sub
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target='MESH');return ob
def displace(ob,amp,scale,seed=0,fn=None):
    for v in ob.data.vertices:
        p=v.co*scale+Vector((seed,seed*1.7,seed*.3))
        d=noise.noise(p)*amp+noise.noise(p*2.7)*amp*.4
        if fn: d*=fn(v.co)
        v.co+=v.normal*d
def sel_only(ob):
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
def smooth(ob):
    sel_only(ob);bpy.ops.object.shade_smooth()
def uv(ob):
    sel_only(ob);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.02);bpy.ops.object.mode_set(mode='OBJECT')
def decimate(ob,ratio):
    m=ob.modifiers.new('dec','DECIMATE');m.ratio=ratio;sel_only(ob);bpy.ops.object.modifier_apply(modifier='dec')
def tris(ob): return sum(len(p.vertices)-2 for p in ob.data.polygons)

def join_into(target,objs):
    sel_only(target)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=target;bpy.ops.object.join();return target
def folds(ob,amp,sx=7,sz=26,zmin=-9,zmax=9,seed=0):
    for v in ob.data.vertices:
        if zmin<v.co.z<zmax:
            d=noise.noise(Vector((v.co.x*sx+seed,v.co.y*sx,v.co.z*sz)))*amp
            v.co+=v.normal*d
def plaid_nodes(nt,vec,red=(.2,.022,.018),dark=(.025,.012,.01)):
    wx=nd(nt,'ShaderNodeTexWave',Scale=9,_wave_type='BANDS',_bands_direction='X');ln(nt,vec,wx.inputs['Vector'])
    wz=nd(nt,'ShaderNodeTexWave',Scale=9,_wave_type='BANDS',_bands_direction='Z');ln(nt,vec,wz.inputs['Vector'])
    a1=math_(nt,'GREATER_THAN',wx.outputs['Fac'],.62);a2=math_(nt,'GREATER_THAN',wz.outputs['Fac'],.62)
    c=mix(nt,math_(nt,'MAXIMUM',a1,a2),red,dark);c=mix(nt,math_(nt,'MULTIPLY',a1,a2),c,(.008,.006,.005))
    g=noiseT(nt,vec,5,6);gr=ramp(nt,g.outputs['Fac'],[(.3,(.55,.5,.45)),(.7,(1,1,1))]).outputs[0]
    c=mix(nt,1.,c,gr,'MULTIPLY');fab=noiseT(nt,vec,160,2)
    c=mix(nt,math_(nt,'MULTIPLY',fab.outputs['Fac'],.3),c,(0,0,0),'MULTIPLY');return c,fab
def denim_nodes(nt,vec):
    dn=noiseT(nt,vec,90,6);c=ramp(nt,dn.outputs['Fac'],[(.3,(.03,.045,.07)),(.6,(.065,.085,.12)),(.82,(.13,.15,.18))]).outputs[0]
    w=noiseT(nt,vec,5,5);c=mix(nt,math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',w.outputs['Fac'],.6),.45),c,(.2,.21,.22))
    g=noiseT(nt,vec,3,5);c=mix(nt,math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',g.outputs['Fac'],.52),.55),c,(.07,.055,.035));return c,dn
def blood(nt,vec,c,scale=3.5,th=.6,k=.85):
    bl=noiseT(nt,vec,scale,6,.7);return mix(nt,math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',bl.outputs['Fac'],th),k),c,(.07,.004,.003))
parts={}
# ================= KOPF =================
bpy.ops.mesh.primitive_uv_sphere_add(segments=56,ring_count=40,radius=.122,location=(0,0,.17));head=bpy.context.object;head.name='head'
sel_only(head);bpy.ops.object.transform_apply(location=True)
def fall(p,c,r): d=(p-Vector(c)).length;return max(0.,1-d/r)
for v in head.data.vertices:
    x,y,z=v.co;zz=z-.17;v.co=Vector((x,y*1.1*(1.05 if y>0 else 1),.17+zz*1.2));x,y,z=v.co;zz=z-.17
    if zz<-.03: t=min(1,(-zz-.03)/.12);v.co.x*=1-.3*t
    if zz<-.05 and y<-.02: v.co.z-=.028*min(1,(-zz-.05)/.05);v.co.y-=.01          # Kiefer offen/hängend
    if abs(x)>.085 and zz>.01 and y<.03: v.co.x*=.95                              # Schläfen eingefallen
    p=Vector(v.co)
    for sx in (-1,1):
        v.co+=v.normal*(.009*fall(p,(sx*.07,-.095,.165),.035))                    # Wangenknochen
        v.co.x-=sx*.022*fall(p,(sx*.07,-.085,.115),.04)                           # hohle Wangen
        v.co.y+=.045*fall(p,(sx*.042,-.12,.198),.042)**1.4                        # tiefe Augenhöhlen
    if abs(x)<.018 and y<-.1 and .165<z<.205: v.co.y-=.016*(1-abs(x)/.018)          # Nasenrücken
    v.co.y+=.02*fall(p,(0,-.13,.148),.022)                                         # verrottete Nase
    v.co.y+=.06*fall(p,(0,-.125,.093),.05)**1.2                                    # Mundhöhle
    if y<-.09 and .214<z<.236 and abs(x)<.085: v.co.y-=.012                        # Stirnwulst
displace(head,.0045,30,3)
for sx,sc_ in ((-1,1.),(1,.7)):                                                    # Ohren, rechtes angefressen
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.028*sc_,location=(sx*.148,.015,.175));e=bpy.context.object;e.scale=(.35,.8,1.15)
    sel_only(e);bpy.ops.object.transform_apply(scale=True);join_into(head,[e])
nk=skin_mesh('neck',[(0,.02,-.04),(0,.01,.09)],[(0,1)],[(.048,.044),(.052,.048)],1);join_into(head,[nk])
smooth(head)
m,nt,bs,vec,xyz=new_mat('M_head');X,Y,Z=xyz.outputs['X'],xyz.outputs['Y'],xyz.outputs['Z']
c,w,wn=skin_color(nt,vec,xyz)
hn=noiseT(nt,vec,70,3);pn=noiseT(nt,vec,6,3)
hair=math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',Z,.205),math_(nt,'GREATER_THAN',math_(nt,'ADD',Y,math_(nt,'MULTIPLY',hn.outputs['Fac'],.1)),-.03))
hair=math_(nt,'MULTIPLY',hair,math_(nt,'GREATER_THAN',pn.outputs['Fac'],.42))   # kahle Stellen
c=mix(nt,math_(nt,'MULTIPLY',hair,math_(nt,'GREATER_THAN',hn.outputs['Fac'],.4)),c,(.02,.018,.015))
dark=math_(nt,'MULTIPLY',math_(nt,'LESS_THAN',Y,-.06),math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',Z,.198)),.03))
for sx in (-1,1):
    ed=nd(nt,'ShaderNodeVectorMath',_operation='DISTANCE');ed.inputs[1].default_value=(sx*.042,-.105,.198);ln(nt,vec,ed.inputs[0])
    c=mix(nt,math_(nt,'MULTIPLY',math_(nt,'DIVIDE',math_(nt,'SUBTRACT',.04,ed.outputs['Value']),.025,True),.8),c,(.025,.012,.016))
bn=noiseT(nt,vec,14,5)
chin=math_(nt,'MULTIPLY',math_(nt,'LESS_THAN',Z,.12),math_(nt,'GREATER_THAN',math_(nt,'ADD',bn.outputs['Fac'],math_(nt,'MULTIPLY',Z,-2.)),.36))
c=mix(nt,math_(nt,'MULTIPLY',chin,math_(nt,'LESS_THAN',Y,-.02)),c,(.09,.004,.003))
cav=math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',Y,-.1),math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',Z,.095)),.03))
c=mix(nt,math_(nt,'MULTIPLY',cav,math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',X),.05)),c,(.02,.0,.0))
finish(nt,bs,c,.6,math_(nt,'ADD',wn.outputs['Fac'],hn.outputs['Fac']),.28)
head.data.materials.append(m)
# Zähne (gelb-braun, Lücken, schief)
tm=bpy.data.materials.new('M_teeth');tm.use_nodes=True;tb=tm.node_tree.nodes['Principled BSDF'];tb.inputs['Base Color'].default_value=(.32,.26,.14,1);tb.inputs['Roughness'].default_value=.45
teeth=[]
for row,zt in ((0,.112),(1,.074)):
    for i in range(9):
        if random.random()<.25: continue
        x=-.034+i*.0085;y=-.108+x*x*4.5-(.004 if row else 0)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,zt-(.004 if row==0 else -.004)));t=bpy.context.object;t.scale=(.0072,.006,.012*random.uniform(.6,1.15))
        t.rotation_euler=(random.uniform(-.25,.25),random.uniform(-.2,.2),random.uniform(-.3,.3));t.data.materials.append(tm);teeth.append(t)
for t in teeth: sel_only(t);bpy.ops.object.transform_apply(scale=True,rotation=True)
join_into(head,teeth)
parts['head']=head
em=bpy.data.materials.new('M_eyes');em.use_nodes=True;b=em.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.2,.02,0,1)
b.inputs['Emission Color'].default_value=(1,.18,.03,1);b.inputs['Emission Strength'].default_value=2.2
eyes=[]
for sx in (-1,1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.0135,location=(sx*.042,-.097,.197));e=bpy.context.object;e.data.materials.append(em);smooth(e);eyes.append(e)
eyes=join_into(eyes[0],[eyes[1]]);eyes.name='eyes';eyes.parent=head

# ================= TORSO: gebückt, abgemagert =================
tv=[(0,0,-.02),(0,-.015,.16),(0,-.045,.31),(0,-.095,.44),(0,-.15,.52),(.185,-.13,.505),(-.19,-.135,.485),(0,-.19,.585)]
te=[(0,1),(1,2),(2,3),(3,4),(4,5),(4,6),(4,7)]
tr=[(.165,.12),(.14,.1),(.15,.105),(.175,.115),(.11,.09),(.07,.068),(.07,.068),(.045,.044)]
torso=skin_mesh('torso',tv,te,tr,2)
folds(torso,.008,7,30,.25,.62,1);folds(torso,.006,9,22,-.1,.3,4);displace(torso,.004,20,5)
# zerrissene Hemdfetzen am Saum
rags=[]
for a in ():
    r=.16;bpy.ops.mesh.primitive_plane_add(size=1,location=(math.sin(a)*r,-math.cos(a)*r*.75-.04,.27));pl=bpy.context.object;pl.scale=(.045,.13,1);pl.rotation_euler=(math.pi/2+random.uniform(-.25,.1),0,-a)
    sel_only(pl);bpy.ops.object.transform_apply(scale=True,rotation=True)
    for vv in pl.data.vertices:
        if vv.co.z<.25: vv.co.x+=random.uniform(-.012,.012);vv.co.z+=random.uniform(-.03,.01)
    so=pl.modifiers.new('s','SOLIDIFY');so.thickness=.004;bpy.ops.object.modifier_apply(modifier='s');rags.append(pl)
smooth(torso)
m,nt,bs,vec,xyz=new_mat('M_torso');X,Y,Z=xyz.outputs['X'],xyz.outputs['Y'],xyz.outputs['Z']
plaid,fab=plaid_nodes(nt,vec);denim,dn=denim_nodes(nt,vec)
low=math_(nt,'LESS_THAN',Z,.27)
bib=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',X),.11),math_(nt,'LESS_THAN',Y,-.03)),math_(nt,'LESS_THAN',Z,.42))
strap=math_(nt,'MULTIPLY',math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',math_(nt,'ABSOLUTE',X),.095)),.022),math_(nt,'GREATER_THAN',Z,.27))
isden=math_(nt,'MINIMUM',math_(nt,'ADD',math_(nt,'ADD',low,bib),strap),1.)
c=mix(nt,isden,plaid,denim)
for sx in (-1,1):
    bt=nd(nt,'ShaderNodeVectorMath',_operation='DISTANCE');bt.inputs[1].default_value=(sx*.092,-.175,.4);ln(nt,vec,bt.inputs[0])
    c=mix(nt,math_(nt,'LESS_THAN',bt.outputs['Value'],.014),c,(.3,.24,.12))
tear=noiseT(nt,vec,4,6,.7)
torn=math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',tear.outputs['Fac'],.6),math_(nt,'SUBTRACT',1.,isden))
sk,w,wn=skin_color(nt,vec,xyz)
ribw=nd(nt,'ShaderNodeTexWave',Scale=22,_wave_type='BANDS',_bands_direction='Z');ln(nt,vec,ribw.inputs['Vector'])
sk=mix(nt,math_(nt,'MULTIPLY',math_(nt,'LESS_THAN',ribw.outputs['Fac'],.25),.5),sk,(.05,.05,.035))     # Rippen-Schatten
c=mix(nt,torn,c,sk)
c=blood(nt,vec,c,3.5,.58)
finish(nt,bs,c,.85,math_(nt,'ADD',math_(nt,'ADD',fab.outputs['Fac'],math_(nt,'MULTIPLY',dn.outputs['Fac'],.6)),math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',ribw.outputs['Fac'],torn),1.5)),.3)
torso.data.materials.append(m)
rm,rnt,rbs,rvec,rxyz=new_mat('M_rags');rc,rf=plaid_nodes(rnt,rvec);rc=blood(rnt,rvec,rc,4,.62);finish(rnt,rbs,rc,.9,rf.outputs['Fac'],.3)
for r in rags: r.data.materials.append(rm)
(join_into(torso,rags) if rags else None);parts['torso']=torso

# ================= ARME: Oberarm (Ursprung Schulter) + Unterarm (Ursprung Ellbogen) =================
EL=(0,-.01,-.34)   # Ellbogen relativ zur Schulter
def arm_parts(name,sx):
    up=skin_mesh(name+'_up',[(0,0,.0),(0,0,-.17),(0,-.006,-.31)],[(0,1),(1,2)],[(.064,.062),(.054,.052),(.045,.043)],2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.042,location=(0,-.008,-.335));kn=bpy.context.object   # Ellbogen-Gelenk
    join_into(up,[kn]);displace(up,.003,30,11 if sx<0 else 17);smooth(up)
    sl=skin_mesh(name+'_sl',[(0,0,.02),(0,0,-.15),(0,-.008,-.29)],[(0,1),(1,2)],[(.08,.077),(.072,.07),(.064,.062)],2)
    for vv in sl.data.vertices:
        if vv.co.z<-.23: vv.co.z+=noise.noise(Vector((vv.co.x*60,vv.co.y*60,3)))*.035
    folds(sl,.006,9,30,-.4,.1,7 if sx<0 else 9);smooth(sl)
    m,nt,bs,vec,xyz=new_mat('M_'+name+'_up');sk,w,wn=skin_color(nt,vec,xyz);sk=blood(nt,vec,sk,4,.6);finish(nt,bs,sk,.65,wn.outputs['Fac'],.25);up.data.materials.append(m)
    m2,nt2,bs2,vec2,xyz2=new_mat('M_'+name+'_sl');pc,pf=plaid_nodes(nt2,vec2);pc=blood(nt2,vec2,pc,4,.6);finish(nt2,bs2,pc,.9,pf.outputs['Fac'],.3);sl.data.materials.append(m2)
    up=join_into(up,[sl])
    # Unterarm + Hand (lokal, Ursprung = Ellbogen)
    v=[(0,0,.015),(0,-.004,-.12),(0,.0,-.3),(0,-.01,-.39)]
    e=[(0,1),(1,2),(2,3)]
    r=[(.042,.04),(.04,.036),(.028,.022),(.038,.016)]
    base=len(v)
    for k,fx in enumerate((-.027,-.009,.009,.027)):
        L=random.uniform(.9,1.1);v+=[(fx*sx,-.012,-.435),(fx*sx,-.03,-.48*L),(fx*sx,-.045,-.515*L)];e+=[(3,base+k*3),(base+k*3,base+k*3+1),(base+k*3+1,base+k*3+2)];r+=[(.0105,.0095),(.0085,.008),(.0055,.005)]
    v+=[(.038*sx,-.025,-.37),(.05*sx,-.05,-.42)];e+=[(2,len(v)-2),(len(v)-2,len(v)-1)];r+=[(.012,.011),(.009,.008)]
    lo=skin_mesh(name+'_low',v,e,r,2);displace(lo,.0028,32,13 if sx<0 else 19);smooth(lo)
    m3,nt3,bs3,vec3,xyz3=new_mat('M_'+name+'_low');Z=xyz3.outputs['Z']
    sk,w,wn=skin_color(nt3,vec3,xyz3)
    c=mix(nt3,math_(nt3,'LESS_THAN',Z,-.49),sk,(.03,.025,.015))
    c=mix(nt3,math_(nt3,'MULTIPLY',math_(nt3,'LESS_THAN',Z,-.32),.55),c,(.08,.006,.004))
    c=blood(nt3,vec3,c,4,.58);finish(nt3,bs3,c,.65,wn.outputs['Fac'],.25);lo.data.materials.append(m3)
    return up,lo
for nm,sx in (('armL',-1),('armR',1)):
    u,l=arm_parts(nm,sx);parts[nm+'_up']=u;parts[nm+'_low']=l

# ================= BEINE: Oberschenkel (Ursprung Hüfte) + Unterschenkel mit Stiefel (Ursprung Knie) =================
KN=(0,-.02,-.45)
def leg_parts(name,sx):
    up=skin_mesh(name+'_up',[(0,0,.03),(0,-.012,-.2),(0,-.02,-.42)],[(0,1),(1,2)],[(.1,.1),(.088,.088),(.072,.074)],2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=12,radius=.063,location=(0,-.02,-.45));kn=bpy.context.object;kn.scale=(1,1.,.95)   # Knie
    join_into(up,[kn]);folds(up,.008,8,28,-.5,.05,3 if sx<0 else 8);smooth(up)
    m,nt,bs,vec,xyz=new_mat('M_'+name+'_up');Z=xyz.outputs['Z']
    c,dn=denim_nodes(nt,vec)
    kn_=noiseT(nt,vec,7,5);tear=math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',kn_.outputs['Fac'],.6),math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',math_(nt,'ADD',Z,.44)),.09))
    sk,w,wn=skin_color(nt,vec,xyz);c=mix(nt,tear,c,sk);c=blood(nt,vec,c,3.5,.62);finish(nt,bs,c,.85,dn.outputs['Fac'],.3);up.data.materials.append(m)
    # Unterschenkel (lokal, Ursprung = Knie)
    lo=skin_mesh(name+'_low',[(0,0,.02),(0,.012,-.13),(0,.008,-.3),(0,0,-.36)],[(0,1),(1,2),(2,3)],[(.07,.07),(.074,.072),(.062,.06),(.064,.062)],2)
    folds(lo,.008,8,28,-.4,.05,5 if sx<0 else 9);smooth(lo)
    bo=skin_mesh(name+'_boot',[(0,0,-.3),(0,.01,-.41),(0,-.08,-.445),(0,-.15,-.447)],[(0,1),(1,2),(2,3)],[(.07,.068),(.076,.071),(.064,.044),(.054,.04)],2)
    for vv in bo.data.vertices:
        if vv.co.z<-.453: vv.co.z=-.453+(vv.co.z+.453)*.15
    displace(bo,.003,30,31);smooth(bo)
    m2,nt2,bs2,vec2,xyz2=new_mat('M_'+name+'_low');Z2=xyz2.outputs['Z']
    c2,dn2=denim_nodes(nt2,vec2);sk2,w2,wn2=skin_color(nt2,vec2,xyz2)
    mud=noiseT(nt2,vec2,3,5);c2=mix(nt2,math_(nt2,'MULTIPLY',math_(nt2,'LESS_THAN',math_(nt2,'ADD',Z2,math_(nt2,'MULTIPLY',mud.outputs['Fac'],.3)),-.06),.8),c2,(.06,.045,.025))
    c2=blood(nt2,vec2,c2,3.5,.62);finish(nt2,bs2,c2,.85,dn2.outputs['Fac'],.3);lo.data.materials.append(m2)
    m3,nt3,bs3,vec3,xyz3=new_mat('M_'+name+'_boot');l3=noiseT(nt3,vec3,50,5)
    lc=ramp(nt3,l3.outputs['Fac'],[(.35,(.03,.018,.01)),(.65,(.08,.05,.028))]).outputs[0]
    lc=mix(nt3,math_(nt3,'MULTIPLY',math_(nt3,'LESS_THAN',xyz3.outputs['Z'],-.4),.75),lc,(.07,.055,.03))
    finish(nt3,bs3,lc,.75,l3.outputs['Fac'],.3);bo.data.materials.append(m3)
    return up,join_into(lo,[bo])
for nm,sx in (('legL',-1),('legR',1)):
    u,l=leg_parts(nm,sx);parts[nm+'_up']=u;parts[nm+'_low']=l

# ================= STROHHUT (zerfleddert) =================
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.27,depth=.01,location=(0,0,.258));brim=bpy.context.object
for v in brim.data.vertices:
    r=math.hypot(v.co.x,v.co.y);a=math.atan2(v.co.y,v.co.x)
    if r>.2: v.co.z+=-.012*((r-.2)/.07)**2+noise.noise(Vector((v.co.x*18,v.co.y*18,0)))*.014
    if r>.25 and noise.noise(Vector((a*3,0,1)))>.25: v.co.x*=.9;v.co.y*=.9          # ausgefranster Rand
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.168,depth=.14,location=(0,0,.316));crown=bpy.context.object
for v in crown.data.vertices:
    if v.co.z>.38: v.co.x*=.9;v.co.y*=.88;v.co.z-=.018*(1-math.hypot(v.co.x,v.co.y)/.11)
sub=brim.modifiers.new('s','SUBSURF');sub.levels=1;sel_only(brim);bpy.ops.object.modifier_apply(modifier='s');hat=join_into(brim,[crown]);hat.name='hat';hat.rotation_euler=(math.radians(-3),math.radians(3),0)
sel_only(hat);bpy.ops.object.transform_apply(rotation=True);smooth(hat)
m,nt,bs,vec,xyz=new_mat('M_hat')
wv=nd(nt,'ShaderNodeTexWave',Scale=60,_wave_type='RINGS',Distortion=2.);ln(nt,vec,wv.inputs['Vector'])
c=ramp(nt,wv.outputs['Fac'],[(.2,(.2,.14,.05)),(.8,(.4,.31,.14))]).outputs[0]
dn=noiseT(nt,vec,5,4);c=mix(nt,math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',dn.outputs['Fac'],.5),.7),c,(.08,.055,.03))
band=math_(nt,'LESS_THAN',math_(nt,'ABSOLUTE',math_(nt,'SUBTRACT',xyz.outputs['Z'],.275)),.015);c=mix(nt,band,c,(.06,.015,.01))
finish(nt,bs,c,.95,wv.outputs['Fac'],.4);hat.data.materials.append(m);parts['hat']=hat

# ================= Backen =================
SIZE={'head':1024,'torso':1024,'hat':512}
for name,ob in parts.items():
    decimate(ob,{'head':.45,'torso':.5,'hat':1.,'armL_low':.25,'armR_low':.25,'armL_up':.4,'armR_up':.4}.get(name,.42));uv(ob)
print('Dreiecke:',{n:tris(o) for n,o in parts.items()},'gesamt',sum(tris(o) for o in parts.values()))
sc.cycles.samples=4;sc.render.bake.margin=6
for name,ob in parts.items():
    s=SIZE.get(name,512)
    for kind in ('COL','NRM'):
        img=bpy.data.images.new(f'{name}_{kind}',s,s,alpha=False)
        if kind=='NRM': img.colorspace_settings.name='Non-Color'
        tns=[]
        for m in ob.data.materials:
            tn=m.node_tree.nodes.new('ShaderNodeTexImage');tn.image=img;m.node_tree.nodes.active=tn;tns.append((m,tn))
        sel_only(ob)
        if kind=='COL': bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'})
        else: bpy.ops.object.bake(type='NORMAL')
        img.filepath_raw=f'{OUT}tex/{name}_{kind}.png';img.file_format='PNG';img.save()
        for m,tn in tns: m.node_tree.nodes.remove(tn)
    gm=bpy.data.materials.new('Z_'+name);gm.use_nodes=True;g=gm.node_tree;b=g.nodes['Principled BSDF']
    ci=g.nodes.new('ShaderNodeTexImage');ci.image=bpy.data.images[f'{name}_COL'];g.links.new(ci.outputs['Color'],b.inputs['Base Color'])
    ni=g.nodes.new('ShaderNodeTexImage');ni.image=bpy.data.images[f'{name}_NRM'];nm=g.nodes.new('ShaderNodeNormalMap');g.links.new(ni.outputs['Color'],nm.inputs['Color']);g.links.new(nm.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.8
    ob.data.materials.clear();ob.data.materials.append(gm)
bpy.ops.object.select_all(action='DESELECT')
for ob in list(parts.values())+[eyes]: ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'zombie.glb',export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=82)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'zombie.blend')
print('fertig')
