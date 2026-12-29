"""Build modules once and keep them: blender -b -P blender/bake.py -- MODULE LV  -> out/cache/MODULE_LV.blend (asset modules a_*: LV is the lod). Used by campus.sh and campus_scene.py"""
import sys,os,time
a=sys.argv[sys.argv.index('--')+1:];os.environ['LV']=a[1];LV=int(a[1])
if LV<2:os.environ['WEB']='1'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,importlib,math,kit,preview
OUT=kit.ROOT+'/out/cache';os.makedirs(OUT,exist_ok=True);t=time.time();preview.reset();bpy.context.preferences.filepaths.save_version=0;m=importlib.import_module(a[0])
if a[0].startswith('a_'):
    L=[]
    for k,f in m.ASSETS.items():
        try:o=f(LV);o.name='as_'+k;L.append(o)
        except Exception:import traceback;print('FAILED asset',k);traceback.print_exc()
    keep=set(L)
else:
    m.build();x,y,r=getattr(m,'PLACE',(0,0,0));bpy.context.view_layer.update()
    from mathutils import Matrix
    M=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(r),4,'Z');keep=set(o for o in bpy.data.objects if o.type=='MESH')
    if (x,y,r)!=(0,0,0):
        for o in keep:
            if o.parent is None:o.matrix_world=M@o.matrix_world
for o in list(bpy.data.objects):
    if o not in keep and o.type!='EMPTY':bpy.data.objects.remove(o)
n=sum(len(o.data.polygons) for o in keep);tri=sum(len(o.data.loops)-2*len(o.data.polygons) for o in keep)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{a[0]}_{LV}.blend',compress=True);print('BAKED',a[0],LV,len(keep),'objects',n,'faces',tri,'tris',round(time.time()-t,1),'s',round(os.path.getsize(f'{OUT}/{a[0]}_{LV}.blend')/1e6,1),'MB',flush=True)
