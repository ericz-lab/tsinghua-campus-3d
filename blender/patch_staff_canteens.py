"""Forecourts of 澜园, 南园, 寓园, 荷园, 熙春园 (b_staff_canteens.py). Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS).
Every place is given in the frame of its door front: x along the wall to the right seen from outside, y negative outside; the origins are those of b_staff_canteens.py.
Evidence: ref/<name>/commons_full.jpg (cameras solved, ground points projected back, about .5 m), research/sat.jpg. (inferred) marks what no picture shows."""
import math as _m
_SC=dict(lan=(52.5,-576.9,-3.82,26.2,2.1,90),nan=(238.1,-870.6,4.02,13.6,9.97,90),yu=(-448.2,-597.3,4.76,-.1,14.4,180),he=(-283.,-75.5,3.46,15.8,-11.5,90),xi=(-257.2,-202.4,6.3,7.3,10.3,90))
def scw(k,x,y):
    cx,cy,A,ox,oy,r=_SC[k];r=_m.radians(r);u,v=ox+x*_m.cos(r)-y*_m.sin(r),oy+x*_m.sin(r)+y*_m.cos(r);A=_m.radians(A);return (round(cx+u*_m.cos(A)-v*_m.sin(A),3),round(cy+u*_m.sin(A)+v*_m.cos(A),3))
def scr(k):return _SC[k][2]
_sp=lambda k,L:[scw(k,*p) for p in L]
_sb=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
SC_LAN_S=_sb(-28.2,-24.75,1.2,14.6)                                      # paving in front of the south doors (canopy 3.4 m deep)
SC_LAN_E=_sb(-24.6,12.4,-6.4,0.)                                         # tree-lined pavement along the glass front
SC_NAN_B=[_sb(-11.6,-1.75,-1.35,0.),_sb(1.7,3.6,-1.2,0.),_sb(-22.3,-12.4,-1.2,0.),_sb(-29.6,-26.3,-1.2,0.)]   # beds beside the two portals and under the hall windows (Baidu street view 2013)
SC_YU=[(-22.,-8.45),(20.2,-8.45),(20.2,0.),(0.,0.),(0.,-1.05),(-10.05,-1.05),(-10.05,-3.6),(-22.,-3.6)]
SC_YUW=[(-21.7,-3.6),(-10.05,-3.6),(-10.05,2.9),(-14.7,2.9),(-14.7,20.9),(-21.7,20.9)]                                    # east wing of 寓园 (satellite, street view 2013)     # block paving up to the line of stone balls
SC_HE=[(-6.2,-7.),(5.8,-7.),(5.8,-.4),(-6.2,-.4)];SC_HEP=_sb(-2.6,2.6,-15.,-7.)
SC_XI=_sb(-14.,14.,-5.02,.2);SC_XIR=[(-22.,-15.8),(-14.,-5.02),(14.,-5.02),(22.,-15.8)]   # pavement 2.1 m wide, kerb, carriageway: the road of the photograph passes the steps
# ------------------------------------------------------------------ trees: (kind[#variant], x, y, height, ground z[, turn])
TREES_OUT=[_sp('lan',_sb(-24.6,14.,-8.4,0.)),_sp('nan',_sb(-31.,4.4,-6.2,0.)),_sp('lan',_sb(10.9,21.,6.2,46.)),_sp('yu',_sb(-22.6,-9.9,-4.6,3.6)),_sp('yu',_sb(-22.6,-14.,2.,21.8)),_sp('nan',_sb(-6.5,3.,23.8,30.4)),_sp('yu',_sb(-14.4,20.4,-9.4,.3)),_sp('he',_sb(-7.4,5.8,-9.,0.)),_sp('he',_sb(-3.6,3.6,-16.,-7.)),
  _sp('xi',[(-23.,-16.4),(-14.8,-5.),(-14.8,.0),(20.4,0.),(20.4,-5.),(14.8,-5.),(23.,-16.4)]),_sp('xi',_sb(5.4,20.4,-3.,3.6))]
_ST=[*[('lan','robinia#%d'%v,x,y,h,.05) for v,x,y,h in((1,1.26,-4.5,12.8),(0,8.6,-2.2,12.6),(0,-9.6,-4.4,13.4),(1,-18.4,-4.4,12.6))],*[('lan','hedge_box',-9.4+1.7*i,-.62,.55,.02) for i in range(7)],*[('lan','hedge_box',-23.6+1.7*i,.5,.55,.02) for i in range(7)],
  ('nan','shrub_ball#0',-2.35,-.72,1.3,.72),('nan','bamboo#1',1.8,-.4,2.7,.03),('nan','lilac#1',-3.7,-.8,1.6,.03),('nan','sophora#3',-5.9,-1.5,3.4,.03),('nan','sophora#3',-9.3,-1.3,3.,.03),*[('nan','shrub_ball#%d'%(i%2),-13.2-1.5*i,-.65,.8+.15*(i%3),.03) for i in range(6)],('nan','goldenrain#0',-20.9,-2.8,5.6,.03),('nan','goldenrain#1',-28.2,-2.6,5.4,.03),('nan','goldenrain#1',-9.4,-4.4,6.4,.05),
  ('lan','bamboo#1',-21.6,.45,2.3,.02),('lan','lilac#1',-13.2,.35,1.7,.02),('lan','bamboo#1',-10.4,.45,2.5,.02),('lan','lilac#0',-18.9,.35,1.5,.02),
  *[('he','juniper#%d'%(i%2),x,y,h,.05) for i,(x,y,h) in enumerate(((-2.95,-11.9,11.2),(2.95,-14.8,10.6),(7.2,-9.,9.8),(13.5,-8.6,10.4),(20.9,-8.4,10.)))],
  ('yu','juniper#1',9.94,-2.8,6.8,.30),
  ('he','shrub_ball#0',4.1,-.35,.75,.28),('he','shrub_ball#1',4.8,.25,.9,.28),('he','shrub_ball#0',5.0,1.1,.8,.28),
  *[('xi','juniper#%d'%v,x,1.75,h,.06) for v,x,h in((0,7.3,9.4),(0,10.7,9.9),(0,14.1,9.),(0,17.4,9.6))],('xi','shrub_ball#0',-3.42,-1.95,1.0,1.28),('xi','shrub_ball#0',3.42,-1.95,1.0,1.28),
  *[('xi','shrub_ball#%d'%(i%2),6.5+1.05*i,-1.5+.6*((i*5)%3-1),.42+.1*(i*3%4),.22) for i in range(13)],*[('xi','shrub_ball#%d'%(i%2),-6.6-1.05*i,-1.5+.6*((i*4)%3-1),.42+.1*(i*3%4),.22) for i in range(18)]]
TREES_IN_H=[(k,*scw(n,x,y),h,z,(scr(n)+_SC[n][5])%360) for n,k,x,y,h,z in _ST]
PROPS_OUT=[_sp('lan',_sb(-29.6,-24.75,1.2,14.6)),_sp('lan',_sb(-12.,12.4,-8.4,0.)),_sp('lan',_sb(-29.5,-22.,.0,46.)),_sp('nan',_sb(-31.,5.,-3.6,0.)),_sp('lan',_sb(10.9,18.6,6.2,46.)),_sp('yu',_sb(-22.6,24.,-8.9,1.)),_sp('yu',_sb(-22.6,-14.,-4.6,21.8)),_sp('he',_sb(-6.2,5.8,-7.,0.)),_sp('xi',_sb(-26.,20.4,-6.5,0.))]
PROPS_IN=[(a,*scw(n,x,y),0.,round(scr(n)+r,1),1.) for n,a,x,y,r in(('lan','bike_hello_blue',4.7,-3.3,20.),('lan','bike_qingju_green',8.7,-3.6,75.),('lan','bike_meituan_yellow',8.3,-1.7,150.),('nan','bike_roadster_black',-8.9,-1.9,95.),('xi','bollard_steel',5.45,-3.2,0.))]
# what stops a walker: the hall of 寓园 stands 4 m west of the OSM ring (satellite), its kitchen, back block and east wing are separate; 澜园 is 2 m longer to the south
SOLIDS_FOR=226625472
SOLIDS=[_sp('yu',q) for q in(_sb(0.,19.6,0.,38.4),_sb(.74,4.12,-3.7,0.),_sb(-10.05,0.,-1.05,33.7),_sb(-9.7,-.5,33.7,41.5),_sb(-21.7,-10.05,-3.6,2.9),_sb(-21.7,-14.7,2.9,20.9))]
SOLIDS_ADD=[_sp('lan',_sb(-24.6,-20.,1.1,46.)),_sp('lan',_sb(10.9,18.1,6.2,46.)),_sp('nan',_sb(-5.77,1.7,24.5,29.7))]     # 澜园 south and north (3.6 m beyond the ring, with its terrace), 南园 north-west block
if 'PATCH' in globals():
    from shapely.geometry import Polygon as _SP
    if 'bld' in globals():       # the OSM rings reach 3.9 m (南园) and 1.1 m (澜园, south part) in front of the walls: forecourt, not floor
        for _k,_q in(('yu',_sb(-14.6,-10.05,3.,43.)),('yu',_sb(-27.,-21.8,-6.,43.)),('yu',_sb(-27.,-10.05,21.,43.)),('nan',_sb(-32.,4.6,-6.,-.02)),('lan',_sb(-24.6,-11.4,-1.,1.08))):bld=bld.difference(_SP(_sp(_k,_q)))
    def _staff():
        p=lambda k,L:_SP(_sp(k,L)).buffer(0);b='g_brick_grey'
        put('floor',p('yu',_sb(-.2,19.8,-.2,38.6)),'g_concrete_smooth',-.012);put('floor',p('lan',_sb(-24.7,-20.,1.,46.2)),'g_concrete_smooth',-.012);put('floor',p('lan',_sb(10.9,18.2,6.1,46.1)),'g_concrete_smooth',-.012);put('floor',p('yu',SC_YUW),'g_concrete_smooth',-.012);put('floor',p('yu',_sb(-9.8,-.4,33.,41.6)),'g_concrete_smooth',-.012);put('floor',p('nan',_sb(-5.8,1.8,24.4,29.8)),'g_concrete_smooth',-.012)
        put('walk',p('yu',_sb(-14.7,-10.05,2.9,41.)).union(p('yu',_sb(-24.,-10.05,20.9,41.))).union(p('yu',_sb(-24.,-21.7,-3.6,20.9))),'g_concrete',0.,scr('yu'))
        put('walk',p('lan',SC_LAN_S),'g_granite_dark',0.,scr('lan'));put('cover',p('lan',_sb(-10.4,3.3,-1.05,0.)),'g_soil',.03,scr('lan'));put('cover',p('lan',_sb(-24.6,-11.4,.1,1.1)),'g_soil',.03,scr('lan'));put('walk',p('lan',SC_LAN_E),b,0.,scr('lan'))
        for q in SC_NAN_B:put('cover',p('nan',q),'g_soil',.03,scr('nan'))
        put('walk',p('nan',_sb(-30.6,3.7,-3.9,0.)),'g_brick_red',0.,scr('nan'))
        put('walk',p('yu',SC_YU),b,0.,scr('yu'))
        put('asphalt',p('yu',_sb(-22.,22.,-15.5,-8.45)),'g_asphalt',LEVEL['asphalt'],scr('yu'))
        put('walk',p('he',SC_HE).union(p('he',SC_HEP)),b,0.,scr('he'))
        put('walk',p('xi',SC_XI),b,0.,scr('xi'));put('asphalt',p('xi',SC_XIR),'g_asphalt',LEVEL['asphalt'],scr('xi'))
    PATCH.append(_staff)
