"""mon_mayuehan: Ma Yuehan (John Ma) by Guo Jiaduan, 1986, pinkish granite, bush-hammered; seated on a rock, right hand on the hip, left hand on the thigh, bow tie, short sleeves, shorts, bare feet.
Sizes: camera fit of two photos (research/sc_wen_ma.md); scale from the sculptor's list of works (2.2 m). Origin = middle of the plinth on the ground, front -y, metres.   blender -b -P blender/sc_mayuehan.py [-- draft]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit as SK
ip=lambda z,zs,vs:np.interp(z,zs,vs).astype(np.float32)
HP=.213;W=1.75;DP=1.717
# ------------------------------------------------------------------ head: modelled in head millimetres (x own left, w forward, z up from the pupils) on landmarks measured in both photos
HC,HS=(.100,.030,2.243),1.33;HR=Rz(18)@Rx(1)@Ry(1)
gs=lambda t,s:np.exp(-(t/s)**2)
EX_,EU,EL,EH=34.5,11.5,-4.,22.5                                                       # eye: middle, highest point of the upper lid, lowest of the lower lid, half width
def lids(u):
    k=np.clip(1-(u/EH)**2,0,1);return 4+(EU-4)*k**.62,4+(EL-4)*k**.8
ZM=lambda X:-61.+.0027*np.minimum(X,39)**2-1.2*gs(X,7)                                # mouth line
FZ,FX=(-90,-80,-70,-60,-52,-45,-37),(43,45,46,45,42.5,37,28)                          # fold from the nose round the mouth
def ear(p):
    """ear in its own frame: a forward, b up, c out of the skull"""
    q=(p-A(84,-6,-23))@(Rz(-44)@Ry(5)).astype(np.float32);c,a,b=q.T;s=np.stack([c,a,b],1);g=1+.0045*np.clip(b,-40,40)          # wider above
    o=np.stack([c,a/g,b],1);r=ell(o,(3,0,0),(7,20,38.5));r=smax(r,-ell(o,(13,3,5),(9,13,22)),2.5)                           # shell and hollow
    r=smin(r,chain(s,[(6,17,12),(8,14,28),(9.5,0,35),(10,-14,28),(10,-20,8),(8,-15,-14),(6,-6,-27)],[3,3.6,4,4,4,3.6,3.4],2.),2.)
    r=smin(r,chain(s,[(8,6,18),(9,-6,16),(9,-11,2),(8,-7,-10),(7,2,-16)],[1.8,2.4,2.6,2.6,2.4],2.),3.);r=smin(r,ell(s,(5,16,-5),(4.5,4.5,7)),3.);return smin(r,ell(s,(4.5,2,-30),(5.5,10,10)),4.)
def headmm(q):
    x,w,z=q.T;X=np.abs(x);p=np.stack([X,w,z],1);fr=sst(30,50,w)
    d=ell(p,(0,-10,30),(100,98,93));d=smin(d,ell(p,(0,10,-44),(84,68,73)),30.);d=smin(d,ell(p,(44,28,-52),(35,42,33)),26.)                                              # broad bald skull, heavy jaw
    d=smin(d,ell(p,(45,44,-30),(32,29,27)),24.);d=smin(d,ell(p,(0,61,-59),(42,28,30)),18.);d=smin(d,ell(p,(0,62,-97),(31,22,19)),16.)
    d=smin(d,chain(p,[(11,75.5,19),(32,73,24.5),(56,58,18)],[6.5,5.5,6],4.),9.)                                                 # brow
    d=smax(d,-ell(p,(36,87,3),(26,14.5,12)),9.)                                                                              # socket
    u=X-EX_;zu,zl=lids(u);c=(EX_,55.5,5);ball=ell(p,c,(23,20.3,19));a=np.hypot(u+1.5,z-6.5);ball=ball+(1.2*gs(a-7.6,1.2)+2.6*gs(a,3.))*(w>50)
    lid=ell(p,c,(27.5,24,23));lid=smax(lid,np.minimum(zu-z,z-zl)*.9,1.1);lid=np.where(np.abs(u)<EH+8,lid,99.);d=smin(d,lid,3.);d=np.minimum(d,ball)
    d=d+.35*gs(z-zu-5.,1.7)*sst(23,15,np.abs(u))*fr                                                                         # crease over the lid
    d=smin(d,ell(p,(36,61,-10),(19,13,7)),4.);d=d+1.5*gs(z+17.5-.010*u*u,2.4)*sst(21,12,np.abs(u))*fr                        # pouch
    n=chain(p,[(0,77,20),(0,82,-4),(0,86,-22)],[10.5,11.5,13],6.);n=smin(n,ell(p,(0,86,-27),(16.5,14,12.5)),4.);n=smin(n,ell(p,(19,79,-29.5),(9,13,9)),4.);n=smax(n,-ell(p,(10,85,-38.5),(4.6,6,3.4)),1.5);d=smin(d,n,6.)   # broad nose
    d=d+1.4*gs(x+4,3.6)*sst(12,20,z)*sst(43,32,z)*fr+0.8*gs(X-12-.25*(z-15),2.6)*sst(12,17,z)*sst(30,22,z)*fr                # frown
    zm=ZM(X);d=d-1.2*gs(z-zm-5.,4.5)*sst(34,14,X)*fr-1.9*gs(z-zm+6.4,5.)*sst(32,14,X)*fr                                   # lips barely in relief
    d=d+2.7*gs(z-zm,1.4)*sst(40,32,X)*fr+1.8*np.exp(-((X-36)**2+(z+55.5)**2)/22.)*fr;d=d+3.*gs(z+82+.004*x*x,5.5)*sst(30,8,X)*fr+.9*gs(x,2.6)*sst(-56,-52,z)*sst(-41,-45,z)*fr
    d=smin(d,ell(p,(0,60,-84),(44,22,30)),14.)*1.
    f=X-ip(z,FZ,FX);g=sst(-34,-41,z)*sst(-82,-58,z)*fr;d=d+1.9*gs(f+1.,4.8)*g-1.2*gs(f-9,7)*g                                  # folds
    return smin(d,ear(p-(A(3,0,0)+np.where(x>0,1,0)[:,None]*A(-3,0,8))),3.)
def headf(P):
    if far(P,HC,.34):return ln(P-A(*HC))-.30
    q=hframe(P,HC,HR,HS);d=headmm(q)*.001*HS;nk=limb(P,(.101,.060,1.98),(.106,.050,2.14),(.103,.094));e=(-101.-.46*np.clip(q[:,1],-30,80)-q[:,2])*.0012      # second chin: a roll round the neck
    return smin(smin(d,smax(nk-.0085*sst(-45,5,q[:,1]),e,.009),.006),smax(nk,2.02-P[:,2],.004),.006)
# ------------------------------------------------------------------ body
ZT=(1.20,1.40,1.55,1.70,1.85,1.94,2.01)
SLr,ELr,WRr=(-.140,.070,1.920),(-.410,.060,1.735),(-.190,.000,1.440);SLl,ELl,WRl=(.318,.070,1.910),(.402,.070,1.620),(.236,-.262,1.418)
HPr,KNr,ANr=(-.085,.12,1.275),(-.205,-.262,1.240),(-.178,-.300,.692);HPl,KNl,ANl=(.15,.12,1.275),(.262,-.268,1.240),(.004,-.360,.655)
FI=(((.094,-.262,1.340),(.078,-.331,1.284),(.083,-.343,1.230)),((.133,-.288,1.347),(.103,-.345,1.285),(.100,-.348,1.219)),((.177,-.352,1.332),(.137,-.362,1.280),(.118,-.353,1.222)),((.214,-.394,1.307),(.168,-.386,1.268),(.136,-.362,1.227)))
def _hl(P):
    """left hand: four long fingers close together, half sunk in the cloth; every joint measured in the front photo and dropped on the thigh; the thumb does not show"""
    if far(P,(.16,-.32,1.31),.20):return ln(P-A(.16,-.32,1.31))-.16
    b=un([limb(P,(.236,-.262,1.418),k,(.040,.0205)) for k,_,_ in FI],.03);f=None
    for a,c,e in FI:g=un([limb(P,a,c,(.0175,.0150)),limb(P,c,e,(.0150,.0120))],.012);f=g if f is None else smin(f,g,.010)
    return smin(b,f,.012)
_hr=hand((-.183,-.010,1.430),(.18,.10,-.95),(.75,.5,.2),'R',1.34,curl=((10,20,10),)*4,spread=.5,thumb=6)
def shin(P,k,a,sg):
    k,a=np.array(k),np.array(a);d=unit(a-k);b=unit(np.array([0,1.,0])-d*d[1]);t=lambda s,o=0,x=0:k+(a-k)*s+b*o+np.array([x*sg,0,0])
    return un([limb(P,t(0),t(1),(.094,.097,.075,.060)),limb(P,t(.12,.030,.004),t(.55,.026,.004),(.062,.074,.048)),limb(P,t(.05,-.030),t(.85,-.016),(.046,.036))],.03)
def feet(P):
    """short, broad, soles sunk into the shelf, toes one soft front with four faint furrows (photo)"""
    o=[]
    for an,ba,to,w,g in(((.004,-.350,.655),(.018,-.440,.582),(.034,-.492,.546),.021,8),((-.178,-.290,.692),(-.232,-.392,.630),(-.278,-.450,.598),.018,-38)):
        an,ba,to=map(np.array,(an,ba,to));R=Rz(g);k=A(*R[:,0]);f=un([limb(P,an,ba,(.057,.050)),limb(P,ba,to,(.052,.036)),ell(P,to+(ba-to)*.35-np.array([0,0,.012]),(w*3.5,.058,.034),R),ell(P,an+(0,.035,-.03),(.050,.055,.055))],.035)
        t=(P-A(*to))@k;c=(P-A(*to))@A(*unit(to-ba));o.append(f+.0055*sum(np.exp(-((t-w*i)/.0045)**2) for i in(-1.6,-.6,.5,1.5))*sst(-.035,-.012,c))
    return un(o,.01)
COL_Z=lambda y:2.050+.25*(y+.045)                                                                                          # edge of the shirt round the neck
def body(P):
    x,y,z=P.T
    hw=ip(z,ZT,(.235,.222,.224,.232,.250,.232,.150));cx=ip(z,ZT,(.035,.040,.048,.060,.082,.092,.098));fy=ip(z,ZT,(-.150,-.178,-.186,-.176,-.128,-.070,-.020));by=ip(z,ZT,(.285,.270,.262,.258,.245,.215,.160));cy,hy=(fy+by)/2,(by-fy)/2
    u,v=np.abs(x-cx)/hw,np.abs(y-cy)/hy;a=(u**2.5+v**2.5)**.4;d=(a-1)*np.minimum(hw,hy)*.92;d=smax(d,z-2.01,.05);d=smax(d,1.18-z,.03)
    d=smin(d,un([limb(P,(.100,.075,1.995),SLl,(.092,.098)),limb(P,(.090,.075,1.998),SLr,(.092,.097))],.04),.05)
    d=d-.010*np.exp(-(((x-.075)/.20)**2+((z-1.80)/.09)**2))*(y<0)                                                       # chest
    # shorts: thighs with a straight falling hem, cloth between them
    th=un([limb(P,HPr,KNr,(.158,.152,.142)),limb(P,HPl,KNl,(.160,.152,.142))],.05);th=smin(th,un([limb(P,(-.205,-.240,1.22),(-.203,-.230,1.02),(.142,.142)),limb(P,(.262,-.250,1.22),(.262,-.238,1.02),(.142,.143))],.03),.03)
    th=smin(th,rbox(P,(.02,-.10,1.19),(.24,.235,.11),.05),.06);hz=1.108+.010*np.sin(x*9+.6);th=smax(th,hz-z,.005);th=th-.004*sst(hz+.052,hz+.046,z);d=smin(d,th,.06)
    # stone left standing between the arms and the trunk (both photos: no light comes through)
    w1=smax(poly2(x,z,[(-.05,1.92),(-.20,1.89),(-.385,1.735),(-.21,1.42),(-.20,1.33),(-.05,1.33)]),np.abs(y-.125)-.075,.07);w2=smax(poly2(x,z,[(.20,1.90),(.36,1.80),(.410,1.63),(.378,1.45),(.385,1.20),(.18,1.20)]),np.abs(y-.060-.10*sst(1.7,1.4,z))-.125,.08);d=smin(d,smin(w1,w2,.01),.045)
    # arms
    for S,E,Wr,r0,r1,te in((SLr,ELr,WRr,.095,.090,.92),(SLl,ELl,WRl,.097,.096,.93)):
        S,E,Wr=map(np.array,(S,E,Wr));e=unit(E-S);c=S+(E-S)*te
        fo=un([limb(P,E,Wr,(.066,.068,.054,.042)),limb(P,S+(E-S)*.6,E,(.064,.066))],.02);d=smin(d,fo,.012)
        sl=limb(P,S,E+e*.05,(r0,.090,r1));sl=smax(sl,(P-A(*c))@A(*e),.006);sl=np.minimum(sl,smax(limb(P,S+(E-S)*.6,E+e*.05,(r1+.002,r1+.0055)),np.abs((P-A(*(c-e*.022)))@A(*e))-.021,.004));d=smin(d,sl,.012)
    d=smin(d,_hl(P),.009);d=smin(d,_hr(P),.012)
    d=smin(d,shin(P,(-.200,-.236,1.17),ANr,-1),.006);d=smin(d,shin(P,(.215,-.250,1.17),ANl,1),.006);d=smin(d,feet(P),.03)
    if not far(P,(.10,.03,2.03),.24):                                                                                    # shirt closes round the neck, no standing collar
        co=smax(limb(P,(.101,.060,1.95),(.106,.050,2.14),(.118,.099)),(z-COL_Z(y)),.004);d=smin(d,co,.022)
    return d
TP=[(-.004,.010),(.012,.024),(.050,.021),(.079,.008),(.090,-.024),(.076,-.040),(.046,-.030),(.014,-.014),(0,-.018),(-.014,-.014),(-.046,-.030),(-.074,-.042),(-.088,-.026),(-.077,.006),(-.050,.020),(-.012,.024)]
def tie(P):
    """bow tie: 7 mm of relief over the shirt, both loops drooping, the knot only a pinch (a mesh of its own, finer)"""
    return smax(body(P)-.0065*np.exp(-((np.abs(P[:,0]-.108)-.055)/.05)**2)-.002,poly2((P[:,0]-.106)/.86,P[:,2]-2.005,TP)-.004,.014)
# ------------------------------------------------------------------ rock
_c=np.random.default_rng(21);FD=_c.normal(size=(24,3));FD=(FD/np.linalg.norm(FD,axis=1)[:,None]).astype(np.float32);FP=_c.uniform(0,1,24).astype(np.float32)
def breaks(P,wl,am,s0,n=5):
    """calm broken stone: folded planes, continuous (no torn edges); wl wave length, am height"""
    q=P+.10*wl*np.sin(P[:,[1,2,0]]*(6.3/wl/.8)+s0);o=0
    for i in range(n):t=(q@FD[(s0+i)%24])/(wl*(.8+.13*i))+FP[(s0+i)%24];o=o+np.abs(t-np.floor(t)-.5)*4-1
    return o*am/math.sqrt(n)
PL=[(-.475,-.43),(-.25,-.515),(-.03,-.545),(.31,-.505),(.405,-.22),(.500,.10),(.505,.36),(.25,.47),(-.30,.46),(-.47,.28)]
def rock(P):
    """a few large calm breaks: outline of the foot polygon, shelf under the feet, solid mass behind the shins, one crisp front corner"""
    x,y,z=P.T;kl=ip(z,(.21,.39,.52,.62,.82,1.0,1.2),(1.,1.02,.95,.84,.75,.79,.77));kr=ip(z,(.21,.32,.52,.91,1.10,1.26),(1.,1.,.955,.91,.86,.76));kb=ip(z,(.21,.6,1.0,1.26),(1.,.92,.74,.62))
    d=poly2(x/np.where(x<0,kl,kr),y/np.where(y>0,kb,1.),PL)
    h=z+.06*x;yf=ip(h,(.45,.505,.535,.57,.63,.72,.85,1.12),(-.70,-.56,-.475,-.41,-.355,-.315,-.300,-.285))-.090*gs(x-.04,.105)*sst(.76,1.08,z)-.075*sst(.265,.31,np.abs(x-.02))*sst(.90,1.06,z)
    d=smax(d,(yf-y)*.75,.007);d=smax(d,z-1.24,.05);d=smax(d,-ell(P,(.20,-.43,.605),(.14,.10,.075),Rz(-20)),.05)                                       # hollow beside the left foot
    for p,n in(((.40,-.30,.62),(.75,-.62,.22)),((.44,-.02,.85),(.90,-.18,.38)),((-.42,.05,1.0),(-.93,.10,.33)),((-.36,-.47,.36),(-.50,-.84,.18)),((.10,-.525,.285),(.12,-.80,-.58))):d=smax(d,plane(P,p,n),.006)
    return d+breaks(P,.38,.016,1)+breaks(P,.12,.0013,9)+breaks(P,.07,.0035,3)*sst(.66,.56,z)*sst(.42,.50,z)
def ma(P):
    """figure and rock are one block: they run into each other, most at the feet"""
    return smin(body(P),rock(P),.014+.040*sst(.86,.64,P[:,2]))
def mort(P):
    x,y,z=P.T;return smax(poly2(x/1.03,y/1.03,PL)+breaks(P,.07,.006,4),z-(HP+.030+.010*np.sin(x*17)+.008*np.sin(y*23)),.006)
def even(P,F,n,keep=None):
    """like the kit's reduction, but with fine steps of keep, so that the face runs without a visible border into the coarser skull"""
    if keep is None or len(F)<=n:return _red(P,F,n)
    o=SK._obj(P,F);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True;g=o.vertex_groups.new(name='k');q=np.round(np.clip(keep,0,1)*20000).astype(int)
    for v in np.unique(q):g.add(np.where(q==v)[0].tolist(),float(v)/20000,'REPLACE')
    m.vertex_group='k';m.invert_vertex_group=True;m.vertex_group_factor=1.;bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=e.to_mesh();p=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',p);r.calc_loop_triangles();t=np.empty(len(r.loop_triangles)*3,int);r.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();bpy.data.objects.remove(o);return p.reshape(-1,3),t.reshape(-1,3)
_red=SK.reduce_;SK.reduce_=even
FIG='a3948f';NEAR=46950
def grain(name,parts):
    """second pass over the saved near level: speckled granite. Every point gets its own mineral tone and a slightly turned normal (parts: list of (triangles, tone, turn))"""
    f=DIR+name+'.npz';z=dict(np.load(f));C,N,F=z['C1'].copy(),z['N1'].copy(),z['F1'];g=np.random.default_rng(3);o=0
    P=z['P1'];rk=np.zeros(len(P));k=parts[0][0];u=np.unique(F[:k]);q=P[u];rk[u]=sst(-.01,.01,body(q)-rock(q))                       # the rock is rougher than the figure
    for n,t,a in parts:
        u=np.unique(F[o:o+n]);o+=n;r=g.normal(size=len(u)).clip(-2,2);r=np.where(g.random(len(u))<.09,-3.2,r);t=t*(1+.4*rk[u][:,None]);a=a*(1+.9*rk[u][:,None]);C[u]*=1+t*r[:,None]*(1+t*.15*g.normal(size=(len(u),3)));N[u]+=a*g.normal(size=(len(u),3))
    z['C1']=C.clip(0,1).astype('f4');z['N1']=(N/np.linalg.norm(N,axis=1)[:,None]).astype('f4');np.savez_compressed(f,**z)
COL=dict(blk='161d27',top='2f3944',joint='121416',gold='c0983f',kerb='a39c90',peb1='25292c',peb2='303437',peb3='1d2023',bed='1c1f22',cem='8b857a')
def site(b):
    """black plinth of slabs, pebble bed, kerb: seen in the photo; bed and kerb left, right and behind measured, the front edge of the bed inferred"""
    w,d=W/2,DP/2;b.box(-w+.004,w-.004,-d+.004,d-.004,0,HP-.004,'joint','b');xs=[-w,-w+.447,-w+.852,-w+1.271,w]
    for a,c in zip(xs,xs[1:]):b.box(a+.0015,c-.0015,-d,-d+.02,0,HP-.021,'blk','n');b.box(a+.0015,c-.0015,d-.02,d,0,HP-.021,'blk','s')
    ys=[-d-.004,-d+.44,-d+.86,-d+1.28,d+.004]
    for a,c in zip(ys,ys[1:]):
        for x0,x1 in((-w,-w+.02),(w-.02,w)):b.box(x0,x1,a+.0015,c-.0015,0,HP-.021,'blk','')
        for e,f in zip(xs,xs[1:]):b.box(e+(.0015 if e>-w else -.004),f-(.0015 if f<w else -.004),a+.0015,c-.0015,HP-.019,HP,'top','')
    y=-d-.0028;text(b,'马约翰教授体育教育家',-.005,.128,.088,'gold','xing',y,step=.96);[text(b,t,x,.062,.047,'gold','lat',y) for t,x in(('(',-.180),('1882',-.097),('1966',.070),(')',.155))];text(b,'郭嘉端 作',-.720,.052,.032,'gold','xing',y);text(b,'清华大学 敬立',.600,.066,.034,'gold','xing',y);text(b,'一九八六年四月',.660,.028,.022,'gold','xing',y)
    x0,x1,y0,y1=-1.58,1.62,-1.55,1.50;b.face([(x0,y0,.012),(x1,y0,.012),(x1,y1,.012),(x0,y1,.012)],'bed')
    k=[(x0-.13,x0,-.25,y1+.13),(-2.40,x0-.13,-.25,-.12)];n=0
    for a,c,e,f in k:
        L_=max(c-a,f-e);m=round(L_/.62)
        for i in range(m):b.box(*((a,c,e+(f-e)*i/m+.002,e+(f-e)*(i+1)/m-.002) if f-e>c-a else (a+(c-a)*i/m+.002,a+(c-a)*(i+1)/m-.002,e,f)),0,.10,'kerb','b')
    for i in range(7):b.box(x0+i*.62+.002,x0+(i+1)*.62-.002,y1,y1+.13,0,.10,'kerb','b')
    r=np.random.default_rng(2);n=0
    while n<1500:
        x,y=r.uniform(x0+.03,x1-.03),r.uniform(y0+.03,y1-.03)
        if abs(x)<w+.03 and abs(y)<d+.03:continue
        s=r.uniform(.022,.036);a=r.uniform(0,6.3);p=[(x+s*math.cos(a+k*math.pi/2),y+s*.72*math.sin(a+k*math.pi/2),.012) for k in range(4)];q=(x,y,.012+s*.62);m=('peb1','peb2','peb3')[r.integers(3)];n+=1
        for k in range(4):b.face([p[k],p[(k+1)%4],q],m)
KP=.0003
if __name__=='__main__':
    H=sculpt(headf,(-.12,-.18,2.00),(.32,.26,2.44),.0022);M=sculpt(ma,(-.58,-.66,HP-.02),(.58,.56,2.16),.0046);TI=sculpt(tie,(.0,-.14,1.94),(.22,.02,2.05),.0025);Q=sculpt(mort,(-.58,-.66,HP-.03),(.60,.60,HP+.07),.007)
    c=lambda L,m=None:(m or M).cast(spline([(a,0,b_) for a,b_ in L],16),(0,-1,0))
    # few soft folds, as in the photo: at the armpits, the sleeves and the lap; opening of the shirt
    for L,w,d,k,s in(([(.105,1.97),(.108,1.90),(.112,1.80)],.006,.0025,'groove',1),([(.292,1.90),(.268,1.82),(.262,1.74)],.013,.007,'groove',1),([(.33,1.80),(.36,1.75),(.41,1.72)],.014,.004,'fold',1),([(-.120,1.90),(-.150,1.83),(-.160,1.74)],.013,.006,'groove',1),([(-.21,1.89),(-.25,1.84),(-.26,1.77)],.014,.005,'fold',-1),
        ([(-.13,1.47),(-.03,1.43),(.08,1.42)],.014,.004,'fold',1),([(-.07,1.36),(-.04,1.27),(-.03,1.17)],.016,.005,'groove',1)):M.stroke(c(L),w,d,k,side=s)
    for L in([(.122,2.012),(.150,2.004),(.176,1.990)],[(.094,2.012),(.066,2.004),(.042,1.988)],[(.118,2.022),(.118,1.996)],[(.098,2.022),(.098,1.996)]):TI.stroke(c(L,TI),.005,.003,'groove')
    r=np.random.default_rng(9)
    for i in range(22):x,z=r.uniform(-.09,.12),r.uniform(.80,1.06);M.stroke(c([(x,z),(x+r.uniform(-.01,.01),z-r.uniform(.06,.12))]),.007,.0050,'groove')                                   # upright chisel marks between the shins
    rk=sst(-.006,.006,body(M.P.astype('f4'))-rock(M.P.astype('f4')));M.disp((.0008+.0002*rk)*Noise(4,.06)(M.P));H.smooth(1);H.disp(.00012*Noise(5,.02)(H.P))
    f=lambda P:sst(1.15,.45,P[:,2]);K=dict(dark='564a47')
    H.paint(FIG,cav=.45,edge=.10,var=.05,top=('b9aca6',.25),**K);M.paint(FIG,cav=.5,edge=.10,var=.04,top=('b9aca6',.25),**K);M.tone('95857f',f(M.P)*.4*(1-rk));M.C*=1+rk[:,None]*(lin('8c7c78')/lin(FIG)-1);M.tone('6d5e5b',rk*.5*sst(.34,.22,M.P[:,2]));TI.smooth(1);TI.paint(FIG,cav=.5,edge=.10,var=.06,**K);Q.paint('857d74',cav=.5,var=.10)
    q=hframe(H.P,HC,HR,HS);x,w,z=q.T;X=np.abs(x);u=X-EX_;fr=w>45;zu,zl=lids(u)
    H.tone('57494a',fr*np.clip(.12*gs(z-zu+1.,1.5)*sst(23,18,np.abs(u))+.35*gs(np.hypot(u+1.5,z-6.5),3.)+.25*gs(z-ZM(X),1.6)*sst(37,30,X)+.18*gs(X-ip(z,FZ,FX),4.)*sst(-34,-41,z)*sst(-82,-58,z)+.25*gs(X-10,4)*gs(z+40,2.5),0,.7))
    M.share=1.;H.share=9.5;H.keep=KP*sst(-10,75,w)*sst(-125,-60,z)*sst(85,20,z)*sst(95,45,X);Q.share=.2;b=B('ma');site(b);TI.share=5.;S=[M,H,TI,Q]
    save('mon_mayuehan',S+[Hard(b,COL,.35)],NEAR,1500)
    if not DRAFT:
        ar=[m.share*np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum() for m in S];n=[int(NEAR*a/sum(ar)) for a in ar];print(n);grain('mon_mayuehan',[(n[0]-3,.095,.055),(n[1]-3,.055,.030),(n[2]-3,.06,.04)])
