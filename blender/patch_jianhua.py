"""建华楼 / 李华楼 / 法律图书馆: the ground between and around them. Executed by lay_ground.py (HOLES, PATCH); z_sem.py builds what lies below z=0 and imports the outlines from here.
All coordinates are in the frame of building 937482182 (origin (422.5,-445), x along the front to the east, turned 2.69 deg) unless a name ends in _W (world).
Evidence: [A] ref/z_east/清華大學建華樓.jpg, [B] 清華大學李華樓.jpg, [C] 清華大學法圖.jpg, [1]..[9] ref/bld_axis/web_sem1..9.jpg, [S] satellite with the shade stretched; camera of every photo solved
from known corners of the building (1-7 px rms), then ground points projected back; positions good to about 1 m beside the building, 2-3 m far from it."""
import math as _m
_JA=_m.radians(2.69);_JC=(422.5,-445.)
def jw(x,y):return (round(_JC[0]+x*_m.cos(_JA)-y*_m.sin(_JA),3),round(_JC[1]+x*_m.sin(_JA)+y*_m.cos(_JA),3))
def jl(x,y):x,y=x-_JC[0],y-_JC[1];return x*_m.cos(_JA)+y*_m.sin(_JA),-x*_m.sin(_JA)+y*_m.cos(_JA)
JD=-5.6                                                     # floor of the basement courts: [3], 35 risers of 16 cm
JNF=46.7                                                    # north front of the podium (11 m in front of the glass bar: [5] [9] and [S])
JH=dict(
  west=[(-69.3,JNF),(-40.5,JNF),(-40.5,57.1),(-65.4,61.4),(-65.4,51.2)],                                       # west of the entrance bridge [A] [2] [S]
  east=[(-21.,JNF),(-.3,JNF),(-.3,51.3),(-21.,51.3)],                                                          # east of it [9] [S]
  pass_=[(33.,23.3),(58.3,23.3),(58.3,33.2),(33.,33.2)],                                                       # under the bar, round the big column [4] [7] [8]
  court=[(.2,-14.6),(18.,-14.6),(18.,-74.3),(14.9,-74.3),(9.7,-74.3),(-12.96,-74.3),(-12.96,-72.95),(-12.42,-36.5),(-2.9,-36.5),(-2.9,-30.),(.2,-30.)],   # 法图东侧下沉广场 [3] [C] [S] OSM 993282840
  sky=[(-8.1,-25.4),(-.75,-25.4),(-.75,-15.2),(-8.1,-15.2)],                                                   # glazed louvre roof beside it [C] [S]
  well_a=[(20.3,-55.),(22.3,-55.),(22.3,-46.4),(20.3,-46.4)],well_b=[(20.3,-64.),(22.3,-64.),(22.3,-56.5),(20.3,-56.5)],   # two light wells in the walk [B] [S]
  ramp=[(-64.6,-20.6),(-49.,-20.6),(-49.,-15.6),(-64.6,-15.6)])                                                # car ramp beside the law library [C] [S] OSM 1150470002
JNEDGE=[(-86.,66.9),(-74,66.2),(-66,65.5),(-58,64.6),(-48,63.8),(-38,63.),(-28,62.3),(-18,61.7),(-9,61.4),(0,61.4),(8,61.9),(16,62.9),(24,64.3),(32,66.),(40,67.4),(50,68.4),(64.5,69.)]    # north edge of the slabs [S], curved seat wall from x=-14 to 36 [B]
JPLAZA=[*JNEDGE,(66.,19.),(66.,-3.),(32,-3.),(32,-75.6),(-14,-75.6),(-14,-27),(-70,-24.6),(-84.3,-22)]
JBEDS=dict(                                                 # planted ground: low tufted grass on soil [4] [5] [9]
  nw=[(-70.4,28.6),(-72.4,28.6),(-72.6,48.2),(-71.6,50.6),(-68.2,51.9),(-65.7,51.35),(-69.55,47.05),(-69.6,46.75),(-70.4,46.75)],
  ne=[(-.1,JNF+.05),(-.1,51.),(5.,50.4),(11.3,49.3),(11.5,37.),(9.6,37.),(9.6,JNF+.05)],
  bridge=[(-40.1,47.3),(-39.1,47.3),(-39.1,55.6),(-40.1,55.8)],
  pas_w=[(28.,23.6),(32.7,23.6),(32.7,33.5),(58.6,33.5),(58.6,36.9),(54.7,37.1),(38.4,37.1),(38.4,37.8),(33.,38.3),(28.2,36.6)],
  south=[(-68.,-10.6),(-68.,-6.),(-60.,-3.),(8.6,-3.),(8.6,-10.6)],
  wing=[(24.4,-73.6),(31.2,-73.6),(31.2,-75.4),(24.4,-75.4)],
  g_n=[(-96.6,30.1),(-84.6,30.1),(-84.6,62.5),(-96.,62.5)],g_s=[(-96.6,24.3),(-84.6,24.3),(-84.6,-9.),(-97.,-9.)])
JROAD=[(-13.5,-76.4),(74.,-76.4),(74.,-83.5),(-13.5,-83.2)]                         # asphalt south of court and wing [B] [S]
JLIB_W=[(333.,-490.4),(358.,-490.),(358.6,-505.2),(327.,-505.6),(327.,-500.8),(333.,-500.6)]     # forecourt [S]; behind a hedge along the road, open to it at the south end (清華大學法律圖書館.jpg)
JLIBBED_W=[[(341.,-474.2),(355.4,-474.2),(355.9,-489.9),(341.,-490.1)],[(329.,-489.),(333.,-489.),(333.,-500.6),(329.,-500.7)],[(341.6,-505.8),(356.6,-505.6),(357.1,-519.),(342.,-519.)]]
_J2=lambda L:[jw(*p) for p in L]
TREES_OUT=[_J2([(-98.9,66.5),*JNEDGE,(64.5,-3.),(30.5,-3.),(30.5,-76),(-14,-76),(-14,-25),(-70,-25),(-84.3,-22),(-84.3,-9),(-98.9,-9)]),[(326.,-489.),(359.,-489.),(359.,-505.6),(326.,-505.6)]]
# (kind, x, y, height in m, ground z, photo). Kinds are those of data/trees.json; TREES_IN gives them in the asked form with the scale for the first variant
_JT=[('ginkgo',-68.6,49.9,9.5,.05,'A 2'),('ginkgo',-64.0,59.4,12.,-.88,'2'),('metasequoia',-57.6,58.6,10.,-.88,'1 2'),('ginkgo',1.6,49.1,7.5,.05,'9'),('metasequoia',52.4,35.4,10.,.05,'7 8'),
  ('lilac',5.4,48.2,3.,.05,'9'),('lilac',11.0,43.6,2.2,.05,'9'),('lilac',-61.5,57.4,2.6,-.88,'A 2'),('lilac',-58.,56.7,2.,-.88,'A'),('lilac',-46.5,56.2,2.2,-.88,'A'),('lilac',-39.6,49.5,1.9,.05,'A'),('lilac',-39.6,52.,1.7,.05,'A'),('lilac',-39.6,54.5,1.7,.05,'A'),
  ('lilac',-71.4,45.,2.5,.05,'A 2'),('lilac',-71.4,40.5,2.8,.05,'A 2'),('lilac',-71.4,36.,2.6,.05,'2'),('lilac',-71.4,31.,2.8,.05,'2'),('lilac',-2.4,49.4,3.,-.55,'9'),('lilac',-4.,48.6,2.2,-.55,'9'),
  ('lilac',57.,34.9,3.6,.05,'7 8'),('crabapple',54.6,34.7,2.8,.05,'7 8'),('crabapple',31.2,30.6,3.6,.05,'4'),
  ('ginkgo',7.0,-43.5,12.,JD+.12,'3'),('crabapple',6.,-49.,3.8,JD+.12,'3'),('lilac',2.2,-22.,3.5,JD+.12,'C S'),('willow_hk',2.4,-27.,6.5,JD+.12,'C S'),('juniper',2.2,-33.,4.,JD+.12,'S'),('lilac',2.3,-36.5,3.,JD+.12,'S'),
  ('crabapple',4.6,-60.4,3.5,-4.2,'3 S'),('crabapple',4.,-65.,3.5,-2.8,'S'),('crabapple',6.2,-71.,3.5,-1.4,'B S'),
  ('redpine',-94.5,34.5,6.5,.05,'5'),('redpine',-90.,38.,6.5,.05,'5 6'),('redpine',-87.6,33.4,7.,.05,'5'),('redpine',-92.5,45.,6.5,.05,'6'),('redpine',-88.,47.,6.,.05,'6'),('redpine',-93.,55.,6.5,.05,'1 6'),
  ('redpine',-88.5,21.5,6.,.05,'5'),('redpine',-93.5,20.5,6.5,.05,'5'),('redpine',-86.4,17.2,6.5,.05,'5'),('redpine',-91.,12.,6.,.05,'5'),('redpine',-87.,7.,6.5,.05,'5'),('redpine',-93.,2.,6.,.05,'5'),
  ('sophora',-95.4,27.6+5.,11.,.05,'5'),('robinia',-95.6,15.5,8.5,.05,'5'),
  ('willow',-12.,67.,11.,.05,'1 B'),('ginkgo',-24.,66.5,11.,.05,'1'),('metasequoia',-18.,70.,11.,.05,'1'),('willow_hk',4.,68.,11.,.05,'1 B'),('ginkgo',20.,69.5,8.5,.05,'1 B'),('ginkgo',35.,70.,12.,.05,'1'),('lilac',12.,64.6,2.8,.05,'1 B'),('lilac',27.,67.6,2.8,.05,'1 B')]
_JH0=dict(hedge_box=.9,ginkgo=14.,metasequoia=17.3,lilac=3.5,crabapple=5.,willow=10.2,willow_hk=13.7,juniper=13.5,redpine=10.9,sophora=11.2,robinia=15.4)   # height of variant 0 at scale 1 (DIM in lay_trees.py)
_JW=[('redpine',343.6,-479.,7.,'lib'),('redpine',349.,-484.,6.5,'lib'),('crabapple',353.,-478.5,4.2,'lib'),('crabapple',353.4,-509.5,4.2,'lib'),('redpine',345.,-513.5,7.,'lib')]+[('hedge_box',330.5,-489.9-2.1*i,.9,'lib, turn 92 deg') for i in range(6)]+[('lilac',x,y,2.4,'lib') for x,y in((351.,-488.3),(346.4,-488.8),(355.,-483.5),(354.8,-514.),(350.,-516.))]
TREES_IN=[(k,*jw(x,y),round(h/_JH0[k],2)) for k,x,y,h,z,_ in _JT]+[(k,x,round(y,2),round(h/_JH0[k],2)) for k,x,y,h,_ in _JW]
TREES_IN_H=[(k,*jw(x,y),h,z) for k,x,y,h,z,_ in _JT]+[(k,x,round(y,2),h,.05) for k,x,y,h,_ in _JW]        # height and ground level: use these where the asset sizes are known
# what stops a walker, instead of the OSM outline of 937482182 (that one is the glass bar 13 m up and would close the passage under it): podium, wing, column, and the open courts
SOLIDS_FOR=937482182
SOLIDS=[_J2(q) for q in ([(-70.,-2.6),(9.5,-2.6),(9.5,46.7),(-70.,46.7)],[(31.5,-75.5),(64.1,-75.5),(64.1,19.5),(31.5,19.5)],[(46.4,26.9),(49.,26.9),(49.,29.5),(46.4,29.5)],*JH.values())]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _JP,LineString as _JLS
    from shapely.ops import unary_union as _JU
    _jp=lambda L:_JP(_J2(L)).buffer(0)
    HOLES+=[_jp(q) for q in JH.values()]
    # OSM gives the outline of the glass bar, 13 m up: at ground level the passage under it and its west end are open
    bld=bld.difference(_JU([_jp([(9.5,-20.),(31.5,-20.),(31.5,19.5),(80.,19.5),(80.,60.),(9.5,60.)]),_jp([(64.1,-20.),(80.,-20.),(80.,20.),(64.1,20.)]),_jp([(-90.,-20.),(-70.,-20.),(-70.,60.),(-90.,60.)])]))
    def _jianhua():
        s,g,r='g_slab_cool','g_lawn_dry',2.69
        for k,q in JBEDS.items():put('cover',_jp(q),g,.05,r)
        for q in JLIBBED_W:put('lawn2',_JP(q),'g_lawn',.05,1.8)
        # curved wall north of the slabs belongs to z_sem; the mown lawn behind it [B] [1]
        put('lawn2',_jp([(-34.,62.75),(-28,62.3),(-18,61.7),(-9,61.4),(0,61.4),(8,61.9),(16,62.9),(24,64.3),(32,66.),(40,67.4),(44,84),(-34,84)]),'g_lawn',.05,r)
        # path from 学堂路 through the pines to the west doors [5] and the narrow slab walk along the road
        put('walk',_jp([(-106.5,24.4),(-84.3,24.4),(-84.3,30.),(-106.5,30.)]),s,0.,r);put('walk',_jp([(-98.9,-9),(-96.6,-9),(-96.6,62.5),(-98.9,62.5)]),s,0.,r)
        put('walk',_jp([(-98.9,62.5),(-84.3,62.5),(-84.3,66.9),(-98.9,66.9)]),s,0.,r)
        put('walk',_jp(JPLAZA),s,0.,r);put('walk',_JP(JLIB_W),s,0.,1.8);put('asphalt',_jp(JROAD),'g_asphalt',-.012,r)
    PATCH.append(_jianhua)
