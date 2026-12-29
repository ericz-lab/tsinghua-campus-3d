"""system python + shapely: cut the site into non-overlapping surfaces and place trees. Writes data/ground.json"""
import json,math,os,random
import numpy as np
from PIL import Image
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data');P=json.load(open(R+'/plan.json'))
EXT=box(-270,-372,262,272)
def polys(g):
    if g.is_empty:return []
    return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.6]
bld=unary_union([Polygon(o).buffer(0) for b in P['buildings'] for o in b['outer'] if len(o)>3])
for b in P['buildings']:
    for o in b['inner']:bld=bld.difference(Polygon(o).buffer(0))
W={'residential':9.5,'service':5.2,'cycleway':3.6,'footway':2.3,'steps':2.6,'pedestrian':3}
asp,walk,pave,water,grass=[],[],[],[],[]
for w in P['ways']:
    t,q=w['tags'],w['pts']
    if len(q)<2:continue
    if t.get('natural')=='water' and len(q)>3 :
        g=Polygon(q).buffer(0) if q[0]==q[-1] else LineString(q).buffer(4)
        water.append(g)
    h=t.get('highway')
    if h=='pedestrian' and q[0]==q[-1]:pave.append(Polygon(q).buffer(0));continue
    if h in W:
        g=LineString(q).buffer(W[h]/2,cap_style='round',join_style='round');(asp if h in('residential','service') else walk).append(g)
    if t.get('leisure')=='pitch':pass
# hand-placed paving read off the satellite picture
plaza=Polygon([(-29,-39.5),(-6.2,-38.2),(12.4,-37.2),(35.2,-35.2),(36.5,-55.5),(-27,-59.2)])
sun=Polygon([(-15.5,-181.6),(39.2,-176.6),(50,-176.5),(47.5,-200),(-3,-204.5)]);gatep=Polygon([(-9.5,-312.5),(11.5,-311),(9.5,-293),(3.4,-282),(-4,-282),(-8.6,-294)]);libp=Polygon([(47,103),(58.5,99.5),(70,107),(58,118.5),(50.5,121),(26,116.5),(25,104),(29,92),(38,84),(46,86)])
xtp=Polygon([(41,-172),(63,-169.5),(61,-164),(48,-155),(44.6,-124),(39.5,-124)])
pave=unary_union(pave+[plaza,sun,gatep,libp,xtp])
lawn=Polygon([(-22.0,-62.2),(31.6,-58.2),(39.0,-176.5),(-14.6,-181.5)])
water=unary_union(water).intersection(EXT);road=unary_union(asp).intersection(EXT);walk=unary_union(walk).intersection(EXT)
pitch=unary_union([Polygon(w['pts']).buffer(0) for w in P['ways'] if w['tags'].get('leisure')=='pitch' and len(w['pts'])>3])
bridges=unary_union([road,walk]).intersection(water)
water=water.difference(bridges.buffer(.6))
sol=unary_union([bld.buffer(.05),Polygon([(-5.6,-38.1),(11.8,-37.2),(11.0,-20),(-6.6,-21)])])
lawn=lawn.difference(sol)
pave=pave.difference(sol).difference(lawn).difference(water)
road=road.difference(sol).difference(lawn).difference(pave).difference(water)
walk=walk.difference(sol).difference(lawn).difference(pave).difference(road).difference(water)
pitch=pitch.intersection(EXT).difference(unary_union([sol,lawn,pave,road,walk,water]))
in_=pitch.buffer(-9);track=pitch.difference(in_)
apron=bld.buffer(1.1,join_style='mitre').difference(sol).difference(unary_union([lawn,pave,road,walk,water,pitch]))
used=unary_union([pitch,sol,lawn,pave,road,walk,water,apron]);plant=EXT.difference(used).buffer(-.02)
near_=[p for p in polys(plant) if p.area<1500 and p.distance(lawn)<.3]
lawn=unary_union([lawn]+near_).buffer(.03).buffer(-.03);plant=plant.difference(unary_union(near_).buffer(.03)) if near_ else plant
hard=unary_union([pave,road,walk])
S=lambda g:[dict(o=[(round(x,2),round(y,2)) for x,y in p.exterior.coords[:-1]],h=[[(round(x,2),round(y,2)) for x,y in r.coords[:-1]] for r in p.interiors]) for p in polys(g.simplify(.04))]
out=dict(track=S(track),field=S(in_),lawn=S(lawn),paving=S(pave),asphalt=S(road),sidewalk=S(walk),apron=S(apron),plant=S(plant),water=S(water),bridge=S(bridges.buffer(.6)))
# trees
rnd=random.Random(5);T=[]
def add(k,x,y,s=1.,v=None):T.append(dict(k=k,x=round(x,2),y=round(y,2),s=round(s,3),r=round(rnd.random()*360,1),v=rnd.randrange(12) if v is None else v))
def L(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
for a,b,n in(((-23.6,-66),(-16.6,-178),14),((33.6,-64),(40.4,-172),14)):
    for i in range(n):
        x,y=L(a,b,(i+.5)/n);add('ash',x+rnd.uniform(-.5,.5),y+rnd.uniform(-1.3,1.3),rnd.uniform(.82,1.1))
for x,y,s in((-11.8,-27.6,1.0),(16.6,-26.0,1.05),(-19.5,-31,.7),(-24.5,-22,.85),(25.5,-27.5,.9)):add('cedar',x,y,s)
for sx in(-1,1):   # junipers framing the gate (gate05, gate02)
    for x,y,s in((10.5,-296,.85),(13.5,-301,1.),(17.5,-297,1.1),(21.5,-302,1.05),(12.5,-290,.95),(9.5,-284,.9),(25.5,-298,1.),(18,-289,.9),(11.6,-305.5,.95),(15.4,-306.5,.85),(20,-307,.9)):add('juniper',.5+sx*x,y+rnd.uniform(-1,1)+sx*.6,s*1.45)
    for i in range(9):add('ash',-2+sx*6.6+rnd.uniform(-.4,.4),-280+i*9.6+rnd.uniform(-1,1),rnd.uniform(.85,1.1))
for i in range(18):add('ginkgo',-160+i*8.5,None or 0,1) if False else None
base=[(t['x'],t['y']) for t in T]
sat=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out','sat19.png')).convert('RGB') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out','sat19.png')) else None
sm=np.asarray(sat.resize((sat.width//4,sat.height//4),Image.BOX)).astype(float) if sat else None
def green(x,y):
    if sm is None:return 0,90
    i,j=int((240-y)*4.3714/4),int((x+194.2)*4.3714/4)
    if not(0<=i<sm.shape[0] and 0<=j<sm.shape[1]):return rnd.uniform(-6,6),80
    r,g,b=sm[max(0,i-1):i+2,max(0,j-1):j+2].reshape(-1,3).mean(0);return g-r,(r+g+b)/3
area=plant.buffer(-1.1);pts=list(base);nb=bld.buffer(3.4);keep=unary_union([Polygon([(-23,-64),(34,-62),(27,-21),(-18,-23)]),Polygon([(-31,-140),(-24,-62),(-20,-62),(-16,-180),(-28,-180)]),Polygon([(31,-60),(47,-60),(50,-172),(38,-178)]),Polygon([(-10,-318),(11,-318),(9,-180),(-8,-180)]),Polygon([(29,66),(60,66),(60,108),(27,114)])])
core=box(-120,-330,170,200);grid={}
def near(x,y,d):
    c=int(x//10),int(y//10)
    return any((x-a)**2+(y-b)**2<d*d for i in(-1,0,1) for j in(-1,0,1) for a,b in grid.get((c[0]+i,c[1]+j),()))
for a,b in base:grid.setdefault((int(a//10),int(b//10)),[]).append((a,b))
from shapely.prepared import prep
pa,pn,pk=prep(area),prep(nb),prep(keep);n=0
minx,miny,maxx,maxy=EXT.bounds
for _ in range(60000):
    x,y=rnd.uniform(minx,maxx),rnd.uniform(miny,maxy);p=Point(x,y)
    if not pa.contains(p) or pn.contains(p) or pk.contains(p):continue
    dg,br=green(x,y);k='juniper' if dg>4 else 'cedar' if dg>1.5 and rnd.random()<.35 else 'poplar' if rnd.random()<.3 else 'ash'
    if br>150:continue
    d={'juniper':3.6,'cedar':7,'ash':6.6,'poplar':6}[k]
    if near(x,y,d):continue
    add(k,x,y,rnd.uniform(.7,1.12));grid.setdefault((int(x//10),int(y//10)),[]).append((x,y));n+=1
    if n>1500:break
for i in range(5200):   # belt beyond the modelled area closes the horizon
    a=rnd.random()*2*math.pi;q=300+900*rnd.random()**1.25;x,y=q*math.cos(a),-50+q*1.12*math.sin(a)
    if not EXT.contains(Point(x,y)):add('poplar' if rnd.random()<.45 else 'ash',x,y,rnd.uniform(.9,1.3))
for w in P['ways']:   # willows lean over the north canal
    if w['tags'].get('natural')=='water' and len(w['pts'])>8:
        for i,(x,y) in enumerate(w['pts']):
            if 20<y<60 and rnd.random()<.35 and not near(x,y,5):add('willow',x,y+(-2 if y<40 else 2),rnd.uniform(.8,1))
out['trees']=T;json.dump(out,open(R+'/ground.json','w'))
import collections;print({k:round(sum(Polygon(p['o'],p['h']).area for p in v)) for k,v in out.items() if k!='trees'},collections.Counter(t['k'] for t in T))
s=2.2;im=Image.new('RGB',(int(532*s),int(644*s)),(60,60,60));from PIL import ImageDraw;d=ImageDraw.Draw(im);Q=lambda p:((p[0]+270)*s,(272-p[1])*s)
for k,c in dict(plant=(96,112,60),lawn=(80,160,50),paving=(200,190,175),asphalt=(105,105,108),sidewalk=(170,150,130),apron=(140,140,135),water=(60,110,150),bridge=(220,200,160)).items():
    for p in out[k]:
        d.polygon([Q(q) for q in p['o']],fill=c)
        for h in p['h']:d.polygon([Q(q) for q in h],fill=(150,70,60) if k!='plant' else (150,70,60))
    
for k in('paving','asphalt','sidewalk','lawn','water','bridge','apron'):
    for p in out[k]:d.polygon([Q(q) for q in p['o']],fill={'paving':(200,190,175),'asphalt':(105,105,108),'sidewalk':(170,150,130),'lawn':(80,160,50),'water':(60,110,150),'bridge':(220,200,160),'apron':(140,140,135)}[k]) if not p['h'] else None
for b in P['buildings']:
    for o in b['outer']:d.polygon([Q(q) for q in o],fill=(160,80,60))
for t in T:
    x,y=Q((t['x'],t['y']));r=2.4;d.ellipse((x-r,y-r,x+r,y+r),fill={'ash':(200,230,90),'juniper':(10,60,30),'cedar':(20,110,110),'poplar':(230,200,60),'willow':(255,120,200)}.get(t['k'],(255,255,255)))
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out','ground.png'))
