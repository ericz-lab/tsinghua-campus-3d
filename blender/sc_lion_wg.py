"""The two stone lions of the west gate, plinths included (research/sc_lion_wg.md).   blender -b -P blender/sc_lion_wg.py -- n|s [draft] [head]
north lion: own left (inner) paw on a cub, head turned to its left; south lion: the mirror image, own right paw raised (what lies under it is hidden on every photo: a ball by custom).
Built in the frame of the north lion (x = own left, y = back, z from the top of the plinth), mirrored for the south one. The curls, the flame hair and the drawing of the cloth are own strips with split normals: crisp chisel lines for few triangles.
Face, hair and ornament are placed through the cameras solved for the photos (CS south head, CN north left): px(...) casts a photo pixel onto the stone.   head = only head and neck, for quick rounds; SC_DIR = other output folder"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit
ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];WHO='s' if 's' in ARG else 'n';NORTH=WHO=='n';HEAD='head' in ARG;BASE='a8a192';DARK='453f36'
if os.environ.get('SC_DIR'):sckit.DIR=os.environ['SC_DIR']+'/'
PH=1.18;PW=.62;PL=.95                                             # plinth: height, half width, half length
CS=((-0.9795,-2.1845,1.8876),(43.572,15.157,2.210),475.3,(335.5,223.5),670.);CN=((2.6519,1.2706,1.5207),(-123.12,8.27,-.42),819.2,(540,360.5),0)      # camera, yaw pitch roll, focal length in pixels, centre, mirror
# ------------------------------------------------------------------ strips
class Strips:
    def __init__(s):s.P=[];s.C=[];s.N=[];s.F=[];s.n=0
    def add(s,P,F,c,N=None):
        P=np.asarray(P,float);F=np.asarray(F,int);N=_nrm(P,F) if N is None else N;s.P.append(P);s.F.append(F+s.n);s.C.append(np.broadcast_to(c,(len(P),3)) if np.ndim(c)<2 else c);s.N.append(N);s.n+=len(P)
    def rows(s,R,c,out):
        """R: list of polylines (m,3) in order; a crisp edge along every polyline. c one colour (3,) per polyline; out: a direction (m,3) that looks out of the stone"""
        for i in range(len(R)-1):
            a,b=R[i],R[i+1];m=len(a);P=np.concatenate([a,b]);F=[]
            for k in range(m-1):F+=[(k,k+1,m+k+1),(k,m+k+1,m+k)]
            F=np.array(F);g=_nrm(P,F)
            if np.einsum('ij,ij->i',g,np.concatenate([out,out])).sum()<0:F=F[:,::-1];g=-g
            s.add(P,F,np.concatenate([np.tile(c[i],(m,1)),np.tile(c[i+1],(m,1))]),g)
def _nrm(P,F):return sckit._normals(P,F)
ST=Strips();LB=lin(BASE);LD=lin(DARK);RI=LB*1.10;VA=LB*.42+LD*.15
def frame(n):
    n=unit(n);a=unit(np.cross((0,0,1.),n)) if abs(n[2])<.95 else A(1,0,0);return a,np.cross(n,a),n
def curl(c,n,R,H,turns=2.6,d=1,ph=0.,dep=.008,seg=12,sink=.035,sq=1.):
    """snail curl: cone of radius R and height H at c looking along n, one spiral ridge of so many turns (fewer steps toward the middle)"""
    a,b,n=frame(n);T=turns*2*math.pi;th=[0.]
    while th[-1]<T-.2:th.append(th[-1]+2*math.pi/(seg-(seg-5.5)*(th[-1]/T)**1.3))
    th[-1]=T;th=np.array(th);m=len(th);c=np.asarray(c,float)
    def pt(r,t,lift):
        r=np.clip(r,0,R);z=H*np.clip(1-(r/R)**1.75,0,1)+lift;t=d*t+ph;return c+np.outer(r*np.cos(t),a)*sq+np.outer(r*np.sin(t),b)+np.outer(z,n)
    p=R/(turns+.35);rv=R-p*th/(2*math.pi);dome=lambda r,t:unit3(np.outer(np.clip(r/R,0,1)*np.cos(d*t+ph),a)+np.outer(np.clip(r/R,0,1)*np.sin(d*t+ph),b)+n*.8)
    V0=pt(rv,th,0*th-.3*dep);R1=pt(rv-.5*p,th,0*th+dep*.7);V1=pt(rv-p,th,0*th-.3*dep)-np.outer(.12*p*np.cos(d*th+ph),a)*sq-np.outer(.12*p*np.sin(d*th+ph),b)-n*.0022;k=int(np.searchsorted(th,2*math.pi))+1
    for X,Y,cx,cy,rx,ry in((V0,R1,LB*.60+LD*.10,RI,rv,rv-.5*p),(R1,V1,RI,LB*.80,rv-.5*p,rv-p)):
        i0=len(ST.N);ST.rows([X,Y],[cx,cy],np.tile(n,(m,1)));ST.N[i0]=unit3(ST.N[i0]*1.0+np.concatenate([dome(rx,th),dome(ry,th)]))
    e=th[:k];w=d*e+ph;rim=lambda q,z:c+np.outer(R*q*np.cos(w),a)*sq+np.outer(R*q*np.sin(w),b)+n*z;o_=np.outer(np.cos(w),a)+np.outer(np.sin(w),b)+n*.3
    ST.rows([rim(.95,-sink),rim(1.02,-.002),V0[:k]],[VA,LB*.85,LB],o_)
def unit3(v):return v/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None]
def sheet(M,pts,w,lift=.02,nl=4,dep=.008,n=18,edge=.012,ends=(0,0)):
    """hair / flame band on the surface: centre line pts, half width w (list along it), nl ridges side by side"""
    c=spline(np.asarray(pts,float),n);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];w=np.interp(np.linspace(0,1,n),np.linspace(0,1,np.size(w)),np.atleast_1d(w));hits=[M.tree().find_nearest(V(p)) for p in c];q=np.array([tuple(h[0]) for h in hits]);N=np.array([tuple(h[1]) for h in hits])
    N=np.array([unit(N[max(0,i-2):i+3].sum(0)) for i in range(n)]);s=np.cross(N,t);s/=np.linalg.norm(s,axis=1)[:,None];R=[];C=[];K=2*nl
    tp=np.interp(np.linspace(0,1,n),[0,.15,.85,1],[ends[0],1,1,ends[1]])
    for j in range(-1,K+2):
        u=np.clip(j/K*2-1,-1,1);p=q+s*(u*w)[:,None];p=np.array([tuple(M.tree().find_nearest(V(x))[0]) for x in p])
        if j in(-1,K+1):R.append(p-N*edge+s*(np.sign(u)*.004));C.append(VA);continue
        z=lift*(1-.55*u*u)*tp+(dep if j%2 else -dep*.3)*tp;R.append(p+N*z[:,None]);C.append(RI if j%2 else VA)
    ST.rows(R,C,N)
def line(P,N,w,c,lift=.0055):
    """thin dark line on a surface (points with normals)"""
    P=np.asarray(P,float);N=np.broadcast_to(np.asarray(N,float),P.shape);t=np.gradient(P,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];s=np.cross(N,t)*w/2;ST.rows([P-s+N*lift,P+s+N*lift],[c,c],N)
def groove(M,pts,w=.013,depth=.75,dk=1.,n=None,lift=.0020):
    """chisel line on the light mesh: two narrow strips whose normals lean like the sides of a V"""
    p=np.asarray(pts,float)
    if len(p)<2:return
    l=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();c=spline(p,n or max(3,min(28,int(l/.011))));h=[M.tree().find_nearest(V(q)) for q in c];q=np.array([tuple(x[0]) for x in h]);N=np.array([tuple(x[1]) for x in h]);N=np.array([unit(N[max(0,i-1):i+2].sum(0)) for i in range(len(N))])
    t=np.gradient(q,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];s=np.cross(N,t);s/=np.linalg.norm(s,axis=1)[:,None];tp=np.interp(np.linspace(0,1,len(q)),[0,.12,.85,1],[.4,1,1,.3])[:,None];m=len(q)
    for e in(-1,1):
        P=np.concatenate([q+N*lift,q+s*e*w/2*tp+N*lift]);F=[]
        for k in range(m-1):F+=[(k,k+1,m+k+1),(k,m+k+1,m+k)]
        F=np.array(F);F=F if np.einsum('ij,ij->i',_nrm(P,F),np.concatenate([N,N])).sum()>0 else F[:,::-1];n_=N-s*e*depth;n_/=np.linalg.norm(n_,axis=1)[:,None];ST.add(P,F,np.concatenate([np.tile(VA*dk+LB*(1-dk),(m,1)),np.tile(LB*.95,(m,1))]),np.concatenate([n_,n_]))
def chisel(M,pts,w=.008,lean=.55,dk=.45,n=None,lift=.0022,taper=(.35,.3)):
    """soft scratch on the painted dense mesh: like groove, but its outer edges take colour and normal of the stone, so no outline shows"""
    p=np.asarray(pts,float)
    if len(p)<2:return
    l=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();c=spline(p,n or max(4,min(26,int(l/.010))));h=[M.tree().find_nearest(V(x)) for x in c];q=np.array([tuple(x[0]) for x in h]);N=np.array([tuple(x[1]) for x in h]);N=np.array([unit(N[max(0,i-1):i+2].sum(0)) for i in range(len(N))])
    k=M.kd3();C=np.array([M.C[k.find(V(x))[1]] for x in q]);t=np.gradient(q,axis=0);t=unit3(t);s=unit3(np.cross(N,t));tp=np.interp(np.linspace(0,1,len(q)),[0,.2,.8,1],[taper[0],1,1,taper[1]])[:,None];m=len(q)
    for e in(-1,1):
        P=np.concatenate([q+N*lift*.8,q+s*e*w/2*tp+N*lift*.8]);F=[]
        for j in range(m-1):F+=[(j,j+1,m+j+1),(j,m+j+1,m+j)]
        F=np.array(F);F=F if np.einsum('ij,ij->i',_nrm(P,F),np.concatenate([N,N])).sum()>0 else F[:,::-1];ST.add(P,F,np.concatenate([C*(1-dk*tp),C]),np.concatenate([unit3(N-s*e*lean),N]))
# ------------------------------------------------------------------ the lion
YAW=13;HC=A(.075,-.36,1.275);HR=Rz(YAW)                            # head turned to its own left
def toL(P):
    q=(P-HC)@HR;return np.stack([q[:,0],-q[:,1],q[:,2]],1)         # a own left, f forward, z up
def toW(p):
    p=np.atleast_2d(np.asarray(p,float));return np.stack([p[:,0],-p[:,1],p[:,2]],1)@HR.T.astype(float)+HC
def leg4(P,a,b,ra,rb,k=5.,sg=0):
    """four-sided limb with rounded edges; ra,rb half sizes (x,y)"""
    a,b=A(*a),A(*b);t=(P[:,2]-a[2])/(b[2]-a[2]);u=np.clip(t,0,1);c=a+u[:,None]*(b-a);r=A(*ra)+u[:,None]*(A(*rb)-A(*ra));q=np.abs(P[:,:2]-c[:,:2])/r;m=r.mean(1);d=((q**k).sum(1)**(1/k)-1)*m;
    if sg:e=(-(P[:,0]-c[:,0])*sg*.80-(P[:,1]-c[:,1])*.60)-(r[:,0]*.80+r[:,1]*.60)*.60;d=smax(d,e,.004);e=((P[:,0]-c[:,0])*sg*.86-(P[:,1]-c[:,1])*.50)-(r[:,0]*.86+r[:,1]*.50)*.73;d=smax(d,e,.004)
    return np.maximum(d,np.maximum(-t,t-1)*abs(b[2]-a[2]))
def paw(P,x,y,z,w=.145,l=.17,h=.15):
    """front paw: heel at (x,y), sole at z; four toes to the front, each a high knuckle, a second lower one and a blunt claw, deep clefts between them (lionwg_n_left)"""
    d=ell(P,(x,y+.01,z+h*.52),(w*.96,l*.95,h*.66));T=None
    for o,f_ in((-1.5,-.030),(-.5,.022),(.5,.022),(1.5,-.030)):
        tx=x+o*w*.50;t=ell(P,(tx,y-l*.50-f_,z+h*.80),(w*.275,.062,h*.40));t=smin(t,ell(P,(tx,y-l*.62-f_-.050,z+h*.40),(w*.285,.056,h*.42)),.010);t=smin(t,ell(P,(tx,y-l*.62-f_-.098,z+h*.20),(w*.150,.034,h*.21)),.004);T=t if T is None else np.minimum(T,t)
    return smax(smin(d,T,.014),z-P[:,2],.006)
SOLE=.190 if NORTH else .235
_IP={}
def ip(x,X,Y):
    """smooth curve through a table"""
    k=(tuple(X),tuple(Y))
    if k not in _IP:g=np.linspace(X[0],X[-1],160);c=np.interp(g,X,Y);h=max(2,int(160*min(np.diff(X))/(X[-1]-X[0])*.9))|1;w=np.hanning(h+2)[1:-1];_IP[k]=(g,np.convolve(np.pad(c,h//2,'reflect',reflect_type='odd'),w/w.sum(),'valid'))
    return np.interp(x,*_IP[k]).astype(np.float32)
def se(Q,c,r,p):
    q=np.abs(Q-A(*c))/A(*r);return ((q**p).sum(1)**(1/p)-1)*min(r)
BP=(.234,.294,3.0)                                                                  # brow outline: half width, depth
PHI=lambda s,f:np.degrees(np.arctan2(s,f-.10))                                     # angle round the face, 0 = nose, 90 = temple
def plan(s,f,A_,B_,p=2.6):
    """distance from the plan outline of brow or muzzle: a blunt arc, half width A_, B_ deep, round the axis f=.10"""
    g=np.maximum(f-.10,0);r=np.maximum(np.hypot(s,g),1e-5);return r*(1-1/np.maximum(((s/A_)**p+(g/B_)**p)**(1/p),1e-3))*.92
lipp=lambda h:ip(h,[0,10,14,18,24,32,37,42,54,70,86],[-.162,-.162,-.160,-.153,-.149,-.149,-.161,-.144,-.117,-.084,-.080])        # lower edge of the upper lip along the angle
def lipz(s,f):return lipp(PHI(s,f))
EB=lambda s:.037+.012*sst(.11,.02,s)-.004*sst(.17,.235,s)                                                  # lower edge of the brow
ROW=lambda h:ip(h,[0,13,25,36,45,56],[.082,.084,.098,.114,.134,.146])                    # top of the combed part of the brow
def mouth(s,f,z):
    """slot of the open mouth seen from the side, round behind"""
    return poly2(f+.045*np.clip(1-s/.17,0,1),z,[(.152,-.098),(.215,-.112),(.30,-.128),(.60,-.128),(.60,-.226),(.285,-.226),(.225,-.192),(.165,-.142),(.150,-.115)])-.011
def hollow(s,f,z):
    """space behind the upper lip: the lip is a thick shell with a sharp lower edge, dark behind it"""
    h=PHI(s,f);return smax(smax(plan(s,f,.226,.340,3.2)+.021+.020*sst(20,8,h),z-lipp(h)-.030,.012),(h-68)*.004,.01)
def volute(Q,c,n,r,b):
    """nostril: round boss with a snail groove and a drilled hole, looking along n"""
    c,n=A(*c),A(*unit(n));u=A(*unit(np.cross((0,0,1),n)));v=np.cross(n,u).astype(np.float32);e=Q-c;x,y,w=e@u,e@v,e@n;r_=np.hypot(x,y);th=np.arctan2(y,x);d=ell(np.stack([x,y,w],1),(0,0,0),(r,r,b))
    return smax(d,-limb(np.stack([x,y,w],1),(-.003,.004,b*1.02),(.004,-.017,b*1.02),(.0125,.0085)),.003)
def headf(P):
    """face, third version, from big smooth masses placed by the photo cameras: one dome that swells forward and ends in a thick overhanging brow roll; full eye flush below it; massive rounded muzzle roll, nose volutes, hooked lip; mouth open past the eye; jaw = ledge set back; two bosses; small leaf ear"""
    q=toL(P);a,f,z=q.T;s=np.abs(a);Q=np.stack([s,f,z],1);h=PHI(s,f)
    sq=1-.07*sst(.02,.12,z);d=se(Q*np.stack([sq,1+0*s,1+0*s],1),(0,.100,.095),(.203,.292,.226),2.6);d=smin(d,se(Q,(0,.045,-.045),(.205,.245,.150),2.6),.04)
    # brow roll, hard straight lower edge
    pb=plan(s,f,*BP);b=pb-ip(z,[.02,.040,.055,.080,.105,.135,.17,.22],[.003,.006,.011,.012,.007,-.004,-.022,-.07]);b=smax(b,np.maximum(z-.20,-.03-z),.03);b=smax(b,(h-56)*.0045,.012);d=smin(d,b,.022)
    ck=smax(smax(np.maximum(plan(s,f,.219,.292,3.),-.16-z),z-.105,.045),(30-h)*.0045,.03);d=smin(d,np.maximum(ck,-.10-f),.02)
    cut=.026*sst(61,46,h)*(.45+.55*sst(.02,.10,s));sock=smax(smax(-(pb+cut),z-EB(s)-.0012*np.sin(s*210+1),.005),np.maximum(-.055-z,h-64),.008);d=smax(d,-sock,.004)
    # cheek between eye, bosses and lip
    d=smin(d,ell(Q,(.194,.136,.090),(.060,.062,.064)),.007);d=smin(d,ell(Q,(.192,.052,.000),(.062,.064,.078)),.008);d=smin(d,ell(Q,(.176,.004,-.075),(.040,.030,.044)),.006)
    # mouth: slot through the whole width, black, round behind
    cv=mouth(s,f,z);d=smax(d,-cv,.005)
    # muzzle: one rounded roll
    zt=ip(h,[0,8,16,24,31,38,46,54,66],[-.014,-.014,-.011,-.010,-.016,-.030,-.053,-.077,-.094]);zl=lipp(h);zc,hz=(zt+zl)/2,np.maximum((zt-zl)/2,.012);m=plan(s,f,.226,.340,3.2);R=.100
    c=((np.maximum(m+R,0)/R)**2.5+(np.abs(z-zc)/hz)**2.2)**(1/2.2);mz=smax((c-1)*np.minimum(R,hz)*.95,(h-54)*.0035,.014);d=smin(d,mz,.008);d=smin(d,ell(Q,(.182,.322,-.130),(.020,.030,.016)),.014)
    d=smin(d,limb(Q,(0,.300,.006),(0,.384,-.034),(.060,.050)),.022)                                                           # bridge of the nose
    k=np.maximum(-.100-z,0);bk=smax(np.maximum(m+.003+7.5*k*k,-(m+.095)),np.maximum(-.193+7*np.maximum(s-.010,0)**2-z,z+.13),.010);bk=smax(bk,s-.135,.012);d=smin(d,bk,.012);d=smax(d,-hollow(s,f,z),.004)                                   # hooked front of the lip
    d=smin(d,volute(Q,(.040,.412,-.066),(.30,1,.10),.042,.032),.010)
    # eye: full ball with a ringed pupil, a lobe behind it, a small one before it; the lids are drawn afterwards
    E=Q-A(.136,.322,.004);L_=Q-A(.186,.283,-.002);n_=unit((.42,1,-.06)).astype(np.float32);w=E@n_;r_=ln(E-w[:,None]*n_);ball=ln(E)-.0410;n2=unit((.75,.72,-.05)).astype(np.float32);w2=L_@n2;r2=ln(L_-w2[:,None]*n2);d=smin(d,np.minimum(np.hypot(r_-.0440,w-.013)-.0070,np.hypot(r2-.0335,w2-.010)-.0060),.005);d=np.minimum(d,ball);d=np.minimum(d,ln(L_)-.0305);d=smin(d,ell(Q,(.088,.350,.006),(.014,.013,.016)),.003)
    # rolled rim of the mouth, running down into the edge of the mantle
    d=smin(d,chain(Q,[A(.196,.250,-.108),A(.196,.200,-.092),A(.194,.150,-.074),A(.193,.118,-.092),A(.192,.122,-.130),A(.189,.170,-.186),A(.182,.226,-.244),A(.168,.258,-.310),A(.152,.252,-.410)],[.006,.012,.018,.022,.026,.029,.031,.034,.036],.03),.018)
    # jaw: ledge in two steps, crisp; tongue and lower teeth; throat
    pj=lambda r0,r1:np.maximum(((s/r0)**4+(np.maximum(f-.10,0)/r1)**4)**.25*min(r0,r1)-min(r0,r1),-.02-f)
    j=smax(pj(.150,.252),np.maximum(z+.222-.006*np.cos(s*70+.6)*sst(.22,.30,f),-.252-z),.004);j=np.minimum(j,smax(pj(.134,.234),np.maximum(z+.250,-.290-z),.004));d=np.minimum(d,j)
    d=smin(d,ell(Q,(0,.215,-.208),(.080,.115,.030)),.008);d=smin(d,ell(Q,(.112,.292,-.212),(.026,.030,.026)),.006);d=smin(d,smax(pj(.108,.178),np.maximum(z+.27,-.41-z),.03),.03)
    # ear: small folded leaf lying on the curls, its smooth back outside, tip down and back, a crease along the rear edge
    T_,B_=A(.182,.252,.300),A(.226,.192,.146);L=T_-B_;hl=ln(L[None])[0]/2;L=L/(2*hl);N_=A(.80,.42,.42);N_=N_-L*(N_@L);N_/=np.linalg.norm(N_);W=np.cross(N_,L);W=W*np.sign(W[1]);e=Q-(T_+B_)/2;u,v,w=e@L,e@W,e@N_;v=v-.010*(1-(u/hl)**2);hw=ip(u/hl,[-1.05,-.94,-.6,-.2,.25,.65,.92,1.05],[.002,.012,.036,.053,.058,.050,.030,.006])
    o=smax((np.abs(v)-hw)*.85,np.abs(u)-hl*1.03,.006);w=w+4.5*v*v+1.2*u*u-.019;er=smax(o,np.abs(w+.044)-.052,.008);er=er+.005*np.exp(-((v+hw*.62)/.006)**2)*(w>0);d=smin(d,er,.004)
    return d
def mane(P):
    q=toL(P);return smax(un([ell(P,(.055,-.230,1.43),(.335,.335,.362)),ell(P,(.02,-.12,1.30),(.375,.280,.190)),ell(q,(0,.085,.325),(.255,.205,.165))],.10),(q[:,1]-ip(q[:,2],[-.15,.0,.12,.20,.27,.34],[-.03,.018,.075,.17,.30,.40]))*.9,.03)
def neck(P):return un([ell(P,(.02,-.16,1.06),(.360,.290,.14)),limb(P,(.06,-.25,1.24),(0,-.30,.93),(.200,.33))],.10)
N1=Noise(3,.09,10);N2=Noise(5,.45,8)
def cub(P):
    """lumpy carved mass of a small lion that fills the whole gap under the paw (lionwg_n_left; details are not legible)"""
    d=rbox(P,(.375,-.735,.090),(.150,.225,.110),.060)
    for c,r in(((.375,-.955,.095),(.075,.060,.085)),((.470,-.930,.060),(.055,.055,.065)),((.285,-.930,.060),(.055,.055,.065)),((.505,-.835,.120),(.050,.062,.070)),((.525,-.720,.075),(.040,.075,.075)),((.500,-.590,.090),(.060,.080,.090)),((.255,-.60,.085),(.060,.080,.085)),((.505,-.690,.150),(.040,.055,.040))):d=smin(d,ell(P,c,r),.012)
    return smax(d,P[:,2]-SOLE-.012,.008)
def ballf(P):return ell(P,(.375,-.735,.128),(.162,.175,.130))
def hem(s,y):return .745+.235*np.clip((s-.03)/.50,0,1)**1.25+np.clip(y+.33,0,.4)*.55
def f(P):
    x,y,z=P.T;s=np.abs(x);Q=np.stack([s,y,z],1);lo=z.min()
    d=un([limb(P,(0,-.10,.93),(0,.52,.44),(.315,.385)),ell(P,(0,.55,.22),(.40,.395,.30)),ell(P,(0,-.31,.83),(.335,.245,.265))],.10)
    d=smin(d,neck(P),.07);d=smin(d,limb(Q,(.10,-.48,.965),(.33,-.32,.945),(.145,.130)),.10);d=smin(d,ell(P,(.05,-.47,.95),(.185,.19,.15)),.06)
    d=smin(d,ell(P,(0,-.24,.68),(.250,.215,.24)),.12);d=smin(d,ell(P,(.02,-.27,.925),(.470,.33,.170)),.07)                                                      # chest: broad above, tapering into the belly
    if lo<.8:
        hl=limb(Q,(.350,.355,.425),(.350,.660,.325),(.190,.205));hl=smax(hl,s-.545-.05*sst(.5,.2,z),.05);d=smin(d,hl,.018);d=smin(d,limb(Q,(.425,.265,.40),(.445,.335,.085),(.112,.080)),.030);d=smin(d,ell(Q,(.44,.36,.075),(.095,.105,.085)),.02);d=smin(d,rbox(Q,(.320,.620,.130),(.212,.285,.190),.110),.07)                 # the thigh stands full on the slab
    if lo<.4:d=np.minimum(d,np.where(y<.45,smin(limb(Q,(.425,.30,.08),(.425,.10,.09),(.095,.110)),paw(Q,.425,.085,0,.135,.135,.185),.03),9))
    # shoulders: flat caps with a soft lower ledge
    d=smin(d,ell(Q,(.375,-.29,.850),(.158,.225,.172)),.07);cap=smax(ell(Q,(.372,-.420,.805),(.158,.198,.290)),.692+.20*np.clip(.55-s,0,.4)-.10*(y+.4)-z,.016);d=smin(d,cap,.014)
    if lo<1.0:
        l=leg4(P,(-.380,-.34,.95),(-.355,-.625,.10),(.142,.200),(.118,.132),sg=-1);r=leg4(P,(.380,-.34,.95),(.365,-.665,SOLE+.07),(.142,.200),(.120,.137),sg=1)
        l=smin(l,paw(P,-.355,-.660,0,.142,.185,.165),.035);r=smin(r,paw(P,.368,-.715,SOLE,.146,.195,.190),.035);d=smin(d,smin(l,r,.01),.022)
        if lo<.4:d=np.minimum(d,cub(P) if NORTH else ballf(P))
    # mantle: a broad plain cloth from the jaw over the shoulders, a strap with a round end down each shoulder blade
    zl=hem(s,y);yz=np.stack([np.zeros_like(y),y,z],1).astype(np.float32);bd=np.maximum(zl-z,(y+.10));st=limb(yz,(0,-.36,1.13),(0,.215,.900),(.085,.078));bd=np.minimum(bd,np.maximum(st,.2-s));d=d-.015*sst(.004,-.004,bd)
    if not far(P,(.03,-.62,.85),.35):                                                       # tuft on the chest, knot, bell
        X=x-.040;t_=.075+.045*sst(1.02,.86,z);zb=.838+.012*np.cos(X*2*math.pi/.075);t=smax(np.abs(X)-t_,np.maximum(np.maximum(zb-z,z-1.04),y+.42),.010);t=np.maximum(t,np.abs(d-.004)-.022);d=smin(d,t,.006)
        d=smin(d,rbox(P,(.038,-.630,.800),(.046,.034,.030),.014),.006);d=smin(d,limb(P,(.038,-.63,.79),(.036,-.635,.715),(.030,.026)),.008)
        b=P-A(.035,-.645,.618);rb=ln(b);be=rb-.114;be=np.where(np.abs(be)<.03,be-.005*np.exp(-((np.abs(b[:,2]-.012)-.012)/.004)**2)+0,be)
        be=smax(be,-limb(P,(.035,-.70,.565),(.035,-.76,.548),(.019,.019)),.004);be=smax(be,-limb(P,(.035,-.66,.52),(.035,-.70,.535),(.012,.012)),.004)
        for o in(-1,1):be=smax(be,-ell(P,(.035+o*.045,-.727,.600),(.012,.018,.012)),.004)
        d=smin(d,be,.004)
    if P[:,2].max()>.8:d=smin(d,mane(P),.012);d=smin(d,headf(P),.010)
    d=d+.0007*N1(P)+.0022*N2(P);return smax(d,-z,.004)
# ------------------------------------------------------------------ the plinth: hard geometry, own vertex colours
NA=Noise(4,.30);NB=Noise(5,.05);NC=Noise(6,(.05,.05,.9));SOIL=lin('7c7364')
def tone(P,N,k=1.):
    """stone colour of plinth points: cloudy, rain streaks, soil at the foot, darker under the ledges (z from the ground)"""
    P=np.asarray(P,float);z=P[:,2]+PH;g=1+.09*(.6*NA(P)+.4*NB(P));c=LB*(g*k)[:,None];t=np.clip(NC(P)*.7-.1,0,1)*.34*np.clip(1-N[:,2],0,1);c=c*(1-t[:,None])+LD*t[:,None]
    t=(np.clip(1-z/.20+.25*NA(P),0,1)*.45)[:,None];return np.clip(c*(1-t)+SOIL*t,0,1)
def sect(sd,off,z):
    """side sd (0 front, 1 left, 2 back, 3 right): u along, off outwards, z from the ground -> frame of the lion"""
    s=(1,1,-1,-1)[sd]
    return (lambda u,o=off,z=z:np.stack(np.broadcast_arrays(np.asarray(u,float),-(PL+np.asarray(o,float)),np.asarray(z,float)-PH),-1)) if sd==0 else (lambda u,o=off,z=z:np.stack(np.broadcast_arrays(PW+np.asarray(o,float),np.asarray(u,float),np.asarray(z,float)-PH),-1)) if sd==1 else (lambda u,o=off,z=z:np.stack(np.broadcast_arrays(-np.asarray(u,float),PL+np.asarray(o,float),np.asarray(z,float)-PH),-1)) if sd==2 else (lambda u,o=off,z=z:np.stack(np.broadcast_arrays(-(PW+np.asarray(o,float)),-np.asarray(u,float),np.asarray(z,float)-PH),-1))
OUT=[np.array(v,float) for v in((0,-1,0),(1,0,0),(0,1,0),(-1,0,0))];HL=(PW,PL,PW,PL)
def patch(P,k=1.,out=None,smooth=False):
    """grid of points (rows, cols, 3) as faces; flat patches keep true flat normals"""
    P=np.asarray(P,float);r,c=P.shape[:2];Q=P.reshape(-1,3);i=np.arange((r-1)*c).reshape(r-1,c)[:,:-1].ravel();F=np.concatenate([np.stack([i,i+1,i+c+1],1),np.stack([i,i+c+1,i+c],1)]);N=_nrm(Q,F)
    if out is not None and (N@out).sum()<0:F=F[:,::-1];N=-N
    if not smooth:n=unit(np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]).sum(0));N=np.tile(n,(len(Q),1))
    k=np.broadcast_to(np.asarray(k,float).reshape(-1,1) if np.ndim(k) else np.full((r,1),k),(r,c)).ravel();ST.add(Q,F,tone(Q,N,k),N)
_g=np.random.default_rng(3 if NORTH else 8);CHIP={sd:[(float(_g.uniform(-1,1)),z,float(_g.uniform(.02,.07)),float(_g.uniform(.006,.016))) for z,n in((PH,4),(.235,3)) for _ in range(n)] for sd in range(4)}      # worn arrises: places by chance
def ledge(o0,o1,z0,z1,top,bot,bv=.005):
    """slab ring with bevelled arrises; o offset of its face, top / bot = offset where the horizontal faces end (None = no such face)"""
    for sd in range(4):
        h=HL[sd]+o1;ch=[(u*h,w,d) for u,z,w,d in CHIP[sd] if abs(z-z1)<.01];u=set(np.linspace(-h,h,int(2*h/.17)+1).round(4))
        for a,w,d in ch:u|={round(float(np.clip(a+w*x,-h,h)),4) for x in(-1,-.35,.3,1)}
        u=np.array(sorted(u));lo=np.zeros(len(u))
        for a,w,d in ch:lo=np.maximum(lo,d*np.clip(1.25*(1-np.abs(u-a)/w),0,1))
        e=sect(sd,0,0);sg=lambda o:np.clip(u,-(HL[sd]+o),HL[sd]+o);m=len(u);O=OUT[sd]
        if bot is not None:patch([e(sg(bot),bot,z0),e(sg(o0-bv),o0-bv,z0)],.62,(0,0,-1.))
        if bot is not None:patch([e(sg(o0-bv),o0-bv,z0),e(sg(o0),o0,z0+bv)],.92,O)
        n=max(1,int((z1-z0)/.13));zz=np.linspace(z0+(bv if bot is not None else 0),1,n+1)
        G=np.array([e(sg(o0+(o1-o0)*q),o0+(o1-o0)*q,(z0+(bv if bot is not None else 0))*(1-q)+(z1-bv-lo)*q) for q in np.linspace(0,1,n+1)]);patch(G,1.,O)
        patch([e(sg(o1),o1,z1-bv-lo),e(sg(o1-bv),o1-bv-lo*.9,z1)],1.10,O+np.array([0,0,1.]),True)
        if top is not None:patch([e(sg(o1-bv),o1-bv-lo*.9,z1),e(sg(top),top,z1)],.97,(0,0,1.))
def cove(pr):
    """ground behind the petals and the waist: list of (off, z, tone)"""
    for sd in range(4):
        e=sect(sd,0,0);h=HL[sd];n=int(2*h/.16)+1
        for (o0,z0,k0),(o1,z1,k1) in zip(pr,pr[1:]):patch([e(np.linspace(-1,1,n)*(h+o0),o0,z0),e(np.linspace(-1,1,n)*(h+o1),o1,z1)],[k0,k1],OUT[sd]+np.array([0,0,.0]))
def petal(sd,uc,hw,z0,z1,gr,kind,cl=None):
    """one lotus petal, hard outline: wall, raised rim, furrow, swelling middle. kind 2 = heart-shaped end with two lobes (upper row), 1 = round end (lower row). gr(z) = offset of the ground"""
    o=[(.90,0),(1,.55),(.97,.80),(.83,.95),(.60,1.),(.34,.98),(0,.875)] if kind==2 else [(.97,0),(1,.68),(.66,.965),(0,1.)]
    o=np.array(o);o=np.concatenate([o,(o[:-1]*[-1,1])[::-1]]);H=z1-z0;e=sect(sd,0,0)
    def ring(dl,up):
        x=uc+o[:,0]*(hw-dl);z=z0+o[:,1]*(H-dl);return e(x,gr(z)+up,z)
    R=[ring(.0,.0),ring(.004,.015),ring(.013,.014),ring(.018,.003)];O=OUT[sd]
    for a,b,ka,kb in((0,1,.62,1.),(1,2,1.10,1.06),(2,3,.96,.55)):patch([R[a],R[b]],[ka,kb],O,True)
    B=[ring(.018,.003),ring(.034,.021)]
    c=B[1].copy();zz=z0+np.minimum(o[:,1],.66)*(H-.034);c=e(uc+o[:,0]*(hw-.034)*(.40 if kind==2 else 0),gr(zz)+(.029 if kind==2 else .030),zz);L_=[B[0],B[1],c]+([e(uc+0*zz,gr(zz)+.030,zz)] if kind==2 else []);patch(L_,[.60,1.02,1.07,1.05][:len(L_)],O,True)
def plinth():
    ledge(.030,.030,0,.235,-.05,None,.006);ledge(0,0,1.062,PH,-.75*PW,-.06,.008)
    x_,y_=PW-.75*PW,PL-.75*PW;patch([[(x,y,0) for x in np.linspace(-x_,x_,3)] for y in np.linspace(-y_,y_,8)],.97,(0,0,1.))
    lo_=lambda z:np.interp(z,[.235,.30,.42,.54,.64],[-.022,-.008,-.004,-.030,-.075]);up_=lambda z:np.interp(z,[.79,.87,.95,1.02,1.062],[-.100,-.062,-.036,-.026,-.024])
    cove([(lo_(z)-.006,z,k) for z,k in((.235,.5),(.33,.62),(.45,.62),(.55,.6),(.635,.7))]);cove([(-.081,.635,1.),(-.081,.650,1.),(-.135,.652,.75)]);cove([(-.135,.652,.72),(-.135,.72,1.),(-.135,.782,.75)]);cove([(-.135,.782,.6),(-.100,.785,.9),(-.100,.795,.95)]);cove([(up_(z)-.006,z,k) for z,k in((.795,.7),(.88,.6),(.96,.55),(1.062,.42))])
    for sd in range(4):
        h=HL[sd];w=h-.012
        for n,k in((9 if sd%2 else 6,2),(12 if sd%2 else 8,1)):
            p=2*w/n
            for i in range(n):
                u=-w+(i+.5)*p
                if k==1:petal(sd,u,p*.480,.240,.622,lo_,1)
                elif not hid(sd,abs(u)+p*.5,.80):petal(sd,u*(1-.021/h),p*.485,.800,1.052,up_,2)
APEX=.665
def far_plinth():
    pr=((.03,0),(.03,.235),(0,.33),(-.015,.55),(-.135,.65),(-.135,.79),(-.02,.90),(0,1.06),(0,PH))
    for sd in range(4):
        e=sect(sd,0,0);h=HL[sd]
        for (o0,z0),(o1,z1) in zip(pr,pr[1:]):patch([e(np.linspace(-1,1,3)*(h+o0),o0,z0),e(np.linspace(-1,1,3)*(h+o1),o1,z1)],.95,OUT[sd])
    x,y=PW,PL;patch([[(-x,-y,0),(x,-y,0)],[(-x,y,0),(x,y,0)]],1.,(0,0,1.))
def hid(sd,u,z):
    """1 when everything from the axis to u at height z and above lies behind the hanging cloth"""
    return 1 if u<.70*HL[sd]*(z-APEX)/(PH-APEX) else 0
def cloth():
    """the four hanging cloth corners: a flat panel flush with the slab, border with a running scroll, field of four-petalled flowers with small bosses (lionwg_n_left)"""
    c=LB*.50+LD*.10;T=.006
    for sd in range(4):
        h=HL[sd];o=OUT[sd];top=.70*h;e=sect(sd,T,0);W=lambda z,g:top*(z-APEX)/(PH-APEX)-g;zt=PH-.006;sl=math.hypot(1,top/(PH-APEX))
        zz=np.linspace(APEX,zt,8);u=np.linspace(-1,1,9);G=np.array([e(u*W(z,0),T,z) for z in zz]);patch(G,1.03,o)
        for s in(-1,1):                                                              # edge of the panel, seen from the side where it stands before the waist
            q=[e(s*W(zz,0),T,zz),e(s*W(zz,0),-.14,zz)];patch(q,[.9,.5],e(s*1.,0,0)-e(0.,0,0)-np.array([0,0,.4]))
        F=lambda P,n=None,w=.006:line(P,o,w,c,.0012)
        for g in(.012,.020,.088,.096):
            z0=APEX+(g*sl+.004)*(PH-APEX)/top
            for s in(-1,1):zz=np.array([zt-.006,z0]);F(e(s*W(zz,g*sl),T,zz),w=.0055)
        for s in(-1,1):
            zz=np.linspace(zt-.012,APEX+.17,36);amp=.022*np.sin((zt-zz)*58);F(e(s*(W(zz,.054*sl)+amp),T,zz),w=.0065)
            for k in range(1,9):                                                     # leaves in the bends of the scroll
                zk=zt-.012-(k-.5)*math.pi/58
                if zk<APEX+.19:break
                x=W(zk,.054*sl)-(.004 if k%2 else -.004);sn=-1 if k%2 else 1;t=np.linspace(0,4.4,8);F(e(s*(x+sn*.010*np.cos(t)),T,zk+.010*np.sin(t)),w=.005)
        r=.135;In=lambda u,z:(np.abs(u)<W(z,.102*sl))&(z<zt-.004)                    # flowers: arcs between neighbouring bosses
        def arc(a,b,bend):
            t=np.linspace(0,1,5);a,b=np.array(a),np.array(b);d=b-a;m=np.array([-d[1],d[0]]);q=a+np.outer(t,d)+np.outer(np.sin(math.pi*t)*bend,m);k=In(q[:,0],q[:,1]);j=np.where(k)[0]
            if len(j)>=2 and (np.diff(j)==1).all():F(e(q[j,0],T,q[j,1]),w=.0055)
        for i in range(-9,10):
            for j in range(0,9):
                p=((i+.5*(j%2))*r,zt-.045-j*r*.5)
                for q in((p[0]+r*.5,p[1]-r*.5),(p[0]-r*.5,p[1]-r*.5)):
                    if max(In(np.array([p[0],q[0]]),np.array([p[1],q[1]]))):
                        for bd in(-.20,.20):arc(p,q,bd)
                if In(np.array(p[0]),np.array(p[1])):
                    t=np.linspace(0,2*math.pi,7);R1=e(p[0]+.0105*np.cos(t),T,p[1]+.0105*np.sin(t));R2=e(p[0]+.007*np.cos(t),T+.003,p[1]+.007*np.sin(t));R3=e(p[0]+0*t,T+.0035,p[1]+0*t);patch([R1,R2,R3],[.6,.98,.98],o,True)
# ------------------------------------------------------------------ build
def frozen(M):
    """the brush moves the stone by millimetres only: draw on the first surface, do not measure again after every stroke"""
    t=M.tree();M.N;M.tree=lambda:t;M.dirty=lambda:None;return M
def free_(M):del M.tree,M.dirty;M.dirty();return M
MF=frozen(sculpt(f,(-.30,-1.0,.80),(.50,-.22,1.72),.0031));M=MF
fS=lambda pts:px(M,CS,pts);fN=lambda pts:px(M,CN,pts)
def cam_(C):
    (o,(yw,pt,rl),fl,c,w)=C;yw,pt,rl=map(rad,(yw,pt,rl));fw=np.array([math.sin(yw)*math.cos(pt),math.cos(yw)*math.cos(pt),math.sin(pt)]);r=np.array([math.cos(yw),-math.sin(yw),0]);u=np.cross(r,fw);return np.array(o)-[0,0,PH],r*math.cos(rl)+u*math.sin(rl),u*math.cos(rl)-r*math.sin(rl),fw,fl,c
def px(M,C,pts):
    """pixels of a photo -> points on the stone (south photo: pixels of the mirrored picture)"""
    o,r,u,fw,fl,c=cam_(C);R=[]
    for x,y in pts:
        h=M.tree().ray_cast(V(o),V(unit(fw+(x-c[0])/fl*r-(y-c[1])/fl*u)))
        if h[0] is not None:R.append(tuple(h[0]))
    return np.array(R).reshape(-1,3)
def hm(P):q=toL(np.asarray(P,float).astype(np.float32));q[:,0]*=-1;return M.onto(toW(q))                                    # the same place on the other half of the face
def bm(P):return M.onto(np.asarray(P,float)*[-1,1,1])
def both(pts,w,d,kind,taper,conv):
    p=fS([conv(*q) for q in pts])
    if len(p)>1:
        q=hm(p);M.stroke(p,w,d,kind,taper);M.stroke(q,w,d,kind,taper)
L=lambda pts:toW(pts);fw=tuple(HR@A(0,-1,0))
# >>> FACE
def EC(x,y):return 670-(338+x/5.8824),118+y/5.8824                              # marks read in a crop of the south photo (x5.88 from 338,118)
def combed(M):
    """fine strands of the brow: shallow scratches in the lower part of the roll, slightly waved, in tufts whose tops curl over"""
    R_=[];l=.004;k=0;top_=float(np.interp(57,PA,PL_));rn=np.random.default_rng(6)
    while l<top_:
        h=float(np.interp(l,PL_,PA));u=(l/.050)%1;z1=float(ROW(np.array([h]))[0])+.010*math.cos(int(l/.050)*2.1)-.030*(2*u-1)**2-.010*(k%2)*rn.random();zz=np.linspace(.046 if h>16 else .058,max(z1,.066),6);r_=[]
        for z in zz:
            a=math.radians(float(np.interp(l+.0030*math.sin(z*88+int(l/.05)*1.7)-.014*float(sst(.055,.12,z)),PL_,PA)));q=M.cast(L([(math.sin(a)*.6,.10+math.cos(a)*.6,z)]),tuple(HR@A(math.sin(a),-math.cos(a),0)))
            if len(q):r_.append(q[0])
        r_=np.array(r_)
        if len(r_)>3:R_+=[r_,hm(r_)]
        l+=.0098+.0030*rn.random();k+=1
    return R_
_t=np.radians(np.linspace(0,75,300));_r=np.array([1/((math.sin(x)/BP[0])**3+(math.cos(x)/BP[1])**3)**(1/3) for x in _t]);PA=np.degrees(_t);PL_=np.r_[0,np.cumsum(np.hypot(np.diff(_r*np.sin(_t)),np.diff(_r*np.cos(_t))))]
def ec(pts,w,d,kind='groove',taper=(.18,.18)):both(pts,w,d,kind,taper,EC)
SC_=[(q,.0092,.60,.42,6) for q in combed(MF)]
def sc(pts,w=.0085,lean=.6,dk=.5,n=None):
    p=fS([EC(*q) for q in pts])
    if len(p):q=toL(p.astype(np.float32));p=p[hollow(np.abs(q[:,0]),q[:,1],q[:,2])>-.002]      # no scratch may fall into the mouth
    if len(p)>1:SC_.extend([(p,w,lean,dk,n),(hm(p),w,lean,dk,n)])
for cx,cy,r0,a0 in((352,322,17,.4),(428,292,19,.2),(300,352,15,.6),(248,366,13,.7),(500,262,17,0)):sc([(cx+r0*(1-.09*k)*math.cos(a0-.62*k),cy+r0*(1-.09*k)*math.sin(a0-.62*k)) for k in range(9)][::-1],.0085,.6,.42,9)      # curled tops of the tufts
# two deep folds behind the nose, S-shaped whisker roll, ribbed band along the lip
ec([(292,492),(306,540),(304,590),(290,640)],.0085,.0105);ec([(336,520),(350,565),(348,610),(338,645)],.0080,.0095)
sc([(362,590),(366,552),(388,527),(425,522),(455,540),(482,570),(512,588),(552,580)],.0105,.7,.55);sc([(384,590),(392,564),(412,550),(436,560),(462,586),(492,604),(530,604)],.0090,.6,.45)

for sd in(-1,1):                                                                       # snail lines of the nostrils, two arcs of the lip front round them
    c_=np.array([.040*sd,.412,-.066]);n_=unit((.30*sd,1,.10));u_=unit(np.cross((0,0,1.),n_));v_=np.cross(n_,u_);fr_=tuple(HR@A(n_[0],-n_[1],n_[2]))
    for th,r_,w_,d_ in((np.linspace(-.5,-.5+2.9*math.pi,22),np.linspace(.0370,.0150,22),.0085,.34),(np.linspace(3.5,6.3,12),np.full(12,.049),.0090,.40),(np.linspace(3.6,6.1,12),np.full(12,.061),.0085,.32)):
        th=th if sd<0 else math.pi-th;SC_.append((M.cast(toW([c_+n_*.08+r_[i]*(math.cos(a)*u_+math.sin(a)*v_) for i,a in enumerate(th)]),fr_),w_,.6,d_,len(th)))
    c_=np.array([.136*sd,.322,.004]);n_=unit((.42*sd,1,-.06));u_=unit(np.cross((0,0,1.),n_));v_=np.cross(n_,u_);C_=lambda r,z,m:toW([c_+n_*z+r*(math.cos(a)*u_+math.sin(a)*v_) for a in np.linspace(0,2*math.pi,m)]);nw=unit(HR@A(n_[0],-n_[1],n_[2]))      # pupil: ring and drilled hole
    SC_.append((C_(.0205,.0358,17),.0080,.7,.50,17));o_=np.concatenate([C_(0,.0424,1),C_(.0072,.0419,11)]);ST.add(o_,[(0,k+1,k+2) for k in range(10)],LB*.10,np.tile(nw,(12,1)))
ec([(742,560),(776,600),(784,655),(752,722),(700,778),(650,835),(610,890)],.0090,.0085);sc([(722,585),(752,615),(758,658),(728,714),(676,770),(628,825),(592,880)],.0090,.6,.45)
sc([(236,716),(256,676),(320,650),(400,642),(450,650)],.0100,.7,.55)
for x0,y0,x1,y1 in((262,694,252,672),(284,683,276,662),(306,674,299,653),(330,669,325,648),(355,665,352,645),(380,663,378,643),(405,662,405,643)):sc([(x0,y0),((x0+x1)/2,(y0+y1)/2),(x1,y1)],.0070,.5,.35,3)
for z_ in(-.160,-.146):SC_.append((M.cast(L([(s_*.98,.7,z_+3.0*max(abs(s_)-.02,0)**2) for s_ in np.linspace(-.125,.125,17)]),fw),.0095,.65,.45 if z_<-.15 else .30,17))      # lip band across the front
# <<< FACE
free_(MF);M=MB=frozen(sculpt(f,(-.62,-1.0,.86 if HEAD else 0),(.62,.35 if HEAD else 1.0,1.90),.0060));GR=[]
# edge of the mantle under the jaw: smooth roll, then parallel lines that turn back; border scrolls
for k,w in((0,.009),(5,.006),(10,.006)):
    q=np.array([(243,263),(246,272),(248,284),(243,298),(230,305),(212,303),(196,297),(180,292)],float);q=q+(np.array([222,281])-q)*(k/26.);p=fS(q);p=p[(p[:,2]<HC[2]-.27)&(headf(p.astype(np.float32))>.012)] if len(p) else p
    if len(p)>2:
        GR.append((p,w,.6,.6));GR.append((bm(p),w,.6,.6))
def scroll(c,r,a0,tn,d,tail=()):
    """drawing of a cloud scroll in photo pixels: spiral with a flowing tail"""
    t=np.linspace(0,tn,int(tn*2.6)+3);return [(c[0]+r*(1-.85*u/tn)*math.cos(a0+d*u),c[1]+r*(1-.85*u/tn)*math.sin(a0+d*u)) for u in t][::-1]+list(tail)
H_=spline([(104,268),(118,280),(138,293),(162,305),(190,317),(220,328),(244,335)],60)[:,:2];NH=np.gradient(H_,axis=0);NH=np.stack([NH[:,1],-NH[:,0]],1)/np.linalg.norm(NH,axis=1)[:,None]      # hem in the photo, and up from it
SQ=[[tuple(H_[i]+NH[i]*o) for i in range(2,58,3)] for o in(3.5,31)]
for k,i in enumerate((6,16,26,36,46,55)):
    d=1 if k%2 else -1;c=H_[i]+NH[i]*(15 if k%2 else 19);j=min(i+9,59);SQ.append(scroll(c,9.5,1.2 if d>0 else -1.6,8.5,d,[tuple(H_[min(i+5,59)]+NH[min(i+5,59)]*(24 if k%2 else 9)),tuple(H_[j]+NH[j]*(20 if k%2 else 13))]))
    SQ.append([tuple(c+13*np.array([math.cos(a),math.sin(a)])) for a in np.linspace(3.4 if d>0 else 0.2,5.6 if d>0 else 2.4,6)])
for q in SQ:
    p=fS(q);p=p[np.abs(p[:,0]-.04)>.118]
    if len(p)>2:M.stroke(p,.007,.0035,'groove');M.stroke(bm(p),.007,.0035,'groove');GR.append((p,.0075,.6,.5));GR.append((bm(p),.0075,.6,.5))
# ------------------------------------------------------------------ hair: curls where the two photos show them, the rest packed between; every curl lets a wavy tail flow into its neighbours
rg=np.random.default_rng(4);SD=[]
def seed(C,L_):
    o,r,u,fw_,fl,c=cam_(C)
    for x,y,R in L_:
        p=px(M,C,[(x,y)])
        if len(p) and abs(mane(p.astype(np.float32))[0])<.03:SD.append((p[0],R/fl*float((p[0]-o)@fw_)))
seed(CS,[(218,128,10),(196,143,11),(179,162,12.5),(162,183,16),(154,214,17),(131,196,15),(150,160,13),(112,232,14),(174,128,13),(196,112,11),(138,232,12),(262,124,8),(282,132,7),(243,112,8)])
G_=lambda x,y,R:(320+x/1.6,80+y/1.6,R/1.6)
seed(CN,[G_(*q) for q in((360,85,45),(300,115,34),(385,152,45),(465,118,42),(400,215,45),(485,200,46),(560,190,40),(345,32,36),(432,45,38),(312,178,36),(335,238,26),(520,120,40),(275,85,28),(262,140,26))])
for s_,z_,R_ in((0,.318,.040),(.075,.312,.040)):
    for sd in((1,) if s_==0 else (1,-1)):
        q=M.cast(L([(sd*s_,.6,z_)]),fw)
        if len(q) and abs(mane(q.astype(np.float32))[0])<.015 and headf(q.astype(np.float32))[0]>-.004:SD.insert(0,(q[0],R_))
W=M.P[::3];Wn=M.N[::3];md=mane(W.astype(np.float32));hd=headf(W.astype(np.float32));q=toL(W);yaw=np.degrees(np.arctan2(np.abs(q[:,0]),q[:,1]+.02));front=np.degrees(np.arccos(np.clip((q[:,1]*.95+(q[:,2]-.12)*-.05)/np.maximum(ln(q-A(0,0,.12)),1e-6),-1,1)))
bot=1.170-.020*sst(60,100,yaw)+.02*sst(120,150,yaw);ok=(np.abs(md)<.010)&(W[:,2]>bot)&(hd>.022)&(np.abs(q[:,0])<.5);W,Wn,front=W[ok],Wn[ok],front[ok];rR=.054+.030*sst(40,95,front)
C0=np.array([c for c,_ in SD]);R0=np.array([r for _,r in SD]);k=[]
for i in range(len(SD)):
    if i<3 or all(ln((C0[j]-C0[i])[None])[0]>(R0[i]+R0[j])*.62 for j in k):k.append(i)
C0,R0=C0[k],R0[k]*1.16;N0=np.array([M.tree().find_nearest(V(p))[1] for p in C0]);free=np.ones(len(W),bool)
for p,r in zip(C0,R0):free&=ln(W-p)>(rR+r)*.72
o_=np.argsort(front+.02*rg.random(len(front)));W,Wn,front,rR,free=W[o_],Wn[o_],front[o_],rR[o_],free[o_];CU=[]
while free.any():i=int(np.argmax(free));CU.append(i);free&=ln(W-W[i])>(rR+rR[i])*.84
CUP=np.concatenate([C0,W[CU]]);CUR=np.concatenate([R0,rR[CU]*1.02]);CUN=np.concatenate([N0,Wn[CU]])
def seated(p,n,R):
    """radius at which the whole rim of a curl is sunk in the stone (0 = nowhere): no curl may show its open underside"""
    a,b,n=frame(n);t=np.linspace(0,2*math.pi,13)[:-1]
    for k in(1,.88,.76,.64,.52):
        q=(p-n*.046+R*1.14*k*(np.outer(np.cos(t),a)+np.outer(np.sin(t),b))).astype(np.float32)
        if np.minimum(np.minimum(mane(q),headf(q)),neck(q)).max()<.002:return R*k
    return 0
CUR=np.array([seated(p,n,R) for p,n,R in zip(CUP,CUN,CUR)]);k=CUR>.018;print('curls dropped',int((~k).sum()));CUP,CUN,CUR=CUP[k],CUN[k],CUR[k]
for p,n,R in zip(CUP,CUN,CUR):
    n=unit(n);h=(p-HC)@HR;side_=1 if h[0]>0 else -1;fr=np.degrees(np.arctan2(abs(h[0]),-h[1]+.02))
    dn=np.array([0,0,-1.])-n*(-n[2]);bk=HR@np.array([0,1. if fr>75 else -1.,0]);bk=bk-n*(bk@n);dr=unit(unit(dn+1e-6)*(.75 if h[2]<.36 else .25)+unit(bk)*.85);cr=np.cross(n,dr)*side_
    pts=[p+cr*R*.75,p+cr*R*.70+dr*R*.75,p+cr*R*.25+dr*R*1.35,p+cr*R*.35+dr*R*1.95];near_=toL(p[None].astype(np.float32))[0,1]>-.12;(lambda *a,**k:sheet(*a,**k) if headf(np.array(pts,np.float32)).min()>.018 or h[2]<.10 else None)(M,pts,[R*.24,R*.42,R*.42,R*.14],.011,3 if near_ else 2,.0055,6 if near_ else 4,.010,ends=(.6,.2))
    tn_,sg_=(3.0,9) if toL(p[None].astype(np.float32))[0,1]<-.36 else (4.6,12.6) if R>.058 else (4.2,11.5) if R>.044 else (3.5,9.5);curl(p-n*.010,n,R*1.12,R*.56,tn_,side_,math.atan2(cr@frame(n)[1],cr@frame(n)[0]),.0050,sg_,.040)
for q,w in(([(800,175),(752,190),(722,222),(688,236),(668,262)],[.016,.026,.026,.012]),([(890,320),(850,296),(806,300),(776,288),(748,292)],[.018,.028,.026,.012]),([(960,430),(905,398),(866,404),(826,372),(792,362)],[.020,.030,.026,.012]),([(985,520),(930,480),(892,482),(862,448),(846,428)],[.020,.030,.026,.012]),([(1010,610),(950,570),(915,575),(885,540),(868,520)],[.020,.030,.026,.012])):
    p=fS([EC(*x) for x in q])
    if len(p)==len(q):sheet(M,p,w,.012,4,.0055,11,.010,ends=(.4,.3));sheet(M,hm(p),w,.012,4,.0055,11,.010,ends=(.4,.3))
print('curls',len(CUP),'strips',ST.n,sum(map(len,ST.F)),flush=True)
# ------------------------------------------------------------------ body: strap, foreleg, thigh and tail hair drawn after the north photo
if not HEAD:
    GP=lambda pts:fN([(320+x/1.6,80+y/1.6) for x,y in pts])
    def two(pts,w,d,kind='groove',taper=(.18,.18),strip=0,dk=.8):
        p=GP(pts);q=bm(p)
        for o in(p,q):
            M.stroke(o,w,d,kind,taper)
            if strip:GR.append((o,strip,.7,dk))
    def nrm(p):return unit(np.array(M.tree().find_nearest(V(p))[1]))
    two([(345,266),(470,260),(528,286),(566,330),(562,362),(530,374),(505,354),(470,332),(420,308),(345,290)],.007,.004,'groove',(.02,.02),.0085)
    for q in(scroll((392,278),15,.6,9,1,[(412,262),(440,268)]),scroll((468,293),19,2.6,10,-1,[(448,306),(425,300)]),scroll((536,338),20,-1.9,10,1,[(520,312),(498,300)]),[(490,272),(505,290),(512,316),(505,336)],[(425,270),(440,282),(446,298)]):two(q,.006,.0035,'groove',(.1,.1),.0080)
    # thigh: long flat top with a crease, shin
    two([(512,488),(560,477),(578,490)],.016,.010,'groove',(.3,.4));two([(578,490),(640,479),(700,502),(775,531)],.016,.012,'groove',(.3,.4));two([(568,640),(588,712),(607,790)],.012,.012,'groove',(.3,.2))
    M.stroke(M.cast([(0,y,3) for y in np.linspace(.24,.80,16)],(0,0,1)),.014,.007,'ridge',(.1,.2))
    for o in(-1,1):M.stroke(M.cast([(o*.035,y,3) for y in np.linspace(.24,.80,16)],(0,0,1)),.006,.005,'groove',(.1,.2))
    def bundle(pts,w,l_,nl,n,both_=False,**k):
        p=GP(pts)
        for q in([p,bm(p)] if both_ else [p]):sheet(M,q,w,l_,nl,.0055,n,**k)
    def cl(x,y,r,d,turns=3.4,both_=False,H=.42,ph=0.):
        p=GP([(x,y)])
        if not len(p):return
        for q,g_ in([(p[0],d),(bm(p)[0],-d)] if both_ else [(p[0],d)]):n=nrm(q);R=r*1.1/1.6/372;curl(q+n*(-.008 if both_ else .006),n,R,R*H,turns,g_,ph if g_==d else math.pi-ph,.0055,12,.035 if both_ else .055)
    # foreleg: hooked leaf, three curls that run into each other, comb
    bundle([(292,304),(297,335),(294,368),(284,402)],[.078,.086,.060,.012],.014,5,8,True,ends=(.9,.4));bundle([(238,326),(268,303),(304,295),(342,303)],[.010,.016,.016,.008],.022,1,7,True)
    bundle([(340,382),(318,402),(306,440),(290,470),(280,510)],[.030,.038,.034,.032,.026],.011,3,10,True);bundle([(282,498),(272,530),(258,582)],[.034,.032,.010],.010,4,7,True)
    for x,y,r,d in((352,358,32,1),(320,425,28,-1),(292,480,24,1)):cl(x,y,r,d,3.,True)
    # thigh: strands of the tail that sweep back and break into curls
    bundle([(578,560),(592,608),(650,655),(730,686),(810,700),(885,722)],[.020,.034,.046,.046,.040,.030],.024,5,13,ends=(.6,.6));bundle([(756,640),(815,662),(880,682),(940,712),(968,762)],[.030,.044,.046,.040,.024],.026,4,11,ends=(.5,.5))
    bundle([(640,704),(700,706),(770,716),(840,738),(890,764)],[.020,.034,.036,.034,.026],.020,4,10,ends=(.5,.5));bundle([(884,680),(918,694),(950,730),(972,790),(976,830)],[.022,.034,.036,.030,.016],.024,3,9,ends=(.5,.5));bundle([(806,742),(850,740),(896,756)],[.024,.030,.022],.018,3,6)
    for x,y,r,d in((614,560,36,1),(790,605,48,-1),(655,732,38,1),(780,765,47,1),(912,655,40,-1),(912,800,54,1)):cl(x,y,r,d,3.8 if r>45 else 3.2,ph=rg.uniform(0,6))
    cl(627,824,42,-1,3.2,True)
    # tuft of the chest, bell
    fr=(0,-1,0);tz=lambda a:.840+.012*math.cos(a*2*math.pi/.075)
    for a in np.linspace(-.100,.100,11):
        q=M.cast([(.040+a*.80,-1,.965),(.040+a*.87,-1,.935),(.040+a*.95,-1,.905),(.040+a,-1,tz(a)+.020)],fr)
        if len(q)>2:M.stroke(q,.0055,.004,'groove',(.1,.05));GR.append((q,.0065,.6,.5))
    for o in(-.012,.012):GR.append((M.cast([(.035+.111*math.sin(t),-1,.618+.016+o-.006*math.cos(t)) for t in np.linspace(-1.35,1.35,15)],fr),.010))
    GR.append((M.cast([(.035-.045+.017*math.cos(t),-1,.600+.017*math.sin(t)) for t in np.linspace(0,6.283,13)],fr),.009));GR.append((M.cast([(.035,-1,.585),(.035,-1,.560),(.035,-1,.540)],fr),.022))
    if not NORTH:                                                                          # ball: ribbons in a net, as far as the paw leaves it free
        bc=np.array([.375,-.735,.128])
        for k in range(-2,3):
            for d_ in(-1,1):
                for fr in((0,-1,0),(1,0,0)):
                    q=M.cast([(bc[0]+.066*k+d_*.13*(t-.5),-2,.012+.215*t) if fr[1] else (2,bc[1]+.070*k+d_*.13*(t-.5),.012+.215*t) for t in np.linspace(0,1,10)],fr);q=q[np.linalg.norm(q-bc,axis=1)<.182]
                    if len(q)>3:GR.append((q,.014))
free_(MB)
print('body strips',sum(map(len,ST.F)),flush=True)
def finish(M,sd):
    M.paint(BASE,cav=.95,edge=.13,var=.13,streak=.48,foot=('857c6c',.10 if M is MB else .001),dark=DARK,seed=sd)
    q=toL(M.P);s_=np.abs(q[:,0]);M.tone('16130f',.97*sst(.003,-.008,hollow(s_,q[:,1],q[:,2]))*(q[:,2]>-.215));M.tone('16130f',.97*sst(.004,-.012,mouth(s_,q[:,1],q[:,2]))*sst(.204,.172,s_)*sst(.42,.33,q[:,1]))
    M.tone(DARK,.40*sst(.016,.004,np.abs(q[:,2]-EB(s_)+.006))*sst(.23,.20,s_)*sst(.26,.30,q[:,1])*(M.N[:,2]<.3));s3=np.stack([s_,q[:,1],q[:,2]],1);M.tone('16130f',.9*sst(.019,.011,ln(s3-A(*(np.array([.040,.412,-.066])+unit((.30,1,.10))*.032)))));return q
q=finish(MF,2 if NORTH else 9);finish(MB,2 if NORTH else 9)
def inface(P,g):
    """region of the dense face; g > 0 widens it (the two meshes overlap a little)"""
    P=P.astype(np.float32);q=toL(P);return (headf(P)<.012+g)&(q[:,1]>-.01-g)&(q[:,2]>-.33-g)&(q[:,2]<.350+g)&(mane(P)>-.004-g)
def sub(M,k):
    F=M.F[k[M.F].any(1)];u=np.unique(F);ix=np.zeros(len(M.P),int);ix[u]=np.arange(len(u));m=Mesh(M.P[u],ix[F]);m.C=M.C[u];m._n=M.N[u];return m
FA=sub(MF,inface(MF.P,.006));BO=sub(MB,~inface(MB.P,-.004))
q=toL(FA.P);s_=np.abs(q[:,0]);z_=q[:,2];pb_=plan(s_,q[:,1],*BP);h_=PHI(s_,q[:,1]);inm=(mouth(s_,q[:,1],z_)<-.010)&(s_<.185)&(q[:,1]<.33)&(z_>-.195)|(hollow(s_,q[:,1],z_)<-.010)&(z_>-.195)
FA.keep=np.where(inm,.05,np.maximum(.25+.45*(z_<-.19)*(s_<.16)*(q[:,1]>.2),np.maximum(.55*(z_>.02)*(z_<.06)*(h_<60)*(pb_>-.03),.85*(z_<=.02+.03*(pb_<-.012))*(z_>-.205)*(h_<60)*(q[:,1]>.18))))
P=BO.P;k=.45*np.ones(len(P));k=np.maximum(k,.6*(np.abs(P[:,0]-.045)<.12)*(P[:,1]<-.5)*(P[:,2]>.5));k=np.maximum(k,.55*(P[:,1]<-.35)*(P[:,2]<.45));BO.keep=k
ar_=lambda m:np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum()
FA.share=.66/ar_(FA);BO.share=.34/ar_(BO)
n0=n1=sum(map(len,ST.F))
if not HEAD:plinth();n1=sum(map(len,ST.F));cloth()
print('plinth',n1-n0,'cloth',sum(map(len,ST.F))-n1,flush=True)
# ------------------------------------------------------------------ hand over
def kd3():
    if not hasattr(MF,'_k3'):
        k=KDTree(len(MF.P));[k.insert(v,i) for i,v in enumerate(MF.P)];k.balance();MF._k3=k
    return MF._k3
MF.kd3=kd3;n0=sum(map(len,ST.F))
for p_,w_,l_,d_,n_ in SC_:chisel(MF,p_,w_,l_,d_,n_)
print('scratches',sum(map(len,ST.F))-n0)
for g_ in GR:groove(MB,*g_)
NP,NF=ST.n,sum(map(len,ST.F));far_plinth()
SP=np.concatenate(ST.P);SN=np.concatenate(ST.N);SF=np.concatenate(ST.F);BUD=57900;SC=np.concatenate(ST.C)
g=1+.07*(Noise(2,.35)(SP)*.6+Noise(3,.06)(SP)*.4);SC=np.clip(SC*g[:,None],0,1)
S=Mesh(SP,SF);S.C=SC;S.share=1e-7;S._n=SN;print('strips',NF,'tris',flush=True)
for m in(FA,BO,S):
    q=m._n;m.P=m.P+np.array([0,0,PH])
    if not NORTH:m.P=m.P*np.array([-1,1,1]);m.F=m.F[:,::-1]
    if hasattr(m,'_e'):del m._e
    m.dirty()
    m._n=q*np.array([1 if NORTH else -1,1,1])
def dec(P,F,n,keep,fac):
    o=sckit._obj(P,F);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True;g=o.vertex_groups.new(name='k');q=np.round(np.clip(keep,0,1)*10).astype(int)
    for v in np.unique(q):g.add(np.where(q==v)[0].tolist(),float(v)/10,'REPLACE')
    m.vertex_group='k';m.invert_vertex_group=True;m.vertex_group_factor=fac;bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=e.to_mesh();p=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',p);r.calc_loop_triangles();t=np.empty(len(r.loop_triangles)*3,int);r.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);p,t=p.reshape(-1,3),t.reshape(-1,3)
    print('  face',len(t),'edge mm',np.round(np.percentile(np.linalg.norm(p[t[:,0]]-p[t[:,1]],axis=1)*1000,[10,30,50,70,90]),1).tolist(),flush=True);return p,t
_r=sckit.reduce_;LV=[1];NS=len(S.P)
class KD:                                                                              # points of strips coincide: colour and normal by index, not by the nearest point
    def __init__(s,ix):s.ix=ix;s.i=0
    def find(s,v):i=s.ix[s.i];s.i+=1;return None,i,0
def reduce_(P,F,n,keep=None):
    if P is S.P:
        if LV[0]:LV[0]=0;S._kd=KD(np.arange(NP));return P[:NP],F[:NF]
        S._kd=KD(np.arange(NP,NS));return P[NP:],F[NF:]-NP
    if P is BO.P and n<3000:                                                                          # far level: the curls as bumps of the mane
        c=(CUP+[0,0,PH])*[1 if NORTH else -1,1,1];up=np.zeros(len(P))
        for q,r in zip(c,CUR):up=np.maximum(up,r*.55*np.clip(1-(ln(P-q)/r)**2,0,1))
        P=P+BO.N*up[:,None]
    if P is FA.P and n>3000:                                                                          # face: the weights of keep really count (factor 1 of the kit hardly does)
        return dec(P,F,n,keep*.95,6.)
    return _r(P,F,n,keep)
sckit.reduce_=reduce_;S.lap=lambda w,n=1,k=.6:np.asarray(w,float)
save('mon_lion_wg_'+WHO+('_head' if HEAD else ''),[FA,BO,S],near=16000 if HEAD else int((BUD-NF)*(2 if DRAFT else 1)),far_=1370)
