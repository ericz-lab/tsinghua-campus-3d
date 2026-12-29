"""Tall roadside trees of the campus, one model per species: poplar 毛白杨, poplar_ca 加杨, plane 法桐, paulownia 泡桐, elm 榆.
ASSETS[name](lod): 2 real leaves, 1 alpha cards (tex/leaf_<kind>.png, material card_<kind>), 0 the same cards, far fewer and larger.
Bark: tex/tpbark_<kind>_{c.jpg,n.png,r.jpg}; one turn of the trunk is one u period, BARK[kind] gives the metres of one v period.
TREES_TEX=1 (or TREES_TEX=kind,kind) paints bark and leaf cards again."""
import bpy,math,os,time
import numpy as np
import kit,plants
from kit import PLAIN,SIZE,TEX
from plants import unit,rnd_unit,grow,sample,Z,Fbm,tint,patchy,leaves,along,_blur_noise
KINDS=('poplar','poplar_ca','plane','paulownia','elm')
# kind: (trunk circumference in metres = one u period, metres of one v period, v range used by limbs or None when the texture tiles in v)
BARK=dict(poplar=(1.8,12.,(.50,.93)),poplar_ca=(1.8,3.6,None),plane=(1.8,8.,(.62,.95)),paulownia=(1.5,3.,None),elm=(1.9,3.8,None))
for _k,_b in BARK.items():SIZE['tpbark_'+_k]=_b[1]
# linear base colour, roughness, translucent share
LEAF=dict(leaf_poplar=((.112,.196,.066),.36,.54),leaf_poplar_ca=((.100,.188,.062),.32,.54),leaf_plane=((.118,.200,.050),.50,.50),leaf_paulownia=((.112,.180,.050),.62,.48),leaf_elm=((.092,.162,.040),.48,.48))
UNDER=dict(leaf_poplar=(.215,.255,.185),leaf_plane=(.135,.190,.075),leaf_paulownia=(.150,.205,.090),leaf_poplar_ca=(.080,.135,.050),leaf_elm=(.095,.150,.050))   # colour of the lower side
plants.LEAF.update(LEAF)
for _k,(_c,_r,_t) in LEAF.items():PLAIN[_k]=(_c,_r,0)
PLAIN['fruit_plane']=((.105,.150,.042),.85,0);PLAIN['fruit_paulownia']=((.150,.175,.060),.6,0)
def leaf_mat(name):
    """plants.leaf_mat with a paler lower side"""
    if name in kit._m:return kit._m[name]
    m=plants.leaf_mat(name);nt=m.node_tree;nt.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.5;tv=next(n for n in nt.nodes if n.type=='VECT_MATH');tv.inputs[1].default_value=(1.30,1.50,.85) if 'poplar' in name else (1.55,1.62,.75);hs=next(n for n in nt.nodes if n.type=='HUE_SAT');g=nt.nodes.new('ShaderNodeNewGeometry');x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';b=nt.nodes['Principled BSDF']
    x.inputs[7].default_value=(*UNDER[name],1);nt.links.new(g.outputs['Backfacing'],x.inputs[0]);nt.links.new(hs.outputs[0],x.inputs[6]);nt.links.new(x.outputs[2],b.inputs['Base Color']);return m
# ================================================================== bark
def nz(h,w,sv,su,rng):
    """periodic gaussian noise on an h x w grid"""
    fy=np.fft.fftfreq(h)[:,None];fx=np.fft.rfftfreq(w)[None];k=np.exp(-2*math.pi**2*((fx*su)**2+(fy*sv)**2));a=np.fft.irfft2(np.fft.rfft2(rng.standard_normal((h,w)))*k,s=(h,w));return ((a-a.mean())/a.std()).astype(np.float32)
def worley(h,w,cu,cv,rng,wu,wv,spread=.42):
    """stretched cells: distance to nearest and second nearest seed, id of the nearest; periodic both ways"""
    j=(np.stack(np.meshgrid(np.arange(cu),np.arange(cv)),-1).reshape(-1,2)+.5+rng.uniform(-spread,spread,(cu*cv,2)))/[cu,cv]
    U=(np.arange(w)+.5)[None]/w+wu;V=(np.arange(h)+.5)[:,None]/h+wv;F1=np.full((h,w),9.,np.float32);F2=F1.copy();I=np.zeros((h,w),np.int32);u0=(np.arange(w)+.5)/w;v0=(np.arange(h)+.5)/h
    for k,p in enumerate(j):
        ix=np.where(np.abs((u0-p[0]+.5)%1-.5)<2.6/cu+.06)[0];iy=np.where(np.abs((v0-p[1]+.5)%1-.5)<2.6/cv+.06)[0];q=np.ix_(iy,ix)
        du=((U[q]-p[0]+.5)%1-.5)*cu;dv=((V[q]-p[1]+.5)%1-.5)*cv;d=np.sqrt(du*du+dv*dv);f1,f2=F1[q],F2[q];m=d<f1;F2[q]=np.where(m,f1,np.minimum(f2,d));F1[q]=np.where(m,d,f1);i=I[q];i[m]=k;I[q]=i
    return F1,F2,I,j
def save_bark(kind,c,h,strength,rough,half=True):
    """c in sRGB 0..1 with row 0 at the top of the picture, h height field"""
    if half:h=(h[::2,::2]+h[1::2,::2]+h[::2,1::2]+h[1::2,1::2])/4;strength*=.5
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*strength;N=np.stack([-dx,-dy,np.ones_like(h)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    N=np.round(N*63)/63;plants._save(TEX+f'tpbark_{kind}_c.jpg',c,90);plants._save(TEX+f'tpbark_{kind}_n.png',N*.5+.5);plants._save(TEX+f'tpbark_{kind}_r.jpg',np.repeat(rough[::4,::4,None],3,-1))
def ramp(t,*stops):
    x=[s[0] for s in stops];return np.stack([np.interp(t,x,[s[1][i] for s in stops]) for i in range(3)],-1).astype(np.float32)
def furrows(kind,seed,h,w,cu,cv,lo,mid,hi,plate,strength,fib=.10,wander=.012,deep=1.,moss=.25,warm=.018):
    """interlacing long ridges with dark furrows between them"""
    rng=np.random.default_rng(seed);wu=nz(h,w,60,26,rng)*wander+nz(h,w,18,6,rng)*wander*.45;wv=nz(h,w,60,30,rng)*.02;F1,F2,I,_=worley(h,w,cu,cv,rng,wu,wv);cr=np.clip((F2-F1)/plate,0,1);rd=cr**.6
    f=nz(h,w,14,1.2,rng);m=nz(h,w,26,7,rng);fine=nz(h,w,1.4,1.,rng);cross=np.clip(np.abs(nz(h,w,5,11,rng))/.12,0,1);tone=rng.normal(0,1,cu*cv)[I]
    H=rd*deep*(1-.12*(1-cross)*cr)+fib*f*rd+.08*m+.03*fine;t=np.clip(H*.8+.05*tone,0,1.1);c=ramp(t,(0,lo),(.42,mid),(.95,hi));c*=(1+.07*f+.05*fine+.07*nz(h,w,120,80,rng))[...,None];c*=1+np.array([1,.2,-1])*warm*nz(h,w,70,50,rng)[...,None]
    g=np.clip(nz(h,w,80,40,rng)-1.,0,1)[...,None]*moss;c=c*(1-g)+np.array([.40,.42,.30])*g;save_bark(kind,c,H,strength,.95-.12*cr)
def stamp(A,rows,cols,x,y,fn,rx,ry,mode=np.maximum):
    """fn(dx,dy) in pixels around (x,y), wrapped horizontally"""
    h,w=A.shape;iy=np.arange(max(0,int(y-ry)),min(h,int(y+ry)+1));ix=np.arange(int(x-rx),int(x+rx)+1)
    if len(iy)==0:return
    v=fn(ix[None]-x,iy[:,None]-y);q=np.ix_(iy,ix%w);A[q]=mode(A[q],v)
def bark_poplar(seed=3,h=4096,w=1024):
    """毛白杨, 12 m of trunk: rough dark foot, then chalky grey-white with rows of black diamond lenticels, dark rings and eye-shaped branch scars. Row 0 = top"""
    rng=np.random.default_rng(seed);mu=w/1.8;mv=h/12.;z=(h-.5-np.arange(h))/mv;zz=z[:,None]*np.ones((1,w));D=np.zeros((h,w),np.float32)
    # diamonds: small rhombs, many of them joined into short horizontal bars, in loose rows; denser and longer low down
    n=5200;zc=12*rng.random(n)**1.12;zc=zc+np.where(rng.random(n)<.6,np.round(zc/.085)*.085+rng.normal(0,.012,n)-zc,0)
    for q in zc:
        lowf=math.exp(-q/3.2);bar=rng.random()<.50+.30*lowf;a=(min(rng.lognormal(-3.62,.55),.10) if bar else rng.uniform(.007,.016))*(1+.6*lowf)*mu;b=(rng.uniform(.0045,.0085) if bar else rng.uniform(.009,.018))*(1+.5*lowf)*mv;x=rng.uniform(0,w);p=rng.uniform(.75,1.25);t=rng.normal(0,.06)
        stamp(D,0,0,x,h-q*mv,lambda dx,dy:np.clip((1.05-(np.abs(dx)/a)**p-np.abs(dy-dx*t)/b)*2.2,0,1),a*1.3+2,b*1.3+2)
    # branch scars: a dark arched brow over an oval eye, with a dark ring that runs round part of the trunk
    S=np.zeros((h,w),np.float32);E=np.zeros((h,w),np.float32)
    for q in np.concatenate([np.arange(1.6,12,.62)+rng.uniform(-.2,.2,17)]):
        for _ in range(rng.integers(1,3)):
            x=rng.uniform(0,w);a=rng.uniform(.045,.09)*mu;b=rng.uniform(.025,.045)*mv;y=h-q*mv
            stamp(E,0,0,x,y,lambda dx,dy:np.clip((1-np.sqrt((dx/a)**2+(dy/b)**2))*4,0,1)*(.55+.45*np.cos(np.sqrt((dx/a)**2+(dy/b)**2)*9)),a+2,b+2)
            stamp(S,0,0,x,y,lambda dx,dy:np.clip(1.3-np.abs(dy+b*1.25-np.sqrt(1+(dx/a)**2)*b*.45+b*.45)/(.020*mv*np.clip(1.15-np.abs(dx)/a/2.6,0,1)+.4),0,1)*(np.abs(dx)<a*2.8),a*2.9,b*5)
    # dark collars: short stacks of cracked bark, straight across, fading out round the trunk
    tex_=np.clip(nz(h,w,2.6,16,rng)*.9+.75,0,1);edge=nz(h,w,5,14,rng)
    for q,o in((2.55,1.),(3.3,.6),(4.2,.9),(5.5,.5),(6.5,.8),(8.1,.6),(9.7,.7),(11.,.5)):
        x=rng.uniform(0,w);y=h-q*mv;L=rng.uniform(.16,.42)*w;th=rng.uniform(.03,.085)*mv*(1.5 if q<4.5 else 1);sl=rng.normal(0,.04);dx=(np.arange(w)-x+w/2)%w-w/2;k=np.clip(1.4-np.abs(dx)/L,0,1);d=(np.abs(np.arange(h)[:,None]-y-dx[None]*sl)+edge*2.6)/(th*k**.5+.01)[None];S=np.maximum(S,np.clip((1.05-d)*3,0,1)*np.clip(k*2,0,1)*tex_*o)
    # rough foot: long furrows, white skin left as flecks
    F1,F2,I,_=worley(h,w,20,52,rng,nz(h,w,50,22,rng)*.014,nz(h,w,50,22,rng)*.004);cr=np.clip((F2-F1)/.5,0,1);blot=nz(h,w,26,40,rng)*.55+nz(h,w,9,16,rng)*.5
    foot=np.clip((2.9-zz)*.75+blot*.60+.1,0,1);foot=np.maximum(foot,np.clip((6.0-zz)*.30+blot*.85-.62,0,1)*.92);foot=np.maximum(foot,np.clip(blot*.8-1.35,0,1)*np.clip((8-zz)/5,0,1)*.9)
    fine=nz(h,w,1.2,1.2,rng);hor=nz(h,w,1.6,16,rng);big=nz(h,w,120,60,rng);base=ramp(np.clip(.5+.22*big+.10*hor,0,1),(0,(.585,.595,.530)),(.5,(.700,.700,.650)),(1,(.790,.785,.745)));base*=(1+.035*fine+.05*hor)[...,None]
    hi=np.clip((zz-9)/3,0,1)[...,None];base=base*(1-hi)+base*np.array([.93,.97,.90])*hi
    dk=np.array([.135,.125,.110])*(1+.25*nz(h,w,3,3,rng))[...,None];rough=ramp(np.clip(cr**.7+.1*nz(h,w,12,2,rng),0,1),(0,(.105,.098,.088)),(.5,(.24,.228,.205)),(1,(.40,.39,.355)))
    c=base;c=c*(1-foot[...,None])+rough*foot[...,None];M=np.maximum(np.maximum(D*(1-.45*foot),S*.92),E*.85)[...,None];c=c*(1-M)+dk*M
    # white flecks on the dark foot
    W=np.zeros((h,w),np.float32)
    for _ in range(3400):
        q=rng.uniform(.25,5.5);a=min(rng.lognormal(-3.7,.55),.10)*mu;b=rng.uniform(.004,.011)*mv;stamp(W,0,0,rng.uniform(0,w),h-q*mv,lambda dx,dy:np.clip((1.05-np.abs(dx)/a-np.abs(dy)/b)*2.5,0,1),a+2,b+2)
    W=(W*foot*(1-D))[...,None]*.85;c=c*(1-W)+base*W
    H=.55*foot*cr**.6-.35*foot+.26*D+.30*S-.25*E+.05*hor+.03*fine;save_bark('poplar',c,H,7.,.86+.08*foot-.05*D)
def bark_plane(seed=6,h=2730,w=1024):
    """法桐, 8 m of trunk: small dark blocks low down, flaking higher up into the grey-olive-cream camouflage. Row 0 = top"""
    h=2728;rng=np.random.default_rng(seed);mv=h/8.;z=(h-.5-np.arange(h))/mv;zz=z[:,None]*np.ones((1,w));fine=nz(h,w,1.2,1.2,rng);mid=nz(h,w,7,6,rng);big=nz(h,w,90,60,rng)
    lay=[];H=np.zeros((h,w),np.float32)
    # stacked skins: old brown-grey on top, olive under it, cream freshest and deepest; every skin has rounded holes with a crisp edge
    def holes(sv,su,th,k=14.):
        g=nz(h,w,sv,su,rng)*.8+nz(h,w,sv*.42,su*.42,rng)*.5;return np.clip((g-th)*k,0,1)
    cream=ramp(np.clip(.5+.22*mid+.25*big,0,1),(0,(.655,.640,.545)),(.5,(.735,.715,.625)),(1,(.800,.785,.710)));ol=ramp(np.clip(.5+.25*mid+.2*big,0,1),(0,(.520,.520,.430)),(1,(.625,.618,.525)));gr=ramp(np.clip(.5+.3*mid,0,1),(0,(.445,.425,.372)),(1,(.560,.538,.478)))
    br=ramp(np.clip(.5+.25*mid,0,1),(0,(.350,.315,.262)),(1,(.455,.415,.350)))
    a=holes(34,30,-.15);d=holes(24,21,.98);c=cream.copy();H+=0
    for m,col in((1-a,ol),(1-holes(30,27,-.52),gr),(d,br)):
        m=m[...,None];ed=np.clip(1-np.abs(m[...,0]-.5)*2,0,1);c=c*(1-m)+col*m;H+=.30*m[...,0];c*=(1-.24*ed)[...,None]
    sp=np.clip(nz(h,w,2.2,2.2,rng)-1.75,0,1)[...,None]*.55;c=c*(1-sp)+np.array([.33,.29,.22])*sp
    # the dark foot: small squarish plates
    F1,F2,I,_=worley(h,w,34,92,rng,nz(h,w,14,10,rng)*.010+nz(h,w,4,3,rng)*.004,nz(h,w,14,10,rng)*.004+nz(h,w,4,3,rng)*.0012,.5);cr=np.clip((F2-F1)/(.42+.16*mid),0,1);cr=cr*np.clip(.72+.35*nz(h,w,10,3,rng),.2,1);tone=rng.normal(0,1,34*92)[I];blk=ramp(np.clip(cr**.7*.8+.10*tone+.06*mid,0,1),(0,(.130,.110,.088)),(.45,(.300,.258,.205)),(1,(.450,.400,.330)))
    e=np.clip((4.1-zz)*.60+nz(h,w,46,34,rng)*.60+nz(h,w,14,12,rng)*.30,-1,1);k=np.clip(e*7+.5,0,1);ed=np.clip(1-np.abs(k-.5)*2,0,1)
    c=c*(1-k[...,None])+blk*k[...,None];c*=(1-.35*ed)[...,None];H=H*(1-k)+k*(.45+.55*cr**.6+.05*tone);c*=(1+.045*fine+.05*nz(h,w,60,60,rng))[...,None];save_bark('plane',c,H+.02*fine,6.,.80+.12*k)
def bark_all(which):
    for k in which:
        t=time.time()
        if k=='poplar':bark_poplar()
        elif k=='plane':bark_plane()
        elif k=='paulownia':furrows('paulownia',8,1704,1024,25,9,(.225,.200,.165),(.395,.365,.310),(.545,.520,.455),.42,6.,fib=.07,wander=.013,deep=.8,moss=.45)
        elif k=='poplar_ca':furrows('poplar_ca',12,2048,1024,27,6,(.092,.080,.067),(.275,.243,.205),(.430,.392,.340),.50,9.,wander=.0075)
        elif k=='elm':furrows('elm',15,2048,1024,16,8,(.105,.092,.078),(.270,.243,.208),(.440,.408,.355),.60,11.,fib=.12,wander=.020,deep=1.15,moss=.35)
        print('LINE bark',k,round(time.time()-t,1),'s',flush=True)
# ================================================================== wood
def tub(ms,P,R,sides,kind,trunk=False,tweak=None,s0=0.,v0=0.):
    """tapered tubes with bark mapped in turns (trunk) or mirrored strips (limbs), so no seam shows"""
    n,M=R.shape
    if n==0:return
    L=plants._LOD
    if L is not None:
        if not trunk:
            k=R.max(1)>L['rmin'];P,R=P[k],R[k];n=len(P)
            if n==0:return
        q=np.unique(np.linspace(0,M-1,min(M,L['Mt'] if trunk else L['Ml'])).astype(int));P,R=P[:,q],R[:,q];M=len(q);sides=L['st'] if trunk else (L['sl'] if R.max()>.05 else 3)
    T=np.empty_like(P);T[:,1:-1]=P[:,2:]-P[:,:-2];T[:,0]=P[:,1]-P[:,0];T[:,-1]=P[:,-1]-P[:,-2];T=unit(T);C=np.einsum('nmi,nmj->nij',T,T);_,e=np.linalg.eigh(C);ref=e[:,:,0][:,None,:];X=unit(ref-(ref*T).sum(-1,keepdims=True)*T);Y=np.cross(T,X)
    S=sides+1;a=np.arange(S)/sides*2*math.pi;r=R[:,:,None]*np.ones(S);seg=np.concatenate([np.zeros((n,1)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)],1)+s0
    if tweak is not None:r=tweak(P,r,np.broadcast_to(a,r.shape))
    V=P[:,:,None]+X[:,:,None]*(np.cos(a)[None,None,:,None]*r[...,None])+Y[:,:,None]*(np.sin(a)[None,None,:,None]*r[...,None]);U,VL,lim=BARK[kind];uv=np.empty((n,M,S,2));j=np.arange(n)
    if trunk:
        q=seg/VL+v0
        if lim:q=np.where(q>lim[1],lim[1]-(lim[1]-lim[0])*np.abs(((q-lim[1])/(lim[1]-lim[0])+1)%2-1),q)   # the painted foot must not come back higher up
        uv[...,0]=a/(2*math.pi);uv[...,1]=q[:,:,None]
    else:
        uv[...,0]=((j*.37)%1)[:,None,None]+(1-np.abs(a/math.pi-1))*(np.maximum(R.max(1),.012)*math.pi/U)[:,None,None]
        if lim is None:uv[...,1]=(seg/VL+(j*.61%1)[:,None])[:,:,None]
        else:t=(seg/VL+(j*.61)[:,None])/(lim[1]-lim[0]);uv[...,1]=(lim[0]+(lim[1]-lim[0])*np.abs(t%2-1))[:,:,None]
    k=np.arange(sides);q=np.arange(M-1)[:,None];A=np.arange(n)[:,None,None]*(M*S)+q*S+k;F=np.stack([np.stack([A,A+1,A+S+1],-1),np.stack([A,A+S+1,A+S],-1)],-2).reshape(-1,3);ms.add(V.reshape(-1,3),F,'tpbark_'+kind,None,uv.reshape(-1,2),True)
def foot(rng,h,amt,lob,knots=()):
    fl=plants.flare(rng,h,amt,lob)
    def f(P,r,a):
        q=fl(P,r,a)
        for z,az,s,am in knots:d=(a-az+math.pi)%(2*math.pi)-math.pi;q=q+am*np.exp(-((P[...,2]-z)[...,None]**2+(r*d)**2)/s**2)
        return q
    return f
def skin(ms,sk,rng,kind,fl,split=.5,v0=0.,rmin=.0062):
    """bark over the whole skeleton; the trunk chain is split where it gets thin"""
    G={}
    for q,c in enumerate(plants.chains(sk)):
        if q>0 and sk.par[c[0]]>=0:c=[sk.par[c[0]]]+c
        p=sk.p[c];r=sk.r[c].copy()
        if len(r)>4:r[1:-1]=np.convolve(r,[.25,.5,.25],'valid')
        parts=[(p,r,q==0,q>0)]
        if q==0:
            k=int(np.argmax(r<split*r[0])) or len(r)-1;k=max(k,3);parts=[(p[:k+1],r[:k+1],True,False)]+([(p[k:],r[k:],False,False)] if len(r)-k>2 else [])
        for p,r,tr,col in parts:
            r=r.copy()
            if col:k=min(2,len(r)-1);r[:k]=np.minimum(r[:k],r[k]*1.22);r[0]*=.45
            if not tr:r[-1]*=.35
            rm=r.max()
            if rm<rmin:continue
            l=np.linalg.norm(np.diff(p,axis=0),axis=1);s=np.concatenate([[0],l.cumsum()])
            if tr:sd=26;M=max(10,min(110,int(s[-1]/.11)))
            else:
                sd=14 if rm>.12 else 10 if rm>.07 else 7 if rm>.035 else 5 if rm>.014 else 3;ds=.20 if rm>.08 else .30 if rm>.03 else .40 if rm>.012 else .6;M=max(3,int(np.ceil(s[-1]/ds))+1);M=min([m for m in(3,4,5,6,8,10,13,17,22,28,36,48,64) if m>=M] or [64])
            t=np.linspace(0,s[-1],M);G.setdefault((sd,M,tr),[]).append(np.column_stack([np.interp(t,s,p[:,i]) for i in range(3)]+[np.interp(t,s,r)]))
    for (sd,M,tr),L in sorted(G.items(),key=lambda x:-x[0][0]):a=np.stack(L);tub(ms,a[...,:3],a[...,3],sd,kind,tr,fl if tr else None,v0=v0)
def skeleton(rng,kind,H,R,rt,zf,D,top,lean,sweep,limbs,crown,att,zlow,tip=.0048,upw=.1,inertia=.55,jitter=.2,dk=.58,di=4.2,smooth=4,cut=None,clean=0.,small=45,sway=.5):
    """trunk to height 'top', explicit main limbs, crown filled by space colonisation. limbs: list of (z, azimuth, elevation, length, bare share, upward pull)"""
    sk=plants.Skel();ph=rng.uniform(0,6.28,3);az=rng.uniform(0,6.28);l=np.array([math.cos(az),math.sin(az)]);s=np.array([-l[1],l[0]])
    def ax(z):
        z0=max(z,0);q=l*(lean*z0+sweep*math.sin(math.pi*min(z0/max(top,1),1)))+s*.35*sweep*math.sin(z0*.5+ph[0])*min(z0/3,1);return np.array([q[0],q[1],z])
    zs=np.arange(-.25,top+.01,D);sk.chain([ax(z) for z in zs],-1);nt=len(zs);block=[i for i in range(nt) if zs[i]<zf-.3]
    for z,a,el,L,bare,pull in limbs:
        n0=int(np.clip(round((z+.25)/D),1,nt-1));d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]);M=max(3,int(L/D));w=rng.uniform(0,6.28);sd=np.array([-math.sin(a),math.cos(a),0]);P=grow(sk.p[n0][None],d[None],L,M+1,rng,trop=lambda t:Z*pull+sd*sway*math.cos(w+t*6),wander=.20)[0];e=len(sk.p);sk.chain(P[1:],n0);block+=range(e,e+int(M*bare))
    cen=np.append(ax(crown[0])[:2],crown[0]);rad=np.array(crown[1:4]);c,r=plants.lobes(rng,crown[4],cen,rad,crown[5],crown[6:8]);A,_=plants.in_lobes(rng,c,r,att[0],.8,.7);A=np.concatenate([A,cen+rnd_unit(rng,att[1])*rng.random((att[1],1))**.5*rad*.8]);A=A[(A[:,2]>zlow+1.2*rng.random(len(A)))&(A[:,2]<H)]
    if cut is not None:A=A[cut(A-np.append(cen[:2],0))]
    plants.colonise(sk,A,rng,D=D,di=di,dk=dk,inertia=inertia,jitter=jitter,trop=(lambda p:np.array([0,0,upw])) if not callable(upw) else (lambda p:upw(p-cen)),start=max(0,len(block)and int(zf/D)-1),block=block)
    if clean:plants.prune(sk,lambda i,q,t:sk.p[q][2]<zf+clean and t<small)
    plants.radii(sk,tip,rt);plants.smooth_nodes(sk,smooth);return sk,cen,rad
WOOD={}
def leafy(ms,sk,rng,kind,n,rmax,cen,rad,L,trop,mix,inner,r0,M=4,wander=.25,gap=0.,gs=2.6,pw=.8,show=.30,zmin=0.,lowp=30):
    """thin leaf-bearing twigs; gap opens holes in the crown so that sky shows between the masses"""
    cl=Fbm(rng,gs,2);out=lambda p:unit((p-cen)*[1,1,.6]);wt=lambda p:(p[:,2]>zmin)*np.clip(np.linalg.norm((p-cen)/rad,axis=1)-inner,.03,1)**1.3*(np.clip(.65+cl(p)*gap,.04,1.5) if gap else 1);o,pd,_=plants.twig_sites(sk,rng,n,rmax,wt,pw);a,b,c,u=mix
    P=grow(o,unit(pd*a+out(o)*b+rnd_unit(rng,n)*c+Z*u),rng.uniform(*L,n),M,rng,trop=trop,wander=wander);k=(rng.random(n)<np.where(o[:,2]<np.percentile(o[:,2],lowp),1.,show));q=[0,1,M-1];WOOD[ms.name]=[ms.tris(),int(k.sum())];tub(ms,P[k][:,q],np.linspace(r0,r0*.35,M)[q]*np.ones((k.sum(),1)),3,kind);return P,out
def spread(P,rng,want):
    """'want' leaves over all twigs"""
    x=want/len(P);K=max(4,int(math.ceil(x/.96)));return along(P,rng,K,live=min(1,x/K))
# ================================================================== leaf outlines: (along, right, up)
def outline(R,tip=True):
    """fan from the leaf base over the right-hand outline R, mirrored; both halves fold up from the midrib"""
    k=len(R);V=[(0,0,0)]+list(R)+[(1,0,-.03)]+[(a,-b,c) for a,b,c in R[::-1]];n=len(V);return np.array(V,float),np.array([[0,i,i+1] for i in range(1,n-1)])
DELTA=(np.array([[0,0,0],[.20,.52,.07],[1,0,-.02],[.20,-.52,.07]]),np.array([[0,1,2],[0,2,3]]))
DELTAHI=outline([(-.01,.24,.03),(.12,.48,.07),(.30,.47,.07),(.62,.22,.03)])
PLANE=outline([(.02,.40,.05),(.24,.27,.04),(.54,.62,.02),(.52,.24,.05)])
PLANEHI=outline([(-.10,.20,.03),(.04,.50,.03),(.20,.30,.05),(.34,.58,.04),(.60,.66,.0),(.54,.40,.05),(.52,.23,.06),(.76,.20,.03)])
HEART=outline([(-.14,.20,.05),(.06,.45,.09),(.36,.45,.08),(.70,.20,.03)])
ELMHI=outline([(.12,.30,.05),(.38,.50,.08),(.72,.34,.05)])
def octa(ms,c,r,mat,col,sq=1.):
    """little solid balls"""
    T=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,sq],[0,0,-sq]],float);F=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4],[1,0,5],[2,1,5],[3,2,5],[0,3,5]]);n=len(c)
    if plants._LOD is None:ms.add((c[:,None]+T[None]*np.broadcast_to(r,(n,))[:,None,None]).reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*6).reshape(-1,3),mat,np.repeat(col,6,0),None,True)
G=2.39996
# ================================================================== species
def poplar(v=0):
    """毛白杨 Populus tomentosa: straight pale mast, high broken crown of separate masses on steep limbs, white undersides"""
    rng=np.random.default_rng(1200+v);H,R,rt,zf=[(26.,4.7,.285,8.2),(23.5,4.1,.230,7.2),(27.5,5.2,.335,9.2)][v];ms=plants.Mesh(f'poplar{v}');nl=[19,17,21][v];f=(np.arange(nl)+.4)/nl
    limbs=[(zf+(H*.93-zf)*q**1.05,k*G+rng.normal(0,.35),math.radians(rng.uniform(32,50)+18*q),R*rng.uniform(.62,1.0)*(1.12-.75*q),.42*(1-q),.35) for k,q in enumerate(f)]
    sk,cen,rad=skeleton(rng,'poplar',H,R,rt,zf,.32,H*.94,[.035,.02,.09][v],[.35,.25,.2][v],limbs,(zf+(H-zf)*.50,R,R*.94,(H-zf)*.54,56,-.95,.19,.33),(5600,500),zf-.6,upw=.12)
    kn=[(rng.uniform(2.2,zf+2),rng.uniform(0,6.28),rng.uniform(.05,.10),rng.uniform(.012,.03)) for _ in range(16)];skin(ms,sk,rng,'poplar',foot(rng,.30,.55,5,kn),v0=[0.,.07,0.][v])
    P,out=leafy(ms,sk,rng,'poplar',6400,.017,cen,rad,(.35,1.0),(0,0,-.25),(.8,.5,.6,.12),.20,.0045,gap=1.5,gs=2.9);B=346000-ms.tris();i,p,tt,sd=spread(P,rng,B/2.5);N=len(p)
    d=unit(tt*.35+sd*.9+out(p)*.25-Z*rng.uniform(.1,1.2,(N,1)));up=unit(Z*.55+out(p)*.8+rng.standard_normal((N,3))*.55);lo=p[:,2]<zf+1.5;l=rng.uniform(.085,.145,N)*np.where(lo,1,1.16);c=patchy(rng,p,tint(rng,'leaf_poplar',N,.18,.10,.003),3)
    for k,t in((lo,DELTAHI),(~lo,DELTA)):leaves(ms,p[k]+d[k]*.05,d[k],up[k],l[k],l[k]*rng.uniform(.86,1.,k.sum()),t,'leaf_poplar',c[k],.12,rng.uniform(.3,1.6,k.sum()))
    return ms
def poplar_ca(v=0):
    """加杨 Populus x canadensis of 学堂路: furrowed brown mast, narrow upright crown, glossy dangling triangular leaves"""
    rng=np.random.default_rng(1300+v);H,R,rt,zf=[(26.,3.3,.250,7.6),(24.,2.8,.205,7.0),(27.5,3.6,.285,8.6),(25.,3.1,.225,7.8)][v];ms=plants.Mesh(f'poplar_ca{v}');nl=[24,22,26,22][v];f=(np.arange(nl)+.4)/nl
    limbs=[(zf+(H*.95-zf)*q,k*G+rng.normal(0,.4),math.radians(rng.uniform(52,66)+12*q),R*rng.uniform(.95,1.6)*(1.15-.75*q),.25*(1-q),.55) for k,q in enumerate(f)]
    if v==2:limbs.append((zf-1.2,1.1,math.radians(74),7.5,.35,.1))    # a second leader forks off below the crown
    sk,cen,rad=skeleton(rng,'poplar_ca',H,R,rt,zf,.32,H*.95,[.012,.045,.02,.03][v],[.22,.35,.25,.3][v],limbs,(zf+(H-zf)*.49,R,R*.95,(H-zf)*.55,66,-.97,.19,.31),(5200,650),zf-1.0,upw=.24)
    kn=[(rng.uniform(1.0,zf),rng.uniform(0,6.28),rng.uniform(.06,.12),rng.uniform(.015,.05)) for _ in range(12)];skin(ms,sk,rng,'poplar_ca',foot(rng,.24,.38,6,kn))
    P,out=leafy(ms,sk,rng,'poplar_ca',6400,.016,cen,rad,(.3,.9),(0,0,-.2),(.8,.5,.55,.2),.12,.0042,gap=1.15,gs=2.3)
    # short water shoots with a few leaves on the bare stem
    nn=34;z=zf+.9-3.4*rng.random(nn)**1.6;T=sk.p[:int(zf/.32)+4];q=np.stack([np.interp(z,T[:,2],T[:,i]) for i in range(3)],1);a=rng.choice(rng.uniform(0,6.28,7),nn)+rng.normal(0,.25,nn);e=np.stack([np.cos(a),np.sin(a),0*a],1);W=grow(q+e*rt*.55,unit(e+Z*.5+rnd_unit(rng,nn)*.3),rng.uniform(.35,1.1,nn),4,rng,trop=(0,0,-.2),wander=.3);tub(ms,W,np.linspace(.006,.002,4)*np.ones((nn,1)),3,'poplar_ca');P=np.concatenate([P,W])
    B=346000-ms.tris();i,p,tt,sd=spread(P,rng,B/2.4);N=len(p);d=unit(tt*.3+sd*.85+out(p)*.2-Z*rng.uniform(.5,1.7,(N,1)));up=unit(Z*.35+out(p)*.9+rng.standard_normal((N,3))*.55);lo=p[:,2]<zf+1.2;l=rng.uniform(.075,.115,N)*np.where(lo,1,1.32);c=patchy(rng,p,tint(rng,'leaf_poplar_ca',N,.18,.11,.004),2.6)
    for k,t in((lo,DELTAHI),(~lo,DELTA)):leaves(ms,p[k]+d[k]*.05,d[k],up[k],l[k],l[k]*rng.uniform(.95,1.12,k.sum()),t,'leaf_poplar_ca',c[k],.10,rng.uniform(.3,1.6,k.sum()))
    return ms
def plane(v=0):
    """法桐 Platanus x acerifolia: 0, 2 old street trees headed at 4-5 m with three or four big sinuous limbs; 1 a younger one with one leader and camouflage bark down to the ground"""
    rng=np.random.default_rng(1400+v);H,R,rt,zf=[(18.5,5.6,.30,5.0),(16.5,3.6,.20,4.2),(19.5,6.0,.345,5.6)][v];ms=plants.Mesh(f'plane{v}');a0=rng.uniform(0,6.28)
    if v==1:
        nl=17;limbs=[(zf+(H*.92-zf)*(k+.3)/nl,k*G+rng.normal(0,.3),math.radians(rng.uniform(38,55)+16*k/nl),R*rng.uniform(.75,1.05)*(1.15-.75*k/nl),.3*(1-k/nl),.4) for k in range(nl)];top=H*.92
    else:
        nl=[4,3,4][v];limbs=[(zf-rng.uniform(0,.5),a0+k*2*math.pi/nl+rng.normal(0,.2),math.radians(rng.uniform(50,66)),rng.uniform(5.,7.5),.55,.45) for k in range(nl)]+[(zf-.9,a0+.7,math.radians(32),3.6,.4,.7)];top=zf
    sk,cen,rad=skeleton(rng,'plane',H,R,rt,zf,.30,top,[.03,.012,.045][v],[.12,.12,.10][v],limbs,(zf+(H-zf)*[.50,.49,.50][v],R,R*.96,(H-zf)*[.53,.54,.53][v],[62,54,68][v],-.84,.19,.31),(5200,700),zf-[.4,.2,.4][v],upw=.10,tip=.0052,clean=[1.2,0,1.2][v],sway=[2.6,.5,3.][v])
    kn=[(rng.uniform(1.2,zf),rng.uniform(0,6.28),rng.uniform(.07,.13),rng.uniform(.02,.055)) for _ in range(9)];skin(ms,sk,rng,'plane',foot(rng,.28,.55,5,kn),split=.42,v0=[.0,.40,.0][v])
    n=[4300,2700,4600][v];P,out=leafy(ms,sk,rng,'plane',n,.020,cen,rad,(.35,1.),(0,0,-.35),(.75,.55,.55,.10),.16,.0052,gap=.6,gs=2.8);nb=[150,90,170][v]
    if plants._LOD is None:
        q=P[rng.integers(0,n,nb),-1];h=rng.uniform(.07,.14,nb);k2=np.concatenate([q-Z*h[:,None],q-Z*(h+.055)[:,None]]);octa(ms,k2,rng.uniform(.013,.018,2*nb),'fruit_plane',np.ones((2*nb,3))*.9);S=np.stack([q,q-Z*(h+.05)[:,None]*.5,q-Z*(h+.05)[:,None]],1);tub(ms,S,np.full((nb,3),.0014),3,'plane')
    B=[347000,250000,348000][v]-ms.tris();i,p,tt,sd=spread(P,rng,B/8.6);N=len(p);d=unit(tt*.5+sd*.95+out(p)*.35-Z*rng.uniform(.0,.8,(N,1)));up=unit(Z+out(p)*.6+rng.standard_normal((N,3))*.36);lo=p[:,2]<zf+1.8;l=rng.uniform(.13,.215,N)*np.where(lo,1,1.2);c=patchy(rng,p,tint(rng,'leaf_plane',N,.16,.10,.003),3)
    for k,t in((lo,PLANEHI),(~lo,PLANE)):leaves(ms,p[k]+d[k]*.06,d[k],up[k],l[k],l[k]*rng.uniform(.88,1.02,k.sum()),t,'leaf_plane',c[k],.16,rng.uniform(.3,1.7,k.sum()))
    return ms
def paulownia(v=0):
    """泡桐 Paulownia: low fork, few thick crooked limbs, open umbrella crown, huge soft heart-shaped leaves, upright fruit clusters"""
    rng=np.random.default_rng(1500+v);H,R,rt,zf=[(13.,5.6,.25,3.4),(10.5,4.0,.18,2.8)][v];ms=plants.Mesh(f'paulownia{v}');a0=rng.uniform(0,6.28);nl=[4,3][v];limbs=[(zf-rng.uniform(0,.5),a0+k*2*math.pi/nl+rng.normal(0,.25),math.radians(rng.uniform(42,60)),rng.uniform(3.2,4.6)*H/13,.5,.10) for k in range(nl)]
    sk,cen,rad=skeleton(rng,'paulownia',H,R,rt,zf,.30,zf,.04,.10,limbs,(zf+(H-zf)*.52,R,R*.95,(H-zf)*.50,[33,24][v],-.42,.22,.36),([1300,800][v],110),zf+.6,upw=.10,tip=.0105,dk=.80,jitter=.28,di=5.,clean=1.0,small=4,sway=1.6)
    skin(ms,sk,rng,'paulownia',foot(rng,.24,.5,5),split=.42);n=[1750,1000][v];P,out=leafy(ms,sk,rng,'paulownia',n,.030,cen,rad,(.35,.9),(0,0,.35),(.7,.5,.7,.2),.15,.0085,gap=.8,gs=2.8,zmin=zf+2.)
    # opposite pairs of long-stalked hanging leaves
    K=[7,7][v];liv=np.arange(n);i=np.repeat(liv,2*K);k=np.tile(np.repeat(np.arange(K),2),n);sg=np.tile([1.,-1.],K*n);t=.08+.92*k/(K-1);p,tt=sample(P,i,t);dd,s,u=plants.frame(tt,np.where(np.abs(tt[:,2:])>.9,[[1,0,0]],[[0,0,1]]));ro=k*math.pi/2+np.repeat(rng.uniform(0,6.28,n),2*K);side=(s*np.cos(ro)[:,None]+u*np.sin(ro)[:,None])*sg[:,None];N=len(p)
    st=unit(side+Z*.35+tt*.4+rng.standard_normal((N,3))*.2);pl=rng.uniform(.09,.19,N)*(1.1-.35*t);b=p+st*pl[:,None];young=1-.42*(t>.9);l=rng.uniform(.20,.34,N)*young;d=unit(side*.8+out(p)*.35-Z*rng.uniform(.25,1.3,(N,1)));up=unit(Z*.9+out(p)*.7+rng.standard_normal((N,3))*.30);c=patchy(rng,p,tint(rng,'leaf_paulownia',N,.14,.09,.004),2.6);c[t>.9]*=[1.25,1.15,1.]
    if plants._LOD is None:q=p[:,2]<zf+3.2;tub(ms,np.stack([p,b],1)[q],np.full((q.sum(),2),.0024),3,'paulownia')
    leaves(ms,b,d,up,l,l*rng.uniform(.86,1.02,N),HEART,'leaf_paulownia',c,.22,rng.uniform(.4,1.6,N),smooth=True)
    if plants._LOD is None:
        m=[130,70][v];w=rng.choice(n,m,False);o,tt=sample(P,w,np.full(m,.98));Q=grow(o,unit(Z+out(o)*.35+rnd_unit(rng,m)*.3),rng.uniform(.16,.30,m),4,rng);tub(ms,Q,np.linspace(.005,.002,4)*np.ones((m,1)),3,'paulownia');j=np.repeat(np.arange(m),9);q,tq=sample(Q,j,rng.uniform(.2,1,9*m));octa(ms,q+rnd_unit(rng,9*m)*.028,rng.uniform(.011,.016,9*m),'fruit_paulownia',np.ones((9*m,3)),1.5)
    return ms
def elm(v=0):
    """榆 Ulmus pumila: deeply furrowed near-black stem forking low, wide rounded crown, fine drooping sprays of small leaves"""
    rng=np.random.default_rng(1600+v);H,R,rt,zf=[(16.5,6.6,.36,3.6),(13.,4.7,.21,3.2)][v];ms=plants.Mesh(f'elm{v}');a0=rng.uniform(0,6.28);nl=[4,3][v];limbs=[(zf-rng.uniform(0,.7)-(k>2)*.4,a0+k*2*math.pi/nl+rng.normal(0,.3),math.radians(rng.uniform(46,66)),rng.uniform(4.,6.)*H/16,.55,.0) for k in range(nl)]
    sk,cen,rad=skeleton(rng,'elm',H,R,rt,zf,.28,zf,.05,.14,limbs,(zf+(H-zf)*.49,R,R*.95,(H-zf)*.53,[54,38][v],-.62,.21,.34),([5400,3400][v],500),zf-.2,upw=lambda q:np.stack([0*q[:,0],0*q[:,0],np.where(np.hypot(q[:,0],q[:,1])>R*.62,-.16,.10)],1),tip=.0040,jitter=.26,dk=.52,clean=1.2,sway=1.4)
    kn=[(rng.uniform(1.,zf),rng.uniform(0,6.28),rng.uniform(.08,.14),rng.uniform(.02,.06)) for _ in range(5)];skin(ms,sk,rng,'elm',foot(rng,.34,.75,6,kn),split=.45)
    n=[10500,6200][v];P,out=leafy(ms,sk,rng,'elm',n,.015,cen,rad,(.30,.85),(0,0,-.55),(.6,.45,.95,.10),.12,.0032,M=4,gap=.6,gs=2.2,show=0.,zmin=zf+.7,lowp=14);B=[347000,225000][v]-ms.tris();K=int(B/1.12/n/.97);i,p,tt,_=along(P,rng,K,.04,.97,.02);N=len(p);k=np.tile(np.arange(K),N//K)[:N]
    s=unit(np.cross(tt,Z)+1e-4);sd=s*np.where(k%2,1.,-1.)[:,None];d=unit(tt*rng.uniform(.4,1.,(N,1))+sd*1.2+rnd_unit(rng,N)*.35-Z*rng.uniform(-.05,.45,(N,1)));up=unit(Z+out(p)*.6+rng.standard_normal((N,3))*.5);l=rng.uniform(.055,.092,N);c=patchy(rng,p,tint(rng,'leaf_elm',N,.18,.11,.003),2.4);lo=(p[:,2]<zf+1.4)&(rng.random(N)<.5)
    for q,t,w,g in((lo,plants.KITE,.48,1.),(~lo,plants.OVATE,.78,1.22)):leaves(ms,p[q]+d[q]*.006,d[q],up[q],l[q]*g,l[q]*w*g,t,'leaf_elm',c[q],.08,rng.uniform(.3,1.6,q.sum()))
    return ms
TREE=dict(poplar=(poplar,3),poplar_ca=(poplar_ca,4),plane=(plane,3),paulownia=(paulownia,2),elm=(elm,2))
# ================================================================== leaf cards
CK=dict(poplar=dict(k=15,K=8,l=(.085,.135),w=.93,t=DELTAHI,hang=.5,face=.75),poplar_ca=dict(k=15,K=9,l=(.075,.11),w=1.04,t=DELTAHI,hang=1.,face=.55),plane=dict(k=11,K=6,l=(.13,.20),w=.95,t=PLANEHI,hang=.35,face=.45),paulownia=dict(k=6,K=5,l=(.20,.32),w=.94,t=HEART,hang=.45,face=.35),elm=dict(k=19,K=15,l=(.042,.070),w=.50,t=ELMHI,hang=.25,face=.45))
def _tuft(ms,rng,kind,o,size,A,F,dens=1.,ls=1.,flat=np.array([1,.45,1])):
    """a leafy branch of length 'size' starting at o"""
    q=CK[kind];name='leaf_'+kind;a=grow(o[None],unit(A)[None],size,10,rng,wander=.22);tub(ms,a,(np.linspace(.011,.004,10)*size**.5)[None],5,kind);k=max(4,round(q['k']*dens));t=np.linspace(.12,.98,k);p,tt=sample(a,np.zeros(k,int),t);sg=np.where(np.arange(k)%2,1.,-1.);an=np.radians(rng.uniform(35,72,k));A=unit(A);S=unit(np.cross(A,F))
    d=A*np.cos(an)[:,None]+S*(np.sin(an)*sg)[:,None]+F*rng.normal(0,.3,k)[:,None];L=np.interp(t,[0,.4,1],[.36,.46,.18])*rng.uniform(.75,1.1,k)*size;Q=grow(p,d,L,6,rng,wander=.25);tub(ms,Q,(np.linspace(.0048,.0018,6)*size**.5)*np.ones((k,1)),3,kind);i,p,tt,sd=along(Q,rng,q['K'],.08,1.,.03,2.4);N=len(p);l=rng.uniform(*q['l'],N)*ls;v=rnd_unit(rng,N)
    leaves(ms,p+v*.02,unit(tt*.6+sd*flat+v*.3-Z*q['hang']),F+rng.standard_normal((N,3))*q['face'],l,l*q['w'],q['t'],name,tint(rng,name,N,.19,.12),.12,rng.uniform(.3,1.6,N))
def _sprig(kind,rng,ox,oy):
    """cells 0-2: one tuft about 1 m across; cell (ox>0, oy<0): a whole bough of small leaves for the far version"""
    ms=plants.Mesh('sprig');F=-np.array([0,1.,0])
    if ox>0 and oy<0:
        n=26;r=rng.random(n)**.5*.34;th=rng.uniform(0,6.28,n)
        for j in range(n):
            o=np.array([r[j]*math.cos(th[j]),rng.uniform(-.25,.25),r[j]*math.sin(th[j])-.06]);A=unit(np.array([o[0]*1.6,0,o[2]*1.2+.25])+rnd_unit(rng,1)[0]*[.4,.1,.4]);_tuft(ms,rng,kind,o-A*.12,.30,A,F,.55,.42)
    else:_tuft(ms,rng,kind,np.array([0,0,-.49]),.80,Z,F)
    o=ms.build();e=.94;o.scale=(e,e,e);o.location=(ox,0,oy);return o
def card_mat(kind):
    """as plants.card_mat, but light also passes through a card, so it does not matter which way a card faces"""
    if 'card_'+kind in kit._m:return kit._m['card_'+kind]
    if not os.path.exists(TEX+f'leaf_{kind}.png'):make_card(kind)
    m=plants.card_mat(kind);nt=m.node_tree;L=nt.links.new;b=nt.nodes['Principled BSDF'];o=nt.nodes['Material Output'];col=next(l.from_socket for l in nt.links if l.to_socket==b.inputs['Base Color']);al=next(l.from_socket for l in nt.links if l.to_socket==b.inputs['Alpha'])
    t=nt.nodes.new('ShaderNodeBsdfTranslucent');g=nt.nodes.new('ShaderNodeVectorMath');g.operation='MULTIPLY';g.inputs[1].default_value=(1.12,1.08,.75);L(col,g.inputs[0]);L(g.outputs[0],t.inputs[0]);x=nt.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=.46;b.inputs['Alpha'].default_value=1.;nt.links.remove(next(l for l in nt.links if l.to_socket==b.inputs['Alpha']));L(b.outputs[0],x.inputs[1]);L(t.outputs[0],x.inputs[2])
    e=nt.nodes.new('ShaderNodeBsdfTransparent');y=nt.nodes.new('ShaderNodeMixShader');L(al,y.inputs[0]);L(e.outputs[0],y.inputs[1]);L(x.outputs[0],y.inputs[2]);L(y.outputs[0],o.inputs[0]);return m
def make_card(kind):
    old=plants._sprig;plants._sprig=_sprig
    try:
        for m in('leaf_'+kind,):leaf_mat(m)
        plants.card_texture(kind)
    finally:plants._sprig=old
# lod: wood radius kept, triangles in all, points and sides of trunk and limbs, cell stretch in z, card size in cells
LODS={1:dict(tris=6900,rmin=.030,Mt=14,Ml=5,st=10,sl=5,cw=1.55,ch=1.6),0:dict(tris=496,rmin=.055,Mt=6,Ml=3,st=6,sl=3,cw=1.25,ch=1.25)}
def light(kind,v,lv):
    L=LODS[lv];card_mat(kind);leaf_mat('leaf_'+kind);plants._LOD=dict(rmin=L['rmin'],o=[],c=[],**{k:L[k] for k in('Mt','Ml','st','sl')})
    try:ms=TREE[kind][0](v);rec=plants._LOD
    finally:plants._LOD=None
    o=np.concatenate(rec['o']);c=np.concatenate(rec['c']);rng=np.random.default_rng(7000+v)
    if lv==0:  # keep the thickest limbs only
        keep=[];room=130
        for k in range(len(ms.f)):
            if len(ms.f[k])<=room:keep.append(k);room-=len(ms.f[k])
        if len(keep)<len(ms.f):
            v_,f_,uv_,n_=[],[],[],0;off=0
            for k in range(len(ms.f)):
                nv=len(ms.v[k]);f=ms.f[k]-off;off+=nv
                if k in keep:v_.append(ms.v[k]);uv_.append(ms.uv[k]);f_.append(f+n_);n_+=nv
                elif room>=12:
                    per=12;m=room//per*per;f=f[:m];room-=len(f);v_.append(ms.v[k]);uv_.append(ms.uv[k]);f_.append(f+n_);n_+=nv
            V=np.concatenate(v_);Fc=np.concatenate(f_);U=np.concatenate(uv_);u=np.unique(Fc);re=np.full(len(V),-1);re[u]=np.arange(len(u));mats=ms.mats;ms=plants.Mesh(ms.name);ms.add(V[u],re[Fc],mats[0],None,U[u],True)
    ms.name=f'L{lv}_{kind}_{v}';target=(L['tris']-ms.tris())//2;a,b=.05,9.;lo=o.min(0);key=lambda h:np.floor((o-lo)/h).astype(np.int64)@np.array([1,4096,4096**2])
    def pick(h):
        ids,inv,cnt=np.unique(key(h),return_inverse=True,return_counts=True);n=len(ids);p=np.zeros((n,3));np.add.at(p,inv,o);p/=cnt[:,None];col=np.zeros((n,3));np.add.at(col,inv,c);col/=cnt[:,None];q0,q1=np.percentile(o,3,0),np.percentile(o,97,0);dep=np.clip(np.linalg.norm((p-(q0+q1)/2)/np.maximum((q1-q0)/2,.1),axis=1),0,1);r=np.random.default_rng(7100+v);keep=(cnt>=max(1,np.percentile(cnt,14 if lv else 10)))&(r.random(n)<.62+.38*dep)&((p[:,2]>np.percentile(o[:,2],2))|(lv>0));return p[keep],col[keep],dep[keep],cnt[keep]
    for _ in range(18):h=(a+b)/2;a,b=(h,b) if len(pick(h)[0])>target else (a,h)
    p,col,dep,cnt=pick(b);h=b;n=len(p);z0,z1=o[:,2].min(),o[:,2].max();axis=o.mean(0)*[1,1,0];col=np.clip(col.mean(1,keepdims=True)/col.mean()*.90,.55,1)*np.clip(col/col.mean(1,keepdims=True)/(c.mean(0)/c.mean()),.85,1.15);col=np.clip(col*(.46+.66*dep**1.4)[:,None]*(.94+.10*np.clip((p[:,2:]-z0)/(z1-z0)*2-1,-1,1))*([.72,.80,.90] if kind.startswith('poplar') else [.82,.88,.96]),0,1)
    cen=axis+[0,0,z0+(z1-z0)*.35];out=unit((p-cen)*[1,1,.45 if kind.startswith('poplar') else 1]+rng.standard_normal((n,3))*1e-3);R=rnd_unit(rng,n);up=unit(out*.8+Z*.35+R*.6);nr=unit(out*.35+R) if lv else unit(out*[.35,.35,.15]+R*[.6,.6,.22]);s=unit(np.cross(up,nr));g=np.cross(s,up);fl=(g*out).sum(1)<0;s[fl]*=-1
    sz=(h*rng.uniform(.85,1.18,n)*(np.clip(cnt/np.median(cnt),.4,1.6)**.22))[:,None];w=s*sz*L['cw']/2;t=up*sz*L['ch']/2;V=np.stack([p-w-t,p+w-t,p+w+t,p-w+t],1);nv=unit(unit((V-cen)*[1,1,.45 if kind.startswith('poplar') else 1])+Z*.25);q=rng.choice([0,2,3],n) if lv else np.ones(n,int);u0=(q%2)*.5;v0=(q//2)*.5;e=.004
    uv=np.stack([np.stack([u0+e,v0+e],1),np.stack([u0+.5-e,v0+e],1),np.stack([u0+.5-e,v0+.5-e],1),np.stack([u0+e,v0+.5-e],1)],1);F=np.array([[0,1,2],[0,2,3]]);ms.add(V.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*4).reshape(-1,3),'card_'+kind,np.repeat(col,4,0),uv.reshape(-1,2),True,nv.reshape(-1,3));return ms.build(normals=True)
def paint(which=None,force=False):
    """textures that are missing (or all of them)"""
    for k in which or KINDS:
        if force or not os.path.exists(TEX+f'tpbark_{k}_r.jpg'):bark_all([k])
        if force:make_card(k)
def asset(kind,v):
    def f(lod=2):
        paint([kind]);leaf_mat('leaf_'+kind)
        if lod<2:return light(kind,v,1 if lod==1 else 0)
        ms=TREE[kind][0](v);ms.name=f'{kind}_{v}';return ms.build()
    return f
ASSETS={f'{k}_{v}':asset(k,v) for k,(_,n) in TREE.items() for v in range(n)}
from tree_tune import tuned
ASSETS=tuned(ASSETS)                                     # lod 1 and 0 corrected to the colour and density of lod 2
if os.environ.get('TREES_TEX'):
    _w=os.environ['TREES_TEX'];FORCE=KINDS if _w=='1' else _w.split(',')
else:FORCE=()
def build():
    """previews: SHOW=poplar_0:2,poplar_0:1 (name:lod) spaced GAP metres; ROW=name:lod repeats one tree five times"""
    if FORCE:paint(FORCE,True)
    x=0;G_=float(os.environ.get('GAP','0'));sh=os.environ.get('SHOW');L=[q.split(':') for q in sh.split(',')] if sh else [(k,'1') for k in ASSETS];done={}
    for k,lv in L:
        t=time.time();key=(k,lv)
        if key in done:o=bpy.data.objects.new(k,done[key].data);bpy.context.collection.objects.link(o)
        else:o=done[key]=ASSETS[k](int(lv))
        w=max(o.dimensions.x,1)/2;x+=0 if (k,lv)==tuple(L[0]) and len(bpy.context.collection.objects)==1 else (G_ or w+1);o.location.x=x;o.rotation_euler.z=len(bpy.context.collection.objects)*1.7 if os.environ.get('SPIN') else 0
        print('FACES',WOOD.get(k.replace('_ca_','_ca').rsplit('_',1)[0]+k[-1] if '_ca' not in k else 'poplar_ca'+k[-1]),k,lv,len(o.data.polygons),'x',round(x,1),[round(d,1) for d in o.dimensions],round(time.time()-t,1),'s',flush=True);x+=0 if G_ else w+1
def avenue():
    """AV=kind:lod:row,row..:step  rows of trees along y, for comparison with street photos"""
    if FORCE:paint(FORCE,True)
    k,lv,rows,st=os.environ['AV'].split(':');st=float(st);n=TREE[k][1];A=[ASSETS[f'{k}_{i}'](int(lv)) for i in range(n)];rng=np.random.default_rng(5);rows=[float(q) for q in rows.split(',')]
    for x in rows:
        for j in range(int(150/st)):plants.inst(A[rng.integers(n)],x+rng.normal(0,.15),j*st+rng.normal(0,.3)+(st/2 if abs(x)>8 else 0),rng.uniform(0,360),rng.uniform(.93,1.06))
    for o in A:bpy.data.objects.remove(o)
    b=kit.B('road');w=min(abs(q) for q in rows)-1.;b.box(-w,w,-60,150,-.2,.01,'asphalt','b');b.box(-60,-w-.2,-60,150,-.2,.12,'grass','b');b.box(w+.2,60,-60,150,-.2,.12,'grass','b')
    for q in(-1,1):b.box(q*w,q*(w+.2),-60,150,-.2,.25,'granite','b')
    b.build()
