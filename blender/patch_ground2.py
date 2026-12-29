"""Ground gaps the photo reviewers left. Executed by lay_ground.py (PATCH); z_ground2.py builds what stands above the ground and imports the outlines from here; lay_trees.py takes BANK_Z.
[P] photo, [S] satellite (research/crop.py). Points come from [S] unless said otherwise; what no picture shows is marked (assumed)."""
import math as _m
# ---------------------------------------------------------------- 清华路 west, north side: rubble wall and grass bank with pines
# [P] ref/trees/web_qinghualu_ginkgo_pine_slope.jpg, camera solved on the road (9.6 m) and its centre line; [S] pine crowns and a bright south slope x -550..-530.
# Frame of the road: s along the axis (0 at the corner of 近春路, negative to the west), o = metres north of the axis.
_QA=(-466.3,-425.2);_QL=_m.hypot(96.6,6.7);_QU=(96.6/_QL,6.7/_QL)
def qw(s,o):return (_QA[0]+s*_QU[0]-o*_QU[1],_QA[1]+s*_QU[1]+o*_QU[0])
def ql(x,y):x,y=x-_QA[0],y-_QA[1];return x*_QU[0]+y*_QU[1],-x*_QU[1]+y*_QU[0]
Q_KERB,Q_WALL,Q_BACK=4.8,7.1,22.                            # kerb, wall front [P]; foot of the back slope (assumed, the garden path begins behind it)
Q_S=(-93.4,-18.)                                            # west end at the cycle way [P] [S]; east end where the paved corner with the sculpture begins (assumed taper)
def _tab(t,x):
    if x<=t[0][0]:return t[0][1]
    for (a,u),(b,v) in zip(t,t[1:]):
        if x<=b:return u+(v-u)*(x-a)/(b-a)
    return t[-1][1]
Q_TOP=[(-93.4,.6),(-63.01,.6),(-63.,1.15),(-23.01,1.15),(-23.,.6),(-18.,.6)]                     # top of the wall above the road: one step [P]
Q_CREST=[(-93.4,.05),(-92,.55),(-81,2.2),(-68,3.),(-60,3.4),(-53,3.8),(-27,3.8),(-18.,.05)]      # [P] west of s=-27
def q_z(s,o):
    """ground of the bank, None outside it"""
    if not(Q_S[0]<=s<=Q_S[1] and Q_WALL<=o<=Q_BACK):return None
    H=_tab(Q_CREST,s)-.05;a=max(0,_tab(Q_TOP,s)-.13+.40*(o-Q_WALL-.35));k=.45
    h=max(k-abs(a-H),0)/k;z=max(0,min(a,H)-h*h*k*.25)                                            # slope 1:2.5 [P], rounded crest
    t=min(1,max(0,(o-15.6)/(Q_BACK-15.6)));return .05+z*(1-t*t*(3-2*t))
def BANK_Z(x,y):return q_z(*ql(x,y))
# lane between the ball courts: kerb lines, (start, end, side), side +1 = kerb stone to the left of travel. [P] ref/c_north/2021年清華大學女生節.jpg
LANE_KERB=[((511.84,700.2),(631.84,706.2),1),((597.16,698.06),(512.16,693.81),1)]
TREES_OFF=[[(-554.,110.6),(-522.4,112.4),(-520.,77.6),(-554.,75.6)]]                          # lawns of 医学科学楼: open grass without trees [P] [S]
GATE=(710.5,-828.)                                          # centre of the island in z_gates.py
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _GP,LineString as _GL,Point as _GPt,box as _gbox
    from shapely.ops import unary_union as _GU
    from shapely.affinity import rotate as _grot,translate as _gtr
    def _bands(o,r,ps,wd,L=120.,ax=0):
        """bands of width wd at the distances ps along the axis turned by r about o; ax 0: bands run across x, 1: across y"""
        g=[_gbox(p-wd/2,-L,p+wd/2,L) if ax==0 else _gbox(-L,p-wd/2,L,p+wd/2) for p in ps];return _gtr(_grot(_GU(g),r,origin=(0,0)),*o)
    def _rng(a,b,st):return [a+st*i for i in range(int(round((b-a)/st))+1)]
    def _ways(r,skip=lambda g:False):
        """footways of the region r as the road code will draw them"""
        g=[LB(w['pts'],2.4,'round','round') for w in W if tag(w,'highway') in('footway','path','cycleway') and len(w['pts'])>1];return _GU([q for q in g if q.intersects(r) and not skip(q)])
    _GPITS=[]
    def _gpit(x,y,r,a=1.2):
        _GPITS.append((x,y));q=lambda w:_grot(_gbox(x-w/2,y-w/2,x+w/2,y+w/2),r,origin=(x,y));put('pit',q(a),'g_soil',LEVEL['pit'],r);put('pitframe',q(a+.2),'g_granite',.0,r)
    _SMALL=('hedge_box','hedge_juniper','shrub_ball','lotus','reed','rose','forsythia','lilac')
    _TRK=json.load(open(R+'/data/trees.json')) if os.path.exists(R+'/data/trees.json') else []
    def _inpits(g,r):
        for t in _TRK:
            if t['k'] not in _SMALL and g.contains(_GPt(t['x'],t['y'])):_gpit(t['x'],t['y'],r)
    def _qinghua():
        a,b=Q_S;put('walk',_GP([qw(a-1.2,Q_KERB),qw(b+1.,Q_KERB),qw(b+1.,Q_WALL),qw(a-1.2,Q_WALL)]),'g_brick_walk',0.,4.)
        put('plant',_GP([qw(a+.6,Q_WALL),qw(b-.4,Q_WALL),qw(b-.4,Q_BACK-1),qw(a+.6,Q_BACK-1)]),'g_soil',.05,4.)          # hidden under the bank
    def _medical():
        # 医学科学楼 [P] ref/bld_west/清華大學醫學科學樓2.jpg, 醫學科學樓.jpg: mown lawns with a grey kerb, axis path and cross path in dark setts between pale bands
        o=(-550.,102.7);r=_m.degrees(_m.atan2(-25,30));o=(-550.,102.9);L=38.6
        f=lambda u,v:(o[0]+u*_m.cos(_m.radians(r))-v*_m.sin(_m.radians(r)),o[1]+u*_m.sin(_m.radians(r))+v*_m.cos(_m.radians(r)))
        ap=_GP([(-562.4,111.6),(-558.6,118.6),(-553.4,119.),(-546.6,109.6),(-551.8,99.4),(-556.,103.6),(-557.4,109.)])
        path=_GP([f(-6,-2.3),f(L,-2.3),f(L,2.3),f(-6,2.3)]);cr=_GP([(-521.6,113.),(-516.9,113.),(-514.6,78.2),(-519.8,77.8)])
        for g,q,vs,us in((path.difference(ap),r,(-2.15,-.8,.8,2.15),_rng(-6,L,1.25)),(cr,-86.6,(-2.3,-.75,.75,2.3),_rng(-20,20,1.25))):
            c=o if g is not cr else (-518.4,95.6);put('walk',g.intersection(_GU([_bands(c,q,vs,.32,90,1),_bands(c,q,us,.3,6,0)])),'g_slab_axis',0,q,c,amin=.01);put('walk',g,'g_brick_dark',0,q,c)
        put('walk',ap.difference(bld),'g_slab_axis',0,3.)
        k=_ways(_gbox(-562,70,-505,121),lambda g:g.intersection(path.buffer(1.5)).area>.6*g.area)
        for q in([(-553.4,110.6),(-522.4,112.4),(-520.6,81.),(-519.9,78.)],[(-555.4,106.),(-553.9,76.),(-521.,78.)]):put('lawn2',_GP(q).difference(_GU([k,path,cr,ap])),'g_lawn',.05,3.)
        put('cover',_GP([(-553.2,114.9),(-523.2,116.9),(-523.2,120.4),(-553.2,118.8)]).difference(_GU([k,ap])),'g_lawn_dark',.05,3.)              # low planting at the foot of the north wing [P]
    def _life():
        # 生命科学馆 [P] ref/bld_west/清華大學生命科學館.jpg: the lawn runs up to the wall, block paving widens before the corner door
        r=_GP([(-395.4,62.),(-378.,62.),(-376.2,23.6),(-383.,20.),(-392.,28.),(-395.4,40.)]);k=_ways(r,lambda g:g.centroid.x>-384.5 and g.centroid.y<56)
        put('walk',_GP([(-389.6,65.2),(-389.6,60.6),(-386.4,54.4),(-379.2,53.8),(-378.8,60.2),(-376.6,63.4),(-379.,67.)]).difference(bld),'g_brick_walk',0,3.)
        put('lawn2',r.difference(_GU([k,bld])),'g_lawn',.05,3.)
    def _jinchun():
        # 近春园 hotel [P] ref/bld_west/清華大學近春園樓.jpg: grey block paving with pale bands up to the kerb, no soil; [S] parking bays x -523..-503
        g=_GP([(-519.6,-154.2),(-494.4,-152.4),(-498.8,-181.4),(-515.9,-181.6)]);c=(-519.6,-165.)
        _inpits(g,3.)
        put('paving',g.intersection(_GU([_bands(c,3.,_rng(0,30,6.),.3,60,0),_bands(c,3.,_rng(-18,18,6.),.3,60,1)])),'g_slab_axis',0,3.,c,amin=.01);put('paving',g,'g_brick_grey',0,3.,c)
        put('cover',_GP([(-521.9,-151.2),(-494.4,-149.3),(-493.1,-144.),(-520.,-144.6)]).difference(_ways(_gbox(-523,-153,-490,-140))),'g_lawn_dark',.05,3.)          # hedged beds of the house to the north [S]
    def _hospital():
        # 校医院 outpatient court [P] ref/bld_west/清華大學校醫院.jpg: concrete slabs, towards the road red blocks with grey bands, a grass corner on either side
        c=(-494.,-122.);put('paving',_GP([(-505.,-115.6),(-494.2,-115.),(-493.4,-128.4),(-504.4,-128.8)]).difference(bld),'g_concrete_slab',0,3.,c)
        g=_GP([(-494.2,-116.2),(-490.4,-116.),(-489.8,-127.6),(-493.5,-127.8)]);put('paving',g.intersection(_bands(c,3.,(.9,2.9),.3,30,0)),'g_granite',0,3.,c,amin=.01);put('paving',g,'g_brick_red',0,3.,c)
        put('lawn2',_GP([(-496.3,-104.),(-490.9,-104.),(-490.4,-115.7),(-495.6,-115.7)]).difference(bld),'g_lawn',.05,3.);put('lawn2',_GP([(-494.2,-128.2),(-489.8,-128.),(-489.2,-138.),(-493.6,-138.)]).difference(bld),'g_lawn',.05,3.)
    def _heshanheng():
        # 何善衡楼 south front [P] ref/bld_center (Ho_Sin_Hang 092846, 102723): red block paving with pale strips where cars stand; [S] paved from the porch to the road
        g=_GP([(480.6,-15.),(514.8,-13.6),(515.6,-32.),(481.2,-32.6)]).difference(bld);c=(481.,-24.)
        _inpits(g,2.)
        put('paving',g.intersection(_bands(c,2.2,_rng(5,35,5.),.4,60,0)),'g_slab_axis',0,2.2,c,amin=.01);put('paving',g,'g_brick_red',0,2.2,c)
    def _gate():
        # island before the main gate [P] ref/bld_axis/Main_gate_of_Tsinghua_University.JPG: ring of pale slabs, brick with a grid of granite outside; bed, fence and path are in z_ground2.py
        c=_GPt(*GATE);put('paving',c.buffer(8.9,quad_segs=16),'g_slab_axis',0);put('paving',c.buffer(12.5,quad_segs=16),'g_brick_redband',0)
    def _gym():
        # 综合体育馆 forecourt [P] ref/bld_center/清華大學綜合體育館.jpg: slabs .92 x .46 in straight joints, dark squares of four; [S] grid 3.68 x 4.60 m, turned 2.2 deg, one centre at (678,2.9)
        r=2.2;a=_m.radians(r);C0=(678.,2.9);f=lambda u,v:(C0[0]+u*_m.cos(a)-v*_m.sin(a),C0[1]+u*_m.sin(a)+v*_m.cos(a));c=f(-.46,-.46)
        g=_GP([(629.,-4.6),(715.6,-1.4),(715.2,27.),(634.4,24.6),(634.4,27.),(628.4,27.)]);tr=[(x,y) for x in(653.5,659.,664.5,693.5,699.,704.5) for y in(3.8,8.2,12.6,17.,21.4)]
        for x,y in tr:_gpit(x,y,r,1.2)
        D=[_grot(_gbox(x-.46,y-.46,x+.46,y+.46),r) for i in range(-14,12) for j in range(-2,6) for x,y in(f(3.68*i,4.6*j),)]
        put('paving',_GU([q for q in D if g.buffer(-.1).contains(q) and all(_m.dist(t,q.centroid.coords[0])>1.4 for t in tr)]),'g_granite_dark',0,r,c,amin=.01);put('paving',g,'g_slab_gym',0,r,c)
        put('paving',_GP([(666.,-10.2),(695.4,-9.),(694.,-29.),(668.,-30.)]),'g_slab_gym',0,r,c)                              # cars stand south of the road as well [S]
    def _field():
        # 东大操场 [P] ref/ground/清華大學東區操場.jpg (autumn): green grass; the second photo (Playground_of_Tsinghua_University.jpg) is the west field and green as well
        f=lambda g:_gtr(_grot(g,2.4,origin=(0,0)),669.8,224.6);q=_gbox(-34.7,-55,34.7,55).buffer(-9,join_style='mitre').buffer(9,quad_segs=6)
        put('court',f(q.intersection(_GL([(0,-42.195),(0,42.195)]).buffer(39.4,quad_segs=16))),'g_lawn',.0,2.4)
        for s_ in(-1,1):put('court',f(_gtr(_GPt(0,0).buffer(8.5,quad_segs=8).intersection(_gbox(-9,-6,9,3)),s_*13,-60.5)),'g_lawn',0,2.4)
    def _xinqinghua():
        # 新清华学堂, square at street level [P] New_Tsinghua_Auditorium.JPG, ref/seats/xinqinghua_plaza.jpg: greenish grey setts, pale bands of two slabs. (The raised square with the pink bands is z_humanities.plaza.)
        g=_GP([(311.5,-229),(347,-229),(347,-283),(311.5,-283)]);c=(311.5,-250.)
        put('paving',g.intersection(_GU([LB([(311,y),(348,y+1.)],1.2) for y in(-234.4,-246.6,-258.8,-270.6)]+[LB([(323.4,-229),(323.9,-283)],1.2)])),'g_slab_axis',0,1.7,c);put('paving',g,'g_brick_grey',0,1.7,c)
    def _fountain():
        # path to the fountain [P] ref/ground/清華主樓前旱噴泉.jpg: dark kerbs, pale slabs, in the middle bars of red brick between bars of pale slab; [S] x and y
        for x,a,b,d in((698.6,-517.,-528.9,-1),(700.,-556.6,-543.7,1)):
            y0=b if d<0 else b;y=b;n=0;end=a
            while (y-end)*d>0 if d>0 else (end-y)>0:
                h=.58 if n%2 else .42;y1=y-h*d;lo,hi=sorted((y,max(min(y1,max(a,b)),min(a,b))));put('paving',_gbox(x-.88,lo,x+.88,hi),'g_slab_axis' if n%2 else 'g_brick_red',0,0,(x-.88,lo),amin=.02);y=y1;n+=1
            lo,hi=sorted((a,b));put('paving',_gbox(x-1.85,lo,x+1.85,hi),'g_slab_axis',0,0,(x-1.85,lo));put('paving',_gbox(x-2.1,lo,x+2.1,hi),'g_granite_dark',0,0,amin=.02)
    def _nopits():
        global put
        _put0=put;put=lambda kind,g,*a,**k:[] if kind in('pit','pitframe') and min(abs(g.area-w*w) for w in(.95,1.15,1.5,1.7))<.003 else _put0(kind,g,*a,**k)
    def _pits():
        """tree pits of 新民路 and 至善路: one round every trunk that stands in the pavement; the rows of the older code (every 6.5 m, trunks or not) are dropped"""
        NWD=7.6;L=_GU([LineString(w['pts']) for w in W if tag(w,'name') in('新民路','至善路') and tag(w,'highway') in('residential','unclassified') and len(w['pts'])>1]);n=0
        for t in _TRK:
            if t['k'] in _SMALL or 'z' in t:continue
            p=_GPt(t['x'],t['y']);d=L.distance(p)
            if not NWD/2+.55<d<NWD/2+2.15:continue
            q=L.interpolate(L.project(p));u=((p.x-q.x)/d,(p.y-q.y)/d)
            if any(_m.dist((p.x,p.y),z)<1.3 for z in _GPITS):continue
            _gpit(p.x,p.y,round(_m.degrees(_m.atan2(u[1],u[0])),1),.95);n+=1
        for t in _TRK:                                                                      # paving south of the great lawn: the same, 1.5 m pits
            if -5<t['x']<50 and -200.5<t['y']<-185 and t['k'] in('sophora','ash','plane','elm','ginkgo'):_gpit(t["x"],t["y"],4.3,1.5);n+=1
        PATCH.append(_nopits)      # last of all, so that the pits of other patches stay
        print('pits at trunks',n,flush=True)
    PATCH+=[_qinghua,_medical,_life,_jinchun,_hospital,_heshanheng,_gate,_gym,_field,_xinqinghua,_fountain,_pits]
