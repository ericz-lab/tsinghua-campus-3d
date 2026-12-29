"""Pictures of whole trees for the far distance in the web build. blender -b -P blender/boards.py -> web/public/tex/board_<kind>_<i>.png, web/public/boards.json"""
import sys,os,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,kit,preview,plants
OUT=kit.ROOT+'/web/public';R={}
KINDS=dict(ash=2,poplar=2,cedar=1,juniper=2,willow=1)
preview.reset();sc=bpy.context.scene;objs=[]
for k,n in KINDS.items():
    for i in range(n):o=getattr(plants,k)(i);o.location=(0,0,0);objs.append((f'{k}_{i}',o))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange')
mr.inputs[1].default_value=-1;mr.inputs[3].default_value=.45;mr.inputs[4].default_value=1.7;nt.links.new(tc.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],bg.inputs[1]);bg.inputs[0].default_value=(1,1,1,1)
preview.cycles(512,512,96,0);sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(cam);cd.type='ORTHO';cd.clip_end=300;sc.camera=cam;cam.rotation_euler=(math.pi/2,0,0)
for n,o in objs:
    for _,q in objs:q.hide_render=q is not o
    v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);H=v[:,2].max();W=2*np.abs(v[:,0]).max();S=max(H,W)*1.02
    cd.ortho_scale=S;cam.location=(0,-60,S/2-.1);sc.render.filepath=f'{OUT}/tex/board_{n}.png';bpy.ops.render.render(write_still=True);R[n]=round(float(S),2);print('BOARD',n,R[n],flush=True)
json.dump(R,open(OUT+'/boards.json','w'))
