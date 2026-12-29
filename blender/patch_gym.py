"""综合体育馆: the ground round it. Executed by lay_ground.py (bld, PATCH), read by lay_trees.py, lay_props.py, make_place.py.
All coordinates in the frame of the building as in b_gym.py (origin (676.9,80.3), turned 2.5 deg, x east, y north) unless a name ends in _W (world).
Evidence: ref/gym/bd_s2_x701.jpg and bd_s3_x652.jpg (forecourt with ginkgos on squares of grass between slab paths, bronze group), aerial_south_1920.jpg, bd_w5_y78.jpg (west steps),
bd_n3_x721.jpg (lawn and ginkgos north-east), bd_n1/n2/n4 (floor of the arcade), north_2021.jpg, satellite [S]. OSM draws the outline 7 m too far east and leaves out arcade, stands and stairs."""
import math as _m
_YA=_m.radians(2.5)
def yw(x,y):return (round(676.9+x*_m.cos(_YA)-y*_m.sin(_YA),3),round(80.3+x*_m.sin(_YA)+y*_m.cos(_YA),3))
_Y2=lambda L:[yw(*p) for p in L]
_yb=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
# what stops a walker: base, stair blocks, seat banks, granite feet of the arches, piers; open stay the lower entrance, both passages to it and the arcade
_YS=[[(-48.9,-41.1),(48.9,-41.1),(48.9,37.6),(-48.9,37.6)]]
for _e in(-1,1):
    _YS+=[_yb(*sorted((_e*4.25,_e*49.6))[:1],-57.3,sorted((_e*4.25,_e*49.6))[1],-43.7),[(_e*19.5,43.),(_e*48.4,43.),(_e*49.6,51.4),(_e*33.,51.4)]]
    for _s in(-1,1):_YS.append(_yb(min(_e*50.6,_e*60.),min(_s*7.7,_s*10.5),max(_e*50.6,_e*60.),max(_s*7.7,_s*10.5)))
_YP=[_yb(x-.5,43.5,x+.5,44.7) for x in(-20.2,-11.7,-3.2,5.2,13.7,22.2)]+[[(19.0-3.3*i,48.0+1.7*_m.sin(_m.pi*(i/10*.8+.1))-(.35 if k else 0)) for k in(0,1) for i in(range(11) if not k else range(10,-1,-1))]]
SOLIDS_FOR=83799756
_yp0=lambda x,y:(600+x*_m.cos(_m.radians(1.5))-y*_m.sin(_m.radians(1.5)),115.4+x*_m.sin(_m.radians(1.5))+y*_m.cos(_m.radians(1.5)))
SOLIDS=[_Y2(q) for q in _YS+_YP]+[[_yp0(*p) for p in _yb(5.85,12.3,24.2,12.7)]]          # last: low wall under the pergola
# squares of grass, three by four on either side of the axis (world: the slabs are laid to the grid of patch_ground2.py)
_YG=2.2;_ya=_m.radians(_YG);_yg=lambda u,v:(678.+u*_m.cos(_ya)-v*_m.sin(_ya),2.9+u*_m.sin(_ya)+v*_m.cos(_ya))
YBEDS=[[_yg(*p) for p in _yb(u+4.9*i,v,u+4.9*i+3.9,v+4.0)] for u in(-24.6,12.4) for i in range(3) for v in(-.4,4.6,9.6,14.6)]
# (kind, x, y, height, ground) world. Trunks where their shadows start on [S]; round shrubs are the dark discs there
_YTW=[('ginkgo',656.,13.9,10.5,.05),('ginkgo',660.2,9.7,9.5,.05),('ginkgo',664.6,14.6,9.8,.05),('ginkgo',655.4,5.2,11.5,.05),('ginkgo',665.2,5.,10.5,.05),('ginkgo',692.7,15.8,10.8,.05),('ginkgo',697.6,19.4,9.6,.05),('ginkgo',702.2,16.4,10.,.05),('ginkgo',697.6,10.6,10.6,.05),('ginkgo',702.3,8.6,9.4,.05),('ginkgo',693.1,5.8,11.2,.05),
  *[('shrub_ball',x,y,1.5,.05) for x,y in((655.1,19.),(664.4,19.6),(659.9,14.9),(664.9,10.2),(655.4,9.9),(660.4,4.8),(692.3,20.6),(702.2,20.4),(697.8,14.7),(697.6,5.),(702.4,13.3),(692.6,10.8))]]
_YT=[('shrub_ball',-41.,-58.,1.5,.05),('shrub_ball',-38.6,-58.,1.5,.05),('shrub_ball',41.5,-58.,1.4,.05),
  ('ginkgo',53.6,32.8,9.5,.05),('ginkgo',53.3,24.8,8.5,.05),('peach',57.,29.,3.2,.05),('peach',56.6,25.6,3.,.05),('peach',57.4,22.4,3.1,.05),               # bd_n3
  ('goldenrain',-54.6,-15.6,7.5,.05),('goldenrain',-55.2,-27.,7.,.05),('goldenrain',-54.8,-37.5,7.4,.05),('juniper',-53.6,-49.,8.,.05),('goldenrain',-55.,20.,6.5,.05)]   # bd_w5, crowns on [S]
TREES_OUT=[[(629.,-3.),(714.8,-.6),(714.,26.),(629.,26.)],_Y2(_yb(-65.5,-11.,-48.9,11.)),_Y2(_yb(-50.,-58.,50.,52.)),_Y2(_yb(48.9,-11.,64.,11.)),_Y2(_yb(-52.5,-76.,-46.5,-57.8))]          # last: round the seven flagpoles
TREES_IN_H=[(k,round(x,2),round(y,2),h,z) for k,x,y,h,z in _YTW]+[(k,*yw(x,y),h,z) for k,x,y,h,z in _YT]
# cars stand between the two groups of trees and east of them [S] bd_s2; the bronze group stands on the west part of the forecourt, not south of the road
PROPS_OUT=[_Y2(_yb(-60.5,-57.6,59.,52.)),[(631.,-.4),(668.,.6),(667.,26.),(630.,26.)],[(689.8,1.4),(706.4,1.8),(706.,25.),(689.,25.)],[(637.5,-20.8),(642.2,-20.8),(642.2,-16.),(637.5,-16.)]]
PROPS_IN=[('mon_graduation',643.3,10.9,0.,2.,1.),('mon_plate',640.4,10.2,0.,2.,1.),('car_suv_black',670.6,9.3,0.,92.,1.),('car_suv_silver',670.4,14.6,0.,92.,1.),('sign_way_1',660.,-1.,0.,0.,1.)]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _yP,LineString as _yL
    from shapely.ops import unary_union as _yU
    _yp=lambda L:_yP(_Y2(L)).buffer(0)
    _yo=next(_yP(b['outer'][0]) for b in C['buildings'] if b['id']==83799756)
    bld=_yU([bld.difference(_yo.buffer(.4,join_style='mitre')),*[_yp(q) for q in _YS]])
    def _gymground():
        r=2.5;c=yw(0,0);R=lambda *q:_yp(_yb(*q));S='paving'
        # under the terrace: entrance, passages, arcade with dark squares; slabs before the arcade up to the track
        put(S,R(-4.25,-57.3,4.25,-41.1),'g_slab_gym',0,r,c)
        for e in(-1,1):a,b=sorted((e*4.25,e*49.6));put(S,R(a,-43.7,b,-41.1),'g_concrete_slab',0,r,c)
        put(S,_yU([R(x-.4,y-.4,x+.4,y+.4) for i in range(-13,14) for x,y in((i*3.6,38.9),(i*3.6+1.8,41.6))]),'g_granite_dark',0,r,c,amin=.01);put(S,R(-50.4,37.6,50.4,43.),'g_slab_cool',0,r,c);put(S,R(-34.,43.,34.,49.8),'g_slab_cool',0,r,c)
        put('court',R(-49.8,43.,50.4,55.5),'g_track_slate',0,r,c)
        for e in(-1,1):
            f=lambda a,y0,b,y1:R(min(e*a,e*b),y0,max(e*a,e*b),y1)
            # entrance between the feet of the arches: asphalt from the road to the steps
            put('asphalt',f(57.,-7.7,66.2 if e>0 else 62.,7.7),'g_asphalt_old',-.012,r,c);put('floor',f(48.,-7.7,57.4,7.7),'g_concrete_smooth',-.012,r,c)
            # narrow slab walk along the foot of the wall, lawn behind it
            for y0,y1 in((-57.3,-10.6),(10.6,37.6)):put('walk',f(48.9,y0,50.4,y1),'g_concrete_slab',0,r,c)
        # strip with two round shrubs in front of either ramp
        for a,b in((-48.6,-35.4),(35.4,48.6)):put('lawn2',R(a,-58.7,b,-56.6),'g_lawn',.05,r)
        # grass with the row of flagpoles along the west edge of the forecourt, cut by two slab paths (bd_s0_x644.jpg)
        for y0,y1 in((-64.0,-57.9),(-71.2,-64.9),(-79.2,-72.1)):put('lawn2',R(-51.9,y0,-46.9,y1),'g_lawn',.05,r)
        for q in YBEDS:put('lawn2',_yP(q),'g_lawn',.05,_YG)
        put(S,_yU([_yP([_yg(*p) for p in _yb(u-.6,-.9,u+15.9,20.4)]) for u in(-24.6,12.4)]),'g_slab_gym',0,_YG,(678.,2.9))      # paths between them (no tree pits)
        # road west of the building: it runs clear of the arches, 6 m further west than the OSM line [S] bd_w*
        put('asphalt',_yL([(624.,-4.),(620.6,18.),(615.6,33.),(612.7,52.),(611.6,80.),(611.,100.),(612.6,110.)]).buffer(2.75,cap_style='flat',quad_segs=6),'g_asphalt',-.012,r)
        put('cover',_yP([(628.8,-2.8),(626.9,-2.8),(623.4,18.6),(618.4,33.5),(615.4,52.),(614.6,79.),(614.2,97.),(615.,107.),*[yw(x,y) for x,y in((-50.4,36.),(-50.4,-57.),)]]).buffer(0),'g_lawn_dark',.05,r)
        put('cover',_yp([(50.4,-54.),(60.6,-54.),(61.4,-8.),(61.4,8.),(60.4,22.8),(57.4,22.8),(57.4,37.6),(50.4,37.6)]),'g_lawn',.05,r)
    PATCH.insert(0,_gymground)
