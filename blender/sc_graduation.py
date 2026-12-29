"""毕业时刻: blender -b -P blender/sc_graduation.py -- [draft] part=f1,f2      builds single figures and keeps them in $GRAD_PARTS (each under a minute); parts: f1..f6 caps base
         blender -b -P blender/sc_graduation.py -- join                  puts all parts together and writes data/sculpt/mon_graduation.npz        (join=f1 -> zz_grad.npz with that part only)
Every joint is given as (px,py,Y): pixel of the photo graduation_front.jpg (crop 1000x1100+520+140 scaled 1.1) and depth Y in the plinth frame; U() puts it into the room with the photo camera
(cam -.407,-4.94,1.67, turned 4.2 deg, f 1679 px, principal point 528,559; solved from the four corners of the 2.75 m steel plinth). Creases of the gowns: sc_graduation_cloth.py."""
import sys,os,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc_agf import *
import sc_graduation_cloth as CL
CAM=np.array([-.407,-4.94,1.67]);FW=np.array([.073,.9973,0]);RT_=np.array([.9973,-.073,0]);FPX=1679.;PART=[]
PDIR=os.environ.get('GRAD_PARTS','/tmp/grad_parts')
def U(px,py,Y):
    d=FW*FPX+RT_*(px-528)+np.array([0,0,559.-py]);return CAM+d*((Y-CAM[1])/d[1])
def pix(P):d=np.asarray(P,np.float32)-A(*CAM);k=d@A(*FW);return 528+FPX*(d@A(*RT_))/k,559-FPX*d[:,2]/k
def look(yaw,pitch,roll=0):return Rz(yaw)@Rx(-pitch)@Ry(roll)
class Map:
    """a picture-sized table in photo pixels, read between the pixels"""
    def __init__(s,box,h):s.b=box;s.h=np.asarray(h,np.float32)
    def __call__(s,X,Y):
        g,w=s.h.shape;x=np.clip(X-s.b[0],0,w-1.001);y=np.clip(Y-s.b[1],0,g-1.001);i=x.astype(int);j=y.astype(int);u=x-i;v=y-j;h=s.h;return ((h[j,i]*(1-u)+h[j,i+1]*u)*(1-v)+(h[j+1,i]*(1-u)+h[j+1,i+1]*u)*v).astype(np.float32)
# ------------------------------------------------------------------ colour: near-black purple-brown in the folds, ochre and grey-green on worn ridges
TINT=dict(f1=('2a201b','7d6654'),f2=('1f191a','56494a'),f3=('1d1714','574639'),f4=('241d1c','6a5e56'),f5=('342a24','96826c'),f6=('1a1413','433630'),x=('28231f','665d51'))
def bronze(M,seed,who='x',lift=0.,H=None,soft=1.):
    """H = height of the drawn creases (metres) where known"""
    b,o=TINT[who];g_=lambda h,k:'%02x%02x%02x'%tuple(int(round(int(h[i:i+2],16)*k)) for i in(0,2,4));b,o=g_(b,.80),g_(o,.88);M.paint(b,cav=1.,edge=.30,var=.10,dark='0c0808',cs=(.004,.012),streak=.12,seed=seed);P,N=M.P,M.N
    n=Noise(seed+5,(.16,.16,.45))(P)*.6+Noise(seed+6,.05)(P)*.3;h=np.sqrt(np.mean(ln(P[M.E[:3000,0]]-P[M.E[:3000,1]])**2));q=M.lap(P,min(40,max(2,int((.011/h)**2))));cv=np.einsum('ij,ij->i',P-q,N)/.011*4   # >0 on ridges
    cv=cv*soft;cv=cv if H is None else np.where(H==0,cv,cv*.6+H*45)
    m=Noise(seed+8,.028)(P)*.6+Noise(seed+9,.013)(P)*.4;M.tone(o,np.clip(cv*1.05+.02+.12*n+.10*m+lift*.5,0,.88));M.tone('74553a',np.clip(n*.45-.22+.1*m,0,.30)*np.clip(.6+cv,0,1));M.tone('4f5a52',np.clip(Noise(seed+7,.28)(P)*.4-.22+.30*N[:,2],0,1)*.30);M.tone('0b0707',np.clip(-cv*1.5-.02,0,.92));M.tone('140f0e',np.clip(-N[:,2]*.5-.05,0,.4));return M
# ------------------------------------------------------------------ cloth
class Gown:
    """body of a gown: stations (py, xl, xr) of its outline at depth Y, half depth hd; front and back creases from height maps in photo pixels"""
    def __init__(s,name,St,Y,hd,hem,seed,ylow=0.,box=None,amp=2.0,back=20.):
        z=[];cx=[];hw=[]
        for py,a,b in St:p,q=U(a,py,Y),U(b,py,Y);z.append(p[2]);cx.append((p[0]+q[0])/2);hw.append((q[0]-p[0])/2)
        o=np.argsort(z);s.z=np.array(z)[o];s.cx=np.array(cx)[o];s.hw=np.array(hw)[o];t=np.linspace(0,1,len(hd));T=np.linspace(0,1,len(St));s.hd=np.interp(T,t,hd)[o];s.Y=Y;s.seed=seed;s.yl=ylow;s.top=s.z[-1];h=sorted(((U(a,b,Y)[0],U(a,b,Y)[2]) for a,b in hem));s.hx=np.array([q[0] for q in h]);s.hz=np.array([q[1] for q in h])
        xs=[v for _,a,b in St for v in(a,b)];ys=[v[0] for v in St];b=box or (min(xs)-12,min(ys)-10,max(xs)+12,max(p[1] for p in hem)+14);b=tuple(int(v) for v in b);L=CL.parse(CL.LINES[name]);D=np.concatenate([CL.curve(p,6) for _,p in L]) if L else np.zeros((1,2))-999
        L=[(a*amp,p) for a,p in L]+CL.crumple(b,seed,8.,38,free=lambda c:np.hypot(*(D-c).T).min()<12);L=L if name!='f6' else CL.hanging(b,seed,18,24)
        s.F=Map(b,CL.relief(L,CL.parse(CL.FLAT[name]),b,soft=1.1));bb=(int(min(xs)),int(min(ys)),int(max(xs)),int(max(p[1] for p in hem)));s.B=Map(b,CL.relief(CL.hanging(bb,seed+7,back,25),[],b,soft=1.2))
    def cen(s,z):t=np.clip((s.top-z)/max(s.top-s.z[0],.1),0,1.2);return np.interp(z,s.z,s.cx),s.Y+s.yl*t**1.5,np.interp(z,s.z,s.hw),np.interp(z,s.z,s.hd)
    def rel(s,P,v):X,Y=pix(P);w=sst(.55,-.35,v);return s.F(X,Y)*w+s.B(X,Y)*(1-w)
    def __call__(s,P):
        x,y,z=P.T;cx,cy,hw,hd=s.cen(z);a=x-cx;b=y-cy;r=np.hypot(a/hw,b/hd);k=np.hypot(a/hw**2,b/hd**2);d=r*(r-1)/np.maximum(k,1e-3);d=np.where(r<.3,-np.minimum(hw,hd)*.7,d);m=np.abs(d)<.12
        if m.any():d=d.copy();d[m]-=s.rel(P[m],(b/hd)[m])+.006*Noise(s.seed+3,(.22,.22,.5))(P[m])
        return d
    def full(s,P):
        x,y,z=P.T;d=s(P);h=np.interp(x,s.hx,s.hz)+np.where(y>s.Y+.02,.02*np.sin(x*14+s.seed),0)+.010*Noise(s.seed+9,.13)(P);i=np.maximum(d+.012,z-h-.09);d=smax(d,h-z,.004);d=smax(d,-i,.004);return smax(d,z-s.top,.05)
class Sleeve:
    """sleeve as in the photo: its outline (pixels) inflated to half depth T, open where the lip outline says so; Ys = [(px,py,Y)..] depth of its middle"""
    def __init__(s,out,lip,Ys,T,gown,seed,R=.075,thk=.011,deep=.09,back=8.,zcut=None):
        s.zc=zcut
        o=np.array(CL.parse('0 '+out)[0][1]);b=(int(o[:,0].min())-16,int(o[:,1].min())-16,int(o[:,0].max())+17,int(o[:,1].max())+17);X,Y=np.meshgrid(np.arange(b[0],b[2]+1),np.arange(b[1],b[3]+1));s.S=Map(b,CL.inside(X,Y,o)+1.0*np.sin(X*.31+seed)*np.sin(Y*.27));s.L=Map(b,CL.inside(X,Y,CL.parse('0 '+lip)[0][1])) if lip else None;w=0;v=0
        for a,c,e in Ys:q=1/((X-a)**2+(Y-c)**2+60.)**1.3;w=w+q;v=v+q*e
        s.Yc=Map(b,v/w);s.T=T;s.R=R;s.th=thk;s.dp=deep;s.g=gown;s.b=b;s.B=Map(b,CL.relief(CL.crumple(b,seed,back,34,.5),[],b,soft=1.1));y=[e for *_,e in Ys];c=[U(a,c_,e) for a,c_ in((b[0],b[1]),(b[2],b[3]),(b[0],b[3]),(b[2],b[1])) for e in(min(y)-T,max(y)+T)];s.lo=np.min(c,0)-.03;s.hi=np.max(c,0)+.03
    def __call__(s,P):
        lo,hi=P.min(0),P.max(0)
        if (lo>s.hi).any() or (hi<s.lo).any():return np.full(len(P),.2,np.float32)
        X,Y=pix(P);k=(P[:,1]-CAM[1])/FPX;out=np.maximum(np.maximum(s.b[0]-X,X-s.b[2]),np.maximum(s.b[1]-Y,Y-s.b[3]));out=np.maximum(out,0)*k;sd=s.S(X,Y)*k+out;v=(P[:,1]-s.Yc(X,Y))/s.T;u=np.maximum(1+sd/s.R,0);q=np.hypot(u,v);d=q*(q-1)/np.maximum(np.hypot(u/s.R,v/s.T),1e-3);d=np.where(q<.3,-min(s.R,s.T)*.7,d);d=np.maximum(d,sd)
        w=sst(.45,-.35,v);d=d-(s.g.F(X,Y)*w+s.B(X,Y)*(1-w))*sst(.03,-.012,sd)*(np.abs(d)<.12)
        if s.zc is not None:d=smax(d,s.zc+.010*np.sin(P[:,0]*38+s.T*99)-P[:,2],.004)
        if s.L is not None:
            l=s.L(X,Y)*k+out;hol=np.maximum(d+s.th,l-s.dp);d=smax(d,-hol,.004);d=smax(d,-np.maximum(l+.002*np.sin(X*.5),(v-.25)*s.T),.004)
        return d
# ------------------------------------------------------------------ legs and shoes
def frame_(u,b):u=unit(u);b=unit(b-u*(b@u));return np.stack([np.cross(b,u),b,u],1).astype(np.float32)
def leg(P,k,a,back,s=1.08,h=None):
    k,a=np.asarray(k,float),np.asarray(a,float);u=unit(a-k);b=unit(np.asarray(back,float)-u*(np.asarray(back,float)@u));d=limb(P,k,a,np.array([.050,.050,.043,.033,.031])*s);d=smin(d,ell(P,k+(a-k)*.32+b*.022*s,(.042*s,.042*s,.115*s),frame_(u,b)),.03)
    if h is not None:d=smin(d,limb(P,h,k,np.array([.085,.056])*s),.03)
    sd=np.cross(u,b)
    for q,r in((.034,.012),(-.034,.011)):d=smin(d,ell(P,a+sd*q*s*.8-u*.004,(r*s,r*s*1.1,.016*s),frame_(u,b)),.012)   # ankle bones
    return smin(d,ell(P,k-b*.024*s,(.030*s,.026*s,.038*s),frame_(u,b)),.02)
SOLE=[(-.026,-.052),(-.012,-.066),(.012,-.066),(.027,-.052),(.031,-.02),(.029,.02),(.034,.06),(.044,.10),(.044,.135),(.034,.165),(.014,.184),(-.008,.184),(-.028,.168),(-.040,.135),(-.041,.10),(-.032,.06),(-.027,.02),(-.030,-.02)]
def shoe(P,a,toe,up,s=1.08,kind='low',w=1.):
    """shoe on a last: a = ankle joint, toe = direction, up = away from the sole; kind low = girls' flat strapped shoe, lace = laced leather shoe, boot = laced boot"""
    f=unit(toe);u=unit(np.asarray(up,float)-f*(np.asarray(up,float)@f));x=np.cross(f,u);R=np.stack([x,f,u],1).astype(np.float32);q=((P-A(*a))@R)/s;q=q*A(1/w,1,1);X,y,z=q[:,0],q[:,1],q[:,2]+.082;o=poly2(X,y,SOLE);th=.013 if kind!='low' else .009
    H=np.interp(y,[-.07,-.045,-.01,.03,.06,.10,.14,.17,.19],[.062,.070,.080,.080,.066,.048,.039,.032,.020] if kind!='low' else [.050,.056,.052,.050,.046,.039,.033,.027,.016]);t=np.clip(X/.040,-1.3,1.3);up_=smax(o+.003+.45*np.maximum(z-.026,0),z-H*(1-.20*t*t),.018);up_=smax(up_,-z,.003);d=up_
    if kind=='low':
        d=smin(d,limb(q,(0,-.010,.02),(0,-.002,-.03),(.027,.030)),.012);d=smin(d,ell(q,(0,.035,-.028),(.030,.060,.026)),.010)   # foot in the shoe
        for c,k_ in((.022,.55),(.062,-.35)):d=d-.0020*sst(.0075,.0045,np.abs(y-c-k_*X))*(z>.02)
    else:
        m=sst(.024,.020,np.abs(X));d=d+.0022*(np.exp(-((y-.092+.9*np.abs(X))/.0035)**2)*(z>.02))-.0026*m*(np.cos(y*2*math.pi/.013)>.2)*(y>.022)*(y<.078)*(z>.03);d=smin(d,limb(q,(0,-.012,.05),(0,-.012,-.02),(.034,.040)),.01)
    sole=smax(o-.0025,np.abs(z-th/2)-th/2,.002);sole=smin(sole,smax(o-.001,np.maximum(z-.018,-z-(.006 if kind!='low' else .003)),.002)+np.where(y>-.012,.05,0),.002);d=np.minimum(d,sole)
    if kind=='boot':d=smin(d,limb(q,(0,-.012,.0),(0,-.008,.17),(.046,.056)),.02);d=d-.0035*np.sin(q[:,2]*95)*sst(-.02,.02,q[:,2])*(q[:,2]<.17)
    return d*s
# ------------------------------------------------------------------ heads
def ears(q,k=1.,W=1.):
    """large plain ears (mm, head frame): shell with a rolled rim, hollow and lobe"""
    p=np.stack([np.abs(q[:,0])-75*W,q[:,1]+6,q[:,2]+8],1)/k;c,s=math.cos(rad(28)),math.sin(rad(28));b=np.stack([p[:,0]*c+p[:,1]*s,-p[:,0]*s+p[:,1]*c,p[:,2]],1);b=b@Rx(-8)   # leans back and stands off the head
    r=np.hypot(b[:,1]/16.5,(b[:,2]-2)/29);o=smax((r-1)*17,np.abs(b[:,0]-3)-2.8,2.);rim=np.hypot((r-.86)*17,b[:,0]-6)-3.2;rim=np.where(b[:,2]>-20,rim,9.);o=smin(o,rim,2.);return smin(o,ell(b,(3,3,-24),(4.2,7.5,8)),4)*k
def face(width=1.,jaw=1.,drop=0.,smile=0.,mouth=1.,long=0.,nose=1.,cheek=0.,fem=False):
    """reshapes the kit's head: width of the whole face, jaw width, drop = opening of the mouth (mm), smile = lift of its corners (mm), mouth = its width"""
    def w_(q):
        x,w,z=q.T;z=z+np.clip(-66.5-z,0,drop) if drop else z;z=z*(1-long*sst(0,-60,z));m=np.exp(-((z+67)/13)**2)*(w>45);z=z-smile*np.clip(x/23,0,1.35)**2*m;n=np.exp(-((z+36)/12)**2)*(w>80)*np.exp(-(x/26)**2)
        k=width*(1+(jaw-1)*sst(-45,-95,z));x=x/k;x=x/(1+(mouth-1)*m)/(1+(nose-1)*n);w=w-cheek*np.exp(-((x-42)/15)**2-((z+30)/16)**2)
        if fem:z=z-4*sst(-60,-100,z)
        return np.stack([x,w,z],1)
    return w_
def strands(q,seed,ax,wl,wav=1.5,big=60):
    """0 in the furrows, 1 on the locks (broad locks with a sharp furrow between them)"""
    f=q@A(*ax)/wl*math.pi+Noise(seed+1,big)(q)*wav;return np.abs(np.sin(f))**.55
def hairfn(kind,HC,R,s,seed,Hd):
    """hair that grows out of the head: e = distance to the hairline (mm, <0 on the hair), thickness grows from the line; short cuts leave the ears free"""
    def f(P,hd=None):
        q=hframe(P,HC,R,s);x,w,z=q.T;ax=np.abs(x);lump=Noise(seed,45)(q);hd=(Hd(P) if hd is None else hd)*1000/s;sk=lambda g:hd-g;ear=27-np.sqrt(((ax-74)*.4)**2+((w+4)*1.05)**2+((z+9)*.85)**2)
        if kind=='curl':     # F1: wavy hair swept back from a high brow, tuft over the forehead, low knot
            e=np.maximum(56-z+.42*np.maximum(ax-26,0)-1.3*np.maximum(ax-56,0)+4*np.sin(x*.12+1),-99);e=np.minimum(e,np.maximum(w-12-.30*z,-44-z));S=strands(q,seed,(.15,.45,.85),21,1.8);d=smin(sk(0),ell(q,(0,-40,-10),(66,52,46)),16)-8*sst(1,-18,e)-4.5*(S-.6)-3*lump
            for c,r in(((-30,44,92),16),((-6,58,95),19),((22,50,96),17),((42,28,90),15),((-46,8,84),16)):d=smin(d,ell(q,c,(r*1.3,r,r*.75))-5*(strands(q,seed+9,(.5,.6,.5),15,1.5)-.5),4)
            return smax(d,e,2.5)*.001*s
        if kind=='bob':      # F4: straight bob, fringe to the brows
            e=np.minimum(24-z+3*np.sin(x*.21)+.05*ax,np.maximum(w-36+.14*z,-60-z));a=np.arctan2(x,w+10);k=smin(sk(5),ell(q,(0,-20,-20),(83,80,56)),24);d=k-5*sst(2,-7,e)-1.5*(np.abs(np.sin(a*9+.4*Noise(seed+1,70)(q)))**.5-.6)*sst(100,60,z)-.8*lump;return smax(d,e,4)*.001*s
        if kind=='back':     # F5: short waves combed back, small tuft over the brow
            e=np.maximum(54-z+.42*np.maximum(ax-24,0)+3*np.sin(x*.14),-99);e=np.minimum(e,np.maximum(w-2-.34*z,-40-z));e=np.maximum(e,ear);S=strands(q,seed,(.10,.50,.86),22,1.7);d=sk(0)-7.5*sst(1,-18,e)-4.2*(S-.6)-2*lump
            for c,r in(((-20,56,90),12),((4,60,92),13),((26,50,92),12)):d=smin(d,ell(q,c,(r*1.4,r,r*.75))-2.5*(S-.5),7)
            return smax(d,e,2.5)*.001*s
        if kind=='flat':     # F2: straight hair combed over, a heavy edge low on the forehead
            e=np.minimum(36-z-.10*x+2*np.sin(x*.10),np.maximum(w-12+.05*z,-30-z));e=np.maximum(e,ear);S=strands(q,seed,(.45,.25,.8),24,.8,90);d=sk(1)-5*sst(1,-10,e)-3*(S-.6)-1.5*lump;return smax(d,e,2.5)*.001*s
        e=np.minimum(60-z+.40*np.maximum(ax-36,0)+4*np.sin(x*.15+1)+2*np.sin(x*.37),np.maximum(w-6-.16*z,-34-z));e=np.maximum(e,ear);S=strands(q,seed,(.80,.35,.35),17,1.2,50);return smax(sk(0)-(1.6+5*sst(5,60,z))*sst(1,-15,e)-3.4*(S-.6)*sst(15,50,z)-2*lump*sst(40,70,z),e,2.5)*.001*s   # F3: short crop
    return f
def split(f,lo,hi,h,B_,gap=.022):
    """main mesh plus one finer mesh for every ball (centre, radius, mesh width); an earlier ball leaves out the later ones, so that a face lies inside a head"""
    def m(P,i):
        d=f(P)
        if i>=0:d=np.maximum(d,ln(P-A(*B_[i][0]))-B_[i][1])
        for c,r,_ in B_[i+1:]:
            if not far(P,c,r+.05):d=np.maximum(d,r-gap-ln(P-A(*c)))
        return d
    o=[sculpt(lambda P:m(P,-1),lo,hi,h)]
    for i,(c,r,k) in enumerate(B_):c=np.asarray(c,float);o.append(sculpt(lambda P:m(P,i),c-r,c+r,k))
    return o
def pers(name,seed,eyes,yaw,pitch,roll,s,shape,hair,neck,gown,sleeves,arms,legs,q,bs=1.06,nr=(.066,.056,.056),collar=True,mouth=None,extra=None,ek=1.,width=1.,lips=False,brow=0.,smile=None):
    """eyes = pixel and depth of the point between the eyes, s = scale of the head, bs = of the body"""
    R=look(yaw,pitch,roll);HC=U(*eyes)-R@(np.array([0,-.080,0])*s);Hd=head(HC,R,s,warp=shape);Hf=hairfn(hair,HC,R,s,seed,Hd);nk=U(*neck);up=R@np.array([0,0,1.]);fwd=R@np.array([0,-1.,0]);nt=HC-up*.052*s-fwd*.018*s;balls_=[(HC-[0,0,.065],.240,.0034),(HC+fwd*.070*s-up*.030*s,.100*s,.0017)];HF=[];fr=unit(np.array([fwd[0]*.6,fwd[1]-.3,0]));sd=np.array([-fr[1],fr[0],0])
    for a in arms:
        if a.get('hand') is None:continue
        w=U(*a['w']);al=np.asarray(U(*a['tip'])-w if len(a['tip'])==3 else a['tip'],float);HF.append(hand(w,unit(al),a['palm'],a['hand'],bs*1.04,curl=a.get('curl',(14,16,12)),spread=a.get('spread',1.8),thumb=a.get('thumb',0)));balls_.append((w+unit(al)*.095,.118,.0026))
    if extra:balls_+=extra[1]
    nb=len(balls_)
    for l in legs:   # ankle joints; flat feet stand on the slab (top .434)
        a=U(*l['an']);l['A']=np.array([a[0],a[1],.434+.081*bs*l.get('s',1.)]) if l['up'][2]>.9 else a
    def f(P):
        lo,hi=P.min(0),P.max(0);d=gown.full(P)
        for S in sleeves:d=smin(d,S(P),.018)
        n_=limb(P,nk-[0,0,.03],nt,np.array(nr)*bs)
        if not far(P,nt,.2):
            for t in(-1,1):n_=smin(n_,limb(P,nk+fr*.052*bs+sd*t*.012,HC+R@np.array([t*.062,.012,-.045])*s,(.008,.012)),.022)   # the two cords of the neck
        d=smin(d,n_,.004)
        if collar and not far(P,nk,.25):   # standing shirt collar, open in front
            q_=P-A(*nk);u,v,z=q_@A(*sd),q_@A(*fr),q_[:,2];c=smax(limb(P,nk-[0,0,.05]+fr*.010,nk+[0,0,.06]+fr*.010,(.098,.084)),z-.030+.35*np.maximum(v,0),.003);c=smax(c,-(limb(P,nk-[0,0,.06]+fr*.010,nk+[0,0,.09]+fr*.010,(.088,.074))),.002);c=smax(c,-(np.abs(u)-.008-.55*np.maximum(.050-z-.3*v,0))-9*(v<0),.003);d=smin(d,c,.003)
        if not far(P,HC,.27):
            h_=Hd(P)
            if mouth is not None and not far(P,HC,.24):
                qh=hframe(P,HC,R,s);dr,hw=mouth;h_=smax(h_,-ell(qh,(0,88,-66.5-dr*.5),(hw,26,dr*.62+.6))*.001*s,.0016)
                if dr>5:h_=np.minimum(h_,smax(ell(qh,(0,72,-66.5),(hw*.9,13,20)),np.abs(qh[:,2]+68)-2.6,1.)*.001*s)   # upper teeth
            hf=Hf(P,h_)
            if hair in('short','flat','back','curl') and not far(P,HC,.2):h_=smin(h_,ears(hframe(P,HC,R,s),ek,width)*.001*s,.003)
            if lips and not far(P,HC+fwd*.09*s,.09):
                qh=hframe(P,HC,R,s);dr=mouth[0];X_=np.linspace(-1,1,7);u_=np.stack([X_*27,95-17*X_**2,-61-8*X_**2+1.2*np.abs(X_)],1);l_=np.stack([X_*26,91-15*X_**2,-66.5-dr-3+16*X_**2],1);g=smin(chain(qh,u_,[2.6,3.8,4.6,4.4,4.6,3.8,2.6],3),chain(qh,l_,[2.2,3.8,4.8,5.0,4.8,3.8,2.2],3),1.);h_=smin(h_,g*.001*s,.002)
            if smile is not None and not far(P,HC+fwd*.09*s,.09):   # closed lips, corners lifted by 'smile' mm
                qh=hframe(P,HC,R,s);X_=np.linspace(-1,1,7);W_=25*width;u_=np.stack([X_*W_,93.5-15*X_**2,-63.6-2.6*X_**2+smile*X_**2+.8*(np.abs(X_)>.2)*(np.abs(X_)<.5)],1);l_=np.stack([X_*W_*.92,92-14*X_**2,-71.2+4.6*X_**2+smile*X_**2],1);h_=smin(h_,ell(qh,(0,76,-67),(30,13,15))*.001*s,.010);h_=smin(h_,np.minimum(chain(qh,u_,[1.2,2.6,3.5,3.3,3.5,2.6,1.2],2),chain(qh,l_,[1.2,3.0,4.3,4.6,4.3,3.0,1.2],2))*.001*s,.0025)
            d=smin(d,h_,.010);d=smin(d,hf,.0015)
        for a in arms:
            E,W=U(*a['e']),U(*a['w'])
            if far(P,(E+W)/2,np.linalg.norm(E-W)/2+.15):continue
            d=smin(d,limb(P,E,W+unit(E-W)*.03,np.array([.046,.045,.034,.026])*bs*a.get('k',1.)),.003)
        for h in HF:d=smin(d,h(P),.008)
        for l in legs:
            if lo[2]>1.45:break
            K,An,H=U(*l['kn']),l['A'],U(*l['hp'])
            if l['k']=='bare':d=smin(d,leg(P,K,An,l.get('back',(0,1,0)),bs,h=H),.004)
            elif l['k']=='sl':d=smin(d,l['S'](P),.004)
            else:
                c=.006*Noise(seed+31,(.10,.10,.28))(P);b=l.get('w',1.);e=P[:,2]-An[2];c=c+.006*np.sin(e*95+4*Noise(seed+4,.1)(P))*sst(.20,.05,e);d=smin(d,smax(limb(P,H,K,(.098*b,.084*b))-c,-P[:,2],.01),.01);d=smin(d,smax(limb(P,K,An+[0,0,-.02],(.084*b,.074*b,.074*b))-c,An[2]-.05-P[:,2],.006),.006)
        if extra:d=extra[0](P,d)
        return d
    G=gown;pts=[U(*a[k]) for a in arms for k in('e','w')]+[HC]+[U(*l[k]) for l in legs for k in('kn','an')]+[v for S in sleeves for v in(S.lo+.05,S.hi-.05)];lo=np.min(pts,0)-.24;hi=np.max(pts,0)+.20;lo[0]=min(lo[0],(G.cx-G.hw).min()-.08);hi[0]=max(hi[0],(G.cx+G.hw).max()+.08);lo[1]=min(lo[1],G.Y+min(G.yl,0)-G.hd.max()-.08);hi[1]=max(hi[1],G.Y+max(G.yl,0)+G.hd.max()+.08);lo[2]=max(.40,lo[2])
    Ms=split(f,lo,hi,.0062,balls_)
    for l in legs:   # every shoe is a mesh of its own, the joint lies at its opening
        a=l['A'];c=a+unit(l['toe'])*.05*bs;Ms.append(sculpt(lambda P:shoe(P,a,l['toe'],l['up'],bs*l.get('s',1.),l.get('shoe','low'),l.get('w_',1.)),c-.23,c+.23,.0034));print('  shoe',name,'lowest',round(Ms[-1].P[:,2].min(),3),'(slab .434)')
    for i,M in enumerate(Ms):
        for j_,(c_,r_,_) in enumerate(balls_ if i<=nb else []):   # neighbouring meshes cross each other inside a 22 mm ring instead of ending in a step
            dd=ln(M.P-np.asarray(c_))
            e_=.0014 if j_==0 else .0009
            if j_+1==i:M.disp(-e_*sst(r_-.022,r_-.002,dd))
            elif j_+1>i:M.disp(-e_*sst(r_-.002,r_-.022,dd)*(dd>r_-.05))
        if i!=2:M.disp(.0006*Noise(seed,.03)(M.P))
        hh_=None
        if i<2:X_,Y_=pix(M.P);hh_=G.F(X_,Y_)*(M.N@unit(CAM-M.P.mean(0))>.1)*(M.P[:,1]<G.Y+.02 if i else 1)*(np.abs(np.minimum.reduce([G(M.P)]+[S(M.P) for S in sleeves]))<.02)
        bronze(M,seed,name,.25 if i==2 else .15 if 2<i<=nb else 0,hh_,.28 if i==2 else 1.)
        if i in(1,2):
            hh=Hf(M.P)<.003;M.tone('140e0c',hh*dict(curl=.45,short=.4,flat=.15).get(hair,.05));qh=hframe(M.P,HC,R,s);qs=shape(np.stack([np.abs(qh[:,0]),qh[:,1],qh[:,2]],1));x,w,z=qs.T;fr_=(w>40)&~hh
            M.tone('120c0a',fr_*np.clip(np.exp(-(((x-31)/19)**2+((z+1)/8)**2))*(.22 if lips else .34),0,1));M.tone('0c0707',fr_*np.exp(-((z+66.5-.0046*x*x)/3.0)**2)*sst(27,18,x)*(0 if lips else .5));M.tone('150e0c',fr_*np.exp(-((z-17-brow-.02*x+.006*(x-30)**2)/3.4)**2)*sst(8,14,x)*sst(58,48,x)*.32)
            if i==2:M.keep=.04+.40*np.clip(np.maximum.reduce([np.exp(-((x-31)/22)**4-((z+1)/11)**4),np.exp(-(x/28)**4-((z+68+(4 if mouth and mouth[0]>5 else 0))/(17 if mouth and mouth[0]>5 else 13))**4),.8*np.exp(-(x/20)**4-((z+34)/16)**4)])*fr_,0,1)
            if mouth and mouth[0]>5:M.tone('080505',(ell(qh,(0,86,-66.5-mouth[0]*.5),(mouth[1]+1,30,mouth[0]*.62+1.5))<0)*(qh[:,1]<88)*.8)
        if i==1:qh=hframe(M.P,HC,R,s);M.keep=.06+.34*np.clip(hh*sst(-90,20,qh[:,1])+(qh[:,2]<-150)*(M.N@unit(CAM-HC)>0)+(ears(qh,ek,width)<1),0,1)
        if i==0 or i>nb:
            z_=min(h[1] for h in zip(G.hx,G.hz));M.tone('17100c',(np.minimum.reduce([G.full(M.P)]+[S(M.P) for S in sleeves])>.012)*(M.P[:,2]<z_+.35)*.42)
        if i==0 or i>nb:
            for l in legs:M.tone('4c8074',np.clip(1.15-ln(M.P-l['A']-np.array([0,.03,.03]))/.12,0,1)*l.get('green',0.))
        if i==0:
            v=unit(CAM-np.array([M.P[:,0].mean(),M.P[:,1].mean(),1.67]));M.keep=.07+.40*sst(-.35,.25,M.N@v)*(sst(1.55,1.85,M.P[:,2]) if name=='f3' else .3 if name=='f6' else 1)
        M.cls=(name,min(i,3) if i<=nb else 4);PART.append(quota(M,(q[i] if i<4 else q[3]) if i<=nb else q[4]))
def cap(c,n,turn,tas=None,seed=1,s=1.,depth=.10,bend=.0,axes=None,q=520):
    """mortar board: centre of the board, its upper normal, turn of the square (or its two half sides 'axes'); round skull cap under it"""
    c=np.asarray(c,float);h=.165*s
    if axes is None:n=unit(n);x=np.cross([0,-1.,0],n) if abs(n[1])<.95 else np.array([1.,0,0]);x=unit(x);y=np.cross(n,x);t=rad(turn);X=x*math.cos(t)+y*math.sin(t);Y=np.cross(n,X)
    else:X=unit(axes[0]);n=unit(np.cross(X,axes[1]));Y=np.cross(n,X)
    R=np.stack([X,Y,n],1).astype(np.float32)
    def f(P):
        q=(P-A(*c))@R;z=q[:,2]+bend*(q[:,0]**2-q[:,1]**2*.6)*3+.005*Noise(seed,.2)(P);p=np.stack([q[:,0],q[:,1],z],1);d=rbox(p,(0,0,0),(h,h,.0075),.003);r=np.hypot(q[:,0],q[:,1]);d=smin(d,ell(p,(0,0,.010),(.014,.014,.010)),.003);e=np.maximum(np.abs(q[:,0]),np.abs(q[:,1]));d=d-.002*sst(h-.022,h-.016,e)
        k=smax(smax(r-(.084+.010*np.clip(-z/depth,0,1))*s-.004*np.sin(np.arctan2(q[:,1],q[:,0])*5+seed),-z-depth-.006*np.sin(np.arctan2(q[:,1],q[:,0])*2+seed),.006),z,.004);k=smax(k,-smax(r-(.074+.010*np.clip(-z/depth,0,1))*s,z+.02,.004),.003);d=smin(d,k,.006)
        if tas is not None:T=np.array([c]+[np.asarray(v,float) for v in tas]);T=spline(T,10);d=smin(d,chain(P,T,np.interp(np.linspace(0,1,10),[0,.75,.8,1],[.007,.008,.019,.016]),.006),.003)
        return d
    E_=[c-.27,c+.27]+([np.asarray(v)-.04 for v in tas]+[np.asarray(v)+.04 for v in tas] if tas is not None else []);M=sculpt(f,np.min(E_,0),np.max(E_,0),.0042);M.disp(.0009*Noise(seed+3,.03)(M.P));bronze(M,seed+60,'x');M.cls='caps';PART.append(quota(M,q))
dz=lambda *a:np.array(a,float)
def f1():
    G=Gown('f1',[(376,226,276),(390,202,322),(408,197,342),(435,200,350),(470,207,356),(500,212,362),(540,217,366),(565,220,372),(585,221,398),(610,222,412),(650,226,414),(690,234,416),(715,238,408),(740,238,398),(810,238,390)],-.10,[.07,.12,.135,.145,.155,.160,.165,.17,.18,.19,.195,.19],[(225,752),(238,766),(262,794),(290,804),(316,790),(330,762),(345,742),(372,724),(398,716),(425,690)],11,ylow=.05,box=(70,255,430,825))
    R_=Sleeve('150,272 165,277 178,290 180,303 162,328 154,350 151,366 166,374 190,390 215,400 225,440 214,502 205,495 185,478 160,456 130,426 104,400 87,366 80,334 92,326 102,308 113,284 135,283','150,272 165,277 178,290 180,303 160,324 135,330 118,341 105,343 84,333 92,326 102,308 113,284 135,283',[(208,432,-.08),(150,400,-.09),(118,350,-.10),(145,290,-.11)],.082,G,12)
    L_=Sleeve('312,320 328,312 342,300 352,285 368,283 385,294 383,330 377,385 366,440 340,455 318,430 322,388 330,364 340,352 328,347 316,337','312,320 328,312 342,300 352,285 361,290 357,305 345,318 333,331 322,335',[(330,415,-.07),(355,350,-.10),(335,320,-.15)],.080,G,13)
    kn=lambda P,d:d if far(P,U(203,367,.0),.12) else smin(d,ell(P,U(204,366,.0),(.052,.046,.040))+.006*np.abs(np.sin(P[:,0]*150+P[:,2]*70+3*Noise(5,.06)(P))),.012)
    pers('f1',11,(237,312,-.19),38,34,-4,1.10,face(.97,.93,2.,4.5,1.12,fem=True,cheek=1),'curl',(250,383,-.12),G,[R_,L_],[dict(e=(122,362,-.10),w=(146,246,-.16),tip=(112,204,-.20),hand='R',palm=(.25,-.75,.6),curl=(10,14,10),spread=2.4,thumb=-8,k=.95),dict(e=(350,312,-.10),w=(268,259,-.28),tip=(243,212,-.36),hand='L',palm=(-.3,-.9,.1),curl=(6,10,8),spread=2.6,thumb=-10,k=.95)],
        [dict(k='bare',hp=(290,700,-.05),kn=(275,806,-.02),an=(146,878,.20),toe=dz(-.02,.05,-1),up=dz(.45,-1,0),back=(0,.4,1)),dict(k='bare',hp=(335,690,-.08),kn=(332,800,-.18),an=(272,922,-.16),toe=dz(.42,-.30,-.85),up=dz(.55,-.75,.30),back=(-.2,1,0))],(5700,1650,1750,450,330),ek=1.,brow=2,smile=5.,extra=(kn,[]))
def f2():
    G=Gown('f2',[(374,396,438),(390,376,460),(415,366,474),(440,362,480),(500,360,494),(560,362,510),(620,364,520),(700,366,530),(780,368,538)],.05,[.075,.125,.145,.155,.165,.175,.185],[(350,772),(400,778),(440,770),(474,722),(500,738),(522,745),(552,690)],23,box=(350,370,560,795))
    A_=Sleeve('448,392 470,398 486,412 502,445 516,482 531,505 534,528 526,542 508,538 494,530 482,520 470,492 458,450',None,[(462,412,.03),(495,470,-.02),(514,525,-.16)],.075,G,24)
    T1=Sleeve('358,740 412,740 412,800 405,880 401,922 408,955 408,1010 340,1010 342,942 345,900 352,840 357,790',None,[(385,760,.03),(375,950,-.05)],.080,G,25,back=8,zcut=U(375,962,-.05)[2]);T2=Sleeve('410,740 464,740 462,830 458,900 468,932 468,990 396,990 398,920 405,890 411,830',None,[(440,760,.06),(432,930,.10)],.080,G,26,back=8,zcut=U(430,944,.10)[2])
    pers('f2',23,(424,327,-.08),24,-3,2,1.17,face(1.05,1.04,0,0,1.05,nose=1.12),'flat',(417,387,.02),G,[A_],[dict(e=(500,470,-.02),w=(515,532,-.20),tip=dz(0,0,1))],
        [dict(k='sl',S=T1,hp=(392,720,.05),kn=(382,850,-.0),an=(376,950,-.05),toe=dz(.02,-1,-.02),up=dz(0,0,1),shoe='lace',s=1.16,w_=1.12),dict(k='sl',S=T2,hp=(440,720,.05),kn=(436,840,.05),an=(430,926,.10),toe=dz(.72,-.68,-.02),up=dz(0,0,1),shoe='lace',s=1.16,w_=1.12)],(4800,1450,1800,850,380),nr=(.074,.066,.066),ek=1.1,width=1.05,smile=.5,extra=(scroll,[((U(514,560,-.24)),.105,.0026)]))
def scroll(P,d):
    a,b=U(462,505,-.20),U(569,608,-.30)
    if far(P,(a+b)/2,.38):return d
    u=unit(b-a);q=P-A(*a);t=q@A(*u);r=ln(q-t[:,None]*A(*u));L=np.linalg.norm(b-a);R0=.031;an=smax(r-R0,np.abs(t-L/2)-L/2,.002);an=smax(an,-smax(r-R0+.007,np.minimum(t-.03,L-t-.03),.002),.002);v=unit(CAM-a);e1=unit(np.cross(u,v));e1=e1 if e1[2]>0 else -e1;e2=unit(np.cross(e1,u));e2=e2 if e2@v>0 else -e2;c=lambda t_,g,ro:a+u*t_+(e1*math.cos(rad(g))+e2*math.sin(rad(g)))*ro
    t0=float((U(514,560,-.24)-a)@u);H=None   # four fingers closed round the roll, the back of the hand comes from the sleeve above
    for i,(o,l) in enumerate(((-.034,1.),(-.0115,1.06),(.0115,1.),(.033,.88))):
        tt=t0+o;K=[c(tt+.004,-8,R0+.024),c(tt,42,R0+.017),c(tt-.001,98,R0+.010),c(tt-.001,98+58*l,R0+.008)];g=chain(P,K,(.0125,.0122,.0112,.0090),.004);g=smin(g,ell(P,K[1],(.0125,.0125,.0125)),.004);H=g if H is None else smin(H,g,.0025)
    w=U(515,530,-.19);bk=un([limb(P,w,c(t0+o,-12,R0+.022),(.026,.0155)) for o in(-.032,-.011,.011,.030)],.012);bk=smin(bk,limb(P,w,c(t0-.055,70,R0+.010),(.020,.0115)),.012);H=smin(H,bk,.007);return np.minimum(smin(d,H,.004),an)
def f3():
    G=Gown('f3',[(339,510,550),(355,478,596),(378,466,606),(400,462,606),(460,458,602),(540,460,594),(640,462,596),(750,462,604)],.42,[.075,.12,.145,.155,.165,.18,.19],[(455,745),(530,752),(610,742)],37,box=(355,160,720,765))
    L_=Sleeve('372,196 372,182 388,176 405,173 432,179 468,203 481,214 480,250 477,290 471,330 476,362 500,392 498,440 470,440 455,420 440,384 439,342 425,310 416,281 418,246 396,226','376,184 405,175 432,181 464,204 442,199 410,189',[(478,400,.42),(450,300,.38),(430,195,.30)],.085,G,38)
    R_=Sleeve('570,430 578,385 582,330 592,295 605,260 608,215 612,198 625,195 640,211 665,225 690,225 701,238 698,262 681,290 661,320 646,350 633,385 625,420 610,446 585,450','612,198 625,195 640,211 665,225 690,225 662,234 648,250 630,264 618,250 611,225',[(598,390,.42),(640,300,.36),(670,235,.30)],.088,G,39)
    pers('f3',37,(526,287,.24),1,13,0,1.18,face(1.08,1.02,17.,2.5,1.18,nose=1.12,cheek=2),'short',(528,354,.41),G,[L_,R_],[dict(e=(446,262,.36),w=(424,186,.30),tip=(422,130,.28),hand='R',palm=(.1,-.7,.6),curl=(20,24,16),spread=2.2,thumb=-4),dict(e=(655,270,.36),w=(690,205,.28),tip=(728,150,.24),hand='L',palm=(-.45,-.85,.2),curl=(12,16,10),spread=1.6)],
        [dict(k='tr',hp=(495,720,.42),kn=(484,810,.42),an=(478,902,.42),toe=dz(-.05,-1,-.03),up=dz(0,0,1),shoe='boot',w=.80),dict(k='tr',hp=(575,720,.42),kn=(590,810,.44),an=(600,898,.48),toe=dz(.25,-1,-.03),up=dz(0,0,1),shoe='boot',w=.80)],(3900,1400,1900,450,120),nr=(.080,.072,.070),mouth=(17.,23),ek=1.15,width=1.08,lips=True,brow=3)
def f4():
    G=Gown('f4',[(400,640,684),(416,622,704),(436,612,724),(455,606,732),(490,602,735),(530,596,736),(590,584,735),(650,574,730),(700,562,726),(760,558,722)],-.05,[.07,.115,.135,.15,.16,.17,.175,.18],[(550,742),(600,748),(630,752),(650,740),(690,737),(728,735)],41,box=(535,385,745,765),amp=1.6)
    R_=Sleeve('602,448 590,488 574,552 560,605 551,648 572,646 592,655 610,650 618,610 620,550 622,490 616,455','551,648 572,646 592,655 610,650 608,662 552,662',[(606,470,-.05),(585,570,-.08),(578,650,-.12)],.078,G,42);L_=Sleeve('716,430 732,436 738,480 738,560 734,640 716,646 706,600 706,520 708,450','706,640 734,640 734,660 706,660',[(722,450,-.03),(722,640,.0)],.070,G,43)
    pers('f4',41,(661,369,-.17),-11,-3,3,1.05,face(1.,.92,0,1.5,.95,fem=True),'bob',(660,413,-.06),G,[R_,L_],[dict(e=(582,575,-.07),w=(577,650,-.13),tip=dz(.20,-.05,-1),hand='R',palm=(1,.2,0),curl=(18,22,14),spread=.8,thumb=10,k=.9),dict(e=(724,570,.0),w=(716,650,-.02),tip=dz(-.15,.1,-1),k=.9)],
        [dict(k='bare',hp=(610,700,-.05),kn=(604,810,-.08),an=(592,934,-.02),toe=dz(-.72,-.70,-.03),up=dz(0,0,1)),dict(k='bare',hp=(686,700,-.05),kn=(694,808,-.10),an=(703,944,-.06),toe=dz(.0,-1,-.03),up=dz(0,0,1))],(4600,1500,1750,300,330),smile=2.)
def f5():
    G=Gown('f5',[(371,800,854),(388,776,876),(410,764,884),(440,748,888),(480,738,886),(520,732,896),(552,724,914),(575,718,908),(596,714,936),(612,712,950),(640,711,940),(665,712,926),(690,713,918),(715,716,905),(740,722,880),(770,726,865)],-.10,[.07,.12,.135,.145,.155,.165,.18,.19,.19,.18],[(708,690),(722,734),(738,738),(757,756),(790,764),(820,758),(842,742),(860,722),(880,716),(905,728),(935,650),(955,620)],53,ylow=.05,box=(690,235,1072,775))
    L_=Sleeve('866,398 880,366 900,336 916,324 912,290 925,280 950,275 985,284 1010,273 1040,261 1053,254 1050,288 1030,300 1010,330 990,362 960,392 920,426 888,462 868,450','916,324 912,290 925,280 950,275 985,284 1010,273 1040,261 1053,254 1046,276 1000,291 960,295 930,304 922,326',[(880,415,-.08),(945,335,-.10),(1030,280,-.12)],.078,G,54)
    R_=Sleeve('734,336 738,324 755,305 770,288 790,267 802,268 808,285 802,310 800,335 796,360 790,385 775,430 758,455 738,472 732,420 740,375 744,350','755,305 770,288 790,267 802,268 800,280 780,293 764,308',[(770,410,-.05),(762,345,-.02),(785,285,.0)],.080,G,55)
    pers('f5',53,(806,313,-.24),-60,24,2,1.24,face(1.0,.95,3.,5.,1.12,fem=True,cheek=2),'back',(826,377,-.09),G,[L_,R_],[dict(e=(950,318,-.10),w=(992,236,-.14),tip=(1040,198,-.18),hand='L',palm=(-.2,-.3,.9),curl=(10,14,10),spread=2.0,thumb=-6,k=.95),dict(e=(772,325,-.0),w=(762,268,.0),tip=(772,232,.0),hand='R',palm=(.7,-.6,.2),curl=(20,24,16),spread=1.4,k=.95)],
        [dict(k='bare',hp=(772,700,-.10),kn=(772,800,-.18),an=(829,916,-.18),toe=dz(-.42,-.30,-.85),up=dz(-.50,-.75,.35),back=(.3,1,0)),dict(k='bare',hp=(815,690,-.06),kn=(824,790,-.06),an=(885,890,.10),toe=dz(.0,-.05,-1),up=dz(-.45,-1,0),back=(0,.6,.8),green=.75)],(5700,1650,1750,450,330),ek=1.12,brow=2,smile=4.)
def f6():
    G=Gown('f6',[(366,318,368),(380,292,396),(420,286,402),(520,288,404),(640,290,410),(755,288,412)],.38,[.07,.115,.135,.15,.165,.18],[(280,745),(420,748)],67)
    A_=Sleeve('300,300 316,262 334,250 352,262 356,300 350,350 340,400 312,410 300,360',None,[(325,390,.36),(330,270,.26)],.07,G,68)
    pers('f6',67,(338,312,.44),150,10,0,1.08,face(1.,.95,fem=True),'curl',(342,372,.36),G,[A_],[dict(e=(322,290,.30),w=(330,236,.24),tip=(322,190,.20),hand='L',palm=(.2,-.8,.1),curl=(40,44,24),spread=.8,thumb=14)],
        [dict(k='tr',hp=(320,720,.38),kn=(330,810,.36),an=(334,898,.36),toe=dz(0,-1,-.02),up=dz(0,0,1),w=.72,shoe='lace'),dict(k='tr',hp=(380,720,.38),kn=(384,810,.38),an=(392,898,.40),toe=dz(0,-1,-.02),up=dz(0,0,1),w=.72,shoe='lace')],(1500,450,100,350,60),collar=False)
def caps():                                                              # three boards moved 5-9 cm so that they rest on the fingertips, a casting cannot hover
    cap(U(148,132,-.24)+dz(-.02,.03,-.02),(.02,.62,.78),45,seed=1,tas=[v+dz(-.02,.03,-.02) for v in(U(185,150,-.33),U(196,200,-.33))],bend=.12)
    cap(U(320,168,.16),(-.28,-.90,.30),14,seed=2,tas=[U(296,188,.10),U(268,176,.06),U(262,132,.05)],depth=.07,s=.92)
    cap(U(418,62,.26)+dz(-.03,0,-.088),(.12,.22,.95),30,seed=3,tas=[v+dz(-.03,0,-.088) for v in(U(395,42,.15),U(372,26,.12),U(340,30,.12))],bend=.10)
    # the cap over the right girl: an oblique diamond (corners read off the photo), its hollow turned to the viewer, the fingers inside
    a,b,c=U(772,184,.16),U(834,171,-.09),U(885,265,-.03);cap((a+c)/2,None,0,seed=4,s=.95,depth=.085,axes=(b-a,c-b));cap(U(1012,126,-.18)+dz(0,-.04,-.072),(-.36,.10,.92),28,seed=5,bend=.05)
    w=U(824,272,.02);al=unit(U(806,222,.03)-w);h=hand(w,al,(.1,-.9,.2),'R',1.10,curl=(22,26,18),spread=1.8,thumb=4);b=U(812,330,.10);M=sculpt(lambda P:smin(h(P),limb(P,b,w,(.045,.030)),.008),w-[.2,.2,.35],w+[.2,.25,.2],.004);bronze(M,77,'x',.1);M.cls='caps';PART.append(quota(M,600))
def base():
    X,Y=1.375,.75;H=.32
    def sheet(o,u,v,nu,nv):o,u,v=map(np.asarray,(o,u,v));g=np.linspace(0,1,nu+1)[:,None,None]*u+np.linspace(0,1,nv+1)[None,:,None]*v+o;return grid(g)
    for o,u,v,a,c in(((-X,-Y,0),(2*X,0,0),(0,0,H),40,5),((X,-Y,0),(0,2*Y,0),(0,0,H),14,4),((X,Y,0),(-2*X,0,0),(0,0,H),20,3),((-X,Y,0),(0,-2*Y,0),(0,0,H),14,4),((-X,-Y,H),(2*X,0,0),(0,2*Y,0),30,15)):
        M=sheet(o,u,v,a,c);n=np.cross(u,v)
        if M.N.mean(0)@n<0:M=Mesh(M.P,M.F[:,::-1])
        p=M.P;n1=Noise(3,(.5,.5,.5))(p);n2=Noise(4,(.07,.07,.8))(p);M.C=np.tile(lin('231e1b'),(len(p),1));M.tone('1d1b1c',np.clip(.4+.5*n1,0,.85))
        if n[2]>0:
            f=np.interp(p[:,0],[-1.3,-.55,-.25,.25,.55,1.3],[-.62,-.60,-.42,-.40,-.52,-.60]);e=np.exp(-((p[:,1]-f)/.075)**2);M.tone('4a4038',np.full(len(p),.5));M.tone('c98a1c',np.clip(e*(.75+.45*Noise(9,(.35,.2,.2))(p)),0,.9));M.tone('7a4a26',np.clip(np.exp(-((p[:,1]+.72)/.05)**2)*.2+(np.abs(p[:,0])>1.28)*.25,0,.4))
        else:M.tone('5a3a22',np.clip(n2*.4-.22,0,.3));M.tone('8a4a1c',np.exp(-(H-p[:,2])*60)*.08);M.tone('7a3d18',np.exp(-((p[:,0]-.86)/.035)**2)*(p[:,1]<-.7)*.6)
        M.cls=('base',o[2]>0,str(n.round(1)));PART.append(quota(M,len(M.F)+4))
    def G(px,py,z):   # point of the photo on the level z
        d=FW*FPX+RT_*(px-528)+np.array([0,0,559.-py]);p=CAM+d*((z-CAM[2])/d[2]);return p[0],p[1]
    fr=[(72,1086),(200,1083),(320,1080),(385,1062),(440,1047),(540,1044),(640,1046),(720,1062),(800,1074),(1032,1070)];tp=[(92,1041),(205,1038),(312,1034),(382,1014),(442,1000),(540,996),(640,999),(722,1012),(802,1022),(1012,1019)]
    F0=np.array([(*G(x,y,H),H) for x,y in fr]);F1=np.array([(*G(x,y,.434),.434) for x,y in tp]);dy=[.84,.88,.93,.96,.95,.93,.95,.96,.93,.84];B1=np.array([(p[0]*.985,p[1]+d,p[2]) for p,d in zip(F1,dy)]);B0=np.array([(p[0]*1.01,p[1]+.05,H) for p in B1])
    def dens(L,n=6):   # denser, the bends a little rounded
        L=np.asarray(L);t=np.linspace(0,len(L)-1,(len(L)-1)*n+1);q=np.stack([np.interp(t,np.arange(len(L)),L[:,k]) for k in range(3)],1)
        for _ in range(3):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        return q
    def loft(a,b,nv,sd,col,up):
        t=np.linspace(0,1,nv+1)[None,:,None];M=grid(a[:,None]*(1-t)+b[:,None]*t);M=M if M.N.mean(0)@np.array(up,float)>0 else Mesh(M.P,M.F[:,::-1]);p=M.P;M.C=np.tile(lin(col),(len(p),1));s=Noise(sd,(.06,.06,.5))(p) if up[2]==0 else Noise(sd,(.45,.12,.3))(p)
        M.tone('5f6b70',np.clip(s*.22+(.12 if up[2] else -.02),0,.4));M.tone('24231f',np.clip(-Noise(sd+1,(.13,.13,.25))(p)*.3-.05,0,.4));M.tone('5a5233',np.clip(Noise(sd+2,.22)(p)*.35-.2,0,.3));M.cls=('slab',sd);PART.append(quota(M,len(M.F)+4))
    f0,f1_,b1,b0=map(dens,(F0,F1,B1,B0));loft(f0,f1_,5,21,'4b4d45',(0,-1,0));loft(b0,b1,2,22,'33352f',(0,1,0));loft(f1_,b1,7,23,'6d7475',(0,0,1));e=lambda a,b:np.linspace(a,b,9);loft(e(F0[0],B0[0]),e(F1[0],B1[0]),3,24,'4b4d45',(-1,0,0));loft(e(F0[-1],B0[-1]),e(F1[-1],B1[-1]),3,25,'4b4d45',(1,0,0))
def merge(L):
    """one mesh out of several with the same density (fewer parts = a far level that keeps its budget)"""
    if len(L)==1:return L[0]
    o=np.cumsum([0]+[len(m.P) for m in L]);M=Mesh(np.concatenate([m.P for m in L]),np.concatenate([m.F+k for m,k in zip(L,o)]));M.C=np.concatenate([m.C for m in L]);M.cls=L[0].cls;return quota(M,sum(m.q for m in L))
ALL=dict(f1=f1,f2=f2,f3=f3,f4=f4,f5=f5,f6=f6,caps=caps,base=base)
if __name__=='__main__':
    os.makedirs(PDIR,exist_ok=True);o=[a for a in sys.argv if a.startswith('part=')];j=[a for a in sys.argv if a.startswith('join')];pk=lambda k:f'{PDIR}/{k}{"_d" if DRAFT else ""}.pkl'
    if o:
        for k in(o[0][5:].split(',') if o[0]!='part=all' else ALL):
            PART.clear();ALL[k]();S=[(m.P.astype('f4'),m.F.astype('i4'),m.C.astype('f4'),m.q,m.cls,getattr(m,'keep',None)) for m in PART if isinstance(m,Mesh)];pickle.dump(S,open(pk(k),'wb'));print('PART',k,sum(s[3] for s in S),round(time.time()-t0,1),'s',flush=True)
    if j:
        def far_level(n,nf):
            """the distance level: one closed skin round the near level of the figures and caps, then few triangles; the base keeps its own"""
            from sckit import _normals,_edges
            f=DIR+n+'.npz';z=dict(np.load(f));P,F,C=z['P1'].astype(float),z['F1'],z['C1'].astype(float);nh=sum(len(m.tris()[0]) for m in PART if isinstance(m,Hard));bs_=[m for m in PART if isinstance(m,Mesh) and m.cls[0] in('base','slab')];nb=sum(len(m.F) for m in bs_);e=len(F)-nh;G_=F[:e-nb];tr=BVHTree.FromPolygons(P.tolist(),G_.tolist());g=.013
            def d(Q):
                o=np.empty(len(Q),np.float32)
                for i,q in enumerate(Q):h=tr.find_nearest(V(q.tolist()),.35);o[i]=(h[3] if h[0] is not None else .35)-g
                return o
            u=P[G_];M=sculpt(d,u.min((0,1))-.03,u.max((0,1))+.03,.015);l=np.arange(len(M.P));E=_edges(M.F)
            while True:
                q=l.copy();np.minimum.at(q,E[:,0],l[E[:,1]]);np.minimum.at(q,E[:,1],l[E[:,0]]);q=np.minimum(q,q[q])
                if (q==l).all():break
                l=q
            x=M.P[M.F];vol=np.bincount(l[M.F[:,0]],np.einsum('ij,ij->i',x[:,0],np.cross(x[:,1],x[:,2]))/6,len(M.P));k=vol[l[M.F[:,0]]]>1e-5;us=np.unique(M.F[k]);mp=np.zeros(len(M.P),int);mp[us]=np.arange(len(us));M=Mesh(M.P[us],mp[M.F[k]]);M.disp(np.full(len(M.P),-.007))   # only skins seen from outside
            kd=KDTree(len(P));[kd.insert(v,a) for a,v in enumerate(P)];kd.balance();p,q=reduce_(M.P,M.F,nf);out=[(p,_normals(p,q),np.array([C[[a for _,a,_ in kd.find_n(v,5)]].mean(0) for v in p])*.9,q)]
            for m in bs_:
                p,q=reduce_(m.P,m.F,max(4,int(len(m.F)*.07)));out.append((p,_normals(p,q),np.array([C[[a for _,a,_ in kd.find_n(v,4)]].mean(0) for v in p]),q))
            for m in PART:
                if isinstance(m,Hard):
                    p,nn,c=Hard(m.b,m.col,9).tris();k=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2>.004;out.append((p[k].reshape(-1,3),np.repeat(nn[k],3,0),np.repeat(c[k],3,0),np.arange(k.sum()*3).reshape(-1,3)))
            o=np.cumsum([0]+[len(a[0]) for a in out]);z.update(P0=np.concatenate([a[0] for a in out]).astype('f4'),N0=np.concatenate([a[1] for a in out]).astype('f4'),C0=np.concatenate([a[2] for a in out]).astype('f4'),F0=np.concatenate([a[3]+k for a,k in zip(out,o)]).astype('i4'));np.savez_compressed(f,**z);print('FAR',len(z['F0']))
        ks=j[0][5:].split(',') if '=' in j[0] else list(ALL);PART.clear()
        for k in ks:
            for P,F,C,q,c,kp in pickle.load(open(pk(k),'rb')):
                M=Mesh(P,F);M.C=C.astype(float);M.cls=c;quota(M,q)
                if kp is not None:M.keep=kp
                PART.append(M)
        K={}
        for m in PART:K.setdefault(m.cls,[]).append(m)
        PART=[merge(l) for l in K.values()]
        if 'base' in ks:
            import a_monuments as MO
            PART.append(nameplate(-1.74,-.86,0,[('毕业时刻',-.050,.40,.026,'hei'),(MO.W_(7),-.050,.56,.017,'hei'),(MO.W_(9),-.050,.68,.017,'hei')]))
        print('near quota',near_(PART));save('mon_graduation' if '=' not in j[0] else 'zz_grad',PART,near_(PART),900,ao=.6,ao_r=.22);far_level('mon_graduation' if '=' not in j[0] else 'zz_grad',1450)
