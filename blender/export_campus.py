"""Web build of the whole campus from out/cache (LV 1 near, -1 far, assets lod 1 and 0).
blender -b -P blender/export_campus.py -- PART   PART = near:<i>/<n> | far | trees | props   -> web/public/c/
near: one glb per 130 m tile, one mesh per material (names kept, the page makes the materials). far: one glb, one vertex-coloured mesh per tile. trees/props: glb with one object per asset."""
import sys,os,math,json,glob,time,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ['WEB']='1'
import bpy,numpy as np,kit,preview
from mathutils import Matrix
OUT=kit.ROOT+'/web/public/c';os.makedirs(OUT,exist_ok=True);CA=kit.ROOT+'/out/cache/';T=200.   # = the ground modules' own tile size, so ground objects are never cut
OWN=['auditorium','gate','xuetang','science','teach','library'];t0=time.time()
def mods():return OWN+sorted(os.path.basename(f)[:-3] for f in glob.glob(kit.ROOT+'/blender/z_*.py') if 'test' not in f)
def dump(path,objs,draco=True):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_image_format='NONE',export_apply=True,export_yup=True,export_draco_mesh_compression_enable=draco,export_draco_mesh_compression_level=7,export_draco_position_quantization=15,export_draco_normal_quantization=9,export_draco_texcoord_quantization=13,export_vertex_color='ACTIVE',export_animations=False,export_cameras=False,export_lights=False,export_extras=False)
    return os.path.getsize(path)/1e6
def load(mod,lv):
    f=f'{CA}{mod}_{lv}.blend'
    if not os.path.exists(f):print('NO CACHE',mod,lv);return []
    with bpy.data.libraries.load(f) as (a,b):b.objects=list(a.objects)
    r=[o for o in b.objects if o]
    for o in r:bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update();return [o for o in r if o.type=='MESH']
def arrays(o):
    """world-space triangle soup of one object: P (n,3,3), N, UV, material names, C"""
    me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles)
    if not n:return None
    g=lambda c,a,k,d='f4':(lambda b:(c.foreach_get(a,b),b)[1])(np.empty(k,d))
    v=g(me.vertices,'co',len(me.vertices)*3).reshape(-1,3);tv=g(me.loop_triangles,'vertices',n*3,'i4');tl=g(me.loop_triangles,'loops',n*3,'i4');mi=g(me.loop_triangles,'material_index',n,'i4')
    N=g(me.corner_normals,'vector',len(me.loops)*3).reshape(-1,3)[tl];M=np.array(o.matrix_world);P=v[tv]@M[:3,:3].T+M[:3,3];N=N@np.linalg.inv(M[:3,:3]);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    U=g(me.uv_layers.active.data,'uv',len(me.loops)*2).reshape(-1,2)[tl] if me.uv_layers.active else np.zeros((n*3,2),'f4')
    a=me.color_attributes.get('Col');C=None
    if a:
        q=g(a.data,'color',len(a.data)*4).reshape(-1,4)[:,:3];C=q[tv] if a.domain=='POINT' else q[tl]
    names=[(m.name.rsplit('.',1)[0] if m and m.name[-4:-3]=='.' else m.name) if m else 'conc' for m in me.materials] or ['conc']
    return P.reshape(n,3,3),N.reshape(n,3,3),U.reshape(n,3,2),np.array(names)[np.minimum(mi,len(names)-1)],None if C is None else C.reshape(n,3,3)
def mesh(name,P,N,U,mat,C=None):
    """weld a soup into an indexed mesh with custom normals"""
    P,N=P.reshape(-1,3),N.reshape(-1,3);k=[np.round(P*2000).astype('i8'),np.round(N*60).astype('i8')]
    if U is not None:U=U.reshape(-1,2);k.append(np.round(U*3000).astype('i8'))
    if C is not None:C=C.reshape(-1,3);k.append(np.round(C*200).astype('i8'))
    K=np.concatenate(k,1);K=np.ascontiguousarray(K).view([('',K.dtype)]*K.shape[1]).ravel();_,i,inv=np.unique(K,return_index=True,return_inverse=True);F=inv.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    me=bpy.data.meshes.new(name);me.from_pydata(P[i],[],F.tolist(),False)
    if U is not None:
        l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',U[i][F.ravel()].astype('f4').ravel())
    if C is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C[i],np.ones(len(i))].astype('f4').ravel());me.color_attributes.active_color=a
    me.normals_split_custom_set_from_vertices(N[i]);m=bpy.data.materials.get('X_'+mat) or bpy.data.materials.new('X_'+mat);me.materials.append(m);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o,len(F)
_avg={}
def colour(n):
    """one linear colour for a material name (texture average or plain colour)"""
    b=n.split('@')[0]
    if b not in _avg:
        if b in kit.PLAIN:c=np.array(kit.PLAIN[b][0],float)
        elif re.search(r'_([0-9a-f]{6})_\d+m?$',b):   # names that carry their own colour
            h=re.search(r'_([0-9a-f]{6})_\d+m?$',b)[1];c=((np.array([int(h[i:i+2],16) for i in(0,2,4)])/255+.055)/1.055)**2.4
        else:
            f=next((p for p in(f'{kit.TEX}{b}_c.jpg',f"{kit.TEX}leaf_{b.replace('card_','')}.png") if os.path.exists(p)),None);c=np.array((.3,.3,.3))
            if f:
                im=bpy.data.images.load(f,check_existing=True);w=np.empty(len(im.pixels),'f4');im.pixels.foreach_get(w);w=w.reshape(-1,4);w=w[w[:,3]>.5] if (w[:,3]<.5).any() else w;c=(w[::7,:3]**2.2).mean(0)
            else:print('no colour for',b)
        _avg[b]=c
    return _avg[b]
def plains():
    """modules register their own colours in kit.PLAIN when imported"""
    import importlib
    for f in [q for q in glob.glob(kit.ROOT+'/blender/[abz]_*.py') if not q.endswith('_tex.py')]+[f'{kit.ROOT}/blender/{q}.py' for q in OWN+['props','plants','scene','context']]:
        m=os.path.basename(f)[:-3]
        try:importlib.import_module(m)
        except Exception as e:print('import',m,e)
    kit.PLAIN.setdefault('bs_urn',((.60,.60,.57),.6,0));kit.PLAIN.setdefault('s_railgreen',((.02,.07,.045),.5,0))
    import re as _r
    for f in glob.glob(kit.ROOT+'/blender/z_gongzi.py'):
        for n,a,b,c,r,m in _r.findall(r"PLAIN\['(gz_\w+)'\]=\(\(([\d.]+),([\d.]+),([\d.]+)\),([\d.]+),([\d.]+)\)",open(f).read()):kit.PLAIN.setdefault(n,((float(a),float(b),float(c)),float(r),float(m)))
    json.dump({k:[*[round(float(c),4) for c in v[0]],v[1],v[2]] for k,v in kit.PLAIN.items()},open(OUT+'/materials.json','w'));json.dump(kit.SIZE,open(OUT+'/sizes.json','w'))
def shaded(o,minarea=0.):
    a=arrays(o)
    if a is None:return None
    P,N,U,M,C=a;c=np.zeros((len(M),3,3),'f4')
    for m in np.unique(M):c[M==m]=colour(str(m))
    if C is not None:c=np.where((M=='x')[:,None,None],c,c*np.where(np.isin(M,[m for m in np.unique(M) if m.startswith(('leaf','card','plant','sc_vc'))])[:,None,None],C,1))
    if minarea:
        A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;k=A>minarea;P,N,c=P[k],N[k],c[k]
    return P,N,c
def merged(q):
    """plain colours go into one vertex-coloured mesh per tile: matte, satin, metal; None = keep the material"""
    b=q.split('@')[0]
    if b in('glass','water','globe') or 'glass' in b or 'water' in b or 'glaz' in b or b.startswith(('card_','leaf_','ins_')) or os.path.exists(f'{kit.TEX}{b}_c.jpg'):return None
    if re.match(r'(lk|sn|z)_ivy',b):return 'vc_ivy'                                        # these two follow the seasons on the page (web/season.ts)
    if re.match(r'sh_pad|zfit_gr|zfit_roseg|sw_grass',b):return 'vc_herb'
    p=kit.PLAIN.get(b);return 'vcmetal' if p and p[2]>.5 else 'vcsatin' if p and p[1]<.42 else 'vcmatte'
def tile(o,P,table={}):
    """whole objects go to one tile, the same one at every level: ground by its name, the rest by a table made from the near level"""
    n=o.name.rsplit('.',1)[0] if o.name[-4:-3]=='.' else o.name;g=re.match(r'(?:ground|kerb|water)_(-?\d+)_(-?\d+)$',n)
    if g:return int(g[1]),int(g[2])
    if n in table:return table[n]
    v=P.reshape(-1,3);c=(v.min(0)+v.max(0))/2;return tuple(np.floor(c[:2]/T).astype(int).tolist())
def near(part):
    plains();i,n=map(int,part.split('/'));D={};idx={};own={}
    for m in mods():
        for o in load(m,1):
            a=arrays(o)
            if a is None:continue
            P,N,U,M,C=a
            flat=o.name.startswith(('ground','farland','water','kerb'));t=tile(o,P)
            if o.name.startswith('farland'):continue
            if not flat:own[o.name]=t
            if (t[0]*7+t[1]*3)%n==i:
                s=np.ones(len(M),bool)
                for q in np.unique(M[s]):
                    z=s&(M==q);q=str(q);g=merged(q);D.setdefault(tuple(t),{}).setdefault((g or q,flat),[]).append((P[z],N[z],U[z],None if g is None else np.broadcast_to(colour(q)*(1 if C is None or not q.startswith(('leaf','plant')) else 1),(int(z.sum()),3,3)).astype('f4')))
        for o in list(bpy.data.objects):bpy.data.objects.remove(o)
        bpy.data.orphans_purge(do_recursive=True)
    for t,g in D.items():
        L=[];f=0;ox,oy=(t[0]+.5)*T,(t[1]+.5)*T
        for (q,flat),v in g.items():
            P,N,U=(np.concatenate([a[j] for a in v]) for j in range(3));P=P-np.array([ox,oy,0]);vc=q.startswith('vc');U=None if vc else U-np.floor(U.reshape(-1,2).min(0));o,k=mesh(('G_' if flat else 'B_')+q,P,N,U,q,np.concatenate([a[3] for a in v]) if vc else None);f+=k;L.append(o)
        mb=dump(f'{OUT}/n_{t[0]}_{t[1]}.glb',L);q=np.concatenate([a[0].reshape(-1,3) for v in g.values() for a in v]);idx[f'{t[0]}_{t[1]}']=[f,round(mb,2),*np.round(q.min(0)[:2],1).tolist(),*np.round(q.max(0)[:2],1).tolist()]
        for o in L:bpy.data.objects.remove(o)
        bpy.data.orphans_purge(do_recursive=True)
    json.dump(idx,open(f'{OUT}/near_{i}.json','w'));json.dump(own,open(kit.ROOT+f'/out/own_{i}.json','w'));print('NEAR',part,len(idx),'tiles',sum(v[0] for v in idx.values()),'tris',round(sum(v[1] for v in idx.values()),1),'MB',round(time.time()-t0,1),'s',flush=True)
def far():
    plains();D={};own=json.load(open(kit.ROOT+'/out/own_0.json'));own={k:tuple(v) for k,v in own.items()}
    for m in mods():
        for o in load(m,1 if m in OWN else -1):
            a=shaded(o,.05 if m in OWN else 0.)
            if a is None:continue
            P,N,C=a;g=o.name.startswith(('ground','farland','water','kerb'))
            if o.name.startswith('kerb'):continue
            if o.name.startswith('farland'):D.setdefault('land',[]).append((P,N,C));continue
            t=tile(o,P,own);D.setdefault(f'{t[0]}_{t[1]}',[]).append((P,N,C))
        for o in list(bpy.data.objects):bpy.data.objects.remove(o)
        bpy.data.orphans_purge(do_recursive=True)
    L=[];f=0
    for t,v in D.items():
        P,N,C=(np.concatenate([a[j] for a in v]) for j in range(3));o,k=mesh('F_'+t,P,N,None,'vcol',C);f+=k;L.append(o)
    print('FAR',len(L),'tiles',f,'tris',round(dump(OUT+'/far.glb',L),1),'MB',round(time.time()-t0,1),'s',flush=True)
def assets(trees):
    plains();L=[];S={};bpy.ops.object.select_all(action='DESELECT')
    for f in sorted(glob.glob(kit.ROOT+'/blender/a_*.py')):
        m=os.path.basename(f)[:-3]
        if m.startswith('a_trees')!=trees or m=='a_groundtex':continue
        for lv in((1,) if trees else (1,0)):
            for o in load(m,lv):
                n=o.name.split('.')[0][3:]
                if trees:
                    for q in o.data.materials:
                        pass
                    o.name=n;o.location=(0,0,0);L.append(o);S[n]=len(o.data.loops)-2*len(o.data.polygons);continue
                a=shaded(o)
                if a is None:continue
                q,k=mesh(f'{n}@{lv}',a[0],a[1],None,'vcol',a[2]);S[f'{n}@{lv}']=k;L.append(q);bpy.data.objects.remove(o)
    p=OUT+('/trees.glb' if trees else '/props.glb');print('ASSETS',len(L),round(dump(p,L,draco=not trees),1),'MB',round(time.time()-t0,1),'s');print({k:v for k,v in sorted(S.items(),key=lambda q:-q[1])[:12]},flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1];preview.reset()
    near(a[5:]) if a.startswith('near') else far() if a=='far' else assets(a=='trees')
