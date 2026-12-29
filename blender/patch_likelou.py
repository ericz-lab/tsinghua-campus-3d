"""理科楼 court and 天文台 mound: paving, planting beds, hedges, trees, levels of the hill. Executed by lay_ground.py (HOLES, PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_R, HILL_Z), make_place.py (SOLIDS_ADD),
and imported by b_likelou.py, which builds what stands up: amphitheatre, kerbs, lamps, benches, planters, stairs and the hill mesh. Evidence and what is inferred: research/b_likelou.md.
Coordinates LK_* are in the frame of 理科楼 (origin (-421.5,152), turned 3.02 deg), OB_* in the frame of the tower (origin (-453.9,79), turned 3.5 deg), names ending in _W are world."""
import math as _lk9_m
LK_C=(-421.5,152.);_lk9_LA=_lk9_m.radians(3.019);OB_C=(-453.9,79.);_lk9_OA=_lk9_m.radians(3.5)
def lkw(x,y):return (round(LK_C[0]+x*_lk9_m.cos(_lk9_LA)-y*_lk9_m.sin(_lk9_LA),3),round(LK_C[1]+x*_lk9_m.sin(_lk9_LA)+y*_lk9_m.cos(_lk9_LA),3))
def obw(x,y):return (round(OB_C[0]+x*_lk9_m.cos(_lk9_OA)-y*_lk9_m.sin(_lk9_OA),3),round(OB_C[1]+x*_lk9_m.sin(_lk9_OA)+y*_lk9_m.cos(_lk9_OA),3))
def obl(x,y):x,y=x-OB_C[0],y-OB_C[1];return x*_lk9_m.cos(_lk9_OA)+y*_lk9_m.sin(_lk9_OA),-x*_lk9_m.sin(_lk9_OA)+y*_lk9_m.cos(_lk9_OA)
_lk9_LK=lambda L:[lkw(*p) for p in L];_lk9_lb=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
# ------------------------------------------------------------------ amphitheatre: tier lines, stage and corridors
LK_AX=8.6;LK_MX=7.8;LK_NE=51.6                                        # axis of the passage, axis of the amphitheatre (aerial and satellite: .8 m further west); north end of the terraces (satellite: terraces, side walls y 54, back wall y 56.5)
def lk_amp(k):
    """outline of tier k (0 = rim, 6 = lawn), from the NW end round the south to the NE end"""
    t=(0,5.0,6.6,8.2,9.8,11.4,13.)[k];w=26-t;y=15.2+t;c=12.2-t*.586;return [(LK_MX-w,LK_NE),(LK_MX-w,y+c),(LK_MX-w+c,y),(LK_MX+w-c,y),(LK_MX+w,y+c),(LK_MX+w,LK_NE)]
LK_SW=54.2;LK_BW=56.5;LK_CX=14.5;LK_SX=11.                  # outer face of the side walls, inner face of the back wall, half length of the back wall, half width of the stage recess
_lk9_r=lk_amp(0);LK_HOLE=[(_lk9_r[0][0],LK_SW)]+_lk9_r[1:5]+[(_lk9_r[5][0],LK_SW),(LK_MX+LK_CX,LK_SW),(LK_MX+LK_CX,LK_BW),(LK_MX-LK_CX,LK_BW),(LK_MX-LK_CX,LK_SW)]
# ------------------------------------------------------------------ planting beds along the arcades (front line of the arcade: x -27.8 / 45, y 6)
LK_BED=dict(e=[(41.7,17.),(44.9,17.),(44.9,53.5),(41.7,53.5)],w=[(-27.7,17.),(-24.5,17.),(-24.5,49.),(-27.7,49.)],se=[(18.,6.1),(36.2,6.1),(33.4,8.9),(18.,8.9)],sw=[(-19.,6.1),(-.8,6.1),(-.8,8.9),(-16.2,8.9)],
  n=[(-23.,62.5),(-4.,62.5),(-4.,64.4),(-23.,64.4)])
LK_COURT=[(-27.8,7.6),(-22.2,2.),(39.4,2.),(45.05,7.6),(45.05,62.4),(-27.8,62.4)]
# ------------------------------------------------------------------ south side: fan of crazy paving before the passage, path to the south, hedges
LK_FAN=[(-26.5,-15.3),(-.8,-15.3),(5.2,-21.6),(4.9,-100.),(11.3,-100.),(11.6,-21.6),(18.4,-15.3),(43.6,-15.3),(43.6,-13.),(17.3,-13.),(17.3,-7.4),(-.1,-7.4),(-.1,-13.),(-26.5,-13.)]
LK_BARB=(-25.2,-4.6,-19.,-17.4)                              # red barberry before the west pavilion [141]
# ------------------------------------------------------------------ hill of 天文台
OB_H=8.2;OB_ZD=4.0;OB_ZS=2.3;OB_Y0=-10.3;OB_L=-11.9;OB_YS=-15.6            # top, door threshold, foot of the steps; front of the door block, edge of the landing, end of the steps
_lk9_HC=(-457.5,75.);_lk9_HX,_lk9_HY=37.5,31.
def ob_edge(a):return 1+.035*_lk9_m.sin(3*a+1.)+.025*_lk9_m.sin(5*a+.4)             # uneven foot line
def ob_path(y):
    """level of the approach along the axis"""
    if y>=OB_L:return OB_ZD-.12
    if y>OB_YS:return OB_ZD+(OB_ZS-OB_ZD)*(y-OB_L)/(OB_YS-OB_L)-.42
    return max(0.,OB_ZS-.03+(y-OB_YS)*OB_ZS/19.5) if y<OB_YS-.4 else OB_ZS-.10
def HILL_Z(x,y,raw=False):
    """level of the hill at a world point; None outside its foot"""
    dx,dy=(x-_lk9_HC[0])/_lk9_HX,(y-_lk9_HC[1])/_lk9_HY;p=(abs(dx)**2.4+abs(dy)**2.4)**(1/2.4)/ob_edge(_lk9_m.atan2(dy,dx))
    if p>=1:return 0. if raw else None
    s=min(1,max(0,(p-.22)/.78));z=OB_H*(1-s*s*(3-2*s)*.55-s*.45);z+=.16*_lk9_m.sin(x*.41+y*.23)*_lk9_m.sin(y*.37-x*.11)*min(1,3*(1-p))*min(1,max(0,(p-.25)*4))
    u,v=obl(x,y);a=abs(u)
    if v<OB_L:c=ob_path(v)+max(0,a-(4.5 if v>OB_L-.6 else 1.8))*.46
    elif v<2:c=OB_ZD-.12+4.3*min(1,max(0,((a-3.15)+(v+9.75))/9.6))
    else:c=99
    return max(0.,min(z,c))
OB_STAIR=((3.3,-9.7),(8.1,-4.9))                         # centre line of the two flights beside the door block, foot and head
# ------------------------------------------------------------------ trees and hedges
def _lk9_run(p,q,n,k='hedge_box',h=.92,z=.42):
    """n hedge pieces end to end between two points"""
    a=_lk9_m.degrees(_lk9_m.atan2(q[1]-p[1],q[0]-p[0]));o=[]
    for i in range(n):t=(i+.5)/n;x,y=lkw(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t);o.append((k,x,y,h+.008*((i*7)%3-1),z,round(a+3.02,1)))
    return o
TREES_OUT=[_lk9_LK([(-31.,-9.),(48.,-9.),(48.,62.),(23.,62.),(23.,69.),(-12.,69.),(-12.,66.),(-31.,66.)]),_lk9_LK([(-27.,-24.),(44.,-24.),(44.,-9.6),(-27.,-9.6)]),[obw(-2.6,-34.),obw(2.6,-34.),obw(2.6,-16.),obw(-2.6,-16.)],[obw(-6.,-16.5),obw(6.,-16.5),obw(10.5,-10.),obw(10.5,-2.),obw(-10.5,-2.),obw(-10.5,-10.)],[obw(7.6*_lk9_m.cos(_lk9_m.pi*i/8),7.6*_lk9_m.sin(_lk9_m.pi*i/8)) for i in range(16)]]
TREES_IN_R=[]
def _lk9_rim():
    P=lk_amp(0)
    for j in range(5):
        p,q=P[j],P[j+1];L=_lk9_m.dist(p,q);ux,uy=(q[0]-p[0])/L,(q[1]-p[1])/L;s0,s1=(1.45 if j else .2),L-(1.45 if j<4 else .2);n=round((s1-s0)/2.02);off=.78;zz=.76 if j==0 else .42
        a=(p[0]+ux*s0-uy*off,p[1]+uy*s0+ux*off);b=(p[0]+ux*s1-uy*off,p[1]+uy*s1+ux*off);yield from _lk9_run(a,b,n,z=zz)
TREES_IN_R+=list(_lk9_rim())+_lk9_run((-22.6,63.4),(-4.4,63.4),9,h=.85,z=.1)
LK_BAY=[13.76+2.2+6.034*i for i in range(6)]                 # one ball, one bench, one yellow bush a bay [off_likelou]
for _i,_y in enumerate(LK_BAY):
    TREES_IN_R.append(('shrub_ball#0',*lkw(43.3,_y+2.7),1.55,.05,_i*57));TREES_IN_R.append(('forsythia#1',*lkw(43.4,_y+5.1),1.25,.05,_i*83))
    if _i<5:TREES_IN_R.append(('shrub_ball#1',*lkw(-26.1,_y+2.7),1.45,.05,_i*31));TREES_IN_R.append(('lilac#1',*lkw(-26.2,_y+5.2),1.8,.05,_i*71))
for _i,(_x,_y,_h) in enumerate([(19.8,7.4,2.1),(22.6,7.6,2.4),(25.4,7.4,2.3),(28.2,7.6,2.4),(31.,7.4,2.3),(33.4,7.1,2.),(-2.6,7.4,2.2),(-5.4,7.6,2.4),(-8.2,7.5,2.4),(-11.,7.5,2.4),(-13.8,7.4,2.3),(-16.2,7.1,2.)]):TREES_IN_R.append(('lilac#%d'%(_i%2),*lkw(_x,_y),_h,.05,_i*97))      # sorbaria before the south arcade [138 off_likelou]
for _i,_x in enumerate([-23.6,-18.9,-14.2,-9.5]):TREES_IN_R.append(('shrub_ball#0',*lkw(_x,-15.9),1.6,.05,_i*49))
for _i,_x in enumerate([23.,28.6,34.4,40.]):TREES_IN_R.append(('shrub_ball#0',*lkw(_x,-15.9),1.95,.05,_i*49))
for _i,(_x,_y,_h) in enumerate([(39.6,58.,10.5),(37.,55.6,9.),(41.9,55.2,9.5),(25.6,63.9,9.5),(29.8,63.3,11.),(34.,63.6,10.),(37.6,62.4,9.)]):TREES_IN_R.append(('juniper#%d'%(_i%3),*lkw(_x,_y),_h,.05,_i*140))     # dark junipers at the north-east corner [off_likelou, 全景圖]
_lk9_v=[(-30.,-19.,8.,'juniper#0'),(25.,-14.,9.,'juniper#0'),(28.,2.,8.,'arborvitae#0'),(-33.,8.,9.,'juniper#0'),(14.,-24.,8.,'redpine#1'),(-16.,-26.,9.,'redpine#0'),(-5.2,-17.2,8.5,'redpine#0'),(6.4,-18.4,8.,'redpine#2'),(10.5,-9.,8.5,'juniper#1'),(-10.8,-10.4,8.5,'juniper#0'),(-13.,-3.,8.,'arborvitae#0'),(12.6,-1.,8.5,'arborvitae#0')]
for _i,(_x,_y,_h,_k) in enumerate(_lk9_v):_q=obw(_x,_y);TREES_IN_R.append((_k,*_q,_h,HILL_Z(*_q,raw=True) or .05,_i*77))
PROPS_OUT=[_lk9_LK([(-31.,3.),(30.,3.),(30.,60.),(-31.,60.)]),_lk9_LK([(30.,8.),(48.,8.),(48.,63.),(30.,63.)]),_lk9_LK([(-27.,-16.5),(44.,-16.5),(44.,3.),(-27.,3.)])];PROPS_IN=[]      # no bicycles or cars in the beds, on the court or before the passage: none on the photos
SOLIDS_ADD=[[obw(-2.35,-10.3),obw(2.35,-10.3),obw(2.35,-4.),obw(-2.35,-4.)],_lk9_LK([(LK_MX-LK_CX,LK_BW),(LK_MX+LK_CX,LK_BW),(LK_MX+LK_CX,LK_BW+.7),(LK_MX-LK_CX,LK_BW+.7)])]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _lk9_LP,Point as _lk9_LPt
    _lk9_lp=lambda L:_lk9_LP(_lk9_LK(L)).buffer(0)
    HOLES[:]=[h_ for h_ in HOLES if not h_.contains(_lk9_LPt(*lkw(8.6,35.)))]+[_lk9_lp(LK_HOLE)]          # the amphitheatre reaches 54 m north, not 47
    def _likelou():
        r=3.02
        for k in LK_BED:put('cover',_lk9_lp(LK_BED[k]),'g_litter' if k!='n' else 'g_soil',.05,r)
        c=_lk9_lp(LK_COURT);ne=lambda *q:_lk9_lp(q)
        # diagonal squares before the two porches, straight ones along the three sides; the pattern follows the walk
        put('walk',c.intersection(ne((-27.8,27.),(-17.4,27.),(-4.6,14.6),(-6.,5.),(-22.,1.),(-27.8,7.))),'lk_paved',0.,r)
        put('walk',c.intersection(ne((45.05,27.),(34.6,27.),(21.8,14.6),(23.2,5.),(39.2,1.),(45.05,7.))),'lk_paved',0.,r)
        put('walk',c.intersection(ne((-9.,2.),(26.,2.),(26.,16.),(-9.,16.))),'lk_pave',0.,r+90)
        put('walk',c,'lk_pave',0.,r)
        put('walk',_lk9_lp([(-3.6,62.4),(23.4,62.4),(23.4,66.),(-3.6,66.)]),'g_granite',0.,r)                            # bare pavement towards the road, no lawn [off_likelou]
        put('walk',_lk9_lp([(LK_AX-8.75,-7.4),(LK_AX+8.75,-7.4),(LK_AX+8.75,3.),(LK_AX-8.75,3.)]),'lk_pave',0.,r+90)
        put('walk',_lk9_lp(LK_FAN),'lk_crazy',0.,r)
        for q in([(-26.5,-15.4),(4.9,-15.4),(4.9,-42.),(-12.,-39.5),(-26.5,-24.)],[(11.4,-15.4),(43.6,-15.4),(43.6,-22.),(31.,-30.),(26.,-45.),(11.4,-43.6)],[(-5.,-46.),(4.9,-46.),(4.9,-100.),(-5.,-100.)],[(11.4,-47.),(20.,-48.),(17.,-100.),(11.4,-100.)]):put('lawn2',_lk9_lp(q),'g_lawn',.05,r)
        put('cover',_lk9_lp([(-26.5,-9.6),(43.6,-9.6),(43.6,-13.1),(-26.5,-13.1)]),'g_litter',.05,r)
        h=_lk9_LP([(_lk9_HC[0]+_lk9_m.copysign(abs(_lk9_m.cos(a))**(2/2.4),_lk9_m.cos(a))*_lk9_HX*(ob_edge(a)-.03),_lk9_HC[1]+_lk9_m.copysign(abs(_lk9_m.sin(a))**(2/2.4),_lk9_m.sin(a))*_lk9_HY*(ob_edge(a)-.03)) for a in(2*_lk9_m.pi*i/72 for i in range(72))]).buffer(0)
        put('cover',h,'g_litter',0.,3.5)                                                                                 # hidden under the hill mesh
    PATCH.append(_likelou)
