"""Ground round 听涛园, 丁香园 and 宁斋 (b_dingxiang_tingtao.py). Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H) and lay_props.py (PROPS_OUT, PROPS_IN).
Evidence: Baidu street view of September 2013 along 至善路 [Z], 学堂路 [X], the lane south of 丁香园 [L] and the lanes round 闻馨园 [W]; ground points from the known camera places, good to about 1 m;
ref/dingxiang_tingtao/dx_tcj.jpg [T] for the porch of 丁香园. Frames: tt() = hall of 听涛园 (x along the south front), dp() = porch of 丁香园 (x to the right seen from outside, y away from the building)."""
import math as _m,random as _r
def _dtf(cx,cy,A,sx=1):
    A=_m.radians(A);c,s=_m.cos(A),_m.sin(A);return lambda x,y:(round(cx+x*c-y*s,3),round(cy+x*s+y*c,3))
_tt=_dtf(196.9,284.9,4.05);_nz=_dtf(346.7,337.1,2.45)
def _dp(x,y):a=_m.radians(-40.);return round(228.9+y*_m.cos(a)-x*_m.sin(a),3),round(501.+y*_m.sin(a)+x*_m.cos(a),3)
_dtbx=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
_dq=lambda f,L:[f(*p) for p in L]
DT_PLANT=[(9.,17.5),(20.,30.8),(34.4,44.4),(46.2,64.)]       # raised brick planters on 学堂路, y from..to, from the wall to x 57.4 [X]; their brick edges are in b_dingxiang_tingtao.py
DT_PX=(51.92,57.4)
DT_S=_dtbx(-.6,43.6,-12.2,0.);DT_BED=_dtbx(1.,4.4,-3.6,-.9)       # paved forecourt; bed of the pine [Z]
DT_W=[(-9.,-12.),(-.6,-12.),(-.6,34.),(9.6,34.),(9.6,45.),(-6.,58.),(-11.,58.),(-11.,44.),(-9.,30.)]
DX_F=[(247.4,485.4),(247.4,500.6),(240.,503.8),(235.,505.6),(231.6,505.),(221.4,497.8),(221.4,492.),(224.6,488.6),(234.,483.6)]     # paved bicycle forecourt from the porch to 学堂路 [X]
DX_L=[(172.4,477.2),(190.,477.9),(207.,478.5),(213.,478.9),(212.8,484.),(187.,482.6),(186.6,489.),(172.,488.5)]              # brick pavement up to the kitchen front [L]
TREES_OUT=[_dq(_tt,_dtbx(-9.,46.,-9.,0.)),_dq(_tt,_dtbx(-10.6,0.,0.,34.)),_dq(_tt,[(-10.6,34.),(9.8,34.),(9.8,46.),(-6.,60.),(-10.5,64.),(-13.6,58.),(-11.,44.)]),_dq(_tt,_dtbx(43.,61.,-6.,9.)),_dq(_tt,_dtbx(50.,65.2,9.,65.)),
  [(250.5,494.2),(229.,495.),(223.5,498.5),(231.,505.),(250.,500.)],DX_L,_dq(_nz,_dtbx(-8.,-.2,-1.,35.)),_dq(_nz,_dtbx(-1.,31.,34.6,39.))]
_DT=[(k,*_tt(x,y),h,z) for k,x,y,h,z in(
  ('redpine#2',2.7,-2.3,11.5,.05),('redpine#1',50.9,-3.2,8.4,.05),                                       # two pines on the south side [Z]
  ('lilac#0',48.6,-1.7,2.6,.05),('lilac#1',53.6,-1.,3.2,.05),('lilac#0',55.,2.4,3.4,.05),('lilac#1',54.2,5.6,3.,.05),('forsythia#0',57.,-1.6,2.2,.05),('forsythia#0',56.4,5.,2.2,.05),
  *[('poplar_ca#%d'%v,61.9+.07*(y-20),y,h,.05) for v,y,h in((0,17.,24.),(1,20.6,22.5),(3,28.3,24.),(0,48.6,25.),(3,53.6,24.),(1,60.2,23.))],   # trunks counted along 学堂路 [X]
  *[('rose#%d'%(i%2),54.5+1.6*(i%2),y,.9+.15*(i%3),.3) for i,y in enumerate((21.2,22.8,24.4,26.,27.6,29.2))],*[('forsythia#1',54.6+1.5*(i%2),y,1.3+.2*(i%3),.3) for i,y in enumerate((47.4,49.2,51.,52.8,54.6,56.4,58.2,60.,62.))],
  ('willow_hk#0',-13.5,4.8,11.5,.05),('willow_hk#1',-13.6,12.6,11.,.05),('willow#0',-11.8,21.6,10.,.05))]+[
  ('cedar#0',219.,490.4,12.6,.05),('juniper#1',215.4,486.6,4.6,.05),('lilac#0',214.2,483.4,2.6,.05),('shrub_ball#0',221.8,485.6,1.3,.05),('shrub_ball#1',224.4,484.6,1.2,.05),
  ('sophora#2',*_dp(5.6,.9),7.6,.05),('sophora#3',*_dp(-6.,7.4),8.4,.05),('shrub_ball#1',*_dp(8.2,1.8),1.1,.05),
  ('juniper#1',346.4,332.9,7.,.05),('crabapple#1',353.,362.,4.4,.02)]
_dth=[(349.6+2.05*i,374.1+.62*i) for i in range(9)];_DT+=[('hedge_box#0',round(x,2),round(y,2),1.,.05) for x,y in _dth]                # clipped hedge before the north wall of the yard of 宁斋 [W]
_dtp=[_nz(-.95,6.4+2.0*i) for i in range(5)]                                                    # clipped hedge and roses in the planter under the windows (清华大学宁斋.jpg)
TREES_R={**{(round(x,2),round(y,2)):16.8 for x,y in _dth},**{q:92.45 for q in _dtp}}
TREES_IN_H=_DT+[('hedge_box#0',*q,.45,.5) for q in _dtp]+[('rose#%d'%(i%2),*_nz(-.45,y),h,.5) for i,(y,h) in enumerate(((6.,1.7),(6.9,1.9),(7.9,1.4),(10.8,1.7),(11.7,1.3),(13.8,1.2)))]
PROPS_OUT=[_dq(_tt,DT_S),_dq(_tt,_dtbx(-9.,-.6,-8.2,34.)),DX_F,DX_L,_dq(_nz,_dtbx(-6.,0.,0.,27.)),_dq(_tt,_dtbx(-9.6,-5.,55.,62.)),_dq(_tt,_dtbx(50.,58.,8.,64.))]
_dr=_r.Random(41);_dB=('bike_city_blue','bike_city_navy','bike_city_red','bike_city_turquoise','bike_stepthru_white','bike_commuter_black','bike_commuter_grey','bike_mtb_black','bike_roadster_black')
def _drow(f,x0,x1,y,a,p=.85,st=.62):
    o=[];x=x0
    while x<x1:
        if _dr.random()<p:o.append((_dr.choice(_dB),*f(x,y+_dr.uniform(-.12,.12)),0.,round(a+_dr.uniform(-9,9),1),1.))
        x+=st
    return o
PROPS_IN=_drow(_tt,17.6,21.,-3.,94.,.7)+_drow(_tt,25.4,29.6,-3.,94.,.9)+_drow(_tt,20.6,27.,-7.,94.,.6)+_drow(_tt,33.,42.,-7.,94.,.6)+_drow(_tt,8.6,12.6,-6.6,94.,.7)
PROPS_IN+=_drow(_dp,-9.4,-5.4,3.2,-40.,.8)+_drow(_dp,-9.,-4.8,8.4,-40.,.7)+_drow(_dp,3.6,8.2,9.4,-40.,.8)+_drow(_dp,-9.,-5.,13.,-40.,.8)+_drow(_nz,-.1,.1,8.,0.,0.)
_dl=_dtf(172.,481.,2.73);PROPS_IN+=_drow(_dl,7.3,10.3,-1.5,92.7,.9,.55)+_drow(_dl,7.3,10.3,2.2,92.7,.9,.55)+_drow(_dl,11.2,14.4,-1.3,92.7,.85,.55)+_drow(_dl,11.2,14.4,2.3,92.7,.9,.55)+_drow(_dl,23.6,30.,-1.,92.7,.6,.7)     # under the two sheds and along the kitchen front [L]
PROPS_IN+=[(_dr.choice(_dB),*_nz(-2.1,y),0.,round(2.45+_dr.uniform(-9,9),1),1.) for y in(6.6,7.2,7.9,8.6,9.2,10.4,11.1,11.7,12.5)]                                   # along the planter of 宁斋 (清华大学宁斋.jpg)
if 'PATCH' in globals():
    from shapely.geometry import Polygon as _DP,LineString as _DL
    if 'bld' in globals():bld=bld.difference(_DP(_dq(_tt,_dtbx(-3.,60.,-9.,-.02))))                       # the OSM ring reaches 3 m in front of the south wall: forecourt, not floor
    ROADS_DT=_DP([(260.5,283.),(256.7,352.),(275.,352.),(275.,283.)]).union(_DP([(180.,262.),(262.,262.),(262.,276.6),(180.,272.5)]))      # carriageways of 学堂路 and 至善路 as laid
    def _dingxiang_tingtao():
        t=lambda L:_DP(_dq(_tt,L)).buffer(0);b='g_brick_grey'
        put('cover',t(DT_BED),'g_soil',.05,4.05)
        put('walk',t(DT_S).difference(ROADS_DT),b,0.,4.05);put('walk',t(DT_W).difference(bld).difference(ROADS_DT),'g_slab_old',0.,4.05)
        for y0,y1 in DT_PLANT:put('cover',t([(DT_PX[0] if y0<38 else 50.94,y0+.2),(DT_PX[1]-.2,y0+.2),(DT_PX[1]-.2,y1-.2),(DT_PX[0] if y1<38 else 50.94,y1-.2)]+([(50.94,38.05),(DT_PX[0],38.05)] if y0<38<y1 else [])),'g_lawn_dark',.3,4.05)
        for y0,y1 in((17.6,19.9),(31.2,34.2)):put('walk',t([(52.,y0),(59.6,y0),(64.6,y0-.3),(64.6,y1+.3),(59.6,y1),(52.,y1)]).difference(ROADS_DT),b,0.,4.05)       # two paths cross the grass to the doors [X]
        put('walk',t([(52.,8.6),(60.2,8.6),(60.9,64.6),(52.,64.6)]).difference(ROADS_DT),b,0.,94.05)                                                                               # pavement; the grass strip with the poplars lies outside it
        put('cover',t([(60.2,-6.),(64.4,-6.),(66.5,64.6),(60.9,64.6),(60.2,8.6)]).difference(ROADS_DT),'g_lawn',.05,4.05);put('cover',t([(43.8,-5.6),(60.2,-5.6),(60.2,8.6),(52.,8.6),(43.8,2.)]),'g_lawn',.05,4.05)
        # parking bays for bicycles in white paint [Z]
        L=[((16.8,y),(30.,y)) for y in(-7.7,-6.,-4.,-1.9)]+[((16.8,-7.7),(16.8,-6.)),((16.8,-4.),(16.8,-1.9)),((30.,-7.7),(30.,-1.9)),((23.4,-7.7),(23.4,-6.)),((23.4,-4.),(23.4,-1.9)),((7.2,-7.9),(7.2,-3.4)),((7.2,-5.6),(14.8,-5.6)),((14.8,-7.9),(14.8,-4.)),((7.2,-7.9),(14.8,-7.9)),((31.4,-7.9),(42.8,-7.9)),((31.4,-7.9),(31.4,-4.6)),((42.8,-7.9),(42.8,-3.)),((31.4,-5.4),(42.8,-5.4))]
        mark('g_paint_white',.004,*[_DL([_tt(*p),_tt(*q)]).buffer(.05,cap_style='flat') for p,q in L])
        # 丁香园
        put('walk',_DP(DX_F).difference(bld),b,0.,50.);put('walk',_DP(DX_L).difference(bld),b,0.,2.73)
        # 宁斋: old square slabs on the lane side, brick path to the round gate in the north wall [W]
        n=lambda L:_DP(_dq(_nz,L)).buffer(0)
        put('walk',n(_dtbx(-7.4,-.1,-1.,34.5)),'g_slab_old',0.,2.45);put('walk',n(_dtbx(-7.4,.4,34.5,40.6)),'g_slab_old',0.,2.45)
    PATCH.append(_dingxiang_tingtao)
