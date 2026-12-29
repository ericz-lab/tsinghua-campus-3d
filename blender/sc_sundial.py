"""日晷, class of 1920 (mon_sundial). Dimensions solved from two photographs (official_sundial_view.jpg, 2021年清華日晷霧景.jpg) with a camera fit; ornament traced from the full-size fog photograph. See research/sc_sundial.md.
Courses, plinth and cap are true planes with small chamfers; petals, ribbons, volutes and pearls are laid on the faces as strips along their own lines (sc_crisp.py), the same on all four faces."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_crisp import *
from mathutils import Matrix
Z0=.08;r2=math.sqrt(.5);W=Soup(42);Fl=Soup(42);X_=[0]                       # W: everything carved, Fl: grounds (occlusion there is set by hand: their corners lie under the ornament)
ST='b6b1a4';GR='b0ab9f';DK='6d675c';DK2='8d867a';TAN='a88a5c';TAN2='a57f4c';NN=[Noise(s,w) for s,w in((1,.30),(2,.05),(3,.016),(4,(.035,.035,1.4)),(5,(.012,.012,.9)))];rg=np.random.default_rng(5)
def stone(P,base=ST,fine=.10,st=.16):
    """grey-white marble: clouds, thin rain streaks"""
    s=P.shape;q=P.reshape(-1,3);c=np.tile(lin(base),(len(q),1));c*=(1+.09*NN[0](q)+.07*NN[1](q)+fine*np.clip(NN[4](q),-1,1)*.6)[:,None];t=np.clip(NN[3](q)*.7+NN[4](q)*.35-.25,0,1)*st*3.2;c+=(lin('7a7468')-c)*np.clip(t,0,.7)[:,None];t=np.clip(-NN[0](q*.8)-.5,0,1)*.35;c+=(lin('d6d2c8')-c)*t[:,None];return c.reshape(s)
# ---------------------------------------------------------------- 1 courses: square moulding with chips. c: small chamfer of the upright arris
def course(prof,n,c=.0035,chips=(),st=.07,S=W,base=ST,top=None,cham=None):
    prof=np.asarray(prof,float);h,z=prof.T;ch=np.full(len(h),c) if cham is None else np.asarray(cham,float)
    for r in range(4):
        u=np.linspace(-1,1,n+1);u=u+np.r_[0,rg.uniform(-.25,.25,n-1)*2/n,0]
        for (rr,u0,w,rows,dh,dz) in chips:
            if rr==r:u=np.r_[u[np.abs(u-u0)>w*.62],u0-w/2,u0-w*.18,u0+w*.24,u0+w/2]
        u=np.sort(u);ue=h-ch;P=np.stack([ue[:,None]*u,np.repeat(-h[:,None],len(u),1),np.repeat(z[:,None],len(u),1)],-1)
        for (rr,u0,w,rows,dh,dz) in chips:
            if rr==r:
                k=np.abs(u-u0)<w*.3
                for i in rows:P[i,k,1]+=dh*rg.uniform(.7,1.2,k.sum());P[i,k,2]+=dz*rg.uniform(.7,1.2,k.sum())
        a=P[:,-1];b=np.stack([h,-ue,z],1);R=Rz(90*r).astype(float).T;C=stone(P@R+r*3,base,st=st)
        if top is not None:C=C+(lin(top[0])-C)*(np.clip((P[:,:,2]-top[1])/.002,0,1)*top[2])[:,:,None]
        S.grid(P@R,C);Q=np.stack([a,b],1)@R;S.grid(Q,stone(Q,base,st=st))
Lc=lambda pts,k=4:spline(pts,k*(len(pts)-1)+1).tolist()
course([(.506,-.004),(.506,.017),(.5035,.0195)]+Lc([(.4985,.025),(.4975,.032),(.5035,.040),(.5065,.047),(.505,.055),(.4985,.0615)],1)+[(.4925,.0635)],8,chips=[(0,.72,.05,(1,2),.007,.0),(1,-.55,.035,(1,2),.005,0),(1,.30,.05,(1,2),.006,0),(3,.2,.04,(1,2),.006,0),(2,-.4,.05,(1,2),.006,0)])
course([(.4905,.0635),(.491,.0655),(.491,.1255),(.489,.1275),(.482,.1285),(.482,.134)],10,chips=[(0,-.86,.03,(2,3),.005,-.004),(1,.62,.035,(2,3),.005,-.004)])
course([(.476,.202),(.4685,.2022),(.4685,.2095),(.4665,.2115)]+Lc([(.461,.2135),(.4555,.219),(.4535,.227)],2)+[(.4525,.230),(.4525,.3005),(.4505,.303),(.446,.303)],10,chips=[(1,-.985,.03,(7,8,9),.006,0)])
course([(.470,.376),(.4815,.3765),(.4815,.3805),(.485,.381),(.487,.383),(.487,.4595),(.4835,.4635),(.30,.4665)],10,chips=[(1,-.93,.06,(5,6),.012,-.006),(0,.35,.035,(5,6),.007,-.006),(0,-.62,.05,(5,6),.006,-.005),(1,.45,.03,(5,6),.007,-.005),(2,.1,.05,(5,6),.008,-.006),(3,-.5,.04,(5,6),.008,-.006),(1,.86,.045,(5,6),.009,-.007)],top=('8f897d',.4632,.75))
# ---------------------------------------------------------------- 2 the petal bands
def band(curve):
    p=spline(curve,40);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.gradient(p,l,axis=0);n=np.stack([t[:,1],-t[:,0]],1);f=lambda s,y:np.interp(s,l,y)
    def at(r):
        R=Rz(90*r).astype(float).T;return lambda U,s,d:np.stack([U,-(f(s,p[:,0])+d*f(s,n[:,0])),f(s,p[:,1])+d*f(s,n[:,1])],-1)@R
    return at,l[-1],p
def petal(at,uc,pit,L,up,a,E,D,mid,tilt=0.):
    half=[(1,1.02),(1,.90),(.98,.30),(.78,.07),(.44,.03),(.17,.12),(0,.25)];q=nr(half+[(-x,t) for x,t in half[-2::-1]]);n=len(q);k=len(half)-1;G=[];dp=[]
    for e,d in zip(E,D):
        x=q[:,0]*(a-e);t=q[:,1]+np.where(q[:,1]<.4,e/L*np.where(np.abs(q[:,0])<.1,1.5,1),0);dd=np.full(n,d);dd[[0,-1]]=-.003;s=t*L if not up else (1-t)*L;G.append(at(uc+x,s,dd+tilt*x/a));dp.append(np.full(n,1. if d<.0025 else 0.))
    G=np.stack(G);C=stone(G+uc*7,ST,st=.05);C=C+(lin(DK2)-C)*(np.stack(dp)*.38)[:,:,None];W.grid(G,C,flip=not up)
    m=np.maximum(q[:k,1],.25+E[-1]*1.5/L+.025*(k-np.arange(k)));m[0]=1.02;M=at(np.full(k,uc),(m if not up else 1-m)*L,np.r_[-.003,np.full(k-1,mid)]);g=G[-1];Z=np.stack([np.vstack([g[:k],g[k:k+1]]),np.vstack([M,g[k:k+1]]),np.vstack([g[:k:-1],g[k:k+1]])],1);W.grid(Z,stone(Z+uc*7,ST,st=.05),flip=not up)
for cur,up,n,H,a_,E,D,mid,tilt in(([(.482,.1315),(.4865,.142),(.4895,.156),(.4895,.170),(.486,.184),(.478,.196),(.470,.203)],False,14,.4855,.985,(0,.0028,.0058,.0088),(-.003,.0062,.0018,.0074),.0098,0.),([(.4465,.3025),(.452,.309),(.4635,.3205),(.474,.335),(.4805,.352),(.4815,.366),(.480,.377)],True,14,.472,1.0,(0,.0024,.0052),(-.0035,.0050,.0020),.0062,.0006)):
    at,L,p=band(cur);s=np.linspace(0,L,7);prof=np.stack([np.interp(s,np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))],p[:,k]) for k in(0,1)],1);G=cring(prof,.001,np.linspace(-1,1,5));Fl.grid(G,stone(G,'958f82',st=.1),closed=True);pit=2*H/n
    for r in range(4):
        for i in range(n):petal(at(r),(-n/2+i+.5)*pit,pit,L,up,a_*pit/2,E,D,mid,tilt)
print('base',W.n()+Fl.n(),flush=True)
# ---------------------------------------------------------------- 3 plinth: block with cut corners, corner stones a little proud, flat slopes under the bell
ch=lambda h:np.interp(h,[.360,.430],[.082,.112])
P3=[(.4295,.462),(.4295,.6005),(.4275,.6035),(.3655,.7135),(.30,.7145)];b=B('p');k_=nr([-1,-.62,-.3,0,.3,.62,1])
G=cring(P3,[ch(max(h,.36)) for h,_ in P3],np.linspace(-1,1,13),ncor=4);W.grid(G,stone(G,st=.10),closed=True)
JT={0:(-.205,.283),1:(-.283,.262),2:(-.262,.262),3:(-.262,.262)}
for r in range(4):      # corner stones: slabs of 4 mm on the faces, going round the cut corner
    R=Rz(90*r).astype(float).T;h=.4295;u1=h-ch(h);g=.0045;j1=JT[r][1];j0=JT[(r+1)%4][0]
    pl=[(j1,-h-g),(u1+.002,-h-g),(h+g,-u1-.002),(h+g,j0)];pb=[(j1,-h+.002),(u1,-h+.002),(h-.002,-u1),(h-.002,j0)]
    row=lambda q,z:[(x,y,z) for x,y in q]
    # denser along the faces so that the streaks show
    dn=lambda q:[tuple((1-t)*nr(a)+t*nr(b)) for a,b in zip(q,q[1:]) for t in(0,.25,.5,.75)]+[q[-1]];o,i=dn(pl),dn(pb);in_=dn([tuple(nr(p)*[(abs(p[0])-.0022)/max(abs(p[0]),1e-6),(abs(p[1])-.0022)/max(abs(p[1]),1e-6)]) for p in pl])
    G=nr([row(o,.462),row(o,.53),row(o,.5985),row(in_,.6015),row(i,.6045)])@R;C=stone(G,st=.10);W.grid(G,C)
    for e,fl in((0,1),(-1,0)):Q=nr([[(*o[e],.462),(*i[e],.462)],[(*o[e],.6005),(*i[e],.6005)]])@R;W.grid(Q,DK2,flip=not fl)
    # bed of light mortar with a ragged edge and the open joint above it
    x=np.sort(np.r_[np.linspace(-(u1+.01),u1+.01,27)+np.r_[0,rg.uniform(-.006,.006,25),0]]);zc=.4905+.006*np.sin(x*17+r*2)+.004*np.sin(x*53+r)+rg.uniform(-.0035,.0035,27)
    def strip(z0,z1,d,c):Q=np.stack([np.stack([x,np.full(27,-h-d),z0],1),np.stack([x,np.full(27,-h-d),z1],1),np.stack([x,np.full(27,-h+.003),z1+.001],1)])@R;W.grid(Q,c)
    strip(np.full(27,.462),zc,.0068,'d6d1c4');strip(zc-.001,zc+rg.uniform(.0015,.0042,27),.0050,'59534a')
    t=np.linspace(0,1,9);q=nr([u1+.002,-h-g])[None]*(1-t[:,None])+nr([h+g,-u1-.002])[None]*t[:,None];q+=nr([r2,-r2])*.0022;zc=.4895+rg.uniform(-.005,.005,9)
    for z0,z1,o_,c in((np.full(9,.462),zc,.0005,'d6d1c4'),(zc-.001,zc+rg.uniform(.0015,.004,9),-.0010,'59534a')):Q=np.stack([np.c_[q+nr([r2,-r2])*o_,z0],np.c_[q+nr([r2,-r2])*o_,z1],np.c_[q-nr([r2,-r2])*.006,z1+.001]])@R;W.grid(Q,c)
# ---------------------------------------------------------------- 4 the bell
Tz=nr([.696,.705,.72,.74,.765,.787,.81,.845,.88,.95,1.05,1.10,1.18,1.28,1.35,1.44,1.475,1.487,1.4945]);Tu=nr([.236,.262,.284,.302,.313,.316,.3135,.303,.289,.262,.222,.210,.200,.195,.193,.189,.181,.170,.150]);Th=nr([.398,.403,.404,.404,.404,.404,.4035,.398,.386,.352,.301,.285,.268,.256,.252,.248,.242,.230,.196]);Tr=nr([.462,.486,.510,.526,.537,.541,.539,.531,.513,.463,.392,.366,.343,.332,.327,.320,.309,.294,.262])
zg=np.linspace(.696,1.4945,500);gk=lambda y,n=15:(lambda a:np.convolve(np.pad(a,n,mode='edge'),np.ones(2*n+1)/(2*n+1),'valid'))(np.interp(zg,Tz,y));BU,BH,BR=gk(Tu,5),gk(Th),gk(Tr,8)
REC=np.interp(zg,[.69,.80,.88,.95,1.10,1.30,1.44,1.472,1.484],[.030,.031,.029,.024,.0185,.017,.016,.010,0.]);HG=BH-REC;HGs=np.gradient(HG,zg);HGs=np.convolve(np.pad(HGs,12,mode='edge'),np.ones(25)/25,'valid');cs_=1/np.sqrt(1+HGs**2);sn_=-HGs*cs_
iz=lambda y:(lambda z:np.interp(z,zg,y))
def AT(r):
    R=Rz(90*r).astype(float).T
    def f(U,Z,H):U,Z,H=np.broadcast_arrays(U,Z,H);return np.stack([U,-(iz(HG)(Z)+H*iz(cs_)(Z)),Z+H*iz(sn_)(Z)],-1)@R
    return f
DB=lambda z:iz(REC)(z)*iz(cs_)(z)
rows=np.r_[.696,.703,.715,.732,.757,.787,.82,.85,.88,.92,.96,1.0,1.045,1.09,1.14,1.20,1.28,1.36,1.42,1.455,1.476,1.488,1.4945];wq=nr([0,.04,.11,.155,.20,.40,.60,.80,.845,.89,.96,1])
SEP=[]                                                                       # strap colours: the mended patch of the south-east corner is painted by face
for r in range(4):
    R=Rz(90*r).astype(float).T;h,hg,u,br=(iz(y)(rows) for y in(BH,HG,BU,BR));g=np.linspace(-1,1,9);ug=u-.024;X=np.stack([ug[:,None]*g,np.repeat(-hg[:,None],9,1),np.repeat(rows[:,None],9,1)],-1);X=X@R;Fl.grid(X,stone(X,'979082',st=.12))
    for s in(-1,1):Q=np.stack([np.stack([s*ug,-hg,rows],1),np.stack([s*(ug+.003),-(h-.004),rows],1),np.stack([s*u,-(h-.0015),rows],1)],1)@R;Fl.grid(Q,'8b8579',flip=s<0)
    a=np.stack([u,-h,rows],1)[:,None];b_=np.stack([h,-u,rows],1)[:,None];q=a+(b_-a)*wq[None,:,None];cr=np.maximum(br-(u+h)*r2,0)[:,None]*np.clip(4*wq*(1-wq),0,1)[None]**.5-.0042*np.exp(-((np.minimum(wq,1-wq)-.155)/.02)**2)[None]*(rows[:,None]>.73)*(rows[:,None]<1.47);q=q+cr[:,:,None]*nr([r2,-r2,0]);q=q@R;C=stone(q,st=.13)
    C=C+(lin(DK2)-C)*(.55*(np.abs(np.minimum(wq,1-wq)-.155)<.01)[None]*(rows[:,None]>.73)*(rows[:,None]<1.47))[:,:,None];W.grid(q,C)
Fl.grid(cring([(.209,1.4925),(.209,1.4946),(.02,1.4946)],[.044,.044,.004],[-1,0,1]),'8b8579',closed=True)
def spiral(c,ra,rb,turns,a0,n):
    t=np.linspace(0,1,n);a=a0-t*turns*2*math.pi;r=ra+(rb-ra)*t;return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
VC=(.228,.787);SC=(.0445,1.4395)
sp0=spiral(SC,.0275,.0085,1.35,math.radians(-88),20)[::-1];sp1=spiral(VC,.0755,.0245,2.0,0.,35)
rail=np.vstack([sp0,spline([sp0[-1],(.070,1.415),(.098,1.434),(.130,1.452),(.160,1.447),(.1745,1.418),(.1765,1.38)],14)[1:],spline([(.1765,1.38),(.1775,1.30),(.183,1.20),(.192,1.10),(.206,1.045),(.225,1.00),(.244,.95),(.268,.89),(.284,.845),(.2975,.812),sp1[0]],14)[1:-1],sp1])
nr_=len(rail);t_=np.linspace(0,1,nr_);k0,k1=20/nr_,45/nr_
wr=np.interp(t_,[0,k0*.6,k0,k0+.06,k0+.12,k1-.10,k1-.02,k1+.05,1],[.0062,.0085,.0105,.013,.0155,.0175,.0165,.0119,.0117])
dr_=np.where(t_<k0+.02,DB(rail[:,1])+.012*np.clip(1-(t_-k0)/.02,0,1)*0+.009,DB(rail[:,1])+.003);dr_=np.convolve(np.pad(dr_,2,mode='edge'),np.ones(5)/5,'valid');fd=np.interp(t_,[0,k0,k0+.05,k1-.03,k1+.04,1],[0,0,1,1,0,0])
# the oval panel: pointed at the top
hv=[(0,1.276),(.034,1.258),(.076,1.227),(.113,1.184),(.140,1.132),(.154,1.078),(.157,1.020),(.146,.965),(.122,.920),(.084,.892),(.042,.881),(0,.878)];ov=spline(hv+[(-x,y) for x,y in hv[-2:0:-1]],41,True)[:-1];oc=nr([0,1.07]);dpl=lambda u,z:.0135+.0028*np.clip(1-(u/.156)**2-((z-1.07)/.20)**2,0,1)
CNT={}
def lobed(at,c,r,h,nc,nv,k):
    """bud with upright ribs running together above and below"""
    a=np.linspace(-1,1,nc)*math.pi/2;v=np.linspace(-1,1,nv);v=np.sin(v*math.pi/2);w=(1-np.abs(v)**2.4)**.5*.94+.06;rb=np.abs(np.cos((a/math.pi+.5)*math.pi*k))**6;H=h*np.outer(w,np.cos(a)**.7*(1-.16*rb))-.003;G=at(c[0]+r[0]*np.outer(w,np.sin(a)),np.repeat((c[1]+r[1]*v)[:,None],nc,1),H);C=stone(G,ST,st=.05);W.grid(G,C+(lin(DK2)-C)*(.5*rb)[None,:,None])
def ornament(r):
    at=AT(r);n0=[W.n()]
    def lap_(k):CNT[k]=CNT.get(k,0)+W.n()-n0[0];n0[0]=W.n()
    R_=lambda *a,**k:sweep(W,at,*a,**k)
    e=(ov-oc);q=[oc+e*k for k in(1.0,.985,.90,.62,.32,.0)];U=nr(q)[:,:,0];Z=nr(q)[:,:,1];H=dpl(U,Z);H[0]=-.004;H[2]=H[1]=dpl(U[1],Z[1]);H[2]=dpl(U[2],Z[2]);G=at(U,Z,H);C=stone(G+r*5,'bfbaae',st=.08);Fl.grid(G,C,closed=True,flip=True)
    R_(ov,.0072,.0190,ROUND,ST,DK2,sm=False,closed=True)
    lap_('oval')
    for m in(1,-1):
        R_([(.139,1.036),(.146,1.047),(.157,1.050),(.166,1.040),(.1705,1.012),(.169,.968),(.156,.924),(.132,.889),(.096,.866),(.054,.855),(.018,.852)],[.0045,.0062,.0080,.0105,.0115,.0125,.0125,.0120,.0110,.0090],[.017,.022,.024,.024,.024,.023,.021],RIB2,ST,DK2,mir=m,step=.025)
        lap_('C');R_([(.120,1.428),(.146,1.402),(.157,1.360),(.145,1.320),(.126,1.287),(.118,1.255),(.128,1.220),(.154,1.183),(.170,1.150),(.177,1.11)],[.007,.011,.0115,.012,.015,.0165,.014,.010,.006,.003],[.014,.019,.018,.017,.019,.020,.018,.015,.012,.008],RIB3,ST,DK2,mir=m,step=.021)
        lap_('leaf')
        # S-scroll: three ribs from the rail round the U and over the volute
        R_([(.187,1.090),(.193,1.045),(.193,.995),(.187,.945),(.169,.895),(.141,.850),(.121,.812),(.119,.782),(.137,.764),(.159,.771),(.172,.800),(.183,.838),(.206,.866),(.238,.8725),(.268,.859),(.285,.832)],[.003,.0075,.0095,.0105,.013,.017,.020,.0205,.0205,.0190,.0160,.0155,.0160,.0150,.0115,.004],[.016,.022,.023,.023,.024,.026,.028,.029,.029,.029,.029,.031,.034,.036,.036,.032],RIB3,ST,DK2,mir=m,step=.0212)
        R_([(.143,.795),(.146,.822),(.155,.852),(.166,.880),(.175,.898)],[.004,.0058,.006,.005,.0045],.026,ROUND,ST,DK2,mir=m,step=.018);dome(W,at,(.177,.903),(.0098,.0098),.027,ST,10,2,mir=m)
        lap_('S')
        # rail with both volutes
        k=nr_;v=(r==0 and m<0);R_(rail[:59] if v else rail,(wr[:59] if v else wr),(dr_[:59] if v else dr_),RIB2,ST,DK2,mir=m,sm=False,fade=fd[:59] if v else fd)
        fan=spiral(VC,.072,.072,1,0,17)[:-1];Pf=at(np.r_[fan[:,0],VC[0]]*m,np.r_[fan[:,1],VC[1]],np.full(17,DB(.787)-.011));Fl.tri(Pf,[(i,(i+1)%16,16) for i in range(16)],'8f897d',flip=m>0)
        if v:dome(W,at,VC,(.050,.050),DB(.787)+.006,TAN,16,3,mir=m)
        else:dome(W,at,VC,(.0150,.0150),DB(.787)+.004,ST,10,2,mir=m)
        f2=spiral(SC,.024,.024,1,0,13)[:-1];Pf=at(np.r_[f2[:,0],SC[0]]*m,np.r_[f2[:,1],SC[1]],np.full(13,.012));Fl.tri(Pf,[(i,(i+1)%12,12) for i in range(12)],'8f897d',flip=m>0)
        lap_('rail')
        # leaf beside the bud: a bent spine with short barbs lying over each other
        R_([(.050,1.392),(.074,1.399),(.093,1.383),(.099,1.350),(.092,1.312),(.080,1.280),(.071,1.252)],[.004,.0105,.0165,.0190,.0170,.0110,.0015],[.018,.025,.028,.028,.025,.020,.010],RIB3,ST,DK2,mir=m,step=.017)
        for i,(x,y,an) in enumerate(((.102,1.385,.5),(.110,1.360,.15),(.107,1.333,-.15),(.099,1.306,-.4))):
            d=nr([math.cos(an),math.sin(an)-.55]);d/=np.linalg.norm(d);L=.017;p0=nr([x,y]);R_([p0,p0+d*L*.55+[0,.002],p0+d*L],[.0085,.0080,.0008],[.024,.020,.006],[(-1,0,0),(-.45,.95,0),(.45,.95,0),(1,0,0)],ST,DK2,mir=m,sm=False)
    lap_('budleaf')
    # bud in its cradle
    for w,y,wd,d in((.074,1.305,.0092,.021),(.062,1.3125,.0085,.026)):R_([(-w,y+.036),(-w*.90,y+.006),(-w*.55,y-.018),(0,y-.027),(w*.55,y-.018),(w*.90,y+.006),(w,y+.036)],[.003,.007,wd,wd,wd,.007,.003],[.012,d,d,d,d,d,.012],ROUND,ST,DK2,step=.023)
    lobed(at,(0,1.350),(.0535,.0455),.037,13,7,6)
    for x in(-.030,0,.030):R_([(x*.9,1.368),(x,1.386),(x*1.04,1.402)],[.015,.0125,.001],[.034,.029,.018],ROUND,ST,DK2,sm=False)
    lap_('bud')
    # calyx, pearls, looping ribbon
    for m in(1,-1):R_([(.012,.846),(.036,.852),(.058,.843),(.078,.833)],[.012,.0125,.009,.0008],[.022,.024,.021,.010],RIB2,ST,DK2,mir=m,step=.014)
    lobed(at,(0,.853),(.0285,.0255),.034,9,6,4)
    for x in(-.0525,0,.0525):dome(W,at,(x,.8005),(.0232,.0242),.0275,ST,12,3,base=.006,full=True,tag=100+r)
    lap_('calyx pearls');per=.0345;t=np.linspace(-.25,6.25,73);x=-.1035+per*t;P=np.stack([x+.0026*np.sin(4*math.pi*t),.7425-.0250*np.cos(2*math.pi*t)],1);R_(P,.0074,[.013]+[.0165]*9+[.013],SOFT,ST,DK2,sm=False);lap_('loop')
nb=W.n()
for r in range(4):ornament(r)
print('body',nb,CNT)
print('bell',W.n(),Fl.n(),flush=True)
# ---------------------------------------------------------------- 5 cap
course([(.12,1.4950),(.2015,1.4952),(.2055,1.4985),(.2055,1.5795),(.2030,1.5835),(.12,1.5850),(.02,1.5850)],10,c=.004,chips=[(0,.86,.10,(3,4),.006,-.006),(1,-.35,.07,(3,4),.005,-.005),(1,.9,.08,(1,2),.006,.004),(2,.2,.08,(3,4),.005,-.005),(3,.6,.08,(3,4),.006,-.005)],st=.08)
# ---------------------------------------------------------------- 6 the dial: lathe disc on its lotus foot, steel rod through both faces
aL=rad(39.6);AX=nr([0,math.cos(aL),math.sin(aL)]);UP=nr([0,-AX[2],AX[1]]);CS=nr([0,-.045,1.743]);T_=.055;RD=.166;XA=nr([-1.,0,0]);RL=np.stack([XA,UP,AX],1)      # disc frame: x runs left seen from the north, y up the plate, z to the pole
Di=Soup(38);cv='8f8778'
def ringg(r,w=.0012,d=.0016):return [(r+w,T_),(r,T_-d,cv),(r-w,T_)]
prof=[(.006,-.0),(.05,0),(.10,0),(.141,0),(.1625,.012),(RD,.0155),(RD,.034),(RD,.0505),(.1625,T_),(.146,T_)]+ringg(.1285)+[(.117,T_)]+ringg(.1055)+ringg(.0935)+[(.065,T_),(.035,T_),(.006,T_)]
lathe_(Di,prof,64,ST,RL,CS)
def dcol(P):
    C=stone(P,'c4bfb4',fine=0,st=0);q=P-CS;al=q@AX;rh=np.linalg.norm(q-al[...,None]*AX,axis=-1);k=np.clip(.35+NN[1](P.reshape(-1,3)*1.3).reshape(al.shape)*.45,0,1);C=C+(lin('9d988d')-C)*(k*np.where(al<.02,.30,np.where(rh<.092,.50,.18)))[...,None];return C
g=np.max(np.abs(Di.C[0]-lin(cv)),axis=2)<1e-6;Di.C[0]=np.where(g[:,:,None],Di.C[0],dcol(Di.T[0]))
dpt=lambda r,a,side=1,d=0.:CS+XA*(r*math.sin(rad(a)))+UP*(r*math.cos(rad(a)))+AX*((T_+d) if side==1 else -d)      # a = degrees clockwise from the top seen from the north
L_=Soup(20)                                                                  # flat lines and letters
def quad(S,p,q,w,n,c):
    p,q,n=nr(p,float),nr(q,float),nr(n,float);d=np.cross(n,q-p);d*=w/2/np.linalg.norm(d);S.tri([p-d,q-d,q+d,p+d],[(0,1,2),(0,2,3)] if np.cross(q-p,d)@n>0 else [(0,2,1),(0,3,2)],c)
for i in range(12):quad(L_,dpt(.1067,15+30*i,1,.0005),dpt(.1273,15+30*i,1,.0005),.0022,AX,cv)
for i in range(24):quad(L_,dpt(.0947,15*i,1,.0005),dpt(.1043,15*i,1,.0005),.0019,AX,cv)
import a_monuments as MO;MO.L=1
for i in range(12):    # hour signs, tops outwards; noon at the foot, seen from the north
    a=180+30*i;P2,F2,_=MO.glyph('午未申酉戌亥子丑寅卯辰巳'[i],'kai',1);o_=UP*math.cos(rad(a))+XA*math.sin(rad(a));rt=np.cross(o_,AX);L_.tri(CS+AX*(T_+.0006)+o_*(.117+P2[:,1:]*.0175)+rt*P2[:,:1]*.0175,F2,'857d6e')
def blot(S,c,n,r0,m,sd,k=13,off=.0007):
    q=np.random.default_rng(sd).uniform(.8,1.2,k);n=unit(n);x=unit(np.cross(n,[.3,.2,.9]));y=np.cross(n,x);a=np.linspace(0,2*math.pi,k,endpoint=False);P=np.vstack([c+n*off]+[c+n*off+(x*math.cos(t)+y*math.sin(t))*r0*z for t,z in zip(a,q)]);S.tri(P,[(0,1+i,1+(i+1)%k) for i in range(k)],m)
blot(L_,CS+AX*T_,AX,.0135,'b07a3c',1);blot(L_,CS+0*AX,-AX,.0150,'8a5a30',2);quad(L_,CS-AX*.0008,CS-UP*.045-AX*.0008,.008,-AX,'a9875c')
for k in range(108):          # weather pits: dark specks lying one way, thick toward the rim (north); fine crackle on the south side
    n_=k<90;a=rg.uniform(0,360);rr=(.158*rg.beta(4,1.5) if n_ else .132*math.sqrt(rg.uniform(.05,1)));c0=dpt(rr,a,1 if n_ else 0,.0005);t=2.2+rg.normal(0,.30) if n_ else rg.uniform(0,6.28);d_=(XA*math.cos(t)+UP*math.sin(t))*(rg.uniform(.0012,.0034) if n_ else rg.uniform(.004,.010));quad(L_,c0-d_,c0+d_,rg.uniform(.0018,.0032) if n_ else .0012,AX if n_ else -AX,'7b7365' if n_ else 'a39c8f')
lathe_(Di,[(0,-.172),(.0022,-.160),(.0052,-.125),(.0058,.02),(.0058,.10),(.0048,.20),(.0032,.283),(0,.297)],9,'a4a7a8',RL,CS)
# foot: a small field for the block, everything on it laid on
def foot(P):
    z=P[:,2]-1.585;hw=.122+.040*np.clip(1-z/.075,0,1)**2.2-.045*np.clip((z-.055)/.045,0,1.2)**2;body=poly2(P[:,1],P[:,2],[(-.042,1.575),(-.034,1.590),(-.022,1.620),(-.010,1.655),(.004,1.688),(.05,1.695),(.092,1.655),(.112,1.632),(.132,1.606),(.150,1.575)]);d=smax(body,np.abs(P[:,0])-hw,.022)
    for s in(-1,1):
        a0,a1=A(s*.151,.012,1.632),A(s*.151,.088,1.672);ax=unit(a1-a0);l=np.linalg.norm(a1-a0);v=(P-(a0+a1)/2);al=v@A(*ax);t=al/l;rr=ln(v-al[:,None]*A(*ax));r_=.0205+.0030*np.abs(2*t)**2+.0016*(np.abs(np.abs(t)-.30)<.07);d=smin(d,smax(rr-r_,np.abs(al)-l/2,.003),.004)
        sk=poly2(np.abs(P[:,0]),P[:,2],[(.10,1.575),(.188,1.575),(.176,1.596),(.158,1.618),(.150,1.640),(.10,1.66)]);d=smin(d,smax(sk,np.abs(P[:,1]-.045)-(.036+.05*np.clip((1.64-P[:,2])/.06,0,1)),.012)+(P[:,0]*s<0)*9,.010)
    return smax(d,-(P[:,2]-1.5835),.001)
F0=sculpt(foot,(-.21,-.12,1.578),(.21,.20,1.72),.0036);FT=F0.tree();p,f=sckit.reduce_(F0.P,F0.F,1650);FL=Soup(50);FL.tri(p,f,stone(p,ST,st=.05))
def on(frm):
    fr=unit(frm)
    def f(x,z,d):
        x,z,d=np.broadcast_arrays(x,z,d);o=[]
        for a,b_,e in zip(x.ravel(),z.ravel(),d.ravel()):
            p=nr([a,0,b_]);h=FT.ray_cast(V(p+fr*.5),V(-fr));h=h if h[0] is not None else FT.find_nearest(V(p));o.append(nr(h[0])+nr(h[1])*.7*e+fr*.3*e)
        return nr(o).reshape(x.shape+(3,))
    return f
LFx=nr([-1,-.84,-.66,-.40,-.34,-.28,0,.28,.34,.40,.66,.84,1]);LFd=nr([-.004,.0042,.0012,.0040,.0022,.0044,.0050,.0044,.0022,.0040,.0012,.0042,-.004]);LFg=nr([0,0,1,0,1,0,0,0,1,0,1,0,0])
def leafc(P):C=stone(P,'c4bfb4',st=.04);return C+(lin(DK2)-C)*(LFg*.6)[None,:,None]
hs=nr([-.030,-.012,.006,.019,.029,.036]);wl=nr([.0205,.0262,.0255,.0190,.0095,.0006])
for i,(x,y,z,k) in enumerate([(x,.106-.07*abs(x),1.641-.05*abs(x),1.12) for x in(-.060,-.020,.020,.060)]+[(x,.121-.06*abs(x)+.005*(i%2==0),1.618-.05*abs(x),1.42) for i,x in enumerate((-.081,-.0405,0,.0405,.081))]):      # north: free standing overlapping lotus leaves
    R_=(Ry(x*170)@Rx(18)).astype(float);G=nr([[[a*w*k*1.12,(b*1.6+.014*(1-a*a)-.004*(j>3))*k,h*k*.80] for a,b in zip(LFx,LFd)] for j,(h,w) in enumerate(zip(hs,wl))]);G=G@R_.T+[x,y,z];FL.grid(G,leafc(G),flip=True)
f_=on((0,-1,.25))
for lay,(n,sp,h,wd,z0) in enumerate(((8,.030,.098,.025,1.592),(7,.033,.074,.026,1.589),(6,.037,.050,.028,1.587))):      # south: three rows of shallow pointed petals
    for i in range(n):
        x=(i-(n-1)/2)*sp;t=nr([0,.25,.5,.72,.88,1]);w=wd*nr([.62,.92,1,.74,.36,.03]);lean=x*1.15*h/.074;U=(x+lean*t**1.2)[:,None]+w[:,None]*LFx[None,::2];Z=np.repeat((z0+h*t*(1-.9*abs(x)))[:,None],7,1);D=np.repeat((LFd[::2]*nr([1,.9,.2,1,.2,.9,1]))[None],6,0)*.9+.0012*lay;D[:,[0,-1]]=-.002;G=f_(U,Z,D);C=stone(G,ST,st=.04);C=C+(lin('7a7263')-C)*(nr([1,.1,.5,0,.5,.1,1]))[None,:,None];FL.grid(G,C)
for s in(-1,1):
    for yv in(1,-1):      # the rolled ends
        c=nr((s*.151,.088,1.672) if yv>0 else (s*.151,.012,1.632));ax_=unit(nr([0,.076,.040]))*yv;ex=nr([1.,0,0])*(-yv);ey=np.cross(ax_,ex);sp=spiral((0,0),.0185,.0045,1.9,math.radians(-60 if s*yv<0 else 240),24)*[1 if s*yv<0 else -1,1]
        at=lambda U,Z,H:c+U[...,None]*ex+Z[...,None]*ey+(H[...,None]-.0003)*ax_
        k=1 if np.cross(ex,ey)@ax_>0 else -1;P=sp;sweep(FL,at,P,[.0034]*5+[.0028],.0042,[(-1,0,0),(-.55,1,0),(.55,1,0),(1,0,0)],'c4bfb4',DK2,sm=False,sink=.002)
    for v in range(5):      # fan of ribs from the scroll down to the cap, north side
        a=.139-.004*v;q=[(s*(a+.004),1.650-.002*v),(s*(.137-.008*v),1.628),(s*(.150-.015*v),1.606),(s*(.176-.019*v),1.589)];sweep(FL,on((0,1,.3)),q,[.0022,.0038,.0052,.0062],.0034,[(-1,0,0),(-.4,1,0),(.4,1,0),(1,0,0)],'c4bfb4',DK2,step=.014,sink=.002,mir=1)
b_=lambda x:nr(x)
for i in range(9):x=(i-4)*.0255;dome(FL,lambda U,Z,H:np.stack([U,.1405-.10*np.abs(U)*.6+H,Z],-1)*[1,1,1.],(x,1.5895),(.0138,.0068),.007,'c4bfb4',8,2,mir=1)
# the last beads face north: turn them round
print('dial',Di.n(),L_.n(),FL.n(),round(time.time()-t0,1),flush=True)
# ---------------------------------------------------------------- 7 lettering: worn gold, slightly sunk look by a dark lower edge
GOLD,GD='967127','4a3714'
def refine(P2,F2,lim):
    for _ in range(3):
        e=np.linalg.norm(P2[F2]-P2[F2[:,[1,2,0]]],axis=2).max(1)>lim
        if not e.any():break
        n=len(P2);a,c,d=F2[e].T;k=len(a);P2=np.concatenate([P2,(P2[a]+P2[c])/2,(P2[c]+P2[d])/2,(P2[d]+P2[a])/2]);x,y,w=np.arange(n,n+k),np.arange(n+k,n+2*k),np.arange(n+2*k,n+3*k);F2=np.concatenate([F2[~e],np.stack([a,x,w],1),np.stack([x,c,y],1),np.stack([w,y,d],1),np.stack([x,y,w],1)])
    return P2,F2
def put(P2,F2,r,u,z,ly=None):
    at=AT(r)
    for dx,dz,h,c in((-.0012,.0015,.0011,GD),(0,0,.0017,GOLD))[slice(None) if ly is None else slice(ly,ly+1)]:
        U,Z=P2[:,0]+u+dx,P2[:,1]+z+dz;P=at(U,Z,dpl(U,Z)+h);C=np.tile(lin(c),(len(P),1));k=np.clip(NN[2](P)*.45+NN[1](P)*.35-.05,0,1)[:,None]*(c==GOLD);C=C+(lin('7f6838')-C)*k*.75;L_.tri(P,F2,C)
def glyphs(s,r,u,z,h,font='kai'):P2,F2,_=MO.glyph(s,font,2);P2,F2=refine(P2*h,F2,.055);put(P2,F2,r,u,z,1);P2,F2,_=MO.glyph(s,font,1);put(P2*h,F2,r,u,z,0)
def pen(paths,r,u,z,h,w=.0060):
    """thin letters cut with one even stroke, as on the east face"""
    for pts in paths:p=nr(pts,float)*h;p=spline(p,max(4,int(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()/.010)));t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.stack([-t[:,1],t[:,0]],1)*w/2;k=len(p);put(np.concatenate([p+n,p-n]),nr([f for i in range(k-1) for f in((i,k+i,k+i+1),(i,k+i+1,i+1))]),r,u,z)
c_=lambda cx,cy,rx,ry,a0,a1,n=9:[(cx+rx*math.cos(rad(a)),cy+ry*math.sin(rad(a))) for a in np.linspace(a0,a1,n)]
LET=dict(C=[c_(.32,.5,.36,.5,52,308,11)],L=[[(0,1),(0,0)],[(0,0),(.55,.02)]],A=[[(0,0),(.27,1)],[(.27,1),(.58,0)],[(.10,.36),(.47,.36)]],S=[[(.46,.84),(.30,1.0),(.10,.92),(.06,.72),(.24,.54),(.42,.38),(.44,.14),(.22,0),(.02,.12)]],N=[[(0,0),(0,1)],[(0,1),(.58,0)],[(.58,0),(.58,1)]],O=[c_(.34,.5,.34,.5,90,450,15)],F=[[(0,0),(0,1)],[(0,1),(.5,1)],[(0,.54),(.4,.54)]],T=[[(.27,0),(.27,1)],[(0,1),(.56,1)]],V=[[(0,1),(.28,0)],[(.28,0),(.56,1)]],E=[[(0,0),(0,1)],[(0,1),(.5,1)],[(0,.53),(.4,.53)],[(0,0),(.52,0)]],R=[[(0,0),(0,1)],[(0,1),(.32,.98),(.44,.78),(.30,.56),(0,.52)],[(.18,.52),(.52,0)]],B=[[(0,0),(0,1)],[(0,1),(.32,.96),(.40,.77),(.28,.57),(0,.54)],[(0,.54),(.34,.50),(.48,.27),(.34,.03),(0,0)]],
  **{'1':[[(.10,1),(.02,0)]],'9':[[(.44,.78),(.30,.98),(.10,.90),(.06,.66),(.22,.50),(.42,.64),(.46,.84),(.44,.50),(.30,.06)]],'2':[[(.02,.78),(.14,.98),(.36,.94),(.42,.72),(.26,.36),(0,.02)],[(0,.02),(.52,.04)]],'0':[c_(.24,.5,.24,.5,90,450,15)]})
WD=dict(C=.62,L=.52,A=.58,S=.48,N=.58,O=.68,F=.46,T=.56,V=.56,E=.52,R=.52,B=.48,**{'1':.12,'9':.48,'2':.52,'0':.48})
def word(s,r,z,h,gap=.26,u0=0.):
    x=-(sum(WD[c] for c in s)+gap*(len(s)-1))*h/2+u0
    for c in s:pen(LET[c],r,x,z,h);x+=(WD[c]+gap)*h
for s,u,z in(('行',.068,1.116),('勝',.070,1.000),('於',-.058,1.118),('言',-.060,.994)):glyphs(s,0,u,z,.098)
word('CLASS',1,1.085,.066,.27);word('1920',1,.955,.074,.31)
word('FACTA',2,1.125,.050,.24);word('NON',2,1.035,.050,.24);word('VERBA',2,.945,.050,.24)
for s,u,z in(('庚',.066,1.112),('申',.066,1.000),('級',-.058,1.112),('立',-.058,1.000)):glyphs(s,3,u,z,.092)
# ---------------------------------------------------------------- 8 granite platform
b=B('t');COL=dict(gA='a5978e',gB='9c8d85',gC='ada098',gJ='635c54')
def plat():
    X=[-2.5,-2.38,-1.80,-1.20,-.60,0.,.60,1.20,1.80,2.38,2.5];Y=[-.50,-.10,.98,1.80,1.92];rg=np.random.default_rng(3);g=.0025;zt=-.0005
    b.box(-2.5,2.5,-.69,1.92,-Z0,-.0035,'gJ','b')
    def tile(x0,x1,y0,y1,m):c=.002;p=[(x0+g,y0+g),(x1-g,y0+g),(x1-g,y1-g),(x0+g,y1-g)];i=[(x0+g+c,y0+g+c),(x1-g-c,y0+g+c),(x1-g-c,y1-g-c),(x0+g+c,y1-g-c)];b.face([(*k,zt) for k in i],m);[b.face([(*p[k],-.0035),(*p[(k+1)%4],-.0035),(*i[(k+1)%4],zt),(*i[k],zt)],m) for k in range(4)]
    for i in range(10):
        for k in range(4):
            if X[i]>=-.61 and X[i+1]<=.61 and Y[k+1]<.5 and False:continue
            tile(X[i],X[i+1],Y[k],Y[k+1],'gABC'[0]+'ABC'[rg.integers(3)])
    xs=[-2.5,-1.69,-.88,-.07,.74,1.60,2.5]
    for x0,x1 in zip(xs,xs[1:]):
        m='g'+'ABC'[rg.integers(3)];N_=[(-.695,-Z0+.004),(-.695,-.022),(-.690,-.010),(-.680,-.002),(-.670,zt),(-.503,zt)]
        for (y0,z0),(y1,z1) in zip(N_,N_[1:]):b.face([(x0+g,y0,z0),(x1-g,y0,z0),(x1-g,y1,z1),(x0+g,y1,z1)],m)
plat()
Gr=Soup(20);Gr.hard(b,COL,1.5)
# ---------------------------------------------------------------- 9 mended places: ochre mortar with hard, uneven outlines, painted face by face; a few cracks
for S_ in(W,Fl,L_,FL,Di,Gr):S_.all()
Tm=W.T[0].mean(1);tag=W.tag[0]
def loc(r):q=Tm@Rz(90*r).astype(float);return q[:,0],-q[:,1],q[:,2]
def tan(k,sd=0):
    c=lin(TAN)*(1+.10*NN[2](W.T[0][k].reshape(-1,3))[:,None]);W.C[0][k]=c.reshape(-1,3,3)
def wob(u,z,r0,sd):a=np.arctan2(z,u);q=np.random.default_rng(sd).uniform(0,6.28,4);return np.hypot(u,z)<r0*(1+.16*np.sin(2*a+q[0])+.13*np.sin(3*a+q[1])+.10*np.sin(5*a+q[2])+.08*np.sin(9*a+q[3]))
u,o,z=loc(0);f0=(o>.15)&(o>np.abs(u)*.92)
for x,z_,ra,sd in((-.044,1.440,.026,1),(.046,1.438,.021,2),(.140,1.449,.020,3)):tan(f0&wob(u-x,z-z_,ra,sd))
u,o,z=loc(1);f1=(o>.15)&(o>np.abs(u)*.92);a=np.arctan2(z-1.4395,u-.0445);v=np.hypot(u-.0445,z-1.4395);tan(f1&(v>.010)&(v<.040)&(a>1.2)|f1&(v>.010)&(v<.040)&(a<-2.3));tan(f1&wob(u+.140,z-.893,.017,5))
for r in(0,1):      # the pearls of both fronts: lower half mended
    u,o,z=loc(r);k=tag==100+r
    for x,h,sl in((-.0525,.803,.25),(0,.799,-.2),(.0525,.806,.4)):tan(k&(np.abs(u-x)<.026)&(z<h+sl*(u-x)+.003*np.sin(u*700)))
for r,m,lo,hi,rmin in((0,1,-2.6,-.4,.064),(0,-1,-2.9,-.2,.062),(1,-1,-2.8,-.6,.066)):      # rims of the volutes
    u,o,z=loc(r);a=np.arctan2(z-VC[1],(u*m-VC[0]));v=np.hypot(u*m-VC[0],z-VC[1]);tan((o>.33)&(v>rmin+.004*np.sin(a*7))&(v<.0905)&(a>lo)&(a<hi)&(o>np.abs(u)*1.02))
dg=(Tm[:,0]-Tm[:,1])*r2;tw=(Tm[:,0]+Tm[:,1])*r2;
tree=BVHTree.FromPolygons(np.concatenate([W.T[0],Fl.T[0]]).reshape(-1,3).tolist(),np.arange(3*(len(W.T[0])+len(Fl.T[0]))).reshape(-1,3).tolist())
def plug(zs,l,ri,frm=(1,-1,0),nx=6,x=(r2,r2,0)):
    """mortar patch on the corner strap: rows of height zs, left and right edge (metres along the strap) with a hard uneven outline"""
    fr=unit(frm);x=nr(x);G=[]
    for z,a,c in zip(zs,l,ri):
        for t in np.linspace(a,c,nx):h=tree.ray_cast(V(x*t+nr([0,0,z])+fr*3),V(-fr));G.append(nr(h[0])+nr(h[1])*.0016)
    G=nr(G).reshape(len(zs),nx,3);L_.grid(G,lin(TAN)*(1+.12*NN[2](G.reshape(-1,3))+.08*NN[1](G.reshape(-1,3)))[:,None].reshape(len(zs),nx,1))
plug([1.372,1.384,1.40,1.425,1.45,1.470,1.483],[-.006,-.024,-.027,-.031,-.030,-.033,-.029],[.012,.021,.026,.030,.029,.031,.027]);plug([.955,.968,.985,1.003,1.012],[-.034,-.040,-.036,-.030,-.020],[-.027,-.020,-.012,-.013,-.017],nx=4);plug([.500,.512,.530,.548,.566,.585,.597],[.289,.284,.287,.281,.285,.279,.286],[.298,.303,.307,.312,.309,.313,.308],frm=(1,0,0),nx=4,x=(0,1,0))
def crack(pts,frm,w,c='57514a',step=.010):
    p=resample(pts,step);p=p+rg.normal(0,.0016,p.shape)*(np.abs(nr(frm))<.5);fr=unit(frm);Q=[];N=[]
    for x in p:
        h=tree.ray_cast(V(x-fr*(x@fr)+fr*3),V(-fr))
        if h[0] is not None:Q.append(h[0]);N.append(h[1])
    Q,N=nr(Q,float),nr(N,float);t=np.gradient(Q,axis=0);d=np.cross(N,t);d/=np.linalg.norm(d,axis=1)[:,None];W_=w*rg.uniform(.55,1.2,len(Q))*np.sin(np.linspace(.12,3.0,len(Q)))**.5/2;L_.grid(np.stack([Q+N*.0009-d*W_[:,None],Q+N*.0009+d*W_[:,None]],1),c,flip=True)
for frm,pts,w in(((0,-1,0),[(-.095,0,1.192),(-.03,0,1.200),(.03,0,1.196),(.092,0,1.194)],.0040),((0,-1,0),[(-.085,0,.903),(-.02,0,.907),(.05,0,.901),(.098,0,.910)],.0034),((1,-1,0),[(.262,-.262,1.22),(.285,-.235,1.10),(.300,-.215,.99)],.0040),((1,-1,0),[(.20,-.25,1.16),(.235,-.268,1.05),(.262,-.29,.97)],.0032),((1,-1,0),[(.34,-.26,.86),(.355,-.275,.78),(.345,-.262,.73)],.0032)):crack(pts,frm,w)
# rain streaks and strokes of the tooth chisel on the upright faces: long, thin, only a shade darker or lighter
for z0,z1,n,h,M in((.0655,.1255,14,.4910,1),(.231,.300,18,.4525,1),(.385,.4585,20,.487,1),(.500,.597,12,.4295,.62),(1.500,1.578,17,.2055,1)):
    for r in range(4):
        R=Rz(90*r).astype(float)
        for x in rg.uniform(-.98,.98,n)*h*M:
            a,b2=sorted(rg.uniform(z0,z1,2));b2=z1 if rg.random()<.6 else b2
            if b2-a>.012:quad(L_,R@nr([x,-h-.0006,a]),R@nr([x+rg.normal(0,.0008),-h-.0006,b2]),rg.uniform(.0010,.0034),R@nr([0,-1.,0]),['a9a396','aea99c','9e988b','c4bfb4'][rg.integers(4)])
# ---------------------------------------------------------------- far level: the same solids without ornament
FA=Soup(38);cc=lambda G,c=ST:stone(G,c,st=.1)
def slab(p,ch_,cols=(-1,1),c=ST,**k):G=cring(p,ch_,cols,**k);FA.grid(G,cc(G,c),closed=True)
slab([(.506,0),(.504,.050),(.491,.066),(.491,.127)],.002);slab([(.488,.128),(.492,.165),(.468,.206),(.4525,.23),(.4525,.302)],.002,c='bdb8ae');slab([(.4525,.302),(.470,.325),(.487,.383),(.487,.461),(.40,.4665)],.002);slab([(.433,.464),(.4315,.601),(.366,.713),(.3,.714)],[.112,.112,.084,.084],(-1,0,1));slab([(.2055,1.495),(.2055,1.582),(.02,1.585)],.002)
zz=nr([.70,.74,.80,.88,.96,1.06,1.20,1.36,1.47,1.4945]);iv=lambda y:np.interp(zz,zg,y)
slab(np.stack([iv(BH)-.35*iv(REC),zz],1),iv(BH)-iv(BU),(-1,-.5,.5,1),'c3beb4',crown=lambda z:iv(BR)-(iv(BU)+iv(BH))*r2,ncor=2)
lathe_(FA,[(.001,0),(.145,0),(RD,.014),(RD,.050),(.16,T_),(.001,T_)],18,'c4c0b6',RL,CS);q=[(-.165,-.058,1.585),(.165,-.058,1.585),(.165,.13,1.585),(-.165,.13,1.585),(-.14,-.005,1.68),(.14,-.005,1.68),(.14,.09,1.66),(-.14,.09,1.66)];FA.tri(q,[(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(4,5,6),(4,6,7)],ST)
FA.hard(b,COL,9);FA.all();A_=np.linalg.norm(np.cross(FA.T[0][:,1]-FA.T[0][:,0],FA.T[0][:,2]-FA.T[0][:,0]),axis=1)/2;k=A_>.0006;FA.T=[FA.T[0][k]];FA.C=[FA.C[0][k]];FA.tag=[FA.tag[0][k]]
for S_ in(W,Fl,L_,FL,Di,Gr,FA):S_.all();S_.T=[S_.T[0]+[0,0,Z0]]
print('W',W.n(),'Fl',Fl.n(),'lines',L_.n(),'foot',FL.n(),'disc',Di.n(),'granite',Gr.n(),'far',FA.n(),flush=True)
if __name__=='__main__':save2('mon_sundial',[(W,None),(Di,None),(FL,None),(Gr,None),(Fl,.80),(L_,.92)],FA,ao=.62,ao_r=.13)
