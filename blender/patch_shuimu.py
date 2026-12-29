"""水木清華: shore, creek pool, hill, paving, trees and small objects round the pond north of 工字厅. Read by lay_ground.py (HOLES / PATCH / PATCH_WATER), lay_trees.py, lay_props.py (PROPS_OUT, PROPS_IN)
and by b_shuimu.py, which builds the solid pieces (terrace, rocks, hill). World metres. Evidence and what is inferred: research/b_shuimu.md."""
import math as _m
SH_Z=-.55                                                  # water level (LEVEL['pond']+.05 of lay_ground)
SH_GC,SH_GA=(-119.9,-77.6),3.9                             # frame of the 工字厅 compound, as GC, GA in z_gongzi
SH_AX,SH_YC=.8,16.4                                        # terrace frame (u, v): u from the axis of the back hall, v north of its column line
def sh_w(u,v):
    a=_m.radians(SH_GA);x,y=u+SH_AX,v+SH_YC;return (round(SH_GC[0]+x*_m.cos(a)-y*_m.sin(a),3),round(SH_GC[1]+x*_m.sin(a)+y*_m.cos(a),3))
# water edge, CCW: OSM 659826163 as lay_ground drew it, opened under the terrace front and at its two inner corners (ref/gongzi/水木清华堂.JPG), 1-1.5 m less at the east end where path and 自清亭 stand [S]
SH_POND=[(-217.41,-44.15),(-216.95,-45.5),(-215.84,-47.16),(-214.47,-51.12),(-213.24,-52.8),(-212.37,-53.32),(-209.04,-53.57),(-206.68,-53.93),(-204.32,-54.33),(-202,-54.94),(-201.02,-54.74),(-199.21,-53.77),(-197.3,-53.03),(-195.35,-52.08),(-194.38,-52.06),(-191.93,-52.5),(-187.11,-52.74),(-182.03,-52.31),(-174.46,-53.06),(-171.93,-53.05),(-171.55,-52.67),(-169.32,-51.83),(-167.03,-51.22),(-164.69,-51.01),(-162.46,-51.08),(-160.23,-50.96),(-159.27,-51.08),(-158.39,-51.55),(-158.06,-51.49),(-156.49,-51.9),(-153.66,-51.95),(-151.1,-50),(-149.21,-49.67),(-147.29,-49.07),(-145.35,-48.74),(-143.38,-48.9),(-141.7,-49.6),(-140.,-50.5),(-138.6,-51.2),(-137.2,-51.9),(-136.1,-52.7),(-135.4,-53.4),(-134.5,-53.9),(-133.5,-54.5),(-132.4,-55.),(-131.2,-55.6),(-130.6,-56.05),(-129.86,-56.53),(-129.92,-55.47),(-129.67,-55.21),(-111.69,-53.99),(-111.49,-54.04),(-111.38,-54.21),(-111.3,-55.26),(-109.64,-54.55),(-108.52,-53.47),(-108.19,-52.09),(-108.04,-51.92),(-105.18,-51.56),(-104.44,-51.59),(-103.04,-50.75),(-102.73,-50.35),(-100.58,-49),(-98.31,-47.94),(-95.96,-47.05),(-91.05,-45.53),(-90.19,-44.75),(-90.09,-44.37),(-90.4,-41),(-90.2,-36),(-90.6,-31),(-92.4,-27.5),(-92.05,-27.5),(-93.92,-24.23),(-94.59,-23.45),(-98.92,-22.7),(-101.13,-22.51),(-103.32,-22.58),(-103.83,-22.71),(-106.08,-22.94),(-108.43,-22.88),(-111.56,-23.15),(-113.79,-23.21),(-118.19,-22.95),(-120.28,-22.1),(-124.4,-20.69),(-124.87,-20.32),(-131.16,-18.51),(-133.12,-17.54),(-134.52,-17.09),(-138.65,-18.06),(-138.86,-18.78),(-140.91,-20.07),(-142.89,-21.61),(-147.58,-23.42),(-148.45,-23.68),(-150.94,-24.07),(-153.38,-24.68),(-155.82,-25.47),(-160.88,-25.96),(-163.43,-26.12),(-166,-25.96),(-171.25,-26.64),(-173.58,-26.63),(-178.22,-26.13),(-180.56,-25.78),(-185.25,-26.02),(-187.61,-26.33),(-190.3,-26.16),(-192.67,-25.16),(-195.04,-24.4),(-197.46,-24.04),(-199.94,-24),(-202.4,-23.71),(-204.86,-23.35),(-207.25,-22.72),(-208.46,-22.64),(-210.89,-23.39),(-213.07,-24.67),(-213.83,-25.45),(-213.78,-26.52),(-214.08,-29.08),(-214.69,-31.59),(-215.42,-34.05),(-216.29,-36.52),(-216.54,-39.08),(-217.07,-41.62)]
SH_CREEK=[(-83.4,-28.2),(-81.,-27.),(-79.2,-25.4),(-76.6,-23.4),(-74.3,-22.),(-71.,-21.6),(-68.,-20.5),(-65.8,-18.7),(-66.3,-17.3),(-69.,-17.),(-72.,-17.7),(-74.5,-18.6),(-77.,-20.2),(-80.,-22.6),(-82.6,-24.6),(-84.4,-26.6)]     # pool with the rock fall (聞亭與清華校河.jpg)
# ------------------------------------------------------------------ the hill: foot line and height
SH_FOOT=[(-212.,-14.5),(-207.,-17.5),(-200.,-19.5),(-191.,-21.8),(-186.,-20.8),(-180.,-21.2),(-173.,-21.2),(-166.,-22.4),(-157.,-22.),(-150.,-20.),(-145.5,-17.3),(-142.6,-13.2),(-136.5,-10.6),(-125.4,-14.6),(-114.6,-14.6),(-106.4,-9.3),(-103.4,-8.9),(-96.,-13.6),(-90.,-17.6),(-85.8,-22.4),(-82.,-22.4),(-79.4,-20.6),(-75.,-17.2),(-72.,-16.2),(-69.,-15.4),(-65.4,-15.8),(-63.6,-18.4),(-58.,-20.),(-52.,-18.),(-49.5,-10.),(-49.,2.),(-51.,13.),(-60.,18.),(-85.,14.6),(-100.,14.),(-118.,12.),(-135.,10.6),(-150.,9.),(-172.,6.2),(-190.,3.6),(-200.,1.),(-203.5,-2.),(-206.,-6.),(-211.,-10.)]
SH_WEN=(-65.5,-10.5,4.65)                                  # 闻亭: place from [S] and the distance in 聞亭與清華校河.jpg, floor level from the horizon in the same picture
SH_BUMP=[(-181.,-1.,26.,9.,1.7),(-183.,-14.5,10.,5.,1.15),(-124.,-6.,14.,8.,1.9),(-66.,-6.,20.,15.,3.5),(-92.,4.,14.,8.,1.3)]        # centre, half widths, height above the 1.25 m base
_SE=[(a,b) for a,b in zip(SH_FOOT,SH_FOOT[1:]+SH_FOOT[:1])]
def _sd(x,y):
    """distance to the foot line, positive on the hill"""
    d=1e9;ins=False
    for (ax,ay),(bx,by) in _SE:
        dx,dy=bx-ax,by-ay;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)));d=min(d,_m.hypot(x-ax-t*dx,y-ay-t*dy))
        if (ay>y)!=(by>y) and x<ax+(y-ay)*dx/dy:ins=not ins
    return d if ins else -d
def HILL_Z(x,y,raw=False):
    """level of the hill; None (raw: a negative number) outside its foot line"""
    if not(-214<x<-47 and -24<y<20):return -9. if raw else None
    d=_sd(x,y)
    if d<=0:return .6*d if raw else None
    H=1.25+sum(h*_m.exp(-((x-a)/p)**2-((y-b)/q)**2) for a,b,p,q,h in SH_BUMP);r=_m.hypot(x-SH_WEN[0],y-SH_WEN[1]);z=.02+.52*d+(.30 if d>1 else .30*d)*_m.exp(-((x+72)/9)**2-((y+14)/6)**2)*2
    k=.9;h=max(k-abs(H-z),0)/k;z=min(H,z)-h*h*k*.25;w=max(0,min(1,(6.4-r)/3.2));w=w*w*(3-2*w);return z*(1-w)+(SH_WEN[2]-.02)*w
def LAND_Z(x,y):
    z=HILL_Z(x,y);return .05 if z is None else max(.05,z)
# ------------------------------------------------------------------ paths (centre lines, width). Those on the hill are draped by b_shuimu.py
SH_EAST=[(-105.,-10.9),(-97.,-16.1),(-92.6,-19.8),(-88.9,-25.6),(-88.2,-31.),(-88.4,-38.),(-87.,-44.),(-84.2,-47.4)]            # pond side of 自清亭 (white line on [S]); OSM runs it through the pavilion
SH_HILLP=[([(-201.,-5.),(-189.,-3.),(-177.,-4.),(-167.,-5.),(-158.,-4.),(-149.,-2.)],1.9),([(-149.,-2.),(-142.,-8.),(-136.,-13.)],1.9),([(-149.,-2.),(-137.,2.),(-115.,2.),(-106.,-4.),(-105.,-11.)],1.9),([(-201.,-5.),(-206.,7.)],1.9),([(-212.,-11.),(-201.,-5.)],1.9),
  ([(-62.6,-24.),(-60.6,-19.8),(-61.4,-15.6),(-63.4,-12.6)],1.3)]                                                                 # last one: trodden way up to 闻亭 (earth slope in 聞亭與清華校河.jpg; its line is inferred)
SH_ZHU=(-180.3,-24.3)                                       # 朱自清像, facing SSE over the water (three photos)
SH_ZIQ=(-84.35,-35.1)                                         # 自清亭 [S], open towards the pond
SH_PLAT=(-136.2,-21.4)                                      # paved lookout in the water, with the standing stones beside it
SH_LAND=(-188.8,-51.5)                                      # small marble landing (水木清華池.jpg)
def _bx(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
# ------------------------------------------------------------------ trees: (kind#variant, x, y, height, ground level). Seen = in a photo, positions from the solved cameras or from the picture beside known things
_W=[('willow#1',-138.9,-52.6,16.5),('willow#0',-104.2,-53.2,14.6),('willow#1',-94.6,-48.8,15.2),('willow#0',-89.4,-48.2,12.5),('willow#1',-157.,-53.2,13.5),('willow#0',-171.,-54.4,12.5),('willow#1',-186.5,-54.2,14.),('willow#0',-205.,-56.4,13.),   # south shore, leaning over the water; heights from the solved cameras (17-19 m read, kept a little lower)
    ('willow#1',-171.,-24.4,14.5),('willow#0',-157.6,-23.6,12.5),('willow#1',-106.5,-20.2,12.5),('willow_hk#0',-96.4,-20.6,11.5),('willow#0',-219.,-32.,12.)]                                                        # north shore and the west end
_E=[('juniper#2',-178.4,-20.6,10.5),('juniper#0',-184.6,-18.4,11.),('juniper#1',-190.,-13.,11.5),('juniper#2',-168.,-14.5,12.),('juniper#0',-154.,-13.,11.),('juniper#1',-126.5,-8.6,11.5),('juniper#2',-86.6,-12.4,11.),('juniper#0',-59.4,-17.,9.),
    ('redpine#0',-174.,-9.5,11.5),('redpine#1',-162.,-9.8,12.),('redpine#0',-147.,-8.6,11.),('redpine#1',-120.,-2.,12.),('redpine#0',-131.,-3.6,11.),('redpine#1',-101.,-1.,11.),('redpine#0',-79.,-10.,10.5),('redpine#1',-54.,-5.,11.),
    ('arborvitae#0',-195.,-17.,8.5),('arborvitae#1',-163.,-19.,8.),('arborvitae#0',-117.,-11.6,8.5),('arborvitae#1',-94.,-10.,8.),('juniper#1',-199.,-16.,10.5),('juniper#0',-193.6,-19.4,9.),('juniper#2',-160.6,-16.6,11.5),('juniper#1',-150.6,-15.2,10.),('juniper#0',-173.4,-15.6,12.),('arborvitae#0',-187.,-15.6,9.),('juniper#2',-81.6,-17.6,9.5),('juniper#1',-73.4,-9.4,11.),('juniper#0',-61.,-6.4,10.)]
_B=[('sophora#1',-70.8,-13.6,11.),('ash#0',-76.,-15.4,10.),('goldenrain#0',-64.6,-21.6,9.5),('elm#0',-71.4,-26.4,11.),('goldenrain#1',-79.,-39.8,9.),('ash#1',-77.8,-32.,11.),('maple#0',-68.,-30.5,8.),('sophora#0',-55.6,-13.,11.5),
    ('sophora#1',-129.3,-79.2,14.5),('elm#0',-141.6,-73.6,15.),('redpine#1',-103.2,-71.8,12.6),('juniper#0',-102.8,-66.6,11.),('sophora#2',-148.6,-66.2,12.5),
    ('sophora#0',-71.6,-35.6,14.5),('ash#0',-66.4,-28.2,13.5),('elm#0',-74.6,-44.2,14.5),('ash#1',-88.6,-15.6,12.5),('sophora#1',-60.8,-23.8,12.5),('ash#0',-55.6,-26.6,13.5),('sophora#2',-49.4,-21.6,13.),('elm#0',-66.6,-37.4,13.5),('sophora#0',-46.4,-12.,12.5),('ash#1',-80.4,-51.4,13.),('goldenrain#0',-84.4,-43.,8.5),        # pale crowns east of the pond [S]; they hide 大礼堂 up to its dome (水木清華池.jpg)
    ('sophora#1',-223.6,-41.6,13.),('ash#0',-229.6,-34.8,13.5),('sophora#2',-230.6,-47.4,13.),('elm#0',-224.2,-55.6,12.5)]                       # crowns above the roof of the back hall (tp_hall_lotus, off_shuimu)
_S=[('lilac#0',*sh_w(-11.6,2.5),2.4),('lilac#1',*sh_w(11.8,2.4),2.4),('lilac#0',*sh_w(-10.7,1.2),2.1),('lilac#1',*sh_w(10.8,1.1),2.1),                                                    # yellow-green shrubs at both ends of the terrace
    ('juniper#0',-236.6,-34.4,12.),('juniper#1',-243.4,-33.,11.),('juniper#2',-243.,-38.6,12.),('arborvitae#0',-238.6,-50.2,11.),('juniper#0',-243.2,-52.4,12.),('juniper#1',-234.8,-51.4,11.5),('juniper#2',-233.6,-43.2,12.),('arborvitae#1',-229.4,-51.8,11.),('juniper#1',-236.4,-56.2,11.),('juniper#0',-229.,-61.,11.5),        # dark evergreen wood west of the pond [S], Moonlit_pond
    ('forsythia#0',-79.8,-19.6,2.),('forsythia#0',-84.6,-22.8,1.8),('forsythia#0',-176.8,-17.6,2.4),('forsythia#0',-172.6,-19.4,2.2),('lilac#0',-187.4,-19.,2.6),('lilac#1',-165.4,-20.4,2.4),('lilac#0',-151.4,-18.4,2.4),('forsythia#0',-62.8,-16.6,1.7),
    ('forsythia#0',-81.6,-39.,1.8),('lilac#1',-80.2,-31.2,2.4),('peach#0',-93.6,-17.6,4.),('peach#1',-112.6,-13.4,4.),
    ('bamboo#0',-176.2,-19.2,3.6),('bamboo#1',-173.4,-18.2,3.4),('bamboo#0',-170.2,-19.4,3.6),('lilac#0',-167.6,-17.2,2.8),('lilac#1',-189.6,-17.4,2.6),('forsythia#0',-192.6,-20.6,2.2),('lilac#0',-196.8,-18.2,2.6),('forsythia#0',-203.6,-19.6,2.2),('lilac#1',-162.6,-17.,2.6),('forsythia#0',-158.4,-19.4,2.3),('lilac#0',-148.4,-17.4,2.4),
    ('forsythia#0',-144.8,-14.2,2.),('lilac#1',-129.4,-9.6,2.6),('forsythia#0',-122.,-11.6,2.),('lilac#0',-110.4,-9.2,2.6),('forsythia#0',-99.4,-12.6,2.1),('lilac#1',-89.4,-14.8,2.6),('lilac#0',-76.6,-13.4,2.6),('forsythia#0',-73.4,-13.,1.8),('lilac#1',-67.6,-14.6,2.),('lilac#0',-60.2,-13.2,2.4),('forsythia#0',-69.6,-10.6,1.8),('lilac#1',-183.6,-12.6,2.6),('lilac#0',-169.4,-12.,2.6),
    ('forsythia#0',-64.8,-26.4,1.9),('lilac#0',-61.4,-29.4,2.6),('lilac#1',-76.4,-35.4,2.6),('forsythia#0',-73.6,-32.6,1.9)]                    # undergrowth: photos show the slopes full of it, single plants are not placed after a picture
TREES_IN_H=[(k,x,y,h,round(LAND_Z(x,y),2)) for k,x,y,h in _W+_E+_B+_S]+[('reed#0',round(-122.8+1.05*i,2),round(-22.6-.12*i-.55*_m.sin(i*1.9),2),1.9+.25*_m.sin(i*2.3),SH_Z+.05) for i in range(10)]
TREES_IN_H+=[('lotus#%d'%(2+i%2),x,y,.075+.005*(i%4),SH_Z+.05) for i,(x,y) in enumerate([(-183.6,-33.8),(-178.6,-35.6),(-173.4,-33.4),(-187.6,-35.2)])]          # close cover of floating pads before the lotus at the statue (tp_zhu_far.jpg); single pads are pieces of b_shuimu.py
TREES_IN_H+=[('%s#%d'%(('lilac','forsythia')[i%3==2],i%2 if i%3!=2 else 0),x,y,h,round(LAND_Z(x,y),2)) for i,(x,y,h) in enumerate([(-179.4,-16.2,2.8),(-177.6,-13.8,2.6),(-187.6,-14.6,2.7),(-174.2,-14.6,2.6),(-164.8,-13.4,2.6),(-156.2,-13.6,2.5),(-153.0,-9.6,2.6),(-144.6,-8.8,2.4),(-133.2,-5.2,2.5),(-117.8,-6.8,2.5),(-103.6,-7.8,2.4),(-79.0,-10.8,2.6),(-84.8,-11.2,2.6),(-58.8,-15.4,2.4)])]
def _wood():
    """closed wood on the hill: broad-leaved crowns between the planted ones, young growth and shrubs under them (every photo that shows the hill; satellite: crowns touch). Single stems are not placed after a picture"""
    import random;rg=random.Random(12);have=[(q[1],q[2]) for q in TREES_IN_H if not q[0].startswith(('lotus','reed'))];big=[(q[1],q[2]) for q in TREES_IN_H if q[3]>7];out=[]
    W=[(L,w/2+.9) for L,w in SH_HILLP]+[([(-183.2,-22.6),(-185.4,-12.6)],1.5),([(-136.2,-19.),(-136.2,-11.)],2.),([(-78.9,-22.),(-81.6,-18.4)],1.6)]
    def free(x,y,P,d):return all((x-a)**2+(y-b)**2>d*d for a,b in P)
    def road(x,y,e=0.):
        for L,w in W:
            for (ax,ay),(bx,by) in zip(L,L[1:]):
                dx,dy=bx-ax,by-ay;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
                if _m.hypot(x-ax-t*dx,y-ay-t*dy)<w+e:return True
        return _m.hypot(x-SH_WEN[0],y-SH_WEN[1])<4.+e or _m.hypot(x-SH_ZHU[0],y-SH_ZHU[1])<4.5 or abs(x+60)<1.6 and abs(y+2.6)<2.4
    for i in range(24):
        for j in range(4):
            x=-210+6.7*i+rg.uniform(-1.9,1.9);y=-16.5+6.6*j+rg.uniform(-1.9,1.9);z=HILL_Z(x,y)
            if z is None or z<.35 or road(x,y,.5) or not free(x,y,big,4.4):continue
            k=rg.choice(('ash#0','sophora#1','elm#0','goldenrain#0','ash#1','sophora#0','goldenrain#1','maple#0'));big.append((x,y));have.append((x,y));out.append((k,round(x,2),round(y,2),round(rg.uniform(8.5,12.5) if not k.startswith(('gold','map')) else rg.uniform(7.,9.5),1),round(z,2)))
    n=0
    for _ in range(2600):
        x=rg.uniform(-210.,-52.);y=rg.uniform(-22.6,2.);z=HILL_Z(x,y)
        if n>=125 or z is None or z<.10 or rg.random()>(1. if y<-9 else .35) or road(x,y,.3) or not free(x,y,have,1.7):continue
        n+=1;have.append((x,y));k=rg.choice(('lilac#0','lilac#1','lilac#0','forsythia#0','goldenrain#1','ash#1'));out.append((k,round(x,2),round(y,2),round(rg.uniform(1.6,3.1) if k[0] in 'lf' else rg.uniform(3.,4.8),1),round(z,2)))
    for x,y,k,h in((-77.8,-15.6,'lilac#0',2.6),(-71.2,-17.6,'forsythia#0',1.7),(-83.2,-20.4,'lilac#1',2.8),(-81.2,-18.4,'ash#1',4.2),(-66.4,-14.6,'lilac#1',1.8),(-62.2,-26.4,'ash#0',4.4),(-82.6,-39.9,'lilac#0',2.2),(-78.9,-36.4,'lilac#1',2.5),(-79.4,-33.6,'forsythia#0',2.),(-77.4,-40.6,'lilac#0',2.4),(-177.9,-21.9,'lilac#1',2.1),(-176.6,-22.5,'forsythia#0',1.5),(-174.6,-22.3,'lilac#0',2.4),(-172.2,-22.4,'lilac#1',2.6),(-170.4,-22.2,'forsythia#0',1.9),(-168.4,-22.4,'lilac#0',2.6),(-166.4,-21.4,'lilac#1',2.8),(-171.,-20.6,'ash#1',4.),(-185.6,-21.2,'lilac#0',2.2),(-187.6,-21.8,'forsythia#0',1.8)):        # dark thicket right of 朱自清像 (tp_zhu_far.jpg)
        out.append((k,x,y,h,round(LAND_Z(x,y),2)))
    return out
TREES_IN_H+=_wood()
TREES_OUT=[[(-216.5,-44.),(-214.,-24.),(-208.,-20.),(-191.,-14.),(-160.,-14.),(-146.,-12.),(-137.,-9.),(-124.,-13.),(-114.,-13.),(-105.,-6.),(-95.,-10.),(-84.,-14.),(-76.,-9.),(-52.,-2.),(-50.,-20.),(-61.,-26.),(-61.,-33.),(-74.,-41.),(-81.,-48.),(-88.,-50.),(-94.,-53.),(-101.,-57.8),(-108.5,-59.),
    sh_w(9.6,-.4),sh_w(-9.6,-.4),sh_w(-15.6,-.4),(-137.5,-58.8),(-142.,-55.6),(-152.,-56.),(-172.,-56.4),(-196.,-56.6),(-207.,-60.),(-216.,-58.),(-223.,-46.)]]                                                    # emptied: shore strip, terrace, pavilions (water plants stay, see lay_trees)
def LOTUS_OUT(x,y):
    """generated water plants that stand in the terrace, the landing stone, the lookout, the small landing or the pool"""
    a=_m.radians(SH_GA);X,Y=x-SH_GC[0],y-SH_GC[1];u,v=X*_m.cos(a)+Y*_m.sin(a)-SH_AX,-X*_m.sin(a)+Y*_m.cos(a)-SH_YC
    return (abs(u)<11.5 and v<9.2) or (-4.6<u<3.4 and v<12.6) or _m.hypot(x-SH_PLAT[0],y-SH_PLAT[1])<4.6 or _m.hypot(x-SH_LAND[0],y-SH_LAND[1])<3.6 or (x>-88 and y>-29) or (x<-160 and not(-190<x<-173 and y>-38))        # the west half is open water in three of four photos
def REED_OUT(x,y):return -112<x<-88 and y>-30                 # clear view from the bank there (tp_hall_lotus, off_shuimu)
# ------------------------------------------------------------------ small objects
PROPS_OUT=[SH_FOOT,[(-148.6,-57.2),(-148.6,-53.),(-132.5,-52.),(-132.5,-57.2)],[(-145.4,-54.4),(-138.6,-54.4),(-133.,-56.4),(-132.4,-61.2),(-140.,-61.2),(-145.4,-57.4)],[(-156.,-50.),(-140.,-50.),(-140.,-53.4),(-156.,-53.6)],_bx(-89.,-80.,-39.5,-29.),_bx(-52.5,-47.,-16.,-10.),_bx(-184.,-176.,-28.,-21.),[sh_w(-11.8,.3),sh_w(11.8,.3),sh_w(11.8,11.),sh_w(-11.8,11.)],[(-83.4,-30.),(-79.,-31.),(-61.,-24.),(-61.,-14.),(-84.,-20.)]]
PROPS_IN=[('mon_zhuziqing',SH_ZHU[0],SH_ZHU[1],.05,28.,1.),
  ('mon_muxiao',-60.,-2.,round(LAND_Z(-60.,-2.)-.04,2),0.,1.),('mon_plate',-59.64,-3.22,round(LAND_Z(-59.64,-3.22)-.04,2),0.,1.)]+[('lamp_crook',x,y,round(LAND_Z(x,y)-.05,2),r,1.) for x,y,r in((-156.4,-5.6,90.),(-137.2,-14.2,40.),(-104.1,-3.6,0.),(-181.,-5.4,90.),(-118.,3.4,270.))]
if 'HOLES' in globals():
    PATCH_WATER=[];NOKERB=[*globals().get('NOKERB',[]),Polygon(SH_POND).buffer(11.),Polygon([(-91.,-49.),(-60.,-34.),(-58.,-14.),(-90.,-10.)]),Polygon(SH_FOOT).buffer(1.5)]
    def _smland():
        """ground materials; runs before everything else, so what is put here wins"""
        g=lambda q:Polygon(q).buffer(0);wat=unary_union([g(SH_POND),g(SH_CREEK)]);bank=wat.buffer(.02);cr='g_slate_path';s='g_soil';hill=g(SH_FOOT).buffer(-.9)
        put('cover',hill,'g_litter',.0,0)                                                                                                    # hidden under the hill mesh
        W=[(-84.2,-47.4),(-90.4,-50.),(-104.,-56.8),sh_w(11.,3.2),sh_w(-11.,3.2),(-141.,-53.6),(-153.,-54.6),(-193.,-55.8),(-206.,-58.),(-215.6,-55.2)]
        put('walk',unary_union([LB(SH_EAST,2.),LB(W,2.7),g([sh_w(-15.2,.2),sh_w(-9.5,.2),sh_w(-9.5,5.4),sh_w(-12.6,6.6),(-137.8,-51.6),(-141.8,-49.6),(-147.,-49.4),(-152.6,-52.3),(-152.6,-55.)]),g([sh_w(9.5,.2),sh_w(14.6,.2),sh_w(12.4,6.4),sh_w(9.5,5.2)]),      # irregular slabs along the south shore and at both side stairs
            g([(-186.5,-26.),(-172.,-26.6),(-171.5,-22.4),(-179.,-21.8),(-186.,-21.6)]),g([(-219.6,-45.6),(-216.,-31.),(-214.4,-24.),(-219.6,-21.6),(-224.6,-30.),(-226.4,-38.),(-222.,-46.4)]),              # ledge of the statue; the open stone place at the west end
            LB([(-136.2,-12.6),(-136.2,-18.)],2.6)]).difference(bank),cr,0.,SH_GA)
        put('cover',g([(-85.4,-30.6),(-81.6,-29.),(-79.6,-26.),(-74.6,-22.6),(-68.,-21.4),(-63.6,-20.),(-62.6,-24.),(-69.,-29.6),(-78.,-32.2),(-85.,-32.6)]).difference(bank),'g_sand',0.,0)                             # pale trodden sand on the near side of the pool (聞亭與清華校河.jpg)
        put('cover',unary_union([g([(-87.2,-26.4),(-84.,-24.4),(-80.,-27.),(-74.,-23.),(-68.,-22.),(-62.,-22.),(-60.4,-27.),(-64.,-33.),(-74.,-37.4),(-79.4,-41.),(-85.2,-46.),(-87.2,-43.)]),LB([(-86.,-26.),(-82.,-46.)],3.)]).difference(bank),s,0.,0)      # bare sandy ground round 自清亭 and the pool
        put('cover',wat.buffer(8.,quad_segs=3).difference(bank),'g_litter',0.,0)                                                            # trodden earth and leaves up to the rocks, no lawn (all photos)
    PATCH.append(_smland)
    def _smwater():
        """own water edge instead of the generated one; the rocks on it are solid pieces of b_shuimu.py"""
        global b3
        WATER[:]=[(Polygon(q).buffer(0),SH_Z,'shuimu2') for q in(SH_POND,SH_CREEK)]+[w for w in WATER if w[2]!='shuimu']       # first in the list: the level of a water plant is that of the first basin around it
        BANK[:]=[b for b in BANK if not(b[0].intersects(Point(-150,-35)) and b[0].area<6000)];b3=WATER[0][0]
    PATCH_WATER.append(_smwater)
