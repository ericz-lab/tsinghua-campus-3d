"""蒙民伟楼 (学生文化活动中心) 多功能厅. Facts: research/in_mmwl_mfh.md; photos and the dimensioned plan 08: ref/in_mmwl_mfh.
Frame: x = plan x (from axis 5) - 10.5, so 0 is the middle of the hall; y from the inner face of the rear wall (axis 1/F) towards the stage; z = level - 3.900. Everything left/right that the plan shows
as a mirror image is built with s=-1 / +1. The cameras of photos 01 and 03 were solved against the plan and the grid of the lamps (about 5 px of 2000 / 3 px of 1000), which gave the ceiling, lamps, ducts, windows and curtains.
The visitor enters by the left double door (M1521-2), goes up seven steps and stands where photo 01 was taken."""
from inkit import *
import random
I='in_mmwl_mfh_';STG,VIN,BRD,PAN,BEE,NOS,VEL=[I+n for n in('stage','vinyl','board','panel','beech','nose','velvet')]
kit.SIZE.update({STG:2.4,VIN:2.16,BRD:2.4,PAN:2.0,BEE:.9,NOS:.08,VEL:1.0})
PLAIN.update({'mf_red':((.50,.026,.012),.8,0),'mf_red2':((.60,.036,.014),.8,0),'mf_lip':((.66,.47,.22),.4,0),'mf_ply':((.40,.40,.34),.42,0),'mf_blk':((.016,.016,.017),.5,0),'mf_brk':((.022,.022,.024),.38,0),'mf_ceil':((.032,.033,.032),.85,0),'mf_slab':((.012,.012,.012),.9,0),
 'mf_duct':((.036,.037,.036),.78,0),'mf_spot':((.020,.020,.021),.62,0),'mf_gird':((.17,.18,.185),.7,0),'mf_pil':((.21,.205,.20),.6,0),'mf_pipe':((.34,.33,.30),.35,.7),'mf_ring':((.055,.055,.055),.42,.4),'mf_rise':((.018,.016,.015),.6,0),'mf_louv':((.045,.046,.046),.5,0),'mf_white':((.70,.70,.68),.45,0),'mf_spk':((.17,.18,.19),.6,0),'mf_grille':((.018,.018,.018),.6,0),
 'mf_star':((.0018,.002,.0035),.92,0),'mf_drape':((.010,.010,.011),.95,0),'mf_door':((.42,.31,.18),.45,0),'mf_frame':((.52,.41,.28),.45,0),'mf_ctrl':((.62,.52,.38),.7,0),'mf_wf':((.03,.03,.03),.4,.2),'mf_tape':((.62,.62,.58),.7,0),'mf_grn':((.0,.16,.07),.5,0),'mf_rad':((.020,.021,.023),.45,.2),'mf_met':((.30,.30,.30),.35,.8),'mf_lens':((.10,.10,.11),.2,0),'mf_grey':((.20,.20,.20),.5,0),'mf_can':((.50,.49,.47),.32,.35)})
EMIT.update({'mf_lamp':((1,.94,.84),12.),'mf_warm':((1,.70,.36),9.),'mf_foh':((1,.90,.74),10.),'mf_led':((.50,.70,1),9.),'mf_st':((.62,.78,1),7.),'mf_tube':((1,.93,.80),6.),'mf_exit':((.35,1,.6),1.6),'mf_exit2':((.0,.16,.055),1.)})
S1,S2=-1,1
W0,W1=10.43,9.87                  # wall line and front of the saw teeth / column boxes (half widths)
AX,ST0,ST1=6.70,7.85,9.42         # aisle side of the side blocks, inner and outer side of the entrance stairs
YR=.49                            # rear wall
E=[None,6.97,5.97,5.09,4.27,3.24,2.41,1.54]      # nosing of level k (rise .24) in the middle block
LAND=4*.24;YL=2.67                # landing, head of the stairs
ZL=3.07;ZP=5.60;ZB=6.65;ZS=7.35   # lintel of the entrances, top of the panels, soffit of the beams, slab
SIDE=[None,((9.87,8.08),(AX,7.25)),((10.20,7.18),(AX,6.25)),((10.00,6.26),(AX,5.40)),((10.25,5.46),(AX,4.55))]      # slanted edges beside the aisles
def F(b,pts,m,n,uv=None,smooth=False):
    p=[V(q) for q in pts];c=V((0,0,0))
    for i in range(len(p)):c+=p[i].cross(p[(i+1)%len(p)])
    if c.dot(V(n))<0:pts=pts[::-1];uv=uv[::-1] if uv else None
    b.face(pts,m,uv,smooth)
def FI(b,pts,m,n,holes=()):
    p=[V(q) for q in pts];c=V((0,0,0))
    for i in range(len(p)):c+=p[i].cross(p[(i+1)%len(p)])
    b.fill(pts[::-1] if c.dot(V(n))<0 else pts,m,holes)
def FZ(b,poly,z,m,n,holes=()):FI(b,[(*p,z) for p in poly],m,(0,0,n),[[(*p,z) for p in h] for h in holes])
def WY(b,y,x0,x1,z0,z1,m,n,holes=()):FI(b,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,(0,n,0),[[(a,y,e),(c,y,e),(c,y,g),(a,y,g)] for a,c,e,g in holes])
def WX(b,x,y0,y1,z0,z1,m,n):F(b,[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)],m,(n,0,0))
def wallrun(b,P,z0,z1,m,side):
    """upright faces along a line in plan; side = +1: seen from the left of travel"""
    for p,q in zip(P,P[1:]):
        if math.dist(p,q)>1e-4:d=(q[0]-p[0],q[1]-p[1]);F(b,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)],m,(-d[1]*side,d[0]*side,0))
def R4(x0,x1,y0,y1):return[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def toothwall(s):
    """side wall in plan from the rear corner to the stage (x,y), half widths; the plan is a mirror image up to y=12.7"""
    P=[(ST1,2.62),(W1,2.62),(W1,3.17),(W0,3.17),(W1,5.12),(W0,5.12),(W1,6.65),(W0,6.65),(W1,8.06),(W1,9.26),(W0,9.26),(W1,11.13),(W0,11.13),(W1,12.70)]
    P+=[(W0+.06,12.70),(W0+.06,14.75)] if s<0 else[(W0,12.70),(W1,14.11),(W1,14.75)]
    return[(x*s,y) for x,y in P]
def wallx(y):
    """half width of the hall between the teeth at y"""
    P=[(-abs(x),v) for x,v in toothwall(1)]
    for p,q in zip(P,P[1:]):
        if q[1]>p[1] and p[1]<=y<=q[1]:t=(y-p[1])/(q[1]-p[1]);return -(p[0]+(q[0]-p[0])*t)
    return W0
def between(ya,yb):
    """corners of the wall between ya>yb, half widths"""
    P=[(abs(x),v) for x,v in toothwall(1)];return[p for p in P[::-1] if yb+1e-3<p[1]<ya-1e-3 and p[0]!=ST1]
def front(k):
    """front edge of level k from the left wall to the right wall"""
    y=E[k]
    if k<=4:
        a,c=SIDE[k];e=5.51 if k in(1,2,3) else AX;ya=c[1] if k<4 else y
        L=[(-a[0],a[1]),(-AX,c[1])]+([(-e,ya),(-e,y)] if k<4 else [(-AX,y)]);return L+[(-x,v) for x,v in L[::-1]]
    return[(-ST0,y),(ST0,y)]
def nose(b,P,z,w=.066):b.sweep(P,[(w,.004),(-.008,.004),(-.008,-.034)],NOS,z=z)
def folds(b,path,z0,z1,m,amp=.05,per=.17,seed=1,n=(0,-1,0),flare=0,dx=.034):
    """cloth hanging in folds along a line in plan"""
    r=random.Random(seed);L=[0]
    for p,q in zip(path,path[1:]):L.append(L[-1]+math.dist(p,q))
    N=max(4,int(L[-1]/dx));ph=[r.uniform(0,6.3) for _ in range(3)];X=[]
    for i in range(N+1):
        t=L[-1]*i/N;k=max(j for j in range(len(path)-1) if L[j]<=t+1e-9);u=(t-L[k])/(L[k+1]-L[k]);p,q=path[k],path[k+1];d=V((q[0]-p[0],q[1]-p[1],0)).normalized();nn=V((-d.y,d.x,0));o=amp*(math.sin(t/per*6.283+ph[0]+1.3*math.sin(t*1.9+ph[1]))*.75+.35*math.sin(t/per*2.9+ph[2]));X.append((V((p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u,0)),nn*o,t))
    zs=[z0,z0+(z1-z0)*.5,z1] if flare else[z0,z1]
    for (p,o,t),(q,w,u) in zip(X,X[1:]):
        for a,c in zip(zs,zs[1:]):
            f=lambda z:1+flare*(1-(z-z0)/(z1-z0));k=kit.SIZE.get(m,1);uv=[(t/k,a/k),(u/k,a/k),(u/k,c/k),(t/k,c/k)];A=[(*(p+o*f(a)).xy,a),(*(q+w*f(a)).xy,a),(*(q+w*f(c)).xy,c),(*(p+o*f(c)).xy,c)]
            F(b,A,m,n(p) if callable(n) else n,uv,True)
def disc(b,x,y,z,r,m,n=14,dn=True):
    p=[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)];b.face(p[::-1] if dn else p,m)
def bar(b,p,q,r,m='mf_pipe',n=8):b.tube(p,q,r,m,n)
def frm(b,p,q,h,r=.014,m='mf_pipe',rungs=1,vert=0):
    """upright pipe frame between two points in plan (p,q with z) of height h"""
    p,q=V(p),V(q);u=V((0,0,h));bar(b,p,p+u,r,m,6);bar(b,q,q+u,r,m,6)
    for i in range(rungs+2):bar(b,p+u*i/(rungs+1),q+u*i/(rungs+1),r,m,6)
# ---------------------------------------------------------------- furniture
def bracket(b,x):
    """black stand between two seats: foot plate, leg, hinge"""
    K='mf_brk';b.box(x-.024,x+.024,-.105,.045,.28,.44,K);b.box(x-.018,x+.018,-.140,-.04,.44,.745,K,'b')
    b.push(Matrix.Translation((x-.03,.010,.36))@Matrix.Rotation(math.pi/2,4,'Y'));b.cyl(.046,0,.06,K,seg=12);b.pop();b.push(Matrix.Translation((x,.045,.54))@Matrix.Rotation(-math.pi/2,4,'X'));b.cyl(.012,0,.006,'mf_met',seg=6);b.pop()
def seat():
    """tip-up seat .55 wide, closed, looking to +y; the bracket on its -x side"""
    b=B('seat');bracket(b,-.275);w=.243
    pr=lambda P,x0,x1,m,sm=False:prof(b,P,x0,x1,m,sm)
    # ply shell of the back, slightly leaning, seen from behind; beech rail on top
    pr([(-.092,.25),(-.170,.790),(-.153,.793),(-.075,.25)],-w,w,'mf_ply')
    pr([(-.176,.785),(-.184,.806),(-.172,.820),(-.146,.820),(-.138,.806),(-.150,.785)],-w,w,'mf_lip')
    pr([(-.074,.30),(-.082,.42),(-.150,.780),(-.118,.785),(-.075,.755),(-.018,.37)],-w+.012,w-.012,'mf_red')                              # cushion of the back
    pr([(-.010,.290),(-.062,.715),(-.060,.738),(-.048,.754),(-.030,.760),(-.012,.755),(.001,.741),(.006,.720),(.036,.40),(.038,.330),(.032,.303),(.014,.288)],-w+.014,w-.014,'mf_red2')              # tipped-up seat
    b.box(-.27,.27,-.055,-.012,.25,.29,'mf_blk')
    return b.build()
def foot():
    """leg under the beam of a row: foot plate with bolts, post"""
    b=B('foot');b.box(-.09,.09,-.13,.05,0,.008,'mf_met','b');b.box(-.035,.035,-.085,-.005,.008,.25,'mf_blk','tb')
    for x in(-.065,.065):
        for y in(-.10,.02):b.box(x-.010,x+.010,y-.010,y+.010,.008,.018,'mf_met','b')
    return b.build()
def prof(b,P,x0,x1,m,sm=False):
    """outline (y,z) drawn out along x, faces outwards"""
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)));P=P if a>0 else P[::-1]
    b.fill([(x1,*p) for p in P],m);b.fill([(x0,*p) for p in P][::-1],m)
    for i in range(len(P)):p,q=P[i],P[(i+1)%len(P)];b.face([(x0,*p),(x0,*q),(x1,*q),(x1,*p)][::-1],m,None,sm)
def seatend():
    b=B('seatend');bracket(b,0);return b.build()
def pendant():
    """work light on a rod, origin at the soffit of the beam"""
    b=B('pendant');K='mf_grey';b.cyl(.045,-.02,0,K,seg=10,cap=False);b.lathe([(.009,-.81),(.009,0)],K,6);b.lathe([(.055,-.99),(.065,-.89),(.060,-.81),(0,-.80)],K,14);b.lathe([(.150,-1.09),(.135,-1.05),(.055,-.99)],K,18);b.lathe([(.125,-1.065),(.143,-1.09),(.150,-1.09)],K,18);disc(b,0,0,-1.068,.128,'mf_lamp',18);return b.build()
def spotbody(b,lit):
    """theatre spot under a bar at the origin, aimed to +y and down"""
    K='mf_spot';b.box(-.02,.02,-.03,.03,-.07,.04,K)
    for x in(-.135,.129):b.box(x,x+.006,-.018,.018,-.26,-.07,K)
    b.box(-.135,.135,-.018,.018,-.076,-.07,K);d=V((0,.86,-.50)).normalized();c=V((0,0,-.25));p,q=c-d*.20,c+d*.20;b.push(Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4());b.lathe([(0,0),(.075,.0),(.105,.05),(.105,.30),(.118,.31),(.118,.40),(.10,.40),(.10,.37)],K,14);b.lathe([(.10,.372),(0,.374)],'mf_foh' if lit else 'mf_lens',14,smooth=False);b.pop()
def spot():b=B('spot');spotbody(b,0);return b.build()
def spotlit():b=B('spotlit');spotbody(b,1);return b.build()
def par():
    """LED can looking down: bright metal housing with a shoulder, seven lenses (photo 01)"""
    b=B('par');K='mf_can';b.box(-.02,.02,-.03,.03,-.07,.03,'mf_brk');b.box(-.165,-.158,-.018,.018,-.24,-.06,'mf_brk');b.box(.158,.165,-.018,.018,-.24,-.06,'mf_brk');b.box(-.165,.165,-.018,.018,-.067,-.06,'mf_brk');b.lathe([(.150,-.36),(.150,-.27),(.143,-.262),(.143,-.245),(.118,-.17),(.095,-.10),(0,-.09)],K,16);b.lathe([(.134,-.340),(.150,-.36)],K,16);disc(b,0,0,-.340,.134,'mf_grille',16)
    for i in range(7):a=i*math.pi/3;r=0 if i==6 else .084;b.lathe([(0,-.382),(.022,-.376),(.036,-.358),(.036,-.340)],'mf_led',10,r*math.cos(a),r*math.sin(a))
    return b.build()
def mover():
    """moving head hanging down"""
    b=B('mover');K='mf_brk';b.box(-.15,.15,-.12,.12,-.12,-.02,K);b.box(-.16,-.10,-.06,.06,-.36,-.12,K);b.box(.10,.16,-.06,.06,-.36,-.12,K);b.push(Matrix.Translation((0,0,-.32))@Matrix.Rotation(math.radians(205),4,'X'));b.lathe([(0,-.13),(.07,-.12),(.095,-.04),(.095,.10),(.080,.13),(.070,.12),(0,.12)],K,14);b.pop();return b.build()
def panel():
    """flat conference light"""
    b=B('panel');b.push(Matrix.Rotation(math.radians(28),4,'X'));b.box(-.33,.33,-.12,.12,-.20,-.13,'mf_grey');b.box(-.30,.30,-.10,.10,-.205,-.20,'mf_white','t');b.pop();b.box(-.02,.02,-.02,.02,-.14,.03,'mf_brk');return b.build()
def radiator():
    """cast-iron radiator 1 m wide against a wall behind it (-y); looks to +y"""
    b=B('radiator');K='mf_rad'
    for i in range(16):
        x=-.47+i*.0627
        for y in(.05,.11,.17):b.box(x-.017,x+.017,y-.016,y+.016,.13,.70,K,'tb')
        b.box(x-.024,x+.024,.03,.19,.70,.745,K);b.box(x-.024,x+.024,.03,.19,.09,.135,K)
    bar(b,(-.75,.11,.72),(-.49,.11,.72),.018,'mf_white',8);bar(b,(-.75,.11,.115),(-.49,.11,.115),.018,'mf_white',8);b.ball(.034,-.60,.11,.72,'mf_white',8);bar(b,(-.75,.11,.02),(-.75,.11,.72),.018,'mf_white',8);return b.build()
def monitor():
    b=B('monitor');P=[(-.21,0),(.20,0),(.17,.17),(-.02,.36),(-.21,.36)];prof(b,P,-.30,.30,'mf_spk');n=V((0,.19,.19)).normalized();c=[(.185,.16),(-.005,.35)];F(b,[(-.27,c[0][0],c[0][1]+.012),(.27,c[0][0],c[0][1]+.012),(.27,c[1][0]+.012,c[1][1]),(-.27,c[1][0]+.012,c[1][1])],'mf_grille',(0,1,1))
    F(b,[(-.20,-.214,.05),(.20,-.214,.05),(.20,-.214,.25),(-.20,-.214,.25)],'mf_blk',(0,-1,0));b.box(-.20,-.12,-.222,-.214,.11,.19,'mf_grey','s');b.box(.13,.18,-.220,-.214,.07,.23,'mf_grey','s');b.box(-.09,.09,-.13,-.09,.3605,.363,'mf_blk','b');return b.build()
def array():
    """two boxes of the line array on their chains, looking to -y; origin at the top hook"""
    b=B('array')
    for x in(-.18,.18):bar(b,(x*.35,0,0),(x,0,-.42),.007,'mf_pipe',5)
    b.box(-.33,.33,-.22,.22,-.47,-.42,'mf_brk')
    for k,(a,z,y) in enumerate(((6,-.70,.0),(16,-1.16,.055))):
        b.push(Matrix.Translation((0,y,z))@Matrix.Rotation(math.radians(a),4,'X'));b.box(-.34,.34,-.24,.24,-.215,.215,'mf_blk','s');b.box(-.34,.34,-.245,-.24,-.215,.215,'mf_spk','n');b.box(-.05,.05,-.248,-.245,-.19,-.17,'mf_grey','n');b.pop()
    return b.build()
def lectern():
    """white lectern of photo 05, the speaker stands at -y... front to -y"""
    b=B('lectern');W='mf_white';b.box(-.30,.30,-.25,.25,0,.05,W,'b');P=[(-.17,.05),(.15,.05),(.19,.98),(-.21,1.08)];prof(b,P,-.24,.24,W);prof(b,[(-.27,1.10),(-.27,1.13),(.25,1.02),(.25,.99)],-.32,.32,W);bar(b,(.1,-.05,1.06),(.1,-.02,1.32),.006,'mf_blk',6);bar(b,(.1,-.02,1.32),(.1,.06,1.40),.011,'mf_blk',6);return b.build()
def table():
    b=B('table');b.box(-.70,.70,-.25,.25,.72,.75,'mf_white')
    for x in(-.62,.62):
        b.box(x-.015,x+.015,-.22,.22,.02,.05,'mf_met');b.box(x-.014,x+.014,-.02,.02,.05,.72,'mf_met','tb')
    return b.build()
ITEMS=dict(seat=seat,seatend=seatend,foot=foot,pendant=pendant,spot=spot,spotlit=spotlit,par=par,mover=mover,panel=panel,radiator=radiator,monitor=monitor,array=array,lectern=lectern,table=table)
# ---------------------------------------------------------------- floor, steps, seats
def row(R,p,q,z,n,back=.17):
    """n seats from p to q (nosing line behind them), looking to the left of travel p->q ... +y"""
    p,q=V((*p,0)),V((*q,0));d=(q-p);u=d.normalized();nn=V((-u.y,u.x,0));nn=nn if nn.y>0 else -nn;w=d.length/n;r=math.degrees(math.atan2(-nn.x,nn.y));k=w/.55
    for i in range(n):c=p+u*w*(i+.5)+nn*back;R.put('seat',c.x,c.y,z,r,.965)
    c=(q if u.x>0 else p)+nn*back;a=V((math.cos(math.radians(r)),math.sin(math.radians(r)),0));e=p+u*w*(n-.5 if u.x>0 else .5)+nn*back+a*.275;R.put('seatend',e.x,e.y,z,r,.965)
    m=max(2,round((d.length-.8)/1.47)+1)
    for i in range(m):c=p+u*(.4+(d.length-.8)*i/(m-1))+nn*back;R.put('foot',c.x,c.y,z,r)
def floor(R):
    b=B('floor')
    # level 0: stage and forestage in one, black boards
    f1=front(1);A=[(-wallx(8.08),8.08)]+[(-x,y) for x,y in between(18.6,8.08)[::-1]];wing=[(-W1,14.70),(-7.40,14.70),(-7.40,14.30),(-6.0,14.30),(-6.0,15.10),(-5.1,18.75)]
    left=[(x,y) for x,y in toothwall(-1) if y>8.08 and y<14.72];right=[(x,y) for x,y in toothwall(1) if y>8.08 and y<14.72]
    FZ(b,f1+right+[(-x,y) for x,y in wing]+[(x,y) for x,y in wing[::-1]]+[(-W0-.06,14.70)]+left[::-1],0,STG,1)
    for k in range(1,8):
        P=front(k);z=k*.24
        if k<4:Q=front(k+1);side=between(P[-1][1],Q[-1][1]);poly=P+side+Q[::-1]+[(-x,y) for x,y in side[::-1]]
        elif k>4:y1=E[k+1] if k<7 else YR;poly=[(-ST0,y1),(ST0,y1),(ST0,P[0][1]),(-ST0,P[0][1])]
        if k==4:
            side=between(P[-1][1],2.63);sd=side+[(ST1,2.62),(ST1,YL),(ST0,YL),(ST0,E[5])];poly=P+sd+[(-x,y) for x,y in sd[::-1]]
        FZ(b,poly,z,VIN,1);wallrun(b,P,z-.24,z,'mf_rise',1)
        if k==1:m=len(P)//2;nose(b,P[:m]+[(-4.38,P[m][1])],z);nose(b,[(5.40,P[m][1])]+P[m:],z)      # none behind the front row (photos 02, 03, 05)
        else:nose(b,P,z)
    # half steps in the aisles
    for s in(-1,1):
        for k,(x0,x1) in{1:(5.51,AX),2:(5.51,AX),3:(5.51,AX),4:(5.69,AX),5:(5.51,AX),6:(5.69,AX),7:(5.51,AX)}.items():
            y=SIDE[k][1][1] if k<4 else E[k];z=k*.24-.12;d=.28;xs=sorted((x0*s,x1*s));FZ(b,R4(*xs,y,y+d),z,VIN,1)
            P=[(xs[0],y),(xs[0],y+d),(xs[1],y+d),(xs[1],y)];wallrun(b,P,z-.12,z,'mf_rise',1);nose(b,P[0:4],z)
        # inner side of the platforms along the entrance stairs, and their open front end
        for k in(5,6,7):y1=E[k+1] if k<7 else YR;WX(b,s*ST0,y1,E[k],0,k*.24,BRD,s)
        # seven steps up from the door
        n=7;t=(YL-1.04)/(n-1);h=LAND/n
        for i in range(n):
            y=1.04+t*i;z=h*(i+1);x0,x1=sorted((s*ST0,s*ST1));WY(b,y,x0,x1,z-h,z,'mf_rise',-1)
            if i<n-1:FZ(b,R4(x0,x1,y,y+t),z,VIN,1)
            b.sweep([(x1,y),(x0,y)],[(.066,.004),(-.008,.004),(-.008,-.034)],NOS,z=z)
        FZ(b,R4(*sorted((s*ST0,s*ST1)),0,1.04),0,VIN,1)
    # little beech plates with the row numbers, about every 1.45 m
    for k in range(8):
        z=k*.24+.004;y=E[k]-.155 if k else E[1]+.52
        for i in range(7 if k%2 else 6):x=(-4.55+i*1.43) if k%2 else (-3.75+i*1.47 if k==0 else -4.02+i*1.43);FZ(b,R4(x-.065,x+.065,y-.045,y+.045),z,BEE,1)
    # white marks and floor boxes on the stage
    for x,y,w,h in((-3.1,11.6,.24,.02),(-3.1,11.72,.24,.02),(3.4,10.9,.24,.02),(3.4,11.02,.24,.02),(0,13.4,.2,.02),(0,13.4,.02,.2),(-5.2,12.4,.3,.02),(5.8,12.9,.3,.02),(1.7,12.9,.02,.16)):FZ(b,R4(x-w/2,x+w/2,y-h/2,y+h/2),.003,'mf_tape',1)
    for x,y in((-2.4,12.1),(3.0,11.6),(5.6,10.2),(-6.4,10.1)):FZ(b,R4(x-.13,x+.13,y-.08,y+.08),.003,'mf_met',1);FZ(b,R4(x-.11,x+.11,y-.06,y+.06),.005,'mf_blk',1)
    R.add(b)
    # ---- seats: middle rows 18 20 20 21 20 21 20 29, two more beside rows 6 and 7
    M={0:(-4.33,5.35,18),1:(-5.38,5.38,20),2:(-5.38,5.38,20),3:(-5.65,5.65,21),4:(-5.38,5.38,20),5:(-5.65,5.65,21),6:(-5.38,5.38,20),7:(-7.80,7.80,29)}      # pitch .538, measured in photo 03
    for k,(a,c,n) in M.items():y=E[k+1] if k<7 else YR+.04;row(R,(a,y),(c,y),k*.24,n)
    for s in(-1,1):
        for k in(5,6):xs=sorted((s*6.72,s*7.80));row(R,(xs[0],E[k+1]),(xs[1],E[k+1]),k*.24,2)
        for k in range(4):
            a,c=V(SIDE[k+1][0]),V(SIDE[k+1][1]);u=(a-c).normalized();q=c+u*.03;p=q+u*3.21;P=((s*p.x,p.y),(s*q.x,q.y));row(R,*(P if s<0 else P[::-1]),k*.24,6)
        p,q=(9.36,4.32),(7.76,3.90);P=((s*p[0],p[1]),(s*q[0],q[1]));row(R,*(P if s<0 else P[::-1]),4*.24,3)
# ---------------------------------------------------------------- walls
def sign(b,p,u,w,h):
    """green exit sign: plate at p (lower corner), u = direction of its width in plan, seen from the left of... both faces written"""
    p=V(p);u=V((*u,0)).normalized();n=V((u.y,-u.x,0));f=lambda a,z,e=0:tuple(p+u*a+V((0,0,z))+n*e)
    F(b,[f(0,0),f(w,0),f(w,h),f(0,h)],'mf_exit2',n)
    for q in([(-.06,.50),(.10,.50),(.10,.34),(-.06,.34)],[(-.10,.30),(.10,.30),(.0,-.08),(-.16,-.06)],[(.0,-.08),(-.10,-.06),(.12,-.24),(.20,-.22)],[(.12,-.24),(.20,-.22),(.10,-.50),(.0,-.50)],[(-.16,-.06),(-.06,-.06),(-.26,-.30),(-.34,-.26)],[(-.26,-.30),(-.30,-.20),(-.56,-.26),(-.54,-.36)],[(.08,.28),(.08,.18),(.40,.06),(.42,.14)],[(-.08,.30),(-.10,.22),(-.34,.14),(-.36,.22)]):F(b,[f(w*.30+a*h*.9,h*.5+e*h*.8,.004) for a,e in q],'mf_exit',n)
    for q in([(.50,.44),(.78,.44),(.78,.56),(.50,.56)],[(.76,.28),(.92,.50),(.76,.72)]):F(b,[f(w*a,h*e,.004) for a,e in q],'mf_exit',n)
def rail(b,p,q,w=.042):
    """beech hand rail with rounded edges from p to q, upper face at their z"""
    p,q=V(p),V(q);d=(q-p).normalized();u=V((-d.y,d.x,0)).normalized();O=[(-w+.008,-.040),(w-.008,-.040),(w,-.032),(w,-.011),(w-.011,0),(-w+.011,0),(-w,-.011),(-w,-.032)];A=[[tuple(e+u*a+V((0,0,z))) for a,z in O] for e in(p,q)];F(b,A[0],BEE,-d);F(b,A[1],BEE,d);k=kit.SIZE[BEE];L=(q-p).length;t=0
    for i in range(8):
        j=(i+1)%8;m=(V(A[0][i])+V(A[0][j]))/2-(p+V((0,0,-.02)));h=math.dist(O[i],O[j]);F(b,[A[0][i],A[1][i],A[1][j],A[0][j]],BEE,m,[(0,t/k),(L/k,t/k),(L/k,(t+h)/k),(0,(t+h)/k)]);t+=h
def dbldoor(b,x0,x1,y,h,n):
    """double door leaf pair in a wall at y, seen from n"""
    m=(x0+x1)/2;f=.07;e=lambda d:y+n*d
    for a,c in((x0,x0+f),(x1-f,x1)):b.box(a,c,e(0),e(.05),0,h,'mf_frame','b')
    b.box(x0+f,x1-f,e(0),e(.05),h-f,h,'mf_frame','t')
    for a,c,q in((x0+f,m-.003,m-.10),(m+.003,x1-f,m+.10)):
        WY(b,e(.012),a,c,.008,h-f,'mf_door',n);b.box(q-.012,q+.012,e(.05),e(.07),.95,1.25,'mf_met');b.box(q-.012,q+.012,e(.012),e(.05),.97,1.0,'mf_met');b.box(q-.012,q+.012,e(.012),e(.05),1.20,1.23,'mf_met');b.box(a+.02,c-.02,e(.012),e(.016),.03,.22,'mf_met')
    WY(b,e(.008),m-.004,m+.004,0,h-f,'mf_blk',n)
def walls(R):
    b=B('walls')
    for s in(-1,1):
        P=toothwall(s);i=[k for k,p in enumerate(P) if abs(p[1]-12.70)<1e-6][-1] if s<0 else len(P);sd=-s     # +y is travel; the hall lies to the right for the left wall
        wallrun(b,P[:3],0,ZL,BRD,s);wallrun(b,P[2:(i+1 if s<0 else i)],0,ZP,PAN,s)
        wallrun(b,[(s*W0,3.17),(s*W0,12.72)],ZP,ZS,'mf_slab',s);FZ(b,[(s*W0,3.17),(s*W1,3.17),(s*W1,12.7),(s*W0,12.7)],ZP,'mf_slab',1)
        if s<0:
            x=P[-1][0];z=2.18;y0,y1=12.86,14.34;FI(b,[(x,12.7,0),(x,14.75,0),(x,14.75,ZS),(x,12.7,ZS)],PAN,(1,0,0),[[(x,y0,0),(x,y1,0),(x,y1,z),(x,y0,z)]])
            b.push(Matrix.Translation((x,0,0))@Matrix.Rotation(math.pi/2,4,'Z'));dbldoor(b,y0,y1,0,z,-1);b.pop();sign(b,(x+.03,13.42,z+.10),(0,1),.36,.16)
        else:WX(b,s*W0,12.7,14.75,ZP,ZS,'mf_slab',-s)
        # entrance passage under the cut corner
        WX(b,s*ST1,0,2.62,0,ZL,BRD,-s);x0,x1=sorted((s*ST0,s*ST1));WY(b,0,x0,x1,0,ZL,BRD,1,[(s*8.635-.79,s*8.635+.79,0,2.18)]);dbldoor(b,s*8.635-.79,s*8.635+.79,-.06,2.18,1)
        for x,n in((s*8.635-.79,1),(s*8.635+.79,-1)):WX(b,x,-.06,0,0,2.18,'mf_frame',n)
        FZ(b,R4(s*8.635-.79,s*8.635+.79,-.06,0),2.18,'mf_frame',-1);FZ(b,R4(s*8.635-.79,s*8.635+.79,-.06,0),0,VIN,1)
        FZ(b,[(s*x,y) for x,y in((W1,3.17),(W1,2.62),(ST1,2.62),(ST1,0),(ST0,0),(ST0,YR),(7.19,YR))],ZL,'mf_ceil',-1)
        WX(b,s*ST0,0,YR,0,ZL,BRD,s)
        c0,c1=(s*W1,3.17),(s*7.19,YR);F(b,[(*c0,ZL),(*c1,ZL),(*c1,ZS),(*c0,ZS)],BRD,(-s,1,0))
        wallrun(b,[(s*W1,3.17),(s*W0,3.17)],ZP,ZS,BRD,s)
        # louvre in the cut corner
        d=(V(c1)-V(c0)).normalized();o=V((-s*.7071,.7071));L=lambda a,e,z:(*(V(c0)+d*a+o*e),z);a0,a1,z0,z1=1.40,2.40,4.23,5.42
        for q in((a0,a1,z0,z0+.05),(a0,a1,z1-.05,z1),(a0,a0+.05,z0+.05,z1-.05),(a1-.05,a1,z0+.05,z1-.05)):F(b,[L(q[0],.02,q[2]),L(q[1],.02,q[2]),L(q[1],.02,q[3]),L(q[0],.02,q[3])],'mf_louv',(-s,1,0))
        F(b,[L(a0,.004,z0),L(a1,.004,z0),L(a1,.004,z1),L(a0,.004,z1)],'mf_blk',(-s,1,0))
        for i in range(14):z=z0+.07+i*.078;F(b,[L(a0+.05,.008,z+.05),L(a1-.05,.008,z+.05),L(a1-.05,.03,z),L(a0+.05,.03,z)],'mf_louv',(-s,1,.6))
        # exit signs: on the outer wall beside the landing, and over the door
        if s<0:sign(b,(s*ST1+.03,2.06,2.77),(0,1),.36,.17)
        else:sign(b,(s*ST1-.03,2.42,2.77),(0,-1),.36,.17)
        sign(b,(s*8.635+.17,.03,2.32),(-1,0),.34,.16)
        # railing between the stairs and the upper rows: square bars, stepped beech rail
        x=s*(ST0+.035);H=lambda y:2.165 if y>E[6] else 2.405 if y>E[7] else 2.645
        n=26
        for i in range(n):
            y=3.20-(3.20-.56)*i/(n-1);z0=(LAND if y>YL else 0)+.02 if y>YL else 1.2-.35 if y>E[6] else 1.44-.35 if y>E[7] else 1.68-.35
            b.box(x-.009,x+.009,y-.009,y+.009,z0,H(y)-.03,'mf_wf','tb')
        for y0,y1,z in((E[6],3.24,2.165),(E[7],E[6],2.405),(YR+.02,E[7],2.645)):
            rail(b,(x,y0-(.03 if y0>1 else 0),z),(x,y1+(.03 if y1<3 else .025),z));b.box(x-.012,x+.012,y0,y1,z-1.12 if z<2.3 else z-1.24,(z-1.12 if z<2.3 else z-1.24)+.03,'mf_wf')
        for y,z0,z1 in((E[6],2.165,2.405),(E[7],2.405,2.645)):b.box(x-.041,x+.041,y-.031,y+.031,z0-.035,z1-.035,BEE,'tb')
        b.box(x-.02,x+.02,3.20,3.24,LAND,2.13,'mf_wf','tb');rail(b,(x-s*.0425,3.223,2.165),(x-s*.61,3.223,2.165))                   # short return along the front of the platform
        for k in range(5):b.box(*sorted((x-s*(.13+k*.1),x-s*(.148+k*.1))),3.245,3.263,1.0,2.13,'mf_wf','tb')
        # wall boxes of the loudspeakers in the panels, small ceiling lamps grazing the wall
        for y,z in((5.95,2.62),(5.95,1.32),(12.0,1.92)):
            xw=wallx(y);t=(.57/1.5 if y<9 else .56/1.57);q=V((s*xw,y));dd=V((s*-t,1)).normalized();nn=V((-s,-t)).normalized()
            for e,m,w in((.012,'mf_blk',.13),(.016,'mf_grille',.11)):c=[(q+dd*a+nn*e) for a in(-w,w)];F(b,[(*c[0],z-w),(*c[1],z-w),(*c[1],z+w),(*c[0],z+w)],m,(-s,-.3,0))
        for y in(3.75,5.62,7.15,9.95):x=s*(wallx(y)-.24);disc(b,x,y,ZP-.12,.055,'mf_warm',10);b.lathe([(.075,ZP-.13),(.075,ZP+.10),(0,ZP+.10)],'mf_blk',10,x,y);bar(b,(x,y,ZP+.1),(x,y,ZB),.01,'mf_blk',5)
        # side light frame on the wall beside the curtain, long pipe
        x=s*9.35;frm(b,(x,11.13,2.50),(x,12.10,2.50),2.40,.018,'mf_pipe',1);bar(b,(x,11.13,4.9),(x,11.13,ZB),.01,'mf_pipe',5);bar(b,(x,12.10,4.9),(x,12.10,ZB),.01,'mf_pipe',5);s>0 and bar(b,(8.15,11.9,.02),(7.80,12.35,4.7),.018,'mf_pipe',8)
        # columns of the opening, closed wings behind them
        x0,x1=sorted((s*6.0,s*7.4));FI(b,[(x0,14.30,0),(x1,14.30,0),(x1,14.30,ZB),(x0,14.30,ZB)],'mf_pil',(0,-1,0));WX(b,s*6.0,14.30,15.10,0,ZB,'mf_pil',-s);WX(b,s*7.4,14.30,14.70,0,ZB,'mf_pil',s)
        folds(b,[(s*7.4,14.70),(s*(W0+.06 if s<0 else W1),14.70)],.02,ZS,'mf_drape',.035,.22,7+s,(0,-1,0))
    # ---- rear wall with the four windows of the control room
    wn=[(c-1.03,c+1.03,4.80,6.05) for c in(-3.04,-.04,2.98,5.94)];WY(b,YR,-ST0,ST0,1.68,ZL,BRD,1);WY(b,YR,-7.19,7.19,ZL,ZS,BRD,1,wn)
    for i,(a,c,z0,z1) in enumerate(wn):
        y=.20
        for x,n in((a,1),(c,-1)):WX(b,x,y,YR,z0,z1,'mf_blk',n)
        FZ(b,R4(a,c,y,YR),z0,'mf_blk',1);FZ(b,R4(a,c,y,YR),z1,'mf_blk',-1)
        for x in(a,a+.62,a+1.24,c-.045):b.box(x,x+.045,y,y+.05,z0,z1,'mf_wf','tb')
        for z in(z0,z1-.045):b.box(a,c,y,y+.05,z,z+.045,'mf_wf','')
        if i==0:                                                      # bars in the window that photo 03 shows closed
            for k in range(1,6):b.box(a+k*.32,a+k*.32+.02,y+.05,y+.06,z0,z1,'mf_grey','tb')
        for p,q in(((a+.045,a+.62),(c-.60,c-.045)) if i in(1,2) else((a+.045,c-.045),)):F(b,[(p,y+.02,z0+.04),(q,y+.02,z0+.04),(q,y+.02,z1-.04),(p,y+.02,z1-.04)],'in_glass',(0,1,0))
    zf,zc,ya=4.05,6.50,-2.6;WY(b,ya,-4.4,7.2,zf,zc,'mf_ctrl',1);WX(b,-4.4,ya,.20,zf,zc,'mf_ctrl',1);WX(b,7.2,ya,.20,zf,zc,'mf_ctrl',-1);FZ(b,R4(-4.4,7.2,ya,.20),zc,'mf_white',-1);FZ(b,R4(-4.4,7.2,ya,.20),zf,'mf_grey',1)
    WY(b,.20,-4.4,7.2,zf,zc,'mf_ctrl',-1,[(a,c,z0,z1) for a,c,z0,z1 in wn])
    for x in(-1.6,1.4,4.4):FZ(b,R4(x-.6,x+.6,-1.35,-1.25),zc-.07,'mf_tube',-1)
    b.box(-1.0,4.2,-.75,-.05,4.70,4.75,'mf_grey')                          # desk with mixer and screens
    for x,w,h in((-.35,.55,.34),(2.55,.55,.34),(3.3,.46,.30)):b.box(x-w/2,x+w/2,-.42,-.38,4.85,4.85+h,'mf_blk');b.box(x-.03,x+.03,-.45,-.40,4.75,4.87,'mf_blk')
    prof(b,[(-.70,4.75),(-.12,4.75),(-.12,4.95),(-.70,4.80)],.15,1.15,'mf_blk')
    # things on the rear wall
    y=YR+.03;b.box(-2.89,-2.43,YR,y,4.28,4.72,'mf_frame','s');b.face([(-2.445,y+.002,4.295),(-2.875,y+.002,4.295),(-2.875,y+.002,4.705),(-2.445,y+.002,4.705)],'ins_mmwl_mfh_clock',[(0,0),(1,0),(1,1),(0,1)])
    b.box(1.60,1.66,YR,YR+.02,3.50,3.60,'mf_white','s');b.box(1.622,1.638,YR,YR+.008,3.60,4.85,'mf_grey','s')
    for z in(3.22,4.32):b.box(-.60,.60,YR,YR+.02,z,z+.02,'mf_grey','s')      # bracket with a loudspeaker
    for x in(-.60,.58):b.box(x,x+.02,YR,YR+.02,3.22,4.34,'mf_grey','s')
    b.box(-.02,.02,YR,YR+.42,4.18,4.22,'mf_blk','s');b.push(Matrix.Translation((0,YR+.36,4.00))@Matrix.Rotation(math.radians(-20),4,'X'));b.box(-.25,.25,-.16,.16,-.16,.16,'mf_blk');b.box(-.23,.23,.16,.165,-.14,.14,'mf_grille','s');b.pop()
    # cameras: dome on a rod, white heads at the left corner and on the right column
    bar(b,(.55,1.35,5.25),(.55,1.35,ZB),.014,'mf_white',6);b.lathe([(0,5.06),(.06,5.08),(.075,5.14),(.075,5.22),(.03,5.26)],'mf_white',12,.55,1.35);b.ball(.055,.55,1.35,5.07,'mf_blk',10)
    for x,y,z,dx,dy in((-9.36,2.68,3.85,.707,.707),(6.0,14.52,3.35,-1,0)):
        b.box(x+min(0,dx*.16)-.02,x+max(0,dx*.16)+.02,y+min(0,dy*.16)-.02,y+max(0,dy*.16)+.02,z+.06,z+.10,'mf_white');q=(x+dx*.17,y+dy*.17);b.lathe([(.03,z-.02),(.06,z),(.065,z+.09),(0,z+.12)],'mf_white',12,*q);b.ball(.072,*q,z-.08,'mf_white',12);disc(b,*q,z-.153,.035,'mf_blk',10)
    R.add(b)
# ---------------------------------------------------------------- ceiling
def ceiling(R):
    b=B('ceiling');X=[-7.5,-4.5,-1.5,1.5,4.5,7.5];w=.19
    xs=[-W0]+X+[W0]
    def grid(ys,y0,y1,m):
        H=[]
        Y=[y0]+ys+[y1]
        for i in range(len(xs)-1):
            a=xs[i]+(w if i else 0);c=xs[i+1]-(w if i<len(xs)-2 else 0)
            for j in range(len(Y)-1):
                e=Y[j]+(w if j else 0);g=Y[j+1]-(w if j<len(Y)-2 else 0)
                if j==0 and i in(0,len(xs)-2) and y0<1:
                    continue
                H.append(R4(a,c,e,g))
                [F(b,[(*p,ZB),(*q,ZB),(*q,ZS),(*p,ZS)],m,n) for p,q,n in(((a,e),(c,e),(0,1,0)),((c,e),(c,g),(-1,0,0)),((c,g),(a,g),(0,-1,0)),((a,g),(a,e),(1,0,0)))];FZ(b,R4(a,c,e,g),ZS,'mf_slab',-1)
        return H
    H=grid([2.87,5.87,8.87],YR+.001,12.25,'mf_ceil');FZ(b,R4(-W0,W0,YR,12.25),ZB,'mf_ceil',-1,[[(p[0]+(.001 if p[0]<=-W0+1e-6 else -.001 if p[0]>=W0-1e-6 else 0),p[1]-(.001 if p[1]>=12.25-1e-6 else 0)) for p in h] for h in H])
    H=grid([14.87,17.0],12.75,19.0,'mf_ceil');FZ(b,R4(-W0-.06,W0+.06,12.75,19.05),ZB,'mf_ceil',-1,[[(p[0]+(.001 if p[0]<=-W0+1e-6 else -.001 if p[0]>=W0-1e-6 else 0),p[1]+(.001 if p[1]<=12.75+1e-6 else -.001 if p[1]>=19.0-1e-6 else 0)) for p in h] for h in H])
    # girder over the opening, front face lighter
    b.box(-W0,W0,12.25,12.75,5.42,ZS,'mf_gird','tew')
    # batten behind the stage lights (photo 01: a grey band above the star cloth)
    b.box(-6.0,6.0,16.1,16.25,4.52,5.25,'mf_gird','')
    # ---- main ducts with swirl outlets
    def duct(y0,y1,z0,x0,x1,outs,cap=False):
        b.box(x0,x1,y0,y1,z0,z0+.42,'mf_duct','' if cap else 'ew')
        for x in[x0+1.35*(i+.5) for i in range(int((x1-x0)/1.35))]:
            if x1-x>.1:b.box(x-.02,x+.02,y0-.012,y1+.012,z0-.012,z0+.43,'mf_duct','')
        c=(y0+y1)/2
        for x in outs:
            r=.27;b.lathe([(r*.80,z0-.05),(r*.90,z0-.11),(r,z0-.10),(r*.97,z0-.02),(r*.97,z0)],'mf_ring',22,x,c);disc(b,x,c,z0-.045,r*.82,'mf_blk',22)
            for k in range(12):
                a=2*math.pi*k/12;u=V((math.cos(a),math.sin(a),0));t=V((-u.y,u.x,0));p=V((x,c,z0-.06));F(b,[p+u*.055-t*.004,p+u*r*.80-t*.012,p+u*r*.80+t*.012+V((0,0,-.02)),p+u*.055+t*.004+V((0,0,-.012))],'mf_ring',(0,0,-1))
            b.cyl(.055,z0-.085,z0-.05,'mf_ring',x,c,10,False);disc(b,x,c,z0-.085,.055,'mf_ring',10)
    o=[1.73,3.75,6.05,8.2];O=[-q for q in o[::-1]]+o
    duct(6.10,6.72,5.79,-W0+.05,W0-.05,O);duct(3.10,3.74,5.79,-W0+.05,W0-.05,O)
    for s in(-1,1):duct(9.16,9.76,5.79,*sorted((s*1.45,s*(W0-.05))),[s*q for q in o],True)
    # narrow ducts: in from both sides, bent back into the rear main duct
    for s in(-1,1):
        for y0,y1,xe,z in((4.60,4.86,.95,6.27),(4.22,4.46,1.55,6.27)):
            b.box(*sorted((s*xe,s*(W0-.05))),y0,y1,z,z+.24,'mf_duct','');b.box(*sorted((s*(xe-.001),s*(xe+.26))),3.75,y0,z,z+.24,'mf_duct','ns')
            for k in range(7):x=s*(2.3+k*1.2);b.box(x-.018,x+.018,y0-.01,y1+.01,z-.01,z+.25,'mf_duct','')
    # two hung steel frames (corners solved from photos 01 and 03), cable tray along the back of the front duct
    for x0,x1,y0,y1,z in((-.79,.78,7.82,9.36,6.0),(-8.40,-6.32,8.15,9.95,5.64)):
        xm=(x0+x1)/2-(.35 if x0<-5 else 0);ym=(y0+y1)/2+(.2 if x0<-5 else 0)
        for x in(x0,xm,x1):b.box(x-.03,x+.03,y0,y1,z,z+.09,'mf_duct','')
        for y in(y0,ym-.025,y1-.05):b.box(x0,x1,y,y+.05,z+.002,z+.088,'mf_duct','ew')
        for x in(x0,x1):
            for y in(y0+.05,y1-.05):b.box(x-.012,x+.012,y-.012,y+.012,z+.09,ZB if y<9.05 else ZS,'mf_duct','tb')
    for k in range(5):b.box(-W0+.05,W0-.05,8.96+k*.042,8.975+k*.042,6.30+k*.012,6.32+k*.012,'mf_blk','ew')
    # smoke heads, sprinklers
    for x,y in((-4.5,6.05),(4.5,6.05),(-1.5,4.4),(1.5,4.4),(-4.5,1.6),(4.5,1.6),(-7.5,8.2),(7.5,8.2),(1.5,11.2),(-1.5,11.2)):b.lathe([(.0,ZB-.045),(.045,ZB-.04),(.055,ZB-.015),(.055,ZB)],'mf_white',12,x,y)
    # ---- light bars over the seats and the stage
    for y in(6.03,2.62):
        bar(b,(-7.4,y,5.90),(7.4,y,5.90),.024)
        for x in(-6.9,-4.5,-1.5,1.5,4.5,6.9):bar(b,(x,y,5.92),(x,y,ZB),.012,'mf_pipe',5)
        bar(b,(-7.4,y-.05,5.98),(7.4,y-.05,5.98),.018,'mf_blk',5)
    for y,z,x1 in((13.35,5.12,8.2),(14.05,4.94,5.8),(15.25,4.84,5.8)):
        for dz in(0,.22):bar(b,(-x1,y,z+dz),(x1,y,z+dz),.024)
        for k in range(12):x=-x1+.2+k*(2*x1-.4)/11;bar(b,(x,y,z),(x,y,z+.22),.010,'mf_pipe',5)
        for x in(-4.6,-1.5,1.5,4.6):bar(b,(x,y,z+.22),(x,y,ZB),.006,'mf_blk',4)
    R.add(b)
    for x in(-7.5,-4.5,-1.5,1.5,4.5,7.5):
        for y in(2.87,5.87,8.87):R.put('pendant',x,y,ZB)
    for x in(-5.63,-3.97,-2.21,-.72,.8,2.34,3.76,5.58):R.put('spot',x,6.03,5.90,x*2.2)
    for k in range(10):R.put('spotlit',-3.55+k*.79+(.12 if k%3==0 else 0),2.62,5.90,(-3.55+k*.79)*2.)
    for x in(-6.7,-5.6,-4.7,4.6,5.3,6.8):R.put('spot',x,2.62,5.90,x*2.5)
    for k in range(14):
        x=-5.6+k*.86
        if k%4!=2:R.put('par',x,14.05,4.94)
        if k%4!=1:R.put('par',x+.25,15.25,4.84)
        else:R.put('mover',x+.2,15.25,4.84,20*k)
    for x in(-4.0,-.55,2.9,5.0):R.put('panel',x,14.05,4.92)
    for x in(-6.5,-3.2,0,3.2,6.5):R.put('mover',x,13.35,5.12,40*x)
def stage(R):
    b=B('stage')
    P=[(-6.0,15.12),(-5.75,15.6),(-5.1,18.45),(-4.85,18.72),(4.85,18.72),(5.1,18.45),(5.75,15.6),(6.0,15.12)];folds(b,P,.02,ZB,'mf_star',.03,.30,3,lambda p:(-p.x*.6,14-p.y,0),0,.055)
    b.box(-4.9,4.9,18.55,18.60,0,.02,'mf_grey','b')
    r=random.Random(5);L=[0]
    for p,q in zip(P,P[1:]):L.append(L[-1]+math.dist(p,q))
    N=int(L[-1]/.42)
    for i in range(1,N):                                              # strings of little lamps: bright and faint ones in turn (photo 01)
        big=i%2;pz=r.uniform(0,.6)
        for j in range(9 if big else 11):
            t=L[-1]*i/N+r.uniform(-.05,.05);z=.12+pz+j*(.60 if big else .47)+r.uniform(-.06,.06)
            if z>5.3 or(not big and r.random()<.22):continue
            k=max(j for j in range(len(P)-1) if L[j]<=t);u=(t-L[k])/(L[k+1]-L[k]);p,q=V(P[k]),V(P[k+1]);c=p.lerp(q,u);d=(q-p).normalized();n=V((d.y,-d.x));c=c+n*.055;e=.017 if big else .008
            F(b,[(*(c+d*a*e),z+h*e) for a,h in((-1,0),(0,-1),(1,0),(0,1))],'mf_st',(*n,0))
    folds(b,[(-7.95,12.34),(7.95,12.34)],4.58,5.52,VEL,.035,.24,11)                                          # valance
    for y in(12.21,):F(b,[(-W0,y+.03,5.42),(W0,y+.03,5.42),(W0,y+.03,5.52),(-W0,y+.03,5.52)],'mf_gird',(0,-1,0))
    for x0,x1,q in((-7.45,-4.55,3),(5.45,7.6,8)):folds(b,[(x0,12.52),(x1,12.52)],.02,5.4,VEL,.075,.19,q,(0,-1,0),.35)
    for x,y in((-4.4,17.0),(-5.35,15.9),(4.4,17.0),(5.35,15.9)):frm(b,(x-.42 if x<0 else x-.38,y-.1*(1 if x>0 else -1),3.35),(x+.38 if x<0 else x+.42,y+.1*(1 if x>0 else -1),3.35),1.35,.014,'mf_pipe',1)
    # centre loudspeaker under the girder with its clamp
    b.push(Matrix.Translation((0,9.92,4.72))@Matrix.Rotation(math.radians(24),4,'X'));b.box(-.35,.35,-.18,.18,-.18,.18,'mf_blk','s');b.box(-.35,.35,-.185,-.18,-.18,.18,'mf_spk','n');b.pop();b.box(-.05,.05,9.84,10.0,4.88,5.42,'mf_brk');b.box(-.13,.13,9.79,10.05,5.37,5.58,'mf_brk')
    for x in(-.36,.36):bar(b,(x,9.92,4.72),(x,9.92,ZS),.006,'mf_pipe',5)
    # cables of the monitors
    for P_ in([(-5.05,11.05),(-5.3,10.95),(-5.6,11.15),(-5.4,11.45),(-5.6,11.95),(-6.6,12.15)],[(4.4,11.0),(4.8,10.95),(5.2,11.35),(5.6,11.9),(6.4,12.2)]):
        for p,q in zip(P_,P_[1:]):bar(b,(*p,.012),(*q,.012),.008,'mf_grey',5)
    R.add(b)
    R.put('monitor',-4.85,11.25,0,18);R.put('monitor',4.2,11.1,0,-18);R.put('array',-8.75,10.35,5.95,-6);R.put('array',8.75,10.35,5.95,6);R.put('lectern',-6.9,9.9,0,180-20);R.put('table',-8.75,11.35,0,82)
    for s in(-1,1):
        for y,k,t in((10.10,0,.30),(7.32,1,.38),(3.95,4,.287)):a=math.degrees(math.atan(t));x=wallx(y);R.put('radiator',s*(x-.03),y,k*.24,s*90+s*a)
def lights(R):
    for x in(-7.5,-4.5,-1.5,1.5,4.5,7.5):
        for y in(2.87,5.87,8.87):R.lamp((x,y,ZB-1.13),120,.12,5000,'spot',(0,0,-1),angle=168)      # the shades keep the ceiling dark
    for x in(-6.2,-2.1,2.1,6.2):
        for y in(3.2,7.2,10.6):R.lamp((x,y,4.3),62,.5,4600,'point')      # soft fill, so that beams and ducts can still be read (photos 01, 03)
    for x in(-3.4,-1.1,1.1,3.4):R.lamp((x,2.95,5.45),420,.16,3900,'spot',(-x*.10,.86,-.42),angle=46)
    for x in(-3.9,-1.3,1.3,3.9):R.lamp((x,15.0,4.50),2500,.25,0,'spot',(0,-.10,-1),color=(.14,.31,1),angle=104)      # cones, so that the blue stays on the stage and off the front row
    for x in(-3,3):R.lamp((x,14.75,4.35),26,.15,0,'point',color=(.75,.86,1))
    R.lamp((0,16.9,4.45),480,(8.,.4),0,'area',(0,.5,-.86),color=(.14,.34,1))
    for s in(-1,1):
        for y in(3.75,5.62,7.15,9.95):R.lamp((s*(wallx(y)-.24),y,ZP-.14),360,.05,2400,'spot',(s*.20,0,-1),angle=66)
        R.lamp((s*8.6,1.0,ZL-.05),60,(.5,1.),4400,'area');R.lamp((s*8.6,1.6,2.9),18,.1,4400,'point')
    for x in(-1.6,1.4,4.4):R.lamp((x,-1.3,6.40),34,(1.2,.15),3200,'area')
def build():
    c=-8.635;R=Room('mmwl_mfh','蒙民伟楼多功能厅',spawn=(c,3.05,LAND,42))
    floor(R);walls(R);ceiling(R);stage(R);lights(R);R.exit(c-.75,c+.75,0,.6)
    R.view('全景',(-8.35,3.56,2.62),(.15,6.54,2.62),86);R.view('舞台望座席',(-.4,13.28,1.6),(-.16,3.84,4.9),72);R.view('座席望舞台',(.6,1.05,3.28),(0,15,1.6),58);R.view('台上聚光',(-1.2,16.2,1.6),(.6,2,2.3),44);R.view('侧墙',(-3.6,8.6,1.6),(9.4,8.4,2.6),62);R.view('入口台阶',(-8.62,.95,1.6),(-7.6,8,2.6),66)
    return R
