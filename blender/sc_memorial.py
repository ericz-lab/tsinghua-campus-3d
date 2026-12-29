"""Two memorials.  blender -b -P blender/sc_memorial.py -- shihuang|heroes [draft]
mon_shihuang: 施滉 (1900-1934), bronze relief on a marble panel on the outside wall of 三教. Drawn from web_shihuang_relief.jpg (enlarged crop = 'a1' pixels) and mon_shihuang_xsg_panel.jpg (frontal, x5 = 'c1' pixels).
mon_heroes: 清华英烈碑, solved from the photo 清華大學英烈碑.jpg (camera 1.55 m, f 995 px at 1280).  See research/sc_memorial.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit as SK
_red=SK.reduce_;NOISE=.16
def even(P,F,n,keep=None):
    """keeps the light mesh even on calm surfaces (stains are vertex colours); from sc_zhuziqing"""
    if len(F)<=n or n<2500:return _red(P,F,n,keep)
    N=SK._normals(P,F);h=np.sqrt(np.mean(np.linalg.norm(P[F[:,0]]-P[F[:,1]],axis=1)**2));p,f=_red(P+N*(np.random.default_rng(1).normal(size=len(P))*h*NOISE*(1 if keep is None else keep))[:,None],F,n);t=BVHTree.FromPolygons(P.tolist(),F.tolist());return np.array([tuple(t.find_nearest(V(q))[0]) for q in p]),f
def coarse(P,F,n,keep=None):
    """far level: the collapse stops early on meshes with many folds, so weld to a grid first"""
    p,f=even(P,F,n,keep)
    if n>1500 or len(f)<=n*1.15:return p,f
    L=np.sqrt(np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1).sum()/2/n)*.8;_,i,c=np.unique(np.floor(P/L).astype(int),axis=0,return_inverse=True,return_counts=True);i=i.ravel();q=np.stack([np.bincount(i,P[:,k])/c for k in range(3)],1);f=i[F];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];_,k=np.unique(np.sort(f,1),axis=0,return_index=True);return _red(q,f[k],n)
SK.reduce_=coarse
def recolour(name,fn):
    """the hard parts have one colour per material: stains, dirt and slab tints are laid on afterwards, per vertex. fn(P,N,C,lod)->C"""
    f=DIR+name+('_draft' if DRAFT else '')+'.npz';z=dict(np.load(f))
    for l in '10':z['C'+l]=np.clip(fn(z['P'+l].astype(float),z['N'+l],z['C'+l].astype(float),int(l)),0,1).astype('f4')
    np.savez_compressed(f,**z)
class Two(Hard):
    """crisp parts with an own simple builder for the far level (Hard.b is what the far level reads)"""
    def __init__(s,near,far_,col,cut):Hard.__init__(s,far_,col,cut);s.n=Hard(near,col,cut)
    def tris(s):return s.n.tris()
def share(L):
    for m,n in L:m.share=n/np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum()
CH=np.random.default_rng(17)
def slab(b,x0,x1,y0,y1,z0,z1,m,c=.004,skip='',chip=.14):
    """squared block, true planes: front (-y) face with a 3-6 mm arris all round; now and then a corner is knocked off (chip = chance per corner). skip: sides left out"""
    a=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];i=[(x0+c,z0+c),(x1-c,z0+c),(x1-c,z1-c),(x0+c,z1-c)];I=[];hit=[];big=min(x1-x0,z1-z0)>.09
    for k in range(4):
        if big and CH.random()<chip:   # two points instead of the corner, and the broken facet between them
            p,q,r_=(np.array(i[(k+o)%4]) for o in(0,-1,1));u=p+(q-p)/np.linalg.norm(q-p)*CH.uniform(.008,.026);v=p+(r_-p)/np.linalg.norm(r_-p)*CH.uniform(.008,.026);I.append((tuple(u),tuple(v)));hit.append(k)
        else:I.append((i[k],i[k]))
    b.face([(x,y0,z) for x,z in(q for k in range(4) for q in(I[k] if k in hit else I[k][:1]))],m)
    for k in hit:
        u,v=I[k];d=(a[k][0],y0+c*2.6,a[k][1]);g=(a[k][0]*.45+(u[0]+v[0])*.275,y0+c*1.5,a[k][1]*.45+(u[1]+v[1])*.275)
        U,W=(u[0],y0,u[1]),(v[0],y0,v[1])
        for t in((U,d,g),(U,g,W),(g,d,W)):n_=np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0]));b.face(list(t if n_[1]<0 else t[::-1]),m)
    for k in range(4):
        j=(k+1)%4;p,q=I[k][1],I[j][0];b.face([(a[k][0],y0+c,a[k][1]),(a[j][0],y0+c,a[j][1]),(q[0],y0,q[1]),(p[0],y0,p[1])],m)
        if 'brtl'[k] not in skip:b.face([(a[k][0],y1,a[k][1]),(a[j][0],y1,a[j][1]),(a[j][0],y0+c,a[j][1]),(a[k][0],y0+c,a[k][1])],m)
# ================================================================ 施滉
PX=.00315;Z0=1.6;UC=515.;VB=645.                                     # c1 pixel -> panel: x=(u-UC)*PX, z=Z0+(VB-v)*PX
_a=np.array([(360,447),(575,440),(85,565),(470,838),(390,58),(60,955),(528,1000),(383,678),(33,540),(583,190)],float);_c=np.array([(272,273),(380,272),(120,318),(330,463),(265,68),(122,510),(362,545),(295,383),(92,308),(380,130)],float)
_AF=np.linalg.lstsq(np.c_[_a,np.ones(len(_a))],_c,rcond=None)[0]
HS=5.6;X0,ZE=(326-UC)*PX,Z0+(VB-272.5)*PX;FL=.44;YAW=30.;DC=-6.;YF=-.055                       # head scale, middle of the eyes, squeeze of the depth, turn, depth (mm) where the straight side walls begin, face of the marble
def im(p):
    """a1 pixels -> millimetres of the life-size head in the picture plane (X right, Z up from the eyes)"""
    p=np.asarray(p,float).reshape(-1,2);c=np.c_[p,np.ones(len(p))]@_AF;return np.c_[((c[:,0]-UC)*PX-X0)/HS*1000,(Z0+(VB-c[:,1])*PX-ZE)/HS*1000]
def im3(p,y=0.):q=im(p)*.001*HS;return np.c_[q[:,0]+X0,np.full(len(q),y),q[:,1]+ZE]
def loc(P):
    """world -> X,Z,D (mm, D towards the viewer)"""
    return ((P[:,0]-X0)/HS*1000).astype(np.float32),((P[:,2]-ZE)/HS*1000).astype(np.float32),((YF-P[:,1])/(HS*FL)*1000+DC).astype(np.float32)
HAIRO=[(560,262),(578,232),(586,190),(580,150),(560,110),(525,82),(480,65),(430,57),(380,58),(330,68),(280,85),(230,108),(190,135),(155,170),(120,210),(90,255),(66,310),(55,370),(57,420),(64,470)]
HAIRI=[(108,470),(128,520),(135,565),(146,560),(152,500),(166,445),(196,408),(207,360),(222,315),(236,270),(262,238),(305,215),(350,195),(390,175),(430,164),(470,167),(512,187),(543,215)]
def shihuang():
    a=rad(YAW);cs,sn=math.cos(a),math.sin(a);R=Rz(YAW);HD=head((0,0,0),R,1.,lambda q:np.stack([q[:,0],q[:,1],q[:,2]*(1+.55*np.exp(-(q[:,2]/9)**2-((q[:,0]-31)/20)**4))],1))
    pj=lambda x,w,z:(x*cs+w*sn,z)
    # ---- where the kit's head has its features / where the photo has them
    g=np.stack(np.meshgrid(np.arange(-130,131,2.),np.arange(-60,131,4.),np.arange(-112,121,4.),indexing='ij'),-1).reshape(-1,3);d=HD((g*A(1,-1,1)*.001).astype(np.float32)).reshape(131,48,59).min(1)<0;zs=np.arange(-112,121,4.);xs=np.arange(-130,131,2.)
    sil=lambda z,s:(lambda k:xs[k].max() if s>0 else xs[k].min())(d[:,int(np.argmin(abs(zs-z)))])
    top=zs[d.any(0)].max();src=[];tgt=[]
    def lm(s,px,off=(0,0)):src.append(s);tgt.append(im([px])[0]+np.array(off))
    lm(pj(-31.3,80,0),(357,440));lm(pj(31.3,80,0),(553,430));lm(pj(0,104,-34),(505,555));lm(pj(-16,90,-38),(432,572));lm(pj(0,94,-45),(482,590));lm(pj(-22.4,82,-65),(383,670));lm(pj(0,96,-67),(480,655));lm(pj(22,82,-65),(533,653));lm(pj(0,96,-78),(475,708))
    lm(pj(0,82,-110),(468,842));lm(pj(-74,-6,18),(80,470));lm(pj(-78,-10,-14),(38,555));lm(pj(-70,0,-44),(100,662));lm(pj(-72,8,-14),(125,560));lm(pj(-52,45,-95),(230,754));lm(pj(-39,62,-103),(322,812));lm(pj(-24,75,-107),(400,840));lm(pj(-31,84,17),(355,362));lm(pj(31,84,17),(550,362));lm(pj(0,88,10),(478,400))
    for z,px in((60,(556,262)),(38,(570,320)),(-30,(597,545)),(-52,(572,630)),(-76,(545,705)),(-96,(520,795))):lm((sil(z,1),z),px)
    for z,px,o in((85,(135,195),(4,-4)),(60,(82,275),(3,0)),(30,(58,400),(3,0))):lm((sil(z,-1),z),px,o)
    lm((pj(0,0,0)[0]+5,top),(390,58),(0,-9));lm((50,sil(0,1)*0+97),(545,100),(-5,-9))
    s_,t_=np.array(src,float),np.array(tgt,float);n=len(s_);ker=lambda r:r*r*np.log(np.maximum(r,1e-6));K=ker(np.linalg.norm(t_[:,None]-t_[None],axis=2))+np.eye(n)*60;Q=np.c_[np.ones(n),t_];W=np.linalg.solve(np.block([[K,Q],[Q.T,np.zeros((3,3))]]),np.r_[s_-t_,np.zeros((3,2))]);print('landmark shift mm',[(i,*(t_[i]-s_[i]).round().astype(int).tolist()) for i in range(n)])
    def back(X,Z):
        X=np.clip(X,-190,130);Z=np.clip(Z,-150,125);r=np.hypot(X[:,None]-t_[None,:,0],Z[:,None]-t_[None,:,1]);o=ker(r)@W[:n]+np.c_[np.ones(len(X)),X,Z]@W[n:];return X+o[:,0],Z+o[:,1]
    k=.001*HS*FL;ho=im(HAIRO+HAIRI);hx=im(HAIRO+[(64,480),(300,560),(560,400)]);NK=im([(150,600),(119,680),(113,790),(96,840),(300,960),(510,930),(503,840),(480,800),(400,740)]);CO=im([(99,798),(150,806),(210,820),(300,847),(365,872),(415,906),(450,950),(466,984),(478,930),(500,868),(516,880),(523,930),(530,992),(521,1004),(480,1018),(400,1028),(300,1026),(200,1014),(120,994),(72,974),(58,955)])
    cx=im([(305,900)])[0,0];hw=im([(530,900)])[0,0]-cx;nz=Noise(3,14.)
    def face(P):
        X,Z,D=loc(P);D=np.maximum(D,0+DC);x,z=back(X,Z);q=np.stack([x,-D,z],1).astype(np.float32)*.001;
        h=HD(q)*1000;l=hframe(q,(0,0,0),R)
        for e in(-1,1):   # full lips, broad nose, as in the photo
            h=smin(h,ell(l,(e*8.5,88.5,-62.5),(14.5,9.4,5.2),Ry(e*9)),4.5);h=smin(h,ell(l,(e*13.,90,-37.),(6.6,11,7.4)),3.)
        h=smin(h,ell(l,(0,88.0,-73.2),(18.5,9.6,5.8)),3.);h=smin(h,ell(l,(0,97.5,-33.5),(10.,11.2,8.3)),6.);h=smin(h,limb(l,(0,82,2),(0,91,-26),(8.2,9.8)),8.)
        return X,Z,D,h,q
    def f(P):
        X,Z,D,h,q=face(P)
        # the sculptor's planes: firm brow, full lips, flat cheek
        th=1.0+1.6*sst(-10,40,Z)+11.*sst(48,88,Z)*sst(-128,-60,X)+0.4*nz(np.stack([X,Z,D],1))*sst(50,80,Z);hr=smax(smax(h-th,poly2(X,Z,ho),1.6),-Z-60,2.);d=smin(np.maximum(h,poly2(X,Z,hx)*(Z>40)-(Z<=40)*50),hr,1.0)
        u=np.clip((X-cx)/hw,-1,1);r=np.sqrt(np.maximum(1-u*u,0));nk=smax(poly2(X,Z,NK),D-(6+40*r),4.);co=smax(poly2(X,Z,CO),D-(17+44*r-.10*np.maximum(-118-Z,0)),2.2);d=smin(d,nk,3.);d=np.minimum(d,co)
        return np.maximum(d*k,P[:,1]-YF-.004)
    LN,LF=(im([(360,447)])[0],80*.3,87*.3),(im([(574,440)])[0],64*.3,81*.3);sc=(im([(460,447)])-im([(360,447)]))[0,0]/100/.3
    def gl(P):
        X,Z,D=loc(P);o=np.full(len(P),9.,np.float32)
        for (c,rx,rz) in(LN,LF):rx,rz=rx*sc,rz*sc;e=(np.hypot((X-c[0])/rx,(Z-c[1])/rz)-1)*rx;q=RP[rx];o=np.minimum(o,np.hypot(e,(D-(q[0]*X+q[1]*Z+q[2]))*FL*.8)-1.75)
        p=im([(441,436),(458,426),(478,422),(498,426),(512,434)]);da,db=[float(np.dot(RP[l[1]*sc],(*e_,1))) for l,e_ in((LN,p[0]),(LF,p[-1]))];L=[(x,z,(da+(db-da)*i/4)*FL+[0,.8,1.2,.8,0][i]) for i,(x,z) in enumerate(p)];o=np.minimum(o,chain(np.stack([X,Z,D*FL],1),L,[1.6]*5,1.));return o*.001*HS
    lo,hi=im3([(20,1040)])[0],im3([(660,40)])[0];M=sculpt(f,(lo[0]-.06,-.40,lo[2]),(hi[0],YF+.004,hi[2]),.0033);RP={}
    for (c0,rx,rz) in(LN,LF):   # each rim lies in a plane that just touches brow and cheek
        rx,rz=rx*sc,rz*sc;t=np.linspace(0,2*np.pi,40,endpoint=False);X_,Z_=c0[0]+rx*np.cos(t),c0[1]+rz*np.sin(t);H_=[]
        for x,z in zip(X_,Z_):
            h=M.cast([(X0+x*.001*HS,0,ZE+z*.001*HS)])
            if len(h):H_.append((x,z,float(loc(h)[2][0])))
        H_=np.array(H_);H_=H_[H_[:,2]>25];w=np.linalg.lstsq(np.c_[H_[:,:2],np.ones(len(H_))],H_[:,2],rcond=None)[0];w[2]+=np.percentile(H_[:,2]-np.c_[H_[:,:2],np.ones(len(H_))]@w,75)+2.;RP[rx]=w;print('rim',w.round(2),len(H_))
    G=sculpt(gl,(im3([(265,1)])[0][0],-.45,im3([(1,540)])[0][2]),(hi[0]+.03,-.05,im3([(1,345)])[0][2]),.0042,False)
    c=lambda p,n=0:M.cast(im3(spline(p,n) if n else p))
    def go(L):
        L=[(c(p,30),w*.001*HS,np.asarray(d_)*.001*HS,kd,a) for p,w,d_,kd,a in L]
        for p,w,d_,kd,a in L:M.stroke(p,w,d_,kd,ref=(0,-1,0),**a)
    T=lambda a_,b_:dict(taper=(a_,b_))
    r=np.random.default_rng(11);HL=np.array(HAIRI[9:][::1],float);HL=spline(HL,60);OU=spline(np.array(HAIRO[::-1],float),120)
    L=[]
    pt=lambda a0,e,t,u:a0*(1-u)+e*u+np.array([-26*sst(.15,.8,t)*(1-.5*t)*0-14*t,-20*(1-t)-4])*4*u*(1-u)*.8
    for i in range(15):   # big locks: from the hairline up and back, each a wave crest with a furrow beside it
        t=(i+.5)/15+r.normal(0,.008);a0=HL[int(np.clip(t,0,1)*59)];e=OU[int(np.clip(26+t*88,0,119))];L.append(([tuple(pt(a0,e,t,u)) for u in(0,.25,.5,.75,.93)],r.uniform(3.0,6.0),r.uniform(.8,1.9),'fold',dict(taper=(.05,.5),side=-1 if i%5 else 1)))
    for i in range(150):   # strands
        t=r.uniform(.01,.99);a0=HL[int(t*59)];e=OU[int(np.clip(26+t*88,0,119))];u=r.uniform(-.02,.40);w=r.uniform(.42,.62);o=r.normal(0,1.,2);L.append(([tuple(pt(a0,e,t,min(v,.97))+o) for v in(u,u+w/2,u+w)],r.uniform(.9,1.5),r.uniform(.5,1.15),'groove' if i%3 else 'ridge',T(.25,.45)))
    for i in range(90):   # the cropped side: short fine marks, falling back and down
        x=r.uniform(70,235);z=r.uniform(250,450);q=np.array([x,z]);
        L.append(([tuple(q),tuple(q+(-9,13)),tuple(q+(-14,28))],r.uniform(.8,1.2),r.uniform(.15,.4),'groove',T(.3,.4)))
    go(L)
    # face: lids, iris, brows, wings of the nose, lips; collar edges
    M.smooth(2,keep=False);E=[]
    for (xl,xr),(z0,zu,zd),ix,iz,rx in(((303,414),(449,421,464),378,441,15),((520,588),(437,414,452),556,431,11)):
        m=(xl+xr)/2;E+=[([(xl-8,z0-4),(m-14,zu-13),(m+14,zu-13),(xr,zu-1)],1.8,1.0,'groove',T(.25,.2)),([(xl-2,zd+12),(m,zd+20),(xr,zd+10)],3.,.6,'groove',T(.3,.3))]
        E+=[([(ix+rx*math.cos(t),iz+rx*math.sin(t)) for t in np.linspace(-.7,3.8,14)],.9,.9,'groove',T(.1,.1)),([(ix-1,iz-2),(ix+3,iz+2)],1.5,1.3,'groove',T(0,0))]
    E+=[([(285,388),(325,364),(375,355),(432,366)],3.8,1.2,'ridge',T(.3,.3)),([(505,368),(540,355),(574,358)],3.2,1.2,'ridge',T(.3,.3)),([(300,408),(345,388),(395,384),(436,398)],4.5,1.6,'groove',T(.3,.2)),([(512,394),(545,382),(570,384)],3.6,1.4,'groove',T(.2,.3))]
    E+=[([(381,673),(410,669),(445,664),(478,658),(500,660),(533,654)],1.7,1.9,'groove',T(.12,.12)),([(425,716),(465,724),(508,714)],4.2,1.2,'groove',T(.35,.35)),([(376,669),(384,675)],2.4,.8,'groove',T(0,0)),
        ([(424,556),(419,574),(428,590),(443,592)],1.4,1.5,'groove',T(.2,.2)),([(446,590),(462,594),(474,590)],1.6,2.0,'groove',T(.2,.2)),([(505,590),(518,588)],1.4,1.8,'groove',T(.1,.1)),([(490,600),(487,636)],1.6,.7,'groove',T(.2,.2)),([(416,592),(392,630),(378,668)],3.0,.6,'groove',T(.3,.3)),
        ([(150,462),(200,462),(282,454)],1.1,2.0,'ridge',T(0,0)),([(112,505),(88,494),(68,512),(60,552),(68,596),(88,628)],2.0,2.4,'groove',T(.2,.3)),([(100,535),(84,540),(84,570),(98,590),(104,612)],2.0,1.3,'ridge',T(.3,.3)),([(112,560),(106,585),(116,602)],3.0,2.2,'groove',T(.2,.2))]
    if 'plain' not in sys.argv:go(E)
    X,Z,D=loc(M.P);M.smooth(4,np.clip(np.exp(-((Z+63)/9)**2)*sst(-42,-34,X-0)*sst(64,56,X)*1.,0,1)*.8,keep=False)
    go([([(103,803),(150,811),(210,825),(300,852),(362,877),(408,911),(443,955),(460,985)],1.4,1.0,'ridge',T(0,0)),([(502,872),(483,930),(468,982)],1.5,1.5,'ridge',T(0,.1)),([(286,936),(340,950),(400,968),(460,988)],1.6,2.4,'cut',T(.3,.05)),([(290,928),(345,941),(405,960),(458,982)],1.6,1.0,'ridge',T(.3,.05))])
    X,Z,D=loc(M.P);side=sst(1.5,-1.5,poly2(X,Z,ho))*(Z>-60);cr=side*sst(75,45,Z+.35*X+20);M.disp(cr*Noise(8,(.05,.05,.02))(M.P)*.0007)
    M.paint('302c22',cav=.95,edge=.42,var=.16,dark='17140f',streak=.22,cs=(.010,.030),seed=3);G.paint('2b271c',cav=.3,edge=.2,var=.1)
    g=Noise(21,.16)(M.P)*.6+Noise(22,.05)(M.P)*.4;M.tone('5f4a27',np.clip(.18+.32*g,0,.55)*sst(-15,60,Z)*(.5+.5*np.clip(M.N[:,2]+.4,0,1)));M.tone('4b4a42',np.clip(-.05+.4*Noise(24,.2)(M.P),0,.5))
    xx,zz,dd=X,Z,D;fc=sst(-75,-55,X)*sst(-115,-100,Z)*sst(75,55,Z);ey=np.exp(-((Z+2)/13)**2)*sst(-45,-35,X)*sst(42,32,X)+np.exp(-((Z+62)/18)**2)*sst(-38,-28,X)*sst(40,30,X);M.keep=.28+.55*fc+.5*np.clip(ey,0,1)+.35*side*sst(30,60,Z)
    for u,v,rr in((386,440,14),(558,430,10)):p=im([(u,v)])[0];M.tone('1c1712',.5*np.exp(-(((X-p[0])**2+(Z-p[1])**2)/(rr*.3)**2)))
    # ---- marble panel
    b=B('p');xs=[(u-UC)*PX for u in(5,192,412,642,873,1026)];zs=[Z0,Z0+223*PX,Z0+430*PX,Z0+635*PX];b.box(xs[0]+.002,xs[-1]-.002,-.035,0,zs[0]+.002,zs[-1]-.002,'m_joint','n')
    for i in range(5):
        for j in range(3):slab(b,xs[i]+.0025,xs[i+1]-.0025,YF,-.03,zs[j]+.0025,zs[j+1]-.0025,'m_mar',.003,'',.05)
    bm=B('t');px=lambda u,v:((u-UC)*PX,Z0+(VB-v)*PX)
    for i,ch in enumerate('施滉'):x,z=px(748+i*46,300);text(bm,ch,x,z,.092,'m_ink','kai',YF-.0012)
    def marks(u0,u1,v,h,w=1.45):
        """a line of generic chisel marks: every letter one short slanting dent and one flat one, no characters"""
        n=int((u1-u0)/(h*w))
        for i in range(n):
            x,z=px(u0+(i+.5)*h*w,v);s=h*PX*.60
            for dx,dz,l,t,sl in((-.25,0,.75,.17,.9),(.30,.15,.42,.16,.1)):
                e=np.array([l*math.cos(sl+1.2*(t>.165)),l*math.sin(sl+1.2*(t>.165))])*s;o=np.array([-e[1],e[0]])/np.hypot(*e)*t*s*1.2;c0=np.array([x+dx*s*1.6,z+dz*s]);bm.face([(*(q:=c0+k_)[:1],YF-.0010,q[1]) for k_ in(-e-o*.3,e-o,e+o*.3,-e+o)],'m_ink')
    marks(722,800,325,7);
    for i,(u0,u1) in enumerate(((580,1006),(545,1006),(545,1010),(545,1010),(545,1006),(545,705),(580,806))):marks(u0,u1,356+19.7*i,11,1.55)
    marks(742,846,513,11,1.7);marks(802,872,535,8)
    for i in range(4):marks(13,29,492+16*i,14,1.)
    J=Hard(b,{'m_joint':'6b6258','m_mar':'d3d2ce'},.045 if not DRAFT else .1);Jt=Hard(bm,{'m_ink':'47433a'},9)
    share([(M,27400),(G,1600)]);save('mon_shihuang',[M,G,J,Jt],29000,900,ao_r=.22)
    ST=[(790,265,75,40,.55),(930,250,60,60,.50),(730,540,60,60,.50),(700,335,95,34,.75),(560,350,40,40,.6),(820,580,60,35,.5),(50,270,45,50,.5),(50,480,50,70,.45),(300,585,150,35,.45),(330,28,80,25,.35),(960,80,80,40,.4),(980,520,60,60,.25),(200,560,70,40,.35)]
    VN=[[(430,90),(500,170),(560,290)],[(880,330),(960,300),(1020,330)],[(650,560),(760,600),(870,590)],[(420,470),(520,540),(640,560)],[(660,60),(720,130),(860,170)],[(900,480),(930,560),(1010,620)]]
    def fn(P,N,C,l):
        mar=(P[:,1]<-.028)&(P[:,1]>YF-.0004)&(np.ptp(C/np.maximum(C.max(1),1e-3)[:,None],axis=1)<.12)&(C.max(1)>.12);u=P[:,0]/PX+UC;v=VB-(P[:,2]-Z0)/PX;n1,n2=Noise(5,.40)(P),Noise(6,(.22,.2,.40))(P);i=np.searchsorted(xs,P[:,0]);j=np.searchsorted(zs,P[:,2]);tint=1+.035*np.sin(i*2.3+j*4.1)+.03*n1+.02*n2;c=C*tint[:,None]
        m=np.zeros(len(P))
        for a_,b_,p,q,s in ST:m=np.maximum(m,s*np.exp(-((u-a_)/p)**2-((v-b_)/q)**2)*np.clip(1.0+.6*n2+.2*n1,.2,1.5))
        rim=im3([(320,520)])[0];e=np.exp(-np.maximum(poly2(*(lambda q:(q[0],q[1]))(loc(P.astype(np.float32))[:2]),im(HAIRO+[(33,520),(45,620),(100,668),(115,790),(58,955),(160,1005),(300,1026),(480,1018),(530,995),(505,840),(545,705),(597,545),(575,300)])),0)/9)*.55*np.clip(.6+.7*n2,0,1);m=np.maximum(m,e);c=c*(1-m[:,None])+lin('8d6a48')*m[:,None]*C.mean(1)[:,None]/lin('d3d2ce').mean()
        for w in VN:q=spline(np.array(w,float),40);dd=np.min(np.hypot(u[:,None]-q[None,:,0],v[:,None]-q[None,:,1]),1);c*=(1-.16*np.exp(-(dd/7)**2))[:,None]
        return np.where(mar[:,None],c,C)
    recolour('mon_shihuang',fn)
# ================================================================ 清华英烈碑
# rock read in the full-size original of 清華大學英烈碑.jpg (4032 px), crop 'q1': 310 px per metre, foot hidden by junipers (taken from mon_heroes_xsg1.jpg)
QX=lambda u:(np.asarray(u,float)-250)/315;QZ=lambda v:.19+(625-np.asarray(v,float))/315+.0014*np.maximum(168-np.asarray(v,float),0);     # the dome leans back and is seen shortened from below
rk=lambda p:[(float(QX(u)),float(QZ(v))) for u,v in p]
RO=rk([(66,700),(60,640),(54,590),(48,540),(45,470),(43,395),(50,378),(51,330),(46,250),(46,185),(54,132),(70,88),(92,57),(122,42),(160,39),(200,48),(236,66),(260,75),(288,70),(330,64),(372,62),(398,71),(415,93),(426,120),(434,152),(433,190),(428,235),(431,300),(438,370),(447,425),(456,480),(458,518),(450,552),(428,580),(398,602),(375,632),(364,665),(360,700)])
ZR,YR=3.16,2.36                                             # foot of the rock (top of its low kerb), middle of the rock
WM,HM,YC,ZC=8.60,.93,-3.05,.53                              # marble front: width, height; court: front edge, level
def heroes():
    n1,n4,n5=Noise(3,(.5,.5,.9)),Noise(11,(.11,.11,.13)),Noise(12,(.03,.03,.04));gr,gf,gd=Noise(8,(.060,.5,2.6)),Noise(9,(.028,.3,2.2)),Noise(10,(.05,.5,2.2));xe=float(QX(158));zb=float(QZ(168))
    _c=np.random.default_rng(7);JT=_c.uniform(0,1,(4096,3)).astype(np.float32);DT=_c.normal(size=(4096,3));DT=(DT/np.linalg.norm(DT,axis=1)[:,None]).astype(np.float32)
    def chips(P,cell,slope,seed=0):
        G=np.floor(P/cell).astype(np.int64);best=np.full(len(P),9e9,np.float32);o=np.zeros(len(P),np.float32)
        for i in np.ndindex(3,3,3):
            g=G+np.array(i)-1;h=(g[:,0]*73856093^g[:,1]*19349663^g[:,2]*83492791^seed*7919)&4095;v=P-((g+JT[h])*cell).astype(np.float32);l=np.einsum('ij,ij->i',v,v);m=l<best;best[m]=l[m];o[m]=np.einsum('ij,ij->i',v[m],DT[h[m]])
        return o*slope
    def front(x,z):
        """y of the front face: upright slab, dome sloping back above the brow line, right flank turning away"""
        a=sst(.42,.12,x);t=np.clip((z-zb-.02*np.sin(x*6))/.58,0,1.1);r=np.clip((z-1.66)/.56,0,1.1);q=np.maximum(x-.43,0);return -.33+a*(.012*sst(0,.04,t)+.33*t**1.6)+(1-a)*.24*r**2+1.25*q*q/(q+.05)+.04*np.exp(-((x-.16)/.10)**2)*sst(1.45,1.9,z)
    def sideL(x,y,z):return sst(-.50,-.60,x)*sst(.03,.12,y-front(x,z))*sst(.20,.08,y)
    def f(P):
        x,y,z=P[:,0],P[:,1]-YR,P[:,2]-ZR;Q=np.stack([x,y,z],1);d2=poly2(x,z,RO)+.004*n1(P);fr=front(x,z);ls=sideL(x,y,z);G=1-ls
        left=sst(xe+.008,xe-.008,x+.004*np.sin(z*5))*sst(zb+.02,zb-.03,z)*sst(.02,.10,z);fr=fr-.026*left
        gm=G*sst(.44,.25,x)*(.45+.55*sst(.06,-.10,x));w=gm*(.0042*gr(Q)+.0024*gf(Q)-.0075*np.maximum(gd(Q)-.95,0))            # bedding seen on edge: fine grooves, going on over the dome
        w=w+G*sst(.0,.25,x)*(chips(P*A(1,1,.8),.34,.075,2)+.0035*n4(P))+.0009*n5(P)+ls*np.clip(chips(P*A(1,1,.75),.26,.22)+chips(P*A(1,1,.8),.11,.17,1)+.004*n4(P),-.024,.020)
        bk=.30-.05*sst(.8,2.,z)+.02*n1(P);d=smax(d2,np.maximum(fr-y,y-bk)*.96,.045)
        cr=.016*np.exp(-((x-xe-.007-.004*np.sin(z*9))/.007)**2)*sst(zb,zb-.1,z)*sst(.35,.5,z)*(y<0)
        return np.maximum(d-w+cr,-(z+.05))
    R=sculpt(f,(-.80,YR-.44,ZR-.04),(.80,YR+.42,ZR+2.34),.0062)
    X=lambda p:R.cast([(x,0,z+ZR) for x,z in rk(p)])
    for p,w,d in(([(352,322),(362,360),(384,392),(396,428)],.010,.009),([(300,150),(325,185),(345,240),(350,300)],.008,.006),([(412,250),(404,320),(416,390),(410,470)],.012,.010),([(120,175),(122,280),(118,400),(124,560)],.006,.010),([(88,172),(90,300),(86,430),(92,600)],.006,.010),([(222,150),(220,215),(224,262)],.006,.008),([(140,45),(138,110),(141,168)],.006,.006),([(180,50),(184,110),(190,165)],.005,.005)):
        R.stroke(X(p),w,d,'cut' if w<.007 else 'groove',taper=(.2,.2),ref=(0,-1,0))
    # letters: cast brass, standing on the stone (xsg1 shows their thickness and shadow)
    b=B('l');import a_monuments as MO;MO.L=2;LP=(('祖國兒女',((293,298),(293,371),(295,448),(288,524))),('清華英烈',((210,297),(207,367),(207,443),(207,517))))
    for col,cx in LP:
        for ch,(u,v) in zip(col,cx):
            (x,z),=rk([(u,v)]);G,T,_=MO.glyph(ch,'xing',1);G=np.asarray(G)*.195;h=R.cast([(x+q[0]*.8,0,z+ZR+q[1]*.8) for q in G[::max(1,len(G)//40)]]);Am=np.c_[h[:,0],h[:,2],np.ones(len(h))];w=np.linalg.lstsq(Am,h[:,1],rcond=None)[0];r_=h[:,1]-Am@w
            back=lambda q:float(w@[q[0]+x,q[1]+z+ZR,1.]);yf=min(-.010,float(r_.min())*.7-.008);E={};T=np.asarray(T)
            for t in T:
                for a_,b_ in((0,1),(1,2),(2,0)):E[(t[a_],t[b_])]=1
            for t in T:b.face([(G[k][0]+x,back(G[k])+yf,G[k][1]+z+ZR) for k in t],'m_brass')
            for (a_,b_) in E:   # rim: a little wider at the foot, the soft arris of a casting
                if (b_,a_) in E:continue
                p,q=G[a_],G[b_];n_=np.array([q[1]-p[1],p[0]-q[0]]);n_=n_/max(np.linalg.norm(n_),1e-9)*.0022
                b.face([(p[0]+n_[0]+x,back(p)+.012,p[1]+n_[1]+z+ZR),(q[0]+n_[0]+x,back(q)+.012,q[1]+n_[1]+z+ZR),(q[0]+x,back(q)+yf,q[1]+z+ZR),(p[0]+x,back(p)+yf,p[1]+z+ZR)],'m_brassd')
    fl=B('q')
    for _,cx in LP:
        for u,v in cx:(x,z),=rk([(u,v)]);y=float(R.cast([(x,0,z+ZR)])[0,1])-.02;s=.066;fl.face([(x-s,y,z+ZR),(x,y,z+ZR-s),(x+s,y,z+ZR),(x,y,z+ZR+s)],'m_brass')
    LT=Two(b,fl,{'m_brass':'c8a83a','m_brassd':'5a4618'},9)
    # rock colours, placed as in q1 (u,v = pixels of that crop)
    x,y,z=R.P[:,0],R.P[:,1]-YR,R.P[:,2]-ZR;R.paint('413c37',cav=.85,edge=.16,var=.07,dark='262220',seed=4,cs=(.010,.03));Pf=np.stack([x,y,z],1).astype(np.float32);u=x*315+250;v=625-(z-.19)*315;v=np.where(v<168,168-(168-v)/1.441,v);ls=sideL(x,y,z);fr_=np.clip(-R.N[:,1]*2,0,1)*(1-ls)
    s1,s2,s3=Noise(61,(.036,.6,3.4))(Pf),Noise(62,(.017,.6,2.4))(Pf),Noise(63,(.09,.6,3.2))(Pf);b1,b2=Noise(64,(.12,.12,.16))(Pf),Noise(65,(.035,.035,.045))(Pf);up=sst(172,150,v)*sst(330,280,u)
    band=lambda ctr,hw,soft=.30:sst(0,soft,1-np.abs(u-np.interp(v,*ctr))/hw+.30*b1+.22*b2)
    R.tone('5c4933',.8*band(((280,620),(208,205)),50)*sst(250,330,v)*np.clip(.65+.35*s1+.2*s2,0,1)*fr_);R.tone('524c45',.55*up*np.clip(.6+.4*s1,0,1))
    stk=np.clip(.45+.85*s1+.6*s2+.3*s3,0,1)*sst(275,225,u)*(1-.55*band(((280,620),(208,205)),50)*sst(250,330,v));R.tone('110f0e',.97*stk*fr_*np.where(up>.5,.42,1.));R.tone('29251f',.55*np.clip(1.-np.abs(v-185)/28,0,1)*sst(290,250,u)*fr_)
    R.tone('5e5240',.75*sst(388,408,u+10*b1)*sst(120,200,v)*(1-ls)*np.clip(.8+.3*b1,0,1));R.tone('1f1d1c',.93*band(((160,250,330,400,480,560),(362,366,362,378,392,396)),30)*sst(140,190,v)*sst(585,530,v)*fr_)
    R.tone('8f8c83',.90*band(((225,300,400,500,600),(334,322,312,304,314)),44,.35)*sst(205,262,v)*fr_*np.clip(.85+.25*s2,0,1));R.tone('4a443d',.45*band(((225,300,400,500,600),(334,322,312,304,314)),44)*np.clip(s2-.5,0,1)*fr_)
    for cu,cv,ra in((352,90,20),(332,128,13),(372,122,10),(380,312,15),(386,424,11),(362,64,14),(308,110,9)):R.tone('9b988f',.8*np.clip(1.15-np.hypot(u-cu,(v-cv)*1.1)/ra+.5*b2+.25*b1,0,1)*(1-ls))
    R.tone('54402f',.9*ls*np.clip(.65+.45*b1,0,1));R.tone('2e2420',ls*np.clip(-.1-.6*b1+.35*b2,0,.8));R.tone('6b5844',ls*np.clip(.6*Noise(66,.2)(Pf)-.35,0,.5));R.tone('4a4038',.55*np.clip(R.N[:,1]*2,0,1));R.tone('3a332c',.5*sst(.30,.0,z))
    # ---- masonry: true planes, tint per block only
    b=B('m');jt=.003
    def course(x0,x1,n,y0,y1,z0,z1,m,c=.005,skip='',ph=0.):
        """a row of blocks with open joints; m: material names used in turn"""
        w=(x1-x0)/n;e=sorted(set(round(v_,5) for v_ in [x0]+[x0+w*(i+ph) for i in range(0 if ph else 1,n)]+[x1]))
        for i,(p,q) in enumerate(zip(e,e[1:])):slab(b,p+jt,q-jt,y0,y1,z0,z1,m[(i*7+int(z0*10))%len(m)],c,skip)
    G1=['m_g1','m_g2','m_g3'];G2=['m_p1','m_p2','m_p3'];MW=['m_w1','m_w2','m_w3'];MC=['m_c1','m_c2'];h=WM/2;WF=5.55
    b.box(-WF+.01,WF-.01,YC+.02,YC+.3,0,ZC-.02,'m_joint','nse');course(-WF,WF,15,YC-.012,YC+.2,0,.115,['m_f1','m_f2'],.005,'b',.5);course(-WF,WF,15,YC,YC+.2,.12,ZC-.075,G2,.006,'b')
    for i in range(10):x0=-WF+1.11*i;slab(b,x0+.002,x0+1.108,YC-.020,YC+.42,ZC-.072,ZC,G2[i%3],.006)
    # drip stains under the edge of the front step: strips that fade downwards (coloured in fn)
    r=np.random.default_rng(31);YD=YC-.0016
    w=WF*2/15
    for k in range(15):   # a skin over the whole block front: dark under the coping, fading at an uneven depth
        e=np.linspace(-WF+w*k+.010,-WF+w*(k+1)-.010,11)+np.r_[0,r.uniform(-.018,.018,9),0];l=np.clip(r.lognormal(-2.35,.55,11),.035,.27);zt_,zl=ZC-.0815,.1265
        for a,c,la,lc in zip(e,e[1:],l,l[1:]):b.face([(a,YD,zt_-la),(c,YD,zt_-lc),(c,YD,zt_),(a,YD,zt_)],'m_drip');b.face([(a,YD,zl),(c,YD,zl),(c,YD,zt_-lc),(a,YD,zt_-la)],'m_drip')
    for j in range(7):   # paving of the court, half bond
        y0=YC+.42+(-YC-.42)/7*j;y1=YC+.42+(-YC-.42)/7*(j+1);xs=sorted(set([-WF]+[v_ for v_ in (-WF+.74*(i+(.5 if j%2 else 0)) for i in range(1,16)) if v_<=WF]+[WF]))
        for i,(p,q) in enumerate(zip(xs,xs[1:])):
            if q-p>.05:b.face([(p+.002,y0+.002,ZC-.001),(q-.002,y0+.002,ZC-.001),(q-.002,y1-.002,ZC-.001),(p+.002,y1-.002,ZC-.001)],['m_v1','m_v2','m_v3'][(i*5+j*3)%3])
    b.face([(-WF,YC+.42,ZC-.006),(WF,YC+.42,ZC-.006),(WF,0,ZC-.006),(-WF,0,ZC-.006)],'m_joint')
    for s in(-1,1):b.face([(s*WF,YC,0),(s*WF,-1.3,0),(s*WF,-1.3,ZC-.006),(s*WF,YC,ZC-.006)][::s],'m_p2')
    z1=ZC+HM;b.box(-h+.01,h-.01,.015,.05,ZC,z1-.1,'m_joint','n');course(-h,h,13,0,.05,ZC,z1-.105,MW,.004);course(-h,h,6,-.035,.90,z1-.10,z1,MC,.012,'b')
    yb,yt=.86,1.36;zb_,zp,zc,zt=z1,z1+.27,z1+1.12,z1+1.31;hb=3.68;hp=2.70;b.box(-hb+.02,hb-.02,yb+.02,yt,zb_,zc,'m_joint','n')
    course(-hb,hb,9,yb,yb+.05,zb_,zp-.003,G1,.004);[course(s*hp if s>0 else -hb,hb if s>0 else -hp,1,yb,yb+.05,z_,z_+.42,G1,.004) for s in(-1,1) for z_ in(zp,zp+.424)];slab(b,-hp+.003,hp-.003,yb+.012,yb+.05,zp+.002,zc-.002,'m_black',.004,'',0)
    course(-hb-.02,hb+.02,6,yb-.03,yt,zc+.003,zt,G1,.012)
    ye=3.02     # side walls of the bed (mon_heroes_xsg6): granite, broad coping
    for s in(-1,1):
        for j in range(3):
            y0=yt+(ye-yt)/3*j;y1=yt+(ye-yt)/3*(j+1);x0,x1=sorted((s*(hb+.02),s*(hb-.40)));b.box(x0,x1,y0+.003,y1-.003,zc+.003,zt,G1[(j+s)%3],'b');xw=s*hb;[b.face([(xw,y0+.003,q),(xw,y1-.003,q),(xw,y1-.003,w_),(xw,y0+.003,w_)][::s],G1[(j+k)%3]) for k,(q,w_) in enumerate(((1.105,1.65),(1.655,2.20),(2.205,zc)))]
    # dark brick wings: forward from the ends of the marble, then a corner and outwards (full-size original)
    WP=[(h+.02,.03),(4.44,-1.32),(WF,-1.36)];zw=ZC+HM+.10;C=13
    for s in(-1,1):
        for a0,a1,nb in((WP[0],WP[1],6),(WP[1],WP[2],5)):
            a0,a1=np.array(a0),np.array(a1);Lw=np.linalg.norm(a1-a0);u_=(a1-a0)/Lw;nr=np.array([u_[1],-u_[0]]) if a0[1]>-1 else np.array([u_[1],-u_[0]]);P3=lambda t,o,z_:(s*(a0[0]+u_[0]*t+nr[0]*o),a0[1]+u_[1]*t+nr[1]*o,z_);want=np.array([s*nr[0],nr[1],0.])
            def fc(p,m,w_=None):n_=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]));b.face(p if n_@(want if w_ is None else w_)>0 else p[::-1],m)
            for k in range(C):
                q0=ZC+(zw-.115-ZC)/C*k;q1=ZC+(zw-.115-ZC)/C*(k+1)
                for i in range(nb+k%2):t0=max(0,(i-(k%2)*.5)*Lw/nb)+.003;t1=min(Lw,(i+1-(k%2)*.5)*Lw/nb)-.003;fc([P3(t0,.004,q0+.003),P3(t1,.004,q0+.003),P3(t1,.004,q1-.003),P3(t0,.004,q1-.003)],['m_b1','m_b2','m_b3'][(i*5+k*3)%3])
            fc([P3(0,0,ZC),P3(Lw,0,ZC),P3(Lw,0,zw),P3(0,0,zw)],'m_bj');nc=int(Lw/.058)
            for i in range(nc):t0,t1=Lw/nc*i+.002,Lw/nc*(i+1)-.002;fc([P3(t0,.008,zw-.112),P3(t1,.008,zw-.112),P3(t1,.008,zw),P3(t0,.008,zw)],['m_b2','m_b3','m_b1'][i%3])
            fc([P3(0,.008,zw),P3(Lw,.008,zw),P3(Lw,-.24,zw),P3(0,-.24,zw)],'m_b2',np.array([0,0,1.]))
        b.face([(s*WF,-1.36,0),(s*WF,-1.12,0),(s*WF,-1.12,zw),(s*WF,-1.36,zw)][::s],'m_b3')
    for (p,q,r_,t_) in((-.94,.94,YR-.58,YR-.46),(-.94,.94,YR+.42,YR+.54),(-.94,-.82,YR-.46,YR+.42),(.82,.94,YR-.46,YR+.42)):b.box(p,q,r_,t_,ZR-.35,ZR+.02,'m_c1','b')      # low kerb under the rock, gravel
    b.face([(-.82,YR-.46,ZR),(.82,YR-.46,ZR),(.82,YR+.42,ZR),(-.82,YR+.42,ZR)],'m_grav')
    # left end of the panel wall: flat bedded grey slabs piled in steps (original, left of the wreath)
    r=np.random.default_rng(6)
    def pile(x0,x1,y0,y1,z0,z1,lay,m,tilt=0.,und=1.):
        """one stone: broken angular plan, split into beds that stand in and out; und < 1: narrower towards its foot"""
        n=9;ang=np.arange(n)*2*math.pi/n+r.uniform(-.28,.28,n);cx,cy=(x0+x1)/2,(y0+y1)/2;R0=[(cx+(x1-x0)/2*np.clip(1.2*math.cos(t),-1,1)*r.uniform(.78,1.06),cy+(y1-y0)/2*np.clip(1.2*math.sin(t),-1,1)*r.uniform(.72,1.06)) for t in ang];ze=np.r_[z0,z0+(z1-z0)*np.sort((np.arange(1,lay)+r.uniform(-.3,.3,lay-1))/lay),z1];ty=r.uniform(-.10,.10)
        for i,(q0,q1) in enumerate(zip(ze,ze[1:])):
            k=(und+(1-und)*(i+1)/lay)*r.uniform(.90,1.06);jx=r.uniform(-.02,.02);sh=lambda K,l:[(cx+jx+(p-cx)*K*(1+l*r.uniform(-1,1)),cy+(q-cy)*K*(1+l*r.uniform(-1,1))) for p,q in R0];pb=sh(k*r.uniform(.90,.98),.04);pl=sh(k,.05);pt=[(cx+(p-cx)*.94,cy+(q-cy)*.94) for p,q in pl];zz_=lambda p,z_:z_+tilt*(p[0]-cx)+ty*(p[1]-cy);h1=q0+(q1-q0)*.72;hs=[h1+r.uniform(-.12,.12)*(q1-q0) for _ in range(n)]
            for j in range(n):
                a,c=pl[j],pl[(j+1)%n];a0,c0=pb[j],pb[(j+1)%n];d,e=pt[j],pt[(j+1)%n];ha,hc=hs[j],hs[(j+1)%n];mm=m[(i+(j*5)%3)%len(m)];b.face([(*a0,zz_(a0,q0)),(*c0,zz_(c0,q0)),(*c,zz_(c,hc))],mm);b.face([(*a0,zz_(a0,q0)),(*c,zz_(c,hc)),(*a,zz_(a,ha))],mm);b.face([(*a,zz_(a,ha)),(*c,zz_(c,hc)),(*e,zz_(e,q1))],'m_s3' if (i+j)%3 else mm);b.face([(*a,zz_(a,ha)),(*e,zz_(e,q1)),(*d,zz_(d,q1))],'m_s3' if (i+j)%3 else mm)
            b.face([(*p,zz_(p,q1)) for p in pt],'m_s3');b.face([(*p,zz_(p,q0)) for p in pb][::-1],'m_s2')
    pile(-5.0,-4.42,.25,.80,1.38,1.70,2,['m_s1','m_s4'],-.05);pile(-4.55,-3.74,.30,.95,1.38,1.82,2,['m_s1','m_s4','m_s1']);pile(-4.22,-3.74,.40,.95,1.78,2.14,1,['m_s1']);pile(-4.80,-4.12,.33,.95,1.79,2.06,4,['m_s2','m_s4','m_s2'],.05,.85);pile(-4.55,-3.70,.28,1.0,2.08,2.46,5,['m_s4','m_s1','m_s2'],.16,.66);pile(-5.05,-4.45,.95,1.5,1.50,1.95,2,['m_s1','m_s4'],.06)
    fb=B('f');bx=lambda *a_:fb.box(*a_[:6],a_[6],a_[7]);bx(-WF,WF,YC,YC+.4,0,ZC,'m_p1','n');fb.face([(-WF,YC,ZC),(WF,YC,ZC),(WF,0,ZC),(-WF,0,ZC)],'m_v1');[fb.face([(s*WF,YC,0),(s*WF,0,0),(s*WF,0,ZC),(s*WF,YC,ZC)][::s],'m_p2') for s in(-1,1)]
    for i in range(4):bx(-h+h/2*i,-h+h/2*(i+1),0,.9,ZC,z1-.1,MW[i%3],'n')
    bx(-h,h,-.03,.9,z1-.1,z1,'m_c1','nt');bx(-hb,hb,yb,yt,z1,zt,'m_g1','nt');bx(-hp,hp,yb-.012,yb,zp,zc,'m_black','n');bx(-4.5,-3.7,.4,1.0,1.46,2.4,'m_s1','ntw')
    for s in(-1,1):
        bx(min(s*hb,s*(hb-.4)),max(s*hb,s*(hb-.4)),yt,ye,z1,zt,'m_g3','te' if s>0 else 'tw')
        for p,q in zip(WP,WP[1:]):k=[(s*p[0],p[1],ZC),(s*q[0],q[1],ZC),(s*q[0],q[1],zw),(s*p[0],p[1],zw)];fb.face(k,'m_b2');fb.face(k[::-1],'m_b2')
    MS=Two(b,fb,{'m_joint':'3f3d3a','m_g1':'6d6d6e','m_g2':'757576','m_g3':'676869','m_p1':'65625c','m_p2':'6b6862','m_p3':'5f5c56','m_f1':'43413c','m_f2':'4a4842','m_drip':'3f382f','m_w1':'9e9b9a','m_w2':'979493','m_w3':'a5a2a1','m_c1':'69665f','m_c2':'625f59','m_v1':'6f6d6a','m_v2':'757370','m_v3':'696764','m_black':'060607','m_b1':'313235','m_b2':'3a3b3e','m_b3':'2a2b2e','m_bj':'4b4a48','m_grav':'96928a','m_s1':'64645f','m_s2':'3f3f3d','m_s3':'777771','m_s4':'52524f'},.45)
    # name panel: rows of generic chisel marks in the photo's layout (a heading of two columns on the right, about 45 name columns, a short group on the left)
    b=B('t');yy=yb+.0095;zz=lambda v_:zc-.02-(zc-zp)*v_
    def mark(x,z,s,m,two=True):
        for dx,dz,l,t,sl in(((-.12,.18,.62,.13,.15),(.10,-.20,.55,.13,1.25)) if two else ((0,0,.8,.24,.5),)):
            e=np.array([l*math.cos(sl),l*math.sin(sl)])*s*.5;o=np.array([-e[1],e[0]])/np.hypot(*e)*t*s*.5;c=np.array([x+dx*s,z+dz*s]);b.face([(c[0]+k[0],yy,c[1]+k[1]) for k in(-e-o*.4,e-o,e+o*.4,-e+o)],m)
    r=np.random.default_rng(9)
    for i in range(2):[mark(2.62-.085*i,zz(.10+.045*k),.036,'m_gold') for k in range(17 if i==0 else 14)]
    for i in range(45):
        x_=2.36-.0915*i;[mark(x_,zz(.075+.052*k),.034,'m_gold') for k in range(3)];[mark(x_,zz(.27+.030*k),.014,'m_goldd',False) for k in range(int(r.integers(9,21)))]
    for i in range(3):[mark(-2.36-.075*i,zz(.62+.045*k),.020,'m_goldd') for k in range(6 if i<2 else 4)]
    TX=Two(b,B('q2'),{'m_gold':'847240','m_goldd':'5a5036'},9)
    # ---- earth of the bed rising to the rock, brown bank behind the wings; it ends at y 3.6 (a willow and the path are behind)
    N5,N6,N7=Noise(41,1.1),Noise(42,.16),Noise(45,.10)
    def zg(x,y):
        ax=np.abs(x);bed_=2.62+.54*sst(1.3,1.95,y)*sst(3.4,1.2,ax);bank=(1.42+.12*sst(-1.,.4,y)+.95*sst(.5,2.7,y)*np.where(x>0,1.,.75))*sst(5.58,5.36,ax);g=np.where(ax<hb-.2,np.where(y>1.2,bed_,0),np.where((ax>4.50)|(y>.12),bank,0));return g*sst(3.62,3.0,y)
    def earth(P):
        x,y,z=P.T;g=zg(x,y);ax=np.abs(x);return np.maximum((z-g+.14*sst(.6,.0,g)-.030*N5(P*A(1,1,0))-.014*N6(P)-.006*N7(P))*.62,np.maximum(np.where(ax<hb,1.30-y,np.where(ax>4.52,-1.12-y,.12-y)),-z+.02))
    EA=sculpt(earth,(-5.6,-1.2,0),(5.6,3.75,3.45),.028);EA.paint('50473c',cav=.5,var=.12,dark='332b22',seed=8,cs=(.04,.1));EA.tone('655b4c',np.clip(.35*Noise(43,.4)(EA.P),0,.4));EA.tone('4c5038',np.clip(.4*Noise(44,.6)(EA.P)-.15+.35*sst(2.9,3.4,EA.P[:,1]),0,.6))
    q_=np.random.default_rng(23);Dn=q_.normal(size=(26,3));Dn/=np.linalg.norm(Dn,axis=1)[:,None];Dd=q_.uniform(.88,1.08,26)
    def stone(P):   # the upright boulder on the right bank, half a metre: flat breaks all round
        q=(P-A(4.63,.42,1.80))@Ry(-7);w=1-.42*np.clip((q[:,2]+.12)/.46,0,1);e=np.stack([q[:,0]/w/.27,q[:,1]/w/.21,q[:,2]/.36],1).astype(np.float32);return (np.max(np.stack([e@A(*n_)-d_ for n_,d_ in zip(Dn,Dd)]),0)*.19).astype(np.float32)-.005*N7(P)-.0025*n5(P)
    BO=sculpt(stone,(4.15,.05,1.3),(5.15,.8,2.35),.010);BO.paint('79746a',cav=.7,var=.12,edge=.15,dark='3e3a33',streak=.25,cs=(.015,.04));BO.tone('928e85',np.clip(.5*Noise(46,.15)(BO.P)-.1,0,.6));BO.tone('5c554a',np.clip(.5*Noise(47,.2)(BO.P)-.1,0,.6))
    # creeping junipers: low clumps of thin arching sprays, all leaning forward and outwards
    r=np.random.default_rng(12);JB=[]
    for i in range(36):x_=-3.2+6.4*(i+.5)/36+r.normal(0,.07);JB.append((x_,1.62+r.uniform(0,.24),r.uniform(.20,.30)))
    for i in range(22):s=-1 if i%2 else 1;JB.append((s*r.uniform(1.15,3.0),r.uniform(1.95,2.85),r.uniform(.22,.32)))
    JB=[(x_,y_,float(zg(np.array([x_]),np.array([y_]))[0]),s) for x_,y_,s in JB]
    ju=B('q3')      # far level: a low green tuft each
    for x_,y_,z_,s in JB:
        q=[(x_-s*1.2,y_-s*.8,z_),(x_+s*1.2,y_-s*.8,z_),(x_+s*1.2,y_+s*.8,z_),(x_-s*1.2,y_+s*.8,z_)];tp=(x_,y_-.05,z_+s*.62);[ju.face([q[k],q[(k+1)%4],tp],'m_j2') for k in range(4)]
    JR=[];b=B('j');MJ=['m_j1','m_j2','m_j3']
    def leaf(p,m):n_=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0]));b.face(p if n_[2]-n_[1]>0 else p[::-1],m)
    for x_,y_,z_,s in JB:
        for k in range(13 if y_<1.9 else 5):
            a=r.uniform(-2.7,.1) if r.random()<.75 else r.uniform(0,math.pi);d=np.array([math.cos(a),math.sin(a),0.]);t=np.array([-d[1],d[0],0.]);p=np.array([x_,y_,z_])+d*s*r.uniform(.0,.75)+t*s*r.uniform(-.5,.5)+np.array([0,0,s*.08]);Ls=r.uniform(.30,.55);hi=r.uniform(.40,.85);m=MJ[int(r.integers(3))];bow=r.uniform(-.2,.2);fi=r.uniform(-.9,.9);wv=t*math.cos(fi)+np.array([0,0,math.sin(fi)]);i0=len(b.f)
            S_=lambda q:p+(d*q+t*bow*q*q)*Ls+np.array([0,0,Ls*hi*(1.35*q-.95*q*q)])                      # a feather: up, over and drooping at the tip
            A0,A1,A2=S_(0),S_(.5),S_(1.);leaf([tuple(A0-wv*.004),tuple(A1-wv*.005),tuple(A1+wv*.005),tuple(A0+wv*.004)],m);leaf([tuple(A1-wv*.005),tuple(A2),tuple(A1+wv*.005)],m)
            for n_i in range(16):   # needles on both sides, shorter towards the tip
                q0=.10+.86*n_i/16;g=1 if n_i%2 else -1;A0=S_(q0);dq=S_(q0+.05)-A0;dq/=np.linalg.norm(dq);l=Ls*(.25*(1-q0)**.6+.05)*r.uniform(.8,1.2);T_=A0+(dq*.80+wv*g*.62)*l+np.array([0,0,l*.10]);leaf([tuple(A0-dq*.0075),tuple(A0+dq*.0095),tuple(T_)],m)
            JR+=[z_]*(3*(len(b.f)-i0+1))
    JN=Two(b,ju,{'m_j1':'65785a','m_j2':'596c4f','m_j3':'728466'},9);JC=np.repeat(JN.tris()[2],3,0);JZ=np.array(JR)
    EA.tone('3d4531',np.clip(1.35-np.min(np.stack([np.hypot((EA.P[:,0]-q[0])/1.4,EA.P[:,1]-q[1])/q[3] for q in JB]),0),0,.75)*sst(2.3,2.6,EA.P[:,2]))
    R.keep=.18+1.0*np.clip(-R.N[:,1]*1.5,0,1)+.35*sideL(R.P[:,0],R.P[:,1]-YR,R.P[:,2]-ZR)
    cnt=[len(k_.tris()[0]) for k_ in(MS,LT,TX,JN)];bud=43700-sum(cnt);share([(R,bud-2100),(EA,1500),(BO,600)]);print('hard',cnt,'sculpted',bud);save('mon_heroes',[R,EA,BO,MS,LT,TX,JN],bud,850,ao=.45,ao_r=.30)
    def fn(P,N,C,l):
        C=C.copy()
        if l:
            k=np.where(np.abs(P[:,1]-YD)<4e-4)[0];tn=np.array([lin(q) for q in('65625c','6b6862','5f5c56')])[(np.floor((P[k][:,0]+WF)/(WF*2/15)).astype(int)*5)%3];zk=P[k][:,2];C[k]=tn*np.where(zk>ZC-.083,.17,np.where(zk<.13,.84,.93))[:,None]      # drip stains
            nj=cnt[3]*3;C[-nj:]=JC*np.clip(.55+.9*(P[-nj:,2:3]-JZ[:,None]),.55,1.15)      # sprays: darker at the root, no occlusion speckle
            g=(P[:,2]>ZR+.3)&(C[:,0]>C[:,2]*3.)&(np.abs(P[:,0])<.5)&(P[:,1]<YR);q=np.clip(.30+.55*Noise(55,(.05,.05,.07))(P)+.25*Noise(56,.02)(P),0,1);C[g]=(C*(1-.6*q[:,None])+lin('6a5422')*.6*q[:,None])[g]      # worn gilding
        return C
    recolour('mon_heroes',fn)
    f_=DIR+'mon_heroes'+('_draft' if DRAFT else '')+'.npz';z_=dict(np.load(f_));nj=cnt[3]*3;N_=z_['N1'];q=N_[-nj:]*.35+np.array([0,-.55,.80]);q/=np.linalg.norm(q,axis=1)[:,None];N_[-nj:]=q;z_['N1']=N_.astype('f4');np.savez_compressed(f_,**z_)     # sprays are lit as one soft mass, not as single blades
if __name__=='__main__':
    if 'shihuang' in sys.argv:shihuang()
    if 'heroes' in sys.argv:heroes()
