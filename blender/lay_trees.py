"""Every tree of the campus -> data/trees.json [{k,x,y,s,r,v}] (kinds and variants of a_trees_*.py; optional "a" = better asset stem than k, e.g. ginkgo_wash).
Run: <venv python with numpy pillow shapely> blender/lay_trees.py [--redo]   (--redo: read the satellite picture again, ~20 s; else the cached maps in out/lay_trees_maps.npz)
1 maps from research/sat.jpg: evergreen crowns (green blobs, size from scale), trunk shadows (thin dark lines to the NNW start at the foot of a bare tree), twig texture
2 rows and single trees known from photos and research/trees.md, snapped to the trunk shadows   3 evergreen crowns   4 bare crowns   5 hedges, shrubs   6 lotus, reed   7 far background"""
import json,math,os,sys,random,collections,time,glob
import numpy as np
from PIL import Image,ImageDraw
import shapely
from shapely.geometry import Polygon,LineString,Point,MultiPoint,box
from shapely.ops import unary_union
Image.MAX_IMAGE_PIXELS=None
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/';T0=time.time()
rnd=random.Random(1911);rng=np.random.default_rng(1911)
# ================================================================== 1 satellite maps (cells of 2x2 pixels, 0.457 m)
SJ=json.load(open(P+'research/sat.json'));KX,KY=SJ['K']/2,SJ['Ky']/2;CELL=1/KX
def px(x,y):return (np.asarray(x)-SJ['X0'])*KX,(SJ['Y1']-np.asarray(y))*KY
def wd(i,j):return (np.asarray(i)+.5)/KX+SJ['X0'],SJ['Y1']-(np.asarray(j)+.5)/KY
def _box(a,r,ax):
    a=np.moveaxis(a,ax,0);p=np.concatenate([np.repeat(a[:1],r+1,0),a,np.repeat(a[-1:],r,0)]);c=np.cumsum(p,0,dtype=np.float64);return np.moveaxis(((c[2*r+1:]-c[:-2*r-1])/(2*r+1)).astype(np.float32),0,ax)
def blur(a,sig):
    a=a.astype(np.float32)
    if sig<1.2:
        w=min(.25,sig*sig/2)
        for ax in(0,1):a=a*(1-2*w)+w*(np.roll(a,1,ax)+np.roll(a,-1,ax))
        return a
    r=max(1,round((math.sqrt(4*sig*sig+1)-1)/2))
    for _ in range(3):
        for ax in(0,1):a=_box(a,r,ax)
    return a
def shift(a,dx,dy):return np.roll(a,(-int(round(dy)),-int(round(dx))),(0,1))
def maxf(a,r):
    for ax in(0,1):
        m=a.copy()
        for k in range(1,r+1):m=np.maximum(m,np.maximum(np.roll(a,k,ax),np.roll(a,-k,ax)))
        a=m
    return a
SIG=(1.7,2.5,3.7,5.6,8.4)   # blob scales; crown radius = 1.41*sigma*CELL
def maps():
    f=P+'out/lay_trees_maps.npz'
    if os.path.exists(f) and '--redo' not in sys.argv:return dict(np.load(f))
    im=np.asarray(Image.open(P+'research/sat.jpg').convert('RGB'));h,w=im.shape[0]//2*2,im.shape[1]//2*2;im=im[:h,:w].astype(np.float32);L0=im@np.array([.3,.59,.11],np.float32)
    q=lambda a:(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
    d=(-.24,-.97);n=(.97,-.24)                          # shadow direction in the picture (x right, y down) and its normal
    L1=(L0+np.roll(L0,1,0)+np.roll(L0,-1,0))/3;side=(shift(L1,5*n[0],5*n[1])+shift(L1,-5*n[0],-5*n[1]))/2;R=q(np.clip((side-L1)/(side+12),-.3,.6));lum=q(L0);c=[q(im[...,k]) for k in range(3)];del im,L0,L1,side
    fw=sum(shift(R,d[0]*k,d[1]*k) for k in range(3,31,3))/10;bw=sum(shift(R,-d[0]*k,-d[1]*k) for k in range(3,16,3))/5;S=blur(fw,.7)-.6*blur(np.maximum(bw,0),.7)
    far=blur(sum(shift(np.maximum(R,0),d[0]*k,d[1]*k) for k in range(44,101,4))/15,1.5)   # shadow still there 20..45 m away: a tall tree
    tex=blur(np.abs(lum-blur(lum,2.2)),3.5)/(blur(lum,3.)+30);E=2*c[1]-c[0]-c[2];lb=blur(lum,8.);En=blur(E,.9)*62/(lb*.6+38)
    best=np.full(lum.shape,-9.,np.float32);arg=np.zeros(lum.shape,np.uint8)
    for i,sg in enumerate(SIG):
        g=(blur(En,sg)-blur(En,sg*1.6))*(1+.10*i);m=g>best;best=np.where(m,g,best);arg=np.where(m,i,arg).astype(np.uint8)
    rust=blur((c[0]-c[1])/(c[0]+c[1]+c[2]+20),3.)
    D=dict(S=S,far=far,tex=tex,lum=blur(lum,1.5),E=blur(E,2.),ev=best,sc=arg,rust=rust);D={k:v if v.dtype==np.uint8 else v.astype(np.float16) for k,v in D.items()};os.makedirs(P+'out',exist_ok=True);np.savez(f,**D);print('maps',round(time.time()-T0,1),'s');return D
D=maps();HH,WW=D['S'].shape
def at(a,x,y):
    i,j=px(x,y);i=np.floor(i).astype(int);j=np.floor(j).astype(int);ok=(i>=0)&(i<WW)&(j>=0)&(j<HH);return np.where(ok,D[a][np.clip(j,0,HH-1),np.clip(i,0,WW-1)].astype(np.float32),0.)
# ================================================================== surfaces
C=json.load(open(P+'data/campus.json'));BD=Polygon(C['boundary']).buffer(0);W=C['ways']
def poly(p):return Polygon(p).buffer(0) if len(p)>3 else Polygon()
bld=unary_union([poly(o) for b in C['buildings'] for o in b['outer']]).difference(unary_union([poly(o) for b in C['buildings'] for o in b['inner']]))
OWNROAD={'清华路':9.4,'新民路':8.,'学堂路':8.,'至善路':7.6,'明德路':8.,'紫荆路':8.,'日新路':8.,'光华路':8.,'近春路':6.6,'熙春路':6.}
road,walk,water,sport,plaza=[],[],[],[],[]
for w in W:
    t,p=w['tags'],w['pts'];cl=p[0]==p[-1] and len(p)>3;h=t.get('highway')
    if h:
        if h=='pedestrian' and cl or h in('footway','service') and cl and t.get('area')=='yes':plaza.append(poly(p));continue
        l=LineString(p)
        if h in('residential','unclassified','construction'):road.append(l.buffer(OWNROAD.get(t.get('name'),6.4)/2,cap_style='flat'))
        elif h=='service':road.append(l.buffer(2.5 if t.get('service')!='parking_aisle' else 2.9,cap_style='flat'))
        elif h=='platform':continue
        else:walk.append(l.buffer(1.8 if h=='cycleway' else 1.6 if h=='pedestrian' else 1.1,cap_style='flat'))
    elif t.get('natural')=='water':
        if w['id']!=1260420:water.append(poly(p))
    elif t.get('leisure') in('pitch','swimming_pool','track','stadium') and w['id'] not in(80813781,):
        sport.append(poly(p) if cl else LineString(p).buffer(4))
    elif w['id']==80813781:sport.append(poly(p))
lot=[poly(w['pts']) for w in W if w['id']==1260420];POND=max(lot,key=lambda g:g.area);ISLE=min(lot,key=lambda g:g.area);POND=POND.difference(ISLE);water.append(POND)
sport+=[box(385,603,480,788),box(505,624,585,696),box(500,712,633,799),box(600,130,728,320),box(512,484,703,592)]   # last one: the building pit north of 北体育馆
road=unary_union(road);walk=unary_union(walk);water=unary_union(water);sport=unary_union(sport);plaza=unary_union(plaza)
LAWN=Polygon([(-22.8,-57.5),(25.5,-55),(31,-100),(37.5,-150),(41.5,-179.8),(38,-182.5),(18.7,-185.5),(-3.2,-186),(-11.5,-184.3),(-18,-129)])
OPEN=unary_union([LAWN,Polygon([(-37,-36),(28,-33),(29,-55),(-22.8,-57.5),(-37,-58)]),box(-6,-40,11,-16),Polygon([(-16,-303),(18,-303),(18,-316),(-16,-316)]),Polygon([(-9,-306),(8,-306),(4.5,-245),(5,-186),(-7,-186),(-5,-245)]),  # hall, lawn, gate, avenue
  Polygon([(41,-176),(62,-174),(60,-164),(48,-157),(45,-124),(40,-124)]),                                                                       # 清华学堂 door
  box(655,-318,735,-236),Polygon([(677,-318),(707,-318),(708,-372),(676,-372)]),Polygon([(683,-424),(708,-424),(716,-675),(690,-675)]),box(679,-700,722,-672),   # 主楼 square and axis
  Polygon([(322,-300),(405,-300),(395,-255),(385,-222),(350,-215),(322,-225)]),                                                                    # 新清华学堂 square
  Polygon([(622,-298),(677,-300),(677,-356),(667,-355),(650,-343),(636,-324)]),Polygon([(703,-300),(757,-298),(750,-318),(730,-331),(708,-352)]),box(-141,-172,-117,-150),box(-22,60,4,122),box(655,-22,712,26),box(-425,60,-404,158),box(700,-840,722,-715),Point(332,689).buffer(17.5),Polygon([(308.5,-300),(322,-300),(322,-225),(322,-183),(306.8,-183)])])                                      # 工字厅 gate, old library, 综体, 理科楼, main gate
shapely.prepare(OPEN)
HARD=unary_union([bld.buffer(1.5),road.buffer(.55),walk.buffer(.3),water.buffer(.5),sport.buffer(.6)]);SOLID=unary_union([bld.buffer(1.5),road.buffer(.35),water.buffer(.3),sport.buffer(.4)])
SH=unary_union([bld.buffer(.75),road.buffer(.3),walk.buffer(.2),water.buffer(.2),sport.buffer(.5),plaza,OPEN])
for g in(HARD,SOLID,SH,plaza,water,bld):shapely.prepare(g)
_ho=HARD.union(plaza).union(OPEN);shapely.prepare(_ho)
BR=np.load(P+'out/lay_trees_built.npz');BH=BR['h'];BX,BY,BC=float(BR['x0']),float(BR['y0']),float(BR['c'])   # what the building modules really put there (lay_trees_built.py)
def grow(m,n):
    for _ in range(n):m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
BT,BS=grow(BH>.35,3),grow(BH>.12,1)                         # no trunk / no shrub here
def _rs(R,x,y):
    i=np.clip(((np.asarray(x)-BX)/BC).astype(int),0,BH.shape[1]-1);j=np.clip(((np.asarray(y)-BY)/BC).astype(int),0,BH.shape[0]-1);return R[j,i]
def wall(x,y,r=9.,hmin=3.):
    """distance to the nearest built cell higher than hmin, up to r"""
    n=int(r/BC)+1;i,j=int((x-BX)/BC),int((y-BY)/BC)
    if i<n or j<n or i>=BH.shape[1]-n or j>=BH.shape[0]-n:return 99.
    q=BH[j-n:j+n+1,i-n:i+n+1]>hmin
    if not q.any():return 99.
    a,b=np.nonzero(q);return float(np.hypot(a-n,b-n).min()*BC)
free=lambda x,y:~shapely.contains_xy(_ho,x,y)&~_rs(BT,x,y)
DOORS=np.concatenate([np.load(f)['doors'] for f in sorted(glob.glob(P+'out/layout_props_cache/scan_*.npz'))]+[np.zeros((0,5),np.float32)])   # x,y,z,normal of every door face
def atdoor(x,y,half,deep):
    """inside the strip in front of a door: nobody plants there"""
    d=np.array([x,y])-DOORS[:,:2];k=np.abs(d).sum(1)<deep*1.5;d=d[k];n=DOORS[k,3:5];n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6);a=(d*n).sum(1);b=np.abs(d[:,0]*n[:,1]-d[:,1]*n[:,0]);return bool(((np.abs(a)<deep)&(b<half)).any())
_mp=P+'out/layout_props_cache/maps.npz';SURF=np.load(_mp)['surf'] if os.path.exists(_mp) else None     # surfaces of data/ground2.json as painted by lay_props.py: 1 paving 2 asphalt 3 court 4 green 5 pit 6 water; 4 cells per metre, x -840.., y ..1100
def surf(x,y,r=0.):
    x,y=np.asarray(x),np.asarray(y);v=0
    for a,b in((0,0),(r,0),(-r,0),(0,r),(0,-r)):
        i,j=((x+a+840)*4).astype(int),((1100-y-b)*4).astype(int);ok=(i>=0)&(i<SURF.shape[1])&(j>=0)&(j<SURF.shape[0]);q=np.where(ok,SURF[np.clip(j,0,SURF.shape[0]-1),np.clip(i,0,SURF.shape[1]-1)],0);v=np.maximum(v,np.where(np.isin(q,(2,3,6)),q,0))
    return v
NOAUTO=unary_union([box(-146,-63,-105,-42),box(-456,-252,-438,-212),Polygon([(-452,-252),(-414,-252),(-414,-236),(-430,-236),(-436,-210),(-452,-210)]),box(-21,-42,26,-8),Point(31.2,-6.8).buffer(6.5),box(-10,-304,9,-270),Polygon([(-7,-272),(7,-272),(10.5,-186),(-9.5,-186)]),box(925,-350,1050,-262),box(-460,158,-380,215),box(-52,41,22,57)])   # car park north of the canal; hall front and gate stay as in the photos; building site; sunken court of 理科楼
shapely.prepare(NOAUTO);auto=lambda x,y:free(x,y)&~shapely.contains_xy(NOAUTO,x,y)
# ================================================================== placing
DIM=dict(cedar=[(12.4,14.1),(10.,16.2),(10.6,10.4)],juniper=[(4.9,13.5),(3.9,8.9),(6.,15.7)],metasequoia=[(5.9,17.3),(4.9,12.7)],arborvitae=[(3.2,9.8),(6.,13.5)],lacebark=[(7.8,11.7),(4.7,8.5)],redpine=[(9.1,10.9),(8.1,9.4),(9.9,13.1)],bamboo=[(4.5,5.2),(4.2,4.6)],
  hedge_juniper=[(2.2,1.1),(2.1,.8)],ginkgo=[(8.7,14.),(6.7,10.9),(11.9,16.5)],maple=[(9.9,9.4),(11.7,10.4)],horsechestnut=[(10.5,12.5),(6.5,8.3)],magnolia=[(5.9,7.5),(5.1,5.6)],crabapple=[(3.3,5.),(5.3,4.6)],peach=[(5.8,5.7),(4.6,3.7)],poplar=[(12.9,26.2),(11.8,24.6),(15.,27.8)],
  poplar_ca=[(10.3,27.5),(10.,24.9),(10.4,29.2),(9.8,25.8)],plane=[(13.7,18.6),(9.1,17.2),(14.1,20.6)],paulownia=[(12.5,13.7),(8.2,10.8)],elm=[(14.8,17.1),(10.4,13.6)],sophora=[(11.9,11.2),(12.,13.),(11.7,9.9),(9.2,9.4)],eucommia=[(11.6,12.4),(9.,11.7)],robinia=[(12.1,15.4),(11.7,13.4)],
  ash=[(8.6,11.7),(7.5,10.2)],goldenrain=[(9.5,9.4),(8.4,8.8)],oak=[(6.5,9.2),(6.1,7.9)],willow=[(12.,10.2),(9.2,9.)],willow_hk=[(11.8,13.7),(9.4,11.6)],lilac=[(3.9,3.5),(3.1,2.8)],redbud=[(3.4,3.4),(3.1,2.7)],forsythia=[(3.9,2.9),(3.4,1.4)],rose=[(1.8,1.2),(1.6,1.)],hedge_box=[(2.2,.9),(2.2,.8)],
  shrub_ball=[(1.1,1.),(.9,.8)],lotus=[(2.7,1.4),(2.8,1.4),(2.2,.1),(2.2,.1)],reed=[(2.3,2.),(2.5,1.9)],wisteria=[(11.7,4.3),(11.7,4.3)])   # crown width, height of the variants at s=1 (measured)
SMALL={'hedge_box','hedge_juniper','shrub_ball','lilac','redbud','forsythia','rose','lotus','reed','wisteria','bamboo'};LOWT={'peach','crabapple','magnolia'};EVER={'cedar','juniper','arborvitae','lacebark','redpine'}
T=[];GR=collections.defaultdict(list)
def crown(q):return DIM[q['k']][q['v']][0]*q['s']
def near(x,y,r):
    c=int(math.ceil(r/6));a,b=int(x//6),int(y//6);return [q for i in range(a-c,a+c+1) for j in range(b-c,b+c+1) for q in GR[i,j] if (q['x']-x)**2+(q['y']-y)**2<r*r]
def put(k,x,y,h=None,cr=None,v=None,s=None,r=None,src='',asset=None,keep=False):
    dm=DIM[k]
    if v is None:
        if h or cr:u=[abs(math.log((h or cr)/d[1 if h else 0]))+rnd.random()*.22 for d in dm];v=u.index(min(u))
        else:v=rnd.randrange(len(dm))
    if s is None:s=h/dm[v][1] if h else cr/dm[v][0] if cr else rnd.uniform(.9,1.08)
    s=min(max(s,.45),1.45)
    if k not in SMALL:
        d=wall(x,y,9.,max(3.,.42*dm[v][1]*s) if k not in EVER else 2.4);rr=dm[v][0]*s/2      # roofs lower than the crown may be overhung
        if rr>d+1. and k not in('poplar','poplar_ca') and not keep:s*=max((d+1.)/rr,.55)
    q=dict(k=k,x=round(float(x),2),y=round(float(y),2),s=round(float(s),3),r=round(rnd.uniform(0,360) if r is None else r%360,1),v=v)
    if asset:q['a']=asset
    q['_']=src;T.append(q);GR[int(x//6),int(y//6)].append(q);return q
def fit(x,y,geo=None,reach=2.6):
    """nearest free place around (x,y)"""
    g=HARD if geo is None else geo
    if not shapely.contains_xy(g,x,y) and not _rs(BT,x,y):return x,y
    for r in np.arange(.4,reach+.01,.4):
        for a in rng.permutation(12)*math.pi/6:
            u,w=x+r*math.cos(a),y+r*math.sin(a)
            if not shapely.contains_xy(g,u,w) and not _rs(BT,u,w):return u,w
    return None
LOST=[]
def one(k,x,y,geo=None,reach=3.,**a):
    p=fit(x,y,geo,reach)
    if p is None:LOST.append((k,round(x),round(y)));return
    return put(k,*p,src=a.pop('src','single'),**a)
def snap(x,y,r=1.3):
    """foot of the trunk shadow next to (x,y)"""
    g=np.arange(-r,r+.01,.4);u,w=np.meshgrid(x+g,y+g);v=at('S',u,w)-.03*np.hypot(u-x,w-y);i=np.argmax(v);return (float(u.flat[i]),float(w.flat[i])) if at('S',u.flat[i],w.flat[i])>.07 else (x,y)
def road_line(name,lo=None,hi=None,ax=1):
    pts=[]
    for w in W:
        if w['tags'].get('name')==name and w['tags'].get('highway') in('residential','construction'):
            l=LineString(w['pts']);pts+=[l.interpolate(d).coords[0] for d in np.arange(0,l.length+.5,2.)]
    q=np.array(sorted(set(pts),key=lambda p:p[ax]));q=q[(q[:,ax]>=lo)&(q[:,ax]<=hi)];k=np.ones(5)/5
    if len(q)>12:m=np.stack([np.convolve(np.pad(q[:,i],2,'edge'),k,'valid') for i in(0,1)],1);q=m
    return LineString(q)
def offs(line,o):
    """parallel line; + = north of an E-W line, east of a N-S line"""
    a,b=np.array(line.coords[0]),np.array(line.coords[-1]);d=b-a
    if abs(d[0])>abs(d[1]):left=d[0]>0
    else:left=d[1]<0
    return line.offset_curve(o if left else -o)
def row(line,k,step,h,jit=.35,sn=1.2,skip=.0,geo=None,mind=None,reach=1.6,src='row',ever=False,**a):
    """k: kind or list of kinds; h: (low, high)"""
    L=line if hasattr(line,'interpolate') else LineString(line);n=0;d=rnd.uniform(0,step*.6)
    if L.geom_type!='LineString':L=max(L.geoms,key=lambda g:g.length)
    while d<L.length:
        p=L.interpolate(d);x,y=p.x+rng.normal(0,jit*.5),p.y+rng.normal(0,jit*.5)
        if sn:x,y=snap(x,y,sn)
        kk=k if isinstance(k,str) else rnd.choice(k);p=fit(x,y,geo,reach) if rnd.random()>=skip else None
        if p and not near(*p,mind or step*.62):put(kk,*p,h=rnd.uniform(*h),src=src,**a);n+=1
        d+=step*rnd.uniform(1-jit*.35,1+jit*.35)
    return n
# ================================================================== 2 known rows and single trees (research/trees.md, photos, satellite)
NOPAVE=SOLID   # trees that stand in paving: only houses, carriageways, water and courts are forbidden
# --- 大礼堂 and the lawn
one('cedar',-12.4,-28.4,geo=bld,h=16.,v=0,src='hall',keep=True);one('cedar',17.4,-27.,geo=bld,h=19.5,v=0,src='hall',keep=True)
for x,y,h in((-26,-17,18),(-35,-25,17),(31.5,-7,19),(25.5,8,15.5)):one('plane',x,y,geo=NOPAVE,h=h,src='hall')
one('plane',33,-57,geo=NOPAVE,h=23,v=2,src='hall',keep=True)
def lawnrow(a,b,n0):
    y=a[1];k=0
    while y>b[1]:
        t=(y-a[1])/(b[1]-a[1]);x=a[0]+(b[0]-a[0])*t;u,w=snap(x+rnd.uniform(-.35,.35),y,1.1)
        young=rnd.random()<.12;put('sophora',u,w,h=rnd.uniform(5.2,6.4) if young else rnd.uniform(9.2,12.8),src='lawn');k+=1;y-=rnd.uniform(6.,9.)
    return k
print('lawn rows W,E',lawnrow((-23.6,-61),(-16.2,-181),0),lawnrow((33.2,-70),(38.4,-134),0))
for x,y,h in((39,-142.6,14),(39.5,-152,10),(40,-161,8),(41,-167,13)):put('sophora',x,y,h=h,src='lawn')     # loose trees before 清华学堂, its front stays visible (xt02, xt03)
for y in(-72,-84,-101,-116,-128):one('sophora',-29.6+(-y-72)*.05,y,geo=NOPAVE,h=rnd.uniform(3.2,4.6),src='science')          # small drooping trees at 科学馆 (龙爪槐)
for q in T[-5:]:q['a']='sophora_pendula';q['v']=rnd.randrange(2);q['s']=round(rnd.uniform(.85,1.05),3)
for x,y,h in((20,-191.5,12.5),(26.5,-195.5,11.5),(33,-190,12),(38.5,-194,10.5),(13.5,-199,12),(44,-186,12.5)):one('sophora',*snap(x,y,1.5),geo=NOPAVE,h=h,src='lawn south')
put('sophora',-9.8,-185.2,h=12.5,v=1,src='lawn south')
for i,y in enumerate(range(-208,-284,-9)):                                                                                       # avenue to 二校门: old dark trees in planters
    for sd in(-1,1):
        if sd<0 and y<-275:continue
        cx=(y+304)*.0092;g=6.+(y+262)*.05;one(('sophora','sophora','elm')[(i+sd)%3],cx+sd*(rnd.uniform(g,g+1.) if y>-262 else rnd.uniform(9.4,10.4)),y+rnd.uniform(-1.5,1.5),geo=NOPAVE,h=rnd.uniform(11.5,14.5),src='avenue')
one('juniper',-10.,-287,geo=NOPAVE,h=16,v=2,src='gate');one('juniper',8.6,-288,geo=NOPAVE,h=16.5,v=2,src='gate')
for x,y,k,h in((8.8,-298.6,'juniper',14.5),(8.9,-293.6,'juniper',15),(12.6,-284.2,'cedar',14.5),(18,-277.6,'juniper',13),(11.4,-279.4,'juniper',13.5),(5.9,-275.6,'cedar',13),(-20.6,-286,'cedar',14),(-26.5,-283.4,'juniper',12.5),(-32.5,-283,'juniper',12.5)):one(k,x,y,geo=NOPAVE,h=h,src='gate')   # crowns on the satellite; they hide the admission houses (gate00, gate01)
one('redpine',-24,-299,h=9.5,src='gate');one('cedar',20,-277.5,geo=NOPAVE,h=12.5,v=1,src='gate')
for x,y,k,h in((-24,-190,'cedar',15),(-15,-193.5,'cedar',14),(-33,-196,'cedar',14.5),(-19,-201,'juniper',15),(-28,-203,'juniper',14.5),(-13,-206,'cedar',15.5),(-38,-207,'juniper',14),(-34,-212.5,'lacebark',11.5),(-23,-211,'cedar',13.5)):one(k,x,y,h=h,src='SW block')
# --- banks north of the hall, juniper rows and plantation
row([(-60,31),(-20,33.5),(40,35)],'willow',7.5,(9,11.5),src='canal S')
row([(-118,57.2),(45,61)],'juniper',4.4,(7,10),jit=.15,sn=0,ever=True,src='canal N');row([(-116,53.2),(-48,55.2)],'juniper',4.4,(7,9.5),jit=.15,sn=0,src='canal N')
for x,y in((-40,78),(5,80),(20,80)):one('cedar',x,y,h=14,src='parking')
for w in W:
    if w['tags'].get('natural')=='tree_row' and -220<w['pts'][0][0]<-40 and w['pts'][0][1]<240:row(w['pts'],'juniper' if w['pts'][-1][1]<70 and abs(w['pts'][0][1]-w['pts'][-1][1])<20 else 'poplar',4.4 if w['pts'][-1][1]<70 and abs(w['pts'][0][1]-w['pts'][-1][1])<20 else 6.5,(7,10) if abs(w['pts'][0][1]-w['pts'][-1][1])<20 else (18,24),src='osm row')
row([(45,18.3),(80,20)],'juniper',6.5,(7,9),jit=.2,sn=0,geo=NOPAVE,src='新水 N')
# --- 清华路
QH=lambda a,b:road_line('清华路',a,b,0)
row(offs(QH(-32,172),-6.4),'ginkgo',5.5,(10,13),src='清华路 二校门 S',asset='ginkgo_wash');row(offs(QH(20,172),7.3),'ginkgo',5.6,(10,13),src='清华路 二校门 N',asset='ginkgo_wash')
row(offs(QH(176,540),6.7),'plane',5.2,(17.5,20.5),jit=.25,sn=.9,src='清华路 东 N');row(offs(QH(176,540),-6.9),'plane',5.2,(17.5,20.5),jit=.25,sn=.9,src='清华路 东 S');row(offs(QH(195,300),-13.),'plane',6.5,(16,19),src='清华路 东 S2')
row([(8,-342),(60,-341),(165,-335)],['juniper','juniper','juniper','arborvitae'],3.4,(8,12.5),sn=0,src='南岸');row([(12,-346.5),(60,-345),(165,-339.5)],['juniper','juniper','redpine'],4.2,(8,12),sn=0,src='南岸')
row(offs(QH(-568,-214),-6.2),'ginkgo',5.5,(10,13.5),src='清华路 西 S')      # ginkgos on the S side only: on the N side a low stone wall and the pine slope (web_qinghualu_ginkgo_pine_slope)
for o in(11.5,15.5,19.5):row(offs(QH(-560,-222),o),['redpine','redpine','redpine','juniper'],5.4,(7.5,10.5),jit=.8,sn=0,skip=.12,src='清华路 西 坡')
row(offs(QH(-770,-575),6.),'sophora',7,(9,12),src='西门');row(offs(QH(-770,-575),-6.),'sophora',7,(9,12),src='西门');one('redpine',-690,-418,h=11,src='西门');one('ginkgo',-676,-417,h=16,src='西门')
row(offs(QH(572,618),7.5),'plane',6,(14,18),src='清华路 主楼');row(offs(QH(772,800),7.5),'plane',6,(14,18),src='清华路 主楼');row(offs(QH(772,925),-7.5),'plane',6,(14,18),src='清华路 主楼')
# --- 学堂路, 新民路
XT=lambda a,b:road_line('学堂路',a,b)
for o in(-5.6,5.6):row(offs(XT(-290,420),o),'poplar_ca',4.6,(24.5,28),jit=.25,sn=.7,src='学堂路 1',reach=2.,mind=2.7);row(offs(XT(-290,420),o*1.52),'poplar_ca',4.8,(23.5,27.5),jit=.3,sn=.6,src='学堂路 2',reach=1.2,mind=2.7,skip=.04)
for o in(-5.7,5.7):row(offs(XT(424,545),o),'poplar_ca',5.,(22,26),src='学堂路 N');row(offs(XT(552,692),o),'eucommia',5.5,(10,12),jit=.25,src='学堂路 杜仲')
for o in(-5.9,5.9):row(offs(XT(-1008,-312),o),'poplar',6.2,(20,26),src='学堂路 S')
XM=lambda a,b:road_line('新民路',a,b)
for o,st in((5.9,8.5),(-6.,8.6),(-12.6,9.2),(-19.,9.6)):row(offs(XM(-290,-8),o),'poplar',st,(24,28),jit=.7,sn=1.6,src='新民路 S',reach=2.2)
for o in(-6.4,6.4):row(offs(XM(-4,372),o),'poplar',7.2,(22,26.5),jit=.4,src='新民路 M',reach=2.2)
row(offs(XM(378,592),5.8),'plane',5.5,(13,16),jit=.25,src='新民路 苏 E',reach=2.2);row(offs(XM(378,592),-5.8),'sophora',5.8,(9,11),jit=.25,src='新民路 苏 W',reach=2.2)
for o in(-6.2,6.2):row(offs(XM(594,798),o),'plane',5.5,(15,18),jit=.25,src='新民路 坡道',reach=2.2)
# --- 至善路, 近春路 (橡树大道), 熙春路, 紫荆路, 明德路, 日新路, 光华路
ZS=lambda a,b:road_line('至善路',a,b,0)
for o in(-5.6,5.6):
    row(offs(ZS(-505,-318),o),'ash',6,(9.5,12),src='至善路 W');row(offs(ZS(-316,-226),o),'plane',6,(14,18),src='至善路 善斋');row(offs(ZS(-222,170),o),'sophora',6.5,(9.5,12.5),src='至善路 M');row(offs(ZS(190,510),o*1.05),'poplar',7.6,(20,26),src='至善路 E');row(offs(ZS(545,1030),o*1.05),'ash' if o>0 else 'goldenrain',6,(9,12),src='至善路 FE')
for x,y in((44,288),(56,291),(68,289),(82,292),(97,290),(113,292),(128,291),(145,293)):one('poplar',*snap(x,y,3),h=rnd.uniform(22,26),src='3-4号楼')
JC=road_line('近春路',20,230)
for o in(-5.,5.):row(offs(JC,o),'oak',6,(7.5,10),jit=.12,sn=0,geo=NOPAVE,reach=3,mind=3.4,src='橡树大道')
for o in(-4.9,4.9):row(offs(road_line('近春路',-430,-50),o),'sophora',6.5,(9,12),src='近春路 S')
XC=road_line('熙春路',-410,-6)
row(offs(XC,-4.4),['juniper','juniper','juniper','arborvitae'],3.9,(8,12.5),sn=0,src='熙春路 W');row(offs(XC,4.6),['juniper','juniper','redpine','arborvitae'],4.6,(8,12),sn=0,skip=.25,src='熙春路 E')
row([(-235,-198),(-236.5,-282)],'poplar',7.5,(20,25),src='熙春路')
for o in(-4.8,4.8):row(offs(road_line('熙春路',30,395),o),'poplar',6.6,(18,24),src='熙春路 N');row(offs(road_line('熙春路',-905,-440),o),'sophora',6.8,(9,12.5),src='熙春路 S')
ZJ=lambda a,b:road_line('紫荆路',a,b,0)
for o,st in((-6.5,4),(-10,4.4),(-14,4.6)):row(offs(ZJ(258,372),o),['juniper','juniper','juniper','arborvitae'],st,(9.5,12.5),sn=0,src='紫荆路 S')
row(offs(ZJ(70,250),5.8),'sophora',6,(9,12),src='紫荆路');row(offs(ZJ(70,250),-5.8),'sophora',6,(9,12),src='紫荆路');row(offs(ZJ(375,500),-6.5),'poplar',7,(19,24),src='紫荆路');row(offs(ZJ(375,500),6.2),'juniper',4.2,(6,8.5),sn=0,src='紫荆路 N');row(offs(ZJ(258,372),6.5),'goldenrain',6.5,(9,11),skip=.3,src='紫荆路 N')
for o in(-6,6):row(offs(ZJ(505,940),o),'sophora',6,(9,12),src='紫荆路 E')
MD=lambda a,b:road_line('明德路',a,b)
for o in(-6.6,6.):row(offs(MD(-262,20),o),'sophora',6.2,(9,12.5),src='明德路 S');row(offs(MD(124,604),o),'poplar' if o<0 else 'ash',6.6,(19,24) if o<0 else (10,12),src='明德路 N')
for o in(-6,6):row(offs(road_line('明德路',612,940),o),'goldenrain',6,(9,10.5),src='明德路 紫荆')
for _ in range(400):                                                                                                       # 油松 grove east of the tennis courts, the cycle path bends round it
    x,y=rng.uniform(819,838),rng.uniform(22,122)
    if free(x,y) and not near(x,y,4.4):put('redpine',x,y,h=rnd.uniform(7.5,10.5),src='明德路 松林')
RX=lambda a,b:road_line('日新路',a,b,0)
for a,b,k,h in((352,520,'ash',(10,13)),(520,672,'sophora',(9.5,12.5)),(735,936,'ash',(10,13))):
    for o in(-6.,6.):row(offs(RX(a,b),o),k,6.2,h,src='日新路')
GH=lambda a,b:road_line('光华路',a,b)
for o in(-10.5,-18):row(offs(GH(-352,-264),o),['cedar','cedar','lacebark'],9 if o<-11 else 8.6,(10.5,14),sn=0,src='光华路 W')
row(offs(GH(-654,-355),-6),'plane',6,(13,16),src='光华路 S');row(offs(GH(-654,-264),6),'plane',6,(13,16),src='光华路 S')
# --- OSM tree rows elsewhere (主楼 south rows = ginkgo, 紫荆 north = plane ...)
for w in W:
    if w['tags'].get('natural')!='tree_row':continue
    a,b=w['pts'][0],w['pts'][-1]
    if -220<a[0]<-40 and a[1]<240:continue
    if 680<a[0]<735 and a[1]<-700:row(w['pts'],'ginkgo',5.5,(12,14),jit=.2,geo=NOPAVE,src='主楼轴 南')
    else:row(w['pts'],'plane' if a[1]>600 else 'sophora' if a[1]>0 else 'ginkgo' if a[1]<-500 else 'ash',6,(11,15) if a[1]>600 else (9.5,12.5),src='osm row')
# --- 主楼 axis: 银杏 double rows, the axis drifts east going south
ax0=lambda y:684.2+(-430-y)*.0305;ax1=lambda y:708.9+(-430-y)*.0345
for d in(-3.4,-8.9):row([(ax0(y)+d,y) for y in range(-425,-700,-25)],'ginkgo',5.5,(12.5,15.5),jit=.18,reach=1.8,src='主楼轴 W')
for d in(3.2,8.9):row([(ax1(y)+d,y) for y in range(-425,-700,-25)],'ginkgo',5.5,(12.5,15.5),jit=.18,reach=1.8,src='主楼轴 E')
for x,y,h in((688,-374,10.6),(700.5,-375,10.8)):one('redpine',x,y,geo=NOPAVE,h=h,v=2,s=1.18*h/10.7,src='常青松',keep=True)     # two very broad pines, then six or eight smaller ones on mown grass
for x,y in((683.5,-385),(694.5,-387),(704,-389),(686,-397),(699,-399),(690.5,-407),(703,-408.5)):one('redpine',x,y,geo=NOPAVE,h=rnd.uniform(8,10),src='常青松')
for x,y in((695,-395.5),(684.5,-409),(697.5,-411)):one('juniper',x,y,geo=NOPAVE,h=rnd.uniform(5.5,7.5),v=0,src='常青松')
for x,y,h in((655.5,-261.5,13.6),(724.5,-260.5,13.8)):one('cedar',x,y,geo=NOPAVE,h=h,v=2,src='主楼台阶',keep=True)
for x,y,h in((649.5,-256.5,12),(730.5,-255.5,12.2)):one('cedar',x,y,geo=NOPAVE,h=h,v=2,src='主楼台阶',keep=True)
for x,y,h in((757,-262,22.5),(757,-252,23),(756,-241,21.5),(749,-238,20.5),(750,-228,21),(624,-233,21),(626,-242.5,22.5),(624,-252,23),(626,-261.5,22)):one('poplar',x,y,geo=NOPAVE,h=h,src='主楼侧')   # they frame the tower in every photo
for x,y in((672,-29),(677,-31),(682,-29.5),(674.5,-33.5),(680,-34)):one('ginkgo',x,y,geo=NOPAVE,h=rnd.uniform(9,10.3),v=1,src='综体')
for x,y in((670.8,-27),(683.2,-27),(670.8,-36),(683.2,-36)):one('shrub_ball',x,y,geo=NOPAVE,s=1.2,src='综体')
# --- 三教 六教 green, 工字厅, 水木清华, 水杉林, 绿园, 1-2公寓 ...
for x,y,h in((411,-70,14.5),(422,-70,14.5),(406,-74,13),(417,-75,13.5),(427,-74.5,13)):one('juniper',x,y,h=h,v=0,src='三教六教')
one('ginkgo',414,-137,h=15,v=2,src='三教六教');one('ginkgo',425,-136,h=15.5,v=2,src='三教六教');q=one('sophora',416,-118,h=17.9,v=1,src='382年国槐')
if q:q['a']='sophora_old';q['v']=0;q['s']=1.
for x,y in((-139.5,-163),(-117,-163)):one('ginkgo',x,y,geo=NOPAVE,h=16.5,v=2,src='工字厅')
for x,y,k,h in((-105,-181,'ginkgo',14),(-98,-183,'ginkgo',13.5),(-151,-180,'ginkgo',14),(-158,-183,'ginkgo',14.5),(-165,-181,'ginkgo',13.5),(-137,-174,'plane',19),(-172,-213,'maple',10.5),(-140,-222,'maple',10),(-118,-214,'maple',10)):one(k,x,y,h=h,src='工字厅')
for x,y in((-131,-96),(-113,-96)):one('magnolia',x,y,geo=NOPAVE,h=6.5,src='工字厅')
one('willow',-144.6,-53.6,geo=bld,h=13.4,v=1,r=200,src='水木清华',keep=True);one('willow',-103.5,-55.5,geo=bld,h=10.8,v=0,src='水木清华',keep=True);one('willow',-93.5,-55.,geo=bld,h=11.4,v=1,src='水木清华',keep=True)   # the pair beside the platform, one more to the east (two photos, 2021)
for x,y,k,h in((-146,-71,'sophora',13.5),(-156,-72,'sophora',12.5),(-167,-72,'elm',14),(-126,-72,'sophora',12.5),(-94,-73,'sophora',12.5)):one(k,x,y,geo=bld,h=h,reach=7,src='水木清华')      # crowns above the roofs in both photos
one('juniper',-171,-55.6,geo=NOPAVE,h=12,v=2,reach=4,src='水木清华');one('metasequoia',-111.5,-73.,geo=bld,h=15.5,v=1,src='水木清华',reach=6);one('juniper',-101.5,-74,geo=bld,h=11.5,v=2,src='水木清华',reach=5)   # dark cone and pine tops behind the roof
row([(-60.5,-55),(-55.6,-200)],'juniper',4.7,(6.2,7.6),jit=.12,sn=0,geo=NOPAVE,src='工字厅东路');row([(-69.6,-153),(-67.4,-200)],'juniper',4.7,(6.2,7.4),jit=.12,sn=0,geo=NOPAVE,src='工字厅东路')   # round junipers in two lines (satellite)
for i in range(90):
    x,y=-616+rng.normal(0,13),-460+rng.normal(0,8)
    if free(x,y) and not near(x,y,4.6):put('metasequoia',x,y,h=rnd.uniform(14.5,18),src='水杉林')
for x,y in((45,99),(49,95)):one('metasequoia',x,y,geo=NOPAVE,h=20.5,v=0,reach=4,src='老馆')
LY=poly(next(w for w in W if w['id']==33431808)['pts'])
for x,y in((-545,-255),(-520,-290),(-552,-318),(-515,-345),(-540,-380),(-505,-398)):one('elm',*snap(x,y,3),h=rnd.uniform(15.5,18),v=0,src='绿园')
for i in range(8):one('paulownia',-350+i*11,-590,h=rnd.uniform(9.5,12),src='1-2公寓')
for x,y,k,h in((2,-22,'x',0),(450,133,'plane',17),(-385,-222,'poplar',26),(-350,-196,'poplar',25),(178,241,'ginkgo',12),(183,236,'ginkgo',11.5),(173,246,'ginkgo',12),(-86,-207,'juniper',14.5)):
    if k!='x':one(k,x,y,h=h,src='single')
for x,y,k,h in((118,221,'elm',10),(133,232,'elm',9.5),(104,238,'elm',9.8),(92,212,'elm',10.5),(168,186,'juniper',12),(110,196,'peach',4.5),(124,206,'peach',4),(98,228,'peach',4.6),(141,214,'peach',4.4)):one(k,x,y,h=h,src='情人坡')
# --- OSM single trees
for p in C['points']:
    t=p['tags']
    if t.get('natural')!='tree':continue
    x,y=p['p'];g=(t.get('genus') or t.get('species') or '')
    if near(x,y,3.2):continue
    k='willow' if 'Salix' in g else 'lilac' if 'Syringa' in g else 'redbud' if 'Cercis' in g else 'wisteria' if 'Wisteria' in g else None
    if k=='wisteria':continue
    if k is None:k='juniper' if t.get('leaf_type')=='needleleaved' else 'plane' if at('rust',x,y)>.045 else 'sophora' if y<300 else 'ash'
    one(k,x,y,geo=NOPAVE,h=None if k in SMALL else rnd.uniform(9.5,12.5),src='osm tree')
# --- willows on the shores: 荷塘, 水木清华, every bank of the river
def shore(g,off,step,kinds,h,skip,src,sel=None):
    n=0
    for ring in [r for q in (g.geoms if hasattr(g,'geoms') else [g]) for r in [q.exterior,*q.interiors]]:
        d=rnd.uniform(0,step)
        while d<ring.length:
            p=ring.interpolate(d);b=ring.interpolate(d+.8);dx,dy=b.x-p.x,b.y-p.y;l=math.hypot(dx,dy) or 1;d+=step*rnd.uniform(.75,1.3)
            for sg in(1,-1):
                o=rnd.uniform(*off);x,y=p.x-dy/l*o*sg,p.y+dx/l*o*sg
                if shapely.contains_xy(water,x,y):continue
                if (sel is None or sel(x,y)) and BD.contains(Point(x,y)) and rnd.random()>=skip and free(x,y) and not near(x,y,4.6 if h else 2.2):put(rnd.choice(kinds),x,y,h=rnd.uniform(*h) if h else None,src=src);n+=1
    return n
for x,y,k,h in((-413,-226,'poplar',26),(-404,-232,'poplar',25),(-394.5,-222.5,'poplar',25),(-427.5,-229.5,'poplar',24),(-422,-213,'poplar',27.5),(-433,-205,'poplar',23),(-447,-205,'sophora',11.5),(-450,-198,'willow_hk',11)):one(k,x,y,geo=NOPAVE,h=h,src='晗亭',keep=k=='poplar')   # behind the pavilions, feet of the long shadows on the satellite, photo 2021
print('shore willows',shore(POND,(1.5,4.),7.5,['willow','willow','willow_hk'],(10,13),.08,'荷塘柳',lambda x,y:at('E',x,y)<48 and not(-456<x<-412 and -254<y<-206) and not(-425<x<-345 and -160<y<-131)))
row([(-419,-140.5),(-404,-137.8),(-385,-138),(-372,-140.5),(-360,-147.5),(-350,-155)],['sophora','goldenrain','sophora','elm'],6.5,(8.5,12),sn=0,src='岛北岸')     # island side of the N channel: spreading broadleaf trees, reeds below them (清華大學荷塘)
S2=poly(next(w for w in W if w['id']==659826163)['pts']);shore(S2,(1.5,4),11,['willow','willow_hk'],(9.5,12),.25,'水木清华柳',lambda x,y:y>-50 and not(-140<x<-112 and y>-24))
for ln_ in([(168,-186),(166,-215),(163,-250),(159.5,-285)],[(180,-182),(176,-215),(170.5,-250),(166,-285)],[(188,-190),(184,-222)]):row(ln_,'juniper',3.9,(9.5,13),jit=.3,sn=0,src='河西柏')   # dark rows on both banks east of 旧水利馆
RIV=unary_union([poly(w['pts']) for w in W if w['tags'].get('water')=='river']);print('river willows',shore(RIV,(1.6,3.6),7.6,['willow','willow','willow','willow_hk'],(9.5,13),.12,'校河柳',lambda x,y:not(140<x<205 and y<-180) and not(-20<x<200 and y<-290) and not(y<-390 and x<-120 and y<-440+0) and at('E',x,y)<46))
# ================================================================== areas: what grows where (weights)
def mix(s):
    d={}
    for q in s.split():k,_,n=q.partition(':');d[k]=float(n or 1)
    return list(d),np.cumsum(list(d.values()))/sum(d.values())
def pick(m,u=None):return m[0][int(np.searchsorted(m[1],rnd.random() if u is None else u))]
A=[  # name, area, bare trees, evergreens (small, middle, large crown), spacing factor
 ('大礼堂四周',box(-72,-305,48,48),'sophora:5 elm:1.5 maple:1 goldenrain:1','juniper:5 arborvitae:1','redpine:2 juniper:4 lacebark:1','cedar:3 redpine:1',1.15),
 ('工字厅',box(-240,-200,-70,-60),'sophora:4 ginkgo:1 magnolia:2 maple:1.5 crabapple:1.5 goldenrain:1','juniper:5 arborvitae:1','redpine:3 lacebark:3 juniper:4','cedar:2 redpine:2',1.),
 ('水木清华山',box(-235,-60,-60,30),'goldenrain:3 sophora:2 peach:3 maple:1 elm:1 ash:1','juniper:4 arborvitae:3','redpine:5 juniper:4 arborvitae:2','redpine:4 cedar:1',.92),
 ('近春园岛',ISLE.buffer(3),'poplar:3 peach:2 goldenrain:1 elm:1 sophora:1 crabapple:1','juniper:4 arborvitae:1','redpine:4 juniper:3','redpine:3 cedar:1',.95),
 ('近春园遗址',box(-499,-420,-215,-112),'poplar:2.5 sophora:2 peach:2 goldenrain:1.5 robinia:1.5 elm:1','juniper:5 arborvitae:2','redpine:4 juniper:4','redpine:3 cedar:1.5',.95),
 ('牡丹园',box(-480,-135,-305,-55),'robinia:2 poplar:2 sophora:1 crabapple:1.5 peach:1','juniper:4 arborvitae:1','redpine:3 juniper:3','cedar:2 redpine:1',.95),
 ('甲所南坡',box(-215,-345,-50,-200),'sophora:2 poplar:2 robinia:2 elm:1.2 goldenrain:1 maple:1','juniper:5 arborvitae:2','redpine:3 juniper:4','cedar:1 redpine:2',.92),
 ('绿园',LY.buffer(4),'elm:3 magnolia:2 peach:2 sophora:2 poplar:1 horsechestnut:1','juniper:3','redpine:2 juniper:3','cedar:1',1.),
 ('清华学堂南',box(45,-300,205,-160),'sophora:3 ash:1 elm:1 goldenrain:1','juniper:5','redpine:4 juniper:4 arborvitae:1','redpine:2 cedar:2',.95),
 ('情人坡北院',box(2,123,186,263),'elm:3 sophora:2 peach:3 goldenrain:1 maple:1','juniper:4','juniper:3 redpine:2','cedar:1',1.15),
 ('三教六教',box(330,-160,500,-60),'ginkgo:3 sophora:3 magnolia:2 crabapple:1','juniper:3','juniper:4 redpine:1','cedar:2',1.),
 ('灵璧石广场',box(545,-125,720,-13),'ginkgo:4 maple:2 goldenrain:2 magnolia:1 crabapple:1','juniper:3','redpine:3 lacebark:2','cedar:3 redpine:1',1.1),
 ('主楼园林',box(555,-425,870,-225),'ginkgo:2 maple:2 sophora:1.5 crabapple:2 goldenrain:1','juniper:5 arborvitae:1','redpine:4 lacebark:4 juniper:4','cedar:2 redpine:3',.95),
 ('主楼轴侧',box(560,-705,840,-425),'ginkgo:4 maple:2 goldenrain:2 plane:1 magnolia:1','juniper:3','redpine:2 lacebark:2','cedar:2',1.),
 ('世纪林',box(700,335,830,600),'ginkgo:3 maple:2 ash:2 goldenrain:1 crabapple:1','juniper:3','redpine:3 lacebark:1','cedar:2',1.05),
 ('紫荆雕塑苑',box(560,596,805,705),'goldenrain:3 lilac:1 crabapple:2 maple:2 ash:2 ginkgo:1','juniper:3','redpine:3','cedar:2',1.1),
 ('C楼林',box(250,585,385,785),'ginkgo:2 goldenrain:2 plane:2 maple:1 peach:1 ash:1','juniper:5','redpine:2 juniper:4','cedar:3',1.),
 ('紫荆宿舍',box(60,600,960,1060),'plane:4 ash:1.5 goldenrain:2.5 sophora:1.5 horsechestnut:1.5 ginkgo:1 crabapple:1','juniper:3 arborvitae:1','juniper:2 redpine:2','cedar:3',1.24),
 ('北区宿舍',box(180,20,510,600),'poplar:3 sophora:3 plane:1.5 goldenrain:1 crabapple:1.5 robinia:1','juniper:4','juniper:3 redpine:2','cedar:3',1.24),
 ('理科',box(-640,60,-230,420),'sophora:2 poplar:2 plane:1 ash:2 ginkgo:1.5 magnolia:1 crabapple:1','juniper:4','redpine:3 juniper:3 lacebark:1','cedar:3',1.),
 ('照澜院',box(-10,-480,300,-335),'sophora:5 robinia:2 paulownia:1.5 elm:1 poplar:1','juniper:4 arborvitae:2','juniper:3 redpine:1','cedar:1',1.24),
 ('西南小区',box(-760,-1240,-40,-440),'plane:2.5 sophora:4 paulownia:2 robinia:1.5 poplar:1 elm:.6','juniper:4 arborvitae:2','juniper:3 redpine:1','cedar:1.5',1.24),
 ('南区',box(-40,-1050,420,-480),'sophora:5 poplar:1.5 paulownia:1.5 robinia:1.5 plane:1.2 goldenrain:1','juniper:4 arborvitae:2','juniper:3 redpine:1','cedar:1.5',1.24),
 ('北区住宅',box(-480,400,10,1040),'sophora:4 poplar:1.5 ash:1.2 paulownia:1 robinia:1 goldenrain:1.5','juniper:4','juniper:3 redpine:1','cedar:1.5',1.24),
 ('东区',box(840,-700,1075,700),'ash:1.6 sophora:3 poplar:1.5 goldenrain:2 ginkgo:1.5','juniper:4','redpine:2 juniper:3','cedar:2 lacebark:1',1.24),
 ('其他',box(-9999,-9999,9999,9999),'sophora:4 poplar:1.8 ash:1 goldenrain:1 plane:1 robinia:1 elm:.7 ginkgo:.7','juniper:4 arborvitae:1','juniper:3 redpine:2','cedar:2 redpine:1',1.)]
A=[(n,g,mix(a),mix(b),mix(c),mix(d),f) for n,g,a,b,c,d,f in A]
for a in A:shapely.prepare(a[1])
def area(x,y):return next(a for a in A if shapely.contains_xy(a[1],x,y))
def cellseed(x,y,s=34):
    """neighbours share a taste: a planting unit of ~34 m has one or two kinds"""
    i,j=math.floor(x/s+.31*math.sin(y/23)),math.floor(y/s+.31*math.sin(x/19));return random.Random(i*7919+j*104729+5)
HT=dict(poplar=(19,26),plane=(12.5,18),sophora=(8.8,12.6),ash=(9.3,12.3),robinia=(11.5,15.5),goldenrain=(8.4,10.4),ginkgo=(9.5,13.5),maple=(7.6,10.4),elm=(11,16),paulownia=(10,13.8),horsechestnut=(7.8,11.5),magnolia=(5,7.2),crabapple=(3.8,5.2),peach=(3.5,5.6),lilac=(2.6,3.6),oak=(7,9),eucommia=(10,12))
GAP=dict(poplar=5.2,plane=6.4,sophora=6.0,ash=4.9,robinia=5.8,goldenrain=5.4,ginkgo=5.2,maple=5.6,elm=7.4,paulownia=6.6,horsechestnut=5.6,magnolia=3.9,crabapple=3.2,peach=3.6,lilac=2.6,willow=6.5,willow_hk=6.5)
# ================================================================== 3 evergreen crowns
ev=D['ev'].astype(np.float32);pk=(ev==maxf(ev,2))&((ev>4.9)|(ev>3.3)&(D['E']>25)|(ev>2.4)&(D['E']>36))&(D['lum']<150)&(D['E']>8);j,i=np.nonzero(pk);x,y=wd(i,j);v=ev[j,i];r=np.array(SIG)[D['sc'][j,i]]*1.41*CELL
y=y+.35*r+.5                                              # the lit side faces SSE and the top leans south: the trunk stands a little north
ok=shapely.contains_xy(BD,x,y)&auto(x,y)&(shapely.distance(bld,shapely.points(x,y))>1.7);x,y,v,r=x[ok],y[ok],v[ok],r[ok];n0=len(T);o=np.argsort(-v*np.sqrt(r))
POOLW=water.buffer(5.5);shapely.prepare(POOLW)
for i in o:
    X,Y,R=float(x[i]),float(y[i]),float(r[i]);cr=2*R*1.12
    if at('E',X,Y-1)<15 or cr<2.1:continue
    if near(X,Y,max(1.7,R*.98)) or any(math.hypot(q['x']-X,q['y']-Y)<(crown(q)/2+R)*.62 for q in near(X,Y,8)):continue
    a=area(X,Y);u=cellseed(X,Y);k=pick(a[3] if cr<5.4 else a[4] if cr<8 else a[5],u.random() if rnd.random()<.6 else None)
    cr=min(max(cr,dict(juniper=3.,arborvitae=3.,redpine=5.6,lacebark=5.,cedar=8.)[k]),dict(juniper=6.2,arborvitae=6.,redpine=10,lacebark=8.6,cedar=13)[k])
    put(k,X,Y,cr=cr*rnd.uniform(.95,1.08),src='evergreen')
print('evergreen crowns',len(T)-n0)
# ================================================================== 4 bare crowns
sc=blur(D['tex'].astype(np.float32),2.)*7+np.clip(D['S'].astype(np.float32),0,.22)*2.4;sc=sc+rng.normal(0,.02,sc.shape).astype(np.float32);pk=(sc==maxf(sc,2))&(D['tex']>.068)&((D['lum']>36)|(D['S']>.10));j,i=np.nonzero(pk);x,y=wd(i,j);v=sc[j,i];Sv=D['S'][j,i]
y=y+np.where(Sv>.1,0,1.);d=shapely.distance(bld,shapely.points(x,y));ok=shapely.contains_xy(BD,x,y)&auto(x,y)&(d>2.4);x,y,v,d=x[ok],y[ok],v[ok],d[ok];v=v-np.where(d<4.5,.35,0);n0=len(T)
lum=at('lum',x,y);grn=at('E',x,y);rust=at('rust',x,y);far=at('far',x,y);tx=at('tex',x,y);ftall=np.percentile(far,70);frs=.055
lawnish=(tx<.062)&(v<.62);o=np.argsort(-v);RS=[(w.get('id'),LineString(w['pts'])) for w in W if w['tags'].get('highway') in('service','residential','unclassified') and len(w['pts'])>1];TREE=shapely.STRtree([l for _,l in RS])
def deci(X,Y,ru,fa,a):
    if ru>frs and rnd.random()<.8:return 'plane'
    i=TREE.nearest(Point(X,Y));dd=RS[i][1].distance(Point(X,Y))
    if dd<7.5 and RS[i][1].length>45:                   # along a lane: one kind per lane
        u=random.Random(RS[i][0]);k=pick(a[2],u.random())
        if k in LOWT or k=='lilac':k=u.choice(['sophora','ash','goldenrain'])
        if rnd.random()<.88:return k
    u=cellseed(X,Y);k1,k2=pick(a[2],u.random()),pick(a[2],u.random());k=k1 if rnd.random()<.55 else k2 if rnd.random()<.7 else pick(a[2])
    if fa>ftall*1.35 and k not in LOWT and a[0] not in('大礼堂四周','工字厅','水木清华山','清华学堂南') and rnd.random()<.4:k='poplar'
    return k
nb_=0;CAP=6900   # strongest evidence first
for i in o:
    if lawnish[i]:continue
    if nb_>=CAP:break
    X,Y=float(x[i]),float(y[i]);a=area(X,Y)
    if grn[i]>35 and rust[i]<.02:                       # green canopy without a clear crown top: a conifer that touches its neighbours
        if near(X,Y,3.9) or any(math.hypot(q['x']-X,q['y']-Y)<(crown(q)/2+1.9)*.7 for q in near(X,Y,8)):continue
        put(pick(a[3] if rnd.random()<.6 else a[4]),X,Y,h=rnd.uniform(7.5,12.5),src='evergreen fill');continue
    k=deci(X,Y,rust[i],far[i],a);g=GAP[k]*a[6]*rnd.uniform(1.05,1.45)
    if near(X,Y,g*.78) or any(math.hypot(q['x']-X,q['y']-Y)<min(g*1.25,(crown(q)/2+DIM[k][0][0]/2)*(.66 if q['k'] in EVER else .68)) for q in near(X,Y,g*1.25)):continue
    h=rnd.uniform(*HT[k]);h*=.94+.12*min(1.,far[i]/(ftall*1.6)) if k in('poplar','plane','robinia') else 1
    put(k,X,Y,h=h,src='bare');nb_+=1
print('last score',round(float(v[i]),2));print('bare crowns',len(T)-n0,'of',len(x))
# understorey: flowering small trees where research/trees.md names them
def scat(k,g,n,gap,h=None,src='shrub',geo=None,tries=14):
    g=g if hasattr(g,'bounds') else box(*g);a,b,c,d=g.bounds;m=0;gg=SH if geo is None else geo;shapely.prepare(g)
    if str(k) in('magnolia','peach','crabapple'):gg=_ho
    for _ in range(n*tries):
        X,Y=rng.uniform(a,c),rng.uniform(b,d)
        if m>=n:break
        if not shapely.contains_xy(g,X,Y) or shapely.contains_xy(gg,X,Y) or _rs(BS,X,Y) or atdoor(X,Y,1.6,5) or near(X,Y,gap) or (abs(X)<900 and at('tex',X,Y)<.03):continue
        put(k if isinstance(k,str) else rnd.choice(k),X,Y,h=rnd.uniform(*h) if h else None,src=src);m+=1
    return m
for k,g,n,gap in(('magnolia',(-190,112,-150,130),4,3.6),('magnolia',(380,-175,440,-150),5,3.6),('magnolia',(45,-48,130,-30),4,3.5),('magnolia',(-560,150,-505,200),5,3.6),('magnolia',(860,-440,930,-395),5,3.6),('magnolia',(-85,300,-15,318),4,3.5),('magnolia',(-760,-440,-720,-405),3,3.5),
  ('peach',(-125,-30,-45,30),10,3.2),('peach',(75,180,170,260),8,3.4),('peach',(-460,-250,-300,-130),14,3.4),('peach',(420,-290,470,-160),6,3.2),('peach',(170,295,250,320),5,3.2),('peach',(-579,-425,-471,-217),10,3.2),
  ('lilac',(568,603,791,701),26,2.4),('lilac',(300,650,372,730),12,2.4),('lilac',(630,-205,750,-150),14,2.3),('lilac',(-385,-232,-320,-150),10,2.3),('lilac',(75,-240,140,-200),6,2.2),('lilac',(840,-420,960,-370),8,2.3),('lilac',(-230,236,-120,262),10,2.2),('lilac',(-235,-20,-70,30),14,2.4),
  ('redbud',(360,-130,385,-70),8,1.9),('redbud',(-215,300,-140,322),10,1.9),('redbud',(-190,-150,-80,-60),10,1.9),('redbud',(40,80,100,125),6,1.9),('redbud',(60,-60,130,-40),6,1.9),('crabapple',(380,170,500,320),26,3.),('crabapple',(400,-170,470,-60),8,3.),('crabapple',(840,-430,960,-380),6,3),
  ('crabapple',(500,800,900,1000),20,3.),('bamboo',(-300,-240,-284,-190),5,3.),('bamboo',(-340,-235,-318,-205),4,3.),('bamboo',(-222,-125,-206,-85),5,2.8),('bamboo',(95,-110,125,-85),5,2.8),('bamboo',(560,-160,600,-125),7,2.8),('rose',(-385,-235,-310,-140),18,1.6),('rose',(605,322,730,336),50,1.5),('rose',(241,-160,257,-150),14,1.4),('forsythia',(-456,-249,-308,-134),20,2.4),('forsythia',(-579,-425,-471,-217),14,2.4),('forsythia',(-230,-30,-70,30),18,2.4)):scat(k,g,n,gap,src='named shrubs')
# ================================================================== 5 hedges and shrubs
def hedge(line,k,src,s=1.,step=None,geo=None,skip=0.,h=None,keep=1.0):
    L=line if hasattr(line,'interpolate') else LineString(line);st=step or 2.*s;d=st/2;n=0;g=SH if geo is None else geo
    for L in (L.geoms if hasattr(L,'geoms') else [L]):
        d=st/2
        while d<L.length:
            p,a,b=L.interpolate(d),L.interpolate(max(d-.6,0)),L.interpolate(min(d+.6,L.length));d+=st
            if rnd.random()<skip or shapely.contains_xy(g,p.x,p.y) or _rs(BS,p.x,p.y) or near(p.x,p.y,keep*.34):continue
            put(k,p.x,p.y,s=s*rnd.uniform(.97,1.03),r=math.degrees(math.atan2(b.y-a.y,b.x-a.x))+(180 if rnd.random()<.5 else 0),src=src);n+=1
    return n
EDGE=unary_union([bld.buffer(.6),road.buffer(.05),walk.buffer(.1),water,sport.buffer(.2)]);shapely.prepare(EDGE)
nh=0
for o in(-4.75,4.75):nh+=hedge(offs(XT(-288,420),o),'hedge_box','学堂路 篱',geo=EDGE,s=1.)
nh+=hedge(offs(QH(20,170),5.6),'hedge_box','清华路 篱',geo=EDGE);nh+=hedge(offs(QH(-210,-30),5.7),'hedge_box','清华路 篱',geo=EDGE)
AXG=unary_union([bld,walk.buffer(.05)]);shapely.prepare(AXG)          # 主楼 axis: cubes with gaps, read off the picture
Y=lambda a,b:range(a,b,-6)
for f,d in((ax0,-.9),(ax0,-2.4),(ax1,.6),(ax1,2.1)):
    for a,b in((-427,-506),(-566,-672)):nh+=hedge([(f(y)+d,y) for y in Y(a,b)],'hedge_box','主楼轴 篱',s=.6,step=1.75,geo=AXG)
for y,a,b in((-415.4,681,708.5),(-421.5,682.5,689),(-421.5,701.5,708),(-509.6,687,710.5),(-564,686,711),(-674,695,699),(-674,710,716)):nh+=hedge([(a,y),(b,y)],'hedge_box','主楼轴 篱',s=.6,step=1.75,geo=AXG)
for sd in(-1,1):                                                      # edges of the fan lawns
    nh+=hedge([(690+sd*x,y) for x,y in((62,-304),(58,-316),(52,-328),(42,-341),(32,-350),(21,-357))],'hedge_box','主楼扇形 篱',s=.62,step=1.8,geo=AXG,skip=.04)
hedge(offs(XM(-285,-12),-4.9),'shrub_ball','新民路 球',s=1.15,step=2.7,geo=EDGE,skip=.06);nh+=hedge(offs(XM(275,362),-5.),'hedge_box','新民路 篱',geo=EDGE);nh+=hedge(offs(XM(275,362),5.),'hedge_box','新民路 篱',geo=EDGE)
ring=LineString([(384.,602.4),(488.9,602.8),(477.9,789),(374.3,784.2),(384.,602.4)]);PLAIN_=unary_union([bld.buffer(.6),road.buffer(.2),walk.buffer(.25)]);shapely.prepare(PLAIN_)
for d in np.arange(0,ring.length,1.85):                               # clipped hedge .9 m high, in pieces, between the track fence and the roads (photo of C樓)
    p=ring.interpolate(d);b_=ring.interpolate((d+.6)%ring.length);X,Y_=p.x,p.y
    if math.sin(d*.31)<.8 and not shapely.contains_xy(PLAIN_,X,Y_) and not surf(X,Y_,.3):put('hedge_box',X,Y_,s=.92,r=math.degrees(math.atan2(b_.y-Y_,b_.x-X)),src='紫荆操场')
print('hedge pieces on roads',nh)
print('river shrubs',shore(RIV,(.7,1.5),7.,['forsythia'],None,.2,'迎春',lambda x,y:not(-20<x<205 and y<-290)))
# planting at the feet of the houses: short hedges beside the walls with gaps for the doors, single shrubs, balls at the corners (assumed)
nb=0
for b in C['buildings']:
    g=poly(b['outer'][0])
    if g.area<230 or not BD.contains(g.centroid) or (b['c'][0]<-595 and b['c'][1]>-180):continue
    u=random.Random(b['id']);ln=g.simplify(1.5).buffer(1.9,join_style='mitre').exterior;kind='hedge_box' if u.random()<.68 else 'hedge_juniper';d=u.uniform(0,10);room=min(9,2+int(ln.length/30));style=u.random()
    while d<ln.length and room>0:
        m=u.randint(3,5) if style<.72 else 0;p=ln.interpolate(d)
        if m:
            for _ in range(m):
                p,q=ln.interpolate(d),ln.interpolate(d+.5)
                if not shapely.contains_xy(SH,p.x,p.y) and not _rs(BS,p.x,p.y) and not atdoor(p.x,p.y,2.6,6) and not near(p.x,p.y,.9):put(kind,p.x,p.y,s=u.uniform(.94,1.02),r=math.degrees(math.atan2(q.y-p.y,q.x-p.x)),src='house hedge');nb+=1;room-=1
                d+=2
        else:
            k=u.choice(['lilac','forsythia','rose','shrub_ball','redbud','crabapple','shrub_ball'])
            if not shapely.contains_xy(SH,p.x,p.y) and not _rs(BS,p.x,p.y) and not atdoor(p.x,p.y,2.6,6) and not near(p.x,p.y,1.6):put(k,p.x,p.y,s=u.uniform(.75,1.),src='house shrub');nb+=1;room-=2
        d+=u.uniform(12,30)
print('house planting',nb)
# ================================================================== 6 water plants (z=0 of these assets is the water surface)
def fill(g,k,gap,cover,src,s=(.85,1.15)):
    a,b,c,d=g.bounds;shapely.prepare(g);xs=np.arange(a,c,gap);n=0
    for j,Y in enumerate(np.arange(b,d,gap*.87)):
        for X in xs+(j%2)*gap/2:
            X_,Y__=X+rng.normal(0,.3),Y+rng.normal(0,.3);q=math.sin(X_*.11+1.3)*math.cos(Y__*.13)+.5*math.sin(X_*.27+Y__*.21)
            if shapely.contains_xy(g,X_,Y__) and q*.33+.5<cover:put(k,X_,Y__,s=rnd.uniform(*s),src=src,v=rnd.randrange(2));n+=1
    return n
def bed(g,cover,src,s=(.85,1.15)):
    """tall lotus up to the edge of the bed, single floating leaves round it"""
    if g.is_empty:return 0
    n=fill(g,'lotus',2.35,cover,src,s);e=g.buffer(4.5).intersection(WALL_).difference(g.buffer(.4))
    for q in (e.geoms if hasattr(e,'geoms') else [e]):n+=pads(q,.55,src)
    return n
def pads(g,share,src):
    a,b,c,d=g.bounds;n=0
    for _ in range(int(g.area/4.2*share)):
        X_,Y__=rng.uniform(a,c),rng.uniform(b,d)
        if g.contains(Point(X_,Y__)):put('lotus',X_,Y__,s=rnd.uniform(.7,1.05),src=src,v=rnd.randrange(2,4));n+=1
    return n
# where: satellite (frozen beds are pale, open water is dark) and photos: 2006 dense lotus along the west bank, 2021 open water in front of 晗亭 and in the north channel, 2024 lotus over the east end of 水木清华
WALL_=PI=POND.buffer(-1.3)
print('lotus',bed(PI.intersection(Polygon([(-500,-128),(-446,-128),(-446,-150),(-440,-205),(-452,-206),(-466,-214),(-500,-219)])),.94,'荷塘'),bed(PI.intersection(box(-500,-350,-444,-277)),.86,'荷塘'),bed(PI.intersection(Polygon([(-347,-236),(-306,-236),(-306,-268),(-347,-262)])),.84,'荷塘'),pads(PI.intersection(box(-484,-268,-430,-222)),.16,'荷塘'),pads(PI.intersection(box(-430,-271,-347,-244)),.10,'荷塘'),pads(PI.intersection(box(-430,-150,-345,-114)),.05,'荷塘'))
WALL_=S2.buffer(-1.2);print('lotus 水木清华',bed(WALL_.intersection(Polygon([(-116.,-10),(-116,-31),(-114,-40),(-109,-47.5),(-106,-58),(-80,-60),(-80,-10)])),.93,'水木清华'),pads(WALL_.intersection(Polygon([(-134,-10),(-133,-32),(-128,-42),(-119,-49),(-109,-52),(-106,-10)])),.22,'水木清华'),bed(WALL_.intersection(Polygon([(-230,-10),(-181,-10),(-179,-30),(-182,-60),(-230,-60)])),.88,'水木清华'))
def reeds(g,step,keep,sel,src):
    n=0
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        for ring in (q.buffer(-.7).geoms if hasattr(q.buffer(-.7),'geoms') else [q.buffer(-.7)]):
            for R in [ring.exterior,*ring.interiors] if not ring.is_empty else []:
                for d in np.arange(0,R.length,step):
                    p=R.interpolate(d)
                    if math.sin(d*.07+p.x*.05)+.4*math.sin(d*.23)>1-2*keep and sel(p.x,p.y):put('reed',p.x,p.y,s=rnd.uniform(.5,.95),src=src);n+=1
    return n
print('reed',reeds(POND,1.9,.30,lambda x,y:not(-446<x<-425 and -252<y<-212),'荷塘苇'),reeds(POND,1.5,.8,lambda x,y:ISLE.distance(Point(x,y))<3 and y>-152 and -428<x<-352,'荷塘苇'),reeds(RIV,1.9,.55,lambda x,y:-20<x<205 and y<-290,'二校门河'),reeds(S2,2.,.2,lambda x,y:y>-45,'水木清华'))
# ================================================================== 7 beyond the wall, up to 300 m: poplar and ash, thin
n0=len(T);ZB=BD.buffer(300).difference(BD.buffer(4));shapely.prepare(ZB);a,b,c,d=ZB.bounds;N=26000;x=rng.uniform(a,c,N);y=rng.uniform(b,d,N);ok=shapely.contains_xy(ZB,x,y);x,y=x[ok],y[ok];dd=shapely.distance(BD,shapely.points(x,y))
inp=(x>-805)&(x<1100)&(y>-1265)&(y<1090);D['bt']=blur(D['tex'],6.);D['bl']=blur(D['lum'],5.);tx=at('bt',x,y);dark=at('bl',x,y);good=np.where(inp,(tx>.070)&(tx<.115)&(dark<112)&(dark>28),np.sin(x*.021+1)*np.cos(y*.019)+.6*np.sin((x+y)*.043)>.12)
for X,Y,D_ in zip(x[good],y[good],dd[good]):
    if len(T)-n0>1500:break
    if near(X,Y,9 if D_<90 else 13):continue
    k='poplar' if math.sin(X*.013+Y*.009)+rnd.random()*1.2>.35 else 'ash';put(k,X,Y,h=rnd.uniform(17,25) if k=='poplar' else rnd.uniform(9.5,12.5),src='background')
print('background',len(T)-n0)
# ================================================================== checks and output
_x=np.array([q['x'] for q in T]);_y=np.array([q['y'] for q in T]);_w=np.array([q['k'] in('lotus','reed') for q in T]);_s=np.array([q['k'] in SMALL for q in T]);_m=shapely.contains_xy(road,_x,_y)|shapely.contains_xy(water,_x,_y)|shapely.contains_xy(bld.buffer(.3),_x,_y)|(~_s&(shapely.distance(bld,shapely.points(_x,_y))<1.45));KEEPSRC=('hall','lawn','lawn south','水木清华','主楼台阶','常青松','主楼侧')
nm=0
for q,w_,t_ in zip(T,_w,_s):                              # stands on a carriageway, court or in water of the ground model: move it to the verge if one is near
    if w_ or t_ or q['_'] in KEEPSRC or not surf(q['x'],q['y'],.25):continue
    c=[(x,y) for r in(.6,1.2,1.8,2.4,3.) for x,y in[(q['x']+r*math.cos(a),q['y']+r*math.sin(a)) for a in np.arange(0,6.28,.39)] if not surf(x,y,.25) and not _rs(BT,x,y)]
    if c:q['x'],q['y']=round(float(c[0][0]),2),round(float(c[0][1]),2);nm+=1
print('moved to the verge',nm);_x=np.array([q['x'] for q in T]);_y=np.array([q['y'] for q in T]);_m=shapely.contains_xy(road,_x,_y)|shapely.contains_xy(water,_x,_y)|shapely.contains_xy(bld.buffer(.3),_x,_y)
_b=np.where(_s,_rs(BS,_x,_y),_rs(BT,_x,_y));_f=surf(_x,_y,.25);_d=np.array([(not w_) and q['_'] not in('lawn','avenue','science','gate','hall','background') and q['_'] not in KEEPSRC and atdoor(q['x'],q['y'],1.5 if t_ else 2.,4. if t_ else 7.) for q,w_,t_ in zip(T,_w,_s)])
print('taken out: in walls',int((_b&~_w).sum()),'| on asphalt, courts, water of ground2',int(((_f>0)&~_w).sum()),collections.Counter(q['_'] for q,f_,w_ in zip(T,_f,_w) if f_ and not w_).most_common(12),'| before doors',int(_d.sum()))
T=[q for q,a,b,c_,f_,d_ in zip(T,_m,_w,_b,_f,_d) if b or not(a or c_ or f_ or d_) or q['_'] in KEEPSRC and not c_]
# ---- places the photos show free, and what stands there instead (requests of the owners of the buildings, each with its photo)
BL_='poplar poplar_ca plane sophora ash ginkgo goldenrain elm robinia maple paulownia eucommia oak horsechestnut willow willow_hk crabapple peach magnolia'.split()
CLEAR=[(box(679,-416,710,-365.5),None,('常青松','主楼轴 篱'))                      # bed before 主楼: pines on mown grass (View_of_main_building, 清華大學主樓前廣場)
 ,(box(-9,-342,6,-316),None,())                                                      # street and bridge head before 二校门 (gate00, gate03)
 ,(box(143,209,165,244),None,())                                                     # 情人坡: paved square and pergola of a_seats
 ,(box(78,186,143,246),['peach','crabapple','redbud','lilac','forsythia'],())         # 情人坡: open mown lawn
 ,(box(-146,318,-126,362),None,())                                                   # 观畴园 east front
 ,(box(8,385,33,412.6),None,())                                                      # 1号楼 south door
 ,(box(-178,236,-168,253),BL_,()),(box(-277,232,-267,248),BL_,())                     # steps of 明斋, 善斋
 ,(box(728,-704,746,-684),['plane'],()),(box(568,-290,622,-275),['plane','poplar','sophora'],()),(box(755,-290,806,-275),['plane','poplar','sophora'],())
 ,(box(-237,106,-222,172),BL_,())                                                    # 西体育馆: its whole front is free (off_westgym)
 ,(box(-526,-181.5,-503,-160),None,())                                               # 近春园宾馆 forecourt (清華大學近春園樓)
 ,(Polygon([(-552,71),(-518,105),(-556,143),(-590,109)]),BL_+list(EVER)+['redbud','lilac','forsythia'],())          # lawns before 医学科学楼 (…樓2.jpg)
 ,(box(-509,-130,-484,-115),None,()),(box(-328,-72,-302,-52),None,())                  # court of the outpatient department; yard of 荷二楼
 ,(box(-405,28,-378,74),None,())                                                     # 生命科学馆 front lawn
 ,(Point(-454,79).buffer(30),BL_,())                                                 # 天文台 stands in a dark grove of junipers and pines
 ,(box(-248.5,-211,-233.5,-195),None,()),(box(-409,-92,-389,-66),BL_+list(EVER)+['forsythia'],()),(box(-422.5,-322,-411.5,-304),None,()),(box(-150.5,-303,-133,-290.5),None,())   # doors of 熙春园餐厅, 生物学馆, 零零阁, 甲所
 ,(box(651,1,707,24),None,()),(box(392,396,412,412),EVER,()),(box(858,-268,886,-246),BL_,())      # 综合体育馆 forecourt; SW corner of 苏世民; lawn before the art museum
 ,(box(194,272.5,248,281.5),None,())                                                   # 听涛园 south front
 ,(box(312,-293,337,-204),None,()),(box(860,-263,960,-237),BL_+['juniper','redpine','lacebark'],()),(box(856,-244,868,-204),None,()),(box(412,-519,457,-449),BL_+list(EVER),()),(box(446,-548,456,-532),None,())   # 新清华学堂 plaza, art museum lawn, court of 法图, 李华楼
 ,(box(517,-147,531,-127),None,()),(box(850,-502,860,-492),['plane'],()),(box(418,-112,434,-68),['goldenrain','sophora'],()),(box(844,28,882,87),BL_,())      # 六教, 设计中心, 自强科技楼
 ,(box(37,87,63,113),None,()),(box(570,204,586,242),None,()),(box(508,690,636,710),['ash','ginkgo','goldenrain'],())                      # old library stair, stand of 东大操场, lane between the ball courts
 ,(box(-129,-657,-86,-644.5),None,())                                              # 陈赛蒙斯楼 street front
 ,(box(405,-112,434,-76),BL_,('三教六教','382年国槐')),(box(384,378,402,414.5),list(EVER),()),(box(486,408,496,446),list(EVER),())              # 六教 west side; 苏世民 west wall and east court
 ,(box(-485,-237,-473,-219),['reed'],())                                        # open bank opposite 晗亭 (清華大學晗亭.jpg)
 ,(box(-240,-257,-226,-244.8),None,())                                      # 靜齋 door (清華靜齋.jpg): two old junipers only
 ,(box(129.5,-707.5,131.5,-705.5),None,()),(box(-285,418.08,-284,418.3),['ginkgo'],()),(box(471.6,81.5,472.4,82.6),['poplar'],())
 ,(box(520,209,572,230),None,())                                                     # rose garden of lay_props
 ,(box(330,335,349,358),BL_+list(EVER),()),(box(486,410,492.5,445),EVER,())]
n0=len(T)
for g,ks,keepsrc in CLEAR:
    m=shapely.contains_xy(g,np.array([q['x'] for q in T]),np.array([q['y'] for q in T]));T[:]=[q for q,i in zip(T,m) if not i or q['_'] in keepsrc or ks is not None and q['k'] not in ks]
_H=unary_union([Polygon(q_['o'],q_['h']) if isinstance(q_,dict) else Polygon(q_) for q_ in json.load(open(P+'data/ground2.json'))['layers']['hole']]).buffer(.8)       # sunken courts
T[:]=[q for q in T if not _H.contains(Point(q['x'],q['y']))]
print('cleared places',n0-len(T))
for k,x,y,h,v in(('juniper',-323.5,-62,13.5,2),('juniper',-309.8,-60,12.5,2),('juniper',-424.5,-308,5.5,0),('redpine',-408.5,-309.5,7.5,1),('juniper',-268.5,-196,13.5,2),('juniper',-268.8,-206,12.5,2),('juniper',-267.5,-187,14,2),('juniper',-268.5,-214,12.5,2)     # behind 熙春园餐厅
 ,('juniper',-147.3,-290.4,9.5,1),('juniper',-140,-288.6,10,2),('shrub_ball',-123,-648.4,1.2,0),('shrub_ball',-118,-648.2,1.1,1),('crabapple',-120.5,-647.2,3.8,1),('crabapple',-104,-646.5,3.4,0),('shrub_ball',-150.6,-302.4,1.2,0),('shrub_ball',-150.6,-304.6,1.2,1),('sophora',-101.5,-288.8,11.5,1)
 ,('robinia',-341.5,-176.5,13,1),('goldenrain',-346,-171,9,1),('sophora',-337.5,-181,12,1),('goldenrain',-331,-178.5,8.5,0),('robinia',-342.3,-164.8,12.5,1),('sophora',-350,-178,12.5,1),('sophora',-345,-184,11.5,0)   # wood round 荷塘月色亭, leaning trunk to the right of it
 ,('sophora',-441,-212,12,1),('sophora',-440,-200,11.5,0),('willow_hk',-454.5,-193,12,0),('willow_hk',-453,-203.5,11,1),('poplar',-399,-226,24,1),('sophora',-417,-233,12,1),('sophora',-409,-219,11,0),('goldenrain',-428,-222,9.5,0)   # dense green behind 晗亭 and 临漪榭
 ,('juniper',13,410.2,11,0),('juniper',28,410.2,16.5,2),('juniper',-165,250.5,13,2),('sophora',100,214,12.5,1),('sophora',109.5,217,12,1)
 ,('juniper',587,-283,10,1),('juniper',578,-283,10.5,1),('juniper',571,-283,9.5,1),('juniper',789,-279,10,1),('juniper',797,-281,10.5,1),('juniper',803,-263,9.5,1),('juniper',803,-269,10,1),('juniper',803,-275,10,1)):
    if not _rs(BT,x,y) and not surf(x,y,.2):put(k,x,y,h=h,v=v,src='foto')
    else:print('foto tree has no room',k,x,y,'wall' if _rs(BT,x,y) else 'asphalt')
for x0_,x1_ in((653.5,664.5),(693.5,704.5)):                                      # 综合体育馆: two grids of small trees in pits, 3 x 5
    for i in range(3):
        for j in range(5):put('goldenrain',x0_+i*(x1_-x0_)/2,3.8+j*4.4,h=rnd.uniform(6,7.2),v=1,src='综体')
for x,y in((398,400),(399,409),(401.5,418)):
    if free(x,y) and not surf(x,y,.3):put('crabapple',x,y,h=5.6,v=0,src='foto')
def frow(k,a,b,n,h,v=None,src='foto',asset=None):
    for t in np.linspace(0,1,n):
        x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t;p=fit(x,y,NOPAVE,1.6)
        if p and not surf(*p,.2) and not near(*p,2.4):put(k,*p,h=rnd.uniform(*h),v=v,src=src,asset=asset)
frow('juniper',(425.5,-73),(423,-109),9,(8,11));frow('horsechestnut',(574,953),(610,953),6,(8,9),1)                                        # 六教 C区; south side of 气膜馆
for o_ in(3.6,-3.6):frow('plane',(512-o_*.05,697+o_),(632-o_*.05,703+o_),21,(9,11),1)                                                           # pollarded planes along the lane between the courts
for x,y,k,h,v in((69,103,'sophora',13.5,1),(925,-255,'cedar',13,2),(569,208,'crabapple',3.8,1),(569,231,'crabapple',3.8,1),(846,83,'willow',11,0)):
    p=fit(x,y,NOPAVE,3)
    if p:put(k,*p,h=h,v=v,src='foto',keep=k=='cedar')
for x,y,k,h,v,a_ in((-235.2,-244.6,'juniper',13,2,None),(-234.6,-256.4,'juniper',12.5,2,None),(256.6,-858.3,'lilac',2.6,0,None),(256.8,-866.0,'lilac',2.4,1,None),(258.2,-870.5,'sophora',3.6,0,'sophora_pendula')):put(k,x,y,h=h,v=v,src='foto',asset=a_)     # 靜齋; planting beside the door of 南园 (食堂南園.jpg)
for q in T:                                                                        # belt south of the 紫荆操场 is only 6-8 m high; the mound of 情人坡 lifts its trees
    if 383<q['x']<492 and 595<q['y']<629 and q['k'] not in SMALL:q['s']=round(min(q['s'],rnd.uniform(6.2,7.8)/DIM[q['k']][q['v']][1]),3)
for _ in range(900):                                                              # the grove on the mound of 天文台
    t_,r_=rnd.uniform(0,6.283),29*math.sqrt(rnd.uniform(.10,1));x,y=-454+r_*math.cos(t_),79+r_*math.sin(t_)
    if not(abs(x+454)<2.6 and y<79) and not near(x,y,3.7) and not _rs(BT,x,y) and not surf(x,y,.3) and free(x,y) and not shapely.contains_xy(walk,x,y):put(rnd.choice(['juniper','juniper','arborvitae','arborvitae','redpine']),x,y,h=rnd.uniform(9.5,13.5),src='天文台')
for y in np.arange(47,27,-2.3):                                                    # clipped balls along the S half of 生命科学馆
    w_=next((x for x in np.arange(-392,-365,.25) if _rs(BS,x,y)),None)
    if w_ is not None:put('shrub_ball',w_-1.3,y,s=1.25,src='foto')
_A=json.load(open(P+'data/amphi.json')) if os.path.exists(P+'data/amphi.json') else None
if _A:                                                                              # clipped hedge on the granite planter round the amphitheatre of 理科楼
    for p,q in zip(_A[:-1],_A[1:]):
        l=LineString([p,q]);u=((q[0]-p[0])/l.length,(q[1]-p[1])/l.length);n_=(-u[1]*.75,u[0]*.75);m=max(1,round((l.length-2.8)/2.05))
        for i in range(m):
            c=l.interpolate(1.4+(i+.5)*(l.length-2.8)/m);put('hedge_box',c.x+n_[0],c.y+n_[1],s=.95,r=math.degrees(math.atan2(u[1],u[0])),src='理科楼 篱')['z']=.36
for line in([(679.2,-367),(680.9,-414)],[(706.2,-367),(707.4,-414)],[(708.4,-367),(709.5,-414)],[(681,-365.2),(708,-365.2)],[(681,-367.6),(705,-367.6)],[(681.4,-424.3),(688.6,-424.3)],[(681.4,-426),(688.6,-426)],[(701.4,-424.3),(706,-424.3)],[(701.4,-426),(706,-426)]):   # clipped blocks 1.8 x 1.2 m, .25 m apart
    l=LineString(line);dx,dy=line[1][0]-line[0][0],line[1][1]-line[0][1]
    for d in np.arange(.9,l.length,2.05):
        c=l.interpolate(d)
        if not any(q['k']=='hedge_box' and math.hypot(q['x']-c.x,q['y']-c.y)<1. for q in T[-200:]) and not surf(c.x,c.y,.1):put('hedge_box',c.x,c.y,s=.84,r=math.degrees(math.atan2(dy,dx)),src='主楼轴 篱')
for q in T:                                                                        # trunks of the lawn rows on the grass, just inside its edge
    if q['_']=='lawn' and SURF is not None:
        for _ in range(12):
            if not surf(q['x'],q['y'],.35):break
            q['x']=round(q['x']+(.3 if q['x']<7 else -.3),2)
# ---- gift benches (list of the ground owner in flows/req_D.md; photos ref/seats/gift2015_type_*.jpg, ref/seats/road/清華路秋景.jpg)
_ax=LineString([(176.4,-304.1),(304.5,-303.2),(432.2,-297.9),(538.9,-293.6)])
def _off(q,d):                                                                     # put q at d metres south of the axis
    p=_ax.interpolate(_ax.project(Point(q['x'],q['y'])));h=math.hypot(q['x']-p.x,q['y']-p.y);q['x'],q['y']=round(p.x+(q['x']-p.x)*d/h,2),round(p.y+(q['y']-p.y)*d/h,2)
for q in T:
    if 176<q['x']<486 and -335<q['y']<-296 and q['k'] not in SMALL and q['k'] not in('lotus','reed'):
        p=_ax.interpolate(_ax.project(Point(q['x'],q['y'])));d=math.hypot(q['x']-p.x,q['y']-p.y)
        if q['y']>p.y:continue
        if q['_']=='清华路 东 S':_off(q,6.2)
        elif 7<d<12.2:_off(q,12.4)
        if 12<d<26 and q['x']>315 and q['k'] in BL_ and not q['_'].startswith('学堂路'):q.update(k='redpine',v=1,s=round(rnd.uniform(6.5,9)/9.4,3),_='清华路 松');q.pop('a',None)      # slim pines on the lawn behind the benches, no second row of planes
    if q['_']=='osm row' and q['k']=='poplar' and 68<q['y']<200 and q['x']<-115.9-(q['y']-71)*.065:q.update(k='juniper',v=2,s=round(rnd.uniform(9.5,12)/15.7,3),_='西操 东侧柏')    # dark shaggy trunks between road and track
    if q['k']=='poplar' and -238.6<q['x']<-233.5 and 192<q['y']<225:q['x']=-239.6
_mv={(-172,-213):(-174,-216.5),(-179,-212.2):(-181.5,-209),(57.9,64.4):(55,66.2),(-161.2,-414):(-158.4,-413.2),(-154.8,-410.9):(-151.6,-409.8),(-253.6,93.1):(-256.5,95.5),(-365.2,-427.9):(-361.8,-429.6)}
for (x,y),b in _mv.items():
    q=min((q for q in T if q['k'] not in SMALL),key=lambda q:math.hypot(q['x']-x,q['y']-y))
    if math.hypot(q['x']-x,q['y']-y)<1:q['x'],q['y']=b
if os.path.exists(P+'data/gift_benches.json'):
    _b=json.load(open(P+'data/gift_benches.json'));_b=_b if isinstance(_b,list) else _b.get('benches') or next(v for v in _b.values() if isinstance(v,list));_b=[(q['x'],q['y']) for q in _b if isinstance(q,dict) and 'x' in q];_n=0
    for q in T:
        if q['k'] in SMALL and q['k'] not in('lilac','redbud','forsythia','rose','shrub_ball'):continue
        for x,y in _b:
            d=math.hypot(q['x']-x,q['y']-y)
            if d<1.7:u=(q['x']-x,q['y']-y) if d>.2 else (1,0);d=max(d,1) if d<=.2 else d;q['x'],q['y']=round(x+u[0]*1.8/d,2),round(y+u[1]*1.8/d,2);_n+=1
    print('benches',len(_b),'trees pushed off a bench',_n)
_k=[]
for q in T:                                                                        # lotus and reed only where the ground model has water; those on the shore go to the nearest water
    if q['k'] in('lotus','reed') and SURF is not None and -838<q['x'] and int(surf(q['x'],q['y']))!=6:
        c=next(((x,y) for r in(.5,1.,1.5,2.,2.6) for x,y in[(q['x']+r*math.cos(a_),q['y']+r*math.sin(a_)) for a_ in np.arange(0,6.28,.4)] if int(surf(x,y))==6),None)
        if c is None:continue
        q['x'],q['y']=round(q['x']+(c[0]-q['x'])*1.2,2),round(q['y']+(c[1]-q['y'])*1.2,2)
        if int(surf(q['x'],q['y']))!=6:continue
    _k.append(q)
print('water plants taken off the land',len(T)-len(_k));T[:]=_k
_f=[(q['x'],q['y']) for q in T if q['_'] in('foto','gate','hall')];_f=np.array(_f);T[:]=[q for q in T if q['_'] in('foto','gate','hall') or q['k'] in SMALL or np.hypot(_f[:,0]-q['x'],_f[:,1]-q['y']).min()>2.6]       # an automatic tree gives way to a placed one
T[:]=[q for q in T if not(q['k'] in SMALL and q['k'] not in('lotus','reed') and q['_']!='理科楼 篱' and wall(q['x'],q['y'],1.6,.35)<.9)]
for q in T:
    r_=math.hypot((q['x']-112)/21,(q['y']-215)/18)
    if r_<1 and q['k'] not in('lotus','reed'):q['z']=round(.05+1.9*math.cos(math.pi/2*r_)**2-.05,2)
X=np.array([q['x'] for q in T]);Y=np.array([q['y'] for q in T]);K=np.array([q['k'] for q in T]);src=np.array([q['_'] for q in T]);wat=np.isin(K,['lotus','reed']);sm=np.isin(K,list(SMALL));tr=~sm
db=shapely.distance(bld,shapely.points(X,Y));print('trees',tr.sum(),'of these outside',(src=='background').sum(),'| shrubs, hedges',(sm&~wat).sum(),'| water plants',wat.sum(),'| total',len(T))
print('courts list',[(q['k'],q['x'],q['y'],q['_']) for q in T if q['k'] not in('lotus','reed') and sport.contains(Point(q['x'],q['y']))][:40])
print('BAD trees <1.45 m to a house',[(q['k'],q['x'],q['y'],q['_']) for q,z in zip(T,(db<1.45)&tr) if z][:12],'| on road',int((shapely.contains_xy(road,X,Y)&~wat).sum()),'| on path',int((shapely.contains_xy(walk,X,Y)&~wat).sum()),collections.Counter(src[shapely.contains_xy(walk,X,Y)&~wat]).most_common(6),'| in water',int((shapely.contains_xy(water,X,Y)&~wat).sum()),'| on courts',int(shapely.contains_xy(sport,X,Y).sum()),'| plaza',collections.Counter(src[shapely.contains_xy(plaza,X,Y)]).most_common(8))
print('no room for',LOST);print(collections.Counter(K).most_common());print('by source',collections.Counter(src).most_common(80))
import runpy as _rp                                                               # 建华楼 precinct: its own list replaces what stood there; ground levels of its own (courts, terraces)
_d=_rp.run_path(P+'blender/patch_jianhua.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('建华楼: out',_n-len(T),'in',len(_d['TREES_IN_H']))
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):T.append(dict(k=k_,x=x_,y=y_,s=round(h_/_d['_JH0'][k_],3),r=92 if k_=='hedge_box' else round(_i*137.5%360),v=0,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_lsk.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('李兆基: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # the same for 李兆基科技大楼
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=92 if k_=='hedge_box' else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_g2=_rp.run_path(P+'blender/patch_ground2.py');_n=len(T);T[:]=[q for q in T if not(_g2['Q_S'][0]<_g2['ql'](q['x'],q['y'])[0]<_g2['Q_S'][1] and _g2['Q_KERB']-.3<_g2['ql'](q['x'],q['y'])[1]<_g2['Q_WALL']+.9) and not any(shapely.Polygon(o).contains(Point(q['x'],q['y'])) for o in _g2['TREES_OFF'])]   # 清华路 west: no trunk on the footpath or in the retaining wall; open lawns of 医学科学楼
for q in T:
    _z=_g2['BANK_Z'](q['x'],q['y'])
    if _z is not None:q['z']=round(_z-.05,2)                                       # pines on the grass bank
print('清华路 bank: trees on it',sum(_g2['BANK_Z'](q['x'],q['y']) is not None for q in T),'taken off the path',_n-len(T))
_d=_rp.run_path(P+'blender/patch_shuimu.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if q['k'] in('lotus','reed') or not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('水木清华: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # shore, pavilions and hill of 水木清华
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
T[:]=[q for q in T if not(q['k'] in('lotus','reed') and q['_']!='foto' and (_d['LOTUS_OUT'](q['x'],q['y']) or q['k']=='reed' and _d['REED_OUT'](q['x'],q['y'])))]
for q in T:
    _z=_d['HILL_Z'](q['x'],q['y'])
    if _z is not None:q['z']=round(max(_z-.10,0),2)                                # trees on the hill
_d=_rp.run_path(P+'blender/patch_qingfen.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('清芬园: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # raised squares, terrace, mound
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_zhilan_yushu.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('芝兰园 玉树园: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # forecourts of the two canteens
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_mengmw.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('蒙民伟楼: out',_n-len(T),'in',len(_d['TREES_IN_H']))
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=93.4 if k_=='hedge_box' else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_staff_canteens.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('澜园 南园 寓园 荷园 熙春园: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # forecourts of the staff canteens
for _i,(k_,x_,y_,h_,z_,r_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=round(r_ if k_=='hedge_box' else _i*137.5%360,1),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_taoli_zijing.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('桃李园 紫荆园: out',_n-len(T),'in',len(_d['TREES_IN_R']))      # and for the two round canteens; hedges carry their own turn
for _i,(k_,x_,y_,h_,z_,r_) in enumerate(_d['TREES_IN_R']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=r_ if r_ is not None else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_rohm_mengmw_tech.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('罗姆楼 蒙民伟科技大楼: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # forecourts and court; the hedges run along the fronts
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=2 if k_=='hedge_box' else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_jixie_tongfang.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('机械工程馆 同方部: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # ginkgo beds on 清华路, lawn of 同方部
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=3.4 if k_=='hedge_box' else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_xijie.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('西阶 一教: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # forecourts of 西阶梯教室 and 第一教学楼
for _i,(k_,x_,y_,h_,z_,r_) in enumerate(_d['TREES_IN_R']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=r_ if r_ is not None else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_yifu.py');DIM.update(_d['TREE_DIM']);_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('逸夫馆: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # court of the library
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=_d['TREES_R'].get((x_,y_),94 if k_=='hedge_box' else round(_i*137.5%360)),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_dingxiang_tingtao.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('听涛园 丁香园 宁斋: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # forecourts and the planters on 学堂路
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=_d['TREES_R'].get((x_,y_),round(_i*137.5%360)),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_gates.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('校门: out',_n-len(T),'in',len(_d['TREES_IN_H']))      # junipers, planes and pines at the main, west and south gates
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v or 0);T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=_d['TREES_R'].get((x_,y_),round(_i*137.5%360)),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_guanchou.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('观畴园: out',_n-len(T),'in',len(_d['TREES_IN_R']))
for _i,(k_,x_,y_,h_,z_,r_) in enumerate(_d['TREES_IN_R']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=r_ if r_ is not None else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_beiyuan.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('北园: out',_n-len(T),'in',len(_d['TREES_IN_R']))
for _i,(k_,x_,y_,h_,z_,r_) in enumerate(_d['TREES_IN_R']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=r_ if r_ is not None else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_likelou.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('理科楼 天文台: out',_n-len(T),'in',len(_d['TREES_IN_R']))      # court and south front; every tree on the hill of 天文台 stands on its slope
for _i,(k_,x_,y_,h_,z_,r_) in enumerate(_d['TREES_IN_R']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=round(r_%360,1),v=_v,z=round(z_-.05,2),_='foto'))
for q in T:
    _z=_d['HILL_Z'](q['x'],q['y'])
    if _z is not None:q['z']=round(max(_z-.08,0),2)
_d=_rp.run_path(P+'blender/patch_clou.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('C楼: out',_n-len(T),'in',len(_d['TREES_IN_R']))
for _i,(k_,x_,y_,h_,z_,r_) in enumerate(_d['TREES_IN_R']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=r_ if r_ is not None else round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_d=_rp.run_path(P+'blender/patch_gym.py');_o=[shapely.Polygon(q).buffer(0) for q in _d['TREES_OUT']];_n=len(T);T[:]=[q for q in T if not any(o.contains(Point(q['x'],q['y'])) for o in _o)];print('综合体育馆: out',_n-len(T),'in',len(_d['TREES_IN_H']))
for _i,(k_,x_,y_,h_,z_) in enumerate(_d['TREES_IN_H']):k_,_,_v=k_.partition('#');_v=int(_v) if _v else _i%min(2,len(DIM[k_]));T.append(dict(k=k_,x=x_,y=y_,s=round(h_/DIM[k_][_v][1],3),r=round(_i*137.5%360),v=_v,z=round(z_-.05,2),_='foto'))
_rp.run_path(P+'blender/patch_sculpt.py')['trees'](T,open(P+'data/sculpt/accepted.txt').read().split())     # trees moved out of the front of the sculptures
json.dump(T,open(P+'out/lay_trees_src.json','w'),ensure_ascii=False)
json.dump([{k:v for k,v in q.items() if k!='_'} for q in T],open(P+'data/trees.json.tmp','w'),separators=(',',':'));os.replace(P+'data/trees.json.tmp',P+'data/trees.json');print('data/trees.json',os.path.getsize(P+'data/trees.json')//1024,'kB',round(time.time()-T0,1),'s')
