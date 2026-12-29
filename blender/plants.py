"""Vegetation: every generator returns ONE object at the origin (trunk base at z=0) meant to be instanced (share the mesh data, rotate / scale freely).
Bark is real tubes grown by space colonisation or shoot by shoot, foliage is real leaf geometry with a colour attribute 'Col'."""
import bpy,math,os,time
import numpy as np
import kit
from kit import PLAIN,SIZE,TEX,B
PLACE=(0,0,0)
Z=np.array([0.,0.,1.])
# ------------------------------------------------------------------ textures and materials
SIZE['plant_bark']=.8;SIZE['plant_barkc']=.5
def _blur_noise(n,su,sv,rng):
    """periodic gaussian-filtered noise, correlation lengths in pixels, unit variance"""
    f=np.fft.fftfreq(n);w=np.exp(-2*(math.pi**2)*((f[None,:]*su)**2+(f[:,None]*sv)**2));a=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*w).real
    return (a-a.mean())/a.std()
def _save(path,a,q=93):
    h,w=a.shape[:2];im=bpy.data.images.new('tmp',w,h,alpha=a.shape[2]==4);buf=np.ones((h,w,4),np.float32);buf[...,:a.shape[2]]=np.clip(a,0,1)
    im.colorspace_settings.name='Non-Color' if path.endswith('_n.png') or path.endswith('_r.jpg') else 'sRGB'
    im.pixels.foreach_set(buf[::-1].ravel());im.filepath_raw=path;im.file_format='PNG' if path.endswith('png') else 'JPEG';im.save(quality=q);bpy.data.images.remove(im)
def bark_textures(name,seed,cu,cv,lo,hi,plate,strength,n=1024):
    """interlacing vertical ridges: stretched worley cells with warped borders"""
    rng=np.random.default_rng(seed);j=(np.stack(np.meshgrid(np.arange(cu),np.arange(cv)),-1).reshape(-1,2)+rng.uniform(.08,.92,(cu*cv,2)))/[cu,cv]
    wu=_blur_noise(n,24,46,rng)*.015+_blur_noise(n,6,22,rng)*.006;wv=_blur_noise(n,30,50,rng)*.03
    g=(np.arange(n)+.5)/n;U=g[None,:]+wu;V=g[:,None]+wv;F1=np.full((n,n),9.);F2=F1.copy()
    for p in j:
        du=(U-p[0]+.5)%1-.5;dv=(V-p[1]+.5)%1-.5;d=np.hypot(du*cu,dv*cv);m=d<F1;F2=np.where(m,F1,np.minimum(F2,d));F1=np.where(m,d,F1)
    crack=np.clip((F2-F1)/plate,0,1);ridge=np.sqrt(crack);fib=_blur_noise(n,1.3,16,rng);mid=_blur_noise(n,7,26,rng);fine=_blur_noise(n,.9,1.6,rng)
    split=np.clip(np.abs(_blur_noise(n,5,40,rng))/.16,0,1)
    h=ridge*(1-.35*(1-split)*crack)+.10*fib*ridge+.10*mid+.035*fine
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*strength;N=np.stack([-dx,-dy,np.ones_like(h)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    t=np.clip(h*.85,0,1.15)[...,None];c=np.array(lo)*(1-t)+np.array(hi)*t;c=c*(1+.10*fib[...,None]+.07*fine[...,None]+.08*_blur_noise(n,60,90,rng)[...,None]);moss=np.clip(_blur_noise(n,30,60,rng)-.9,0,1)[...,None]*.35;c=c*(1-moss)+np.array([.36,.39,.28])*moss
    _save(TEX+name+'_c.jpg',c);_save(TEX+name+'_n.png',N*.5+.5);_save(TEX+name+'_r.jpg',np.repeat((.95-.12*crack)[...,None],3,-1))
def _tex():
    if not os.path.exists(TEX+'plant_bark_r.jpg'): bark_textures('plant_bark',5,17,3,(.062,.054,.047),(.285,.255,.222),.42,8.)   # pagoda tree, ash, poplar, willow
    if not os.path.exists(TEX+'plant_barkc_r.jpg'): bark_textures('plant_barkc',9,17,7,(.08,.066,.058),(.30,.255,.22),.30,7.)    # cedar, juniper: smaller plates, browner
# name: linear base colour, roughness, translucent share
LEAF=dict(leaf_ash=((.053,.110,.023),.50,.45),leaf_poplar=((.049,.102,.024),.42,.40),leaf_cedar=((.058,.106,.062),.55,.18),leaf_juniper=((.036,.062,.024),.6,.16),leaf_ginkgo=((.20,.245,.022),.45,.48),
  leaf_willow=((.092,.155,.030),.45,.42),leaf_crab=((.050,.092,.022),.38,.38),leaf_box=((.050,.098,.020),.34,.30),leaf_shrub=((.055,.115,.024),.4,.4),leaf_grass=((.088,.158,.026),.42,.40),leaf_ivy=((.038,.098,.016),.55,.34))
for _k,(_c,_r,_t) in LEAF.items(): PLAIN[_k]=(_c,_r,0)
def leaf_mat(name):
    if name in kit._m: return kit._m[name]
    c,r,t=LEAF[name];m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];kit._m[name]=m;N=nt.nodes.new;L=nt.links.new
    at=N('ShaderNodeAttribute');at.attribute_name='Col';oi=N('ShaderNodeObjectInfo');hs=N('ShaderNodeHueSaturation');L(at.outputs['Color'],hs.inputs['Color'])
    h=N('ShaderNodeMapRange');h.inputs[3].default_value=.485;h.inputs[4].default_value=.512;L(oi.outputs['Random'],h.inputs[0]);L(h.outputs[0],hs.inputs['Hue'])
    mu=N('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=7.31;L(oi.outputs['Random'],mu.inputs[0]);fr=N('ShaderNodeMath');fr.operation='FRACT';L(mu.outputs[0],fr.inputs[0]);v=N('ShaderNodeMapRange');v.inputs[3].default_value=.86;v.inputs[4].default_value=1.14;L(fr.outputs[0],v.inputs[0]);L(v.outputs[0],hs.inputs['Value'])
    L(hs.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=r;b.inputs['Specular IOR Level'].default_value=.22 if name=='leaf_ivy' else .35
    # light coming through a leaf is yellower and more saturated than light coming off it
    tr=N('ShaderNodeBsdfTranslucent');tc=N('ShaderNodeVectorMath');tc.operation='MULTIPLY';tc.inputs[1].default_value=(1.75,1.70,.70);L(hs.outputs[0],tc.inputs[0]);L(tc.outputs[0],tr.inputs[0])
    mx=N('ShaderNodeMixShader');mx.inputs[0].default_value=t;L(b.outputs[0],mx.inputs[1]);L(tr.outputs[0],mx.inputs[2]);L(mx.outputs[0],out.inputs[0]);m.diffuse_color=(*c,1);return m
def get_mat(n): return leaf_mat(n) if n in LEAF else card_mat(n[5:]) if n.startswith('card_') else kit.mat(n)
# ------------------------------------------------------------------ array mesh
def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def rnd_unit(rng,n): return unit(rng.standard_normal((n,3)))
class Mesh:
    def __init__(s,name): s.name=name;s.v=[];s.f=[];s.c=[];s.uv=[];s.m=[];s.sm=[];s.mats=[];s.n=0;s.nr=[]
    def add(s,v,f,mat,col=None,uv=None,smooth=False,nrm=None):
        """v (n,3), f (m,3) triangles, col (n,3) linear, uv (n,2)"""
        if len(f)==0:return
        if mat not in s.mats:s.mats.append(mat)
        s.v.append(np.asarray(v,np.float32));s.f.append(np.asarray(f,np.int32)+s.n);s.c.append(np.ones((len(v),3),np.float32) if col is None else np.asarray(col,np.float32));s.uv.append(np.zeros((len(v),2),np.float32) if uv is None else np.asarray(uv,np.float32))
        s.m.append(np.full(len(f),s.mats.index(mat),np.int32));s.sm.append(np.full(len(f),smooth));s.nr.append(np.zeros((len(v),3),np.float32) if nrm is None else np.asarray(nrm,np.float32));s.n+=len(v)
    def tris(s): return sum(len(f) for f in s.f)
    def build(s,normals=False):
        if _LOD is not None and not normals:_LOD['ms']=s;return None
        v=np.concatenate(s.v);f=np.concatenate(s.f);me=bpy.data.meshes.new(s.name);nf=len(f)
        me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(nf*3);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(nf);me.polygons.foreach_set('loop_start',np.arange(0,nf*3,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(nf,3,np.int32))
        me.polygons.foreach_set('material_index',np.concatenate(s.m));me.polygons.foreach_set('use_smooth',np.concatenate(s.sm))
        for n in s.mats:me.materials.append(get_mat(n))
        u=me.uv_layers.new(name='UVMap');u.data.foreach_set('uv',np.concatenate(s.uv)[f.ravel()].ravel())
        a=me.color_attributes.new('Col','BYTE_COLOR','POINT');c=np.concatenate(s.c);a.data.foreach_set('color',np.concatenate([np.clip(c,0,1),np.ones((len(c),1),np.float32)],1).ravel())
        me.update()
        if normals:
            n=np.concatenate(s.nr);z=np.linalg.norm(n,axis=1)<1e-6
            if z.any():
                b=np.empty(len(v)*3,np.float32);me.vertex_normals.foreach_get('vector',b);n[z]=b.reshape(-1,3)[z]
            me.normals_split_custom_set_from_vertices(n.tolist())
        o=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(o);return o
# ------------------------------------------------------------------ noise, shoots, tubes
_LOD=None
class Fbm:
    """smooth random field: sum of random waves, about -1..1"""
    def __init__(s,rng,scale,octaves=3,waves=14,dim=3):
        k=[];a=[]
        for o in range(octaves): k.append(unit(rng.standard_normal((waves,dim)))*rng.uniform(.6,1.4,(waves,1))*2*math.pi/scale*2**o);a+=[.55**o]*waves
        s.k=np.concatenate(k);s.a=np.array(a);s.a/=np.sqrt((s.a**2).sum()/2);s.p=rng.uniform(0,6.283,len(s.a))
    def __call__(s,p): return (np.sin(p@s.k.T+s.p)*s.a).sum(-1)*.6
def grow(p0,d0,L,M,rng,trop=(0,0,0),wander=.12,curve=None):
    """N shoots as polylines of M points. trop: vector (or (N,3), or function of t) added per unit of t"""
    n=len(p0);P=np.empty((n,M,3));P[:,0]=p0;d=unit(d0);st=(np.broadcast_to(L,(n,))/(M-1))[:,None];w=rng.standard_normal((n,3))*wander
    for k in range(1,M):
        t=k/(M-1);tv=trop(t) if callable(trop) else np.asarray(trop,float);w=.6*w+.8*rng.standard_normal((n,3))*wander;d=unit(d+tv/(M-1)+w/math.sqrt(M));P[:,k]=P[:,k-1]+d*st
    return P
def sample(P,i,t):
    """point and tangent on shoots i at parameter t (0..1)"""
    M=P.shape[1];x=np.clip(t,0,.99999)*(M-1);k=x.astype(int);f=(x-k)[:,None];a=P[i,k];b=P[i,k+1];return a+(b-a)*f,unit(b-a)
def tubes(ms,P,R,sides,mat,col=None,uvsize=None,wrap=False,tweak=None,cap=False):
    """P (N,M,3), R (N,M) -> tapered tubes"""
    n,M=R.shape;uvsize=uvsize or SIZE[mat]
    if n==0:return
    if _LOD is not None:  # light version: only what still reads as wood, with few sides
        k=R.max(1)>_LOD['rmin'];P,R=P[k],R[k];n=len(P)
        if n==0:return
        q=np.unique(np.linspace(0,M-1,min(M,14 if sides>=16 else 6 if R.max()>.05 else 4)).astype(int));P,R=P[:,q],R[:,q];M=len(q);sides=9 if sides>=16 else 6 if R.max()>.06 else 4 if R.max()>.03 else 3
    T=np.empty_like(P);T[:,1:-1]=P[:,2:]-P[:,:-2];T[:,0]=P[:,1]-P[:,0];T[:,-1]=P[:,-1]-P[:,-2];T=unit(T)
    C=np.einsum('nmi,nmj->nij',T,T);_,e=np.linalg.eigh(C);ref=e[:,:,0][:,None,:];X=unit(ref-(ref*T).sum(-1,keepdims=True)*T);Y=np.cross(T,X)
    S=sides+1;a=np.arange(S)/sides*2*math.pi;ca,sa=np.cos(a),np.sin(a);r=R[:,:,None]*np.ones(S)
    seg=np.concatenate([np.zeros((n,1)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)],1)
    if tweak is not None:r=tweak(P,r,np.broadcast_to(a,r.shape))
    V=P[:,:,None]+X[:,:,None]*(ca[None,None,:,None]*r[...,None])+Y[:,:,None]*(sa[None,None,:,None]*r[...,None])
    ci=2*math.pi*R.max(1)/uvsize;ci=np.maximum(1,np.round(ci)) if wrap else ci
    uv=np.empty((n,M,S,2));uv[...,0]=ci[:,None,None]*a/(2*math.pi)+np.arange(n)[:,None,None]*.37;uv[...,1]=(seg/uvsize+np.arange(n)[:,None]*.61)[:,:,None]
    k=np.arange(sides);j=np.arange(M-1)[:,None];q=np.arange(n)[:,None,None]*(M*S);A=q+j*S+k
    F=np.stack([np.stack([A,A+1,A+S+1],-1),np.stack([A,A+S+1,A+S],-1)],-2).reshape(-1,3)
    ms.add(V.reshape(-1,3),F,mat,None if col is None else np.broadcast_to(col,(n*M*S,3)),uv.reshape(-1,2),True)
# ------------------------------------------------------------------ leaves
def frame(d,up):
    d=unit(d);s=unit(np.cross(d,up));return d,s,np.cross(s,d)
# templates: rows of (along, right, up); triangles wind so the upper side faces 'up'
KITE=(np.array([[0,0,0],[.42,.5,.10],[1,0,0],[.42,-.5,.10]]),np.array([[0,1,2],[0,2,3]]))
LENS=(np.array([[0,0,0],[.28,.46,.10],[.66,.38,.08],[1,0,0],[.66,-.38,.08],[.28,-.46,.10]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]]))
FAN=(np.array([[0,0,0],[.62,.62,.10],[.96,.30,.02],[.80,0,.04],[.98,-.28,.02],[.60,-.62,.10]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]]))
TRI=(np.array([[0,.5,0],[1,0,0],[0,-.5,0]]),np.array([[0,1,2]]))
IVY=(np.array([[.0,0,0],[-.13,.27,.02],[.40,.54,-.03],[.50,.22,.05],[1,0,-.05],[.50,-.22,.05],[.40,-.54,-.03],[-.13,-.27,.02]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5],[0,5,6],[0,6,7]]))
_c=[(-.10,.13,.01),(-.13,.30,.0),(.10,.42,-.01),(.38,.56,-.06),(.40,.38,.02),(.47,.20,.06),(.72,.20,.03)]
IVYHI=(np.array([[0,0,0],[.5,0,.0],*_c,[1.05,0,-.07],*[(a,-b,z) for a,b,z in _c[::-1]]]),np.array([[0,2,3],[0,3,4],[0,4,7],[4,5,6],[4,6,7],[0,7,1],[1,7,8],[1,8,9],[1,9,10],[1,10,11],[0,1,11],[0,11,14],[11,12,14],[12,13,14],[0,14,15],[0,15,16]]))
OVATE=(np.array([[.04,.42,.03],[1,0,0],[.30,-.55,.03]]),np.array([[0,1,2]]))
def cumk(c): return np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c)
def fringe(ms,P,ls,b,h,rows,mat,col,rng,flat=1.,slant=.75,base=.55,tip=1.15,up=None,rowjit=.35,taper=.35,sag=0.):
    """needle shoots: rows of saw teeth (one triangle each) whose bases touch along the stem, solid at the stem and spiky at the rim.
    P (N,M,3), ls lengths, b tooth base, h tooth length, col (N,3)"""
    c=np.maximum(2,np.round(ls/b)).astype(int);i=np.repeat(np.arange(len(P)),c);k=cumk(c);t=(k+.5)/c[i];o,td=sample(P,i,t);d,s,u=frame(td,Z if up is None else up[i]);n=len(o);bb=(ls/c)[i][:,None]*.62;R=np.array(rows)
    a=(R[None]+rng.normal(0,rowjit,(n,len(R))));sd=s[:,None]*np.cos(a)[...,None]+u[:,None]*(np.sin(a)*flat)[...,None];hh=h*rng.uniform(.65,1.25,(n,len(R)))*(1-taper*t[:,None]**3);sl=slant*rng.uniform(.6,1.5,(n,len(R)))
    ap=o[:,None]+(unit(sd+d[:,None]*sl[...,None])*hh[...,None])-Z*sag*hh[...,None];q=len(R);sh=rng.uniform(-.5,.5,(n,q,1))*bb[:,None];v0=o[:,None]-d[:,None]*bb[:,None]+d[:,None]*sh;v1=o[:,None]+d[:,None]*bb[:,None]+d[:,None]*sh
    if _LOD is not None:_LOD['o'].append(o);_LOD['c'].append(col[i]);_LOD['mat']=mat;return
    V=np.stack([v0,v1,ap],2).reshape(-1,3);cc=col[i][:,None,None]*np.array([base,base,tip])[None,None,:,None]*np.exp(rng.standard_normal((n,q,1,1))*.16);ms.add(V,np.arange(len(V)).reshape(-1,3),mat,np.clip(np.broadcast_to(cc,(n,q,3,3)).reshape(-1,3),.001,1))
def leaves(ms,o,d,up,L,W,tpl,mat,col,droop=.15,fold=1.,nrm=None,smooth=False):
    """o (n,3), d direction, up approximate upper side, L length, W width; col (n,3)"""
    if _LOD is not None:_LOD['o'].append(np.asarray(o));_LOD['c'].append(np.asarray(col));_LOD['mat']=mat;return
    n=len(o);d,s,u=frame(d,up);T,F=tpl;L=np.broadcast_to(L,(n,))[:,None];W=np.broadcast_to(W,(n,))[:,None];fo=np.broadcast_to(fold,(n,))[:,None];dr=np.broadcast_to(droop,(n,))[:,None]
    V=o[:,None]+d[:,None]*(T[None,:,0]*L)[...,None]+s[:,None]*(T[None,:,1]*W)[...,None]+u[:,None]*(T[None,:,2]*W*fo-dr*L*T[None,:,0]**2)[...,None]
    k=len(T);ms.add(V.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*k).reshape(-1,3),mat,np.repeat(col,k,0),np.tile(T[:,:2]+[0,.5],(n,1)),smooth,None if nrm is None else np.repeat(nrm,k,0))
def tint(rng,name,n,val=.22,hue=.18,yellow=0.):
    """per-leaf colour: brightness, drift between blue-green and yellow-green, a few yellowed ones"""
    c=np.array(LEAF[name][0]) if isinstance(name,str) else np.array(name);b=np.exp(rng.standard_normal((n,1))*val);h=rng.standard_normal((n,1))*hue;a=c*b*np.concatenate([1+h*1.3,1+h*.35,1-h*.8],1)
    if yellow:
        m=rng.random(n)<yellow;a[m]=np.array([.20,.17,.03])*b[m]
    return np.clip(a,.002,.6)
def compound(ms,o,d,up,L,rng,mat,col,pairs=5,leaflet=(.38,.20),rachis=True,ang=62,tpl=None):
    """pinnate leaves: 'pairs' of leaflets plus the end one, each a folded kite"""
    n=len(o);d,s,u=frame(d,up);K=2*pairs+1;L=np.broadcast_to(L,(n,));a=np.concatenate([np.repeat(np.linspace(.30,.90,pairs),2),[.97]]);sg=np.concatenate([np.tile([1,-1],pairs),[0]])
    dr=rng.uniform(.15,.55,n)[:,None]*L[:,None];x=a[None]*L[:,None];pos=o[:,None]+d[:,None]*x[...,None]-u[:,None]*(dr*a**2)[...,None]
    td=unit(d[:,None]-u[:,None]*(2*dr*a/L[:,None])[...,None]);tu=np.cross(np.broadcast_to(s[:,None],td.shape),td)
    an=np.radians(ang+rng.normal(0,9,(n,K)))*sg;ld=td*np.cos(an)[...,None]+s[:,None]*np.sin(an)[...,None]-tu*(np.abs(sg)*rng.normal(.22,.2,(n,K)))[...,None]
    lu=tu+s[:,None]*(rng.normal(0,.28,(n,K)))[...,None]+td*rng.normal(0,.22,(n,K))[...,None]
    sz=(np.array([.80]*2+[.95]*2+[1.]*max(2*pairs-4,0)+[1.05])[:K])*rng.uniform(.82,1.15,(n,K))*L[:,None];keep=(rng.random((n,K))>.05).ravel()
    lc=(np.repeat(col[:,None],K,1)*np.exp(rng.standard_normal((n,K,1))*.09)).reshape(-1,3)
    leaves(ms,pos.reshape(-1,3)[keep],ld.reshape(-1,3)[keep],lu.reshape(-1,3)[keep],(sz*leaflet[0]).ravel()[keep],(sz*leaflet[1]).ravel()[keep],tpl or KITE,mat,lc[keep],.12,rng.uniform(.4,2.,keep.sum()))
    if rachis: leaves(ms,o,d,s,L,.005,TRI,mat,col*np.array([1.2,.9,.8]),dr[:,0]/L*0,0)
# ------------------------------------------------------------------ space colonisation skeleton
class Skel:
    def __init__(s): s.p=[];s.par=[]
    def chain(s,pts,parent):
        for q in pts: s.p.append(np.asarray(q,float));s.par.append(parent);parent=len(s.p)-1
        return parent
def colonise(sk,att,rng,D=.24,di=3.5,dk=.55,inertia=.45,jitter=.18,trop=None,maxit=260,start=0,maxkids=3,block=()):
    cap=60000;P=np.empty((cap,3));n=len(sk.p);P[:n]=sk.p;par=list(sk.par);dirs=np.zeros((cap,3));dirs[:n]=Z
    for i in range(n):
        if par[i]>=0:dirs[i]=unit(P[i]-P[par[i]])
    kids=np.zeros(cap,int);kids[list(block)]=99;A=att.copy();nd=np.full(len(A),1e9);ni=np.zeros(len(A),int)
    def near(a,b):
        nonlocal nd,ni
        for c in range(a,b,400):
            q=P[c:min(b,c+400)];d2=((A[:,None]-q[None])**2).sum(-1);k=d2.argmin(1);m=d2[np.arange(len(A)),k];w=m<nd;nd=np.where(w,m,nd);ni=np.where(w,c+k,ni)
    near(start,n)
    for it in range(maxit):
        if len(A)==0:break
        act=nd<di*di
        if not act.any():break
        ids,inv=np.unique(ni[act],return_inverse=True);v=np.zeros((len(ids),3));np.add.at(v,inv,unit(A[act]-P[ni[act]]));v=unit(v)
        ok=kids[ids]<maxkids;ids,v=ids[ok],v[ok]
        if len(ids)==0:break
        fresh=(kids[ids]==0)[:,None];v=unit(v+dirs[ids]*inertia*np.where(fresh,1,.2)+rng.standard_normal(v.shape)*jitter+(0 if trop is None else trop(P[ids])));m=len(ids)
        if n+m>cap:break
        P[n:n+m]=P[ids]+v*D;dirs[n:n+m]=v;par+=ids.tolist();np.add.at(kids,ids,1);near(n,n+m);n+=m;k=nd>dk*dk;A,nd,ni=A[k],nd[k],ni[k]
    sk.p=P[:n].copy();sk.par=np.array(par);sk.dir=dirs[:n];return sk
def prune(sk,fn):
    """drop side branches for which fn(node, parent, tips) is true, with everything on them"""
    n=len(sk.p);par=sk.par;kc=np.bincount(par[par>=0],minlength=n);tips=(kc==0).astype(float)
    for i in range(n-1,0,-1):
        if par[i]>=0:tips[par[i]]+=tips[i]
    dead=np.zeros(n,bool)
    for i in range(1,n):
        q=par[i];dead[i]=dead[q] or (kc[q]>1 and tips[i]<tips[q]*.5 and fn(i,q,tips[i]))
    new=np.cumsum(~dead)-1;k=~dead;sk.p=sk.p[k];sk.dir=sk.dir[k];pp=par[k];sk.par=np.where(pp>=0,new[pp],-1);return sk
def radii(sk,rtip,rbase):
    """pipe model r^e = sum of children r^e; the exponent is solved so that the trunk gets rbase (about 2, da Vinci's rule)"""
    n=len(sk.p);par=sk.par;cnt=np.zeros(n)
    kids=np.bincount(par[par>=0],minlength=n);cnt[kids==0]=1.
    for i in range(n-1,0,-1):
        if par[i]>=0:cnt[par[i]]+=cnt[i]
    e=math.log(cnt[0])/math.log(rbase/rtip);sk.r=rtip*cnt**(1/e);sk.kids=kids;sk.e=e
    dep=np.zeros(n)  # longest way to a tip, in nodes
    for i in range(n-1,0,-1):
        if par[i]>=0:dep[par[i]]=max(dep[par[i]],dep[i]+1)
    sk.dep=dep;sk.r*=1+.0*dep;return sk
def chains(sk):
    n=len(sk.p);ch=[[] for _ in range(n)]
    for i in range(1,n):
        if sk.par[i]>=0:ch[sk.par[i]].append(i)
    out=[];stack=[(0,-1)]
    while stack:
        i,p=stack.pop();c=[] if p<0 else [p];c.append(i)
        while ch[i]:
            k=sorted(ch[i],key=lambda q:(-sk.r[q],-sk.dep[q]));stack+=[(q,i) for q in k[1:]];i=k[0];c.append(i)
        out.append(c)
    return out
def smooth_nodes(sk,it=2,w=.5):
    """relax nodes along their chains so limbs curve instead of zigzagging"""
    n=len(sk.p);par=sk.par;ch=np.full(n,-1);
    for i in range(n-1,0,-1):
        q=par[i]
        if q>=0 and (ch[q]<0 or sk.r[i]>sk.r[ch[q]]):ch[q]=i
    ok=(par>=0)&(ch>=0)
    for _ in range(it): m=(sk.p[par[ok]]+sk.p[ch[ok]])/2;sk.p[ok]+=(m-sk.p[ok])*w
def flare(rng,h=.30,amt=.75,lobes=5):
    ph=rng.uniform(0,6.28,4)
    def f(P,r,a):
        z=np.clip(P[...,2],0,None)[...,None];b=.5+.5*np.sin(a*lobes+ph[0]+.5*np.sin(a+ph[1]));k=np.exp(-z/h);k2=np.exp(-z/(h*5))
        return r*(1+amt*k*(.35+.9*b)+.10*k2*np.sin(a*lobes+ph[0])+.035*np.sin(a*3+ph[2]+z*2.1)+.03*np.sin(a*2+z*5+ph[3]))
    return f
def skin(ms,sk,rng,mat,rmin=0.,sidef=1.,fl=None,step=1.,tiptaper=True):
    """bark for all chains of a skeleton, grouped by size so numpy does the work"""
    G={}
    for q,c in enumerate(chains(sk)):
        if q>0 and sk.par[c[0]]>=0:c=[sk.par[c[0]]]+c
        p=sk.p[c];r=sk.r[c].copy()
        if q>0:  # a side limb starts well inside its parent and swells to a collar where it comes out
            k=min(2,len(r)-1);r[:k]=np.minimum(r[:k],r[k]*1.22);r[0]*=.45
        if tiptaper:r[-1]*=.35
        if len(r)>4:r[1:-1]=np.convolve(r,[.25,.5,.25],'valid')
        rm=r.max()
        if rm<rmin:continue
        l=np.linalg.norm(np.diff(p,axis=0),axis=1);s=np.concatenate([[0],l.cumsum()]);sides=20 if rm>.16 else 12 if rm>.08 else 8 if rm>.035 else 5 if rm>.014 else 3
        ds=(.16 if rm>.08 else .26 if rm>.03 else .34 if rm>.012 else .5)*step;M=max(3,int(np.ceil(s[-1]/ds))+1);M=min([m for m in(3,4,5,6,8,10,13,17,22,28,36,48,64,96) if m>=M] or [96])
        t=np.linspace(0,s[-1],M)
        if q==0: t=s[-1]*np.linspace(0,1,M)**1.15
        G.setdefault((max(3,int(sides*sidef)),M,q==0),[]).append(np.column_stack([np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1]),np.interp(t,s,p[:,2]),np.interp(t,s,r)]))
    for (sd,M,tr),L in sorted(G.items(),key=lambda x:-x[0][0]):
        a=np.stack(L);tubes(ms,a[...,:3],a[...,3],sd,mat,wrap=sd>=8*sidef,tweak=fl if tr else None)
def lobes(rng,n,cen,rad,zmin=-.4,rr=(.26,.40)):
    """foliage masses spread evenly over a crown ellipsoid"""
    L=[]
    for _ in range(n):
        q=rnd_unit(rng,60);q=q[q[:,2]>zmin][:24]
        if L: d=np.linalg.norm(q[:,None]-np.array(L)[None],axis=2).min(1);q=q[d.argmax()]
        else:q=q[0]
        L.append(q)
    L=np.array(L);s=rng.uniform(*rr,n)*rng.choice([.8,1,1.15],n);keep=rng.random(n)>.10;L,s=L[keep],s[keep];n=len(s);far=rng.uniform(.74,1.10,n)*(1+.10*L@unit(rng.standard_normal(3)));return np.array(cen)+L*np.array(rad)*((1-s*.85)*far)[:,None],s*np.mean(rad)
def in_lobes(rng,c,r,n,flat=.72,shell=.55):
    w=r**2.4;i=rng.choice(len(r),n,p=w/w.sum());u=rnd_unit(rng,n);u[:,2]=np.where(u[:,2]<0,u[:,2]*.7,u[:,2]);return c[i]+u*(r[i]*(1-shell*rng.random(n)**1.6))[:,None]*[1,1,flat],i
def twig_sites(sk,rng,n,rmax,wt=None,pw=.8):
    """places on thin wood for leafy twigs: more at the tips"""
    k=np.where((sk.r<rmax)&(sk.par>=0))[0];w=1/(1+sk.dep[k])**pw
    if wt is not None:w=w*wt(sk.p[k])
    i=rng.choice(k,n,p=w/w.sum());f=rng.random((n,1));return sk.p[i]*(1-f)+sk.p[sk.par[i]]*f,sk.dir[i],i
# ------------------------------------------------------------------ species
def pinnate(ms,Pt,rng,budget,mat,out,near,L=(.21,.29),live=.95,pairs=5,col=None,yellow=.0012):
    """compound leaves with small leaflets on every twig, filling a triangle budget: modelled folded leaflets low down where people look, single-triangle leaflets above"""
    n=len(Pt);K=max(3,round(budget/(n*live*((2*pairs+1)*1.0))));i,p,tt,side=along(Pt,rng,K,.05,live,.03,2.4);N=len(i);side=side*np.array([1,1,.6])
    ld=unit(tt*rng.uniform(.3,.9,(N,1))+side+out(p)*.25-Z*rng.uniform(0,.55,(N,1)));up=unit(Z+out(p)*.35+rng.standard_normal((N,3))*.50);c=patchy(rng,p,tint(rng,mat,N,.17,.10,yellow),2.4,.17);lo=(near(p)|(rng.random(N)<.02));l=rng.uniform(*L,N)
    for k,t in((lo,KITE),(~lo,OVATE)):
        if k.any():compound(ms,p[k],ld[k],up[k],l[k],rng,mat,c[k],pairs,(.215,.098) if t is KITE else (.225,.172),False,64,t)
def ash(seed=0,H=None,R=None):
    """pagoda tree / ash of the great lawn"""
    rng=np.random.default_rng(100+seed);_tex();H=H or rng.uniform(11.5,14.);R=R or H*rng.uniform(.45,.50);rt=rng.uniform(.235,.275);ms=Mesh(f'ash{seed}');sk=Skel();D=.24
    zf=rng.uniform(2.3,3.1);az=rng.uniform(0,6.28);lean=rng.uniform(.04,.16)*np.array([math.cos(az),math.sin(az),0]);tz=np.arange(-.15,zf+.01,D);ph=rng.uniform(0,6,2)
    T=[np.array([lean[0]*z+.09*math.sin(z*1.3+ph[0])*min(z,1),lean[1]*z+.09*math.sin(z*1.1+ph[1])*min(z,1),z]) for z in tz];top=sk.chain(T,-1);block=list(range(len(T)-1))
    # three to five thick sinuous main limbs leaving at different heights; their lower part stays clean
    nl=rng.integers(3,5);a0=rng.uniform(0,6.28)
    for k in range(nl):
        a=a0+k*2*math.pi/nl+rng.normal(0,.25);el=math.radians(rng.uniform(44,60) if k else 72);d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]);n0=top-int(rng.integers(0,3))*(k>0);L=rng.uniform(2.8,4.4);M=int(L/D);w=rng.uniform(0,6.28);side=np.array([-math.sin(a),math.cos(a),0])
        P=grow(sk.p[n0][None],d[None],L,M+1,rng,trop=lambda t:side*1.6*math.cos(w+t*7.5)+Z*.7*math.sin(w+t*6)+np.array([math.cos(a),math.sin(a),0])*.35,wander=.12)[0];e=len(sk.p);sk.chain(P[1:],n0);block+=range(e,e+int(M*.62))
    cen=T[-1]*[1,1,0]+[lean[0]*4,lean[1]*4,zf+(H-zf)*.50];rad=np.array([R*rng.uniform(.94,1.08),R*rng.uniform(.94,1.08),(H-zf)*.52])
    # flat foliage clouds one above the other, with air between them
    c,r=lobes(rng,int(rng.integers(40,48)),cen,rad,-.70,(.22,.34));A,_=in_lobes(rng,c,r,5200,.55,.8);A=np.concatenate([A,cen+rnd_unit(rng,1100)*rng.random((1100,1))**.5*rad*.88]);A=A[A[:,2]>2.5+rng.random(len(A))];out=lambda p:unit((p-cen)*[1,1,.6])
    colonise(sk,A,rng,D=D,di=4.5,dk=.46,inertia=.6,jitter=.30,trop=lambda p:np.stack([0*p[:,0],0*p[:,0],np.where(np.linalg.norm((p-cen)[:,:2],axis=1)>R*.62,-.10,.08)],1),start=len(T)-1,block=block)
    prune(sk,lambda i,q,t:sk.p[q][2]<zf+2.2 and t<30);radii(sk,.0068,rt);smooth_nodes(sk,3);skin(ms,sk,rng,'plant_bark',fl=flare(rng))
    n=int((590000-ms.tris())/(12+11*.95*11*1.0));cl=Fbm(rng,2.1,2);o,pd,_=twig_sites(sk,rng,n,.0185,lambda p:np.clip(np.linalg.norm((p-cen)/rad,axis=1)-.18,.04,1)**1.1*np.clip(.60+cl(p*[1,1,1.7])*1.0,.10,1.4),.62);q=out(o);Pt=grow(o,unit(pd*.7+q*.5+rnd_unit(rng,n)*.8*[1,1,.6]+Z*.05),rng.uniform(.35,.95,n),4,rng,trop=(0,0,-.60),wander=.25)
    tubes(ms,Pt[:,[0,1,3]],np.array([.0036,.0028,.0011])*np.ones((n,1)),3,'plant_bark')
    pinnate(ms,Pt,rng,592000-ms.tris(),'leaf_ash',out,lambda p:p[:,2]<zf+2.2);return ms.build()
def broadleaf(name,seed,H,R,rt,zf,barkm,fork,rad_z=.5,lob=(26,.22,.36),att=(3000,400),D=.26,dk=.58,upw=.1,trunk_wave=.06,tip=.0048,zmin=-.4,zlow=2.4,leader=False,lean=.03):
    """trunk, main limbs and colonised crown for a single-stemmed broadleaf tree; returns what the leaf step needs"""
    rng=np.random.default_rng(seed);_tex();ms=Mesh(name);sk=Skel();az=rng.uniform(0,6.28);ln=lean*np.array([math.cos(az),math.sin(az)]);ph=rng.uniform(0,6,2);top=H*.86 if leader else zf
    T=[np.array([ln[0]*z+trunk_wave*math.sin(z*1.0+ph[0])*min(z,1),ln[1]*z+trunk_wave*math.sin(z*.9+ph[1])*min(z,1),z]) for z in np.arange(-.15,top+.01,D)];tp=sk.chain(T,-1);base=[i for i in range(len(T)) if T[i][2]>zf-.4]
    nl,emin,emax,lmin,lmax=fork;a=rng.uniform(0,6.28)
    for k in range(nl):
        a+=2.4 if leader else 2*math.pi/nl;aa=a+rng.normal(0,.25);n0=base[int((k+.5)/nl*len(base)*.95)] if leader else base[-1-int(rng.integers(0,min(3,len(base))))];f=(T[n0][2]-zf)/max(H-zf,1);el=math.radians(rng.uniform(emin,emax)+12*f);d=np.array([math.cos(aa)*math.cos(el),math.sin(aa)*math.cos(el),math.sin(el)]);L=rng.uniform(lmin,lmax)*(1-.7*f);M=max(3,int(L/D));sk.chain(grow(sk.p[n0][None],d[None],L,M+1,rng,trop=(0,0,.25 if leader else 0),wander=.28)[0][1:],n0)
    cen=np.array([ln[0]*H*.6,ln[1]*H*.6,zf+(H-zf)*.52]);rad=np.array([R*rng.uniform(.93,1.07),R*rng.uniform(.93,1.07),(H-zf)*rad_z])
    c,r=lobes(rng,lob[0],cen,rad,zmin,lob[1:]);A,_=in_lobes(rng,c,r,att[0]);A=np.concatenate([A,cen+rnd_unit(rng,att[1])*rng.random((att[1],1))**.5*rad*.75]);A=A[A[:,2]>zlow+.8*rng.random(len(A))]
    colonise(sk,A,rng,D=D,di=4.2,dk=dk,inertia=.55,jitter=.2,trop=lambda p:np.array([0,0,upw]),start=max(0,base[0]-2));radii(sk,tip,rt);smooth_nodes(sk,4);skin(ms,sk,rng,barkm,fl=flare(rng))
    return rng,ms,sk,cen,rad,(lambda p:unit((p-cen)*[1,1,.6]))
def twigs(ms,sk,rng,n,rmax,cen,rad,out,L,barkm,trop=(0,0,-.3),mix=(.7,.55,.65,.12),inner=.25,r0=.0036,M=4,wander=.25):
    o,pd,_=twig_sites(sk,rng,n,rmax,lambda p:np.clip(np.linalg.norm((p-cen)/rad,axis=1)-inner,.03,1)**1.5);a,b,c,u=mix;P=grow(o,unit(pd*a+out(o)*b+rnd_unit(rng,n)*c+Z*u),rng.uniform(*L,n),M,rng,trop=trop,wander=wander);tubes(ms,P,np.linspace(r0,r0*.3,M)*np.ones((n,1)),3,barkm);return P
def along(P,rng,K,t0=.12,live=.95,jit=.05,ang=2.4):
    """K leaf stations on every live twig: twig index, position, tangent, side vector in spiral order"""
    n=len(P);liv=np.where(rng.random(n)<live)[0];i=np.repeat(liv,K);k=np.tile(np.arange(K),len(liv));t=t0+(1-t0)*k/max(K-1,1)+rng.normal(0,jit,len(i));p,tt=sample(P,i,t);roll=k*ang+np.repeat(rng.uniform(0,6.28,len(liv)),K)+rng.normal(0,.3,len(i))
    d,s,u=frame(tt,np.where(np.abs(tt[:,2:])>.9,[[1,0,0]],[[0,0,1]]));return i,p,tt,s*np.cos(roll)[:,None]+u*np.sin(roll)[:,None]
def patchy(rng,p,col,scale=2.6,a=.16):
    g=Fbm(rng,scale,2)(p)[:,None];return np.clip(col*(1+a*g)*np.concatenate([1+.75*a*g,np.ones_like(g),1-.75*a*g],1),.002,1)
def poplar(seed=0):
    """tall background broadleaf (poplar / plane), dense dark crown made of big foliage masses"""
    r=np.random.default_rng(200+seed);H=r.uniform(16.5,19.5);rng,ms,sk,cen,rad,out=broadleaf(f'poplar{seed}',210+seed,H,H*r.uniform(.27,.31),r.uniform(.24,.29),r.uniform(2.5,3.2),'plant_bark',(14,28,54,1.6,3.8),.55,(60,.19,.32),(5200,500),D=.32,dk=.60,upw=.14,leader=True,zmin=-.92,zlow=2.0)
    P=twigs(ms,sk,rng,6200,.016,cen,rad,out,(.3,.95),'plant_bark',inner=.30,M=3);i,p,tt,sd=along(P,rng,int((338000-ms.tris())/2/6200/.95));N=len(p)
    d=unit(tt*.5+sd*.9+out(p)*.3-Z*rng.uniform(.0,.9,(N,1)));up=unit(Z*.8+out(p)*.7+rng.standard_normal((N,3))*.35);L=rng.uniform(.11,.18,N);col=patchy(rng,p,tint(rng,'leaf_poplar',N,.18,.12,.004),3)
    leaves(ms,p+d*.04,d,up,L,L*rng.uniform(.78,.95,N),KITE,'leaf_poplar',col,.16,rng.uniform(.3,1.6,N));return ms.build()
def ginkgo(seed=0):
    r=np.random.default_rng(300+seed);H=r.uniform(8.4,9.6);rng,ms,sk,cen,rad,out=broadleaf(f'ginkgo{seed}',310+seed,H,H*r.uniform(.25,.29),.125,2.1,'plant_bark',(18,24,48,1.2,2.8),.55,(46,.17,.28),(2400,150),D=.22,dk=.46,upw=.22,leader=True,zmin=-.8,zlow=1.8,trunk_wave=.03,lean=.01)
    P=twigs(ms,sk,rng,2700,.014,cen,rad,out,(.25,.7),'plant_bark',trop=(0,0,.25),mix=(.9,.5,.4,.3));i,p,tt,_=along(P,rng,7,t0=.05);N=len(p)
    q=np.repeat(np.arange(N),4);n=len(q);a=rnd_unit(rng,n);d=unit(a*.9+tt[q]*.35+out(p[q])*.35-Z*.25);up=unit(Z+out(p[q])*.6+rng.standard_normal((n,3))*.45);L=rng.uniform(.06,.092,n)
    leaves(ms,p[q]+d*.035,d,up,L,L*rng.uniform(1.,1.25,n),FAN,'leaf_ginkgo',patchy(rng,p[q],tint(rng,'leaf_ginkgo',n,.13,.10,.05),2),.2,rng.uniform(-.3,1.8,n));return ms.build()
def willow(seed=0):
    """weeping willow for the canal bank: long hanging shoots"""
    r=np.random.default_rng(400+seed);H=r.uniform(9.5,11.5);rng,ms,sk,cen,rad,out=broadleaf(f'willow{seed}',410+seed,H,H*r.uniform(.38,.43),r.uniform(.24,.30),2.6,'plant_bark',(4,48,66,2.,3.4),.50,(24,.22,.36),(1900,300),D=.28,dk=.62,upw=.10,zmin=-.12,zlow=H*.38,lean=.05)
    n=2300;o,pd,_=twig_sites(sk,rng,n,.02,lambda p:np.clip(np.linalg.norm((p-cen)/rad,axis=1)-.3,.03,1)**1.2);L=np.minimum(rng.uniform(1.2,4.6,n),np.maximum(o[:,2]-rng.uniform(.9,2.6,n),.7));sw=rng.normal(0,.25,(n,3))*[1,1,0]
    P=grow(o,unit(pd*.6+out(o)*.8+Z*.25+rnd_unit(rng,n)*.3),L,10,rng,trop=lambda t:np.array([0,0,-7. if t<.6 else -9.])+sw,wander=.10);tubes(ms,P,np.linspace(.0042,.0012,10)*np.ones((n,1)),3,'plant_bark')
    K=62;i,p,tt,sd=along(P,rng,K,t0=.05,live=.98,jit=.004,ang=2.6);k=rng.random(len(p))<L[i]/4.2+.12;i,p,tt,sd=i[k],p[k],tt[k],sd[k];N=len(p)
    d=unit(tt*rng.uniform(.7,1.3,(N,1))+sd*.75-Z*.35);up=unit(sd+Z*.5+rng.standard_normal((N,3))*.3);l=rng.uniform(.085,.145,N);tc=np.repeat(np.exp(rng.standard_normal((n,1))*.10),1,1)[i]
    leaves(ms,p,d,up,l,l*rng.uniform(.17,.24,N),KITE,'leaf_willow',patchy(rng,p,tint(rng,'leaf_willow',N,.14,.12,.012)*tc,2.5),.12,1.2);return ms.build()
def crabapple(seed=0):
    r=np.random.default_rng(500+seed);H=r.uniform(3.7,4.5);rng,ms,sk,cen,rad,out=broadleaf(f'crabapple{seed}',510+seed,H,H*r.uniform(.42,.48),.068,.75,'plant_bark',(5,40,66,.7,1.5),.52,(20,.24,.38),(1500,200),D=.13,dk=.27,upw=.12,trunk_wave=.05,tip=.0034,zmin=-.55,zlow=.7,lean=.05)
    P=twigs(ms,sk,rng,1900,.010,cen,rad,out,(.12,.38),'plant_bark',trop=(0,0,.15),r0=.0028);i,p,tt,sd=along(P,rng,12,t0=.05);N=len(p);d=unit(tt*.6+sd*.9+out(p)*.25-Z*rng.uniform(-.1,.5,(N,1)));up=unit(Z+out(p)*.6+rng.standard_normal((N,3))*.3);L=rng.uniform(.05,.088,N)
    leaves(ms,p+d*.015,d,up,L,L*rng.uniform(.46,.6,N),LENS,'leaf_crab',patchy(rng,p,tint(rng,'leaf_crab',N,.17,.14,.008),1.2),.18,rng.uniform(.3,1.8,N));return ms.build()
# ------------------------------------------------------------------ conifers
def cedar(seed=0,H=None):
    """Cedrus deodara: long level tiers with drooping tips, every limb carrying a dense mat of needle shoots, irregular nodding top"""
    rng=np.random.default_rng(600+seed);_tex();H=H or rng.uniform(13.4,14.8);ms=Mesh(f'cedar{seed}');rt=.23;M=26;z=np.linspace(-.15,H,M);ph=rng.uniform(0,6,2);bend=np.clip((z/H-.92)/.08,0,1)**2*.45
    T=np.stack([.06*np.sin(z*.7+ph[0])*(z>0)+bend,.06*np.sin(z*.6+ph[1])*(z>0),z-bend*.4],1)[None];tr=(rt*(1-np.clip(z/H,0,1))**.85+.012);tubes(ms,T,tr[None],18,'plant_barkc',wrap=True,tweak=flare(rng,.25,.6))
    # limbs come in loose tiers; long ones make the shelves, short ones fill in behind them
    zb=[];q=1.55
    while q<H-.3: zb.append(q);q+=rng.uniform(.075,.17)*(1.2-.55*q/H)
    zb=np.array(zb);n=len(zb);f=zb/H;az=np.arange(n)*2.39996+rng.normal(0,.35,n);Rm=H*rng.uniform(.42,.45);per=rng.uniform(1.25,1.5);tier=(.5+.5*np.sin(zb*2*math.pi/per+rng.uniform(0,6)))**.7;prof=Rm*np.interp(f,[.10,.2,.35,.5,.65,.8,.9,.96,1],[.90,1.,.90,.74,.56,.38,.25,.14,.05])
    big=rng.random(n)<.35+.35*tier;L=prof*np.where(big,rng.uniform(.84,1.12,n),rng.uniform(.38,.72,n))*np.where((f>.7)&(rng.random(n)<.22),1.45,1)+.20;el=np.radians(np.interp(f,[0,.3,.6,.85,1],[6,11,20,34,58])+rng.normal(0,5,n));d=np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],1)
    p0,_=sample(T,np.zeros(n,int),(zb+.15)/(H+.15));mb=16;dro=(np.interp(f,[0,.6,1],[.62,.85,1.2])*rng.uniform(.7,1.25,n))[:,None];Pb=grow(p0,d,L,mb,rng,trop=lambda t:Z*(.05 if t<.3 else -.55 if t<.75 else -1.7)*dro,wander=.10);t=np.linspace(0,1,mb);rb=np.clip(.0105*L,.009,.056)[:,None]*(1-t)**.8+.004;tubes(ms,Pb,rb,6,'plant_barkc')
    # flat sprays left and right of each limb
    cnt=np.maximum(6,(L/.088)).astype(int);i=np.repeat(np.arange(n),cnt);k=cumk(cnt);t=.07+.93*(k+rng.random(len(i)))/cnt[i];p,tt=sample(Pb,i,t);s=unit(np.cross(tt,Z));sg=np.where(k%2,1,-1)[:,None];a=np.radians(rng.uniform(38,68,len(i)))[:,None]
    ds=unit(tt*np.cos(a)+s*sg*np.sin(a)+Z*rng.normal(.06,.12,(len(i),1)));ls=np.clip((1.10-t)*L[i]*.44,.22,1.45)*rng.uniform(.6,1.15,len(i))*np.clip(.45+t*2.2,.45,1);m2=6;Ps=grow(p,ds,ls,m2,rng,trop=lambda t:Z*(-.35-1.5*(t>.5)),wander=.18)
    c3=np.maximum(2,ls/.088).astype(int);j=np.repeat(np.arange(len(i)),c3);k=cumk(c3);t3=np.clip(.06+.94*(k+rng.random(len(j)))/c3[j],0,1);p3,tt3=sample(Ps,j,t3);s3=unit(np.cross(tt3,Z));a=np.radians(rng.uniform(30,64,len(j)))[:,None]
    hang=np.where(rng.random(len(j))<.22,-.9,.02)[:,None];d3=unit(tt3*np.cos(a)+s3*np.where(k%2,1,-1)[:,None]*np.sin(a)+Z*(hang+rng.normal(0,.14,(len(j),1))));l3=np.clip((1.15-t3)*ls[j]*.40,.09,.30)*rng.uniform(.7,1.3,len(j));P3=grow(p3,d3,l3,3,rng,trop=-Z*.8,wander=.15)
    # needles: saw-edged shoots, three rows round the stem; colour lightens towards the young tips
    tipf=np.clip((t-.62)/.38,0,1);cb=patchy(rng,p,tint(rng,'leaf_cedar',len(p),.12,.10),2.2,.12)*(.80+.55*tipf)[:,None]*np.array([1,1,1]);cs=cb[j]*(.88+.34*t3)[:,None]*np.exp(rng.standard_normal((len(j),1))*.10)
    rows=[0.,math.pi,1.57];tot=(l3.sum()+ls.sum()+L.sum())*3;gp=tot/(588000-ms.tris())
    if os.environ.get('DBG'):print('LINE shoots',n,len(ls),len(l3),l3.sum(),ls.sum(),round(gp,4))
    fringe(ms,Ps,ls,gp,.050,rows,'leaf_cedar',cb,rng,.8);fringe(ms,P3,l3,gp,.046,rows,'leaf_cedar',cs,rng,.8);fringe(ms,Pb,L,gp,.055,[.3,2.84,1.57],'leaf_cedar',tint(rng,'leaf_cedar',n,.1,.1)*.7,rng,.9);return ms.build()
def juniper(seed=0,H=None):
    """tall Chinese juniper: a dense dark column of upswept feathery plumes with a ragged outline"""
    rng=np.random.default_rng(700+seed);_tex();H=H or [12.6,10.8,9.4][seed%3]*rng.uniform(.97,1.04);R=H*[.180,.20,.225][seed%3];ms=Mesh(f'juniper{seed}');M=22;z=np.linspace(-.15,H*.97,M);ph=rng.uniform(0,6,2)
    T=np.stack([.05*np.sin(z*.6+ph[0])*(z>0),.05*np.sin(z*.5+ph[1])*(z>0),z],1)[None];rt=.0135*H;tubes(ms,T,(rt*(1-np.clip(z/H,0,1))**.9+.008)[None],16,'plant_barkc',wrap=True,tweak=flare(rng,.22,.6,6))
    n=640;zb=.8+(H*.97-.8)*(np.arange(n)/n)**1.05+rng.normal(0,.08,n);f=zb/H;az=np.arange(n)*2.39996+rng.normal(0,.4,n);lump=Fbm(rng,1.7,3);prof=R*np.interp(f,[.06,.14,.30,.5,.7,.85,.95,1],[.74,.95,1.,.90,.68,.40,.16,.05])
    lm=lump(np.stack([np.cos(az)*1.6,np.sin(az)*1.6,zb*.7],1));L=np.maximum(prof*(1+.30*lm)*rng.uniform(.72,1.05,n),.10);el=np.radians(np.minimum(np.interp(f,[0,.3,.8,1],[6,15,36,74])+rng.normal(0,8,n),84));d=np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],1)
    p0,_=sample(T,np.zeros(n,int),(zb+.15)/(H*.97+.15));Lb=L/np.cos(el)**.5;mb=9;Pb=grow(p0,d,Lb,mb,rng,trop=lambda t:Z*(.1 if t<.5 else .8),wander=.24);tubes(ms,Pb,(np.clip(.012*Lb,.006,.03)[:,None])*(1-np.linspace(0,1,mb))**.8+.003,3,'plant_barkc')
    # shaded inner foliage: only ever seen as darkness between the plumes
    m=5600;h=rng.integers(int(n*.10),n,m);p,tt=sample(Pb,h,rng.uniform(.06,.68,m));w=rnd_unit(rng,m);l=rng.uniform(.16,.34,m)*np.interp(f[h],[0,.8,1],[1,.7,.3]);leaves(ms,p+w*.08-w*l[:,None]*.5,w,rnd_unit(rng,m),l,l*.55,KITE,'leaf_juniper',np.array([.006,.0095,.0045])*np.exp(rng.standard_normal((m,1))*.35),0)
    # plumes on the outer half of each branch, bending upwards, made of thin scaly strands
    c=np.maximum(4,Lb*5.6).astype(int);h=np.repeat(np.arange(n),c);k=cumk(c);t=.30+.70*((k+rng.random(len(h)))/c[h])**.7;p,tt=sample(Pb,h,t);g=len(h);lq=rng.uniform(.22,.55,g)*np.interp(f[h],[0,.7,1],[1,.85,.45]);Q=grow(p,unit(tt*.55+rnd_unit(rng,g)*1.05+Z*.30),lq,4,rng,trop=Z*1.2,wander=.2)
    cc=np.maximum(4,lq/.036).astype(int);j=np.repeat(np.arange(g),cc);k=cumk(cc);tq=np.clip((k+rng.random(len(j)))/cc[j],.04,1);o,td=sample(Q,j,tq);N=len(o);a=k*2.4+rng.uniform(0,6.28,g)[j];dd,s,u=frame(td,np.where(np.abs(td[:,2:])>.9,[[1,0,0]],[[0,0,1]]));S=grow(o,unit(dd*.75+s*np.cos(a)[:,None]*.8+u*np.sin(a)[:,None]*.8+Z*.25),rng.uniform(.06,.15,N)*(1.05-.35*tq),3,rng,trop=Z*.5,wander=.15)
    lS=np.linalg.norm(S[:,-1]-S[:,0],axis=1);tc=tint(rng,'leaf_juniper',g,.15,.11);brown=rng.random(g)<.015;tc[brown]=[.060,.042,.018];tc=patchy(rng,p,tc,1.6,.18)[j]*(.72+.5*tq)[:,None]
    tot=(lS.sum())*3+lq.sum()*2;gp=tot/(326000-ms.tris())
    if os.environ.get('DBG'):print('LINE plumes',g,N,lS.sum(),round(gp,4))
    fringe(ms,S,lS,gp,.033,[0.,2.09,4.19],'leaf_juniper',tc,rng,1.,1.5,.6,1.15,taper=.5);fringe(ms,Q,lq,gp,.045,[0.,3.14],'leaf_juniper',tint(rng,'leaf_juniper',g,.1,.1)*.6,rng,1.,1.5);return ms.build()
# ------------------------------------------------------------------ shrubs, grass
PLAIN['plant_core']=((.010,.016,.006),.95,0)
def _clipped(ms,rng,p,nr,mat,col,L=(.022,.036),out=.75):
    """small box / privet leaves on a clipped surface"""
    N=len(p);d=unit(nr*rng.uniform(.1,1.,(N,1))*out+rnd_unit(rng,N)*.9+Z*.25);up=unit(nr+Z*.5+rng.standard_normal((N,3))*.45);l=rng.uniform(*L,N);leaves(ms,p,d,up,l,l*rng.uniform(.48,.62,N),KITE,mat,col,.1,rng.uniform(.4,1.8,N))
def _core(ms,V,F): ms.add(V,F,'plant_core',None,None,True)
def _sphere(r,a=20,b=12,squash=1.,cz=0.,lump=None):
    th=np.linspace(0,2*math.pi,a,endpoint=False);ph=np.linspace(0,math.pi,b+1);V=np.stack([np.sin(ph)[:,None]*np.cos(th),np.sin(ph)[:,None]*np.sin(th),np.cos(ph)[:,None]*np.ones(a)],-1).reshape(-1,3)
    k=np.arange(a);F=[]
    for j in range(b): q=j*a+k;w=j*a+(k+1)%a;F+=[np.stack([q,q+a,w+a],1),np.stack([q,w+a,w],1)]
    rr=r if lump is None else r*(1+lump(V))[:,None];return V*rr*[1,1,squash]+[0,0,cz],np.concatenate(F)
def shrub_ball(seed=0,D=1.2):
    """clipped sphere"""
    rng=np.random.default_rng(800+seed);_tex();ms=Mesh(f'shrub_ball{seed}');r=D/2;sq=.88;cz=r*sq*.93;f=Fbm(rng,.55,2);lump=lambda u:.030*f(u*r);V,F=_sphere(r*.86,squash=sq,cz=cz,lump=lump);_core(ms,V,F)
    N=46000;u=rnd_unit(rng,N);deep=rng.random(N)**2.2*.16;p=u*(r*(1+lump(u))*(1-deep)+rng.normal(0,.008,N))[:,None]*[1,1,sq]+[0,0,cz];k=p[:,2]>.02;p,u,deep=p[k],u[k],deep[k];nr=unit(u*[1,1,1/sq]);N=len(p)
    col=patchy(rng,p,tint(rng,'leaf_box',N,.20,.14,.004)*(1.12-2.6*deep)[:,None],.4,.12);_clipped(ms,rng,p,nr,'leaf_box',col)
    n=700;u=rnd_unit(rng,n);u[:,2]=np.abs(u[:,2]);o=u*r*.97*[1,1,sq]+[0,0,cz];P=grow(o,unit(u+Z*.6+rnd_unit(rng,n)*.4),rng.uniform(.03,.09,n),3,rng);i,p,tt,sd=along(P,rng,5,0);_clipped(ms,rng,p,unit(u[i]),'leaf_box',tint(rng,(.075,.145,.026),len(p),.14,.1),(.018,.03));return ms.build()
def hedge(length=2.,seed=0,H=.8,W=.7):
    """clipped box hedge along x, centred; both ends are finished, so pieces can also butt together"""
    rng=np.random.default_rng(900+seed);_tex();ms=Mesh(f'hedge{seed}');X=length/2;Y=W/2;e=.06;b=B('t');v=np.array([[x,y,z] for z in(0,H-e) for x,y in((-X+e,-Y+e),(X-e,-Y+e),(X-e,Y-e),(-X+e,Y-e))]);_core(ms,v,np.array([[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,6],[4,6,7]]))
    A=[2*X*H,2*X*H,2*X*W,W*H,W*H];n=np.array(A)*9500;f=Fbm(rng,.7,2);ps=[];ns=[]
    for k,nk in enumerate(n.astype(int)):
        a=rng.uniform(-1,1,nk);c=rng.random(nk);o=np.ones(nk)
        if k<2: s=[-1,1][k];p=np.stack([a*X,o*s*Y,c*H],1);q=[0,s,0]
        elif k==2:p=np.stack([a*X,(c*2-1)*Y,o*H],1);q=[0,0,1]
        else: s=[-1,1][k-3];p=np.stack([o*s*X,a*Y,c*H],1);q=[s,0,0]
        ps.append(p);ns.append(np.tile(np.array(q,float),(nk,1)))
    p=np.concatenate(ps);nr=np.concatenate(ns);N=len(p)
    # soften the edges: the shears never leave a perfect arris
    h=np.array([X,Y,H]);c=np.array([0,0,0]);ax=np.abs(p)/h;ed=np.clip((np.abs(p)-(h-.09))/.09,0,1)*[1,1,1];nr=unit(nr+ed*np.sign(p)*.8*[1,1,1]);cor=np.sort(ed,1)[:,1];deep=rng.random(N)**2.*.085
    p=p-nr*(deep+cor**2*.035)[:,None]+nr*(f(p)*.020+rng.normal(0,.007,N))[:,None];k=p[:,2]>.01;p,nr,deep=p[k],nr[k],deep[k];N=len(p);low=np.clip(1-p[:,2]/.25,0,1);k=rng.random(N)>low*.55;p,nr,deep=p[k],nr[k],deep[k];N=len(p)
    _clipped(ms,rng,p,nr,'leaf_box',patchy(rng,p,tint(rng,'leaf_box',N,.20,.14,.006)*(1.12-4.5*deep)[:,None],.8,.14));return ms.build()
def shrub(seed=0,H=1.5):
    """loose flowering-shrub habit: many arching stems from the ground"""
    rng=np.random.default_rng(1000+seed);_tex();ms=Mesh(f'shrub{seed}');n=46;az=rng.uniform(0,6.28,n);el=np.radians(rng.uniform(55,89,n));d=np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],1);p0=np.concatenate([rng.normal(0,.10,(n,2)),np.full((n,1),-.03)],1);L=rng.uniform(.7,1.2,n)*H;P=grow(p0,d,L,9,rng,trop=lambda t:-Z*(.05+.8*(t>.6)),wander=.28);tubes(ms,P,np.linspace(.010,.003,9)*np.ones((n,1)),4,'plant_bark')
    m=900;i=rng.integers(0,n,m);t=rng.uniform(.18,1,m);p,tt=sample(P,i,t);Q=grow(p,unit(tt*.7+rnd_unit(rng,m)*.9+Z*.2),rng.uniform(.14,.42,m)*H/1.5,4,rng,trop=-Z*.4,wander=.25);tubes(ms,Q,np.linspace(.0032,.001,4)*np.ones((m,1)),3,'plant_bark');i,p,tt,sd=along(Q,rng,17,t0=.02);N=len(p);o=unit(p-[0,0,H*.35])
    dd=unit(tt*.6+sd+o*.2-Z*.1);up=unit(Z+o*.5+rng.standard_normal((N,3))*.3);l=rng.uniform(.04,.075,N);k=p[:,2]>.03;leaves(ms,p[k],dd[k],up[k],l[k],l[k]*.52,LENS,'leaf_shrub',patchy(rng,p,tint(rng,'leaf_shrub',N,.18,.15,.01),.7)[k],.18,rng.uniform(.3,1.6,k.sum()));return ms.build()
def _blades(ms,rng,x,L,W,lean,col,mat='leaf_grass'):
    n=len(x);a=rng.uniform(0,6.28,n);h=np.stack([np.cos(a),np.sin(a),0*a],1);s=np.stack([-np.sin(a),np.cos(a),0*a],1);L=L[:,None];W=W[:,None]/2;l1=np.sin(lean*.45)[:,None];c1=np.cos(lean*.45)[:,None];l2=np.sin(np.minimum(lean*1.35,1.75))[:,None];c2=np.cos(np.minimum(lean*1.35,1.75))[:,None]
    m=x+(h*l1+Z*c1)*L*.52;t=m+(h*l2+Z*c2)*L*.48;V=np.stack([x-s*W,x+s*W,m-s*W*.85,m+s*W*.85,t],1);F=np.array([[0,1,3],[0,3,2],[2,3,4]]);cc=np.stack([col*.55,col*.55,col*.95,col*.95,col*1.15],1)
    ms.add(V.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*5).reshape(-1,3),mat,np.clip(cc,.002,1).reshape(-1,3),None,False)
def grass_patch(seed=0,size=1.0,n=3500):
    """size x size metres of mown lawn; blades overhang the edges so tiles knit together"""
    rng=np.random.default_rng(1100+seed);ms=Mesh(f'grass_patch{seed}');n=int(n*size*size);g=int(math.ceil(math.sqrt(n)));x=(np.stack(np.meshgrid(np.arange(g),np.arange(g)),-1).reshape(-1,2)[rng.permutation(g*g)[:n]]+rng.uniform(-.35,1.35,(n,2)))/g*size-size/2
    f=Fbm(rng,.33,2)(np.column_stack([x,0*x[:,0]]));p=np.column_stack([x,np.full(n,-.004)]);L=rng.uniform(.038,.066,n)*(1+.14*f);tall=rng.random(n)<.02;L[tall]*=1.4;col=tint(rng,'leaf_grass',n,.20,.16)*(1+.10*f)[:,None];dry=rng.random(n)<.085;col[dry]=np.array([.26,.20,.085])*np.exp(rng.standard_normal((dry.sum(),1))*.25);dr2=rng.random(n)<.10;col[dr2]*=[1.5,1.12,.9]
    _blades(ms,rng,p,L,rng.uniform(.0026,.0044,n),np.radians(np.abs(rng.normal(30,22,n))),col)
    k=int(26*size*size);c=np.column_stack([(rng.uniform(-.5,.5,(5,2))*size)[rng.integers(0,5,k)]+rng.normal(0,.055,(k,2)),rng.uniform(.018,.034,k)]);c=c[(np.abs(c[:,:2])<size/2).all(1)];k=len(c);q=np.repeat(np.arange(k),3);a=rng.uniform(0,6.28,k)[q]+np.tile(np.arange(3)*2.094,k);d=np.stack([np.cos(a),np.sin(a),0*a+.12],1);l=np.repeat(rng.uniform(.010,.016,k),3)
    leaves(ms,c[q],d,Z+rng.standard_normal((k*3,3))*.18,l,l*1.05,LENS,'leaf_grass',tint(rng,(.09,.175,.045),k*3,.12,.08),0);return ms.build()
def grass_tuft(seed=0):
    """rough unmown tuft for kerbs, wall feet and tree bases, about .3 m across"""
    rng=np.random.default_rng(1200+seed);ms=Mesh(f'grass_tuft{seed}');n=260;r=np.abs(rng.normal(0,.075,n));a=rng.uniform(0,6.28,n);p=np.stack([r*np.cos(a),r*np.sin(a),0*a-.005],1);col=tint(rng,'leaf_grass',n,.2,.16);dry=rng.random(n)<.13;col[dry]=np.array([.27,.21,.09]);_blades(ms,rng,p,rng.uniform(.06,.19,n)*np.exp(-r*3),rng.uniform(.0035,.006,n),np.radians(np.abs(rng.normal(30,22,n))),col);return ms.build()
# ------------------------------------------------------------------ ivy
def ivy(patches,seed=0,budget=245000):
    """Boston ivy on walls. patches: dict(a=(x,y), b=(x,y), z0=, z1=, holes=[(s0,s1,z0,z1)], density=0..1); outward is right of travel a->b"""
    rng=np.random.default_rng(1300+seed);_tex();ms=Mesh(f'ivy{seed}');area=sum(math.dist(p['a'],p['b'])*(p['z1']-p['z0'])*min(1,p.get('density',.8)+.1) for p in patches);hi=area<38;tpl=IVYHI if hi else IVY;per=min(330,budget/(17.5 if hi else 7.3)/max(area,.1));lf=(330/per)**.5  # fewer but larger leaves when a call covers a lot of wall
    for w in patches:
        a=np.array([*w['a'],0.]);b=np.array([*w['b'],0.]);Lw=np.linalg.norm(b-a);t=(b-a)/Lw;n=np.array([t[1],-t[0],0]);z0,z1=w['z0'],w['z1'];h=z1-z0;dens=w.get('density',.8);holes=w.get('holes',[]);f1=Fbm(rng,2.6,3,dim=2);f2=Fbm(rng,.55,2,dim=2);f3=Fbm(rng,1.1,2,dim=2)
        def cover(s,z):
            """>0 inside the drift"""
            q=np.stack([s,z],1);c=(dens-.5)*3.2+f1(q*[1,.34])*.85+f2(q)*.28+(1-(z-z0)/h)*.9*(1-dens)-.1;e=np.minimum(np.minimum(s,Lw-s),z1-z);c=np.minimum(c,(e+.02+f2(q*1.7)*.07+.04)*7)
            for s0,s1,h0,h1 in holes: dx=np.maximum(np.maximum(s0-s,s-s1),0);dz=np.maximum(np.maximum(h0-z,z-h1),0);ins=np.minimum(np.minimum(s-s0,s1-s),np.minimum(z-h0,h1-z));dd=np.where(ins>0,-ins,np.hypot(dx,dz));sp=.05+.05*f2(q*2.1)+np.where(z>h1-.45,.10*np.clip(f3(q*2),0,1),0);c=np.minimum(c,(dd+sp)*9)
            return c
        A=Lw*h
        def scatter(m):
            g=max(1,int(math.sqrt(m*Lw/h)));gz=max(1,int(m/g));S,ZZ=np.meshgrid(np.arange(g),np.arange(gz));k=g*gz;s=((S.ravel()+(ZZ.ravel()%2)*.5+rng.uniform(-.2,1.2,k))/g*Lw);z=z0+(ZZ.ravel()+rng.uniform(-.2,1.2,k))/gz*h;c=cover(s,z);ok=(c>0)&(z>z0+.02)&(rng.random(k)<np.clip(.35+c*1.3,0,1));return s[ok],z[ok],c[ok]
        P=lambda s,z,o:a+t*s[:,None]+n*o[:,None]+Z*z[:,None]
        # a flat dark under-layer closes the mat, the shingled leaves lie on top
        s,z,c=scatter(A*per*.42);m=len(s);bulge=lambda s,z:np.clip(.055+.045*f3(np.stack([s,z],1)),.012,.16);l=rng.uniform(.12,.17,m)*lf;d=unit(-Z+t*rng.normal(0,.5,(m,1))+n*.08);leaves(ms,P(s,z+l*.4,.010+.25*bulge(s,z)),d,n+rng.standard_normal((m,3))*.12,l,l*1.0,KITE,'leaf_ivy',tint(rng,'leaf_ivy',m,.15,.10)*.55,.05)
        s,z,c=scatter(A*per);m=len(s);o=bulge(s,z)*np.clip(.35+c,.3,1.25)+rng.uniform(0,.035,m);l=rng.uniform(.085,.15,m)*lf*np.clip(.72+c*.4,.7,1.05);d=unit(-Z+t*rng.normal(0,.38,(m,1))+n*rng.uniform(.10,.75,(m,1)));up=unit(n+Z*.55+rng.standard_normal((m,3))*.22)
        q=np.stack([s,z,0*s],1);col=patchy(rng,q,tint(rng,'leaf_ivy',m,.17,.13,.004),1.8,.20);young=c<.25;col[young]*=[1.35,1.22,1.];leaves(ms,P(s,z+l*.35,o),d,up,l,l*rng.uniform(.88,1.05,m),tpl,'leaf_ivy',col,.16,rng.uniform(.3,1.8,m),smooth=True)
        # runners: thin stems creeping beyond the edge of the mat with leaves left and right
        k=int(A*1.6+3);s=rng.uniform(0,Lw,k*12);z=rng.uniform(z0,z1,k*12);c=cover(s,z);e=np.where((c>-.05)&(c<.35))[0][:k]
        if len(e):
            k=len(e);ang=rng.uniform(0,6.28,k);D=np.stack([np.cos(ang),np.sin(ang)*.7+.25],1);L=rng.uniform(.5,2.,k);M=9;Q=np.empty((k,M,2));Q[:,0]=np.stack([s[e],z[e]],1);v=D/np.linalg.norm(D,axis=1,keepdims=True)
            for j in range(1,M): v=v+rng.normal(0,.28,(k,2));v/=np.linalg.norm(v,axis=1,keepdims=True);Q[:,j]=Q[:,j-1]+v*(L/(M-1))[:,None]
            def free(q):
                r=(q[...,0]>.03)&(q[...,0]<Lw-.03)&(q[...,1]>z0)&(q[...,1]<z1-.02)
                for s0,s1,h0,h1 in holes:r&=~((q[...,0]>s0-.01)&(q[...,0]<s1+.01)&(q[...,1]>h0-.01)&(q[...,1]<h1+.01))
                return r
            fr=np.logical_and.accumulate(free(Q),1);last=fr.sum(1)-1
            for j in range(k):
                if last[j]<M-1:Q[j,max(last[j],0)+1:]=Q[j,max(last[j],0)]+np.arange(1,M-max(last[j],0))[:,None]*1e-4
            W=a+t*Q[...,0:1]+n*.012+Z*Q[...,1:2];tubes(ms,W,np.linspace(.0045,.0015,M)*np.ones((k,1)),3,'plant_bark');K=20;i=np.repeat(np.arange(k),K);tt=rng.random(k*K);p,tg=sample(W,i,tt);go=(tt*(M-1)<np.maximum(last[i],0));i,p,tg=i[go],p[go],tg[go];m=len(p);sd=np.cross(tg,n)*rng.choice([-1,1],m)[:,None]
            l=rng.uniform(.06,.115,m)*lf**.5;leaves(ms,p+n*rng.uniform(.01,.05,(m,1))+sd*.03,unit(-Z*.9+sd*.8+n*rng.uniform(.1,.5,(m,1))),n+Z*.4+rng.standard_normal((m,3))*.25,l,l*.95,tpl,'leaf_ivy',tint(rng,'leaf_ivy',m,.18,.14,.01)*[1.3,1.2,1.],.15,rng.uniform(.3,1.6,m),smooth=True)
        # woody stems climbing from the foot
        k=max(1,int(Lw*1.3));s=rng.uniform(.1,Lw-.1,k);p0=P(s,np.full(k,z0),np.full(k,.02));S=grow(p0,unit(Z+t*rng.normal(0,.3,(k,1))),rng.uniform(.5,1.05,k)*h,14,rng,trop=Z*.3,wander=.35);S=S-((S-a)@n)[...,None]*n+n*.02;sz=np.clip((S-a)@t,.05,Lw-.05);S=a+t*sz[...,None]+n*.02+Z*np.clip(S[...,2:],z0,z1)
        hit=np.zeros(k,bool)
        for s0,s1,h0,h1 in holes:hit|=((sz>s0)&(sz<s1)&(S[...,2]>h0)&(S[...,2]<h1)).any(1)
        tubes(ms,S[~hit],np.linspace(.014,.004,14)*np.ones(((~hit).sum(),1)),5,'plant_bark')
    return ms.build()
def lawn_demo(n=6,seeds=3):
    """instanced grass patches on the grass texture"""
    b=B('g');b.box(-n/2-3,n/2+3,-n/2,n/2,-.05,0,'grass','b');b.build();P=[grass_patch(i) for i in range(seeds)];rng=np.random.default_rng(1)
    for i in range(n):
        for j in range(n):
            o=bpy.data.objects.new('gp',P[rng.integers(seeds)].data);bpy.context.collection.objects.link(o);o.location=(i-n/2+.5,j-n/2+.5,0);o.rotation_euler.z=rng.integers(4)*math.pi/2;o.scale=(rng.choice([-1,1]),1,1)
    for o in P:o.location.z=-5
    t=grass_tuft(0);t.location=(n/2+.3,-n/2+.4,0);return P[0]
# ------------------------------------------------------------------ light versions for the web
def _sprig(kind,rng,ox,oy):
    """one foliage tuft of about 1 m seen face on, its stem starting at the bottom edge"""
    ms=Mesh('sprig');name='leaf_'+dict(crabapple='crab',shrub='shrub',shrub_ball='box',hedge='box').get(kind,kind);bm='plant_barkc' if kind in('cedar','juniper') else 'plant_bark';flat=np.array([1,.45,1]);F=-np.array([0,1.,0])
    if kind=='willow':
        n=15;P=grow(np.stack([rng.uniform(-.42,.42,n),rng.uniform(-.1,.1,n),np.full(n,.49)],1),np.tile([0,0,-1.],(n,1)),rng.uniform(.6,.97,n),10,rng,wander=.10,trop=-Z*2);tubes(ms,P,np.linspace(.004,.0015,10)*np.ones((n,1)),3,bm);i,p,tt,sd=along(P,rng,34,0.,1.,.01,2.6);N=len(p);l=rng.uniform(.075,.12,N)
        leaves(ms,p,tt+sd*flat*.7-Z*.3,F+rng.standard_normal((N,3))*.5,l,l*.24,KITE,name,tint(rng,name,N,.16,.12),.1,1.2)
    elif kind=='cedar':
        a=grow(np.array([[0,0,-.49]]),Z[None],.95,12,rng,wander=.08);tubes(ms,a,np.linspace(.012,.004,12)[None],5,bm);k=22;t=np.linspace(.04,.95,k);p,tt=sample(a,np.zeros(k,int),t);sg=np.where(np.arange(k)%2,1.,-1.);an=np.radians(rng.uniform(42,62,k));d=np.stack([np.sin(an)*sg,rng.normal(0,.12,k),np.cos(an)],1);L=np.interp(t,[0,.25,1],[.30,.46,.12])*rng.uniform(.8,1.1,k);Q=grow(p,d,L,6,rng,wander=.14,trop=Z*.2);tubes(ms,Q,np.linspace(.005,.002,6)*np.ones((k,1)),3,bm)
        m=170;j=rng.integers(0,k,m);p,tt=sample(Q,j,rng.random(m));S=grow(p,unit(tt+rnd_unit(rng,m)*flat*.8),rng.uniform(.07,.17,m),3,rng);fup=lambda n:np.tile(F,(n,1));c=tint(rng,name,m,.14,.10)
        fringe(ms,Q,L,.006,.030,[0.,math.pi,1.57],name,tint(rng,name,k,.1,.1)*.85,rng,.8,up=fup(k));fringe(ms,S,np.linalg.norm(S[:,-1]-S[:,0],axis=1),.006,.028,[0.,math.pi,1.57],name,c,rng,.8,up=fup(m));fringe(ms,a,np.array([.95]),.006,.034,[0.,math.pi,1.57],name,tint(rng,name,1,.1,.1),rng,.8,up=fup(1))
    elif kind=='juniper':
        n=30;r=rng.random(n)**.5*.30;th=rng.uniform(0,6.28,n);o=np.stack([r*np.cos(th),rng.uniform(-.1,.1,n),r*np.sin(th)*.9-.12],1);d=unit(o*[1.3,.3,.4]+[0,0,.55]+rnd_unit(rng,n)*.22);l=rng.uniform(.20,.42,n);P=grow(o-d*.12,d,l,5,rng,trop=Z*.5,wander=.18);tubes(ms,P,np.linspace(.004,.0015,5)*np.ones((n,1)),3,bm)
        k=1500;j=rng.integers(0,n,k);t=rng.random(k);p,tt=sample(P,j,t);S=grow(p,unit(tt*.8+rnd_unit(rng,k)*.8+Z*.2),rng.uniform(.04,.09,k)*(1.1-.4*t),3,rng,trop=Z*.4,wander=.15);fringe(ms,S,np.linalg.norm(S[:,-1]-S[:,0],axis=1),.007,.013,[0.,2.09,4.19],name,tint(rng,name,n,.16,.11)[j]*(.65+.55*t)[:,None],rng,1.,1.5,.65,1.15,taper=.5)
    else:
        small=kind in('shrub_ball','hedge');a=grow(np.array([[0,0,-.49]]),Z[None],.80,10,rng,wander=.22);tubes(ms,a,np.linspace(.011,.004,10)[None],5,bm);k=dict(ash=13,poplar=15).get(kind,17);t=np.linspace(.12,.98,k);p,tt=sample(a,np.zeros(k,int),t);sg=np.where(np.arange(k)%2,1.,-1.);an=np.radians(rng.uniform(35,72,k));d=np.stack([np.sin(an)*sg,rng.normal(0,.3,k),np.cos(an)],1);L=np.interp(t,[0,.4,1],[.34,.44,.18])*rng.uniform(.75,1.1,k);Q=grow(p,d,L,6,rng,wander=.25);tubes(ms,Q,np.linspace(.005,.002,6)*np.ones((k,1)),3,bm)
        if kind=='ash':
            i,p,tt,sd=along(Q,rng,6,.15,1.,.05,3.1);N=len(p);compound(ms,p,unit(tt+sd*[1,.4,1]*.9),F+rng.standard_normal((N,3))*.40,rng.uniform(.16,.23,N),rng,name,tint(rng,name,N,.17,.12),5,(.23,.105),True,64)
        else:
            K=dict(poplar=7,ginkgo=24,crabapple=15,shrub=15).get(kind,46);i,p,tt,sd=along(Q,rng,K,.08,1.,.03,2.4);N=len(p);tp=dict(ginkgo=FAN,poplar=KITE).get(kind,LENS);l=rng.uniform(*dict(poplar=(.10,.16),ginkgo=(.06,.085),crabapple=(.05,.085),shrub=(.045,.075)).get(kind,(.028,.045)),N);w=dict(poplar=.85,ginkgo=1.1).get(kind,.54);v=rnd_unit(rng,N);leaves(ms,p+v*(.05 if small or kind=='ginkgo' else .02),unit(tt*.6+sd*[1,.4,1]+v*.3),F+rng.standard_normal((N,3))*.45,l,l*w,tp,name,tint(rng,name,N,.18,.14),.12,rng.uniform(.3,1.6,N))
    o=ms.build();e=.94 if kind!='willow' else 1.;o.scale=(e,e,e);o.location=(ox,0,oy);return o
def card_texture(kind,res=1024):
    """tex/leaf_<kind>.png: four tufts in a 2x2 atlas, straight alpha, colour bled into the transparent part. Rendered in its own scene from our own leaf geometry"""
    import fcntl,preview
    path=TEX+f'leaf_{kind}.png';old=bpy.context.window.scene if bpy.context.window else bpy.context.scene;sc=bpy.data.scenes.new('card');bpy.context.window.scene=sc
    rng=np.random.default_rng(sum(map(ord,kind)));obs=[_sprig(kind,rng,x,y) for y in(.5,-.5) for x in(-.5,.5)]
    w=bpy.data.worlds.new('cardw');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.
    cd=bpy.data.cameras.new('cardc');cd.type='ORTHO';cd.ortho_scale=2;c=bpy.data.objects.new('cardc',cd);sc.collection.objects.link(c);c.location=(0,-6,0);c.rotation_euler=(math.pi/2,0,0);sc.camera=c
    preview.cycles(res,res,48);sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath=path
    with open('/tmp/tsinghua_gpu.lock','w') as f: fcntl.flock(f,fcntl.LOCK_EX);bpy.ops.render.render(write_still=True,scene=sc.name)
    im=bpy.data.images.load(path);a=np.empty(res*res*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);a=a.reshape(res,res,4);al=a[...,3];rgb=a[...,:3]*(al>.35)[...,None];k=(al>.35).astype(np.float32)
    # match the mean leaf colour (the web build has no light passing through leaves, so it is lifted a little)
    lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);want=np.array(LEAF[[m.name for m in obs[0].data.materials if m.name.startswith('leaf_')][0]][0])*1.22;lin*=want.mean()/max(lin[k>0].mean(),1e-4);rgb=np.where(lin<=.0031308,lin*12.92,1.055*np.clip(lin,0,1)**(1/2.4)-.055)*k[...,None]
    acc=rgb.copy();wt=k.copy();fill=rgb.copy();done=k>0
    for _ in range(11):
        acc=sum(np.roll(np.roll(acc,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)) if _<4 else sum(np.roll(np.roll(acc,i*2**(_-3),0),j*2**(_-3),1) for i in(-1,0,1) for j in(-1,0,1));wt=sum(np.roll(np.roll(wt,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)) if _<4 else sum(np.roll(np.roll(wt,i*2**(_-3),0),j*2**(_-3),1) for i in(-1,0,1) for j in(-1,0,1))
        m=(~done)&(wt>1e-6);fill[m]=acc[m]/wt[m][:,None];done|=m;s=wt.max();acc/=s;wt/=s
    out=np.concatenate([fill,al[...,None]],-1)[::-1];_save(path,out)
    bpy.context.window.scene=old
    for o in obs+[c]:bpy.data.objects.remove(o)
    bpy.data.scenes.remove(sc);return path
def card_mat(kind):
    n='card_'+kind
    if n in kit._m:return kit._m[n]
    if not os.path.exists(TEX+f'leaf_{kind}.png'):card_texture(kind)
    m=bpy.data.materials.new(n);kit._m[n]=m;m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];i=nt.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(TEX+f'leaf_{kind}.png',check_existing=True);v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Col'
    x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1.;L=nt.links.new;L(i.outputs[0],x.inputs[6]);L(v.outputs[0],x.inputs[7]);L(x.outputs[2],b.inputs['Base Color']);g=nt.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.42;L(i.outputs[1],g.inputs[0]);L(g.outputs[0],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.7;b.inputs['Specular IOR Level'].default_value=.15;return m
# kind: wood radius kept, number of cards, cell stretch in z, card width and height in cells
CARD=dict(ash=(.026,4100,.9,1.6,1.65),poplar=(.034,2750,1.,1.45,1.5),cedar=(.050,3900,.7,1.35,1.75),juniper=(.034,3900,1.2,1.75,2.0),ginkgo=(.018,1900,1.,1.5,1.55),willow=(.03,2100,2.1,1.5,3.3),crabapple=(.010,1100,1.,1.6,1.6),shrub=(.006,480,1.,1.7,1.7),shrub_ball=(1,330,1.,2.0,2.0),hedge=(1,520,1.,2.0,2.0))
def lod(kind,seed=0,**kw):
    """the same plant as a light mesh (at most about 6000 triangles, 9000 for ash, cedar and juniper): trunk, main limbs and alpha-tested foliage cards (material card_<kind>, tex/leaf_<kind>.png).
    Card normals point out of the crown; quads are wound to face outwards. In three.js use alphaTest .4 and side DoubleSide with the normal NOT flipped on back faces."""
    global _LOD
    rm,target,zs,cw,ch=CARD[kind];m=card_mat(kind);_LOD=dict(rmin=rm,o=[],c=[])
    try:
        if kind=='hedge':hedge(kw.pop('length',2.),seed,**kw)
        else:globals()[kind](seed,**kw)
        rec=_LOD
    finally:_LOD=None
    ms=rec['ms'];ms.name=f'lod_{kind}{seed}';rng=np.random.default_rng(7000+seed);o=np.concatenate(rec['o']);c=np.concatenate(rec['c']);lo=o.min(0);a,b=.05,3.
    for _ in range(22):
        h=(a+b)/2;key=np.floor((o-lo)/[h,h,h*zs]).astype(np.int64);u=np.unique(key@np.array([1,4096,4096**2])).size;a,b=(h,b) if u>target else (a,h)
    ids,inv,cnt=np.unique(np.floor((o-lo)/[h,h,h*zs]).astype(np.int64)@np.array([1,4096,4096**2]),return_inverse=True,return_counts=True);n=len(ids);p=np.zeros((n,3));np.add.at(p,inv,o);p/=cnt[:,None];col=np.zeros((n,3));np.add.at(col,inv,c);col/=cnt[:,None];col=np.clip(col.mean(1,keepdims=True)/col.mean()*.86,.55,1)*np.clip(col/col.mean(1,keepdims=True)/(c.mean(0)/c.mean()),.85,1.15)
    keep=cnt>=max(1,np.percentile(cnt,12));z0,z1=o[:,2].min(),o[:,2].max();axis=o.mean(0)*[1,1,0]
    # how deep a card sits in the crown (0 heart .. 1 rim): the heart is darker and thinner, so the sky shows through in places
    if kind in('cedar','juniper'):
        rr=np.linalg.norm((o-axis)[:,:2],axis=1);zb=np.linspace(z0,z1,15);rim=np.array([np.percentile(rr[(o[:,2]>=x)&(o[:,2]<=y)],92) if ((o[:,2]>=x)&(o[:,2]<=y)).sum()>5 else .2 for x,y in zip(zb,zb[1:])]);dep=np.linalg.norm((p-axis)[:,:2],axis=1)/np.maximum(np.interp(p[:,2],(zb[1:]+zb[:-1])/2,rim),.15)
    else:
        mid=(np.percentile(o,3,0)+np.percentile(o,97,0))/2;dep=np.linalg.norm((p-mid)/np.maximum((np.percentile(o,97,0)-np.percentile(o,3,0))/2,.1),axis=1)
    dep=np.clip(dep,0,1)
    if kind in('ash','poplar','ginkgo','crabapple'):keep&=rng.random(n)<.60+.40*dep
    col=np.clip(col*(.42+.68*dep**1.4)[:,None]*(.92+.10*np.clip((p[:,2:]-z0)/(z1-z0)*2-1,-1,1)),0,1);p,col=p[keep],col[keep];n=len(p)
    if kind in('cedar','juniper'): cen=axis+np.stack([0*p[:,0],0*p[:,0],np.clip(p[:,2]-1.2,0,None)],1)
    else: cen=axis+[0,0,z0+(z1-z0)*(.35 if kind!='hedge' else .5)]
    out=unit(p-cen+rng.standard_normal((n,3))*1e-3);R=rnd_unit(rng,n)
    if kind=='cedar': up=unit(out*[1,1,.2]+R*.35-Z*.22);nr=unit(Z+R*.75)
    elif kind=='willow': up=unit(Z+R*.10);nr=unit(out*[1,1,0]*.8+R*[1,1,.1])
    elif kind=='juniper': up=unit(out*.7+Z*.75+R*.4);nr=unit(out*.45+R)
    elif kind in('shrub_ball','hedge'): up=unit(R+Z*.3);nr=unit(out*1.3+R*.8)
    else: up=unit(out*.8+Z*.25+R*.65);nr=unit(out*.35+R)
    s=unit(np.cross(up,nr));g=np.cross(s,up);fl=(g*out).sum(1)<0;s[fl]*=-1;sz=(h*rng.uniform(.85,1.18,n)*(np.clip(cnt[keep]/np.median(cnt),.4,1.6)**.22))[:,None];w=s*sz*cw/2;t=up*sz*ch/2;V=np.stack([p-w-t,p+w-t,p+w+t,p-w+t],1)
    nv=unit(unit(V-(cen if cen.ndim==1 else cen[:,None]))+Z*.25+0);q=rng.integers(0,4,n);u0=(q%2)*.5;v0=(q//2)*.5;e=.004;uv=np.stack([np.stack([u0+e,v0+e],1),np.stack([u0+.5-e,v0+e],1),np.stack([u0+.5-e,v0+.5-e],1),np.stack([u0+e,v0+.5-e],1)],1);F=np.array([[0,1,2],[0,2,3]])
    ms.add(V.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*4).reshape(-1,3),'card_'+kind,np.repeat(col,4,0),uv.reshape(-1,2),True,nv.reshape(-1,3));return ms.build(normals=True)
def inst(o,x,y,rot=0,s=1):
    q=bpy.data.objects.new(o.name,o.data);bpy.context.collection.objects.link(q);q.location=(x,y,0);q.rotation_euler.z=math.radians(rot);q.scale=(s,s,s);return q
def avenue_demo():
    """the west side of the great lawn (compare with aud07 / aud21): instanced trees on lawn and road"""
    rng=np.random.default_rng(4);b=B('g');b.box(-2,60,-20,120,-.05,.02,'grass','b');b.box(-12,-2,-20,120,-.05,.01,'asphalt','b');b.box(-3.,-2,-20,120,-.05,.06,'granite','b');b.box(-30,-28,-20,120,0,9,'orangebrick');b.build()
    A=[ash(i) for i in range(4)];P=[poplar(i) for i in range(2)];C=cedar(0);J=[juniper(i) for i in range(3)];S=shrub_ball(0);G=[grass_patch(i) for i in range(3)]
    for k in range(11):inst(A[k%4],-1.3+rng.normal(0,.2),2+k*7.2,rng.uniform(0,360),rng.uniform(.9,1.08))
    for k in range(9):inst(P[k%2],2+k*6.5,96+rng.uniform(-3,3),rng.uniform(0,360),rng.uniform(.85,1.1))
    for k in range(3):inst(J[k],38+k*4.2,84,rng.uniform(0,360))
    for x,y in((13,80),(30,80)):inst(C,x,y,rng.uniform(0,360))
    for k in range(6):inst(S,14+k*2.6,79)
    for i in range(22):
        for j in range(14):inst(G[rng.integers(3)],-1.5+i,-12.5+j,90*rng.integers(4))
    for o in A+P+J+G+[C,S]:o.location.z=-60
    return C
def ivy_demo(d=.8,wide=0):
    k=8 if wide else 3;b=B('wall');H=[(k-2,k-.8,1,3),(k+.8,k+2,1,3),(k+.8,k+2,4,5.4)];kit.wall(b,-k,k,0,7,'redbrick',[kit.rect(p-k,q-k,r,s) for p,q,r,s in H]);b.box(-k,k,.22,.3,0,7,'glass','n');b.build();return ivy([dict(a=(-k,0),b=(k,0),z0=0,z1=6.8,holes=H,density=d)])
def build():
    x=0;out=[]
    for it in os.environ.get('PLANTS','ash:0,poplar:0,cedar:0,juniper:0,ginkgo:0,willow:0,crabapple:0,shrub_ball:0,hedge:2.0,shrub:0,grass_patch:0').split(','):
        k,*a=it.split(':');t=time.time();a=[float(q) if '.' in q else int(q) if q.lstrip('-').isdigit() else q for q in a];o=globals()[k](*a);o.location.x=x;x+=float(os.environ.get('GAP','14'));print('FACES',o.name,len(o.data.polygons),round(time.time()-t,2),'s',[round(d,2) for d in o.dimensions],flush=True);out.append(o)
    return out
