"""人间天使 (魏小明): blender -b -P blender/sc_angel.py [-- draft]. Lengths in the comments of the drawing are in 'u' = radius of the black disc = .75 m (from the three photo cameras, research/sc_angel.md); W() turns u into metres with z from the ground."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_agf import *
S=.75;ZG=.569;W=lambda x,y,z:np.array([x,y,z+ZG],float)*S;Wn=lambda L:(np.asarray(L,float)+[0,0,ZG])*S
PARTS=[];FAR=420
GREEN=dict(base='3f8d7b',dark='0c2720',cav=.8,edge=.35,var=.22,cs=(.007,.022))
def patina(M,seed=1,streak=.25,shade=0.):
    M.paint(GREEN['base'],cav=.85,edge=.35,var=.20,dark=GREEN['dark'],cs=(.006,.02),streak=streak,seed=seed);n=Noise(seed+7,.13)(M.P)*.6+Noise(seed+8,.04)(M.P)*.5
    M.tone('74c0ab',np.clip(n-.35,0,1)*.45*np.clip(.4+M.N[:,2],0,1));M.tone('4f7f8a',np.clip(-n-.45,0,1)*.45);M.tone('4c3a2a',np.clip(Noise(seed+9,(.05,.05,.02))(M.P)-.95,0,1)*.6);M.tone('1f4236',np.clip(-M.N[:,2]*1.1,0,.75)+shade);return M
import sckit as SK;_red=SK.reduce_
FOLD=1.;FB=[]   # FB = point count of the dense body and its plain stand-in without folds for the far level
def _far(P,F,n,keep=None):
    """far level: where the collapse cannot reach its number (deep folds, curls) the points are first gathered in a coarse grid"""
    if keep is None and FB and len(P)==FB[0]:p,f=_red(FB[1].P,FB[1].F,420);print('   far body',len(f));return p,f
    p,f=_red(P,F,n,keep)
    if n>400 or len(f)<=n*1.15:return p,f
    best=(p,f)
    for cell in(.012,.018,.027,.04):
        _,j=np.unique(np.floor(P/cell).astype(int),axis=0,return_inverse=True);j=j.ravel();c=np.bincount(j);q=np.stack([np.bincount(j,P[:,i])/c for i in range(3)],1);f=j[F];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];f=f[np.unique(np.sort(f,1),axis=0,return_index=True)[1]];p,f=_red(q,f,n)
        if len(f)<len(best[1]):best=(p,f)
    print('   far part',n,len(best[1]));return best
SK.reduce_=_far
# ------------------------------------------------------------------ the figure
YC=-31;tf=Rz(YC)@A(0,-1,0)
KN=np.array([.268,-.066,4.728])   # her left knee, bare, the only thing that sticks out of the skirt
J=dict(nk=(-.075,-.03,7.07),sl=(.095,-.165,6.96),sr=(-.255,.0,7.07),el=(.33,-.18,6.27),wl=(.87,-.245,5.985),er=(-.76,.42,7.16),wr=(-.985,.80,7.83),pl=(.075,-.03,6.10),pr=(-.165,.03,6.10),kl=(.32,-.20,5.70),kr=(-.10,-.33,5.62),al=(.208,-.135,5.225),ar=(-.090,-.172,4.965))
J={k:W(*v) for k,v in J.items()};J.update(tf=tf,pf=Rz(-14)@A(0,-1,0),kfl=(.1,-1,0),kfr=(-.1,-1,0))
Bd=Body(J,.86,fem=1.,m=.10,k=.018,arm=.80,leg=.86,nolegs=True)
def longfoot(ank,ball,wd,med,sc=1.,L=1.):
    """slim foot hanging straight down, seen from its back: ankle and ball centre, wd = direction to the big toe, med = +1. Read off the photos: half as thick as wide, long parted toes, small heel behind"""
    ank,ball=np.asarray(ank,float),np.asarray(ball,float);f=unit(ball-ank);x=np.asarray(wd,float);x=unit(x-f*(x@f));n=np.cross(x,f);n=n*np.sign(n@[-.2,-1,0]);R=np.stack([x,f,n],1).astype(np.float32);H=float(np.linalg.norm(ball-ank))
    T=[(.0275,.000,.074,.0130,.0112),(.0085,.004,.076,.0088,.0074),(-.0055,.003,.069,.0084,.0070),(-.0185,-.001,.060,.0082,.0067),(-.0305,-.007,.049,.0078,.0064)]
    def g(P):
        q=(P-A(*ball))@R/sc;fl=lambda k:((0,0,1),k);h=H/sc
        d=un([limb(q,(0,-h,0),(.001,-h*.55,.001),(.036,.036)),limb(q,(.001,-h*.55,.001),(.002,-h*.25,-.001),(.037,.038),flat=fl(1.35)),limb(q,(.002,-h*.25,-.001),(.0,.0,-.003),(.0385,.040),flat=fl(1.9)),ell(q,(-.012,-h*.62,-.022),(.028,.040,.030))],.02)
        for sg in(-1,1):d=smin(d,ell(q,(sg*.030,-h*.86,-.004),(.012,.015,.013)),.012)
        t=None
        for i,(a_,b0,b1,r0,r1) in enumerate(T):
            b1*=L;m=(b0+b1)*.55;e=un([limb(q,(a_*.94,b0-.012,.000),(a_*1.03,m,.0035),(r0,r0*.90)),limb(q,(a_*1.03,m,.0035),(a_*1.06,b1,-.0045),(r0*.90,r1))],.004);t=e if t is None else np.minimum(t,e)
            if i<4:d=smin(d,limb(q,(a_*.45,-h*.50,.022),(a_*.92,-.006,.0135),(.0045,.0050)),.012)
        return smin(d,t,.006)*sc
    return g
AR,AL=np.array([-.092,-.137,4.285]),np.array([.156,-.092,4.375])
fR=longfoot(AR,(-.074,-.117,4.058),(1,-.10,0),1,1.02);fL=longfoot(AL,(.133,-.128,4.252),(-.75,.62,0),1,.84,.92)
hR=hand(J['wr'],unit(W(-1.045,1.03,8.06)-J['wr']),(-.35,-.75,.45),'R',1.02,curl=(14,16,10),spread=1.9,thumb=-6)
hL=hand(J['wl'],unit(W(1.085,-.21,5.905)-J['wl']),(.15,-.80,.60),'L',1.02,curl=(10,14,10),spread=1.2,thumb=4)
RH=np.array([[.392,.585,.710],[-.904,.390,.177],[-.174,-.711,.682]],np.float32);uh,fw=RH[:,2].astype(float),-RH[:,1].astype(float)   # columns: own left, back, up; solved from chin, ear, nose and outline in the three photos: face half turned up, chin towards her right
HC=np.array([-.074,-.138,5.972]);HS=.955
def fem(q):
    x,w,z=q.T;x=x/(.96-.05*sst(-60,-100,z));w=w+3*np.exp(-((z-16)/12)**2)*np.exp(-(x/38)**2)-10*np.exp(-((z+34)/40)**2)*sst(-20,60,w)-7*np.exp(-((z+100)/25)**2)*sst(10,60,w);return np.stack([x,w,z/1.03],1)
_hd=head(HC,RH,HS,warp=fem)
def Hd(P):q=hframe(P,HC,RH,HS);return smax(_hd(P),(-100+.53*np.clip(97-q[:,1],-20,92)-q[:,2])*.88*.001*HS,.016)
def hair(P):
    q=hframe(P,HC,RH,HS);x,w,z=q.T;d=smin(ell(q,(0,-13,30),(82,102,91)),limb(q,(0,-66,-6),(0,-106,-74),(58,33)),30);c=(Noise(5,(17,17,17))(q)*.75+Noise(6,(9,9,9))(q)*.35);d=d+1-6.0*np.clip(1-np.abs(c)*1.9,-.35,1);cut=smax(w-.72*(z+16)+24+4*np.sin(z*.11),-(z+112),14);cut=np.where(z<-16,smax(w+26-.62*(z+16),-(z+118),14),cut);return smax(d,cut,9)*.001*HS
def ears(P):
    """the ear stands out as a clear ring with a small knob in it (angel_front_full)"""
    q=hframe(P,HC,RH,HS);q[:,0]=q[:,0]-(74+.10*np.clip(-q[:,1],-20,40));m=(q-A(0,-9,-13))@np.stack([A(1,0,0),A(0,.97,-.24),A(0,.24,.97)],1);r=np.hypot(m[:,1]/.80,m[:,2]);d=np.hypot(r-19,m[:,0]-4)-4.6;d=smin(d,np.maximum(r-18,np.abs(m[:,0]+1)-4),4);return smin(d,ell(m,(3,5,-3),(6,6,7)),3)*.001*HS
# trunk and skirt: sections every 5 cm (z, centre x y, Sxx Sxy Syy of the ellipse), fitted to the outlines in all three photos at once (residue about 1 cm)
SEC=np.array([(4.37, -0.0339, -0.123, 0.0168, 0.0006, 0.0074),(4.42, -0.0194, -0.1044, 0.0322, 0.0056, 0.0095),(4.47, -0.0127, -0.0888, 0.0407, 0.0024, 0.0102),
     (4.52, -0.0113, -0.0757, 0.0439, -0.0066, 0.0112),(4.57, -0.0097, -0.0617, 0.0468, -0.0128, 0.0159),(4.62, -0.0064, -0.0435, 0.051, -0.012, 0.0267),
     (4.67, -0.0063, -0.0251, 0.0535, -0.0093, 0.0414),(4.72, -0.0142, -0.0133, 0.0539, -0.0017, 0.0591),(4.77, -0.0334, -0.0122, 0.0526, 0.013, 0.0745),
     (4.82, -0.0592, -0.0239, 0.0461, 0.0191, 0.0724),(4.87, -0.0751, -0.037, 0.0382, 0.0132, 0.054),(4.92, -0.0771, -0.0368, 0.0331, 0.0063, 0.0352),
     (4.97, -0.0743, -0.0268, 0.0292, 0.0024, 0.0246),(5.02, -0.0712, -0.0146, 0.0259, 0.0012, 0.0211),(5.07, -0.0688, -0.0042, 0.0225, 0.0008, 0.0198),
     (5.12, -0.0684, 0.0004, 0.0192, 0.0003, 0.0185),(5.17, -0.0704, -0.0003, 0.0171, -0.0006, 0.0175),(5.22, -0.0743, -0.0034, 0.0153, -0.0016, 0.017),
     (5.27, -0.0772, -0.0074, 0.0144, -0.0012, 0.0171),(5.32, -0.0774, -0.0116, 0.0148, 0.0004, 0.0174),(5.37, -0.0771, -0.0162, 0.0151, 0.0013, 0.0174),
     (5.42, -0.0777, -0.0212, 0.0152, 0.0011, 0.0175)])
def loft(P):
    z=P[:,2];c=[np.interp(z,SEC[:,0],SEC[:,i]).astype(np.float32) for i in range(1,6)];x,y=P[:,0]-c[0],P[:,1]-c[1];D=c[2]*c[4]-c[3]**2;u,v=(c[4]*x-c[3]*y)/D,(c[2]*y-c[3]*x)/D;k=np.sqrt(np.maximum(x*u+y*v,1e-9));return k*(k-1)/np.maximum(np.sqrt(u*u+v*v),1e-6)
def folds(P,f,seed,warp=1.):
    """long wavy folds along the lines f = whole number: slow belly, sharp fall, each one swelling and dying out along its length"""
    q=np.asarray(P,np.float32);f=f+(Noise(seed,(.34,.34,.22))(q)*1.5+Noise(seed+1,(.13,.13,.13))(q)*.34)*warp;f=f-np.floor(f);g=np.where(f<.66,f/.66,(1-f)/.34);return g**1.8*np.clip(.82+.42*Noise(seed+2,(.24,.24,.07))(q),.25,1.25)
ZF=np.linspace(4.2,5.7,151);WF=np.interp(ZF,[4.3,4.85,5.1,5.5],[.034,.032,.027,.024]);FF=np.cumsum(.01/WF);AMP=lambda z:np.interp(z,[4.30,4.80,4.95,5.10,5.35,5.50],[.019,.021,.0155,.0120,.0100,.0])
skirt_g=lambda P:folds(P,np.interp(P[:,2]+.10*(P[:,0]+.05),ZF,FF),21)
def cloth_leg(P):
    """the whole garment from under the breasts to the hem, one mass over both thighs"""
    return un([loft(P),limb(P,(.02,-.06,4.80),KN+[-.060,.0,.0],(.10,.046)),limb(P,KN+[-.050,.004,-.035],(.170,-.078,4.50),(.050,.054))],.05)
def crease(P,wl,seed,ax=(0,.1,1),warp=1.,f=None):
    """long wavy folds lying across ax (or across the running length f): sharp upper lip, round belly. Kept long so that the light mesh can carry them"""
    q=np.asarray(P,np.float32);n=Noise(seed,(.42,.42,.24))(q)*warp+Noise(seed+1,(.17,.17,.12))(q)*warp*.22;f=(q@A(*unit(ax)) if f is None else f)/wl+n;f=f-np.floor(f);g=np.where(f<.74,f/.74,(1-f)/.26);return g**1.7*np.clip(.85+.45*Noise(seed+2,(.28,.28,.12))(q),.25,1.35)
hemf=lambda P:(5.285+ZG)*S+.030*np.sin(P[:,0]*17+1.2)+.02*np.sin(P[:,0]*61)+.03*sst(.02,.20,P[:,0])+.20*sst(.02,.25,P[:,1])+.10*sst(.07,.13,P[:,0])
def sleeve(P,full=False):
    g=[];fo=[]
    for s,e,w,rs,dr in((J['sr'],J['er'],J['wr'],(.078,.122,.120,.078),(.01,0,-.052)),(J['sl'],J['el'],J['wl'],(.074,.098,.100,.066),(.030,.040,-.015))):
        s,e,w=map(np.asarray,(s,e,w));dr=np.array(dr);c=e+(w-e)*.60;a=s+(e-s)*(.20 if s[0]<0 else .06);g+=[un([limb(P,a,s+(e-s)*.55+dr,(rs[0],rs[1])),limb(P,s+(e-s)*.55+dr,e+dr*.6,(rs[1],rs[2]*.86)),limb(P,e+dr*.5,c,(rs[2]*.86,rs[3]*.62))],.05)]
        if full:u1,u2=unit(e-s),unit(w-e);t1=(P-A(*s))@A(*unit(u1+[0,0,.35]));t2=(P-A(*e))@A(*unit(u2+[0,0,.25]));b=np.clip(((P-A(*e))@A(*unit(u1+u2)))/.10+.5,0,1);fo.append(t1*(1-b)+(t2+float((e-s)@unit(u1+[0,0,.35])))*b)
    d=np.minimum(g[0],g[1]);return (d,np.where(g[0]<g[1],fo[0],fo[1])) if full else d
def cuffcut(P):
    d=[]
    for e,w in((J['er'],J['wr']),(J['el'],J['wl'])):
        e,w=np.asarray(e),np.asarray(w);u=unit(w-e);c=e+(w-e)*.60;q=P-A(*c);r=ln(q);d.append(np.where(r<.35,q@A(*u)-.018*np.sin(P[:,2]*70+P[:,1]*50),-9))
    return np.maximum(d[0],d[1])
nk0=np.asarray(J['nk']);BR=[W(-.200,-.085,6.885)+Rz(YC)@A(0,-.045,0),W(-.035,-.185,6.836)+Rz(YC)@A(0,-.045,0)];RB=Rz(YC)
headf=lambda P:smin(np.minimum(smin(Hd(P),limb(P,(-.066,-.108,5.93),HC,(.0405,.040)),.012),hair(P)),ears(P),.004)
legR=lambda P:smin(un([limb(P,(-.090,-.128,4.43),AR,(.040,.0375))]),fR(P),.012)
legL=lambda P:smin(smin(un([limb(P,KN,(.185,-.068,4.56),(.034,.036)),limb(P,(.185,-.068,4.56),AL,(.038,.031))],.02),ell(P,KN+[.008,-.008,.002],(.036,.038,.038)),.012),fL(P),.012)
def fig(P):
    lo,hi=P.min(0),P.max(0);d=Bd.field(P);d=smin(d,limb(P,(-.058,-.060,5.68),(-.067,-.115,5.955),(.046,.0415)),.022)
    for b_ in BR:
        if not far(P,b_,.3):d=smin(d,ell(P,b_,(.050,.052,.050),RB),.020)
    if not far(P,J['wr'],.35):d=smin(d,hR(P),.010)
    if not far(P,J['wl'],.35):d=smin(d,hL(P),.010)
    if hi[2]>4.7:
        s,fo=sleeve(P,True);s=s+.008*FOLD-.026*FOLD*folds(P,fo/.032,11)-.004*(1-FOLD);d=smin(d,smax(s,cuffcut(P),.006),.008)
    if lo[2]<5.62:
        z=P[:,2];a=AMP(z)*FOLD;s=cloth_leg(P)+.30*a-a*skirt_g(P);s=smax(s,hemf(P)-z,.007);s=smax(s,z-5.44,.05);d=smin(d,s,.016)
    return d
# ------------------------------------------------------------------ wings: curves in u, triangulated from the photos
RL=[(-.14,-.02,6.45),(-.285,-.055,6.585),(-.49,.0,6.70),(-.84,.09,6.88),(-1.20,.28,6.965),(-1.35,.58,6.875),(-1.43,.98,6.775),(-1.515,1.50,6.585),(-1.70,2.18,6.44),(-1.88,2.70,6.355)]
RT=[(0,(-.16,.12,6.05)),(1,(-.24,.16,6.38)),(1.9,(-.40,.36,6.45)),(2.45,(-.53,.42,6.52)),(2.8,(-.61,.27,6.63)),(3.1,(-.72,.40,6.55)),(3.5,(-.90,.55,6.50)),(4.0,(-1.075,.76,6.40)),(4.3,(-1.10,.62,6.56)),(4.7,(-1.15,.55,6.68)),(5.0,(-1.24,.72,6.655)),(5.5,(-1.34,.98,6.60)),(5.75,(-1.37,1.00,6.68)),(6.3,(-1.445,1.17,6.615)),(7,(-1.50,1.51,6.50)),(8,(-1.69,2.17,6.385)),(9,(-1.878,2.702,6.35))]
LL=[(.02,.06,7.02),(.17,.02,7.27),(.34,-.02,7.385),(.59,.08,7.36),(.78,.45,7.57),(1.06,.88,7.85),(1.44,1.17,8.20),(1.80,1.61,8.61),(2.12,1.90,9.06)]
LT=[(0,(-.02,.12,6.60)),(1,(.10,.16,6.62)),(1.7,(.27,.17,6.62)),(2.1,(.40,.20,6.72)),(2.4,(.50,.25,7.05)),(2.9,(.70,.55,7.33)),(3.4,(.96,.96,7.50)),(3.9,(1.155,1.29,7.655)),(4.15,(1.13,1.12,7.74)),(4.6,(1.20,1.12,7.86)),(4.95,(1.27,1.04,7.77)),(5.2,(1.28,1.10,7.93)),(6,(1.55,1.33,8.22)),(7,(1.92,1.70,8.66)),(8,(2.13,1.915,9.055))]
def wing(L,T,out,seed,rl):
    """thin cambered shell between the leading edge L and the ragged trailing edge T, quills in three overlapping rows running from one to the other"""
    n=len(L)-1;nu,nw=(260,150) if DRAFT else (560,300);uu=np.linspace(0,n,nu);Lp=Wn(cr(L,nu));Tp=Wn(lerp(uu,[t[0] for t in T],[t[1] for t in T]));Tp=.5*Tp+.25*(np.roll(Tp,1,0)+np.roll(Tp,-1,0));Tp[[0,-1]]=Wn([T[0][1],T[-1][1]])
    ch=np.linalg.norm(Tp-Lp,axis=1);tg=np.gradient(Lp,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];cd=(Tp-Lp)/np.maximum(ch,1e-6)[:,None];N=np.cross(tg,cd);N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];N*=np.sign(N@A(*out))[:,None]
    for _ in range(14):N[1:-1]=.5*N[1:-1]+.25*(N[2:]+N[:-2])
    N/=np.linalg.norm(N,axis=1)[:,None];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Lp,axis=0),axis=1))];wq=.040;k=np.floor(arc/wq);r=np.random.default_rng(seed);J_=r.uniform(-1,1,(400,4));K=k.astype(int)
    big=sst(.05,.25,ch);fe=arc/wq+ch*1.6;ke=np.floor(fe).astype(int)%400;ext=(J_[ke,0]*.034+.016*(1-np.abs(2*(fe-np.floor(fe))-1)**2.2)-.012)*big*sst(0,.4,uu)   # every quill ends at its own length
    w=np.linspace(0,1,nw,endpoint=False);v=np.where(w<.5,w*2,2-2*w);side=np.where(w<.5,1.,-1.);v=1-(1-v)**1.15;V_,U_=np.meshgrid(v,np.arange(nu));c=(ch+ext)[:,None]
    th=lerp(uu/n,[0,.15,.45,.75,1],[.030,.028,.026,.020,.006])[:,None];t=th*np.sqrt(np.clip(V_*c/np.maximum(th*1.3,1e-4),0,1))*(1-.80*sst(.05,.55,V_*np.minimum(c/.25,1)));t=np.maximum(t,.0065)*np.where(V_>.999,.15,1)
    f=arc[:,None]/wq+.20*np.sin(V_*5+J_[K,1][:,None]*.0)+V_*c*1.6;fr=f-np.floor(f);ki=np.floor(f).astype(int)%400;qu=1-np.abs(2*fr-1)**2.2;barb=np.sin((V_*c*190+np.abs(fr-.5)*34))*.0009
    rows=np.zeros_like(V_);prev=0
    for i,e in enumerate((.34,.66)):
        e_=e+J_[ki,2+i]*.05;rows+=(.0075-.0015*i)*sst(.0,1,(V_-(e_-.34))/.34)*(V_<e_)
    amp=big[:,None]*sst(.06,.16,V_);feat=amp*(.0062*qu+rows*side.clip(0)+rows*.8*(-side).clip(0)-.004)
    cam=.16*np.sin(np.pi*V_**.8)*c*.55;X=Lp[:,None]+cd[:,None]*(V_*c)[...,None]+N[:,None]*(cam+side*(t+feat))[...,None]
    X[:,:]+=(Noise(seed+4,.18)(X.reshape(-1,3)).reshape(nu,nw)*.006*sst(.1,.5,V_))[...,None]*N[:,None]
    M=grid(X,close_v=True);c0=M.P.mean(0)
    if np.einsum('ij,ij->i',M.N,(M.P-(Lp[:,None]+cd[:,None]*(V_*c)[...,None]+N[:,None]*cam[...,None]).reshape(-1,3))).mean()<0:M=Mesh(M.P,M.F[:,::-1])
    M.disp(.0025*Noise(seed+5,.09)(M.P));M.side=np.tile(side,(nu,1)).ravel();M.v=V_.ravel();return M
def wings():
    for L,T,o,sd in((RL,RT,(0,.3,1),4),(LL,LT,(-.2,-.2,1),6)):
        M=wing(L,T,o,sd,1);patina(M,sd,.15);u=np.where(M.side>0,.75*sst(.80,.93,M.v),1.)*sst(.03,.14,M.v);print('  wing under N.y',M.N[M.side<0].mean(0).round(2));M.tone('15291f',np.clip(u*(.80+.25*Noise(sd,.12)(M.P)),0,.93));M.tone('86c9b0',np.clip(M.N[:,2]-.25,0,1)*.5*(1-u));PARTS.append(quota(M,5300 if sd==4 else 4400))
# ------------------------------------------------------------------ the sword (metres)
bw=lambda z:np.interp(z,[.55,.577,.785,3.50],[.128,.135,.2205,.210]);TH=.068
INK=dict(blade='3c463f',dark='141a17')
def sword():
    b=B('sword');R_=.014
    for (z0,z1) in((.56,.785),(.785,3.52)):
        a,c=bw(z0),bw(z1)
        for s in(-1,1):   # flat blade with a low ridge down the middle
            q=[(-a,s*TH,z0),(0,s*(TH+R_),z0),(0,s*(TH+R_),z1),(-c,s*TH,z1)];b.face(q if s<0 else q[::-1],'bl');q=[(0,s*(TH+R_),z0),(a,s*TH,z0),(c,s*TH,z1),(0,s*(TH+R_),z1)];b.face(q if s<0 else q[::-1],'bl')
        b.face([(-a,TH,z0),(-a,-TH,z0),(-c,-TH,z1),(-c,TH,z1)],'bl2');b.face([(a,-TH,z0),(a,TH,z0),(c,TH,z1),(c,-TH,z1)],'bl2')
    # cross guard: long pointed spindle, ridge in front and behind
    zt,zf,zb,zc=3.705,3.60,3.468,3.632;c=.135;yk,yb=.082,.135
    for s in(-1,1):
        T=[(s*.665,-.012,zc+.010),(s*.665,.012,zc+.010),(s*.665,.012,zc-.010),(s*.665,-.012,zc-.010)]
        for y in(-1,1):
            i,j=(0,3) if y<0 else(1,2);q1=[(s*c,y*yk,zt),(s*c,y*yb,zf),T[j],T[i]];q2=[(s*c,y*yb,zf),(s*c*1.45,y*(TH+.006),zb),T[j]];k=(s*y>0);b.face(q1 if k else q1[::-1],'gu');b.face(q2 if k else q2[::-1],'gu2')
            if s>0:
                q3=[(-c,y*yk,zt),(-c,y*yb,zf),(c,y*yb,zf),(c,y*yk,zt)];q4=[(-c,y*yb,zf),(-c*1.45,y*(TH+.006),zb),(c*1.45,y*(TH+.006),zb),(c,y*yb,zf)];b.face(q3[::-1] if y>0 else q3,'gu');b.face(q4[::-1] if y>0 else q4,'gu2')
        q=[(s*c,-yk,zt),(s*c,yk,zt),T[1],T[0]];b.face(q if s>0 else q[::-1],'gu');q=[(s*c*1.45,-TH,zb),(s*c*1.45,TH,zb),T[2],T[3]];b.face(q[::-1] if s>0 else q,'gu2');q=T;b.face(q if s<0 else q[::-1],'gu')
    b.face([(-c,-yk,zt),(c,-yk,zt),(c,yk,zt),(-c,yk,zt)],'gu');PARTS.append(Hard(b,dict(bl='3f4942',bl2='2b332e',gu='3e4740',gu2='242a26'),.14))
    # hilt with the carved quill pattern
    w=lambda z:np.interp(z,[3.68,5.1],[.131,.112]);
    def f(P):h=np.stack([w(P[:,2]),np.full(len(P),.060,np.float32)],1);q=np.abs(P[:,:2])-h+.006;return smax(ln(np.maximum(q,0))+np.minimum(q.max(1),0)-.006,np.abs(P[:,2]-4.18)-.52,.004)
    M=sculpt(f,(-.16,-.09,3.64),(.16,.09,4.76),.0045)
    for y in(-1,1):
        for i in range(15):
            z=3.745+i*.066
            for s in(-1,1):L=M.cast([(s*(.012+.100*t),0,z+.052*(1-t)**1.0-.040*t+.018*math.sin(t*3.1)) for t in np.linspace(0,1,7)],(0,y,0));M.stroke(L,[.005,.013,.010],[.006,.015,.010],'groove',(.12,.12))
        M.stroke(M.cast([(0,0,3.71),(0,0,4.66)],(0,y,0)),.005,.004,'ridge')
    M.paint('3c463e',cav=.8,edge=.3,var=.10,dark='0f1412',streak=.2,seed=5);PARTS.append(quota(M,1500))
# ------------------------------------------------------------------ the snake, cut into pieces by the blade: half sunk in the metal, diamond scales
def F_(x,z):return (x,-(TH+.020+.010*(1-min(abs(x)/.2,1))),z)
def snake():
    XS=lambda z,s:s*(float(bw(z))+.016);LS=lambda y,z,s=-1:(XS(z,s),y,z);BK=lambda x,z:(x,TH+.022,z);cor=lambda s,z,y:(s*(float(bw(z))+.004),y*(TH+.008),z)
    P0=[(.025,-.070,3.900),(.072,-.078,3.886),(.112,-.082,3.841),(.115,-.085,3.787),(.078,-.090,3.733),(.030,-.125,3.660),(.000,-.158,3.585),(.006,-.125,3.490),(.060,-.092,3.395),(.114,-.090,3.309),(.124,-.09,3.232),(.084,-.09,3.158),(.003,-.09,3.136)]
    P1=[F_(-.030,3.119),F_(-.125,3.090),F_(-.198,3.035),F_(-.204,2.965),F_(-.147,2.917),F_(-.048,2.900),F_(.077,2.886),F_(.17,2.868),cor(1,2.835,-1),LS(0,2.79,1),cor(1,2.76,1),BK(.10,2.74),BK(-.06,2.70),cor(-1,2.655,1),LS(.0,2.620),cor(-1,2.600,-1),F_(-.17,2.567),F_(-.075,2.575),F_(.02,2.601),F_(.150,2.606)]
    P2=[(.205,-.085,2.590),(XS(2.58,1)+.002,-.03,2.585),LS(.03,2.55,1),cor(1,2.51,1),BK(.10,2.45),BK(-.08,2.37),cor(-1,2.320,1),(XS(2.31,-1),.035,2.310)]
    P3=[(XS(2.17,-1),.045,2.172),LS(-.02,2.150),cor(-1,2.13,-1),F_(-.159,2.074),F_(-.072,2.102),F_(.004,2.183),F_(.082,2.272),F_(.160,2.298),cor(1,2.262,-1),LS(.0,2.20,1),cor(1,2.15,1),BK(.09,2.12),BK(-.08,2.08),cor(-1,2.02,1),LS(.055,1.945),LS(-.01,1.87),cor(-1,1.830,-1),F_(-.17,1.828),F_(-.104,1.848)]
    P4=[F_(-.055,1.800),F_(.02,1.796),F_(.129,1.838),cor(1,1.862,-1),LS(.0,1.83,1),cor(1,1.77,1),BK(.13,1.62),BK(.12,1.40),BK(.04,1.10),BK(-.06,.93),BK(-.16,.88),cor(-1,.96,1),cor(-1,1.13,1),cor(-1,1.30,1),LS(.045,1.415),LS(-.02,1.450),cor(-1,1.445,-1),F_(-.164,1.453),F_(-.066,1.517),F_(.022,1.593),F_(.109,1.625),F_(.187,1.590),F_(.224,1.499),F_(.206,1.409),F_(.137,1.355),F_(.026,1.330),F_(-.073,1.296),F_(-.142,1.232),F_(-.161,1.146),F_(-.128,1.058),F_(-.083,.969),F_(-.055,.870),F_(-.040,.795),F_(-.025,.745)]
    c1,c2,cg=lin('515950'),lin('373e38'),lin('121814');far=B('sn');TP=[];TC=[]
    def out(p):   # outward direction from the blade
        x,y,z=p.T;w=np.where(z>3.5,.13,bw(z));t=np.where(z>3.5,.060,TH);d=np.stack([np.sign(x)*np.maximum(np.abs(x)-w+.05,0),np.sign(y)*np.maximum(np.abs(y)-t+.05,0),0*x],1);return d/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]
    for P,r in((P0,([0,.10,.3,.55,1],[.010,.022,.032,.042,.052])),(P1,([0,.12,1],[.068,.076,.080])),(P2,([0,1],[.080,.081])),(P3,([0,1],[.081,.080])),(P4,([0,.55,.8,.93,1],[.080,.076,.071,.058,.055]))):
        C=spline(P,1200);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];rr=np.interp(l/l[-1],*r);s=[0.]
        while s[-1]<l[-1]:s.append(s[-1]+.43*np.interp(s[-1],l,rr))
        s=np.array(s)*l[-1]/s[-1];Q=np.stack([np.interp(s,l,C[:,i]) for i in range(3)],1);R1=np.interp(s,l,rr);t=np.gradient(Q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];o=out(Q)
        for _ in range(3):o[1:-1]=.4*o[1:-1]+.3*(o[2:]+o[:-2])
        o-=t*np.einsum('ij,ij->i',o,t)[:,None];o/=np.linalg.norm(o,axis=1)[:,None];h=np.cross(t,o);m=len(s);J_=np.arange(-7,8);ph=np.radians(15.)*J_
        pt=lambda i,j,k,dr=0.:Q[i]+(o[i]*np.cos(ph[j])[...,None]+h[i]*np.sin(ph[j])[...,None])*((R1[i]*(1+k))+dr)[...,None]
        back=(Q[:,1]>0)
        I,Jj=np.meshgrid(np.arange(0,m),np.arange(0,15),indexing='ij');ok=((I+Jj)%2==0);I,Jj=I[ok],Jj[ok];a=np.clip(I-1,0,m-1);b_=np.clip(I+1,0,m-1);l_=np.clip(Jj-1,0,14);r_=np.clip(Jj+1,0,14);z0=np.zeros(len(I));g=-.012
        va,vb,vl,vr=pt(a,Jj,g+z0),pt(b_,Jj,g+.05+z0),pt(I,l_,g+z0),pt(I,r_,g+z0);vc=(pt(I,Jj,.058+z0)*.55+pt(b_,Jj,.075+z0)*.45)
        bk=(Q[I][:,1]>.03)|(np.abs(Jj-7)>5)
        for x,y,z,kk in((va,vr,vc,~bk),(vr,vb,vc,~bk),(vb,vl,vc,~bk),(vl,va,vc,~bk),(va,vr,vb,bk),(va,vb,vl,bk)):
            T_=np.stack([x,y,z],1)[kk];vcc=(z if 0 else vc)[kk];qi=Q[I][kk];n=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]);fl=np.einsum('ij,ij->i',n,vcc-qi)<0;T_[fl]=T_[fl][:,::-1];k=np.linalg.norm(n,axis=1)>1e-9;TP.append(T_[k]);nz=.5+.5*np.random.default_rng(3).random(k.sum());TC.append(c2*(1-nz[:,None])+c1*nz[:,None])
        for e,sg in((0,-1),(m-1,1)):   # the clean cuts
            if P is P0 and e==0 or P is P4 and e:continue
            ring=np.stack([Q[e]+(o[e]*math.cos(x)+h[e]*math.sin(x))*R1[e]*1.02 for x in np.radians(np.linspace(-110,110,13))]);ce=Q[e]
            for i in range(12):q=np.stack([ce,ring[i],ring[i+1]]);q=q if np.cross(q[1]-q[0],q[2]-q[0])@t[e]*sg>0 else q[::-1];TP.append(q[None]);TC.append(lin('4f564e')[None])
        st=max(1,m//12);Qf=Q[::st]
        for i in range(len(Qf)-1):far.tube(tuple(Qf[i]),tuple(Qf[i+1]),float(R1[i*st]),'sn',5)
    P=np.concatenate(TP);C=np.concatenate(TC);PARTS.append(Tri(P,C,far,dict(sn='404841')));print('  snake',len(P))
    # the head: flat, wedge shaped, big plates, brow ridges
    c0=np.array(F_(-.018,.690));u=unit((.022,.030,-1));n=np.array([0,-1.,0]);n=unit(n-u*(n@u));x=np.cross(u,n);RR=np.stack([x,u,n],1).astype(np.float32)
    def f(P):
        q=(P-A(*c0))@RR;m=np.stack([np.abs(q[:,0]),q[:,1],q[:,2]],1);d=un([limb(q,(0,-.12,-.004),(0,-.05,.0),(.054,.052),flat=((0,0,1),1.1)),ell(q,(0,-.018,.004),(.070,.066,.048)),ell(q,(0,.050,-.004),(.046,.062,.036)),ell(m,(.040,-.035,-.004),(.036,.045,.036))],.03)
        d=smax(d,q[:,2]-.040+.20*np.maximum(q[:,1],0),.008);d=smin(d,limb(m,(.022,.045,.026),(.052,-.012,.031),(.007,.012)),.010);d=smax(d,-ell(m,(.054,.022,.022),(.012,.017,.010)),.005);d=smin(d,ell(m,(.050,.018,.020),(.009,.011,.009)),.003);d=smax(d,-ell(m,(.014,.095,.016),(.005,.006,.006)),.003);return d
    M=sculpt(f,(-.13,-.17,.55),(.10,.0,.85),.0026);w=lambda a,b_:tuple(c0+x*a+u*b_)
    for s in(-1,1):
        for L in([(0,-.075),(s*.030,-.060),(s*.048,-.078)],[(s*.004,-.030),(s*.030,-.060)],[(s*.030,-.028),(s*.056,-.045)],[(s*.004,-.030),(s*.026,-.004),(s*.040,.030)],[(s*.0,.040),(s*.026,.030)],[(s*.026,-.004),(s*.004,.012)],[(s*.0,.070),(s*.024,.062)],[(s*.062,-.05),(s*.066,.01),(s*.046,.07),(s*.012,.108)]):M.stroke(M.cast([w(*p) for p in L]),.0035,.0045,'cut',(.05,.05))
    M.stroke(M.cast([w(0,-.115),(w(0,.09))]),.003,.003,'cut');M.paint('454d45',cav=.9,edge=.6,var=.15,dark='101512',cs=(.004,.012));M.tone('858b82',np.clip(M.N@n-.75,0,1)*1.6*(np.abs((M.P-c0)@x)<.03)*.5);PARTS.append(quota(M,1900))
# ------------------------------------------------------------------ base
ROWS=(24,36,38,38,38,38,38,31,30,8,9)   # characters per line of the plate; the text itself is NOT set: generic chisel marks only
def base():
    import a_monuments as MO;from mathutils import Matrix;MO.L=1;b=B('base');X,Y0,Y1,c=1.705,-1.73,1.27,.60;O=[(-X+c,Y0),(X-c,Y0),(X,Y0+c),(X,Y1-c),(X-c,Y1),(-X+c,Y1),(-X,Y1-c),(-X,Y0+c)];H=.318;t=.032
    in_=[(x*.994,y*.994) for x,y in O];b.prism(in_,0,H-t,'gs',False);b.prism(O,H-t,H,'gt',True,True)
    # joints of the paving slabs on top and of the facing slabs
    def jt(p,q,z=H+.0012,w=.004):d=unit(np.subtract(q,p));n=np.array([-d[1],d[0]])*w/2;b.face([(*(np.array(p)-n),z),(*(np.array(q)-n),z),(*(np.array(q)+n),z),(*(np.array(p)+n),z)],'jt')
    for x in(-1.105,-.53,.02,.57,1.12):
        k=Y0+max(0,abs(x)-(X-c));jt((x,k+.004),(x,-.77 if abs(x)<.8 else Y1-.3));jt((x,.77 if abs(x)<.8 else Y1-.31),(x,Y1-max(0,abs(x)-(X-c))-.004))
    for y in(-1.13,-.45,.04,.68):e=math.sqrt(max(0,.76**2-y*y)) if abs(y)<.76 else 0;jt((-X+.004,y),(-e if e else X-.004,y));jt((e,y),(X-.004,y)) if e else None
    for x in(-.62,-.10,.45,.90):b.face([(x-.002,Y0*.994-.0012,.0),(x+.002,Y0*.994-.0012,0),(x+.002,Y0*.994-.0012,H-t),(x-.002,Y0*.994-.0012,H-t)],'jt')
    for y in(.33,.045,-.455,-.80):b.face([(-X*.994-.0012,y+.002,0),(-X*.994-.0012,y-.002,0),(-X*.994-.0012,y-.002,H-t),(-X*.994-.0012,y+.002,H-t)],'jt')
    b.face([(-X+.02,-.445,H+.0016),(-1.10,-.445,H+.0016),(-1.10,.035,H+.0016),(-X+.02,.035,H+.0016)],'ds')
    for x,y in((-1.10,.035),(-1.10,-.445)):b.box(x-.012,x+.012,y-.012,y+.012,H,H+.014,'wh','b')
    # black disc and six sided flat pyramid
    b.lathe([(.75,H),(.75,.418),(.744,.427),(0,.427)],'bd',60);hx=lambda r,z:[(r*math.sin(rad(60*k)),-r*math.cos(rad(60*k)),z) for k in range(6)];A0,A1=hx(.700,.427),hx(.700,.440);B1=[(x*.19,y*.12 if abs(y)>.2 else y*.12,.588) for x,y,_ in A1]
    for k in range(6):j=(k+1)%6;b.face([A0[k],A0[j],A1[j],A1[k]],'bd');b.face([A1[k],A1[j],B1[j],B1[k]],'bp'+'ab'[k%2])
    b.fill(B1,'bpa');PARTS.append(Hard(b,dict(gs='85867e',gt='a19e92',jt='4e4e49',ds='666f78',wh='cfccc2',bd='232322',bpa='29292a',bpb='333233'),.32))
    # the text plate let into the west face, facing the path
    q=B('text');q.push(Matrix.Translation((-X,-.205,0))@Matrix.Rotation(rad(-90),4,'Z'));q.box(-.240,.240,-.006,.02,.002,H-.002,'pl','b');g=np.random.default_rng(7)
    for i,n in enumerate(ROWS):
        h=.0135 if i==0 else .0092;st=.0168 if i==0 else .0112;z=H-.030-(.012 if i else 0)-.0205*i;x0=-st*n/2 if i==0 else .222-st*n if i>8 else -.222
        for k in range(n):
            if g.random()<.06:continue
            x=x0+k*st;a=g.integers(0,3);u,v=h*.42,h*.5
            if a!=1:b0=z+v*g.uniform(-.2,.8);q.face([(x-u,-.0072,b0-.0008),(x+u,-.0072,b0-.0008),(x+u,-.0072,b0+.0008),(x-u,-.0072,b0+.0008)],'tx')
            if a!=0:c0=x+u*g.uniform(-.5,.5);q.face([(c0-.0008,-.0072,z-v),(c0+.0008,-.0072,z-v),(c0+.0008,-.0072,z+v),(c0-.0008,-.0072,z+v)],'tx')
    q.pop();T_=Hard(q,dict(pl='a59b84',tx='4a463c'),.12);print('  text',len(T_.tris()[0]));PARTS.append(T_)
def trim(M,n_):
    """cut the closing caps and their rounded rims off, so that two pieces meet without a visible ring"""
    k=np.ones(len(M.P),bool)
    if n_ in(2,3):c,r=BALLS[n_-2];k&=ln(M.P-np.asarray(c))<r
    elif n_==0:
        for c,r in BALLS:k&=ln(M.P-np.asarray(c))>r-.016
    j=np.cumsum(k)-1;F=M.F[k[M.F].all(1)];Q=Mesh(M.P[k],j[F]);Q.C=M.C[k]
    if hasattr(M,'keep') and M.keep is not None:Q.keep=M.keep[k]
    return Q
def cutouts(f,lo,hi,h,balls_,h2=.0028):
    def m(P):
        d=f(P)
        for c,r in balls_:
            if not far(P,c,r+.05):d=np.maximum(d,r-.045-ln(P-A(*c)))
        return d
    o=[sculpt(m,lo,hi,h)]
    for c,r in balls_:c=np.asarray(c,float);o.append(sculpt(lambda P:np.maximum(f(P),ln(P-A(*c))-r-.022),c-r-.03,c+r+.03,h2))
    return o
def finish(M,n_):
    P=M.P;z=P[:,2];skin=n_ in(1,2,3,4,5);q0=np.zeros(len(P))
    for c_,r_ in BALLS:q0=np.maximum(q0,1-sst(r_-.015,r_+.05,ln(P-np.asarray(c_)))) if n_==0 else q0
    P0=M.P.copy();clay(M,33,.0014 if n_==0 else .0,.045);pits(M,35,420,.009,.0025) if n_==0 else None;M.P=P0+(M.P-P0)*(1-q0)[:,None];M.dirty();M.paint('43917d',cav=.8,edge=.30,var=.16,dark=GREEN['dark'],cs=(.006,.02),streak=.25,seed=1);P=M.P;z=P[:,2]
    sl,fo=sleeve(P,True);isl=np.exp(-np.clip(np.abs(sl)-.030,0,1)*80)*(cuffcut(P)<.01);isk=np.exp(-np.clip(np.abs(cloth_leg(P))-.020,0,1)*80)*(z<5.46)*(z>hemf(P)-.012)*(1-isl)
    g=np.where(isl>isk,folds(P,fo/.032,11),skirt_g(P));st_=np.where(isl>isk,1.,np.interp(z,[4.8,5.0,5.2,5.45],[1,.80,.60,.40]));k=np.maximum(isl,isk)*st_
    M.tone('10291f',k*np.clip(.90-3.4*g,0,.88));M.tone('b4f0d6',k*np.clip(2.1*(g-.27),0,.92));bare=1-np.maximum(isl,isk*st_)
    n=Noise(8,.13)(P)*.6+Noise(9,.04)(P)*.5;M.tone('a4e8cd',bare*np.clip(.66+.80*n,.05,.95));M.tone('3f8f96',np.clip(Noise(41,(.05,.05,.28))(P)-.25,0,1)*.55*(1-.8*k));M.tone('6d5a3c',np.clip(Noise(61,(.10,.10,.12))(P)*.7+Noise(62,.03)(P)*.5-.55,0,1)*.50*(1-.7*k)*(z>4.9))
    M.tone('173a2f',np.clip(-M.N[:,2]*1.1-.15,0,.75)*(1-.45*(n_==1)));M.tone('0a1713',np.clip((hemf(P)+.012-z)/.02,0,1)*(M.N[:,2]<-.45)*(z>4.33)*.85)
    if n_==1:h=np.clip(-hair(P)/.004+1.2,0,1);q=hframe(P,HC,RH,HS);c=np.clip(1-np.abs(Noise(5,(17,17,17))(q)*.75+Noise(6,(9,9,9))(q)*.35)*1.9,0,1);M.tone('1d4034',h*np.clip(1.15-1.5*c,0,.90))
    if n_==1:M.keep=np.clip(.10+.7*np.exp(-np.maximum(ears(P),0)*160)+.25*np.exp(-(ln(q-A(0,96,-55))/45)**2),0,1)
    if n_ in(4,5):M.tone('58b0a2',np.clip(.45+.5*n,0,.75))
    if n_==0:
        sm=np.zeros(len(P))
        for c_,r_ in BALLS:sm=np.maximum(sm,np.exp(-np.abs(ln(P-np.asarray(c_))-r_+.005)*70))
        M.keep=np.clip(.12+.30*np.maximum(isl,isk)+.45*sm+.40*(1-np.maximum(isl,isk))*sst(5.42,5.50,z)*(z<5.80),0,1)
    Q=trim(M,n_)
    if n_==0:FB[:]=[len(Q.P),fb]
    PARTS.append(quota(Q,(17100,3000,950,950,1100,1000)[n_]))
if __name__=='__main__':
    only=[a for a in sys.argv if a.startswith('only=')];only=only[0][5:].split(',') if only else None;go=lambda k:only is None or k in only
    if go('fig'):
        hd=lambda e,w,t=.11:np.asarray(w)+unit(np.asarray(w)-np.asarray(e))*t
        BALLS=[(hd(J['er'],J['wr'],.095),.125),(hd(J['el'],J['wl'],.095),.125)]
        body,h1,h2=cutouts(fig,(-1.0,-.42,4.25),(1.02,.98,6.62),.0052,BALLS)
        head_=sculpt(headf,HC-.19,HC+.19,.0028);l1=sculpt(legR,(-.18,-.22,3.94),(.02,-.03,4.62),.0028);l2=sculpt(legL,(.04,-.22,4.14),(.34,.03,4.80),.0028)
        FOLD=0.;fb=sculpt(fig,(-1.0,-.42,4.25),(1.02,.98,6.62),.012);FOLD=1.
        for n_,M in enumerate((body,head_,h1,h2,l1,l2)):finish(M,n_)
    if go('wings'):wings()
    if go('sword'):sword()
    if go('snake'):snake()
    if go('base'):base()
    save('mon_angel',PARTS,near_(PARTS),FAR,ao=.55,ao_r=.25)
