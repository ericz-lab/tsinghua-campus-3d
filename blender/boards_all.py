"""Billboards of every tree asset. blender -b -P blender/boards_all.py [-- sp|au|wi] -> web/public/tex/board_<name>[_season].png (+ web/public/c/boards.json for the summer run)"""
import sys,os,math,json,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,kit,preview
SE=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '';OUT=kit.ROOT+'/web/public';R={};preview.reset();sc=bpy.context.scene;objs=[]
ONLY=os.environ.get('B_ONLY','').split(',') if os.environ.get('B_ONLY') else None;LOD=os.environ.get('B_LOD') or ('1' if SE else '2')   # summer: the stills trees (every leaf a mesh); the other seasons: the near trees of the page, whose leaf cards take the seasonal atlases
for f in sorted(glob.glob(kit.ROOT+f'/out/cache/a_trees_*_{LOD}.blend')):
    with bpy.data.libraries.load(f) as (a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o and o.type=='MESH':bpy.context.collection.objects.link(o);o.location=(0,0,0);objs.append((o.name.split('.')[0][3:],o))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange')
mr.inputs[1].default_value=-1;mr.inputs[3].default_value=.45;mr.inputs[4].default_value=1.7;nt.links.new(tc.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],bg.inputs[1]);bg.inputs[0].default_value=(1,1,1,1)
preview.cycles(512,512,32 if SE else 64,0);sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.cycles.transparent_max_bounces=128;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
TEXS=kit.ROOT+'/tex/season/'
changed=set()
if SE:                                                     # swap the leaf atlases for the ones of the season; evergreens keep their summer board
    for i in bpy.data.images:
        q=os.path.basename(i.filepath or i.name).split('.png')[0];f=f'{TEXS}{q}_{SE}.png'
        if q.startswith('leaf_') and os.path.exists(f):
            if i.packed_file:i.unpack(method='REMOVE')
            i.filepath=f;i.reload();changed.add(i)
def uses(o):return any(n.type=='TEX_IMAGE' and n.image in changed for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes)
SF='_'+SE if SE else '';SZ=json.load(open(OUT+'/c/boards.json')) if SE else {};DST=os.environ.get('B_OUT') or OUT+'/tex'
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(cam);cd.type='ORTHO';cd.clip_end=300;sc.camera=cam;cam.rotation_euler=(math.pi/2,0,0)
for n,o in objs:
    if (SE and not(uses(o) and n in SZ)) or (ONLY and n not in ONLY):continue
    for _,q in objs:q.hide_render=q is not o
    v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);H=v[:,2].max();W=2*np.abs(v[:,0]).max();S=SZ.get(n) or max(H,W)*1.02   # same frame as the summer board
    cd.ortho_scale=S;cam.location=(0,-60,S/2-.1);sc.render.filepath=f'{DST}/board_{n}{SF}.png';bpy.ops.render.render(write_still=True);R[n]=round(float(S),2)
SE or json.dump(R,open(OUT+'/c/boards.json','w'));print('BOARDS',len(R),flush=True)
