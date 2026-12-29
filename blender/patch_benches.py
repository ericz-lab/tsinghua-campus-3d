"""The 80 alumni gift benches of 2016 (2016A241..320): where they stand, and the ground they stand on.
  venv python blender/patch_benches.py          writes data/gift_benches.json [{no,kind,x,y,z,r}] (no=null: green rail and hedge pieces beside the bays); lay_props.py places that list
  blender/lay_ground.py executes this file and runs PATCH: planted strip, walk, one paved bay per bench, lawn behind.
RAW: marker centres of ref/seats/gift2016_map_*.jpg through a similarity fitted to building corners, canal and kerbs of campus.json (rms 1.1 m canal, 2.6 m 清华路 E, 2.7 m 西操/library).
Across the road the map is less exact than its own drawing, so the offset from the kerb is read in the map (clear of the white carriageway: E 4.9 +-.5 m, W 5.4 m; road axis to bench 8.9..10 m) and x is kept.
Section 清华路 E, S side, metres from the axis (清華路秋景.jpg 2018, 2021年清華路霧景與秋景.jpg, Avenue_in_Tsinghua.JPG, gift2015_type_east_road.jpg): kerb 4.8 | planted strip with the plane trees | 7.1 walk 9.4 | bay 1.4 deep in the lawn, bench facing the road.
Section W (gift2016_bench_backless.jpg, gift2015_type_west_road.jpg): kerb 4.8 | paved to 8.1, ginkgos in round pits | low hedge with green rail, bays cut into it | grass bank | canal 11.7..13."""
# TREES_OUT  trunks of data/trees.json that stand in a bay or closer than 1.5 m to a bench (old -> where to; also in flows/req_D.md):
#   poplar (-236.4,210.9), (-236.8,217.8) -> behind the benches: x -239.6 (whole row W of 熙春路, y 192..225, 3 m further west)
#   maple (-172,-213) -> (-174,-216.5);  goldenrain (-179,-212.2) -> (-181.5,-209);  goldenrain (57.9,64.4) -> (55,66.2)
#   willow (-161.2,-414) -> (-158.4,-413.2);  willow (-154.8,-410.9) -> (-151.6,-409.8);  cedar (-253.6,93.1) -> (-256.5,95.5);  juniper (-365.2,-427.9) -> (-361.8,-429.6)
#   南 row of planes, 清华路 E, x 178..484: 6.5..7.1 m from the axis, trunks touch the walk -> 6.2 m (1.4 m behind the kerb, 清華路秋景.jpg, 2021年清華路霧景與秋景.jpg)
def _bn():
    import json,math,os
    from shapely.geometry import Polygon,LineString,Point,box
    from shapely.ops import unary_union,substring
    R=os.getcwd() if '__file__' not in globals() else os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
    C=json.load(open(R+'/data/campus.json'));WY={w['id']:w for w in C['ways']}
    RAW={241:(63.7,68.4),242:(63.7,63.8),243:(56.5,63.5),244:(56.5,68.7),245:(55.9,74.5),246:(-115.5,85.3),247:(-116.4,101.2),248:(-117.9,118.6),249:(-119.4,141.7),250:(-120.9,166.6),251:(-122.1,183.7),252:(-238.2,217.4),253:(-238.1,212.0),254:(-237.4,208.8),255:(-236.9,201.1),256:(-236.4,195.9),257:(-284.0,165.1),258:(-275.2,159.0),259:(-267.0,163.0),260:(-254.6,171.7),261:(-282.8,178.2),262:(-278.2,178.4),263:(-252.9,106.8),264:(-252.9,103.1),265:(-249.9,93.1),266:(-248.6,88.7),267:(-244.3,89.0),268:(-240.0,89.2),269:(-180.5,-225.5),270:(-174.0,-225.7),271:(-171.3,-213.7),272:(-171.6,-221.4),273:(-178.0,-233.0),274:(-174.7,-207.7),275:(-178.1,-211.7),276:(-317.9,-114.8),277:(-326.4,-114.8),278:(469.6,-308.9),279:(465.7,-308.9),280:(455.1,-309.4),281:(436.6,-310.9),282:(433.6,-310.5),283:(417.3,-311.0),284:(413.8,-310.7),285:(403.6,-311.7),286:(386.0,-313.0),287:(382.7,-312.1),288:(369.8,-313.1),289:(351.4,-314.0),290:(348.1,-313.6),291:(284.3,-316.4),292:(279.9,-316.5),293:(262.4,-316.1),294:(244.1,-315.9),295:(240.8,-315.6),296:(228.8,-315.8),297:(209.0,-315.3),298:(188.4,-314.9),299:(-70.9,-357.9),300:(-132.4,-398.5),301:(-155.1,-411.3),302:(-161.6,-414.5),303:(-232.6,-418.1),304:(-246.7,-418.9),305:(-257.7,-419.6),306:(-279.9,-420.6),307:(-308.6,-422.2),308:(-324.9,-423.0),309:(-344.3,-424.0),310:(-365.1,-425.2),311:(-385.6,-426.1),312:(-407.3,-427.4),313:(-427.6,-428.2),314:(-449.6,-429.1),315:(-481.6,-431.9),316:(-495.6,-432.6),317:(-516.0,-433.5),318:(-531.3,-434.1),319:(-234.0,-393.1),320:(-221.6,-390.3)}
    line=lambda *i:LineString([p for k in i for p in k])
    E=LineString(WY[1064533144]['pts'][::-1]);Wl=LineString(WY[22799951]['pts'][::-1])     # both run west -> east
    XE=LineString(WY[33432010]['pts']);XE=XE if XE.coords[0][1]<XE.coords[-1][1] else XE.reverse()
    XI=LineString(WY[1047727739]['pts']);XI=XI if XI.coords[0][1]<XI.coords[-1][1] else XI.reverse()
    LB_=LineString(WY[83688125]['pts']);LB_=LB_ if LB_.coords[0][1]<LB_.coords[-1][1] else LB_.reverse()
    GP=LineString(WY[1063157593]['pts']);NP=LineString(WY[226667036]['pts']);NP=NP if NP.coords[0][0]<NP.coords[-1][0] else NP.reverse()
    def fr(l,s):
        a,b=l.interpolate(max(s-.6,0)),l.interpolate(min(s+.6,l.length));h=math.dist((a.x,a.y),(b.x,b.y));p=l.interpolate(s);return p.x,p.y,(b.x-a.x)/h,(b.y-a.y)/h
    def at(l,s,o):x,y,u,v=fr(l,s);return x+v*o,y-u*o                                     # o metres to the right of the line
    face=lambda fx,fy:round(math.degrees(math.atan2(fx,-fy))%360,1)                       # the asset looks to -y at r=0
    def strip(l,s0,s1,a,b):
        k=substring(l,max(s0,0),min(s1,l.length));g=k.buffer(-b,cap_style='flat',join_style='mitre',single_sided=True);return g.difference(k.buffer(-a,cap_style='flat',join_style='mitre',single_sided=True)) if a else g
    B=[];BAY=[]
    def bench(no,kind,l,s,edge,side=1,hw=None,dep=1.4,o=.74,toward=1):
        """edge: distance of the walk's outer edge from the line; side 1 = right of the line; the bench looks back to the line"""
        x,y,u,v=fr(l,s);nx,ny=v*side,-u*side;hw=hw or (1.25 if kind=='seat_gift_a' else 1.45);q=lambda a,b:(x+u*a+nx*b,y+v*a+ny*b)
        bx,by=q(0,edge+o);B.append(dict(no=no,kind=kind,x=round(bx,2),y=round(by,2),z=0.,r=face(-nx*toward,-ny*toward)));BAY.append((no,Polygon([q(-hw,edge-.02),q(hw,edge-.02),q(hw,edge+dep),q(-hw,edge+dep)]),(q,hw,edge,dep)))
    sx=lambda l,no:l.project(Point(RAW[no]))
    def sX(l,x):return l.project(l.intersection(LineString([(x,-900),(x,900)])))
    for no in range(278,299):bench(no,'seat_gift_a',E,sX(E,RAW[no][0]),9.4)
    for no in range(303,319):bench(no,'seat_gift_b',Wl,sX(Wl,RAW[no][0]),8.1)
    for no in(299,300):bench(no,'seat_gift_b',Wl,sx(Wl,no),7.0)
    for no in(301,302):bench(no,'seat_gift_b',Wl,sx(Wl,no),10.3)
    TR=[(t['k'],t['x'],t['y']) for t in json.load(open(R+'/data/trees.json')) if t['k'] in _BIG]
    clear=lambda x,y:min((math.dist((x,y),(a,b)) for _,a,b in TR),default=99)
    for no in range(246,252):                                                             # under the junipers between road and track; the exact spot between two trunks
        s0=sx(XE,no);s=max((s0+d*.25 for d in range(-12,13)),key=lambda s:min(clear(*at(XE,s,-3.2)),2.6)-.02*abs(s-s0));bench(no,'seat_granite_ends',XE,s,2.4,-1,dep=2.3,o=.8)
    for no in range(252,257):bench(no,'seat_gift_a',XI,sx(XI,no),4.6,-1)
    for no in(241,242):bench(no,'seat_gift_b',LB_,sx(LB_,no),2.3)
    for no in(243,244,245):bench(no,'seat_gift_b',LB_,sx(LB_,no),2.3,-1)
    for no in(261,262):bench(no,'seat_gift_a',NP,sx(NP,no),1.6)
    def free(no,kind,x,y,fx,fy,hw=None,dep=1.4):                                          # a bay of its own; f = the way it looks
        l=LineString([(x+fx-fy*9,y+fy+fx*9),(x+fx+fy*9,y+fy-fx*9)]);sd=1;u,v=fr(l,9)[2:];sd=1 if (-fx)*v-(-fy)*u>0 else -1;bench(no,kind,l,l.project(Point(x+fx,y+fy)),1-.74,sd,hw,dep)
    ds={}
    for no in range(269,276):                                                             # lawn of 工字厅: loose group round the slanting path, the overview map gives +-3 m; the near ones stand at the path, the others on a pad of their own and look to it
        p=Point(RAW[no]);s=GP.project(p);x,y,u,v=fr(GP,s);sd=1 if (p.x-x)*v-(p.y-y)*u>0 else -1;d=GP.distance(p)
        if d>5:free(no,'seat_gift_a',p.x,p.y,(x-p.x)/d,(y-p.y)/d);continue
        while any(abs(s-q)<3.4 for q in ds.get(sd,())):s+=.5
        ds.setdefault(sd,[]).append(s);bench(no,'seat_gift_a',GP,s,1.1,sd)
    a=.0436;c_,s_=math.cos(a),math.sin(a)
    for no,k,x,y,f in((257,'seat_gift_b',-284,166.2,(-s_,c_)),(258,'seat_gift_b',-275.2,169.9,(-s_,c_)),(259,'seat_gift_b',-267,173.4,(-c_,-s_)),(260,'seat_gift_b',-257.7,173.4,(-c_,-s_)),(263,'seat_gift_a',-253.4,106.8,(c_,s_)),(264,'seat_gift_a',-253.2,103.2,(c_,s_)),(265,'seat_gift_a',-252.3,93.1,(c_,s_)),
      (266,'seat_gift_b',-248.6,88.9,(s_,-c_)),(267,'seat_gift_b',-244.5,89.1,(s_,-c_)),(268,'seat_gift_b',-240.3,89.3,(s_,-c_)),(276,'seat_gift_b',-323.2,-116.7,(-.05,-1)),(277,'seat_gift_b',-326.6,-116.5,(-.05,-1)),(319,'seat_gift_a',-233.8,-396.5,(s_,-c_)),(320,'seat_gift_a',-222.6,-396.,(s_,-c_))):free(no,k,x,y,*f)
    # ---- green steel rail (both photos of 2016): bay sides, and along lawn or hedge. East of 学堂路 the photo of 2018 shows a bench without rail: there only the pale kerb
    RL=[];HB=[];zg=.05;BU=unary_union([g for _,g,_ in BAY])
    CUTL=unary_union([LineString(w['pts']).buffer({'residential':4.6,'service':2.9,'cycleway':1.8}.get(w['tags'].get('highway'),1.3),cap_style='flat') for w in C['ways'] if w['tags'].get('highway') and w['tags'].get('footway')!='sidewalk' and w['tags'].get('name')!='清华路' and len(w['pts'])>1])
    def rail(p,q,z=zg):
        d=math.dist(p,q);n=max(1,round(d/1.25));r=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        for i in range(n):RL.append(dict(no=None,kind='seat_gift_rail',x=round(p[0]+(q[0]-p[0])*i/n,2),y=round(p[1]+(q[1]-p[1])*i/n,2),z=z,r=round(r%360,1)))
    for no,g,(q,hw,e,d) in BAY:
        if no in range(291,299) or no in range(299,319):
            for sg in(-1,1):rail(q(sg*(hw+.14),e+.16),q(sg*(hw+.14),e+.16+1.25))
    def along(l,x0,x1,e,hedge):
        o=l.parallel_offset(e,'right') if 0 else None;s=sX(l,x0);s1=sX(l,x1);n=0
        while s<s1:
            p,q=at(l,s,e+.16),at(l,s+1.25,e+.16);k=LineString([p,q])
            if not k.buffer(.05).intersects(BU.buffer(.1)) and not k.intersects(CUTL):RL.append(dict(no=None,kind='seat_gift_rail',x=round(p[0],2),y=round(p[1],2),z=zg,r=round(math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))%360,1)))
            s+=1.25
        if hedge:
            s=sX(l,x0)+.8
            while s<s1:
                x,y,u,v=fr(l,s);h=(x+v*(e+.68),y-u*(e+.68));k=LineString([(h[0]-u*.78,h[1]-v*.78),(h[0]+u*.78,h[1]+v*.78)]).buffer(.3,cap_style='flat')
                if not k.intersects(BU.buffer(.1)) and not k.intersects(CUTL):HB.append(dict(no=None,kind='hedge_box_%d'%(n%2),x=round(h[0],2),y=round(h[1],2),z=zg-.02,r=round(math.degrees(math.atan2(v,u))%360,1),s=.78));n+=1
                s+=1.55
    along(E,183,294,9.4,0);along(Wl,-548,-223,8.1,1)
    out=sorted(B,key=lambda b:b['no'])+RL+HB
    # ---- trunks in the way
    J=[]
    for k,x,y in TR:
        d=min((math.dist((x,y),(b['x'],b['y'])),b['no']) for b in B)
        if d[0]<1.5 or BU.distance(Point(x,y))<.25:J.append((k,x,y,d[1],round(d[0],2)))
    ctx=dict(R=R,C=C,E=E,Wl=Wl,XE=XE,XI=XI,LB_=LB_,NP=NP,GP=GP,BAY=BAY,BU=BU,strip=strip,at=at,fr=fr,sX=sX,TR=TR,CUTL=CUTL,RAW=RAW)
    return out,J,ctx
_BIG=set('ash sophora plane poplar poplar_ca juniper cedar ginkgo redpine willow willow_hk elm robinia paulownia goldenrain oak eucommia horsechestnut metasequoia arborvitae maple lacebark magnolia peach crabapple redbud lilac bamboo'.split())
def _bn_ground():
    """runs inside lay_ground.py (put, bld, W .. are its names); first put wins, so: pits, bays, walk, strip, lawn"""
    import json,math
    out,J,c=_bn();json.dump(out,open(c['R']+'/data/gift_benches.json','w'),separators=(',',':'));E,Wl,strip,sX,BU=c['E'],c['Wl'],c['strip'],c['sX'],c['BU'];TR=c['TR']
    rw={'residential':3.2,'unclassified':3.2,'service':2.4,'cycleway':1.6,'footway':1.1,'path':.75,'steps':1.2,'pedestrian':2.}
    nm={'学堂路':3.8,'近春路':3.3,'熙春路':3.2,'清华路':4.8,'日新路':3.5}
    roads=unary_union([LineString(w['pts']).buffer(nm.get(w['tags'].get('name'),rw.get(w['tags']['highway'],1.1)),cap_style='flat',join_style='round') for w in W if w['tags'].get('highway') and w['tags'].get('footway')!='sidewalk' and len(w['pts'])>1 and w['pts'][0]!=w['pts'][-1]])
    wat=unary_union([Polygon(w['pts']).buffer(0) for w in W if w['tags'].get('natural')=='water' and len(w['pts'])>3]);solid=bld.buffer(.9,join_style='mitre');no=unary_union([roads,wat.buffer(.02),solid])
    hard=[]                                                                               # (kind, geometry, material, angle)
    aE,aW=-1.5,3.3
    e0,e1=sX(E,178),sX(E,484);w0,w1=sX(Wl,-556),sX(Wl,-219);r0,r1=sX(Wl,-200),sX(Wl,-50)
    MG='g_brick_grey'
    # bays (each turned with its bench)
    for n_,g,(q,hw,e,d) in c['BAY']:
        a=q(-1,0);b=q(1,0);r=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));hard.append(('walk',g.difference(wat),MG,r))
    lk=[P(*[f(x_,y_) for x_,y_ in((-.7,6.9),(.7,6.9),(.7,10.4),(-.7,10.4))]) for n_,g,(f,hw,e,d) in c['BAY'] if n_ in(301,302)]
    for g in lk:hard.append(('walk',g,MG,30))
    hard.append(('walk',strip(E,e0,e1,7.1,9.4).difference(no),MG,0))
    hard.append(('walk',P(c['at'](E,sX(E,170),4.8),c['at'](E,e0+.02,4.8),c['at'](E,e0+.02,9.4),c['at'](E,sX(E,170),5.7)).difference(no),MG,0))
    hard.append(('walk',strip(Wl,w0,w1,4.8,8.1).difference(no),MG,3.3));hard.append(('walk',strip(Wl,r0,r1,4.8,7.0).difference(no),MG,30))
    # 西操: paved strip under the junipers, a band of red brick every 3 m (gift2015_type_xicao_east.jpg, left picture = the place before)
    XE=c['XE'];s0,s1=XE.project(Point(-114,78)),XE.project(Point(-121,192));g=XE.buffer(4.75,cap_style='flat',single_sided=True).difference(XE.buffer(2.4,cap_style='flat',single_sided=True)).intersection(substring(XE,s0,s1).buffer(6,cap_style='flat')).difference(solid);JUN=g;s=s0+1.5
    while s<s1:hard.append(('paving',substring(XE,s,s+.22).buffer(4.75,cap_style='flat').intersection(g),'g_brick_red',93));s+=3
    hard.append(('paving',g,MG,93))
    XI=c['XI'];s0,s1=XI.project(Point(-231,192)),XI.project(Point(-233,227));hard.append(('walk',XI.buffer(4.6,cap_style='flat',single_sided=True).intersection(substring(XI,s0,s1).buffer(6,cap_style='flat')).difference(roads),MG,94))
    l=c['LB_'];hard.append(('walk',l.buffer(2.3,cap_style='flat').intersection(box(40,54,80,79)),MG,92))
    hard.append(('paving',P((-252.75,109.4),(-251.2,88.2),(-235.3,89.2),(-236.3,104.4),(-246,103.9),(-246.2,109.6)).difference(no),MG,4))
    hard.append(('paving',P((-347,-111.9),(-318.2,-113.8),(-312,-113.5),(-308.6,-117),(-310,-123.6),(-318,-122.6),(-319.4,-119.2),(-322,-117.5),(-330,-117.2),(-347,-116.6)).difference(unary_union([wat.buffer(1.),c['CUTL'].intersection(box(-312,-130,-290,-90))])),MG,-4))
    hard.append(('paving',P((-240.5,-397.4),(-219,-396.3),(-218.9,-407.9),(-240.5,-409)).difference(no),MG,3))
    HU=unary_union([h[1] for h in hard]);n=0
    pave=unary_union([h[1] for h in hard if h[0]!='x']).difference(BU)
    for k,x,y in TR:                                                                      # round pits flush in the paving (gift2016_bench_backless.jpg)
        p=Point(x,y)
        if pave.contains(p) and k!='bamboo':r=.52 if k in('ginkgo','plane','sophora','poplar') else .42;put('pit',p.buffer(r,quad_segs=5),'g_soil',-.03,0);put('pitframe',p.buffer(r+.07,quad_segs=5),'g_granite_dark',0,0);n+=1
    for kd,g,m,r in hard:
        if not g.is_empty:o=g.centroid;put(kd,g,m,0.,r,(round(o.x,1),round(o.y,1)) if g.area<40 else (0,0),amin=.02)
    # planted strip with the plane trees: long grass today (2021), river cobbles before (Avenue_in_Tsinghua.JPG)
    put('plant',strip(E,e0,e1,4.8,7.1).difference(no),'g_lawn_dark',.05,0,amin=.2)
    # lawn behind
    put('lawn2',strip(E,e0,e1,9.4,26).difference(no),'g_lawn',.05,0)
    put('plant',strip(Wl,w0,w1,8.1,9.35).difference(no),'g_soil',.03,3.3,amin=.1);put('cover',strip(Wl,w0,w1,9.35,16).difference(no).intersection(Wl.buffer(16)).difference(_bn_south(wat,Wl)),'g_lawn_dark',.05,3.3)
    put('cover',strip(Wl,r0,r1,7.0,17).difference(no).difference(_bn_south(wat,Wl)),'g_lawn',.05,3.3)
    put('cover',c['LB_'].buffer(5.2,cap_style='flat').intersection(box(40,54,67,79)).difference(no.difference(c['LB_'].buffer(2.4))),'g_lawn',.05)
    put('cover',c['XI'].buffer(7.4,cap_style='flat',single_sided=True).intersection(box(-250,192,-225,227)).difference(no),'g_lawn_dark',.05)
    put('cover',P((-347,-105),(-318.6,-106),(-318.2,-113.8),(-347,-111.9)).difference(no),'g_lawn',.05)
    put('cover',P((-262,87.5),(-251.1,88.1),(-252.75,109.4),(-262,109.9)).difference(no),'g_lawn',.05)
    put('cover',P((-240.5,-389),(-219,-388),(-219,-396.3),(-240.5,-397.4)).difference(no),'g_lawn',.05)
    say('gift benches',len([o for o in out if o['no']]),'rails, hedges',len(out)-80,'pits',n,'trunks in the way',J)
def _bn_south(wat,l):
    """the far side of the canal: everything beyond the water, so that the bank strip stops at the wall"""
    r=[]
    for g in getattr(wat.intersection(l.buffer(30)),'geoms',[wat.intersection(l.buffer(30))]):
        if g.geom_type=='Polygon':
            for k in range(1,14):r.append(translate(g,k*.55*.25,-k*.9))
    return unary_union(r)
if 'PATCH' in globals():PATCH.append(_bn_ground)
elif __name__=='__main__':
    import json
    o,J,c=_bn();json.dump(o,open(c['R']+'/data/gift_benches.json','w'),separators=(',',':'));O={int(k):v for k,v in json.load(open(c['R']+'/ref/seats/benches_2016_world_xy.json')).items()};import math
    P=json.load(open(c['R']+'/data/props.json'));m=[]
    for b in o:
        if b['no']:d=math.dist(O[b['no']],(b['x'],b['y']));m.append((b['no'],d));print(b['no'],O[b['no']],(b['x'],b['y']),b['r'],round(d,1))
    for n,a,z in(('清华路 E',278,298),('canal',299,302),('清华路 W',303,318),('西操 E',246,251),('西体育馆',252,268),('library',241,245),('工字厅',269,275),('荷塘',276,277),('近春园 corner',319,320),('all',241,320)):q=[d for k,d in m if a<=k<=z];print(n,'mean shift',round(sum(q)/len(q),1),'max',round(max(q),1))
    print('rails',sum(b['kind']=='seat_gift_rail' for b in o),'hedges',sum('hedge' in b['kind'] for b in o));print('TREES',J)
