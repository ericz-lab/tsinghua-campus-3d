"""清华世纪鼎 (mon_ding), as it stands since April 2021: bronze fang-ding on a new white marble base, ring of 11 fan slabs with 11 marble drums in a bed of crushed grey stone.
Sizes from a camera fit of mon_ding_2021new.jpg anchored on the published 131 x 107 x 167 cm. South (-y) = motto side with the text on the base, north = 清華世紀鼎. See research/sc_ding.md
Reliefs are ribbons laid on true planes along their own lines (sc_crisp.py), traced from the photograph; long texts are worn chisel marks."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_crisp import *
from mathutils import Matrix
import a_monuments as MO;MO.L=1
MO.FONT['li']=MO._font(MO._AS+'Libian.ttc',MO._SUP+'Songti.ttc')
ZB=.97;Q2=math.sqrt(.5);rg=np.random.default_rng(7);NN=[Noise(s,w) for s,w in((1,.30),(2,.05),(3,.016),(4,.009))]
hx=lambda z:.533+.079*(z-.652)/.648
hy=lambda z:.426+.079*(z-.652)/.648
BR,GD,HI,DKB='1f2727','181e1e','283232','101414'                                  # bronze: body, sunk ground, relief, grooves
def bronze(P,c=BR):
    """near black with a green cast; thin patina clouds, dust on what looks up"""
    s=P.shape;q=P.reshape(-1,3);k=np.tile(lin(c),(len(q),1))*(1+.10*NN[0](q)+.09*NN[1](q)+.05*NN[2](q))[:,None];t=np.clip(NN[0](q*1.4)*.6+NN[1](q)*.5-.40,0,1)*.28;k+=(lin('3d504c')-k)*t[:,None];return k.reshape(s)
Z_=Soup(42);LT=Soup(20);H_=Soup(30)                                                # Z_: bronze and drums, H_: hard geometry, LT: flat lines and letters
# ---------------------------------------------------------------- 1 the four leaning walls
KS=.079/.648;CSk=1/math.sqrt(1+KS*KS)
def WA(r):
    d_=hy if r%2==0 else hx;R=Rz(90*r).astype(float).T
    def f(U,Z,H):U,Z,H=np.broadcast_arrays(U,Z,H);return np.stack([U,-(d_(Z)+H*CSk),Z-H*KS*CSk],-1)@R+[0,0,ZB]
    return f
def ribs(at,path,w,d,prof=FLAT,c=HI,**k):
    if np.size(w)>1 and np.ptp(w)>0:p=np.interp(np.linspace(0,1,41),np.linspace(0,1,np.size(w)),w);t=np.linspace(0,1,41);w=p*np.clip(np.minimum(t,1-t)/.10,0,1)**.55+.0008                  # ends run out round, not chopped
    return sweep(Z_,at,path,w,d,prof,c,DKB,**k)
RF=[(-1,0,0),(-.80,.85,0),(.80,.85,0),(1,0,0)];RB=[(-1,0,0),(-.86,.80,0),(-.60,1,0),(-.42,.52,1),(-.24,1,0),(.24,1,0),(.42,.52,1),(.60,1,0),(.86,.80,0),(1,0,0)]
def dragon(at,m,sx,x0,ws):
    """long dragon of the frieze, head at the medallion, tail curled up at the end; a = metres from the middle, b = share of the band height"""
    g=lambda L:[((x0+(a-.07)*sx),1.0995+b*.134) for a,b in L];q=lambda L,w,d,prof=RF,st=.0105:ribs(at,g(L),nr(w)*ws*(1.18 if prof is RF else 1.06),d,prof,mir=m,step=st)
    q([(.150,.19),(.185,.13),(.219,.17),(.246,.38),(.278,.55),(.345,.57),(.385,.42),(.420,.27),(.457,.30),(.481,.52),(.474,.77),(.440,.86),(.411,.74),(.414,.56),(.436,.52)],[.005,.0125,.0165,.0180,.0185,.0185,.0180,.0165,.0155,.0145,.0130,.0115,.0100,.0085,.0055],[.0065,.0085,.0095,.0095,.0095,.0090,.0085,.0075],RB,.0145)
    q([(.262,.87),(.310,.86),(.360,.86),(.390,.72),(.402,.58)],[.004,.0085,.0090,.0080,.003],.0075)
    q([(.350,.46),(.380,.28),(.368,.10),(.338,.09),(.328,.20)],[.008,.0125,.0120,.0095,.005],.0085)
    q([(.178,.83),(.186,.62),(.158,.50),(.130,.62),(.112,.82)],[.005,.0095,.0105,.0095,.004],.0080)
    q([(.078,.55),(.118,.40),(.160,.38),(.200,.42),(.226,.56)],[.006,.0095,.0105,.0090,.004],.0078)
    q([(.080,.27),(.108,.10),(.150,.075),(.200,.05)],[.006,.0095,.0085,.003],.0078);q([(.103,.29),(.122,.21),(.150,.27)],[.005,.0075,.004],.007)
    q([(.070,.77),(.088,.92),(.104,.80),(.098,.66)],[.004,.0075,.0075,.004],.0072)
    q([(.205,.66),(.215,.84),(.236,.93)],[.004,.0085,.004],.0072);q([(.270,.12),(.286,.30),(.312,.34),(.318,.22)],[.004,.0080,.0080,.004],.0072);q([(.425,.08),(.470,.09),(.502,.26)],[.004,.0085,.004],.0072);q([(.500,.92),(.512,.72),(.508,.48)],[.004,.0075,.003],.0070)
def rect(at,x0,x1,z0,z1,w,d,c=HI):ribs(at,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],w,d,RF,c,sm=False,closed=True)
for r in range(4):
    at=WA(r);f=hx if r%2==0 else hy;zz=np.linspace(.652,1.30,9);G=at(np.outer(f(zz),np.linspace(-1,1,13 if r%2==0 else 11)),np.repeat(zz[:,None],13 if r%2==0 else 11,1),0.);H_.grid(G,bronze(G));ft=.533 if r%2==0 else .402
    a,b_=np.meshgrid(np.linspace(-ft,ft,41 if r%2==0 else 31),np.linspace(1.0985,1.2345,8));k=rg.random(a.shape);c=bronze(at(a,b_,0*a),GD);c=c*(.80+.42*k)[:,:,None];H_.grid(at(a,b_,0*a+.0006),c);rect(at,-ft,ft,1.0975,1.2355,.0055,.0085)
    for m in(1,-1):dragon(at,m,1. if r%2==0 else .755,.074 if r%2==0 else .058,1. if r%2==0 else .86)
    if r%2:      # short sides: an upright fluted post between the dragons, no medallion (photo of 2020)
        for u in(-.030,-.0105,.0105,.030):ribs(at,[(u,1.104),(u,1.166),(u,1.229)],.0078,.0090,ROUND,sm=False)
        ribs(at,[(-.036,1.166),(0,1.166),(.036,1.166)],.0085,.0105,RF,sm=False)
    else:      # large medallion with a scalloped rim
        a=np.linspace(0,2*math.pi,48,endpoint=False);R0=.0635*(1-.045*np.abs(np.cos(a*8))**3);fl=.0255*(.86+.14*np.abs(np.cos(a*4)));K=[(R0,-.003),(R0-.0025,.0085),(R0*.82,.0095),(.0465+0*a,.0095),(.0445+0*a,.0060),(.0350+0*a,.0060),(fl+.004,.0062),(fl,.0092),(fl*.35,.0098)];U=nr([k*np.cos(a) for k,_ in K]);V_=nr([k*np.sin(a) for k,_ in K]);D_=nr([0*a+d for _,d in K]);P=at(U,1.1665+V_,D_);c=bronze(P,HI);c[4:7]=lin(GD)*1.15;Z_.grid(P,c,closed=True);Z_.tri(np.concatenate([P[-1],at(nr([0.]),nr([1.1665]),nr([.0098]))]),[(i,(i+1)%48,48) for i in range(48)],HI)
    half=.33 if r%2==0 else .20;rect(at,-half-.006,half+.006,.908,1.072,.0065,.0085);G=at(*np.meshgrid(np.linspace(-half,half,9),np.linspace(.914,1.066,4)),0*np.zeros((4,9))+.0008);H_.grid(G,bronze(G,'1b2222'))
# ---------------------------------------------------------------- 2 bosses, legs, corner flanges
def boss(r,u,z):
    d=(hy if r%2==0 else hx)(z);R=Rz(90*r).astype(float);q=R@np.stack([[1,0,0],[0,.12,.993],[0,-.993,.12]],1);k=1+.07*rg.normal();c=nr([lin(x)*k for x in('121717','232c2c','2b3636')]);lathe_(Z_,[(.0266,-.002,c[0]),(.0240,.0115,c[1]),(.0140,.0208,c[2])],10,BR,q,R@nr([u,-d,z])+[0,0,ZB],tip=.0242)
for r in range(4):
    a,b_=(.485,17) if r%2==0 else (.365,13)
    for z in(1.055,1.001,.947):
        for s in(-1,1):
            for i in range(3):boss(r,s*(a-.002-.0535*i),z)
    for z,w in((.884,-.008),(.828,-.012),(.772,-.016)):
        for i in range(b_):boss(r,(a+w)*(2*i/(b_-1)-1),z)
LG=[(sx,sy) for sx in(-1,1) for sy in(-1,1)]
def flange(sx,sy,cp,z0,z1,n,w,d):
    """one flush strip over the corner, divided by grooves of 7 mm"""
    o=nr([sx,sy,0])*Q2;t=nr([-sy,sx,0])*Q2;e=np.linspace(z0,z1,n+1);g=.0036;rw=[]
    for i in range(n):
        a,b_=e[i]+(g if i else 0),e[i+1]-(g if i<n-1 else 0);rw+=[(a,d),(b_,d+.0022)]+([(b_+.0008,d-.008),(b_+2*g-.0008,d-.010)] if i<n-1 else [])
    G=nr([[cp(z)+o*k+t*x+[0,0,ZB] for x,k in((-w,-.03),(-w,q-.0025),(-w+.0025,q),(w-.0025,q),(w,q-.0025),(w,-.03))] for z,q in rw]);dk=nr([q<d for _,q in rw]);c=bronze(G,'222b2b');c[dk]=lin(DKB);H_.grid(G,c)
    for i,fl in((0,False),(-1,True)):H_.tri(np.vstack([G[i][:1],G[i]]),[(0,j,j+1) for j in range(1,6)],BR,flip=not fl)
MK=[([(.009,.67),(-.046,.67),(-.046,.30),(.069,.30)],.0078,.0092,0),([(.023,.655),(.023,.43),(-.022,.43),(-.022,.545),(.002,.555)],[.0072,.0072,.0072,.0070,.0050],.0088,0),([(.034,.56),(.066,.655),(.078,.79)],[.005,.0085,.004],.0085,1),
 ([(-.069,.74),(-.052,.885),(-.018,.935),(.008,.885),(.007,.79)],[.0045,.0090,.0105,.0090,.0045],.0092,1),([(-.040,.775),(-.021,.835),(-.010,.77)],[.004,.0070,.004],.008,1),([(.024,.775),(.030,.885),(.058,.925),(.080,.855),(.068,.765),(.050,.790)],[.0045,.0090,.0100,.0095,.0080,.0045],.0092,1),
 ([(-.070,.235),(-.062,.095),(-.028,.060),(-.012,.165),(-.032,.225)],[.0045,.0090,.0100,.0085,.0045],.0092,1),([(.007,.055),(.007,.19),(.036,.235),(.068,.18),(.077,.065)],[.0045,.0085,.0095,.0090,.0045],.0092,1),([(.034,.065),(.046,.145),(.056,.065)],[.004,.0065,.004],.008,1),([(-.076,.69),(-.071,.50),(-.077,.31)],[.004,.0080,.004],.0085,1),([(.050,.43),(.075,.47),(.079,.38)],[.0045,.0075,.004],.008,1)]
def panel(ax,sx,sy):
    """framed panel with the squared beast mask; the open side of the meander looks to the corner, so the two legs mirror each other"""
    if ax==0:c,n,e,wd=nr([sx*.3805,sy*.418]),nr([0,sy]),nr([sx,0]),.0865
    else:c,n,e,wd=nr([sx*.482,sy*.3130]),nr([sx,0]),nr([0,sy]),.0865
    m=1 if e[0]*n[1]-e[1]*n[0]<0 else -1                                          # +1: u toward the corner runs to the right seen from outside
    def at(U,Z,H):U,Z,H=np.broadcast_arrays(U,Z,H);k=.008*(Z-.42)/.235+H;return np.concatenate([c+(U*m)[...,None]*e+k[...,None]*n,(Z+ZB)[...,None]],-1)
    x=np.linspace(-wd,wd,9);G=at(*np.meshgrid(x,np.linspace(.427,.640,9)),np.zeros((9,9))+.0006);k=bronze(G,GD)*(.80+.42*rg.random((9,9)))[:,:,None];H_.grid(G,k);rect(at,-wd,wd,.4275,.6400,.0050,.0095)
    for p,w,d,s in MK:ribs(at,[(u*.93,.4335+v*.2005) for u,v in p],nr(w)*1.14,d,RF,mir=m,sm=bool(s),step=.0105)
    u,z=.93*.0005,.4335+.49*.2005;dome(Z_,at,(u,z),(.0085,.0085),.0100,HI,8,2,mir=m)
for sx,sy in LG:
    flange(sx,sy,lambda z:nr([sx*hx(z),sy*hy(z),z]),.722,1.243,6,.026,.029);flange(sx,sy,lambda z:nr([sx*(.482+.008*(z-.42)/.235),sy*(.418+.008*(z-.42)/.235),z]),.424,.643,3,.020,.020)
    for ax in(0,1):panel(ax,sx,sy)
    hb,hd=lin('334040'),lin('151b1b');lathe_(Z_,[(.099,0),(.0985,.03),(.0965,.17),(.0965,.306,hd),(.0965,.312),(.1030,.315),(.1050,.322,hb),(.1030,.329),(.0975,.333,hd),(.0975,.364,hd),(.1030,.367),(.1050,.374,hb),(.1030,.381),(.0975,.385,hd),(.0985,.425)],18,'1d2525',None,(sx*.388,sy*.322,ZB))
# ---------------------------------------------------------------- 3 ears: upright loops with true faces
Se=Soup(40);oa=spline([(-.125,1.33),(-.136,1.42),(-.140,1.52),(-.118,1.60),(-.068,1.655),(0,1.672),(.068,1.655),(.118,1.60),(.140,1.52),(.136,1.42),(.125,1.33)],33);ia=spline([(-.058,1.33),(-.060,1.44),(-.056,1.50),(-.036,1.542),(0,1.557),(.036,1.542),(.056,1.50),(.060,1.44),(.058,1.33)],33)
for sx in(-1,1):
    di=(ia-oa)/np.linalg.norm(ia-oa,axis=1)[:,None];e=.005;rw=[]
    for h,c in((1,oa+di*e),(1,ia-di*e),(1-e/.046,ia),(-1+e/.046,ia),(-1,ia-di*e),(-1,oa+di*e),(-1+e/.046,oa),(1-e/.046,oa),(1,oa+di*e)):k=(c[:,1]-1.34)/.33;rw.append(np.stack([sx*(.600+.012*k+h*(.043+.006*k)),c[:,0]*sx,c[:,1]+ZB],1))
    G=nr(rw)[:,::-1];Se.grid(G,bronze(G),flip=False)
for sx in(-1,1):      # border lines and scrolls on the outer faces
    at=lambda U,Z,H:np.stack(np.broadcast_arrays(sx*(.6425+.018*(Z-1.34)/.33+H),U*sx,Z+ZB),-1)
    for m in(1,-1):
        for p_,w in(([(.124,1.350),(.129,1.42),(.131,1.52),(.110,1.592),(.063,1.642),(0,1.659)],.0048),([(.067,1.350),(.069,1.44),(.065,1.505),(.042,1.551),(0,1.567)],.0048),([(.110,1.365),(.084,1.385),(.090,1.425),(.111,1.440),(.103,1.475),(.082,1.480),(.086,1.520),(.108,1.530)],[.004,.0070,.0075,.007,.007,.0075,.0065,.003]),([(.100,1.555),(.074,1.550),(.066,1.580),(.080,1.600),(.050,1.620),(.030,1.602),(.012,1.592),(.004,1.612)],[.003,.0065,.007,.0065,.007,.007,.006,.003])):ribs(at,p_,w,.006,RF,mir=m,step=.017)
# ---------------------------------------------------------------- 4 drums, rim, base, slabs
MB,VN='dcdddb','c2c8cc'
def marble(P,c=MB,seed=0):
    """white marble: grey clouds and a few faint veins following a bent plane"""
    s=P.shape;q=P.reshape(-1,3)+seed;k=np.tile(lin(c),(len(q),1))*(1+.035*NN[0](q)+.02*NN[1](q))[:,None];return k.reshape(s)
dr=Soup(40);AG=[90+360/11*k for k in range(11)];RDr=2.95;ZS=.046
for a in AG:lathe_(dr,[(.1965,0),(.2,.006),(.2,.21),(.2,.4215),(.1965,.4262)],26,MB,None,(RDr*math.cos(rad(a)),RDr*math.sin(rad(a)),ZS),tip=.4268)
COL=dict(br='1f2727',brd='121717',inn='131818',mar='dedfdd',mar2='d6d8d7',neck='b2b2ae',vein='a7b1b9',vein2='b8c0c6',txt='ae6a3e',grn='2f5d50',sl0='989ca1',sl1='8f9499',sl2='a0a3a7',jn='7d7e7e',blk='433f3c',blk2='4d4845',blkt='56504b',g0='7b838c',g1='8b939c',g2='6b737d',g3='9ba2aa',g4='59616b',g5='848b92',bed='78808a',kb='8d837c',sm='5c6c66',earl='3a474a',seal='344040',seald='111616')
b=B('h');l=B('l')
def hexa(P,m):
    for q in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)):b.face([tuple(P[i]) for i in q],m)
b.push(Matrix.Translation((0,0,ZB)))
Rm=[(-.655,-.535),(.655,-.535),(.655,.535),(-.655,.535)]
b.sweep(Rm,[(-.045,1.258),(-.043,1.285),(-.034,1.300),(-.004,1.302),(0,1.306),(0,1.334),(-.004,1.339),(-.082,1.339),(-.086,1.330)],'br',True)
IN=lambda z,k=.030:[(-hx(z)+k,-hy(z)+k,z),(hx(z)-k,-hy(z)+k,z),(hx(z)-k,hy(z)-k,z),(-hx(z)+k,hy(z)-k,z)];T,Bo=IN(1.332,.045),IN(.70)
for i in range(4):j=(i+1)%4;b.face([T[i],T[j],Bo[j],Bo[i]][::-1],'inn')
b.face(Bo,'inn');b.face([(-hx(.652),hy(.652),.652),(hx(.652),hy(.652),.652),(hx(.652),-hy(.652),.652),(-hx(.652),-hy(.652),.652)],'brd')
for sx,sy in LG:x0,x1,y0,y1=sorted((sx*.288,sx*.4815))+sorted((sy*.222,sy*.4175));b.box(x0,x1,y0,y1,.420,.655,'br','t')
b.pop()
# marble base
F4=lambda x,y,z:[(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
def frus(x0,y0,z0,x1,y1,z1,m,top=None):
    A_,C_=F4(x0,y0,z0),F4(x1,y1,z1);[b.face([A_[i],A_[(i+1)%4],C_[(i+1)%4],C_[i]],m) for i in range(4)]
    if top:b.face(C_,top)
b.push(Matrix.Translation((0,0,ZB-.93)));frus(.914,.824,-.04,.914,.824,.184,'mar2');frus(.914,.824,.184,.909,.819,.190,'mar','mar');frus(.663,.553,.19,.663,.553,.316,'neck');b.face(F4(.756,.647,.316)[::-1],'neck');frus(.756,.647,.316,.759,.650,.320,'mar');frus(.759,.650,.320,.655,.544,.925,'mar');frus(.655,.544,.925,.650,.539,.930,'mar','mar')
b.pop()
def rib(P,m,w,n,off=.0008,bd=l):
    """flat ribbon on a plane with normal n"""
    P=np.asarray(P,float);t=np.gradient(P,axis=0);d=np.cross(np.asarray(n,float),t);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-9);W=np.broadcast_to(w,len(P))/2;a=P+n*np.float64(off)+d*W[:,None];c=P+n*np.float64(off)-d*W[:,None];[bd.face([tuple(c[i]),tuple(c[i+1]),tuple(a[i+1]),tuple(a[i])],m) for i in range(len(P)-1)]
def side(r,v,z):
    """point on the sloping side r of the base: v along it, z height"""
    k=(z-.320)/.605;h,d=(.759-.104*k,.650-.106*k) if r%2==0 else (.650-.106*k,.759-.104*k);return Rz(90*r).astype(float)@nr([v,-d,z])+nr([0,0,ZB-.93])
for r in range(4):
    a,c,d=side(r,0,.4),side(r,.1,.4),side(r,0,.6);n=unit(np.cross(c-a,d-a));w=.70 if r%2==0 else .59
    for k in range(9):      # grey veins of the new marble, falling gently
        v=np.linspace(rg.uniform(-w,-.1),rg.uniform(.1,w),12)*(.92 if 1 else 1);z=rg.uniform(.38,.86)+v*rg.uniform(-.10,.02)+.008*np.sin(v*rg.uniform(8,20)+k)+rg.normal(0,.0025,12);ok=(z>.33)&(z<.915);lim=lambda z_:(.759 if r%2==0 else .650)-.105*(z_-.32)/.605-.01
        P=[side(r,x,y) for x,y,o in zip(v,z,ok) if o and abs(x)<lim(y)]
        if len(P)>2:W=np.interp(np.linspace(0,1,len(P)),[0,.3,.7,1],[.001,1,.7,.001])*rg.uniform(.0025,.0065);rib(P,rg.choice(['vein','vein2']),W,n,.0005)
# ring of slabs, drums, link stones, gravel
pol=lambda r,a,z:(r*math.cos(rad(a)),r*math.sin(rad(a)),z)
def fan(r0,r1,a0,a1,z,m,n=4,wall=None):
    A_=np.linspace(a0,a1,n+1);P=[pol(r1,a,z) for a in A_]+[pol(r0,a,z) for a in A_[::-1]];b.face(P,m)
    if wall:
        for i in range(len(P)):p,q=P[i],P[(i+1)%len(P)];b.face([(p[0],p[1],0),(q[0],q[1],0),(*q[:2],ZS),(*p[:2],ZS)],wall)
for k,a in enumerate(AG):
    fan(1.92,3.62,a-13.4,a+13.4,ZS-.007,'jn',4,'sl%d'%(k%3))
    for r0,r1 in((1.92,2.76),(2.768,3.62)):
        for s in(-1,1):x,y=sorted((a+s*.08,a+s*13.4));fan(r0,r1,x,y,ZS,'sl%d'%rg.integers(3),2)
    m=a+360/22;c=nr(pol(1.66,m,0));u=nr(pol(1,m,0));t=nr([-u[1],u[0],0]);h=nr([0,0,.075]);w=.155;d=.095;V8=[c-u*d+t*w,c-u*d-t*w,c+u*d-t*w,c+u*d+t*w];ok=np.cross(V8[1]-V8[0],V8[2]-V8[0])[2]>0;V8=V8 if ok else V8[::-1];b_=[p+h-(p-c)*.03 for p in V8];hexa(V8+b_,'blk' if k%2 else 'blk2');b.face([tuple(p) for p in [q+nr([0,0,.0006]) for q in b_]],'blkt' if k%3 else 'blk2')
S_=3.95;ZG=.022;gf=B('gf');gf.face([(-S_,-S_,ZG),(S_,-S_,ZG),(S_,S_,ZG),(-S_,S_,ZG)],'bed');Gv=Soup(20)
def covered(X,Y,m=0.):
    rr=np.hypot(X,Y);aa=(np.degrees(np.arctan2(Y,X))-90)%(360/11);aa=np.minimum(aa,360/11-aa);return ((rr>1.92+m)&(rr<3.62-m)&(aa<13.4-np.degrees(m/np.maximum(rr,1))))|((np.abs(X)<.914-m)&(np.abs(Y)<.824-m))
GC=nr([lin(c) for c in('788794','8796a4','96a4b1','a5b2be','667481','8d9ba8','b2bdc8')])
def bed(c=.25):
    """level bed, one colour per point; on it lie the stones"""
    n=int(2*S_/c)+1;x=np.linspace(-S_,S_,n);X,Y=np.meshgrid(x,x);C=GC[rg.choice(7,(n,n),p=[.34,.16,.02,.0,.46,.02,0])]*.84;cv=covered(X,Y,.10);i=np.arange(n*n).reshape(n,n);F=np.concatenate([np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[1:,:-1]],-1).reshape(-1,3)]);F=F[~(cv.ravel()[F].all(1))];Gv.tri(np.stack([X,Y,0*X+ZG],-1).reshape(-1,3),F,C.reshape(-1,3))
def chips(n):
    """crushed stone lying flat: small uneven tiles of 4-7 cm, hardly tilted, evenly strewn"""
    g=2*S_/int(2*S_/.080);x=np.arange(-S_+g/2,S_,g);X,Y=[q.ravel() for q in np.meshgrid(x,x)];X=X+rg.uniform(-.026,.026,len(X));Y=Y+rg.uniform(-.026,.026,len(Y));k=np.where(~covered(X,Y,-.03)&(np.abs(X)<S_-.04)&(np.abs(Y)<S_-.04))[0];k=rg.permutation(k)[:n];print('chips',len(k))
    for x,y in zip(X[k],Y[k]):
        r=rg.uniform(.027,.044);a=np.sort(rg.uniform(0,.95,4)+nr([0,1.57,3.14,4.71]))+rg.uniform(0,1.6);q=r*rg.uniform(.7,1.2,4);t=rg.normal(0,.06,2);u,v=q*np.cos(a),q*np.sin(a);c=GC[rg.choice(7,p=[.24,.24,.16,.07,.14,.13,.02])]*rg.uniform(.80,.97);Gv.tri(np.stack([x+u,y+v,ZG+.006+rg.uniform(0,.004)+t[0]*u+t[1]*v],1),[(0,1,2),(0,2,3)],c)
def pebbles(n):
    """broken stones of 3-6 cm lying in it"""
    k=0
    while k<n:
        x,y=rg.uniform(-S_+.05,S_-.05,2)
        if covered(nr([x]),nr([y]),-.02)[0]:continue
        k+=1;m=4 if rg.random()<.6 else 5;r=rg.uniform(.015,.030);h=r*rg.uniform(.55,1.0);a=np.sort(np.arange(m)*2*math.pi/m+rg.uniform(-.35,.35,m))+rg.uniform(0,6);q=rg.uniform(.75,1.2,m)*r;t=rg.uniform(.55,.80,m);B0=np.stack([x+q*np.cos(a),y+q*np.sin(a),np.full(m,ZG-.003)],1);T0=np.stack([x+q*t*np.cos(a),y+q*t*np.sin(a),ZG+h*rg.uniform(.75,1.1,m)],1);c=GC[rg.integers(0,6)]*rg.uniform(.85,1.05);Gv.grid(np.stack([B0,T0]),c*.93,closed=True);Gv.tri(T0,[(0,i,i+1) for i in range(1,m-1)],c)
bed();chips(4400);pebbles(130)
for i,(x0,x1,y0,y1) in enumerate(((-4.11,4.11,-4.11,-3.95),(-4.11,4.11,3.95,4.11),(-4.11,-3.95,-3.95,3.95),(3.95,4.11,-3.95,3.95))):
    n=6 if i==0 else 1;h=.10 if i==0 else .035
    for k in range(n):
        f=lambda a,b2:(a+(b2-a)*k/n+.003,a+(b2-a)*(k+1)/n-.003);(u0,u1),(v0,v1)=(f(x0,x1),(y0,y1)) if i<2 else ((x0,x1),f(y0,y1));c=.02 if i==0 else .008;b.box(u0,u1,v0,v1,0,h-c,'kb','bt');A_=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)];I=[(u0+c*(i>1),v0+c),(u1-c*(i>1),v0+c),(u1-c*(i>1),v1-c),(u0+c*(i>1),v1-c)];b.face([(*p,h) for p in I],'kb');[b.face([(*A_[s],h-c),(*A_[(s+1)%4],h-c),(*I[(s+1)%4],h),(*I[s],h)],'kb') for s in range(4)]
# ---------------------------------------------------------------- lettering
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
_L={}
def rdp(p,e):
    if len(p)<3:return p
    d=p[-1]-p[0];l=np.hypot(*d);k=np.abs(d[0]*(p[:,1]-p[0,1])-d[1]*(p[:,0]-p[0,0]))/l if l>1e-9 else np.hypot(*(p-p[0]).T);i=int(k.argmax());return np.vstack([rdp(p[:i+1],e)[:-1],rdp(p[i:],e)]) if k[i]>e else p[[0,-1]]
def flat(s,h,font='li',e=.018):
    """glyph with its outline simplified: the same shapes for a third of the triangles"""
    if 0xE000<=ord(s[0])<0xE200:P,F,_=MO.glyph(s,font,1);return P*h,F
    if s not in _L:
        P,F,_=MO.glyph(s,font,2);u,ix=np.unique(P.round(5),axis=0,return_inverse=True);T=ix.ravel()[F];ed={}
        for t in T:
            for a,c in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):ed[(a,c)]=1
        nx={}
        for a,c in ed:
            if (c,a) not in ed:nx.setdefault(a,[]).append(c)
        V=[];E=[]
        while nx:
            a=next(iter(nx));lp=[a]
            while True:
                c=nx[lp[-1]].pop()
                if not nx[lp[-1]]:del nx[lp[-1]]
                if c==a:break
                lp.append(c)
            q=u[lp];m=int(np.hypot(*(q-q[0]).T).argmax());q=np.vstack([rdp(q[:m+1],e)[:-1],rdp(np.vstack([q[m:],q[:1]]),e)[:-1]])
            if len(q)<3:continue
            o=len(V);V+=q.tolist();E+=[(o+i,o+(i+1)%len(q)) for i in range(len(q))]
        r_=delaunay_2d_cdt([Vector(v) for v in V],E,[],0,1e-6);p=nr([v[:] for v in r_[0]]);f=nr(r_[2])
        # keep triangles whose centre lies inside the outline (even-odd)
        c=p[f].mean(1);A=nr(V)[nr(E)];x0,y0,x1,y1=A[:,0,0],A[:,0,1],A[:,1,0],A[:,1,1];ins=[]
        for x,y in c:
            k=(y0>y)!=(y1>y);xx=x0[k]+(y-y0[k])*(x1[k]-x0[k])/(y1[k]-y0[k]);ins.append((xx>x).sum()%2==1)
        f=f[nr(ins)];a=p[f];sg=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])<0;f[sg]=f[sg][:,::-1];_L[s]=(p,f)
    p,f=_L[s];return p*h,f
def lay(P2,F2,fn,m):Q=[tuple(fn(u,v)) for u,v in P2];[l.face([Q[i] for i in t],m) for t in F2]
n=unit(np.cross(side(0,.1,.4)-side(0,0,.4),side(0,0,.6)-side(0,0,.4)))
def base_char(s,x,z,h,m='txt'):P,F=flat(s,h);lay(P,F,lambda u,v:side(0,x+u,z+v)+n*.0012,m)
for c in range(12):      # the long text of the south face: twelve columns of eight signs, as worn marks
    for i in range(8):base_char(MO.W_(1,c*8+i+3),.528-c*.0862,.842-.0585*i,.047)
for c,(x,z,k) in enumerate(((-.514,.668,10),(-.562,.622,8))):
    for i in range(k):base_char(MO.W_(1,c*20+i),x,z-.0262*i,.020)
def wallpt(r,off):
    d=hy if r%2==0 else hx;R=Rz(90*r).astype(float);return lambda u,v:R@nr([u,-d(v)-.0012-off,v+0])+nr([0,0,ZB])
bx_=lambda x0,z0,x1,z1:[(x0,z0),(x1,z0),(x1,z1),(x0,z1),(x0,z0)];mr=lambda p:[(1-a,c) for a,c in p]
def xin(z0,k):return [[(.1,z0+.60*k),(.13,z0+.25*k),(.33,z0+.05*k),(.5,z0+.28*k),(.5,z0+.62*k)],[(.5,z0+.28*k),(.70,z0+.05*k),(.9,z0+.25*k),(.88,z0+.60*k)],[(.33,z0+.55*k),(.31,z0+.32*k)]]
SEAL=dict(自=[[(.5,1.5),(.5,1.30)],[(.5,1.30),(.2,1.15),(.13,.75),(.18,.25),(.5,0),(.82,.25),(.87,.75),(.8,1.15),(.5,1.30)],[(.15,.88),(.85,.88)],[(.15,.48),(.85,.48)]],強=[[(.03,1.42),(.36,1.42),(.36,1.12),(.07,1.12),(.07,.80),(.38,.80),(.38,.18),(.20,.0)],bx_(.58,1.18,.95,1.45),[(.76,1.08),(.76,.05)],bx_(.56,.52,.97,.95),[(.50,.02),(.76,.05),(1.0,.14)],[(.90,.34),(1.0,.14)]],不=[[(.04,1.42),(.96,1.42)],[(.5,1.42),(.5,0)],[(.5,1.12),(.22,.92),(.12,.55),(.12,0)],[(.5,1.12),(.78,.92),(.88,.55),(.88,0)]],
 息=[[(.5,1.5),(.5,1.40)],[(.5,1.40),(.25,1.30),(.22,.95),(.5,.74),(.78,.95),(.75,1.30),(.5,1.40)],[(.22,1.20),(.78,1.20)],[(.23,1.0),(.77,1.0)]]+xin(0,1.),厚=[[(.97,1.44),(.18,1.44),(.18,.70),(.02,0)],bx_(.36,.90,.88,1.26),[(.36,1.08),(.88,1.08)],[(.36,.74),(.88,.74),(.62,.52),(.62,0),(.45,.02)],[(.30,.36),(.95,.36)]],德=[[(.30,1.5),(.03,1.22)],[(.30,1.18),(.03,.90)],[(.18,1.02),(.18,0)],[(.42,1.36),(1.0,1.36)],[(.71,1.5),(.71,1.2)],bx_(.44,.92,.98,1.2),[(.62,.92),(.62,1.2)],[(.80,.92),(.80,1.2)],[(.42,.76),(1.0,.76)],[(.45,.55),(.47,.2),(.60,.03),(.71,.25),(.71,.6)],[(.71,.25),(.84,.03),(.97,.2),(.97,.55)]],
 載=[[(.05,1.34),(.98,1.34)],[(.34,1.5),(.34,1.10)],[(.08,1.10),(.62,1.10)],bx_(.10,.46,.58,.90),[(.10,.68),(.58,.68)],[(.34,1.0),(.34,0)],[(.04,.24),(.64,.24)],[(.72,1.5),(.76,.85),(1.0,.04)],[(.97,.85),(.66,.10)]],物=[[(.03,1.42),(.10,1.10),(.44,1.10),(.51,1.42)],[(.27,1.5),(.27,0)],[(.03,.60),(.51,.60)],[(.68,1.5),(.58,1.0)],[(.64,1.26),(1.0,1.22),(.98,.45),(.84,0)],[(.84,1.22),(.58,.62)],[(.91,.95),(.58,.25)]],
 清=[[(.20,1.5),(.14,1.1),(.26,.7),(.18,0)],[(.03,1.25),(.06,.92)],[(.03,.62),(.06,.30)],[(.39,1.25),(.35,.92)],[(.39,.62),(.35,.30)],[(.52,1.38),(1.0,1.38)],[(.55,1.14),(.97,1.14)],[(.50,.90),(1.0,.90)],[(.76,1.5),(.76,.90)],[(.55,0),(.55,.70),(.97,.70),(.97,0)],[(.55,.46),(.97,.46)],[(.55,.23),(.97,.23)]],華=[[(.16,1.5),(.20,1.24),(.38,1.24),(.42,1.5)],[(.58,1.5),(.62,1.24),(.80,1.24),(.84,1.5)],[(.5,1.16),(.5,0)],[(.04,1.0),(.96,1.0)],[(.18,.90),(.18,.62),(.5,.62)],[(.82,.90),(.82,.62),(.5,.62)],[(.02,.44),(.98,.44)],[(.20,.22),(.80,.22)]],
 世=[[(.02,.92),(.98,.92)],[(.20,1.30),(.20,.16),(.95,.16)],[(.50,1.42),(.50,.50)],[(.80,1.42),(.80,.50),(.50,.50)]],紀=[[(.26,1.5),(.08,1.24),(.40,1.02),(.26,.80)],[(.26,1.5),(.43,1.24),(.10,1.02),(.26,.80)],[(.26,.80),(.26,0)],[(.12,.52),(.05,.10)],[(.40,.52),(.47,.10)],[(.60,1.32),(.96,1.32),(.96,.90),(.62,.90),(.62,.14),(1.0,.14),(1.0,.42)]],鼎=[bx_(.28,.86,.72,1.5),[(.28,1.28),(.72,1.28)],[(.28,1.07),(.72,1.07)],[(.28,.92),(.06,.80),(.06,.40),(.36,.40),(.36,0)],[(.72,.92),(.94,.80),(.94,.40),(.64,.40),(.64,0)],[(.20,.66),(.20,.0)],[(.80,.66),(.80,.0)]])
def seal(ch,r,x,z,w,h):
    f=wallpt(r,0);R=Rz(90*r).astype(float);nn=R@unit(nr([0,-1,-.12]))
    for pts in SEAL[ch]:
        p=np.array(pts,float);p=p if len(p)<4 or np.allclose(p[0],p[-1]) and len(p)==5 else spline(p,8);p=np.array([p[0]+(p[1]-p[0])*t for t in(0,.5,1)]) if len(p)==2 else p
        Q=nr([f(x+(a-.5)*w,z+(c/1.5-.5)*h) for a,c in p])
        if len(p)==5 and np.allclose(p[0],p[-1]):
            for i in range(4):e=unit(Q[i+1]-Q[i])*.003;rib(nr([Q[i]-e,Q[i+1]+e])+nr([0,0,-.0022])-R@nr([.0,0,0]),'seald',.0095,nn,.0010);rib(nr([Q[i]-e,Q[i+1]+e]),'seal',.0066,nn,.0045)
        else:rib(Q+nr([0,0,-.0022]),'seald',.0095,nn,.0010);rib(Q,'seal',.0066,nn,.0045)
for i,c in enumerate('自強不息厚德載物'):seal(c,0,.292-.0834*i,.990,.056,.105)
for i,c in enumerate('清華世紀鼎'):seal(c,2,.262-.131*i,.990,.074,.108)
def small(r,k,z,h,w,sd):      # the two lines on the short sides: too small to read in any photograph
    f=wallpt(r,.0012);x=-(k-1)*w/2
    for i in range(k):P,F=flat(MO.W_(1,sd+i),h);lay(P,F,lambda u,v:f(x+i*w+u,z+v),'sm')
for r in(1,3):small(r,11,1.012,.024,.0320,r*20);small(r,9,.962,.020,.0300,r*20+13)
DEPT={6:'無線電電子學系',7:'自動控制系'}      # the two names the photographs let us read (drums at -74 and -41 degrees); the others are worn marks
def drumtext(k,s,inner,x0,zt,h,m='grn'):
    a=AG[k];c=nr(pol(RDr,a,ZS));aa=rad(a+(180 if inner else 0))
    for i,ch in enumerate(s):
        P,F=flat(ch,h);zc=zt-h*1.16*i;lay(P,F,lambda u,v:c+nr([.2012*math.cos(aa+(x0+u)/.2),.2012*math.sin(aa+(x0+u)/.2),zc+v]),m)
for k in range(11):
    s=DEPT.get(k) or MO.W_(5+k%3,k*9+3);drumtext(k,s,False,0,.372,.0455 if k in DEPT else .040)
    for c in ():drumtext(k,MO.W_(3,k*17+c*5+1),True,(.5-c)*.06,.345,.026)
    c=nr(pol(RDr,a,ZS))
    for j in range(3):
        a0=rg.uniform(0,6.3);sp=rg.uniform(.9,2.2);z0=rg.uniform(.12,.33);dz=rg.uniform(-.16,.16);m=8;w=rg.uniform(.004,.010);v_=[]
        for i in range(m+1):
            t=i/m;al=a0+sp*t;z=min(.415,max(.01,z0+dz*(t-.5)*2+.012*math.sin(5*t+j)));h=w*math.sin(math.pi*(.04+.92*t));v_.append([c+nr([.2016*math.cos(al),.2016*math.sin(al),z+s*h/2]) for s in(-1,1)])
        for p,q in zip(v_,v_[1:]):l.face([tuple(p[0]),tuple(q[0]),tuple(q[1]),tuple(p[1])],'vein2' if j else 'vein')
for r_,(h_,d_) in enumerate(((.914,.824),(.824,.914))*2):      # and on the plinth
    R=Rz(90*r_).astype(float)
    for j in range(5):
        x=np.linspace(0,rg.uniform(.2,.7),9)+rg.uniform(-h_+.02,h_-.72);z=rg.uniform(.05,.15)+(x-x[4])*rg.uniform(-.12,.12)+rg.normal(0,.002,9);rib(nr([R@nr([u,-d_,v])+nr([0,0,ZB-.93]) for u,v in zip(x,np.clip(z,.01,.178))]),'vein2',np.sin(np.linspace(.1,3.04,9))*rg.uniform(.003,.007),R@nr([0,-1.,0]),.0008)
# ---------------------------------------------------------------- 5 put together
def tint(S,f):S.all();S.C[0]=f(S.T[0]);return S
N2=Soup(30).hard(b,COL,.60);N2.all();k=np.max(np.abs(N2.C[0][:,0]-lin(COL['br'])),axis=1)<1e-6;N2.C[0][k]=bronze(N2.T[0][k])
for m_ in('mar','mar2'):k=np.max(np.abs(N2.C[0][:,0]-lin(COL[m_])),axis=1)<1e-6;N2.C[0][k]=marble(N2.T[0][k],COL[m_])
for m_ in('sl0','sl1','sl2'):k=np.max(np.abs(N2.C[0][:,0]-lin(COL[m_])),axis=1)<1e-6;N2.C[0][k]*=(1+.05*NN[1](N2.T[0][k].reshape(-1,3))+.04*NN[2](N2.T[0][k].reshape(-1,3))).reshape(-1,3,1)
tint(dr,marble);LT.hard(l,COL,9)
FA=Soup(38);FA.hard(gf,COL,99)
for r in range(4):
    at=WA(r);f=hx if r%2==0 else hy;zz=nr([.652,.90,1.095,1.24,1.30]);G=at(np.outer(f(zz),[-1,1]),np.repeat(zz[:,None],2,1),0.);FA.grid(G,nr([lin(c) for c in('1c2323','1c2323','212929','212929',BR)])[:,None].repeat(2,1))
for sx,sy in LG:lathe_(FA,[(.098,0),(.098,.43)],7,'1b2222',None,(sx*.388,sy*.322,ZB))
fb=B('fb')
for s in(-1,1):
    for y0,y1,z0,z1 in((-.135,-.06,1.33,1.60),(.06,.135,1.33,1.60),(-.10,.10,1.555,1.67)):fb.box(s*.555,s*.652,y0,y1,z0+ZB,z1+ZB,'br','b')
FA.hard(fb,COL,9)
for a in AG:lathe_(FA,[(.2,0),(.2,.425),(.001,.427)],8,MB,None,(RDr*math.cos(rad(a)),RDr*math.sin(rad(a)),ZS))
q=Soup(38).hard(b,COL,9);q.all();A_=np.linalg.norm(np.cross(q.T[0][:,1]-q.T[0][:,0],q.T[0][:,2]-q.T[0][:,0]),axis=1)/2;FA.T.append(q.T[0][A_>.004]);FA.C.append(q.C[0][A_>.004]);FA.tag.append(q.tag[0][A_>.004])
print('bronze relief',Z_.n(),'planes',H_.n(),'ears',Se.n(),'drums',dr.n(),'hard',N2.n(),'gravel',Gv.n(),'letters',LT.n(),'far',FA.n(),flush=True)
if __name__=='__main__':save2('mon_ding',[(Z_,None),(Se,None),(dr,None),(N2,None),(H_,.82),(Gv,.94),(LT,.95)],FA,ao=.55,ao_r=.16)
