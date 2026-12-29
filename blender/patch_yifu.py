"""逸夫馆: the court between it, the old library's west wing and the north wing. Executed by lay_ground.py (HOLES, PATCH), lay_props.py (PROPS_*), lay_trees.py (TREES_*) and make_place.py (SOLIDS*);
b_yifu.py builds the raised court itself (terraces, steps, pool, planters, beds) and reads levels and outlines from here.
Coordinates in the frame of building 20779764 (origin (-63.3,137.9), turned 4.076 deg, x along the axis to the east, y north) unless a name ends in _W (world). Evidence and measures: research/b_yifu.md."""
import math as _m
_YFA=_m.radians(4.07618);_YFC=(-63.3,137.9)
def yfw(x,y):return (round(_YFC[0]+x*_m.cos(_YFA)-y*_m.sin(_YFA),3),round(_YFC[1]+x*_m.sin(_YFA)+y*_m.cos(_YFA),3))
YM,YT,YA=.65,1.20,7.3                                       # middle court, terrace before the door, y of the axis; the lower walk is 0
YPOOL=((44.2,52.0,61.7),(4.30,1.87))                        # basin x0..x1, arm to x2; half widths (outer faces)
YOCT_N=[(29.,14.65),(32.3,14.65),(33.7,15.9),(33.7,18.3),(32.4,19.5),(29.6,19.5),(28.6,18.4),(28.6,15.2)]
YOCT_S=[(33.7,-2.5),(33.7,-1.2),(32.4,-.1),(29.2,-.1),(28.2,-1.1),(28.2,-2.6),(29.2,-3.6),(32.4,-3.6)]
def yfwl(x):return 22.28-(x-22.67)*1.35/57.33                 # south wall of the north wing
YPASS=(67.9,74.6)                                           # open passage under the north wing
_yfp=lambda L:[yfw(*p) for p in L]
_YFCOURT=[(19.7,-8.1),(33.1,-8.1),(33.1,-21.5),(41.4,-21.5),(41.4,-24.7),(52.9,-24.7),(52.9,-21.5),(57.6,-21.5),(57.6,-6.4),(79.6,-6.4),(79.9,19.3),(74.8,20.9),(19.7,22.2)]
YSTONE=(57.3,-54.4,11.4)                                     # name stone by the road: centre of its front, turn
_YFSTONE=[(53.4,-58.1),(61.8,-56.4),(60.6,-51.),(52.4,-52.8)]
_YFGARD=[(-23.,-33.),(6.5,-33.),(6.5,-17.),(-23.,-17.)]       # paved garden court south of the house [arch_courtyard]
TREES_OUT=[_yfp(_YFCOURT),_yfp(_YFSTONE),_yfp(_YFGARD)]
_YFT=[*[('rose#%d'%(i%2),57.3+u*.980-v*.198,-54.4+u*.198+v*.980,.5,.05) for i,(u,v) in enumerate([(-3.2+.62*j,-1.35-.12*(j%2)) for j in range(11)]+[(-2.8+.7*j,-.75) for j in range(5)])],   # flowers before the stone
  ('cedar#0',38.2,-5.9,13.,YM),('cedar#1',35.3,-7.0,9.5,YM),('cedar#0',56.6,-4.0,12.,YM),('cedar#2',63.3,17.9,5.3,.12),                                             # deodars [A] [B] [U], blue spruce by the lower steps [A]
  *[('cypress_cone#%d'%(i%2),68.6,y,h,.05) for i,(y,h) in enumerate(((2.4,5.2),(5.4,5.5),(8.3,5.6),(11.2,5.4)))],                                                                              # clipped cypress cones [A] [N]
  *[('juniper#%d'%(i%2),x,y,h,YM) for i,(x,y,h) in enumerate(((38.6,19.6,5.),(40.6,19.0,6.6),(42.6,19.8,7.2),(44.8,19.0,7.6),(47.,19.6,7.),(49.2,19.,7.8),(51.6,19.5,7.2),(54.,19.1,6.6),(56.4,19.4,7.)))],     # row along the north wing [A] [U]
  ('juniper_spread#0',24.25,1.5,4.2,YT),('juniper_spread#1',24.25,13.7,3.9,YT),('juniper_ball#0',35.9,-1.65,5.5,YM),('magnolia#0',35.9,18.9,5.0,YM),                                            # spreading junipers before the piers [A] [D]
  *[('juniper_low#%d'%(i%2),x,y,h,YM+.06) for i,(x,y,h) in enumerate(((35.6,15.5,1.05),(37.4,14.2,1.0),(39.4,14.1,.9),(37.2,16.2,1.1),(39.5,15.9,1.0),(34.9,20.4,.9)))],
  *[('juniper_low#%d'%(i%2),x,y,.95-.1*(i%3),.06) for i,(x,y) in enumerate(((62.6,19.6),(63.6,15.9),(64.0,19.7),(63.7,16.9),(69.6,1.4),(70.4,3.6),(70.,6.4),(70.6,9.),(69.8,12.4),(72.4,2.2),(72.8,5.4),(72.4,9.8),(72.6,12.6)))],
  *[('shrub_ball#%d'%(i%2),x,17.5,1.05,YM) for i,x in enumerate((46.2,49.6,53.0,56.2))],('shrub_ball#0',34.7,-17.7,2.3,YM),('lilac#1',34.7,-10.9,2.5,YM),('lilac#0',34.8,-12.2,2.3,YM),*[('shrub_ball#%d'%(i%2),x,y,h,.6) for i,(x,y,h) in enumerate(((-12.6,-25.2,1.2),(-1.6,-31.,1.),(.9,-31.,1.1),(-12.4,-31.,1.),(-9.,-31.,1.1),(-5.2,-31.,1.),(-15.5,-19.4,1.1),(-12.,-19.4,1.),(-9.4,-19.4,1.1)))],('crabapple#0',-.6,-19.4,4.2,.6),
  ('magnolia#1',60.2,-3.6,4.2,YM),*[('hedge_box#0',56.6,y,.8,YM) for y in(-19.6,-15.4,-11.2,-8.2)]]
TREES_IN_H=[(k,*yfw(x,y),h,z) for k,x,y,h,z in _YFT]
TREES_R={yfw(24.25,1.5):94.,yfw(24.25,13.7):94.}                                    # the two leaning junipers stand along the front; every other plant is turned by chance
TREE_DIM=dict(juniper_spread=[(6.6,4.4),(5.8,4.1)],cypress_cone=[(3.5,5.65),(3.3,5.4)],juniper_ball=[(2.5,5.85)],juniper_low=[(3.4,1.45),(3.4,1.35)])        # crown width, height at s=1 of a_trees_yifu.py
PROPS_OUT=[_yfp(_YFCOURT),_yfp(_YFSTONE),_yfp(_YFGARD)]
_YFPR=[*[('seat_granite_slab',x,16.45,YM,0,1.) for x in(47.9,51.3,54.6)],
  *[('seat_granite_slab',x,-14.6+d,YM,90,1.) for x,d in((54.7,-2.6),(54.7,2.6))],*[('bike_'+k,35.2+.62*i,-9.5,YM,90+7*((i*5)%4)-10,1.) for i,k in enumerate(('city_navy','mtb_black','commuter_black','city_blue'))],('bin_twin',41.4,17.4,YM,180,1.)]
_YFPE=[('person_walk_03',37.2,1.4,YM,95),('person_walk_08',41.8,-1.2,YM,250),('person_walk_05',58.6,11.4,YM,80),('person_walk_11',25.6,8.6,YT,265),('person_walk_06',65.2,3.1,.05,5),('person_walk_01',45.4,-16.8,YM,175),('person_walk_12',71.0,24.5,.05,0)]
PROPS_IN=[(a,*yfw(x,y),z,r+4.1,s) for a,x,y,z,r,s in _YFPR]+[(a,*yfw(x,y),z,r+4.1,1.) for a,x,y,z,r in _YFPE]
# the old library's outline closes the passage under the north wing: two parts instead of one
SOLIDS_FOR=20779765
_YFW=[(74.1,53.1),(89.3,53.8),(88.2,76.0),(112.9,76.9),(109.8,126.5),(83.2,125.8),(66.0,141.3),(33.7,138.7),(31.8,165.6),(30.8,179.7)]
_YFW2=[(16.6,137.2),(-5.4,135.4),(-4.3,120.0),(17.5,121.4),(17.7,117.7),(35.5,118.7),(35.2,122.8),(55.0,124.0),(60.6,118.7),(70.7,109.2),(71.5,92.0),(67.6,91.7),(68.6,74.7),(72.4,74.8)]
SOLIDS=[_YFW+[yfw(YPASS[1],33.9),yfw(YPASS[1],yfwl(YPASS[1])),yfw(80.,yfwl(80.))]+_YFW2,_yfp([(22.9,yfwl(22.9)),(YPASS[0],yfwl(YPASS[0])),(YPASS[0],33.9),(22.9,33.9)])]
_yfbox=lambda a,b,c,d:_yfp([(a,c),(b,c),(b,d),(a,d)])
(_yx0,_yx1,_yx2),(_yhb,_yha)=YPOOL
_ys=_m.radians(YSTONE[2]);SOLIDS_ADD=[_yfp([(YSTONE[0]+u*_m.cos(_ys)-v*_m.sin(_ys),YSTONE[1]+u*_m.sin(_ys)+v*_m.cos(_ys)) for u,v in((-2.75,0),(1.3,0),(1.3,-1.1),(3.05,-1.1),(2.9,.85),(-2.75,.85))]),_yfp([(_yx0,YA-_yhb),(_yx1,YA-_yhb),(_yx1,YA-_yha),(_yx2,YA-_yha),(_yx2,YA+_yha),(_yx1,YA+_yha),(_yx1,YA+_yhb),(_yx0,YA+_yhb)]),_yfp(YOCT_N),_yfp(YOCT_S),_yfbox(33.3,33.7,-8.2,-2.5),_yfbox(33.3,33.7,18.3,22.),_yfbox(19.6,22.25,-.77,3.27),_yfbox(19.6,22.25,11.38,15.43),_yfbox(75.9,79.9,YA-2.25,YA+2.25)]
SOLIDS_ADD+=[_yfbox(x-.55,x+.55,y-.55,y+.55) for x,y in((40.4,-9.5),(41.35,-24.35),(52.95,-24.35))]+[_yfbox(*q) for q in((-13.6,-11.6,-26.3,-24.1),(-3.,2.4,-31.8,-30.2),(-14.,-3.,-31.8,-30.2),(-17.,-8.,-20.2,-18.6),(-4.,3.,-20.2,-18.6),(-6.26,-5.74,-26.17,-25.91),(-6.26,-5.74,-24.49,-24.23),(-17.17,-16.91,-24.86,-24.34),(-15.49,-15.23,-24.86,-24.34))]      # lamp blocks; planters and arch legs of the garden court
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _YP
    _yfg=lambda L:_YP(_yfp(L)).buffer(0)
    _yfpass=_yfg([(YPASS[0],yfwl(YPASS[0])-.4),(YPASS[1],yfwl(YPASS[1])-.4),(YPASS[1],34.4),(YPASS[0],34.4)]);bld=bld.difference(_yfpass)
    def _yifu():
        r=4.08
        # hidden under the raised court
        put('floor',_yfg([(19.,-8.2),(33.,-8.2),(33.,-21.38),(41.62,-21.38),(41.62,-24.2),(52.68,-24.2),(52.68,-21.38),(57.6,-21.38),(57.6,-6.3),(61.7,-6.3),(61.7,22.),(19.,22.3)]),'g_concrete_smooth',-.012)
        put('lawn2',_yfg(_YFSTONE),'g_lawn',.05,r)
        put('cover',_yfg([(67.6,.6),(76.6,.6),(76.6,14.),(67.6,14.)]),'g_lawn',.05,r)                      # bed with the cypresses
        put('walk',_yfg([(YPASS[0]-.2,20.),(YPASS[1]+.2,20.),(YPASS[1]+.2,38.),(YPASS[0]-.2,38.)]),'g_slab_rose',0.,r)
        put('walk',_yfg([(61.,-6.6),(80.2,-6.6),(80.2,21.6),(61.,21.6)]),'g_slab_rose',0.,r)
        put('walk',_yfg([(41.6,-27.5),(52.7,-27.5),(52.7,-23.),(41.6,-23.)]),'g_slab_rose',0.,r)
    PATCH.append(_yifu)
