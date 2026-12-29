"""C楼: forecourt, court, road and track strip. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_R), lay_props.py (PROPS_OUT, PROPS_IN), make_place.py (SOLIDS); b_clou.py builds kerbs, planters and
soil from the same outlines.  World metres unless said otherwise; CL_C is the centre of the ring, angles counter-clockwise from east.  Evidence (research/b_clou.md): [S] satellite with the shade stretched, +-0.5 m;
[22] 清華大學C樓.jpg; [13] Baidu street view 2013; [23] [25] [26] the welcome-day and group pictures; inf = inferred."""
import math as _clm,random as _clr
CL_C=(335.,685.7);CL_AW=52.7
def clp(r,a):return (round(CL_C[0]+r*_clm.cos(_clm.radians(a)),3),round(CL_C[1]+r*_clm.sin(_clm.radians(a)),3))
def clw(sg,r,o):
    """wing frame: r along the radial end wall, o in front of it; sg +1 north, -1 south"""
    a=_clm.radians(CL_AW);return (round(CL_C[0]+r*_clm.cos(a)+o*_clm.sin(a),3),round(CL_C[1]+sg*(r*_clm.sin(a)-o*_clm.cos(a)),3))
_clarc=lambda r,a,c,n:[clp(r,a+(c-a)*i/n) for i in range(n+1)]
# ------------------------------------------------------------------ raised beds and planters (built in b_clou.py): height of the kerb, of the soil
CL_DISC=((-1.9,-.3),3.7)                                      # round bed in the middle of the court, offset from CL_C, radius [S] [13]
CL_BED=((13.3,19.9,88.5,152.),(16.4,19.9,213.,295.))         # crescent beds at the foot of the ring: inner edge, outer edge, from, to; north [S] [13], south [13] [S partly in shade]
CL_BZ=(.42,.34)
CL_PL=((14.6,-11.8),(12.4,-8.2),(16.2,-4.4),(16.2,4.6),(13.4,8.2),(11.6,12.4));CL_PS=1.15;CL_PZ=(.5,.42)   # square planters with two lilacs each, offset from CL_C, half side [13] [22]
# ------------------------------------------------------------------ road between track and forecourt [S]: edges as (y, x west, x east)
CL_ROAD=((612.,376.7,382.7),(626.,370.2,381.9),(650.,368.9,380.),(668.,367.5,378.4),(685.,366.9,377.3),(700.,366.,376.4),(719.,365.1,375.3),(740.,364.6,373.4),(757.,368.,374.))
def cl_x(y,k):
    for a,c in zip(CL_ROAD,CL_ROAD[1:]):
        if a[0]<=y<=c[0]:return a[k]+(c[k]-a[k])*(y-a[0])/(c[0]-a[0])
    return CL_ROAD[0 if y<612 else -1][k]
_CLR=[(x,y) for y,x,_ in CL_ROAD]+[(x,y) for y,_,x in CL_ROAD[::-1]]
CL_CONC=lambda y:380.3-(y-685)*.0445                          # kerb of the running track (lay_ground.py)
_CLFRONT=[clw(-1,37.9,.0),(cl_x(655,1),655.),(cl_x(716,1),716.),clw(1,37.9,.0)]
# ------------------------------------------------------------------ trees: kind#variant, x, y, height, ground, turn
TREES_OUT=[_clarc(38.8,CL_AW-2,360-CL_AW+2,30)+[(364.,654.),(377.5,654.),(376.,718.),(364.,718.)],[(355.,640.),(379.2,640.),(378.9,655.),(355.,655.)],[(357.5,714.),(376.8,714.),(376.4,742.),(357.5,742.)],[(cl_x(y,2)+.1,y) for y in(638,650,668,685,700,719,737)]+[(CL_CONC(737)+.6,737.),(CL_CONC(638)+.6,638.)]]
TREES_IN_R=[('lilac#%d'%((i+(d>0))%2),round(CL_C[0]+x+.12*d,2),round(CL_C[1]+y+.62*d,2),h-(.35 if d>0 else 0),CL_PZ[1],i*67+(110 if d>0 else 0)) for i,((x,y),h) in enumerate(zip(CL_PL,(3.9,3.6,4.,4.,3.7,3.8))) for d in(-1,1)]   # two stems in every planter, broad joined crown                                                    # [22] [26]
for _i,_a in enumerate((103.,117.,131.,143.)):TREES_IN_R.append(('lilac#%d'%(_i%2),*clp(17.4,_a),(2.9,3.3,3.,2.6)[_i],CL_BZ[1],_i*91))                                                             # north bed [26]
for _i,_a in enumerate((224.,238.,252.,268.,283.)):TREES_IN_R.append(('lilac#%d'%(_i%2),*clp(18.3,_a),(2.5,2.9,3.1,2.9,2.6)[_i],CL_BZ[1],_i*77))                                                   # south bed [23] [26]
for _i in range(24):_a=90.5+_i*2.62;TREES_IN_R.append(('shrub_ball#%d'%(_i%2),*clp(14.1+.35*(_i%2),_a),.74,CL_BZ[1],_i*40))                                                                                 # low clipped shrubs [13]
for _i in range(30):_a=215+_i*2.7;TREES_IN_R.append(('shrub_ball#%d'%(_i%2),*clp(17.,_a),.74,CL_BZ[1],_i*52))
for _r,_n in((2.85,19),(1.9,12),(.95,6),(0,1)):              # continuous low planting on the round bed
    for _i in range(_n):_t=2*_clm.pi*(_i+.5*(_n==12))/_n;TREES_IN_R.append(('shrub_ball#%d'%(_i%2),round(CL_C[0]+CL_DISC[0][0]+_r*_clm.cos(_t),2),round(CL_C[1]+CL_DISC[0][1]+_r*_clm.sin(_t),2),.74+.06*(_i%3),CL_BZ[1],_i*61))      # yellow-green shrubs on the round bed [13]
TREES_IN_R+=[('plane#1',361.4,667.6,10.5,.05,20),('crabapple#0',379.5,689.9,5.8,.05,70)]                                 # young plane in the paving before the south wing [25]; small tree in the track strip [22]
TREES_IN_R+=[('plane#%d'%(i%2),round(379.05-(y-685)*.03,2),y,h,.05,i*83) for i,(y,h) in enumerate(((650.6,9.8),(655.9,6.8),(661.6,8.4),(673.4,10.5),(708.7,8.2),(713.6,8.6),(718.6,9.4),(723.4,9.),(728.7,9.2),(733.9,7.)))]      # young planes in the track strip, places and heights measured in web_field_east.jpg (+-1 m)
for _i,(_x,_y) in enumerate([(359.4,651.2),(357.,648.6),(354.,646.8)]):TREES_IN_R.append(('redbud#%d'%(_i%2),_x,_y,3.,.05,_i*80))                                                                      # shrubs by the south corner [13]
_y=684.;_i=0                                                 # clipped hedge along the track in short blocks with gaps, wide gap opposite the court [22]
while _y<735.:
    _n=(2,1,2,2,1)[_i%5]
    if not (_y+2.02*_n>700.2 and _y<706.9) and not any(_y-.6<l<_y+2.02*_n+.6 for l in(669.5,697.3)):
        for _j in range(_n):_yy=_y+1.01+2.02*_j;TREES_IN_R.append(('hedge_box#%d'%(_j%2),round(CL_CONC(_yy)-.62,2),round(_yy,2),.98,.05,92.5))
        _y+=2.02*_n+(1.1,.8,1.7,.9,2.4)[_i%5]
    else:_y+=.5;continue
    _i+=1
TREES_IN_R+=[('ginkgo#1',361.6,722.6,10.5,.05,40)]                                 # big tree north of the wing [13]
TREES_IN_H=[t[:5] for t in TREES_IN_R]
# ------------------------------------------------------------------ props: bicycles along both kerbs [22] [S], lamps, bollards
PROPS_OUT=[[(355.,628.)]+[(cl_x(y,2)+.25,y) for y in(628,650,668,685,700,719,740)]+[(357.,742.),(357.,716.),clw(1,38.,.0),clp(20.,60.),clp(20.,120.),clp(20.,180.),clp(20.,240.),clp(20.,300.),clw(-1,38.,.0),(362.,652.)],[(377.5,705.4),(379.,705.4),(379.,707.6),(377.5,707.6)]]
PROPS_IN=[];_clg=_clr.Random(31)
_CLB=('bike_city_blue','bike_city_navy','bike_city_navy','bike_city_red','bike_city_turquoise','bike_commuter_black','bike_commuter_black','bike_commuter_black','bike_commuter_grey','bike_commuter_grey','bike_roadster_black','bike_mtb_black','bike_mtb_blue','bike_mtb_red','bike_stepthru_white','bike_stepthru_purple','bike_road_white','bike_meituan_yellow','bike_qingju_green','bike_moped_black','bike_moped_cream','bike_folding_orange')
def _clrow(y0,y1,k,off,gap,rot):
    y=y0
    while y<y1:
        if _clg.random()>gap and not 687.<y<691.5 and not any(abs(y-l)<1. for l in(698.,661.)):
            PROPS_IN.append((_clg.choice(_CLB),round(cl_x(y,k)+off+_clg.uniform(-.12,.12),2),round(y,2),0.,round(rot+_clg.uniform(-9,9),1),1.))
        y+=_clg.uniform(.55,.8)
_clrow(634.,738.,1,-1.05,.12,282.);_clrow(657.,683.4,2,1.05,.22,102.);_clrow(692.,712.,2,1.05,.5,102.);_clrow(640.,656.,2,1.,.6,102.)
for _i in range(17):                                           # rows beside the terrace of the north wing, a few by the south one [13]
    if _i%6!=4:PROPS_IN.append((_clg.choice(_CLB),*clp(40.6+_clg.uniform(-.1,.1),56.5+_i*.92),0.,round(56.5+_i*.92+180+_clg.uniform(-8,8),1),1.))
    if _i<9 and _i%4!=2:PROPS_IN.append((_clg.choice(_CLB),*clp(40.6+_clg.uniform(-.1,.1),301.5-_i*.92),0.,round(301.5-_i*.92+180+_clg.uniform(-8,8),1),1.))
PROPS_IN+=[('lamp_road',378.75,697.3,0.,183.,1.),('lamp_road',cl_x(698.,1)-.7,698.,0.,3.,1.),('lamp_road',cl_x(661.,1)-.7,661.,0.,3.,1.)]                                                 # the second lamp of [22]; the lamps by the track are there already
PROPS_IN+=[('bollard_round',round(CL_C[0]+x,2),round(CL_C[1]+y,2),0.,0.,1.5) for x,y in((18.6,-6.8),(18.9,-1.6),(18.9,1.2),(18.6,7.2),(17.4,-14.),(15.4,14.2))]                  # stone balls between the planters [23] [26]
PROPS_IN+=[('person_walk_03',363.2,679.,0.,265.,1.),('person_walk_12',360.4,694.2,0.,80.,1.),('person_walk_07',347.6,681.8,0.,95.,1.)]
# ------------------------------------------------------------------ what stops a walker: walls, terrace, steps stay open
_clS=lambda sg:[clw(sg,37.9,0),clw(sg,32.1,0),clw(sg,32.1,3.15),clw(sg,20.5,3.15)]+([clw(1,20.5,2.25),clw(1,16.1,2.25)] if sg>0 else [clw(-1,20.5,2.7),clw(-1,17.5,2.7)])
SOLIDS_FOR=79697037
SOLIDS=[_clarc(38.5,CL_AW+.8,360-CL_AW-.8,40)+_clS(-1)+_clarc(17.7,307.,297.,2)+_clarc(20.3,296.,209.,14)+[clp(15.6,208.8),clp(15.6,207.2),clp(19.8,196.6),clp(19.8,167.),clp(15.6,156.8),clp(15.6,155.2)]+_clarc(20.3,154.,87.,12)+_clarc(16.3,86.,46.,6)+_clS(1)[::-1]]
SOLIDS+=[[clw(sg,r,o) for r,o in((30.55,4.35),(37.3,4.35),(37.3,6.),(30.55,6.))] for sg in(1,-1)]
SOLIDS+=[[(CL_C[0]+x+a*CL_PS,CL_C[1]+y+c*CL_PS) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))] for x,y in CL_PL]+[[(CL_C[0]+CL_DISC[0][0]+CL_DISC[1]*_clm.cos(_clm.pi*i/8),CL_C[1]+CL_DISC[0][1]+CL_DISC[1]*_clm.sin(_clm.pi*i/8)) for i in range(16)]]
SOLIDS+=[_clarc(r0,a0,a1,10)+_clarc(r1,a1,a0,10) for r0,r1,a0,a1 in CL_BED]
# ------------------------------------------------------------------ flat ground
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _CLP,LineString as _CLL
    def _clou():
        rd=_CLP(_CLR).buffer(0);put('asphalt',rd,'g_asphalt_old',-.012,3.3)
        put('walk',_CLP([(cl_x(y,2),y) for y in(622,650,668,685,700,719,740,750)]+[(CL_CONC(y),y) for y in(750,622)]).buffer(0).difference(rd),'g_brick_grey',0.,3.3)              # worn grey pavers between road and track [22]
        # large granite slabs in the court and before it [23] [25] [26]; grey permeable pavers north and south of it, along the road and before the two entrances [S] [13]
        c=_CLP(_clarc(20.7,54.,306.,36)+[clw(-1,16.,3.),clw(-1,31.,3.),(359.2,663.2),(359.2,674.6),(cl_x(674.6,1),674.6),(cl_x(699.4,1),699.4),(358.6,699.4),(358.6,706.),clw(1,31.,3.),clw(1,16.,3.)]).buffer(0)
        put('walk',c,'g_slab_cool',0.,3.3)
        s=_CLP([clw(-1,37.9,-1.4),clw(-1,20.,-1.),(350.,676.),(cl_x(676,1),676.)]+[(cl_x(y,1),y) for y in(668,650,632)]+[(364.4,632.),(363.4,648.),clp(42.6,299.),clp(42.6,292.),clp(37.6,292.),clp(37.6,300.)]).buffer(0)
        n=_CLP([clw(1,20.,-1.),clp(37.6,56.),clp(37.6,73.),clp(42.6,73.),clp(42.6,59.),(359.6,722.),(358.8,742.),(cl_x(742,1),742.)]+[(cl_x(y,1),y) for y in(719,700,698)]+[(350.,698.)]).buffer(0)
        put('walk',s,'g_permeable',0.,3.3);put('walk',n,'g_permeable',0.,3.3)
        # short paths to the two stair-core doors on the west side, on the line of the OSM paths
        for a in(146.,215.6):put('walk',_CLP([clp(37.,a-3.2),clp(37.,a+3.2),clp(41.4,a+2.6),clp(41.4,a-2.6)]).buffer(0),'g_permeable',0.,a)
        # white line of the bicycle bay on the track side of the road [22]
        mark('g_paint_white',-.007,_CLL([(cl_x(y,2)-1.15,y) for y in(657,668,685,700,719,734)]).buffer(.06,cap_style='flat'))
    PATCH.append(_clou)
