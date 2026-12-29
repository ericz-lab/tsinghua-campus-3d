"""venv python (shapely 2.2, numpy, PIL): cuts the whole campus into non-overlapping ground surfaces -> data/ground2.json
  python3 blender/lay_ground.py [--pic]
Method: painter's algorithm from the top: every surface is placed minus what is already there. Sources: OSM ways (data/campus.json), hand polygons read off research/sat.jpg
(+-1 m), research/ground.md; yards, lawns and groves that OSM lacks are classified from the satellite colours (grey = paved, ochre and smooth = grass, the rest = grove).
Output: levels; layers {kind:[{o,h,m,z,r}]} whole polygons for other scripts (lawn, plant, cover, walk, asphalt, court, pit, ...); water [{o,h,z,t}]; bridges; pits; rocks; inst (covers, gullies, cracks);
tiles {ix_iy:{s:[surfaces: m,z,r,c,v,t],f:[far version],k:[paint],e:[kerb lines],w:[walls],b:[banks]}} triangulated for blender/z_ground.py (200 m tiles)."""
import json,math,os,random,sys,time
import numpy as np,shapely
from shapely.geometry import Polygon,LineString,MultiLineString,Point,box,MultiPolygon
from shapely.ops import unary_union,linemerge,polygonize,substring
from shapely.affinity import rotate,translate,affine_transform
from shapely.strtree import STRtree
from shapely.prepared import prep
from shapely.affinity import scale as affinity_scale
T0=time.time();R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));C=json.load(open(R+'/data/campus.json'));CODE=json.load(open(R+'/ref/ground/ways_surface.json'));rnd=random.Random(7)
say=lambda *a:print(round(time.time()-T0,1),*a,flush=True)
A0=3.3                                                  # the campus grid is turned 3.3 deg counter-clockwise
LEVEL=dict(paving=0.,asphalt=-.012,court=0.,lawn=.06,green=.05,pit=-.03,sundial_slab=.055,stream=-.95,canal=-2.6,pond=-.6,confluence=-3.4,pool=-.25)
EXT=box(-1200,-1700,1500,1700);TS=200;GRID=.001
def polys(g,a=.05):
    if g is None or g.is_empty:return []
    return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>a]
def lines(g):
    if g.is_empty:return []
    if g.geom_type=='LineString':return [g]
    return [q for p in getattr(g,'geoms',[]) for q in lines(p)]
P=lambda *q:Polygon(q).buffer(0)
def Pc(s):return P(*[tuple(map(float,q.split(','))) for q in s.split()])
def LB(q,w,cap='flat',join='mitre'):return LineString(q).buffer(w/2,cap_style=cap,join_style=join,mitre_limit=2,quad_segs=4)
# ------------------------------------------------------------------ painter
S=[];CELL=40;IDX={}
def cells(g):
    a,b,c,d=g.bounds;return [(i,j) for i in range(int(a//CELL),int(c//CELL)+1) for j in range(int(b//CELL),int(d//CELL)+1)]
def placed(g):
    ids={k for c in cells(g) for k in IDX.get(c,())};return [S[k]['g'] for k in ids]
def put(kind,g,m,z=0.,r=A0,c=(0,0),amin=.3,open_=0,clip=EXT):
    """place g minus everything placed before; open_: drop slivers narrower than this"""
    if g.is_empty:return []
    g=shapely.set_precision(g.intersection(clip),GRID);out=[]
    for p in polys(g):
        L=[q for q in placed(p) if q.intersects(p)]
        d=shapely.difference(p,unary_union(L),grid_size=GRID) if L else p
        if open_:d=d.intersection(d.buffer(-open_/2,join_style='mitre').buffer(open_/2*1.02,join_style='mitre'));d=shapely.set_precision(d,GRID)
        for q in polys(d,amin):
            q=shapely.set_precision(q,GRID)
            for q in polys(q,amin):
                S.append(dict(k=kind,m=m,z=z,r=r,c=c,g=q));i=len(S)-1;out.append(q)
                for c_ in cells(q):IDX.setdefault(c_,[]).append(i)
    return out
MARK=[]                                                 # (material, z, geometry) paint lying on a surface
def mark(m,z,*g):MARK.append((m,z,unary_union([q for q in g if not q.is_empty])))
INST=[]
def inst(a,x,y,r=0,z=-.012):INST.append((a,round(x,2),round(y,2),round(r,1),z))
W=C['ways'];tag=lambda w,k:w['tags'].get(k)
def way(i):return next(w['pts'] for w in W if w['id']==i)
def ang(p,q):return math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
# ------------------------------------------------------------------ buildings, gate, passages
BW=lambda w:{'residential':8,'service':5,'cycleway':3.2,'footway':2.4,'path':2}.get(tag(w,'highway'),3)
bld=unary_union([Polygon(o,[i for i in b['inner'] if len(i)>3]).buffer(0) if k==0 else Polygon(o).buffer(0) for b in C['buildings'] for k,o in enumerate(b['outer']) if len(o)>3 and b['id'] not in(80716194,)])
gate2=box(-7.4,-305.6,7.9,-302.4)
passg=unary_union([LB(w['pts'],BW(w)+.6) for w in W if tag(w,'tunnel')=='building_passage'])
bld=bld.difference(passg)
near_gate=lambda b:False
say('buildings')
# ------------------------------------------------------------------ holes: sunken courts whose floors and walls belong to the building modules (frames as in context.frame)
def bframe(i):
    b=next(q for q in C['buildings'] if q['id']==i);q=b['outer'][0];s=c=0
    for a,e in zip(q,q[1:]):l=math.dist(a,e);t=4*math.atan2(e[1]-a[1],e[0]-a[0]);s+=l*math.sin(t);c+=l*math.cos(t)
    A=math.atan2(s,c)/4;cx,cy=b['c'];return lambda x,y:(cx+x*math.cos(A)-y*math.sin(A),cy+x*math.sin(A)+y*math.cos(A))
_l=bframe(852646108);_a=bframe(20710857)
HOLES=[P(*[_l(*p) for p in((-9.7,42.),(-37.5,42.),(-40.6,38.8),(-40.6,14.),(-32.2,14.),(-32.2,5.95),(-11.2,5.95),(-11.2,32.4),(-9.7,32.4))]),      # 李文正馆: west court at -4.15 m (B1 plan ref/z_old/lz_p1.jpg)
  P(*[_a(*p) for p in((-17.4,47.2),(-17.4,21.5),(-7.9,12.),(25.1,12.),(34.6,21.5),(34.6,47.2),(20.95,47.2),(20.95,53.4),(-3.75,53.4),(-3.75,47.2))]),  # 理科楼 amphitheatre, z_sci_west._amp(0)
  rotate(affinity_scale(Point(973,-297).buffer(1,quad_segs=24),23.2,10.8),1.75,origin=(973,-297))]                                                     # museum court, inside the rim wall of z_arts
PATCH=[]                                                   # blender/patch_*.py: corrected places. They may append to HOLES and to PATCH (functions run before everything else, so what they put() wins)
import glob as _g
for f_ in sorted(_g.glob(R+'/blender/patch_*.py')):exec(compile(open(f_).read(),f_,'exec'))
HOLE=unary_union(HOLES)
for h in HOLES:put('hole',h,'g_concrete',0)
FLOOR=put('floor',bld,'g_concrete_smooth',-.012)          # ground under the houses, so an inset wall never shows a hole
for f_ in PATCH:f_()
# ------------------------------------------------------------------ water
hw=[w for w in W if tag(w,'highway') and len(w['pts'])>1 and w['pts'][0]!=w['pts'][-1]]
NW={'清华路':9.6,'新民路':7.6,'学堂路':7.6,'至善路':7.6,'明德路':7.4,'日新路':7,'紫荆路':7.5,'近春路':6.6,'熙春路':6.4,'光华路':8}
def width(w):
    h=tag(w,'highway');n=tag(w,'name') or ''
    if h in('residential','unclassified'):return NW.get(n,6)
    if h=='service':return 5.2 if tag(w,'service')=='parking_aisle' else 4.8
    return {'cycleway':3.2,'footway':2.2,'path':1.5,'steps':2.4,'pedestrian':4,'construction':5,'platform':2}.get(h,2.2)
RIV=[(w['id'],Polygon(w['pts']).buffer(0)) for w in W if tag(w,'natural')=='water' and tag(w,'water')=='river']
river=unary_union([g for _,g in RIV])
ring8=[w for w in W if w['id']==1260420 and len(w['pts'])>20];lotus=sorted([Polygon(w['pts']).buffer(0) for w in ring8],key=lambda g:-g.area);isl=next(Polygon(w['pts']) for w in W if w['id']==84273822)
lotus=lotus[0].difference(isl).difference(P((-318,-243),(-306,-232),(-303,-236),(-315,-247)).buffer(.01) if 0 else Point(0,9e4).buffer(1))
def pond_shape(g,seed=1):                                # natural shore: rounded and slightly wavy
    r_=random.Random(seed);g=g.buffer(2,quad_segs=3).buffer(-4,quad_segs=3).buffer(2,quad_segs=3);o=[]
    for p in polys(g,20):
        def wob(ring):
            q=LineString(ring.coords).segmentize(2.6).coords[:-1];f=[r_.uniform(0,6.28) for _ in range(3)];n=len(q);z=[]
            for i,(x,y) in enumerate(q):
                a,b=q[i-1],q[(i+1)%n];d=math.dist(a,b) or 1;k=.38*math.sin(i*.9+f[0])+.3*math.sin(i*.37+f[1])+r_.uniform(-.16,.16);z.append((x+(b[1]-a[1])/d*k,y-(b[0]-a[0])/d*k))
            return z
        o.append(Polygon(wob(p.exterior),[wob(h) for h in p.interiors]).buffer(0))
    return unary_union(o)
WATER=[];BANK=[]                                         # WATER: (geometry, z, kind)
# bridges: every way tagged bridge that meets water; the deck is an ordinary road surface, z_ground adds the slab below it
BR=[]
allw=unary_union([river,lotus]+[Polygon(w['pts']).buffer(0) for w in W if tag(w,'natural')=='water' and tag(w,'water')=='pond'])
for w in hw:
    if tag(w,'bridge')!='yes':continue
    q=w['pts'];l=LineString(q);h=tag(w,'highway');n=tag(w,'name') or '';wd={972781950:10.2,972781954:3.6,972781958:3.6}.get(w['id'],width(w)+(.8 if h in('residential','service') else .3))
    e=1.2;a,b=q[0],q[1];c,d=q[-2],q[-1];k1=e/math.dist(a,b);k2=e/math.dist(c,d);q=[(a[0]-(b[0]-a[0])*k1,a[1]-(b[1]-a[1])*k1)]+q[1:-1]+[(d[0]+(d[0]-c[0])*k2,d[1]+(d[1]-c[1])*k2)]
    g=LB(q,wd)
    if g.intersects(allw):BR.append(dict(id=w['id'],name=n,h=h,w=wd,q=q,g=g))
decks=unary_union([b['g'] for b in BR])
for b in BR:
    v,h=b['name'],b['h'];m,k='g_concrete','walk'
    if v in('莲桥','望桥'):m='g_slab_rose'
    elif v in('清华路','至善路','近春路'):m,k='g_asphalt','asphalt'
    elif h in('residential','service'):m,k=('g_concrete','asphalt') if b['id'] not in(972781950,) else ('g_asphalt_old','asphalt')
    elif h=='footway':m='g_brick_grey'
    put('bridge',b['g'],m,-.012 if k=='asphalt' else 0,ang(b['q'][0],b['q'][-1]),b['q'][0])
gate_reach=box(-33,-345,166,-300);south=next(g for i,g in RIV if i==993288489);stream0=south.intersection(gate_reach)
hall_road=unary_union([LB(w['pts'],9.6,'round') for w in hw if tag(w,'name')=='清华路'])
def natural(g,z,kind,inn,out,seed,avoid=None):
    """water with sloping earth banks"""
    wa=pond_shape(g.buffer(-inn),seed).difference(decks.buffer(.05)) if kind!='stream' else pond_shape(g.buffer(-inn),seed);o=g.buffer(out,quad_segs=3).simplify(.2)
    if avoid is not None:o=o.difference(avoid)
    for p in polys(wa,3):WATER.append((p,z,kind))
    BANK.append((o,wa,z))
    return o
b1=natural(stream0,LEVEL['stream'],'stream',.9,2.6,3,unary_union([hall_road.buffer(3.2),bld.buffer(1)]))
b2=natural(lotus,LEVEL['pond'],'lotus',.7,.7,5);smq=Polygon(way(659826163)).buffer(0);b3=natural(smq,LEVEL['pond']+.05,'shuimu',.5,.6,8)
b4=[natural(Polygon(way(i)).buffer(0),LEVEL['pond'],'pond',.4,.5,i%97) for i in(1059173089,1150459877,1337334012)]
for i,g in RIV:
    g=g.difference(gate_reach) if i==993288489 else g
    if i==1378013040:g=g                                 # confluence: concrete walls about 4 m
    z=LEVEL['confluence'] if i in(1378013040,) else LEVEL['canal']
    for p in polys(g.buffer(0).intersection(EXT),2):WATER.append((p,z,'conc' if i in(1378013040,1378013041) else 'canal'))
for f_ in globals().get('PATCH_WATER',[]):f_()              # patch files may put their own water edge in place of a generated one (水木清华)
for g,z,k in WATER:put('water',g,'water',z,0)
bz=unary_union([b1,b2,b3]+b4);bankz=bz.difference(unary_union([g for g,_,_ in WATER]))
BANKP=put('bank',bankz,'g_lawn',.05)
say('water',len(WATER),len(BR))
# swimming pools of 西湖
for i in(84100885,84273826):
    g=Polygon(way(i)).buffer(-1.0,join_style='mitre');put('pool',g,'gr_pool',LEVEL['pool']);WATER.append((g,LEVEL['pool'],'pool'));put('paving',g.buffer(.45,join_style='mitre'),'g_granite',.0)
put('paving',unary_union([Polygon(way(i)).buffer(5.5,join_style='mitre') for i in(84100885,84273826)]).difference(river),'g_slab_rose')
# ------------------------------------------------------------------ old quad (research/ground.md section 1, satellite)
WE=[(-23.3,-57.5),(-22.6,-100),(-19.5,-130),(-18.2,-150),(-15.5,-172),(-11.5,-184.3)];EE=[(25.5,-55),(30.8,-80),(33.5,-100),(36.8,-130),(39.6,-150),(41.5,-172),(41.5,-179.8)]   # grass edges on the satellite: the sophora trunks stand on them
LAWN=P(*WE[::-1],*EE,(38,-182.5),(18.7,-185.5),(-3.2,-186))
QA=4.3                                                   # turn of the south edge
sx,sy=12.6,-184.9
def loc(x,y,a=QA,o=(sx,sy)):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return (o[0]+x*c-y*s,o[1]+x*s+y*c)
sl=lambda a,b,c,d:P(*[loc(x,y) for x,y in((a,c),(b,c),(b,d),(a,d))])
# the south line is taken perpendicular to the axis; the slab is cut 1.5 m north of the dial and steps down 5 cm to the yard (seats/official_sundial_view.jpg)
SLAB=sl(-2.59,2.59,-.73,1.54);put('floor',SLAB,'g_granite_pink',.0,QA)
lawn_=LAWN.difference(sl(-2.6,2.6,-9,1.55))                  # the platform reaches the yard: no grass south of it
hall_steps=P((-6.4,-38.4),(11.6,-37.4),(10.9,-19.5),(-7,-20.5))
put('floor',hall_steps,'g_concrete_smooth',-.012)
BED=P((-13.3,-184.2),(-11.5,-184.35),(-8.1,-185.1),(-8.3,-186.4),(-11.6,-186.9),(-13.5,-186.6))   # kerbed corner bed with the big sophora (lawn_south_plaza.jpg)
put('plant',BED,'g_soil',.05)
put('lawn',lawn_,'g_lawn',.06,QA)
# trunks in the yard south of the lawn: bases of the long shadows on the satellite
YT=[(3,-199.2),(8,-199.4),(12.4,-198),(21,-198.6),(28.6,-198.2),(38,-194.6),(33.4,-189.5),(24.2,-190.6)]
PITS=[]
def pit(x,y,r,a=1.2,frame='g_granite'):
    PITS.append((round(x,2),round(y,2),r,a));f=rotate(box(x-a/2-.1,y-a/2-.1,x+a/2+.1,y+a/2+.1),r,(x,y));put('pit',rotate(box(x-a/2,y-a/2,x+a/2,y+a/2),r,(x,y)),'g_soil',LEVEL['pit'],r);put('pitframe',f,frame,.0,r)
for x,y in YT:pit(x,y,QA,1.5)
SQ=P((-37,-36),(-7,-38.2),(11.6,-37.3),(28,-33),(36.5,-32.5),(38.5,-56),(25.5,-55),(-23.3,-57.5),(-37,-58.3))
put('paving',SQ,'g_slab_hall',0,3.1)                                      # polished stone slabs with fine joints (aud13)
YARD=P((-13.5,-185),(-11.5,-184.3),(-3.2,-186),(18.7,-185.5),(38,-182.5),(41.5,-179.8),(50.1,-180.5),(49.9,-193.7),(45.4,-199.5),(-2.2,-202.6),(-13,-200))
# lawn_south_plaza.jpg, measured with the camera at (0,-203,1.6): a pale stone band from the lawn's SW corner to the south-east, a second one from it to the lawn edge;
# grey-brown pavers north of it (also at the sundial), poured concrete with expansion joints and one long crack south of it
BA=[(-13.2,-184.9),(-8.08,-187.6),(-4.99,-189.98),(-1.99,-192.15),(.04,-193.45),(3.72,-195.1),(21,-202.9)];BB=[(.04,-193.45),(1.94,-190.1),(4.3,-185.6)]
put('paving',unary_union([LB(BA,.42),LB(BB,.42)]).intersection(YARD),'g_granite',0,-30)
CONC=P(*BA,(21,-204),(-14,-204),(-14,-186)).intersection(YARD);put('paving',CONC,'g_concrete_smooth',0,QA)
mark('gr_joint',.004,LB([(.04,-193.6),(-2.97,-196.8),(-3.62,-197.5),(-7.4,-201.6)],.012),LB([(-3.61,-197.6),(-1.53,-199.4),(1.6,-202.2)],.011),
  LB([(-2.82,-197.0),(-2.3,-197.2),(-1.9,-197.75),(-1.03,-198.24),(-.75,-198.6),(-.24,-199.1),(.21,-199.3),(.9,-199.9),(1.3,-200.8),(1.9,-201.2)],.007,join='bevel'))
put('paving',YARD,'g_brick_dark',0,QA)
offW=lambda d:[(x-d,y) for x,y in WE]
put('paving',P(*offW(0),*offW(.62)[::-1]),'g_brick_red',0,93.6)                       # brick strip laid lengthwise outside the kerb (aud11)
put('asphalt',P(*offW(.6),*offW(6.2)[::-1]),'g_asphalt_old',-.012,93.6)
put('asphalt',P((25.5,-55),(38.5,-56),(39.5,-78),(41,-100),(43.5,-130),(46.6,-155),(48.5,-172),(50.2,-181),*EE[::-1][:-1]),'g_asphalt_old',-.012,95)
put('asphalt',P((50.2,-181),(43.5,-180.5),(46,-185),(49.8,-196),(54,-206),(57,-213),(58,-217),(80,-216),(81.5,-235.5),(60,-236.6),(58.6,-216.5),(71,-216.4),(71.2,-207.5),(62,-206.5),(56,-200.5),(52.6,-190)),'g_asphalt_old',-.012,3)
put('asphalt',P((57.2,-216.6),(71,-216.4),(80.5,-209),(81.5,-235.5),(60,-236.6)),'g_asphalt_old',-.012,3)
for i in range(4):mark('g_paint_white',-.006,LB([(61.5+2.6*i,-215.6),(61.8+2.6*i,-210.6)],.1))
AVE=LineString([(-6.5,-200),(-3.9,-206),(-2.2,-246.7),(-1.2,-270),(-.6,-283)]);put('paving',AVE.buffer(3.6,cap_style='flat'),'g_concrete',0,93)
# 二校门: plaza north of the gate, forecourt with the yellow lattice, two crossings (satellite t2, gate00, gate03)
put('paving',P((-14.6,-280),(-9.5,-279),(4,-279),(5.4,-286),(6.8,-298),(9.8,-305),(9.4,-305.6),(-11.2,-306.6),(-11.4,-300),(-12.6,-290)),'g_concrete',0,3)
FC=P((-11.4,-305.6),(6.6,-304.6),(11.2,-304.6),(11.4,-320.2),(-10.8,-321.2),(-14.2,-321.4),(-14,-309));put('asphalt',FC,'g_asphalt',-.012,3)
LAT=P((-9.4,-308.6),(8.4,-307.9),(6.4,-318.2),(-9.2,-319.2));g=[]
for k in range(-16,17):
    for a in(48,138):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a));ox,oy=-1.5-s*k*1.9,-314.5+c*k*1.9;g.append(LineString([(ox-c*30,oy-s*30),(ox+c*30,oy+s*30)]).buffer(.055,cap_style='flat'))
mark('g_paint_lattice',-.007,unary_union(g).intersection(LAT),LAT.boundary.buffer(.055,join_style='mitre'))
def zebra(x,y,a,rw=9,L=4.,bar=.45,gap=.6,z=-.007):
    """crossing of a road whose direction is a (deg): bars run along the road"""
    n=int((rw-.4+gap)//(bar+gap));w=n*bar+(n-1)*gap;g=[box(-L/2,-w/2+i*(bar+gap),L/2,-w/2+i*(bar+gap)+bar) for i in range(n)];mark('g_paint_white',z,translate(rotate(unary_union(g),a,(0,0)),x,y));ZEB.append((x,y,a,rw))
ZEB=[]
zebra(-11.9,-315.2,3,11,3.8);zebra(8.9,-310.3,3,9.5,4)
zebra(119.7,-302.6,2.5,9.6,4)
say('quad')
#@@REQ1 places that other reviewers checked against photos (flows/req_A.md)
XM=P((683,-697),(722,-697),(722,-674),(683,-674));put('asphalt',XM,'g_asphalt',-.012)                                     # crossing south of the mall: one open asphalt area (清華大學液晶大樓.jpg)
put('asphalt',P((704,-690),(717,-690),(718.6,-816),(705.6,-816)),'g_asphalt',-.012)                                       # main gate drive, asphalt
for k in range(38):put('paving',P((696.8,-698.-3.1*k),(703.6,-698.-3.1*k),(703.6,-698.3-3.1*k),(696.8,-698.3-3.1*k)),'g_granite',0,0,amin=.1)
put('paving',P((696.8,-697),(703.7,-697),(705.3,-816),(698.4,-816)),'g_brick_brown',0,1)                                  # its west walk: red-brown brick in 3 m fields between pale strips
put('paving',P((511,205),(521.4,205),(521.4,236),(511,236)),'g_slab_old',0,2);put('asphalt',P((521.4,228.6),(571.1,228.6),(571.1,242),(521.4,242)),'g_asphalt_old',-.012);put('asphalt',P((521.4,199),(571.1,199),(571.1,210.4),(521.4,210.4)),'g_asphalt_old',-.012)
put('paving',P((571.1,199),(583,199),(583,242),(571.1,242)),'g_slab_old',0,2);put('floor',P((521.4,210.4),(571.1,210.4),(571.1,228.6),(521.4,228.6)),'g_concrete_smooth',-.012)      # raised rose garden of z_sports on top
put('paving',P((-148,372),(-146,326),(-140.4,326),(-142.4,372)),'g_slab_old',0,2.5);put('paving',P((-142.4,372),(-140.4,326),(-131,326),(-132.6,372)),'g_brick_grey',0,2.5)          # 观畴园 forecourt and bike strip
put('lawn',P((75,186),(97,186),(140,190),(140,248),(118,254),(75,256)),'g_lawn',.05)                                       # 情人坡; the mound is a mesh of z_ground
lane=LineString([(512,697),(632,703)]);put('asphalt',lane.buffer(3.2,cap_style='flat'),'g_asphalt',-.012,2.9);put('paving',translate(lane,-.2,4.1).buffer(.9,cap_style='flat'),'g_brick_red',0,2.9)                     # lane between the ball courts (2021年清華大學女生節.jpg)
mark('g_paint_yellow' if 0 else 'g_paint_lattice',-.007,*[substring(lane,d,d+2).buffer(.06,cap_style='flat') for d in range(2,118,6)])
put('paving',P((612,392),(634,392),(634,414),(612,414)),'g_brick_red',0,A0)                                                   # round the planter before the natatorium
#@@AXIS main building square and mall (satellite a2, a5; photo 清華大學主樓前廣場)
ax=(690.9,-300);D=lambda r,n=20:Point(*ax).buffer(r,quad_segs=n)
half=box(660,-330,720,-300.3)
put('paving',D(14.6).intersection(half),'g_slab_plaza',0,1.6,ax);put('paving',D(14.9).intersection(half),'g_granite_dark',0,0);put('paving',D(17.8).intersection(half),'g_slab_axis',0,1.6,ax)
g=[LineString([(ax[0]+14.95*math.cos(t),ax[1]+14.95*math.sin(t)),(ax[0]+17.7*math.cos(t),ax[1]+17.7*math.sin(t))]).buffer(.15,cap_style='flat') for t in [math.radians(-6-168*i/18) for i in range(19)]];mark('g_granite_dark',.004,*g)
LAX=P((631,-301.6),(674,-301.4),(675.4,-308.6),(679.8,-316.4),(680.1,-355),(669,-355.2),(655,-349),(644,-335),(635.8,-319))
LBX=P((707.8,-300.2),(750,-298.8),(750.2,-309.6),(746,-326),(736.6,-339.8),(724.8,-351),(715.4,-354.8),(705.7,-355),(705.2,-317),(707.3,-308.6))
LMX=P((686.6,-318),(698.1,-317.7),(699,-355),(686.8,-355))
for g in(LAX,LBX,LMX):put('lawn',g,'g_lawn_dark',.07,1.6)
for x_ in(655,720.5):                                      # two round planters with trees and the curved terraces outside them
    e=affinity_scale(Point(x_,-257.5).buffer(1,quad_segs=12),8.2,11.);put('plant',e,'g_litter',.05);put('paving',e.buffer(.35),'g_granite',0)
put('paving',P((652.5,-238),(648,-243),(640,-249.5),(633.4,-259.5),(632.6,-262),(643.4,-265),(646,-256),(653,-243)),'g_slab_granite',0,1.6);put('paving',P((722.5,-237),(728,-240.5),(736,-247),(743,-256),(743.6,-257.6),(731.6,-261),(729.4,-251),(722,-240)),'g_slab_granite',0,1.6)
put('paving',P((664,-236),(711.6,-235.4),(711.8,-258.6),(664.2,-260)),'g_slab_granite',0,1.6)
strip=lambda g,w,m,z=0:put('paving',g.buffer(w,join_style='mitre'),m,z)
strip(LMX,.28,'g_granite_dark')
put('paving',P((680,-315),(687,-315),(687.3,-355.6),(679.8,-355.6)),'g_slab_plaza',0,1.6,(680,-315));put('paving',P((697.6,-315),(706,-315),(706.2,-355.6),(698.6,-355.6)),'g_slab_plaza',0,1.6,(697.8,-315))
put('paving',P((645.5,-238),(733.9,-236),(734.2,-300),(645.5,-301.7)),'g_slab_plaza',0,1.6,(645.5,-300))
put('paving',Polygon(way(81813448)).difference(P((610,-262),(645.5,-262),(645.5,-300),(610,-300))).difference(P((734,-260),(770,-260),(770,-298),(734,-298))),'g_slab_axis',0,1.6)
put('paving',P((617,-298.5),(645.5,-298),(645.5,-301.8),(631,-302),(620,-302)),'g_slab_axis',0,1.6);put('paving',P((734,-296.2),(760,-295.6),(760,-299),(734,-300.4)),'g_slab_axis',0,1.6)
put('asphalt',P((620,-262),(637,-262),(645.5,-258),(645.5,-298.2),(617,-298.6)),'g_asphalt',-.012);put('asphalt',P((734,-257),(746,-260),(758,-258),(760,-295.6),(734,-296.4)),'g_asphalt',-.012)
put('paving',LAX.buffer(5.6).difference(box(676,-400,800,-290)),'g_brick_dark',0,1.6);put('paving',LBX.buffer(5.6).difference(box(600,-400,705,-290)),'g_brick_dark',0,1.6)
put('paving',P((664,-354.5),(722,-354.5),(722,-364.6),(662,-364.6)),'g_slab_plaza',0,1.6)
put('paving',P((680.2,-366),(680.8,-366),(681.6,-415),(681,-415)),'g_brick_red',0,91);put('paving',P((707.2,-366),(707.8,-366),(708.2,-415),(707.6,-415)),'g_brick_red',0,91);put('paving',P((680.8,-366),(681.05,-366),(681.85,-415),(681.6,-415)),'g_granite',0,91);put('paving',P((706.95,-366),(707.2,-366),(707.6,-415),(707.35,-415)),'g_granite',0,91);put('lawn',P((681,-366),(707.4,-366),(707.8,-415),(681.8,-415)),'g_lawn_dark',.05);put('paving',P((672,-364),(716,-364),(717,-430.5),(674,-430.5)),'g_slab_plaza',0,1.6)
MA=P((684.6,-430.8),(706.2,-430.8),(708.4,-508.4),(685.9,-508.4));MB=P((688,-564.6),(711.5,-563.8),(714.6,-673.4),(691.8,-674.8))
for g in(MA,MB):put('lawn',g,'g_lawn_dark',.07,1.4)
fb=P((692.4,-529),(706.6,-529),(706.9,-543.6),(692.8,-543.6));put('floor',fb,'g_granite_dark',.0,1.4)
cxf=lambda y:699.6+(-536-y)*.02
for a,b in((-517,-528.9),(-543.7,-556.6)):                 # path to the fountain: dark kerb strips, pale slabs, middle field of brick and dark cross bars (清華主樓前旱噴泉)
    x=cxf((a+b)/2);y=max(a,b);i=0
    while y>min(a,b)+.2:
        h=[.35,.45][i%2];m=['g_brick_red','g_granite'][i%2];put('paving',box(x-.7,max(y-h,min(a,b)),x+.7,y),m,0,0,amin=.02);y-=h;i+=1
    put('paving',box(x-1.85,min(a,b),x+1.85,max(a,b)),'g_slab_axis',0,0);put('paving',box(x-2.1,min(a,b),x+2.1,max(a,b)),'g_granite_dark',0,0,amin=.02)
put('paving',box(687.5,-537.6,711.5,-534.8),'g_slab_axis',0,0);strip(fb,1.5,'g_slab_axis')
put('lawn',P((688,-518),(710.6,-517.4),(711.6,-556.2),(689.2,-556.8)),'g_lawn_dark',.07)
put('paving',P((684,-508),(710.5,-508),(713,-565),(686.6,-565.4)),'g_slab_axis',0,1.4);put('paving',P((690,-674.6),(716,-673.2),(717,-679),(690,-679)),'g_slab_axis',0,1.4)
def side(d0,d1):                                          # tree-lined walks either side of the mall
    f=lambda y:(-364-y)*.024
    return unary_union([P((681-d1+f(-364),-364),(681-d0+f(-364),-364),(681-d0+f(-676),-676),(681-d1+f(-676),-676)),P((708+d0+f(-364),-364),(708+d1+f(-364),-364),(708+d1+f(-676),-676),(708+d0+f(-676),-676))])
put('paving',side(1.2,4.4),'g_brick_brown',0,91.4);put('plant',side(4.4,7.6),'g_litter',.05);put('paving',side(7.6,11.6),'g_brick_brown',0,91.4)
put('lawn',P((705,-829-6.4),(705,-829+6.4),(712,-829+6.4),(712,-829-6.4)).intersection(Point(709,-829).buffer(6.4)) if 0 else Point(708.8,-828.8).buffer(6.4,quad_segs=10),'g_lawn_dark',.07);put('paving',Point(708.8,-828.8).buffer(9.2,quad_segs=10),'g_slab_granite',0);put('paving',Point(708.8,-828.8).buffer(12.5,quad_segs=10),'g_brick_red',0)
# 新清华学堂 square
XQ=P((347,-219),(370,-219),(371,-203),(380,-203),(388,-227),(391.5,-245),(396,-258),(398,-279),(347,-283))   # pale granite laid in fine north-south stripes, no grid
XT=P((334,-222),(347,-221),(347,-283),(334,-283));XW=P((311.5,-229),(334.5,-229),(336,-283),(311.5,-283))    # tan strip with the flag poles; grey terrace with pale cross bands
bands=unary_union([box(347+4.6*i,-290,347+4.6*i+1.1,-195) for i in range(12)]);put('paving',XQ.intersection(rotate(bands,1.7,(347,-250))),'g_slab_axis',0,1.7);put('paving',XQ,'g_slab_granite',0,1.7);put('paving',XT,'g_slab_axis',0,1.7)
put('paving',XW.intersection(unary_union([LB([(311,y),(337,y+.7)],.75) for y in(-234.4,-246.6,-258.8,-270.6)])),'g_slab_granite',0,1.7);put('paving',XW,'g_concrete_slab',0,1.7)
# library forecourt
put('paving',Polygon(way(1378022599)).buffer(0),'g_slab_rose',0,4);put('paving',P((-8,60),(28,62),(52,82),(47,103),(25,104),(-4,100)),'g_brick_dark',0,4)
put('paving',P((28,86),(52,82),(62,84),(64,98),(58.5,111),(47,117),(30,112)),'g_brick_dark',0,4)                    # paved right up to the big stair (lib00, lib15)
#@@SPORT sports grounds, read off the satellite crops (+-1 m)
class F:
    """local frame: x across, y along the length, centre c, turned a"""
    def __init__(s,x,y,a):s.c=(x,y);s.a=a
    def __call__(s,g):return translate(rotate(g,s.a,(0,0)),*s.c)
LW=.06                                                    # painted lines a little wider than real so that they survive in the texture-free paint
def seg(*q,w=LW):return LineString(q).buffer(w/2,cap_style='square',join_style='mitre')
def ring(g,w=LW):return g.boundary.buffer(w/2,join_style='mitre',quad_segs=6)
def rc(w,l,x=0,y=0):return box(x-w/2,y-l/2,x+w/2,y+l/2)
def arcl(x,y,r,a,b,w=LW,n=20):return LineString([(x+r*math.cos(math.radians(a+(b-a)*i/n)),y+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]).buffer(w/2,cap_style='flat')
def bball(f,m,key='g_court_red',half=0,w=15,l=28,z=.0,line='g_paint_white',keys=True,circ=None):
    k=w/15;L=[] if half else [ring(rc(w,l)),seg((-w/2,0),(w/2,0)),ring(Point(0,0).buffer(1.8,quad_segs=8))]
    if circ and not half:put('court',f(Point(0,0).buffer(1.77,quad_segs=8)),circ,z,f.a)
    for s in((half,) if half else (1,-1)):
        e=l/2
        if keys:put('court',f(rc(4.84,5.74,0,s*(e-2.9))),key,z,f.a)
        L+=[ring(rc(4.9,5.8,0,s*(e-2.9))),arcl(0,s*(e-5.8),1.8,180 if s>0 else 0,360 if s>0 else 180),seg((-6.6*k,s*e),(-6.6*k,s*(e-3))),seg((6.6*k,s*e),(6.6*k,s*(e-3)))]
        r=6.75;t=math.degrees(math.asin(min(1,1.42/r)));L.append(arcl(0,s*(e-1.575),r*k,(180+t if s>0 else t),(360-t if s>0 else 180-t)))
    mark(line,z+.005,f(unary_union(L)))
    if not half:put('court',f(rc(w,l)),m,z,f.a)
def tennis(f,m,z=0.):
    a,b=10.97,23.77;mark('g_paint_white',z+.005,f(unary_union([ring(rc(a,b)),seg((-4.115,-b/2),(-4.115,b/2)),seg((4.115,-b/2),(4.115,b/2)),seg((-4.115,6.4),(4.115,6.4)),seg((-4.115,-6.4),(4.115,-6.4)),seg((0,-6.4),(0,6.4))])));put('court',f(rc(a+.5,b+.5)),m,z,f.a)
def volley(f,m,z=0.):mark('g_paint_white',z+.005,f(unary_union([ring(rc(9,18)),seg((-4.5,0),(4.5,0)),seg((-4.5,3),(4.5,3)),seg((-4.5,-3),(4.5,-3))])));put('court',f(rc(9.4,18.9)),m,z,f.a)
def soccer(f,w,l,z=0.,line='g_paint_white',big=True,lw=.12):
    L=[ring(rc(w,l),lw),seg((-w/2,0),(w/2,0),w=lw),ring(Point(0,0).buffer(9.15 if big else 3,quad_segs=10),lw)]
    for s in(1,-1):
        if big:
            L+=[ring(rc(40.3,16.5,0,s*(l/2-8.25)),lw),ring(rc(18.3,5.5,0,s*(l/2-2.75)),lw),arcl(0,s*(l/2-11),9.15,(217 if s>0 else 37),(323 if s>0 else 143),lw)]
        else:L+=[arcl(0,s*l/2,min(6,w*.36),180 if s>0 else 0,360 if s>0 else 180,lw)]
    mark(line,z+.005,f(unary_union(L)))
def turf(f,w,l,n,z=0.,across=True,m=('g_turf','g_turf_light')):
    """n mown stripes across the length"""
    for i in range(n):put('court',f(box(-w/2,-l/2+l*i/n,w/2,-l/2+l*(i+1)/n)),m[i%2],z,f.a)
def oval(r,half=42.195,n=16):return LineString([(0,-half),(0,half)]).buffer(r,quad_segs=n)
def track(f,m,lanes,r=36.5,half=42.195,z=0.,line='g_paint_white',base=True,clip=None):
    cl=(lambda g:g.intersection(clip)) if clip is not None else (lambda g:g)
    mark(line,z+.005,cl(f(unary_union([oval(r+1.22*i,half).boundary.buffer(.03) for i in range(lanes+1)]))))
    if base:put('court',cl(f(oval(r+1.22*lanes+.3,half).difference(oval(r,half)))),m,z,f.a)
# 西大操场 (renewed 2025)
f=F(-176.4,150,3.35);turf(f,68.4,105.4,21);soccer(f,62,100)
leaf=lambda s:unary_union([box(0,0,5.6,5.5),box(5.6,-11.5,11,11.5),Point(5.6,5.5).buffer(5.6,quad_segs=8).intersection(box(0,5.5,5.7,12)),Point(5.6,-5.5).buffer(5.6,quad_segs=8).intersection(box(0,-12,5.7,-5.4))])
def at(g,x,y,a=0):return translate(rotate(g,a,(0,0)),x,y)
top=at(leaf(1),-19.6,64.4);put('court',f(top.intersection(box(-40,64.4,40,90))),'gr_mint',0,3);put('court',f(top),'gr_salmon',0,3)
band=lambda a,b,r0,r1,c:P(*[(c[0]+r1*math.cos(math.radians(a+(b-a)*i/12)),c[1]+r1*math.sin(math.radians(a+(b-a)*i/12))) for i in range(13)],*[(c[0]+r0*math.cos(math.radians(b+(a-b)*i/12)),c[1]+r0*math.sin(math.radians(b+(a-b)*i/12))) for i in range(13)])
put('court',f(band(52,84,28,34.6,(-1,43))),'gr_salmon',0,3);put('court',f(band(18,52,30,34.6,(-1,43))),'gr_mint',0,3);put('court',f(Point(-4,71).buffer(9,quad_segs=10)),'g_track_slate',0,3)
bot=rotate(top,180,(0,0));put('court',f(bot.intersection(box(-40,-90,40,-64.4))),'gr_mint',0,3);put('court',f(bot),'gr_salmon',0,3);put('court',f(band(232,264,28,34.6,(1,-43))),'gr_salmon',0,3);put('court',f(band(198,232,30,34.6,(1,-43))),'gr_mint',0,3)
put('court',f(oval(36.5).difference(rc(68.4,105.4))),'gr_violet',0,3)
track(f,'g_track_purple',6);mark('g_paint_white',.005,*[f(seg((-44.6-1.22*i,-66),(-44.6-1.22*i,70))) for i in range(3)],f(seg((-47.1,56),(-36.6,56))),f(seg((-47.1,-44),(-36.6,-44))))
wf=Polygon(way(32954848)).buffer(-.6,join_style='mitre');put('court',wf.intersection(P((-232,212),(-206,216),(-186,232),(-186,242),(-232,242))),'gr_mint',0,3);put('court',wf,'g_track_blue',0,3)
# 东大操场
f=F(669.8,224.6,2.4);inf=f(rc(69.4,110).buffer(-9,join_style='mitre').buffer(9,quad_segs=6)).intersection(f(oval(36.4)).buffer(3));put('court',inf,'g_lawn_dry',.0,2.4);soccer(f,62,98)
for sx_ in(-1,1):put('court',f(at(Point(0,0).buffer(8.5,quad_segs=8).intersection(box(-9,-6,9,3)),sx_*13,-60.5)),'g_lawn_dry',0,2.4)
track(f,'g_track_red',8);put('court',f(oval(46.6)),'g_track_red',0,2.4)
put('court',P((614,147),(633.6,147.6),(712.5,151.6),(721.8,152.2),(721.5,301.6),(709.6,301.2),(627,297.2),(612.6,297)).union(f(oval(46))),'g_track_red',0,2.4)
for i in(1442584539,1442584540,1442584541):
    q=way(i);g=LB(q,1.3);put('court',g,'gr_maroon',0,ang(*q[:2]));mark('g_paint_white',.005,ring(g))
ef=Polygon(way(32954674)).union(P((602,133),(728,136),(728,318),(600,318)));put('court',ef,'g_track_slate',0,2.4)
# 紫荆操场: red rectangle
f=F(432.2,691.5,3.45);turf(f,79.2,147.8,29);soccer(f,67.8,104.6)
zf=Polygon(way(32954864)).buffer(-.7,join_style='mitre');g=[ring(rc(79.2+2*(1.6+1.22*i),147.8+2*(2+1.22*i)).buffer(-8-1.2*i,join_style='mitre').buffer(8+1.2*i,quad_segs=14),.06) for i in range(6)];mark('g_paint_white',.005,f(unary_union(g)).intersection(zf));put('court',zf,'g_track_red',0,3.45)
# 紫荆篮球场 3x2, pink pad
for i in range(3):
    for j in range(2):
        q=F(516.4+19.1*i+(1.9 if j==0 else 0),642.8+32.4*j+i*1.1,3.4);bball(q,'g_court_blue','g_court_light',circ='g_court_light');put('court',q(rc(15.4,28.4)),'g_court_blue',0,3.4)
put('court',P((566,677.2),(583.4,678),(582.6,692.4),(566,691.2)),'gr_salmon',0,3.4);put('court',P((508.2,623.6),(563.8,626.4),(565.6,663.4),(585,664.4),(583.8,694.4),(507.6,691)),'g_court_light',0,3.4)
# 紫荆网球场: two rows of eight, the last pair without a fence between
for y0,X in((771.6,(508.7,526.2,544.2,562,579.8,597.8,613.2,623.4)),(737.6,(510.8,528.8,546.6,564.4,582.2,600,615.8,625.6))):
    for i,x in enumerate(X):tennis(F(x,y0+(x-509)*.055,3.2) if y0>750 else F(x,y0+(x-511)*.055,3.2),'g_court_grey')
put('court',P((501,721.5),(632.5,727.6),(630.4,797.6),(500,790)),'gr_olive',0,3.2)
g=P((512,703.6),(628,708.2),(636,714),(636.4,720),(633.6,726.6),(512,720.4));put('court',g.intersection(P((512,712.5),(626,717.6),(626,730),(512,730))),'gr_mint',0,3);put('court',g,'g_court_red',0,3)
put('court',P((641.6,739.8),(665,741.2),(664,782.6),(641,782)),'g_turf',0,2.6);put('court',P((644.8,716.4),(681.6,717.8),(681.2,740.8),(641.6,739.8)),'g_turf_light',0,2.6);soccer(F(652.6,761,2.6),20.5,39,big=False);soccer(F(663,728.4,92.6),20.5,34,big=False)
put('court',P((588,675),(634,678),(633.4,697),(586.6,694.6)),'gr_olive',0,3)
# 东操 west courts
for x in(525.3,537.2,548.9,561):volley(F(x,299.9+(x-525)*.05,3.3),'gr_lilac')
for x in(533.6,549.7,566):bball(F(x,268.6+(x-533)*.05,3.3),'gr_pink','gr_maroon',circ='gr_maroon')
for x in(535.4,551.4,567.6):
    q=F(x,241.6+(x-535)*.05,3.3);put('court',q(rc(4.84,5.7,0,2.9)),'gr_maroon',0,3.3);put('court',q(Point(0,3).buffer(6.6,quad_segs=8).intersection(box(-7,0,7,12)).union(box(-6.6,0,6.6,3))),'gr_pink',0,3.3)
for x in(538.4,554.2,570.4):
    q=F(x,195.6+(x-538)*.05,3.3);put('court',q(rc(4.84,5.7,0,-2.9)),'gr_maroon',0,3.3);put('court',q(Point(0,-3).buffer(6.6,quad_segs=8).intersection(box(-7,-12,7,0)).union(box(-6.6,-3,6.6,0))),'gr_pink',0,3.3)
for x in(538.6,555,571.4):bball(F(x,166.4+(x-538)*.05,3.3),'gr_pink','gr_maroon',circ='gr_maroon')
for x in(537.9,550,561.9,574.3):volley(F(x,135+(x-538)*.05,3.3),'gr_lilac')
put('court',P((520,287),(574,290.4),(572.6,312.6),(519.4,309.8)),'gr_maroon',0,3.3);put('court',P((524,240),(576.6,243.4),(574.4,291),(521.4,287.6)),'gr_maroon',0,3.3);put('court',P((531.6,124.4),(583.6,127),(580.6,199.4),(528.6,196)),'gr_maroon',0,3.3)
# six courts north of 东操
for i in range(6):q=F(623.6+16.8*i,355.2+.85*i,2.9);bball(q,'g_court_green','g_court_red',circ='g_court_red');put('court',q(rc(15,31)),'g_court_green',0,2.9)
put('court',P((614,336),(717,341.4),(715.6,376),(613,371)),'g_court_red',0,2.9)
# 东棒垒球场
h=(769.4,319.4);BB=P((764.6,265.4),(817.8,266.6),(817.4,327),(764.4,327));put('court',Point(*h).buffer(4.8,quad_segs=10).intersection(BB),'g_track_red',0);mark('g_paint_white',.005,LB([h,(814.4,321)],.1),LB([h,(772,265.6)],.1),ring(Point(779.1,310.2).buffer(2.6),.1))
put('court',Point(779.1,310.2).buffer(17,quad_segs=12).intersection(P((770,319.6),(815,321),(815,260),(772,260))),'gr_clay',0)
put('court',Point(*h).buffer(54,quad_segs=20).difference(Point(*h).buffer(50.4,quad_segs=20)).intersection(BB),'gr_clay',0);put('court',P((764.6,265.4),(769.2,265.4),(767.4,312),(764.4,312)),'gr_clay',0);put('court',P((814.6,293),(817.8,293),(817.4,327),(813.8,327)),'gr_clay',0);put('court',BB,'g_turf_light',0)
g=[LB([(799.5,288.6),(804.6,283)],1.3),LB([(803,292.4),(806.4,288.7)],1.3),LB([(796.8,290.2),(801.4,294)],1.3),LB([(797.4,286),(806,293)],1.1)] ;mark('g_paint_white',.005,*g)
put('court',P((767.4,186.4),(816.6,188.4),(817.8,266.4),(766.6,265.4)),'g_sand',0,2)
put('court',P((772,178.4),(821,181),(821,187.6),(772,185.6)),'g_court_green',0,3);mark('g_paint_white',.005,*[LB([(774.4+3.75*i,179+.05*i*3.75),(774.2+3.75*i,185.2+.05*i*3.75)],.1) for i in range(13)])
put('court',P((772,173.4),(821,175.8),(821,181),(772,178.4)),'gr_clay',0,3);put('court',P((773,140.8),(823,143),(820.6,174.6),(772,172.8)),'g_court_grey',0,2.6);put('court',P((773,134.4),(818,136.4),(818,143),(773,140.8)),'gr_clay',0,2.6)
# 东 tennis 3x3
for j,(y,dx) in enumerate(((104,0),(72.2,1.4),(40.2,2.8))):
    for i,x in enumerate((779.7,792.7,805.9)):tennis(F(x+dx,y+i*.45,2.5),'gr_courtblue')
put('court',P((771.4,119.8),(809.8,121.4),(815.8,26.6),(776,24.4)),'gr_cyan',0,2.5)
# 新民路 court
put('court',P((540.4,91.4),(563.6,92.4),(563,110.8),(540,109.8)),'g_court_green',0,3)
for x,y,rr in((564.4,36.2,2.5),(556.7,27.6,3.),(574,27.6,3.6)):put('court',Point(x,y).buffer(rr,quad_segs=8),'g_court_red',0)
for x in(555.6,571.8):put('court',F(x,44.6,3)(rc(5.4,6)),'g_court_red',0)
bball(F(556.4,36.4,3),'gr_navy','g_court_red',keys=False);bball(F(572.4,37.2,3),'gr_navy','g_court_red',keys=False)
put('court',P((543,14.4),(579.4,16),(576,111.4),(563,110.8),(563.6,92),(541,91)),'gr_navy',0,3)
# 手球场 and two yellow basketball courts east of 西体育馆
f=F(-301.4,202.8,93);mark('g_paint_white',.005,f(ring(rc(20,40))),f(seg((-10,0),(10,0))),*[f(arcl(0,s*20,7,180 if s>0 else 0,360 if s>0 else 180)) for s in(1,-1)]);put('court',f(rc(23,42)),'g_court_blue',0,3);
for x in(-271.2,-254.6):bball(F(x,204.2+(x+271)*.05,3),'gr_cream','g_court_red',circ='g_court_red');
put('court',P((-324,187),(-280,189.4),(-280,220),(-324,217)),'g_court_red',0,3);put('court',P((-280,188),(-245.6,189.6),(-247,221),(-280.6,219.4)),'gr_cream',0,3)
# 紫荆 / 学生区 tennis by the river, 附中, 附小
for x in(-464,-447.6):tennis(F(x,15.6+(x+464)*.05,5),'g_court_blue')
put('court',P((-472.6,-2),(-433.6,1.6),(-438,37.6),(-476,32.6)),'g_court_light',0,5)
f=F(-225,694.5,95.2);turf(f,47.4,66.6,13);soccer(f,42,62);f=F(-225.5,707.5,4.6);cl=P((-275,666),(-178,672),(-180,770),(-275,765));track(F(-225.5,686,4.6),'g_track_red',8,half=21,clip=cl)
for i,x in enumerate((-242.7,-226.4,-210.1,-193.8)):bball(F(x,767.4+i*1,4.4),'g_court_red','g_court_green',circ='g_court_green')
put('court',P((-252,751),(-186,757),(-186,791),(-254,790)),'g_court_green',0,4.4);put('court',P((-275,664),(-178,671),(-180,745),(-275,735)),'g_track_red',0,4.6)
f=F(-98.2,-851,91.2);turf(f,52.8,81,16);soccer(f,46,76);track(F(-98.3,-850.8,91.2),'gr_brown',4,r=28.8,half=30);put('court',Point(-98,-850.6).buffer(6,quad_segs=8),'gr_pink',0)
for x,y,w,l in((-90,-796.4,16.6,28.6),(-73,-795.6,16.4,29),(-55.6,-794.6,16.4,28.6)):bball(F(x,y,1.6),'gr_pink','gr_maroon');put('court',F(x,y,1.6)(rc(w,l)),'gr_pink',0)
bball(F(-146.6,-853.8,1.6),'gr_pink','gr_maroon',l=26)
for g in((-106.6,-787.4,-99.6,-773.6),(-105.2,-806.4,-98.2,-792.6),(-55.4,-849,-45.8,-830.6),(-52.8,-866,-46.2,-853.4)):put('court',box(*g),'gr_pink',0)
tennis(F(-114.9,-797.4,1.6),'gr_navy');put('court',P((-125,-776),(-44,-771.6),(-33,-771.6),(-32.6,-881.6),(-167.6,-881.6),(-168,-822),(-125,-820)),'g_track_blue',0,1.6)
put('court',Polygon(way(1058772787)).buffer(0),'g_sand',0);put('court',Polygon(way(1058772788)).buffer(0),'g_court_red',0)
put('court',P((50,-377),(66.4,-377.4),(66.4,-377),(96,-376),(95,-414),(48,-414)),'g_turf',0);put('court',Polygon(way(1211983168)).buffer(0),'g_turf',0);soccer(F(542.4,346,3),24,34,big=False)
put('court',Polygon(way(84652147)).buffer(0),'g_turf',0);put('court',Polygon(way(80342399)).buffer(0),'gr_maroon',0)
for w in W:                                               # remaining pitches: plain surface by sport
    t=w['tags']
    if t.get('leisure') in('pitch','fitness_station','playground') and w['pts'][0]==w['pts'][-1] and w['id'] not in(1110691833,1377426186,1377426190,1316917858,1377422339):
        g=Polygon(w['pts']).buffer(0);sp=t.get('sport','')
        m='g_turf' if 'soccer' in sp or sp=='futsal' else 'g_court_green' if sp in('tennis','basketball') else 'g_court_red' if t.get('leisure')=='playground' else 'g_concrete_smooth'
        rr=g.minimum_rotated_rectangle.exterior.coords;a,b,c_=rr[0],rr[1],rr[2];L_,wd=math.dist(a,b),math.dist(b,c_);an=ang(a,b)-90 if L_>wd else ang(b,c_)-90
        fr=(lambda q:g.contains(q) if q.is_valid else False)
        if sp=='tennis' and max(L_,wd)>24 and min(L_,wd)>11 and not any(q.intersects(g.centroid.buffer(1)) for q in placed(g)):tennis(F(*g.centroid.coords[0],an),'g_court_blue')
        elif sp=='basketball' and not any(q.intersects(g.centroid.buffer(1)) for q in placed(g)):l=min(28,max(L_,wd)-.6);bball(F(*g.centroid.coords[0],an),m,l=l,w=min(15,min(L_,wd)-.4))
        put('court',g,m,0,an)
say('sport',len(S))
#@@ROADS
def runs(q,lim=16):
    """split a polyline into runs of about one direction, so the pattern can follow the street"""
    o=[[q[0],q[1]]];a=ang(q[0],q[1])
    for p,r_ in zip(q[1:],q[2:]):
        b=ang(p,r_)
        if abs((b-a+180)%360-180)>lim:o.append([p,r_]);a=b
        else:o[-1].append(r_)
    return o
CM=dict(ASPH_MAIN='g_asphalt',ASPH_OLD='g_asphalt_old',CONC_ROAD='g_concrete_slab',PAVER_GREY='g_brick_grey',PAVER_BROWN='g_brick_brown',SLATE_PATH='g_slate_path',GRANITE_STEP='g_granite',GRANITE_AXIS='g_slab_plaza',GRANITE_XQT='g_slab_granite',GRANITE_PINK='g_slab_rose',PLAZA_LAWN_S='g_brick_pale',CYCLE_RED_BLUE='cyc',COBBLE='g_pebble')
MAIN=[];MAINL=[]
def split_y(q,y):                                        # 学堂路 changes from concrete to asphalt
    l=LineString(q);a=l.intersection(box(-9e3,-9e3,9e3,y));b=l.intersection(box(-9e3,y,9e3,9e3));return [(list(k.coords),i) for i,g in((0,a),(1,b)) for k in lines(g)]
def road(q,wd,m,kind,z,cap='round',lim=16,**k):
    for r_ in runs(q,lim):
        a=ang(r_[0],r_[-1]);put(kind,LB(r_,wd,cap,'round'),m,z,a,r_[0],**k)
order=['清华路','至善路','学堂路','新民路','紫荆路','明德路','日新路','光华路','近春路','熙春路']
ok=lambda w:tag(w,'tunnel')!='yes' and not (tag(w,'layer') or '0').startswith('-') or tag(w,'tunnel')=='building_passage'
hw=[w for w in hw if ok(w)]
res=sorted([w for w in hw if tag(w,'highway') in('residential','unclassified')],key=lambda w:order.index(tag(w,'name')) if tag(w,'name') in order else 99)
CROAD=[]
for w in res:
    n=tag(w,'name') or '';wd=width(w)
    if n=='学堂路':
        for q,i in split_y(w['pts'],270):
            (CROAD.append((q,wd)) if not i else MAINL.append((n,q,wd)));MAIN.append((n,q,wd,1-i));road(q,wd,'g_asphalt' if i else 'g_concrete_slab','asphalt',-.012,lim=5)
        continue
    m=CM.get(CODE.get(str(w['id']),{}).get('surface'),'g_asphalt_old')
    if n=='熙春路':m='g_concrete_slab'
    road(w['pts'],wd,m,'asphalt',-.012,lim=16 if m!='g_concrete_slab' else 5)
    if n in NW:
        MAIN.append((n,w['pts'],wd,0))
        if m=='g_asphalt':MAINL.append((n,w['pts'],wd))
main_u=unary_union([LB(q,wd,'round','round') for _,q,wd,_ in MAIN])
allres=unary_union([LB(w['pts'],width(w),'round','round') for w in res])
serv=[w for w in hw if tag(w,'highway') in('service','construction') and not box(-16,-308,14,-268).contains(LineString(w['pts']).centroid)]
# pavements of the main streets with a tactile strip on 新民路 and tree pits
pave_l=[]
for n,q,wd,_ in MAIN:
    if n in('新民路','至善路') :
        for sd in(1,-1):
            l=LineString(q).offset_curve(sd*(wd/2+1.35))
            for l in lines(l):pave_l.append((n,l,sd))
servu=unary_union([LB(w['pts'],width(w)+.4,'round','round') for w in serv]);busy=unary_union([allres,servu,bld.buffer(.8)]);TAC=[]
SPORTU=unary_union([s['g'] for s in S if s['k'] in('court','water','pool')])
for n,l,sd in pave_l:
    fr=l.difference(busy.buffer(.3)).difference(SPORTU)
    for k in lines(fr):
        if k.length<6:continue
        if n=='新民路':TAC.append(k.simplify(.05))
        d=6.
        while d<k.length-5:                              # pits at the kerb side
            p,p2=k.interpolate(d),k.interpolate(d+.5);a=ang((p.x,p.y),(p2.x,p2.y));o=k.offset_curve(-sd*.62) if 0 else None
            nx,ny=-math.sin(math.radians(a)),math.cos(math.radians(a));px,py=p.x-nx*sd*.62,p.y-ny*sd*.62
            if not any(math.dist((px,py),(z_[0],z_[1]))<4 for z_ in PITS[-400:]):pit(px,py,round(a,1),.95)
            d+=6.5
for n,l,sd in pave_l:
    for r_ in runs(list(l.simplify(.03).coords),16):put('walk',LB(r_,2.5,'flat','round'),'g_brick_walk',0,ang(r_[0],r_[-1])+90,r_[0],open_=.25)
for w in serv:
    m=CM.get(CODE.get(str(w['id']),{}).get('surface'),'g_asphalt_old');x,y=w['pts'][0]
    if y<-440 and x<350 or y>420 and x<60:m='g_concrete' if w['id']%3 else 'g_asphalt_old'
    if tag(w,'service')=='parking_aisle':m='g_asphalt_old'
    if m=='g_concrete_slab':m='g_concrete'
    road(w['pts'],width(w),m,'asphalt',-.012)
say('roads',len(S))
for w in W:
    if tag(w,'highway')=='pedestrian' and w['pts'][0]==w['pts'][-1] and len(w['pts'])>3:
        g=Polygon(w['pts']).buffer(0);put('paving',g,CM.get(CODE.get(str(w['id']),{}).get('surface'),'g_brick_grey'),0)
small=sorted([w for w in hw if tag(w,'highway') in('cycleway','footway','path','steps','pedestrian','platform')],key=lambda w:['steps','pedestrian','cycleway','footway','path','platform'].index(tag(w,'highway')))
riv_path=unary_union([LB(w['pts'],2) for w in small if CODE.get(str(w['id']),{}).get('name')=='x']) if 0 else None
for w in small:
    sf=CODE.get(str(w['id']),{}).get('surface');m=CM.get(sf,'g_brick_grey');wd=width(w);q=w['pts'];c0=LineString(q).centroid;h=tag(w,'highway')
    if m=='cyc':
        l=LineString(q)
        for sd,mm in((1,'gr_cycblue'),(-1,'gr_cycred')):
            for k in lines(l.offset_curve(sd*1.1)):put('walk',LB(list(k.coords),2.2,'flat','round'),mm,0,ang(q[0],q[-1]))
        d=0
        while d<l.length-4:mark('g_paint_yellow',.005,substring(l,d,d+4).buffer(.06,cap_style='flat'));d+=10
        continue
    if tag(w,'footway')=='sidewalk':
        wd=2.4;m='g_brick_pale' if -345<c0.y<-290 and -40<c0.x<200 else 'g_brick_walk'
    elif c0.y>600 and h!='steps' and sf=='PAVER_GREY':m='g_permeable'
    elif 320<c0.x<515 and 100<c0.y<420 and sf=='PAVER_GREY':m='g_permeable'
    elif -220<c0.x<-70 and -190<c0.y<-60 and h!='steps':m='g_greybrick'                  # 工字厅 lanes
    elif sf=='SLATE_PATH' and 0:m='g_crazy'
    if -500<c0.x<-280 and -345<c0.y<-100 and h in('footway','cycleway'):wd=2.6 if h=='footway' else 3.4;m='g_slab_old' if -350<c0.x else 'g_brick_brown'
    for r_ in runs(q):put('walk',LB(r_,wd,'round','round'),m,0,ang(r_[0],r_[-1])+(90 if m in('g_brick_walk',) else 0),r_[0],open_=.12)
say('paths',len(S))
#@@CLASSIFY
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
sj=json.load(open(R+'/research/sat.json'));SX0,SX1,SY0,SY1=-810,1100,-1095,1095
im=Image.open(R+'/research/sat.jpg').crop((int((SX0-sj['X0'])*sj['K']),int((sj['Y1']-SY1)*sj['Ky']),int((SX1-sj['X0'])*sj['K']),int((sj['Y1']-SY0)*sj['Ky'])))
a1=np.asarray(im.resize((SX1-SX0,SY1-SY0),Image.BOX)).astype(float);sd=np.asarray(im.convert('L').resize(((SX1-SX0)*4,(SY1-SY0)*4),Image.BILINEAR)).astype(float).reshape(SY1-SY0,4,SX1-SX0,4).std(axis=(1,3))
xx,yy=np.meshgrid(np.arange(SX0,SX1)+.5,SY1-np.arange(SY1-SY0)-.5)
bm=shapely.contains_xy(bld.buffer(2),xx.ravel(),yy.ravel()).reshape(xx.shape)
r_,g_,b_=a1[...,0],a1[...,1],a1[...,2];br=a1.mean(-1);sat=(r_-b_)/np.maximum(br,20);grn=(g_-(r_+b_)/2)/np.maximum(br,20)
conf=np.clip((br-72)/40,0,1)*(~bm);sc=np.clip(.30-sat-np.clip(grn-.10,0,1)*1.5,-.15,.15)
def bl(a,s):
    k=np.exp(-np.arange(-3*s,3*s+1)**2/2/s/s);k/=k.sum()
    for x in(0,1):a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,3*s,'edge'),k,'valid'),x,a)
    return a
n1,c1,n2,c2=bl(sc*conf,2),bl(conf,2),bl(sc*conf,8),bl(conf,8);score=(n1+.08*n2)/(c1+.08*c2+.002);sdm=bl(sd*(~bm),3)/(bl(1.*(~bm),3)+.01);brm=bl(br,3);grm=bl(grn,3)
def samp(a,x,y):i=np.clip((SY1-y).astype(int),0,a.shape[0]-1);j=np.clip((x-SX0).astype(int),0,a.shape[1]-1);return a[i,j]
def vec(f,d=2.,rot=A0):
    """boolean field f(x,y) sampled on a grid of cell d turned by rot -> polygons made of cells"""
    c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot));n=int(1650/d);u=(np.arange(-n,n)+.5)*d;U,V=np.meshgrid(u,u);X,Y=145+U*c-V*s,0+U*s+V*c;m=f(X,Y)&(X>SX0+2)&(X<SX1-2)&(Y>SY0+2)&(Y<SY1-2)
    return m,(lambda m:affine_transform(cellsu(m,u,d),[c,-s,s,c,145,0]))
def cellsu(m,u,d):
    o=[]
    for i in range(m.shape[0]):
        e=np.flatnonzero(np.diff(np.r_[0,m[i].astype(int),0]))
        for a,b in zip(e[::2],e[1::2]):o.append((u[a]-d/2,u[i]-d/2,u[b-1]+d/2,u[i]+d/2))
    o=np.array(o);return unary_union(shapely.box(o[:,0],o[:,1],o[:,2],o[:,3]))
def morph(m,k,op):
    f=np.logical_or if op else np.logical_and
    for ax_ in(0,1):
        q=m.copy()
        for i in range(-k,k+1):q=f(q,np.roll(m,i,ax_))
        m=q
    return m
m,mk=vec(lambda x,y:samp(score,x,y)>.02);m=morph(morph(m,1,0),1,1);m=morph(morph(m,1,1),1,0);yard=mk(m).simplify(2.1).buffer(0)
yard=unary_union([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>45]) for p in polys(yard,45)])
m,mk=vec(lambda x,y:(samp(score,x,y)>.045)&(samp(sdm,x,y)<9.5)&(samp(brm,x,y)>92));sure=mk(morph(morph(m,1,0),2,1))   # sunlit, smooth and grey: certainly paved
m,mk=vec(lambda x,y:(samp(sdm,x,y)<7.6)&(samp(brm,x,y)>84)&(samp(grm,x,y)<.2),2.);m=morph(morph(m,1,0),1,1)
org=lambda g,k=2.2:g.buffer(k,quad_segs=2).buffer(-2*k,quad_segs=2).buffer(k,quad_segs=2).simplify(.5)
grassm=org(mk(m))
rs=np.random.RandomState(4);h_,w_=1100//4+2,1100//4+2
def noise(cell,seed):
    g=np.random.RandomState(seed).rand(int(3600/cell)+3,int(3600/cell)+3)
    def f(x,y):
        u,v=(x+1700)/cell,(y+1800)/cell;i,j=np.clip(u.astype(int),0,g.shape[0]-2),np.clip(v.astype(int),0,g.shape[1]-2);a,b=u-i,v-j;a,b=a*a*(3-2*a),b*b*(3-2*b);return (g[i,j]*(1-a)+g[i+1,j]*a)*(1-b)+(g[i,j+1]*(1-a)+g[i+1,j+1]*a)*b
    return f
N1,N2=noise(17,3),noise(38,5);N3=noise(7,9)
m,mk=vec(lambda x,y:(.62*N1(x,y)+.38*N2(x,y))>.56,2.);coverm=org(mk(m))
m,mk=vec(lambda x,y:samp(grm,x,y)>.105,3.);everg=org(mk(morph(morph(m,1,0),1,1)),3)
m,mk=vec(lambda x,y:(.75*N3(x,y)+.25*N1(x,y))>.80,1.5);worn=org(mk(m))                 # bare spots under dense trees (summer photos of the student quarters and of the woods beside the 主楼 lawns show grass everywhere else)
say('classified')
BND=Polygon(C['boundary']).buffer(0);SATB=box(SX0+2,SY0+2,SX1-2,SY1-2)
# canal banks stay green for 1.5 m; no yards inside the hand-made parks
park=unary_union([isl.buffer(1),P((-60,-300),(-60,-345),(170,-345),(170,-312)),P((-13,-203),(45,-200),(52,-210),(52,-240),(-16,-240)),P((5,-279),(22,-279),(23,-309),(10,-304.8)),P((-13,-279),(-31,-279),(-31,-309),(-14.8,-306))]);yard=yard.difference(river.buffer(1.2)).difference(park)
# in shade or under bare branches the colour does not decide: paved only close to houses and roads
yard=yard.intersection(unary_union([sure,bld.buffer(6.5,join_style='mitre',mitre_limit=2),allres.buffer(2.5),servu.buffer(2.2)])).buffer(-.6,join_style='mitre').buffer(.6,join_style='mitre').simplify(.3).buffer(0)
#@@REQ2 paved right up to the houses (after the roads, before planting)
def fore(i,d,m,kind='paving',x0=-9e9,x1=9e9):
    g=next(q for q in C['buildings'] if q['id']==i);g=Polygon(g['outer'][0]).buffer(0);put(kind,unary_union([translate(g,0,-d*k/6) for k in range(1,7)]).intersection(box(x0,-9e9,x1,9e9)),m,-.012 if kind=='asphalt' else 0,A0,open_=.4)
fore(83810434,9,'g_concrete');fore(83810503,9,'g_concrete');fore(83810686,9,'g_concrete');fore(80342046,6,'g_slab_old')
put('paving',P((344,193),(402,195),(401,229),(343,227)),'g_brick_grey',0,A0,open_=.5)                                       # courts between the student houses 5-13
put('asphalt',P((399,-33),(411,-32.5),(411.5,-47),(400,-47.5)),'g_asphalt',-.012,A0,open_=.4);put('paving',P((410,-33),(446,-31.5),(441,-67),(425,-58),(412,-72)),'g_slab_old',0,A0,open_=.4)     # 三教 / 六教 crossing (清華六教.jpg)
put('asphalt',P((-412,-68),(-385,-67),(-393.5,-74),(-393,-102),(-388,-113),(-406,-113),(-406.5,-74)),'g_asphalt_old',-.012,A0,open_=.4)     # drive before the stairs of 生物学馆
put('paving',P((-150,-290),(-141.5,-289.5),(-141,-299),(-149.5,-304)),'g_slab_old',0,A0,open_=.4);put('paving',P((-129,-650),(-85,-648.4),(-85,-655.5),(-129,-657)),'g_slab_old',0,A0,open_=.4)     # 甲所 forecourt; street along 陈赛蒙斯楼
# planted strips along the avenues: kerb, hedge and trees stand here (Streetview 2024, Main_Street 2015); paths and entrances already placed keep their place
AVN={'学堂路':(0,5.2),'新民路':(2.6,6.4),'至善路':(2.6,5.4),'紫荆路':(0,4),'明德路':(0,3.4),'日新路':(0,3.4),'清华路':(0,3.2),'熙春路':(0,2.6),'近春路':(0,2.2)}
door=unary_union([LB(w['pts'],width(w)+2.4,'round','round') for w in serv+small if tag(w,'footway')!='sidewalk'])
for n,q,wd,_ in MAIN:
    if n in AVN:
        a,b=AVN[n];g=LB(q,wd+2*b,'flat','round').difference(LB(q,wd+2*a,'flat','round')).difference(unary_union([allres.buffer(.1),river])).intersection(BND)
        for w in serv+res:
            pass
        g=g.difference(door) if n in('新民路','至善路') else g
        put('plant',g,'g_lawn_dark',.05,A0,open_=.5)
near_main=unary_union([LB(q,wd+5.4,'flat','round') for n,q,wd,_ in MAIN])
def ymat(x,y):
    """paving of unnamed yards by quarter (assumed from the nearest photo, research/ground.md 5)"""
    if not BND.contains(Point(x,y)):return 'g_asphalt_old'
    if y>590 and x>90:return 'g_permeable'
    if 320<x<515 and 100<y<430:return 'g_permeable'
    if y<-440 and x<350:return 'g_concrete' if (int(x//90)+int(y//70))%3 else 'g_asphalt_old'
    if y>440 and x<90:return 'g_concrete' if (int(x//80)+int(y//60))%2 else 'g_asphalt_old'
    if x>820:return 'g_concrete_smooth'
    if x>560 and y>-460 and y<-200:return 'g_brick_dark'
    if x>350 and y<-400:return 'g_brick_grey' if (int(x//120)+int(y//110))%2 else 'g_concrete_smooth'
    if -580<x<130 and -340<y<0:return 'g_brick_brown' if int(x//70)%2 else 'g_concrete_smooth'
    return ['g_brick_grey','g_concrete_smooth','g_brick_grey','g_asphalt_old'][(int(x//110)*3+int(y//90))%4]
inside=yard.intersection(BND.buffer(3));outside=yard.difference(BND.buffer(3))
for p in polys(inside,6):
    nm=p.intersection(near_main)
    put('walk',nm,'g_brick_walk',0,A0,open_=.4)
    # large yards change material on a coarse grid so no single paving covers a whole quarter
    a,b,c,d=p.bounds
    if p.area<2500:q=p.representative_point();put('paving',p,ymat(q.x,q.y),0,A0,open_=.5)
    else:
        D_={}
        for i in range(int(a//40),int(c//40)+1):
            for j in range(int(b//40),int(d//40)+1):D_.setdefault(ymat(i*40+20,j*40+20),[]).append(box(i*40,j*40,i*40+40,j*40+40))
        for mm,bx in D_.items():put('paving' if mm!='g_asphalt_old' else 'asphalt',p.intersection(unary_union(bx)),mm,0 if mm!='g_asphalt_old' else -.012,A0,open_=.5)
lake=outside.intersection(P((-815,330),(-560,330),(-565,760),(-560,980),(-815,980)));put('lake',lake.buffer(-3).buffer(3),'water',-.0,0)   # ponds of 圆明园, frozen in the picture
blk=outside.buffer(-19).buffer(19.5,join_style='mitre');put('paving',blk,'g_concrete_smooth',0,A0,open_=1);bo=outside.buffer(-5).buffer(5.4);put('asphalt',bo,'g_asphalt',-.012,A0,open_=1);put('asphalt',outside,'g_asphalt_old',-.012,A0,open_=1)
say('yards',len(S))
#@@OUTSIDE city ground: street grid beyond the satellite picture (assumed)
# (nothing is known about the city beyond the satellite picture: quiet irregular patches of three close grey-greens, no invented streets)
out=EXT.difference(SATB);r_=random.Random(11);g=shapely.voronoi_polygons(shapely.MultiPoint([(r_.uniform(-1500,1800),r_.uniform(-2000,2000)) for _ in range(150)]))
for q in g.geoms:put('plant',q.intersection(out),r_.choice(('gr_far','gr_far','gr_far2','gr_far3')),.02)
# construction pit north of 北体育馆: levelled earth
put('plant',P((510,476),(702,484),(700,592),(508,586)),'g_soil',.05)
# strip of paving round every house, only where nothing else is
ap=bld.buffer(.85,join_style='mitre',mitre_limit=2).intersection(BND.buffer(60));put('apron',ap,'g_concrete_smooth',0,A0,open_=.2,amin=.4)
say('aprons',len(S))
#@@GREEN
for i in range(-6,8):
    for j in range(-9,9):
        t=box(i*TS,j*TS,(i+1)*TS,(j+1)*TS).intersection(EXT)
        if t.is_empty:continue
        L=[q for q in placed(t.buffer(-.01)) if q.intersects(t)];d=t.difference(unary_union(L),grid_size=GRID) if L else t
        d=d.intersection(d.buffer(-.07,join_style='mitre').buffer(.075,join_style='mitre'));insat=t.intersects(SATB)
        if not insat:
            put('plant',d,'gr_far',.02);continue
        l=d.intersection(grassm);put('lawn2',l,'g_lawn',.05,A0,amin=3)
        rest=d.difference(l);cv=rest.intersection(coverm);put('cover',cv,'g_lawn_dry' if 0 else 'g_lawn',.05,A0,amin=2);old=box(-1200,-460,-215,135);ev=rest.intersection(everg);put('plant',ev.intersection(old.union(worn)),'g_litter',.05,A0,amin=1);put('plant',rest.intersection(worn),'g_soil',.05,A0,amin=2);put('plant',d.intersection(old),'g_soil',.05,A0,amin=.02);put('cover',d,'g_lawn_dark',.05,A0,amin=.02)
say('green',len(S))
n0=len(S);nsl=0
for i in range(-6,8):                                     # slivers that the rules above dropped take the surface of their neighbour
    for j in range(-9,9):
        t=box(i*TS,j*TS,(i+1)*TS,(j+1)*TS).intersection(EXT)
        if t.is_empty:continue
        ids=sorted({k for c in cells(t.buffer(-.01)) for k in IDX.get(c,())});ids=[k for k in ids if S[k]['g'].intersects(t)];d=t.difference(unary_union([S[k]['g'] for k in ids]),grid_size=GRID);tr=STRtree([S[k]['g'] for k in ids])
        for p in polys(d,.0004):
            n=[ids[k] for k in tr.query(p,predicate='dwithin',distance=.003)];n=[k for k in n if S[k]['k'] not in('water','bank','pool','pit','slab','hole')]
            if not n:continue
            l=p.exterior;pt=shapely.line_interpolate_point(l,np.linspace(0,l.length,24));f=lambda k:float((shapely.distance(pt,S[k]['g'])<.004).sum())*(1 if S[k]['k'] in('lawn','lawn2','cover','plant') else 1.6);k=max(n,key=f) if len(n)>1 else n[0];q=S[k];S.append(dict(k=q['k'],m=q['m'],z=q['z'],r=q['r'],c=q['c'],g=p));nsl+=1
say('slivers',nsl)
#@@KERBS
def orient_ring(g):
    p=shapely.geometry.polygon.orient(g,1);return [p.exterior]+list(p.interiors)
def segs(gs):
    """all ring segments of polygons, surface on the left: (n,4) coordinates, polygon index, ring id"""
    X,I,Q=[],[],[];n=0
    for i,g in enumerate(gs):
        for r_ in orient_ring(g):
            c=np.asarray(r_.coords);d=np.c_[c[:-1],c[1:]];d=d[np.hypot(d[:,2]-d[:,0],d[:,3]-d[:,1])>1e-5];X.append(d);I.append(np.full(len(d),i));Q.append(np.full(len(d),n));n+=1
    return np.concatenate(X),np.concatenate(I),np.concatenate(Q)
def contact(A,B,cls,tol=.012):
    """where the outlines of A run along an outline of B: [(index in A, class of B, coordinates)], A on the left of travel"""
    a,ia,qa=segs(A);b,ib,_=segs(B);cls=np.asarray(cls)[ib];tb=STRtree(shapely.linestrings(b.reshape(-1,2,2)));pr=tb.query(shapely.linestrings(a.reshape(-1,2,2)),predicate='dwithin',distance=tol);i,j=pr;s,t=a[i],b[j]
    u=s[:,2:]-s[:,:2];L=np.hypot(u[:,0],u[:,1]);u=u/L[:,None];p=lambda q:((q-s[:,:2])*u).sum(1);h=lambda q:np.abs((q[:,0]-s[:,0])*u[:,1]-(q[:,1]-s[:,1])*u[:,0]);p0,p1=p(t[:,:2]),p(t[:,2:]);h0,h1=h(t[:,:2]),h(t[:,2:]);lo,hi=np.clip(np.minimum(p0,p1),0,L),np.clip(np.maximum(p0,p1),0,L);l=np.abs(p1-p0)
    f=lambda x:h0+(h1-h0)*np.clip((x-p0)/np.where(np.abs(p1-p0)<1e-9,1,p1-p0),0,1);k=(hi-lo>1e-4)&(f(lo)<tol)&(f(hi)<tol);iv={}
    for ii,c,x,y in zip(i[k],cls[j[k]],lo[k],hi[k]):iv.setdefault((c,ii),[]).append((x,y))
    out=[]
    for c in {k[0] for k in iv}:
        cur=None
        for ii in sorted(k[1] for k in iv if k[0]==c):
            v=sorted(iv[(c,ii)]);m=[list(v[0])]
            for x,y in v[1:]:
                if x<=m[-1][1]+.06:m[-1][1]=max(m[-1][1],y)
                else:m.append([x,y])
            s_=a[ii];l=math.hypot(s_[2]-s_[0],s_[3]-s_[1]);g=lambda t:(round(s_[0]+(s_[2]-s_[0])*t/l,3),round(s_[1]+(s_[3]-s_[1])*t/l,3))
            for x,y in m:
                if l-y<.03:y=l
                if x<.03:x=0
                if cur and cur[0]==qa[ii] and math.dist(cur[2][-1],g(x))<.05:cur[2].append(g(y))
                else:cur=[qa[ii],ia[ii],[g(x),g(y)]];out.append((c,cur))
    r=[]
    for c,(q,i_,co) in out:
        co=[p for n,p in enumerate(co) if n==0 or p!=co[n-1]]
        if len(co)>1:r.append((i_,c,co))
    by={}                                                 # a ring that starts in the middle of a run: join its last and first piece
    for n,(i_,c,co) in enumerate(r):by.setdefault((i_,c,co[0]),n)
    dead=set()
    for n,(i_,c,co) in enumerate(r):
        if n in dead:continue
        m=by.get((i_,c,co[-1]))
        while m is not None and m!=n and m not in dead:co+=r[m][2][1:];dead.add(m);m=by.get((i_,c,co[-1]))
    return [q for n,q in enumerate(r) if n not in dead]
TH=[s for s in S if s['k'] in('lawn2','cover','plant') and s['g'].area<30 and 2*s['g'].area/max(s['g'].length,.01)<.3];HD=[s for s in S if s['k'] in('asphalt','walk','paving','bridge','apron','pitframe') and s['z']<=0];ht=STRtree([s['g'] for s in HD]);nth=0
for s in TH:                                              # strips of earth narrower than 30 cm: part of the paving next to them (at a tree pit: its frame)
    n=ht.query(s['g'],predicate='dwithin',distance=.01)
    if len(n):q=max((HD[k] for k in n),key=lambda q:(q['k']=='pitframe',q['z'],q['g'].area));s.update(k=q['k'],m=q['m'],z=q['z'],r=q['r'],c=q['c']);nth+=1
say('thin',nth)
G_=[s for s in S if s['k'] in('lawn','lawn2','cover','plant','bank') and s['g'].intersects(BND.buffer(12))];H_=[s for s in S if s['k'] in('asphalt','walk','paving','bridge','apron')]
KERB=[];LS=[(-.0,.06,'g_lawn',c) for _,_,c in contact([s['g'] for s in S if s['k']=='floor' and s['g'].intersects(SLAB)],[lawn_],[0])];mainb=[(n,LB(q,wd,'round','round').buffer(.06)) for n,q,wd,_ in MAIN];mtr=STRtree([b for _,b in mainb]);lawnc=LAWN.buffer(-5)
for i,_,c in contact([s['g'] for s in G_],[s['g'] for s in H_],[0]*len(H_)):
    s=G_[i];l=LineString(c).simplify(.02);
    if l.length<.4 or 2*s['g'].area/s['g'].length<.3:continue
    mid=l.interpolate(.5,normalized=True);ty='path'
    if s['k']=='lawn' and s['g'].intersects(lawnc):ty='hall'
    elif s['k']=='lawn':ty='flush'
    else:
        for n in mtr.query(mid.buffer(.05)):
            if mainb[n][1].distance(mid)<.05:ty='xtl' if mainb[n][0]=='学堂路' and mid.y<270 else 'main';break
    if BND.distance(mid)<10 and not any(q.contains(mid) for q in globals().get('NOKERB',())):KERB.append((ty,list(l.coords)))      # NOKERB: places in patch files where earth meets paving without a kerb
# steps of 1-6 cm between hard surfaces: lower one on the left
STEP=LS;lowk=('asphalt','bridge','pit','paving','walk');zs=sorted({s['z'] for s in S if s['k'] in lowk+('slab','court','apron','pitframe')})
for z0 in(-.03,-.012,0.):
    lo=[s for s in S if s['k'] in lowk and s['z']==z0];hi=[s for s in S if s['k'] in lowk+('slab','court','apron','pitframe') and z0<s['z']<.06]
    if lo and hi:STEP+=[(z0-.004,s_,hi_m,c) for i,s_,c in contact([s['g'] for s in lo],[s['g'] for s in hi],[s['z'] for s in hi]) for hi_m in ['g_slab_sundial' if s_>.01 else 'g_concrete_smooth']]
say('kerbs',len(KERB),round(sum(LineString(c).length for _,c in KERB)))
#@@MARKS on the roads
rnodes=[]
for i,(n,q,wd) in enumerate(MAINL):
    l=LineString(q)
    for w in res:
        if tag(w,'name')==n:continue
        x=l.intersection(LineString(w['pts']).buffer(.5));
        if not x.is_empty:rnodes.append(x.centroid.buffer(width(w)/2+4))
    rnodes+=[]
nogo=unary_union(rnodes+[LAT.buffer(1.5),FC])
# crossings where a path or cycleway really crosses a marked road
for w in small:
    if tag(w,'footway')=='sidewalk':continue
    l=LineString(w['pts'])
    for n,q,wd in MAINL:
        if n not in('新民路','至善路','清华路','紫荆路','明德路','日新路'):continue
        x=l.intersection(LineString(q))
        for p in ([x] if x.geom_type=='Point' else [g for g in getattr(x,'geoms',[]) if g.geom_type=='Point']):
            if any(math.dist((p.x,p.y),z_[:2])<38 for z_ in ZEB) or nogo.contains(p) or passg.distance(p)<12 or 600<p.x<770 and p.y<-250:continue
            rl=LineString(q);d=rl.project(p);a,b=rl.interpolate(max(0,d-2)),rl.interpolate(d+2);an=ang((a.x,a.y),(b.x,b.y));cr=ang(l.coords[0],l.coords[-1])
            if abs(math.sin(math.radians(cr-an)))>.6 and d>8 and rl.length-d>8:zebra(p.x,p.y,an,wd)
zebra(502.2,352,93,7.6);zebra(-477.6,-137.6,100,6.4)
zb=unary_union([Point(z_[0],z_[1]).buffer(3.6) for z_ in ZEB]);road_u=unary_union([s['g'] for s in S if s['k'] in('asphalt','bridge') and s['m']=='g_asphalt'])
yl,wl=[],[]
for n,q,wd in MAINL:
    if n in('近春路','光华路'):continue
    l=LineString(q);d=2.
    fr=nogo.union(zb).union(passg.buffer(1)).union(box(600,-305,770,-280))
    while d<l.length-3:
        s_=substring(l,d,d+4).buffer(.075,cap_style='flat',join_style='mitre')
        if not s_.intersects(fr):yl.append(s_)
        d+=9
    if n in('新民路','至善路','学堂路','紫荆路'):
        for sg in(1,-1):
            for k in lines(l.offset_curve(sg*(wd/2-.32)).difference(unary_union([fr,servu]).buffer(.2))):
                if k.length>4:wl.append(k.buffer(.06,cap_style='flat',join_style='mitre'))
mark('g_paint_yellow',-.007,unary_union(yl).intersection(road_u));mark('g_paint_white',-.007,unary_union(wl).intersection(road_u))
# yield marks, give-way dashes and rubber humps in front of the crossings of 新民路 (seen at (495,348))
nx_=0
for x,y,a,rw in ZEB:
    if min([LineString(q).distance(Point(x,y)) for n,q,wd in MAINL if n=='新民路']+[99])>1.5:continue
    nx_+=1;c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    for sg in(1,-1):
        g=lambda u,v:(x+sg*(u*c)-sg*(v*s),y+sg*(u*s)+sg*(v*c));p=g(-3.4,-rw/4);inst('speed_hump',*p,a+90+(0 if sg>0 else 180))
        p=g(-4.6,-rw/4);inst('giveway_line',*p,a+90+(0 if sg>0 else 180));p=g(-7.4,-rw/4);inst('yield_triangle',*p,a-90+(180 if sg>0 else 0)+180)
# iron covers and gullies
cov=unary_union([s['g'] for s in S if s['k'] in('asphalt','walk','paving')and s['z']<=0 and s['g'].area>20]).buffer(-.6);pcov=prep(cov)
for n,q,wd,conc in MAIN:
    l=LineString(q);d=12+rnd.random()*10
    while d<l.length-6:
        a,b=l.interpolate(d),l.interpolate(d+1);an=ang((a.x,a.y),(b.x,b.y));o=rnd.choice((-1,1))*wd*rnd.uniform(.12,.3);nx,ny=-math.sin(math.radians(an)),math.cos(math.radians(an));x,y=a.x+nx*o,a.y+ny*o
        if main_u.contains(Point(x,y)) and not river.contains(Point(x,y)) and not zb.contains(Point(x,y)):inst(rnd.choice(('manhole_round','manhole_round','manhole_square')) if not conc else 'manhole_round',x,y,rnd.uniform(0,90))
        for sg in(1,-1):
            x,y=a.x+nx*sg*(wd/2-.26),a.y+ny*sg*(wd/2-.26)
            if main_u.contains(Point(x,y)) and not zb.contains(Point(x,y)) and rnd.random()<.7:inst('drain_grate',x,y,an)
        d+=rnd.uniform(28,40)
for w in serv+small:
    if tag(w,'highway')=='steps':continue
    l=LineString(w['pts']);d=rnd.uniform(6,30)
    while d<l.length-3:
        p=l.interpolate(d);x,y=p.x+rnd.uniform(-1,1),p.y+rnd.uniform(-1,1);sv=w in serv
        if BND.contains(p) and pcov.contains(Point(x,y)):inst(rnd.choice(('manhole_round','manhole_round_collar','manhole_square','asphalt_patch') if sv else ('manhole_square','manhole_round','manhole_fire')),x,y,rnd.uniform(0,90) if not sv else ang(*w['pts'][:2]),-.012 if sv else 0.)
        d+=rnd.uniform(34,60)
for q,wd in CROAD:
    l=LineString(q);d=0
    while d<l.length-3:
        a,b=l.interpolate(d),l.interpolate(d+1);an=ang((a.x,a.y),(b.x,b.y));nx,ny=-math.sin(math.radians(an)),math.cos(math.radians(an))
        if not river.contains(a):o=rnd.uniform(-2.6,2.6);inst(rnd.choice(('crack_a','crack_b')),a.x+nx*o,a.y+ny*o,an+rnd.uniform(-60,60))
        d+=rnd.uniform(9,20)
QYARD=box(-20,-206,45,-180)
SU=[(s['g'],s['z']) for s in S if s['k'] in('asphalt','walk','paving','bridge')];it=STRtree([g for g,_ in SU]);NI=[]
for a,x,y,r_,z in INST:                                  # covers take the height of the surface they lie on
    h_=[SU[i][1] for i in it.query(Point(x,y)) if SU[i][0].contains(Point(x,y)) and SU[i][0].boundary.distance(Point(x,y))>(.36 if 'manhole' in a else .02)]
    if h_ and not(a in('asphalt_patch','crack_a','crack_b') and h_[0]>-.01) and not QYARD.contains(Point(x,y)):NI.append((a,x,y,r_,h_[0]))
INST=NI;say('marks',len(ZEB),len(INST))
QROAD=[s for s in S if s['k'] in('walk','pitframe') and s['g'].intersects(BND)];RA=[s for s in S if s['k']=='asphalt' and s['g'].intersects(BND)];ZU=unary_union([Point(z_[0],z_[1]).buffer(4.6) for z_ in ZEB])
nk=0;mbd=unary_union([b.boundary for _,b in mainb]);shapely.prepare(mbd)
for i,_,c in contact([s['g'] for s in QROAD],[s['g'] for s in RA],[0]*len(RA)):   # low granite edge between pavement and carriageway, open at crossings and path mouths
    for l in lines(LineString(c).difference(ZU)):
        l=l.simplify(.01);k=QROAD[i]['k']=='pitframe'
        if (l.length<5 and not k) or l.length<.3 or mbd.distance(l.interpolate(.5,normalized=True))>.4:continue
        KERB.append(('road',list(l.coords)));nk+=1
say('road edge',nk)
#@@ROCKS boulders on the shores: 荷塘 0.5-2 m yellow-white, 水木清华 flat grey, stream in groups
ROCK=[];from shapely.prepared import prep;pdk,pcv=prep(decks.buffer(.3)),prep(cov.buffer(.3))
def shore(g,step,lo,hi,flat,tone,prob=1.,z=-.55):
    for p in polys(g,3):
        for r_ in [p.exterior]+list(p.interiors):
            l=LineString(r_.coords);d=0
            while d<l.length:
                s_=rnd.uniform(lo,hi)*(1.35 if rnd.random()<.12 else 1)
                if rnd.random()<prob(d,l) if callable(prob) else rnd.random()<prob:
                    a=l.interpolate(d);
                    if not pdk.contains(a) and not pcv.contains(a):ROCK.append((round(a.x+rnd.uniform(-.25,.25),2),round(a.y+rnd.uniform(-.25,.25),2),round(z+rnd.uniform(-.1,.1),2),round(s_,2),round(rnd.uniform(0,360)),round(flat*rnd.uniform(.8,1.2),2),tone,rnd.randrange(8)))
                d+=s_*step
for g,z,k in WATER:
    if k=='lotus':shore(g.buffer(.25),.9,.5,1.5,.62,0,lambda d,l:.42+.5*(math.sin(d*.05)+math.sin(d*.017+1)>-.2),z+.1)
    if k=='shuimu':shore(g.buffer(.25),.62,.8,1.45,.72,1,1.,z+.22);shore(g.buffer(1.05),.9,.6,1.1,.7,1,.7,.1)            # continuous rockery, two rows (水木清華.jpg)
    if k=='stream':shore(g.buffer(.3),1.15,.4,1.4,.62,2,lambda d,l:.9 if math.sin(d*.21)+.6*math.sin(d*.077)>.55 else .05,z+.1)
    if k=='pond':shore(g.buffer(.2),1.,.4,1.,.6,0,.8,z+.1)
say('rocks',len(ROCK))
#@@OUT tiles
def tri(p):
    """constrained triangulation using only the ring points -> flat vertex list, index list"""
    p=shapely.geometry.polygon.orient(p,1);V=[];K={}
    for r_ in [p.exterior]+list(p.interiors):
        for x,y in r_.coords[:-1]:
            k=(round(x,3),round(y,3))
            if k not in K:K[k]=len(V);V.append(k)
    I=[]
    for t in shapely.constrained_delaunay_triangles(p).geoms:
        q=[K.get((round(x,3),round(y,3))) for x,y in t.exterior.coords[:3]]
        if None in q or len(set(q))<3:continue
        a,b,c=(V[i] for i in q);A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(A)<1e-6:continue
        I+=q if A>0 else [q[0],q[2],q[1]]
    return [c for v in V for c in v],I
TL={}
def tl(i,j):return TL.setdefault((i,j),dict(s=[],f=[],k=[],e=[],w=[],b=[],d=[]))
def split(g):
    a,b,c,d=g.bounds
    for i in range(int(a//TS),int((c-1e-6)//TS)+1):
        for j in range(int(b//TS),int((d-1e-6)//TS)+1):
            q=g.intersection(box(i*TS,j*TS,(i+1)*TS,(j+1)*TS)) if (i,j)!=(int(c//TS),int(d//TS)) or (int(a//TS),int(b//TS))!=(i,j) else g
            for p in polys(q,.004):yield i,j,p
far={};PV={'paving','walk','slab','apron','pitframe','bridge'}
for s in S:
    if s['k'] in('water','bank','pool','hole'):continue
    for i,j,p in split(s['g']):
        v,t=tri(p);c=s['c'];tl(i,j)['s'].append(dict(k=s['k'],m=s['m'],z=s['z'],r=round(s['r'],2),c=[round(c[0],2),round(c[1],2)],v=v,t=t));far.setdefault((i,j),{}).setdefault((s['m'],0 if s['k'] not in('lawn',) else .05),[]).append(p)
say('tiles',sum(len(t['s']) for t in TL.values()),sum(len(q['t'])//3 for t in TL.values() for q in t['s']))
# far version: dissolved by material, small pieces swallowed, simplified as a coverage so no gaps open
SM={'g_granite':'g_concrete','g_granite_dark':'g_concrete','g_crack':'g_asphalt','g_soil':'g_litter','g_brick_brown':'g_brick_walk','g_permeable':'g_brick_grey'}
FARH=unary_union([HOLE]+[g.simplify(.6) for g,_,_ in WATER if g.area>40]);nbad=0;clean=lambda g:MultiPolygon([q for q in polys(shapely.make_valid(shapely.set_precision(shapely.make_valid(g),.002)),.001)]).buffer(0)
for (i,j),D_ in far.items():
    t=box(i*TS,j*TS,(i+1)*TS,(j+1)*TS);M_={}
    for (m,z),L in D_.items():M_.setdefault(SM.get(m,m),[]).extend(L)
    G=[(m,p) for m,L in M_.items() for p in polys(unary_union(L).buffer(.002).buffer(-.002).buffer(0),.01)];bigp=[];sm=[]
    for m,g in G:                                          # strips under 2.2 m and patches under 70 m2 go to the neighbour
        g=clean(g);w_=clean(g.buffer(-1.1,join_style='mitre').buffer(1.12,join_style='mitre'));co=clean(shapely.intersection(w_,g,grid_size=.002)) if w_.area>0 else w_
        for q in polys(co,.5):(bigp if q.area>=(260 if m in('g_lawn','g_litter') else 70) else sm).append((m,q))
        for q in polys((shapely.difference(g,co,grid_size=.002) if co.area>0 else g),.01):sm.append((m,q))
    if not bigp:continue
    late=[];ad=[[] for _ in bigp];tr=STRtree([p for _,p in bigp])
    for m,p in sm:
        n=[k for k in tr.query(p.buffer(.05)) if bigp[k][1].distance(p)<.05];
        if n:ad[max(n,key=lambda k:bigp[k][1].area)].append(p)
        else:late.append((m,p))
    for _ in range(4):                                     # pieces that touched only other small pieces
        if not late:break
        cur=[unary_union([p]+a) for (m,p),a in zip(bigp,ad)];tr=STRtree(cur);nx=[]
        for m,p in late:
            n=[k for k in tr.query(p.buffer(.05)) if cur[k].distance(p)<.05]
            if n:ad[max(n,key=lambda k:cur[k].area)].append(p)
            else:nx.append((m,p))
        late=nx
    bigp+=[k for k in late if k[1].area>4];ad+=[[] for k in late if k[1].area>4]
    G=[shapely.set_precision(unary_union([p]+a),.01) for (m,p),a in zip(bigp,ad)];ms=[m for m,_ in bigp]
    # one common line work, so that neighbours share every vertex: the simplification then opens no gaps
    net=shapely.unary_union([g.boundary for g in G]+[t.boundary],grid_size=.02);fc=[f for f in shapely.get_parts(shapely.polygonize([net])) if f.area>1e-4];tr=STRtree(G);own={}
    for f in fc:
        q=f.representative_point();n=tr.query(q,predicate='intersects');n=n if len(n) else [tr.nearest(q)];own.setdefault(ms[n[0]],[]).append(f)
    X=[(m,q) for m,L in own.items() for q in polys(shapely.coverage_union_all(L),0)];g2=[g for _,g in X]
    if shapely.coverage_is_valid(g2):g3=shapely.coverage_simplify(g2,4.2,simplify_boundary=False)
    else:g3=g2;nbad+=1
    for (m,_),g in zip(X,g3):
        for p in polys(g.difference(FARH) if g.intersects(FARH) else g,.5):v,tt=tri(p);TL[(i,j)]['f'].append(dict(m=m,z=0 if not m.startswith(('g_lawn','g_soil','g_litter')) else .04,v=v,t=tt))
say('far',nbad,sum(len(q['t'])//3 for t in TL.values() for q in t['f']))
for m,z,g in MARK:
    for i,j,p in split(shapely.set_precision(g,GRID)):
        v,t=tri(p);tl(i,j)['k'].append(dict(m=m,z=z,v=v,t=t,a=round(p.area,1),w=round(2*p.area/max(p.length,.01),2)))
for l in TAC:
    for k in np.arange(0,l.length-.6,1.2):
        s_=substring(l,k,min(k+1.2,l.length));a,b=s_.coords[0],s_.coords[-1]
        if not nogo.intersects(s_):tl(int(a[0]//TS),int(a[1]//TS)).setdefault('t',[]).append([round(q,3) for q in(*a,*b)])
for ty,c in KERB:
    x,y=c[0];tl(int(x//TS),int(y//TS))['e'].append([ty]+[round(v,3) for q in c for v in q])
for z0,z1,m,c in STEP:
    x,y=c[0];tl(int(x//TS),int(y//TS)).setdefault('p',[]).append([z0,round(z1,3),m]+[round(v,3) for q in c for v in q])
wt=STRtree([g for g,_,_ in WATER])
for n,(g,z,k) in enumerate(WATER):
    q=g.centroid;t=tl(int(q.x//TS),int(q.y//TS));v,tt=tri(shapely.set_precision(g,GRID));t['w'].append(dict(k=k,z=z,v=v,t=tt))
    if k in('canal','conc','pool'):                       # vertical walls; where another basin meets, only down to its water
        for r_ in orient_ring(g):
            c=list(r_.coords)
            for a,b in zip(c,c[1:]):
                if math.dist(a,b)<.02:continue
                md=Point((a[0]+b[0])/2,(a[1]+b[1])/2);o=[WATER[i][1] for i in wt.query(md.buffer(.3)) if i!=n and WATER[i][0].distance(md)<.2]
                if abs(md.x+1200)<1 or abs(md.y-1700)<1:continue
                top=max(o) if o else .05 if k!='pool' else 0.
                if top>z+.01:tl(int(md.x//TS),int(md.y//TS)).setdefault('q',[]).append([k]+[round(v,3) for v in(*a,*b,z-.3,top)]+[0 if o or decks.buffer(.1).contains(md) else 1])
# earth banks: ruled surface between the outer edge (+.05) and the water line
allwater=unary_union([g for g,_,_ in WATER])
for o,wa,z in BANK:
    for p in polys(shapely.set_precision(o.difference(allwater),GRID),.05):
        p=p.intersection(unary_union(BANKP)) if BANKP else p
        for p in polys(p,.05):
            p=shapely.set_precision(p.segmentize(2.4),GRID)
            for p in polys(p,.05):
                v,t=tri(p);zz=[z-.12 if wa.distance(Point(v[i],v[i+1]))<.03 else .05 for i in range(0,len(v),2)];q=p.centroid;tl(int(q.x//TS),int(q.y//TS))['b'].append(dict(v=v,z=zz,t=t))
for b in BR:
    g=b['g'];q=g.centroid;v=[round(c,3) for p in shapely.geometry.polygon.orient(polys(g)[0],1).exterior.coords[:-1] for c in p];tl(int(q.x//TS),int(q.y//TS))['d'].append(v)
for a,x,y,r_,z in INST:tl(int(x//TS),int(y//TS)).setdefault('i',[]).append([a,x,y,r_,z])
for q in ROCK:tl(int(q[0]//TS),int(q[1]//TS)).setdefault('r',[]).append(q)
LAY={};RC=lambda r_:[(round(x,2),round(y,2)) for x,y in r_.coords[:-1]]
for s in S:LAY.setdefault(s['k'],[]).append(dict(o=RC(s['g'].exterior),h=[RC(h) for h in s['g'].interiors],m=s['m'],z=s['z'],r=round(s['r'],1)))
OUT=dict(levels=LEVEL,layers=LAY,water=[dict(o=RC(g.exterior),h=[RC(h) for h in g.interiors],z=z,k=k) for g,z,k in WATER],bridges=[dict(id=b['id'],name=b['name'],h=b['h'],w=b['w'],p=[(round(x,2),round(y,2)) for x,y in b['q']]) for b in BR],
    pits=PITS,rocks=ROCK,zebras=[[round(v,1) for v in z_] for z_ in ZEB],inst=INST,ext=list(EXT.bounds),tile=TS,tiles={f'{i}_{j}':t for (i,j),t in TL.items()})
tmp_=R+f'/data/ground2.{os.getpid()}.tmp'
with open(tmp_,'w') as f_:json.dump(OUT,f_,separators=(',',':'))
os.replace(tmp_,R+'/data/ground2.json')                  # whole or not at all: other agents read this file while it is written
import collections
print({k:round(sum(Polygon(p['o'],p['h']).area for p in v)) for k,v in LAY.items()})
tot=sum(s['g'].area for s in S);print('area placed',round(tot),'of',round(EXT.area),'MB',round(os.path.getsize(R+'/data/ground2.json')/1e6,1));U=[s['g'] for s in S];tr=STRtree(U);a,b=tr.query(U,predicate='overlaps');k=a<b;ov=[(round(U[i].intersection(U[j]).area,3),S[i]['k'],S[j]['k']) for i,j in zip(a[k],b[k])];print('overlaps >0.01 m2:',[o for o in ov if o[0]>.01][:10])
if '--pic' in sys.argv:
    from PIL import ImageDraw
    k=2.;I=Image.new('RGB',(int(2700*k),int(3400*k)),(255,0,255));d=ImageDraw.Draw(I);Q=lambda p:((p[0]+1200)*k,(1700-p[1])*k);CC={}
    PL=dict(water=(40,70,60),gr_mint=(191,224,214),gr_salmon=(233,180,172),gr_violet=(111,120,184),gr_pink=(217,165,204),gr_lilac=(167,139,181),gr_maroon=(140,85,90),gr_olive=(143,150,112),gr_clay=(181,86,63),gr_navy=(54,63,110),gr_cyan=(143,192,207),gr_courtblue=(74,102,168),gr_cream=(215,190,130),gr_brown=(110,85,75),gr_cycblue=(90,115,150),gr_cycred=(150,90,80),gr_pool=(60,150,160),gr_far=(111,120,87),gr_far2=(117,124,94),gr_far3=(106,114,83))
    def col(m):
        if m not in CC:CC[m]=PL.get(m) or tuple(int(v) for v in np.asarray(Image.open(f'{R}/tex/{m}_c.jpg').resize((8,8),Image.BOX)).reshape(-1,3).mean(0))
        return CC[m]
    for t in TL.values():
        for q in t['s']:
            v=[Q(p) for p in zip(q['v'][::2],q['v'][1::2])];c=col(q['m'])
            for i in range(0,len(q['t']),3):d.polygon([v[j] for j in q['t'][i:i+3]],fill=c)
        for w in t['w']:
            v=[Q(p) for p in zip(w['v'][::2],w['v'][1::2])]
            for i in range(0,len(w['t']),3):d.polygon([v[j] for j in w['t'][i:i+3]],fill=PL['water'])
    for m,z,g in MARK:
        for p in polys(g,.001):d.polygon([Q(q) for q in p.exterior.coords],fill=col(m)) if not p.interiors else [d.line([Q(q) for q in r_.coords],fill=col(m)) for r_ in [p.exterior,*p.interiors]]
    for b in C['buildings']:
        for o in b['outer']:d.polygon([Q(q) for q in o],fill=(170,120,100))
    for q in ROCK:x,y=Q(q);d.ellipse((x-1,y-1,x+1,y+1),fill=(240,230,200))
    for q in PITS:x,y=Q(q);d.ellipse((x-1,y-1,x+1,y+1),fill=(255,255,0))
    I.save(R+'/out/layout_ground_map.png');say('picture')
