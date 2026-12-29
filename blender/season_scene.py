"""The other three seasons of the rendered stills, used by campus_scene.py --season sp|au|wi (summer = the scene as modelled, this file is then not touched).
Season.sun/look      real solar position at 40 N 116.32 E (15 April, 5 November, 15 January), sky, clouds, haze
Season.begin         rays from above: what lies on top at every 20 cm round the camera (height, lawn or paved, distance to the kerb) -> images the materials read
Season.asset         a loaded tree: near mesh = leaves recoloured, thinned, shrunk, turned into blossom or removed; light meshes = other atlas (tex/season, made by seasons.py)
Season.finish        lawns, litter, snow in all materials, snow blanket and heaps, fallen leaves, petals, 二月兰, ice
Palettes come from seasons.py, so that near trees, far trees and the web page agree."""
import sys,os,math,json,types,time
import bpy,numpy as np
import kit,scene as S
R=kit.ROOT;CA=R+'/out/cache/'
for q in('PIL','PIL.Image','PIL.ImageDraw'):              # seasons.py paints with PIL, which Blender lacks; only its tables are wanted here
    if q not in sys.modules:
        try:__import__(q)
        except ImportError:sys.modules[q]=types.ModuleType(q)
for a in('Image','ImageDraw'):
    if not hasattr(sys.modules['PIL'],a):setattr(sys.modules['PIL'],a,sys.modules.get('PIL.'+a,types.ModuleType(a)))
import seasons as T
lin=lambda c:np.where(np.asarray(c,float)<=.04045,np.asarray(c,float)/12.92,((np.asarray(c,float)+.055)/1.055)**2.4)
hx=lambda s:lin([int(s[i:i+2],16)/255 for i in(0,2,4)])
DAY=dict(sp=105,su=196,au=309,wi=15)
LAWN=('g_lawn','g_lawn_dark','g_lawn_dry','grass');FAR=('gr_far','gr_far2','gr_far3');BED=('g_soil','g_litter','soil');SOFT=LAWN+FAR+BED;TURF=('g_turf','g_turf_light')
ROAD=('g_asphalt','g_asphalt_old','asphalt')
# asset stem -> name of its atlas and palette in seasons.py
KIND=dict(ash='ashtree',ginkgo_wash='ginkgo',sophora_pendula='sophora',sophora_old='sophora')
LEAFLESS=('leaf_j_fruit','leaf_j_samara','leaf_petal','leaf_goldenflower','leaf_j_flower','leaf_j_bud','fruit_paulownia')
# fallen leaf: shape, length in metres
FALL=dict(ginkgo=('fan',.062),plane=('lobe',.15),maple=('lobe',.085),poplar=('ovate',.085),poplar_ca=('ovate',.080),paulownia=('ovate',.17),oak=('ovate',.10),magnolia=('ovate',.12),horsechestnut=('ovate',.12),sophora=('ovate',.036),robinia=('ovate',.038),
 ashtree=('ovate',.065),goldenrain=('ovate',.055),elm=('ovate',.05),willow=('narrow',.085),willow_hk=('narrow',.07),metasequoia=('narrow',.055),crabapple=('ovate',.055),peach=('narrow',.085),lilac=('ovate',.06),redbud=('ovate',.075),eucommia=('ovate',.095))
BLOOM=('crabapple','peach','magnolia','redbud','forsythia','lilac','paulownia','wisteria')
def solar(day,hour):
    """azimuth (clockwise from north) and elevation at Beijing clock time"""
    b=2*math.pi*(day-81)/364;eot=9.87*math.sin(2*b)-7.53*math.cos(b)-1.5*math.sin(b);h=math.radians(15*(hour-12)+(116.32-120)+eot/4);d=math.radians(23.45*math.sin(2*math.pi*(284+day)/365));f=math.radians(40.0)
    e=math.asin(math.sin(f)*math.sin(d)+math.cos(f)*math.cos(d)*math.cos(h));a=math.atan2(math.sin(h),math.cos(h)*math.sin(f)-math.tan(d)*math.cos(f));return (math.degrees(a)+180)%360,math.degrees(e)
def hour_of(az):
    """clock time in mid-July at which the sun stands in this direction: the hour a summer shot was lit for"""
    H=np.arange(4.8,19.7,.02);return float(H[np.argmin([abs((solar(196,h)[0]-az+180)%360-180) for h in H])])
def sun_for(se,az):
    h=hour_of(az);p=solar(DAY[se],h)
    if p[1]<11:                                           # too late for the short day: the same share of the afternoon
        w=lambda d:next(q for q in np.arange(12.2,20,.02) if solar(d,q)[1]<0)-12.2;p=solar(DAY[se],12.2+(h-12.2)*w(DAY[se])/w(196))
    return p
# ------------------------------------------------------------------ meshes as arrays
def arrays(me):
    g=lambda c,n,k,t='f4':(lambda a:(c.foreach_get(n,a),a)[1])(np.empty(len(c)*k,t));D=dict(v=g(me.vertices,'co',3).reshape(-1,3),l=g(me.loops,'vertex_index',1,'i4'),s=g(me.polygons,'loop_start',1,'i4'),n=g(me.polygons,'loop_total',1,'i4'),m=g(me.polygons,'material_index',1,'i4'),sm=g(me.polygons,'use_smooth',1,bool));u=me.uv_layers.active
    D['uv']=g(u.data,'uv',2).reshape(-1,2) if u else None;a=me.attributes.get('Col');D['c']=g(a.data,'color',4).reshape(-1,4) if a else None;return D
def subset(D,k):
    """keep only polygons k (mask)"""
    lk=np.repeat(k,D['n']);v=D['l'][lk];u=np.zeros(len(D['v']),bool);u[v]=True;r=np.cumsum(u)-1;n=D['n'][k];E=dict(v=D['v'][u],l=r[v],n=n,s=np.r_[0,np.cumsum(n)[:-1]] if len(n) else n,m=D['m'][k],sm=D['sm'][k]);E['uv']=D['uv'][lk] if D['uv'] is not None else None;E['c']=D['c'][u] if D['c'] is not None else None;return E
def mesh(name,D,mats):
    me=bpy.data.meshes.new(name);me.vertices.add(len(D['v']));me.vertices.foreach_set('co',D['v'].ravel().astype('f4'));me.loops.add(len(D['l']));me.loops.foreach_set('vertex_index',D['l'].astype('i4'));me.polygons.add(len(D['n']));me.polygons.foreach_set('loop_start',D['s'].astype('i4'))
    for m in mats:me.materials.append(m)
    if len(D['n']):me.polygons.foreach_set('material_index',D['m'].astype('i4'));me.polygons.foreach_set('use_smooth',D['sm'])
    if D.get('uv') is not None:me.uv_layers.new(name='UVMap').data.foreach_set('uv',D['uv'].ravel().astype('f4'))
    if D.get('c') is not None:me.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',D['c'].ravel().astype('f4'))
    me.update();return me
def join(D,V,F,C,mi):
    """add quads F (n,4) of vertices V with colours C to arrays D"""
    b=len(D['v']);n=len(F);l=len(D['l']);D['v']=np.r_[D['v'],V.astype('f4')];D['l']=np.r_[D['l'],(F+b).ravel()];D['s']=np.r_[D['s'],l+np.arange(n)*4];D['n']=np.r_[D['n'],np.full(n,4)];D['m']=np.r_[D['m'],np.full(n,mi)];D['sm']=np.r_[D['sm'],np.zeros(n,bool)]
    if D['uv'] is not None:D['uv']=np.r_[D['uv'],np.zeros((n*4,2),'f4')]
    if D['c'] is not None:D['c']=np.r_[D['c'],np.c_[C,np.ones(len(C))].astype('f4')]
    return D
def islands(D,k):
    """number of the leaf each polygon of mask k belongs to; leaves were written one after the other"""
    lk=np.repeat(k,D['n']);v=D['l'][lk];n=D['n'][k];s=np.r_[0,np.cumsum(n)[:-1]];hi=np.maximum.reduceat(v,s);lo=np.minimum.reduceat(v,s);c=np.maximum.accumulate(hi);b=np.r_[True,lo[1:]>c[:-1]];i=np.cumsum(b)-1;w=np.bincount(i)[i]>24
    if w.any():                                             # leaves written in another order run together: join them by their shared vertices
        q=np.repeat(w,n);u,x=np.unique(v[q],return_inverse=True);t=n[w];e=np.r_[0,np.cumsum(t)[:-1]];y=np.arange(len(u))
        for _ in range(60):
            f=np.minimum.reduceat(y[x],e);z=y.copy();np.minimum.at(z,x,np.repeat(f,t))
            if (z==y).all():break
            y=z
        i=i.copy();i[w]=i.max()+1+f;i=np.unique(i,return_inverse=True)[1]
    return i,v,np.repeat(i,n)
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def flowers(P,N,size,petals,cols,r,cup=.35,wide=.62):
    """petals quads round every point P with axis N"""
    n=len(P);t=unit(np.cross(N,unit(r.normal(0,1,(n,3)))));u=np.cross(N,t);a=(np.arange(petals)*2*math.pi/petals)[None]+r.uniform(0,6.28,(n,1));s=(size*r.uniform(.75,1.15,n))[:,None,None]/2
    d=np.cos(a)[...,None]*t[:,None]+np.sin(a)[...,None]*u[:,None];q=-np.sin(a)[...,None]*t[:,None]+np.cos(a)[...,None]*u[:,None];w=N[:,None];P=P[:,None]
    V=np.stack([P+0*d,P+s*(d*.62+q*wide*.5+w*cup*.5),P+s*(d+w*cup),P+s*(d*.62-q*wide*.5+w*cup*.5)],2).reshape(-1,3);F=np.arange(len(V)).reshape(-1,4);k=r.random((n,1));C=cols[0]*k+cols[1]*(1-k);C=np.repeat(np.clip(C*r.uniform(.82,1.08,(n,1)),0,.95),petals*4,0);C[0::4]*=.78;return V,F,C
def noise2(x,y,k,seed=0):
    """smooth value noise 0..1, k cells per metre"""
    x,y=x*k+seed*17.3,y*k-seed*9.1;i,j=np.floor(x).astype(np.int64),np.floor(y).astype(np.int64);f,g=x-i,y-j;f=f*f*(3-2*f);g=g*g*(3-2*g)
    h=lambda a,b:(np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453)%1
    return (h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g
def grow(mask,c,m):
    """distance (metres, up to m) of every cell to the cells of mask; c = cell size"""
    d=np.where(mask,0.,9.).astype('f4')
    for _ in range(int(m/c)+1):
        for ax,s in((0,1),(0,-1),(1,1),(1,-1)):d=np.minimum(d,np.roll(d,s,ax)+c)
        for s in((1,1),(1,-1),(-1,1),(-1,-1)):d=np.minimum(d,np.roll(d,s,(0,1))+c*1.414)
    return np.minimum(d,m)
def image(name,A):
    """(h,w,4) float array -> image without colour management"""
    h,w=A.shape[:2];i=bpy.data.images.new(name,w,h,alpha=True,float_buffer=True);i.colorspace_settings.name='Non-Color';i.alpha_mode='CHANNEL_PACKED';i.pixels.foreach_set(A.astype('f4').ravel());i.update();i.pack();return i
# ------------------------------------------------------------------ node helper
class G:
    """a shader node group or tree written as expressions"""
    def __init__(s,t):s.t=t;s.N=t.nodes;s.K=t.links.new
    def put(s,n,i,v):
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket):s.K(v,n.inputs[i])
        else:n.inputs[i].default_value=v
    def m(s,op,*a,clamp=False):
        n=s.N.new('ShaderNodeMath');n.operation=op;n.use_clamp=clamp
        for i,v in enumerate(a):s.put(n,i,v)
        return n.outputs[0]
    def ramp(s,v,a,b,c=0.,d=1.,smooth=True):
        n=s.N.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'
        for i,q in enumerate((v,a,b,c,d)):s.put(n,i,q)
        return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.N.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=mode
        for i,q in((0,f),(6,a),(7,b)):s.put(n,i,q if isinstance(q,(float,int,bpy.types.NodeSocket)) else (*q,1)[:4])
        return n.outputs[2]
    def pos(s):
        if not hasattr(s,'g'):s.g=s.N.new('ShaderNodeNewGeometry')
        return s.g
    def noise(s,k,detail=3,rough=.55,out=0,vec=None):
        n=s.N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;s.K(vec or s.pos().outputs['Position'],n.inputs['Vector']);return n.outputs[out]
    def sep(s,v):n=s.N.new('ShaderNodeSeparateXYZ');s.K(v,n.inputs[0]);return n.outputs
    def bw(s,v):n=s.N.new('ShaderNodeRGBToBW');s.K(v,n.inputs[0]);return n.outputs[0]
    def scale(s,v,k):n=s.N.new('ShaderNodeVectorMath');n.operation='SCALE';s.put(n,0,v);s.put(n,'Scale',k);return n.outputs[0]
    def tex(s,im,o,w,near=False):
        """image laid over the ground: o = lower left corner, w = side in metres"""
        n=s.N.new('ShaderNodeTexImage');n.image=im;n.interpolation='Closest' if near else 'Linear';n.extension='CLIP';p=s.sep(s.pos().outputs['Position']);c=s.N.new('ShaderNodeCombineXYZ')
        for i in(0,1):s.K(s.m('DIVIDE',s.m('SUBTRACT',p[i],o[i]),w),c.inputs[i])
        s.K(c.outputs[0],n.inputs[0]);return n.outputs
def group(name,ins,outs,f):
    t=bpy.data.node_groups.new(name,'ShaderNodeTree');Y=dict(c='NodeSocketColor',f='NodeSocketFloat')
    for n,k in ins:t.interface.new_socket(n,in_out='INPUT',socket_type=Y[k])
    for n,k in outs:t.interface.new_socket(n,in_out='OUTPUT',socket_type=Y[k])
    i,o=t.nodes.new('NodeGroupInput'),t.nodes.new('NodeGroupOutput')
    for q,v in zip(outs,f(G(t),*i.outputs[:len(ins)])):t.links.new(v,o.inputs[q[0]])
    return t
def wrap(m,g,names=('Base Color','Roughness','Metallic')):
    """send inputs of the Principled shader of m through group g (same order of sockets)"""
    if not m.node_tree:return
    t=m.node_tree
    for b in [n for n in t.nodes if n.type=='BSDF_PRINCIPLED']:
        n=t.nodes.new('ShaderNodeGroup');n.node_tree=g
        for i,q in enumerate(names):
            s=b.inputs[q]
            if s.links:t.links.new(s.links[0].from_socket,n.inputs[i])
            else:n.inputs[i].default_value=s.default_value
            t.links.new(n.outputs[i],s)
base=lambda m:m.name.split('.')[0]
class Season:
    def __init__(s,se):s.se=se;s.rng=np.random.default_rng(11);s.rad={};s.V={};s.done=set();s.trees=[]
    # ---- light
    LOOK=dict(sp=dict(cover=.45,ev=.0,air=1.1,aer=1.7,haze=2300.,col=(6.4,7.0,7.9)),au=dict(cover=.36,ev=.22,air=1.,aer=.8,haze=3400.,col=(5.6,6.5,7.8)),wi=dict(cover=.43,ev=.10,air=1.,aer=1.5,haze=1900.,col=(7.2,7.9,8.8)))
    def sky(s,wd):
        k=s.LOOK[s.se]
        for n in wd.node_tree.nodes:
            if n.type=='TEX_SKY':n.air_density=k['air'];n.aerosol_density=k['aer']
    # ---- what lies where
    def begin(s,cam,look):
        t=time.time();low=cam[2]<40;s.cam=np.array(cam,float);W=200. if low else 520.;c=.2 if low else .5;d=np.array(look[:2],float)-cam[:2];l=max(np.hypot(*d),1e-6);ce=np.array(cam[:2],float)+(d/l*W*.30 if low else d);s.W=W;s.c=c;s.o=ce-W/2;n=int(W/c);s.n=n
        A=s.fromabove(n);H=A[...,0];mi=A[...,1].round().astype(int);ob=A[...,2].round().astype(int);tab=np.zeros(len(s.mats)+1,'i1');grd=np.zeros(len(s.mats)+1,'i1')
        for q,b in enumerate(s.mats):tab[q+1]=5 if b in('water','gr_pool') else 1 if b in LAWN+FAR else 2 if b in BED else 7;grd[q+1]=3 if b in ROAD else 4
        K=tab[mi];K=np.where((K==7)&(ob==1),grd[mi],np.where((K==7)&(ob==2),6,K));K[A[...,3]<.5]=0;H=np.where(K==0,0,H).astype('f4');s._dk=np.isin(mi,[q+1 for q,b in enumerate(s.mats) if b=='g_lawn_dark'])
        s.H,s.K=H,K;soft=(K==1)|(K==2);hard=(K==3)|(K==4);s.edge=grow(soft|(K==6),c,3.);s.depth=grow(hard|(K==7),c,2.);print('top map',n,round(time.time()-t,1),'s',np.bincount(K.ravel(),minlength=8),flush=True)
    def fromabove(s,n):
        """a one-sample picture straight down whose colours are height, material number and object class (1 ground, 2 kerb)"""
        import preview,tempfile
        sc=bpy.context.scene;vl=bpy.context.view_layer;s.mats=[]
        for m in bpy.data.materials:s.mats.append(base(m));m.pass_index=len(s.mats)
        for o in sc.objects:o.pass_index=1 if o.name.startswith('ground_') else 2 if o.name.startswith('kerb_') else 0
        cd=bpy.data.cameras.new('up');co=bpy.data.objects.new('up',cd);sc.collection.objects.link(co);cd.type='ORTHO';cd.ortho_scale=s.W;cd.clip_end=1000;co.location=(*(s.o+s.W/2),300);sc.camera=co;preview.cycles(n,n,1);cy=sc.cycles;cy.use_denoising=False;cy.use_adaptive_sampling=False;cy.max_bounces=0;cy.filter_width=.01
        vl.use_pass_position=vl.use_pass_material_index=vl.use_pass_object_index=True;t=bpy.data.node_groups.new('up','CompositorNodeTree');sc.compositing_node_group=t;sc.render.use_compositing=True;t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');N=t.nodes;r=N.new('CompositorNodeRLayers');z=N.new('ShaderNodeSeparateXYZ');c=N.new('CompositorNodeCombineColor');o=N.new('NodeGroupOutput');K=t.links.new
        out={q.name:q for q in r.outputs};K(out['Position'],z.inputs[0]);K(z.outputs[2],c.inputs[0]);K(out.get('Material Index') or out['IndexMA'],c.inputs[1]);K(out.get('Object Index') or out['IndexOB'],c.inputs[2]);K(c.outputs[0],o.inputs[0]);f=sc.render.image_settings;f.file_format='OPEN_EXR';f.color_mode='RGBA';f.color_depth='32';sc.view_settings.view_transform='Raw';fn=os.path.join(tempfile.mkdtemp(),'up.exr');sc.render.filepath=fn;sc.render.film_transparent=True
        import fcntl
        with open('/tmp/tsinghua_gpu.lock','w') as l:fcntl.flock(l,fcntl.LOCK_EX);bpy.ops.render.render(write_still=True)
        i=bpy.data.images.load(fn);i.colorspace_settings.name='Non-Color';A=np.empty(n*n*4,'f4');i.pixels.foreach_get(A);bpy.data.images.remove(i);os.remove(fn);A=A.reshape(n,n,4)
        A[...,3]=A[...,1]>.5;bpy.data.objects.remove(co);sc.compositing_node_group=None;bpy.data.node_groups.remove(t);vl.use_pass_position=vl.use_pass_material_index=vl.use_pass_object_index=False;sc.render.film_transparent=False;cy.filter_width=1.5;f.file_format='JPEG';f.color_mode='RGB';return A
    def cell(s,p):
        i=np.floor((p-s.o)/s.c).astype(int);ok=((i>=0)&(i<s.n)).all(1);return np.clip(i,0,s.n-1),ok
    # ---- trees
    def kind(s,name):
        k=name.rsplit('_',1)[0];return KIND.get(k,k)
    def tree(s,k,q):
        """k asset stem, q a row of trees.json -> factor for its size, None = leave out"""
        s.trees.append((KIND.get(k,k),k,q['v'],q['x'],q['y'],q['s']))
        if k=='lotus':return dict(sp=None,au=.9,wi=.62 if q['v']%4<2 else None)[s.se]
        if k=='reed' and s.se=='sp':return .5
        return 1.
    def asset(s,name,lv,o):
        """-> list of variants of a tree asset"""
        key=(name,lv)
        if key in s.V:return s.V[key]
        k=s.kind(name);s.rad.setdefault(name,max(abs(q) for v in o.bound_box for q in v[:2]));ever=k in T.EVER;r=np.random.default_rng(len(name)*31+lv+ord(name[-1]));me=o.data;names=[base(m) if m else '' for m in me.materials]
        if ever:s.V[key]=[o];return [o]
        if not any(n.startswith('leaf') for n in names):    # light mesh: alpha cards
            for m in me.materials:
                if m and m.name.startswith('card'):s.card(m,k)
            if s.se=='au':                                # a second, thinner crown
                D=arrays(me);cards=np.array([n.startswith('card') for n in names])[D['m']]
                if cards.any():a=o.copy();q=np.zeros(len(D['n']),bool);q[cards]=np.repeat(r.random(cards.sum()//2+1)<.42,2)[:cards.sum()];a.data=mesh(me.name+'_b',subset(D,~q),list(me.materials));s.copynormals(me,a.data);s.V[key]=[o,a];return s.V[key]
            s.V[key]=[o];return [o]
        D=arrays(me);pal=T.AU.get(k,('a88a34','96702c','8f8f3a',.2));lf=np.array([n.startswith('leaf') and n not in LEAFLESS and n!='leaf_dry' for n in names]);drop=np.array([n in LEAFLESS for n in names]);mats=list(me.materials);L=lf[D['m']];O=[]
        for m in mats:
            if m and base(m).startswith('leaf'):s.leaf(m,k)
        if s.se=='wi':
            stay=dict(plane=.07,oak=.38).get(k,0.);keep=~L&~drop[D['m']]
            if k in('reed','lotus'):keep=np.ones(len(L),bool)
            elif k=='rose':stay=.3
            if stay:i,_,_=islands(D,L);q=np.zeros(len(L),bool);q[L]=(r.random(i.max()+1)<stay)[i];keep|=q
            s.tint(D,L,('6d5236','5a4128','84643e') if k!='reed' else ('c9b283','b79c6b','d6c496'),r)
            if k=='lotus':D['v'][:,2]*=.62;i,_,_=islands(D,L);q=np.zeros(len(L),bool);q[L]=(r.random(i.max()+1)<.45)[i];keep=~L&~drop[D['m']]|q
            E=subset(D,keep)
            if k in('willow','willow_hk'):                 # bare hanging twigs, more of them than the leaves had shown
                i,v,iv=islands(D,L);n=i.max()+1;w=np.maximum(np.bincount(iv,minlength=n),1);ce=np.stack([np.bincount(iv,D['v'][v,q],n)/w for q in range(3)],1);P=ce[r.integers(0,n,5200)];a=r.uniform(0,3.14,len(P));d=np.c_[np.cos(a),np.sin(a),0*a]*.0034;h=np.c_[r.normal(0,.03,(len(P),2)),-r.uniform(.25,.6,len(P))];dn=k=='willow';h=h if dn else np.c_[r.normal(0,.10,(len(P),2)),r.uniform(.15,.35,len(P))]
                b=next(j for j,n_ in enumerate(names) if n_=='leaf_dry');V=np.stack([P-d,P+d,P+h+d*.6,P+h-d*.6],1).reshape(-1,3);E=join(E,V,np.arange(len(V)).reshape(-1,4),np.repeat(np.array([[.21,.165,.065]])*r.uniform(.7,1.2,(len(P),1)),4,0),b)
            elif k not in('reed','lotus','rose','hedge','shrub'):E=s.twigs(E,D,L,k,mats,r)
            a=o.copy();a.data=mesh(me.name+'_wi',E,mats);O=[a]
        elif s.se=='au':
            for j,(down,mixc) in enumerate(((pal[3]*.7,0),(min(pal[3]*1.6+.22,.72),1))):
                E={q:(v.copy() if v is not None else None) for q,v in D.items()};s.tint(E,L,pal[:3],r,green=0 if k in('lotus','reed') else (.10,.0)[j]);i,_,_=islands(D,L);q=np.zeros(len(L),bool);q[L]=(r.random(i.max()+1)<down)[i];q|=np.array([n in('leaf_goldenflower','leaf_petal','leaf_j_flower','leaf_j_bud') for n in names])[D['m']];a=o.copy();a.data=mesh(f'{me.name}_au{j}',subset(E,~q),mats);O.append(a)
        else:
            f=k in BLOOM
            for j in(0,1):
                E={q:(v.copy() if v is not None else None) for q,v in D.items()};s.tint(E,L,('86a046','9ab158','728f3c'),r);keepn=T.FL[k][4] if f else T.YOUNG.get(k,.7)*(1,.72)[j];i,v,iv=islands(D,L);n=i.max()+1;sh=.62 if k not in('willow','willow_hk','reed','rose') else .85
                w=np.maximum(np.bincount(iv,minlength=n),1);ce=np.stack([np.bincount(iv,D['v'][v,q],n)/w for q in range(3)],1);E['v'][v]=ce[iv]+(D['v'][v]-ce[iv])*sh;q=np.zeros(len(L),bool);q[L]=(r.random(n)>=keepn)[i];q|=drop[D['m']];E=subset(E,~q)
                if f:E=s.blossom(E,k,ce,D,names,mats,r)
                a=o.copy();a.data=mesh(f'{me.name}_sp{j}',E,mats);O.append(a)
                if f:break
        s.V[key]=O;return O
    def twigs(s,E,D,L,k,mats,r):
        """fine twigs from the nearest branch to where leaves had been, so that a bare crown is a haze of lines and not a few thick limbs"""
        from mathutils import kdtree
        i,v,iv=islands(D,L)
        if not len(i):return E
        n=i.max()+1;w=np.maximum(np.bincount(iv,minlength=n),1);ce=np.stack([np.bincount(iv,D['v'][v,q],n)/w for q in range(3)],1);B=np.unique(D['l'][np.repeat(~L,D['n'])]);B=D['v'][B]
        if not len(B):return E
        if len(B)>120000:B=B[r.choice(len(B),120000,False)]
        K=kdtree.KDTree(len(B));[K.insert(p,j) for j,p in enumerate(B.tolist())];K.balance();gk=k.startswith('ginkgo');N=min(14000,max(600,n//3));P=ce[r.integers(0,n,N)];A=np.array([K.find(p)[0][:] for p in P.tolist()]);d=P-A;l=np.linalg.norm(d,axis=1);m=(l>.03)&(l<1.1);A,P,d,l=A[m],P[m],d[m],l[m];d=unit(d);tip=P+d*(r.uniform(.05,.22 if gk else .55,len(P)))[:,None]+np.c_[r.normal(0,.03,(len(P),2)),r.uniform(0,.07,len(P))]
        M=(A+tip)/2+r.normal(0,.018,A.shape);c=unit(np.cross(d,unit(r.normal(0,1,d.shape))));w0=(.0036+.003*np.minimum(l,1))[:,None];q=len(A);V=np.stack([A-c*w0,A+c*w0,M+c*w0*.8,M-c*w0*.8,tip+c*w0*.35,tip-c*w0*.35],1).reshape(-1,3);F=(np.arange(q)[:,None,None]*6+np.array([[0,1,2,3],[3,2,4,5]])[None]).reshape(-1,4)
        name='season_twig_'+k;x=bpy.data.materials.get(name)
        if not x:x=bpy.data.materials.new(name);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*(hx(T.BARK.get(k,'6b5f52'))*.75),1);b.inputs['Roughness'].default_value=.85
        if x not in mats:mats.append(x)
        return join(E,V,F,np.full((len(V),3),.2),mats.index(x))
    def copynormals(s,a,b):pass
    def tint(s,D,L,cols,r,green=0.):
        """leaf by leaf one of three colours, the light and dark of the modelled leaf kept"""
        i,v,iv=islands(D,L);n=i.max()+1;C=np.stack([hx(c) for c in cols]+[hx('6f8a34')]);p=np.array([.34,.33,.33])*(1-green);ch=C[r.choice(4,n,p=[*p,green])]*r.uniform(.80,1.12,(n,1));l=D['c'][v,:3]@np.array([.3,.59,.11]);f=np.clip(l/max(np.median(l),1e-4),.45,1.6)**.7;c=D['c'].copy();c[v,:3]=np.clip(ch[iv]*f[:,None],0,.92);D['c']=c
    def blossom(s,E,k,ce,D,names,mats,r):
        """flowers where the leaves were"""
        cols=[hx(T.FL[k][0]),hx(T.FL[k][1])];mi=len(mats);m=bpy.data.materials.get('season_petal')
        if not m:
            m=bpy.data.materials.new('season_petal');m.use_nodes=True;g=G(m.node_tree);b=g.N['Principled BSDF'];b.inputs['Roughness'].default_value=.6;a=g.N.new('ShaderNodeVertexColor');a.layer_name='Col';h=g.N.new('ShaderNodeBsdfTranslucent');x=g.N.new('ShaderNodeMixShader');x.inputs[0].default_value=.4;g.K(a.outputs[0],b.inputs['Base Color']);g.K(a.outputs[0],h.inputs[0]);g.K(b.outputs[0],x.inputs[1]);g.K(h.outputs[0],x.inputs[2]);g.K(x.outputs[0],g.N['Material Output'].inputs[0])
        if m not in mats:mats.append(m)
        mi=mats.index(m);up=np.array([0,0,1.]);zc=D['v'][:,2].max()*.55
        def pick(n):P=ce[r.integers(0,len(ce),n)];return P+r.normal(0,.02,P.shape)
        out=lambda P:unit(unit(P-np.array([0,0,zc]))*.8+up*.35+r.normal(0,.45,P.shape))
        if k=='magnolia':P=pick(420);Q=[flowers(P,unit(up+r.normal(0,.35,P.shape)),.15,6,cols,r,1.1,.75),flowers(P,unit(up+r.normal(0,.3,P.shape)),.12,3,cols,r,1.6,.8)]
        elif k in('lilac','paulownia','wisteria'):           # flowers in panicles, hanging in wisteria
            n,m_,L_,w,z=dict(lilac=(260,46,.17,.035,.022),paulownia=(230,34,.34,.075,.055),wisteria=(420,46,.30,.032,.026))[k];A=pick(n);h=r.random((n,m_))**.8;d=unit(-up+r.normal(0,.08,(n,3))) if k=='wisteria' else unit(up+r.normal(0,.35,(n,3)));P=A[:,None]+d[:,None]*(h*L_)[...,None]+r.normal(0,1,(n,m_,3))*(w*(1.15-h))[...,None];P=P.reshape(-1,3);Q=[flowers(P,unit(r.normal(0,1,P.shape)),z,3,cols,r,.4,.8)]
        else:
            n,z=dict(crabapple=(15000,.042),peach=(15000,.038),redbud=(9000,.026),forsythia=(11000,.034))[k];P=pick(n);Q=[flowers(P,out(P),z,5 if k!='forsythia' else 4,cols,r,.35,.72 if k!='forsythia' else .42)]
        for V,F,C in Q:E=join(E,V,F,C,mi)
        return E
    HUE=dict(maple=(.485,.505),ginkgo=(.518,.548),ginkgo_wash=(.518,.548),plane=(.495,.530))     # turn of the colour from tree to tree
    def leaf(s,m,k):
        """near leaves: the summer factors for green light through the blade do not fit yellow leaves or petals"""
        if m in s.done:return
        s.done.add(m);t=m.node_tree
        for n in t.nodes:
            if n.type=='VECT_MATH' and n.operation=='MULTIPLY' and s.se!='sp':
                q=np.array(n.inputs[1].default_value[:]);tr=any(l.to_node.type=='BSDF_TRANSLUCENT' or l.to_node.type=='VECT_MATH' for l in n.outputs[0].links);n.inputs[1].default_value=(1.05,1.10,.58) if tr and q.max()-q.min()>.2 else tuple(np.minimum(q,1.))
            if s.se=='au' and n.type=='MAP_RANGE' and any(l.to_socket.name=='Hue' for l in n.outputs[0].links):n.inputs[3].default_value,n.inputs[4].default_value=s.HUE.get(k,(.492,.528))
            if s.se=='au' and n.type=='MAP_RANGE' and any(l.to_socket.name=='Value' for l in n.outputs[0].links):n.inputs[3].default_value,n.inputs[4].default_value=.80,1.12
            if n.type=='MIX' and n.data_type=='RGBA' and not n.inputs[7].links and s.se!='sp':n.inputs[7].default_value=(.42,.34,.12,1)
    def card(s,m,k):
        """light trees: atlas of the season, a little hue from tree to tree"""
        if m in s.done:return
        s.done.add(m);t=m.node_tree
        for n in [q for q in t.nodes if q.type=='TEX_IMAGE' and q.image]:
            b=os.path.basename(n.image.filepath)[:-4];f=f'{R}/tex/season/{b}_{s.se}.png'
            if not os.path.exists(f):print('NO SEASON ATLAS',b,s.se);continue
            n.image=bpy.data.images.load(f,check_existing=True)
            for l in list(n.outputs['Color'].links):      # tree_tune's factor for greens
                x=l.to_node
                if x.type=='VECT_MATH' and x.operation=='MULTIPLY':q=float(np.mean(x.inputs[1].default_value[:]));x.inputs[1].default_value=(min(max(q,.8),1.2 if s.se=='sp' and k not in BLOOM else 1.),)*3
            if s.se=='wi':continue
            g=G(t);i=g.N.new('ShaderNodeObjectInfo');h=g.N.new('ShaderNodeHueSaturation');to=[l.to_socket for l in n.outputs['Color'].links];lo,hi=s.HUE.get(k,(.492,.528)) if s.se=='au' else (.495,.505)
            g.K(g.ramp(i.outputs['Random'],0.,1.,lo,hi,False),h.inputs['Hue']);g.K(g.ramp(g.m('FRACT',g.m('MULTIPLY',i.outputs['Random'],7.31)),0.,1.,.82,1.1,False),h.inputs['Value']);g.K(n.outputs['Color'],h.inputs['Color'])
            for q in to:g.K(h.outputs[0],q)
        for n in t.nodes:
            if n.type=='VECT_MATH' and n.operation=='MULTIPLY' and any(l.to_node.type=='BSDF_TRANSLUCENT' for l in n.outputs[0].links):n.inputs[1].default_value=dict(sp=(1.,.98,1.) if k in BLOOM else (1.05,1.1,.75),au=(1.05,1.10,.58),wi=(.6,.6,.6))[s.se]
            if s.se=='wi' and n.type=='MIX_SHADER' and any(q.links and q.links[0].from_node.type=='BSDF_TRANSLUCENT' for q in n.inputs[1:]):n.inputs[0].default_value=.12
            if s.se=='wi' and n.type=='MATH' and n.operation=='GREATER_THAN':n.inputs[1].default_value=.22    # thin twigs must not vanish
    # ---- things and people
    SKIP=dict(person_walk_11='person_walk_00',person_walk_12='person_walk_06',person_walk_03='person_walk_08',person_walk_10='person_walk_09',person_stand_07='person_stand_03',person_stand_11='person_stand_02',person_stand_10='person_stand_04',person_stand_06='person_stand_06')
    def props(s,P):
        Q={}
        for k,v in P.items():
            if s.se=='sp':Q.setdefault(s.SKIP.get(k,k),[]).extend(v);continue        # no gowns or sunshades in April
            if k.startswith('sit_ground') or (s.se=='wi' and k.startswith('sit_bench')):continue   # cold ground
            Q.setdefault(s.SKIP.get(k,k),[]).extend(v)
        return Q
    COAT=dict(zip(('2b2f38','23303f','3d3a34','5a2a2e','6d6a5e','1c1c1f','4a5340','8a8478'),('34507a','6f747c','8a8478','7a3b34','b9ae93','26304d','2f5b43','c9c4b6')))
    def people(s,name,lv):
        """file with the warm clothes of a figure, None = as in summer"""
        if not name.startswith(('person_','rider_','jog_','push_bike','sit_bench')) or (s.se=='sp' and (int(name[-1])%2 or name in s.SKIP)):return None      # mid-April: every other one still in a jacket
        f=f"{CA}season_{'walk' if name.startswith('person_') else 'ride'}_{'au' if s.se=='sp' else s.se}_{lv}.blend";g=f.replace('ride_au','ride_wi');return f if os.path.exists(f) else g if os.path.exists(g) else None   # riders: one set of jackets, other colours in autumn
    # ---- ground, snow, litter
    def finish(s,cam,look,near_ok=True):
        t=time.time();s.litter();s.materials()
        if cam[2]<25 and near_ok:
            for f in dict(sp=(s.violets,s.petals),au=(s.leaves,),wi=(s.blanket,))[s.se]:f()
        print('SEASON',s.se,round(time.time()-t,1),'s',flush=True)
    def crown(s,k,v):
        """crown radius of a tree of trees.json in metres at size 1"""
        for q in(v%4,v%3,v%2,0,1):
            if f'{k}_{q}' in s.rad:return s.rad[f'{k}_{q}']
        return 4.
    def litter(s):
        """map of colour and thickness of fallen leaves or petals, stamped tree by tree"""
        n=700 if s.W<300 else 900;w=s.W*2 if s.W<300 else s.W*1.4;o=s.o+s.W/2-w/2;c=w/n;A=np.zeros((n,n,4),'f4');X=o[0]+(np.arange(n)+.5)*c;Y=o[1]+(np.arange(n)+.5)*c
        for k,st,v,x,y,sc in s.trees:
            if s.se=='wi' or k in T.EVER or k in('lotus','reed','rose','shrub_ball','hedge_box') or not(o[0]<x<o[0]+w and o[1]<y<o[1]+w):continue
            if s.se=='sp':
                if k not in BLOOM or k in('forsythia','lilac','magnolia'):continue
                col=(hx(T.FL[k][0])+hx(T.FL[k][1]))/2;a=.45
            else:p=T.AU.get(k,('a88a34','96702c','8f8f3a',.2));col=(hx(p[0])+hx(p[1])*1.2+hx(p[2])*.6)/2.8*.9;a=.42+.5*p[3]
            r=s.crown(st,v)*sc*1.35;i0,i1=np.searchsorted(X,(x-r,x+r));j0,j1=np.searchsorted(Y,(y-r,y+r))
            if i1<=i0 or j1<=j0:continue
            d=np.hypot(X[i0:i1][None]-x,Y[j0:j1][:,None]-y)/r;e=a*np.clip(1.25-d*1.25,0,1)**.8;q=A[j0:j1,i0:i1];q[...,:3]+=e[...,None]*col;q[...,3]+=e
        d=A[...,3:];A[...,:3]=np.where(d>1e-4,A[...,:3]/np.maximum(d,1e-4),(hx('a88a34') if s.se=='au' else hx('f3c6d2')));A[...,3]=1-np.exp(-A[...,3]*.95);s.lit=(image('season_litter',A),o,w);s.litA=A
        B=np.zeros((s.n,s.n,4),'f4');B[...,0]=s.H;B[...,1]=s.edge;B[...,3]=1
        if s.se=='sp':B[...,2]=s.violetmask()
        s.top=image('season_top',B)
    def violetmask(s):
        """where 二月兰 (Orychophragmus) carpets grow: unmown ground close to trees"""
        c=s.c;yy,xx=np.mgrid[0:s.n,0:s.n];X=s.o[0]+(xx+.5)*c;Y=s.o[1]+(yy+.5)*c;g=np.zeros((s.n,s.n),bool)
        for k,st,v,x,y,sc in s.trees:
            if st.startswith(('hedge','lotus','reed','rose','shrub')):continue
            i,ok=s.cell(np.array([[x,y]]))
            if ok[0]:g[i[0,1],i[0,0]]=True
        d=grow(g,c,5.);N=.65*noise2(X,Y,.11,3)+.35*noise2(X,Y,.6,5);K=s.K;ok=((K==2)|((K==1)&(s.dark())))&(s.depth>.35);return np.clip((N-.44)/.12,0,1)*np.clip((4.6-d)/1.4,0,1)*ok
    def dark(s):
        """lawn cells that are grove floor, not mown lawn (material g_lawn_dark)"""
        return s._dk
    def materials(s):
        se=s.se;top,lit=(s.top,s.o,s.W),s.lit
        def open_sky(g):
            """1 where nothing of a building is above the point"""
            t=g.tex(*top,near=True);z=g.sep(g.pos().outputs['Position'])[2];c=g.N.new('ShaderNodeSeparateColor');g.K(t['Color'],c.inputs[0]);cov=g.m('GREATER_THAN',c.outputs[0],g.m('ADD',z,.35));return g.m('SUBTRACT',1.,g.m('MULTIPLY',cov,t['Alpha']))
        def kerbdist(g):t=g.tex(*top);c=g.N.new('ShaderNodeSeparateColor');g.K(t['Color'],c.inputs[0]);return g.mixf(t['Alpha'],3.,c.outputs[1]),c.outputs[2]
        G.mixf=lambda g,f,a,b:g.m('ADD',g.m('MULTIPLY',b,f),g.m('MULTIPLY',a,g.m('SUBTRACT',1.,f)))
        IO=[('Color','c'),('Roughness','f'),('Metallic','f')]
        TW=dict(sp=((.155,.225,.055),(.205,.270,.075),.10),au=((.205,.215,.050),(.30,.245,.085),.60),wi=((.290,.235,.120),(.215,.175,.085),.95))[se]
        def lawn(g,c):
            """tint by brightness: young green, yellow-green, straw"""
            l=g.scale(g.mix(g.ramp(g.noise(.35,4),.38,.62),TW[0],TW[1]),g.m('MULTIPLY',g.bw(c),5.2));return g.mix({'sp':.55,'au':.72,'wi':.95}[se],c,l)
        s.blade=group('season_blade',IO[:1],IO[:1],lambda g,c:(lawn(g,c),))
        def leaves(g,c,k,edge=None):
            """scattered fallen leaves: one cell of a cell pattern = one leaf"""
            t=g.tex(*lit);v=g.N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=15. if se=='au' else 40.;g.K(g.pos().outputs['Position'],v.inputs['Vector']);q=g.N.new('ShaderNodeSeparateColor');g.K(v.outputs['Color'],q.inputs[0]);d=g.m('MULTIPLY',t['Alpha'],k);d=g.m('MULTIPLY',d,g.ramp(g.noise(.8,3),.25,.7,.45,1.35))
            if edge is not None:d=g.m('MULTIPLY',d,g.ramp(edge,.15,1.1,2.4,.75))
            f=g.m('MULTIPLY',g.m('LESS_THAN',q.outputs[0],d),g.ramp(v.outputs['Distance'],.42,.62,1.,0.));return g.mix(f,c,g.scale(t['Color'],g.ramp(q.outputs[1],0.,1.,.55,1.25,False)))
        SN=(.84,.87,.92)
        def soft(g,c,r,m,bed=False,far=False):
            c=c if bed else lawn(g,c)
            if se=='sp':
                _,vi=kerbdist(g);v=g.N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=26.;g.K(g.pos().outputs['Position'],v.inputs['Vector']);q=g.N.new('ShaderNodeSeparateColor');g.K(v.outputs['Color'],q.inputs[0]);c=g.mix(g.m('MULTIPLY',vi,.55),c,(.075,.135,.030));c=g.mix(g.m('MULTIPLY',g.m('LESS_THAN',q.outputs[0],g.m('MULTIPLY',vi,.55)),.9),c,(.34,.20,.55))
            if se!='wi':return leaves(g,c,.95),r,m
            n=g.noise(1.1,5,.62);f=g.ramp(n,.26,.40);f=g.m('MULTIPLY',f,open_sky(g));return g.mix(f,c,SN),g.mixf(f,r,.72),m
        def hard(g,c,r,m,walk=0.):
            e,_=kerbdist(g)
            if se!='wi':return leaves(g,c,.40,e),r,m
            n=g.noise(1.6,5,.62);a=g.ramp(g.m('SUBTRACT',g.m('MULTIPLY',n,1.5),e),.28,.50)      # along the kerb
            b=g.ramp(g.noise(.55,6,.68),.60-walk*.09,.72);b=g.m('MULTIPLY',b,.55+.3*walk);f=g.m('MULTIPLY',g.m('MAXIMUM',a,b),open_sky(g));wet=g.ramp(g.noise(.3,3),.40,.62);c=g.scale(c,g.mixf(wet,.92,.62));return g.mix(f,c,SN),g.mixf(f,g.m('MULTIPLY',r,g.mixf(wet,1.,.62)),.72),m
        def snow(g,c,r,m,k=1.):
            """on everything that looks at the sky; noise breaks the edges, wind has cleared the steeper parts"""
            p=g.pos();z=g.sep(p.outputs['Normal'])[2];n=g.noise(3.,4,.6);n2=g.noise(.5,3);up=g.ramp(g.m('ADD',z,g.m('MULTIPLY',g.m('SUBTRACT',n,.5),.55)),.50,.72);f=g.m('MULTIPLY',up,g.ramp(n2,.22,.36));f=g.m('MULTIPLY',g.m('MULTIPLY',f,open_sky(g)),k);return g.mix(f,c,SN),g.mixf(f,r,.72),g.m('MULTIPLY',m,g.m('SUBTRACT',1.,f))
        def needles(g,c,r,m,dull=True):
            c=g.mix(.40,c,g.scale((.205,.195,.115),g.m('MULTIPLY',g.bw(c),6.)));a=g.N.new('ShaderNodeAmbientOcclusion');a.samples=2;a.inputs['Distance'].default_value=1.1;a.inputs['Normal'].default_value=(0,0,1);f=g.ramp(g.m('ADD',a.outputs['AO'],g.m('MULTIPLY',g.m('SUBTRACT',g.noise(2.2,3),.5),.9)),.72,1.1,0.,.82);return g.mix(f,c,SN),g.mixf(f,r,.8),m
        gr={}
        def gp(n,f,**k):
            if n not in gr:gr[n]=group('season_'+n,IO,IO,lambda g,c,r,m:f(g,c,r,m,**k))
            return gr[n]
        ivy=dict(au=[('9c2b1c','7a1f1a','b84a24')],sp=[('86a046','9ab158','728f3c')],wi=[('5a4a3a','4a3c30','6b5a46')])[se][0];cnt={}
        for m in list(bpy.data.materials):
            if not m.users or not m.node_tree or m.name.startswith(('season_','grass_blade')):continue
            b=base(m);w=None
            if b in LAWN:w=gp('soft',soft)
            elif b in BED:w=gp('bed',soft,bed=True)
            elif b in FAR:w=gp('far',soft)
            elif b in('water',):s.water(m);continue
            elif b in ROAD or b in TURF:w=gp('hard',hard)
            elif b.startswith(('g_','gr_')):w=gp('walk',hard,walk=1.)
            elif se in('au','sp') and b.startswith('pr_') and b[3:9] in s.COAT:m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*hx(s.COAT[b[3:9]]),1)
            elif se=='wi' and b in('s_fred','s_fpink','s_fyel','s_frose','p_flowerred','p_flowerpink','p_flowerpurple','s_leafred','s_firis','s_leaf1','s_leaf2','s_leaf3','s_leaf4','p_leaf','p_leafdark','p_leaflight'):q=m.node_tree.nodes['Principled BSDF'];[t.remove(l) for t in(m.node_tree.links,) for l in list(q.inputs['Base Color'].links)];q.inputs['Base Color'].default_value=(*hx('6a4a34' if 'flower' in b or b.startswith('s_f') else '5d4a35'),1);w=gp('snow',snow)
            elif 'ivy' in b and b!='leaf_ivy' or b in('gz_leaf','gz_leaf2','sw_leaf1','sw_leaf2','sw_leaf3'):
                q=m.node_tree.nodes.get('Principled BSDF')
                if q and se!='sp':q.inputs['Base Color'].default_value=(*hx(ivy[len(b)%3]),1)
            elif se=='wi':
                k=next((q for q in T.EVER if b.endswith(q)),None)
                if b.startswith(('pw_','pr_')):continue
                if (b.startswith(('leaf_','card_')) and k) or b in('leaf_euon','leaf_buxus','conifer_core','plant_core'):w=gp('needles',needles)
                elif b.startswith('card_'):w=gp('twig',lambda g,c,r,m:(g.mix(g.ramp(g.noise(1.7,2),.42,.66,0.,.55),c,SN),r,m))
                elif b.startswith('leaf') or b.startswith('season'):continue
                else:w=gp('snow',snow)
            if w:wrap(m,w);cnt[w.name]=cnt.get(w.name,0)+1
        m=bpy.data.materials.get('grass_blade')
        if m:
            t=m.node_tree;a=next(n for n in t.nodes if n.type=='VERTEX_COLOR');to=[l.to_socket for l in a.outputs[0].links];n=t.nodes.new('ShaderNodeGroup');n.node_tree=s.blade;t.links.new(a.outputs[0],n.inputs[0])
            for q in to:t.links.new(n.outputs[0],q)
        for o in list(bpy.data.objects):                    # Boston ivy of the library and the science hall
            if o.type=='MESH' and any(q and base(q)=='leaf_ivy' for q in o.data.materials):
                D=arrays(o.data);L=np.array([bool(q) and base(q)=='leaf_ivy' for q in o.data.materials])[D['m']];r=np.random.default_rng(3);i,_,_=islands(D,L);keep=np.ones(len(L),bool);keep[L]=(r.random(i.max()+1)<dict(sp=.55,au=.72,wi=0.)[se])[i]
                if D['c'] is not None:s.tint(D,L,ivy,r)
                mw=o.data.materials[:];o.data=mesh(o.data.name+'_'+se,subset(D,keep),mw)
                for q in mw:
                    if q and base(q)=='leaf_ivy':s.leaf(q,'ivy')
        print('season materials',cnt,flush=True)
    def water(s,m):
        t=m.node_tree;g=G(t);b=t.nodes['Principled BSDF']
        if s.se=='sp':b.inputs['Base Color'].default_value=(.050,.068,.038,1);return
        if s.se=='au':b.inputs['Base Color'].default_value=(.040,.046,.022,1);return
        for n in t.nodes:                                  # ice: flat, grey, snow blown into fields, a few cracks
            if n.type=='BUMP':n.inputs['Strength'].default_value=.02
        n=g.noise(.16,6,.60);f=g.ramp(n,.43,.56);f2=g.ramp(g.noise(3.,4),.40,.75,0.,.22);v=g.N.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=.23;w=g.N.new('ShaderNodeVectorMath');w.operation='ADD';g.K(g.pos().outputs['Position'],w.inputs[0]);g.K(g.scale(g.noise(.7,4,.6,1),1.6),w.inputs[1]);g.K(w.outputs[0],v.inputs['Vector']);cr=g.ramp(v.outputs['Distance'],.0,.010,.55,0.)
        c=g.mix(g.noise(.5,4),(.115,.150,.155),(.215,.255,.255));c=g.mix(g.m('MAXIMUM',f2,cr),c,(.62,.68,.72));g.K(g.mix(f,c,(.84,.87,.92)),b.inputs['Base Color']);g.K(g.ramp(f,0.,1.,.16,.75,False),b.inputs['Roughness'])
    # ---- loose things near the camera
    def ray_ok(s,p,ang=1.05):
        d=p-s.cam[:2];return np.hypot(*d.T)
    def scatter(s,name,P,z,ob,size=(.8,1.2),idx=None):
        if not len(P):return
        r=s.rng;n=len(P);S.scatter(name,np.c_[P,z,r.uniform(0,6.283,n),r.uniform(*size,n),r.integers(0,len(ob),n) if idx is None else idx],ob);print(name,n,flush=True)
    def leafmesh(s,shape,L,seed,mat):
        """one curled fallen leaf"""
        r=np.random.default_rng(seed);o=dict(ovate=[(0,0),(.30,.18),(.36,.42),(.22,.75),(0,1.)],narrow=[(0,0),(.07,.25),(.085,.55),(.05,.8),(0,1.)],fan=[(0,0),(.05,.30),(.50,.62),(.42,.92),(.06,.80)],lobe=[(0,0),(.42,.12),(.30,.36),(.56,.62),(.20,.62),(0,1.)])[shape];R_=[(x,y) for x,y in o]
        if shape=='fan':R_=R_+[(-.06,.80)]
        n=len(o);V=[(x,y) for x,y in o]+[(-x,y) for x,y in o[::-1] if x>1e-6 or shape=='fan'][: n-1 if shape=='fan' else None];V=np.array(V,float)*L;V[:,1]-=L*.5;c=r.uniform(1.5,5.)/L*.25;z=c*(V[:,0]**2)*r.choice([1,1,-.6])+r.uniform(-.2,.9)*c*V[:,1]**2;a=r.normal(0,.22);z=z+V[:,0]*math.tan(a);z-=z.min()-.002;P=np.c_[V,z]
        me=bpy.data.meshes.new('fall');me.from_pydata(P.tolist(),[],[tuple(range(len(P)))]);me.materials.append(mat);return bpy.data.objects.new('fall',me)
    def leaves(s):
        """fallen leaves one by one round the camera, the farther ground is done by the material"""
        r=s.rng;N={};cam=s.cam[:2]
        for k,st,v,x,y,sc in s.trees:
            if k not in FALL:continue
            R_=s.crown(st,v)*sc*1.3;d=math.hypot(x-cam[0],y-cam[1])
            if d-R_>38:continue
            a=T.AU.get(k,(0,0,0,.2))[3];n=int(math.pi*R_*R_*26*(.35+1.5*a)*(.06/FALL[k][1])**.7);n=min(n,9000);q=R_*np.sqrt(r.random(n))*r.uniform(.55,1.05,n);t=r.uniform(0,6.283,n);p=np.c_[x+np.cos(t)*q,y+np.sin(t)*q];e=np.hypot(*(p-cam).T);p=p[r.random(n)<np.interp(e,[0,9,18,38],[1,.75,.3,.06])];N.setdefault(k,[]).append(p)
        tot=0
        for k,L in N.items():
            p=np.concatenate(L);i,ok=s.cell(p);K=s.K[i[:,1],i[:,0]];z=s.H[i[:,1],i[:,0]];e=s.edge[i[:,1],i[:,0]];keep=ok&(K!=7)&(K!=0)&(z<2.5)&(r.random(len(p))<np.where(K==5,.18,np.where((K==3)|(K==4),np.where(e<.7,.95,np.where(K==3,.16,.34)),.9)));p,z,K=p[keep],z[keep],K[keep]
            if not len(p):continue
            m=bpy.data.materials.new('season_fall_'+k);m.use_nodes=True;g=G(m.node_tree);b=g.N['Principled BSDF'];b.inputs['Roughness'].default_value=.7;i=g.N.new('ShaderNodeObjectInfo');c=g.N.new('ShaderNodeValToRGB');pal=T.AU.get(k)[:3];cr=c.color_ramp;cr.elements[0].color=(*hx(pal[1])*.6,1);cr.elements[1].color=(*hx(pal[0]),1);q=cr.elements.new(.45);q.color=(*hx(pal[2]),1);q=cr.elements.new(.7);q.color=(*hx(pal[1]),1);g.K(i.outputs['Random'],c.inputs[0]);g.K(c.outputs[0],b.inputs['Base Color']);sh,l=FALL[k]
            s.scatter('fallen_'+k,p,z+np.where(K==1,.030,.003),[s.leafmesh(sh,l,j+len(k),m) for j in range(6)],(.7,1.2));tot+=len(p)
        print('fallen leaves',tot,flush=True)
    def petals(s):
        r=s.rng;cam=s.cam[:2]
        for k in('crabapple','peach','redbud','wisteria','paulownia'):
            P=[]
            for q,st,v,x,y,sc in s.trees:
                if q!=k:continue
                R_=s.crown(st,v)*sc*1.25
                if math.hypot(x-cam[0],y-cam[1])-R_>24:continue
                n=int(R_*R_*3.14*9);a=R_*np.sqrt(r.random(n));t=r.uniform(0,6.283,n);P.append(np.c_[x+np.cos(t)*a,y+np.sin(t)*a])
            if not P:continue
            P=np.concatenate(P);i,ok=s.cell(P);K=s.K[i[:,1],i[:,0]];z=s.H[i[:,1],i[:,0]];ok&=(K>0)&(K<7)&(K!=5)&(z<2.5);cols=[hx(T.FL[k][0]),hx(T.FL[k][1])];ob=[]
            for j in range(4):
                n=9;c=np.c_[r.normal(0,.13,(n,2)),np.full(n,.004)];a=r.uniform(0,6.28,n);w=.0085 if k!='paulownia' else .022;V=np.concatenate([np.c_[c[:,0]+w*np.cos(a+q)*(1,.7)[q_%2],c[:,1]+w*np.sin(a+q)*(1,.7)[q_%2],c[:,2]+(0,.003)[q_%2]] for q_,q in enumerate((0,1.57,3.14,4.71))]);F=np.stack([np.arange(n)+n*q for q in range(4)],1);m=bpy.data.materials.get('season_petal_'+k)
                if not m:m=bpy.data.materials.new('season_petal_'+k);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*(cols[0]+cols[1])/2,1)
                me=bpy.data.meshes.new('pet');me.from_pydata(V.tolist(),[],F.tolist());me.materials.append(m);ob.append(bpy.data.objects.new('pet',me))
            s.scatter('petals_'+k,P[ok],z[ok]+np.where(K[ok]==1,.03,.0),ob)
    def violets(s):
        """二月兰 plants, 30 cm high, four petals"""
        r=s.rng;M=s.top;A=s.vm if hasattr(s,'vm') else None;B=np.empty(s.n*s.n*4,'f4');M.pixels.foreach_get(B);mask=B.reshape(s.n,s.n,4)[...,2];st=.34;n=int(38/st);g=np.stack(np.meshgrid(np.arange(-n,n),np.arange(-n,n)),-1).reshape(-1,2)*st+s.cam[:2]+r.uniform(-.14,.14,(4*n*n,2));d=np.hypot(*(g-s.cam[:2]).T);i,ok=s.cell(g);ok&=(d<38)&(d>.9)&(r.random(len(g))<mask[i[:,1],i[:,0]]*np.interp(d,[0,20,38],[1,.9,.45]));g=g[ok];z=s.H[i[ok][:,1],i[ok][:,0]]
        if not len(g):return
        mats=[]
        for nme,c in(('stem',(.085,.155,.040)),('bloom',(.36,.22,.60)),('bloom2',(.46,.33,.68))):
            m=bpy.data.materials.new('season_viola_'+nme);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.65;mats.append(m)
        ob=[]
        for j in range(5):
            V=[];F=[];Mi=[]
            def add(v,f,mi):
                b=len(V);V.extend(v.tolist());F.extend((f+b).tolist());Mi.extend([mi]*len(f))
            for _ in range(9):
                p=r.normal(0,.12,2);h=r.uniform(.17,.36);tip=np.r_[p+r.normal(0,.035,2),h];w=.003;add(np.array([[p[0]-w,p[1],0],[p[0]+w,p[1],0],[tip[0]+w,tip[1],h],[tip[0]-w,tip[1],h]]),np.array([[0,1,2,3]]),0)
                for q in range(5):
                    t=r.uniform(.05,.75);a=r.uniform(0,6.28);l=r.uniform(.05,.10)*(1.2-t);c=np.r_[p,0]*(1-t)+tip*t;d_=np.array([math.cos(a),math.sin(a),.25]);e=np.array([-math.sin(a),math.cos(a),0]);add(np.stack([c,c+d_*l*.6+e*l*.32,c+d_*l*np.array([1,1,.2]),c+d_*l*.6-e*l*.32]),np.array([[0,1,2,3]]),0)
                k=int(r.integers(4,9));P=tip+np.c_[r.normal(0,.022,(k,2)),r.uniform(-.07,.012,k)];v,f,_=flowers(P,unit(np.array([0,0,1.])+r.normal(0,.55,(k,3))),.028,4,[np.ones(3)]*2,r,.15,.85);add(v,f,1 if r.random()<.65 else 2)
            me=bpy.data.meshes.new('viola');me.from_pydata(V,[],F)
            for m in mats:me.materials.append(m)
            me.polygons.foreach_set('material_index',Mi);ob.append(bpy.data.objects.new('viola',me))
        s.scatter('violets',g,z,ob,(.8,1.25))
    def blanket(s):
        """snow as a surface on lawns and beds near the camera: a few centimetres, thin round the trunks, heaped where the road was cleared"""
        c=.1;Rr=30.;n=int(Rr*2/c);o=np.floor(s.cam[:2]-Rr);ax=o[0]+np.arange(n+1)*c;ay=o[1]+np.arange(n+1)*c;X,Y=np.meshgrid(ax,ay);P=np.c_[X.ravel(),Y.ravel()]
        def smp(A):                                        # bilinear
            q=(P-s.o)/s.c-.5;i=np.clip(np.floor(q).astype(int),0,s.n-2);f=np.clip(q-i,0,1);a=lambda dx,dy:A[i[:,1]+dy,i[:,0]+dx];return (a(0,0)*(1-f[:,0])+a(1,0)*f[:,0])*(1-f[:,1])+(a(0,1)*(1-f[:,0])+a(1,1)*f[:,0])*f[:,1]
        soft=((s.K==1)|(s.K==2)).astype('f4');low=np.where(soft>0,s.H,0);w=smp(soft);z=np.where(w>.02,smp(low)/np.maximum(w,.02),0.);dep=smp(s.depth.astype('f4'));road=smp(grow(s.K==3,s.c,3.).astype('f4'));x,y=P.T
        h=.040+.050*(noise2(x,y,.7,1)-.42)+.020*(noise2(x,y,3.,2)-.5)+.008*(noise2(x,y,11.,3)-.5);heap=np.exp(-((dep-.42)/.26)**2)*np.clip((2.2-road)/1.,0,1)*np.clip((noise2(x,y,.45,4)-.25)/.3,0,1)*(.05+.17*noise2(x,y,1.3,5)*(.6+.8*noise2(x,y,5.,6)));h=h*np.clip(dep/.22,0,1)+heap
        for k,st,v,tx,ty,sc in s.trees:
            if st.startswith(('hedge','lotus','reed','rose','shrub')) or math.hypot(tx-s.cam[0],ty-s.cam[1])>Rr:continue
            q=np.hypot(x-tx,y-ty);m=q<1.3;h[m]*=np.clip((q[m]-.28)/.8,0,1)
        q=h.reshape(n+1,n+1)
        for _ in range(2):q=(q+np.roll(q,1,0)+np.roll(q,-1,0)+np.roll(q,1,1)+np.roll(q,-1,1))/5      # no cliffs, they shade black
        h=q.ravel();h=np.where(w>.98,h,h*np.clip((w-.45)/.5,0,1)-.03*(w<.75));hz=z+h-.006;keep=(w>.55)&(np.hypot(x-s.cam[0],y-s.cam[1])<Rr);k=keep.reshape(n+1,n+1);F=k[:-1,:-1]&k[1:,:-1]&k[:-1,1:]&k[1:,1:];j,i=np.nonzero(F);a=j*(n+1)+i;Q=np.stack([a,a+1,a+n+2,a+n+1],1);cn=np.bincount(Q.ravel(),minlength=(n+1)**2);hz=np.where((cn>0)&(cn<4),np.minimum(hz,z)-.10,hz);u=np.unique(Q);r=np.zeros((n+1)**2,int);r[u]=np.arange(len(u));V=np.c_[P,hz][u];Q=r[Q]
        if not len(Q):return
        m=bpy.data.materials.new('season_snow');m.use_nodes=True;g=G(m.node_tree);b=g.N['Principled BSDF'];b.inputs['Base Color'].default_value=(.86,.89,.94,1);b.inputs['Roughness'].default_value=.62;b.inputs['Specular IOR Level'].default_value=.3;bu=g.N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;bu.inputs['Distance'].default_value=.02;g.K(g.noise(34.,5,.65),bu.inputs['Height']);g.K(bu.outputs[0],b.inputs['Normal'])
        nq=len(Q);D=dict(v=V,l=Q.ravel(),s=np.arange(nq)*4,n=np.full(nq,4),m=np.zeros(nq,'i4'),sm=np.ones(nq,bool));ob=bpy.data.objects.new('snow_blanket',mesh('snow_blanket',D,[m]));bpy.context.collection.objects.link(ob);print('snow blanket',nq,flush=True)
