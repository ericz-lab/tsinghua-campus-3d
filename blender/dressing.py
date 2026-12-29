"""Small things placed from the photos: sundial, flagpoles, lamps, planters, railings, bikes, benches, low walls."""
import math,random
import bpy
from mathutils import Matrix
from kit import *
import props,os
WEB=os.environ.get('WEB')
def inst(o,places):
    """linked copies; places [(x,y,z,rot_deg,scale)]; the first reuses the object itself"""
    r=[]
    for i,(x,y,z,a,s) in enumerate(places):
        q=o if i==0 else o.copy()
        if i:bpy.context.collection.objects.link(q)
        q.location=(x,y,z);q.rotation_euler=(0,0,math.radians(a));q.scale=(s,s,s);r.append(q)
    return r
def frame(p,x,y):
    a=math.radians(p[2]);return p[0]+x*math.cos(a)-y*math.sin(a),p[1]+x*math.sin(a)+y*math.cos(a)
def lerp(a,b,t):return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
def build(made):
    rnd=random.Random(8);AUD=(1.3,.9,3.1);GATE=(.5,-304,4);b=B('lowwalls')
    # sundial on the lawn axis, on its own paved square (aud30)
    inst(props.sundial(.7) if WEB else props.sundial(),[(13.4,-184.6,0,3,1)]);
    # flagpoles 20 m either side of the hall (aud15, aud24)
    L,R=frame(AUD,-20.5,-34.5),frame(AUD,20.5,-34.5);inst(props.flagpole(15,True),[(*L,.06,3,1)]);inst(props.flagpole(15,False),[(*R,.06,3,1)])
    # lamps along the lawn; banners on the west side (aud07, aud11)
    W=((-24.9,-70),(-18.4,-175));E=((35.2,-66),(41.6,-168))
    inst(props.banner_lamp('purple'),[(*lerp(*W,t),.06,90,1) for t in(.0,.4,.8)]);inst(props.banner_lamp('red'),[(*lerp(*W,t),.06,90,1) for t in(.2,.6,1)])
    inst(props.lamp_post(),[(*lerp(*E,t),.06,-90,1) for t in(0,.25,.5,.75,1)]+[(-7.6,-278+i*24,.06,0,1) for i in range(4)]+[(5.4,-266+i*24,.06,180,1) for i in range(4)]+[(-34,-6,.06,0,1),(29,2,.06,0,1),(62,62,.06,0,1),(35,80,.06,0,1)])
    inst(props.twin_lamp(),[(36.5,52,.06,0,1),(30,58,.06,0,1)])
    # gate forecourt (gate05): 5 urns, posts, chains, road railing
    g=lambda x,y,a=0,s=1,z=0:(*frame(GATE,x,y),z,GATE[2]+a,s)
    inst(props.planter('red'),[g(x,-3.6) for x in(-6.9,-3.1,.5,3.3,6.8)])
    inst(props.bollard(),[g(x,y) for x,y in((-9.4,-1.5),(-7.9,-.4),(-1.9,2.2),(1.9,2.2),(7.9,-.4),(9.4,-1.5),(-5.6,2.4),(5.6,2.4),(11,-2.4),(-11,-2.4))])
    for x0,x1 in((-1.9,1.9),(-5.6,-1.9),(1.9,5.6)):
        c=props.chain((x0,2.3,.62),(x1,2.3,.62));c.location=(GATE[0],GATE[1],0);c.rotation_euler.z=math.radians(GATE[2])
    inst(props.rail(3.0),[g(x,-9.4) for x in(-7.5,-4.5,-1.5,1.5,4.5,7.5)])
    # low granite planter walls along the path behind the gate (gate14)
    for sx in(-1,1):
        A,C_=(-1+sx*6.0,-285),(-3+sx*5.2,-208);d=math.dist(A,C_);a=math.degrees(math.atan2(C_[1]-A[1],C_[0]-A[0]))
        with b.at(*A,0,a):b.box(0,d,-.2,.2,0,.5,'granite');b.box(-.03,d+.03,-.25,.25,.5,.6,'granite')
    b.build()
    # benches round the lawn
    inst(props.bench(),[(*lerp((-22.8,-74),(-16.4,-166),t),.07,90,1) for t in(.05,.3,.55,.8)]+[(*lerp((32.8,-72),(39,-160),t),.07,-90,1) for t in(.1,.35,.6,.85)]+[(8,-196,0,0,1),(28,-195,0,0,1)])
    inst(props.bin(),[(-17,-62,0,0,1),(33.5,-60.5,0,0,1),(37.6,-181,0,0,1),(4,-188,0,0,1),(40,60,0,0,1)])
    inst(props.heritage_stone(),[(35.2,-174.5,.07,-28,1)]);inst(props.signpost(),[(-9,-190,0,20,1),(38.5,-50,0,-30,1)])
    # bikes in loose rows (xt03, sci12, lib13, lib15)
    rows=[((44.6,-128),(46.6,-150),16,95),((-29.2,-74),(-30.2,-88),12,0+4),((-28.6,-108),(-27.6,-122),12,4),((44,101),(53,99),12,20),((36,-62),(37.6,-90),14,6),((61,-168.4),(82,-166.6),16,95)]
    cols=['black','blue','red','green','silver','yellow'];P={c:[] for c in cols}
    for a,c,n,rot in rows:
        for i in range(n):
            if rnd.random()<.18:continue
            x,y=lerp(a,c,(i+rnd.uniform(-.18,.18))/n);P[rnd.choices(cols,[5,4,2,2,3,2])[0]].append((x,y,.0,rot+rnd.uniform(-9,9)+(180 if rnd.random()<.12 else 0),1))
    for c,v in P.items():
        if v:inst(props.bicycle(c),v)
    if 'library' in made and hasattr(made['library'],'LAMPS'):
        PL=made['library'].PLACE;inst(props.library_lamp(),[(*frame(PL,x,y),z,PL[2],1) for x,y,z in made['library'].LAMPS])
    try:
        import plants
        P_=(lambda k,i=0,**a:plants.lod(k,i,**a)) if WEB else (lambda k,i=0,**a:getattr(plants,k)(*([a['length']] if 'length' in a else [i])))
        h=P_('hedge',0,length=4.0)
        pl=[]
        for a,c in(((-26.5,-36.4),(-14.4,-35.6)),((17.8,-33.6),(34,-32.5)),((9,-204.6),(44,-202)),((-8.5,-284),(-9.8,-212)),((5.6,-283),(3.6,-212))):
            d=math.dist(a,c);n=max(1,round(d/4));an=math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))
            for i in range(n):pl.append((*lerp(a,c,(i+.5)/n),.05,an,1))
        inst(h,pl)
        s=[P_('shrub_ball',i) for i in range(2)];q=[(-15,-24,.06,0,1),(19.5,-22,.06,0,1),(56,97,.06,0,1.1),(47,96,.06,0,.9),(40,96,.06,0,1),(64,99,.06,0,1),(-32,-84,.06,0,.9),(-33.4,-116,.06,0,.9)]
        inst(s[0],q[::2]);inst(s[1],q[1::2])
        c=P_('crabapple');inst(c,[(-31.6,-78,.06,20,1),(-32.4,-86,.06,80,.9),(-30.6,-106,.06,10,1),(-29.6,-118,.06,200,.95),(41.5,92,.06,60,1),(52,90,.06,100,1.1)])
    except Exception as e:print('dressing plants',e)
