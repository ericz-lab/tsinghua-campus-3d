"""芝兰园 and 玉树园: position, outline and the ground, trees and props round them. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS; those of 玉树园
in patch_yushu.py, one building per file).  Local frame of b_zhilan_yushu.py: origin = outer corner of the tip column, u east, v north, turned 2.8 deg.  Letters in the lists = photo that shows it (research/b_zhilan_yushu.md); inf = inferred."""
import math as _m
_zyP=dict(yushu=(622.3,890.7),zhilan=(760.8,729.1));_ZA=_m.radians(2.8)
def zyw(k,u,v):a,c=_zyP[k];return (round(a+u*_m.cos(_ZA)-v*_m.sin(_ZA),3),round(c+u*_m.sin(_ZA)+v*_m.cos(_ZA),3))
_zL=lambda k,L:[zyw(k,*p) for p in L]
_zh=_m.hypot(9.7,13.9);_zpt=lambda t,o:(round(-9.7/_zh*t-13.9/_zh*o,3),round(13.9/_zh*t-9.7/_zh*o,3))                     # t along the slanted beam, o outwards
ZY_FP=[(6.2,0),(18.2,0),(24.2,-7.4),(30.,-7.4),(34.4,-12.5),(48.2,-12.5),(48.2,-6.5),(69.5,-6.5),(54.,13.9),(6.2,13.9)]     # walls: satellite, corner checked on 10 photos; the OSM rings stand 3-4 m too far east
_zter=dict(yushu=[(-8.1,15.2),(-8.1,11.2),_zpt(12.,.25),_zpt(.9,.25),(-.35,-.35),(6.2,-.35),(6.2,15.2)],zhilan=[(-5.,14.55),(-6.6,13.),(-6.5,12.4),_zpt(11.3,.25),_zpt(.9,.25),(-.35,-.35),(6.2,-.35),(6.2,14.55)])
_zapron=[_zpt(12.6,.3),_zpt(12.6,2.2),_zpt(4.6,2.2),(-4.9,-3.2),(-2.6,-4.6),(1.6,-4.8),(4.2,-7.9),(7.,-7.9),(7.,-.05),(-.3,-.3)]                    # paving before the steps, round the tip column and to the ramp [F H I J]
ZY_PATH=[(-3.9,2.6),(-6.6,1.7),(-8.5,.95),(-12.9,-.8),(-17.6,-2.1),(-23.5,-3.6),(-23.5,.4),(-17.3,1.7),(-13.2,3.4),(-10.4,5.0),(-7.4,7.6)]    # way of 芝兰园 to 明德路, 3.7 m wide with stone kerbs [A C D E]
ZY_WALK=[(743.65,712.),(750.4,712.),(741.65,723.46),(735.9,731.),(726.5,731.)]                                           # world: paved strip beside 明德路 with its kerb [C E]; its ends to the north and south inf
# ------------------------------------------------------------------ trees: kind, u, v, height, ground, photo
TREES_OUT=[_zL('yushu',[(-14.5,-13.),(-14.5,1.),(-9.,13.5),(5.,16.),(6.5,16.),(6.5,-.1),(18.2,-.1),(24.2,-7.6),(24.2,-13.),(5.,-16.5)]),_zL('yushu',ZY_FP),_zL('zhilan',[(-22.3,-8.),(-18.,-15.),(-12.,-15.5),(5.,-16.),(22.,-13.),(24.2,-7.6),(18.2,-.1),(6.5,-.1),(6.5,14.6),(-7.,14.6),(-12.,10.5),(-19.5,8.)]),_zL('zhilan',ZY_FP)]
_ZT=dict(yushu=[('goldenrain#0',-8.9,-3.,8.,.05,'F H'),('goldenrain#1',-4.9,2.6,6.6,.05,'H'),('goldenrain#1',.1,-7.2,7.6,.05,'J'),('ash#0',-11.8,-8.8,11.5,.05,'H'),('crabapple#0',-9.4,-5.8,2.8,.05,'J'),('shrub_ball',-6.3,-12.4,1.35,.05,'J'),
    ('lilac',-1.2,-9.8,2.4,.05,'J'),('crabapple#0',9.6,-4.6,4.6,.05,'J'),('lilac',12.6,-3.6,3.2,.05,'I J'),('lilac',17.,-6.6,3.4,.05,'I'),('crabapple#1',20.4,-11.4,4.8,.05,'inf'),('lilac',9.2,-10.4,2.8,.05,'inf')],
  zhilan=[('goldenrain#0',-12.6,6.2,8.8,.05,'A C D'),('goldenrain#1',-17.,8.6,8.4,.05,'A E'),('plane#0',-17.9,-9.6,14.5,.05,'C E'),('plane#1',-9.6,-14.4,13.5,.05,'B E'),('crabapple#0',10.8,-3.2,4.6,.05,'A D'),('crabapple#1',14.4,-5.6,5.,.05,'A D'),('lilac',12.4,-8.2,3.2,.05,'A D'),('lilac',18.6,-8.6,3.4,.05,'D'),
    ('ash#0',21.4,-11.8,8.,.05,'D'),('lilac',9.4,-6.6,2.6,.05,'D')])
TREES_IN_H=[(k,*zyw(n,u,v),h,z) for n in _ZT for k,u,v,h,z,_ in _ZT[n]]
# ------------------------------------------------------------------ props: a bin on the ramp, bicycles that would stand inside the rear wing, a made-up signpost beside the real board
PROPS_OUT=[_zL('yushu',_zter['yushu']),_zL('zhilan',_zter['zhilan']),_zL('yushu',[(30.,-15.),(40.,-15.),(40.,-7.),(30.,-7.)]),_zL('yushu',[(4.4,-8.),(7.6,-8.),(7.6,-.1),(4.4,-.1)]),_zL('zhilan',[(34.,-13.4),(54.,-13.4),(54.,-6.6),(34.,-6.6)]),_zL('zhilan',[(-19.,-7.),(-13.,-7.),(-13.,-1.),(-19.,-1.)])]
_ZB=('bike_city_blue','bike_city_navy','bike_commuter_black','bike_hello_blue','bike_mtb_black','bike_stepthru_white','bike_city_blue','bike_moped_navy','bike_roadster_black','bike_meituan_yellow')
PROPS_IN=[('bin_twin',*zyw('yushu',-4.6,10.3),.5,57.,1.)]+[(a,*zyw('zhilan',50.2+.7*i,-7.7),0.,182.+((i*37)%11-5),1.) for i,a in enumerate(_ZB)]+[(a,*zyw('yushu',36.6+.7*i,-13.7),0.,182.+((i*41)%11-5),1.) for i,a in enumerate(_ZB[2:8])]
# ------------------------------------------------------------------ what stops a walker: walls, columns, glass stair, porch, posts; the terrace is open
_zbx=lambda a,c,e,g:[(a,e),(c,e),(c,g),(a,g)]
def zy_solids(k):
    q=lambda p,r=.45:_zbx(p[0]-r,p[0]+r,p[1]-r,p[1]+r)
    S=[ZY_FP,[(-6.6,13.),(-6.1,11.9),(-5.,11.4),(0.,11.4),(1.1,11.9),(1.55,12.95),(1.1,14.),(0.,14.5),(-5.,14.5),(-6.1,14.)],q((-5.9,9.2)),q((-9.3,13.6)),_zbx(2.2,3.7,-4.9,-4.6),_zbx(2.2,3.7,-13.8,-13.4),_zbx(4.6,4.75,-6.9,-.3)]
    return S+([_zbx(2.4,6.2,2.6,7.3),[(0,0),(.8,0),(.2,.9),(-.6,.9)]] if k=='yushu' else [[_zpt(6.1,-1.6),_zpt(2.72,-.7),_zpt(1.25,.16),(0,-.2),(.8,-.24),(2.4,2.6),(6.2,2.6),(6.2,7.33),(1.75,7.33),_zpt(8.9,.16)],_zbx(-13.6,-11.4,-5.6,-3.4),_zbx(-14.9,-13.1,-3.8,-2.6),_zbx(-13.1,-12.9,-8.9,-7.1),_zbx(-16.9,-16.3,-6.5,-5.9)])
SOLIDS_FOR=226936599
SOLIDS=[_zL('zhilan',s) for s in zy_solids('zhilan')]
# ------------------------------------------------------------------ flat ground
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _FP
    from shapely.ops import unary_union as _FU
    _zold={k:_FP(next(b['outer'][0] for b in C['buildings'] if b['id']==i)).buffer(0) for k,i in(('yushu',226936600),('zhilan',226936599))}
    bld=bld.difference(_FU([g.buffer(.02) for g in _zold.values()])).union(_FU([_FP(_zL(k,L)).buffer(0) for k in _zold for L in(ZY_FP,_zter[k])]))      # the real walls and terraces instead of the OSM rings, for everything that is laid afterwards
    def _zhilan_yushu():
        for k,i in(('yushu',226936600),('zhilan',226936599)):
            p=lambda L,k=k:_FP(_zL(k,L)).buffer(0);r=2.8;old=_zold[k]
            if k=='zhilan':put('pit',p([(-18.6,-10.3),(-17.2,-10.3),(-17.2,-8.9),(-18.6,-8.9)]),'g_soil',LEVEL['pit'],r);put('walk',_FP(ZY_WALK),'g_brick_grey',0.,-50)
            W=p(_zapron).union(p(ZY_PATH) if k=='zhilan' else _FP()).difference(p([(-4.,14.),(60.,14.),(60.,.0),(7.,.0),(5.,1.)]))
            put('walk',W,'g_brick_grey',0.,r)
            # where the wrong outline stood: paving continues to the east and south-east walls, lawn elsewhere
            put('walk',old.union(p([(47.,-13.),(75.,-13.),(75.,-6.),(47.,-6.)]).intersection(old.buffer(1.6))).intersection(p([(48.2,-20.),(90.,-20.),(90.,20.),(54.,20.)])),'g_permeable',0.,A0)
            put('cover',old.buffer(1.4).intersection(p([(-20.,-20.),(48.,-20.),(48.,20.),(-20.,20.)])).union(p([(5.,-10.),(13.5,-10.),(13.5,0),(5.,0)])),'g_lawn',.05,A0)
    PATCH.append(_zhilan_yushu)
