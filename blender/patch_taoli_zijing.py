"""桃李园 and 紫荆园: beds, trees, props and flat ground round the two round canteens. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_R), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS; those of
紫荆园 in patch_zijingyuan.py, one building per file); b_taoli_zijing.py builds terrace, steps and raised lawns and takes the outlines of the lawns from here.
Local frames of b_taoli_zijing.py: origin = centre of the round front, front towards -y. Evidence (research/b_taoli_zijing.md): [A] 清華大學桃李園.jpg, [B] w_tl_refl.jpg, [C] Panoramagram 紫荆园 2010, [D] 清華大學紫荊園.jpg, [E] bi_90c731d4 aerial,
[S] satellite with the shade stretched; cameras of A, B, D solved from the tower joints (1.5-6 px); inf = inferred."""
import math as _m
_TZ=dict(tl=((139.6,806.),51.2),zj=((360.3,900.8),1.9))
def tzw(k,x,y):(cx,cy),A=_TZ[k];a=_m.radians(A);return (round(cx+x*_m.cos(a)-y*_m.sin(a),3),round(cy+x*_m.sin(a)+y*_m.cos(a),3))
def tzl(k,X,Y):(cx,cy),A=_TZ[k];a=_m.radians(A);X-=cx;Y-=cy;return (round(X*_m.cos(a)+Y*_m.sin(a),3),round(-X*_m.sin(a)+Y*_m.cos(a),3))
# raised lawns, first the outer edge with the black stone wall [A B C S], then (from TZ_K on) the side under the drum
TZ_BEDS=dict(tl=([(-4.9,-43.4),(-12.6,-43.4),tzl('tl',159.5,770.7),tzl('tl',150.,772.4),tzl('tl',139.,774.4),tzl('tl',128.,776.6),tzl('tl',118.5,779.2),(-26.,-9.),(-20.,-16.),(-8.2,-24.),(-8.2,-30.75),(-4.9,-30.75)],
      [(4.9,-43.4),(9.8,-43.4),tzl('tl',175.9,800.),tzl('tl',170.7,812.),tzl('tl',166.2,822.),tzl('tl',161.6,832.),(27.,-7.),(20.,-16.),(8.2,-24.),(8.2,-30.75),(4.9,-30.75)]),
  zj=([(-4.9,-46.6),(-15.8,-46.6),tzl('zj',336.6,867.8),tzl('zj',330.9,879.6),tzl('zj',327.3,890.),(-27.,-6.),(-20.,-16.),(-8.2,-24.),(-8.2,-30.75),(-4.9,-30.75)],
      [(4.9,-46.6),(13.6,-46.6),tzl('zj',377.4,863.),tzl('zj',381.,873.),tzl('zj',385.6,885.),tzl('zj',388.6,893.6),(27.5,-6.),(20.,-16.),(8.2,-24.),(8.2,-30.75),(4.9,-30.75)]))
TZ_K=dict(tl=(7,6),zj=(5,6))
# kerbed traffic island before each forecourt with two ginkgos and grass on it, hatched asphalt behind [F] tl2015_full, zj2015_full (Aug 2015, camera fixed by the lens and the steps), w_tl_2018, w_zj_2018; west end of the 紫荆园 one also on [S]
TZ_ISLE=dict(tl=[(-8.4,-53.6),(-5.6,-59.8),(5.6,-59.8),(7.6,-53.6)],zj=[(-7.9,-56.6),(-5.4,-62.6),(5.4,-62.6),(7.6,-56.6)])
_tzW=lambda k,L:[tzw(k,*p) for p in L]
# ------------------------------------------------------------------ trees: kind#variant, x, y, height, ground, turn or None, photo
_tzB=.6;_tzT=dict(tl=[('ginkgo#0',-3.8,-56.1,13.,.05,None,'A F'),('ginkgo#1',3.7,-55.5,12.5,.05,None,'A F'),('lilac',18.2,-27.8,2.8,_tzB,None,'B'),('lilac',21.,-24.4,2.6,_tzB,None,'A B'),('forsythia',15.8,-29.9,1.7,_tzB,None,'B'),('lilac',-17.6,-30.4,2.4,_tzB,None,'inf')],
  zj=[('ginkgo#1',-3.,-58.8,13.,.05,None,'C F'),('ginkgo#0',3.1,-58.4,13.,.05,None,'C F'),('redbud',10.4,-32.6,3.2,_tzB,None,'D'),('redbud',14.6,-31.6,3.4,_tzB,None,'D'),('redbud',17.4,-29.4,3.,_tzB,None,'D'),('forsythia',12.4,-34.4,1.8,_tzB,None,'C D'),('lilac',-11.4,-33.4,2.4,_tzB,None,'C'),('forsythia',-14.6,-32.4,1.7,_tzB,None,'C'),
    ('redbud',-19.,-28.6,2.8,_tzB,None,'C'),('lilac',21.4,-26.,2.6,_tzB,None,'C')])
def _tzhedge(k,P,h=.95):
    for (a,b),(c,d) in zip(P,P[1:]):
        L=_m.hypot(c-a,d-b);n=max(1,round(L/2.05));t=_m.degrees(_m.atan2(d-b,c-a))+_TZ[k][1]
        for i in range(n):f=(i+.5)/n;_tzT[k].append(('hedge_box',a+(c-a)*f,b+(d-b)*f,h,_tzB,round(t%360,1),'hedge'))
_tzhedge('tl',[(9.4,-33.),(14.2,-32.4),(18.,-29.6),(22.6,-22.4)]);_tzhedge('tl',[(-9.4,-33.),(-13.6,-32.4),(-17.2,-29.4)])                               # [A B]
_tzhedge('zj',[(-5.6,-37.9),(-15.4,-37.7),(-21.2,-31.9),(-23.4,-27.2)]);_tzhedge('zj',[(5.6,-37.9),(13.,-37.7),(18.4,-29.6),(21.6,-22.6)])           # [C D S]
TREES_OUT=[_tzW('tl',[(-5.,-46.),(-13.6,-46.),(-31.,-12.),(-31.,0),(31.,0),(33.,-6.),(18.,-34.),(18.,-59.),(-3.,-59.)]),_tzW('zj',[(-31.5,-24.),(-24.,-41.),(-17.,-60.5),(14.5,-60.5),(17.5,-42.),(31.,0),(-31.5,0)]),
    _tzW('tl',[(-13.4,-44.),(11.,-44.),(15.5,-43.),(17.8,-54.),(10.5,-69.),(4.,-72.5),(-5.,-71.5),(-14.4,-59.)]),_tzW('zj',[(-19.,-51.),(-14.8,-61.),(-3.5,-71.),(10.5,-71.),(19.,-52.5),(20.5,-41.)])]   # and nothing in the asphalt of the two junctions
TREES_IN_R=[(kk,*tzw(k,x,y),h,z,r) for k in _tzT for kk,x,y,h,z,r,_ in _tzT[k]]
TREES_IN_H=[t[:5] for t in TREES_IN_R]
# ------------------------------------------------------------------ props: bicycles along the black wall [A C S], lamps on the lawn beside the terrace [A C D]
import random as _r
_tzpr=_r.Random(23);_tzBK=('bike_city_blue','bike_city_navy','bike_city_red','bike_city_turquoise','bike_stepthru_white','bike_stepthru_purple','bike_stepthru_pink','bike_commuter_black','bike_commuter_black','bike_commuter_grey','bike_roadster_black','bike_mtb_black','bike_mtb_red','bike_moped_white')
PROPS_OUT=[_tzW('tl',[(-13.4,-45.6),(-31.,-12.),(-31.,0),(33.,0),(33.,-6.),(19.6,-32.),(10.8,-45.6),(10.8,-51.),(4.8,-61.),(-13.4,-61.)]),_tzW('zj',[(-31.5,-6.),(-31.5,-24.),(-24.,-41.),(-21.,-52.5),(16.,-52.5),(18.4,-42.),(31.,-6.)]),[(326.,856.),(346.,856.),(346.,878.),(326.,896.)]]+TREES_OUT[2:]       # the junctions with their hatching stay free too
PROPS_IN=[]
def _tzrow(k,x0,y0,x1,y1,gap=.12,pitch=.62):
    n=int(_m.hypot(x1-x0,y1-y0)/pitch);t=_m.degrees(_m.atan2(y1-y0,x1-x0))+_TZ[k][1]
    for i in range(n):
        if _tzpr.random()<gap:continue
        f=(i+.5)/n;x,y=tzw(k,x0+(x1-x0)*f+_tzpr.uniform(-.06,.06),y0+(y1-y0)*f+_tzpr.uniform(-.06,.06));PROPS_IN.append((_tzpr.choice(_tzBK),x,y,0.,round((t+_tzpr.uniform(-9,9))%360,1),1.))
_tzrow('zj',-15.4,-47.7,-5.6,-47.7,.2);_tzrow('zj',5.6,-47.7,13.2,-47.7,.25);_tzrow('tl',5.6,-44.4,9.4,-44.4,.2);_tzrow('tl',-12.,-44.4,-5.6,-44.4,.3)       # in front, left and right of the steps [A C]
_tzrow('zj',-7.,-55.8,6.8,-55.8,.35);_tzrow('tl',-7.6,-52.8,-2.,-52.8,.3);_tzrow('tl',1.8,-52.8,6.8,-52.8,.35)                 # along the house side of the traffic islands [C F]
_tza,_tzb=tzl('zj',341.4,857.6),tzl('zj',326.6,887.6);_tzrow('zj',*_tza,*_tzb,.18);_tza,_tzb=tzl('tl',179.4,795.),tzl('tl',167.9,820.6);_tzrow('tl',*_tza,*_tzb,.3)      # beside the west wall of 紫荆园 and the north-east wall of 桃李园 [S]
PROPS_IN+=[('lamp_trumpet',*tzw(k,sg*6.4,y),.6,_TZ[k][1],1.) for k,y in(('tl',-38.),) for sg in(-1,1)]                                # 紫荆园 has black lantern posts since 2020: b_taoli_zijing.lantern()
PROPS_IN+=[(a,*tzw('zj',x,y),.7 if y>-45 else 0.,r,1.) for a,x,y,r in(('person_walk_00',-1.6,-41.,182.),('person_walk_08',1.2,-39.4,2.),('person_walk_02',2.4,-49.,150.))]+[(a,*tzw('tl',x,y),.7 if y>-42 else 0.,r,1.) for a,x,y,r in(('person_walk_01',-1.4,-38.5,231.),('person_walk_10',1.9,-36.,51.),('person_walk_09',.4,-46.4,60.))]
# ------------------------------------------------------------------ what stops a walker: glass and walls, not the terraces and lawns
def tz_solids(k):
    A=[(27.*_m.sin(_m.radians(t)),-27.*_m.cos(_m.radians(t))) for t in range(-90,91,10)];yb,wl,wr=(16.6,(-32.2,4.8,16.),(32.2,4.8,16.)) if k=='tl' else (19.,(-33.2,5.2,15.),(31.4,9.,18.2))
    S=[[p for p in A if p[0]<-8.1]+[(-8.1,-25.6),(-8.1,-30.6),(-4.,-30.6),(-4.,-31.6),(4.,-31.6),(4.,-30.6),(8.1,-30.6),(8.1,-25.6)]+[p for p in A if p[0]>8.1]+[(29.4,0),(29.4,wr[1]),(wr[0],wr[1]),(wr[0],wr[2]),(20.5,wr[2]),(20.5,yb),(-20.6,yb),(-20.6,wl[2]),(wl[0],wl[2]),(wl[0],wl[1]),(-29.4,wl[1]),(-29.4,0)]]
    q=lambda x,y,r:[(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)]
    return [_tzW(k,s) for s in S+[q(x,y,r*.85) for x,y,r,_ in TZ_SHAFTS[k]]]
TZ_SHAFTS=dict(tl=((12.7,-29.5,.95,5.1),(10.15,-29.1,.8,1.98),(-31.9,-9.5,.95,4.2),(-30.4,-13.2,.8,1.4),(32.2,-2.6,.95,4.1)),zj=((13.3,-28.4,.95,5.4),(10.7,-28.9,.8,2.2),(-32.,-9.,.95,5.2),(-29.6,-14.5,.8,2.),(33.4,-1.,.95,5.2)))     # x, y, radius, height [A B C D]
SOLIDS_FOR=79696971
SOLIDS=tz_solids('tl')
# ------------------------------------------------------------------ flat ground
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _TPo,LineString as _TLS
    from shapely.ops import unary_union as _TU
    def _taoli_zijing():
        p=lambda k,L:_TPo(_tzW(k,L)).buffer(0);beds={k:_TU([p(k,q_) for q_ in TZ_BEDS[k]]) for k in TZ_BEDS}
        # 紫荆园: the road west of the house runs 6 m further west than its OSM line, the one in front 4 m further south, close to the black wall [S],
        a=_TU([_TLS([(307.5,931.),(310.8,914.),(315.4,895.),(320.6,880.),(327.6,866.),(335.,855.),(341.5,848.9),(352.7,845.1)]).buffer(2.4,join_style='round'),_TLS([(340.8,849.6),(352.,850.3),(372.,851.6),(381.8,856.6)]).buffer(2.15,join_style='round')]).difference(beds['zj'])
        isle={k:p(k,TZ_ISLE[k]) for k in TZ_ISLE};soil={k:_TU([Point(*tzw(k,t[1],t[2])).buffer(1.15) for t in _tzT[k][:2]]) for k in isle}
        for k in isle:put('cover',soil[k].intersection(isle[k]),'g_soil',.05,0);put('lawn2',isle[k],'g_lawn',.05,0)
        # the junction before 紫荆园: asphalt all round the island as far as the point where the two roads part; grey asphalt like in the photographs, not the brown one
        j=p('zj',[(-19.,-51.5),(-13.5,-61.),(-3.,-69.5),(9.5,-69.5),(17.5,-52.5),(19.6,-41.5),(13.8,-46.9),(-15.9,-46.9)]).difference(isle['zj'])
        put('asphalt',_TU([a.difference(isle['zj']),j.difference(beds['zj'])]),'g_asphalt',-.012,1.9)
        put('lawn2',beds['zj'],'g_lawn',.05,1.9);put('walk',p('zj',[(-4.9,-46.9),(4.9,-46.9),(4.9,-30.),(-4.9,-30.)]),'g_permeable',0.,1.9)
        put('walk',_TPo([(309.8,931.),(316.6,909.),(325.6,888.),(332.4,874.),(343.8,852.),(383.,853.),(379.6,860.),(371.,858.),(350.,870.),(331.,896.),(322.,914.),(314.,931.)]).difference(a).difference(_TPo([(332.,896.),(388.,896.),(388.,858.),(377.,857.),(345.,855.)]).difference(_TPo([(332.,896.),(345.,896.),(352.,857.),(345.,855.)]))),'g_permeable',0.,1.9)
        # 桃李园: pavement between steps, black wall and road
        put('lawn2',beds['tl'],'g_lawn',.05,51.2);put('walk',p('tl',[(-12.4,-44.9),(10.4,-44.9),(10.4,-43.3),(4.9,-43.3),(4.9,-30.),(-4.9,-30.),(-4.9,-43.3),(-12.4,-43.3)]),'g_permeable',0.,51.2)
        put('asphalt',p('tl',[(-13.4,-44.9),(10.4,-44.9),(14.5,-44.),(16.2,-54.),(9.5,-68.),(3.5,-71.),(-4.5,-70.),(-13.4,-59.)]).difference(isle['tl']),'g_asphalt',-.012,51.2)      # one open asphalt area from the steps to the junction [A F]
        for w_ in W: # the lanes that lead to the two forecourts, in the same grey asphalt up to the next junction
            if w_['id'] in(22799956,79696981,80917088,743595604,743595605,743595606,83688586,83688587,84644274,23426857,743595609,743191153):put('asphalt',LB(w_['pts'],4.8,'round'),'g_asphalt',-.012,1.9)
        # paint: yellow line round the road side of the islands, white hatching behind them [C F]
        for k,yn in(('tl',-60.6),('zj',-63.4)):
            w=lambda L,h:_TLS([tzw(k,*q_) for q_ in L]).buffer(h/2,cap_style='flat',join_style='mitre');I=TZ_ISLE[k];mark('g_paint_yellow',-.007,w([(I[0][0]-.75,I[0][1]),(I[1][0]-.55,yn+.35),(I[2][0]+.55,yn+.35),(I[3][0]+.75,I[3][1])],.12))
            T_=p(k,[(-6.4,yn),(6.4,yn),(1.2,yn-7.4),(-1.2,yn-7.4)]);mark('g_paint_white',-.007,_TU([w([(-6.4,yn),(-1.2,yn-7.4)],.15),w([(6.4,yn),(1.2,yn-7.4)],.15)]+[w([(x_,yn+.1),(x_-4.2,yn-5.9)],.55).intersection(T_) for x_ in(-3.6,-.6,2.4,5.4,8.4)]))
    PATCH.append(_taoli_zijing)
