"""blender -b -P blender/in_preview.py -- in_auditorium out/in_auditorium.jpg [--view 全景,舞台 | --cam x,y,z --look x,y,z --fov 60] [--res 1100x733] [--spp 64] [--ev 0] [--night] [--nav] [--only-items seat]
Renders the room from its own views (Cycles, daylight + lamps; about 10 s each, one GPU render at a time). --nav draws the walkable map to OUT_nav.png and says what can be reached."""
import sys,os,argparse,importlib,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,preview;from mathutils import Vector as V
t=lambda s:tuple(float(x) for x in s.split(','))
a=argparse.ArgumentParser();a.add_argument('mod');a.add_argument('out');a.add_argument('--view',default='');a.add_argument('--cam',type=t,action='append',default=[]);a.add_argument('--look',type=t,action='append',default=[]);a.add_argument('--fov',type=float,default=60);a.add_argument('--res',default='1100x733');a.add_argument('--spp',type=int,default=64);a.add_argument('--ev',type=float,default=0);a.add_argument('--night',action='store_true');a.add_argument('--nav',action='store_true');a.add_argument('--item',default='')
A=a.parse_args(sys.argv[sys.argv.index('--')+1:]);preview.reset();import inkit,math
m=importlib.import_module(A.mod);w,h=map(int,A.res.split('x'))
bpy.context.scene.world=bpy.data.worlds.new('w');preview.cycles(w,h,A.spp,A.ev);sc=bpy.context.scene;sc.cycles.max_bounces=10;sc.cycles.diffuse_bounces=6;sc.cycles.sample_clamp_indirect=6
def cam(c,l,fov):
    o=preview.camera(c,l);o.data.sensor_fit='VERTICAL';o.data.angle_y=math.radians(fov);o.data.clip_start=.03;return o
if A.item:   # one piece of furniture on a grey floor
    o=m.ITEMS[A.item](1) if m.ITEMS[A.item].__code__.co_argcount else m.ITEMS[A.item]();d=max(o.dimensions);g=inkit.B('f');g.box(-9,9,-9,9,-.1,-.001,'white');g.build();preview.world();cam((d*1.3,-d*1.7,d*1.2),(0,0,o.dimensions.z*.45),40);sc.view_settings.exposure=-1;print('FACES',len(o.data.polygons),'SIZE',tuple(round(x,2) for x in o.dimensions));preview.render(A.out);sys.exit()
R=m.build();R.place(m.ITEMS);R.light(True,not A.night)
if A.night and 'in_sky' in inkit.kit._m:inkit.kit._m['in_sky'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.05
print('FACES shell',sum(len(o.data.polygons) for o in R.objs),'items',{n:(len(o.data.polygons),len(R.items[n])) for n,o in R.src.items()},flush=True)
if A.nav:
    import numpy as np;t0=time.time();G,O,ar=R.nav(.16);S=inkit.reach(G,O,R.spawn);I=np.full((*G.shape[:2],4),(30,30,34,255),'u1')
    for k in range(4):
        L=G[:,:,k];I[(L>-9000)]=(120,60,50,255)
    for i,j,k in S:z=G[j,i,k]/100;I[j,i]=(60,int(max(60,min(255,120+z*18))),int(max(40,min(255,200-z*30))),255)
    ok=[any(abs(G[j,i,k]/100-e[4])<.4 and e[0]<=O[0]+(i+.5)*O[2]<=e[1] and e[2]<=O[1]+(j+.5)*O[2]<=e[3] for i,j,k in S) for e in R.exits]
    im=bpy.data.images.new('n',I.shape[1],I.shape[0]);im.pixels.foreach_set((I/255).astype('f4').ravel());im.file_format='PNG';im.filepath_raw=os.path.abspath(A.out.replace('.jpg','_nav.png'));im.save()
    print(f'NAV reached {len(S)*O[2]**2:.0f} m2 from the spawn, highest level {max([G[j,i,k] for i,j,k in S] or [0])/100:.2f} m, lowest {min([G[j,i,k] for i,j,k in S] or [0])/100:.2f} m, exits reachable: {ok}, {time.time()-t0:.0f} s; map: up = +y, right = +x, blue floor -> green high, red-brown = blocked',flush=True)
V_=[(n,c,l,f) for n,c,l,f in R.views if not A.view or n in A.view.split(',')] if not A.cam else [(str(i),c,l,A.fov) for i,(c,l) in enumerate(zip(A.cam,A.look))]
if A.view!='none':
    for n,c,l,f in V_:cam(c,l,f);preview.render(A.out if len(V_)==1 else A.out.replace('.jpg',f'_{n}.jpg'))
