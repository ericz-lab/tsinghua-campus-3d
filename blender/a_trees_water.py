"""Waterside trees, flowering shrubs, hedges and water plants of the campus, June state. One model per species, 2 variants each.
Every species is built once as wood (polylines + radii) and foliage (leaf stations); lod 2 writes real leaves, lod 1 and 0 put alpha cards of the same twigs
on it (tex/leaf_<kind>.png, material card_<kind>, a metre-true sheet rendered from the very same leaf functions).  z=0 is the ground, for lotus and reed the water surface."""
import bpy,math,os,sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit,plants as pl
from kit import PLAIN,SIZE,TEX
from plants import Mesh,Fbm,Skel,grow,sample,tubes,leaves,frame,tint,patchy,unit,rnd_unit,cumk,KITE,TRI,Z
PLACE=(0,0,0);X=np.array([1.,0,0]);F_=np.array([0,-1.,0])
def lin(h): c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255;return tuple(float(q) for q in np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
# ------------------------------------------------------------------ materials: name -> colour, roughness, translucent share, under side
MY=dict(leaf_wil=((.094,.168,.050),.42,.46,(1.25,1.2,1.5)),leaf_wilhk=((.082,.140,.036),.42,.42,(1.35,1.3,1.8)),leaf_lilac=((.054,.118,.030),.38,.36,(1.35,1.25,1.4)),leaf_redbud=((.070,.145,.028),.36,.40,(1.3,1.25,1.4)),
  leaf_forsy=((.068,.128,.024),.42,.42,(1.25,1.2,1.3)),leaf_jasmin=((.050,.105,.028),.40,.34,(1.2,1.2,1.2)),leaf_rose=((.040,.082,.026),.30,.32,(1.4,1.35,1.6)),leaf_petal=((.50,.06,.10),.5,.45,(1.05,1.1,1.1)),leaf_wist=((.078,.142,.030),.42,.44,(1.2,1.2,1.3)),
  leaf_euon=((.060,.118,.024),.24,.26,(1.35,1.3,1.4)),leaf_buxus=((.056,.104,.020),.30,.28,(1.3,1.25,1.3)),leaf_lotus=((.088,.205,.074),.68,.36,(1.45,1.35,1.25)),leaf_reed=((.092,.160,.048),.45,.38,(1.1,1.1,1.1)),leaf_dry=((.22,.16,.075),.8,.2,(1,1,1)))
for _k,(_c,_r,_t,_u) in MY.items(): PLAIN[_k]=(_c,_r,0);pl.LEAF[_k]=(_c,_r,_t)
PLAIN['pergola_wood']=((.050,.036,.028),.42,0);PLAIN['pergola_slat']=((.30,.155,.065),.45,0);PLAIN['pergola_plinth']=(lin('#a3958c'),.75,0);PLAIN['pergola_iron']=((.012,.012,.013),.45,.2)
SIZE.update(bark_willow=1.1,bark_willow_hk=1.0,bark_shrub=.35,bark_vine=.5)
def leafmat(name):
    """glossy upper side, paler dull under side, light glowing through; colour per leaf from 'Col', small drift per tree"""
    if name in kit._m:return kit._m[name]
    c,r,t,un=MY[name];m=bpy.data.materials.new(name);kit._m[name]=m;m.use_nodes=True;m.diffuse_color=(*c,1);nt=m.node_tree;b=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];N=nt.nodes.new;L=nt.links.new
    at=N('ShaderNodeAttribute');at.attribute_name='Col';oi=N('ShaderNodeObjectInfo');hs=N('ShaderNodeHueSaturation');L(at.outputs['Color'],hs.inputs['Color'])
    h=N('ShaderNodeMapRange');h.inputs[3].default_value=.49;h.inputs[4].default_value=.51;L(oi.outputs['Random'],h.inputs[0]);L(h.outputs[0],hs.inputs['Hue'])
    def mul(a,k): q=N('ShaderNodeVectorMath');q.operation='MULTIPLY';q.inputs[1].default_value=k;L(a,q.inputs[0]);return q.outputs[0]
    g=N('ShaderNodeNewGeometry');mc=N('ShaderNodeMix');mc.data_type='RGBA';L(g.outputs['Backfacing'],mc.inputs[0]);L(hs.outputs[0],mc.inputs[6]);L(mul(hs.outputs[0],un),mc.inputs[7]);L(mc.outputs[2],b.inputs['Base Color'])
    ro=N('ShaderNodeMapRange');ro.inputs[3].default_value=r;ro.inputs[4].default_value=min(r+.3,.9);L(g.outputs['Backfacing'],ro.inputs[0]);L(ro.outputs[0],b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.35
    tr=N('ShaderNodeBsdfTranslucent');L(mul(hs.outputs[0],(1.1,1.1,1.05) if name=='leaf_petal' else (1.45,1.75,.80)),tr.inputs[0]);mx=N('ShaderNodeMixShader');mx.inputs[0].default_value=t;L(b.outputs[0],mx.inputs[1]);L(tr.outputs[0],mx.inputs[2]);L(mx.outputs[0],out.inputs[0]);return m
# ------------------------------------------------------------------ bark
def _bark(name,seed,su,sv,w,lo,hi,strength,fib=.10,cross=.25,n=1024):
    """long interlacing furrows: the zero lines of stretched noise are the cracks, plates between them carry fibres and a few cross breaks"""
    rng=np.random.default_rng(seed);bn=pl._blur_noise;a=np.abs(bn(n,su,sv,rng)+.18*bn(n,su*.3,sv*.4,rng));b=np.abs(bn(n,su*1.4,sv*1.5,rng)+.15*bn(n,su*.3,sv*.3,rng));cr=np.minimum(np.clip(a/w,0,1),np.clip(b/(w*.8),0,1))
    x=np.abs(bn(n,su*1.2,sv*.22,rng));cr=cr*(1-cross*(1-np.clip(x/.10,0,1)));f=bn(n,1.2,12,rng);mid=bn(n,su*.4,sv*.35,rng);fine=bn(n,.9,1.5,rng);h=cr**.55+fib*f*cr+.08*mid+.03*fine
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*strength;N=np.stack([-dx,-dy,np.ones_like(h)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    t=np.clip(h*.9,0,1.15)[...,None];c=np.array(lin(lo))**(1/2.2)*(1-t)+np.array(lin(hi))**(1/2.2)*t;c=c*(1+.09*f[...,None]+.06*fine[...,None]+.09*bn(n,60,90,rng)[...,None]);ms=np.clip(bn(n,26,40,rng)-1.1,0,1)[...,None]*.3;c=c*(1-ms)+np.array([.42,.44,.34])*ms
    pl._save(TEX+name+'_c.jpg',c);pl._save(TEX+name+'_n.png',N*.5+.5);pl._save(TEX+name+'_r.jpg',np.repeat((.95-.14*cr)[...,None],3,-1))
def _smoothbark(name,seed,lo,hi,strength,n=512):
    """thin shrub bark: smooth, fine vertical lines, small cross lenticels"""
    rng=np.random.default_rng(seed);bn=pl._blur_noise;f=bn(n,1.5,30,rng);m=bn(n,30,50,rng);l=np.clip(bn(n,5,1.4,rng)-1.9,0,1);h=.12*f+.1*m+.9*l;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*strength;N=np.stack([-dx,-dy,np.ones_like(h)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    t=np.clip(.5+.18*f+.2*m,0,1)[...,None];c=np.array(lin(lo))**(1/2.2)*(1-t)+np.array(lin(hi))**(1/2.2)*t;c=c+l[...,None]*.12;pl._save(TEX+name+'_c.jpg',c);pl._save(TEX+name+'_n.png',N*.5+.5);pl._save(TEX+name+'_r.jpg',np.full((n,n,3),.8))
def _barks():
    E=lambda n:not os.path.exists(TEX+n+'_r.jpg')
    if E('bark_willow'):_bark('bark_willow',31,15,95,.62,'#15120f','#5a5249',9.)        # old weeping willow: dark, deep long furrows
    if E('bark_willow_hk'):_bark('bark_willow_hk',37,11,60,.55,'#1a1713','#6a6256',7.)  # greyer, closer net
    if E('bark_shrub'):_smoothbark('bark_shrub',41,'#5a5146','#8d8272',1.2)
    if E('bark_vine'):_bark('bark_vine',43,7,120,.4,'#4a4036','#9c8c78',4.,cross=0)
# ------------------------------------------------------------------ leaf shapes: half outlines (along, across) from base to tip; across is in units of the full width
def leafshape(half,fold=.10,mid=None):
    k=len(half);v=[(0,0,0),(1,0,0)]+[(a,b,fold*(b/.5)) for a,b in half]+[(a,-b,fold*(b/.5)) for a,b in half];R=list(range(2,2+k));L=list(range(2+k,2+2*k));f=[]
    if mid is None:
        q=R+[1];f+=[[0,q[i],q[i+1]] for i in range(k)];q=L+[1];f+=[[0,q[i+1],q[i]] for i in range(k)]
    else:
        v.append((mid,0,0));m=len(v)-1;q=[0]+R+[1];f+=[[m,q[i],q[i+1]] for i in range(k+1)];q=[0]+L+[1];f+=[[m,q[i+1],q[i]] for i in range(k+1)]
    return np.array(v,float),np.array(f)
LANCE=leafshape([(.30,.5)],.12);LANCE4=leafshape([(.18,.42),(.50,.46)],.12);OVAL=leafshape([(.22,.42),(.62,.46)],.10);OVATE=leafshape([(.10,.36),(.36,.5),(.70,.27)],.09)
HEART=leafshape([(-.10,.24),(.08,.47),(.40,.52),(.76,.32)],.10,.30);HEART4=leafshape([(.0,.44),(.45,.46)],.10);LILAC=leafshape([(-.05,.25),(.15,.5),(.48,.42),(.76,.13)],.12,.32);LILAC4=leafshape([(.05,.44),(.45,.42)],.12)
SPIKE=(np.array([[0,.5,0],[1,0,0],[0,-.5,0]]),np.array([[1,2,0]]))
def ntri(t): return len(t[1])
# ------------------------------------------------------------------ stations on twigs
def stations(P,rng,per,mode='spiral',t0=.06,live=.97,jit=.3,lens=None):
    """leaves along twigs, 'per' = leaves (or pairs) per metre: twig index, position, tangent, side vector, t"""
    l=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1) if lens is None else lens;c=np.maximum(1,np.round(l*per*rng.uniform(.85,1.15,len(P)))).astype(int)*(rng.random(len(P))<live);i=np.repeat(np.arange(len(P)),c);k=cumk(c);t=np.clip(t0+(1-t0)*(k+.5+rng.uniform(-.5,.5,len(k))*jit)/c[i],0,1)
    n=len(i);ph=rng.uniform(0,6.28,len(P))[i]
    if mode=='opp': i=np.repeat(i,2);t=np.repeat(t,2);r=np.repeat(ph+k*math.pi/2,2)+np.tile([0,math.pi],n)+rng.normal(0,.2,2*n)
    elif mode=='dist': r=ph*0+(k%2)*math.pi+rng.normal(0,.30,n)
    else: r=ph+k*2.4+rng.normal(0,.3,n)
    p,tt=sample(P,i,t);d,s,u=frame(tt,np.where(np.abs(tt[:,2:])>.93,[[1,0,0]],[[0,0,1]]));return i,p,tt,s*np.cos(r)[:,None]+u*np.sin(r)[:,None],t
class Plant:
    """wood and foliage of one plant, level of detail decided when it is written"""
    def __init__(s,name,kind,bark,rng): s.name=name;s.kind=kind;s.bark=bark;s.rng=rng;s.w=[];s.L=[];s.sk=None;s.fl=None;s.extra=[]
    def tubes(s,P,R,sides,mat=None,col=None): s.w.append((P,R,sides,mat or s.bark,col))
    def leaf(s,o,d,up,L,W,tpl,mat,col,droop=.12,fold=1.):
        if len(o):s.L.append(dict(o=o,d=unit(d),up=up,L=np.broadcast_to(L,(len(o),)),W=np.broadcast_to(W,(len(o),)),tpl=tpl,mat=mat,col=col,droop=droop,fold=fold))
    def tris(s): return sum(len(q['o'])*ntri(q['tpl']) for q in s.L)
    def fine(s):
        ms=Mesh(s.name)
        if s.sk is not None:pl.skin(ms,s.sk,s.rng,s.bark,fl=s.fl)
        for P,R,sd,mat,col in s.w:tubes(ms,P,R,sd,mat,col,uvsize=SIZE.get(mat,.5))
        s.emit(ms)
        for f in s.extra:f(ms,2)
        return done(ms)
    def emit(s,ms):
        for q in s.L:leaves(ms,q['o'],q['d'],q['up'],q['L'],q['W'],q['tpl'],q['mat'],q['col'],q['droop'],q['fold'])
    def light(s,lod,rmin,target,size,cells,dirw=.5,fill=1.,asp=1.,zs=1.,keepmin=.12,dark=.45,cen_z=.35,updir=None):
        """rmin: thinnest wood kept; target: number of cards; size: card height as a share of the cell the sheet shows"""
        ms=Mesh(f'{s.name}_l{lod}');rng=np.random.default_rng(99);wood(ms,s,lod,rmin)
        o=np.concatenate([q['o']+q['d']*q['L'][:,None]*.5 for q in s.L if not q.get('skip')]);G=[q for q in s.L if not q.get('skip')];d=np.concatenate([q['d'] for q in G]);c=np.concatenate([q['col'] for q in G]);w=np.concatenate([q['L']*q['W'] for q in G])
        p,dd,col,cnt=cluster(o,d,c,w,target,zs,keepmin);mid=(np.percentile(o,3,0)+np.percentile(o,97,0))/2;hs=np.maximum((np.percentile(o,97,0)-np.percentile(o,3,0))/2,.1);dep=np.clip(np.linalg.norm((p-mid)/hs,axis=1),0,1);n=len(p)
        z0,z1=o[:,2].min(),o[:,2].max();cen=np.array([mid[0],mid[1],z0+(z1-z0)*cen_z]);out=unit(p-cen+rng.standard_normal((n,3))*1e-3);R=rnd_unit(rng,n);col=np.clip(col*(dark+(1.06-dark)*dep**1.3)[:,None]*(.93+.09*np.clip((p[:,2:]-z0)/(z1-z0)*2-1,-1,1)),0,1)
        up=unit(dd*dirw+out*(1-dirw)+R*.45+Z*.10) if updir is None else unit(updir(p,out,dd,R));nr=unit(out*.45+R);k=rng.integers(0,len(cells),n);h=size*rng.uniform(.85,1.18,n)*np.clip(cnt/np.median(cnt),.4,1.8)**.2
        p=p-out*(h*.20*dep)[:,None];p[:,2]=np.maximum(p[:,2],h*.30);cards(ms,s.kind,p,up,nr,h*asp,h,col,np.array(cells)[k],cen)
        for f in s.extra:f(ms,lod)
        return done(ms,True)
def cluster(o,d,c,w,target,zs=1.,keepmin=.12):
    lo=o.min(0);a,b=.02,3.;K=np.array([1,4096,4096**2])
    for _ in range(22):
        h=(a+b)/2;u=np.unique(np.floor((o-lo)/[h,h,h*zs]).astype(np.int64)@K).size;a,b=(h,b) if u>target else (a,h)
    ids,inv,cnt=np.unique(np.floor((o-lo)/[h,h,h*zs]).astype(np.int64)@K,return_inverse=True,return_counts=True);n=len(ids);ww=np.bincount(inv,w,n)
    S=lambda a:np.stack([np.bincount(inv,a[:,j]*w,n) for j in range(3)],1)/ww[:,None]
    p,dd,cc=S(o),S(d),S(c);k=cnt>=max(1,np.percentile(cnt,keepmin*100));cc=np.clip(cc.mean(1,keepdims=True)/c.mean(),.6,1.25)*np.clip(cc/cc.mean(1,keepdims=True)/(c.mean(0)/c.mean()),.85,1.15);return p[k],unit(dd[k]),cc[k],ww[k]
def cards(ms,kind,p,up,nr,w,h,col,uv,cen,lift=.25):
    """quads standing on 'up', facing 'nr', wound to face away from the crown centre, lit by soft crown normals. uv (n,4): u0,v0,u1,v1"""
    n=len(p);s=unit(np.cross(up,nr));g=np.cross(s,up);cen=np.asarray(cen);out=p-cen;f=(g*out).sum(1)<0;s[f]*=-1;w=np.broadcast_to(w,(n,))[:,None];h=np.broadcast_to(h,(n,))[:,None];a=s*w/2;b=up*h/2
    V=np.stack([p-a-b,p+a-b,p+a+b,p-a+b],1);nv=unit(unit(V-(cen if cen.ndim==1 else cen[:,None]))+Z*lift);u0,v0,u1,v1=uv.T;U=np.stack([np.stack([u0,v0],1),np.stack([u1,v0],1),np.stack([u1,v1],1),np.stack([u0,v1],1)],1)
    ms.add(V.reshape(-1,3),(np.array([[0,1,2],[0,2,3]])[None]+np.arange(n)[:,None,None]*4).reshape(-1,3),'card_'+kind,np.repeat(np.clip(col,0,1),4,0),U.reshape(-1,2),True,nv.reshape(-1,3))
def resample(p,r,M,pw=1.):
    s=np.concatenate([[0],np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]);t=s[-1]*np.linspace(0,1,M)**pw;return np.stack([np.interp(t,s,p[:,j]) for j in range(3)],1),np.interp(t,s,r)
def wood(ms,s,lod,rmin):
    """reduced bark: few sides and rings, thin wood left out"""
    G={}
    if s.sk is not None:
        sk=s.sk
        for q,c in enumerate(pl.chains(sk)):
            if q and sk.par[c[0]]>=0:c=[sk.par[c[0]]]+c
            p=sk.p[c];r=sk.r[c].copy()
            if q and len(r)>1:r[0]=min(r[0],r[1])*.8
            r[-1]*=.4;rm=r.max();l=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
            if rm<rmin or l<.3:continue
            if lod: sd,M=(9,9) if q==0 else (6,7) if rm>.09 else (4,5) if rm>.04 else (3,4)
            else: sd,M=(6,4) if q==0 else (3,3)
            G.setdefault((sd,M,q==0),[]).append(np.column_stack(resample(p,r,M,1.25 if q==0 else 1.)))
    for (sd,M,tr),L in sorted(G.items(),key=lambda x:-x[0][0]): a=np.stack(L);tubes(ms,a[...,:3],a[...,3],sd,s.bark,wrap=sd>=6,tweak=s.fl if tr and lod else None)
    for P,R,sd,mat,col in s.w:
        k=R.max(1)>=rmin
        if k.any():
            M=min(P.shape[1],4 if lod else 3);q=np.linspace(0,P.shape[1]-1,M).round().astype(int);tubes(ms,P[k][:,q],R[k][:,q],3,mat,None if col is None else np.broadcast_to(np.asarray(col).reshape(-1,3).mean(0),(3,)),uvsize=SIZE.get(mat,.5))
def done(ms,normals=False):
    _barks()
    for n in ms.mats:
        if n in MY:leafmat(n)
        elif n.startswith('card_'):cardmat(n[5:])
    return ms.build(normals=True) if normals else ms.build()
# ------------------------------------------------------------------ card sheets: real twigs laid out on a square board of S metres, photographed straight on
SHEET={}  # kind: (S metres, draw(ms,rng), cells [(u0,v0,u1,v1)])
def grid(nx,ny,e=.004): return [(i/nx+e,j/ny+e,(i+1)/nx-e,(j+1)/ny-e) for j in range(ny) for i in range(nx)]
G4=grid(2,2)
def sheet(kind,res=2048):
    path=TEX+f'leaf_{kind}.png'
    if os.path.exists(path) and kind not in os.environ.get('RECARD','').split(','):return path
    if kind in _shot:return path
    _shot.add(kind);import fcntl,preview
    S,draw,mat=SHEET[kind];old=bpy.context.window.scene if bpy.context.window else bpy.context.scene;sc=bpy.data.scenes.new('card');bpy.context.window.scene=sc;ms=Mesh('sheet');draw(ms,np.random.default_rng(sum(map(ord,kind))));_barks()
    for n in ms.mats:
        if n in MY:leafmat(n)
    o=ms.build();w=bpy.data.worlds.new('cardw');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1.
    cd=bpy.data.cameras.new('cardc');cd.type='ORTHO';cd.ortho_scale=S;c=bpy.data.objects.new('cardc',cd);sc.collection.objects.link(c);c.location=(S/2,-6,S/2);c.rotation_euler=(math.pi/2,0,0);sc.camera=c
    preview.cycles(res,res,32);sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';tmp=path+'.tmp.png';sc.render.filepath=tmp
    with open('/tmp/tsinghua_gpu.lock','w') as f: fcntl.flock(f,fcntl.LOCK_EX);bpy.ops.render.render(write_still=True,scene=sc.name)
    im=bpy.data.images.load(tmp);a=np.empty(res*res*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);os.remove(tmp);a=a.reshape(res,res,4);al=a[...,3];k=al>.35;rgb=a[...,:3];L=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    # a card gets no light through the leaf, so its mean is lifted a little over the leaf colour
    g=k&(L[...,1]>L[...,0]*1.05)&(L[...,1]>L[...,2]*1.2);L=L*np.array(MY[mat][0]).mean()*.98*LIFT.get(kind,1.)/max(L[g].mean(),1e-4);L[L[...,0]>L[...,1]*1.5]*=1.3;rgb=np.where(L<=.0031308,L*12.92,1.055*np.clip(L,0,1)**(1/2.4)-.055)
    # bleed colour into the empty part, coarse to fine
    lv=[];x=rgb*k[...,None];y=k.astype(np.float32)
    while x.shape[0]>1: lv.append((x,y));x=x.reshape(x.shape[0]//2,2,x.shape[1]//2,2,3).sum((1,3));y=y.reshape(y.shape[0]//2,2,y.shape[1]//2,2).sum((1,3))
    f=x/max(y.max(),1e-6)
    for x,y in lv[::-1]: f=np.repeat(np.repeat(f,2,0),2,1);f=np.where(y[...,None]>0,x/np.maximum(y,1e-6)[...,None],f)
    pl._save(path,np.concatenate([f,al[...,None]],-1)[::-1]);bpy.context.window.scene=old
    for q in(o,c):bpy.data.objects.remove(q)
    bpy.data.scenes.remove(sc);print('SHEET',kind,round(float(k.mean()),2),flush=True);return path
_shot=set();LIFT={'willow':.76,'hedge_box':1.7,'shrub_ball':1.7,'lotus':1.3,'reed':1.05,'reed1':1.05}  # card brightness against the modelled leaves, by eye in Cycles
def cardmat(kind):
    """cut-out card; a share of the light passes through, as it does through leaves"""
    n='card_'+kind
    if n in kit._m:return kit._m[n]
    p=sheet(kind);m=bpy.data.materials.new(n);kit._m[n]=m;m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];N=nt.nodes.new;L=nt.links.new;i=N('ShaderNodeTexImage');i.image=bpy.data.images.load(p,check_existing=True);v=N('ShaderNodeVertexColor');v.layer_name='Col'
    x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1.;L(i.outputs[0],x.inputs[6]);L(v.outputs[0],x.inputs[7]);L(x.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7;b.inputs['Specular IOR Level'].default_value=.15
    q=N('ShaderNodeVectorMath');q.operation='MULTIPLY';q.inputs[1].default_value=(1.35,1.65,.85);L(x.outputs[2],q.inputs[0]);t=N('ShaderNodeBsdfTranslucent');L(q.outputs[0],t.inputs[0]);a=N('ShaderNodeMixShader');a.inputs[0].default_value=.38;L(b.outputs[0],a.inputs[1]);L(t.outputs[0],a.inputs[2])
    g=N('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.42;L(i.outputs[1],g.inputs[0]);tr=N('ShaderNodeBsdfTransparent');c=N('ShaderNodeMixShader');L(g.outputs[0],c.inputs[0]);L(tr.outputs[0],c.inputs[1]);L(a.outputs[0],c.inputs[2]);L(c.outputs[0],out.inputs[0]);return m
def facing(rng,n,j=.45): return F_+rng.standard_normal((n,3))*j
def sprig(rng,x,z,size,n=14,spread=(35,70),L=(.28,.46),taper=.5,flat=.35,stem=.82,wander=.22,curve=.0):
    """a flat branch: stem upwards from the bottom edge of the cell at (x,z) and side shoots; returns polylines, radii"""
    a=grow(np.array([[x,0,z+.015*size]]),(Z+X*rng.normal(0,.06))[None],stem*size,10,rng,wander=wander*.6);t=np.linspace(.08,.97,n);p,tt=sample(a,np.zeros(n,int),t);sg=np.where(np.arange(n)%2,1.,-1.);an=np.radians(rng.uniform(*spread,n))
    d=np.stack([np.sin(an)*sg,rng.normal(0,flat,n),np.cos(an)],1);l=np.interp(t,[0,.35,1],[.8,1.,taper])*rng.uniform(*L,n)*size;P=grow(p,d,l,6,rng,wander=wander,trop=Z*curve);k=P[...,0];h=size*.485;P[...,0]=x+np.clip(k-x,-h,h);P[...,2]=np.minimum(P[...,2],z+size*.975);return a,P
def solid(sk): sk.p=np.array(sk.p);sk.par=np.array(sk.par);q=np.maximum(sk.par,0);sk.dir=unit(sk.p-sk.p[q]+1e-9*Z);return sk
# ------------------------------------------------------------------ 垂柳 weeping willow
def fol_willow(s,P,rng,per,face=False,low=None,mat='leaf_wil'):
    i,p,tt,sd,t=stations(P,rng,per,t0=.05);N=len(p);tc=np.exp(rng.standard_normal((len(P),1))*.12)[i];col=patchy(rng,p,tint(rng,mat,N,.14,.10,.010)*tc,2.5)*(.86+.30*t[:,None])
    d=unit(tt*rng.uniform(.7,1.4,(N,1))+sd*(np.array([.62,.22,.62]) if face else .62)-Z*.30);up=facing(rng,N,.5) if face else unit(sd+Z*.6+rng.standard_normal((N,3))*.35);l=rng.uniform(.085,.150,N)*(1.08-.3*t)*(1. if face else 1.22);w=l*rng.uniform(.125,.185,N)*(1. if face else 1.30)      # a little larger than life: the budget of leaves is a third of a real crown
    lo=np.ones(N,bool) if low is None else low(p)|(rng.random(N)<.05)
    s.leaf(p[lo],d[lo],up[lo],l[lo],w[lo],LANCE,mat,col[lo],.18,1.);k=~lo;s.leaf(p[k],d[k],up[k],l[k],w[k]*1.5,SPIKE,mat,col[k],0.,0)
def _willow(seed):
    """leaning dark trunk, a few heavy winding limbs that rise, turn level and nod; every arching branch carries its own cascade, so the crown is a pile of domes with uneven tails"""
    rng=np.random.default_rng([4101,4107][seed%2]);H,R,lean,zf,rt=[(11.4,4.5,.30,2.7,.33),(9.4,3.7,.10,2.2,.22)][seed%2];s=Plant(f'willow_{seed}','willow','bark_willow',rng);sk=Skel();D=.24;az=rng.uniform(0,6.28);La=np.array([math.cos(az),math.sin(az),0]);ph=rng.uniform(0,6,2)
    T=[La*(lean*z-.035*lean/.3*z*z*.5)+np.array([.10*math.sin(z*1.4+ph[0]),.10*math.sin(z*1.1+ph[1]),0])*min(max(z,0),1)+Z*z for z in np.arange(-.2,zf+.01,D)];tp=sk.chain(T,-1);top=T[-1];host=[]
    def branch(n0,d,L,trop,w): P=grow(sk.p[n0][None],np.asarray(d)[None],L,max(3,int(L/D)+1),rng,trop=trop,wander=w)[0];e=len(sk.p);sk.chain(P[1:],n0);return list(range(e,len(sk.p)))
    A=lambda a,el:np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)])
    nl=[5,4][seed%2];limbs=[]
    for k in range(nl):  # side limbs
        a=az+k*2*math.pi/nl+rng.normal(0,.22);el=math.radians([44,66,54,70,58][k%5]+rng.normal(0,4));L=R*rng.uniform(.84,1.0)/math.cos(el)**.55;sd=np.array([-math.sin(a),math.cos(a),0]);w=rng.uniform(0,6.28);o=A(a,0)
        limbs.append((branch(tp-int(rng.integers(0,4))*(k>0),A(a,el),L,lambda t:Z*(1.0 if t<.5 else -1.6)+sd*2.2*math.cos(w+t*8)+o*.5,.16),a,0))
    limbs.append((branch(tp,unit(Z+La*.10+rnd_unit(rng,1)[0]*.12),(H-zf)*.95,lambda t:np.array([math.cos(ph[0]+t*7),math.sin(ph[0]+t*7),.4])*1.5,.14),0,1))
    for ids,a,lead in limbs:
        ns=13 if lead else 8
        for j in range(ns):
            t=(.18+.82*(j+.6)/ns) if lead else (.22+.78*(j+.6)/ns);n0=ids[min(int(t*len(ids)),len(ids)-1)];z=sk.p[n0][2];f=(z-zf)/(H-zf)
            b=(j*2.4+rng.normal(0,.3)) if lead else a+(1 if j%2 else -1)*math.radians(rng.uniform(25,78))*(1-.35*t);el=math.radians(rng.uniform(28,58) if not lead else rng.uniform(28,52)+26*f);L=rng.uniform(.42,.66)*R*(1.15-.45*(f if lead else t));o=A(b,0)
            q=branch(n0,A(b,el),L,lambda t:Z*(.6 if t<.35 else -3.)+o*.6,.22);room=sk.p[q[-1]][2]
            nt=int(rng.integers(4,7))
            for m in range(nt):
                u=.25+.75*(m+rng.random())/nt;n1=q[min(int(u*len(q)),len(q)-1)];c=b+(1 if m%2 else -1)*math.radians(rng.uniform(15,85));host.append(branch(n1,A(c,math.radians(rng.uniform(5,45))),rng.uniform(.6,1.35)*R/4.5,lambda t:-Z*2.4*t,.25))
            host.append(q[len(q)//5:])
    solid(sk);pl.radii(sk,.0115,rt);pl.smooth_nodes(sk,3);sk.r=np.maximum(sk.r,.006);s.sk=sk;s.fl=pl.flare(rng,.32,.70)
    # cascades: the shoots of one branch hang to about the same height, neighbours differ
    O=[];Dr=[];Le=[];cen=top*[1,1,0];hid=[]
    for h,ids in enumerate(host):
        q=sk.p[ids];n=int(rng.integers(13,19)*max(1,.12*len(ids)));t=rng.random(n)**.7*(len(q)-1.001);k=t.astype(int);fr=(t-k)[:,None];o=q[k]*(1-fr)+q[np.minimum(k+1,len(q)-1)]*fr;tan=unit(q[np.minimum(k+1,len(q)-1)]-q[k]+1e-6);rr=np.hypot(*(q[-1]-cen)[:2])/R
        floor=rng.uniform(.7,2.6)+1.6*max(0,.55-rr);lh=min(max(q[-1][2]-floor,.8),rng.uniform(1.3,3.9)*(.62+.48*min(rr,1)))
        O.append(o);Dr.append(unit(tan*.6+unit((o-cen)*[1,1,.0]+1e-6)*.5+rnd_unit(rng,n)*[.6,.6,.2]+Z*rng.uniform(.0,.7,(n,1))));Le.append(lh*rng.uniform(.4,1.08,n));hid+=[h]*n
    O,Dr,Le=np.concatenate(O),np.concatenate(Dr),np.concatenate(Le);hid=np.array(hid);n=len(O);sw=(rng.normal(0,.35,(len(host),3))[hid]+rng.normal(0,.22,(n,3)))*[1,1,0]
    P=grow(O,Dr,Le,11,rng,trop=lambda t:np.array([0,0,-8. if t<.5 else -9.])+sw,wander=.11)
    # short sprays that stand on the arches, so the top is feathery and not a bare hoop
    m=520;h=rng.integers(0,len(host),m);a=np.array([sk.p[host[k][int(rng.integers(0,len(host[k])))]] for k in h]);Le2=rng.uniform(.35,1.0,m);P2=grow(a,unit(unit((a-cen)*[1,1,0]+1e-6)*.4+rnd_unit(rng,m)*.8+Z*.75),Le2,11,rng,trop=lambda t:-Z*(1.+7*t),wander=.12);P=np.concatenate([P,P2]);Le=np.concatenate([Le,Le2]);s.P=P;s.Le=Le;s.R=np.linspace(.0036,.0011,11);s.cen=cen;s.H=H;return s
def willow(seed,lod):
    s=_willow(seed);rng=s.rng;P=s.P;n=len(P)
    if lod==2:
        wisps(s,P,.0052,(.150,.150,.060),[0,1,2,4,7,10]);k=(338000-n*5-62000)/(s.Le.sum()*1.24);fol_willow(s,P,rng,min(k,48),low=lambda p:p[:,2]<3.6);return s.fine()
    ms=Mesh(f'{s.name}_l{lod}');wood(ms,s,lod,(.046,.031)[seed%2] if lod else (.17,.12)[seed%2]);m=(720,770)[seed%2] if lod else 98;g=4 if lod else 3
    w=s.Le**1.1;pick=rng.choice(n,m,False,w/w.sum()) if lod else spread(P[:,5],s.Le,m);Q=P[pick][:,np.linspace(0,10,g).round().astype(int) if lod else [0,3,10]];ribbon(ms,s,Q,.50 if lod else 2.0,rng,6,1 if lod else 3,'willow',lod);return done(ms,True)
def spread(p,L,m):
    """m of the longer shoots, evenly spread through the crown (farthest point first)"""
    c=np.flatnonzero(L>=np.percentile(L,45));q=p[c];k=[int(q[:,2].argmax())];d=np.linalg.norm(q-q[k[0]],axis=1)
    for _ in range(m-1):k.append(int(d.argmax()));d=np.minimum(d,np.linalg.norm(q-q[k[-1]],axis=1))
    return c[k]
def ribbon(ms,s,Q,width,rng,cols,span,kind,lod):
    """hanging strips that follow the shoots, one column of the sheet each"""
    n,g,_=Q.shape;T=np.empty_like(Q);T[:,1:-1]=Q[:,2:]-Q[:,:-2];T[:,0]=Q[:,1]-Q[:,0];T[:,-1]=Q[:,-1]-Q[:,-2];T=unit(T);out=unit((Q.mean(1)-s.cen)*[1,1,0]);R=unit(rnd_unit(rng,n)*[1,1,.05]);nr=unit(out*.55+R*.8)
    sd=unit(np.cross(nr[:,None],T));f=(np.cross(T,sd)*out[:,None]).sum(-1).mean(1)<0;sd[f]*=-1;w=width*rng.uniform(.85,1.25,n)[:,None,None]*np.linspace(.8,1.05,g)[None,:,None];V=np.stack([Q-sd*w/2,Q+sd*w/2],2)
    r=np.linalg.norm((Q-s.cen)[...,:2],axis=-1)/4.5;dep=np.clip(.62+.46*r+.05*(Q[...,2]/s.H-.5),.5,1.08)*np.exp(rng.standard_normal((n,1))*.09);col=np.repeat((dep[...,None]*[1.,1.,.97])[:,:,None],2,2)
    c=rng.integers(0,cols-span+1,n);u0=c/cols+.003;u1=(c+span)/cols-.003;v=np.linspace(.997,.004,g);sg=np.linalg.norm(np.diff(Q,axis=1),axis=2).cumsum(1);v=np.concatenate([np.full((n,1),.997),.997-.99*sg/sg[:,-1:]],1);sw=rng.random(n)<.5;u0,u1=np.where(sw,u1,u0),np.where(sw,u0,u1)
    U=np.stack([np.stack([np.broadcast_to(u0[:,None],(n,g)),v],-1),np.stack([np.broadcast_to(u1[:,None],(n,g)),v],-1)],2);N=unit(unit((V-(s.cen+Z*(s.H*.45)))*[1,1,.8])+Z*.60)
    j=np.arange(g-1);F=np.concatenate([np.stack([2*j,2*j+2,2*j+3],1),np.stack([2*j,2*j+3,2*j+1],1)]);ms.add(V.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*2*g).reshape(-1,3),'card_'+kind,np.clip(col.reshape(-1,3),0,1),U.reshape(-1,2),True,N.reshape(-1,3))
def _sh_willow(ms,rng):
    s=Plant('x','willow','bark_willow',rng);o=[];l=[]
    for c in range(6):
        k=5;o.append(np.stack([.4*c+.2+np.linspace(-.125,.125,k)+rng.normal(0,.016,k),rng.uniform(-.06,.06,k),np.full(k,2.40)],1));l.append(rng.uniform(1.2,2.32,k))
    o,l=np.concatenate(o),np.concatenate(l);P=grow(o,np.tile(-Z,(len(o),1)),l,14,rng,wander=.05,trop=-Z*3);tubes(ms,P,np.linspace(.003,.0012,14)*np.ones((len(o),1)),3,'bark_willow',np.array([[.62,.66,.40]]));fol_willow(s,P,rng,40,True);s.emit(ms)
SHEET['willow']=(2.4,_sh_willow,'leaf_wil')
# ------------------------------------------------------------------ helpers for crowns and shrubs
def twiglets(sk,rng,n,rmax,cen,rad,L,mix=(.7,.55,.65,.12),trop=(0,0,-.3),M=4,inner=.25,wander=.22):
    """leafy twigs on the thin outer wood; mix = share of branch direction, outwards, random, up"""
    o,pd,_=pl.twig_sites(sk,rng,n,rmax,lambda p:np.clip(np.linalg.norm((p-cen)/rad,axis=1)-inner,.03,1)**1.4);a,b,c,u=mix;return grow(o,unit(pd*a+unit((o-cen)*[1,1,.6])*b+rnd_unit(rng,n)*c+Z*u),rng.uniform(*L,n),M,rng,trop=trop,wander=wander)
def wisps(s,P,w,col,q=None):
    """twigs so thin that two slivers will do"""
    M=P.shape[1];q=q or [0,M//2,M-1]
    for a,b,k in[(P[:,i],P[:,j],1-.6*i/M) for i,j in zip(q,q[1:])]:
        d=b-a;l=np.linalg.norm(d,axis=1);s.leaf(a,d,rnd_unit(s.rng,len(a)),l*1.04,w*k,SPIKE,'leaf_dry',np.tile(np.array([col]),(len(a),1)),0.,0);s.L[-1]['skip']=1
def capture(s,fn,*a,**k):
    """let a plants.py leaf helper fill our own leaf list"""
    old=pl.leaves
    def rec(ms,o,d,up,L,W,tpl,mat,col,droop=.15,fold=1.,**_):s.leaf(o,d,up,L,W,tpl,mat,col,droop,fold)
    pl.leaves=rec
    try:fn(None,*a,**k)
    finally:pl.leaves=old
def outw(cen): return lambda p:unit((p-cen)*[1,1,.6])
def multistem(rng,n,H,R,base,att,D=.12,el=(62,86),first=.35,rt=.10,tip=.0032,zlow=.18,dk=.26,upw=.12,cz=.51,rz=.49,lob=(26,.26,.40)):
    """several stems from one stool that fork into a common dome"""
    sk=Skel();sk.chain([[0,0,-.30]],-1);a0=rng.uniform(0,6.28);st=[]
    for k in range(n):
        a=a0+k*2.4;r=base*math.sqrt((k+.5)/n);e=math.radians(rng.uniform(*el)-14*(k/n));d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]);L=H*first*rng.uniform(.8,1.2);P=grow(np.array([[r*math.cos(a),r*math.sin(a),-.06]]),d[None],L,max(3,int(L/D)+1),rng,wander=.30,trop=Z*.3)[0];st.append(sk.chain(P,0))
    cen=np.array([0,0,H*cz]);rad=np.array([R*rng.uniform(.94,1.06),R*rng.uniform(.94,1.06),H*rz]);c,r=pl.lobes(rng,lob[0],cen,rad,-.75,lob[1:]);A,_=pl.in_lobes(rng,c,r,att);A=np.concatenate([A,cen+rnd_unit(rng,att//6)*rng.random((att//6,1))**.5*rad*.8]);A=A[A[:,2]>zlow];block=[i for i in range(len(sk.p)) if sk.p[i][2]<H*.13]
    pl.colonise(sk,A,rng,D=D,di=H*.5,dk=dk,inertia=.6,jitter=.22,trop=lambda p:np.array([0,0,upw]),start=1,block=block);pl.radii(sk,tip,rt);pl.smooth_nodes(sk,3);return sk,cen,rad
# ------------------------------------------------------------------ 旱柳 upright willow
def fol_wilhk(s,P,rng,per,face=False,low=None):
    m='leaf_wilhk';i,p,tt,sd,t=stations(P,rng,per,t0=.04);N=len(p);col=patchy(rng,p,tint(rng,m,N,.17,.12,.006),2.2)*(.84+.32*t[:,None]);d=unit(tt*rng.uniform(.5,1.1,(N,1))+sd*(np.array([.8,.3,.8]) if face else .85)-Z*rng.uniform(0,.4,(N,1)));up=facing(rng,N) if face else unit(Z*.9+sd*.3+rng.standard_normal((N,3))*.4);l=rng.uniform(.070,.120,N)*(1.05-.3*t);w=l*rng.uniform(.19,.27,N);lo=np.ones(N,bool) if low is None else low(p)
    s.leaf(p[lo],d[lo],up[lo],l[lo],w[lo],LANCE,m,col[lo],.12,1.);k=~lo;s.leaf(p[k],d[k],up[k],l[k],w[k]*1.5,SPIKE,m,col[k],0.,0)
def willow_hk(seed,lod):
    """broad oval crown on rising limbs, feathery sprays that stand up and only nod at the tips"""
    H,R,rt,zf,n=[(13.2,4.9,.31,2.7,10200),(10.6,3.7,.20,2.2,8600)][seed%2];rng,ms,sk,cen,rad,_=pl.broadleaf(f'willow_hk_{seed}',4210+seed*7,H,R,rt,zf,'bark_willow_hk',(4,50,70,2.4,4.2),.52,(44,.17,.28),(4200,350),D=.27,dk=.50,upw=.24,tip=.0050,zmin=-.62,zlow=2.6,lean=.05,trunk_wave=.09)
    s=Plant(f'willow_hk_{seed}','willow_hk','bark_willow_hk',rng);s.sk=sk;s.fl=pl.flare(np.random.default_rng(3));P=twiglets(sk,rng,n,.022,cen,rad,(.40,1.25),(.75,.35,.60,.35),lambda t:Z*(-.2-2.2*t),5,.0);wisps(s,P,.0062,(.10,.085,.05))
    fol_wilhk(s,P,rng,(31 if seed%2==0 else 36) if lod==2 else 9,low=(lambda p:p[:,2]<3.8) if lod==2 else None)
    if lod==2: s.sk=None;ms.nr=ms.nr;[tubes(ms,*w[:3],w[3],w[4]) for w in s.w];s.emit(ms);return done(ms)
    return s.light(lod,(.036,.032)[seed%2] if lod else .15,(2200,2450)[seed%2] if lod else 180,.92 if lod else 2.7,G4,dirw=.7,dark=.46,zs=1.1)
def _sh_wilhk(ms,rng):
    s=Plant('x','willow_hk','bark_willow_hk',rng)
    for x,z in((.5,0),(1.5,0),(.5,1),(1.5,1)):
        a,P=sprig(rng,x,z,1.,34,(16,58),(.24,.50),.6,.3,.74,.2,-.3);tubes(ms,a,np.linspace(.008,.003,10)[None],5,s.bark);tubes(ms,P,np.linspace(.0032,.001,6)*np.ones((len(P),1)),3,s.bark);fol_wilhk(s,np.concatenate([P,a[:,4:]]),rng,34,True)if 0 else (fol_wilhk(s,P,rng,52,True),fol_wilhk(s,a[:,3:],rng,36,True))
    s.emit(ms)
SHEET['willow_hk']=(2.,_sh_wilhk,'leaf_wilhk')
# ------------------------------------------------------------------ 紫丁香 lilac: grey stems, round dense head, opposite heart leaves broader than long, last year's / green seed heads
def fol_lilac(s,P,rng,per,face=False,cen=None,rich=.5):
    m='leaf_lilac';i,p,tt,sd,t=stations(P,rng,per,'opp',t0=.15);N=len(p);d=unit(tt*.55+sd*(np.array([1,.3,1]) if face else 1.)-Z*rng.uniform(.0,.5,(N,1)));up=facing(rng,N,.4) if face else unit(Z*.9+unit(p-cen)*.6+rng.standard_normal((N,3))*.35);l=rng.uniform(.055,.098,N)*(1.05-.35*t);w=l*rng.uniform(1.0,1.18,N);col=patchy(rng,p,tint(rng,m,N,.16,.12,.004),.9)*(.82+.42*t[:,None]);o=p+d*.018;k=rng.random(N)<rich
    for q,T in((k,LILAC),(~k,LILAC4)):s.leaf(o[q],d[q],up[q],l[q],w[q],T,m,col[q],.22,rng.uniform(.6,2.2,q.sum()))
def panicles(s,rng,o,L,col,n=60):
    k=len(o);i=np.repeat(np.arange(k),n);t=rng.random(len(i));a=rnd_unit(rng,len(i));p=o[i]+Z*(t*L[i])[:,None]*.95+a*[1,1,.3]*((1-t)*.30*L[i]+.008)[:,None];s.leaf(p,unit(a+Z*.9),rnd_unit(rng,len(i)),.016,.007,LANCE,'leaf_dry',np.array(col)*np.exp(rng.standard_normal((len(i),1))*.3),0.);s.L[-1]['skip']=1
def lilac(seed,lod):
    rng=np.random.default_rng(4300+seed);H,R,n=[(3.3,1.45,7),(2.5,1.15,9)][seed%2];s=Plant(f'lilac_{seed}','lilac','bark_shrub',rng);sk,cen,rad=multistem(rng,n,H,R,.24,2600,rt=.085 if seed==0 else .07);s.sk=sk;m=[3000,2100][seed%2];P=twiglets(sk,rng,m,.011,cen,rad,(.10,.34),(.7,.6,.5,.35),Z*.2,4,.2);s.tubes(P[:,[0,1,3]],np.array([.0030,.0024,.0013])*np.ones((m,1)),3);fol_lilac(s,P,rng,23,cen=cen,rich=.35)
    if lod==2:
        k=np.where((P[:,-1,2]>H*.55))[0];k=rng.choice(k,26,False);panicles(s,rng,P[k,-1],rng.uniform(.10,.17,26),(.15,.17,.05));return s.fine()
    return s.light(lod,.011 if lod else .03,820 if lod else 85,.50 if lod else 1.15,G4,dirw=.45,dark=.42,cen_z=.4)
def leafy_sheet(fol,bark,size,n,spread,L,per,flat=.3,**kw):
    def draw(ms,rng):
        s=Plant('x','x',bark,rng)
        for x,z in((.5,0),(1.5,0),(.5,1),(1.5,1)):
            a,P=sprig(rng,x*size,z*size,size,n,spread,L,flat=flat,**kw);tubes(ms,a,np.linspace(.007,.003,10)[None]*size/.6,5,bark);tubes(ms,P,np.linspace(.0026,.0011,6)*np.ones((len(P),1)),3,bark);fol(s,P,rng,per,True);fol(s,a[:,3:],rng,per,True)
        s.emit(ms)
    return draw
SHEET['lilac']=(1.2,leafy_sheet(fol_lilac,'bark_shrub',.6,11,(30,66),(.30,.46),24),'leaf_lilac')
# ------------------------------------------------------------------ 紫荆 redbud: a vase of straight stems, big glossy round hearts in two rows, flat pods along the old wood
def fol_redbud(s,P,rng,per,face=False,cen=None,rich=.6):
    m='leaf_redbud';i,p,tt,sd,t=stations(P,rng,per,'dist',t0=.10);N=len(p);d=unit(tt*.5+sd*(np.array([1,.3,1]) if face else 1.)-Z*rng.uniform(.15,.75,(N,1)));up=facing(rng,N,.35) if face else unit(Z*.8+unit((p-cen)*[1,1,.4])*.8+rng.standard_normal((N,3))*.3);l=rng.uniform(.075,.118,N)*(1.06-.35*t);w=l*rng.uniform(1.0,1.12,N);col=patchy(rng,p,tint(rng,m,N,.15,.12,.004),.9)*(.84+.40*t[:,None]);o=p+d*.028;k=rng.random(N)<rich
    for q,T in((k,HEART),(~k,HEART4)):s.leaf(o[q],d[q],up[q],l[q],w[q],T,m,col[q],.16,rng.uniform(.4,2.,q.sum()))
def redbud(seed,lod):
    rng=np.random.default_rng(4400+seed);H,n,m=[(2.8,17,408),(2.2,22,374)][seed%2];s=Plant(f'redbud_{seed}','redbud','bark_shrub',rng);a=np.arange(n)*2.4+rng.normal(0,.2,n);f=np.sqrt((np.arange(n)+.5)/n);el=np.radians(88-[43,33][seed%2]*f+rng.normal(0,3,n));d=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],1);p0=np.stack([np.cos(a)*f*.17,np.sin(a)*f*.17,np.full(n,-.05)],1);L=H*rng.uniform(.78,1.03,n)
    S=grow(p0,d,L,10,rng,trop=lambda t:Z*(.35 if t<.6 else -.1),wander=.16);s.tubes(S,np.linspace(.019,.004,10)*rng.uniform(.75,1.25,(n,1)),6);i=np.repeat(np.arange(n),m//n);t=rng.uniform(.22,.95,len(i));p,tt=sample(S,i,t);Q=grow(p,unit(tt*.95+rnd_unit(rng,len(i))*.8+unit(p*[1,1,0]+1e-6)*.35),rng.uniform(.35,.85,len(i))*H/2.7*(1.1-.6*t),6,rng,trop=lambda t:-Z*.5*t,wander=.22);s.tubes(Q,np.linspace(.0055,.0016,6)*np.ones((len(Q),1)),4)
    cen=np.array([0,0,H*.35]);up=S[:,4:];fol_redbud(s,Q,rng,23,cen=cen);fol_redbud(s,up,rng,20,cen=cen)
    if lod==2:
        k=34;p,_=sample(S,rng.integers(0,n,k),rng.uniform(.18,.62,k));j=np.repeat(np.arange(k),7);d=unit(rnd_unit(rng,len(j))*[.7,.7,.3]-Z);s.leaf(p[j]+rng.normal(0,.008,(len(j),3)),d,rnd_unit(rng,len(j)),rng.uniform(.07,.11,len(j)),.014,LANCE4,'leaf_dry',tint(rng,(.12,.17,.045),len(j),.15,.1),.05);s.L[-1]['skip']=1;return s.fine()
    return s.light(lod,.0085 if lod else .015,620 if lod else 80,.60 if lod else 1.05,G4,dirw=.6,dark=.46,cen_z=.3)
SHEET['redbud']=(1.4,leafy_sheet(fol_redbud,'bark_shrub',.7,8,(35,68),(.30,.44),22),'leaf_redbud')
# ------------------------------------------------------------------ 连翘 forsythia (_0): long yellow-brown canes that arch to the ground;  迎春 winter jasmine (_1): green whips, a low cascading mound, tiny leaves in threes
def fol_forsy(s,P,rng,per,face=False,cen=None):
    m='leaf_forsy';i,p,tt,sd,t=stations(P,rng,per,'opp',t0=.06);N=len(p);d=unit(tt*.7+sd*(np.array([1,.3,1]) if face else 1.)-Z*rng.uniform(-.1,.3,(N,1)));up=facing(rng,N,.4) if face else unit(Z*.9+unit((p-cen)*[1,1,.5])*.6+rng.standard_normal((N,3))*.35);l=rng.uniform(.045,.088,N)*(1.05-.4*t);col=patchy(rng,p,tint(rng,m,N,.16,.12,.01),.8)*(.84+.38*t[:,None]);s.leaf(p+d*.008,d,up,l,l*rng.uniform(.42,.54,N),OVATE,m,col,.15,rng.uniform(.6,2.4,N))
def fol_jasmin(s,P,rng,per,face=False,cen=None):
    m='leaf_jasmin';i,p,tt,sd,t=stations(P,rng,per,'opp',t0=.04);N=len(p);d0=unit(tt*.5+sd*(np.array([1,.3,1]) if face else 1.)+Z*.1);col0=patchy(rng,p,tint(rng,m,N,.16,.12,.004),.6)*(.80+.5*t[:,None]);l0=rng.uniform(.015,.027,N)
    for a,k in((0,1.15),(1,.85),(-1,.85)):
        sv=unit(np.cross(d0,facing(rng,N,.2) if face else Z+rng.standard_normal((N,3))*.2));d=unit(d0+sv*a*.95);s.leaf(p+d0*.006,d,facing(rng,N,.4) if face else unit(Z+rng.standard_normal((N,3))*.45+(0 if cen is None else unit(p-cen)*.6)),l0*k,l0*k*.48,KITE,m,col0,.1,1.2)
def forsythia(seed,lod):
    rng=np.random.default_rng(4500+seed)
    if seed%2==0:
        s=Plant(f'forsythia_{seed}','forsythia','bark_shrub',rng);n=44;H=2.0;a=np.arange(n)*2.4+rng.normal(0,.25,n);el=np.radians(rng.uniform(52,84,n));d=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],1);p0=np.concatenate([rng.normal(0,.13,(n,2)),np.full((n,1),-.05)],1);L=rng.uniform(1.7,2.7,n);S=grow(p0,d,L,16,rng,trop=lambda t:-Z*(.9+6.5*max(0,t-.28)),wander=.16);S[...,2]=np.maximum(S[...,2],.03+.05*rng.random(S.shape[:2]))*(1-(np.arange(16)==0))-.05*(np.arange(16)==0)
        s.tubes(S,np.linspace(.0085,.0022,16)*np.ones((n,1)),5,col=np.array([[1.05,.95,.72]]));m=1150;i=rng.integers(0,n,m);t=rng.uniform(.10,.95,m);p,tt=sample(S,i,t);Q=grow(p,unit(tt*.6+rnd_unit(rng,m)*.7+Z*.55),rng.uniform(.16,.50,m),5,rng,trop=-Z*.8,wander=.2);s.tubes(Q,np.linspace(.0030,.0011,5)*np.ones((m,1)),3,col=np.array([[1.05,.95,.72]]));cen=np.array([0,0,.6]);fol_forsy(s,Q,rng,27,cen=cen);fol_forsy(s,S[:,3:],rng,22,cen=cen)
        if lod==2:return s.fine()
        return s.light(lod,.0060 if lod else 1,640 if lod else 85,.48 if lod else .95,G4,dirw=.65,dark=.44,cen_z=.2)
    s=Plant(f'forsythia_{seed}','forsythia1','bark_shrub',rng);n=290;a=rng.uniform(0,6.28,n);el=np.radians(rng.uniform(34,78,n));d=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],1);p0=np.concatenate([rng.normal(0,.24,(n,2)),np.full((n,1),-.03)],1);L=rng.uniform(.9,1.75,n);S=grow(p0,d,L,16,rng,trop=lambda t:-Z*(.9+5.5*max(0,t-.22)),wander=.14);S[:,1:,2]=np.maximum(S[:,1:,2],.02+.04*rng.random((n,15)));s.tubes(S,np.linspace(.0034,.0013,16)*np.ones((n,1)),3,'leaf_jasmin',col=np.array([[.060,.105,.030]]));fol_jasmin(s,S[:,2:],rng,34,cen=np.array([0,0,.2]))
    m=1000;i=rng.integers(0,n,m);p,tt=sample(S,i,rng.uniform(.25,.8,m));Q=grow(p,unit(tt*.4+rnd_unit(rng,m)*.6+Z*.6),rng.uniform(.10,.30,m),4,rng,trop=-Z*1.5,wander=.2);s.tubes(Q,np.linspace(.0018,.0009,4)*np.ones((m,1)),3,'leaf_jasmin',col=np.array([[.060,.105,.030]]));fol_jasmin(s,Q,rng,40,cen=np.array([0,0,.2]))
    if lod==2:return s.fine()
    return s.light(lod,1,420 if lod else 70,.34 if lod else .62,G4,dirw=.75,dark=.45,cen_z=0)
SHEET['forsythia']=(1.1,leafy_sheet(fol_forsy,'bark_shrub',.55,10,(28,58),(.30,.48),26,curve=-.3),'leaf_forsy')
SHEET['forsythia1']=(.8,leafy_sheet(fol_jasmin,'bark_shrub',.4,12,(20,55),(.30,.55),46,curve=-.4),'leaf_jasmin')
# ------------------------------------------------------------------ 月季 garden rose: stiff green canes, five dark glossy leaflets, red young tips, large double flowers
PETAL=leafshape([(.18,.30),(.62,.52),(.95,.34)],.55,.55)
def blooms(s,rng,o,ax,D,cols,open_=1.):
    """double flowers: petals in a spiral, the heart closed, the outer ones laid back"""
    n=len(o);K=22;i=np.repeat(np.arange(n),K);k=np.tile(np.arange(K),n);f=(k+.5)/K;a=k*2.4+rng.uniform(0,6.28,n)[i];x=unit(np.cross(ax,rnd_unit(rng,n)));y=np.cross(ax,x);r=x[i]*np.cos(a)[:,None]+y[i]*np.sin(a)[:,None];op=np.radians(8+80*f**1.5*np.broadcast_to(open_,(n,))[i]+rng.normal(0,5,len(i)))
    d=r*np.sin(op)[:,None]+ax[i]*np.cos(op)[:,None];up=-r*np.cos(op)[:,None]+ax[i]*np.sin(op)[:,None];L=np.broadcast_to(D,(n,))[i]*(.34+.22*f);c=cols[i]*np.exp(rng.standard_normal((len(i),1))*.10)*(.72+.42*f[:,None]);s.leaf(o[i]+r*(.10*f*np.broadcast_to(D,(n,))[i])[:,None],d,up,L,L*1.15,PETAL,'leaf_petal',np.clip(c,0,.9),-.10,1.)
def fol_rose(s,P,rng,per,face=False,cen=None):
    m='leaf_rose';i,p,tt,sd,t=stations(P,rng,per,'spiral',t0=.05);N=len(p);d=unit(tt*.45+sd*(np.array([1,.3,1]) if face else 1.)-Z*rng.uniform(-.1,.3,(N,1)));up=facing(rng,N,.35) if face else unit(Z*1.1+unit((p-cen)*[1,1,.4])*.6+rng.standard_normal((N,3))*.3);c=patchy(rng,p,tint(rng,m,N,.16,.12,.006),.5)*(.9+.3*t[:,None]);y=(t>.80)&(rng.random(N)<.6);c[y]=c[y]*np.array([2.3,.95,1.1]);capture(s,pl.compound,p,d,up,rng.uniform(.085,.135,N)*(1.05-.3*t),rng,m,c,2,(.42,.27),True,58,OVATE)
ROSE=[[(.42,.012,.022),(.55,.10,.17),(.42,.012,.022)],[(.62,.26,.30),(.66,.42,.10),(.60,.14,.20)]]
def rose(seed,lod):
    rng=np.random.default_rng(4600+seed);s=Plant(f'rose_{seed}','rose','leaf_rose',rng);H=[.95,.80][seed%2];n=15;a=np.arange(n)*2.4+rng.normal(0,.3,n);f=np.sqrt((np.arange(n)+.5)/n);el=np.radians(86-34*f);d=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],1);p0=np.stack([np.cos(a)*f*.22,np.sin(a)*f*.22,np.full(n,-.03)],1);green=np.array([[.075,.090,.032]]);S=grow(p0,d,H*rng.uniform(.62,.92,n),7,rng,wander=.18,trop=Z*.3);s.tubes(S,np.linspace(.0070,.0036,7)*np.ones((n,1)),5,'leaf_rose',green)
    m=92;i=np.concatenate([np.arange(n),rng.integers(0,n,m-n)]);t=np.concatenate([np.full(n,.99),rng.uniform(.25,.95,m-n)]);p,tt=sample(S,i,t);Q=grow(p,unit(tt*.8+rnd_unit(rng,m)*.55+unit(p*[1,1,0]+1e-6)*.15+Z*.45),rng.uniform(.16,.32,m),6,rng,wander=.15,trop=Z*.5);s.tubes(Q,np.linspace(.0036,.0022,6)*np.ones((m,1)),4,'leaf_rose',green);cen=np.array([0,0,H*.3]);fol_rose(s,Q,rng,42,cen=cen);fol_rose(s,S[:,1:],rng,26,cen=cen)
    k=rng.permutation(m)[:24];k=k[np.argsort(-Q[k,-1,2])];ax=unit(Q[k,-1]-Q[k,-2]+Z*.03+unit((Q[k,-1]-cen)*[1,1,0])*.012);pal=np.array(ROSE[seed%2]);cols=pal[rng.integers(0,3,24)];o=Q[k,-1]+ax*.01;big=16
    if lod==2:
        blooms(s,rng,o[:big],ax[:big],rng.uniform(.085,.115,big),cols[:big],rng.uniform(.65,1.1,big));b=24-big;s.leaf(np.repeat(o[big:],5,0),unit(np.repeat(ax[big:],5,0)+rnd_unit(rng,b*5)*.18),rnd_unit(rng,b*5),.034,.018,PETAL,'leaf_petal',np.repeat(cols[big:],5,0),-.15);return s.fine()
    def fl(ms,lv):
        q=big if lv else 9;c0=G4[3];u0,v0=c0[0],c0[1];e=.121;j=[(.5+.125*(2*int(x)),.5+.125*2*int(y)) for x,y in((0,0),(1,0),(0,1),(1,1))];kk=rng.integers(0,2,q)+2*(seed%2);uv=np.array([(j[x][0]+.004,j[x][1]+.004,j[x][0]+.246,j[x][1]+.246) for x in kk]);u=unit(np.cross(ax[:q],rnd_unit(rng,q)));cards(ms,'rose',o[:q]+ax[:q]*.02,u,unit(ax[:q]*.8+Z*.3+unit((o[:q]-cen)*[1,1,0])*.7),.115 if lv else .15,.115 if lv else .15,np.ones((q,3)),uv,cen,.6)
    s.extra.append(fl);return s.light(lod,.006 if lod else 1,230 if lod else 46,.30 if lod else .50,G4[:3],dirw=.4,dark=.5,cen_z=.1)
def _sh_rose(ms,rng):
    e=.35;s=Plant('x','rose','leaf_rose',rng)
    for x,z in((.5,0),(1.5,0),(.5,1)): a,P=sprig(rng,x*e,z*e,e,8,(30,60),(.26,.42),flat=.3);g=np.array([[.075,.090,.032]]);tubes(ms,a,np.linspace(.0035,.0018,10)[None],5,'leaf_rose',g,.5);tubes(ms,P,np.linspace(.0016,.001,6)*np.ones((8,1)),3,'leaf_rose',g,.5);fol_rose(s,P,rng,30,True);fol_rose(s,a[:,3:],rng,30,True)
    c=np.array([ROSE[0][0],ROSE[0][1],ROSE[1][0],ROSE[1][1]]);o=np.array([[e+e/4,0,e+e/4],[e+3*e/4,0,e+e/4],[e+e/4,0,e+3*e/4],[e+3*e/4,0,e+3*e/4]]);blooms(s,rng,o,np.tile(unit(np.array([0,-1.,.12])),(4,1)),.135,c,1.05);s.emit(ms)
SHEET['rose']=(.7,_sh_rose,'leaf_rose')
# ------------------------------------------------------------------ clipped evergreens: 大叶黄杨 hedge (glossy 3-4 cm leaves), 小叶黄杨 ball (1.5-2.5 cm leaves). A dark core, shingled leaves, paler new tips on top
def _clip(s,rng,p,nr,deep,mat,L,ratio,tpl,fine):
    N=len(p);d=unit(nr*rng.uniform(.0,1.,(N,1))*.8+rnd_unit(rng,N)*.9+Z*.30);up=unit(nr+Z*.55+rng.standard_normal((N,3))*.42);l=rng.uniform(*L,N);top=np.clip(nr[:,2],0,1);new=(rng.random(N)<.10+.28*top)&(deep<.02);c=patchy(rng,p,tint(rng,mat,N,.19,.12,.004),.7,.16)*(1.10-5.5*deep)[:,None];c[new]*=np.array([1.75,1.45,1.0]);s.leaf(p-d*l[:,None]*.35,d,up,l,l*rng.uniform(*ratio,N),tpl,mat,np.clip(c,.002,1),.12,rng.uniform(.4,1.8,N))
def _hedge_plan(rng,X=1.,H=.70,W=1.0,per=5200):
    Y=W/2;A=[2*X*H,2*X*H,2*X*W,W*H,W*H];ps=[];ns=[]
    for k,a in enumerate(A):
        n=int(a*per*1);u=rng.uniform(-1,1,n);c=rng.random(n);o=np.ones(n)
        if k<2:g=[-1,1][k];p=np.stack([u*X,o*g*Y,c*H],1);q=[0,g,0]
        elif k==2:p=np.stack([u*X,(c*2-1)*Y,o*H],1);q=[0,0,1]
        else:g=[-1,1][k-3];p=np.stack([o*g*X,u*Y,c*H],1);q=[g,0,0]
        ps.append(p);ns.append(np.tile(np.array(q,float),(n,1)))
    p,nr=np.concatenate(ps),np.concatenate(ns);h=np.array([X,Y,H]);ed=np.clip((np.abs(p)-(h-.10))/.10,0,1)*[0,1,1];nr=unit(nr+ed*np.sign(p)*.8);cor=np.sort(ed,1)[:,1];n=len(p);deep=rng.random(n)**2.*.075;f=Fbm(np.random.default_rng(5),.8,2);wob=lambda q:f(q*[0,1,1]+[.3,0,0])*.012+.014*np.sin(q[:,0]*math.pi+1)*np.sin(q[:,2]*5+q[:,1]*4)
    return p-nr*(deep+cor**2*.045)[:,None]+nr*(wob(p)+rng.normal(0,.009,n))[:,None],nr,deep
def _box(ms,x0,x1,y0,y1,z0,z1,mat,skip='',col=None):
    """box with metre UVs"""
    k=SIZE.get(mat,1.);v=[];f=[];uv=[]
    for n,q in dict(b=((x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)),t=((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),s=((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)),e=((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)),n=((x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)),w=((x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1))).items():
        if n in skip:continue
        i=len(v);v+=q;f+=[[i,i+1,i+2],[i,i+2,i+3]];uv+=[((p[0] if n in'btsn' else p[1])/k,(p[1] if n in'bt' else p[2])/k) for p in q]
    ms.add(np.array(v),np.array(f),mat,None if col is None else np.tile(col,(len(v),1)),np.array(uv))
def hedge_box(seed,lod):
    """2 m piece along x, .70 high, 1.0 deep; every piece has the same section, so a row reads as one hedge"""
    rng=np.random.default_rng(4700+seed);X=1.;H=.70;Y=.5;s=Plant(f'hedge_box_{seed}','hedge_box','bark_shrub',rng);p,nr,deep=_hedge_plan(rng)
    if lod==2:
        k=(p[:,2]>.03)&(rng.random(len(p))>np.clip(1-p[:,2]/.10,0,1)*.3);_clip(s,rng,p[k],nr[k],deep[k],'leaf_euon',(.028,.044),(.48,.60),OVAL,1);s.extra.append(lambda ms,l:_box(ms,-X+.075,X-.075,-Y+.085,Y-.085,0,H-.085,'plant_core','b'))
        n=130;i=rng.integers(0,len(p),n*4);i=i[(nr[i,2]>.6)][:n];Q=grow(p[i],unit(Z+rnd_unit(rng,len(i))*.35),rng.uniform(.03,.085,len(i)),3,rng);a,q,tt,sd,t=stations(Q,rng,110,'opp',t0=.1);s.leaf(q,unit(tt*.6+sd),unit(Z+rng.standard_normal((len(q),3))*.4),rng.uniform(.018,.032,len(q)),.015,OVAL,'leaf_euon',tint(rng,(.115,.185,.034),len(q),.14,.1));return s.fine()
    ms=Mesh(f'{s.name}_l{lod}');slab(ms,'hedge_box',X,Y,H,lod);m=170 if lod else 12;k=rng.choice(np.where(p[:,2]>.05)[0],m,False);R=rnd_unit(rng,m);h=(.17 if lod else .34)*rng.uniform(.8,1.2,m);k2=rng.integers(1,4,m);o=p[k]-nr[k]*h[:,None]*.12
    cards(ms,'hedge_box',o,unit(nr[k]*.5+R*.8+Z*.2),unit(nr[k]*.9+R*.6),h,h,np.clip(rng.uniform(.78,1.08,(m,1))*(.68+.45*np.clip(nr[k,2:],0,1)+.25*p[k,2:]/H),0,1)*np.ones((m,3)),np.array(G4)[k2],np.array([0,0,H*.4]),.35);return done(ms,True)
def slab(ms,kind,X,Y,H,lod):
    """hedge body in the dense cell of the sheet; rounded shoulders"""
    nx=4 if lod else 2;xs=np.linspace(-X,X,nx+1);pr=[(-Y,0),(-Y-.0,H-.10),(-Y+.10,H-.01),(Y-.10,H-.01),(Y,H-.10),(Y,0)] if lod else [(-Y,0),(-Y,H-.03),(Y,H-.03),(Y,0)];pr=np.array(pr)*[.97,.98];L=np.concatenate([[0],np.linalg.norm(np.diff(pr,axis=0),axis=1).cumsum()]);u0,v0,u1,v1=G4[0]
    for a,b in zip(range(nx),range(1,nx+1)):
        for j in range(len(pr)-1):
            q=np.array([[xs[a],*pr[j]],[xs[b],*pr[j]],[xs[b],*pr[j+1]],[xs[a],*pr[j+1]]]);w=(xs[b]-xs[a]);uu=[(a*w)%1.0,(a*w)%1.0+w] if w<=.5 else [0,1.];l0=min(L[j+1]-L[j],1.);U=np.array([[uu[0],0],[uu[1],0],[uu[1],l0],[uu[0],l0]]);U=U*[u1-u0,v1-v0]+[u0,v0];n=np.array([0,-(pr[j+1]-pr[j])[1],(pr[j+1]-pr[j])[0]]);n=n/np.linalg.norm(n);n=np.array([0,n[1],n[2]]);c=.62+.40*np.clip(n[2],0,1)
            nv=unit(np.array([[0,y*1.0,(z-H*.45)*1.2] for _,y,z in q])*.5+np.array([[0,n[1],n[2]]])+Z*.15);col=np.array([[c*(.62+.40*z/H)]*3 for _,_,z in q]);ms.add(q,np.array([[0,1,2],[0,2,3]]),'card_'+kind,np.clip(col,0,1),U,True,nv)
    for g in(-1,1):
        P=np.column_stack([np.full(len(pr),g*X*.999),pr]);k=len(pr);U=np.column_stack([(pr[:,0]+Y)/(2*Y)*(u1-u0)*.98+u0+.004,pr[:,1]*(v1-v0)+v0]);T=np.array([[0,i+1,i] if g>0 else [0,i,i+1] for i in range(1,k-1)]);ms.add(P,T,'card_'+kind,np.full((k,3),.7),U,True,np.tile([g*1.,0,.15],(k,1)))
def _sh_clip(mat,L,ratio,e,per):
    def draw(ms,rng):
        """cell 0: a closed wall of leaves on the dark core; cells 1-3: loose tips that break the outline"""
        s=Plant('x','x','bark_shrub',rng);n=int(e*e*per);p=np.stack([rng.uniform(-.02,1.02,n)*e,-rng.random(n)*.05,rng.uniform(-.02,1.02,n)*e],1);k=(p[:,0]<e*.995)&(p[:,2]<e*.995);p=p[k];_clip(s,rng,p,np.tile(F_,(len(p),1)),np.clip(.05+p[:,1],0,.05),mat,L,ratio,OVAL,1);ms.add(np.array([[0,.03,0],[e,.03,0],[e,.03,e],[0,.03,e]]),np.array([[0,1,2],[0,2,3]]),'plant_core')
        for x,z in((1.5,0),(.5,1),(1.5,1)):
            m=int(e*e*per*.20);r=rng.random(m)**.6*.42*e;a=rng.uniform(0,6.28,m);f=1+.18*np.sin(a*5+x*9+z);q=np.stack([(x+0)*e+r*f*np.cos(a),rng.uniform(-.03,.03,m),(z+.5)*e+r*f*np.sin(a)],1);o=unit(q-[(x)*e,.1,(z+.5)*e]);_clip(s,rng,q,unit(o*.8+F_),rng.random(m)*.04,mat,L,ratio,OVAL,1)
        s.emit(ms)
    return draw
SHEET['hedge_box']=(2.,_sh_clip('leaf_euon',(.028,.044),(.48,.60),1.,5200),'leaf_euon')
SHEET['shrub_ball']=(1.,_sh_clip('leaf_buxus',(.016,.026),(.50,.62),.5,16000),'leaf_buxus')
def shrub_ball(seed,lod):
    rng=np.random.default_rng(4800+seed);D,sq=[(1.10,.90),(.92,.84)][seed%2];r=D/2;cz=r*sq*.90;s=Plant(f'shrub_ball_{seed}','shrub_ball','bark_shrub',rng);f=Fbm(rng,.5,2);lump=lambda u:.032*f(u*r)
    if lod==2:
        n=[42000,30000][seed%2];u=rnd_unit(rng,n);deep=rng.random(n)**2.2*.075;p=u*(r*(1+lump(u))-deep+rng.normal(0,.007,n))[:,None]*[1,1,sq]+[0,0,cz];k=p[:,2]>.015;p,u,deep=p[k],u[k],deep[k];nr=unit(u*[1,1,1/sq]);fi=(p[:,2]>.0)&(rng.random(len(p))<.45)
        _clip(s,rng,p[fi],nr[fi],deep[fi],'leaf_buxus',(.016,.026),(.50,.62),OVAL,1);_clip(s,rng,p[~fi],nr[~fi],deep[~fi],'leaf_buxus',(.016,.027),(.52,.64),KITE,1);V,F=pl._sphere(r*.87,squash=sq,cz=cz,lump=lump);s.extra.append(lambda ms,l:pl._core(ms,V,F))
        m=420;u=rnd_unit(rng,m);u[:,2]=np.abs(u[:,2]);Q=grow(u*r*.98*[1,1,sq]+[0,0,cz],unit(u+Z*.7+rnd_unit(rng,m)*.4),rng.uniform(.02,.07,m),3,rng);a,q,tt,sd,t=stations(Q,rng,170,'opp',t0=.1);s.leaf(q,unit(tt*.6+sd),unit(u[a]+rng.standard_normal((len(q),3))*.4),rng.uniform(.012,.019,len(q)),.009,KITE,'leaf_buxus',tint(rng,(.105,.175,.030),len(q),.14,.1));return s.fine()
    ms=Mesh(f'{s.name}_l{lod}');a,b=(16,9) if lod else (8,5);V,F=pl._sphere(1.,a,b,1.,0.);u=V;P=u*(r*.95*(1+lump(u)))[:,None]*[1,1,sq]+[0,0,cz];P[:,2]=np.maximum(P[:,2],0);T=P[F];nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ok=np.linalg.norm(nn,axis=1)>1e-6;T,F=T[ok],F[ok];n=np.abs(nn[ok]);ax=n.argmax(1);u0,v0,u1,v1=G4[0]
    q=T.reshape(-1,3);j=np.repeat(ax,3);h=np.where(j==0,q[:,1],q[:,0]);v=np.where(j==2,q[:,1],q[:,2]-cz);tri=lambda x:np.abs((x/.5+.5)%2-1);U=np.column_stack([u0+tri(h)*(u1-u0),v0+tri(v)*(v1-v0)]);c=(.58+.42*np.clip((q[:,2])/(2*r*sq),0,1)+.05)[:,None]*np.ones(3);ms.add(q,np.arange(len(q)).reshape(-1,3),'card_shrub_ball',np.clip(c,0,1),U,True,unit((q-[0,0,cz])/[1,1,sq]+Z*.1*r))
    m=150 if lod else 16;w=rnd_unit(rng,m);p=w*(r*.97)*[1,1,sq]+[0,0,cz];k=p[:,2]>.05;p,w=p[k],w[k];m=len(p);R=rnd_unit(rng,m);h=(.13 if lod else .28)*rng.uniform(.8,1.2,m);cards(ms,'shrub_ball',p-w*h[:,None]*.15,unit(w*.4+R),unit(w+R*.6),h,h,np.clip((.70+.36*np.clip(p[:,2:]/(2*r*sq),0,1)),0,1)*np.ones((m,3)),np.array(G4)[rng.integers(1,4,m)],np.array([0,0,cz]),.15);return done(ms,True)
# ------------------------------------------------------------------ 荷花 lotus: water at z=0
def _pad(R,cup,wav,ph,rng,nv=21,rings=(.10,.30,.52,.72,.88,1.)):
    """one round leaf with its stalk in the middle: radial veins as folds, waved rim; returns local vertices, faces, shade"""
    S=2*nv;a=np.arange(S)/S*2*math.pi;r=np.array(rings)[:,None];odd=(np.arange(S)%2)[None];w=wav*(np.sin(3*a+ph[0])*.55+np.sin(5*a+ph[1])*.35+np.sin(2*a+ph[2])*.5)*r**2.6+wav*.30*np.sin(9*a+ph[3]*3)*r**6;rr=r*(1+.03*np.sin(4*a+ph[3])*r)*(1-.018*odd*r);z=cup*r**1.7-.05*np.exp(-(r/.10)**2)+w+.010*odd*r*(1.25-r)*2.2
    V=np.concatenate([[[0,0,-.05]],np.stack([rr*np.cos(a),rr*np.sin(a),z],-1).reshape(-1,3)])*R;sh=np.concatenate([[1.5],((1.10-.14*r)*(1-.20*odd*(r<.95))).ravel()]);k=np.arange(S);F=[np.stack([0*k,1+k,1+(k+1)%S],1)]
    for j in range(len(rings)-1): q=1+j*S+k;w2=1+j*S+(k+1)%S;F+=[np.stack([q,q+S,w2+S],1),np.stack([q,w2+S,w2],1)]
    return V,np.concatenate(F),sh
def tiltm(n,yaw):
    """axes with z along n"""
    n=n/np.linalg.norm(n);x=np.cross([math.sin(yaw),math.cos(yaw),0],n);x/=np.linalg.norm(x);return np.stack([x,np.cross(n,x),n])
def _lotus_plan(rng,floating,seed):
    """spots of all leaves on a 2 m square; leaves reach over the edge so patches close up"""
    P=[];n=[62,56][seed%2] if not floating else 34;c=np.empty((0,2));tries=rng.uniform(-1,1,(6000,2));dmin=.205 if not floating else .27
    for q in tries:
        if len(c)<n and (len(c)==0 or np.linalg.norm(c-q,axis=1).min()>dmin):c=np.vstack([c,q])
    for i,q in enumerate(c):
        if floating:P.append(dict(k='float',p=q,R=rng.uniform(.09,.19),h=.012+.003*(i%7)));continue
        u=rng.random();P.append(dict(k='pad',p=q,R=rng.uniform(.17,.30),h=rng.uniform(.40,1.05)*(1. if u>.25 else .55),tilt=np.radians(abs(rng.normal(16,11))),yaw=rng.uniform(0,6.28),cup=rng.choice([rng.uniform(.10,.42),rng.uniform(-.10,.10)],p=[.72,.28]),wav=rng.uniform(.08,.24)))
    if not floating:
        for q in rng.uniform(-.95,.95,(9,2)):P.append(dict(k='float',p=q,R=rng.uniform(.09,.16),h=.012+.004*rng.integers(0,6)))
        for q in rng.uniform(-.9,.9,(4,2)):P.append(dict(k='roll',p=q,h=rng.uniform(.6,1.15),R=rng.uniform(.10,.15)))
        nf,nb=[(0,1),(1,1)][seed%2]
        for q in rng.uniform(-.8,.8,(nf,2)):P.append(dict(k='flower',p=q,h=rng.uniform(1.12,1.3),R=rng.uniform(.10,.125),open=rng.uniform(.75,1.05)))
        for q in rng.uniform(-.8,.8,(nb,2)):P.append(dict(k='bud',p=q,h=rng.uniform(1.0,1.25),R=.06))
    return P
LP=leafshape([(.15,.30),(.45,.50),(.78,.36)],.42,.45)
def _flower(s,rng,o,ax,R,op,face=False):
    for n,a0,l,w,c in((5,62,1.0,.52,0),(6,46,1.0,.50,.25),(6,28,.92,.46,.5),(4,12,.78,.42,.7)):
        a=np.arange(n)/n*6.283+rng.uniform(0,6);x=unit(np.cross(ax,[.3,.8,.1]))[None];y=np.cross(ax,x);r=x*np.cos(a)[:,None]+y*np.sin(a)[:,None];t=np.radians(a0*op+rng.normal(0,4,n));d=r*np.sin(t)[:,None]+ax*np.cos(t)[:,None];up=-r*np.cos(t)[:,None]+ax*np.sin(t)[:,None];s.leaf(o+r*R*.12,d,up,R*l*rng.uniform(.95,1.08,n),R*l*w,LP,'leaf_petal',np.array([[.74,.17,.40]])*np.exp(rng.standard_normal((n,1))*.08)*(1+.2*c),-.22,1.3)
    m=30;a=rng.uniform(0,6.28,m);s.leaf(np.tile(o,(m,1)),unit(np.stack([np.cos(a),np.sin(a),np.full(m,1.5)],1)),rnd_unit(rng,m),R*.38,R*.05,SPIKE,'leaf_dry',np.tile([.62,.42,.05],(m,1)),0,0);a=np.arange(8)/8*6.283;s.leaf(np.tile(o+ax*R*.24,(8,1)),np.stack([np.cos(a),np.sin(a),0*a+.05],1),np.tile(ax,(8,1)),R*.17,R*.17,KITE,'leaf_dry',np.tile([.42,.45,.06],(8,1)),0,0)
def lotus(seed,lod,floating=False):
    rng=np.random.default_rng(4900+seed+10*floating);nm=f'lotus_float_{seed}' if floating else f'lotus_{seed}';s=Plant(nm,'lotus','bark_shrub',rng);ms=Mesh(nm if lod==2 else f'{nm}_l{lod}');G=np.array([.085,.120,.045]);g4=np.array(G4);stem=[]
    for q in _lotus_plan(rng,floating,seed):
        x,y=q['p'];h=q['h'];R=q['R'];ph=rng.uniform(0,6.28,4)
        if q['k'] in('pad','float'):
            fl=q['k']=='float';n=np.array([0,0,1.]) if fl else np.array([math.sin(q['tilt'])*math.cos(q['yaw']),math.sin(q['tilt'])*math.sin(q['yaw']),math.cos(q['tilt'])]);M=tiltm(n,ph[0]);cup,wav=(.012,.010) if fl else (q['cup'],q['wav']);br=math.exp(rng.normal(0,.13));hue=rng.normal(0,.07);c=np.array(MY['leaf_lotus'][0])*br*[1+1.6*hue,1+.3*hue,1-hue]*(.62+.42*min(h,1.) if not fl else 1.05);yng=(not fl) and rng.random()<.14
            if yng:c=np.array([.092,.190,.055])*br
            if lod==2:
                V,F,sh=_pad(R,cup,wav,ph,rng,21,(.10,.35,.62,.82,.93,1.) if not fl else (.12,.5,1.));V=V@M+[x,y,h];col=c*sh[:,None];col[0]=[.20,.26,.10]
                if fl:V[:,2]=np.maximum(V[:,2],h-.004)
                ms.add(V,F,'leaf_lotus',np.clip(col,0,1),V[:,:2],True)
            else:
                k=(9 if not fl else 6) if lod else (5 if not fl else 4)
                if not lod and fl and rng.random()<.5:continue
                a=np.arange(k)/k*6.283+ph[0];z=cup+wav*(np.sin(3*a+ph[0])*.55+np.sin(2*a+ph[2])*.5);O=np.stack([np.cos(a),np.sin(a),z],1);U=np.stack([np.cos(a),np.sin(a)],1)*.485
                if lod and not fl: I=np.stack([np.cos(a)*.55,np.sin(a)*.55,cup*.36+.3*wav*np.sin(2*a+ph[2])],1);L=np.concatenate([[[0,0,-.02]],I,O]);uv=np.concatenate([[[0,0]],U*.55,U]);j=np.arange(k);j2=(j+1)%k;F=np.concatenate([np.stack([0*j,1+j,1+j2],1),np.stack([1+j,1+k+j,1+k+j2],1),np.stack([1+j,1+k+j2,1+j2],1)])
                else: L=O if not lod else np.concatenate([[[0,0,-.02]],O]);uv=U if not lod else np.concatenate([[[0,0]],U]);j=np.arange(k);F=np.array([[0,i,i+1] for i in range(1,k-1)]) if not lod else np.stack([0*j,1+j,1+(j+1)%k],1)
                V=(L*R)@M+[x,y,h];cc=np.clip(np.tile(c/np.array(MY['leaf_lotus'][0])*.72,(len(V),1)),0,1);cl=1 if yng else 0;C=np.array([g4[cl][:2]+g4[cl][2:]])/2;ms.add(V,F,'card_lotus',cc,C+uv*(g4[0][2]-g4[0][0]),True,unit(np.tile(n,(len(V),1))+(V-[x,y,h-.1])*1.2))
            if not fl:stem.append((x,y,h-.05*R,.0052))
        elif q['k']=='roll':
            stem.append((x,y,h,.0048));o=np.array([x,y,h]);d=unit(np.array([math.cos(ph[0]),math.sin(ph[0]),rng.uniform(.6,1.6)]));c=np.array([[.150,.215,.055]])
            if lod==2:
                for a in(.0,2.1,4.2):e=unit(np.cross(d,rnd_unit(rng,1)[0]));s.leaf((o-d*R*.95)[None]+e*.008,d[None],e[None],R*1.95,R*.62,LANCE4,'leaf_lotus',c,.06,2.6)
            elif lod: e=unit(np.cross(d,Z));cards(ms,'lotus',np.stack([o,o]),np.stack([d,d]),np.stack([e,unit(np.cross(d,e))]),R*.62,R*1.95,np.full((2,3),.95),np.array([[g4[1][0]+.21,g4[1][1]+.16,g4[1][0]+.24,g4[1][1]+.21]]*2),np.array([0,0,.3]))
        else:
            if not lod and q['k']=='bud':continue
            o=np.array([x,y,h]);stem.append((x,y,h,.0045));ax=unit(np.array([rng.normal(0,.2),rng.normal(0,.2),1.]))
            if lod==2:
                if q['k']=='flower':_flower(s,rng,o,ax,R,q['open'])
                else:
                    n=7;a=np.arange(n)/n*6.283;r=np.stack([np.cos(a),np.sin(a),0*a],1);s.leaf(np.tile(o,(n,1))+r*.004,unit(ax+r*.30),-r,.085,.052,LP,'leaf_petal',np.array([[.66,.13,.32]])*np.exp(rng.standard_normal((n,1))*.08),-.35,1.2)
            else:
                f=q['k']=='flower';c=g4[2] if f else g4[3];w,hh=(R*2.0,R*1.6) if f else (.075,.11);u0,v0,u1,v1=c
                if not f:u0,u1,v0,v1=u0+.12,u0+.38,v0+.10,v0+.46
                for a in ((ph[0],ph[0]+1.57) if lod else (ph[0],)):cards(ms,'lotus',(o+Z*hh*.38)[None],Z[None],np.array([[math.cos(a),math.sin(a),.25]]),w,hh,np.ones((1,3)),np.array([[u0,v0,u1,v1]]),np.array([x,y,h-.3]),.5)
    if stem and lod:
        st=np.array(stem);n=len(st);b=rng.normal(0,.06,(n,2));P=np.stack([np.column_stack([st[:,:2]+b,np.full(n,-.12)]),np.column_stack([st[:,:2]+b*.45,st[:,2]*.5]),st[:,:3]],1)
        if lod==2:tubes(ms,P,st[:,3:4]*np.array([1.1,1.,.8]),5,'leaf_lotus',G[None],.5)
        else:
            a=st[:,3:4]*1.1;tubes(ms,P[:,[0,2]],a*np.array([1.1,.8]),3,'card_lotus',np.full((1,3),.50),.5);U=ms.uv[-1];U[:]=np.array([(g4[0][0]+g4[0][2])/2+.03,(g4[0][1]+g4[0][3])/2+.05]);ms.nr[-1][:]=np.array([0,0,1.])
    s.emit(ms);return done(ms,lod<2)
def _sh_lotus(ms,rng):
    """cells: leaf from above, young leaf, open flower from the side, bud"""
    s=Plant('x','lotus','bark_shrub',rng);e=.6;M=np.array([[1.,0,0],[0,0,1.],[0,-1.,0]])
    for cx,c in((.5,MY['leaf_lotus'][0]),(1.5,(.094,.190,.057))):
        V,F,sh=_pad(e*.485,.05,.02,[1,2,3,4],rng,21,(.06,.2,.4,.6,.8,.93,1.));V=V@M+[cx*e,0,e*.5];col=np.array(c)*(1.35*(sh/sh.max())**1.6)[:,None]*[1,1,1.];col[0]=[.24,.30,.12];ms.add(V,F,'leaf_lotus',np.clip(col,0,1),None,True)
    o=np.array([.5*e,0,1.13*e]);_flower(s,rng,o,unit(np.array([0,-.35,1.])),.52*e,1.);n=7;a=np.arange(n)/n*6.283;r=np.stack([np.cos(a),np.sin(a),0*a],1);o=np.array([1.5*e,0,1.12*e]);s.leaf(np.tile(o,(n,1))+r*.01,unit(Z+r*.30),-r,.72*e,.42*e,LP,'leaf_petal',np.tile([.66,.13,.32],(n,1)),-.35,1.2);s.emit(ms)
SHEET['lotus']=(1.2,_sh_lotus,'leaf_lotus')
# ------------------------------------------------------------------ reeds: 芦苇 Phragmites (_0) and 香蒲 cattail (_1), patch about 2 x 1.3 m, water or mud at z=0
def _reed(s,rng,o,H,kind,face=False):
    n=len(o);yaw=rng.uniform(0,6.28,n)
    if kind==0:
        P=grow(o,unit(Z+rnd_unit(rng,n)*.13),H,6,rng,wander=.07,trop=lambda t:rng.normal(0,.25,(n,3))*[1,1,0]);s.tubes(P,np.array([.0042,.0040,.0036,.003,.002,.0010])*np.ones((n,1)),3,'leaf_reed',np.array([[.150,.190,.065]]));K=11;i=np.repeat(np.arange(n),K);k=np.tile(np.arange(K),n);t=.16+.80*(k+.5)/K+rng.normal(0,.015,len(i));p,tt=sample(P,i,t);a=yaw[i]+k*math.pi+rng.normal(0,.35,len(i));h=np.stack([np.cos(a),np.sin(a)*(.3 if face else 1.),0*a],1);el=np.interp(t,[.1,.6,1],[.7,.9,1.7]);L=rng.uniform(.26,.44,len(i))*np.interp(t,[.1,.5,1],[.8,1.,.6]);blade(s,rng,p,unit(h+Z*el[:,None]),L,rng.uniform(.016,.026,len(i)),rng.uniform(.35,.9,len(i)),(t<.25)&(rng.random(len(i))<.6),face)
    else:
        K=7;i=np.repeat(np.arange(n),K);k=np.tile(np.arange(K),n);a=yaw[i]+k*math.pi+rng.normal(0,.3,len(i));h=np.stack([np.cos(a),np.sin(a)*(.3 if face else 1.),0*a],1);L=H[i]*rng.uniform(.72,1.05,len(i));blade(s,rng,o[i]+h*(.006+.004*k)[:,None],unit(Z+h*(.05+.055*k)[:,None]),L,rng.uniform(.010,.016,len(i)),rng.uniform(.02,.20,len(i)),rng.random(len(i))<.04,face)
        m=np.where(rng.random(n)<.30)[0];P=grow(o[m],unit(Z+rnd_unit(rng,len(m))*.06),H[m]*rng.uniform(.88,1.02,len(m)),5,rng,wander=.02);s.tubes(P,np.full((len(m),5),.0032),3,'leaf_reed',np.array([[.14,.18,.06]]));top=P[:,-1];d=unit(P[:,-1]-P[:,-2]);Q=np.stack([top-d*.02,top,top+d*.13,top+d*.145,top+d*.15,top+d*.25],1);s.tubes(Q,np.array([.003,.011,.0115,.004,.003,.0022])*np.ones((len(m),1)),6,'leaf_dry',np.array([[.105,.070,.030]]))
def blade(s,rng,p,d,L,W,bend,dry,face):
    """strap leaves in three joints that bow under their own weight"""
    n=len(p);c=patchy(rng,p,tint(rng,'leaf_reed',n,.15,.12,.01),.8);c[dry]=np.array([.24,.19,.09])*np.exp(rng.standard_normal((dry.sum(),1))*.2);q=p;w=W[:,None];dd=d;s0=unit(np.cross(d,Z+rnd_unit(rng,n)*.05));V=[]
    if face:s0=unit(np.cross(d,facing(rng,n,.6)))
    for k,(f,ww) in enumerate(((0,.55),(.33,1.),(.36,.75),(.31,0.))): 
        if k:dd=unit(dd-Z*(bend*[0,.45,1.,1.5][k])[:,None]);q=q+dd*(L*f)[:,None]
        V+=[q-s0*w*ww/2,q+s0*w*ww/2] if ww else [q]
    V=np.stack(V,1);F=np.array([[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,6]]);cc=np.repeat(c[:,None],7,1)*np.array([.78,.78,.95,.95,1.08,1.08,1.15])[None,:,None];s.raw.append((V.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*7).reshape(-1,3),np.clip(cc.reshape(-1,3),0,1)))
def reed(seed,lod):
    rng=np.random.default_rng(5000+seed);k=seed%2;s=Plant(f'reed_{seed}',f'reed{k or ""}','leaf_reed',rng);s.raw=[];W,Dp=1.0,.68
    if lod==2:
        n=[210,150][k];a=rng.uniform(0,6.28,n);r=np.sqrt(rng.random(n))*(1+.12*np.sin(a*3+1));o=np.stack([r*np.cos(a)*W,r*np.sin(a)*Dp,np.full(n,-.12)],1);H=[1.75,1.55][k]*rng.uniform(.70,1.10,n)*(1.06-.28*r**2)+.12;_reed(s,rng,o,H,k);ms=Mesh(s.name)
        for v,f,c in s.raw:ms.add(v,f,'leaf_reed',c)
        for w in s.w:tubes(ms,*w[:3],w[3],w[4],uvsize=.5)
        return done(ms)
    ms=Mesh(f'{s.name}_l{lod}');n=44 if lod else 12;a=np.arange(n)*2.4;r=np.sqrt((np.arange(n)+.5)/n)*.86;p=np.stack([r*np.cos(a)*W*1.14,r*np.sin(a)*Dp*1.2,0*a],1);H=[1.95,1.80][k]*rng.uniform(.82,1.08,n)*(1.05-.22*r**2);yaw=rng.uniform(0,3.14,n);nr=np.stack([np.cos(yaw),np.sin(yaw),0*yaw],1);w=(.55 if lod else 1.05)*rng.uniform(.85,1.15,n);c=rng.integers(0,4 if lod else 3,n);u0=c/4+.004;u1=(c+(1 if lod else 2))/4-.004;uv=np.stack([u0,np.full(n,.004),u1,np.full(n,.996)],1)
    cards(ms,s.kind,p+Z*(H[:,None]/2-.03),unit(Z+rnd_unit(rng,n)*[.09,.09,0]),nr,w,H,np.clip(rng.uniform(.82,1.05,(n,1)),0,1)*np.ones((n,3)),uv,np.array([0,0,.3]),.6);v=ms.c[-1].reshape(n,4,3);v[:,:2]*=.55;return done(ms,True)
def _sh_reed(k):
    def draw(ms,rng):
        s=Plant('x','reed','leaf_reed',rng);s.raw=[];S=2.;m=[9,8][k];o=np.concatenate([np.stack([.5*c+.25+rng.uniform(-.13,.13,m),rng.uniform(-.08,.08,m),np.full(m,-.02)],1) for c in range(4)]);_reed(s,rng,o,[1.80,1.72][k]*rng.uniform(.62,1.,4*m)*(.96 if k==0 else .92),k,True)
        for v,f,c in s.raw:
            cell=np.floor(np.clip(v[::7,0],0,1.999)/.5);cell=np.repeat(cell,7)*.5;v=v.copy();v[:,0]=np.clip(v[:,0],cell+.006,cell+.494);ms.add(v,f,'leaf_reed',c)
        for w in s.w:tubes(ms,*w[:3],w[3],w[4],uvsize=.5)
    return draw
SHEET['reed']=(2.,_sh_reed(0),'leaf_reed');SHEET['reed1']=(2.,_sh_reed(1),'leaf_reed')
# ------------------------------------------------------------------ 紫藤 wisteria on the brick-pier pergola of 情人坡: three bays, runs along x
def fol_wist(s,P,rng,per,face=False,low=None):
    m='leaf_wist';i,p,tt,sd,t=stations(P,rng,per,'spiral',t0=.04);N=len(p);d=unit(tt*.35+sd*(np.array([1,.3,1]) if face else [1,1,.35])-Z*rng.uniform(.0,.7,(N,1)));up=facing(rng,N,.35) if face else unit(Z*1.2+rng.standard_normal((N,3))*.4);c=patchy(rng,p,tint(rng,m,N,.15,.12,.004),1.4);L=rng.uniform(.20,.31,N)*(1.05-.3*t);lo=np.ones(N,bool) if low is None else low(p)
    for k,T in((lo,LANCE4 if face else KITE),(~lo,pl.OVATE)):
        if k.any():capture(s,pl.compound,p[k],d[k],up[k],L[k],rng,m,c[k],5,(.27,.095) if T is not pl.OVATE else (.28,.15),bool(face),66,T)
def pergola(ms,lod,L=10.6,bay=3.45,W=2.9):
    """piers of thin dark brick on pinkish granite plinths, dark timbers, slat benches between the piers (Feb 2021 photo; spacing estimated)"""
    b=lambda *a,**k:_box(ms,*a,**k);xs=[(i-1.5)*bay for i in range(4)]
    for x in xs:
        for y in(-W/2,W/2):
            b(x-.40,x+.40,y-.40,y+.40,0,.55,'pergola_plinth','b');b(x-.31,x+.31,y-.31,y+.31,.55,2.02 if lod else 2.50,'greybrick','bt')
            if lod:b(x-.33,x+.33,y-.33,y+.33,2.02,2.16,'greybrick');b(x-.31,x+.31,y-.31,y+.31,2.16,2.46,'greybrick','b');b(x-.33,x+.33,y-.33,y+.33,2.46,2.52,'pergola_plinth')
    for y in(-W/2,W/2):b(-L/2,L/2,y-.08,y+.08,2.50,2.76,'pergola_wood')
    n=int(L/.62) if lod else 5
    for i in range(n):x=-L/2+.25+i*(L-.5)/(n-1);b(x-.035,x+.035,-W/2-.62,W/2+.62,2.762,2.94,'pergola_wood')
    if lod:
        for y in(-W/2-.3,0,W/2+.3):b(-L/2,L/2,y-.02,y+.02,2.942,2.985,'pergola_wood')
        for a in range(3):
            for y in(-W/2,W/2):
                for sx in(0,1):
                    x0=xs[a]+.42+sx*(bay-.84-1.18);x1=x0+1.18
                    for k in range(5 if lod==2 else 1):
                        q=y-.20+k*.082;b(x0,x1,q,q+(.072 if lod==2 else .40),.40,.435,'pergola_slat')
                    for xx in(x0+.14,x1-.14):
                        for yy in((-.15,.11) if lod==2 else (-.02,)):b(xx-.02,xx+.02,y+yy,y+yy+.04,.0,.40,'pergola_iron','bt')
        b(-xs[3]-.45,xs[3]+.45,-W/2-.42,-W/2+.42,0,.06,'granite','b');b(-xs[3]-.45,xs[3]+.45,W/2-.42,W/2+.42,0,.06,'granite','b')
def wisteria(seed,lod):
    rng=np.random.default_rng(5100+seed);L,bay,W=10.6,3.45,2.9;s=Plant(f'wisteria_{seed}','wisteria_vine','bark_vine',rng);xs=[(i-1.5)*bay for i in range(4)];tops=[]
    # each second pier carries a bundle of stems that wind up its corner and over the beam
    for x in xs:
        for y in(-W/2,W/2):
            if rng.random()<.22:continue
            sy=-np.sign(y);c0=np.array([x+rng.choice([-1,1])*.28,y+sy*.42,0]);m=int(rng.integers(3,6));h=np.linspace(-.05,2.95,26);tw=rng.uniform(1.2,2.6)*rng.choice([-1,1]);ph=np.arange(m)/m*6.283+rng.uniform(0,6);R=[]
            for j in range(m):
                a=ph[j]+tw*h;q=(.05+.07*np.sin(h*2.1+j)**2+.12*np.clip(h-1.8,0,2)**1.3)*(1+.5*(j==0));P=np.stack([c0[0]+np.cos(a)*q+.10*np.sin(h*1.7+ph[0]),c0[1]+np.sin(a)*q*.7+sy*.05*np.sin(h*2.3+j),h],1);R.append(P);tops.append((P[-1],np.array([math.cos(a[-1]),math.sin(a[-1])-sy*.8,.0])))
            s.tubes(np.stack(R),(np.linspace(.042,.020,26)*rng.uniform(.6,1.2,(m,1))),7)
    # leaders over the roof, then the leafy shoots
    p0=np.array([t[0] for t in tops]);d0=np.array([t[1] for t in tops]);k=np.repeat(np.arange(len(p0)),4);A=grow(p0[k],unit(d0[k]*.6+rnd_unit(rng,len(k))*[1.3,.6,.05]),rng.uniform(2.,4.2,len(k)),16,rng,wander=.35);lim=lambda P:np.stack([np.clip(P[...,0],-L/2-.15,L/2+.15),np.clip(P[...,1],-W/2-.75,W/2+.75),P[...,2]],-1);A=lim(A);A[...,2]=3.02+.10*np.sin(A[...,0]*3+A[...,1]*2)*np.linspace(.2,1,16)+.04*rng.random(A.shape[:2]);A[:,0]=p0[k];s.tubes(A,np.linspace(.018,.006,16)*np.ones((len(A),1)),5)
    n=2500;o=np.stack([rng.uniform(-L/2-.1,L/2+.1,n),rng.uniform(-W/2-.7,W/2+.7,n),rng.uniform(2.94,3.12,n)],1);Q=grow(o,unit(rnd_unit(rng,n)*[1,1,.35]+Z*.35),rng.uniform(.35,1.05,n),6,rng,wander=.3,trop=lambda t:-Z*1.3*t);mound=.12*Fbm(rng,2.,2)(o*[1,1,0]);Q[...,2]=np.maximum(Q[...,2],2.90)+mound[:,None]
    e=430;x=rng.uniform(-L/2-.1,L/2+.1,e);g=rng.choice([-1,1],e);o=np.stack([x,g*(W/2+.62+rng.uniform(-.1,.2,e)),rng.uniform(2.88,3.10,e)],1);z=rng.random(e)<.22;o[z]=np.stack([g[z]*(L/2+rng.uniform(-.05,.15,z.sum())),rng.uniform(-W/2-.6,W/2+.6,z.sum()),o[z,2]],1);od=np.where(z[:,None],np.stack([g,0*g,0*g],1),np.stack([0*g,g,0*g],1));H=grow(o,unit(od+Z*.1+rnd_unit(rng,e)*.5),rng.uniform(.35,1.15,e),6,rng,wander=.2,trop=lambda t:-Z*(1.+4*t));B=np.concatenate([Q,H]);s.tubes(B[:,::2][:,:3],np.array([.0042,.003,.0016])*np.ones((len(B),1)),3)
    fol_wist(s,B,rng,8.4 if lod==2 else 5,low=lambda p:(np.abs(p[:,1])>W/2+.35)|(np.abs(p[:,0])>L/2-.3)|(rng.random(len(p))<.25))
    s.extra.append(lambda ms,l:pergola(ms,l))
    if lod==2:
        m=26;o=np.stack([rng.uniform(-L/2,L/2,m),rng.uniform(-W/2-.5,W/2+.5,m),np.full(m,2.93)],1);l=rng.uniform(.12,.30,m);s.tubes(np.stack([o,o-Z*l[:,None]],1),np.full((m,2),.0016),3);j=np.repeat(np.arange(m),2);s.leaf(o[j]-Z*l[j][:,None]+rng.normal(0,.01,(2*m,3)),unit(-Z+rnd_unit(rng,2*m)*.15),rnd_unit(rng,2*m),rng.uniform(.10,.15,2*m),.020,LANCE4,'leaf_wist',np.tile([.105,.135,.060],(2*m,1)),.0,.8);return s.fine()
    return s.light(lod,.010 if lod else .046,1250 if lod else 98,.60 if lod else 1.75,G4,dark=.62,zs=.6,cen_z=-2.5,updir=lambda p,out,d,R:np.where(((np.abs(p[:,1])>W/2+.45)|(np.abs(p[:,0])>L/2-.1))[:,None],out*[1,1,0]*.5-Z*.9+R*.3,d*[.4,.4,.1]+R*[1,1,.18]))
SHEET['wisteria_vine']=(1.6,leafy_sheet(fol_wist,'bark_vine',.8,11,(30,72),(.26,.42),15),'leaf_wist')
# ------------------------------------------------------------------ list
SPECIES=dict(willow=willow,willow_hk=willow_hk,lilac=lilac,redbud=redbud,forsythia=forsythia,rose=rose,hedge_box=hedge_box,shrub_ball=shrub_ball,lotus=lotus,reed=reed,wisteria=wisteria)
ASSETS={}
def _reg():
    for k,f in SPECIES.items():
        for v in range(2):ASSETS[f'{k}_{v}']=(lambda lod,f=f,v=v:f(v,lod))
    for v in range(2):ASSETS[f'lotus_{v+2}']=lambda lod,v=v:lotus(v,lod,True)
_reg()
from tree_tune import tuned
ASSETS=tuned(ASSETS)                                     # lod 1 and 0 corrected to the colour and density of lod 2
def build():
    """TW=willow_0@2,willow_0@1  GAP=metres"""
    x=0;L=[];gap=float(os.environ.get('GAP','2'));import time
    for it in filter(None,os.environ.get('TW',','.join(ASSETS)).split(',')):
        k,_,l=it.partition('@');t=time.time();o=ASSETS[k](int(l or 2));w=o.dimensions.x;b=[c[0] for c in o.bound_box];x+=-min(b);o.location.x=x;print('FACES',it,len(o.data.polygons),[round(d,2) for d in o.dimensions],'x',round(x,1),round(time.time()-t,2),'s',flush=True);x+=max(b)+gap;L.append(o)
    return L
def _inst(o,x,y,rot=0.,s=1.):
    q=bpy.data.objects.new(o.name,o.data);bpy.context.collection.objects.link(q);q.location=(x,y,0);q.rotation_euler.z=rot;q.scale=(s,s,s);return q
def pond():
    """test view: lotus field with pads at its edge, reeds, willows behind (compare with the 2006 and 2024 photos of the ponds). POND=lod"""
    l=int(os.environ.get('POND','2'));rng=np.random.default_rng(2);b=kit.B('w');b.box(-40,40,-6,26,-.02,.0,'water','b');b.build();b=kit.B('g');b.box(-40,40,26,90,-.05,.35,'grass','b');b.build();A=[lotus(i,l) for i in(0,1)];P=[lotus(i,l,True) for i in(0,1)];W=[willow(i,l) for i in(0,1)];R=[reed(i,l) for i in(0,1)]
    for i in range(-9,10):
        for j in range(-1,12):
            y=j*1.95;x=i*1.95
            if y>18+2*math.sin(x*.5):_inst(P[rng.integers(2)],x,y,rng.integers(4)*math.pi/2)
            else:_inst(A[rng.integers(2)],x,y,rng.integers(4)*math.pi/2)
    for k in range(9):_inst(W[k%2],-30+k*7.3,29+rng.uniform(-.6,.6),rng.uniform(0,6.28),rng.uniform(.9,1.1)).location.z=.3
    for k in range(5):_inst(R[0],9+k*1.8,25.3,rng.uniform(0,6.28))
    for o in A+P+W+R:o.location.z=-80
def row():
    """five of one kind from 30 m: ROW=kind@lod"""
    k,_,l=os.environ.get('ROW','willow@2').partition('@');rng=np.random.default_rng(3);A=[SPECIES[k](i,int(l or 2)) for i in(0,1)]
    for i in range(5):_inst(A[i%2],(i-2)*float(os.environ.get('GAP','7')),0,rng.uniform(0,6.28),rng.uniform(.92,1.08))
    for o in A:o.location.z=-80
