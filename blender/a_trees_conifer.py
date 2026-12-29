"""Conifers and bamboo of the campus, one model per species: cedar 雪松, juniper 桧柏, metasequoia 水杉, arborvitae 侧柏, lacebark 白皮松, redpine 油松, bamboo 竹, hedge_juniper 桧柏绿篱.
ASSETS['<kind>_<n>'](lod) -> one object at the origin. lod 2: modelled needles and scale sprays (<=350k triangles), 1: <=7k with spray cards, 0: <=500 with limb cards.
Wood grows limb by limb with the branching rule of the species; the cards of lod 1 and 0 sit on the same limbs, so all levels keep one silhouette.
Cards: tex/leaf_<kind>.png is a 2x2 atlas (stem at the middle of the lower edge); tiles 0-2 are single sprays (lod 1), tile 3 is a whole limb or clump (lod 0). Made by  blender -b -P blender/a_trees_conifer.py -- cards [kind..] ; bark by  -- bark [name..]"""
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import kit,plants
from kit import PLAIN,SIZE,TEX
from plants import Z,LEAF,CARD,Mesh,Fbm,unit,rnd_unit,grow,sample,tubes,flare,frame,fringe,leaves,tint,along,patchy,cumk,KITE,LENS,_blur_noise,_save
pi=math.pi
# ------------------------------------------------------------------ materials
LEAF.update(leaf_cedar=((.066,.116,.064),.55,.16),leaf_juniper=((.084,.106,.034),.62,.15),leaf_metasequoia=((.096,.178,.037),.5,.42),leaf_arborvitae=((.078,.128,.030),.6,.22),
  leaf_lacebark=((.100,.158,.050),.45,.18),leaf_redpine=((.090,.150,.046),.45,.16),leaf_bamboo=((.115,.205,.038),.42,.42),leaf_hedge_juniper=((.058,.092,.026),.6,.16))
for _k in('cedar','juniper','metasequoia','arborvitae','lacebark','redpine','bamboo','hedge_juniper'):
    _c,_r,_t=LEAF['leaf_'+_k];PLAIN['leaf_'+_k]=(_c,_r,0)
CARD.update({k:(.03,2900,1.,1.,1.) for k in('metasequoia','arborvitae','lacebark','redpine','bamboo','hedge_juniper')})
PLAIN['bamboo_culm']=((.125,.205,.050),.36,0);PLAIN['bamboo_old']=((.30,.285,.095),.42,0);PLAIN['bamboo_node']=((.44,.47,.34),.7,0);PLAIN['conifer_core']=((.010,.015,.006),.95,0)
SIZE.update(bark_cedar=.7,bark_juniper=.55,bark_metasequoia=.7,bark_arborvitae=.6,bark_lacebark=.9,bark_redpine=.8,bark_redpineup=.6)
def ridged(name,seed,cu,cv,lo,hi,plate,strength,mid=None,shred=.10,n=1024,wob=1.,lv=.62,flake=0.):
    """long vertical plates or strips: stretched worley cells, warped; 'mid' tints single plates, 'shred' = fibres"""
    rng=np.random.default_rng(seed);j=(np.stack(np.meshgrid(np.arange(cu),np.arange(cv)),-1).reshape(-1,2)+rng.uniform(.05,.95,(cu*cv,2)))/[cu,cv]
    wu=(_blur_noise(n,24,60,rng)*.012+_blur_noise(n,7,26,rng)*.005)*wob;wv=_blur_noise(n,30,40,rng)*.03
    if flake: wu=wu+_blur_noise(n,3.2,4,rng)*.0042+_blur_noise(n,1.4,1.6,rng)*.0012;wv=wv+_blur_noise(n,4,3.4,rng)*.0050
    g=(np.arange(n)+.5)/n;U=g[None,:]+wu;V=g[:,None]+wv
    def cells(j,cu,cv):
        F1=np.full((n,n),9.);F2=F1.copy();I=np.zeros((n,n),int)
        for q,p in enumerate(j):
            du=(U-p[0]+.5)%1-.5;dv=(V-p[1]+.5)%1-.5;d=np.hypot(du*cu,dv*cv);m=d<F1;F2=np.where(m,F1,np.minimum(F2,d));I=np.where(m,q,I);F1=np.where(m,d,F1)
        return F1,F2,I
    F1,F2,I=cells(j,cu,cv)
    e=np.clip((F2-F1)/plate,0,1);r=e*e*(3-2*e);lev=rng.uniform(lv,1.,len(j))[I];fib=_blur_noise(n,1.6,34,rng);fine=_blur_noise(n,1.2,3,rng);md=_blur_noise(n,12,30,rng)
    if flake:   # every plate is a stack of thin scales
        c2,v2=int(cu*2.2),int(cv*2.4);j2=(np.stack(np.meshgrid(np.arange(c2),np.arange(v2)),-1).reshape(-1,2)+rng.uniform(.05,.95,(c2*v2,2)))/[c2,v2];G1,G2,J=cells(j2,c2,v2);sc=rng.uniform(0,1,len(j2))[J]-.45*np.exp(-(G2-G1)/.05);r=r*(1-flake)+r*flake*np.clip(sc+.25,0,1);fib=_blur_noise(n,2.2,4.5,rng)
    h=r*lev+shred*fib*(.4+.6*r)+.08*md+.03*fine
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*strength;N=np.stack([-dx,-dy,np.ones_like(h)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    t=np.clip(h*.95,0,1.12)[...,None];c=np.array(lo)*(1-t)+np.array(hi)*t
    if mid is not None: k=(rng.random(len(j))**1.6)[I][...,None]*r[...,None];c=c*(1-k*.75)+np.array(mid)*k*.75
    c=c*(1+.10*fib[...,None]+.05*fine[...,None]+.07*_blur_noise(n,60,90,rng)[...,None])
    _save(TEX+name+'_c.jpg',c);_save(TEX+name+'_n.png',N*.5+.5);_save(TEX+name+'_r.jpg',np.repeat((.95-.10*(1-r))[...,None],3,-1))
def lace(name,seed=3,n=1024):
    """Pinus bungeana: thin plates fall off and leave smooth patches; older patches turn from cream to grey green to dull olive brown"""
    rng=np.random.default_rng(seed);g=(np.arange(n)+.5)/n;wu=_blur_noise(n,40,36,rng)*.026+_blur_noise(n,14,13,rng)*.007;wv=_blur_noise(n,40,36,rng)*.024+_blur_noise(n,14,13,rng)*.006;U=g[None,:]+wu;V=g[:,None]+wv
    pal=np.array([[.70,.695,.64],[.60,.60,.53],[.50,.51,.42],[.42,.41,.325],[.355,.34,.27],[.295,.28,.225],[.50,.485,.32],[.39,.25,.215]]);wt=np.array([.17,.17,.15,.20,.15,.10,.03,.03]);C=np.empty((n,n,3));H=np.zeros((n,n));C[:]=pal[1]
    for cu,cv,prob in((5,6,1.),(8,10,.50),(13,15,.30)):
        j=(np.stack(np.meshgrid(np.arange(cu),np.arange(cv)),-1).reshape(-1,2)+rng.uniform(.0,1.,(cu*cv,2)))/[cu,cv];F1=np.full((n,n),9.);F2=F1.copy();I=np.zeros((n,n),int)
        for q,p in enumerate(j):
            du=(U-p[0]+.5)%1-.5;dv=(V-p[1]+.5)%1-.5;d=np.hypot(du*cu,dv*cv);m=d<F1;F2=np.where(m,F1,np.minimum(F2,d));I=np.where(m,q,I);F1=np.where(m,d,F1)
        on=(rng.random(len(j))<prob)[I]&((F2-F1)>(.10 if prob<1 else 0));k=rng.choice(len(pal),len(j),p=wt)[I];C=np.where(on[...,None],pal[k]*rng.uniform(.93,1.06,len(j))[I][...,None],C);H=np.where(on,H*.4+rng.uniform(0,1,len(j))[I],H)
        rim=on&((F2-F1)<.13);C=np.where(rim[...,None],C*.90,C)
    fine=_blur_noise(n,2,2,rng);h=H+.05*fine+.12*_blur_noise(n,20,20,rng);h=sum(np.roll(np.roll(h,a,0),b,1) for a in(-1,0,1) for b in(-1,0,1))/9
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.5;dy=(np.roll(h,1,0)-np.roll(h,-1,0))*1.5;N=np.stack([-dx,-dy,np.ones_like(h)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    C=C*(1+.045*fine[...,None]+.06*_blur_noise(n,50,70,rng)[...,None]);_save(TEX+name+'_c.jpg',C);_save(TEX+name+'_n.png',N*.5+.5);_save(TEX+name+'_r.jpg',np.full((n,n,3),.72))
BARK=dict(bark_cedar=lambda n:ridged(n,21,13,8,(.115,.098,.088),(.42,.385,.35),.40,7.5,flake=.35),
  bark_juniper=lambda n:ridged(n,22,26,1,(.175,.135,.11),(.46,.39,.33),.60,6.,(.57,.53,.49),.27,wob=.75,lv=.84),
  bark_metasequoia=lambda n:ridged(n,23,18,1,(.145,.10,.08),(.37,.28,.23),.62,6.,(.40,.345,.295),.22,wob=1.1,lv=.82),
  bark_arborvitae=lambda n:ridged(n,24,32,2,(.17,.145,.12),(.46,.415,.355),.60,5.,None,.18,wob=1.1,lv=.82),
  bark_redpine=lambda n:ridged(n,25,8,6,(.215,.165,.135),(.445,.38,.33),.42,7.,(.48,.37,.30),.06,lv=.78,wob=2.0,flake=.5),
  bark_redpineup=lambda n:ridged(n,26,9,9,(.31,.195,.135),(.55,.40,.30),.16,4.,(.47,.40,.34),.04,wob=2.4,flake=.55),
  bark_lacebark=lace)
def bark(name,force=False):
    if force or not os.path.exists(TEX+name+'_r.jpg'):BARK[name](name)
# ------------------------------------------------------------------ wood
def wood(ms,P,R,sides,mat,lod,rmin=(.022,.06),top=40,wrap=False,tweak=None,m1=4,m0=3):
    """tubes for lod 2; lod 1 keeps the thickest 'top' limbs with few sides, lod 0 only what is thicker than rmin[1]"""
    P=np.asarray(P);R=np.array(np.broadcast_to(R,P.shape[:2]))
    if lod==2:tubes(ms,P,R,sides,mat,wrap=wrap,tweak=tweak);return
    rm=R.max(1);k=np.argsort(-rm)[:top];k=k[rm[k]>rmin[1-lod]]
    if len(k)==0:return
    P,R=P[k],R[k];M=P.shape[1];big=wrap;q=np.unique(np.linspace(0,M-1,min(M,(11 if big else m1) if lod else (5 if big else m0))).round().astype(int))
    tubes(ms,P[:,q],R[:,q],(9 if big else 4) if lod else (5 if big else 3),mat,wrap=wrap,tweak=tweak if lod else None)
def stem(H,rng,M=26,wave=.06,lean=(0,0),bend=0,pw=1.35,z0=-.15):
    """polyline of a trunk; lean in metres at the top, wave = slow wandering"""
    z=z0+(H-z0)*np.linspace(0,1,M)**pw;ph=rng.uniform(0,6.28,4);k=np.clip(z/H,0,1);w=wave*np.clip(z,0,1.5)/1.5
    return np.stack([w*(np.sin(z*.75+ph[0])+.5*np.sin(z*1.7+ph[2]))+lean[0]*k**1.2+bend*np.sin(k*pi)*np.cos(ph[3]),w*(np.sin(z*.65+ph[1])+.5*np.sin(z*1.5+ph[3]))+lean[1]*k**1.2+bend*np.sin(k*pi)*np.sin(ph[3]),z],1)
def at_z(T,z):
    return np.stack([np.interp(z,T[:,2],T[:,i]) for i in range(3)],1)
def dirs(az,el): return np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],1)
def laterals(P,L,rng,sp,t0,ang,lo=2):
    """side shoots left and right of the shoots P (flat sprays): parent, t, position, parent tangent, direction"""
    c=np.maximum(lo,(L/sp)).astype(int);i=np.repeat(np.arange(len(P)),c);k=cumk(c);t=np.clip(t0+(1-t0)*(k+rng.random(len(i)))/c[i],0,1);p,tt=sample(P,i,t);s=np.cross(tt,Z);bad=np.linalg.norm(s,axis=1)<.15;s[bad]=rnd_unit(rng,bad.sum());s=unit(s)
    a=np.radians(rng.uniform(*ang,len(i)))[:,None];return i,t,p,tt,unit(tt*np.cos(a)+s*np.where(k%2,1,-1)[:,None]*np.sin(a))
# ------------------------------------------------------------------ cards
GAIN=dict(hedge_juniper=(.80,.80),bamboo=(1.,1.),cedar=(1.12,.92),juniper=(.52,.31),metasequoia=(1.05,.66),arborvitae=(.52,.37),lacebark=(.74,.68),redpine=(.60,.76))   # card brightness of lod 1, lod 0, set so that both match the modelled tree
def cards(ms,kind,o,d,n,h,w,tile,col,cen=None,back=.04,soft=.62,grad=(.68,.68,1.14,1.14)):
    """quads whose lower edge sits at o and which run along d, facing n. Normals lean away from the crown centre 'cen' so the crown is lit as one body"""
    if not os.path.exists(TEX+f'leaf_{kind}.png'):make_card(kind)
    N=len(o);d,s,g=frame(d,n);h=np.broadcast_to(h,(N,))[:,None];w=np.broadcast_to(w,(N,))[:,None]/2;b=o-d*h*back
    if cen is not None: fl=np.where((g*(b+d*h*.5-cen)).sum(1)<0,-1.,1.)[:,None];s=s*fl;g=g*fl   # wound to face out of the crown
    V=np.stack([b-s*w,b+s*w,b+s*w+d*h,b-s*w+d*h],1);nv=g[:,None]*np.ones((1,4,1))
    if cen is not None: nv=unit(nv*(1-soft)+unit(V-cen[:,None])*soft+Z*.15)
    tile=np.broadcast_to(tile,(N,));u0=(tile%2)*.5;v0=(tile//2)*.5;e=.004;uv=np.stack([np.stack([u0+e,v0+e],1),np.stack([u0+.5-e,v0+e],1),np.stack([u0+.5-e,v0+.5-e],1),np.stack([u0+e,v0+.5-e],1)],1)
    col=np.asarray(col)*GAIN.get(kind,(1,1))[0 if ms.name.endswith('l1') else 1];col=np.repeat(col[:,None],3,1) if col.ndim==1 else col;F=np.array([[0,1,2],[0,2,3]])
    ms.add(V.reshape(-1,3),(F[None]+np.arange(N)[:,None,None]*4).reshape(-1,3),'card_'+kind,np.clip((col[:,None]*np.array(grad)[None,:,None]).reshape(-1,3),0,1),uv.reshape(-1,2),True,nv.reshape(-1,3))
def shade(rng,t,a=.42,b=.62,var=.09): return (a+b*np.clip(t,0,1)**1.2)*np.exp(rng.standard_normal(len(t))*var)
def pick(rng,n,m,w=None):
    return np.arange(n) if n<=m else np.sort(rng.choice(n,m,replace=False,p=None if w is None else w/w.sum()))
def roll(d,up,a):
    """up vector turned round d by a"""
    d,s,u=frame(d,up);return u*np.cos(a)[:,None]+s*np.sin(a)[:,None]
def finish(ms,lod): return ms.build(normals=lod<2)
# ------------------------------------------------------------------ 雪松 Cedrus deodara
LOWZ=3.2
def cedar_fol(ms,Pb,L,rng,lod,budget,gp=None,hang=.22,fine=1.):
    """dense flat mats of needle shoots on both sides of every limb, tips nodding"""
    i,t,p,tt,ds=laterals(Pb,L,rng,.10/fine if lod==2 else .125,.07,(38,68),6);ds=unit(ds+Z*rng.normal(.06,.12,(len(i),1)));ls=np.clip((1.10-t)*L[i]*.44,.22,1.45)*rng.uniform(.6,1.15,len(i))*np.clip(.45+t*2.2,.45,1)
    if lod<2:return i,t,p,ds,ls
    Ps=grow(p,ds,ls,6,rng,trop=lambda t:Z*(-.35-1.5*(t>.5)),wander=.18)
    j,t3,p3,tt3,d3=laterals(Ps,ls,rng,.105/fine,.06,(30,64));N=len(j);d3=unit(d3+Z*(np.where(rng.random(N)<hang,-.9,.02)+rng.normal(0,.14,N))[:,None]);l3=np.clip((1.15-t3)*ls[j]*.42,.10,.32)*rng.uniform(.7,1.3,N);P3=grow(p3,d3,l3,3,rng,trop=-Z*.8,wander=.15)
    tipf=np.clip((t-.62)/.38,0,1);cb=patchy(rng,p,tint(rng,'leaf_cedar',len(p),.12,.10),2.2,.12)*(.78+.60*tipf)[:,None];cs=cb[j]*(.86+.40*t3)[:,None]*np.exp(rng.standard_normal((N,1))*.10)
    rows=[0.,pi,1.57];gp=gp or (l3.sum()+ls.sum()+L.sum())*3/max(budget-ms.tris(),1000)
    a,b=Ps[:,0,2]<LOWZ,P3[:,0,2]<LOWZ
    if budget: q=(ls[a].sum()+l3[b].sum())/(ls.sum()+l3.sum()+L.sum());gl=max(gp*max(.36,2.*q),.0062);gp=gp*(1-q)/max(1-q*gp/gl,.3)
    else: gl=gp
    for m,m3,g,k in((a,b,gl,.9),(~a,~b,gp,1.)):
        if m.any():fringe(ms,Ps[m],ls[m],g,.052*k,rows,'leaf_cedar',cb[m],rng,.8)
        if m3.any():fringe(ms,P3[m3],l3[m3],g,.050*k,rows,'leaf_cedar',cs[m3],rng,.8)
    fringe(ms,Pb,L,gl,.055,[.3,2.84,1.57],'leaf_cedar',tint(rng,'leaf_cedar',len(L),.1,.1)*.7,rng,.9)
def cedar(v=0,lod=2):
    """level tiers of long limbs, foliage in flat shelves, tips and top nodding"""
    H,Rk,zc,gap,rt=[(13.8,.455,1.45,.88,.26),(15.2,.36,2.7,.95,.27),(10.2,.52,1.0,.9,.18)][v];rng=np.random.default_rng(600+[0,4,2][v]);bark('bark_cedar');ms=Mesh(f'cedar_{v}_l{lod}')
    T=stem(H,rng,30,.06);k=np.clip((T[:,2]/H-.93)/.07,0,1)**2;T[:,0]+=k*.4;T[:,2]-=k*.3;tr=rt*(1-np.clip(T[:,2]/H,0,1))**.85+.012;wood(ms,T[None],tr[None],18,'bark_cedar',lod,wrap=True,tweak=flare(rng,.25,.6))
    zb=[];q=zc
    while q<H-.55: zb.append(q);q+=gap*rng.uniform(.085,.19)*(1.2-.55*q/H)
    zb=np.array(zb);n=len(zb);f=zb/H;az=np.arange(n)*2.39996+rng.normal(0,.35,n);Rm=H*Rk;per=rng.uniform(1.25,1.55);tier=(.5+.5*np.sin(zb*2*pi/per+rng.uniform(0,6)))**.7;prof=Rm*np.interp(f,[.10,.2,.35,.5,.65,.8,.9,.96,1],[1.0,1.02,.92,.76,.57,.38,.24,.14,.05])
    big=rng.random(n)<.32+.38*tier;L=prof*np.where(big,rng.uniform(.82,1.12,n),rng.uniform(.34,.70,n))*np.where((f>.65)&(rng.random(n)<.25),1.40,1)+.07;el=np.radians(np.interp(f,[0,.3,.6,.85,1],[5,11,20,30,50])+rng.normal(0,5,n))
    dro=(np.interp(f,[0,.6,1],[.62,.85,1.2])*rng.uniform(.7,1.25,n))[:,None];Pb=grow(at_z(T,zb),dirs(az,el),L,16,rng,trop=lambda t:Z*(.05 if t<.3 else -.55 if t<.75 else -1.7)*dro,wander=.10);t=np.linspace(0,1,16);rb=np.clip(.0105*L,.009,.056)[:,None]*(1-t)**.8+.004;wood(ms,Pb,rb,6,'bark_cedar',lod,(.028,.9),32)
    # a few dead snags low on the trunk
    m=5;s=grow(at_z(T,rng.uniform(.9,zc+.6,m)),dirs(rng.uniform(0,6.28,m),np.radians(rng.uniform(-5,25,m))),rng.uniform(.12,.45,m),4,rng);wood(ms,s,np.linspace(.018,.007,4)[None],5,'bark_cedar',2 if lod==2 else 0,(1,1))
    if lod==2:cedar_fol(ms,Pb,L,rng,2,290000);return finish(ms,2)
    if lod==1:
        i,t,p,d,ls=cedar_fol(ms,Pb,L,rng,1,0);k=pick(rng,len(i),2820,.35+ls);i,t,p,d,ls=i[k],t[k],p[k],d[k],ls[k];N=len(k);side=rng.random(N)<.25;h=np.clip(ls*1.45,.5,1.75);a=np.where(side,rng.choice([-1,1],N)*rng.uniform(.9,1.5,N),rng.normal(0,.42,N))
        cards(ms,'cedar',p,unit(d-Z*.16),roll(d,Z,a),h,h*np.where(side,.6,.78),np.where(side,2,rng.integers(0,2,N)),shade(rng,.25+.75*t,.44,.62)*(.94+.12*p[:,2]/H),at_z(T,np.clip(p[:,2]-1.,0,None)));return finish(ms,1)
    k=np.arange(n);N=len(k);d=unit(Pb[k,-3]-Pb[k,0]);p=Pb[k,0];l=L[k];cen=at_z(T,np.clip(p[:,2]-1.,0,None));cards(ms,'cedar',p+d*l[:,None]*.03,d,roll(d,Z,rng.normal(0,.22,N)),l*1.08,l*.74,3,shade(rng,np.full(N,.8),.44,.62),cen)
    m=(500-ms.tris())//2;k=np.argsort(-L)[:m];d=d[k];cards(ms,'cedar',p[k]+d*l[k,None]*.10,d,roll(d,Z,rng.choice([-1,1],len(k))*rng.uniform(.8,1.3,len(k))),l[k]*.98,l[k]*.42,3,shade(rng,np.full(len(k),.55),.44,.62),cen[k]);return finish(ms,0)
# ------------------------------------------------------------------ 桧柏 Juniperus chinensis
def plumes(ms,Pb,Lb,rng,lod,budget,t0=.30,dens=5.6,size=1.,col='leaf_juniper',gp=None,up=1.):
    """upswept feathery plumes of thin scaly strands on the outer part of each branch"""
    c=np.maximum(4,Lb*dens).astype(int);h=np.repeat(np.arange(len(Pb)),c);k=cumk(c);t=t0+(1-t0)*((k+rng.random(len(h)))/c[h])**.7;p,tt=sample(Pb,h,t);g=len(h);lq=rng.uniform(.22,.55,g)*size;d=unit(tt*.55+rnd_unit(rng,g)*1.0+Z*.32*up)
    if lod<2:return h,t,p,d,lq
    Q=grow(p,d,lq,4,rng,trop=Z*.9*up,wander=.12);cc=np.maximum(4,lq/.047).astype(int);j=np.repeat(np.arange(g),cc);k=cumk(cc);tq=np.clip((k+rng.random(len(j)))/cc[j],.04,1);o,td=sample(Q,j,tq);N=len(o);a=k*2.4+rng.uniform(0,6.28,g)[j];dd,s,u=frame(td,np.where(np.abs(td[:,2:])>.9,[[1,0,0]],[[0,0,1]]))
    S=grow(o,unit(dd*.75+s*np.cos(a)[:,None]*.8+u*np.sin(a)[:,None]*.8+Z*.25*up),rng.uniform(.07,.16,N)*(1.05-.35*tq)*size**.5,3,rng,trop=Z*.5*up,wander=.15);lS=np.linalg.norm(S[:,-1]-S[:,0],axis=1)
    tc=tint(rng,col,g,.17,.12)*(1.3 if col=='leaf_juniper' and budget else 1.);br=rng.random(g)<.03;tc[br]=np.array([.085,.056,.022])*rng.uniform(.7,1.2,(br.sum(),1));tc=patchy(rng,p,tc,1.6,.20)[j]*(.62+.72*tq)[:,None];gp=gp or (lS.sum()*3+lq.sum()*2)/max(budget-ms.tris(),1000)
    lo=(o[:,2]<3.6)&(budget>0)
    if lo.any(): q=lS[lo].sum()/lS.sum();gl=max(gp*.62,.0075);fringe(ms,S[lo],lS[lo],gl,.036,[0.,1.57,3.14,4.71],col,tc[lo],rng,1.,1.7,.6,1.2,taper=.4);gp*=1/max(1-q*.35,.6)
    fringe(ms,S[~lo],lS[~lo],gp,.046,[0.,2.09,4.19],col,tc[~lo],rng,1.,1.35,.6,1.2,taper=.4);fringe(ms,Q,lq,gp,.045,[0.,pi],col,tint(rng,col,g,.1,.1)*.55,rng,1.,1.5)
def dark(ms,Pb,rng,m,mat,l=(.16,.34),t=(.06,.62),col=(.008,.012,.005)):
    """shaded heart of an evergreen crown, only ever seen as darkness between the plumes"""
    h=rng.integers(0,len(Pb),m);p,_=sample(Pb,h,rng.uniform(*t,m));w=rnd_unit(rng,m);l=rng.uniform(*l,m)
    if m>1000:k=p[:,2]>Pb[...,2].min()+.075*Pb[...,2].max();p,w,l=p[k],w[k],l[k];m=len(p)   # never at the open underside
    leaves(ms,p-w*l[:,None]*.5,w,rnd_unit(rng,m),l,l*.55,KITE,mat,np.array(col)*np.exp(rng.standard_normal((m,1))*.35),0)
def juniper(v=0,lod=2):
    """0: tall dark cone with a clean stem to head height, 1: slim young cone, 2: old tree, bare fluted trunk, ragged foliage clouds on a few crooked limbs"""
    rng=np.random.default_rng(700+v);bark('bark_juniper');ms=Mesh(f'juniper_{v}_l{lod}')
    if v<2:
        H,Rk,zc,rt=[(13.4,.185,2.3,.17),(8.6,.195,.7,.095)][v];T=stem(H*.98,rng,26,.05,rng.normal(0,.25,2));tr=rt*(1-np.clip(T[:,2]/H,0,1))**.9+.007;wood(ms,T[None],tr[None],16,'bark_juniper',lod,wrap=True,tweak=flare(rng,.22,.55,6))
        n=[560,430][v];zb=zc+(H*.975-zc)*(np.arange(n)/n)**1.06+rng.normal(0,.10,n);f=(zb-zc)/(H-zc);az=np.arange(n)*2.39996+rng.normal(0,.4,n);lump=Fbm(rng,1.8,3);prof=H*Rk*np.interp(f,[-.05,.03,.14,.30,.5,.7,.85,.95,1],[.62,.86,1.,.98,.80,.56,.33,.14,.04])
        L=np.maximum(prof*(1+.24*lump(np.stack([np.cos(az)*1.6,np.sin(az)*1.6,zb*.7],1)))*rng.uniform(.74,1.03,n),.10);el=np.radians(np.minimum(np.interp(f,[0,.25,.8,1],[2,16,38,74])+rng.normal(0,9,n),84));Lb=L/np.cos(el)**.5
        Pb=grow(at_z(T,zb),dirs(az,el),Lb,9,rng,trop=lambda t:Z*(.1 if t<.5 else .8),wander=.15);wood(ms,Pb,np.clip(.012*Lb,.005,.028)[:,None]*(1-np.linspace(0,1,9))**.8+.003,3,'bark_juniper',lod,(.024,9),12)
        size=np.interp(H,[8,13],[.8,1.])
    else:
        H,zc,rt=15.2,5.2,.33;T=stem(H*.96,rng,28,.05,(.45,-.2),.12);tr=rt*(1-np.clip(T[:,2]/H,0,1))**.75+.02;fl=flare(rng,.35,.55,7)
        tw=lambda P,r,a:fl(P,r,a)*(1+.10*np.sin(a*4+P[...,2][...,None]*.9)+.05*np.sin(a*7-P[...,2][...,None]*.6));wood(ms,T[None],tr[None],22,'bark_juniper',lod,wrap=True,tweak=tw)
        m=42;zl=zc+(H*.95-zc)*np.sort(rng.random(m))**.9;zl[-3:]=H*np.array([.88,.92,.95]);f=(zl-zc)/(H-zc);az=np.arange(m)*2.39996+rng.normal(0,.6,m);Ll=np.interp(f,[0,.2,.5,.8,1],[2.4,3.3,3.0,2.2,1.1])*rng.uniform(.6,1.2,m);el=np.radians(np.interp(f,[0,.5,1],[4,22,60])+rng.normal(0,12,m))
        Pl=grow(at_z(T,zl),dirs(az,el),Ll,10,rng,trop=Z*.5,wander=.45);wood(ms,Pl,np.clip(.026*Ll,.02,.07)[:,None]*(1-np.linspace(0,1,10))**.7+.008,7,'bark_juniper',lod,(.03,9),24)
        # crooked dead stubs on the clean stem
        s=grow(at_z(T,rng.uniform(2.6,zc+2,9)),dirs(rng.uniform(0,6.28,9),np.radians(rng.uniform(0,40,9))),rng.uniform(.2,.9,9),6,rng,wander=.5);wood(ms,s,np.linspace(.026,.006,6)[None],5,'bark_juniper',lod,(.02,9),5)
        i,t,p,tt,d=laterals(Pl,Ll,rng,.16,.18,(25,75));d=unit(d+rnd_unit(rng,len(i))*.55+Z*.25);Lb=np.clip((1.25-t)*Ll[i]*.55,.35,1.2)*rng.uniform(.7,1.2,len(i));Pb=grow(p,d,Lb,7,rng,trop=Z*.6,wander=.3);wood(ms,Pb,.010*(1-np.linspace(0,1,7))[None]+.003,3,'bark_juniper',lod,(9,9));zb=p[:,2];size=1.05
    if lod==2:dark(ms,Pb,rng,5200,'leaf_juniper',t=(.10,.55));plumes(ms,Pb,Lb,rng,2,[284000,250000,322000][v],size=size,dens=[5.6,8.5,4.8][v]);return finish(ms,2)
    cen=lambda p:at_z(T,np.clip(p[:,2]-.8,0,None))
    if lod==1:
        h,t,p,d,lq=plumes(ms,Pb,Lb,rng,1,0,size=size,dens=7);k=pick(rng,len(h),(6950-ms.tris())//2,.2+t);t,p,d,lq=t[k],p[k],d[k],lq[k];N=len(k);o=p-cen(p);n_=unit(o*[1,1,.2]*.8+rnd_unit(rng,N)*.9);s=np.clip(lq*1.75,.36,.85)
        cards(ms,'juniper',p,unit(d+Z*.35),n_,s,s*.95,rng.integers(0,3,N),shade(rng,t,.36,.72,.12),cen(p));return finish(ms,1)
    m=(496-ms.tris())//2;w=Lb*np.interp(zb,[0,H],[1,.55]);k=pick(rng,len(Lb),m,w);N=len(k);d=unit(Pb[k,-1]-Pb[k,0]);p=Pb[k,0]*.55+Pb[k,-1]*.45;s=np.clip(Lb[k]*1.05,.55,1.9)*np.interp(zb[k]/H,[.3,.7,.9,1],[1,.86,.62,.42])
    cards(ms,'juniper',p,unit(d*.5+Z*.9),unit(d*[1,1,0]*.7+rnd_unit(rng,N)*.75),s*1.12,s*.98,3,shade(rng,rng.uniform(.6,1,N),.36,.72,.12),cen(p));tip=np.tile(at_z(T,np.array([H*.93])),(2,1));cards(ms,'juniper',tip,np.tile(Z,(2,1)),np.array([[1.,0,0],[0,1,0]]),.95,.5,3,np.full(2,.95),tip-Z);return finish(ms,0)
# ------------------------------------------------------------------ 水杉 Metasequoia glyptostroboides
def feathers(ms,P,l,rng,col,b,h=.017):
    """deciduous branchlets: soft flat needles in two ranks"""
    d=P[:,-1]-P[:,0];fringe(ms,P,l,b,h,[0.,pi],'leaf_metasequoia',col,rng,.25,.45,.88,1.12,up=roll(d,Z,rng.normal(0,.75,len(P))),taper=.45,rowjit=.22,sag=.15)
def meta_fol(ms,Pb,L,rng,lod,budget,H,sp=.13,sp3=None,nf=19000):
    i,t,p,tt,ds=laterals(Pb,L,rng,sp if lod==2 else .068,.08,(42,66),5);ds=unit(ds+Z*rng.normal(-.05,.42,(len(i),1)));ls=np.clip((1.12-t)*L[i]*.46,.20,.85)*rng.uniform(.7,1.15,len(i))
    if lod<2:return i,t,p,ds,ls
    Ps=grow(p,ds,ls,5,rng,trop=-Z*.45,wander=.16);wood(ms,Ps[ls>.3],np.linspace(.004,.0015,5)[None],3,'bark_metasequoia',2)
    j,t3,p3,tt3,d3=laterals(Ps,ls,rng,sp3 or ls.sum()/nf,.04,(48,72));N=len(j);P3=grow(p3,unit(d3+Z*rng.normal(-.45,.45,(N,1))),rng.uniform(.11,.18,N),3,rng,trop=-Z*.8,wander=.1);l3=np.linalg.norm(P3[:,-1]-P3[:,0],axis=1)
    c=patchy(rng,p,tint(rng,'leaf_metasequoia',len(i),.13,.12),1.8,.14)[j]*np.exp(rng.standard_normal((N,1))*.12)*(.80+.30*t[j])[:,None];lo=p3[:,2]<4.6;left=max(budget-ms.tris(),1000);b1=.0110;n1=(l3[lo].sum()*2)/b1;b1*=max(1,n1/(left*.40));n1=l3[lo].sum()*2/b1
    feathers(ms,P3[lo],l3[lo],rng,c[lo],b1,.026);b2=l3[~lo].sum()*2/max(left-n1,1) if (~lo).any() else .01;feathers(ms,P3[~lo],l3[~lo],rng,c[~lo],max(b2,.008),.040)
def metasequoia(v=0,lod=2):
    """straight tapering trunk with a fluted foot, slim open cone, limbs rising at the top, fresh green flat feathery sprays"""
    H,Rk,zc,rt=[(17.2,.185,2.7,.24),(12.6,.195,1.8,.155)][v];rng=np.random.default_rng(1500+v);bark('bark_metasequoia');ms=Mesh(f'metasequoia_{v}_l{lod}');T=stem(H,rng,30,.025);tr=rt*(1-np.clip(T[:,2]/H,0,1))**.95+.008;wood(ms,T[None],tr[None],24,'bark_metasequoia',lod,wrap=True,tweak=flare(rng,.40,.62,7))
    n=[122,98][v];zb=zc+(H*.985-zc)*(np.arange(n)/n)**1.0+rng.normal(0,.08,n);f=(zb-zc)/(H-zc);az=np.arange(n)*pi+np.repeat(np.arange(n//2+1),2)[:n]*1.9+rng.normal(0,.3,n);prof=H*Rk*np.interp(f,[0,.08,.25,.5,.75,.9,1],[.80,1.,.98,.76,.47,.25,.06]);L=prof*np.where(rng.random(n)<.6,rng.uniform(.85,1.12,n),rng.uniform(.45,.8,n))+.12
    el=np.radians(np.interp(f,[0,.3,.7,1],[17,32,44,64])+rng.normal(0,6,n));Pb=grow(at_z(T,zb),dirs(az,el),L,12,rng,trop=lambda t:Z*(-.45 if t<.7 else -.05),wander=.13);wood(ms,Pb,np.clip(.0145*L,.006,.045)[:,None]*(1-np.linspace(0,1,12))**.85+.003,5,'bark_metasequoia',lod,(.018,9),40,m1=3)
    s=grow(at_z(T,rng.uniform(1.6,zc,7)),dirs(rng.uniform(0,6.28,7),np.radians(rng.uniform(0,25,7))),rng.uniform(.08,.3,7),3,rng);wood(ms,s,np.linspace(.012,.005,3)[None],4,'bark_metasequoia',lod,(9,9))
    if lod==2:meta_fol(ms,Pb,L,rng,2,340000,H,.13);return finish(ms,2)
    cen=lambda p:at_z(T,np.clip(p[:,2]-1.,0,None))
    if lod==1:
        i,t,p,d,ls=meta_fol(ms,Pb,L,rng,1,0,H);k=pick(rng,len(i),(6950-ms.tris())//2,.2+ls);t,p,d,ls=t[k],p[k],d[k],ls[k];N=len(k);h=np.clip(ls*1.7,.42,1.05);cards(ms,'metasequoia',p,unit(d-Z*.12),roll(d,Z,rng.normal(0,.62,N)),h,h*.86,rng.integers(0,3,N),shade(rng,t,.50,.56),cen(p));return finish(ms,1)
    d=unit(Pb[:,-1]-Pb[:,0]);p=Pb[:,0];cards(ms,'metasequoia',p+d*L[:,None]*.05,d,roll(d,Z,rng.normal(0,.3,n)),L*1.10,L*.72,3,shade(rng,np.full(n,.8),.50,.56),cen(p));m=(500-ms.tris())//2;k=np.argsort(-L)[:m]
    cards(ms,'metasequoia',p[k]+d[k]*L[k,None]*.12,d[k],roll(d[k],Z,rng.choice([-1,1],len(k))*rng.uniform(.8,1.4,len(k))),L[k],L[k]*.62,3,shade(rng,np.full(len(k),.6),.50,.56),cen(p[k]));return finish(ms,0)
# ------------------------------------------------------------------ 侧柏 Platycladus orientalis
def _fern(k,sub):
    """flat scale-leaf spray: forked fronds alternate on one stalk, all in one plane; rows of (along, right, up)"""
    V=[];F=[]
    def lobe(a,x,ang,l,w):
        c,s=math.cos(ang),math.sin(ang);q=len(V);V.extend([(a-w*.55,x,0),(a+w*.55,x,0),(a+c*l,x+s*l,0)]);F.append((q,q+1,q+2) if s<0 else (q+1,q,q+2))
    for i in range(k):
        sg=1 if i%2 else -1;a=.10+.72*i/k;l=.44*(1-.62*(i/k)**1.3);ang=math.radians(44-10*i/k);lobe(a,0,sg*ang,l,.150)
        if sub:
            for q,g in((.45,-1),(.62,1)):lobe(a+math.cos(ang)*l*q,sg*math.sin(ang)*l*q,sg*(ang+g*.62),l*.42,.075)
    q=len(V);V.extend([(0,.022,0),(0,-.022,0),(1,0,0)]);F.append((q,q+2,q+1) if False else (q,q+2,q+1));V=np.array(V,float);F=np.array(F)
    for i,(a,b,c) in enumerate(F):
        if np.cross((V[a]-V[c])[:2],(V[b]-V[c])[:2])>0:F[i]=(b,a,c)
    return V,F
FERN=_fern(9,True);FERNLO=_fern(8,False)
def arbor_fol(ms,Pb,L,rng,lod,budget,t0=.25,dens=7.,size=1.):
    """sprays stand on edge in vertical planes, side by side like open book pages"""
    c=np.maximum(4,L*dens).astype(int);h=np.repeat(np.arange(len(Pb)),c);k=cumk(c);t=t0+(1-t0)*((k+rng.random(len(h)))/c[h])**.8;p,tt=sample(Pb,h,t);g=len(h);d=unit(tt*.6+rnd_unit(rng,g)*[.75,.75,.35]+Z*.75);lq=rng.uniform(.20,.42,g)*size
    if lod<2:return h,t,p,d,lq
    Q=grow(p,d,lq,4,rng,trop=Z*.8,wander=.15);wood(ms,Q,np.linspace(.004,.0012,4)[None],3,'bark_arborvitae',2);left=budget-ms.tris();per=np.where(p[:,2]<3.4,len(FERN[1]),len(FERNLO[1]));K=max(3,int(left/per.sum()));j,o,td,sd=along(Q,rng,K,.08,1.,.04,2.2);N=len(j)
    # one plane per plume, a little scatter
    a=rng.uniform(0,6.28,g)[j];pl=np.stack([np.cos(a),np.sin(a),0*a],1);sg=np.where(rng.random(N)<.5,1,-1)[:,None];dd=unit(td*.85+pl*sg*rng.uniform(.15,.95,(N,1))+Z*.25);nr=unit(np.cross(dd,Z)+rnd_unit(rng,N)*.38);l=rng.uniform(.11,.18,N)*size*np.where(o[:,2]<3.4,.85,1.15)
    col=patchy(rng,p,tint(rng,'leaf_arborvitae',g,.13,.08),1.6,.12)[j]*np.exp(rng.standard_normal((N,1))*.12)*(.66+.50*t[j])[:,None];br=rng.random(N)<.012;col[br]=[.13,.075,.028];lo=o[:,2]<3.4
    for m,tp in((lo,FERN),(~lo,FERNLO)):
        if m.any():leaves(ms,o[m],dd[m],nr[m],l[m],l[m]*1.25,tp,'leaf_arborvitae',col[m],rng.uniform(-.05,.18,m.sum()))
def arborvitae(v=0,lod=2):
    """0: dense egg-shaped young tree; 1: older, trunk forks into leaders, broad rounded open top"""
    rng=np.random.default_rng(1600+v);bark('bark_arborvitae');ms=Mesh(f'arborvitae_{v}_l{lod}')
    if v==0:
        H,R,zc,rt=8.2,1.75,1.05,.115;S=[(stem(H*.97,rng,22,.04),rt,0.)]
    else:
        H,R,zc,rt=11.2,2.9,2.7,.20;T=stem(3.1,rng,12,.05,(.15,.05));S=[(T,rt,.62)];e=T[-1]
        for k in range(3): a=2.09*k+rng.uniform(-.4,.4);G=grow(e[None]-Z*.25,dirs(np.array([a]),np.radians([[86,60,54][k]])),H-3.1+[.0,-1.6,-2.6][k],14,rng,trop=Z*[.3,1.0,1.0][k],wander=.10)[0];S.append((G,rt*.66,0.))
    PB=[];LB=[];zz=[]
    for q,(T,r,keep) in enumerate(S):
        l=np.linspace(0,1,len(T));wood(ms,T[None],(r*(1-(1-keep)*l)**.9+.006)[None],18 if q==0 else 10,'bark_arborvitae',lod,(.02,.02),wrap=q==0 or lod==2,tweak=flare(rng,.22,.6,6) if q==0 else None,m1=6)
        if v==1 and q==0:continue
        n=500 if v==0 else 150;z=max(zc,T[0,2])+(T[-1,2]-max(zc,T[0,2]))*(np.arange(n)/n)**.95;f=(z-zc)/(H-zc);az=np.arange(n)*2.39996+rng.normal(0,.4,n);p=at_z(T,z)
        if v==0:pr=R*np.interp(f,[0,.1,.3,.55,.8,.93,1],[.80,.96,1.,.86,.52,.25,.06]);el=np.interp(f,[0,.5,1],[16,42,76])
        else:pr=.80*R*np.interp(f,[0,.15,.45,.75,.92,1],[.60,.95,1.,.80,.48,.15]);el=np.interp(f,[0,.5,1],[6,22,55])
        lump=Fbm(rng,1.5,3);L=np.maximum(pr*(1+(.30 if v==0 else .42)*lump(p*[0,0,1]+dirs(az,az*0)*1.4))*rng.uniform(.68,1.08,n),.12)
        if v==1:out=dirs(az,az*0)@unit(np.array([T[-1,0]-S[0][0][-1,0],T[-1,1]-S[0][0][-1,1],0])+1e-6);L*=1+.38*out
        el=np.radians(np.clip(el+rng.normal(0,8,n),-10,84));Lb=np.minimum(L/np.cos(el)**.5,2.6);PB.append(grow(p,dirs(az,el),Lb,8,rng,trop=Z*.45,wander=.2));LB.append(Lb);zz.append(z)
    Pb=np.concatenate(PB);Lb=np.concatenate(LB);zb=np.concatenate(zz);wood(ms,Pb,np.clip(.012*Lb,.005,.028)[:,None]*(1-np.linspace(0,1,8))**.8+.003,3,'bark_arborvitae',lod,(.022,9),12)
    if lod==2:dark(ms,Pb,rng,3600,'leaf_arborvitae',l=(.10,.20),t=(.10,.55),col=(.012,.018,.006));arbor_fol(ms,Pb,Lb,rng,2,335000 if v==0 else 320000,dens=6.5);return finish(ms,2)
    ax=S[0][0];cen=lambda p:np.stack([np.full(len(p),ax[-1,0]),np.full(len(p),ax[-1,1]),np.clip(p[:,2]-1.1,0,H*.75)],1)
    if lod==1:
        h,t,p,d,lq=arbor_fol(ms,Pb,Lb,rng,1,0,dens=9);k=pick(rng,len(h),(6950-ms.tris())//2,.2+t);t,p,d,lq=t[k],p[k],d[k],lq[k];N=len(k);a=rng.uniform(0,6.28,N);s=np.clip(lq*1.6,.36,.70);cards(ms,'arborvitae',p,unit(d+Z*.5),np.stack([np.cos(a),np.sin(a),0*a+.1],1),s,s*.95,rng.integers(0,3,N),shade(rng,t,.42,.66,.11),cen(p));return finish(ms,1)
    m=(500-ms.tris())//2;k=pick(rng,len(Lb),m,Lb);N=len(k);d=unit(Pb[k,-1]-Pb[k,0]);p=Pb[k,0]*.55+Pb[k,-1]*.45;s=np.clip(Lb[k]*1.05,.6,1.7);cards(ms,'arborvitae',p,unit(d*.4+Z),unit(d*[1,1,0]*.7+rnd_unit(rng,N)*.75),s*1.1,s,3,shade(rng,rng.uniform(.6,1,N),.42,.66,.11),cen(p));return finish(ms,0)
# ------------------------------------------------------------------ pines
def tufts(ms,p,d,l,nl,nn,mat,col,rng,b=.0055,a0=70,a1=15):
    """needle shoots: nn needles each, spreading at the base of the shoot, pointing forward at its tip"""
    n=len(p);nn=np.broadcast_to(nn,(n,));i=np.repeat(np.arange(n),nn);N=len(i);t=rng.random(N)**.8;dd,s,u=frame(d,np.where(np.abs(d[:,2:])>.9,[[1,0,0]],[[0,0,1]]));r=rng.uniform(0,6.283,N);a=np.radians(a0+(a1-a0)*t+rng.normal(0,9,N));o=p[i]+dd[i]*(l[i]*t)[:,None]
    q=dd[i]*np.cos(a)[:,None]+(s[i]*np.cos(r)[:,None]+u[i]*np.sin(r)[:,None])*np.sin(a)[:,None];w=unit(np.cross(q,rnd_unit(rng,N)))*(np.broadcast_to(b,(n,))[i][:,None]/2);e=o+q*(nl[i]*rng.uniform(.78,1.12,N))[:,None]-Z*.012;V=np.stack([o-w,o+w,e],1).reshape(-1,3)
    c=col[i][:,None]*np.array([.56,.56,1.30])[None,:,None]*np.exp(rng.standard_normal((N,1,1))*.13);ms.add(V,np.arange(3*N).reshape(-1,3),mat,np.clip(c,.001,1).reshape(-1,3))
def pine_twigs(Pb,L,rng,flat,sp2,sp3,t0,rise):
    """limb -> side branches in one level -> twigs turning up; returns side branches and the leafy twigs"""
    i,t,p,tt,d=laterals(Pb,L,rng,sp2,t0,(32,68));ls=np.clip((1.18-t)*L[i]*.52,.28,1.7)*rng.uniform(.65,1.15,len(i));Ps=grow(p,unit(d+Z*rng.normal(.10,.22*(1-flat)+.05,(len(i),1))),ls,6,rng,trop=Z*rise,wander=.30)
    j,t3,p3,tt3,d3=laterals(Ps,ls,rng,sp3,.10,(25,75));N=len(j);l3=np.clip((1.2-t3)*ls[j]*.45,.10,.40)*rng.uniform(.7,1.2,N);P3=grow(p3,unit(d3+Z*rng.uniform(-.05,.75,(N,1))*(1-.35*flat)+rnd_unit(rng,N)*.25),l3,4,rng,trop=Z*.7,wander=.2);return i,t,Ps,ls,j,t3,P3,l3
def pine(ms,kind,stems,limbs,rng,lod,bk,nl,budget,cen,flat=.6,sp2=.30,sp3=.15,t0=.30,rise=.45,b=.0055,ntuft=None,limbr=.0165,wd=.20,cardk=1.):
    """stems: list of (polyline, radii, sides); limbs: (positions, directions, lengths)"""
    p0,d0,L=limbs;Pb=grow(p0,d0,L,13,rng,trop=lambda t:Z*(-.25 if t<.55 else rise),wander=wd);m=np.linspace(0,1,13);wood(ms,Pb,np.clip(limbr*L,.012,.075)[:,None]*(1-m)**.75+.006,8,bk,lod,(.026,9),44,m1=5)
    i,t,Ps,ls,j,t3,P3,l3=pine_twigs(Pb,L,rng,flat,sp2,sp3,t0,rise);lf='leaf_'+kind
    if lod==2:
        tubes(ms,Ps[:,[0,1,3,5]],(np.clip(.012*ls,.005,.015)[:,None]*(1-np.array([0,.2,.6,1.]))**.8+.003),3,bk);tubes(ms,P3[:,::3],np.array([[.0045,.0028]])*np.ones((len(P3),1)),3,bk)
        E=[(P3[:,-1]-(P3[:,-1]-P3[:,-2])*.6,P3[:,-1]-P3[:,-2],t3,j)];q=np.arange(len(Ps));E.append((Ps[:,-1],Ps[:,-1]-Ps[:,-2],np.ones(len(q)),q));k=l3>.16;pm,tm=sample(P3[k],np.arange(k.sum()),rng.uniform(.25,.6,k.sum()));E.append((pm,tm+rnd_unit(rng,len(pm))*.7+Z*.3,t3[k]*.6,j[k]))
        p=np.concatenate([e[0] for e in E]);d=unit(np.concatenate([e[1] for e in E])+rnd_unit(rng,len(p))*[.3,.3,.15]+Z*(.55 if kind=='redpine' else .30));tb=np.concatenate([e[2] for e in E]);jj=np.concatenate([e[3] for e in E]);n=len(p);l=rng.uniform(.11,.22,n)*nl/.13;tl=np.clip(.35+.65*t[i[jj]] if False else .45+.55*t[jj],0,1)
        col=patchy(rng,p,tint(rng,lf,n,.13,.12),1.7,.14)*(.60+.32*tb+.20*tl)[:,None];lo=p[:,2]<3.8;nn=max(18,int((budget-ms.tris())/(n+1.1*lo.sum())));nn,b=np.where(lo,int(nn*2.1),nn),np.where(lo,b*.55,b);tufts(ms,p,d,l,rng.uniform(.85,1.15,n)*nl,nn,lf,col,rng,b);return finish(ms,2)
    if lod==1:
        p=P3[:,0]*.75+P3[:,-1]*.25;d=unit(P3[:,-1]-P3[:,0]);k=pick(rng,len(p),(6950-ms.tris())//2,.2+t3);p,d,q=p[k],d[k],(.35+.65*t3[k])*(.5+.5*t[j[k]]);N=len(k);s=np.clip(l3[k]*1.5+nl*2.6,.46,1.0)*cardk;c=cen(p);cards(ms,kind,p,unit(d+Z*.15),unit((p-c)*.35/np.linalg.norm(p-c,axis=1,keepdims=True)+rnd_unit(rng,N)+Z*.2),s,s,rng.integers(0,3,N),shade(rng,q,.42,.66,.10),c);return finish(ms,1)
    m=(498-ms.tris())//2;k=pick(rng,len(Ps),m,ls);N=len(k);d=unit(Ps[k,-1]-Ps[k,0]);p=Ps[k,0]-d*.1;s=np.clip(ls[k]*1.35+.25,.7,2.3)*cardk;c=cen(p);cards(ms,kind,p,d,roll(d,Z,np.where(np.arange(N)%3==0,rng.uniform(.7,1.15,N),rng.normal(0,.45,N))),s,s*.95,3,shade(rng,.4+.6*t[k],.42,.66,.10),c);return finish(ms,0)
def redpine(v=0,lod=2):
    """油松: scaly grey brown plates, orange higher up, long level limbs, foliage in flat dark clouds. 0: leaning slope tree, 1: broad lawn tree with limbs low, 2: old flat-topped tree"""
    rng=np.random.default_rng(1700+v);bark('bark_redpine');bark('bark_redpineup');ms=Mesh(f'redpine_{v}_l{lod}')
    H,rt,zc,lean,nl,bend=[(9.4,.165,3.6,(1.7,.4),50,.35),(8.6,.20,1.9,(.2,.1),74,.12),(11.8,.26,5.4,(1.2,-.7),50,.55)][v];T=stem(H,rng,30,.07,lean,bend);tr=rt*(1-np.clip(T[:,2]/H,0,1)**1.25)**.8+.03;tw=flare(rng,.25,.45,5);c=int(np.searchsorted(T[:,2],[.42,.55,.40][v]*H))
    wood(ms,T[None,:c+1],tr[None,:c+1],18,'bark_redpine',lod,wrap=True,tweak=tw);wood(ms,T[None,c:],tr[None,c:],14,'bark_redpineup',lod,wrap=True,tweak=tw)
    w=np.sort(rng.random(nl))**[.8,.95,.75][v];z=zc+(H*.985-zc)*np.round(w*13)/13+rng.normal(0,.07,nl);z=np.clip(z,zc,H*.985);f=(z-zc)/(H-zc);az=np.arange(nl)*2.39996+rng.normal(0,.45,nl)
    L=[lambda f:4.0*np.interp(f,[0,.2,.5,.8,1],[.70,1.,.98,.78,.42]),lambda f:4.5*np.interp(f,[0,.15,.4,.7,.9,1],[.88,1.,.90,.66,.42,.2]),lambda f:4.4*np.interp(f,[0,.25,.55,.85,1],[.55,.80,1.,.95,.62])][v](f)*np.where(rng.random(nl)<.62,rng.uniform(.82,[1.12,1.0,1.12][v],nl),rng.uniform(.45,.78,nl));el=np.radians([np.interp(f,[0,.5,1],[-4,8,30]),np.interp(f,[0,.4,1],[6,18,56]),np.interp(f,[0,.5,1],[-8,2,14])][v]+rng.normal(0,6,nl))
    if v==1:el=np.maximum(el,np.radians(7))
    s=grow(at_z(T,rng.uniform(1.8,zc+.4,6)),dirs(rng.uniform(0,6.28,6),np.radians(rng.uniform(-10,20,6))),rng.uniform(.12,.6,6),4,rng,wander=.3);wood(ms,s,np.linspace(.022,.008,4)[None],5,'bark_redpine',lod,(9,9))
    ax=T[-1];cen=lambda p:np.stack([np.interp(p[:,2],T[:,2],T[:,0]),np.interp(p[:,2],T[:,2],T[:,1]),np.clip(p[:,2]-1.3,zc-1,H-2.)],1);return pine(ms,'redpine',None,(at_z(T,z),dirs(az,el),L),rng,lod,'bark_redpineup',.155,338000,cen,flat=[.75,.45,.9][v],sp2=[.30,.33,.30][v],sp3=[.098,.150,.110][v],t0=[.26,.14,.30][v],rise=[.35,.45,.25][v],b=[.0110,.0135,.0110][v],wd=[.20,.11,.20][v])
def lacebark(v=0,lod=2):
    """白皮松: chalky patchwork bark, 0: several slim stems from the ground, loose upswept oval crown, 1: single stem, dense broad cone, limbs nearly from the ground"""
    rng=np.random.default_rng(1800+v);bark('bark_lacebark');ms=Mesh(f'lacebark_{v}_l{lod}');P0=[];D0=[];LL=[]
    if v==0:
        H=11.2;m=4;tz=1.15;base=stem(tz,rng,8,.02,(.10,.03));wood(ms,base[None],np.linspace(.235,.20,8)[None],18,'bark_lacebark',lod,wrap=True,tweak=flare(rng,.3,.4,4));a0=rng.uniform(0,6.28);G1=[]
        for k in range(m):
            a=a0+k*2*pi/m+rng.normal(0,.25);h=[1.,.95,.90,.86][k]*H;l1=(h-tz)*1.04;G=grow(base[-1][None]-Z*.45+[[math.cos(a)*.07,math.sin(a)*.07,0]],dirs(np.array([a]),np.radians([[82,74,71,76][k]])),l1,24,rng,trop=Z*.45,wander=.10)[0];G1.append((G,[.120,.108,.10,.095][k],a))
            for q in range(2): # every stem forks again low down into slim, almost upright leaders
                c=rng.integers(4,10);a2=a+rng.choice([-1,1])*rng.uniform(.5,1.3);e_=dirs(np.array([a2]),np.radians([rng.uniform(58,68)]));G2=grow(G[c][None],e_,(l1*(1-c/23))*rng.uniform(.80,.95),20,rng,trop=Z*.7,wander=.10)[0];G1.append((G2,[.120,.108,.10,.095][k]*.62,a2))
        for G,r,a in G1:
            u=np.linspace(0,1,len(G));wood(ms,G[None],(r*(1-u**1.2)**.8+.010)[None],12,'bark_lacebark',lod,(.01,.05),wrap=lod==2,m0=3,m1=6);n=17;z=np.linspace(3.1,G[-1,2]-.10,n)+rng.normal(0,.12,n);f=(z-3.1)/(H-3.1);az=np.arange(n)*2.39996+rng.uniform(0,6);o=np.cos(az-a);L=2.5*np.interp(f,[0,.2,.5,.8,1],[.55,.95,1.,.78,.34])*rng.uniform(.6,1.1,n)*(1+.30*o);k_=o>-.85;P0.append(at_z(G,z)[k_]);D0.append(dirs(az,np.radians(np.interp(f,[0,.5,1],[30,44,66])+rng.normal(0,8,n)))[k_]);LL.append(L[k_])
        zc=2.3
    else:
        H=8.0;T=stem(H,rng,26,.05);wood(ms,T[None],(.135*(1-np.clip(T[:,2]/H,0,1))**.85+.012)[None],16,'bark_lacebark',lod,wrap=True,tweak=flare(rng,.22,.4,5));n=84;z=.95+(H*.98-.95)*(np.round(np.linspace(0,1,n)*15)/15*.7+np.linspace(0,1,n)*.3);f=(z-.95)/(H-.95);az=np.arange(n)*2.39996+rng.normal(0,.4,n);P0=[at_z(T,z)];D0=[dirs(az,np.radians(np.interp(f,[0,.4,1],[14,32,66])+rng.normal(0,7,n)))];LL=[2.75*np.interp(f,[0,.12,.35,.7,.92,1],[.72,1.,.92,.55,.26,.12])*rng.uniform(.6,1.1,n)];zc=.95
    L=np.concatenate(LL);cen=lambda p:np.stack([0*p[:,0],0*p[:,0],np.clip(p[:,2]-1.3,.8,H-2.6)],1);return pine(ms,'lacebark',None,(np.concatenate(P0),np.concatenate(D0),L),rng,lod,'bark_lacebark',[.118,.108][v],342000,cen,flat=.25,sp2=.22,sp3=.100 if v==0 else .085,t0=.24 if v==0 else .12,rise=.8,b=[.0135,.0105][v],limbr=.0125,wd=.18,cardk=1.22 if v==0 else 1.0)
# ------------------------------------------------------------------ 竹 (早园竹)
def bamboo_leaves(ms,Q,rng,K,L=(.085,.145),t0=.3):
    i,p,tt,sd=along(Q,rng,K,t0,1.,.05,3.14);N=len(i);d=unit(tt*.7+sd*[.8,.8,.3]-Z*rng.uniform(.15,.85,(N,1)));l=rng.uniform(*L,N);c=patchy(rng,p,tint(rng,'leaf_bamboo',N,.17,.14,.012),1.1,.14);leaves(ms,p,d,unit(Z+rnd_unit(rng,N)*.55),l,l*rng.uniform(.13,.17,N),LENS,'leaf_bamboo',c,.16,rng.uniform(.4,1.6,N));return N
def bamboo(v=0,lod=2):
    """grove piece: 0 = 2 x 2 m, 1 = 3 x 1.2 m strip; slim green culms with pale rings under the nodes, bare below, leafy arching tops"""
    rng=np.random.default_rng(1900+v);ms=Mesh(f'bamboo_{v}_l{lod}');X,Y,n,H0=[(2.,2.,46,4.7),(3.,1.2,44,4.0)][v];g=rng.uniform(-.5,.5,(n*8,2))*[X,Y];keep=[0]
    for i in range(1,len(g)):
        if len(keep)<n and np.linalg.norm(g[keep]-g[i],axis=1).min()>.17:keep.append(i)
    g=g[keep];n=len(g);H=H0*rng.uniform(.72,1.1,n);M=25;az=rng.uniform(0,6.28,n);o=g/[X/2,Y/2];d=unit(np.column_stack([np.cos(az)*.04+o[:,0]*.06,np.sin(az)*.04+o[:,1]*.06,np.ones(n)]));hv=np.column_stack([np.cos(az),np.sin(az),np.full(n,-.45)])+np.column_stack([o*.5,np.zeros(n)])
    P=np.empty((n,M,3));P[:,0]=np.column_stack([g,np.full(n,-.04)]);q=d
    for k in range(1,M): t=k/(M-1);q=unit(q+hv*(.075*t**3.2));P[:,k]=P[:,k-1]+q*(H/(M-1))[:,None]
    r=rng.uniform(.0095,.0155,n);R=r[:,None]*(1-np.linspace(0,1,M)**1.6*.86);old=rng.random(n)<.18
    if lod==2:
        M2=2*M-1;s=np.linspace(0,1,M2);i=np.repeat(np.arange(n),M2);pp,_=sample(P,i,np.tile(s,n));R2=np.stack([np.interp(s,np.linspace(0,1,M),x) for x in R]);R2[:,2::4]*=1.18
        for m,k in(('bamboo_culm',~old),('bamboo_old',old)):tubes(ms,pp.reshape(n,M2,3)[k],R2[k],7,m,uvsize=1)
        j=np.arange(2,M2-6,4);i=np.repeat(np.arange(n),len(j));tn=np.tile(s[j],n)-.0035;a,tt=sample(P,i,tn);rr=np.interp(np.tile(s[j],n),np.linspace(0,1,M),1-np.linspace(0,1,M)**1.6*.86)*r[i];tubes(ms,np.stack([a-tt*.007,a+tt*.007],1),np.stack([rr*1.05,rr*1.10],1),7,'bamboo_node',uvsize=1)
    else:
        k=np.arange(n) if lod else pick(rng,n,16);idx=[0,9,17,24] if lod else [0,14,24]
        for m,kk in(('bamboo_culm',k[~old[k]]),('bamboo_old',k[old[k]])):
            if len(kk):tubes(ms,P[kk][:,idx],R[kk][:,idx]*(1.1 if lod else 1.5),4 if lod else 3,m,uvsize=1)
    # two uneven branches at every node of the upper half
    K=13;i=np.repeat(np.arange(n),2*K);t=np.clip(np.tile(np.repeat(np.linspace(.36,.985,K),2),n)+rng.normal(0,.012,len(i)),.3,.99);p,tt=sample(P,i,t);N=len(i);a=np.tile(np.repeat(np.arange(K)*pi,2)+np.tile([-.35,.35],K),n)+rng.uniform(0,6.28,n)[i]+rng.normal(0,.3,N);l=np.interp(t,[.36,.5,.75,1],[.38,.66,.50,.20])*rng.uniform(.55,1.15,N);e=np.radians(rng.uniform(28,58,N));d=dirs(a,e);B1=grow(p,d,l,6,rng,trop=lambda t:-Z*(.2+1.1*t),wander=.15)
    if lod==2:
        tubes(ms,B1,np.linspace(.0032,.0012,6)*np.ones((N,1)),3,'bamboo_culm',uvsize=1);i2,p2,t2,sd=along(B1,rng,4,.22,1.,.06,2.2);Q=grow(p2,unit(t2*.8+sd*.7-Z*.1),rng.uniform(.10,.24,len(i2)),3,rng,trop=-Z*.9,wander=.15);bamboo_leaves(ms,Q,rng,4);bamboo_leaves(ms,B1[:,2:],rng,4)
        m=700;c=np.column_stack([rng.uniform(-.5,.5,(m,2))*[X,Y]*1.05,rng.uniform(.004,.02,m)]);a=rng.uniform(0,6.28,m);l=rng.uniform(.07,.12,m);leaves(ms,c,dirs(a,a*0),Z+rng.standard_normal((m,3))*.15,l,l*.15,KITE,'leaf_bamboo',np.array([.33,.25,.12])*np.exp(rng.standard_normal((m,1))*.25),0);return finish(ms,2)
    cen=lambda p:np.column_stack([p[:,:2]*.15,np.clip(p[:,2]-.9,1.,2.6)])
    if lod==1: k=pick(rng,N,(5200-ms.tris())//2);s=np.clip(l[k]*1.25,.40,.80);cards(ms,'bamboo',p[k],unit(d[k]*.9-Z*.05),roll(d[k],Z,rng.normal(0,.8,len(k))),s,s*.95,rng.integers(0,3,len(k)),shade(rng,rng.uniform(.4,1,len(k)),.5,.52)*np.interp(p[k,2],[1.5,4],[.82,1.05]),cen(p[k]));return finish(ms,1)
    k=pick(rng,N,(498-ms.tris())//2);s=np.interp(t[k],[.36,.6,1],[1.0,1.25,.8]);dv=unit(d[k]*[1,1,.2]*.55+Z*.8);cards(ms,'bamboo',p[k]-Z*.35,dv,unit(d[k]*[1,1,0]+rnd_unit(rng,len(k))*.6),s,s*.95,3,shade(rng,rng.uniform(.4,1,len(k)),.5,.52),cen(p[k]));return finish(ms,0)
# ------------------------------------------------------------------ 桧柏绿篱
def hedge_juniper(v=0,lod=2):
    """clipped juniper hedge, 2 m along x: matt, bristly, darker than box; brown stems show at the foot"""
    rng=np.random.default_rng(2000+v);bark('bark_juniper');ms=Mesh(f'hedge_juniper_{v}_l{lod}');H,W=[(1.0,.80),(.65,.60)][v];X,Y=1.,W/2;e=.10 if lod==2 else .025;zb=.10 if lod else .01;kind='hedge_juniper'
    b=np.array([[-X+e*0,-Y+e,zb],[X,-Y+e,zb],[X,Y-e,zb],[-X,Y-e,zb],[-X,-Y+e,H-e],[X,-Y+e,H-e],[X,Y-e,H-e],[-X,Y-e,H-e]])
    F=[(0,1,5,4),(2,3,7,6),(4,5,6,7),(1,2,6,5),(3,0,4,7),(3,2,1,0)];nr=np.array([[0,-1,0],[0,1,0],[0,0,1],[1,0,0],[-1,0,0]],float);A=np.array([2*H,2*H,2*W,W*H,W*H])
    m=18;st=grow(np.column_stack([np.linspace(-.93,.93,m),rng.uniform(-.12,.12,m),np.full(m,-.03)]),dirs(rng.uniform(0,6.28,m),np.radians(rng.uniform(65,88,m))),.35,4,rng,wander=.3)
    if lod: wood(ms,st,np.linspace(.013,.010,4)[None],5,'bark_juniper',2 if lod==2 else 1,(.0,.0),18,m1=2)
    if lod==2:
        ms.add(b,np.array([t for q in F for t in((q[0],q[1],q[2]),(q[0],q[2],q[3]))]),'conifer_core');n=(A*[1150,1150,1350,1150,1150]).astype(int);ps=[];ns=[]
        for k in range(5):
            u=rng.uniform(-1,1,n[k]);w=rng.random(n[k]);ps.append([np.column_stack([u*X,0*u-Y,zb+w*(H-zb)]),np.column_stack([u*X,0*u+Y,zb+w*(H-zb)]),np.column_stack([u*X,(w*2-1)*Y,0*u+H]),np.column_stack([0*u+X,u*Y,zb+w*(H-zb)]),np.column_stack([0*u-X,u*Y,zb+w*(H-zb)])][k]);ns.append(np.tile(nr[k],(n[k],1)))
        p=np.concatenate(ps);q=np.concatenate(ns);N=len(p);fb=Fbm(rng,.6,2);hh=np.array([X+9,Y,H]);ed=np.clip((np.abs(p)-(hh-.07))/.07,0,1)*[0,1,1];cor=np.sort(ed,1)[:,1];p=p-unit(q+ed*np.sign(p)*.8)*(cor**2*.03)[:,None]+q*(fb(p)*.022)[:,None];q=unit(q+ed*np.sign(p)*.7);k=~((p[:,2]<.24)&(rng.random(N)<.5));p,q=p[k],q[k];N=len(p)
        l=rng.uniform(.07,.13,N);d=unit(q+rnd_unit(rng,N)*.55+Z*.30);Q=grow(p-d*l[:,None]*.85,d,l,3,rng,trop=Z*.4,wander=.15);cc=np.full(N,4);j=np.repeat(np.arange(N),4);o,td=sample(Q,j,rng.uniform(.25,1,len(j)));S=grow(o,unit(td*.8+rnd_unit(rng,len(j))*.7+q[j]*.3),rng.uniform(.028,.055,len(j)),3,rng);lS=np.linalg.norm(S[:,-1]-S[:,0],axis=1)
        c=patchy(rng,p,tint(rng,'leaf_hedge_juniper',N,.18,.13),.8,.16);br=rng.random(N)<.02;c[br]=[.10,.062,.026];fringe(ms,S,lS,.013,.014,[0.,2.1,4.2],'leaf_hedge_juniper',c[j]*rng.uniform(.75,1.2,(len(j),1)),rng,1.,1.5,.55,1.2,taper=.5);return finish(ms,2)
    # light: the closed face of tile 3 on a box, sprigs over the arrises
    if not os.path.exists(TEX+'leaf_hedge_juniper.png'):make_card(kind)
    for q,nn in zip(F[:5],nr):
        a=b[list(q)];k=2 if abs(nn[0])<.5 else 1;hh=min(np.linalg.norm(a[3]-a[0]),1.)
        for s in range(k): c=np.stack([a[0]+(a[1]-a[0])*s/k,a[0]+(a[1]-a[0])*(s+1)/k,a[3]+(a[2]-a[3])*(s+1)/k,a[3]+(a[2]-a[3])*s/k]);wv=np.linalg.norm(c[1]-c[0]);uv=np.array([[.505,.505],[.505+.49*wv,.505],[.505+.49*wv,.505+.49*hh],[.505,.505+.49*hh]]);lo=np.array([.6,.6,1.,1.]) if nn[2]<.5 else np.ones(4);ms.add(c,np.array([[0,1,2],[0,2,3]]),'card_'+kind,np.repeat(lo[:,None],3,1)*.95,uv,True,np.tile(unit(nn+Z*.15),(4,1)))
    m=[34,330][lod];k=rng.choice(5,m,p=np.array([.27,.27,.40,.03,.03]));u=rng.uniform(-1,1,m);w=rng.random(m)
    if lod==0:k=np.where(np.arange(m)%2,0,1);w[:]=1
    p=np.where((k==0)[:,None],np.column_stack([u*X,0*u-Y,zb+w*(H-zb)]),np.where((k==1)[:,None],np.column_stack([u*X,0*u+Y,zb+w*(H-zb)]),np.where((k==2)[:,None],np.column_stack([u*X,(w*2-1)*Y,0*u+H]),np.where((k==3)[:,None],np.column_stack([0*u+X,u*Y,zb+w*(H-zb)]),np.column_stack([0*u-X,u*Y,zb+w*(H-zb)])))));q=nr[k];s=rng.uniform(.14,.22,m) if lod else np.full(m,.22);d=unit(q*.8+Z*.6+rnd_unit(rng,m)*.4);cards(ms,kind,p-d*s[:,None]*.72,d,unit(q+rnd_unit(rng,m)*.8),s,s*1.1,rng.integers(0,3,m),shade(rng,.4+.5*p[:,2]/H,.42,.40),np.zeros((m,3))+[0,0,H*.3]);return finish(ms,lod)
# ------------------------------------------------------------------ atlas tiles
SPAN=dict(cedar=(.95,.95,.95,3.4),juniper=(.52,.52,.52,1.35),metasequoia=(.62,.62,.62,2.1),arborvitae=(.44,.44,.44,1.25),lacebark=(.64,.64,.64,1.45),redpine=(.78,.78,.78,1.75),bamboo=(.62,.62,.62,1.25),hedge_juniper=(.20,.20,.20,1.0))
def tile(kind,k,rng):
    """geometry of one atlas tile in metres: x across, z up, stem at (0,0,0); seen from -y"""
    ms=Mesh(f'tile_{kind}{k}');S=SPAN[kind][k];top=lambda:[a.__setitem__(slice(None),np.column_stack([a[:,0],-a[:,2],a[:,1]])) for a in ms.v];y=np.array([[0,1.,0]]);o=np.zeros((1,3));lf='leaf_'+kind
    if kind=='cedar':
        L=np.array([S*.97]);P=grow(o,y,L,14,rng,wander=.05)
        if k<3: tubes(ms,P,np.linspace(.010,.003,14)[None],5,'bark_cedar');cedar_fol(ms,P,L*2.0 if k<2 else L*1.5,rng,2,0,.0075,.1 if k<2 else .6,1.5 if k<2 else 1.25)
        else: tubes(ms,P,np.linspace(.04,.006,14)[None],6,'bark_cedar');cedar_fol(ms,P,L*1.12,rng,2,0,.013,.08,1.9)
        if k!=2:top()
        else:[a.__setitem__(slice(None),np.column_stack([a[:,2],a[:,0],a[:,1]])) for a in ms.v]
    elif kind=='metasequoia':
        L=np.array([S*.97]);P=grow(o,y,L,14,rng,wander=.05);tubes(ms,P,np.linspace(.006 if k<3 else .02,.002,14)[None],5,'bark_metasequoia');meta_fol(ms,P,L*(1.3 if k<3 else 1.),rng,2,60000 if k<3 else 110000,9,.060 if k<3 else .070,.036 if k<3 else .024);top()
    elif kind in('juniper','arborvitae'):
        n=5 if k<3 else 13;l=rng.uniform(.42,.62,n)*S if k<3 else rng.uniform(.3,.60,n)*S;a=np.linspace(-1,1,n) if k<3 else rng.uniform(-1,1,n);p=np.column_stack([a*.02,rng.normal(0,.03,n),np.linspace(0,.10,n)[rng.permutation(n)]*S]) if k<3 else np.column_stack([a*.20*S,rng.uniform(-.15,.15,n)*S,rng.uniform(0,.38,n)*S]);d=unit(np.column_stack([a*(.72 if k<3 else .30)+rng.normal(0,.08,n),rng.normal(0,.25,n),np.ones(n)]))
        P=grow(p,d,l,8,rng,trop=Z*.5,wander=.14);bk='bark_'+kind;tubes(ms,P,np.linspace(.006 if k<3 else .012,.002,8)*np.ones((n,1)),4,bk);sz=.50 if k<3 else .72
        if kind=='juniper':dark(ms,P,rng,60 if k<3 else 500,lf,(.04,.09),(.3,.8));plumes(ms,P,l,rng,2,0,.10,34 if k<3 else 26,sz,gp=.0085 if k<3 else .013)
        else:dark(ms,P,rng,40 if k<3 else 420,lf,(.04,.09),(.3,.8),col=(.014,.020,.007));arbor_fol(ms,P,l,rng,2,10000 if k<3 else 90000,.12,19 if k<3 else 30,sz*(1.25 if k<3 else 1))
    elif kind in('redpine','lacebark'):
        nl=dict(redpine=.125,lacebark=.082)[kind]
        if k<3:
            n=5;bk='bark_'+kind.replace('redpine','redpineup');P=grow(np.column_stack([np.zeros((n,2)),rng.uniform(0,.22,n)*S]),unit(np.column_stack([np.linspace(-.8,.8,n)+rng.normal(0,.1,n),rng.normal(0,.3,n),np.ones(n)])),rng.uniform(.40,.62,n)*S,6,rng,trop=Z*.35,wander=.15);tubes(ms,P,np.linspace(.006,.003,6)*np.ones((n,1)),4,bk)
            i2,p2,t2,sd=along(P,rng,3,.35,1.,.05,3.14);Q=grow(p2,unit(t2*.8+sd*[1,.5,.6]*.8),rng.uniform(.10,.17,len(i2))*S,3,rng,trop=Z*.4);tubes(ms,Q,np.linspace(.003,.002,3)*np.ones((len(Q),1)),3,bk);p=np.concatenate([P[:,-1]-(P[:,-1]-P[:,-2])*.5,Q[:,-1]]);d=unit(np.concatenate([P[:,-1]-P[:,-2],Q[:,-1]-Q[:,-2]])+Z*.3);nn=150
        else:
            L=np.array([S*.93]);P=grow(o,y,L,10,rng,wander=.1);tubes(ms,P,np.linspace(.022,.008,10)[None],5,'bark_'+kind.replace('redpine','redpineup'));i,t,Ps,ls,j,t3,P3,l3=pine_twigs(P,L*1.25,rng,.6,.095,.115,.08,.2);tubes(ms,Ps,np.linspace(.007,.003,6)*np.ones((len(Ps),1)),4,'bark_'+kind.replace('redpine','redpineup'));p=np.concatenate([P3[:,-1],Ps[:,-1],P3[:,1]]);d=unit(np.concatenate([P3[:,-1]-P3[:,-2],Ps[:,-1]-Ps[:,-2],P3[:,1]-P3[:,0]])+Z*.25);nn=90
        n=len(p);tufts(ms,p,d,rng.uniform(.10,.17,n)*nl/.12*(1 if k<3 else 1.5),rng.uniform(.85,1.1,n)*nl*(1 if k<3 else 1.45),nn,lf,tint(rng,lf,n,.15,.12)*(1 if k<3 else rng.uniform(.65,1.15,(n,1))),rng,.0040 if k<3 else .0062)
        if k==3:top()
    elif kind=='bamboo':
        if k<3: P=grow(o,Z[None]+[[.1,0,0]],np.array([S*.8]),8,rng,wander=.12);tubes(ms,P,np.linspace(.004,.0015,8)[None],4,'bamboo_culm',uvsize=1);i2,p2,t2,sd=along(P,rng,17,.06,1.,.03,3.14);Q=grow(p2,unit(t2*.7+sd*[1,.5,1]*.9),rng.uniform(.12,.30,len(i2)),3,rng,trop=-Z*1.0,wander=.15);bamboo_leaves(ms,Q,rng,9,t0=.1)
        else: n=5;P=grow(np.column_stack([np.linspace(-.3,.3,n),rng.normal(0,.1,n),np.zeros(n)]),Z+rng.normal(0,.07,(n,3)),np.full(n,S*.92),8,rng,wander=.08);tubes(ms,P,np.linspace(.008,.002,8)*np.ones((n,1)),4,'bamboo_culm',uvsize=1);i1,p1,t1,sd=along(P,rng,12,.1,1.,.02,2.6);B1=grow(p1,unit(t1*.7+sd),rng.uniform(.2,.42,len(i1)),5,rng,trop=-Z*.8);i2,p2,t2,sd=along(B1,rng,4,.1,1.,.03,3.);Q=grow(p2,unit(t2*.8+sd*.8),rng.uniform(.08,.2,len(i2)),3,rng,trop=-Z);bamboo_leaves(ms,Q,rng,5,t0=.1)
    else:
        if k<3: n=9;p=np.column_stack([rng.uniform(-.35,.35,n)*S,rng.uniform(-.1,.1,n)*S,rng.uniform(0,.15,n)*S]);P=grow(p,unit(Z+rng.normal(0,.28,(n,3))),rng.uniform(.5,.8,n)*S,4,rng);m=170;q=0
        else: n=1500;p=np.column_stack([rng.uniform(-.55,.55,n)*S,rng.uniform(0,.05,n),rng.uniform(-.05,1.05,n)*S]);P=grow(p,unit([0,-.9,.45]+rnd_unit(rng,n)*.6),rng.uniform(.06,.11,n),4,rng);m=9500;V=np.array([[-.6,.03,-.1],[.6,.03,-.1],[.6,.03,1.1],[-.6,.03,1.1]])*S;ms.add(V,np.array([[0,1,2],[0,2,3]]),lf,np.tile([.022,.034,.011],(4,1)))
        j=rng.integers(0,n,m);oo,td=sample(P,j,rng.random(m));Q=grow(oo,unit(td*.8+rnd_unit(rng,m)*.7),rng.uniform(.028,.055,m),3,rng);fringe(ms,Q,np.linalg.norm(Q[:,-1]-Q[:,0],axis=1),.009,.013,[0.,2.1,4.2],lf,tint(rng,lf,n,.18,.13)[j]*rng.uniform(.7,1.2,(m,1)),rng,1.,1.5,.55,1.2,taper=.5)
    f=.97/S
    if k==3 and kind=='hedge_juniper':f=1./S
    for a in ms.v:a*=f;a[:,2]-=.495
    return ms
def make_card(kind,res=1024,lift=1.22):
    """tex/leaf_<kind>.png, straight alpha, colour bled into the transparent part; rendered in its own scene from the same leaf geometry"""
    import fcntl,preview
    path=TEX+f'leaf_{kind}.png';old=bpy.context.window.scene if bpy.context.window else bpy.context.scene;sc=bpy.data.scenes.new('card');bpy.context.window.scene=sc;rng=np.random.default_rng(sum(map(ord,kind)));obs=[]
    for k in range(4):
        ob=tile(kind,k,rng).build();ob.location=((k%2)-.5,0,(k//2)-.5);obs.append(ob)
        me=ob.data;co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);co[:,0]=np.clip(co[:,0],-.497,.497);co[:,2]=np.clip(co[:,2],-.499,.497);me.vertices.foreach_set('co',co.ravel());me.update()
    w=bpy.data.worlds.new('cardw');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.
    cd=bpy.data.cameras.new('cardc');cd.type='ORTHO';cd.ortho_scale=2;c=bpy.data.objects.new('cardc',cd);sc.collection.objects.link(c);c.location=(0,-6,0);c.rotation_euler=(pi/2,0,0);sc.camera=c
    preview.cycles(res,res,48);sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath=path
    with open('/tmp/tsinghua_gpu.lock','w') as f: fcntl.flock(f,fcntl.LOCK_EX);bpy.ops.render.render(write_still=True,scene=sc.name)
    im=bpy.data.images.load(path);a=np.empty(res*res*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);a=a.reshape(res,res,4);al=a[...,3];k=(al>.35).astype(np.float32);rgb=a[...,:3]*k[...,None]
    lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);want=np.array(LEAF['leaf_'+kind][0])*lift;lin*=want.mean()/max(lin[k>0].mean(),1e-4);rgb=np.where(lin<=.0031308,lin*12.92,1.055*np.clip(lin,0,1)**(1/2.4)-.055)*k[...,None]
    fill=rgb.copy();done=k>0;acc=rgb.copy();wt=k.copy()
    for q in range(10):
        s=1 if q<3 else 2**(q-2);acc=sum(np.roll(np.roll(acc,i*s,0),j*s,1) for i in(-1,0,1) for j in(-1,0,1));wt=sum(np.roll(np.roll(wt,i*s,0),j*s,1) for i in(-1,0,1) for j in(-1,0,1));m=(~done)&(wt>1e-6);fill[m]=acc[m]/wt[m][:,None];done|=m;x=wt.max();acc/=x;wt/=x
    print('LINE card',kind,'cover',[round(float(k[(0 if q<2 else res//2):(res//2 if q<2 else res),(0 if q%2==0 else res//2):(res//2 if q%2==0 else res)].mean()),2) for q in range(4)],flush=True)
    _save(path,np.concatenate([fill,al[...,None]],-1)[::-1]);bpy.context.window.scene=old
    for o in obs+[c]:bpy.data.objects.remove(o)
    bpy.data.scenes.remove(sc);return path
# ------------------------------------------------------------------ assets
KINDS=dict(cedar=(cedar,3),juniper=(juniper,3),metasequoia=(metasequoia,2),arborvitae=(arborvitae,2),lacebark=(lacebark,2),redpine=(redpine,3),bamboo=(bamboo,2),hedge_juniper=(hedge_juniper,2))
ASSETS={f'{k}_{i}':(lambda lod=2,f=f,i=i:f(i,lod)) for k,(f,n) in KINDS.items() for i in range(n)}
from tree_tune import tuned
ASSETS=tuned(ASSETS)                                     # lod 1 and 0 corrected to the colour and density of lod 2
def _env(k,d):return os.environ.get(k,d)
def build():
    """previews: T_ONLY=cedar_0,juniper_1  T_LOD=2  T_GAP=2 (metres between crowns)  T_ROW=5 (repeat each)"""
    names=[n for n in _env('T_ONLY','').split(',') if n] or list(ASSETS);gap=float(_env('T_GAP','2'));x=0.;rep=int(_env('T_ROW','1'))
    for l in _env('T_LOD','2').split(','):
        for n in names:
            o=ASSETS[n](int(l));c=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);r=np.abs(c[:,0]).max();print('LINE',n,'lod',l,'tris',len(o.data.polygons),'size',np.round(np.ptp(c,axis=0),1),'x',round(x+r,1),flush=True)
            for k in range(rep):
                q=o if k==0 else bpy.data.objects.new(o.name,o.data)
                if k:bpy.context.collection.objects.link(q)
                x+=r;q.location=(x,0,0);q.rotation_euler.z=k*2.1;x+=r+gap
def sheet():
    """contact sheet for one long-lens render (--fn sheet): a column per name in T_ONLY, a row per level in T_LOD, T_COL x T_ROWH metres per cell"""
    names=_env('T_ONLY','').split(',');cw=float(_env('T_COL','13'));rh=float(_env('T_ROWH','19'));L=_env('T_LOD','2,1,0').split(',')
    for r,l in enumerate(L):
        for c,n in enumerate(names):
            o=ASSETS[n](int(l));o.location=((c-(len(names)-1)/2)*cw,0,(len(L)-1-r)*rh);print('LINE',n,'lod',l,'tris',len(o.data.polygons),flush=True)
if __name__=='__main__' and '--' in sys.argv:
    a=sys.argv[sys.argv.index('--')+1:]
    if a and a[0]=='cards':
        for k in a[1:] or KINDS:
            for b in BARK:bark(b)
            make_card(k)
    if a and a[0]=='bark':
        for b in a[1:] or BARK:bark(b,True)
