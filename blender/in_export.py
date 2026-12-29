"""blender -b -P blender/in_export.py -- in_auditorium [--lm 4096] [--spp 256] [--draft]
Bakes the light of one room (lamps and daylight apart) and writes web/public/c/in_<id>.glb, _lamp.webp, _day.webp, .json, .nav"""
import sys,os,argparse,importlib,time,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.environ['WEB']='1'
import bpy,preview,math,numpy as np;from mathutils import Vector as V,Matrix
a=argparse.ArgumentParser();a.add_argument('mod');a.add_argument('--lm',type=int,default=4096);a.add_argument('--spp',type=int,default=256);a.add_argument('--draft',action='store_true');a.add_argument('--sides',action='store_true',help='only count the faces that are the wrong way round');a.add_argument('--nav',action='store_true',help='only the walk map again');a.add_argument('--dry',action='store_true',help='write to out/in_dry instead of the page')
A=a.parse_args(sys.argv[sys.argv.index('--')+1:]);preview.reset();import inkit,kit,fcntl
import export_campus as E
if A.dry:E.OUT=kit.ROOT+'/out/in_dry';os.makedirs(E.OUT,exist_ok=True)
if A.draft:A.lm,A.spp=2048,48
t0=time.time();T=lambda s:print(f'{time.time()-t0:6.1f}s {s}',flush=True)
m=importlib.import_module(A.mod);bpy.context.scene.world=bpy.data.worlds.new('w');preview.cycles(64,64,A.spp);sc=bpy.context.scene;sc.cycles.max_bounces=10;sc.cycles.diffuse_bounces=7;sc.cycles.sample_clamp_indirect=6;sc.cycles.use_adaptive_sampling=False
R=m.build();few={n for n,L in R.items.items() if len(L)<=2};R.place(m.ITEMS);G,O,area=R.nav();S=inkit.reach(G,O,R.spawn);T(f'nav {len(S)*O[2]**2:.0f} m2')
if A.nav:G.astype('<i2').tofile(f'{E.OUT}/in_{R.id}.nav');print('NAV',R.id,[*O,G.shape[1],G.shape[0]],'exit',any(e[0]<=O[0]+(i+.5)*O[2]<=e[1] and e[2]<=O[1]+(j+.5)*O[2]<=e[3] for i,j,k in S for e in R.exits),'highest',max(int(G[j,i,k]) for i,j,k in S),flush=True);os._exit(0)
C=bpy.context
# ---- shell: everything that stands once, welded into one mesh with a second uv set for the light
one=[c for n,c in R.copies if n in few];many=[(n,c) for n,c in R.copies if n not in few]
for o in one:o.data=o.data.copy();o.name='B_'+o.name
bpy.ops.object.select_all(action='DESELECT');L=R.objs+one
for o in L:o.hide_render=False;o.select_set(True)
C.view_layer.objects.active=L[0]
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if len(L)>1:bpy.ops.object.join()
sh=C.view_layer.objects.active;sh.name='shell';me=sh.data;me.uv_layers.active_index=0
lm=me.uv_layers.new(name='LM');me.uv_layers.active=lm
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(50),margin_method='FRACTION',island_margin=2.2/A.lm,area_weight=0,correct_aspect=False,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
me.uv_layers['UVMap'].active_render=True
T(f'shell {len(me.polygons)} faces unwrapped')
# ---- light probes: little plates over each piece of furniture, and over the floor for the walking figure
def plates(P,r,name):
    v=[];f=[]
    for x,y,z in P:n=len(v);v+=[(x-r,y-r,z),(x+r,y-r,z),(x+r,y+r,z),(x-r,y+r,z)];f.append((n,n+1,n+2,n+3))
    q=bpy.data.meshes.new(name);q.from_pydata(v,[],f);q.materials.append(kit.mat('white'));q.color_attributes.new('E','FLOAT_COLOR','POINT');o=bpy.data.objects.new(name,q);C.collection.objects.link(o);o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=False;return o
hz={n:max((M_@V(c)).z for c in R.src[n].bound_box for M_ in[Matrix()]) for n in R.src};PI=[(c.matrix_world.translation.x,c.matrix_world.translation.y,c.matrix_world.translation.z+min(hz[n],2.2)*c.matrix_world.to_scale().z+.03) for n,c in many]
st=max(1,round(1.0/O[2]));PF=[(O[0]+(i+.5)*O[2],O[1]+(j+.5)*O[2],G[j,i,k]/100) for i,j,k in sorted(S) if i%st==0 and j%st==0]
pi=plates(PI,.05,'pi') if PI else None;pf=plates([(x,y,z+1.25) for x,y,z in PF],.05,'pf') if PF else None
lamps=R.light(True,False);days=R.light(False,True) if R.windows else []
em={n:kit._m[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for n in inkit.EMIT if n in kit._m};es={n:p.default_value for n,p in em.items()}
def pick(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
# The light is baked for the front of a face only.  A face that shows the room its back would come out black, so: a little plate on either side of
# each face, and where the back is lit and the front is dark, the face is turned round.
def turn():
    pts=[];ns=[];own=[]
    for q in me.polygons:
        if q.area<.003:continue
        c=q.center.copy();L=[c]
        if q.area>.25:L+=[c.lerp(me.vertices[q.vertices[k]].co,.55) for k in(0,len(q.vertices)//2)]
        for v in L:pts.append(v);ns.append(q.normal.copy());own.append(q.index)
    v=[];f=[]
    for c,n in zip(pts,ns):
        t=n.orthogonal().normalized()*.012;u=n.cross(t.normalized())*.012
        for sg in(1,-1):
            o=c+n*(.006*sg);k=len(v);v+=[o-t-u*sg,o+t-u*sg,o+t+u*sg,o-t+u*sg];f.append((k,k+1,k+2,k+3))
    q=bpy.data.meshes.new('pt');q.from_pydata(v,[],f);q.materials.append(kit.mat('white'));q.color_attributes.new('E','FLOAT_COLOR','POINT');o=bpy.data.objects.new('pt',q);C.collection.objects.link(o);o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=False
    n=len(me.polygons);cnt=np.bincount(own,minlength=n).clip(1);say=np.zeros(n)
    # all light first; where both sides are lit (a roof has the sky on it) the lamps alone, which are inside, decide
    for both in(True,False):
        if not both and not lamps:continue
        for l in lamps:l.hide_render=False
        for l in days:l.hide_render=not both
        with open('/tmp/tsinghua_gpu.lock','w') as F:
            fcntl.flock(F,fcntl.LOCK_EX);pick(o);sc.cycles.samples=64;bpy.ops.object.bake(target='VERTEX_COLORS',type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});sc.cycles.samples=A.spp
        e=np.empty(len(q.vertices)*4,'f4');q.color_attributes['E'].data.foreach_get('color',e);e=e.reshape(-1,2,4,4)[...,:3].mean((2,3));fr=np.bincount(own,e[:,0],n)/cnt;bk=np.bincount(own,e[:,1],n)/cnt;hi=np.maximum(fr,bk);lit=np.median(hi[hi>0]) if (hi>0).any() else 1
        v=np.where((bk>4*fr+1e-6)&(bk>.04*lit),1,np.where((fr>4*bk+1e-6)&(fr>.04*lit),-1,0));say=np.where(say==0,v,say)
    for l in lamps+days:l.hide_render=False
    # one smooth surface wound one way (a dome, a wall in pieces) faces one way: undecided faces, and a small minority, follow the rest
    ed={};par=list(range(n));P=[tuple(round(c*500) for c in w.co) for w in me.vertices];wt=np.array([q.area for q in me.polygons])
    def root(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for q in me.polygons:
        k=q.vertices
        for i in range(len(k)):ed.setdefault((P[k[i]],P[k[i-1]]),[]).append(q.index)
    for q in me.polygons:
        k=q.vertices
        for i in range(len(k)):
            for j in ed.get((P[k[i-1]],P[k[i]]),()):
                w=me.polygons[j]
                if w.material_index==q.material_index and w.normal.dot(q.normal)>.8:par[root(j)]=root(q.index)
    own2=np.array([root(i) for i in range(n)]);up=np.bincount(own2,wt*(say>0),n)[own2];dn=np.bincount(own2,wt*(say<0),n)[own2];was=say.copy()
    say=np.where(up>4*dn,1,np.where(dn>=4*up,np.where(dn+up>0,-1,0),np.where(say==0,np.where(up>dn,1,-1),say)));T(f'{int(((was>0)!=(say>0)).sum())} faces follow the surface they belong to')
    bad=np.nonzero(say>0)[0];tot=sum(me.polygons[int(k)].area for k in bad);bpy.data.objects.remove(o)
    from collections import Counter;T(f'{len(bad)} faces turned round, {tot:.1f} m2 '+str(Counter(me.materials[me.polygons[int(k)].material_index].name for k in bad).most_common(4)))
    if len(bad):
        import bmesh;bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bmesh.ops.reverse_faces(bm,faces=[bm.faces[int(k)] for k in bad]);bm.to_mesh(me);bm.free();me.update()
def bake(day):
    for o in lamps:o.hide_render=day
    for o in days:o.hide_render=not day
    for n,p in em.items():p.default_value=es[n] if (n=='in_sky')==day else 0
    im=bpy.data.images.new('lm',A.lm,A.lm,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color'
    for q in me.materials:
        nt=q.node_tree;n=nt.nodes.get('LMN') or nt.nodes.new('ShaderNodeTexImage');n.name='LMN';n.image=im;nt.nodes.active=n
        for z in nt.nodes:z.select=z==n
    b=dict(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,margin_type='EXTEND',use_clear=True);out=[]
    with open('/tmp/tsinghua_gpu.lock','w') as f:
        fcntl.flock(f,fcntl.LOCK_EX);pick(sh);me.uv_layers.active=me.uv_layers['LM'];bpy.ops.object.bake(target='IMAGE_TEXTURES',**b)
        for o in(pi,pf):
            if not o:out.append(np.zeros((0,3)));continue
            pick(o);sc.cycles.samples=max(A.spp,256);bpy.ops.object.bake(target='VERTEX_COLORS',type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});sc.cycles.samples=A.spp;q=np.empty(len(o.data.vertices)*4,'f4');o.data.color_attributes['E'].data.foreach_get('color',q);out.append(q.reshape(-1,4,4)[:,:,:3].mean(1))
    p=np.empty(A.lm*A.lm*4,'f4');im.pixels.foreach_get(p);bpy.data.images.remove(im);T(('day' if day else 'lamp')+' baked');return p.reshape(A.lm,A.lm,4)[:,:,:3],out
def denoise(p):
    """OpenImageDenoise through the compositor"""
    h,w,_=p.shape;im=bpy.data.images.new('dn',w,h,float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.dstack([p,np.ones((h,w),'f4')]).ravel());im.pack() if 0 else im.update()
    f=f'{kit.ROOT}/out/in_{R.id}_dn.exr';im.filepath_raw=f;im.file_format='OPEN_EXR';im.save();im2=bpy.data.images.load(f);im2.colorspace_settings.name='Non-Color'
    s=bpy.data.scenes.new('dn');nt=bpy.data.node_groups.new('dn','CompositorNodeTree');s.compositing_node_group=nt;nt.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');n=nt.nodes.new('CompositorNodeImage');n.image=im2;d=nt.nodes.new('CompositorNodeDenoise');o=nt.nodes.new('NodeGroupOutput');nt.links.new(n.outputs[0],d.inputs[0]);nt.links.new(d.outputs[0],o.inputs[0])
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.engine='BLENDER_WORKBENCH';s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.filepath=f.replace('_dn.exr','_dn2.exr');bpy.ops.render.render(write_still=True,scene=s.name)
    r=bpy.data.images.load(s.render.filepath);q=np.empty(w*h*4,'f4');r.pixels.foreach_get(q);bpy.data.scenes.remove(s)
    for z in(f,f.replace('_dn.exr','_dn2.exr')):os.remove(z)
    return np.maximum(q.reshape(h,w,4)[:,:,:3],0)
def save(p,name):
    p=denoise(p);k=float(np.percentile(p[p.max(2)>0],99.7)) if p.max()>0 else 1.;q=np.clip(p/k,0,1)**(1/2.2);f=f'{E.OUT}/in_{R.id}_{name}.webp'
    im=bpy.data.images.new('o',A.lm,A.lm);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.dstack([q,np.ones(q.shape[:2],'f4')]).astype('f4').ravel());s=sc.render.image_settings;im.file_format='WEBP';im.filepath_raw=f;im.save(quality=93);bpy.data.images.remove(im);T(f'{name} saved, 1 = {k:.3f}, {os.path.getsize(f)/1e6:.1f} MB');return k
J=dict(id=R.id,title=R.title,ev=R.ev,spawn=R.spawn,exits=R.exits,views=R.views,emit={n:[*map(float,c),float(p)] for n,(c,p) in inkit.EMIT.items() if n in kit._m},nav=[*O,G.shape[1],G.shape[0]])
turn()
if A.sides:os._exit(0)
p,l1=bake(False);J['lamp']=save(p,'lamp') if R.lamps else 0
if days:p,l2=bake(True);J['day']=save(p,'day')
else:J['day']=0;l2=[np.zeros_like(q) for q in l1]
G.astype('<i2').tofile(f'{E.OUT}/in_{R.id}.nav')
J['probe']=[[round(float(v),3) for v in(*c,*e,*d)] for c,e,d in zip(PF,l1[1],l2[1])]
# ---- furniture: one mesh each, its own soft shading in the vertex colours
J['items']={}
for o in lamps+days+[q for q in(pi,pf) if q]:o.hide_render=True
sh.hide_render=True
for _,c in many:c.hide_render=True
out=[]
for n in {q for q,_ in many}:
    o=R.src[n];o.hide_render=False;o.location=(0,0,0);q=o.data
    ao=q.color_attributes.new('AO','FLOAT_COLOR','CORNER');q.color_attributes.active_color=ao;fl=inkit.B('fl');fl.box(-4,4,-4,4,-.02,-.001,'white');fo=fl.build();C.scene.world.light_settings.distance=.7;pick(o);sc.cycles.samples=64;bpy.ops.object.bake(target='VERTEX_COLORS',type='AO');fo.hide_render=True;o.hide_render=True
    J['items'][n]=[[round(float(v),3) for v in(*c.matrix_world.translation,c.matrix_world.to_euler().z,c.matrix_world.to_scale().x,*e,*d)] for (k,c),e,d in zip(many,l1[0],l2[0]) if k==n];out.append((n,o))
T('furniture shaded')
def merged(q):
    b=q.split('@')[0];return None if b in inkit.EMIT or b.startswith('in_') else E.merged(q)
def soup(o,uv2=None,ao=None):
    d=o.data;d.calc_loop_triangles();n=len(d.loop_triangles);g=lambda c,a,k,t='f4':(lambda b:(c.foreach_get(a,b),b)[1])(np.empty(k,t));tl=g(d.loop_triangles,'loops',n*3,'i4');tv=g(d.loop_triangles,'vertices',n*3,'i4');mi=g(d.loop_triangles,'material_index',n,'i4')
    P=g(d.vertices,'co',len(d.vertices)*3).reshape(-1,3)[tv];N=g(d.corner_normals,'vector',len(d.loops)*3).reshape(-1,3)[tl];U=g(d.uv_layers['UVMap'].data,'uv',len(d.loops)*2).reshape(-1,2)[tl];U2=g(d.uv_layers['LM'].data,'uv',len(d.loops)*2).reshape(-1,2)[tl] if uv2 else None
    c=g(d.color_attributes['AO'].data,'color',len(d.loops)*4).reshape(-1,4)[:,:3][tl] if ao else np.ones((n*3,3),'f4');nm=np.array([m.name for m in d.materials]);return P,N,U,U2,np.repeat(nm[mi],3),c
def write(name,P,N,U,U2,C_,mt):
    k=[np.round(P*2000).astype('i8'),np.round(N*100).astype('i8'),np.round(C_*250).astype('i8'),np.round(U*3000).astype('i8')]+([np.round(U2*32768).astype('i8')] if U2 is not None else [])
    K=np.ascontiguousarray(np.concatenate(k,1));K=K.view([('',K.dtype)]*K.shape[1]).ravel();_,i,inv=np.unique(K,return_index=True,return_inverse=True);F=inv.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    q=bpy.data.meshes.new(name);q.from_pydata(P[i],[],F.tolist(),False)
    for un,u in(('UVMap',U),('LM',U2)):
        if u is not None:z=q.uv_layers.new(name=un);z.data.foreach_set('uv',u[i][F.ravel()].astype('f4').ravel())
    z=q.color_attributes.new('Col','FLOAT_COLOR','POINT');z.data.foreach_set('color',np.c_[C_[i],np.ones(len(i))].astype('f4').ravel());q.color_attributes.active_color=z;q.normals_split_custom_set_from_vertices(N[i]);q.materials.append(bpy.data.materials.get('X_'+mt) or bpy.data.materials.new('X_'+mt));o=bpy.data.objects.new(name,q);C.collection.objects.link(o);return o,len(F)
W=[];f=0;used=set()
for pre,o in [('S',sh)]+[('I_'+n,o) for n,o in out]:
    P,N,U,U2,M,c=soup(o,pre=='S',pre!='S');g=np.array([merged(q) or q for q in np.unique(M)]);u=np.unique(M);key=g[np.searchsorted(u,M)];used|=set(u)
    col=np.ones_like(c)
    for q in u:
        if merged(str(q)):col[M==q]=E.colour(str(q))
    col=col*c
    for z in np.unique(key):s=key==z;w,k=write(f'{pre}|{z}',P[s],N[s],U[s],U2[s] if U2 is not None else None,col[s],str(z));W.append(w);f+=k
bpy.ops.object.select_all(action='DESELECT')
for o in W:o.select_set(True)
pth=f'{E.OUT}/in_{R.id}.glb'
bpy.ops.export_scene.gltf(filepath=pth,export_format='GLB',use_selection=True,export_image_format='NONE',export_yup=True,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=7,export_draco_position_quantization=15,export_draco_normal_quantization=9,export_draco_texcoord_quantization=15,export_vertex_color='ACTIVE',export_animations=False,export_cameras=False,export_lights=False)
J['mats']={q.split('@')[0]:[*map(float,kit.PLAIN[q.split('@')[0]][0]),*map(float,kit.PLAIN[q.split('@')[0]][1:3])] for q in used if q.split('@')[0] in kit.PLAIN};J['tex']=sorted({q.split('@')[0] for q in used if os.path.exists(f"{kit.TEX}{q.split('@')[0]}_c.jpg")});J['signs']=sorted(q for q in used if q.startswith('ins_'))
json.dump(J,open(f'{E.OUT}/in_{R.id}.json','w'),ensure_ascii=False,separators=(',',':'))
T(f'EXPORTED {R.id} {f} tris {os.path.getsize(pth)/1e6:.1f} MB, items {({n:len(v) for n,v in J["items"].items()})}, textures {J["tex"]} signs {J["signs"]}')
