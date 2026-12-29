"""荷塘月色 (moon lute with gears) before the primary school: a toothed wheel as the moon, a star of steel plates and a stepped hub in it, the lute's neck above with its peg box bent forward, harp-like wings at both sides.
Lengths in wheel radii R, read from two photos (mp019 from the front right, mp020 from the front left) with the perspective taken out; R = .70 m from the photographer's eye height (about +-15 %). The back is not in any photo: plain, same outline.
Photographers' cameras for scview: mp019 --cam 1.47,-3.49,1.64 --look=-0.3,0.628,3.849 --lens 27.2; mp020 --cam=-5.77,-4.8,1.77 --look=-2.095,-1.786,3.336 --lens 43.1
All hard geometry.  blender -b -P blender/sc_moonlight.py"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import a_monuments as MO
from collections import defaultdict
MO.L=1;R=.70;DZ=.5;ZB=1.0+DZ;ZC=ZB+1.27*R
b=kit.B('m');W=lambda x,y,z:(x*R,y*R,ZC+z*R)
def quad(q,m):MO.tri(b,q,[(0,1,2),(0,2,3)],m,False)
def pol(r,a):return r*math.sin(a),r*math.cos(a)      # clockwise from the top, seen from the front
def rev(prof,m,c=(0,0),n=40,a0=0,a1=360):
    """turned part about the wheel's axis; prof = [(radius, y)] from the back rim over the front to the middle"""
    A_=np.radians(np.linspace(a0,a1,n+1));ms=m if isinstance(m,list) else [m]*(len(prof)-1)
    for (r0,y0),(r1,y1),mm in zip(prof,prof[1:],ms):
        for a,e in zip(A_,A_[1:]):
            p=[W(c[0]+pol(r,t)[0],y,c[1]+pol(r,t)[1]) for r,y,t in((r0,y0,a),(r1,y1,a),(r1,y1,e),(r0,y0,e))]
            if r1<1e-6:MO.tri(b,[p[0],p[1],p[3]],[(0,1,2)],mm,False)
            elif r0<1e-6:MO.tri(b,[p[0],p[1],p[2]],[(0,1,2)],mm,False)
            else:quad(p,mm)
def plate(poly,y0,y1,m,ms=None,holes=()):b.xz([(x*R,ZC+z*R) for x,z in poly],y0*R,y1*R,m,[[(x*R,ZC+z*R) for x,z in h] for h in holes],ms)
def bar(p,q_,r,m,n=8,r2=None):b.tube(W(*p),W(*q_),r*R,m,n,None if r2 is None else r2*R)
def rib(pts,nor,w,t,m,n=None):
    p=spline(np.array(pts,float),n) if n else np.array(pts,float);N_=[nor]*len(p) if np.ndim(nor)==1 else spline(np.array(nor,float),len(p));w=np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,np.size(w)),np.atleast_1d(w))
    MO.ribbon(b,[W(*q) for q in p],[tuple(v) for v in N_],[v*R for v in w],t*R,m)
def cube(x0,x1,y0,y1,z0,z1,m,c=.012):
    c*=R;x0,x1,y0,y1=[v*R for v in(x0,x1,y0,y1)];z0,z1=ZC+z0*R,ZC+z1*R;L_=[(0,z0),(0,z1-c),(c,z1)];S_=[[(x0+d,y0+d,z),(x1-d,y0+d,z),(x1-d,y1-d,z),(x0+d,y1-d,z)] for d,z in L_]
    for A_,B_ in zip(S_,S_[1:]):
        for i in range(4):k=(i+1)%4;quad([A_[i],A_[k],B_[k],B_[i]],m)
    quad(S_[-1],m);quad(S_[0][::-1],m)
def slabx(poly,x0,x1,m,me=None):
    """side outline [(y,z)] pulled along x"""
    if sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
    b.face([W(x1,y,z) for y,z in poly],me or m);b.face([W(x0,y,z) for y,z in poly][::-1],me or m)
    for a,c in zip(poly,poly[1:]+poly[:1]):quad([W(x0,*a),W(x0,*c),W(x1,*c),W(x1,*a)],m)
# ------------------------------------------------------------ the wheel: flat gold ring, a lower band behind it that carries 56 teeth
YF,YB=-.115,.115
RI=.735;rev([(RI,YB),(RI,YF+.012),(RI+.012,YF),(.885,YF)],['gi','gi','g'],n=72);rev([(.885,YB),(RI,YB)],'gd',n=60)
nt=56;dt=2*math.pi/nt
for i in range(nt):                                     # one sector each: tooth flush with the ring's face, half a round-bottomed gap at both sides
    a=dt*(i+.5);P_=lambda r,t:pol(r,a+t);g_=.40*dt;o=[P_(.885,-dt/2),P_(.905,-dt/2),P_(.910,-dt*.40),P_(.928,-dt*.315),P_(.985,-dt*.300),P_(1.,-dt*.255),P_(1.,dt*.255),P_(.985,dt*.300),P_(.928,dt*.315),P_(.910,dt*.40),P_(.905,dt/2),P_(.885,dt/2)];plate(o[::-1],YF,YB-.01,'g','tb')
for i in range(28):                                     # rivets
    a=2*math.pi*(i+.5)/28;c=pol(.765,a);rev([(.010,YF),(.009,YF-.010),(0,YF-.012)],'gd',c,6)
rev([(RI,.06),(RI,-.045),(.700,-.045),(.700,.06)],['gd','cu','gi'],n=56);rev([(.700,.06),(RI,.06)],'gd',n=40)
# star: ten pale steel plates that widen to the rim, ten smaller ones on the hub between them, open three-cornered windows, thin bronze straps
nk=10;d=2*math.pi/nk
def pane(o,k=.017):
    c=np.mean(o,0);n=len(o);L_=[]
    for i in range(n):
        p,a_,e_=np.array(o[i]),np.subtract(o[i],o[i-1]),np.subtract(o[(i+1)%n],o[i]);na=unit([-a_[1],a_[0]]);ne=unit([-e_[1],e_[0]]);na=na*np.sign(na@(c-p));ne=ne*np.sign(ne@(c-p));L_.append(tuple(p+(na+ne)*k/max(1+na@ne,.35)))
    plate(o,-.050,-.012,'cu','cu',[L_]);plate(L_,-.036,-.018,'st')
for i in range(nk):
    a=d*(i+.08);pane([pol(.430,a-.075*d),pol(.703,a-.335*d),pol(.706,a),pol(.703,a+.335*d),pol(.430,a+.075*d)][::-1]);a+=d/2;pane([pol(.36,a-.30*d),pol(.455,a-.24*d),pol(.530,a-.05*d),pol(.480,a+.20*d),pol(.36,a+.30*d)][::-1])
    p,q_=pol(.52,a-.04*d),pol(.703,a-.02*d);bar((p[0],-.03,p[1]),(q_[0],-.03,q_[1]),.010,'cu',5)
# hub: stepped discs coming forward
HC=(0,.05);rev([(.36,.10),(.36,-.13),(.350,-.14),(.315,-.14),(.315,-.165),(.305,-.172),(.262,-.172),(.262,-.15),(.245,-.15),(.245,-.19),(.235,-.198),(.205,-.198),(.205,-.10),(.150,-.10),(.150,-.30),(.142,-.31),(.115,-.31),(.115,-.36),(.105,-.37),(.082,-.37),(.082,-.43),(.074,-.44),(.045,-.44),(.045,-.47),(.028,-.48),(0,-.48)],['hb','h2','h1','hd','h1','h1','hd','hd','h2','h1','h1','hd','hd','hb','h2','h1','hd','h2','h1','hd','h2','h1','hd','h1','h1'],HC,44);rev([(0,.10),(.36,.10)],'hd',HC,24)
for i in range(72):                                    # milled edge
    a=2*math.pi*i/72;c=pol(.362,a);p=[(c[0]+s*math.cos(a)*.007,HC[1]+c[1]-s*math.sin(a)*.007) for s in(-1,1)];q=[W(p[0][0],-.12,p[0][1]),W(p[1][0],-.12,p[1][1]),W(p[1][0],-.06,p[1][1]),W(p[0][0],-.06,p[0][1])];quad(q if np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))@np.array([c[0],0,c[1]])>0 else q[::-1],'hd')
# wreath with its small plate above the hub
cz=.69;plate([(-.10,.45),(.10,.45),(.115,.62),(.115,.84),(.07,.92),(-.07,.92),(-.115,.84),(-.115,.62)],-.21,-.10,'g','gd',[[pol(.062,-t)[0:1]+(cz+pol(.062,-t)[1],) for t in np.linspace(0,2*math.pi,17)[:-1]]]);rev([(.085,-.21),(.082,-.235),(.062,-.235),(.062,-.12),(0,-.12)],['h1','g','h2','hd'],(0,cz),20)
for i in range(15):                                    # swirling bent leaves
    a=2*math.pi*i/15;p=lambda r,s:(pol(r,a+s)[0],cz+pol(r,a+s)[1]);A_,B_,C_,D_=p(.150,-.20),p(.232,.10),p(.312,.62),p(.185,.34);y=-.165
    q=[W(A_[0],y,A_[1]),W(B_[0],y-.045,B_[1]),W(C_[0],y-.015,C_[1]),W(D_[0],y+.02,D_[1])];m_=np.mean(q,0)-(0,.030*R,0)
    for k in range(4):t=[q[k],q[(k+1)%4],m_];nn=np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0]));MO.tri(b,t if nn[1]<0 else t[::-1],[(0,1,2)],'gl' if k<2 else 'gd',False)
rev([(.25,-.10),(.25,-.15),(.13,-.165)],['gd','hd'],(0,cz),24)
# clamps at three and nine o'clock
for s in(-1,1):
    x0,x1=sorted((s*.72,s*1.10));cube(x0,x1,-.150,.14,-.10,.12,'g');x0,x1=sorted((s*1.00,s*1.12));cube(x0,x1,-.21,.10,-.13,.15,'gd')
    for z in(-.06,.08):rev([(.026,-.21),(.024,-.235),(0,-.24)],'h1',(s*1.06,z),8)
    bar((s*1.10,-.06,.02),(s*1.22,-.06,.02),.045,'h2',10);bar((s*1.15,-.12,.02),(s*1.15,.0,.02),.055,'h1',10)
# post from the hub to the block
def turn(prof,m,x=0,y=0,n=16):
    ms=m if isinstance(m,list) else [m]*(len(prof)-1)
    for (r0,z0),(r1,z1),mm in zip(prof,prof[1:],ms):b.lathe([(r0*R,ZC+z0*R),(r1*R,ZC+z1*R)],mm,n,x*R,y*R)
turn([(0,-.28),(.0,-.29)],'g');turn([(.10,-1.27),(.10,-1.02),(.125,-1.02),(.125,-.97),(.095,-.95),(.095,-.62),(.115,-.62),(.115,-.32),(.09,-.30),(0,-.30)],['h2','gd','g','gd','h2','gd','g','gd','gd'],0,-.16,18);cube(-.125,.125,-.30,-.05,-.76,-.70,'gd');cube(-.10,.10,-.30,-.05,-.93,-.76,'g');rib([(-.17,-.30,-.68),(-.05,-.33,-.655),(.06,-.32,-.67)],(0,-.3,1),.10,.02,'g',7)
# thin ring segments round the wheel and their stub posts
def arc(r,a0,a1,w,t,m,y=0,n=20):A_=np.radians(np.linspace(a0,a1,n));MO.ribbon(b,[W(pol(r,a)[0],y,pol(r,a)[1]) for a in A_],[(math.sin(a),0,math.cos(a)) for a in A_],w*R,t*R,m)
for s in(-1,1):
    for a0,a1,r in((12,40,1.10),(46,70,1.15)):arc(r,s*a0,s*a1,.10,.022,'g' if a0<20 else 'gd',-.02,10);a=rad(s*(a0+4));p,q_=pol(.99,a),pol(r,a);bar((p[0],-.02,p[1]),(q_[0],-.02,q_[1]),.018,'gd',6)
    arc(1.20,s*100,s*166,.10,.022,'gd',-.02,22);p=pol(1.20,rad(s*166));bar((p[0],-.02,p[1]),(p[0],-.02,-1.27),.032,'gd',8)
    for a_ in(112,138):p,q_=pol(.99,rad(s*a_)),pol(1.20,rad(s*a_));bar((p[0],-.02,p[1]),(q_[0],-.02,q_[1]),.022,'g',7)
# ------------------------------------------------------------ wings: a big blade and inside it a harp
for s in(-1,1):
    BL=[(1.80,-.10,1.36),(1.46,-.06,1.17),(1.22,-.02,.88),(1.11,0,.45),(1.12,0,.0),(1.22,0,-.42),(1.50,-.02,-.88),(1.80,-.05,-1.16),(2.12,-.08,-1.36)];p=spline(np.array([(s*x,y-.05,z) for x,y,z in BL]),30);t=np.gradient(p,axis=0);N_=np.c_[t[:,2],0*t[:,0],-t[:,0]]*-s;rib(p,N_,[.17,.20,.17,.12,.09,.075],.024,'h1')
    HA=[(1.68,-.10,.86),(1.44,-.08,.72),(1.27,-.07,.50),(1.20,-.07,.16),(1.25,-.07,-.12),(1.42,-.08,-.42),(1.65,-.10,-.62),(1.92,-.12,-.70)];h=spline(np.array([(s*x,y-.10,z) for x,y,z in HA]),30);t=np.gradient(h,axis=0);N_=np.c_[t[:,2],0*t[:,0],-t[:,0]]*-s;rib(h,N_,.055,.055,'gy');rib(h[4:23]+np.array([-.045*s,.0,0]),N_[4:23],.09,.03,'gd')
    for i in np.linspace(5,21,30):                      # the toothed outer edge
        q=np.array([np.interp(i,range(30),h[:,k]) for k in range(3)]);n_=np.array([np.interp(i,range(30),N_[:,k]) for k in range(3)]);n_=n_/np.linalg.norm(n_);n_=n_*np.sign(n_[0]*-s);bar(tuple(q+n_*.045),tuple(q+n_*.085),.010,'gd',4)
    for k in(0,-1):bar(tuple(h[k]-(0,.05,0)),tuple(h[k]+(0,.05,0)),.035,'g',9)
    rr=np.random.default_rng(4)
    for dx in(0,.022):A_,B_=h[0]+(-s*dx,0,0),h[-1]+(-s*dx,0,0);bar(tuple(A_),tuple(B_),.0065,'gy',5)      # the straight outer pair
    for i in range(10):                                 # ten wavering strings, some cross
        u=(i+1)/11;j=rr.uniform(-.7,.7);ip=lambda t:np.array([np.interp(t,range(30),h[:,k]) for k in range(3)]);A_=ip(1.5+u*10+j*.6);B_=ip(28-u*10+j*.9);tt=np.linspace(0,1,14);ph=rr.uniform(0,6);am=rr.uniform(.022,.050);w=np.array([A_+(B_-A_)*v+np.array([am*math.sin(ph+rr_*v)*math.sin(math.pi*v),0,0]) for rr_ in[rr.uniform(5,8.5)] for v in tt]);rib(w,(0,-1,0),.0105,.0105,'gy' if i%3 else 'g')
# ------------------------------------------------------------ neck
turn([(0,.96),(.13,.96),(.13,1.14),(0,1.14)],'g',0,-.0,14);cube(-.20,.20,-.09,.09,1.02,1.12,'gd')
cl=[(-.075,1.235),(-.135,1.245),(-.195,1.215),(-.225,1.145),(-.215,1.065),(-.165,1.020),(-.115,1.040),(-.105,1.085)];rib([(-.02,y,z) for y,z in cl],[(0,*unit([z1-z0,-(y1-y0)])) for (y0,z0),(y1,z1) in zip(cl,cl[1:]+[(-.125,1.12)])],.175,.024,'cu',16)    # curled strap over the rim
def tap(x0,x1,z0,x2,x3,z1,y0,y1,m):plate([(x0,z0),(x1,z0),(x3,z1),(x2,z1)],y0,y1,m)
nw=lambda z:np.interp(z,[1.1,3.3,5.15],[1.,.68,.50])
tap(-.105,.105,1.10,-.058,.058,5.70,-.060,.07,'gn')                                         # dark web behind the strips
for s in(-1,1):
    e=lambda x0,x1,z0,z1,y0,y1,m:tap(*sorted((s*x0*nw(z0),s*x1*nw(z0))),z0,*sorted((s*x0*nw(z1),s*x1*nw(z1))),z1,y0,y1,m)
    for z0,z1 in((1.10,3.30),(3.30,5.10)):e(.052,.108,z0,z1,-.092,-.05,'g');e(.056,.060,z0,z1,-.0925,-.09,'gn');e(.112,.128,z0,z1,-.075,.05,'gd')
    for z in np.arange(1.24,5.05,.115):
        if not 3.10<z<3.74:x=s*.070*nw(z);c=W(x,-.092,z);b.tube(c,(c[0],c[1]-.010*R,c[2]),.0075*R,'gn',6)                  # bolts
    for x in(.008,.0235,.039):                          # six fine rods
        for z0,z1 in((1.16,3.18),(3.72,5.05)):
            if z0<3 or x>.02:bar((s*x*nw(z0),-.082,z0),(s*x*nw(z1),-.082,z1),.0056 if z0<3 else .008,'gl',6)
    for i in range(9):                                  # comb on the flank: bolted block, thin tab, block ...
        z=1.17+i*.128;x=.122*nw(z);x0,x1=sorted((s*(x-.01),s*(x+.056)));cube(x0,x1,-.080,.02,z,z+.062,'gl',.006);c=W(s*(x+.030),-.080,z+.031);b.tube(c,(c[0],c[1]-.008*R,c[2]),.009*R,'gn',6)
        if i<8:x0,x1=sorted((s*(x-.01),s*(x+.040)));cube(x0,x1,-.070,.02,z+.084,z+.106,'g',.004)
    bar((s*.118,.010,2.30),(s*.070,.005,5.60),.021,'g',10)                                 # round rod beside the web
    x=s*.100;turn([(0,3.66),(.018,3.66),(.026,3.69),(.018,3.72),(.030,3.75),(.018,3.785),(.032,3.82),(.018,3.86),(.030,3.89),(.016,3.92),(.024,3.95),(.012,3.98),(.012,4.10),(0,4.12)],'h1',x,-.055,9);th=np.linspace(0,2*math.pi,11);rib([(x+s*.022+.028*math.cos(t),-.06,3.615+.028*math.sin(t)) for t in th],[(math.cos(t),0,math.sin(t)) for t in th],.030,.012,'h1');cube(*sorted((x-s*.04,x+s*.02)),-.075,.0,3.70,3.735,'gd',.004);cube(*sorted((x-s*.04,x+s*.02)),-.075,.0,3.87,3.90,'gd',.004)
for z,h in((1.165,.05),(3.02,.035)):cube(-.085*nw(z)-.02,.085*nw(z)+.02,-.112,-.07,z,z+h,'gd',.005)                                     # bridges the rods run through
for z0 in(3.725,):turn([(0,z0)]+[(.0215 if i%2 else .0135,z0+.0095*i) for i in range(56)]+[(0,z0+.54)],'h1',0,-.105,8)    # coil spring
# bracket: ribbed block, on it a solid hook of three bands that bows forward and runs back into the neck
cube(-.088,.088,-.150,-.04,3.135,3.175,'gd',.006);cube(-.080,.080,-.135,-.04,3.17,3.31,'gn',.004)
for i in range(9):x=-.072+i*.018;slabx([(-.13,3.19),(-.165,3.19),(-.172,3.215),(-.160,3.30),(-.13,3.30)],x-.0055,x+.0055,'gl')
cube(-.092,-.045,-.165,-.05,3.10,3.140,'gd',.005);cube(.045,.092,-.165,-.05,3.10,3.140,'gd',.005)
bw=[tuple(q) for q in spline(np.array([(-.160,3.305),(-.186,3.38),(-.190,3.46),(-.172,3.55),(-.135,3.635),(-.088,3.70)]),12)]
for x0,x1,dy in((-.088,.012,0),(.020,.050,.012),(.058,.088,.004)):slabx([(y+dy,z) for y,z in bw]+[(-.05,3.70),(-.05,3.31)],x0,x1,'h1','h2')
for z in(3.33,3.45):cube(-.088,.012,-.203 if z>3.4 else -.176,-.12,z,z+.006,'h2',.001)
for s in(-1,1):                                         # side rods with curled heads
    bar((s*.215,-.02,1.08),(s*.170,-.02,3.02),.026,'g',12,.020);bar((s*.215,-.02,1.06),(s*.211,-.02,1.24),.040,'g',12);bar((s*.172,-.02,2.90),(s*.170,-.02,3.02),.033,'gd',12);rib([(s*.168,-.02,3.00),(s*.146,-.02,3.07),(s*.150,-.02,3.15),(s*.190,-.02,3.20),(s*.240,-.02,3.185)],[(s*1.,0,.3),(s*1,0,0),(s*.8,0,-.6),(s*.2,0,-1.),(-s*.3,0,-1)],.12,.022,'h1',12)
# peg box: a dark sheet bent forward in two folds, three curved ribs carry it
# frame of the peg box from a joint two-photo solve (cameras + tilt + lengths, 32 points, mostly under 15 px of 3500): 62 deg from the vertical, the top plate 45 deg
c1,s1=math.cos(rad(62.5)),math.sin(rad(62.5));c2,s2=math.cos(rad(44.7)),math.sin(rad(44.7));J=(0,.231,5.669);PL=1.005,.349
def pb(u,w,d=0):
    a=min(w,1)*PL[0];e=max(w-1,0)*PL[1];c_,s_=(c1,s1) if w<=1 else (c2,s2);return (J[0]+u,J[1]-a*s1-e*s2-d*c_,J[2]+a*c1+e*c2-d*s_)
def sheetp(o,m,me,t=.035):
    f=[W(*pb(u,w,0)) for u,w in o];g=[W(*pb(u,w,-t)) for u,w in o];b.face(f,m);b.face(g[::-1],m)
    for i in range(len(o)):k=(i+1)%len(o);quad([f[k],f[i],g[i],g[k]],me)
def hw(w):return np.interp(w,[-.20,-.11,.0,.2,.4,.6,.8,1.],[.07,.402,.398,.392,.380,.355,.315,.268])
def bow(w):t=np.clip((w+.2)/1.2,0,1);return .035*4*t*(1-t)
def dish(u,w):return bow(w)+.030*(abs(u)/max(hw(w),.2))**2          # long sides bowed, the sheet bulges forward along its length, edges a little raised
ws=[-.20,-.17,-.14,-.11,0,.1,.2,.3,.4,.5,.6,.7,.8,.9,.995];us=np.linspace(-1,1,9);g_=[[W(*pb(u*hw(w),w,dish(u*hw(w),w))) for u in us] for w in ws];k_=[[W(*pb(u*hw(w),w,dish(u*hw(w),w)-.03)) for u in us] for w in ws]
for i in range(len(ws)-1):
    for j in range(8):quad([g_[i][j],g_[i][j+1],g_[i+1][j+1],g_[i+1][j]],'pb');quad([k_[i][j+1],k_[i][j],k_[i+1][j],k_[i+1][j+1]],'pb')
    quad([k_[i][0],g_[i][0],g_[i+1][0],k_[i+1][0]],'pe');quad([g_[i][8],k_[i][8],k_[i+1][8],g_[i+1][8]],'pe')
for r_,o_ in((0,1),(-1,-1)):
    for j in range(8):q=[k_[r_][j],k_[r_][j+1],g_[r_][j+1],g_[r_][j]];quad(q[::o_],'pe')
for s in(-1,1):q=[pb(s*(hw(w)-.012),w,dish(hw(w),w)-.085) for w in ws[3:]];rib(q,[(s,0,0)]*len(q),.085,.016,'pe')         # side walls behind, with a gap
sheetp([(-.262,1.005),(.262,1.005),(.262,2.),(-.262,2.)],'pt','pe');rib([pb(-.265,1.,.012),pb(.265,1.,.012)],(0,-1,.2),.03,.02,'pe')
ra=[(-.115,5.10),(-.225,5.24),(-.315,5.40),(-.375,5.57),(-.390,5.75),(-.350,5.925)]
for i,x in enumerate((-.050,-.008,.034)):rib([(x*.95,y,z) for y,z in ra],[(0,-.75,.45),(0,-.9,.5),(0,-1,.4),(0,-1,.2),(0,-1,-.1),(0,-.9,-.4)],.038,.028,'rb' if i!=1 else 'cu',18)
def clip_(u,w,l,h,wd,m):rib([pb(u,w-l/2,dish(u,w)),pb(u,w-l*.36,dish(u,w)+h*.7),pb(u,w,dish(u,w)+h),pb(u,w+l*.36,dish(u,w)+h*.7),pb(u,w+l/2,dish(u,w))],[(0,.8,-.3),(0,0,-1),(0,-.7,-.7),(0,-1,0),(0,-.5,.8)],wd,.016,m,11)
clip_(.105,.42,.20,.095,.045,'rb');clip_(.215,.28,.19,.080,.034,'rb');clip_(.245,.28,.16,.060,.012,'cu');clip_(-.185,.16,.30,.075,.026,'rb');clip_(-.155,.16,.26,.055,.012,'cu');clip_(.085,.24,.12,.06,.04,'h2')
for u,w in((.235,.53),(-.245,.51)):c=pb(u,w,dish(u,w)+.02);th=np.linspace(0,2*math.pi,11);rib([(c[0]+.024*math.cos(t),c[1]+.024*math.sin(t)*s1,c[2]-.024*math.sin(t)*c1) for t in th],[(math.cos(t),math.sin(t)*s1,-math.sin(t)*c1) for t in th],.012,.008,'st');bar(c,pb(u*.98,w+.12,dish(u,w)+.015),.006,'h1',5)
for u,w in((-.30,.70),(.28,.80),(.35,.10),(-.35,.05),(-.1,.86),(.1,-.12)):bar(pb(u,w,dish(u,w)-.005),pb(u,w,dish(u,w)+.010),.008,'h1',6)
# ------------------------------------------------------------ block: eight-cornered bronze case with stepped lid, let into a black box pedestal (seen whole only in the Commons photo of the gate, 2021)
def oct_(w,d,c,z):
    z+=DZ if z<ZB else 0;return [(-w+c,-d,z),(w-c,-d,z),(w,-d+c,z),(w,d-c,z),(w-c,d,z),(-w+c,d,z),(-w,d-c,z),(-w,-d+c,z)]
def loft(L_,m,cap=None):
    for A_,B_ in zip(L_,L_[1:]):
        for i in range(8):k=(i+1)%8;quad([A_[i],A_[k],B_[k],B_[i]],m)
    if cap:b.face(L_[-1],cap)
w=w0=.70*R;loft([oct_(w,w*.92,.12,.66),oct_(w,w*.92,.12,.85),oct_(w-.012,w*.92-.012,.12,.862),oct_(w-.085,w*.92-.085,.11,.925)],'ba','ba');loft([oct_(w-.12,w*.92-.15,.10,.925),oct_(w-.12,w*.92-.15,.10,.948),oct_(w-.175,w*.92-.175,.09,.96)],'bd','bd');loft([oct_(.24,.20,.07,.96),oct_(.24,.20,.07,.985),oct_(.215,.175,.07,.9999)],'bd','bd')
def box(x0,x1,y0,y1,z1,m,c=.006,zf=None):
    """box on the ground, bevelled; zf = height of the front edge when the top slopes"""
    zf=z1 if zf is None else zf;L_=[[(x0+d,y0+d,z if z==0 else zf-e),(x1-d,y0+d,z if z==0 else zf-e),(x1-d,y1-d,z if z==0 else z1-e),(x0+d,y1-d,z if z==0 else z1-e)] for d,z,e in((0,0,0),(0,1,c),(c,1,0))]
    for A_,B_ in zip(L_,L_[1:]):
        for i in range(4):k=(i+1)%4;quad([A_[i],A_[k],B_[k],B_[i]],m)
    quad(L_[-1],m)
PW=.625;box(-PW,PW,-PW,PW,1.20,'pl');box(-.34,.10,-1.65,-1.36,.27,'sn',.004,.15)                      # pedestal; the small inscribed stone before it (its lettering only as marks)
rm=np.random.default_rng(6)
for v,n,x0 in((.72,3,-.30),(.30,5,-.27)):
    for i in range(n):
        for k in range(4):x=x0+i*.066+rm.uniform(0,.030);t=v+rm.uniform(-.11,.11);l_=rm.uniform(.012,.028);h_=k%2;y=-1.65+.29*t;z_=.15+.12*t+.0012;q=[(x,y),(x+(.004 if h_ else l_),y),(x+(.004 if h_ else l_),y+(l_ if h_ else .004)),(x,y+(l_ if h_ else .004))];quad([(a,c,.15+.12*(c+1.65)/.29+.0012) for a,c in q],'mk')
HD=Hard(b,dict(g='b5912f',gl='c49f45',rb='a88560',gn='3a2a17',pt='553312',gi='6e5326',gd='7a602a',gy='c0a035',tb='57431f',td='33271a',cu='84583a',h1='8c7140',h2='5a4526',hb='4d3a20',hd='2a1f17',st='f0eee9',pb='35160c',pe='51280f',ba='bd9a30',bd='6b5628',pl='1d1f20',sn='4b4d4a',mk='8a8a82'),cut=.16)
save('mon_moonlight',[HD],near=100,far_=100,ao=.55)
# ------------------------------------------------------------ far level: its own light model of the same parts (the kit's size filter would drop the ring)
import sckit
b=kit.B('far');rev([(RI,.10),(RI,YF),(.96,YF),(.96,.10)],['gi','g','td'],n=28);rev([(.96,.10),(RI,.10)],'gd',n=28)
for i in range(10):a=d*(i+.08);b.face([W(q[0],-.03,q[1]) for q in(pol(.40,a-.09*d),pol(.72,a-.34*d),pol(.72,a+.34*d),pol(.40,a+.09*d))][::-1],'st');b.face([W(q[0],-.02,q[1]) for q in(pol(.40,a-.09*d),pol(.72,a-.34*d),pol(.72,a+.34*d),pol(.40,a+.09*d))],'gd')
rev([(.36,.10),(.36,-.14),(.25,-.19),(.15,-.20),(.12,-.34),(.0,-.47)],['h2','h1','hd','h1','h1'],HC,12);rev([(0,.10),(.36,.10)],'hd',HC,10);cube(-.12,.12,-.23,-.05,.45,.92,'g')
for s in(-1,1):
    cube(*sorted((s*.72,s*1.12)),-.18,.12,-.12,.14,'g');arc(1.12,s*12,s*70,.10,.022,'gd',-.02,6);arc(1.20,s*100,s*166,.10,.022,'gd',-.02,7)
    p=spline(np.array([(s*x,y-.05,z) for x,y,z in BL]),10);t=np.gradient(p,axis=0);rib(p,np.c_[t[:,2],0*t[:,0],-t[:,0]]*-s,[.17,.20,.17,.12,.09,.075],.024,'h1');h=spline(np.array([(s*x,y-.10,z) for x,y,z in HA]),9);t=np.gradient(h,axis=0);rib(h,np.c_[t[:,2],0*t[:,0],-t[:,0]]*-s,.075,.055,'gy')
    for u in(0,.3,.6):bar(tuple(h[0]+(h[4]-h[0])*u),tuple(h[-1]+(h[4]-h[-1])*u),.009,'gy',3)
    bar((s*.215,-.02,1.05),(s*.170,-.02,3.10),.028,'g',5)
turn([(.10,-1.27),(.10,-.62),(.12,-.60),(.12,-.32)],'h2',0,-.16,8);cube(-.14,.14,-.30,-.05,-.92,-.68,'g')
tap(-.165,.165,1.0,-.11,.11,2.3,-.09,.06,'g');tap(-.085,.085,2.3,-.055,.055,5.70,-.09,.06,'g');slabx([(y,z) for y,z in bw[::3]]+[(-.05,3.70),(-.05,3.14),(-.14,3.14)],-.088,.088,'h1')
g2=[[W(*pb(u*hw(w),w,dish(u*hw(w),w))) for u in(-1,0,1)] for w in ws[::2]+[ws[-1]]*(len(ws)%2==0)]
for i in range(len(g2)-1):
    for j in(0,1):q=[g2[i][j],g2[i][j+1],g2[i+1][j+1],g2[i+1][j]];quad(q,'pb');quad(q[::-1],'pb')
sheetp([(-.262,1.005),(.262,1.005),(.262,2.),(-.262,2.)],'pt','pe');rib([(0,y,z) for y,z in ra[::2]+ra[-1:]],[(0,-1,.4)]*4,.12,.03,'rb')
loft([oct_(w0,w0*.92,.12,.66),oct_(w0,w0*.92,.12,.85),oct_(w0-.085,w0*.92-.085,.11,.925)],'ba','ba');loft([oct_(.34,.29,.09,.925),oct_(.30,.26,.09,.9999)],'bd','bd');box(-PW,PW,-PW,PW,1.20,'pl');box(-.34,.10,-1.65,-1.36,.27,'sn',.004,.15)
P,N,C=Hard(b,HD.col,9).tris();P=P.reshape(-1,3);n_=np.repeat(N,3,0);F=np.arange(len(P)).reshape(-1,3);tr=BVHTree.FromPolygons(P.tolist(),F.tolist());ao=sckit._ao(P,n_,tr,.30);fn=DIR+'mon_moonlight.npz';z=dict(np.load(fn));z.update(P0=P,N0=n_,C0=np.repeat(C,3,0)*(1-.5*(1-ao))[:,None],F0=F);np.savez_compressed(fn,**z)
# ------------------------------------------------------------ after-treatment of the saved triangles: soft normals across shallow angles, patina
fn=DIR+'mon_moonlight.npz';z=dict(np.load(fn))
for lv in'10':
    P,N,C,F=(z[k+lv] for k in'PNCF');fnm=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);ar=np.linalg.norm(fnm,axis=1);G=np.repeat(fnm,3,0);U=np.repeat(fnm/np.maximum(ar,1e-12)[:,None],3,0);Q=P[F].reshape(-1,3);c3=C[F].reshape(-1,3);k=np.round(Q/4e-4).astype(int);_,iv=np.unique(k,axis=0,return_inverse=True);iv=iv.ravel();o=np.argsort(iv,kind='stable');cut=np.where(np.diff(iv[o]))[0]+1;out=U.copy()
    for j in np.split(o,cut):
        if 1<len(j)<80:d=U[j]@U[j].T>math.cos(rad(33));v=d@G[j];out[j]=v/np.maximum(np.linalg.norm(v,axis=1),1e-12)[:,None]
    n1=Noise(3,.30)(Q);n2=Noise(4,.05)(Q);n3=Noise(5,(.035,.035,.5))(Q);b_=c3@np.array([.3,.6,.1]);br=(c3[:,0]>c3[:,2]*1.5);k_=(1-.10*br)*(1+br*(.12*n1+.09*n2));c3=c3*k_[:,None];g_=np.clip(n3*.55+n1*.3-.35,0,.55)*br*(Q[:,2]<ZC+1.2*R);c3=c3*(1-g_[:,None])+lin('4c4326')*g_[:,None];ba=(Q[:,2]<ZB-.03)&br;g_=np.clip(n1*.5+n2*.25-.2,0,.5)*ba;c3=c3*(1-g_[:,None])+lin('6f7a4a')*g_[:,None]
    k=(c3[:,2]>.80*c3[:,0])&(Q[:,2]>ZB);c3[k]=lin('eceae5')*(.93+.05*n1[k])[:,None]            # the pale plates keep their brightness
    z['P'+lv]=Q.astype('f4');z['N'+lv]=out.astype('f4');z['C'+lv]=np.clip(c3,0,1).astype('f4');z['F'+lv]=np.arange(len(Q)).reshape(-1,3).astype('i4');print('info lod',lv,len(F))
np.savez_compressed(fn,**z);print('SAVED',P.min(0),P.max(0))
