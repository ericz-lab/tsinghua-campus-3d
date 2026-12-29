"""Ground, trees and obstacles round 主校门, 西门 and 南门 (models: b_gates.py; evidence: research/b_gates.md). Executed by lay_ground.py (PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H), lay_props.py (PROPS_OUT, PROPS_IN)
and make_place.py (SOLIDS). World metres. Outlines from the satellite picture (+-.3 m), the south gate from OSM and street pictures (+-1.5 m)."""
import math as _m
GW=(-767.2,-423.4);GM=(710.73,-799.8);GI=(710.6,-828.7);GS=(378.0,-1010.5)                # west gate, main gate, disc of the name stone, south gate
_gw=lambda u,v:(round(GW[0]+v,3),round(GW[1]-u,3))                                          # frame of the west gate: u to the right seen from the road, v inwards
_ge=lambda u,v:(round(GM[0]+u,3),round(GM[1]+.40+v,3));_gv=lambda u,v:(round(GM[0]-u,3),round(GM[1]-.35+v,3))      # east and west half of the main gate
_gs=lambda u,v:(round(GS[0]+u,3),round(GS[1]+v,3))
_gr=lambda f,a,b,c,d:[f(a,c),f(b,c),f(b,d),f(a,d)]
G_PIER=(6.42,9.93,-3.5,3.5)
G_E=[(9.6,-1.75),(14.5,-1.75),(16.4,-2.75),(18.75,-3.0),(18.75,-3.75),(22.9,-3.45),(21.2,2.6),(19.4,2.6),(19.4,9.2),(15.2,9.2),(15.2,2.6),(9.6,2.6)]
G_W=[(9.6,-1.95),(15.3,-1.95),(17.0,-2.65),(20.1,-3.65),(20.1,-4.75),(24.9,-4.75),(24.9,2.6),(24.4,2.6),(24.4,8.2),(17.4,8.2),(17.4,2.6),(9.6,2.6)]
TREES_OUT=[[(-815.,-455.),(-764.,-447.),(-762.,-433.),(-757.,-431.),(-757.,-415.),(-761.,-405.),(-768.,-396.),(-815.,-396.)],[(683.,-789.),(700.,-789.),(704.,-767.),(700.5,-767.),(700.5,-712.),(720.5,-712.),(720.5,-767.),(742.,-785.),(742.,-812.),(734.,-862.),(719.5,-862.),(719.5,-877.),(699.5,-877.),(699.5,-862.),(690.,-862.),(683.,-812.)],
  [(361.,-997.),(395.,-997.),(397.,-1034.),(396.,-1060.),(367.,-1060.),(361.,-1034.)]]
TREES_R={}
def _hedge(P,h,z=.05,step=1.9):
    """row of clipped hedge pieces (2 m each) along the line P"""
    o=[]
    for (xa,ya),(xb,yb) in zip(P,P[1:]):
        l=_m.dist((xa,ya),(xb,yb));n=max(1,round(l/step));r=_m.degrees(_m.atan2(yb-ya,xb-xa))
        for i in range(n):
            x,y=round(xa+(xb-xa)*(i+.5)/n,2),round(ya+(yb-ya)*(i+.5)/n,2);o.append(('hedge_box#%d'%(i%2),x,y,h,z));TREES_R[(x,y)]=round(r,1)
    return o
_GT=[*[('juniper#%d'%v,*_gw(u,w),h,0.) for u,w,h,v in ((-9.1,-1.9,10.2,2),(-12.4,-2.6,11.4,2),(-14.9,-1.6,9.4,1),(9.2,-1.7,11.0,2),(11.6,-2.9,8.4,2),(13.9,-1.8,9.6,0),(16.4,-3.0,7.6,1),(8.3,6.2,8.2,1),(-19.5,-3.4,9.0,2),(19.8,-2.6,8.4,1))],   # old crooked junipers beside the pylons (photos 2011, 2017, 2019, 2023)
  ('sophora#0',-758.6,-414.4,9.6,.05),('sophora#1',-755.4,-434.,10.2,.05),
  *[('juniper#0',x,y,h,.05) for x,y,h in((728.7,-786.8,12.6),(732.6,-787.2,12.2),(736.4,-787.8,13.8),(740.2,-788.6,12.4),(737.2,-797.8,9.5),(738.9,-803.6,8.6))],            # conifers behind the east wing (2013, 2025)
  *[('juniper#0',x,y,h,.05) for x,y,h in((686.4,-787.4,11.8),(690.3,-786.6,12.0),(694.2,-787.6,9.8),(682.6,-792.,11.))],*[('plane#%d'%v,x,y,h,.05) for x,y,h,v in((689.0,-777.8,22.,0),(696.0,-772.6,19.5,1),(681.5,-781.5,22.5,2),(675.,-790.,20.,0),(724.6,-787.,11.5,1),(730.,-776.,15.,1))],
  *[('plane#%d'%(i%3),x+.25*(i%2),-764.5+10.4*i,h,0.) for i,h in enumerate((19.4,18.2,20.,18.8,19.2,18.)) for x in(702.6,718.6)],                                             # two rows of planes along the drive (2025)
  *[('redpine#%d'%v,x,y,h,.05) for x,y,h,v in((704.8,-852.4,8.2,1),(709.6,-850.8,9.0,2),(714.4,-852.8,8.4,0),(706.6,-857.6,9.6,2),(712.0,-857.2,10.2,1),(716.2,-859.6,8.6,2),(704.0,-862.8,8.8,0),(709.2,-863.4,9.8,1),(714.0,-865.4,9.2,2),(706.4,-869.0,8.6,2),(711.6,-870.4,8.8,0))],         # broad pine grove, crowns from y -847 to -873 (satellite; photographs 2019 and later)
  *[('rose#%d'%(i%2),701.6+1.18*i+.25*(i%3),-846.6-.55*(i%2)-.10*abs(i-7),1.65+.14*(i%3),.10) for i in range(14)],*[('rose#%d'%(i%2),702.4+1.9*i,-848.4-.3*(i%2),1.5,.10) for i in range(8)],         # rose bushes along the front of the bed (2019)
  *_hedge([(735.2,-804.0),(737.4,-807.4),(739.2,-811.6)],.85),*_hedge([(685.9,-804.9),(688.4,-804.9)],.95),*_hedge([(691.0,-807.3),(687.9,-810.6),(685.7,-814.6),(684.7,-818.8)],.85),                     # clipped hedges beside the outer blocks and in the curved bed of the west forecourt (2013, 2019; satellite)
  *[('shrub_ball#%d'%(i%2),734.2+1.3*i,-803.2-1.6*i,1.15,.05) for i in range(3)],
  *[('juniper#%d'%v,*_gs(u,w),h,.05) for u,w,h,v in((-8.6,6.4,9.2,0),(-11.6,8.2,7.4,1),(8.8,6.2,9.4,0),(11.6,7.0,10.6,2),(14.2,5.8,9.6,0),(-14.2,6.8,8.2,1))],                                   # conifers behind the lodges (2017, 2019)
  *[('sophora#%d'%v,*_gs(u,w),h,.05) for u,w,h,v in((-11.8,-9.4,9.4,0),(-12.2,-17.8,10.,1),(-11.6,-27.,9.6,2),(12.6,-9.,9.2,1),(13.2,-19.4,9.8,0))],
  *[q for s in(-1,1) for w in(0,.9) for q in _hedge([_gs(s*(5.1+w),9.2+w),_gs(s*(5.1+w),23.6)],1.15,.12)],*[q for s in(-1,1) for w in(0,.9) for q in _hedge([_gs(s*5.6,8.75+w),_gs(s*10.8,8.75+w)],1.15,.12)],         # hedge beds on both sides of the drive inside the gate (2018, 2019)
  *_hedge([_gs(-7.6,-25.6),_gs(-8.6,-36.)],.75,.08),*_hedge([_gs(9.6,-25.6),_gs(10.8,-36.)],.75,.08)]                                                                # and beside the lanes south of the toll islands (2019)
TREES_IN_H=[(k,round(x,2),round(y,2),h,z) for k,x,y,h,z in _GT]
PROPS_OUT=[[(-812.,-452.),(-757.,-446.),(-757.,-398.),(-812.,-398.)],[(684.,-796.),(740.,-796.),(740.,-850.),(684.,-850.)],[(362.,-1003.),(395.,-1003.),(396.,-1036.),(362.,-1036.)]]
PROPS_IN=[('person_stand_01',*_gw(-3.0,-4.6),0.,270.,1.),('person_walk_08',*_gw(1.2,-8.6),0.,95.,1.),('person_walk_05',*_gw(5.1,-2.4),0.,262.,1.),('person_walk_03',704.9,-823.4,.0,120.,1.),('person_walk_12',717.6,-834.6,0.,160.,1.),('person_walk_11',697.6,-801.,0.,185.,1.),('person_walk_06',*_gs(5.,2.2),0.,5.,1.)]
_gsq=lambda x,y,r=.55:[(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)]
SOLIDS_FOR=1128051495
SOLIDS=[_gr(_gv,*G_PIER),[_gv(*p) for p in[(12.8,-.25)]+G_W[2:-1]+[(12.8,2.6)]]]
SOLIDS_E=[_gr(_ge,*G_PIER),[_ge(*p) for p in[(12.8,-.25)]+G_E[2:-1]+[(12.8,2.6)]]]          # for 1128051496, see patch_gates2.py
SOLIDS_ADD=[_gr(_gw,s*a,s*e,-1.35,1.35) for s in(-1,1) for a,e in((2.16,4.41),(5.85,7.41))]+[_gr(_gw,s*7.41,s*16.6,-.4,.4) for s in(-1,1)]+[_gsq(*_gw(s*7.95,-5.),.8) for s in(-1,1)]+[_gr(_gw,-16.2,-8.6,.9,4.9),_gr(_gw,8.,14.,1.2,4.2)]
SOLIDS_ADD+=[[(-780.6,-430.9),(-780.2,-430.9),(-780.2,-411.7),(-780.6,-411.7)],[(706.9,-829.2),(714.3,-829.2),(714.3,-828.2),(706.9,-828.2)]]
SOLIDS_ADD+=[_gr(_gs,s*a,s*e,-1.55,1.55) for s in(-1,1) for a,e in((3.38,4.12),(5.88,6.62))]+[_gr(_gs,s*7.35,s*14.6,-1.7,1.9) for s in(-1,1)]+[_gr(_gs,x-.62,x+.62,-16.4,-9.4) for x in(-3.6,1.45)]+[_gr(_gs,-15.3,-14.5,-26.,0.)]
SOLIDS_ADD+=[_gsq(*_gw(-3.4+1.47*i,-4.7),.6) for i in range(5)]+[_gr(_gw,10.2,13.0,-4.4,-3.4)]+[_gr(_gw,-14.8,-4.55,-7.5,-7.3),_gr(_gw,-4.7,-4.5,-7.4,-4.0),_gr(_gw,5.15,15.8,-7.5,-7.3),_gr(_gw,5.1,5.3,-7.4,-4.0)]          # urns, screen and fences before the west gate
SOLIDS_ADD+=[_gr(_gs,s*4.35,s*11.,8.,10.6) for s in(-1,1)]+[_gr(_gs,s*4.35,s*6.6,10.6,24.) for s in(-1,1)]+[[(700.6,-845.1),(718.,-845.1),(718.6,-875.3),(700.4,-875.3)]]                                                          # hedge beds inside the south gate, pine bed of the main gate
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _GP,Point as _GPo,LineString as _GL,box as _Gb
    _gp=lambda L:_GP(L).buffer(0)
    _gfoot=unary_union([_gp(_gr(_ge,*G_PIER)),_gp(_gr(_gv,*G_PIER)),_gp([_ge(*p) for p in G_E]),_gp([_gv(*p) for p in G_W]),*[_gp(_gr(_gs,s*7.35,s*14.6,-1.7,1.9)) for s in(-1,1)],_gp(_gr(_gw,-16.2,-8.6,.9,4.9)),_gp(_gr(_gw,8.,14.,1.2,4.2))])
    bld=bld.difference(_Gb(684.,-808.,740.,-786.)).union(_gfoot)                              # the two OSM outlines lie 2 m too far east (satellite)
    def _gates():
        # ---- main gate: turf disc, granite ring, paving of red-brown brick panels between pale granite bands (2019 photographs), drives, forecourts of banded brick
        c=_GPo(*GI);put('court',c.buffer(6.35,quad_segs=24),'gt_turf',.012);put('paving',c.buffer(7.9,quad_segs=24),'g_slab_axis',0)
        put('plant',_gp([(700.9,-846.6),(701.6,-845.4),(716.8,-845.4),(717.7,-846.6),(718.3,-875.),(700.7,-875.)]),'g_litter',.10)
        put('paving',_gp([(700.6,-846.5),(701.5,-845.1),(716.9,-845.1),(718.,-846.5),(718.6,-875.3),(700.4,-875.3)]),'g_granite',.12)
        put('paving',c.buffer(10.35,quad_segs=24).union(_gp([(700.4,-829.),(720.9,-829.),(720.9,-846.),(721.6,-875.3),(700.2,-875.3)])),'g_brick_redband',0)
        put('asphalt',_gp([(704.31,-794.),(704.31,-803.8),(701.2,-804.6),(697.4,-809.6),(694.7,-816.),(693.9,-825.),(693.6,-860.),(733.4,-860.),(731.6,-850.),(729.,-838.),(726.2,-826.),(723.7,-815.5),(721.4,-809.6),(718.4,-804.4),(717.15,-803.),(717.15,-794.)]),'g_asphalt',-.012)
        put('asphalt',_gp([(704.2,-794.),(717.3,-794.),(717.8,-784.),(703.6,-784.)]),'g_asphalt',-.012)
        put('paving',_gp([(686.,-803.),(701.3,-803.),(701.2,-804.6),(697.4,-809.6),(694.7,-816.),(694.,-825.),(693.8,-832.4),(686.6,-832.4),(686.6,-816.),(688.6,-809.)]),'g_brick_redband',0)
        put('paving',_gp([(717.2,-802.6),(733.8,-802.),(738.6,-812.),(739.6,-823.),(725.7,-824.),(723.7,-815.5),(721.4,-809.6),(718.4,-804.4)]),'g_brick_redband',0)
        put('paving',_gp([_gv(9.93,-2.),_gv(9.93,9.),_gv(17.4,9.),_gv(17.4,-2.)]),'g_brick_redband',0);put('paving',_gp([_ge(9.93,-2.),_ge(9.93,9.),_ge(15.2,9.),_ge(15.2,-2.)]),'g_brick_redband',0)
        L=lambda a,e,w=.15:_GL([a,e]).buffer(w/2,cap_style='flat')
        hatch=[L((707.6+.42*i,-806.6-1.15*i),(712.6-.42*i+2.*(i/5),-804.6-1.15*i),.22) for i in range(6)]
        mark('g_paint_white',-.007,L((704.8,-797.9),(709.5,-797.9),.3),L((709.6,-790.),(709.6,-805.),.15),L((709.6,-805.),(706.6,-813.6)),L((709.6,-805.),(714.2,-812.4)),*[h.intersection(_gp([(709.6,-805.),(706.6,-813.6),(714.2,-812.4)])) for h in hatch])
        # ---- west gate: forecourt and passages asphalted, brown brick footway, 中关村北大街 with two crossings and red strips for bicycles beside them
        put('asphalt',_gp([(-777.4,-441.),(-777.4,-405.),(-768.,-405.),(-766.9,-407.2),(-766.9,-414.),(-756.5,-414.),(-756.5,-432.6),(-766.9,-432.6),(-766.9,-440.2),(-768.,-441.)]),'g_asphalt',-.012)
        put('asphalt',_Gb(-781.2,-439.,-777.4,-405.6),'gr_cycdark',-.012);put('paving',_gp([(-781.2,-470.),(-781.2,-375.),(-777.4,-375.),(-777.4,-470.)]),'g_brick_brown',0,90);put('paving',_gp([(-777.4,-405.),(-777.4,-396.),(-768.6,-396.),(-768.,-405.)]),'g_brick_brown',0,90);[put('asphalt',_Gb(-806.,a,-781.2,e),'gr_cycdark',-.012) for a,e in((-413.6,-410.6),(-432.6,-429.6))];put('paving',_gp([(-777.4,-441.),(-768.,-441.),(-768.6,-447.),(-777.4,-449.)]),'g_brick_brown',0,90)
        put('asphalt',_gp([(-806.,-470.),(-781.2,-470.),(-781.2,-375.),(-806.,-375.)]),'g_asphalt',-.012)
        bars=lambda y,l:[_Gb(-781.9-1.05*i-.45,y-l/2,-781.9-1.05*i,y+l/2) for i in range(22)]
        mark('g_paint_white',-.007,*bars(-408.3,4.2),*bars(-435.2,4.8),_Gb(-793.4,-405.2,-782.,-404.9),_Gb(-805.4,-439.4,-794.,-439.1),*[_Gb(-777.0,-419.8-1.0*i-.45,-774.0,-419.8-1.0*i) for i in range(9)],*[_Gb(-793.75,y,-793.6,y+4.) for y in(-469.,-461.,-453.,-445.,-402.,-394.,-386.)])
        mark('g_paint_lattice',-.007,_Gb(-793.95,-470.,-793.83,-439.4),_Gb(-793.52,-405.,-793.4,-375.))
        # ---- south gate: drive under the canopy, toll lanes, footways of grey brick on both sides
        put('asphalt',_gp([_gs(-5.88,-2.6),_gs(-5.88,6.),_gs(5.88,6.),_gs(5.88,-2.6),_gs(7.3,-2.6),_gs(6.3,-8.),_gs(7.6,-24.),_gs(9.4,-50.),_gs(-4.4,-50.),_gs(-6.8,-24.),_gs(-7.35,-2.6)]),'g_asphalt',-.012)
        put('paving',_gp([_gs(-14.6,-1.7),_gs(-5.88,-1.7),_gs(-5.88,-2.6),_gs(-7.35,-2.6),_gs(-6.8,-24.),_gs(-5.6,-37.),_gs(-14.8,-37.),_gs(-14.8,-8.)]),'g_brick_grey',0,5)
        put('paving',_gp([_gs(5.88,-1.7),_gs(14.6,-1.7),_gs(15.6,-8.),_gs(16.4,-23.),_gs(7.6,-24.),_gs(6.3,-8.),_gs(7.3,-2.6),_gs(5.88,-2.6)]),'g_brick_grey',0,5)
        for s in(-1,1):put('paving',_gp(_gr(_gs,s*5.88,s*7.35,-1.7,6.)),'g_brick_grey',0,5)
        mark('g_paint_white',-.007,*[_GL([_gs(*a),_gs(*e)]).buffer(.075,cap_style='flat') for a,e in(((.7,-17.2),(1.2,-25.)),((2.3,-17.2),(3.4,-25.)),((1.2,-25.),(3.4,-25.)),((.9,-19.),(2.4,-19.)),((1.,-21.),(2.7,-21.)),((1.1,-23.),(3.,-23.)),((-6.4,-3.4),(6.,-3.4)))])
    PATCH.append(_gates)
