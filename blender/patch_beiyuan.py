"""北园教工食堂: street forecourt with parked cars, pavement with trees, porch court. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_R), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS).
Frame of b_beiyuan.py: origin (-473.4,912.0), turned 4.6 deg, u east, v north.  Evidence (research/b_beiyuan.md): [V] street views of January 2023, cameras solved; tree places are the sight lines cut with the line of the trunks (about 1 m); [P] porch photo; [S] satellite; inf = inferred."""
import math as _by_m
_BY_A=_by_m.radians(4.6)
def byw(u,v):return (round(-473.4+u*_by_m.cos(_BY_A)-v*_by_m.sin(_BY_A),3),round(912.0+u*_by_m.sin(_BY_A)+v*_by_m.cos(_BY_A),3))
_by_L=lambda L:[byw(*p) for p in L]
_by_b=lambda a,c,e,g:[(a,e),(c,e),(c,g),(a,g)]
BY_WALLS=[(1.,.75),(5.2,-2.7),(5.2,-13.6),(14.6,-13.6),(14.6,-9.1),(22.6,-9.1),(20.2,8.3),(18.6,8.3),(18.6,15.),(12.2,15.2),(1.,15.2)]
BY_PORCH=[_by_b(6.7,11.4,-16.1,-13.6),_by_b(6.55,10.1,-18.05,-16.),_by_b(10.1,11.5,-22.3,-13.6)]
_by_step=[(-.85,-.35),(4.35,-4.55),(5.3,-3.6),(5.25,-2.65),(1.,.8)]                                     # black steps before the diagonal entrance
_by_T=[('robinia#%d'%(i%2),-5.,v,h,.0,None,'V') for i,(v,h) in enumerate(((-19.2,7.5),(-12.9,8.),(-6.85,7.),(-.56,6.6),(5.4,7.2),(11.2,6.6),(17.2,7.4)))]
_by_T+=[('juniper#0',13.1,-15.4,7.,.05,None,'P'),('juniper#1',14.9,-16.6,6.4,.05,None,'V'),('ash#0',13.9,-17.8,9.5,.05,None,'P'),('sophora#1',17.4,-15.8,9.,.05,None,'S'),('goldenrain#0',16.2,-24.,8.,.05,None,'S'),('elm#0',4.6,19.6,9.,.05,None,'V'),('elm#1',9.6,18.8,8.,.05,None,'V'),('lilac#0',2.6,17.6,3.,.05,None,'V'),('lilac#1',14.8,18.4,3.,.05,None,'S')]
_by_T+=[('hedge_juniper#1',-11.5,-29.+2.1*i,.7,.05,round(90+4.6),'V') if i%8<4 else ('juniper_low#%d'%(i%2),-11.4,-29.+2.1*i,(1.05,.9,1.2)[i%3],.05,(i*67)%360,'V') for i in range(25) if i%8!=4]      # low clipped hedge in turn with loose junipers
TREES_OUT=[_by_L(_by_b(-21.,23.5,-30.5,16.)),_by_L(_by_b(-13.,16.,15.,23.5))]
TREES_IN_R=[(k,*byw(u,v),h,z,r) for k,u,v,h,z,r,_ in _by_T]
TREES_IN_H=[t[:5] for t in TREES_IN_R]
PROPS_OUT=[_by_L(_by_b(-13.,24.,-30.,24.))]
# parked cars and two wheelers as in the street views
PROPS_IN=[(k,*byw(u,v),0.,round((a+4.6)%360,1),1.) for k,u,v,a in(('car_sedan_black',-1.2,11.2,172.),('car_suv_black',-1.2,5.0,176.),('car_sedan_white',-1.3,-.6,170.),('car_sedan_white',.2,-10.4,184.),('car_sedan_black',2.6,-7.2,178.),('bike_moped_black',4.2,-4.6,40.),('bike_commuter_black',3.6,-5.3,30.),
  ('bike_qingju_green',-4.1,-16.2,10.),('bike_qingju_green',-4.1,-16.9,6.),('bike_qingju_green',-4.1,-17.6,14.))]
_by_q=lambda u,v,r=.25:_by_b(u-r,u+r,v-r,v+r)
SOLIDS_FOR=451304710
SOLIDS=[_by_L(q) for q in[BY_WALLS,BY_PORCH[0],_by_b(.75,5.3,-14.1,-13.8),_by_b(.75,1.05,-31.,-13.8),_by_b(.95,1.25,15.,23.5),_by_b(-.95,.25,6.9,8.6),_by_b(1.5,3.1,-13.3,-12.1),_by_q(-5.,-4.5)]]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _BY_P
    from shapely.ops import unary_union as _BY_U
    _by_p=lambda L:_BY_P(_by_L(L)).buffer(0)
    _by_old=_BY_P(next(b['outer'][0] for b in C['buildings'] if b['id']==451304710)).buffer(0);_by_new=_BY_U([_by_p(BY_WALLS),_by_p(_by_step),*[_by_p(q) for q in BY_PORCH]])
    bld=bld.difference(_by_old.buffer(.02)).union(_by_new)
    def _beiyuan():
        r=4.6
        # yard inside the street wall [P]: grey paving left of the porch, old asphalt before the steps, planting right of the ramp
        put('cover',_by_p([(12.5,-30.),(23.4,-27.),(23.2,-9.4),(14.8,-9.4),(14.8,-13.8),(12.5,-13.8)]),'g_lawn_dry',.05,r);put('cover',_by_p(_by_b(1.4,20.,15.4,23.)),'g_lawn_dry',.05,r)
        put('walk',_by_p(_by_b(6.2,12.5,-28.,-13.7)),'g_asphalt_old',0.,r);put('walk',_by_p(_by_b(1.05,6.2,-28.,-13.8)),'g_brick_grey',0.,r)
        # street side [V]: parking on grey brick, pavement of small slabs with an ochre edge, cycle lane, planted strip, carriageway
        put('walk',_by_p([(-2.2,-30.),(.8,-30.),(.8,-13.7),(5.3,-13.7),(5.3,-2.6),(1.05,.9),(1.05,23.),(-2.2,23.)]),'g_brick_dark',0.,r)
        put('walk',_by_p(_by_b(-6.05,-2.2,-30.,23.)),'g_brick_grey',0.,r);put('walk',_by_p(_by_b(-6.4,-6.05,-30.,23.)),'g_brick_red',0.,r)
        put('asphalt',_by_p(_by_b(-10.4,-6.4,-30.,23.)),'g_asphalt',-.012,r);put('cover',_by_p(_by_b(-12.6,-10.4,-30.,23.)),'g_soil',.05,r);put('asphalt',_by_p(_by_b(-20.,-12.6,-30.,23.)),'g_asphalt',-.012,r)
        put('walk',_by_old.buffer(.05).difference(_by_new),'g_concrete',0.,r)
    PATCH.append(_beiyuan)
