"""Figures 1 梁啟超 and 2 趙元任 of mon_tutors, second round: heads built from scratch in millimetres read off the photo, clothes as flat clay slabs with broken creases.
blender -b -P blender/sc_tutors_a.py -- 1|2 [head]  -> data/sculpt/mon_tutors_t1.npz / _t2.npz (head: only the head, quick look, as mon_tutors_h1/h2). Merge: sc_tutors.py -- merge"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit as SK
import sc_tutors as TU
from sc_tutors import Fig,K,F1,F2,PZ,ip,JT,DT
F_=np.float32
def chips(P,cell,slope,seed=0):
    """broken clay: every cell of a Voronoi pattern is one flat tilted break (sc_tutors.chips, but only the 8 nearest cells)"""
    Q=(P/A(*cell)).astype(F_);G=np.floor(Q-.5).astype(np.int64);best=np.full(len(P),9e9,F_);o=np.zeros(len(P),F_)
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):
                g=G+[i,j,k];h=(g[:,0]*73856093^g[:,1]*19349663^g[:,2]*83492791^seed*7919)&4095;v=(Q-(g+.5+(JT[h]-.5)*.7)).astype(F_);l=np.einsum('ij,ij->i',v,v);m=l<best;best=np.where(m,l,best);o=np.where(m,np.einsum('ij,ij->i',v,DT[h]),o)
    return o*slope
def poly2z(u,v,z,zs,polys):
    """signed distance to a polygon whose corners move with z (every level the same number of corners)"""
    o=np.argsort(zs);zs=np.array(zs,F_)[o];Q=np.array(polys,F_)[o];n=Q.shape[1];X=[np.interp(z,zs,Q[:,i,0]).astype(F_) for i in range(n)];Y=[np.interp(z,zs,Q[:,i,1]).astype(F_) for i in range(n)];d=np.full(len(u),1e9,F_);s=np.ones(len(u),F_)
    for i in range(n):
        ax,ay,bx,by=X[i],Y[i],X[(i+1)%n],Y[(i+1)%n];ex,ey=bx-ax,by-ay;wx,wy=u-ax,v-ay;t=np.clip((wx*ex+wy*ey)/np.maximum(ex*ex+ey*ey,1e-9),0,1);d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2);c1,c2,c3=v>=ay,v<by,ex*wy>ey*wx;s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return np.sqrt(d)*s
# ------------------------------------------------------------------ head. q in mm: x own left, w forward, z up from the pupils, origin on the skull axis
def face(q,p):
    x,w,z=q.T;ax=np.abs(x);S=lambda f,k:None;e2=(-1,1);m=np.stack([ax,w,z],1)          # m: mirrored half
    top,ch,mo,nb=p['top'],p['chin'],p['mouth'],p['nb'];sk,ck=p['sk'],p['ck'];eh=A(p['ex'],p.get('ew',69.5),0)
    d=ell(q,(0,-10,top-80),(sk,100,80));d=smin(d,ell(q,(0,24,40),(sk-6,p.get('fo',65),50)),20);d=smin(d,ell(q,(0,14,-26),(ck,64,78)),22);d=smin(d,ell(q,(0,54,(nb+mo)/2-4),(35,35,33)),16)
    d=smin(d,limb(m,(p['jw'],0,mo+12),(p['chw']*.62,62,ch+14),(15,12)),18);d=smin(d,ell(q,(0,68,ch+15),(p['chw'],19,15)),13)
    d=smin(d,ell(m,(p['zy']-1,49,-30),(18,21,11)),18);d=smin(d,limb(m,(p['zy']+3,48,-25),(ck+1,0,-10),(8,6)),11)
    d=smin(d,limb(q,(0,-22,-50),(0,-40,-230),(p['nk'],p['nk']+3)),16)
    d=smax(d,-ell(m,(sk+15,42,24),(17,30,24)),14);d=smax(d,-ell(m,(ck+9,55,mo+6),(p.get('hol',18),27,24)),14)       # temples, cheeks
    for c_,r_,k_ in p.get('pads',()):d=smin(d,ell(m,c_,r_),k_)          # full cheeks
    b=p['brow'];d=smin(d,un([limb(m,a,c_,r) for a,c_,r in(((7,84,b[0]-6),(28,86,b[1]-4),(7.5,8)),((28,86,b[1]-4),(54,66,b[2]-4),(8,6)))],5),9)
    d=smax(d,-ell(m,(eh[0]+1,99,0),(20,17,12.5)),7);d=smax(d,-ell(m,(17,92,3),(6,12,11)),7)
    # nose
    nt=nb+p.get('tip',8);bw=p.get('nw',7.5);d=smin(d,un([limb(q,(0,83,9),(0,95,-14),(bw*.80,bw*.95)),limb(q,(0,95,-14),(0,106,nt+2),(bw*.95,bw*1.12))],4),6);d=smin(d,ell(q,(0,105,nt),(10.5,10,8.5)),4);d=smin(d,ell(m,(p.get('al',14),95,nb+7),(7.2,11,7.6)),3.2);d=smax(d,-ell(m,(7.4,102,nb-.5),(4.4,6.8,3.8)),1.6);d=smax(d,-ell(m,(23,96,nb+9),(3.4,9,9)),4.5)
    if 'und' in p:d=smin(d,ell(m,(eh[0]+1,59,-17),(23,19,9)),9)          # lower lid runs flat into the cheek
    if 'fst' in p:d=d+(w>20)*2.6*sst(89,79,z)*sst(42,72,z)          # break between dome and forehead
    # eyes: lids are a shell on the eyeball, cut open to an almond; the ball stands inside
    r=ln(m-eh);d=smin(d,smax(r-18.0,60-w,2),4.5);u=(ax-eh[0])/17.5;hu,hl=p.get('eye',(5.4,4.6));t=p.get('cant',1.)*u;zu=t+hu*(1-np.clip(np.abs(u+.12),0,1.4)**2.3);zl=t-hl*(1-np.clip(np.abs(u-.10),0,1.4)**2.2);al=np.maximum(z-zu,zl-z)
    fr=w>55;d=d+np.where(fr,-1.5*np.exp(-((z-zu-2.3)/1.7)**2)*sst(1.35,.9,np.abs(u))+1.7*np.exp(-((z-zu-6.6)/1.5)**2)*sst(1.5,1.,np.abs(u))+1.2*np.exp(-((z-zl+6.)/1.9)**2)*sst(1.2,.6,np.abs(u)),0)
    d=smax(d,-np.maximum(al,62-w),.8);gz=A(*p.get('gaze',(0,1,-.02)));rho=ln(np.cross(m-eh,unit(gz).astype(F_)));ball=r-14.9+p.get('inc',1.)*np.where(w>75,1.5*sst(4.2,2.8,rho)+.7*np.exp(-((rho-7.4)/.8)**2),0);d=np.minimum(d,np.where(fr,ball,9e9))
    # mouth
    mw=p['mw'];cn=p.get('corner',-1.5);v=np.clip(ax/mw,0,1.3);ml=mo+cn*v**2.2;wl=lambda f:f-13*v**2
    d=smin(d,ell(np.stack([ax,w+13*v**2,z-cn*v**2],1),(8,p.get('lw',85)-p.get('ul',0),mo+3.9),(mw*.72,10,4.6*p.get('lh',1))),3);d=smin(d,ell(np.stack([ax,w+13*v**2,z-cn*v**2],1),(0,p.get('lw',85)-.5,mo-5.4),(mw*.74,9.5,(5.6-p.get('ul',0)*.35)*p.get('lh',1))),3)
    d=d+(w>50)*(p.get('md',2.4)*np.exp(-((z-ml)/1.25)**2)*sst(1.08,.94,ax/mw)+p.get('md',2.4)*.7*np.exp(-((ax-mw-1)/3.2)**2-((z-ml)/3.4)**2)+(2.6-p.get('ul',0)*.4)*np.exp(-((z-mo+15.5)/4.2)**2)*sst(20,8,ax)+p.get('ph',1.)*np.exp(-(ax/2.6)**2)*sst(mo+5,mo+8,z)*sst(nb-1,nb-4,z))
    # folds from the nose wings past the mouth, under the eyes
    for pts,wd,dp in p.get('folds',()):
        P_=spline(pts,14);l=np.full(len(x),9e9,F_);sg=np.zeros(len(x),F_)
        for (a0,a1),(b0,b1) in zip(P_,P_[1:]):
            ex,ey=b0-a0,b1-a1;tt=np.clip(((ax-a0)*ex+(z-a1)*ey)/(ex*ex+ey*ey),0,1);qx,qy=ax-a0-tt*ex,z-a1-tt*ey;l2=qx*qx+qy*qy;k_=l2<l;l[k_]=l2[k_];sg[k_]=(ex*qy-ey*qx)[k_]
        l=np.sqrt(l);d=d+(w>25)*dp*np.where(sg>0,np.exp(-(l/wd)**1.5),np.exp(-(l/(wd*.8))**2))          # soft on one side, sharp on the other
    # forehead lines and frown, own coordinates (not mirrored)
    for pts,wd,dp in p.get('lines',()):
        P_=spline(pts,12);l=np.full(len(x),9e9,F_)
        for (a0,a1),(b0,b1) in zip(P_,P_[1:]):ex,ey=b0-a0,b1-a1;tt=np.clip(((x-a0)*ex+(z-a1)*ey)/(ex*ex+ey*ey),0,1);l=np.minimum(l,(x-a0-tt*ex)**2+(z-a1-tt*ey)**2)
        d=d+(w>45)*dp*np.exp(-l/wd**2)
    # brows: slanting pads of clay with a sharp lower edge
    bt=p.get('bt',7);zb=np.interp(ax,(6,28,56),b);hb=np.interp(ax,(4,10,30,58),(0,bt*.55,bt*.6,.5));d=d-(w>40)*p.get('bd',3.2)*sst(-1,1,hb-np.abs(z-zb))*(1+.22*np.sin(ax*.9+z*.7))*(ax>4)*(ax<59)
    # ears
    zc,hh,so=p['ear'];c_,s_=math.cos(rad(so)),math.sin(rad(so));ey0=A(ck-3,8,zc);v3=m-ey0;v3[:,1]+=.16*v3[:,2]*-1;U=v3[:,0]*s_-v3[:,1]*c_;T=v3[:,0]*c_+v3[:,1]*s_;Z=v3[:,2];wd=np.interp(Z,(-hh,-hh*.55,0,hh*.6,hh),(9,13,19,21,16));d2=(np.sqrt(((U-15)/wd)**2+(Z/hh)**2)-1)*15
    er=smax(d2,np.abs(T-1)-3.,2.);er=smin(er,smax(np.abs(d2+2.6)-2.5,np.abs(T-3.4)-3.4,2)+9*sst(-hh*.45,-hh*.7,Z),1.5);er=smin(er,un([limb(np.stack([U,T,Z],1),(20,4,-hh*.30),(22,4,hh*.25),(2.4,2.4)),limb(np.stack([U,T,Z],1),(22,4,hh*.25),(13,4,hh*.58),(2.2,1.8))],2),2);er=smin(er,ell(np.stack([U,T,Z],1),(1,3,-3),(4,5,6)),2);er=smax(er,-ell(np.stack([U,T,Z],1),(11,7,-4),(8,8,13)),2);er=smin(er,ell(np.stack([U,T,Z],1),(10,2,-hh*.80),(9,4,8)),2)
    d=smin(d,ell(m,(ck-3,0,zc),(8,9,hh*.62)),4);return smin(d,er,2.5)
def strands(q,a,wl,seed=3):
    """combed clay: fine ridges running back and down round the skull"""
    x,w,z=q.T;s=np.sin(np.arctan2(z-10-.45*w,np.abs(x)+8)*75*2*math.pi/wl+Noise(seed,45)(q)*1.1);return a*np.sign(s)*np.abs(s)**.6
def liang_head():
    p=dict(top=122,chin=-125,mouth=-86,nb=-55,sk=77,ck=75,jw=57,chw=29,zy=52,nk=56,ex=40,brow=(25,30,25),bt=7.5,bd=2.8,mw=25,corner=.8,ear=(-35,38,34),ew=65.5,eye=(4.,2.7),cant=.4,inc=.4,und=1,tip=8,nw=10.4,al=14.5,hol=5,lw=80.5,ul=6,lh=.55,md=1.8,gaze=(0,1,-.03),pads=(),fst=1,ph=.4,
      folds=(([(20,-45),(28,-55),(36,-70),(38,-86)],5.5,1.8),([(26,-13),(38,-17),(52,-13)],4,1.4),([(28,-97),(25,-107),(18,-113)],5,.6)),
      lines=(([(-5.5,22),(-6,34),(-5,48)],1.6,1.2),([(5,22),(5.5,34),(5,45)],1.6,1.),([(-62,44),(-40,51),(-12,53),(8,54),(36,50),(58,42)],2.4,2.0),([(-40,80),(0,84),(40,80)],3.,1.4)))
    def f(q):
        d=face(q,p);x,w,z=q.T;ax=np.abs(x);m=np.stack([ax,w,z],1)
        # moustache: two tapering locks, down to the corners of the mouth
        mu=un([limb(m*A(1,1.25,1),(0,115.,-63),(12,111.5,-68),(3.6,4.6)),limb(m*A(1,1.25,1),(4,112.,-70.5),(17,109.,-75.5),(4.8,4.8)),limb(m*A(1,1.25,1),(17,109.,-75.5),(31,98.5,-83.5),(4.8,2.2))],3);mu=mu+1.9*np.abs(np.sin(ax*.42+z*.20))*sst(1,5,ax)+1.2*np.exp(-(ax/2.)**2)-.7;d=np.minimum(d,mu)
        # hair: bald dome, a cap of combed hair on the sides and the back, on his right a flat lock from the crown over the temple
        lim=np.interp(z,(-60,-34,-8,20,60,86,104,118,150),(-60,-34,8,24,32,22,-2,-26,-40))+2*np.sin(z*.23);sh=smax(face_skull(q,p)-7.5-strands(q,.9,9),w-lim,2);sh=smax(sh,-48-z+.35*(-w-20),3);sh=smax(sh,-(smax(np.abs(w-1)-15,z-8,4)),3)*1.
        d=smin(d,sh,2);q2=q*A(1,.36,1);lk=un([limb(q2,a,b,r) for a,b,r in(((-36,-6,115),(-68,-4,100),(3.5,6)),((-68,-4,100),(-89,1,70),(6,10)),((-89,1,70),(-85,2,28),(10.5,4)))],6);lk=lk+1.2*np.abs(np.sin(w*.22+z*.05+x*.02))+.4*np.sin(w*.8+z*.1);d=smin(d,lk,2.5);return d
    return p,f
def face_skull(q,p):
    sk,top=p['sk'],p['top'];return smin(smin(ell(q,(0,-10,top-80),(sk,100,80)),ell(q,(0,24,40),(sk-9,65,50)),20),ell(q,(0,-16,-6),(p['ck']-2,78,62)),20)
def zhao_head():
    p=dict(top=122,chin=-118,mouth=-73,nb=-46,sk=76,ck=76,jw=62,chw=31,zy=53,nk=54,ex=36,brow=(31,33,24),bt=7.5,bd=2.8,mw=27,corner=3.,ear=(-17,34,24),ew=66.5,eye=(4.6,3.2),cant=-.1,inc=.45,und=1,ph=.4,tip=8,nw=9.4,al=16.5,hol=2,lw=83.5,ul=.5,lh=1,md=2.6,gaze=(0,1,-.02),pads=(((43,57,-40),(23,25,19),12),((44,48,-58),(23,24,30),18)),
      folds=(([(20,-36),(31,-45),(41,-60),(42,-76)],5,2.6),([(24,-15),(36,-19),(50,-14)],4,1.6)),
      lines=(([(-4.5,24),(-5,36),(-6,46)],1.9,2.2),([(4.5,24),(5,35),(5,43)],1.9,1.8),([(-46,48),(-20,53),(0,51),(20,53),(46,47)],2.7,2.6),([(-42,58),(-16,63),(2,61),(22,63),(42,58)],2.7,2.6),([(-34,69),(-10,73),(12,72),(34,69)],2.7,2.3)))
    def f(q):
        d=face(q,p);x,w,z=q.T;lim=np.interp(z,(-60,-30,-6,14,40,62,84,100,116,150),(-60,-30,12,26,26,34,48,46,30,20))+3*np.sin(z*.2+x*.12)
        sh=smax(face_skull(q,p)-3.6-2.6*sst(20,90,z)-strands(q,.8,8,5),w-lim,2);sh=smax(sh,-46-z+.35*(-w-20),3);sh=smax(sh,-(smax(np.abs(w-1)-15,z-16,4)),3);return smin(d,sh,2)
    return p,f
def tube(pts,r,n=6,closed=False):
    """mesh of a bent wire, mm"""
    p=np.asarray(pts,float);t=np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];a=np.cross(t,[0,.3,1.]);a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(t,a);h=np.arange(n)*2*math.pi/n;V_=(p[:,None]+r*(np.cos(h)[None,:,None]*a[:,None]+np.sin(h)[None,:,None]*b[:,None])).reshape(-1,3);m=len(p);i=np.arange(m*n).reshape(m,n);j=np.roll(i,-1,1);I=np.roll(i,-1,0) if closed else i[1:];J=np.roll(I,-1,1) if closed else j[1:];i0=i if closed else i[:-1];j0=j if closed else j[:-1]
    F=np.concatenate([np.stack([i0,j0,J],-1).reshape(-1,3),np.stack([i0,J,I],-1).reshape(-1,3)]);return V_,F
def glasses(H,c,R):
    """thin wires laid on the modelled face: every point is dropped on the brow, cheek, temple and only the slow part of its depth is kept"""
    P=[];F=[];o=0;W=lambda q:(np.stack([q[:,0],-q[:,1],q[:,2]],1)*.001)@R.T.astype(float)+c;B_=lambda p:(lambda q:np.stack([q[:,0],-q[:,1],q[:,2]],1)*1000)((p-c)@R.astype(float))
    def put(g):
        nonlocal o
        P.append(g[0]);F.append(g[1]+o);o+=len(g[0])
    t=H.tree();dr=lambda x,z:B_(np.array([tuple(t.ray_cast(V(W(np.array([[x,160.,z]]))[0]),V(-(R.astype(float)@np.array([0,-1.,0]))))[0])]))[0,1]
    e_=[]
    for e in(-1,1):
        h=np.linspace(0,2*math.pi,24,endpoint=False);x,z=e*36+22.5*np.cos(h),-1+20.5*np.sin(h);w=np.array([dr(a,b) for a,b in zip(x,z)]);k=np.fft.rfft(w);k[3:]=0;lo=np.fft.irfft(k,24);w=np.maximum(lo,w-.1)+.3;put(tube(np.stack([x,w,z],1),.95,5,True))
        i=0 if e>0 else 12;a=np.array([x[i],w[i],z[i]]);side=np.array([a+(b-a)*u for b in(np.array([e*77.,14,8.]),) for u in np.linspace(0,1,9)]);q=side.copy();q[1:,0]=e*96;hit=[t.ray_cast(V(p),V(R.astype(float)@np.array([-e,0,0.]))) for p in W(q[1:])]
        q[1:]=B_(np.array([tuple(h_[0]) for h_ in hit]));q[1:,0]+=e*.5;q[0]=a;q[1:-1,0]=np.where(e>0,1,-1)*np.maximum(np.abs(q[1:-1,0]),np.abs((q[:-2,0]+q[2:,0])/2));put(tube(q,.95,4));e_.append((x,w,z))
    a=[np.array([e_[k][0][i],e_[k][1][i],e_[k][2][i]]) for k,i in((0,2),(1,10))];m=dr(0,5.)+.7;put(tube(spline([a[0],(-6,m-1.5,6),(0,m,6.5),(6,m-1.5,6),a[1]],8),1.,5));return W(np.concatenate(P)),np.concatenate(F)
# ------------------------------------------------------------------ pose of the heads: u,v of the point between the pupils, turn, roll, nod
def pose(n):
    F,(u,v),R=((F1,(173.,82.4),Rz(-6)@Ry(3)),(F2,(403.0,104.6),Rz(-9)@Ry(4)))[n-1];return F,np.array([F.x(u),-.030,F.z(v)-.015]),R
def hq(P,c,R):q=((P-A(*c))@R)*1000;return np.stack([q[:,0],-q[:,1],q[:,2]],1).astype(F_)
def bronze2(M,seed,cs,cav=.9,edge=.55,var=.10):
    """dark grey bronze, critic B10: gowns 444642/484D4B, suit 3F4441"""
    M.paint(BASE[seed-1],cav=cav,edge=edge,var=var,dark='161817',cs=cs,streak=.22,top=('6b706b',.35),seed=seed);g=Noise(seed+70,(.022,.022,.30),14)(M.P)*.6+Noise(seed+71,(.045,.045,.10),14)(M.P)*.4;M.C=np.clip(M.C*(1+.30*np.clip(g,-1.3,1.6))[:,None],0,1)
SK.reduce_=TU.even
BASE=('3d413f','393f3e');HN,BN=6000,8000
def head_mesh(n):
    F,c,R=pose(n);p,f=(liang_head,zhao_head)[n-1]();ch=lambda q:chips(q,(21,21,26),.055,n)*.8+chips(q,(9,9,10),.05,n+5)*.3;g=lambda P:(lambda q:f(q)+ch(q))(hq(P,c,R))*.001*.92
    lo=c+np.array([-.125,-.135,-.205 if n==1 else -.20]);hi=c+np.array([.115,.125,.150]);H=sculpt(g,lo,hi,.0018)
    q=hq(H.P,c,R);H.smooth(1);from sc_anatomy import clay,bite;clay(H,60+n,.0003,.020);bite(H,.006,.25);bronze2(H,n,(.003,.010));x,w,z=q.T;ax=np.abs(x)
    # dark under the upper lids, in the pupils, the mouth and between the brows: what the eye reads from afar
    e0=p['ex'];hu,hl=p['eye'];u=(ax-e0)/17.5;iris=np.exp(-(np.hypot(ax-e0,z+.5)/5.2)**4)*(w>74);gap=np.exp(-((z-p.get('cant',1)*u-hu*(1-np.clip(np.abs(u),0,1.2)**2.3)+.4)/1.5)**2)*sst(1.15,.9,np.abs(u))*(w>66);H.tone('121413',np.clip(.55*p.get('inc',1.)*iris+.65*gap,0,.8))
    H.tone('161817',.45*np.exp(-((z-p['mouth']-p['corner']*np.clip(ax/p['mw'],0,1.2)**2)/1.6)**2)*sst(1.05,.9,ax/p['mw'])*(w>55));hair=sst(1.5,3.5,face(q,p))*((w<50)|(z>50)|(w>85));H.tone('1d201f',.42*hair)
    if n==1:H.tone('1a1d1c',.50*sst(3.,.5,np.abs(z+73.5+.011*ax**2)-5.5+.10*ax)*sst(34,30,ax)*(w>76))          # moustache
    H.tone('1a1d1c',.45*np.exp(-((z-np.interp(ax,(6,28,56),p['brow'])+1)/4.)**2)*sst(4,9,ax)*sst(60,50,ax)*(w>45))
    fc=sst(35,65,w)*sst(98,80,z)*sst(-130,-115,z);H.keep=np.clip(.12+.88*fc+.35*(ax>66)*(np.abs(w)<25)*(np.abs(z+25)<45),0,1);H.top=c;return H,(F,c,R)

# ------------------------------------------------------------------ bodies, drawn in photo pixels u,v (Fig), depth y in metres
def sec(F,P,levels):
    """faceted trunk: levels = {v:[(u,y)..]}"""
    x,y,z=P.T;return poly2z(x,y,z,[F.z(v) for v in levels],[[(F.x(u),d) for u,d in L] for L in levels.values()])
NW=(Noise(141,.16),Noise(142,.16));
def near(P,a,b,R,f):
    """f() only when the packet comes near the segment a-b"""
    m=(A(*a)+A(*b))/2;R=R+float(np.linalg.norm(np.subtract(a,b)))/2
    if far(P,m,R):return ln(P-m)-R+.03
    return f()
def slabs(P,seed,big=(.045,.060,.24),a=.012,small=(.020,.024,.075),b=.0055):
    """flat pats of clay with broken edges, long way down"""
    Q=P+np.stack([.010*NW[0](P),.010*NW[1](P),0*P[:,0]],1).astype(F_);return (chips(Q,big,a*.42,seed)+chips(Q,small,b*.50,seed+9))*(.35+.65*sst(.12,.02,P[:,1]))*(1.25+.45*sst(.55,.25,P[:,2]))
def along(P,a,b):
    """coordinates with the third axis along a->b"""
    t=unit(np.subtract(b,a));u=unit(np.cross(t,(0,1,0)));w=np.cross(t,u);return ((P-A(*a))@np.stack([u,w,t],1).astype(F_)).astype(F_)
def shoe2(P,heel,toe,w=.040,h=.050,seed=0):
    """flat pointed shoe with a sharp sole"""
    h_,t=A(heel[0],heel[1],0),A(toe[0],toe[1],0);z=P[:,2];m=h_*.42+t*.58;Q=P*A(1,1,1.35);d=un([limb(Q,h_+A(0,0,.034),m+A(0,0,.030),(w*.86,w)),limb(Q,m+A(0,0,.030),t+A(0,0,.020),(w,w*.62)),limb(Q,h_+A(0,0,.05),h_*.6+t*.4+A(0,0,h*1.1),(w*.9,w*.72))],.02)*.86
    d=d+chips(P,(.05,.05,.03),.003,seed);so=smax(un([limb(P*A(1,1,0),h_,m,(w*.90,w*1.04)),limb(P*A(1,1,0),m,t,(w*1.04,w*.72))],.01),np.abs(z-.006)-.006,.001);return np.minimum(smax(d,-z,.002),so)
def band(P,c,r0,r1,z0,zf,sl,x_,th=.0055,notch=.014):
    """standing collar: radius r0 at z0 (foot) to r1 at the top; the top runs from zf in front upwards to the back (slope sl); closed at x_ with one edge over the other"""
    x,y,z=P.T;X,Y=x-c[0],y-c[1];r=np.hypot(X,Y*.95);top=zf+sl*(Y+r1)-notch*np.exp(-((x-x_)/.010)**2)*(Y<0);t=np.clip((z-z0)/(zf-z0),0,1.3);fr=(Y<0)*sst(-.0006,.0006,x-x_)*np.clip(1-(x-x_)/.05,0,1);return smax(smax(np.abs(r-(r0+(r1-r0)*t)-.0035*fr)-th,z-top,.002),z0-.03-z,.003)
def body1(F,c):
    Rh=hand((-.075,.205,.96),(.86,.10,-.45),(0,.6,-.6),'R',1.05,curl=(16,24,20),thumb=10);Lh=hand((.085,.190,1.00),(-.85,.12,-.42),(0,.8,-.3),'L',1.05,curl=(18,26,20),thumb=10)
    L={752:[(61,0),(79,-.118),(107,-.142),(150,-.150),(157,-.166),(184,-.152),(222,-.112),(239,0),(225,.12),(150,.150),(76,.12)],600:[(68,0),(88,-.106),(112,-.134),(156,-.143),(163,-.160),(187,-.146),(224,-.106),(238,0),(224,.115),(155,.145),(84,.115)],460:[(78,0),(96,-.10),(114,-.134),(157,-.140),(164,-.159),(188,-.146),(225,-.105),(240,0),(226,.115),(158,.145),(90,.115)],340:[(80,0),(98,-.096),(122,-.128),(157,-.137),(165,-.154),(191,-.142),(228,-.10),(246,0),(230,.11),(160,.14),(95,.11)],
       230:[(84,0),(102,-.086),(128,-.113),(162,-.124),(169,-.139),(195,-.126),(230,-.09),(246,0),(230,.10),(165,.13),(100,.10)],188:[(98,0),(114,-.056),(136,-.078),(165,-.090),(171,-.100),(195,-.087),(222,-.056),(240,0),(222,.08),(165,.10),(112,.08)],160:[(138,0),(146,-.035),(155,-.050),(168,-.058),(172,-.060),(184,-.052),(194,-.035),(204,0),(194,.05),(170,.06),(146,.05)]}
    al,ar=((F.p(92,215,.01),F.p(74,315,.070),F.p(110,388,.170)),(F.p(246,212,.01),F.p(262,310,.075),F.p(224,400,.165)))
    def f(P):
        x,y,z=P.T;d=sec(F,P,L)+slabs(P,11)*sst(1.46,1.38,z);d=smax(d,z-F.z(166),.01)
        d=smin(d,un([limb(P,(F.x(170),.015,1.400),F.p(100,210,.01),(.062,.062)),limb(P,(F.x(170),.015,1.400),F.p(238,206,.01),(.062,.062))],.03)+slabs(P,13,(.05,.05,.07),.007)*.7,.03)
        for k,(S_,E,W) in enumerate((al,ar)):d=smin(d,smin(near(P,S_,E,.12,lambda:limb(P,S_,E,(.064,.080))+slabs(along(P,S_,E),21+k,(.045,.045,.16),.013)),near(P,E,W,.12,lambda:limb(P,E,W,(.082,.070))+slabs(along(P,E,W),31+k,(.045,.045,.09),.012)),.02),.008)
        d=smin(d,Rh(P),.004);d=smin(d,Lh(P),.004);hem=F.z(752)+.022*np.exp(-((x-F.x(152))/.05)**2)+.004*np.sign(np.sin(x*47))*np.abs(np.sin(x*47))**.5;d=smax(d,hem-z,.002)
        for h,t,k in(((-.128,.03),(-.182,-.165),(-.118,.02,.40)),((.085,.03),(.150,-.150),(.080,.02,.40))):d=np.minimum(d,near(P,(*h,.2),(*t,.2),.32,lambda:np.minimum(shoe2(P,h,t,.042,seed=3),limb(P,(h[0]*.97,h[1]-.01,.055),k,(.040,.058))+slabs(P,51,(.03,.03,.09),.007))))
        d=np.minimum(d,limb(P,(c[0]-.002,.012,c[2]-.10),(F.x(170),.016,c[2]-.25),(.050,.054)));return d
    return f,((-.33,-.26,-.01),(.34,.30,c[2]-.09))
def cloth1(M,F):
    G=lambda L,w,d,k='cut',side=1:[M.stroke(M.cast(F.L(p)),w,d,k,taper=(.3,.4),side=side) for p in L]
    G([[(129,186),(118,240),(104,310)],[(120,190),(100,236),(87,290)],[(108,196),(92,240),(84,280)],[(136,250),(128,330),(118,390)],[(150,262),(142,340),(136,460),(134,600),(128,742)],[(118,392),(112,470),(106,600),(98,740)],[(222,215),(228,262),(224,310),(228,360)],[(206,200),(204,240),(196,262)],[(200,300),(204,350),(200,420),(206,560),(202,740)],[(222,420),(219,520),(223,640),(220,740)],[(177,300),(178,460),(175,620),(178,740)]],.0085,.010)
    G([[(84,225),(82,300),(84,400),(82,470)],[(242,240),(246,300),(243,370),(236,412)]],.011,.013)
    G([[(66,228),(74,262),(78,300)],[(60,268),(68,300),(80,318)],[(52,322),(62,330),(80,330)],[(56,345),(70,362),(82,382)],[(262,190),(268,240),(262,290)],[(280,250),(274,300),(286,330)],[(250,330),(268,345),(290,340)],[(244,372),(262,366),(280,358)]],.0080,.009)
    G([[(88,590),(100,586),(113,587)],[(82,640),(96,636)],[(94,676),(104,673)],[(116,392),(131,388)],[(120,455),(133,452)],[(162,356),(172,352)],[(188,512),(202,522)],[(180,690),(182,724),(208,722)],[(112,735),(150,728),(158,690)],[(152,700),(160,730)]],.007,.006)
    for v,a,b in((178,157,182),(262,160,180),(358,157,176)):G([[(a,v+1),(b,v-1)]],.0055,.0050,'ridge')
    p=M.cast(F.L([(170,178)]))
def body2(F,c):
    Rh=hand((-.236,-.030,.835),(.12,-.18,-.96),(.95,.10,.1),'R',1.02,curl=((16,34,26),(16,36,28),(16,38,28),(16,38,28)),thumb=26)
    L={490:[(310,0),(328,-.10),(360,-.124),(380,-.126),(386,-.134),(425,-.122),(462,-.095),(480,0),(460,.10),(392,.13),(328,.10)],400:[(316,0),(333,-.094),(362,-.117),(383,-.121),(388,-.131),(422,-.118),(457,-.09),(475,0),(456,.092),(393,.118),(332,.092)],330:[(322,0),(338,-.088),(366,-.111),(383,-.117),(389,-.128),(420,-.114),(452,-.085),(470,0),(452,.085),(394,.105),(336,.085)],230:[(322,0),(342,-.076),(368,-.105),(388,-.112),(394,-.116),(425,-.105),(462,-.076),(484,0),(462,.085),(400,.11),(340,.085)],206:[(330,0),(347,-.060),(372,-.084),(392,-.094),(397,-.096),(425,-.084),(458,-.060),(477,0),(458,.078),(402,.095),(346,.078)],188:[(340,0),(354,-.040),(377,-.056),(393,-.062),(399,-.062),(423,-.056),(450,-.040),(466,0),(450,.07),(402,.088),(355,.07)],168:[(366,0),(374,-.026),(385,-.038),(398,-.042),(404,-.042),(415,-.038),(428,-.026),(438,0),(428,.055),(402,.065),(374,.055)]}
    legR=[(F.z(v),hw,hd,F.x(u),y) for v,hw,hd,u,y in((440,.10,.126,338,.0),(500,.088,.092,337,0),(550,.070,.078,320,-.012),(600,.056,.066,308,-.020),(650,.053,.060,299,-.012),(700,.050,.056,290,0),(775,.048,.056,279,.008))];legL=[(F.z(v),hw,hd,F.x(u),y) for v,hw,hd,u,y in((440,.09,.126,418,.0),(510,.074,.090,413,0),(560,.062,.076,407,-.012),(600,.054,.066,404,-.018),(650,.044,.060,400,-.010),(690,.044,.056,391,0),(742,.052,.060,378,.0),(778,.036,.050,383,.01))]
    q2=lambda *a:[(F.x(u),F.z(v)) for u,v in a];V_=q2((372,176),(378,240),(387,298),(396,280),(426,176));LA=q2((372,170),(358,204),(366,213),(350,236),(384,320),(389,298),(379,240),(376,184));LB=q2((426,170),(428,196),(462,210),(438,262),(385,322),(389,298),(408,250),(422,186));OP=q2((384,396),(382,425),(380,500),(420,500),(405,462),(392,428));TI=q2((391,190),(402,190),(399,203),(405,270),(389,300),(381,266),(393,203))
    def slab2(P,x,z,pl):return np.where(P[:,1]<.02,poly2(x,z,pl),.05)
    from sc_tutors import shell
    def f(P):
        x,y,z=P.T;d=sec(F,P,L);d=smax(d,z-F.z(178)-.30*(y+.03),.01);d=smin(d,un([limb(P,(F.x(403),.018,1.362),F.p(340,206,.012),(.050,.056)),limb(P,(F.x(403),.018,1.362),F.p(474,208,.012),(.050,.056))],.03),.03)
        v=slab2(P,x,z,V_);d=d+slabs(P,61,(.05,.06,.13),.0085,(.022,.026,.05),.0035)*sst(-.01,.01,v);d=d+.006*sst(.002,-.002,v)
        for L_ in(LA,LB):d=d-.0085*sst(.0016,-.0016,slab2(P,x,z,L_))
        d=smax(d,-slab2(P,x,z,OP),.0015);hem=F.z(480)-.012*sst(.04,-.10,x)*0-.006*np.sin(x*16)
        d=smax(d,hem-z,.002)
        lg=np.minimum(smax(shell(P,legR,2.05),z-.86,.01),smax(shell(P,legL,2.05),z-.86,.01))+slabs(P,71,(.05,.06,.22),.0065,(.022,.026,.08),.0022);lg=smin(lg,ell(P,(F.x(378),.0,F.z(470)),(.10,.090,.06)),.02);bot=np.where(x<F.x(335),F.z(787),F.z(778));lg=smax(lg,bot+.010*y/.05-z,.002);d=np.minimum(d,lg)
        d=np.minimum(d,near(P,(-.248,.035,.03),(-.362,-.135,.03),.12,lambda:shoe2(P,(-.248,.035),(-.362,-.135),.041,.052,seed=5)));d=np.minimum(d,near(P,(-.044,.035,.03),(.010,-.165,.03),.12,lambda:shoe2(P,(-.044,.035),(.010,-.165),.041,.052,seed=6)))
        for S_,E,W,r1,r2,k in((F.p(337,213,.012),F.p(307,335,.030),F.p(292,440,-.028),(.056,.062),(.060,.047),0),(F.p(474,214,.012),F.p(478,345,.050),F.p(462,425,-.030),(.060,.064),(.064,.058),1)):
            a=smin(near(P,S_,E,.11,lambda:limb(P,S_,E,r1)+slabs(along(P,S_,E),81+k,(.042,.042,.13),.010)),near(P,E,W,.11,lambda:limb(P,E,W,r2)+slabs(along(P,E,W),91+k,(.04,.04,.08),.010)),.015)
            if k==0:a=smax(a,F.z(446)-z,.002)
            d=smin(d,a,.005)
        d=smin(d,ell(P,F.p(452,455,-.062),(.055,.045,.068))+slabs(P,97,(.05,.05,.05),.008),.012);d=np.minimum(d,Rh(P))
        for u,v_,w,t in((328,383,.036,.05),(444,402,.056,.10)):d=d-.0065*sst(.0016,-.0016,np.where(y<.0,np.maximum(np.abs(x-F.x(u))-w,np.abs(z-F.z(v_)-(x-F.x(u))*t)-.018),.05))
        d=d-.004*sst(.0016,-.0016,np.where(y<.0,np.maximum(np.abs(x-F.x(441)-(z-F.z(247))*.15)-.028,np.abs(z-F.z(247)-(x-F.x(441))*.2)-.008),.05));d=np.minimum(d,ell(P,F.p(386,332,-.131),(.0085,.006,.0085)))
        # book: two boards and the block of pages
        q=(P-A(*F.p(316,430,-.088)))@(Ry(-9)@Rz(20)).astype(F_);bk=np.minimum(rbox(q,(0,0,0),(.029,.0105,.074),.001),np.minimum(rbox(q,(-.001,.0125,0),(.032,.0025,.078),.0008),rbox(q,(-.001,-.0125,0),(.032,.0025,.078),.0008)));d=np.minimum(d,bk)
        # neck, shirt collar: standing band and two wings turned down
        d=np.minimum(d,limb(P,(c[0]-.004,.012,c[2]-.10),(F.x(401),.018,c[2]-.22),(.051,.054)));return d
    f.V,f.TI=V_,TI;return f,((-.43,-.24,-.01),(.29,.20,c[2]-.09))
def collar1(F,c,fb):
    """soft stand-up collar of cloth, close to the neck: two layers, crumpled, closed with knots"""
    cx,cy=c[0]-.002,.002;n1,n2,n3=Noise(311,.050),Noise(312,(.030,.030,.020)),Noise(313,.09)
    def f(P):
        x,y,z=P.T;X,Y=x-cx,y-cy;r=np.hypot(X,Y*.96);zf=c[2]-.142;z0=c[2]-.216;top=zf+.40*(Y+.058)+.0035*n3(P)-.012*np.exp(-((x-F.x(171))/.012)**2)*(Y<0);t=np.clip((z-z0)/(top-z0),0,1.1);tw=t+.10*n3(P);Rr=.0680-.0088*t+.0011*n1(P)+.0006*n2(P)+.0026*sst(.52,.44,tw)+.0024*np.exp(-((tw-.12)/.10)**2)
        ov=(Y<0)*.0030*sst(-.0010,.0010,x-F.x(171)-.10*(z-zf))*np.clip(1-(x-F.x(171))/.05,0,1);d=smax(smax(np.abs(r-Rr-ov)-.0042,z-top,.004),z0-.018-z,.003)
        for dx,zb in((.004,-.176),(-.004,-.214)):
            yb=cy-.0715-(.006 if zb<-.2 else 0);bz=c[2]+zb;xx=F.x(171)+dx;d=smin(d,ell(P,(xx,yb-.004,bz),(.0068,.0066,.0064)),.002);d=smin(d,limb(P,(xx-.026,yb+.009,bz+.002),(xx,yb-.001,bz),(.0032,.0040)),.002);d=smin(d,limb(P,(xx,yb-.001,bz),(xx+.024,yb+.009,bz+.001),(.0040,.0032)),.002)
        return d
    M=sculpt(f,(cx-.10,-.12,c[2]-.245),(cx+.10,.10,c[2]-.05),.0021);G=lambda a0,z0,a1,z1,w,d,k,s_=1:M.stroke(M.onto([(cx+.075*math.sin(rad(a0+(a1-a0)*t)),cy-.075*math.cos(rad(a0+(a1-a0)*t)),c[2]+z0+(z1-z0)*t+.004*math.sin(3.1*t)) for t in np.linspace(0,1,7)]),w,d,k,taper=(.3,.4),side=s_)
    for q in((-74,-.128,-26,-.172,.0045,.0024,'fold'),(-64,-.156,-14,-.188,.0042,.0026,'fold'),(-84,-.168,-40,-.200,.0045,.0024,'fold'),(-50,-.126,-34,-.146,.0032,.0020,'cut'),(-30,-.150,-10,-.168,.0032,.0020,'cut'),(20,-.164,66,-.144,.0045,.0022,'fold'),(16,-.186,60,-.176,.0042,.0022,'fold'),(-38,-.198,-16,-.207,.0032,.0020,'cut'),(26,-.202,50,-.192,.0032,.0018,'cut')):G(*q)
    return M
def collar2(F,c,fb):
    """shirt front, shirt collar with two soft wings, knot and tie"""
    cx,cy=c[0]-.008,.010;n1,n2=Noise(321,.060),Noise(322,.028);p2=lambda *a:[(x_,z_) for x_,z_ in a]
    def f(P):
        x,y,z=P.T;fr=y<.0;b=fb(P);d=smax(b-.0025,np.where(fr,poly2(x,z,f_.V)+.002,.05),.002);X,Y=x-cx,y-cy;r=np.hypot(X,Y*.95);xm,zm=(x-c[0])*1000,(z-c[2])*1000+12
        tie=smax(b-.0075-.0025*np.exp(-((x-F.x(394)-.10*(F.z(230)-z))/.012)**2),np.where(fr,poly2(x,z,f_.TI),.05),.004);d=np.minimum(d,tie)
        R0=.0585+np.clip(c[2]-.128-z,0,.12)*.50+.0014*n1(P)+.0006*n2(P);wl=lambda pl:np.where(Y<0,poly2(xm,zm,pl)*.001,.05);wg=[wl(p2((-84,-110),(-58,-112),(-36,-152),(-15,-184),(-22,-196),(-60,-216),(-80,-176))),wl(p2((74,-110),(50,-112),(24,-152),(-4,-184),(4,-198),(36,-214),(68,-168)))]
        for q in wg:d=np.minimum(d,smax(np.abs(r-R0-.0022*sst(-.012,0,q))-.0036,q,.0045))
        d=np.minimum(d,smax(np.abs(r-R0)-.0034,np.where(Y<0,.05,np.maximum(-zm-155,zm+108)*.001),.004))
        k=(P-A(c[0]-.0190,-.0935,c[2]-.2150));k[:,1]-=.12*k[:,2];wd=np.interp(k[:,2],(-.020,.018),(.0125,.0205)).astype(F_);kn=smax((np.sqrt((k[:,0]/wd)**2+(k[:,1]/.0155)**2)-1)*.0145,np.abs(k[:,2])-.0185,.009)+.0007*n2(P)
        return np.minimum(d,kn)
    f_=fb;M=sculpt(f,(c[0]-.105,-.17,F.z(302)),(c[0]+.095,.11,c[2]-.08),.0023);G=lambda pts,w,d_,k,s_=1:M.stroke(M.cast([(c[0]+a*.001,0,c[2]+(b-12)*.001) for a,b in pts]),w,d_,k,taper=(.3,.4),side=s_)
    for q in(([(-30,-194),(-20,-204),(-10,-216)],.0035,.0028,'cut'),([(-12,-190),(-14,-204),(-20,-218)],.0035,.0022,'cut'),([(-70,-140),(-52,-166),(-36,-188)],.0070,.0022,'fold'),([(54,-134),(36,-160),(18,-186)],.0070,.0022,'fold'),([(-22,-232),(-14,-270),(-8,-330)],.0050,.0020,'cut')):G(*q)
    return M
def cloth2(M,F):
    G=lambda L,w,d,k='cut',side=1:[M.stroke(M.cast(F.L(p)),w,d,k,taper=(.3,.4),side=side) for p in L]
    G([[(319,205),(320,260),(319,330),(312,392)],[(474,235),(476,290),(470,350),(474,400)]],.010,.013);G([[(385,320),(381,360),(383,395)]],.006,.008)
    G([[(302,240),(308,290),(300,330)],[(290,300),(300,322),(314,326)],[(286,360),(298,372),(312,366)],[(492,262),(484,300),(490,340)],[(476,338),(490,342),(500,340)],[(478,380),(490,396),(500,400)],[(345,300),(352,345),(348,372)],[(425,330),(440,350),(462,338)],[(400,375),(415,392),(420,404)],[(430,424),(446,428),(466,422)],[(352,400),(346,440),(334,474)],[(362,330),(372,336),(383,330)],[(396,345),(412,340),(430,344)]],.0080,.009)
    G([[(374,502),(350,540),(330,592),(322,650)],[(362,488),(338,520),(312,560)],[(345,500),(322,540),(300,600)],[(306,560),(292,650),(276,760)],[(425,484),(420,540),(408,610),(398,660)],[(400,484),(396,560),(392,640)],[(388,440),(386,480),(382,500)],[(440,484),(430,520),(424,560)]],.0085,.010)
    G([[(318,600),(332,606)],[(306,640),(322,646)],[(284,690),(306,700)],[(270,735),(292,742),(300,738)],[(376,664),(392,672),(408,668)],[(362,722),(380,728),(400,718)],[(358,744),(378,750),(398,744)],[(372,690),(384,700),(402,696)]],.010,.009)
def pack(name,parts,far_=400,ao=.45,ao_r=.18,crease=22,ground=PZ):
    """parts: (Mesh, triangles near, share far, 'flat'|'fine'|'rock'). rock: m.near is the finished light mesh (points, triangles); flat: quadric collapse without noise, so its edges settle on the breaks of the slabs, and normals split there; fine: the kit's way (heads, wires)"""
    from sc_tutors import _red,even
    from sc_crisp import Soup
    out={}
    for lv in(1,0):
        P=[];N=[];C=[];Fc=[];o=0
        for m,nt,sh,kind in parts:
            n=nt if lv else int(far_*sh);rk=kind=='rock';kind='flat' if rk else kind
            if n<20:continue
            p,f=(m.near if rk and lv else _red(m.P,m.F,n) if kind=='flat' and lv else (m.far if rk else _red(*m.lo,n)) if not lv else even(m.P,m.F,n,getattr(m,'keep',None)))
            if not hasattr(m,'_kd'):
                m._kd=KDTree(len(m.P));[m._kd.insert(v,i) for i,v in enumerate(m.P)];m._kd.balance()
            if lv:m.lo=(p,f)
            j=np.array([m._kd.find(v)[1] for v in p])
            if kind=='flat' and lv:
                j1=np.array([[t[1] for t in m._kd.find_n(v,9)] for v in p]);p,nn,c,f=Soup(crease).tri(p,f,(m.C[j1[:,:1]] if rk else m.C[j1]).mean(1)).finish()
                jj=np.array([[t[1] for t in m._kd.find_n(v,12)] for v in p]);nd=m.N[jj];wt=np.clip(np.einsum('ikj,ij->ik',nd,nn)-.80,0,1)[:,:,None];nd=(nd*wt).sum(1);nn=nn+(.55 if rk else .30)*nd/np.maximum(np.linalg.norm(nd,axis=1,keepdims=True),1e-6);nn/=np.linalg.norm(nn,axis=1,keepdims=True)
            else:
                g=SK._normals(p,f);nn=m.lap(m.N,1,.5)[j];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);bad=np.einsum('ij,ij->i',nn,g)<(.35 if lv else .8);nn[bad]=g[bad];c=m.C[j]
            P.append(p);N.append(nn);C.append(c);Fc.append(f+o);o+=len(p)
        P,N,C,Fc=(np.concatenate(x) for x in(P,N,C,Fc))
        if lv:
            k=ground-.001;gr=[(-9,-9,k),(9,-9,k),(9,9,k),(-9,9,k)];t=BVHTree.FromPolygons(P.tolist()+gr,Fc.tolist()+[(len(P),len(P)+1,len(P)+2),(len(P),len(P)+2,len(P)+3)]);ka=KDTree(len(P));a_=SK._ao(P,N,t,ao_r);[ka.insert(v,i) for i,v in enumerate(P)];ka.balance()
        else:a_=np.array([a0[ka.find(v)[1]] for v in P])
        a0=a_ if lv else a0;C=C*(1-ao*(1-a_))[:,None];out.update({f'P{lv}':P.astype('f4'),f'N{lv}':N.astype('f4'),f'C{lv}':C.astype('f4'),f'F{lv}':Fc.astype('i4')});print('  PACK',name,lv,len(Fc),P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),flush=True)
    np.savez_compressed(DIR+name+'.npz',**out);print('SAVED',name,round(time.time()-t0,1),'s',flush=True)
def world_(P,n):F=(F1,F2)[n-1];return P*F.S+np.array([F.at[0],F.at[1],PZ])
def red(P,Fc,n):o=SK._red(P,Fc,n) if hasattr(SK,'_red') else SK.reduce_(P,Fc,n);return o
if __name__=='__main__':
    from sc_anatomy import bite
    a=sys.argv[sys.argv.index('--')+1:];n=int(a[0]);H,(F,c,R)=head_mesh(n);parts=[]
    if 'head' not in a:
        f,box=(body1,body2)[n-1](F,c);M=sculpt(f,*box,.0044);(cloth1,cloth2)[n-1](M,F);bite(M,.018,.30);bronze2(M,n,(.004,.014),cav=1.1,edge=.8);parts.append((M,BN-(1000,1700)[n-1],.72,'flat'))
        Q=(collar1,collar2)[n-1](F,c,f);Q.smooth(1);from sc_anatomy import clay;clay(Q,80+n,.0004,.018);bite(Q,.008,.25);bronze2(Q,n,(.003,.010));parts.append((Q,(1000,1020)[n-1],0,'fine'))
    parts.append((H,HN,.28,'fine'))
    if n==2:
        P_,f=glasses(H,c,R);G=Mesh(P_,f[:,::-1]);G.C=np.tile(lin('2f3331'),(len(P_),1));parts.append((G,9999,0,'fine'))
    for m,*_ in parts:m.P=world_(m.P,n);m.dirty()
    pack(f'mon_tutors_{"h" if "head" in a else "t"}{n}',parts)
