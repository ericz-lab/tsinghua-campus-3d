"""Look at saved sculptures: blender -b -P blender/scview.py -- NAME[_draft] OUT.jpg [--az 0,40,90,180] [--el 6] [--look x,y,z] [--dist 4] [--lens 60] [--res 600x800] [--sun az,el] [--lod 1] [--grey] [--cam x,y,z] [--photo FILE [--crop x0,y0,x1,y1 (shares 0..1)]]
az: 0 = from the front (-y), 90 = from the figure's own left (+x), 180 back. All views (and the photo, first) go side by side into one picture. --cam overrides az/dist (world metres). Default look = middle of the box. Uses the shared GPU lock."""
import sys,os,math,argparse;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,preview,kit,sckit
from mathutils import Vector as V
t=lambda s:tuple(float(x) for x in s.split(','));a=argparse.ArgumentParser();a.add_argument('name');a.add_argument('out');a.add_argument('--az',type=t,default=(0,40,90,180));a.add_argument('--el',type=float,default=6);a.add_argument('--look',type=t);a.add_argument('--dist',type=float);a.add_argument('--lens',type=float,default=60);a.add_argument('--res',default='600x800');a.add_argument('--sun',type=t,default=(205,42));a.add_argument('--ev',type=float,default=-1.0);a.add_argument('--lod',type=int,default=1);a.add_argument('--grey',action='store_true');a.add_argument('--cam',type=t,action='append');a.add_argument('--photo');a.add_argument('--crop',type=t);a.add_argument('--spp',type=int,default=24)
X=a.parse_args([s if not(s[:1]=='-' and s[1:2].isdigit()) else ' '+s for s in sys.argv[sys.argv.index('--')+1:]]);preview.reset();o=sckit.load(X.name,X.lod);g=kit.B('ground');g.box(-300,300,-300,300,-.5,-.004,'paving','b');g.build();P=np.array([v.co for v in o.data.vertices]);lo,hi=P.min(0),P.max(0);c=np.array(X.look) if X.look else (lo+hi)/2;W,H=map(int,X.res.split('x'));d=X.dist or np.linalg.norm(hi-lo)*1.25*X.lens/36*max(1,W/H*0+1)
if X.grey:
    m=bpy.data.materials.new('clay');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.5,.5,1);o.data.materials[0]=m
preview.world(*X.sun);preview.cycles(W,H,X.spp,X.ev);T=[]
def px(f):
    im=bpy.data.images.load(f);w,h=im.size;q=np.empty(w*h*4,'f4');im.pixels.foreach_get(q);return q.reshape(h,w,4)[:,:,:3]
cams=X.cam or [tuple(c+d*np.array([math.sin(math.radians(z))*math.cos(math.radians(X.el)),-math.cos(math.radians(z))*math.cos(math.radians(X.el)),math.sin(math.radians(X.el))])) for z in X.az]
if X.photo:
    q=px(os.path.abspath(X.photo));h,w=q.shape[:2]
    if X.crop:x0,y0,x1,y1=X.crop;q=q[int((1-y1)*h):int((1-y0)*h),int(x0*w):int(x1*w)]
    h,w=q.shape[:2];w2=int(w*H/h);T.append(q[(np.arange(H)*h//H)][:,(np.arange(w2)*w//w2)])
for i,k in enumerate(cams):f=f'{os.path.abspath(X.out)}.{i}.jpg';preview.camera(k,c,X.lens);preview.render(f);T.append(px(f));os.remove(f)
Q=np.concatenate(T,1);im=bpy.data.images.new('s',Q.shape[1],Q.shape[0]);im.pixels.foreach_set(np.concatenate([Q,np.ones(Q.shape[:2]+(1,),'f4')],2).astype('f4').ravel());im.filepath_raw=os.path.abspath(X.out);im.file_format='JPEG';im.save();print('SHEET',X.out,Q.shape[1],'x',Q.shape[0],'tris',len(o.data.polygons))
