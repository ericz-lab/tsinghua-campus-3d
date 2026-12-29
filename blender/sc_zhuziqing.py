"""朱自清像, 水木清华 (王克庆, 1987.4, white marble): seated on a rock, right hand on the knee, left hand down on the rock.  blender -b -P blender/sc_zhuziqing.py [-- draft]
Measured: three photos solved together (29 points, about 1 px): cam() casts a pixel of the photo 清華大學朱自清像.jpg onto the surface, so folds are drawn where the photo shows them. See research/sc_zhu_tutors.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit as SK
_red=SK.reduce_
def even(P,F,n,keep=None):
    """the kit's reduction leaves big triangles on flat cloth, and stains are vertex colours: a little noise keeps the mesh even (keep = how much more: denser there), then back to the surface"""
    if len(F)<=n or n<4000:return _red(P,F,n,keep)
    N=SK._normals(P,F);h=np.sqrt(np.mean(np.linalg.norm(P[F[:,0]]-P[F[:,1]],axis=1)**2));p,f=_red(P+N*(np.random.default_rng(1).normal(size=len(P))*h*NOISE*(1 if keep is None else keep))[:,None],F,n);t=BVHTree.FromPolygons(P.tolist(),F.tolist());return np.array([tuple(t.find_nearest(V(q))[0]) for q in p]),f
class Broken(Mesh):
    """stone with crisp breaks: the light mesh is shaded flat, every triangle its own plane (save() asks for the smoothed normals through lap)"""
    flat=None
    def lap(s,w,n=1,k=.6):return s if s.flat is not None and np.shape(w)==np.shape(s.P) else Mesh.lap(s,w,n,k)
    def __getitem__(s,j):return s.flat
def cutter(P,F,n,keep=None):
    if BR and len(P)==len(BR[0].P):p,f=_red(P,F,n,keep);q=p[f].reshape(-1,3);g=np.cross(q[1::3]-q[::3],q[2::3]-q[::3]);BR[0].flat=np.repeat(g/np.maximum(np.linalg.norm(g,axis=1),1e-12)[:,None],3,0);return q,np.arange(len(q)).reshape(-1,3)
    return even(P,F,n,keep)
BR=[];NOISE=.16;SK.reduce_=cutter
# ---- camera of the front photo in the frame of the model (pixel -> ray)
CC=np.array([-.0232,-3.0959,1.0315]);CM=np.array([[.99976,-.00502,.02134],[-.02168,-.06708,.99997],[-.00359,-1.00019,-.06717]])
def ray(px,py):d=CM@np.array([(px-1512)/3378,(py-2016)/3378,1.]);return d/np.linalg.norm(d)
C2=np.array([2.2062,-2.5141,1.6109]);M2=np.array([[.60071,.13595,-.78782],[.80017,-.04696,.60202],[.04485,-.99203,-.13699]])   # the photo from his left (web_statue_zhuziqing_pond.jpg)
def ray2(u,v):d=M2@np.array([(220+u/4.5-241)/437.4,(20+v/4.5-158)/437.4,1.]);return d/np.linalg.norm(d)
def cam(M,pts,off):
    o=[]
    for u,v in pts:
        h=M.tree().ray_cast(V(C2),V(ray2(u,v))) if off is None else M.tree().ray_cast(V(CC),V(ray(u*(off[2:] or (1,))[0]+off[0],v*(off[2:] or (1,))[0]+off[1])))
        if h[0] is not None:o.append(tuple(h[0]))
    return np.array(o).reshape(-1,3)
def pix(P):q=(P-CC)@np.linalg.inv(CM).T;return q[:,0]/q[:,2]*3378+1512,q[:,1]/q[:,2]*3378+2016
F0=(820,620,2.56);F1,F2,F3=(1200,620),(900,1100),(800,1700)          # crops of the photo in which the drawing was read
ip=lambda z,zs,vs:np.interp(z,zs,vs).astype(np.float32)
# ---- head: an own form, every number read off the front photo through the solved camera (head millimetres: x own left, w forward, z up from the pupils; HS = metres per 1000)
HS=1.62;HC=(-.030,.402,1.957);HR=Rz(6)@Rx(-1)@Ry(-6)
CONT={60:[(0,91),(25,87.5),(45,76.5),(60,57.5),(70,33),(74.4,-3),(70,-40),(60,-64),(32,-90),(0,-97)],48:[(0,94),(25,90.5),(45,79),(61,58.5),(72,31),(76.6,-3),(72,-36),(62,-66),(32,-93),(0,-100)],35:[(0,95),(25,92.5),(45,81),(61,60),(72,33),(77,0),(77,-30),(64,-66),(32,-93),(0,-101)],20:[(0,93),(20,92),(38,85.5),(53,70),(63,50),(70,25),(74,-5),(74,-30),(62,-64),(32,-90),(0,-97)],
 3:[(0,85),(15,83.5),(32,80),(47,72),(58.5,55),(65.5,32),(69,0),(68,-35),(56,-62),(30,-84),(0,-92)],-18:[(0,86),(15,85),(31,82.5),(45.5,75),(57.5,59.5),(66,36),(68.5,5),(64,-35),(52,-58),(28,-78),(0,-84)],
 -40:[(0,89),(14,87.5),(27.5,82),(41.5,72),(54,56),(62,33),(63,5),(56,-35),(46,-50),(25,-62),(0,-66)],-58:[(0,91),(15,88.5),(27,81),(38,68.5),(48,51),(55.5,30),(58.5,5),(50,-32),(40,-44),(22,-54),(0,-58)],
 -75:[(0,89),(13,86.5),(24,79),(33.5,65),(42.5,47),(49,27),(52,5),(44,-28),(36,-38),(20,-46),(0,-50)],-90:[(0,89.5),(12,87),(20.5,80),(28.5,66),(36.5,47),(42.5,26),(45.5,5),(38,-28),(30,-38),(20,-44),(0,-50)],
 -103:[(0,88),(10,86),(17,77.5),(24,62),(31,42),(37,22),(40,2),(36,-28),(30,-36),(20,-44),(0,-50)],-118:[(0,82),(8,79),(14,70),(20,55),(26,36),(32,18),(35,0),(34,-30),(28,-36),(20,-44),(0,-50)]}
def _tab():
    zs=np.arange(-125,61,1.);th=np.linspace(0,math.pi,181);ks=sorted(CONT);r=[]
    for z in ks:p=np.array(CONT[z],float);r.append(np.interp(th,np.arctan2(p[:,0],p[:,1]),np.hypot(p[:,0],p[:,1])))
    r=np.array(r);t=np.array([np.interp(zs,ks,r[:,i]) for i in range(181)]).T;g=np.exp(-.5*(np.arange(-15,16)/5.)**2);g/=g.sum()
    for ax in(0,1):t=np.apply_along_axis(lambda v:np.convolve(np.pad(v,15,mode='edge' if ax==0 else 'reflect'),g,'valid'),ax,t)
    return t.astype(np.float32)
TAB=_tab()
def hq(P):
    """head frame; the skull behind the face sits a little to his left in the photo, so the frame is sheared there"""
    q=hframe(P,HC,HR,HS);x,w,z=q.T;return np.stack([x-6.*np.clip(1-w/85,0,1.2)+3.*sst(-70,-105,z)*sst(40,80,w),w,z],1).astype(np.float32)
def shape(p):
    a,w,z=p.T;i0=np.clip(z,-125,60)+125;th=np.arctan2(a,w)*180/np.pi;i=np.minimum(i0.astype(int),184);j=np.minimum(th.astype(int),179);u,v=i0-i,th-j;r=(TAB[i,j]*(1-v)+TAB[i,j+1]*v)*(1-u)+(TAB[i+1,j]*(1-v)+TAB[i+1,j+1]*v)*u
    t=sst(32,60,z);return (np.hypot(a,w)-r)*.93*(1-t)+ell(p,(0,-3,34),(77.5,98,90.5))*t
EYE=(31.2,71.8,3.2);ER=13.2
def almond(x,z):
    """<0 inside the opening of the lids (x outwards from the middle of the face)"""
    u=(x-EYE[0])/14.6;c=z-EYE[2]+.4-.05*(x-EYE[0]);return np.maximum(np.maximum(c-5.6*(1-np.clip(np.abs(u+.10),0,1.2)**2.2),-c-4.2*(1-np.clip(np.abs(u-.10),0,1.2)**2.2)),(np.abs(u)-1)*8)
def lipline(x):return -69.2+.0008*x*x-1.0*np.exp(-(x/5.)**2)
LW=23.6
def lips(x,z):
    """upper and lower lip, <0 inside the red"""
    m=lipline(x);q=np.clip(1-(x/LW)**2,0,1);up=10.4*np.clip(1-np.maximum(np.abs(x)-4.5,0)/(LW-4.),0,1)**.85*(1-.17*np.exp(-(x/3.2)**2));lo=9.6*np.clip(1-(x/21.)**2,0,1)**.6;return np.maximum(z-m-up,m-z),np.maximum(m-lo-z,z-m)
HAIR=[(67,96),(59,91),(47,82),(38,66),(35,45),(33,28),(28,12),(21,-9),(11,-11),(11,18),(-4,27),(-24,16),(-33,-35),(-60,-50),(-140,-55),(-140,170),(67,170)]
EAR=(75.,-6.,-11.);ERt=(Rx(-7)@Rz(-40)).astype(np.float32);_a=np.interp(np.linspace(0,1,15),[0,1],[-.45,4.35]);HEL=np.stack([2.4+3.2*np.sin(np.pi*np.linspace(0,1,15)),-1.5+13.*np.cos(_a)*np.where(np.sin(_a)>0,1,.75),8+20*np.sin(_a)],1)
def fear(b):
    """ear in its own frame: x outwards, y backwards, z up: plate with a bowl, rolled rim, inner fold, flap and lobe"""
    o=ell(b,(0,2,3),(3.6,15.5,29));o=smax(o,-ell(b,(5.2,-1.,1.),(7.0,9.2,14.5)),2.);t=None
    for a_,b_ in zip(HEL[:-1],HEL[1:]):q=limb(b,a_,b_,(2.7,2.7));t=q if t is None else np.minimum(t,q)
    o=smin(o,t,2.);o=smin(o,limb(b,(2.6,7.,-9),(3.8,6.,10),(2.1,2.3)),2.5);o=smin(o,limb(b,(3.8,6.,10),(3.2,-1,19),(2.1,1.5)),2.);o=smin(o,ell(b,(2.8,-9.5,-3),(3.2,3.6,5.2)),2.5);return smin(o,ell(b,(.8,-3.0,-21.5),(3.8,7.2,8.5)),4.)
def fhead(P):
    q=hq(P);x,w,z=q.T;a=np.abs(x);p=np.stack([a,w,z],1);E=lambda c,r,R=None:ell(p,c,r,R);G=lambda v,s:np.exp(-(v/s)**2);fr=sst(50,62,w)
    d=smax(shape(p),-(z+110.5-np.maximum(84-w,0)*.48-.004*a*a),11.)
    d=smin(d,E((48,47.5,-18),(19,13,14)),20.);d=d+.2*G(a-47,13)*G(z+50,17)*sst(20,50,w)                                                             # cheekbone, hollow under it
    # brows: a ridge above the rims, orbit under it
    d=smin(d,chain(p,[(9,87.5,11),(20,89.5,18.5),(32,87.5,22),(44,79.5,20),(54,66.5,11)],[3.6,4.4,4.4,4.0,3.0],3.),9.);d=smax(d,-E((31,102.,.5),(21,18.5,16)),6.)
    # nose: straight narrow ridge, plain tip, wings 35 mm wide
    d=smin(d,chain(p,[(0,73,6),(0,81,-34)],[9.5,14.],1.),11.);d=smin(d,chain(p,[(0,84.5,12),(0,90.5,-8),(0,98.5,-32)],[5.6,6.4,7.4],2.),7.);d=smin(d,E((0,101.,-34.5),(10.2,7.4,8.2)),6.)
    d=smin(d,E((11.6,91.,-38.4),(6.0,10.2,7.0)),9.);d=smin(d,E((0,97,-42.5),(4.2,8.0,4.2)),3.5);d=smax(d,-ell(p,(8.6,96.0,-47.0),(4.8,5.4,2.7),Rz(-14)),1.2);d=d+.5*G(a-18.8,2.2)*G(z+38,6)*fr
    d=d+2.6*G(a-10.5,3.6)*G(z-8,5.)*fr
    # eyes: ball, lids standing on it, crease of the upper lid, fold under the lower one
    e=ln((p-A(*EYE))*A(.80,1,1));al=almond(a,z);d=smin(d,e-(ER+1.6),4.5);cr=al-5.2;d=d+.75*G(cr,1.3)*sst(3,6,z)*sst(14,19,a)*sst(50,44,a)*fr-.7*G(al-2.6,1.5)*sst(1,-3,z)*sst(15,24,a)*sst(47,39,a)*fr+.6*G(al-6.2,1.6)*sst(-2,-6,z)*sst(15,24,a)*sst(47,39,a)*fr
    d=smax(d,-np.maximum(np.maximum(al,-(w-52)),-(e-(ER-.6))),.7);ir=np.hypot(a-EYE[0]+.3*np.sign(x),z-EYE[2]-.6);d=d+fr*(al<.5)*(.40*sst(3.0,1.4,ir)+.35*G(ir-5.6,.8))
    # mouth: full closed lips on their barrel, hollow under them, chin
    d=smin(d,E((0,80.5,-69),(26,13.5,18)),16.);m=lipline(a);lu,ll=lips(a,z);k=np.clip(1-(a/(LW+1))**2,0,1);d=d-5.4*np.clip(1-np.maximum(a-4.5,0)/(LW-2.),0,1)**.8*G(z-m-4.0,3.9)*fr-5.4*np.clip(1-(a/20)**2,0,1)**.8*G(z-m+4.5,3.8)*fr
    d=d+3.1*G(z-m,1.05)*sst(LW+.8,LW-5,a)*fr*(.55+.45*sst(4,14,a))+2.6*G(a-LW+1.2,2.9)*G(z-m+.4,2.5)*sst(50,60,w)
    d=d+.55*fr*(2.9*G(lu-1.0,1.0)*(z>m)+.5*G(ll-1.2,1.2)*(z<m)*sst(18,10,a))*sst(LW+3,LW-3,a)+1.1*G(a,2.4)*sst(-60,-56,z)*sst(-47,-51,z)*fr-.6*G(a-5,2.)*sst(-60,-56,z)*sst(-47,-51,z)*fr
    d=d+3.3*G(z+84.8,3.8)*G(a,18)*fr;d=smin(d,E((0,81.,-98.),(19.,12.5,10)),13.);d=d+.6*G(a-21.5,3.6)*G(z+91,6)*fr+.5*G(a-(20+.40*(-40-z)),3.2)*sst(-36,-42,z)*sst(-68,-58,z)*fr
    # ears
    r=p-A(*EAR)-np.stack([0*x,0*x,3.*(x>0)],1).astype(np.float32);r=np.stack([r[:,0],-r[:,1],r[:,2]],1)@ERt/1.10;n=ln(r)<50
    if n.any():v=d.copy();v[n]=smin(d[n],fear(r[n])*1.1,3.);d=v
    # hair: a flat combed layer with its own edge, thicker along the front edge on his right side; a parting above the left eye
    lim=poly2(w+1.2*np.sin(z*.17+x*.1)-7*G(x-29,6)*sst(80,92,z),z,HAIR);lift=2.2+2.6*sst(20,70,z)*sst(10,-20,x)+(5.2+1.5*np.sin(z*.21+1.))*G(lim+8,11)*sst(-15,-48,x)*sst(5,45,z)*sst(-12,8,w)+1.6*G(lim+6,8)*sst(80,92,z)*sst(35,5,x)-2.4*G(x-29,4.5)*sst(80,95,z)*sst(-60,-20,w);h=smax(d-lift,lim,2.4);d=smin(d,h,.8)
    d=d*.001*HS
    # neck with its two cords
    d=smin(d,limb(P,(-.006,.472,1.60),(-.005,.440,1.84),(.090,.082)),.016)
    for e_ in(-1,1):d=smin(d,limb(P,(-.012+e_*.012,.385,1.60),(-.012+e_*.076,.430,1.86),(.012,.013)),.034)
    return d
LC=((30.2,-2.2),(-32.3,-2.7))                  # middle of the lenses (own left, own right)
def glasses(P):
    q=hframe(P,HC,HR,HS);s=hq(P);o=np.full(len(P),9.,np.float32)
    for (cx,cz),e in zip(LC,(1,-1)):
        c=np.stack([q[:,0]-cx,q[:,1]-86.8,q[:,2]-cz],1);c=c@Rz(-e*9)@Rx(-11);r=np.hypot(c[:,0],c[:,2]);o=np.minimum(o,np.hypot(r-19.5,np.maximum(np.abs(c[:,1]+5.)-5.,0))-1.7)
        o=np.minimum(o,chain(s,[(e*50.5,87.0,-3.),(e*57,78,-2),(e*67.5,50,0),(e*73.5,10,5)],[2.1,1.7,1.7,1.7],1.));o=np.minimum(o,ell(s,(e*51.5,86.5,-3),(2.2,2.6,2.2)))
    return np.minimum(o,chain(q,[(-12.6,92,-4.0),(-6,95.2,-3.2),(0,96.4,-3.0),(6,95.2,-3.0),(10.8,92,-3.4)],[1.7]*5,1.))*.001*HS
def hw(x,w,z):return np.array(HC)+np.array(HR)@(np.array([x,-w,z])*.001*HS)
def comb(H,n=150):
    """shallow strands: lines that follow the comb from the parting over the skull, down at the back"""
    n0=H.N;r=np.random.default_rng(3);R3=np.array(HR);t=H.tree();q0=hq(H.P);ins=-poly2(q0[:,1],q0[:,2],HAIR);ok=np.where((ins>3)&(np.abs(q0[:,0])<95))[0]
    for i in r.choice(ok,n):
        for sg in(1,-1):
            p=H.P[i].copy();L=[p]
            for _ in range(int(r.integers(5,13))):
                x,w,z=hq(p[None])[0];c=np.array([x-29*sst(-70,-20,w),z-30]);c=c/max(np.linalg.norm(c),1e-6);s=1 if x>29*sst(-70,-20,w) else -1;f=sst(-25,-75,w);v=np.array([s*c[1]*(1-.8*f),.55*(1-f),-s*c[0]*(1-f)-1.3*f-.15]);p=p+R3@unit(v)*sg*.010;h=t.find_nearest(V(p));p=np.array(h[0]);u=hq(p[None])
                if poly2(u[:,1],u[:,2],HAIR)[0]>-1.5:break
                L.append(p)
            if len(L)>3:H.stroke(np.array(L),r.uniform(.0045,.0075),r.uniform(.0014,.0028),'groove' if r.random()<.65 else 'ridge',taper=(.0 if sg>0 else .3,.35));H._n=n0
def carve(H):
    """portrait lines the field is too coarse for"""
    X=np.array(HR)@np.array([0,-1.,0])
    for (cx,cz),e in zip(LC,(1,-1)):       # the brow stands over the rim with a sharp lower edge
        L=lambda R_,a0,a1:H.cast([hw(cx+e*R_*math.cos(t),0,cz+R_*math.sin(t)) for t in np.linspace(rad(a0),rad(a1),16)],X)
        H.stroke(L(22.8,*((168,20) if e<0 else (160,12))),(.0030,.0032,.0024),(.0030,.0032,.0014),taper=(.15,.35));H.stroke(L(29.,*((152,50) if e<0 else (122,58))),(.010,.012,.009),(.0010,.0016,.0008),'ridge',taper=(.3,.4))

def head_parts():
    H=sculpt(fhead,(-.24,.10,1.62),(.20,.70,2.17),.0022);W=sculpt(fhead,(-.165,.20,1.755),(.125,.345,2.012),.00125);G=sculpt(glasses,(-.22,.15,1.85),(.20,.52,2.03),.0011);carve(W);carve(H);W.smooth(2,keep=False);comb(H);H._n=None;u=hq(H.P);H.smooth(3,sst(0,4,-poly2(u[:,1],u[:,2],HAIR)),keep=False);return H,W,G
# ---- body
N1=Noise(4,.16);N2=Noise(9,.05);N3=Noise(12,.022)
ZT=(.70,.90,1.05,1.20,1.35,1.50,1.60,1.68,1.75)
Rh=hand((-.338,.125,1.052),(-.02,-.84,-.50),(.05,-.50,-.86),'R',1.72,curl=((4,9,9),(4,8,9),(4,9,9),(6,10,9)),spread=.75,thumb=4)
Lh=hand((.370,.336,.800),(.67,-.54,-.49),(-.51,.12,-.86),'L',1.58,curl=((40,10,6),(42,10,6),(44,10,8),(46,12,8)),spread=.65,thumb=6)
HEM=((-.47,-.45,-.37,-.286,-.094,.024,.15,.24,.30),(.325,.322,.305,.256,.194,.150,.135,.150,.19))
def yfront(x,z):
    r=ip(z,(.10,.27,.33,.60,.72,.80,.86,.92),(-.47,-.45,-.425,-.300,-.240,-.200,-.15,.0));l=ip(z,(.10,.40,.62,.70,.76,.82,.88,.94),(-.235,-.222,-.215,-.205,-.165,-.085,.03,.15));t=np.clip((x+.36)/.54,0,1);t=t*t*(3-2*t)*.5+t*.5
    s=np.exp(-((x+.02-.10*(z-.4))/.125)**2)*ip(z,(.14,.30,.55,.72,.82,.92),(.022,.045,.075,.070,.04,.0));return r*(1-t)+l*t+s
CX=-.001;CR=lambda z:.0925-.08*(z-1.78)
def ctop(x):
    """upper edge of the standing band, read off the photo: steep on both sides of the button, open in a narrow V"""
    a=np.abs(x+.022);return np.where(x<-.022,1.661+.134*np.minimum(a/.072,1.1)**.60,1.661+.123*np.minimum(a/.062,1.35)**.47)
def band(P,g=0.):
    x,y,z=P.T;X,Y=x-CX,y-.452;r=np.hypot(X,Y*.97);top=np.where(Y<0,np.minimum(ctop(x),1.797-.35*np.maximum(x-.055,0)),1.785);return smax(smax(np.abs(r-CR(z))-.0055-g,z-top+3*np.maximum(-g,0),.003),1.62-z,.004),r-CR(z)
def collar(P):
    d=np.minimum(band(P,.0008)[0],ln(P-A(-.022,.333,1.656))-.0125)
    for c in LOOPS:d=np.minimum(d,chain(P,c,[.0040]*len(c),.002))
    return d
LOOPS=[]
def body(P):
    x,y,z=P.T
    # trunk: one shell of cloth from the neck to the lap
    hw=ip(z,ZT,(.285,.274,.264,.254,.250,.248,.226,.130,.088));fy=ip(z,ZT,(.08,.15,.200,.232,.246,.262,.300,.380,.455));by=ip(z,ZT,(.70,.70,.69,.675,.66,.635,.60,.565,.545));cx=ip(z,ZT,(.0,.0,.005,.010,.012,.012,.02,.0,-.01));cy=(fy+by)/2;hy=(by-fy)/2
    u,v=np.abs(x-cx)/hw,np.abs(y-cy)/hy;a=(u**2.1+v**2.1)**(1/2.1);d=(a-1)*np.minimum(hw,hy)*.92;d=smax(d,z-1.78,.03);d=smax(d,.62-z,.02)
    d=smin(d,un([limb(P,(.03,.460,1.665),(.245,.435,1.585),(.098,.100)),limb(P,(-.05,.460,1.660),(-.185,.450,1.545),(.098,.102))],.03),.07)
    # sleeves
    L_=un([limb(P,(.250,.430,1.575),(.335,.475,1.19),(.098,.106,.112),flat=((1,0,.2),1.10)),limb(P,(.335,.475,1.19),(.385,.405,.90),(.112,.092)),limb(P,(.385,.405,.90),(.374,.362,.795),(.092,.078)),limb(P,(.300,.42,1.06),(.316,.350,.805),(.080,.086)),limb(P,(.372,.356,.822),(.412,.312,.783),(.066,.058),flat=((-.51,.12,-.86),1.25))],.04)
    L_=smax(L_,plane(P,(.408,.302,.788),(.55,-.45,-.70)),.006);L_=smax(L_,.738-z,.01);L_=smax(L_,-limb(P,(.398,.318,.795),(.450,.275,.756),(.047,.049),flat=((-.51,.12,-.86),1.45)),.006);d=smin(d,L_,.045)
    R_=un([limb(P,(-.190,.450,1.535),(-.292,.425,1.17),(.104,.100,.106),flat=((1,0,-.2),1.06)),limb(P,(-.292,.425,1.17),(-.325,.260,1.070),(.106,.092)),limb(P,(-.325,.260,1.070),(-.330,.110,1.025),(.090,.068),flat=((0,.3,1),1.12)),limb(P,(-.25,.42,1.16),(-.255,.27,1.03),(.070,.070))],.05)
    R_=smax(R_,plane(P,(-.333,.128,1.02),(-.03,-1,-.40)),.008)
    # lap and skirt
    th=un([limb(P,(-.14,.44,.835),(-.295,-.055,.792),(.165,.140)),chain(P,[(.13,.44,.805),(.165,.12,.785),(.192,-.050,.660)],[.165,.148,.135],.05),limb(P,(-.02,.40,.80),(-.05,.02,.735),(.16,.13))],.10)
    hem=ip(x,*HEM)+np.clip(y+.22,0,.5)*.10;sk=(yfront(x,z)-y)*.90;xr=ip(z,(.10,.25,.53,.70,.80,.90),(-.462,-.458,-.446,-.445,-.425,-.36));xl=ip(z,(.10,.3,.45,.62,.70,.80,.92),(.236,.262,.292,.306,.304,.275,.24))
    bk=np.where(x<-.10,.30,-.112);bk=np.maximum(bk,ip(z,(.55,.70,.80,.90),(-.2,-.112,.25,.45)));sk=smax(sk,smax(np.maximum(xr-x,x-xl),y-bk,.03),.045);t=sst(-.22,.14,x);lz=(1-t)*ip(y,(-.25,-.14,0,.3),(.825,.890,.925,.930))+t*ip(y,(-.22,-.19,-.05,.10,.3),(.69,.745,.845,.930,.945));sk=smax(sk,(z-lz+.055*np.exp(-((x+.05)/.10)**2)*np.clip((.25-y)*4,0,1))*.85,.045);sk=smax(sk,hem-z,.007)
    lap=smin(th,sk,.05);d=smin(d,lap,.035);d=smin(d,limb(P,(.22,.36,.80),(.32,.36,.86),(.06,.06)),.04);d=smin(d,R_,.040)
    # under the cloth: stone left standing, trouser legs, shoes
    d=np.minimum(d,smax(rbox(P,(-.12,.16,.30),(.26,.30,.30),.03)+.010*N2(P),hem-.03-z,.01)+.0)
    if not far(P,(.27,.10,.4),.45):
        tl=chain(P,[(.185,.075,.74),(.200,.068,.50),(.235,.130,.235)],(.138,.132,.105),.03,flat=((1,0,0),1.42));tl=smax(tl,.205-z,.006);d=smin(d,tl,.003)
        sh=un([limb(P,(.245,.15,.205),(.284,-.030,.200),(.052,.050)),limb(P,(.284,-.03,.200),(.297,-.070,.188),(.050,.043))],.03);sh=smax(sh,.160-z,.004);d=np.minimum(d,sh);d=np.minimum(d,smax(limb(P*A(1,1,0)+A(0,0,.15),(.245,.15,.15),(.297,-.070,.15),(.056,.047)),np.abs(z-.157)-.008,.003))
    if not far(P,(-.40,-.4,.2),.40):
        tr=limb(P,(-.392,-.285,.40),(-.402,-.312,.205),(.080,.079),flat=((0,1,0),1.05));tr=smax(tr,.200-z,.006);d=smin(d,tr,.008);t2=smax(limb(P,(-.345,-.27,.40),(-.345,-.262,.185),(.075,.072)),.178-z,.006);d=smin(d,t2,.006)
        sh=un([limb(P,(-.405,-.300,.180),(-.385,-.430,.142),(.062,.063),flat=((1,0,0),1.02)),limb(P,(-.385,-.430,.142),(-.372,-.503,.128),(.065,.058)),limb(P,(-.405,-.20,.155),(-.405,-.300,.165),(.045,.055))],.03);sh=smax(sh,.092-z,.006);d=smin(d,sh,.004);d=np.minimum(d,smax(limb(P*A(1,1,0)+A(0,0,.1),(-.405,-.20,.1),(-.373,-.502,.1),(.058,.0675)),np.abs(z-.092)-.008,.002))
    d=np.minimum(d,Rh(P)) if far(P,(-.33,.10,.98),.10) else smin(d,Rh(P),.003);d=smin(d,Lh(P),.003)
    # standing collar, open in a V at the button
    if not far(P,(-.015,.44,1.73),.26):
        co,r_=band(P,-.0015);d=np.where(r_<0,np.minimum(d,co),smin(d,co,.016))
    return d
RKP=[(-.40,.06),(.10,-.02),(.33,.02),(.440,.095),(.448,.40),(.450,.62),(.20,.70),(-.25,.70),(-.42,.52)];PLP=[(-.492,-.535),(.345,-.560),(.40,-.25),(.485,.12),(.515,.42),(.49,.72),(.10,.77),(-.40,.75),(-.52,.40),(-.50,-.05),(-.545,-.30)]
_c=np.random.default_rng(77);JT=_c.uniform(0,1,(4096,3)).astype(np.float32);DT=_c.normal(size=(4096,3));DT=(DT/np.linalg.norm(DT,axis=1)[:,None]).astype(np.float32)
def chips(P,cell,slope,seed=0):
    """broken stone: every cell of a Voronoi pattern is one flat break, tilted by up to slope"""
    G=np.floor(P/cell).astype(np.int64);best=np.full(len(P),9e9,np.float32);o=np.zeros(len(P),np.float32)
    for i in(-1,0,1):
        for j in(-1,0,1):
            for k in(-1,0,1):
                g=G+[i,j,k];h=(g[:,0]*73856093^g[:,1]*19349663^g[:,2]*83492791^seed*7919)&4095;v=P-((g+JT[h])*cell).astype(np.float32);l=np.einsum('ij,ij->i',v,v);m=l<best;best[m]=l[m];o[m]=np.einsum('ij,ij->i',v[m],DT[h[m]])
    return o*slope
def rock(P):
    x,y,z=P.T;t=np.clip((z-.1)/.7,0,1);c=1.0+.05*(1-t);k=sst(.28,.40,y)
    top=(1-k)*np.clip(.692+.15*(x-.444)+.32*(y-.1),.60,.752)+k*(.752-.03*sst(.40,.47,x));d=smax(poly2(x/c,y/c,RKP)+.030*np.exp(-((z-.47-.2*x)/.09)**2)*(x>0),z-top-.25*chips(P,.10,.20,4),.004);d=d+(chips(P,.17,.20)+chips(P,.065,.10,1))*(.45+.55*sst(.0,.05,top-z))
    pt=.098+.055*sst(-.56,-.36,y)+.045*sst(-.1,.35,x)*sst(-.3,-.56,y)+chips(P,.07,.10,2)-.02*sst(.36,.50,x);p=smax(poly2(x,y,PLP)+chips(P,.13,.18,3)*(y>-.50),z-pt,.004);p=np.maximum(p,-.06-z)
    # front band dressed flat, broken edge above it
    ed=.083+.035*sst(-.02,.12,x)-.028*sst(.27,.33,x)+.004*N2(P);p=np.maximum(p,np.where(z<ed,-(y+.552),-9));p=smax(p,-(y+.546+.013*np.clip((z-ed)*9,0,1)*(1+.9*N2(P*A(1,0,1)))),.004)
    return np.minimum(d,p)
if __name__=='__main__':
    H,W,G=head_parts()
    M=sculpt(body,(-.52,-.60,.08),(.56,.76,1.83),.0050);R=sculpt(rock,(-.60,-.60,-.05),(.56,.82,.84),.0050)
    def go(M,L,G_=1.3):
        """one pass: every line is read on the surface as it is now, then all are carved"""
        L=[(cam(M,p,o),w,d,k,a) for o,p,w,d,k,a in L]
        for p,w,d,k,a in L:
            M.stroke(p,w,np.array(d)*G_,k,**a)
    l=lambda o,p,w,d,k='groove',**a:(o,p,w,d,k,a)
    go(M,[ # large folds
     l(F2,[(322,142),(345,220),(360,330),(368,420),(365,520),(356,610),(338,665)],(.012,.018,.015,.013,.015),(.010,.014,.013,.011,.012),taper=(.08,.08)),
     l(F2,[(702,25),(728,95),(758,170),(775,240),(785,330),(783,420),(790,510),(805,620),(828,740)],(.010,.016,.022,.018,.014,.012,.012,.016),(.006,.010,.015,.014,.011,.010,.010,.012),taper=(.10,.05)),
     l(F2,[(610,330),(636,490),(660,590),(715,655),(795,718)],(.026,.024),(.008,.010),'fold'),
     l(F2,[(868,60),(882,200),(870,330),(850,420),(815,500),(800,560)],.018,.013,'ridge'),l(F2,[(838,160),(850,300),(835,420),(805,470)],.018,.012),l(F2,[(920,200),(925,400),(905,540)],.020,.010),
     l(F2,[(250,300),(262,460),(302,545),(338,630)],.018,.014,'fold'),l(F2,[(215,470),(262,540),(312,620)],.016,.010),
     l(F3,[(300,262),(340,400),(368,560),(385,760),(395,900)],(.030,.050,.055,.05),(.012,.020,.015,.006)),l(F3,[(232,260),(212,480),(205,760),(205,1000)],.036,.010,'ridge',taper=(.2,0)),
     l(F3,[(885,410),(893,620),(888,830),(880,1000),(880,1100)],(.018,.022),.018,'ridge',taper=(.1,0)),l(F3,[(935,462),(945,600),(945,780),(930,930),(908,1060),(880,1105)],(.009,.011,.010,.010),(.020,.016,.015,.016),taper=(.0,.05)),
     l(F3,[(545,1088),(640,1040),(735,950),(800,850),(835,730)],.050,.008,'ridge',taper=(.1,.4)),l(F3,[(650,1090),(735,1040),(800,960),(838,850)],.050,.005),
     
     l(F3,[(980,520),(985,640),(960,760)],.018,.012,'ridge'),
     l(None,[(490,690),(480,760),(500,810)],.02,.008,'fold'),l(None,[(745,650),(752,730),(760,800)],.018,.016),l(None,[(770,500),(760,600),(775,700),(800,790)],.022,.012,'ridge'),l(None,[(800,420),(815,560),(812,680)],.024,.012),l(None,[(845,560),(850,680),(840,790)],.022,.010,'ridge')])
    go(M,[ # smaller ones
     l(F2,[(742,70),(768,125),(792,168)],.010,.012),l(F2,[(724,70),(752,140),(770,180)],.010,.008,'ridge'),l(F2,[(815,120),(797,168),(780,215)],.010,.013),l(F2,[(362,190),(380,170),(398,155)],.010,.010),l(F2,[(342,150),(368,180),(362,240)],.010,.008,'ridge'),
     l(F2,[(462,82),(458,300),(452,480),(445,640)],(.013,.015,.018),(.0045,.005,.006),'ridge'),l(F2,[(700,480),(735,620),(765,700)],.014,.008),l(F2,[(560,420),(600,560),(640,640)],.02,.006,'ridge'),l(F2,[(400,330),(415,470),(400,600)],.02,.006),
     l(F2,[(170,585),(212,578),(255,595)],.011,.016),l(F2,[(180,615),(240,612),(300,650),(330,700)],.012,.012,'ridge'),l(F2,[(160,655),(235,645),(290,668),(322,705)],.010,.011),l(F2,[(225,560),(285,590),(330,665)],.012,.010,'fold'),l(F2,[(150,700),(205,672),(260,680),(300,712)],.010,.008,'ridge'),
     l(F2,[(910,530),(893,630),(893,690),(850,718)],.012,.013,'ridge'),l(F2,[(850,655),(880,662),(872,690)],.012,.012),l(F2,[(988,600),(968,770),(945,850)],.014,.010,'ridge'),l(F2,[(840,760),(860,820),(868,860)],.012,.008),l(F2,[(869,910),(892,888),(918,880),(946,879)],(.006,.010,.010,.006),.016),l(F2,[(866,895),(890,874),(920,866),(950,868)],.010,.007,'ridge'),l(F2,[(913,968),(926,940),(950,922),(978,918),(1010,926),(1026,940)],.006,.005,'ridge',taper=(0,0)),
     l(F2,[(345,695),(420,742),(500,802),(600,838),(660,835)],.012,.011,'fold'),l(F2,[(640,738),(700,714),(760,714),(835,745)],.016,.014,'fold',taper=(.3,.1)),l(F2,[(380,630),(470,668),(560,680)],.02,.007),
     l(F3,[(690,665),(712,625),(735,600)],.028,.007),l(F3,[(840,440),(836,560),(826,700)],.014,.006),l(F3,[(905,440),(930,455)],.012,.012,'ridge'),l(F3,[(960,480),(970,700),(950,900)],.010,.010),
     l(F3,[(835,1092),(850,1118),(890,1122),(925,1090)],.008,.009),l(F3,[(700,1128),(800,1105),(838,1088)],.012,.010,'ridge'),
     l(None,[(560,1050),(600,1010),(650,1020)],.016,.008),l(None,[(600,1080),(625,1150),(620,1230)],.016,.007),l(None,[(690,870),(655,930),(650,1000)],.010,.012,'ridge')])
    # the folds of the lap: the light upper edge under the hand, long sagging folds below it, the pressed folds between belly and thigh
    go(M,[l(F0,[(150,512),(185,530),(225,556),(270,574),(318,572),(345,556)],(.016,.020,.020,.016),(.010,.014,.014,.008),'ridge'),l(F0,[(160,536),(205,566),(262,592),(318,592)],.024,.012),
     l(F0,[(168,466),(205,482),(255,488),(300,474),(345,474),(357,492)],(.012,.014,.012),(.010,.012,.010),'ridge'),l(F0,[(172,480),(210,498),(262,502),(320,488)],.012,.009),l(F0,[(152,496),(200,512),(262,528),(325,520)],.014,.007,'ridge'),
     l(F0,[(112,540),(104,600),(96,680),(86,770)],(.016,.022,.022),.010,'ridge'),l(F0,[(128,556),(122,640),(116,730),(110,815)],.022,.010),l(F0,[(150,566),(168,650),(182,740),(190,830)],.026,.008,'ridge'),
     l(F0,[(200,846),(255,800),(305,735),(335,660)],.016,.012,'ridge'),l(F0,[(240,852),(290,806),(325,745),(343,680)],.014,.013),l(F0,[(265,852),(310,815),(340,760)],.012,.012,'ridge'),
     l(F0,[(356,575),(362,640),(362,720),(350,800),(338,852)],(.013,.012,.010),.016,'ridge'),l(F0,[(372,600),(376,680),(370,760),(358,840)],.010,.012),
     l(F0,[(300,856),(325,848),(345,852),(360,846)],.009,.012,'ridge',taper=(.2,.2)),
     l(F0,[(98,440),(120,452),(148,456)],.009,.012),l(F0,[(92,462),(118,468),(146,470)],.009,.010),l(F0,[(100,428),(130,440),(158,440)],.010,.010,'ridge'),l(F0,[(368,535),(392,545),(412,540)],.009,.012),l(F0,[(365,520),(390,528),(418,520)],.010,.010,'ridge')],1.)
    # collar: folded edge, button and its two loops
    for L in([(366,1007),(408,1018),(446,1014)],[(474,1014),(530,1000),(580,984)]):LOOPS.append([tuple(p) for p in spline(cam(M,L,(1200,640,.52)),7)])
    K=sculpt(collar,(-.12,.32,1.60),(.13,.58,1.84),.0022)
    for g_,m_ in((-1,.074),(1,.082)):
        E_=[]
        for a in np.linspace(.003,m_,18):x_=-.022+g_*a;z_=float(ctop(np.array([x_]))[0])-.004;R_=CR(z_)+.006;E_.append((x_,.452-math.sqrt(max(R_*R_-(x_-CX)**2,0))/.97,z_))
        K.stroke(K.onto(E_),.0042,.0030,'ridge',taper=(0,.1))
    # pick marks on the rock and the top of the plinth
    R.smooth(1,keep=False)
    p0=R.P.copy();n0=R.N;r=np.random.default_rng(6);L=[]
    for u in np.arange(-.10,.34,.013):
        for v in(.27,.33,.39):v=v+r.uniform(-.02,.02);L.append(R.cast([(v-.035,u+.03+r.uniform(-.005,.005),0),(v,u+.015,0),(v+.035,u,0)],(0,0,1)))
    for p in L:
        if len(p)==3 and p[:,2].min()>.55:R.stroke(p,r.uniform(.007,.010),r.uniform(.008,.013),'cut',taper=(.3,.3));R._n=n0
    r=np.random.default_rng(5);i=r.choice(len(R.P),520,p=(R.P[:,2]>.06)/max(1,(R.P[:,2]>.06).sum()));q,n=R.P[i],R.N[i]
    for p,n_ in zip(q,n):
        if p[1]<-.535:continue
        a=np.cross(n_,unit((.5+.3*r.normal(),.3*r.normal(),1.)));a=unit(a);b=unit(np.cross(n_,a))*r.normal()*.25+a;L=r.uniform(.022,.050);R.stroke([p-b*L,p+b*L],r.uniform(.008,.012),r.uniform(.006,.011),'cut',n=4,taper=(.4,.4));R._n=n0
    r=np.random.default_rng(9);i=r.choice(len(R.P),620,p=(R.P[:,2]>.09)/max(1,(R.P[:,2]>.09).sum()))
    for p,n_ in zip(R.P[i],R.N[i]):
        if p[1]<-.540:continue
        a=unit((1.,.25+.25*r.normal(),0)) if n_[2]>.6 else unit(np.cross(n_,unit((.75,.2,1.)))) ;a=a-n_*(a@n_);a=unit(a);L_=r.uniform(.03,.085);R.stroke([p-a*L_,p,p+a*L_],r.uniform(.006,.010),r.uniform(.005,.009),'cut',taper=(.3,.3));R._n=n0
    for m in(H,W):m.paint('d7d9dd',cav=.75,edge=.05,var=.05,dark='4d4a46',cs=(.003,.009),streak=.10)
    G.paint('d2cfc8',cav=.2);K.paint('d7d9dd',cav=.9,edge=.05,var=.05,dark='3c3a3e',cs=(.004,.012));M.paint('d7d9dd',cav=.85,edge=.05,var=.05,streak=.20,dark='3c3a3e',top=('e2e1dd',.3),cs=(.007,.022));R.paint('c6c6c5',cav=.75,edge=.10,var=.13,streak=.25,dark='363534',foot=('8d7c64',.03));R.tone('5c5d61',.85*sst(.16,.30,R.P[:,2])*np.clip(.75+.5*Noise(41,(.05,.05,.12),14)(R.P),0,1))
    # grey lichen where the photo shows it: under the edge of the lap, in the hollows, on the front of the sleeves
    def stain(M,L,col='2f3032'):
        """L: (points in the photo, half width, strength). Lichen sits in small specks, thicker along the line: a grey veil plus dark points, never a blot"""
        u,v=pix(M.P);u,v=(u-820)/2.56,(v-620)/2.56;f=np.clip(-M.N[:,1]*3+.3,0,1);m=np.zeros(len(M.P))
        for p,w,k in L:
            p=spline(p,30);d=np.min(np.hypot(u[:,None]-p[None,:,0],v[:,None]-p[None,:,1]),1);m=np.maximum(m,k*np.exp(-(d/w)**2))
        g=Noise(31,(.10,.10,.16),14)(M.P)*.5+Noise(32,(.045,.045,.09),14)(M.P)*.5;h=Noise(33,.030,16)(M.P);M.tone(col,np.clip(1.6*m*(.66+.40*sst(-.5,1.1,g)+1.0*sst(.10,.9,h+.5*g)),0,.88)*f)
    stain(M,[([(120,552),(165,592),(215,618),(268,630),(325,622)],16,1.35),([(118,560),(116,620),(110,690)],16,.55),([(190,625),(235,665),(285,690),(300,712)],27,1.25),([(140,640),(180,720),(230,780)],54,.80),([(265,850),(300,810),(330,760)],20,.6),([(120,800),(180,835),(250,855)],16,.40),([(378,600),(380,690),(366,790)],9,.8),([(332,240),(336,300),(338,370)],8,.75),([(150,250),(166,300),(172,370)],9,.55),
     ([(105,452),(140,462),(160,440)],10,.6),([(180,475),(250,500),(330,488)],16,.32),([(200,240),(260,300),(240,400)],50,.16),([(360,420),(385,480),(395,530)],20,.30),([(110,400),(130,360)],16,.25),([(210,190),(240,215)],8,.4)])
    for m in(H,W):
        q=hq(m.P);x,w,z=q.T;a=np.abs(x);g=Noise(51,.030,14)(m.P)*.5+Noise(52,.011,16)(m.P)*.6;l=poly2(w,z,HAIR);e=np.exp(-((l-.5)/2.6)**2)*(z>5)*(w>18);sp=sst(.35,1.1,g);G2=lambda c,r:np.exp(-((a-c[0])/r[0])**2-((z-c[1])/r[1])**2)*(w>60)
        k=e*(.55*sst(-20,-50,x)+.35*sst(40,60,x)+.30*np.exp(-((x+6)/14)**2))*(.7+.5*g)+.90*sp*sst(20,48,x)*sst(10,35,z)*(w>0)*sst(99,80,z)+.42*sp*sst(18,40,z)*(w>25)+.22*sp*(w>10)+.55*G2((11,9),(5,5))*(.8+.4*g)+.55*G2((22,-69),(4,1.8))+.25*G2((8,-69.3),(12,1.3));m.tone('45443f',np.clip(k,0,.75));lu,ll=lips(a,z);m.tone('7b7974',.26*sst(.3,-1.,lu)*(w>62)+.20*np.exp(-((z+84.5)/4)**2-(a/17)**2)*(w>62))
    g=Noise(61,.026,16)(M.P)*.6+Noise(62,.09,12)(M.P)*.5;M.tone('55565a',.42*sst(.75,1.5,g)*np.clip(.5-M.N[:,1],0,1))
    q=hq(W.P);W.tone('f6f7f8',.6*np.maximum(*[sst(21,17,np.hypot(q[:,0]-c,q[:,2]-d)) for c,d in LC]))      # the lenses are light in the photo: against the shade of the rims
    def soot(M,pts,w,s,col='2f2d2d'):
        p=spline(pts,40);i=np.where(((M.P>p.min(0)-3*w)&(M.P<p.max(0)+3*w)).all(1))[0];d=np.min(np.linalg.norm(M.P[i][:,None]-p[None],axis=2),1);m=np.zeros(len(M.P));m[i]=s*np.exp(-(d/w)**2);M.tone(col,m)
    fc=lambda M,o,p:cam(M,p,o)
    for o,p,w,s in((F2,[(322,142),(345,220),(360,330),(368,420),(365,520),(356,610),(338,665)],.013,.35),(F2,[(728,95),(758,170),(775,240),(785,330),(783,420),(790,510)],.016,.35),(F2,[(790,510),(805,620),(828,740)],.012,.4),(F2,[(170,585),(212,578),(255,595)],.010,.8),(F2,[(869,910),(892,888),(918,880),(946,879)],.008,.8),(F2,[(742,70),(768,125),(792,168)],.009,.6),
        (F3,[(935,462),(945,600),(945,780),(930,930),(908,1060)],.012,.8),(F3,[(835,1092),(850,1118),(890,1122)],.010,.8),(F2,[(238,548),(230,500),(200,470)],.006,.3)):soot(M,fc(M,o,p),w,s)
    b=B('z');say=lambda s,x,z,h,f='xing',st=1.1:text(b,s,x,z,h,'m_ink',f,-.5540,False,st)
    for c,x in zip('朱自清教授文学家',(-.311,-.259,-.206,-.152,-.092,.002,.050,.104)):say(c,x,.040,.044)
    R.tone('3c3c3e',np.clip(np.einsum('ij,ij->i',p0-R.P,n0)/.007,0,1)*(.85-.55*sst(.42,.60,p0[:,1]))*sst(-.545,-.53,p0[:,1]))
    # joint between the two blocks: a dark line round the figure
    E={};z0=1.210
    for a,b_,c in M.F[((M.P[M.F,2]>z0).any(1))&((M.P[M.F,2]<z0).any(1))]:
        k=[tuple(sorted(e)) for e in((a,b_),(b_,c),(c,a)) if (M.P[e[0],2]>z0)!=(M.P[e[1],2]>z0)]
        if len(k)==2:E.setdefault(k[0],[]).append(k[1]);E.setdefault(k[1],[]).append(k[0])
    seen=set()
    for s in E:
        if s in seen:continue
        c=[s];seen.add(s)
        while True:
            n=[e for e in E[c[-1]] if e not in seen]
            if not n:break
            c.append(n[0]);seen.add(n[0])
        p=[]
        for i,j in c+[s]:t=(z0-M.P[i,2])/(M.P[j,2]-M.P[i,2]);n=M.N[i]*(1-t)+M.N[j]*t;p.append((M.P[i]*(1-t)+M.P[j]*t)+n*.0022)
        p=p[::4]+[p[-1]];w=.0022
        for a,q in zip(p,p[1:]):b.face([tuple(a-A(0,0,w)),tuple(q-A(0,0,w)),tuple(q+A(0,0,w)),tuple(a+A(0,0,w))],'m_joint');b.face([tuple(a+A(0,0,w)),tuple(q+A(0,0,w)),tuple(q-A(0,0,w)),tuple(a-A(0,0,w))],'m_joint')
    J=Hard(b,{'m_ink':'2e3230','m_joint':'2c2a29'})
    def cut(M,f,m=.012):
        M.F=M.F[~(f(M.P.astype(np.float32))<-m)[M.F].all(1)];u=np.unique(M.F);j=np.full(len(M.P),-1);j[u]=np.arange(len(u));n=M.N[u];M.P=M.P[u];M.F=j[M.F];M.C=M.C[u];M.__dict__.pop('_e',None);M._n=n;M._t=None
    n_=M.P.copy();cut(M,rock);cut(R,body);
    def sub(M,k):F=M.F[k[M.F].all(1)];u=np.unique(F);j=np.full(len(M.P),-1);j[u]=np.arange(len(u));o=Mesh(M.P[u],j[F]);o._n=M.N[u];o.C=M.C[u];return o
    face=lambda M,e:(lambda q:(q[:,1]>50+e)&(np.abs(q[:,0])<56-e)&(q[:,2]<36-e)&(q[:,2]>-113+e))(hq(M.P));W=sub(W,face(W,0));H=sub(H,~face(H,4))      # the face is a mesh of its own, much finer
    q=hq(W.P);a=np.abs(q[:,0]);z=q[:,2];g=lambda c,r:np.exp(-((a-c[0])/r[0])**2-((z-c[1])/r[1])**2);W.keep=np.clip(.25+.75*np.maximum.reduce([g((31,4),(18,16)),g((0,-69),(26,15)),g((8,-40),(16,10))]),0,1);q=hq(H.P);H.keep=.35+.55*(ln(q*A(1,1,1)-np.where(q[:,:1]>0,A(80,-8,-10),A(-80,-8,-10)))<40)
    fr=lambda M:.35+.75*np.clip(.5-1.6*M.N[:,1]+.4*np.abs(M.N[:,0]),0,1)
    R.keep=.68*np.clip(fr(R),0,1)+.26*(R.P[:,2]>.60)*(R.P[:,0]>.25);M.keep=fr(M)+np.clip(1.4-ln((M.P-A(-.32,.05,.95))/.16),0,1)*.8+np.clip(1.4-ln((M.P-A(.44,.33,.72))/.16),0,1)*.8;q=pix(M.P);M.keep=np.clip(.72*M.keep+.25*np.exp(-((q[0]-1330)/330)**2-((q[1]-2230)/230)**2)*(M.N[:,1]<0),0,.9)
    for m,n in((W,12500),(H,5800),(G,2500),(K,1700),(M,23500),(R,10300)):m.share=n/np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum()
    R.tone('8f8f8d',.55*sst(.16,.12,R.P[:,2])*(R.P[:,1]<-.53)*np.clip(.8+.4*Noise(43,(.12,.12,.05),14)(R.P),0,1));R.__class__=Broken;BR.append(R);save('mon_zhuziqing',[W,H,G,K,M,R,J],56400)
