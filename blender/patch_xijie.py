"""西阶梯教室 and 第一教学楼: forecourts, beds, trees, bicycles. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H) and lay_props.py (PROPS_OUT, PROPS_IN); kerbs and bed walls are built by b_xijie.py, which takes the outlines from here.
Frames: xj_h(X,Y) = front of 西阶梯教室 (X north from the middle, Y west from the gable fascia); xj_t(x,y) = 第一教学楼 (x north from the south eave, y west). Names ending in _W are world.
Evidence: [24] ref/xijie/xijie_vr2024.jpg and [21] 清華大學西階.jpg, cameras solved, ground points +-.3 m near the hall; [V] ref/xijie/yijiao_vr2024.jpg, scaled from the window bays, about 1 m; [N] ref/z_old/yijiao_n.jpeg; [S] yijiao_step, yijiao_site; satellite."""
import math as _m
def _xj_f(ox,oy,deg,dx=0.):
    a=_m.radians(deg);return lambda x,y:(round(ox+(x+dx)*_m.cos(a)-y*_m.sin(a),3),round(oy+(x+dx)*_m.sin(a)+y*_m.cos(a),3))
xj_h=_xj_f(-34.87,-59.97,95.33,8.99);xj_t=_xj_f(-19.31,-278.68,92.47)
_xj_H=lambda L:[xj_h(*p) for p in L];_xj_T=lambda L:[xj_t(*p) for p in L]
XJ_BED=[(5.55,-1.55),(9.75,-1.55),(9.95,-1.35),(9.95,3.6),(7.75,3.6),(7.75,.35),(5.55,.35)]                     # bed with a clipped hedge at the north flank [24] [21]
XJ_ROAD_W=[(-29.65,-57.5),(-23.65,-57.5),(-22.95,-50.),(-23.9,-43.5),(-28.9,-36.2),(-34.,-35.8),(-31.6,-41.),(-29.5,-45.),(-28.65,-50.)]            # concrete lane between the brick paving and the slabs [24]
XJ_WALLS_W=[((-40.4,-36.2),(-47.3,-37.2)),((-51.6,-37.4),(-58.6,-37.9))]                                         # low grey stone walls with hedges behind, north-west [24]
XJ_PITS=[(-9.1,-4.9),(6.95,-4.75)]                                       # tree pits with a stone rim, built by b_xijie.py [24]
Y1_C=29.785                                                                                                     # axis of the entrance
Y1_BEDS=[[(3.6,-14.),(1.4,-12.),(.4,-9.),(.5,-6.),(1.6,-4.6),(3.4,-4.6),(6.5,-6.2),(27.6,-6.2),(28.6,-7.2),(30.3,-11.8),(30.5,-12.7),(30.3,-13.4),(29.8,-13.85),(29.2,-14.)],[(58.4,-6.2),(58.4,-14.),(36.,-14.),(35.3,-13.85),(34.8,-13.4),(34.6,-12.7),(34.8,-11.8),(37.,-7.2),(38.,-6.2)]]       # raised lawns with stone kerbs between road and house [V]
Y1_PLANTER=[(-9.,.3),(-4.9,.8),(-4.,4.),(-4.6,9.),(-9.,9.)]                                                     # raised bed before the south end [S]
Y1_LAWN=.30
_XT=[('sophora#1',*xj_h(-9.1,-4.9),8.3,.0,'24'),('sophora#2',-31.4,-43.6,3.5,.0,'24')]
_XT+=[('hedge_box#%d'%(i%2),*xj_h(x,-.95),.55,.05,'24 21') for i,x in enumerate((6.25,7.3,8.35,9.2))]
_XT+=[('hedge_box#%d'%(i%2),round(a[0]+(c[0]-a[0])*t-.05,2),round(a[1]+(c[1]-a[1])*t+.75,2),1.15,.05,'24') for a,c in XJ_WALLS_W for i,t in enumerate((.1,.3,.5,.7,.9))]
_XT+=[('sophora#1',*xj_h(17.6,10.6),15.5,.05,'24'),('sophora#2',*xj_h(17.8,24.6),14.,.05,'24'),('sophora#0',*xj_h(13.8,34.),14.,.05,'24'),('sophora#0',*xj_h(20.5,1.8),14.,.05,'15')]                                    # the old trees that close the view north of the hall
_XT+=[('bamboo#%d'%(i%2),*xj_h(19.6+.9*(i%2),5.+2.6*i),4.6,.05,'24') for i in range(8)]                                 # dark thicket behind the hedges
_XT+=[('juniper#2',*xj_h(-15.5,33.5),16.5,.05,'24'),('lilac#1',*xj_h(-11.8,9.5),2.6,.05,'24')]                         # the pointed tree over the roof; shrub in the passage
_XT+=[('lacebark#0',*xj_t(65.2,-.5),14.5,.05,'N'),('forsythia#1',*xj_t(72.4,9.8),2.3,.05,'N')]+[('hedge_box#%d'%(i%2),*xj_t(66.+2.1*i,16.4),.8,.05,'N') for i in range(3)]
_XT+=[('juniper#2',*xj_t(-2.3,5.5),16.,.0,'S'),('juniper#0',*xj_t(-2.4,10.5),13.5,.0,'S'),('lacebark#0',*xj_t(-6.3,6.6),11.,.32,'S')]                                                    # either side of the south stair, and in the raised bed
_XT+=[('sophora#1',*xj_t(21.8,-12.6),14.8,Y1_LAWN,'V'),('sophora#1',*xj_t(37.8,-12.6),14.8,Y1_LAWN,'V'),('sophora#1',*xj_t(29.1,-12.5),10.5,Y1_LAWN,'V'),('sophora#0',*xj_t(12.6,-12.2),12.5,Y1_LAWN,'V'),('sophora#0',*xj_t(45.5,-12.4),12.5,Y1_LAWN,'V')]      # old pagoda trees along the road
_XT+=[('juniper#2',*xj_t(x,y),h,Y1_LAWN,'V') for x,y,h in((15.8,-7.6,14.8),(22.2,-7.4,15.8),(38.2,-7.6,15.2))]+[('cedar#1',*xj_t(7.4,-7.6),15.5,Y1_LAWN,'S'),('juniper#2',*xj_t(9.,-11.4),16.,Y1_LAWN,'S'),('cedar#0',*xj_t(44.4,-7.8),13.5,Y1_LAWN,'V')]     # conifers with clear stems near the wall
TREES_OUT=[_xj_H([(-12.,-12.),(12.,-12.),(12.,0.),(-12.,0.)]),_xj_H([(9.5,12.),(12.5,12.),(12.5,22.),(9.5,22.)]),_xj_H([(-16.,31.),(-13.,31.),(-13.,35.),(-16.,35.)]),_xj_T([(-13.,-12.),(1.2,-12.),(1.2,16.),(-13.,16.)]),_xj_T([(-3.5,-1.),(0,-1.),(0,3.),(-3.5,3.)]),_xj_T([(58.4,-2.5),(91.,1.),(91.,14.6),(58.4,14.6)]),_xj_T([(0,-15.6),(47.5,-15.6),(47.5,-5.),(0,-5.)]),_xj_T([(0,-6.),(58.4,-6.),(58.4,1.2),(0,1.2)]),_xj_T([(13.,14.),(45.,14.),(45.,21.),(13.,21.)])]
_xj_r=lambda k,x,y:None if k[:5]!='hedge' else 92 if y<-150 else 7 if y>-40 else 95        # turn of the hedge pieces
TREES_IN_H=[(k,x,y,h,z) for k,x,y,h,z,_ in _XT]
TREES_IN_R=[(k,x,y,h,z,_xj_r(k,x,y)) for k,x,y,h,z,_ in _XT]
PROPS_OUT=[_xj_H([(9.9,-9.),(15.4,-9.),(15.4,24.),(9.9,24.)]),_xj_H([(-5.,-26.),(5.,-26.),(5.,-12.4),(-5.,-12.4)]),_xj_H([(-12.5,-12.4),(12.,-12.4),(12.,.4),(-12.5,.4)]),_xj_T([(-1.5,-14.8),(59.,-14.8),(59.,1.2),(-1.5,1.2)]),_xj_T([(13.,14.),(45.,14.),(45.,23.),(13.,23.)]),_xj_T([(58.4,-2.),(70.,-2.),(70.,14.),(58.4,14.)]),_xj_T([(-9.5,-1.),(1.2,-1.),(1.2,15.8),(-9.5,15.8)])]
_XB=['bike_city_navy','bike_commuter_black','bike_stepthru_white','bike_mtb_black','bike_city_blue','bike_roadster_black','bike_stepthru_pink','bike_commuter_grey','bike_city_red','bike_mtb_blue','bike_road_white','bike_moped_black','bike_qingju_green']
PROPS_IN=[(_XB[(3*i)%11],*xj_h(-12.7+.62*(i%3)-.1*i,-.6+.75*i),0.,95.33+90+7*((i*5)%4-1.5),1.) for i in range(4)]+[('bike_commuter_black',*xj_h(-8.75,-1.1),0.,5.33,1.)]          # beside the passage [24]
PROPS_IN+=[(_XB[(i*7+i//5)%13],*xj_t(2.2+.62*i,-1.6-.12*((i*3)%4)),0.,92.47+90+6*((i*7)%5-2),1.) for i in range(88) if not(23.2<2.2+.62*i<36.) and (i*11)%17>3]            # rows along the plinth on both sides of the entrance [V] [S]
PROPS_IN+=[(_XB[(i*5)%13],*xj_t(36.9-.24*i,-7.9-.62*i),0.,92.47-20+5*((i*7)%3-1),1.) for i in range(9)]          # and along the north side of the opening [V]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _XP
    def _xijie():
        q=lambda L:_XP(L).buffer(0);sq=lambda x,y,r:[(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)]
        for x in(-5.2,-1.8,1.6,5.0,8.4):put('walk',q(_xj_H([(x-.17,-6.75),(x+.17,-6.75),(x+.17,-1.5),(x-.17,-1.5)])),'g_granite',0.,5.3)                                # grey strips across the brick [24] [21]
        put('walk',q(_xj_H([(-12.,-7.),(9.9,-7.),(9.9,-6.72),(-12.,-6.72)])),'g_granite',0.,5.3);put('lawn2',q(_xj_H(XJ_BED)),'g_lawn',.10,5.3)
        put('walk',q(_xj_H([(-12.,-6.72),(9.9,-6.72),(9.9,-1.55),(5.5,-1.55),(5.5,.4),(-8.,.4),(-8.,3.2),(-12.,3.2)])),'g_brick_pale',0.,5.3);put('walk',q(_xj_H([(-10.3,3.2),(-7.7,3.2),(-7.7,22.),(-10.3,22.)])),'g_concrete',0.,5.3);put('lawn2',q(_xj_H([(-15.5,4.1),(-10.4,4.1),(-10.4,20.),(-15.5,20.)])),'g_lawn',.04,5.3)          # passage to the back, lawn beside it [24]
        put('asphalt',q(XJ_ROAD_W),'g_concrete',-.012,5.3)
        put('lawn2',q(_xj_T(Y1_PLANTER)).buffer(-.12),'g_lawn',.32,2.5)
        for L in Y1_BEDS:put('lawn2',q(_xj_T(L)).buffer(-.12),'g_lawn',Y1_LAWN,2.5)                                                                                    # [V]
        put('paving',q(_xj_T([(-1.,-6.2),(58.4,-6.2),(58.4,1.2),(1.,1.2),(-1.,1.)])),'g_concrete',0.,2.5);put('paving',q(_xj_T([(26.,-6.2),(39.,-6.2),(36.,-14.6),(28.,-14.6)])),'g_concrete',0.,2.5)
        put('paving',q(_xj_T([(-1.,-14.),(58.4,-14.),(58.4,-15.6),(-1.,-15.6)])),'g_concrete',0.,2.5)
        put('paving',q(_xj_T([(-9.6,-1.),(1.2,-1.),(1.2,15.8),(-9.6,15.8)])),'g_brick_grey',0.,2.5);put('paving',q(_xj_T([(-9.6,-13.),(3.5,-13.),(3.5,-1.),(-9.6,-1.)])),'g_concrete',0.,2.5)     # south forecourt, paved right up to the corner of the roads [S]
        put('paving',q(_xj_T([(58.4,-2.),(64.5,-2.),(64.5,15.),(58.4,15.)])),'g_concrete',0.,2.5)                                                                     # north forecourt [N]
    PATCH.insert(0,_xijie)
