"""行健 (李象群), bronze runner on a pale round pillar before the west stand of the east sports ground. Joints and both cameras solved together from ref/street/mp031 (her left side, from below; rms 2.6 px of 800) and
ref/street/mp030 (front; 1.9 px); FRONT = -y = the way she runs. Left knee up with the shin folded back, right leg pushing off on the toes, right fist forward, left fist swung back, head thrown back, thin tail of hair lying on the left shoulder.
Marks on the skin (torn seam, slash at the hip, hollow of the groin, scabs) are drawn in photo pixels and cast through the solved camera: s31()."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_anatomy import *
K=1.35;PR=.355*K;PH=1.60;PL=.15;ZT=PL+PH;CY=.127;RD=PR-.043;HD=.11   # scale of the figure, pillar radius and height, plinth; radius and height of the dark top disc; the pillar axis is the origin
X=lambda x,y,z:np.array([x*K,(y-CY)*K,z*K+ZT])
D=lambda *v:unit(np.array(v,float))
CAM={31:((4.073,-1.680,1.220),4.361,.345,.720,.017,452,800),30:((1.270,-13.807,.092),3.196,.195,.376,.029,800,472)}   # position, yaw, pitch, ln(focal/long side), roll, picture size
def ray(cam,px,py):
    c,yw,pt,lf,ro,W,H=CAM[cam];d=np.array([math.sin(yw)*math.cos(pt),-math.cos(yw)*math.cos(pt),math.sin(pt)]);r=unit(np.cross(d,[0,0,1]));u=np.cross(r,d);r,u=r*math.cos(ro)+u*math.sin(ro),u*math.cos(ro)-r*math.sin(ro);f=math.exp(lf)*max(W,H);return np.array(c),unit(d+r*(px-W/2)/f-u*(py-H/2)/f)
def by(cam,px,py,p):c,d=ray(cam,px,py);return c+d*((np.asarray(p)-c)@d)      # point on the pixel's ray nearest to p
J=dict(nk=X(-.030,-.052,1.352),sl=X(.108,.030,1.318),sr=X(-.190,-.012,1.308),el=X(.132,.277,1.250),wl=X(.217,.255,1.030),er=X(-.285,-.096,1.066),wr=X(-.233,-.303,1.154),
 pl=X(.056,.044,.840),pr=X(-.105,.044,.838),kl=X(.125,-.224,.577),al=X(.073,.165,.660),kr=X(-.039,.068,.418),ar=X(-.022,.368,.157),tf=(.30,-.95,.02),pf=(.12,-.99,.02),kfr=(0,-.90,-.45),pall=(-1,0,-.2),palr=(.9,.1,.3))
S=.955*K;hc=np.array([-.126,-.266,3.750]);HS=1.13;HR=Rz(4)@Rx(-24)@Ry(-13)
class Run(Body):   # arms swung back: no web of muscle between shoulder blade and upper arm (mp031 shows a free armpit)
    def field(b,P):
        s=b.s;d=b.torso(P) if not far(P,(b.tm+b.pm)/2,.62*s) else low(P,(b.tm+b.pm)/2,.50*s)
        for c,sg in(('l',1),('r',-1)):
            u,f=b.seg['U'+c],b.seg['F'+c];h,g=b.seg['H'+c],b.seg['S'+c]
            if not far(P,(b.tm+u.a)/2,np.linalg.norm(b.tm-u.a)/2+.18*s):d=smin(d,un([limb(P,b.tw(sg*.075,-.015,.0),u.a,(.046*s,.044*s)),limb(P,b.tw(sg*.095,.050,-.070),u.w(-.012,.006,.05),(.036*s,.024*s))],.030*s),.030*s)
            if not far(P,(u.a+f.b)/2,max(np.linalg.norm(u.a-f.b)/2,.24*s)+.16*s):d=smin(d,smin(b.upper(P,c),b.fore(P,c),.022*s),.024*s)
            if not far(P,h.c,(h.L/2+.17)*s):d=smin(d,b.thigh(P,c),.034*s)
            if not far(P,g.c,(g.L/2+.13)*s):d=smin(d,b.shin(P,c),.022*s)
            if c=='r' and not far(P,h.b,.32*s):d=smin(d,chain(P,[h.w(0,.012,h.L-.16),h.w(0,.004,h.L-.02),g.w(0,.004,.14)],[.056*s,.050*s,.044*s],.03*s),.05*s)     # one flowing curve over the knee
        return d
B1=Run(J,S,fem=.62,m=.35,k=.022,arm=.74,leg=.87,waist=1.12,gx=.98,gy=.76)
def warp(q):
    q=q.copy();x,w,z=q.T;f=w>40;x=x/(.93-.05*np.exp(-((z+90)/26)**2));w=w+3*np.exp(-((z-16)/9)**2)*f+9*np.exp(-((z+30)/17)**2)*np.exp(-(x/17)**2)*f;q[:,0]=x;q[:,1]=w+2*np.exp(-((z+66)/12)**2)*np.exp(-(x/22)**2)*f;return q     # narrower jaw, softer brow, small nose, fuller lips
hd=head(hc,HR,HS,warp)
hl=lambda x,w:np.where(w>30,56-12*(np.abs(x)/62)**2,np.interp(w,(-100,-60,-18,8,30),(-50,-44,-4,34,46)))   # hairline
hw=lambda x,w,z:hc+HR@(np.array([x,-w,z],float)/1000*HS)
fa=J['wr']-J['er'];fb=J['wl']-J['el'];hs=.64*K
hR=hand(J['wr'],unit(fa)+(.0,-.05,.22),(.93,.05,.2),'R',hs,curl=((78,92,60),(82,95,62),(84,95,62),(82,95,60)),spread=.1,thumb=48);palm=[(J['wr'],unit(fa)+(.0,-.05,.22),(.93,.05,.2)),(J['wl'],unit(fb)+(.12,-.10,0),(-.9,.33,0))];hL=hand(J['wl'],unit(fb)+(.12,-.10,0),(-.9,.33,0),'L',hs*1.13,curl=((80,95,62),(84,98,62),(86,98,62),(84,98,62)),spread=.1,thumb=50)
def slim(f,o,t,k):   # the same foot, narrower across its long axis
    t=A(*unit(t));o=A(*o)
    def g(P):q=P-o;a=(q@t)[:,None]*t;return f((o+a+(q-a)/k).astype(np.float32))*k
    return g
uR=(.05,-1,.18);dR=(.02,-.20,-1);uL=(.05,-.70,-.66);fR=slim(foot(J['ar'],dR,uR,(-1,0,0),.95*K,bend=52),J['ar'],dR,.66);tL=(.10,.64,-.76);fL=slim(foot(J['al'],tL,uL,(1,.1,-.2),.84*K,bend=-6,grip=.4),J['al'],tL,.68)
def blunt(P,a,t,u,s,z=-.058,y0=.125,y1=.172):   # toes joined to one blunt pad
    f=unit(t);u=np.asarray(u,float);u=unit(u-f*(u@f));o=np.asarray(a,float);return limb(P,o+(f*y0+u*z)*s,o+(f*y1+u*(z-.002))*s,(.0225*s,.0165*s),flat=(np.cross(f,u),.52))
n0=B1.tw(0,-.020,.010);n1=hc+HR@np.array([0,.022,-.050])*HS
NP=by(31,226,117,hw(-0,-95,-30));T1=by(31,238,124,(NP+J['sl'])/2);T2=by(31,251,121,J['sl']+(-.03,-.01,.07));T3=by(31,268,120,J['sl']+(.02,.02,.07));T4=by(31,273,123,J['sl']+(.03,.03,.06))
def fig(P):
    d=B1.field(P)
    if not far(P,(n0+n1)/2,.32*K):
        d=smin(d,limb(P,n0,n1,(.064*S,.054*HS)),.045);d=smin(d,limb(P,hw(0,-60,-40),B1.tw(0,-.065,-.01),(.040*HS,.045*S)),.04)
        for c,g in(('sl',1),('sr',-1)):d=smin(d,limb(P,B1.tw(g*.012,.030,.030),J[c]-(g*.030,.012,-.022),(.040*S,.036*S)),.035)      # top edge of the chest hides the foot of the neck
        h=hd(P);q=hframe(P,hc,HR,HS);m=sst(-3,3,q[:,2]-hl(q[:,0],q[:,1]));d=smin(d,h-.006*HS*m,.014)
    if not far(P,T2,.25):
        d=smin(d,chain(P,[hw(0,-88,-22),NP,T1,T2,T3,T4],[.020,.013,.0085,.0135,.0160,.0125],.01),.010)
    for w,al,pa in palm:
        if not far(P,w,.25):al=unit(al);pa=np.asarray(pa,float);pa=unit(pa-al*(pa@al));d=smin(d,ell(P,w+(al*.078+pa*.026)*hs,(.030*hs,)*3),.012)     # closed fist, no hole
    for h,k in((hL,.014),(hR,.014),(fL,.018),(fR,.018)):d=smin(d,h(P),k)
    if not far(P,J['al'],.4):d=smin(d,blunt(P,J['al'],tL,uL,.72*K),.012)
    return d
Z0=0.
def s31(M,pts,n=None,jit=0,seed=1,crop=(164,140,4.4),cam=31):
    """a line drawn in the enlarged crop of the photo -> points on the bronze"""
    p=np.array(pts,float)
    if n:
        p=spline(p,n)
        if jit:p=p+np.random.default_rng(seed).normal(size=p.shape)*jit
    o=[]
    for a,b in p:
        c,d=ray(cam,crop[0]+a/crop[2],crop[1]+b/crop[2]);c=c+(0,0,Z0);h=M.tree().ray_cast(V(c),V(d))
        if h[0] is not None:o.append(tuple(h[0]))
    o=np.array(o).reshape(-1,3)
    if len(o)>2:   # leave out jumps to another limb
        j=np.linalg.norm(np.diff(o,axis=0),axis=1);k=np.where(j>max(.05,6*np.median(j)))[0];o=o[:k[0]+1] if len(k) else o
    return o
def st(M,pts,w,d,k='groove',n=24,jit=0,seed=1,**a):
    p=s31(M,pts,n,jit,seed)
    if len(p)>3:M.stroke(p,w,d,k,**a)
    return p
def nearl(M,p,r):
    k=KDTree(len(p));[k.insert(q,i) for i,q in enumerate(p)];k.balance();return np.clip(1-np.array([k.find(q)[2] for q in M.P])/r,0,1)
SIDE=1
SEAM=[(212,150),(232,215),(244,290),(285,340),(318,382),(346,404),(322,440),(330,500),(302,550),(312,600),(346,632),(326,664),(374,690),(418,735)]
def skin(M,calm):
    """big hollows, torn seam, slash and scabs"""
    st(M,[(300,770),(240,840),(170,920)],.060,.013,taper=(.35,.35));st(M,[(180,250),(215,380),(230,500),(240,620)],.050,.013,taper=(.3,.3))            # groin, belly in front of the seam falls back
    st(M,[(108,985),(180,925),(290,880),(385,845)],[.004,.008,.005,.010,.005],[.002,.004,.003,.008,.004],'cut',jit=2);st(M,[(130,655),(142,715),(153,775)],.0075,.014,'cut')     # folds of the groin, slit of the belly
    p=s31(M,SEAM,60,2.5,3);M.stroke(p,[.040,.055,.060,.050,.045],[.006,.015,.019,.017,.011],'step',taper=(.1,.1),side=SIDE)      # the lit flank stands proud of the belly with a sharp torn edge
    a=st(M,[(x-5,y+2) for x,y in SEAM],[.005,.009,.004,.010,.007,.012,.004,.009,.004,.012,.010,.013,.011,.005],[.003,.008,.002,.009,.007,.013,.003,.009,.002,.011,.010,.014,.013,.004],n=60,jit=3.5,seed=3,taper=(.06,.06))
    for i,(x,y,w) in enumerate(((330,392,26),(341,505,16),(296,575,20),(326,634,28),(352,664,20),(250,296,16),(300,352,14))):st(M,[(x-w,y+w*.35),(x-w*.2,y-w*.25),(x+w*.8,y-w*.1),(x+w*.9,y+w*.7)],[.006,.009,.006],(.012 if i%2 else .009),'ridge',n=12,jit=1.2,seed=i);st(M,[(x-w*.7,y+w*.8),(x+w*.1,y+w*.35),(x+w*.6,y+w*1.0)],[.006,.010,.006],.011,'cut',n=10,jit=1.2,seed=i+9)
    b=st(M,[(246,938),(285,965),(322,1005),(362,1058)],[.007,.012,.011,.006],[.010,.024,.022,.008],'cut',taper=(.1,.1));st(M,[(256,925),(300,955),(338,995),(376,1048)],.012,.007,'ridge')     # open slash at the hip crease
    c=st(M,[(858,150),(890,175),(915,215),(945,262),(985,300),(1000,345),(1010,400),(1020,460)],[.016,.020,.009,.013,.007],[.006,.012,.006,.009,.004],n=40,jit=3,seed=8)   # torn hollow of the elbow and forearm
    for i,l in enumerate(([(150,1035),(185,1062),(215,1092)],[(228,1062),(252,1080),(272,1096)],[(395,1040),(420,1075),(440,1100)],[(425,60),(446,110),(442,185)],[(500,130),(580,160),(655,180)],[(470,830),(500,870),(505,930)],[(395,380),(402,470),(396,560)],[(110,360),(118,470),(108,560)],[(190,560),(180,680),(196,800)],[(560,40),(620,70),(655,82)])):st(M,l,[.004,.008,.004],.0055,'cut',jit=1.5,seed=20+i)     # scraper marks and cracks
    e=st(M,[(485,665),(545,715),(602,795)],.010,.004,'ridge')
    R=[p for p in(a,) if len(p)>3];hot=np.maximum.reduce([nearl(M,p,.085) for p in R]) if R else np.zeros(len(M.P))
    return hot
if __name__=='__main__':
    M=sculpt(fig,(-.62,-.95,ZT-.03),(.56,.70,ZT+1.70*K),.0052)
    z0=M.P[:,2].min();print('lowest point',round(z0-ZT,3));Z0=dz=ZT-.012-z0;M.P[:,2]+=dz;M.dirty();U=np.array([0,0,dz])
    q=hframe(M.P-U,hc,HR,HS);dh=np.linalg.norm(M.P-U-hc,axis=1);inh=dh<.165*HS;hair=(sst(-2,4,q[:,2]-hl(q[:,0],q[:,1]))*inh);hair=np.maximum(hair,nearl(M,np.array([NP,T1,T2,T3,T4])+U,.05)>.3)
    ex=np.minimum.reduce([np.linalg.norm(M.P-U-J[c],axis=1)/(.13*K) for c in('wl','wr','al','ar')]);nh=np.minimum(dh/(.15*HS),ex);m=sst(.9,1.3,nh);body=sst(.95,1.15,dh/(.15*HS))
    tb=B1.tw(0,.08,-.08)+U;M.smooth(14,m);ee=hw(74,-8,-12)+U;M.smooth(40,sst(.19,.12,np.linalg.norm(M.P-U-J['kr'],axis=1)));M.smooth(60,sst(.075,.045,np.linalg.norm(M.P-ee,axis=1)));hot=skin(M,m)
    clay(M,3,.0014,.16);clay(M,11,.0006,.05);n=Noise(61,(.034,.034,.12))(M.P)+.5*Noise(62,.028)(M.P);M.disp(.0011*n*(.15+.85*m))                                # patted clay, vertical drag marks
    # scabs: crusts with a crisp border, in patches, never even
    pm=np.clip(Noise(41,.34)(M.P)*.8-.32+hot*.35+hair*1.0-1.5*(inh*(1-hair)),0,1);s=Noise(43,(.045,.045,.075))(M.P)+.55*Noise(44,.020)(M.P);cr=sst(.55,.80,s)*pm;ho=sst(.75,1.15,-s)*pm;M.disp(.0022*cr-.0038*ho)
    cl=(nearl(M,s31(M,[(246,938),(285,965),(322,1005),(362,1058)]),.07)==0)&(np.linalg.norm(M.P-U-J['kr'],axis=1)>.14);pits(M,5,110,.010,.005,(m>.9)&(pm>.25)&cl);pits(M,8,9,.018,.004,(m>.9)&cl)
    nf=HR@np.array([0,-1.,0]);H=lambda *p:[hw(x,120,z)+U for x,z in p]
    def fc(p,w,d,k='groove'):
        c=M.cast(spline(p,24),nf);c=c[np.linalg.norm(c-U-hc,axis=1)<.2] if len(c) else c
        if len(c)>4:M.stroke(c,w*K/1.4,d*K/1.4,k)
    for g in(-1,1):fc(H((g*14,-2),(g*22,5),(g*33,6),(g*45,-2)),.006,.003);fc(H((g*13,15),(g*28,21),(g*47,15)),.008,.003,'ridge')
    for g in(-1,1):fc(H((g*15,-1),(g*29,0),(g*43,-3)),.013,.006)
    fc(H((-22,-67),(0,-65),(22,-67)),.007,.008,'cut')
    crop=(145,60,7.5);p=s31(M,[(352,75),(345,110),(355,150),(395,180),(440,205),(500,240)],24,3,2,crop)                                                   # dark curl of the hairline at the temple
    TM=p
    if len(p)>3:M.stroke(p,[.018,.013,.006],[.014,.012,.005])
    ea=s31(M,[(412,300),(445,268),(475,240)],12,0,1,crop)
    EA=ea
    if len(ea)>3:M.stroke(ea,.009,.010)
    p=s31(M,[(545,395),(562,430),(600,470)],12,2,1,crop)
    if len(p)>3:M.stroke(p,.007,.007,'cut')
    # ------------------------------------------------ colour: ochre and olive bronze, near-black hollows
    M.paint('776738',top=('8f8458',.25),cav=.95,edge=.45,var=.13,streak=.40,dark='17110c',seed=4,cs=(.009,.026))
    a=Noise(31,(.20,.20,.34))(M.P)+.4*Noise(32,.05)(M.P);M.tone('58603c',np.clip(a-.20,0,1)*.70);a=Noise(33,(.13,.13,.2))(M.P)+.5*Noise(34,.035)(M.P);M.tone('4c3324',np.clip(a-.40,0,1)*.75)
    a=Noise(35,(.05,.05,.12))(M.P)+.8*Noise(36,.018)(M.P);M.tone('241b12',np.clip(a-1.15,0,1)*.7*(1-.8*(inh*(1-hair))));M.tone('17110c',np.clip(ho*1.2,0,1)*.75);M.tone('9a8450',cr*.25);M.tone('4a3626',hair*.45*(.5+.5*sst(-.6,.6,s)))
    bl=s31(M,[(235,330),(235,450),(245,600),(290,720),(330,790),(230,860)],30);k=nearl(M,bl,.12);M.tone('2c2015',np.clip(k*1.5*(.6+.4*Noise(38,(.03,.03,.10))(M.P)),0,1)*.55)      # stained hollow in front of the seam
    for l_,w_ in((TM,.028),(EA,.014)):
        if len(l_)>3:M.tone('17110c',nearl(M,l_,w_)**.7*.85)
    fq=lambda x,z,rx,rz:np.exp(-((np.abs(q[:,0])-x)/rx)**2-((q[:,2]-z)/rz)**2)*(q[:,1]>40)*inh;M.tone('2a2016',np.clip(fq(29,0,17,8)*.75+fq(0,-67,21,4)*.8+fq(0,-46,14,6)*.6,0,1))     # shadowed eyes, mouth, under the nose
    M.C=M.lap(M.C,2)     # no colour speckle finer than the light mesh can hold (no M.keep: an even mesh serves the skin best)
    # ------------------------------------------------ pillar: one round shaft, veined lilac-grey stone, smaller bronze-grey disc on top
    zt=ZT-HD;zj=PL+(zt-PL)*.485;zf=PL+(zt-PL)*.80;g=np.random.default_rng(9)
    def pil(b,seg,rows):
        b.box(-.90,.90,-.90,.90,0,PL-.006,'step','b');b.box(-.894,.894,-.894,.894,PL-.006,PL,'step','b');pr=[(PR,PL)]
        if rows:
            zz=[PL];zs=PL
            while zs<zt-.05:zs+=g.uniform(.021,.036);zz.append(zs)
            for z in zz[1:]:
                if abs(z-zj)>.010 and abs(z-zf)>.010 and z<zt-.02:pr.append((PR,z))
            pr+=[(PR,zj-.005),(PR-.007,zj-.002),(PR-.007,zj+.002),(PR,zj+.005),(PR,zf-.003),(PR-.003,zf),(PR,zf+.003),(PR,zt-.005)];pr=sorted(pr,key=lambda p:p[1]);b.lathe(pr+[(PR-.005,zt)],'stone',seg,smooth=False);b.lathe([(PR-.005,zt),(RD-.004,zt)],'stone',seg,smooth=False);b.lathe([(RD,zt),(RD,ZT-.006),(RD-.006,ZT),(0,ZT)],'disc',seg,smooth=False)
            for ch,a in(('行',-12),('健',12)):
                with b.at(0,0,0,a):text(b,ch,0,ZT-.36,.112,'let','kai',-(PR+.0035))
        else:b.lathe([(PR,PL),(PR,zt),(0,zt)],'stone',seg,smooth=False);b.lathe([(RD,zt),(RD,ZT),(0,ZT)],'disc',seg,smooth=False)
        return b
    class Two(Hard):   # after the near level is taken, the far level gets its own simple shaft
        def tris(s):r=super().tris();s.b=farb;return r
    farb=pil(B('xf'),22,0);nb=pil(B('xj'),48,1)
    save('mon_xingjian',[M,Two(nb,{'stone':'b8b4b3','step':'9c9a94','disc':'59605a','let':'d9d5cd'},.14)],42700,1250,ao=.5,ao_r=.35)
    f=DIR+'mon_xingjian'+('_draft' if DRAFT else '')+'.npz';z=dict(np.load(f));N1,N2=Noise(71,(3.,3.,.15)),Noise(72,(2.2,2.2,.055))   # round shading and veins of the stone
    for l in'10':
        P,N,C=(z[k+l] for k in'PNC');r=np.hypot(P[:,0],P[:,1]);sh=(P[:,2]<zt+1e-3)&(P[:,2]>PL-1e-3)&(np.abs(r-PR)<.012)&(np.abs(N[:,2])<.5);di=(P[:,2]<=ZT+1e-3)&(P[:,2]>zt-1e-3)&(np.abs(r-RD)<.004)&(np.abs(N[:,2])<.5)
        for k in(sh,di):N[k]=np.c_[P[k,:2]/r[k,None],0*r[k]]
        k=sh&(r<PR+.002);a=N1(P[k])*.45+N2(P[k])*.85;zz=P[k,2];pk=np.exp(-((zz-(zt-.40))/.13)**2)*.7+np.clip(N1(P[k]+5),0,1)*.35;lt=np.exp(-((zz-(zj+.09))/.07)**2);c=C[k]*(1+.17*a)[:,None];pk=np.clip(pk*(.6+.4*N2(P[k]+3)),0,1)[:,None]
        c=c*(1-pk)+c*np.array([.88,.72,.68])*pk;c*=(1+.12*lt)[:,None];jo=(np.abs(zz-zj)<.0045)|((r[k]<PR-.002)&(np.abs(zz-zf)<.004));c[jo]*=.28;C[k]=c
        k=P[:,2]>zt+1e-3;k&=np.abs(r)<=RD+.002;k&=P[:,2]<=ZT+1e-3;k&=(di|(np.abs(P[:,2]-ZT)<1e-3));w=np.clip(Noise(75,(.16,.16,.5))(P[k])*.6+.4,0,1)[:,None];C[k]=C[k]*(1-.45*w)+C[k]*np.array([.75,.55,.40])*.45*w
        z['N'+l],z['C'+l]=N.astype('f4'),np.clip(C,0,1).astype('f4')
    np.savez_compressed(f,**z);print('tris',len(z['F1']),len(z['F0']))
