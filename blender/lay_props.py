"""Every bicycle, seat, lamp, sign, monument, car and person of the campus -> data/props.json {asset:[[x,y,z,rot_deg,scale],..]}  (rot turns the asset's -y front CCW)
  venv python (numpy PIL shapely):  blender/lay_props.py [--pic]          (--pic draws the placement over satellite crops: out/layout_props_*.jpg)
  first, and again after a zone or asset file changed:  blender -b -P blender/lay_props.py -- scan MODULE     (z_*, auditorium.. : what stands on the ground, doors; a_* : asset sizes)  -> out/layout_props_cache
Rules: evidence first (research/bikes seats people street .md, a_monuments.AT, cars seen on the satellite picture); every object is tested against the ground surfaces (data/ground2.json),
the real geometry of all building modules between z .16 and 1.9 m, the trunks and shrubs of data/trees.json and everything placed before it."""
import re,sys,os,math,json,time,random,collections,glob
P=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));CACHE=P+'/out/layout_props_cache/';os.makedirs(CACHE,exist_ok=True)
import numpy as np
if 'scan' in sys.argv:                                              # ============ inside Blender
    os.environ['LV']='0';os.environ['WEB']='1';sys.path.insert(0,P+'/blender')
    import bpy,importlib,re,preview,kit;from mathutils import Matrix
    m=sys.argv[-1];t=time.time();preview.reset()
    if m.startswith('a_'):
        M=importlib.import_module(m);R={}
        for n,f in M.ASSETS.items():
            o=f(0);c=np.array([o.matrix_basis@v.co for v in o.data.vertices]);R[n]=[round(float(v),3) for v in (*c.min(0),*c.max(0))];bpy.data.objects.remove(o)
        json.dump(R,open(CACHE+'dims_'+m+'.json','w'))
        if hasattr(M,'AT'):json.dump(dict(at=M.AT,sure=sorted(M.AT_SURE)),open(CACHE+'at.json','w'))
        print('SCAN',m,len(R));sys.exit()
    import context;kit.PLAIN['mk_door']=((1,0,0),1,0);_l=context.leafdoor
    def leaf(b,x0,x1,z0,z1,y,*a,**k):
        _l(b,x0,x1,z0,z1,y,*a,**k);b.face([(x0,y-.2,z0),(x1,y-.2,z0),(x1,y-.2,z1),(x0,y-.2,z1)],'mk_door')
    context.leafdoor=leaf;M=importlib.import_module(m);M.build();bpy.context.view_layer.update()
    x,y,r=getattr(M,'PLACE',(0,0,0));PM=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(r),4,'Z');V=[];L=[];D=[]
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        me=o.data;W=np.array(PM@o.matrix_world);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        dr=[bool(q and re.search('door',q.name,re.I)) for q in me.materials]
        for p in me.polygons:
            c=co[list(p.vertices)];a,b=c[:,2].min(),c[:,2].max()
            if a<1.9 and b>.16:V.append(c[:,:2]);L.append(len(c))
            if dr and dr[p.material_index] and a<3.2 and b-a>1.2:
                N=np.cross(c[1]-c[0],c[2]-c[0]);N=N/(np.linalg.norm(N)+1e-9)
                if abs(N[2])<.3:q=c.mean(0);D.append((q[0],q[1],a,N[0],N[1]))
    np.savez_compressed(CACHE+'scan_'+m,v=np.concatenate(V),l=np.array(L,np.int32),doors=np.array(D,np.float32).reshape(-1,5));print('SCAN',m,len(L),'doors',len(D),round(time.time()-t,1),flush=True);sys.exit()
import shapely,shapely.affinity,shapely.ops
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None;T0=time.time();say=lambda *a:print(round(time.time()-T0,1),*a,flush=True)
rnd=random.Random(1911);rng=np.random.default_rng(1911)
C=json.load(open(P+'/data/campus.json'));G=json.load(open(P+'/data/ground2.json'));TREES=json.load(open(P+'/data/trees.json'));BD=Polygon(C['boundary']).buffer(0);W=C['ways']
B={b['id']:b for b in C['buildings']}
# ================================================================== 1 maps, 4 cells per metre
X0,Y0,X1,Y1,K=-840,-1170,1130,1100,4;NX,NY=(X1-X0)*K,(Y1-Y0)*K
NONE,PAVE,ASPH,COURT,GREEN,PIT,WATER=range(7)
def canvas(v=0):im=Image.new('L',(NX,NY),v);return im,ImageDraw.Draw(im)
pt=lambda q:[((a-X0)*K,(Y1-b)*K) for a,b in q]
def maps():
    f=CACHE+'maps.npz';src=[P+'/data/ground2.json',P+'/data/trees.json',os.path.abspath(__file__)]+glob.glob(CACHE+'scan_*.npz')
    if os.path.exists(f) and all(os.path.getmtime(f)>os.path.getmtime(q) for q in src if 'lay_props' not in q):return dict(np.load(f))
    im,d=canvas()
    for kind,code in(('cover',GREEN),('floor',PAVE),('plant',GREEN),('lawn2',GREEN),('bank',GREEN),('paving',PAVE),('apron',PAVE),('walk',PAVE),('asphalt',ASPH),('court',COURT),('lawn',GREEN),('pitframe',PAVE),('pit',PIT),('slab',PAVE),('lake',WATER),('water',WATER),('pool',WATER),('bridge',PAVE)):
        for q in G['layers'].get(kind,()):
            if not q['h']:d.polygon(pt(q['o']),fill=code)
            else:                                                     # holes: draw in a small image of its own
                p=pt(q['o']);xs=[a for a,_ in p];ys=[b for _,b in p];a,b=int(min(xs)),int(min(ys));w,h=int(max(xs))-a+2,int(max(ys))-b+2
                if a>NX or b>NY or a+w<0 or b+h<0:continue
                m=Image.new('1',(w,h));e=ImageDraw.Draw(m);e.polygon([(x-a,y-b) for x,y in p],fill=1)
                for r in q['h']:e.polygon([(x-a,y-b) for x,y in pt(r)],fill=0)
                im.paste(code,(a,b),m)
    surf=np.asarray(im).copy()
    im,d=canvas()                                                    # 1 building outline, 2 real geometry
    for b in C['buildings']:
        for o in b['outer']:
            if len(o)>2:d.polygon(pt(o),fill=1)
        for o in b['inner']:
            if len(o)>2:d.polygon(pt(o),fill=0)
    for f_ in sorted(glob.glob(CACHE+'scan_*.npz')):
        z=np.load(f_);v=z['v'];q=np.c_[(v[:,0]-X0)*K,(Y1-v[:,1])*K];i=0
        for n in z['l']:d.polygon([tuple(r) for r in q[i:i+n]],fill=2,outline=2);i+=n
    solid=np.asarray(im).copy()
    np.savez_compressed(f,surf=surf,solid=solid);say('maps drawn');return dict(surf=surf,solid=solid)
MP=maps();SURF,SOL=MP['surf'],MP['solid']
def cell(x,y):return np.clip(((np.asarray(x)-X0)*K).astype(int),0,NX-1),np.clip(((Y1-np.asarray(y))*K).astype(int),0,NY-1)
def surf(x,y):i,j=cell(x,y);return SURF[j,i]
def solid(x,y):i,j=cell(x,y);return SOL[j,i]
say('maps',{k:int((SURF==i).sum()/16) for i,k in enumerate('none pave asph court green pit water'.split())},'solid m2',int((SOL==2).sum()/16))
# doors: clusters of door faces and ends of footpaths at a wall
DOOR=[]
for f in glob.glob(CACHE+'scan_*.npz'):
    for x,y,z,nx,ny in np.load(f)['doors']:
        if not any((x-a)**2+(y-b)**2<9 for a,b,*_ in DOOR):DOOR.append((float(x),float(y),float(nx),float(ny)))
BP=[(b['id'],Polygon(b['outer'][0]).buffer(0)) for b in C['buildings'] if len(b['outer'][0])>3];BT=shapely.STRtree([p for _,p in BP])
for w in W:
    if w['tags'].get('highway') in('footway','steps','path','service'):
        for q in(w['pts'][0],w['pts'][-1]):
            k=BT.nearest(Point(q));p=BP[k][1]
            if p.distance(Point(q))<2.5 and not any((q[0]-a)**2+(q[1]-b)**2<16 for a,b,*_ in DOOR):
                e=p.exterior.interpolate(p.exterior.project(Point(q)));DOOR.append((e.x,e.y,0,0))
say('doors',len(DOOR))
# ================================================================== 2 what may stand where
DIM={}
for f in glob.glob(CACHE+'dims_a_*.json'):DIM.update(json.load(open(f)))
DIM.update(hedge_box_0=[-1.02,-.38,0,1.02,.38,.8],hedge_box_1=[-1.02,-.38,0,1.02,.38,.8],shrub_ball_0=[-.55,-.55,0,.55,.55,1.],shrub_ball_1=[-.45,-.45,0,.45,.45,.8],rose_0=[-.45,-.45,0,.45,.45,1.2],rose_1=[-.4,-.4,0,.4,.4,1.])   # plants of the raised rose garden stand above the ground: they are placed here
AT=json.load(open(CACHE+'at.json'))
FOOT=[('lamp_',(-.14,-.14,.14,.14)),('lamp_ground',(-.12,-.1,.12,.1)),('bannerpole',(-.14,-.14,.14,.14)),('camera_',(-.16,-.16,.16,.16)),('sign_limit25',(-.2,-.2,.2,.2)),('person_walk',(-.27,-.36,.27,.32)),('person_walk_03',(-.45,-.5,.38,.35)),('person_walk_10',(-.38,-.5,.45,.27)),('person_stand_01',(-.55,-.29,.55,.29)),
  ('rider_',(-.33,-.86,.33,.88)),('jog_',(-.3,-.5,.3,.5)),('bike_',(-.16,-.84,.16,.87)),('bike_moped',(-.26,-.83,.26,.85)),('bike_trike',(-.52,-1.41,.52,1.43)),('campus_bus',(-1.15,-3.5,1.15,3.5)),('rail_',None)]
def foot(a):
    d=DIM[a];b=(d[0],d[1],d[3],d[4])
    for k,v in FOOT:
        if v and a.startswith(k):b=v
    return b
_F={a:foot(a) for a in DIM}
def rect(b,x,y,r,s=1,g=0):
    c,n=math.cos(math.radians(r)),math.sin(math.radians(r));return Polygon([(x+(u*c-v*n),y+(u*n+v*c)) for u,v in((b[0]*s-g,b[1]*s-g),(b[2]*s+g,b[1]*s-g),(b[2]*s+g,b[3]*s+g),(b[0]*s-g,b[3]*s+g))])
class Grid:
    def __init__(s,c=8):s.c=c;s.d=collections.defaultdict(list)
    def keys(s,q):a,b,c,d=q.bounds;return [(i,j) for i in range(int(a//s.c),int(c//s.c)+1) for j in range(int(b//s.c),int(d//s.c)+1)]
    def add(s,q,*t):
        for k in s.keys(q):s.d[k].append((q,*t))
    def hits(s,q):
        for k in s.keys(q):
            for t in s.d.get(k,()):
                if t[0].intersects(q):yield t
OCC=Grid();TR=Grid()
_big=set('ash sophora plane poplar poplar_ca juniper cedar ginkgo redpine willow willow_hk elm robinia paulownia goldenrain oak eucommia horsechestnut metasequoia arborvitae maple lacebark magnolia'.split())
for q in TREES:
    k,x,y,s=q['k'],q['x'],q['y'],q['s']
    if k in('lotus','reed'):continue
    if k in('hedge_box','hedge_juniper'):TR.add(rect((-1.02,-.38,1.02,.38),x,y,q['r'],s),k)
    elif k=='wisteria':TR.add(box(x-5.5,y-2.2,x+5.5,y+2.2),k)
    else:TR.add(Point(x,y).buffer((.42 if k in('plane','poplar','willow','willow_hk') else .34 if k in _big else .3 if k in('crabapple','peach') else .55 if k=='shrub_ball' else 1.9 if k=='bamboo' else 1.0)*min(s,1.15),4),k)
# carriageways: nothing stands on them
WIDTH={'清华路':9.4,'新民路':8.,'学堂路':8.,'至善路':7.6,'明德路':8.,'紫荆路':8.,'日新路':8.,'光华路':8.,'近春路':6.6,'熙春路':6.}
def hw(w):return (WIDTH.get(w['tags'].get('name'),6.4) if w['tags']['highway'] in('residential','unclassified') else 3.4)/2
im,d=canvas();im2,d2=canvas();im3,d3=canvas();im4,d4=canvas()
for w in W:
    h=w['tags'].get('highway')
    if h in('residential','unclassified'):n=int(hw(w)*2*K);d.line(pt(w['pts']),fill=1,width=n,joint='curve');d4.line(pt(w['pts']),fill=1,width=max(int((hw(w)*2-4.2)*K),6),joint='curve')
    elif h in('service',) :d.line(pt(w['pts']),fill=2,width=int(3.2*K),joint='curve') if len(w['pts'])<2 or w['pts'][0]!=w['pts'][-1] else None
    elif h in('footway','path','cycleway'):d2.line(pt(w['pts']),fill=1,width=int(1.6*K))
for x,y,nx,ny in DOOR:X,Y=pt([(x,y)])[0];r=2.1*K;d3.ellipse([X-r,Y-r,X+r,Y+r],fill=1)
for a,b,c_,e in((-7,-318,8,-275),(-13,-319,-9.6,-311),(7,-315,11,-307)):q=pt([(a,b),(c_,e)]);d3.rectangle([q[0][0],q[1][1],q[1][0],q[0][1]],fill=1)
COREM=np.asarray(im4).copy();ROADM,WALKM,DOORM=np.asarray(im).copy(),np.asarray(im2).copy(),np.asarray(im3).copy()
def lattice(b,x,y,r,s=1,step=.28):
    u=np.linspace(b[0]*s,b[2]*s,max(2,int((b[2]-b[0])*s/step)+2));v=np.linspace(b[1]*s,b[3]*s,max(2,int((b[3]-b[1])*s/step)+2));u,v=np.meshgrid(u,v);c,n=math.cos(math.radians(r)),math.sin(math.radians(r));return x+u*c-v*n,y+u*n+v*c
HARDS=(PAVE,ASPH,COURT);ANY=(PAVE,ASPH,COURT,GREEN);WHY=collections.Counter()
def can(a,x,y,r,s=1,on=HARDS,g=.08,tree=.12,road=0,walk=0,door=0,part=1.,core=1):
    """road: 0 keep off roads and service lanes, 1 service lanes allowed, 2 everything allowed; walk=1: keep the middle of footpaths free; door=1 keep doors free; part: share of the footprint that must lie on `on`"""
    X,Y=lattice(_F[a],x,y,r,s);i,j=cell(X,Y);q=SURF[j,i];ok=np.isin(q,on)
    if ok.mean()<part or (q==WATER).any() or (q==NONE).any():WHY['ground']+=1;return False
    if SOL[j,i].any():WHY['solid']+=1;return False
    if road<2:
        m=ROADM[j,i]
        if (m==1).any() or road<1 and (m==2).any():WHY['road']+=1;return False
    elif core and COREM[j,i].any():WHY['middle of the road']+=1;return False                         # parked things leave the middle of a road open
    if walk and WALKM[j,i].any() or door and DOORM[j,i].any():WHY['walk/door']+=1;return False
    p=rect(_F[a],x,y,r,s,g)
    if any(True for _ in TR.hits(p.buffer(tree) if tree else p)):WHY['tree']+=1;return False
    if any(True for _ in OCC.hits(p)):WHY['object']+=1;return False
    return True
OUT=collections.defaultdict(list);TAG=collections.Counter()
ZS={PAVE:0.,ASPH:-.012,COURT:0.,GREEN:.05,PIT:-.03,NONE:0.,WATER:0.}
LAWN=Polygon([(-22.8,-57.5),(25.5,-55),(31,-100),(37.5,-150),(41.5,-179.8),(38,-182.5),(18.7,-185.5),(-3.2,-186),(-11.5,-184.3),(-18,-129)])
def zof(x,y):
    r=math.hypot((x-112)/21,(y-215)/18)                             # mound of 情人坡, as in lay_ground
    if r<1:return .05+1.9*math.cos(math.pi/2*r)**2
    return .07 if LAWN.contains(Point(x,y)) else ZS[int(surf(x,y))]
def put(a,x,y,r=0,s=1,z=None,tag='',occ=True):
    OUT[a].append([round(float(x),2),round(float(y),2),round(zof(x,y) if z is None else z,3),round(float(r)%360,1),round(float(s),3)]);TAG[tag]+=1
    if occ:OCC.add(rect(_F[a],x,y,r,s),a,tag)
LOST=collections.defaultdict(list)
def near_spots(x,y,reach,step=.5):
    yield x,y
    for r in np.arange(step,reach+.01,step):
        n=max(6,int(r*2*math.pi/1.2))
        for k in range(n):yield x+r*math.cos(2*math.pi*k/n+r),y+r*math.sin(2*math.pi*k/n+r)
def set_(a,x,y,r=0,reach=3.,tag='',z=None,occ=True,s=1,**k):
    """put at the nearest free place"""
    for u,v in near_spots(x,y,reach):
        if can(a,u,v,r,s,**k):put(a,u,v,r,s,z,tag,occ);return u,v
    LOST[tag].append((a,round(x),round(y)));return None
face=lambda dx,dy:math.degrees(math.atan2(dx,-dy))                    # rotation that turns the -y front to (dx,dy)
xdir=lambda dx,dy:math.degrees(math.atan2(dy,dx))                     # rotation that turns +x to (dx,dy)
def along(q,step,phase=0,end=0):
    """points every step along a polyline: x,y, unit direction, distance"""
    L=q if isinstance(q,LineString) else LineString(q);d=phase
    while d<=L.length-end+1e-6:
        a,b=L.interpolate(max(d-.3,0)),L.interpolate(min(d+.3,L.length));p=L.interpolate(d);n=math.hypot(b.x-a.x,b.y-a.y) or 1;yield p.x,p.y,(b.x-a.x)/n,(b.y-a.y)/n,d;d+=step
def roadline(name):
    ls=[LineString(w['pts']) for w in W if w['tags'].get('name')==name and w['tags'].get('highway') in('residential','construction')]
    m=shapely.line_merge(shapely.set_precision(shapely.MultiLineString(ls),.01));return [m] if m.geom_type=='LineString' else sorted(m.geoms,key=lambda q:-q.length)
# ================================================================== 3 monuments, pavilions, bridges
def pave_dir(x,y,rm=14):
    """direction to the nearest paved ground"""
    for r in np.arange(1,rm,.5):
        a=np.arange(0,2*math.pi,.6/r);q=np.isin(surf(x+r*np.cos(a),y+r*np.sin(a)),(PAVE,ASPH))
        if q.any():
            i=np.where(q)[0];return float(np.mean(np.cos(a[i]))),float(np.mean(np.sin(a[i])))
SKIP={'pavilion_hetang'}                                             # built by z_jinchun
KEEPROT=set('mon_sundial mon_tutors mon_shihuang mon_heroes mon_lianda mon_wujin mon_drum mon_sanxia mon_confucius mon_zhuziqing mon_mayuehan mon_wuhan mon_ding mon_fountain1919 mon_fountain1922 mon_wenyiduo mon_wangguowei mon_qingfen mon_changqing mon_ren mon_wu mon_lotus mon_xingjian mon_graduation mon_fenjin mon_star'.split())
MOVED=[]
# better places than a_monuments.AT, from the descriptions in research/street.md 3 (日新路 west of the 精仪系 door; before the west stand of 东大操场; east of 理科楼; south of 建筑馆; east gate of 附小)
OVR=dict(mon_inkstone=(52,84,-90),mon_wanwu=(524,-679,0),mon_xingjian=(583,214,-90),mon_yizhi=(-384,152,0),mon_dongliang=(775,-512,0),mon_moonlight=(-38,-884,90),mon_energy=(925,-140,0))
def wall_at(x,y,reach=12):
    """nearest modelled wall: foot point, outward direction"""
    c=[]
    for t in np.arange(0,2*math.pi,math.pi/36):
        for r in np.arange(.25,reach,.25):
            if solid(x+r*math.cos(t),y+r*math.sin(t)):c.append((r,t));break
    r,t=min(c);return x+r*math.cos(t),y+r*math.sin(t),-math.cos(t),-math.sin(t)
for a,L in AT['at'].items():
    if a in SKIP:continue
    for x,y,z,r,s in L:
        if a.startswith('bridge_'):
            put(a,x,y,r,s,0,'bridge',occ=False);d=DIM[a]
            for u in(d[0],d[3]):OCC.add(rect((u-.25,d[1],u+.25,d[4]),x,y,r),a,'bridge')
            continue
        if a=='mon_sundial':put(a,12.6,-184.9,4.3,1,0,'monument');continue
        if a=='mon_shihuang':                                        # relief on the outside wall of 三教
            u,v,nx,ny=wall_at(x,y);t=(-ny,nx);h=[next(q for q in np.arange(-3,3,.1) if solid(u+nx*(3-3-q)+t[0]*k,v+ny*(-q)+t[1]*k)) if any(solid(u-nx*q+t[0]*k,v-ny*q+t[1]*k) for q in np.arange(-3,3,.1)) else 9 for k in(-1.5,1.5)]
            print('relief wall',round(u,1),round(v,1),round(nx,2),round(ny,2),h);put(a,u+nx*.02,v+ny*.02,round(face(nx,ny),1),1,0,'monument',occ=False);continue
        if a in OVR:x,y,r=OVR[a]
        sure=a in AT['sure'];on=ANY+(PIT,)
        if a not in KEEPROT and not a.startswith('pavilion'):
            d=pave_dir(x,y)
            if d:r=round(face(*d)/15)*15+3
        p=next(((u,v) for u,v in near_spots(x,y,4.5 if sure else 16) if can(a,u,v,r,s,on=on,road=1,tree=.05,g=.1)),None)
        if a=='mon_lotus':p=(x,y)
        if p is None:                                                # a known place in a grove: accept the least crowded position
            c=[(sum(1 for _ in TR.hits(rect(_F[a],u,v,r,s)))+9*bool(solid(*lattice(_F[a],u,v,r,s)).any()),i,u,v) for i,(u,v) in enumerate(near_spots(x,y,4))];c=min(c);p=c[2:];MOVED.append((a,'trees inside',c[0],round(p[0],1),round(p[1],1)))
        if math.dist(p,(x,y))>2:MOVED.append((a,round(math.dist(p,(x,y)),1)))
        put(a,*p,r,s,z if z else None,'monument')
        if sure is False and a.startswith('mon_') and surf(*p)==GREEN:                          # purple name plate in the grass
            c,n=math.cos(math.radians(r)),math.sin(math.radians(r));u,v=_F[a][2]*.5,_F[a][1]-.9;set_('mon_plate',p[0]+u*c-v*n,p[1]+u*n+v*c,r,1.5,'monument',on=(GREEN,),road=1)
say('monuments',TAG['monument'],'moved',MOVED)
# ================================================================== 4 lamps, banners
LP=[]
def lamp(a,x,y,toward,tag='lamp',reach=2.,occ_gap=0,shift=None,**k):
    """globe or arm to `toward`; slides along the row (shift = unit vector) when the place is taken"""
    if occ_gap and any((x-u)**2+(y-v)**2<occ_gap**2 for u,v in LP):return
    r=xdir(*toward)+(180 if a in('bannerpole_purple','bannerpole_red') else 0);k.setdefault('on',ANY)
    for d in([0,1,-1,2,-2,3,-3,4,-4] if shift else [0]):
        u,v=x+(shift[0]*d if shift else 0),y+(shift[1]*d if shift else 0)
        for w in(0,.4,-.4,.8) if shift else (0,):
            p=(u+w*-toward[0],v+w*-toward[1])
            if can(a,*p,r,**k):put(a,*p,r,tag=tag);LP.append(p);return p
    if shift is None:
        p=set_(a,x,y,r,reach,tag,**k)
        if p:LP.append(p)
        return p
    LOST[tag].append((a,round(x),round(y)))
def lamprow(q,a,step,off,side=1,phase=0,arm=1,**k):
    """side +1 left of the line, arm=1 to the line"""
    n=0;A=a if isinstance(a,(list,tuple)) else [a]
    for x,y,dx,dy,_ in along(q,step,phase):
        nx,ny=-dy*side,dx*side
        if lamp(A[n%len(A)],x+nx*off,y+ny*off,(-nx*arm,-ny*arm),shift=(dx,dy),**k):n+=1
    return n
# the great lawn: seven poles on each long side, just inside the kerb, globe over the lane; banners on the west side (aud07, aud11), plain on the east
lamprow([(-22.55,-59.5),(-18.0,-129),(-11.9,-181)],['bannerpole_purple','bannerpole_red'],19.6,.45,1,1.5,-1,tag='lamp lawn')
lamprow([(26.0,-58),(31.2,-100),(37.7,-150),(41.2,-177)],'lamp_crook',19.2,.45,-1,1.5,-1,tag='lamp lawn')
# path from the old gate to the sundial (gate14: globes on both sides, over the path)
lamprow([(-.2,-284),(-1.,-208)],'lamp_crook',24,7.2,1,4,1,tag='lamp avenue');lamprow([(-.2,-284),(-1.,-208)],'lamp_crook',24,6.6,-1,14,1,tag='lamp avenue')
for x,y,t in((-34,-6,(-1,0)),(29,2,(1,0)),(64.4,71.7,(-1,0)),(35,80,(0,1)),(36.5,52,(0,-1)),(-28.4,30,(-1,0)),(-10,-268,(0,1))):lamp('lamp_crook',x,y,t,'lamp avenue')
# main axis: five globes, both rows, every second one with flags
for q in([(682.4,-428),(684.2,-536)],[(685.2,-560),(688.6,-668)],[(695.2,-702),(698.,-786)],[(679.6,-368),(682,-420)]):lamprow(q,['lamp_five','bannerpole_pink','lamp_five','bannerpole_grey'],19,.4,-1,2,tag='lamp axis')
for q in([(712.6,-428),(715.6,-536)],[(716.,-560),(719.2,-668)],[(721.,-702),(723.6,-786)],[(710.,-368),(712.4,-420)]):lamprow(q,['lamp_five','bannerpole_grey','lamp_five','bannerpole_pink'],19,.4,1,2,tag='lamp axis')
for x,y in((632,-303),(652.3,-302.7),(672.6,-301.5),(679.8,-336.6),(680.6,-355.1),(710.1,-300.2),(729.5,-299.5),(749.7,-298.6),(705.5,-335.4),(706.2,-354.4),(627,-262),(629,-282),(748,-262),(750,-280),(643,-258),(735,-256)):lamp('lamp_five',x,y,(0,-1),'lamp axis',3)
for q,sd in(([(687.2,-562),(690.4,-664)],1),([(714.6,-562),(717.6,-664)],-1)):lamprow(q,'lamp_lawn',10,1.3,sd,3,tag='lamp hedge')
for x,y in((697,-548),(711,-548),(697,-556),(711,-556)):lamp('lamp_lawn',x,y,(0,1),'lamp hedge')
for i in range(8):
    for dy in(-1.1,-1.9) if i not in(3,4) else():put('lamp_ground',707+i,-829+dy,3,z=.31,tag='lamp hedge')            # on the raised island of the name wall
# road lamps every 33 m, one side
RL=dict(清华路=(-1,1),学堂路=(1,1),新民路=(-1,1),至善路=(1,1),紫荆路=(1,1),明德路=(1,1),日新路=(1,1),近春路=(1,1),熙春路=(-1,1),光华路=(-1,1))
for n_,(sd,_) in RL.items():
    for L in roadline(n_):
        if L.length>40:
            q=[p for p in L.coords];q=q[::-1] if (q[-1][0]-q[0][0] if abs(q[-1][0]-q[0][0])>abs(q[-1][1]-q[0][1]) else q[-1][1]-q[0][1])<0 else q
            lamprow(q,'lamp_road',33,WIDTH[n_]/2+.75,sd,12,occ_gap=22,tag='lamp road',road=1)
for a in OUT['lamp_road'][:]:                                        # flags on the masts next to the west gate
    if -745<a[0]<-600 and a[1]<-410:OUT['lamp_road'].remove(a);OUT['bannerpole_cyan'].append([*a[:3],a[3],a[4]])
for w in W:                                                          # nameless roads: 紫荆 and the staff quarters (assumed)
    if w['tags'].get('highway')=='residential' and not w['tags'].get('name') and BD.contains(LineString(w['pts']).centroid):lamprow(w['pts'],'lamp_road',35,3.9,1,10,occ_gap=26,tag='lamp road',road=1)
for x,y,t in((348,688,(-1,0)),(340,652,(1,0)),(352,730,(1,0)),(376,640,(1,0)),(374,690,(1,0)),(372,745,(1,0)),(495,612,(1,0)),(495,660,(1,0)),(495,710,(1,0)),(496,760,(1,0))):lamp('lamp_sports',x,y,t,'lamp C楼',5)
for x,y in((351.2,853.2),(359.4,853.6)):lamp('lamp_trumpet',x,y,(0,-1),'lamp 紫荆',2.5)
for x,y in((-741,-414.5),(-727,-414.)):lamp('lamp_bell',x,y,(0,-1),'lamp west gate',4)
c,n=math.cos(math.radians(-43.3)),math.sin(math.radians(-43.3))
for u in(-3.8-1.94,-3.8+1.94):put('lamp_library',65.7+u*c+7.51*n,114+u*n-7.51*c,-43.3,1,2.74,'lamp door',occ=False)
AREA=[('lamp_crook',box(-240,-330,140,130)),('lamp_crook',box(-440,-300,-240,-80)),('lamp_crook',box(-60,130,490,262)),('lamp_crook',box(-40,280,95,450)),('lamp_trumpet',box(60,640,880,1040)),('lamp_trumpet',box(95,275,500,625))]
for a,g in AREA:                                                     # lanes and yards, every 24 m, sides alternate
    for k,w in enumerate(W):
        if w['tags'].get('highway') in('footway','service','pedestrian','path') and len(w['pts'])>1:
            L=LineString(w['pts']).intersection(g)
            for q in (L.geoms if hasattr(L,'geoms') else [L]):
                if q.geom_type=='LineString' and box(505,688,640,712).contains(q.centroid):continue                      # lane between the ball courts: road lamps, below
                if q.geom_type=='LineString' and q.length>14:lamprow(q,a,24,1.75 if w['tags']['highway']!='service' else 2.4,1 if k%2 else -1,7,occ_gap=20,tag='lamp lanes',road=0,tree=.3)
lamprow([(512,697),(634,703)],'lamp_road',33,3.4,1,10,tag='lamp lanes',road=0)   # 2021年清華大學女生節.jpg
say('lamps',{k:v for k,v in TAG.items() if 'lamp' in k},{k:len(v) for k,v in LOST.items()})
# ================================================================== 5 signs, boards, barriers
RN=['学堂路','清华路','新民路','至善路','日新路','明德路','近春路','熙春路','光华路','紫荆路'];RLN={n_:roadline(n_) for n_ in RN};CROSS=[]
for i,a in enumerate(RN):
    for b in RN[i+1:]:
        A,Bq=shapely.MultiLineString(RLN[a]),shapely.MultiLineString(RLN[b])
        if A.distance(Bq)<14:
            p,q=shapely.ops.nearest_points(A,Bq);c=((p.x+q.x)/2,(p.y+q.y)/2)
            if BD.buffer(5).contains(Point(c)):CROSS.append((a,b,*c))
def heading(n_,x,y):
    L=min(RLN[n_],key=lambda q:q.distance(Point(x,y)));d=L.project(Point(x,y));a,b=L.interpolate(max(d-9,0)),L.interpolate(min(d+9,L.length));u,v=b.x-a.x,b.y-a.y;n=math.hypot(u,v);u,v=u/n,v/n
    if (u<0 if abs(u)>abs(v) else v>0):u,v=-u,-v                      # east or south
    return u,v
for a,b,x,y in CROSS:
    for p,o,k in((a,b,1),(b,a,-1)):                                   # the sign of road p stands at the corner, parallel to p
        u,v=heading(p,x,y);nx,ny=-v*k,u*k;e=WIDTH[o]/2+2.6;f=WIDTH[p]/2+1.1
        set_(f'sign_road_{RN.index(p)+1}',x+u*e+nx*f,y+v*e+ny*f,xdir(u,v),3.5,'sign road',on=ANY,road=0)
    u,v=heading(a,x,y);e=WIDTH[b]/2+4.6;f=WIDTH[a]/2+1.7
    set_(rnd.choice(['sign_way_2','sign_way_3']),x-u*e-v*f,y-v*e+u*f,xdir(u,v)+(0 if rnd.random()<.5 else 180),4,'sign way',on=ANY,road=0)
say('crossings',[(a+b,round(x),round(y)) for a,b,x,y in CROSS])
for a,x,y,r in(('sign_way_1',285,8,-90),('sign_way_2',100,270.5,3),('sign_way_3',255,632,0),('sign_way_1',-12,-293,20),('sign_way_1',50.5,-181,-60),('sign_way_1',-30,-61.5,0),('sign_way_1',38,-53,0),('sign_way_1',-85,-56,0),('sign_way_1',-226,-55,-90),('sign_way_1',-292,-240,-20),('sign_way_1',-28,75,90),('sign_way_1',-120,262,0),
  ('sign_way_3',-714,-418,0),('sign_way_3',372,-998,-90),('sign_way_3',700,-792,0),('sign_way_3',1040,-262,0),('sign_way_3',-505,232,-90),('sign_way_3',-160,730,0),('sign_way_3',792,612,0),('sign_way_3',-268,-1132,-90),('sign_way_1',363,826,0),('sign_way_1',205,765,0),('sign_way_1',610,884,0),('sign_way_1',745,725,40),('sign_way_1',325,650,-90),
  ('sign_way_1',290,-180,-90),('sign_way_1',420,-60,0),('sign_way_1',440,-275,0),('sign_way_1',640,-300,0),('sign_way_1',760,-300,0),('sign_way_1',905,-270,0),('sign_way_1',660,-1,0),('sign_way_1',596,330,0),('sign_way_1',400,300,-20),('sign_way_1',300,195,90),('sign_way_1',190,282,0),('sign_way_1',-415,215,0),('sign_way_1',-232,300,-90),('sign_way_1',-400,-120,0),('sign_way_1',-520,-90,-90)):set_(a,x,y,r,6,'sign way',on=ANY,road=0,walk=1)
for i in range(4):set_('board_notice',-752+2.75*i,-414.4,2,2.5,'board',on=ANY,road=0,tree=0)                  # lit cases inside the west gate
set_('board_map_west',-738,-434.5,182,4,'board',on=ANY);set_('sign_speed',-728,-433.5,90,4,'sign',on=ANY);set_('board_led',190.5,655,-50,7,'board',on=ANY);set_('board_map',193,646,-50,5,'board',on=ANY)
for i in range(5):set_('board_poster',214+i*3.05,651+i*3.4-.8*0,48-180*0+0,2.,'board',on=ANY,tree=.05)              # roofed poster wall, 紫荆 road
for x,y,r in((197,651,48),(199.5,654,48),(186,650,48)):set_('flowerbed_rose',x,y,r,5,'flowers',on=(GREEN,),road=0)
set_('sign_quiet',343.8,848.5,0,5,'sign',on=ANY,road=1);set_('sign_quiet',110,257,0,5,'sign',on=ANY);set_('sign_noentry',499.5,348,90,5,'sign',on=ANY);set_('sign_noentry',523.5,-213,90,6,'sign',on=ANY)
for x,y,dx in((279.6,100,1),(299.8,-200,1),(269,330,1)):lamp('sign_limit25',x-2.6,y,(dx,0),'sign',3)                     # the arm reaches over 学堂路
for x,y,r in((140,-297.6,92),(169,-309.2,-88)):set_('sign_round',x,y,r,3,'sign',on=ANY)
for x,y,r in((222,277.2,0),(409,-47,-90),(346.6,853.4,0),(366,764,-90),(510.5,-12,90),(-232.6,76,90)):set_('sign_bikepark',x,y,r,4,'sign',on=ANY,road=1)
for x,y in((735,-316),(737,-341),(640,-318),(700,-433.5)):set_('sign_plaque',x+2.6,y-1.6,0,3,'sign',on=(GREEN,))
for x,y,r in((258.5,279.8,180),(272.6,281.5,180)):set_('camera_pole',x,y,r,3,'camera',on=ANY)
for x,y in((-60,-333),(-300,-411),(-480,-424),(150,-298),(300,-309),(545,-300),(-712,-432),(516,390),(286,268),(500,583)):set_('camera_mast',x,y,rnd.choice([0,180]),6,'camera',on=ANY)
set_('booth_security',235,640,0,6,'booth',on=ANY,road=0)
# 二校门 forecourt (gate05, gate09, gate14): urns, granite posts, chains, railing and cones on the centre line of 清华路
def gf(x,y):c,n=math.cos(math.radians(4)),math.sin(math.radians(4));return .5+x*c-y*n,-304+x*n+y*c
for x in(-6.9,-3.1,.5,3.3,6.8):set_('planter_red',*gf(x,-3.6),4,1.6,'gate',on=ANY,road=2,core=0)
for x,y in((-9.4,-1.9),(9.4,-1.9),(-11.2,-2.6),(11.2,-2.6),(-2.0,2.5),(6.0,2.5)):
    if can('bollard_gate',*gf(x,y),4,on=ANY,road=2):put('bollard_gate',*gf(x,y),4,tag='gate')
for x in(-6.0,-4.0,2.0,4.0):
    if can('bollard_gate',*gf(x,2.5),4,on=ANY,road=2):put('chain_post',*gf(x,2.5),4,tag='gate')
for i in range(7):put('rail_road',*gf(-7.6+2*i,-9.6),4,tag='gate')
put('rail_road_post',*gf(-7.6+13,-9.6),4,tag='gate');put('planter_tub',*gf(.2,7.5),4,tag='gate')
QH=min(RLN['清华路'],key=lambda q:q.distance(Point(0,-313)));d0=QH.project(Point(0,-313))
for d in [d0+k*s_ for s_ in(-1,1) for k in np.arange(19,90,7.)]:
    p=QH.interpolate(d);set_('bollard_cone',p.x,p.y,4,.1,'gate',road=2,core=0)
# trees of the path behind the gate stand in low granite rings
for q in TREES:
    if q['k'] in _big and -11<q['x']<11 and -290<q['y']<-206 and any(surf(q['x']+u,q['y'])==PAVE for u in(-2.6,2.6)):
        a=rect((-1.5,-1.,1.5,1.),q['x'],q['y'],93)
        if not any(t[1]!=q['k'] or not t[0].contains(Point(q['x'],q['y'])) for t in TR.hits(a)) and not any(True for _ in OCC.hits(a)) and not solid(*lattice((-1.5,-1.,1.5,1.),q['x'],q['y'],93)).any():put('planter_stone',q['x'],q['y'],93,tag='planter')
# 主楼 square: low round bollards along the lawns, stone blocks at the corners; hoop railing and flexible posts before 西主楼; 明德路 cycle track bollards; cones at the west gate
for x in np.arange(640,750,2.6):
    if not 672<x<712:set_('bollard_round',x,-299.2-.02*(x-693),0,.6,'bollard',on=ANY,road=1)
for x,y in((680.1,-317.1),(682.1,-317.1),(684,-317.1),(698.3,-316.7),(700.2,-316.7),(702.4,-316.7)):set_('bollard_block',x,y,0,.8,'bollard',on=ANY,road=1)
for i in range(8):set_('bollard_flex',612+i*1.5,-287.2,0,.6,'bollard',on=ANY,road=2)
for i in range(12):set_('rail_road_hoop',580+i*2,-287.9,-1,.3,'bollard',on=ANY,road=2)
CY=next(LineString(w['pts']) for w in W if w['id']==757867533)
for y in(604,491,332,133,26,-26,-140,-262):
    p=CY.intersection(LineString([(760,y),(880,y)]))
    if not p.is_empty:
        p=p.centroid
        for k in(-1.7,-.57,.57,1.7):set_('bollard_steel',p.x+k,p.y,0,.4,'bollard',on=ANY,road=2)
for i in range(9):set_('bollard_cone_red',-690+i*.75,-428.6-.0*i,0,.5,'bollard',on=ANY,road=1)
for x,y in [(666-4.5*i,-284.7-.15*i) for i in range(6)]+[(717+3.3*i,-287) for i in range(4)]+[(727,-283),(727,-278)]:set_('bollard_cone',x,y,0,.8,'bollard',road=2)
for x,y in((606,-286),(514.6,20),(512.8,60),(246,277.3),(198,276)):set_('bollard_cone',x,y,0,1.5,'bollard',road=2)
# canal: stone balustrade where a road or a path runs along the wall (River..4.JPG, 清華路與校河橋); white marble posts next to 大礼堂, cream stone elsewhere
nr=0
for q in G['layers']['water']:
    if q['z']<-2 and BD.contains(Point(q['o'][0])):
        o=Polygon(q['o']).buffer(0)
        for ring in ([o.exterior] if o.geom_type=='Polygon' else [g.exterior for g in o.geoms]):
            c=ring.is_ccw;run=[]
            for x,y,dx,dy,d in along(LineString(ring.coords),2.0,1.):
                nx,ny=(dy,-dx) if c else (-dy,dx);e=.42;u,v=x+nx*e,y+ny*e;near=np.isin(surf(x+nx*np.array([1.2,2.,3.]),y+ny*np.array([1.2,2.,3.])),(PAVE,ASPH)).any();a='rail_canal_lotus' if -70<x<60 and 0<y<70 else 'rail_canal_pebble' if -45<x<50 and -350<y<-318 else 'rail_canal'
                bridge=any(t[1].startswith('bridge') for t in OCC.hits(Point(u,v).buffer(1.6)))
                ok=near and not bridge and surf(u,v)!=WATER and BD.contains(Point(u,v)) and not solid(u,v) and not any(True for _ in TR.hits(rect(_F[a],u,v,xdir(dx,dy),g=-.02))) and not any(not t[1].startswith('rail_canal') for t in OCC.hits(rect(_F[a],u,v,xdir(dx,dy),g=.02)))
                if ok:run.append((a,u,v,xdir(dx,dy)))
                if (not ok or d+2>ring.length) and run:
                    if len(run)>2:
                        for r_ in run:put(*r_,z=0,tag='canal rail');nr+=1
                        a,u,v,r=run[-1];t=math.radians(r);'pebble' in a or put(('rail_canal_lotus_post' if 'lotus' in a else 'rail_canal_post'),u+1.0*math.cos(t),v+1.0*math.sin(t),r,z=0,tag='canal rail',occ=False)
                    run=[]
set_('planter_tri',336,88,0,8,'planter',on=ANY,road=0)
say('signs, barriers',{k:v for k,v in TAG.items() if 'lamp' not in k},'lost',{k:len(v) for k,v in LOST.items()})
# ================================================================== 6 seats and bins (research/seats.md: published lists of 2016 and 2019, nothing round the great lawn)
def bench(a,x,y,r,reach=5,tag='seat',front=1.1,**k):
    """nearest place with walkable ground in front of the seat"""
    c,n=math.cos(math.radians(r)),math.sin(math.radians(r));k.setdefault('on',ANY);k.setdefault('road',0);k.setdefault('walk',1);best=None
    for u,v in near_spots(x,y,reach):
        if can(a,u,v,r,**k):
            f=-_F[a][1]+front;ok=bool(np.isin(surf(u+n*f,v-c*f),(PAVE,ASPH)))
            if ok:best=(u,v);break
            best=best or (u,v)
    if best:put(a,*best,r,tag=tag);return best
    LOST[tag].append((a,round(x),round(y)))
SEATP=[]
def ben(a,x,y,r,**k):
    p=bench(a,x,y,r,**k)
    if p:SEATP.append((*p,r))
    if p and a.startswith('seat_gift'):                              # green rail left and right of the bay
        c,n=math.cos(math.radians(r)),math.sin(math.radians(r))
        for o in(1.12,-2.38):
            if can('seat_gift_rail',p[0]+c*o,p[1]+n*o,r,on=ANY,road=0,g=0,tree=0):put('seat_gift_rail',p[0]+c*o,p[1]+n*o,r,tag='seat rail')
    return p
for q in json.load(open(P+'/data/gift_benches.json')):                 # 80 gift benches of 2016 with their rails and hedge pieces: exact places, made by blender/patch_benches.py together with the paved bays
    put(q['kind'],q['x'],q['y'],q['r'],q.get('s',1),q['z'],'seat' if q['no'] else 'seat rail')
    if q['no']:SEATP.append((q['x'],q['y'],q['r']))
for x,y,r in((233,952,0),(262,962,0),(300,1002,180),(332,962,0),(372,966,0),(420,970,0),(468,972,0),(545,978,-90)):ben('seat_curved_back',x,y,r,reach=9)
for x,y,r in((246,956,180),(318,966,180),(350,1016,0),(400,1016,0),(452,1016,0),(498,975,90),(535,1015,0)):ben('seat_curved_flat',x,y,r,reach=9)
for x,y in((38,744),(42,757)):ben('seat_tree_ring',x,y,0,reach=8,walk=0)
for i,x in enumerate(np.linspace(-440,150,14)):                      # 至善路, west part: planter seats on both footways, brick blocks between
    L=min(RLN['至善路'],key=lambda q:q.distance(Point(x,240)));p=L.interpolate(L.project(Point(x,240)));u,v=heading('至善路',p.x,p.y);s=1 if i%2 else -1;ben('seat_planter_brick',p.x-v*6.9*s,p.y+u*6.9*s,face(v*s,-u*s),reach=5)
    if i<8:ben('seat_brick_block',p.x+21*u+v*6.6*s,p.y+21*v-u*6.6*s,xdir(u,v),reach=5)
for x,y in((3,312),(24,318),(45,313),(-14,335),(8,388),(36,390),(60,388),(62,330)):ben('table_granite',x,y,rnd.uniform(-4,4),reach=9,tag='table')
for x,y,r in((12,325,0),(34,300,180),(20,392,0),(48,402,90)):ben('seat_curved_granite',x,y,r,reach=9)
for x,y,r in((-2,322,0),(54,322,180),(0,398,0),(66,398,90)):ben('seat_corner_granite',x,y,r,reach=9)
for i in range(10):ben('seat_granite_slab',112+(i%2)*4+i*1.5,292+i*15,90,reach=8)
for x,y,r in((-565,-392,0),(-548,-360,0),(-532,-330,90),(-518,-300,90),(-505,-352,0),(-498,-268,0),(-490,-240,0)):ben('seat_granite_ends',x,y,r,reach=9)
for x,y in((-545,-300),(-508,-392)):ben('seat_granite_wall_l',x,y,0,reach=9)
for i in range(8):ben('seat_granite_lid',-520+9.5*math.cos(i*.785),-380+9.5*math.sin(i*.785),face(-math.cos(i*.785),-math.sin(i*.785)),reach=4,walk=0)
for x,y in((526,-262),(533,-250),(541,-242),(530,-228),(548,-222),(538,-210)):ben('seat_drum',x,y,0,reach=6)
for a,x,y,r in(('seat_timber_block',536,-196,90),('seat_deck_long',527,-188,90),('seat_deck_long',548,-184,90),('seat_curved_twostep',531,-174,0),('seat_curved_twostep',548,-168,180),('seat_wave',818,-238,0),('seat_wave',832,-192,90),('seat_wood_ring',826,-176,0),('seat_wood_ring',838,-215,0),
  ('seat_guanhe',-318,-222.5,0),('seat_guanhe',-318,-226.5,180),('table_stone_round',-316,-224.5,0),('seat_steel_slats_short',783,623,0),('seat_steel_slats_short',777,618,90),('seat_frame_slats',724,520,0),('seat_frame_slats',748,532,20),('seat_frame_slats',770,556,-20),('seat_brick_parapet',738,545,0)):ben(a,x,y,r,reach=8)
put('pergola_qingrenpo',146,234.8,94,1,tag='pergola');n=0                       # 情人坡憩园
for j in range(3):
    for i in range(4):
        x,y=150+i*6.1,213+j*7.2
        if n<9 and set_('table_terrazzo',x,y,rnd.uniform(-5,5),2.5,'table',on=ANY,road=0,walk=0):n+=1
set_('bin_green',167,226,0,5,'bin',on=ANY)
# rose garden before the stand of the east field (z_sports.runner_garden has walls, path and beds; levels RGZ there; ref/ground/Gymnasium_of_Tsinghua_University.JPG, 東操.jpg)
RGZ=[(-24.5,.50),(-20.2,.50),(-17.4,1.25),(5.5,1.25),(8.0,.80),(15.5,.80),(17.5,.35),(24.5,.30)]
def rg(a,u,v,r=0,s=1,dz=0.):
    c,n=math.cos(math.radians(1.2)),math.sin(math.radians(1.2));z=float(np.interp(u,[q[0] for q in RGZ],[q[1] for q in RGZ]));put(a,546.2+u*c-v*n,219.5+u*n+v*c,r+1.2,s,round(z+dz,3),'rose garden')
OUT['mon_xingjian'].clear();rg('mon_xingjian',0,0,-90,1,-.55)
RGH=[]
for sg in(-1,1):
    for u in(-22.3,-15.8,-12.6,-6.2,-3.2,4.2,10.6,13.8,20.6):rg('hedge_box_%d'%rnd.randrange(2),u,sg*1.85,0,1.0);RGH.append((u,sg*1.85,1.3))
    for u,k in((-14.2,1.6),(-9.4,1.9),(7.0,1.7),(12.2,1.9),(19.,1.6)):rg('shrub_ball_0',u,sg*4.0,rnd.uniform(0,360),k);RGH.append((u,sg*4.,1.35))
    for i in range(23):
        u=-23.2+i*2.03
        if not -20.4<u<-17.2:rg('hedge_box_%d'%(i%2),u,sg*7.6,0,1.0);RGH.append((u,sg*7.6,1.1))
for sg in(-1,1):
    for u in np.arange(-23.6,23.5,1.15):
        for v in(2.9,3.8,4.7,5.6,6.5):
            a,b=u+rnd.uniform(-.4,.4),sg*(v+rnd.uniform(-.25,.25))
            if -20.4<a<-17.2 or 5.3<a<8.2 or rnd.random()<.12 or any(math.hypot(a-x,b-y)<q for x,y,q in RGH):continue
            rg('rose_%d'%rnd.randrange(2),a,b,rnd.uniform(0,360),rnd.uniform(.75,1.05),-.04)
def np_(a,u,v,r,s,z):                                                 # planter before the sign wall of the natatorium (frame of z_sports.natat; 清華大學陳明游泳館.jpg)
    c,n=math.cos(math.radians(2.75)),math.sin(math.radians(2.75));put(a,618.6+u*c-v*n,407.5+u*n+v*c,r+2.75,s,z,'natatorium planter')
for i in range(4):np_('hedge_box_%d'%(i%2),1.2+2.02*i,-8.1,0,1,.5)
for i in range(3):np_('hedge_box_%d'%(i%2),7.75,-6.7+1.35*i,90,.66,.5)
for i in range(6):np_('shrub_ball_0',.95+1.12*i,-6.7,57*i,1.05,.85);np_('shrub_ball_0',1.4+1.12*i,-5.0,31*i,1.1,1.0)
for i in range(4):np_('shrub_ball_0',1.2+1.75*i,-1.75,83*i,1.6,1.03)
for a,b,x,y in CROSS:
    u,v=heading(a,x,y);e=WIDTH[b]/2+7.5;f=WIDTH[a]/2+1.4;set_('bin_twin',x+u*e+v*f,y+v*e-u*f,face(-v,u),4,'bin',on=ANY,road=0,walk=1)
def bnames(*ks):return [b for b in C['buildings'] if b['name'] and any(k in b['name'] for k in ks)]
BPOLY=dict(BP);DB=collections.defaultdict(list)                     # doors per building
for x,y,nx,ny in DOOR:
    k=BT.nearest(Point(x,y));p=BP[k][1]
    if p.distance(Point(x,y))<4:
        if (nx,ny)==(0,0):
            w_=wall_at(x+.01,y+.01,3) if solid(x+.3,y+.3)==0 else None;c=p.exterior;d=c.project(Point(x,y));a,b=c.interpolate(d-.4),c.interpolate(d+.4);t=(b.x-a.x,b.y-a.y);n=math.hypot(*t) or 1;nx,ny=t[1]/n,-t[0]/n
            if p.contains(Point(x+nx,y+ny)):nx,ny=-nx,-ny
        DB[BP[k][0]].append((x,y,nx,ny))
for b in C['buildings']:                                             # one twin bin by the first door, coloured wheelie bins at the far wall
    big=b['area']>850 and b['kind'] in('dormitory','university','yes') or b['kind']=='residential' and b['area']>600
    if not big or not DB[b['id']] or b['name'] in('大礼堂','科学馆','清华学堂','第二教学楼','第一教学楼','同方部','工字厅','古月堂','观畴园餐厅'):continue
    x,y,nx,ny=DB[b['id']][0];q=BPOLY.get(b['id'])
    if not BD.contains(Point(x,y)):continue
    dor=b['kind']=='dormitory' or '餐厅' in (b['name'] or '')
    if dor or rnd.random()<.45:set_('bin_twin',x+nx*2.2-ny*3.2,y+ny*2.2+nx*3.2,face(nx,ny),3.5,'bin',on=ANY,road=0,walk=1,door=1)
    if dor or b['kind']=='residential' and rnd.random()<.6:
        c_=q.centroid;far=max(q.exterior.coords,key=lambda s:math.dist(s,(x,y)));u,v=far;W_=wall_at(u+(u-c_.x)*.08,v+(v-c_.y)*.08,9) if not solid(u+(u-c_.x)*.08,v+(v-c_.y)*.08) else None
        if W_:
            wx,wy,mx,my=W_
            for i,a in enumerate(('bin_wheelie_black','bin_wheelie_green','bin_wheelie_blue','bin_wheelie_red')):set_(a,wx+mx*.75-my*(i*.72+1),wy+my*.75+mx*(i*.72+1),face(mx,my)+rnd.uniform(-5,5),.8,'bin',on=ANY,road=0,door=1)
set_('bin_cabinet',-20.8,-128,90,3,'bin',on=ANY)
for x,y in((-529,-372),(-505,-320),(-545,-345)):set_('bin_wood',x,y,0,6,'bin',on=ANY,road=0,walk=1)
for x,y in((-300,-560),(-120,-468),(150,-545)):set_('bin_kiosk',x,y,0,14,'bin',on=ANY,road=0,walk=1)
say('seats',{k:TAG[k] for k in('seat','table','pergola','bin')},'lost',LOST['seat'],LOST['table'],LOST['bin'][:9])
# ================================================================== 7 cars: the bays counted on the satellite picture (research/people.md 6b) and, elsewhere, cars found on that picture by a matched filter
CARS=dict(car_sedan_white=.17,car_sedan_black=.17,car_sedan_silver=.1,car_sedan_blue=.04,car_sedan_red=.03,car_suv_white=.12,car_suv_black=.13,car_suv_silver=.07,car_hatch_white=.05,ev_hatch_green=.05,car_van_white=.05)
def pick(d):return rnd.choices(list(d),list(d.values()))[0]
def car(x,y,r,tag='car',reach=.8,a=None,road=1,g=.3,on=(ASPH,PAVE,COURT),**k):
    a=a or pick(CARS)
    for u,v in near_spots(x,y,reach,.4):
        if tag!='car' and any((u-q[0])**2+(v-q[1])**2<36 for q in DOOR):continue
        if can(a,u,v,r,on=on,road=road,g=g,tree=.15,**k):put(a,u,v,r,tag=tag);return u,v
def carrow(line,n,r,tag='car',jit=(.25,2.),fill=.85,**k):
    L=LineString(line);m=0
    for i in range(int(n/fill)+1):
        if m>=n:break
        p=L.interpolate((i+.5)/(n/fill),normalized=True)
        if rnd.random()<fill+.1 and car(p.x+rnd.gauss(0,jit[0]),p.y+rnd.gauss(0,jit[0]),r+rnd.gauss(0,jit[1]),tag,**k):m+=1
    return m
CR={}
CR['sports hall forecourt']=sum(bool(car(x+rnd.gauss(0,.5),y+rnd.gauss(0,.4),r+rnd.gauss(0,4),reach=3)) for x,y,r in((636,8,90),(647,9,88),(659,17,0),(664,17,0),(676,9,92),(688,18,180),(699,8,90),(712,15,95),(730,10,2)))
CR['lane north of the stone garden']=carrow([(552,-10.3),(700,-11.2)],17,90,road=2,reach=1.6)
CR['west main building, east side']=carrow([(620,-250),(620,-146)],20,60,reach=2.5);CR['east main building, west side']=carrow([(753,-256),(753,-146)],22,-60,reach=2.5)
CR['main building steps']=carrow([(667,-246.5),(692,-236.5)],6,rnd.choice([92,-88]),reach=2.5)
CR['明德路 kerb by the architecture hall']=carrow([(839.4,-425),(843.2,-598)],10,-179,road=2,reach=2)
CR['library south, river bank']=carrow([(-46,67.5),(12,67.5)],19,180,reach=2.5,jit=(.15,2));CR['club lot']=carrow([(-296,-122),(-256,-122)],10,180,reach=2.5)+carrow([(-296,-132),(-256,-132)],10,0,reach=2.5)
CR['lot between the basketball courts']=carrow([(523,234.6),(576,236)],14,0,reach=1.2,on=ANY)+carrow([(531,203.4),(567,204.3)],9,180,reach=1.2,on=ANY);CR['yards of the old quad']=bool(car(106,-27,90,reach=9))+bool(car(-118,-184,0,reach=9))
CR['新民路']=0
for L in RLN['新民路']:                                               # single cars half on the west footway
    for x,y,dx,dy,_ in along(L,40,22):
        s=1 if dx*0-dy>0 else -1;CR['新民路']+=bool(car(x+s*-dy*4.3,y+s*dx*4.3,face(dx,dy)*1.,road=2,reach=1.2))
for x,y,r in((214,592,90),(171,838,30),(83,-575,90),(393,935,0)):car(x,y,r,'truck',reach=9,a='truck_small',road=1)
VIEW=[Point(0,-203).buffer(6)]                                         # empty foreground of ref/seats/lawn_south_plaza.jpg
NOCAR=[LAWN.buffer(45),box(-62,-60,52,45),box(-45,-345,45,-190),box(640,-330,745,-250),box(40,625,880,1045),box(-240,55,-110,245),box(330,-300,500,-180),box(600,120,745,560),box(340,-85,520,60)]   # quad, old gate, main square, 紫荆 yards, sports grounds
ANG=[];BRS=[b for a in OUT if a.startswith('bridge_') for b in OUT[a]]
for w in W:
    if w['tags'].get('highway') in('residential','service','unclassified'):
        for a,b in zip(w['pts'],w['pts'][1:]):
            if math.dist(a,b)>3:ANG.append((LineString([a,b]),math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),w))
AST=shapely.STRtree([a[0] for a in ANG]);nd=0
for s,x,y,an in sorted(json.load(open(CACHE+'cars_raw.json')),reverse=True):
    if s<.56 or not BD.contains(Point(x,y)) or any(g.contains(Point(x,y)) for g in NOCAR):continue
    i=AST.nearest(Point(x,y));q,t,w=ANG[i];d=q.distance(Point(x,y))
    if any(math.dist((x,y),b[:2])<12 for b in BRS) or d>16 or surf(x,y)==GREEN and d>7:continue
    e=(an-t+45)%90-45
    if abs(e)>16:continue
    an-=e*.8;named=w['tags'].get('name') and w['tags']['highway']!='service';half=hw(w)
    if named and d<half+1:continue
    if d<2.35:                                                       # parked at the edge, the lane stays open
        c=q.interpolate(q.project(Point(x,y)));n=math.hypot(x-c.x,y-c.y) or 1;x,y=c.x+(x-c.x)/n*2.4,c.y+(y-c.y)/n*2.4
    if car(x,y,an+90+(180 if rnd.random()<.5 else 0),'car seen',road=2,reach=.9,g=.7):nd+=1
for b in C['buildings']:                                             # staff quarters under trees, where the picture shows no ground: a few at the lane edge (assumed)
    if b['kind']!='residential' or b['area']<450 or not BD.contains(Point(b['c'])):continue
    x,y=b['c'];have=sum(1 for t in OCC.hits(BPOLY[b['id']].buffer(14)) if t[2].startswith('car')) if b['id'] in BPOLY else 9;i=AST.nearest(Point(x,y));q,t,w=ANG[i]
    for k in range(max(0,3-have)):
        p=q.interpolate(rnd.random(),normalized=True);s=rnd.choice([-1,1]);u,v=math.cos(math.radians(t)),math.sin(math.radians(t))
        if w['tags'].get('name'):break
        car(p.x-v*s*2.5,p.y+u*s*2.5,t+90,'car assumed',road=2,reach=1.2)
CR['found on the picture']=nd;CR['assumed']=TAG['car assumed'];say('cars',CR)
# ================================================================== 8 bicycles
MIX=dict(bike_city_blue=.13,bike_city_navy=.12,bike_city_red=.08,bike_city_turquoise=.04,bike_stepthru_white=.05,bike_stepthru_pink=.03,bike_stepthru_purple=.03,bike_commuter_black=.12,bike_commuter_grey=.05,bike_roadster_black=.02,bike_mtb_black=.09,bike_mtb_blue=.05,bike_mtb_red=.03,bike_road_white=.02,bike_folding_orange=.02,bike_meituan_yellow=.02,bike_hello_blue=.01,bike_qingju_green=.01,bike_moped_cream=.02,bike_moped_navy=.02,bike_moped_black=.03,bike_moped_white=.01)
def mix(mop=1.):
    """the campus mix with the share of mopeds scaled"""
    m={k:v*(mop if 'moped' in k else 1) for k,v in MIX.items()};return m
KW=dict(on=(PAVE,ASPH),g=.0,tree=.1,part=.999)
def bike(m,x,y,r,**k):
    a=pick(m)
    for t in range(3):
        u,v,q=x+rnd.gauss(0,.05),y+rnd.gauss(0,.05),r+rnd.gauss(0,4.5)
        if can(a,u,v,q,**{**KW,**k}):put(a,u,v,q,tag=k_tag[0]);return True
        if 'moped' in a:a=pick(MIX)
    return False
k_tag=['bike']
NOBIKE=shapely.unary_union([box(-14,-345,14,-189),box(-46,-345,46,-296),LAWN.buffer(1.5),box(-30,-57,37,-34),box(640,-330,745,-226),box(672,-800,730,-335)]+[rect(_F[a],q[0],q[1],q[3],q[4],1.5) for a in OUT if a.startswith('bridge_') for q in OUT[a]])   # places the photographs show without bicycles
DIRN=dict(N=(0,1),S=(0,-1),E=(1,0),W=(-1,0))
def bayrow(L,pitch,angle,fill,fdir,m,flip=1,cap=10**6,**k):
    """one row: bikes every `pitch`, wheels to the side fdir, leaning off square by 90-angle; gaps and clumps as in the photographs"""
    d,n,gap=rnd.uniform(0,.3),0,0
    while d<L.length and n<cap:
        a,b=L.interpolate(max(d-.2,0)),L.interpolate(min(d+.2,L.length));p=L.interpolate(d);h=math.hypot(b.x-a.x,b.y-a.y) or 1;u,v=(b.x-a.x)/h,(b.y-a.y)/h;nx,ny=-v,u
        if nx*fdir[0]+ny*fdir[1]<0:nx,ny=-nx,-ny
        if gap>0:gap-=1
        elif rnd.random()>fill:gap=rnd.choice((0,0,1,1,2)) if fill<.8 else 0   # empty places come in clumps
        else:
            dep=rnd.gauss(0,.09)
            if rnd.random()<.06:nx,ny=-nx,-ny                        # one in fifteen stands the wrong way round
            n+=bike(m,p.x+nx*dep,p.y+ny*dep,face(nx,ny)+(90-angle)*flip+(rnd.uniform(-9,9) if rnd.random()<.2 else 0),**k)
        d+=pitch*rnd.uniform(.82,1.22)+(rnd.uniform(.5,1.) if rnd.random()<.07 else 0)
    return n
def shifted(L,dx,dy):return LineString([(x+dx,y+dy) for x,y in L.coords])
def score(L,angle,fdir,k,extra=0):
    n=t=0
    for x,y,u,v,_ in along(L,max(1.3,L.length/30),.4):
        nx,ny=-v,u
        if nx*fdir[0]+ny*fdir[1]<0:nx,ny=-nx,-ny
        t+=1;n+=can('bike_city_blue',x,y,face(nx,ny)+90-angle,**{**KW,**k})
    return n/max(t,1)
EV={};BJ=[]
for m_ in re.findall(r'```json\n(.*?)```',open(P+'/research/bikes.md').read(),re.S):BJ=json.loads(m_)
ROADROW=set('hsh_road wmain_plaza clou_W clou_E zj6_N zj7_bays westgate_N westgate_S mingde_E zulong xt_lawn sci_east nisha_E wxy_lane tly_E zjy_NE_a zjy_NE_b lib_axis_W lib_axis_E lane_courts'.split())
MOP=dict(estand_arcade=9,lane_courts=3,wmain_plaza=11,arcade=3.6,zjy_S1=2,clou_W=1.5)
BJ+=[dict(id='estand_arcade',line=[[584.6,211],[583.6,232.5]],rows=1,pitch=.72,angle=82,fill=.9,front='E',n=26)]            # 東操.jpg: mopeds and bicycles along the arcade of the stand
BJ+=[dict(id='lane_courts',line=[[519,695.0],[553,696.7]],rows=1,pitch=.75,angle=62,fill=.8,front='S',n=30)]             # 2021年清華大學女生節.jpg: along the south kerb of the lane
BJ+=[dict(id='main_square_files',line=[[x,-259],[x,-276]],rows=1,pitch=.55,angle=88,fill=.8,front='W',n=28) for x in(669.5,673.8,678.6)]   # three files on the paving seen in research/sat.jpg
_d=next(q for q in BJ if q['id']=='dxy_front')                         # 丁香园: loose rows on both sides, the lane itself stays free
BJ=[q for q in BJ if q['id']!='dxy_front']+[dict(_d,id='dxy_S',line=[[176,471.1],[195,472.1]],rows=1,n=26,front='S'),dict(_d,id='dxy_N',line=[[175,479.2],[190.5,479.9]],rows=1,n=22,front='N')]
BJ=[q for q in BJ if q['id']!='xt_lawn']                               # 2006 picture only; no bicycles at the lawn today
for q in BJ:
    q['line']=dict(lib_axis_W=[[-19.6,116],[-18.5,79]],lib_axis_E=[[-11.,115],[-9.5,80]]).get(q['id'],q['line'])          # the photographed rows, fitted to the edges of the modelled court: walk in the middle
    L=LineString(q['line']);k=dict(road=2 if q['id'] in ROADROW else 1,**(dict(on=ANY) if q['id']=='t6_pines' else {}));u,v=q['line'][-1][0]-q['line'][0][0],q['line'][-1][1]-q['line'][0][1];h=math.hypot(u,v);u,v=u/h,v/h;c=L.centroid
    f=q['front']
    if f in DIRN:fd=DIRN[f]
    elif f=='wall':
        w_=None
        for rr in(6,12,20):
            try:w_=wall_at(c.x,c.y,rr);break
            except ValueError:pass
        fd=(-w_[2],-w_[3]) if w_ else (-v,u)
    elif f=='lawn':fd=(-1,0)
    else:fd=(-v,u)
    if abs(fd[0]*-v+fd[1]*u)<.35:fd=(-v,u)
    N,rows=q['n'],q['rows'];tag='bike evidenced';k_tag[0]=tag
    nx,ny=-v,u;gap=1.78*math.sin(math.radians(q['angle']))+.12;best=(-1,)
    L0=L;off=lambda M,dx,dy,i:shifted(M,dx+nx*(i-(rows-1)/2)*gap,dy+ny*(i-(rows-1)/2)*gap)
    for turn in(0,-2.5,2.5,-5,5,90):                                 # first as drawn; only when that fails, turned a little (or square to it) and further away
        if turn and best[0]>.72:break
        M=shapely.affinity.rotate(L0,turn,origin='centroid')
        if turn==90:nx,ny,gap0=-v,u,gap;a_,b_=M.coords[0],M.coords[-1];nx,ny=-(b_[1]-a_[1])/M.length,(b_[0]-a_[0])/M.length
        for r_ in np.arange(0,2.3 if q['id'].startswith('lib_axis') else 6.1 if not turn else 12.1,.75):
            for t in range(1 if r_==0 else 10):
                dx,dy=r_*math.cos(t*.628),r_*math.sin(t*.628);sc=np.mean([score(off(M,dx,dy,i),q['angle'],fd if turn!=90 else (nx,ny),k) for i in range(rows)])-r_*.018-(.12 if turn==90 else 0)
                if sc>best[0]+1e-9:best=(sc,dx,dy);L=M;fd_=fd if turn!=90 else (nx,ny)
            if best[0]>.93-r_*.018:break
    fd=fd_;a_,b_=L.coords[0],L.coords[-1];h=math.dist(a_,b_);u,v=(b_[0]-a_[0])/h,(b_[1]-a_[1])/h;nx,ny=-v,u
    got=0;m=mix(MOP.get(q['id'],1.))
    for e in range(3):                                               # lengthen the rows at their ends when places are lost to trees
        for i in range(rows):
            o=(i-(rows-1)/2)*gap;M=shifted(L,best[1]+nx*o,best[2]+ny*o)
            if e:
                a,b=M.coords[0],M.coords[-1];g=7;M=LineString([b,(b[0]+u*g,b[1]+v*g)]) if e==1 else LineString([a,(a[0]-u*g,a[1]-v*g)])
            sgn=1 if rows<3 or i%2==0 else -1
            if got<N:got+=bayrow(M,q['pitch'],q['angle'],q['fill'],(fd[0]*sgn,fd[1]*sgn),m,flip=1,cap=N-got,**k)
        if got>.85*N:break
    EV[q['id']]=(got,N,round(best[0],2),round(math.hypot(best[1],best[2]),1))
for x,y,r in((226,1022,0),(229,1022.4,4),(241,1021,-6),(247,1020,90),(-22,-543,80),(60,-543,95)):   # parcel station, 照澜院 shops
    set_(rnd.choice(('bike_trike_blue','bike_trike_red')),x,y,r,7,'trike',on=HARDS,road=1,door=1)
say('evidenced rows',sum(v[0] for v in EV.values()),'of',sum(v[1] for v in EV.values()),{k:v for k,v in EV.items() if v[0]<.8*v[1] or v[3]>3})
# bays without a picture of their own: along the wall beside the doors, then the edge of the lane that passes the building
def want(b):
    n,k,x,y,ar=b['name'] or '',b['kind'],*b['c'],b['area']
    if n in('大礼堂','工字厅','同方部','第二教学楼') or '太平间' in n or not BD.contains(Point(x,y)):return 0,1
    if '紫荆学生公寓' in n:return 105,.6
    if n=='第六教学楼A区':return 170,1
    if any(s in n for s in('紫荆园','桃李园','玉树园','芝兰园','清芬园','观畴园','听涛园','丁香园','闻馨园')):return 105,1
    if any(s in n for s in('第三教学楼','第四教学楼','第五教学楼','第六教学楼','明理楼','李文正馆')):return 110,1
    if n in('老馆','逸夫馆','人文社科图书馆（凯风楼）','法律图书馆','经济管理学院','苏世民书院','C楼 - 学生服务中心','新清华学堂'):return 100,1
    if k=='dormitory':return 46 if ar>800 else 30,.7
    if '食堂' in n or '餐厅' in n:return 25,2
    if '宿舍' in n:return 30,1.5
    if k in('university','college') or any(s in n for s in('馆','实验','楼（','FIT','李兆基','Future')) and k=='yes':return min(12+int(ar/200),34),1.6
    if k=='residential':return (6 if ar>450 else 0),2.5
    if k in('school','kindergarten','hospital','office','commercial','retail'):return 10,2
    if ar>500:return 8,2
    return 0,1
k_tag[0]='bike bays';GOT={};need=sorted(((want(b),b) for b in C['buildings'] if want(b)[0]),key=lambda q:-q[0][0]);LANES=[(LineString(w['pts']),hw(w) if w['tags']['highway'] in('residential','unclassified') else (1.7 if w['tags']['highway']=='service' else 1.0),w['tags']['highway']) for w in W if w['tags'].get('highway') in('residential','service','footway','pedestrian','unclassified') and len(w['pts'])>1];LT=shapely.STRtree([q[0] for q in LANES])
def inwards(L,c):
    """which side of the line holds point c"""
    p=L.interpolate(L.project(c));return c.x-p.x,c.y-p.y
for (n,mo),b in need:
    q=BPOLY.get(b['id'])
    if q is None:continue
    m=mix(mo);near=sum(1 for t in OCC.hits(q.buffer(22)) if t[1].startswith('bike_') and t[0].distance(q)<22);cl=[];doors=DB[b['id']][:6];left=max(0,n-near);have=0
    for x,y,nx,ny in doors:                                          # wall bays either side of every door
        for s in(-1,1):
            tx,ty=-ny*s,nx*s
            for o in(1.1,1.6,2.3,3.2,4.4):
                L=LineString([(x+tx*2.4+nx*o,y+ty*2.4+ny*o),(x+tx*19+nx*o,y+ty*19+ny*o)])
                for ang in(90,60):cl.append((L,(-nx,-ny),ang,dict(road=1,walk=1,door=1),0 if o<3 else .06))
    for g in(1.15,2.6):                                              # along the other walls
        o=q.buffer(g,join_style=2).simplify(1.)
        for ring in ([o.exterior] if o.geom_type=='Polygon' else []):
            for a,c in zip(ring.coords,ring.coords[1:]):
                h=math.dist(a,c)
                if h>7:
                    u,v=(c[0]-a[0])/h,(c[1]-a[1])/h
                    for d0 in np.arange(1.5,h-5,17):cl.append((LineString([(a[0]+u*d0,a[1]+v*d0),(a[0]+u*min(d0+16,h-1),a[1]+v*min(d0+16,h-1))]),inwards(LineString([a,c]),q.centroid),90,dict(road=1,walk=1,door=1),.12))
    for i in LT.query(q.buffer(26)):                                 # edges of lanes and roads near by
        W_,half,kind=LANES[i];I=W_.intersection(q.buffer(26))
        for J in (I.geoms if hasattr(I,'geoms') else [I]):
            if J.geom_type!='LineString' or J.length<8:continue
            for s in(-1,1):
                offs=(half+1.15,half+2.2,half+3.4) if kind in('residential','unclassified') else (half+1.0,half+1.9)
                for o in offs:
                    M=J.offset_curve(o*s)
                    if M.geom_type!='LineString' or M.length<8:continue
                    for d0 in np.arange(.5,M.length-6,18):
                        T=shapely.ops.substring(M,d0,min(d0+17,M.length-.5));p=T.interpolate(.5,normalized=True);w_=J.interpolate(J.project(p));cl.append((T,(p.x-w_.x,p.y-w_.y),75 if o>half else 80,dict(road=2,walk=1,door=1,**(dict(on=(PAVE,)) if kind in('residential','unclassified','service') else {})),.1 if kind!='footway' else .16))
    sc=[]
    for c in cl:
        if c[0].intersects(NOBIKE):continue
        v=score(c[0],c[2],c[1],c[3])
        if v>.45:sc.append((v-c[4]+rnd.uniform(0,.06),len(sc),c))
    sc.sort(reverse=True)
    for v,_,(L,fd,ang,k,_p) in sc:
        if have>=left:break
        if score(L,ang,fd,k)<.4:continue                              # taken by an earlier row
        have+=bayrow(L,.5 if n>=100 else .56 if n>=40 else .72,ang,.86 if n>=100 else .72 if n>=40 else .6,fd,m,flip=rnd.choice((-1,1)),cap=min(left-have,34),**k)
    GOT[b['name'] or b['id']]=(have+near,n)
nb=sum(len(v) for a,v in OUT.items() if a.startswith('bike_'));say('bikes',nb,'wanted',sum(q[0][0] for q in need),'short',{k:v for k,v in GOT.items() if v[1]>=100 and v[0]<.6*v[1]})
# ================================================================== 9 people and moving traffic (research/people.md 8), a term-time June afternoon
PJ={}
for m_ in re.findall(r'```json\n(.*?)```',open(P+'/research/people.md').read(),re.S):PJ=json.loads(m_)
VIS=dict(zip([f'person_walk_{i:02d}' for i in(0,1,2,3,4,5,6,7,8,9,10,13,14,15)],(5,7,8,3,12,12,12,4,7,8,4,10,4,9)))
STU=dict(person_walk_00=26,person_walk_01=16,person_walk_02=18,person_walk_08=13,person_walk_09=16,person_walk_15=5,person_walk_10=2)
RES=dict(person_walk_07=26,person_walk_14=26,person_walk_15=12,person_walk_05=8,person_walk_06=7,person_walk_13=6,person_walk_09=6,person_walk_01=5)
STAND_V={'person_stand_02':4,'person_stand_03':2,'person_stand_01':4,'person_stand_04':2,'person_stand_10':2}
RIDE=[f'rider_{i:02d}' for i in range(10)];ST={}
PEOPLE=('person','rider','jog','push','sit_')
def pcan(a,x,y,r,road=2,on=HARDS,mutual=.06,seat=0,**k):
    """people: a metre from trunks and parked bicycles, clear of everything else"""
    if not can(a,x,y,r,on=on,road=road,g=mutual,tree=0 if seat else .5,core=0,**k):return False
    p=Point(x,y).buffer(1.02)
    return not any(t[1].startswith(('bike_','car_','ev_hatch')) for t in OCC.hits(p)) and not any(q.distance(Point(x,y))<.85 for q,_ in TR.hits(p))
def person(a,x,y,r,tag='people',reach=1.2,**k):
    for u,v in near_spots(x,y,reach,.45):
        if pcan(a,u,v,r,**k):put(a,u,v,r,rnd.uniform(.97,1.03) if 'person' in a else 1,tag=tag);return u,v
def group(kind):
    if kind=='visitor':return rnd.choices((1,2,3,4,5),(10,28,26,18,6))[0]
    if kind=='resident':return rnd.choices((1,2,3),(55,38,7))[0]
    return rnd.choices((1,2,3),(62,28,10))[0]
def walkers(x,y,dx,dy,n,pool,tag,**k):
    """n people abreast and slightly staggered, going the same way"""
    m=0;fam=n>=3 and pool is VIS
    who=['person_walk_04','person_walk_05',rnd.choice(('person_walk_06','person_walk_13')),pick(pool),pick(pool)][:n] if fam else [pick(pool) for _ in range(n)]
    for i,a in enumerate(who):
        o=(i%3-(min(n,3)-1)/2)*.78;b=(i//3)*1.+rnd.uniform(-.18,.18);m+=bool(person(a,x-dy*o-dx*b,y+dx*o-dy*b,face(dx,dy)+rnd.gauss(0,5),tag,.9,**k))
    return m
def photo(x,y,back,tag,grad=0,dist=None,**k):
    """somebody posing with the sight behind, the photographer facing them; `back` is the unit vector from the pair to the sight"""
    bx,by=back;d=dist or rnd.uniform(2.6,5.2);m=0
    if grad:who=['person_stand_07','person_stand_11'][:1+(rnd.random()<.6)]
    else:who=rnd.choice((['person_stand_10'],['person_stand_04'],['person_stand_04','person_stand_10'],['person_stand_03'],['person_stand_10','person_stand_03']))
    for i,a in enumerate(who):m+=bool(person(a,x+bx*d/2-by*(i-.5*(len(who)-1))*1.0,y+by*d/2+bx*(i-.5*(len(who)-1))*1.0,face(-bx,-by)+rnd.gauss(0,6),tag,.8,**k))
    m+=bool(person(rnd.choices(('person_stand_00','person_stand_09','person_stand_02'),(5,2,2))[0],x-bx*d/2,y-by*d/2,face(bx,by)+rnd.gauss(0,4),tag,.8,**k));return m
def tour(x,y,to,n,tag,**k):
    """guide with a raised arm, listeners in a loose arc facing the guide"""
    m=bool(person('person_stand_08',x,y,face(*to),tag,1.5,**k));c0=math.atan2(to[1],to[0])
    for i in range(n):
        ring=1.9+.95*(i//6);t=c0+(-1+2*((i%6)+.5)/6)*.85+rnd.gauss(0,.05);a=pick({'person_stand_02':3,'person_stand_03':3,'person_stand_10':1,'person_stand_04':2,'person_stand_01':2,'person_stand_00':2});u,v=x+ring*math.cos(t),y+ring*math.sin(t);m+=bool(person(a,u,v,face(x-u,y-v)+rnd.gauss(0,8),tag,.7,**k))
    return m
def talk(x,y,tag,**k):
    t=rnd.uniform(0,6.28);m=0
    if rnd.random()<.45:return bool(person('person_stand_01',x,y,rnd.uniform(0,360),tag,1.2,**k))
    for s in(0,math.pi):m+=bool(person(pick(STAND_V if s else {'person_stand_02':1,'person_stand_03':1}),x+.62*math.cos(t+s),y+.62*math.sin(t+s),face(-math.cos(t+s),-math.sin(t+s))+rnd.gauss(0,8),tag,.6,**k))
    return m
def ride(a,x,y,dx,dy,tag,reach=.8):return bool(person(a,x,y,face(dx,dy)+rnd.gauss(0,2.5),tag,reach))
SIGHT=dict(ermen_front=((.5,-302),None),sundial_apron=((12.6,-184.9),None),quad_west_road=((1,1),None),quad_east_road=((1,1),None),auditorium_plaza=((1,1),None),xuetang_front=((75,-172),None),shuimu_south_terrace=((-113,-72),None),lotus_pond_paths=((-370,-170),None),jinchunyuan_island=((-331,-164),None),main_square=((693,-240),None))
def away(id_,x,y):
    s=SIGHT.get(id_,((x,y+9),))[0];d=math.dist(s,(x,y)) or 1;return (s[0]-x)/d,(s[1]-y)/d
def zone_line(q):
    L=LineString(q['line']);nm={'qinghua_road_west':'清华路','qinghua_road_east':'清华路','xuetang_road':'学堂路','xinmin_road':'新民路','zhishan_road':'至善路','xichun_road':'熙春路','mingde_road':'明德路','zijing_road':'紫荆路'}.get(q['id'])
    if not nm:return L,None
    R=min(RLN[nm],key=lambda r:r.distance(L.centroid));a,b=sorted((R.project(Point(L.coords[0])),R.project(Point(L.coords[-1]))));S_=shapely.ops.substring(R,a,b);return (S_ if S_.length>.5*L.length else L),WIDTH[nm]
def at(L):
    d=rnd.uniform(1,L.length-1);p,a,b=L.interpolate(d),L.interpolate(d-.8),L.interpolate(d+.8);h=math.hypot(b.x-a.x,b.y-a.y) or 1;s=rnd.choice((-1,1));return p.x,p.y,(b.x-a.x)/h*s,(b.y-a.y)/h*s
SLOT=[]
for z in PJ['zones']:                                                # traffic first
    if z['kind']!='road':continue
    L,wd=zone_line(z)
    for a_,n in(('campus_bus',z.get('buses',0)),(None,z.get('cars',0)),('trike_cargo_teal',z.get('trikes',0)),('moped',z.get('scooters',0))):
        got=0
        for t in range(n*14):
            if got>=n:break
            x,y,dx,dy=at(L);a=a_ or pick(CARS);o=2.0 if a!='moped' else 2.6
            if any(math.dist((x,y),s)<16 for s in SLOT) or any(math.dist((x,y),b[:2])<12 for b in BRS) and a_=='campus_bus':continue
            if a=='moped':a=rnd.choice(RIDE)
            u,v=x+dy*o,y-dx*o                                        # keep right
            if can(a,u,v,face(dx,dy),on=(ASPH,PAVE),road=2,g=.35,tree=.1,core=0):put(a,u,v,face(dx,dy),tag='traffic');SLOT.append((x,y));got+=1
def zone(z):
    id_,N,mix_,kind=z['id'],z['count'],z['mix'],z['kind'];m0=TAG['people '+id_];tag='people '+id_;pool=dict(visitor=VIS,resident=RES).get(kind,STU);cnt=lambda:TAG[tag]
    area=Polygon(z['area']).buffer(0) if 'area' in z else None;L,wd=(None,None) if area is not None else zone_line(z);on=(GREEN,) if id_=='quad_lawn' else ANY if kind=='sport' else HARDS;w=z.get('width',4)
    def spot():
        if area is not None:
            a,b,c,d=area.bounds
            while 1:
                x,y=rnd.uniform(a,c),rnd.uniform(b,d)
                if area.contains(Point(x,y)):
                    t=rnd.choice((0,.5,1,1.5))*math.pi+rnd.gauss(0,.25);return x,y,math.cos(t),math.sin(t)
        x,y,dx,dy=at(L);o=rnd.uniform(-.42,.42)*w;return x-dy*o,y+dx*o,dx,dy
    for i in range(z.get('guards',0)):
        x,y,*_=spot();person('person_stand_05',x,y,0 if id_!='west_gate' else -90,tag,2.5)
    grads=z.get('gowns',0)
    for i in range(12*N):
        if cnt()>=N:break
        x,y,dx,dy=spot();p=pick(mix_)
        if i==0 and z.get('guides'):p='listen'
        if p in('listen',) :
            if z.get('guides') and (i==0 or cnt()<N*.5 and i<6):b=away(id_,x,y);tour(x,y,(-b[0],-b[1]),min(int(N*mix_.get('listen',30)/100)+2,16),tag)
            else:talk(x,y,tag)
        elif p in('pose_photo','shoot_photo'):
            b=away(id_,x,y)
            if id_ in('quad_west_road','quad_east_road'):b=(-.15 if 'east' in id_ else .15,.99)
            if grads>2:photo(x,y,b,tag,1);grads-=2
            else:photo(x,y,b,tag)
        elif p in('walk','umbrella_walk','read','push_bike','cycle','run','basketball','football','stand','sit_bench','sit_lawn'):
            n=min(group(kind),N-cnt()+1)
            if p=='cycle':
                if wd:o=wd/2-rnd.uniform(1.2,2.4);x,y,dx,dy=at(L);x,y=x+dy*o,y-dx*o
                ride(rnd.choice(RIDE),x,y,dx,dy,tag)
                if rnd.random()<.25:ride(rnd.choice(RIDE),x+dy*.95-dx*.5,y-dx*.95-dy*.5,dx,dy,tag)
            elif p=='push_bike':person(rnd.choice(('push_bike_00','push_bike_01')),x,y,face(dx,dy),tag)
            elif p in('walk','umbrella_walk'):
                if wd:x,y,dx,dy=at(L);o=wd/2+(rnd.uniform(.9,2.2) if rnd.random()<.8 else -.55);x,y=x+dy*o,y-dx*o
                if p=='umbrella_walk':person(rnd.choice(('person_walk_03','person_walk_10')),x,y,face(dx,dy),tag,on=on)
                elif kind=='visitor' and grads>0:person('person_walk_11',x,y,face(dx,dy),tag);grads-=1
                else:walkers(x,y,dx,dy,n,pool,tag,on=on)
            elif p=='read':person('person_walk_02',x,y,face(dx,dy),tag)
            elif p=='run' :
                person(rnd.choice([f'jog_{i:02d}' for i in range(4)]),x,y,face(dx,dy),tag,on=on)
            elif p in('basketball','football'):
                t=rnd.uniform(0,6.28);person(rnd.choice([f'jog_{i:02d}' for i in range(4)]),x,y,math.degrees(t),tag,on=on,reach=.8)
            elif p=='stand':
                if id_=='ermen_queue':continue
                talk(x,y,tag,on=on)
            elif p=='sit_lawn':break
for z in PJ['zones']:
    if z['id'] in('east_track','west_track','zijing_field','ermen_queue','quad_lawn'):continue
    zone(z);ST[z['id']]=(TAG['people '+z['id']],z['count'])
# the queue east of the old gate: one behind the other, some turned to a neighbour
q=PJ['zones'][[z['id'] for z in PJ['zones']].index('ermen_queue')];L=LineString(q['line']);d=0;i=0
while i<q['count'] and d<L.length+4:
    p=L.interpolate(min(d,L.length));a=pick({**STAND_V,'person_walk_02':2,'person_stand_07':0});i+=bool(person(a,p.x+rnd.gauss(0,.12)+max(0,d-L.length),p.y+rnd.gauss(0,.12),-90+rnd.gauss(0,14) if rnd.random()<.75 else rnd.uniform(0,360),'people ermen_queue',.8));d+=rnd.uniform(1.05,1.6)
# tracks: runners anticlockwise on the lanes, walkers on the outer lane
for id_,poly,off in(('east_track',None,0),('west_track',None,0),('zijing_field',None,0)):
    z=PJ['zones'][[q['id'] for q in PJ['zones']].index(id_)];x0,y0=np.min(z['area'],0);x1,y1=np.max(z['area'],0);cand=[Polygon(b['pts']) for b in [] ]
    cx,cy=(x0+x1)/2,(y0+y1)/2;N=z['count'];n=0
    for t in range(N*30):
        if n>=N:break
        th=rnd.uniform(0,2*math.pi);rad=np.arange(8,130,.6);X,Y=cx+rad*math.cos(th),cy+rad*math.sin(th);s=surf(X,Y)==COURT
        if not s.any():break
        inner=[k for k in range(1,len(s)) if s[k] and surf(X[k],Y[k])==COURT];k=rnd.choice(inner);x,y=X[k],Y[k];h=1e-1
        w_,hh=(x1-x0)/2,(y1-y0)/2;st=max(0,hh-w_)                     # stadium shape: straight sides, half circles at the ends
        ux,uy=(x-cx,0) if abs(y-cy)<st else (x-cx,y-cy-math.copysign(st,y-cy));l=math.hypot(ux,uy) or 1
        if l<w_*.62:continue
        a=rnd.choice(('jog_00','jog_01','jog_02','jog_03')) if rnd.random()<z['mix'].get('run',60)/85 else pick(STU);n+=bool(person(a,x,y,face(-uy/l,ux/l)+rnd.gauss(0,3),'people '+id_,.5,on=(COURT,)))
    ST[id_]=(n,N)
# nobody on the great lawn: visitors keep to the paving round it
# guided parties under way: guide in the red vest in front, two or three abreast behind
for a_,b_,n in(((-20.5,-150),(-22.5,-125),12),((-96,-52),(-104,-56),9),((-286,-190),(-284,-215),10),((44.5,-128),(42.5,-108),8)):
    h=math.dist(a_,b_);dx,dy=(b_[0]-a_[0])/h,(b_[1]-a_[1])/h
    if person('person_walk_12',*b_,face(dx,dy),'people party',2):
        for i in range(n):o=(i%3-1)*.85;d=2.+(i//3)*1.25;person(pick(VIS),b_[0]-dx*d-dy*o+rnd.gauss(0,.1),b_[1]-dy*d+dx*o+rnd.gauss(0,.1),face(dx,dy)+rnd.gauss(0,7),'people party',.6)
# seats: about one bench in five is taken
for x,y,r in SEATP:
    if rnd.random()>.24:continue
    a=next((k for k,L in OUT.items() if k.startswith('seat_') and any(abs(q[0]-x)<.02 and abs(q[1]-y)<.02 for q in L)),'')
    if not a.startswith(('seat_gift','seat_granite_slab','seat_granite_ends','seat_steel','seat_frame')):continue
    c,n=math.cos(math.radians(r)),math.sin(math.radians(r));
    for o in rnd.choice(((0,),(-.36,.36),(.33,))):put(f'sit_bench_{rnd.randrange(4):02d}',x+c*o,y+n*o,r+rnd.gauss(0,4),1,tag='people seated',occ=False)
# everybody else: footways and lanes of the whole campus, thicker where the day takes people
def heat(x,y):
    v=.16
    for cx,cy,s,h in((230,-60,190,1.),(300,720,210,1.),(400,180,200,.9),(20,350,140,.6),(0,-150,130,.8),(690,-300,150,.6),(-330,-150,170,.5),(-60,-500,170,.45),(-350,200,160,.35),(780,650,120,.5),(500,950,150,.6)):v+=h*math.exp(-((x-cx)**2+(y-cy)**2)/(2*s*s))
    return v
FW=[]
for w in W:
    h=w['tags'].get('highway')
    if h in('footway','path','pedestrian','service','residential','steps') and h!='steps' and len(w['pts'])>1:
        L=LineString(w['pts']);c=L.interpolate(.5,normalized=True)
        if BD.contains(c) and L.length>5:FW.append((L,hw(w) if h in('residential',) else .9,h,L.length*heat(c.x,c.y)*(1.25 if h!='service' else .6)))
wt=[q[3] for q in FW];t=0
while TAG['people about']<330 and t<4000:
    t+=1;L,half,h,_=rnd.choices(FW,wt)[0];x,y,dx,dy=at(L);kind='resident' if x<-60 and y<-430 or x<-240 and y>60 or 60<x<330 and y<-480 else 'student'
    if h=='residential' and rnd.random()<.5 or h!='residential' and rnd.random()<.13:o=max(half-1.5,.5);ride(rnd.choice(RIDE),x+dy*o,y-dx*o,dx,dy,'people about')
    else:o=half+.5 if h=='residential' else rnd.uniform(-.5,.5);walkers(x+dy*o,y-dx*o,dx,dy,group(kind),RES if kind=='resident' else STU,'people about')
for x,y,r in((-740,-418,-90),(2,-309,0),(-228,-411,0)):person('person_stand_05',x,y,r,'people staff',3)
for x,y in((250,268),(-60,-545),(355,840),(520,600),(700,-450),(-20,-200)):person('person_stand_06',x,y,rnd.uniform(0,360),'people staff',4)
np_=sum(len(v) for a,v in OUT.items() if a.startswith(PEOPLE));say('people',np_,'traffic',TAG['traffic'],'short',{k:v for k,v in ST.items() if v[0]<.8*v[1]})
# ================================================================== 10 check and write
COL=[('person',(255,60,200)),('rider',(255,0,120)),('jog',(255,60,200)),('push',(255,0,120)),('sit_',(255,140,255)),('bike',(0,230,255)),('car_',(255,40,40)),('ev_',(255,40,40)),('campus_bus',(190,60,255)),('coach',(190,60,255)),('truck',(190,60,255)),('trike',(190,60,255)),('lamp',(255,235,0)),('banner',(255,170,0)),('seat',(60,255,60)),('table',(60,255,60)),('pergola',(60,255,60)),('bin',(0,150,60)),('mon_',(255,255,255)),('pavilion',(255,255,255)),('bridge',(200,200,200)),('sign',(80,120,255)),('board',(80,120,255)),('rail',(170,255,170))]
def colour(a):return next((c for k,c in COL if a.startswith(k)),(255,200,140))
def picture(name,x0,y0,x1,y1,w=1000,out=P+'/out/'):
    sys.path.insert(0,P+'/research');k=w/(x1-x0)
    f=out+f'layout_props_{name}.jpg';import subprocess;subprocess.run([sys.executable,P+'/research/crop.py',*map(str,(x0,y0,x1,y1)),f,str(w),'--plain'],stdout=subprocess.DEVNULL,check=True)
    im=Image.open(f).convert('RGB');d=ImageDraw.Draw(im)
    for q,*_ in {id(t[0]):t for v in TR.d.values() for t in v}.values():
        c=q.centroid
        if x0<c.x<x1 and y0<c.y<y1:X,Y=(c.x-x0)*k,(y1-c.y)*k;d.ellipse([X-2,Y-2,X+2,Y+2],outline=(40,150,40))
    for a,L in OUT.items():
        for x,y,z,r,s in L:
            if x0-5<x<x1+5 and y0-5<y<y1+5:
                q=[((u-x0)*k,(y1-v)*k) for u,v in rect(_F[a],x,y,r,s).exterior.coords];c=colour(a);d.polygon(q,outline=c,fill=c if k*1<9 or a.startswith(('person','lamp','sign')) else None)
                f0=_F[a][1]*s;t=math.radians(r);X,Y=(x+math.sin(t)*-f0-x0)*k,(y1-(y+math.cos(t)*f0))*k
                if a.startswith(('person','bike','rider','seat','car')) and k>4:d.line([((x-x0)*k,(y1-y)*k),(X,Y)],fill=(0,0,0),width=1)
    im.save(f,quality=88);return f
ITEMS=[]
def items():
    ITEMS.clear()
    for a in sorted(OUT):
        for i,(x,y,z,r,s) in enumerate(OUT[a]):ITEMS.append((a,i,rect(_F[a],x,y,r,s,-.01),x,y,r))
items()
def check():
    bad=collections.defaultdict(list);T=shapely.STRtree([q[2] for q in ITEMS]);nr=lambda a:a.startswith('bridge') or a.startswith(('lamp_library','lamp_ground')) or a=='mon_shihuang' or a.endswith('_post') and a!='chain_post'
    for n,(a,i,q,x,y,r) in enumerate(ITEMS):
        if nr(a):continue
        X,Y=lattice(_F[a],x,y,r,step=.3);I,J=cell(X,Y);sf=SURF[J,I]
        if SOL[J,I].any():bad['inside a building or a modelled object'].append((a,x,y))
        if (sf==WATER).any() and not a.startswith('rail_canal'):bad['in water'].append((a,x,y))
        if a.startswith(('bike_','car_','ev_','campus','trike','rider','push')) and (sf==GREEN).any():bad['wheels on a lawn'].append((a,x,y))
        for m in T.query(q):
            if m<=n:continue
            b,_,p,u,v,_r=ITEMS[m]
            if nr(b) or a.startswith('seat_') and b.startswith('sit_bench') or b.startswith('seat_') and a.startswith('sit_bench'):continue
            if a.startswith('sit_bench') and b.startswith('sit_bench') or a.startswith('rail') and b.startswith('rail'):continue
            if q.intersection(p).area>.004:bad['overlap'].append((a,b,round(x,1),round(y,1)))
        if a.startswith(('person','rider','jog','push')):
            c=Point(x,y)
            if any(t[0].distance(c)<.6 and t[1] in _big for t in TR.hits(c.buffer(.6))):bad['person within a metre of a trunk'].append((a,x,y))
            if any(ITEMS[m][0].startswith('bike_') and ITEMS[m][2].distance(c)<.95 for m in T.query(c.buffer(1.))):bad['person within a metre of a parked bicycle'].append((a,x,y))
        elif not a.startswith(('planter_stone','mon_','pavilion','seat_','table','pergola','rail','sit_','lamp','banner','sign','bollard','camera')) and any(True for _ in TR.hits(q)):bad['on a tree'].append((a,x,y))
        if not BD.buffer(60).contains(Point(x,y)):bad['outside the campus'].append((a,x,y))
    return bad
BAD=check();DROP=set()
for k in('wheels on a lawn','inside a building or a modelled object','in water','on a tree','person within a metre of a trunk','person within a metre of a parked bicycle'):
    for q in BAD.get(k,()):
        if q[0].startswith(('bike_','bin_','person','rider','car_','ev_','push','jog')):DROP.add(tuple(q))
for a in OUT:OUT[a]=[q for q in OUT[a] if not(a.startswith(('person','sit_')) and abs(q[0]-.4)<1.7 and -318<q[1]<-296) and (a,q[0],q[1]) not in DROP and not(a.startswith(('person','lamp_crook','sit_')) and any(v.contains(Point(q[0],q[1])) for v in VIEW)) and not(a.startswith(('car','ev_','campus')) and -32<q[0]<26 and -326<q[1]<-300) and not(a=='campus_bus' and 640<q[0]<745 and -335<q[1]<-250) and not(a.startswith(('car','ev_')) and 505<q[0]<522 and 204<q[1]<234) and not(a=='lamp_crook' and any(math.dist(q[:2],e)<3 for e in((5.5,-190.1),(.5,-39.2),(-103.05,-299.22))))]
items();BAD=check();say('left out after the check',len(DROP));say('checked',len(ITEMS),'objects;',{k:(len(v),v[:6]) for k,v in BAD.items()} or 'no fault found')
import runpy as _rp                                                  # precincts with a list of their own: blender/patch_*.py with PROPS_OUT (polygons emptied) and PROPS_IN [(asset,x,y,z,rot,scale)]
for _f in sorted(glob.glob(P+'/blender/patch_*.py')):
    if 'PROPS_IN' not in open(_f).read():continue
    _d=_rp.run_path(_f);_o=[Polygon(q).buffer(0) for q in _d.get('PROPS_OUT',())];_n=sum(map(len,OUT.values()))
    for a in OUT:OUT[a]=[q for q in OUT[a] if not any(o.contains(Point(q[0],q[1])) for o in _o)]
    _m=sum(map(len,OUT.values()))
    for a,x,y,z,r,s_ in _d['PROPS_IN']:OUT.setdefault(a,[]).append([round(x,2),round(y,2),round(z,3),round(r,1),s_])
    say(os.path.basename(_f),'props out',_n-_m,'in',len(_d['PROPS_IN']))
unknown=[a for a in OUT if a not in DIM];assert not unknown,unknown
json.dump({a:OUT[a] for a in sorted(OUT)},open(P+'/data/props.json','w'),separators=(',',':'))
KIND=collections.Counter()
for a,v in OUT.items():KIND[next((k for k in('bike_','person_','rider_','jog_','push_','sit_','car_','ev_','lamp_','bannerpole','seat_','table_','bin_','mon_','pavilion_','bridge_','sign_','board_','bollard_','rail_','planter_') if a.startswith(k)),'other')]+=len(v)
say('written',P+'/data/props.json',os.path.getsize(P+'/data/props.json')//1024,'kB',len(OUT),'assets',dict(KIND));print('not placed:',sorted(a for a in DIM if a not in OUT))
if '--pic' in sys.argv:
    for n,b in dict(quad=(-60,-345,80,-30,900),library=(-60,40,120,200),main=(540,-360,860,-100),zijing=(170,750,450,960),clou=(300,620,480,800),teaching=(300,-190,520,60),westgate=(-790,-450,-600,-380),tingtao=(90,190,300,340),south_dorms=(-60,250,250,460),housing=(-370,-690,-160,-460),sports=(500,100,760,330),lotus=(-500,-280,-270,-80)).items():picture(n,*b[:4],b[4] if len(b)>4 else 1000)
    say('pictures')
