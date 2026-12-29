"""西阶梯教室 (高田芳行馆): the raked lecture hall on the upper floor. Facts, camera solution and what is inferred: research/in_xijie.md.
Frame: the visitor comes in through one of the two rear doors (wall y=0, the high side, EAST) and walks west towards the screen (+y); +x is north. z=0 is the floor at the doors, the front floor lies LO below.
Sizes of the room come from one least-squares solution of four photographs (01, 02, 06, xijie_inside_2022: 3 px rms at 1600 px), rows, steps, tables, seats and lamps from a second one with 60 more points of the furniture (2-4 px), scaled by the 3 x 3 wall of 55 inch panels; the scale agrees with the outside walls (7.68 m either side of the axis). Pictures: tex/in_xijie_make.py"""
from inkit import *
SIZE.update(in_xijie_oak=2.,in_xijie_oakp=2.,in_xijie_walnut=1.2,in_xijie_desk=1.6,in_xijie_pvc=2.4,in_xijie_perf=.24,in_xijie_dots=.24,in_xijie_slat=.17,in_xijie_gslat=.24)
OAKP='in_xijie_oakp';OAK,WAL,PVC,PERF,DOTS,SLAT,GSLAT='in_xijie_oak','in_xijie_walnut','in_xijie_pvc','in_xijie_perf','in_xijie_dots','in_xijie_slat','in_xijie_gslat'
PLAIN.update(xj_wall=((.78,.74,.66),.85,0),xj_joint=((.045,.026,.014),.8,0),xj_bronze=((.235,.18,.15),.42,.3),xj_blk=((.012,.012,.013),.45,0),xj_dfr=((.012,.026,.027),.35,0),xj_board=((.020,.105,.075),.38,0),xj_stone=((.52,.48,.42),.4,0),xj_door=((.60,.60,.61),.4,0),
  xj_trim=((.52,.52,.52),.45,0),xj_red=((.055,.013,.009),.32,0),xj_red2=((.035,.008,.006),.35,0),xj_top=((.66,.655,.63),.32,0),xj_edge=((.40,.40,.40),.4,0),xj_grey=((.235,.245,.255),.42,0),xj_base=((.17,.18,.20),.5,0),xj_leg=((.42,.43,.44),.35,.2),xj_seat=((.62,.59,.53),.38,0),xj_slot=((.18,.17,.155),.6,0),
  xj_alu=((.62,.62,.60),.35,.5),xj_velvet=((.042,.003,.006),.9,0),xj_spk=((.006,.006,.007),.92,0),xj_lect=((.10,.016,.012),.35,0),xj_paper=((.78,.77,.73),.7,0),xj_yel=((.75,.42,.03),.6,0),xj_sred=((.50,.02,.02),.55,0),xj_blue=((.03,.10,.40),.4,0),xj_pur=((.10,.03,.13),.5,0),xj_cab=((.035,.016,.013),.2,0),xj_skirt=((.035,.033,.032),.5,0),xj_gold=((.30,.20,.10),.4,0))
EMIT.update(xj_tube=((1,.955,.88),7.),xj_strip=((1,.95,.86),5.),xj_down=((1,.93,.82),9.),xj_cove=((1,.93,.60),3.),xj_screen=((.80,.90,1.),1.6),xj_day=((.80,.90,1.),1.))
LO,L0=-.97,-.91                                           # floor of the front half; zero of the heights on the front walls
XP,XW,XB=7.20,7.50,6.11                                   # faces of the piers, of the windows, of the boxing over the windows
ZB,ZL=1.63,2.08                                           # underside and lip of that boxing
PITCH=3.04;RY=[15.40-PITCH*k for k in range(6)]           # timber frames, front to rear
C=lambda x:4.99-.455*abs(x)                               # boards of the ceiling
RD,RW,RH=.38,.26,.23                                      # depth and width of a frame, half width of the ridge box
ZR=4.38
YF=17.81;PA,PB,PC=(4.20,YF),(5.55,16.30),(6.70,14.50)     # front wall: flat behind the screen, two folds towards the hall on either side
RP,ST,TA,XE=.9425,.12125,math.radians(15),3.27            # pitch of the rows, height of a step, angle of the side blocks (outer ends forward), end of the middle block
ROW=[12.57-RP*i for i in range(12)]                       # front edges of the tables, row 1 at the screen
LEV=[max(LO,-ST*(11-i)) for i in range(12)]               # floor under each row: rows 1-4 on the flat, then eight steps
EDGE=[(ROW[i]+.50,LEV[i],LEV[i-1]) for i in range(11,3,-1)]   # steps from the rear: y on the axis, upper, lower
WS=(XP-XE)*math.tan(TA)                                   # the steps turn with the side blocks: so much further forward at the walls
def lev(y,x=0):
    y-=max(0,abs(x)-XE)*math.tan(TA)
    for e,u,l in EDGE:
        if y<e:return u
    return LO
def cuts(y0,y1):
    """a stretch of side wall, cut where a step meets it"""
    L=[y0]+[e+WS for e,_,_ in EDGE if y0+.001<e+WS<y1-.001]+[y1];return list(zip(L,L[1:]))
def quad(b,p,m,uv=None):b.face(p,m,uv)
def sgn(b,n,x0,x1,z0,z1,y):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'ins_xijie_'+n,[(0,0),(1,0),(1,1),(0,1)])
def panel(b,x0,x1,z0,z1,y,d,m,e=None):
    """thin board on a wall that faces -y: front at y-d"""
    b.box(x0,x1,y-d,y,z0,z1,m,'n')
# ------------------------------------------------------------------ furniture
TD,TH=.41,.76
def table(w,name):
    """top with a lip, folded steel panel under its front edge, eleven rows of small holes; open at the ends"""
    b=B(name);h=w/2-.003
    b.box(-h,h,-TD,0,TH-.032,TH,'xj_top','');h-=.012;P=[(-h,-.018),(h,-.018),(h,-.060),(-h,-.060)];z0,z1=.362,TH-.032
    b.face([(h,-.018,z0),(-h,-.018,z0),(-h,-.018,z1),(h,-.018,z1)],'xj_grey');b.face([(-h,-.022,z0),(h,-.022,z0),(h,-.022,z1),(-h,-.022,z1)],'xj_grey')
    for s in(-1,1):b.box(s*h,s*(h-.004),-.060,-.022,z0,z1,'xj_grey','t')
    b.box(-h,h,-.060,-.018,z0-.002,z0,'xj_grey','t')
    n=int((2*h-.07)/.0215);x=n*.0215/2;q0,q1=.433,.433+11*.0215;uv=[(0,0),(n/8,0),(n/8,11/8),(0,11/8)]
    b.face([(x,-.0172,q0),(-x,-.0172,q0),(-x,-.0172,q1),(x,-.0172,q1)],PERF,uv);b.face([(-x,-.0228,q0),(x,-.0228,q0),(x,-.0228,q1),(-x,-.0228,q1)],PERF,uv)
    return b.build()
def desk():return table(2.176,'desk')
def deskS():return table(1.30,'deskS')
def flap():
    """lid over the sockets: light frame with a dark joint round it, finger hole"""
    b=B('flap');z=TH;y0,y1=-.155,-.037;b.box(-.152,.152,y0,y1,z,z+.0015,'xj_slot','b');b.box(-.149,.149,y0+.003,y1-.003,z+.0015,z+.003,'xj_edge','b');b.box(-.129,.129,y0+.020,y1-.020,z+.003,z+.0036,'xj_slot','b');b.box(-.127,.127,y0+.022,y1-.022,z+.0036,z+.0046,'xj_top','b')
    b.face([(-.018,y0+.022,z+.0052),(.018,y0+.022,z+.0052),(.012,y0+.032,z+.0052),(-.012,y0+.032,z+.0052)],'xj_slot');return b.build()
SB=.36                                                    # half the distance of two seats
def leg_(arms=(-1,1),name='leg'):
    """one foot: tapered casing on the floor under the seats, oval post leaning forward to the table, arms to the seats beside it"""
    b=B(name);Y=-.60;P=[(-.080,-.16),(.080,-.16),(.10,-.13),(.10,.13),(.080,.16),(-.080,.16),(-.10,.13),(-.10,-.13)];n=8;L=[[(x*k,y*k+Y+o,z) for x,y in P] for k,o,z in((1,0,0),(1,0,.05),(.72,.01,.25),(.56,.015,.285))]
    for q,r in zip(L,L[1:]):
        for i in range(n):j=(i+1)%n;b.face([q[i],q[j],r[j],r[i]],'xj_base',None,True)
    b.fill(L[-1],'xj_base');f=lambda t,z:[(.034*math.cos(a),t+.052*math.sin(a),z) for a in[2*math.pi*k/12 for k in range(12)]];q,r=f(Y+.03,.27),f(-.25,TH-.033)
    for i in range(12):j=(i+1)%12;b.face([q[i],q[j],r[j],r[i]],'xj_leg',None,True)
    for s in arms:b.tube((s*.06,Y,.15),(s*(SB-.10),Y+.13,.20),.022,'xj_leg',6);b.tube((s*(SB-.10),Y+.13,.20),(s*SB,Y+.17,.27),.022,'xj_leg',6)
    return b.build()
def chair():
    """white shell with a slotted back, on an arm that swings out from the foot, small wheel under it"""
    b=B('chair');prof=[(.205,.415),(.21,.435),(.17,.450),(.05,.442),(-.08,.440),(-.15,.455),(-.185,.50),(-.20,.57),(-.215,.70),(-.235,.83),(-.243,.862)];n=8
    def pt(i,j):
        y,z=prof[i];u=-1+2*j/n;w=.215 if i<5 else .222;c=u*u
        return (u*w,y+(c*.045 if i>6 else c*.02 if i==6 else 0),z+(c*.022 if 1<i<6 else 0)-(c**4*.022 if i==len(prof)-1 else 0))
    T=.012
    for i in range(len(prof)-1):
        for j in range(n):
            q=[pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)];b.face(q,'xj_seat',None,True);k=[(x,y-(T if i>5 else 0),z-(0 if i>5 else T)) for x,y,z in q];b.face(k[::-1],'xj_seat',None,True)
    Bk=[pt(len(prof)-1,j) for j in range(n+1)]                # rim of the shell
    for j in range(n):p,q=Bk[j],Bk[j+1];b.face([p,q,(q[0],q[1]-T,q[2]),(p[0],p[1]-T,p[2])],'xj_seat')
    for j in(0,n):
        for i in range(6,len(prof)-1):p,q=pt(i,j),pt(i+1,j);f=[p,q,(q[0],q[1]-T,q[2]),(p[0],p[1]-T,p[2])];b.face(f if j==0 else f[::-1],'xj_seat')
    Y=lambda z,x:-.20-.015*(z-.57)/.13+((x/.222)**2)*.045 if z>.57 else -.185-.015*(z-.50)/.07+((x/.222)**2)*(.02+.025*(z-.50)/.07)
    for u in range(6):                                        # slots low in the back
        z=.515+.026*u
        for j in range(1,n-1):
            x0,x1=(-1+2*j/n)*.222,(-1+2*(j+1)/n)*.222;t=z+.009
            b.face([(x1,Y(z,x1)+.004,z),(x0,Y(z,x0)+.004,z),(x0,Y(t,x0)+.004,t),(x1,Y(t,x1)+.004,t)],'xj_slot');b.face([(x0,Y(z,x0)-T-.004,z),(x1,Y(z,x1)-T-.004,z),(x1,Y(t,x1)-T-.004,t),(x0,Y(t,x0)-T-.004,t)],'xj_slot')
    b.box(-.09,.09,-.10,.10,.415,.43,'xj_grey','t');b.tube((0,0,.42),(0,0,.045),.018,'xj_leg',8);b.box(-.012,.012,-.026,.026,0,.05,'xj_skirt','b')
    return b.build()
LL,LWD,LHT,ZLAMP=2.14,.28,.072,2.40
def bar(name,xc):
    """flat lamp with round ends in a bronze ring, on two rods that reach the slope above it; xc: its place from the axis"""
    b=B(name);r=LWD/2;h=LL/2-r;n=8
    O=[(h+r*math.sin(math.pi*k/n),-r*math.cos(math.pi*k/n)) for k in range(n+1)]+[(-h-r*math.sin(math.pi*k/n),r*math.cos(math.pi*k/n)) for k in range(n+1)];m=len(O);I=[(x*(1-.012/(LL/2)),y*(1-.012/r)) for x,y in O]
    for i in range(m):
        a,c=O[i],O[(i+1)%m];d,e=I[i],I[(i+1)%m];b.face([(*a,0),(*c,0),(*c,LHT),(*a,LHT)],'xj_bronze',None,True);b.face([(*c,0),(*a,0),(*d,.0),(*e,.0)],'xj_bronze');b.face([(*d,0),(*d,.008),(*e,.008),(*e,0)],'xj_bronze')
    b.fill([(*p,LHT) for p in O],'xj_bronze');b.fill([(*p,.008) for p in I][::-1],'xj_tube')
    for x in(-.675,.675):
        zt=C(xc+x)-ZLAMP;b.tube((x,0,LHT),(x,0,zt),.007,'xj_bronze',6);q=.026
        b.push(Matrix.Translation((x,0,zt-.012))@Matrix.Rotation(math.atan(.455),4,'Y'));b.cyl(.045,-.022,.010,'xj_bronze',0,0,12);b.lathe([(0,-.022),(.045,-.022)],'xj_bronze',12);b.pop()
    return b.build()
XA,XO=1.665,3.975
def lampA():return bar('lampA',XA)
def lampB():return bar('lampB',XO)
def leg():return leg_()
def legE():return leg_((1,),'legE')
def legS():
    global SB;SB=.325;o=leg_(name='legS');SB=.36;return o
ITEMS={'legE':legE,'legS':legS,'desk':desk,'deskS':deskS,'flap':flap,'leg':leg,'chair':chair,'lampA':lampA,'lampB':lampB}
# ------------------------------------------------------------------ shell
def rafter(b,y,x0,x1,s):
    """boxed timber from the ridge to the boxing over the windows, own grain direction"""
    k=SIZE[OAK];a=math.atan(.455);c=math.cos(a);l=lambda x:x/c/k;P=lambda x,yy,d:(s*x,yy,C(x)-d);w=RW/2;L=.028
    for yy,f in((y-w,1),(y+w,-1)):
        q=[P(x0,yy,RD),P(x1,yy,RD),P(x1,yy,0),P(x0,yy,0)];uv=[(l(x0),0),(l(x1),0),(l(x1),RD*c/k),(l(x0),RD*c/k)];g=q if f*s>0 else q[::-1];b.face(g,OAK,uv if f*s>0 else uv[::-1])
    q=[P(x0,y+w,RD),P(x1,y+w,RD),P(x1,y-w,RD),P(x0,y-w,RD)];uv=[(l(x0),.7),(l(x1),.7),(l(x1),.7+RW/k),(l(x0),.7+RW/k)];b.face(q if s>0 else q[::-1],OAK,uv if s>0 else uv[::-1])
def ceiling(b):
    k=SIZE[OAK];ca=math.cos(math.atan(.455))
    yf=lambda x:YF if x<=PA[0] else PA[1]+(PB[1]-PA[1])*(x-PA[0])/(PB[0]-PA[0]) if x<PB[0] else PB[1]+(PC[1]-PB[1])*(x-PB[0])/(PC[0]-PB[0])
    J=[];ys=[0.]+[y for y in RY[::-1]]+[YF]
    for a,c in zip(RY[::-1],RY[::-1][1:]):                    # seven boards a bay, running down the slope beside the frames
        J+=[a+RW/2+(c-a-RW)*i/7 for i in range(1,7)]
    J+=[RY[0]+.13+.397*i for i in range(1,6)]
    for s in(-1,1):
        cutsy=[0.]+J+[YF]
        for n,(a,c) in enumerate(zip(cutsy,cutsy[1:])):       # every board takes its own strip of the veneer
            P=[(RH,a)];xe=lambda y:next((x for x in(PC[0],) if y<=PC[1]),None) or (PB[0]+(PC[0]-PB[0])*(y-PB[1])/(PC[1]-PB[1]) if y<PB[1] else PA[0]+(PB[0]-PA[0])*(y-PA[1])/(PB[1]-PA[1]))
            P+=[(xe(a),a)]+[(x,y) for x,y in(PC,PB) if a<y<c]+[(xe(c),c),(RH,c)];o=(n*.37)%1;du=(n*.619)%1
            q=[(s*x,y,C(x)) for x,y in P];uv=[(x/ca/k+du,(y-a)/k+o) for x,y in P];mt=OAKP if RY[1]<(a+c)/2<RY[0] or RY[5]<(a+c)/2<RY[4] else OAK;b.face(q[::-1] if s>0 else q,mt,uv[::-1] if s>0 else uv)
        for y in J:                                           # dark joints
            x=xe(y+.01)-.01;q=[(s*RH,y-.006,C(RH)-.004),(s*x,y-.006,C(x)-.004),(s*x,y+.006,C(x)-.004),(s*RH,y+.006,C(RH)-.004)];b.face(q if s>0 else q[::-1],'xj_joint')
        for x in(2.35,4.45):                                  # fine cross joints along the hall
            for a,c in zip(RY[::-1],RY[::-1][1:]):q=[(s*x,a+RW/2,C(x)-.0025),(s*x,c-RW/2,C(x)-.0025),(s*(x+.005),c-RW/2,C(x+.005)-.0025),(s*(x+.005),a+RW/2,C(x+.005)-.0025)];b.face(q if s>0 else q[::-1],'xj_gold')
        for y in RY:rafter(b,y,RH,XB,s)
    q=[(-RH,0,ZR),(-RH,YF,ZR),(RH,YF,ZR),(RH,0,ZR)];k=2.;b.face(q,OAK,[(0,.3),(YF/k,.3),(YF/k,.3+2*RH/k),(0,.3+2*RH/k)])
    for s in(-1,1):q=[(s*RH,0,ZR),(s*RH,YF,ZR),(s*RH,YF,C(RH)),(s*RH,0,C(RH))];uv=[(0,.6),(YF/k,.6),(YF/k,.9),(0,.9)];b.face(q if s<0 else q[::-1],OAK,uv if s<0 else uv[::-1])
    b2=B('ridge')
    for i in range(17):b2.lathe([(0,ZR-.004),(.052,ZR-.004)][::-1],'xj_down',14,0,.72+1.02*i);b2.lathe([(.07,ZR-.001),(.066,ZR-.008),(.052,ZR-.008)][::-1],'white',14,0,.72+1.02*i)
    for y in(2.17,3.30,9.48,14.6):b2.lathe([(0,ZR-.045),(.045,ZR-.04),(.055,ZR-.012),(.055,ZR)],'white',12,0,y)
    for x,y in((-2.9,6.9),(2.9,6.9),(-2.9,13.0),(2.9,13.0),(4.9,3.9),(-4.9,3.9),(4.9,10.1),(-4.9,10.1)):
        b2.push(Matrix.Translation((x,y,C(x)))@Matrix.Rotation(math.copysign(math.atan(.455),x),4,'Y'))
        if abs(x)>4:b2.lathe([(0,-.055),(.045,-.05),(.055,-.012),(.055,0)],'white',12)
        else:b2.box(-.05,.05,-.075,.075,-.045,0,'xj_paper','t');b2.box(-.03,.03,-.05,.05,-.047,-.045,'xj_grey','t')
        b2.pop()
    return b2
def side(b,s):
    """long wall: walnut piers, low panels, windows with a stone sill; boxing with air slots over them"""
    X=lambda x:s*x
    def fa(q,m,uv=None):b.face(q if s>0 else q[::-1],m,(uv if s>0 else uv[::-1]) if uv else None)        # points given for the +x side
    ZS=1.20+L0                                             # top of the sill
    P=[(0.,.50)]+[(y-.30,y+.30) for y in RY[4:0:-1]];W=[(a[1],c[0]) for a,c in zip(P,P[1:])]+[(P[-1][1],PC[1])]
    for y0,y1 in P:                                        # piers
        for a,c in cuts(y0,y1):fa([(X(XP),c,lev(a+.001,XP)),(X(XP),a,lev(a+.001,XP)),(X(XP),a,ZB),(X(XP),c,ZB)],WAL)
        for y,f in((y0,-1),(y1,1)):
            if y<.01:continue
            q=[(X(XP),y,ZS),(X(XW),y,ZS),(X(XW),y,ZB),(X(XP),y,ZB)];q=q if f*s<0 else q[::-1];b.face(q,WAL)
    x,y=PC;b.face([(X(x),y,LO),(X(XW),y,LO),(X(XW),y,ZB),(X(x),y,ZB)][::1 if s>0 else -1],WAL)                # broad front reveal
    for i,(y0,y1) in enumerate(W):
        for a,c in cuts(y0,y1):fa([(X(XP),c,lev(a+.001,XP)),(X(XP),a,lev(a+.001,XP)),(X(XP),a,ZS-.05),(X(XP),c,ZS-.05)],WAL)
        b.box(X(XP-.025),X(XW),y0,y1,ZS-.05,ZS,'xj_stone','sn'+('e' if s>0 else 'w'))
        f='xj_dfr';xf=XW-.07;H=ZB
        w=y1-y0;v=[y0,y0+.56,y1-.56,y1] if i<4 else [y0,y1-.62,y1]
        for q in v:
            d=.055 if q in(y0,y1) else .068;l,r=(q,q+2*d) if q==y0 else (q-2*d,q) if q==y1 else (q-d,q+d);b.box(X(xf),X(XW),l,r,ZS,H,f,'tb'+('e' if s>0 else 'w'))
        for z0,z1 in((ZS,ZS+.075),(H-.075,H)):b.box(X(xf+.002),X(XW),y0,y1,z0,z1,f,'ns'+('e' if s>0 else 'w'))
        for l,r in zip(v,v[1:]):                              # handles on the opening lights
            if r-l<.7:b.box(X(xf-.03),X(xf),r-.055,r-.035,.62+L0+.95,.62+L0+1.08,'xj_blk','e' if s>0 else 'w')
        xx=XW-.004;fa([(X(xx),y1,ZS),(X(xx),y0,ZS),(X(xx),y0,H),(X(xx),y1,H)],'in_sky')
        xx=XW-.022;u=.13*i;fa([(X(xx),y1-.03,ZS+.02),(X(xx),y0+.03,ZS+.02),(X(xx),y0+.03,H-.02),(X(xx),y1-.03,H-.02)],'ins_xijie_leaves',[(0,0),(1,0),(1,1),(0,1)] if (i+s)%2 else [(1,0),(0,0),(0,1),(1,1)])
        if (s,i) in((-1,3),(1,1)):b.box(X(XP+.05),X(XP+.15),y0+.02,y1-.02,H-.10,H,'xj_paper','t');b.box(X(XP+.09),X(XP+.105),y0+.03,y1-.03,H-.22,H-.10,'xj_paper','t')       # roller blind of two windows, photo 02
        if i<2:                                               # rails where the floor has risen towards the sill
            for z in(.18,.40,.62):b.tube((X(XP+.03),y0,ZS+z),(X(XP+.03),y1,ZS+z),.012,'xj_blk',6)
    # boxing
    k=SIZE[OAK];ye=PB[1]+(PC[1]-PB[1])*(XB-PB[0])/(PC[0]-PB[0])
    fa([(X(XB),ye,ZB),(X(XB),0,ZB),(X(XB),0,ZL),(X(XB),ye,ZL)],OAK);fa([(X(XB+.04),ye,ZL),(X(XB+.04),0,ZL),(X(XB),0,ZL),(X(XB),ye,ZL)][::-1],OAK)
    q=[(X(XB),0,ZB),(X(XB),ye,ZB),(X(PC[0]),PC[1],ZB),(X(XW),PC[1],ZB),(X(XW),0,ZB)];b.fill(q if s>0 else q[::-1],OAK)
    q=[(X(XB+.04),0,1.90),(X(PC[0]),0,1.90),(X(PC[0]),PC[1],1.90),(X(XB+.04),ye,1.90)];b.fill(q if s>0 else q[::-1],'xj_wall');fa([(X(XB+.04),0,1.90),(X(XB+.04),ye,1.90),(X(XB+.04),ye,ZL),(X(XB+.04),0,ZL)],'xj_wall');fa([(X(PC[0]),PC[1],1.90),(X(PC[0]),0,1.90),(X(PC[0]),0,C(PC[0])),(X(PC[0]),PC[1],C(PC[0]))],'xj_wall')
    b.box(X(XB-.018),X(XB),0,ye-.02,ZB,ZB+.045,OAK,('e' if s>0 else 'w'));b.box(X(XB-.018),X(XB),0,ye-.02,ZL-.10,ZL,OAK,('e' if s>0 else 'w'))
    for i,y in enumerate(RY):                                  # posts under the frames, air slots between them
        b.box(X(XB-.045),X(XB),y-RW/2,min(y+RW/2,ye-.02),ZB,ZL-.10,OAK,'t'+('e' if s>0 else 'w'))
        if i<5:
            a,c=RY[i+1]+RW/2+.05,y-RW/2-.05;xx=XB-.004;fa([(X(xx),c,1.72),(X(xx),a,1.72),(X(xx),a,1.94),(X(xx),c,1.94)],SLAT)
            for t in(.34,.67):b.box(X(xx-.004),X(xx),a+(c-a)*t-.012,a+(c-a)*t+.012,1.72,1.94,'xj_bronze','tb'+('e' if s>0 else 'w'))
            q=[(X(XB+.10),a-.2,1.915),(X(XB+.16),a-.2,1.915),(X(XB+.16),c+.2,1.915),(X(XB+.10),c+.2,1.915)];b.face(q if s>0 else q[::-1],'xj_cove')
            y0=(a+c)/2;q=[(X(6.62),y0-.55,ZB-.004),(X(6.62),y0+.55,ZB-.004),(X(6.82),y0+.55,ZB-.004),(X(6.82),y0-.55,ZB-.004)];b.face(q if s>0 else q[::-1],GSLAT)
    b.box(X(XB-.012),X(XB+.04),.03,ye-.06,ZB-.016,ZB-.0005,'xj_strip','t')
    for i,y in enumerate(RY[1:5]):                            # switches, thermostats; loudspeaker on the third frame
        z=1.45+L0+max(0,lev(y,XP)-LO)
        if z>.55:z=.95
        b.box(X(XP-.012),X(XP),y+.10,y+.19,z,z+.09,'xj_blk','e' if s>0 else 'w');b.box(X(XP-.014),X(XP),y-.13,y-.04,z,z+.09,'xj_paper','e' if s>0 else 'w');b.box(X(XP-.016),X(XP-.014),y-.115,y-.065,z+.04,z+.075,'xj_grey','e' if s>0 else 'w')
        if i in(1,3):b.push(Matrix.Translation((X(XP-.16),y,ZB-.13))@Matrix.Rotation(math.radians(s*-24),4,'Z'));b.box(-.13,.13,-.23,.23,-.11,.10,'xj_spk');b.pop()
    for y in(1.5,2.5,5.2,8.0):fa([(X(XB-.019),y+.08,ZL-.093),(X(XB-.019),y-.08,ZL-.093),(X(XB-.019),y-.08,ZL-.01),(X(XB-.019),y+.08,ZL-.01)],'xj_yel')      # small yellow notes on the lip
def dbl(b,x0,x1,zt,y):
    """dark red double door in a wall that faces -y, two by six raised panels a leaf"""
    f=.085
    for l,r in((x0,x0+f),(x1-f,x1)):b.box(l,r,y-.025,y+.10,0,zt,'xj_red','nb')
    b.box(x0+f,x1-f,y-.025,y+.10,zt-f,zt,'xj_red','new');xm=(x0+x1)/2
    for a,c in((x0+f,xm-.003),(xm+.003,x1-f)):
        b.face([(a,y+.06,0),(c,y+.06,0),(c,y+.06,zt-f),(a,y+.06,zt-f)],'xj_red2');w=(c-a-.05)/2;h=(zt-f-.10)/6
        for i in range(2):
            for j in range(6):
                l,z=a+.025+i*w+.035,.06+j*h+.03;r,t=l+w-.07,z+h-.06;q=.03;y1,y2=y+.06,y+.038
                O=[(l,y1,z),(r,y1,z),(r,y1,t),(l,y1,t)];I=[(l+q,y2,z+q),(r-q,y2,z+q),(r-q,y2,t-q),(l+q,y2,t-q)]
                for k in range(4):b.face([O[k],O[(k+1)%4],I[(k+1)%4],I[k]],'xj_red')
                b.face(I,'xj_red')
    b.box(xm-.012,xm+.012,y+.045,y+.06,0,zt-f,'xj_red','nb')
    for k in(-1,1):b.box(xm+k*.075-.018,xm+k*.075+.018,y+.02,y+.06,.92,1.14,'xj_gold','n');b.tube((xm+k*.075,y-.01,1.04),(xm+k*.19,y-.01,1.04),.009,'xj_gold',6)
def rear(b):
    b.at(0,0,0,180);x=lambda v:-v                            # looking at the wall: left = +x
    zc=lambda v:C(v);out=[(-XP,0),(XP,0),(XP,ZB),(XB+.04,ZB),(XB+.04,1.90),(PC[0],1.90),(PC[0],C(PC[0])),(0,C(0)),(-PC[0],C(PC[0])),(-PC[0],1.90),(-XB-.04,1.90),(-XB-.04,ZB),(-XP,ZB)]
    D=[(2.57,4.12,0,2.20),(-4.12,-2.57,0,2.20),(5.33,6.0,0,2.03),(-6.0,-5.33,0,2.03)];w='xj_wall'
    # wall cut into strips between the openings
    xs=sorted({-XP,XP,-4.31,4.31,-5.10,5.10,*[v for d in D for v in d[:2]]})
    def top(v):return ZB if abs(v)>XB+.041 else C(v)
    for a,c in zip(xs,xs[1:]):
        m=(a+c)/2;z0=max([d[3] for d in D if d[0]<=m<=d[1]] or [0])
        if a<-XB<c or a<XB<c:                                # end strip: steps down under the boxing
            s=1 if m>0 else -1;l=min(abs(a),abs(c));P=[(l,z0),(XP,z0),(XP,ZB),(XB,ZB),(XB,C(XB)),(l,C(l))];P=[(s*u,z) for u,z in P];b.fill([(u,0,z) for u,z in (P if s>0 else P[::-1])],w)
            Q=[(XB+.04,1.90),(PC[0],1.90),(PC[0],C(PC[0])),(XB,C(XB)),(XB,ZL),(XB+.04,ZL)];Q=[(s*u,z) for u,z in Q];b.fill([(u,0,z) for u,z in (Q if s>0 else Q[::-1])],w);continue
        if abs(a)>4.3 and abs(c)>4.3 and abs(a)<5.2 and abs(c)<5.2:    # shallow pilaster beside each door
            y=-.12;b.fill([(a,y,0),(c,y,0),(c,y,C(c)),(a,y,C(a))],w);b.face([(a,0,0),(a,y,0),(a,y,C(a)),(a,0,C(a))],w);b.face([(c,y,0),(c,0,0),(c,0,C(c)),(c,y,C(c))],w);continue
        P=[(a,0,z0),(c,0,z0),(c,0,C(c))]+([(0,0,C(0))] if a<0<c else [])+[(a,0,C(a))];b.fill(P,w)
    for x0,x1,_,z1 in D[:2]:
        dbl(b,x0+.001,x1-.001,z1-.001,.02)
    for x0,x1,_,z1 in D[2:]:                                 # narrow glazed cupboard in a grey frame
        for l,r in((x0,x0+.06),(x1-.06,x1)):b.box(l,r,-.02,.15,0,z1,'xj_trim','nb')
        b.box(x0+.06,x1-.06,-.02,.15,z1-.06,z1,'xj_trim','new');b.box(x0+.06,x1-.06,-.01,.15,0,.10,'xj_trim','new');b.face([(x0+.06,.12,.1),(x1-.06,.12,.1),(x1-.06,.12,z1-.06),(x0+.06,.12,z1-.06)],'xj_cab')
        m=(x0+x1)/2;panel(b,m-.13,m+.13,1.70,1.84,.12,.02,'xj_sred');panel(b,m-.15,m+.15,1.38,1.60,.12,.012,'xj_yel');b.box(m-.13,m+.13,.105,.108,1.49,1.51,'xj_sred','nbtew');panel(b,m-.09,m+.09,1.17,1.33,.12,.01,'xj_paper')
    # grille under the ridge
    panel(b,-1.69,1.69,3.71,4.16,0,.03,'xj_grey');b.face([(-1.67,-.032,3.73),(1.67,-.032,3.73),(1.67,-.032,4.14),(-1.67,-.032,4.14)],GSLAT)
    for i in range(1,8):u=-1.67+3.34*i/8;b.box(u-.006,u+.006,-.036,-.032,3.73,4.14,'xj_grey','nbt')
    # clock, camera, exit signs with emergency lamps, alarms, loudspeakers, notices
    sgn(b,'clock',-.19,.19,2.40,2.78,-.045);b.box(-.17,.17,-.04,0,2.42,2.76,'xj_grey','n');b.box(-.05,.05,-.10,0,2.16,2.25,'xj_blk','n');b.tube((0,-.012,2.25),(0,-.012,2.42),.01,'xj_blk',6)
    for k in(-1,1):
        u=k*3.44;b.box(u-.18,u+.18,-.035,0,2.31,2.41,'xj_blk','n');sgn(b,'exit',u-.18,u+.18,2.31,2.41,-.038);emer(b,k*2.82,2.38,0)
        b.box(k*1.72-.045,k*1.72+.045,-.05,0,2.36,2.47,'xj_sred','n');b.box(k*4.70-.23,k*4.70+.23,-.34,-.13,2.50,2.76,'xj_spk');b.box(k*4.70-.02,k*4.70+.02,-.13,-.12,2.6,2.7,'xj_blk','n')
        panel(b,k*2.33-.08,k*2.33+.08,1.36,1.62,0,.008,'xj_paper');panel(b,k*2.33-.08,k*2.33+.08,1.36,1.43,0,.009,'xj_grey' if k<0 else 'xj_board')
        b.box(k*2.10-.045,k*2.10+.045,-.012,0,1.36,1.45,'xj_paper','n')
    panel(b,.60,.78,1.50,1.58,0,.006,'xj_sred');panel(b,.66,.73,1.36,1.45,0,.03,'xj_sred');panel(b,.76,.86,1.36,1.46,0,.006,'xj_sred');panel(b,1.80,1.99,1.38,1.49,0,.02,'xj_blk');b.face([(1.815,-.021,1.395),(1.975,-.021,1.395),(1.975,-.021,1.475),(1.815,-.021,1.475)],'xj_blue')
    for a,c in((-2.57,2.57),(4.12,4.31),(-4.31,-4.12),(5.10,5.33),(-5.33,-5.10),(6.0,XP),(-XP,-6.0)):b.box(a,c,-.012,0,0,.08,'xj_skirt','nb')
    for k in(-1,1):b.box(k*4.31,k*5.10,-.132,-.12,0,.08,'xj_skirt','nb')
    b.pop()
def emer(b,x,z,y):
    """emergency light: white box with two lamps on top"""
    b.box(x-.13,x+.13,y-.05,y,z-.06,z+.06,'xj_paper','n')
    for k in(-1,1):b.push(Matrix.Translation((x+k*.075,y-.05,z+.10))@Matrix.Rotation(math.radians(90),4,'X'));b.lathe([(.028,-.03),(.045,.03),(.038,.032),(0,.030)],'xj_paper',12);b.pop()
def wdoor(b,x0,x1,zt,split=None):
    """white door on a wall facing -y (local z from LO)"""
    f=.05;z=LO
    for l,r in((x0,x0+f),(x1-f,x1)):b.box(l,r,-.035,0,z,zt,'xj_trim','nb')
    b.box(x0+f,x1-f,-.035,0,zt-f,zt,'xj_trim','new')
    L=[(x0+f,x1-f)] if split is None else [(x0+f,split-.004),(split+.004,x1-f)]
    for a,c in L:b.box(a+.004,c-.004,-.02,0,z+.01,zt-f-.004,'xj_door','n')
    a,c=L[0]
    for zz in(z+.3,z+1.1,z+1.85):b.box(c-.012,c+.006,-.028,-.02,zz,zz+.10,'xj_blk','n')
    h=a+.07;b.box(h-.022,h+.022,-.026,-.02,z+.96,z+1.12,'xj_alu','n');b.tube((h,-.055,z+1.0),(h+.12,-.055,z+1.0),.009,'xj_alu',6);b.tube((h,-.02,z+1.0),(h,-.055,z+1.0),.009,'xj_alu',6);b.lathe([(0,0)],'xj_alu',6) if 0 else None
    return a,c
def gboard(b,x0,x1,z0,z1):
    """two green leaves that slide past each other, black frame, chalk rail, white lamp bar above"""
    f=.05;m=(z0+z1)/2+.02
    for l,r in((x0,x0+f),(x1-f,x1)):b.box(l,r,-.13,0,z0,z1,'xj_blk','n')
    b.box(x0+f,x1-f,-.13,0,z1-f,z1,'xj_blk','new');b.box(x0+f,x1-f,-.13,0,z0,z0+f,'xj_blk','new');b.box(x0+.02,x1-.02,-.20,-.13,z0+.005,z0+.03,'xj_blk','n')
    b.face([(x0+f,-.06,m),(x1-f,-.06,m),(x1-f,-.06,z1-f),(x0+f,-.06,z1-f)],'xj_board');b.face([(x0+f,-.10,z0+f),(x1-f,-.10,z0+f),(x1-f,-.10,m),(x0+f,-.10,m)],'xj_board');b.box(x0+f,x1-f,-.11,-.05,m-.02,m+.025,'xj_blk','new')
    b.box(x0+.06,x0+.22,-.19,-.14,z0+.03,z0+.065,'xj_board','b');b.box(x0+.25,x0+.30,-.18,-.15,z0+.03,z0+.045,'xj_paper','b')
    b.box(x0-.06,x1+.06,-.42,-.32,z1+.20,z1+.28,'xj_paper','');xm=(x0+x1)/2
    for k in(-.45,.45):b.box(xm+k-.02,xm+k+.02,-.34,0,z1+.255,z1+.285,'xj_paper','n')
def screen(b):
    """video wall of 2 x (3 x 3) panels showing the slide twice"""
    x0,x1=-3.63,3.76;c=(x0+x1)/2;pw,ph=1.2097,.6805;z0=1.33+L0+.045;W,H=3*pw,3*ph;w=2*W+.05;y=YF-.10
    x0,x1=c-w/2-.05,c+w/2+.05;b.box(x0,x1,y,YF,z0-.05,z0+H+.05,'xj_blk','n')
    for k,a in enumerate((c-W-.025,c+.025)):
        yy=y-.004;b.face([(a,yy,z0),(a+W,yy,z0),(a+W,yy,z0+H),(a,yy,z0+H)],'xj_screen');sgn(b,'slide',a,a+W,z0,z0+H,yy-.005)
        for i in(1,2):b.box(a+i*pw-.0025,a+i*pw+.0025,yy-.008,yy-.007,z0,z0+H,'xj_blk','nbtew');b.box(a,a+W,yy-.008,yy-.007,z0+i*ph-.0025,z0+i*ph+.0025,'xj_blk','nbtew')
def front(b):
    w='xj_wall';b.fill([(-PA[0],YF,LO),(PA[0],YF,LO),(PA[0],YF,C(PA[0])),(0,YF,C(0)),(-PA[0],YF,C(PA[0]))],w);screen(b)
    for x in(-3.08,-1.85,-.61,.60,1.82,3.03):                # white perforated grilles low in the wall
        b.face([(x-.17,YF-.004,L0+.13),(x+.17,YF-.004,L0+.13),(x+.17,YF-.004,L0+.79),(x-.17,YF-.004,L0+.79)],DOTS,[(0,0),(1.5,0),(1.5,2.75),(0,2.75)])
        for l,r in((x-.178,x-.172),(x+.172,x+.178)):b.box(l,r,YF-.006,YF-.003,L0+.122,L0+.798,'xj_skirt','n')
        for l,r in((L0+.122,L0+.128),(L0+.792,L0+.798)):b.box(x-.172,x+.172,YF-.006,YF-.003,l,r,'xj_skirt','n')
    b.box(-PA[0],PA[0],YF-.012,YF,LO,LO+.09,'xj_skirt','nbew')
    b.box(-3.92,-3.80,YF-.012,YF,L0+1.22,L0+1.34,'xj_paper','n')
    for k in(-1,1):                                          # dome cameras beside the screen
        x=k*4.0;b.box(x-.07,x+.07,YF-.16,YF,L0+2.38,L0+2.44,'xj_paper','n');b.cyl(.055,L0+2.28,L0+2.38,'xj_blk',x,YF-.10,12,False);b.ball(.055,x,YF-.10,L0+2.28,'xj_blk',10)
    a1=math.degrees(math.atan2(PB[1]-PA[1],PB[0]-PA[0]));l1=math.hypot(PB[0]-PA[0],PB[1]-PA[1]);a2=math.degrees(math.atan2(PC[1]-PB[1],PC[0]-PB[0]));l2=math.hypot(PC[0]-PB[0],PC[1]-PB[1])
    for s in(1,-1):
        for (P,Q,a,l,k) in((PA,PB,a1,l1,0),(PB,PC,a2,l2,1)):
            o=P if s>0 else (-Q[0],Q[1]);b.at(*o,0,a if s>0 else -a);zl,zr=(C(P[0]),C(Q[0])) if s>0 else (C(Q[0]),C(P[0]));b.fill([(0,0,LO),(l,0,LO),(l,0,zr),(0,0,zl)],w);T=(lambda u,v:(u,v)) if s>0 else (lambda u,v:(l-v,l-u))
            if k==0:b.box(0,l,-.012,0,LO,LO+.09,'xj_skirt','nbew');gboard(b,*T(.20,1.77),L0+.88,L0+2.83)
            elif s>0:
                x0,x1=.70,1.52;p,q=wdoor(b,x0,x1,L0+2.34);m=(p+q)/2;sgn(b,'room',m-.13,m+.13,L0+1.80,L0+1.91,-.0255)
                for u,v in((0,x0),(x1,l)):b.box(u,v,-.012,0,LO,LO+.09,'xj_skirt','nbew')
                emer(b,1.80,L0+2.30,0)
            else:
                x0,x1=T(.06,1.24);wdoor(b,x0,x1,L0+2.20,x0+.78)
                for u,v in((0,x0),(x1,l)):b.box(u,v,-.012,0,LO,LO+.09,'xj_skirt','nbew')
                m=x0+.62;b.box(m-.18,m+.18,-.035,0,L0+2.32,L0+2.42,'xj_blk','n');sgn(b,'exit',m-.18,m+.18,L0+2.32,L0+2.42,-.038);emer(b,.52,L0+2.36,0)
                for u,v,z0,z1,mm in((.10,.20,2.20,2.31,'xj_sred'),(.10,.20,2.06,2.16,'xj_sred'),(.66,.82,1.50,1.66,'xj_pur'),(.62,.80,1.22,1.36,'xj_paper'),(.28,.44,1.33,1.40,'xj_sred'),(.32,.46,1.18,1.28,'xj_sred')):panel(b,u,v,L0+z0,L0+z1,0,.012,mm)
            b.pop()
        # two-box loudspeaker hung before the wall
        b.push(Matrix.Translation((s*4.36,15.02,L0+2.70))@Matrix.Rotation(math.radians(s*4),4,'Z'))
        for z0,z1,d in((.0,.328,3),(.332,.66,0)):
            b.push(Matrix.Rotation(math.radians(d),4,'X'));b.box(-.38,.38,-.22,.22,z0,z1,'xj_spk');b.box(-.36,.36,-.226,-.22,z0+.02,z1-.02,'xj_spk','n');b.box(.30,.34,-.229,-.226,z1-.09,z1-.05,'xj_paper','n');b.pop()
        for x in(-.3,.3):b.tube((x,0,.66),(x,0,C(4.5)-L0-2.70),.006,'xj_blk',5)
        b.box(-.34,.34,-.03,.03,.68,.72,'xj_blk');b.pop()
def floor(b):
    """steps run straight across the middle block and the aisles, then turn forward with the side blocks"""
    X=[-XP,-XE,XE,XP];H=lambda y:[(x,y+(WS if abs(x)>XE+.1 else 0)) for x in X];y=EDGE[-1][0];h=H(y)
    P=h+[(XP,PC[1]),PC,PB,PA,(-PA[0],PA[1]),(-PB[0],PB[1]),(-PC[0],PC[1]),(-XP,PC[1])];b.fill([(x,y,LO) for x,y in P],PVC);p=[(x,0) for x in X]
    for y,u,l in EDGE:
        q=H(y)
        for i in range(3):
            A,B_,C_,D=p[i],p[i+1],q[i+1],q[i];b.face([(*A,u),(*B_,u),(*C_,u),(*D,u)],PVC);b.face([(*C_,l),(*D,l),(*D,u),(*C_,u)],PVC)
            n=(V(C_)-V(D)).normalized();n=V((-n.y,n.x));e=lambda P,o,z:(P[0]+n.x*o,P[1]+n.y*o,z)       # metal edge
            b.face([e(D,-.030,u+.003),e(C_,-.030,u+.003),e(C_,.003,u+.003),e(D,.003,u+.003)],'xj_alu');b.face([e(C_,.003,u-.014),e(D,.003,u-.014),e(D,.003,u+.003),e(C_,.003,u+.003)],'xj_alu')
        p=q
    # welded joints of the sheet, thin and dark
    for p,q in(((-6.4,13.84),(-2.3,15.65)),((6.4,13.84),(2.3,15.65)),((-7.0,13.35),(7.0,13.35))):
        d=V((q[0]-p[0],q[1]-p[1],0)).normalized();n=V((-d.y,d.x,0))*.003;p,q=V((*p,LO+.002)),V((*q,LO+.002));b.face([p-n,q-n,q+n,p+n],'xj_edge')
    for s in(-1,1):
        for y in(14.6,11.35,7.26,3.45):
            z=lev(y,3.6)+.004;x=s*3.50;r=.125;b.face([(x+r,y+r,z),(x-r,y+r,z),(x-r,y-r,z),(x+r,y-r,z)],'ins_xijie_floor',[(0,0),(1,0),(1,1),(0,1)])
def console(b):
    """teacher's desk left of the axis: brown top on a black cabinet, monitor on an arm; lectern right of it; covered instrument in the corner"""
    b.at(-2.0,16.25,LO,180)                                   # local -y looks at the hall? no: local +y -> the hall
    b.box(-.92,.92,-.36,.38,.80,.835,'in_xijie_desk','');b.box(-.55,.62,-.20,.24,.10,.72,'xj_blk','');b.box(-.50,.57,-.16,.20,0,.10,'xj_skirt','tb')
    for x in(-.72,.76):b.box(x-.03,x+.03,-.04,.04,.03,.80,'xj_blk','tb');b.box(x-.03,x+.03,-.32,.34,0,.035,'xj_blk','b')
    sgn(b,'seal',0,0,0,0,0) if 0 else None
    # monitor: back towards the hall
    b.push(Matrix.Translation((-.32,.10,0))@Matrix.Rotation(math.radians(8),4,'Z'));b.box(-.30,.30,.0,.035,1.02,1.40,'xj_blk');b.box(-.17,.17,.035,.06,1.10,1.33,'xj_skirt','s');b.face([(-.29,-.001,1.03),(.29,-.001,1.03),(.29,-.001,1.39),(-.29,-.001,1.39)],'xj_screen');b.pop()
    b.tube((-.32,.17,1.2),(-.52,.26,1.05),.018,'xj_blk',8);b.tube((-.52,.26,1.05),(-.66,.28,.84),.02,'xj_blk',8);b.cyl(.05,.835,.87,'xj_blk',-.66,.28,12)
    b.box(-.50,-.05,-.27,-.12,.835,.852,'xj_blk','b');b.box(.02,.08,-.25,-.15,.835,.86,'xj_blk','b');b.box(.30,.62,-.28,-.05,.835,.85,'xj_paper','b');b.box(.60,.78,.05,.20,.835,.90,'xj_sred','b');b.box(.34,.52,.10,.22,.835,.895,'xj_paper','b');b.box(-.88,-.70,-.25,-.10,.835,.845,'xj_blk','b')
    b.pop()
    # office chair of the teacher
    b.at(-1.75,16.95,LO,8);b.cyl(.03,.10,.44,'xj_blk',0,0,8,False)
    for k in range(5):a=2*math.pi*k/5;b.tube((0,0,.10),(.27*math.cos(a),.27*math.sin(a),.05),.018,'xj_blk',5);b.ball(.03,.27*math.cos(a),.27*math.sin(a),.03,'xj_blk',6)
    b.box(-.24,.24,-.24,.22,.44,.50,'xj_skirt');b.box(-.21,.21,.22,.26,.56,1.0,'xj_skirt');b.box(-.03,.03,.20,.25,.47,.60,'xj_blk','tb');b.pop()
    # lectern, dark red, with the seal
    b.at(1.55,16.2,LO,180)
    b.xz([(-.30,.0),(.30,.0),(.30,.06),(.25,.10),(.25,.94),(.33,1.0),(.33,1.05),(-.33,1.05),(-.33,1.0),(-.25,.94),(-.25,.10),(-.30,.06)],-.21,.21,'xj_lect');b.face([(-.33,-.24,1.055),(.33,-.24,1.055),(.33,.24,1.13),(-.33,.24,1.13)],'xj_lect');b.face([(.33,.24,1.05),(-.33,.24,1.05),(-.33,.24,1.13),(.33,.24,1.13)],'xj_lect')
    b.face([(.17,.215,.40),(-.17,.215,.40),(-.17,.215,.74),(.17,.215,.74)],'ins_xijie_seal',[(0,0),(1,0),(1,1),(0,1)]);b.tube((.10,.12,1.09),(.10,.06,1.32),.007,'xj_blk',6);b.ball(.022,.10,.055,1.335,'xj_blk',8);b.pop()
    # upright thing under a dark red velvet cover, front left corner (instrument; not visible what)
    b.at(-6.05,14.28,LO,23);n=12
    def ring(w,d,h,f,oy=0):
        c=[(-w,-d),(w,-d),(w,d),(-w,d)];o=[]
        for i in range(4):
            a,e=c[i],c[(i+1)%4]
            for j in range(n):t=j/n;k=1+f*math.sin(j*2.6+i*1.7);o.append(((a[0]+(e[0]-a[0])*t)*k,(a[1]+(e[1]-a[1])*t)*k+oy,h))
        return o
    A=[ring(.80,.335,.03,.022),ring(.785,.325,.45,.014),ring(.77,.32,.80,.006),ring(.72,.25,1.12,.002,.05),ring(.66,.20,1.30,0,.09),ring(.60,.16,1.325,0,.09)]
    for q,r in zip(A,A[1:]):
        for i in range(len(q)):j=(i+1)%len(q);b.face([q[i],q[j],r[j],r[i]],'xj_velvet',None,True)
    b.fill(A[-1],'xj_velvet');b.pop()
def hp(cam,h,p,d=8):
    h,p=math.radians(h),math.radians(p);return (cam[0]+d*math.sin(h)*math.cos(p),cam[1]+d*math.cos(h)*math.cos(p),cam[2]+d*math.sin(p))
CAMS={'01':((-.29,.97,1.70),.8,-3.7,51.6),'02':((.05,17.3,.59),181.2,4.0,50.9),'06':((-5.265,1.653,1.729),31.385,-.61,52.17),'22':((-3.628,.207,1.709),27.18,-3.15,41.13)}      # solved cameras of the photographs, for --cam
def build():
    R=Room('xijie','西阶梯教室',spawn=(3.72,1.86,0,-10))
    b=B('roof');r=ceiling(b);R.add(b,r)
    for s in(-1,1):b=B('side%d'%s);side(b,s);R.add(b)
    b=B('ends');rear(b);front(b);R.add(b);b=B('floor');floor(b);R.add(b);b=B('front');console(b);R.add(b)
    rnd=np.random.default_rng(3);jit=lambda a:float(rnd.uniform(-a,a))
    def seat(x,y,z,r):R.put('chair',x,y,z,r+jit(5))
    for y,z in zip(ROW,LEV):
        for k in(-1,0,1):R.put('desk',2.176*k,y,z)
        for i in range(5):R.put('leg' if i else 'legE',-3.02+1.44*i,y,z);R.put('flap',-3.02+1.44*i,y,z)       # nine seats: a foot and a socket lid for every two
        for i in range(9):seat(-2.66+.72*i,y-.425+jit(.02),z,0)
        for s in(-1,1):                                      # side blocks, turned by 15 degrees
            a=s*math.degrees(TA);P=lambda t,d:(s*(4.09+t*math.cos(TA)+d*math.sin(TA)),y+.20+t*math.sin(TA)-d*math.cos(TA))
            for t in(.65,1.95):
                q=P(t,0);R.put('deskS',*q,z,a);R.put('legS',*q,z,a);R.put('flap',*q,z,a)
                for o in(-.325,.325):seat(*P(t+o,.425+jit(.02)),z,a)
    for k in range(5):
        y=RY[k]-PITCH/2+.10
        for s in(1,-1):
            for n,x in(('lampA',XA),('lampB',XO)):R.put(n,s*x,y,ZLAMP,0 if s>0 else 180);R.lamp((s*x,y,ZLAMP-.02),38,(LL-.1,LWD-.03),kind='area',color=(1,.93,.80))
            a,c=RY[k+1]+.2,RY[k]-.2;R.lamp((s*(XB+.10),(a+c)/2,2.035),18,(.05,c-a),kind='area',dir=(0,0,1),color=(1,.93,.56))
    for i in range(4):R.lamp((0,2.2+4.4*i,ZR-.02),14,(.12,3.8),kind='area',color=(1,.86,.62))
    for s in(-1,1):
        for y in(3.9,11.4):R.lamp((s*(XB+.08),y,ZB-.02),16,(.07,7.2),kind='area',color=(1,.90,.74))
    R.lamp((0,YF-.18,1.45+L0+1.),30,(6.8,1.9),kind='area',dir=(0,-1,0),color=(.82,.95,1))
    for s in(-1,1):R.lamp((s*4.55,16.75,L0+3.02),10,(1.2,.08),kind='area',color=(1,.95,.85),dir=(s*.50,.45,-.8))
    P=[(0.,.50)]+[(y-.30,y+.30) for y in RY[4:0:-1]];W=[(a[1],c[0]) for a,c in zip(P,P[1:])]+[(P[-1][1],PC[1])];x=XW-.10
    for y0,y1 in W:
        a,c,z0,z1=y0+.12,y1-.12,.30+.09,1.52
        R.window([(x,c,z0),(x,a,z0),(x,a,z1),(x,c,z1)],1.);R.window([(-x,a,z0),(-x,c,z0),(-x,c,z1),(-x,a,z1)],1.)
        for q in([(x,a,z0),(x,c,z0),(x,c,z1),(x,a,z1)],[(-x,c,z0),(-x,a,z0),(-x,a,z1),(-x,c,z1)]):R.window(q,.45)          # daylight on the creeper itself, so that it is dark at night
    for s in(-1,1):R.exit(min(s*2.62,s*4.08),max(s*2.62,s*4.08),0,.6,0)
    c=(0,1.0,1.65);R.view('后排全景',c,hp(c,.0,-3.7),52);c=(.05,17.0,LO+1.6);R.view('讲台回望',c,hp(c,181,3.5),52)
    c=(-3.72,1.2,1.65);R.view('过道台阶',c,hp(c,24,-7),50);c=(-3.75,2.4,1.55);R.view('窗边课桌',c,hp(c,42,-3),54)
    c=(-3.4,14.3,LO+1.6);R.view('前排看窗',c,hp(c,142,2),56);c=(1.2,13.75,LO+1.6);R.view('讲台',c,hp(c,-22,1),58)
    return R
