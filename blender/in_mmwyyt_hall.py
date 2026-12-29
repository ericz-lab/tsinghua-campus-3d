"""蒙民伟音乐厅 观众厅 (Mong Man Wai Concert Hall, auditorium). Facts, photos and what is inferred: research/in_mmwyyt_hall.md
Frame: x = north, y = west (u = 39.0-y, v = 9.4+x in the building frame of b_mengmw_yinyue.py), z = 0 on the foyer and rear stalls floor.
One walks in from the east doors of the foyer, turns to the stalls door for odd numbers and comes out behind row 16; the stage is at the far end.
Heights and widths were solved from photo 01 (lens 626 px, camera 6.39 m before row 1, 2.32 m above its floor)."""
from inkit import *
I='in_mmwyyt_hall_';WD,RB,FL,SG,DR,OR,FT,MB,W2=[I+n for n in('wood','rib','floor','stage','door','orn','fret','marble','wood2')];CL=I+'cloud'
kit.SIZE.update({WD:2.4,RB:1.2,FL:1.1,SG:1.3,DR:1,OR:1.1,FT:1.32,MB:1.8,W2:2.4,CL:1.1})
PLAIN.update(mm_cream=((.62,.54,.42),.55,0),mm_strip=((.90,.88,.78),.5,0),mm_white=((.88,.87,.84),.75,0),mm_plaster=((.74,.71,.65),.85,0),mm_red=((.13,.004,.009),.42,0),mm_front=((.21,.013,.013),.36,0),mm_crown=((.11,.038,.016),.4,0),mm_joint=((.045,.020,.010),.8,0),mm_dark=((.060,.026,.013),.6,0),
  mm_velvet=((.56,.020,.085),.85,0),mm_velvet2=((.30,.010,.045),.9,0),mm_walnut=((.026,.010,.007),.45,0),mm_arm=((.17,.066,.027),.35,0),mm_ped=((.018,.018,.020),.4,.3),mm_black=((.010,.010,.011),.95,0),mm_shell=((.215,.058,.040),.45,0),mm_shelledge=((.62,.27,.15),.6,0),
  mm_valance=((.16,.006,.012),.9,0),mm_grille=((.030,.036,.038),.6,.4),mm_post=((.13,.19,.25),.4,.3),mm_piano=((.006,.006,.007),.10,0),mm_key=((.75,.73,.67),.3,0),mm_nose=((.42,.33,.20),.4,0),mm_carve=((.40,.20,.075),.45,0),mm_brass=((.62,.40,.14),.28,.9),mm_dglass=((.030,.034,.040),.05,0),mm_disc=((.55,.62,.80),.3,0),mm_disc2=((.45,.36,.25),.4,.4),
  mm_body=((.05,.05,.055),.5,.2),mm_cam=((.30,.30,.30),.35,0),mm_cam2=((.8,.8,.78),.4,0),mm_leaf=((.045,.13,.022),.6,0),mm_pot=((.17,.018,.012),.18,0),mm_paper=((.8,.8,.78),.6,0),mm_handle=((.52,.47,.37),.35,0),mm_desk=((.20,.085,.035),.4,0),mm_steel=((.42,.43,.44),.35,.8))
EMIT.update(mm_lamp=((1.,.94,.84),18.),mm_streak=((1.,.92,.80),1.1),mm_amber=((1.,.27,.085),1.5),mm_amber2=((1.,.27,.07),1.3),mm_scr=((.75,.88,1.),2.2),mm_refl=((1.,.90,.74),5.),mm_step=((1.,.10,.015),1.2),mm_exit=((.0,.80,.24),1.4),mm_led=((1.,.16,.02),1.7),mm_spot=((1.,.95,.86),5.),mm_edge=((1.,.20,.04),1.2))
Z1=-4.125;ZS=-3.225;YE=24.4                       # floor of row 1, stage, front edge of the stage
N=[18,19,20,19,19,19,20,21,20,21,22,21,22,21,22,23];PS=.572
Y=lambda r:6.86+16-r;HW=lambda n:n/2*PS+.12
RK=[-4.125]                                       # floors of rows 1-16: curved rake, measured row by row in photo 01
for q in(0,.14,.17,.20,.22,.25,.27,.28,.29,.30,.31,.32,.33,.34,.345):RK.append(round(RK[-1]+q,3))
FR=lambda r:RK[r-1]
def aisle(r):
    """the two treads beside row r: rear edge, floor, drop at the front edge"""
    a=Y(r)-.32;z=FR(r);d=(z-FR(r-1))/2
    return [(a,z+.14,0),(a+.5,z+.14,.14)] if r==2 else [(a,z,0),(a+.5,z,0)] if r==3 else [(a,z,d),(a+.5,z-d,d)]
C_,K_,E_=(6.4,20.9),(6.65,20.17),(8.55,5.0)       # foot of the ribbed wall: front corner, bend, rear end at the door box
U=lambda y:9.7+.04*(16.3-y)                       # wall with the pilasters
W=lambda y:E_[0]+(K_[0]-E_[0])*(y-E_[1])/(K_[1]-E_[1]) if y<=K_[1] else K_[0]+(C_[0]-K_[0])*(y-K_[1])/(C_[1]-K_[1])
SP0=(U(17.15),17.15);STR=[(15.65,14.80),(13.45,12.50),(11.20,10.30),(9.00,8.05),(6.85,6.35)]
D_,G_,H_=(8.3,22.1),(6.15,24.55),(5.95,25.1)
ZT=11.05;YR=4.55                                  # side soffit; rear wall above the balcony
YB=lambda k:9.3-.96*(k-1);DB=.68;ZB=lambda k:4.15+DB*(k-1);NB=[22,21,22,21,22]
def Q(b,pts,m,to,uv=None):
    """a face that looks towards the point 'to'"""
    p=[V(q) for q in pts];n=V((0,0,0))
    for i in range(len(p)):n+=p[i].cross(p[(i+1)%len(p)])
    if n.dot(V(to)-sum(p,V())/len(p))<0:pts=list(pts)[::-1];uv=uv and list(uv)[::-1]
    b.face(pts,m,uv)
def path(b,L,z0,z1,m,to,s=1):
    for p,q in zip(L,L[1:]):Q(b,[(s*p[0],p[1],z0),(s*q[0],q[1],z0),(s*q[0],q[1],z1),(s*p[0],p[1],z1)],m,(s*to[0],to[1],(z0+z1)/2))
def sweep(b,L,prof,m,s=1):
    """moulding along a path given for the +x side from the stage to the rear; mirrored for s=-1"""
    n=len(b.f);b.sweep(L if s>0 else [(-x,y) for x,y in L][::-1],prof,m)
    for i in range(n,len(b.f)):
        if len(b.f[i])==3:b.f[i]=b.f[i][::-1];b.uv[i]=list(b.uv[i])[::-1]      # end caps of kit.sweep look inwards
def part(b,n,R,name,test):
    """moves the faces from number n on whose middle passes the test to an object of their own: long rings would waste the light map"""
    c=B(name);keep=[]
    for i in range(n,len(b.f)):
        p=[b.v[j] for j in b.f[i]];g=sum((V(q) for q in p),V())/len(p)
        if test(g):
            k=len(c.v);c.v+=p;c.f.append(tuple(range(k,k+len(p))));c.uv.append(b.uv[i]);c.sm.append(b.sm[i]);m=b.mats[b.m[i]]
            if m not in c.mats:c.mats.append(m)
            c.m.append(c.mats.index(m))
        else:keep.append(i)
    for a in('f','uv','sm','m'):l=getattr(b,a);setattr(b,a,l[:n]+[l[i] for i in keep])
    R.add(c)
def quad(b,p,q,z0,z1,m,to,d=.004):
    """upright rectangle from p to q, d in front of the wall"""
    p,q=V((*p,0)),V((*q,0));n=(q-p).cross(V((0,0,1))).normalized();n=n if n.dot(V((*to,0))-p)>0 else -n;p,q=p+n*d,q+n*d;Q(b,[(p.x,p.y,z0),(q.x,q.y,z0),(q.x,q.y,z1),(p.x,p.y,z1)],m,(*to,(z0+z1)/2))
def joints(b,p,q,z0,z1,n,Z,to,s=1,w=.009):
    """dark joints of a panelled wall: n columns, horizontal ones at the heights Z"""
    p,q=V((s*p[0],p[1])),V((s*q[0],q[1]));t=(q-p).normalized();to=(s*to[0],to[1])
    for i in range(1,n):c=p+(q-p)*i/n;quad(b,c-t*w/2,c+t*w/2,z0,z1,'mm_joint',to)
    for z in Z:
        if z0<z<z1:quad(b,p,q,z-w/2,z+w/2,'mm_joint',to,.005)
def ribs(b,p,q,z0,z1,to,s=1,f=None,pitch=.133,r=.053):
    """upright half-round ribs; f(y) gives another foot height"""
    p,q=V((s*p[0],p[1])),V((s*q[0],q[1]));t=(q-p).normalized();n=V((t.y,-t.x));n=n if n.dot(V((s*to[0],to[1]))-p)>0 else -n;L=(q-p).length;k=max(1,round(L/pitch))
    for i in range(k):
        c=p+t*L*(i+.5)/k;a=f(c.y) if f else z0;A=[(c+t*r*math.cos(math.pi*j/4)+n*(r*1.1*math.sin(math.pi*j/4)+.003)) for j in range(5)]
        zz=[(a,z1-.25,RB),(z1-.25,z1-.22,'mm_dark'),(z1-.22,z1,RB)] if z1-a>1.5 else [(a,z1,RB)]
        for u0,u1,m in zz:
            for g,h in zip(A,A[1:]):e=(g+h)/2+n;Q(b,[(g.x,g.y,u0),(h.x,h.y,u0),(h.x,h.y,u1),(g.x,g.y,u1)],m,(e.x,e.y,(u0+u1)/2))
def disc(b,x,y,z,r,m,n=10,up=-1):
    p=[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)];Q(b,p,m,(x,y,z+up))
def down(b,x,y,z,r=.07):
    disc(b,x,y,z-.006,r,'mm_lamp');n=10
    for i in range(n):
        a,c=2*math.pi*i/n,2*math.pi*(i+1)/n;Q(b,[(x+q*math.cos(t),y+q*math.sin(t),z-.004) for q,t in((r,a),(r,c),(r*1.4,c),(r*1.4,a))],'mm_white',(x,y,z-1))
# ---- local parts: they stand in the plane y=0 and look towards -y
def sign(b,name,x,z,w,h,y=-.012,glow=None):
    if glow:b.face([(x-w/2,y+.006,z-h/2),(x+w/2,y+.006,z-h/2),(x+w/2,y+.006,z+h/2),(x-w/2,y+.006,z+h/2)],glow)
    b.face([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],'ins_mmwyyt_hall_'+name,[(0,0),(1,0),(1,1),(0,1)])
def exitsign(b,x,z,y=0):b.box(x-.225,x+.225,y-.035,y,z-.1,z+.1,'mm_body','n');sign(b,'exit',x,z,.42,.17,y-.043,'mm_exit')
def stud(b,x,z,r=.085,d=.05,y=0):
    p=[(x+r*math.cos(math.pi*i/3),z+r*math.sin(math.pi*i/3)) for i in range(6)];t=[(x+(u-x)*.7,z+(v-z)*.7) for u,v in p]
    for i in range(6):j=(i+1)%6;b.face([(p[i][0],y,p[i][1]),(p[j][0],y,p[j][1]),(t[j][0],y-d,t[j][1]),(t[i][0],y-d,t[i][1])],'mm_dark')
    b.face([(u,y-d,v) for u,v in t],WD)
def leaf(b,x0,x1,h,y,flip,handle=True,m=WD):
    """one door leaf: plain wood, carved panel, white leaf-shaped handle at the closing edge"""
    b.face([(x0,y,0),(x1,y,0),(x1,y,h),(x0,y,h)],m);w=x1-x0;a,c=(x0+.24*w,x1-.02) if not flip else (x0+.02,x1-.24*w);z0,z1=.27*h,.84*h
    b.box(a,c,y-.03,y,z0,z1,m,'ns');u=[(0,0),(1,0),(1,1),(0,1)] if not flip else [(1,0),(0,0),(0,1),(1,1)];b.face([(a,y-.03,z0),(c,y-.03,z0),(c,y-.03,z1),(a,y-.03,z1)],DR,u)
    if handle:
        e=c-.115 if not flip else a+.115;p=[(0,-.15),(.05,-.09),(.085,0),(.08,.08),(.045,.12),(0,.10),(-.045,.12),(-.08,.08),(-.085,0),(-.05,-.09)];b.fill([(e+u_,y-.055,.41*h+v) for u_,v in p],'mm_handle')
        for i in range(10):q,r=p[i],p[(i+1)%10];b.face([(e+q[0],y-.03,.41*h+q[1]),(e+r[0],y-.03,.41*h+r[1]),(e+r[0],y-.055,.41*h+r[1]),(e+q[0],y-.055,.41*h+q[1])],'mm_handle')
def frame(b,x0,x1,z0,z1,w,d,m=WD,foot=False,y=0,inner=True):
    """moulded border; foot=True leaves the lower side open"""
    b.box(x0,x0+w,y-d,y,z0,z1,m,'nb');b.box(x1-w,x1,y-d,y,z0,z1,m,'nb');b.box(x0+w,x1-w,y-d,y,z1-w,z1,m,'nwe')
    if not foot:b.box(x0+w,x1-w,y-d,y,z0,z0+w,m,'nwe')
def front(b,x0,x1,z1,w,h,m=WD,open_=False,rd=.2,cx=0,studs=True):
    """wall piece x0..x1 up to z1 with a door opening w x h round cx: reveals, leaves, border, studs, exit sign"""
    a,c=cx-w/2,cx+w/2;b.fill([(x0,0,0),(a,0,0),(a,0,h),(c,0,h),(c,0,0),(x1,0,0),(x1,0,z1),(x0,0,z1)],m)
    if not open_:
        b.face([(a,0,0),(a,rd,0),(a,rd,h),(a,0,h)],'mm_dark');b.face([(c,rd,0),(c,0,0),(c,0,h),(c,rd,h)],'mm_dark');b.face([(a,0,h),(a,rd,h),(c,rd,h),(c,0,h)],'mm_dark');leaf(b,a,cx-.003,h,rd,False);leaf(b,cx+.003,c,h,rd,True)
    frame(b,a-.12,c+.12,0,h+.12,.12,.05,m,True)
    if studs:
        for q in(-.52,0,.52):stud(b,cx+q,h+.36)
        exitsign(b,cx,h+.19,-.05)
# ---- furniture
def seat(lod=1):
    b=B('seat');w=.252
    b.lathe([(.125,0),(.125,.02),(.055,.045),(.050,.34),(.085,.38)],'mm_ped',8)
    # dark wooden shell of the back, leaning, wider at the top, with a light top edge; the crimson cushion leaves a dark rim round it
    def sl(z):return -.20-.13*(z-.36)/.57
    g=[(-.225,.36),(.225,.36),(w,.93),(-w,.93)]
    b.face([(x,sl(z)-.028,z) for x,z in g],'mm_walnut');b.face([(x,sl(z),z) for x,z in g][::-1],'mm_walnut')
    for i in range(4):p,q=g[i],g[(i+1)%4];b.face([(q[0],sl(q[1])-.028,q[1]),(p[0],sl(p[1])-.028,p[1]),(p[0],sl(p[1]),p[1]),(q[0],sl(q[1]),q[1])],'mm_arm' if i==2 else 'mm_walnut')
    P=[(.40,.02),(.43,.065),(.52,.085),(.64,.072),(.76,.078),(.83,.066),(.862,.035),(.868,0)];xw=lambda z:.203+.026*(z-.4)/.47
    for (z0,d0),(z1,d1) in zip(P,P[1:]):
        for u0,u1,k0,k1 in((-1,-.86,.35,1),(-.86,.86,1,1),(.86,1,1,.35)):b.face([(xw(z0)*u1,sl(z0)+d0*k1,z0),(xw(z0)*u0,sl(z0)+d0*k0,z0),(xw(z1)*u0,sl(z1)+d1*k0,z1),(xw(z1)*u1,sl(z1)+d1*k1,z1)],'mm_velvet',None,True)
    for s in(-1,1):
        f=[(s*xw(z),sl(z)+d*.35,z) for z,d in P]+[(s*xw(.868),sl(.868),.868),(s*xw(.4),sl(.4),.40)];b.fill(f if s>0 else f[::-1],'mm_velvet2')
    b.face([(x,sl(z)-.030,z) for x,z in[(.016*math.cos(math.pi*i/4),.84+.016*math.sin(math.pi*i/4)) for i in range(8)]],'mm_disc2')
    # seat tipped up: cushion above, dark wooden shell below
    a=math.radians(74);o=V((0,-.045,.185));u=V((0,math.cos(a),math.sin(a)));n=V((0,-math.sin(a),math.cos(a)));X=V((1,0,0))
    f=lambda x,t,h:tuple(o+X*x+u*t+n*h)
    S=[(0,.045),(.05,.10),(.12,.118),(.32,.118),(.39,.10),(.425,.06),(.425,.02),(.39,.0)]
    for (t0,h0),(t1,h1) in zip(S,S[1:]):b.face([f(-.225,t0,h0),f(.225,t0,h0),f(.235,t1,h1),f(-.235,t1,h1)],'mm_velvet',None,True)
    T=[(.39,.0),(.38,-.035),(.36,-.055),(.10,-.075),(0,-.03)]
    for (t0,h0),(t1,h1) in zip(T,T[1:]):b.face([f(-.235,t0,h0),f(.235,t0,h0),f(.225,t1,h1),f(-.225,t1,h1)],'mm_walnut',None,True)
    for s in(-1,1):p=[f(s*.23,t,h) for t,h in S+T[1:]];b.fill(p if s<0 else p[::-1],'mm_walnut')
    arm_(b,-PS/2);return b.build()
def arm_(b,x):
    """open loop of bent wood: a flat top, rising a little to the front, from whose end the other side runs back down to the foot"""
    o=[(-.25,.590),(.15,.655),(.205,.650),(.222,.615),(.10,.36),(-.03,.215),(-.11,.185),(-.16,.23)];i_=[(-.195,.555),(-.12,.27),(-.05,.265),(.05,.37),(.155,.575),(.13,.605)];w=.024
    for s in(-1,1):b.fill([(x+s*w,y,z) for y,z in(o if s<0 else o[::-1])],'mm_walnut',([(x+s*w,y,z) for y,z in i_],))
    for P,k in((o,1),(i_,1)):
        for i in range(len(P)):q,r=P[i],P[(i+1)%len(P)];t=.030 if P is o and i<3 else w;f=[(x+t,q[0],q[1]),(x-t,q[0],q[1]),(x-t,r[0],r[1]),(x+t,r[0],r[1])];b.face(f[::-1],'mm_arm' if P is o and i<3 else 'mm_walnut')
def arm(lod=1):b=B('arm');arm_(b,0);return b.build()
def spot(lod=1):
    """profile spotlight, lens towards +y and down"""
    b=B('spot');b.push(Matrix.Rotation(math.radians(-32),4,'X'));b.box(-.11,.11,-.42,-.05,-.12,.12,'mm_body');b.push(Matrix.Rotation(math.radians(-90),4,'X'));b.lathe([(.0,-.05),(.10,-.05),(.10,.28),(.085,.28)],'mm_body',10);b.lathe([(.0,.262),(.085,.262)][::-1],'mm_spot',10);b.pop();b.pop();b.box(-.14,-.12,-.2,-.12,-.02,.3,'mm_body');b.box(.12,.14,-.2,-.12,-.02,.3,'mm_body');b.box(-.14,.14,-.2,-.12,.28,.3,'mm_body');return b.build()
def bracket(lod=1):
    """carved scroll work on top of a pilaster, hanging from z=0, 1.48 wide, looking towards -y; the band at its top runs round the corner of the pilaster"""
    b=B('bracket');h=[(.74,0),(.74,-.80),(.66,-.94),(.60,-1.22),(.42,-1.38),(.31,-1.72),(.17,-1.86),(.12,-2.14),(0,-2.32)];o=[(-x,z) for x,z in h]+[(x,z) for x,z in h[:-1]][::-1];d=.07
    b.fill([(x,-d,z) for x,z in o],'mm_joint')
    for i in range(len(o)):p,q=o[i],o[(i+1)%len(o)];b.face([(q[0],-d,q[1]),(p[0],-d,p[1]),(p[0],0,p[1]),(q[0],0,q[1])],WD)
    def rope(P,r):
        for g,e in zip(P,P[1:]):
            g_,e_=V(g),V(e);t=(e_-g_).normalized();n=V((t.z,0,-t.x))
            for u,v in(((-1,0),(0,1)),((0,1),(1,0))):A=lambda c,k:tuple(c+n*r*k[0]+V((0,-r*1.7*k[1],0)));b.face([A(g_,u),A(e_,u),A(e_,v),A(g_,v)][::-1],'mm_carve')
    def spi(x,z,R,a0,s,turn=1.4,n=12,r=.017):rope([(x+R*(1-.85*i/n)*math.cos(a0+s*turn*2*math.pi*i/n),-d+.003,z+R*(1-.85*i/n)*math.sin(a0+s*turn*2*math.pi*i/n)) for i in range(n+1)],r)
    for R,r in((.40,.026),(.29,.022)):rope([(R*math.cos(math.pi*i/14),-d+.003,-.72+R*math.sin(math.pi*i/14)) for i in range(29)],r)
    spi(0,-.72,.21,0,1,2,20,.020)
    for i in range(12):a=math.pi*i/6;rope([(.31*math.cos(a),-d+.003,-.72+.31*math.sin(a)),(.38*math.cos(a+.18),-d+.003,-.72+.38*math.sin(a+.18))],.018)
    # small scrolls fill the rest, mirrored left and right
    inside=lambda x,z,m:z>-2.27+m and x<np.interp(-z,[-q[1] for q in h[1:]],[q[0] for q in h[1:]])-m if z<-.80 else x<.74-m and z<-m
    g=np.random.default_rng(3);C=[]
    for R,n in((.115,900),(.085,1600),(.058,2600)):
        for _ in range(n):
            x,z=g.uniform(.0,.74),g.uniform(-2.3,0)
            if (x<.02 or x>R*.95) and inside(x,z,R*.9) and math.hypot(x,z+.72)>.43+R*.9 and all(math.hypot(x-u,z-v)>(R+q)*.93 for u,v,q in C):C.append((x,z,R))
    for i,(x,z,R) in enumerate(C):
        a=i*2.4;[spi(q*x,z,R,a if q>0 else math.pi-a,q*(1 if i%2 else -1),1.4,12 if R>.06 else 8,.017 if R>.06 else .013) for q in((1,-1) if x>.02 else (1,))]
    rope([(-.72,-d+.003,-.02),(.72,-d+.003,-.02)],.022)
    for s in(-1,1):
        b.box(s*.74,s*.55,0,.2,-.66,0,OR,'nst');b.box(s*.765,s*.55,-.10,.2,-.72,-.66,WD,'n')
    return b.build()
def stand(lod=1):
    b=B('stand');b.cyl(.012,.05,1.05,'mm_body',seg=6)
    for a in(90,210,330):b.tube((0,0,.12),(.27*math.cos(math.radians(a)),.27*math.sin(math.radians(a)),.01),.010,'mm_body',5)
    b.push(Matrix.Translation((0,.04,1.13))@Matrix.Rotation(math.radians(-24),4,'X'));b.box(-.25,.25,0,.015,-.16,.17,'mm_body');b.box(-.25,.25,-.05,0,-.16,-.145,'mm_body');b.pop();return b.build()
def stool(lod=1):
    """black orchestra chair, looks towards -y"""
    b=B('stool');b.box(-.22,.22,-.22,.20,.43,.47,'mm_body');b.box(-.20,.20,.20,.23,.62,.88,'mm_body')
    for x in(-.20,.20):b.tube((x,-.2,0),(x,-.18,.43),.012,'mm_body',5);b.tube((x,.26,0),(x,.20,.45),.012,'mm_body',5);b.tube((x,.20,.45),(x,.225,.88),.012,'mm_body',5)
    return b.build()
def piano(lod=1):
    """concert grand: keyboard at -x, lid open towards the audience (-y)"""
    b=B('piano');o=[(0,-.76),(.55,-.76),(1.15,-.73),(1.75,-.52),(2.15,-.18),(2.55,.05),(2.74,.33),(2.70,.62),(2.50,.76),(0,.76)];b.prism(o,.70,1.0,'mm_piano',top=False,bottom=True);b.fill([(x*.985+.02,y*.97,.93) for x,y in o],'mm_brass');[b.face([(*o[i],.93),(*o[i-1],.93),(*o[i-1],1.0),(*o[i],1.0)],'mm_piano') for i in range(len(o))]
    b.box(-.34,.0,-.76,.76,.68,.74,'mm_piano');b.box(-.30,-.14,-.62,.62,.74,.765,'mm_key','b');b.box(-.34,0,-.76,-.62,.74,.93,'mm_piano','b');b.box(-.34,0,.62,.76,.74,.93,'mm_piano','b');b.box(-.06,.02,-.62,.62,.74,1.0,'mm_piano','b')
    for i in range(36):
        if i%7 not in(2,6):y=-.60+i*.0345;b.box(-.24,-.14,y,y+.016,.765,.778,'mm_piano','b')
    b.push(Matrix.Translation((0,.76,1.01))@Matrix.Rotation(math.radians(-38),4,'X'));L=[(x,y-.76) for x,y in o if x>.4 or y>0]+[];L=[(.45,-1.52)]+[(x,y-.76) for x,y in o[2:8]]+[(2.5,0),(.45,0)];b.fill([(x,y,.02) for x,y in L],'mm_piano');b.fill([(x,y,0) for x,y in L][::-1],'mm_piano');[b.face([(*L[i],0),(*L[(i+1)%len(L)],0),(*L[(i+1)%len(L)],.02),(*L[i],.02)],'mm_piano') for i in range(len(L))];b.pop()
    b.tube((1.0,-.60,1.0),(1.0,-.36,1.78),.012,'mm_piano',5)
    for x,y in((.12,-.60),(.12,.60),(2.25,.42)):b.lathe([(.05,.06),(.05,.2),(.08,.62),(.09,.70)],'mm_piano',8,x,y);b.cyl(.035,0,.06,'mm_brass',x,y,6)
    b.box(.10,.16,-.10,.10,.10,.70,'mm_piano');b.box(-.02,.16,-.12,.12,.08,.12,'mm_piano');b.box(-.78,-.48,-.38,.38,.44,.51,'mm_body')
    for x in(-.75,-.51):
        for y in(-.34,.34):b.box(x-.02,x+.02,y-.02,y+.02,0,.44,'mm_piano','tb')
    return b.build()
def palm(lod=1):
    b=B('palm');b.lathe([(.17,0),(.19,.02),(.27,.30),(.285,.40),(.30,.43),(.26,.43),(.25,.38),(0,.38)],'mm_pot',16);r=np.random.default_rng(4)
    for i in range(24):
        a=i*2.399;t=.2+.8*(i/23);H=1.75-.5*t+r.uniform(-.1,.1);R=.25+.75*t;P=[]
        for k in range(7):q=k/6;P.append(V((R*math.cos(a)*q**1.4,R*math.sin(a)*q**1.4,.4+H*(q*1.25-.45*t*q*q-.1*q))))
        for k in range(6):
            g,e=P[k],P[k+1];d=(e-g).normalized();w=V((-math.sin(a),math.cos(a),0));b.face([g-w*.006,g+w*.006,e+w*.005,e-w*.005],'mm_leaf')
            if k>1:
                for j in range(4):
                    c=g+(e-g)*(j+.3)/4;l=.27*(1-.45*abs(k-3.5)/3)
                    for s in(-1,1):f=c+w*s*l+d*l*.75-V((0,0,.10));Q(b,[c,c+d*.03,f],'mm_leaf',c+V((0,0,9))+w*s*3)
    return b.build()
ITEMS={'seat':seat,'arm':arm,'spot':spot,'bracket':bracket,'stand':stand,'stool':stool,'piano':piano,'palm':palm}
# ---- the room
def floors(b,R):
    m=FL;up=lambda p,mt=m:Q(b,p,mt,(p[0][0],p[0][1],99));tw=(0,60)
    def tread(x0,x1,y0,y1,z,mt=m):up([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],mt)
    def riser(p,q,z0,z1,mt=WD):
        if z1-z0>.001:Q(b,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mt,(p[0],60,z0))
    def led(s,x0,x1,y,z):
        n=7
        for i in range(n):x=x0+(x1-x0)*(i+.5)/n;quad(b,(s*x-.026,y),(s*x+.026,y),z-.011,z+.011,'mm_step',(s*x,60),.006)
    h=HW(23);tread(-5.87,5.87,3.9,5.0,0);tread(-W(5),W(5),5.0,5.54,0);tread(-h,h,5.54,6.54,0);riser((-h,6.54),(h,6.54),-.36,0)
    for s in(-1,1):
        X=lambda y:s*W(y)
        for y0,z in((5.54,-.12),(6.04,-.24)):
            up([(s*h,y0,z),(X(y0),y0,z),(X(y0+.5),y0+.5,z),(s*h,y0+.5,z)]);riser((s*h,y0),(X(y0),y0),z,z+.12);b.box(s*h,X(y0),y0-.035,y0+.004,z+.12,z+.124,'mm_nose','b');led(s,h+.25,abs(X(y0))-.25,y0,z+.07);Q(b,[(s*h,y0,z),(s*h,y0+.5,z),(s*h,y0+.5,0),(s*h,y0,0)],WD,(s*20,y0,z))
        riser((s*h,6.54),(X(6.54),6.54),-.36,-.24);b.box(s*h,X(6.54),6.505,6.544,-.24,-.236,'mm_nose','b');led(s,h+.25,abs(X(6.54))-.25,6.54,-.31)
    for r in range(16,0,-1):
        a=Y(r)-.32;z=FR(r);h=HW(N[r-1])
        if r==1:tread(-8.75,8.75,a,YE,z)
        else:
            dz=z-FR(r-1);tread(-h,h,a,a+1,z)
            if dz>.01:riser((-h,a+1),(h,a+1),z-dz,z);b.box(-h,h,a+.965,a+1.004,z,z+.004,'mm_nose','b')
        for s in(-1,1):
            if r>1:
                for y0,zz,dr in aisle(r):
                    y1=y0+.5
                    if y1>21:L=[(h,y0),(6.76,y0),(8.75,y0),(8.75,y1),(h,y1)] if y0>21 else [(h,y0),(W(y0),y0),C_,(6.78,y1),(h,y1)]
                    else:L=[(h,y0),(W(y0),y0),(W(y1),y1),(h,y1)]
                    Q(b,[(s*x,y,zz) for x,y in L],m,(0,y0,99));e=W(y1) if y1<20.9 else 8.75
                    if dr:riser((s*h,y1),(s*e,y1),zz-dr,zz);b.box(s*h,s*e,y1-.035,y1+.004,zz,zz+.004,'mm_nose','b');led(s,h+.12,min(e,W(min(y1,20.9)))-.15,y1,zz-min(.06,dr/2))
                    if abs(zz-z)>.01:Q(b,[(s*h,y0,min(z,zz)),(s*h,y1,min(z,zz)),(s*h,y1,max(z,zz)),(s*h,y0,max(z,zz))],WD,(s*20 if zz<z else 0,y0,z))
            if r>1:disc(b,s*(h+.09),a+.08,aisle(r)[0][1]+.004,.045,'mm_disc',10,1)                           # row numbers
        for i in range(N[r-1]):R.put('seat',(i-(N[r-1]-1)/2)*PS,Y(r),z)
        R.put('arm',N[r-1]/2*PS,Y(r),z)
def sides(b,R):
    lev=[(5.0,5.54,0),(5.54,6.04,-.12),(6.04,6.54,-.24)]
    for r in range(16,1,-1):lev+=[(a,a+.5,z) for a,z,_ in aisle(r)]
    foot=lambda y:next((z for y0,y1,z in lev if y0<=y<y1),aisle(2)[1][1])
    for s in(-1,1):
        P=lambda x,y,z:(s*x,y,z);hall=(0,13)
        for y0,y1,z in lev:
            y1=min(y1,C_[1])
            if y0>=y1:continue
            seg=[y0]+[K_[1]]*(y0<K_[1]<y1)+[y1]
            for u0,u1 in zip(seg,seg[1:]):
                path(b,[(W(u0),u0),(W(u1),u1)],z,.22,'mm_dark',hall,s);d=.075;path(b,[(W(u0)-d,u0),(W(u1)-d,u1)],z,z+.15,WD,hall,s);Q(b,[P(W(u0)-d,u0,z+.15),P(W(u1)-d,u1,z+.15),P(W(u1),u1,z+.15),P(W(u0),u0,z+.15)],WD,(0,u0,99));Q(b,[P(W(u1)-d,u1,z),P(W(u1),u1,z),P(W(u1),u1,z+.15),P(W(u1)-d,u1,z+.15)],WD,(s*W(u1),99,z))
        for p,q in((E_,K_),(K_,C_)):ribs(b,p,q,0,.22,(0,q[1]-3),s,lambda y:foot(y)+.15)
        L=[C_,K_,E_];sweep(b,L,[(0,.2),(.10,.2),(.10,.36),(.13,.38),(.20,.43),(.22,.50),(.20,.57),(.13,.60),(.11,.60),(.11,.63),(.14,.65),(.14,.80),(-.35,.80),(-.35,0)],WD,s)
        e=K_[1]-.75;sweep(b,[C_,K_,(W(e),e)],[(.13,.375),(.215,.42),(.24,.50),(.215,.58),(.13,.615)],OR,s)
        # lodge behind the parapet: floor, one file of seats
        Q(b,[P(8.55,3.9,0),P(8.2+.35,5.0,0),P(K_[0],K_[1],0),P(*C_,0),P(*SP0,0),P(U(3.9)+.2,3.9,0)],FL,(0,0,99))
        for r in range(4,17):R.put('seat',s*9.05,Y(r),0);R.put('arm',s*9.05+PS/2,Y(r),0)
        # pilasters, pale strips, orange glow behind the carved brackets
        lo=lambda y:[(0,3.9),(4.05,8.5)] if y<9.6 else [(0,8.5)]
        for i,(a,c) in enumerate(STR):
            for z0,z1 in lo(a):path(b,[(U(a)+.2,a),(U(c)+.2,c)],z0,min(z1,8.0),'mm_strip',hall,s)
            path(b,[(U(a)+.2,a),(U(c)+.2,c)],8.0,8.5,'mm_amber2',hall,s);Q(b,[P(U(a),a,8.5),P(U(c),c,8.5),P(U(c)+.2,c,8.5),P(U(a)+.2,a,8.5)],'mm_dark',(s*U(a),a,0));i!=2 or [b.box(s*(U(a)+.2),s*(U(a)+.02),10.62,10.74,2.28,2.40,'mm_cam2'),b.box(s*(U(a)+.10),s*(U(a)-.12),10.63,10.73,2.16,2.27,'mm_cam2')];joints(b,(U(a)+.2,a),(U(c)+.2,c),0,8,1,[2.9,5.6] if a>9.6 else [6.3],hall,s,.006)
            n=STR[i+1][0] if i<4 else 3.9;top=i<4
            for z0,z1 in (lo(c) if top else [(0,3.9)]):path(b,[(U(c),c),(U(n),n)],z0,z1,WD,hall,s);path(b,[(U(c)+.2,c),(U(c),c)],z0,z1,WD,(9.8,c+9),s);i<4 and path(b,[(U(n),n),(U(n)+.2,n)],z0,z1,WD,(9.8,n-9),s);joints(b,(U(c),c),(U(n),n),z0,z1,2,[.95+1.18*k for k in range(7)],hall,s)
            if top:R.put('bracket',s*U((c+n)/2),(c+n)/2,8.5,-90*s)
        path(b,[(U(6.35)+.2,6.35),(10.65,6.3)],4.05,9.7,WD,(9,0),s);path(b,[(10.65,6.3),(10.65,YR)],4.05,8.7,WD,hall,s)
        # framed panel with the lodge door
        a,c=15.65,17.15;w=c-a
        with b.at(s*U(16.4),16.4,0,-90*s):
            front(b,-w/2,w/2,3.95,1.02,2.68,studs=False);b.box(-w/2,w/2,-.10,0,3.95,4.16,OR,'nb');b.face([(-w/2,-.1,3.95),(-w/2,0,3.95),(w/2,0,3.95),(w/2,-.1,3.95)],WD)
            for q in(-.33,0,.33):stud(b,q,3.42,.075)
            exitsign(b,0,3.02,-.01);frame(b,-w/2,w/2,2.80,3.95,.11,.07,WD,True)
            b.face([(-w/2,0,4.16),(w/2,0,4.16),(w/2,0,8.5),(-w/2,0,8.5)],WD);frame(b,-w/2,w/2,4.16,8.5,.09,.09,OR);frame(b,-w/2+.12,w/2-.12,4.28,8.38,.07,.05);None
            for x in(-w/2,w/2):Q(b,[(x,0,0),(x,.26,0),(x,.26,8.5),(x,0,8.5)],WD,(x*9,.1,4))
            for z in(5.5,6.8):b.face([(-w/2+.2,-.004,z-.005),(w/2-.2,-.004,z-.005),(w/2-.2,-.004,z+.005),(-w/2+.2,-.004,z+.005)],'mm_joint')
        path(b,[SP0,C_],0,9.7,WD,(0,12),s);joints(b,SP0,C_,.8,9.7,4,[.8+1.35*k for k in range(1,7)],(0,12),s);quad(b,(s*(SP0[0]-.03),SP0[1]+.03),(s*(SP0[0]-.075),SP0[1]+.08),.8,8.5,'mm_edge',(0,12),.01)
        # mouldings, frieze, crown, glowing cove
        L=[C_,SP0,(U(6.3),6.3),(10.65,6.3),(10.65,YR)];sweep(b,L[1:],[(0,8.5),(.15,8.5),(.19,8.54),(.19,8.60),(.12,8.66),(0,8.66)],'mm_crown',s);path(b,L[1:4],8.66,9.7,WD,hall,s);path(b,L[3:],8.66,9.7,WD,hall,s)
        joints(b,SP0,(U(6.3),6.3),8.7,9.7,6,[],hall,s)
        # tower of the side spotlights and the slot behind it
        t=(7.3,21.25);path(b,[C_,t],Z1,ZT,W2,(6,30),s);joints(b,C_,t,Z1,ZT,1,[-2.6,-1.2,.15,1.5,2.85,4.2,5.55,6.9,8.25],(6,30),s)
        path(b,[t,(8.7,21.35),(8.7,22.1),D_],Z1,ZT,'mm_dark',(8.0,21.75),s)
        for z in(-.2,.5,3.0,3.7):
            b.box(s*7.95-.13,s*7.95+.13,21.40,21.75,z-.13,z+.13,'mm_body');b.push(Matrix.Translation((s*7.95,21.752,z))@Matrix.Rotation(math.radians(-90),4,'X'));b.face([(.10*math.cos(math.pi*i/5),.10*math.sin(math.pi*i/5),.004) for i in range(10)],'mm_spot');b.pop()
        b.tube((s*7.95,21.45,-1.2),(s*7.95,21.45,4.8),.025,'mm_body',6)
        b.push(Matrix.Translation((s*6.72,21.03,-.78))@Matrix.Rotation(math.radians(s*0),4,'Z'));b.tube((0,0,0),(0,.16,0),.025,'mm_cam',6);b.lathe([(0,-.16),(.05,-.15),(.075,-.09),(.075,.03),(.05,.05),(0,.05)],'mm_cam',10,0,.18);b.pop()
        # splay towards the stage: plain wood, two bands of five grooves, a cream panel between them; the lower part steps back
        L=[H_,G_,D_];au=(0,12);path(b,L,-.72,-.05,W2,au,s);path(b,L,2.6,9.7,W2,au,s);joints(b,G_,D_,2.6,9.7,3,[3.95,5.3,6.65,8.0],au,s);path(b,L,9.7,ZT,W2,au,s)
        for z in(-.05,2.05):
            path(b,L,z,z+.57,'mm_dark',au,s)
            for k in range(5):sweep(b,L,[(0,z+.02+k*.112),(.05,z+.02+k*.112),(.05,z+.085+k*.112),(0,z+.085+k*.112)],W2,s)
        path(b,L,.52,2.05,'mm_cream',au,s);joints(b,G_,D_,.52,2.05,2,[],au,s,.006)
        path(b,[(8.7,22.101),(8.3,22.101)],Z1,-.72,W2,(8.5,30),s);Q(b,[P(8.3,22.1,-.72),P(8.7,22.1,-.72),P(8.7,22.4,-1.05)],'mm_dark',(s*8.6,22.2,-9));Q(b,[P(8.7,22.1,-1.05),P(8.7,22.4,-1.05),P(8.7,22.1,-.72)],'mm_dark',(0,22.2,-1))
        l=[(5.95,25.35),(5.95,24.95),(6.45,24.95),(8.7,22.40)];path(b,l[:2],Z1,-.72,WD,(0,25),s);path(b,l[1:],Z1,-1.05,W2,au,s);joints(b,l[2],l[3],Z1,-1.05,3,[-2.6],au,s);path(b,[(8.7,22.4),(8.7,21.9)],Z1,-1.05,WD,(0,22),s);path(b,[H_,(5.95,25.35)],-.72,3.9,WD,(0,25),s)
        for (p,q),(g,h) in zip(zip(L[1:],L[2:]),[(l[2],l[3])]):Q(b,[P(*p,-.72),P(*q,-.72),P(*h,-1.05),P(*g,-1.05)],'mm_dark',(0,20,-9))
        Q(b,[P(*H_,-.72),P(*G_,-.72),P(*l[2],-1.05),P(5.95,24.95,-1.05)],'mm_dark',(0,20,-9))
def rear(b,R):
    st=(0,30)
    for s in(-1,1):
        # door box under the balcony
        x0,x1=5.87,8.55;c=(x0+x1)/2
        with b.at(s*c,5.0,0,180):front(b,-1.34,1.34,3.42,1.4,2.65,open_=s<0,rd=.24);frame(b,-1.34,1.34,0,3.42,.10,.05,WD,True)
        path(b,[(x0,3.9),(x0,5.0)],0,3.42,WD,(0,4.5),s);path(b,[(x1,3.9),(x1,5.0)],0,3.42,WD,(20,4.5),s)
        path(b,[(x1,3.9),(U(3.9),3.9)],0,3.42,'mm_dark',st,s);ribs(b,(x1+.03,3.9),(U(3.9),3.9),0,3.40,st,s)
    path(b,[(-5.87,3.9),(5.87,3.9)],0,1.0,WD,st);b.box(-5.1,5.1,3.9,3.97,1.0,1.28,WD,'s');b.box(-5.1,5.1,3.9,4.0,1.28,1.33,WD,'s')
    for s in(-1,1):path(b,[(5.1,3.9),(5.87,3.9)],1.0,1.33,WD,st,s)
    path(b,[(-5.87,3.9),(5.87,3.9)],1.33,3.42,'mm_dark',st);ribs(b,(-5.87,3.9),(5.87,3.9),1.33,3.40,st);joints(b,(-5.87,3.9),(5.87,3.9),0,1,8,[],st)
    joints(b,(-5.1,3.971),(5.1,3.971),1.0,1.28,6,[],st)
    # control desk in the place of row 17
    b.box(-.85,.85,4.95,5.45,0,.95,'mm_desk','b');b.box(-.80,.80,4.5,4.95,.68,.73,'mm_desk');b.box(-.5,.45,4.6,4.92,.73,.80,'mm_body','b');b.box(-.35,-.05,4.98,5.02,1.0,1.22,'mm_body');b.box(-.23,-.17,4.96,5.06,.95,1.0,'mm_body');b.box(.25,.62,5.0,5.35,.95,1.12,'mm_body','b')
    R.put('stool',-.1,4.25,0,180)
    # white underside of the balcony
    f=lambda y:3.40+(y-3.9)*.38/5.55;X=[(U(y),y) for y in(3.9,9.45)];Q(b,[(-X[0][0],3.9,f(3.9)),(X[0][0],3.9,f(3.9)),(X[1][0],9.45,f(9.45)),(-X[1][0],9.45,f(9.45))],'mm_white',(0,6,-9))
    for y,n,p in((8.2,12,1.70),(6.35,12,1.66),(4.55,12,1.65)):
        for i in range(n):
            x=(i-(n-1)/2)*p
            if y>5.2 or not 5.7<abs(x)<8.7:down(b,x,y,f(y))
    for x in(-7.4,-3.2,.6,4.6,8.3):disc(b,x,7.25,f(7.25)-.004,.05,'mm_grille',8)
    b.tube((.15,8.7,f(8.7)),(.15,8.7,f(8.7)-.35),.025,'mm_cam2',6);b.lathe([(0,3.20),(.06,3.22),(.10,3.29),(.10,3.38),(.05,3.42),(0,3.42)],'mm_cam2',10,.15,8.7)
    # front of the balcony
    p=[(9.45,3.78),(9.80,3.83),(10.12,4.00),(10.38,4.24),(10.54,4.50),(10.60,4.64)];xe=10.12;uv=2.4
    for (y0,z0),(y1,z1) in zip(p,p[1:]):b.face([(xe,y0,z0),(-xe,y0,z0),(-xe,y1,z1),(xe,y1,z1)],'mm_front',None,True)
    p=[(10.60,4.64),(10.72,4.66),(10.74,4.74),(10.68,4.79),(10.62,4.80),(10.62,4.92),(10.30,4.92),(10.30,4.15)]
    for (y0,z0),(y1,z1) in zip(p,p[1:]):b.face([(xe,y0,z0),(-xe,y0,z0),(-xe,y1,z1),(xe,y1,z1)],WD)
    b.tube((-9.93,10.46,5.20),(9.93,10.46,5.20),.022,'mm_brass',8);b.tube((-9.93,10.46,5.06),(9.93,10.46,5.06),.012,'mm_brass',6)
    for i in range(14):x=-9.7+19.4*i/13;b.tube((x,10.46,4.92),(x,10.46,5.20),.012,'mm_brass',6)
    # balcony floor: five rows, two aisles
    A,B_=6.45,8.28;up=(0,0,99)
    for k in range(5,0,-1):
        y0,y1,z=YB(k)-.30,YB(k)+.66,ZB(k);y0=YR if k==5 else y0;y1=10.3 if k==1 else y1;xe=10.65 if k>3 else 10.15;lay=[(-A,A),(B_,xe),(-xe,-B_)]
        for a,c in lay:
            Q(b,[(a,y0,z),(c,y0,z),(c,y1,z),(a,y1,z)],FL,up)
            if k>1:Q(b,[(a,y1,z-DB),(c,y1,z-DB),(c,y1,z),(a,y1,z)],WD,(0,99,0));b.box(a,c,y1-.035,y1+.004,z,z+.004,'mm_nose','b')
        for s in(-1,1):
            if k==1:Q(b,[(s*A,y0,z),(s*B_,y0,z),(s*B_,y1,z),(s*A,y1,z)],FL,up)
            else:
                ys=[y0,y1-.72,y1-.48,y1-.24,y1]
                for j in range(4):
                    q=z-DB/4*j;Q(b,[(s*A,ys[j],q),(s*B_,ys[j],q),(s*B_,ys[j+1],q),(s*A,ys[j+1],q)],FL,up);Q(b,[(s*A,ys[j+1],q-DB/4),(s*B_,ys[j+1],q-DB/4),(s*B_,ys[j+1],q),(s*A,ys[j+1],q)],WD,(0,99,0));b.box(s*A,s*B_,ys[j+1]-.035,ys[j+1]+.004,q,q+.004,'mm_nose','b')
                    if j:
                        for x,t in((A,99),(B_,0)):Q(b,[(s*x,ys[j],q),(s*x,ys[j+1],q),(s*x,ys[j+1],z),(s*x,ys[j],z)],WD,(s*t,ys[j],q))
            for i in range(3):R.put('seat',s*(8.60+i*PS),YB(k),z)
            R.put('arm',(8.60+2.5*PS) if s>0 else -(8.60-.5*PS),YB(k),z)
        for i in range(NB[k-1]):R.put('seat',(i-(NB[k-1]-1)/2)*PS,YB(k),z)
        R.put('arm',NB[k-1]/2*PS,YB(k),z)
    # rear wall of the balcony: doors, control room window, ribs
    z=ZB(5)
    for s in(-1,1):
        x0,x1=6.25,8.62;c=(x0+x1)/2
        with b.at(s*c,YR,z,180):front(b,-(x1-x0)/2,(x1-x0)/2,9.7-z,1.36,2.42,studs=False);exitsign(b,0,2.665,-.01);frame(b,-(x1-x0)/2,(x1-x0)/2,0,9.7-z,.10,.09,WD,True)
        path(b,[(x1,YR),(10.65,YR)],z,9.7,'mm_dark',st,s);ribs(b,(x1+.02,YR),(10.65,YR),z,9.68,st,s)
    path(b,[(-6.25,YR),(6.25,YR)],z,8.62,'mm_dark',st);ribs(b,(-6.25,YR),(6.25,YR),z,8.60,st);b.box(-6.25,6.25,YR,YR+.12,8.60,8.68,WD,'s');b.box(-6.25,6.25,YR,YR+.07,8.68,8.83,WD,'s');path(b,[(-6.25,YR),(6.25,YR)],8.83,9.7,'mm_dglass',st)
    for i in range(1,7):x=-6.25+12.5*i/7;quad(b,(x-.006,YR),(x+.006,YR),8.83,9.7,'mm_body',st)
    quad(b,(-1.7,YR),(-.3,YR),9.27,9.38,'mm_scr',st);quad(b,(-1.4,YR),(-.6,YR),9.12,9.16,'mm_scr',st)      # lit screens and lamps of the control room
    for i in range(9):x=(i-4)*1.33+.1;p=[(x+.05*math.cos(math.pi*j/4),YR+.006,9.60+.022*math.sin(math.pi*j/4)) for j in range(8)];Q(b,p,'mm_refl',(x,30,9.6))
def ceiling(b,R):
    # crown and cove run round three sides
    L=[C_,SP0,(U(6.3),6.3),(10.65,6.3),(10.65,YR)];L=L+[(-x,y) for x,y in L[::-1]];n0=len(b.f);b.sweep(L,[(0,9.69),(.05,9.69),(.08,9.80),(.15,9.88),(.19,9.90),(.19,10.02),(0,10.03)],'mm_crown')
    for p,q in zip(L,L[1:]):path(b,[p,q],10.03,ZT,'mm_amber',(0,13))
    part(b,n0,R,'crown_n',lambda g:g.x>9.3 and g.y>4.8);part(b,n0,R,'crown_s',lambda g:g.x<-9.3 and g.y>4.8);part(b,n0,R,'crown_f',lambda g:g.y>17.2)
    wx=lambda y:10.65 if y<6.3 else U(y) if y<=17.15 else SP0[0]+(C_[0]-SP0[0])*(y-17.15)/(20.9-17.15) if y<=20.9 else 8.75
    I_=7.8;SL=[(7.2,8.76),(11.4,13.06)];dn=lambda p,m:Q(b,p,m,(p[0][0],p[0][1],-99))
    for s in(-1,1):
        ys=[YR,6.299,6.301,17.15,19.05,19.4]
        for y0,y1 in zip(ys,ys[1:]):dn([(s*I_,y0,ZT),(s*wx(y0),y0,ZT),(s*wx(y1),y1,ZT),(s*I_,y1,ZT)],'mm_red')
        dn([(s*I_,19.4,ZT),(s*wx(19.4),19.4,ZT),(s*C_[0],20.9,ZT),(s*C_[0],19.4,ZT)][:4],'mm_red');dn([(s*C_[0],20.9,ZT),(s*8.75,20.9,ZT),(s*8.75,22.3,ZT),(s*C_[0],22.3,ZT)],'mm_dark')
        for k in range(7):down(b,s*(9.2 if k<6 else 8.45),5.85+2.05*k,ZT,.085)
        for y0,y1 in SL:path(b,[(I_,y0),(I_,y1)],ZT,12.4,'mm_black',(0,(y0+y1)/2),s)
        for y in(8.9,13.0):disc(b,s*8.6,y,ZT-.004,.10,'mm_red',10)
    dn([(-I_,YR,ZT),(I_,YR,ZT),(I_,5.0,ZT),(-I_,5.0,ZT)],'mm_red');dn([(-C_[0],19.4,ZT),(C_[0],19.4,ZT),(C_[0],22.3,ZT),(-C_[0],22.3,ZT)],'mm_red')
    
    for y0,y1 in SL:dn([(-I_,y0,12.4),(I_,y0,12.4),(I_,y1,12.4),(-I_,y1,12.4)],'mm_black');path(b,[(-I_,y0),(I_,y0)],10.9,12.4,'mm_black',(0,y1));path(b,[(-I_,y1),(I_,y1)],11.21 if y1>9 else 11.06,12.4,'mm_black',(0,y0))
    for y0,y1,t in((4.98,5.06,9),(19.34,19.42,0)):dn([(-I_,y0,ZT+.25),(I_,y0,ZT+.25),(I_,y1,ZT+.25),(-I_,y1,ZT+.25)],'mm_black')
    for s in(-1,1):
        for y0,y1 in((5.0,7.2),(8.76,11.4),(13.06,19.4)):path(b,[(I_,y0),(I_,y1)],ZT,ZT+.3,'mm_black',(0,(y0+y1)/2),s)
    # cream reflector panels (rear y, z, front y, z) with the grooves of the downlights
    x=I_-.03
    for ya,za,yb,zb,gr in((5.05,10.90,7.15,10.58,(6.0,)),(8.75,11.05,11.35,10.50,(9.95,)),(13.05,11.20,19.35,10.50,(14.1,16.0,17.9))):
        n=8;pr=[(ya+(yb-ya)*i/n,za+(zb-za)*(1-(1-i/n)**1.7)) for i in range(n+1)];fz=lambda y:np.interp(y,[p[0] for p in pr],[p[1] for p in pr])
        for (y0,z0),(y1,z1) in zip(pr,pr[1:]):b.face([(-x,y1,z1),(x,y1,z1),(x,y0,z0),(-x,y0,z0)],'mm_white',None,True)
        path(b,[(-x,yb),(x,yb)],zb,zb+.20,'mm_white',(0,40));dn([(-x-.02,yb,zb+.20),(x+.02,yb,zb+.20),(x+.02,yb+.10,zb+.20),(-x-.02,yb+.10,zb+.20)],'mm_white');path(b,[(-x-.02,yb+.10),(x+.02,yb+.10)],zb+.20,zb+.50,'mm_white',(0,40));path(b,[(-x,ya),(x,ya)],za,za+.35,'mm_white',(0,-9));None
        for s in(-1,1):Q(b,[(s*x,y,z) for y,z in pr]+[(s*x,yb,zb+.5),(s*x,ya,za+.35)],'mm_white',(s*30,ya,za))
        for y in gr:
            z=float(fz(y));t=.07
            for i in range(9):dx=(i-4)*1.33;disc(b,dx,y,z-.055,.075,'mm_lamp')
            b.box(-6.0,6.0,y-.13,y-.09,z-.05,z+.03,'mm_white','t');b.box(-6.0,6.0,y+.09,y+.13,z-.05,z+.03,'mm_white','t');dn([(-5.9,y-.09,z-.012),(5.9,y-.09,z-.012),(5.9,y+.09,z-.012),(-5.9,y+.09,z-.012)],'mm_streak');R.lamp((0,y,z-.10),AR,(11,.2),5000,'area')
    for y,n in((12.1,16),(8.0,14)):
        b.tube((-7,y-.16,11.75),(7,y-.16,11.75),.03,'mm_body',6)
        for i in range(n):x=(i-(n-1)/2)*.80;R.put('spot',x,y,11.45)
    # cream coved panels over the opening
    P=[(24.705,5.53),(24.05,6.45),(23.35,7.45),(22.45,8.45),(21.45,9.35)];sx=lambda y:np.interp(y,[21.4,22.09,22.1,24.55],[8.7,8.7,8.3,6.15])+.03
    for (y0,z0),(y1,z1) in zip(P,P[1:]):
        a,c=sx(y0),sx(y1);b.face([(-a,y0,z0),(a,y0,z0),(c,y1,z1),(-c,y1,z1)],'mm_cream',None,True)
        for i in range(11):
            t=(i-5)*1.27;d=.006
            if abs(t)<a:b.face([(t-.006,y0-d,z0-d),(t+.006,y0-d,z0-d),(t+.006,y1-d,z1-d),(t-.006,y1-d,z1-d)],'mm_joint')
    w=8.7;path(b,[(-w,21.45),(w,21.45)],9.35,9.7,WD,(0,0));b.sweep([(-w,21.45),(w,21.45)],[(0,9.68),(.08,9.7),(.2,9.85),(.26,9.98),(.26,10.1),(0,10.12)],WD);path(b,[(-w,21.45),(w,21.45)],10.1,ZT,'mm_amber',(0,0))
def stage(b,R):
    au=(0,0);zt=ZS+7.0
    # front, lip, stair blocks
    path(b,[(-6.95,YE),(6.95,YE)],Z1,ZS-.10,WD,au);joints(b,(-6.95,YE),(6.95,YE),Z1,ZS-.1,11,[],au);b.box(-6.95,6.95,YE-.05,YE+.01,ZS-.10,ZS,FL,'n');tr=lambda x0,x1,y0,y1,m:Q(b,[(x0,y0,ZS),(x1,y0,ZS),(x1,y1,ZS),(x0,y1,ZS)],m,(0,0,99));tr(-6.95,6.95,YE+.01,25.15,FL);tr(-9.5,9.5,25.15,36.8,SG);b.box(-6.9,6.9,YE-.02,YE,Z1,Z1+.10,WD,'nb')
    for s in(-1,1):
        quad(b,(s*5.95,YE),(s*6.75,YE),-3.90,-3.48,FT,au,.012)
        for x in(1.79,2.05):b.box(s*x-.10,s*x+.10,YE+.14,YE+.26,ZS,ZS+.006,'mm_grille','b')
        for k in range(4):b.box(s*4.28,s*5.30,YE-.05-.27*(4-k),YE,Z1+.18*k,Z1+.18*(k+1),FL,'nb'+('' if 1 else ''))
        # upright caption boxes
        x=s*5.60;b.box(x-.27,x+.27,24.72,25.02,ZS,ZS+.03,'mm_post','b');b.box(x-.16,x+.16,24.82,24.95,ZS+.03,ZS+2.9,'mm_post','b')
        with b.at(x,24.818,ZS):sign(b,'post',0,1.55,.26,2.45,-.008,'mm_led')
    # header with the lamp sign and the gilt motto
    g=6.2;yh=24.75;path(b,[(-g,yh),(g,yh)],zt,5.6,W2,au);Q(b,[(-g,yh,zt),(g,yh,zt),(g,25.35,zt),(-g,25.35,zt)],WD,(0,yh,-99));b.box(-g,g,yh-.06,yh,zt,zt+.18,W2,'n');b.box(-g,g,yh-.05,yh,5.0,5.06,W2,'n');b.box(-g,g,yh-.05,yh,5.5,5.58,W2,'n')
    for s in(-1,1):
        quad(b,(s*4.55,yh),(s*g,yh),zt+.20,5.0,'mm_dark',au)
        for k in range(6):b.box(s*4.55,s*g,yh-.05,yh,zt+.24+k*.165,zt+.34+k*.165,W2,'n')
        Q(b,[(s*2.75,yh-.01,5.08),(s*g,yh-.01,5.08),(s*g,yh-.01,5.48),(s*2.95,yh-.01,5.48)],CL,(0,0,5.3))
    b.box(-4.5,4.5,yh-.16,yh,zt+.18,zt+1.10,'mm_body','n')
    with b.at(0,yh-.16,0):sign(b,'led',0,zt+.64,8.9,.80,-.012,'mm_led');
    with b.at(0,yh,0):sign(b,'motto',0,5.28,3.7,.40,-.012)
    # stage house: black drapes, borders, the crimson pelmet, one bar with lamps
    bk='mm_black'
    path(b,[(-9.5,36.8),(9.5,36.8)],ZS,5.2,bk,au);Q(b,[(-9.5,25.35,5.2),(9.5,25.35,5.2),(9.5,36.8,5.2),(-9.5,36.8,5.2)],bk,(0,30,-99));path(b,[(-9.5,25.35),(9.5,25.35)],zt,5.2,bk,(0,40))
    for s in(-1,1):
        path(b,[(9.5,25.35),(9.5,36.8)],ZS,5.2,bk,(0,30),s);path(b,[(5.95,25.35),(9.5,25.35)],ZS,zt,bk,(0,40),s)
        for y in(26.6,33.0):b.box(s*7.1,s*9.4,y,y+.06,ZS+.02,zt+1,bk,'bt')
    path(b,[(-6.2,25.71),(6.2,25.71)],zt-.62,zt+.5,bk,(0,40));n=150
    for i in range(n):
        x=lambda j:-6.2+12.4*j/n;y=lambda j:25.62+(.07 if j%2 else 0);b.face([(x(i),y(i),zt-.62),(x(i+1),y(i+1),zt-.62),(x(i+1),y(i+1),zt+.5),(x(i),y(i),zt+.5)],'mm_valance',None,False)
    for y,z in((26.6,zt-.75),(28.1,zt-1.25),(32.3,zt-1.9)):b.box(-7.6,7.6,y,y+.05,z,5.2,bk,'t')
    b.tube((-6.6,27.55,3.12),(6.6,27.55,3.12),.03,'mm_body',6)
    for i in range(14):R.put('spot',-5.2+i*.8+(.12 if i%2 else 0),27.6,2.80-(.26 if i%2 else 0),180)
    # concert shell: five convex panels behind, two each side, the top band leans forward over an open slot
    L=[(-7.15,28.35),(-6.35,30.1),(-5.35,31.55)]+[(-5.35+2.14*i,31.55) for i in range(1,5)]+[(5.35,31.55),(6.35,30.1),(7.15,28.35)];c0=V((0,28.5));h=(.46,1.75,3.04,4.33)
    def bow(p,q,w,j,n=6):t=j/n;m=(q-p);k=V((m.y,-m.x)).normalized();k=k if k.dot(c0-p)>0 else -k;return p+m*t+k*w*(1-(2*t-1)**2),k
    for p,q in zip(L,L[1:]):
        p,q=V(p),V(q);d=(q-p).normalized()*.008;p,q=p+d,q-d;n=6
        for j in range(n):
            (a,k),(c,_)=bow(p,q,.17,j),bow(p,q,.17,j+1);to=(0,28.5,1);f=(a+c)/2
            for z0,z1 in zip((0,)+h,h):Q(b,[(a.x,a.y,ZS+z0+.006),(c.x,c.y,ZS+z0+.006),(c.x,c.y,ZS+z1-.006),(a.x,a.y,ZS+z1-.006)],'mm_shell',to);b.sm[-1]=True
            Q(b,[(a.x,a.y,ZS+4.324),(c.x,c.y,ZS+4.324),((c-k*.05).x,(c-k*.05).y,ZS+4.324),((a-k*.05).x,(a-k*.05).y,ZS+4.324)],'mm_shelledge',(f.x,f.y,99))
            (a,k),(c,_)=bow(p,q,.03,j),bow(p,q,.03,j+1);e,g_=bow(p,q,.12,j)[0]+k*.30,bow(p,q,.12,j+1)[0]+k*.30;Q(b,[(a.x,a.y,ZS+4.36),(c.x,c.y,ZS+4.36),(g_.x,g_.y,ZS+5.42),(e.x,e.y,ZS+5.42)],'mm_shell',(0,28.5,0));b.sm[-1]=True
        k=bow(p,q,0,0)[1]
        for e,g_ in((p,p-d*99),(q,q+d*99)):f=e-k*.12;Q(b,[(e.x,e.y,ZS),(f.x,f.y,ZS),(f.x,f.y,ZS+5.35),(e.x,e.y,ZS+5.35)],'mm_shell',(g_.x,g_.y,0))
        p,q=p-k*.10,q-k*.10;P_=[(p.x,p.y),(q.x,q.y)];o=(p+q)/2;path(b,P_,ZS,ZS+5.35,bk,(o.x+k.x*9,o.y+k.y*9));o=(p+q)/2-k*9;p,q=p-k*.02,q-k*.02;path(b,[(p.x,p.y),(q.x,q.y)],ZS,ZS+5.35,'mm_shelledge',(o.x,o.y))
    for s in(-1,1):
        for z in(.45,.9):b.tube((s*7.35,28.75,ZS+z),(s*8.35,28.35,ZS+z),.022,'mm_cam2',6)
        for x,y in((7.35,28.75),(7.85,28.55),(8.35,28.35)):b.tube((s*x,y,ZS),(s*x,y,ZS+.9),.022,'mm_cam2',6)
    R.put('piano',-1.2,30.3,ZS)
    for x,y,r in((-3.0,28.9,18),(-1.1,28.75,6),(.8,28.75,-6),(2.6,28.9,-18)):R.put('stand',x,y,ZS,180+r)
    for x,y,r in((-3.15,29.6,18),(2.75,29.6,-18),(3.6,30.2,-25)):R.put('stool',x,y,ZS,r)
def foyer(b,R):
    """the strip of the east foyer in front of the stalls door; it goes on to both sides in reality"""
    x0,x1,yw,H=-13.95,-2.95,3.55,3.5;tw=(-9,0);cx=-7.21;a,c=cx-.7,cx+.7
    Q(b,[(x0,0,0),(x1,0,0),(x1,yw,0),(x0,yw,0)],MB,(0,0,99));Q(b,[(x0,0,H),(x1,0,H),(x1,yw,H),(x0,yw,H)],'mm_plaster',(0,0,-99))
    with b.at(cx,yw,0):
        b.fill([(x0-cx,0,0),(-.7,0,0),(-.7,0,2.65),(.7,0,2.65),(.7,0,0),(x1-cx,0,0),(x1-cx,0,H),(x0-cx,0,H)],WD)
        for u0,u1 in((x0-cx,-.97),(.97,x1-cx)):
            b.box(u0,u1,-.03,0,1.22,2.42,FT,'nwe');n=max(1,round((u1-u0)/1.1))
            for i in range(1,n):q=u0+(u1-u0)*i/n;[b.face([(q-.005,-k,g0),(q+.005,-k,g0),(q+.005,-k,g1),(q-.005,-k,g1)],'mm_joint') for k,g0,g1 in((.004,0,1.22),(.034,1.22,2.42),(.004,2.42,H))]
            for z in(1.18,2.46):b.face([(u0,-.004,z-.005),(u1,-.004,z-.005),(u1,-.004,z+.005),(u0,-.004,z+.005)],'mm_joint')
        frame(b,-.97,.97,0,H-.06,.07,.08,WD,True);frame(b,-.91,.91,0,H-.12,.10,.12,WD,True);frame(b,-.82,.82,0,H-.21,.09,.16,WD,True)
        for q in(-.36,0,.36):stud(b,q,3.0,.08,.04)
        b.box(-1.36,-1.20,-.10,0,3.12,3.26,'mm_cam2','n');b.push(Matrix.Translation((-1.28,-.13,3.10)));b.lathe([(0,-.10),(.05,-.09),(.085,-.04),(.09,0)],'mm_piano',12);b.lathe([(.09,0),(.095,.03),(.08,.12),(0,.13)],'mm_cam2',12);b.pop();b.box(-1.56,-1.48,-.055,-.03,1.64,1.72,'mm_velvet2','n')
        sign(b,'stalls',0,2.80,.92,.252,-.008);sign(b,'hydrant',-1.55,.98,.26,.112,-.008);exitsign(b,3.72,.62)
    d='mm_dark';ya,yb=yw,5.0;path(b,[(a,ya),(a,yb)],0,2.65,WD,(cx,4));path(b,[(c,ya),(c,yb)],0,2.65,WD,(cx,4));Q(b,[(a,ya,2.65),(c,ya,2.65),(c,yb,2.65),(a,yb,2.65)],'mm_plaster',(cx,4,-9));Q(b,[(a,ya,0),(c,ya,0),(c,yb,0),(a,yb,0)],FL,(0,0,99));disc(b,cx,4.3,2.645,.08,'mm_lamp')
    # leaves of both pairs stand open
    for x,s in((a,1),(c,-1)):
        for y,dy in((yw+.72,-1),(yb-.03,-1)):
            t=.045;e=x+s*t;b.box(min(x+s*.004,e),max(x+s*.004,e),y-.68,y,.01,2.62,WD,'b')
            for f,k in(((e+s*.004),s),):
                q=[(f,y-.63,.72),(f,y-.13,.72),(f,y-.13,2.2),(f,y-.63,2.2)];Q(b,q,DR,(f+k,y-.4,1.4),[(0,0),(1,0),(1,1),(0,1)])
    # closed ends (inferred), glass front with two of the outer doors
    for x,t in((x0,0),(x1,-20)):path(b,[(x,0),(x,yw)],0,H,WD,(t,1.8));joints(b,(x,0),(x,yw),0,H,3,[1.18,2.46],(t,1.8))
    ops=[-12.865,-10.91];w=1.36;L=[(x0,0,0)]
    for o in ops:L+=[(o-w/2,0,0),(o-w/2,0,2.7),(o+w/2,0,2.7),(o+w/2,0,0)]
    L+=[(x1,0,0),(x1,0,H),(x0,0,H)];b.fill([(x,y,z) for x,y,z in L][::-1],'mm_plaster')
    for o in ops:
        u,v=o-w/2,o+w/2;m='frame_dark'
        path(b,[(u,-.18),(u,0)],0,2.7,'mm_plaster',(o,0));path(b,[(v,-.18),(v,0)],0,2.7,'mm_plaster',(o,0));Q(b,[(u,-.18,2.7),(v,-.18,2.7),(v,0,2.7),(u,0,2.7)],'mm_plaster',(o,0,0));Q(b,[(u,-.18,0),(v,-.18,0),(v,0,0),(u,0,0)],MB,(o,0,9));Q(b,[(u,-.18,0),(v,-.18,0),(v,-.18,2.7),(u,-.18,2.7)],'in_sky',(o,9,1));R.window([(v,-.17,.05),(u,-.17,.05),(u,-.17,2.65),(v,-.17,2.65)],1.)
        for x in(u+.03,o-.035,o+.035,v-.03):b.box(x-.03,x+.03,-.17,-.12,0,2.7,m,'sbt')
        for z in(.04,2.12,2.66):b.box(u,v,-.17,-.12,z-.04,z+.04,m,'s')
        for q in(-.12,.12):b.tube((o+q,-.08,.85),(o+q,-.08,1.35),.016,'steel',6)
    for x in(-12.6,-11.0,-9.4,-7.8,-6.2,-4.6):down(b,x,yw-.45,H,.05);down(b,x,1.0,H,.05)
    b.box(-4.36,-3.90,3.02,3.34,0,.02,'mm_body','b');b.box(-4.25,-4.01,3.14,3.20,.02,1.4,'mm_paper','b');b.box(-4.36,-3.90,3.11,3.14,1.25,1.72,'mm_paper');b.face([(-4.19,3.108,1.40),(-4.07,3.108,1.40),(-4.07,3.108,1.52),(-4.19,3.108,1.52)],'mm_body');R.put('palm',-5.35,2.88,0,0,1.15)
AR=520
def build():
    R=Room('mmwyyt_hall','蒙民伟音乐厅',spawn=(-10.6,1.7,0,62),ev=0.)
    for n,f in(('floors',floors),('sides',sides),('rear',rear),('ceiling',ceiling),('stage',stage),('foyer',foyer)):b=B(n);f(b,R);R.add(b)
    # lamps beside the five light strips
    for s in(-1,1):
        for y in(8.0,15.0):R.lamp((s*(9.1 if y<10 else 8.8),y,ZT-.06),200,(.25,5.5),4900,'area');R.lamp((s*(U(y)-.22),y,10.22),60,(.12,6.),2100,'area',(s*.35,0,1))
        for y in(13.0,8.6):R.lamp((s*9.2,y,7.6),30,(.3,1.2),2300,'area',(s,0,.25))
    R.lamp((0,YR+.25,10.22),40,(17,.12),2100,'area',(0,-.35,1));R.lamp((0,21.1,10.2),40,(13,.12),2100,'area',(0,.35,1))
    for y,z in((8.2,3.66),(6.35,3.54),(4.62,3.42)):R.lamp((0,y,z-.03),620 if y>5 else 300,(18.6 if y>5 else 11,.15),4900,'area')
    R.lamp((0,28.4,2.6),600,(10,.4),4600,'area',(0,.16,-1));R.lamp((0,26.3,2.9),260,(10,.3),3600,'area',(0,.80,-.75));R.lamp((0,12.2,11.2),130,(10,.3),4000,'area',(0,.72,-.69))
    R.lamp((-8.6,2.0,3.42),120,(9,1.4),4000,'area');R.lamp((-7.21,4.3,2.6),10,.1,3500)
    # soft light upwards: what the seats and floors throw back in white light, so that the white ceilings stay white
    R.lamp((0,6.7,1.95),85,(15,3.5),5400,'area',(0,0,1));R.lamp((0,13.5,2.6),130,(13,9),5400,'area',(0,0,1))
    R.exit(-11.55,-10.27,0,.6,0)
    e=1.6;R.view('全景',(0,28.2,ZS+e),(0,8.0,1.75),66);R.view('舞台',(0,5.95,e),(0,26,-1.0),46);R.view('楼座',(0,9.95,ZB(1)+e),(0,27.5,-.35),42);R.view('侧廊',(7.6,5.35,e),(-1.5,22,-.3),70);R.view('仰望',(-3.0,23.6,Z1+e),(1.5,8.5,6.2),74);R.view('池座',(-7.4,8.0,-.88+e),(3,21,-1.2),66);R.view('前厅',(-8.9,.45,e),(-6.9,3.6,1.5),72)
    return R
