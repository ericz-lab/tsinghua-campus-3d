"""蒙民伟楼 (学生文化活动中心) 门厅. Facts and photos: research/in_mmwl_lobby.md, ref/in_mmwl_lobby. Sizes come from a common solution of the cameras of photos 01, 02 and 03 (about 3 px).
Everything below is written in the frame of the outside model b_mengmw.py: u east, v north, z above the ground floor; T() turns it into the room frame
(room x = v+1.22, room y = 11.2-u: the visitor comes in through the southern pair of the inner glass doors at u=11.2 and walks west)."""
from inkit import *
import random
I='in_mmwl_lobby_';FL,ST,CR,RED,OAK,BE,DK,SP,TI,PO=[I+n for n in('floor','stair','stone','red','oak','beech','dark','sport','tile','pot')]
kit.SIZE.update({FL:3.2,ST:1.8,CR:2.4,RED:1.6,OAK:1.4,BE:1.4,DK:1.6,SP:1.2,TI:.6,PO:.5})
S_='ins_mmwl_lobby_'
PLAIN.update({'wl_white':((.78,.78,.76),.55,0),'wl_niche':((.84,.85,.84),.38,0),'wl_groove':((.13,.13,.13),.7,0),'wl_rev':((.70,.71,.71),.45,0),'wl_slit':((.30,.30,.30),.7,0),'wl_plat':((.80,.82,.81),.10,0),'wl_joint':((.30,.27,.23),.7,0),'wl_slot':((.05,.05,.05),.7,0),'wl_oak':((.60,.37,.11),.40,0),'wl_band':((.085,.030,.014),.35,0),
 'wl_black':((.006,.006,.007),.08,0),'wl_brass':((.72,.48,.14),.25,.9),'wl_led':((.048,.050,.047),.36,0),'wl_frame':((.022,.021,.021),.4,.2),'wl_steel':((.55,.55,.54),.3,.85),'wl_grey':((.42,.42,.41),.5,0),'wl_lens':((.24,.24,.24),.3,0),'wl_plate':((.72,.72,.70),.5,0),
 'wl_pier':((.115,.030,.022),.5,0),'wl_leaf':((.055,.165,.030),.55,0),'wl_leaf2':((.12,.27,.055),.55,0),'wl_stem':((.22,.22,.06),.6,0),'wl_soil':((.03,.02,.014),.9,0),'wl_flower':((.30,.002,.007),.35,0),'wl_ivy':((.030,.10,.022),.5,0),'wl_beige':((.60,.52,.38),.6,0),
 'wl_cream':((.74,.70,.58),.6,0),'wl_edge':((.66,.52,.32),.45,0),'wl_curt':((.10,.045,.02),.9,0),'wl_hyd':((.22,.035,.022),.5,0),'wl_orange':((.62,.13,.04),.5,0),'wl_paint':((.72,.72,.69),.4,0),'wl_sill':((.36,.36,.35),.4,0),'wl_pink':((.50,.30,.27),.5,0),'wl_board':((.70,.76,.78),.3,0),'wl_banner':((.009,.010,.048),.8,0),'wl_blind':((.012,.010,.010),.6,0)})
EMIT.update({'wl_down':((1,.74,.40),7.),'wl_cove':((1,.95,.86),5.),'wl_amber':((1,.62,.20),8.),'wl_skirt':((1,.30,.05),.42),'wl_tube':((1,.95,.82),6.),'wl_exit':((.10,1,.25),1.6)})
U0,V0=11.2,-1.22
T=lambda u,v,z=0:(v-V0,U0-u,z)
# levels and lines (metres), measured in the photos
UN,VN,UC=-2.67,2.81,6.08            # niche wall, stair wall, east end of the stair wall
HC,HR,HT=6.81,7.04,8.50             # ceiling, underside of the skylight ribs, top of the shafts
HS,ZB,ZT,ZBAY,F2=2.92,3.18,5.05,4.10,3.95   # soffit, underside and top of the stone parapet, stone in the bay, upper floor
RU0,RU1,RV0,RV1=UN,9.32,-4.53,-1.06 # skylight recess
PATH=[(UC,VN),(9.26,-.35),(9.26,-1.45),(7.86,-2.85),(9.26,-4.25),(9.26,-6.42),(UN,-6.42)]   # edge of the gallery, 45 degree facets
VP=-8.6                             # track of the folding partitions
VT=-19.1;UE=9.0                     # dance room: south glazing, east wall (inferred)
def nb(n):b=B(n);b.at(-V0,U0,0,-90);return b
def F(b,pts,m,n,uv=None):
    """face turned towards n"""
    p=[V(q) for q in pts];c=V((0,0,0))
    for i in range(len(p)):c+=p[i].cross(p[(i+1)%len(p)])
    if c.dot(V(n))<0:pts=pts[::-1];uv=uv[::-1] if uv else None
    b.face(pts,m,uv)
def FI(b,pts,m,n,holes=()):
    p=[V(q) for q in pts];c=V((0,0,0))
    for i in range(len(p)):c+=p[i].cross(p[(i+1)%len(p)])
    b.fill(pts[::-1] if c.dot(V(n))<0 else pts,m,holes)
def WU(b,u,v0,v1,z0,z1,m,n,holes=()):FI(b,[(u,v0,z0),(u,v1,z0),(u,v1,z1),(u,v0,z1)],m,(n,0,0),[[(u,a,e),(u,c,e),(u,c,g),(u,a,g)] for a,c,e,g in holes])
def WV(b,v,u0,u1,z0,z1,m,n,holes=()):FI(b,[(u0,v,z0),(u1,v,z0),(u1,v,z1),(u0,v,z1)],m,(0,n,0),[[(a,v,e),(c,v,e),(c,v,g),(a,v,g)] for a,c,e,g in holes])
def FZ(b,poly,z,m,n,holes=()):FI(b,[(*p,z) for p in poly],m,(0,0,n),[[(*p,z) for p in h] for h in holes])
def R4(u0,u1,v0,v1):return[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
def EX(b,poly,ax,t0,t1,m,skip=(),ends='01'):
    """outline (p,z) drawn out along ax ('u': p=v, 'v': p=u) from t0 to t1; skip = edges left out"""
    f=(lambda p,z,t:(t,p,z)) if ax=='u' else (lambda p,z,t:(p,t,z));a=sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
    if '0' in ends:FI(b,[f(*p,t0) for p in poly],m,f(0,0,-1))
    if '1' in ends:FI(b,[f(*p,t1) for p in poly],m,f(0,0,1))
    for i in range(len(poly)):
        if i in skip:continue
        p,q=poly[i],poly[(i+1)%len(poly)];d=(q[1]-p[1],p[0]-q[0]);d=d if a>0 else(-d[0],-d[1]);F(b,[f(*p,t0),f(*q,t0),f(*q,t1),f(*p,t1)],m,f(d[0],d[1],0))
def off(P,o):
    """open path moved to the right of travel by o"""
    R=[]
    for i,p in enumerate(P):
        nd=lambda a,c:(lambda d:V((d.y,-d.x)))((V(c)-V(a)).normalized());a=nd(P[i-1],p) if i else None;c=nd(p,P[i+1]) if i<len(P)-1 else None;s=(a or c)+(c or a);s=s/s.length_squared*2;R.append((p[0]+s.x*o,p[1]+s.y*o))
    return R
def win(R,p,n,k):
    e=(V(p[1])-V(p[0])).cross(V(p[3])-V(p[0]));R.window([T(*q) for q in(p if e.dot(V(n))>0 else p[::-1])],k)
def man(b,u,v,z,h):
    """the green running man of an exit sign, seen from -u; it glows"""
    for q in([(-.06,.50),(.10,.50),(.10,.34),(-.06,.34)],[(-.10,.30),(.10,.30),(.0,-.08),(-.16,-.06)],[(.0,-.08),(-.10,-.06),(.12,-.24),(.20,-.22)],[(.12,-.24),(.20,-.22),(.10,-.50),(.0,-.50)],[(-.16,-.06),(-.06,-.06),(-.26,-.30),(-.34,-.26)],[(-.26,-.30),(-.30,-.20),(-.56,-.26),(-.54,-.36)],[(.08,.28),(.08,.18),(.40,.06),(.42,.14)],[(-.08,.30),(-.10,.22),(-.34,.14),(-.36,.22)]):F(b,[(u,v-a*h*1.35,z+e*h) for a,e in q],'wl_exit',(-1,0,0))
def disc(b,u,v,z,r,m,n=12,dn=True):
    p=[(u+r*math.cos(2*math.pi*i/n),v+r*math.sin(2*math.pi*i/n),z) for i in range(n)];b.face(p[::-1] if dn else p,m)
def down(b,u,v,z,on=True):disc(b,u,v,z-.004,.095,'wl_white');disc(b,u,v,z-.007,.062,'wl_down' if on else 'wl_lens')
def sign(b,name,pts):b.face(pts,S_+name,[(0,0),(1,0),(1,1),(0,1)])
def bar(b,p,q,r,m,n=8):b.tube(p,q,r,m,n)
# ---------------------------------------------------------------- furniture
def palm():
    """areca palm in a blue and white porcelain pot"""
    b=B('palm');r=random.Random(4);b.lathe([(.15,0),(.19,.03),(.245,.20),(.25,.29),(.265,.31),(.265,.345),(.235,.345),(.23,.31)],PO,18);b.cyl(.232,.30,.311,'wl_soil',seg=14)
    for k in range(21):
        a=k*2.399+r.uniform(-.2,.2);H=r.uniform(1.25,2.0) if k<15 else r.uniform(.8,1.3);out=r.uniform(.16,.46) if k<15 else r.uniform(.40,.62);n=7;P=[]
        x0,y0=.08*math.cos(a*3),.08*math.sin(a*3)
        for i in range(n+1):t=i/n;P.append(V((x0+math.cos(a)*out*(t**1.9)*1.35,y0+math.sin(a)*out*(t**1.9)*1.35,.31+H*(1.28*t-.42*t**3)-(max(0,t-.8)*.5))))
        sd=V((-math.sin(a),math.cos(a),0))
        for i in range(n):w=.009*(1-i/n)+.003;b.face([P[i]-sd*w,P[i]+sd*w,P[i+1]+sd*w,P[i+1]-sd*w],'wl_stem')
        m='wl_leaf2' if k%3 else 'wl_leaf'
        for j in range(62):
            t=.34+.65*(j//2+.5)/31;i=min(n-1,int(t*n));q=P[i].lerp(P[i+1],t*n-i);d=(P[i+1]-P[i]).normalized();s=1 if j%2 else -1;L=.36*math.sin(math.pi*min(1,.22+.72*(1-t)+.10))*r.uniform(.85,1.12)+.05
            f=(d*.92+sd*s*.62+V((0,0,.20+r.uniform(-.1,.1)))).normalized();w=d.cross(f).cross(f).normalized()*.0085;m1=q+f*L*.5;e=q+f*L+V((0,0,-L*.30))
            b.face([q-w*.5,m1-w,m1+w,q+w*.5],m);b.face([m1-w,e,m1+w],m)
    return b.build()
def piano():
    """concert grand, lid closed: x from the keyboard to the tail, treble side at y=0"""
    b=B('piano');K='wl_black'
    out=[(.0,0),(1.02,0),(1.22,.05),(1.42,.17),(1.60,.33),(1.80,.47),(2.05,.56),(2.35,.63),(2.58,.72),(2.70,.90),(2.74,1.10),(2.71,1.32),(2.60,1.48),(2.42,1.55),(.0,1.55)]
    body=[(p[0] if p[0]>0 else .30,p[1]) for p in out];b.prism(body,.68,.985,K,True,True);lid=[((p[0]-1.3)*1.008+1.3 if p[0]>0 else .20,(p[1]-.78)*1.012+.78) for p in out];b.prism(lid,.99,1.012,K,True,True)
    b.box(-.02,.31,0,1.55,.62,.70,K);b.box(-.02,.31,0,.075,.70,.90,K,'b');b.box(-.02,.31,1.475,1.55,.70,.90,K,'b')          # key bed and arms
    b.face([(.10,1.475,.72),(.10,.075,.72),(.23,.075,.93),(.23,1.475,.93)],K);b.box(.23,.30,.075,1.475,.72,.985,K,'be')              # fall board
    b.box(-.005,.10,.075,1.475,.70,.722,'wl_paint','b');b.face([(.135,.86,.785),(.135,.69,.785),(.150,.69,.81),(.150,.86,.81)],'wl_brass')
    for x,y in((.42,.14),(.42,1.41),(2.42,1.05)):
        b.lathe([(.050,.11),(.045,.16),(.060,.45),(.078,.62),(.085,.68)],K,10,x,y);b.lathe([(.035,.02),(.052,.05),(.050,.11)],'wl_brass',10,x,y);b.lathe([(0,0),(.03,.0),(.03,.05),(0,.05)],'wl_brass',8,x+.03,y)
    for y in(.68,.87):bar(b,(.50,y,.12),(.50,y,.69),.016,K,6)
    b.box(.43,.56,.62,.93,.09,.13,K)
    for y in(.70,.775,.85):b.box(.30,.45,y-.012,y+.012,.075,.088,'wl_brass')
    bar(b,(.56,.70,.13),(.80,.66,.68),.006,K,6);bar(b,(.56,.85,.13),(.80,.89,.68),.006,K,6)
    return b.build()
def bench():
    b=B('bench');K='wl_black';b.box(-.20,.20,-.36,.36,.44,.49,K);b.box(-.185,.185,-.345,.345,.49,.535,'wl_blind','b')
    for x in(-.165,.165):
        for y in(-.31,.31):b.box(x-.02,x+.02,y-.02,y+.02,0,.44,K,'tb')
    return b.build()
def ivy():
    """one metre of planter: trough, ivy, anthuriums; the hall side is +x"""
    b=B('ivy');r=random.Random(9);b.box(-.10,.10,-.5,.5,-.27,-.02,'wl_beige','t');b.face([(-.1,-.5,-.05),(.1,-.5,-.05),(.1,.5,-.05),(-.1,.5,-.05)],'wl_soil')
    def leaf(p,s,m,a=None):
        a=r.uniform(0,6.28) if a is None else a;d=V((math.cos(a),math.sin(a),r.uniform(-.7,.25))).normalized();q=V((-d.y,d.x,r.uniform(-.5,.5))).normalized();b.face([p,p+d*s*.45+q*s*.42,p+d*s,p+d*s*.45-q*s*.42],m)
    for i in range(760):leaf(V((r.uniform(-.14,.19),r.uniform(-.5,.5),r.uniform(-.06,.24))),r.uniform(.08,.14),'wl_ivy' if r.random()<.7 else 'wl_leaf2')
    for k in range(34):
        y=r.uniform(-.5,.5);L=r.uniform(.12,.62)*(1 if r.random()<.6 else .5);x=.17
        for i in range(int(L/.045)):leaf(V((x+r.uniform(0,.05),y+r.uniform(-.03,.03),-.02-i*.045)),r.uniform(.07,.12),'wl_ivy' if r.random()<.75 else 'wl_leaf2',r.uniform(-1.4,1.4))
    for k in range(4):
        p=V((r.uniform(-.06,.06),-.38+k*.25,.05));q=p+V((r.uniform(-.06,.1),r.uniform(-.06,.06),r.uniform(.40,.56)));bar(b,p,q,.004,'wl_leaf',4);b.face([q+V((.0,-.075,0)),q+V((.075,-.045,-.05)),q+V((.10,.0,-.08)),q+V((.075,.045,-.05)),q+V((0,.075,0)),q+V((-.03,0,.04))],'wl_flower');bar(b,q,q+V((.02,0,.05)),.006,'wl_beige',5)
        for j in range(3):leaf(p+V((0,0,r.uniform(.16,.34))),.21,'wl_leaf')
    return b.build()
def strand():
    b=B('strand');r=random.Random(2)
    for k in range(3):
        for i in range(170):
            p=V((.02+r.uniform(0,.09),(k-1)*.10+r.uniform(-.06,.06),-i*.0116));a=r.uniform(-1.5,1.5);s=r.uniform(.07,.115)*(1-.3*i/170);d=V((math.cos(a),math.sin(a),-.6)).normalized();q=V((-d.y,d.x,.2)).normalized();b.face([p,p+d*s*.45+q*s*.42,p+d*s,p+d*s*.45-q*s*.42],'wl_ivy' if r.random()<.75 else 'wl_leaf2')
    return b.build()
def leafdoor():
    """folding partition leaf .81 m wide, 2.9 m high: thickness along x, seen face +x, handle near +y"""
    b=B('leaf');w=.405;b.box(-.05,.05,-w+.012,w-.012,.02,2.88,OAK,'ns');b.box(-.04,.04,-w+.03,w-.02,2.88,HS,'wl_slot','b');F(b,[(.052,-w,.375),(.052,w,.375),(.052,w,.393),(.052,-w,.393)],'wl_cream',(1,0,0))
    for y in(-1,1):b.box(-.05,.05,min(y*w,y*(w-.012)),max(y*w,y*(w-.012)),.02,2.88,'wl_edge')      # pale edge strips
    bar(b,(.10,.225,.63),(.10,.225,1.88),.014,'wl_steel',8)
    for z in(.78,1.73):bar(b,(.05,.225,z),(.10,.225,z),.009,'wl_steel',6)
    return b.build()
ITEMS=dict(palm=palm,piano=piano,bench=bench,ivy=ivy,strand=strand,leaf=leafdoor)
# ---------------------------------------------------------------- shell
SL,SR,VS,TR=3.71,6.19,-1.37,.30;NU,RI,TU=3.74,.1525,.30;PV,PW=.46,.78          # first flight; main flight: first riser, rise, going
def stair(R):
    b=nb('stair');cw=.16
    for i in range(6):
        v=VS+TR*i;z=.15*i;e=v+TR if i<5 else VN;WV(b,v+.02,SL+cw,SR-cw,z,z+.12,ST,-1);WV(b,v,SL+cw,SR-cw,z+.12,z+.15,ST,-1);FZ(b,R4(SL+cw,SR-cw,v,e+(.02 if i<5 else 0)),z+.15,ST,1)
    b.box(SL,SR,VS-.02,VS,.12,.15,ST,'n');FZ(b,R4(NU,SL+cw,PV,VN),.90,ST,1)
    EX(b,[(VS,0),(VN,0),(VN,.95),(-.15,.95),(VS,.31)],'u',SR-cw,SR,ST,(0,1),'1');WU_=[(VS,.15),(VS+TR,.15),(VS+TR,.30),(VS+2*TR,.30),(VS+2*TR,.45),(VS+3*TR,.45),(VS+3*TR,.60),(VS+4*TR,.60),(VS+4*TR,.75),(VS+5*TR,.75),(VS+5*TR,.90)]
    FI(b,[(SR-cw,*p) for p in WU_+[(VN,.90),(VN,.95),(-.15,.95),(VS,.31)]],ST,(-1,0,0))
    EX(b,[(VS,0),(PV,0),(PV,.95),(-.15,.95),(VS,.31)],'u',SL,SL+cw,ST,(0,1),'0');FI(b,[(SL+cw,*p) for p in WU_+[(PV,.90),(PV,.95),(-.15,.95),(VS,.31)]],ST,(1,0,0))
    for v in(.55,1.65):F(b,[(SR+.002,v,0),(SR+.002,v+.006,0),(SR+.002,v+.006,.95),(SR+.002,v,.95)],'wl_slot',(1,0,0))
    F(b,[(SR+.002,-.2,.62),(SR+.002,VN,.62),(SR+.002,VN,.626),(SR+.002,-.2,.626)],'wl_slot',(1,0,0))
    # rails: square oak bars on glass
    for u,ve in((SR-.09,VN-.02),(SL+.08,PV)):
        z=lambda v:1.10+(v-VS-.05)*(1.69-1.10)/(-.15-VS-.05);EX(b,[(VS+.03,.31),(VS+.08,.335),(VS+.08,1.06),(-.13,1.645),(ve,1.645),(ve,1.70),(-.155,1.70),(VS+.03,1.105)],'u',u-.027,u+.027,'wl_oak',(0,))
        for p in([(VS+.11,.40),(-.16,.98),(-.16,1.62),(VS+.11,1.06)],[(-.14,.98),(ve-.01,.98),(ve-.01,1.645),(-.14,1.645)]):b.face([(u,*q) for q in p],'in_glass')
        b.box(u-.012,u+.012,-.156,-.144,.95,1.66,'wl_frame','tb')
    # main flight, up to +3.95
    n=20;vi=.78
    for i in range(n):
        u=NU-TU*i;z=.9+RI*i;e=u-TU
        WU(b,u-.015,vi,2.36,z,z+RI-.03,ST,1);WU(b,u,vi,2.36,z+RI-.03,z+RI,ST,1)
        if i<n-1:
            FZ(b,R4(e-.015,u,vi,2.36),z+RI,ST,1)
            WU(b,u+.004,2.36,2.55,z+(.055 if i else 0),z+RI+.055,'wl_skirt',1);FZ(b,R4(e+.004,u+.004,2.36,2.55),z+RI+.055,RED,1);WV(b,2.36,e+.004,u+.004,z+RI,z+RI+.055,RED,-1)
            FZ(b,R4(e,u,2.55,VN),z+RI-.02,ST,1);WV(b,2.55,e+.004,u+.004,z+RI-.02,z+RI+.055,RED,1);WU(b,u,2.55,VN,z-.02 if i else z,z+RI-.02,ST,1);F(b,[(e+.02,2.565,z+RI-.01),(u-.02,2.565,z+RI-.01),(u-.02,2.60,z+RI-.01),(e+.02,2.60,z+RI-.01)],'wl_amber',(0,0,1))
            F(b,[(u+.006,2.548,z+RI+.040),(u+.006,2.40,z+RI+.040),(u+.006,2.40,z+RI+.052),(u+.006,2.548,z+RI+.052)],'wl_amber',(1,0,0))
        else:WU(b,u,2.36,VN,z-.02,F2,ST,1)
    b.box(NU,SR-cw,VN-.03,VN,.90,1.0,RED,'nbw')          # red-brown skirting of the landing
    ut=NU-TU*(n-1)
    FZ(b,R4(-5.5,ut,vi,VN),F2,ST,1)
    s=lambda u:1.92+(NU-u)*.508                                                       # top of the parapet
    kn=NU-(ZT-1.92)/.508
    EX(b,[(SL,0),(NU,0),(NU,1.92),(kn,ZT),(UN,ZT),(UN,3.30),(SL,.13)],'v',PV,vi,CR,(0,2,3,4,5,6),'01')
    cp=[(NU+.03,1.92),(kn,ZT),(UN,ZT),(UN,ZT+.06),(kn-.014,ZT+.06),(NU+.03,1.985)];EX(b,cp,'v',PV-.035,vi+.035,'wl_white',(2,))
    F(b,[(NU-.02,PV-.003,s(NU)-.17),(kn,PV-.003,ZT-.17),(kn,PV-.003,ZT-.163),(NU-.02,PV-.003,s(NU)-.163)],'wl_joint',(0,-1,0));F(b,[(UN+.02,PV-.003,ZT-.17),(kn,PV-.003,ZT-.17),(kn,PV-.003,ZT-.163),(UN+.02,PV-.003,ZT-.163)],'wl_joint',(0,-1,0))
    for u in(2.6,1.45,.30,-.85,-2.0):q=min(s(u),ZT)-.17;F(b,[(u,PV-.003,max(.14,.13+(SL-u)*3.17/(SL-UN))+.01),(u+.004,PV-.003,max(.14,.13+(SL-u)*3.17/(SL-UN))+.01),(u+.004,PV-.003,q),(u,PV-.003,q)],'wl_grey',(0,-1,0))
    F(b,[(UN,PV,3.30),(UN,VN,3.30),(SL,VN,.13),(SL,PV,.13)],'wl_white',(.5,0,-1))    # underside of the flight
    # dark band with an oak rail on the stair wall
    zb=lambda u:4.95+(u+2.33)*(1.69-4.95)/(4.34+2.33);U=[-2.33,4.34,5.98];ZZ=[4.95,1.69,1.69]
    EX(b,[(U[0],ZZ[0]-.10),(U[1],ZZ[1]-.10),(U[2],ZZ[2]-.10),(U[2],ZZ[2]+.10),(U[1],ZZ[1]+.10),(U[0],ZZ[0]+.10)],'v',VN-.022,VN,'wl_band',(),'0')
    EX(b,[(U[0],ZZ[0]-.022),(U[1],ZZ[1]-.022),(U[2],ZZ[2]-.022),(U[2],ZZ[2]+.022),(U[1],ZZ[1]+.022),(U[0],ZZ[0]+.022)],'v',VN-.11,VN-.065,'wl_oak')
    for u in(-1.9,-.8,.3,1.4,2.5,3.5,4.2,4.9,5.6):z=zb(u) if u<4.34 else 1.69;bar(b,(u,VN-.02,z-.06),(u,VN-.088,z-.06),.010,'wl_steel',6);bar(b,(u,VN-.088,z-.06),(u,VN-.088,z-.02),.008,'wl_steel',6);b.push(Matrix.Translation((u,VN-.022,z-.06))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.032,0),(.032,.008),(0,.008)],'wl_steel',8);b.pop()
    sign(b,'exit',[(4.78,VS+.018,.03),(5.02,VS+.018,.03),(5.02,VS+.018,.11),(4.78,VS+.018,.11)])
    R.add(b)
    for i in range(4):u=2.8-i*1.4;R.lamp(T(u,2.67,.9+(NU-u)*.508+.10),12,(.05,1.2),2300,'area',(0,0,1),(1,.68,.34))
    for i in range(9):u=NU-.3-i*.6;R.lamp(T(u,2.34,.9+(NU-u)*.508+.20),2.6,(.5,.05),2300,'area',(-1,0,-.55),(1,.66,.26))      # the light that falls from the skirting on the treads
def walls(R):
    b=nb('walls')
    # ---- floor of polished marble
    FZ(b,[(UN,-8.2),(UN-6.4,-8.2),(UN-6.4,-6.6),(UN,-6.6),(UN,.96),(-6,.96),(-6,VN),(SL,VN),(SL,VS),(SR,VS),(SR,VN),(U0,VN),(U0,-9.10),(UN,-9.10)],0,FL,1)
    FZ(b,R4(U0,13.4,-2.65,1.80),0,FL,1);b.box(U0-.75,U0-.06,-2.0,1.30,0,.012,'wl_frame','b')
    # ---- stair wall: cream stone, level joints
    JO=(1.75,2.90,4.09,5.03,5.98)
    WV(b,VN,-6,UC,0,HC,CR,-1)
    for z in JO:WV(b,VN-.003,-5.5,UC,z,z+.007,'wl_joint',-1)
    for k,(a,c) in enumerate(zip((0,)+JO,JO+(HC,))):
        for i in range(11):
            u=-5.2+i*1.15
            if u<UC:WV(b,VN-.003,u,u+.004,a,c,'wl_grey',-1)
    WU(b,UC,VN,VN+.35,F2,HC,CR,1)
    s=.32;sign(b,'smoke',[(3.76,VN-.006,2.95),(3.76+s,VN-.006,2.95),(3.76+s,VN-.006,3.36),(3.76,VN-.006,3.36)])
    # ---- two standing boards beside the stair (photo 01), their small print is not readable
    b.box(6.26,6.62,.02,2.24,0,.035,'wl_board','b')
    for k,v in enumerate((.10,1.18)):
        for a in(v,v+.96):bar(b,(6.42,a,.03),(6.42,a,2.0),.014,'wl_steel',6)
        bar(b,(6.42,v,2.0),(6.42,v+.96,2.0),.014,'wl_steel',6);b.box(6.41,6.425,v+.02,v+.94,.08,1.97,'wl_board','');sign(b,'board%d'%(k+1),[(6.427,v+.05,.12),(6.427,v+.91,.12),(6.427,v+.91,1.93),(6.427,v+.05,1.93)])
    # ---- wood wall under the gallery with door and black screen
    D0,D1,DH=6.42,7.76,2.08;L0,L1=7.86,11.08
    WV(b,VN,UC,U0,0,HS,RED,-1)
    for z in(.13,2.60):WV(b,VN-.002,UC+.02,U0 if z<1 else 7.80,z,z+.006,'wl_joint',-1)
    b.box(L0,L1,VN-.05,VN,.86,HS-.03,'wl_led','n');b.box(L0-.03,L1,VN-.07,VN,.82,.86,'wl_grey','n');b.box(L0-.03,L0,VN-.06,VN,.86,HS-.03,'wl_grey','n')
    b.box(D0,D1,VN-.03,VN,0,DH,BE,'nb');b.box(D0+.05,D1-.05,VN-.034,VN-.03,.005,DH-.05,BE,'nb');um=(D0+D1)/2
    WV(b,VN-.036,um-.003,um+.003,0,DH-.05,'wl_slot',-1);WV(b,VN-.036,D0+.05,D1-.05,DH-.053,DH-.048,'wl_slot',-1)
    for u in(um-.30,um+.21):
        b.box(u-.025,u+.115,VN-.046,VN-.034,.20,1.80,BE,'n');WV(b,VN-.048,u,u+.09,.225,1.775,'in_glass',-1);WV(b,VN-.0465,u,u+.09,.225,1.775,'wl_blind',-1)
    for u in(D0+.22,D1-.42):b.box(u,u+.20,VN-.085,VN-.03,DH-.10,DH-.055,'wl_steel','n')
    bar(b,(um+.07,VN-.085,1.02),(um+.19,VN-.085,1.02),.009,'wl_steel',6);b.box(um+.05,um+.09,VN-.05,VN-.034,.92,1.10,'wl_steel','n');bar(b,(um+.07,VN-.034,1.02),(um+.07,VN-.085,1.02),.009,'wl_steel',6)
    b.box(um-.09,um+.05,VN-.012,VN,DH+.07,DH+.13,'wl_plate','n')
    R.add(b)
def shell(R):
    b=nb('shell');vc=-2.835;w0,z0=2.80,5.92;W='wl_white';N='wl_niche'
    # wall round the niche opening: left, right, above; the thick end towards the stair
    WU(b,UN,-6.6,vc-w0,0,HR,W,1);WU(b,UN,vc+w0,.96,0,HR,W,1);WU(b,UN,vc-w0,vc+w0,z0,HR,W,1);WV(b,.96,-6,UN,0,2.59,W,1)
    WU(b,UN,-8.2,-6.6,2.70,HS,W,1);WU(b,UN,.96,VN,2.59,3.32,W,1);WU(b,UN,-9.05,-8.2,0,HS,'wl_pier',1)
    for v0,v1 in((-6.6,vc-w0),(vc+w0,.96)):b.box(UN,UN+.012,v0,v1,0,.10,'wl_grey','wb')
    # nested frames: (u of the front face, half width, top) -> the reveal of the next smaller opening runs back to the next face
    C=[(UN-.08,2.60,5.80)]+[(-3.23,2.60,5.80),(-3.68,2.60,5.80),(-4.12,2.60,5.80),(-4.55,2.60,5.80)]+[(-5.0,2.40,5.68),(-5.42,2.19,5.53),(-5.83,1.97,5.38),(-6.24,1.76,5.24),(-6.65,1.55,5.10),(-7.06,1.34,4.96)];ub=-7.45;zp=.15
    def ring(u,w1,z1,w2,z2):   # face between two openings
        FI(b,[(u,vc-w1,zp),(u,vc-w2,zp),(u,vc-w2,z2),(u,vc-w1,z1)],N,(1,0,0));FI(b,[(u,vc+w1,zp),(u,vc+w2,zp),(u,vc+w2,z2),(u,vc+w1,z1)],N,(1,0,0));FI(b,[(u,vc-w1,z1),(u,vc+w1,z1),(u,vc+w2,z2),(u,vc-w2,z2)],N,(1,0,0))
    def rev(u0,u1,w,z):
        N='wl_rev';WV(b,vc-w,u1,u0,zp,z,N,1);WV(b,vc+w,u1,u0,zp,z,N,-1);FZ(b,R4(u1,u0,vc-w,vc+w),z,N,-1)
    rev(UN,UN-.08,w0,z0);ring(UN-.08,w0,z0,2.60,5.80);pu,pw,pz=C[0]
    for k,(u,w,z) in enumerate(C[1:]):
        if w==pw:   # groove 5 cm wide, 7 cm deep
            rev(pu,u+.05,w,z);g=.07;WU(b,u+.05,vc-w-g,vc-w,zp,z,N,-1);G_='wl_groove';WU(b,u+.05,vc+w,vc+w+g,zp,z,N,-1);WU(b,u+.05,vc-w-g,vc+w+g,z,z+g,N,-1);WV(b,vc-w-g,u,u+.05,zp,z+g,G_,1);WV(b,vc+w+g,u,u+.05,zp,z+g,G_,-1);FZ(b,R4(u,u+.05,vc-w-g,vc+w+g),z+g,G_,-1);ring(u,w+g,z+g,w,z)
        else:rev(pu,u,pw,pz);ring(u,pw,pz,w,z)
        pu,pw,pz=u,w,z
    rev(pu,ub,pw,pz);WU(b,ub,vc-pw,vc+pw,zp,pz,N,1)
    b.box(UN-.08,UN+.06,-5.72,.05,zp-.04,zp,'wl_plat');WU(b,UN+.03,-5.70,.03,0,zp-.04,'wl_plat',1);FZ(b,R4(ub,UN-.08,vc-w0,vc+w0),zp,'wl_plat',1)
    for v in(-5.70,.03):WV(b,v,UN,UN+.03,0,zp-.04,'wl_plat',-1 if v<0 else 1)
    for u,v,z in((-3.0,-4.35,5.80),(-3.0,-1.30,5.80),(-5.22,-4.08,5.68),(-5.22,-1.44,5.68)):b.lathe([(.07,z-.10),(.075,z)],'wl_plate',10,u,v);disc(b,u,v,z-.10,.07,'wl_lens')
    # ---- passage under the stair, corridor to the west
    FZ(b,R4(-6,UN,.96,VN),2.59,W,-1);WU(b,-6,.96,VN,0,2.59,W,1);b.box(-6,-5.97,1.45,2.35,0,2.08,BE,'wb');WU(b,-5.968,1.898,1.902,0,2.08,'wl_slot',1)
    sign(b,'low',[(-4.85,VN-.008,.45),(-4.53,VN-.008,.45),(-4.53,VN-.008,.60),(-4.85,VN-.008,.60)])
    ue=UN-6.4;WV(b,-8.2,ue,UN,0,2.70,'wl_pier',1);WV(b,-6.6,ue,UN,0,2.70,W,-1);FZ(b,R4(ue,UN,-8.2,-6.6),2.70,W,-1);WU(b,ue,-8.2,-6.6,0,2.70,'wl_blind',1);b.box(ue,ue+.05,-8.0,-6.8,0,2.3,'wl_frame','wb');WU(b,ue+.055,-7.92,-7.44,.1,2.2,'in_glass',1);WU(b,ue+.055,-7.36,-6.88,.1,2.2,'in_glass',1)
    b.box(-6.60,-5.20,-8.2,-8.17,0,2.12,BE,'sb');WV(b,-8.166,-5.902,-5.898,0,2.10,'wl_slot',1)
    for u in(-6.30,-5.60):WV(b,-8.166,u,u+.10,.25,1.85,'wl_blind',1)
    b.box(-3.90,-3.05,-8.2,-8.17,1.50,1.84,'wl_plate','s');b.box(ue,UN,-8.2,-8.185,0,.10,'wl_blind','sb')
    # ---- stair head: closed with plain doors (not seen in any photo)
    WV(b,.96,-5.5,UN,F2,HC,W,1);WU(b,-5.5,.96,VN,F2,HC,W,1);b.box(-5.5,-5.47,1.25,2.55,F2,F2+2.10,BE,'wb');WU(b,-5.468,1.898,1.902,F2,F2+2.1,'wl_slot',1)
    for v in(1.60,2.10):WU(b,-5.466,v,v+.09,F2+.3,F2+1.8,'wl_blind',1)
    # ---- ceiling with the skylight recess
    P=[(-5.5,VN),(-5.5,.96),(UN,.96),(UN,RV1),(RU1,RV1),(RU1,RV0),(UN,RV0),(UN,-8.9),(11.8,-8.9),(11.8,1.8),(10.4,3.2),(9.0,3.2),(9.0,3.16),(UC,3.16),(UC,VN)];FZ(b,P,HC,W,-1)
    WV(b,RV0,RU0,RU1,HC,HR,W,1);WV(b,RV1,RU0,RU1,HC,HR,W,-1);WU(b,RU1,RV0,RV1,HC,HR,W,-1)
    PU,cu,CV,h=1.54,-2.05,(-3.6,-2.05),.59;cells=[(RU0 if k==0 else cu+PU*k-h,RU1 if k==7 else cu+PU*k+h,v-h,v+h) for k in range(8) for v in CV]
    for e,g in((RV0+.10,CV[0]-h),(CV[0]+h,CV[1]-h),(CV[1]+h,RV1-.10)):FZ(b,R4(RU0,RU1,e,g),HR,W,-1)
    for i in range(2,16):FZ(b,R4(cells[i-2][1],cells[i][0],cells[i][2],cells[i][3]),HR,W,-1)
    for v in(RV0,RV1-.10):FZ(b,R4(RU0,RU1,v,v+.10),HR+.02,'wl_cove',-1)
    for a,c,e,g in cells:
        for q,n in(([(a,e),(c,e)],(0,1,0)),([(c,e),(c,g)],(-1,0,0)),([(c,g),(a,g)],(0,-1,0)),([(a,g),(a,e)],(1,0,0))):F(b,[(*q[0],HR),(*q[1],HR),(*q[1],HT),(*q[0],HT)],N,n)
        t=.05
        for q in(R4(a,c,e,e+t),R4(a,c,g-t,g),R4(a,a+t,e+t,g-t),R4(c-t,c,e+t,g-t)):FZ(b,q,HT-.01,'wl_pink',-1)
        m=((a+c)/2,(e+g)/2,HT+.45);q=[(a+t,e+t,HT),(c-t,e+t,HT),(c-t,g-t,HT),(a+t,g-t,HT)]
        for i in range(4):F(b,[q[i],q[(i+1)%4],m],'in_sky',(0,0,-1))
        for p in q:bar(b,p,m,.016,'wl_pink',4)
        win(R,[(a+t,e+t,HT-.02),(a+t,g-t,HT-.02),(c-t,g-t,HT-.02),(c-t,e+t,HT-.02)],(0,0,-1),SKY)
    for v,s in((RV0,-1),(RV1,1)):      # flat panels beside the recess: dark slots
        o=v+s*.66
        for q in(R4(RU0,RU1,o-.006,o+.006),R4(RU1-.012,RU1,min(v,o),max(v,o)),R4(RU0,RU1,v+s*.018-.006,v+s*.018+.006)):FZ(b,q,HC-.003,'wl_slit',-1)
        for u in(1.0,4.2,7.3):FZ(b,R4(u,u+.008,min(v,o),max(v,o)),HC-.003,'wl_grey',-1)
        for u in(-1.0,2.1,5.4,8.0):FZ(b,R4(u,u+.7,v+s*.05,v+s*.064),HC-.004,'wl_slit',-1)
    for v in(.15,-5.80):               # cylindrical spots, 1.54 m apart
        for i in range(8):u=-2.0+1.535*i;b.lathe([(.075,HC-.15),(.085,HC-.14),(.085,HC)],'wl_plate',12,u,v);disc(b,u,v,HC-.149,.075,'wl_lens')
    for i in range(6):down(b,-4.7+3.05*i,2.10,HC)
    for u,v in((.73,.75),(5.2,1.4),(9.9,.9)):disc(b,u,v,HC-.03,.055,'wl_plate');b.lathe([(.055,HC-.03),(.055,HC)],'wl_plate',10,u,v)
    down(b,10.73,-4.33,HC);down(b,10.73,-1.5,HC);FZ(b,R4(10.0,10.5,1.1,1.6),HC-.004,'wl_grey',-1)
    R.add(b)
SKY=8.
def gallery(R):
    b=nb('gallery');W='wl_white';Pi=off(PATH,-.14);Pf=off(PATH,-.12)
    low=[(-.12,HS),(-.12,ZB),(0,ZB),(0,ZBAY)];b.sweep(PATH,low,CR);b.sweep(off(PATH,-.121),[(.0014,HS),(.0014,ZB)],W)
    up=[(0,ZBAY),(0,ZT-.055),(.03,ZT-.055),(.03,ZT),(-.17,ZT),(-.17,ZT-.055),(-.14,ZT-.055),(-.14,F2)]
    b.sweep(PATH[:3],up,CR);b.sweep(PATH[4:],up,CR);b.sweep(PATH[2:5],[(0,ZBAY),(-.14,ZBAY),(-.14,F2)],CR)
    b.sweep(PATH,[(.003,ZBAY-.01),(.003,ZBAY-.003)],'wl_joint')
    for p,q in zip(PATH,PATH[1:]):
        d=(V(q)-V(p));L=d.length;d/=L;n=V((d.y,-d.x));k=round(L/1.15)
        for i in range(0 if p!=PATH[0] else 1,k):
            a=V(p)+d*(L*i/k)+n*.003;c=a+d*.004;bay=p in PATH[2:4];F(b,[(*a,ZB),(*c,ZB),(*c,ZBAY if bay else ZT-.055),(*a,ZBAY if bay else ZT-.055)],'wl_grey',(n.x,n.y,0))
    # bay: glass, oak rail, planters
    for p,q in zip(off(PATH,-.07)[2:4],off(PATH,-.07)[3:5]):
        b.face([(*p,ZBAY+.02),(*q,ZBAY+.02),(*q,4.99),(*p,4.99)],'in_glass')
        for i in(1,2):a=V(p).lerp(V(q),i/3);b.box(a.x-.012,a.x+.012,a.y-.012,a.y+.012,ZBAY,5.0,'wl_steel','tb')
        d=(V(q)-V(p)).normalized();n=V((d.y,-d.x))
        for t in(.27,.76):a=V(p).lerp(V(q),t)-n*.17;R.put('ivy',*T(a.x,a.y,5.0),math.degrees(math.atan2(n.y,n.x))-90)
    b.sweep(off(PATH,-.07)[2:5],[(-.03,4.99),(.03,4.99),(.03,5.045),(-.03,5.045),(-.03,4.99)],'wl_oak')
    R.put('strand',*T(9.00,-1.61,4.98),45,1.12)
    # soffit, upper floors, walls behind
    FZ(b,Pf+[(UN,VP),(U0,VP),(U0,VN)],HS,W,-1);FZ(b,Pi+[(UN,-8.9),(11.8,-8.9),(11.8,1.8),(10.4,3.2),(9.0,3.2),(9.0,8.0),(UC,8.0)],F2,ST,1)
    WV(b,-8.9,UN,11.8,F2,HC,W,1);WU(b,UN,-8.9,-6.6,F2,HC,DK,1);b.box(UN,UN+.02,-8.2,-7.1,F2,F2+2.1,RED,'wb')
    for u in(1.2,5.4):b.box(u,u+1.3,-8.9,-8.87,F2,F2+2.10,RED,'sb')
    WU(b,11.8,-8.9,1.8,F2,HC,DK,-1);F(b,[(11.8,1.8,F2),(10.4,3.2,F2),(10.4,3.2,HC),(11.8,1.8,HC)],DK,(-1,-1,0));WV(b,3.2,9.0,10.4,F2,HC,DK,-1);WU(b,9.0,3.2,8.0,F2,HC,DK,-1)
    for v in(-6.9,-3.6,-1.0):b.box(11.75,11.8,v,v+1.4,F2,F2+2.12,RED,'eb');WU(b,11.748,v+.698,v+.702,F2,F2+2.1,'wl_slot',-1)
    WU(b,UC,VN+.35,8.0,F2,HC,W,1);WV(b,8.0,UC,9.0,F2,HC,W,-1);b.box(6.9,8.2,7.97,8.0,F2,F2+2.1,BE,'nb');FZ(b,R4(UC,9.0,3.16,8.0),6.60,TI,-1);WV(b,3.16,UC,9.0,6.60,HC,W,-1)
    for v in(4.2,6.0):FZ(b,R4(7.2,7.8,v,v+.6),6.595,'wl_tube',-1)
    # ---- round column through the bay
    for z0,z1,m in((0,HS,CR),(F2,HT-.4,W)):b.lathe([(.42,z0),(.42,z1)],m,32,9.50,-2.85)
    for z in(1.0,2.0):b.lathe([(.4215,z),(.4215,z+.006)],'wl_joint',32,9.50,-2.85)
    b.lathe([(.45,0),(.45,.08),(.42,.08)],'wl_grey',32,9.50,-2.85)
    # ---- soffits: downlights, grilles, diffusers, camera, smoke detectors
    for u,v in((10.20,-3.90),(10.20,-5.75),(10.35,-.02),(10.35,1.75)):down(b,u,v,HS)
    for u,v in((5.85,-7.28),(2.65,-7.28),(-.50,-7.28),(9.05,-7.28)):FZ(b,R4(u,u+.44,v-.22,v+.22),HS-.004,'wl_plate',-1);FZ(b,R4(u+.05,u+.39,v-.17,v+.17),HS-.007,'wl_paint',-1)
    for u,v in((5.35,-7.61),(3.17,-7.58),(2.77,-7.57),(.14,-7.56),(9.9,.9)):disc(b,u,v,HS-.005,.09,'wl_plate')
    for u,v in((9.85,-4.9),(9.75,.6)):FZ(b,R4(u,u+.16,v,v+.75),HS-.004,'wl_grey',-1)
    for u0 in(7.70,4.27,.93,-2.52):
        L=.98;WV(b,-6.535,u0,u0+L,HS+.115,HS+.235,'wl_grey',1)
        for j in range(4):b.box(u0+.02,u0+L-.02,-6.535,-6.522,HS+.125+j*.028,HS+.137+j*.028,'wl_plate','s')
    b.box(9.02,9.10,-1.32,-1.24,HS-.09,HS,'wl_plate','t');b.push(Matrix.Translation((9.0,-1.28,HS-.12)));b.box(-.12,.08,-.05,.05,-.05,.05,'wl_blind');b.pop()
    # ---- partition track and lintel over the dance room
    FZ(b,R4(UN,U0,VP-.02,VP+.02),HS-.003,'wl_slot',-1)
    # ---- entrance: glass doors in dark frames, wind lobby behind (the lobby is inferred)
    K='wl_frame';u=U0
    WU(b,u,1.80,VN,0,HS,DK,-1);WU(b,u,-8.75,-2.65,0,HS,DK,-1);b.box(u-.05,u+.05,-2.65,1.80,2.82,HS,K,'t');b.box(u-.05,u+.05,-2.65,1.80,2.24,2.38,K)
    for v,w in((-2.62,.06),(-2.06,.10),(-.335,.20),(1.34,.10),(1.77,.06)):b.box(u-.06,u+.06,v-w/2,v+w/2,0,2.82,K,'tb')
    for a,c in((-2.59,-2.11),(-2.01,-.435),(-.235,1.29),(1.39,1.74)):
        WU(b,u,a,c,2.38,2.82,'in_glass',-1);dbl=c-a>1;xs=[a,(a+c)/2,c] if dbl else [a,c]
        for p,q in zip(xs,xs[1:]):
            WU(b,u,p,q,.09,2.24,'in_glass',-1);b.box(u-.025,u+.025,p,q,.0,.09,K,'b')
            for e in(p,q):b.box(u-.025,u+.025,max(a,e-.035),min(c,e+.035),.09,2.24,K,'tb')
        if dbl:
            for s in(-.09,.09):m=(a+c)/2+s;bar(b,(u-.075,m,.85),(u-.075,m,1.55),.014,'wl_steel',8);[bar(b,(u-.025,m,z),(u-.075,m,z),.009,'wl_steel',6) for z in(.95,1.45)]
            v=(a+c)/2;b.box(u-.13,u-.08,v-.17,v+.17,2.60,2.75,'wl_blind','');man(b,u-.133,v,2.675,.115)
    WV(b,1.80,u,13.4,0,HS,DK,-1);WV(b,-2.65,u,13.4,0,HS,DK,1);FZ(b,R4(u,13.4,-2.65,1.80),HS,W,-1);o=13.4
    WU(b,o+.02,-2.65,1.80,0,HS,'in_sky',-1);win(R,[(o-.05,-2.5,.2),(o-.05,1.7,.2),(o-.05,1.7,2.8),(o-.05,-2.5,2.8)],(-1,0,0),.9)
    for v in(-2.60,-1.9,-1.16,-.43,.30,1.04,1.75):b.box(o-.05,o,v-.045,v+.045,0,HS,K,'etb')
    for z,h in((0,.12),(1.0,.08),(2.15,.12),(2.84,.08)):b.box(o-.04,o,-2.65,1.80,z,z+h,K,'e')
    # dark east wall south of the doors: panels, two steel strips, notices; a red-brown pier wall closes the corner (inferred)
    for v in(-3.0,-3.45,-3.9,-7.2,-6.4):WU(b,U0-.003,v,v+.008,0,HS,'wl_slot',-1)
    for v in(-4.40,-4.56):b.box(U0-.03,U0,v-.012,v+.012,.05,HS-.02,'wl_steel','e')
    for v,z in((-5.10,1.45),(-5.72,1.45)):b.box(U0-.02,U0,v,v+.50,z,z+.78,'wl_frame','e');sign(b,'note',[(U0-.022,v+.485,z+.015),(U0-.022,v+.015,z+.015),(U0-.022,v+.015,z+.765),(U0-.022,v+.485,z+.765)])
    b.box(U0-.012,U0,-8.75,-2.65,0,.10,'wl_blind','eb')
    # ---- south side: pier between two stacks of oak leaves, second pier at the east (inferred), wood wall to the corner
    PN=-8.28
    for u0,u1,seen in((2.97,3.34,1),(8.92,U0,0)):
        b.box(u0,u1,-9.0,PN,0,HS,'wl_pier' if seen else RED,'tb'+('' if seen else 'e'))
        if seen:
            v=PN;b.box(3.12,3.26,v,v+.012,2.05,2.16,'wl_plate','s');b.box(2.985,3.325,v,v+.012,1.37,1.53,'wl_plate','s')
            for i in range(4):b.box(3.01+i*.082,3.058+i*.082,v+.012,v+.014,1.47,1.51,'wl_blind','s')
            b.box(2.985,3.325,v,v+.012,.44,.68,'wl_plate','s');sign(b,'low',[(3.31,v+.014,.485),(3.00,v+.014,.485),(3.00,v+.014,.635),(3.31,v+.014,.635)])
    for u in(3.40,3.53,3.66,2.90,2.77,2.64,-2.34,-2.47,-2.60,8.86,8.73,8.60):R.put('leaf',*T(u,VP-.02),-90 if u!=8.60 else 90)
    FZ(b,R4(UN,8.92,-9.35,-9.10),.0,'wl_sill',1)
    R.add(b)
def dance(R):
    """the dance room as it shows through the open partitions in photos 04 and 05"""
    b=nb('dance');h=2.95;vr=-15.4;ur=-5.0;W='wl_paint'
    FZ(b,[(UN,-9.35),(UN,vr),(ur,vr),(ur,VT),(UE,VT),(UE,-9.35)],0,SP,1);FZ(b,[(UN,VP),(UN,vr),(ur,vr),(ur,VT),(UE,VT),(UE,VP)],h,TI,-1);WV(b,VP,UN,UE,HS,h,'wl_white',-1)
    WU(b,UN,vr,-9.05,0,2.13,W,1);WU(b,UN,vr,-9.05,2.13,h,'wl_beige',1);WV(b,vr,ur,UN,0,h,'wl_beige',-1);WU(b,UE,VT,-9.05,0,h,W,-1);b.box(UE-.015,UE,VT,-9.05,0,.10,'wl_grey','eb')
    # banner, radiators, pipes, hose cupboard, loudspeakers, whiteboard, curtains
    x=UN+.10;sign(b,'ban2',[(x,-11.10,2.23),(x,-9.20,2.23),(x,-9.20,2.88),(x,-11.10,2.88)]);sign(b,'ban1',[(x,-15.3,2.23),(x,-12.7,2.23),(x,-12.7,2.88),(x,-15.3,2.88)]);WU(b,x,-12.7,-11.10,2.23,2.88,'wl_banner',1)
    for v0,n,q in((-10.80,17,.0485),(-14.3,27,.05)):
        b.box(UN+.03,UN+.055,v0,v0+n*q,.19,1.64,'wl_cream','')
        for i in range(n):b.box(UN+.055,UN+.10,v0+i*q+.006,v0+i*q+q-.008,.15,1.68,'wl_cream','w')
    for v in(-9.79,-9.69):bar(b,(UN+.06,v,0),(UN+.06,v,h),.022,'wl_paint',8)
    b.box(UN,UN+.05,-9.52,-9.07,.10,1.96,'wl_paint','w');WU(b,UN+.052,-9.47,-9.12,.15,.68,'wl_hyd',1);WU(b,UN+.052,-9.47,-9.12,.82,1.90,'wl_hyd',1);b.push(Matrix.Translation((UN+.055,-9.295,1.58))@Matrix.Rotation(math.pi/2,4,'Y'));b.lathe([(.165,0),(.165,.01),(0,.01)],'wl_orange',16);b.lathe([(.05,.012),(0,.012)],'wl_paint',10);b.pop()
    for v,z0,z1 in((-10.02,0,.50),(-9.58,0,.44)):b.box(UN+.16,UN+.52,v,v+.41,z0,z1,'wl_blind','b');b.box(UN+.52,UN+.524,v+.04,v+.37,z0+.04,z1-.10,'wl_led','w');b.box(UN+.30,UN+.38,v+.12,v+.29,z1,z1+.03,'wl_blind','b')
    u=UN+.9;b.box(u,u+.03,-15.1,-13.9,.98,1.95,'wl_paint');[b.box(u-.02,u+.05,v-.02,v+.02,.12,1.95,'wl_oak','b') for v in(-15.12,-13.88)];[b.box(u-.25,u+.28,v-.02,v+.02,.06,.12,'wl_oak') for v in(-15.12,-13.88)];b.box(u-.0,u+.03,-15.1,-13.9,.84,.88,'wl_oak')
    def curt(p,q,z1=2.55):
        d=V(q)-V(p);L=d.length;d/=L;n=V((-d.y,d.x));k=int(L/.09);P=[V(p)+d*(L*i/k)+n*(.05 if i%2 else 0) for i in range(k+1)]
        for a,c in zip(P,P[1:]):b.face([(*a,.03),(*c,.03),(*c,z1),(*a,z1)],'wl_curt')
    curt((ur+.12,vr-.15),(ur+.12,vr-.75));curt((ur+.4,vr-.10),(UN-.05,vr-.10))
    # glazed doors in white frames: west recess and the south side towards the terrace
    def gl(ax,c,a0,a1,n,s):
        f=(lambda a,z,o:(c+s*o,a,z)) if ax=='u' else (lambda a,z,o:(a,c+s*o,z));nn=(s,0,0) if ax=='u' else (0,s,0);F(b,[f(a0,0,0),f(a1,0,0),f(a1,2.55,0),f(a0,2.55,0)],'in_sky',nn)
        bx=lambda p,q,z0,z1,t:b.box(*((min(c,c+s*t),max(c,c+s*t),p,q) if ax=='u' else (p,q,min(c,c+s*t),max(c,c+s*t))),z0,z1,'wl_paint')
        for i in range(n+1):a=a0+(a1-a0)*i/n;bx(a-.05,a+.05,0,2.55,.05)
        for z0,z1 in((0,.10),(2.0,2.08),(2.47,2.60)):bx(a0,a1,z0,z1,.045)
        win(R,[f(a0,.1,.08),f(a1,.1,.08),f(a1,2.5,.08),f(a0,2.5,.08)],nn,.8)
    WU(b,ur,VT,vr,0,h,W,1,[(-18.7,-16.3,0,2.55)]);gl('u',ur,-18.7,-16.3,3,1)
    B3=[(-3.9,-1.0),(.3,3.2),(4.6,7.5)];WV(b,VT,ur,UE,0,h,W,1,[(a,c,0,2.55) for a,c in B3])
    for a,c in B3:gl('v',VT,a,c,4,1);curt((a-.05,VT+.12),(a-.50,VT+.12));curt((c+.50,VT+.12),(c+.05,VT+.12))
    for v in(-10.7,-13.4,-16.6):
        for u in(-.4,3.0,6.4):FZ(b,R4(u,u+1.2,v,v+.30),h-.004,'wl_tube',-1);R.lamp(T(u+.6,v+.15,h-.03),26,(.3,1.2),3900,'area')
    R.add(b)
def build():
    R=Room('mmwl_lobby','蒙民伟楼门厅',spawn=(0,1.35,0,-10))
    walls(R);stair(R);shell(R);gallery(R);dance(R)
    R.put('piano',*T(-3.35,-4.33,.15),-14);R.put('bench',*T(-4.17,-4.62,.15),-14)
    R.put('palm',*T(-2.28,-6.08),20);R.put('palm',*T(-2.15,.42),150);R.put('palm',*T(5.62,2.38,.9),260)
    # ---- lamps
    for u in(-3.2,1.4,4.5,7.7):R.lamp(T(u,2.05,HC-.05),26,(.12,.5),3500,'area')
    for v in(RV0+.12,RV1-.12):R.lamp(T(3.3,v,HR-.06),175,(.10,11.6),6300,'area')
    R.lamp(T(10.7,-3.0,HC-.05),40,(.2,3.0),4000,'area')
    for u,v in((10.2,-4.8),(10.3,.8)):R.lamp(T(u,v,HS-.03),26,(1.9,.12),4300,'area')
    for u in(1.0,5.6):R.lamp(T(u,-7.4,HS-.03),22,(.4,2.2),5000,'area')
    R.lamp(T(7.5,5.2,6.55),190,(2.4,.6),4500,'area');R.lamp(T(-5.6,-7.4,2.66),9,(.5,1.0),4200,'area');R.lamp(T(-4.2,1.9,2.55),9,(.5,1.0),3800,'area');R.lamp(T(4.0,-7.7,HC-.05),40,(.3,6.0),4800,'area')
    R.lamp(T(7.5,5.0,5.9),70,(2.2,3.5),4600,'area',(0,0,1));R.lamp(T(-4.0,1.9,6.1),14,(.8,1.6),3200,'area',(0,0,1))      # brighten the tiled ceiling (photo 03) and the head of the stair (photo 02)
    R.lamp(T(12.3,-.4,HS-.03),14,(2.0,.3),3800,'area')
    R.exit(-1.0,2.6,0,.6)
    v=lambda n,c,l,f:R.view(n,T(*c),T(*l),f)
    v('门厅',(8.3,-6.0,1.6),(3.6,-1.2,3.1),76);v('壁龛钢琴',(6.6,-3.6,1.6),(-2.8,-2.7,2.5),50);v('天窗回廊',(1.2,-6.0,1.6),(6.4,-1.75,5.5),62);v('石阶',(7.3,-3.5,1.6),(1.6,.75,2.3),56);v('折叠隔断',(8.7,-3.7,1.6),(-.2,-7.7,1.9),52);v('楼梯顶',(-2.3,1.75,F2+1.6),(6.6,-3.4,3.6),66)
    return R
