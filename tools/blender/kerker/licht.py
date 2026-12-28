# Lichtkarte der Oberwelt von oben: R = Sonnenschatten, G = Himmelslicht (AO). Aufruf: python3 licht.py <welt-ordner> <natur.blend> [px]
import bpy,sys,json,math,numpy as np;from mathutils import Matrix,Vector
W,NB=sys.argv[1:3];PX=int(sys.argv[3]) if len(sys.argv)>3 else 2048;bpy.ops.wm.read_factory_settings(use_empty=True)
J=json.load(open(W+'/welt.json'));H=np.load(W+'/h.npy');G=J['g'];n=2*G+1;SONNE=Vector((.50,-.52,.69)).normalized()
with bpy.data.libraries.load(NB) as (a,b): b.objects=[o for o in a.objects]
M={o.name:o.data for o in b.objects if o}
def hoehe(x,y): x=min(max(x+G,0),n-1.001);y=min(max(y+G,0),n-1.001);i,j=int(x),int(y);f,g=x-i,y-j;return (H[j,i]*(1-f)+H[j,i+1]*f)*(1-g)+(H[j+1,i]*(1-f)+H[j+1,i+1]*f)*g
me=bpy.data.meshes.new('t');ii,jj=np.meshgrid(np.arange(n),np.arange(n));V=np.stack([ii-G,jj-G,H],2).reshape(-1,3);q=(jj[:-1,:-1]*n+ii[:-1,:-1]).ravel();me.from_pydata(V.tolist(),[],np.stack([q,q+1,q+n+1,q+n],1).tolist());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));t=bpy.data.objects.new('t',me);sc=bpy.context.scene;sc.collection.objects.link(t)
mt=bpy.data.materials.new('w');mt.use_nodes=True;bs=mt.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.8,.8,.8,1);bs.inputs['Roughness'].default_value=1;bs.inputs['Specular IOR Level'].default_value=0;me.materials.append(mt)
c=0
for k,L in J['dinge'].items():
    if k in('blumen','farn','pilze','schilf','insel') or k not in M: continue
    for p in L:
        o=bpy.data.objects.new(k,M[k]);sc.collection.objects.link(o);x,y,r,s=p[:4];z=hoehe(x,y)+(p[4] if len(p)>4 else 0);o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z')@Matrix.Scale(s,4);o.visible_camera=False;o.visible_diffuse=True;c+=1
print('Dinge',c,flush=True)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=2*G;cam.location=(0,0,120);cam.data.clip_end=300;sc.camera=cam;sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.max_bounces=0;sc.cycles.diffuse_bounces=0;sc.render.resolution_x=sc.render.resolution_y=PX;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sc.collection.objects.link(l);l.rotation_euler=SONNE.to_track_quat('Z','Y').to_euler();l.data.angle=math.radians(1.6);l.data.energy=math.pi
def rend(f):
    sc.render.filepath=f;bpy.ops.render.render(write_still=True);i=bpy.data.images.load(f);a=np.empty(PX*PX*4,np.float32);i.pixels.foreach_get(a);return a.reshape(PX,PX,4)[...,0]/.8
bg.inputs[1].default_value=0.;sc.cycles.samples=12;S=rend('/tmp/kz/s.exr');print('Sonne',flush=True)
l.hide_render=True;bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1.;sc.cycles.samples=24;A=rend('/tmp/kz/a.exr')
from scipy.ndimage import zoom
gy,gx=np.gradient(H);nl=(SONNE.z-gx*SONNE.x-gy*SONNE.y)/np.sqrt(1+gx*gx+gy*gy);nl=zoom(nl,PX/n,order=1)[:PX,:PX];S=np.clip(S/np.maximum(nl,.08),0,1);S*=np.clip(nl*6,0,1);A=np.clip(A,0,1)
from PIL import Image
Image.fromarray(np.stack([S*255,A*255,np.zeros_like(S)],2).astype(np.uint8)[::-1]).save(W+'/licht.webp',quality=82,method=6);print('fertig',S.mean(),A.mean())
