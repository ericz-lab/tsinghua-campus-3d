"""机械工程馆 (front on 清华路) and 同方部: paving, beds, trees, bicycles, and what stops a walker round 同方部. Executed by lay_ground.py (PATCH, bld), read by lay_trees.py (TREES_OUT, TREES_IN_H),
lay_props.py (PROPS_OUT, PROPS_IN) and make_place.py (SOLIDS). World metres.  Evidence and what is inferred: research/b_jixie.md, research/b_tongfang.md."""
import math as _m
def jt_jw(x,y):
    """机械工程馆: x from the axis of the door to the east, y from the front of the projecting middle, outward negative"""
    a=_m.radians(3.397);x,y=x-22.,y-20.;return (round(93.1+x*_m.cos(a)-y*_m.sin(a),3),round(-272.3+x*_m.sin(a)+y*_m.cos(a),3))
def jt_tw(x,y):
    """同方部: the frame of xuetang.py"""
    a=_m.radians(4.93);return (round(50.053+x*_m.cos(a)-y*_m.sin(a),3),round(-167.561+x*_m.sin(a)+y*_m.cos(a),3))
_jtJ=lambda L:[jt_jw(*p) for p in L]
_jtT=lambda L:[jt_tw(*p) for p in L]
_jtay=lambda x:-305.02+(x-39.1)*.0738                                                              # north edge of the carriageway as laid
JT_PAVE=[jt_jw(-33.4,-2.),(jt_jw(-33.4,-9.)[0],_jtay(jt_jw(-33.4,-9.)[0])),(jt_jw(33.4,-9.)[0],_jtay(jt_jw(33.4,-9.)[0])),jt_jw(33.4,-2.),jt_jw(33.4,3.3),jt_jw(8.5,3.3),jt_jw(8.5,0),jt_jw(4.5,0),jt_jw(4.5,-.25),jt_jw(2.74,-.25),jt_jw(2.74,-.45),jt_jw(-2.74,-.45),jt_jw(-2.74,-.25),jt_jw(-4.5,-.25),jt_jw(-4.5,0),jt_jw(-8.5,0),jt_jw(-8.5,3.3),jt_jw(-33.4,3.3)]
JT_BEDE=[(9.4,-3.3),(32.6,-3.3),(32.6,-.45),(10.2,-.45),(9.4,-1.3)]                               # kerbed bed with the ginkgos before the bicycle shelter [2025]
JT_BEDW=[(-9.4,-3.3),(-9.4,-.9),(-10.4,-.4),(-10.4,2.4),(-32.6,2.4),(-32.6,-3.3)]
_jtG=[(s*(11.44+5.18*i),-1.35-(.12 if i%2 else 0)) for s in(-1,1) for i in range(5)]             # trunks at 11.44 and 16.62 are measured; the spacing goes on, the west side mirrors it
JT_LAWN=[(13.5,54.6),(13.4,50.2),(15.0,50.2),(15.0,54.6),(43.3,54.6),(43.3,59.7),(16.4,59.7),(14.4,59.),(13.5,57.6)]      # kerb measured on tf_nw_snow, tf_west_2015, tf_ne_2018
JT_PATH=[(6.,57.6),(13.36,57.6),(14.3,59.14),(16.38,59.86),(52.,59.86),(52.,64.6),(6.,64.6)]
JT_FORE=[(2.,36.),(15.0,36.),(15.0,50.04),(13.24,50.04),(13.36,57.6),(2.,57.6)]
TREES_OUT=[_jtJ([(-34.,-9.5),(34.,-9.5),(34.,3.),(-34.,3.)]),_jtT([(0.,42.),(4.,36.5),(49.,36.5),(49.,66.),(40.,66.),(40.,71.),(24.,83.),(13.,83.),(13.,66.),(4.,64.),(0.,61.)]),_jtT([(14.2,30.),(27.5,29.),(27.5,36.4),(14.2,36.4)])]      # the last one: two 20 m poplars in the court; tf_north_2015 shows clear sky there, xt_court.jpg two lacebark pines
# kind#variant, x, y, height, ground z
TREES_IN_H=[('ginkgo#%d'%(i%2),*jt_jw(x,y),(11.6,12.4,10.8,12.,11.2)[i%5],.06) for i,(x,y) in enumerate(_jtG)]+[('juniper#1',*jt_jw(10.3,2.55),8.6,.06)]\
  +[('hedge_box#1',*jt_jw(s*(10.5+2.13*i),-3.),.72,.05) for s in(-1,1) for i in range(11)]\
  +[('cedar#2',*jt_tw(x,y),h,.05) for x,y,h in((16.8,58.2,4.9),(20.5,58.2,4.7),(24.4,57.9,5.3))]\
  +[('shrub_ball#0',*jt_tw(x,y),h,.05) for x,y,h in((31.8,66.4,1.2),(26.6,66.3,1.15),(23.6,66.3,1.),(15.6,66.4,1.1),(13.9,68.2,1.4))]\
  +[('bamboo#1',*jt_tw(x,y),h,.05) for x,y,h in((17.6,39.2,3.1),(21.4,39.,2.9),(30.4,39.4,3.8),(35.6,39.3,4.))]+[('lacebark#1',*jt_tw(x,y),h,.05) for x,y,h in((17.4,31.6,7.6),(25.6,30.2,8.1))]+[('lilac#0',*jt_tw(x,y),h,.05) for x,y,h in((32.9,38.6,4.4),(37.2,38.7,4.2),(19.6,37.6,4.))]\
  +[('rose#%d'%(i%2),*jt_tw(16.8+1.25*(i%16)+.5*(i//16),67.6+1.3*(i//16)+(.3 if i%2 else 0)),1.05,.05) for i in range(32)]\
  +[('hedge_box#1',*jt_tw(16.9+1.5*i,65.15),.5,.05) for i in range(13)]
# the bamboo and lilac are the thicket before the south side of 同方部 [tf_se_2018]
# bicycles: a row under the shelter of 机械工程馆 [2018, 2025], a few at the north-east corner of 同方部 [2018]
PROPS_OUT=[_jtJ([(-9.,-7.2),(10.,-7.2),(10.,0),(-9.,0)]),_jtT([(12.,48.),(44.,48.),(44.,64.),(12.,64.)])]
_jtB=('bike_commuter_black','bike_city_blue','bike_stepthru_purple','bike_commuter_grey','bike_city_navy','bike_mtb_red','bike_roadster_black','bike_meituan_yellow')
PROPS_IN=[(_jtB[i%8],*jt_jw(12.6+.82*i+(.3 if i%3 else 0),1.25),0.,(93.4 if i%2 else 273.4)+(i*37%9-4),1.) for i in range(13)]+[(_jtB[(3*i+1)%8],*jt_tw(44.35+.1*(i%2),50.2+.75*i),0.,4.9+(i*53%13-6),1.) for i in range(5)]
SOLIDS_FOR=226633636
SOLIDS=[_jtT([(15.2,41.65),(43.2,41.65),(43.2,54.4),(15.2,54.4)])]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _jtP
    bld=bld.difference(_jtP(_jtT([(12.,39.),(46.,39.),(46.,60.),(12.,60.)])).buffer(0).difference(_jtP(_jtT([(15.,41.5),(43.4,41.5),(43.4,54.6),(15.,54.6)])))).difference(_jtP(JT_PAVE).buffer(0))      # both OSM outlines are larger than the houses: no bare floor in front of the walls
    _jtk=lambda L,d=0:_jtP(L).buffer(0).buffer(d,join_style='mitre')
    _jtS=[]                                                                                   # shapes worked out here: the patch files share one name space and run later
    for b in(JT_BEDE,JT_BEDW):_jtS+=[('plant',_jtk(_jtJ(b)),'g_soil',.05,3.4),('walk',_jtk(_jtJ(b),.14),'g_granite',0.,3.4)]
    _jtS+=[('walk',_jtk(JT_PAVE),'g_brick_brown',0.,3.4),('cover',_jtk(_jtT(JT_LAWN)),'g_lawn',.05,4.9),('walk',_jtk(_jtT(JT_LAWN),.14),'g_granite',0.,4.9),('walk',_jtk(_jtT(JT_PATH)),'g_slab_cool',0.,4.9),
      ('walk',_jtk(_jtT(JT_FORE)),'g_brick_walk',0.,4.9),('cover',_jtk(_jtT([(16.,64.75),(36.4,64.75),(36.4,70.6),(16.,70.6)])),'g_lawn',.05,4.9),
      ('plant',_jtk(_jtT([(16.4,36.8),(24.4,36.8),(24.4,41.2),(16.4,41.2)])),'g_litter',.03,4.9),('plant',_jtk(_jtT([(29.,36.8),(38.2,36.8),(38.2,41.2),(29.,41.2)])),'g_litter',.03,4.9),('walk',_jtk(_jtT([(24.4,34.),(29.,34.),(29.,39.),(24.4,39.)])),'g_slab_old',0.,4.9),('walk',_jtk(_jtT([(38.2,34.),(50.,34.),(50.,54.4),(43.4,54.4),(43.4,41.4),(38.2,41.4)])),'g_slab_old',0.,4.9)]      # trodden soil under the thicket, old concrete slabs before the south door and along the east side
    def _jixie_tongfang(S_=_jtS):
        for k,g,m,z,r in S_:put(k,g,m,z,r)
    PATCH.append(_jixie_tongfang)
