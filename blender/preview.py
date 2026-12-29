"""blender -b -P blender/preview.py -- MODULE OUT.jpg --cam x,y,z --look x,y,z [--lens 35] [--res 1100x800] [--spp 48] [--sun az,el] [--clay]
Renders one module in its own frame on a plain ground. Sun azimuth: degrees clockwise from local +y. A lock keeps one GPU render at a time.
--fast = EEVEE draft (use it for most rounds); --fn f calls MODULE.f() instead of build(); --near a,b also builds other modules around it."""
import sys,os,math,importlib,argparse,fcntl,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy;from mathutils import Vector as V
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def world(az=215,el=38,strength=.115,sun_size=.6):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];s=nt.nodes.new('ShaderNodeTexSky')
    s.sky_type='MULTIPLE_SCATTERING';s.sun_elevation=math.radians(el);s.sun_rotation=math.radians(az);s.sun_size=math.radians(sun_size);s.altitude=60;s.air_density=1.1;s.aerosol_density=1.3;s.ozone_density=1.4
    nt.links.new(s.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=strength;return w
def camera(c,l,lens=35,shift_y=0):
    cd=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(o);o.location=c;o.rotation_euler=(V(l)-V(c)).to_track_quat('-Z','Y').to_euler();cd.lens=lens;cd.shift_y=shift_y;cd.clip_end=15000;bpy.context.scene.camera=o;return o
def cycles(w,h,spp,exposure=0):
    sc=bpy.context.scene;sc.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    sc.cycles.device='GPU';sc.cycles.samples=spp;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.max_bounces=8;sc.cycles.transparent_max_bounces=16;sc.cycles.sample_clamp_indirect=8;sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=exposure
SUN=(215,38)
def eevee(spp=16):
    sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=min(spp,24)
    l=bpy.data.lights.new('sun','SUN');l.energy=4.5;l.angle=.01;o=bpy.data.objects.new('sun',l);bpy.context.collection.objects.link(o);o.rotation_euler=(math.radians(90-SUN[1]),0,math.radians(180-SUN[0]))
def render(out,q=92):
    sc=bpy.context.scene;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=q;sc.render.filepath=os.path.abspath(out)
    with open('/tmp/tsinghua_gpu.lock','w') as f:
        fcntl.flock(f,fcntl.LOCK_EX);t=time.time();bpy.ops.render.render(write_still=True);print('RENDERED',out,round(time.time()-t,1),'s',flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mod');a.add_argument('out');t=lambda s:tuple(float(x) for x in s.split(','))
    a.add_argument('--cam',type=t,action='append');a.add_argument('--look',type=t,action='append');a.add_argument('--lens',type=float,default=35);a.add_argument('--res',default='1100x800');a.add_argument('--spp',type=int,default=48);a.add_argument('--sun',type=t,default=(215,38));a.add_argument('--ev',type=float,default=-1.0);a.add_argument('--clay',action='store_true');a.add_argument('--fast',action='store_true');a.add_argument('--fn',default='build');a.add_argument('--near',default='')
    A=a.parse_args(sys.argv[sys.argv.index('--')+1:]);reset();import kit
    m=importlib.import_module(A.mod);getattr(m,A.fn)()
    for n_ in filter(None,A.near.split(',')):importlib.import_module(n_).build()
    g=kit.B('ground');g.box(-1500,1500,-1500,1500,-.5,-.005,'paving','b');g.build()
    n=sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH');print('FACES',n,flush=True)
    if A.clay:
        c=bpy.data.materials.new('clay');c.use_nodes=True;bpy.context.view_layer.material_override=c
    SUN=A.sun;world(*A.sun);w,h=map(int,A.res.split('x'));cycles(w,h,A.spp,A.ev)
    if A.fast:eevee(A.spp)
    for i,(c,l) in enumerate(zip(A.cam,A.look)):
        camera(c,l,A.lens);o=A.out if len(A.cam)==1 else A.out.replace('.jpg',f'_{i}.jpg');render(o)
