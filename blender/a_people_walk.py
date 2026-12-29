"""Pedestrians: person_walk_00..15 and person_stand_00..11, one object each, facing -y, feet on z=0, real size.
Every figure is a skeleton (published adult proportions, published gait angles) clothed by signed distance fields: skin, hair, shirt, trousers, skirt, gown, shoes and bags are
separate closed surfaces, meshed with OpenVDB, reduced to a budget, then colour borders (eyes, prints, panels, soles) are cut exactly into the triangles.  No real person is shown.
fn(lod): 2 stills (<=40k tris), 1 web near (<=2k), 0 web middle distance (<=150)."""
import bpy,math,sys,os
import numpy as np
import openvdb
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import kit
from kit import PLAIN
A_=lambda *a:np.array(a,np.float32)
rad=math.radians
# ------------------------------------------------------------------ materials (linear colour from the measured hex values)
def hexc(h):return tuple(round((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4),4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))
def col(name,h,r=.88,me=0):PLAIN['pw_'+name]=(h if isinstance(h,tuple) else hexc(h),r,me);return 'pw_'+name
for n,h,r in [('skin0',(.62,.385,.265),.52),('skin1',(.53,.315,.205),.52),('skin2',(.42,.235,.145),.55),('skin3',(.68,.45,.33),.5),('lip0',(.47,.185,.15),.45),('lip1',(.36,.17,.125),.5),('eyew',(.60,.57,.54),.3),('iris',(.014,.009,.007),.15),
  ('hair0','17130f',.58),('hair1','2e211a',.58),('hair2','8d8a86',.55),('hair3','4a4643',.5),('white','e9e9e6',.88),('offwhite','d9d4c8',.88),('black','1b1c20',.9),('navy','222c47',.88),('ltblue','a3c0d8',.88),('pink','e6b9b3',.88),('peach','eeb39d',.88),
  ('grey','8b8f96',.9),('grey2','55585e',.9),('denim','4f709c',.92),('denimd','2f4263',.92),('denimw','9db8d2',.92),('beige','bfae88',.9),('olive','83703a',.9),('dark','24262c',.9),('red','d0181c',.8),('vest','d3161a',.7),('yellow','e0b02c',.88),
  ('green','2f8f55',.88),('mint','b9d8c4',.88),('purple','5e2a84',.85),('robe','2a2058',.64),('robed','1c1540',.6),('panel','74184f',.62),('hood','7a2350',.55),('hoodb','3a50a8',.55),('bandy','efc02e',.5),('lilac','b9a7b5',.88),('burg','6b2430',.88),
  ('guard','1f2638',.85),('orange','ec6418',.8),('silver','c9ccd0',.35),('goldp','d0a13a',.35),('shoew','e4e4e2',.6),('shoeb','1c1d20',.55),('leather','141212',.3),('sole','dedcd6',.7),('gum','8f6a45',.8),('sock','e8e8e6',.95),('phone','101114',.15),
  ('bag','1f2126',.8),('bagn','2f4a78',.8),('bagc','c9bc9c',.92),('strap','2a2c30',.8),('book','5e4ea6',.45),('umbg','154a36',.6),('umbs','a9afba',.45),('umbp','c98fa6',.6),('umbk','191b22',.55),('straw','cbb283',.9),('wood','a9824f',.7),('bristle','7f8f3c',.9),
  ('screen','2c4f7a',.12),('paper','c81f2a',.6),('leaf','2f6a2b',.6),('fl1','f0c33a',.7),('fl2','e58aa6',.7),('wrap','e9d9e4',.5),('trolley','8f2f3a',.8)]:col(n,h,r)
M_=lambda n:'pw_'+n
# ------------------------------------------------------------------ distance functions on flat point arrays (n,3)
def length(a):return np.sqrt(np.einsum('ij,ij->i',a,a))
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def ell(P,c,r,R=None):
    q=P-A_(*c);q=q@R if R is not None else q;r=A_(*r);k0=length(q/r);k1=length(q/(r*r));return k0*(k0-1)/np.maximum(k1,1e-6)
def axis(P,a,b):
    ba=b-a;l=float(np.linalg.norm(ba));return ((P-a)@(ba/l)),l
def limb(P,a,b,hs,rs,off=None,od=None,ext=(0,0),flat=None):
    """tapered limb a->b, radius table over 0..1; off/od shift the axis; ext lets the ends run on; flat=(dir,scale) squeezes one direction"""
    ba=b-a;l2=float(ba@ba);h=np.clip((P-a)@ba/l2,-ext[0],1+ext[1]);q=P-a-h[:,None]*ba
    if off is not None:q=q-np.interp(h,hs,off).astype(np.float32)[:,None]*od
    if flat is not None:q=q+((q@flat[0])*(flat[1]-1))[:,None]*flat[0]
    return length(q)-np.interp(h,hs,rs).astype(np.float32)
def rbox(P,c,R,h,r):
    q=np.abs((P-c)@R)-(A_(*h)-r);return length(np.maximum(q,0))+np.minimum(q.max(1),0)-r
def tri(P,a,b,c):
    """unsigned distance to a triangle"""
    ba,cb,ac=b-a,c-b,a-c;pa,pb,pc=P-a,P-b,P-c;n=np.cross(ba,ac)
    s=np.sign(pa@np.cross(ba,n))+np.sign(pb@np.cross(cb,n))+np.sign(pc@np.cross(ac,n))
    e=lambda p,d:((p-np.clip(p@d/(d@d),0,1)[:,None]*d)**2).sum(1)
    return np.sqrt(np.where(s<2,np.minimum(np.minimum(e(pa,ba),e(pb,cb)),e(pc,ac)),(pa@n)**2/(n@n)))
class Loft:
    """elliptic sections over z: rows (z,half width,half depth,centre y), smoothed"""
    def __init__(s,rows,sm=.022):
        r=np.array(sorted(rows),float);s.z=np.linspace(r[0,0]-.12,r[-1,0]+.12,256);k=np.exp(-.5*((s.z-s.z.mean())/sm)**2);k/=k.sum();s.t=[]
        for i in(1,2,3):
            v=np.interp(s.z,r[:,0],r[:,i]);n=128;s.t.append(np.convolve(np.pad(v,n,mode='edge'),k,'same')[n-1:-n-1])
    def at(s,z):return [np.interp(z,s.z,t).astype(np.float32) for t in s.t]
    def __call__(s,q):
        a,b,c=s.at(q[:,2]);x=q[:,0];y=q[:,1]-c;k0=np.sqrt((x/a)**2+(y/b)**2);k1=np.sqrt((x/a/a)**2+(y/b/b)**2);return k0*(k0-1)/np.maximum(k1,1e-5)
class Noise:
    """smooth random field: a few sines; k gives wavelengths along x,y,z in metres"""
    def __init__(s,seed,wl,n=6):
        r=np.random.default_rng(seed);d=r.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];s.k=(d*2*math.pi/np.array(wl)*r.uniform(.7,1.4,(n,1))).astype(np.float32);s.p=r.uniform(0,6.28,n).astype(np.float32);s.n=n
    def __call__(s,P):return np.sin(P@s.k.T+s.p).sum(1)/math.sqrt(s.n/2)
def pleat(ph):
    """cloth fold section: round ridges, narrow valleys, mean about 0"""
    return .64-np.abs(np.sin(ph*.5))
def Rx(a):c,s=math.cos(rad(a)),math.sin(rad(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]],np.float32)
def Ry(a):c,s=math.cos(rad(a)),math.sin(rad(a));return np.array([[c,0,s],[0,1,0],[-s,0,c]],np.float32)
def Rz(a):c,s=math.cos(rad(a)),math.sin(rad(a));return np.array([[c,-s,0],[s,c,0],[0,0,1]],np.float32)
def unit(v):v=np.asarray(v,np.float32);return v/np.linalg.norm(v)
# ------------------------------------------------------------------ meshing
def mesh_sdf(f,lo,hi,h):
    """narrow band sampling: coarse grid first, fine samples only near the surface"""
    B=5;lo=np.array(lo,float)-3*h;n=np.ceil((np.array(hi)+3*h-lo)/(h*B)).astype(int)+1;H=h*B
    g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);d=f((lo+(g+.5)*H-.5*h).astype(np.float32));near=np.abs(d)<H*1.35
    D=np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n)*3*h,B,0),B,1),B,2).astype(np.float32)
    b=g[near]
    o=np.stack(np.meshgrid(*[np.arange(B)]*3,indexing='ij'),-1).reshape(-1,3);I=(b[:,None,:]*B+o[None]).reshape(-1,3);P=(lo+I*h).astype(np.float32);v=np.empty(len(P),np.float32)
    for i in range(0,len(P),400000):v[i:i+400000]=f(P[i:i+400000])
    D[I[:,0],I[:,1],I[:,2]]=np.clip(v,-3*h,3*h)
    G=openvdb.FloatGrid(3*h);G.copyFromArray(D);G.gridClass=openvdb.GridClass.LEVEL_SET;p,q=G.convertToQuads(isovalue=0)
    if not len(q):return np.zeros((0,3)),np.zeros((0,3),int)
    q=q.astype(int)[:,::-1];return np.asarray(p,float)*h+lo,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def reduce_(P,F,n):
    if len(F)<=n or not len(F):return P,F
    me=bpy.data.meshes.new('t');me.from_pydata(P.tolist(),[],F.tolist());o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o)
    m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True;bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=e.to_mesh()
    p=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',p);r.calc_loop_triangles();t=np.empty(len(r.loop_triangles)*3,int);r.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    return p.reshape(-1,3),t.reshape(-1,3)
def refine(P,F,M,f,h,cap=9e9):
    """halve edges near the border of f until they are finer than h (conforming, so shading stays smooth)"""
    for _ in range(4):
        if len(F)>cap:break
        E=np.sort(np.stack([F,F[:,[1,2,0]]],2).reshape(-1,2),1);u,i=np.unique(E,axis=0,return_inverse=True);i=i.reshape(-1,3);v=f(P.astype(np.float32)).astype(float);l=np.linalg.norm(P[u[:,0]]-P[u[:,1]],axis=1);mid=(P[u[:,0]]+P[u[:,1]])/2;a,b=v[u[:,0]],v[u[:,1]];vm=f(mid.astype(np.float32))
        s=(l>h)&((a*b<0)|(vm*a<0)|(np.minimum(np.minimum(np.abs(a),np.abs(b)),np.abs(vm))<l*.12))
        if not s.any():break
        ix=np.full(len(u),-1);ix[s]=np.arange(s.sum())+len(P);P=np.concatenate([P,mid[s]]);m=ix[i];k=(m>=0).sum(1);nF,nM=[F[k==0]],[M[k==0]]
        def add(*t):
            for q in t:nF.append(np.stack(q,1));nM.append(mm)
        for n in(1,2,3):
            t=np.where(k==n)[0]
            if not len(t):continue
            mm=M[t]
            if n==3:a,b,c=F[t].T;x,y,z=m[t].T;add((a,x,z),(x,b,y),(z,y,c),(x,y,z));continue
            o=(m[t]>=0).argmax(1) if n==1 else (m[t]<0).argmax(1);R=np.arange(len(t));T,Q=F[t],m[t]
            if n==1:a,b,c=[T[R,(o+q)%3] for q in range(3)];x=Q[R,o];add((a,x,c),(x,b,c))
            else:a,b,c=[T[R,(o+q)%3] for q in range(3)];y,z=Q[R,(o+1)%3],Q[R,(o+2)%3];add((a,b,y),(a,y,z),(z,y,c))
        F,M=np.concatenate(nF),np.concatenate(nM)
    return P,F,M
class Bands:
    """horizontal stripes: exact plane cuts"""
    def __init__(s,z0,w,lo,hi):s.z0,s.w,s.lo,s.hi=z0,w,lo,hi
    def __call__(s,q):return np.abs(((q[:,2]-s.z0)%s.w)-s.w/2)-s.w*.22
def bands(P,F,M,g,B,m,lod):
    w=s=None;w=B.w*(1 if lod==2 else 1.7);z=B.lo
    k=np.arange(math.floor((B.lo-B.z0)/w),math.ceil((B.hi-B.z0)/w));u=lambda X:g(X.astype(np.float32))[:,2].astype(float)
    for i in k:
        for e in(.28,.72):P,F,_=cut3(P,F,u,B.z0+(i+e)*w)
    c=u(P[F].mean(1));t=((c-B.z0)/w)%1;M=np.full(len(F),M[0],object);M[(t>.28)&(t<.72)]=m;return P,F,M
def cut3(P,F,u,z):M=np.zeros(len(F),object);return cut(P,F,M,lambda X:u(X)-z,0)
def cut(P,F,M,f,m,h=None,cap=9e9):
    """paint f<0 with material m, cutting triangles along f=0"""
    if h:P,F,M=refine(P,F,M,f,h,cap)
    v=f(P.astype(np.float32)).astype(float);v=np.where(np.abs(v)<1e-7,1e-7,v);s=v[F]<0;k=s.sum(1);M=M.copy();M[k==3]=m;X=(k==1)|(k==2)
    if not X.any():return P,F,M
    T,S=F[X],s[X];lone=np.where(k[X]==1,S.argmax(1),(~S).argmax(1));r=np.arange(len(T));a,b,c=T[r,lone],T[r,(lone+1)%3],T[r,(lone+2)%3]
    E=np.sort(np.concatenate([np.stack([a,b],1),np.stack([a,c],1)]),1);u,i=np.unique(E,axis=0,return_inverse=True);i=i.ravel();t=np.clip(v[u[:,0]]/(v[u[:,0]]-v[u[:,1]]),.02,.98)[:,None];n=len(P);P=np.concatenate([P,P[u[:,0]]*(1-t)+P[u[:,1]]*t])
    ab,ac=i[:len(T)]+n,i[len(T):]+n;old=M[X];li=k[X]==1;F=np.concatenate([F[~X],np.stack([a,ab,ac],1),np.stack([ab,b,c],1),np.stack([ab,c,ac],1)])
    M=np.concatenate([M[~X],np.where(li,m,old),np.where(li,old,m),np.where(li,old,m)]);return P,F,M
# ------------------------------------------------------------------ skeleton
GAIT=dict(ph=[0,.1,.3,.5,.6,.73,.87],hip=[28,24,4,-13,-6,17,30],knee=[5,18,9,9,38,60,24],ank=[0,-6,8,11,-18,-4,0])   # normal level walking, degrees
def gait(k,ph):
    p=np.array(GAIT['ph']+[1.]);v=np.array(GAIT[k]+[GAIT[k][0]],float);x=np.concatenate([p[:-1]-1,p,p[1:]+1]);y=np.concatenate([v[:-1],v,v[1:]]);w=np.linspace(-.06,.06,13);g=np.exp(-.5*(w/.03)**2);return float((np.interp(ph%1+w,x,y)*g).sum()/g.sum())
class Pose: pass
def bones(H,sex,kid=0,**k):
    """all lengths in metres; fractions of stature from GB/T 10000 style tables"""
    b=Pose();m=sex=='m';b.H=H;b.m=m;b.kid=kid;b.HH=k.get('HH') or (.206 if kid else (.226 if m else .217));b.hz=(.515 if not kid else .49)*H;b.th=b.hz-.28*H;b.sh=(.28-.043)*H;b.ank=.043*H+.012
    b.hipx=.050*H;b.shx=(.098 if m else .089)*H-kid*.004;b.shz=.781*H-(kid and .012);b.ua=.186*H*.915;b.fa=.142*H;b.hand=.106*H;b.foot=(.157 if m else .152)*H+.018;b.bulk=k.get('bulk',1.);return b
def ik(S,W,l1,l2,pole):
    d=W-S;L=float(np.linalg.norm(d));L2=min(L,(l1+l2)*.998);u=d/L;W=S+u*L2;a=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(l1*l1-a*a,0));p=np.asarray(pole,np.float32);p=unit(p-(p@u)*u);return S+u*a+p*h,W
def solve(H=1.72,sex='m',walk=None,amp=1.,kid=0,pel=(0,0,0),chest=(0,0,0),head=(0,0,0),drop=0.,shift=0.,feet=None,arms=None,lean=0,**k):
    """walk=gait phase of the right leg; angles are degrees (pitch forward, roll, yaw); arms: per side dict(sw=,ab=,el=) or dict(W=chest frame target,pole=)"""
    b=bones(H,sex,kid,**k);b.walk=walk
    if walk is not None:
        c=math.cos(2*math.pi*walk);pel=(pel[0]+2,pel[1]+3*math.sin(2*math.pi*walk)*amp,pel[2]+7*c*amp);chest=(chest[0]+3+lean,chest[1],chest[2]-7*c*amp)   # pelvis leads the front leg, chest turns against it
    b.Rp=Rz(pel[2])@Rx(pel[0])@Ry(pel[1]);b.Rc=Rz(chest[2])@Rx(chest[0])@Ry(chest[1]);b.Op=A_(shift,0,b.hz-drop);b.zp,b.zc=b.hz,.60*H
    b.Oc=b.Op+b.Rp@A_(0,0,b.zc-b.zp);b.legs=[];b.arms=[]
    for i,s in enumerate((-1,1)):   # right side of the body is -x (it faces -y)
        hip=b.Op+b.Rp@A_(s*b.hipx,0,0)
        if walk is not None:
            ph=walk+(.5 if s>0 else 0);h,kn,an=[gait(q,ph) for q in('hip','knee','ank')];h*=amp;kn=kn*(.35+.65*amp);an*=amp;ad=rad(-1.9*s)
            f=lambda t:unit(A_(math.sin(ad),-math.sin(rad(t)),-math.cos(rad(t))));knee=hip+f(h)*b.th;ankle=knee+f(h-kn)*b.sh;pitch=h-kn+an;yaw=s*6;toe=float(np.clip(-pitch,0,38)) if pitch<0 else 0
        else:
            q=(feet or {}).get(s,{});ankle=A_(q.get('x',s*.075),q.get('y',0),b.ank+q.get('z',0));pitch=q.get('pitch',0);yaw=q.get('yaw',s*9);toe=q.get('toe',0);fw=Rz(yaw)@A_(0,-1,0);knee,ankle=ik(hip,ankle,b.th,b.sh,fw+A_(0,0,.02))
        L=Pose();L.s=s;L.hip,L.knee,L.ankle=hip,knee,ankle;L.R=Rz(yaw)@Rx(-pitch);L.toe=toe;b.legs.append(L)
    # ground contact
    if walk is not None:
        z=min(float((L.ankle+L.R@A_(0,y,-b.ank)*1)[2]) for L in b.legs for y in(.045*H*.9,-.105*H));dz=A_(0,0,-z)
        for L in b.legs:L.hip,L.knee,L.ankle=L.hip+dz,L.knee+dz,L.ankle+dz
        b.Op,b.Oc=b.Op+dz,b.Oc+dz
    b.cw=lambda p:b.Oc+b.Rc@(np.asarray(p,np.float32)-A_(0,0,b.zc));b.pw=lambda p:b.Op+b.Rp@(np.asarray(p,np.float32)-A_(0,0,b.zp))
    for s in(-1,1):
        q=dict((arms or {}).get(s,{}));S=b.cw((s*b.shx,.006*H,b.shz+q.get('lift',0)));a=Pose();a.s=s;a.S=S
        if 'W' in q:
            W=b.cw(q['W']) if not q.get('world') else A_(*q['W']);a.E,a.W=ik(S,W,b.ua,b.fa,b.Rc@A_(*q.get('pole',(s*.5,.6,-1))))
        else:
            sw=q.get('sw');el=q.get('el')
            if sw is None:c=math.cos(2*math.pi*((walk or 0)+(.5 if s>0 else 0))) if walk is not None else 0;sw=(-4-c*21*amp) if walk is not None else 2;el=el if el is not None else (17-c*13 if walk is not None else 12)
            ab=q.get('ab',9);d=lambda t,ab:unit(A_(s*math.sin(rad(ab)),-math.sin(rad(t))*math.cos(rad(ab)),-math.cos(rad(t))*math.cos(rad(ab))));el=12 if el is None else el
            a.E=S+b.Rc@d(sw,ab)*b.ua;a.W=a.E+b.Rc@d(sw+el,ab*.35)*b.fa
        fa=unit(a.W-a.E);a.f=unit(q['f']) if 'f' in q else fa
        n=np.asarray(q.get('n',(-s,.25,0)),np.float32);n=n-(n@a.f)*a.f;a.n=unit(n)                       # palm normal
        a.t=np.cross(a.n,a.f)*(-s);a.t=unit(a.t);a.grip=q.get('grip','relax');b.arms.append(a)          # thumb side
    neck=b.cw((0,.010*H,.845*H));b.Rh=b.Rc@Rz(head[2])@Rx(head[0])@Ry(head[1]);hs=b.HH/.223;b.hs=hs;b.Oh=neck+b.Rh@A_(0,-.016*H-.004,(1-.845)*H-.5*b.HH-.009);b.neck=neck
    return b
def tw(b,P):
    """world -> rest torso coordinates, pelvis and chest blended along the spine"""
    p=(P-b.Op)@b.Rp;p[:,2]+=b.zp;c=(P-b.Oc)@b.Rc;c[:,2]+=b.zc;t=np.clip((p[:,2]/b.H-.55)/.15,0,1);t=t*t*(3-2*t);return p+(c-p)*t[:,None]
hd=lambda b,P:(P-b.Oh)@b.Rh/b.hs     # world -> head coordinates of a 223 mm head
# ------------------------------------------------------------------ body profiles, fractions of stature
def torso_rows(b,o=0.,belly=0.):
    H,k=b.H,b.bulk
    R=[(.465,.088,.058,.004),(.50,.098,.066,.008),(.54,.095,.063,.004),(.60,.083,.057,-.002),(.66,.085,.060,-.004),(.72,.090,.063,.0),(.765,.088,.058,.006),(.80,.078,.046,.012),(.825,.052,.037,.014),(.85,.034,.034,.012)] if b.m else \
      [(.465,.092,.060,.006),(.50,.101,.069,.010),(.54,.093,.063,.005),(.61,.071,.050,-.001),(.66,.073,.052,-.002),(.72,.079,.056,.0),(.765,.077,.051,.006),(.80,.068,.041,.012),(.825,.045,.033,.014),(.85,.029,.030,.012)]
    if b.kid:R=[(z,w*1.06+.004,d*1.1,y) for z,w,d,y in R]
    return [(z*H,(w*(k if z<.8 else 1))*H+o,(d*(k if z<.8 else 1)+belly*max(0,1-abs(z-.60)/.12))*H+o,(y-belly*.8*max(0,1-abs(z-.60)/.12))*H) for z,w,d,y in R]
def bust(b,q,d,o=0.):
    if b.m or b.kid:return d
    H=b.H
    for s in(-1,1):d=smin(d,ell(q,(s*.043*H,-.036*H,.715*H),(.034*H+o,.028*H+o,.035*H+o)),.045)
    return d
# ------------------------------------------------------------------ one figure -> list of parts
class Part:
    def __init__(s,f,lo,hi,mat,w,vox=(.006,.012,.03),paint=(),name=''):s.f,s.lo,s.hi,s.mat,s.w,s.vox,s.paint,s.name=f,np.minimum(lo,hi),np.maximum(lo,hi),M_(mat),w,vox,list(paint),name
def bb(pts,pad):p=np.array(pts);return p.min(0)-pad,p.max(0)+pad
class Figure:
    def __init__(s,b,lod,seed=0,skin='skin0',lip='lip0'):s.b,s.lod,s.seed,s.skin,s.lip=b,lod,seed,skin,lip;s.parts=[];s.raw=[];s.decals=[];s.tors=None
    def add(s,*a,**k):p=Part(*a,**k);s.parts.append(p);return p
    # ---- skin
    def head(s,hair='short',hc='hair0',glasses=False,fem=None,old=False):
        b=s.b;L=s.lod;r=np.random.default_rng(s.seed);j=r.uniform(-1,1,6);fem=(not b.m) if fem is None else fem;kid=b.kid;H=b.H
        fw=.060*(1+.04*j[0])*(.93 if fem else 1)*(1.02 if kid else 1);ch=(.021 if fem else .026)+.002*j[1];nz=(.86 if fem else 1)*(1+.10*j[2]);nk0=b.cw((0,.013*H,.80*H));rn=(.0325 if b.m else .0285)*H*(.95 if kid else 1)
        def f(P):
            h=hd(b,P);a=h.copy();a[:,0]=np.abs(a[:,0])
            d=ell(h,(0,.012,.030),(.0735,.093,.0815));d=smin(d,ell(h,(0,-.030,-.026),(fw,.060,.074)),.035);d=smin(d,ell(a,(.026 if fem else .030,-.022,-.060),(.025 if fem else .027,.040,.028 if fem else .030)),.03)
            d=smin(d,ell(h,(0,-.066,-.091),(ch,.021,.019)),.028)
            if L:
                d=smin(d,ell(a,(.037,-.057,-.020),(.022,.026,.024)),.022);d=smin(d,ell(a,(.026,-.074,.031),(.026,.016,.010)),.018)
                d=smin(d,limb(h,A_(0,-.084,.014),A_(0,-.1015*1,-.0215),[0,1],[.0062,.0092*nz]),.013);d=smin(d,ell(a,(.0115*nz,-.092,-.0255),(.0075,.009,.0065)),.007)
                d=smax(d,-ell(a,(.032,-.103,.007),(.018,.0165,.0105)),.016);d=smin(d,ell(a,(.031,-.076,.0055),(.0145,.0125,.0125)),.006)
                d=smin(d,ell(h,(0,-.0805,-.0515),(.021,.0095,.0050)),.007);d=smin(d,ell(h,(0,-.0795,-.0605),(.017,.0100,.0060)),.006)
                R=Rz(-22);d=smin(d,ell(a,(.0765,.010,-.008),(.0085,.018,.031),R),.007);d=smax(d,-ell(a,(.086,.004,-.004),(.007,.009,.017),R),.004)
            d*=b.hs;return smin(d,limb(P,nk0,b.Oh+b.Rh@A_(0,.018,-.030)*b.hs,[0,.35,1],[rn*1.12,rn,rn*1.02]),.030)
        hp=lambda g:lambda P:g(hd(b,P));E=lambda x0,z0,rx,rz:hp(lambda h:np.where(h[:,1]<-.03,(np.sqrt(((np.abs(h[:,0])-x0)/rx)**2+((h[:,2]-z0)/rz)**2)-1)*min(rx,rz),.05))
        pt=[]
        if L==2:
            hd_=hc if hc not in('hair2',) else 'hair3'
            ey=E(.0315,.0058,.0135,.0040);ir=E(.0312,.0066,.0054,.0054);pt=[(ey,M_('eyew'),.003),(lambda P:np.maximum(ey(P),ir(P)),M_('iris'),.003),(hp(lambda h:np.where(h[:,1]<-.03,np.maximum(np.abs(h[:,2]-(.0112-55*(np.abs(h[:,0])-.031)**2*.45))-(.0015 if fem else .0010),np.abs(np.abs(h[:,0])-.0318)-.0155),.05)),M_('hair0'),.003),
                (hp(lambda h:np.where(h[:,1]<-.03,np.maximum(np.abs(h[:,2]-(.0278-11*(np.abs(h[:,0])-.038)**2-.05*np.maximum(np.abs(h[:,0])-.042,0)))-(.0016 if fem else .0025),np.abs(np.abs(h[:,0])-.0350)-.0165),.05)),M_(hd_),.003),
                (hp(lambda h:np.where(h[:,1]<-.05,(np.sqrt((h[:,0]/.0205)**2+((h[:,2]+.0560)/(.0076 if fem else .0062))**2)-1)*.0065,.05)),M_(s.lip),.003)]
        elif L==1:pt=[(E(.0315,.0065,.0150,.0068),M_('hair0'),.013),(E(0,-.0565,.021,.0075),M_(s.lip),.014)]
        lo,hi=bb([b.Oh,nk0],.135);s.add(f,lo,hi,s.skin,[.16,1.5,2.4][L],(.0036,.007,.02),pt,name='head')
        if hair:s.hair(hair,hc)
        if glasses and L:
            C=lambda p:b.Oh+b.Rh@(A_(*p)*b.hs)
            for sx in(-1,1):
                n=14 if L==2 else 6;ring=[C((sx*.032+.0205*math.cos(t),-.0965+abs(.0205*math.cos(t)*sx+.0)*.0,.004+.0165*math.sin(t))) for t in np.linspace(0,2*math.pi,n,endpoint=False)];s.tube(ring+[ring[0]],.0011 if L==2 else .0018,'phone',4 if L==2 else 3);s.tube([C((sx*.052,-.0965,.009)),C((sx*.075,-.055,.008)),C((sx*.082,.012,.002))],.0013,'phone',4 if L==2 else 3)
            s.tube([C((-.012,-.098,.006)),C((.012,-.098,.006))],.0012,'phone',4 if L==2 else 3)
    def hair(s,st,hc):
        b=s.b;L=s.lod;N1=Noise(s.seed+5,(.020,.030,.055));N2=Noise(s.seed+6,(.05,.05,.09));H=b.H
        yl=np.array([-.12,-.085,-.06,-.036,-.018,-.004,.022,.036,.060,.095,.12])
        hl={'short':[.060,.056,.050,.022,-.006,-.004,.024,-.028,-.052,-.056,-.056],'fringe':[.036,.034,.032,.016,-.012,-.010,.020,-.030,-.055,-.058,-.058],'side':[.052,.050,.044,.018,-.008,-.004,.022,-.026,-.050,-.054,-.054],'pulled':[.073,.069,.060,.034,.006,.002,.018,-.020,-.044,-.045,-.045],
            'old':[.075,.072,.064,.040,.004,.004,.022,-.024,-.048,-.052,-.052],'bald':[.2,.2,.2,.2,.06,.02,.024,-.024,-.048,-.052,-.052]}
        rs={'short':(.081,.1005,.090),'fringe':(.0835,.104,.094),'side':(.082,.102,.093),'old':(.0785,.098,.0865),'bald':(.0785,.097,.085)}
        long_=st in('bob','long','longfront');pulled=st in('pony','bun','lowpony','braids')
        cr=(.0855,.1035,.0925) if long_ else (.0795,.0985,.0880) if pulled else rs.get(st,rs['short']);key='pulled' if pulled else st if st in hl else 'fringe';hh=np.array(hl[key])
        C=lambda p:b.Oh+b.Rh@(A_(*p)*b.hs)
        bk=[b.cw((x*.0,(.063 if not b.kid else .06)*H+.022,z*H)) for x,z in((0,.80),(0,.735),(0,.70))]
        def f(P):
            h=hd(b,P);a=h.copy();a[:,0]=np.abs(a[:,0]);an=np.arctan2(h[:,0],h[:,2]+.02);n1=np.maximum(N1(np.stack([an*.09,h[:,1]*(.35 if st in('short','fringe','side') else .2),h[:,2]*(.12 if long_ else .3)],1)),-.7) if L==2 else 0;n2=np.maximum(N2(h),-.4) if L==2 else 0
            d=ell(h,(0,.013,.031),cr)
            if long_:
                if st=='bob':d=smin(d,ell(a,(.040,.022,-.050),(.046,.066,.066)),.03);d=smax(d,-.104-h[:,2]+.10*np.clip(-h[:,1],-.05,.05),.01)
                else:d=smin(d,ell(a,(.038,.026,-.055),(.046,.062,.075)),.03)
                d=smax(d,-ell(h,(0,-.110,-.030),(.0575,.082,.0865)),.010);d=smax(d,-(h[:,1]+.078+.5*np.maximum(h[:,2]-.02,0)),.012) if st!='bob' else d
                if st=='bob':d=np.minimum(d,smax(ell(h,(0,-.030,.045),(.072,.066,.05)),np.maximum(.030-h[:,2],-(h[:,1]+.099)),.008))
            else:
                d=smax(d,np.interp(h[:,1],yl,hh).astype(np.float32)+(.35*(np.abs(h[:,0])-.045)*(h[:,1]<-.03) if st!='fringe' else 0)+(n1*.0075 if L==2 else 0)-h[:,2],.006)
                if st=='bald':d=smax(d,-ell(h,(0,-.03,.10),(.055,.10,.075)),.02)
            if L==2:d=d-n1*(.0024 if long_ else .0042 if not pulled else .0016)-n2*(.0010 if long_ else .0032 if not pulled else .0010)
            if pulled:
                lo_=-.03 if st=='lowpony' else .030
                if st=='bun':d=smin(d,ell(h,(0,.108,.050),(.034,.028,.032))-(n1*.002 if L==2 else 0),.012)
                else:d=smin(d,limb(h,A_(0,.098,lo_),A_(0,.128,lo_-.02),[0,1],[.014,.024]),.012);d=np.minimum(d,limb(h,A_(0,.128,lo_-.02),A_(.012,.122,lo_-.175),[0,.25,.7,1],[.024,.027,.021,.006])-(n1*.002 if L==2 else 0))
            if getattr(s,'capped',0):d=np.where(h[:,2]>.044,np.maximum(d,ell(h,(0,.012,.040),(.083,.102,.084))),d)
            d=d*b.hs
            if st in('long','longfront'):
                p0=C((0,.050,-.02));fx=b.Rc[:,0]
                e=np.minimum(limb(P,p0,bk[0],[0,1],[.040,.033],flat=(fx,.50)),limb(P,bk[0],bk[2],[0,.6,1],[.033,.029,.017],flat=(fx,.42)))
                if st=='longfront':
                    for sx in(-1,1):e=np.minimum(e,limb(P,C((sx*.066,-.015,-.06)),b.cw((sx*.058*H,-.048*H,.75*H)),[0,.5,1],[.020,.022,.009]))
                d=smin(d,e-(n1*.0030 if L==2 else 0),.03)
            return d
        lo,hi=bb([b.Oh]+([bk[2],b.cw((0,-.05*H,.74*H))] if st in('long','longfront') else [C((0,.13,-.16))] if pulled else [C((0,0,-.09))]),.13);s.add(f,lo,hi,hc,[.14,1.3,2.6][L],(.0042,.009,.022),name='hair')
    def hat(s,kind,c='offwhite',c2=None):
        s.capped=kind!='visor';b=s.b;L=s.lod;t=.0032 if L==2 else .0045 if L==1 else .008
        def f(P):
            h=hd(b,P)
            if kind=='cap':
                d=smax(ell(h,(0,.012,.040),(.088,.107,.093)),.046+.16*h[:,1]-h[:,2],.006);zb=.040-3.2*h[:,0]**2+.10*(h[:,1]+.09);br=np.maximum(np.abs(h[:,2]-zb)-t,(np.sqrt((h[:,0]/.074)**2+((h[:,1]+.082)/.088)**2)-1)*.074);br=np.maximum(br,h[:,1]+.055);return smin(d,br,.006)*b.hs
            if kind=='visor':
                d=np.maximum(np.abs(ell(h,(0,.012,.040),(.086,.105,.095)))-t,np.abs(h[:,2]-.052)-.017);zb=.044-3.*h[:,0]**2+.12*(h[:,1]+.09);br=np.maximum(np.abs(h[:,2]-zb)-t,(np.sqrt((h[:,0]/.078)**2+((h[:,1]+.082)/.092)**2)-1)*.078);return smin(d,np.maximum(br,h[:,1]+.055),.005)*b.hs
            if kind in('sun','bucket','straw'):
                R=dict(sun=.165,bucket=.128,straw=.172)[kind];sl=dict(sun=.16,bucket=.62,straw=.10)[kind];r=np.sqrt(h[:,0]**2+((h[:,1]-.012)*.95)**2);d=smax(ell(h,(0,.012,.046),(.088,.106,.080 if kind!='straw' else .088)),.048-h[:,2],.006)
                zb=.052-sl*(r-.085)+.006*np.sin(3*np.arctan2(h[:,1],h[:,0])+1);return smin(d,smax(np.abs(h[:,2]-zb)-t,np.maximum(r-R,.07-r),.003),.008)*b.hs
            if kind=='peak':
                a=h[:,2]-.10*(-h[:,1]);band=smax(ell(h,(0,.012,.052),(.085,.104,.20)),np.abs(a-.068)-.022,.004);top=smax(ell(h,(0,.008,.112),(.122,.136,.030)),-(a-.082),.01);cone=smax(limb(h,A_(0,.010,.080),A_(0,.008,.112),[0,1],[.090,.118]),np.abs(a-.098)-.018,.006)
                zb=.038-3.5*h[:,0]**2+.50*(h[:,1]+.095);br=np.maximum(np.maximum(np.abs(h[:,2]-zb)-t,(np.sqrt((h[:,0]/.080)**2+((h[:,1]+.080)/.066)**2)-1)*.066),h[:,1]+.07);return np.minimum(smin(np.minimum(band,cone),top,.008),br)*b.hs
        pt=[]
        if kind=='peak' and L:pt=[(lambda P:(lambda h:np.where(h[:,1]<-.06,.050-h[:,2]*-1-.05-.047,.05))(hd(b,P)),M_('leather'),None),(lambda P:(lambda h:np.where(h[:,1]<-.05,np.sqrt(h[:,0]**2+(h[:,2]-.098)**2)-.017,.05))(hd(b,P)),M_('silver'),.006)]
        elif c2 and L and kind in('sun','bucket','straw'):pt=[(lambda P:(lambda h:np.maximum(np.abs(h[:,2]-.066)-.013,np.sqrt(h[:,0]**2+h[:,1]**2)-.115))(hd(b,P)),M_(c2),None)]
        s.add(f,b.Oh-.21,b.Oh+.21,c,[.12,1.1,1.5][L],(.0045,.009,.02),pt,name='hat')
    def tassel(s):
        s.capped=1;b=s.b;L=s.lod;T=A_(0,.012,.128);R=Rx(4);C=lambda p:b.Oh+b.Rh@((T+R@A_(*p))*b.hs)
        s.add(lambda P:smax(ell(hd(b,P),(0,.012,.040),(.087,.106,.095)),.050+.10*hd(b,P)[:,1]-hd(b,P)[:,2],.006)*b.hs,b.Oh-.15,b.Oh+.16,'black',[.06,.6,.6][L],(.006,.012,.03),name='cap')
        a=.123;Q=Rz(45 if False else 0);q=[(-a,-a),(a,-a),(a,a),(-a,a)];s.slab([C((x,y,0)) for x,y in q],[C((x,y,.007)) for x,y in q],'black')
        if L:
            s.ball(C((0,0,.010)),.008,'black',6);pts=[C((0,0,.009)),C((a*.98,-.06,.010)),C((a*1.03,-.062,-.012)),C((a*1.03,-.062,-.075))];s.tube(pts,.0022 if L==2 else .003,'panel',5 if L==2 else 3);s.tube([C((a*1.03,-.062,-.072)),C((a*1.03,-.062,-.090)),C((a*1.03,-.062,-.170))],[.005,.008,.0095] if L==2 else [.006,.008,.010],'panel',8 if L==2 else 4)
    def hand_f(s,a):
        b=s.b;k=b.hand/.182*(1.04 if b.kid else 1);G=a.grip;W=a.W;f,n,t=a.f,a.n,a.t
        cur=dict(relax=[(22,30,18),(28,34,20),(32,38,22),(36,40,24)],fist=[(80,95,55)]*4,hold=[(62,72,40)]*4,flat=[(8,8,4)]*4,phone=[(38,48,25)]*4,v=[(2,4,2),(2,4,2),(82,95,50),(84,95,50)],point=[(2,4,2),(80,95,50),(82,95,50),(84,95,50)],open=[(4,8,5),(6,10,6),(8,12,8),(12,14,8)],book=[(28,30,15)]*4)[G]
        sp=dict(v=[10,-9,0,0],open=[8,2,-4,-11]).get(G,[2,.5,-1.5,-4]);bs=[(.029,.094,.0084,.044,.026,.021),(.0095,.098,.0086,.048,.029,.022),(-.0100,.095,.0082,.044,.027,.022),(-.0285,.087,.0073,.034,.021,.019)];seg=[]
        for i,(o,l,r,*ph) in enumerate(bs):
            p=W+(f*l+t*o)*k;base=unit(f+t*math.tan(rad(sp[i])));ang=0
            for q,L_ in enumerate(ph):ang+=cur[i][q];e=p+(base*math.cos(rad(ang))+n*math.sin(rad(ang)))*L_*k;seg.append((p,e,r*k*(1-.07*q),r*k*(1-.07*q-.08)));p=e
        th=dict(relax=(.55,.45,1.),fist=(.35,1.0,.75),hold=(.35,1.,.75),flat=(1.1,.1,1.),phone=(.55,.55,1.),v=(.2,1.1,.6),point=(.2,1.1,.7),open=(1.3,.15,.9),book=(.6,-.2,1.))[G];p0=W+(f*.030+t*.026+n*.006)*k;d=unit(t*th[0]+n*th[1]+f*th[2]);p1=p0+d*.040*k;d2=unit(d+(f*.4-t*.25*(G!='open'))+(-t*.9 if G in('fist','v','point','hold') else 0));p2=p1+d2*.048*k
        seg+=[(p0,p1,.0135*k,.0105*k),(p1,p2,.0105*k,.0078*k)];Rm=np.stack([t,f,n],1);L=s.lod
        def g(P):
            d=smin(rbox(P,W+f*.052*k,Rm,(.040*k,.052*k,.0135*k),.0125*k),ell(P,W+(f*.034+t*.020+n*.010)*k,(.021*k,.034*k,.016*k),Rm),.012);fat=.0 if L==2 else .0025
            for x,y,r0,r1 in seg:d=smin(d,limb(P,x,y,[0,1],[r0+fat,r1+fat]),.005 if L==2 else .008)
            return d
        return g,[W]+[e for _,e,_,_ in seg]
    def armskin(s,upto=.0,c=None):
        b=s.b;L=s.lod;H=b.H;k=(1.0 if b.m else .87)*(.95 if b.kid else 1)*(.5+.5*b.bulk)
        for a in b.arms:
            g,pts=s.hand_f(a);u=unit(a.E-a.S);a0=a.S+(a.E-a.S)*upto;out=unit(a.E-a.S-(a.W-a.E)*float(np.linalg.norm(a.E-a.S)/np.linalg.norm(a.W-a.E))+A_(0,1e-3,0))
            def f(P,a=a,a0=a0,g=g):
                d=limb(P,a.S,a.E,[0,.35,.75,1],np.array([.029,.0275,.024,.0215])*H*k);e=limb(P,a.E,a.W,[0,.25,.6,1],np.array([.0222,.0240,.0195,.0150])*H*k,flat=(a.n,1.12));d=smin(d,e,.018);d=np.maximum(d,-((P-a0)@unit(a.E-a.S)))
                return smin(d,g(P),.016) if L else np.minimum(d,limb(P,a.W,a.W+a.f*b.hand*.75,[0,.5,1],[.018,.030,.018]))
            lo,hi=bb([a0,a.E,a.W]+pts,.05);s.add(f,lo,hi,c or s.skin,[.10,1.0,1.75][L],(.0036,.0075,.022),name='arm')
    def hands(s,c=None):
        for a in s.b.arms:
            g,pts=s.hand_f(a);b=s.b;lo,hi=bb([a.W]+pts,.05);f=lambda P,a=a,g=g:smin(limb(P,a.W+(a.E-a.W)*.35,a.W,[0,1],[.019*b.H,.0155*b.H]),g(P),.014) if s.lod else limb(P,a.W,a.W+a.f*b.hand*.75,[0,.5,1],[.022,.034,.022])
            lo2,hi2=bb([a.W+(a.E-a.W)*.35],.05);s.add(f,np.minimum(lo,lo2),np.maximum(hi,hi2),c or s.skin,[.04,.55,1.0][s.lod],(.0036,.0075,.024),name='hand')
    def legskin(s,z0=.0,sock=None,top=.45):
        """bare legs; sock: fraction of the shank covered from the ankle"""
        b=s.b;H=b.H;k=(1 if b.m else .96)*(.95 if b.kid else 1)*(.5+.5*b.bulk)
        for l in b.legs:
            bk=unit(l.R@A_(0,1,0));a0=l.hip+(l.knee-l.hip)*top
            def f(P,l=l,a0=a0,bk=bk):
                d=limb(P,l.hip,l.knee,[0,.4,.85,1],np.array([.050,.045,.034,.0315])*H*k);e=limb(P,l.knee,l.ankle,[0,.12,.32,.6,.88,1],np.array([.0305,.030,.0335,.0265,.0195,.0205])*H*k,off=np.array([0,.002,.008,.004,0,0])*H,od=bk);d=smin(d,e,.02);d=smin(d,ell(P,l.knee-bk*.012*H,(.022*H,.020*H,.026*H)),.02);return np.maximum(d,-((P-a0)@unit(l.knee-l.hip)))
            pt=[(lambda P,l=l:(1-sock)*b.sh-(P-l.knee)@unit(l.ankle-l.knee),M_('sock'),None)] if sock and s.lod else []
            lo,hi=bb([a0,l.knee,l.ankle],.075*H/1.6);s.add(f,lo,hi,s.skin,[.08,.9,1.1][s.lod],(.006,.012,.03),pt,name='leg')
    # ---- shoes
    def shoes(s,kind='sneaker',c='shoew',c2='sole',c3=None):
        b=s.b;L=s.lod;F=b.foot;hw=.0365*F/.27+.0035;an=b.ank;bare=kind in('slide','sandal')
        for l in b.legs:
            ht=l.toe
            if not L:
                C=lambda x,y,z:l.ankle+l.R@A_(x,y,z-an);s.poly([C(-hw,.2*F,0),C(-hw,-.72*F,0),C(hw,-.72*F,0),C(hw,.2*F,0),C(-hw*.6,.17*F,an+.02),C(-hw*.6,-.22*F,an+.01),C(hw*.6,-.22*F,an+.01),C(hw*.6,.17*F,an+.02)],[(1,2,6),(1,6,5),(0,1,5),(0,5,4),(2,3,7),(2,7,6),(3,0,4),(3,4,7)],c);continue
            def loc(P,l=l,ht=ht):
                q=(P-l.ankle)@l.R;q[:,2]+=an;yb=-.46*F
                if ht:
                    m=np.clip((yb-q[:,1])/.03+.5,0,1);r=Rx(-ht)   # toes stay on the ground
                    p=(q-A_(0,yb,0))@r+A_(0,yb,0);q=q+(p-q)*m[:,None]
                return q
            def f(P,l=l,loc=loc):
                q=loc(P);x=q.copy();x[:,0]=x[:,0]*l.s*1.   # outer side +
                d=ell(x,(.000,-.015*F,.030),(hw*.86,.235*F,.050));d=smin(d,ell(x,(-.004,-.47*F,.022),(hw*1.12,.275*F,.036)),.03);d=smin(d,ell(x,(-.006,-.22*F,.036),(hw*.90,.27*F,.047)),.03)
                if not bare:d=smin(d,limb(x,A_(0,-.01,.030),A_(0,.004,an+.018),[0,1],[hw*.95,hw*.93]),.025);d=smax(d,x[:,2]-(an+.012)-.12*x[:,1],.004)
                else:d=smin(d,limb(x,A_(0,-.01,.030),A_(0,0,an+.02),[0,1],[hw*.80,hw*.74]),.03)
                so=smax(smax(np.minimum(ell(x,(.0,-.015*F,.012),(hw*1.0,.262*F,.06)),np.minimum(ell(x,(-.004,-.47*F,.012),(hw*1.20,.292*F,.06)),ell(x,(-.004,-.25*F,.012),(hw*1.0,.30*F,.06)))),x[:,2]-(.024 if kind!='leather' else .016),.004),-x[:,2],.003)
                return smin(smax(d,.004-x[:,2],.003),so,.004)
            pt=[(lambda P,loc=loc:loc(P)[:,2]-(.0235 if kind!='leather' else .0145),M_(c2),None)]
            if L==2 and kind=='sneaker':
                pt+=[(lambda P,loc=loc:(lambda q:np.where(q[:,2]>.05,np.maximum(np.abs(q[:,0])-.016,np.maximum(np.abs(((q[:,1]+.15*F)%.014)-.007)-.0032,np.maximum(q[:,1]+.02*F+.03,-.36*F-q[:,1]))),.05))(loc(P)),M_(c3 or 'grey'),.005)]
                if c3:pt+=[(lambda P,loc=loc:(lambda q:np.maximum(np.abs(q[:,1]+.16*F+.5*(q[:,2]-.045))-.010,np.maximum(.030-q[:,2],q[:,2]-.064)))(loc(P)),M_(c3),.006)]
            if bare and L:pt.insert(0,(lambda P,loc=loc:(lambda q:np.maximum(np.abs(q[:,1]+(.40*F))-(.045 if kind=='slide' else .012),.02-q[:,2]))(loc(P)),M_(c),None))
            if bare and kind=='sandal' and L:pt.insert(0,(lambda P,loc=loc:(lambda q:np.maximum(np.abs(q[:,2]-.066+.25*q[:,1])-.008,q[:,1]-1))(loc(P)),M_(c),None))
            T=l.R@A_(0,-.72*F,-an+.03);lo,hi=bb([l.ankle,l.ankle+T,l.ankle+l.R@A_(0,.24*F,-an)],.055);s.add(f,lo,hi,s.skin if bare else c,[.05,.55,.95][L],(.0042,.009,.024),pt,name='shoe')
    # ---- cloth
    def sleeve(s,a,to,r0,r1,seed,P,gap=.011):
        """short (to<=1, share of the upper arm) or long sleeve (to in 1..2)"""
        b=s.b;H=b.H;L=s.lod;u=unit(a.E-a.S);v=unit(a.W-a.E);dn=A_(0,0,-1);S=a.S-u*.005*H
        if to<=1:
            t=(P-S)@u;rs=[r0*.90,r0*1.02,r1];off=[0,.002,.010 if not b.kid else .006];od=unit(dn-(dn@u)*u+A_(1e-4,0,0));d=limb(P,S,a.E,[0,.5*to,to],rs,off=off,od=od);T=to*b.ua
            if L==2:d=d-.0045*pleat(t*52+3*np.sin(P@A_(21,9,4)+seed)+(P-S)@np.cross(u,A_(0,1,0))*20)*np.clip(t/T*1.5-.45,0,1)
            d=smax(d,t-T,.003)
            if L:d=np.maximum(d,-np.maximum(limb(P,S,a.E,[0,.5*to,to],[r-gap for r in rs],off=off,od=od),T-.028-t))
            return d
        n=to-1;d=limb(P,S,a.E,[0,.4,1],[r0,r0*.88,r1*1.05]);e=limb(P,a.E,a.W,[0,.5,1],[r1*1.05,r1*.98,r1*.86]);d=smin(d,e,.025);t=(P-a.E)@v;t2=(P-a.E)@u
        if L==2:
            g=np.exp(-(length(P-a.E)/.085)**2);d=d-.0065*pleat(t*95+4*np.sin(P@A_(13,17,5)+seed))*g-.004*pleat(t2*46+3*np.sin(P@A_(19,8,11)+seed*2))*(1-g)-.004*np.exp(-((t-n*b.fa)/.05)**2)*pleat(t*150+2*np.sin(P@A_(30,30,0)))
        return smax(d,t-n*b.fa,.003)
    def folds(s,q,H,hem,kind,seed):
        """drape of a loose top"""
        if s.lod!=2:return 0
        z=q[:,2]/H;an=np.arctan2(q[:,0],-q[:,1]);N=Noise(seed+20,(.16,.16,.22));n=N(q);lo=np.clip((.74-z)/.2,0,1);w=s.b.walk;tw_=math.cos(2*math.pi*w) if w is not None else .3
        d=.010*lo*pleat(an*9+2.2*n+3*z*tw_*4)+.005*lo*pleat(an*17-3*n+20*z)
        for sx in(-1,1):   # pulls from the armpits across the chest and back
            r=np.stack([q[:,0]-sx*.085*H,q[:,2]-.765*H],1);t=np.arctan2(r[:,1],-sx*r[:,0]);l=np.hypot(r[:,0],r[:,1]);d=d+.0065*np.exp(-((l-.11)/.07)**2)*pleat(t*13+1.5*n+seed)
        d=d+.0065*np.exp(-((z-hem-.035)/.05)**2)*pleat(z*H*105+2.4*np.sin(an*2+seed)+1.2*n)*(kind=='tuck')+.0065*np.exp(-((z-.60)/.045)**2)*pleat(z*H*80+3*np.sin(an*2+seed)+n)
        return d
    def top(s,c='white',hem=.485,sl=.62,loose=.010,flare=.0,neck='crew',paint=(),collar=None,tuck=False,bot=None,belly=0.,rs=None,name='top',sr=None):
        """T-shirt, shirt, hoodie, blouse"""
        b=s.b;H=b.H;L=s.lod;R=torso_rows(b,loose,belly);m=.72 if b.m else .70
        wv,dv=[max(np.interp(z,[r[0]/H for r in R],[r[i] for r in R]) for z in(m,.66)) for i in(1,2)]
        if not tuck:R=[r if r[0]>.67*H else (r[0],max(r[1],wv*(.985 if b.m else .93)+flare*(.67*H-r[0])),max(r[2],dv*(1.03 if b.m else 1.0)+flare*(.67*H-r[0])),r[3]*.5) for r in R]
        if hem<.465:R.append((hem*H,R[0][1]+flare*(.465-hem)*H,R[0][2]+flare*(.465-hem)*H,R[0][3]))
        lf=Loft(R);kr=(.0275 if b.m else .0245)*H*(.95 if b.kid else 1);r0=kr+.006+loose*.5;r1=sr or (.0355 if b.m else .0325)*H*(.95 if b.kid else 1)
        if sl>1:r1=sr or (.0285*H+.006)
        vn=dict(crew=(.842,.0),v=(.842,.055),open=(.838,.03),polo=(.848,.035),scoop=(.828,.0))[neck]
        yk=[(A_(0,.012*H,.803*H),A_(x*b.shx,.006*H,b.shz)) for x in(-1,1)]
        def shell(q):
            d=bust(b,q,lf(q),loose*.6)
            for u,v in yk:d=smin(d,limb(q,u,v,[0,.45,1],np.array([.036,.030,.0265 if sl>0 else .022])*H*(1 if b.m else .93)+loose*.5),.03)
            return d
        def f(P):
            q=tw(b,P);d=shell(q)
            for a in b.arms:
                if sl>0:d=smin(d,s.sleeve(a,sl,r0,r1,s.seed+a.s,P),.035)
                else:d=smin(d,ell(P,a.S-A_(0,0,.0),(.026*H,.026*H,.026*H)),.03)
            d=d-s.folds(q,H,hem,'tuck' if tuck else 'free',s.seed)
            z=q[:,2];nk=vn[0]*H-.30*np.clip(-q[:,1]+.0,-.03,.09)-np.where(q[:,1]<0,np.clip(.030-np.abs(q[:,0]),0,.03)*vn[1]*28,0);d=smax(d,z-nk,.003)
            hw=(.004*np.sin(np.arctan2(q[:,0],-q[:,1])*3+s.seed) if L==2 else 0);d=smax(d,hem*H+hw-z,.004) if not tuck else smax(d+.016*np.clip((hem*H+.018*H-z)/.018,0,1),(hem-.03)*H-z,.004)
            if L and not tuck:d=np.maximum(d,-np.maximum(shell(q)+.016,z-hem*H-.035))
            if sl==0:
                for a in b.arms:d=smax(d,-limb(P,a.S-unit(a.E-a.S)*.02+A_(0,.0,.002),a.E,[0,1],[.036*H,.036*H],ext=(0,0)),.006)
            return d
        p=[a.S for a in b.arms]+[a.S+(a.E-a.S)*min(sl,1) for a in b.arms]+([a.W for a in b.arms] if sl>1 else [])+[b.pw((sx*.125*H,sy*.09*H,hem*H-.02)) for sx in(-1,1) for sy in(-1.3,1.2)]+[b.cw((0,0,.86*H))]
        lo,hi=bb(p,.055);s.shell=(lambda P:shell(tw(b,P))-s.folds(tw(b,P),H,hem,'tuck' if tuck else 'free',s.seed));s.shellL=lf;s.hemz=None if tuck else hem*H
        pt=[(g if isinstance(g,Bands) else (lambda P,g=g:g(tw(b,P))),M_(m),h) for g,m,h in paint] if L else [(lambda P,g=g:g(tw(b,P)),M_(m),None) for g,m,h in paint if h=='far']
        s.tors=s.add(f,lo,hi,c,[.30 if sl<=1 else .42,2.2,2.7][L],(.0058,.012,.032),pt,name=name);return s.tors
    def collar(s,c,neck=.0):
        """shirt collar: two folded leaves round the neck"""
        b=s.b;H=b.H;L=s.lod
        if not L:return
        r=(.036 if b.m else .032)*H
        def f(P):
            q=tw(b,P);z=q[:,2]-.845*H-.10*(q[:,1]-.012*H);y=q[:,1]-.012*H;R=r+.010+np.clip(-z,-.02,.03)*.75;ds=np.sqrt(q[:,0]**2+(y*.95)**2)-R;t=.0045 if L==2 else .007;g=np.maximum(np.abs(ds)-t,np.maximum(z-.016,-z-.022-np.clip(-y-.02,0,.05)*.7));return np.maximum(g,.006+.55*np.clip(.0-z,0,.05)-np.where(y<0,np.abs(q[:,0]),1))
        c0=b.cw((0,0,.84*H));s.add(f,c0-.13,c0+.12,c,[0,.4,.55][L],(.0042,.010,.03),name='collar')
    def over(s,region,c,w=.4,off=.007,box=None,paint=(),vox=None,name='over'):
        """a flat thing lying on the current top: straps, vest, hood ... region in torso coordinates <0"""
        b=s.b;H=b.H;sh=s.shell;f=lambda P:smax(sh(P)-off,region(tw(b,P)),.003) if s.lod else np.maximum(sh(P)-off-.004,region(tw(b,P)))
        def g(P):d=f(P);return np.maximum(d,-(sh(P)+.012))
        lo,hi=box or bb([b.pw((-.12*H,-.10*H,.5*H)),b.pw((.12*H,.10*H,.5*H)),b.cw((-.12*H,-.10*H,.86*H)),b.cw((.12*H,.10*H,.86*H))],.05)
        return s.add(g if s.lod==2 else f,lo,hi,c,w if isinstance(w,float) or isinstance(w,int) else w[s.lod],vox or (.0048,.011,.03),[(lambda P,k=k:k(tw(b,P)),M_(m),h) for k,m,h in paint] if s.lod else [],name=name)
    def pants(s,c='denim',to=1.93,fit=1.,hem=None,waist=.565,seat=.010,paint=(),belt=None,rolled=False):
        """to: 1..2 share of the leg (1.35 = knee shorts below the knee is >1)"""
        b=s.b;H=b.H;L=s.lod;k=fit*(1 if b.m else .97)*(.96 if b.kid else 1)*(.6+.4*b.bulk);R=[(z,w,d,y) for z,w,d,y in torso_rows(b,seat) if z<=.66*H];lf=Loft(R);n=min(to,1);m=to-1;sd=s.seed+40
        h1=np.array([.056,.054,.049,.045])*H*k;h2=np.array([.0435,.0415,.0405,.041 if hem is None else hem])*H*k
        def f(P):
            q=tw(b,P);d=smax(smax(lf(q),q[:,2]-waist*H,.004),.455*H-q[:,2],.02)
            if L:
                for sx in(-1,1):d=smin(d,ell(q,(sx*.043*H,.034*H,.505*H),(.046*H,.040*H,.050*H)),.03)
            for l in b.legs:
                u=unit(l.knee-l.hip);v=unit(l.ankle-l.knee);bk=unit(l.R@A_(0,1,0));t=(P-l.hip)@u
                e=limb(P,l.hip,l.knee,[0,.3,.7,1],h1)
                if to<=1:
                    if L==2:e=e-.010*pleat(t*38+2.5*np.sin(P@A_(16,11,7)+sd)+(P-l.hip)@A_(l.s*24,14,0))*np.clip(t/.2,0,1)
                    T=to*b.th;e=smax(e,t-T,.003)
                    if L:e=np.maximum(e,-np.maximum(limb(P,l.hip,l.knee,[0,.3,.7,1],h1-.013),T-.035-t))
                else:
                    g=limb(P,l.knee,l.ankle,[0,.3,.7,1],h2,off=np.array([0,.004,.006,.003])*H,od=bk);t2=(P-l.knee)@v
                    if L==2:
                        w=np.exp(-(length(P-l.knee)/.11)**2);g=g-.012*w*pleat(t2*62+3*np.sin((P-l.knee)@A_(30,0,0)+sd)+(P-l.knee)@bk*34);e=e-.012*w*pleat(t2*62+3*np.sin((P-l.knee)@A_(30,0,0)+sd)+(P-l.knee)@bk*34)
                        g=g-.0085*np.exp(-((t2-b.sh*.90)/.07)**2)*pleat(t2*92+3.2*np.sin(P@A_(24,31,0)+sd))-.006*pleat(t2*36+(P@A_(30,22,0)))
                    e=smin(e,g,.02);T=m*b.sh;e=smax(e,t2-T,.003)
                    if L:e=np.maximum(e,-np.maximum(np.maximum(limb(P,l.knee,l.ankle,[0,.3,.7,1],h2-.012,off=np.array([0,.004,.006,.003])*H,od=bk),T-.03-t2),-(t2)))
                if L==2:  # pulls at the groin
                    r=P-l.hip;e=e-.010*np.exp(-(length(r-u*.03)/.13)**2)*pleat((r@A_(l.s*46,0,60))+2*np.sin(P@A_(18,14,0)+sd))
                d=smin(d,e,.022)
            if getattr(s,'hemz',None) and L:d=np.maximum(d,np.minimum(s.shell(P)+.013,1)+np.where(q[:,2]>s.hemz+.012,0,-1.))
            return d
        pt=[(g,M_(m_),h) for g,m_,h in paint] if L else []
        if belt and L:pt.append((lambda P:.012-(tw(b,P)[:,2]-(waist-.022)*H),M_(belt),None))
        P_=[b.pw((sx*.11*H,sy*.08*H,.60*H)) for sx in(-1,1) for sy in(-1,1)]+[l.hip for l in b.legs]+[l.knee for l in b.legs]+([l.knee+(l.ankle-l.knee)*m for l in b.legs] if to>1 else []);lo,hi=bb(P_,.085);s.add(f,lo,hi,c,[.40,1.9,2.3][L],(.0062,.013,.034),pt,name='pants')
    def skirt(s,c,hem=.30,waist=.60,flare=.30,n=11,amp=.016,paint=(),o=.008,extra=None):
        """A-line skirt or lower part of a dress; the legs push it out"""
        b=s.b;H=b.H;L=s.lod;R=[r for r in torso_rows(b,o) if r[0]>.49*H and r[0]<.66*H];w0,d0=max(r[1] for r in R),max(r[2] for r in R);hz=hem*H;R+=[(hz,w0+flare*(.49*H-hz)*.55,d0+flare*(.49*H-hz)*.62,.004)];lf=Loft(R,.03);N=Noise(s.seed+60,(.2,.2,.35))
        def body(P,q,x):
            d=lf(q)-x
            for l in b.legs:d=smin(d,np.minimum(limb(P,l.hip,l.knee,[0,1],[.052*H-x,.045*H-x]),limb(P,l.knee,l.ankle,[0,1],[.045*H-x,.050*H-x])),.10)
            return d
        def f(P):
            q=tw(b,P);z=q[:,2];e=np.clip((.53*H-z)/(.53*H-hz),0,1.1);d=body(P,q,0)
            if L:an=np.arctan2(q[:,0],-q[:,1]);d=d-amp*(e**1.2)*(np.cos(an*n+(1.3*N(q) if L==2 else 0))+.35*(np.cos(an*(2*n+1)+2*N(q)) if L==2 else 0))
            wz=P[:,2]-(hz+(b.Op[2]-b.hz));d0=d
            d=smax(smax(d,-wz,.004),z-waist*H,.004)
            if L:d=np.maximum(d,-np.maximum(d0+.020,wz-.09))
            if getattr(s,'hemz',None) and L:d=np.maximum(d,np.minimum(s.shell(P)+.010,1)+np.where(z>s.hemz+.012,0,-1.))
            return d
        w=w0+flare*(.49*H-hz)+.07;P_=[b.Op+A_(sx*w,sy*(w+.04),hz-b.hz-.02) for sx in(-1,1) for sy in(-1,1)]+[b.pw((0,0,waist*H))]+([l.knee for l in b.legs] if hem<.32 else [])+([l.ankle for l in b.legs] if hem<.2 else []);lo,hi=bb(P_,.05);hi[2]=b.pw((0,0,waist*H))[2]+.03
        s.add(f,lo,hi,c,[.34,1.9,2.2][L],(.0068,.014,.036),[(lambda P,g=g:g(P),M_(m),h) for g,m,h in paint] if L else [],name='skirt')
    # ---- hard things
    def poly(s,P,F,m,flat=True):s.raw.append((np.asarray(P,float),np.asarray(F,int),M_(m),flat))
    def slab(s,a,b_,m):
        n=len(a);P=list(a)+list(b_);F=[]
        for i in range(1,n-1):F+=[(0,i+1,i),(n,n+i,n+i+1)]
        for i in range(n):j=(i+1)%n;F+=[(i,j,n+j),(i,n+j,n+i)]
        s.poly(P,F,m)
    def box(s,c,R,h,m):
        c=np.asarray(c);q=[(-1,-1),(1,-1),(1,1),(-1,1)];s.slab([c+R@A_(x*h[0],y*h[1],-h[2]) for x,y in q],[c+R@A_(x*h[0],y*h[1],h[2]) for x,y in q],m)
    def tube(s,pts,r,m,n=6,cap=True):
        pts=[np.asarray(p,float) for p in pts];r=r if isinstance(r,(list,tuple)) else [r]*len(pts);P=[];F=[];u=None;loop=np.allclose(pts[0],pts[-1])
        for i,p in enumerate(pts):
            d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)] if not(loop and i in(0,len(pts)-1)) else pts[1]-pts[-2];d/=np.linalg.norm(d)+1e-9;u=np.cross(d,[.31,.2,.93]) if u is None else u-(u@d)*d;u/=np.linalg.norm(u);w=np.cross(d,u);P+=[p+r[i]*(u*math.cos(2*math.pi*k/n)+w*math.sin(2*math.pi*k/n)) for k in range(n)]
        for i in range(len(pts)-1):
            for k in range(n):a,b_=i*n+k,i*n+(k+1)%n;F+=[(a,b_,b_+n),(a,b_+n,a+n)]
        if cap and not loop:
            e=(len(pts)-1)*n
            for k in range(1,n-1):F+=[(0,k+1,k),(e,e+k,e+k+1)]
        s.poly(P,F,m,False)
    def ball(s,c,r,m,n=8,sq=(1,1,1)):
        c=np.asarray(c,float);k=max(n//2,2);P=[c-np.array([0,0,r*sq[2]])];F=[]
        for i in range(1,k):t=math.pi*i/k;P+=[c+np.array([r*sq[0]*math.sin(t)*math.cos(2*math.pi*j/n),r*sq[1]*math.sin(t)*math.sin(2*math.pi*j/n),-r*sq[2]*math.cos(t)]) for j in range(n)]
        P.append(c+np.array([0,0,r*sq[2]]));e=len(P)-1
        for j in range(n):
            q=(j+1)%n;F.append((0,1+q,1+j));o=1+(k-2)*n;F.append((e,o+j,o+q))
            for i in range(k-2):a,b_=1+i*n+j,1+i*n+q;F+=[(a,b_,b_+n),(a,b_+n,a+n)]
        s.poly(P,F,m,False)
    def text(s,t,xc,z,h,m,back=False,yaw=0.,part=None,sp=1.05,font='/System/Library/Fonts/STHeiti Medium.ttc'):s.decals.append((t,xc,z,h,M_(m),back,part or s.tors,sp,font)) if s.lod==2 else None
    # ---- bags etc.
    def backpack(s,c='bag',c2='strap',size=1.,both=True):
        b=s.b;H=b.H;L=s.lod;k=size*H/1.72;zc=.690*H;hy=.066*k;yb=.070*H*(.5+.5*b.bulk)+.018+hy;C=A_(0,yb,zc);I=np.eye(3,dtype=np.float32);N=Noise(s.seed+70,(.12,.12,.14))
        def f(P):
            q=(P-b.Oc)@b.Rc;q[:,2]+=b.zc;d=rbox(q,C,I,(.142*k,hy,.215*k),.062*k);d=smin(d,rbox(q,C+A_(0,hy*.95,-.075*k),I,(.115*k,.038*k,.115*k),.032*k),.010)
            if L==2:
                d=d-.003*N(q);x=np.abs(rbox(q,C,I,(.142*k,hy*3,.215*k),.062*k)+.012);d=d+.0035*np.exp(-(np.abs(q[:,1]-C[1]+.012)/.004)**2)   # zip line
                for sx in(-1,1):d=np.minimum(d,limb(q,C+A_(sx*.150*k,.0,-.19*k),C+A_(sx*.150*k,.0,-.055*k),[0,1],[.030*k,.031*k]))
            return d
        lo,hi=bb([b.cw(C+A_(sx*.18*k,sy*.13*k,sz*.24*k)) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)],.02);s.add(f,lo,hi,c,[.12,.8,1.3][L],(.0068,.014,.035),[(lambda P:(lambda q:np.maximum(np.abs(q[:,2]-C[2]-.045*k)-.004,.09*k-q[:,1]+C[1]-.03))((P-b.Oc)@b.Rc+A_(0,0,b.zc)),M_(c2),.01)] if L==2 else [],name='backpack')
        def reg(q):
            z=q[:,2]/H;xc=(.062+.10*np.clip(.72-z,0,.1)+.05*np.clip(z-.76,0,.05))*H;e=np.abs(np.abs(q[:,0])-xc)-(.022 if not b.kid else .015);e=np.maximum(e,np.where(q[:,1]<.02,.640*H-q[:,2],.70*H-q[:,2]))
            low=np.maximum(np.abs(q[:,2]-(.640*H-.10*(np.abs(q[:,0])-xc)))-.011,xc-np.abs(q[:,0]));e=np.minimum(e,np.where(q[:,1]<.09*H,low,1));return e if both else np.maximum(e,-q[:,0])
        if L:s.over(reg,c2,[0,.55,.75],off=.009)
    def crossbody(s,sx=1,c='strap',bag='bag',size=(.085,.032,.06),wide=.010,z=.50):
        """strap from the shoulder on side -sx down to a bag at the hip on side sx"""
        b=s.b;H=b.H;p0=(-sx*.045*H,.835*H);p1=(sx*.105*H,(z+.03)*H);d=np.array([p1[0]-p0[0],p1[1]-p0[1]]);d/=np.linalg.norm(d);n=(-d[1],d[0]);C=b.pw((sx*(.100*H+.030),-.050*H,z*H));L=s.lod
        if L:s.over(lambda q:np.maximum(np.abs((q[:,0]-p0[0])*n[0]+(q[:,2]-p0[1])*n[1])-wide,z*H-q[:,2]),c,[0,.35,.5],off=.006)
        R=b.Rp@Rz(sx*62);s.add(lambda P:np.minimum(rbox(P,C,R,size,.018),rbox(P,C+R@A_(0,-.006,size[2]*.35),R,(size[0]*1.02,size[1]*1.02,size[2]*.68),.014)),*bb([C],max(size)*1.45),bag,[.05,.3,.5][L],(.005,.012,.03),name='bag')
    def tote(s,side=1,c='bagc',c2=None,txt=None):
        b=s.b;H=b.H;L=s.lod;a=b.arms[0 if side<0 else 1];top=b.cw((side*.088*H,.012*H,.838*H));C=b.pw((side*(.122*H+.030),.045*H,.545*H));R=b.Rp@Rx(5);k=H/1.62;hx,hy,hz=.030*k,.165*k,.185*k;N=Noise(s.seed+80,(.05,.13,.2))
        def f(P):
            q=(P-C)@R;t=np.clip((hz-q[:,2])/(2*hz),0,1);q2=q.copy();q2[:,0]=q[:,0]/(.45+.75*t)
            return rbox(q2,A_(0,0,0),np.eye(3,dtype=np.float32),(hx,hy*1.,hz),.022)-(.004*N(q) if L==2 else 0)
        p=s.add(f,*bb([C+R@A_(x*.05,y*hy,z*hz) for x in(-1,1) for y in(-1,1) for z in(-1,1)],.03),c,[.08,.45,.8][L],(.0062,.013,.035),name='tote')
        if L:
            for x in(-.012,.012):s.tube([C+R@A_(x,-.075*k,hz-.02),top*.35+(C+R@A_(x,-.05*k,hz))*.65,top+A_(side*.012,-.012,.004),top+A_(side*.012,.014,.004),top*.35+(C+R@A_(x,.05*k,hz))*.65,C+R@A_(x,.075*k,hz-.02)],.0055,c2 or c,5 if L==2 else 3)
    def carry(s,side,kind='gift',c='paper'):
        """bag hanging from the hand"""
        a=s.b.arms[0 if side<0 else 1];g=a.W+a.f*.085+a.n*.018;L=s.lod;R=Rz(8*side)
        if kind=='gift':
            C=g-A_(0,0,.155+.12);s.box(C,R,(.045,.115,.14),c)
            if L:
                for x in(-.03,.03):s.tube([C+R@A_(x,-.05,.13),g+A_(0,-.008,0),g+A_(0,.008,0),C+R@A_(x,.05,.13)],.003,'offwhite',4 if L==2 else 3)
            if L==2:
                for sx in(-1,1):s.box(C+R@A_(sx*.0455,0,.02),R,(.0008,.055,.045),'offwhite')
        else:
            C=g-A_(0,0,.25);N=Noise(3,(.09,.09,.12));s.add(lambda P:smin(ell(P,C,(.075,.115,.13))-(.010*N(P) if L==2 else 0),limb(P,C+A_(0,0,.09),g-A_(0,0,.005),[0,1],[.035,.009]),.03),*bb([C-A_(0,0,.13),g],.13),c,[.08,.35,.6][L],(.0065,.014,.035),name='shopping')
    def phone(s,C,R,c='screen',big=1.):
        s.box(C,R,(.0375*big,.0045,.078*big),'phone')
        if s.lod==2:s.box(C+R@A_(0,.0047,0),R,(.0345*big,.0004,.074*big),c);s.box(C+R@A_(-.018,-.0050,.052),R,(.013,.0012,.015),'grey2')
    def umbrella(s,side,c='umbg',c2=None,r=.50,tilt=(4,0)):
        a=s.b.arms[0 if side<0 else 1];g=a.W+a.f*.075+a.n*.022;R=Ry(tilt[1])@Rx(tilt[0]);L=s.lod;top=s.b.Oh[2]+.23;h=(top-g[2])+.10;n=8;m=[2,3,7][L];sub=[1,1,4][L];rise=.20*r/.5;C=lambda p:g+R@A_(*p)
        def pt(i,j):   # j in rib steps
            t=i/m;ang=2*math.pi*j/(n*sub);f=(j%sub)/sub if sub>1 else 0;sag=4*f*(1-f);rr=r*math.sin(t*1.25)/math.sin(1.25);z=h-rise*(1-math.cos(t*1.25))/(1-math.cos(1.25));q=rr*(math.cos(math.pi/n)/math.cos((f-.5)*2*math.pi/n) if sub>1 else 1);return q*(1-.035*sag*t),z-.012*sag*t,ang
        for side_ in(0,1):
            P=[C((0,0,h-side_*.003))];F=[]
            for i in range(1,m+1):
                for j in range(n*sub):q,z,an=pt(i,j);P.append(C((q*math.cos(an),q*math.sin(an),z-side_*.003)))
            for j in range(n*sub):
                k=(j+1)%(n*sub);F.append((0,1+j,1+k))
                for i in range(m-1):x,y=1+i*n*sub+j,1+i*n*sub+k;F+=[(x,x+n*sub,y+n*sub),(x,y+n*sub,y)]
            s.poly(P,F if not side_ else [t[::-1] for t in F],c if not side_ else (c2 or c),L!=2)
        s.tube([C((0,0,-.07)),C((0,0,h+.03))],.0045 if L else .008,'silver',6 if L==2 else 3,cap=L==2)
        if L:s.tube([C((0,0,-.085)),C((0,0,.055))],.0115,'phone',8 if L==2 else 4)
        if L==2:
            for j in range(n):
                an=2*math.pi*j/n;q=[pt(i,j*sub) for i in range(1,m+1)];s.tube([C((x*math.cos(an),x*math.sin(an),z-.006)) for x,z,_ in q],.0016,'silver',3);s.tube([C((0,0,h-.20)),C((q[3][0]*math.cos(an),q[3][0]*math.sin(an),q[3][1]-.008))],.0014,'silver',3)
    def bouquet(s,C,d,c='fl1',k=1.):
        d=unit(d);u=unit(np.cross(d,A_(1,.2,.1)));w=np.cross(d,u);L=s.lod;C=np.asarray(C)
        s.tube([C-d*.17*k,C-d*.02*k,C+d*.10*k],[.022*k,.055*k,.125*k],'wrap',[4,7,14][L]);r=np.random.default_rng(3)
        for i in range([1,6,22][L]):
            a=i*2.4;q=.10*k*math.sqrt((i+.5)/[1,6,22][L]);s.ball(C+d*(.115+.035*(1-(q/.1/k)**2))*k+u*q*math.cos(a)+w*q*math.sin(a),[.10,.045,.027][L]*k,c if i%3 else 'fl2' if c=='fl1' else 'white',[4,5,8][L])
        if L==2:
            for i in range(12):a=i*2.1;s.ball(C+d*.10*k+u*.105*k*math.cos(a)+w*.105*k*math.sin(a),.022*k,'leaf',5,(1,1,.6))
    # ---- outfits made of several parts
    def vest(s,c='vest',logo=True,c2=None):
        b=s.b;H=b.H
        def reg(q):
            z=q[:,2]/H;arm=np.sqrt(((np.abs(q[:,0])-.125*H)/(.046*H))**2+((q[:,2]-.785*H)/(.075*H))**2)-1;neck=np.where(q[:,1]<.0,.020*H*1.+np.clip(z-.70,0,1)*.17*H-np.abs(q[:,0]),(q[:,2]-.835*H)*4);v=np.where(q[:,1]<0,np.where(z>.71,neck,.0022-np.abs(q[:,0])),neck);return np.maximum(np.maximum(-arm*.04*H,v),np.maximum(.497*H-q[:,2],q[:,2]-.842*H))
        if s.lod==0:s.tors.paint=[(lambda P:(lambda q:np.maximum(np.abs(q[:,0])-.088*H,q[:,2]-.80*H))(tw(b,P)),M_(c),None)];s.tors.w=.42;return
        p=s.over(reg,c,[.30,1.7,1.9],off=.014,vox=(.0056,.012,.03),paint=([(lambda q:np.minimum(np.abs(q[:,2]-.60*H),np.abs(q[:,2]-.70*H))-.020,c2,None)] if c2 else []),name='vest')
        if logo:
            s.text('清华大学紫荆志愿者',0,.603*H,.0190*H,'white',True,part=p);s.text('TSINGHUA UNIVERSITY ZIJING VOLUNTEER',0,.592*H,.0072*H,'white',True,part=p)
            # bauhinia cloud mark on the back, small heart on the chest
            def flower(q,x0,z0,R):
                x,z=(q[:,0]-x0)/R,(q[:,2]-z0)/R;d=9.
                for i in range(5):a=math.pi/2+i*2*math.pi/5;d=np.minimum(d,np.sqrt((x-.62*math.cos(a))**2+(z-.55*math.sin(a))**2)-.46)
                return d*R
            R=.050*H;bkm=lambda q:np.where(q[:,1]>0,np.maximum(flower(q,0,.700*H,R),-flower(q,0,.700*H,R*.86)),.05);face=lambda q:np.where(q[:,1]>0,flower(q,0,.697*H,R*.42),.05)
            heart=lambda q:np.where(q[:,1]<0,np.hypot((q[:,0]-.042*H),(q[:,2]-.715*H)*1.0-np.abs(q[:,0]-.042*H)*.7)-.013*H,.05)
            if s.lod==2:p.paint+=[(lambda P:bkm(tw(b,P)),M_('white'),.010),(lambda P:face(tw(b,P)),M_('white'),.010),(lambda P:heart(tw(b,P)),M_('white'),.008)]
        if s.lod and logo:   # lanyard and badge
            s.over(lambda q:np.where(q[:,1]<0,np.maximum(np.abs(np.abs(q[:,0])-(.006+.30*np.clip(q[:,2]-.665*H,0,1)))-.006,.665*H-q[:,2]),.05),'purple',[0,.2,.4],off=.021,vox=(.0046,.012,.03));C=b.cw((0,-.080*H-.024,.635*H));s.box(C,b.Rc@Rx(3),(.029,.002,.042),'white')
            if s.lod==2:s.box(C+b.Rc@A_(0,-.0024,.018),b.Rc@Rx(3),(.024,.0006,.010),'purple')
    def gown(s,c='robe',panel='panel',hem=.165,band='bandy'):
        """2021 purple degree gown: coloured front panel, wide sleeves with line drawing, V hood with yellow inner band, badge, mortarboard"""
        b=s.b;H=b.H;L=s.lod;R=torso_rows(b,.016);w0,d0=.098*H+.016,.070*H+.016;R=[r if r[0]>.70*H else None for r in R];R=[r for r in R if r];R+=[(.66*H,w0*1.0,d0,.0),(.50*H,w0*1.13,d0*1.18,.0),(hem*H,w0*1.52,d0*1.75,.006)];lf=Loft(R,.03);N=Noise(s.seed+90,(.2,.2,.5));hz=hem*H
        yk=[(A_(0,.012*H,.803*H),A_(x*b.shx,.006*H,b.shz)) for x in(-1,1)]
        def base(P,q,x):
            d=bust(b,q,lf(q),.01)-x
            for u,v in yk:d=smin(d,limb(q,u,v,[0,.45,1],np.array([.036,.033,.031])*H+.006-x),.03)
            for l in b.legs:d=smin(d,np.minimum(limb(P,l.hip,l.knee,[0,1],[.055*H-x,.052*H-x]),limb(P,l.knee,l.ankle,[0,1],[.052*H-x,.062*H-x])),.12)
            return d
        def fold(q):
            if not L:return 0
            z=q[:,2]/H;e=np.clip((.76-z)/.55,0,1);an=np.arctan2(q[:,0],-q[:,1]);n=N(q) if L==2 else 0;calm=1-.75*np.exp(-(an/.50)**2);return calm*(.020*e*np.cos(an*9+1.1*n+.6)+(.007*e*np.cos(an*19+2*n) if L==2 else 0))
        def f(P):
            q=tw(b,P);z=q[:,2];d=base(P,q,0)-fold(q);wz=P[:,2]-(hz+b.Op[2]-b.hz);d0=d
            d=smax(d,z-.842*H,.004)
            for a in b.arms:
                u=unit(a.E-a.S);v=unit(a.W-a.E);dn=A_(0,.10,-1);W=a.W+v*.015;D=unit(dn);e=limb(P,a.S,a.E,[0,.3,1],[.034*H,.041*H,.046*H]);e=smin(e,limb(P,a.E,W+v*.04,[0,1],[.046*H,.040*H]),.03);q1=W+v*.04;hang=.205*H/1.62*1.62*.62;Tz=tri(P,a.E-u*.04,q1,q1+D*hang)-.026*H*(1);Tz=Tz+(.007*np.cos((P-a.E)@v*55+2*N(P)) if L==2 else 0);e=smin(e,Tz,.05)
                t=(P-W)@v;nrm=v;e=smax(e,t,.004)
                if L:e=np.maximum(e,-np.maximum(np.minimum(tri(P,a.E-u*.04,q1,q1+D*hang)-.026*H+.011,limb(P,a.E,q1,[0,1],[.035*H,.040*H-.010])),-.13-t))
                d=smin(d,e,.022)
            d=smax(d,-wz,.004)
            if L:d=np.maximum(d,-np.maximum(d0+.022,wz-.10))
            return d
        s.shell=lambda P:base(P,tw(b,P),0)-fold(tw(b,P))
        def pan(q):z=q[:,2]/H;return np.where(q[:,1]<0,np.abs(q[:,0])-(.052+.014*np.clip((.75-z)/.55,0,1))*H,.05)
        pt=[(lambda P:np.maximum(pan(tw(b,P)),np.abs(tw(b,P)[:,0])*0-1),M_(panel),.03 if L==2 else None)]
        if L==2:
            pt.append((lambda P:np.where(tw(b,P)[:,1]<0,np.abs(tw(b,P)[:,0])-.0022,.05),M_('robed'),.02))
            for a in b.arms:   # embroidered line round the cuff
                v=unit(a.W-a.E)
                def ln(P,a=a,v=v):t=(P-a.W)@v;q=tw(b,P);return np.maximum(np.maximum(np.abs(t+.022+.007*np.sin((P-a.W)@A_(40,40,90)))-.006,length(P-a.W)-.26),.014-(base(P,q,0)-fold(q)))
                pt.insert(0,(ln,M_('lilac'),.011))
        w=.24*H/1.72+.12;P_=[A_(b.Op[0]+sx*w,b.Op[1]+sy*w,b.Op[2]-b.hz+hz-.02) for sx in(-1,1) for sy in(-1,1)]+[a.S for a in b.arms]+[a.E for a in b.arms]+[a.W-A_(0,0,.24) for a in b.arms]+[a.W for a in b.arms]+[l.ankle for l in b.legs]+[b.cw((0,0,.85*H))];lo,hi=bb(P_,.06);lo[2]=b.Op[2]-b.hz+hz-.03
        s.tors=s.add(f,lo,hi,c,[.60,4.2,4.4][L],(.0068,.014,.036),pt,name='gown')
        def Vd(q):return np.where(q[:,1]<.010*H,np.abs(q[:,0])*.92-.386*np.maximum(q[:,2]-.745*H,-.02),(.842*H-q[:,2]))   # + outside the V opening
        def reg(q):
            z=q[:,2]/H;front=np.maximum(-Vd(q),(np.abs(q[:,0])*.95-(q[:,2]-.690*H))*.72);back=np.maximum(np.maximum(np.abs(q[:,0])-(.092-.22*np.clip(.80-z,0,1))*H*1.05,.60*H-q[:,2]),q[:,2]-.846*H);return np.where(q[:,1]<.010*H,front,back)
        inner=lambda q:np.where(q[:,1]<.010*H,Vd(q)-.022*H,(.812*H-q[:,2]))
        fl=lambda q:(np.sin(q[:,0]*95+2*np.sin(q[:,2]*40))*np.sin(q[:,2]*95+q[:,1]*70)+.15)*.01
        if L:s.over(reg,'hood',[0,1.0,1.7],off=.009,vox=(.0048,.011,.03),paint=([(fl,'hoodb',.013)] if L==2 else [])+[(inner,band,.01 if L==2 else None)],name='hood')
        # shirt front in the V
        s.over2=None
        if L:
            C=b.cw((.058*H,-.083*H,.700*H));n=b.Rc@unit((.25,-1,.10));u=unit(np.cross(n,A_(0,0,1)));w_=np.cross(n,u);C=s.onto(C,n)
            s.disc(C+n*.004,n,.021 if L==2 else .022,'goldp',18 if L==2 else 7,.004)
            if L==2:s.disc(C+n*.0082,n,.015,'leather',16,.0006);s.disc(C+n*.0089,n,.012,'goldp',14,.0006);Q=b.Rc;s.box(C-w_*.0*1-A_(0,0,.026),np.stack([u,-n,A_(0,0,1)],1),(.016,.002,.016),'robed')
            for z in(.665,.625):
                if L==2:c0=s.onto(b.cw((0,-.09*H,z*H)),b.Rc@A_(0,-1,0));s.ball(c0,.0075,'leather',6);s.box(c0,b.Rc,(.026,.004,.0035),'leather')
    def onto(s,C,n):
        """move C along n onto the current shell"""
        C=np.asarray(C,np.float32)
        for _ in range(12):C=C-n*float(s.shell(C[None])[0])*.9
        return C
    def disc(s,C,n,r,m,k,t):
        u=unit(np.cross(n,A_(.1,.2,1)));w=np.cross(n,u);q=[(math.cos(2*math.pi*i/k),math.sin(2*math.pi*i/k)) for i in range(k)];s.slab([C-n*t*.5+(u*x+w*y)*r for x,y in q],[C+n*t*.5+(u*x+w*y)*r for x,y in q],m)
# ------------------------------------------------------------------ figure(s) -> object
_tx={}
def glyphs(t,font,sp):
    k=(t,font,sp)
    if k not in _tx:
        c=bpy.data.curves.new('t','FONT');c.body=t;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=1;c.align_x='CENTER';c.space_character=sp;c.resolution_u=2;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);me.calc_loop_triangles()
        _tx[k]=(np.array([v.co for v in me.vertices]).reshape(-1,3),np.array([t_.vertices for t_ in me.loop_triangles]).reshape(-1,3));bpy.data.objects.remove(o);bpy.data.meshes.remove(me);bpy.data.curves.remove(c)
    return _tx[k]
LIMIT=(150,2000,40000)
def assemble(name,figs,lod,place=None):
    """figs: list of Figure; place: list of (x,y,yaw)"""
    lim=LIMIT[lod];tw_=sum(p.w for g in figs for p in g.parts);raw=sum(len(r[1]) for g in figs for r in g.raw);tgt=min((lim-raw)*(.93,.86,.80)[lod],(200,2000,29000)[lod]);cache={}
    for attempt in range(6):
        VV,FF,MM,SS=[],[],[],[];n=0;cnt={}
        for gi,g in enumerate(figs):
            R=np.eye(3);T=np.zeros(3)
            if place:R=Rz(place[gi][2]).astype(float);T=np.array([place[gi][0],place[gi][1],0.])
            def push(P,F,M,flat):
                nonlocal n
                if len(F):VV.append(P@R.T+T);FF.append(F+n);MM.append(M);SS.append(np.full(len(F),not flat));n+=len(P)
            for i,p in enumerate(g.parts):
                if (gi,i) not in cache:cache[gi,i]=mesh_sdf(p.f,p.lo,p.hi,p.vox[2-lod])
                P,F=reduce_(*cache[gi,i],max(int(tgt*p.w/tw_),4))
                if lod==2 and any(d[6] is p for d in g.decals):bv=BVHTree.FromPolygons(P.tolist(),F.tolist())
                M=np.full(len(F),p.mat,object);base=len(F)
                if lod:
                    for f,m,h in p.paint:P,F,M=bands(P,F,M,lambda X,b=g.b:tw(b,X),f,m,lod) if isinstance(f,Bands) else cut(P,F,M,f,m,h*(1+.25*attempt) if h and (lod==2 or p.name=='head') else None,base*(1.7-.15*attempt)+3000)
                else:
                    C=P[F].mean(1).astype(np.float32)
                    for f,m,h in p.paint:M[f(C)<0]=m
                push(P,F,M,False);cnt[g.parts[i].name]=cnt.get(p.name,0)+len(F)
                if lod==2:
                    for t,xc,z,h,m,back,pp,sp,font in g.decals:
                        if pp is not p:continue
                        q,f=glyphs(t,font,sp);b=g.b;sg=1 if back else -1;X=q[:,0]*h*(-sg)+xc;Zz=z+q[:,1]*h;d=V(b.Rc@A_(0,-sg,0));W=[]
                        for x,zz in zip(X,Zz):
                            o=b.cw((x,sg*.5,zz));l,nn,_,_=bv.ray_cast(V(o),d);W.append(np.array(l)-np.array(d)*.0022 if l is not None else o*np.nan)
                        W=np.array(W);ok=~np.isnan(W[f]).any((1,2));f=f[ok];W=np.nan_to_num(W);nr=np.cross(W[f[:,1]]-W[f[:,0]],W[f[:,2]]-W[f[:,0]])@np.array(d);f=np.where((nr>0)[:,None],f[:,::-1],f);push(W,f,np.full(len(f),m,object),True)
            for P,F,m,flat in g.raw:push(P,F,np.full(len(F),m,object),flat)
        P,F,M,S_=np.concatenate(VV),np.concatenate(FF),np.concatenate(MM),np.concatenate(SS)
        if len(F)<=lim:break
        if os.environ.get('PW_STAT') and attempt>1:print('  retry',name,len(F),cnt)
        tgt*=min(.93,(lim-raw)/max(len(F)-raw,1)*.97)
    P[:,2]-=P[:,2].min();P[:,:2]-=((P[:,:2].min(0)+P[:,:2].max(0))/2 if place else 0)
    used=np.zeros(len(P),bool);used[F]=True;ix=np.cumsum(used)-1;P,F=P[used],ix[F]
    me=bpy.data.meshes.new(name);me.from_pydata(P.tolist(),[],F.tolist());ms=sorted(set(M.tolist()));[me.materials.append(kit.mat(m)) for m in ms];d={m:i for i,m in enumerate(ms)};me.polygons.foreach_set('material_index',[d[m] for m in M]);me.polygons.foreach_set('use_smooth',S_)
    me.uv_layers.new(name='UVMap');me.update()
    try:me.set_sharp_from_angle(angle=rad((75,62,55)[lod]))
    except Exception:pass
    if len(me.polygons)!=len(F):print('PW polygon loss',name)
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if os.environ.get('PW_STAT'):print('STAT',name,lod,len(F),'size',np.round(np.ptp(P,axis=0),2),{M_n:int((M==M_n).sum()) for M_n in ms} if lod==0 else '',flush=True)
    return o
def figure(lod,seed,skin='skin0',lip='lip0',**pose):return Figure(solve(**pose),lod,seed,skin,lip)
# ------------------------------------------------------------------ the people
def W00(L):
    g=figure(L,1,'skin1',H=1.76,sex='m',walk=.98);g.head('short');g.armskin(.45);g.top('white',sl=.66,loose=.014);g.pants('dark',.93,1.16);g.legskin(sock=.20,top=.6);g.shoes('sneaker','shoew','sole','navy');g.backpack('bag');g.text('TSINGHUA',0,1.245,.028,'purple');return g
def W01(L):
    g=figure(L,2,'skin3',H=1.63,sex='f',walk=.53,arms={1:dict(sw=-3,el=16,ab=13)});g.head('pony','hair1');g.armskin(.4);g.top('white',sl=.60,hem=.50,loose=.012);g.pants('denimw',1.90,1.0);g.shoes('sneaker','shoew','sole');g.legskin(top=.99);g.tote(1);return g
def W02(L):
    g=figure(L,3,'skin0',H=1.73,sex='m',walk=.33,amp=.85,head=(24,0,0),arms={-1:dict(W=(-.045,-.30,1.16),pole=(-.7,.4,-1),f=(.55,-.62,.55),n=(.2,.75,.62),grip='phone')});g.head('fringe',glasses=True);g.armskin(.45);g.top('navy',sl=.64,loose=.013);g.pants('denimd',1.93,1.02);g.shoes('sneaker','shoeb','sole','grey');g.backpack('bagn')
    a=g.b.arms[0];g.phone(a.W+a.f*.095+a.n*.022,np.stack([unit(np.cross(a.n,a.f)),-a.n,a.f],1)@np.diag(A_(1,-1,1)));return g
def W03(L):
    g=figure(L,4,'skin3',H=1.62,sex='f',walk=.06,amp=.85,arms={-1:dict(W=(-.12,-.20,1.17),pole=(-.6,.5,-1),f=(.05,-.35,.95),n=(.8,-.5,-.1),grip='hold')});g.head('long');g.armskin(.4);dot=lambda P:0*P[:,0]+1
    g.top('pink',sl=.75,hem=.585,tuck=True,neck='v',loose=.010,sr=.038*1.62);g.skirt('pink',.20,.60,.38,12);g.legskin(top=.5);g.shoes('sandal','offwhite','gum');g.umbrella(-1,'umbg','umbk');g.crossbody(1,'strap','bagc');return g
def W04(L):
    g=figure(L,5,'skin1','lip1',H=1.74,sex='m',walk=.50,bulk=1.09,arms={1:dict(sw=-6,el=8,ab=13,grip='hold')});g.head('side');g.armskin(.45);g.top('black',sl=.68,loose=.014,belly=.006);g.pants('dark',1.94,1.06);g.shoes('sneaker','burg','sole');g.carry(1,'gift');g.text('自强不息',0,1.24,.035,'offwhite');return g
def W05(L):
    g=figure(L,6,'skin0',H=1.61,sex='f',walk=.80,amp=.85);g.head('lowpony');g.hat('cap','offwhite');g.top('pink',sl=1.93,hem=.50,loose=.022,neck='open',paint=[(lambda q:np.where(q[:,1]<0,np.abs(q[:,0])-.0035,.05),'peach',.008)]);g.hood_down('pink');g.hands();g.pants('olive',1.90,1.18,hem=.036);g.shoes('sneaker','shoew','sole','grey');g.legskin(top=.99);g.crossbody(-1,'strap','offwhite',(.050,.010,.085),.004,.56);return g
def _hood(s,c):
    b=s.b;H=b.H
    if not s.lod:return
    R=.052*H
    def f(P):
        q=tw(b,P);y=q[:,1]-.020*H;z=q[:,2]-(.832*H-.30*np.clip(q[:,1],-.05,.08));r=np.sqrt(q[:,0]**2+(y*.92)**2);t=np.where(q[:,1]>0,.024,.015)+.0;d=np.sqrt((r-R)**2+(z*.75)**2)-t;d=smin(d,ell(q,(0,.078*H,.790*H),(.062*H,.024*H,.050*H)),.03);return np.maximum(d,np.where(q[:,1]<0,.012-np.abs(q[:,0]),-1))
    c0=b.cw((0,.02*H,.81*H));s.add(f,c0-.20,c0+.17,c,[0,.5,.7][s.lod],(.0058,.012,.03),name='hooddown')
Figure.hood_down=_hood
def W06(L):
    g=figure(L,7,'skin0',H=1.28,sex='m',kid=1,walk=.04,amp=1.05);g.head('fringe');g.hat('cap','offwhite');g.armskin(.4);g.top('ltblue',sl=.72,loose=.014,hem=.47);g.pants('navy',.90,1.14);g.legskin(sock=.2,top=.6);g.shoes('sneaker','ltblue','sole','navy');g.crossbody(1,'strap','green',(.032,.032,.085),.007,.52);g.text('08',0,.90,.075,'navy');return g
def W07(L):
    g=figure(L,8,'skin1','lip1',H=1.66,sex='m',walk=.42,amp=.62,lean=5,bulk=1.03,head=(-3,0,8),arms={-1:dict(sw=-4,el=8,ab=11,grip='hold')});g.head('old','hair2',old=True);g.hat('straw','straw','dark');g.armskin(.5);g.top('offwhite',sl=.82,loose=.018,hem=.475,neck='polo',belly=.014,sr=.042*1.66,paint=[(lambda q:np.where(q[:,1]<0,np.abs(q[:,0]-.002)-.0022,.05),'grey',.008)]);g.collar('offwhite');g.pants('grey',1.94,1.12);g.shoes('leather','shoeb','sole');g.carry(-1,'plastic','green');return g
def W08(L):
    g=figure(L,9,'skin3',H=1.60,sex='f',walk=.44);g.head('bob');g.armskin(.4);g.top('pink',sl=.62,hem=.555,loose=.010,tuck=True);g.skirt('black',.335,.592,.50,13,.018);g.legskin(sock=.22,top=.4);g.shoes('sneaker','shoew','sole','pink');g.backpack('bagc','bagc',.80);g.text('THU',0,1.13,.036,'burg');return g
def W09(L):
    g=figure(L,10,'skin1',H=1.70,sex='m',walk=.72,head=(0,0,-14));g.head('short','hair1',glasses=True);g.armskin(.45);g.top('white',sl=.66,loose=.013,paint=[(Bands(.01,.056,.75,1.36),'navy',None)]);g.pants('beige',.95,1.12);g.legskin(top=.6);g.shoes('slide','navy','navy');return g
def W10(L):
    g=figure(L,11,'skin3',H=1.65,sex='f',walk=.94,amp=.85,arms={1:dict(W=(.13,-.20,1.20),pole=(.6,.5,-1),f=(-.05,-.35,.95),n=(-.8,-.5,-.1),grip='hold')});g.head('longfront','hair1');g.armskin(.0)
    N=Noise(2,(.10,.10,.10));dots=lambda P:(np.sin(P[:,0]*120)*np.sin(P[:,2]*120+P[:,1]*90)-.55)*-.01
    g.top('white',sl=.0,hem=.585,tuck=True,neck='scoop',loose=.006,paint=[(dots,'ltblue',.016)]);g.skirt('white',.27,.60,.55,12,.020,paint=[(dots,'ltblue',.018)]);g.legskin(top=.5);g.shoes('sandal','offwhite','gum');g.umbrella(1,'umbs','umbk');return g
def W11(L):
    g=figure(L,12,'skin0',H=1.75,sex='m',walk=.52,amp=.8,arms={-1:dict(sw=8,el=30,ab=14,grip='book'),1:dict(sw=-8,el=20,ab=14)});g.head('short');g.gown();g.hands();g.collar('white');g.tassel();g.shirtfront();g.pants('dark',1.95,.98);g.shoes('leather','leather','leather');a=g.b.arms[0];g.booklet(a.W+a.f*.12+a.n*.012,np.stack([a.t,a.n,a.f],1));return g
def _shirtfront(s,tie='robe'):
    b=s.b;H=b.H
    if not s.lod:return
    lf=Loft(torso_rows(b,.018));s.add(lambda P:(lambda q:np.maximum(bust(b,q,lf(q),.004)-.006,np.maximum(np.maximum(.725*H-q[:,2],q[:,2]-.838*H),np.maximum(q[:,1],np.abs(q[:,0])-.040*H))))(tw(b,P)),b.cw((-.06*H,-.12*H,.71*H)),b.cw((.06*H,.03*H,.85*H)),'white',[0,.25,.3][s.lod],(.0055,.012,.03),[(lambda P:(lambda q:np.where(q[:,1]<0,np.abs(q[:,0])-.012-.10*np.clip(.82*H-q[:,2],0,.12),.05))(tw(b,P)),M_(tie),.008 if s.lod==2 else None)],name='shirtfront')
Figure.shirtfront=_shirtfront
def _booklet(s,C,R):
    s.box(C,R,(.110,.0060,.152),'book')
    if s.lod==2:
        n=R@A_(0,-1,0);s.disc(C+n*.0064+R@A_(0,0,-.045),n,.040,'robe',24,.0008);s.disc(C+n*.0070+R@A_(0,0,-.045),n,.035,'book',24,.0008);s.disc(C+n*.0076+R@A_(0,0,-.045),n,.022,'robe',18,.0008);s.box(C+n*.0064+R@A_(0,0,.060),R,(.045,.0004,.008),'robe');s.box(C+n*.0064+R@A_(0,0,.095),R,(.030,.0004,.006),'robe')
Figure.booklet=_booklet
def W12(L):
    g=figure(L,13,'skin3',H=1.64,sex='f',walk=.12,amp=.9,head=(0,0,16),arms={-1:dict(W=(-.10,-.25,1.10),pole=(-.7,.3,-1),f=(.45,-.85,.15),n=(.5,.3,.7),grip='open')});g.head('bob');g.armskin(.5);g.top('ltblue',sl=.86,loose=.018,hem=.475,neck='polo',sr=.041*1.64);g.collar('ltblue');g.vest();g.skirt('white',.33,.58,.40,11);g.legskin(sock=.16,top=.4);g.shoes('sneaker','shoew','sole','black');g.crossbody(-1,'strap','phone',(.045,.025,.055),.006,.60);return g
def W13(L):
    g=figure(L,14,'skin0',H=1.36,sex='f',kid=1,walk=.60);g.head('pony');g.hat('visor','offwhite');g.armskin(.4);g.top('peach',sl=.80,loose=.016,hem=.455);g.pants('denimw',1.90,1.14);g.shoes('sneaker','navy','sole','white');g.neckfan();g.crossbody(1,'orange','orange',(.030,.030,.080),.007,.52);return g
def _neckfan(s):
    b=s.b;H=b.H
    if not s.lod:return
    r=.052*H+.006;pts=[b.cw((r*math.sin(t),.012*H-r*math.cos(t)*1.0,.838*H-.045*max(0,math.cos(t)))) for t in np.linspace(.75,2*math.pi-.75,14 if s.lod==2 else 6)];s.tube(pts,.009,'mint',8 if s.lod==2 else 4)
    for p in(pts[0],pts[-1]):s.disc(p,b.Rc@unit((0,-.6,.8)),.026,'mint',14 if s.lod==2 else 6,.022);s.disc(p+b.Rc@unit((0,-.6,.8))*.0115,b.Rc@unit((0,-.6,.8)),.019,'grey2',14 if s.lod==2 else 5,.002)
Figure.neckfan=_neckfan
def W14(L):
    fl=lambda q:(np.sin(q[:,0]*85+2*np.sin(q[:,2]*31))*np.sin(q[:,2]*85+q[:,1]*60+1.5*np.sin(q[:,0]*40))-.35)*-.01
    g=figure(L,15,'skin0','lip1',H=1.56,sex='f',walk=.27,amp=.62,lean=4,bulk=1.12,arms={1:dict(sw=-3,el=12,ab=13,grip='hold')});g.head('bob','hair3',fem=True);g.hat('bucket','lilac');g.armskin(.5);g.top('lilac',sl=.90,loose=.018,hem=.465,neck='v',belly=.008,sr=.042*1.56,paint=[(fl,'burg',.016)]);g.pants('dark',1.88,1.16);g.shoes('leather','shoeb','sole');g.legskin(top=.99);g.carry(1,'plastic','red');return g
def W15(L):
    g=figure(L,16,'skin0','lip1',H=1.72,sex='m',walk=.38,bulk=1.05);g.head('side',glasses=True);g.armskin(.5);g.top('ltblue',sl=.80,loose=.012,hem=.555,tuck=True,neck='polo',belly=.008,sr=.041*1.72,paint=[(lambda q:np.where(q[:,1]<0,np.abs(q[:,0]-.002)-.0020,.05),'grey',.008)]);g.collar('ltblue');g.pants('dark',1.95,1.05,waist=.578,belt='leather');g.shoes('leather','leather','leather');g.crossbody(1,'strap','bag',(.150,.040,.115),.017,.49);return g
def camera_arms(z,y=-.34,w=.085,H=1.7):   # landscape phone at eye level
    return {s:dict(W=(s*w,y,z),pole=(s*.8,.1,-1),f=(-s*.35,-.25,.90),n=(-s*.75,-.55,-.30),grip='phone') for s in(-1,1)}
def S00(L):
    H=1.75;g=figure(L,21,'skin1',H=H,sex='m',chest=(-2,0,0),head=(2,0,0),shift=.012,feet={-1:dict(x=-.11,y=.05,yaw=-14),1:dict(x=.12,y=-.06,yaw=12)},arms=camera_arms(1.49));g.head('short');g.armskin(.45);g.top('white',sl=.66,loose=.014);g.pants('denim',.96,1.12);g.legskin(sock=.22,top=.6);g.shoes('sneaker','grey','sole','shoeb');g.backpack('grey2');W=(g.b.arms[0].W+g.b.arms[1].W)/2;g.phone(W+A_(0,-.030,.068),Ry(90));return g
def S01(L):   # two women talking, turned to each other
    a=figure(L,22,'skin3',H=1.64,sex='f',pel=(0,2.5,0),chest=(0,-2,6),head=(4,3,-6),shift=-.030,feet={-1:dict(x=-.075,y=0,yaw=-8),1:dict(x=.13,y=-.05,yaw=22)},arms={-1:dict(W=(-.10,-.24,1.06),pole=(-.8,.3,-1),f=(.35,-.80,.35),n=(.2,.3,.9),grip='open'),1:dict(sw=0,el=20,ab=11)});a.head('longfront','hair1');a.armskin(.4);a.top('black',sl=.60,loose=.010,hem=.50);a.pants('denimw',1.88,1.12,hem=.045);a.shoes('sneaker','shoew','sole');a.legskin(top=.99);a.tote(1,'bagc')
    c=figure(L,23,'skin0',H=1.58,sex='f',pel=(0,-2.5,0),chest=(0,2,-6),head=(-3,-3,8),shift=.028,feet={-1:dict(x=-.13,y=-.05,yaw=-20),1:dict(x=.075,y=0,yaw=8)},arms={s:dict(W=(s*.055,-.185,.98),pole=(s,.4,-.8),f=(-s*.75,-.45,-.15),n=(0,.9,.3),grip='relax') for s in(-1,1)});c.head('pony');c.armskin(.4);c.top('yellow',sl=.72,loose=.010,hem=.585,tuck=True,neck='v');c.skirt('yellow',.26,.60,.45,12);c.legskin(top=.5);c.shoes('sandal','offwhite','gum');c.crossbody(-1,'strap','bagc')
    return [a,c],[(-.36,0,52),(.36,0,-52)]
def S02(L):
    H=1.71;g=figure(L,24,'skin1','lip1',H=H,sex='m',bulk=1.10,pel=(0,2,0),head=(-7,0,14),shift=-.02,feet={-1:dict(x=-.09,y=0,yaw=-9),1:dict(x=.14,y=-.07,yaw=18)},arms={-1:dict(W=(-.205,-.01,1.005),pole=(-1,.7,0),f=(.55,-.55,-.62),n=(.80,.35,.4),grip='fist'),1:dict(sw=4,el=18,ab=11)});g.head('short');g.hat('cap','navy');g.armskin(.45);g.top('white',sl=.76,loose=.016,neck='polo',belly=.016,hem=.48,paint=[(Bands(.0,.064,.75,1.36),'denimd',None)]);g.collar('denimd');g.pants('beige',.97,1.12);g.legskin(sock=.20,top=.6);g.shoes('sneaker','grey','sole','shoeb');g.backpack('bagn');g.camera();return g
def _camera(s):
    b=s.b;H=b.H;C=s.onto(b.cw((.0,-.12*H,.655*H)),b.Rc@A_(0,-1,0))+b.Rc@A_(0,-.030,0);s.box(C,b.Rc,(.060,.022,.038),'phone')
    if s.lod:
        n=b.Rc@A_(0,-1,0);s.disc(C+n*.045,n,.030,'phone',16 if s.lod==2 else 7,.055);s.disc(C+n*.0735,n,.023,'screen',14 if s.lod==2 else 6,.002);s.box(C+A_(0,0,.044),b.Rc,(.020,.016,.010),'phone')
        s.over(lambda q:np.where(q[:,1]<.02,np.maximum(np.abs(np.abs(q[:,0])-(.045+.16*np.clip(q[:,2]-.665*H,0,1)))-.009,.665*H-q[:,2]),.05),'strap',[0,.25,.4],off=.006)
Figure.camera=_camera
def S03(L):
    H=1.65;g=figure(L,25,'skin1','lip1',H=H,sex='m',chest=(7,0,0),pel=(1,-1.5,0),head=(-7,0,-10),shift=.015,feet={-1:dict(x=-.12,y=-.03,yaw=-16),1:dict(x=.09,y=.01,yaw=12)},arms={s:dict(W=(s*.045,.155,.905),pole=(s,.45,0),f=(-s*.85,.1,-.4),n=(0,1,-.2),grip='relax') for s in(-1,1)});g.head('bald','hair2');g.armskin(.5);g.top('white',sl=.84,loose=.018,neck='polo',belly=.014,hem=.475,sr=.042*H,paint=[(lambda q:np.where(q[:,1]<0,np.abs(q[:,0]-.002)-.0020,.05),'grey',.008)]);g.collar('white');g.pants('beige',1.94,1.14);g.shoes('leather','shoeb','sole');return g
def S04(L):   # boy, V sign
    H=1.24;g=figure(L,26,'skin0',H=H,sex='m',kid=1,pel=(0,2,0),head=(0,6,0),shift=-.012,feet={-1:dict(x=-.075,y=0,yaw=-10),1:dict(x=.11,y=-.02,yaw=16)},arms={-1:dict(W=(-.165,-.135,1.04),pole=(-.8,.2,-1),f=(-.15,-.10,1),n=(.05,-1,-.1),grip='v'),1:dict(sw=3,el=14,ab=14)});g.head('fringe');g.armskin(.4);g.top('red',sl=.74,loose=.015,hem=.465);g.pants('grey2',.92,1.14);g.legskin(sock=.22,top=.6);g.shoes('sneaker','shoew','sole','red');g.backpack('bagn','bagn',.86);g.text('清华',0,.885,.055,'white');return g
def S05(L):   # security guard
    H=1.77;g=figure(L,27,'skin1','lip1',H=H,sex='m',bulk=1.05,head=(-1,0,10),feet={-1:dict(x=-.13,yaw=-14),1:dict(x=.13,yaw=14)},arms={-1:dict(sw=1,el=10,ab=12),1:dict(W=(.155,-.215,1.03),pole=(.9,.4,-.7),f=(-.75,-.55,.2),n=(-.35,.6,-.5),grip='hold')});g.head('short');g.hat('peak','guard')
    pk=lambda q:np.where(q[:,1]<0,np.abs(np.maximum(np.abs(np.abs(q[:,0])-.052*H)-.032*H,np.abs(q[:,2]-.715*H)-.030*H))-.0016,.05)
    g.armskin(.5);g.top('guard',sl=.80,loose=.012,hem=.555,tuck=True,neck='polo',sr=.040*H,paint=[(pk,'black',.008),(lambda q:np.where(q[:,1]<0,np.abs(q[:,0])-.0020,.05),'black',.008),(lambda q:np.where(q[:,1]<0,np.maximum(np.abs(q[:,0]-.052*H)-.022*H,np.abs(q[:,2]-.752*H)-.0055*H),.05),'silver',.008)]);g.collar('guard');g.pants('guard',1.95,1.06,waist=.578,belt='leather');g.shoes('leather','leather','leather')
    a=g.b.arms[1];C=a.W+a.f*.075+a.n*.022;g.box(C+A_(0,0,.02),Rz(-20),(.027,.016,.060),'phone')
    if L:
        g.tube([C+A_(.012,0,.07),C+A_(.012,0,.19)],.0045,'phone',6 if L==2 else 3);g.text('保安',0,.690*H,.050,'silver',True)
        for sx in(-1,1):
            p=g.b.cw((sx*.082*H,.008*H,.8315*H));g.box(g.onto(p,A_(sx*.35,0,.93))+A_(0,0,.005),Ry(sx*24),(.040,.020,.004),'black')
    return g
def S06(L):   # cleaner with a broom
    H=1.63;g=figure(L,28,'skin2','lip1',H=H,sex='f',bulk=1.10,pel=(3,0,0),chest=(13,0,-6),head=(9,0,4),feet={-1:dict(x=-.11,y=-.10,yaw=-14),1:dict(x=.12,y=.07,yaw=16)},arms={-1:dict(W=(-.055,-.245,1.20),pole=(-1,.2,-.7),f=(.75,-.35,.15),n=(.25,.6,-.6),grip='hold'),1:dict(W=(.075,-.275,.93),pole=(1,.3,-.5),f=(-.75,-.45,-.15),n=(-.2,.6,.5),grip='hold')});g.head('lowpony');g.hat('sun','orange')
    g.top('grey',sl=1.94,loose=.016,hem=.50,neck='polo');g.hands();g.vest('orange',False,'silver');g.pants('navy',1.92,1.14);g.shoes('sneaker','shoeb','gum');q=[a.W+a.f*.075+a.n*.022 for a in g.b.arms];d=unit(q[1]-q[0]);t=(.20-q[0][2])/d[2];e=q[0]+d*t;g.tube([q[0]-d*.30,e],.0125 if L else .018,'wood',8 if L==2 else 3)
    if L==0:g.tube([e+d*-.05,e+d*.20],[.03,.15],'bristle',4)
    else:
        r=np.random.default_rng(1);k=70 if L==2 else 7;g.tube([e-d*.08,e+d*.02],[.016,.030],'bristle',8 if L==2 else 5)
        for i in range(k):a=i*2.4;w=math.sqrt((i+.5)/k);u=unit(np.cross(d,A_(1,0,0)));v=np.cross(d,u);p=u*math.cos(a)*w+v*math.sin(a)*w;z1=.205*(1-.12*w)+r.uniform(-.015,.01);g.tube([e+p*.022,e+d*z1*.55+p*.060,e+d*z1+p*.125],[.0055,.005,.0035] if L==2 else [.012,.018,.022],'bristle',4 if L==2 else 3)
    return g
def grad(L,seed,H,sex,hair,hc,skin,book=True,**k):
    arms=k.pop('arms',None) or {s:dict(W=(s*.110,-.205,.605*H),pole=(s*1.1,.25,-.7),f=(-s*.42,-.62,-.55),n=(-s*.20,.75,-.55),grip='book') for s in(-1,1)}
    g=figure(L,seed,skin,H=H,sex=sex,arms=arms,**k);g.head(hair,hc);g.gown();g.hands();g.collar('white');g.tassel();g.shirtfront();g.pants('dark',1.95,.95);g.shoes('leather','leather','leather')
    if book:W=(g.b.arms[0].W+g.b.arms[1].W)/2;g.booklet(W+A_(0,-.062,.055),g.b.Rc@Rx(4))
    return g
def S07(L):return grad(L,29,1.66,'f','longfront','hair1','skin3',pel=(0,1.5,0),shift=-.012,head=(0,2,5),feet={-1:dict(x=-.10,y=0,yaw=-14),1:dict(x=.11,y=-.03,yaw=14)})
def S08(L):   # student guide pointing
    H=1.76;g=figure(L,30,'skin0',H=H,sex='m',pel=(0,-1.5,0),chest=(-1,0,8),head=(-6,0,26),shift=.012,feet={-1:dict(x=-.13,y=-.03,yaw=-18),1:dict(x=.09,y=0,yaw=12)},arms={1:dict(W=(.50,-.32,1.60),pole=(.3,.2,-1),f=(.80,-.50,.32),n=(.1,.4,-.9),grip='open'),-1:dict(W=(-.11,-.215,1.08),pole=(-.9,.3,-.8),f=(.72,-.55,.10),n=(.35,.4,.7),grip='fist')});g.head('fringe',glasses=True);g.armskin(.45);g.top('black',sl=.66,loose=.014,hem=.485);g.vest();g.pants('dark',.98,1.14);g.legskin(sock=.24,top=.6);g.shoes('sneaker','shoew','sole','navy');g.crossbody(-1,'strap','phone',(.045,.025,.055),.006,.58);return g
def S09(L):   # crouching photographer, one knee down
    H=1.70;g=figure(L,31,'skin0',H=H,sex='m',drop=.375,pel=(8,0,0),chest=(6,0,0),head=(-4,0,0),feet={1:dict(x=.12,y=-.25,yaw=10),-1:dict(x=-.10,y=.36,z=.072,yaw=-6,pitch=-52,toe=50)},arms={s:dict(W=(s*.085,-.345,1.435),pole=(s*.7,.0,-1),f=(-s*.35,-.25,.90),n=(-s*.75,-.55,-.30),grip='phone') for s in(-1,1)});g.head('side','hair1');g.armskin(.45);g.top('grey2',sl=.66,loose=.014,hem=.50);g.pants('denimd',1.92,1.06);g.shoes('sneaker','shoew','sole','grey');g.backpack('bag');W=(g.b.arms[0].W+g.b.arms[1].W)/2;g.phone(W+A_(0,-.030,.068),Ry(90));return g
def S10(L):   # posing for a picture in a yellow summer dress
    fl=lambda P:(np.sin(P[:,0]*75+2*np.sin(P[:,2]*31))*np.sin(P[:,2]*75+P[:,1]*60+1.5*np.sin(P[:,0]*40))-.55)*-.01
    H=1.63;g=figure(L,32,'skin3',H=H,sex='f',pel=(0,3,0),chest=(0,-3,0),head=(0,-7,0),shift=-.035,feet={-1:dict(x=-.055,y=.01,yaw=-6),1:dict(x=.10,y=-.09,yaw=20)},arms={1:dict(W=(.150,-.150,1.345),pole=(.8,.1,-1),f=(.05,-.12,1),n=(0,-1,-.1),grip='v'),-1:dict(sw=2,el=14,ab=12)});g.head('long');g.armskin(.4);g.top('yellow',sl=.92,hem=.585,tuck=True,neck='v',loose=.010,sr=.040*H,paint=[(fl,'dark',.016)]);g.skirt('yellow',.315,.60,.55,12,.020,paint=[(fl,'dark',.018)]);g.legskin(top=.4);g.shoes('sneaker','navy','sole');g.crossbody(-1,'strap','bagc');return g
def S11(L):   # graduate with a bouquet beside her mother
    H=1.65;a=figure(L,33,'skin3',H=H,sex='f',shift=-.01,pel=(0,1.5,0),head=(0,-4,-4),feet={-1:dict(x=-.09,yaw=-12),1:dict(x=.09,y=-.03,yaw=12)},arms={-1:dict(W=(-.10,-.215,1.05),pole=(-1,.3,-.7),f=(.72,-.50,.15),n=(.3,.5,-.6),grip='hold'),1:dict(sw=4,el=24,ab=13)});a.head('longfront');a.gown();a.hands();a.collar('white');a.tassel();a.shirtfront();a.pants('dark',1.95,.95);a.shoes('leather','leather','leather');w=a.b.arms[0];a.bouquet(w.W+w.f*.085+A_(.02,-.03,.10),(.18,-.30,1),'fl1')
    c=figure(L,34,'skin0','lip1',H=1.60,sex='f',bulk=1.10,pel=(0,-1.5,0),head=(0,5,6),shift=.01,feet={-1:dict(x=-.10,y=-.02,yaw=-12),1:dict(x=.08,yaw=10)},arms={-1:dict(sw=5,el=22,ab=9),1:dict(sw=3,el=26,ab=10)});c.head('bob','hair1',glasses=True);c.armskin(.5);c.top('mint',sl=.95,loose=.014,hem=.475,neck='v',sr=.041*1.6);c.pants('offwhite',1.88,1.16);c.shoes('leather','offwhite','gum');c.legskin(top=.99);c.crossbody(1,'strap','burg')
    return [a,c],[(-.27,0,4),(.27,.03,-7)]
WALK=[W00,W01,W02,W03,W04,W05,W06,W07,W08,W09,W10,W11,W12,W13,W14,W15];STAND=[S00,S01,S02,S03,S04,S05,S06,S07,S08,S09,S10,S11]
def _mk(name,fn):
    def f(lod):
        r=fn(lod);return assemble(name,r[0],lod,r[1]) if isinstance(r,tuple) else assemble(name,[r],lod)
    return f
ASSETS={f'person_walk_{i:02d}':_mk(f'person_walk_{i:02d}',f) for i,f in enumerate(WALK)}|{f'person_stand_{i:02d}':_mk(f'person_stand_{i:02d}',f) for i,f in enumerate(STAND)}
def build():
    """PW_ONLY=walk_00,stand_03  PW_LOD=2  PW_GAP=2"""
    only=os.environ.get('PW_ONLY');lod=int(os.environ.get('PW_LOD',2));gap=float(os.environ.get('PW_GAP',2));L=[f'person_{n}' for n in only.split(',')] if only else list(ASSETS)
    for i,n in enumerate(L):o=ASSETS[n](lod);o.location.x=i*gap;o.rotation_euler.z=rad(float(os.environ.get('PW_YAW',0)))
