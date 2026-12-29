"""Monuments, sculptures, inscribed stones, pavilions and bridges (research/street.md, ground.md). ASSETS[name](lod) -> one object at the origin on z=0, metres, FRONT = -y.
lod 2 stills (<=120k faces), 1 web near (<=6k), 0 web middle distance (<=500).  Pavilions stand on z=0 with their steps. Bridges: origin = middle of the deck, x across, y along, deck top z=+.02, beams below.
AT = {asset: [[x,y,z,rot_deg,scale],..]} world positions from the research; AT_SURE tells how good they are.
Figures and rocks are signed distance fields meshed with OpenVDB and reduced to a budget.  Preview: A_ONLY=prefix,prefix A_LOD=1; build() lines assets up along x."""
from zkit import *
import numpy as np,openvdb,glob,os,math,random
from mathutils.bvhtree import BVHTree
from props import pipe,disc,ringpts,sq,cbox,_ridge,_spiral,_bez
from gate import inscription
def _c(h):
    f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4);return tuple(round(f(int(h[i:i+2],16)/255),4) for i in(0,2,4))
#            colour, roughness, metallic, look (Cycles only): g speckled granite, m marble, r rough rock, b bronze patina, s polished steel, k corten, - none
MAT=dict(marble=('d3cdbf',.75,0,'w'),marblew=('dcd8cc',.6,0,'m'),carve=('6f6654',.85,0,''),gildworn=('86621c',.6,.15,''),rust=('7a4a26',.9,0,''),gold=('c79a3a',.4,.5,''),white=('e4e2dc',.7,0,'m'),whitec=('dedcd4',.8,0,''),gzhu=('c4c0b4',.75,0,'m'),gzhud=('807c72',.8,0,''),
  redgran=('99706b',.88,0,'g'),pinkgran=('a88b7d',.85,0,'g'),brownpink=('a38675',.88,0,'g'),palegran=('cfc6b0',.88,0,'g'),gran=('aeaaa2',.85,0,'g'),granp=('c6beb1',.85,0,'g'),granpink=('b29a8c',.8,0,'g'),blackgran=('1b1d1f',.12,0,''),blackbase=('24272a',.25,0,''),greengran=('2b3c39',.2,0,'m'),
  stele=('8f8e8a',.8,0,'r'),steled=('77766f',.85,0,'r'),rocktan=('a89078',.92,0,'r'),rockgrey=('a7a39b',.92,0,'r'),rockwhite=('cdc4ae',.92,0,'r'),rockbrown=('7b6450',.92,0,'r'),rockdark=('6d6a66',.92,0,'r'),limes=('b9b2a2',.9,0,'r'),rubble=('9b9284',.95,0,'r'),
  redtext=('8f1f1a',.6,0,''),greentext=('3f6f5e',.7,0,''),ink=('17171a',.6,0,''),bronze=('4d4c46',.5,.45,'b'),bronzed=('38352f',.45,.5,'b'),bronzeb=('6b5136',.45,.5,'b'),bronzegold=('8d6a3a',.42,.55,'b'),verd=('5f8f7e',.65,.2,'b'),verdd=('3f6a5e',.6,.25,'b'),ding=('3d4a42',.55,.4,'b'),drum=('8a5632',.6,.4,'k'),drumd=('5b3a26',.65,.35,'k'),
  bellm=('565b45',.5,.4,'b'),corten=('62382a',.85,.1,'k'),cortend=('4f2d22',.85,.1,'k'),castbook=('77705c',.5,.4,'b'),steel=('c6c9cb',.12,1,''),steelb=('a4a8aa',.32,.9,''),steeld=('7d8488',.4,.7,''),chrome=('dfe2e4',.05,1,''),redpaint=('c01f1c',.35,0,''),redpaintd=('a8473a',.7,0,''),bamboo=('b98f52',.5,.2,''),
  purple=('5d2d82',.45,0,''),wtext=('ece8f0',.6,0,''),sand=('c8a98f',.9,0,'g'),sandred=('c08a6c',.9,0,'g'),sandstone=('cbb79a',.92,0,'r'),redstone=('8c4a38',.85,0,'g'),slab=('b9a79b',.8,0,'g'),slab2=('c4b3a6',.8,0,'g'),slab3=('ad998e',.8,0,'g'),slabj=('6f655d',.9,0,''),conc=('b3aea3',.9,0,'r'),pebbled=('3a3b3d',.95,0,'r'),
  leaf=('3d5a26',.7,0,''),leafl=('5f7f35',.7,0,''),leafd=('26391b',.75,0,''),soil=('77634a',.95,0,'r'),deckred=('8a5a4a',.8,0,''),deckredd=('6b4136',.85,0,''),wood=('8f5630',.45,0,''),greypaint=('8e979d',.45,.3,''),pebble=('a89c8c',.95,0,'r'),cream=('c8bfa8',.88,0,'r'),asphalt=('6b6a69',.95,0,'r'),
  red=('8a2a22',.5,0,''),redd=('6a201b',.55,0,''),green=('1f5a45',.55,0,''),greenl=('3f8a68',.55,0,''),blue=('1f3f8c',.5,0,''),bluel=('3f7fae',.55,0,''),paintw=('d9d2bd',.6,0,''),paintp=('c98a86',.6,0,''),tile=('6f7271',.8,0,'r'),tiled=('4e5151',.85,0,'r'),tilel=('9a9483',.85,0,'r'),tilegr=('3b6a52',.45,0,''),greyb=('7e7d79',.9,0,'r'),
  dgreen=('4f9b7c',.45,.2,''),dpink=('b96a8c',.45,.2,''),dyel=('d9b437',.45,.2,''),dred=('9a4638',.45,.2,''),dgrey=('9c93a0',.45,.2,''),water=('24332b',.05,0,''),glassp=('7fa0a0',.08,.2,''))
LOOK={}
for k_,(h_,r_,m_,l_) in MAT.items():
    c_=_c(h_);PLAIN.setdefault('m_'+k_,(tuple(round(v*(.86 if l_ and l_ in 'gmrw' else 1),4) for v in c_),r_,m_));LOOK['m_'+k_]=l_
L=2                                  # current level of detail
def q(l2,l1,l0=None):return (l1 if l0 is None else l0,l1,l2)[L]
def dress(name):
    """procedural look for the stills; the default colour stays for the web"""
    m=mat(name);k=LOOK.get(name)
    if not k or m.get('dressed'):return
    m['dressed']=1;nt=m.node_tree;b=nt.nodes['Principled BSDF'];N=nt.nodes.new;K=nt.links.new;c=b.inputs['Base Color'].default_value[:];co=N('ShaderNodeTexCoord')
    def noise(s,d=5,r=.6):n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;K(co.outputs['Object'],n.inputs['Vector']);return n.outputs[0]
    def rng(x,a,z,lo,hi):r=N('ShaderNodeMapRange');[setattr(r.inputs[i],'default_value',v) for i,v in((1,a),(2,z),(3,lo),(4,hi))];K(x,r.inputs[0]);return r.outputs[0]
    def mul(x,y):n=N('ShaderNodeMath');n.operation='MULTIPLY';K(x,n.inputs[0]);K(y,n.inputs[1]);return n.outputs[0]
    def mix(a,z,f):
        n=N('ShaderNodeMix');n.data_type='RGBA';K(f,n.inputs[0]);n.inputs[6].default_value=(*a[:3],1) if isinstance(a,tuple) else (1,1,1,1);n.inputs[7].default_value=(*z[:3],1)
        if not isinstance(a,tuple):K(a,n.inputs[6])
        return n.outputs[2]
    ao=N('ShaderNodeAmbientOcclusion');ao.samples=6;ao.inputs['Distance'].default_value=.05 if k=='w' else .12;cav=rng(ao.outputs['AO'],.35,.9,1,0)
    if k in 'gmrw':
        d={'w':(11,.3,.7,.70,1.16),'g':(140,.36,.62,.72,1.3),'m':(9,.3,.7,.82,1.12),'r':(26,.3,.7,.72,1.2)}[k];f=mul(rng(noise(d[0],4,.7),*d[1:]),rng(noise(2.3),.3,.7,.84,1.1));s=N('ShaderNodeVectorMath');s.operation='SCALE';s.inputs[0].default_value=c[:3];K(f,s.inputs['Scale']);s=s.outputs[0]
        if k=='w':   # rain streaks and rusty stains
            mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.09);K(co.outputs['Object'],mp.inputs[0]);n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=13;n1.inputs['Detail'].default_value=6;K(mp.outputs[0],n1.inputs['Vector']);s=mix(s,(.13,.112,.085),rng(n1.outputs[0],.52,.80,0,.62));s=mix(s,(.42,.25,.09),rng(noise(5.5,3),.60,.78,0,.38))
        o=mix(s,tuple(v*.30 for v in c[:3]) if k=='w' else tuple(v*.38 for v in c[:3]),rng(cav,0,1,0,.95 if k=='w' else .62));K(o,b.inputs['Base Color'])
        bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value={'g':.25,'m':.12,'r':.5,'w':.3}[k];bp.inputs['Distance'].default_value=.004;K(noise({'g':170,'m':60,'r':55,'w':70}[k],6,.7),bp.inputs['Height']);K(bp.outputs[0],b.inputs['Normal'])
    else:
        a,z=((.32,.40,.35),(.02,.018,.015)) if k=='b' else ((.36,.13,.05),(.09,.045,.032));p=rng(noise(3.1,7,.68),.45,.72,0,.45);t=mix((*c[:3],),tuple((x+y)/2 for x,y in zip(c[:3],a)),p);o=mix(t,z,rng(cav,0,1,0,.7));K(o,b.inputs['Base Color'])
        K(rng(noise(14),.3,.7,PLAIN[name][1]-.1,PLAIN[name][1]+.15),b.inputs['Roughness']);bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=.22;bp.inputs['Distance'].default_value=.004;K(noise(60,5,.7),bp.inputs['Height']);K(bp.outputs[0],b.inputs['Normal'])
ASSETS={}
CAP=(500,6000,120000)
def tris(me):return sum(len(p.vertices)-2 for p in me.polygons)
def finish(b,name,cap=None):
    o=b.build();n=tris(o.data);c=cap or (90000 if L==1 and name=='mon_sundial' else CAP[L])
    if n>c:
        m=o.modifiers.new('d','DECIMATE');m.ratio=c/n*.97;m.use_collapse_triangulate=True;bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(e);o.modifiers.clear();old=o.data;o.data=me;bpy.data.meshes.remove(old)
    if L==2:
        for m in o.data.materials:m and dress(m.name)
    o.name=o.data.name=name;return o
def asset(name,*a,**k):
    def dec(f):
        def make(lod=2):
            global L;L=lod;b=B(name);f(b,*a,**k);return finish(b,name)
        ASSETS[name]=make;return f
    return dec
# ---------------------------------------------------------------- lettering
_AS='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/';_H=os.path.expanduser('~/Library/Fonts/');_SUP='/System/Library/Fonts/Supplemental/'
def _font(*c):
    for p in c:
        g=glob.glob(p)
        if g:return g[0]
    return '/System/Library/Fonts/Hiragino Sans GB.ttc'
FONT=dict(xing=_font(_AS+'Xingkai.ttc',_SUP+'Songti.ttc'),kai=_font(_AS+'BiauKai.ttc',_AS+'Kaiti.ttc',_SUP+'Songti.ttc'),wei=_font(_AS+'WeibeiTC-Bold.otf',_AS+'WeibeiSC-Bold.otf',_SUP+'Songti.ttc'),song=_font(_SUP+'Songti.ttc'),hei=_font('/System/Library/Fonts/STHeiti Medium.ttc'),tim=_font(_SUP+'Times New Roman.ttf'),lat=_font(_SUP+'Arial Bold.ttf'))
_G={}
def W_(n,seed=0):
    """n illegible characters: small lettering that exists on the real stone but cannot be read in the photos"""
    return ''.join(chr(0xE000+(seed*37+i*53)%512) for i in range(n))
def worn_glyph(c):
    k=('worn',c)
    if k not in _G:
        r=random.Random(c);P=[];F=[]
        def bar(x0,z0,x1,z1,w=.075):
            d=np.array([x1-x0,z1-z0]);d=d/np.linalg.norm(d);n=np.array([-d[1],d[0]])*w/2;i=len(P);P.extend([np.array([x0,z0])-n,np.array([x1,z1])-n,np.array([x1,z1])+n,np.array([x0,z0])+n]);F.extend([(i,i+1,i+2),(i,i+2,i+3)])
        for i in range(r.choice((2,3))):z=.36-.30*i+r.uniform(-.05,.05);bar(r.uniform(-.42,-.25),z,r.uniform(.25,.42),z+.03)
        x=r.uniform(-.25,.2);bar(x,-r.uniform(.2,.42),x+.02,r.uniform(.25,.45));bar(0,r.uniform(-.1,.1),r.choice((-.36,.36)),-.42)
        if r.random()<.5:x=-x;bar(x,-.35,x,.1)
        _G[k]=(np.array(P),np.array(F),.85)
    return _G[k]
def glyph(s,font,res=None):
    """flat triangles of a string: em size 1, centred in both directions; returns (V n×2, F, width)"""
    if len(s)==1 and 0xE000<=ord(s)<0xE200:return worn_glyph(ord(s))
    res=res or q(3,1,1);k=(s,font,res)
    if k not in _G:
        c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(FONT[font],check_existing=True);c.size=1;c.resolution_u=res;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);me.calc_loop_triangles()
        P=np.array([v.co[:2] for v in me.vertices],float).reshape(-1,2);F=np.array([t.vertices for t in me.loop_triangles],int).reshape(-1,3);bpy.data.objects.remove(o);bpy.data.meshes.remove(me);w=0
        if len(P):
            lo,hi=P.min(0),P.max(0);w=hi[0]-lo[0];hh=.72 if font in('tim','lat') else .9;sc=1.
            if len(s)==1 and font not in('tim','lat'):sc=.92/max(hi-lo) if max(hi-lo)>.55 else 1.15
            P=(P-(lo+hi)/2)*sc;w*=sc
            if len(F):
                a=P[F];A=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);F[A<0]=F[A<0][:,::-1]
        _G[k]=(P,F,w)
    return _G[k]
def tri(b,P,F,m,smooth=True,uv=None):
    """fast bulk insert of triangles"""
    P=np.asarray(P,float);F=np.asarray(F,int)
    if not len(F):return
    M=np.array(b.M[-1]);W=P@M[:3,:3].T+M[:3,3];T=W[F].reshape(-1,3);i0=len(b.v);b.v+=[tuple(x) for x in T.tolist()];n=len(F)
    b.f+=[(i0+3*i,i0+3*i+1,i0+3*i+2) for i in range(n)];t=T.reshape(-1,3,3);N=np.abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]));ax=N.argmax(1);I=np.array([[1,2],[0,2],[0,1]])[ax];u=np.take_along_axis(t,I[:,None,:].repeat(3,1),2)
    ms=[m]*n if isinstance(m,str) else list(m);b.uv+=[[tuple(x) for x in f] for f in u.tolist()];b.sm+=[smooth]*n
    for x in dict.fromkeys(ms):
        if x not in b.mats:b.mats.append(x)
    ix={x:i for i,x in enumerate(b.mats)};b.m+=[ix[x] for x in ms]
def say(b,s,x,z,h,m,font='kai',y=-.003,vert=False,step=1.1,al=0,sq_=1.):
    """lettering in the x-z plane facing -y; vert: column downwards from z(top of the first)"""
    if L==0:return
    if vert:
        for i,ch in enumerate(s):
            if ch!=' ':say(b,ch,x,z-h*(.5+i*step),h,m,font,y)
        return
    if font not in('tim','lat') and len(s)>1:
        w=h*step
        for i,ch in enumerate(s):
            if ch!=' ':say(b,ch,x+(i-(len(s)-1)/2)*w,z,h,m,font,y)
        return
    P,F,w=glyph(s,font)
    if len(F):tri(b,np.c_[P[:,0]*h*sq_+x,np.full(len(P),y),P[:,1]*h+z],F,m,False)
def page(b,cols,x1,z1,h,m,font='kai',dx=None,y=-.003,step=1.12):
    """vertical text, first column on the right at x1"""
    for i,c in enumerate(cols):say(b,c,x1-i*(dx or h*1.5),z1,h,m,font,y,True,step)
def carve(b,mesh,items,m,off=.004):
    """letters laid onto a rough surface: items (char, x, z, h, font); mesh=(P,F)"""
    if L==0:return
    P,F=mesh;t=BVHTree.FromPolygons(P.tolist(),F.tolist())
    for ch,x,z,h,font in items:
        G,T,_=glyph(ch,font);G=G*h
        if L==2:
            for _ in range(2):
                e=np.linalg.norm(G[T]-G[T[:,[1,2,0]]],axis=2).max(1)>h*.12
                if not e.any():break
                n=len(G);a,c,d=T[e].T;G=np.concatenate([G,(G[a]+G[c])/2,(G[c]+G[d])/2,(G[d]+G[a])/2]);k=e.sum();x1,x2,x3=np.arange(n,n+k),np.arange(n+k,n+2*k),np.arange(n+2*k,n+3*k);T=np.concatenate([T[~e],np.stack([a,x1,x3],1),np.stack([x1,c,x2],1),np.stack([x3,x2,d],1),np.stack([x1,x2,x3],1)])
        Q=[]
        for u,v in G:
            r=t.ray_cast(V((x+u,-9,z+v)),V((0,1,0)));Q.append((x+u,(r[0].y if r[0] else 0)-off,z+v))
        tri(b,Q,T,m,False)
# ---------------------------------------------------------------- signed distance toolkit
A_=lambda *a:np.array(a,np.float32)
rad=math.radians
def ln(a):return np.sqrt(np.einsum('ij,ij->i',a,a))
def smin(a,c,k):h=np.maximum(k-np.abs(a-c),0)/k;return np.minimum(a,c)-h*h*k*.25
def smax(a,c,k):return -smin(-a,-c,k)
def un(D,k=.03):
    r=D[0]
    for d in D[1:]:r=smin(r,d,k)
    return r
def ell(P,c,r,R=None):
    p=P-A_(*c);p=p@R if R is not None else p;r=A_(*r);k0=ln(p/r);return k0*(k0-1)/np.maximum(ln(p/(r*r)),1e-6)
def limb(P,a,c,hs,rs,ext=(0,0),flat=None):
    a,c=A_(*a),A_(*c);d=c-a;h=np.clip((P-a)@d/float(d@d),-ext[0],1+ext[1]);p=P-a-h[:,None]*d
    if flat is not None:p=p+((p@flat[0])*(flat[1]-1))[:,None]*flat[0]
    return ln(p)-np.interp(h,hs,rs).astype(np.float32)
def chain(P,pts,rs,k=.02,flat=None):
    return un([limb(P,a,c,(0,1),(r,s),flat=flat) for a,c,r,s in zip(pts,pts[1:],rs,rs[1:])],k)
def rbox(P,c,h,r=.01,R=None):
    p=P-A_(*c);p=p@R if R is not None else p;p=np.abs(p)-(A_(*h)-r);return ln(np.maximum(p,0))+np.minimum(p.max(1),0)-r
def torus(P,c,R0,r,ax=1):
    p=P-A_(*c);i=[k for k in range(3) if k!=ax];return np.hypot(np.hypot(p[:,i[0]],p[:,i[1]])-R0,p[:,ax])-r
def poly2(u,v,pl):
    """signed distance to a polygon, negative inside"""
    d=np.full(len(u),1e9,np.float32);s=np.ones(len(u),np.float32);n=len(pl)
    for i in range(n):
        ax,ay=pl[i];bx,by=pl[(i+1)%n];ex,ey=bx-ax,by-ay;wx,wy=u-ax,v-ay;t=np.clip((wx*ex+wy*ey)/max(ex*ex+ey*ey,1e-9),0,1);d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2)
        c1,c2,c3=v>=ay,v<by,ex*wy>ey*wx;s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return np.sqrt(d)*s
def slabxz(P,pl,y0,y1,k=.05):
    return smax(poly2(P[:,0],P[:,2],pl),np.abs(P[:,1]-(y0+y1)/2)-(y1-y0)/2,k)
class Noise:
    def __init__(s,seed,wl,n=10):
        r=np.random.default_rng(seed);d=r.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];wl=np.broadcast_to(np.array(wl,float),3);s.k=(d*2*math.pi/wl*r.uniform(.7,1.5,(n,1))).astype(np.float32);s.p=r.uniform(0,6.28,n).astype(np.float32);s.n=n
    def __call__(s,P):return np.sin(P@s.k.T+s.p).sum(1)/math.sqrt(s.n/2)
class Facet:
    """chiselled / fractured rock: cells of random planes"""
    def __init__(s,seed,cell,n=400,box=((-3,-2,-1),(3,2,5))):
        r=np.random.default_rng(seed);from mathutils.kdtree import KDTree
        lo,hi=np.array(box[0]),np.array(box[1]);n=min(6000,int(np.prod((hi-lo)/cell)));s.p=r.uniform(lo,hi,(n,3)).astype(np.float32);d=r.normal(size=(n,3));s.d=(d/np.linalg.norm(d,axis=1)[:,None]).astype(np.float32);s.c=cell;s.lo=lo;s.g={}
    def __call__(s,P):
        out=np.empty(len(P),np.float32)
        for i in range(0,len(P),6000):
            X=P[i:i+6000];lo,hi=X.min(0)-s.c*2,X.max(0)+s.c*2;K=np.where(((s.p>lo)&(s.p<hi)).all(1))[0]
            if len(K)<5:out[i:i+6000]=0;continue
            p=s.p[K];D=(X*X).sum(1)[:,None]+(p*p).sum(1)[None]-2*X@p.T;j=np.argpartition(D,4,1)[:,:5];d=np.sqrt(np.maximum(np.take_along_axis(D,j,1),0));w=(1-d/d.max(1)[:,None])**3+1e-7
            out[i:i+6000]=(np.einsum('ijk,ijk->ij',X[:,None]-p[j],s.d[K][j])*w).sum(1)/w.sum(1)/s.c
        return out
def mesh_sdf(f,lo,hi,h):
    B_=5;lo=np.array(lo,float)-3*h;n=np.ceil((np.array(hi)+3*h-lo)/(h*B_)).astype(int)+1;H=h*B_
    g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);X=(lo+(g+.5)*H-.5*h).astype(np.float32);d=np.concatenate([f(X[i:i+200000]) for i in range(0,len(X),200000)]);near=np.abs(d)<H*1.45
    D=np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n)*3*h,B_,0),B_,1),B_,2).astype(np.float32);k=g[near];o=np.stack(np.meshgrid(*[np.arange(B_)]*3,indexing='ij'),-1).reshape(-1,3);I=(k[:,None,:]*B_+o[None]).reshape(-1,3);P=(lo+I*h).astype(np.float32);v=np.empty(len(P),np.float32)
    for i in range(0,len(P),200000):v[i:i+200000]=f(P[i:i+200000])
    D[I[:,0],I[:,1],I[:,2]]=np.clip(v,-3*h,3*h);G=openvdb.FloatGrid(3*h);G.copyFromArray(D);G.gridClass=openvdb.GridClass.LEVEL_SET;p,w=G.convertToQuads(isovalue=0)
    if not len(w):return np.zeros((0,3)),np.zeros((0,3),int)
    w=w.astype(int)[:,::-1];return np.asarray(p,float)*h+lo,np.concatenate([w[:,[0,1,2]],w[:,[0,2,3]]])
def reduce_(P,F,n):
    if len(F)<=n or not len(F):return P,F
    me=bpy.data.meshes.new('t');me.from_pydata(P.tolist(),[],F.tolist());o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True;bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=e.to_mesh()
    p=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',p);r.calc_loop_triangles();t=np.empty(len(r.loop_triangles)*3,int);r.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return p.reshape(-1,3),t.reshape(-1,3)
def solid(b,f,lo,hi,m,n=(220,2600,36000),h=.012,smooth=True,S=1.,floor=None):
    """mesh the field f inside the box; n = triangle budgets for lod 0,1,2; S scales the result; floor: flatten below z"""
    P,F=mesh_sdf(f,lo,hi,h*q(1,1.9,3.2));P,F=reduce_(P,F,n[L])
    if floor is not None:P[:,2]=np.maximum(P[:,2],floor)
    P=P*S;tri(b,P,F,m,smooth);return P,F
# ---------------------------------------------------------------- small geometry
def ribbon(b,pts,nor,w,t,m,closed=False,cap=True):
    """rectangular bar along pts; nor = normals (thickness direction), w = width across, t = thickness"""
    P=[V(p) for p in pts];N=[V(n).normalized() for n in nor];n=len(P);R=[]
    for i in range(n):
        a=P[i-1] if closed or i else P[i];c=P[(i+1)%n] if closed or i<n-1 else P[i];T=(c-a).normalized();u=T.cross(N[i]).normalized();v=u.cross(T);ww=w[i] if hasattr(w,'__len__') else w;R.append([P[i]+u*x*ww/2+v*y*t/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))])
    for i in range(n if closed else n-1):
        A,C=R[i],R[(i+1)%n]
        for j in range(4):b.face([A[j],A[(j+1)%4],C[(j+1)%4],C[j]],m)
    if cap and not closed:b.face(R[0][::-1],m);b.face(R[-1],m)
def obox(b,c,ex,ey,ez,m):
    """box from centre and three half axes"""
    c,x,y,z=V(c),V(ex),V(ey),V(ez);s=1 if x.cross(y).dot(z)>0 else -1;p=lambda i,j,k:c+x*i+y*j+z*k
    for f in(((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)),((1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)),((-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1))):
        g=[p(*i) for i in f];b.face(g if s>0 else g[::-1],m)
def bx(b,x0,x1,y0,y1,z0,z1,m,c=.008,skip='b'):
    """box with a small chamfer in close-ups"""
    if L==2 and c and min(abs(x1-x0),abs(y1-y0),abs(z1-z0))>2.5*c:cbox(b,x0,x1,y0,y1,z0,z1,m,c,skip)
    else:b.box(x0,x1,y0,y1,z0,z1,m,skip)
def frustum(b,h0,h1,z0,z1,m,d0=None,d1=None,c=(0,0),top=True):
    """rectangular frustum: half widths h0 (bottom) h1 (top) in x, d in y"""
    d0=d0 or h0;d1=d1 or h1;A=[(c[0]+x*h0,c[1]+y*d0,z0) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];C=[(c[0]+x*h1,c[1]+y*d1,z1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4):j=(i+1)%4;b.face([A[i],A[j],C[j],C[i]],m)
    if top:b.face(C,m)
def rot(ax,a):
    m=Matrix.Rotation(rad(a),3,ax);return np.array(m,np.float32)
def plate(b,x,y,r=0):
    """name plate: purple sloped sheet on a grey stone wedge (seen beside most sculptures)"""
    if L==0:return
    with b.at(x,y,0,r):
        b.xz([(-.22,0),(.22,0),(.22,.24),(-.22,.24)],-.14,.16,'m_gran') if 0 else None
        A=[(-.23,-.16,0),(.23,-.16,0),(.23,.17,0),(-.23,.17,0)];C=[(-.23,-.16,.2),(.23,-.16,.2),(.23,.17,.38),(-.23,.17,.38)]
        for i in range(4):j=(i+1)%4;b.face([A[i],A[j],C[j],C[i]],'m_gran')
        b.face(C,'m_gran');n=V((0,-.18,.33)).normalized();a=V((0,-.15,.2055+.0055))+n*.006;c=V((0,.16,.3745+.0055))+n*.006
        b.face([(-.21,a.y,a.z),(.21,a.y,a.z),(.21,c.y,c.z),(-.21,c.y,c.z)],'m_purple')
        if L==2:
            for i in range(5):
                t=.2+.13*i;w=.15 if i else .08;p=a+(c-a)*(1-t);u=(c-a).normalized()*.008;b.face([(-w,p.y-u.y,p.z-u.z+.002),(w,p.y-u.y,p.z-u.z+.002),(w,p.y+u.y,p.z+u.z+.002),(-w,p.y+u.y,p.z+u.z+.002)],'m_wtext')
# ---------------------------------------------------------------- figures (life size, 1.75 m; +x = the figure's left)
BASE=dict(hd=(0,-.02,1.635),nk=(0,.015,1.47),ch=(0,.0,1.27),pe=(0,.01,.97),sl=(.18,.01,1.42),sr=(-.18,.01,1.42),el=(.22,.03,1.13),er=(-.22,.03,1.13),wl=(.24,-.04,.88),wr=(-.24,-.04,.88),fl=(.24,-.07,.78),fr=(-.24,-.07,.78),
  hl=(.09,0,.93),hr=(-.09,0,.93),kl=(.10,-.01,.50),kr=(-.10,-.01,.50),al=(.10,.03,.09),ar=(-.10,.03,.09),tl=(.13,-.15,.035),tr=(-.13,-.15,.035),yaw=0,pit=0,rol=0)
class J(dict):
    def __init__(s,**k):super().__init__(BASE);s.update(k)
    def __getattr__(s,n):v=s[n];return A_(*v) if isinstance(v,(tuple,list)) else v
    def R(s):return rot('Z',s['yaw'])@rot('X',s['pit'])@rot('Y',s['rol'])
def torso_frame(j):
    u=j.nk-j.pe;u=u/np.linalg.norm(u);x=j.sl-j.sr;x=x-u*(x@u);x=x/np.linalg.norm(x);y=np.cross(u,x);return np.stack([x,y,u],1)      # columns: left, back, up
def head(P,j,hair='short',beard=0,s=1.,face=1.,ear=True):
    p=((P-j.hd)@j.R())/s;E=lambda c,r:ell(p,c,r);x=np.abs(p[:,0]);m=np.stack([x,p[:,1],p[:,2]],1);M=lambda c,r:ell(m,c,r)
    d=un([E((0,.014,.035),(.074,.094,.083)),E((0,-.018,-.045),(.067,.066,.064)),M((.046,-.047,-.014),(.026,.030,.028)),E((0,-.064,-.088),(.031,.022,.019))],.035)
    d=smin(d,M((.026,-.083,.028),(.028,.014,.0085)),.012*face);d=smax(d,-M((.031,-.099,.011),(.019,.016,.012)),.012);d=smin(d,M((.031,-.077,.010),(.0125,.0125,.0105)),.004)
    d=smin(d,limb(p,(0,-.083,.022),(0,-.108,-.018),(0,1),(.0068,.0108)),.012);d=smin(d,M((.010,-.092,-.021),(.0078,.011,.007)),.007)
    d=smin(d,E((0,-.083,-.045),(.023,.013,.0055)),.006);d=smin(d,E((0,-.080,-.057),(.019,.013,.0062)),.006);d=smax(d,-E((0,-.099,-.0505),(.026,.015,.0030)),.004)
    if ear:d=smin(d,M((.077,.008,.002),(.010,.019,.031)),.008)
    if hair in('short','bush','side','crew'):
        t={'short':.012,'crew':.007,'bush':.024,'side':.008}[hair];c=ell(p,(0,.016,.036),(.074+t,.094+t,.083+t));line=np.maximum(-(p[:,2]-.070-.5*np.maximum(x-.03,0)*(p[:,1]<-.02)+.55*np.maximum(p[:,1]+.055,0)*1.5),-.2);n=np.sin(p[:,0]*150+p[:,2]*60)*np.sin(p[:,1]*120)*.0022
        if hair=='side':line=np.maximum(line,-(x-.050))      # thin crown: hair only on the sides
        d=smin(d,smax(c+n,line,.016),.006)
    if hair=='bun':d=smin(d,smax(ell(p,(0,.016,.036),(.082,.102,.091)),-(p[:,2]-.055+.7*np.maximum(p[:,1]+.055,0)),.01),.006);d=smin(d,E((0,.03,.137),(.03,.03,.026)),.012)
    if hair=='long':d=smin(d,smax(ell(p,(0,.03,.0),(.092,.10,.14)),-(p[:,1]+.028+.55*np.maximum(p[:,2]-.06,0)),.012),.006)
    if beard:
        d=smin(d,E((0,-.087,-.036),(.032,.010,.007)),.006)
        l=beard;n=.004*np.sin(p[:,0]*230)*np.clip((-.08-p[:,2])*20,0,1);d=smin(d,smax(limb(p,(0,-.066,-.075),(0,-.082,-.08-l),(0,.5,1),(.040,.034,.010))+n,-(p[:,1]+.10+.9*np.maximum(-p[:,2]-.1,0)*0+.03),.01) if l<.12 else limb(p,(0,-.066,-.075),(0,-.086,-.08-l),(0,.5,1),(.042,.034,.010),flat=(A_(0,1,0),1.5))+n,.012)
    return d*s
def hand(P,w,t,s=1.,curl=0.,pn=None):
    """mitten with finger grooves from wrist w to finger tips t; pn = palm normal"""
    w,t=A_(*w),A_(*t);u=t-w;l=np.linalg.norm(u);u=u/l;n=A_(*(pn if pn is not None else (0,-1,0)));n=n-u*(n@u);n=n/max(np.linalg.norm(n),1e-3);v=np.cross(u,n);R=np.stack([v,n,u],1);D=[ell(P,w+u*l*.42,(.040*s,.018*s,l*.40),R)]
    for i in range(4):
        o=(i-1.5)*.0185*s;a=w+u*l*.5+v*o;c=w+u*(l*(.97-.05*abs(i-1.2)))+v*o*1.12+n*curl*.05*s;m=(a+c)/2+n*curl*.004;D.append(chain(P,[a,m,c],[.0095*s,.0092*s,.0072*s],.004))
    a=w+u*l*.22-v*.034*s;D.append(chain(P,[a,a+u*l*.26-v*.022*s+n*.012*s],[.013*s,.010*s],.004));return un([D[0]]+D[1:],.010)
def nude(P,j,m=1.,hands=True,k=.028,toes=True):
    """muscled body without the head"""
    R=torso_frame(j);X,Y,U=R.T;c,p=j.ch,j.pe;up=lambda a,z=0,x=0,y=0:a+U*z+X*x+Y*y
    D=[ell(P,up(c,.02),(.150*m,.105*m,.185),R),limb(P,up(c,-.1),up(p,.04),(0,.5,1),(.118*m,.108,.125*m),flat=(Y,1.22)),ell(P,p,(.155,.110,.115),R),limb(P,(j.sl+j.nk)/2,j.sl,(0,1),(.060,.062)),limb(P,(j.sr+j.nk)/2,j.sr,(0,1),(.060,.062)),limb(P,j.nk-U*.03,j.hd-A_(0,-.015,.05),(0,1),(.060,.052))]
    d=un(D,.06)
    for s in(-1,1):d=smin(d,ell(P,up(c,.055,s*.072,-.078),(.075*m,.036*m,.060),R),.022);d=smin(d,ell(P,up(p,-.045,s*.072,.070),(.082,.080,.092),R),.03)
    if m>=1:   # abdominal and spinal furrows
        q_=(P-c)@R;g=np.exp(-(q_[:,0]/.012)**2)*np.clip(1-np.abs(q_[:,2]+.10)/.26,0,1);d=d+.006*g+.0035*np.maximum(np.sin((q_[:,2]+.03)*88),0)*np.exp(-(q_[:,0]/.07)**2)*(q_[:,1]<0)*np.clip(1-np.abs(q_[:,2]+.15)/.1,0,1)
    for s in 'lr':
        S,E,W,F,H,K,A,T=[j[n+s] if False else getattr(j,n+s) for n in 'sewfhkat']
        a=un([ell(P,S,(.066*m,.064*m,.070)),limb(P,S,E,(0,.25,.55,1),(.056*m,.050*m,.052*m,.040)),limb(P,E,W,(0,.22,.6,1),(.041,.046*m,.036,.026))],.022);d=smin(d,a,.03)
        if hands:d=smin(d,hand(P,W,F),.012)
        l=un([limb(P,H,K,(0,.3,.7,1),(.088*m,.084*m,.066,.054)),ell(P,K+A_(0,-.012,0),(.050,.050,.056))],.03);cd=A-K;n=np.cross(cd,X);n=n/max(np.linalg.norm(n),1e-3);n=n if n@Y>0 else -n
        l=smin(l,limb(P,K,A,(0,.3,.65,1),(.050,.052,.040,.031)),.02);l=smin(l,limb(P,K+cd*.12+n*.022,K+cd*.55+n*.010,(0,.4,1),(.030,.042*m,.022)),.03);ft=T-A;l=smin(l,un([limb(P,A-ft/np.linalg.norm(ft)*.045-A_(0,0,.045)*0,A+ft*.35,(0,1),(.034,.036)),limb(P,A+ft*.2,T,(0,.6,1),(.034,.036,.020))],.02),.015);d=smin(d,l,k)
    return d
def figure(b,j,m,hair='short',beard=0,n=(200,2600,26000),h=.0105,body=1.,nz=.0,seed=1,S=1.,extra=None,floor=None):
    N=Noise(seed,.07,12)
    def f(P):
        d=smin(nude(P,j,body),head(P,j,hair,beard),.02)
        if extra:d=extra(P,d)
        return d+(nz*N(P) if nz else 0)
    pts=np.array([j[k] for k in j if isinstance(j[k],tuple)]);return solid(b,f,pts.min(0)-.24,pts.max(0)+.26,m,n,h,S=S,floor=floor)
def specs(b,j,m,s=1.,S=1.,r=.0026):
    """spectacles as thin wire"""
    if L<2:return
    R=j.R();Q=lambda x,y,z:tuple((j.hd+R@A_(x,y,z)*s)*S)
    for e in(-1,1):pipe(b,[Q(e*.031+.021*math.cos(a),-.103,.011+.018*math.sin(a)) for a in np.linspace(0,2*math.pi,21)[:-1]],r*S,m,5,True);pipe(b,[Q(e*.052,-.102,.014),Q(e*.080,-.05,.014),Q(e*.083,.01,.012)],r*S,m,4)
    pipe(b,[Q(-.010,-.104,.013),Q(0,-.108,.016),Q(.010,-.104,.013)],r*S,m,4)
def folds(P,j,amp,wl=.035,seed=3):
    """cloth wrinkles running across the limbs"""
    return amp*(Noise(seed,(wl*3,wl*3,wl*1.2),10)(P))
def skirt(P,prof,w,fold=.007,nf=40,k=.05):
    """cloth over the legs of a seated figure: side outline (y,z), half width by height w=((z..),(hw..))"""
    x,y,z=P.T;hw=np.interp(z,*w).astype(np.float32);return smax(poly2(y,z,prof),np.abs(x)-hw,k)-fold*np.sin(x*nf+2*np.sin(z*7)+y*8)*np.clip((max(w[0])-z)*4,0,1)
def gownman(P,j,w=1.,fl=1.,hem=.16,arms=1,seed=1,flare=.30,sl=(.075,.070,.062),nz=.004):
    """standing figure in a long gown (长衫)"""
    z=P[:,2];U=lambda t,a:np.interp(z,t,a).astype(np.float32)
    zz=(hem,.5,.85,1.05,1.30,1.42,1.47);hw=U(zz,(.205*w*(1+flare*.2),.190*w,.185*w,.175*w,.195*w,.165*w,.09));hd=U(zz,(.150*w*(1+flare*.2),.140*w,.135*w,.130*w,.135*w,.105*w,.07));cy=U(zz,(-.01,-.005,0,.0,.0,.015,.015))
    x,y=P[:,0],P[:,1]-cy;a=np.arctan2(y,x);k0=np.hypot(x/hw,y/hd);r=k0*(k0-1)/np.maximum(np.hypot(x/hw**2,y/hd**2),1e-5);lo=np.clip((1.15-z)/.9,0,1)
    r=r-fl*lo*(.013*np.sin(a*9+2.2*np.sin(z*2.3)+seed)+.007*np.sin(a*17+3*seed+z*3));d=smax(r,np.maximum(hem-z,z-1.475),.02)
    D=[d,limb(P,(j.sl+j.nk)/2,j.sl,(0,1),(.075,.078)),limb(P,(j.sr+j.nk)/2,j.sr,(0,1),(.075,.078)),limb(P,j.nk-A_(0,0,.03),j.nk+A_(0,-.006,.045),(0,1),(.066,.060))];d=un(D,.05)
    for s in 'lr':
        S,E,W,F=[getattr(j,n+s) for n in 'sewf']
        d=smin(d,un([limb(P,S,E,(0,1),sl[:2]),limb(P,E,W,(0,.8,1),(sl[1],sl[2],sl[2]*1.05))],.02)+folds(P,j,nz,.03,seed),.028)
        if arms:d=smin(d,hand(P,W,F),.012)
        K,A,T=[getattr(j,n+s) for n in 'kat'];d=smin(d,un([limb(P,K,A,(0,1),(.06,.045)),limb(P,A,T,(0,.6,1),(.045,.042,.026))],.02),.01)
    d=smin(d,limb(P,j.nk,j.hd-A_(0,-.015,.05),(0,1),(.052,.050)),.012);return d
def gown(b,j,m,hair='short',beard=0,n=(200,2600,26000),h=.0105,S=1.,extra=None,seed=1,**k):
    N=Noise(seed+9,.05,12);pts=np.array([j[v] for v in j if isinstance(j[v],tuple)])
    def f(P):
        d=smin(gownman(P,j,seed=seed,**k),head(P,j,hair,beard),.006)
        if extra:d=extra(P,d)
        return d+.0012*N(P)
    return solid(b,f,pts.min(0)-.26,pts.max(0)+.26,m,n,h,S=S)
def rock(b,pl,y0,y1,m,seed=1,amp=.05,cell=.35,k=.14,n=(160,2000,26000),h=.022,taper=None,extra=None,fine=.012,flatfront=0.,smooth=True):
    """boulder from its front outline (x,z) and depth; returns mesh for carve()"""
    F_=Facet(seed,cell);N=Noise(seed+1,.9,8);M=Noise(seed+2,.11,14);xs=[p[0] for p in pl];zs=[p[1] for p in pl]
    def f(P):
        Q=P.copy()
        if taper:t=np.clip((P[:,2]-min(zs))/(max(zs)-min(zs)),0,1);c=(y0+y1)/2;Q[:,1]=c+(P[:,1]-c)/(1+(taper-1)*t)
        d=slabxz(Q,pl,y0,y1,k);a=np.ones(len(P),np.float32)
        if flatfront:a=1-flatfront*np.clip(-(Q[:,1]-(y0+y1)/2)/((y1-y0)/2),0,1)
        d=d+a*(amp*F_(Q)+amp*.8*N(Q)+fine*M(Q))
        return extra(P,d) if extra else d
    return solid(b,f,(min(xs)-.15,y0-.15,min(zs)-.05),(max(xs)+.15,y1+.15,max(zs)+.15),m,n,h,smooth,floor=min(zs) if min(zs)==0 else None)
# ================================================================ old campus
@asset('mon_sundial')
def f_sundial(b):
    """only one stands on the campus and people walk up to it: the page gets the fine carving and lettering too"""
    global L
    if L!=1:return _sundial(b)
    L=2
    try:_sundial(b,(100,64))
    finally:L=1
def _sundial(b,grid=None):
    """行勝於言 1920: 2.0 m. South (-y) 行勝於言, east (+x) CLASS 1920, north FACTA NON VERBA, west 庚申級立. Slab 5.2 x 2.65 m, .08 thick, sundial .17 m from its south edge."""
    M='m_marble';zs=.08
    # the granite platform: big pinkish slabs, one low step to the south (official photo)
    # photo official_sundial_view.jpg: narrow edging on three sides, 20 cm stones along the south, field tiles about .68 x 1.09 m whose joints meet the sides of the pedestal
    GP='g_granite_pink';SIZE.setdefault(GP,3.);X=[-2.6,-2.47,-1.83,-1.195,-.56,0.,.56,1.195,1.83,2.47,2.6];Y=[-.54,-.23,.86,1.43,1.55]
    b.box(-2.6,2.6,-.74,1.55,0,zs-.014,GP,'b' if not L else 'b')
    if L:
        def tile(x0,x1,y0,y1,z0=zs-.014,g=.0022):
            u,v=(x0*7.3+y0*3.1)%3,(x0*2.7+y1*5.3)%3;c=.0016;P4=[(x0+g,y0+g),(x1-g,y0+g),(x1-g,y1-g),(x0+g,y1-g)];I4=[(x0+g+c,y0+g+c),(x1-g-c,y0+g+c),(x1-g-c,y1-g-c),(x0+g+c,y1-g-c)]
            b.face([(*p,zs) for p in I4],GP,[((p[0]+u)/3,(p[1]+v)/3) for p in I4])
            for k in range(4):p,q_=P4[k],P4[(k+1)%4];r_,t_=I4[k],I4[(k+1)%4];b.face([(*p,z0),(*q_,z0),(*q_,zs-c),(*p,zs-c)],GP);b.face([(*p,zs-c),(*q_,zs-c),(*t_,zs),(*r_,zs)],GP)
        for i in range(len(X)-1):
            for k in range(len(Y)-1):
                if X[i]>=-.57 and X[i+1]<=.57 and Y[k]<.5 and Y[k+1]<.5:continue
                tile(X[i],X[i+1],Y[k],Y[k+1])
        xs=[-2.6,-1.72,-.83,.07,.97,1.80,2.6]
        for x0,x1 in zip(xs,xs[1:]):                       # south edging stones with a rounded nose
            g=.003;u=(x0*3.7)%3;N=[(-.745,.004),(-.745,zs-.022),(-.741,zs-.010),(-.731,zs-.002),(-.722,zs),(-.542,zs)]
            for (y0,z0),(y1,z1) in zip(N,N[1:]):b.face([(x0+g,y0,z0),(x1-g,y0,z0),(x1-g,y1,z1),(x0+g,y1,z1)],GP,[((x0+u)/3,(y0+z0)/3),((x1+u)/3,(y0+z0)/3),((x1+u)/3,(y1+z1)/3),((x0+u)/3,(y1+z1)/3)],True)
    else:b.face([(-2.6,-.74,zs),(2.6,-.74,zs),(2.6,1.55,zs),(-2.6,1.55,zs)],GP);b.sweep([(-2.6,-.74),(2.6,-.74),(2.6,1.55),(-2.6,1.55)],[(0,zs-.014),(0,zs)],GP,True)
    b.push(Matrix.Translation((0,0,zs)));P=lambda h:sq(h)
    if L==0:
        frustum(b,.565,.53,0,.12,M,top=False);frustum(b,.53,.55,.12,.48,M);b.sweep(sq(.44,.08),[(0,.48),(0,.73),(-.44,.735)],M,True)
        T=[(.43,.73),(.42,.80),(.33,.98),(.265,1.22),(.235,1.45),(.235,1.56)]
        for (h0,z0),(h1,z1) in zip(T,T[1:]):frustum(b,h0,h1,z0,z1,M,top=False)
        b.box(-.24,.24,-.24,.24,1.56,1.67,M,'')
    else:
        b.sweep(P(.53),[(.052,0),(.052,.038),(.044,.050),(.030,.058),(.024,.070),(.024,.132),(.010,.135)],M,True)
        b.sweep(P(.53),[(.010,.215),(.002,.221),(-.016,.228),(-.030,.240),(-.034,.255),(-.034,.284),(-.016,.292)],M,True);b.sweep(P(.53),[(.016,.360),(.022,.364),(.022,.452),(.014,.464),(-.53,.480)],M,True)
        # lotus band and roll band as relief strips
        def band(z0,z1,h0,h1,bul,n,kind):
            nu,nv=q(n*20,n*6),q(16,6)
            for r in range(4):
                with b.at(0,0,0,90*r):
                    def pt(i,k):
                        u=i/nu;t=k/nv;ha=h0+(h1-h0)*t;x=(2*u-1);ph=(u*n)%1;e=bul*math.sin(math.pi*t)**.6
                        w=abs(2*ph-1);k_=(1-t) if kind==1 else t              # lotus petals: rounded tips (down on the base, down under the slab), an incised heart line inside
                        if kind==2:k_=t
                        else:k_=t
                        lim=.10+.30*w**3.2;up=min(1,max(0,(k_-lim)/.07))*min(1,max(0,(.95-w)/.09));e+=.0085*up
                        g_=.42+.17*abs(math.cos(math.pi*w))-.10*(1-w);e-=.0050*up*math.exp(-((k_-g_)/.055)**2)*(w<.80);e-=.0050*up*math.exp(-((w-.80)/.07)**2)*(k_>.45)
                        ed=min(1,(1-abs(x))/.04);e*=ed if ed<1 else 1;H=ha+bul*0;return (x*(H+(bul*math.sin(math.pi*t)**.6 if False else 0)),-(H+e),z0+(z1-z0)*t)
                    for i in range(nu):
                        for k in range(nv):b.face([pt(i,k),pt(i+1,k),pt(i+1,k+1),pt(i,k+1)],M,None,True)
        band(.135,.215,.538,.540,.014,12,1);band(.286,.360,.506,.546,.016,12,2)
        b.sweep(sq(.452,.105),[(0,.478),(0,.628),(-.008,.640),(-.052,.722),(-.075,.736),(-.45,.737)],M,True)
        # carved bell: relief grids that share their corner edges
        z0,z1=.73,1.56;nu,nz=grid or q((132,198),(48,72))
        tt=np.linspace(-.2,1.2,2801);hh=np.interp(tt,(0,.03,.10,.2,.3,.4,.5,.65,.8,1),(.40,.428,.437,.408,.357,.312,.279,.252,.240,.233));gg=np.exp(-.5*(np.arange(-300,301)*.0005/.035)**2);hh=np.convolve(np.pad(hh,300,mode='edge'),gg/gg.sum(),'valid');half=lambda t:np.interp(t,tt,hh)
        u=np.linspace(-1,1,nu+1);t=np.linspace(0,1,nz+1);Uu,Tt=np.meshgrid(u,t);Hf=half(Tt);X=Uu*Hf;Z=z0+(z1-z0)*Tt;ax=np.abs(X);h=np.zeros_like(X);zf=lambda fr:z1-(z1-z0)*fr
        R_=lambda p,w,k:_ridge(ax,Z,p,w,k);add=lambda p,w,k:np.maximum(h,R_(p,w,k))
        rib=[(float(half(v))-.030-.012*math.sin(v*3),z0+(z1-z0)*v) for v in np.linspace(.20,.97,30)];h=add(rib,.028,.036)
        rib2=[(float(half(v))*.78-.008*math.sin(v*9),z0+(z1-z0)*v) for v in np.linspace(.22,.90,30)];h=add(rib2,.012,.014)
        c=(.318,.823);h=add(_spiral(*c,.084,1.7,math.pi*.35,1),.021,.040);h=np.maximum(h,_ridge(ax,Z,[c,(c[0]+.001,c[1])],.034,.052))
        h=add(_bez([(.245,.855),(.20,.95),(.255,1.00),(.215,1.13)]),.014,.018);h=add(_bez([(.09,.80),(.15,.80),(.19,.90),(.185,1.0)]),.012,.016);h=add(_bez([(.235,.80),(.19,.79),(.17,.83),(.18,.86)]),.012,.018)
        oz,ow,oh=zf(.535),.160,.208;e=np.hypot(X/ow,(Z-oz)/oh);h=np.maximum(h,np.where(e<1,.010,0));h=np.maximum(h,.017*np.sqrt(np.clip(1-((e-1.05)/.07)**2,0,1)))
        c=(.053,zf(.062));h=add(_spiral(*c,.038,1.2,math.pi*.8,-1),.008,.018);h=np.maximum(h,_ridge(ax,Z,[c,(c[0]+.001,c[1])],.025,.034))
        h=add(_bez([(.07,zf(.03)),(.135,zf(.01)),(.17,zf(.07)),(.150,zf(.16)),(.135,zf(.24)),(.175,zf(.28)),(.165,zf(.36))]),.012,.017)
        bz=zf(.155);qq=np.hypot(X/.068,(Z-bz)/.056);h=np.maximum(h,.042*np.sqrt(np.clip(1-qq**2,0,1))*(.78+.22*np.abs(np.cos(X/.068*math.pi*2.4))))
        h=add(_bez([(0,bz-.070),(.055,bz-.074),(.094,bz-.045),(.096,bz+.01),(.097,bz+.035),(.080,bz+.048),(.066,bz+.040)]),.013,.026);h=add(_bez([(.085,bz-.03),(.098,bz-.06),(.094,bz-.085),(.088,bz-.10)]),.009,.014)
        for x_ in(0,.050):h=np.maximum(h,_ridge(ax,Z,[(x_,zf(.862)),(x_+.0005,zf(.862))],.0265,.040))
        for x_,z_,w_ in((0,.800,.030),(.040,.806,.024),(.072,.818,.018)):h=np.maximum(h,_ridge(ax,Z,[(x_*.6,zf(z_-.012)),(x_,zf(z_+.012))],w_,.028))      # leaf tuft over the three pearls
        sn=[(x_,zf(.945)+.026*math.tanh(2.2*math.sin(x_*math.pi/.0215+math.pi/2))) for x_ in np.linspace(0,.128,90)];h=np.maximum(h,_ridge(ax,Z,sn,.0085,.018))              # meander band below them
        h=h*np.clip((1-np.abs(Uu))/.05,0,1)*np.clip(Tt/.02,0,1)*np.clip((1-Tt)/.012,0,1);bulge=.012*np.sin(np.pi*np.clip(Tt/.3,0,1));F=np.stack([X,-(Hf+h),Z],-1)
        ya=lambda z:-(float(half((z-z0)/(z1-z0)))+.0108);za,zb=oz-.12,oz+.12;a=math.atan2(ya(zb)-ya(za),zb-za)
        for r in range(4):
            with b.at(0,0,0,90*r):
                for j in range(nz):
                    for i in range(nu):b.face([F[j,i],F[j,i+1],F[j+1,i+1],F[j+1,i]],M,None,True)
                G='m_gildworn';c=B('t')                      # inscriptions laid on the curved face itself, about 10 cm high, so that they read from 3 m
                if r==0 and L==2:inscription(c,'ins_sundial.png',-.147,.147,-.162,.162,0,.0034)
                elif r==0:page(c,['行勝','於言'],.066,.130,.100,G,'kai',.132,-.0034,1.25)
                elif r==1:say(c,'CLASS',0,.045,.074,G,'tim',-.0034);say(c,'1920',0,-.050,.080,G,'tim',-.0034)
                elif r==2:
                    for i,w in enumerate(('FACTA','NON','VERBA')):say(c,w,0,.080-.075*i,.060,G,'tim',-.0034)
                else:page(c,['庚申','級立'],.066,.115,.098,G,'kai',.132,-.0034)
                for f_,uv in zip(c.f,c.uv):b.face([(c.v[k][0],ya(oz+c.v[k][2])+c.v[k][1]-.0010,oz+c.v[k][2]) for k in f_],G,uv)
        bx(b,-.236,.236,-.236,.236,1.555,1.67,M,.007,'')
    # dial: the plate faces the pole; its lower rim grows out of a leaf-and-scroll foot
    lat=40;c=V((0,-.030,1.8225));axd=V((0,math.cos(rad(lat)),math.sin(rad(lat))));Rq=axd.to_track_quat('Z','Y').to_matrix().to_4x4();r=.186
    if L:b.lathe([(0,1.664),(.075,1.664),(.066,1.674),(.05,1.679),(0,1.680)],M,14,0,.075)                          # mortar bed under the rim; the plate stands on the cap itself (official_sundial_view.jpg)
    b.push(Matrix.Translation(c)@Rq);n=q(72,20,8)
    if L==2:
        k_=len(b.f);b.lathe([(0,-.022),(.010,-.026),(.016,-.0345),(r-.006,-.035),(r,-.030),(r,.030),(r-.006,.035),(r-.022,.035),(r-.025,.032),(r-.052,.032),(r-.054,.035),(.040,.035),(.036,.039),(.012,.040)],M,n)
        for i_ in range(k_,len(b.f)):                         # the faces of the plate are flat, only the rim is round
            z_=[(b.M[-1].inverted()@V(b.v[p_])).z for p_ in b.f[i_]];b.sm[i_]=max(z_)-min(z_)>.03
        for i in range(48):
            b.push(Matrix.Rotation(2*math.pi*i/48,4,'Z'));w=.0022 if i%2 else .003;b.box(r-.050+(.012 if i%2 else 0),r-.027,-w/2,w/2,.0322,.0334,'m_carve','b');b.pop()
        for i in range(12):
            a=2*math.pi*(i+.5)/12;b.push(Matrix.Rotation(a,4,'Z')@Matrix.Translation((r-.073,0,.0353))@Matrix.Rotation(-math.pi/2,4,'Z'));P_,F_,_=glyph('午未申酉戌亥子丑寅卯辰巳'[i],'kai');tri(b,np.c_[P_*.024,np.zeros(len(P_))],F_,'m_carve',False);b.pop()
        for z in(-.034,.034):b.lathe([(.020,z),(.018,z+.004*(1 if z>0 else -1))][::1 if z<0 else 1],'m_carve',16) if False else None
    else:b.lathe([(0,-.035),(r-.006,-.035),(r,-.030),(r,.030),(r-.006,.035),(0,.035)],M,n)
    if L:b.lathe([(0,-.1),(.0038,-.098),(.0045,-.03),(.013,-.0352),(.019,-.0356),(.024,-.0352)],'m_rust',q(12,6,3));b.lathe([(.0060,.035),(.0050,.12),(.0007,.15)],'m_rust',q(10,5,3))          # stub of the iron gnomon in a rusty hole
    b.pop();b.pop()
@asset('mon_wangguowei')
def f_wang(b):
    """海寧王靜安先生紀念碑 1929 (design 梁思成): slab 2.3 m on a stepped base"""
    M='m_stele';w,d=.43,.125
    for h,dd,z0,z1 in((.78,.44,0,.14),(.66,.34,.14,.26)):bx(b,-h,h,-dd,dd,z0,z1,M,.01)
    b.sweep([(-.56,-.25),(.56,-.25),(.56,.25),(-.56,.25)],[(0,.26),(0,.34),(-.02,.36),(-.05,.375),(-.05,.45),(-.02,.47),(0,.49),(0,.56),(-.012,.575),(-.25,.578)] if L==2 else [(0,.26),(0,.36),(-.05,.38),(-.05,.46),(0,.48),(0,.57),(-.25,.578)] if L else [(0,.26),(0,.57),(-.25,.578)],M,True)
    bx(b,-w,w,-d,d,.57,2.87,M,.012);bx(b,-w-.0,w+.0,-d-.0,d+.0,2.875,2.90,M,.004) if L==2 else None
    page(b,['海寧王靜安先生紀念碑'],.0,2.74,.185,'m_ink','kai',step=1.12,y=-d-.002)
    with b.at(0,0,0,180):
        cols=[W_(24,i) for i in range(7)] if L==2 else []   # the real epitaph is not transcribed
        page(b,cols,.36,2.72,.062,'m_ink','kai',.118,-d-.002,1.14)
@asset('mon_wenyiduo')
def f_wen(b):
    # platform, black base, seated red granite figure, name wall behind to his left
    bx(b,-1.55,5.2,-1.35,1.75,0,.17,'m_palegran',.012);bx(b,-1.35,1.15,-.72,.75,.17,.45,'m_blackgran',.006);say(b,'聞一多教授 詩人學者烈士',-.1,.34,.085,'m_gold','xing',-.723);say(b,'1899-1946',-.1,.24,.045,'m_gold','tim',-.723)
    F_=Facet(5,.075,box=((-1,-1,0),(1,1,2.4)));N=Noise(4,.16,12);j=J(hd=(-.17,-.20,1.93),yaw=14,pit=16,rol=-4);hs=1.76;Pt=Noise(15,.045,14)
    def f(P):
        x,y,z=P.T
        rb=smax(poly2(x,z,[(-.70,0),(.70,0),(.69,.5),(.62,1.0),(.55,1.35),(.42,1.62),(.18,1.76),(-.10,1.76),(-.30,1.52),(-.42,1.10),(-.58,.62)]),np.abs(y-.03-.05*np.clip(z,0,1))-np.interp(z,(0,.6,.9,1.3,1.75),(.54,.50,.40,.32,.20)).astype(np.float32),.26)
        lap=skirt(P,[(.3,.78),(-.44,.80),(-.60,.66),(-.63,0),(.3,0)],((0,.5,.8),(.68,.62,.56)),.016,13,.14);d=smin(rb,lap,.12)
        d=smin(d,un([limb(P,(-.34,-.05,1.50),(-.46,-.40,1.02),(0,1),(.17,.145)),limb(P,(-.46,-.40,1.02),(-.42,-.50,1.42),(0,1),(.14,.085))],.05),.06)
        d=smin(d,un([limb(P,(.46,-.0,1.44),(.46,-.32,.98),(0,1),(.18,.16)),limb(P,(.46,-.32,.98),(-.02,-.62,.86),(0,1),(.15,.095))],.06),.06)
        d=smin(d,limb(P,(-.08,-.02,1.66),(-.15,-.12,1.82),(0,1),(.15,.12)),.07);d=smin(d,un([hand(P,(-.42,-.51,1.42),(-.36,-.54,1.67),1.75,.9,(.6,-.5,0)),hand(P,(-.02,-.62,.86),(-.28,-.68,.78),1.75,.6,(0,0,-1))],.02),.02)
        d=smin(d,limb(P,(-.36,-.06,1.52),(.02,-.33,1.42),(0,1),(.05,.06)),.05);d=smin(d,limb(P,(.24,-.06,1.66),(.02,-.33,1.42),(0,1),(.05,.06)),.05)
        for t in(0,.07,.15):d=d+.016*np.exp(-(((z-1.12+t*1.6)-.45*(x+.1)-.8*(y+.4)*0)/.022)**2)*(y<-.1)*(np.abs(x)<.4)      # cut folds across the chest
        d=d+.010*F_(P)+.006*N(P);return smin(d,head(P,j,'bush',.09,hs)+.003*F_(P),.03)+.0035*Pt(P)
    b.push(Matrix.Translation((-.10,.0,.45)));solid(b,f,(-.85,-.95,0),(.85,.68,2.45),'m_redgran',(220,2800,46000),.0135,floor=0.);specs(b,j,'m_redgran',hs,r=.006)
    if L==2:pipe(b,[(-.36,-.57,1.62),(-.29,-.54,1.71),(-.21,-.42,1.80)],.016,'m_redgran',8);b.lathe([(.016,1.55),(.034,1.57),(.037,1.65),(.024,1.652),(.02,1.62)],'m_redgran',12,-.365,-.58)
    b.pop()
    X0,X1,y=.25,4.25,1.05;W=.8;H=2.55
    for x in(1.35,4.05) if L else():b.box(x-.12,x+.12,y,y+.22,.17,.55,'m_palegran','bt')
    if L:
        b.box(X0,X1,y+.02,y+.24,.55,.55+H-.15,'m_blackbase','')
        for i in range(5):
            for k in range(3):bx(b,X0+W*i+.004,X0+W*(i+1)-.004,y,y+.03,.55+.8*k+.004,.55+.8*(k+1)-.004,'m_greengran',.003,'n')
    else:b.box(X0,X1,y,y+.24,.5,.55+H-.15,'m_greengran','b')
    for c,x,z,h in(('詩人主要的天賦是愛',X0+3.25,2.72,.205),('愛他的祖國愛他的人',X0+2.45,2.72,.205),('民',X0+1.72,2.72,.205),('聞一多',X0+1.72,2.12,.17)):say(b,c,x,z,h,'m_gold','xing',y-.003,True,1.04)
@asset('mon_zhuziqing')
def f_zhu(b):
    """朱自清 seated on a rock in a long gown: right hand flat on the right knee, left hand down on the rock, right shoe forward, round glasses, standing collar (ref/shuimu/清華大學朱自清像.jpg, tp_zhu2.jpg)"""
    M='m_gzhu';j=J(hd=(.0,-.045,1.375),nk=(0,.015,1.19),ch=(0,.03,.97),pe=(0,.08,.60),sl=(.158,.03,1.075),sr=(-.158,.03,1.075),el=(.248,.075,.83),er=(-.246,.02,.81),wl=(.300,-.045,.615),wr=(-.215,-.255,.70),fl=(.315,-.085,.515),fr=(-.175,-.405,.655),yaw=-5,pit=3)
    N=Noise(8,.05,10);Rk=Facet(9,.30);U=lambda t,z,a:np.interp(z,t,a).astype(np.float32)
    def f(P):
        x,y,z=P.T
        # upper gown: one smooth shell from the sloping shoulders to the lap
        zz=(.52,.70,.86,1.00,1.10,1.17,1.215);hw=U(zz,z,(.232,.208,.196,.196,.180,.118,.074));hd=U(zz,z,(.205,.185,.165,.150,.130,.100,.066));cy=U(zz,z,(.02,.03,.03,.025,.025,.025,.012));a=np.hypot(x/hw,(y-cy)/hd);tr=a*(a-1)/np.maximum(np.hypot(x/hw**2,(y-cy)/hd**2),1e-4);tr=smax(tr,np.maximum(.50-z,z-1.215),.02)
        tr=tr-.0055*np.sin(z*30+x*16+3*np.sin(x*7))*np.clip((1.02-z)*4,0,1)*(y<cy)                     # cloth pushed together above the lap
        d=smin(tr,un([limb(P,(0,.02,1.135),j.sl,(0,.5,1),(.080,.074,.066)),limb(P,(0,.02,1.135),j.sr,(0,.5,1),(.080,.074,.066))],.02),.045);d=smin(d,limb(P,(0,.018,1.17),(0,.004,1.262),(0,.6,1),(.078,.074,.071)),.006)            # standing collar
        # lap and skirt: outline from the side, straight fall from the knees to the hem
        kn=-.405-.030*np.clip(-x/.15,-1,1);sd=poly2(y,z,[(.17,.70),(-.10,.735),(-.33,.700),(-.425,.655),(-.455,.55),(-.480,.135),(-.12,.125),(-.06,.40),(.17,.42)]);w=U((.12,.45,.62,.74),z,(.262,.250,.235,.205));sk=smax(sd,np.abs(x+.005)-w,.07)
        sag=np.exp(-(x/.10)**2);sk=sk+.050*sag*np.clip((-y-.10)*4,0,1)*np.clip((z-.30)*3,0,1)                # hollow between the knees
        fr=np.clip((.66-z)*3,0,1);sk=sk-.0125*fr*np.sin(x*46+3.2*np.sin(z*5+.6)+x*x*40)*np.clip((.36-np.abs(x))*6,0,1)*(y<-.2)-.009*np.sin((z+1.9*x*x)*52)*np.exp(-(x/.17)**2)*np.clip((-y-.05)*5,0,1)*np.clip((z-.32)*4,0,1)      # long falling folds, hanging curves across the lap
        d=smin(d,sk,.045)
        for sg,S,E,W,Fg in((1,j.sl,j.el,j.wl,j.fl),(-1,j.sr,j.er,j.wr,j.fr)):
            sl=un([limb(P,S,E,(0,.5,1),(.068,.072,.076)),limb(P,E,W,(0,.7,1),(.076,.070,.078))],.03)-.0045*np.sin(z*34+x*30*sg+y*46)*np.clip((.95-z)*5,0,1)-.004*np.sin(x*sg*70+z*18)*np.clip((z-.88)*6,0,1);cut=(P-W)@((W-E)/np.linalg.norm(W-E));sl=smax(sl,cut-.012,.006);d=smin(d,sl,.022);d=smin(d,limb(P,W-(W-E)*.12,W+(Fg-W)*.25,(0,1),(.034,.032)),.004);d=smin(d,hand(P,W+(Fg-W)*.12,Fg+(Fg-W)*.12,1.12,.35,(0,0,-1) if sg<0 else (.3,-1,0)),.006)
        # closing seam of the gown: from the collar to the right arm and down the side
        q=np.abs(P-A_(0,0,0));e=np.minimum(np.maximum(np.abs(z-(1.165-.55*np.maximum(-x,0)-.0)),np.maximum(x-.0,-x-.17)),9);d=d+.004*np.clip(1-e/.007,0,1)*(y<cy)
        shoe=un([limb(P,(-.135,-.40,.135),(-.150,-.625,.108),(0,.45,.8,1),(.052,.056,.050,.030)),limb(P,(.135,-.34,.14),(.150,-.52,.108),(0,.45,.8,1),(.050,.054,.048,.030))],.01);shoe=smin(shoe,un([limb(P,(-.13,-.37,.30),(-.135,-.40,.14),(0,1),(.055,.050)),limb(P,(.13,-.32,.30),(.135,-.35,.14),(0,1),(.055,.050))],.01),.02);d=smin(d,shoe,.006)
        rk=slabxz(P,[(-.30,.05),(.43,.05),(.45,.28),(.40,.50),(.30,.535),(.10,.52),(-.25,.50),(-.33,.3)],-.22,.36,.06)+.028*Rk(P)+.003*N(P);d=smin(d,rk,.010)
        pl=rbox(P,(0,-.14,.045),(.47,.55,.045),.010)+.010*np.clip((z-.055)*40,0,1)*(.5+.5*Rk(P));d=smin(d,pl,.006)
        hp=((P-j.hd)@j.R())/1.24;hx,hy,hz=hp.T;fl=.098-.30*np.clip(np.abs(hx-.012)-.020,0,.04)        # receding hair line, parted above the left eye, combed back
        hr=ell(hp,(0,.018,.038),(.087,.106,.095))+.0009*np.sin(np.arctan2(hx-.02,hz+.02)*30+hy*20);hr=smax(hr,np.maximum(np.where(hy<-.02,fl-hz,-9),np.where(hy>=-.02,.012-.55*(hy+.02)-hz,-9)),.006);hr=hr+.006*np.exp(-((hx-.028)/.004)**2)*(hz>.06)
        return smin(smin(d+.0006*N(P),head(P,j,'none',0,1.24,1.25),.008),hr*1.24,.005)
    solid(b,f,(-.52,-.74,0),(.54,.45,1.60),M,(240,9000,60000),.0085,S=1.07,floor=0.)
    R_=j.R();Q=lambda x,y,z:tuple((j.hd+R_@A_(x,y,z)*1.24)*1.07)
    if L==1:                                                       # the glasses must read on the page too
        for e in(-1,1):pipe(b,[Q(e*.031+.021*math.cos(a),-.103,.011+.019*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]],.0042,'m_gzhud',3,True);pipe(b,[Q(e*.052,-.102,.014),Q(e*.083,.0,.012)],.004,'m_gzhud',3)
    specs(b,j,'m_gzhud',1.24,1.07,.0042)
    if L:say(b,'朱自清教授　文學家',.0,.047,.058,'m_ink','kai',-.7415)
@asset('mon_mayuehan')
def f_ma(b):
    # pebble bed with granite kerb, black plinth, seated pink granite figure
    for a in(((-1.95,1.95,-1.55,-1.40),(-1.95,1.95,1.35,1.5),(-1.95,-1.80,-1.40,1.35),(1.80,1.95,-1.40,1.35)) if L else()):bx(b,*a,0,.10,'m_granp',.01)
    b.face([(-1.8,-1.4,.045),(1.8,-1.4,.045),(1.8,1.35,.045),(-1.8,1.35,.045)],'m_pebbled')
    if L==2:
        r=random.Random(2)
        for i in range(1500):
            x,y=r.uniform(-1.77,1.77),r.uniform(-1.37,1.32)
            if abs(x)<1.12 and abs(y)<.92:continue
            s=r.uniform(.018,.032);a=r.uniform(0,6.3);p=[(x+s*math.cos(a+k*math.pi/2.5),y+s*.75*math.sin(a+k*math.pi/2.5)) for k in range(5)]
            for k in range(5):b.face([(*p[k],.045),(*p[(k+1)%5],.045),(x,y,.045+s*.8)],r.choice(['m_pebbled','m_blackbase','m_rockdark']),None,True)
    bx(b,-1.1,1.1,-.9,.9,.045,.50,'m_blackgran',.006);say(b,'馬約翰教授 體育教育家',0,.34,.115,'m_gold','wei',-.903);say(b,'1882-1966',0,.19,.06,'m_gold','tim',-.903)
    j=J(hd=(.02,-.07,1.60),nk=(0,.02,1.42),ch=(0,.03,1.21),pe=(0,.10,.86),sl=(.215,.02,1.36),sr=(-.215,.02,1.36),el=(.36,.02,1.08),er=(-.38,.02,1.09),wl=(.14,-.26,.93),wr=(-.17,-.24,.95),fl=(.07,-.36,.86),fr=(-.10,-.34,.90),hl=(.10,.08,.84),hr=(-.10,.08,.84),kl=(.17,-.36,.80),kr=(-.16,-.37,.80),al=(.12,-.42,.40),ar=(-.14,-.30,.40),tl=(.14,-.56,.33),tr=(-.15,-.45,.33),pit=2,yaw=-6)
    N=Noise(3,.10,12);F_=Facet(6,.045,box=((-1,-1,0),(1,1,2)));Rk=Facet(7,.25)
    def f(P):
        x,y,z=P.T;d=nude(P,j,1.22,False);cl=un([ell(P,(0,.02,1.20),(.235,.170,.225)),limb(P,(0,.04,1.10),(0,.09,.86),(0,1),(.200,.215)),limb(P,j.sr,j.sl,(0,1),(.09,.09))],.06)
        for s in(-1,1):S,E,W=(j.sl,j.el,j.wl) if s>0 else (j.sr,j.er,j.wr);cl=smin(cl,un([limb(P,S,E,(0,1),(.088,.078)),limb(P,E,E*.45+W*.55,(0,1),(.078,.066))],.02)+.004*np.sin(z*60+x*30),.03)
        sh=un([limb(P,j.hl,j.kl*.92+j.hl*.08,(0,1),(.150,.138)),limb(P,j.hr,j.kr*.92+j.hr*.08,(0,1),(.150,.138))],.07);d=smin(d,smin(cl,sh,.05),.006)
        d=smin(d,un([hand(P,j.wl,j.fl,1.1,.5,(0,0,-1)),hand(P,j.wr,j.fr,1.1,.5,(0,0,-1))],.01),.012);d=smin(d,un([ell(P,(.02,-.125,1.415),(.022,.014,.014)),ell(P,(-.025,-.12,1.415),(.035,.012,.022)),ell(P,(.065,-.12,1.415),(.035,.012,.022))],.004),.004)
        rk=smax(slabxz(P,[(-.42,0),(.46,0),(.47,.35),(.40,.66),(.20,.80),(-.25,.80),(-.38,.55)],-.42,.42,.12)+.075*Rk(P),-(d-.004),.02);d=smin(d,rk,.03)
        return smin(d+.0030*F_(P)+.002*N(P),head(P,j,'none',0,1.36),.015)
    b.push(Matrix.Translation((0,0,.5)));solid(b,f,(-.62,-.72,0),(.62,.55,1.86),'m_pinkgran',(210,2700,44000),.011,S=1.12,floor=0.);b.pop()
@asset('mon_wuhan')
def f_wuhan(b):
    """吴晗 on 荒岛: 2.6 m, arms crossed, legs merge into the block"""
    M='m_brownpink';j=J(hd=(-.02,-.05,1.67),yaw=-8,sl=(.17,.01,1.43),sr=(-.17,.01,1.43),el=(.27,-.10,1.18),er=(-.27,-.10,1.18),wl=(-.11,-.225,1.245),wr=(.12,-.235,1.145),fl=(-.24,-.17,1.27),fr=(.25,-.20,1.13))
    N=Noise(2,.06,12);F_=Facet(8,.035,box=((-1,-1,0),(1,1,2)));S=1.45
    def f(P):
        x,y,z=P.T;bl=slabxz(P,[(-.30,0),(.345,0),(.335,.45),(.27,.72),(.22,.88),(-.20,.90),(-.27,.6)],-.24,.24,.05)
        c=un([ell(P,(0,.0,1.26),(.215,.140,.23)),limb(P,(0,0,1.15),(0,0,.86),(0,1),(.17,.205),flat=(A_(0,1,0),1.25)),limb(P,j.sr,j.sl,(0,1),(.088,.088)),limb(P,(0,.01,1.42),(0,-.02,1.56),(0,1),(.066,.058))],.06);sk=smax(limb(P,(-.06,-.02,1.0),(-.07,-.05,.58),(0,1),(.20,.215),flat=(A_(0,1,0),1.2))+.008*np.sin(x*40+z*6),.60-z+.10*x,.01);c=smin(c,sk,.04)
        for s,(Sx,E,W,Fg) in dict(l=(j.sl,j.el,j.wl,j.fl),r=(j.sr,j.er,j.wr,j.fr)).items():c=smin(c,un([limb(P,Sx,E,(0,1),(.088,.078)),limb(P,E,W,(0,.8,1),(.078,.062,.066))],.02)+.0028*np.sin(x*38+z*30+3*np.sin(z*9)),.022);c=smin(c,hand(P,W,Fg,1.05,.2,(0,1,0)),.008)
        lap=un([limb(P,(-.07,-.05,1.44),(.0,-.135,1.30),(0,1),(.022,.02)),limb(P,(.07,-.05,1.44),(.0,-.135,1.30),(0,1),(.022,.02))],.01);c=smin(c,lap,.01)
        return smin(smin(bl,c,.03)+.0030*F_(P)+.0012*N(P),head(P,j,'short',0,1.27),.01)
    solid(b,f,(-.45,-.36,0),(.45,.34,1.90),M,(230,2700,44000),.0085,S=S,floor=0.);specs(b,j,M,1.27,S,.0035)
    if L:b.box(.10*S,.30*S,-.249*S,-.235*S,.30*S,.62*S,M,'n');page(b,['吴晗'],.20*S,.58*S,.17,'m_carve','xing',y=-.25*S)
def hedge(b,R0,w,h,m=None,seed=1):
    """clipped ring hedge of small leaves over a dark core"""
    n=q(48,20,10);pr=[(R0-w/2,0),(R0-w/2,h-.06),(R0-w/2+.06,h),(R0+w/2-.06,h),(R0+w/2,h-.06),(R0+w/2,0)][::-1]
    if L<2:b.lathe(pr,'m_leaf',n);return
    b.lathe(pr,'m_leafd',n);r=random.Random(seed);per=2*h+w
    for i in range(15000):
        t=r.uniform(0,per);a=r.uniform(0,2*math.pi)
        if t<h:R_,z,nr,nz=R0+w/2,t,1,0
        elif t<h+w:R_,z,nr,nz=R0+w/2-(t-h),h,0,1
        else:R_,z,nr,nz=R0-w/2,t-h-w,-1,0
        n_=V((nr*math.cos(a)+r.gauss(0,.5),nr*math.sin(a)+r.gauss(0,.5),nz+r.gauss(0,.5))).normalized();u=n_.orthogonal().normalized();u.rotate(Matrix.Rotation(r.uniform(0,6.3),3,n_));v=n_.cross(u);c=V((R_*math.cos(a),R_*math.sin(a),z))+n_*r.uniform(0,.035);s=r.uniform(.018,.030);b.face([c-u*s,c-v*s*.5,c+u*s,c+v*s*.5],r.choice(('m_leaf','m_leaf','m_leafl','m_leafd')))
@asset('mon_confucius')
def f_conf(b):
    M='m_palegran';b.lathe([(2.72,0),(2.72,.16),(2.55,.16),(2.55,.05),(0,.05)],'m_granp',q(56,24,10),smooth=False);hedge(b,1.95,1.05,.80);b.lathe([(1.42,.06),(0,.06)],'m_soil',16) if L else None
    bx(b,-.62,.62,-.52,.52,.05,.24,'m_blackgran',.008)
    j=J(hd=(0,-.06,1.655),pit=4,wl=(.045,-.24,1.23),wr=(-.045,-.245,1.21),fl=(-.03,-.30,1.36),fr=(.035,-.275,1.33));N=Noise(3,.09,10);F_=Facet(3,.03,box=((-1,-1,0),(1,1,2)))
    def f(P):
        x,y,z=P.T;U=lambda t,a:np.interp(z,t,a).astype(np.float32);zz=(0,.12,.5,.95,1.25,1.42,1.48);hw=U(zz,(.33,.27,.225,.215,.225,.17,.08));hd=U(zz,(.27,.22,.18,.16,.15,.11,.06));a=np.arctan2(y,x);k0=np.hypot(x/hw,y/hd);d=k0*(k0-1)/np.maximum(np.hypot(x/hw**2,y/hd**2),1e-5);d=smax(d-np.clip((1.0-z)/1.,0,1)*(.013*np.sin(a*8+z*3)+.007*np.sin(a*15)),np.maximum(-z,z-1.48),.02)
        d=un([d,limb(P,(-.16,.01,1.40),(.16,.01,1.40),(0,1),(.085,.085)),limb(P,(0,.01,1.44),(0,-.02,1.56),(0,1),(.062,.055))],.05)
        for s in(-1,1):   # wide sleeves: a sheet hanging from the forearm to the knee
            Q=P*A_(s,1,1);d=smin(d,limb(Q,(.18,.0,1.38),(.27,-.03,1.10),(0,1),(.092,.10)),.04);d=smin(d,limb(Q,(.27,-.03,1.10),(.06,-.22,1.20),(0,1),(.095,.065)),.04)
            u=(Q[:,0]-.06)*.72+(-.22-y)*-.69;pl=[(.02,1.19),(.24,1.06),(.33,1.18),(.36,.95),(.34,.70),(.25,.56),(.14,.62),(.06,.85)];w=y+.215-(Q[:,0]-.05)*.75;sl=smax(poly2(Q[:,0],z,pl),np.abs(w)*.8-.042,.03)-.010*np.sin((Q[:,0]*.8+z*.55)*34+s)*np.clip((1.1-z)/.3,0,1);d=smin(d,sl,.035)
        d=smin(d,un([hand(P,(.05,-.225,1.21),(-.03,-.285,1.37),1.12,.4,(-.6,-.6,.2)),hand(P,(-.05,-.23,1.19),(.03,-.265,1.33),1.12,.4,(.6,.6,.2))],.012),.012)
        for s in(-1,1):d=smin(d,limb(P,(s*.10,-.06,1.45),(-s*.03,-.165,1.18),(0,1),(.022,.020)),.012)
        d=smin(d,rbox(P,(.0,-.175,.72),(.045,.02,.36),.01),.02);d=smin(d,un([ell(P,(-.13,-.24,.03),(.075,.13,.055)),ell(P,(.13,-.24,.03),(.075,.13,.055))],.03),.02)
        return smin(d+.0010*N(P)+.0016*F_(P),head(P,j,'bun',.17,1.24),.008)
    b.push(Matrix.Translation((0,0,.24)));solid(b,f,(-.46,-.44,0),(.46,.34,1.92),M,(180,2600,48000),.0085,S=1.35,floor=0.);b.pop()
@asset('mon_tutors')
def f_tut(b):
    """國學四大導師: 梁啟超 趙元任 王國維 陳寅恪 from the left, on a rough white block, before the inscription wall"""
    y=2.6;bx(b,-6.2,5.6,y,y+.45,0,3.95,'m_whitec',.012)
    if L:
        for z in(1.32,2.63):b.box(-6.2,5.6,y-.0015,y,z-.004,z+.004,'m_granp','n')
        T,U_,W__,C_=([W_(n,i*7+k) for i in range(c)] for k,(c,n) in enumerate(((7,24),(5,20),(6,22),(5,24))))   # texts not legible in the photo
        k=2 if L==1 else 1
        for cols,x1 in((T,-3.45),(U_,-1.0),(W__,1.45),(C_,4.3)):page(b,cols[::k] if L==2 else [],x1,3.42,.092,'m_cortend','kai',.185,y-.003,1.13)
    R_=Facet(3,.22);N=Noise(5,.10,14)
    def blk(P):return smax(slabxz(P,[(-3.0,0),(3.0,0),(3.02,.45),(2.92,.76),(-2.80,.78),(-2.98,.55)],-.62,.60,.10)+.05*R_(P)*np.clip((.74-P[:,2])*8,0,1)+.012*N(P),P[:,2]-.75,.02)
    solid(b,blk,(-3.2,-.8,0),(3.2,.8,.85),'m_marblew',(80,700,20000),.024,floor=0.);b.box(-2.25,2.15,-.36,.36,.74,.79,'m_bronzed','b');M='m_bronze';S=1.26
    n=(70,900,17500);b.push(Matrix.Translation((0,0,.79)))
    b.push(Matrix.Translation((-1.62,-.06,0)));gown(b,J(el=(.25,.03,1.13),er=(-.25,.03,1.13),wl=(.22,-.02,.87),wr=(-.22,-.02,.87),fl=(.21,-.04,.76),fr=(-.21,-.04,.76),hd=(0,-.03,1.645),yaw=4),M,'crew',n=n,S=S,w=1.12,hem=.13,seed=2);b.pop()
    # Zhao Yuanren: western suit, hands in the pockets, one leg out
    j=J(hd=(0,-.03,1.625),sl=(.185,.01,1.41),sr=(-.185,.01,1.41),el=(.27,.06,1.14),er=(-.27,.06,1.14),wl=(.19,-.04,.96),wr=(-.19,-.04,.96),fl=(.15,-.07,.90),fr=(-.15,-.07,.90),kl=(.13,-.02,.50),kr=(-.10,-.05,.50),al=(.16,.03,.09),ar=(-.19,-.03,.09),tl=(.20,-.14,.03),tr=(-.22,-.20,.03),yaw=-6);Ns=Noise(6,(.10,.10,.12),12)
    def suit(P,d):
        x,y,z=P.T;t=un([ell(P,(0,.0,1.25),(.205,.135,.21)),limb(P,(0,0,1.16),(0,.01,.86),(0,1),(.150,.178),flat=(A_(0,1,0),1.3)),limb(P,j.sr,j.sl,(0,1),(.078,.078))],.06);t=smax(t,np.maximum(.80-z,-(y+.40)),.01)
        for s in 'lr':
            S_,E,W=[getattr(j,k+s) for k in 'sew'];t=smin(t,un([limb(P,S_,E,(0,1),(.078,.068)),limb(P,E,W,(0,1),(.068,.056))],.02),.03)
        v=smax(-(np.abs(x)*2.6-(z-1.12)),-(y+.0),.01);t=smax(t,-smax(-v*0+np.abs(x)*2.2-(z-1.10)*.62,y+.085,.01),.01);lg=un([limb(P,j.hl,j.kl,(0,1),(.105,.080)),limb(P,j.kl,j.al,(0,1),(.080,.072)),limb(P,j.hr,j.kr,(0,1),(.105,.080)),limb(P,j.kr,j.ar,(0,1),(.080,.072))],.025);lg=smax(lg,.07-z,.01);d=smin(d,smin(t,lg,.015)+.0022*Ns(P),.004);d=smin(d,limb(P,(0,-.105,1.43),(0,-.135,1.12),(0,1),(.014,.022),flat=(A_(0,1,0),2.)),.004);return d
    b.push(Matrix.Translation((-.58,.08,0)));figure(b,j,M,'crew',0,n,S=S,extra=suit);specs(b,j,M,1,S);b.pop()
    j=J(el=(.27,-.06,1.17),er=(-.27,-.06,1.17),wl=(-.05,-.215,1.12),wr=(.05,-.235,1.10),fl=(-.15,-.21,1.12),fr=(.14,-.23,1.08),hd=(0,-.03,1.63))
    def jacket(P,d):
        x,y,z=P.T;w=un([ell(P,(0,0,1.22),(.225,.155,.24)),limb(P,(0,0,1.1),(0,0,.95),(0,1),(.19,.215),flat=(A_(0,1,0),1.25))],.05);w=smax(w,.88-z,.01);d=smin(d,w,.01)
        for i in range(5):d=smin(d,limb(P,(-.035,-.157+.02*abs(i-2)*.3,1.36-.075*i),(.035,-.157+.02*abs(i-2)*.3,1.36-.075*i),(0,1),(.008,.008)),.004)
        return smin(d,ell(P,(.0,-.01,1.72),(.083,.092,.045)),.004)
    b.push(Matrix.Translation((.55,-.06,0)));gown(b,j,M,'crew',.05,n=n,S=S,w=1.08,hem=.13,seed=4,extra=jacket,sl=(.085,.085,.082));specs(b,j,M,1,S);b.pop()
    b.push(Matrix.Translation((1.60,.02,0)));gown(b,J(el=(.33,.07,1.16),er=(-.33,.07,1.16),wl=(.21,.10,.99),wr=(-.21,.10,.99),fl=(.13,.13,.95),fr=(-.13,.13,.95),hd=(0,-.03,1.615),yaw=5),M,'bush',n=n,S=S*.97,w=.98,hem=.17,seed=6);b.pop();b.pop();plate(b,3.6,-1.6)
@asset('mon_shihuang')
def f_shi(b):
    """施滉 relief on the wall of 三教: put its back (y=0) on the wall; bottom edge 1.6 m above ground"""
    z0=1.6;M='m_marblew'
    if L:
        b.box(-2.0,2.0,-.03,0,z0,z0+2.0,'m_granp','n')
        for i in range(6):
            for k in range(3):bx(b,-2+4/6*i+.002,-2+4/6*(i+1)-.002,-.055,-.03,z0+2/3*k+.002,z0+2/3*(k+1)-.002,M,.002,'n')
    else:b.box(-2,2,-.055,0,z0,z0+2,M,'n')
    j=J(hd=(0,0,0),yaw=35,pit=0)
    def f(P):
        p=P/5.3;d=head(p,j,'short');d=smin(d,un([limb(p,(-.012,.02,-.06),(-.03,.04,-.17),(0,1),(.055,.058)),limb(p,(-.10,.05,-.165),(.06,-.0,-.185),(0,1),(.038,.036))],.03),.012);return smax(d*5.3*.8,P[:,1]-.0,.02)
    b.push(Matrix.Translation((-.98,-.055,z0+1.17))@Matrix.Diagonal((1,.42,1,1)));solid(b,f,(-1.,-.9,-1.35),(1.,.05,.95),'m_bronzed',(180,2200,30000),.022);specs(b,j,'m_bronzed',1.,5.3*.94,.0045);b.pop()
    if L==2:
        for i in range(6):say(b,W_(24 if i<5 else 9,i),.92,z0+1.05-.085*i,.055,'m_carve','kai',-.057,step=1.05)
        say(b,W_(4,9),-1.62,z0+.62,.06,'m_carve','kai',-.057,True)
@asset('mon_heroes')
def f_her(b):
    """清華英烈碑: brown rock over a terrace, black name panel, marble front, viewing court wall"""
    W='m_marblew';b.box(-4.6,4.6,.0,3.4,.02,1.20,'m_granp','b')
    bx(b,-4.6,4.6,-.05,.0,0,1.05,W,.004,'n') if L==0 else None
    if L:
        for i in range(8):bx(b,-4.6+1.15*i+.003,-4.6+1.15*(i+1)-.003,-.06,0,.0,.72,W,.004,'n')
    bx(b,-4.75,4.75,-.18,.6,.72,.80,'m_granp',.01,'');b.box(-3.9,3.9,.40,.95,.80,1.92,'m_gran','b');bx(b,-4.0,4.0,.34,1.0,1.90,2.02,'m_granp',.01,'');b.box(-3.55,3.55,.385,.40,.96,1.80,'m_blackgran','n')
    if L==2:
        r=random.Random(5)
        for i in range(60):say(b,W_(3,i),3.4-.1155*i,1.72,.058,'m_gold','kai',.382,True,1.1)
        for i in range(3):bx(b,-3.7,3.7,.95+i*.5,1.45+i*.5,1.20,1.22,'m_soil',0)
    P,F=rock(b,[(-.60,0),(.62,0),(.66,.7),(.60,1.5),(.62,1.92),(.30,2.02),(-.2,1.94),(-.52,2.05),(-.66,1.5),(-.58,.7)],-.45,.35,'m_rockbrown',4,.045,.4,n=(110,1500,24000),h=.02,flatfront=.7) if 0 else (None,None)
    b.push(Matrix.Translation((0,2.2,1.18)));P,F=rock(b,[(-.60,0),(.62,0),(.66,.7),(.60,1.5),(.62,1.92),(.30,2.02),(-.2,1.94),(-.52,2.05),(-.66,1.5),(-.58,.7)],-.42,.35,'m_rockbrown',4,.04,.4,n=(110,1500,24000),h=.02,flatfront=.7)
    carve(b,(P,F),[(c,.24-.44*k,1.68-.26*i,.22,'xing') for k,s in enumerate(('祖國兒女','清華英烈')) for i,c in enumerate(s)],'m_gold');b.pop()
    bx(b,-5.4,5.4,-3.55,-3.10,0,.72,'m_sand',.015) if L==0 else None
    if L:
        for i in range(12):bx(b,-5.4+.9*i+.002,-5.4+.9*(i+1)-.002,-3.5,-3.15,0,.68,'m_palegran',.006)
        bx(b,-5.45,5.45,-3.55,-3.10,.68,.78,'m_granp',.012,'')
@asset('mon_318')
def f_318(b):
    """三一八斷碑: explanation slab seen; the broken column is inferred from its name and from 1926 descriptions"""
    [b.prism([(1.9*math.cos(rad(a)),1.9*math.sin(rad(a))),(1.9*math.cos(rad(a+w-.4)),1.9*math.sin(rad(a+w-.4))),(1.62*math.cos(rad(a+w-.4)),1.62*math.sin(rad(a+w-.4))),(1.62*math.cos(rad(a)),1.62*math.sin(rad(a)))],0,.42,'m_conc') for w in(q(10,20),) for a in range(-20,200,w)] if L else None
    bx(b,-.42,.42,-.42,.42,0,.26,'m_granp',.012);bx(b,-.34,.34,-.34,.34,.26,.40,'m_granp',.01);N=Noise(2,.25,8)
    f=lambda P:smax(np.hypot(P[:,0],P[:,1])-.21-.004*np.cos(np.arctan2(P[:,1],P[:,0])*16),np.maximum(-P[:,2],P[:,2]-1.42-.32*P[:,0]-.18*P[:,1]-.05*N(P)),.008);b.push(Matrix.Translation((0,0,.40)));solid(b,f,(-.25,-.25,0),(.25,.25,1.7),'m_marblew',(80,900,14000),.010,floor=0.);b.pop()
    say(b,'三一八斷碑',0,1.62,.17,'m_carve','kai',-.214,True) if L else None
    b.push(Matrix.Translation((0,-1.15,.0))@Matrix.Rotation(rad(-58),4,'X'));S='m_stele'
    c=B('t');b.pop();a=rad(22);y0,y1=-1.45,-.80;z0,z1=.10,.10+.65*math.tan(a);A=[(-.45,y0,0),(.45,y0,0),(.45,y1,0),(-.45,y1,0)];C=[(-.45,y0,z0),(.45,y0,z0),(.45,y1,z1),(-.45,y1,z1)]
    for i in range(4):j=(i+1)%4;b.face([A[i],A[j],C[j],C[i]],S)
    b.face(C,S);b.push(Matrix.Translation((0,y0,z0))@Matrix.Rotation(-(math.pi/2-a),4,'X'))
    if L:page(b,['「三一八」斷碑'],.375,.63,.062,'m_greentext','kai',y=-.002,step=1.15)
    if L==2:page(b,['一九二六年為紀念在','三一八反帝愛國示威中','慘遭段祺瑞執政府殺害的','韋杰三烈士而建','韋杰三廣西蒙山人','犧牲時為我校大學部一年','級學生臨終前遺言','我心甚安但中國快強起','來啊時年僅廿三歲'],.27,.60,.042,'m_greentext','kai',.075,-.002)
    b.pop()
@asset('mon_lianda')
def f_lianda(b):
    """國立西南聯合大學紀念碑 replica: white concrete frame open to the front (+x side is closed with black plates)"""
    b.lathe([(2.5,0),(2.5,.05),(0,.05)],'m_corten',q(64,28,12),smooth=False);W='m_whitec';h=1.05;H=4.0
    # open front -y with stepped reveals, black stele inside, side slots with black plates
    for s in(-1,1):b.box(s*h,s*(h-.16),-h,h,.05,H,W,'b') if L==0 else None
    if L:
        for s in(-1,1):
            with b.at(0,0,0,90*s):   # side wall with the tall slot
                o=rect(-.62,.18,.62,3.35) if s>0 else rect(-.18,.62,.62,3.35);b.fill([(-h,-h,.05),(h,-h,.05),(h,-h,H),(-h,-h,H)],W,[[(x,-h,z) for x,z in o]])
                for i in range(4):
                    p,r=o[i],o[(i+1)%4];b.face([(p[0],-h,p[1]),(r[0],-h,r[1]),(r[0],-h+.13,r[1]),(p[0],-h+.13,p[1])],W)
                b.face([(o[0][0],-h+.13,.62),(o[1][0],-h+.13,.62),(o[1][0],-h+.13,3.35),(o[0][0],-h+.13,3.35)],W);cx=(o[0][0]+o[1][0])/2;b.box(cx-.30,cx+.30,-h+.06,-h+.13,.80,3.10,'m_blackgran','n')
                [say(b,W_(20,i),cx+.22-.088*i,2.98,.06,'m_gold','kai',-h+.057,True,1.5) for i in range(6)] if L==2 else None
    b.box(-h,h,h-.18,h,.05,H,W,'bse') if L==0 else b.face([(h,h,.05),(-h,h,.05),(-h,h,H),(h,h,H)],W)
    b.face([(-h,-h,H),(h,-h,H),(h,h,H),(-h,h,H)],W)
    st=[(h,-h,H),(.92,-.88,3.86),(.80,-.70,3.70),(.68,-.52,3.52)] if L else [(h,-h,H),(.86,-.6,3.7)]
    prev=None
    for i,(w,y,z) in enumerate(st):
        if i==0:prev=(w,y,z);w0=w-.12;b.fill([(-w,y,.05),(w,y,.05),(w,y,z),(-w,y,z)],W,[[(-w0,y,.05+.35),(w0,y,.05+.35),(w0,y,z-.12),(-w0,y,z-.12)]]);prev=(w0,y,z-.12);continue
        pw,py,pz=prev;b.face([(-pw,py,.4),(-pw,y,.4),(-pw,y,pz),(-pw,py,pz)][::1],W);b.face([(pw,y,.4),(pw,py,.4),(pw,py,pz),(pw,y,pz)],W);b.face([(-pw,y,pz),(pw,y,pz),(pw,py,pz),(-pw,py,pz)],W);b.fill([(-pw,y,.4),(pw,y,.4),(pw,y,pz),(-pw,y,pz)],W,[[(-w,y,.4),(w,y,.4),(w,y,z),(-w,y,z)]]) if w<pw else None;prev=(w,y,z)
    pw,py,pz=prev;yb=.45;b.face([(-pw,py,.4),(-pw,yb,.4),(-pw,yb,pz),(-pw,py,pz)],W);b.face([(pw,yb,.4),(pw,py,.4),(pw,py,pz),(pw,yb,pz)],W);b.face([(-pw,yb,pz),(pw,yb,pz),(pw,py,pz),(-pw,py,pz)],W);b.face([(-pw,yb,.4),(pw,yb,.4),(pw,yb,pz),(-pw,yb,pz)],W);b.face([(-h+.12,-h,.4),(h-.12,-h,.4),(h-.12,yb,.4),(-h+.12,yb,.4)],W)
    A=arch(-.56,.56,.62,2.68,q(16,8,4));b.xz(A,.12,.34,'m_blackgran');b.box(-.7,.7,0,.42,.4,.62,W,'b')
    if L==2:
        page(b,['國立西南','聯合大學','紀念碑'],.24,2.98,.115,'m_gold','wei',.17,.118)
        for i in range(16):say(b,W_(24,i),.49-.0655*i,2.40,.048,'m_gold','kai',.118,True,1.15)
@asset('mon_ding')
def f_ding(b):
    """清華世紀鼎 2000: square bronze ding, 2.0 high, mouth 1.67, on a white marble base; 11 fan slabs and drums"""
    D='m_ding';W='m_marblew';frustum(b,1.02,.70,.07,.78,W,.98,.62);frustum(b,1.12,1.12,0,.07,W);bx(b,-.72,.72,-.64,.64,.78,.90,W,.01) if L else None;z0=.90 if L else .78
    for i in range(11):
        a=2*math.pi*(i+.5)/11+math.pi/2;c,s=math.cos(a),math.sin(a);f=lambda r,t:(r*math.cos(a+t),r*math.sin(a+t));r0,r1,t0,t1=1.75,3.55,.10,.205
        if L:
            p=[f(r0,-t0),f(r1,-t1),f(r1,t1),f(r0,t0)];b.prism(p,0,.045,'m_granp');b.lathe([(.235,.045),(.24,.06),(.24,.46),(.225,.48),(0,.48)] if L==2 else [(.225,.045),(.225,.46),(0,.46)],W,q(28,9,5),3.0*c,3.0*s)
            if L==2:
                for t in(-.13,0,.13):b.lathe([(.075,0),(.07,.05),(0,.06)],'m_sandred',7,1.55*math.cos(a+t),1.55*math.sin(a+t))
                b.push(Matrix.Rotation(a+math.pi/2,4,'Z'));say(b,W_(4,i),0,.40,.05,'m_carve','kai',-3.2425,True);b.pop()
        else:b.lathe([(.225,0),(.225,.46),(0,.46)],W,5,3.0*c,3.0*s)
    b.push(Matrix.Translation((0,0,z0)));X,Y=.76,.58;zb,zt=.74,1.48
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=sx*(X-.17),sy*(Y-.17);pr=[(.135,0),(.135,.05),(.095,.09),(.092,.32),(.105,.36),(.092,.40),(.10,.50),(.145,.62),(.15,.78)] if L else [(.13,0),(.10,.3),(.14,.76)];b.lathe(pr,D,q(20,7,4),x,y)
            if L==2:
                for z in(.13,.34):b.lathe([(.098,z-.015),(.112,z),(.098,z+.015)],D,20,x,y)
                for k in range(3):b.push(Matrix.Translation((x,y,0))@Matrix.Rotation(math.atan2(sy,sx)+(k-1)*.7,4,'Z'));b.box(.13,.185,-.015,.015,.50,.74,D,'w');b.pop()
    # body: slightly tapered box with rim, relief bands, bosses, flanges and two ears
    P=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)];b.sweep(P,[(-.08,zb-.02),(-.045,zb+.03),(0,zt-.10),(0,zt-.02),(.075,zt),(.075,zt+.06),(-.02,zt+.06),(-.02,zt-.05),(-Y,zt-.12)] if L else [(-.06,zb),(0,zt),(.07,zt),(.07,zt+.06),(-Y,zt)],D,True);b.box(-X+.08,X-.08,-Y+.08,Y-.08,zb-.02,zb,D,'nswet')
    if L:
        for r in range(4):
            hw,dd=(X,Y) if r%2==0 else (Y,X)
            with b.at(0,0,0,90*r):
                y=-dd;b.box(-.022,.022,y-.05,y+.05,zb+.04,zt-.02,D,'nbt') if L==2 else None
                for e in(-1,1):b.push(Matrix.Translation((e*hw,y,0))@Matrix.Rotation(e*math.pi/4,4,'Z'));b.box(-.02,.02,-.055,.03,zb+.04,zt-.02,D,'nbt');b.pop()
                if L==2:
                    ty=lambda z:y+.045*(1-(z-zb-.03)/(zt-.10-zb-.03)) if z<zt-.1 else y
                    for z in(zt-.13,zt-.36):b.box(-hw+.05,hw-.05,ty(z)-.012,ty(z)+.02,z-.008,z+.008,D,'n')
                    for i in range(5 if r%2==0 else 4):   # squared spirals between the bands
                        for e in(-1,1):
                            x=e*(.10+.145*i);z=zt-.245
                            if abs(x)>hw-.09:continue
                            S_=[(-.05,-.08),(-.05,.08),(.05,.08),(.05,-.05),(-.02,-.05),(-.02,.04),(.02,.04),(.02,-.015)]
                            for p0,p1 in zip(S_,S_[1:]):
                                xa,xb=sorted((x+e*p0[0],x+e*p1[0]));za,zc=sorted((z+p0[1],z+p1[1]));b.box(xa-.007,xb+.007,ty(z)-.018,ty(z)+.02,za-.007,zc+.007,D,'n')
                    n=int(hw*2/.10)
                    for i in range(n):
                        for k in range(3):
                            x=-hw+.09+(2*hw-.18)*i/(n-1);z=zb+.10+.085*k
                            if abs(x)<.32 and k<2 and r%2==0:continue
                            b.push(Matrix.Translation((x,ty(z)+.008,z))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.032,0),(.024,.03),(0,.042)],D,8);b.pop()
        for s in(-1,1):
            o=arch(-.17,.17,zt+.06,zt+.26,q(12,5));i_=arch(-.075,.075,zt+.10,zt+.25,q(10,4));b.push(Matrix.Translation((s*(X-.0),0,0))@Matrix.Rotation(math.pi/2,4,'Z'));b.xz(o,-.05,.05,D,[i_]);b.pop()
    else:
        for s in(-1,1):b.box(s*X-.05,s*X+.05,-.17,.17,zt+.06,zt+.42,D,'b')
    b.pop()
    if L==2:
        b.push(Matrix.Translation((0,-.98,.07))@Matrix.Rotation(-math.atan2(.36,.71),4,'X'));
        for i in range(7):say(b,W_(13,i),0,.62-.075*i,.05,'m_carve','kai',-.002)
        b.pop()
@asset('mon_fountain1919')
def f_f1919(b):
    """1919 級噴水塔 養源: pentagonal marble basin, urn bowls on the corners, column with a ring of jets"""
    M='m_gran';n=5;R0=2.12;P=[(R0*math.cos(2*math.pi*(i+.25)/n+math.pi*.0),R0*math.sin(2*math.pi*(i+.25)/n)) for i in range(n)];P=[(R0*math.cos(-math.pi/2-math.pi/5+2*math.pi*i/5),R0*math.sin(-math.pi/2-math.pi/5+2*math.pi*i/5)) for i in range(5)]
    b.sweep(P,[(.03,0),(.03,.12),(-.02,.15),(-.02,.42),(.03,.44),(.04,.50),(.03,.56),(-.27,.56),(-.28,.52),(-.24,.50),(-.24,.10)] if L else [(0,0),(0,.55),(-.26,.55),(-.26,.10)],M,True);b.fill([(x*.88,y*.88,.10) for x,y in P],'m_soil')
    for x,y in P:
        x,y=x*.945,y*.945
        if L:b.prism([(x+.26*math.cos(math.pi*(k+.5)/4),y+.26*math.sin(math.pi*(k+.5)/4)) for k in range(8)],0,.60,M);b.lathe([(.17,.60),(.12,.64),(.12,.69),(.20,.74),(.255,.82),(.265,.89),(.24,.94),(.205,.945),(.19,.92),(0,.88)] if L==2 else [(.14,.60),(.12,.68),(.26,.84),(.24,.94),(0,.92)],M,q(28,9),x,y)
        else:b.lathe([(.14,.55),(.26,.84),(0,.94)],M,5,x,y)
    bx(b,-.30,.30,-.30,.30,.10,.30,M,.012);bx(b,-.23,.23,-.23,.23,.30,.92,M,.01);bx(b,-.28,.28,-.28,.28,.92,1.02,M,.015);say(b,'養源',0,.76,.20,'m_carve','wei',-.232,True)
    with b.at(0,0,0,72):say(b,'CLASS 1919',0,.62,.075,'m_carve','tim',-.232)
    with b.at(0,0,0,180):say(b,'I SERVE',0,.62,.09,'m_carve','tim',-.232)
    b.lathe([(.235,1.02),(.24,1.07),(.20,1.11),(.185,1.14),(.178,1.6),(.150,2.92),(.165,2.95),(.150,2.98),(.150,3.05),(.19,3.08),(.215,3.10),(.215,3.22),(.18,3.24),(0,3.24)] if L else [(.22,1.02),(.185,1.12),(.15,2.95),(.21,3.08),(.21,3.23),(0,3.24)],M,q(36,12,6))
    if L==2:
        for i in range(16):a=2*math.pi*i/16;disc(b,(.205*math.cos(a),.205*math.sin(a),3.02),(math.cos(a),math.sin(a),.25),.012,.02,'m_carve',8)
@asset('mon_fountain1922')
def f_f1922(b):
    D='m_verdd' if 0 else 'm_ding';S='m_blackbase';frustum(b,.50,.44,0,.80,S,top=False);bx(b,-.47,.47,-.47,.47,.80,.86,S,.01);n=q(48,14,7)
    b.lathe([(.36,.86),(.36,.90),(.24,.94),(.20,.98),(.155,1.02),(.125,1.10),(.13,1.22),(.17,1.30),(.24,1.36),(.44,1.46),(.55,1.52),(.565,1.55),(.555,1.58),(.53,1.57),(.40,1.50),(.12,1.46)] if L else [(.30,.86),(.13,1.05),(.17,1.3),(.56,1.54),(.12,1.47)],D,n)
    b.lathe([(.12,1.46),(.13,1.50),(.10,1.55),(.13,1.62),(.145,1.74),(.12,1.86),(.09,1.94),(.11,2.00),(.17,2.06),(.27,2.14),(.31,2.20),(.31,2.24),(.28,2.25),(.20,2.20),(0,2.17)] if L else [(.12,1.47),(.13,1.75),(.09,1.95),(.31,2.2),(0,2.2)],D,n)
    if L==2:
        for i in range(24):a=2*math.pi*i/24;b.push(Matrix.Rotation(a,4,'Z'));pipe(b,[(.20,0,1.335),(.42,0,1.445),(.545,0,1.515)],.010,D,6);pipe(b,[(.13,0,2.02),(.24,0,2.115),(.30,0,2.19)],.008,D,6);b.pop()
        for i in range(8):a=2*math.pi*i/8;b.push(Matrix.Rotation(a,4,'Z'));pipe(b,[(.105,0,1.56),(.15,0,1.66),(.155,0,1.76),(.11,0,1.90)],.014,D,6);b.pop()
        b.lathe([(.30,1.545),(.0,1.545)],'m_water',24);b.lathe([(.52,1.545),(.13,1.545)],'m_water',32,smooth=False)
# ================================================================ name stones and class gifts
def stone(b,pl,y,m,rows,tm,h=.26,font='xing',seed=1,amp=.05,cell=.35,n=(140,1900,24000),z0=0,**k):
    """boulder with carved lettering; rows=[(text,x of the first glyph,z,dx,dz)]"""
    P,F=rock(b,pl,-y,y,m,seed,amp,cell,n=n,flatfront=.75,**k);it=[]
    for r in rows:
        t,x,z,dx,dz=r[:5];hh=r[5] if len(r)>5 else h;it+=[(c,x+dx*i,z+dz*i,hh,font) for i,c in enumerate(t) if c!=' ']
    if L:carve(b,(P,F),it if L==2 else [i for i in it if i[3]>.12],tm)
@asset('mon_qingfen')
def f_qf(b):stone(b,[(-.98,0),(1.0,0),(1.05,.7),(.95,1.6),(.70,2.25),(.2,2.42),(-.35,2.3),(-.85,1.75),(-1.02,.8)],.45,'m_rocktan',[('清芬挺秀',.34,1.92,0,-.40),('華夏增輝',-.22,1.78,0,-.40)],'m_redtext',.33,seed=11)
@asset('mon_changqing')
def f_cq(b):
    """class of 1949: fissured grey rock standing on a second one, seal-like letters two by two, black plate on the right"""
    rock(b,[(-1.45,0),(1.75,0),(1.82,.35),(1.35,.66),(.2,.72),(-.9,.60),(-1.5,.35)],-.62,.62,'m_rockgrey',22,.07,.35,n=(50,600,9000),h=.028)
    b.push(Matrix.Translation((-.15,-.05,.55)));stone(b,[(-1.25,.10),(-.6,.0),(1.15,.0),(1.38,.55),(1.42,1.38),(.95,1.30),(.55,1.42),(.10,1.22),(-.5,1.30),(-1.0,1.38),(-1.5,1.05),(-1.62,.5)],.42,'m_rockgrey',[('清華',-1.02,.98,.52,0),('常青',-1.02,.55,.52,0)],'m_redtext',.34,'wei',seed=21,amp=.055)
    if L:
        bx(b,.38,1.08,-.50,-.40,.52,.98,'m_blackgran',.004,'')
        for i in range(3):say(b,W_(8 if i<2 else 2,i),.73 if i<2 else .95,.87-.13*i,.072,'m_redtext','kai',-.503)
    b.pop()
@asset('mon_zijing')
def f_zj(b):stone(b,[(-.66,0),(.68,0),(.70,1.1),(.62,2.0),(.66,2.8),(.40,3.35),(.10,3.62),(-.12,3.5),(-.30,3.1),(-.62,2.5),(-.58,1.6),(-.72,.8)],.42,'m_rockwhite',[('紫荊雕塑苑',.08,2.80,0,-.40),(W_(3),-.24,1.95,0,-.13,.09)],'m_redtext',.30,seed=31,amp=.07)
@asset('mon_sanxia')
def f_sx(b):
    for i,(x,y,s,pl) in enumerate(((0,0,1,[(-1.0,0),(1.05,0),(1.0,.6),(.7,1.1),(.2,1.45),(-.3,1.3),(-.8,.8)]),(-1.75,.25,.9,[(-1.0,0),(1.0,0),(.8,.7),(.3,1.05),(-.5,.9)]),(1.65,.2,.95,[(-.9,0),(1.0,0),(.95,.5),(.4,.95),(-.3,1.15),(-.8,.6)]),(-.95,.65,1.1,[(-.7,0),(.7,0),(.5,1.0),(.0,1.35),(-.6,.8)]),(.95,.7,1,[(-.8,0),(.8,0),(.6,.9),(.1,1.2),(-.5,1.)]),(-2.75,.1,.6,[(-.8,0),(.8,0),(.4,.8),(-.4,.7)]),(2.7,.1,.6,[(-.8,0),(.8,0),(.5,.7),(-.3,.85)]))):
        b.push(Matrix.Translation((x,y,0)))
        if i==0:stone(b,pl,.5,'m_rocktan',[('三峽石',-.42,.72,.42,0)],'m_greentext',.36,seed=41,amp=.07,n=(80,900,16000))
        else:rock(b,[(u*s,v*s) for u,v in pl],-.42*s,.42*s,'m_rockwhite' if i%2 else 'm_rockgrey',42+i,.08,.3,n=(60,700,9000),h=.028)
        b.pop()
@asset('mon_renwen')
def f_rw(b):
    P=[(1.05*math.cos(math.pi*(i+.5)/4),1.05*math.sin(math.pi*(i+.5)/4)) for i in range(8)];b.sweep(P,[(0,0),(0,.34),(-.13,.34),(-.13,.27)],'m_conc',True);b.fill([(x*.88,y*.88,.27) for x,y in P],'m_pebble')
    b.push(Matrix.Translation((0,0,.25)));stone(b,[(-.55,0),(.52,0),(.60,.6),(.52,1.15),(.18,1.65),(-.02,1.85),(-.30,1.55),(-.58,1.0),(-.62,.5)],.32,'m_rocktan',[('人文日新',.20,1.38,0,-.29),(W_(10),-.16,1.12,0,-.075,.055)],'m_greentext',.25,seed=51,amp=.035);b.pop()
@asset('mon_1923')
def f_1923(b):
    M='m_stele';bx(b,-.78,.78,-.40,.40,0,.16,'m_granpink',.012);bx(b,-.66,.66,-.32,.32,.16,.46,'m_granpink',.012);bx(b,-.48,.48,-.12,.12,.46,2.40,M,.01)
    page(b,['八十二載培育英才','廿一世紀富强中华'],.17,2.22,.185,'m_greentext','xing',.30,-.123,1.12)
    if L==2:page(b,[W_(14)],.41,2.2,.055,'m_greentext','kai',y=-.123);page(b,[W_(16,5)],-.40,1.5,.055,'m_greentext','kai',y=-.123)
@asset('mon_hushu')
def f_hs(b):stone(b,[(-1.35,0),(1.40,0),(1.38,.3),(1.05,.72),(.55,.95),(.1,1.22),(-.15,1.30),(-.5,.98),(-1.05,.72),(-1.4,.32)],.42,'m_rockgrey',[('槲树寄深情',-.52,.74,.245,0),('1954-2004',-.34,.51,.085,0,.11),('电机系企九(59届)全体同学敬赠',-.52,.34,.075,0,.066)],'m_redtext',.21,seed=61,cell=.45)
@asset('mon_1948')
def f_1948(b):
    for i in range(6 if L else 1):
        for k in range(2 if L else 1):b.box(-.95+.32*i+.004 if L else -.95,-.95+.32*(i+1)-.004 if L else .97,-.42,.40,.075*k,.075*(k+1)-.008 if L else .15,'m_greyb','b')
    a=rad(12);b.push(Matrix.Translation((0,-.55,.15))@Matrix.Rotation(a,4,'X'));bx(b,-1.1,1.1,0,1.15,0,.14,'m_marblew',.012,'')
    b.push(Matrix.Translation((0,0,.1415))@Matrix.Rotation(-math.pi/2,4,'X'))
    if L==2:
        page(b,['國立清華','大學一九','四八級學']+[W_(4,i) for i in range(6)],.92,1.02,.155,'m_gildworn','wei',.225,-.001,1.35)
    b.pop();b.pop()
@asset('flagpole_hall')
def f_flagpole(b):
    """flagpole before the hall: battered granite foot 2.2 m, tapering white pole with a dark ball, 17 m (aud11.jpg, lawn_south_plaza.jpg)"""
    M='m_gran';b.box(-.95,.95,-.95,.95,-.6,.12,M,'b');b.sweep(sq(.62),[(.06,.12),(.06,.30),(0,.36),(-.27,1.86),(-.27,1.92),(-.22,1.96),(-.22,2.12),(-.28,2.18),(-.62,2.24)],M,True)
    b.lathe([(.085,2.2),(.080,8),(.062,12),(.045,16.6),(0,16.62)],'m_whitec',q(16,10,6));b.lathe([(0,16.6),(.09,16.66),(.125,16.75),(.09,16.84),(0,16.88)],'m_steelb',q(14,8,5));b.tube((.09,0,2.5),(.055,0,16.4),.006,'m_whitec',4) if L else None
@asset('mon_heritage')
def f_heritage(b):
    """stone of the protected early buildings in the SW corner of the lawn, 1.75 x 1.5 m with a pale plaque (lawn_south_plaza.jpg; the wording is the official title, it cannot be read in the photo)"""
    bx(b,-1.02,1.02,-.36,.36,-.1,.16,'m_steled',.012);bx(b,-.875,.875,-.22,.22,.16,1.50,'m_steled',.015);bx(b,-.50,.50,-.235,-.215,.66,1.24,'m_palegran',.004,'n')
    say(b,'全国重点文物保护单位',0,1.13,.070,'m_carve','kai',-.238);say(b,'清华大学早期建筑',0,.95,.098,'m_carve','kai',-.238);say(b,'中华人民共和国国务院',0,.80,.042,'m_carve','kai',-.238);say(b,'二〇〇一年六月二十五日公布',0,.73,.036,'m_carve','kai',-.238)
@asset('mon_friend')
def f_fr(b):stone(b,[(-1.15,0),(1.15,0),(1.22,.6),(1.12,1.25),(.75,1.58),(.0,1.55),(-.7,1.62),(-1.1,1.35),(-1.25,.7)],.42,'m_rockgrey',[('清華北大',-.62,1.02,.42,0),('友誼長在',-.62,.55,.42,0)],'m_redtext',.33,seed=71,amp=.035)
@asset('mon_shinian')
def f_sn(b):stone(b,[(-.75,0),(.75,0),(1.05,.4),(1.0,.85),(.6,1.2),(-.2,1.28),(-.85,1.15),(-1.12,.7),(-1.0,.3)],.5,'m_rockdark',[('十年树木',-.53,.98,.35,0),('百年树人',-.53,.66,.35,0),(W_(10),-.52,.42,.11,0,.085),(W_(8,3),-.1,.26,.11,0,.085)],'m_redtext',.28,seed=81,amp=.05)
@asset('mon_sanyuan')
def f_sy(b):
    M='m_redstone';P,F=rock(b,[(-.52,0),(.52,0),(.52,2.38),(.1,2.46),(-.3,2.38),(-.52,2.42)],-.17,.17,M,5,.02,.2,k=.02,n=(60,900,20000),h=.016,fine=.008,flatfront=.85)
    if L:
        for i in range(5):b.box(-.42+.19*i,-.42+.19*i+.10,-.205,-.15,2.0,2.18,M,'s')
        b.box(-.46,.46,-.215,-.15,2.19,2.22,M,'s');b.box(-.46,.46,-.21,-.15,1.94,1.98,M,'s');b.xz([(-.17,2.22),(.17,2.22),(0,2.34)],-.21,-.15,M);say(b,'三院遺址',.02,1.72,.20,'m_carve','xing',-.180,True,1.2)
    if L==2:page(b,['清華第一個中共支部誕生地'],-.24,1.55,.07,'m_carve','kai',y=-.180)
@asset('mon_yuanzhu')
def f_yz(b):
    """the seven basalt columns set as the Plough in 地質之角 (published text only)"""
    r=random.Random(4)
    for (x,y),h in zip(((-4.2,.9),(-2.6,.4),(-1.2,.2),(.2,-.4),(.5,-1.6),(2.4,-1.8),(2.6,-.2)),(1.6,2.0,2.3,2.6,2.2,2.9,2.5)):
        p=[(x+.30*r.uniform(.88,1.08)*math.cos(math.pi*i/3+.2),y+.30*r.uniform(.88,1.08)*math.sin(math.pi*i/3+.2)) for i in range(6)];t=[(px*.985+x*.015,py*.985+y*.015,h+r.uniform(-.07,.07)) for px,py in p]
        for i in range(6):j=(i+1)%6;b.face([(*p[i],0),(*p[j],0),t[j],t[i]],'m_rockdark')
        b.fill(t,'m_rockdark') if 0 else [b.face([(x,y,h),t[i],t[(i+1)%6]],'m_rockdark') for i in range(6)]
@asset('mon_lingbi')
def f_lb(b):
    """boulder of the 兩彈一星 lawn: only its published size is known"""
    stone(b,[(-1.75,0),(1.8,0),(1.7,.4),(1.2,.78),(.3,.84),(-.8,.76),(-1.6,.5)],.36,'m_rockgrey',[('兩彈一星',-.63,.44,.42,0)],'m_redtext',.33,seed=91)
@asset('mon_muxiao')
def f_mx(b):stone(b,[(-.55,0),(.58,0),(.60,.6),(.50,1.5),(.38,1.95),(.05,2.28),(-.18,2.30),(-.52,1.95),(-.50,1.1),(-.44,.5)],.30,'m_rockdark',[('母校留念',.08,1.42,0,-.18,.14),(W_(10),.27,1.55,0,-.075,.055),(W_(9,4),-.12,1.30,0,-.075,.055)],'m_redtext',.14,seed=101,amp=.05)
@asset('mon_boshihou')
def f_bs(b):
    def ex(P,d):d=smax(d,-(np.hypot(P[:,0]-.08,P[:,2]+.02)-.20-.03*np.sin(P[:,1]*9)),.05);return smax(d,.05-np.hypot(P[:,0]-.25,P[:,2]-1.02),.03)
    stone(b,[(-.72,0),(.62,0),(.66,.9),(.72,1.6),(.55,2.05),(.15,2.32),(-.35,2.30),(-.70,1.75),(-.86,1.35),(-.55,.85),(-.52,.45)],.34,'m_rockgrey',[(W_(8 if i<4 else 5,i),.48-.17*i,1.92-.02*i,0,-.115,.085) for i in range(5)]+[(W_(9,8),-.3,.62,.085,0,.06)],'m_redtext',.1,seed=111,amp=.06,extra=ex)
    b.push(Matrix.Translation((-.95,-.25,0)));rock(b,[(-.45,0),(.4,0),(.3,.28),(-.35,.32)],-.3,.3,'m_rockgrey',112,.05,.3,n=(30,240,3000),h=.03);b.pop()
@asset('mon_guanhetai')
def f_gh(b):stone(b,[(-.50,0),(.42,0),(.58,.8),(.60,1.6),(.52,2.3),(.10,2.45),(-.40,2.32),(-.62,1.6),(-.55,.7)],.28,'m_rockdark',[('觀荷臺',.02,1.95,0,-.52)],'m_greentext',.44,seed=121,amp=.05)
@asset('mon_shijilin')
def f_sj(b):
    """世紀林 / CENTENNIAL GARDEN 2011: pierced scholar's rock on a black granite block"""
    bx(b,-1.25,1.25,-.55,.55,0,.72,'m_blackgran',.012);say(b,'世紀林',0,.50,.24,'m_gold','xing',-.553);say(b,'CENTENNIAL GARDEN',0,.27,.095,'m_gold','tim',-.553);say(b,'2011',0,.13,.085,'m_gold','tim',-.553)
    H=[(-.62,1.55,.17),(-1.0,1.30,.10),(.95,1.68,.18),(-.25,1.85,.09),(-.85,1.05,.10),(.15,1.35,.08),(.55,1.25,.07),(1.35,1.45,.06),(-1.1,1.75,.07),(.25,1.95,.07)];N=Noise(7,.55,12);F_=Facet(8,.22);M_=Noise(9,.16,14)
    def ex(P,d):
        for x,z,r in H:d=smax(d,r-np.hypot(P[:,0]-x-.25*P[:,1],P[:,2]-z),.07)
        d=smax(d,.055-np.abs(M_(P)+.9)*.09-.02,.04);return d
    rock(b,[(-.85,.70),(.25,.70),(.55,1.02),(1.6,1.10),(2.15,1.42),(2.05,1.62),(1.75,1.62),(1.55,2.05),(1.05,1.95),(.55,1.72),(.35,2.05),(.15,2.18),(-.35,2.0),(-1.05,1.95),(-1.35,1.75),(-1.30,1.15)],-.36,.36,'m_rockwhite',131,.11,.24,n=(200,2600,48000),h=.022,fine=.02,extra=ex,k=.10)
# ================================================================ modern sculptures (seen in the mp001-mp098 photo set)
def pl_(b,x,y,r=0):plate(b,x,y,r)
def ring(b,c,R,r,ax,m,n2=64,k=10,a0=0,a1=360):
    """round bar ring; ax = its axis"""
    z=V(ax).normalized();u=z.orthogonal().normalized();v=z.cross(u);N=q(n2,max(12,n2//4),8);full=a1-a0>=360;pts=[V(c)+(u*math.cos(t)+v*math.sin(t))*R for t in np.linspace(rad(a0),rad(a1),N+1)[:N if full else N+1]];pipe(b,[tuple(p) for p in pts],r,m,q(k,5,3),full)
def smooth_(pts,n):
    """Catmull-Rom through pts"""
    P=np.array(pts,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.arange(n)/n:o.append(.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3))
    o.append(P[-1]);return np.array(o)
def pose(b,j,m,at=(0,0,0),rt=(),S=1.,hair='short',beard=0,n=(180,2300,30000),body=1.02,h=.0105,extra=None,seed=1,nz=.0012):
    M=Matrix.Translation(at)
    for ax,d in rt:M=M@Matrix.Rotation(rad(d),4,ax)
    b.push(M);r=figure(b,j,m,hair,beard,n,h,body,nz,seed,S,extra);b.pop();return r
@asset('mon_hua')
def f_hua(b):
    M='m_redstone'
    for i in range(q(9,5,1)):
        n=q(9,5,1);h0=1.35-1.12*i/n;b.box(-h0,h0,-h0,h0,.92*i/n,.92*(i+1)/n,M,'b') if L else frustum(b,1.35,.22,0,.92,M)
    if L==0:frustum(b,.16,1.12,.92,2.8,M);return
    T=q(7,7);dz=(2.80-.95)/T
    for t in range(T):
        n=t+1;z=.95+dz*t;w=.30;H=w*n/2
        for ix in range(n):
            for iy in range(n):
                if 0<ix<n-1 and 0<iy<n-1:continue
                x,y=(ix-(n-1)/2)*w,(iy-(n-1)/2)*w;a=w*.60;c=w*.24;p=[(-a,dz*.38),(-c,dz*.0),(c,dz*.0),(a,dz*.38),(a,dz*.86),(c*.9,dz*.62),(-c*.9,dz*.62),(-a,dz*.86)] if L==2 else [(-a,dz*.4),(-c,0),(c,0),(a,dz*.4),(a,dz*.85),(-a,dz*.85)]
                b.push(Matrix.Translation((x,y,z)));b.xz(p,-w*.30,w*.30,M);b.push(Matrix.Rotation(math.pi/2,4,'Z'));b.xz([(u,v+.002) for u,v in p],-w*.295,w*.295,M);b.pop();b.pop()
        b.box(-H*.72,H*.72,-H*.72,H*.72,z+dz*.55,z+dz*1.02,M,'')
@asset('mon_orbit')
def f_orbit(b):
    bx(b,-1.6,1.6,-1.2,1.2,0,.14,'m_blackgran',.01);bx(b,-1.35,1.35,-.95,.95,.14,.30,'m_blackgran',.01);S='m_chrome'
    b.push(Matrix.Translation((0,0,1.22))@Matrix.Rotation(rad(-18),4,'Y')@Matrix.Rotation(rad(72),4,'X')@Matrix.Rotation(rad(14),4,'Y'));n=q(72,28,10);b.lathe([(.24,-.02),(.40,-.10),(.75,-.09),(.93,0),(.75,.09),(.40,.10),(.24,.02)],S,n)
    b.lathe([(.24,.02),(.24,-.02)],S,n);b.pop();ring(b,(0,0,1.45),1.35,.022,(.28,.12,.95),S);ring(b,(.15,-.05,.95),.62,.020,(.5,-.6,.65),S,48)
    for c,r in(((.62,-.42,1.42),.13),((-.05,-.45,1.02),.09)):b.ball(*c,r,S,q(20,10,5)) if hasattr(b,'ball') else None
    pl_(b,1.9,-1.1)
@asset('mon_horizon')
def f_horizon(b):
    if L:
        bx(b,-1.15,1.15,-.75,.75,0,.70,'m_corten',.01);bx(b,-1.02,1.02,-.62,.62,.70,.80,'m_bronzed',.01)
    else:b.box(-1.15,1.15,-.75,.75,0,.8,'m_corten','b')
    n=q(12,4,1)
    for pts,tw,W in(([(-1.05,-.05,1.55),(-.45,.05,1.62),(.15,.1,1.85),(.75,0,2.15),(1.35,-.15,2.38)],((0,-.3,1),(.1,-.6,.8),(.2,-.9,.4),(-.3,-.8,.6),(-.4,-.5,.8)),(.06,.40,.62,.66,.10)),([(-1.0,-.35,.82),(-.75,-.1,1.15),(-.2,.05,1.40),(.35,.1,1.45),(.62,.2,1.55)],((-.6,-.7,.3),(-.5,-.8,.4),(-.1,-.7,.7),(.1,-.3,.9),(.2,-.1,1)),(.10,.55,.50,.42,.08)),([(-.55,-.1,1.62),(-.1,-.05,1.25),(.35,-.1,1.05),(.95,-.25,.82)],((.4,-.8,.3),(.5,-.8,.4),(.3,-.7,.7),(.1,-.4,.9)),(.08,.55,.60,.10))):
        P=smooth_(pts,n);N=smooth_(tw,n);t=np.linspace(0,len(W)-1,len(P));ribbon(b,P,N,np.interp(t,range(len(W)),W),.045,'m_bronzed')
    pl_(b,1.55,-1.0)
@asset('mon_wujin')
def f_wujin(b):
    r=random.Random(7);M='m_sandstone'
    def pile(z,h,w,d,a,m):
        n=q(m,max(2,m//4),1);t=h/n
        for i in range(n):
            g=.006 if L==2 else 0;b.push(Matrix.Translation((r.uniform(-.018,.018)*(L>0),r.uniform(-.015,.015)*(L>0),0))@Matrix.Rotation(rad(a+r.uniform(-1.6,1.6)*(L>0)),4,'Z'))
            if L==2:
                k=8;u=[-w/2+w*j/k for j in range(k+1)];wv=[.022*math.sin(j*.9+i*.12+z*3) for j in range(k+1)];p=[(x,z+t*i+v) for x,v in zip(u,wv)]+[(x,z+t*(i+1)-g+v) for x,v in zip(u[::-1],wv[::-1])];b.xz(p,-d/2,d/2,M)
            else:b.box(-w/2,w/2,-d/2,d/2,z+t*i,z+t*(i+1),M,'' if i==n-1 else 't')
            b.pop()
    def fold(z,h,w,d,a,x=0,y=0,flip=1):
        n=q(9,3,1);b.push(Matrix.Translation((x,y,z))@Matrix.Rotation(rad(a),4,'Z')@Matrix.Diagonal((flip,1,1,1)) if flip>0 else Matrix.Translation((x,y,z))@Matrix.Rotation(rad(a+180),4,'Z'));R=h/2
        for i in range(n):
            ro=R*(1-i/n);ri=R*(1-(i+1)/n)+(.004 if L==2 else 0);ri=max(ri,.012);k=q(14,5,3);o=[(-w/2+R+ro*math.cos(t),R+ro*math.sin(t)) for t in np.linspace(math.pi/2,3*math.pi/2,k+1)];ii=[(-w/2+R+ri*math.cos(t),R+ri*math.sin(t)) for t in np.linspace(3*math.pi/2,math.pi/2,k+1)];e=w/2+(.012*(i%3) if L==2 else 0)
            for q_ in range(k):b.xz([o[q_],o[q_+1],ii[k-q_-1],ii[k-q_]],-d/2,d/2,M,caps=(q_ in(0,k-1))) if 0 else b.xz([o[q_],o[q_+1],ii[k-q_-1],ii[k-q_]][::1],-d/2,d/2,M)
            b.box(-w/2+R,e,-d/2,d/2,R-ro,R-ri,M,'w');b.box(-w/2+R,e,-d/2,d/2,R+ri,R+ro,M,'w')
        b.pop()
    pile(0,.52,1.02,.86,2,9);fold(.52,.52,1.04,.84,-2);pile(1.04,.75,.92,.80,5,13);pile(1.79,.55,.86,.76,-3,10);pile(2.34,.38,.80,.72,7,6);pile(2.72,.62,.74,.70,-6,11);fold(3.34,.42,.74,.68,4);pile(3.76,.40,.68,.66,14,7);pile(4.16,.32,.58,.60,-8,5)
    fold(0,.62,1.35,.75,12,-2.2,-.4);pl_(b,-1.15,-1.0)
@asset('mon_water')
def f_water(b):
    M='m_blackgran'
    def f(P):
        x,y,z=P.T;r=np.hypot(x,(z-1.18)*.74);rp=.028*np.cos(r*19)*np.clip(1.25-r,0,1);d=np.maximum(np.maximum(np.abs(x)-.45-.02*np.cos((z-1.1)*1.6),np.abs(z-1.10)-1.10-.04*(x/.45)**2*np.sign(z-1.1)),np.abs(y)-.10-rp*(.6));d=smax(d,.0-(r-.115)*1.,.02);cut=np.maximum(np.abs(z-1.18)-.018-.05*np.clip(np.abs(x)-.34,0,1),.22-np.abs(x));return smax(d,-cut,.008)
    solid(b,f,(-.55,-.2,-.05),(.55,.2,2.3),M,(120,1800,30000),.011,floor=0.)
    def w(P):x,y,z=P.T;return smax(rbox(P,(0,0,0),(1.,.42,.4),.02),np.abs(z-.24-.09*np.cos(x*3.4+.4))-.065-.010*np.cos(np.hypot(x-.1,y)*30),.01)
    b.push(Matrix.Translation((-.3,-1.2,0))@Matrix.Rotation(rad(12),4,'Z'));solid(b,w,(-1.1,-.5,0),(1.1,.5,.5),M,(80,900,12000),.016);bx(b,-.7,-.3,-.3,.3,0,.12,M,.004);bx(b,.35,.75,-.3,.3,0,.12,M,.004);b.pop()
    if L:
        r=random.Random(3)
        for i in range(8):
            for k in range(5):bx(b,-1.9+.44*i+.006,-1.9+.44*(i+1)-.006,-2.0+.5*k+.006,-2.0+.5*(k+1)-.006,-.05,0.0-.002*r.randint(0,3),r.choice(['m_granpink','m_brownpink','m_granp']),.006)
@asset('mon_xieshou')
def f_xs(b):
    """two bronze hands reaching for each other over a rock on a pink stone block; how the upper arm is held is inferred"""
    bx(b,-.95,.95,-.5,.62,0,.72,'m_granpink',.012);bx(b,-1.0,1.0,-.55,.67,.72,.80,'m_granpink',.01);N=Noise(2,.05,10);B_='m_bronzed'
    def f(P):
        d=slabxz(P,[(-.30,.78),(.30,.78),(.26,.88),(.05,.95),(-.22,.90)],-.24,.2,.06)+.012*N(P);d=smin(d,limb(P,(.0,-.02,.86),(-.02,-.02,1.02),(0,1),(.085,.06)),.05);d=smin(d,hand(P,(-.02,-.02,1.0),(.02,-.05,1.36),1.9,-.5,(0,-1,0)),.02)
        a=un([limb(P,(.12,.02,2.05),(.0,.0,1.84),(0,1),(.085,.062)),chain(P,[(.12,.02,2.05),(.30,.08,2.18),(.48,.16,2.0),(.50,.20,1.4),(.46,.20,.78)],[.085,.09,.10,.10,.14],.04)],.03);a=smin(a,hand(P,(.0,.0,1.86),(-.02,-.05,1.46),1.9,.5,(0,-1,0)),.02);return np.minimum(d,a)+.004*N(P)
    solid(b,f,(-.45,-.4,.78),(.75,.7,2.4),B_,(150,2200,32000),.010)
    b.push(Matrix.Translation((0,-.95,0))@Matrix.Rotation(rad(-32),4,'X'));bx(b,-.55,.55,-.03,.05,-.02,.85,'m_whitec',.004,'');say(b,'攜 手',0,.72,.10,'m_ink','kai',-.033)
    for i,s in enumerate(['攜手由兩組雕塑大愛永生和對話構成','1988年秋入學 1993年夏畢業','2013年春聚會','相遇清華攜手連心','跨界對話友愛永生','清華88級同學會敬立']):say(b,s,0,.57-.085*i,.045,'m_ink','kai',-.033) if L==2 else None
    b.pop()
def gear(R,r,n,hub=0):
    p=[]
    for i in range(n):
        for d,rr in((-.30,r),(-.22,R),(.22,R),(.30,r)):a=2*math.pi*(i+d)/n;p.append((rr*math.cos(a),rr*math.sin(a)))
    return p
def circ(R,n,x=0,z=0):return [(x+R*math.cos(2*math.pi*i/n),z+R*math.sin(2*math.pi*i/n)) for i in range(n)]
@asset('mon_moonlight')
def f_moon(b):
    G='m_bronzegold';bx(b,-.95,.95,-.6,.6,0,.18,'m_granp',.012);bx(b,-.45,.45,-.3,.3,.18,.62,G,.02);z=1.55;sh=lambda p:[(x,y+z) for x,y in p];T=q(44,22,10)
    b.xz(sh(gear(1.0,.90,T)) if L else sh(circ(.95,12)),-.07,.07,G,[sh(circ(.66,q(48,16,8)))]);b.xz(sh(circ(.72,q(48,16,8))),-.03,.03,'m_bronzeb',[sh(gear(.50,.36,q(16,8,5)))] if L else []);b.xz(sh(circ(.34,q(32,12,6))),-.12,.12,G)
    if L:
        for R,y in((.22,.16),(.13,.21),(.06,.27)):b.xz(sh(circ(R,24)),-y,y,G)
        for i in range(8):a=math.pi*i/4+.2;ribbon(b,[(.32*math.cos(a),0,z+.32*math.sin(a)),(.70*math.cos(a),0,z+.70*math.sin(a))],[(0,1,0)]*2,.05,.10,G)
    b.xz([(-.13,z+.85),(.13,z+.85),(.055,4.15),(-.055,4.15)],-.07,.07,G)
    if L:
        for i in range(14):h=2.55+.115*i;b.box(-.12,.12,-.085,.085,h,h+.035,'m_bronzed','')
    b.push(Matrix.Translation((0,0,4.12))@Matrix.Rotation(rad(-14),4,'Y'));b.xz([(-.05,0),(.05,0),(.16,.12),(.17,.62),(.05,.72),(-.17,.68),(-.16,.12)],-.06,.06,'m_bronzed');b.pop()
    for s in(-1,1):
        for R,t in((1.28,.05),(1.55,.04))[:q(2,2,1)]:
            A=np.linspace(rad(-50),rad(38),q(18,8,4));ribbon(b,[(s*(R*math.cos(a)*.92),0,z+R*math.sin(a)) for a in A],[(math.cos(a)*s,0,math.sin(a)) for a in A],.10,t,G)
        if L:
            for k in range(4):a=rad(-35+20*k);pipe(b,[(s*.95*math.cos(a),0,z+.95*math.sin(a)),(s*1.45*math.cos(a),0,z+1.55*math.sin(a))],.018,G,5)
@asset('mon_yizhi')
def f_yz2(b):
    """異質同構: bronze box frame on one corner, a stretched man joining two far corners"""
    B_='m_steeld';e=2.30;z=V((1,1,1)).normalized();R=(z.rotation_difference(V((0,0,1)))).to_matrix();P=lambda x,y,z_:(R@V((x*e,y*e,z_*e)))+V((0,0,.02));t=.13
    C=[(x,y,z_) for x in(0,1) for y in(0,1) for z_ in(0,1)]
    for a in C:
        for i in range(3):
            if a[i]==0:
                c=list(a);c[i]=1;p0,p1=P(*a),P(*c);d=(p1-p0).normalized();n=[R@V([1 if k==j else 0 for k in range(3)]) for j in range(3) if j!=i];obox(b,(p0+p1)/2,d*((p1-p0).length/2+t*.5),n[0]*t*.5,n[1]*t*.5,B_)
    j=J(hd=(0,.0,1.66),wl=(.34,-.02,1.95),wr=(-.34,-.02,1.95),el=(.30,.0,1.62),er=(-.30,.0,1.62),fl=(.36,-.03,2.07),fr=(-.36,-.03,2.07),kl=(.24,-.02,.52),kr=(-.24,-.02,.52),al=(.40,.02,.10),ar=(-.40,.02,.10),tl=(.44,-.08,.0),tr=(-.44,-.08,.0));pose(b,j,'m_bronzed',(-.62,.0,1.15),(('Y',38),),1.18,'none',n=(120,2400,34000))
@asset('mon_wanwu')
def f_wanwu(b):
    S='m_steeld';bx(b,-1.35,1.35,-1.1,1.1,0,.28,'m_granpink',.012);z=1.72;R=1.18
    def arc(f,g,a0,a1,w,t):A=np.linspace(rad(a0),rad(a1),q(40,14,6));ribbon(b,[f(a) for a in A],[g(a) for a in A],w,t,S)
    arc(lambda a:(R*math.cos(a),0,z+R*math.sin(a)),lambda a:(math.cos(a),0,math.sin(a)),-90,180,.36,.12);arc(lambda a:(R*math.cos(a),R*math.sin(a),z),lambda a:(math.cos(a),math.sin(a),0),90,360,.36,.10);arc(lambda a:(0,R*math.cos(a),z+R*math.sin(a)),lambda a:(0,math.cos(a),math.sin(a)),-90,0,.34,.10);bx(b,-.35,.35,-.3,.3,.28,z-R+.05,S,.01);pl_(b,1.75,-1.0)
@asset('mon_memory')
def f_mem(b):
    G='m_stele';K='m_blackgran';bx(b,-2.7,2.7,-.75,.75,0,.12,K,.01);bx(b,-1.55,-.62,-.32,.32,.12,2.75,K,.008);bx(b,-1.15,-.60,-.42,.36,.12,2.72,G,.02) if L else None
    n=q(20,8,3);top=[(-1.55,.95)]+[(-1.95+.40*math.cos(t),.78+.20*math.sin(t)) for t in np.linspace(.3,math.pi-.2,n)]+[(-2.5,.65),(-2.5,.12),(-1.55,.12)];b.xz(top,-.26,.26,K)
    a=[(.0+1.55*math.cos(t),.12+1.45*math.sin(t)) for t in np.linspace(math.pi*.60,.42,n+4)];i_=[(.0+1.12*math.cos(t),.12+1.02*math.sin(t)) for t in np.linspace(.12,math.pi*.56,n+4)]
    P=a+[(2.5,.70),(2.5,.12)]+i_;b.xz(P[::-1],-.24,.24,G)
    if L:
        N=Noise(3,.06,10)
        def f(P):   # shell fan and the scroll of the capital
            x,y,z=P.T;u,v=x-.02,z-.35;r=np.hypot(u,v);t=np.arctan2(v,u);d=np.maximum(r-.62-.03*np.abs(np.sin(t*6)),np.abs(y+.22)-.10-.06*np.abs(np.sin(t*6))*np.clip(r*2,0,1));d=smax(d,-.12-u*1.0-.0,.03);s=un([torus(P,(-.38,-.30,1.30),.13,.05),chain(P,[(-.52,-.30,1.36),(-.55,-.30,.95),(-.30,-.30,.62),(-.02,-.30,.45)],[.055,.07,.08,.09],.03),torus(P,(-.42,-.28,.62),.10,.045)],.03);return smin(d,s,.03)+.004*N(P)
        solid(b,f,(-.8,-.5,.12),(.8,0,1.6),G,(0,1500,26000),.012,floor=.12)
    pl_(b,-.2,-1.0)
@asset('mon_star')
def f_star(b):
    """星光旅行者: white sail of slats with holes on a long plinth"""
    M='m_white';bx(b,-2.9,2.9,-.5,.5,0,.16,'m_granp',.012);pl=[(-2.62,.14),(2.70,.14),(2.62,.30),(1.3,1.0),(.2,1.72),(-.35,2.35),(-.72,3.05),(-.92,2.98),(-.98,2.45),(-1.35,2.05),(-1.75,1.45),(-2.0,.78),(-2.45,.45)];H=[(-1.55,.62,.13),(-1.05,1.36,.11),(-1.02,.95,.08),(-.42,1.55,.11),(-.38,1.12,.13),(.28,.55,.09),(-1.0,.30,.09)]
    def f(P):
        x,y,z=P.T;ph=(x+.62*z*0);lo=np.clip((1.05-x)/1.2,0,1);wv=np.sin(((z-.0)+x*.95)*8.6)*lo;d=slabxz(P,pl,-.17,.17,.04)-.085*wv*np.clip(1.4-np.abs(x+.6)/1.8,0,1);d=d-0*ph
        for hx,hz,r in H:d=smax(d,r-np.hypot(x-hx,z-hz),.10)
        for sx in(-2.1,-1.55,-1.0,-.45,.15,.85):d=np.maximum(d,.010-np.abs(x-sx))
        return d
    solid(b,f,(-2.75,-.4,.1),(2.8,.4,3.2),M,(180,2600,50000),.017,floor=.15);pl_(b,2.2,-1.1)
@asset('mon_ningju')
def f_nj(b):
    M='m_white';b.box(-1.35,1.35,-1.5,1.6,0,.05,'m_granp','b')
    def f(P):
        x,y,z=P.T;w=np.clip((y+.95)/.35,0,1);rd=np.cos((y)*2*math.pi/.235);u=.03*np.sin(z*7.5+y*4)+.02*np.sin(z*13+y*9);top=1.95+.22*np.clip(y,-1,1.2);dx=np.abs(x)-1.02-w*(.085*np.abs(rd)+u)+.03*(1-w);dz=z-top-w*(.08*np.abs(rd)+.02*np.sin(x*8+y*5));dy=np.abs(y)-1.28-.05*np.sin(x*24)*np.sin(z*6)*(y>0)
        d=smax(smax(dx,dz,.10),dy,.04);k=np.clip((-.85-y)/.43,0,1);q_=np.maximum(np.maximum(np.abs(x)-.10-.17*k,np.abs(z-1.15)-.10-.17*k),y+.85);return smax(d,-q_,.01)
    solid(b,f,(-1.25,-1.45,.0),(1.25,1.45,2.4),M,(160,2600,52000),.02,floor=0.);pl_(b,1.8,-1.4)
@asset('mon_dongliang')
def f_dl(b):
    S='m_steelb'
    for i,(x,y) in enumerate(((-4.5,-1.5),(-2.2,.8),(-.2,-.6),(1.9,1.2),(2.6,2.6),(4.6,.2),(5.6,1.8),(-3.6,3.0),(.6,3.4),(3.4,-1.8))):
        h=3.9+.12*(i%3);b.lathe([(.19,0),(.175,h),(0,h+.02)],S,q(28,9,5),x,y)
        for k in range(q(8,6,3)):
            n=q(8,6,3);a=2*math.pi*k/n+i;c,s=math.cos(a),math.sin(a);P=smooth_([(x+c*.08,y+s*.08,h-.25),(x+c*.22,y+s*.22,h+.18),(x+c*.55,y+s*.55,h+.22),(x+c*.68,y+s*.68,h+.52),(x+c*.52,y+s*.52,h+.74)],q(5,1,1));pipe(b,[tuple(p) for p in P],.055,S,q(9,4,3))
            if L==2:P=smooth_([(x+c*.55,y+s*.55,h+.22),(x+c*.42-s*.12,y+s*.42+c*.12,h+.48),(x+c*.30-s*.05,y+s*.30+c*.05,h+.72)],5);pipe(b,[tuple(p) for p in P],.045,S,8)
def capb(b,c,m,s=1.,tilt=0):
    """mortar board"""
    if L==0:return
    b.push(Matrix.Translation(c)@Matrix.Rotation(rad(tilt),4,'Y')@Matrix.Rotation(rad(tilt*.6),4,'X'));b.box(-.13*s,.13*s,-.13*s,.13*s,.05*s,.065*s,m,'');b.lathe([(.085*s,-.03*s),(.088*s,.05*s)],m,q(20,8));pipe(b,[(0,0,.07*s),(.10*s,-.10*s,.072*s),(.135*s,-.135*s,-.05*s)],.006*s,m,4) if L==2 else None;b.pop()
@asset('mon_graduation')
def f_grad(b):
    M='m_bronze';bx(b,-1.45,1.45,-.75,.75,0,.32,'m_corten',.01)
    for i,(x,y,r,up,hr) in enumerate(((-.95,-.1,-20,'l','long'),(-.42,.18,-8,'r','short'),(.08,-.22,6,'b','short'),(.55,.2,10,'l','long'),(1.0,-.08,28,'r','long'))):
        k=dict(kl=(.10,-.06,.50),al=(.11,.05,.09)) if i%2 else dict(ar=(-.12,.28,.30),tr=(-.13,.36,.18),kr=(-.10,.02,.48))
        if up in'lb':k.update(el=(.30,-.06,1.62),wl=(.36,-.10,1.90),fl=(.40,-.12,2.03))
        if up in'rb':k.update(er=(-.30,-.06,1.62),wr=(-.36,-.10,1.90),fr=(-.40,-.12,2.03))
        j=J(hd=(0,-.01,1.64),pit=-10,**k);b.push(Matrix.Translation((x,y,.32))@Matrix.Rotation(rad(r),4,'Z'));gown(b,j,M,hr,n=(90,1050,19000),h=.0125,S=1.12,hem=.42,w=.95,seed=i+3,sl=(.075,.085,.11))
        if i in(0,1,4):w=j.fl if up=='l' else j.fr;capb(b,tuple(w*1.12+A_(0,0,.05)),M,1.12,15*(i-2))
        else:capb(b,tuple(j.hd*1.12+A_(0,0,.13)),M,1.12,8)
        b.pop()
    pl_(b,-2.0,-.9)
@asset('mon_fenjin')
def f_fj(b):
    M='m_bronze';bx(b,-.75,.75,-.5,.5,0,.78,'m_dgreen' if 0 else 'm_verdd',.012);b.lathe([(.36,.78),(.36,.86),(0,.86)],M,q(36,14,6))
    j=J(hd=(.03,-.02,1.64),el=(.36,.02,1.62),wl=(.44,-.05,1.90),fl=(.47,-.08,2.03),er=(-.42,.0,1.30),wr=(-.66,-.05,1.20),fr=(-.78,-.07,1.16),kl=(.06,-.02,.50),al=(.0,.04,.09),tl=(.05,-.12,.02),kr=(-.44,-.10,.98),ar=(-.70,-.10,1.32),tr=(-.80,-.10,1.42),yaw=20)
    pose(b,j,M,(-.12,0,.86),(('Y',42),),1.18,n=(180,2600,40000),body=1.08,nz=.004);R=Matrix.Rotation(rad(42),4,'Y');p=R@V((-1.02,-.12,1.82));b.push(Matrix.Translation((p.x-.12,p.y,p.z+.86-.18)));b.lathe([(.13*math.sin(t),-.13*math.cos(t)) for t in np.linspace(.001,math.pi-.001,q(18,9,4))],M,q(24,10,5));b.pop();pl_(b,1.3,-.8)
@asset('mon_xingjian')
def f_xj(b):
    bx(b,-1.1,1.1,-1.1,1.1,0,.20,'m_granp',.012);b.lathe([(.56,.20),(.56,3.0),(0,3.0)] if L<2 else [(.56,.20)]+[(.56+(-.012 if i%2 else 0),.20+.70*((i+1)//2)-(.006 if i%2 else -.006)) for i in range(1,8)]+[(.56,2.99),(.55,3.0),(0,3.0)],'m_palegran',q(56,18,7))
    j=J(hd=(0,-.10,1.66),nk=(0,-.04,1.49),pit=-12,el=(.30,.16,1.24),wl=(.27,.02,1.02),fl=(.26,-.06,.94),er=(-.30,-.20,1.28),wr=(-.24,-.42,1.42),fr=(-.22,-.50,1.50),kr=(-.10,-.36,.78),ar=(-.11,-.10,.42),tr=(-.12,-.16,.26),kl=(.09,.10,.50),al=(.07,.32,.13),tl=(.07,.24,.0));pose(b,j,'m_bronzeb',(-.0,-.25,3.0),(('X',0),),1.12,n=(150,2600,40000),body=1.06)
@asset('mon_wheel')
def f_wheel(b):
    n=q(48,16,6);b.xz([(2.15*math.cos(t),1.18*math.sin(t)) for t in np.linspace(0,math.pi,n)],-.42,.42,'m_corten')
    b.push(Matrix.Translation((0,0,2.72))@Matrix.Rotation(rad(82),4,'X')@Matrix.Rotation(rad(20),4,'Y'));A=np.linspace(-math.pi,math.pi,q(29,11,6))
    b.lathe([(1.02+.54*math.cos(a),.54*math.sin(a)) for a in A],'m_chrome',q(96,30,10));b.pop();pl_(b,1.9,-1.3)
@asset('mon_lotus')
def f_lotus(b):
    M='m_steelb';b.lathe([(1.9,0),(1.9,.30),(1.78,.34),(0,.30)],'m_palegran',q(64,24,10));Fc=Facet(4,.14);N=Noise(6,.07,14);r=random.Random(9);R=rot('X',58)@rot('Y',14)
    B_=[(.0,0),(.42,.0),(-.42,.05),(.2,.40),(-.22,.40),(.22,-.40),(-.2,-.38),(.70,.35),(.72,-.25),(-.72,.30),(-.70,-.32),(.02,.76),(.03,-.76),(.45,.70),(-.45,.68),(.48,-.66),(-.42,-.70)];c=A_(.15,0,1.35)
    def f(P):
        p=(P-c)@R;x,y,z=p.T;rr=np.hypot(x,y);R0=np.interp(z,(-1.05,-.7,-.2,.25,.38),(.16,.55,.92,1.04,.96)).astype(np.float32);d=smax(rr-R0,np.maximum(z-.34-.05*np.sin(np.arctan2(y,x)*5),-1.05-z),.10);d=smax(d,-(np.hypot(np.hypot(x,y-.0),(z-.95))-.72),.05)
        d=smin(d,chain(P,[tuple(c+R@A_(0,0,-.95)),(-1.0,.72,1.0),(-1.75,0,1.0)][:2]+[(-1.75,.35,1.70),(-2.6,.1,1.95),(-3.4,.1,1.9)],[.20,.17,.15,.15,.17],.05),.08);d=smin(d,torus(P,(-1.62,0,.95),.22,.11,1),.08);return d+.045*Fc(P)+.016*N(P)
    solid(b,f,(-3.7,-1.3,.25),(1.6,1.3,2.9),M,(230,3000,56000),.028,floor=.31)
    for x,y in B_[:q(17,17,0)]:
        rr=math.hypot(x,y);p=c+R@A_(x,y,.40-.22*(1-min(rr,1)));b.push(Matrix.Translation([float(v) for v in p]));k=q(14,6);b.lathe([(.16*math.sin(t),-.16*math.cos(t)) for t in np.linspace(.001,math.pi-.001,k)],'m_chrome',q(20,8));b.pop()
@asset('mon_energy')
def f_energy(b):
    M='m_corten'
    def bm(P,N,w=.42,t=.42):ribbon(b,P,N,w,t,M)
    Y=(0,1,0)
    for p in([(-1.7,-1.2,0),(-1.55,-1.0,5.0),(.9,-1.2,5.6),(1.55,-1.6,.3)],[(1.55,-1.6,.0),(2.75,-.3,5.2),(2.95,.3,5.25),(2.6,1.7,.0)],[(-1.5,1.6,0),(-.9,1.4,3.9),(.2,1.7,.0)]):
        for a,c in zip(p,p[1:]):
            d=(V(c)-V(a)).normalized();n=d.cross(V(Y));n=n.normalized() if n.length>.05 else V((1,0,0));obox(b,(V(a)+V(c))/2,d*((V(c)-V(a)).length/2+.12),n*.21,d.cross(n)*.21,M)
    A=np.linspace(rad(10),rad(215),q(28,10,5));bm([(-2.9+1.75*math.cos(a),-.6,1.95+1.95*math.sin(a)) for a in A],[(math.cos(a),0,math.sin(a)) for a in A],.34,.30)
    for i,(x,y,z,R,ax,ay) in enumerate(((-.2,-.5,3.6,.75,10,20),(.7,.0,3.4,.65,60,-10),(1.5,.2,3.9,.6,100,30),(.4,.6,3.2,.55,30,70),(2.2,.1,3.7,.5,80,0),(-.8,.3,3.3,.5,-30,40))[:q(6,6,2)]):
        b.push(Matrix.Translation((x,y,z))@Matrix.Rotation(rad(ax),4,'X')@Matrix.Rotation(rad(ay),4,'Y'));A=np.linspace(0,2*math.pi,q(28,10,5)+1)[:-1];ribbon(b,[(R*math.cos(a),R*math.sin(a),0) for a in A],[(math.cos(a),math.sin(a),0) for a in A],.28,.14,M,True);b.pop()
@asset('mon_bamboo')
def f_bam(b):
    M='m_bamboo';bx(b,-2.1,2.1,-1.7,1.7,0,.30,'m_granp',.012);r=random.Random(5);n=q(17,13,6);ap=V((.0,0,3.05))
    for i in range(n):
        a=2*math.pi*i/n+r.uniform(-.1,.1);R=r.uniform(1.0,1.75);e=V((R*math.cos(a)*1.05,R*math.sin(a)*.85,.30));s=ap+V((.30*math.cos(a),.24*math.sin(a),-.10+r.uniform(-.25,.05)));d=(e-s).normalized();side=d.cross(V((math.cos(a),math.sin(a),.3))).normalized();out=side.cross(d).normalized();w=.17
        for sg in(-1,1):   # folded blade: two flat faces meeting on a ridge
            k0,k1=s+out*.05,e;p=[k0,k1,s+side*sg*w-out*.03];f=[p[0],p[1],p[2]] if sg>0 else [p[0],p[2],p[1]];b.face(f,M);b.face([v-out*.012 for v in f][::-1],M)
        b.face([ap,s+side*w-out*.03,s+out*.05],M);b.face([ap,s+out*.05,s-side*w-out*.03],M)
        b.face([ap-V((0,0,.02)),s+out*.05-V((0,0,.02)),s+side*w-out*.05],M);b.face([ap-V((0,0,.02)),s-side*w-out*.05,s+out*.05-V((0,0,.02))],M)
    pl_(b,1.6,-2.2)
@asset('mon_houyi')
def f_hy(b):
    M='m_verd';rock(b,[(-.95,0),(1.05,0),(.95,.45),(.55,1.0),(.30,1.28),(-.15,1.25),(-.45,.9),(-.85,.35)],-.55,.55,M,14,.07,.3,n=(110,1200,16000),h=.026)
    j=J(hd=(.02,-.02,1.62),pit=-26,yaw=-20,el=(.30,-.10,1.66),wl=(.42,-.22,1.95),fl=(.47,-.27,2.07),er=(-.42,.06,1.42),wr=(-.20,-.06,1.40),fr=(-.12,-.10,1.40),kl=(.30,-.16,.62),al=(.34,.04,.22),tl=(.40,-.10,.14),kr=(-.28,.02,.46),ar=(-.62,.10,.10),tr=(-.70,.0,.02));pose(b,j,M,(.02,0,.98),(('Z',12),),1.55,'none',n=(150,2600,42000),body=1.12,nz=.003)
    A=np.linspace(-1,1,q(26,10,6));pipe(b,[(.80+.10*a+.55*(1-a*a)*.55,-.42,2.62+2.35*a) for a in A],.035,M,q(8,4,3));c=(.80+.30,-.42,2.62);pipe(b,[(.70,-.42,.27),(.90,-.42,4.97)],.007,M,3) if L else None;pl_(b,1.5,-1.0)
def horse(P,neck=0,head_=0,leg=0):
    """standing horse looking along +x, 1.6 m at the withers; neck<0 lowers the head"""
    Q=P*A_(1,1,1);y=np.abs(P[:,1]);M_=np.stack([P[:,0],y,P[:,2]],1)
    d=un([limb(P,(-.58,0,1.27),(.42,0,1.24),(0,.35,.7,1),(.285,.27,.30,.27),flat=(A_(0,1,0),1.06)),ell(P,(-.68,0,1.33),(.30,.27,.27)),ell(P,(.52,0,1.22),(.27,.23,.32)),ell(P,(.30,0,1.50),(.30,.10,.10))],.10)
    n0,n1,n2=(.60,0,1.36),(.98,0,1.66+neck*.55),(1.24,0,1.86+neck);d=smin(d,chain(P,[n0,n1,n2],[.28,.20,.14],.05,flat=(A_(0,1,0),1.45)),.12)
    h=A_(*n2);m=h+A_(.44+head_*.15,0,-.42-head_*.1);d=smin(d,un([limb(P,h,m,(0,.45,1),(.125,.090,.066),flat=(A_(0,1,0),1.25)),ell(P,h+A_(.10,0,-.16),(.12,.085,.13))],.04),.05);d=smax(d,-(np.hypot(np.hypot(P[:,0]-(m[0]-.02),y-.052),P[:,2]-(m[2]+.02))-.018),.01)
    for s in(-1,1):d=smin(d,limb(P,h+A_(-.03,s*.06,.08),h+A_(-.02,s*.08,.21),(0,.5,1),(.030,.032,.008)),.015)
    for s,sh in((-1,leg),(1,-leg)):
        a=A_(.52+0,s*.15,1.05);k=A_(.56+sh*.25,s*.145,.62);f=A_(.54+sh*.35,s*.145,.17);o=A_(.60+sh*.35,s*.145,.05);d=smin(d,un([limb(P,a,k,(0,.5,1),(.135,.085,.062)),limb(P,k,f,(0,.15,.5,1),(.060,.046,.036,.045)),limb(P,f,o,(0,1),(.042,.052)),limb(P,o,o+A_(.01,0,-.05),(0,1),(.055,.068))],.03),.06)
        a=A_(-.72,s*.15,1.15);k=A_(-.56-sh*.1,s*.17,.90);hk=A_(-.86-sh*.2,s*.15,.60);f=A_(-.80-sh*.3,s*.145,.17);o=A_(-.74-sh*.3,s*.145,.05);d=smin(d,un([limb(P,a,k,(0,1),(.22,.15)),limb(P,k,hk,(0,.6,1),(.14,.075,.058)),limb(P,hk,f,(0,.15,.5,1),(.058,.044,.038,.044)),limb(P,f,o,(0,1),(.042,.052)),limb(P,o,o+A_(.01,0,-.05),(0,1),(.055,.068))],.035),.06)
    return d
@asset('mon_rider')
def f_rider(b):
    M='m_bronzed';bx(b,-1.75,1.75,-.75,.75,0,.20,'m_corten',.01);F_=Facet(5,.13);N=Noise(3,.10,12)
    def f(P):
        d=horse(P,.0,-.6);d=smin(d,chain(P,[(-.92,0,1.40),(-1.25,0,1.50),(-1.62,0,1.42)],[.085,.075,.03],.03),.05)
        for i in range(7):t=i/6;c=A_(.70+.52*t,0,1.62+.36*t);d=smin(d,limb(P,c,c+A_(-.16,0,.13),(0,1),(.05,.02),flat=(A_(0,1,0),2.)),.02)
        return d+.020*F_(P)+.007*N(P)
    b.push(Matrix.Translation((-.05,0,.20)));solid(b,f,(-1.75,-.45,0),(1.85,.45,2.3),M,(190,2700,42000),.018,S=1.05,floor=0.)
    j=J(hd=(0,.02,1.66),pit=-30,sl=(.16,.0,1.45),sr=(-.16,.0,1.45),el=(.17,-.02,1.80),wl=(.10,.0,2.12),fl=(.06,.0,2.30),er=(-.36,.05,1.52),wr=(-.62,.05,1.70),fr=(-.76,.05,1.74),kl=(.33,-.20,.62),al=(.34,.0,.22),tl=(.36,-.12,.12),kr=(-.33,-.20,.62),ar=(-.34,.0,.22),tr=(-.36,-.12,.12),hl=(.13,0,.93),hr=(-.13,0,.93));pose(b,j,M,(.02,0,.62),(('Z',90),),1.12,'none',n=(120,2200,32000),body=.92,nz=.007);b.pop();pl_(b,2.1,-.9)
def lace(b,m,c,R,seed,n,w,t,turns=2.6,amp=.35,z=.9):
    """loose ribbon curl"""
    r=random.Random(seed);k=[r.uniform(0,6.28) for _ in range(6)];A=np.linspace(0,2*math.pi*turns,q(n,max(14,n//4),8));P=[];Ns=[]
    for a in A:rr=R*(1+amp*math.sin(a*.7+k[0]));P.append((c[0]+rr*math.cos(a+k[1]),c[1]+rr*.8*math.sin(a+k[1])*math.cos(k[2])+.3*R*math.sin(a*.5+k[3]),c[2]+z*R*math.sin(a*1.3+k[4])));Ns.append((math.cos(a+k[1])+.3*math.sin(a),math.sin(a+k[1]),.4*math.cos(a*.6)))
    ribbon(b,P,Ns,w,t,m)
@asset('mon_dna')
def f_dna(b):
    bx(b,-1.15,1.15,-1.15,1.15,0,.42,'m_blackgran',.012);b.box(-.72,.72,-.72,.72,.42,1.42,'m_glassp','b')
    for x in(-.76,.76):
        for y in(-.76,.76):b.lathe([(.05,.42),(.05,1.52),(0,1.52)],'m_steelb',q(12,6,4),x,y) if L else None
    for z in(.52,1.44):
        for a in range(4 if L else 0):
            with b.at(0,0,0,90*a):pipe(b,[(-.82,-.76,z),(.82,-.76,z)],.035,'m_steelb',q(8,4))
    b.box(-.6,.6,-.6,.6,1.46,1.54,'m_steelb','')
    for i in range(q(15,12,4)):m=('m_dpink','m_dgreen','m_dyel','m_dred','m_dgrey')[i%5];r=random.Random(i);z=2.0+3.4*(i/15);lace(b,m,(r.uniform(-.35,.35)-.1*(z-2),r.uniform(-.3,.3),z),r.uniform(.45,1.05),i+20,90,.11,.022,r.uniform(1.2,2.3))
    if L:pipe(b,[(0,0,1.5),(.1,0,3.0),(-.2,.1,4.6)],.05,'m_steelb',8)
@asset('mon_rings')
def f_rings(b):
    b.lathe([(.95,0),(.95,.32),(.88,.36),(0,.36)],'m_blackgran',q(56,20,8))
    n=q(46,24,10)
    for i in range(n):
        t=i/(n-1);z=.42+4.6*t;R=float(np.interp(t,(0,.06,.14,.24,.40,.62,.80,.93,1),(.58,.66,.52,.20,.17,.26,.44,.52,.40)));ring(b,(0,0,z),R,.026,(0,0,1),'m_bronzeb' if t>.45 else 'm_steelb',48,7)
    b.lathe([(.045,.36),(.045,5.0),(0,5.0)],'m_steeld',q(12,6,4))
@asset('mon_screen')
def f_scr(b):
    M='m_corten';X=[-3.0,-2.45,-1.6,-.9,-.1,.7,1.5,3.0];Y=[.15,-.25,.2,-.25,.2,-.3,.15,-.35]
    for i,(x,y) in enumerate(zip(X,Y)):b.box(x-.10,x+.10,y-.14,y+.14,0,4.0+.1*(i%2),M,'b') if i in(0,7) or L else None
    for (x,y),(u,v) in zip(zip(X,Y),zip(X[1:],Y[1:])):
        d=V((u-x,v-y,0));l=d.length;d=d/l;n=V((-d.y,d.x,0))
        for z0,z1 in((0,.35),(3.78,4.05)):obox(b,V(((x+u)/2,(y+v)/2,(z0+z1)/2)),d*l/2,n*.2,V((0,0,(z1-z0)/2)),M)
    r=random.Random(6)
    for k in range(3):
        for i in range(8 if L else 2):
            nx=8 if L else 2;x=-2.85+5.7*(i+.5)/nx;w=5.7/nx*.47;a=rad(r.uniform(-28,28))*(L>0);y=float(np.interp(x,X,Y));z=.92+1.13*k;c=.07;n=q(7,3,1);U=np.linspace(-1,1,n+1);d=V((math.cos(a),math.sin(a),0));no=V((-math.sin(a),math.cos(a),0));f=lambda u,v:tuple(V((x,y,z))+d*w*u+no*(-.05-c*(1-u*u)*r_)+V((0,0,.54*v)));r_=r.choice((-1,1,1))
            for j in range(n):
                b.face([f(U[j],-1),f(U[j+1],-1),f(U[j+1],1),f(U[j],1)],'m_chrome',None,True);g=lambda u,v:tuple(V((x,y,z))+d*w*u+no*.05+V((0,0,.54*v)));b.face([g(U[j+1],-1),g(U[j],-1),g(U[j],1),g(U[j+1],1)],'m_chrome')
@asset('mon_magnet')
def f_mag(b):
    K='m_steeld';b.push(Matrix.Translation((-.55,0,1.02))@Matrix.Rotation(rad(-40),4,'Y'));n=q(28,10,5);T=np.linspace(math.pi/2,3*math.pi/2,n);o=[(.92*math.cos(t),.92*math.sin(t)) for t in T];i_=[(.40*math.cos(t),.40*math.sin(t)) for t in T[::-1]];b.xz(o+[(.85,-.92),(.85,-.40)]+i_+[(.85,.40),(.85,.92)],-.32,.32,K)
    for s in(1,-1):
        for k in range(5 if L else 2):
            z=s*.66+(k-2)*.10*(1 if L else 2)
            for y in((-.2,0,.2) if L==2 else (0,)):A=np.linspace(0,1,q(16,7,2));pipe(b,[(.85+1.05*t,y,z+(0 if s>0 else .045*math.sin(t*15)*min(1,t*4))) for t in A],.045,'m_steelb',q(8,5,3))
    b.pop()
@asset('mon_rooster')
def f_roo(b):
    M='m_corten';j=J(hd=(0,-.04,1.60),hl=(.10,0,.90),hr=(-.10,0,.90),el=(.24,-.26,1.40),wl=(.16,-.50,1.42),fl=(.12,-.62,1.44),er=(-.24,-.26,1.40),wr=(-.16,-.50,1.42),fr=(-.12,-.62,1.44),xx=(0,-1.1,1.9),kl=(.13,-.20,.52),al=(.14,-.28,.09),tl=(.15,-.46,.03),kr=(-.12,.10,.50),ar=(-.13,.34,.10),tr=(-.14,.20,.03));N=Noise(4,(.05,.05,.03),10)
    def ex(P,d):
        x,y,z=P.T;s=un([limb(P,j.pe,j.hl,(0,1),(.155,.13)),limb(P,j.hl,j.hl*.35+j.kl*.65,(0,1),(.125,.12)),limb(P,j.hr,j.hr*.35+j.kr*.65,(0,1),(.125,.12))],.04);d=smin(d,s,.01)
        c=un([limb(P,(0,-.78,1.45),(0,-1.02,1.58),(0,.5,1),(.17,.18,.13)),limb(P,(0,-1.02,1.60),(0,-1.10,1.86),(0,1),(.11,.055)),ell(P,(0,-1.12,1.92),(.045,.06,.055)),limb(P,(0,-1.17,1.92),(0,-1.24,1.90),(0,1),(.018,.004)),limb(P,(0,-1.12,1.97),(0,-1.08,2.04),(0,1),(.03,.02),flat=(A_(1,0,0),2.5)),limb(P,(0,-1.17,1.87),(0,-1.16,1.79),(0,1),(.018,.014))],.05)
        for i in range(6):c=smin(c,chain(P,[(0,-.70,1.50),(.012*(i-2.5),-.55-.02*i,1.62+.055*i),(.02*(i-2.5),-.40-.015*i,1.58+.07*i)],[.05,.045,.018],.03),.03)
        for s_ in(-1,1):c=smin(c,ell(P,(s_*.13,-.88,1.52),(.05,.20,.11)),.02);c=smin(c,limb(P,(s_*.05,-.88,1.32),(s_*.05,-.90,1.14),(0,1),(.022,.014)),.02)
        return np.minimum(d,c+.007*N(P))
    b.push(Matrix.Rotation(rad(90),4,'Z'));pose(b,j,M,(0,0,0),(),1.1,'short',n=(200,2900,52000),extra=ex);b.pop();pl_(b,-1.1,-.8)
@asset('mon_twoface')
def f_two(b):
    bx(b,-.95,.95,-.6,.6,0,.55,'m_redstone',.012);bx(b,-.45,.45,-.38,.38,.55,.62,'m_steeld',.006);j=J(hd=(0,0,1.76),nk=(0,.01,1.52),yaw=4,kl=(.09,-.10,.52),al=(.07,-.24,.09),tl=(.07,-.38,.03),kr=(-.09,.05,.52),ar=(-.10,.22,.10),tr=(-.10,.10,.03),wl=(.26,.05,.86),wr=(-.26,-.12,.88),fl=(.26,.03,.74),fr=(-.26,-.16,.76));pose(b,j,'m_steeld',(0,.03,.62),(),1.33,'none',n=(170,2700,42000),body=.86)
@asset('mon_doors')
def f_doors(b):
    M='m_redpaint';w,h,t,d=1.25,2.95,.16,.22
    for x,y,a in((-2.6,.6,62),(-1.6,-1.1,-48),(1.2,-.9,-14),(2.0,1.1,40)):
        with b.at(x,y,0,a):b.xz(rect(-w/2,w/2,0,h),-d/2,d/2,M,[rect(-w/2+t,w/2-t,t,h-t)])
@asset('mon_holes')
def f_holes(b):
    M='m_rockdark'
    def f(P):
        x,y,z=P.T;d=slabxz(P,[(-.52,0),(.55,0),(.57,1.4),(.53,2.2),(.05,2.24),(-.52,2.2)],-.40,.40,.03)+.022*F_(P)*np.clip((y+.36)*6,0,1)+.004*N(P);k=np.clip((-.0-y)/.40,0,1);u,v=x-.08,z-1.62;a=np.arctan2(v,u);r=np.hypot(u,v);st=.17*(1+.32*np.abs(((a*4/math.pi)%2)-1)-.1);fl=np.maximum(np.abs(u*.9+v*.35),np.abs(v*.9-u*.35))-.17-.32*k;return smax(smax(d,-(np.where(k>.12,fl,r-st)),.01),-(np.where(k>.12,9,r-st))*0-9,.01)
    F_=Facet(8,.25);N=Noise(8,.05,10);solid(b,f,(-.65,-.5,0),(.68,.5,2.35),M,(110,1700,34000),.014,floor=0.)
    if L:
        for i in range(15):z=.12+.145*i;z<1.2 and b.box(-.50,.53,-.415,-.39,z,z+.014,'m_steelb','s') or z>=1.2 and b.box(-.50,-.36,-.415,-.39,z,z+.014,'m_steelb','s')
# ---------------------------------------------------------------- 紫荊雕塑苑
@asset('mon_graduate_seated')
def f_gs(b):
    M='m_steelb'
    for x in(-.85,.75):bx(b,x-.12,x+.12,-.22,.24,0,.40,'m_gran',.01)
    bx(b,-1.15,1.05,-.25,.27,.40,.52,'m_gran',.012);j=J(hd=(0,-.04,1.38),nk=(0,.02,1.21),ch=(0,.02,1.01),pe=(0,.06,.66),sl=(.18,.02,1.15),sr=(-.18,.02,1.15),el=(.24,-.06,.90),er=(-.24,-.04,.88),wl=(.08,-.28,.76),wr=(-.02,-.30,.74),fl=(.0,-.36,.70),fr=(.06,-.36,.70),pit=6,yaw=14);N=Noise(5,.07,12)
    def f(P):
        x,y,z=P.T;d=un([ell(P,(0,.02,1.02),(.20,.135,.21)),limb(P,(0,.04,.90),(0,.06,.66),(0,1),(.155,.185)),limb(P,j.sr,j.sl,(0,1),(.08,.08)),limb(P,(0,.02,1.16),(0,.0,1.26),(0,1),(.062,.055))],.06)
        for S_,E,W,Fg in((j.sl,j.el,j.wl,j.fl),(j.sr,j.er,j.wr,j.fr)):d=smin(d,limb(P,S_,E,(0,1),(.078,.085)),.03);d=smin(d,limb(P,E,W,(0,1),(.085,.10)),.03);d=smin(d,hand(P,W,Fg,1,.4,(0,0,-1)),.012)
        lg=un([limb(P,(-.09,.05,.62),(-.12,-.40,.60),(0,1),(.12,.095)),limb(P,(.09,.05,.62),(.08,-.42,.60),(0,1),(.12,.095)),limb(P,(-.12,-.40,.60),(-.06,-.52,.22),(0,1),(.095,.13)),limb(P,(.08,-.42,.60),(.04,-.60,.22),(0,1),(.095,.13))],.09);lg=smax(lg-.008*np.sin(x*40+z*7),.24-z,.02);d=smin(d,lg,.04)
        for a,t in(((-.05,-.52,.26),(-.05,-.56,.08)),((.05,-.62,.26),(.08,-.72,.08))):d=smin(d,limb(P,a,t,(0,1),(.045,.036)),.01);d=smin(d,limb(P,t,(t[0]+.01,t[1]-.17,.035),(0,1),(.042,.026)),.01)
        return smin(d+.003*N(P),head(P,j,'long'),.006)
    solid(b,f,(-.42,-.95,0),(.42,.35,1.60),M,(180,2700,44000),.0095,S=1.08);capb(b,tuple(j.hd*1.08+A_(0,.0,.13)),M,1.1,6)
@asset('mon_journey')
def f_jr(b):
    b.box(-.9,1.9,-.75,.55,0,.10,'m_granp','b');rock(b,[(-2.1,.08),(1.9,.08),(1.75,.45),(1.0,1.15),(.2,1.42),(-.9,1.5),(-1.5,1.2),(-2.15,.55)],-.05,.35,'m_palegran',4,.02,.4,k=.03,n=(70,700,9000),h=.026,fine=.004)
    n=q(18,6,3);P0=V((-.55,-.25,2.05));P1=V((.62,-.55,.10))
    for s in(-1,1):   # two curved plates of a leaf-shaped hull
        G=[]
        for i in range(n+1):
            t=i/n;c=P0.lerp(P1,t)+V((.18*math.sin(math.pi*t),0,.10*math.sin(math.pi*t)));w=.52*math.sin(math.pi*min(t*.92+.04,1))**.8;G.append((c+V((0,-.12*math.sin(math.pi*t),0)),c+V((s*w*.85,-.46*math.sin(math.pi*t)-.03,w*.42*(1 if s>0 else .4)))))
        for a,c in zip(G,G[1:]):
            f=[a[0],c[0],c[1],a[1]];b.face(f if s<0 else f[::-1],'m_corten',None,True);o=V((0,.03,-.01));f=[v+o for v in f];b.face(f[::-1] if s<0 else f,'m_cortend',None,True);b.face([a[1],c[1],c[1]+o,a[1]+o] if s<0 else [c[1],a[1],a[1]+o,c[1]+o],'m_corten')
    pl_(b,-.9,-.9)
@asset('mon_balance')
def f_bal(b):
    M='m_gran';bx(b,-.55,.55,-.45,.45,0,.12,'m_sandstone',.01);r=q(12,5,3);z=.12
    b.xz([(-.36,.12),(.34,.12),(.38,1.35),(-.34,1.30)],-.24,.24,M)
    def esse(c,w,h,a,flip):
        b.push(Matrix.Translation((c[0],0,c[1]))@Matrix.Rotation(rad(a),4,'Y')@Matrix.Diagonal((flip,1,1,1)) if flip>0 else Matrix.Translation((c[0],0,c[1]))@Matrix.Rotation(rad(a),4,'Y')@Matrix.Rotation(math.pi,4,'Z'));A=smooth_([(-w,0,-h*.5),(w*.6,0,-h*.5),(w,0,-h*.22),(w*.6,0,0),(-w*.6,0,0),(-w,0,h*.22),(-w*.6,0,h*.5),(w,0,h*.5)],q(7,3,1));N=[];
        for i in range(len(A)):d=A[min(i+1,len(A)-1)]-A[max(i-1,0)];N.append((-d[2],0,d[0]))
        ribbon(b,A,N,.46,h*.24,M);b.pop()
    esse((.05,1.72),.34,.78,6,1);esse((-.10,2.52),.32,.72,-14,-1);esse((.10,3.10),.36,.62,-22,1);pl_(b,.9,-.7)
@asset('mon_fish')
def f_fish(b):
    M='m_verdd';b.lathe([(1.05,0),(1.05,.12),(0,.12)],'m_verdd',q(48,18,8));bx(b,-.52,.52,-.42,.42,.12,.90,'m_stele',.012)
    j=J(hd=(0,-.10,1.66),pit=-30,el=(.30,-.24,1.38),wl=(.28,-.52,1.42),fl=(.27,-.66,1.44),er=(-.32,-.26,1.40),wr=(-.40,-.55,1.40),fr=(-.42,-.68,1.40),kl=(.12,.05,.50),al=(.11,.30,.16),tl=(.11,.36,.02),kr=(-.14,-.34,.66),ar=(-.15,-.12,.28),tr=(-.15,-.10,.12));N=Noise(2,.05,10)
    def ex(P,d):   # curls, and two fish held against the body
        h=ell(P,(0,-.06,1.70),(.11,.115,.10))+.018*np.sin(P[:,0]*70)*np.sin(P[:,1]*70)*np.sin(P[:,2]*70);d=smin(d,h,.01)
        for a,c in(((.05,.18,1.30),(-.02,.30,.62)),((-.15,-.62,.90),(-.12,-.72,.20))):
            f=limb(P,a,c,(0,.25,.6,1),(.02,.095,.075,.018),flat=(A_(1,0,0),1.5));c_=A_(*c);u=(c_-A_(*a));u/=np.linalg.norm(u);f=smin(f,un([limb(P,c_-u*.03,c_+u*.10+A_(0,.11,0),(0,1),(.022,.006)),limb(P,c_-u*.03,c_+u*.10-A_(0,.11,0),(0,1),(.022,.006))],.02),.03);d=smin(d,f,.02)
        return d
    b.push(Matrix.Translation((.72,0,1.98))@Matrix.Rotation(rad(90),4,'Z')@Matrix.Rotation(rad(78),4,'X')@Matrix.Translation((0,0,-.95*1.15)));figure(b,j,M,'none',0,(180,2700,46000),.0115,1.08,.003,1,1.15,ex);b.pop()
    pipe(b,[(-.35,0,.88),(-.42,-.02,1.25),(-.25,-.02,1.62)],.055,M,q(10,5,3));pipe(b,[(.30,.06,.88),(.42,.02,1.35),(.30,0,1.86)],.05,M,q(10,5,3));pl_(b,1.3,-1.0)
@asset('mon_flame')
def f_flame(b):
    bx(b,-1.3,1.3,-.9,.9,0,.46,'m_gran',.01);b.lathe([(.85,.46),(.85,.54),(0,.54)],'m_blackgran',q(48,18,8));M='m_chrome'
    T=[([(0,0,.68),(-.55,-.1,.78),(-.95,-.1,1.15),(-1.0,-.05,1.55)],(.16,.20,.20,.13)),([(.1,-.2,.66),(-.35,-.35,.90),(-.42,-.35,1.45),(-.25,-.3,1.72)],(.15,.22,.20,.14)),([(0,.1,.68),(-.40,.15,1.25),(-.35,.10,1.85),(-.02,.05,2.42)],(.16,.22,.20,.10)),([(.2,.1,.68),(.02,.2,1.45),(.15,.2,2.05),(.45,.1,2.10),(.50,.1,1.72)],(.14,.18,.17,.15,.10)),([(.3,0,.68),(.40,.1,1.15),(.62,.1,1.55),(.98,.0,1.62),(1.05,0,1.42)],(.14,.16,.16,.14,.09)),([(.3,-.15,.66),(.72,-.2,.72),(.95,-.2,1.0),(.82,-.2,1.22),(.58,-.2,1.12)],(.14,.12,.11,.09,.07)),([(.0,-.3,.68),(.35,-.35,1.05),(.55,-.30,1.38)],(.14,.15,.09))]
    solid(b,lambda P:un([chain(P,p,r,.06) for p,r in T],.07),(-1.3,-.7,.5),(1.3,.6,2.65),M,(230,3200,56000),.016);pl_(b,1.7,-1.0)
@asset('mon_inner')
def f_inn(b):
    M='m_gran';b.box(-1.25,1.25,-1.0,1.0,0,.12,M,'b');bx(b,-1.0,-.1,-.8,.8,.12,.36,'m_blackgran',.01);bx(b,-.05,1.0,-.72,.72,.12,.36,M,.012)
    b.push(Matrix.Translation((.05,0,1.38))@Matrix.Rotation(rad(45),4,'Y'))
    for y in(-.42,-.12,.18,.48):n=q(16,8,4);b.xz(rect(-.68,.68,-.68,.68),y-.06,y+.06,M,[[(.40*math.cos(t)-.12,.40*math.sin(t)+.12) for t in np.linspace(0,2*math.pi,n+1)[:-1]]])
    b.pop();r=random.Random(3)
    for i in range(q(14,10,3)):a=rad(r.uniform(60,205));y=r.uniform(-.55,.35);o=V((.05,y,1.35));e=o+V((math.cos(a)*r.uniform(.6,1.05),r.uniform(-.35,.05),math.sin(a)*r.uniform(.6,1.05)));e.z=max(e.z,.55);pipe(b,[tuple(o),tuple(e)],.075,'m_stele',q(14,6,4))
    pl_(b,1.6,-1.1)
@asset('mon_openspace')
def f_os(b):
    M='m_redpaintd';bx(b,-1.5,1.5,-1.0,1.0,0,.10,'m_granp',.01)
    for x,y,h,w in((-1.25,-.3,3.15,.20),(-.25,-.55,3.5,.24),(.55,-.5,3.3,.24),(.95,.4,2.75,.18),(1.25,-.15,2.9,.20),(-.7,.5,2.6,.18)):bx(b,x-w/2,x+w/2,y-w/2,y+w/2,.10,h,M,.01)
    bx(b,-.55,.80,-.74,-.60,1.65,2.95,M,.01);bx(b,-1.5,1.5,-.25,.0,1.68,1.88,M,.01);bx(b,-.9,1.3,.25,.45,1.62,1.80,M,.01)
    b.xz([(-1.42,3.15),(-1.42,3.30),(-1.30,3.45),(-1.0,3.45),(-1.0,3.28),(-1.15,3.18),(-1.15,3.10)][::-1],-.42,-.18,M);pl_(b,1.3,-1.5)
@asset('mon_window')
def f_win(b):
    M='m_sandred';b.box(-1.1,1.1,-.75,.75,0,.10,'m_brownpink','b')
    def f(P):
        x,y,z=P.T;hw=np.interp(z,(0,.9,1.0,1.75,1.85,2.35),(.82,.76,.86,.80,.92,.98)).astype(np.float32)+.05*np.sin(z*5);d=smax(np.maximum(np.abs(x)-hw,z-2.35-.14*np.abs(x)),np.abs(y)-.32-.09*np.cos(x*7.5)*np.clip(1.9-z,0,1)-.06*np.sin(z*4),.05)
        for zz in(.95,1.80):d=smax(d,.012-np.abs(z-zz-.05*np.sin(x*4)),.008)
        for sx in(-.02,):d=smax(d,.015-np.abs(x-sx)-np.clip(z-.95,0,1)*9,.01)
        return smax(d,-np.maximum(np.abs(x)-.27,1.72-z),.01)
    solid(b,f,(-1.15,-.55,.05),(1.15,.55,2.65),M,(120,1900,34000),.018,floor=.10);bx(b,-.24,.24,-.26,.26,1.98,2.55,'m_brownpink',.012,'')
@asset('mon_hemingway')
def f_hem(b):
    M='m_verdd';bx(b,-2.3,2.3,-.7,.7,0,.42,'m_palegran',.012);bx(b,-1.9,1.9,-.45,.45,.42,.50,'m_bronzed',.006);F_=Facet(6,.10);N=Noise(5,.09,12)
    def f(P):
        x,y,z=P.T;j=J(hd=(-.12,-.05,1.90),yaw=-10)
        d=un([limb(P,(-.12,.0,1.70),(-.34,.02,1.55),(0,1),(.10,.12)),limb(P,(-.12,.0,1.70),(.12,.02,1.55),(0,1),(.10,.12)),limb(P,(-.36,.02,1.55),(-.40,-.05,1.15),(0,1),(.13,.10)),limb(P,(.14,.02,1.55),(.18,-.05,1.15),(0,1),(.13,.10)),limb(P,(-.40,-.05,1.15),(-.38,-.30,.88),(0,1),(.095,.07)),limb(P,(.18,-.05,1.15),(.16,-.30,.88),(0,1),(.095,.07)),limb(P,(-.12,.02,1.05),(-.12,.05,.85),(0,1),(.20,.20)),limb(P,(-.30,.0,.92),(-.36,-.18,.12),(0,1),(.12,.08)),limb(P,(.10,.0,.92),(.14,-.18,.12),(0,1),(.12,.08)),limb(P,(-.36,-.18,.06),(-.36,-.34,.04),(0,1),(.07,.05)),limb(P,(.14,-.18,.06),(.14,-.34,.04),(0,1),(.07,.05))],.06)
        s=chain(P,[(-1.75,0,.52),(-.9,.05,.62),(0,.05,.66),(.9,.05,.60),(1.7,0,.56)],[.03,.07,.09,.07,.03],.03);k=[s]
        for i in range(9):u=-1.4+.35*i;k.append(chain(P,[(u,.03,.60),(u+.10,.02,.78+.14*math.cos(u)),(u+.24,.0,.95+.30*math.cos(u*.9))],[.045,.035,.012],.02));k.append(chain(P,[(u,.03,.58),(u-.06,.0,.32),(u-.18,-.05,.06)],[.045,.035,.020],.02))
        d=smin(d,un(k,.03),.04);return smin(d+.030*F_(P)+.012*N(P),head(P,j,'short',.03,1.1),.01)
    b.push(Matrix.Translation((0,0,.48)));solid(b,f,(-1.9,-.5,0),(1.9,.4,2.2),M,(200,3000,58000),.016,S=1.15,floor=0.);b.pop()
@asset('mon_infinity')
def f_inf(b):
    bx(b,-.95,.95,-.95,.95,0,.18,'m_granp',.012);R=1.2;c=V((0,0,.18+R));r=random.Random(12)
    for i in range(q(17,14,6)):
        z=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();u=z.orthogonal().normalized();v=z.cross(u);h=r.uniform(-.75,.75);rr=math.sqrt(1-h*h)*R;a0=r.uniform(0,6.28);A=np.linspace(a0,a0+r.uniform(2.2,5.6),q(26,8,4));P=[c+z*h*R+(u*math.cos(a)+v*math.sin(a))*rr for a in A];ribbon(b,P,[p-c for p in P],.14,.07,'m_redpaint')
    ring(b,(0,0,.18+.10),.42,.05,(0,0,1),'m_redpaint',32);pl_(b,1.4,-1.1)
@asset('mon_dolphins')
def f_dol(b):
    M='m_chrome';bx(b,-1.1,1.1,-.42,.42,0,.62,'m_blackgran',.012);D=[];R=1.22;c=(0,1.95)
    A=[(100,40),(48,-4),(-2,-50),(150,96),(206,158),(246,208)]
    for a0,a1 in A:
        t=[rad(a0+(a1-a0)*k/4) for k in range(5)];D.append(([(c[0]+R*math.cos(x),0,c[1]+R*math.sin(x)) for x in t],t,1 if a1<a0 else 1))
    D+=[([(-.75,-.1,.85),(-.4,-.12,1.0),(0,-.1,.95),(.35,-.08,.82)],None,1),([(.8,.12,.82),(.4,.12,.98),(.0,.1,1.05),(-.35,.1,1.0)],None,1)]
    def f(P):
        o=[]
        for p,t,_ in D:
            n=len(p);r=np.interp(np.linspace(0,1,n),(0,.3,.6,1),(.055,.125,.105,.03));d=chain(P,p,list(r),.03);p=np.array(p,np.float32);u=p[0]-p[1];u/=np.linalg.norm(u);d=smin(d,limb(P,p[0],p[0]+u*.13,(0,1),(.05,.020)),.02);e=p[-1]-p[-2];e/=np.linalg.norm(e);d=smin(d,un([limb(P,p[-1],p[-1]+e*.10+A_(0,.13,0),(0,1),(.03,.008)),limb(P,p[-1],p[-1]+e*.10-A_(0,.13,0),(0,1),(.03,.008))],.02),.03);m=p[len(p)//2];o_=m-A_(c[0],0,c[1]);o_=o_/np.linalg.norm(o_) if t is not None else A_(0,0,1);d=smin(d,limb(P,m+o_*.06,m+o_*.23+e*.12,(0,1),(.055,.010)),.03)
            for s in(-1,1):d=smin(d,limb(P,p[1]+A_(0,s*.08,0),p[1]+A_(0,s*.22,0)-o_*.10+e*.06,(0,1),(.04,.010)),.02)
            o.append(d)
        return un(o,.02)
    solid(b,f,(-1.55,-.35,.58),(1.55,.35,3.6),M,(220,3200,60000),.0125)
@asset('mon_relay')
def f_rel(b):
    b.lathe([(.36,0),(.36,2.35),(0,2.35)],'m_steelb',q(48,18,7));j=J(hd=(0,-.12,1.62),nk=(0,-.06,1.46),pit=-8,el=(.30,.22,1.36),wl=(.34,.46,1.44),fl=(.35,.58,1.47),er=(-.26,-.22,1.26),wr=(-.20,-.44,1.40),fr=(-.18,-.52,1.46),kl=(.09,-.34,.72),al=(.10,-.08,.40),tl=(.10,-.14,.26),kr=(-.08,.12,.50),ar=(-.07,.36,.18),tr=(-.07,.26,.05));pose(b,j,'m_bronze',(0,-.22,2.33),(('Z',0),),1.02,n=(150,2700,40000))
@asset('mon_sky')
def f_sky(b):
    M='m_palegran';rock(b,[(-.85,0),(.85,0),(.85,.36),(.60,.50),(-.60,.50),(-.85,.36)],-.55,.55,M,4,.01,.2,k=.10,n=(40,400,5000),h=.025);bx(b,-.66,-.36,-.17,.17,.45,2.35,'m_marblew',.01,'t');bx(b,.36,.66,-.17,.17,.45,2.35,'m_marblew',.01,'t')
    F_=Facet(3,.16)
    def f(P):
        x,y,z=P.T;edge_=np.clip((np.maximum(np.abs(x)/1.45,np.abs(y)/.95)-.9)*8,0,1);d=smax(np.maximum(np.abs(x)-1.45-.16*(z-2.6),np.abs(y)-.95),np.abs(z-2.72+.05*np.cos(x*1.6)*0-.10*(x/1.45)**4)-.14,.05)+.035*F_(P)*edge_;bowl=smax(ell(P,(0,0,2.74),(1.05,.80,.52)),z-2.72,.03);d=smin(d,bowl,.03)
        for i in(-1,0,1):d=smin(d,limb(P,(i*.17,0,2.30),(i*.17,0,2.10),(0,1),(.055,.045)),.02)
        return d
    solid(b,f,(-1.75,-1.2,2.05),(1.75,1.2,3.05),M,(140,1900,34000),.021)
@asset('mon_zhanru')
def f_zr(b):
    M='m_palegran';bx(b,-2.3,2.3,-.50,.45,0,.22,'m_granp',.015);F_=Facet(5,.16);N=Noise(3,.18,12);pl=[(-2.0,.2),(1.95,.2),(1.75,.75),(1.95,1.15),(1.55,1.5),(1.72,2.0),(1.60,2.55),(-.2,2.42),(-1.9,2.25),(-2.1,2.2)]
    def f(P):
        x,y,z=P.T;d=slabxz(P,pl,-.22,.22,.03);fr=np.clip((-y-.05)*8,0,1);rg=np.clip((x+1.15)*6,0,1)*np.clip((2.05-z)*8,0,1)*np.clip((z-.35)*8,0,1);co=0.
        for i in range(5):cx=-.95+.42*i;co=np.maximum(co,np.clip(1-(np.abs(x-cx-.03*(z-1))-.085)*22,0,1)*np.clip((2.12+.05*i-z)*12,0,1)*np.clip((z-.85-.05*i)*12,0,1))
        rl=.10*(1-co)*rg;st=.045*np.sign(np.sin((z*1.0-x*.12)*22))*(z<.95)*rg*fr;d=d+fr*(rl+st)+fr*rg*(1-co)*.045*F_(P)+.05*F_(P)*np.clip((x-1.35)*3,0,1);return d+.004*N(P)
    solid(b,f,(-2.25,-.4,.2),(2.15,.4,2.75),M,(150,2600,58000),.0165,floor=.22);pl_(b,2.8,-.6)
@asset('mon_thought')
def f_th2(b):
    """half face of granite looking sideways"""
    M='m_sandstone' if 0 else 'm_granp';bx(b,-1.35,1.35,-.62,.62,0,.20,'m_gran',.015);N=Noise(3,.5,8);j=J(hd=(0,0,0),yaw=0,pit=-14);k=6.4;c=A_(.50,-.02,1.12)
    def f(P):
        x,y,z=P.T;f_=head((P-c)@rot('Z',-24)/k,j,'none',0,1.,ear=False)*k*.8;sh=smax(poly2(x,z,[(-1.35,1.75),(-1.15,1.95),(-.35,2.12),(.6,1.85),(1.32,1.25),(1.25,.75),(1.0,.30),(.55,.16),(-.4,.18),(-.85,.45),(-1.2,1.0)]),np.abs(y)-.44+.10*np.abs(x),.12);d=smax(smin(sh+.30,f_,.12),sh-.16,.08);top=(z-1.42-.05*np.sin(x*3)+.0*x)-.62*np.clip(.2-x,0,1.6)*.5;return smax(d,top-.12,.04)+.006*N(P)
    solid(b,f,(-1.6,-1.0,.15),(1.6,.8,2.4),M,(170,2700,50000),.019,floor=.20)
@asset('mon_horse')
def f_horse(b):
    M='m_verd';N=Noise(4,.12,12)
    b.box(-1.25,1.05,-.42,.42,0,.03,'m_rockdark','b');b.push(Matrix.Translation((0,0,.02)));solid(b,lambda P:smin(horse(P,-.30,-.25,.18),chain(P,[(-.93,0,1.42),(-1.02,0,1.25),(-1.03,0,.85),(-1.0,0,.62)],[.06,.075,.06,.02],.03),.04)+.004*N(P),(-1.3,-.45,0),(1.95,.45,2.1),M,(260,3400,60000),.0155,S=1.02,floor=0.);b.pop();pl_(b,-.6,-1.0)
@asset('mon_tricycle')
def f_tri(b):
    M='m_sand' if 0 else 'm_palegran';n=q(40,16,8)
    b.xz(circ(.62,n,.55,.62),-.16,.16,M,[[(.55+.44*math.cos(t),.62+.44*math.sin(t)) for t in np.linspace(a+.16,a+math.pi/2-.16,max(3,n//5))]+[(.55+.10,.62+.10)][:0]+[(.55+.13*math.cos(a+math.pi/4),.62+.13*math.sin(a+math.pi/4))] for a in(0,math.pi/2,math.pi,3*math.pi/2)] if L else [])
    if L:b.xz(rect(.44,.66,.50,.74),-.26,.26,M)
    for y in(-.42,.42):b.xz(circ(.26,q(24,12,6),-.95,.26),y-.13,y+.13,M,[circ(.10,q(14,8),-.95,.26)] if L else [])
    b.box(-1.03,-.87,-.36,.36,.20,.34,M,'');b.box(-1.0,.0,-.12,.12,.24,.42,M,'')
    A=[(-.12,.30),(.10,.30)]+[(.62+.86*math.cos(t),.62+.86*math.sin(t)) for t in np.linspace(math.pi*.93,math.pi*.50,q(12,6,3))]+[(.62+1.08*math.cos(t),.62+1.08*math.sin(t)) for t in np.linspace(math.pi*.50,math.pi*.95,q(12,6,3))];b.xz(A,-.13,.13,M);bx(b,-.42,.34,-.22,.22,1.42,1.60,M,.02,'');b.box(-.12,.12,-.11,.11,1.28,1.43,M,'tb')
    for y in(-.20,.20):b.xz([(.44,.60),(.66,.60),(.70,1.62),(.48,1.62)],y-.045,y+.045,M)
    b.box(.46,.72,-.24,.24,1.58,1.78,M,'');b.xz([(.50,1.78),(.70,1.78),(.72,1.98),(.52,1.98)],-.12,.12,M);b.push(Matrix.Translation((.62,0,1.98))@Matrix.Rotation(math.pi/2,4,'Z'));b.xz([(-.62,.08),(-.42,.05),(-.12,-.05),(.12,-.05),(.42,.05),(.62,.08),(.62,.30),(.40,.28),(.0,.12),(-.40,.28),(-.62,.30)],-.11,.11,M);b.pop();pl_(b,1.1,-.9)
@asset('mon_world')
def f_wld(b):
    M='m_marblew';b.box(-.55,.55,-.45,.45,0,.08,'m_granp','b')
    def f(P):
        x,y,z=P.T;hw=np.interp(z,(0,1.3,1.6,2.9),(.40,.33,.36,.33)).astype(np.float32);d=smax(np.maximum(np.abs(x)-hw,np.abs(y)-hw*.82),z-2.9-.18*x,.04)
        for c,r in(((.30,-.12,2.02),(.20,.24,.30)),((-.32,-.10,2.15),(.17,.22,.26)),((.05,-.28,1.98),(.22,.12,.28))):d=smin(d,ell(P,c,r),.06)
        u=np.abs(np.sin((x+.18*z+.05*np.sin(z*5))*17));v=np.abs(np.sin((z*1.0+.35*x+.35*y+.05*np.sin(x*9))*13.5));w_=np.abs(np.sin((y-.1*z)*17));nt=np.maximum(np.maximum(np.where(np.abs(x)<hw-.02,1-u*3.2,0),np.where(np.abs(y)<hw*.8-.02,1-w_*3.2,0)),1-v*3.);return d-.028*np.clip(nt,0,1)*np.clip((z-1.45-.2*np.sin(x*6))*4,0,1)
    b.push(Matrix.Translation((0,0,.07)));solid(b,f,(-.6,-.55,0),(.6,.5,3.15),M,(110,2300,52000),.0125,floor=0.);b.pop()
@asset('mon_timetraveller')
def f_tt(b):
    M='m_blackgran';b.box(-.95,.95,-.8,.8,0,.06,'m_granp','b');b.lathe([(.27,.06),(.30,.7),(.37,1.55),(.36,1.85),(.27,2.12),(.16,2.24),(0,2.26)],M,q(40,16,7))
    for x in(-.10,.10):b.lathe([(.062,2.15),(.062,2.66)],M,q(16,8,4),x,0)
    b.push(Matrix.Translation((.05,0,2.78))@Matrix.Rotation(rad(12),4,'Y'));b.push(Matrix.Diagonal((1,.62,1,1)));b.lathe([(1.05*math.sin(t),-.17*math.cos(t)) for t in np.linspace(.001,math.pi-.001,q(20,9,5))],M,q(48,18,8));b.pop();b.pop()
    b.push(Matrix.Translation((-.62,-.45,.34))@Matrix.Rotation(rad(38),4,'Z')@Matrix.Rotation(rad(24),4,'Y'));bx(b,-.27,.27,-.27,.27,-.27,.27,M,.008,'');b.pop();pl_(b,.7,-.5,-10)
@asset('mon_inkstone')
def f_ink(b):
    M='m_rockgrey';F_=Facet(4,.3);N=Noise(6,.12,12)
    for x in(-1.0,1.0):b.push(Matrix.Translation((x,0,0)));rock(b,[(-.4,0),(.4,0),(.32,.30),(-.3,.32)],-.45,.45,'m_rockbrown',int(x)+9,.05,.25,n=(30,260,4000),h=.03);b.pop()
    LV_=[(-1.0,.18,.30),(-.55,-.12,.26),(-.95,-.30,.22),(-.35,.28,.24),(.0,-.02,.20)]
    def f(P):
        x,y,z=P.T;d=smax(poly2(x,y,[(-1.55,-.45),(-.6,-.68),(.9,-.70),(1.55,-.40),(1.62,.2),(1.1,.62),(-.4,.70),(-1.35,.5)]),np.abs(z-.52)-.24-.05*np.sin(x*2),.08)+.035*F_(P)*np.clip((.7-z)*5,0,1);r=ell(P,(.65,.0,.86),(.78,.46,.20));d=smax(d,-r,.03);r=ell(P,(-.72,.02,.84),(.68,.46,.16));d=smax(d,-r,.03)
        for i,(a,c,R) in enumerate(LV_):t=np.arctan2(y-c,x-a);rr=np.hypot(x-a,y-c);d=smin(d,smax(rr-R*(1+.07*np.sin(t*5+i)),np.abs(z-.74+.10*(rr/R)**2-.015*np.cos(t*9))-.016,.01),.012)
        return d+.004*N(P)
    solid(b,f,(-1.8,-.85,.2),(1.8,.85,1.0),M,(140,2400,56000),.0145);say(b,'荷香硯韻',-.1,.52,.22,'m_carve','wei',-.745)
@asset('mon_wu')
def f_wu(b):
    """悟: open steel book, tilted, a face rising from the cover"""
    M='m_castbook';b.lathe([(1.9,0),(1.9,.03),(0,.03)],'m_pebbled',q(48,18,8),smooth=False) if L else None;b.push(Matrix.Translation((0,-.55,.10))@Matrix.Rotation(rad(24),4,'X'));H=.40
    b.box(-.99,.99,0,1.40,.03,H-.03,'m_bronzed','bt');bx(b,-1.04,1.04,-.04,1.44,-.02,.03,M,.006,'')
    if L==2:
        for i in range(9):z=.05+.036*i;b.box(-1.0,1.0,-.006,1.406,z,z+.012,'m_bronze','')
    j=J(hd=(0,0,0));N=Noise(3,.3,6)
    def f(P):
        x,y,z=P.T;d=rbox(P,(0,.70,H),(1.04,.74,.03),.01);p=np.stack([(x+.06),-(z-H+.12)*1.15,(y-.80)],1)/4.6;h=head(p,j,'none',0,1.,ear=False)*4.6*.85;m=np.clip(1.25-np.hypot((x+.06)/.60,(y-.72)/.62),0,1)
        h=smax(h,H-.02-z,.02);tl=.012*(np.maximum(np.abs(np.sin(x*math.pi/.082)),np.abs(np.sin(y*math.pi/.082)))>.35)*(np.abs(z-H-.03)<.05);d=d-tl*np.clip(1-m*1.2,0,1);return smin(d,h,.05)
    solid(b,f,(-1.15,-.12,H-.06),(1.15,1.52,H+.62),M,(150,2500,54000),.0125);b.pop()
@asset('mon_drum')
def f_drum(b):
    """百年誌慶 bronze drum on feet; faces -y"""
    D='m_drum';bx(b,-1.9,1.9,-.75,.75,0,.10,'m_granp',.01);bx(b,-1.3,1.3,-.42,.42,.10,.56,'m_palegran',.012);bx(b,-1.4,1.4,-.48,.48,.56,.68,'m_palegran',.012);say(b,'九州大同 明德以教',0,.33,.17,'m_gold','xing',-.424);z=.86+1.1;n=q(72,26,12)
    for s in(-1,1):
        b.xz([(s*.52-.05,.68),(s*.52+.05+s*.12,.68),(s*1.0,1.15),(s*1.05,1.35),(s*.80,1.22)][::s],-.16,.16,'m_drumd');bx(b,s*.60-.20,s*.60+.20,-.2,.2,.68,.76,'m_drumd',.01)
    b.push(Matrix.Translation((0,0,z))@Matrix.Rotation(math.pi/2,4,'X'));pr=[(0,-.14),(1.02,-.14),(1.10,-.10),(1.10,.10),(1.08,.15)]
    fr=[(1.08,.15),(1.0,.16),(.985,.135),(.95,.135),(.945,.15),(.915,.15),(.91,.13),(.60,.13),(.59,.155),(.555,.155),(.55,.13),(.27,.13),(.265,.15),(.24,.15),(.235,.13),(0,.13)] if L==2 else [(1.08,.15),(0,.14)];b.lathe(pr+fr[1:],D,n);b.pop()
    if L:
        t='清華百年誌慶';y=-.133
        def on(ch,R,a,h,f='wei'):b.push(Matrix.Translation((R*math.sin(a),0,z+R*math.cos(a)))@Matrix.Rotation(a,4,'Y'));say(b,ch,0,0,h,'m_drumd',f,y);b.pop()
        for i,c in enumerate(t):on(c,.755,rad(-62+124*i/5),.26)
        e='TSINGHUA 1911-2011 UNIVERSITY'
        for i,c in enumerate(e) if L==2 else ():
            if c!=' ':a=rad(-112-136*i/(len(e)-1));b.push(Matrix.Translation((.76*math.sin(a),0,z+.76*math.cos(a)))@Matrix.Rotation(a+math.pi,4,'Y'));say(b,c,0,0,.13,'m_drumd','lat',y);b.pop()
        for i,c in enumerate('自強不息厚德載物'):on(c,.41,rad(45*i),.17)
        p=[((.20 if i%2==0 else .08)*math.sin(math.pi*i/5),z+(.20 if i%2==0 else .08)*math.cos(math.pi*i/5)) for i in range(10)];b.xz(p[::-1],-.150,-.12,'m_drumd')
@asset('mon_angel')
def f_ang(b):
    M='m_verd';K='m_bronzed';P=[(1.2*math.cos(math.pi*(i+.5)/4),1.2*math.sin(math.pi*(i+.5)/4)) for i in range(8)];b.sweep(P,[(0,0),(0,.36),(-.12,.44),(-.80,.50)] if L else [(0,0),(0,.4)],'m_gran',True);b.fill([(x*.34,y*.34,.50) for x,y in P] if L else [(x,y,.4) for x,y in P],'m_gran');b.lathe([(.78,.50),(.35,.64),(0,.66)],K,q(40,14,6))
    b.xz([(-.17,.6),(.17,.6),(.14,3.55),(-.14,3.55)],-.09,.09,K);b.xz([(-.50,3.50),(-.42,3.42),(.42,3.42),(.50,3.50),(.42,3.58),(-.42,3.58)],-.11,.11,K)
    A=np.linspace(0,2*math.pi*4.2,q(110,40,10));pipe(b,[((.25-.0*a)*math.cos(a),(.22)*math.sin(a),.95+2.2*a/A[-1]) for a in A],.055,K,q(9,5,3))
    N=Noise(4,(.06,.06,.12),12)
    def ex(P,d):
        x,y,z=P.T
        for s in(-1,1):
            Q=P*A_(s,1,1);w=chain(Q,[(.06,.10,1.35),(.34,.22,1.62),(.72,.30,1.50)],[.05,.055,.035],.03)
            for i in range(9):t=i/8;a=A_(.10+.62*t,.13+.17*t,1.38+.24*math.sin(t*2.3));e=a+A_(.10+.45*t,.10+.05*t,-.42+.10*t);w=smin(w,limb(Q,a,e,(0,.6,1),(.040,.046,.010),flat=(A_(0,1,0),2.6)),.012)
            d=smin(d,w+.004*N(P),.03)
        return d
    j=J(hd=(0,-.04,1.66),x1=(1.15,.3,1.9),x2=(-1.15,.3,.9),pit=10,el=(.34,-.05,1.55),wl=(.50,-.14,1.76),fl=(.56,-.17,1.88),er=(-.34,-.05,1.55),wr=(-.50,-.14,1.76),fr=(-.56,-.17,1.88),kl=(.06,-.03,.50),al=(.03,.04,.12),tl=(.03,-.02,.0),kr=(-.06,-.05,.50),ar=(-.03,.02,.12),tr=(-.03,-.04,.0));pose(b,j,M,(0,0,3.55),(),1.18,'long',n=(180,2600,52000),body=.9,extra=ex,h=.0115,nz=.003)
@asset('mon_ren')
def f_ren(b):
    M='m_redgran' if 0 else 'm_brownpink'
    for i,(p,y0,y1) in enumerate((([(-1.55,0),(-.75,0),(-.05,1.55),(.25,2.55),(.42,3.9),(-.08,4.25),(-.42,3.3),(-.95,1.6)],-.36,.36),([(-.90,1.05),(-.15,.62),(.12,1.25),(-.62,1.72)],-.50,.50),([(-.62,2.05),(.12,1.80),(.40,2.42),(-.32,2.70)],-.46,.46))):
        if L==2:
            c=.02;b.xz(p,y0+c,y1-c,M);n=len(p);cx,cz=sum(a for a,_ in p)/n,sum(a for _,a in p)/n;k=[(cx+(x-cx)*.98,cz+(z-cz)*.985) for x,z in p];b.xz(k,y0,y1,M)
        else:b.xz(p,y0,y1,M)
    for i in range(5):
        y=-.30+.15*i;P=smooth_([(.05,y,3.35),(.45,y,3.52),(.95,y,3.15),(1.02,y,2.45),(1.25,y,1.85),(1.75,y,1.25),(1.90,y,.70),(2.35,y,.0)],q(8,3,1));pipe(b,[tuple(p) for p in P],.070,'m_steel',q(14,6,3))
    b.push(Matrix.Translation((-.9,-1.3,0)));b.box(-.35,.35,-.25,.25,0,.10,'m_gran','b');b.push(Matrix.Translation((0,-.24,.10))@Matrix.Rotation(rad(-62),4,'X'));b.box(-.33,.33,-.03,0,0,.46,'m_blackgran','');say(b,'智者樂水',0,.31,.10,'m_gold','kai',-.033);say(b,'仁者樂山',0,.16,.10,'m_gold','kai',-.033);b.pop();b.pop()
@asset('mon_plate')
def f_plt(b):
    if L==0:b.box(-.23,.23,-.16,.17,0,.3,'m_purple','b')
    else:plate(b,0,0)
# ================================================================ pavilions
def paint(b,w,h,y,z,seed=0,flower=True):
    """Suzhou-style painted beam face (facing -y), centred at x=0: blue/green bands, scallops, a white bag with flowers"""
    if L==0:return
    Q=lambda x0,x1,z0,z1,m,d=.002:b.face([(x0,y-d,z0),(x1,y-d,z0),(x1,y-d,z1),(x0,y-d,z1)],m);z0,z1=z,z+h;e=w/2
    Q(-e,e,z0+h*.10,z1-h*.10,'m_blue');Q(-e,e,z0,z0+h*.09,'m_greenl');Q(-e,e,z1-h*.09,z1,'m_greenl')
    if L<2:Q(-w*.16,w*.16,z0+h*.12,z1-h*.12,'m_paintw',.004);return
    for s in(-1,1):
        for i in range(3):
            x=s*e*(.96-.10*i);Q(min(x,x-s*e*.05),max(x,x-s*e*.05),z0+h*.12,z1-h*.12,('m_greenl','m_paintw','m_red')[i],.004)
        c=s*e*.52;b.fill([(c+.14*w*.6*math.cos(t),y-.004,z+h/2+h*.27*math.sin(t)) for t in np.linspace(0,2*math.pi,13)[:-1]],'m_greenl');b.fill([(c+.12*w*.6*math.cos(t),y-.0055,z+h/2+h*.20*math.sin(t)) for t in np.linspace(0,2*math.pi,13)[:-1]],'m_paintw')
        r=random.Random(seed+s)
        for i in range(4):cx,cz=c+r.uniform(-.05,.05)*w*.8,z+h/2+r.uniform(-.09,.09)*h;b.fill([(cx+.018*math.cos(t),y-.007,cz+.018*math.sin(t)) for t in np.linspace(0,2*math.pi,7)[:-1]],r.choice(('m_green','m_bluel','m_paintp')))
    for k,(m,g) in enumerate((('m_bluel',1.),('m_red',.93),('m_paintw',.86))):
        b.fill([(w*.22*g*math.cos(t)*(1-.10*math.cos(4*t)),y-.004-.0015*k,z+h*(.60 if g else 0)+h*.50*g*(-max(math.sin(-t),0)*1.05+max(math.sin(t),0)*.72)) for t in np.linspace(0,2*math.pi,33)[:-1]],m)
    r=random.Random(seed)
    for i in range(11):cx,cz=r.uniform(-.13,.13)*w,z+h*(.52+r.uniform(-.26,.22));s=r.uniform(.012,.03);b.fill([(cx+s*math.cos(t),y-.010-.0002*i,cz+s*.8*math.sin(t)) for t in np.linspace(0,2*math.pi,8)[:-1]],r.choice(('m_paintp','m_paintp','m_green','m_greenl','m_red')))
def lattice(b,w,h,z,m,mf,y=0,step=.16):
    """step-pattern lattice panel in a frame, centred at x=0"""
    t=.03;b.xz(rect(-w/2,w/2,z,z+h),y-.03,y+.03,mf,[rect(-w/2+.05,w/2-.05,z+.045,z+h-.045)]) if L else b.box(-w/2,w/2,y-.02,y+.02,z,z+h,m)
    if L==0:return
    if L==1:b.box(-w/2+.05,w/2-.05,y-.008,y+.008,z+h*.45,z+h*.6,m);return
    n=max(2,round((w-.1)/step));g=(w-.1)/n;H=h-.09;k=max(2,round(H/.13));dz=H/k
    for i in range(1,n):x=-w/2+.05+g*i;[b.box(x-.009,x+.009,y-.012,y+.012,z+.045+dz*j,z+.045+dz*(j+1),m,'tb') for j in range(k) if (i+j)%3]
    for j in range(1,k):zz=z+.045+dz*j;[b.box(-w/2+.05+g*i,-w/2+.05+g*(i+1),y-.012,y+.012,zz-.009,zz+.009,m,'ew') for i in range(n) if (i+j)%2 or j%2]
def proof(b,n,Ae,ze,H,m='m_tile',lift=.42,top=.13,edge_='m_tilel',inner=None,ph=0.):
    """concave roof over a regular n-gon; Ae = apothem of the eaves; inner: stop there (skirt roof)"""
    tn=math.tan(math.pi/n);nu,nt=q((14,10),(6,4),(2,2));a1=inner or top
    def pt(k,u,t,dz=0.):
        a=Ae+(a1-Ae)*t;ex=1+.055*abs(u)**4*(1-t)**2;z=ze+H*(.42*t+.58*t**2.3)+lift*abs(u)**3*(1-t)**2+dz;g=2*math.pi*k/n-math.pi/2+ph;c,s=math.cos(g),math.sin(g);x=u*a*tn;return ((a*c-x*s)*ex,(a*s+x*c)*ex,z)
    for k in range(n):
        for i in range(nu):
            for j in range(nt):
                u0,u1,t0,t1=-1+2*i/nu,-1+2*(i+1)/nu,j/nt,(j+1)/nt;b.face([pt(k,u0,t0),pt(k,u1,t0),pt(k,u1,t1),pt(k,u0,t1)],m,None,True)
                if j<nt*.55:b.face([pt(k,u1,t0,-.10),pt(k,u0,t0,-.10),pt(k,u0,t1,-.10),pt(k,u1,t1,-.10)],'m_redd' if L<2 else 'm_green')
            b.face([pt(k,-1+2*i/nu,0,-.10),pt(k,-1+2*(i+1)/nu,0,-.10),pt(k,-1+2*(i+1)/nu,0),pt(k,-1+2*i/nu,0)],'m_red')
        if L==2:
            m_=round(2*Ae*tn/.205);g=2*math.pi*k/n-math.pi/2+ph
            for i in range(m_):
                x=(i+.5-m_/2)*2*Ae*tn/m_;tm=1-abs(x)/(a1*tn) if False else (Ae-abs(x)/tn)/(Ae-a1);tm=min(max(tm,0),1);
                if tm<.03:continue
                T=np.linspace(-.012,tm,8);R=[]
                for t in T:
                    a=Ae+(a1-Ae)*t;u=max(-1,min(1,x/(a*tn)));p=V(pt(k,u,max(t,0)));p+=V((math.cos(g),math.sin(g),0))*(.03 if t<0 else 0);s=V((-math.sin(g),math.cos(g),0));R.append([p-s*.045,p-s*.03+V((0,0,.045)),p+s*.03+V((0,0,.045)),p+s*.045])
                for A,C in zip(R,R[1:]):
                    for h in range(3):b.face([A[h],A[h+1],C[h+1],C[h]],m,None,True)
                b.face(R[0][::-1],edge_)
                a=V(pt(k,max(-1,min(1,x/(Ae*tn))),0,-.135));d=V((math.cos(g),math.sin(g),0));s=V((-math.sin(g),math.cos(g),0));obox(b,a-d*.22,d*.24,s*.032,V((0,0,.03)),'m_green');b.face([a+d*.021+s*x_+V((0,0,z_)) for x_,z_ in((-.026,-.024),(.026,-.024),(.026,.024),(-.026,.024))],'m_gold')
        # hip ridge with an upturned end
        P=[V(pt(k,1,t,.05)) for t in np.linspace(0,1,q(10,4,2))]
        if L:P[0]=P[0]+(P[0]-P[1])*.35+V((0,0,.12))
        gg=2*math.pi*(k+.5)/n-math.pi/2+ph;L and ribbon(b,P,[(-math.sin(gg),math.cos(gg),0)]*len(P),.19,.11,edge_)
    return pt
def finial(b,z,s=1.,m='m_tilel'):b.lathe([(.30*s,z),(.30*s,z+.08*s),(.16*s,z+.13*s),(.13*s,z+.20*s),(.22*s,z+.30*s),(.23*s,z+.38*s),(.14*s,z+.48*s),(.11*s,z+.60*s),(.20*s,z+.70*s),(.22*s,z+.80*s),(.13*s,z+.90*s),(0,z+.98*s)] if L==2 else [(.28*s,z),(.14*s,z+.2*s),(.22*s,z+.38*s),(.12*s,z+.58*s),(.2*s,z+.78*s),(0,z+.96*s)],m,q(20,8,5))
def pavilion(b,n=6,R=2.1,h=3.0,col='m_red',r=.115,Ae=2.75,H=1.55,lift=.45,plat=.36,plat_r=.75,bell=False,board=None,double=False,rail='lattice',tile='m_tile',steps=(0,),beam_h=.34,open_=(0,)):
    tn=math.tan(math.pi/n);ap=R*math.cos(math.pi/n);C=[(R*math.cos(2*math.pi*(k+.5)/n-math.pi/2),R*math.sin(2*math.pi*(k+.5)/n-math.pi/2)) for k in range(n)];sc=(R+plat_r)/R;B0=[(x*sc,y*sc) for x,y in C];w=2*ap*tn
    b.sweep(B0,[(0,0),(0,plat-.09),(.04,plat-.09),(.04,plat),(-.40,plat)] if L else [(0,0),(0,plat)],'m_gran',True);b.fill([(x*(1-.40/((R+plat_r)*math.cos(math.pi/n))) if L else x,y*(1-.40/((R+plat_r)*math.cos(math.pi/n))) if L else y,plat) for x,y in B0],'m_greyb')
    zt=plat+h;z0=plat
    for k in range(n):
        x,y=C[k];b.lathe([(r*1.6,z0),(r*1.5,z0+.10),(r,z0+.12),(r*.95,zt)] if L else [(r*1.1,z0),(r*1.1,zt)],col,q(20,8,3),x,y)
        if L==2:b.lathe([(r*1.62,z0),(r*1.62,z0+.06),(r*1.35,z0+.115),(r,z0+.12)],'m_gran',20,x,y)
        with b.at(0,0,0,360*k/n):
            Y=-ap;W=w-2*r
            b.box(-w/2,w/2,Y-.09,Y+.09,zt-.02,zt+beam_h,'m_blue' if L==0 else 'm_red','ew')
            for yy,s in((Y-.09,1),(-(Y+.09),2)):
                if s==2:b.push(Matrix.Translation((0,0,0)));b.push(Matrix.Scale(1,4));
                if s==1:paint(b,W,beam_h-.02,yy,zt-.01,k)
                else:
                    b.push(Matrix.Translation((0,2*Y,0))@Matrix.Rotation(0,4,'Z'));b.pop();b.pop();b.pop()
            if L:
                b.push(Matrix.Rotation(math.pi,4,'Z'));paint(b,W,beam_h-.02,-Y-.09 if False else ap-.09,zt-.01,k+7);b.pop()
            lattice(b,W,.36,zt-.42,'m_green','m_red',Y)
            if L:   # small painted board and corner brackets
                b.box(-w/2+.05,w/2-.05,Y-.05,Y+.05,zt+beam_h,zt+beam_h+.12,'m_green','ewb')
                for s in(-1,1):b.xz([(s*W/2,zt-.42),(s*(W/2-.34),zt-.42),(s*(W/2-.25),zt-.50),(s*(W/2-.12),zt-.55),(s*(W/2-.04),zt-.72),(s*W/2,zt-.72)][::-s],Y-.02,Y+.02,'m_greenl')
            if L==0 and double:pass
            elif rail=='lattice':
                if k in open_:
                    for s in(-1,1):
                        g=W*.31;b.push(Matrix.Translation((s*(W/2-g/2),0,0)));lattice(b,g,.52,z0+.05,'m_green','m_red',Y);b.pop()
                else:lattice(b,W,.52,z0+.05,'m_green','m_red',Y)
                if L and k not in open_:b.box(-W/2,W/2,Y-.12,Y+.12,z0+.57,z0+.62,'m_red','ew')
            elif rail=='wall' and k not in open_:bx(b,-W/2,W/2,Y-.16,Y+.16,z0,z0+.44,'m_palegran',.01,'b');bx(b,-W/2-.02,W/2+.02,Y-.21,Y+.21,z0+.44,z0+.52,'m_palegran',.01,'')
            if k in steps:
                Yb=-ap*sc
                for i in range(2):b.box(-W*.42,W*.42,Yb-.32*(2-i)*1.0,Yb+.0,0 if i==0 else plat/3,plat/3*(i+1),'m_gran','b') if i==0 else b.box(-W*.42,W*.42,Yb-.32,Yb,plat/3,plat*2/3,'m_gran','b')
            if L==2:  # bracket cloud over each column
                b.push(Matrix.Rotation(math.pi/n,4,'Z')@Matrix.Translation((0,-R,0)))
                for i,(a,c_) in enumerate((('m_greenl',.0),('m_blue',.12),('m_greenl',.24))):bx(b,-.055,.055,-.30-.10*i,.16,zt+beam_h-.16+c_*.9,zt+beam_h-.05+c_*.9,a,.012,'')
                b.pop()
    ze=zt+beam_h-.02-(0 if L else 0)
    if double:
        a2=ap*.60;proof(b,n,Ae,ze,.78,tile,lift,.13,'m_tilegr' if tile!='m_tile' else 'm_tilel',inner=a2+.10);zu=ze+.78;R2=(a2)/math.cos(math.pi/n)
        for k in range(n):
            a=2*math.pi*(k+.5)/n-math.pi/2;b.lathe([(.09,ze-.3),(.09,zu+.62)],col,q(14,6,3),R2*math.cos(a),R2*math.sin(a))
            with b.at(0,0,0,360*k/n):
                w2=2*a2*tn;b.box(-w2/2,w2/2,-a2-.06,-a2+.06,zu+.36,zu+.70,'m_red','ew');paint(b,w2-.18,.32,-a2-.06,zu+.37,k+20);lattice(b,w2-.18,.34,zu+.01,'m_green','m_red',-a2)
        proof(b,n,Ae*.74,zu+.68,H*.85,tile,lift*.85,.13);finial(b,zu+.68+H*.85-.05,.85)
    else:proof(b,n,Ae,ze,H,tile,lift);finial(b,ze+H-.05)
    if L:   # tie beams under the roof
        for k in range(n//2):
            with b.at(0,0,0,360*k/n+(0 if n==4 else 30)):b.box(-ap*.98,ap*.98,-.07,.07,zt+beam_h-.06+.001*k,zt+beam_h+.12+.001*k,'m_red','')
    if board:
        for yy,rr_ in((-ap-.16,0),(ap-.16 if False else None,180)):
            if yy is None:continue
            b.push(Matrix.Translation((0,yy,zt-.06))@Matrix.Rotation(rad(14),4,'X'));bx(b,-.50,.50,-.03,.03,-.30,.06,'m_blackbase',.008,'');say(b,board[::-1] if len(board)>2 else board[::-1],0,-.12,.22,'m_gold','xing',-.034);b.pop()
        if L:b.push(Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((0,ap-.24,zt+.02))@Matrix.Rotation(rad(10),4,'X'));bx(b,-.45,.45,-.02,.02,-.28,.02,'m_blackbase',.006,'');say(b,board,0,-.13,.20,'m_gold','xing',-.024);b.pop()
    if bell:
        z=zt-1.95;pr=[(.60,0),(.555,.12),(.50,.40),(.455,.80),(.43,1.15),(.385,1.38),(.27,1.52),(.10,1.58),(0,1.59)];nn=q(96,24,8);T=q(26,8,4);zz=np.linspace(0,1.59,T+1);f=lambda z_:float(np.interp(z_,[p[1] for p in pr],[p[0] for p in pr]));M='m_bellm'
        def bp(i,j):
            a=2*math.pi*i/nn;zc=float(zz[j]);wv=(1-min(zc/.35,1))**1.5;s=math.cos(6*a);rr=f(zc)+.035*wv*(1+s)
            if L==2:
                rib=abs(((a*8/(2*math.pi))%1)-.5);rr+=.010*(rib>.44)*(.42<zc<1.36)
                for c in(.40,.74,.80,1.36):rr+=.012*math.exp(-((zc-c)/.022)**2)
            return (rr*math.cos(a),rr*math.sin(a),z+zc-.13*wv*max(s,-.2))
        if L==2:zz=np.array(sorted(set(np.round(np.concatenate([np.linspace(0,1.59,20),[.37,.40,.43,.71,.74,.77,.80,.83,1.33,1.36,1.39,1.48,1.55]]),3))));T=len(zz)-1
        for i in range(nn):
            for j in range(T):
                p=[bp(i,j),bp(i+1,j),bp(i+1,j+1),bp(i,j+1)];b.face(p if j<T-1 else p[:3],M,None,True)
                if j<T//2 and L==2:b.face([tuple(v*(.93 if k_<2 else 1) for k_,v in enumerate(c)) for c in p[::-1]],M,None,True)
        if L:pipe(b,[(-.10,0,z+1.56),(-.09,0,z+1.72),(0,0,z+1.80),(.09,0,z+1.72),(.10,0,z+1.56)],.04,M,q(10,5));pipe(b,[(0,0,z+1.78),(0,0,zt+beam_h)],.02,'m_blackbase',5)
@asset('pavilion_wen')
def f_pw(b):pavilion(b,6,2.15,3.05,bell=True,Ae=2.70,H=1.45,lift=.62,open_=(0,3))
@asset('pavilion_ziqing')
def f_pz(b):pavilion(b,4,2.35,2.75,'m_green',.11,2.55,1.75,.55,.30,.55,rail='wall',beam_h=.42)          # its board hangs inside, built by b_shuimu.py
@asset('pavilion_hetang')
def f_ph(b):pavilion(b,6,2.05,2.95,Ae=2.65,H=1.35,lift=.55,board='荷塘月色',tile='m_tilel',open_=(0,3))
@asset('pavilion_lvyuan')
def f_pl(b):pavilion(b,6,2.35,3.0,Ae=3.05,H=1.35,lift=.55,double=True,steps=(0,1),open_=(0,1))
@asset('pavilion_han')
def f_phn(b):
    """晗亭: only its existence and board are known; the form copies the neighbours (inferred)"""
    pavilion(b,4,2.3,2.8,'m_red',.11,2.55,1.65,.50,.30,.55,board='晗亭',open_=(0,2))
@asset('pavilion_yi')
def f_py(b):
    """一亭 by 二教: hexagonal, timber (published in one line only)"""
    pavilion(b,6,1.9,2.7,'m_wood',.09,2.45,1.25,.30,.24,.55,rail='wall',beam_h=.24,tile='m_tile',open_=(0,3))
# ================================================================ bridges (origin mid-deck, x across, y along)
def bdeck(b,Ln,W,m='m_asphalt',t=.45,top=.02,edge_='m_conc',walk=0.):
    y=Ln/2;w=W/2;b.box(-w,w,-y,y,top-t,top-.001 if L else top,edge_,'t');b.face([(-w+walk,-y,top),(w-walk,-y,top),(w-walk,y,top),(-w+walk,y,top)],m)
    if walk:
        for s in(-1,1):bx(b,min(s*w,s*(w-walk)),max(s*w,s*(w-walk)),-y,y,top,top+.14,'m_granp',.015,'b')
def rail_post(b,y0,y1,x,step,fp,fb,z=.02):
    n=max(1,round((y1-y0)/step));g=(y1-y0)/n
    for i in range(n+1):b.push(Matrix.Translation((x,y0+g*i,z))@Matrix.Rotation(math.pi/2,4,'Z'));fp(i);b.pop()
    for i in range(n):b.push(Matrix.Translation((x,y0+g*(i+.5),z))@Matrix.Rotation(math.pi/2,4,'Z'));fb(i,g);b.pop()
def rail_cream(b,y0,y1,x):
    M='m_cream'
    def fp(i):bx(b,-.17,.17,-.17,.17,0,.98,M,.012);bx(b,-.21,.21,-.21,.21,.98,1.08,M,.012,'') if L else None
    def fb(i,g):
        w=g/2-.17
        if L:b.xz(rect(-w,w,.0,.86),-.08,.08,M,[rect(-w+.14,-.07,.36,.66),rect(.07,w-.14,.36,.66)]);bx(b,-w,w,-.12,.12,.86,.96,M,.01,'ew')
        else:b.box(-w,w,-.09,.09,0,.95,M,'bew')
    rail_post(b,y0,y1,x,2.35,fp,fb)
def rail_marble(b,y0,y1,x,text=None,side=1,step=1.62):
    M='m_marblew'
    def fp(i):
        bx(b,-.11,.11,-.11,.11,0,1.02,M,.008);b.lathe([(.075,1.02),(.09,1.05),(.098,1.07),(.098,1.22),(.085,1.25),(0,1.26)] if L==2 else [(.095,1.02),(.095,1.25),(0,1.26)],M,q(18,7,4))
        if L==2:
            for k in range(8):a=math.pi*k/4;b.push(Matrix.Rotation(a,4,'Z'));b.box(-.018,.018,-.103,-.09,1.09,1.20,M,'s');b.pop()
    def fb(i,g):
        w=g/2-.11;b.box(-w,w,-.13,.13,0,.14,M,'bew') if L else None
        if L==0:b.box(-w,w,-.08,.08,0,.92,M,'bew');return
        def cloud(cx,s):
            hw=w*.40;return [(cx+u*hw,.70+v) for u,v in((-1,-.05),(-.8,-.085),(-.35,-.10),(.35,-.10),(.8,-.085),(1,-.05),(.92,.0),(1,.05),(.75,.085),(.3,.095),(-.3,.095),(-.75,.085),(-1,.05),(-.92,.0))]
        b.xz(rect(-w,w,.14,.84),-.065,.065,M,[cloud(-w*.5,1),cloud(w*.5,1)] if L==2 else [rect(-w*.88,-w*.12,.61,.79),rect(w*.12,w*.88,.61,.79)]);bx(b,-w,w,-.095,.095,.84,.95,M,.015,'ew')
        if L==2:
            b.lathe([(.05,.58),(.075,.62),(.082,.68),(.05,.74),(.045,.77),(.08,.82),(.08,.84)],M,14)
            for s in(-1,1):b.push(Matrix.Rotation(0 if s<0 else math.pi,4,'Z'));b.xz(rect(-w+.06,w-.06,.19,.53),-.071,-.065,M,[rect(-w+.085,w-.085,.215,.505)]);b.pop()
            if text and i in text:
                b.push(Matrix.Rotation(0 if side>0 else math.pi,4,'Z'));say(b,text[i],0,.36,.27,'m_redtext','kai',-.074);b.pop()
    rail_post(b,y0,y1,x,step,fp,fb)
def rail_steel(b,y0,y1,x,m='m_greypaint',z=.02):
    n=max(1,round((y1-y0)/2.0));g=(y1-y0)/n
    for i in range(n+1):b.box(x-.03,x+.03,y0+g*i-.03,y0+g*i+.03,z,z+1.05,m,'b')
    for h in(1.05,.15) if L else(1.05,):b.box(x-.035,x+.035,y0,y1,z+h-.02,z+h+.02,m,'')
    if L==2:
        for i in range(int((y1-y0)/.125)):y=y0+.0625+.125*i;b.box(x-.008,x+.008,y-.008,y+.008,z+.17,z+1.03,m,'tb')
    elif L==1:b.box(x-.012,x+.012,y0,y1,z+.5,z+.6,m,'')
def parapet(b,y0,y1,x,h=.62,w=.42):
    M='m_pebble';bx(b,x-w/2+.05,x+w/2-.05,y0,y1,0,h-.14,M,.01,'b');bx(b,x-w/2,x+w/2,y0,y1,h-.14,h,M,.02,'')
def bridge(b,Ln,W,kind,m=None,walk=0.):
    bdeck(b,Ln,W,m or 'm_asphalt',walk=walk);y=Ln/2;x=W/2-.2
    for s in(-1,1):
        if kind=='cream':rail_cream(b,-y+.17,y-.17,s*x)
        elif kind=='marble':rail_marble(b,-y+.12,y-.12,s*(x+.05))
        elif kind=='steel':rail_steel(b,-y+.05,y-.05,s*(x+.1))
        elif kind=='low':parapet(b,-y,y,s*x,.55,.36)
@asset('bridge_ermen')
def f_be(b):
    """bridge before the old gate: flat 13 m slab, low pebble-dash parapets, a red and white booth"""
    Ln,W=13.2,8.4;bdeck(b,Ln,W,'m_asphalt',.5)
    for s in(-1,1):
        parapet(b,-Ln/2,Ln/2,s*(W/2-.2),.66,.5)
        for y in(-1,1):bx(b,s*(W/2-.2)-.36,s*(W/2-.2)+.36,y*Ln/2-.36,y*Ln/2+.36,0,.86,'m_pebble',.03);bx(b,s*(W/2-.2)-.42,s*(W/2-.2)+.42,y*Ln/2-.42,y*Ln/2+.42,.86,.98,'m_pebble',.02,'') if L else None
    x,y=W/2-1.25,-Ln/2+2.2;b.box(x-.55,x+.55,y-.55,y+.55,.02,.95,'m_redpaintd','b')
    if L:
        for i in range(4):
            with b.at(x,y,0,90*i):b.xz(rect(-.55,.55,.95,2.05),-.55,-.50,'m_whitec',[rect(-.47,-.03,1.02,1.97),rect(.03,.47,1.02,1.97)]);b.face([(-.5,-.52,1.0),(.5,-.52,1.0),(.5,-.52,2.0),(-.5,-.52,2.0)],'m_glassp')
        bx(b,x-.68,x+.68,y-.68,y+.68,2.05,2.17,'m_redpaintd',.01,'')
    else:b.box(x-.6,x+.6,y-.6,y+.6,.95,2.15,'m_whitec','b')
@asset('bridge_qinghua_e')
def f_bq(b):bridge(b,25.0,14.0,'cream',walk=2.6)
def bell_shape(s,cx,z):
    h=[(-.10,.42),(-.075,.50),(-.03,.53),(0,.58)];l=[(-.30,.0),(-.235,.06),(-.17,.22),(-.12,.40)]+h;r_=[(-x,z_) for x,z_ in l[::-1][1:]];w=[(.20,-.035),(.10,.005),(0,-.05),(-.10,.005),(-.20,-.035)];return [(cx+x*s,z+y*s) for x,y in(l+r_+w)][::-1]
@asset('bridge_west')
def f_bw(b):
    """old west-gate bridge with rough granite posts, and the timber footbridges of 2019 on both sides"""
    Ln=22.;W=9.;bdeck(b,Ln,W,'m_asphalt',.55)
    for s in(-1,1):
        x=s*(W/2-.2);n=11
        for i in range(n+1):y=-Ln/2+Ln*i/n;bx(b,x-.14,x+.14,y-.14,y+.14,.02,1.18,'m_granp',.025)
        for h in(.42,.86) if L else(.86,):bx(b,x-.07,x+.07,-Ln/2,Ln/2,h-.06,h+.06,'m_granp',.012,'')
        c=s*6.3;Lf=26. if s<0 else 20.
        if L:
            k=q(int(Lf/.145),14);[b.box(c-1.5,c+1.5,-Lf/2+Lf*i/k+(.004 if L==2 else 0),-Lf/2+Lf*(i+1)/k-(.004 if L==2 else 0),-.03,.03,'m_deckred' if i%5 else 'm_deckredd','b') for i in range(k)]
        else:b.box(c-1.5,c+1.5,-Lf/2,Lf/2,-.03,.03,'m_deckred','b')
        for sx in(-1.2,1.2):b.box(c+sx-.12,c+sx+.12,-Lf/2,Lf/2,-.40,-.035,'m_greypaint','')
        for e in(-1,1):
            X=c+e*1.42;n=round(Lf/2);G='m_greypaint'
            for i in range(n+1):
                y=-Lf/2+Lf*i/n;b.push(Matrix.Translation((X,min(max(y,-Lf/2+.12),Lf/2-.12),0))@Matrix.Rotation(math.pi/2,4,'Z'))
                if L==2 and i%2==0:b.xz(rect(-.115,.115,.03,1.02),-.035,.035,G,[[(-.085,.16),(.085,.16),(.085,.84),(-.085,.84)]]);b.xz(bell_shape(.40,0,.42),-.006,.006,G);b.box(-.007,.007,-.006,.006,.64,.84,G,'')
                else:b.box(-.05,.05,-.035,.035,.03,1.02,G,'b')
                b.pop()
            for h in(.92,.14) if L else():pipe(b,[(X,-Lf/2,h),(X,Lf/2,h)],.028,G,q(10,4))
            if L==2:
                for i in range(int(Lf/.13)):y=-Lf/2+.07+.13*i;b.box(X-.007,X+.007,y-.007,y+.007,.16,.90,G,'tb')
            b.push(Matrix.Translation((X,0,1.12))@Matrix.Rotation(rad(12*e),4,'Y'));bx(b,-.17,.17,-Lf/2,Lf/2,-.03,.03,'m_wood',.008,'');b.pop()
@asset('bridge_lian')
def f_bl(b):
    """蓮橋: white marble balustrades that flare at both ends"""
    Ln,W=15.9,4.6;bdeck(b,Ln,W,'m_granpink',.45,edge_='m_marblew')
    if L==2:
        r=random.Random(2)
        for i in range(20):
            for k in range(5):bx(b,-W/2+.3+.8*k+.003,-W/2+.3+.8*(k+1)-.003,-Ln/2+Ln/20*i+.003,-Ln/2+Ln/20*(i+1)-.003,.02,.03+.0004*r.random(),r.choice(('m_granpink','m_slab','m_granp')),0)
    for s in(-1,1):
        rail_marble(b,-Ln/2+1.7,Ln/2-1.7,s*(W/2-.15),{0:'橋',1:'蓮'} if s<0 else {6:'橋',7:'蓮'},side=-1 if s<0 else 1)
        for e in(-1,1):
            b.push(Matrix.Translation((s*(W/2-.15),e*(Ln/2-1.7),0))@Matrix.Rotation(rad(-22*s*e),4,'Z'));rail_marble(b,0 if e>0 else -1.62,1.62 if e>0 else 0,0);b.pop()
@asset('bridge_wang')
def f_bg(b):
    """望橋: kinked 3 m footbridge; the railing copies 蓮橋 (assumed)"""
    Ln=21.0
    for e in(-1,1):
        b.push(Matrix.Rotation(rad(9*e),4,'Z')@Matrix.Translation((0,e*Ln/4,0)));bdeck(b,Ln/2+.5,3.0,'m_granpink',.4,.02+.006*(e>0),'m_marblew')
        for s in(-1,1):y0,y1=(-Ln/4-.217*s,Ln/4) if e>0 else (-Ln/4,Ln/4+.217*s);rail_marble(b,y0+.12*(e>0),y1-.12*(e<0),s*1.37)
        b.pop()
BR=dict(lian_e=(14.,3.0,'marble','m_granpink'),litang_w=(17.5,5.,'cream',None),litang_e=(18.2,5.,'cream',None),canal_n=(16.8,4.5,'cream',None),huiliu=(7.2,3.,'steel','m_conc'),xinlin=(11.9,5.,'cream',None),zhishan=(13.6,11.,'cream',None),zhishan_foot=(14.,3.,'low','m_conc'),jinchun_n=(21.1,9.,'cream',None),jinchun_s=(16.0,9.,'cream',None),xichun_n=(23.4,9.,'cream',None),xichun_s=(19.0,9.,'cream',None),cycle=(22.9,4.,'steel','m_asphalt'),jinchunyuan_w=(22.3,4.,'marble','m_granpink'),west_n=(21.7,4.,'steel','m_conc'),zijing_n=(19.5,6.,'cream',None),shuangqing=(15.0,8.,'cream',None),beiyuan_a=(16.0,5.,'cream',None),beiyuan_b=(16.3,3.,'steel','m_conc'),stream_a=(6.8,2.4,'low','m_conc'),stream_b=(7.9,2.4,'low','m_conc'),stream_c=(9.0,2.4,'low','m_conc'),stream_d=(8.4,2.4,'low','m_conc'),stream_e=(10.2,3.,'low','m_conc'),south=(8.,4.,'steel','m_asphalt'))
def _br(k,v):
    @asset('bridge_'+k)
    def f(b):bridge(b,v[0],v[1],v[2],v[3],walk=1.6 if v[1]>=9 else 0)
for k_,v_ in BR.items():_br(k_,v_)
# ================================================================ where they stand: name -> [(x,y,z,rot,scale)], rot = degrees the -y front is turned CCW
def _span(a,c):return (round((a[0]+c[0])/2,2),round((a[1]+c[1])/2,2),0,round(math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))-90,1),1)
AT=dict(mon_sundial=[(12.6,-184.9,0,4.5,1)],flagpole_hall=[(-17,-34,.35,3,1),(20.4,-33.7,.35,3,1)],mon_heritage=[(-7.7,-183.4,.05,4.3,1)],mon_wangguowei=[(-40,-212,0,0,1)],mon_wenyiduo=[(-45,-28,0,0,1)],mon_zhuziqing=[(-180,-25,0,-60,1)],mon_mayuehan=[(-246,101,0,90,1)],mon_wuhan=[(-427,-191,0,60,1)],mon_confucius=[(-327,-211,0,0,1)],mon_tutors=[(927,-247,0,0,1)],mon_shihuang=[(342,-103,0,0,1)],mon_heroes=[(-135,14,0,0,1)],mon_318=[(-85,18,0,0,1)],mon_lianda=[(231,168,0,0,1)],mon_ding=[(72,-224,0,0,1)],
  mon_fountain1919=[(589,-38,0,0,1)],mon_fountain1922=[(-20,125,0,0,1)],mon_angel=[(147,291,0,0,1)],mon_ren=[(78,-58,0,0,1)],mon_wu=[(82,-190,0,0,1)],mon_inkstone=[(75,95,0,0,1)],mon_drum=[(-560,-448,0,180,1)],mon_qingfen=[(-84,-232,0,0,1)],mon_changqing=[(301,-325,0,0,1)],mon_zijing=[(783,623,0,0,1)],mon_sanxia=[(-690,-420,0,180,1)],mon_renwen=[(-320,-307,0,0,1)],mon_1923=[(-348,-229,0,0,1)],mon_hushu=[(-236,-372,0,0,1)],mon_1948=[(27,-40,0,0,1)],mon_friend=[(211,181,0,0,1)],mon_shinian=[(693,-433,0,0,1)],mon_sanyuan=[(-65,75,0,0,1)],mon_yuanzhu=[(214,-50,0,0,1)],mon_lingbi=[(690,-72,0,0,1)],mon_guanhetai=[(-318,-227,0,0,1)],mon_shijilin=[(712,492,0,0,1)],mon_muxiao=[(-60,-2,0,0,1)],mon_boshihou=[(-330,-250,0,0,1)],
  mon_hua=[(-425,30,0,0,1)],mon_orbit=[(-418,38,0,0,1)],mon_horizon=[(-432,40,0,0,1)],mon_wujin=[(-478,-420,0,180,1)],mon_water=[(-352,-215,0,-90,1)],mon_xieshou=[(-125,-680,0,0,1)],mon_moonlight=[(-150,-560,0,90,1)],mon_yizhi=[(-90,-300,0,0,1)],mon_wanwu=[(330,-20,0,90,1)],mon_memory=[(140,280,0,0,1)],
  mon_star=[(735,-320,0,-90,1)],mon_ningju=[(737,-345,0,-90,1)],mon_dongliang=[(560,-420,0,0,1)],mon_graduation=[(640,-18,0,0,1)],mon_fenjin=[(660,-18,0,0,1)],mon_xingjian=[(650,455,0,0,1)],
  mon_wheel=[(958,-236,0,0,1)],mon_lotus=[(992,-242,-.4,0,1)],mon_energy=[(930,-190,0,0,1)],mon_bamboo=[(1030,-190,0,0,1)],mon_houyi=[(1012,-232,0,0,1)],mon_rider=[(1024,-210,0,0,1)],mon_rings=[(910,-150,0,0,1)],mon_screen=[(1030,-160,0,90,1)],mon_magnet=[(930,-160,0,90,1)],mon_rooster=[(915,-175,0,0,1)],mon_twoface=[(1035,-140,0,0,1)],mon_doors=[(910,-130,0,0,1)],mon_dna=[(1040,-245,0,0,1)],
  mon_graduate_seated=[(642,658,0,0,1)],mon_journey=[(680,652,0,0,1)],mon_balance=[(663,636,0,0,1)],mon_flame=[(713,625,0,0,1)],mon_infinity=[(736,629,0,0,1)],mon_dolphins=[(731,674,0,0,1)],mon_fish=[(655,664,0,0,1)],mon_inner=[(700,640,0,0,1)],mon_openspace=[(690,668,0,0,1)],mon_window=[(715,650,0,0,1)],mon_hemingway=[(750,650,0,0,1)],mon_relay=[(628,640,0,0,1)],mon_sky=[(668,672,0,0,1)],mon_zhanru=[(752,672,0,0,1)],mon_thought=[(700,680,0,0,1)],mon_horse=[(620,625,0,0,1)],mon_tricycle=[(605,640,0,0,1)],mon_world=[(765,640,0,0,1)],mon_holes=[(590,620,0,0,1)],mon_timetraveller=[(640,590,0,0,1)],
  pavilion_wen=[(-51,-15,0,0,1)],pavilion_ziqing=[(-85,-33,0,-90,1)],pavilion_hetang=[(-331,-164,0,0,1)],pavilion_lvyuan=[(-520,-380,0,0,1)],pavilion_yi=[(229,-73,0,0,1)],
  bridge_ermen=[_span((2.2,-325.4),(2.8,-338.4))],bridge_qinghua_e=[_span((142,-303),(167,-304))],bridge_west=[_span((-590,-432),(-568,-431))],bridge_lian=[_span((-316.5,-231.4),(-308.7,-245.2))],bridge_wang=[_span((-489,-265),(-470,-274))],bridge_lian_e=[_span((-299,-248),(-285,-248))],bridge_litang_w=[_span((-41.3,43.1),(-39.9,25.7))],bridge_litang_e=[_span((31.8,47.6),(32.5,29.4))],bridge_canal_n=[_span((117.8,49.4),(118.3,32.6))],bridge_huiliu=[_span((171.5,33.2),(178.5,34.9))],bridge_xinlin=[_span((188.4,124.3),(200.1,121.9))],
  bridge_zhishan=[_span((185.5,268.9),(171.9,267.9))],bridge_zhishan_foot=[_span((172,263),(186,264))],bridge_jinchun_n=[_span((-491.3,-42.7),(-492.6,-21.6))],bridge_jinchun_s=[_span((-464,-449.8),(-465.5,-433.9))],bridge_xichun_n=[_span((-226.7,2.1),(-223.3,25.3))],bridge_xichun_s=[_span((-214,-437.9),(-215.2,-418.9))],bridge_cycle=[_span((-401,-2.2),(-400.2,-25.1))],bridge_jinchunyuan_w=[_span((-431,-122.8),(-426,-144.5))],bridge_west_n=[_span((-603.5,-226),(-581.9,-223.6))],bridge_zijing_n=[_span((.2,752.6),(19.6,754.4))],bridge_shuangqing=[_span((159.5,946.7),(147,955))],bridge_beiyuan_a=[_span((73.9,453.6),(88,461.2))],bridge_beiyuan_b=[_span((70.8,457.9),(84.9,466))],
  bridge_stream_a=[_span((-109.5,-205.7),(-109.8,-198.9))],bridge_stream_b=[_span((-67.1,-180),(-60,-183.4))],bridge_stream_c=[_span((-67.5,-40.7),(-75.9,-44))],bridge_stream_d=[_span((-195.8,-246.8),(-187.5,-245.7))],bridge_stream_e=[_span((-291.3,-338.9),(-297,-330.4))],bridge_south=[(-89,-945,0,0,1),(-90,-968,0,0,1),(-91,-991,0,0,1)])
# positions read from a geotag, OSM or the satellite picture; every other place is a guess inside the right lawn, and most headings are guesses
AT_SURE=set('mon_sundial flagpole_hall mon_heritage mon_zhuziqing mon_mayuehan mon_wuhan mon_confucius mon_tutors mon_shihuang mon_heroes mon_318 mon_lianda mon_ding mon_fountain1919 mon_angel mon_ren mon_wu mon_drum mon_qingfen mon_changqing mon_zijing mon_sanxia mon_renwen mon_1923 mon_hushu mon_1948 mon_friend mon_shinian mon_sanyuan mon_xieshou mon_lotus pavilion_wen pavilion_ziqing pavilion_hetang pavilion_yi'.split())|{k for k in AT if k.startswith('bridge_')}
# ---------------------------------------------------------------- preview line-up
# sculpted pieces (sckit.py, sc_*.py) replace the primitive ones: data/sculpt/<asset>.npz
def _sculpts():
    import sckit,sc_tone
    def one(n,lod):o=sckit.load(n,lod);sc_tone.soften(o,n);return o
    for n in open(ROOT+'/data/sculpt/accepted.txt').read().split():ASSETS[n]=lambda lod=2,n=n:one(n,lod)
_sculpts()
def build():
    only=os.environ.get('A_ONLY');lod=int(os.environ.get('A_LOD',2));gap=float(os.environ.get('A_GAP',2));rz=float(os.environ.get('A_ROT',0));O=[];x=0;import time
    N=[n for n in ASSETS if not only or any(n==p or (p.endswith('*') and n.startswith(p[:-1])) for p in only.split(','))]
    for n in N:
        t=time.time()
        try:o=ASSETS[n](lod)
        except Exception:
            import traceback;print('FAILED',n);traceback.print_exc();continue
        me=o.data;v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0)
        if len(N)>1:o.location.x=x-lo[0];x+=hi[0]-lo[0]+gap
        o.rotation_euler.z=rad(rz);print('STAT',n,'lod',lod,'tris',tris(me),'box',lo.round(2).tolist(),hi.round(2).tolist(),'at',round(o.location.x,2),round(time.time()-t,1),'s',flush=True);O.append(o)
    return O
