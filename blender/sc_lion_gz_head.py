"""HEADS of the two stone lions before 工字厅: skull, face, mane, ears, throat, beast mask and bell. Used through   import sc_lion_gz as L,sc_lion_gz_head;sc_lion_gz_head.install(L)
Every number is a landmark triangulated from TWO photos per lion (side + front, cameras CAM solved from a dozen points of each head and the symmetry of the face): research/sc_lion_gz_head.md.
Head frame (metres): origin = middle between the eyeballs, x = the lion's side with the raised paw (|x|: symmetric), y back, z up; only turned about z. Both lions are carved in the frame of the WEST one, L flips the east one at the end.
Test: blender -b -P blender/sc_lion_gz_head.py -- [w|e] [h=6]   carves head and breast only -> mon_lion_gz_wH_draft / _eH_draft"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
from sckit import _normals
O='w';ZT=.50
BEND=dict(w=(-.02,.06),e=(-.05,.125))                 # the bend lion() gives the finished animal (last lines of lion()): undone here so that the face keeps its measured shape
EM=dict(w=(.046,-.815,1.820),e=(-.005,-.770,1.830))   # middle between the eyes in the finished lion (plinth included)
YAW=dict(w=14.1,e=13.3)
# photo cameras (s = side, f = front picture) seen from the head frame, solved from 12 landmarks per head in both pictures: focal length in pixels, position, (right, up, forward); image centre 605.5,454
CAM=dict(ws=(1014.4,[2.1317,-2.311,-0.2001],[[0.7298,0.6833,-0.0222],[-0.0441,0.0795,0.9959],[-0.6822,0.7258,-0.0882]]),
wf=(993.9,[0.5195,-2.8066,-0.2658],[[0.9876,0.15,-0.0455],[0.0435,0.017,0.9989],[-0.1506,0.9885,-0.0103]]),
es=(997.4,[1.8306,-2.1721,-0.283],[[-0.8743,-0.4852,-0.0111],[-0.0726,0.1081,0.9915],[-0.4799,0.8677,-0.1298]]),
ef=(1005.3,[1.4691,-2.4737,-0.2098],[[-0.9609,-0.2701,0.0611],[0.0445,0.0673,0.9967],[-0.2733,0.9605,-0.0526]]),)
def ray(o,x,y,v='s'):
    f,c,R=CAM[o+v];r,u,fw=np.array(R);d=fw+r*(x-605.5)/f-u*(y-454)/f;return np.array(c),d/np.linalg.norm(d)
def bent(P):
    """carving frame of L -> finished place"""
    u=sst(.5,1.3,P[:,2]);b=BEND[O];return np.stack([P[:,0]+b[0]*u,P[:,1]+b[1]*u,P[:,2]+ZT],1).astype(np.float32)
def loc(Q):return ((Q-A(*EM[O]))@Rz(YAW[O])).astype(np.float32)
def line2(u,v,pts,w):
    q=spline(pts,16);d=np.full(len(u),9.,np.float32)
    for (a,b),(c,e) in zip(q,q[1:]):x,y=c-a,e-b;t=np.clip(((u-a)*x+(v-b)*y)/(x*x+y*y),0,1);d=np.minimum(d,np.hypot(u-a-t*x,v-b-t*y))
    return d-w
def S(q):return np.stack([np.abs(q[:,0]),q[:,1],q[:,2]],1)
def cut(d,e,k=.008):return smax(d,-e,k)
def ip(x,X,Y):return np.interp(x,X,Y).astype(np.float32)
# ------------------------------------------------------------------ skull dome: almost upright above the brow, then turning over to the crown
DOME=dict(w=dict(a=.234,b=.236,p=2.4,yc=.150,zc=.140,c=.315,pz=2.1),e=dict(a=.216,b=.298,p=2.6,yc=.155,zc=.150,c=.295,pz=2.15))
def dome0(s,o):
    D=DOME[o];x,y,z=np.abs(s[:,0])/D['a'],(s[:,1]-D['yc']),s[:,2]-D['zc'];y=np.where(y<0,-y/D['b'],y/.30);z=np.where(z>0,z/D['c'],-z/.42);p,q=D['p'],D['pz']
    F=((x**p+y**p)**(q/p)+z**q+1e-9)**(1/q);r=ln(s-A(0,D['yc'],D['zc']));return np.where(F>1e-3,r*(1-1/np.maximum(F,1e-3)),-.2).astype(np.float32)*.93
def browz(x,o):return ip(x,[0,.05,.09,.13,.18,.24],[.010,.013,.026,.050,.088,.140]) if o=='w' else ip(x,[0,.03,.06,.107,.15,.20,.24],[.012,.016,.024,.040,.066,.100,.14])
def dome(s,o):
    d=dome0(s,o);x,z=s[:,0],s[:,2];e=(browz(x,o)-z)*.88
    return smax(d,e,.030)
EYE=dict(w=((.104,-.024,-.005),(.049,.050,.042)),e=((.115,-.030,-.005),(.061,.056,.052)))
# ------------------------------------------------------------------ jaws. Below the mouth the head turns back to the line of the body: the lower jaw stands 5.5 / 7 cm beside the plane of the face (seen in both photos of each lion)
LOW=dict(w=(.055,.20),e=(.070,.0))
def low(q,o):
    """head frame -> frame in which jaw, straps and hollows are symmetric"""
    a,b=LOW[o];r=sst(-.10,-.24,q[:,2]).astype(np.float32);x=q[:,0]+a*r;return np.stack([x,q[:,1]+b*x*r,q[:,2]],1).astype(np.float32)
JLOW=dict(w=(.030,.10),e=(.037,.0))
def lowj(q,o):
    """the same for the lower jaw and the walls of the mouth: in the side photos a jaw 7 cm aside and one 13 cm further forward under the lip look alike; the second reads as a muzzle in profile"""
    a,b=JLOW[o];r=sst(-.10,-.24,q[:,2]).astype(np.float32);x=q[:,0]+a*r;return np.stack([x,q[:,1]+b*x*r,q[:,2]],1).astype(np.float32)
def mid(q,o):
    """the rim follows the face on the lip and the jaw behind the corner of the mouth"""
    k=sst(.115,.165,q[:,1])[:,None];return (q*(1-k)+low(q,o)*k).astype(np.float32)
def sup(x,y,a,b,n,yc):
    """distance to an upright superellipse, open to the back"""
    X,Y=np.abs(x)/a,np.abs(np.minimum(y-yc,0))/b;F=(X**n+Y**n+1e-9)**(1/n);r=np.hypot(x,np.minimum(y-yc,0));return (r*(1-1/np.maximum(F,1e-3))).astype(np.float32)
def plan(x,y,o,g=0):return sup(x,y,*((.199,.265,1.85,.130) if o=='w' else (.222,.252,2.65,.130)))-g
def lipz(x,y,o):
    """lower edge of the upper lip: a smile seen from the front, triangulated from both photos"""
    if o=='w':return np.maximum(ip(x,[0,.05,.10,.153,.181,.200],[-.168,-.165,-.153,-.127,-.093,-.073]),ip(y,[-.02,.006,.043,.102,.14],[-.2,-.127,-.093,-.073,-.068]))
    return np.maximum(ip(x,[0,.08,.146,.18,.208,.222],[-.188,-.186,-.180,-.158,-.110,-.085]),ip(y,[-.055,-.005,.05,.09,.12],[-.2,-.115,-.082,-.072,-.070]))
RIM=dict(w=[(0,-.133,-.158),(.055,-.114,-.155),(.105,-.070,-.143),(.150,-.004,-.117),(.180,.046,-.085),(.196,.095,-.063),(.201,.132,-.063),(.192,.165,-.088),(.170,.190,-.130),(.148,.204,-.185),(.128,.200,-.240)],
         e=[(0,-.121,-.182),(.080,-.114,-.180),(.146,-.090,-.175),(.184,-.046,-.150),(.208,.004,-.106),(.217,.050,-.078),(.216,.088,-.068),(.209,.118,-.073),(.194,.138,-.096)])
MOUTH=dict(w=[(-.40,-.236),(-.40,.0),(-.10,.0),(.02,-.066),(.07,-.058),(.115,-.058),(.142,-.075),(.140,-.110),(.110,-.160),(.082,-.205),(.076,-.236)],
           e=[(-.40,-.232),(-.40,.0),(-.10,.0),(.0,-.07),(.05,-.060),(.115,-.060),(.142,-.090),(.122,-.112),(.092,-.142),(.070,-.172),(.050,-.208),(.040,-.232)])
STRAP=dict(w=([(.150,.040,.020),(.172,.115,.008),(.184,.200,-.055),(.172,.232,-.130),(.174,.238,-.205),(.166,.238,-.280),(.192,.262,-.360),(.215,.310,-.44)],[.048,.062,.052,.043,.045,.054,.060,.062]),
           e=([(.150,.040,.015),(.172,.110,.005),(.184,.195,-.055),(.178,.222,-.150),(.160,.236,-.235),(.156,.248,-.330),(.175,.300,-.44)],[.050,.066,.070,.060,.058,.062,.068]))
XIN=dict(w=([-.236,-.20,-.13,-.09,-.06],[.128,.142,.158,.180,.190]),e=([-.236,-.18,-.13,-.09,-.07],[.128,.152,.172,.192,.200]))      # inner side of the straps: the corners of the mouth close to a point
JAW=dict(w=(.118,.215,1.70,.195,-.221,-.312),e=(.122,.160,2.2,.111,-.219,-.322))
WALL=dict(w=([(.188,.162,-.085),(.178,.132,-.150),(.146,.110,-.205),(.120,.128,-.265)],[.030,.030,.028,.028]),e=([(.200,.170,-.085),(.200,.112,-.140),(.192,.098,-.175),(.166,.080,-.212),(.128,.105,-.270)],[.030,.030,.030,.028,.028]))      # flesh from the corner of the mouth down and forward to the jaw: from the side the mouth is a wedge
def cheek(s,o):
    """the closed side of the mouth behind that edge"""
    W=np.array(WALL[o][0])[::-1];x,y,z=s.T;xw=ip(z,W[:,2],W[:,0]);yw=ip(z,W[:,2],W[:,1]);return smax(smax(np.where(x>xw,(x-xw)*.9-.026-.30*np.maximum(y-yw,0),xw-x-.026).astype(np.float32),(yw-.004-y)*.85,.012),smax(y-.30,smax(z+.085,-.30-z,.01),.01),.012)
def face(q,o):
    s0=S(q);s=S(low(q,o));sj=S(lowj(q,o));x,y,z=s.T;w=o=='w';x0,y0=s0[:,0],s0[:,1];zl=lipz(x0,y0,o)
    # skull base and neck core
    d=smin(ell(s,(0,.24,-.05),(.205,.24,.20)),limb(s,(0,.35,-.15),(0,.43,-.46),(.150,.205)),.06);st=s.copy();far_=low(q,o)[:,0]<0;st[:,1]-=.09*sst(-.27,-.40,q[:,2])*far_;st[:,0]+=(.055 if o=='e' else -.012)*sst(-.10,-.22,q[:,2])*far_;d=smin(d,chain(st,*STRAP[o],.05),.045)          # the far strap lies closer to the jaw
    # upper jaw: one high, thick muzzle; its flank recedes upward to the eyes
    g=ip(z,[-.21,-.175,-.14,-.105,-.07,-.035,0,.05],[.003,.0,.002,.010,.020,.034,.052,.080] if w else [.002,.0,.001,.008,.015,.028,.044,.074]);up=plan(x0,y0,o)+g*(ip(y0,[-.02,.10],[1,.25]) if w else ip(y0,[-.06,.04],[1,.12]))
    up=smax(up,z-.055,.04);up=smax(up,(zl-z)*.9,.012);up=smax(up,y-.24,.02);d=smin(d,up,.035)
    d=smin(d,ell(s,(.150,.080,-.030),(.062,.105,.062)),.035);d=smin(d,ell(s,(.166,.086,.026),(.046,.078,.060)),.05)              # cheek and cheekbone
    sf=sj.copy();k_=(sst(-.09,-.20,q[:,2])*(lowj(q,o)[:,0]<0)).astype(np.float32)*(0. if w else 1.);sf[:,0]+=.055*k_;sf[:,1]-=.035*k_;d=smin(d,chain(sf,*WALL[o],.03),.03)
    # mouth: crescent between lip and jaw, its sides running together at the corners
    md=poly2(y,z,MOUTH[o]);d=cut(d,smax(md,(z-zl)-.004,.006),.012);xi=(np.interp(z,*XIN[o])+(.028 if w else .0)*sst(-.10,-.18,z)*(low(q,o)[:,0]<0)).astype(np.float32);X_=x;x=np.where(z<-.10,sj[:,0],x) if not w else x;y=sj[:,1]
    d=cut(d,smax(smax(smax((x-xi)*.85,y-.275,.03),(z-zl)-.002,.01),-.262-z,.02),.014)
    d=smin(d,cheek(sf,o),.030)
    # lower jaw: a band-like lip over a receding chin
    a,b,n,yc,zt,zb=JAW[o];x,y=sj[:,0],sj[:,1];pj=sup(x,y,a,b,n,yc);lo=smax(smax(pj+.35*np.maximum(z-zt+.024,0),z-zt,.030),zt-.032-z,.020);ch=smax(smax(pj+.005+.40*np.maximum(zt-.045-z,0),z-zt+.012,.006),zb+.020*sst(.10,-.05,y-(.07 if w else 0))-z,.036 if w else .040);lo=smax(smin(lo,ch,.016),y-.33,.02);x,y=X_,s[:,1]
    d=smin(d,lo,.026 if w else .030)
    d=smin(d,chain(sj,*(([(.140,.205,-.268),(.104,.145,-.264),(.050,.066,-.258)],[.048,.040,.026]) if w else ([(.150,.150,-.275),(.108,.082,-.270),(.050,-.006,-.262)],[.050,.042,.026])),.03),.035)      # the bone of the jaw runs back into the neck
    if not w:d=smin(d,limb(s,(.215,.285,-.19),(.205,.275,-.36),(.055,.055))+.2*far_,.05)
    d=smin(d,smax(ell(sj,(0,.215 if w else .13,zt+.004),(.085,.125,.020)),-(y-(.05 if w else -.02)),.01),.012)                                         # tongue
    # rim of the lip: rolled and running round the corner into the strap (west), a thin edge (east)
    r=.0145 if w else .0085;c_=spline(np.array(RIM[o]),34);R=np.interp(np.linspace(0,1,34),[0,.55,.8,1],[r,r*1.32,r*1.25,r*.7] if w else [r,r,r*.95,r*.45]);d=smin(d,chain(S(mid(q,o)),c_,R,.01),.007 if w else .012)
    # eye socket, forehead with the row of brow locks
    E_,Er=EYE[o];d=cut(d,ell(s,(E_[0],E_[1]-.030,E_[2]),(Er[0]+.004,.046,Er[2]+.003)),.016)
    d=smin(d,dome(s,o),.007)
    if w:d=smin(d,balls(s,[(.072,-.062,.044),(.100,-.057,.055),(.127,-.045,.070),(.150,-.028,.088),(.168,-.006,.106),(.086,-.066,.076),(.112,-.059,.088),(.137,-.044,.104),(.158,-.022,.124)],[.018,.020,.020,.019,.016,.015,.017,.016,.014],.006),.014)
    else:d=smin(d,balls(s,[(.05+.024*i,-.112+.0021*i*i,.040+.012*i+.004*(i%2)) for i in range(6)],.012,.004),.014)
    # eyes: the ball stands clear of the brow inside a rolled lid
    d=cut(d,ell(s,(E_[0],E_[1]-.022,E_[2]),(Er[0]+.004,.048,Er[2]+.003)),.006)
    d=smin(d,ell(s,(E_[0]-.043,E_[1]-(.022 if w else .030),.014),(.024,.034,.019)),.014)            # the brow runs down into the root of the nose without a hole
    d=np.minimum(d,ell(s,E_,Er));L_=[]
    for k in np.linspace(0,360,25)[:-1]:
        c,t=math.cos(rad(k)),math.sin(rad(k));u=1+.10*abs(c)**3;L_.append((E_[0]+(Er[0]+.008)*c*u,E_[1]-.006+.030*max(c,0)**1.5+.006*max(-c,0),E_[2]+(Er[2]+.008)*t*(1-.12*(t>0)*abs(c))-.012*c*0+.010*c))
    d=smin(d,chain(s,L_+L_[:1],[.0090]*25,.004),.010)
    d=smin(d,chain(s0,[(a-.012*(a>.05),b_+.016,c+.018) for a,b_,c in RIM[o][1:8]],[.016]*7,.01),.02)                              # flesh behind the rim
    # nose
    s=s0
    if w:
        d=smin(d,limb(s,(0,.000,.008),(0,-.072,-.062),(.040,.050)),.035);d=smin(d,ell(s,(0,-.122,-.090),(.041,.040,.038)),.014);d=smin(d,ell(s,(.064,-.104,-.094),(.029,.032,.025)),.012);d=smin(d,ell(s,(.114,-.044,-.096),(.042,.046,.036)),.05);d=smin(d,ell(s,(.048,-.072,-.052),(.032,.032,.026)),.03)
    else:
        d=smin(d,limb(s,(0,-.045,.004),(0,-.080,-.058),(.044,.054)),.04);d=smin(d,smax(ell(s,(0,-.036,-.128),(.180,.088,.058)),(zl-z)*.9+.004,.010),.025)      # bridge; thick flesh of the upper lip
        d=smin(d,ell(s,(0,-.110,-.080),(.060,.049,.047)),.012);d=smin(d,ell(s,(.082,-.092,-.087),(.049,.045,.037),Ry(12)),.012);d=smin(d,ell(s,(.044,-.064,-.038),(.052,.040,.034)),.03)
        d=smin(d,ell(s,(.146,-.066,-.128),(.034,.032,.033)),.026);d=cut(d,limb(s,(.034,-.146,-.094),(.052,-.138,-.099),(.010,.008)),.010);d=cut(d,chain(s,[(0,-.150,-.114),(.05,-.144,-.113),(.100,-.120,-.108)],[.008,.008,.006],.004),.012)
        d=smin(d,chain(s,[(.222,.135,-.040),(.212,.080,-.045),(.190,.028,-.062)],[.024,.026,.022],.02),.025)
    return d
EN,ET_,EU=A(.4048,-.8675,.2892),A(.1399,.3715,.9178),A(.9036,.3311,-.2717);E0=A(.246,0,.070)       # ear: its broad face looks forward; outline (outwards, upwards) taken from the side photos
EAR=dict(w=[(-.004,.240),(.022,.165),(.045,.082),(.040,.021),(.003,-.009),(-.047,.013),(-.073,.067),(-.062,.142),(-.030,.206)],
         e=[(.046,.208),(.060,.176),(.058,.125),(.047,.055),(.028,.008),(.002,-.012),(-.034,.002),(-.052,.050),(-.040,.126),(.005,.200)])
def ear(s,o):
    """leaf: crisp outline, raised rim along the outer edge, hollowed inside"""
    q=s-E0;a,b,h=q@EU,q@ET_,q@EN+(.012 if o=='w' else .022)*sst(.02,-.05,q@EU)+(.010 if o=='w' else .008+.010*sst(.13,.0,q@ET_))*1.+(-.013 if o=='w' else .000);e=poly2(a,b,[tuple(p) for p in spline(EAR[o],40,True)[:-1]])
    hf=.022-.10*np.maximum(b-.17,0);d=smax(smax(e,h-hf,.022),-.060-h,.02)
    if o=='w':c,w,k=(.012,.125),(.026,.080),.010       # west: worn, only a shallow dish below the tip
    else:c,w,k=(.040,.130),(.020,.070),.015
    r=np.hypot((a-c[0]-.10*(b-c[1]))/w[0],(b-c[1])/w[1]);return smax(d,h-hf+k*sst(1.05,.35,r),.005)
# ------------------------------------------------------------------ mane
LOFT=dict(w=((-.40,-.30,-.12,.01,.14,.26,.38,.47,.52),(.41,.41,.397,.382,.360,.334,.282,.200,.125),(.52,.52,.52,.49,.45,.41,.34,.25,.16),(.46,.46,.45,.43,.41,.39,.36,.31,.29)),
          e=((-.40,-.30,-.15,-.04,.08,.20,.30,.38,.45,.51),(.365,.360,.350,.340,.336,.330,.314,.277,.220,.135),(.44,.44,.44,.43,.40,.38,.352,.31,.24,.16),(.44,.44,.42,.40,.38,.36,.35,.33,.29,.27)))      # half width, half depth and centre of the mane at heights z, from its outline in both photos
def midx(z):return ip(z,[-.35,-.15,0,.10,.20,.35],[.085,.080,.060,.040,.022,.010])      # the neck stands on the body, which the head has turned away from
def mane0(s,P,o):
    """base of the mane without the curls (P: carving frame, for the way down into the back)"""
    T=LOFT[o];rx,ry,yc=(ip(s[:,2],T[0],T[k]) for k in(1,2,3));xc=midx(s[:,2]);X=s[:,0]-xc;rx=rx-xc;Y=s[:,1]-yc;r=np.hypot(X,Y);F=np.hypot(X/rx,Y/ry);d=(r*(1-1/np.maximum(F,1e-3)))*.86;d=smax(d.astype(np.float32),s[:,2]-.462,.06)
    x,y,z=s[:,0],s[:,1],s[:,2];fr=ip(z,[-.40,-.25,-.10,0,.10,.16,.24,.32,.42,.50],[.42,.39,.345,.290,.185,.095,.080,.080,.07,.09] if o=='w' else [.38,.35,.30,.24,.16,.095,.085,.085,.08,.10])
    d=smax(d,(fr-y)*.8,.030);return smin(d,limb(P,(-.02,-.36,1.20),(0,-.20,1.05),(.29,.31)),.10)
# curls seen in the side photo: x, y, radius in pixels of the crop used for marking (w: 530+.375x, 130+.375y; e: 560+.4x, 45+.4y)
CW=[(478,305,40),(550,315,40),(607,380,36),(500,232,46),(585,250,52),(655,240,42),(705,350,40),(650,372,46),(735,440,42),(682,458,48),(622,458,40),(590,160,48),(520,110,44),(655,180,34),(640,555,48),(712,560,44),(765,560,36),(445,85,40),(700,290,34)]
CE=[(275,250,40),(315,318,40),(253,335,36),(210,275,46),(392,175,48),(312,142,46),(245,195,42),(172,302,38),(162,355,38),(205,405,46),(138,428,50),(200,503,45),(108,512,44),(100,590,40),(165,590,46),(62,600,32),(355,100,44),(425,95,42),(215,215,34),(480,75,40)]
def curls(o):
    C=[];f0=lambda q:mane0(q.astype(np.float32),lionframe(q),o)
    for X,Y,r in(CW if o=='w' else CE):
        x,y=(530+.375*X,130+.375*Y) if o=='w' else (560+.4*X,45+.4*Y);c,d=ray(o,x,y);t=np.linspace(2.4,4.4,1400);q=c+t[:,None]*d;f=f0(q);i=np.argmax(f<0)
        if f[i]>=0:i=np.argmin(f)
        R=r*(.375 if o=='w' else .4)*t[i]/CAM[o+'s'][0];p=q[i]+d*R*.25;low=max(sst(.26,.40,p[2]),sst(.34,.26,p[1])*sst(.17,.24,p[2]));C.append((*(p-d*R*.22),R*1.12,low))
    # the rest of the mane (back, far side): staggered rows of the same size on the free places
    C+=[(2*float(midx(c[2]))-c[0],*c[1:]) for c in C if c[0]>.07];K=[c[:4] for c in C];c0=np.array([.05,.36,.06]);out=[]
    G=[]
    for j in range(40):                                               # candidates row by row from the crown down
        el=88-4.6*j;n=max(1,round(2*math.pi*math.cos(rad(el))/.075))
        for i in range(n):
            a=2*math.pi*(i+.5*(j%2))/n;G.append((math.sin(a)*math.cos(rad(el)),math.cos(a)*math.cos(rad(el)),math.sin(rad(el))))
    G=np.array(G);t=np.linspace(.12,1.05,460);q=c0+t[None,:,None]*G[:,None];f=f0(q.reshape(-1,3)).reshape(len(G),-1);k=np.argmax(f>0,1);pts=q[np.arange(len(G)),k];ok=(f.max(1)>0)&(pts[:,2]>(-.26 if o=='w' else -.20))&(pts[:,1]>np.interp(pts[:,2],[-.3,-.1,0,.1,.16,.3,.5],[.46,.40,.36,.27,.14,.12,.17]))
    for r0,m in((.053,.80),(.040,.80)):                               # full curls first, then smaller ones in the gaps
        for p in pts[ok]:
            r=r0*(1-.20*sst(-.02,-.26,p[2]))
            if min((math.dist(p,k_[:3])/(k_[3]+r) for k_ in K),default=9)<m:continue
            K.append((*p,r));out.append((*p,r,sst(.26,.40,p[2])))
    return np.array(C+out)
def lionframe(q):
    """head frame -> carving frame of L"""
    W=np.asarray(q)@np.asarray(Rz(YAW[O]),float).T+EM[O];u=sst(.5,1.3,W[:,2]-ZT);b=BEND[O];return np.stack([W[:,0]-b[0]*u,W[:,1]-b[1]*u,W[:,2]-ZT],1).astype(np.float32)
CC={}
def mane(s,P,o):
    """one carved mass: every knob is a cushion on the base surface that sunk to about two thirds and cut off where it meets its neighbour, so they are flattened where they touch and the grooves stay 2-3 cm deep"""
    d=mane0(s,P,o);C=CC[o];lo_,hi_=s.min(0)-.17,s.max(0)+.17;m=((C['c']>lo_)&(C['c']<hi_)).all(1)
    if not m.any() or d.min()>.12:return d-.030
    h1=np.full(len(s),.005,np.float32);h2=h1.copy()
    for c,nn,dn,r,el,H in zip(*(C[k][m] for k in('c','n','dn','r','el','H'))):
        w=s-c;k=w@nn;a=w@dn;b=w@np.cross(nn,dn).astype(np.float32);t=((np.abs(a)/(r*el))**2.35+(np.abs(b)/r)**2.35+1e-9)**(2/2.35)+(np.maximum(np.abs(k)/r-1.3,0)*2)**2
        h=H*(1+.16*np.clip(a/(r*el),-1,1))*np.clip(1-t,0,1)**.56;f=h>h1;h2=np.where(f,h1,np.maximum(h2,h));h1=np.where(f,h,h1)
    return d-smax(h1,h2,.006)+.002                      # cushions grow into each other: round tops, a sharp shallow furrow at every contact
def knobs(o):
    """places, directions and sizes of the knobs from the marked ones (curls)"""
    K=curls(o);f0=lambda q:mane0(q.astype(np.float32),lionframe(q),o);c=K[:,:3]
    g=lambda c:np.stack([(f0(c+e)-f0(c-e))/.02 for e in np.eye(3)*.01],1)
    for _ in range(4):n=g(c);n/=np.linalg.norm(n,axis=1)[:,None];c=c-n*f0(c)[:,None]/.88
    n=g(c);n/=np.linalg.norm(n,axis=1)[:,None];v=np.array([0,.45,-1.])-n*(n@np.array([0,.45,-1.]))[:,None];v/=np.linalg.norm(v,axis=1)[:,None];rg=np.random.default_rng(5);lw=sst(.12,-.22,c[:,2]);an=rg.normal(0,.35,len(c))[:,None];v=v*np.cos(an)+np.cross(n,v)*np.sin(an)
    r=K[:,3]*rg.uniform(.80,1.22,len(c));lo=K[:,4];return {k:np.asarray(a,np.float32) for k,a in dict(c=c,n=n,dn=v,r=r*(1.14+.10*lo),el=1.02+(.16 if o=='w' else .26)*lw+.22*sst(-.10,-.30,c[:,2]),H=r*(.90-.42*lo)).items()}
# outlines of the hollow behind the strap (west) and of the narrow drop (east): points triangulated from both photos, seen along n
HOL=dict(w=[(.276,.234,.012),(.236,.256,-.010),(.215,.275,-.083),(.187,.276,-.165),(.168,.262,-.262),(.215,.272,-.225),(.258,.284,-.184),(.290,.298,-.120),(.300,.295,-.070),(.296,.270,-.025)],
         e=[(.150,.252,-.226),(.122,.215,-.262),(.112,.198,-.295),(.122,.192,-.336),(.142,.204,-.330),(.152,.222,-.290),(.160,.245,-.250)])
def hollow(s,o):
    if o not in HC_:
        q=np.array(HOL[o],np.float32);q=low(q,o);n=unit((.52,-.85,.05));t=unit(np.array([0,0,1.])-n*n[2]);u=np.cross(n,t);c=q.mean(0);HC_[o]=(A(*c),A(*n),A(*t),A(*u),[tuple(p) for p in spline(np.stack([(q-c)@u,(q-c)@t],1),30,True)[:-1]])
    c,n,t,u,pl=HC_[o][:5];q=s-c;return poly2(q@u,q@t,pl),q@n,q@u,q@t
HC_={}
def ears(d,s,o,near):
    """leaf with a soft moat 1.5 cm wide between it and the forehead"""
    q=s-E0;a,b,h=q@EU,q@ET_,q@EN;e=poly2(a,b,[tuple(p) for p in spline(EAR[o],40,True)[:-1]]);w=near*(.006 if O=='w' else .005)*sst(.05,.13,b)*sst(.03,-.02,a)
    k=.012+.034*sst(.15,.01,b);k=np.maximum(k,.036*sst(.265,.225,s[:,0])*sst(.12,.0,s[:,2]));k=np.maximum(k,.030*sst(.012,-.03,a)*sst(.20,.10,b));return smin(cut(d,smax(e-w,.016-h,.014)+.03*sst(.003,.0,w),.014),ear(s,o),k.astype(np.float32))
def headall(P,o):
    Q=bent(P)
    c0=np.array(EM[o])+[0,.22,-.02]
    if far(Q,c0,.86):return ln(Q-A(*c0))-.74
    q=loc(Q);s=S(q);sl=S(low(q,o));d=smin(smin(face(q,o),smin(ell(s,(.140,.200,.150),(.130,.130,.160)),ell(sl,(.10,.365,-.10),(.160,.140,.29) if o=='w' else (.190,.150,.27)),.05),.05),mane(q,P,o),.018)
    se=s.copy();se[:,0]+=(.024 if o=='w' else .042)*(q[:,0]<0)          # the ear away from the raised paw sits closer to the skull
    d=ears(d,se,o,(q[:,0]>0).astype(np.float32))
    e,h,a,b=hollow(sl,o)
    if o=='w':
        d=cut(d,smax(e+.10*np.maximum(-h,0),-.075-h,.02),.007)
        d=smin(d,smax(.05*(q[:,0]<0)+un([chain(sl,[tuple(HC_[o][0]+HC_[o][3]*u+HC_[o][2]*v-HC_[o][1]*w) for u,v,w in l],[.012,.017,.012],.01) for l in([(-.030,.065,.066),(.0,.030,.060),(.030,.012,.066)],[(-.030,.015,.066),(.0,-.020,.060),(.032,-.035,.066)],[(-.020,-.045,.066),(.006,-.068,.060),(.024,-.095,.064)])],.01),e+.004,.01),.02)      # carved locks inside
        d=cut(d,limb(sl,(.212,.262,-.215),(.196,.250,-.250),(.013,.007)),.006)                   # small drop at the lower end of the strap
    return d
# ------------------------------------------------------------------ throat, beast mask and bell: one relief lying on the beard strip between the two swellings of the breast (places and sizes from both photos)
BASE=dict(w=((-.029,-.656,1.406),(-.026,-.676,1.247)),e=((-.058,-.648,1.406),(-.066,-.672,1.252)))
HALF=dict(w=(.119,.101),e=(.093,.097));BELL=dict(w=(.071,.062,.062),e=(.064,.060,.064))
STRIP=dict(w=[(1.545,.100),(1.49,.100),(1.44,.138),(1.37,.146),(1.31,.130),(1.24,.095),(1.17,.060)],e=[(1.545,.115),(1.49,.112),(1.40,.112),(1.32,.100),(1.24,.080),(1.17,.055)])        # half width of the beard strip at heights z
MASK={k:list(v) for k,v in BASE.items()}
def seat(o,body):
    """breast as it is carved now (only reported: the places are measured)"""
    for i,k in enumerate(('mask','bell')):
        c=BASE[o][i];t=np.linspace(-1.05,-.10,1200);W=np.stack([np.full(1200,c[0]),t,np.full(1200,c[2])],1);u=sst(.5,1.3,W[:,2]-ZT);b=BEND[o];d=body(np.stack([W[:,0]-b[0]*u,W[:,1]-b[1]*u,W[:,2]-ZT],1).astype(np.float32),o);y=float(t[np.argmax(d<0)]) if (d<0).any() else 9.;print('  seat',o,k,'breast y',round(y,3),'relief y',c[1])
def pocket(P,o):
    """room for the mask: the breast stands back 2 cm round it (the dark frame in the photos)"""
    c,b=MASK[o];Q=bent(P)-A(*c);hx,hz=HALF[o];return smax(rbox(Q,(0,-.10,-.002),(hx+.016,.124,hz+.014),.03),smax(np.abs(Q[:,0])-.3,.3*0+Q[:,1]-.024,.004),.004)
def ornaments(P,o):
    Q=bent(P);c,b=MASK[o]
    if far(Q,(c[0],c[1]+.05,c[2]-.05),.55):return ln(Q-A(c[0],c[1]+.05,c[2]-.05))-.45
    L=[];z=Q[:,2];zs=[1.10,b[2],c[2],1.54];xc=np.interp(z,zs,[b[0],b[0],c[0],c[0]+.0]).astype(np.float32);yf=np.interp(z,[1.10,b[2],b[2]+.04,c[2]-.09,c[2]-.06,c[2]+.06,c[2]+.09,1.51,1.54],[b[1]+.075,b[1]+.030,c[1]+.022,c[1]+.010,c[1]+.020,c[1]+.020,c[1]+.008,c[1]+.010,c[1]+.030]).astype(np.float32)
    # beard: a flat strip from the chin to below the bell, a little hollow, with raised borders
    hw=np.interp(z,*zip(*STRIP[o][::-1])).astype(np.float32);ax=np.abs(Q[:,0]-xc);y0=yf+.10*np.maximum(ax-.05,0)-.010*np.exp(-((ax-hw+.012)/.011)**2);L.append(smax(smax(smax(ax-hw,(y0-Q[:,1])*.92,.012),Q[:,1]-y0-.16,.03),smax(1.150-z,z-1.555,.01),.03))
    L.append(limb(Q,(c[0],c[1]+.185,1.56),(c[0],c[1]+.175,1.30),(.125,.125)))          # throat behind it
    # mask: a square block with a worn beast's face, ring in its mouth
    hx,hz=HALF[o];g=Q-A(*c);k=hx/.10;u=S(g)/k;Z=hz/k;m=smax(rbox(u,(0,.028,0),(.099,.042,Z),.024),-rbox(u,(0,-.0240,0),(.082,.012,Z-.016),.010),.012)          # block with a worn frame
    m=smin(m,ell(u,(0,.034,-.004),(.106,.056,Z+.010)),.016)                                                  # one low swelling: forehead, cheeks
    m=smin(m,ell(u,(0,-.004,-.046),(.072,.021,.034)),.022)                                                                            # blunt muzzle, no open mouth
    m=cut(m,ell(u,(.038,-.039,.006),(.029,.020,.022)),.014);m=smin(m,ell(u,(.038,-.009,.006),(.0195,.0145,.0175)),.004)                    # round eyes in shallow sockets
    m=smin(m,chain(u,[(.0,-.018,.020),(.028,-.021,.033),(.054,-.016,.041),(.080,.000,.034)],[.0110,.0135,.0135,.0110],.010),.012)       # heavy brow drawn down over the nose
    m=smin(m,ell(u,(0,-.022,-.022),(.022,.013,.014)),.012);m=smin(m,ell(u,(.024,-.017,-.026),(.015,.012,.011)),.010);m=smin(m,limb(u,(0,-.018,.016),(0,-.021,-.014),(.010,.012)),.014)      # broad flat nose with wings
    m=smin(m,chain(u,[(.027,-.019,-.058),(.026,-.019,-Z+.020),(.015,-.019,-Z+.010),(0,-.019,-Z+.007)],[.0050,.0065,.0065,.0065],.005),.008)   # ring that holds the bell, low relief
    m=smin(m,balls(u,[(.092,.016,Z-.016),(.096,.020,Z-.052),(.096,.020,Z-.090),(.096,.020,Z-.128),(.050,.014,Z-.004)],[.018,.017,.017,.017,.016],.012),.020);L.append(m*k)       # worn curls along the edge
    r=BELL[o];h=Q-A(*b);B_=ell(h,(0,0,0),(r[0],r[1]*.92,r[2]));B_=smin(B_,ell(h,(0,.002,-.006),(r[0]+.004,r[1]*.92+.003,.012)),.008);B_=smin(B_,rbox(h,(0,.012,r[2]-.006),(.030,.034,.014),.008),.008);L.append(B_)
    return un(L,.006)
# ------------------------------------------------------------------ what follows on the dense mesh
def finish(M,o):
    q=loc(M.P.astype(np.float32));s=S(q);x,y,z=s.T;f=np.linalg.norm((q-[0,.02,-.06])/[.27,.24,.27],axis=1);c,b=MASK[o];M.keep=np.maximum(.85*np.clip(1.5-f,0,1),np.maximum(.95*np.clip(1.6-np.linalg.norm((M.P-[c[0],c[1]+.01,c[2]-.05])/[.12,.12,.16],axis=1),0,1),.35*np.clip(1.6-np.linalg.norm((q-[.03,.33,.10])/[.42,.45,.36],axis=1),0,1)))
    for p,_ in getattr(M,'line',[]):                                   # fine triangles along the collar line
        p=spline(p,90);p=p+sst(.5,1.3,p[:,2]-ZT)[:,None]*A(*BEND[o],0);M.keep=np.maximum(M.keep,.97*sst(.034,.018,np.min([np.linalg.norm(M.P-c_,axis=1) for c_ in p],axis=0)))
    k=np.linalg.norm((M.P-[c[0],c[1]+.02,c[2]])/[HALF[o][0]+.02,.11,HALF[o][1]+.02],axis=1);M.smooth(int(6*(.005/M.h)**2)+1,sst(1.25,.95,k))      # worn
    s_=S(loc(M.P.astype(np.float32)));M.smooth(int(5*(.005/M.h)**2)+1,.8*sst(-.095,-.115,s_[:,2])*sst(.30,.24,s_[:,1])*sst(.27,.24,s_[:,0])*sst(-.36,-.32,s_[:,2]))      # lips and jaw without crumbs
    n=M.N;E_,Er=EYE[o];on=np.clip(1.6-np.abs(ell(s,E_,Er))/.005,0,1);ey=ln((s-A(*E_))/A(*Er))
    v=(s-A(*E_))/A(*Er)/np.maximum(ey,1e-6)[:,None];g=unit((-.02,-.97,-.12) if o=='w' else (.14,-.97,-.06));an=np.degrees(np.arccos(np.clip(v@g,-1,1)))          # iris ring and pupil
    ring=np.exp(-((an-25)/5)**2)*on;dot=sst(12,6,an)*on;M.disp(-.0036*ring-.0055*dot)
    x,y,z=S(loc(M.P.astype(np.float32))).T;zl=lipz(x,y,o)
    if o=='e':                                                       # narrow drop behind the strap: deep along the strap, running out toward the neck
        q0=loc(M.P.astype(np.float32));e,h,a,b=hollow(S(low(loc(M.P.astype(np.float32)),o)).astype(np.float32),o);M.disp(M.lap(-.050*sst(.004,-.014,e)*sst(-.030,.012,a)*(q0[:,0]>0),9))
    if o=='e':                                                       # thin edge with a line above it, whisker grooves up to the nose
        up=sst(.032,.016,plan(x,y,o))*sst(.10,.05,y);M.disp(-.0030*np.exp(-((z-zl-.021)/.0045)**2)*up)
        gx=sum(np.exp(-((x-a)/.0036)**2) for a in(.012,.031,.050,.069,.088,.107));M.disp(-.0022*gx*sst(-.112,-.122,z)*sst(-.166,-.156,z)*(y<.02))
    else:
        up=sst(.034,.016,plan(x,y,o))*sst(.09,.03,y);M.disp(M.lap(-.0055*np.exp(-((z-zl-.036)/.008)**2)*up*sst(.17,.13,x),8))
        M.disp(-.0045*sum(np.exp(-((x-a)/.017)**2) for a in(.040,.115))*sst(.06,.10,z)*sst(.26,.14,z)*(y<.05))
    M.tone('bab4a8' if o=='w' else 'bfb7a7',.34*np.clip(1.5-f,0,1)*sst(.0,.35,M.N[:,2]+.45))                 # the washed face is evener than the body
    # colour: dirt where the water does not reach
    s=S(low(loc(M.P.astype(np.float32)),o));sj=S(lowj(loc(M.P.astype(np.float32)),o));x,y,z=sj.T;md=poly2(y,z,MOUTH[o]);zl=lipz(*S(loc(M.P.astype(np.float32))).T[:2],o);zt=JAW[o][4];xi=np.interp(z,*XIN[o]);ins=np.maximum(sst(.006,-.012,md),sst(.0,-.02,x-xi)*(y<.33)*(y>.0))*sst(zt-.004,zt+.012,z)*sst(-.004,-.020,z-zl)*(x<.21);M.tone('1f1814',.96*ins)
    M.tone('6e6151' if o=='w' else 'a39684',.55*sst(.006,-.02,sup(x,y,*JAW[o][:4])-.006)*sst(zt+.012,zt,z)*sst(JAW[o][5]-.02,JAW[o][5]+.02,z)*(y<.2));e,h,_a,_=hollow(s,o);M.tone('453a31',(.66*sst(.0,-.018,e)*sst(-.010,-.045,h)*(h>-.12) if o=='w' else .55*sst(.008,-.010,e)*sst(-.02,.012,_a)*(h<.20)*(h>-.05)));M.tone('4a4036',.55*np.clip(ring*.5+dot,0,1))
    bz=browz(x,o)-z;M.tone('4a4036',.35*sst(-.004,.006,bz)*sst(.040,.012,bz)*(y<.05)*(x<.18)*(n[:,2]<.3))
    c,b=MASK[o];nz=.12*Noise(4,.09)(M.P);k=np.max(np.abs((M.P-[c[0],c[1]+.01,c[2]])/[HALF[o][0]+.03,.10,HALF[o][1]+.03]),axis=1);M.tone('a29b8d' if o=='w' else 'b5a68f',(.40 if o=='w' else .45)*sst(1.12,.90,k+nz));k=np.linalg.norm((M.P-[b[0],b[1],b[2]-.01])/[.10,.10,.09],axis=1);M.tone('9a9487' if o=='w' else 'ab9d88',.40*sst(1.15,.80,k+nz))
    cv=np.einsum('ij,ij->i',M.lap(M.P,14)-M.P,M.N);M.tone('4a3f34',.20*sst(.0004,.0030,cv)*sst(1.15,.95,np.max(np.abs((M.P-[c[0],c[1]+.01,c[2]])/[HALF[o][0]+.01,.10,HALF[o][1]+.01]),axis=1)))      # hollows of the worn face
    X=np.abs(M.P[:,0]-c[0]);hw=np.interp(M.P[:,2],*zip(*STRIP[o][::-1]));st=sst(.015,-.01,X-hw)*(M.P[:,1]<-.42)*sst(1.12,1.18,M.P[:,2])*sst(1.545,1.51,M.P[:,2]);M.tone('756a5b',.28*st*np.clip(.8+4*nz,0,1.3));M.tone('4a3f34',.35*np.exp(-((X-hw)/.008)**2)*(st>0)*(M.P[:,2]<1.5))
    M.C=np.clip(M.C,.004,1);return M
def install(L):
    old=L.lion
    def setup(o):
        global O;O=o;CC[o]=knobs(o);L.O=o;L.R_=Rz(YAW[o]);L.HC=(60.,0.,L.MC[2]);L.CC_=[]                   # the old face is painted by lion() round HC: sent out of the way
    def maskpos(o):
        seat(o,L.body);c,b=MASK[o];L.MK[o]=tuple((p[0]-BEND[o][0]*.8,p[1]-BEND[o][1]*.8,p[2]-ZT) for p in(c,b))
    def lion(o):return finish(old(o),o)
    L.setup=setup;L.maskpos=maskpos;L.headall=headall;L.ornaments=ornaments;L.pocket=pocket;L.lion=lion
if __name__=='__main__':
    import sc_lion_gz as L
    install(L);a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];h=float(next((k[2:] for k in a if k[:2]=='h='),6))/1000;sc0=L.sculpt
    if 'full' not in a:L.sculpt=lambda f,lo,hi,_:sc0(f,(-.56,-1.02,ZT+.60),(.56,.30,ZT+1.92),h)
    for o in 'we':
        if o not in a:continue
        M=L.lion(o);full='full' in a                      # full: whole animal at the triangle budget it has in the finished asset
        if o=='e':L.flip(M)
        save(f'mon_lion_gz_{o}H_draft',[M],35000 if full else 56000,1000)
