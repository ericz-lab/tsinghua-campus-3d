"""Where people, bicycles, cars and buses move on the web page -> web/public/c/routes.json (contract: flows/web_brief.md)
  venv python (numpy PIL shapely, no Blender):  blender/routes.py [--pic]     --pic draws out/rt_*.jpg
Run again whenever data/ground2.json, props.json or trees.json changed.
Method: 1 raster of surfaces and obstacles (4 cells per metre)  2 graph of the OSM ways per mode, every edge tested for a free corridor  3 many random closed walks without U-turns,
of which those are kept that best reproduce the density of the static figures of lay_props  4 for each one a lane (keep right), corners rounded, then dynamic programming over sideways shifts
5 exact check of the finished loops against outlines, water, trunks and the footprints of all placed things."""
import sys,os,json,math,glob,time,random,collections,heapq
import numpy as np,shapely
from shapely.geometry import Polygon,LineString,Point,box
from PIL import Image,ImageDraw,ImageFilter
Image.MAX_IMAGE_PIXELS=None
P=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));CACHE=P+'/out/layout_props_cache/';T0=time.time()
say=lambda *a:print(f'{time.time()-T0:5.1f}',*a,flush=True)
rnd=random.Random(1911)
C=json.load(open(P+'/data/campus.json'));G=json.load(open(P+'/data/ground2.json'));PROPS=json.load(open(P+'/data/props.json'));TREES=json.load(open(P+'/data/trees.json'));W=C['ways'];BD=Polygon(C['boundary']).buffer(0)
# ---------------------------------------------------------------- how many
WANT=dict(walk=(600,150),ride=(230,60),car=(45,14))                    # agents, loops
LEN=dict(walk=(250,660),ride=(600,1350),car=(1000,1500))
CARFREE=[box(-62,-318,66,-14),box(-135,-262,-14,-14),box(632,-430,748,-292),box(40,-262,175,-160)]   # old quad with 二校门 (research/people.md 6b), lawn before 主楼
# ---------------------------------------------------------------- 1 rasters
X0,Y0,X1,Y1,K=-840,-1170,1130,1100,4;NX,NY=(X1-X0)*K,(Y1-Y0)*K
NONE,PAVE,ASPH,COURT,GREEN,PLANT,PIT,WET,HOLE=range(9)
def canvas(v=0):im=Image.new('L',(NX,NY),v);return im,ImageDraw.Draw(im)
pt=lambda q:[((a-X0)*K,(Y1-b)*K) for a,b in q]
def fill(im,d,o,h,code):
    if len(o)<3:return
    if not h:d.polygon(pt(o),fill=code);return
    p=pt(o);xs=[a for a,_ in p];ys=[b for _,b in p];a,b=int(min(xs)),int(min(ys));w,k=int(max(xs))-a+2,int(max(ys))-b+2
    if a>NX or b>NY or a+w<0 or b+k<0:return
    m=Image.new('1',(w,k));e=ImageDraw.Draw(m);e.polygon([(x-a,y-b) for x,y in p],fill=1)
    for r in h:e.polygon([(x-a,y-b) for x,y in pt(r)],fill=0)
    im.paste(code,(a,b),m)
im,d=canvas();LAY=G['layers']
for kind,code in(('cover',GREEN),('floor',PAVE),('plant',PLANT),('lawn2',GREEN),('bank',WET),('paving',PAVE),('apron',PAVE),('walk',PAVE),('asphalt',ASPH),('court',COURT),('lawn',GREEN),('pitframe',PAVE),('pit',PIT),('slab',PAVE),('lake',WET),('water',WET),('pool',WET),('bridge',PAVE),('hole',HOLE)):
    for q in LAY.get(kind,()):fill(im,d,q['o'],q['h'],ASPH if kind=='bridge' and 'asphalt' in q['m'] else code)
SURF=np.asarray(im).copy()
# --- things that stand: exact shapes, used for the raster and again for the final check
def rect(b,x,y,r,s=1,g=0):
    c,n=math.cos(math.radians(r)),math.sin(math.radians(r));return [(x+(u*c-v*n),y+(u*n+v*c)) for u,v in((b[0]*s-g,b[1]*s-g),(b[2]*s+g,b[1]*s-g),(b[2]*s+g,b[3]*s+g),(b[0]*s-g,b[3]*s+g))]
def disc(x,y,r):return [(x+r*math.cos(a),y+r*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]+math.pi/8]
TRUNK=[];HEDGE=[]
_big=set('ash sophora plane poplar poplar_ca juniper cedar ginkgo redpine willow willow_hk elm robinia paulownia goldenrain oak eucommia horsechestnut metasequoia arborvitae maple lacebark magnolia'.split())
for q in TREES:
    k,x,y,s=q['k'],q['x'],q['y'],q['s']
    if k in('lotus','reed'):continue
    if k in('hedge_box','hedge_juniper'):HEDGE.append(rect((-1.02,-.38,1.02,.38),x,y,q['r'],s))
    elif k=='wisteria':continue                                         # climbs on the pergola, whose posts are in the props
    else:
        r=.3 if k in _big or k in('crabapple','peach') else .5 if k in('shrub_ball','rose') else 1.7 if k=='bamboo' else .75
        (TRUNK if r<.4 else HEDGE).append(disc(x,y,max(r,r*min(s,1.15))))
FOOT=[('lamp_ground',(-.12,-.1,.12,.1)),('lamp_',(-.14,-.14,.14,.14)),('bannerpole',(-.14,-.14,.14,.14)),('camera_',(-.16,-.16,.16,.16)),('sign_limit25',(-.2,-.2,.2,.2)),('person_stand_01',(-.55,-.29,.55,.29)),('bike_moped',(-.26,-.83,.26,.85)),('bike_trike',(-.52,-1.41,.52,1.43)),('bike_',(-.16,-.84,.16,.87)),('push_bike',(-.45,-.85,.4,.85))]
DIM={}
for f in glob.glob(CACHE+'dims_a_*.json'):DIM.update(json.load(open(f)))
def foot(a):
    for k,v in FOOT:
        if a.startswith(k):return v
    d=DIM.get(a);return (d[0],d[1],d[3],d[4]) if d else (-.5,-.5,.5,.5)
NW={'清华路':9.6,'新民路':7.6,'学堂路':7.6,'至善路':7.6,'明德路':7.4,'日新路':7,'紫荆路':7.5,'近春路':6.6,'熙春路':6.4,'光华路':8}
def width(w):
    h=w['tags']['highway'];return NW.get(w['tags'].get('name'),6) if h in('residential','unclassified') else dict(service=4.8,cycleway=3.2,footway=2.2,path=1.5,pedestrian=4,steps=2.4).get(h,2.2)
ROADL=[LineString(w['pts']) for w in W if w['tags'].get('highway') in('residential','unclassified') and len(w['pts'])>1];ROADT=shapely.STRtree(ROADL)
MOVING=('person_walk','rider_','jog_');PLACED=[];DROP=[];STAT=collections.defaultdict(list);BRIDGES=[]
def fixed(a,x,y,r):
    """False for the static copies of what moves on the page: walkers, riders, runners, vehicles standing in a lane"""
    if a.startswith(MOVING):STAT[a.split('_')[0]].append((x,y));return False
    if a.startswith(('campus_bus','car_','ev_','trike_cargo','coach')):
        for i in ROADT.query(Point(x,y),predicate='dwithin',distance=3. if a=='campus_bus' else 2.35):
            l=ROADL[i];s=l.project(Point(x,y));p,q=l.interpolate(max(s-1,0)),l.interpolate(min(s+1,l.length));t=math.degrees(math.atan2(q.y-p.y,q.x-p.x))-(r-90)
            if abs((t+90)%180-90)<12:DROP.append((a,x,y));STAT['car'].append((x,y));return False
    if a.startswith('push_bike'):
        i=ROADT.nearest(Point(x,y))
        if ROADL[i].distance(Point(x,y))<3.4:DROP.append((a,x,y));return False
    return True
for a,L in PROPS.items():
    for x,y,z,r,s in L:
        if a.startswith('bridge_'):
            D=DIM[a];BRIDGES.append((a,x,y,math.radians(r),D));rails=[D[0]+.2,D[3]-.2]
            if a=='bridge_west':rails=[-7.72,-4.95,-4.3,4.3,4.95,7.72]
            if a=='bridge_ermen':PLACED.append((a,rect((2.2,-5.2,3.7,-3.7),x,y,r)));rails=[-4,4]
            if a=='bridge_lian':rails=[-2.2,2.2]
            if a=='bridge_wang':continue                                  # kinked: its rails are left to the water beside them
            for u in rails:PLACED.append((a,rect((u-.22,D[1]*.96,u+.22,D[4]*.96),x,y,r)))
        elif fixed(a,x,y,r):PLACED.append((a,rect(foot(a),x,y,r,s)))

say('static figures',{k:len(v) for k,v in STAT.items()},'standing things',len(PLACED),'trunks',len(TRUNK),'hedges',len(HEDGE),'vehicles in the lanes',len(DROP))
im=Image.fromarray(SURF);d=ImageDraw.Draw(im)
for a,x,y,r,D in BRIDGES:                                                # the decks of the bridge models are wider than the ways
    if a!='bridge_wang':d.polygon(pt(rect((D[0]+.3,D[1],D[3]-.3,D[4]),x,y,math.degrees(r))),fill=ASPH if D[3]-D[0]>4.4 and a not in('bridge_lian','bridge_west') else PAVE)
    if a=='bridge_west':d.polygon(pt(rect((-4.2,D[1],4.2,D[4]),x,y,math.degrees(r))),fill=ASPH)
SURF=np.asarray(im).copy()
LB=lambda q,w:LineString(q).buffer(w/2,cap_style='square',join_style='mitre')
PASS=shapely.union_all([LB(w['pts'],width(w)+.6) for w in W if w['tags'].get('tunnel')=='building_passage' and w['tags'].get('highway')])
GATE=box(-7.4,-305.6,7.9,-302.4);BLD=[]
for b in C['buildings']:
    for i,o in enumerate(b['outer']):
        if len(o)<3:continue
        g=Polygon(o,[h for h in b['inner'] if len(h)>3 and Polygon(o).buffer(.1).contains(Polygon(h))]).buffer(0);
        if g.intersects(PASS):g=g.difference(PASS)
        if g.intersects(GATE):continue                                    # the old gate: its piers come from the scan
        BLD+=[q for q in(g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and not q.is_empty]
im,d=canvas()
for g in BLD:fill(im,d,g.exterior.coords,[h.coords for h in g.interiors],1)
for f in sorted(glob.glob(CACHE+'scan_*.npz')):                         # real geometry of the building modules between .16 and 1.9 m
    z=np.load(f);v=z['v'];q=np.c_[(v[:,0]-X0)*K,(Y1-v[:,1])*K];i=0
    for n in z['l'].tolist():d.polygon(q[i:i+n].ravel().tolist(),fill=1,outline=1);i+=n
SOLID=np.asarray(im).copy()
for q in TRUNK+HEDGE:d.polygon(pt(q),fill=1,outline=1)
for a,q in PLACED:d.polygon(pt(q),fill=1,outline=1)
m,e=canvas(1);fill(m,e,BD.buffer(-1).exterior.coords,[],0)
hard=np.maximum(np.asarray(im),np.asarray(m));hard=np.where(np.isin(SURF,(WET,HOLE,NONE)),1,hard).astype(np.uint8);HI=Image.fromarray(hard)
BLOCK={'walk':np.asarray(HI.filter(ImageFilter.MaxFilter(3))),'ride':np.asarray(HI.filter(ImageFilter.MaxFilter(5)))}
BLOCK['car']=np.asarray(Image.fromarray(BLOCK['ride']).filter(ImageFilter.MaxFilter(7)));BLOCK['bus']=BLOCK['car']      # half width 1.0 m and .25 m air
NEAR={k:np.asarray(Image.fromarray(BLOCK[k]).filter(ImageFilter.MaxFilter(3))) for k in('walk','ride','car')};NEAR['bus']=NEAR['car']   # one cell more: avoided where there is room
m,e=canvas()
for w in W:                                                            # middle of the roads: not for walkers
    if w['tags'].get('highway') in('residential','unclassified') and len(w['pts'])>1:e.line(pt(w['pts']),fill=1,width=int((width(w)-1.3)*K),joint='curve')
MID=np.asarray(m).copy();m,e=canvas()
for w in W:
    if w['tags'].get('highway') in('residential','unclassified') and len(w['pts'])>1:e.line(pt(w['pts']),fill=1,width=int(width(w)*K),joint='curve')
LANE=np.asarray(m).copy()                                              # carriageway, also where it crosses a paved square
COST=dict(walk=np.array([99,0,1.0,9,14,30,7,99,99],np.float32),ride=np.array([99,1.6,0,14,20,40,12,99,99],np.float32),car=np.array([99,5,0,40,40,60,30,99,99],np.float32));COST['bus']=COST['car']
BIG=1e4
def cell(x,y):return np.clip(((x-X0)*K).astype(np.int32),0,NX-1),np.clip(((Y1-y)*K).astype(np.int32),0,NY-1)
def ground_cost(mode,x,y):
    i,j=cell(x,y);c=COST[mode][SURF[j,i]]+BIG*BLOCK[mode][j,i]
    c=c+4*NEAR[mode][j,i]
    return c+5*MID[j,i] if mode=='walk' else np.where((LANE[j,i]>0)&(c<BIG/2),np.minimum(c,.2)+4*NEAR[mode][j,i],c)
say('rasters')
# ---------------------------------------------------------------- 2 graph
def resample(p,step):
    p=np.asarray(p,float);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(1,round(s[-1]/step));t=np.linspace(0,s[-1],n+1);return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def tang(p,closed=False):
    t=np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0);return t/np.maximum(np.hypot(*t.T),1e-9)[:,None]
def lanes(p,base,mode,half=4.,closed=False,bend=.25,pull=.10,step=.25):
    """dynamic programming: sideways shift per point of p (1 m apart), measured to the right; returns shifts, worst cost"""
    t=tang(p,closed);n=np.c_[t[:,1],-t[:,0]];o=np.arange(-half,half+.01,step);X=p[:,0:1]+n[:,0:1]*o;Y=p[:,1:2]+n[:,1:2]*o;c=ground_cost(mode,X,Y)+pull*np.minimum(np.abs(o-base[:,None]),9)**1.5
    q=np.stack([X,Y],-1);dq=(np.roll(q,-1,0)-q)
    if not closed:dq[-1]=dq[-2] if len(dq)>1 else t[-1]
    f=(dq*t[:,None]).sum(-1);c=c+np.where(f<.3,40,0)                    # the shifted line must not run backwards on the inside of a bend
    m=len(o);mv=2 if mode in('walk','ride') else 1;pen=np.array([bend*k*k*(1 if mode=='walk' else 3) for k in range(-mv,mv+1)],np.float32)[:,None]
    reps=[(c,None)]
    if closed:h=min(60,len(p));c=np.concatenate([c[-h:],c,c[:h]])
    N=len(c);S=c[0].copy();B=np.zeros((N,m),np.int8);pad=np.full((2*mv+1,m),1e7,np.float32)
    for i in range(1,N):
        A=pad.copy()
        for k in range(-mv,mv+1):
            if k<0:A[k+mv,:k]=S[-k:]
            elif k>0:A[k+mv,k:]=S[:-k]
            else:A[mv]=S
        A+=pen;b=A.argmin(0);B[i]=b-mv;S=A[b,np.arange(m)]+c[i]
    j=int(S.argmin());r=np.empty(N,int)
    for i in range(N-1,-1,-1):r[i]=j;j=j-B[i,j]
    v=c[np.arange(N),r]
    if closed:r=r[h:N-h];v=v[h:N-h]
    return o[r],v
INNER=BD.buffer(-3.5)
EXTRA=[dict(id=-1,tags=dict(highway='footway',name='through the old gate'),pts=[[.21,-281.83],[.3,-296],[.5,-304],[.9,-309],[1.98,-312.63]])]
class Graph:
    def __init__(s,mode,ok):
        s.mode=mode;cnt=collections.Counter();ways=[w for w in W+EXTRA if w['tags'].get('highway') and len(w['pts'])>1 and w['tags'].get('area')!='yes' and w['tags'].get('layer','0')[0]!='-' and ok(w)];key=lambda q:(round(q[0],1),round(q[1],1))
        for w in ways:
            for i,q in enumerate(w['pts']):cnt[key(q)]+=2 if i in(0,len(w['pts'])-1) else 1
        s.E=[]                                                          # directed: (from,to,pts,way,offset,reverse index)
        for w in ways:
            q=[w['pts'][0]];
            for p in w['pts'][1:]:
                q.append(p)
                if cnt[key(p)]>1:
                    if len(q)>1:s.add(q,w,key)
                    q=[p]
        s.out=collections.defaultdict(list)
        for i,e in enumerate(s.E):s.out[e[0]].append(i)
        s.prune()
    def add(s,q,w,key):
        L=sum(math.dist(a,b) for a,b in zip(q,q[1:]))
        if L<.3:return
        l=LineString(q)
        if not INNER.contains(l):                                      # cut at the edge of the campus (or at a closed gate): a dead end
            l=l.intersection(INNER);l=max(l.geoms,key=lambda g:g.length) if hasattr(l,'geoms') and len(l.geoms) else l
            if l.is_empty or l.length<6 or l.geom_type!='LineString':return
            q=[tuple(round(v,2) for v in c) for c in l.coords]
        p=resample(q,1.);v=w['tags'];one=v.get('oneway')=='yes' and v['highway']!='footway' and s.mode!='walk';f=s.profile(p,w);g=None if one else s.profile(p[::-1],w)
        i=len(s.E)
        if f is not None:s.E.append((key(q[0]),key(q[-1]),np.array(q,float),w,f,i+1 if g is not None else -1))
        if g is not None:s.E.append((key(q[-1]),key(q[0]),np.array(q[::-1],float),w,g,i if f is not None else -1))
    def profile(s,p,w):
        """where to keep on this edge: metres to the right of the centre line; None when nothing gets through"""
        mode,h=s.mode,w['tags']['highway'];hw=width(w)/2;t=tang(p);n=np.c_[t[:,1],-t[:,0]];k=slice(4,-4) if len(p)>14 else slice(None);o=np.arange(0,8.6,.25)
        i,j=cell(p[k,0:1]+n[k,0:1]*o,p[k,1:2]+n[k,1:2]*o);q=SURF[j,i];free=BLOCK[mode if mode!='bus' else 'car'][j,i]==0;road=h in('residential','unclassified')
        a=(q==ASPH)|(q==PAVE)&(o<(hw if road else 1));e=np.where(a.all(1),o[-1],o[np.argmin(a,1)]);ext=min(float(np.median(e)),hw+1.2)               # width of the carriageway on this side
        if mode=='walk':
            if road:
                g=((q==PAVE)&free).mean(0);c=np.where((g>.55)&(o>hw*.7))[0]
                if len(c):b=c[0];c=c[(c-b)==np.arange(len(c))];f=float(o[c[min(len(c)//2,4)]])
                else:f=max(ext-.45,1.)
            else:f=min(.65,hw*.6) if h!='service' else max(min(ext,3.)-.9,.4)
        elif mode=='ride':f=max(min(ext,hw+.6)-1.05,.5) if h in('residential','unclassified','service') else .7 if h=='cycleway' else .4
        else:
            other=-o;i,j=cell(p[k,0:1]+n[k,0:1]*other,p[k,1:2]+n[k,1:2]*other);b=np.isin(SURF[j,i],(ASPH,))|(np.isin(SURF[j,i],(PAVE,))&(o<(hw if road else .3)));e2=np.where(b.all(1),o[-1],o[np.argmin(b,1)]);tot=ext+float(np.median(e2))
            if tot<(5. if mode=='car' else 4.6):return None
            f=float(np.clip(ext/2,1.35,2.5)) if w['tags'].get('oneway')!='yes' else 0.
        r,v=lanes(p,np.full(len(p),f),mode,half=5. if road and mode=='walk' else 3.5) if mode!='walk' or not road else lanes(p+n*f,np.zeros(len(p)),mode,half=3.)
        return None if v[3 if len(p)>16 else 0:-3 if len(p)>16 else None].max()>=BIG/2 or (mode=='walk' and np.mean(np.minimum(v,60))>12) or (mode=='ride' and np.mean(np.minimum(v,60))>9) else f
    def prune(s):
        """ends of paths go: nobody has to turn round"""
        alive=set(range(len(s.E)))
        for i in list(alive):
            if s.E[i][5]>=0 and (s.E[i][5]>=len(s.E) or s.E[s.E[i][5]][5]!=i):s.E[i]=(*s.E[i][:5],-1)
        und=collections.Counter(e[0] for e in s.E);turn={i for i in alive if s.mode=='walk' and s.E[i][5]>=0 and und[s.E[i][1]]==1 and s.E[i][4]+s.E[s.E[i][5]][4]>=1.05 and LineString(s.E[i][2]).length>12};stop={s.E[i][1] for i in turn};s.turn=turn
        for _ in range(200):
            o=collections.Counter();inn=collections.Counter();und=collections.defaultdict(set)
            for i in alive:e=s.E[i];o[e[0]]+=1;inn[e[1]]+=1;und[e[0]].add(i if e[5]<0 or e[5]>i else e[5]);und[e[1]].add(i if e[5]<0 or e[5]>i else e[5])
            dead={i for i in alive if not o[s.E[i][1]] or not inn[s.E[i][0]] or len(und[s.E[i][1]])<2 and s.E[i][1] not in stop or len(und[s.E[i][0]])<2 and s.E[i][0] not in stop}
            if not dead:break
            alive-=dead
        s.out={k:[i for i in v if i in alive] for k,v in s.out.items()};s.alive=alive;s.len=[LineString(e[2]).length for e in s.E];s.bad=set();s.nx={};lim=math.cos(math.radians(dict(walk=150,ride=125,car=115,bus=115)[s.mode]))
        for i in alive:
            a=s.dirn(i,-1);s.nx[i]=[j for j in s.out.get(s.E[i][1],()) if j!=s.E[i][5] and float(a@s.dirn(j,0))>lim]+([s.E[i][5]] if i in turn else [])
    def dirn(s,i,end):
        l=LineString(s.E[i][2]);m=min(4.,l.length);a,b=(l.interpolate(l.length-m),l.interpolate(l.length)) if end else (l.interpolate(0),l.interpolate(m));v=np.array([b.x-a.x,b.y-a.y]);return v/max(np.hypot(*v),1e-9)
    def way(s,i,goal,used=(),pen=5,limit=1e9):
        """shortest way from directed edge i to directed edge goal (both given edges excluded from the answer's start, goal excluded)"""
        Q=[(0,i,-1)];seen={}
        while Q:
            c,a,fr=heapq.heappop(Q)
            if a in seen:continue
            seen[a]=fr
            if a==goal and fr!=-1:
                r=[];a=fr
                while a!=i:r.append(a);a=seen[a]
                return r[::-1]
            if c>limit:return None
            for b in s.nx[a]:
                if b not in seen and (a,b) not in s.bad:heapq.heappush(Q,(c+s.len[b]*(pen if b in used or s.E[b][5] in used else 1),b,a))
                elif b==goal and b==i and (a,b) not in s.bad and a!=i:
                    seen[b]=seen.get(b);r=[]
                    while a!=i:r.append(a);a=seen[a]
                    return r[::-1]
        return None
hwy=lambda w:w['tags']['highway'];free_=lambda w:w['tags'].get('access') not in('private','no')
carfree=lambda w:any(z.contains(Point(q)) for z in CARFREE for q in(LineString(w['pts']).interpolate(.5,normalized=True).coords[0],)) and hwy(w)=='service' or w['tags'].get('motorcar')=='no'
OKW=dict(walk=lambda w:free_(w) and hwy(w) in('footway','path','pedestrian','service','residential','unclassified','cycleway'),
  ride=lambda w:free_(w) and hwy(w) in('service','residential','unclassified','cycleway') and w['tags'].get('bicycle')!='no',
  car=lambda w:free_(w) and hwy(w) in('residential','unclassified','service') and w['tags'].get('service') is None and not carfree(w))
OKW['bus']=OKW['car']
GR={}
for m_ in('walk','ride','car','bus'):
    GR[m_]=g=Graph(m_,OKW[m_]);say('graph',m_,'directed edges',len(g.E),'in loops',len(g.alive),'km',round(sum(g.len[i] for i in g.alive)/2000,1))
# ---------------------------------------------------------------- 3 geometry of one loop
RMIN=dict(walk=.6,jog=1.5,ride=2.,car=5.,bus=6.);SIG=dict(walk=.75,ride=1.9,car=3.6,bus=4.2);WIN=dict(walk=9,ride=14,car=22,bus=26)
def smooth(p,sig):
    """closed gaussian, points 1 m apart"""
    k=np.arange(-int(4*sig)-1,int(4*sig)+2);w=np.exp(-k*k/(2*sig*sig));w/=w.sum();return sum(np.roll(p,-j,0)*v for j,v in zip(k,w))
def ringstep(p,step):
    q=np.r_[p,p[:1]];s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=max(8,round(s[-1]/step));t=np.arange(n)*s[-1]/n;return np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]
def radius(p,a=1):
    """turning radius from three points a steps apart"""
    u,v=p-np.roll(p,a,0),np.roll(p,-a,0)-p;c=u[:,0]*v[:,1]-u[:,1]*v[:,0];w=np.roll(p,-a,0)-np.roll(p,a,0);r=np.hypot(*u.T)*np.hypot(*v.T);return np.where((u*v).sum(1)<-.6*r,0,r*np.hypot(*w.T)/np.maximum(2*np.abs(c),1e-9))       # 0: a spike, straight back
def raw(g,E,jit):
    """the lane of every edge joined up; the little loops that a shift makes on the inside of a corner are cut off"""
    q=[]
    for z,i in enumerate(E):
        e=g.E[i];p=e[2]
        if isinstance(jit,list):                                           # cars and buses: metres of swing before and after every corner, gone 30 m from it
            p=resample(p,2.);l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];w=lambda d:np.clip((30-d)/18,0,1);t=tang(p);q+=list(p+np.c_[t[:,1],-t[:,0]]*(e[4]+jit[z-1]*w(l)*(l<l[-1]/2)+jit[z]*w(l[-1]-l)*(l>=l[-1]/2))[:,None]);continue
        f=e[4]+jit*(1 if e[4]>.8 or g.mode!='walk' else .5);d=np.diff(p,axis=0);l=np.hypot(*d.T);d=d[l>.02]/l[l>.02][:,None];a=p[:-1][l>.02];b=p[1:][l>.02];n=np.c_[d[:,1],-d[:,0]]*f
        for u,v in zip(a+n,b+n):q+=[u,v]
    q=np.array(q);k=np.r_[True,np.hypot(*np.diff(q,axis=0).T)>.01];q=q[k];n=len(q)
    for turn in range(2):                                                 # second round with another start, for the seam
        i=0;q=np.roll(q,-(len(q)//2),0);out=[]
        while i<len(q)-1:
            a,b=q[i],q[i+1];j1=i+2;L=0
            while j1<len(q)-1 and L<WIN[g.mode]:L+=math.dist(q[j1-1],q[j1]);j1+=1
            c,dd=q[i+2:j1],q[i+3:j1+1];m=min(len(c),len(dd));hit=None
            if m>0:
                c,dd=c[:m],dd[:m];r=b-a;s_=dd-c;den=r[0]*s_[:,1]-r[1]*s_[:,0];w=c-a
                with np.errstate(all='ignore'):t=(w[:,0]*s_[:,1]-w[:,1]*s_[:,0])/den;u=(w[:,0]*r[1]-w[:,1]*r[0])/den
                h=np.where((np.abs(den)>1e-9)&(t>0)&(t<1)&(u>=0)&(u<=1))[0]
                for z in h[::-1]:                                      # only what is really a corner, not a crossing further on
                    y=a+r*t[z]
                    if math.dist(y,b)+sum(math.dist(q[i+1+v],q[i+2+v]) for v in range(z+1))+math.dist(c[z],y)<WIN[g.mode]*1.6:hit=z;x=y;break
            out.append(a)
            if hit is not None:q=q.copy();i=i+2+hit;q[i]=x
            else:i+=1
        out.append(q[-1]);q=np.array(out)
    return q
def blocked(mode,p):i,j=cell(p[:,0],p[:,1]);return BLOCK[mode][j,i]>0
_o=np.array(sorted(((a*.25,b*.25) for a in range(-5,6) for b in range(-5,6)),key=lambda t:math.hypot(*t)))
def repair(p,mode):
    """points that clip a corner go to the nearest free cell, their neighbours follow"""
    for _ in range(6):
        b=np.where(blocked(mode,p))[0]
        if not len(b):break
        p=p.copy()
        for i in b:
            q=p[i]+_o;f=np.where(~blocked(mode,q))[0]
            if len(f):p[i]=q[f[0]]
        n=(np.roll(p,1,0)+np.roll(p,-1,0)+2*p)/4;k=blocked(mode,n);m=np.zeros(len(p),bool)
        for d in range(-3,4):m[(b+d)%len(p)]=True
        p=np.where((m&~k)[:,None],n,p)
    return p
def relax(p,mode,rmin,it=160):
    """rounds the corners that are too tight, never into something"""
    for k in range(it):
        if k%12==0:p=ringstep(p,.5)
        w=radius(p,2)<rmin*1.12
        if not w.any():break
        for s_ in(1,2,3,4):w=w|np.roll(w,1)|np.roll(w,-1) if s_<(4 if mode=='walk' else 5) else w
        n=p+.5*(np.roll(p,1,0)+np.roll(p,-1,0)-2*p)*w[:,None];b=blocked(mode,n)&~blocked(mode,p);p=np.where(b[:,None],p,n)
    return ringstep(p,.5)
def loop(g,E,jit=0.,soft=1.,fix=0):
    """finished centre line of a closed list of edges, 0.5 m steps; or the place where it fails"""
    mode=g.mode;sig=SIG[mode]*soft;p=ringstep(smooth(ringstep(raw(g,E,jit),1.),sig),1.);o,v=lanes(p,np.zeros(len(p)),mode,half=4.,closed=True)
    if v.max()>=BIG/2:return None,p[int(v.argmax())]
    t=tang(p,True);q=p+np.c_[t[:,1],-t[:,0]]*o[:,None]
    if mode in('car','bus'):return ringstep(smooth(ringstep(q,1.),sig),.5),None        # as in corner(): never bent back by force
    q=repair(ringstep(q,.5),mode)
    for sg in(sig*1.4,sig*.7):
        n=smooth(q,sg);w=blocked(mode,(n)).astype(float)
        if w.any():w=np.clip(smooth(w[:,None],4.)[:,0]*4,0,1)
        q=n*(1-w[:,None])+q*w[:,None]
    q=relax(ringstep(q,.5),mode,RMIN[mode]*soft)
    if fix:q=repair(q,mode)
    return ringstep(q,.5),None                                           # good() decides, with the exact shapes
# ---------------------------------------------------------------- exact shapes for the last check
OBS=dict(building=[g for g in BLD],water=[Polygon(q['o'],q['h']).buffer(0) for q in G['water']],hole=[Polygon(q['o'],q['h']).buffer(0) for q in LAY.get('hole',())],trunk=[Polygon(q) for q in TRUNK],hedge=[Polygon(q) for q in HEDGE],thing=[Polygon(q) for _,q in PLACED])
DECK=shapely.union_all([Polygon(rect((D[0],D[1],D[3],D[4]),x,y,math.degrees(r))) for a,x,y,r,D in BRIDGES]+[Polygon(q['o'],q['h']).buffer(0) for q in LAY['bridge']])
shapely.prepare(DECK);TREE={k:shapely.STRtree(v) for k,v in OBS.items()};BODY=dict(walk=.2,jog=.22,ride=.32,car=.92,bus=1.12)
def hits(p,mode):
    """per kind: which points of the line come closer than half a body width to something"""
    q=shapely.points(p);r={}
    for k,t in TREE.items():
        i=np.unique(t.query(q,predicate='dwithin',distance=BODY[mode])[0])
        if k in('water','hole') and len(i):i=i[~shapely.dwithin(DECK,q[i],0)]
        r[k]=i
    i,j=cell(p[:,0],p[:,1]);r['walls and steps (scan)']=np.where(SOLID[j,i]>0)[0];r['outside']=np.where(~shapely.contains(BD,q))[0];return r
def thin(p):
    """from 0.5 m steps to 2.5 m on the straight, 1.5 m in bends, 1 m in tight corners"""
    r=np.minimum(radius(p,2),radius(p,4));o=[0];n=len(p)
    while True:
        i=o[-1];k=next((k for k,lim in((5,22),(4,12),(3,4)) if r[np.arange(i,i+k+1)%n].min()>lim),2)
        if i+k>=n:
            if n-i<2 and len(o)>4:o.pop()
            break
        o.append(i+k)
    return p[o]
ZS=np.array([0,0,0,0,.05,.05,-.03,0,0])
import runpy as _rpq;_QFW=_rpq.run_path(P+'/blender/patch_qingfen.py')['WALK_Z']                 # raised squares and service road of 清芬园
def height(p):
    i,j=cell(p[:,0],p[:,1]);z=ZS[SURF[j,i]].copy()
    for a,x,y,r,D in BRIDGES:
        c,s_=math.cos(r),math.sin(r);u=(p[:,0]-x)*c+(p[:,1]-y)*s_;v=-(p[:,0]-x)*s_+(p[:,1]-y)*c;w=(D[3]-D[0])/2 if a!='bridge_west' else 4.5;on=(np.abs(u)<w)&(np.abs(v)<D[4]);z[on]=.02
        k=2.6 if a=='bridge_qinghua_e' else 1.6 if a in('bridge_zhishan','bridge_jinchun_n','bridge_jinchun_s','bridge_xichun_n','bridge_xichun_s') else 0
        if k:z[on&(np.abs(u)>w-k)]=.16
        if a=='bridge_west':z[(np.abs(np.abs(u)-6.3)<1.5)&(np.abs(v)<13)]=.03
    q=np.hypot((p[:,0]-112)/21,(p[:,1]-215)/18);m=(q<1)&(z>=.05);z[m]=.05+1.9*np.cos(math.pi/2*q[m])**2
    for k_ in np.nonzero((p[:,0]>285)&(p[:,0]<410)&(p[:,1]>160)&(p[:,1]<300))[0]:
        w_=_QFW(float(p[k_,0]),float(p[k_,1]));z[k_]=z[k_] if w_ is None else max(w_,z[k_])
    return z
ROUTES=dict(walk=[],jog=[],ride=[],car=[],bus=[]);DENSE=collections.defaultdict(list)
def emit(kind,q,n,v,k=None):
    p=thin(q);z=height(p);z=np.where(np.abs(np.roll(z,1)-np.roll(z,-1))>.05,(np.roll(z,1)+z+np.roll(z,-1))/3,z);R=dict(p=[(lambda f:int(f) if f==int(f) else f)(round(float(t),2)) for a in np.c_[p,z] for t in a],n=int(n),v=round(v,2))
    if k:R['k']=k
    ROUTES[kind].append(R)
def good(q,mode):
    p=thin(q);p=resample(np.r_[p,p[:1]],.5);h=hits(p,mode);b=[i for k in h for i in h[k]];return (not b),(p[b[0]] if b else None)
LANES_=[];GAP=2.65                                                      # finished centre lines of cars and buses: opposite ones keep this apart
def oncoming(q):
    """the first point of q that comes closer than GAP to a finished line (or to itself) that runs against it; a left turn across a lane is not that"""
    a=q[::3];ta=tang(q,True)[::3]
    for b in LANES_+[q]:
        tb=tang(b,True)[::2];b=b[::2];T=shapely.STRtree(shapely.points(b));i,j=T.query(shapely.points(a),predicate='dwithin',distance=GAP);k=np.unique(i[(ta[i]*tb[j]).sum(1)<-.94])
        if len(k)>2:return a[k[0]]
    return None
TIGHT=dict(walk=.45,ride=1.5,car=3.4,bus=3.8)
def made(g,E,jit=0.):
    """loop() with its corners as round as the place allows; checked with the exact shapes"""
    f=None
    for soft,fix,j in((1,0,0),(.75,0,0),(.6,1,0)):
        q,f1=loop(g,E,jit+j,soft,fix)
        if q is None:
            f=f if f is not None else f1
            return None,f
        ok,f1=good(q,g.mode);t=thin(q);R=np.where(np.hypot(*(np.roll(t,-1,0)-t).T)<.4,0,radius(t));i=int(R.argmin())
        if ok and R[i]>=TIGHT[g.mode]:
            return q,None
        f=f if f is not None else f1 if not ok else t[i]
    return None,f
SWING=dict(bus=(0,-.5,-.9,-1.3),car=(0,-.5,-1.))                       # metres to the left of the lane: how far a vehicle may swing out before a narrow corner
def corner(g,a,b):
    """which ways of driving bring a vehicle from edge a into edge b, smallest swing first"""
    A,B=g.E[a],g.E[b];res=[];m=g.mode;pa=resample(A[2],1.)[-40:];pb=resample(B[2],1.)[:40];pad=lambda x:np.r_[x[:1]-(x[1]-x[0])*np.arange(20,0,-1)[:,None],x,x[-1:]+(x[-1]-x[-2])*np.arange(1,21)[:,None]]
    for v in SWING[m]:
        p,q=[c+np.c_[t[:,1],-t[:,0]]*(e[4]+v) for c,e in((pa,A),(pb,B)) for t in(tang(c),)]
        a_,b_=p[-14:],q[:14];D=np.hypot(a_[:,None,0]-b_[None,:,0],a_[:,None,1]-b_[None,:,1]);i,k=np.unravel_index(D.argmin(),D.shape);x=np.r_[p[:len(p)-len(a_)+i+1],q[k:]]
        if len(x)<12:continue
        c=smooth(pad(resample(x,1.)),SIG[m])[20:-20];o,w=lanes(c,np.zeros(len(c)),m,half=4.)
        if w[3:-3].max()>=BIG/2:continue
        t=tang(c);y=smooth(pad(c+np.c_[t[:,1],-t[:,0]]*o[:,None]),SIG[m])[20:-20];z=y[4:-4]
        if len(z)<4 or not any(len(k) for k in hits(resample(z,.5),m).values()) and radius(y,2)[4:-4].min()>TIGHT[m]+.3:
            res.append(v)
            if A[3]['tags'].get('name')==B[3]['tags'].get('name') and v==0 and A[3]['tags'].get('name'):break
    return res
def turns(g):
    g.turn_={(a,b):corner(g,a,b) for a in sorted(g.alive) for b in g.nx[a]};g.bad|={k for k,v in g.turn_.items() if not v};say(g.mode,'turns',len(g.turn_),'not possible',len(g.bad))
def drive(g,E,tries=5):
    """a loop for a car or a bus: a corner that fails gets the next swing; when none is left the corner is banned"""
    for _ in range(tries):
        K=[(a,b) for a,b in zip(E,E[1:]+E[:1])];no=[k for k in K if k in g.bad]
        if no:return None,None
        q,f=loop(g,E,[g.turn_[k][0] for k in K])
        if q is None:o=[f]
        else:
            p=thin(q);f=resample(np.r_[p,p[:1]],.5);h=hits(f,g.mode);b=[f[i] for k in h for i in h[k]]+[p[i] for i in np.where(radius(p)<TIGHT[g.mode])[0]];o=[]
            for x in b:
                if not any(math.dist(x,y)<8 for y in o):o.append(x)
            if not o:x=oncoming(q);return (q,None) if x is None else (None,x)
        for x in o:
            d=[math.dist(g.E[i][2][-1],x) for i in E];k=K[int(np.argmin(d))];g.turn_[k]=g.turn_[k][1:]
            if not g.turn_[k]:g.bad.add(k)
    return None,None
# ---------------------------------------------------------------- 4 which loops
CS=20.;GX,GY=int((X1-X0)/CS)+1,int((Y1-Y0)/CS)+1
def spread(P,w,sig):
    """points -> smooth density on 20 m cells"""
    A=np.zeros((GY,GX));np.add.at(A,(((P[:,1]-Y0)/CS).astype(int).clip(0,GY-1),((P[:,0]-X0)/CS).astype(int).clip(0,GX-1)),w);k=np.arange(-6,7);f=np.exp(-(k*CS)**2/(2*sig*sig));f/=f.sum()
    for ax in(0,1):A=np.apply_along_axis(lambda v:np.convolve(v,f,'same'),ax,A)
    return A
def at(A,x,y):return A[int((y-Y0)/CS),int((x-X0)/CS)]
def closed_walk(g,wt,lo,hi):
    """random walk that never turns back, closed by the shortest unused way"""
    e=rnd.choices(g.L_,wt)[0];E=[e];L=g.len[e];goal=rnd.uniform(lo,hi)*.55;used={e}
    while L<goal:
        c=[j for j in g.nx[E[-1]] if (E[-1],j) not in g.bad]
        if not c:return None
        a=g.dirn(E[-1],-1);w=[g.wt[j]**.8*(.07 if j in used or g.E[j][5] in used else 1)*(.5 if j==g.E[E[-1]][5] else .6+float(a@g.dirn(j,0))*.4+.02)+1e-6 for j in c];j=rnd.choices(c,w)[0];E.append(j);used.add(j);L+=g.len[j]
    r=g.way(E[-1],E[0],used,limit=(hi-L)*3+50)
    if r is None:return None
    E+=r[:-1] if r and r[-1]==E[0] else r;L=sum(g.len[j] for j in E);u=collections.Counter(min(j,g.E[j][5]) if g.E[j][5]>=0 else j for j in E);again=sum(g.len[j]*(c-1) for j,c in u.items())
    if not lo<=L<=hi or again>.38*L or max(collections.Counter(E).values())>1:return None
    return E
def choose(mode,T,agents,count,tries,clip,jitter,speed,kinds=None):
    g=GR[mode];g.L_=sorted(g.alive);mid=[g.E[i][2][len(g.E[i][2])//2] for i in g.L_];mx=T.max();g.wt=np.zeros(len(g.E))
    for i,m in zip(g.L_,mid):g.wt[i]=at(T,*m)/mx+.02
    wt=[g.wt[i]*g.len[i] for i in g.L_];cand=[];seen=set();lo,hi=LEN[mode]
    for _ in range(tries):
        E=closed_walk(g,wt,lo,hi)
        if E and frozenset(E) not in seen:seen.add(frozenset(E));cand.append(E)
    M=[]
    for E in cand:
        q=np.concatenate([resample(g.E[i][2],8.)[:-1] for i in E]);M.append((spread_fast(q)).ravel())
    M=np.array(M,np.float32);nn=(M*M).sum(1);A=np.zeros(M.shape[1],np.float32);t=T.ravel().astype(np.float32)*agents/T.sum();dead=np.zeros(len(cand),bool);got=[];why=collections.Counter()
    while len(got)<count and not dead.all():
        c=M@(t-A);n=np.clip(c/nn,*clip);gain=2*n*c-n*n*nn;gain[dead]=-1e9;b=int(gain.argmax());dead[b]=True;E=cand[b]
        if any((x,y) in g.bad for x,y in zip(E,E[1:]+E[:1])):why['known bad']+=1;continue
        q,f=made(g,E,rnd.uniform(-jitter,jitter))
        if q is None:
            why['blocked']+=1;d=[math.dist(g.E[i][2][-1],f) for i in E];i=int(np.argmin(d));why[(round(float(f[0]),-1),round(float(f[1]),-1))]+=1
            if d[i]<12 and len(E)>1:g.bad.add((E[i],E[(i+1)%len(E)]))
            continue
        A+=M[b]*float(n[b]);got.append((q,float(n[b]),E))
    if not got:say(mode,'NOTHING',why.most_common(9));return got
    k=agents/sum(n for _,n,_ in got);tot=0;N=[]
    for _,n,_ in got:tot+=n*k;m=max(1,int(round(tot-sum(N))));N.append(m)
    for (q,_,E),n in zip(got,N):emit(mode,q,n,speed(),kinds(q) if kinds else None);DENSE[mode].append(q)
    say(mode,'candidates',len(cand),'loops',len(got),'agents',sum(N),'given up',{k_:v for k_,v in why.items() if isinstance(k_,str)},[x for x in why.most_common(7) if not isinstance(x[0],str)]);return got
def cars(T,agents,count,rounds=45):
    """loops one after the other, every lane of a road for one loop only: no car catches up with or merges into another loop"""
    g=GR['car'];g.L_=sorted(g.alive);mx=T.max();g.wt=np.zeros(len(g.E));into=collections.defaultdict(list);got=[];A=np.zeros(T.size);t=T.ravel()/T.sum();why=collections.Counter()
    for i in g.L_:
        g.wt[i]=at(T,*g.E[i][2][len(g.E[i][2])//2])/mx+.05
        for j in g.nx[i]:into[j].append(i)
    for _ in range(rounds):
        if len(got)==count:break
        c=[]
        for _ in range(150):
            E=closed_walk(g,[g.wt[i]*g.len[i] for i in g.L_],*LEN['car'])
            if E:m=spread_fast(np.concatenate([resample(g.E[i][2],8.)[:-1] for i in E])).ravel();c.append((float(m@np.maximum(t-A/count,0))/math.sqrt(float(m@m)),len(c),E))
        c.sort(reverse=True)
        for _,_,E in c[:5]:
            q,f=drive(g,E)
            if q is None:
                why['blocked' if f is None else 'oncoming']+=1
                if f is not None:d=[math.dist(g.E[i][2][-1],f) for i in E];i=int(np.argmin(d));g.bad.add((E[i],E[(i+1)%len(E)]))
                continue
            got.append((q,E));LANES_.append(q);A+=spread_fast(q[::16]).ravel()
            for e in E:
                for e in(e,g.E[e][5]):
                    if e>=0 and (e in E or g.E[e][4]+g.E[g.E[e][5]][4]<3.):g.wt[e]=0;g.bad|={(i,e) for i in into[e]}       # a narrow road: one direction only
            break
    L=[len(q) for q,_ in got];o=0;N=[]
    for i,l in enumerate(L):n=round(agents*sum(L[:i+1])/sum(L))-o;o+=n;N.append(n)
    for (q,E),n in zip(got,N):emit('car',q,n,5.6+rnd.uniform(-.3,.3));DENSE['car'].append(q)
    say('car loops',len(got),'agents',sum(N),'given up',dict(why))
def spread_fast(q):
    A=np.zeros((GY,GX));i,j=((q[:,1]-Y0)/CS).astype(int).clip(1,GY-2),((q[:,0]-X0)/CS).astype(int).clip(1,GX-2)
    for a in(-1,0,1):
        for b in(-1,0,1):np.add.at(A,(i+a,j+b),(.25 if not a and not b else .125 if not a or not b else .0625))
    return A/len(q)
# who walks where, as in lay_props
VIS=[f'person_walk_{i:02d}' for i in(0,1,2,3,4,5,6,7,8,9,10,13,14,15)];STU=[f'person_walk_{i:02d}' for i in(0,1,2,8,9,15,10)];RES=[f'person_walk_{i:02d}' for i in(7,14,15,5,6,13,9,1)]
VZ=[box(-60,-330,75,-25),box(-215,-75,-60,-25),box(-500,-270,-270,-90),box(-770,-450,-560,-400),box(-560,-440,-20,-300)]
def pool(q):
    m=q.mean(0);P_=shapely.points(q[::20])
    if np.mean([any(z.contains(p) for z in VZ) for p in P_])>.5:return VIS
    x,y=m
    return RES if x<-60 and y<-430 or x<-240 and y>60 or 60<x<330 and y<-480 else STU
def static(k):
    p=np.array([q for q in STAT[k] if INNER.contains(Point(q))]);i,j=cell(p[:,0],p[:,1]);return p[SURF[j,i]!=COURT]
walkers=static('person');DENSER=[(box(-60,-330,75,-25),1.8),(box(150,560,420,960),1.25),(box(230,-160,330,330),1.25)]   # the places everybody looks at
A=spread(walkers,np.array([max([k for g,k in DENSER if g.contains(Point(q))],default=1.) for q in walkers]),24.);A+=A.sum()*.06/A.size
TRACKWALK=15
choose('walk',A,WANT['walk'][0]-TRACKWALK,WANT['walk'][1]-3,2600,(2,9),.22,lambda:rnd.uniform(1.0,1.38),pool)
A=spread(static('rider'),1.,40.);A+=A.sum()*.1/A.size;choose('ride',A,*WANT['ride'],1100,(2,7),.3,lambda:rnd.uniform(3.3,4.7))
# ---------------------------------------------------------------- buses: the published loops (research/people.md 6a), by the places they pass
OUTER=[(847,-150),(930,-430),(700,-690),(430,-705),(90,-456),(-130,-474),(-198,-409),(-440,-428),(-490,-105),(-420,228),(-180,243),(0,753),(330,770),(499,645),(511,440),(700,331)]
INNER_=[(847,-150),(590,-291),(430,-297),(-198,-409),(-440,-428),(-490,-105),(-420,228),(-180,243),(50,258),(255,390),(300,606),(440,589),(511,440),(700,331)]
def through(g,V):
    """the shortest closed way past the places, main roads first"""
    c=[];co=[l*(1 if hwy(e[3])!='service' else 1.6) for l,e in zip(g.len,g.E)];real,g.len=g.len,co
    for x,y in V:d=sorted((LineString(g.E[i][2]).distance(Point(x,y)),i) for i in g.alive);c.append([i for t,i in d[:10] if t<d[0][0]+4])
    best=None
    for s0 in c[0]:
        S={s0:(0,[s0])}
        for a in c[1:]+[[s0]]:
            N={}
            for i,(l,E) in S.items():
                for j in a:
                    r=[] if j==i else g.way(i,j,set(E),3.)
                    if r is None:continue
                    if j!=i:r=r+[j]
                    k=l+sum(co[x]*(3 if x in E or g.E[x][5] in E else 1) for x in r)
                    if j not in N or N[j][0]>k:N[j]=(k,E+r)
            S=N
        for l,E in S.values():
            if best is None or l<best[0]:best=(l,E[:-1] if E[-1]==E[0] else E)
    g.len=real;return best and best[1]
g=GR['bus'];turns(g)
# clockwise only: the other way round needs the north lane of Qinghua Road, where people queue in front of the old gate
for nm,V in(('outer',OUTER[::-1]),('inner',INNER_[::-1])):
    L0=0;q=None
    for t in range(9):
        E=through(g,V)
        if E is None:say('bus',nm,'no way');break
        L=sum(g.len[i] for i in E);L0=L0 or L
        if L>1.4*L0:say('bus',nm,'only with long detours');break
        q,f=drive(g,E)
        if q is not None:emit('bus',q,2,5.,['campus_bus']);DENSE['bus'].append(q);LANES_.append(q);say('bus',nm,round(L),'m, first choice',round(L0));break
        if q is None and f is None:say('bus',nm,round(L),'m: corners banned',len(g.bad))
        if f is not None:say('bus',nm,'meets itself or the other line at',np.round(f));d=[math.dist(g.E[i][2][-1],f) for i in E];i=int(np.argmin(d));g.bad.add((E[i],E[(i+1)%len(E)]))
if len(ROUTES['bus'])==1:ROUTES['bus'][0]['n']=4
g=GR['car'];turns(g);q=np.concatenate([resample(g.E[i][2],10.) for i in g.alive if hwy(g.E[i][3])!='service']);A=spread(np.array(STAT['car']),1.,70.);A=A/A.sum()+spread(q,1/len(q),40.);cars(A,*WANT['car'])
# ---------------------------------------------------------------- runners
def stadium(cx,cy,a,r,half,rr=None):
    if rr is None:t=np.r_[np.linspace(0,math.pi,60),np.linspace(math.pi,2*math.pi,60)];p=np.c_[r*np.cos(t),r*np.sin(t)+np.where(np.arange(120)<60,half,-half)]
    else:p=np.array(box(-r,-half,r,half).buffer(-rr,join_style='mitre').buffer(rr,quad_segs=16).exterior.coords)[::-1][:-1]
    c,s_=math.cos(math.radians(a)),math.sin(math.radians(a));p=np.c_[cx+p[:,0]*c-p[:,1]*s_,cy+p[:,0]*s_+p[:,1]*c]
    if shapely.LinearRing(p).is_ccw is False:p=p[::-1]
    return ringstep(p,.5)
TR_=[('西大操场',lambda i:stadium(-176.4,150,3.35,36.5+1.22*(i+.5),42.195),6),('东大操场',lambda i:stadium(669.8,224.6,2.4,36.5+1.22*(i+.5),42.195),8),('紫荆操场',lambda i:stadium(432.2,691.5,3.45,39.6+1.6+1.22*(i+.5),73.9+2+1.22*(i+.5),8.6+1.2*i),5)]
for nm,f,nl in TR_:                                                    # numbers of lay_ground.track()
    n=0
    for i in range(nl-1):
        if n==3:break
        q=f(i);ok,w=good(q,'jog')
        if not ok:say('track',nm,'lane',i+1,'blocked at',np.round(w));continue
        emit('jog',q,(6,6,5)[n],(3.3,3.0,2.7)[n]+rnd.uniform(-.1,.1));DENSE['jog'].append(q);n+=1
    for i in range(nl-1,2,-1):
        q=f(i);ok,w=good(q,'walk')
        if ok:emit('walk',q,5,1.3,STU);DENSE['walk'].append(q);break
        say('track',nm,'outer lane',i+1,'blocked at',np.round(w))
RIV=[Polygon(w['pts']).buffer(0) for w in W if w['tags'].get('natural')=='water' and w['tags'].get('water')=='river'];RV=shapely.union_all(RIV);g=GR['walk'];g.L_=sorted(g.alive);near={i:max(0.,1-RV.distance(LineString(g.E[i][2]).interpolate(.5,normalized=True))/22) for i in g.L_}
g.wt=np.full(len(g.E),.01)
for i in g.L_:g.wt[i]+=near[i]
c=[]
for _ in range(500):
    E=closed_walk(g,[g.wt[i]*g.len[i] for i in g.L_],900,2400)
    if E:L=sum(g.len[i] for i in E);c.append((sum(g.len[i]*(near[i]>0) for i in E)/L,E))
c.sort(key=lambda t:-t[0]);taken=collections.Counter();n=0
while c and n<5:
    k=max(range(len(c)),key=lambda k:c[k][0]-.5*sum(g.len[i]*min(taken[i],1) for i in c[k][1])/sum(g.len[i] for i in c[k][1]));sh,E=c.pop(k);q,_=made(g,E,.1)
    if q is not None:q=relax(q,'walk',RMIN['jog'])
    if q is None or not good(q,'jog')[0]:continue
    emit('jog',q,(5,5,3,3,3)[n],rnd.uniform(2.6,3.1));DENSE['jog'].append(q);n+=1;taken.update(E);say('river run',round(len(q)/2),'m, beside the water',round(sh,2))
def room(q):t=tang(q,True);n=np.c_[t[:,1],-t[:,0]];return float(np.mean([blocked('walk',q+n*o) for o in(-1.3,-.9,.9,1.3)]))
o=sorted((room(q),i) for i,q in enumerate(DENSE['walk']) if ROUTES['walk'][i].get('k')==STU and radius(thin(q)).min()>.7)[:10]
for _,i in o:ROUTES['walk'][i]['k']=STU+['push_bike_00','push_bike_01']                     # bikes pushed along: only where there is room beside the line
say('walk loops with pushed bikes',len(o),'agents on them',sum(ROUTES['walk'][i]['n'] for _,i in o),'share of the strip +-1.3 m that is not free',np.round([a for a,_ in o],3).tolist())
# ---------------------------------------------------------------- 5 check and write
OUT_=P+'/web/public/c/routes.json';json.dump(ROUTES,open(OUT_+'.tmp','w'),separators=(',',':'));os.replace(OUT_+'.tmp',OUT_);say('written',round(os.path.getsize(OUT_)/1e6,2),'MB')
def traffic(P):
    """smallest distance between lines of cars and buses that run against each other, and metres of lane that two loops share"""
    D=[resample(np.r_[p,p[:1]],1.) for p in P];T_=[tang(p) for p in D];cross=[];lo=(99,None);sh=collections.Counter()
    for a in range(len(D)):
        for b in range(a,len(D)):
            i,j=shapely.STRtree(shapely.points(D[b])).query(shapely.points(D[a]),predicate='dwithin',distance=6);c=(T_[a][i]*T_[b][j]).sum(1);d=np.hypot(*(D[a][i]-D[b][j]).T);k=np.where(c<-.94)[0];cross+=[tuple(np.round(D[a][z]/8).astype(int)*8) for z in np.unique(i[(np.abs(c)<.94)&(d<1)])]
            m=np.full(len(D[a])+4,99.);np.minimum.at(m,i[k],d[k]);m=np.lib.stride_tricks.sliding_window_view(m,5).max(1);k=int(m.argmin())       # side by side for 5 m or more
            if m[k]<99:lo=min(lo,(round(float(m[k]),2),tuple(np.round(D[a][k]).tolist())),key=lambda t:t[0])
            if a!=b:sh[a,b]+=len(np.unique(i[(c>.9)&(d<2)]))
    return lo,{k:v for k,v in sh.items() if v},len(set(cross))
P_=[np.array(r['p']).reshape(-1,3)[:,:2] for k in('car','bus') for r in ROUTES[k]];lo,sh,cr=traffic(P_);nc=len(ROUTES['car']);say('oncoming cars and buses at least',lo,'m apart; places where lines cross',cr,'; lanes shared (m): car/car',{k:v for k,v in sh.items() if k[1]<nc},'with a bus',sum(v for k,v in sh.items() if k[1]>=nc))
NAMES=['none','paving','asphalt','court','lawn','planting','tree pit','water','hole']
for kind,L in ROUTES.items():
    if not L:continue
    tot=0;bad=collections.Counter();S=collections.Counter();R=[];ln=[];st=[]
    for r in L:
        p=np.array(r['p']).reshape(-1,3)[:,:2];q=np.r_[p,p[:1]];d=np.hypot(*np.diff(q,axis=0).T);ln.append(d.sum());st+=[d.min(),d.max()];f=resample(q,.5);h=hits(f,kind);tot+=len(f);i,j=cell(f[:,0],f[:,1]);S.update(NAMES[t] for t in SURF[j,i]);R.append(radius(p,1).min())
        if kind=='walk':bad['middle of a road']+=int(MID[j,i].sum())
        for k,v in h.items():bad[k]+=len(v)
    R=np.sort(R);say(f'{kind}: {len(L)} loops, {sum(r["n"] for r in L)} agents, {sum(ln)/1000:.1f} km, loop {min(ln):.0f}-{max(ln):.0f} m, steps {min(st):.2f}-{max(st):.2f} m, tightest corner per loop min {R[0]:.2f} median {R[len(R)//2]:.2f} m, under the limit {int((R<RMIN[kind]).sum())}');print('      ground %',{k:round(100*v/tot,2) for k,v in S.most_common()},' touched %',{k:round(100*v/tot,3) for k,v in bad.items()})
E_=lambda q:np.concatenate([np.array(r['p']).reshape(-1,3)[:,:2] for r in q])
if '--pic' in sys.argv:
    pal=np.array([(250,250,250),(228,223,214),(185,185,190),(235,205,205),(208,226,193),(184,212,168),(170,150,120),(150,190,225),(60,60,60)],np.uint8)
    PICS=dict(all=(-780,-1160,1060,1090,.95),quad=(-70,-335,130,-20,7),liujiao=(180,-60,420,320,5),zijing=(180,570,560,1000,4),jianhua=(320,-545,540,-370,8),zhulou=(560,-420,870,-130,5.5),west=(-780,-460,-200,20,3))
    for nm,(x0,y0,x1,y1,k) in PICS.items():
        a,b,c_,e=int((x0-X0)*K),int((Y1-y1)*K),int((x1-X0)*K),int((Y1-y0)*K);im=pal[SURF[b:e,a:c_]].copy();im[hard[b:e,a:c_]>0]=(150,140,135);im[SOLID[b:e,a:c_]>0]=(110,100,100);im=Image.fromarray(im).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.BOX if k<K else Image.NEAREST);d=ImageDraw.Draw(im)
        for kind,col in(('walk',(200,0,160)),('jog',(255,120,0)),('ride',(0,90,255)),('car',(225,0,0)),('bus',(110,0,150))):
            for r in ROUTES[kind]:
                p=np.array(r['p']).reshape(-1,3)[:,:2];q=[((x-x0)*k,(y1-y)*k) for x,y in np.r_[p,p[:1]]];d.line(q,fill=col,width=1 if k<2 else 2)
                if k>2:
                    n=len(p);s_=rnd.randrange(n)
                    for t in range(r['n']):                                # agents as arrows at one moment
                        i=(s_+t*n//r['n'])%n;x,y=q[i];u,v=q[(i+1)%n];l=math.hypot(u-x,v-y) or 1;u,v=(u-x)/l,(v-y)/l;z=k*dict(walk=.7,jog=.7,ride=1.,car=2.3,bus=3.5)[kind];w=z*.5;d.polygon([(x+u*z,y+v*z),(x-u*z-v*w,y-v*z+u*w),(x-u*z+v*w,y-v*z-u*w)],fill=col,outline=(0,0,0))
        im.save(f'{P}/out/rt_{nm}.jpg',quality=92)
    say('pictures out/rt_*.jpg')
