"""丁香园, the round dining hall (built 1987 as 十四食堂), state of 2021/22.  Facts: research/in_dingxiang.md.
Radii, heights, lamps, bays and table rows were solved from the photographs (01, 02, 05, 08, 25, 26) with one common camera fit: sky band r 14.3, lamps 10 at r 2.53 and 22 at r 8.98, 44 band panels, tables 1.2 x .6 in 12 rows.
Angles a: degrees seen from the middle of the hall, 0 = 南门, growing clockwise seen from above (to the right for somebody who looks at the wall).  Frame: outer door of the porch in y=0, hall centre (0,20.8)."""
from inkit import *
YC,RW,RT,RB,ZT,ZB,ZW=20.8,14.9,14.3,14.48,3.655,2.83,2.86
def hx(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
P=PLAIN
P.update(dx_dome=(hx('5F91C2'),.75,0),dx_beam=(hx('E6DED6'),.8,0),dx_beamd=(hx('46709A'),.8,0),dx_cream=(hx('D8C795'),.75,0),dx_white=(hx('DEDEDA'),.45,0),dx_acw=(hx('E4E6E6'),.35,0),dx_blk=(hx('17181A'),.45,0),dx_rub=(hx('1B1B1D'),.55,0),dx_steel=(hx('B4B6B5'),.26,.6),dx_steeld=(hx('77797A'),.32,.35),dx_mir=(hx('C2C8CB'),.10,.75),dx_alu=(hx('9A9FA2'),.35,.3),dx_grey=(hx('8F959A'),.4,.15),dx_top=(hx('E9ECEE'),.16,0),
  dx_band=(hx('22495C'),.5,0),dx_box=(hx('A6D4E2'),.7,0),dx_yel=(hx('E2A91E'),.45,0),dx_red=(hx('B5232B'),.45,0),dx_org=(hx('E2562A'),.45,0),dx_blue=(hx('2A5FA8'),.45,0),dx_pink=(hx('D9A0C6'),.4,0),dx_vio=(hx('A45CA6'),.4,0),dx_brass=(hx('A58A4A'),.35,.3),dx_skirt=(hx('4A3A30'),.6,0),dx_brown=(hx('5B4133'),.6,0),dx_wood=(hx('B98A4E'),.45,0),dx_grille=(hx('2C3B42'),.7,0),dx_frost=(hx('B9C8C2'),.35,0),dx_lampg=(hx('A3ABAF'),.4,.3),dx_dark=(hx('2A2C2C'),.8,0),dx_green=(hx('2BA05A'),.5,0),
  dx_f1=(hx('8C6404'),.75,0),dx_f2=(hx('783A06'),.7,0),dx_f3=(hx('466F0A'),.75,0),dx_f4=(hx('B08A06'),.75,0),dx_f5=(hx('4A2A08'),.7,0),dx_brick=(hx('5A3630'),.8,0),dx_potor=(hx('C87400'),.35,0),dx_hood=(hx('6E7779'),.30,.35),dx_lobfl=(hx('8A6F58'),.3,0))
EMIT.update(dx_lamp=((1,.985,.95),9.),dx_tube=((.95,.98,1),5.),dx_warm=((1,.66,.15),15.),**{'dx_g%d'%i:((1,.60-.013*i,.045-.003*i),1.25*.82**i) for i in range(8)},dx_exit=((.10,.95,.40),2.),dx_scr=((.80,.95,.10),1.6),dx_blu=((.10,.22,1.),1.5),dx_back=((.90,.95,1),2.2))
NS=20;_g=[(0,.002,.20,.34),(.22,.004,.36,.50),(.42,.020,.56,.66),(.60,.16,.80,.86),(.80,.62,1.0,1.02),(1,1.40,1.46,1.46)]
def _mix(t):
    for a,b in zip(_g,_g[1:]):
        if t<=b[0]:u=(t-a[0])/(b[0]-a[0]);return tuple(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
SK=[('dx_s%d'%i,_mix((i+.5)/NS),1.18) for i in range(NS)]
EMIT.update({n:(c,p) for n,c,p in SK})
for n,s in(('terrazzo',1.6),('slat',1.),('tilew',1.6),('tiled',1.6),('tiler',1.2),('lam',1.),('ply',1.),('tileb',1.6),('inox',1.4)):SIZE['in_dingxiang_'+n]=s
TZ,SL,TW,TD,TR,LA,PY,TB,IX=['in_dingxiang_'+n for n in('terrazzo','slat','tilew','tiled','tiler','lam','ply','tileb','inox')]
zd=lambda r:6.45-.01134*r*r                                   # underside of the dome
_sz={}
def aspect(n):
    if n not in _sz:i=bpy.data.images.load(f'{TEX}ins_dingxiang_{n}.png',check_existing=True);_sz[n]=i.size[0]/i.size[1]
    return _sz[n]
def sign(b,n,x,y,z,w=None,h=None):
    """quad facing -y, centre x,z"""
    a=aspect(n);w=w or h*a;h=h or w/a;b.face([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],'ins_dingxiang_'+n,[(0,0),(1,0),(1,1),(0,1)])
def quad(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def flat(b,x0,x1,y0,y1,z,m,up=1):q=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];b.face(q if up else q[::-1],m)
def rbox(b,x0,x1,y0,y1,z0,z1,r,m,n=4,mt=None,bottom=True,bev=0):
    """box with rounded vertical corners"""
    p=[]
    for cx,cy,s in((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):p+=[(cx+r*math.cos(math.radians(s+90*i/n)),cy+r*math.sin(math.radians(s+90*i/n))) for i in range(n+1)]
    b.prism(p,z0,z1-bev,m,not bev,bottom,mt)
    if bev:
        cx,cy=(x0+x1)/2,(y0+y1)/2;k=lambda q:(cx+(q[0]-cx)*(1-2*bev/(x1-x0)),cy+(q[1]-cy)*(1-2*bev/(y1-y0)));N=len(p)
        for i in range(N):u,v=p[i],p[(i+1)%N];b.face([(*u,z1-bev),(*v,z1-bev),(*k(v),z1),(*k(u),z1)],m,None,True)
        b.fill([(*k(q),z1) for q in p],mt or m)
def pipe(b,pts,r,m,seg=8):
    for p,q in zip(pts,pts[1:]):b.tube(p,q,r,m,seg)
    for p in pts[1:-1]:b.ball(r*1.02,*p,m,6)
# ================================================================== furniture
def table(lod=1):
    b=B('table');rbox(b,-.6,.6,-.3,.3,.722,.75,.05,'dx_top',5,bev=.004)
    for x in(-.33,.33):b.box(x-.024,x+.024,-.03,.03,.012,.70,'dx_grey','bt');b.box(x-.05,x+.05,-.06,.06,0,.012,'dx_grey','b')
    b.box(-.45,.45,-.025,.025,.69,.722,'dx_grey','t');b.box(-.42,.42,-.02,.02,.30,.345,'dx_grey','')
    for sy in(-1,1):
        for x in(-.34,.34):
            with b.at(x,sy*.42,0,0 if sy<0 else 180):              # seat: outside edge towards -y
                b.box(-.03,.03,.02,.42,.355,.385,'dx_grey','')      # arm to the table
                rbox(b,-.20,.20,-.18,.18,.405,.425,.035,PY,3,bev=.003);b.box(-.185,.185,-.165,.165,.385,.405,'dx_rub','t')
                b.cyl(.034,.0,.20,'dx_grey',0,-.02,10,False);b.cyl(.036,.20,.385,'dx_rub',0,-.02,10,False);b.lathe([(.055,0),(.05,.012),(.034,.014)],'dx_rub',10,0,-.02)
                for s in(-1,1):                                     # bent tubes that carry the roll
                    p=[(s*.235,.12,.40),(s*.235,-.06,.385),(s*.235,-.17,.43),(s*.235,-.235,.54),(s*.235,-.245,.64),(s*.235,-.225,.70)]
                    for u,v in zip(p,p[1:]):b.tube(u,v,.013,'dx_grey',5)
                    b.tube((s*.2,.05,.392),(s*.235,.05,.392),.012,'dx_grey',5)
                b.tube((-.215,-.225,.70),(.215,-.225,.70),.037,'dx_rub',10)
                for s in(-1,1):b.tube((s*.215,-.225,.70),(s*.262,-.225,.70),.022,'dx_alu',8)
    return b.build()
def _lamp(name,rod):
    b=B(name);b.lathe([(.168,0),(.172,.012),(.125,.075),(.085,.095),(.085,.105)],'dx_lampg',20);b.lathe([(.085,.105),(.095,.11),(.095,.125),(.08,.13),(.08,.14),(.09,.145),(.09,.165),(.05,.19),(.02,.20),(.02,.23),(0,.23)],'dx_blk',14)
    b.face([(.165*math.cos(-math.pi*i/10),.165*math.sin(-math.pi*i/10),.004) for i in range(20)],'dx_lamp');b.tube((0,0,.22),(0,0,rod),.006,'dx_steeld',5)
    b.lathe([(.27,rod+.01),(.255,rod-.022),(.21,rod-.025),(.20,rod-.008),(.155,rod-.008),(.145,rod-.03),(.10,rod-.032),(.09,rod-.012),(.05,rod-.012),(.04,rod-.04),(0,rod-.045)][::-1],'dx_dome',22);return b.build()
def lampi():return _lamp('lampi',zd(2.53)-3.98)
def lampo():return _lamp('lampo',zd(8.98)-3.665)
def sky(k):
    """one back-lit panel: a graded sky with clouds, drawn as smooth coloured shapes. Origin: middle of the lower edge; x to the right, leaning towards -y at the top"""
    W,H=2.05,math.hypot(RB-RT,ZT-ZB);w0,w1=2*RB*math.sin(math.pi/44)/2,2*RT*math.sin(math.pi/44)/2;b=B(f'sky{k}');rng=np.random.default_rng(31+k*7)
    ey,ez=(RT-RB)/H,(ZT-ZB)/H
    def pt(u,v,d=0):                                              # u -1..1, v 0..1, d off the face
        w=w0+(w1-w0)*v;return (u*w,ey*H*v-d*ez,ez*H*v+d*ey)
    fu=1-.022/w0;f0,f1=.03,.965
    for q in([(-1,0),(1,0),(1,f0),(-1,f0)],[(-1,f1),(1,f1),(1,1),(-1,1)],[(-1,f0),(-fu,f0),(-fu,f1),(-1,f1)],[(fu,f0),(1,f0),(1,f1),(fu,f1)]):b.face([pt(u,v,.012) for u,v in q],'dx_band')
    b.face([pt(-fu,f0,-.004),pt(fu,f0,-.004),pt(fu,f1,-.004),pt(-fu,f1,-.004)],'dx_s8')
    # brightness field 0..1: pale towards the lower edge, clouds with a lit upper side and thin veils; cut into NS shades
    nx,ny=60,23;X=np.linspace(-fu,fu,nx+1);Y=np.linspace(f0,f1,ny+1);gx,gy=np.meshgrid(X,Y)
    def fbm(cs,ax=1.,p=.55):
        q=np.zeros_like(gx);w=1.;t=0
        for c in cs:
            C=max(1,int(c*ax));g=rng.random((c+2,2*C+2));u=(gx+1)/2*2*C*.999;v=gy*c*.999;a,e=u.astype(int),v.astype(int);p_,o=u-a,v-e;p_=p_*p_*(3-2*p_);o=o*o*(3-2*o);q+=w*((g[e,a]*(1-p_)+g[e,a+1]*p_)*(1-o)+(g[e+1,a]*(1-p_)+g[e+1,a+1]*p_)*o-.5);t+=w;w*=p
        return q/t
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    base=.10+.44*(1-gy)**1.5+.10*fbm((2,4),.6)
    cl=[[(-.40,.50,.34,.22),(-.12,.38,.26,.13),(.60,.32,.30,.11)],[(.26,.54,.32,.24),(.56,.40,.28,.15),(-.02,.36,.22,.10),(-.70,.28,.24,.08)],[(-.10,.36,.42,.14),(.12,.50,.22,.18),(.76,.60,.20,.11),(-.76,.62,.20,.10)]][k%3]
    F=np.zeros_like(gx)
    for cx,cy,sx,sy in cl:e=np.where(gy<cy,.60,1.15);F=np.maximum(F,np.exp(-(((gx-cx)/sx)**2+((gy-cy)/(sy*e))**2)*.8))
    n1=fbm((4,8,15,22),.7,.55);al=ss(.30,.92,F*(1+2.3*n1)+.22*n1);sh=np.clip(.84+.35*(F-.5)+.9*n1,.62,1.)
    veil=.55*ss(.05,.32,fbm((3,7,15),.35,.6))*np.exp(-((gy-.30)/.22)**2)
    F=base+(1-base)*np.maximum(al*sh,veil);F=np.clip(F,.004,.996)*NS
    def cut(P_,lv,up):                                            # part of a polygon (x,y,f) above or below a level
        o=[]
        for a_,c_ in zip(P_,P_[1:]+P_[:1]):
            i_,j_=(a_[2]>=lv)==up,(c_[2]>=lv)==up
            if i_:o.append(a_)
            if i_!=j_:t=(lv-a_[2])/(c_[2]-a_[2]);o.append((a_[0]+t*(c_[0]-a_[0]),a_[1]+t*(c_[1]-a_[1]),lv))
        return o
    for j in range(ny):
        run=None
        for i in range(nx+1):
            w=F[j:j+2,i:i+2] if i<nx else None;lo=int(w.min()) if i<nx else -1;one=i<nx and int(w.max())==lo
            if run and not(one and lo==run[1]):b.face([pt(X[run[0]],Y[j]),pt(X[i],Y[j]),pt(X[i],Y[j+1]),pt(X[run[0]],Y[j+1])],'dx_s%d'%run[1]);run=None
            if one:run=run or (i,lo)
            elif i<nx:
                c=[(X[i],Y[j],F[j,i]),(X[i+1],Y[j],F[j,i+1]),(X[i+1],Y[j+1],F[j+1,i+1]),(X[i],Y[j+1],F[j+1,i])]
                for l in range(lo,int(w.max())+1):
                    o=cut(cut(c,l,True),l+1,False) if l>lo else cut(c,l+1,False)
                    if len(o)>2:b.face([pt(u,v) for u,v,_ in o],'dx_s%d'%l)
    return b.build()
def sky0():return sky(0)
def sky1():return sky(1)
def sky2():return sky(2)
def actall():
    b=B('actall');rbox(b,-.27,.27,-.17,.17,.04,1.80,.03,'dx_acw',3,bev=.006,bottom=False);b.box(-.25,.25,-.15,.15,0,.04,'dx_dark','bt');quad(b,-.215,.215,1.42,1.72,-.1715,'dx_blk')
    for i in range(6):b.box(-.215,.215,-.185,-.17,1.435+i*.047,1.455+i*.047,'dx_acw','n')
    quad(b,-.05,.05,1.05,1.22,-.1712,'dx_grey')
    for i in range(12):quad(b,-.16,.16,.16+i*.045,.175+i*.045,-.1712,'dx_grey')
    return b.build()
def acbig():
    b=B('acbig');rbox(b,-.62,.62,-.21,.21,.06,1.82,.02,'dx_acw',2,bev=.005,bottom=False);b.box(-.6,.6,-.19,.19,0,.06,'dx_dark','bt');quad(b,-.60,.60,1.40,1.775,-.2115,'dx_blk')
    for i in range(6):b.face([(-.59,-.232,1.43+i*.058),(.59,-.232,1.43+i*.058),(.59,-.212,1.462+i*.058),(-.59,-.212,1.462+i*.058)],'dx_dark')
    c=[(-.12+.17*math.cos(math.pi*i/12),1.25+.055*math.sin(math.pi*i/12)) for i in range(24)];b.fill([(x,-.213,z) for x,z in c],'dx_grey');quad(b,-.20,-.04,1.225,1.275,-.2145,'dx_steeld');quad(b,-.6,.6,.08,.30,-.2115,'dx_grey');sign(b,'acnote',-.49,-.2135,1.30,.20);return b.build()
def radiator():
    b=B('radiator')
    for i in range(9):
        x=-.32+i*.08
        for y in(-.045,.045):b.tube((x,y,.12),(x,y,.74),.019,'dx_white',6)
        b.box(x-.026,x+.026,-.066,.066,.71,.76,'dx_white','b');b.box(x-.026,x+.026,-.066,.066,.10,.15,'dx_white','')
        if i in(0,8):b.box(x-.02,x+.02,-.06,.06,0,.1,'dx_white','bt')
    b.tube((-.36,0,.73),(.36,0,.73),.022,'dx_white',6);b.tube((-.36,0,.13),(.36,0,.13),.022,'dx_white',6);return b.build()
def sconce():
    b=B('sconce');b.lathe([(.085,0),(.085,.40)],'dx_acw',12,0,0,180,360)
    for z in(0,.05,.34,.39):b.lathe([(.088,z-.008),(.092,z),(.092,z+.018),(.088,z+.026)],'dx_steeld',12,0,0,180,360)
    b.face([(.085*math.cos(math.radians(360-15*i)),.085*math.sin(math.radians(360-15*i)),0) for i in range(13)],'dx_acw');return b.build()
def _tray(n,c,c2):
    b=B(n);b.box(-.17,.17,-.24,.24,0,.012,'dx_steel','b');rng=np.random.default_rng(len(n)+ord(n[-1]));N,M=11,14;H=rng.uniform(.012,.050,(M+1,N+1))*.6+.018*np.sin(np.linspace(0,math.pi,N+1))[None]+.008;H[0]=H[-1]=.012;H[:,0]=H[:,-1]=.012
    for s,p in((0,((-.17,-.24),(.17,-.24))),(1,((.17,-.24),(.17,.24))),(2,((.17,.24),(-.17,.24))),(3,((-.17,.24),(-.17,-.24)))):(u,v)=p;b.face([(*u,0),(*v,0),(*v,.045),(*u,.045)],'dx_steel');b.face([(v[0],v[1],.045),(v[0]*.94,v[1]*.955,.045),(u[0]*.94,u[1]*.955,.045),(u[0],u[1],.045)][::-1],'dx_steel')
    for j in range(M):
        for i in range(N):
            q=[(-.16+.32*(i+a)/N,-.23+.46*(j+k)/M,H[j+k,i+a]) for a,k in((0,0),(1,0),(1,1),(0,1))];m=c if rng.random()<.72 else c2;b.face(q[:3],m);b.face([q[0],q[2],q[3]],m if rng.random()<.6 else c2)
    return b.build()
def traya():return _tray('traya','dx_f1','dx_f4')
def trayb():return _tray('trayb','dx_f2','dx_f5')
def trayc():return _tray('trayc','dx_f3','dx_f4')
def scale():
    b=B('scale');b.box(-.13,.13,-.10,.12,0,.03,'dx_lampg','b');b.face([(-.13,-.10,.03),(.13,-.10,.03),(.13,.02,.17),(-.13,.02,.17)],'dx_blk');b.box(-.13,.13,.02,.12,.03,.17,'dx_lampg','sb');b.box(-.16,.16,-.06,.16,-.0,.022,'dx_steel','b')
    f=lambda u,t:(u,-.10+.12*t,.03+.14*t);b.face([tuple(np.add(f(u,t),(0,-.002,.002))) for u,t in((-.09,.5),(.03,.5),(.03,.88),(-.09,.88))],'dx_scr');b.face([tuple(np.add(f(u,t),(0,-.002,.002))) for u,t in((.05,.2),(.11,.2),(.11,.88),(.05,.88))],'dx_grey');return b.build()
def cab():
    """steel cupboard at a pier: card machine, chopstick box"""
    b=B('cab');b.box(-.36,.36,-.24,.24,.08,.84,IX,'bt');b.box(-.39,.39,-.27,.25,.84,.87,'dx_steel','');b.box(-.004,.004,-.2425,-.24,.12,.80,'dx_dark','nbt');b.box(-.34,.34,-.2,.2,0,.08,'dx_dark','bt')
    for x in(-.05,.05):b.box(x-.01,x+.01,-.262,-.24,.42,.56,'dx_alu','n')
    b.box(-.30,-.02,-.20,.08,.87,1.10,'dx_acw','b');b.face([(-.28,-.2015,.90),(-.04,-.2015,.90),(-.04,-.2015,1.0),(-.28,-.2015,1.0)],'dx_blk');b.face([(-.25,-.2025,.92),(-.09,-.2025,.92),(-.09,-.2025,.98),(-.25,-.2025,.98)],'dx_blu')
    b.box(.06,.34,-.06,.14,.87,1.19,'dx_org','b')
    for i in range(4):x=.095+i*.07;b.lathe([(.022,.88),(.024,1.10)],'dx_acw',8,x,-.085);b.fill([(x-.028,-.061,1.10),(x+.028,-.061,1.10),(x+.028,-.061,1.16),(x-.028,-.061,1.16)],'dx_blk')
    return b.build()
def bowls():
    b=B('bowls')
    for x,y,n in((-.13,0,14),(.10,.03,10),(.0,-.18,6)):
        for i in range(n):z=i*.018;b.lathe([(.05,z),(.10,z+.035),(.105,z+.04),(.10,z+.041)],'dx_pink' if n!=6 else 'dx_vio',12,x,y)
    return b.build()
def pots():
    b=B('pots')
    for x,r,h in((-.42,.17,.24),(0,.21,.16),(.42,.15,.30)):b.lathe([(r*.94,0),(r,.02),(r,h),(r*1.05,h+.01),(r*.95,h+.012),(r*.93,.05),(0,.05)],'dx_steel',16,x,0)
    return b.build()
def rack():
    b=B('rack')
    for x in(-.45,.45):
        for y in(-.2,.2):b.box(x-.015,x+.015,y-.015,y+.015,0,1.6,'dx_steeld','bt')
    for z in(.25,.70,1.15,1.58):b.box(-.46,.46,-.22,.22,z,z+.02,'dx_steel','')
    rng=np.random.default_rng(3)
    for z in(.27,.72,1.17):
        x=-.42
        while x<.25:w=rng.uniform(.16,.30);h=rng.uniform(.08,.22);b.box(x,x+w,-.16,.16,z,z+h,['dx_acw','dx_steeld','dx_blue','dx_acw'][rng.integers(4)],'b');x+=w+.04
    return b.build()
def plates():
    b=B('plates')
    for i in range(15):z=i*.0165;b.lathe([(.06,z),(.115,z+.011),(.12,z+.016),(.112,z+.0165)],'dx_pink' if i%5 else 'dx_vio',14)
    b.lathe([(.112,.247),(.07,.238),(0,.238)],'dx_pink',14);return b.build()
def potor():
    b=B('potor');b.lathe([(.17,0),(.205,.03),(.215,.17),(.225,.18),(.21,.182),(.20,.11),(0,.11)],'dx_potor',20)
    for q in(-1,1):b.tube((q*.21,-.05,.14),(q*.25,0,.145),.010,'dx_potor',6);b.tube((q*.25,0,.145),(q*.21,.05,.14),.010,'dx_potor',6)
    return b.build()
ITEMS={f.__name__:f for f in(plates,potor,table,lampi,lampo,sky0,sky1,sky2,actall,acbig,radiator,sconce,traya,trayb,trayc,scale,cab,bowls,pots,rack)}
# ================================================================== the wall ring
class Bay:
    """frame of a chord of the ring: x to the right, y outwards (0 = plane of the wall line), h = half width"""
    def __init__(s,R,b,a0,a1,r=RW):s.R,s.b,s.am=R,b,(a0+a1)/2;s.h=r*math.sin(math.radians(a1-a0)/2);s.y0=r*math.cos(math.radians(a1-a0)/2);s.t=math.radians(180-s.am)
    def __enter__(s):s.b.at(0,YC,0,180-s.am).at(0,s.y0,0);return s
    def __exit__(s,*a):s.b.pop();s.b.pop()
    def w(s,x,y,z=0):y+=s.y0;c,q=math.cos(s.t),math.sin(s.t);return (x*c-y*q,YC+x*q+y*c,z)
    def put(s,n,x,y,z=0,rot=0,k=1):X=s.w(x,y,z);s.R.put(n,*X,math.degrees(s.t)+rot,k)
    def x(s,a):"""local x of the wall point at angle a (deg)""";return (s.y0)*math.tan(math.radians(a-s.am))
def upper(b,h,z0=ZW):
    """ring beam over a bay: pale below the band, blue-grey above it"""
    quad(b,-h,h,z0,3.30,0,'dx_beam') if z0<3.3 else None;quad(b,-h,h,max(3.30,z0),zd(RW)+.02,0,'dx_beamd')
def counter(k,x0,x1,lit=True,trays='abc',scales=1,ends=(1,1)):
    """stainless front, curved glass case with trays; the front leans into the hall by .5 m"""
    b=k.b;b.box(x0,x1,-.46,.30,.10,.84,IX,'bnt');b.box(x0+.02,x1-.02,-.40,.2,0,.10,'dx_dark','bnt');b.box(x0-.02,x1+.02,-.56,.42,.84,.872,'dx_steel','')
    n=max(1,round((x1-x0)/.9))
    for i in range(1,n):x=x0+(x1-x0)*i/n;b.box(x-.003,x+.003,-.463,-.46,.12,.82,'dx_dark','nbt')
    b.box(x0,x1,-.06,.36,1.30,1.335,'dx_steel','')
    A=[(-.34+.26*(1-math.cos(math.pi/2*i/6)),.872+.428*math.sin(math.pi/2*i/6)) for i in range(7)]
    for (y0,z0),(y1,z1) in zip(A,A[1:]):b.face([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],'in_glass')
    for x in(x0,x1):
        b.fill([(x,y,z) for y,z in A]+[(x,.34,1.30),(x,.34,.872)],'in_glass')
        for (y0,z0),(y1,z1) in zip(A,A[1:]):b.tube((x,y0,z0),(x,y1,z1),.007,'dx_brass',5)
        b.box(x-.02,x+.02,.31,.35,.872,1.30,'dx_steel','bt')
    if lit:b.box(x0+.04,x1-.04,-.02,.04,1.268,1.30,'dx_warm','t');[quad(b,x0+.03,x1-.03,u,v,.335,m) for u,v,m in[(1.28-.0475*(i+1),1.28-.0475*i,'dx_g%d'%i) for i in range(8)]]
    m=max(1,int((x1-x0-.05)/.36));s=(x1-x0)/m;rng=np.random.default_rng(int(abs(k.am)*10))
    if trays:
        for i in range(m):k.put('tray'+trays[rng.integers(len(trays))],x0+s*(i+.5),.05,.874)
    for i in range(scales):k.put('scale',x0+(x1-x0)*((i+.5)/scales)+.28*(-1)**i,.16,1.336)
def post(b,x,z1=ZW,r=.035,y=0,z0=0):b.tube((x,y,z0),(x,y,z1),r,'dx_alu',10)
def frontglass(k,x0,x1,z0=1.74,cards='cards'):
    b=k.b;quad(b,x0,x1,z0,ZW-.05,.005,'in_glass');b.box(x0,x1,-.022,.028,ZW-.055,ZW,'dx_alu','n');b.box(x0,x1,-.012,.02,z0-.03,z0,'dx_alu','')
    if cards:
        w=min(1.7,(x1-x0)*.8);sign(b,cards,(x0+x1)/2,.03,z0-.05,w,w*.19)
def kitchen(k,D,lamp=True,win=None,z=ZW,wide=.25,shelf=1,tile=TW,hood=0,dark=False):
    """white tiled room behind a bay"""
    b=k.b;h,H=k.h,k.h+wide;m=tile
    b.face([(-h,0,0),(h,0,0),(H,D,0),(-H,D,0)],TR);b.face([(-h,0,z),(-H,D,z),(H,D,z),(h,0,z)],LA)
    b.face([(-h,0,0),(-H,D,0),(-H,D,z),(-h,0,z)],m);b.face([(H,D,0),(h,0,0),(h,0,z),(H,D,z)],m)
    if win:
        x0,x1,z0,z1=win;b.fill([(-H,D,0),(H,D,0),(H,D,z),(-H,D,z)],m,[[(x0,D,z0),(x1,D,z0),(x1,D,z1),(x0,D,z1)]])
        for q in([(x0,D,z0),(x1,D,z0),(x1,D+.25,z0),(x0,D+.25,z0)],[(x0,D,z1),(x0,D+.25,z1),(x1,D+.25,z1),(x1,D,z1)],[(x0,D,z0),(x0,D+.25,z0),(x0,D+.25,z1),(x0,D,z1)],[(x1,D,z1),(x1,D+.25,z1),(x1,D+.25,z0),(x1,D,z0)]):b.face(q,m)
        quad(b,x0,x1,z0,z1,D+.25,'in_sky');sign(b,'trees',(x0+x1)/2,D+.245,(z0+z1)/2,x1-x0,z1-z0)
        for x in(x0+.03,x0+(x1-x0)*.5,x1-.03):b.box(x-.03,x+.03,D+.10,D+.16,z0,z1,'dx_blk','bt')
        for q in(z0+.03,z1-.03,z0+(z1-z0)*.68):b.box(x0,x1,D+.105,D+.155,q-.025,q+.025,'dx_blk','we')
        k.R.window([k.w(x1,D-.02,z0),k.w(x0,D-.02,z0),k.w(x0,D-.02,z1),k.w(x1,D-.02,z1)][::-1],.6)
    else:quad(b,-H,H,0,z,D,m)
    if not dark:
        for i in range(2 if h>1.2 and not hood else 1):y=.62 if hood else D*(.35+.38*i);b.box(-.62,.62,y-.06,y+.06,z-.09,z-.03,'dx_tube' if lamp else 'dx_white','');b.box(-.66,.66,y-.08,y+.08,z-.03,z,'dx_white','t')
    if lamp:k.R.lamp(k.w(0,.62 if hood else D*.5,z-.14),18 if h<1.8 else 27,(1.3,.7),5600,'area')
    b.box(-h+.05,h-.05,D-.62,D-.02,.10,.82,'dx_steel','bnt');b.box(-h+.03,h-.03,D-.65,D-.02,.82,.85,'dx_steel','n');b.box(-h+.08,h-.08,D-.55,D-.02,0,.10,'dx_dark','bnt')
    if shelf:
        x0,x1=(-h+.1,min(h-.1,(win[0]-.1) if win else h-.1)) if not win or win[0]>-h+.8 else (win[1]+.1,h-.1)
        if x1-x0>.5:b.box(x0,x1,D-.36,D-.02,1.45,1.47,'dx_steel','n');k.put('pots',(x0+x1)/2,D-.19,1.47,0,min(.9,(x1-x0)/1.25))
    k.put('pots',-h*.35,D-.33,.85);k.put('bowls',h*.55,D-.33,.85)
    if hood:
        x0,x1=(-h+.05,-h+.05+hood) if hood>0 else (h-.05+hood,h-.05);y=D-1.45;quad(b,x0,x1,1.98,2.06,y,'dx_steel');quad(b,x0,x1,2.06,z,y,'dx_hood')
        for i in range(1,3):x=x0+(x1-x0)*i/3;b.box(x-.004,x+.004,y-.004,y,2.06,z,'dx_dark','nbt')
        for x,s in((x0,0),(x1,1)):q=[(x,y,1.98),(x,y,z),(x,D-.02,z),(x,D-.02,1.98)];b.fill(q if s else q[::-1],'dx_hood')
        flat(b,x0,x1,y,D-.02,1.98,'dx_dark',0)
def pier(R,b,a0,a1,rad=1,lampx=0,pipes=1,gas=1,notes=(),ex=None,box=0):
    with Bay(R,b,a0,a1) as k:
        h=k.h;quad(b,-h,h,.10,ZW,0,SL);quad(b,-h,h,0,.10,0,'dx_skirt');upper(b,h)
        for s in(-1,1):b.box(s*h-.02,s*h+.02,-.02,.0,0,ZW,'dx_brown','nbt')
        if lampx is not None:k.put('sconce',lampx,-.0,2.24)
        if rad:k.put('radiator',max(-h+.40,min(h-.40,-.05)),-.13,0)
        if pipes:
            x=h-.12;pipe(b,[(x,-.07,.12),(x,-.07,ZW+.02),(x,-.30,ZW+.10)],.019,'dx_white');pipe(b,[(-h+.10,-.06,.72),(-h+.10,-.06,ZW+.02)],.016,'dx_white')
            for z in(.9,1.8,2.6):b.box(x-.03,x+.03,-.09,0,z,z+.02,'dx_white','n')
        if gas:
            x=h-.26;pipe(b,[(x,-.30,ZW+.06),(x,-.07,ZW+.0),(x,-.07,1.92),(x+.08,-.07,1.84),(x+.24,-.07,1.84)],.022,'dx_yel');b.box(x-.024,x+.024,-.094,-.046,2.20,2.28,'dx_red','bt')
        for n,x,z,w in notes:sign(b,n,x,-.008,z,w)
        if ex:
            with b.at(ex[1],-.16,0,ex[2] if len(ex)>2 else 0):
                w,q=.95,.62;b.box(-w/2,w/2,0,.025,2.10,2.10+q,'dx_green','');sign(b,ex[0],0,-.003,2.10+q/2,w)
                b.tube((-.3,.012,2.72),(-.3,.012,2.95),.006,'dx_alu',5);b.tube((.3,.012,2.72),(.3,.012,2.95),.006,'dx_alu',5)
        return k
# NW and N: windows 1 to 9 as in 2022; two bays (next to 北门 and between 2 and 3) were shut in the video.  side of the narrow light: L, R or 0
NW=[(188.5,199.7,'L',191.9,None),(204.3,215.6,0,0,('1','w1')),(220.4,230.8,'R',228.,('2','w2')),(235.2,245.6,0,0,None),(249.9,260.3,'R',257.5,('3','w3')),(264.7,275.1,'L',267.4,('4','w4')),(279.4,289.8,'R',286.6,('5','w5')),(294.0,302.0,0,0,('6','w6')),(306.7,318.1,'R',314.8,('7','w7')),(322.8,334.1,'L',326.,('8','w8')),(338.4,349.8,'R',346.2,('9','w9'))]
def servery(R,b,i,t):
    a0,a1,side,am,wd=t
    with Bay(R,b,a0,a1) as k:
        h=k.h;xm=k.x(am) if side else 0;big=(xm,h) if side=='L' else (-h,xm) if side=='R' else (-h,h);upper(b,h);dark=wd is None
        kitchen(k,2.45,not dark,((-h+.95,h-.2,1.0,1.95) if i==5 else (-h+.3,h-1.4,1.0,2.15) if i==8 and h>1.2 else (-.35,h-.15,1.0,2.15)) if i!=10 else None,hood=0 if dark or i in(0,7) else -.85 if i==5 else h*1.15 if i==9 else -h*.62 if i==8 else h*1.05,dark=dark)
        for x in(-h+.03,h-.03)+((xm,) if side else ()):post(b,x)
        x0,x1=big[0]+.05,big[1]-.05;counter(k,x0+.02,x1-.02,not dark,'' if dark else ['abc','ab','abbc'][i%3],0 if dark else 1+(x1-x0>2.2))
        frontglass(k,x0-.03,x1+.03,1.74 if not dark else 1.36,'' if dark else 'cards')
        if side:                                                    # narrow light: steel door below, glass above
            u0,u1=(-h+.05,xm-.04) if side=='L' else (xm+.04,h-.05);b.box(u0,u1,-.02,.02,.04,1.02,'dx_steel','b');quad(b,u0,u1,1.06,2.02,0,'in_glass');quad(b,u0,u1,2.08,ZW-.05,0,'in_glass')
            for z in(1.04,2.05,ZW-.03):b.box(u0,u1,-.025,.025,z-.025,z+.025,'dx_alu','we')
            if i==5:sign(b,'room',(u0+u1)/2+.05,-.026,.94,.22);sign(b,'clean',(u0+u1)/2+.05,-.026,.76,.22)
        c=(x0+x1)/2;y=-.01
        if wd:
            n,w=wd;sign(b,'n'+n,c,y,2.655,None,.29)
            sign(b,w,c,y,2.36 if n!='8' else 2.47,min((x1-x0)*.90,aspect(w)*.42))
            if n=='2':sign(b,'w2b',c+.1,y,2.02,1.35)
            if n=='5':sign(b,'w5b',c+.1,y,2.04,1.25)
            if n=='8':sign(b,'special',c+.05,-.03,1.99,1.10)
            sign(b,'note2',x0+.18,-.012,1.95,.20)
            if n in('9','6'):b.box(x0+.08,x0+.55,-.02,.30,1.336,1.45,'dx_blue','b');b.box(x0+.10,x0+.53,.0,.28,1.451,1.452,'dx_dark','snewb')
        if not dark:k.put('rack',h-.62 if side!='R' else -h+.75,1.30,0)
def south(R,b,a0,a1,am,left,right,num=None,extra=None,D=3.6,trays='abc',cards='cards2'):
    with Bay(R,b,a0,a1) as k:
        h=k.h;upper(b,h);xm=k.x(am);kitchen(k,D,True,None,wide=.05,hood=-1.5 if a0<100 else 0)
        for x in(-h+.03,xm,h-.03):post(b,x,z0=1.33 if x==xm else 0)
        counter(k,-h+.08,h-.08,True,trays,2);frontglass(k,-h+.06,xm-.03,1.78,'');frontglass(k,xm+.03,h-.06,1.78,'')
        for s,c in((left,(-h+xm)/2),(right,(xm+h)/2)):
            if s:sign(b,s,c,-.012,2.36,None,.42)
            if cards:sign(b,cards,c,.03,1.70,1.75)
        for q,ch in zip((-1,1),num or ''):sign(b,'n'+ch,xm+q*.15,-.012,2.62,None,.30)
        if extra:extra(k,xm)
        k.put('rack',h-.7,D-1.1,0)
def slab(R,b,a0,a1):
    """polished steel casing of a column between two serving windows"""
    with Bay(R,b,a0,a1) as k:upper(b,k.h);quad(b,-k.h,k.h,0,ZW,0,'dx_mir');sign(b,'note3',0,-.006,2.36,.40)
def build():
    R=Room('dingxiang','丁香园',spawn=(0,2.1,0,0),ev=0.);b=B('ring')
    # ------------------------------------------------------------ floor and dome
    N=88;f=B('floor');c=lambda r,i:(r*math.sin(2*math.pi*i/N),YC-r*math.cos(2*math.pi*i/N),0)
    rr=[0,3.5,7,10.5,13.75]
    for r0,r1 in zip(rr,rr[1:]):
        for i in range(0,N,1 if r0>9 else 2):
            s=1 if r0>9 else 2;q=[c(r0,i),c(r1,i),c(r1,i+s),c(r0,i+s)][::-1];f.face(q[:3] if False else ([q[0],q[2],q[3]] if r0==0 and 0 else q) if r0 else [c(0,0),c(r1,i+s),c(r1,i)][::-1],TZ)
    for i in range(N):                                             # darker tiles along the counters: dark red in the south, grey elsewhere
        a=(360*(i+.5)/N)%360;m=TR if 220<a<317 else TD;i2=i+1;f.face([c(13.75,i),c(13.87,i),c(13.87,i2),c(13.75,i2)][::-1],'dx_blk');f.face([c(13.87,i),c(RW+.02,i),c(RW+.02,i2),c(13.87,i2)][::-1],m)
    for x in(0,):quad2=[(x-.006,YC-13.7,.0015),(x+.006,YC-13.7,.0015),(x+.006,YC+13.7,.0015),(x-.006,YC+13.7,.0015)];f.face(quad2,'dx_brass')
    for t in(-10.2,-5.1,0,5.1,10.2):
        L=math.sqrt(13.6**2-t*t);f.face([(-L,YC+t-.005,.0015),(L,YC+t-.005,.0015),(L,YC+t+.005,.0015),(-L,YC+t+.005,.0015)],'dx_brass')
        if t:f.face([(t-.005,YC-L,.0015),(t+.005,YC-L,.0015),(t+.005,YC+L,.0015),(t-.005,YC+L,.0015)],'dx_brass')
    R.add(f)
    d=B('dome');M=20;d.lathe([(r,zd(r)) for r in[RW+.03]+[RW*(M-1-i)/(M-1)*.985 for i in range(M)]],'dx_dome',88,0,YC)
    for i in range(6):                                              # perforated discs of the air ducts
        a=math.radians(180-(106.5-60*i));x,y=3.94*math.cos(a-math.pi/2)*0+3.94*math.sin(math.radians(-(106.5-60*i))),YC-3.94*math.cos(math.radians(106.5-60*i));z=zd(3.94)-.02
        d.lathe([(0,z-.012),(.33,z-.012),(.36,z-.02),(.38,z+.0),(.38,z+.05)],'dx_grille',28,x,y,smooth=False)
        for j in range(-6,7):
            l=math.sqrt(max(0,.32**2-(j*.05)**2));d.box(x-l,x+l,y+j*.05-.004,y+j*.05+.004,z-.018,z-.012,'dx_blk','twe')
    R.add(d)
    # ------------------------------------------------------------ hanging lamps and the sky band
    P_=lambda r,a:(-r*math.sin(math.radians(a)),YC-r*math.cos(math.radians(a)))
    for i in range(10):x,y=P_(2.53,10.6+36*i);R.put('lampi',x,y,3.98,i*36);R.lamp((x,y,3.95),105,.3,5000,'area')
    for i in range(22):x,y=P_(8.98,8.18+360/22*i);R.put('lampo',x,y,3.665,i*40);R.lamp((x,y,3.635),105,.3,5000,'area')
    D=[i for i in range(44) if i not in(3,4)];rng=np.random.default_rng(4);st=360/44
    for i in D:
        am=(i+.5)*st;y=RB*math.cos(math.radians(st/2));x_,y_=P_(y,am);R.put('sky%d'%(i%3),x_,y_,ZB,180-am)
    e=B('band')
    for a,s in((3*st,1),(4.45*st,-1)):                              # closed ends of the light box at the tall window
        p,q,r_=P_(RT,a),P_(RB,a),P_(RW-.02,a);F=[(*p,ZT),(*q,ZB),(*r_,ZB+.12),(*r_,ZT)];e.face(F if s<0 else F[::-1],'dx_box');e.face(F[::-1] if s<0 else F,'dx_box')
    a0,a1=4.45*st,5*st                                               # the short panel beside the tall window
    H_=lambda r,a,z:(*P_(r,a),z)
    for j in range(12):
        m='dx_s%d'%int(10-.72*j);u,v=j/12,(j+1)/12;g=lambda a,t:H_(RB+(RT-RB)*t,a,ZB+(ZT-ZB)*t);e.face([g(a0,u),g(a1,u),g(a1,v),g(a0,v)],m)
    # slim top and the pale strip and conduits between band and wall
    for i in range(88):
        A0,A1=i*st/2,(i+1)*st/2
        if 3*st-.01<A0<4.4*st:continue
        e.face([H_(RB,A0,ZB),H_(RW,A0,ZB+.10),H_(RW,A1,ZB+.10),H_(RB,A1,ZB)],'dx_beam');e.face([H_(RT,A0,ZT),H_(RT,A1,ZT),H_(RW,A1,ZT+.1),H_(RW,A0,ZT+.1)],'dx_beamd')
        if i%2:e.tube(H_(RW-.16,A0,ZB+.035),H_(RW-.16,A1+st/2 if i not in(5,87) else A1,ZB+.035),.014,'dx_white',5)
    R.add(e)
    # ------------------------------------------------------------ the ring of windows, clockwise seen from above
    for i,t in enumerate(NW):servery(R,b,i,t)
    ps=[(t0[1],t1[0]) for t0,t1 in zip(NW,NW[1:])]
    for i,(a0,a1) in enumerate(ps):
        ex={1:('exitl',.05,-14),3:('exitl',.05,-14),5:('exitl',.05,-14)}.get(i);pier(R,b,a0,a1,1,None if ex else -.06,1,1,[('note2',-.18,1.52,.20)] if i%2 else [('note1',-.12,1.55,.27)] if i%3 else [('note3',.0,1.95,.36),('note1',-.1,1.5,.27)],ex)
        with Bay(R,b,a0,a1) as k:
            if i in(1,5,6,8,9):k.put('cab',.05,-.62,0)
            if i in(4,7):k.put('actall',0,-.42,0)
    # 南门 and its two piers
    pier(R,b,349.8,357.4,0,.55,1,0,[('note1',.60,1.5,.25)])
    with Bay(R,b,349.8,357.4) as k:k.put('acbig',-.12,-.42,0)
    gate(R,b,'nan',-2.6,2.6)
    pier(R,b,2.6,9.85,1,-.1,1,0,[('note3',-.52,2.05,.32)])
    with Bay(R,b,2.6,9.85) as k:k.put('actall',.42,-.42,0)
    servery(R,b,11,(9.85,21.5,'L',11.5,('','w10'))) if 0 else None
    with Bay(R,b,9.85,21.5) as k:
        h=k.h;xm=k.x(12.0);upper(b,h);kitchen(k,2.45,True,(-.6,h-.25,1.0,2.15),hood=0)
        for x in(-h+.03,xm,h-.03):post(b,x)
        counter(k,xm+.07,h-.07,True,'abb',2);frontglass(k,xm+.03,h-.03);sign(b,'w10',(xm+h)/2,-.01,2.38,1.95);quad(b,-h+.05,xm-.03,1.06,ZW-.05,0,'in_glass');b.box(-h+.05,xm-.03,-.02,.02,.04,1.02,'dx_steel','b');b.box(-h+.05,xm-.03,-.025,.025,1.02,1.06,'dx_alu','we')
    pier(R,b,21.5,25.5,1,.0,1,1,[('note1',0,1.5,.25)])
    tall(R,b)
    pier(R,b,36.5,43.4,1,.0,1,1)
    with Bay(R,b,36.5,43.4) as k:k.put('actall',-.52,-.42,0);b.box(.12,.50,-.16,0,1.35,1.95,'dx_lampg','n');quad(b,.16,.46,1.40,1.90,-.163,'dx_grey')
    # the long glass front of the south kitchen
    south(R,b,43.4,53.45,48.3,'jiang','huo','11',trays='bba',cards=None);slab(R,b,53.45,55.2)
    south(R,b,55.2,71.4,62.6,'su','da','12');slab(R,b,71.4,73.2)
    def soup(k,xm):
        for i in range(3):k.put('bowls',-k.h+.6+i*.42,.17,1.336,40*i,.62)
        k.put('potor',-k.h+.75,.02,.874);k.put('potor',xm+.75,.02,.874)
        for i,x in enumerate((-k.h+1.22,-k.h+1.52,xm+1.25,xm+1.55)):k.put('plates',x,.04-.05*(i%2),.874,30*i)
    south(R,b,73.2,90.5,81.8,None,None,extra=soup,trays='');slab(R,b,90.5,92.3)
    south(R,b,92.3,107.4,100.2,None,None,extra=lambda k,xm:sign(k.b,'zhushi',(xm-k.h)/2,-.012,2.0,.42),trays='bc',cards='cards');slab(R,b,107.4,109.25)
    def combo(k,xm):
        for q,x0,x1 in(('combo1',-k.h+.06,xm-.04),('combo2',xm+.04,k.h-.06)):sign(k.b,q,(x0+x1)/2,-.03,1.97,x1-x0,.60)
        sign(k.b,'menu',xm-.02,-.062,1.92,.36);sign(k.b,'six',xm+.95,-.036,1.71,.50);sign(k.b,'two',xm-.42,-.036,1.68,.27);sign(k.b,'zhu',(xm-k.h)/2,-.012,2.53,None,.44)
        k.put('plates',xm+.30,-.02,.874);k.put('plates',xm+.62,.08,.874,50,.9)
    south(R,b,109.25,123.1,116.1,None,None,extra=combo,trays='abc',cards=None);slab(R,b,123.1,124.65)
    south(R,b,124.65,138.4,131.7,'leng','hun','13',trays='bca',cards='cards');slab(R,b,138.4,140.05)
    returns(R,b)
    pier(R,b,151.7,156.9,1,None,1,0,[('note2',.2,1.45,.2)],('exitr',0,14))
    with Bay(R,b,151.7,156.9) as k:chest(b,-.05,-.80,'dx_red')
    # 16 小卖部 beside 北门
    with Bay(R,b,156.9,168.0) as k:
        h=k.h;xm=k.x(160.1);upper(b,h);kitchen(k,2.45,True,(-.2,h-.2,1.0,2.15),hood=0)
        for x in(-h+.03,xm,h-.03):post(b,x)
        frontglass(k,-h+.05,xm-.03,1.10,'');frontglass(k,xm+.03,h-.05,1.10,'')
        b.box(-h+.05,h-.05,-.30,.30,.08,1.0,IX,'bnt');b.box(-h+.04,h-.04,-.34,.34,1.0,1.03,'dx_steel','');b.box(-h+.1,h-.1,-.24,.2,0,.08,'dx_dark','bnt')
        sign(b,'n16',(xm+h)/2-.1,-.012,2.65,.46);sign(b,'mai',(xm+h)/2,-.012,2.36,1.5);sign(b,'yin',(xm+h)/2+.1,-.012,1.98,.72)
        rng=np.random.default_rng(5)
        for z in(.45,.85,1.25,1.65):
            b.box(-h+.2,-.35,2.10,2.42,z,z+.02,'dx_white','n');x=-h+.24
            while x<-.45:w=rng.uniform(.07,.13);q=rng.uniform(.14,.28);b.box(x,x+w,2.14,2.3,z+.02,z+.02+q,['dx_red','dx_blue','dx_yel','dx_green','dx_acw','dx_org'][rng.integers(6)],'bn');x+=w+.015
        k.put('rack',h-.6,1.4,0)
    pier(R,b,168.0,175.4,0,.25,1,0,[('note1',.68,1.45,.25)])
    with Bay(R,b,168.0,175.4) as k:k.put('acbig',-.28,-.42,0)
    gate(R,b,'bei',175.4,180.9)
    pier(R,b,180.9,188.5,1,.28,1,0,[],None)
    with Bay(R,b,180.9,188.5) as k:
        k.put('actall',-.12,-.42,0)
        with b.at(-.68,-.10,0,0):b.box(-.27,.27,0,.02,2.10,2.72,'dx_green','');sign(b,'exitl',0,-.003,2.41,.53)
    R.add(b);lobby(R)
    # ------------------------------------------------------------ tables: 12 straight rows, cut off by the circle
    for j in range(12):
        Y=8.64-1.70*j;L=math.sqrt(12.55**2-(abs(Y)+.45)**2)
        for i in range(9):
            X=1.13+1.56*i
            if X+.6<L:
                for s in(-1,1):R.put('table',s*X,YC+Y,0,0)
    # ------------------------------------------------------------ views and way out
    R.exit(-1.45,1.45,0,.75)
    R.view('望南门',(.0,YC+12.05,1.6),(.05,YC-6,1.35),52);R.view('穹顶天幕',(.15,YC-9.0,1.6),(-6.0,YC+4.5,4.55),56);R.view('入门',(0,YC-13.0,1.6),(1.6,YC,2.05),60)
    R.view('风味窗口',(10.2,YC-7.6,1.6),(13.8,YC-1.0,1.55),62);R.view('大菜窗口',(-12.95,YC-.9,1.6),(-12.1,YC-6.9,1.72),60);R.view('北门',(-.5,YC+9.75,1.6),(-.95,YC+14.5,1.72),72);R.view('南门厅',(.6,1.6,1.6),(-.15,8,1.45),62)
    return R
def chest(b,x,y,m):
    b.box(x-.60,x+.60,y-.32,y+.32,.04,.82,m,'b');b.box(x-.62,x+.62,y-.34,y+.34,.82,.87,'dx_acw','');flat(b,x-.55,x+.55,y-.27,y+.27,.8715,'dx_frost');b.box(x-.56,x+.56,y-.28,y+.28,0,.04,'dx_dark','bt')
    p=[(x+.35*0-.28+.14*math.cos(math.pi*i/8),y-.323,.46+.14*math.sin(math.pi*i/8)) for i in range(16)];b.fill(p,'dx_acw');b.box(x+.08,x+.42,y-.324,y-.32,.34,.56,'dx_org','n')
def gate(R,b,s,a0,a1):
    """an entrance in the ring: transom with the name, glass leaves in steel frames; behind it a lit lobby"""
    with Bay(R,b,a0,a1) as k:
        h=k.h;upper(b,h);H=2.14
        for q in(-1,1):b.box(q*h-.05*(q>0)-.0,q*h+.05*(q<0),-.03,.06,0,ZW,'dx_alu','bt')
        for z in(H,ZW-.05):b.box(-h+.05,h-.05,-.03,.06,z,z+.05,'dx_alu','we')
        quad(b,-h+.05,h-.05,H+.05,ZW-.05,.02,'dx_back' if s=='bei' else 'dx_frost');sign(b,s,0,.012,H+.36,1.08)
        b.box(-.16,.16,-.10,-.04,ZW-.03,ZW+.09,'dx_exit','')
        if s=='bei':
            D=2.6;W=1.5
            for x0,x1 in((-W,-h),(h,W)):quad(b,x0,x1,0,2.8,.35,'dx_cream') if 0 else None
            for q in(-1,1):
                f=[(q*h,.06,0),(q*W,.06,0),(q*W,.06,2.8),(q*h,.06,2.8)]
                f=[(q*W,.06,0),(q*W,D,0),(q*W,D,2.8),(q*W,.06,2.8)];b.face(f if q<0 else f[::-1],'dx_cream');f=[(q*(W-.008),.06,0),(q*(W-.008),D,0),(q*(W-.008),D,.12),(q*(W-.008),.06,.12)];b.face(f if q<0 else f[::-1],'dx_skirt')
                f=[(q*h,.06,0),(q*W,.06,0),(q*W,.06,2.8),(q*h,.06,2.8)];b.face(f[::-1] if q>0 else f,'dx_cream')
            flat(b,-W,W,0,D,.0,TD);flat(b,-W,W,0,D,2.8,'dx_white',0);quad(b,-W,W,0,2.8,D,'dx_cream');quad(b,-h+.05,h-.05,H,2.8,.06,'dx_cream') if 0 else None
            with b.at(W-.015,1.35,0,-90):sign(b,'board',0,0,1.62,1.5);b.box(-.78,.78,.002,.014,1.08,2.16,'dx_blk','n')
            for q in(-1,1):                                         # outer pair of wooden doors with lit panes
                x0,x1=(-.80,-.01) if q<0 else (.01,.80);b.box(x0,x1,D-.06,D,.02,2.12,'dx_wood','n');quad(b,x0+.16,x1-.16,1.05,1.92,D-.064,'dx_back');b.box(q*.06-.015,q*.06+.015,D-.11,D-.06,.95,1.2,'dx_alu','n')
            R.lamp(k.w(0,1.3,2.72),55,(1.4,.8),4200,'area')
            for q in(-1,1):leaf(b,q*(h-.07),.09,h-.08,q,78,.03)
        else:
            for q in(-1,1):leaf(b,q*(h-.07),.42,h-.08,q,84,.03)
def leaf(b,x,y,w,q,ang,t):
    """glass leaf hinged at x, swung outwards (+y)"""
    with b.at(x,y,0,ang*(-1 if q<0 else 1) if q>0 else 180-ang):
        s=-1 if q>0 else -1
        if q>0:
            b.at(0,0,0,180)
        x0,x1=0,w;H=2.08
        for u in(x0+.02,x1-.02):b.tube((u,0,.04),(u,0,H),.019,'dx_mir',10)
        for z in(.06,H-.02):b.tube((x0+.02,0,z),(x1-.02,0,z),.019,'dx_mir',10)
        for u in(x0+.02,x1-.02):b.ball(.019,u,0,.06,'dx_mir',8);b.ball(.019,u,0,H-.02,'dx_mir',8)
        quad(b,x0+.04,x1-.04,.08,H-.04,0,'in_glass')
        for m_,z0,z1 in(('dx_green',1.18,1.24),('dx_yel',1.12,1.18)):
            for v in(-.003,.003):f_=[(x0+.04,v,z0),(x1-.04,v,z0),(x1-.04,v,z1),(x0+.04,v,z1)];b.face(f_ if v<0 else f_[::-1],m_)
        for v in(-1,1):
            b.tube((x1-.10,v*.055,.30),(x1-.10,v*.055,1.86),.014,'dx_mir',8)
            for z in(.42,1.74):b.tube((x1-.10,0,z),(x1-.10,v*.055,z),.009,'dx_mir',6)
        if q>0:b.pop()
def tall(R,b):
    """the one window up to the dome: white glazing bars, white cupboards below"""
    a0,a1=25.5,36.5;zs,zt=1.45,3.62
    with Bay(R,b,a0,a1) as k:
        h=k.h;quad(b,-h,h,zt,zd(RW)+.02,0,'dx_beamd');b.box(-h,h,-.34,0,.10,1.42,'dx_white','bnt');b.box(-h,h,-.37,.30,1.42,1.45,'dx_white','n');b.box(-h,h,-.30,0,0,.10,'dx_skirt','bnt')
        for i in range(1,6):x=-h+2*h*i/6;b.box(x-.004,x+.004,-.343,-.34,.14,1.38,'dx_grey','nbt')
        for i in range(6):x=-h+2*h*(i+.5)/6+(.17 if i%2==0 else -.17);b.box(x-.008,x+.008,-.36,-.34,.85,1.0,'dx_alu','n')
        for x in(-h,h):b.face([(x,0,zs),(x,.30,zs),(x,.30,zt),(x,0,zt)] if x<0 else [(x,.30,zs),(x,0,zs),(x,0,zt),(x,.30,zt)],'dx_white')
        flat(b,-h,h,0,.30,zt,'dx_white',0);quad(b,-h-.6,h+.6,.6,7.5,1.9,'in_sky');sign(b,'trees',0,1.8,2.6,2*h+1.1,3.9)
        for x in(-h-.6,h+.6):b.face([(x,.3,.6),(x,1.9,.6),(x,1.9,7.5),(x,.3,7.5)] if x<0 else [(x,1.9,.6),(x,.3,.6),(x,.3,7.5),(x,1.9,7.5)],'in_sky')
        for i in range(7):x=-h+.05+(2*h-.10)*i/6;q=.05 if i%2==0 else .022;b.box(x-q,x+q,.18,.27,zs,zt,'dx_white','bt')
        for z,q in((zs+.03,.03),(2.50,.06),(zt-.03,.03)):b.box(-h+.08,h-.08,.185,.265,z-q,z+q,'dx_white','we')
        quad(b,-h,h,zs,zt,.225,'in_glass');R.window([k.w(-h,.14,zs),k.w(h,.14,zs),k.w(h,.14,zt),k.w(-h,.14,zt)],1.6)
        k.put('bowls',-h+.45,-.12,1.45,20,.9);b.box(.3,.75,-.28,.05,1.45,1.72,'dx_org','b');b.box(-.35,.05,-.25,.05,1.45,1.62,'dx_wood','b')
def returns(R,b):
    """where trays are handed back: white board, sill, four sloping bin mouths; beside it a frosted glass door"""
    with Bay(R,b,140.05,147.6) as k:
        h=k.h;upper(b,h)
        for x in(-h+.05,h-.05):b.box(x-.05,x+.05,-.05,.05,0,ZW,'dx_steel','nbt')
        b.box(-h+.1,h-.1,-.02,.02,1.80,ZW,'dx_acw','n');sign(b,'tray',0,-.024,2.33,2*h-.24);b.box(-h+.1,h-.1,-.05,.05,1.50,1.57,'dx_steel','')
        b.box(-h+.05,h-.05,-.10,.62,1.10,1.13,'dx_steel','')
        for z0,z1,D in((0,ZW,2.2),):
            b.face([(-h,0,0),(-h,D,0),(-h,D,z1),(-h,0,z1)],TW);b.face([(h,D,0),(h,0,0),(h,0,z1),(h,D,z1)],TW);quad(b,-h,h,0,z1,D,TW);flat(b,-h,h,0,D,0,TR);flat(b,-h,h,0,D,ZW,LA,0);b.box(-.5,.5,1.0,1.12,ZW-.08,ZW-.02,'dx_tube','t');R.lamp(k.w(0,1.1,ZW-.12),5,(1.,.3),5000,'area')
        b.box(-h+.02,h-.02,-.52,-.02,.06,.86,IX,'bnt');b.face([(-h+.02,-.52,.86),(h-.02,-.52,.86),(h-.02,-.10,1.12),(-h+.02,-.10,1.12)],'dx_steel')
        for x in(-h+.02,h-.02):q=[(x,-.52,.86),(x,-.10,1.12),(x,-.10,.86)];b.fill(q if x>0 else q[::-1],'dx_steel')
        for i in range(4):
            x=-h+.02+(2*h-.04)*(i+.5)/4;f=lambda u,t:(x+u,-.52+.42*t-.003,.86+.26*t+.004);b.face([f(-.12,.2),f(.12,.2),f(.12,.8),f(-.12,.8)],'dx_blk');b.box(x-.23,x-.226,-.523,-.52,.08,.84,'dx_dark','nbt');quad(b,x-.16,x+.16,.42,.76,-.5235,'dx_acw');quad(b,x-.16,x+.16,.66,.76,-.5245,'dx_green')
    with Bay(R,b,147.6,151.7) as k:
        h=k.h;upper(b,h);quad(b,-h,h,1.0,ZW,.03,'dx_frost');quad(b,-h,h,0,1.0,.03,IX)
        for x in(-h+.03,0,h-.03):b.box(x-.03,x+.03,-.02,.03,0,ZW,'dx_alu','nbt')
        for z in(.04,1.0,2.12,ZW-.03):b.box(-h,h,-.016,.03,z-.035,z+.035,'dx_alu','nwe')
def lobby(R):
    """porch behind the outer door: cream walls, brown floor, inner passage to the glass doors of the hall"""
    b=B('lobby');W,Y1,H,PW,Y2=4.25,3.7,3.15,1.75,5.55;yw=YC-RW*math.cos(math.radians(2.6));hw=RW*math.sin(math.radians(2.6));CR='dx_cream';w0=1.0
    flat(b,-W,W,0,Y1,0,TB);flat(b,-PW,PW,Y1,Y2,0,TB);flat(b,-hw,hw,Y2,YC-13.85,0,TD);flat(b,-W,W,0,Y1,H,'dx_white',0);flat(b,-PW,PW,Y1,Y2,2.85,'dx_white',0)
    # outer wall with the door and the two large square windows
    op=[rect(-w0,w0,0,2.35)]+[rect(q*3.25-.80,q*3.25+.80,1.0,2.9) for q in(-1,1)]
    b.fill([(W,0,0),(-W,0,0),(-W,0,H),(W,0,H)],CR,[[(x,0,z) for x,z in o] for o in op])
    for o in op:
        for i in range(4):
            p,q=o[i],o[(i+1)%4]
            if p[1]==0==q[1]:continue
            b.face([(q[0],0,q[1]),(p[0],0,p[1]),(p[0],-.28,p[1]),(q[0],-.28,q[1])],CR)
        x0,x1,z0,z1=o[0][0],o[1][0],o[0][1],o[2][1]
        if z0:
            b.face([(x1,-.28,z0),(x0,-.28,z0),(x0,-.28,z1),(x1,-.28,z1)],'in_sky');b.face([(x1,-.27,z0),(x0,-.27,z0),(x0,-.27,z1),(x1,-.27,z1)],'ins_dingxiang_trees',[(0,0),(1,0),(1,1),(0,1)]);R.window([(x1,-.12,z0),(x0,-.12,z0),(x0,-.12,z1),(x1,-.12,z1)],1.)
            for x in(x0+.03,(x0+x1)/2,x1-.03):b.box(x-.03,x+.03,-.24,-.18,z0,z1,'dx_blk','bt')
            for z in(z0+.03,z1-.03):b.box(x0,x1,-.24,-.18,z-.03,z+.03,'dx_blk','we')
        else:
            b.face([(x1,-.45,0),(x0,-.45,0),(x0,-.45,z1),(x1,-.45,z1)],'in_sky');flat(b,x0,x1,-.45,0,0,'dx_lobfl');R.window([(x1,-.16,.1),(x0,-.16,.1),(x0,-.16,z1),(x1,-.16,z1)],1.)
            for x in(x0+.03,-.035,.035,x1-.03):b.box(x-.03,x+.03,-.24,-.18,0,z1,'dx_acw','bt')
            for z in(.06,1.0,2.02,z1-.04):b.box(x0,x1,-.235,-.185,z-.04,z+.04,'dx_acw','we')
            for s in(-1,1):b.box(s*.12-.015,s*.12+.015,-.18,-.13,.95,1.3,'dx_alu','')
    for q in(-1,1):
        f=[(q*W,0,0),(q*W,Y1,0),(q*W,Y1,H),(q*W,0,H)];b.face(f if q<0 else f[::-1],CR);f=[(q*PW,Y1,0),(q*PW,Y2,0),(q*PW,Y2,2.85),(q*PW,Y1,2.85)];b.face(f if q<0 else f[::-1],CR)
        x0,x1=(-W,-PW) if q<0 else (PW,W);quad(b,x0,x1,0,H,Y1,CR)
        b.box(x0,x1,Y1-.02,Y1,0,.13,'dx_skirt','nbwe');u=q*W;b.box(min(u,u-q*.02),max(u,u-q*.02),0,Y1,0,.13,'dx_skirt','bns');u=q*PW;b.box(min(u,u-q*.02),max(u,u-q*.02),Y1-.02,Y2,0,.13,'dx_skirt','bn')
    quad(b,-PW,PW,2.85,H,Y1,CR);b.fill([(-PW,Y2,0),(PW,Y2,0),(PW,Y2,2.85),(-PW,Y2,2.85)],CR,[[(-hw,Y2,0),(hw,Y2,0),(hw,Y2,2.14),(-hw,Y2,2.14)]])
    for q in(-1,1):f=[(q*hw,Y2,0),(q*hw,yw,0),(q*hw,yw,2.14),(q*hw,Y2,2.14)];b.face(f if q<0 else f[::-1],CR);x0,x1=sorted((q*hw,q*PW));b.box(x0,x1,Y2-.02,Y2,0,.13,'dx_skirt','nbwe')
    flat(b,-hw,hw,Y2,yw,2.14,CR,0)
    # posters on the right-hand wall, a board on a stand on the left
    sign(b,'green',2.45,Y1-.008,1.92,.46);sign(b,'sheet',2.90,Y1-.008,1.90,.36);sign(b,'violet',3.52,Y1-.008,1.86,.56);sign(b,'duty',2.42,Y1-.008,1.40,.52);sign(b,'poster2',3.04,Y1-.008,1.34,.54)
    with b.at(-1.22,4.72,0,52):
        b.box(-.62,.62,-.03,.03,.86,2.0,'dx_acw','');quad(b,-.57,.57,.92,1.94,-.032,'dx_frost');sign(b,'stand',0,-.036,1.43,1.08,.96)
        for x in(-.5,.5):
            for y in(-.03,.03):q=[(x-.26,y,.05),(x+.26,y,.05),(x+.20,y,.16),(x+.07,y,.45),(x+.06,y,.86),(x-.06,y,.86),(x-.07,y,.45),(x-.20,y,.16)];b.fill(q if y<0 else q[::-1],'dx_acw')
            L=[(x-.26,.05),(x-.20,.16),(x-.07,.45),(x-.06,.86)];L+=[(2*x-u,w) for u,w in L[::-1]]
            for (u,w),(u1,w1) in zip(L,L[1:]):
                if w!=w1:b.face([(u,-.03,w),(u,.03,w),(u1,.03,w1),(u1,-.03,w1)],'dx_acw')
            b.box(x-.30,x+.30,-.05,.05,0,.05,'dx_acw','b')
    b.box(1.18,1.58,4.95,5.4,0,.80,'dx_red','b');b.box(1.16,1.60,4.93,5.42,.80,.84,'dx_blk','')
    for x,y,z in((-2.4,1.9,H),(2.4,1.9,H),(0,4.6,2.85)):b.box(x-.6,x+.6,y-.10,y+.10,z-.06,z-.0,'dx_tube','t');R.lamp((x,y,z-.10),20,(1.2,.25),4500,'area')
    R.add(b)
