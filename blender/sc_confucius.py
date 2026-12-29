"""孔子像, 近春园 (gift of the 方润华 foundation, October 1996): pale speckled granite, black granite block, round clipped hedge, kerb.  blender -b -P blender/sc_confucius.py [-- draft]
Measured: five photos solved together (14 points, about 1 px); CAMS = those cameras in the frame of the figure (z=0 = top of the black block), so folds and carving are drawn where the photos show them. See research/sc_confucius_wuhan.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import json
import sckit as SK
_red=SK.reduce_;SCALE=((0,.4,1.35,1.5,1.66,1.80,1.95,2.6),(.66,.76,1.12,1.7,1.6,2.3,4.4,4.4))       # how much finer the light mesh is at a height (figure frame)
def lens(P,F,n,keep=None):
    """reduce a copy that is blown up where detail counts (hands, head), then go back to the real place: more triangles there"""
    if n<4000:return _red(P,F,n)
    z=P[:,2]-ZB;g=np.linspace(-.2,2.7,600);s_=np.interp(g,*SCALE);I=np.r_[0,np.cumsum((s_[1:]+s_[:-1])/2*np.diff(g))];Q=np.c_[P[:,:2]*np.interp(z,*SCALE)[:,None],np.interp(z,g,I)]
    p,f=_red(Q,F,n);t=BVHTree.FromPolygons(Q.tolist(),F.tolist());o=np.empty_like(p)
    for i,q in enumerate(p):
        h,_,j,_=t.find_nearest(V(q));a,b,c=Q[F[j]];h=np.array(h);nn=np.cross(b-a,c-a);A2=max(nn@nn,1e-20);u=np.cross(c-b,h-b)@nn/A2;v=np.cross(a-c,h-c)@nn/A2;o[i]=np.array([u,v,1-u-v])@P[F[j]]
    return o,f
SK.reduce_=lens
ZB=.82                                   # top of the black block over the path
ip=lambda z,zs,vs:np.interp(z,zs,vs).astype(np.float32)
bump=lambda t,c,w:np.exp(-((t-c)/w)**2)
CAMS=json.loads('''{"F":[[[0.99486,-0.09716,-0.02867],[-0.02021,0.08696,-0.99601],[0.09926,0.99146,0.08455]],[-0.5122,-7.3141,0.6894],3378.0],"L":[[[0.9576,-0.28787,0.01148],[0.02911,0.05705,-0.99795],[0.28662,0.95597,0.06301]],[-1.2759,-4.9907,0.8273],1693.4],"R":[[[0.93494,0.35285,0.03706],[0.01645,0.06122,-0.99799],[-0.35441,0.93367,0.05144]],[2.0076,-5.6367,0.8939],1872.6],"S":[[[0.75284,-0.6582,-0.0019],[0.16446,0.1909,-0.96774],[0.63733,0.72824,0.25196]],[-2.6238,-3.0227,0.2314],731.2],"B":[[[-0.95976,-0.28002,-0.02127],[0.04995,-0.0957,-0.99416],[0.27635,-0.95521,0.10583]],[-0.8783,2.7237,0.7559],961.3],"U":[[[0.98142,-0.18072,-0.06451],[-0.00983,0.28838,-0.95747],[0.19163,0.94031,0.28124]],[-1.1296,-5.1349,0.5285],6262.1],"V":[[[0.74847,-0.66233,-0.03323],[0.11995,0.1845,-0.97548],[0.65223,0.72614,0.21754]],[-3.1906,-3.5817,0.9054],5338.0]}''');PP=dict(U=(605.5,454),V=(605.5,454),F=(1512,2016),L=(340.5,454),R=(340.5,454),B=(340.5,454),S=(170,255.5))
TR=[None]
def cam(M,v,pts,crop=(0,0,1)):
    """drop a drawing made in photo v (pixels in a crop: x0,y0,scale) onto the surface"""
    R,C,f=CAMS[v];R=np.array(R);o=[]
    for x,y in pts:
        d=R.T@np.array([(x/crop[2]+crop[0]-PP[v][0])/f,(y/crop[2]+crop[1]-PP[v][1])/f,1.]);TR[0]=TR[0] or M.tree();h=TR[0].ray_cast(V(C),V(d/np.linalg.norm(d)))
        if h[0] is not None:o.append(tuple(h[0]))
    return np.array(o).reshape(-1,3)
c1=(1120,1500,1.2097);c2=(1210,1500,2.9167);c3=(1120,2200,2.143);fz=(1120,1500,.95);sa=(1330,1990,2.1);fl=(90,40,1.35);fr=(100,70,1.35);bk=(0,20,1.3);wb=(0,0,2.935)      # crops in which the drawings were read
# ---------------------------------------------------------------- head: built in millimetres of the life-size head frame (x own left, w forward, z up from the pupils); every number is a landmark triangulated from the bust photo and the three-quarter photo (about 1 mm)
HS=1.76;HC=(-.037,-.024,2.132);HR=Rz(-1)@Rx(6)
def skull(x,w,z):
    """crown and jaw: superellipse sections, fitted to the outlines in six photos"""
    t=np.clip((z+125.5)/226.4,0,2);w1=w+4;fr=w1>0;n=np.where(fr,2.34,1.8)
    up=((np.abs((x+1.7)/92.2)**n+np.abs(w1/np.where(fr,105.,95.))**n)**(3.78/n)+t**3.78)**(1/3.78)
    zz=(-190,-150,-120,-95,-70,-45,-20,0,20);a=ip(z,zz,(56,60,65,68.5,70.5,74,79.5,85,87.3));b=ip(z,zz,(97,96,95,95.5,98,99.5,99,99,99.5));bb=ip(z,zz,(86,86,86,87,88,89,90,90.5,90.5))
    lo=(np.abs((x-ip(z,(-70,20),(1.5,-1.7)))/a)**n+np.abs(w1/np.where(fr,b,bb))**n)**(1/n);k=sst(8,32,z);return (up*k+lo*(1-k)-1)*88
BROW=((0,6,13,21,33,45,55,62,68),(11.,12.,15.,20,26.,28.5,24.5,15,4))      # lower edge of the brow
def head_(q):
    x,w,z=q.T;a=np.abs(x);fr=sst(30,55,w);d=skull(x,w,z)
    # the brow: one shelf like a pair of wings; the forehead runs out over the socket, which lies behind it
    zb=ip(a,*BROW);d=d-fr*ip(a,(0,8,22,40,56,70),(4.2,4.3,4.2,3.8,2.6,0))*np.where(z>zb+5,np.exp(-((z-zb-5)/8.)**2),1)*sst(-3.,-.5,z-zb)-fr*(3.2*np.exp(-((a-14)/8.)**2-((z-zb-8)/6.)**2)+1.2*np.exp(-((z-zb-6)/4.5)**2)*sst(62,50,a)*sst(4,14,a)*(1+.5*np.sin(a*.9+z*.5)))
    soc=sst(1.8,-1.8,z-zb)*sst(-26,-6,z)*sst(74,60,a);d=d+fr*soc*ip(a,(0,10,20,33,45,58,72),(2.2,3.8,5.,4.0,2.2,.8,0.))
    # nose: flat bridge with an edge to the side planes, broad round tip and wings
    hb=ip(z,(-40,-30,-12,6,14),(8.5,8.,6.8,7.5,8.));wn=ip(z,(-46,-38,-30,-12,4,13),(114,116.,113.5,107.,101,99.5));sl=ip(z,(-40,-25,0,12),(1.15,1.0,.85,.8))
    nz=smax(w-wn+.012*x*x,.70*(w-wn)+.72*(a-hb)*sl,4.);nz=smax(nz,np.maximum(z-9,-46.5-z+.62*np.maximum(w-101.5,0)),3.);nz=np.maximum(nz,60-w);d=smin(d,nz,6.)
    for e in(-1,1):d=smin(d,ell(q,(e*15.,98.5,-38.),(8.2,11.,7.6)),2.4)
    d=smin(d,ell(q,(0,106,-38),(11.5,10.5,8.)),4.)
    d=d+(w>70)*(2.0*np.exp(-((a-22.8)/2.3)**2-((z+36)/7)**2)+1.2*np.exp(-((a-8.6)/1.8)**2-((z+38)/5)**2))
    # cheeks: broad and calm, one soft furrow from the wing of the nose
    d=d+1.5*fr*np.exp(-((a-(25+.50*(-38-z)))/3.8)**2)*sst(-36,-44,z)*sst(-62,-52,z)
    # moustache: a solid band between nose and mouth, its ends hanging beside the mouth into the beard
    arc=-55-.0185*a*a+.6*np.exp(-(x/4.)**2)*-1                                         # upper outline of the lips (dark line)
    ms=poly2(a,z,[(-9,-44),(12,-44),(21,-45),(30,-50),(37,-59),(40.5,-71),(40,-85),(35,-101),(31.5,-101),(32,-88),(31,-77),(29.5,-69),(23,-63.5),(15,-59),(7,-56.2),(0,-55.4),(-9,-55.4)])
    d=smin(d,ell(q,(0,83,-62),(34,20.5,25)),9.);d=d-fr*((3.0+1.6*np.exp(-(x/13)**2)*sst(-60,-54,z)+1.8*sst(22,30,a))*sst(2.2,-3.6,ms)+.30*np.sin(a*.62-z*.3)*sst(-1,-4,ms))
    d=d-fr*(2.0*np.exp(-((a-50)/14)**2-((z+26)/11)**2)-1.0*np.exp(-((a-50)/13)**2-((z+48)/9)**2))
    # mouth, closed: a full crescent of the upper lip under the moustache, a slit, the narrower lower lip, the hollow over the chin
    ml=-68.6-.0046*x*x;hf_=np.maximum((arc-ml)/2,1.);up=np.clip(1-((z-(arc+ml)/2)/hf_)**2,0,1)**.55*sst(30,24,a);lo=np.clip(1-((z-ml+5.2)/5.4)**2,0,1)**.55*sst(23,10,a)
    d=d-fr*(2.6*up*(1+.25*np.exp(-(x/7.)**2))+2.0*lo)
    d=d+fr*(1.2*np.exp(-((z-arc-.2)/1.8)**2)*sst(31,27,a)+1.3*np.exp(-((z-ml)/1.4)**2)*sst(30,26,a)+1.4*np.exp(-((a-28.5)/3.8)**2-((z+71)/3.4)**2)+1.5*np.exp(-((z+86)/5.)**2)*sst(28,12,a))
    d=smin(d,ell(q,(0,82,-100),(30,16,15)),10.)                                      # chin under the beard
    # eyes: full lids over a shallow socket, open and calm
    lx=(a-34.5)/17.5;hi=.4+7.0*np.clip(1-np.abs(lx+.08)**2.,0,1)-1.0*lx;lo_=.2-3.4*np.clip(1-np.abs(lx-.05)**2.,0,1)-1.0*lx;op=np.maximum(np.maximum(z-hi,lo_-z),(np.abs(lx)-1)*14)
    ew=94.3-.0165*np.maximum(a-15,0)**1.88
    lid=smax(w-ew+.035*(z-3)**2*(z>3)*.5+-.10*np.minimum(z+2,0),np.maximum(np.abs(lx)-1.05,0)*12+np.maximum(z-15.,(-10-z)*.6),9.);d=smin(d,np.maximum(lid,70-w),8.)
    ball=w-(ew-2.0)+.09*np.maximum(z+1,0)+.010*(z+1)**2+.0045*(a-34)**2;d=smax(d,-np.maximum(op,-ball),.5)
    d=d+fr*(1.4*np.exp(-((z-hi-6.0+1.2*lx*lx)/1.6)**2)*sst(1.12,.9,np.abs(lx))+.7*np.exp(-((z-lo_+9.2-2.*lx*lx)/2.4)**2)*sst(.95,.55,np.abs(lx)))      # crease of the lid, fold under the eye
    d=d+np.where(op<.2,1,0)*fr*2.0*sst(6.0,1.0,np.hypot(a-33.8,z-2.2))                       # hollowed iris
    return d
EAR=[(1,19.5),(11,13),(18,1),(22,-14),(25,-30),(29,-47),(29.5,-58),(25,-66),(16,-67),(7,-56),(-2,-34),(-12,-12),(-17,3),(-12,15)]
def ears(q):
    x,w,z=q.T;a=np.abs(x+1.);o=poly2(w,z,EAR);xo=ip(z,(-66,-50,-28,-11,5,20),(76.5,79.5,86,92.5,94,89))-.10*np.maximum(w-4,0)
    rim=np.exp(-((o+3.4)/2.6)**2)*sst(26,14,w+.0*z)                        # plate with a rolled rim behind and above
    out=xo+1.8*rim-3.6*sst(-5.5,-10.,o)*sst(-50,-32,z)+1.6*np.exp(-((o+11.5)/1.6)**2)*sst(-30,-10,z)*(w<6)-1.5*sst(-56,-60,z)*0;return smax(smax(o,a-out,3.2),xo-22-a,2.)
def fhead(P):
    q=hframe(P,HC,HR,HS);return smin(head_(q),ears(q),3.)*.001*HS
def beard(P):
    q=hframe(P,HC,HR,HS);x,w,z=q.T
    # broad and flat: from ear to ear straight down, then drawn in a little to the hands
    zz=(-262,-235,-205,-172,-142,-112,-88,-66,-48);a=np.abs(x-ip(z,(-240,-100),(8,1)));hw=ip(z,zz,(52,58,64,68,70,70.5,70,68,62));fw=ip(z,zz,(114,114,112,108.5,103.5,99,95.5,90,80))
    u=np.clip(a/hw,0,1.2);d=smax(w-fw+ip(z,zz,(34,33,31,28,26,26,28,34,40))*u**3.0,a-hw,9.);return smax(d,np.maximum(z+60-.2*a,np.maximum(-262-z,-w-25)),24.)*.001*HS
def bun(P):
    # it grows out of the scalp on a broad base, only a crease between them
    d=smin(ell(P,(-.050,.040,2.345),(.083,.076,.048)),ell(P,(-.047,.038,2.300),(.086,.078,.050)),.03);d=d+.0016*np.sin(np.arctan2(P[:,1]-.04,P[:,0]+.05)*7+P[:,2]*40)*.6+.0010*N2(P*1.5)
    return d
def ribbon(P):
    """two flat strips of cloth from the bun down to the collar"""
    q=hframe(P,HC,HR,HS);x,w,z=q.T;k=skull(x,w,z);o=None
    for x0,x1 in((-42,-22),(-20,0)):
        e=smax(smax(np.maximum(x0-x,x-x1),np.abs(k)-5.5,1.5),np.maximum(w+20,np.maximum(z-96,-122-z)),1.5);o=e if o is None else np.minimum(o,e)
    return o*.001*HS
# ---------------------------------------------------------------- hands
# joints triangulated from three photos: straight, parallel, blunt fingers; the front hand is the statue's left, the other rises behind it
def finger(P,t,k,r0,r1):
    t,k=np.array(t),np.array(k);m1=t+(k-t)*.36+A(0,-.003,.002);m2=t+(k-t)*.66+A(0,-.004,.003)
    d=chain(P,[t+(k-t)/np.linalg.norm(k-t)*r0*.8,m1,m2,k],[r0*.92,r0*1.04,(r0+r1)/2*1.02,r1],.004,flat=((0,1,0),1.08));return smin(d,ell(P,m2+A(0,-.002,0),(r1*1.02,r1*.98,r1*1.02)),.006)
LF=(((-.143,-.318,1.700),(.000,-.342,1.647)),((-.160,-.320,1.666),(-.014,-.350,1.612)),((-.158,-.324,1.629),(-.022,-.352,1.576)),((-.146,-.326,1.594),(-.030,-.348,1.541)))
RF=(((-.006,-.272,1.758),(-.070,-.292,1.680)),((.034,-.276,1.749),(-.034,-.292,1.668)),((.053,-.280,1.716),(-.004,-.290,1.648)))
def Lh(P):
    f=None
    for n,(t,k) in enumerate(LF):e=finger(P,t,k,(.0142,.0150,.0146,.0128)[n],(.0182,.0188,.0184,.0168)[n]);f=e if f is None else smin(f,e,.0025)
    p=un([limb(P,np.array(k)+A(-.004,.003,0),w,(.0195,.040)) for (t,k),w in zip(LF,((.075,-.315,1.578),(.072,-.318,1.560),(.070,-.316,1.545),(.066,-.312,1.530)))],.022)
    p=smin(p,limb(P,(.055,-.315,1.553),(.17,-.285,1.535),(.055,.062),flat=((0,1,0),1.25)),.03)
    return smin(f,p,.010)
def Rh(P):
    f=None
    for n,(t,k) in enumerate(RF):e=finger(P,t,k,(.0150,.0156,.0145)[n],(.0190,.0195,.0185)[n]);f=e if f is None else smin(f,e,.0025)
    p=un([limb(P,k,(-.105,-.268,1.565),(.022,.045)) for t,k in RF],.02)
    p=smin(p,limb(P,(-.055,-.262,1.590),(-.19,-.245,1.490),(.058,.066),flat=((0,1,0),1.15)),.03)
    return smin(f,p,.010)
# ---------------------------------------------------------------- robe
N1=Noise(4,.16);N2=Noise(9,.05)
def oval(x,y,cx,cy,a,b,n=2.6,th=0.):
    if not isinstance(th,float):c,s=np.cos(th),np.sin(th);X=(x-cx)*c+(y-cy)*s;Y=-(x-cx)*s+(y-cy)*c
    else:X,Y=x-cx,y-cy
    r=(np.abs(X/a)**n+np.abs(Y/b)**n)**(1/n);return (r-1)*np.minimum(a,b)*np.clip(.55+.45*r,.55,1.2),X/a,Y/b
def under(P):
    """the lower robe that spreads over the block"""
    x,y,z=P.T;zz=(0,.05,.12,.20,.30,.45);t=np.arctan2(y,x);f=.013*np.sin(t*13+1.)+.008*np.sin(t*23+z*5);f=f*sst(-.35,.0,y+.0)
    bk_=sst(.0,.22,y);d,_,_=oval(x,y,.0,.06,ip(z,zz,(.462,.452,.430,.400,.372,.33))*(1-bk_)+bk_*ip(z,zz,(.455,.430,.385,.350,.33,.32)),ip(z,zz,(.410,.400,.376,.346,.318,.25))*(1-bk_)+bk_*ip(z,zz,(.405,.375,.332,.295,.27,.25)),2.4);d=d*.9-.35*f*ip(z,(0,.3),(1.,.3));d=smax(d,z-.46,.02)
    # the feet: two big rounded masses, and pipes of cloth between them
    for cx,a,tp,sl in((-.180,.118,.185,.35),(.262,.112,.180,.15)):
        q=np.stack([(x-cx)/a,(y+.205)/.190,(z-.0)/tp],1);r0=(np.abs(q[:,0])**2.6+np.abs(q[:,1])**2.6+np.maximum(q[:,2],0)**2.4)**(1/2.5);d=smin(d,smax((r0-1)*.115*np.clip(.6+.4*r0,.6,1.2),-z,.01),.055)
    for cx,a,h in((-.045,.034,.16),(.045,.040,.20),(.115,.030,.14)):d=smin(d,limb(P,(cx,-.335,.0),(cx+.004,-.262,h+.06),(a*1.15,a*.7)),.035)
    return smax(d,-z,.004)
def over(P):
    """the upper robe: chest, back, and its skirt with a hem all round"""
    x,y,z=P.T;zz=(.15,.27,.40,.60,.90,1.20,1.34,1.50,1.68,1.80,1.88,1.95,2.02);hw=ip(z,zz,(.385,.372,.345,.320,.300,.285,.275,.305,.335,.330,.250,.170,.13));yf=ip(z,zz,(-.272,-.274,-.256,-.240,-.225,-.212,-.205,-.172,-.165,-.155,-.140,-.115,-.09));yb=ip(z,zz,(.390,.350,.300,.265,.250,.235,.222,.235,.240,.225,.205,.175,.15));cx=ip(z,zz,(.01,.01,.0,-.01,-.02,-.02,-.02,-.03,-.03,-.034,-.036,-.036,-.036))
    d,_,_=oval(x,y,cx,(yf+yb)/2,hw,(yb-yf)/2,ip(z,(.3,1.2,1.7,1.9),(2.9,2.9,2.7,2.2)));d=d*.92;t=np.arctan2(y,x)
    sd=np.exp(-((np.abs(np.degrees(t))-20)/28)**2)+np.exp(-((np.degrees(t)-60)/40)**2)*0;d=d-ip(z,(.2,.5,1.2),(.012,.007,0))*np.sin(t*17+z*3)*sst(-.18,-.05,y)*sst(.30,.12,y)
    hz=.245+.030*np.sin(x*17+.6)*(y<0)+.012*np.sin(x*41)*(y<0);hz=np.where(y>0,.245*(1-sst(0,.15,y))+sst(0,.15,y)*(.105+.75*(x*x)),hz);d=smax(smax(d,hz-z,.006),z-1.97,.03)
    # upper back panel with its own rounded hem
    bz=.315+1.5*np.maximum(np.abs(x+.02)-.12,0)**1.6*1.4;d=np.minimum(d,smax(smax(d-.020,bz-z,.006),np.maximum(z-1.33,.10-y),.006))
    # belt: three cords
    for zc in(1.372,1.340,1.308):d=smin(d,np.hypot(d+.002,z-zc)-.0150,.003)
    return d
Zs=(.48,.51,.575,.665,.755,.89,.98,1.07,1.14,1.20,1.30,1.36,1.46,1.55)
def sleeve(P,s):
    """one wide sleeve hanging from the forearm: planes that touch it, as measured in the photos, and hanging loops of cloth on its outside"""
    x,y,z=P.T;x=x*s
    if s<0:
        ho=ip(z,Zs,(.33,.355,.397,.418,.428,.432,.440,.442,.444,.448,.452,.456,.470,.476));fr=ip(z,(.48,.56,.755,1.04,1.50),(.150,.205,.262,.272,.300));dg=ip(z,(.48,.6,.8,1.1,1.5),(.31,.355,.385,.395,.405));bk_=ip(z,(.67,.85,1.04,1.27,1.55),(.30,.345,.367,.378,.396));xi=ip(z,(.48,.755,1.030,1.042,1.5),(.240,.215,.150,.128,.118));zt=.470+.40*np.maximum(y+.144,0)+.20*np.maximum(-.12-y,0)+.10*np.maximum(x-.30,0);yb=.17
    else:
        ho=ip(z,Zs,(.30,.325,.362,.388,.396,.401,.408,.414,.416,.416,.422,.430,.438,.445));fr=ip(z,(.48,.56,.755,1.08,1.50),(.215,.250,.280,.312,.366));dg=ip(z,(.48,.6,.8,1.1,1.5),(.33,.365,.385,.392,.400));bk_=ip(z,(.67,.85,1.04,1.27,1.55),(.27,.315,.335,.35,.365));xi=ip(z,(.48,.755,1.075,1.087,1.5),(.235,.170,.105,.082,.075));zt=.465+.34*np.maximum(y+.20,0)+.20*np.maximum(-.18-y,0)+.10*np.maximum(x-.28,0);yb=.195
    # loops: they hang between the elbow at the back and the forearm in front. t = 0 at the back edge .. 1 at the cuff
    g=np.arctan2(-(y+.02),x-.17);t=np.clip((np.degrees(g)+60)/150,0,1)
    rise=.66*np.clip((t-.30)/.70,0,1)**1.55+.07*np.clip((.30-t)/.30,0,1)**1.5;ph=(z-rise-.04)/ip(z,(.5,1.5),(.150,.120))+(.35 if s>0 else 0)+.12*np.sin(t*5+s);w=ph-np.floor(ph);prof=np.where(w<.70,sst(0,.70,w)**1.3,1-sst(.70,1,w))-.45
    am=.0*sst(1.,.62,t)*sst(.50,.66,z)*sst(1.60,1.42,z)*(1+.35*np.sin(np.floor(ph)*2.4))
    k=.075;d=smax(smax(x-ho,.707*x-.707*y-dg,k),smax(.82*x+.58*y-bk_,y-yb,k),k);d=smax(d,-y-fr,.030)-am*prof
    d=smax(d,xi-x,.010);d=smax(d,zt-z,.012);return smax(d,z-(ip(x,(.10,.20,.45),(1.640,1.600,1.505))+.22*(y+.30)),.07)
def arms(P,s):
    # shoulder, upper arm, forearm to the wrist
    if s<0:S,E,W_=(-.325,.040,1.745),(-.368,.010,1.520),(-.115,-.255,1.505)
    else:S,E,W_=(.262,.045,1.755),(.334,-.005,1.520),(.05,-.292,1.518)
    d=smin(limb(P,S,E,(.104,.108)),limb(P,E,W_,(.100,.080 if s<0 else .078)),.05)
    return smax(d,-np.maximum(P[:,0]*s-(.125 if s<0 else .083),P[:,1]+.17),.008)
def f(P):
    x,y,z=P.T;d=np.full(len(P),9.,np.float32)
    if z.min()<.5:d=np.minimum(d,under(P))
    if z.max()>.1:
        o=over(P)
        # the front panel (sash) with straight edges
        xl=ip(z,(.26,.50,.70,1.05,1.45),(-.163,-.146,-.143,-.131,-.120));xr=ip(z,(.26,.50,.70,1.05,1.45),(.083,.083,.078,.068,.060));yp=ip(z,(.26,.50,.80,1.10,1.40),(-.284,-.256,-.238,-.222,-.21));pn=smax(smax(np.maximum(xl-x,x-xr),np.abs(y-yp-.05)-.05,.004),np.maximum(.262-z,z-1.5),.004);o=smin(o,pn,.004);o=smin(o,smax(smax(np.maximum(xl-.095-x,x-xl),np.abs(y-yp-.056)-.05,.006),np.maximum(.262-z,z-1.5),.004),.004)      # the apron (25 cm between its two border lines) and the plain robe beside it, under the sleeve
        if z.max()>1.6:                                                         # shoulders and the neck, collar standing at the back
            for s in(-1,1):o=smin(o,arms(P,s),.05)
            o=smin(o,limb(P,(-.036,.040,1.80),(-.036,.03,2.02),(.125,.100)),.05)
        elif z.max()>1.3:
            for s in(-1,1):o=smin(o,arms(P,s),.05)
        d=np.minimum(d,o)
    if z.max()>.42 and z.min()<1.75:
        for s in(-1,1):
            if (x*s).max()>.02:sl=sleeve(P,s);d=smin(d,sl,.012) if z.max()<1.4 else smin(d,sl,.03)
    if z.max()>1.3 and z.min()<1.95:d=np.minimum(d,smax(Rh(P),-.215-x,.01));d=np.minimum(d,smax(Lh(P),x-.135,.01))
    if z.max()>1.4 and z.min()<1.7:d=smin(d,ell(P,(-.02,-.215,1.575),(.135,.080,.092)),.02);d=smin(d,limb(P,(-.112,-.296,1.645),(.00,-.306,1.598),(.040,.056),flat=((0,1,0),3.)),.012)          # sleeves and wrists close over the hollow in a soft arch
    bd=beard(P) if z.max()>1.55 else None
    if z.max()>1.85:bd=smin(smin(fhead(P),bun(P),.008),bd,.022)
    if bd is not None:d=smin(d,bd,.035);d=np.minimum(d,ribbon(P))
    return d+.0002*N2(P)
HEAD='head' in sys.argv;H=.0023 if HEAD else .005 if 'mid' in sys.argv else .0036
DENSE=os.environ.get('SC_OUT',SK.DIR)+'conf_dense.npz';S2='stage2' in sys.argv          # the full run takes over a minute: '-- stage1' makes the carved mesh, '-- stage2' paints, reduces and saves it (no word: both)
gz=np.linspace(-.1,2.7,2801);sz=np.interp(gz,(0,1.36,1.50,1.80,1.95,2.7),(1,1,1.2,1.25,1.6,1.6));Iz=np.r_[0,np.cumsum((sz[1:]+sz[:-1])/2*np.diff(gz))]-.1      # the grid is finer over the hands and finest over the head
def f_(Q):z=np.interp(Q[:,2],Iz,gz);k=np.interp(z,gz,sz);return f(np.c_[Q[:,:2]/k[:,None],z].astype(np.float32))*k.astype(np.float32)
if S2:_d=np.load(DENSE);M=Mesh(_d['P'],_d['F'])
elif HEAD:M=sculpt(f,(-.56,-.50,1.62),(.56,.44,2.42),H)
else:M=sculpt(f_,(-.62,-.62,0),(.62,.56,float(np.interp(2.42,gz,Iz))),H*1.1);_z=np.interp(M.P[:,2],Iz,gz);M.P=np.c_[M.P[:,:2]/np.interp(_z,gz,sz)[:,None],_z];M.dirty()
print('verts',len(M.P),round(time.time()-t0,1))
# ---------------------------------------------------------------- the chisel: every line is drawn on the photo it was read from
bu=(190,0,1);v_=(0,0,1)
def ln_(v,crop,pts,w,d,kind='groove',**k):
    p=cam(M,v,spline(pts,14),crop)
    if len(p)>1:M.stroke(p,w,d,kind,**k)
def face():
    for i in range(12):                                                      # hair of the brows, short curved cuts
        t=i/11;x=610-8-t*42;y=ip(np.array([x]),(560,575,598,625,650,690),(304,281,268,271,277,293))[0];ln_('U',bu0,[(x+5,y-1),(x-1,y-10),(x-9,y-17)],.0036,.0012,'groove');x=612+i*7;y=ip(np.array([x]),(560,575,598,625,650,690),(304,281,268,271,277,293))[0];ln_('U',bu0,[(x-3,y-1),(x+2,y-11),(x+9,y-18)],.0036,.0012,'groove')
        x=716+i*5.5;y=ip(np.array([x]),(712,739,770,790,811),(292,279,275,276,286))[0];ln_('U',bu0,[(x-2,y-1),(x+2,y-10),(x+9,y-17)],.0036,.0012,'groove')
    for p in([(588,222),(640,212),(700,212),(752,222)],[(600,204),(660,196),(728,200)]):ln_('U',bu0,p,.008,.0012)
bu0=(0,0,1)
def strands():
    # a few long shallow furrows
    U_=[([(606,508),(604,560),(612,620),(632,690),(655,740)],1),([(792,430),(784,510),(781,580),(768,640),(742,700)],1),([(774,470),(767,540),(764,600),(748,660)],.7),([(806,470),(803,540),(798,610),(782,690),(772,715)],1),([(552,520),(550,570),(562,615),(578,650),(604,740)],1),([(576,480),(574,550),(585,620),(612,710)],.8),([(640,530),(642,600),(656,680),(684,745)],.7),([(746,520),(744,590),(733,660),(720,715)],.6),([(680,540),(686,620),(700,710)],.5),([(714,535),(716,620),(712,700)],.45)]
    V_=[([(498,378),(503,440),(520,490),(548,560),(590,640),(640,705)],1.2),([(515,400),(524,455),(549,520),(585,590),(640,670)],.9),([(541,385),(546,450),(572,520),(610,600)],.7),([(462,408),(492,478),(520,545),(550,608),(604,668)],1.1)]
    R_=[([(384,172),(387,200),(384,230)],1.1),([(394,174),(396,202),(394,236)],1.2),([(404,178),(405,202),(403,230)],1.1),([(375,192),(376,212),(374,236)],.9)]
    for v,L_ in(('U',U_),('V',V_),('R',R_)):
        for p,k in L_:ln_(v,bu0,p,.0085,{'U':.0028,'V':.0052,'R':.0024}[v]*k,'groove',taper=(.2,.25))
def collar():
    ln_('U',bu,[(222,625),(290,700),(345,765),(383,812)],.005,.006,'cut');ln_('U',bu,[(222,625),(290,700),(345,765),(383,812)],.03,.007,'step',side=-1)
    ln_('U',bu,[(716,630),(712,690),(695,750),(672,795)],.005,.006,'cut')
    fh=(1250,1700,1.703)
    for p in([(450,150),(447,205),(455,262)],[(482,130),(476,180),(486,250)],[(405,205),(418,235)],[(60,110),(78,170),(92,215)]):ln_('F',fh,p,.013,.0045,'groove',taper=(.3,.3))
    ln_('F',fh,[(372,246),(400,247),(431,251),(436,268),(438,290)],.030,.008,'step',side=-1)
def cloth():
    F_=[((45,330),(60,395),(95,425),(140,400),(185,345)),((45,440),(62,500),(95,525),(150,480),(198,390))]
    S_=[(300,640),(340,684),(395,655),(430,590),(452,545)],[(300,705),(350,730),(410,690),(455,610),(482,550)],[(300,785),(345,812),(420,760),(478,650),(502,562)],[(303,860),(345,880),(410,835),(470,730),(520,585)],[(310,960),(355,1000),(405,955),(460,850),(505,700)],[(332,1045),(380,1062),(440,965),(490,830),(530,680)]
    for i,p in enumerate(S_):ln_('S',wb,p,(.034,.050,.052,.036,.022),(.004,.008,.0075,.004,.002),'fold',side=-1,taper=(.06,.4));ln_('S',wb,[(x+2,y+9) for x,y in p[:4]],.008,.0022,'cut')
    for p in([(215,345),(213,470),(205,592)],[(196,360),(188,470),(178,570)]):ln_('L',fl,p,.013,.008,'groove',taper=(.1,.05))
    fr2=(200,-160,1.25)
    L_=[[(285,610),(306,655),(345,688),(388,676)],[(262,612),(285,690),(325,735),(378,722)],[(250,640),(275,740),(320,800),(374,784)],[(250,700),(275,800),(320,860),(372,843)],[(246,790),(275,870),(320,915),(369,895)],[(250,870),(285,940),(330,965),(366,945)]]
    for i,p in enumerate(L_):ln_('R',fr2,p,(.020,.032,.040,.036),(.004,.0085,.0105,.008),'fold',side=-1,taper=(.25,.12));ln_('R',fr2,[(x-1,y+9) for x,y in p],.010,.003,'groove',taper=(.3,.2))
    ln_('F',c1,[(424,738),(434,735),(446,732)],.010,.016,'groove',taper=(0,0))
    for p in([(388,350),(390,450),(386,552)],[(374,392),(374,480),(372,548)],[(402,360),(404,470),(400,600),(392,760)]):ln_('R',fr,p,.013,.008,'groove',taper=(.1,.05))
    for p,w,k in(([(275,783),(281,812),(285,842)],.024,.014),([(301,764),(308,796),(306,830)],.018,.009),([(337,764),(334,796),(324,829)],.020,.011),([(387,756),(375,792)],.013,.008),([(440,700),(462,770),(475,849)],.024,.014),([(452,694),(481,783),(495,842)],.022,.012),([(464,722),(495,796),(511,836)],.020,.010)):ln_('R',(0,0,1),p,w,k*1.5,'groove',taper=(.35,.05))
    for p,w,k in(([(171,790),(166,852)],.020,.009),([(152,764),(138,790),(125,812)],.018,.008)):ln_('L',(0,0,1),p,w,k*1.5,'groove',taper=(.35,.05))
    # the back
    for p in([(480,192),(500,300),(512,440),(520,570),(546,738)],):ln_('B',bk,p,.05,.016,'step',side=1);ln_('B',bk,p,.018,.009,'groove')
    ln_('B',bk,[(258,250),(262,350),(246,560),(233,690)],.018,.009,'groove')
    for p in([(486,440),(478,600),(440,860),(425,925)],[(498,440),(500,600),(466,800),(446,915)],[(514,560),(510,700),(482,880)],[(512,250),(532,400),(546,560),(562,700)],[(545,300),(566,450),(576,600)]):ln_('B',bk,p,.018,.0075,'fold')
    for p in([(208,298),(221,320),(242,334)],[(216,292),(228,308),(250,322)],[(301,296),(284,320),(268,333)],[(370,303),(348,318),(328,330)]):ln_('B',(0,0,1),p,.024,.0110,'groove',taper=(.35,.35))
    for p in([(335,150),(392,133),(470,152)],[(325,160),(392,146),(478,162)]):ln_('B',bk,p,.010,.008,'groove')
if not HEAD and not S2:cloth()
if not HEAD and not S2:collar()
if not S2:face();strands()
QUICK='quick' in sys.argv
if HEAD or QUICK:SK.DIR=SK.save.__globals__['DIR']=os.environ.get('SC_OUT',SK.DIR);M.P[:,2]+=ZB;M.C=np.tile(lin('b4a795'),(len(M.P),1));SK.reduce_=_red;save('head' if HEAD else 'body',[M],150000,600,ao=.4,ao_r=.15);sys.exit()
if not S2:
    M.smooth(2);M.smooth(4,mask=sst(1.86,1.92,M.P[:,2]));M.smooth(5,mask=sst(1.62,1.50,M.P[:,2]))
    # the point of the chisel: rough cloth, rougher at the feet, smooth face, hands and sash
    q=hframe(M.P,HC,HR,HS);soft=np.maximum(sst(-150,-110,q[:,2])*sst(-20,10,q[:,1]),np.maximum(sst(.05,.0,np.minimum(np.abs(M.P[:,0]+.03)-.12,9))*(M.P[:,1]<-.2)*(M.P[:,2]>.27)*(M.P[:,2]<1.40),sst(.22,.17,np.abs(M.P[:,0]+.03))*sst(-.24,-.27,M.P[:,1])*sst(1.40,1.45,M.P[:,2])))
    G1=Noise(21,.022,14);G2=Noise(22,.0105,16);am=.0009*sst(.60,.90,M.P[:,2]*0+.8)*(1-.85*soft);M.disp((G1(M.P)*.10+G2(M.P)*.90)*am*.22)
    if 'stage1' in sys.argv:np.savez(DENSE,P=M.P,F=M.F);print('DENSE',len(M.P),round(time.time()-t0,1));sys.exit()
# fine carving: narrow dark furrows laid on the surface
from a_monuments import tri as _tri
G=B('g')
def cutline(v,crop,pts,w=.0036,n=10,off=.0016,m='m_carve'):
    p=cam(M,v,spline(pts,n),crop)
    if len(p)<2:return
    nn=np.array([tuple(M.tree().find_nearest(V(q))[1]) for q in p]);t=np.gradient(p,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);sd=np.cross(t,nn);W=w/2*np.clip(np.minimum(np.linspace(0,8,len(p)),np.linspace(8,0,len(p)))+.35,0,1)[:,None];q=np.concatenate([p+sd*W+nn*off,p-sd*W+nn*off]);k=len(p);Fc=[]
    for i in range(k-1):Fc+=[(i,i+k+1,i+k),(i,i+1,i+k+1)]
    q[:,2]+=ZB;_tri(G,q,Fc,m,False)
def sash():
    L_=[[(97,24),(245,17)],[(97,32),(245,25)],[(116,110),(250,103)],[(92,178),(255,171)],[(92,268),(256,262)],[(80,666),(278,661)],[(78,723),(283,719)],[(75,788),(287,784)],[(146,773),(210,770)],[(150,712),(190,710)],[(146,846),(215,843)]]
    for p in L_:cutline('F',sa,p,.0042,5)
    cutline('F',sa,[(70,861),(292,856)],.008,6)
    for i in range(14):t=i/13;cutline('F',sa,[(80+t*204,870),(70+t*234,1078)],.0045,4)
    for p in([(80,290),(78,600),(68,870),(56,1088)],[(255,20),(262,400),(284,740),(296,900),(316,1082)]):cutline('F',sa,p,.007,8)
    a=np.linspace(0,2*np.pi,15)
    for rr in(22,42):cutline('F',sa,[(172+rr*np.cos(t),338+rr*.95*np.sin(t)) for t in a],.0042,18)
    cutline('F',sa,[(172+66*np.cos(t),338+66*np.sin(t)) for t in np.linspace(-.3,3.3,9)],.0042,14)
    for p in([(100,432),(118,490),(102,550),(80,590)],[(130,432),(150,500),(126,572),(82,630)],[(160,440),(180,510),(156,582),(96,650)],[(190,450),(212,520),(186,592),(130,660)],[(218,470),(236,540),(211,612),(165,662)],[(246,500),(256,560),(236,622),(204,660)],[(268,560),(263,620),(246,660)],
        [(110,262),(106,215),(116,186)],[(130,262),(128,215),(138,186)],[(152,262),(150,215),(166,182),(190,186),(200,225),(198,262)],[(170,262),(170,222),(178,204),(184,225),(182,262)],[(216,262),(220,215),(212,186)],[(236,262),(240,215),(232,184)],[(112,100),(112,58),(138,42),(164,58),(164,98)],[(184,98),(184,56),(210,40),(238,54),(238,96)],[(138,98),(138,66)],[(211,96),(211,64)]):cutline('F',sa,p)
    for p in([(250,690),(320,672),(360,690),(378,730),(374,790)],[(262,705),(310,692),(345,715),(352,757)],[(268,722),(305,712),(328,738)],[(640,662),(680,640),(712,646)],[(645,690),(675,668),(700,672)]):cutline('U',bu,p)
if not HEAD:sash()
# ---------------------------------------------------------------- the surface: bush-hammered cloth, finer face and hands
def rough(M):
    q=hframe(M.P,HC,HR,HS);face=sst(-125,-95,q[:,2])*sst(-30,0,q[:,1]);return face
M.P[:,2]+=ZB;M.dirty();M.paint('a1998c',cav=.34,var=.012,edge=.05,streak=.05,top=('979082',.20),foot=('8d8573',.10),dark='4d473c')
fl_=Noise(31,.0125,16)(M.P);M.C*=(1+.07*np.random.default_rng(3).normal(size=len(M.P))+.05*fl_)[:,None];M.tone('6e675b',.38*sst(1.35,1.9,fl_));M.C=np.clip(M.C,.02,1)         # the black grain of the granite, no clouds
q=hframe(M.P-A(0,0,ZB),HC,HR,HS);M.tone('6f6758',.55*sst(6.2,4.2,np.hypot(np.abs(q[:,0])-33.8,q[:,2]-2.6))*(q[:,1]>70)*sst(-3.6,-2.,q[:,2]));M.tone('3f3a31',.5*sst(2.6,1.2,np.hypot(np.abs(q[:,0])-33.8,q[:,2]-3.6))*(q[:,1]>70))      # irises, a shade darker
# ---------------------------------------------------------------- block, hedge, kerb
b=B('x');b.box(-.6,.6,-.573,.573,.24,ZB,'side','bt');b.box(-.78,.78,-.75,.75,.04,.24,'side','b')
b.face([(-.6,-.573,ZB),(.6,-.573,ZB),(.6,.573,ZB),(-.6,.573,ZB)],'top');b.face([(-.49,-.465,ZB+.0015),(.49,-.465,ZB+.0015),(.49,.465,ZB+.0015),(-.49,.465,ZB+.0015)],'inlay')
b.box(-.003,.001,-.5745,-.573,.24,ZB,'joint','b')
RK=2.87;n=72
for i in range(n):
    a0,a1=(2*math.pi*(i+d)/n for d in(0,1));pt=lambda r_,a,z:(r_*math.cos(a),r_*math.sin(a),z);o=.012*math.sin(i*2.3)+.01*math.sin(i*5.1);o2=.012*math.sin((i+1)*2.3)+.01*math.sin((i+1)*5.1);tc='kerb' if (i//3)%4 else 'kerbd'
    b.face([pt(RK+o,a0,0),pt(RK+o2,a1,0),pt(RK+o2-.012,a1,.115),pt(RK+o-.012,a0,.115)],tc);b.face([pt(RK+o-.012,a0,.115),pt(RK+o2-.012,a1,.115),pt(RK-.13,a1,.122),pt(RK-.13,a0,.122)],tc);b.face([pt(RK-.13,a0,.122),pt(RK-.13,a1,.122),pt(RK-.13,a1,.05),pt(RK-.13,a0,.05)],tc);b.face([pt(RK-.12,a0,.06),pt(RK-.12,a1,.06),pt(.6,a1,.07),pt(.6,a0,.07)],'soil')
    if i%3==0:w=.004/RK;b.face([pt(RK+.006,a0-w,0),pt(RK+.006,a0+w,0),pt(RK+.004,a0+w,.117),pt(RK+.004,a0-w,.117)],'joint');b.face([pt(RK+.004,a0-w,.117),pt(RK+.004,a0+w,.117),pt(RK-.13,a0+w,.124),pt(RK-.13,a0-w,.124)],'joint')
rg=np.random.default_rng(5);LEAF=('3b5a24','4c6d2e','2c451c','678a3c','56782f')
for i in range(80):                                                          # bare stems under the leaves
    a=rg.uniform(0,2*math.pi);r_=2.58+rg.uniform(-.10,.04);c,s_=math.cos(a),math.sin(a);t_=rg.normal(0,.06,2);w=rg.uniform(.008,.013)
    for k in range(3):q0,q1=2.1*k,2.1*k+2.1;b.face([(r_*c+w*math.cos(q0),r_*s_+w*math.sin(q0),.05),(r_*c+w*math.cos(q1),r_*s_+w*math.sin(q1),.05),(r_*c+t_[0]+w*.6*math.cos(q1),r_*s_+t_[1]+w*.6*math.sin(q1),.36),(r_*c+t_[0]+w*.6*math.cos(q0),r_*s_+t_[1]+w*.6*math.sin(q0),.36)],'stem')
class Leaves(Hard):
    """the clipped hedge: a skin of small triangles and single leaves, each with its own tilt and green, over a plain ring for the far level"""
    def __init__(s,rg):
        s.b=B('hedge');s.col=dict(leaf='32481f',leafd='26371a');s.cut=9;s.b.lathe([(1.39,.2),(1.39,.76),(1.44,.795),(2.57,.795),(2.635,.73),(2.635,.24),(2.52,.18)][::-1],'leaf',24)
        P0,N0,K0=Hard(s.b,dict(leaf='2a3d1c'),.25).tris();n1=Noise(41,.40);n=9300
        rim=np.array([(1.35,.25),(1.34,.70),(1.38,.80),(1.48,.835),(2.02,.84),(2.55,.835),(2.65,.79),(2.69,.68),(2.69,.45),(2.67,.30),(2.60,.17)]);dl=np.linalg.norm(np.diff(rim,axis=0),axis=1)*(rim[1:,0]+rim[:-1,0])/2*np.array([.35,.5,1,1,1,1,1.1,1.1,.9,.55]);k=rg.choice(len(dl),n,p=dl/dl.sum());f_=rg.uniform(0,1,n)[:,None];q=rim[k]*(1-f_)+rim[k+1]*f_;t=rim[k+1]-rim[k];nr=np.c_[-t[:,1],t[:,0]];nr/=np.linalg.norm(nr,axis=1)[:,None];a=rg.uniform(0,2*math.pi,n);ca,sa_=np.cos(a),np.sin(a)
        m=np.c_[nr[:,0]*ca,nr[:,0]*sa_,nr[:,1]];p=np.c_[q[:,0]*ca,q[:,0]*sa_,q[:,1]];p=p+m*(.012*n1(p)+rg.uniform(-.012,.024,n))[:,None]
        g=m+rg.normal(0,.55,(n,3));g/=np.linalg.norm(g,axis=1)[:,None];u=np.cross(g,rg.normal(0,1,(n,3)));u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(g,u);z=rg.uniform(.024,.045,(n,1));T=np.stack([p-u*z,p+u*z*1.1-v*z*.45,p+u*z*.5+v*z*.75],1)
        pal=np.array([lin(q) for q in('2a3c1c','36501f','42602a','53742f','6b8c3f')]);c=pal[rg.choice(5,n,p=(.16,.28,.30,.18,.08))]*np.clip(.35+.65*sst(.15,.60,p[:,2]),0,1)[:,None]*(1+.18*np.clip(m[:,2],0,1))[:,None]
        s.P=np.concatenate([P0,T]);s.N=np.concatenate([N0,g]);s.K=np.concatenate([K0,c])
    def tris(s):return s.P,s.N,s.K
_n=SK._normals;HG=None if HEAD else Leaves(rg)
h=Hard(b,dict(side='1b1d20',top='6d6f71',inlay='3a3c3e',joint='0f1011',kerb='a59b8b',kerbd='978c7b',soil='4a3b2b',stem='8a7a62',**{k:k for k in LEAF}),.25);g=Hard(G,{'m_carve':'847b6a'},9)
save('mon_confucius'+('_head' if HEAD else ''),[M,h]+([] if HEAD else [g,HG]),43000,600)
