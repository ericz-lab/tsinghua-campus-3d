"""携手 (林天强, 2013, gift of the class of 1988): two bronze hands, the hanging one touching a fingertip of the rising one, on a slate-clad block in the corner of a low seat wall.
Hands and clod are drawn over the Commons photo: px() turns a pixel of it (two crops, L upper hand, U lower hand) plus a depth into metres (camera solved from the block, block taken as .90 m).  blender -b -P blender/sc_xieshou.py [-- draft]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import a_monuments as MO
MO.L=1
CAM=np.array([-.19894488,-1.84760959,.75760446]);RC=np.array([[.9876522716,-.1530274192,-.0335499535],[-.0621685553,-.1862684354,-.9805300305],[.1437986827,.9705084641,-.1934819369]]);FC=1363.228*2.3625
def ray(u,v,ax,val):d=np.array([(u-1512)/FC,(v-2016.4)/FC,1.])@RC;return CAM+d*(val-CAM[ax])/d[ax],np.linalg.norm(d*(val-CAM[ax])/d[ax])/FC*.96
def L(X,Y,y,r=0):p,k=ray(907+X/1.2897,806+Y/1.2897,1,y);return (*p,r/1.2897*k)
def U(X,Y,y,r=0):p,k=ray(907+(X-1092)/1.4656,1693+Y/1.4656,1,y);return (*p,r/1.4656*k)
def tube(P,pts,k=.003,flat=None):return chain(P,[p[:3] for p in pts],[p[3] for p in pts],k,flat)
def finger(P,pts,g=1.):
    """straight shafts between the joints, a slight swelling at every knuckle, last joint tapered"""
    p=[np.array(q[:3]) for q in pts];r=[q[3]*g for q in pts];n=len(p)-1;D=[]
    for i in range(n):
        a,e=(1.0,1.015) if i<n-1 else (1.015,.86);m=(r[i]*.55+r[i+1]*.45)*(.972 if i<n-1 else .98);D.append(limb(P,p[i],p[i+1],(r[i]*a,(r[i]*a+2*m)/3,m,(r[i+1]*e+2*m)/3,r[i+1]*e),(0,.16,.5,.84,1)))
    return un(D,.004)
N1=Noise(3,.045);N2=Noise(4,.016);N3=Noise(5,.12);N4=Noise(15,.009)
# ---- hanging left hand, its back to us
UF=[[L(430,672,.535,48),L(424,850,.545,48),L(428,1000,.575,46),L(446,1118,.605,42)],[L(533,690,.520,50),L(560,880,.522,52),L(590,1060,.512,50),L(632,1200,.492,43)],[L(648,680,.525,48),L(690,840,.540,48),L(733,985,.570,48),L(774,1126,.600,40)],[L(733,655,.545,44),L(795,770,.565,40),L(843,868,.590,34),L(876,930,.612,25)]]
UK=[L(440,628,.535,50),L(545,645,.522,52),L(650,632,.526,50),L(752,628,.545,46)];UW1=L(625,470,.575,118);UW2=L(600,570,.550,135);UW=L(660,375,.600,112);UT=[L(470,540,.61,52),L(408,668,.630,40),L(388,755,.645,34),L(378,822,.655,28)]
CU=[L(672,140,.625,152),L(664,250,.618,134),L(658,372,.602,120)];FL=((0,1,0),1.22)
# ---- rising right hand, its palm to us
LF=[[U(1652,500,.590,44),U(1632,380,.605,40),U(1612,300,.60,39),U(1598,268,.592,37)],[U(1772,470,.600,46),U(1778,300,.612,46),U(1755,190,.605,45),U(1737,132,.595,42)],[U(1892,470,.605,47),U(1907,300,.600,46),U(1893,160,.555,42),U(1852,52,.512,36)],[U(1998,500,.605,54),U(2045,360,.630,47),U(2085,220,.640,41),U(2106,125,.645,33)]]
LP=[U(1690,890,.545,108),U(1715,790,.530,132),U(1760,640,.560,125)];LH=U(1640,715,.530,80);PALM=[U(X,Y,.55)[::2] for X,Y in((1568,640),(1548,740),(1590,850),(1680,915),(1800,890),(1880,775),(1975,655),(2010,590),(2005,505),(1900,475),(1760,470),(1650,488),(1600,560))];PALM=[(a,b) for a,b in PALM];LT=[U(1700,865,.500,108),U(1800,790,.475,100),U(1900,705,.445,82),U(1985,628,.420,60),U(2055,575,.400,43),U(2112,540,.385,27)]
def hands(P):
    a=un([finger(P,f_,1.08) for f_ in UF],.012);b=un([limb(P,UW[:3],k[:3],(UW[3]*.66,k[3]*1.12,k[3]*1.02),(0,.6,1),flat=FL) for k in UK],.034);b=smin(b,limb(P,UW1[:3],UW2[:3],(UW1[3],UW2[3]),flat=((0,1,0),1.7)),.03);b=smin(b,tube(P,CU,.05,((0,1,0),1.15)),.05);u=smin(smin(a,b,.014),tube(P,UT,.015),.020)
    c,d_=CU[0],CU[1];ax=unit(np.array(c[:3])-np.array(d_[:3])+A(.012,0,0));u=smax(u,plane(P,c[:3],ax)-.002+.004*N1(P),.006);u=smin(u,torusT(P,np.array(c[:3])-ax*.012,ax,c[3]*.93,.010),.014)
    l=un([finger(P,f_,1.06) for f_ in LF],.010);q=un([limb(P,LP[0][:3],f_[0][:3],(LP[0][3]*.8,f_[0][3]*1.02),flat=((0,1,.1),1.30)) for f_ in LF],.035);q=smin(q,tube(P,LP,.03,((0,1,0),1.1)),.03);q=smin(q,ell(P,LH[:3],(.054,.050,.086),Ry(-6)),.05);pz=P[:,2];pl_=smax(poly2(P[:,0],pz,PALM),np.abs(P[:,1]-np.interp(pz,[.10,.17,.28],[.535,.535,.600])-.10*(P[:,0]-.06))-.040,.055);q=smin(q,pl_,.03);l=smin(l,q,.016);l=smin(l,tube(P,LT,.02),.016)
    l=smin(l,limb(P,(.0,.528,.105),(-.001,.525,-.012),(.066,.058,.057),flat=((0,1,0),1.12)),.05)
    pc=U(1800,610,.5);l=smax(l,-ell(P,(pc[0],pc[1]-.058,pc[2]),(.062,.040,.080),Ry(28)),.05)
    d=np.minimum(u,l);return d
def torusT(P,c,ax,R0,r):q=P-A(*c);h=q@A(*ax);s=q-h[:,None]*A(*ax);s=s*A(1,1.15,1);return np.hypot(ln(s)-R0,h)-r
class Rock:
    """split lump: box with planes knocked off; the breaks are flat, their edges only a little rounded"""
    def __init__(s,c,h,R,seed,cut=6):
        g=np.random.default_rng(seed);n=[];d=[];h=np.array(h,float)
        for a in range(3):
            for sg in(-1,1):v=g.normal(0,.13,3);v[a]=sg;v=unit(v);n.append(v);d.append(h[a]*g.uniform(.93,1.04))
        for _ in range(cut):v=unit(g.normal(size=3)/h);n.append(v);d.append(np.abs(v*h).sum()*g.uniform(.66,.84))
        s.c=A(*c);s.n=np.array(n,np.float32);s.d=np.array(d,np.float32);s.R=np.asarray(R,np.float32);s.r=float(np.linalg.norm(h))
    def __call__(s,P):
        q=(P-s.c)@s.R;D=q@s.n.T-s.d;k=.0018;m=D.max(1);return m+k*np.log(np.exp(np.maximum((D-m[:,None])/k,-30)).sum(1))
rk=lambda c,h,rx=0,ry=0,rz=0,seed=1,cut=6:Rock(c,h,Rz(rz)@Ry(ry)@Rx(rx),seed,cut)
# positions from the Commons photo (rays through the lumps; foot line on the block's top)
RK=[rk((-.158,.415,.050),(.088,.030,.058),-8,20,-38,1,5),rk((-.052,.302,.036),(.047,.026,.050),-14,7,-10,2,8),rk((.026,.288,.018),(.031,.028,.034),16,-12,24,3,9),rk((.092,.314,.020),(.046,.034,.033),12,14,14,4,9),rk((.158,.392,.014),(.038,.052,.026),-10,14,34,5,9),
 rk((.186,.565,.040),(.027,.017,.062),6,14,24,6,4),rk((.236,.655,.022),(.036,.056,.046),-4,8,16,7,7),rk((.158,.752,.018),(.062,.028,.042),-8,-4,-22,8,6),rk((-.142,.620,.052),(.025,.015,.066),4,-9,-14,9,4),rk((.035,.802,.014),(.066,.030,.036),-8,4,4,10,7),rk((-.082,.748,.014),(.056,.034,.038),-6,-6,30,11,7),
 rk((-.196,.545,.016),(.030,.052,.034),0,-8,10,12,7),rk((.010,.372,.030),(.034,.022,.030),10,10,30,13,7),rk((.116,.452,.024),(.036,.022,.032),6,-10,-20,14,7),rk((.206,.470,.010),(.026,.040,.026),0,8,10,15,6),rk((-.105,.330,.012),(.030,.022,.024),0,0,-30,16,7),rk((.120,.640,.022),(.034,.024,.026),8,12,40,17,7),rk((-.040,.690,.022),(.036,.024,.024),-6,8,-10,18,7)]
OUT=[(-.215,.55),(-.205,.42),(-.120,.318),(-.02,.272),(.09,.282),(.175,.352),(.225,.46),(.255,.62),(.215,.745),(.09,.818),(-.09,.785),(-.185,.68)]
NF,NG,NP=Noise(21,.030),Noise(22,.011),Noise(23,.017)
def clod(P):
    x,y,z=P.T;fl=smax(poly2(x,y,OUT)+.5*np.maximum(z,0),z-.026-.007*N3(P)-.004*NF(P),.012);w=U(1690,905,.55);fl=smin(fl,limb(P,(w[0]+.005,w[1],.0),(w[0],w[1],w[2]+.005),(.100,.070)),.03);d=smin(un([r(P) for r in RK],.011),fl,.006)
    return smax(d+.0010*NF(P)+.0005*NG(P)+.0045*sst(1.35,2.1,NP(P)),-z-.01,.002)          # rough breaks and pits
def f(P):return hands(P)+.0004*N2(P)
M=sculpt(f,(-.33,.2,-.006),(.36,.95,1.2),.0036);K=sculpt(clod,(-.30,.20,-.012),(.32,.88,.16),.0032)
K.paint('141a20',cav=.8,edge=1.1,var=.12,top=('2f353b',.35),dark='08090a',seed=8,cs=(.004,.012));n_=Noise(31,.05)(K.P);K.tone('2b3c48',np.clip(n_*1.2-1.1,0,.35));K.tone('38352f',np.clip(sst(.050,.022,K.P[:,2])*(K.N[:,2]>.6)*.6,0,.6));K.share_=1
def planes(m,idx,n,k,zs,seed,cap):
    """the modeller's flat planes: pull the skin toward the tangent planes of n seeds (zs<1: planes stretched upright)"""
    r_=np.random.default_rng(seed);j=r_.choice(idx,n,replace=False);N_=m.lap(m.N,14,.6)[j];N_/=np.linalg.norm(N_,axis=1,keepdims=True);kd=KDTree(n)
    for i,p in enumerate(m.P[j]):kd.insert(V((p[0],p[1],p[2]*zs)),i)
    kd.balance();a=np.array([kd.find(V((p[0],p[1],p[2]*zs)))[1] for p in m.P[idx]]);o=np.einsum('ij,ij->i',m.P[idx]-m.P[j][a],N_[a]);m.P[idx]-=N_[a]*(np.clip(o,-cap,cap)*k)[:,None];m.dirty()
def fingers_(P):return np.where(P[:,2]>.62,sst(.835,.80,P[:,2]),sst(.335,.365,P[:,2]))
fg=fingers_(M.P);bd=np.where(fg<.5)[0];fi=np.where(fg>=.5)[0]
planes(M,bd,260,.55,.42,7,.0040);planes(M,fi,300,.40,.30,8,.0014);M.smooth(3)
rg=np.random.default_rng(3)

# ---- brush: tendons, veins, creases, tool marks
def seen(ps,fn,off):   # draw exactly where the photo shows it: along the camera rays
    o=[]
    for X,Y in ps:
        p=np.array(fn(X,Y,.55)[:3]);h=M.tree().ray_cast(V(CAM),V(unit(p-CAM)))
        if h[0] is not None and h[1].dot(V(unit(p-CAM)))<-.15:o.append(tuple(h[0]))
    return np.array(o).reshape(-1,3)
for ps,w,d in [([(612,400),(560,470),(500,560),(470,640)],.0080,.0075),([(630,400),(600,500),(565,590),(540,665)],.0080,.0080),([(660,400),(660,500),(650,590),(640,650)],.0080,.0075),([(700,410),(725,500),(735,580),(735,650)],.0080,.0070)]:M.stroke(seen(ps,L,0),w,d,'ridge')
for ps in ([(585,470),(545,560),(505,650)],[(632,480),(610,570),(595,660)],[(690,470),(695,570),(695,650)]):M.stroke(seen(ps,L,0),.008,.0045,'groove')
HH=lambda X,Y,y,r=0:(*ray(1080+X/.5734,810+Y/.5734,1,y)[0],0)
for ps in([(62,294),(85,283),(110,291)],[(114,313),(138,303),(162,307)],[(170,294),(192,283),(215,291)],[(216,319),(233,309),(251,306)]):M.stroke(seen(ps,HH,0),.040,.0042,'step')      # the back of the hand ends in a ledge over the fingers
for x,y in((436,640),(541,662),(648,648),(745,642)):M.stroke(seen([(x-38,y+14),(x-14,y-4),(x+14,y-6),(x+40,y+8)],L,0),.007,.0045,'ridge')     # knuckle edge, above it light, below dark
for ps in ([(384,860),(425,868),(468,862)],[(512,880),(560,892),(608,880)],[(645,850),(690,858),(735,838)],[(560,1070),(600,1078),(640,1062)],[(390,1010),(430,1016),(472,1008)],[(690,990),(735,994),(778,975)]):M.stroke(seen(ps,L,0),.004,.0022,'groove')
for ps in ([(1660,650),(1760,690),(1840,680),(1900,640)],[(1620,560),(1720,600),(1850,590),(1960,530)],[(1800,840),(1800,740),(1880,660),(1990,570)]):M.stroke(seen(ps,U,0),.006,.0026,'groove')
for fx in ([(1605,390),(1670,395)],[(1735,320),(1822,322)],[(1862,300),(1950,305)],[(2010,350),(2088,372)],[(1700,190),(1795,196)],[(1850,170),(1935,190)],[(2055,215),(2125,228)]):M.stroke(seen([fx[0],((fx[0][0]+fx[1][0])/2,(fx[0][1]+fx[1][1])/2+6),fx[1]],U,0),.0045,.0022,'groove',taper=(0,0))
CC=lambda X,Y,y,r=0:(*ray(960+1.6*X,1690+1.6*(Y-550),1,y)[0],0)
for ps,w,d in(([(342,782),(300,812),(262,848),(228,884),(208,915)],[.012,.016,.018,.014],.0085),([(178,868),(180,905),(186,945)],.010,.0045),([(196,770),(232,800),(262,846)],.010,.0040)):M.stroke(seen(ps,CC,0),w,d,'groove')      # crease round the ball of the thumb, heel of the hand
for ps,w,d in(([(385,792),(330,836),(282,880),(262,925)],.016,.0050),([(172,800),(166,850),(182,900)],.014,.0035)):M.stroke(seen(ps,CC,0),w,d,'ridge')
for i in rg.choice(len(M.P),420):                               # short flat dabs of the modelling tool, along the limbs
    p=M.P[i];t=unit(np.array([rg.normal(0,.45),0,1.]));t=unit(t-M.N[i]*(t@M.N[i]));l=rg.uniform(.010,.024);M.stroke(M.onto([p-t*l,p,p+t*l]),rg.uniform(.0028,.0045),rg.uniform(.0003,.0008)*rg.choice([-1,1]),'ridge')
M.disp(.00045*Noise(41,(.010,.010,.022))(M.P)+.00032*Noise(42,.0075)(M.P))
M.paint('131920',cav=.75,edge=1.1,var=.07,streak=.08,top=('262d35',.30),dark='070809',seed=5,cs=(.004,.012));x,y,z=M.P.T;n=Noise(12,.05)(M.P);M.tone('243235',np.clip(n*1.2-2.0,0,.25)*(z<1.02));M.tone('33352f',np.clip(sst(.10,.05,z)*(.5+.4*n),0,.5));M.tone('343a40',np.clip(sst(.80,.92,z)*sst(.0,-.5,M.N[:,1])*.35*(1+.3*n),0,.6))
for p in(L(440,1100,.58),L(772,1110,.58)):q=np.linalg.norm(M.P-np.array(M.onto([p[:3]])[0]),axis=1);M.tone('59615f',.45*sst(.020,.008,q))     # worn finger tips
M.keep=np.clip(sst(.04,.10,z)*.5,0,1)
# ---- block, seat wall, plate: crisp
ZS=-.335;ZG=-.785;Yc=.45
SL=[]
def slate(b,o,ex,ey,w,h,nx,ny,seed,dk=0):
    """slate face with diagonal rust and wine veins, as vertex colours on a grid"""
    o,ex,ey=map(np.array,(o,ex,ey));u,v=np.meshgrid(np.linspace(0,w,nx+1),np.linspace(0,h,ny+1));P=o+u.reshape(-1,1)*ex+v.reshape(-1,1)*ey;ix=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1);q=np.stack([ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]],-1).reshape(-1,4);m=Mesh(P,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]))
    a=u.ravel()*.45+v.ravel()*-.9;c=u.ravel()*.9+v.ravel()*.45;g=np.c_[a,c*.22,0*a+seed];n1=Noise(seed,.16)(g);n2=Noise(seed+1,.07)(g);n3=Noise(seed+2,.035)(g);t=np.clip(.5+.28*n1+.2*n2+.08*n3,0,1);m.C=np.tile(lin('54443e' if dk else '6f615a'),(len(P),1));m.tone('887b72' if not dk else '72615a',sst(.45,.95,t)*.6);m.tone('6b524c' if not dk else '3c2e2b',sst(.45,.08,t)*.6);m.tone('86684f',np.clip(n2*.9-.75,0,.7));SL.append(m)
b=kit.B('b');w=.45
slate(b,(-w,0,0),(1,0,0),(0,1,0),.90,.90,30,30,1);slate(b,(-w,.004,ZS),(1,0,0),(0,0,1),.90,-ZS-.012,30,12,2,1);slate(b,(w,.004,ZG),(0,1,0),(0,0,1),.90,-ZG-.012,16,14,3,1);slate(b,(-w,.90,ZG),(0,-1,0),(0,0,1),.896,-ZG-.012,16,14,4,1);slate(b,(w,.90,ZG),(-1,0,0),(0,0,1),.90,-ZG-.012,16,14,5,1)
for a,c,d in(((-w,.0),(w,.0),(0,-1)),((w,0),(w,.9),(1,0)),((w,.9),(-w,.9),(0,1)),((-w,.9),(-w,0),(-1,0))):MO.tri(b,[(*a,-.012),(*c,-.012),(*c,0),(*a,0)],[(0,1,2),(0,2,3)],'edge',False)
def line(p,q_,n,wd=.0045):
    p,q_,n=map(np.array,(p,q_,n));t=unit(q_-p);s=np.cross(n,t)*wd/2;o=n*.0012;MO.tri(b,[p-s+o,q_-s+o,q_+s+o,p+s+o],[(0,1,2),(0,2,3)],'jt',False)
up=(0,0,1);fr=(0,-1,0)
for p,q_ in(((-w,.34,0),(.21,.34,0)),((.21,0,0),(.21,.56,0)),((-w,.56,0),(-.18,.56,0)),((-.18,.56,0),(-.18,.90,0)),((.21,.56,0),(w,.56,0))):line(p,q_,up)
line((-.25,.004,ZS),(-.25,.004,-.012),fr);line((-w,.001,-.014),(w,.001,-.014),fr,.006)
HB=Hard(b,dict(edge='7d706a',jt='2c2522'),cut=.3)
# seat wall: granite coping on rubble
b=kit.B('w')
def cope(poly,z1,t,m='cp'):
    p=[np.array(q) for q in poly];n=len(p);c=np.mean(p,0)
    def off(d):
        o=[]
        for i in range(n):
            a=unit(p[i]-p[i-1]);e=unit(p[(i+1)%n]-p[i]);na=np.array([a[1],-a[0]]);ne=np.array([e[1],-e[0]]);k=(na+ne)/max((na+ne)@(na+ne),1e-6)*2;o.append(p[i]-k*d)
        return o
    R=[(0,z1-t),(0,z1-.036),(.005,z1-.018),(.018,z1-.005),(.036,z1)];L_=[[(*q,z) for q in off(d)] for d,z in R]
    for A0,B0 in zip(L_,L_[1:]):
        for i in range(n):MO.tri(b,[A0[i],A0[(i+1)%n],B0[(i+1)%n],B0[i]],[(0,1,2),(0,2,3)],m,False)
    b.fill(L_[-1],m);b.fill(L_[0][::-1],m)
LX=-1.02;IX=-.455;YF=-.64;YB=1.62;XR=1.22
cope([(LX,YF),(.098,YF),(.052,-.002),(IX,-.002)],ZS,.075);cope([(.103,YF),(XR,YF),(XR,-.002),(.057,-.002)],ZS,.075,'cp1');cope([(LX,YF+.002),(IX,-.0),(IX,.85),(LX,.85)],ZS,.0745,'cp');cope([(LX,.855),(IX,.855),(IX,YB),(LX,YB)],ZS,.075,'cp1')
rf=np.random.default_rng(12)
def flecks(x0,x1,y0,y1,n):
    """the granite's grain: single small dark and light triangles on the coping"""
    for _ in range(n):
        x,y,a,r=rf.uniform(x0,x1),rf.uniform(y0,y1),rf.uniform(0,6.28),rf.uniform(.0030,.0058);MO.tri(b,[(x+r*math.cos(a+t)*k,y+r*math.sin(a+t),ZS+.0010) for t,k in((0,1),(2.0,.8),(4.2,1.1))],[(0,1,2)],('fd','fl','fd','fm')[rf.integers(4)],False)
flecks(LX+.04,XR-.04,YF+.04,-.03,2500);flecks(LX+.04,IX-.04,.03,YB-.04,1000)
HC=Hard(b,dict(cp='5d5d5b',cp1='646361',fd='444546',fl='858480',fm='4e4f4f'),cut=.16)
b=kit.B('r');rr=np.random.default_rng(9)
def rubble(o,d,n,W,z0,z1,cr=(.05,.10)):
    """dry-laid split stones in rough courses on the face through o along d, facing n"""
    o,d,n=np.array(o,float),np.array(d,float),np.array(n,float);MO.tri(b,[(*(o-n*.014),z0),(*(o+d*W-n*.014),z0),(*(o+d*W-n*.014),z1),(*(o-n*.014),z1)],[(0,1,2),(0,2,3)],'rj',False);z=z0
    def stone(u0,u1,v0,v1):
        gx,gy=rr.uniform(.002,.006),rr.uniform(.0015,.004);u0+=gx;u1-=gx;v0+=gy;v1-=gy;l,h=u1-u0,v1-v0;c=min(.4*h,.022);J=lambda k=1:rr.uniform(-.0045,.0045)*k
        o_=[(u0+c*rr.uniform(.5,1.6),v0+J(.5)),(u0+l*rr.uniform(.35,.65),v0+J(.6)),(u1-c*rr.uniform(.5,1.6),v0+J(.5)),(u1,v0+h*rr.uniform(.3,.7)),(u1-c*rr.uniform(.3,1.8),v1+J(.5)),(u0+l*rr.uniform(.35,.65),v1+J(.6)),(u0+c*rr.uniform(.3,1.8),v1+J(.5)),(u0,v0+h*rr.uniform(.3,.7))]
        dp=rr.uniform(.0,.018);m='r%d'%rr.integers(8);cu,cv=(u0+u1)/2,(v0+v1)/2;B_=[(*(o+d*u-n*.03),v) for u,v in o_];T_=[(*(o+d*(cu+(u-cu)*.955)+n*(dp+rr.uniform(-.006,.006))),cv+(v-cv)*.86) for u,v in o_];y_=cv+h*rr.uniform(-.2,.2);a_,e_=[(*(o+d*(u0+l*t)+n*(dp+rr.uniform(.000,.012))),y_+J()) for t in(.25,.75)]      # a split ledge along the face
        for k in range(8):q=(k+1)%8;MO.tri(b,[B_[k],B_[q],T_[q],T_[k]],[(0,1,2),(0,2,3)],m,False)
        for t in((T_[0],T_[1],a_),(T_[1],e_,a_),(T_[1],T_[2],e_),(T_[2],T_[3],e_),(T_[3],T_[4],e_),(T_[4],T_[5],e_),(T_[5],a_,e_),(T_[5],T_[6],a_),(T_[6],T_[7],a_),(T_[7],T_[0],a_)):MO.tri(b,list(t),[(0,1,2)],m,False)
    while z<z1-.02:
        h=min(rr.uniform(*cr),z1-z);h=z1-z if z1-z-h<.035 else h;x=0;w0=0.
        while x<W-.01:
            l=rr.uniform(.14,.42);l=W-x if W-x-l<.12 else l;w1=0. if x+l>W-.01 or z<z0+.01 or z+h>z1-.01 else rr.uniform(-.010,.010)
            if h>.068 and l>.2 and rr.random()<.28:k=rr.uniform(.35,.65);stone(x,x+l,z+w0*.5,z+h*k);stone(x,x+l*rr.uniform(.9,1.),z+h*k,z+h)       # two thin layers
            else:stone(x,x+l,z+max(w0,0),z+h+min(w1,0))
            w0=w1;x+=l
        z+=h
zt=ZS-.075;e=.035
rubble((LX+e,YF+e),(1,0),(0,-1),XR-LX-2*e,ZG,zt);rubble((XR-e,YF+e),(0,1),(1,0),-YF-e-.03,ZG,zt);rubble((XR-e,-.03),(-1,0),(0,1),XR-e-w,ZG,zt);rubble((LX+e,YB),(0,-1),(-1,0),YB-YF-e,ZG,zt);rubble((IX-e,.90),(0,1),(1,0),YB-.90,ZG,zt)
# the higher wall that closes the seat at the back left
WX=-1.75;WR=-.44;WY=YB;ZT=.02
rubble((WX,WY),(1,0),(0,-1),WR-WX,ZG,ZT);rubble((WR,WY),(0,1),(1,0),.34,ZG,ZT);rubble((WR,WY+.34),(-1,0),(0,1),WR-WX,ZG,ZT);rubble((WX,WY+.34),(0,-1),(-1,0),.34,ZG,ZT)
HR=Hard(b,dict(r0='a1713f',r1='ad8453',r2='94815f',r3='8a6546',r4='9c6a3c',r5='8a7656',r6='7c766a',r7='a5875a',rj='4a3c2d'),cut=.4)
b=kit.B('c');cope([(WX-.03,WY-.035),(WR+.03,WY-.035),(WR+.03,WY+.375),(WX-.03,WY+.375)],ZT+.06,.06,'cp1');HW=Hard(b,dict(cp1='847a6e'),cut=.4)
# plate: heading as lettered; the text below it only as rows of generic marks
b=kit.B('p');PT=np.array([-.004,-.006,-.074]);PB=np.array([.003,-.374,ZS+.006]);pw=.358;ex=unit([1,0,0]);ez=unit(PT-PB);nn=np.cross(ex,ez);ph=np.linalg.norm(PT-PB);C=(PT+PB)/2
def pp(u,v,h=0):return C+ex*u+ez*v+nn*h
def box(u0,u1,v0,v1,h0,h1,m,top=None):
    q=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)];MO.tri(b,[pp(*p,h1) for p in q],[(0,1,2),(0,2,3)],top or m,False)
    for i in range(4):k=(i+1)%4;MO.tri(b,[pp(*q[i],h0),pp(*q[k],h0),pp(*q[k],h1),pp(*q[i],h1)],[(0,1,2),(0,2,3)],m,False)
box(-pw,pw,-ph/2,ph/2,-.012,.004,'pe');box(-pw+.018,pw-.018,-ph/2+.018,ph/2-.018,.004,.0052,'pl')
S_=2*pw/1500
def row(s,x0,x1,y,h,wt=None):
    """fit one line of the plate between pixel x0 and x1 of the rectified photo (1500 x 1000)"""
    G=[];x=0
    for ch in s:
        if ch=='　':x+=.5;continue
        asc=ord(ch)<128;pu=ch in '，。；';P_,F_,g=MO.glyph(ch,'lat' if asc else 'hei',1)
        if ch in '“”；':a=.62;P_,F_,g=MO.glyph(ch if ch!='；' else ';','lat',1);P_=P_*1.1+((0,.30) if ch!='；' else (0,-.06))
        elif asc:a=.62;P_=P_*(1.02,1.18)
        elif pu:P_,F_,g=MO.glyph(ch,'hei',1);P_=P_*.30/max(np.ptp(P_[:,1]),.05)*(.8 if ch!='。' else .75);P_=P_-P_.mean(0)+((-.22,-.33) if ch!='；' else (-.25,-.12));a=1.
        else:a=1.;P_=P_*1.0
        G.append((x+a/2,P_,F_));x+=a
    k=(x1-x0)/x
    for c,P_,F_ in G:
        for du in(-.022,.022):MO.tri(b,[pp((x0+c*k+(u+du)*h-750)*S_,(500-y+v*h)*S_*ph/(2*pw)*1.5,.0064+du*.01) for u,v in P_],F_,'ik',False)
row('携　　手',617,907,133,106)
rm=np.random.default_rng(21)
def marks(x0,x1,y,h):
    x=x0;q=lambda u,v:pp((u-750)*S_,(500-v)*S_*ph/(2*pw)*1.5,.0064)
    while x<x1-h*.6:
        w=h*.80
        if rm.random()>.09:
            for v in np.sort(rm.choice([.12,.35,.58,.84],rm.integers(2,4),replace=False)):a,e=rm.uniform(0,.2),rm.uniform(.75,1);t=h*.075;MO.tri(b,[q(x+a*w,y+(v-.5)*h+t),q(x+e*w,y+(v-.5)*h+t),q(x+e*w,y+(v-.5)*h-t),q(x+a*w,y+(v-.5)*h-t)],[(0,1,2),(0,2,3)],'ik',False)
            for c in rm.choice([.12,.5,.85],rm.integers(1,3),replace=False):t=h*.06;MO.tri(b,[q(x+c*w-t,y+.45*h),q(x+c*w+t,y+.45*h),q(x+c*w+t,y-.45*h),q(x+c*w-t,y-.45*h)],[(0,1,2),(0,2,3)],'ik',False)
        x+=h
for q_ in((118,1432,270,54),(78,1448,329,54),(335,1205,443,60),(335,1205,514,60),(335,1205,586,60),(140,1400,713,62),(140,1400,782,62),(940,1420,913,54)):marks(*q_)
HP=Hard(b,dict(pe='a5a8aa',pl='c9cdce',ik='26282c'),cut=.4)
# ---- to the asset frame: block in the middle, ground at 0
sh=np.array([0,-Yc,-ZG]);M.P=M.P+sh;M.dirty();M.__dict__.pop('_kd',None)
for h in(HB,HC,HR,HW,HP):h.b.v=[tuple(np.array(p)+sh) for p in h.b.v]
for m in SL:m.P=m.P+sh;m.dirty()
NH,NK=18600,8600
ar=lambda m:np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum()
W=[(M,NH),(K,NK)]+[(m,len(m.F)+20) for m in SL];BUD=sum(n for _,n in W)+20
for m,n in W:m.share=n/ar(m)
print('info hard',[len(h.b.f) for h in(HB,HC,HR,HW,HP)])
K.P=K.P+sh;K.dirty();K.__dict__.pop('_kd',None)
save('mon_xieshou',[M,K,*SL,HB,HC,HR,HW,HP],near=BUD,far_=1100,ao=.5)
