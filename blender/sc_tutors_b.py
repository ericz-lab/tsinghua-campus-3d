"""Figures 3 王國維 and 4 陳寅恪 of the bronze group 國學院四大導師 (second round, heads new from scratch).   blender -b -P blender/sc_tutors_b.py -- 3|4 [head]   -> data/sculpt/mon_tutors_t3.npz / _t4.npz
Everything is drawn in PIXELS OF THE PHOTO ref/sculpt/mon_tutors3_full.jpg: CAM is the photographer's camera (solved from the foot points), Fig.cast shoots a drawn line from the camera onto the model. See research/sc_tutors_b.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import hero
from sckit import _normals,_ao
ip=lambda z,zs,vs:np.interp(z,zs,vs).astype(np.float32)
K=.002283;PZ=.57;CAM=np.array([-.043,-7.14,1.5]);PITCH=.0164;FPX=3378.;PP=(2016.,1512.)
def ray(px):
    """world direction of a photo pixel"""
    a,b=(px[0]-PP[0])/FPX,-(px[1]-PP[1])/FPX;c,s=math.cos(PITCH),math.sin(PITCH);return unit(np.array([a,c-b*s,s+b*c]))
class Fig:
    """uc,vf = foot point in the old drawing (u,v), S scale, at = place on the plate; q = origin and enlargement of the crop in which px() lines are given"""
    def __init__(s,uc,vf,S,at,bod):s.uc,s.vf,s.S,s.at,s.bod=uc,vf,S,np.array([*at,PZ]),bod;s.cam=(CAM-s.at)/S
    def x(s,u):return (u-s.uc)*K
    def z(s,v):return (s.vf-v)*K
    def p(s,u,v,y=0.):return np.array([(u-s.uc)*K,y,(s.vf-v)*K])
    def cast(s,M,pts,org):
        """pts drawn in an enlarged crop: org=(x0,y0,zoom)"""
        o=[];M._cast=getattr(M,'_cast',None) or M.tree()      # the untouched surface: no new tree after every stroke
        for a in pts:
            h=M._cast.ray_cast(V(s.cam),V(ray((org[0]+a[0]/org[2],org[1]+a[1]/org[2]))))
            if h[0] is not None:o.append(tuple(h[0]))
        return np.array(o).reshape(-1,3)
    def head_at(s,px,q,R,sc,cy):
        """centre of the head so that its point q (mm of the head frame) is seen at the photo pixel px; cy = depth of the centre"""
        v=R@(np.array([q[0],-q[1],q[2]])*.001*sc);d=ray(px);t=(cy+v[1]-s.cam[1])/d[1];return s.cam+d*t-v
F3=Fig(615,803,1.168,(.074,.03),(1890,1090,1.1316));F4=Fig(922,795,1.188,(.912,.16),(2255,1090,1.1316))
# --------------------------------------------------------------------------- the head, built plane by plane in millimetres
class Head:
    """D: zt/kx = own heights against widths of the skull contours, zn nose tip, zb brow, zm mouth, zc chin ... x is |x|, X signed (+ = his left = right in the photo)"""
    def __init__(s,**D):
        s.__dict__.update(D);C=hero.CONT;zs=np.arange(-116,91,1.);th=np.linspace(0,math.pi,181);rows=[]
        for z in sorted(C):p=np.array(C[z],float);rows.append(np.interp(th,np.arctan2(p[:,0],p[:,1]),np.hypot(p[:,0],p[:,1])))
        T=np.array([np.interp(zs,sorted(C),[r[i] for r in rows]) for i in range(181)]).T;s.T=hero.smooth2(T,3.,3.).astype(np.float32);k,f=SKEL();s.f=f
    def base(s,p):
        kz=ip(p[:,2],s.zo,s.zk);kx=ip(p[:,2],s.zw,s.kx);kw=ip(p[:,2],s.zw,s.kw);p=np.stack([p[:,0]/kx,p[:,1]/kw,p[:,2]],1);z=np.clip(kz,-116,90)+116;th=np.arctan2(p[:,0],p[:,1])*180/np.pi;i=np.minimum(z.astype(int),205);j=np.minimum(th.astype(int),179);u,v=z-i,th-j;T=s.T
        r=(T[i,j]*(1-v)+T[i,j+1]*v)*(1-u)+(T[i+1,j]*(1-v)+T[i+1,j+1]*v)*u;cr=s.cr;return smax((np.hypot(p[:,0],p[:,1])-r)*.9,ell(p,(0,-1,cr-87),(79,100,87))-220*sst(66,-20,p[:,2]),6.)
    def __call__(s,q):
        X,w,z=q.T;X=X+s.bend*np.exp(-((z+30)/20.)**2)*(w>40);x=np.abs(X);p=np.stack([x,w,z],1);E=lambda c,r,R=None:ell(p,c,r,R);fr=w>45
        d=smax(s.base(p),-(z-s.zc-np.maximum(80-w,0)*.40-.005*x*x),7.)
        d=smin(d,ell(p,(0,-1,s.cr-87),(74.5*s.kx[-1],95.5,84)),10.)
        # forehead planes, brow ridge, orbit
        b=s.zb;d=smin(d,limb(p,A(9,83,b+1),A(40,73,b+1.5),(8.,7.)),7.)
        d=smax(d,-E((s.ex+.5,98.5,s.oz),(18.5,16.5,s.or_)),6.)
        # nose: a wedge with a flat narrow ridge, wings, dark holes
        t=s.zn;d=smin(d,limb(p,A(0,75,6),A(0,83,t+2),(8.5,11.5,s.nw)),7.);nd=limb(p,A(0,84.5,8),A(0,102,t+4),(5.2,6.4,7.6),flat=((1,0,0),1.1));nd=smin(nd,limb(p,A(0,87+s.hump,-10),A(0,96,t+12),(5.,5.5)),4.);d=smin(d,nd,6.)
        d=smin(d,E((0,101.5,t),(s.tip,9.6,8.2)),4.5);d=smin(d,E((s.nw-1.5,91.5,t-3.5),(6.8,11.,7.),Rz(8)),6.);d=smax(d,z*0-(z-(t-8.8)+(w-96)*.10)*1.,2.5) if 0 else d
        d=smax(d,-ell(p,(6.8,95.5,t-11.),(2.8,5.,2.8),Rz(-14)),1.4);d=d+1.0*np.exp(-(((x-(s.nw+6))/2.2)**2+((z-t+2)/7.)**2))*(w>70)
        # cheek bones (angular), hollow below them
        d=smin(d,limb(p,A(s.cx-19,s.cw+3,-17),A(s.cx,s.cw-28,-11),(12.,10.)),12.);d=d+s.hol*np.exp(-(((x-45)/12.)**2+((z-(s.zm+16))/17.)**2))*(w>20)
        # eyes: ball, open lids with an edge, fold above, bag below
        ex=s.ex;e=ln((p-A(ex,s.ew,0))*A(.60,1,1));er=12.4;u=(x-ex)/15.6;zz=z-s.et*(x-ex);up=s.up*(1-np.clip(np.abs(u+.06),0,1.2)**2.4);dn=-s.dn*(1-np.clip(np.abs(u-.10),0,1.2)**2.1);al=np.maximum(np.maximum(zz-up,dn-zz),(np.abs(u)-1)*8)
        d=smin(d,e-(er+2.9),2.2+7.*sst(1,-7,z)+6.*sst(38,47,x));d=d+1.3*np.exp(-((al-4.4)/1.3)**2)*(zz>1)*sst(12,17,x)*sst(50,44,x)*fr;d=d-s.bag*np.exp(-((al-4.8)/2.6)**2)*(zz<-3)*sst(14,22,x)*sst(48,40,x)*fr+.4*np.exp(-((al-10.)/2.2)**2)*(zz<-3)*sst(14,22,x)*sst(46,38,x)*fr
        d=smax(d,-np.maximum(np.maximum(al,-(w-50)),-(e-(er-1.6))),.7);ir=np.hypot(x-ex-s.gaze*np.sign(X),z-1.2);ball=e-er-.75+(.35*np.exp(-((ir-5.8)/.8)**2)+.9*sst(2.9,1.6,ir))*(w>70);d=np.minimum(d,ball)
        # brows: straight heavy slabs with a sharp lower edge
        if s.brow:
            bz=z-(b-4.6+s.bs*(x-10)*.1-.012*np.maximum(x-28,0)**2);d=np.minimum(d,smax(d-s.brow*sst(15,2,bz)*sst(4,11,x)*sst(52,38,x)*fr,-bz-.5*fr,.7))
        # mouth: barrel, upper and lower lip, parting line, chin
        m=s.zm;ml=m-s.md*(x/22)**2;W_=s.mw;d=smin(d,E((0,80.5,m+3),(26,12.5,17)),12.);qq=np.clip(1-(x/W_)**2,0,1);d=d-3.0*qq**.8*np.exp(-((z-ml-3.6)/3.0)**2)*fr-3.4*qq**.8*np.exp(-((z-ml+5.0)/3.6)**2)*fr+3.2*np.exp(-((z-ml)/1.0)**2)*sst(W_+3,W_-5,x)*fr+1.8*np.exp(-((z-ml+11.5)/3.0)**2-(x/15)**2)*fr
        d=d+1.1*np.exp(-(x/2.4)**2)*sst(m+5,m+9,z)*sst(t-9,t-14,z)*fr;d=d+1.5*np.exp(-((x-W_-1.5)/2.6)**2-((z-ml+1)/4.)**2)*fr
        d=smin(d,E((0,80.5,s.zc+12),(s.cwid,11.5,11.)),9.)
        # ears
        f=s.f;o_=(p-A(s.eax,-6,s.eaz));o_=np.stack([o_[:,0],-o_[:,1],o_[:,2]],1)@s.Re/s.eas;nr=ln(o_)<44
        if nr.any():
            b_=o_[nr];o=ell(b_,(0,2,3),(3.4,14.5,27.5));o=smax(o,-ell(b_,(4.6,-.5,2.5),(5.6,9.0,14)),1.5);tt=None
            for a_,c_ in zip(f.hel[:-1],f.hel[1:]):k_=limb(b_,A(*a_),A(*c_),(2.8,2.8));tt=k_ if tt is None else np.minimum(tt,k_)
            o=smin(o,tt,2.);o=smin(o,limb(b_,A(2.6,6.5,-8),A(3.6,5.5,10),(2.0,2.2)),2.);o=smin(o,ell(b_,(2.6,-9.0,-3),(3.0,3.4,5.0)),2.5);o=smin(o,ell(b_,(.6,-3.0,-20),(3.6,7.,8.)),4.);v=d.copy();v[nr]=smin(d[nr],o*s.eas,3.);d=v
        return d
def SKEL():
    if not hasattr(SKEL,'v'):k=hero.Skel('m');SKEL.v=(k,hero.Face(k))
    return SKEL.v
_c=np.random.default_rng(77);JT=_c.uniform(0,1,(4096,3)).astype(np.float32);DT=_c.normal(size=(4096,3));DT=(DT/np.linalg.norm(DT,axis=1)[:,None]).astype(np.float32)
def slabs(P,cell,amp,seed=0):
    """pats of clay: every cell of a Voronoi pattern is one flat, slightly tilted plane, with a broken step to the next"""
    Q=P/A(*cell);G=np.floor(Q).astype(np.int64);best=np.full(len(P),9e9,np.float32);o=np.zeros(len(P),np.float32)
    for i in(-1,0,1):
        for j in(-1,0,1):
            for k in(-1,0,1):
                g=G+[i,j,k];h=(g[:,0]*73856093^g[:,1]*19349663^g[:,2]*83492791^seed*7919)&4095;v=(Q-(g+JT[h])).astype(np.float32);l=np.einsum('ij,ij->i',v,v);m=l<best;best[m]=l[m];o[m]=np.einsum('ij,ij->i',v[m],DT[h[m]])
    return o*amp
HZ3=(2010,1062,4.231);HZ4=(2400,1070,4.231)
# --------------------------------------------------------------------------- 3 Wang Guowei
def cap_edge(q):return np.where(q[:,1]>0,73-.62*np.maximum(80-q[:,1],0),23.4+.36*q[:,1])
def wang_head():
    F=F3;R,s=Rz(-11)@Ry(-2)@Rx(1),1.10;c=F.head_at((2068.1,1134.6),(0,90,1),R,s,-.040)
    H=Head(zo=(-150,-115,-95,-69,-36,0,22,70),zk=(-150,-105,-85,-60,-34,0,22,70),zw=(-112,-92,-66,-40,-10,20,60),kx=(.82,.90,.90,.885,.905,.92,.925),kw=(1.02,1.,1.,1.,1.,1.,1.),cr=111,zc=-114,zn=-35,tip=9.4,nw=12.6,hump=1.5,zb=19,zm=-68,md=2.6,mw=21,cwid=18,cx=57,cw=60,hol=3.2,ex=29.5,ew=69.5,er=12.4,et=-.04,bag=.6,bend=0.,oz=2.,or_=12.5,up=6.6,dn=5.0,gaze=.5,brow=2.8,bs=-1.2,eax=70,eaz=-20,eas=1.06,Re=(Rx(-9)@Rz(-34)).astype(np.float32))
    def f(P):
        q=hframe(P,c,R,s);X,w,z=q.T;x=np.abs(X);d=H(q);k=.001*s
        # moustache: two thin flat wings that droop past the corners of the mouth
        for e in(-1,1):d=smin(d,chain(q,[(e*2.,97.5,-52.5),(e*12,96.5,-56),(e*22,90.5,-63),(e*28.5,83,-74),(e*30,79,-81)],(3.2,4.0,3.8,2.8,1.2),2.5),1.6)
        # cap: lies close on the skull, crisp front edge, seams
        sk=ell(q,(0,-1,H.cr-87),(70.2,97.,86.));ed=cap_edge(q)-z;th=np.arctan2(X,w+4)*180/np.pi;seam=np.exp(-((np.abs((th+30)%60-30))/2.6)**2)*sst(112,100,z)*sst(-5,-14,ed)
        hc=smin(H.base(np.stack([x,w,z],1)),sk,8.);d=np.minimum(d,smax(np.minimum(hc,d+.6)-3.1+1.2*seam,ed,.4));d=smin(d,smax(d-1.2,poly2(w,z,[(8,60),(12,10),(8,-10),(2,4),(-22,8),(-30,-45),(-70,-60),(-140,-60),(-140,60)]),1.5),1.)
        # glasses: thin round wire, lens a shallow plate in the lower half, bridge, arms
        for e in(-1,1):
            a=np.stack([X-e*28.5,w-90.3,z+1.5],1)@Rz(-e*13)@Rx(-4).astype(np.float32);r=np.hypot(a[:,0],a[:,2]);lens=smax(r-22.,np.abs(a[:,1]+6.5)-6.,.6);d=smin(d,smax(lens,a[:,2]+4.,1.),.6);d=np.minimum(d,np.hypot(r-22.,np.maximum(np.abs(a[:,1]+1.5)-1.6,0))-1.35);d=np.minimum(d,limb(q,(e*50.5,82,3),(e*72,8,2),(1.4,1.4)))
        d=smax(d,-ell(q,(0,97,H.zm+.5),(17,12,2.2)),1.);d=smin(d,limb(q,(-8,88.5,H.zm-7.5),(8,88.5,H.zm-7.5),(4.6,4.6)),3.);d=np.minimum(d,chain(q,[(-7,93,3),(0,95,5),(7,93,3)],(1.4,1.5,1.4),1.));d=d+slabs(q,(13,13,17),1.2,3)*sst(20,27,np.hypot(x-28.5,z+1.5)+(w<60)*20)
        return smin(d*k,neck3(P),.006)
    b,o=np.array(F.p(620,0,.022)),0;bz=1.36
    def neck3(P):return limb(P,(F.x(620),.022,bz),c+np.array([0,.020,-.055])*s,(.053,.049))
    def lines(M):
        G=lambda pts,w,d,k='groove',t=(.2,.25):(lambda p:M.stroke(p,w,d,k,taper=t) if len(p)>1 else None)(F.cast(M,spline(pts,20),HZ3))
        G([(168,205),(200,200),(240,206)],.0035,.0022);G([(165,232),(195,222),(232,224)],.0035,.0022);G([(242,195),(246,230),(236,262),(238,288)],.0042,.0034,'cut');G([(262,225),(256,250),(250,280)],.0040,.0028,'cut')
        G([(275,385),(330,420),(350,470)],.0060,.0022);G([(215,300),(208,340),(200,380)],.004,.002)
        G([(205,545),(250,535),(300,540)],.005,.003);G([(290,570),(330,540),(370,480)],.007,.0035,'ridge');G([(140,400),(150,450),(165,520)],.006,.003,'ridge')
    return F,c,R,s,f,lines,H
# --------------------------------------------------------------------------- 4 Chen Yinke
def chen_head():
    F=F4;R,s=Rz(0)@Ry(-5)@Rx(0),1.07;c=F.head_at((2460.7,1154.4),(0,80,0),R,s,-.035)
    H=Head(zo=(-150,-107,-88,-65,-38,0,22,70),zk=(-150,-103,-84,-60,-34,0,22,70),zw=(-107,-88,-65,-40,-10,20,60),kx=(.60,.71,.795,.83,.845,.835,.835),kw=(1.02,1.,1.,1.,1.,1.,1.),cr=110,zc=-106,zn=-37,tip=10.8,nw=13.8,hump=1.,zb=20.5,zm=-65,md=2.2,mw=22.5,cwid=17,cx=51.5,cw=59,hol=7.,ex=29.,ew=70.,er=12.4,et=-.05,bag=.7,bend=3.0,oz=5.,or_=11.5,up=7.3,dn=5.8,gaze=.8,brow=3.4,bs=.3,eax=61.5,eaz=-22,eas=1.05,Re=(Rx(-9)@Rz(-30)).astype(np.float32))
    TL=[(-1,70),(-6,90),(-13,106),(-19,122),(-33,127),(-48,119),(-60,107),(-71,96),(-82,80),(-75,67),(-62,58),(-56,52),(-30,67)];TR=[(4,70),(6,88),(11,108),(19,127),(30,124),(43,115),(56,101),(66,84),(69,62),(62,50),(54,54),(30,67)]
    def f(P):
        q=hframe(P,c,R,s);X,w,z=q.T;x=np.abs(X);d=H(q);k=.001*s
        lim=poly2(w+1.6*np.sin(z*.2+X*.1),z,[(14,96),(30,74),(34,56),(22,46),(18,10),(12,-16),(4,2),(-6,20),(-24,12),(-32,-42),(-70,-58),(-140,-60),(-140,170),(10,170)]);d=smin(d,smax(d-2.0+slabs(q,(12,22,22),1.6,8),lim,1.5),1.2)      # sides and back, short, in flat combed strands
        if not far(P,c+np.array([0,.0,.10]),.15):
            zz=z+np.maximum(60-w,0)*.50+np.maximum(-30-w,0)*.6
            for e,T_,x0 in((-1,TL,-6.),(1,TR,8.)):
                an=np.arctan2(X-x0-e*4,z-46)*180/np.pi;an=an+10*np.sin(z*.07+e);st=np.abs((an/13.)%2-1)**1.5;fr_=w-(85+.04*(z-70)-(X/70)**2*38-.003*np.maximum(z-98,0)**2);t=smax(poly2(X*(1+.0045*np.maximum(45-w,0)),zz+1.6*st,T_)+.8,fr_+2.6*st*sst(64,84,z),2.5);t=smax(t,-(w+78),5.);d=smin(d,t+slabs(q,(15,34,30),2.2,int(5+e)),1.5)
        d=d+slabs(q,(13,13,17),1.1,5)*(z<75);return smin(d*k,neck4(P),.007)
    def neck4(P):return limb(P,(F.x(922),.015,1.31),c+np.array([0,.022,-.055])*s,(.049,.045))
    def lines(M):
        G=lambda pts,w,d,k='groove',t=(.2,.25):(lambda p:M.stroke(p,w,d,k,taper=t) if len(p)>1 else None)(F.cast(M,spline(pts,20),HZ4))
        G([(228,205),(236,250),(247,300)],.0040,.0045,'cut',(.3,.05));G([(150,250),(190,240),(222,246)],.004,.0016);G([(262,236),(310,226),(350,236)],.004,.0016)
        G([(213,455),(198,490),(196,520),(202,560)],.0066,.0054,'cut',(.45,.25));G([(313,445),(330,480),(332,520),(322,555)],.0062,.0044,'cut',(.45,.25));G([(120,430),(150,470),(165,520)],.010,.0022);G([(385,420),(360,460),(350,510)],.008,.003,'cut')
        for L_ in([(165,62),(186,112),(222,158)],[(128,80),(150,130),(196,168)],[(74,132),(108,166),(150,192)],[(278,62),(274,110),(258,152)],[(312,76),(316,122),(318,168)],[(348,122),(356,150),(372,184)]):G(L_,(.0045,.0065),.0038,'cut',(.05,.1))
        G([(150,400),(185,408),(215,396)],.004,.0022);G([(300,390),(330,392),(360,380)],.004,.0022);G([(235,560),(275,556),(310,552)],.005,.003)
    return F,c,R,s,f,lines,H
# --------------------------------------------------------------------------- bodies: lines are given in arms px (A3/A4: crop 350 x 360 of the photo, 1.5714 x) or in body px (Fig.bod)
A3=(1895,1190,1.5714);A4=(2285,1190,1.5714)
N_=Noise(41,(.085,.085,.9),12);N2_=Noise(42,(.034,.034,.45),12);H_=Noise(43,(.05,.05,.05),10)
WF,DF,DC=.95,.68,.72      # width and depth of the drawn folds / of cuts, steps and cords
def shell(P,rows,n=2.35):
    """cloth tube: rows (z, half width, half depth, cx, cy)"""
    R=np.array(sorted(rows));x,y,z=P.T;hw,hd,cx,cy=(ip(z,R[:,0],R[:,i]) for i in(1,2,3,4));u,v=np.abs(x-cx)/hw,np.abs(y-cy)/hd;return ((u**n+v**n)**(1/n)-1)*np.minimum(hw,hd)*.93
def foot(P,heel,toe,leg,top=.40,lr=(.043,.060)):
    """cloth shoe: low, flat on the toes, welt round the sole; trouser leg above it"""
    h,t=np.array(heel,float),np.array(toe,float);y=unit(t-h);R=np.stack([np.cross(y,[0,0,1.]),y,[0,0,1.]],1);q=(P-A(*h))@R.astype(np.float32);L=float(np.linalg.norm(t-h));u=q[:,1]/L;w=ip(u,(-.16,.0,.35,.72,.95,1.1),(.020,.031,.031,.038,.031,.014));hh=ip(u,(-.2,.0,.30,.55,.80,1.05),(.060,.064,.058,.042,.031,.022))
    o=np.maximum(np.maximum(-.14-u,u-1.07)*L,0);d=smax(np.hypot(np.maximum(np.abs(q[:,0])-w+.012,0),np.maximum(q[:,2]-hh+.012,0))-.012+o,-q[:,2],.003);so=smax(smax(np.abs(q[:,0])-w-.0035,np.abs(q[:,2]-.005)-.006,.002)+o,o-.004,.002);d=np.minimum(d,so)
    a=h+y*.035;return smin(d,smax(limb(P,a+[0,0,.075],leg,lr),.052+.004*H_(P)-P[:,2],.004)+slabs(P,(.03,.03,.05),.006,9),.006)
def cloth_slabs(P,a=1.):return slabs(P*A(1,1,1)+A(0,0,.02)*H_(P)[:,None],(.080,.080,.120),.0072*a,1)+slabs(P,(.034,.034,.055),.0012*a,2)
def collar(P,c,r0,r1,z0,z1,vx,gl,gr,th):
    """standing collar, open in front: its edge climbs from the button at vx with slope gl on the left in the photo, gr on the right"""
    x,y,z=P.T;t=np.clip((z-z0)/(z1-z0),0,1);X,Y=x-c[0],y-c[1];r=np.hypot(X,Y*.94);g=np.where(X<vx,gl,gr);top=np.minimum(z1,np.where(Y<.01,z0+.006+g*np.abs(X-vx),9.));d=smax(np.abs(r-(r0+(r1-r0)*t))-th,(z-top)*.75,.0025);return smax(d,z0-.03-z,.004)
def wang_body(c,s):
    F=F3;g=[(.13,.198,.155,F.x(631),.0),(.35,.190,.148,F.x(632),.0),(.65,.182,.142,F.x(632),.0),(.95,.170,.135,F.x(625),.0),(1.1,.16,.12,F.x(622),.0)]
    j=[(.83,.200,.168,F.x(636),.0),(.95,.196,.160,F.x(630),.0),(1.08,.186,.150,F.x(624),.0),(1.22,.186,.138,F.x(620),.004),(1.32,.168,.112,F.x(620),.010),(1.40,.10,.085,F.x(620),.015),(1.46,.06,.06,F.x(620),.015)]
    # his left forearm lies over the right one; the hand comes out of its cuff and rests on the other sleeve
    E1,W1=F.p(714,318,-.030),F.p(613,377,-.222);ax=unit(W1-E1);HC=F.p(600,362,-.252);fg=[(F.p(588,347+i*9.5,-.268),F.p(576,350+i*10.5,-.262),F.p(569,356+i*11,-.232)) for i in range(4)]
    def Lh(P):
        if far(P,HC,.13):return ln(P-A(*HC))-.10
        d=ell(P,HC,(.046,.025,.041),Ry(12));d=smin(d,limb(P,HC+A(.09,.03,-.005),HC,(.034,.030)),.02);g=None
        for a_,b_,e_ in fg:k_=un([limb(P,a_,b_,(.0120,.0108)),limb(P,b_,e_,(.0108,.0095))],.004);g=k_ if g is None else smin(g,k_,.003)
        d=smin(d,g,.010);return smin(d,un([limb(P,F.p(606,346,-.262),F.p(590,338,-.268),(.013,.0105)),limb(P,F.p(590,338,-.268),F.p(579,338,-.256),(.0105,.0085))],.004),.005)
    def body(P):
        x,y,z=P.T;sl=cloth_slabs(P);gn=shell(P,g)+(.0030*N_(P));gn=smax(gn,.125+.006*H_(P)-z,.004);gn=smax(gn,z-1.05,.02)
        d=shell(P,j)+.004*N_(P)*sst(1.3,.9,z);d=smax(d,z-1.388,.015);d=smin(d,un([limb(P,(F.x(620),.02,1.325),F.p(552,232,.01),(.066,.068)),limb(P,(F.x(620),.02,1.325),F.p(688,228,.01),(.066,.068))],.04),.05);d=smax(d,F.z(424)+.005*H_(P)-z,.003);d=np.minimum(d,gn)
        r=un([limb(P,F.p(545,236,.01),F.p(524,322,-.035),(.070,.086)),limb(P,F.p(524,322,-.035),F.p(566,374,-.130),(.086,.080)),limb(P,F.p(566,374,-.130),F.p(612,380,-.175),(.080,.074))],.04);r=smax(r,plane(P,F.p(604,380,-.18),(1,-.25,.05)),.004)
        l=un([limb(P,F.p(696,232,.01),E1,(.070,.088)),limb(P,E1,F.p(674,362,-.165),(.088,.078)),limb(P,F.p(674,362,-.160),W1,(.078,.078))],.04);cut=plane(P,W1,ax+A(0,0,.10));l=smax(l,cut,.004);l=smax(l,-smax(limb(P,W1-ax*.05,W1+ax*.05,(.066,.067)),-.010-cut,.004),.003)
        d=smin(d,r,.014);d=smin(d,l,.007)+sl;d=np.minimum(d,Lh(P));
        for h,t,k in(((-.035,.02,0),(-.115,-.155,0),(-.02,.02,.40)),((.165,.02,0),(.262,-.140,0),(.130,.02,.40))):d=np.minimum(d,foot(P,h,t,k))
        d=smin(d,limb(P,(F.x(620),.022,1.36),np.array(c)+np.array([0,.020,-.055])*s,(.053,.049)),.010);return np.minimum(d,collar(P,(F.x(618),.0),.066,.090,1.372,F.z(158),-.002,.80,1.45,.0072)+.45*slabs(P,(.03,.03,.05),.006,4))
    def cloth(M):
        a=lambda pts,w,d,k='fold',sd=1,t=(.15,.3):(lambda p:M.stroke(p,np.array(w)*WF,np.array(d)*(DF if k=='fold' else DC),k,taper=t,side=sd) if len(p)>1 else None)(F.cast(M,spline(pts,30),A3));b=lambda pts,w,d,k='fold',sd=1,t=(.10,.06):(lambda p:M.stroke(p,np.array(w)*WF,np.array(d)*(DF if k=='fold' else DC),k,taper=t,side=sd) if len(p)>1 else None)(F.cast(M,spline(pts,30),F.bod))
        # body of the jacket: arm hole folds, broad flats beside the seam
        for q in([(180,88),(150,160),(150,240),(158,322)],[(118,118),(138,170),(150,230)],[(208,120),(200,220),(196,320)]):a(q,.015,.014,sd=-1)
        for q in([(350,95),(372,180),(418,262)],[(318,120),(352,205),(398,288)],[(300,300),(330,320),(372,322)],[(428,98),(414,150),(428,212)]):a(q,.016,.017)
        a([(232,320),(275,335),(330,335)],.012,.006,'cut')
        # sleeves: long sharp breaks that meet at the inside of the elbow
        for q in([(28,268),(85,278),(152,318)],[(48,330),(105,318),(172,345)],[(60,205),(92,250),(150,300)],[(92,392),(130,362),(184,358)],[(70,425),(110,410),(140,392)]):a(q,.017,.017,sd=-1)
        for q in([(418,290),(470,262),(528,208)],[(388,322),(440,300),(512,285)],[(345,348),(400,350),(500,330)],[(310,366),(332,410),(342,456)],[(350,352),(372,398),(378,440)],[(300,470),(350,455),(420,440)],[(448,110),(486,170),(520,215)]):a(q,.017,.017)
        a([(178,362),(166,430),(172,500)],.010,.010,'step');a([(136,392),(130,440),(136,492)],.010,.007,'cut')
        # front seam and four knotted fastenings
        a([(266,95),(264,150),(265,220),(264,300)],.006,.007,'cut',t=(.02,.1));a([(256,100),(254,200),(255,300)],.008,.004,'step')
        for y0,dx in((92,48),(151,44),(218,42),(286,40)):
            a([(266-dx,y0+4),(250,y0),(262,y0-1)],.0072,.0110,'ridge',t=(.03,.02));a([(266,y0-1),(290,y0-1),(266+dx,y0+3)],.0072,.0110,'ridge',t=(.02,.03));a([(260,y0-1),(271,y0-1)],.0105,.0100,'ridge',t=(.01,.01));a([(264-dx,y0+12),(266+dx,y0+11)],.005,.004,'cut')
        # the gown: one lit pleat in front, hard long breaks
        b([(206,488),(202,620),(206,760),(206,955)],(.022,.028),.024,'ridge',t=(.05,.02))
        for q in([(178,492),(174,640),(180,800),(181,955)],[(236,500),(232,650),(238,800),(232,955)]):b(q,(.012,.016),.017,'cut')
        for q,sd in(([(300,488),(288,600),(306,760),(312,955)],1),([(138,492),(130,640),(138,800),(134,950)],-1),([(328,505),(338,700),(346,945)],1),([(116,500),(110,700),(112,930)],-1),([(268,520),(264,700),(272,945)],1)):b(q,(.016,.024),.0095,sd=sd)
        for q in([(240,860),(268,832),(300,862)],[(108,700),(128,690),(158,712)],[(262,640),(292,655),(330,640)],[(112,890),(140,902),(176,885)],[(196,740),(214,752),(228,742)],[(292,905),(320,890),(350,905)]):b(q,.012,.009,'cut')
    return F,body,cloth,((-.33,-.36,-.01),(.34,.21,1.48))
def chen_body(c,s):
    F=F4;Rh=hand((-.165,.075,.925),(.55,.80,-.15),(.9,-.4,.1),'R',1.0,curl=(16,24,18),thumb=14);Lh=hand((.180,.080,.955),(-.55,.80,-.15),(-.9,-.4,.1),'L',1.0,curl=(16,24,18),thumb=14)
    rows=[(.13,.172,.140,F.x(919),.0),(.35,.164,.132,F.x(922),.0),(.65,.156,.124,F.x(930),.0),(.90,.150,.120,F.x(934),.0),(1.05,.150,.120,F.x(931),.0),(1.18,.160,.120,F.x(926),.004),(1.28,.158,.104,F.x(923),.01),(1.36,.10,.080,F.x(922),.015),(1.42,.055,.055,F.x(922),.015)]
    def body(P):
        x,y,z=P.T;d=shell(P,rows)+(.0030*N_(P))*sst(1.15,.60,z);d=smax(d,z-1.372,.015);d=smin(d,un([limb(P,(F.x(922),.02,1.315),F.p(866,232,.01),(.060,.062)),limb(P,(F.x(922),.02,1.315),F.p(982,230,.01),(.060,.062))],.04),.045)
        for S_,E,W in((F.p(862,234,.01),F.p(812,310,.060),F.p(872,392,.060)),(F.p(986,232,.01),F.p(1018,305,.065),F.p(986,378,.070))):d=smin(d,un([limb(P,S_,E,(.064,.074)),limb(P,E,W,(.076,.062))],.035),.010)
        d=smax(d,.113+.006*H_(P)-z,.004)+cloth_slabs(P,.9);d=smin(d,Rh(P),.003);d=smin(d,Lh(P),.003)
        for h,t,k in(((-.070,.02,0),(-.120,-.150,0),(-.06,.02,.40)),((.085,.02,0),(.165,-.140,0),(.075,.02,.40))):d=np.minimum(d,foot(P,h,t,k,lr=(.040,.056)))
        d=smin(d,limb(P,(F.x(922),.015,1.33),np.array(c)+np.array([0,.022,-.055])*s,(.049,.045)),.012);return np.minimum(d,collar(P,(F.x(922),-.001),.058,.056,1.350,F.z(178),.014,30.,30.,.0070)+.4*slabs(P,(.03,.03,.05),.006,4))
    def cloth(M):
        a=lambda pts,w,d,k='fold',sd=1,t=(.15,.3):(lambda p:M.stroke(p,np.array(w)*WF,np.array(d)*(DF if k=='fold' else DC),k,taper=t,side=sd) if len(p)>1 else None)(F.cast(M,spline(pts,30),A4));b=lambda pts,w,d,k='fold',sd=1,t=(.10,.06):(lambda p:M.stroke(p,np.array(w)*WF,np.array(d)*(DF if k=='fold' else DC),k,taper=t,side=sd) if len(p)>1 else None)(F.cast(M,spline(pts,30),F.bod))
        (lambda p:M.stroke(p,.007,.006,'step',taper=(.02,.02),side=1))(F.cast(M,[(849,398),(851,430),(849,468)],(2305,1010,1.8333)))
        # overlapping front: edge from the collar to the arm hole, two knots
        a([(286,124),(230,138),(182,160)],.010,.007,'step',-1);a([(262,120),(286,117),(318,119)],.0065,.0085,'ridge',t=(.05,.05))
        for q in([(188,158),(172,290),(190,440)],[(214,150),(206,270),(202,390)],[(140,130),(138,190),(148,250)]):a(q,.013,.014,sd=-1)
        a([(304,230),(305,390),(294,560)],.008,.012,'cut');a([(334,240),(338,390),(364,560)],.010,.012,'ridge')
        for q in([(376,145),(392,290),(412,420)],[(352,170),(362,300),(384,440)],[(424,140),(420,200),(424,262)]):a(q,.013,.013)
        for q in([(140,172),(104,228),(98,292)],[(70,182),(110,212),(142,244)],[(12,312),(88,318),(150,296)],[(20,270),(80,282),(140,280)]):a(q,.016,.017,sd=-1)
        for q in([(48,352),(124,398),(188,446)],[(82,340),(140,360),(178,398)],[(100,452),(140,470),(168,508)]):a(q,.015,.014)
        for q in([(424,268),(462,308),(520,288)],[(424,318),(480,320),(512,332)],[(470,190),(452,250),(430,290)],[(440,470),(462,420),(500,372)],[(432,382),(462,360),(500,340)]):a(q,.016,.016)
        for q in([(253,330),(256,480),(254,650),(256,945)],[(232,560),(228,740),(232,940)]):b(q,(.010,.014),.016,'cut')
        b([(284,460),(292,620),(290,780),(292,945)],(.016,.020),.014,'ridge')
        for q,sd in(([(188,490),(170,620),(172,780),(142,942)],-1),([(212,470),(206,600),(206,760),(196,945)],-1),([(322,430),(328,600),(326,780),(322,940)],1),([(158,560),(150,700),(134,850),(126,940)],-1),([(306,560),(310,740),(308,940)],1)):b(q,(.015,.023),.0095,sd=sd)
        for q in([(158,572),(176,566),(198,572)],[(160,612),(178,606),(196,612)],[(120,890),(150,905),(190,892)],[(210,820),(236,834),(262,822)],[(270,655),(300,662),(330,650)]):b(q,.010,.008,'cut')
    return F,body,cloth,((-.36,-.24,-.01),(.36,.27,1.44))
def body_mesh(n):
    F,c,R,s,*_=(wang_head if n==3 else chen_head)();F,body,cloth,box=(wang_body if n==3 else chen_body)(c,s);M=sculpt(body,*box,.0044);cloth(M);r=np.random.default_rng(n);t0_=M.tree()
    for i in r.choice(len(M.P),110):      # strips of clay pressed on, one edge sharp
        p,nn=M.P[i],M.N[i]
        if abs(nn[2])>.75 or p[2]<.13:continue
        t=unit(np.array([r.normal()*.9,r.normal()*.9,-1.]));t=unit(t-nn*(t@nn));L_=r.uniform(.03,.10);M.stroke(np.array([tuple(t0_.find_nearest(V(q))[0]) for q in(p-t*L_,p,p+t*L_)]),r.uniform(.016,.028),r.uniform(.0028,.0048),('step','step','cut')[r.integers(3)],taper=(.05,.25),side=r.choice((-1,1)))
    bronze(M,n);Q=M.P-F.cam;c_,s_=math.cos(PITCH),math.sin(PITCH);fw=Q[:,1]*c_+Q[:,2]*s_;U=PP[0]+FPX*Q[:,0]/fw;W_=PP[1]-FPX*(Q[:,2]*c_-Q[:,1]*s_)/fw;U=(U-F.bod[0])*F.bod[2];W_=(W_-F.bod[1])*F.bod[2];fr=np.clip(-M.N[:,1]*.8-M.N[:,0]*.45+.1,0,1);br=np.clip(.55+.8*Noise(9+n,(.05,.05,.12),12)(M.P),0,1)
    for u0,v0,u1,v1,w,k in(((206,495,206,955,16,.85),(330,250,250,400,45,.25),(80,360,150,430,45,.20),(200,180,200,330,60,.15)) if n==3 else ((205,190,255,330,32,.50),(285,360,292,540,10,.40),(215,340,205,900,18,.16),(262,560,262,930,16,.18))):
        e=np.array([u1-u0,v1-v0],float);t=np.clip(((U-u0)*e[0]+(W_-v0)*e[1])/(e@e),0,1);M.tone('9a9d9a',k*fr*br*np.exp(-((U-u0-t*e[0])**2+(W_-v0-t*e[1])**2)/w**2))
    if n==3:
        a_,b_=(U/F.bod[2]+F.bod[0]-A3[0])*A3[2]-266,(W_/F.bod[2]+F.bod[1]-A3[1])*A3[2];M.C*=(1-.5*fr*np.clip(sum(np.exp(-((b_-y)/7.)**2) for y in(94,153,220,288)),0,1)*sst(54,46,np.abs(a_)))[:,None]*(1-.35*fr*np.exp(-(a_/4.)**2)*sst(80,95,b_)*sst(320,300,b_))[:,None]
    tint(M,.66 if n==3 else .42,1.4)
    M.lens=[(p*F.S+F.at,r_,g) for p,r_,g in ([(F.p(598,362,-.25),.085,1.5),(F.p(618,195,-.13),.10,1.35),(F.p(618,270,-.15),.10,1.35)] if n==3 else [(F.p(922,190,-.08),.09,1.3)])]
    ft=M.P[:,2]<.10;M.lens0=[(M.P[ft&(M.P[:,0]*sg>F.x(F.uc)*sg+(.05 if n==3 and sg>0 else 0))].mean(0)*F.S+F.at,.13,1.7) for sg in(-1,1)];M.P=M.P*F.S+F.at;M.dirty();return M
def bronze(M,seed,cav=1.):
    """dark neutral grey bronze (photo #444642 / #484D4B): black hollows, rubbed grey edges, whitish dust running down"""
    M.paint('3f4445',cav=cav,edge=1.25,var=.16,dark='131515',cs=(.004,.014),streak=.30,top=('7c8080',.50),seed=seed);g=Noise(seed+70,(.045,.045,.34),14)(M.P)*.7+Noise(seed+71,(.05,.05,.07),12)(M.P)*.5;M.C=np.clip(M.C*(1+.46*np.clip(g,-1.2,2.))[:,None],0,1)
def tint(M,gain,g):
    """tone measured against the photo in the same camera: darker, colder, more contrast between rubbed and hollow"""
    l=M.C.mean(1);m=np.median(l);M.C=np.clip(M.C*(gain*(l/m)**(g-1))[:,None]*np.array([.96,1.,1.04]),0,.6)
def red(P,F,n,lens=None):
    """edge collapse (follows creases). lens = [(centre, radius, gain)]: the mesh is blown up around these points for the collapse and shrunk back afterwards, so eyes, nose and mouth get gain^2 times finer triangles"""
    if not lens or len(F)<=n:return SK.reduce_(P,F,n)
    Q=P.copy()
    for c,r_,g in lens:
        v=P-c;Q=Q+v*((g-1)*np.exp(-np.einsum('ij,ij->i',v,v)/r_**2))[:,None]
    p,f=SK.reduce_(Q,F,n);t=BVHTree.FromPolygons(Q.tolist(),F.tolist());o=np.empty_like(p)
    for k,q in enumerate(p):
        a,_,i,_=t.find_nearest(V(q));A_,B_,C_=Q[F[i]];w=np.linalg.lstsq(np.stack([A_,B_,C_],1),np.array(a),rcond=None)[0];w=np.clip(w,0,1);o[k]=(w/w.sum())@P[F[i]]
    return o,f
import sckit as SK
def calm(m):
    """the same body without relief: the far level spends its few triangles on the outline"""
    q=m.P
    for _ in range(45):q=m.lap(m.lap(q,1,.6),1,-.62)
    return m.lap(q,25,.6)
def split(p,f,n0,ang):
    """corners at sharp creases get their own vertices, so that a broken edge stays an edge: returns P,N,F,index of the old vertex"""
    x=p[f];fn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);ar=np.linalg.norm(fn,axis=1);fn/=np.maximum(ar,1e-12)[:,None];by=[[] for _ in p];[by[v].append((i,j)) for i,t in enumerate(f.tolist()) for j,v in enumerate(t)];ca=math.cos(rad(ang));F=f.copy();P,N,O=[],[],[]
    for v,L in enumerate(by):
        if not L:continue
        G=[]
        for i,j in sorted(L,key=lambda a:-ar[a[0]]):
            g=next((g for g in G if g[0]@fn[i]>ca),None)
            if g is None:G.append([fn[i].copy(),fn[i]*ar[i],[(i,j)]])
            else:g[1]+=fn[i]*ar[i];g[2].append((i,j))
        for g in G:
            m=unit(g[1]);m=unit(m*.45+n0[v]*.55) if len(G)==1 and m@n0[v]>.6 else unit(m*.8+n0[v]*.2) if m@n0[v]>.75 else m
            for i,j in g[2]:F[i,j]=len(P)
            P.append(p[v]);N.append(m);O.append(v)
    return np.array(P),np.array(N),F,np.array(O)
def save2(name,parts,far_=400,ao=.5,ao_r=.28):
    """parts: (Mesh, triangles near, share of far). As kit.save, with crisp corners"""
    out={};ref=None
    for lv in(1,0):
        R_=[];o=0
        for m,nn,sh in parts:
            p,f=red(m.P,m.F,nn if lv else int(far_*sh),getattr(m,'lens',None) if lv else None) if lv else red(calm(m),m.F,int(far_*sh),getattr(m,'lens0',None));x=p[f];f=f[np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>1e-10]
            if not hasattr(m,'_kd'):
                m._kd=KDTree(len(m.P));[m._kd.insert(v,i) for i,v in enumerate(m.P)];m._kd.balance()
            j=np.array([m._kd.find(v)[1] for v in p]);n=m.lap(m.N,1,.5)[j];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);C=m.C[j]
            if not lv:n=_normals(p,f)
            P,N,F,O=split(p,f,n,(30 if lv else 50));R_.append((P,N,C[O],F+o,p,n));o+=len(P)
        P,N,C,F=(np.concatenate([r[i] for r in R_]) for i in range(4))
        if lv:t=BVHTree.FromPolygons(P.tolist()+[(-9,-9,PZ),(9,-9,PZ),(9,9,PZ),(-9,9,PZ)],F.tolist()+[(len(P),len(P)+1,len(P)+2),(len(P),len(P)+2,len(P)+3)]);a=_ao(P,N,t,ao_r);ref=(P,a)
        else:kd=KDTree(len(ref[0]));[kd.insert(v,i) for i,v in enumerate(ref[0])];kd.balance();a=np.array([ref[1][kd.find(v)[1]] for v in P])
        C=C*(1-ao*(1-a))[:,None];out.update({f'P{lv}':P.astype('f4'),f'N{lv}':N.astype('f4'),f'C{lv}':C.astype('f4'),f'F{lv}':F.astype('i4')});print('  lod',lv,len(F),'tris',len(P),'points',P.min(0).round(2),P.max(0).round(2),flush=True)
    np.savez_compressed(DIR+name+'.npz',**out);print('SAVED',name,round(time.time()-t0,1),'s',flush=True)
def head_mesh(n):
    F,c,R,s,f,lines,H=(wang_head if n==3 else chen_head)();M=sculpt(f,(c[0]-.125*s,c[1]-.14*s,c[2]-.165*s),(c[0]+.125*s,c[1]+.15*s,c[2]+.175*s),.0017);lines(M);bronze(M,n+7,.85);M.C=M.C*.7+M.lap(M.C,30)*.3;q=hframe(M.P,c,R,s);x=np.abs(q[:,0])
    W=lambda x_,w_,z_:np.array(c)+R@(np.array([x_,-w_,z_])*.001*s);u=.001*s
    L=[(W(0,70,-20),95*u,1.7)]+[(W(e*H.ex,82,1),21*u,1.9 if n==4 else 1.9) for e in(-1,1)]+[(W(0,98,H.zn-2),17*u,1.45),(W(0,92,H.zm),24*u,1.7)]
    # hair, brows and pupils are a shade darker; the cheek bones and the nose are rubbed
    hz=(q[:,1]<35)|(q[:,2]>74);M.C*=(1-.42*hz)[:,None] if n==4 else 1
    M.C*=(1+.85*np.exp(-(((x-H.ex)/14)**2+(q[:,2]/8)**2)**2)*(q[:,1]>62))[:,None];rg=np.hypot((q[:,0]-np.sign(q[:,0])*28.5)/.974,q[:,2]+1.5);M.C*=(1-.42*(n==3)*np.exp(-((rg-22.)/1.9)**2)*(q[:,1]>76))[:,None];ir=np.hypot(x-H.ex-H.gaze*np.sign(q[:,0]),q[:,2]-1.2);M.C*=(1-(.30*sst(6.6,5.6,ir)+.42*sst(3.4,2.4,ir))*(q[:,1]>74))[:,None];tint(M,.80 if n==3 else .84,1.25);M.lens=[(p*F.S+F.at,r_*F.S,g) for p,r_,g in L];M.P=M.P*F.S+F.at;M.dirty();return M
if __name__=='__main__':
    n=int(sys.argv[sys.argv.index('--')+1])
    if 'head' in sys.argv:save2(f'mon_tutb{n}',[(head_mesh(n),6000,1.)],150)
    elif 'body' in sys.argv:save2(f'mon_tutb{n}',[(body_mesh(n),8900,1.)],300)
    else:save2(f'mon_tutors_t{n}',[(head_mesh(n),6200,.29),(body_mesh(n),8700,.71)],445)
