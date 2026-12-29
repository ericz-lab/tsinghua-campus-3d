"""Feature trees of the campus, June foliage: ginkgo 银杏, maple 元宝枫, horsechestnut 七叶树, magnolia 玉兰, crabapple 海棠, peach 山桃/碧桃.
Every species has its own habit, bark texture (tex/bark_<x>_*.*), leaf template and card atlases: tex/leaf_<kind>.png (lod 1, tufts) and tex/leaf_<kind>_far.png (lod 0, pieces cut out of the lod 2 crown).
ginkgo_wash_* are the lime-washed trunks of 清华路. Variants: see the table SPECIES. TF=name,name picks what build() shows, TF_LOD the lod, GAP the distance."""
import bpy,math,os,time,sys
import numpy as np
import kit,plants as P
from kit import PLAIN,SIZE,TEX
from plants import Z,unit,rnd_unit,sample,grow,along,patchy,tint,frame,Skel
# ------------------------------------------------------------------ materials
LEAVES=dict(leaf_j_ginkgo=((.098,.182,.040),.48,.42),leaf_j_maple=((.096,.186,.030),.42,.42),leaf_j_aesculus=((.062,.135,.024),.40,.36),leaf_j_magnolia=((.080,.165,.034),.38,.38),leaf_j_crab=((.068,.138,.028),.36,.36),leaf_j_peach=((.078,.160,.030),.38,.40),
  leaf_j_samara=((.150,.205,.050),.5,.45),leaf_j_fruit=((.095,.170,.035),.35,.10),leaf_j_flower=((.52,.49,.36),.6,.40),leaf_j_bud=((.22,.23,.15),.7,.1))
P.LEAF.update(LEAVES)
for _k,(_c,_r,_t) in LEAVES.items():PLAIN[_k]=(_c,_r,0)
SIZE.update(bark_ginkgo=.85,bark_ginkgow=.85,bark_maple=.75,bark_aesculus=.8,bark_magnolia=.7,bark_crab=.5,bark_peach=.42,bark_peachd=.45)
BARK=dict(ginkgo='bark_ginkgo',maple='bark_maple',horsechestnut='bark_aesculus',magnolia='bark_magnolia',crabapple='bark_crab',peach='bark_peach')
LEAFMAT=dict(ginkgo='leaf_j_ginkgo',maple='leaf_j_maple',horsechestnut='leaf_j_aesculus',magnolia='leaf_j_magnolia',crabapple='leaf_j_crab',peach='leaf_j_peach')
N_=1024
def _nrm(h,s):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*s;n=np.stack([-dx,-dy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
def _put(name,c,h,strength,rough):
    P._save(TEX+name+'_c.jpg',np.clip(c,0,1));P._save(TEX+name+'_n.png',_nrm(h,strength)*.5+.5);P._save(TEX+name+'_r.jpg',np.repeat(np.clip(rough,0,1)[...,None],3,-1))
def _worley(rng,cu,cv,wu,wv):
    n=N_;j=(np.stack(np.meshgrid(np.arange(cu),np.arange(cv)),-1).reshape(-1,2)+rng.uniform(.08,.92,(cu*cv,2)))/[cu,cv];g=(np.arange(n)+.5)/n;U=g[None,:]+wu;V=g[:,None]+wv;F1=np.full((n,n),9.);F2=F1.copy();I=np.zeros((n,n),int)
    for k,p in enumerate(j):
        du=(U-p[0]+.5)%1-.5;dv=(V-p[1]+.5)%1-.5;d=np.hypot(du*cu,dv*cv);m=d<F1;F2=np.where(m,F1,np.minimum(F2,d));F1=np.where(m,d,F1);I=np.where(m,k,I)
    return F1,F2,I
def fissured(name,seed,layers,lo,hi,strength,depth=1.,shelf=0.,wash=None,lichen=0.):
    """long interlacing fissures: zero lines of vertically stretched noise. layers: (width px, height px, crack width, weight); shelf = cross breaks into plates"""
    rng=np.random.default_rng(seed);n=N_;b=P._blur_noise;cr=np.ones((n,n));warp=b(n,30,60,rng)
    for su,sv,cw,wt in layers:
        q=np.clip(np.abs(b(n,su,sv,rng)+.12*b(n,su*.3,sv*.3,rng))/cw,0,1);cr=np.minimum(cr,1-wt*(1-q))
    if shelf:q=np.clip(np.abs(b(n,34,13,rng)+.2*b(n,8,3,rng))/.12,0,1);cr=np.minimum(cr,1-shelf*(1-q)*np.clip(b(n,30,30,rng)+.4,0,1))
    ridge=cr**.6;fib=b(n,1.3,20,rng);mid=b(n,7,30,rng);fine=b(n,.9,1.6,rng);rough=b(n,3,5,rng);h=ridge*depth+.09*fib*ridge+.10*mid+.05*rough*ridge+.03*fine
    t=np.clip(ridge*.96+.06*mid+.04*rough,0,1.1)[...,None];c=np.array(lo)*(1-t)+np.array(hi)*t;c=c*(1+.07*fib[...,None]+.06*rough[...,None]+.05*fine[...,None]+.06*b(n,60,90,rng)[...,None])
    if lichen:k=np.clip(b(n,9,12,rng)+.5*b(n,80,90,rng)-.8,0,1)[...,None]*lichen*2*cr[...,None];c=c*(1-k)+np.array([.44,.50,.40])*k
    if wash:
        w=np.clip((ridge*.9+.16*b(n,14,24,rng)+.10*b(n,3,9,rng)-.30)/.22,0,1)[...,None];c=c*(1-w)+np.array(wash)*(1+.04*mid[...,None]+.04*b(n,40,90,rng)[...,None])*w;h=h*.8
    _put(name,c,h,strength,.95-.12*cr)
def smooth_bark(name,seed,base,dark,light,lent=(260,.010,.0022),bands=0.,gloss=.8,strength=2.2,patches=.12,peel=0.,crack=0.):
    """young, smooth barks: lenticels lying across the stem (count, half width, half height as a share of the tile), rings of them, papery peeling strips"""
    rng=np.random.default_rng(seed);n=N_;b=P._blur_noise;g=(np.arange(n)+.5)/n;U,V=np.meshgrid(g,g);h=.07*b(n,30,40,rng)+.05*b(n,2,3,rng)+.03*b(n,1,1.2,rng);L=np.zeros((n,n));m,hw,hh=lent
    rows=np.sort(rng.random(max(1,int(bands)))) if bands else None
    for _ in range(m):
        u=rng.random();v=(rng.choice(rows)+rng.normal(0,.006))%1 if bands and rng.random()<.72 else rng.random();a=hw*rng.uniform(.35,1.7)*(1.6 if bands and rng.random()<.25 else 1);q=hh*rng.uniform(.6,1.5);x0,x1=int((u-a*1.5)*n),int((u+a*1.5)*n)+1;y0,y1=int((v-q*2.2)*n),int((v+q*2.2)*n)+1;ix,iy=np.arange(x0,x1),np.arange(y0,y1)
        if len(ix)<1 or len(iy)<1:continue
        X,Y=np.meshgrid((ix+.5)/n-u,(iy+.5)/n-v);e=np.clip(1.25-np.hypot(X/a,Y/q),0,1);s=np.ix_(iy%n,ix%n);L[s]=np.maximum(L[s],e)
    pt=b(n,60,44,rng)[...,None];t=np.clip(.55+.18*b(n,30,40,rng)+.10*b(n,6,5,rng),0,1)[...,None];c=np.array(dark)*(1-t)+np.array(base)*t;c=c*(1+patches*pt)
    if peel:  # horizontal papery curls, pale edge above a darker fresh strip
        q=b(n,90,7,rng)+.35*b(n,14,3,rng);e=np.clip(1-np.abs(q-1.05)/.10,0,1);f=np.clip((q-1.05)/.2,0,1);c=c*(1+peel*(e-.45*f))[...,None];h+=.5*e-.3*f
    if crack:
        F1,F2,_=_worley(rng,9,4,b(n,20,40,rng)*.02,b(n,30,50,rng)*.03);k=np.clip(1-(F2-F1)/.10,0,1)*np.clip(b(n,60,60,rng)+.6,0,1);h-=crack*k;c=c*(1-.45*crack*k)[...,None]
    c=c*(1-L[...,None])+np.array(light)*(1+.12*b(n,2,2,rng))[...,None]*L[...,None];h+=.55*L;_put(name,c,h,strength,np.clip(gloss+.18*L+.05*b(n,20,20,rng),.2,1))
def flaky_bark(name,seed,plate,inner,scar):
    """old horsechestnut: rough grey scales lifting off a smooth tan inner bark with a few round rusty scars"""
    rng=np.random.default_rng(seed);n=N_;b=P._blur_noise;F1,F2,I=_worley(rng,9,6,b(n,20,30,rng)*.030+b(n,5,8,rng)*.008,b(n,24,34,rng)*.030);cell=rng.normal(0,1,54)[I];q=cell*.75+b(n,34,60,rng)*.6+.16*b(n,4,6,rng);up=np.clip((q+.95)/.12,0,1);edge=np.clip(1-np.abs(q+.95)/.16,0,1);crk=np.clip((F2-F1)/.10,0,1);fib=b(n,1.5,14,rng);rough=b(n,3,4,rng)
    h=up*(.55+.45*crk**.5)+.10*rough*up+.05*fib+.03*b(n,1.5,1.5,rng);c=np.array(inner)*(1+.06*b(n,30,40,rng)+.03*b(n,2,2,rng))[...,None]
    for _ in range(9):
        u,v,a=rng.random(),rng.random(),rng.uniform(.014,.024);g=(np.arange(n)+.5)/n;X=(g[None,:]-u+.5)%1-.5;Y=(g[:,None]-v+.5)%1-.5;e=np.clip(1.4-np.hypot(X/a,Y/(a*1.3)),0,.6)[...,None]/.6;c=c*(1-e*.7)+np.array(scar)*e*.7
    p=np.array(plate)*(1+.07*cell+.08*rough+.07*fib)[...,None]*(.62+.38*crk)[...,None];c=c*(1-up[...,None])+p*up[...,None];c*=(1-.28*edge*(q<-.90))[...,None];_put(name,c,h,4.6,.93-.12*(1-up))
TEXTURES=dict(
  bark_ginkgo=lambda:fissured('bark_ginkgo',31,[(11,70,.42,1.),(7,46,.24,.6)],(.135,.122,.108),(.430,.408,.372),6.5),
  bark_ginkgow=lambda:fissured('bark_ginkgow',31,[(11,70,.42,1.),(7,46,.24,.6)],(.135,.122,.108),(.430,.408,.372),5.5,wash=(.79,.78,.735)),
  bark_maple=lambda:fissured('bark_maple',33,[(12,90,.22,1.),(6,40,.20,.5)],(.265,.180,.135),(.425,.418,.395),5.5,.9,.35,lichen=.10),
  bark_aesculus=lambda:flaky_bark('bark_aesculus',35,(.350,.335,.305),(.430,.370,.315),(.47,.27,.19)),
  bark_magnolia=lambda:smooth_bark('bark_magnolia',37,(.560,.540,.495),(.455,.435,.395),(.36,.335,.29),(620,.0032,.0024),0,.74,1.5,.045,0,.0),
  bark_crab=lambda:smooth_bark('bark_crab',39,(.420,.385,.345),(.300,.268,.238),(.52,.48,.42),(230,.0075,.0030),0,.66,2.6,.16,.25,.8),
  bark_peach=lambda:smooth_bark('bark_peach',41,(.420,.300,.262),(.290,.190,.175),(.55,.46,.385),(900,.036,.0014),0,.32,2.0,.16,.18),
  bark_peachd=lambda:smooth_bark('bark_peachd',43,(.360,.320,.295),(.235,.200,.182),(.50,.43,.37),(420,.016,.0026),0,.62,3.2,.20,.3,1.))
def _tex(*names):
    for n in names:
        if not os.path.exists(TEX+n+'_r.jpg'):TEXTURES[n]()
# ------------------------------------------------------------------ leaf templates (along, right, up); the upper side faces up
def _poly(half,mid,z=lambda x,y:0.):
    """leaf blade from the right half outline [(along,right)] base..tip and midrib points: folded along the rib"""
    n=len(half);v=[(x,0,z(x,0)) for x in mid]+[(x,y,z(x,y)) for x,y in half]+[(x,-y,z(x,y)) for x,y in half];m=len(mid);f=[]
    return np.array(v,float),m,n
FANHI=(np.array([[0,0,0],[.50,.60,.06],[.80,.52,.0],[.97,.27,.05],[.70,.02,.05],[.99,-.24,.0],[.83,-.50,.06],[.52,-.60,.0]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5],[0,5,6],[0,6,7]]))
FAN=(np.array([[0,0,0],[.60,.60,.05],[.98,.28,.03],[.74,.0,.05],[.97,-.30,.02],[.58,-.60,.05]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]]))
FANLO=(np.array([[0,0,0],[.72,.60,.04],[.92,0,.05],[.74,-.60,.04]]),np.array([[0,1,2],[0,2,3]]))
# maple: five triangular lobes, straight cut base
_m=[(-.06,.50,-.03),(.13,.29,.02),(.63,.53,-.04),(.33,.145,.03)]
MAPHI=(np.array([[0,0,0],*_m,[1.0,0,-.05],*[(a,-b,c) for a,b,c in _m[::-1]]]),np.array([[0,1,2],[0,2,4],[2,3,4],[0,4,6],[4,5,6],[0,6,8],[6,7,8],[0,8,9]]))
MAPLO=(np.array([[-.06,.52,-.02],[1.02,0,-.04],[-.06,-.52,-.02],[.66,.55,-.02],[.0,0,.05],[.66,-.55,-.02]]),np.array([[0,1,2],[3,4,5]]))   # two crossed triangles make the five-pointed star
# leaflets and simple leaves
OBL=(np.array([[0,0,0],[.40,.34,.09],[.68,.50,.09],[1,0,-.02],[.68,-.50,.09],[.40,-.34,.09]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]]))          # leaflet widest beyond the middle
OBO=(np.array([[0,0,0],[.36,.30,.08],[.70,.50,.08],[.90,.26,.02],[1.,0,-.04],[.90,-.26,.02],[.70,-.50,.08],[.36,-.30,.08]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5],[0,5,6],[0,6,7]]))  # obovate, blunt with a short tip
OBOLO=(np.array([[0,0,0],[.66,.50,.09],[1,0,-.03],[.66,-.50,.09]]),np.array([[0,1,2],[0,2,3]]))
ELL=(np.array([[0,0,0],[.28,.42,.09],[.62,.42,.08],[1,0,0],[.62,-.42,.08],[.28,-.42,.09]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]]))
ELLO=(np.array([[0,0,0],[.44,.5,.09],[1,0,0],[.44,-.5,.09]]),np.array([[0,1,2],[0,2,3]]))
LAN=(np.array([[0,0,0],[.30,.46,.12],[.62,.34,.02],[1,0,-.16],[.62,-.34,.02],[.30,-.46,.12]]),np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]]))
LANLO=(np.array([[0,0,0],[.34,.5,.12],[1,0,-.12],[.34,-.5,.12]]),np.array([[0,1,2],[0,2,3]]))
def _wind(t):
    """make every triangle face up"""
    v,f=t;a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]];n=np.cross(b-a,c-a)[:,2];f=f.copy();k=n<0;f[k]=f[k][:,::-1];return v,f
FANHI,FAN,FANLO,MAPHI,MAPLO,OBL,OBO,OBOLO,ELL,ELLO,LAN,LANLO=map(_wind,(FANHI,FAN,FANLO,MAPHI,MAPLO,OBL,OBO,OBOLO,ELL,ELLO,LAN,LANLO))
# ------------------------------------------------------------------ recording for the light versions
REC=None;_tubes=P.tubes
def _rec_tubes(ms,Pt,R,sides,mat,col=None,uvsize=None,wrap=False,tweak=None,cap=False):
    if REC is None:return _tubes(ms,Pt,R,sides,mat,col,uvsize or SIZE.get(mat,1.),wrap,tweak,cap)
    if len(R):REC['w'].append((ms,np.array(Pt),np.array(np.broadcast_to(R,Pt.shape[:2])),mat,tweak,wrap))
tubes=_rec_tubes;SHAPE=None;_inlobes=P.in_lobes;_skin0=P.skin
def _shaped(rng,c,r,n,*a,**k):
    q,i=_inlobes(rng,c,r,n,*a,**k);m=c.mean(0)
    if SHAPE is not None:z=q[:,2];f=np.interp((z-z.min())/(z.max()-z.min()),*SHAPE);q=np.column_stack([m[0]+(q[:,0]-m[0])*f,m[1]+(q[:,1]-m[1])*f,z])
    return q,i
def _skin(ms,sk,rng,mat,rmin=0.,sidef=1.,fl=None,step=1.,tiptaper=True):
    """plants.skin with fused forks: a thick limb starts deep inside its parent with its full girth, the stem thins out gradually towards a fork"""
    G={};par=sk.par
    for q,c in enumerate(P.chains(sk)):
        k=0
        if q>0 and par[c[0]]>=0:
            a=[par[c[0]]] if sk.par[c[0]]!=c[0] else []
            if c[0]==a[0]:c=c[1:]
            fat=sk.r[c[0]]>.30*sk.r[a[0]] and sk.r[c[0]]>.018
            while fat and len(a)<4 and par[a[-1]]>=0:a.append(par[a[-1]])
            k=len(a);c=a[::-1]+list(c)
        p=sk.p[c].copy();r=sk.r[c].copy()
        if k:r[:k]=np.minimum(r[:k],r[k]*(1.12 if k>1 else 1.2));r[0]*=.6
        if tiptaper:r[-1]*=.35
        for _ in range(9 if q==0 else 2):
            if len(r)>4:r[1:-1]=np.convolve(r,[.25,.5,.25],'valid')
        for _ in range(3 if q else 0):
            if len(p)>k+3:p[k+1:-1]=(p[k:-2]+2*p[k+1:-1]+p[k+2:])/4
        rm=r.max()
        if rm<rmin:continue
        l=np.linalg.norm(np.diff(p,axis=0),axis=1);s=np.concatenate([[0],l.cumsum()]);sides=20 if rm>.14 else 14 if rm>.07 else 8 if rm>.03 else 5 if rm>.012 else 3;ds=(.12 if rm>.07 else .15 if rm>.025 else .22 if rm>.012 else .4)*step;M=max(3,int(np.ceil(s[-1]/ds))+1);M=min([m for m in(3,4,5,6,8,10,13,17,22,28,36,48,64,96) if m>=M] or [96]);t=np.linspace(0,s[-1],M)
        if q==0:t=s[-1]*np.linspace(0,1,M)**1.15
        G.setdefault((sides,M,q==0),[]).append(np.column_stack([np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1]),np.interp(t,s,p[:,2]),np.interp(t,s,r)]))
    for (sd,M,tr),L in sorted(G.items(),key=lambda x:(-x[0][2],-x[0][0])):a=np.stack(L);tubes(ms,a[...,:3],a[...,3],sd,mat,wrap=sd>=8,tweak=fl if tr else None)
def blade(ms,o,d,up,L,W,tpl,mat,col,droop=.15,fold=1.,tw=None,extra=False,smooth=False):
    """leaves; when recording only position, colour and the direction of the twig are kept"""
    if REC is not None:
        if not extra:REC['o'].append(np.asarray(o));REC['c'].append(np.asarray(col));REC['t'].append(np.asarray(d if tw is None else tw))
        return
    P.leaves(ms,o,d,up,L,W,tpl,mat,col,droop,fold,None,smooth)
def near_far(ms,p,d,up,L,W,hi,lo,mat,col,droop,fold,tw,zn=3.2,share=.0,rng=None):
    k=p[:,2]<zn
    if share:k|=rng.random(len(p))<share
    if REC is not None:return blade(ms,p,d,up,L,W,lo,mat,col,tw=tw)
    for q,t in((k,hi),(~k,lo)):
        if q.any():blade(ms,p[q],d[q],up[q],L[q],W[q],t,mat,col[q],np.broadcast_to(droop,len(p))[q],np.broadcast_to(fold,len(p))[q],smooth=t is hi)
def balls(ms,p,r,mat,col):
    """small fruit: octahedra with smooth normals"""
    if REC is not None:return
    v=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,1],[0,0,-1.]]);f=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4],[1,0,5],[2,1,5],[3,2,5],[0,3,5]]);n=len(p);V=p[:,None]+v[None]*np.broadcast_to(r,(n,))[:,None,None]
    ms.add(V.reshape(-1,3),(f[None]+np.arange(n)[:,None,None]*6).reshape(-1,3),mat,np.repeat(col,6,0),None,True)
def wash(ms,z,mat):
    """repaint the bark below z (whole ring segments of the trunk)"""
    if mat not in ms.mats:ms.mats.append(mat)
    m=ms.mats.index(mat);base=0;f=[]
    for k,(v,t,q) in enumerate(zip(ms.v,ms.f,ms.m)):
        if ms.mats[q[0]].startswith('bark') and k<3:
            c=v[t-base][...,2].max(1);q[c<z]=m
        base+=len(v)
# ------------------------------------------------------------------ species
def ginkgo(seed,H=12.5,rad=4.5,rt=.175,zf=2.0,limbs=46,open_=False,el=(17,60),lat=1.35,budget=335000,washz=0,leaders=0,lsz=1.12):
    """straight leader, stiff straight limbs in loose tiers rising at a constant angle, no fine twigs: fans sit in rosettes on spurs along every limb, so each limb is a green sausage with sky between"""
    rng=np.random.default_rng(3300+seed);bm='bark_ginkgo';_tex(bm);ms=P.Mesh('ginkgo');M=30;z=np.linspace(-.15,H,M);ph=rng.uniform(0,6,4);w=.05+.02*H/10
    T=np.stack([w*np.sin(z*.55+ph[0])*np.clip(z/4,0,1),w*np.sin(z*.5+ph[1])*np.clip(z/4,0,1),z],1);tr=(rt*(1-np.clip(z/H,0,1)*.97)**.9+.008)
    tz=np.linspace(0,1,M)
    if washz:  # rings that end exactly at the wash line
        z=np.unique(np.concatenate([np.linspace(-.15,washz,9),np.linspace(washz,H,M-8)]));M=len(z);T=np.stack([w*np.sin(z*.55+ph[0])*np.clip(z/4,0,1),w*np.sin(z*.5+ph[1])*np.clip(z/4,0,1),z],1);tr=(rt*(1-np.clip(z/H,0,1)*.97)**.9+.008)
    tubes(ms,T[None],tr[None],22,bm,wrap=True,tweak=P.flare(rng,.22,.45))
    if washz and REC is None:_tex('bark_ginkgow');wash(ms,washz+.01,'bark_ginkgow')
    # limbs in tiers
    q=np.sort(rng.uniform(0,1,limbs)*.35+np.linspace(0,.65,limbs));zl=zf+(H*.95-zf)*q**.95;tier=.55*rng.uniform(.6,1.4);zl=zl+.13*np.sin(zl*2*math.pi/tier);f=(zl-zf)/(H-zf);az=np.arange(limbs)*2.39996+rng.normal(0,.35,limbs)
    prof=rad*np.interp(f,[0,.12,.3,.5,.7,.85,1],[.86,1.,.98,.82,.56,.36,.12]);L=prof*rng.uniform(.68,1.12,limbs);e=np.radians(np.interp(f,[0,.35,.7,1],[el[0],(el[0]*1.2+el[1])/2.2,el[1]*.88,el[1]+8])+rng.normal(0,6,limbs))
    if open_:L*=np.where(rng.random(limbs)<.45,rng.uniform(.3,.6,limbs),rng.uniform(.9,1.15,limbs))
    d=np.stack([np.cos(az)*np.cos(e),np.sin(az)*np.cos(e),np.sin(e)],1);p0=np.stack([np.interp(zl,z,T[:,k]) for k in range(3)],1);rl=np.minimum(np.interp(zl,z,tr)*.62,.012+.0135*L*(rt/.17)**.5);LL=L/np.cos(e)**.55
    A=grow(p0,d,LL,14,rng,trop=lambda t:Z*(.55*t-.18),wander=.16);tubes(ms,A,rl[:,None]*(1-np.linspace(0,1,14)*.86)[None]**.9,8,bm)
    for k in range(leaders):  # old trees carry a few upright secondary stems
        i=int(rng.integers(limbs//6,limbs//2));t0=np.array([rng.uniform(.14,.30)]);p,_=sample(A[i:i+1],np.zeros(1,int),t0);S=grow(p,Z[None]+d[i:i+1]*.9,np.array([(H-p[0,2])*rng.uniform(.55,.8)]),14,rng,trop=Z*.9,wander=.10);tubes(ms,S,(rl[i]*.8*(1-np.linspace(0,1,14)*.9))[None],8,bm);A=np.concatenate([A,S]);LL=np.append(LL,np.linalg.norm(S[0,-1]-S[0,0]));L=np.append(L,LL[-1]);rl=np.append(rl,rl[i]*.8)
    # straight side shoots left and right, mostly level
    n=len(A);c=np.maximum(2,(LL/(.21 if not open_ else .26))).astype(int);i=np.repeat(np.arange(n),c);k=P.cumk(c);t=.16+.82*(k+rng.uniform(.1,.9,len(i)))/c[i];p,tt=sample(A,i,t);s=unit(np.cross(tt,Z)+1e-6);sg=np.where((k%2)>0,1.,-1.)[:,None];lr=rng.uniform(.25,1.,len(i))*np.sqrt(LL[i])*.62*lat*(1.12-t);ang=np.radians(rng.uniform(35,62,len(i)))[:,None]
    dd=unit(tt*np.cos(ang)+s*sg*np.sin(ang)+Z*rng.normal(.12,.24,(len(i),1)));S=grow(p,dd,lr,6,rng,trop=Z*.18,wander=.10);tubes(ms,S,np.minimum(rl[i]*.5,.0035+.0075*lr)[:,None]*(1-np.linspace(0,1,6)*.75)[None],4,bm)
    big=np.where(lr>.45)[0];j=np.repeat(big,3);t2=rng.uniform(.25,.9,len(j));p2,q2=sample(S,j,t2);s2=unit(np.cross(q2,Z)+1e-6);S2=grow(p2,unit(q2*.7+s2*rng.choice([-1,1],len(j))[:,None]*.8+Z*rng.normal(.1,.2,(len(j),1))),lr[j]*rng.uniform(.3,.55,len(j)),4,rng,wander=.1);tubes(ms,S2,np.linspace(.0045,.0018,4)[None]*np.ones((len(j),1)),3,bm)
    # spurs
    def spurs(C,ln,t0,gap,off):
        m=np.maximum(2,ln*(1-t0)/gap).astype(int);i=np.repeat(np.arange(len(C)),m);t=t0+(1-t0)*(P.cumk(m)+rng.uniform(0,1,len(i)))/m[i];p,tt=sample(C,i,t);b=rng.uniform(0,6.283,len(i));_,s,u=frame(tt,np.where(np.abs(tt[:,2:])>.9,[[1,0,0]],[[0,0,1]]));o=s*np.cos(b)[:,None]+u*np.sin(b)[:,None];return p+o*off,tt,o
    u=[];gp=.052 if not open_ else .040
    u.append(spurs(A,LL,.10 if open_ else .30,gp,.02));u.append(spurs(S,lr,.04,gp,.012));u.append(spurs(S2,lr[j]*.42,.04,gp,.01));up_=np.array([T[(z>H*.45)]]);u.append(spurs(up_,np.array([H*.55]),0.,gp*.6,.03))
    if open_:
        lo=np.array([T[(z>zf-.9)&(z<H*.5)]]);u.append(spurs(lo,np.array([H*.4]),0.,.07,.14))
    p,tt,o=(np.concatenate([a[k] for a in u]) for k in range(3));used=ms.tris() if REC is None else 0
    ax=np.interp(p[:,2],z,T[:,0]),np.interp(p[:,2],z,T[:,1]);out=unit(np.stack([p[:,0]-ax[0],p[:,1]-ax[1],0*p[:,0]+.2],1));N=len(p);per=max(2,int(round((budget-used)/2.2/N)));per=min(per,9)
    q=np.repeat(np.arange(N),per);n=len(q);a=unit(o[q]*.8+rnd_unit(rng,n)*.8+out[q]*.35+Z*.15);pet=rng.uniform(.025,.055,n)[:,None];d=unit(a*.9-Z*rng.uniform(.1,.75,(n,1)));up=unit(Z*1.1+a*.6+rng.standard_normal((n,3))*.35);l=rng.uniform(.052,.082,n)*lsz
    col=patchy(rng,p[q],tint(rng,'leaf_j_ginkgo',n,.13,.10,.004),2.2,.13);near_far(ms,p[q]+a*pet,d,up,l,l*rng.uniform(1.0,1.22,n),FAN,FANLO,'leaf_j_ginkgo',col,.12,rng.uniform(-.2,1.8,n),tt[q],zn=3.6,share=.05,rng=rng)
    return ms
def _broad(name,seed,shape=None,**k):
    """plants.broadleaf with this module's bark, crown outline (share of the height -> width factor) and recorder"""
    global SHAPE
    SHAPE=shape;P.tubes,P.skin,P.in_lobes=_rec_tubes,_skin,_shaped
    try:return P.broadleaf(name,seed,**k)
    finally:SHAPE=None;P.tubes,P.skin,P.in_lobes=_tubes,_skin0,_inlobes
def _twigs(ms,sk,rng,n,rmax,cen,rad,out,L,bm,trop,mix,inner,r0,M=4,wander=.22,zlow=0.):
    """leafy shoots on all thin wood, more towards the rim, none below zlow"""
    o,pd,_=P.twig_sites(sk,rng,n,rmax,lambda p:np.clip(np.linalg.norm((p-cen)/rad,axis=1)-inner,.10,1)**1.0*np.where(p[:,2]>zlow,1,1e-6),.55);a,b,c,u=mix;C=grow(o,unit(pd*a+out(o)*b+rnd_unit(rng,n)*c+Z*u),rng.uniform(*L,n),M,rng,trop=trop,wander=wander);tubes(ms,C,np.linspace(r0,r0*.3,M)*np.ones((n,1)),3,bm);return C
def maple(seed,H=8.8,R=4.1,rt=.17,zf=1.9,fork=(6,38,70,1.2,2.8),lob=(46,.24,.36),tw=5600,budget=335000,lean=.05,wave=.08):
    """元宝枫: short trunk forking low into sinuous limbs, broad round dense dome; five-pointed leaves lie level like shingles"""
    bm='bark_maple';_tex(bm);rng,ms,sk,cen,rad,out=_broad('maple',3400+seed,([0,.2,.45,.7,1],[.92,1.12,1.1,.92,.62]),H=H,R=R,rt=rt,zf=zf,barkm=bm,fork=fork,rad_z=.53,lob=lob,att=(4600,1500),D=.22,dk=.44,upw=.13,trunk_wave=wave,tip=.0040,zmin=-.95,zlow=zf-.15,lean=lean)
    Pt=_twigs(ms,sk,rng,tw,.013,cen,rad,out,(.22,.62),bm,(0,0,.05),(.7,.6,.6,.18),.05,.0028,zlow=zf-.1);used=ms.tris() if REC is None else 0;K=int(min(20,max(5,(budget-used)/3.0/tw/.96)));i,p,tt,sd=along(Pt,rng,K,.08,.96,.03,1.57);N=len(p)
    a=unit(tt*rng.uniform(.3,.8,(N,1))+sd*[1,1,.45]+out(p)*.35);pet=rng.uniform(.03,.07,N)[:,None];d=unit(a*[1,1,.5]-Z*rng.uniform(.1,.9,(N,1)));up=unit(Z+out(p)*.45+rng.standard_normal((N,3))*.28);l=rng.uniform(.062,.100,N);col=patchy(rng,p,tint(rng,'leaf_j_maple',N,.15,.13,.004),2.0,.15);y=rng.random(N)<.05;col[y]*=[1.5,1.15,.9]
    near_far(ms,p+a*pet,d,up,l,l*rng.uniform(1.30,1.48,N),MAPHI,MAPLO,'leaf_j_maple',col,.14,rng.uniform(.2,2.2,N),tt,zn=3.2,share=.03,rng=rng)
    k=rng.choice(N,520);s=unit(np.cross(tt[k],Z)+rng.standard_normal((520,3))*.4);o=p[k]-Z*.05
    for sg in(1,-1):blade(ms,o,unit(s*sg*.55-Z*.75),unit(s*sg+Z*.3),np.full(520,.036),np.full(520,.013),ELLO,'leaf_j_samara',tint(rng,'leaf_j_samara',520,.12,.1),0,.3,extra=True)
    return ms
def palmate(ms,o,d,up,L,rng,col,near):
    """leaf of 7 (some 5) hanging leaflets on a long stalk: the middle ones longest"""
    n=len(o);d,s,u=frame(d,up);A=np.radians([0,42,-42,83,-83,122,-122]);S=np.array([1.,.94,.94,.76,.76,.50,.50]);nl=np.where(rng.random(n)<.72,7,5);K=7;an=A[None]+rng.normal(0,.07,(n,K));dr=rng.uniform(.25,.85,(n,1))+.12*(1-S[None])
    ld=d[:,None]*np.cos(an)[...,None]+s[:,None]*np.sin(an)[...,None]-u[:,None]*dr[...,None];lu=u[:,None]+(d[:,None]*np.cos(an)[...,None]+s[:,None]*np.sin(an)[...,None])*dr[...,None]+rng.normal(0,.10,(n,K,3));sz=L[:,None]*S[None]*rng.uniform(.9,1.1,(n,K));keep=(np.arange(K)[None]<np.where(near,nl,5)[:,None]);nr=np.repeat(near[:,None],K,1)
    lc=np.repeat(col[:,None],K,1)*np.exp(rng.standard_normal((n,K,1))*.06);oo=np.repeat(o[:,None],K,1)
    for q,t in((keep&nr,OBL),(keep&~nr,OBOLO)):
        if q.any():blade(ms,oo[q],unit(ld[q]),unit(lu[q]),sz[q],sz[q]*rng.uniform(.29,.36,q.sum()),t,'leaf_j_aesculus',lc[q],.22,rng.uniform(.6,1.8,q.sum()))
def horsechestnut(seed,H=12.,R=3.8,rt=.21,zf=2.7,fork=(12,26,48,1.6,3.2),lob=(54,.22,.33),tw=3500,budget=340000,spikes=70):
    """七叶树: straight stem, dense egg-shaped crown of stout limbs that sweep down and turn up at the ends; big hand-shaped leaves in whorls, layered; faded flower candles on top"""
    bm='bark_aesculus';_tex(bm);rng,ms,sk,cen,rad,out=_broad('horsechestnut',3500+seed,([0,.25,.5,.75,1],[.85,1.08,1.08,.92,.62]),H=H,R=R,rt=rt,zf=zf,barkm=bm,fork=fork,rad_z=.52,lob=lob,att=(4800,1300),D=.27,dk=.52,upw=.10,trunk_wave=.045,tip=.0065,zmin=-.95,zlow=zf-.5,leader=True,lean=.012)
    Pt=_twigs(ms,sk,rng,tw,.021,cen,rad,out,(.25,.6),bm,(0,0,.9),(.7,.8,.35,.10),.10,.0060,M=4,wander=.12,zlow=zf-.4);used=ms.tris() if REC is None else 0
    # opposite pairs crowded at the shoot end, each pair turned by 90 degrees
    per=int(np.clip((budget-used)/tw/12.2,4,9));t=np.tile(np.linspace(1.,.45,per),tw);i=np.repeat(np.arange(tw),per);k=np.tile(np.arange(per),tw);p,tt=sample(Pt,i,t);_,s,u=frame(tt,np.where(np.abs(tt[:,2:])>.9,[[1,0,0]],[[0,0,1]]));r=k*math.pi+(k//2)*math.pi/2+rng.uniform(0,6.28,tw)[i]+rng.normal(0,.2,len(i));sd=s*np.cos(r)[:,None]+u*np.sin(r)[:,None];N=len(p)
    a=unit(sd+tt*(.25+.6*(t[:,None]-.4))+out(p)*.45+Z*.18);pet=rng.uniform(.08,.15,N)[:,None];o=p+a*pet;d=unit(a*[1,1,.25]-Z*.12);up=unit(Z+out(p)*.35+rng.standard_normal((N,3))*.16);L=rng.uniform(.135,.205,N);col=patchy(rng,p,tint(rng,'leaf_j_aesculus',N,.14,.12,.002),2.6,.15)
    if REC is not None:blade(ms,o,d,up,L,L,ELLO,'leaf_j_aesculus',col,tw=tt)
    else:
        palmate(ms,o,d,up,L,rng,col,o[:,2]<4.);P.leaves(ms,p,a,sd,pet[:,0],.006,P.TRI,'leaf_j_aesculus',col*[1.3,1.1,.9],0,0)
    if spikes and REC is None:
        e=Pt[:,-1];w=np.clip(((e-cen)/rad)[:,2]+.35,0,None)*np.linalg.norm((e-cen)/rad,axis=1)**3;j=rng.choice(tw,spikes,replace=False,p=w/w.sum());h=rng.uniform(.20,.32,spikes);d0=unit(Z*1.5+out(e[j])*.5);C=grow(e[j],d0,h+.06,5,rng,wander=.05);tubes(ms,C,np.linspace(.004,.002,5)[None]*np.ones((spikes,1)),3,'leaf_j_fruit')
        m=64;ii=np.repeat(np.arange(spikes),m);tq=np.tile(np.linspace(.18,1,m),spikes);p,tt=sample(C,ii,tq);v=unit(rnd_unit(rng,len(ii))*[1,1,.4]);l=.030*(1.15-.6*tq)*rng.uniform(.7,1.2,len(ii));blade(ms,p,v,unit(Z+rnd_unit(rng,len(ii))*.5),l,l*.9,ELLO,'leaf_j_flower',tint(rng,'leaf_j_flower',len(ii),.12,.05),.1,1.,extra=True)
    return ms
def magnolia(seed,H=7.,R=2.5,rt=.115,zf=1.5,fork=(12,36,58,.9,2.),lob=(34,.22,.34),tw=2100,budget=200000,leader=True,lean=.03,rz=.53):
    """玉兰: smooth pale grey stem, regular ascending limbs, upright egg crown, big blunt leaves (widest near the tip) set singly, furry buds at the shoot ends"""
    bm='bark_magnolia';_tex(bm);rng,ms,sk,cen,rad,out=_broad('magnolia',3600+seed,([0,.25,.5,.75,1],[.9,1.08,1.05,.9,.62]),H=H,R=R,rt=rt,zf=zf,barkm=bm,fork=fork,rad_z=rz,lob=lob,att=(2600,700),D=.19,dk=.40,upw=.22,trunk_wave=.04,tip=.0052,zmin=-.85,zlow=max(.9,zf-.3),leader=leader,lean=lean)
    Pt=_twigs(ms,sk,rng,tw,.014,cen,rad,out,(.18,.5),bm,(0,0,.5),(.85,.6,.4,.30),.08,.0038,wander=.14,zlow=max(.9,zf-.3));used=ms.tris() if REC is None else 0;K=int(np.clip((budget-used)/tw/4.2,5,18));i,p,tt,sd=along(Pt,rng,K,.05,.97,.03,2.4);N=len(p)
    a=unit(tt*rng.uniform(.35,.9,(N,1))+sd+out(p)*.25+Z*.10);d=unit(a-Z*rng.uniform(-.1,.35,(N,1)));up=unit(Z*.9+out(p)*.5+rng.standard_normal((N,3))*.38);l=rng.uniform(.095,.150,N);col=patchy(rng,p,tint(rng,'leaf_j_magnolia',N,.16,.12,.003),1.8,.14)
    near_far(ms,p+a*.018,d,up,l,l*rng.uniform(.52,.64,N),OBO,OBOLO,'leaf_j_magnolia',col,.13,rng.uniform(.4,2.,N),tt,zn=5.,share=.3,rng=rng)
    m=int(tw*.4);j=rng.choice(tw,m,replace=False);t=unit(Pt[j,-1]-Pt[j,-2]);
    if REC is None:C=np.stack([Pt[j,-1]-t*.004,Pt[j,-1]+t*.008,Pt[j,-1]+t*.024],1);tubes(ms,C,np.array([.003,.0062,.001])[None]*np.ones((m,1)),4,'leaf_j_bud')
    return ms
def crabapple(seed,H=4.8,R=1.25,rt=.080,zf=.40,fork=(7,72,86,1.4,2.8),lob=(30,.24,.36),tw=2900,budget=215000,rz=.55,upw=.34,fruit=260,wave=.05,zlow=1.05,lean=.03,shape=([0,.3,.65,1],[.55,.8,1.12,1.05])):
    """海棠: 西府 forks near the ground into steep sinuous limbs, narrow vase; the other form is a wider round head. Small elliptic glossy leaves in tufts on spurs, hard green fruit on long stalks in threes"""
    bm='bark_crab';_tex(bm);rng,ms,sk,cen,rad,out=_broad('crabapple',3700+seed,shape,H=H,R=R,rt=rt,zf=zf,barkm=bm,fork=fork,rad_z=rz,lob=lob,att=(2400,800),D=.13,dk=.27,upw=upw,trunk_wave=wave,tip=.0032,zmin=-.80,zlow=zlow,lean=lean)
    Pt=_twigs(ms,sk,rng,tw,.010,cen,rad,out,(.12,.40),bm,(0,0,.25),(.8,.45,.55,.35),.05,.0024,zlow=zlow-.1);used=ms.tris() if REC is None else 0;K=int(np.clip((budget-used)/tw/3.1,6,30));K3=K//3;i,p,tt,sd=along(Pt,rng,K3,.05,.98,.05,2.4);q=np.repeat(np.arange(len(p)),3);N=len(q);v=rnd_unit(rng,N)  # tufts of three on spurs
    a=unit(tt[q]*rng.uniform(.2,.7,(N,1))+sd[q]*.8+v*.55+out(p[q])*.2+Z*.12);d=unit(a-Z*rng.uniform(-.1,.55,(N,1)));up=unit(Z+out(p[q])*.55+rng.standard_normal((N,3))*.35);l=rng.uniform(.045,.082,N);col=patchy(rng,p[q],tint(rng,'leaf_j_crab',N,.17,.13,.006),1.1,.14)
    near_far(ms,p[q]+a*.022,d,up,l,l*rng.uniform(.44,.56,N),ELL,ELLO,'leaf_j_crab',col,.15,rng.uniform(.4,2.,N),tt[q],zn=2.4,share=.2,rng=rng)
    if fruit and REC is None:
        j=np.repeat(rng.choice(len(p),fruit),3);o=p[j];e=o+unit(rnd_unit(rng,len(j))*[1,1,.5]+out(o)*.5+Z*.1)*rng.uniform(.03,.045,(len(j),1))-Z*.012;tubes(ms,np.stack([o,(o+e)/2+Z*.006,e],1),np.full((len(j),3),.0009),3,'leaf_j_fruit');balls(ms,e,rng.uniform(.0055,.0085,len(j)),'leaf_j_fruit',tint(rng,'leaf_j_fruit',len(j),.12,.15)*np.where(rng.random((len(j),1))<.25,[[1.7,.75,.8]],[[1,1,1]]))
    return ms
def peach(seed,H=5.2,R=2.4,rt=.09,zf=.45,fork=(5,48,72,1.,2.2),lob=(32,.24,.36),tw=2900,budget=215000,leaf=(.075,.125,.20,.26),bm='bark_peach',rz=.55,upw=.14,wave=.07,droop=.35,fruit=60,zlow=1.2,lean=.06,col=None,shape=([0,.3,.7,1],[.8,.95,1.08,1.0])):
    """桃: 山桃 = several shining red-brown stems from the ground, thin wiry shoots, narrow long-pointed hanging leaves; 碧桃 = dark short trunk, open bowl of a crown, longer leaves"""
    _tex(bm);rng,ms,sk,cen,rad,out=_broad('peach',3800+seed,shape,H=H,R=R,rt=rt,zf=zf,barkm=bm,fork=fork,rad_z=rz,lob=lob,att=(2400,800),D=.14,dk=.29,upw=upw,trunk_wave=wave,tip=.0030,zmin=-.72,zlow=zlow,lean=lean)
    Pt=_twigs(ms,sk,rng,tw,.010,cen,rad,out,(.18,.52),bm,(0,0,-.1),(.8,.55,.5,.25),.05,.0022,zlow=zlow-.1);used=ms.tris() if REC is None else 0;K=int(np.clip((budget-used)/tw/2.9,6,30));i,p,tt,sd=along(Pt,rng,K,.06,.97,.03,2.4);N=len(p)
    a=unit(tt*rng.uniform(.4,1.,(N,1))+sd*.9+out(p)*.15);d=unit(a-Z*rng.uniform(droop*.3,droop*2.4,(N,1)));up=unit(Z*.8+out(p)*.7+rng.standard_normal((N,3))*.35);l=rng.uniform(leaf[0],leaf[1],N);c=patchy(rng,p,tint(rng,'leaf_j_peach' if col is None else col,N,.16,.13,.006),1.2,.14)
    near_far(ms,p+a*.010,d,up,l,l*rng.uniform(leaf[2],leaf[3],N),LAN,LANLO,'leaf_j_peach',c,.22,rng.uniform(.5,2.2,N),tt,zn=2.4,share=.15,rng=rng)
    if fruit and REC is None:j=rng.choice(N,fruit);balls(ms,p[j]-Z*.012+sd[j]*.012,rng.uniform(.010,.015,fruit),'leaf_j_fruit',tint(rng,(.135,.185,.055),fruit,.1,.1))
    return ms
# ------------------------------------------------------------------ the assets
SPECIES=dict(
  ginkgo_0=(ginkgo,dict(seed=0)),                                                                   # avenue tree, 主楼 axis and 清华路
  ginkgo_1=(ginkgo,dict(seed=13,H=9.4,rad=4.6,rt=.155,zf=2.3,limbs=30,open_=True,el=(24,56),lat=1.0,lsz=1.22)),  # pruned open tree in front of 综体
  ginkgo_2=(ginkgo,dict(seed=2,H=15.5,rad=6.3,rt=.31,zf=2.6,limbs=50,el=(14,56),leaders=4,lsz=1.38)),         # old tree, 工字厅
  ginkgo_3=(ginkgo,dict(seed=5,H=13.4,rad=4.3,rt=.19,zf=2.4,limbs=44)),                           # second avenue tree
  ginkgo_wash_0=(ginkgo,dict(seed=3,H=11.5,rad=4.2,rt=.16,washz=1.12)),
  ginkgo_wash_1=(ginkgo,dict(seed=4,H=12.8,rad=4.6,rt=.18,limbs=42,washz=1.08)),
  maple_0=(maple,dict(seed=0)),maple_1=(maple,dict(seed=1,H=9.8,R=5.0,rt=.235,zf=1.6,fork=(4,34,62,2.,3.4),wave=.14,lean=.08,tw=6200)),
  horsechestnut_0=(horsechestnut,dict(seed=0)),horsechestnut_1=(horsechestnut,dict(seed=1,H=7.6,R=2.6,rt=.115,zf=1.9,fork=(10,28,50,.9,1.9),lob=(36,.22,.33),tw=1700,budget=190000,spikes=24)),
  magnolia_0=(magnolia,dict(seed=0)),magnolia_1=(magnolia,dict(seed=1,H=5.2,R=2.2,rt=.085,zf=.5,fork=(4,55,74,1.,2.),leader=False,tw=1500,budget=155000,rz=.55)),
  crabapple_0=(crabapple,dict(seed=0)),crabapple_1=(crabapple,dict(seed=1,H=4.4,R=2.25,rt=.095,zf=1.0,fork=(5,38,62,.8,1.6),upw=.12,rz=.52,zlow=1.2,wave=.09,lean=.07,shape=([0,.3,.6,1],[.9,1.05,1.05,.8]),tw=3100)),
  peach_0=(peach,dict(seed=0)),peach_1=(peach,dict(seed=1,H=3.3,R=1.95,rt=.085,zf=.75,fork=(4,30,54,.6,1.3),leaf=(.095,.150,.21,.27),bm='bark_peachd',rz=.50,upw=.06,droop=.5,tw=2400,budget=180000,zlow=1.0,wave=.09)))
def kind_of(name):return name.rsplit('_',1)[0].replace('_wash','')
# ------------------------------------------------------------------ card atlases
UNIT=dict(ginkgo=.62,maple=.76,horsechestnut=.88,magnolia=.66,crabapple=.42,peach=.48)   # metres shown by one tuft of the lod 1 atlas
def _sprig(kind,rng,ox,oy):
    """one tuft filling a unit square seen face on, stem starting at the bottom edge; sizes divided by UNIT"""
    ms=P.Mesh('sprig');U=1/UNIT[kind];F=-np.array([0,1.,0]);flat=np.array([1,.4,1]);bm='bark_magnolia' if kind=='magnolia' else 'bark_ginkgo' if kind=='ginkgo' else 'plant_bark';lm=LEAFMAT[kind];_tex('bark_magnolia','bark_ginkgo');P._tex()
    a=grow(np.array([[0,0,-.49]]),Z[None],.86,12,rng,wander=.05 if kind=='ginkgo' else .20);_tubes(ms,a,np.linspace(.013,.004,12)[None],5,bm)
    def side(k,lo,hi,A,t0=.10,jit=.2,z=0):
        t=np.linspace(t0,.97,k);p,tt=sample(a,np.zeros(k,int),t);sg=np.where(np.arange(k)%2,1.,-1.);an=np.radians(rng.uniform(lo,hi,k));d=np.stack([np.sin(an)*sg,rng.normal(0,jit,k),np.cos(an)],1);L=np.interp(t,[0,.35,1],A)*rng.uniform(.8,1.12,k);Q=grow(p,d,L,6,rng,wander=.05 if kind=='ginkgo' else .18,trop=Z*z);_tubes(ms,Q,np.linspace(.0060,.002,6)*np.ones((k,1)),3,bm);return Q,L
    if kind=='ginkgo':
        Q,L=side(8,48,66,[.40,.40,.10]);C=np.concatenate([np.repeat(np.arange(8),6),np.full(8,-1)]);t=rng.uniform(0,1,len(C));p=np.empty((len(C),3));tt=p.copy();k=C>=0;p[k],tt[k]=sample(Q,C[k],t[k]);p[~k],tt[~k]=sample(a,np.zeros((~k).sum(),int),t[~k]*.75+.25);q=np.repeat(np.arange(len(p)),3);n=len(q);v=rnd_unit(rng,n)*flat;l=rng.uniform(.058,.082,n)*U;P.leaves(ms,p[q]+v*.045*U,unit(v+tt[q]*.2-Z*.25),F+rng.standard_normal((n,3))*.5,l,l*1.12,FANHI,lm,tint(rng,lm,n,.17,.10),.1,rng.uniform(0,1.8,n))
    elif kind=='maple':
        Q,L=side(10,40,72,[.34,.42,.14]);i,p,tt,sd=along(Q,rng,7,.08,1.,.03,3.1);n=len(p);v=rnd_unit(rng,n)*flat;l=rng.uniform(.075,.105,n)*U;P.leaves(ms,p+sd*flat*.05,unit(tt*.5+sd*flat+v*.35-Z*.15),F+rng.standard_normal((n,3))*.42,l,l*1.4,MAPHI,lm,tint(rng,lm,n,.18,.13),.1,rng.uniform(.2,1.8,n))
    elif kind=='horsechestnut':
        Q,L=side(5,38,66,[.28,.32,.14],.18);E=np.concatenate([Q[:,-1],a[:,-1],Q[:3,3]]);q=np.repeat(np.arange(len(E)),4);n=len(q);r=np.tile(np.arange(4),len(E))*1.571+rng.uniform(0,6.28,len(E))[q];d=np.stack([np.cos(r),rng.normal(-.2,.25,n),np.sin(r)],1);o=E[q]+d*rng.uniform(.05,.11,n)[:,None]*U-[0,.02,0];o=o*.93;l=rng.uniform(.115,.155,n)*U;palmate(ms,o,unit(d+rng.standard_normal((n,3))*.2-Z*.25),F+Z*.35+rng.standard_normal((n,3))*.3,l,rng,tint(rng,lm,n,.18,.12),np.ones(n,bool))
    elif kind=='magnolia':
        Q,L=side(8,32,58,[.32,.40,.14]);i,p,tt,sd=along(Q,rng,6,.08,1.,.03,2.4);n=len(p);v=rnd_unit(rng,n)*flat;l=rng.uniform(.105,.150,n)*U;P.leaves(ms,p+sd*flat*.02,unit(tt*.6+sd*flat+v*.25),F+rng.standard_normal((n,3))*.45,l,l*.58,OBO,lm,tint(rng,lm,n,.18,.12),.1,rng.uniform(.4,2.,n))
    elif kind=='crabapple':
        Q,L=side(10,28,58,[.34,.42,.16]);i,p,tt,sd=along(Q,rng,11,.04,1.,.03,2.4);n=len(p);v=rnd_unit(rng,n)*flat;l=rng.uniform(.048,.078,n)*U;P.leaves(ms,p+sd*flat*.03,unit(tt*.6+sd*flat*.8+v*.5),F+rng.standard_normal((n,3))*.45,l,l*.52,ELL,lm,tint(rng,lm,n,.18,.13),.1,rng.uniform(.4,2.,n))
    else:
        Q,L=side(12,28,60,[.34,.42,.16]);i,p,tt,sd=along(Q,rng,12,.04,1.,.03,2.4);n=len(p);v=rnd_unit(rng,n)*flat;l=rng.uniform(.085,.130,n)*U;P.leaves(ms,p+sd*flat*.01,unit(tt*.6+sd*flat*.8+v*.3-Z*.45),F+rng.standard_normal((n,3))*.45,l,l*.23,LAN,lm,tint(rng,lm,n,.18,.13),.15,rng.uniform(.4,2.,n))
    o=ms.build();o.scale=(.94,)*3;o.location=(ox,0,oy);return o
FARSIZE={}
def _chunk(kind,rng,ox,oy):
    """a round piece of the real lod 2 crown, scaled to fill the cell"""
    o=_chunk.src;me=o.data;S=FAR[kind]
    if _chunk.k is None:
        n=len(me.polygons);v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);f=np.empty(n*3,np.int32);me.loops.foreach_get('vertex_index',f);f=f.reshape(-1,3);m=np.empty(n,np.int32);me.polygons.foreach_get('material_index',m);c=np.empty(len(v)*4,np.float32);me.color_attributes['Col'].data.foreach_get('color',c);_chunk.k=(v,f,m,c.reshape(-1,4)[:,:3],v[f].mean(1))
    v,f,m,c,fc=_chunk.k;names=[q.name for q in me.materials];leaf=np.array([q.startswith('leaf') for q in names])[m];L=fc[leaf];cen=L.mean(0);best=None
    for _ in range(14):  # a well filled place in the outer half of the crown, seen from outside
        q=L[rng.integers(len(L))];d=unit((q-cen)*[1,1,.4]);n=(np.linalg.norm(L-q,axis=1)<S*.45).sum()
        if best is None or n>best[0]:best=(n,q,d)
    _,q,d=best;s=unit(np.cross(d,Z));u=np.cross(s,d);w=(fc-q)@np.stack([-s,-d,u],1);nz=P.Fbm(rng,S*.6,2)(w)*.10+1;k=np.linalg.norm(w/[1,.8,1],axis=1)<S*.47*nz;vv=((v-q)@np.stack([-s,-d,u],1))/S;ms=P.Mesh('chunk')
    for j in np.unique(m[k]):
        if names[j] not in LEAVES:continue
        g=f[k&(m==j)];ms.add(vv[g].reshape(-1,3),np.arange(len(g)*3).reshape(-1,3),names[j],c[g].reshape(-1,3))
    o=ms.build();o.location=(ox,0,oy);return o
FAR=dict(ginkgo=2.1,maple=1.9,horsechestnut=2.1,magnolia=1.5,crabapple=1.0,peach=1.1)      # metres shown by one far cell
def atlas(kind,far=False,force=False):
    n=kind+('_far' if far else '');path=TEX+f'leaf_{n}.png'
    if os.path.exists(path) and not force:return n
    old=P._sprig;o=None;hidden=[q for q in bpy.context.view_layer.objects]
    try:
        if far:o=make(kind+'_0',2);_chunk.src=o;_chunk.k=None;P._sprig=lambda k,r,x,y:_chunk(kind,r,x,y)
        else:P._sprig=lambda k,r,x,y:_sprig(kind,r,x,y)
        P.card_texture(n,512 if far else 1024)
    finally:
        P._sprig=old
        if o is not None:bpy.data.objects.remove(o)
    print('ATLAS',n,flush=True);return n
# ------------------------------------------------------------------ light versions
#            lod1: cards, card width/height in cells, cell stretch z; lod0: cards, w, h
CARDS=dict(ginkgo=(2600,1.45,1.5,.85,185,1.22,1.2),maple=(2050,1.55,1.5,.9,185,1.42,1.36),horsechestnut=(2400,1.55,1.55,.9,185,1.42,1.36),magnolia=(1900,1.6,1.6,1.,165,1.38,1.38),crabapple=(1500,1.5,1.5,1.,165,1.36,1.36),peach=(1300,1.45,1.45,1.,165,1.25,1.25))
def _wood(ms,recs,budget,far):
    """the thickest and longest members first until the triangles are spent"""
    T=[]
    for _,Pt,R,mat,tw,wrap in recs:
        if mat.startswith('leaf'):continue
        for q in range(len(Pt)):T.append((R[q].max()*np.linalg.norm(np.diff(Pt[q],axis=0),axis=1).sum()**.6,Pt[q],R[q],mat,tw if wrap and tw else None))
    T.sort(key=lambda t:-t[0]);used=0
    for k,(_,p,r,mat,tw) in enumerate(T):
        rm=r.max();m=(5 if far else 11) if k==0 else (3 if far else 6 if rm>.05 else 4 if rm>.02 else 3);sd=(5 if far else 9) if k==0 else 3 if far else 6 if rm>.06 else 4 if rm>.03 else 3;n=2*sd*(m-1)
        if used+n>budget:
            if far or used>budget*.97:break
            continue
        s=np.linspace(0,len(p)-1,m)
        if k==0:s=(np.linspace(0,1,m)**1.5)*(len(p)-1)
        i=np.unique(s.round().astype(int));_tubes(ms,p[i][None],r[i][None],sd,mat,wrap=k==0,tweak=tw if not far else None);used+=n
def card_mat(tn):
    """stills version of card_<kind>: half reflecting, half letting the light through, so a card is never black on one side; the web page builds its own material from the same name"""
    n='card_'+tn
    if n in kit._m:return kit._m[n]
    m=bpy.data.materials.new(n);kit._m[n]=m;m.use_nodes=True;nt=m.node_tree;N=nt.nodes.new;L=nt.links.new;b=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];i=N('ShaderNodeTexImage');i.image=bpy.data.images.load(TEX+f'leaf_{tn}.png',check_existing=True);v=N('ShaderNodeVertexColor');v.layer_name='Col'
    x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1.;L(i.outputs[0],x.inputs[6]);L(v.outputs[0],x.inputs[7]);k=N('ShaderNodeVectorMath');k.operation='SCALE';k.inputs['Scale'].default_value=CARDK;L(x.outputs[2],k.inputs[0]);L(k.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;b.inputs['Specular IOR Level'].default_value=.2
    t=N('ShaderNodeBsdfTranslucent');tc=N('ShaderNodeVectorMath');tc.operation='MULTIPLY';tc.inputs[1].default_value=(1.35,1.42,.62);L(k.outputs[0],tc.inputs[0]);L(tc.outputs[0],t.inputs[0]);mx=N('ShaderNodeMixShader');mx.inputs[0].default_value=.46;L(b.outputs[0],mx.inputs[1]);L(t.outputs[0],mx.inputs[2])
    g=N('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.42;L(i.outputs[1],g.inputs[0]);tr=N('ShaderNodeBsdfTransparent');m2=N('ShaderNodeMixShader');L(g.outputs[0],m2.inputs[0]);L(tr.outputs[0],m2.inputs[1]);L(mx.outputs[0],m2.inputs[2]);L(m2.outputs[0],out.inputs[0]);return m
CARDK=.80
def light(name,lod):
    global REC
    fn,kw=SPECIES[name];kind=kind_of(name);far=lod<=0;tn=atlas(kind,far);card_mat(tn);REC=dict(o=[],c=[],t=[],w=[])
    try:fn(**kw);rec=REC
    finally:REC=None
    c1=CARDS[kind];target,cw,ch,zs=(c1[4],c1[5],c1[6],.95) if far else c1[:4];ms=P.Mesh(f'lod{lod}_{name}');rng=np.random.default_rng(9000+sum(map(ord,name)));o,c,t=(np.concatenate(rec[k]).astype(float) for k in 'oct');_wood(ms,rec['w'],115 if far else 1500,far)
    if kw.get('washz'):
        _tex('bark_ginkgow')
        for v,f in((ms.v[0],ms.f[0]),):  # the light trunk gets a ring at the wash line
            z=v[:,2];S=np.unique(np.round(z,3));
        wz=kw['washz'];v=ms.v[0];k=np.argmin(np.abs(v[:,2]-wz));ring=np.abs(v[:,2]-v[k,2])<.02;v[ring,2]=wz;wash(ms,wz+.03,'bark_ginkgow')
    lo=o.min(0);a,b=.05,4.;K=np.array([1,4096,4096**2]);cell=lambda h:np.floor((o-lo)/[h,h,h*zs]).astype(np.int64)@K
    for _ in range(24):h=(a+b)/2;a,b=(h,b) if np.unique(cell(h)).size>target*1.16 else (a,h)
    ids,inv,cnt=np.unique(cell(h),return_inverse=True,return_counts=True);n=len(ids);p,col,tw=(np.zeros((n,3)) for _ in range(3));t=np.where(((t*(o-o.mean(0))).sum(1)<0)[:,None],-t,t)
    for A,B_ in((p,o),(col,c),(tw,t)):np.add.at(A,inv,B_);A/=cnt[:,None]
    keep=np.argsort(-cnt+rng.uniform(0,.2,n)*cnt.max())[:target];mid=(np.percentile(o,3,0)+np.percentile(o,97,0))/2;ext=np.maximum((np.percentile(o,97,0)-np.percentile(o,3,0))/2,.1);dep=np.clip(np.linalg.norm((p-mid)/ext,axis=1),0,1)
    base=col.mean(1,keepdims=True);g=np.clip(base/base.mean()*.86,.6,1)*np.clip(col/base/(c.mean(0)/c.mean()),.85,1.15);z0,z1=o[:,2].min(),o[:,2].max();g=np.clip(g*(.50+.58*dep**1.5)[:,None]*(.93+.10*np.clip((p[:,2:]-z0)/(z1-z0)*2-1,-1,1)),0,1);p,g,tw,q=p[keep],g[keep],unit(tw[keep]),cnt[keep];n=len(p)
    cen=np.array([o[:,0].mean(),o[:,1].mean(),z0+(z1-z0)*.35]);out=unit(p-cen+rng.standard_normal((n,3))*1e-3);R=rnd_unit(rng,n)
    if kind=='ginkgo':up=unit(tw*1.0+out*.35+R*.25);nr=unit(Z*.55+out*.35+R*.9)
    elif kind=='maple':up=unit(out*.8+R*.6);nr=unit(Z*.7+out*.4+R*.8)
    elif kind=='horsechestnut':up=unit(out*.5+Z*.4+R*.4);nr=unit(Z*.45+out*.55+R*.75)
    else:up=unit(tw*.6+out*.5+Z*.25+R*.4);nr=unit(out*.35+R)
    if far:nr=unit(out*.55*[1,1,.5]+R*.8*[1,1,.45]);up=unit(Z+out*.4+R*.35)
    s=unit(np.cross(up,nr));gv=np.cross(s,up);s[(gv*out).sum(1)<0]*=-1;sz=(h*rng.uniform(.88,1.18,n)*np.clip(q/np.median(q),.45,1.5)**.22)[:,None];w=s*sz*cw/2;tt=up*sz*ch/2;V=np.stack([p-w-tt,p+w-tt,p+w+tt,p-w+tt],1);nv=unit(unit(V-cen)+Z*.25+(nr*np.sign((nr*out).sum(1))[:,None]*.32)[:,None])
    q=rng.integers(0,4,n);u0=(q%2)*.5;v0=(q//2)*.5;e=.004;uv=np.stack([np.stack([u0+e,v0+e],1),np.stack([u0+.5-e,v0+e],1),np.stack([u0+.5-e,v0+.5-e],1),np.stack([u0+e,v0+.5-e],1)],1)
    ms.add(V.reshape(-1,3),(np.array([[0,1,2],[0,2,3]])[None]+np.arange(n)[:,None,None]*4).reshape(-1,3),'card_'+tn,np.repeat(g,4,0),uv.reshape(-1,2),True,nv.reshape(-1,3));print('LOD',lod,name,'cell',round(h,2),'card m',round(h*cw,2),'tris',ms.tris(),flush=True);return ms.build(normals=True)
def make(name,lod):
    fn,kw=SPECIES[name]
    if lod>=2:o=fn(**kw).build();o.name=name;return o
    return light(name,lod)
ASSETS={n:(lambda lod,n=n:make(n,lod)) for n in SPECIES}
from tree_tune import tuned
ASSETS=tuned(ASSETS)                                     # lod 1 and 0 corrected to the colour and density of lod 2
def build():
    x=0.;L=os.environ.get('TF','').split(',') if os.environ.get('TF') else list(ASSETS);lod=[int(q) for q in os.environ.get('TF_LOD','2').split(',')];gap=float(os.environ.get('GAP','2'));R=[]
    for n in L:
        for l in lod:
            t=time.time();o=ASSETS[n](l);w=max(o.dimensions[0],.5);x+=w/2;o.location.x=x;x+=w/2+gap;print('ASSET',n,l,len(o.data.polygons),'faces',[round(q,1) for q in o.dimensions],round(time.time()-t,1),'s x',round(o.location.x,1),flush=True);R.append(o)
    m=R[0].location.x+(R[-1].location.x-R[0].location.x)/2
    for o in R:o.location.x-=m
    return R
def seeds():
    """TF=name, SEEDS=a,b,c: the same recipe with other random seeds"""
    fn,kw=SPECIES[os.environ['TF']];x=0.;S=[int(q) for q in os.environ['SEEDS'].split(',')];g=float(os.environ.get('GAP','8'))
    for k,q in enumerate(S):o=fn(**{**kw,'seed':q}).build();o.location.x=(k-(len(S)-1)/2)*g;print('ASSET seed',q,len(o.data.polygons),[round(d,1) for d in o.dimensions],flush=True)
def row():
    """five instances of one tree, 5.5 m apart along x"""
    rng=np.random.default_rng(1);l=int(os.environ.get('TF_LOD','2'));A=[ASSETS[n](l) for n in os.environ['TF'].split(',')];g=float(os.environ.get('GAP','5.5'))
    for k in range(5):P.inst(A[k%len(A)],(k-2)*g,0,rng.uniform(0,360),rng.uniform(.93,1.07))
    for a in A:a.location.z=-80
def textures():
    for n in TEXTURES:TEXTURES[n]()
