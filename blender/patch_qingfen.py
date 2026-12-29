"""清芬园: position, levels, outlines, trees and flat ground round it. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS),
routes.py (WALK_Z); b_qingfen.py builds everything that is not flat ground and takes levels and outlines from here.
Frame Q: origin = south-west corner of the west wall, x east along the south walls, y north along the west wall, turned 2.8 deg; metres; names ending in _W are world. z = 0 is the pavement of 学堂路 before the west door.
Evidence (research/b_qingfen.md): plans, elevations, site plan and photos of the architects (gooood 2016/11, SUP Atelier) = [gNN]; satellite [S]; OSM ways [O]; what no picture shows is marked (inferred)."""
import math as _m
Q_O=(301.5,194.9);Q_A=2.8;_QC,_QS=_m.cos(_m.radians(Q_A)),_m.sin(_m.radians(Q_A))     # plans laid over [S]: walls within .5 m; the OSM ring stands 2.6 m too far east
def qfw(x,y):return (round(Q_O[0]+x*_QC-y*_QS,3),round(Q_O[1]+x*_QS+y*_QC,3))
def qfl(x,y):x,y=x-Q_O[0],y-Q_O[1];return x*_QC+y*_QS,-x*_QS+y*_QC
_F2=lambda L:[qfw(*p) for p in L]
_qb=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
# outline of the building [g48 g50 g51]
_t=[(32.6+1.6*_m.cos(_m.radians(a)),90.9+1.6*_m.sin(_m.radians(a))) for a in(0,24,48,72,96,120,143.5)]                  # rounded north tip, radius 1.6
QF_FP=[(0,0),(8.3,0),(8.3,2.9),(11.85,2.9),(11.85,-3.3),(28.6,-3.3),(28.6,4.1),(43.15,4.1),(43.15,34.1),(38.8,34.1),(38.8,31.7),(37.2,31.7),(37.2,65.9),(34.2,65.9),*_t,(11.6,65.2),(0,65.2)]
# exits of the basement on the east square [g52], placed by [g48]
_arc=lambda cx,cy,r,a,b,n=6:[(cx+r*_m.cos(_m.radians(a+(b-a)*i/n)),cy+r*_m.sin(_m.radians(a+(b-a)*i/n))) for i in range(n+1)]
_pa=lambda L:[(56.5+(x-87)/37.9,37.2-(y-63)/37.9) for x,y in L];_pb=lambda L:[(54.9+(x-900)/41.,8.9-(y-62)/41.) for x,y in L]
_au=lambda cx,cy,r,a,b,n=6:[(x,2*cy-y) for x,y in _arc(cx,cy,r,a,b,n)]                                                   # picture coordinates, y down
QF_EXA=_pa(_au(657,155,92,-76,90,9)+_au(160,138,75,90,195,6)+_au(235,285,68,205,284,5))                                  # CCW in the frame
QF_EXB=_pb(_au(1592,313,65,-90,59,7)+_au(1278,127,64,60,105,3)+_au(1085,140,38,102,141,3)+_au(965,313,64,141,270,7))
def _tb(t,x):
    if x<=t[0][0]:return t[0][1]
    for (a,u),(b,v) in zip(t,t[1:]):
        if x<=b:return u+(v-u)*(x-a)/(b-a)
    return t[-1][1]
_sm=lambda t:(lambda u:u*u*(3-2*u))(max(0.,min(1.,t)))
# ---------------------------------------------------------------- levels. [g53]: the east square lies 2.6 m, the south square 2.0-2.7 m above the west door; the service road falls to the north.
# The rest of this model is flat (z=0), so the raised ground is brought down to 0 round its edge: road a little steeper than drawn, banks and walls towards houses 6 and 7 (inferred)
QF_FL,QF_SQ=2.74,2.6
_ROADZ=[(-28.,0.),(-13.,1.3),(0.,2.2),(8.,2.6),(32.,2.6),(37.2,1.9),(45.,1.35),(62.,.7),(80.,.22),(90.,.0)]              # x 43.3..49.4
_SQZ=[(0.,2.2),(6.,2.6),(37.6,2.6)]
def qf_road(y):return _tb(_ROADZ,y)
def qf_pathn(x):return qf_road(39.7)*(1-_sm((x-49.4)/19.))                                                               # footway between the square and house 6 [O 226683523]
_PS=[(49.4,2.0),(58.9,2.0),(69.9,0.)]                                                                                    # way with steps to the east [O 1150470011/2]
def qf_paths(x):return _tb(_PS,x)
def qf_green(x,y):return max(0.,(2.55*(1-_sm((x-77.6)/26.)))*_sm((y+2.2)/4.4)*_sm((41.6-y)/4.2))                         # lawn east of the square, falls to the flat ground (inferred)
def qf_south(x,y):
    """south square (祖龙广场), its grass bank to the flat garden and to the west; the road along x 43..49 falls to the south"""
    a=2.6*max(0.,min(1.,(y+26.8)/6.3))
    if x<-1.4:a*=_sm((x+12.4)/11.)
    t=_sm((x-28.6)/14.6);return a+(qf_road(y)-a)*t
def qf_h(x,y):
    """level of the raised ground, None where the flat ground shows"""
    if 43.2<=x<=77.6 and 0<=y<=37.6:
        a,b=qf_road(y),_tb(_SQZ,y);return a+(b-a)*max(0.,min(1.,(x-49.4)/3.6))
    if 43.2<=x<=49.4 and -28<=y<=90:return qf_road(y)
    if 49.4<x<=51.4 and 41.4<=y<=90:return qf_road(y)*(1-(x-49.4)/2.)
    if 49.4<x<=72 and 37.6<y<=45.:
        z=qf_pathn(x);return z if y<=41.4 else z*(1-(y-41.4)/3.6)
    if 49.4<x<=69.9 and -9.8<=y<0:
        z=qf_paths(x);return z+(_tb(_SQZ,0)-z)*(y+2.4)/2.4 if y>-2.4 and x<59 else z if y>=-5.2 else z*(y+9.8)/4.6
    if 77.6<x<=103.6 and -2.2<=y<=41.6:z=qf_green(x,y);return z if z>.06 else None
    if 34.2<=x<43.2 and 34.1<=y<=90:return qf_road(y)
    if 49.4<x<=52 and -28<=y<-9.8:return qf_road(y)*(1-(x-49.4)/2.6)
    if -1.4<=x<=43.2 and -28<=y<=-3.3:return qf_south(x,y)
    if -12.1<=x<-1.4 and -13.<=y<=-3.6:return 2.6*(x+12.1)/10.7
    if -12.4<=x<-1.4 and -26.8<=y<-13.4:return qf_south(x,y)
    if 8.3<=x<=11.85 and -3.3<y<=2.9:return QF_FL
    return None
def WALK_Z(x,y):
    """for the people of the page: level of the ground at a world point or None"""
    return qf_h(*qfl(x,y))
# grass mound at the north [g08 g09 g12 g13], outline from [S]
QF_MOUND=[(15.6,70.8),(10.5,72.0),(5.4,73.3),(1.8,75.8),(.3,79.2),(.8,83.),(3.8,87.2),(9.5,92.6),(16.,98.4),(22.5,103.6),(26.8,106.1),(30.4,106.7),(33.6,105.2),(35.6,101.4),(36.6,96.),(36.9,88.6)]
def qf_mwall(k,n=len(QF_MOUND)):
    """top of the block wall: .85 along the street, in steps up to 3.5 on the service road [g10]"""
    y=QF_MOUND[k][1];return .85 if k<12 else _tb([(88.6,3.55),(96.,2.45),(101.4,1.45),(106.,.9)],y)
QF_MSTAIR=[(26.6,103.)]
def qf_mz(x,y):
    """level on the mound (for its trees): rises from the wall to 3.6 m at the tip [g53]"""
    d=min(_m.hypot(x-(a[0]+(b[0]-a[0])*t/8),y-(a[1]+(b[1]-a[1])*t/8)) for a,b in zip(QF_MOUND,QF_MOUND[1:]) for t in range(9));w=max(.75,min(3.6,.75+(y-70.8)*.28));return .72+(w-.72)*_sm(d/9.5)
# block walls of the west side [g46 g07, ref/bld_student/清芬園.jpg]
QF_CURL=[(.0,65.6),(.1,69.2),(-1.4,70.9),(-4.6,71.7),(-8.,72.2),(-9.5,71.3),(-9.3,69.6),(-7.4,68.6)]
QF_WN=[(-14.8,32.9),(-14.6,30.6),(-13.3,29.7),(-10.4,30.4),(-7.7,31.1),(-6.2,30.9),(-4.6,29.8),(-1.,26.9),(-.05,26.9)]
QF_G1=[(-.05,19.1),(-2.8,19.0),(-4.6,17.0),(-6.,15.1),(-7.7,15.4),(-10.9,19.2),(-12.2,19.9),(-13.6,19.5),(-14.9,17.8),(-14.9,10.3),(-14.7,6.2),(-11.9,-3.4)]
QF_G2=[(-4.7,16.9),(-5.,14.4),(-6.6,12.8),(-9.,12.6),(-11.8,12.7),(-13.7,11.6),(-14.6,9.4)]
QF_G3=[(-.05,5.5),(-3.6,5.9),(-5.,7.),(-6.5,7.4),(-7.7,6.8),(-8.1,5.4),(-8.2,.2)]
# ---------------------------------------------------------------- trees (kind, x, y, height, ground z, evidence)
TREES_OUT=[_F2([(-17.5,-27.),(51.6,-28.),(51.6,-10.),(104.,-10.),(104.,42.),(72.,45.),(51.4,45.2),(51.4,92.),(42.,112.),(31.,113.),(22.,109.),(8.,99.),(-3.,88.),(-17.5,74.)])]
_QT=[('plane#1',32.5,-1.15,8.6,1.9,'g03'),('plane#1',35.3,-1.15,11.,1.9,'g03'),('plane#1',38.,-1.2,12.,1.9,'g03'),('plane#1',40.4,-1.1,16.5,1.9,'g03'),('plane#1',42.8,-1.2,11.,1.9,'g03'),('plane#1',45.6,-1.3,10.2,2.1,'g03'),('plane#1',47.9,-1.,11.2,2.1,'g03')]
_QT+=[('redpine#%d'%(i%3),x,y,h,round(qf_mz(x,y),2),'g08 g09 g10 g12') for i,(x,y,h) in enumerate([(9.6,82.6,5.2),(14.6,84.4,5.),(6.4,80.2,5.4),(17.6,91.4,8.8),(23.6,97.4,8.6),(28.6,101.2,8.4),(31.4,97.4,8.8),(35.1,97.,7.6),(20.4,94.2,9.4)])]
_QT+=[('lilac',14.,77.6,2.2,round(qf_mz(14.,77.6),2),'g12'),('lilac',17.2,82.8,2.,round(qf_mz(17.2,82.8),2),'g12'),('shrub_ball',11.6,79.2,1.5,round(qf_mz(11.6,79.2),2),'g12'),('lilac',33.6,99.6,2.,round(qf_mz(33.6,99.6),2),'g10')]
_QT+=[('ash#1',-13.6,y,6.2+.3*(i%3),.02,'g06 g46') for i,y in enumerate((62.5,57.,51.5,45.9,40.3))]                         # five staked trees in square pits
_QT+=[('ash#1',-6.6,70.4,6.2,.6,'g46'),('juniper',-3.4,10.3,6.4,1.5,'g07 g02'),('juniper',-5.8,13.6,5.,1.,'g07'),('crabapple',-10.6,16.4,4.4,1.,'photo 2020'),('lilac',-2.3,16.4,3.2,1.,'photo 2020'),('lilac',-12.8,13.4,2.6,1.,'photo 2020'),('crabapple',-10.8,7.4,4.8,1.6,'g07'),('lilac',-12.6,2.2,2.6,1.6,'g02'),('crabapple',-2.8,2.4,4.6,2.2,'g17'),('crabapple',4.6,-1.7,4.4,2.62,'g17'),
  ('shrub_ball',-9.6,1.2,1.1,1.6,'g02'),('shrub_ball',-6.2,-1.6,1.,1.7,'g02'),('shrub_ball',7.4,-1.4,1.2,2.62,'g17'),('shrub_ball',-6.4,3.4,1.1,2.2,'g02'),('shrub_ball',-11.,4.6,1.1,1.6,'g02')]
_QT+=[('lilac',x,y,1.5+.3*(i%2),z,'g02') for i,(x,y,z) in enumerate([(-9.8,-.6,1.24),(-10.6,3.2,1.24),(-6.8,1.6,2.),(-4.6,.2,2.),(-7.2,-2.4,2.)])]+[('poplar',51.6,72.,19.,.4,'g10')]+[('forsythia',x,y,1.5,z,'photo 2020') for x,y,z in((-3.,17.6,.86),(-9.4,16.2,.86),(-13.4,16.4,.86),(-8.6,31.9,.78),(-4.4,31.6,.78),(-12.6,31.8,.78),(-1.6,30.6,.78))]
_QT+=[('shrub_ball',x,y,h,z,'g02 g17') for x,y,h,z in((-3.,4.2,1.,2.),(-1.4,.4,.9,2.),(-5.4,10.6,1.,1.24),(-8.8,10.8,.9,1.24),(-12.8,8.6,1.,1.24),(2.2,-1.2,.9,2.6),(-10.4,-4.9,.8,.8),(-7.8,-4.9,.8,1.45),(-5.1,-4.9,.8,2.1))]
_QT+=[('ginkgo#%d'%(i%2),x,43.2,9.+(i%3),round(qf_pathn(x)*.5,2),'g46') for i,x in enumerate((56.,62.5,69.,75.5,82.))]+[('ash' if i%2 else 'sophora',x,y,9.5+(i%3),round(qf_green(x,y),2),'g46 S') for i,(x,y) in enumerate([(79.4,33.2),(79.2,28.6),(79.2,17.2),(79.,9.2),(83.5,31.),(88.,33.6),(93.5,31.4),(99.,33.),(84.,4.2),(89.,3.8),(94.5,4.4),(100.,4.),(97.,24.),(92.,21.)])]
_QT+=[('ash',x,-7.6,8.5+(i%3),round(max(.03,qf_paths(x)*.48),2),'g46') for i,x in enumerate((75.6,80.6,85.8,91.))]
TREES_IN_H=[(k,*qfw(x,y),h,z) for k,x,y,h,z,_ in _QT]
# ---------------------------------------------------------------- what stops a walker (instead of the OSM ring)
SOLIDS_FOR=544328791
SOLIDS=[_F2(q) for q in ([(0,0),(8.3,0),(8.3,2.9),(11.85,2.9),(11.85,.9),(28.6,.9),(28.6,4.1),(43.15,4.1),(43.15,34.1),(38.8,34.1),(38.8,46.5),(37.2,46.5),(37.2,65.9),(34.2,65.9),*_t[:-1],(31.31,91.85),(16.3,71.5),(17.3,70.8),(13.93,63.48),(8.5,63.48),(8.5,65.2),(0,65.2)],
  _qb(11.9,19.,-3.3,-2.1),_qb(27.6,28.6,-3.3,-2.1),_qb(42.75,43.05,51.8,81.7),_qb(34.2,41.5,81.7,87.6),QF_EXA,QF_EXB,_qb(53.,77.6,37.6,37.95),_qb(59.,77.6,-2.55,-2.2))]
# ---------------------------------------------------------------- props
PROPS_OUT=[_F2([(-15.6,-22.),(50.4,-27.),(50.4,-6.),(104.,-9.8),(104.,41.4),(51.4,45.),(51.4,90.),(43.,90.),(37.4,106.),(31.,107.4),(24.,104.8),(8.,92.6),(-1.,84.),(-2.,75.),(-15.6,69.)])]
import random as _r
_qr=_r.Random(23);_QBK=('bike_city_blue','bike_city_navy','bike_city_red','bike_city_turquoise','bike_stepthru_white','bike_stepthru_purple','bike_commuter_black','bike_commuter_black','bike_commuter_grey','bike_commuter_grey','bike_roadster_black','bike_mtb_black','bike_mtb_black','bike_mtb_blue','bike_mtb_red','bike_meituan_yellow','bike_meituan_yellow','bike_moped_black','bike_moped_white')
_QP=[]
def _qrow(x0,y0,x1,y1,rot,z=None,pitch=.62,gap=.15):
    n=int(_m.hypot(x1-x0,y1-y0)/pitch)
    for i in range(n):
        if _qr.random()<gap:continue
        t=(i+.5)/n;x,y=x0+(x1-x0)*t+_qr.uniform(-.08,.08),y0+(y1-y0)*t+_qr.uniform(-.08,.08);_QP.append((_qr.choice(_QBK),x,y,(qf_h(x,y) or 0.) if z is None else z,rot+Q_A+_qr.uniform(-9,9),1.))
_qrow(-1.75,64.,-1.75,37.,90,0.,gap=.35);_qrow(-9.6,61.,-9.6,36.,90,0.,gap=.12);_qrow(-11.7,61.,-11.7,36.,-90,0.,gap=.12)        # west square [g06], full rows [g11]
_qrow(-1.2,74.6,-9.6,74.4,0,0.,gap=.12)                                                                                          # before the mound and the curl [g11]
_qrow(41.6,58.,41.6,80.,90,None,gap=.2);_qrow(36.4,68.,36.4,80.,90,None,gap=.3)                                                  # under the glass roof [g10]
_qrow(75.8,10.5,75.8,28.,90,None,gap=.3)
QF_POSTS=[(-15.4,72.4),(-13.,74.),(-10.6,75.6),(-8.2,77.2),(-5.8,78.8),(-3.4,80.4),(-1.,82.)]                                       # yellow and black posts along 至善路 [g12], built by b_qingfen.py
_QP+=[('lamp_crook',50.2,54.,qf_road(54),90.,1.),('lamp_crook',50.2,80.,qf_road(80),90.,1.),('lamp_crook',-16.2,24.,0.,0.,1.),('lamp_crook',-16.2,48.,0.,0.,1.),('lamp_crook',52.4,24.,2.6,90.,1.),('lamp_crook',74.,20.,2.6,-90.,1.)]          # [g07 g10]
_ql=[(9,2.),(17,14.),(12,8.)]
PROPS_IN=[(a,*qfw(x,y),round(z,3),round(r,1),s) for a,x,y,z,r,s in _QP]
# ---------------------------------------------------------------- flat ground
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _FP
    from shapely.ops import unary_union as _FU
    def _qingfen():
        p=lambda L:_FP(_F2(L)).buffer(0);r=Q_A
        put('floor',p(QF_FP),'g_concrete_smooth',-.012)
        put('plant',p(QF_MOUND+[(34.2,88.6),(34.2,70.),(20.,70.)]),'g_soil',.03,r)                                                # hidden under the mound
        for q in(QF_G1+[(-.05,-3.4)],[*QF_CURL,(-3.,66.5),(-.05,65.6)]):put('plant',p(q),'g_soil',.03,r)
        g=[_qb(-14.3,-12.9,y-.7,y+.7) for y in(62.5,57.,51.5,45.9,40.3)]
        for q in g:put('pit',p(q),'g_soil',LEVEL['pit'],r)
        # hidden under the raised squares, roads and banks: one plain surface, so that no old path, kerb or lawn shows through
        put('walk',p([(-13.,-3.4),(-1.,-3.4),(8.,2.9),(51.4,34.),(51.4,90.),(34.2,90.),(34.2,70.),(28.,-3.),(28.,-3.4),(50.5,-3.4),(50.5,-26.),(-1.4,-26.),(-13.,-26.)]),'g_brick_grey',-.02,r)
        put('walk',p(_qb(43.2,77.6,-9.8,45.)),'g_brick_grey',-.02,r);put('plant',p(_qb(77.6,103.6,-2.2,41.6)),'g_soil',.03,r)
        # west square and forecourt: grey setts with white parking lines [g06 g07], north square the same [g12]
        W=p([(-16.6,-3.4),(-.01,-3.4),(-.01,65.2),(15.6,70.9),(5.,73.4),(.2,79.2),(.8,83.4),(-3.4,82.6),(-8.,79.6),(-12.,77.),(-16.6,74.2)])
        put('walk',W,'g_qf_sett',0.,r)
        for x in(-8.6,-12.8):mark('g_paint_white',.004,p(_qb(x-.05,x+.05,36.,62.)).difference(_FU([p(q) for q in g])))
    PATCH.append(_qingfen)
