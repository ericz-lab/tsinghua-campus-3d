"""The two stone guardian lions before 工字厅 (清华园 gate): mon_lion_gz_w (west: left paw on a cub) and mon_lion_gz_e (east: right paw on a ball), with their plinths.
Run: blender -b -P blender/sc_lion_gz.py -- [draft] [w|e] [plinth = plinth alone] [nohead = old faces]   Sizes: plinth body 1.00 x 1.86 x .50, total height 2.35 (cameras solved, research/sc_lion_gz.md). LGTAG=_x in the environment saves under another name.
Body, cub, ball and plinth are made here; heads, manes, throats and masks come from sc_lion_gz_head.py, whose install() replaces the older head functions below.
Both are carved in the frame of the WEST lion (raised paw and turned head on +x, front -y); the east one is mirrored at the end. z of the animal counts from the top of the plinth ZT."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
ZT=.50;W2,L2=.50,.93
O='w';ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
HC=(-.030,-.468,1.342);HR=Rz(13)@Rx(3);HE=Rz(13)@Rx(3)          # head frame: origin between the ears at the height of the brow edge; the west lion looks 13 deg toward the gate axis, the east one 13
MC=HC                                                            # the mane keeps its place; the face of the east lion sits 28 mm higher
def setup(o):
    global R_,O,CC_,HC
    O=o;HC=MC if o=='w' else (MC[0],MC[1],MC[2]+.028);R_=HR if o=='w' else HE;CC_=curls()
def hw(p):return tuple(np.array(HC)+R_@np.array(p,float))    # head -> lion frame
def mw(p):return tuple(np.array(MC)+R_@np.array(p,float))
def S(P):return np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1)
def tube(P,pts,rs,k=.03,n=14,flat=None):
    """smooth bent tube through a few points"""
    q=spline(np.c_[np.array(pts,float),rs],n);return chain(P,q[:,:3],q[:,3],k,flat)
def cutout(d,e,k=.01):return smax(d,-e,k)
def ip(x,X,Y):return np.interp(x,X,Y).astype(np.float32)
# ------------------------------------------------------------------ mane: base form and curls
def mane0(P):
    d=ell(P,mw((0,-.045,.125)),(.325,.385,.325),R_);q=S((P-A(*MC))@R_);d=smin(d,ell(q,(.150,-.22,.125),(.155,.21,.21)),.06);d=smin(d,limb(P,(-.03,-.42,1.27),(0,-.245,1.09),(.315,.325)),.10);d=smin(d,ell(P,mw((0,.030,.205)),(.265,.265,.265),R_),.06);d=smin(d,ell(P,mw((0,-.075,.195)),(.250,.270,.268),R_),.05)
    # the mane starts behind ear and cheek
    return smax(d,-(q[:,1]-np.interp(q[:,2],[-.60,-.44,-.30,.02,.16,.30,.42],[-.60,-.36,-.075 if O=='w' else -.13,-.075 if O=='w' else -.10,-.17,-.24,-.36]).astype(np.float32))*.85,.045)
def curls():
    """beads of the mane in strands that run from the crown down the neck"""
    c0=np.array(MC)+[0,.0,.05];C=[]
    for ii in range(-12,13):
        i=ii/2;hf=ii%2;od=(1 if hf else int(i)%2)
        col=[]
        for j in range(9):
            a=rad(i*21.0+math.degrees(math.atan2(R_[1,0],R_[0,0]))*max(0,1-j/6));e=78-16.6*j-(8.3*od if not hf else 4.2);el=rad(e);v=np.array([math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el)])
            if e>52 and od or e>70 and i%4 or hf and e>-22:continue
            t=np.linspace(.1,1.,400);f=mane0((c0+t[:,None]*v).astype(np.float32));t0=t[np.argmax(f>0)];r=.086 if O=='w' else .080;p=c0+v*(t0-(.040 if e>45 else .032));q=(p-np.array(MC))@R_;x,y,z=abs(q[0]),q[1],q[2]
            if y<(-.215 if z>.06 else -.05 if z>-.06 else .06)+(.02 if x<.1 else 0) or p[2]<1.10:continue
            col.append((*p,r*(1+.05*math.sin(i*2.3+j*1.7))))
        if col:C.append(np.array(col))
    return C
def curlf(P):
    o=None
    for c in CC_:d=balls(P,c[:,:3],c[:,3],.006);o=d if o is None else smin(o,d,.003)
    return o
# ------------------------------------------------------------------ head
def domef(s):
    """skull dome, cut off sharply at the brow, which rises outwards"""
    x=s[:,0];d=smin(ell(s,(0,-.13,.140),(.242,.37,.250)),ell(s,(0,-.292,.066),(.222,.265,.205)),.05);d=smin(d,ell(s,(0,-.255,.150),(.224,.255,.235)),.04);return smax(d,(-.026+(.38 if O=='w' else .50)*np.maximum(x-.04,0)+.55*np.maximum(x-.12,0)-s[:,2])*.90,.016)
def ondome(az,z):
    t=np.linspace(.05,.6,500);p=np.stack([t*math.sin(rad(az)),-.12-t*math.cos(rad(az)),np.full(500,z)],1).astype(np.float32);return tuple(p[np.argmax(domef(p)>0)])
BR=[ondome(13,.026),ondome(19,.044),ondome(25,.062),ondome(31,.080),ondome(20,.078),ondome(26,.096)]
LIP=[(-.70,-.186),(-.58,-.186),(-.50,-.180),(-.42,-.160),(-.34,-.124),(-.28,-.092),(-.235,-.074)]          # lower edge of the upper lip (y,z)
MOUTH=LIP+[(-.212,-.082),(-.200,-.112),(-.203,-.155),(-.222,-.200),(-.262,-.236),(-.33,-.250),(-.70,-.250)]
MOUTH_E=LIP[:-2]+[(-.300,-.104),(-.280,-.112),(-.272,-.130),(-.276,-.160),(-.292,-.200),(-.320,-.232),(-.36,-.250),(-.70,-.250)]      # east: shorter, narrowing to the corner
def plan(x,y,yc,rx,ry,n=2.7):
    """half-oval plan of the jaws, distance about right near the edge"""
    f=(np.abs(x/rx)**n+np.abs(np.minimum(y-yc,0)/ry)**n)**(1/n);return (f-1)*min(rx,ry)*.95
def headf(P,o):
    q=(P-A(*HC))@R_
    if o=='e':q=np.stack([q[:,0],q[:,1],np.interp(q[:,2],[-.7,-.25,-.19,.025,.405,.6],[-.7,-.25,-.19,-.02,.45,.65]).astype(np.float32)],1)*A(1,1,1)
    s=S(q);x,y,z=s[:,0],s[:,1],s[:,2];ly=[a for a,_ in LIP];lz=[b for _,b in LIP];zl=np.interp(y,ly,lz).astype(np.float32);E_=(.102,-.418,-.024)
    # skull base, and the cheek: one broad smooth column from the temple down into the neck
    d=smin(ell(s,(0,-.15,-.06),(.185,.235,.165)),limb(s,(0,-.15,-.22),(0,-.08,-.48),(.150,.165)),.05)
    ck=chain(s,[(.140,-.215,-.005),(.150,-.150,-.090),(.142,-.140,-.210),(.122,-.180,-.330),(.105,-.20,-.42)],[.066,.074,.070,.064,.060],.04);d=smin(d,ck,.03)
    # upper jaw: short broad wedge, sharp lower rim
    fr=np.clip((-y-.27)/.20,0,1);pl=plan(x,y,-.26,.166,.297);up=smax(pl,(z-(-.040-.46*np.maximum(x-.045,0)*fr+.16*np.clip(y+.46,-.2,0)))*.9,.05);up=smax(up,(zl-z)*.9,.006)
    up=np.minimum(up,smax(smax(pl-.010,(zl-z)*.9,.005),(z-zl-.020)*.9,.012));up=smax(up,y+.17,.02)
    # lower jaw: short, stands back under the upper one, runs straight down as the beard
    pj=plan(x,y,-.17,.125,.200);lo=smax(smax(pj+.42*np.clip(-.275-z,0,.3),z+.250,.008),-.38-z,.03);lo=np.minimum(lo,smax(smax(pj-.011,z+.248,.006),-.276-z,.006));lo=smax(lo,y+.12,.02)
    d=smin(d,lo,.035)
    md=poly2(y,z,MOUTH if o=='w' else MOUTH_E);d=smin(d,smax(smax(ck-.007,md-.018,.008),y+.12,.01),.010);d=cutout(d,smax(md,y+.10,.01),.008)
    d=smin(d,up,.006)
    core=smin(ell(s,(0,-.13,-.165),(.140,.130,.110)),ell(s,(0,-.215,-.232),(.088,.120,.030)),.03);d=np.minimum(d,core)                      # back of the mouth and tongue
    d=np.minimum(d,balls(s,[(.018,-.354,-.243),(.052,-.350,-.243),(.083,-.334,-.243),(.106,-.305,-.242)],.010,.004))
    # brow and skull
    dome=domef(s)
    if o=='w':
        for i,p in enumerate(BR):dome=smin(dome,ln(s-A(*p)*A(.985,.985,1))-(.019 if i<4 else .016),.012)
    d=cutout(d,ell(s,(.100,-.446,-.018),(.058,.056,.050)),.010);d=smin(d,dome,.005)
    # eyes: full balls set under the brow, a lid rolled round them, a fold from the brow corner round the back of the eye
    rg=lambda R,a,b,f,n:[(E_[0]+R*math.cos(rad(k))*.95+f*.3,E_[1]+R*math.cos(rad(k))*.30-f*.95,E_[2]+R*math.sin(rad(k))) for k in np.linspace(a,b,n)]
    d=np.minimum(d,ln(s-A(*E_))-.055);d=smin(d,chain(s,rg(.058,178,362,.018,9),[.012]*9,.01),.010);d=smin(d,ell(s,(.158,-.325,-.015),(.045,.070,.062)),.03);d=smin(d,smax(ell(s,(.112,-.345,-.092),(.062,.125,.052)),(zl-z)*.9,.008),.025)
    # nose: bridge with frown folds, two pads, wings, whisker pads
    d=smin(d,limb(s,(0,-.385,-.036),(0,-.500,-.090),(.046,.044)),.03);d=smin(d,balls(s,[(.030,-.480,-.048),(.056,-.485,-.072)],[.020,.018],.01),.010)
    d=smin(d,ell(s,(.030,-.552,-.100),(.040,.034,.033)),.012);d=smin(d,ell(s,(.076,-.527,-.110),(.032,.036,.027)),.018);d=smin(d,ell(s,(.118,-.478,-.134),(.040,.034,.032)),.014);d=smin(d,ell(s,(0,-.556,-.140),(.036,.022,.024)),.014)
    d=cutout(d,ell(s,(.050,-.583,-.122),(.020,.030,.013)),.006)
    # ears: convex pointed leaves from the brow corner up and back along the skull
    ear=chain(s,[(.206,-.345,.062),(.230,-.322,.122),(.252,-.288,.190),(.266,-.250,.272)],[.054,.070,.058,.010],.03,flat=((.90,-.40,.05),2.5));d=smin(d,ear,.004)
    return d
def headall(P,o):
    if far(P,(0,-.40,1.32),.85):return ln(P-A(0,-.40,1.32))-.75
    d=mane0(P);d=smin(d,headf(P,o),.02);d=smin(d,curlf(P),.008);s=S((P-A(*HC))@R_)
    # deep hollow between jaw and mane, and the small hole under the jaw corner
    d=cutout(d,ell(s,(.275,-.030,-.185) if o=='w' else (.285,-.060,-.255),(.140,.056,.140) if o=='w' else (.105,.034,.060),Rx(-12)),.012);d=cutout(d,ell(s,(.170,-.095,-.355),(.05,.045,.032)),.012)
    return d
# ------------------------------------------------------------------ body
def prism(P,rows,r=.034,sk=0.):
    """squarish pillar: rows (z,x0,x1,y0,y1) from the top down, section a box with rounded corners; sk: the front face stands that much further out on the outer side"""
    R=np.array(rows,float)[::-1];z=P[:,2];a=[np.interp(z,R[:,0],R[:,i]).astype(np.float32) for i in range(1,5)];Y=P[:,1]+(sk*np.clip((P[:,0]-a[0])/(a[1]-a[0]),0,1)*sst(0,1,(a[3]-P[:,1])/(a[3]-a[2]))).astype(np.float32) if sk else P[:,1];q=np.stack([np.abs(P[:,0]-(a[0]+a[1])/2)-(a[1]-a[0])/2+r,np.abs(Y-(a[2]+a[3])/2)-(a[3]-a[2])/2+r],1);d=(ln(np.maximum(q,0))+np.minimum(q.max(1),0)-r)*.86
    return smax(smax(d,z-float(R[-1,0]),.01),float(R[0,0])-z,.01)
def blk(q,c,h,a=0,r=.76):
    """worn stone block, tipped forward by a degrees"""
    return rbox(q,c,h,r*min(h),Rx(a))
def toe(q,A_,B_,hw,lz=(.036,.030),ly=(.034,.027),pit=(8,24)):
    """short square toe: two knuckles as worn blocks"""
    d=smin(blk(q,A_,(hw,ly[0],lz[0]),pit[0]),blk(q,B_,(hw*.97,ly[1],lz[1]),pit[1]),.012);return d
def paw(P,c,yaw=0,w=.25,L=.255,h=1.,back=.10):
    """four-toed paw, thick sloping instep, square toes that touch; c = under the ankle, toe tips at c - L in y"""
    q=(P-A(*c))@Rz(yaw);b=w/4;d=smin(rbox(q,(0,(back-L+.09)/2,.045),(w*.44,(back+L-.09)/2,.052),.045),limb(q,(0,back*.5-.02,.075*h),(0,-L+.135,.066*h),(w*.36,w*.30),flat=((0,0,1),1.25)),.03);D=None
    for i in range(4):
        x=(i-1.5)*b+(.003,-.002,.002,-.003)[i];o=(.024,.003,0.,.015)[i];h_=(.93,1.03,.98,.92)[i];t=toe(q,(x*.96,-L+.098+o,.066*h*h_),(x,-L+.036+o,.038*h),b*.525,(.037*h*h_,.035*h),(.042,.036),(14,12));D=t if D is None else smin(D,t,.004)
    return smin(d,D,.014)
def fist(P,cx,K,b,pit,wr=1.,yaw=0):
    """the raised paw as a compact square fist: K (y,z) of wrist, first knuckles, second knuckles; pit: how far the two rows of blocks tip over; wr: how far the outer toes reach down round what they lie on"""
    q=(P-A(cx,K[1][0],0))@Rz(yaw)+A(0,K[1][0],0);d=limb(q,(0,K[0][0],K[0][1]),(0,K[1][0]+.020,K[1][1]-.008),(b*1.72,b*1.66),flat=((0,.35,.9),1.35));D=None
    for i in range(4):
        x=(i-1.5)*b;o=.012 if i in(0,3) else 0.;t=toe(q,(x*(.95 if o else .97),K[1][0]+o,K[1][1]-o*wr*.8),(x*(.97 if o else 1.),K[2][0]+o*1.6,K[2][1]-o*wr),b*.525,(.047,.044),(.050,.044),pit);D=t if D is None else smin(D,t,.004)
    return smin(d,D,.012)
BC=(.292,-.610,.176);BR0=.178
OV=.733                                                                       # lower edge of the shoulder muscle: a nearly level overhang
RAISED=dict(w=[(.84,.235,.405,-.33,-.15),(.728,.232,.402,-.330,-.155),(.700,.212,.421,-.362,-.158),(.65,.215,.414,-.392,-.198),(.55,.218,.402,-.456,-.280),(.45,.204,.396,-.520,-.330),(.36,.200,.392,-.580,-.388)],
 e=[(.84,.22,.408,-.48,-.20),(.728,.220,.408,-.500,-.225),(.700,.200,.428,-.526,-.228),(.62,.205,.424,-.536,-.304),(.54,.208,.418,-.562,-.388),(.42,.200,.410,-.640,-.500),(.35,.200,.400,-.680,-.560)])
STAND=dict(w=[(.84,.35,.500,-.305,-.12),(.728,.35,.502,-.306,-.125),(.700,.342,.522,-.327,-.108),(.62,.345,.522,-.328,-.112),(.46,.336,.508,-.337,-.130),(.30,.325,.492,-.346,-.170),(.14,.312,.478,-.362,-.205),(.02,.312,.478,-.362,-.205)],
 e=[(.84,.35,.496,-.42,-.22),(.728,.35,.498,-.422,-.232),(.700,.342,.517,-.444,-.215),(.62,.342,.518,-.446,-.228),(.46,.334,.506,-.456,-.250),(.30,.325,.492,-.466,-.285),(.14,.312,.478,-.480,-.320),(.02,.312,.478,-.480,-.320)])
RIDGE=dict(w=[(.446,-.160,.785),(.414,-.194,.715),(.401,-.250,.645),(.391,-.328,.550),(.377,-.388,.450)],e=[(.450,-.190,.785),(.421,-.278,.715),(.416,-.370,.618),(.410,-.455,.538),(.398,-.560,.418)])      # sharp ridge down the rear edge of the raised forearm
FIST=dict(w=(.292,[(-.490,.400),(-.582,.366),(-.642,.314)],.0630,(26,60),1.2),e=(.298,[(-.575,.408),(-.652,.398),(-.748,.340)],.0720,(10,44),1.7))
def egg(s,o,g=0.):
    """haunch: flat outer face, straight upright front edge, back falling away"""
    k=.05 if o=='e' else 0.;d=rbox(s,(.338,.336,.285+k*.5),(.134+g,.240+g,.297+g+k*.5),.120,Rx(-3));d=smin(d,ell(s,(.350,.335,.24),(.128+g,.215+g,.24+g)),.08);return smax(d,plane(s,(0,.505+g,.47+g+k),(0,.72,.69)),.12)
def pos(a,k=.05):
    """max(a,0) with a soft start, so that no crease shows"""
    a=np.maximum(a,0);return a*a/(a+k)
def body(P,o):
    s=S(P)
    d=smin(limb(P,(0,-.12,.80),(0,.30,.40),(.36,.385)),ell(P,(-.015,-.27,.83),(.425,.395,.34)),.12)
    d=smin(d,ell(s,(.180,-.465,.80 if o=='e' else .815),(.195,.215,.20 if o=='e' else .185)),.07);d=smin(d,ell(s,*(((.150,-.440,.775),(.145,.185,.140)) if o=='w' else ((.160,-.450,.730),(.155,.200,.185)))),.05)                       # breast, bulging on both sides of the mask
    d=smin(d,ell(P,(0,.37,.20),(.33,.325,.36)),.10);d=smin(d,ell(P,(0,.13,.74),(.385,.35,.33)),.10)
    d=smin(d,limb(P,(0,-.14,.58),(0,.23,.09),(.25,.18)),.12)                         # belly down to the plinth
    d=smax(d,-ell(s,(.590,.10,.72),(.15,.17,.26)),.10)                          # shallow waist behind the shoulder
    # flank: one smooth wall from the shoulder down to the plinth between foreleg and thigh; between the forelegs the trunk stands back
    x,y,z=P.T;w0=ip(z,[-.02,.10,.25,.40,.55,.70,.85],[.185,.205,.275,.330,.366,.410,.60]);w1=ip(z,[-.02,.10,.25,.40,.54,.62,.70,.85],[.06,.09,.15,.215,.275,.32,.38,.62]);b_=(.15*sst(-.05,.10,x)).astype(np.float32);t=sst(ip(z,[0,.3,.6,.75],[.10,.04,-.06,-.12])-b_,ip(z,[0,.3,.6,.75],[-.04,-.10,-.20,-.26])-b_,y);w_=(w0*(1-t)+w1*t).astype(np.float32);w_=np.where(x>0,w_,w_-.012*(1-t)).astype(np.float32)
    wall=smax(smax(np.abs(x)-np.minimum(w_,.355),ip(z,[0,.2,.45,.70],[.02,-.03,-.10,-.16])-b_-y,.05),smax(y-.40,z-.66,.05),.05);d=smin(d,wall,.10);d=smin(d,smin(limb(P,(.095,-.355,.70),(.175,-.17,.27),(.205,.135)),limb(P,(.130,-.460,.70),(.175,-.325,.36),(.170,.115)),.06) if o=='w' else smin(limb(P,(.095,-.365,.70),(.165,-.17,.30),(.185,.125)),limb(P,(.130,-.455,.71),(.160,-.325,.42),(.160,.100)),.06),.09);cap=sst(.84,.72,z).astype(np.float32);d=np.where(cap>0,smax(d,np.abs(x)-w_-(1-cap)*.4-.4*sst(-.05,.15,y).astype(np.float32),.05),d).astype(np.float32);wd=w_
    # shoulder muscles, cut off below by a nearly level edge over the pillars of the forelegs
    s1=np.stack([np.where(P[:,0]<0,-P[:,0]-.03,P[:,0]),P[:,1],P[:,2]],1);sh=smin(ell(s1,(.335,-.275,.895),(.163,.235,.215)),ell(s1,(.360,-.300,.83),(.140,.190,.150)),.16)
    sh=smin(sh,limb(s1,(.408,-.185 if o=='w' else -.215,.800),(.350,-.40 if o=='w' else -.47,.835),(.080,.108)),.16);lo=OV-1.6*pos(.215-s1[:,0],.03)-3.*pos(P[:,1]+.175,.04);sh=smax(sh,(lo-P[:,2])*.95,.012);d=smin(d,sh,.075);d=smax(d,np.minimum(np.abs(P[:,0])-wd,(lo-z)*.95).astype(np.float32)-.5*sst(-.16,-.02,y).astype(np.float32),.010)
    # haunches: upright egg with a deep groove to the belly; long hind foot
    h=egg(s,o);d=smax(d,-smax(egg(s,o,.020),-(d+.050),.01),.012);d=np.minimum(d,h)
    f=np.where(P[:,0]>0,P[:,0]-(.272 if o=='w' else .284),-P[:,0]-.300).astype(np.float32);q=np.stack([f*np.sign(P[:,0]),P[:,1],P[:,2]],1).astype(np.float32);ft=paw(q,(0,.300,0),yaw=0,w=.312,L=.334 if o=='w' else .356,h=1.72,back=.02);ft=smin(ft,limb(np.stack([f,P[:,1],P[:,2]],1),(.0,.215,.085),(.085,.46,.085),(.118,.105)),.05);d=smin(d,ft,.030)
    # pillars of the forelegs
    m=P*A(-1,1,1);d=smin(d,prism(m,STAND[o]),.012);d=smin(d,prism(P,RAISED[o],sk=.050 if o=='w' else .070),.012);d=smin(d,chain(P,RIDGE[o],[.034,.030,.027,.024,.018],.03),.030)
    # paws
    d=smin(d,paw(m,(.372,-.318 if o=='w' else -.415,0),yaw=2,w=.274,L=.268,h=1.32,back=.09),.022)
    d=smin(d,fist(P,*FIST[o]),.016)
    return d
def cub(P):
    """the cub under the paw: a craggy worn block, smooth sloping brow under the paw, a deep break beside it, limbs at the sides and behind, round its foot two rows of square knobs"""
    if far(P,(.30,-.52,.16),.36):return ln(P-A(.30,-.52,.16))-.24
    q=P-A(.290,-.585,0);d=smin(ell(q,(0,.030,.140),(.146,.165,.152)),rbox(q,(0,.010,.066),(.148,.150,.070),.05),.05)
    d=smin(d,rbox(q,(-.030,-.066,.205),(.092,.080,.072),.045,Rz(10)@Rx(24)),.020)                                      # brow, a plane falling forward
    d=smin(d,un([rbox(q,(-.052,-.140,.158),(.044,.024,.026),.020,Rz(16)),rbox(q,(.022,-.146,.160),(.034,.022,.030),.018,Rz(-6))],.004),.008)
    d=smin(d,chain(q,[(-.110,-.010,.215),(-.146,-.050,.160),(-.140,-.085,.120)],[.036,.038,.034],.02),.012)
    d=smin(d,chain(q,[(.080,-.030,.255),(.112,-.066,.205),(.114,-.092,.155)],[.036,.040,.038],.03),.028)                 # limbs
    d=smin(d,chain(q,[(.085,.070,.235),(.150,.055,.150),(.142,.110,.060)],[.046,.046,.042],.02),.008);d=smin(d,un([rbox(q,(.040,.165,.085),(.105,.075,.080),.045,Rz(-12)),blk(q,(.125,.215,.034),(.045,.050,.034))],.02),.012)
    for c,r,R in(((.056,-.120,.215),(.013,.045,.050),Rz(-24)),((.150,-.022,.165),(.045,.010,.060),Rx(16)),((-.128,-.060,.185),(.010,.040,.040),Rz(40)),((.105,.115,.150),(.050,.010,.050),Rz(20))):d=cutout(d,ell(q,c,r,R),.005)
    g=np.random.default_rng(5);K=[]
    for n,a0,a1,R_,h,b in((11,-128,104,.158,.032,.0325),(10,-118,96,.151,.092,.0265)):
        for i in range(n):
            a=a0+(a1-a0)*(i+.5+g.uniform(-.09,.09))/n;t=rad(a);k=g.uniform(.90,1.10);R=R_+g.uniform(-.006,.004);K.append(rbox(q,(R*math.sin(t),-R*math.cos(t)+.006,h+g.uniform(-.003,.005)),(b*k,b*.90,b*g.uniform(.88,1.04)),b*.62,Rz(a)@Ry(g.uniform(-7,7))))
    k=K[0]
    for e in K[1:]:k=np.minimum(k,e)
    return smin(d,k,.004)
def ball(P):
    """the ball, and its ribbon rolled up on the plinth before it"""
    d=ln(P-A(*BC))-BR0;m=(P[:,2]<.06)&(P[:,1]<-.60)
    if m.any():
        q=P[m];sp=lambda c,R,a,sd:[(c[0]+sd*R*(1-f)*math.cos(a+f*9.5),c[1]+R*(1-f)*math.sin(a+f*9.5),.000) for f in np.linspace(0,.85,14)]
        d[m]=np.minimum(d[m],un([chain(q,sp(c,R,a,sd),[.012]*14,.004) for c,R,a,sd in(((.215,-.842),.062,1.6,1),((.085,-.800),.055,1.2,-1))]+[chain(q,[(.13,-.70,.004),(.15,-.76,.006),(.16,-.80,.006)],[.016,.014,.011],.005)],.004))
    return d
MK={}
def maskpos(o):
    k=.0 if o=='w' else .040;MK[o]=((.030,-.765,.930+k),(.036,-.755,.745+k))
def ornaments(P,o):
    """collar, beast mask with bell, ribbons, leaf plates, tufts, tail: hard edges, small blends"""
    s=S(P);L=[]
    # beard hanging from the jaw to the collar
    k=MK[o][1][2];L.append(limb(P,(0,-.60,k+.34),(.01,-.585,k+.02),(.150,.120)));L.append(limb(P,(.025,-.735,k+.33),(.036,-.690,k+.03),(.080,.050)));L.append(limb(P,(.025,-.66,k+.30),(.036,-.60,k-.02),(.10,.06)))
    # mask: a small beast's head, ring and round bell in its mouth
    c=MK[o][0];q=(P-A(*c))/1.18;u=S(q)
    m=smin(ell(u,(0,0,.02),(.088,.060,.080)),ell(u,(0,-.045,-.035),(.058,.040,.032)),.02);m=smin(m,ell(u,(.036,-.050,.035),(.026,.020,.018)),.008);m=smin(m,ell(u,(0,-.075,-.012),(.020,.018,.016)),.008)
    m=cutout(m,ell(u,(.036,-.062,.012),(.018,.014,.010)),.004);m=smin(m,limb(u,(.072,-.012,.058),(.092,.000,.020),(.022,.014)),.012);m=smin(m,limb(u,(.03,-.02,.085),(.07,0,.105),(.022,.012)),.012);m=cutout(m,ell(u,(0,-.075,-.066),(.040,.03,.012)),.005);L.append(m*1.18)
    g=P-A(*MK[o][1]);b=ell(g,(0,0,0),(.068,.062,.072));b=smin(b,limb(g,(0,.0,.06),(0,.0,.10),(.022,.024)),.008);b=cutout(b,rbox(g,(0,-.065,-.040),(.045,.03,.005),.002),.004);L.append(b)
    d=un(L,.006)
    return d
def onbody(x,z,o,off=0):
    t=np.linspace(-1.1,.2,900);p=np.stack([np.full(900,x),t,np.full(900,z)],1).astype(np.float32);return (x,float(t[np.argmax(body(p,o)<0)])-off,z)
def line2(u,v,pts,w):
    """2D distance to a band of half width w along a polyline"""
    q=spline(pts,14);d=np.full(len(u),9.,np.float32)
    for (a,b),(c,e) in zip(q,q[1:]):x,y=c-a,e-b;t=np.clip(((u-a)*x+(v-b)*y)/(x*x+y*y),0,1);d=np.minimum(d,np.hypot(u-a-t*x,v-b-t*y))
    return d-w
def relief(P,bd,o):
    """flat raised pieces that follow the body: collar, ribbons, leaf plates"""
    x,y,z=P[:,0],P[:,1],P[:,2];ax=np.abs(x);L=[]
    return un(L,.003) if L else np.full(len(P),9.,np.float32)
FOLD=dict(w=[[(-.27,.66),(-.19,.53),(-.10,.43),(-.045,.32),(-.02,.20),(0,.06)],[(-.25,.71),(-.19,.60),(-.10,.51),(-.01,.41),(.025,.29),(.035,.06)],[(-.14,.70),(-.115,.60),(-.02,.49),(.05,.375),(.07,.25),(.07,.06)],[(.02,.69),(.01,.58),(.045,.46),(.10,.33),(.11,.20),(.10,.06)],[(.13,.62),(.125,.50),(.145,.38),(.15,.25),(.135,.10)]],
 e=[[(-.31,.60),(-.21,.50),(-.10,.42),(-.02,.32),(.02,.20),(.03,.06)],[(-.24,.60),(-.14,.51),(-.03,.42),(.04,.31),(.06,.18),(.06,.06)],[(.10,.52),(.11,.40),(.12,.28),(.11,.12)]])
def folds(x,z,o):
    """deep skin folds that run from the breast down between the legs and draw together there: a rounded ridge, a sharp furrow on its upper side"""
    out=np.zeros(len(x))
    for i,p in enumerate(FOLD[o]):
        q=spline(p,16);best=np.full(len(x),9.);sg=np.zeros(len(x));T=np.zeros(len(x))
        for j,((a,b),(c,e)) in enumerate(zip(q,q[1:])):
            dx,dz=c-a,e-b;l=dx*dx+dz*dz;t=np.clip(((x-a)*dx+(z-b)*dz)/l,0,1);u,v=x-a-t*dx,z-b-t*dz;d=np.hypot(u,v);k=d<best;best[k]=d[k];sg[k]=((dx*v-dz*u)/math.sqrt(l))[k];T[k]=((j+t)/15)[k]
        u=sg;w=1-.45*T;out+=(.0125*np.exp(-(u/(.020*w))**2)-.0165*np.exp(-((u-.030*w)/(.0095*w))**2))*sst(0,.14,T)*(best<.09)*(1. if o=='w' else .7)
    return out
pocket=None      # set by the head script: recess for the mask
def surf(P,o):
    bd=body(P,o);d=np.minimum(bd,relief(P,bd,o));h=headall(P,o);h=smax(h,(.93-P[:,2]-1.5*np.maximum(.27-np.abs(P[:,0]),0)).astype(np.float32),.08);d=smin(d,h,.03)      # the mane ends in the shoulders: its field must not run down over the forelegs
   
    if pocket:d=cutout(d,pocket(P,o),.014)
    d=smin(d,ornaments(P,o),.010)
    d=np.minimum(d,cub(P)) if o=='w' else np.minimum(d,ball(P))
    # flat bosses low on the rump
    s=S(P)
    H=[(.395,.468,.40,.070),(.408,.508,.28,.070),(.392,.530,.14,.066),(.448,.425,.31,.036),(.345,.560,.33,.062),(.330,.580,.20,.066),(.442,.445,.17,.036),(.300,.585,.07,.06)];d=smin(d,balls(s,[h[:3] for h in H],[h[3]*(.90 if o=='w' else 1.02) for h in H],.008),.014)
    # tail: a flame lying on the rump, locks rolled outwards (not seen in any photo)
    L=[chain(P,[(0,.66,.04),(0,.695,.22),(0,.685,.44),(0,.600,.64)],[.045,.060,.056,.030],.02)]+[chain(s,h,[.024,.036,.050],.012) for h in([(0,.68,.12),(.080,.675,.17),(.130,.640,.24)],[(0,.69,.27),(.078,.670,.35),(.120,.635,.43)],[(0,.68,.45),(.062,.635,.55),(.088,.590,.62)])]
    d=smin(d,un(L,.010),.016)
    return smax(d,-(P[:,2]+.012),.004)
def weather(M,sd):
    """worn skin with separate small pits"""
    a,b,c=Noise(sd,.16)(M.P),Noise(sd+1,.045)(M.P),Noise(sd+2,.018)(M.P);M.disp(.0006*a+.0003*b+.0002*c-.0005*np.clip(b+c-2.6,0,1))
def blotch(M,sd,k=.42):
    g=Noise(sd+50,.22)(M.P)*.6+Noise(sd+51,.05)(M.P)*.35+Noise(sd+52,.015)(M.P)*.25;M.tone('857b6d',k*sst(.25,1.5,g+.35*np.clip(-M.N[:,2],0,1)))
def skin(M,o):
    """broad planes: take every small dent out of trunk, shoulders, legs and haunches, but not out of paws, ridges, curls and the head"""
    x,y,z=M.P[:,0],M.P[:,1],M.P[:,2]-ZT;ax=np.abs(x);m=sst(.13,.24,z)*sst(1.10,.98,z)
    m*=1-sst(.24,.17,ax)*sst(-.42,-.52,y)*sst(.62,.70,z)                         # beard, mask, bell
    m*=1-sst(.41,.50,y)*sst(.52,.44,z)                                          # curls and tail
    m*=1-sst(.20,.18,ax)*sst(.50,.58,y)
    k=np.min([np.linalg.norm(M.P-np.array(p)-[0,0,ZT],axis=1) for p in spline(RIDGE[o],24)],axis=0);m*=sst(.035,.075,k)      # ridge and elbow tufts
    m*=1-sst(.12,.18,x)*sst(-.38,-.46,y)*sst(.52,.44,z);n=int(70*(.005/M.h)**2)+4      # raised paw, cub, ball
    lo=sst(.045,.015,np.abs(z-OV+.004))*sst(.16,.22,ax)*sst(.02,-.06,y);M.smooth(n,m*(1-.8*lo));M.sm=m
def tangent(M,c,tilt=0):
    """nearest skin point, its smoothed normal and the axes across and up the skin"""
    d=np.linalg.norm(M.P-c,axis=1);i=d.argmin();n=unit((M.N*np.exp(-(d/.05)**2)[:,None]).sum(0));v=unit(np.array([0,0,1.])-n*n[2]);u=np.cross(v,n);a=rad(tilt);return M.P[i],n,u*math.cos(a)+v*math.sin(a),v*math.cos(a)-u*math.sin(a)
def marks(M,o):
    """raised oval pad on each shoulder, furrow between shoulder and breast; east: coil rosette above the pad and the collar line from there to the mask"""
    for sg in(1,-1):
        c,n,u,v=tangent(M,np.array([sg*(.49 if sg>0 else .52),-.385 if o=='w' else -.405,(.925 if o=='w' else .905)+ZT]),(8 if o=='w' else 24)*sg);q=M.P-c;a,b=q@u,q@v;b=b+.10*a*a/.07;ra,rb=(.070,.115) if o=='w' else (.080,.114);r=np.hypot(a/(ra*(1+(.10 if o=='w' else -.26)*np.clip(-b/rb,-1,1))),b/rb);k=(M.N@n>.1)*(np.abs(q@n)<.09)
        M.disp(k*((.0135 if o=='w' else .0105)*sst(1.08,.88,r)+.0045*np.clip(1-r*r,0,1)-.0060*np.exp(-((r-1.11)/.055)**2)))
        f=[(.292,1.02),(.262,.92),(.236,.81),(.226,.74)];p=M.cast([(sg*x_,0,z_+ZT) for x_,z_ in f],(0,-1,0))
        if len(p)>2:M.stroke(p,[.020,.030,.030,.024],[.004,.012,.014,.007],'groove',(.3,.3))
    for c,R in[([(.55,-.205,.800),(.52,-.185,.738)],.030) if o=='w' else ([(.55,-.225,.826),(.54,-.200,.778),(.52,-.185,.732)],.026)]:      # tufts at the elbow
        for p in M.onto(np.array(c)+[0,0,ZT]):r=np.linalg.norm(M.P-p,axis=1)/R;M.disp(.021*np.sqrt(np.clip(1-r*r,0,1))-.004*np.exp(-((r-1.12)/.12)**2))
    if o=='w':      # curl laid over the upper end of the pad
        c,n,u,v=tangent(M,np.array([.46,-.37,1.045+ZT]));w=lambda a,b:c+u*a+v*b;M.stroke(M.onto([w(-.085,-.020),w(-.045,.012),w(.010,.016),w(.055,-.012),w(.066,-.050)]),.013,.0085,'ridge',(.25,.35));M.stroke(M.onto([w(-.075,-.045),w(-.040,-.016),w(.006,-.010),w(.040,-.032)]),.008,.005,'groove',(.3,.3));return
    c,n,u,v=tangent(M,np.array([.372,-.535,.990+ZT]));c0=c;q=M.P-c;r=np.hypot(q@u,q@v);k=(M.N@n>.2)*(np.abs(q@n)<.05);M.disp(k*(.012*sst(.048,.036,r)));M.stroke(M.onto([c+u*(-.034*(1-f)*math.cos(f*11))+v*(.034*(1-f)*math.sin(f*11)) for f in np.linspace(0,.86,26)]),.0050,.0062,'groove',(.05,.1))
    p=M.cast([(x_,0,z_+ZT) for x_,z_ in spline([(.340,.952),(.300,.906),(.255,.868),(.200,.846),(.145,.834),(.090,.826)],26)],(0,-1,0));k=np.min([np.linalg.norm(M.P-c,axis=1) for c in p],axis=0);M.smooth(int(40*(.005/M.h)**2)+4,sst(.055,.020,k)*sst(.052,.075,np.linalg.norm(M.P-c0,axis=1)))
    p=M.onto(p);M.stroke(p,.0115,.0105,'groove',(.08,.08));M.line=[(p,.010)]      # collar line: one clean shallow groove
def soft(M):
    """evener normals on the broad planes: the light mesh takes each normal from one dense point"""
    n=M.N;q=M.lap(n,max(3,int(14*(.005/M.h)**2)),.6);n=n+(q-n)*np.clip(M.sm,0,1)[:,None];M._n=n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
def lion(o):
    setup(o);maskpos(o)
    f=lambda P:surf(P-A(0,0,ZT),o)
    M=sculpt(f,(-.60,-1.30,ZT-.012),(.60,1.02,ZT+1.92),.005);q=(M.P-np.array(HC)-[0,0,ZT])@R_;M.keep=.8*np.clip(1.5-np.linalg.norm((q-[0,-.42,-.08])/[.26,.28,.24],axis=1),0,1)
    zq=q[:,2] if o=='w' else np.interp(q[:,2],[-.7,-.25,-.19,.025,.405,.6],[-.7,-.25,-.19,-.02,.45,.65]);x=np.abs(q[:,0]);pu=np.linalg.norm(np.stack([x-.117,(q[:,1]+.471)*.5,zq+.024],1),axis=1);gr=np.exp(-((pu-.021)/.0042)**2);dot=np.clip(1.4-pu/.007,0,1);y_,z_=M.P[:,1],M.P[:,2]-ZT;zc=.930+.17*sst(-.62,-.12,y_);sp=np.exp(-((np.abs(M.P[:,0])-.030)/.007)**2)*sst(.12,.22,y_)*sst(.80,.72,y_)*(z_>.55)
    skin(M,o)
    M.disp(-.005*sp-.0045*gr-.006*dot-.006*np.exp(-((z_-zc)/.006)**2)*(q[:,2]<-.30)*sst(-.02,-.10,y_)*(np.abs(M.P[:,0])>.10)*(o=='w'));eyes=np.clip(gr*.8+dot,0,1);md=poly2(q[:,1].astype(np.float32),zq.astype(np.float32),MOUTH if o=='w' else MOUTH_E);mth=sst(.002,-.018,md)*(x<.17)*np.clip(1.15+(q[:,1]+.30)*3.0,.35,1)
    M.disp(folds(M.P[:,0].astype(np.float32),z_.astype(np.float32),o)*sst(.10,.02,y_)*sst(.10,-.30,M.N[:,1])*sst(.80,.50,np.abs(M.N[:,0]))*sst(.05,.13,z_)*sst(.225,.195,M.P[:,0])*sst(-.322,-.300,M.P[:,0]))
    R3=np.array(RIDGE[o])[1:]+[.018,-.043,ZT];M.stroke(M.onto(R3),.012,.0045,'groove',(.10,.25));marks(M,o)
    for p in(([(.13,-.69,.86),(.23,-.64,.86),(.32,-.56,.90)],[(.10,-.69,.80),(.22,-.65,.80),(.31,-.58,.82)]) if o=='w' else ()):M.stroke(M.onto(np.array(p)+[0,0,ZT]),.016,.0075,'groove',(.3,.4))
    weather(M,11 if o=='w' else 21)
    BR=.6*sst(.36,.22,np.abs(M.P[:,0]))*sst(-.33,-.45,M.P[:,1])*sst(.50,.62,z_)*sst(1.12,1.0,z_)      # the breast is a good deal darker than the brow
    M.paint('b9b6ad' if o=='w' else 'bcb7ac',cav=.66,edge=.18,var=.10,streak=.07,dark='463a2e',seed=3 if o=='w' else 8,cs=(.006,.020,.045));M.tone('4a4036',eyes*.75);M.tone('33261f',mth*.85)
    hc=(.275,-.030,-.185) if o=='w' else (.275,-.060,-.250);hr=(.150,.075,.150) if o=='w' else (.125,.050,.085);u=np.linalg.norm((np.stack([x,q[:,1],q[:,2]],1)-hc)/hr,axis=1);M.tone('3d332b',(.85 if o=='w' else .5)*sst(1.12,.72,u))
    n1,n2,n3=Noise(4,.30)(M.P),Noise(14,.08)(M.P),Noise(15,.022)(M.P);under=sst(.72,.55,z_)*sst(.44,.30,np.abs(M.P[:,0]))*sst(.35,-.05,y_)*sst(.42,.18,M.P[:,0]);M.tone('75654f',under*np.clip(.20+.12*n1+.08*n2,0,.45))      # rain does not reach the belly and the folds
    M.tone('d3ccbd',.45*sst(.35,.95,M.N[:,2])*sst(-.7,.9,n1+.4*n2)*(z_>.12));M.tone('6f6350',.38*sst(.10,.0,z_+.02*n2));
    for p,w_ in getattr(M,'line',[]):d=np.min([np.linalg.norm(M.P-c,axis=1) for c in spline(p,60)],axis=0);M.tone('54483a',.70*sst(1.3*w_,.2*w_,d))
    g=np.clip(Noise(33,(.030,.030,.55))(M.P)*.7+Noise(34,(.012,.012,.30))(M.P)*.4,0,1.3);M.C=M.C*(1-.24*BR)[:,None];M.tone('6a5641',.24*g*sst(.24,.12,np.abs(M.P[:,0]-.03))*sst(.90,.74,z_)*sst(.12,.30,z_)*sst(.05,-.15,M.P[:,1])*sst(.1,-.3,M.N[:,1]))      # brown streaks run down below the mask
    u=sst(.50,1.30,M.P[:,2]-ZT);M.P=M.P+u[:,None]*(A(-.05,.125,0) if o=='e' else A(-.02,.06,0));M.dirty()      # both sit more upright, the east one more: seen by laying the render over off_gongziting.jpg
    return M
def flip(M):
    n=M._n if isinstance(M,Block) else None;M.P=M.P*[-1,1,1];M.F=M.F[:,::-1];M.dirty()
    if n is not None:M._n=n*[-1,1,1]
    return M
def spiral(u,v,c,r,turns=1.75,a0=0,side=1):
    """points of a spiral line, outer end first"""
    return [(c[0]+side*r*(1-f)*math.cos(a0+f*turns*2*math.pi)+.0,c[1]+r*(1-f)*math.sin(a0+f*turns*2*math.pi)) for f in np.linspace(0,.86,11)]
class Seq:
    """stands in for the search tree in save(): the planar patches share edge points, so every vertex must find itself and not its neighbour across the edge"""
    def __init__(s,P):
        s.P=P;s.i=0;s.k=KDTree(len(P))
        for i,v in enumerate(P):s.k.insert(v,i)
        s.k.balance()
    def find(s,v):
        if s.i<len(s.P) and np.abs(s.P[s.i]-v).max()<1e-6:s.i+=1;return v,s.i-1,0.
        return s.k.find(v)
class Soup:
    """planar pieces and rounded strips with true edges. pts in the frame of one side of the block: u along, n outward, z up"""
    def __init__(s):s.T=[];s.G=[];s.M=[];s.put=lambda u,n,z:(u,n,z)
    def vec(s,h):return np.array(s.put(*h),float)-np.array(s.put(0,0,0),float)
    def tri(s,p,hint,g=0,nn=None):
        q=np.array([s.put(*a) for a in p],float);m=np.cross(q[1]-q[0],q[2]-q[0]);l=np.linalg.norm(m)
        if l<1e-10:return
        k=1 if m@s.vec(hint)>0 else -1;s.T.append(q[::k]);s.G.append(g);s.M.append(np.tile(m*k/l,(3,1)) if nn is None else np.array([unit(s.vec(v)) for v in nn])[::k])
    def poly(s,p,hint=(0,1,0),g=0,nn=None):
        for i in range(1,len(p)-1):s.tri((p[0],p[i],p[i+1]),hint,g,None if nn is None else (nn[0],nn[i],nn[i+1]))
    def flat(s,out,n,holes=(),g=0,hint=(0,1,0)):
        """polygon with holes in the plane n=const, points (u,z)"""
        from mathutils.geometry import tessellate_polygon
        L=[[V((a,b,0)) for a,b in out]]+[[V((a,b,0)) for a,b in h] for h in holes];F=[p for l in L for p in l]
        for t in tessellate_polygon(L):s.tri([(F[i][0],n,F[i][1]) for i in t],hint,g)
    def strip(s,A_,B_,hint,g=0,closed=False):
        """quads between two point rows; hint one vector or one per step"""
        m=len(A_)
        for i in range(m if closed else m-1):
            j=(i+1)%m;h=hint(i) if callable(hint) else hint;s.poly((A_[i],A_[j],B_[j],B_[i]),h,g)
    def sweep(s,R,N,g=0,closed=False):
        """rounded band: rows R of points with rows N of normals"""
        for a,b,p,q in zip(R,R[1:],N,N[1:]):
            m=len(a)
            for i in range(m if closed else m-1):j=(i+1)%m;s.poly((a[i],a[j],b[j],b[i]),np.array(p[i])+p[j]+q[i]+q[j],g,(p[i],p[j],q[j],q[i]))
    def rib(s,p,w,n0,n1,closed=False,g=0):
        """raised flat band of width w along a line of (u,z) points"""
        p=np.array(p,float);t=np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];o=np.stack([-t[:,1],t[:,0]],1)*w/2;a,b=p+o,p-o;at=lambda q,n:[(u,n,z) for u,z in q]
        s.strip(at(a,n1),at(b,n1),(0,1,0),g,closed);s.strip(at(a*1.,n1),at(a+o*.55,n0),lambda i:(o[i][0]*9,.05,o[i][1]*9),g,closed);s.strip(at(b,n1),at(b-o*.55,n0),lambda i:(-o[i][0]*9,.05,-o[i][1]*9),g,closed)
    def mesh(s,cut=.15):
        P=np.array(s.T);G=np.array(s.G);Q=np.array(s.M)
        for _ in range(9):
            L=np.linalg.norm(P-np.roll(P,-1,1),axis=2);j=L.argmax(1);m=L.max(1)>cut*1.5
            if not m.any():break
            i=np.where(m)[0];sp=lambda X:(X[i,j[i]],X[i,(j[i]+1)%3],X[i,(j[i]+2)%3]);a,b,c=sp(P);h=(a+b)/2;x,y,z=sp(Q);w=x+y;w=w/np.maximum(np.linalg.norm(w,axis=1),1e-9)[:,None]
            P=np.concatenate([P[~m],np.stack([a,h,c],1),np.stack([h,b,c],1)]);Q=np.concatenate([Q[~m],np.stack([x,w,z],1),np.stack([w,y,z],1)]);G=np.concatenate([G[~m],G[m],G[m]])
        return Block(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),Q.reshape(-1,3),np.repeat(G,3))
class Block(Mesh):
    """the masonry: its normals are given (flat on the planes, round on the worn edges) and are never averaged"""
    def __init__(s,P,F,Q,g):super().__init__(P,F);s._n=Q;s.g=g
    def lap(s,w,n=1,k=.6):return np.asarray(w,float)
def oval(c,k,n=30):
    """cusped oval: union of a tall and a wide ellipse"""
    a=np.linspace(0,2*math.pi,n,endpoint=False);r=np.maximum(1/np.hypot(np.cos(a)/(k*.86),np.sin(a)/.112),1/np.hypot(np.cos(a)/k,np.sin(a)/.094));return [(c+r[i]*math.cos(a[i]),.290+r[i]*math.sin(a[i])) for i in range(n)]
def shrink(L,c,f):return [(c+(u-c)*(1-f*.92),.290+(z-.290)*(1-f*.66)) for u,z in L]
ZC,ZB,FD=.455,.132,-.050                                                      # top of the flat part of the cloths, ledge of the foot, ground of the sunk fields
def edge(sd,F0,F1,chips,yo,cl,joint=None):
    """worn upper edge of one side: list of (u,inset,drop) between the corner roundings F0,F1; 2-5 cm, irregular, with separate chips"""
    n=Noise(sd,.42);U=set(np.round(np.arange(F0,F1,.055),4))|{F0,F1,cl[0],cl[1],cl[0]-.006,cl[1]+.006}
    if joint:U|={joint-.001,joint+.001}
    cs=[c for c in chips];U={u for u in U if not any(abs(u-c)<w for c,w,_,_ in cs)};n2=Noise(sd+9,.13);f=lambda u:float(np.clip(.025+.006*n(np.array([[u,0,0]]))[0]+.0035*n2(np.array([[u,0,0]]))[0],.015,.038)) if not(joint and u>joint) else .010
    E=[(u,f(u),f(u)) for u in U]
    for c,w,i,d in cs:E+=[(c-w,f(c-w),f(c-w)),(c-w*.45,i,d*.9),(c+w*.35,i*.8,d),(c+w,f(c+w),f(c+w))]
    return sorted(E)
def side(b,H,F,cl,E,yo=0,joint=None,coin=False,plain=False,carts=(-1,1),worn=0.,sd=0,rolls=()):
    """one side: face with sunk field, bands, cloth slab, frames on the posts. cl=(uL,zL,tip u,tip z,uR,zR) outline of the cloth; E = worn upper edge"""
    u0,u1=E[0][0],E[-1][0];end=joint or u1;N_=.011;T=[(u,.50-d) for u,_,d in E if u<=end+1e-6];out=[(u0,ZB),(end,ZB)]+T[::-1]
    if plain:b.flat(out,0)
    else:
        fz0,fz1=.136,.412;D=FD;fl=[(yo-F,fz0),(yo+F,fz0),(yo+F,fz1),(yo-F,fz1)];holes=[fl]
        for sg in carts:
            c=yo+sg*F+sg*(H-F-sg*yo)/2-(.012*sg if H<.6 else 0);k=min(.084,(H-F-abs(yo))*.42);R=oval(c,k);holes.append(R)
            q=1-worn*.45;Q=[(0,0),(.055,-.0115*q),(.11,-.0010),(.30,-.0005),(.355,-.0085*q),(.41,-.0010),(.60,-.0005),(.645,-.0060*q),(.69,-.0010)];L=[[(u,n,z) for u,z in shrink(R,c,f)] for f,n in Q]
            for A_,B_ in zip(L,L[1:]):b.strip(A_,B_,(0,1,0),closed=True)
            b.flat([(u,z) for u,_,z in L[-1]],-.0010)
        b.flat(out,0,holes);b.flat(fl,D)
        for p,q,h in(((-1,fz0),(-1,fz1),(1,0,0)),((1,fz0),(1,fz1),(-1,0,0)),((-1,fz1),(1,fz1),(0,0,-1)),((-1,fz0),(1,fz0),(0,0,1))):b.poly(((yo+p[0]*F,0,p[1]),(yo+q[0]*F,0,q[1]),(yo+q[0]*F,D,q[1]),(yo+p[0]*F,D,p[1])),h)
        for z0,z1,n in((.318,.358,-.032),(.170,.200,-.024),(fz0,.156,-.010)):        # plain band; ledge under the petals; lower band
            a,c=yo-F,yo+F;b.flat([(a,z0+.004),(c,z0+.004),(c,z1-.006),(a,z1-.006)],n);b.sweep([[(a,n,z1-.006),(c,n,z1-.006)],[(a,n-.006,z1),(c,n-.006,z1)]],[[(0,1,0)]*2,[(0,.3,1)]*2]);b.poly(((a,n-.006,z1),(c,n-.006,z1),(c,D,z1),(a,D,z1)),(0,0,1));b.poly(((a,n,z0+.004),(c,n,z0+.004),(c,D,z0),(a,D,z0)),(0,0,-1))
        # cloth: a slab standing over the field, worn double border with fret marks, running up over the rounded edge
        uL,zL,ut,zt,uR,zR=cl
        def row(d,n):
            o=[]
            for ue,ze in((uL,zL),(uR,zR)):
                dx,dz=ue-ut,ze-zt;l=math.hypot(dx,dz);nx,nz=-dz/l*np.sign(dx),abs(dx)/l;o.append((ut+nx*d,zt+nz*d,dx,dz))
            (x1,z1,a1,b1),(x2,z2,a2,b2)=o;m1,m2=b1/a1,b2/a2;x=(z2-z1+m1*x1-m2*x2)/(m1-m2);z=z1+m1*(x-x1);r=[(x,n,z)]
            for ue,(x0,z0,a,b_),at in((uL,o[0],0),(uR,o[1],1)):
                m=b_/a;ze=z0+m*(ue-x0);p=(ue,n,ze) if ze<=ZC else (x0+(ZC-z0)/m,n,ZC);r.insert(0,p) if at==0 else r.append(p)
            return r
        g_=.0038*(1-worn*.4);Q=[(0,N_-.006),(.004,N_-.0015),(.009,N_),(.017,N_),(.0195,N_-g_),(.0235,N_-g_),(.026,N_),(.066,N_),(.0685,N_-g_),(.0725,N_-g_),(.075,N_)]
        for (d,n),(d2,n2) in zip(Q,Q[1:]):b.strip(row(d,n),row(d2,n2),(0,1,0),1)
        p=row(Q[-1][0],N_);top=[(u,N_,.50-d) for u,_,d in E if uL-1e-6<=u<=uR+1e-6];side_=lambda q,ue:[(ue,N_,ZC)] if q[2]<ZC-1e-6 else []
        b.flat([(u,z) for u,_,z in p+side_(p[2],uR)+top[::-1]+side_(p[0],uL)[::-1]] if abs(p[2][0]-uR)<1e-6 or abs(p[0][0]-uL)<1e-6 else [(u,z) for u,_,z in p]+[(uR,ZC)]+[(u,z) for u,_,z in top[::-1]]+[(uL,ZC)],N_,g=1)
        q0=row(0,N_-.006);b.strip(q0,[(u,D,z) for u,_,z in q0],lambda i:(0,0,-1),1)
        for ue,q,h in((uL,q0[0],-1),(uR,q0[2],1)):b.poly(((ue,N_,q[2]),(ue,N_,top[0 if h<0 else -1][2]),(ue,0,top[0 if h<0 else -1][2]),(ue,0,q[2])),(h,0,0),1)
        r_=np.random.default_rng(sd+7)       # fret marks between the border lines, many worn away
        a,m_,c=row(.046,0);per=.047
        for p,q in((m_,a),(m_,c)):
            p,q=np.array(p)[[0,2]],np.array(q)[[0,2]];l=np.linalg.norm(q-p);t=(q-p)/l;w=np.array([-t[1],t[0]])
            for i in range(int((l-.05)/per)):
                if r_.random()<.40+.25*worn:continue
                o=p+t*(.045+i*per);b.rib([o+w*.011-t*.014,o+w*.011+t*.012,o-w*.009+t*.012,o-w*.009-t*.005],.0070,N_-.0010,N_+.0013*(1-.4*worn),g=1)
        for c,zr,R_r in rolls:              # rolled ribbon ends hanging over the edge
            for f in(1.,.70,.42):b.rib([(c+R_r*f*math.cos(t),zr-R_r*f*.80*math.sin(t)) for t in np.linspace(-.25,math.pi+.25,14)],.010,N_-.001,N_+.0055,g=1)
        if coin:
            c=zt-.052+.018*(coin!=1);cs=1. if coin==1 else .60;ci=lambda r,n:[(ut+r*cs*math.cos(t),n,c+r*cs*math.sin(t)) for t in np.linspace(0,2*math.pi,28,endpoint=False)];q=.0115*cs;g1,g2=(N_-.001,N_-.005) if coin==1 else (N_-.003,N_-.0055)
            for (r,n),(r2,n2) in zip(((.046,N_-.006),(.043,g1),(.036,g1),(.033,g2)),((.043,g1),(.036,g1),(.033,g2),(.0325,g2))):b.strip(ci(r,n),ci(r2,n2),(0,1,0),closed=True)
            sq=[(ut-q,c-q),(ut+q,c-q),(ut+q,c+q),(ut-q,c+q)];b.flat([(u,z) for u,_,z in ci(.0325,0)],g2,[sq]);hole=-.016 if coin==1 else g2-.004;b.flat(sq,hole);w=ci(.046,N_-.006);b.strip(w,ci(.046,D),lambda i:(w[i][0]-ut,0,w[i][2]-c),closed=True)
            for i in range(4):(u,z),(p,r)=sq[i],sq[(i+1)%4];b.poly(((u,g2,z),(p,g2,r),(p,hole,r),(u,hole,z)),(ut-(u+p)/2,0,c-(z+r)/2))
        elif zt>.2:
            c=zt-.018;w=[(ut+.019*math.cos(t),N_-.003,c+.022*math.sin(t)) for t in np.linspace(0,2*math.pi,18,endpoint=False)];b.poly(w);b.strip(w,[(u,D,z) for u,_,z in w],lambda i:(w[i][0]-ut,0,w[i][2]-c),closed=True)
    if joint:           # later block behind the joint
        j,q=joint+.008,.004;u=[(a,.50-d) for a,_,d in E if a>j];b.poly(((joint,0,ZB),(joint,0,.46),(joint,-.03,.46),(joint,-.03,ZB)),(1,0,0),3);b.poly(((j,q,ZB),(j,q,.488),(j,-.03,.488),(j,-.03,ZB)),(-1,0,0),3);b.flat([(joint,ZB),(j,ZB),(j,.49),(joint,.49)],-.03,g=3);b.flat([(j,ZB),(u1,ZB),(u1,.488),(j,.488)],q,g=2)
def petals(sides):
    """small petals under the upper edge, the row of fat lotus petals and pearls by threes: whole petals only; k = how much is left of them"""
    def f(P):
        z=P[:,2];d=np.full(len(P),.05,np.float32)
        for un_,H,F,yo,k in sides:
            u,n=un_(P);u=u-yo;m=(np.abs(n+.030)<.06)&(np.abs(u)<F+.01)
            if not m.any():continue
            u,n,w=u[m],n[m],z[m];sp=2*F/round(2*F/.115);i=np.floor(u/sp);v=u-sp*(i+.5);bg=.030*k
            h=np.maximum(w-.236,0);e=(np.hypot(v/(sp*.475),h/.058)-1)*.050;c=(np.hypot(v/(sp*.30),np.maximum(w-.228,0)/.044)-1)*.034;e=smax(e,n+.048-bg+.10*np.maximum(.24-w,0),.030);e=smax(e,.194-w,.004);e=e+.0035*k*np.exp(-(c/.005)**2)
            sp=2*F/round(2*F/.115);v=u+sp/2-sp*(np.floor((u+sp/2)/sp)+.5);e=np.minimum(e,ell(np.stack([v,n+.047,w-.386],1).astype(np.float32),(0,0,0),(sp*.46,.010+.024*k,.026)))
            g=np.round(u/.225)*.225;t=u-g;t=t-.037*np.clip(np.round(t/.037),-1,1);e=np.minimum(e,np.sqrt(t*t+(w-.180)**2+(n+.027+.012*(1-k))**2)-.0095-.0055*k);d[m]=np.minimum(d[m],smax(e,np.abs(u)-F,.001))
        return d
    return sculpt(f,(-.52,-.95,.14),(.52,.95,.42),.0045,biggest=False)
def plinth(o):
    b=Soup();w=o=='w';F_=lambda u,n,z:(u,-(L2+n),z);B_=lambda u,n,z:(-u,L2+n,z);E_=lambda u,n,z:(W2+n,u,z);W_=lambda u,n,z:(-(W2+n),-u,z)
    # radii of the vertical corners in the order front-left, front-right (the raised side), back-right, back-left; the +x -y corner of the west plinth is broken off
    rc=(.040,.066,.046,.040) if w else (.052,.046,.014,.014);yo,fl=(0.,.705) if w else (-.085,.625);jt=None if w else .712
    S_=[dict(put=F_,H=W2,F=.310,c=(rc[0],rc[1]),cl=(-.350,ZC,0,.226,.350,ZC),chips=[(-.395,.030,.036,.052),(.05,.022,.030,.018)] if w else [(.395,.036,.050,.036),(-.24,.024,.022,.034)],coin=1 if w else .6,worn=.7 if w else .2,sd=1),
     dict(put=E_,H=L2,F=fl,c=(rc[1],rc[2]),cl=(-.675,ZC,-.010,.200,.665,ZC) if w else (-.708,.420,-.060,.238,.690,ZC),chips=[(.80,.04,.046,.066),(-.36,.03,.034,.020),(.30,.022,.018,.034)] if w else [(-.80,.034,.030,.050),(-.43,.026,.036,.020),(.36,.030,.020,.034)],yo=yo,joint=jt,carts=(-1,1) if w else (-1,),worn=1. if w else 0.,sd=2,rolls=() if w else ((-.285,.462,.050),(-.560,.468,.052))),
     dict(put=B_,H=W2,F=.310,c=(rc[2],rc[3]),cl=(-.350,ZC,0,.226,.350,ZC),chips=[(-.36,.03,.04,.05)] if w else [],coin=w,plain=not w,sd=3),
     dict(put=W_,H=L2,F=fl,c=(rc[3],rc[0]),cl=(-.675,ZC,0,.205,.675,ZC) if w else (-.690,ZC,.060,.238,.700,.430),chips=[(.75,.03,.032,.050)] if w else [(-.40,.03,.03,.044)],yo=yo,joint=jt,carts=(-1,1) if w else (-1,),sd=4,rolls=() if w else ((-.285,.462,.050),(-.560,.468,.052)))]
    # the -x side runs the other way round: its u is -y, so field, joint and outline are mirrored through a flipped frame
    S_[3]['put']=lambda u,n,z:(-(W2+n),u,z);S_[3]['c']=(rc[0],rc[3]);S_[3]['cl']=(-.675,ZC,0,.205,.675,ZC) if w else (-.708,.420,-.060,.238,.690,ZC);S_[2]['put']=lambda u,n,z:(u,L2+n,z);S_[2]['c']=(rc[3],rc[2])
    ring=[]
    for i,q in enumerate(S_):
        b.put=q['put'];e=edge((31 if w else 51)+i,-(q['H']-q['c'][0]),q['H']-q['c'][1],q['chips'],q.get('yo',0),(q['cl'][0],q['cl'][-2]),q.get('joint'))
        if i==2 and not w:e=[(u,.012,.012) for u,_,_ in e]
        side(b,q['H'],q['F'],q['cl'],e,q.get('yo',0),q.get('joint'),q.get('coin',False),q.get('plain',False),q.get('carts',(-1,1)),q.get('worn',0.),q['sd']+(0 if w else 20),q.get('rolls',()))
        n=np.array(q['put'](0,1,0))-q['put'](0,0,0);cover=lambda u:0. if q.get('plain') else .011*(q['cl'][0]-1e-6<=u<=q['cl'][-2]+1e-6)
        r=[(np.array(q['put'](u,0,0)),n,a,d,cover(u),(0 if not(q.get('joint') and u>q['joint']) else 2) if not(i==2 and not w) else 2) for u,a,d in e];ring.append(r if i<2 else r[::-1])
    # vertical corner roundings, continued over the top as one worn edge
    b.put=lambda u,n,z:(u,n,z);full=[];ft=[]
    for i,(r,(sx,sy)) in enumerate(zip(ring,((1,-1),(1,1),(-1,1),(-1,-1)))):
        full+=r;k=rc[(1,2,3,0)[i]];c=np.array([sx*(W2-k),sy*(L2-k),0]);n0,n1=r[-1][1],ring[(i+1)%4][0][1];a0,a1=r[-1],ring[(i+1)%4][0];K=[]
        for j in range(0,7):
            t=j/6;v=n0*math.cos(t*math.pi/2)+n1*math.sin(t*math.pi/2);h=(1-t)*a0[2]+t*a1[2];h=min(h*(1+.35*math.sin(t*math.pi)),k*.95) if k>.02 else h;K.append((c+k*v,v,h,h,0.,a1[5] if t>.5 else a0[5]))
        full+=K[1:-1];g=max(a0[5],a1[5]);b.sweep([[p+[0,0,ZB] for p,*_ in K],[p+[0,0,.5-h] for p,_,_,h,*_ in K]],[[v for _,v,*_ in K]]*2,g)
        ft+=[(p*[1,1,0],v) for p,v,*_ in K]
    R=[];N=[]
    for th in np.linspace(0,math.pi/2,6):
        s_,c_=math.sin(th),math.cos(th);R.append([p+v*(cv*c_-a*(1-c_))+[0,0,.5-d*(1-s_)] for p,v,a,d,cv,_ in full]);N.append([v*c_*d+np.array([0,0,s_*a]) for p,v,a,d,cv,_ in full])
    b.sweep(R,N,0,True);from mathutils.geometry import tessellate_polygon
    gx,gy=np.linspace(-.40,.40,10),np.linspace(-.83,.83,21);box=[(x,gy[0]) for x in gx]+[(gx[-1],y) for y in gy[1:]]+[(x,gy[-1]) for x in gx[::-1][1:]]+[(gx[0],y) for y in gy[::-1][1:-1]];X=[(p[0],p[1]) for p in R[-1]]+box
    for t in tessellate_polygon([[V((p[0],p[1],0)) for p in R[-1]],[V((*p,0)) for p in box]]):b.tri([(*X[i],.50) for i in t],(0,0,1))
    for x,x2 in zip(gx,gx[1:]):
        for y,y2 in zip(gy,gy[1:]):b.poly(((x,y,.5),(x2,y,.5),(x2,y2,.5),(x,y2,.5)),(0,0,1))
    if not w:b.poly(((-W2+.01,.710,.5004),(W2-.01,.710,.5004),(W2-.01,.718,.5004),(-W2+.01,.718,.5004)),(0,0,1),3)
    # foot: ledge and a band of rolled clouds, its lower edge in lobes over a sunk ground; carried round the worn corners
    st=[];wl=np.random.default_rng(61 if w else 62).uniform(.25,1.05,(4,40));lobe=lambda i,u,per:.022-.0145*wl[i,int(round(u/per))+20]*abs(math.cos(math.pi*(u+.010*math.sin(u*9+i))/per))**.55
    for i,q in enumerate(S_):
        l,h=-(q['H']-q['c'][0]),q['H']-q['c'][1];U=np.linspace(l,h,int((h-l)/.021));per=2*q['H']/round(2*q['H']/.170);r=[(np.array(q['put'](u,0,0)),ring[i][0][1],lobe(i,u,per)) for u in U];st+=r if i<2 else r[::-1]
        sx,sy=((1,-1),(1,1),(-1,1),(-1,-1))[i];k=rc[(1,2,3,0)[i]];c=np.array([sx*(W2-k),sy*(L2-k),0]);n0,n1=ring[i][-1][1],ring[(i+1)%4][0][1];z0=st[-1][2]
        for j in range(1,6):t=j/6;v=n0*math.cos(t*math.pi/2)+n1*math.sin(t*math.pi/2);st.append((c+k*v,v,.007))
    prof=[(0,ZB,0,1),(.016,ZB-.002,.3,1),(.024,.116,1,.15),(.024,('z',.028),1,0),(.0195,('z',.0235),1,0),(.024,('z',.019),1,0),(.023,('z',.004),1,-.3),(.018,('z',0),.4,-1),(.008,('z',.001),.1,-1)]
    at=lambda n,z,zs:zs+z[1] if isinstance(z,tuple) else z
    b.sweep([[p+v*n+[0,0,at(n,z,zs)] for p,v,zs in st] for n,z,_,_ in prof],[[v*a+np.array([0,0,h]) for p,v,zs in st] for _,_,a,h in prof],0,True);b.sweep([[p+v*.008+[0,0,.045] for p,v,_ in st],[p+v*.008+[0,0,0] for p,v,_ in st]],[[v for _,v,_ in st]]*2,3,True)
    for i,q in enumerate(S_):
        b.put=q['put']
        for c in(0,-(q['H']-.10),q['H']-.10):
            for sd in(-1,1):b.rib(spiral(0,0,(c+sd*.043,.070),.036,1.30,math.pi/2,sd),.0115,.0225,.0265)
    M=b.mesh();P=M.P;base=lin('b6b3a9' if w else 'bbb6aa');M.C=np.tile(base,(len(P),1))*(1+.06*Noise(5,.45)(P)[:,None]);M.tone('a9a69c',.55*(M.g==2));M.tone('3c342b',.85*(M.g==3));M.tone('aaa292',.22*(M.g==1))
    n=np.maximum(np.maximum(np.abs(P[:,0])-W2,np.abs(P[:,1])-L2),-.1);inn=sst(-.006,-.030,n)*sst(.44,.40,P[:,2])*sst(.13,.14,P[:,2]);M.tone('6b5f4e',(.24 if w else .40)*inn)      # dark in the sunk fields
    M.tone('8f8675',.50*sst(-.2,1.6,Noise(6,.30)(P)));M.tone('6a5e4c',.50*np.clip(1-P[:,2]/.11+.25*Noise(9,.12)(P),0,1));M.tone('d0cabb',.35*sst(.2,1.,M.N[:,2])*(P[:,2]>.44)*sst(-.6,.8,Noise(12,.25)(P)));M.share=1.;M._kd=Seq(M.P);print('masonry',len(M.F))
    X=[(lambda P:(P[:,0],-P[:,1]-L2),W2,.310,0.,.18 if w else .55)]+([(lambda P:(P[:,0],P[:,1]-L2),W2,.310,0.,.38)] if w else [])+[(lambda P:(P[:,1],P[:,0]-W2),L2,fl,yo,.06 if w else .72),(lambda P:(P[:,1],-P[:,0]-W2),L2,fl,yo,.42 if w else .60)]
    Q=petals(X);Q.paint('aeaa9f' if w else 'b4aea1',cav=.28 if w else .45,edge=.12,var=.08,dark='43392e',seed=5);print('petals',len(Q.F));return [M,Q]
def plinth_far(o):
    """plain planes for the far level: block, foot, fields and cloths as tinted pieces"""
    b=Soup();yo,fl=(0.,.705) if o=='w' else (-.085,.625)
    S_=[(lambda u,n,z:(u,-(L2+n),z),W2,L2,.315,.30,.245,0.,1),(lambda u,n,z:(u,L2+n,z),W2,L2,.315,.30,.245,0.,o=='w'),(lambda u,n,z:(W2+n,u,z),L2,W2,fl,.50,.215,yo,1),(lambda u,n,z:(-(W2+n),u,z),L2,W2,fl,.50,.215,yo,1)]
    for put,H,_,F,CH,tip,c,orn in S_:
        b.put=put;k=.024;b.flat([(-H,.13),(H,.13),(H,.5),(-H,.5)],0);b.flat([(-H-k,0),(H+k,0),(H+k,.12),(-H-k,.12)],k);b.poly(((-H-k,k,.12),(H+k,k,.12),(H,0,.13),(-H,0,.13)),(0,1,1))
        if orn:b.flat([(c-F,.136),(c+F,.136),(c+F,.408),(c-F,.408)],.002,g=1);b.poly(((c-CH,.010,.5),(c,.010,tip),(c+CH,.010,.5)))
    b.put=lambda u,n,z:(u,n,z);b.poly(((-W2,-L2,.5),(W2,-L2,.5),(W2,L2,.5),(-W2,L2,.5)),(0,0,1));M=b.mesh(9.);M.C=np.tile(lin('aca698' if o=='w' else 'b2ab9b'),(len(M.P),1))*TONE[o][0]*.92;M.tone('6f685c',.7*(M.g==1));M._kd=Seq(M.P);return M
def area(m):return np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum()
TONE=dict(w=(.65,(.965,1.,1.055)),e=(.64,(.985,1.,1.03)));MASKC=dict(w=(-.028,-.665,1.335),e=(-.062,-.660,1.335));BROW=dict(w=(.046,-.760,2.000),e=(-.005,-.715,2.010))
def age(M,o,stone=False):
    """old marble: grey-brown dirt in every hollow and under every edge, worn lighter ridges, cloudy patches of 10-30 cm, faint rain streaks; vertex colour only. Last step on the finished place (z from the ground)"""
    P,N=M.P,M.N;x,y,z=P.T;sd=300 if o=='w' else 340;dk=lin('5c5042');up=N[:,2]
    a,b,c=Noise(sd,.42)(P),Noise(sd+1,.19)(P),Noise(sd+2,.085)(P);g=.62*a+.55*b+.24*c+.20*Noise(sd+3,.040)(P)+.13*Noise(sd+4,.020)(P)                 # clouds
    if stone:k=np.zeros(len(P))
    else:
        h=np.sqrt(np.mean(np.linalg.norm(P[M.E[:4000,0]]-P[M.E[:4000,1]],axis=1)**2));k=np.zeros(len(P));q=P;last=0
        for r,w in((.010,.8),(.026,1.),(.055,.9)):n=max(1,min(130,int((r/h)**2)));q=M.lap(q,max(1,n-last));last=n;k+=w*np.clip(np.einsum('ij,ij->i',q-P,N)/r*3.2,-1,1)
        k=M.lap(k,2)
    dirt=np.clip(.80*sst(.03,.95,k+.08*g),0,.74)
    dirt=np.maximum(dirt,.40*sst(-.25,-.85,up+.12*g))                       # undersides
    if stone:dirt=np.maximum(dirt,.34*sst(.17,.02,z+.03*b)+.0*z)
    wall=sst(.75,.35,np.abs(up));s=.62*Noise(sd+5,(.030,.030,1.1))(P)+.38*Noise(sd+6,(.075,.075,1.6))(P);dirt=dirt+(1-dirt)*.38*sst(.10,1.5,s)*wall*(1-.75*sst(1.55,1.75,z))
    C=M.C*(1+.31*np.clip(g,-1.6,1.5))[:,None]*(1+.24*np.clip(-k,0,1.2))[:,None];C=C*(1-dirt)[:,None]+np.minimum(dk,C*.60)*dirt[:,None]
    w=.5*sst(-.2,1.4,.6*Noise(sd+8,.33)(P)+.5*Noise(sd+9,.12)(P));C=C*(1-w[:,None]*(1-A(1.03,.975,.88)))                                      # some clouds are browner
    f,t=TONE[o]
    if stone:f*=1.62 if o=='w' else 1.08
    else:
        q=P-BROW[o];br=sst(1.25,.75,np.linalg.norm(q/[.27,.30,.24],axis=1));bs=sst(.42,.28,np.abs(x))*sst(-.33,-.45,y)*sst(1.05,1.16,z)*sst(1.56,1.44,z)
        mk=sst(1.25,.85,np.max(np.abs((P-MASKC[o])/[.12,.14,.16]),axis=1));f=f*(1-(.36 if o=='w' else .12)*br*(1+.45*np.clip(g,-1.5,1.5)))*(1-(.24 if o=='w' else .12)*bs)*(1+(.40 if o=='w' else .80)*mk)*(1+.18*sst(.42,.28,np.abs(x))*sst(1.12,1.0,z)*sst(.60,.70,z))*(1+(.24 if o=='w' else .08)*sst(.78,.66,z)*(y<-.25));f=f[:,None]
    M.C=np.clip(C*f*np.array(t),.004,1);return M
def heads():
    """faces, manes, throats and masks come from sc_lion_gz_head.py when it is there"""
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sc_lion_gz_head.py')) and 'nohead' not in ARG:
        import sc_lion_gz_head as H
        if hasattr(H,'install'):H.install(sys.modules[__name__]);print('heads installed')
if __name__=='__main__':
    heads()
    for o in 'we':
        if ('w' in ARG or 'e' in ARG) and o not in ARG:continue      # one at a time: each takes about 50 s
        M,Q=plinth(o);L=Q if 'plinth' in ARG else lion(o);T=[L,M,Q]
        if 'plinth' not in ARG:age(L,o)
        age(M,o,True);age(Q,o)
        if o=='e':T=[flip(m) for m in T];M._kd=Seq(M.P)
        if 'plinth' not in ARG:soft(L)
        # triangles: the masonry keeps every one of its planes, petals 10000, the animal the rest
        N=59500;pt=5000;f=N/(2 if DRAFT else 1);n=[f-len(M.F)-40-pt/(2 if DRAFT else 1),len(M.F)+40,pt/(2 if DRAFT else 1)]
        for m,c in zip(T,n):m.share=c/area(m)
        if o=='w' and 'plinth' not in ARG:c_=np.linalg.norm((L.P-[.30,-.55,ZT+.15])/[.22,.24,.24],axis=1);L.keep=np.maximum(L.keep,.45*np.clip(1.5-c_,0,1))      # the cub's breaks and knobs
        name='mon_lion_gz_'+o+os.environ.get('LGTAG','');save(name,T,N,1400)
        # far level again with a plain plinth: collapsing the loose planes of the masonry would tear them
        B=plinth_far(o)
        if o=='e':flip(B);B._kd=Seq(B.P)
        k=len(B.F)+8;L.share=(1400-k)/area(L);B.share=k/area(B);save(name+'_far',[L,B],3000,1400);x='_draft.npz' if DRAFT else '.npz'
        a,c=dict(np.load(DIR+name+x)),dict(np.load(DIR+name+'_far'+x));a.update({q:c[q] for q in('P0','N0','C0','F0')});np.savez_compressed(DIR+name+x,**a);os.remove(DIR+name+'_far'+x);print('FAR',len(a['F0']),'NEAR',len(a['F1']))
