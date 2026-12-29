"""blender -b -P blender/export.py : write the web build (web/public). Materials keep their kit names; the page assigns the textures."""
import sys,os,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ['WEB']='1'
import bpy,kit,preview,scene as S
OUT=kit.ROOT+'/web/public';os.makedirs(OUT,exist_ok=True)
def dump(path,objs,draco=True):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_image_format='NONE',export_apply=True,export_yup=True,export_draco_mesh_compression_enable=draco,export_draco_mesh_compression_level=7,export_draco_position_quantization=16,export_draco_normal_quantization=10,export_draco_texcoord_quantization=14,export_vertex_color='ACTIVE',export_animations=False,export_cameras=False,export_lights=False)
    print('GLB',path,round(os.path.getsize(path)/1e6,1),'MB',flush=True)
if __name__=='__main__':
    preview.reset();S.assemble(veg=False);sc=bpy.context.scene
    objs=[o for o in bpy.data.objects if o.type=='MESH'];print('FACES',sum(len(o.data.polygons) for o in objs))
    if '--stats' in sys.argv:
        for o in sorted(objs,key=lambda o:-len(o.data.polygons))[:25]:print(o.name,len(o.data.polygons))
    # one object per building: join meshes that share a parent and are used once
    dump(OUT+'/campus.glb',[o for o in bpy.data.objects if o.type in('MESH','EMPTY')])
    import plants
    preview.reset();kit._m.clear();L=[]
    for k,n in dict(ash=3,poplar=2,cedar=2,juniper=3,willow=1).items():
        for i in range(n):
            o=plants.lod(k,i);o.name=f'{k}_{i}';o.location=(0,0,0);L.append(o)
    dump(OUT+'/trees.glb',L,draco=False)
    G=json.load(open(kit.ROOT+'/data/ground.json'));P=json.load(open(kit.ROOT+'/data/plan.json'))
    # walls people cannot walk through: footprints, the hall's stairs, the gate's piers (its three arches stay open)
    import dressing;q=lambda F,a,b,c,d:[dressing.frame(F,*v) for v in((a,c),(b,c),(b,d),(a,d))]
    AUD,GATE=(1.3,.9,3.1),(.5,-304,4);SOL=[o for b in P['buildings'] for o in b['outer'] if not any(math.dist(v,GATE[:2])<9 for v in o)]
    SOL+=[q(AUD,-8.7,8.7,-38.6,-15)]+[q(GATE,a,b,-1.3,1.3) for a,b in((-6.7,-5.2),(-3.9,-1.75),(1.75,3.9),(5.2,6.7))]
    json.dump(dict(trees=G['trees'],lawn=G['lawn'],plant=[p for p in G['plant']],solids=SOL),open(OUT+'/place.json','w'))
