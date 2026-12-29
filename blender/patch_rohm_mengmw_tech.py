"""罗姆楼 and 蒙民伟科技大楼: the ground close to both. Executed by lay_ground.py (HOLES, PATCH), read by lay_trees.py (TREES_OUT, TREES_IN_H), make_place.py (SOLIDS_ADD), lay_props.py (PROPS_OUT, PROPS_IN).
b_rohm_mengmw_tech.py builds what is not flat (steps, terrace, falling court lawn, sunken yard) and takes the outlines from here.
Frames: names ending in _W are world; rw() = frame of 155287911, mw() = frame of 451335314, ax() = 罗姆楼 seen from the corner: t across the entrance to the north-east, d outwards from the drum centre to the south-east.
Evidence: [406] [009] [381] [407] [010] [061] [199] [1000] photos and [S] satellite, see research/b_rohm_mengmw_tech.md"""
import math as _m
def _fr(c,a):
    a=_m.radians(a);return lambda x,y:(round(c[0]+x*_m.cos(a)-y*_m.sin(a),3),round(c[1]+x*_m.sin(a)+y*_m.cos(a),3))
rw=_fr((1002.2,185.5),2.3236);mw=_fr((976.5,284.7),1.556)
RC=(3.7,-6.6);RR=15.3;_q=_m.sqrt(.5)
def ax(t,d):return (RC[0]+(t+d)*_q,RC[1]+(t-d)*_q)                                # corner frame -> building frame
def pol(cx,cy,t,r):t=_m.radians(t);return cx+r*_m.cos(t),cy+r*_m.sin(t)
# ---------------------------------------------------------------- 罗姆楼: round forecourt cut into the terrace, steps on its inner arc [S] [010] [407]
RPD=25.46;RPR=9.5;RPN=5;RPT=.37;RPA=64.                       # plaza circle: distance of its centre from the drum, radius at the foot of the steps, steps, tread, half angle of the arc
def rstep(phi,r):p=_m.radians(phi);return ax(r*_m.sin(p),RPD-r*_m.cos(p))
def RBOWL(t):return 47.                                        # outer edge of the falling court lawn, rays from the drum centre
def bowl(r,t):
    """level of the court lawn at distance r from the drum centre in direction t: 2.3 m down at the terrace, soon up again to the north, late along the west wing, whose basement shows to its end [061] [1000]"""
    a=RR+1.;u=max(0.,min(1.,(r-a)/(RBOWL(t)-a)));K=((80,.65),(126,.6),(145,1.1),(160,2.4),(172,3.8),(190,4.));p=K[-1][1]
    for (t0,p0),(t1,p1) in zip(K,K[1:]):
        if t0<=t<=t1:p=p0+(p1-p0)*(t-t0)/(t1-t0);break
    z=-2.33*(1-u**p)+.03;x,y=RC[0]+r*_m.cos(_m.radians(t)),RC[1]+r*_m.sin(_m.radians(t))
    return min(.03,z+1.5*_m.exp(-(x+34.8)**2/16-(y+2.)**2/7))        # small rise at the foot of the ramp
_cl=lambda p:(min(2.9,p[0]),max(-5.8,p[1]))
RM_COURT=[_cl(pol(*RC,89+93*i/30,RBOWL(89+93*i/30))) for i in range(31)]+[_cl(pol(*RC,182-93*i/30,RR+.2)) for i in range(31)]
# ---------------------------------------------------------------- 蒙民伟: light well and sunken yard along the south foot of the north slab [536] [534] [996]
# fitted: [536] stands at (11.2,-6.1) looking north, [106] at (-60,-56), [534] near (-13,15), slabs and 9 m columns as scale; the round bed also on [S]
MY_DOOR=10.1;MY_BR=(7.7,12.4)                                 # door of the north slab, bridge to it
MY_P=(-16.7,25.6);MY_PR=8.73;MY_PA=(192.,347.);MY_V=(-25.2,-8.2)      # curved clear pavilion: centre, radius, angles; its ends at the wall
MY_BED=(8.,12.9);_c=MY_BED;MY_S=(9.5,12.3)
_t1=-27.;MY_T1=_t1;MY_ST=(_c,6.6,8.3,-55.,-3.)                # stair round the bed: centre, inner and outer radius, from, to
_pa=[pol(*MY_P,346.5-(346.5-295.)*i/5,MY_PR) for i in range(6)]
MY_A=[(-13.,9.5),(-4.5,11.2),(4.3,12.3),(5.3,16.2),(MY_BR[0],19.4),(MY_BR[0],23.8)]+_pa
_ri=_m.degrees(_m.acos((12.4-_c[0])/6.6));_pb=[pol(*_c,_ri+(-55.-_ri)*i/8,6.6) for i in range(9)];_pc=[pol(*_c,-55+(_t1+55)*i/3,8.3) for i in range(4)]
_a0=_m.degrees(_m.atan2(_pc[-1][1]-.3,_pc[-1][0]-29.5));_r0=_m.dist(_pc[-1],(29.5,.3));_a1=_m.degrees(_m.acos(-4.6/_r0));_pd=[pol(29.5,.3,_a0+(_a1-_a0)*i/5,_r0) for i in range(1,6)]
MY_B=[(12.4,23.8),(12.4,19.4)]+_pb+_pc+_pd+[(24.9,23.8)];MY_MOUTH=2+len(_pb)-1
MY_LAMPS=[(3.9,5.6),(3.9,-4.2),(-8.5,5.6),(-8.5,-4.2),(-21.,.7)]
def _ded(q):
    o=[]
    for p in q:
        if not o or _m.dist(o[-1],p)>.05:o.append(p)
    return o if _m.dist(o[0],o[-1])>.05 else o[:-1]
RM_COURT=_ded(RM_COURT)
RM_HOLES_W=[[rw(*p) for p in RM_COURT],[mw(*p) for p in MY_A],[mw(*p) for p in MY_B]]
# ---------------------------------------------------------------- flat ground, first come first served: (kind of lay_ground, material, z, outline in world)
_ell=lambda c,a,b,r,n=28:[(c[0]+a*_m.cos(2*_m.pi*i/n)*_m.cos(r)-b*_m.sin(2*_m.pi*i/n)*_m.sin(r),c[1]+a*_m.cos(2*_m.pi*i/n)*_m.sin(r)+b*_m.sin(2*_m.pi*i/n)*_m.cos(r)) for i in range(n)]
RK=(1034.2,153.7,43.)                                         # the stone: place, turn; pine behind it, a ginkgo on each side [406] [S]
_isl=_ell((1033.5,154.4),7.6,4.1,_m.radians(47))
_R=lambda *q:[rw(*p) for p in q];_M=lambda *q:[mw(*p) for p in q]
RM_LAY=[('lawn2','g_lawn',.05,_isl),
  ('walk','g_slab_granite',0.,_R((7.5,-27.6),(10.6,-24.5),(22.,-13.),(24.6,-10.6),(29.5,-14.6),(33.,-17.),(33.6,-24.),(33.8,-30.),(27.,-37.4),(14.6,-37.2),(11.2,-30.))),     # round forecourt
  ('lawn2','g_lawn',.05,_R((-47.4,-5.8),(2.9,-5.8),(2.9,41.),(-20.,41.),(-46.,30.))),
  ('lawn2','g_lawn',.05,_R((-44.,-24.7),(-44.,-31.5),(6.8,-31.5),(10.6,-30.8),(7.5,-27.6),(3.6,-24.7))),('walk','g_slab_cool',0.,_R((-46.,-31.5),(-46.,-33.8),(12.6,-33.8),(11.2,-30.8),(10.6,-30.8),(6.8,-31.5))),
  ('walk','g_brick_grey',0.,_R((24.4,6.5),(29.,6.5),(29.,40.5),(24.4,40.5))),('lawn2','g_lawn',.05,_R((21.8,-7.8),(24.6,-10.6),(29.5,-14.6),(30.4,-13.8),(30.4,41.),(29.,41.),(29.,6.5),(24.4,6.5),(24.4,41.),(21.8,41.))),
  ('walk','g_slab_cool',0.,_R((30.4,-13.8),(33.,-17.),(33.,43.),(30.4,43.)))]
MM_LAY=[('lawn2','g_lawn',.03,[mw(9.2+4.*_m.cos(_m.pi*i/14),12.+4.*_m.sin(_m.pi*i/14)) for i in range(28)])]          # round bed before the door [536] [S]
MM_LAY+=[('lawn2','g_soil',.03,_M((x,y-.8),(x+w,y-.8),(x+w,y+.8),(x,y+.8))) for y in(-9.,-5.4,-1.8,1.8,5.4,8.) for x,w in((-28.,8.),(-17.,9.),(-5.,7.5)) if not(y>7 and x>-20)]      # strips of planting in the western half [534] [537] [538]
MM_LAY+=[('walk','g_slab_cool',0.,_M((-29.7,-21.6),(29.,-21.6),(29.,23.8),(-31.,23.8),(-31.,-5.)))]+[('walk','g_brick_grey',0.,_M((29.,-21.6),(48.,-21.6),(48.,23.8),(29.,23.8))),('walk','g_slab_cool',0.,_M((-35.,-42.),(-29.7,-42.),(-29.7,41.),(-35.,41.)))]
RM_FLAT=[(k,m,q) for k,m,z,q in RM_LAY[::-1]+MM_LAY[::-1]]
# ---------------------------------------------------------------- trees (kind, x, y, height, ground z, evidence); frames as said
TREES_OUT=[_R((-57.,-8.),(-46.,-8.),(-46.,23.),(-57.,23.)),_R((-46.,-24.),(-46.,-34.),(12.,-34.),(12.,-40.),(27.,-40.),(38.,-33.),(36.,-12.),(31.5,-10.),(31.,43.),(21.,43.),(21.,-6.),(4.,-24.)),_R((-31.,-5.8),(-34.,0.),(-28.,16.),(-12.,28.),(2.9,31.),(2.9,-5.8)),_M((-29.7,-21.6),(41.,-21.6),(41.,21.),(-31.,21.))]
_RT=[('redpine',1031.9,156.9,8.2,.05,'406 009 S'),('ginkgo#0',1030.7,150.6,11.,.05,'406 009'),('ginkgo#1',1036.2,159.2,12.,.05,'406 009')]
def _hz(x,y):return round(bowl(_m.hypot(x-RC[0],y-RC[1]),_m.degrees(_m.atan2(y-RC[1],x-RC[0]))%360),2)
_RL=[('redpine',-12.8,14.4,8.2,'1000'),('redpine',-17.5,12.,8.8,'1000'),('redpine',-20.6,7.4,7.5,'1000'),('redpine',-24.6,8.8,7.,'1000'),('redpine',-8.8,21.5,7.5,'1000'),('redpine',-14.6,20.4,7.,'1000'),('magnolia#0',-31.6,3.2,5.,'061'),('goldenrain#0',-36.5,3.,8.,'1000'),('shrub_ball',-14.,24.,1.5,'1000'),('shrub_ball',-17.8,22.4,1.4,'1000'),('shrub_ball',-26.,14.,1.6,'1000'),('shrub_ball',-36.,7.6,1.3,'1000')]
_RG=[('goldenrain#0' if i%3 else 'crabapple#0',-41.+5.6*i,-28.4+(i%2)*.9,5.2+.5*(i*7%4),'010 406') for i in range(8)]+[('goldenrain#0',26.6,-5.6,5.4,'010 406'),('crabapple#0',27.8,-1.2,4.8,'010'),('goldenrain#0',26.4,3.2,5.6,'010')]+[('hedge_box',-42.+1.9*i,-31.,.8,'406') for i in range(26)]
_MT=[('ginkgo#%d'%((i+k)%2),x+1.4*(k%2),y,7.+.8*((i*5+k)%4),'534 536 537 538') for k,y in enumerate((-9.,-5.4,-1.8,1.8,5.4)) for i,x in enumerate((-26.,-21.6,-15.4,-10.6,-3.4,.3)) if (i+k)%2==0]+[('ginkgo#0',-25.6,8.,8.,'536'),('ginkgo#1',-30.,2.,7.5,'S')]
TREES_IN_H=[(k,x,y,h,z) for k,x,y,h,z,_ in _RT]+[(k,*rw(x,y),h,_hz(x,y)) for k,x,y,h,_ in _RL]+[(k,*rw(x,y),h,.05) for k,x,y,h,_ in _RG]+[(k,*mw(x,y),h,.05) for k,x,y,h,_ in _MT]
# ---------------------------------------------------------------- what stops a walker besides the outlines
_ter=[rw(*rstep(p,RPR+RPN*RPT)) for p in range(-64,65,8)]+[rw(*ax(11.2,20.8)),rw(21.7,-6.6),rw(3.6,-24.6),rw(*ax(-11.2,20.8))]
SOLIDS_ADD=RM_HOLES_W+[_ter,_ell((RK[0],RK[1]),3.2,1.3,_m.radians(RK[2]),12)]+[[mw(*pol(29.5,.3,a,12.2)) for a in range(0,360,20)],[mw(*pol(*MY_P,a,8.9)) for a in range(192,348,15)],[rw(-55.1,-6.6),rw(-47.5,-6.6),rw(-47.5,21.6),rw(-55.1,21.6)]]
PROPS_OUT=TREES_OUT[:4]
PROPS_IN=[('bollard_flex',round(1014.6+1.35*i,2),round(148.9+.03*i,2),0.,0.,1.) for i in range(9)]+[('bollard_flex',1037.2,round(161.8+1.35*i,2),0.,0.,1.) for i in range(7)]+[('camera_pole',1036.9,157.6,0.,220.,1.)]
if 'HOLES' in globals():
    from shapely.geometry import Polygon as _RP_
    HOLES+=[_RP_(q).buffer(0) for q in RM_HOLES_W]
    def _rohm_mengmw():
        for k,m,z,q in RM_LAY:put(k,_RP_(q).buffer(0),m,z,2.32 if m!='g_slab_granite' else 47.3)
        for k,m,z,q in MM_LAY:put(k,_RP_(q).buffer(0),m,z,1.56)
    PATCH.append(_rohm_mengmw)
