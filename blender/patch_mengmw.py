"""蒙民伟楼 (学生文化活动中心): paving, plants, bicycles and what stops a walker round it. Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H), lay_props.py (PROPS_OUT, PROPS_IN),
make_place.py (SOLIDS); steps, terraces, planter walls and the timber seat are built by b_mengmw.py.
Frame: origin (-254.5,56), x along the south wall to the east, turned 3.4594 deg; names ending in _W are world. Evidence (research/b_mengmw.md): cameras of video_9 [V9], video_57 [V57], video_36 [V36], hall1 [H], arts2 [A], commons [C]
solved from the building; ground points projected back, about .5 m near the walls, 1-2 m further off; satellite [S]."""
import math as _m
_MMMA=_m.radians(3.4594);_MMMC=(-254.5,56.)
def mmwl(x,y):return (round(_MMMC[0]+x*_m.cos(_MMMA)-y*_m.sin(_MMMA),3),round(_MMMC[1]+x*_m.sin(_MMMA)+y*_m.cos(_MMMA),3))
_MMM2=lambda L:[mmwl(*p) for p in L]
MMW_PLANT=[(18.8,19.3),(24.4,19.6),(25.2,25.),(16.9,23.3),(16.9,21.6)]                      # walled planter at the north-east corner [V9] [H]
MMW_FRONT=[(20.3,-20.4),(28.6,-20.),(28.6,27.),(16.,27.),(16.,21.6),(18.8,21.6),(18.8,6.),(15.6,3.3),(15.6,-12.7)]
MMW_SOUTH=[(-14.5,-20.4),(20.3,-20.4),(24.6,-21.),(24.6,-28.6),(-14.5,-28.6)]
# the poplar row of the general planting stood in the open forecourt: [A] [V9] [V36] [H] look across it, the row is not there
TREES_OUT=[_MMM2([(16.,-20.4),(30.6,-20.4),(30.6,27.5),(16.,27.5)]),_MMM2([(-14.5,-33.),(24.8,-33.),(24.8,-20.2),(-14.5,-20.2)])]
# kind#variant, x, y, height, ground z, evidence
_MMMT=[('ash#0',21.3,20.6,10.2,.68,'V9 V36'),('juniper#1',21.6,27.6,8.6,.05,'V36 A'),('juniper#0',21.2,-24.5,12.4,.34,'V57'),('willow#1',35.,-16.,9.6,.05,'C'),
  ('crabapple#0',11.,-28.4,4.6,.05,'V57'),('crabapple#1',13.8,-26.4,4.4,.05,'V57'),('magnolia#0',1.,-26.6,6.,.05,'V57'),('magnolia#1',-6.,-23.6,5.4,.05,'V57'),('magnolia#0',-11.4,-26.6,6.2,.05,'V57'),
  ('crabapple#1',9.6,-22.2,6.,.05,'V57'),('lilac#0',12.,-22.,4.4,.05,'V57'),('lilac#1',18.4,-22.2,4.2,.05,'V57'),('shrub_ball#0',11.9,-24.,1.1,.05,'V57'),('shrub_ball#0',15.,-22.9,1.15,.05,'V57'),('shrub_ball#1',6.4,-23.1,.9,.05,'V57'),
  ('lilac#1',19.8,8.,1.3,.06,'V9'),('lilac#1',19.8,10.6,1.4,.06,'V9'),('lilac#0',19.9,15.4,1.3,.06,'V9'),('lilac#1',19.9,17.6,1.3,.06,'V9'),
  ('lilac#1',17.8,-15.6,1.3,.9,'C'),('lilac#0',17.,-14.2,1.4,.9,'C'),('lilac#1',18.9,-17.,1.2,.9,'C')]
_MMMH=[(23.,-17.+2.1*i,.6,'V57 C') for i in range(4)]+[(22.9,5.5+2.1*i,.55,'V9') for i in range(7)]+[(21.5,5.5+2.1*i,.6,'V9') for i in range(3)]
TREES_IN_H=[(k,*mmwl(x,y),h,z) for k,x,y,h,z,_ in _MMMT]+[('hedge_box#1',*mmwl(x,y),h,.05) for x,y,h,_ in _MMMH]
# bicycles stood where the terrace and the planter are; the row along the kerb stays
PROPS_OUT=[_MMM2([(18.,-21.),(23.5,-21.),(23.5,19.),(26.,19.),(26.,27.),(18.,27.)])]
PROPS_IN=[('sign_bikepark',*mmwl(24.6,17.6),0.,93.4,1.)]+[('rail_road',*mmwl(28.35,y),0.,93.4,1.) for y in(19.,21.2,23.4,-4.,-6.2,-8.4,-14.,-16.2)]        # white guard rails along the kerb [V9] [C]
SOLIDS_FOR=80341746
SOLIDS=[_MMM2(q) for q in ([(-32.6,-24.6),(-18.6,-24.6),(-18.6,-21.1),(-19.9,-20.4),(-14.5,-20.4),(-14.5,-22.2),(8.7,-22.2),(8.7,-20.3),(20.3,-20.3),(22.6,-18.2),(22.6,-9.5),(21.9,-9.5),(21.9,4.3),(18.8,6.),(18.8,19.3),(24.4,19.6),(25.2,25.),(16.9,23.3),(16.9,21.6),(5.7,22.5),(-9.8,21.6),(-9.8,18.6),(-22.6,18.6),(-33.,12.6)],)]
# ---------------------------------------------------------------- 蒙民伟人文楼 and 蒙民伟音乐厅 (world coordinates). Cameras of renwen_west, renwen_cw3, renwen_cw7; places on the ground within about 1.5 m
def _mmoff(L,d):
    """the line L moved d metres to its left"""
    o=[]
    for i,p in enumerate(L):
        a=L[max(i-1,0)];b=L[min(i+1,len(L)-1)];u=_m.atan2(b[1]-a[1],b[0]-a[0]);o.append((round(p[0]-d*_m.sin(u),2),round(p[1]+d*_m.cos(u),2)))
    return o
_RN=[(323.3,-3.1),(340.73,.2),(412.45,3.56)];RW_NORTH=_RN+_mmoff(_RN,9.3)[::-1]                                  # stair, terrace and stepped lawns of the north front
RW_BANK=[(325.3,-33.),(386.6,-30.4),(386.3,-36.9),(325.6,-39.5)];RW_PLANTER=[(303.9,-39.9),(321.3,-39.1),(321.2,-36.5),(305.1,-37.3)]   # lawn bank along the road, walled planter at its west end
RW_SQUARE=[(300.9,-39.6),(322.,-38.6),(319.,-33.8),(320.6,-20.),(318.,-3.8),(324.,-2.6),(322.,6.),(300.9,6.)]
RW_LAWN=[(304.6,-10.6),(310.3,-10.),(312.,-15.),(311.2,-24.),(308.6,-33.6),(306.4,-35.6),(304.4,-34.),(303.4,-22.)];RW_DISCS=[(307.6,4.2,1.35),(311.1,-1.1,1.3),(306.2,-5.2,1.25)]
TREES_OUT+=[RW_SQUARE,RW_NORTH,[(383.,-38.),(414.,-38.),(413.,-26.),(383.,-28.)],[(300.9,-39.6),(300.9,-33.),(310.,-33.),(310.,-39.2)]]     # open square, terrace and ramp: no trees in the photographs
PROPS_OUT+=[RW_NORTH,RW_BANK,RW_PLANTER,[(321.,-33.),(386.,-30.),(386.,-37.6),(321.,-39.2)]]
SOLIDS_ADD=[RW_NORTH,RW_BANK,RW_PLANTER]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _MMMP
    def _mengmw():
        put('walk',_MMMP(_MMM2(MMW_FRONT)).buffer(0),'g_slab_cool',0.,3.46)                                             # pale granite slabs up to the kerb [C] [V9]
        put('walk',_MMMP(_MMM2([(3.7,-28.6),(12.6,-29.2),(18.6,-28.8),(24.6,-27.),(24.6,-20.6),(28.6,-20.),(28.6,-29.5),(16.,-31.),(3.7,-30.6)])).buffer(0),'g_concrete',0.,3.46)
        put('lawn2',_MMMP(_MMM2(MMW_SOUTH)).buffer(0),'g_lawn_dry',.05,3.46)                                            # beds under the small trees [V57]
    PATCH.append(_mengmw)
    def _mengmw_renwen():
        from shapely.geometry import Point as _MPt
        for q in[_MMMP(RW_LAWN).buffer(.8).buffer(-.8)]+[_MPt(x,y).buffer(r,quad_segs=8) for x,y,r in RW_DISCS]:put('lawn2',q,'g_lawn',.07,3.2);put('walk',q.buffer(.16),'g_granite',.05,3.2)   # lawns with a pale kerb in the square [cw7] [cw3] [W]
        put('walk',_MMMP(RW_SQUARE).buffer(0),'g_brick_red',0.,3.2)                                                # red-brown pavers of the square, right under the upper storeys
    PATCH.append(_mengmw_renwen)
