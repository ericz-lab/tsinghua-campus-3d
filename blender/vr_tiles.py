"""The four fine tiles between 二校门 and 大礼堂 as one light model for the headset page (web/vr.html).
blender -b -P blender/vr_tiles.py   ->  web/public/vr/near.glb   (Blender axes x east, y north, z up; the export turns y up)
Per material: weld, thin out by distance from the way that is ridden, drop crumbs nobody can see from there.  Small textured materials become plain vertex colour (fewer draws)."""
import bpy,json,os,sys,time
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));C=R+'/web/public/c/';OUT=R+'/web/public/vr/near.glb'
TILES=[(-1,-1),(0,-1),(-1,-2),(0,-2)]
avg=json.load(open(C+'texavg.json'));mid=json.load(open(C+'materials.json'));TEX=set(json.load(open(C+'tex.json')))
bpy.ops.wm.read_factory_settings(use_empty=True);t0=time.time()
lin=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)
KEEP={'w_brick_gate','w_brick_hall','marble','ins_xuetang'}
groups={}
for ix,iy in TILES:
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{C}n_{ix}_{iy}.glb',merge_vertices=True)
    for o in set(bpy.data.objects)-before:
        if o.type!='MESH':continue
        me=o.data;me.transform(o.matrix_world);me.transform(__import__('mathutils').Matrix.Translation(((ix+.5)*200,(iy+.5)*200,0)));o.parent=None;o.matrix_world=__import__('mathutils').Matrix.Identity(4)
        g=o.name.startswith('G_');n=me.materials[0].name.split('.')[0].replace('X_','',1);groups.setdefault((n,g),[]).append(o)
tris=lambda me:sum(len(p.vertices)-2 for p in me.polygons)
size={k:sum(tris(o.data) for o in L) for k,L in groups.items()};print('in',sum(size.values()),len(groups),round(time.time()-t0,1),flush=True)
def colour(me,c):
    a=me.color_attributes.get('Col') or me.color_attributes.new('Col','BYTE_COLOR','CORNER');n=len(a.data)
    if c is not None:a.data.foreach_set('color',np.tile(np.array([*c,1],'f4'),n))
    me.color_attributes.active_color=a
def existing(me):
    if me.color_attributes and me.color_attributes[0].name!='Col':me.color_attributes[0].name='Col'
# small textured walls and trims: plain colour, together with the vertex coloured parts
out={}
for (n,g),L in groups.items():
    b=n.split('@')[0];plain=n in('vcmatte','vcsatin','vcmetal','vc_herb');small=not g and b in TEX and size[n,g]<760 and n not in KEEP;flat=not g and b in mid and not plain and not ('glass' in b or 'water' in b)
    for o in L:
        me=o.data
        if plain:existing(me)
        elif small:colour(me,[lin(v/255)*(1.25 if '@white' in n else 1) for v in avg.get(b,[150,150,150])])
        elif flat:colour(me,mid[b][:3])
    key=('G' if g else 'B')+'_'+('vc' if plain or small or flat else 'glass' if 'glass' in b else n)
    out.setdefault(key,[]).extend(L)
def islands(me):
    n=len(me.vertices);e=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);lab=np.arange(n)
    while True:
        a=lab[e[:,0]];b=lab[e[:,1]];m=np.minimum(a,b);new=lab.copy();np.minimum.at(new,a,m);np.minimum.at(new,b,m);np.minimum.at(new,e[:,0],m);np.minimum.at(new,e[:,1],m);new=new[new]
        if (new==lab).all():return lab
        lab=new
def near(c):  # metres from the strip that is ridden (road from the gate, both sides of the great lawn, the square before the hall)
    dx=np.maximum(0,np.abs(c[:,0]-3)-62);dy=np.maximum(0,np.maximum(-352-c[:,1],c[:,1]+22));return np.hypot(dx,dy)
total=0;final=[]
for key,L in sorted(out.items()):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=key;me=o.data;me.materials.clear();me.materials.append(bpy.data.materials.new('X_'+key[2:]));
    for p in ('polygons',):me.polygons.foreach_set('material_index',np.zeros(len(me.polygons),'i4'))
    n0=tris(me)
    if key[0]=='B' and n0>400:
        nv=len(me.vertices);V=np.empty(nv*3,'f4');me.vertices.foreach_get('co',V);V=V.reshape(-1,3);lab=islands(me);u,inv=np.unique(lab,return_inverse=True);lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,inv,V);np.maximum.at(hi,inv,V);diag=np.linalg.norm(hi-lo,axis=1);d=near((lo+hi)/2)
        kill=diag<np.clip(.012+d*.0045,0,.45);zone=np.where(d<1,0,np.where(d<45,1,2))  # an outline of a hand's breadth is a pixel or two from there
        for z,ratio in ((0,.62),(1,.28),(2,.13)):
            q=o.copy();q.data=me.copy();bpy.context.collection.objects.link(q);keep=(~kill&(zone==z))[inv]
            import bmesh
            bm=bmesh.new();bm.from_mesh(q.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v,k in zip(bm.verts,keep) if not k],context='VERTS');bm.to_mesh(q.data);bm.free()
            nz=tris(q.data)
            if not nz:bpy.data.objects.remove(q);continue
            if nz>600:
                m=q.modifiers.new('d','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=q;bpy.ops.object.select_all(action='DESELECT');q.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
            if z==0:L0=q
            q['z']=z;q.name=f'{key}~{z}';final.append(q);print(key,z,nz,'->',tris(q.data),flush=True);total+=tris(q.data)
        bpy.data.objects.remove(o)
    else:final.append(o);total+=n0
for o in final:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    if o.name.startswith('B_'):bpy.ops.object.shade_auto_smooth(angle=.6) if False else bpy.ops.object.shade_smooth_by_angle(angle=.6)
bpy.ops.object.select_all(action='DESELECT')
for o in final:o.select_set(True)
print('out',total,len(final),'meshes',round(time.time()-t0,1),'s',flush=True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_image_format='NONE',export_apply=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=7,export_draco_position_quantization=16,export_draco_normal_quantization=9,export_draco_texcoord_quantization=14,export_draco_color_quantization=8)
print('MB',round(os.path.getsize(OUT)/1e6,1),round(time.time()-t0,1),'s')
