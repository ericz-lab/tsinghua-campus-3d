"""清芬园二层, the students' canteen with the yellow columns (OSM 544328791). Evidence: research/in_qingfen_f2.md, photos ref/in_qingfen_f2/NN = [NN], 2F plan = 3rd plan of ref/qingfen/go_47 = [P], west elevation go_53 = [E].
Written in frame Q of the building (metres, x east, y north, origin south-west corner of the west wall); OX,OY put the glass doors of the south wall into y=0 of the room frame. z = 0 is the 2F floor (8.75 above the west street).
Cameras of 01 02 03 06 07 were solved from the plan's columns: lamps, ducts, pipes, sets, counter and windows stand where these photos show them (+-0.2 m)."""
from inkit import *
import kit
ID='qingfen_f2';T='in_qingfen_f2_';S='ins_qingfen_f2_'
OX,OY=-12.05,-29.95
for n,k in(('floor',2.4),('ply',1.),('lam',1.),('tile',1.2),('strip',1.),('steel',2.)):kit.SIZE[T+n]=k
FL,PLY,LAM,TILE,STRIP,STEEL=(T+n for n in('floor','ply','lam','tile','strip','steel'))
PLAIN.update(qf2_white=((.68,.675,.65),.75,0),qf2_ceil=((.56,.565,.56),.9,0),qf2_beam=((.60,.605,.60),.85,0),qf2_yellow=((.52,.365,.008),.10,0),qf2_alu=((.55,.55,.54),.35,.5),qf2_plinth=((.30,.30,.30),.5,0),qf2_skirt=((.16,.16,.165),.5,0),
  qf2_steel=((.215,.212,.205),.27,.75),qf2_steeld=((.105,.10,.097),.33,.6),qf2_black=((.008,.008,.009),.22,0),qf2_edge=((.62,.44,.24),.45,0),qf2_duct=((.012,.014,.018),.62,0),qf2_pipe=((.15,.155,.155),.45,.2),qf2_pipew=((.36,.365,.36),.5,0),
  qf2_redpipe=((.26,.018,.014),.4,0),qf2_red=((.60,.02,.018),.45,0),qf2_unit=((.40,.42,.42),.5,.1),qf2_tray=((.62,.62,.60),.45,0),qf2_frame=((.016,.017,.019),.4,0),qf2_blue=((.03,.10,.33),.7,0),qf2_shut=((.25,.265,.28),.45,.2),
  qf2_door=((.62,.60,.52),.5,0),qf2_greyd=((.38,.38,.36),.5,0),qf2_dark=((.02,.02,.02),.8,0),qf2_leaf=((.045,.15,.018),.6,0),qf2_leaf2=((.075,.21,.03),.6,0),qf2_cane=((.10,.17,.03),.5,0),qf2_jar=((.055,.016,.009),.18,0),qf2_jarg=((.42,.27,.07),.4,0),
  qf2_purple=((.24,.03,.17),.35,0),qf2_bowl=((.42,.02,.025),.3,0),qf2_dish=((.55,.60,.66),.3,0),qf2_violet=((.36,.10,.36),.38,0),qf2_hood=((.045,.045,.046),.4,0),qf2_oven=((.46,.36,.13),.5,0),qf2_food1=((.45,.19,.035),.6,0),qf2_food2=((.10,.19,.03),.6,0),qf2_food3=((.36,.06,.02),.6,0),qf2_food4=((.62,.52,.32),.6,0),qf2_lobby=((.55,.52,.46),.35,0),qf2_blues=((.04,.14,.40),.5,0),qf2_trayb=((.03,.028,.028),.45,0))
EMIT.update(qf2_tube=((1,.98,.93),11.),qf2_exitg=((.05,1.,.35),1.6),qf2_case=((.86,.93,1.),5.),qf2_down=((1,.94,.84),6.))
# ================================================================== helpers
def q(name):b=B(name);b.at(OX,OY);return b
def w(p):return (p[0]+OX,p[1]+OY,p[2])
class edge:
    """local frame of a wall: u along p->q, -y towards the room (which lies to the right of p->q), z up"""
    def __init__(s,b,p,q):s.b,s.p,s.q=b,p,q
    def __enter__(s):
        a=math.atan2(s.q[1]-s.p[1],s.q[0]-s.p[0]);s.b.push(Matrix.Translation((*s.p,0))@Matrix.Rotation(a,4,'Z'));return math.dist(s.p,s.q)
    def __exit__(s,*a):s.b.pop()
def pq(p,q,u,y,z):
    L=math.dist(p,q);d=((q[0]-p[0])/L,(q[1]-p[1])/L);return w((p[0]+d[0]*u-d[1]*y,p[1]+d[1]*u+d[0]*y,z))
def fc(b,u0,u1,z0,z1,y,m,uv=None):b.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m,uv)
UV=[(0,0),(1,0),(1,1),(0,1)]
def sign(b,u,z,wd,h,y,n):fc(b,u-wd/2,u+wd/2,z-h/2,z+h/2,y,S+n,UV)
def plain(b,u0,u1,z0,z1,y,m,ops=()):b.fill([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m,[[(a,y,c),(e,y,c),(e,y,d),(a,y,d)] for a,e,c,d in ops])
def reveal(b,u0,u1,z0,z1,d,m,sill=None):
    b.face([(u0,0,z0),(u0,0,z1),(u0,d,z1),(u0,d,z0)][::-1],m);b.face([(u1,0,z0),(u1,d,z0),(u1,d,z1),(u1,0,z1)][::-1],m);b.face([(u0,0,z1),(u1,0,z1),(u1,d,z1),(u0,d,z1)][::-1],m);b.face([(u0,0,z0),(u0,d,z0),(u1,d,z0),(u1,0,z0)][::-1],sill or m)
def pipe(b,P,r,m,seg=8):
    """round tube along a polyline, smooth, open ends"""
    P=[V(p) for p in P];R=[];up=None
    for i,p in enumerate(P):
        d=((P[min(i+1,len(P)-1)]-p).normalized()+(p-P[max(i-1,0)]).normalized()).normalized();a=V((0,0,1)) if abs(d.z)<.9 and up is None else up or V((1,0,0));a=(a-d*a.dot(d));a=(a if a.length>1e-3 else d.orthogonal()).normalized();up=a;c=d.cross(a);R.append([tuple(p+(a*math.cos(6.2831853*k/seg)+c*math.sin(6.2831853*k/seg))*r) for k in range(seg)])
    for A,C in zip(R,R[1:]):
        for k in range(seg):b.face([A[k],A[(k+1)%seg],C[(k+1)%seg],C[k]],m,UV,True)
# ================================================================== furniture
def shell(b,X,Y,s):
    """moulded plywood seat, sitter looks along s*x; X = seat centre"""
    P=[(.205,.418),(.195,.440),(.10,.452),(-.04,.440),(-.12,.444),(-.170,.472),(-.192,.525),(-.202,.590),(-.212,.650)];H=[.186,.200,.203,.200,.190,.178,.180,.196,.208];t=.012;n=len(P)
    N=[]
    for i in range(n):
        a,c=P[max(i-1,0)],P[min(i+1,n-1)];d=math.hypot(c[0]-a[0],c[1]-a[1]);N.append((-(c[1]-a[1])/d*-1,(c[0]-a[0])/d*-1))
    N[-1]=(1,0);A=[(X+s*x,z) for x,z in P];C=[(X+s*(x-k*t),z-l*t) for (x,z),(k,l) in zip(P,N)];L=[0]
    for i in range(1,n):L.append(L[-1]+math.dist(P[i],P[i-1]))
    f=lambda pts,uv=None,sm=True:b.face(pts if s>0 else pts[::-1],PLY,uv if uv is None or s>0 else uv[::-1],sm)
    for i in range(n-1):
        h,k=H[i],H[i+1];uv=[(-h+Y,L[i]),(h+Y,L[i]),(k+Y,L[i+1]),(-k+Y,L[i+1])]
        f([(A[i][0],Y-h,A[i][1]),(A[i][0],Y+h,A[i][1]),(A[i+1][0],Y+k,A[i+1][1]),(A[i+1][0],Y-k,A[i+1][1])],uv);f([(C[i][0],Y-h,C[i][1]),(C[i+1][0],Y-k,C[i+1][1]),(C[i+1][0],Y+k,C[i+1][1]),(C[i][0],Y+h,C[i][1])],[uv[0],uv[3],uv[2],uv[1]])
        for e in(-1,1):
            p=[(A[i][0],Y+e*h,A[i][1]),(C[i][0],Y+e*h,C[i][1]),(C[i+1][0],Y+e*k,C[i+1][1]),(A[i+1][0],Y+e*k,A[i+1][1])];f(p if e>0 else p[::-1],None,False)
    # upper part of the back with its grip hole
    x=lambda z:X+s*(-.212-(z-.650)*.15);RR=[(.2075,.69),(.205,.73),(.199,.775),(.189,.815),(.174,.848),(.150,.873),(.115,.889),(.060,.897)];O=[(-.208,.65),(.208,.65),*RR,(0,.899),*[(-y,z) for y,z in RR[::-1]]];E=[(.052*math.cos(a),.822+.022*math.sin(a)) for a in[2*math.pi*k/12 for k in range(12)]]
    for off,fl in((0,1),(-t,-1)):
        Q=lambda L_:[(x(z)+s*off,Y+y,z) for y,z in L_];i0=len(b.f);b.fill(Q(O) if s*fl>0 else Q(O)[::-1],PLY,[Q(E)])
        for j in range(i0,len(b.f)):b.uv[j]=[(b.v[v][1],b.v[v][2]-.65+L[-1]) for v in b.f[j]];b.sm[j]=True
    for Lp,e in((O[1:]+O[:1],1),(E,-1)):
        for (y0,z0),(y1,z1) in zip(Lp,Lp[1:]+Lp[:1]):
            if e>0 and z0==z1==.65:continue
            p=[(x(z0),Y+y0,z0),(x(z0)-s*t,Y+y0,z0),(x(z1)-s*t,Y+y1,z1),(x(z1),Y+y1,z1)];f(p if e>0 else p[::-1],None,False)
def set4(lod=1):
    """fixed set: table 1.2 (y) x .6 (x), two plywood seats on either side on one black arch, a post in the middle [03 06 07]"""
    b=B('set4');r=.045;O=[(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for cx,cy,a0 in((.3-r,-.6+r,-90),(.3-r,.6-r,0),(-.3+r,.6-r,90),(-.3+r,-.6+r,180)) for a in(a0,a0+30,a0+60,a0+90)]
    b.prism(O,.722,.750,'qf2_edge',True,True,LAM);b.box(-.035,.035,-.035,.035,.30,.722,'qf2_black','tb');b.box(-.2,.2,-.2,.2,.712,.722,'qf2_black','t');b.box(-.03,.03,-.42,.42,.690,.712,'qf2_black','t')
    for s in(-1,1):          # hook for bags under each end of the table [03 05 06]
        pipe(b,[(.10*s,s*.575,.722),(.10*s,s*.575,.675),(.115*s,s*.575,.650),(.135*s,s*.575,.655),(.140*s,s*.575,.672)],.005,'qf2_black',4)
    for s in(-1,1):
        X=.70*s;pipe(b,[(X,-.46,0),(X,-.46,.21),(X,-.445,.275),(X,-.40,.325),(X,-.33,.345),(X,.33,.345),(X,.40,.325),(X,.445,.275),(X,.46,.21),(X,.46,0)],.023,'qf2_black',8)
        pipe(b,[(X,0,.345),(s*.50,0,.335),(s*.36,0,.300),(s*.22,0,.300),(s*.10,0,.36),(s*.02,0,.44)],.022,'qf2_black',7)
        for y in(-.245,.245):
            b.box(X-.03,X+.03,y-.03,y+.03,.345,.436,'qf2_black','tb');b.box(X-.09,X+.09,y-.08,y+.08,.426,.434,'qf2_black','t');shell(b,.695*s,y,-s)
    return b.build()
def cass():
    """ceiling cassette: grey case, white face"""
    b=B('cass');b.box(-.42,.42,-.42,.42,.05,.34,'qf2_unit','b');b.box(-.475,.475,-.475,.475,0,.05,'qf2_tray','b');b.face([(-.475,-.475,0),(-.475,.475,0),(.475,.475,0),(.475,-.475,0)],S+'cass',UV)
    b.box(.42,.52,-.2,.1,.1,.26,'qf2_unit','w')
    for x in(-.44,.44):
        for y in(-.44,.44):b.box(x-.006,x+.006,y-.006,y+.006,.05,1.0,'qf2_pipe','tb')
    return b.build()
def bamboo():
    import random;r=random.Random(5);b=B('bamboo');b.box(-.14,.14,-.30,.30,0,.18,'qf2_steel','b')
    for k in range(11):
        x,y=r.uniform(-.10,.10),r.uniform(-.26,.26);h=r.uniform(2.4,3.40);b.tube((x,y,.18),(x*1.5,y*1.2,h),.009,'qf2_cane',4)
        for i in range(85):
            z=r.uniform(.35,h);a=r.uniform(0,6.283);l=r.uniform(.15,.30);d=V((math.cos(a),math.sin(a),r.uniform(-.75,.15))).normalized();o=V((x*(1+z*.15),y*(1+z*.06),z))+d*r.uniform(.0,.12);e=d.cross(V((0,0,1))).normalized()*.017;m='qf2_leaf' if r.random()<.6 else 'qf2_leaf2'
            b.face([o,o+d*l*.4+e,o+d*l,o+d*l*.4-e],m)
    return b.build()
def cabinet():
    """tall fire cabinet, front to -y: white doors, red sides [01 03 09]"""
    b=B('cabinet');b.box(-.32,.32,-.12,.12,.06,1.95,'qf2_red','bs');b.box(-.32,.32,-.125,-.12,.06,1.95,'qf2_alu','nb');fc(b,-.32,.32,.06,1.95,-.128,S+'hydrant',UV);b.box(-.30,.30,-.10,.10,0,.06,'qf2_dark','tb');return b.build()
def urn():
    b=B('urn');b.lathe([(0,.86),(.19,.86),(.21,.90),(.21,1.42),(.225,1.43),(.225,1.46),(.16,1.52),(.05,1.545),(0,1.55)],'qf2_steel',18)
    for z in(.84,.18):b.lathe([(.215,z-.012),(.24,z-.012),(.24,z+.012),(.215,z+.012)],'qf2_steel',18)
    for k in range(4):a=math.radians(45+90*k);x,y=.225*math.cos(a),.225*math.sin(a);b.tube((x,y,.06),(x,y,.90),.011,'qf2_steel',6);b.ball(.03,x,y,.03,'rubber',6)
    b.box(-.02,.02,-.29,-.2,.93,.96,'qf2_steel');return b.build()
def dispenser():
    """white machine on a steel cupboard [05]"""
    b=B('dispenser');b.box(-.25,.25,-.25,.25,.05,.80,'qf2_steeld','b');b.box(-.27,.27,-.27,.27,.80,.83,'qf2_steel','b');b.box(-.19,.19,-.22,.22,.83,1.22,'qf2_tray','b');b.box(-.17,.17,-.23,-.22,.95,1.12,'qf2_greyd','n');b.box(-.205,.205,-.235,.235,1.22,1.25,'qf2_tray','b');return b.build()
def nest(b,x,y,n,r,h,m,p=.017):
    """n nested bowls or plates: a gently ribbed stack, the top one open"""
    L=[(r*.62,0)]
    for k in range(n):L+=[(r*.93,k*p+h-p*.75),(r,k*p+h-.003),(r,k*p+h)]
    z=(n-1)*p+h;b.at(x,y);b.lathe(L+[(r*.94,z-.002),(r*.70,z-h*.72),(0,z-h*.80)],m,12);b.pop()
def bowls():
    """violet plastic bowls [08]"""
    b=B('bowls')
    for x,y,n,r in((-.17,0,5,.075),(0,.02,3,.075),(.16,-.01,7,.075)):nest(b,x,y,n,r,.055,'qf2_violet',.02)
    return b.build()
def plates():
    """white and blue-grey bowls and plates beside the hot pans [08]"""
    b=B('plates')
    for x,y,n,r,h in((-.30,.02,7,.085,.05),(-.10,-.03,9,.085,.05),(.11,.02,5,.085,.05),(.33,0,8,.11,.03)):nest(b,x,y,n,r,h,'qf2_dish')
    return b.build()
def pot():
    """stock pot and two pans on the back bench [08]"""
    b=B('pot');b.lathe([(.19,0),(.20,.01),(.20,.27),(.212,.272),(.212,.285),(.19,.285),(.19,.20),(0,.20)],'qf2_steel',18)
    for s in(-1,1):b.tube((s*.20,-.05,.21),(s*.235,-.05,.21),.007,'qf2_steel',5);b.tube((s*.235,-.055,.21),(s*.235,.055,.21),.007,'qf2_steel',5);b.tube((s*.20,.05,.21),(s*.235,.05,.21),.007,'qf2_steel',5)
    b.at(.42,.03);b.lathe([(.12,0),(.17,.02),(.19,.09),(.185,.09),(.16,.03),(0,.025)],'qf2_steel',16);b.pop();b.tube((.40,.0,.05),(.62,-.10,.20),.009,'qf2_steel',5);return b.build()
def cctv():
    """white dome camera hung on a rod, its base at z=0 [02 03 05]"""
    b=B('cctv');b.lathe([(0,-.045),(.028,-.040),(.046,-.022),(.052,.0)],'qf2_black',12);b.lathe([(.052,0),(.062,.0),(.064,.035),(.05,.07),(.018,.085),(.014,.10)],'qf2_tray',12);b.box(-.011,.011,-.011,.011,.10,1.70,'qf2_pipew','tb');return b.build()
def pans():
    """one stretch of the hot counter: six steel pans with food, 1.5 long (x) x .5"""
    import random;r=random.Random(3);b=B('pans')
    for i in range(4):
        for j in range(2):
            x,y=-.565+i*.377,-.125+j*.25;b.box(x-.175,x+.175,y-.115,y+.115,0,.055,'qf2_steel','bt');m=('qf2_food1','qf2_food2','qf2_food3','qf2_food4')[(i*3+j)%4]
            for g in range(4):
                for h in range(3):
                    f=lambda a,c:(x-.165+.33*a/4,y-.105+.21*c/3,.022+.03*r.random());p=[f(g,h),f(g+1,h),f(g+1,h+1),f(g,h+1)];b.face(p[:3],m);b.face([p[0],p[2],p[3]],m)
            for s in((x-.19,x+.19,y-.125,y-.112),(x-.19,x+.19,y+.112,y+.125),(x-.19,x-.172,y-.112,y+.112),(x+.172,x+.19,y-.112,y+.112)):b.box(*s,.05,.058,'qf2_steel','b')
    return b.build()
def jar():
    """big brown jar with dragons for the soup in small pots [11]"""
    b=B('jar');b.lathe([(.27,0),(.29,.04),(.40,.30),(.445,.55),(.44,.72),(.40,.86),(.31,.97),(.265,1.0)],'qf2_jar',28);b.lathe([(.25,1.0),(.295,1.0),(.305,1.03),(.305,1.09),(.29,1.11),(.22,1.11),(.21,1.04),(0,1.02)],'qf2_dark',28)
    R=lambda z:.4+.045*(z-.3)/.25 if z<.55 else .445-.005*(z-.55)/.17 if z<.72 else .44-.04*(z-.72)/.14
    for z in(.70,.815):b.lathe([(R(z)+.003,z),(R(z+.012)+.003,z+.012)],'qf2_jarg',28)
    for k in range(20):      # meander band
        a=2*math.pi*k/20;d=2*math.pi/20
        for u0,u1,z0,z1 in((.1,.2,.725,.80),(.2,.8,.788,.80),(.7,.8,.745,.788),(.4,.7,.745,.757)):
            P=[(a+d*u0,z0),(a+d*u1,z0),(a+d*u1,z1),(a+d*u0,z1)];b.face([((R(z)+.005)*math.cos(t),(R(z)+.005)*math.sin(t),z) for t,z in P],'qf2_jarg')
    for k in range(3):       # dragon: a waving gold band with claws
        a0=2.09*k
        for i in range(12):
            f=lambda t:(a0+t*1.35,.47+.09*math.sin(t*7.5)+.05*t);h=.028*(1-abs(i-4)/12);(p,z0),(c,z1)=f(i/12),f((i+1)/12);P=[(p,z0-h),(c,z1-h),(c,z1+h),(p,z0+h)];b.face([((R(z)+.004)*math.cos(t),(R(z)+.004)*math.sin(t),z) for t,z in P],'qf2_jarg')
            if i%3==1:b.face([((R(z)+.004)*math.cos(t),(R(z)+.004)*math.sin(t),z) for t,z in((p,z0-h),(p+.05,z0-h),(p+.09,z0-h-.10),(p+.05,z0-h-.08))],'qf2_jarg')
    return b.build()
def radiator():
    b=B('radiator')
    for k in range(18):x=-.76+k*.0895;b.box(x-.03,x+.03,-.04,.04,.10,.70,'qf2_tray','b')
    b.box(-.8,.8,-.02,.02,.16,.20,'qf2_tray');b.box(-.8,.8,-.02,.02,.60,.64,'qf2_tray');return b.build()
def trolley():
    """steel trolley with stacked trays [02]"""
    b=B('trolley')
    for x in(-.42,.42):
        for y in(-.28,.28):b.box(x-.018,x+.018,y-.018,y+.018,.08,1.02,'qf2_steel','');b.ball(.04,x,y,.04,'rubber',6)
    for z in(.22,.60,.98):
        for y in(-.28,.28):b.box(-.402,.402,y-.014,y+.014,z,z+.03,'qf2_steel','ew')
        for x in(-.42,.42):b.box(x-.014,x+.014,-.262,.262,z,z+.03,'qf2_steel','ns')
        for k in range(8 if z<.9 else 5):b.box(-.36,-.01,-.25,.25,z+.032+k*.026,z+.05+k*.026,'qf2_trayb');b.box(.02,.37,-.25,.25,z+.032+k*.026,z+.05+k*.026,'qf2_trayb')
        b.box(-.4,.4,-.26,.26,z+.012,z+.03,'qf2_steel')
    return b.build()
def barrier():
    b=B('barrier');b.cyl(.16,0,.025,'qf2_steel',seg=16);b.cyl(.032,.025,.93,'qf2_steel',seg=12);b.cyl(.036,.86,.95,'qf2_black',seg=12);return b.build()
def flag():
    b=B('flag')
    for s in(1,-1):b.face([(-.075*s,-.001*s,-.25),(.075*s,-.001*s,-.25),(.075*s,-.001*s,-.005),(-.075*s,-.001*s,-.005)],S+'flag',UV)
    return b.build()
ITEMS=dict(set4=set4,cass=cass,bamboo=bamboo,cabinet=cabinet,urn=urn,dispenser=dispenser,bowls=bowls,plates=plates,pot=pot,cctv=cctv,pans=pans,jar=jar,radiator=radiator,trolley=trolley,barrier=barrier,flag=flag)
# ================================================================== the room
HZ=4.5                                                                        # slab soffit; storey 4.8
NW_,NE_=(8.25,65.2),(23.4,76.0)
HALL=[(.75,29.95),(.75,56.6),(8.25,56.6),NW_,(15.4,65.2),NE_,(23.4,64.65),(21.65,64.65),(21.65,58.45),(18.8,58.45),(18.8,40.25),(21.65,40.25),(21.65,37.87),(28.4,37.87),(28.4,44.86),(34.4,44.86),(34.4,28.97),(15.97,28.97),(15.97,29.95)]   # clockwise
FLOOR=HALL[:8]+HALL[11:]
C=.325
COLS=[(7.96,34.4),(7.96,41.85),(7.96,49.35),(15.76,34.4),(15.76,41.85),(15.76,49.35),(15.76,56.9),(15.76,64.4),(23.6,34.4),(28.1,34.4)]
YC=[34.4,41.85,49.35]
def trees(b,u0,u1,z0,z1,y,s=0.):
    """bare crowns outside, cut from one drawing 6.4 m wide and 4 m high whose foot is at z 0 [07]; s shifts the cut"""
    s%=1;W=6.4;e=min(1.,s+(u1-u0)/W);um=u0+(e-s)*W;f=lambda p,q_,a,c:b.face([(p,y,z0),(q_,y,z0),(q_,y,z1),(p,y,z1)],S+'trees',[(a,z0/4),(c,z0/4),(c,z1/4),(a,z1/4)])
    f(u0,um,s,e)
    if um<u1-.01:f(um,u1,0,(u1-um)/W)
def windows(b,R):
    """west wall, inside: openings of the elevation [E], bars as in [07]"""
    p,q_=(.75,29.95),(.75,56.6);u=lambda y:y-29.95
    W=[(u(30.2),u(33.6),.8,3.15,4),(u(34.8),u(38.6),.8,3.15,4),(u(39.9),u(41.1),.8,3.15,2),(u(43.6),u(48.6),.12,3.15,5),(u(49.6),u(50.7),.8,3.15,2),(u(52.),u(55.7),.8,3.15,4)]
    with edge(b,p,q_) as L:
        plain(b,0,L,.1,HZ,0,'qf2_white',[(a,c,d,e) for a,c,d,e,_ in W]);b.box(0,L,-.012,0,0,.1,'qf2_skirt','bnew') if 0 else fc(b,0,L,0,.1,-.004,'qf2_skirt')
        for a,c,z0,z1,n in W:
            box=n==5;d=.52 if box else .30;reveal(b,a,c,z0,z1,d+.06,'qf2_white','qf2_white');fc(b,a,c,z0,z1,d+.06,'in_sky');trees(b,a,c,z0,z1,d+.05,a/9.);t=2.42;f=.055
            b.box(a,c,d,d+.045,z1-f,z1,'qf2_frame','tn');b.box(a,c,d,d+.045,z0,z0+f,'qf2_frame','bn');b.box(a,c,d-.01,d+.045,t-.05,t+.05,'qf2_frame','n')
            for i in range(n+1):
                x=a+(c-a)*i/n;g=.05 if 0<i<n else .06;b.box(max(a,x-g),min(c,x+g),d-.005,d+.045,z0+f,t-.05,'qf2_frame','nbt');b.box(max(a,x-g*.7),min(c,x+g*.7),d,d+.045,t+.05,z1-f,'qf2_frame','nbt')
            if box:
                b.box(a,c,d-.012,d+.045,.80,.90,'qf2_frame','n')
                for i in(0,2,4):x=a+(c-a)*(i+.5)/n;b.box(x-.05,x+.05,d-.04,d-.012,.88,.91,'qf2_alu')
            else:
                for i in range(1,n):x=a+(c-a)*i/n;b.box(x-.085,x+.085,d+.01,d+.045,z0+f,t-.05,'qf2_frame','nbt')
                for i in range(n):x0=a+(c-a)*i/n+.05;x1=a+(c-a)*(i+1)/n-.05;b.box(x0,x1,d+.005,d+.045,z0+f,z0+f+.05,'qf2_frame','nb');b.box(x0,x1,d+.005,d+.045,t-.10,t-.05,'qf2_frame','nt')
            R.window([pq(p,q_,x,d-.03,z) for x,z in((a,z0),(c,z0),(c,z1),(a,z1))])
        b.box(u(42.55),u(43.25),-.06,0,2.62,3.2,'qf2_frame','n');sign(b,u(42.9),2.91,.68,.56,-.064,'clock')
        for y in(34.4,41.85,49.35):b.box(u(y)-C,u(y)+C,-.58,0,.1,HZ,'qf2_white','btn');b.box(u(y)-C-.01,u(y)+C+.01,-.59,0,0,.1,'qf2_skirt','btn')
        for y in(33.98,42.3,48.92):b.tube((u(y),-.03,.1),(u(y),-.03,3.9),.014,'qf2_pipew',6)
def wall(b,p,q_,m='qf2_white',ops=(),dado=False,z1=HZ):
    with edge(b,p,q_) as L:
        if dado:
            plain(b,0,L,1.3,z1,0,m,[o for o in ops if o[2]>=1.3 ]);plain(b,0,L,.1,1.3,0,TILE)
        else:plain(b,0,L,.1,z1,0,m,ops)
        fc(b,0,L,0,.1,-.004,'qf2_skirt')
def door(b,u,wd,h,m='qf2_door',two=False,glass=False,y=0):
    """closed door in the local frame of a wall, a little proud of it"""
    b.box(u-wd/2-.07,u+wd/2+.07,y-.03,y,0,h+.07,'qf2_greyd','bn');fc(b,u-wd/2,u+wd/2,.005,h,y-.034,m)
    if two:b.box(u-.006,u+.006,y-.037,y-.034,.005,h,'qf2_dark','bn')
    for s in((-1,1) if two else (1,)):b.box(u+s*(wd/2-.10 if not two else .10)-.012,u+s*(wd/2-.10 if not two else .10)+.012,y-.085,y-.034,.98,1.12,'qf2_steel','n')
    if glass:
        for s in((-1,1) if two else (0,)):fc(b,u+s*wd/4-.09,u+s*wd/4+.09,1.15,1.85,y-.037,'qf2_dark')
def column(b,x,y):
    b.box(x-C,x+C,y-C,y+C,2.98,HZ,'qf2_white','tb');b.box(x-C-.012,x+C+.012,y-C-.012,y+C+.012,.10,2.98,'qf2_yellow','b');b.box(x-C-.02,x+C+.02,y-C-.02,y+C+.02,0,.10,'qf2_plinth','b')
    for i in(-1,1):
        for j in(-1,1):b.box(x+i*(C+.008)-.009,x+i*(C+.008)+.009,y+j*(C+.008)-.009,y+j*(C+.008)+.009,.10,2.985,'qf2_alu','b')
def counter(b,u0,u1,mid=True,price=True,ends=(1,1),cap='ew'):
    """one serving window in the local frame of its wall: steel front, tray shelf, lit glass case, lintel, glass [01 05 08 10]"""
    a,c=u0+.05*ends[0],u1-.05*ends[1]
    b.box(u0,u1,.02,.04,.10,.80,STEEL,'bnew');b.box(u0,u1,.06,.07,0,.10,'qf2_dark','bnew');b.box((u0+u1)/2-.004,(u0+u1)/2+.004,.015,.02,.10,.80,'qf2_steeld','nbt')
    b.box(u0,u1,-.34,.02,.80,.84,'qf2_steel',cap);b.box(u0,u1,.02,1.02,.84,.90,'qf2_steel','ew')
    for x in(u0+.35,u1-.35):b.face([(x,.02,.60),(x,-.28,.80),(x,.02,.80)],'qf2_steel');b.face([(x,.02,.80),(x,-.28,.80),(x,.02,.60)],'qf2_steel')
    b.face([(a,.06,.90),(c,.06,.90),(c,.20,1.27),(a,.20,1.27)],'in_glass');b.box(a,c,.18,.55,1.27,1.30,'qf2_steel','ew');b.box(a+.1,c-.1,.30,.36,1.245,1.268,'qf2_case','t')
    b.box(u0,u1,.0,.09,1.62,1.76,STEEL,'');b.box(u0,u1,.0,.10,2.88,3.0,'qf2_steel','');b.box(a,c,.03,.05,2.05,2.07,'qf2_steel','');fc(b,a,c,1.76,2.88,.05,'in_glass')
    x=u0+.42;P=[(.24,1.30),(.50,1.30),(.50,1.50),(.42,1.50)];b.face([(x,.24,1.30),(x+.26,.24,1.30),(x+.26,.42,1.50),(x,.42,1.50)],'qf2_steel');b.face([(x,.42,1.50),(x+.26,.42,1.50),(x+.26,.50,1.50),(x,.50,1.50)],'qf2_steel');b.face([(x+.26,.50,1.30),(x,.50,1.30),(x,.50,1.50),(x+.26,.50,1.50)],'qf2_steeld');b.face([(x,y,z) for y,z in P][::-1],'qf2_steeld');b.face([(x+.26,y,z) for y,z in P],'qf2_steeld')          # card reader [08]
    b.face([(x+.05,.283,1.355),(x+.21,.283,1.355),(x+.21,.375,1.457),(x+.05,.375,1.457)],'qf2_black')
    if mid:b.box((u0+u1)/2-.02,(u0+u1)/2+.02,.02,.07,1.76,2.88,'qf2_steel','bt')
    if price:sign(b,(u0+u1)/2,1.895,c-a-.06,.25,.012,price)
def post(b,u,z0=.0,z1=3.0,y0=-.01,y1=.11,h=.05):b.box(u-h,u+h,y0,y1,z0,z1,STEEL,'b')
def build():
    R=Room(ID,'清芬园二层',spawn=(-3.05,2.05,0,25));P=lambda n,x,y,z=0,r=0:R.put(n,x+OX,y+OY,z,r)
    # ---------------------------------------------------------------- floor and slab
    b=q('floor');uv=lambda p:((p[0]-17.91)/2.4,(p[1]-31.75)/2.4)
    i0=len(b.f);b.fill([(x,y,0) for x,y in FLOOR[::-1]],FL)
    for j in range(i0,len(b.f)):b.uv[j]=[uv((b.v[v][0]-OX,b.v[v][1]-OY)) for v in b.f[j]]
    b.fill([(x,y,HZ) for x,y in HALL],'qf2_ceil')
    b.face([(21.65,37.87,0),(25.,37.87,0),(25.,40.25,0),(21.65,40.25,0)],FL,[uv(p) for p in((21.65,37.87),(25.,37.87),(25.,40.25),(21.65,40.25))])
    b.face([(8.2,23.2,0),(15.97,23.2,0),(15.97,29.95,0),(8.2,29.95,0)],'qf2_lobby');b.box(8.2,15.97,29.93,29.97,0,.004,'qf2_steeld','b')
    R.add(b)
    # ---------------------------------------------------------------- beams, ducts, pipes
    b=q('beams')
    for x,y0,y1 in((7.96,29.95,56.6),(15.76,29.95,65.2),(23.6,28.97,37.87),(28.1,28.97,37.87)):b.box(x-.25,x+.25,y0,y1,3.90,HZ,'qf2_beam','tns')
    for y,x0,x1 in((34.4,.75,34.4),(41.85,.75,18.8),(49.35,.75,18.8),(56.9,8.25,18.8),(64.4,8.25,21.65)):
        X=[x0,*[x for x in(7.96,15.76,23.6,28.1) if x0+.3<x<x1-.3],x1]
        for i,(a,c) in enumerate(zip(X,X[1:])):b.box(a+(.25 if i else 0),c-(.25 if i<len(X)-2 else 0),y-.25,y+.25,3.92,HZ,'qf2_beam','tew')
    for x,y0,y1 in((4.35,29.95,56.6),(11.86,29.95,65.2),(19.7,28.97,40.25),(25.85,28.97,37.87),(31.25,28.97,44.86)):       # lesser beams half way between, seen in [01 06]
        X=[y0,*[y for y in(34.4,41.85,49.35,56.9,64.4) if y0+.3<y<y1-.3 and(x<20 or y<35)],y1]
        for i,(a,c) in enumerate(zip(X,X[1:])):b.box(x-.16,x+.16,a+(.25 if i else 0),c-(.25 if i<len(X)-2 else 0),4.05,HZ,'qf2_beam','tns')
    R.add(b);b=q('ducts');D='qf2_duct';z0,z1=3.50,3.86
    def duct(x0,x1,y0,y1,sk='',a=z0,c=z1):
        b.box(x0,x1,y0,y1,a,c,D,sk);L=max(x1-x0,y1-y0);n=max(1,round(L/1.3))
        for i in range(1,n):
            t=i/n
            if x1-x0>y1-y0:X=x0+(x1-x0)*t;b.box(X-.02,X+.02,y0-.008,y1+.008,a-.008,c+.008,D);
            else:Y=y0+(y1-y0)*t;b.box(x0-.008,x1+.008,Y-.02,Y+.02,a-.008,c+.008,D)
    duct(12.35,13.05,33.35,62.5,'s');duct(14.05,32.4,31.70,32.40,'w')
    ar=lambda r,k:(14.05-r*math.cos(math.pi/2*k/12),33.40-r*math.sin(math.pi/2*k/12))                                  # the round bend before the counter corner [03 04]
    b.box(12.35,13.05,33.34,33.40,z0+.002,z1-.002,D,'s')
    for k in range(12):
        A,Bb,Cc,E_=ar(1.70,k),ar(1.70,k+1),ar(1.0,k+1),ar(1.0,k);b.face([(*A,z0),(*Bb,z0),(*Bb,z1),(*A,z1)],D,None,True);b.face([(*Cc,z0),(*E_,z0),(*E_,z1),(*Cc,z1)],D,None,True);b.face([(*E_,z0),(*Cc,z0),(*Bb,z0),(*A,z0)],D);b.face([(*A,z1),(*Bb,z1),(*Cc,z1),(*E_,z1)],D)
    duct(13.05,18.0,39.75,40.4,'w');duct(2.95,11.35,39.7,40.35,'w');duct(2.2,2.95,31.0,55.6);duct(13.05,17.6,54.7,55.4,'w');duct(2.95,11.0,53.0,53.7,'w')
    for x,y in((14.9,32.05),(19.3,32.05),(23.2,32.05),(27.,32.05),(30.5,32.05),(12.70,36.),(12.70,41.4),(12.70,45.),(12.70,48.6),(12.70,52.3),(12.70,58.4),(17.2,40.07),(6.,40.02),(10.6,40.02),(2.58,34.),(2.58,42.),(2.58,46.),(2.58,50.),(16.6,55.05),(7.,53.35)):
        b.box(x-.26,x+.26,y-.26,y+.26,z0-.035,z0,'qf2_tray','bt');b.face([(x-.26,y-.26,z0-.035),(x-.26,y+.26,z0-.035),(x+.26,y+.26,z0-.035),(x+.26,y-.26,z0-.035)],S+'grille',UV)
    R.add(b);b=q('pipes')
    def rods(pts,z):
        for x,y in pts:b.box(x-.005,x+.005,y-.005,y+.005,z,HZ,'qf2_pipe','tb')
    def run(x0,y0,x1,y1,z,r,m='qf2_pipe',st=2.6,seg=6):
        pipe(b,[(x0,y0,z),(x1,y1,z)],r,m,seg);L=math.hypot(x1-x0,y1-y0);n=max(1,int(L/st));rods([(x0+(x1-x0)*(i+.5)/n,y0+(y1-y0)*(i+.5)/n) for i in range(n)],z)
    # the thick one with red couplings, north-south in front of the column line [01 03]
    run(14.2,29.95,14.2,65.2,3.10,.057,'qf2_pipe',3.,10)
    for k in range(15):y=30.9+2.35*k;pipe(b,[(14.2,y-.035,3.10),(14.2,y+.035,3.10)],.072,'qf2_redpipe',10)
    for y,x1 in((30.75,34.4),(34.95,34.4),(38.05,21.65),(42.3,18.8),(45.9,18.8),(48.5,18.8),(52.2,18.8),(55.6,18.8),(58.9,21.65),(62.9,21.65)):run(.75 if y<56.6 else 8.25,y,x1,y,3.18,.024)
    for y in(33.2,36.1,40.4,44.6,47.6,51.4,57.6):run(.75 if y<56.6 else 8.25,y,34.4 if y<37 else 18.8,y,3.36,.017)
    for x,y1 in((1.75,56.6),(4.6,56.6),(6.6,56.6),(17.5,68.0)):run(x,29.95 if x<16 else 28.97,x,y1,3.27,.026,'qf2_pipew')
    for x in(20.4,22.6,25.2,29.6,32.9):run(x,28.97,x,40.25 if x<21.6 else 37.87 if x<28.4 else 44.86,3.27,.026,'qf2_pipew')
    # thick grey pipe across the way into the east part, a bend off it towards the lamp line [02]
    G=.055;run(19.78,28.97,19.78,40.25,3.43,G,'qf2_unit',2.6,10);pipe(b,[(19.78,33.75,3.43),(19.80,33.25,3.42),(19.93,32.90,3.41),(20.18,32.68,3.40),(20.6,32.62,3.40),(34.4,32.62,3.40)],G,'qf2_unit',10);rods([(x,32.62) for x in(21.9,25.0,28.8,32.2)],3.40)
    pipe(b,[(19.78,33.99,3.43),(19.78,34.09,3.43)],.066,'qf2_pipe',10);pipe(b,[(20.62,32.62,3.40),(20.72,32.62,3.40)],.066,'qf2_pipe',10)
    run(26.4,28.97,26.4,37.87,3.10,.05,'qf2_pipew',2.6,8);run(15.97,29.6,34.4,29.6,3.3,.022)                                       # white one across [06]
    for y in(32.9,35.6,37.4,39.0,41.1,43.0,44.2,46.4,47.9,50.2,53.8,55.2):run(.75,y,18.8 if y>40.3 else 34.4 if y<37.8 else 21.65,y,3.62 if int(y*10)%3 else 3.44,.013,'qf2_pipe',3.1,5)
    for x in(3.4,5.6,8.7,9.9,10.9,15.0,16.7,18.2):run(x,29.95 if x<15.9 else 28.97,x,56.6 if x<8.2 else 65.2 if x<15.4 else 65.2+(x-15.4)*1.35,3.40,.015,'qf2_pipe',3.3,5)
    for k in range(26):x,y=1.8+(k*5.37)%16.4,31.+(k*3.91)%24.5;b.box(x-.02,x+.02,y-.02,y+.02,3.47,HZ,'qf2_pipe','t');b.box(x+.58,x+.62,y-.02,y+.02,3.47,HZ,'qf2_pipe','t');b.box(x-.02,x+.62,y-.02,y+.02,3.43,3.47,'qf2_pipe','')          # hangers of two rods and a bar [05]
    # sprinkler mains and the two red drops beside the south-east columns [02 03 06]
    pipe(b,[(.75,33.62,3.72),(14.75,33.62,3.72),(15.0,33.75,3.70),(15.44,34.12,3.62)],.05,'qf2_redpipe',8);rods([(x,33.62) for x in(3.5,6.4,9.6,12.6)],3.72)
    pipe(b,[(24.06,33.98,0.),(24.06,33.98,3.62),(24.06,33.93,3.70),(24.06,33.85,3.72),(24.06,32.45,3.72)],.052,'qf2_redpipe',10);pipe(b,[(27.68,35.02,0.),(27.68,35.02,3.22),(27.68,35.07,3.30),(27.68,35.15,3.32),(27.68,37.7,3.32)],.052,'qf2_redpipe',10)
    for x,y in((24.06,33.98),(27.68,35.02)):
        for z in(1.18,2.2):pipe(b,[(x,y,z),(x,y,z+.07)],.062,'qf2_redpipe',10)
        b.box(x-.10,x-.04,y-.02,y+.02,1.55,1.80,'qf2_red')
    pipe(b,[(34.2,33.92,.0),(34.2,33.92,3.25),(34.2,33.80,3.34),(34.2,31.6,3.34)],.06,'qf2_black',8);pipe(b,[(34.3,33.55,.1),(34.3,33.55,3.6)],.014,'qf2_pipew',6)
    for x,y in((23.94,34.76),(28.05,34.05)):pipe(b,[(x,y-.0,.1),(x,y,3.9)],.013,'qf2_pipew',6)
    # ---------------------------------------------------------------- battens in long lines [01 02 03], every line hung from a white trunking
    def line(y,x0,x1,z=3.10):
        first,pt,ln=(9.6,3.15,1.4) if y<33 else (11.45,2.8,1.2)
        b.box(x0,x1,y-.032,y+.032,z,z+.055,'qf2_tray','');n=int((x1-x0)/2.4);rods([(x0+(x1-x0)*(i+.5)/n,y) for i in range(n)],z+.055);x=first
        while x-pt>x0-.2:x-=pt
        L=[]
        while x+ln<x1+.1:
            b.box(x,x+ln,y-.055,y+.055,z-.03,z,'qf2_tray','b');b.box(x+.03,x+ln-.03,y-.04,y+.04,z-.065,z-.03,'qf2_tube','t');L.append(x+ln/2);x+=pt
        return L
    N=[(32.36,1.2,34.0),(36.65,1.2,34.0),(39.4,1.2,20.9),(43.5,1.2,18.3),(46.95,1.2,18.3),(50.9,1.2,18.3),(54.4,1.2,18.3),(58.2,8.6,18.3),(61.8,8.6,20.6),(40.6,28.8,34.),(43.6,28.8,34.)]
    for y,x0,x1 in N:
        L=line(y,x0,x1)
        for i in range(0,len(L),3):G=L[i:i+3];R.lamp(w(((G[0]+G[-1])/2,y,3.0)),52*len(G),(G[-1]-G[0]+1.3,.14),5900,'area')
    R.add(b)
    # ---------------------------------------------------------------- walls
    b=q('walls');windows(b,R)
    wall(b,(.75,56.6),(8.25,56.6));wall(b,(8.25,56.6),NW_)
    with edge(b,(8.25,56.6),NW_):door(b,4.55,1.4,2.15,'qf2_door',True,True)                                                    # north-west room [P 08]
    wall(b,NW_,(15.4,65.2))
    with edge(b,(15.4,65.2),NE_) as L:                                                                                          # slanting glass front over the outside stair [P, seen far off in 01]
        fc(b,0,L,.12,4.2,.13,'in_sky');[trees(b,L*i/3,L*(i+1)/3,.12,3.999,.12,.3*i) for i in range(3)];fc(b,0,L,4.2,HZ,0,'qf2_white');b.box(0,L,0,.12,0,.12,'qf2_frame','bn')
        for i in range(8):x=(L-.08)*i/7;b.box(x,x+.08,0,.12,.12,4.2,'qf2_frame','nbt')
        for z in(1.05,2.75,4.12):
            for i in range(7):b.box((L-.08)*i/7+.08,(L-.08)*(i+1)/7,.03,.12,z,z+.06,'qf2_frame','new')
        R.window([pq((15.4,65.2),NE_,x,-.05,z) for x,z in((.1,.3),(L-.1,.3),(L-.1,4.1),(.1,4.1))],.8)
    wall(b,NE_,(23.4,64.65));wall(b,(23.4,64.65),(21.65,64.65));wall(b,(21.65,64.65),(21.65,58.45))
    with edge(b,NE_,(23.4,64.65)):door(b,1.6,1.6,2.15,'qf2_greyd',True,True)
    with edge(b,(21.65,64.65),(21.65,58.45)):door(b,3.4,.9,2.1,'qf2_steel')
    wall(b,(21.65,37.87),(28.4,37.87),dado=True);wall(b,(28.4,37.87),(28.4,44.86),dado=True);wall(b,(28.4,44.86),(34.4,44.86),dado=True)
    with edge(b,(28.4,44.86),(34.4,44.86)):door(b,3.,1.5,2.15,'qf2_door',True,True)
    # east wall: slots with a lowered-blind box above them, plain south of the last column [02 06]
    p,q_=(34.4,44.86),(34.4,28.97);u=lambda y:44.86-y;Y=[(34.80,35.70),(36.55,37.45),(38.15,39.05),(39.80,40.70),(41.40,42.30),(43.0,43.9)];W=[(u(c),u(a),.72,3.05) for a,c in Y][::-1]
    with edge(b,p,q_) as L:
        E0=u(34.725);plain(b,0,L,1.3,HZ,0,'qf2_white',[(a,c,1.3001 if 0 else 1.3,e) for a,c,_,e in W] if 0 else []) if 0 else None
        for x0,x1,t in zip([0]+[c for _,c,_,_ in W],[a for a,_,_,_ in W]+[L],range(9)):fc(b,x0,x1,1.3,HZ,0,'qf2_white');fc(b,x0,x1,.1,1.3,0,TILE)
        for a,c,z0_,z1_ in W:
            fc(b,a,c,z1_,HZ,0,'qf2_white');fc(b,a,c,.1,z0_,0,TILE);reveal(b,a,c,z0_,z1_,.43,'qf2_white','qf2_white');fc(b,a,c,z0_,z1_,.43,'in_sky');trees(b,a,c,z0_,z1_,.42,a/7.);b.box(a,a+.05,.36,.42,z0_,z1_,'qf2_tray','bnt');b.box(c-.05,c,.36,.42,z0_,z1_,'qf2_tray','bnt');b.box(a+.05,c-.05,.36,.42,2.2,2.25,'qf2_tray','new');b.box(a+.05,c-.05,.36,.42,z0_,z0_+.05,'qf2_tray','bnew')
            R.window([pq(p,q_,x,.02,z) for x,z in((a,z0_),(c,z0_),(c,z1_),(a,z1_))])
        fc(b,0,L,0,.1,-.004,'qf2_skirt');b.box(.3,E0-.02,-.20,-.02,3.03,3.27,'qf2_blue','n')
        for k in range(5):b.box(.25,E0-.02,-.31,0,3.29+.115*k,3.38+.115*k,'qf2_shut','n');b.box(.27,E0-.04,-.27,0,3.38+.115*k,3.405+.115*k,'qf2_dark','nbt')
        b.box(u(34.4)-C,u(34.4)+C,-.40,0,0,HZ,'qf2_white','btn')
    wall(b,(34.4,28.97),(15.97,28.97),dado=True);wall(b,(15.97,28.97),(15.97,29.95));wall(b,(8.2,29.95),(.75,29.95))
    with edge(b,(8.2,29.95),(.75,29.95)):door(b,1.15,1.1,2.1,'qf2_door',True,True)                                              # stair in the south-west corner [P]
    # south: glass wall with two double doors [P], details as on the floor below [in_qingfen_f1/01]
    with edge(b,(15.97,29.95),(8.2,29.95)) as L:
        fc(b,0,L,2.95,HZ,0,'qf2_white');b.box(0,L,-.02,.08,2.87,2.95,'qf2_tray','')
        for x in(.04,2.12,3.87,5.62,L-.04):b.box(x-.04,x+.04,-.01,.07,0,2.87,'qf2_tray','bt')
        for a,c in((.08,1.08),(1.09,2.08),(2.16,2.985),(3.0,3.83),(3.91,4.735),(4.75,5.58),(5.66,6.66),(6.67,L-.08)):fc(b,a,c,.02,2.86,.03,'in_glass');fc(b,a,c,1.02,1.14,.024,'qf2_yellow')
        for x in(2.93,3.05,4.68,4.80):b.box(x-.012,x+.012,-.05,-.026,.75,1.65,'qf2_steel','');[b.box(x-.012,x+.012,-.026,.03,z,z+.024,'qf2_steel','n') for z in(.8,1.576)]
        for a,c in((2.16,2.985),(3.0,3.83),(3.91,4.735),(4.75,5.58)):b.box(a,c,.015,.045,.0,.07,'qf2_steel','b')
    # lobby outside the glass, only seen through it; plain white as the atrium behind (not seen in any photo)
    wall(b,(15.97,29.95),(15.97,23.2),z1=2.95);wall(b,(15.97,23.2),(8.2,23.2),z1=2.95);wall(b,(8.2,23.2),(8.2,29.95),z1=2.95);b.face([(8.2,23.2,2.95),(8.2,29.95,2.95),(15.97,29.95,2.95),(15.97,23.2,2.95)],'qf2_white')
    for x in(9.8,12.05,14.3):
        for y in(25.4,28.2):b.box(x-.09,x+.09,y-.09,y+.09,2.935,2.95,'qf2_down','t')
    R.lamp(w((12.05,26.6,2.9)),130,(5.,3.),4000,'area')
    R.add(b)
    b=q('columns')
    for x,y in COLS:column(b,x,y)
    for x,y in((7.96,34.4),(15.76,49.35)):b.box(x-C-.03,x-C-.012,y-.13,y+.13,1.45,1.80,'qf2_blues','e')
    b.box(15.43,16.62,33.70,33.71,.02,3.25,'in_glass','bt');b.box(15.43,16.62,33.69,33.72,0,.02,'qf2_steel','b')                # glass before the bamboo of the corner column [03 04]
    with edge(b,(16.0,33.68),(16.45,33.68)):sign(b,.22,2.05,.40,.28,0,'note')
    R.add(b)
    # ---------------------------------------------------------------- serving ring: ten windows 1.82 m wide, end returns, set-back window for hot-pot meat and roast duck
    b=q('counter')
    with edge(b,(18.8,58.45),(18.8,40.25)) as L:
        n=10;s=L/n;fc(b,0,L,3.0,HZ,0,'qf2_white')
        for k in range(n):counter(b,s*k,s*(k+1),n-k==1,'price1' if n-k in(1,6,9) else 'price',cap='ew' if 0<k<n-1 else 'e' if k==0 else 'w')
        for k in range(n+1):post(b,min(max(s*k,.05),L-.05),.84)
        for k in range(n):sign(b,s*(k+.5),2.36,.30,.30,.012,f'n{n-k}')
    for p,q_ in(((18.8,40.25),(21.65,40.25)),((21.65,58.45),(18.8,58.45))):
        with edge(b,p,q_) as L:
            fc(b,0,L,3.0,HZ,0,'qf2_white');b.box(0,L,.0,.05,.08,1.20,STEEL,'bnew');fc(b,0,L,0,.08,.01,'qf2_dark');b.box(0,L,-.005,.09,1.20,1.30,'qf2_steel','ew');b.box(0,L,0,.10,2.88,3.0,'qf2_steel','ew');fc(b,0,L,1.30,2.88,.05,'in_glass')
            for x in(.05,L*.56,L-.05):post(b,x)
    with edge(b,(21.65,40.25),(21.65,37.87)) as L:
        fc(b,0,L,3.0,HZ,0,'qf2_white');fc(b,2.20,L,.1,3.0,0,'qf2_white');fc(b,2.20,L,0,.1,-.004,'qf2_skirt');counter(b,0,2.20,True,False,cap='w');post(b,.05);post(b,2.15)
        sign(b,.60,2.32,.78,.40,.012,'shuan');sign(b,1.68,2.32,.78,.40,.012,'kao');fc(b,1.30,1.66,1.775,2.02,.012,S+'price',[(0,0),(.2105,0),(.2105,1),(0,1)])
    R.add(b)
    b=q('kitchen');K=TILE;zc=2.99
    b.face([(18.8,40.25,zc),(18.8,58.45,zc),(21.65,58.45,zc),(21.65,40.25,zc)],STRIP,[(40.25,18.8),(58.45,18.8),(58.45,21.65),(40.25,21.65)])
    with edge(b,(21.65,58.45),(21.65,40.25)) as L:                                                                              # tiled back wall with cream doors [08 10 11]
        u=lambda y:58.45-y;D2=[(u(56.3),u(55.2),0,2.1),(u(46.6),u(45.5),0,2.1)];z=0
        for a,c in((0,D2[0][0]),(D2[0][1],D2[1][0]),(D2[1][1],L)):fc(b,a,c,.0,zc,0,K)
        for a,c,_,h in D2:fc(b,a,c,h,zc,0,K);fc(b,a,c,0,h,1.0,'qf2_greyd');reveal(b,a,c,0,h,1.0,'qf2_white',FL)
        for a in(D2[0][0],D2[1][0]):                                                                                             # leaves stand open against the wall
            b.box(a-1.02,a-.02,-.06,-.015,.02,2.08,'qf2_door','b');fc(b,a-.60,a-.42,1.05,1.80,-.063,'qf2_shut')
        b.box(u(41.9),u(41.65),-.08,0,1.35,1.60,'qf2_greyd','n');b.tube((u(41.6),-.02,1.6),(u(41.6),-.02,2.95),.016,'qf2_dark',6)
        for a,c in((u(54.),u(50.9)),(u(50.7),u(49.2)),(u(45.2),u(41.0))):
            b.box(a,c,-.62,-.02,.82,.86,'qf2_steel','');b.box(a,c,-.58,-.02,.12,.82,'qf2_steeld','bt');b.box(a,c,-.34,-.02,1.42,1.45,'qf2_steel','')
    for y in(42.4,46.6,50.8,55.):b.box(20.35,20.47,y-.7,y+.7,zc-.06,zc-.001,'qf2_tube','t');R.lamp(w((20.4,y,2.88)),50,(.15,1.6),4800,'area')
    b.box(18.84,19.0,40.35,58.35,zc-.02,zc-.001,'qf2_steel','t') if 0 else None
    b.box(20.95,21.63,56.45,58.3,.12,1.95,'qf2_steeld','b');b.box(20.94,20.95,57.37,57.385,.14,1.93,'qf2_dark','bte')                 # tall steel cabinet, box under the ceiling [08]
    for y in(57.25,57.5):b.box(20.90,20.95,y-.012,y+.012,1.0,1.25,'qf2_steel','')
    b.box(21.05,21.63,44.75,45.25,2.62,zc,'qf2_door','t')
    # room behind the set-back window
    b.face([(21.65,37.87,zc),(21.65,40.25,zc),(25.,40.25,zc),(25.,37.87,zc)],STRIP)
    for p,q_ in(((21.65,40.25),(25.,40.25)),((25.,40.25),(25.,37.87)),((25.,37.95),(21.65,37.95))):
        with edge(b,p,q_) as L:fc(b,0,L,0,zc,0,K)
    b.box(24.2,24.98,38.2,40.1,.1,1.0,'qf2_steeld','b');b.box(23.7,24.98,38.0,39.75,1.55,2.40,'qf2_hood','');b.box(23.75,24.98,38.0,39.75,2.40,2.80,'qf2_oven','b');b.box(23.0,23.1,38.4,39.8,zc-.06,zc-.001,'qf2_tube','t');R.lamp(w((22.9,39.3,2.88)),45,(.15,1.4),4600,'area')
    R.add(b)
    # ---------------------------------------------------------------- hanging signs, exit signs, floor marks
    b=q('signs')
    def hangs(x,y,a,n,z=2.80,W=1.5,h=.40):
        """board across the walking direction; its front looks to -y before turning by a"""
        b.at(x,y,0,a);b.box(-W/2,W/2,-.03,.03,z-h/2,z+h/2,'qf2_tray','sn');sign(b,0,z,W,h,-.03,n);b.face([(W/2,.03,z-h/2),(-W/2,.03,z-h/2),(-W/2,.03,z+h/2),(W/2,.03,z+h/2)],S+n,UV)
        for e in(-.6,.6):b.box(e-.005,e+.005,-.005,.005,z+h/2,HZ,'qf2_pipe','tb')
        b.pop()
    hangs(21.9,34.45,-90,'dining');hangs(18.25,42.35,0,'pickup',W=1.3,h=.35);hangs(17.3,58.,0,'dining',W=1.3,h=.35);hangs(17.9,51.,0,'pickup',W=1.3,h=.35)
    def exits(x,y,a,z=2.88):
        b.at(x,y,0,a);b.box(-.19,.19,-.025,.025,z-.085,z+.085,'qf2_dark','sn')
        for s in(1,-1):
            P=lambda e:[(-.18*s,-.0255*s-e*s,z-.078),(.18*s,-.0255*s-e*s,z-.078),(.18*s,-.0255*s-e*s,z+.078),(-.18*s,-.0255*s-e*s,z+.078)];b.face(P(0),'qf2_exitg');b.face(P(.004),S+'exit',UV)
        b.box(-.004,.004,-.004,.004,z+.085,HZ,'qf2_pipe','tb');b.pop()
    exits(17.0,37.3,-20);exits(30.5,31.75,-90,3.0);exits(17.3,47.6,0);exits(9.1,31.0,180);exits(9.1,53.2,0);exits(4.4,46.3,-90)
    with edge(b,(.75,29.95),(.75,56.6)):                                                                                         # low exit sign by the window [07]
        b.box(19.10,19.44,-.03,0,.42,.58,'qf2_dark','sn');fc(b,19.105,19.435,.425,.575,-.031,'qf2_exitg');fc(b,19.105,19.435,.425,.575,-.035,S+'exit',UV)
    b.face([(18.50,32.63,.004),(18.50,32.11,.004),(19.28,32.11,.004),(19.28,32.63,.004)],S+'arrow',UV)
    for x in(17.25,18.0):                                                                                                         # yellow and black tape along the queue [08]
        for k in range(12):y=40.9+1.45*k;b.face([(x+.03,y,.004),(x+.03,y+.62,.004),(x-.03,y+.62,.004),(x-.03,y,.004)],S+'tape',UV)
    R.add(b)
    # ---------------------------------------------------------------- strings of little flags [07 08]
    b=q('strings')
    for a,c,sg in(((5.9,41.95,3.05),(5.5,48.2,3.05),.42),((6.0,48.4,3.05),(5.4,55.8,3.05),.42),((15.6,45.6,3.02),(18.7,44.0,2.98),.34),((15.6,49.6,3.02),(18.7,47.4,2.98),.34),((15.6,50.2,3.02),(18.7,52.2,2.98),.34)):
        L=math.dist(a,c);n=int(L/.285);f=lambda t:(a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t,a[2]+(c[2]-a[2])*t-4*sg*t*(1-t));an=math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]));pipe(b,[f(i/12) for i in range(13)],.003,'qf2_red',3)
        for i in range(n):P('flag',*f((i+.5)/n),an)
    R.add(b)
    # ---------------------------------------------------------------- tables: rows and pitch from the solved photos, four to a bay north-south
    YS=[32.75,34.5,36.25]+[32.425+1.875*k for k in range(3,13)];near=lambda x,y,cx,cy:abs(x-cx)<1.30 and abs(y-cy)<.98
    ok=lambda x,y:not any(near(x,y,*c) for c in COLS)
    for x in(3.18,4.90,6.62,8.34):   # the way in from the doors stays free [03]
        for y in YS:
            if ok(x,y) and not(x>6 and y<34):P('set4',x,y)
    for y in YS[:2]:P('set4',10.72,y)
    for x in(12.45,14.20,15.95):
        for y in YS+[56.8,58.675,60.55]:
            if ok(x,y):P('set4',x,y)
    for x in[21.7+1.7*k for k in range(7)]:
        for y in(29.66,31.36,33.42,35.36,37.20):P('set4',x,y)
    for x in(30.3,32.0):
        for y in(39.5,41.4):P('set4',x,y)
    # ---------------------------------------------------------------- the rest
    for x,y in((4.4,34.3),(4.4,41.2),(4.4,48.6),(4.4,55.2),(11.5,34.3),(11.8,41.05),(11.6,48.6),(11.6,56.),(11.6,61.4),(17.1,35.6),(20.1,31.05),(27.5,31.05),(32.7,31.05),(27.,35.0),(31.6,38.6),(16.9,58.6)):P('cass',x,y,3.45)
    P('bamboo',15.21,41.85);P('bamboo',14.95,49.35);P('bamboo',15.76,33.90,0,90);P('bamboo',15.21,64.4);P('bamboo',7.40,49.35)
    P('cabinet',16.235,41.85,0,90);P('cabinet',15.27,49.35,0,-90);P('cabinet',24.45,34.62,0,-90) if 0 else None
    P('dispenser',15.72,35.02,0,90);P('urn',8.75,49.35);P('trolley',16.62,29.42);P('barrier',21.05,37.55);P('barrier',19.45,37.55)
    P('radiator',34.30,31.3,0,90);P('radiator',34.30,29.95,0,90) if 0 else None
    for k in range(10):P('pans',19.19,40.25+1.82*(k+.5),.90,90)
    P('pans',22.06,39.15,.90,90)
    for y in(41.35,44.6,49.7,53.0):P('bowls',21.35,y,.86,90)
    for y in(42.2,43.9,51.6):P('bowls',21.47,y,1.45,90)
    for y in(43.2,49.95,52.2):P('pot',21.32,y,.86,-90)
    for k in range(10):P('plates',19.66,41.35+1.82*k,.90,90)
    P('cctv',15.10,34.75,2.93);P('cctv',15.05,40.9,2.93);P('cctv',30.2,30.2,2.75);P('cctv',18.45,39.8,2.95);P('cctv',9.2,45.9,2.93)
    P('jar',21.12,48.55);P('jar',21.12,47.55+.05) if 0 else P('jar',21.12,47.62,0,40)
    R.exit(-1.72,1.75,.08,.68)
    v=lambda n,x,y,h,t,f,z=1.6:R.view(n,w((x,y,z)),w((x+5*math.sin(math.radians(h)),y+5*math.cos(math.radians(h)),z+5*math.tan(math.radians(t)))),f)
    v('餐厅全景',9.45,35.05,42.,-2.,55);v('烤鸭窗口',9.0,31.0,62.,3.,58);v('黄柱东区',16.3,30.9,78.,-2.,62);v('西窗餐桌',9.2,45.6,-82.,-9.,58);v('取餐区',17.55,38.4,8.,0.,58);v('东区窗边',20.55,36.29,106.,-3.,58)
    return R
