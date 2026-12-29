"""Evergreens of the court of 逸夫馆, drawn after ref/yifu (gallery view, New_library_*.JPG, axis_dry.jpg, court_fountain_right.jpg) with the parts of a_trees_conifer.py:
juniper_spread 龙柏 grown wide and leaning, before the two brick piers of the entrance; cypress_cone broad clipped cone with several tips, in the bed before the gallery; juniper_ball 桧柏 with a clean stem and an egg-shaped crown;
juniper_low 砂地柏 carpet juniper. lod 2, 1, 0 as in a_trees_conifer.py. Sizes at s = 1 (width, height): SIZES."""
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import a_trees_conifer as C
from a_trees_conifer import Mesh,Z,pi,grow,dirs,at_z,wood,plumes,arbor_fol,dark,cards,pick,shade,finish,unit,rnd_unit,bark,Fbm
from tree_tune import lift,apply
SIZES=dict(juniper_spread=[(6.6,4.4),(5.8,4.1)],cypress_cone=[(3.5,5.65),(3.3,5.4)],juniper_ball=[(2.5,5.85)],juniper_low=[(3.4,1.45),(3.4,1.35)])      # also in patch_yifu.py (TREE_DIM)
def limb(p,az,el,L,rng,up=.5,M=22,wander=.10):
    return grow(np.array([p],float),dirs(np.array([math.radians(az)]),np.array([math.radians(el)])),np.array([L]),M,rng,trop=Z*up,wander=wander)[0]
TONE=dict(juniper={1:(1.2,1.1,.74,1.),0:(1.25,1.2,.8,1.)},arborvitae={1:(.74,.60,.5,1.),0:(.86,.72,.6,1.)})      # colour of the light versions against lod 2, measured in one picture
def tone(o,k,lod):return lift(apply(o,TONE[k][lod]) if lod<2 else o,k)
def crowns(ms,S,rng,lod,kind,size,total,ndark,step):
    """S=[(axis points, start of the foliage 0..1, radius, branches per metre, profile f(0..1), elevation at foot and tip, stem radius)]"""
    PB=[];LB=[];AX=[]
    for T,t0,R,dens,prof,(e0,e1),rt in S:
        l=np.linspace(0,1,len(T));LT=np.linalg.norm(np.diff(T,axis=0),axis=1).sum();wood(ms,T[None],(rt*(1-l)**.8+.006)[None],10,'bark_juniper',lod,(.02,.02),wrap=lod==2,m1=5)
        n=max(12,int(dens*LT*(1-t0)));f=(np.arange(n)+rng.random(n))/n;t=np.clip(t0+(1-t0)*f,0,.995);u=t*(len(T)-1);i=u.astype(int);w=(u-i)[:,None];p=T[i]*(1-w)+T[i+1]*w;d=unit(T[i+1]-T[i])
        az=np.arange(n)*2.39996+rng.normal(0,.4,n);el=np.radians(np.interp(f,[0,1],[e0,e1])+rng.normal(0,9,n));lump=Fbm(rng,1.7,3);L=np.maximum(R*prof(f)*(1+.30*lump(p*.9+dirs(az,az*0)*1.3))*rng.uniform(.70,1.06,n),.10)
        o=dirs(az,az*0);o=unit(o-d*(o*d).sum(1)[:,None]);b=unit(o*np.cos(el)[:,None]+(d*.7+Z*.5)*np.sin(el)[:,None]);PB.append(grow(p,b,L,8,rng,trop=lambda t:Z*(.1 if t<.4 else .8),wander=.15));LB.append(L);AX.append(p-d*np.minimum(.5,.6*L)[:,None])
    Pb=np.concatenate(PB);Lb=np.concatenate(LB);Ax=np.concatenate(AX);Pb[...,2]=np.maximum(Pb[...,2],.05)
    leaf='leaf_'+kind;fol=plumes if kind=='juniper' else arbor_fol
    wood(ms,Pb,np.clip(.012*Lb,.004,.02)[:,None]*(1-np.linspace(0,1,8))**.8+.003,3,'bark_juniper',lod,(.024,9),12)
    if lod==2:
        dark(ms,Pb,rng,ndark,leaf,l=(.10,.24),t=(.05,.6));fol(ms,Pb,Lb,rng,2,total,dens=step,size=size);return finish(ms,2)
    if lod==1:
        h,t,p,d,lq=fol(ms,Pb,Lb,rng,1,0,dens=step*1.6,size=size);k=pick(rng,len(h),(6400-ms.tris())//2,.25+t);h,t,p,d,lq=h[k],t[k],p[k],d[k],lq[k];N=len(k);n_=unit((p-Ax[h])*[1,1,.3]+rnd_unit(rng,N)*.5);s=np.clip(lq*(1.8 if kind=='juniper' else 1.45),.26,.62 if kind=='juniper' else .46)*min(1.,size*1.1)
        cards(ms,kind,p,unit(d+Z*.3),n_,s,s*.95,rng.integers(0,3,N),shade(rng,t,.36,.72,.12),Ax[h]);return finish(ms,1)
    m=(490-ms.tris())//2;k=pick(rng,len(Lb),m,Lb);N=len(k);d=unit(Pb[k,-1]-Pb[k,0]);p=Pb[k,0]*.55+Pb[k,-1]*.45;s=np.clip(Lb[k]*1.15,.45,1.5)
    cards(ms,kind,p,unit(d*.6+Z*.6),unit((p-Ax[k])*[1,1,.3]+rnd_unit(rng,N)*.5),s*1.1,s,3,shade(rng,rng.uniform(.6,1,N),.36,.72,.12),Ax[k]);return finish(ms,0)
flame=lambda f:np.interp(f,[0,.12,.3,.55,.8,.94,1],[.55,.9,1.,.84,.5,.2,.06])
cone=lambda f:np.interp(f,[0,.06,.2,.5,.75,.9,1],[.84,1.,1.,.80,.50,.27,.07])
egg=lambda f:np.interp(f,[0,.08,.3,.6,.85,1],[.45,.85,1.,.90,.55,.12])
mat_=lambda f:np.interp(f,[0,.3,.8,1],[.6,1.,.9,.3])
def juniper_spread(v,lod):
    """v 0: two leaning leaders and a long bough to +x (left of the door); 1: broader, peak to +x, two small flames at the -x end (right of the door)"""
    rng=np.random.default_rng(4100+v);bark('bark_juniper');ms=Mesh(f'juniper_spread_{v}_l{lod}');Q=[]
    B=[((-.35,0,.05),165,66,4.4,.45,1.05),((-.1,.1,.05),25,72,3.9,.35,.95),((.1,0,.05),2,34,4.1,.45,.80),((-.3,.1,.05),182,40,3.0,.55,.85),((-.2,-.15,.05),200,20,2.6,.55,.65),((.1,-.2,.05),-40,30,2.4,.6,.75),((0,.2,.05),120,35,2.2,.6,.75),((.2,.1,.05),30,14,2.3,.6,.60)] if v==0 else \
      [((.1,0,.05),10,62,4.2,.45,1.05),((-.1,.1,.05),60,78,3.3,.4,.90),((.1,0,.05),-5,30,3.3,.55,.85),((-.6,0,.05),180,66,2.7,.5,.62),((-1.0,-.1,.05),190,56,2.2,.5,.60),((-.2,-.2,.05),-70,34,2.2,.6,.70),((.1,.2,.05),115,36,2.1,.6,.70),((.2,-.1,.05),-25,12,2.6,.6,.62),((-.3,0,.05),172,16,2.2,.6,.55)]
    for p,az,el,L,up,R in B:
        Q.append((limb(p,az,el,L,rng,up,wander=.22),.07,R,58,flame,(22,62),.022*L))
    return tone(crowns(ms,Q,rng,lod,'juniper',.95,250000,3800,6.),'juniper',lod)
def cypress_cone(v,lod):
    rng=np.random.default_rng(4200+v);bark('bark_juniper');ms=Mesh(f'cypress_cone_{v}_l{lod}')
    B=[((0,0,0),0,89.5,5.15,1.42),((-.55,.1,0),180,87.5,4.45,.86),((.55,-.2,0),0,87,3.9,.86),((.05,.55,0),90,87,3.7,.86),((0,-.55,0),-90,87,3.6,.84),((.8,.3,0),20,85,2.4,.72),((-.75,-.45,0),215,85,2.6,.72)] if v==0 else \
      [((0,0,0),0,89.5,4.85,1.42),((.5,.15,0),10,87.5,4.3,.88),((-.5,-.2,0),190,87,3.5,.88),((-.1,.55,0),95,87,3.4,.84),((.1,-.55,0),-85,87,3.6,.84),((-.8,.2,0),170,85,2.2,.74),((.75,-.4,0),-30,85,2.3,.72)]
    Q=[(limb(p,az,el,L,rng,.05,wander=.03),.015,R,56,cone,(-14,66),.014*L) for p,az,el,L,R in B];return tone(crowns(ms,Q,rng,lod,'arborvitae',.85,0,0,4.6) if lod<2 else crowns(ms,Q,rng,2,'juniper',.80,330000,7000,8.),'arborvitae' if lod<2 else 'juniper',lod)
def juniper_ball(v,lod):
    rng=np.random.default_rng(4300+v);bark('bark_juniper');ms=Mesh(f'juniper_ball_{v}_l{lod}');T=limb((0,0,-.05),30,86,5.3,rng,.1,wander=.05);return tone(crowns(ms,[(T,.34,1.02,190,egg,(8,64),.075)],rng,lod,'juniper',.85,230000,2600,7.),'juniper',lod)
def juniper_low(v,lod):
    """boughs of a carpet juniper: they start at the ground and rise in low feathers"""
    rng=np.random.default_rng(4400+v);bark('bark_juniper');ms=Mesh(f'juniper_low_{v}_l{lod}');n=[17,14][v];Q=[]
    for i in range(n):
        a=i*137.5+rng.uniform(-20,20);r=(i/n)**.5*[1.05,.9][v];L=rng.uniform(.75,1.15);Q.append((limb((r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),.04),a+rng.uniform(-35,35),rng.uniform(24,48),L,rng,.35,M=10),.05,.40,34,mat_,(30,55),.012))
    return tone(crowns(ms,Q,rng,lod,'juniper',.62,150000,1500,11.),'juniper',lod)
ASSETS={f'{f.__name__}_{i}':(lambda lod=2,f=f,i=i:f(i,lod)) for f in(juniper_spread,cypress_cone,juniper_ball,juniper_low) for i in range(len(SIZES[f.__name__]))}
def build():
    x=0
    for lv in(2,1,0):
        for n in ASSETS:
            if os.environ.get('T_ONLY') and not n.startswith(tuple(os.environ['T_ONLY'].split(','))):continue
            o=ASSETS[n](lv);c=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);print('LINE',n,'lod',lv,'tris',len(o.data.polygons),'size',np.round(c.max(0)-c.min(0),2),'top',round(float(c[:,2].max()),2),flush=True)
            o.location=(x*6,(lv-2)*30.,0);x=(x+1)%int(os.environ.get('T_N','7'))
