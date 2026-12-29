"""观畴园 (万人食堂): forecourt, hedged lawns, trees, bicycles and what stops a walker. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_R), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS).
Frame of b_guanchou.py: origin (-185.6,349.4), u east along the south wall, v north, turned 3.83 deg.  Evidence (research/b_guanchou.md): [C] Commons photo, [Z] web_zhihu_south_east.jpg, [N] sv13_e376 (camera solved for all three,
ground points projected back, checked by triangulation between C Z N and sv13_e344, e353: steps and terrace good to .3 m), [E] sv13_e297, [W] sv13_w325..w366, [S] satellite; inf = inferred."""
import math as _gc_m
_GC_A=_gc_m.radians(3.83)
def gcw(u,v):return (round(-185.6+u*_gc_m.cos(_GC_A)-v*_gc_m.sin(_GC_A),3),round(349.4+u*_gc_m.sin(_GC_A)+v*_gc_m.cos(_GC_A),3))
_gc_L=lambda L:[gcw(*p) for p in L]
_gc_b=lambda a,c,e,g:[(a,e),(c,e),(c,g),(a,g)]
GC_WALL=[(-32.2,-23.3),(32.1,-23.3),(32.1,-19.9),(38.6,-19.9),(38.6,-15.5),(33.5,-15.5),(33.5,-6.6),(34.5,-3.),(36.4,.5),(37.3,4.),(37.35,20.9),(38.6,20.9),(38.6,25.3),(32.1,25.3),(32.1,28.3),(-28.8,28.3),(-28.8,24.),(-33.2,24.),(-33.2,19.1),(-31.2,19.1),(-31.2,9.5),(-38.2,9.5),(-38.2,0.),(-31.2,0.),(-31.2,-17.2),(-32.8,-17.2),(-32.8,-18.1),(-32.2,-18.1)]      # walls and the lodge
_gc_foot=[GC_WALL,_gc_b(31.,43.91,-17.41,-.5),_gc_b(31.,45.4,-.5,14.5),_gc_b(31.,43.91,14.5,23.31),_gc_b(-21.,20.,-27.4,-23.),_gc_b(-36.1,-32.,-23.1,-10.96)]                                                        # terraces and steps built by b_guanchou.py
# ------------------------------------------------------------------ lawns with clipped hedges
GC_SE=[(40.2,-21.2),(50.2,-22.4),(50.2,-45.5),(29.2,-45.5),(29.2,-29.),(40.2,-29.)]                                      # beside the name pylon [C Z]
GC_NE=[(40.8,24.2),(49.6,24.2),(49.6,44.),(40.8,44.)]                                          # beside the north pylon [N S]
GC_S=[[(3.2,-29.6),(23.4,-29.6),(23.4,-45.5),(3.2,-45.5)],[(-24.4,-29.6),(-4.2,-29.6),(-4.2,-45.5),(-24.4,-45.5)]]      # before the terrace [E S]
GC_NN=[(-28.,28.6),(31.8,28.6),(31.8,30.6),(-28.,30.6)]                                        # shrub strip along the north wall [sv13_ne392]
_gc_T=[]
def _gc_hedge(P,h=.85,k='hedge_box'):
    for (a,b),(c,d) in zip(P,P[1:]):
        L=_gc_m.hypot(c-a,d-b);n=max(1,round(L/2.05));t=_gc_m.degrees(_gc_m.atan2(d-b,c-a))+3.83
        for i in range(n):f=(i+.5)/n;_gc_T.append((k,a+(c-a)*f,b+(d-b)*f,h,.05,round(t%360,1),'hedge'))
_gc_hedge([(40.7,-21.8),(49.6,-22.95),(49.6,-44.6)],.95);_gc_hedge([(40.7,-23.6),(40.7,-28.4)],.9);_gc_hedge([(39.6,-29.5),(29.8,-29.5)],.9);_gc_hedge([(29.8,-45.),(48.6,-45.)],.8)            # [C Z E]
_gc_hedge([(47.4,24.9),(41.4,24.9)],.9);_gc_hedge([(49.,26.4),(49.,43.6)],.8)                                  # [N]
for _gc_s in(1,-1):_gc_hedge([(-.5+_gc_s*23.4,-45.),(-.5+_gc_s*4.2,-45.)],.8);_gc_hedge([(-.5+_gc_s*4.2,-43.4),(-.5+_gc_s*4.2,-30.4)],.75)      # [E]; west half inf
_gc_T+=[('peach#0',4.6,-31.8,4.2,.05,None,'E'),('peach#1',9.4,-32.4,4.,.05,None,'E'),('peach#0',14.2,-31.8,4.1,.05,None,'E'),('peach#1',-5.4,-32.2,4.,.05,None,'E'),('peach#0',-10.6,-31.8,4.2,.05,None,'inf'),('peach#1',-16.,-32.4,4.1,.05,None,'inf'),
  ('maple#0',38.,-26.6,5.4,.0,None,'Z'),('maple#1',33.4,-27.,5.,.0,None,'Z'),('redpine#1',22.,-40.5,8.,.05,None,'E S'),('redpine#1',17.,-42.4,7.5,.05,None,'E'),
  ('shrub_ball',44.6,-26.2,1.3,.05,None,'Z'),('shrub_ball',45.8,-31.4,1.2,.05,None,'E'),('shrub_ball',33.,-35.4,1.2,.05,None,'E'),('shrub_ball',38.4,-38.,1.3,.05,None,'E'),('shrub_ball',35.2,-41.4,1.3,.05,None,'E'),('shrub_ball',42.,-41.2,1.2,.05,None,'E'),('shrub_ball',12.4,-39.6,1.1,.05,None,'E'),('shrub_ball',8.4,-41.6,1.1,.05,None,'E'),('shrub_ball',18.6,-37.4,1.1,.05,None,'E'),
  ('willow#0',46.6,-37.6,10.5,.05,None,'Z'),('sophora#1',45.6,34.5,11.,.05,None,'N S'),('lilac#0',42.8,28.,3.2,.05,None,'N ne392'),('lilac#1',43.4,31.4,2.8,.05,None,'N'),('lilac#0',34.6,29.8,3.4,.05,None,'ne392'),('lilac#1',29.,29.8,2.8,.05,None,'ne392'),('lilac#0',22.,29.8,3.2,.05,None,'ne392'),
  ('lilac#1',14.6,29.8,2.8,.05,None,'ne392'),('lilac#0',6.4,29.8,3.,.05,None,'inf'),('lilac#1',-2.6,29.8,2.8,.05,None,'inf'),('lilac#0',-12.4,29.8,3.,.05,None,'inf'),
  ('lilac#1',46.6,1.2,2.3,.05,None,'C Z: the leafy bush at the corner of the bed'),('rose',46.5,3.3,1.2,.05,None,'e353'),('rose',46.7,4.8,1.1,.05,None,'e353'),('lilac#0',46.5,6.9,1.9,.05,None,'C'),('rose',46.6,8.7,1.1,.05,None,'e353'),('lilac#1',46.6,10.8,2.1,.05,None,'Z'),('rose',46.5,12.7,1.1,.05,None,'e353'),
  ('juniper#1',47.4,-42.7,9.2,.05,None,'sv13_e312, S: dark evergreens at the corner'),('juniper#1',44.9,-42.3,8.4,.05,None,'E S'),('sophora#1',55.2,-46.4,12.5,.05,None,'E S')]
GC_BED=_gc_b(45.55,47.6,.2,13.9)                                                             # narrow bed before the wall of the terrace [S; much deeper in 2013: e353, N]
TREES_OUT=[_gc_L(q) for q in(GC_WALL,_gc_b(-45.9,-28.,-28.,28.6),_gc_b(28.,51.4,-46.,44.5),_gc_b(-34.,30.,-46.,-22.),_gc_b(-28.8,38.6,28.,31.2),_gc_b(33.5,38.,-51.5,-47.5),_gc_b(51.4,55.,-51.5,-47.8))]                              # the last two: an ash and a low sophora that stood in the view of the south front [E]
TREES_IN_R=[(k,*gcw(u,v),h,z,r) for k,u,v,h,z,r,_ in _gc_T]
TREES_IN_H=[t[:5] for t in TREES_IN_R]
# ------------------------------------------------------------------ props: rows of bicycles on the forecourt, at the north steps and at the west wall; lamps
import random as _gc_rm
_gc_r=_gc_rm.Random(33);_gc_B=('bike_city_blue','bike_city_navy','bike_city_red','bike_city_turquoise','bike_stepthru_white','bike_stepthru_purple','bike_stepthru_pink','bike_commuter_black','bike_commuter_black','bike_commuter_grey','bike_roadster_black','bike_mtb_black','bike_mtb_red','bike_moped_white','bike_moped_black','bike_moped_navy','bike_hello_blue')
PROPS_OUT=[_gc_L(_gc_b(-45.,32.,-29.5,30.8)),_gc_L(_gc_b(28.,51.3,-46.,44.5))]
PROPS_IN=[]
def _gc_row(u0,v0,u1,v1,gap=.12,pitch=.64,turn=0.):
    n=int(_gc_m.hypot(u1-u0,v1-v0)/pitch);t=_gc_m.degrees(_gc_m.atan2(v1-v0,u1-u0))+3.83+turn
    for i in range(n):
        if _gc_r.random()<gap:continue
        f=(i+.5)/n;x,y=gcw(u0+(u1-u0)*f+_gc_r.uniform(-.08,.08),v0+(v1-v0)*f+_gc_r.uniform(-.06,.06));PROPS_IN.append((_gc_r.choice(_gc_B),x,y,0.,round((t+_gc_r.uniform(-10,10))%360,1),1.))
_gc_row(45.75,-13.4,45.75,-1.,.15);_gc_row(48.3,-13.4,48.3,-1.,.2);_gc_row(45.75,15.1,45.75,22.2,.15);_gc_row(48.9,1.2,48.9,20.6,.22)      # marked places before the steps [C Z S]
_gc_row(37.6,-21.3,33.4,-21.3,.2);_gc_row(39.9,26.4,34.,26.4,.35)                                                              # beside the pylons [C Z]
_gc_row(-41.3,16.6,-41.3,26.6,.2)                                                                                            # at the yard wall [S]
PROPS_IN+=[('lamp_crook',*gcw(44.3,-18.8),0.,93.8,1.3),('lamp_crook',*gcw(48.1,24.6),0.,93.8,1.3),('lamp_lawn',*gcw(27.,-46.6),0.,0.,1.),('lamp_lawn',*gcw(-1.,-46.6),0.,0.,1.),('car_sedan_black',*gcw(-43.,-14.2),0.,93.8,1.)]
# ------------------------------------------------------------------ what stops a walker: walls, yard wall with its gates shut, planter, piers of the terrace
_gc_q=lambda u,v,r=.3:_gc_b(u-r,u+r,v-r,v+r)
SOLIDS_FOR=33432033
SOLIDS=[_gc_L(q) for q in([GC_WALL,_gc_b(-40.1,-39.6,-11.,28.),_gc_b(-40.1,-31.2,-11.,-10.6),_gc_b(45.,45.4,-.5,14.5),_gc_b(35.7,37.1,-9.1,-7.7)]+[_gc_q(-.5+x,-26.8) for x in(-18.6,-11.6,-4.,4.,11.6,18.6)]+
  [_gc_b(-.5+min(s*25.1,s*28.6),-.5+max(s*25.1,s*28.6),-33.5,-23.3) for s in(1,-1)])]
# ------------------------------------------------------------------ flat ground
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _GC_P
    from shapely.ops import unary_union as _GC_U
    _gc_p=lambda L:_GC_P(_gc_L(L)).buffer(0)
    _gc_old=_GC_P(next(b['outer'][0] for b in C['buildings'] if b['id']==33432033)).buffer(0);_gc_new=_GC_U([_gc_p(q) for q in _gc_foot])
    bld=bld.difference(_gc_old.buffer(.02)).union(_gc_new)
    def _guanchou():
        g,r='g_lawn',3.83
        for q in(GC_SE,GC_NE,*GC_S,GC_NN):put('cover',_gc_p(q),g,.05,r)
        # forecourt: grey brick with a grid of red bands [N C], white lines of the bicycle places [Z]
        F=_gc_p([(38.6,-21.),(51.3,-22.3),(51.3,24.2),(38.6,28.),(32.1,28.4),(32.1,-23.3),(38.6,-23.3)]).union(_gc_p(_gc_b(37.6,40.2,-29.,-20.))).union(_gc_p(_gc_b(31.8,40.8,24.,44.)))
        B=_GC_U([_gc_p(_gc_b(38.6,51.3,-20.4+1.55*k-.10,-20.4+1.55*k+.10)) for k in range(29)]+[_gc_p(_gc_b(u-.10,u+.10,-22.,24.2)) for u in(44.2,46.2,48.,49.6,51.1)])      # small grid, read off the rectified pictures N, e344, e353
        put('walk',_gc_p(_gc_b(51.25,55.2,16.,27.)),'g_brick_grey',0.,r)                                      # pavement runs through here, no lawn [N S]
        put('cover',_gc_p(GC_BED),'g_soil',.05,r);put('walk',B.intersection(F),'g_brick_red',0.,r);put('walk',F,'g_brick_walk',0.,r)
        H=lambda u,v0,v1:_gc_p(_gc_b(u-.05,u+.05,v0,v1));V=lambda v,u0,u1:_gc_p(_gc_b(u0,u1,v-.05,v+.05))
        mark('g_paint_white',.012,*[H(u,-13.8,-.7) for u in(44.6,46.95,49.6)],*[V(v,44.6,49.6) for v in(-13.8,-.7)],*[H(u,14.8,22.5) for u in(44.6,46.95)],*[V(v,44.6,46.95) for v in(14.8,22.5)],H(47.9,.9,20.9),H(50.1,.9,20.9),V(.9,47.9,50.1),V(20.9,47.9,50.1))
        # path across the lawn to the terrace, paving under the terrace and round the stairs [S]; red brick beside the south-east corner [S]
        put('walk',_gc_p(_gc_b(28.2,37.6,-29.,-23.3)),'g_brick_red',0.,r)
        put('walk',_gc_p(_gc_b(-4.2,3.2,-45.5,-27.)),'g_brick_red',0.,r);put('walk',_gc_p(_gc_b(-31.,29.2,-34.,-23.)),'g_brick_grey',0.,r);put('walk',_gc_p(_gc_b(-31.,40.2,-46.,-45.5)).union(_gc_p(_gc_b(-31.,-24.4,-46.,-23.))).union(_gc_p(_gc_b(23.4,29.2,-46.,-27.))),'g_brick_grey',0.,r)
        # service side: concrete slabs to the road, concrete in the yard [W]
        put('walk',_gc_p(_gc_b(-39.9,-24.,-10.8,28.3)),'g_concrete',0.,r);put('walk',_gc_p([(-45.6,-24.),(-31.,-24.),(-31.,-10.8),(-39.9,-10.8),(-39.9,28.3),(-45.6,28.3)]),'g_concrete_slab',0.,r)
        # where the old outline stood and nothing else came
        put('walk',_gc_old.difference(_gc_new),'g_brick_grey',0.,r)
    PATCH.append(_guanchou)
