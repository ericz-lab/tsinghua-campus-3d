"""李兆基科技大楼: the ground round it and in its court. Executed by lay_ground.py (HOLES, PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS);
z_fit.py builds everything that is not flat ground (steps, terraces, sunken gardens, court, passages, ramps) and imports the outlines from here.
Coordinates: frame of the building, origin (426.3,-770.3), x along the walls to the east, turned 1.967 deg; names ending in _W are world.
Evidence (research/lsk.md): [P] site plan ref/lsk/plan_site.jpg; [W1] west_forecourt_summer, [W2] ref/bld_axis/清華大學機械工程學院院樓, [G] west_garden_path, [B] west_boulder, [O] west_front_pano, [SW] southwest_corner,
[NE] ref/bld_axis/清華大學李兆基科技大樓2, [E] east_front, [ED] east_door, [C] court_to_west, [CK] court_kiosk_chillers, [SP] south_passage, [IC] icenter_door; [S] satellite with the shade stretched.
Cameras of W1 W2 G NE E C were solved from corners and windows (0.8-3 px), ground points projected back: about .5 m near the walls, 1-2 m along the roads."""
import math as _m
_LA=_m.radians(1.967);_LC=(426.3,-770.3)
def lw(x,y):return (round(_LC[0]+x*_m.cos(_LA)-y*_m.sin(_LA),3),round(_LC[1]+x*_m.sin(_LA)+y*_m.cos(_LA),3))
def ll(x,y):x,y=x-_LC[0],y-_LC[1];return x*_m.cos(_LA)+y*_m.sin(_LA),-x*_m.sin(_LA)+y*_m.cos(_LA)
_bx=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
_L2=lambda L:[lw(*p) for p in L]
# outline of the building [P], agrees with [NE] to .3 m: the OSM ring is 4.5 m too short
L_FP=[(-43.3,51.4),(-43.3,33.5),(-26.1,33.5),(-26.1,-8.7),(-43.4,-8.7),(-43.4,-25.9),(-34.7,-25.9),(-34.7,-34.9),(107.9,-34.9),(107.9,51.4)]
L_FL,L_CZ=1.45,1.2                                          # ground floor above the street [W1 W2 NE]; court floor [C]
L_PASS=(26.3,47.1);L_COURT=(0.,73.2,-8.5,33.4)              # passages through both bars, court [P]
L_STEP=(5.9,19.5);L_PITS=[(-41.4,-26.1,-8.7,7.2),(-41.4,-26.1,18.2,33.5)]       # west steps; planted light courts of the basement on both sides of the entrance bridge (published; [P] shows them as green)
L_WEST=[(-59.3,-33.),(-43.3,-33.),(-43.3,-25.9),(-43.4,-8.7),(-26.1,-8.7),(-26.1,33.5),(-43.3,33.5),(-43.3,51.),(-59.3,51.)]    # raised garden and forecourt
L_RAMPS=[(-14.2,24.9,-46.2,-38.9),(72.2,107.2,-46.,-38.5)]  # garage ramps [P] [S], portals at the east ends (OSM 1150459872/3)
def l_z(y):
    """level of the lane through both passages: up from the streets to the court [C]"""
    return round(L_CZ*max(0.,min(1.,(63.-y)/21. if y>12 else (y+50.)/15.1)),3)
L_LANE=(L_PASS[0]+1.9,L_PASS[1]-1.9)
# court [P] [C]: skylight boxes 3.3 m wide in rows, timber decks between them, slabs beside the decks, lawn with the trees between the rows
L_BX=[3.8,12.2,20.7,29.,44.3,52.4,60.9,69.5];L_BY=[29.5,21.2,12.7,4.1,-4.4]
L_KIOSK=(6.5,16.5,6.4,16.4);L_CHILL=(16.6,21.6,7.,14.);L_EXIT=(61.2,65.5,7.4,17.4)
L_BOX=[(x,y) for x in L_BX for y in L_BY if not(x in(12.2,20.7) and y==12.7) and not(x==60.9 and y==12.7) and not(x==3.8 and y==21.2)]
L_VENT=[(110.4,115.,44.,50.8,4.2),(110.5,114.7,21.,26.6,3.8)]     # louvred vent shafts [NE] [E] [S]
L_LAMPS=[(126.7,1.5),(126.7,12.1),(126.8,22.6),(126.8,33.1),(118.6,54.8),(109.,56.2),(88.,56.2),(67.,56.2),(-46.2,-38.6),(-56.8,-14.)]        # square columns [E] [NE] [SW]; the spacing is that of [E]
_NK=63.6                                                    # south kerb of 日新路 [NE]
_ROAD_W=[(362.,-828.),(360.,-803.),(358.,-775.),(354.,-739.),(351.6,-712.)]                    # 学堂路, OSM centre line
_ex=lambda y:next(a[0]+(c[0]-a[0])*(y-a[1])/(c[1]-a[1]) for a,c in zip(_ROAD_W,_ROAD_W[1:]) if a[1]<=y<=c[1])
# ------------------------------------------------------------------ trees: (kind or kind#variant, x, y, height, ground z, evidence)
TREES_OUT=[_L2([(-64.,-52.),(-64.,-60.),(130.,-60.),(130.,-47.),(125.4,-47.),(125.4,51.),(128.,51.),(128.,80.),(-60.,80.),(-74.,62.)]),[(364.,-812.),(364.,-846.),(556.,-841.),(556.,-812.)],[(551.,-700.),(558.,-700.),(558.,-713.5),(551.,-713.5)],[(550.,-738.),(555.,-738.),(555.,-746.),(550.,-746.)],[(552.,-700.),(564.,-700.),(564.,-692.),(552.,-692.)],      # not there in [NE], [E] and [S]
  [(355.,-703.),(362.5,-703.),(371.5,-824.),(365.5,-824.)]]
_g=lambda x:.87 if x>-48.5 else round(max(.03,.87-(-48.5-x)*.078),2)                            # level of the west garden
_LT=[('shrub_ball',-44.0,18.75,1.4,1.55,'W1 W2'),('shrub_ball',-44.0,6.85,1.4,1.55,'W1 W2'),('shrub_ball',-49.9,4.3,1.35,_g(-49.9),'G'),('shrub_ball',-50.4,2.2,1.1,_g(-50.4),'G'),('shrub_ball',-44.9,-1.6,1.1,.87,'G'),
  ('shrub_ball',-48.,-12.9,1.,.87,'G'),('shrub_ball',-51.9,-9.7,1.,_g(-51.9),'G'),('shrub_ball',-50.2,21.6,1.2,_g(-50.2),'O'),('shrub_ball',-53.5,24.,1.1,_g(-53.5),'O'),('shrub_ball',-54.3,-5.6,1.2,_g(-54.3),'O'),('shrub_ball',-54.6,-8.6,1.1,_g(-54.6),'O'),
  ('poplar_ca#0',-44.7,.2,9.,.87,'G'),('crabapple#0',-51.,3.9,5.6,_g(-51.),'G B'),('poplar_ca#1',-53.6,1.2,6.5,_g(-53.6),'G'),('lilac',-54.9,4.4,3.2,_g(-54.9),'G B'),('juniper',-50.7,-2.2,5.,_g(-50.7),'G'),('juniper',-51.8,-3.8,5.4,_g(-51.8),'G'),
  ('lilac',-46.,-9.6,4.6,.87,'G'),('crabapple#0',-51.,-8.6,5.4,_g(-51.),'G'),('magnolia#0',-52.6,-14.8,6.,_g(-52.6),'G O'),('lilac',-49.6,-18.4,4.,_g(-49.6),'SW'),('juniper',-51.5,-21.5,6.2,_g(-51.5),'SW'),('poplar_ca#3',-46.4,-22.5,5.5,.87,'SW'),
  ('juniper',-47.5,-41.,6.,.05,'SW'),('crabapple#0',-41.,-39.5,6.2,.05,'SW'),('lilac',-37.8,-37.8,3.2,.05,'SW'),('magnolia#1',-33.,-42.,6.,.05,'SW S'),('lilac',-29.,-37.5,3.,.05,'SW'),
  ('redpine',-55.,27.4,7.6,_g(-55.),'O'),('redpine',-52.4,32.4,8.4,_g(-52.4),'O'),('redpine',-56.4,36.6,7.4,_g(-56.4),'O'),('poplar_ca#2',-46.6,28.,7.5,.87,'O W1'),('poplar_ca#0',-50.4,41.,6.2,_g(-50.4),'O'),('lilac',-46.3,24.4,4.2,.87,'O W1'),
  ('cedar',-57.,49.,10.5,.05,'O S'),('cedar',-51.,56.5,9.5,.05,'O S'),('crabapple#0',-47.,46.,6.,.87,'O'),
  # east bed [NE] [E] [ED]
  ('ash',112.6,20.,7.6,.05,'ED'),('goldenrain',113.4,31.,6.6,.05,'NE'),('goldenrain',112.8,37.6,7.,.05,'NE'),('goldenrain',115.6,41.6,6.2,.05,'NE'),('ash',112.9,54.4,7.4,.05,'NE'),('goldenrain',113.2,3.8,5.6,.05,'E'),('goldenrain',113.,-3.4,5.4,.05,'E'),
  ('lilac',110.2+3.4,34.4,2.6,.05,'NE'),('lilac',114.4,28.6,2.4,.05,'NE'),('lilac',111.6,41.8,2.6,.05,'NE'),('lilac',110.,54.2,2.4,.05,'NE'),
  # 日新路 verge [NE], further west in deep shade on the satellite: same row, inferred
  ('ash',103.5,60.6,12.,.05,'NE'),('ash',95.2,60.9,11.,.05,'NE'),('poplar_ca',89.5,60.9,24.,.05,'NE'),('ash',81.,61.4,11.6,.05,'NE'),('ash',71.,61.7,12.,.05,'NE'),('ash',61.6,61.7,11.4,.05,'row'),*[('lilac',107.-2.3*i,54.3,1.6+.2*(i*2%4),.05,'NE') for i in range(26)]]
_LT+=[('ash',16.6-8.2*i,61.7,11.+.5*(i%3),.05,'row') for i in range(8)]+[('lilac',-39.6,53.9,3.4,.05,'IC'),('lilac',-37.2,55.,2.6,.05,'IC'),('juniper',-41.4,57.,6.,.05,'IC'),('goldenrain',-22.,55.4,6.,.05,'IC'),('lilac',-17.,54.,2.6,.05,'row'),('goldenrain',-10.,55.5,6.4,.05,'row'),('goldenrain',4.,55.6,6.2,.05,'row')]
# court [P]: positions of the plan; young staked trees [C]
_LT+=[('ash',x,y,6.4+.4*((i*3)%4),L_CZ+.03,'P C') for i,(x,y) in enumerate([(8.9,25.6),(17.6,25.6),(25.8,25.6),(33.,25.6),(25.8,17.),(33.,17.),(33.,9.),(8.9,.4),(17.6,.4),(25.8,.4),(33.,.4),(40.7,25.6),(48.3,25.6),(56.,25.6),(64.3,25.6),(40.7,17.),(48.3,17.),(40.7,9.),(48.3,9.),(40.7,.4),(48.3,.4),(56.7,.4),(65.,.4)])]
_LT+=[('lilac',29.6,17.,2.3,L_CZ,'C'),('lilac',44.4,17.2,2.4,L_CZ,'C'),('lilac',44.6,25.6,2.2,L_CZ,'C'),('bamboo',23.6,8.4,4.4,L_CZ,'CK'),('bamboo',19.,16.6,4.2,L_CZ,'CK')]
_LTW=[('sophora',_ex(y)+5.1,y,9.2+.6*(i%3),.05,'O') for i,y in enumerate([-718.9-8.1*j for j in range(14)])]
# south road: two rows of planes, crowns read off [S], trunks 1.8 m north and 1.5 m west of them
_LTW+=[('plane',x-1.5,-816.6+.045*(x-404)*.6,14.+(i%3),.05,'S SP') for i,x in enumerate((404.,422.,433.5,475.,488.,502.,518.,530.))]+[('plane',x-1.5,-836.4+.03*(x-380),14.5+(i%3),.05,'S') for i,x in enumerate((380.,389.,398.5,411.,423.,437.,449.,460.5,471.5,483.,494.,505.5,517.,528.5,540.))]
_JH0=dict(ash=11.7,goldenrain=9.4,juniper=13.5,redpine=10.9,lilac=3.5,sophora=11.2,plane=18.6,cedar=14.1,shrub_ball=1.,poplar_ca=27.5,bamboo=5.2,hedge_box=.9,rose=1.2,crabapple=5.,magnolia=7.5)      # height of variant 0 at scale 1 (DIM in lay_trees.py)
# the long grass beside the garden path and the iris of the verge are drawn by z_fit.py (lay_trees.py keeps 'reed' for water)
_LT+=[('hedge_box',-59.9,y,.8,.05,'O, turn 92 deg') for y in [21.4+2.15*i for i in range(13)]+[3.8-2.15*i for i in range(16)]]+[('hedge_box',116.2,y,.8,.05,'ED, turn 92 deg') for y in [18.9+2.15*i for i in range(16)]+[7.-2.15*i for i in range(6)]]
TREES_IN_H=[(k,*lw(x,y),h,z) for k,x,y,h,z,_ in _LT]+[(k,round(x,2),round(y,2),h,z) for k,x,y,h,z,_ in _LTW]
# ------------------------------------------------------------------ what stops a walker instead of the OSM outline: passages, court and the space under the hall are open
SOLIDS_FOR=10327870
SOLIDS=[_L2(q) for q in ([(-43.4,-25.9),(-34.7,-25.9),(-34.7,-34.9),(26.3,-34.9),(26.3,-8.5),(0,-8.5),(0,33.4),(26.3,33.4),(26.3,51.4),(-43.3,51.4),(-43.3,33.5),(-26.1,33.5),(-26.1,-8.7),(-43.4,-8.7)],
  [(47.1,-34.9),(107.9,-34.9),(107.9,51.4),(47.1,51.4),(47.1,33.4),(73.2,33.4),(73.2,-8.5),(47.1,-8.5)],_bx(*L_KIOSK),_bx(*L_CHILL),_bx(*L_EXIT),*[_bx(*v[:4]) for v in L_VENT],*[_bx(a,c-4.,e,g) for a,c,e,g in L_RAMPS],*[_bx(*p) for p in L_PITS],
  _bx(110.4,116.2,-16.4,-8.8),_bx(135.6,140.8,-16.4,-8.8),*[_bx(x-.7,x+.7,y-.5,y+.5) for x in(112.,120.5,129.5,138.5) for y in(-25.,-34.)],*[_bx(x-1.7,x+1.7,y-1.7,y+1.7) for x,y in L_BOX],_bx(-56.3,-54.9,-2.6,2.2))]
# ------------------------------------------------------------------ props: (asset, x, y, z, turn, scale) in the frame; the special things (columns, bins, planters, stone) belong to z_fit.py
PROPS_OUT=[_L2(_bx(-62.,125.3,-52.,74.)),[(543.,-703.),(551.,-703.),(553.5,-815.),(545.,-815.)]]
import random as _r
_pr=_r.Random(17);_BK=('bike_city_blue','bike_city_navy','bike_city_red','bike_city_turquoise','bike_stepthru_white','bike_stepthru_purple','bike_commuter_black','bike_commuter_black','bike_commuter_grey','bike_commuter_grey','bike_roadster_black','bike_mtb_black','bike_mtb_black','bike_mtb_red','bike_meituan_yellow','bike_moped_black','bike_moped_white')
_LP=[]
def _row(x0,y0,x1,y1,rot,z=0.,pitch=.62,gap=.1):
    n=int(_m.hypot(x1-x0,y1-y0)/pitch)
    for i in range(n):
        if _pr.random()<gap:continue
        t=(i+.5)/n;_LP.append((_pr.choice(_BK),x0+(x1-x0)*t+_pr.uniform(-.08,.08),y0+(y1-y0)*t+_pr.uniform(-.08,.08),z,rot+_pr.uniform(-9,9),1.))
_row(118.,19.6,118.,51.6,90);_row(118.,7.,118.,-29.,90,gap=.14)                                                                # behind the white fence of the east road [E] [NE]
_row(112.,56.4,49.5,56.4,0,gap=.08);_row(23.,56.4,-24.,56.4,0,gap=.3);_row(111.6,58.9,118.4,55.6,-18,gap=.05)                 # north side [NE], 1050 places on the plan [P]
for _y in(43.5,36.5):_row(28.9,_y-2.4,28.9,_y+2.4,90,l_z(_y),gap=.3)                                                          # by the passages [C]
_row(22.,-6.7,2.,-6.7,0,L_CZ,gap=.25);_row(50.,31.6,72.,31.6,180,L_CZ,gap=.25);_row(41.2,1.6,41.2,12.,0,L_CZ,gap=.3);_row(41.2,14.6,41.2,23.,0,L_CZ,gap=.4)                                                # [C]
_row(-62.4,-4.,-62.4,-15.,88,gap=.25)                                                                                          # pavement south of the axis [O]
_LP+=[('flowerbed_rose',-42.35,y,1.42,90,1.) for y in(20.4,22.4,24.4,26.4,28.4,30.4,32.4,5.,3.,1.,-1.,-3.,-5.,-7.)]            # roses along the garden courts [W1] [G]
_LP+=[('rail_road_hoop',121.1,y,0.,90,1.) for y in [23.8+2.*i for i in range(14)]+[7.4-2.*i for i in range(7)]]               # low white fence [E] [NE] [ED]
_LP+=[('camera_pole',117.6,57.7,0.,150,1.),('sign_bikepark',114.6,58.2,0.,160,1.),('bollard_cone',112.2,60.1,0.,0,1.),('bollard_cone',113.7,59.7,0.,0,1.),('bollard_cone',-63.4,24.6,0.,0,1.),('bollard_cone',-62.6,3.8,0.,0,1.)]   # [NE] [O]
_LPW=[(a,x,y,-.01,r,1.) for a,x,y,r in(('car_sedan_white',382.,-832.,92),('car_suv_white',388.6,-831.8,92),('car_sedan_white',395.8,-831.5,272),('car_suv_black',402.4,-831.3,92),('car_sedan_white',408.2,-831.,272),('car_sedan_white',497.6,-827.9,92),('car_suv_white',535.6,-826.8,92),('car_sedan_white',547.4,-735.,2))]    # [S]
PROPS_IN=[(a,*lw(x,y),z,round((r+1.967)%360,1),s) for a,x,y,z,r,s in _LP]+_LPW
# ------------------------------------------------------------------ flat ground
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _LPo,LineString as _LLS
    from shapely.ops import unary_union as _LU
    _lp=lambda L:_LPo(_L2(L)).buffer(0)
    L_HOLES=[L_WEST,_bx(*L_COURT),_bx(L_LANE[0],L_LANE[1],33.4,62.9),_bx(L_LANE[0],L_LANE[1],-49.9,-8.5),*[_bx(*r) for r in L_RAMPS]]
    HOLES+=[_LU([_lp(q) for q in L_HOLES])]
    bld=bld.difference(_LU([_lp(_bx(26.3,47.1,-60,60)),_lp(_bx(-.5,73.7,-9.,33.9))])).union(_lp(L_FP).difference(_LU([_lp(_bx(26.3,47.1,-60,60)),_lp(_bx(*L_COURT))])))
    def _lsk():
        s,g,r='g_slab_cool','g_lawn',1.967;A='g_asphalt'
        side=lambda a,c:_LLS(_ROAD_W).buffer(-c,single_sided=True).difference(_LLS(_ROAD_W).buffer(-a,single_sided=True))
        # 日新路 is wider than its centre line tells: asphalt with the cycle lane up to the kerb of the verge [NE]
        put('asphalt',_lp([(-50.,_NK),(108.6,_NK),(110.4,61.),(117.,59.),(119.6,55.5),(120.9,51.),(120.9,-50.),(125.6,-50.),(125.6,55.),(128.,61.),(132.,64.),(132.,73.),(-50.,71.)]),A,-.012,r)
        # north side: bed at the wall, bicycle walk, verge
        put('cover',_lp([(-26.6,51.4),(25.4,51.4),(25.4,55.2),(-26.6,55.2)]),g,.05,r);put('cover',_lp([(48.,51.4),(108.6,51.4),(108.6,55.2),(48.,55.2)]),g,.05,r);put('cover',_lp([(-50.,51.),(-35.2,51.),(-35.2,58.9),(-50.,58.9)]),g,.05,r)
        put('walk',_lp([(-35.2,51.4),(-26.6,51.4),(-26.6,55.2),(28.2,55.2),(28.2,59.2),(-35.2,59.2)]),s,0.,r);put('walk',_lp([(45.2,55.2),(112.,55.2),(112.,59.2),(45.2,59.2)]),s,0.,r)
        put('lawn2',_lp([(-50.,58.9),(-35.2,58.9),(-35.2,59.2),(28.2,59.2),(28.2,_NK),(-50.,_NK)]),g,.05,r);put('lawn2',_lp([(45.2,59.2),(106.,59.2),(108.4,60.6),(108.4,_NK),(45.2,_NK)]),g,.05,r)
        # east side: bed with the vent shafts, strip for the bicycles, corner pavement
        put('cover',_lp([(110.3,17.9),(116.8,17.9),(116.8,52.6),(114.6,55.2),(110.3,55.2)]),g,.05,r);put('cover',_lp([(110.3,-6.6),(116.8,-6.6),(116.8,7.7),(110.3,7.7)]),g,.05,r)
        put('walk',_lp([(107.9,-38.),(120.9,-38.),(120.9,51.),(119.6,55.5),(117.,59.),(110.4,61.),(108.4,_NK),(108.4,51.4),(107.9,51.4)]),s,0.,r)
        put('walk',_lp([(125.6,-38.),(142.2,-38.),(142.2,-7.),(134.,-7.),(134.,35.),(125.6,35.)]),'g_slab_plaza',0.,r)
        # south side: walk along the wall, lawn between the ramps, planted strip under the planes [P] [S]
        put('walk',_lp([(-34.7,-38.6),(107.9,-38.6),(107.9,-34.9),(-34.7,-34.9)]),s,0.,r);put('asphalt',_lp([(24.9,-46.2),(28.2,-46.2),(28.2,-38.9),(24.9,-38.9)]),A,-.012,r);put('asphalt',_lp([(107.2,-46.),(120.9,-46.),(120.9,-38.5),(107.2,-38.5)]),A,-.012,r)
        put('lawn2',_lp([(47.6,-49.),(72.,-49.),(72.,-38.6),(47.6,-38.6)]),g,.05,r);put('walk',_lp([(24.9,-50.2),(28.2,-50.2),(28.2,-38.6),(24.9,-38.6)]),s,0.,r);put('walk',_lp([(45.2,-50.2),(47.6,-50.2),(47.6,-38.6),(45.2,-38.6)]),s,0.,r)
        put('lawn2',_lp([(-50.,-49.6),(24.9,-49.6),(24.9,-38.6),(-34.7,-38.6),(-34.7,-33.),(-59.,-33.),(-59.,-49.)]),g,.05,r);put('lawn2',_lp([(72.,-49.),(119.,-49.),(119.,-46.),(72.,-46.)]),g,.05,r)
        put('asphalt',_LPo([(376.,-829.2),(412.,-828.3),(412.,-833.),(376.,-834.)]),A,-.012,r)
        # 学堂路: strip with the hedge and the row of 国槐, then the pavement up to the garden [O]
        put('lawn2',side(3.9,6.2),'g_soil',.03,r);W=_LPo([*[lw(-59.3,y) for y in(-49.5,51.)],lw(-59.3,58.),(352.,-705.),(360.,-840.)]).buffer(0)
        put('walk',side(6.2,24.).intersection(W).union(_lp([(-66.,6.),(-54.42,6.),(-54.42,19.4),(-66.,19.4)]).difference(side(0.,6.2))),s,0.,r)
        z=.004
        for i in range(8):mark('g_paint_white',z,_LPo([(543.4+1.55*i,-703.),(543.95+1.55*i,-703.),(544.1+1.55*i,-708.6),(543.55+1.55*i,-708.6)]))                                                    # zebra over the east road [NE]
        for i in range(10):mark('g_paint_white',z,_LPo([(533.9+.5*min(i,3),-705.+1.7*i),(540.6,-704.5+1.7*i),(540.6,-704.+1.7*i),(533.9+.5*min(i,3),-704.5+1.7*i)]))                                              # and over 日新路 [NE]
        for i in range(5):mark('g_paint_white',z,_lp(_bx(121.4+.86*i,121.85+.86*i,15.4,20.)))                                                                                                          # before the east door [E]
    PATCH.append(_lsk)
