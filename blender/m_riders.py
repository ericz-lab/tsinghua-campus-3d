"""People on two or three wheels, and people pushing a bicycle: pack movers_ride for web/movers.ts.
   blender -b -P blender/m_riders.py -- build [name ...]    meshes the assets (all without names) into out/movers_ride_cache/<name>.npz
   blender -b -P blender/m_riders.py -- pack                joins the cached assets -> web/public/c/movers_ride.json + .bin (only listed, finished assets)
   blender -b -P blender/m_riders.py -- test <sheet> ...    decodes the written pack, poses it with its own matrices and weights -> out/movers_ride_<sheet>.jpg
Format of movers.json/bin (48 phases, 22 bones) with three levels [close, near, far], roughness in colour byte 4 and metalness in normal byte 4.
A rider sits in the pose he keeps: body, clothes and hands are signed distance fields round that pose, so shoulders, hips and elbows are modelled bent and nothing collapses; only the
legs swing about the middle of their stroke, solved by inverse kinematics from pedals that turn with crank, chain wheel and wheels.  Normals come from the fields, so no facets show.
Frame: faces -y, z up, the person's left is +x.  No real person, no brand."""
import sys,os,math,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
import a_people_walk as W
from a_people_walk import smin,smax,ell,limb,rbox,Loft,Noise,mesh_sdf,reduce_,cut,length
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=ROOT+'/web/public/c/movers_ride';CACHE=ROOT+'/out/movers_ride_cache/';NF,NB=48,22;t0=time.time()
A=lambda *a:np.array(a,np.float32);D3=lambda *a:np.array(a,float);un=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9);X_=D3(1,0,0)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rx(a):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def frame(d,ref=X_):z=un(d);x=un(ref-z*(np.asarray(ref,float)@z));return np.stack([x,np.cross(z,x),z],1)
def fold(ph):return .64-np.abs(np.sin(ph*.5))
def seg(P,a,b):d=b-a;t=np.clip((P-a)@d/(d@d),0,1);return length(P-a-t[:,None]*d)
def ik2(S,T,l1,l2,pole):
    d=np.asarray(T,float)-S;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.9985);u=d/L;a=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(l1*l1-a*a,0));p=np.asarray(pole,float);p=un(p-(p@u)*u);return S+u*a+p*h
# ------------------------------------------------------------------ materials: linear colour, roughness, metalness, flag
def lin(h):return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))
MT={}
def mat(n,c,r=.8,m=0.,fl=0):MT[n]=(lin(c) if isinstance(c,str) else c,r,m,fl);return n
for n,c,r in [('skin0',(.60,.375,.265),.50),('skin1',(.53,.315,.205),.50),('skin2',(.41,.235,.148),.52),('skin3',(.66,.435,.32),.48),('lip0',(.46,.18,.15),.42),('lip1',(.36,.165,.125),.48),('lip2',(.47,.165,.15),.40),('eyew',(.60,.58,.55),.18),('iris',(.020,.012,.008),.08),('lid',(.085,.045,.034),.5),('brow',(.030,.021,.016),.75),('browg',(.22,.21,.20),.75),
  ('hair0',(.026,.0195,.0165),.56),('hair1',(.050,.029,.018),.56),('hair2',(.33,.32,.31),.55),('hair3',(.085,.080,.077),.55),('hair4',(.075,.040,.022),.56),('glass','15161a',.25),('sock','e6e6e2',.95),('sockb','2a2b2f',.95)]:mat(n,c,r)
for n,c,r,m in [('tyre','26262a',.86,0),('tyreg','8a8b88',.86,0),('alu','b9bcbe',.34,.75),('chrome','c9cbcc',.16,.92),('guard','c4c6c6',.32,.6),('plas','1c1d1f',.52,0),('plasg','4a4d51',.55,0),('steel','4a4a48',.42,.6),('chain','6b6457',.42,.7),('chaind','2b2925',.5,.6),('sadd','201f20',.5,0),('saddb','6e4227',.5,0),('refl','c8202a',.18,0),('amber','e0851c',.22,0),
  ('lampf','e9ece8',.08,0),('lampr','8c0f14',.15,0),('bask','232427',.6,.2),('baskw','b9bcbe',.4,.7),('baskb','7a3b2c',.7,0),('white','eceded',.45,0),('plate','e9ebe9',.45,0),('ink','20242a',.6,0),('green','2f8a52',.5,0),('gloss','141519',.14,.1),('stripe','c9ccd0',.35,.2),('quilt','31415f',.85,0),('shoew','dfe0de',.6,0),('shoeb','1d1e21',.55,0),('sole','dcdad3',.7,0),('soleb','2a2b2d',.7,0),('leather','191613',.34,0),('lace','c9cac8',.85,0)]:mat(n,c,r,m)
# ------------------------------------------------------------------ one asset: triangles of three levels
class Ctx:
    def __init__(s,name):s.name=name;s.T={2:[],1:[],0:[]};s.Q={2:1.,1:.8,0:.72};s.soft={2:0,1:0,0:0};s.hard=False;s.fixed=False;s.big=any(k in name for k in('ebike','deliv','pair','parent'));s.occ=[];s.q=1.;s.X=None;s.flags=True;s.dx=np.zeros(3);s.push=False;s.F=[]
    def emit(s,lv,P,F,M,N,w,a=None):
        P=np.asarray(P,float);N=np.asarray(N,float);a=np.ones((len(P),3)) if a is None else a if a.ndim==2 else np.repeat(a[:,None],3,1)
        if s.X is not None:R,t=s.X;P=P@R.T+t;N=N@R.T
        s.soft[lv]+=0 if s.hard or(s.fixed and lv) else len(F);s.T[lv].append((P,np.asarray(F,int),np.asarray(M,object),N,w,a))
    def shade(s,P,N):
        """darkening by the big neighbours (capsules in the asset's local frame) and by the ground"""
        a=np.ones(len(P))
        if s.occ:
            for h,k in((.035,.26),(.10,.30)):
                Q=(P+N*h).astype('f4');d=np.full(len(P),9.,'f4')
                for p,q,r in s.occ:d=np.minimum(d,seg(Q,p,q)-r)
                a*=1-k*np.clip(1-d/h-.12,0,1)
        return a
def cull(C):
    """triangles that lie wholly inside a part that moves with them (shirt under the backpack, neck under the scarf, hair in the helmet) go"""
    for f,lo,hi,b in C.F:
        for lv in(2,1):
            for i,(P,F,M,N,w,a) in enumerate(C.T[lv]):
                k=(w[:,b]>.80)&((P>lo)&(P<hi)).all(1)
                if not k.any():continue
                d=np.full(len(P),9.);d[k]=f(P[k].astype('f4'));t=(d[F]<-.0035).all(1)
                if t.any():t[t]=f(P[F[t]].mean(1).astype('f4'))<-.0035
                if t.any():C.T[lv][i]=(P,F[~t],M[~t],N,w,a)
        for lv in(2,1):C.T[lv]=[q for q in C.T[lv] if len(q[1])]
def prox(C,pts,rs,m,wf,n=4,lv=0,ref=X_):
    """a limb for the far level: a few prisms"""
    p=np.array(pts,float);t=np.gradient(p,axis=0);P,N,F=[],[],[]
    for i,(q,r) in enumerate(zip(p,rs)):
        B=frame(t[i],ref)
        for j in range(n):a=2*math.pi*(j+.5)/n;d=B[:,0]*math.cos(a)+B[:,1]*math.sin(a);P.append(q+d*r);N.append(d)
    for i in range(len(p)-1):
        for j in range(n):a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j;F+=[(a,b,c),(a,c,d)]
    P=np.array(P);C.emit(lv,P,F,np.full(len(F),m,object),np.array(N),wf(P.astype('f4')))
def one(b):
    def f(P):w=np.zeros((len(P),NB));w[:,b]=1;return w
    return f
def grad(f,P,e):
    P=P.astype('f4');g=np.stack([f(P+A(*d)*e)-f(P-A(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],1).astype(float);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def tidy(P,F,M):
    _,i,inv=np.unique(np.round(P/.0002).astype(int),axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];P=P[i];k=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);return P,F[k],M[k]
def split(P,F,M,f):
    """new edges along f=0; every triangle keeps its material"""
    v=f(P.astype('f4')).astype(float);v=np.where(np.abs(v)<1e-7,1e-7,v);s=v[F]<0;k=s.sum(1);X=(k==1)|(k==2)
    if not X.any():return P,F,M
    T,S=F[X],s[X];lone=np.where(k[X]==1,S.argmax(1),(~S).argmax(1));r=np.arange(len(T));a,b,c=T[r,lone],T[r,(lone+1)%3],T[r,(lone+2)%3];E=np.sort(np.concatenate([np.stack([a,b],1),np.stack([a,c],1)]),1);u,i=np.unique(E,axis=0,return_inverse=True);i=i.ravel();t=np.clip(v[u[:,0]]/(v[u[:,0]]-v[u[:,1]]),.02,.98)[:,None];n=len(P);P=np.concatenate([P,P[u[:,0]]*(1-t)+P[u[:,1]]*t]);ab,ac=i[:len(T)]+n,i[len(T):]+n
    return P,np.concatenate([F[~X],np.stack([a,ab,ac],1),np.stack([ab,b,c],1),np.stack([ab,c,ac],1)]),np.concatenate([M[~X],M[X],M[X],M[X]])
MEMO=dict(n=0)
def sdf(C,f,lo,hi,vox,tri,m,wf,paint=(),ao=1.,keep=None,tone=None,eps=(.012,.006,.0022),scene=1.,maxpaint=1.35,fix=False,qm=0.,seam=None,hide=None):
    """field -> three meshes of about tri=(close,near,far) triangles; paint: (region field, material, refine length, lowest level); keep: which triangles stay (hidden ones go)"""
    MEMO['n']+=1;key=MEMO['n']   # the budget loop builds an asset several times: the fine meshes stay the same
    if key in MEMO:P0,F0=MEMO[key]
    else:
        P0,F0=mesh_sdf(f,np.minimum(lo,hi),np.maximum(lo,hi),vox)
        if keep is not None and len(F0):F0=F0[keep(P0[F0].mean(1).astype('f4'))]
        if len(F0)>30000:P0,F0=reduce_(P0,F0,30000)
        MEMO[key]=(P0,F0)
    if not len(F0):print('   EMPTY',m);return
    if hide is not None and C.X is None:C.F.append((f,np.minimum(lo,hi)-.01,np.maximum(lo,hi)+.01,hide))
    for lv,n in zip((2,1,0),tri):
        if not n:continue
        n=max(int(n*(max(C.q*C.Q[lv],qm*{2:.68,1:1,0:0}[lv]) if not(fix and lv) else (1 if lv==2 else .78)*max(C.q,.68))),4);C.fixed=fix;P,F=reduce_(P0,F0,n);u,i=np.unique(F,return_inverse=True);P,F=P[u],i.reshape(-1,3);M=np.full(len(F),m,object)
        for g,mm,h,lw in paint:
            if lv<lw:continue
            if lv:P,F,M=cut(P,F,M,g,mm,(h if lv==2 else h*2.4) if h else None,n*(maxpaint if lv==2 else 1.2))
            else:M[g(P[F].mean(1).astype('f4'))<0]=mm
        if seam is not None and lv==2:P,F,M=split(P,F,M,lambda Q:np.sin(seam(Q)))
        P,F,M=tidy(P,F,M);e=eps[lv]
        if seam is not None and lv==2:   # the seam lines sink in, and every panel keeps its own normals along them
            on=np.abs(np.sin(seam(P.astype('f4'))))<.10
            for _ in range(4):q=P[on];P[on]=q-grad(f,q,.012)*np.clip(f(q.astype('f4')).astype(float),-.006,.006)[:,None]
            cc=P[F].mean(1);side=(np.floor(seam(cc.astype('f4'))/math.pi).astype(int)%2);P2=np.concatenate([P,P]);F=F+np.where(side,len(P),0)[:,None];ce=np.zeros((len(P2),3));ct=np.zeros(len(P2))
            for j in range(3):np.add.at(ce,F[:,j],cc);np.add.at(ct,F[:,j],1)
            u,i=np.unique(F,return_inverse=True);on2=np.r_[on,on][u];P=P2[u];ce=(ce/np.maximum(ct,1)[:,None])[u];F=i.reshape(-1,3);N=grad(f,P,e);q=P[on2]+(ce[on2]-P[on2])*np.minimum(.010/np.maximum(np.linalg.norm(ce[on2]-P[on2],axis=1),1e-6),.8)[:,None];N[on2]=grad(f,q,.003);N=right(P,F,N);a=np.ones(len(P))
            a[on2]*=.80
            for h,k in((.018,.26),(.045,.26)):a*=1-k*ao*np.clip(1-f((P+N*h).astype('f4'))/h,0,1)
            a*=1-(1-C.shade(P,N))*scene;a=np.repeat(a[:,None],3,1);C.emit(lv,P,F,M,N,wf(P.astype('f4')),a if tone is None else a*tone(P.astype('f4')));continue
        if lv:
            for _ in range(3):N=grad(f,P,.0016);N=N*((N*vnorm(P,F)).sum(1)>.3)[:,None];P=P-N*np.clip(f(P.astype('f4')).astype(float),-.0022,.0022)[:,None]
        N=right(P,F,grad(f,P,e)) if lv else grad(f,P,e);a=np.ones(len(P))
        if ao:
            for h,k in((.007,.22),(.018,.26),(.045,.26)):a*=1-k*ao*np.clip(1-f((P+N*h).astype('f4'))/h,0,1)
        a*=1-(1-C.shade(P,N))*scene;a=np.repeat(a[:,None],3,1)
        if tone is not None:a=a*tone(P.astype('f4'))
        C.emit(lv,P,F,M,N,wf(P.astype('f4')),a)
def vnorm(P,F):
    x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);g=np.zeros((len(P),3))
    for j in range(3):np.add.at(g,F[:,j],n)
    return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12)
def right(P,F,N):
    """thin cloth: a normal that looks to the wrong side of its triangles gives way to theirs"""
    g=vnorm(P,F);k=(N*g).sum(1)<.25;N=N.copy();N[k]=g[k];return N
def hardn(P,F,ang):
    """polygon soup with split normals: edges sharper than ang stay sharp"""
    P=np.asarray(P,float);F=np.asarray(F,int);x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-11;F,n,l=F[k],n[k],l[k];un_=n/l[:,None]
    _,w=np.unique(np.round(P/2e-5).astype(int),axis=0,return_inverse=True);w=w.ravel()[F];o=np.argsort(w.ravel(),kind='stable');fi=np.repeat(np.arange(len(F)),3)[o];ws=w.ravel()[o];st=np.r_[0,np.flatnonzero(np.diff(ws))+1,len(ws)];co=math.cos(math.radians(ang));N=np.zeros((len(F)*3,3))
    for a,b in zip(st[:-1],st[1:]):q=fi[a:b];U=un_[q];N[o[a:b]]=((U@U.T>co)[:,:,None]*n[q][None]).sum(1)
    return k,F,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
class Hard:
    """collects polygons per level and bone, then emits them with split normals"""
    def __init__(s,C,off=(0,0,0),bone=0):s.C=C;s.g={};s.off=D3(*off);s.bone=bone
    def add(s,lv,P,F,m,bone=None,ang=50):
        b=s.bone if bone is None else bone;g=s.g.setdefault((lv,b,ang),[[],[],[],0]);P=np.asarray(P,float)+s.off;F=np.asarray(F,int).reshape(-1,3);g[0].append(P);g[1].append(F+g[3]);g[2]+=[m]*len(F) if isinstance(m,str) else list(m);g[3]+=len(P)
    def done(s,ao=.5):
        s.C.hard=True
        for (lv,b,ang),(P,F,M,_) in s.g.items():
            P=np.concatenate(P);k,F,N=hardn(P,np.concatenate(F),ang);Q=P[F].reshape(-1,3);M=np.array(M,object)[k];a=1-(1-s.C.shade(Q,N))*ao if lv else np.ones(len(Q));s.C.emit(lv,Q,np.arange(len(Q)).reshape(-1,3),M,N,one(b)(Q),a)
        s.g={};s.C.hard=False
    def tube(s,pts,r,m,n=(8,4,0),bone=None,cap=False,closed=False,flat=None,lvs=(2,1,0),mid=None):
        """n sides at (close,near,far); flat=(direction,scale): squeezed section; near and far thin the points out"""
        p0=np.array(pts,float);r0=np.broadcast_to(np.asarray(r,float),(len(p0),))
        for lv,k in zip((2,1,0),n):
            if not k or lv not in lvs:continue
            p,rr=p0,r0;st=1 if lv==2 else (2 if len(p0)>5 else 1) if lv==1 else max((len(p0)-1)//2,1)
            if st>1:i=sorted(set(list(range(0,len(p0),st))+([] if closed else [len(p0)-1])));p,rr=p0[i],r0[i]
            N=len(p);t=(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);ref=np.asarray(flat[0],float) if flat else D3(.31,.2,.93);u=np.cross(t[0],ref);u=np.cross(t[0],[1.,.1,0]) if np.linalg.norm(u)<.1 else u;V,F=[],[]
            for i in range(N):
                if flat:u=np.cross(t[i],ref)
                u=un(u-t[i]*(u@t[i]));v=np.cross(t[i],u);sc=flat[1] if flat else 1;V+=[p[i]+(u*math.cos(a)*(1 if not flat else 1)+v*math.sin(a)*sc)*rr[i] for a in (np.arange(k)+.5)*2*math.pi/k]
            for i in range(N if closed else N-1):
                for j in range(k):a,b,c,d=i*k+j,i*k+(j+1)%k,((i+1)%N)*k+(j+1)%k,((i+1)%N)*k+j;F+=[(a,b,c),(a,c,d)]
            if (cap or(lv==2 and max(rr[0],rr[-1])>.009)) and not closed:F+=[(0,j+1,j) for j in range(1,k-1)];o=(N-1)*k;F+=[(o,o+j,o+j+1) for j in range(1,k-1)]
            s.add(lv,V,F,m,bone,179 if k==3 else 75 if lv==2 and k>4 else 125)
    def turn(s,c,prof,n,m,bone=None,ax=None,closed=True,ph=0.,ang=50,a0=0,a1=360,lvs=(2,1,0),raw=False):
        """profile rows (x along the axle, radius) turned round the axle at c; m: material or list per profile edge; prof runs counter clockwise seen with +x right, radius up"""
        c=np.asarray(c,float);pc=list(prof)+([] if closed or closed is None else [(prof[-1][0],0),(prof[0][0],0)]);ar=sum(pc[i-1][0]*pc[i][1]-pc[i][0]*pc[i-1][1] for i in range(len(pc)));prof,m=(prof,m) if ar>0 or raw else (prof[::-1],m if isinstance(m,str) else m[::-1]);E=np.eye(3) if ax is None else frame(ax,D3(0,0,1) if abs(un(ax)[2])<.9 else D3(0,1,0))[:,[2,0,1]];full=a1-a0>=360
        for lv,k in zip((2,1,0),n):
            if not k or lv not in lvs:continue
            pr=prof if lv==2 or not isinstance(prof,dict) else prof;q=len(pr);T=np.radians(np.linspace(a0,a1,k+(0 if full else 1),endpoint=not full))+ph;P=[c+E@D3(x,r*math.cos(t),r*math.sin(t)) for t in T for x,r in pr];F,M=[],[]
            for i in range(k):
                for j in range(q if closed else q-1):
                    a,b,g,d=i*q+j,i*q+(j+1)%q,((i+1)%len(T))*q+(j+1)%q,((i+1)%len(T))*q+j;F+=[(a,b,g),(a,g,d)];M+=[m if isinstance(m,str) else m[j]]*2
            if not full and closed:F+=[(0,j+1,j) for j in range(1,q-1)];o=(len(T)-1)*q;F+=[(o,o+j,o+j+1) for j in range(1,q-1)];M+=[m if isinstance(m,str) else m[0]]*(2*q-4)
            s.add(lv,P,F,M,bone,ang if lv==2 else ang+30 if lv else 120)
    def knob(s,c,h,m,R,bone):
        q=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)];s.add(2,[np.asarray(c,float)+R@(D3(*p)*np.asarray(h)) for p in q],[(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)],m,bone,179)
    def box(s,c,h,m,R=np.eye(3),bone=None,lvs=(2,1,0),taper=1.,face=0,soft=0):
        q=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)];P=[np.asarray(c,float)+R@(D3(x*(taper if z>0 else 1),y*(taper if z>0 else 1),z)*np.asarray(h)) for x,y,z in q];F=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)];F=F[8:10] if face else F
        for lv in lvs:s.add(lv,P,F,m,bone,30 if lv==2 and not soft else 120)
    def quad(s,P,m,bone=None,lvs=(2,),two=True):
        F=[(0,1,2),(0,2,3)];F=F+[(a,c,b) for a,b,c in F] if two else F
        for lv in lvs:s.add(lv,P,F,m,bone,1)
def catm(p,k=4):
    p=np.array(p,float);q=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.arange(k)/k:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
# ------------------------------------------------------------------ people
SD=(1,-1)          # side 0 is the person's left (+x)
CRC,CR=A(0,.012,.030),A(.0735,.093,.0815)       # skull of a 223 mm head, face towards -y
class Man:
    """a person in one pose.  Torso coordinates q: metres of a 1.72 m adult, upright, origin between the hip joints, facing -y; the spine bends from tp (pelvis) to tc (chest) degrees forward"""
    def __init__(s,C,H=1.72,sex='m',age='y',bulk=1.,O=(0,.1,.9),tp=6,tc=16,look=(4,0),bone=None,skin='skin0',prot=.03,seed=0,sway=0.):
        s.C,s.H,s.m,s.age,s.seed=C,H,sex=='m',age,seed;kid=s.kid=age=='k';s.bulk=bulk;s.skin=skin;s.k=H/1.72 if not kid else .64*H/1.02
        s.th,s.sh,s.ua,s.fa,s.hand,s.an=(H*.240,H*.243,H*.171,H*.145,H*.106,H*.043+.012) if not kid else (H*.215,H*.215,H*.160,H*.135,H*.100,H*.045+.010)
        s.foot=(.157 if s.m else .152)*H+.018;s.hs=(1. if s.m else .965) if not kid else .90;s.hipx=(.086 if s.m else .084)*s.k;s.O=D3(*O);s.toe=None;s.tp,s.tc=tp,tc;s.b=bone or dict(pel=1,ch=2,hd=3,th=(4,5),sh=(6,7),ft=(8,9),ua=(10,11),fa=(12,13),hn=(0,0))
        z=np.linspace(-.20,.66,87);a=np.radians(tp+(tc-tp)*sst(.03,.37,z));d=np.stack([0*z,-np.sin(a),np.cos(a)],1);c=np.cumsum(d,0)*(z[1]-z[0]);c-=np.stack([np.interp(0,z,c[:,i]) for i in range(3)]);s.z,s.a,s.c=z.astype('f4'),a.astype('f4'),c.astype('f4')
        s.shx,s.shz=(.170 if s.m else .154)*(1 if not kid else 1.03),.449;s.S=[s.fw((g*s.shx,.005-prot,s.shz)) for g in SD]
        a1=math.radians(tc*.85);a2=math.radians(tc*.30+look[0]*.35);nb=s.fw((0,.018,.495));kk=s.k*(1 if not kid else .9);s.nk=nb;s.nm=nb+D3(0,-math.sin(a1),math.cos(a1))*.075*kk;s.Rh=rz(look[1])@rx(look[0]);s.Oh=s.nm+D3(0,-math.sin(a2),math.cos(a2))*.113*kk*(1 if not kid else 1.12)+s.Rh@D3(0,-.010,0)
        s.hip=[s.O+rx(tp)@D3(g*s.hipx,0,0) for g in SD];s.kn=[None,None];s.ank=[None,None];s.Rf=[np.eye(3)]*2;s.E=[None,None];s.W=[None,None];s.hd=[None,None]
        t=sorted([(z,w,d,y) for z,w,d,y in ([(-.0946,.151,.100,.007),(-.0344,.166,.112,.013),(.0344,.158,.106,.007),(.1376,.143,.098,-.003),(.2408,.146,.103,-.007),(.344,.156,.109,0),(.4214,.152,.100,.010),(.4816,.128,.078,.019),(.5246,.088,.063,.022),(.5676,.058,.058,.019)] if s.m else
          [(-.0946,.156,.103,.010),(-.0344,.170,.116,.016),(.0344,.156,.106,.008),(.1548,.120,.086,-.002),(.2408,.125,.089,-.003),(.344,.136,.096,0),(.4214,.134,.088,.010),(.4816,.112,.070,.019),(.5246,.076,.056,.022),(.5676,.050,.052,.019)])])
        if age=='o':t=[(z,w*1.03,d*(1.10 if .0<z<.3 else 1.02),y-(.014 if .0<z<.3 else 0)) for z,w,d,y in t]
        if kid:t=[(z,w*.98,d*1.10,y) for z,w,d,y in t]
        s.rows=[(z,w*(bulk if z<.5 else 1),d*(bulk if z<.5 else 1),y) for z,w,d,y in t];s.tor=Loft(s.rows,.024);s.nz=Noise(seed+3,(.13,.13,.20))
    def fw(s,q):
        """torso coordinates -> local"""
        q=np.asarray(q,float);z=q[2];a=np.interp(z,s.z,s.a);c=np.array([np.interp(z,s.z,s.c[:,i]) for i in range(3)]);return s.O+(c+D3(q[0],q[1]*math.cos(a),q[1]*math.sin(a)))*s.k
    def rest(s,P):
        p=(P-s.O.astype('f4'))/s.k;z=np.clip(p[:,2],-.2,.66)
        i=np.empty(len(p),int)
        for a in range(0,len(p),100000):q=p[a:a+100000];i[a:a+100000]=np.argmin((s.c[None,::3,1]-q[:,1:2])**2+(s.c[None,::3,2]-q[:,2:3])**2,1)
        z=s.z[::3][i]
        for _ in range(3):
            a=np.interp(z,s.z,s.a);cy,cz=np.interp(z,s.z,s.c[:,1]),np.interp(z,s.z,s.c[:,2]);dz=-(p[:,1]-cy)*np.sin(a)+(p[:,2]-cz)*np.cos(a);y=(p[:,1]-cy)*np.cos(a)+(p[:,2]-cz)*np.sin(a);z=z+dz*(1 if _ else .9);z=np.clip(z,-.2,.66)
        a=np.interp(z,s.z,s.a);cy,cz=np.interp(z,s.z,s.c[:,1]),np.interp(z,s.z,s.c[:,2]);dz=-(p[:,1]-cy)*np.sin(a)+(p[:,2]-cz)*np.cos(a);y=(p[:,1]-cy)*np.cos(a)+(p[:,2]-cz)*np.sin(a)
        return np.stack([p[:,0],y,z+dz],1).astype('f4')
    def legs(s,ank,pit,pole=(.10,-1,.25),yaw=(4,4),poles=None):
        for i,g in enumerate(SD):
            pl=poles[i] if poles else (g*pole[0],pole[1],pole[2]);s.ank[i]=D3(*ank[i]);s.kn[i]=ik2(s.hip[i],s.ank[i],s.th,s.sh,pl);s.Rf[i]=rz(g*yaw[i])@rx(pit[i])
        s.caps();return s
    def arms(s,W=None,grips=None,pole=(.55,.45,-.8),poles=None,hands=None):
        """grips: per side (centre, axis pointing to the little finger, forward direction of the knuckles or None)"""
        s.gr=[None,None]
        for i,g in enumerate(SD):
            pl=poles[i] if poles else (g*pole[0],pole[1],pole[2])
            if grips is not None and grips[i] is not None:
                G,u,f=grips[i][:3];G=D3(*G);u=un(u);f=D3(0,-1,.12) if f is None else D3(*f);f=un(f-u*(f@u));up=np.cross(u,f);up=up if up[2]>0 else -up;kh=s.hand/.182;s.gr[i]=(G,u,f,up,kh);s.W[i]=G-f*.070*kh+up*(.020)*kh+u*.004
            else:s.W[i]=D3(*W[i])
            s.E[i]=ik2(s.S[i],s.W[i],s.ua,s.fa,pl);h=(hands or [None,None])[i];s.hd[i]=h
            L=np.linalg.norm(s.W[i]-s.S[i])
            s.E[i]=ik2(s.S[i],s.W[i],s.ua,s.fa,pl)
        s.caps();return s
    def caps(s):
        k=s.k;c=[(s.fw((0,.0,-.02)),s.fw((0,.0,.40)),.085*k),(s.Oh,s.Oh+D3(0,0,.02),.070*s.hs)]
        for i in(0,1):
            if s.kn[i] is not None:c+=[(s.hip[i],s.kn[i],.050*k),(s.kn[i],s.ank[i],.036*k)]
            if s.E[i] is not None:c+=[(s.S[i],s.E[i],.032*k),(s.E[i],s.W[i],.024*k)]
        s.C.occ=[q for q in s.C.occ if q[-1] not in getattr(s,'oc',())];s.oc=set();r=[]
        for q in c:v=float(q[2])+len(r)*1e-9+id(s)%997*1e-12;r.append((q[0].astype('f4'),q[1].astype('f4'),v));s.oc.add(v)
        s.C.occ+=r
    # ---- skinning
    def wt(s,P,arms=True,legs=True,lap=.4):
        b=s.b;P=P.astype(float);w=np.zeros((len(P),NB));q=s.rest(P.astype('f4'));t=sst(.05,.34,q[:,2]);w[:,b['pel']]+=1-t;w[:,b['ch']]+=t
        if legs and s.kn[0] is not None:
            D=np.stack([np.minimum(seg(P,s.hip[i],s.kn[i]),seg(P,s.kn[i],s.ank[i])) for i in(0,1)],1);sd=sst(-.03,.03,D[:,1]-D[:,0])
            for i in(0,1):
                u=un(s.kn[i]-s.hip[i]);v=un(s.ank[i]-s.kn[i]);up=sst(-.05*s.k,.14*s.k,(P-s.hip[i])@u)*(1-sst(.06,.16,q[:,2])*(1-sst(.0,.12,(P-s.hip[i])@u-.18*s.k)))*(sd if i==0 else 1-sd);lo=sst(-.055,.055,(P-s.kn[i])@un(u+v))
                w*=(1-up)[:,None];w[:,b['th'][i]]+=up*(1-lo);w[:,b['sh'][i]]+=up*lo
        if arms and s.E[0] is not None:
            for i in(0,1):
                u=un(s.E[i]-s.S[i]);v=un(s.W[i]-s.E[i]);d=np.minimum(seg(P,s.S[i],s.E[i]),seg(P,s.E[i],s.W[i]));up=sst(-.02,.10,(P-s.S[i])@u)*(1-sst(.065*s.k,.10*s.k,d));lo=sst(-.04,.04,(P-s.E[i])@un(u+v));h=sst(-.05,-.005,(P-s.W[i])@v);w*=(1-up)[:,None]
                w[:,b['ua'][i]]+=up*(1-lo);w[:,b['fa'][i]]+=up*lo*(1-h);w[:,b['hn'][i]]+=up*lo*h
        return w
    def wtop(s,P):
        """a loose top: its hem follows the thighs only a little"""
        w=s.wt(P,legs=False);q=s.rest(P)
        if s.kn[0] is None:return w
        k=.42*sst(.10,-.04,q[:,2])*sst(.05,-.06,q[:,1]);x=sst(-.05,.05,q[:,0]);w*=(1-k)[:,None];w[:,s.b['th'][0]]+=k*x;w[:,s.b['th'][1]]+=k*(1-x);return w
    def whead(s,P):
        k=sst(-.155,-.065,(((P-s.Oh)@s.Rh)[:,2])/s.hs);w=np.zeros((len(P),NB));w[:,s.b['hd']]=k;w[:,s.b['ch']]=1-k;return w
    # ---- head
    def h_(s,P):return ((P-s.Oh)@s.Rh/s.hs).astype('f4')
    def hw(s,h):return s.Oh+s.Rh@(np.asarray(h,float)*s.hs)
    def head(s,glasses=False,mask=None,tris=(860,330,20),covered=.045,stubble=False,sung=False):
        """covered: hair or helmet hides the skull above this height, those triangles go"""
        r=np.random.default_rng(s.seed);j=r.uniform(-1,1,8);m,k,o=s.m,s.kid,s.age=='o';fw=(.0605 if m else .0565)*(1+.035*j[0])*(1.02 if k else 1);ch=(.0205 if m else .0170)+.0018*j[1];nz=(1.03 if m else .90)*(1+.09*j[2])*(.78 if k else 1);nl=.0965+.0022*j[3]-(.006 if k else 0)+(.001 if m else -.0008);jw=(.0255 if m else .0218)+.001*j[4];EY=(.0318,-.0725,.0050 if not k else -.004);s.EY=EY;EW=.0152 if m else .0162;IR=.0057 if m else .0062;lipz=-.0550+.0015*j[5]+(.004 if k else 0);br=.85 if m else .45
        def f(P):
            h=s.h_(P);a=h.copy();a[:,0]=np.abs(a[:,0]);d=ell(h,CRC,CR);d=smin(d,ell(h,(0,-.028,-.024),(fw,.0590,.070)),.035);d=smin(d,ell(a,(jw,-.022,-.057),(.0250,.040,.028)),.03);d=smin(d,ell(h,(0,-.0625,-.0875+(.008 if k else 0)),(ch,.0205,.0180)),.032)
            d=smin(d,ell(a,(.0375,-.054,-.018),(.0225,.026,.024) if not o else (.0225,.026,.018)),.024);d=smin(d,ell(a,(.026,-.0735,.0290),(.025,.0135+.0015*br,.0100)),.020)
            d=smin(d,limb(h,A(0,-.0795,.013),A(0,-nl,-.0205),[0,1],[.0046,.0078*nz]),.014);d=smin(d,ell(a,(.0095*nz,-nl+.008,-.0248),(.0070*nz,.0085,.0060)),.006);d=smax(d,-ell(a,(.0315,-.1000,.0070),(.0180,.0165,.0110)),.014)
            d=smin(d,ell(a,(EY[0],EY[1]+.0020,EY[2]),(.0150,.0125,.0118)),.007)
            d=smin(d,ell(h,(0,-.0775,lipz+.001),(.021,.0110,.0110)),.012);d=smin(d,ell(a,(.0052,-.0850,lipz+.0048),(.0105,.0055,.0036)),.005);d=smin(d,ell(h,(0,-.0835,lipz-.0045),(.0135,.0060,.0043)),.005);d=smax(d,-limb(a,A(0,-.0935,lipz+.0002),A(.021,-.0835,lipz-.0008),[0,1],[.0022,.0012]),.003)
            if o:d=smax(d,-limb(a,A(.020,-.0860,-.024),A(.033,-.0720,-.056),[0,1],[.0030,.0022]),.008)
            R=W.Rz(-24);e=(a-A(.0785,.012,-.006))@R;ear=ell(e,(0,0,0),(.0065,.0170,.0305));ear=smax(ear,-ell(e,(.0068,-.0015,.003),(.0066,.0112,.0210)),.003);d=smin(d,ear,.006)*s.hs
            rn=(.0540 if m else .0465)*s.k*(1 if not k else 1.12);n=smin(limb(P,s.nk.astype('f4')-A(0,0,.03),s.nm.astype('f4'),[0,.5,1],[rn*1.12,rn,rn*.97]),limb(P,s.nm.astype('f4'),s.hw((0,.020,-.030)).astype('f4'),[0,1],[rn*.97,rn*.97]),.02);return smin(d,n,.030)
        S.LIPZ=lipz
        def al(a):u=(a[:,0]-EY[0])/EW;z=a[:,2]-EY[2]-.0012*u;op=(.80 if m else .92) if not o else .68;return np.maximum(z-.0052*op*(1-np.clip(np.abs(u+.10),0,1.2)**2.4),-.0042*op*(1-np.clip(np.abs(u-.08),0,1.2)**2.2)-z)
        hp=lambda g,y=-.045:lambda P:(lambda h:np.where(h[:,1]<y,g(np.stack([np.abs(h[:,0]),h[:,1],h[:,2]],1)),.05))(s.h_(P)).astype('f4')
        lp=lambda a:np.maximum(np.maximum(a[:,2]-lipz-3.4*a[:,0]**2-.0062*np.sqrt(np.clip(1-(a[:,0]/.0226)**2,0,1))*(1-.16*np.exp(-(a[:,0]/.0035)**2)),-(a[:,2]-lipz-3.4*a[:,0]**2)-.0080*np.clip(1-(a[:,0]/.0212)**2,0,1)),a[:,0]-.0222)
        ir=lambda a:np.hypot(a[:,0]-EY[0]+.0004,a[:,2]-EY[2]-.0006)-IR
        lip='lip1' if m else ('lip2' if s.seed%3==1 else 'lip0');bw='browg' if o else 'brow';bt=(.0036 if m else .0022)
        pt=[(hp(lambda a:np.maximum(np.abs(a[:,2]-(.0265+EY[2]-.0055-9*(a[:,0]-.040)**2-.10*np.maximum(a[:,0]-.042,0)))-np.interp(a[:,0],[.017,.024,.040,.053],[.0032,bt,bt*.9,.0018]),np.abs(a[:,0]-.0345)-.0165),-.045),bw,.0052,1),(hp(lambda a:al(a)-(.0013 if m else .0019)*(a[:,2]>EY[2]-.001)),'lid',.0055,1),(hp(al),'eyew',.0050,2),(hp(lambda a:np.maximum(al(a),ir(a))),'iris',.0044,2),
          (hp(lp,-.055),lip,.0058,1)]
        if mask:pt=[q for q in pt if q[1]!=lip]
        def flush(P):
            a=s.h_(P);a=np.stack([np.abs(a[:,0]),a[:,1],a[:,2]],1);g=lambda c,r:np.exp(-(((a-A(*c))/r)**2).sum(1));k_=np.clip(.6*g((.044,-.062,-.020),.020)+.55*g((0,-.098,-.022),.013)+.7*g((.080,.012,-.006),.022),0,1)[:,None];o_=1+k_*np.array([.05,-.17,-.16]);R=W.Rz(-24);q=(a-A(.0785,.012,-.006))@R;o_*=(1-.34*np.exp(-((q[:,1]/.0095)**2+((q[:,2]-.003)/.0185)**2)**2)*(q[:,0]>-.004))[:,None]
            sk=g((EY[0],-.085,EY[2]-.011),.010)*.10;o_*=(1-sk)[:,None]
            if stubble:o_*=(1-.20*np.clip(g((.0,-.08,-.075),.030)+g((.035,-.045,-.07),.028),0,1))[:,None]
            return o_
        cov=lambda c:(lambda h:~((h[:,2]>covered+.25*np.clip(h[:,1]+.02,-.1,.0)*-1+.012)&(h[:,1]>-.088)))(s.h_(c))&(c[:,2]>s.nk[2]-.05)
        s.headf=f;lo,hi=s.Oh-.135,s.Oh+.135;lo=np.minimum(lo,s.nk-.07);hi=np.maximum(hi,s.nk+.07);sdf(s.C,f,lo.astype('f4'),hi.astype('f4'),.0021,tris,s.skin,s.whead,pt,keep=cov,tone=flush,eps=(.010,.004,.0012),maxpaint=2.7 if s.C.q==1 else 1.95,fix=True)
        if mask:
            def mk(P):h=s.h_(P);p=np.maximum(np.maximum(h[:,2]+.010-.30*np.clip(-h[:,1]-.07,-.05,.03),-.098-h[:,2]),h[:,1]+.012+.55*np.abs(h[:,2]+.05));d0=f(P);b=ell(h,(0,-.066,-.045),(.052,.048,.050))*s.hs;d=smin(d0,b,.02);return smax(d-.0068,p*s.hs,.002)
            sdf(s.C,mk,(s.Oh-.12).astype('f4'),(s.Oh+.10).astype('f4'),.0022,(300,70,0),mask,one(s.b['hd']),ao=.5,scene=.4,fix=True)
            for g in SD:h=Hard(s.C,bone=s.b['hd']);h.tube([s.hw((g*x,y,z)) for x,y,z in((.060,-.040,-.024),(.078,-.012,.002),(.083,.016,.016),(.080,.024,-.012),(.064,-.014,-.058))],.0011,mask,(3,0,0));h.done()
        if glasses or sung:
            h=Hard(s.C,bone=s.b['hd']);gm='glass'
            for g in SD:
                rg=[s.hw((g*EY[0]+.0205*math.copysign(abs(math.cos(t))**.8,math.cos(t)),-.0945+.5*abs(g*EY[0]+.0205*math.cos(t)-0)**2*6,EY[2]-.002+.0165*math.copysign(abs(math.sin(t))**.8,math.sin(t)))) for t in np.linspace(0,2*math.pi,14,endpoint=False)]
                h.tube(rg,.0012,gm,(4,3,0),closed=True)
                if sung:c=np.mean(rg,0);h.add(2,np.concatenate([[c],rg]),[(0,1+j,1+(j+1)%14)for j in range(14)],'gloss')
                h.tube([s.hw(p) for p in((g*.0525,-.079,.008),(g*.074,-.045,.009),(g*.0815,.004,.010),(g*.083,.022,-.004))],.0014,gm,(4,3,0))
            h.tube([s.hw((x,-.0955,.006+EY[2]*.2)) for x in(-.0115,0,.0115)],.0012,gm,(4,3,0));h.done()
class S:LIPZ=-.055
# ---- hair: a sculpted volume with locks laid over it that follow the flow of the hair
YL=[-.12,-.085,-.06,-.036,-.018,-.004,.022,.036,.060,.095,.12]
HL=dict(short=[.062,.058,.051,.022,-.010,-.006,.024,-.026,-.050,-.056,-.056],fringe=[.034,.032,.030,.014,-.014,-.010,.020,-.030,-.055,-.058,-.058],side=[.054,.050,.044,.018,-.010,-.006,.022,-.026,-.050,-.054,-.054],pulled=[.066,.063,.056,.032,.002,-.002,.018,-.020,-.044,-.045,-.045],old=[.074,.071,.064,.040,.004,.002,.022,-.024,-.048,-.052,-.052],bob=[.030,.028,.024,-.01,-.09,-.095,-.095,-.095,-.095,-.095,-.095],long=[.066,.060,.050,.020,-.060,-.085,-.09,-.09,-.09,-.09,-.09])
LOWS=dict(short=([-.056,-.040,-.028,-.018,-.004,.010,.030,.045,.070],[.030,.012,-.010,-.016,-.006,.018,.012,-.032,-.070]),old=([-.056,-.040,-.028,-.018,-.004,.010,.030,.045,.070],[.046,.030,.006,-.004,.002,.020,.014,-.026,-.060]))
def cap_at(u):return CRC+u*(1/np.linalg.norm(u/CR))
def strips(C,s,PP,FF,NN,TT,c,wf,m=4):
    """locks as one part of the close level; points in head coordinates"""
    P=np.array(PP,float);F=np.array([(q[0],q[j],q[j+1]) for q in FF for j in(1,2)]);x=P[F];F=F[np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>1e-9];N=np.array(NN,float);x=P[F];fl=(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])*N[F].mean(1)).sum(1)<0;F[fl]=F[fl][:,[0,2,1]];Pw=s.Oh+(P*s.hs)@s.Rh.T;h0=C.hard;C.hard=True;C.emit(2,Pw,F,np.full(len(F),c,object),N@s.Rh.T,wf(Pw.astype('f4')),np.clip(np.array(TT),.3,1.7));C.hard=h0
def locks(s,layers,c,wf,seed=4,crown=(.016,.40,1.),low=None,K=3,sweep=0.,fringe=.25,messy=1.,skip=None):
    """flat pointed locks that run from the crown over the close cap in layers (start angle, length, count, height at root and tip, half width); each carries strands in its normals and shades"""
    r=np.random.default_rng(seed);cr=un(crown);e1=un(np.cross(cr,[1,0,0]));e1=-e1 if e1[1]>0 else e1;e2=np.cross(cr,e1);PP,FF,NN,TT=[],[],[],[];n0=0;u=lambda al,ph:math.cos(al)*cr+math.sin(al)*(math.cos(ph)*e1+math.sin(ph)*e2);V=np.array([-1,-.36,.36,1.]);m=4
    for li,(a0,da,n,h0,h1,w) in enumerate(layers):
        if s.C.q<1:n=int(n*.72);w=w*1.25
        h0,h1=(.0034+(h-.0034)*.55 for h in(h0,h1))
        for i in range(n):
            ph=2*math.pi*(i+.5*(li%2)+r.uniform(-.28,.28))/n;fr=max(math.cos(ph),0)**2;L_=da*r.uniform(.82,1.22)*(1+fringe*fr*(li>1));sw=(r.uniform(.05,.42)*(1 if li>2 else .45))*messy+sweep*fr;w_=w*r.uniform(.8,1.2);lift=(r.uniform(0,.0022)+.0012*fr*(li>2))*messy;lw=low or (lambda e:(.039+.008*math.sin(ph*9+li)+.003*li-1.0*max(abs(e[0])-.046,0) if e[1]<-.056 else float(np.interp(e[1],*LOWS['short']))))
            for _ in range(16):
                e=cap_at(u(a0+L_,ph+sw))
                if e[2]<lw(e):L_*=.9
                else:break
            e=cap_at(u(a0,ph))
            if skip and (skip(cap_at(u(a0+L_,ph+sw))) or skip(cap_at(u(a0+L_*.7,ph+sw*.5)))):continue
            if L_<.14 or (e[1]<-.040 and e[2]<.058+.012*(li<2)):continue
            c_=[]
            for k in range(K+1):t=k/K;v=u(a0+L_*t,ph+sw*t*t);c_.append(cap_at(v)+v*(h0+(h1-h0)*t+.0018*math.sin(math.pi*min(t*1.15,1))+lift*t))
            c_=np.array(c_);tg=np.gradient(c_,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);nr=(c_-CRC)/(CR.astype(float)**2);nr/=np.linalg.norm(nr,axis=1,keepdims=True);lt=np.cross(tg,nr);lt/=np.linalg.norm(lt,axis=1,keepdims=True)
            prof=np.array([-1.3,.5,.45,-1.3])+r.uniform(-.16,.16,m);jit=r.uniform(-.34,.34,m);sh=np.array([.70,1.08,.98,.72])*r.uniform(.86,1.14,m)*r.uniform(.86,1.14);tk=.0042
            for k in range(K+1):
                t=k/K;wd=w_*(.62+.38*math.sin(math.pi*min(t*1.3+.18,1)*.5))*max(1-t**1.9,.03);kt=tk*(1-.55*t)
                for j in range(m):PP.append(c_[k]+lt[k]*V[j]*wd+nr[k]*(prof[j]*kt if t<.99 else 0));NN.append(un(nr[k]+lt[k]*(V[j]*.62+jit[j]*(1 if t<.95 else .3))+tg[k]*(.25*(t-.4))));TT.append(sh[j]*(.74+.40*math.sin(math.pi*min(t*.95+.05,1)))*(1.0+.08*li/6))
            FF+=[(n0+k*m+j,n0+k*m+j+1,n0+(k+1)*m+j+1,n0+(k+1)*m+j) for k in range(K) for j in range(m-1)];n0+=m*(K+1)
    if PP:strips(s.C,s,PP,FF,NN,TT,c,wf)
def drape(s,f,axis,ang,c,wf,w=.016,K=5,seed=3,z0=0.,z1=1.,o=.0022,wild=.10):
    """locks that hang on the volume f (head coordinates): each follows the axis at its own angle, 0 = behind"""
    r=np.random.default_rng(seed);ax=np.array(axis,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ax,axis=0),axis=1))];t/=t[-1];n=len(ang);m=4;V=np.array([-1,-.36,.36,1.]);P=[];W_=[]
    for a in ang:
        u=np.linspace(z0+r.uniform(0,.12),z1-r.uniform(0,.10),K+1);a=a+r.uniform(-.10,.10);sw=r.uniform(-1,1)*wild;w1=w*r.uniform(.8,1.2)
        for k,q in enumerate(u):b_=a+sw*(k/K)**2;P.append(np.r_[[np.interp(q,t,ax[:,j]) for j in range(3)],math.sin(b_),math.cos(b_)]);W_.append(w1)
    P=np.array(P);d=np.c_[P[:,3],P[:,4],0*P[:,3]];X=P[:,:3]+d*.16;oo=np.tile(np.r_[-.0015,np.full(K,o)],n)
    for _ in range(50):X=X-d*(np.clip(f(X.astype('f4'))-oo,-.02,.02)*.75)[:,None]
    bad=(np.abs(f(X.astype('f4'))-oo)>.010).reshape(n,K+1);N=grad(f,X,.007).reshape(n,K+1,3);X=X.reshape(n,K+1,3);W_=np.array(W_).reshape(n,K+1);PP,FF,NN,TT=[],[],[],[];n0=0
    for i in range(n):
        for k in range(1,K+1):
            if bad[i,k]:X[i,k]=X[i,k-1]-[0,0,.004]
        if bad[i,:3].any():continue
        c_=X[i];tg=np.gradient(c_,axis=0);tg/=np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),1e-9);nr=N[i]-tg*(N[i]*tg).sum(1,keepdims=True);nr/=np.linalg.norm(nr,axis=1,keepdims=True);lt=np.cross(tg,nr);pr=np.array([-1.4,.5,.45,-1.4])+r.uniform(-.16,.16,m);jit=r.uniform(-.34,.34,m);sh=np.array([.66,1.08,.98,.68])*r.uniform(.88,1.12,m)*r.uniform(.82,1.16);h=r.uniform(0,.0018)
        for k in range(K+1):
            q=k/K;wd=W_[i,k]*(.55+.45*math.sin(math.pi*min(q*1.2+.12,1)*.5))*max(1-q**2.4,.05)*(.45 if k==0 else 1)
            for j in range(m):PP.append(c_[k]+lt[k]*V[j]*wd+nr[k]*(pr[j]*.0032*(q<.99)+h));NN.append(un(nr[k]+lt[k]*(V[j]*.6+jit[j])));TT.append(sh[j]*(.80+.30*math.sin(math.pi*min(q+.05,1))))
        FF+=[(n0+k*m+j,n0+k*m+j+1,n0+(k+1)*m+j+1,n0+(k+1)*m+j) for k in range(K) for j in range(m-1)];n0+=m*(K+1)
    if PP:strips(s.C,s,PP,FF,NN,TT,c,wf)
LYS=dict(short=[(1.60,.50,15,.0045,.0040,.0150),(1.22,.54,14,.0070,.0054,.0160),(.86,.62,14,.0100,.0070,.0165),(.48,.70,13,.0132,.0098,.0165),(.14,.70,8,.0148,.0120,.0155),(.0,.50,4,.0155,.0140,.0150)],
  thin=[(1.55,.42,16,.0024,.0022,.0135),(1.20,.46,15,.0040,.0034,.0145),(.85,.52,13,.0064,.0048,.0150),(.45,.58,11,.0088,.0068,.0150),(.0,.55,6,.0102,.0086,.0140)])
def hair(s,st='short',c='hair0',helmet=False,tris=None,nl=20,wind=.06,tailb=20,bangs=False,seed=None):
    """st: short fringe side old crop | pony bun low | bob long; wind: how far loose hair streams back; helmet: True under a helmet, 'hat' under a hat"""
    C=s.C;seed=s.seed+3 if seed is None else seed;r=np.random.default_rng(s.seed+11);N1=Noise(s.seed+5,(.030,.040,.050));N2=Noise(s.seed+6,(.05,.05,.07));key={'pony':'pulled','bun':'pulled','low':'pulled','crop':'short'}.get(st,st);hl=np.array(HL[key]);loose=st in('bob','long');pul=key=='pulled'
    cr=(.0850,.1035,.0925) if loose else (.0785,.0975,.0870) if pul else dict(short=(.0815,.1015,.0925),fringe=(.0835,.1040,.0940),side=(.0825,.1020,.0935),old=(.0785,.098,.0865),crop=(.0772,.0965,.0855)).get(st)
    cut_=.034 if helmet is True else .060 if helmet else 9;slope=.048 if helmet is True else 0.
    def edge(h):return np.interp(h[:,1],YL,hl).astype('f4')
    def vol(h,g=0.):
        an=np.arctan2(h[:,0],-(h[:,1]-.03));n=N1(h);am=(.0024 if pul else .0046 if not loose else .0022)*(1 if not g else .3);d=ell(h,(0,.013,.031),cr)+g
        if loose:
            a=np.stack([np.abs(h[:,0]),h[:,1],h[:,2]],1);d=smin(d,ell(a,(.040,.022,-.045),(.047,.066,.062)),.03);d=smax(d,-ell(h,(0,-.112,-.030),(.0560,.084,.0865)),.010)
            if bangs:d=smin(d,smax(ell(h,(0,-.028,.045),(.0745,.071,.05)),np.maximum(edge(h)-h[:,2],h[:,1]+.02),.008),.006)
        d=d-am*fold(an*(13 if not pul else 17)+1.6*n+h[:,2]*(26 if not loose else 6))-(.0026 if not pul else .0006)*N2(h)*(1 if not g else .3)
        if st=='bob':d=smax(d,-.098-h[:,2]+.10*np.clip(-h[:,1],-.05,.05)-.003*np.sin(an*7),.010)
        elif not loose:d=smax(d,edge(h)+(.004 if g else 0)+.40*np.maximum(np.abs(h[:,0])-.047,0)*(h[:,1]<-.03)-.0040*n*(0 if pul else 1)-h[:,2],.006)
        if helmet:d=smax(d+.0035,h[:,2]-cut_+slope*sst(-.02,.06,h[:,1]),.008)
        return d
    z0=-.030 if st in('low','bob','long') else .028;T=None
    if st in('pony','low'):T=[(0,.094,z0),(0,.122,z0-.006),(.004,.140+wind*.5,z0-.045),(.010,.148+wind*1.1,z0-.105),(.004,.136+wind*1.6,z0-.170)];R_=[.014,.021,.025,.020,.004]
    elif st=='long':T=[(0,.055,-.02),(0,.082,-.09),(.004,.098+wind*.6,-.165),(.010,.104+wind*1.5,-.235),(.006,.100+wind*2.3,-.290)];R_=[.050,.050,.045,.034,.010]
    def tl(h):
        d=None
        for (p,q,a,b) in zip(T,T[1:],R_,R_[1:]):e=limb(h,A(*p),A(*q),[0,1],[a,b],flat=(A(1,0,0),.62) if st=='long' else None);d=e if d is None else smin(d,e,.012)
        an=np.arctan2(h[:,0],h[:,1]-.12);return d-.0018*fold(an*(7 if st!='long' else 9)+h[:,2]*22+1.2*N1(h))
    full_=not helmet or helmet=='hat';lk=full_ and st not in('crop',) and nl>0
    def fh(h,g=0.):
        d=vol(h,g)
        if T is not None:d=smin(d,tl(h),.012 if st!='long' else .03)
        if st=='bun':d=smin(d,ell(h,(0,.106,.052),(.034,.029,.033))-.0016*fold(np.arctan2(h[:,0],h[:,2]-.05)*5+h[:,1]*60),.008)
        return d
    def wf(P):
        w=s.whead(P)*0;w[:,s.b['hd']]=1
        if T is not None and tailb is not None:h=s.h_(P);k=sst(.10,.16,h[:,1]-.25*h[:,2]) if st!='long' else sst(-.05,-.22,h[:,2])*.8;w[:,s.b['hd']]=1-k;w[:,tailb]+=k
        return w
    tn=lambda k:(lambda P:(lambda h:np.repeat(k*(1.0+.16*N1(h*2.2)+(.42*(fold(np.arctan2(h[:,0],-(h[:,1]-.03))*17+1.6*N1(h)+h[:,2]*26)) if pul else 0))[:,None],3,1))(s.h_(P)));pts=[s.hw(p) for p in((-.1,-.12,-.1),(.1,.13,.13))]+([s.hw(p) for p in T] if T else [])
    lo,hi=np.min(pts,0)-.05,np.max(pts,0)+.05;face=lambda c:(lambda h:~(ell(h,CRC,CR-A(.004,.004,.004))<0))(s.h_(c));g_=.0030 if not lk else (.0042 if not(pul or loose) else .0030 if pul else .0010);n2=tris[0] if tris else (260 if helmet is True and T is None else 420 if helmet is True else 330 if not(pul or loose) else 560 if pul else 520)
    sdf(C,lambda P:fh(s.h_(P),g_)*s.hs,lo.astype('f4'),hi.astype('f4'),.0028,(n2,0,0),c,wf,keep=face,tone=tn(.80 if lk else 1.),ao=.7,eps=(.012,.005,.0020),scene=.6,fix=True)
    sdf(C,lambda P:fh(s.h_(P))*s.hs,lo.astype('f4'),hi.astype('f4'),.0028,(0,(130 if helmet is True else 220),22),c,wf,keep=face,tone=tn(1.),ao=.7,eps=(.012,.005,.0020),scene=.6,fix=True);C.fixed=False
    if not lk:
        if T is not None:tail_(s,T,R_,c,wf,r,st)
        return
    if pul:
        cr_=(0.,1.0,.42) if st!='low' else (0.,1.0,-.10);s.locks([(2.35,.95,12,.0040,.0050,.0195),(1.92,1.0,15,.0062,.0062,.0195),(1.38,1.0,13,.0074,.0074,.0190),(.85,.75,8,.0082,.0084,.0170)],c,wf,seed,crown=cr_,low=lambda e:float(np.interp(e[1],YL,hl))-.002,messy=.35,fringe=0,skip=lambda e:(-.052<e[1]<.044 and e[2]<.030) or e[2]<-.040)
        if T is not None:tail_(s,T,R_,c,wf,r,st)
        if bangs:s.locks([(.16,.86,16,.0068,.0088,.0140)],c,wf,seed+9,crown=(.10,-.62,1.),low=lambda e:.029+.006*math.sin(e[0]*90) if e[1]<-.05 and abs(e[0])<.05 else (-.030 if e[1]<-.03 else .2),fringe=.2,messy=.8)
    elif loose:
        fv=lambda h:fh(h);hat=helmet=='hat'
        if st=='bob':
            s.drape(fv,[(0,.030,.112),(0,.020,.060),(0,.014,-.01),(0,.014,-.112)],np.linspace(-2.05,2.05,16),c,wf,.0190,5,seed,.02 if not hat else .40,1.02);s.drape(fv,[(0,.022,.115),(0,.018,.070),(0,.014,-.01),(0,.014,-.105)],np.linspace(-1.95,1.95,11),c,wf,.0200,5,seed+1,.0 if not hat else .42,.86,o=.0045)
        else:
            s.drape(fv,[(0,.030,.112),(0,.020,.060),(0,.030,-.02),T[1],T[2],T[3],T[4]],np.linspace(-1.05,1.05,12),c,wf,.0175,6,seed,.02,.98,wild=.05);s.drape(fv,[(0,.030,.115),(0,.020,.060),(0,.014,-.02),(0,.030,-.120)],[*np.linspace(-1.95,-1.0,5),*np.linspace(1.0,1.95,5),-.5,0,.5],c,wf,.0190,5,seed+1,.0,.98,o=.0042)
        if hat:return
        if bangs:s.locks([(.30,.66,15,.0128,.0104,.0160),(.02,.80,11,.0148,.0124,.0165)],c,wf,seed+9,crown=(.0,-.45,1.),low=lambda e:.027+.006*math.sin(e[0]*90+1) if e[1]<-.045 and abs(e[0])<.056 else (.055 if e[1]>-.02 else .0),fringe=.2,messy=.6)
        else:s.locks([(.22,1.25,11,.0128,.0104,.0190),(.02,1.3,8,.0144,.0124,.0185)],c,wf,seed+9,crown=(.20,-.42,1.),low=lambda e:(.060 if e[1]<-.055 and abs(e[0])<.042 else -.050 if e[1]<.02 else .2),fringe=0,messy=.6)
    else:
        k=dict(short={},side=dict(crown=(.34,.30,1.),sweep=-.35,fringe=.30,messy=.75),fringe=dict(crown=(.12,.40,1.),fringe=.38,messy=1.15),old=dict(crown=(.25,.35,1.),sweep=-.30,messy=.6))[st];s.locks(LYS['thin' if st=='old' else 'short'],c,wf,seed,low=(lambda e:.052 if e[1]<-.056 else float(np.interp(e[1],*LOWS['old']))) if st=='old' else None,**k)
def tail_(s,T,R_,c,wf,r,st):
    """locks round a pony tail"""
    TT=catm(T,3);RR=np.interp(np.linspace(0,1,len(TT)),np.linspace(0,1,len(T)),R_);tg=np.gradient(TT,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);V_,N_,T_,F=[],[],[],[];n0=0
    if st=='long':return
    for i in range(11):
        a=2*math.pi*(i+r.uniform(-.3,.3))/11;k0=int(r.integers(1,4));k1=min(k0+int(r.integers(7,10)),len(TT)-1);ks=np.unique(np.r_[np.arange(k0,k1,2),k1]);tb=r.uniform(.8,1.25);dv=r.uniform(-.25,.25);w=r.uniform(.34,.46)
        for q,k in enumerate(ks):
            B=frame(tg[k]);e=(q+.5)/len(ks);ww=w*max(1-e**3,.1)
            for v in(-1,-.36,.36,1):aa=a+dv*e+v*ww;d=B[:,0]*math.cos(aa)+B[:,1]*math.sin(aa);V_.append(TT[k]+d*(RR[k]+(.0040 if abs(v)<1 else -.0016)));N_.append(un(d+np.cross(tg[k],d)*r.uniform(-.25,.25)));T_.append(tb*(1.12 if abs(v)<1 else .74))
        n=len(ks);F+=[(n0+k*4+j,n0+k*4+j+1,n0+(k+1)*4+j+1,n0+(k+1)*4+j) for k in range(n-1) for j in range(3)];n0+=n*4
    strips(s.C,s,V_,F,N_,T_,c,wf)
Man.locks,Man.drape=locks,drape
def helmet(s,kind='moped',c='hw',visor=True,tris=(620,230,26)):
    C=s.C;hd=s.b['hd']
    if kind=='moped':
        O,I=CR+A(.029,.031,.031),CR+A(.009,.010,.010)
        def rim(h):return np.interp(h[:,1],[-.12,-.070,-.050,-.030,.010,.05,.09,.13],[.044,.042,.030,-.030,-.044,-.050,-.054,-.054]).astype('f4')
        def f(P):h=s.h_(P);o=ell(h,CRC,O);d=smax(o,-ell(h,CRC,I),.004);d=smax(d,rim(h)-h[:,2],.007);b=np.abs(h[:,2]-rim(h)-.007)-.0042;return smin(d,smax(o-.0018,np.maximum(b,-o-.004),.002),.002)*s.hs
        pt=[(lambda P:(lambda h:np.abs(h[:,2]-rim(h)-.004)-.0075)(s.h_(P)),'plas',None,1),(lambda P:(lambda h:ell(h,CRC,CR+A(.0215,.0225,.0225)))(s.h_(P)),'plas',None,1)]
        if c in STR:pt.append((lambda P:(lambda h:np.where(h[:,2]>.03,np.abs(h[:,0])-.016,.05))(s.h_(P)),STR[c],.016,1))
    else:
        O,I=CR+A(.030,.036,.030),CR+A(.006,.007,.006)
        def rim(h):return np.interp(h[:,1],[-.12,-.075,-.045,-.015,.015,.045,.080,.13],[.058,.054,.046,.040,.036,.016,-.006,-.012]).astype('f4')
        def f(P):
            h=s.h_(P);x=np.abs(h[:,0]);o=ell(h,CRC+A(0,.006,0),O);d=smax(o,-ell(h,CRC,I),.003);d=smax(d,rim(h)-h[:,2],.005)
            for xx,w in((.0,.0095),(.030,.0085),(.056,.0075)):
                for y,l in((-.050,.030),(.030,.034),(.085,.020)):d=smax(d,-np.maximum(np.maximum(np.sqrt(((x-xx)/w)**2+((h[:,1]-y)/l)**2)*w-w,CRC[2]+.02-h[:,2]),-(o+.0135)),.003)
            return d*s.hs
        pt=[(lambda P:(lambda h:ell(h,CRC,CR+A(.0195,.022,.0195)))(s.h_(P)),'plas',None,1),(lambda P:(lambda h:np.abs(h[:,2]-rim(h)-.004)-.006)(s.h_(P)),'plas',None,1)]
    sdf(C,f,(s.Oh-.17).astype('f4'),(s.Oh+.17).astype('f4'),.0028,tris,c,one(hd),pt,eps=(.012,.005,.002),ao=.6,scene=.3,fix=True,qm=.6,hide=hd)
    if visor and kind=='moped':
        def v(P):h=s.h_(P);e=ell(h,CRC,CR+A(.036,.043,.040));w=np.abs(h[:,2]-.048-.10*(h[:,1]+.1))-.021;return smax(np.maximum(np.abs(e)-.0024,h[:,1]+.040),w,.003)*s.hs
        sdf(C,v,(s.Oh-.17).astype('f4'),(s.Oh+.12).astype('f4'),.0022,(220,70,0),'gloss',one(hd),ao=0,scene=0,eps=(.01,.005,.003),qm=.7)
        h=Hard(C,bone=hd)
        for g in SD:h.turn(s.hw((g*.1035,-.030,.044)),[(-.004,.0002),(-.004,.012),(.003,.010),(.003,.0002)],(12,0,0),'plas',ax=s.Rh@D3(1,0,0),closed=False)
        h.done()
    h=Hard(C,bone=hd)
    for g in SD:h.tube([s.hw((g*x,y,z)) for x,y,z in((.082,-.010,.0),(.075,-.022,-.040),(.050,-.040,-.082),(.022,-.050,-.101),(0,-.050,-.104))],.0040,'plas',(4,3,0),flat=(s.Rh@D3(0,1,0),.35))
    h.done()
STR={}
def cap(s,kind='beanie',c='hw',c2=None):
    C=s.C;hd=s.b['hd'];N=Noise(s.seed+40,(.05,.05,.05));seam=None
    if kind=='beanie':
        def f(P):
            h=s.h_(P);an=np.arctan2(h[:,0],h[:,1]-.012);d=ell(h,(0,.018,.048),(.0865,.106,.094))-.0010*N(h);rm=.034+.40*np.clip(-h[:,1]-.03,-.2,.05)*.5-.05*sst(-.02,.06,h[:,1]);cf=(h[:,2]<rm+.040);d=d-.0065*sst(rm+.043,rm+.037,h[:,2]);d=smax(d,rm-h[:,2],.007);b=length(h-A(0,.024,.158))-.026-.0035*np.sin(h[:,0]*330)*np.sin(h[:,1]*330)*np.sin(h[:,2]*330);return (np.minimum(d,b) if c2 else d)*s.hs
        pt=[(lambda P:length(s.h_(P)-A(0,.024,.158))-.034,c2,None,0)] if c2 else []
        seam=lambda P:(lambda h:np.where(h[:,2]<.034+.20*np.clip(-h[:,1]-.03,-.2,.05)-.05*sst(-.02,.06,h[:,1])+.036,np.arctan2(h[:,0],h[:,1]-.012)*9,math.pi/2))(s.h_(P))
    elif kind=='cap':
        def f(P):h=s.h_(P);d=smax(ell(h,(0,.012,.042),(.0875,.107,.092)),.044+.17*h[:,1]-h[:,2],.006);zb=.040-3.2*h[:,0]**2+.12*(h[:,1]+.09);b=np.maximum(np.abs(h[:,2]-zb)-.0030,(np.sqrt((h[:,0]/.074)**2+((h[:,1]+.082)/.090)**2)-1)*.074);return smin(d,np.maximum(b,h[:,1]+.055),.006)*s.hs
        pt=[]
    else:
        def f(P):
            h=s.h_(P);r_=np.sqrt(h[:,0]**2+((h[:,1]-.012)*.93)**2);d=smax(ell(h,(0,.012,.046),(.0885,.107,.088)),.046-h[:,2],.006);zb=.052-.12*(r_-.085)+.005*np.sin(3*np.arctan2(h[:,1],h[:,0])+1);return smin(d,smax(np.abs(h[:,2]-zb)-.0032,np.maximum(r_-.168,.07-r_),.003),.008)*s.hs
        pt=[(lambda P:(lambda h:np.maximum(np.abs(h[:,2]-.068)-.012,np.hypot(h[:,0],h[:,1])-.125))(s.h_(P)),c2 or 'plas',.016,1)]
    sdf(C,f,(s.Oh-.20).astype('f4'),(s.Oh+.20).astype('f4'),.0030,(560,190,26),c,one(hd),pt,eps=(.012,.005,.002),scene=.3,fix=True,hide=hd,seam=seam,maxpaint=2.2)
Man.hair=hair;Man.helmet=helmet;Man.cap=cap
# ---- folds of cloth that fan out from the inner side of a bent joint
def crease(P,a,j,c,amp,rad,n,sd,off=.0,parts=False):
    u=un(np.asarray(a,float)-j);v=un(np.asarray(c,float)-j);fx=1+u@v
    if fx<.05:return (np.zeros(len(P)),np.zeros(len(P))) if parts else 0
    bi=un(u+v);pl=un(np.cross(u,v));e=np.cross(pl,bi);r=P-(j+bi*off).astype('f4');x=r@bi.astype('f4');y=r@e.astype('f4');t=np.arctan2(y,x+.02);l=np.hypot(x,y);z=r@pl.astype('f4');a_=amp*min(fx*1.6,1)*np.exp(-((l-rad*.55)/rad)**2)*sst(-.035,.02,x);ph=t*n+z*22+sd+1.2*np.sin(z*31+sd);return (a_,ph) if parts else a_*fold(ph)
def strongest(n,parts,lim):
    """phase of the strongest fold at every point (a flat value where there is none): the mesh gets edges along the ridges"""
    A_=np.full(n,lim);ph=np.full(n,math.pi/2)
    for a,p in parts:k=a>A_;A_[k]=a[k];ph[k]=p[k]*.5
    return ph
LAP=.150   # so far forward the cloth lies on the thighs
def top(s,c,sl=.62,loose=.014,hf=.01,hb=-.085,neck=.530,puff=0,paint=(),r=None,tris=(2300,520,48),rib=None,lines=True,gap=0,cuff=.94,vox=.0050,folds=1.7,name='top'):
    """sl: share of the upper arm (<=1) or 2 = long sleeve"""
    C=s.C;k=s.k;f_=1 if s.m else .93;fat=(.5+.5*s.bulk);rr=r or ((.0590,.0560,.0600) if sl<=1 else (.0580,.0520,.0445,.0420,.0345));rr=np.array(rr)*k*(1 if s.m else .92)*fat*(1.12 if s.kid else 1)+puff*.6;nz=s.nz;yk=[(A(0,.016,.480),A(g*(s.shx-.006),.004-.03,.436)) for g in SD]
    def body(q):
        d=s.tor(q)-loose-puff
        if not s.m and not s.kid:
            for g in SD:d=smin(d,ell(q,(g*.070,-.062,.330),(.058+loose,.046+loose,.058+loose)),.045)
        for a,b in yk:d=smin(d,limb(q,a,b,[0,.45,1],np.array([.052,.0475,.0465])*f_*fat+loose*.4+puff),.055)
        return d
    def f(P):
        q=s.rest(P);z=q[:,2];an=np.arctan2(q[:,0],-q[:,1]);n=nz(q);d=body(q);fr=sst(.02,-.05,q[:,1])
        am=folds*(1 if not puff else .5);bend=min((s.tc-s.tp)/18+.35,1.4)
        d=d-am*(.0060*bend*fr*np.exp(-((z-.13)/.085)**2)*fold(z*88+1.7*np.sin(an*2)+1.1*n)+.0042*sst(.30,.05,z)*(.35+.65*sst(hb,hb+.12,z))*fold(an*8+2*n+9*z)*(1-.6*fr)+.0015*n)
        if puff:d=d-puff*.85*(np.abs(np.sin(z*math.pi/.066+.25*n))**.6-.6)
        d=d*k
        for i,g in enumerate(SD):
            u=un(s.E[i]-s.S[i]);t=(P-s.S[i].astype('f4'))@u.astype('f4');S0=(s.S[i]-u*.008).astype('f4');E_=s.E[i].astype('f4')
            if sl<=1:
                L_=sl*s.ua;dn=D3(0,0,-1);od=un(dn-(dn@u)*u+D3(1e-4,0,0)).astype('f4');e=limb(P,S0,E_,[0,.5*sl,sl],rr[:3],off=[0,.002,.008],od=od)-.0030*am*fold(t*48+3*np.sin(P@A(17,9,4)+g))*sst(0,.05,t);e=smax(e,t-L_,.003);e=smax(e,-np.maximum(limb(P,S0,E_,[0,.5*sl,sl],rr[:3]-.0065,off=[0,.002,.008],od=od),L_-.013-t),.002)
            else:
                Wr=s.W[i].astype('f4');v=un(s.W[i]-s.E[i]);t2=(P-E_)@v.astype('f4');e=smin(limb(P,S0,E_,[0,.45,1],rr[:3]),limb(P,E_,Wr,[0,.5,1],rr[2:5]),.022);e=e-am*crease(P,s.S[i],s.E[i],s.W[i],.0075,.075,11,g)-am*.0032*np.exp(-((t2-s.fa*.80)/.045)**2)*fold(t2*150+2.4*np.sin(P@A(29,23,11)))-am*.0022*fold(t*44+2*n+P@A(9,13,0))*sst(.04,.1,t)
                if puff:e=e-puff*.75*(np.abs(np.sin(np.where(t2>0,t2+s.ua,t)*math.pi/.066))**.6-.6)
                e=smax(e,t2-s.fa*cuff,.004)
                if rib or puff:e=smin(e,smax(limb(P,E_,Wr,[0,1],[.036*k,.031*k]),np.abs(t2-s.fa*(cuff-.01))-.018,.004),.004)
            d=smin(d,e,.034*k)-0
            ax=(s.fw((g*.10,0,.12))-s.S[i]);d=d-am*crease(P,s.S[i]+ax,s.S[i],s.E[i],.0048,.062,8,2*g+s.seed)
        hem=hb+(hf-hb)*sst(.05,-.07,q[:,1])+.003*np.sin(an*3+s.seed)
        if hasattr(s,'trf'):d=smin(d,s.trf(P)-.0095-puff*.5+3*np.maximum(-q[:,1]-LAP,0)+3*np.maximum(z-.09,0),.012)
        d=smax(d,(hem-z)*k,.005)
        if rib:d=smin(d,smax((s.tor(q)-loose*.75)*k,(np.abs(z-hem-.012)-.022)*k,.005),.010)
        nk=neck-.42*np.clip(-q[:,1],-.05,.12);d=d-(.0024*sst(.034,.029,np.hypot(q[:,0],q[:,1]-.014)-(.0590 if s.m else .0510)*(1.1 if s.kid else 1))*(z>.36)*k if c[:3] in('tee','jer','kni') else 0);d=smax(d,(z-nk)*k,.004);return smax(d,-np.maximum(np.hypot(q[:,0],q[:,1]-.014)-(.0590 if s.m else .0510)*(1.1 if s.kid else 1),nk-.012-z)*k,.003)
    p=[s.S[i] for i in(0,1)]+[s.S[i]+(s.E[i]-s.S[i])*min(sl,1) for i in(0,1)]+([s.W[i] for i in(0,1)] if sl>1 else [])+[s.fw((x*.13,y,z)) for x in(-1,1) for y in(-.14,.15) for z in(-.10,.25,.50)];lo,hi=np.min(p,0)-.075-puff*1.5,np.max(p,0)+.075+puff*1.5
    s.body=lambda P:body(s.rest(P))*k;s.topf=f;s.topmat=c
    def hemline(P,o=.0065):q=s.rest(P);return np.where(s.trf(P)>.004 if hasattr(s,'trf') else True,(q[:,2]-hb-(hf-hb)*sst(.05,-.07,q[:,1])-.003*np.sin(np.arctan2(q[:,0],-q[:,1])*3+s.seed))*k-o,.03).astype('f4')
    lapline=lambda P:(lambda q:np.where((q[:,2]<.10)&(s.trf(P)<.03) if hasattr(s,'trf') else np.zeros(len(P),bool),(q[:,1]+LAP-.007)*k,.03).astype('f4'))(s.rest(P))
    def armd(P):return np.stack([np.minimum(seg(P,s.S[i],s.E[i]),seg(P,s.E[i],s.W[i])) for i in(0,1)],1)
    def cuffline(P,o=.0055):
        D=armd(P);i=D.argmin(1);v=np.empty(len(P))
        for j in(0,1):
            a,b,L_=(s.S[j],s.E[j],sl*s.ua) if sl<=1 else (s.E[j],s.W[j],s.fa*cuff);v[i==j]=(L_-(P[i==j]-a)@un(b-a))-o
        return np.where(D.min(1)<.10*k,v,.05).astype('f4')
    def quilt(P):
        q=s.rest(P);ph=q[:,2]*math.pi/.066+.25*nz(q);D=armd(P);i=D.argmin(1);on=D.min(1)-rr[1]<s.tor(q)*k-loose*k-puff*.4
        for j in(0,1):
            m=on&(i==j)
            if m.any():Q=P[m];t2=(Q-s.E[j])@un(s.W[j]-s.E[j]);ph[m]=np.where(t2>0,t2+s.ua,(Q-s.S[j])@un(s.E[j]-s.S[j]))*math.pi/.066
        return ph
    def ridges(P):
        q=s.rest(P);z=q[:,2];an=np.arctan2(q[:,0],-q[:,1]);n=nz(q);am=folds;L=[(am*.0060*min((s.tc-s.tp)/18+.35,1.4)*sst(.02,-.05,q[:,1])*np.exp(-((z-.13)/.085)**2),z*88+1.7*np.sin(an*2)+1.1*n)];D=armd(P)
        for i,g in enumerate(SD):
            ax=(s.fw((g*.10,0,.12))-s.S[i]);a_,ph=crease(P,s.S[i]+ax,s.S[i],s.E[i],.0048,.062,8,2*g+s.seed,parts=True);L.append((am*a_*(D[:,i]<.12*k),ph))
            if sl>1:a_,ph=crease(P,s.S[i],s.E[i],s.W[i],.0075,.075,11,g,parts=True);L.append((am*a_*(D[:,i]<.08*k),ph))
        return strongest(len(P),L,.0036)
    band_=c[:3] in('tee','jer','kni')
    neckl=lambda o:(lambda P:(lambda q:np.where(q[:,2]>.36,(np.hypot(q[:,0],q[:,1]-.014)-(.0590 if s.m else .0510)*(1.1 if s.kid else 1)-o)*k,.05).astype('f4'))(s.rest(P)))
    pt=([(lapline,c,.040,2),(hemline,c,.045,2),(cuffline,c,.030,2)] if C.q==1 else [])+([(neckl(.030),c,.026,2)] if band_ else [])+([(neckl(.007),c,.030,2)] if not puff and C.q==1 else [])+[((lambda P,g=g:g(s.rest(P),P)),m,h,l) for g,m,h,l in paint];sdf(C,f,lo.astype('f4'),hi.astype('f4'),vox,tris,c,s.wtop,pt,eps=(.02,.008,.0036),maxpaint=4.,seam=quilt if puff>.0095 else ridges if lines and C.q==1 else None)
    if hasattr(s,'trT') and C.X is None:   # the trousers stay under the shirt
        for lv in(2,1):
            if s.trT[lv]>=len(C.T[lv]):continue
            P,F,M,N,w,a=C.T[lv][s.trT[lv]];q=s.rest(P.astype('f4'));P=P.copy()
            for _ in range(3):
                d=f(P.astype('f4')).astype(float);q=s.rest(P.astype('f4'));on=(d>-.012)&(d<.03)&(q[:,2]>hb+(hf-hb)*sst(.05,-.07,q[:,1])+.012)&(q[:,1]>-LAP+.012)&(q[:,2]<.16)
                if on.any():P[on]-=grad(f,P[on],.004)*np.clip(d[on]+.012,0,.024)[:,None]
            C.T[lv][s.trT[lv]]=(P,F,M,N,w,a)
def line(s,pts,r,m,n=(4,0,0),flat=.6,f=None,wf=None,frm=-1):
    """zips, cords, plackets: torso points (x, z) marched on to the front (frm=-1) or back of the top"""
    f=f or s.topf;o=[]
    for x,z in pts:
        p=s.fw((x,frm*.26,z));d=un(s.fw((x,0,z))-p)
        for _ in range(60):
            v=float(f(p[None].astype('f4'))[0]);p=p+d*float(np.clip(v,-.02,.02))*.8
            if abs(v)<2e-4:break
        o.append(p-d*r*.35)
    h=Hard(s.C);nrm_=un(s.fw((0,frm*.1,.3))-s.fw((0,0,.3)));P0=len(s.C.T[2]);h.tube(o,r,m,n,flat=(nrm_,flat),cap=True);h.done(0)
    for lv in(2,1,0):
        for i,q in enumerate(s.C.T[lv]):
            if len(q[1]) and lv==2 and i>=P0:s.C.T[2][i]=(*q[:4],(wf or s.wtop)(q[0].astype('f4')),q[5])
def lay(s,f,pts,dr,w,m,wf,lift=.0012):
    """a flat ribbon marched along dr on to the surface f"""
    P=np.array(pts,float);d=un(dr)
    for _ in range(60):P=P+d*np.clip(f(P.astype('f4')),-.02,.02).astype(float)[:,None]*.8
    N=grad(f,P,.006);t=np.gradient(P,axis=0);u=np.cross(t,N);u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);V=np.concatenate([P+u*w+N*lift,P-u*w+N*lift]);n=len(P);F=np.array([t_ for i in range(n-1) for t_ in((i,i+1,n+i+1),(i,n+i+1,n+i))]);x=V[F];N2=np.concatenate([N,N]);fl=(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])*N2[F].mean(1)).sum(1)<0;F[fl]=F[fl][:,[0,2,1]];s.C.hard=True;s.C.emit(2,V,F,np.full(len(F),m,object),N2,wf(V.astype('f4')));s.C.hard=False
def decal(s,m,z=.335,w=.055,h=.030,nx=5,nz=3):
    """a print on the chest"""
    x=np.linspace(-w,w,nx);zz=np.linspace(z-h,z+h,nz);P=np.array([s.fw((a,-.26,b)) for b in zz for a in x]);d=np.array([un(s.fw((a,0,b))-s.fw((a,-.26,b))) for b in zz for a in x])
    for _ in range(60):P=P+d*np.clip(s.topf(P.astype('f4')),-.02,.02).astype(float)[:,None]*.8
    P=P-d*.0048;N=grad(s.topf,P,.006);F=[t for i in range(nz-1) for j in range(nx-1) for t in((i*nx+j,i*nx+j+1,(i+1)*nx+j+1),(i*nx+j,(i+1)*nx+j+1,(i+1)*nx+j))];F=np.array(F);x=P[F];fl=(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])*N[F].mean(1)).sum(1)<0;F[fl]=F[fl][:,[0,2,1]];s.C.hard=True;s.C.emit(2,P,F,np.full(len(F),m,object),N,s.wtop(P.astype('f4')))
    q=[0,nx-1,nx*(nz-1),nx*nz-1];s.C.emit(1,P[q]-d[q]*.004,np.array([(0,1,3),(0,3,2)]) if not fl[0] else np.array([(0,3,1),(0,2,3)]),np.full(2,m,object),N[q],s.wtop(P[q].astype('f4')));s.C.hard=False
def over(s,reg,c,off=.006,tris=(260,90,0),paint=(),w=None,lo=None,hi=None):
    """something thin lying on the top: straps, vest; reg(q,P)<0 inside"""
    f=lambda P:(lambda b:smax(np.maximum(b-off,-(b+.010)),reg(s.rest(P),P),.0025))(s.topf(P));p=[s.fw((x*.21,y,z)) for x in(-1,1) for y in(-.17,.18) for z in(-.10,.25,.55)]
    sdf(s.C,f,(np.min(p,0) if lo is None else lo).astype('f4'),(np.max(p,0) if hi is None else hi).astype('f4'),.0042,tris,c,w or s.wtop,[((lambda P,g=g:g(s.rest(P),P)),m,h,l) for g,m,h,l in paint],eps=(.015,.007,.004),ao=.6,fix=True,keep=lambda c_:s.topf(c_)>-.0045)
Man.top=top;Man.decal=decal;Man.lay=lay;Man.over=over;Man.line=line
def hood(s,c,fur=None):
    k=s.k;HR=[(0,-.094,.478,.0125),(.034,-.086,.502,.0150),(.066,-.055,.528,.0165),(.083,-.008,.550,.0170),(.078,.042,.562,.0175),(.046,.080,.560,.019),(0,.094,.556,.020)];fc=1 if s.m else .93
    def f(P):
        q=s.rest(P);n=s.nz(q);an=np.arctan2(q[:,0],.58-q[:,2]);q=np.stack([np.abs(q[:,0])/fc,q[:,1],q[:,2]],1);d=None
        for a,b in zip(HR,HR[1:]):e=limb(q,A(*a[:3]),A(*b[:3]),[0,1],[a[3],b[3]]);d=e if d is None else smin(d,e,.012)
        for a,b in zip(HR[1:],HR[2:]):d=smin(d,limb(q,A(*a[:3])+A(.010,.004,-.026),A(*b[:3])+A(.012,.008,-.030),[0,1],[a[3],b[3]]),.018)
        p=smin(ell(q,(0,.112,.500),(.128,.036,.070),W.Rx(16)),ell(q,(0,.132,.440),(.092,.030,.072),W.Rx(8)),.04);d=smin(d,p,.040);return (d-.0044*sst(.05,.10,q[:,1])*fold(an*5+2.0*n)-.0020*fold(q[:,2]*60+an*4+2*n))*k
    p=[s.fw((x*.18,y,z)) for x in(-1,1) for y in(-.14,.20) for z in(.34,.62)];pt=[]
    if fur:pt=[((lambda P:(lambda q:np.minimum.reduce([seg(np.stack([np.abs(q[:,0]),q[:,1],q[:,2]],1),A(*a[:3]),A(*b[:3])) for a,b in zip(HR,HR[1:])])-.0235)(s.rest(P))),fur,None,1)]
    sdf(s.C,f,np.min(p,0).astype('f4'),np.max(p,0).astype('f4'),.0044,(700,210,14),c,one(s.b['ch']),pt,eps=(.015,.008,.005),hide=s.b['ch'])
def collar(s,c,open_=.03,h=.030):
    k=s.k;r=.060 if s.m else .052
    def f(P):q=s.rest(P);z=q[:,2]-.528-.12*(q[:,1]-.012);y=q[:,1]-.014;R=r+np.clip(-z,-.02,.03)*.75;d=np.hypot(q[:,0],y*.95)-R;g=np.maximum(np.abs(d)-.0040,np.maximum(z-.016,-z-.022-np.clip(-y-.02,0,.05)*.7));return np.maximum(g,.006+open_*20*np.clip(-z,0,.05)*.9-np.where(y<0,np.abs(q[:,0]),1))*k
    p=[s.fw((x*.13,y,z)) for x in(-1,1) for y in(-.14,.13) for z in(.42,.60)];sdf(s.C,f,np.min(p,0).astype('f4'),np.max(p,0).astype('f4'),.0034,(300,90,0),c,one(s.b['ch']),eps=(.012,.006,.003))
def scarf(s,c,c2=None):
    k=s.k;R0=[(math.sin(t)*.078,-math.cos(t)*.082+.012,.520+.030*(-math.cos(t)*-1)*.55+.010*math.sin(3*t)) for t in np.linspace(0,2*math.pi,13)[:-1]]
    def f(P):
        q=s.rest(P);d=None
        for i in range(12):
            e=limb(q,A(*R0[i]),A(*R0[(i+1)%12]),[0,1],[.030,.030]);d=e if d is None else smin(d,e,.012)
        d=smin(d,limb(q,A(.030,-.095,.50),A(.040,-.150,.36),[0,.5,1],[.026,.030,.034],flat=(A(0,1,0),1.9)),.02);an=np.arctan2(q[:,0],-(q[:,1]-.01));return (d-.0048*fold(q[:,2]*95+2.2*np.sin(an*2+1)+3*np.sin(an*3))-.002*s.nz(q))*k
    p=[s.fw((x*.15,y,z)) for x in(-1,1) for y in(-.20,.15) for z in(.32,.62)];sdf(s.C,f,np.min(p,0).astype('f4'),np.max(p,0).astype('f4'),.0042,(620,200,16),c,one(s.b['ch']),[((lambda P:(lambda q:np.where(q[:,2]<.47,np.abs((q[:,2]%.05)-.025)-.008,.05))(s.rest(P))),c2,None,1)] if c2 else [],eps=(.015,.008,.005))
Man.hood,Man.collar,Man.scarf=hood,collar,scarf
def arms(s,upto=0.,c=None,glove=0.,tris=(530,170,14),only=(0,1),flag=True,fing=None):
    """skin from the share `upto` of the arm (0 shoulder .. 1 elbow .. 2 wrist) with the hand; hands close round their grips"""
    C=s.C;H=s.H;K=(1.0 if s.m else .87)*(1.02 if s.kid else 1)*(.5+.5*s.bulk);m=c or s.skin
    for i in only:
        S_,E_,Wr=[p.astype('f4') for p in(s.S[i],s.E[i],s.W[i])];g=SD[i];v=un(s.W[i]-s.E[i])
        if s.gr[i] is not None:
            G,u,fw,up,kh=s.gr[i];kh=kh*(1+glove*8);dr=lambda t:fw*math.cos(math.radians(t))+up*math.sin(math.radians(t));sg=[];fi=fing or 0
            for j,(o,r_,l) in enumerate(((-.0300,.0086,1.),(-.0098,.0089,1.06),(.0104,.0085,1.02),(.0288,.0074,.90))):
                k0=[(96,.0345),(28,.0345),(-42,.0285),(-100,.0245)]
                if j<fi:p=[G+u*o*kh+dr(96)*.0345*kh,G+u*o*kh+(fw*.040+up*.022)*kh,G+u*(o-.002)*kh+(fw*.063+up*.012)*kh,G+u*(o-.003)*kh+(fw*.076+up*-.006)*kh]
                else:p=[G+u*(o*(1-.10*q))*kh+dr(t)*r1*l*kh for q,(t,r1) in enumerate(k0)]
                sg+=[(a.astype('f4'),b.astype('f4'),(r_-.0004*q)*kh+glove,(r_-.0004*q-.0006)*kh+glove) for q,(a,b) in enumerate(zip(p,p[1:]))]
            th=[G+(-fw*.040+up*.016-u*.022)*kh,G+(-fw*.018-up*.010-u*.044)*kh,G+(fw*.012-up*.0245-u*.040)*kh,G+(fw*.029-up*.012-u*.034)*kh];sg+=[(th[0].astype('f4'),th[1].astype('f4'),.0135*kh+glove,.0112*kh+glove),(th[1].astype('f4'),th[2].astype('f4'),.0108*kh+glove,.0098*kh+glove),(th[2].astype('f4'),th[3].astype('f4'),.0096*kh+glove,.0080*kh+glove)]
            mc=G+dr(100)*.0345*kh;W0=s.W[i];pd=un(mc-W0);pn=un(np.cross(u,pd));Rm=np.stack([u,pd,pn],1).astype('f4');pc=((W0+mc)/2+pd*.004).astype('f4');ph=float(np.linalg.norm(mc-W0))/2+.006
            def hf(P,sg=sg,Rm=Rm,pc=pc,ph=ph,kh=kh,W0=W0,mc=mc,u=u):
                d=rbox(P,pc,Rm,(.0395*kh+glove,ph,.0130*kh+glove),.0125*kh);d=smin(d,limb(P,W0.astype('f4'),(W0*.5+mc*.5).astype('f4'),[0,1],[.0245*kh+glove,.022*kh+glove]),.018)
                for a,b,r0,r1 in sg:d=smin(d,limb(P,a,b,[0,1],[r0,r1]),.0042)
                return d
            pts=[G+(fw*x+up*y+u*z)*kh for x in(-.05,.08) for y in(-.04,.05) for z in(-.06,.045)];tip=[p[1] for p in sg]
        else:
            hb=W.Pose();hb.hand=s.hand;hb.kid=int(s.kid);a=W.Pose();a.W=Wr;hd=s.hd[i] or {};a.f=un(hd.get('f',v)).astype('f4');n_=np.asarray(hd.get('n',(-g,.1,-.2)),float);a.n=un(n_-(n_@a.f)*a.f).astype('f4');a.t=un(np.cross(a.n,a.f)*g).astype('f4');a.grip=hd.get('grip','relax');hf0,q=W.Figure(hb,2).hand_f(a);hf=(lambda P,h=hf0:h(P)-glove);pts=[np.asarray(p,float) for p in q]
        r1=np.array([.029,.0275,.024,.0215])*H*K;r2=np.array([.0222,.0240,.0195,.0152])*H*K;mz=upto>1.;zz=S_ if not mz else E_
        def f(P):
            e=limb(P,E_,Wr,[0,.25,.6,1],r2+glove,flat=(un(np.cross(v,X_)).astype('f4'),1.0));t2=(P-E_)@v.astype('f4')
            if not mz:e=smin(limb(P,S_,E_,[0,.35,.75,1],r1),e,.018);u1=un(s.E[i]-s.S[i]).astype('f4');e=smax(e,upto*s.ua-(P-S_)@u1,.003)
            else:e=smax(e,(upto-1)*s.fa-t2,.003)
            return smin(e,hf(P),.016)
        a0=s.S[i]+(s.E[i]-s.S[i])*upto if not mz else s.E[i]+(s.W[i]-s.E[i])*(upto-1);pp=np.array(pts+[a0,s.W[i]]+([s.E[i]] if not mz else []));lo,hi=pp.min(0)-.05,pp.max(0)+.05
        def tone(P):h=(P-Wr)@v.astype('f4');return 1+(sst(.055,.11,h)*.5)[:,None]*np.array([.03,-.11,-.11]) if not c else np.ones((len(P),3))
        def wf(P):w=s.wt(P,legs=False);h=sst(-.055,-.012,(P-s.W[i])@v);w=w*(1-h)[:,None];w[:,s.b['hn'][i]]+=h;return w
        mm=m
        if not c and flag and C.flags:mm=m+'_a'
        tr=(tris[0],tris[1],0) if not mz else (int(tris[0]*.80),int(tris[1]*.62),0);k_=s.W[i]+(G-s.W[i])*1.1 if s.gr[i] is not None else s.W[i]+a.f*s.hand*.6;prox(C,([a0,s.E[i]] if not mz else [])+[s.W[i],k_],([.026*H*K,.021*H*K] if not mz else [])+[.016*H+glove,.024*H+glove],mm if not mz else m,wf,3);sdf(C,f,lo.astype('f4'),hi.astype('f4'),.0026,tr,mm,wf,[(lambda P:-.012-(P-Wr)@v.astype('f4'),m,None,1)] if mm!=m else [],tone=tone,qm=1.05,eps=(.012,.005,.0016),scene=.8)
Man.armskin=arms
for q in(0,1,2,3):mat(f'skin{q}_a',MT[f'skin{q}'][0],.5,0,1);mat(f'skin{q}_l',MT[f'skin{q}'][0],.5,0,2)
def trousers(s,c,to=1.93,fit=1.,seat=.012,hem=None,waist=.12,tris=(1750,480,50),paint=(),folds=1.6,puff=0,vox=.0050,tone=None):
    """to<=1 shorts (share of the thigh), 1..2 long; fields round the bent legs"""
    C=s.C;k=s.k;K=k*fit*(1 if s.m else .96)*(1.05 if s.kid else 1)*(.55+.45*s.bulk);nz=s.nz;h1=np.array([.090,.086,.072,.0625])*K+puff;h2=np.array([.0615,.0625,.0545,hem or .049])*K+puff;L1=s.th;L2=s.sh
    if to<=1:h1=h1+np.array([0,.002,.009,.013])*k
    def f(P):
        q=s.rest(P);n=nz(q);d=smax(s.tor(q)-seat,-.072-q[:,2],.03)
        for g in SD:d=smin(d,ell(q,(g*.055,.050,-.040),(.076,.070,.066)),.03)
        d=d*k;legs=[]
        for i,g in enumerate(SD):
            Hp,Kn,An=[p.astype('f4') for p in(s.hip[i],s.kn[i],s.ank[i])];u=un(s.kn[i]-s.hip[i]).astype('f4');v=un(s.ank[i]-s.kn[i]).astype('f4');t=(P-Hp)@u;t2=(P-Kn)@v;bk=un(-u+v*.0+1e-6);bk=un(bk-(bk@v)*v).astype('f4')
            e=limb(P,Hp,Kn,[0,.3,.72,1],h1)
            if to>1:
                l=limb(P,Kn,An,[0,.3,.7,1],h2,off=np.array([0,.006,.005,.0])*k,od=bk);l=l-folds*(.0060*np.exp(-((t2-L2*(to-1)+.055)/.050)**2)*fold(t2*105+2.6*np.sin(P@A(26,21,3)+g))+.0020*fold(t2*34+P@A(28,20,0)+n));e=smin(e,l,.022)
                e=e-folds*crease(P,s.hip[i],s.kn[i],s.ank[i],.0085,.095,10,g+s.seed)-folds*.0030*np.exp(-(length(P-Kn)/.10)**2)*fold(t*60+2*n)*sst(.02,-.03,(P-Kn)@bk)
                if puff:e=e-puff*.3*(np.abs(np.sin(np.where(t2>0,t2+L1,t)*math.pi/.075))**.6-.6)
                e=smax(e,t2-L2*(to-1),.004);e=smax(e,-np.maximum(limb(P,Kn,An,[0,.3,.7,1],h2-.008,off=np.array([0,.006,.005,.0])*k,od=bk),L2*(to-1)-.012-t2),.002)
            else:
                e=e-folds*.0040*fold(t*40+(P@A(g*20,17,5))+1.5*n)*sst(.03,.12,t);T=to*L1;e=smax(e,t-T,.004);e=smax(e,-np.maximum(limb(P,Hp,Kn,[0,.3,.72,1],h1-.010),T-.014-t),.003)
            fr=(s.fw((g*.075,-.03,.17))-s.hip[i]);e=e-folds*crease(P,s.hip[i]+fr,s.hip[i],s.kn[i],.0095,.105,9,g*2+1);legs.append(e)
        d=smin(d,legs[0],.030*k);d=smin(d,legs[1],.030*k);return smax(d,(q[:,2]-waist)*k,.004)
    def ridges(P):
        L=[];q=s.rest(P)
        for i,g in enumerate(SD):
            u=un(s.kn[i]-s.hip[i]);t=(P-s.hip[i])@u;v=un(s.ank[i]-s.kn[i]);t2=(P-s.kn[i])@v;own=np.minimum(seg(P,s.hip[i],s.kn[i]),seg(P,s.kn[i],s.ank[i]))<.12*k;a_,ph=crease(P,s.hip[i]+(s.fw((g*.075,-.03,.17))-s.hip[i]),s.hip[i],s.kn[i],.0095,.105,9,g*2+1,parts=True);L.append((folds*a_*own,ph))
            if to>1:a_,ph=crease(P,s.hip[i],s.kn[i],s.ank[i],.0085,.095,10,g+s.seed,parts=True);L.append((folds*a_*own,ph));L.append((folds*.0060*np.exp(-((t2-L2*(to-1)+.055)/.050)**2)*own*(t2>0),t2*105+2.6*np.sin(P@A(26,21,3)+g)))
        return strongest(len(P),L,.0044)
    def cuffline(P):
        D=np.stack([np.minimum(seg(P,s.hip[i],s.kn[i]),seg(P,s.kn[i],s.ank[i])) for i in(0,1)],1);i=D.argmin(1);v=np.empty(len(P))
        for j in(0,1):a,b,L_=(s.hip[j],s.kn[j],to*L1) if to<=1 else (s.kn[j],s.ank[j],L2*(to-1));v[i==j]=(L_-(P[i==j]-a)@un(b-a))-.0075
        return np.where(D.min(1)<.13*k,v,.05).astype('f4')
    p=[s.fw((x*.17,y,z)) for x in(-1,1) for y in(-.16,.18) for z in(-.12,waist)]+[q for q in s.kn]+([q for q in s.ank] if to>1 else []);lo,hi=np.min(p,0)-.10,np.max(p,0)+.10;s.trf=f;n0={lv:len(C.T[lv]) for lv in C.T}
    s.trT=n0;sdf(C,f,lo.astype('f4'),hi.astype('f4'),vox,tris,c,s.wt,([(cuffline,c,.040,2)] if s.C.q==1 else [])+[((lambda P,g=g:g(s,P)),m,h,l) for g,m,h,l in paint],seam=ridges if folds>1 and not puff and s.C.q==1 else None,maxpaint=2.5,keep=lambda c_:(lambda q:(q[:,2]<waist-.032)|(q[:,1]<-.145))(s.rest(c_)),eps=(.022,.009,.0040),tone=tone)
def legskin(s,frm=.55,sock=None,tris=(360,130,18),flag=True):
    """bare legs from the share frm of the thigh down; sock: share of the shank covered from below"""
    s.bare=1;C=s.C;H=s.H;K=(1 if s.m else .95)*(1.05 if s.kid else 1)*(.5+.5*s.bulk);m=s.skin+('_l' if flag and C.flags else '')
    for i,g in enumerate(SD):
        Hp,Kn,An=[p.astype('f4') for p in(s.hip[i],s.kn[i],s.ank[i])];u=un(s.kn[i]-s.hip[i]).astype('f4');v=un(s.ank[i]-s.kn[i]).astype('f4');bk=un(-u+1e-6);bk=un(bk-(bk@v)*v).astype('f4');fd=un(-(-u+v)).astype('f4')
        def f(P):
            d=limb(P,Hp,Kn,[0,.4,.85,1],np.array([.050,.045,.0345,.0320])*H*K);e=limb(P,Kn,An,[0,.12,.32,.6,.88,1],np.array([.0305,.0305,.0340,.0270,.0200,.0215])*H*K,off=np.array([0,.002,.009,.004,0,0])*H,od=bk);d=smin(d,e,.02);d=smin(d,ell(P,Kn-bk*.010*H-v*.004,(.0215*H*K,.0215*H*K,.025*H*K)),.02)
            for sd in(1,-1):d=smin(d,ell(P,An+A(sd*.016*H,0,.004),(.013*H,.017*H,.017*H)),.012)
            return np.maximum(d,frm*s.th-(P-Hp)@u)
        a0=s.hip[i]+(s.kn[i]-s.hip[i])*frm;pp=np.array([a0,s.kn[i],s.ank[i]]);pt=[(lambda P:(1-sock)*s.sh-(P-Kn)@v,'sock',None,1)] if sock else []
        sdf(C,f,(pp.min(0)-.075).astype('f4'),(pp.max(0)+.075).astype('f4'),.0044,tris,m,s.wt,pt,eps=(.018,.008,.004),tone=lambda P:1+np.exp(-(length(P-Kn+bk*.02)/.045)**2)[:,None]*np.array([.0,-.10,-.10]))
def shoes(s,c='shoew',so='sole',kind='sneaker',c3=None,tris=(390,100,12),lace='lace'):
    C=s.C;F=s.foot;hw=.0365*F/.27+.0035;an=s.an
    for i,g in enumerate(SD):
        R=s.Rf[i].astype('f4');Ak=s.ank[i].astype('f4')
        def loc(P):q=(P-Ak)@R;q[:,2]+=an;q[:,0]*=g;return q      # outer side +x
        def f(P):
            x=loc(P);d=ell(x,(.000,-.015*F,.030),(hw*.86,.235*F,.050));d=smin(d,ell(x,(-.004,-.47*F,.022),(hw*1.12,.275*F,.036)),.03);d=smin(d,ell(x,(-.006,-.22*F,.036),(hw*.90,.27*F,.047)),.03);hi=an+(.012 if kind!='boot' else .085)
            d=smin(d,limb(x,A(0,-.01,.030),A(0,.004,hi+.006),[0,1],[hw*.95,hw*(.93 if kind!='boot' else 1.08)]),.025);d=smax(d,x[:,2]-hi-.12*x[:,1]*(kind!='boot'),.004);d=smax(d,-np.maximum(np.hypot(x[:,0],x[:,1]-.004)-hw*.78,hi-.010-x[:,2]),.003)
            sh=.026 if kind!='leather' else .015;so_=smax(smax(np.minimum(ell(x,(.0,-.015*F,.012),(hw*1.0,.262*F,.06)),np.minimum(ell(x,(-.004,-.47*F,.012),(hw*1.20,.292*F,.06)),ell(x,(-.004,-.25*F,.012),(hw*1.0,.30*F,.06)))),x[:,2]-sh-.10*np.clip(-x[:,1]-.6*F,0,.05),.004),-x[:,2],.003)
            if kind=='sneaker':d=smin(d,limb(x,A(0,.0,an+.004),A(0,-.055,an-.012),[0,1],[.020,.017],flat=(A(1,0,0),.8)),.006)
            return smin(smax(d,.004-x[:,2],.003),so_,.003)
        pt=[(lambda P:loc(P)[:,2]-(.0245 if kind!='leather' else .0135)-.10*np.clip(-loc(P)[:,1]-.6*F,0,.05),so,None,0)]
        if kind=='sneaker':
            pt+=[(lambda P:(lambda q:np.abs(q[:,2]-.0258-.10*np.clip(-q[:,1]-.6*F,0,.05))-.0016)(loc(P)),'welt',None,2)] if s.C.q==1 else []
            if c3:pt+=[(lambda P:(lambda q:np.maximum(-(q[:,1]-.145*F),.030-q[:,2]))(loc(P)),c3,None,1)]
        T=[s.ank[i],s.ank[i]+s.Rf[i]@D3(0,-.72*F,-an+.03),s.ank[i]+s.Rf[i]@D3(0,.24*F,-an),s.ank[i]+s.Rf[i]@D3(0,0,.05 if kind!='boot' else .10)];
        def wf(P,i=i):
            w=one(s.b['ft'][i])(P)
            if s.toe:q=loc(P);k=sst(-.018,.018,-.46*F-q[:,1])*(q[:,2]<.060);w[:,s.b['ft'][i]]=1-k;w[:,s.toe[i]]=k
            return w
        sdf(C,f,(np.min(T,0)-.05).astype('f4'),(np.max(T,0)+.05).astype('f4'),.0034,tris,c,wf,pt,eps=(.012,.005,.0024),maxpaint=1.8)
        if hasattr(s,'trf') and not getattr(s,'bare',0) and kind!='boot':
            h=Hard(C,bone=s.b['sh'][i]);v=un(s.kn[i]-s.ank[i]);h.tube([s.ank[i]-v*.012,s.ank[i]+v*.05,s.ank[i]+v*.13],[.0245*s.H/1.7,.0255*s.H/1.7,.030*s.H/1.7],'sock',(8,5,0));h.done()
        if kind=='sneaker':
            h=Hard(C,bone=s.b['ft'][i])
            for y in(-.052,-.068,-.084,-.100):
                p=[]
                for x in(-.019,-.007,.007,.019):
                    q=s.ank[i]+s.Rf[i]@D3(x*g,y-(.004 if x>0 else 0),.12-an)
                    for _ in range(30):q=q-s.Rf[i][:,2]*float(np.clip(f(q[None].astype('f4'))[0],-.02,.02))*.7
                    p.append(q+s.Rf[i][:,2]*.0008)
                ud=s.Rf[i]@D3(0,.0026,0);up=s.Rf[i][:,2]*.0012;h.add(2,[q_+up+e*ud for q_ in p for e in(-1,1)],[t for j in range(len(p)-1) for t in(((2*j,2*j+1,2*j+3),(2*j,2*j+3,2*j+2)) if g<0 else ((2*j,2*j+3,2*j+1),(2*j,2*j+2,2*j+3)))],lace,None,179)
            h.done()
def skirt(s,c,hem=.45,flare=1.,tris=(900,280,30)):
    """a skirt over closed legs that do not pedal; hem: share of the shank"""
    k=s.k
    def f(P):
        q=s.rest(P);d=smax(s.tor(q)-.016,-.08-q[:,2],.03)*k;n=s.nz(q);M=[((s.hip[0]+s.hip[1])/2).astype('f4'),((s.kn[0]+s.kn[1])/2).astype('f4'),((s.ank[0]+s.ank[1])/2).astype('f4')];v=un(M[2]-M[1]).astype('f4');u=un(M[1]-M[0]).astype('f4')
        for i in(0,1):
            Hp,Kn,An=[p.astype('f4') for p in(s.hip[i],s.kn[i],s.ank[i])];d=smin(d,smin(limb(P,Hp,Kn,[0,.5,1],np.array([.100,.092,.080])*k),limb(P,Kn,An,[0,.4,1],np.array([.080,.092,.120])*k*flare),.05),.10)
        t2=(P-M[1])@v;t=(P-M[0])@u;an=np.arctan2(P[:,0]-M[1][0],(P-M[1])@u);w=sst(-.02,.10,t2);d=d-(.008*w*fold(an*7+1.4*n)+.004*(1-w)*fold(t*42+P[:,0]*16+2*n));d=smax(d,t2-hem*s.sh,.004);d=smax(d,-np.maximum(d+.012,hem*s.sh-.016-t2),.003);return smax(d,(q[:,2]-.12)*k,.004)
    p=[s.fw((x*.18,y,z)) for x in(-1,1) for y in(-.16,.18) for z in(-.12,.12)]+list(s.kn)+list(s.ank);sdf(s.C,f,(np.min(p,0)-.14).astype('f4'),(np.max(p,0)+.14).astype('f4'),.0056,tris,c,s.wt,eps=(.022,.012,.007))
Man.trousers,Man.legskin,Man.shoes,Man.skirt=trousers,legskin,shoes,skirt
def backpack(s,c='bag',c2='plas',w=.145,h=.205,d=.068,z=.285,tris=(640,190,18),c3=None):
    k=s.k;y0=.100+(.0 if s.m else -.010);ch=one(s.b['ch'])
    def f(P):
        q=s.rest(P);x=np.abs(q[:,0]);bul=.012*np.sin(np.clip((q[:,2]-z+h)/(2*h),0,1)*math.pi);d0=rbox(q,A(0,y0+d-.020,z),np.eye(3,dtype='f4'),(w,d+.024,h),.055)-bul*.6;p=rbox(q,A(0,y0+2*d+.010,z-.075),np.eye(3,dtype='f4'),(w*.80,.026,h*.52),.024);d0=smin(d0,p,.010)
        for g in SD:d0=smin(d0,rbox(q,A(g*(w+.008),y0+d*1.0,z-.115),np.eye(3,dtype='f4'),(.018,.042,.080),.016),.008)
        d0=smin(d0,limb(q,A(-.030,y0+.012,z+h-.004),A(.0,y0+.010,z+h+.026),[0,1],[.007,.007]),.004);d0=smin(d0,limb(q,A(.030,y0+.012,z+h-.004),A(.0,y0+.010,z+h+.026),[0,1],[.007,.007]),.004);return (d0-.0016*s.nz(q*1.6))*k
    pt=[]
    if c3:pt.append((lambda P:(lambda q:np.where(q[:,1]>y0+1.7*d,np.maximum(np.abs(q[:,2]-z+.075)-.016,np.abs(q[:,0])-.034),.05))(s.rest(P)),c3,.010,1))
    p=[s.fw((x*(w+.04),y,z_)) for x in(-1,1) for y in(y0-.02,y0+2*d+.05) for z_ in(z-h-.02,z+h+.05)];sdf(s.C,f,np.min(p,0).astype('f4'),np.max(p,0).astype('f4'),.0048,tris,c,ch,pt,eps=(.018,.009,.005),hide=s.b['ch'],maxpaint=2.2,keep=lambda c_:s.topf(c_)>-.003)
    bk=-un(s.fw((0,y0+2*d+.2,z))-s.fw((0,y0,z)));W_=w*.86;lay_=lambda L:s.lay(f,[s.fw((x,y0+2*d+.12,zz)) for x,zz in L],bk,.0036,c2,ch)
    lay_([(-W_,z-h*.05),(-W_*.99,z+h*.35),(-W_*.90,z+h*.62),(-W_*.62,z+h*.80),(0,z+h*.86),(W_*.62,z+h*.80),(W_*.90,z+h*.62),(W_*.99,z+h*.35),(W_,z-h*.05)]);lay_([(x*w*.74,z+.012+.010*(1-x*x)) for x in np.linspace(-1,1,6)])
    if s.C.q==1:lay_([(x*w*.5,z+h*.38) for x in(-1,-.3,.3,1)])
    st=lambda q,P:np.maximum(np.abs(np.abs(q[:,0])-(.098+.08*np.clip(.36-q[:,2],0,.2)+.0*q[:,1]))-.019,np.maximum(z-.105-q[:,2],q[:,1]-.10+np.maximum(.20-q[:,2],0)*(q[:,1]>.02)));s.over(st,c2,.0105,(230,72,0),w=ch)
def sling(s,c='bag',c2='plas',side=1,x=.0,front=False):
    """cross-body bag with its strap"""
    k=s.k;ch=one(s.b['ch']);y=.150 if not front else -.150;zb=.16
    f=lambda P:(lambda q:smin(rbox(q,A(side*-.05,y,zb),W.Ry(side*-18).astype('f4'),(.115,.034,.075),.026),rbox(q,A(side*-.05,y+.030*(1 if y>0 else -1),zb-.014),W.Ry(side*-18).astype('f4'),(.085,.012,.045),.011),.006)*k)(s.rest(P));p=[s.fw((x_*.24,y+dy,z)) for x_ in(-1,1) for dy in(-.07,.07) for z in(.02,.30)];sdf(s.C,f,np.min(p,0).astype('f4'),np.max(p,0).astype('f4'),.0044,(320,110,10),c,ch,[(lambda P:np.where(s.rest(P)[:,1]*(1 if y>0 else -1)>.12,np.abs(((s.rest(P)-A(side*-.05,0,zb+.045))@W.Ry(side*-18).astype('f4'))[:,2])-.004,.05),c2,.012,2)],eps=(.015,.008,.004))
    n=un([.62*side,0,-.78]);a=s.fw((side*.10,0,.48));st=lambda q,P:np.maximum(np.abs((q-A(side*.105,0,.475))@un([side*.90,0,-.44]).astype('f4'))-.0125,.10-q[:,2]);s.over(st,c2,.0065,(260,90,0),w=s.wtop)
Man.backpack,Man.sling=backpack,sling
# ------------------------------------------------------------------ bicycles.  Bones: 0 frame, 14 cranks, 15 front wheel, 16 rear wheel, 8/9 the feet carry their pedals
for n,h in dict(blk='1c1d20',navy='22345c',blue='2a6fa8',sky='6db9de',turq='58c0b8',red='b3262e',pink='db8fa6',purple='5a3a78',cream='e3d9bc',wht='e4e6e6',orange='db7a22',sy='f2b90f',st='2fc1ae',sb='2f9be0',grey='7e848a',mint='a9d6c4',lime='a6c83a').items():mat('f_'+n,h,.26,.08)
mat('welt','8d9094',.7);mat('l8','eef0ec',.08,0,8);mat('l9','a01218',.15,0,9)
KD=dict(lady=dict(R=.33,tr=.019,wb=1.08,cs=.46,zb=.285,cr=.165,st=70,ha=68,bar='swept',bl=.655,turns=2),old=dict(R=.348,tr=.019,wb=1.14,cs=.47,zb=.290,cr=.165,st=68,ha=67,bar='swept',bl=.660,turns=2),mtb=dict(R=.340,tr=.027,wb=1.09,cs=.44,zb=.300,cr=.172,st=73,ha=68,bar='flat',bl=.615,turns=2),
  road=dict(R=.337,tr=.0130,wb=.99,cs=.415,zb=.270,cr=.172,st=73,ha=73,bar='drop',bl=.590,turns=2),fold=dict(R=.245,tr=.021,wb=1.02,cs=.41,zb=.290,cr=.165,st=72,ha=72,bar='flat',bl=.770,turns=3),share=dict(R=.318,tr=.021,wb=1.06,cs=.45,zb=.280,cr=.160,st=70,ha=69,bar='mild',bl=.680,turns=2),small=dict(R=.30,tr=.019,wb=1.02,cs=.43,zb=.270,cr=.160,st=69,ha=68,bar='swept',bl=.70,turns=2))
BARS=dict(swept=[(0,0,0),(.06,-.02,.005),(.14,-.02,.03),(.21,.01,.045),(.265,.06,.045),(.300,.120,.036)],mild=[(0,0,0),(.07,-.012,.010),(.16,-.005,.04),(.235,.025,.05),(.305,.075,.046)],flat=[(0,0,0),(.10,0,0),(.20,.008,.010),(.300,.022,.012)],drop=[(0,0,0),(.10,0,0),(.185,-.004,0),(.212,-.050,-.004),(.216,-.092,-.030),(.216,-.092,-.075),(.216,-.050,-.112),(.216,.040,-.124)])
class Bike:
    def __init__(s,kind,**o):
        k=KD[kind];s.kind=kind;s.__dict__.update(k);s.o=o;s.ry=.50*(.96 if kind in('fold','road','small') else 1);s.fy=s.ry-s.wb;s.bb=D3(0,s.ry-math.sqrt(s.cs**2-(s.R-s.zb)**2),s.zb);h=math.radians(s.ha);s.ax=D3(0,math.cos(h),math.sin(h));s.a0=D3(0,s.fy+.045*math.sin(h),s.R-.045*math.cos(h));s.sd=D3(0,math.cos(math.radians(s.st)),math.sin(math.radians(s.st)))
        s.stem=s.at(s.bl)+D3(0,dict(mtb=-.075,road=-.095,fold=-.02).get(kind,0),dict(road=.0).get(kind,0));B=np.array(BARS[s.bar]);s.barp=B;i=dict(drop=(3,4)).get(s.bar)
        e,d=B[-1],B[-2]
        if s.bar=='drop':s.grips=[(s.stem+D3(g*.214,-.075,.012),D3(g*1,.12,.0),D3(0,-1,-.10)) for g in SD]
        else:u=un(e-d);c=e-u*.052;s.grips=[(s.stem+D3(g*c[0],c[1],c[2]),D3(g*u[0],u[1],u[2]),None) for g in SD]
        s.mpc=s.turns*2*math.pi*s.R
    at=lambda s,l:s.a0+s.ax*l
    def ped(s,th,g):
        """pedal spindle at crank angle th (0 up, 90 forward) on side g"""
        return s.bb+D3(g*s.px,-math.sin(math.radians(th))*s.cr,math.cos(math.radians(th))*s.cr)
    px=.112
    def fit(s,H,ext=.90,sex='m'):
        """saddle for the rider: his leg at the bottom of the stroke"""
        th,sh=H*.240,H*.243;an=foot_ankle(s,H,sex,180,1);L=ext*(th+sh)
        for l in np.arange(.30,.95,.002):
            top_=s.bb+s.sd*l;O=top_+D3(0,.012,.093*H/1.72)
            if np.linalg.norm(O[1:]-an[1:])>=L:break
        s.sad=top_;return O
def pitch(th):return 9+8*math.cos(math.radians(th-215))
def foot_ankle(b,H,sex,th,g):
    F=(.157 if sex=='m' else .152)*H+.018;an=H*.043+.012;p=pitch(th);return b.ped(th,g)+rx(p)@D3(0,.40*F,an+.013)
def wheel(h,s,rear,bone,spokes=28):
    R,tr=s.R,s.tr;c=D3(0,s.ry if rear else s.fy,R);o=s.o;r1=R-2*tr;k=s.kind;ty=o.get('tyre','tyre');rim=o.get('rim','alu')
    T=[(tr*math.cos(a),R-tr+tr*math.sin(a)) for a in np.arange(6)*math.pi/3+math.pi/6];h.turn(c,T,(27,0,0),ty,bone,ang=70);h.turn(c,[(tr,R-tr),(0,R),(-tr,R-tr),(0,r1)],(0,18,0),ty,bone,ang=80,lvs=(1,));h.turn(c,[(tr,R-.034),(0,R),(-tr,R-.034)],(0,0,6),ty,bone,ang=80,lvs=(0,))
    if k=='mtb':
        for i in range(36):a=i*2*math.pi/36;q=D3(0,math.cos(a),math.sin(a));h.knob(c+q*(R-.0075)+D3((.0105 if i%2 else -.0105),0,0),(.0085,.0125,.0074),ty,np.stack([X_,np.cross(q,X_),q],1),bone)
    w=min(tr*.82,.0135);h.turn(c,[(w,r1+.009),(w*.95,r1-.013),(-w*.95,r1-.013),(-w,r1+.009)][::-1],(27,9,0),rim,bone,closed=False,ang=40,raw=True)
    if o.get('mag'):
        for i in range(5):
            for d in(-.13,.13):a=2*math.pi*i/5;q=lambda r,e:c+D3(0,r*math.cos(a+e),r*math.sin(a+e));h.tube([q(.02,d*2),q(r1-.008,d*.35)],[.015,.009],rim,(5,3,0),bone,flat=(X_,.62))
    else:
        for i in range(spokes):
            a=2*math.pi*i/spokes;g=1 if i%2 else -1;q=a+(.34 if i%4<2 else -.34);h.tube([c+D3(.027*g,.018*math.cos(q),.018*math.sin(q)),c+D3(.003*g,(r1-.010)*math.cos(a),(r1-.010)*math.sin(a))],.0012,'alu',(3,0,0),bone)
        for i in range(9):a=2*math.pi*i/9;u=D3(0,math.cos(a),math.sin(a));v=D3(0,-u[2],u[1])*.0022;h.quad([c+u*.012-v,c+u*(r1)-v,c+u*(r1)+v,c+u*.012+v],'alu',bone,(1,))
    h.turn(c,[(.046,.008),(.030,.012),(.028,.023),(-.028,.023),(-.030,.012),(-.046,.008)],(7,0,0),'alu',bone,closed=False,ang=40);h.turn(c,[(.04,.0002),(.04,.016),(-.04,.016),(-.04,.0002)],(0,4,0),'alu',bone,closed=False)
    if o.get('disc'):h.turn(c+D3(.036,0,0),[(.001,.05),(.001,.085),(-.001,.085),(-.001,.05)],(24,0,0),'chrome',bone)
def saddle(h,s,m='sadd',wide=1.):
    p=s.sad;S_=[(-.150,.010,-.004),(-.142,.019,.002),(-.09,.023,.003),(-.03,.030,.002),(.03,.056,.004),(.075,.079,.009),(.108,.074,.011),(.124,.036,.004)]
    for lv,k in((2,12),(1,6),(0,4)):
        S2=S_ if lv==2 else [S_[i] for i in((0,3,5,7) if lv else (1,6))];V_=[];n=len(S2)
        for y,w,z in S2:
            for j in range(k):t=2*math.pi*(j+.5)/k;V_.append((w*wide*math.cos(t),p[1]+y+.018,p[2]+z-.024+(.022 if math.sin(t)>0 else .036)*math.sin(t)))
        F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)];F=[t for a,b,c,d in F for t in((a,c,b),(a,d,c))]+[(0,j,j+1) for j in range(1,k-1)]+[((n-1)*k,(n-1)*k+j+1,(n-1)*k+j) for j in range(1,k-1)];h.add(lv,V_,F,m,0,80)
    for g in SD:h.tube([p+D3(.020*g,-.115,-.030),p+D3(.022*g,0,-.052),p+D3(.045*g,.115,-.028)],.0035,'steel',(4,0,0))
    if s.o.get('springs'):
        for g in SD:h.tube([p+D3(g*.045+.014*math.cos(a),.108+.014*math.sin(a),-.082+a*.0024) for a in np.linspace(0,18,36)],.0026,'chrome',(3,0,0))
def bicycle(C,s,B=None,basket=None,rack=True,guard='guard',stand=True,lamps=True,bag=None,seatpad=None,twin=False,spokes=24,chaincase=None,bell=True,lock=None):
    """emits the machine; s: fitted Bike"""
    B=B or dict(fr=0,cr=14,f=15,r=16,p=(8,9));h=Hard(C,s.off if hasattr(s,'off') else (0,0,0),B['fr']);o=s.o;k=s.kind;fr=o.get('fr','f_blk');f2=o.get('f2',fr);R=s.R;fc,rc=D3(0,s.fy,R),D3(0,s.ry,R);at,bb=s.at,s.bb;sg=(7,4,3);X=lambda x:D3(x,0,0);wheel(h,s,1,B['r'],spokes);wheel(h,s,0,B['f'],spokes);bt=o.get('bt','steel');hub=o.get('hw','alu')
    top_=s.sad-s.sd*.055;L=np.linalg.norm(top_-bb);hb,ht=dict(mtb=(.40,.505),road=(.375,.50),fold=(.33,.46),share=(.36,.50),old=(.375,.525),small=(.33,.50)).get(k,(.375,.515))
    st=lambda l:bb+s.sd*l;w=dict(mtb=(.024,.0205,.018),road=(.022,.0165,.0165),fold=(.034,.0,.019),share=(.036,.0,.022)).get(k,(.0165,.0145,.0155))
    h.tube([at(hb),at(ht)],.0205 if k!='mtb' else .025,fr,(10,5,0))
    if k in('lady','small'):
        h.tube(catm([at(hb+.015),D3(0,s.fy+.30,.55),D3(0,s.bb[1]-.17,.375),bb],3),w[0],fr,sg);h.tube(catm([at(hb+.090),D3(0,s.fy+.33,.640),D3(0,s.bb[1]-.10,.470),st(.155)],3),w[1],fr,(7,3,0));tl=.46
    elif k=='share':
        h.tube(catm([at(hb+.05),D3(0,s.fy+.28,.60),D3(0,s.bb[1]-.20,.390),bb+D3(0,-.02,.01)],5),[.036]*15+[.040],fr,(10,6,3),flat=(X_,.80));tl=.42;h.turn(bb,[(.045,.0002),(.045,.052),(-.045,.052),(-.045,.0002)],(16,8,0),fr,closed=False)
    elif k=='fold':
        h.tube(catm([at(hb+.05),D3(0,s.fy+.34,.475),D3(0,s.bb[1]-.09,.400),st(.09)],4),w[0],fr,(10,6,3),flat=(X_,.72));h.box((0,s.bb[1]-.20,.443),(.031,.020,.043),'plas',rx(8),lvs=(2,1));tl=.30;h.tube([st(.03),bb],.026,fr,(8,4,0))
    else:
        tl={'mtb':min(L-.10,.40),'road':min(L-.09,.49)}.get(k,min(L-.05,.52));h.tube([at(hb+.02),bb],w[0],fr,sg);h.tube([at(ht-.025),st(tl-.01)],w[1],fr,sg)
    h.tube([bb-s.sd*.0,st(max(tl,.30 if k!='fold' else .25))],w[2],fr,sg);h.tube([st(max(tl,.25)-.01),top_],.0135 if k not in('fold','share') else .017,hub,(8,4,3));h.tube([st(max(tl,.25)-.024),st(max(tl,.25)+.004)],w[2]+.004,'plas',(8,0,0));h.turn(bb,[(.036,.0002),(.036,.020),(-.036,.020),(-.036,.0002)],(12,0,0),fr,closed=False)
    xa=.056
    for g in SD:
        h.tube([bb+D3(.022*g,.02,0),bb+D3(.036*g,.15,(R-s.zb)*.30),rc+D3(xa*g,0,0)],[.0105,.0100,.0085],fr,(6,3,0) if g>0 else (6,3,3));h.tube([st(min(tl,.46)-.02)+X(.015*g),rc+D3(xa*g,-.12,.19) if k!='fold' else rc+D3(xa*g,-.06,.12),rc+D3(xa*g,0,.004)],.0078 if k!='mtb' else .010,fr,(6,3,0));h.turn(rc+X(xa*g),[(.010*g,.0002),(.010*g,.011),(-.004*g,.011),(-.004*g,.0002)][::g],(6,0,0),'steel',closed=False)
        # fork
        cr=at(hb-.012)
        if k=='mtb':h.tube([cr+X(.066*g)+s.ax*.055,cr+X(.066*g)-s.ax*.12],.0155,'chrome',(8,4,0));h.tube([cr+X(.066*g)-s.ax*.10,fc+X(.066*g)+s.ax*.05,fc+X(.064*g)],[.022,.021,.012],f2,(8,5,3))
        else:h.tube(catm([cr+X(.036*g),cr+X(.050*g)-s.ax*.10,fc+D3(.055*g,.030,.10),fc+X(.056*g)],2),[.0145,.0145,.0140,.0130,.0115,.010,.0085] if k!='share' else .016,f2,(6,3,0) if g>0 else (6,3,3))
        h.turn(fc+X(.058*g),[(.010*g,.0002),(.010*g,.011),(-.004*g,.011),(-.004*g,.0002)][::g],(6,0,0),'steel',closed=False)
    h.tube([at(hb-.012)-X(.070 if k=='mtb' else .044),at(hb-.012)+X(.070 if k=='mtb' else .044)],.016 if k!='mtb' else .021,f2,(8,4,0),cap=True)
    # stem, bars, grips, brakes, cables
    p1=at(s.bl)
    h.tube([at(ht-.01),at(ht+.012)],.024,'steel',(10,0,0))
    if k=='fold':h.tube([at(ht),p1],[.022,.017],hub,(8,5,3));h.box(at(ht+.03),(.026,.030,.022),'plas',lvs=(2,))
    else:h.tube([at(ht),p1] if k in('lady','share','old','small') else [at(ht),p1,s.stem],.0125 if k not in('mtb','road') else .0165,hub if k not in('mtb','road') else 'plas',(8,4,3))
    P=np.array(s.barp);full=np.concatenate([[(-x,y,z) for x,y,z in P[:0:-1]],P])+s.stem;h.tube(catm(full,2) if s.bar!='flat' else full,.0112 if s.bar!='drop' else .0125,hub if s.bar in('swept','mild') else 'plas',(6,3,3));gm=o.get('grip','plas')
    if s.bar!='drop':
        for (G,u,_),g in zip(s.grips,SD):
            h.tube([G-u*.060,G-u*.054,G+u*.054,G+u*.060],[.0145,.0168,.0168,.0145],gm,(8,4,0),cap=True);f_=un(D3(0,-1,-.25)-u*(D3(0,-1,-.25)@u));q=G-u*.080;h.tube([q,q+f_*.028,q+f_*.046+u*.02],[.010,.009,.006],'plas',(6,0,0));h.tube(catm([q+f_*.040,G-u*.03+f_*.060+D3(0,0,-.006),G+u*.030+f_*.058+D3(0,0,-.012)],2),[.0055,.0062,.0062,.0058,.0050],'alu' if k!='share' else 'plas',(5,3,0),flat=(D3(0,0,1),.7))
            h.tube(catm([q+f_*.03,q+D3(-g*.05,-.07,-.03),at(hb+.02)+D3(g*.035,-.075,.03),(at(hb-.05)+D3(g*.03,-.035,0)) if g>0 else at(hb-.03)+D3(-.026,.02,0)],2),.0023,'plas',(3,0,0))
    else:
        for g in SD:c=s.stem+D3(g*.214,-.088,.006);h.tube([c+D3(0,.045,-.003),c+D3(0,.0,.004),c+D3(0,-.038,.018),c+D3(0,-.050,.040)],[.0150,.0165,.0165,.0110],'plas',(8,4,0),cap=True);h.tube(catm([c+D3(0,-.036,.006),c+D3(g*.004,-.060,-.045),c+D3(g*.006,-.046,-.105)],3),.0062,'alu',(5,3,0));h.tube(catm([c+D3(0,-.03,.0),c+D3(-g*.06,-.06,-.03),at(hb+.06)+D3(0,-.05,0),at(hb-.02)+D3(0,-.02,0)],3),.0023,'plas',(3,0,0))
    if bell and s.bar!='drop':c=s.stem+D3(-.115 if k!='share' else -.13,-.014,.050);h.turn(c,[(-.012,.0002),(-.012,.010),(-.004,.010),(.004,.022),(.013,.012),(.015,.0002)],(8,0,0),'chrome',ax=(0,-.2,1),closed=False)
    # guards
    if guard:
        gw=max(s.tr*1.45,.026)
        for c,a0,a1,bn in((rc,-14,172,0),(fc,-22 if k!='share' else 5,150,0)):r0=R+.010;h.turn(c,[(gw,r0-.006),(gw*.55,r0+.009),(-gw*.55,r0+.009),(-gw,r0-.006)],(17,7,0),guard,bn,a0=a0,a1=a1,ang=60,lvs=(2,));h.turn(c,[(gw,r0-.002),(0,r0+.008),(-gw,r0-.002),(0,r0-.001)],(0,6,0),guard,bn,a0=a0,a1=a1,ang=70,lvs=(1,))
        for g in SD:h.tube([rc+X(.058*g),rc+D3(.026*g,.235*(R+.009)/.352,.262*(R+.009)/.352)],.0020,'alu',(3,0,0));h.tube([fc+X(.058*g),fc+D3(.026*g,.30*(R+.009)/.3377,.155*(R+.009)/.3377)],.0020,'alu',(3,0,0))
    # reflector and lamps
    a=math.radians(17);rp=rc+D3(0,math.cos(a),math.sin(a))*(R+.020);n=D3(0,1,.15);lp=rp if guard else s.sad-s.sd*.135+D3(0,.034,0)
    h.turn(lp,[(-.010,.0002),(-.010,.021),(.008,.021)],(10,5,0),'plas',ax=n,closed=False);h.turn(lp,[(.008,.021),(.014,.0002)],(10,5,3),'l9',ax=n,closed=False)
    fl=(at(hb+.07)+D3(0,-.075,.0)) if not basket else fc+D3(.0,-.010,R+.055);fl=s.stem+D3(.055,-.045,.008) if k in('mtb','road') else fl;h.turn(fl,[(-.040,.0002),(-.036,.018),(.004,.026)],(10,5,0),'chrome' if k in('old','lady') else 'plas',ax=(0,-1,-.12),closed=False);h.turn(fl,[(.004,.026),(.013,.0002)],(10,5,3),'l8',ax=(0,-1,-.12),closed=False);h.tube([fl+D3(0,.02,-.01),at(hb+.03) if not basket else fc+D3(0,.03,R+.02)],.0045,'steel',(4,0,0));s.lamps=[fl+s_off(s),lp+s_off(s)]
    # cranks, chain, pedals
    c2=B['cr'];cx=-.050
    for g,t in((-1,90),(1,270)):
        q=s.ped(t,g);e=D3(g*.062,q[1],q[2]);h.tube([bb+X(.052*g),D3(.057*g,(bb[1]+e[1])/2,(bb[2]+e[2])/2),e],[.0135,.0105,.0115],hub if k!='mtb' else 'plas',(6,3,0),c2,cap=True,flat=(X_,.62));h.tube([e,q+X(.045*g)],.006,'steel',(5,0,0),c2);bn=B['p'][0 if g>0 else 1];pm=o.get('pm','plas');h.box(q+D3(0,-.034,0),(.042,.0075,.0115),pm,bone=bn,lvs=(2,),soft=1);h.box(q+D3(0,.034,0),(.042,.0075,.0115),pm,bone=bn,lvs=(2,),soft=1);h.box(q,(.042,.040,.010),pm,bone=bn,lvs=(1,));h.quad([q+D3(-.042,-.04,0),q+D3(.042,-.04,0),q+D3(.042,.04,0),q+D3(-.042,.04,0)],pm,bn,(0,));h.box(q+X(.036*g),(.0065,.034,.0095),pm,bone=bn,lvs=(2,),soft=1);h.box(q-X(.036*g),(.0065,.034,.0095),pm,bone=bn,lvs=(2,),soft=1);h.box(q,(.010,.030,.012),pm,bone=bn,lvs=(2,),soft=1)
    cr_=.088 if k!='small' else .078;co=.034;pr=[(.0015,.050),(.0015,cr_),(-.0015,cr_),(-.0015,.050)]
    for q in range(5):a=2*math.pi*q/5;h.tube([bb+D3(cx,.012*math.cos(a),.012*math.sin(a)),bb+D3(cx,.055*math.cos(a),.055*math.sin(a))],.0065,hub if k!='mtb' else 'plas',(4,0,0),c2,flat=(X_,.4))
    h.turn(bb+X(cx),pr,(24,8,0),hub if k!='mtb' else 'plas',c2,closed=None,ang=30);d=rc-bb;cc=chaincase
    be=math.atan2(rc[2]-bb[2],rc[1]-bb[1]);arc=lambda c,r,a,b,n:[c+D3(cx,r*math.cos(t),r*math.sin(t)) for t in np.linspace(a,b,n)];loop=arc(bb,cr_,be+math.pi*1.45,be+math.pi*.55,9)+arc(rc,co,be+math.pi*.55,be-math.pi*.55,6);lp_=[]
    if not cc or cc=='half':
        for i in range(len(loop)):
            a,b=loop[i],loop[(i+1)%len(loop)];n=max(1,int(round(np.linalg.norm(b-a)/.030)));lp_+=[a+(b-a)*j/n for j in range(n)]
        n=len(lp_);P=np.array(lp_);T=np.roll(P,-1,0)-np.roll(P,1,0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.cross(T,X_);V_=np.concatenate([P+N*.0045+X(.0035),P+N*.0045-X(.0035),P-N*.0045-X(.0035),P-N*.0045+X(.0035)]);F=[]
        for i in range(n):
            for j in range(4):a,b,c_,d_=j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i;F+=[(a,c_,b),(a,d_,c_)]
        C.hard=True;C.emit(2,V_+s_off(s),F,np.full(len(F),'chain',object),np.concatenate([N*.7+X_*.7,N*.7-X_*.7,-N*.7-X_*.7,-N*.7+X_*.7]),one(0)(V_),np.tile(np.where(np.arange(n)%2,1.25,.42),4));C.hard=False
        h.tube(loop[::2],.004,'chaind',(0,3,0),closed=True)
    if cc:
        O_=arc(bb,cr_+.016,be+math.pi*(1.5 if cc=='full' else 1.12),be+math.pi*.5,12)+(arc(rc,co+.022,be+math.pi*.5,be-math.pi*.5,8) if cc=='full' else [rc+D3(cx,-.02,.054),rc+D3(cx,-.02,.010)]);n=len(O_);P=np.array(O_)
        if cc=='full':P=np.concatenate([P])
        V_=np.concatenate([P-X(.017),P+X(.012)]);F=[]
        for i in range(n):j=(i+1)%n;F+=[(i,j,n+j),(i,n+j,n+i)]
        for i in range(1,n-1):F+=[(0,i+1,i),(n,n+i,n+i+1)]
        if sum(P[i-1][1]*P[i][2]-P[i][1]*P[i-1][2] for i in range(n))<0:F=[(a,c_,b) for a,b,c_ in F]
        for lv in(2,1):h.add(lv,V_,F,o.get('cc',fr),0,30)
    h.turn(rc+X(cx),[(.004,.0002),(.004,co+.004),(-.004,co+.004),(-.004,.0002)],(14,0,0),'steel',B['r'],closed=False)
    if k in('mtb','road'):h.turn(rc+X(cx+.012),[(.012,.0002),(.012,.044),(-.010,.030),(-.010,.0002)],(16,0,0),'steel',B['r'],closed=False);h.tube([rc+D3(cx-.006,.004,-.035),rc+D3(cx-.008,-.004,-.075),rc+D3(cx-.004,-.030,-.105)],[.012,.012,.010],'plas',(6,4,0),flat=(X_,.45));h.tube([rc+D3(cx-.006,.0,-.01),rc+D3(cx-.012,-.012,-.050)],.010,'plas',(6,0,0),flat=(X_,.6))
    # rack, stand, lock
    if rack:
        z=2*R+.062;y0,y1=s.ry-.22,s.ry+.155;m=o.get('rk','alu')
        for x in(-.060,0,.060):h.tube([(x,y0,z),(x,y1,z)] if x==0 else [(x*.7,y0-.03,z),(x,y0+.03,z),(x,y1-.02,z),(x*.6,y1,z)],.0050 if x else .004,m,(4,3,0))
        for y in(y0,(y0+y1)/2,y1):h.tube([(-.060 if y<y1 else -.036,y,z),(.060 if y<y1 else .036,y,z)],.0045,m,(5,3,0))
        for g in SD:h.tube([(.060*g,y1-.09,z),rc+D3(.062*g,.0,.01)],.0042,m,(4,0,0));h.tube([(.045*g,y0-.03,z),st(min(tl,.44))+X(.02*g)],.004,m,(4,0,0))
        h.quad([(-.058,y0,z-.002),(.058,y0,z-.002),(.058,y1,z-.002),(-.058,y1,z-.002)],m,None,(0,));s.rackz=z;s.racky=(y0,y1)
        if seatpad:h.box((0,(y0+y1)/2+.01,z+.024),(.085,.165,.018),seatpad,taper=.94)
    if stand:h.tube([rc+D3(.055,-.045,-.02),rc+D3(.075,.20,-.045),rc+D3(.080,.235,-.050)],[.0075,.0065,.0065],'alu',(6,3,0),cap=True)
    if lock=='ring' or k in('lady','share'):h.turn((0,rc[1]-.115,rc[2]+R*.80),[(.010,.044),(.010,.058),(-.010,.058),(-.010,.044)],(12,0,0),'plas',ax=un(D3(0,.75,-.55)),a0=-60,a1=240)
    if k=='share':h.box(rc+D3(0,-.10,R+.045),(.040,.060,.030),'plas',rx(-14))
    saddle(h,s,o.get('sm','sadd'),1. if k!='road' else .80)
    # basket and what is in it
    if basket:
        yb=at(hb+.13)[1]-.055;zt,zb_=.965*(1 if R>.31 else .95),.965*(1 if R>.31 else .95)-.245;W1,W0,D1,D0=.170,.130,.260,.190;ring=lambda f,n:[(( W0+(W1-W0)*f)*math.copysign(abs(math.cos(t))**.42,math.cos(t)),yb-(D0+(D1-D0)*f)*(.5+.5*math.copysign(abs(math.sin(t))**.42,-math.sin(t))),zb_+(zt-zb_)*f) for t in (np.arange(n)+.5)*2*math.pi/n];s.bask=(D3(0,yb-.115,zb_),(W0,D0,zt-zb_))
        if basket[0]!='p':
            h.tube(ring(1,12),.0046,basket,(4,3,0),closed=True)
            for f in(.0,.35,.70):h.tube(ring(f,10),.0018 if f else .0035,basket,(3,0,0),closed=True)
            for a,b in zip(ring(0,22),ring(1,22)):h.tube([a,b],.0017,basket,(3,0,0))
            for x in np.linspace(-.09,.09,5):h.tube([(x,yb-.004,zb_),(x,yb-D0+.004,zb_)],.0017,basket,(3,0,0))
            r0,r1=ring(0,12),ring(1,12)
            for i in range(0,12):q=(D3(*r1[i])-D3(*r1[i-1]));q=un(q)*.0035;h.quad([D3(*r0[i])-q,D3(*r0[i])+q,D3(*r1[i])+q,D3(*r1[i])-q],basket,None,(1,))
        else:
            m=basket[1:];dk_='slot_'+m;mat(dk_,tuple(q*.30 for q in MT[m][0]),.7)
            for lv,n in((2,40),(1,16)):
                a,b=[even(ring(f,n*4),n) for f in(0,1)];ia,ib=[(q-q.mean(0))*D3(.955,.955,1)+q.mean(0) for q in(a,b)];a1,b1=a+(b-a)*.10,a+(b-a)*.80;P=np.concatenate([a,a1,b1,b,ib,ia]);F=[];M=[]
                for i in range(n):
                    j=(i+1)%n
                    for r_ in range(5):
                        q=(r_*n+i,r_*n+j,(r_+1)*n+j,(r_+1)*n+i);F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])];M+=[dk_ if r_==1 and i%2 and lv==2 else m]*2
                F+=[(5*n,5*n+i,5*n+i+1) for i in range(1,n-1)]+[(0,i+1,i) for i in range(1,n-1)];M+=[m]*(2*n-4);h.add(lv,P,F,M,0,45)
        q0,q1=ring(0,4),ring(1,4);P=q0+q1;F=[t for i in range(4) for t in((i,(i+1)%4,4+(i+1)%4),(i,4+(i+1)%4,4+i),(i,4+(i+1)%4,(i+1)%4),(i,4+i,4+(i+1)%4))];h.add(0,P,F,basket if basket[0]!='p' else basket[1:],0,30)
        for g in SD:h.tube([(.07*g,yb-.07,zb_),fc+D3(.060*g,0,.01)],.0035,'alu',(4,0,0))
        h.tube([at(hb+.06)+D3(0,-.02,0),(0,yb,zb_+.13)],.012,'steel',(5,0,0))
        if bag:incargo(C,h,s,bag,yb,zb_)
    h.done();return s
def s_off(s):return D3(*s.off) if hasattr(s,'off') else np.zeros(3)
def even(p,n):
    """n points at even distances round a closed outline"""
    p=np.array(p,float);q=np.concatenate([p,p[:1]]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=(np.arange(n)+.5)*t[-1]/n;return np.stack([np.interp(u,t,q[:,k]) for k in range(3)],1)
def incargo(C,h,s,bag,yb,z0):
    kind,c=bag;of=s_off(s).astype('f4');ce=A(0,yb-.115,z0)+of;N=Noise(3,(.07,.07,.09))
    if kind=='tote':f=lambda P:smin(rbox(P,ce+A(.01,0,.145),np.eye(3,dtype='f4'),(.118,.070,.140),.040),limb(P,ce+A(.05,-.02,.27),ce+A(-.05,-.02,.275),[0,.5,1],[.012,.016,.012]),.03)-.004*N(P);b=(.17,.12,.34)
    elif kind=='pack':f=lambda P:smin(rbox(P,ce+A(0,.0,.150),rx(6).astype('f4'),(.120,.075,.150),.055),rbox(P,ce+A(0,-.075,.115),rx(6).astype('f4'),(.092,.024,.080),.022),.012)-.0025*N(P);b=(.17,.14,.36)
    else:f=lambda P:smin(ell(P,ce+A(.0,0,.085),(.115,.085,.095)),limb(P,ce+A(.0,0,.16),ce+A(.02,.01,.255),[0,1],[.030,.018]),.05)-.006*N(P)-.003*fold(np.arctan2(P[:,0],P[:,1]-ce[1])*9+2*N(P));b=(.16,.13,.30)
    sdf(C,f,ce-A(b[0],b[1],.02),ce+A(*b),.0055,(300,90,12),c,one(0),eps=(.02,.012,.007))
# ------------------------------------------------------------------ e-bikes: shells are distance fields.  Bones as above; the rider's feet rest on the board
for n,h in dict(wh='dfe0de',bk='1b1c1f',gr='7f868b',nv='27406b',mt='9fcdbd',cr='dccfae',rd='a4262c',sl='aeb4b8',bl='3d83b8',ol='6c7358',pk='d9aeb2',ye='e3b41f').items():mat('e_'+n,h,.22,.06)
mat('decal','d5d8da',.35,.1);mat('seatb','1d1d1f',.5);mat('seatt','7a4b30',.5);mat('muf','2b3040',.85);mat('quiltp','c79aa3',.85);mat('quiltn','2d3b57',.85)
class Moped:
    """style: modern (square front), retro (round), lite (slim, open frame); R wheel radius"""
    def __init__(s,style='modern',c='e_wh',c2='e_bk',seat='seatb',**o):
        s.style,s.c,s.c2,s.seat,s.o=style,c,c2,seat,o;s.R=.222 if style!='lite' else .205;s.wb=1.20 if style!='lite' else 1.10;s.ry=.555 if style!='lite' else .515;s.fy=s.ry-s.wb;s.ax=D3(0,math.cos(math.radians(65)),math.sin(math.radians(65)));s.top=D3(0,s.fy+.295,.985) if style!='lite' else D3(0,s.fy+.275,.985)
        s.sz=.745 if style!='lite' else .735;s.board=.292 if style!='lite' else .275;gx=.300;s.grips=[(s.top+D3(g*gx,.072,.022),D3(g*1,.22,.0),None) for g in SD];s.turns=3;s.mpc=s.turns*2*math.pi*s.R;s.bb=None
    def seat_o(s,H,back=.0):return D3(0,s.fy+.735+back,s.sz+.088*H/1.72)
    def feet(s,H,fwd=0.):return [D3(g*.085,s.fy+.40-fwd*(.6 if g>0 else 1),s.board+H*.043+.013) for g in SD]
def moped(C,s,box=None,apron=None,basket=False,childseat=False,mirrors=True):
    st=s.style;fy,ry_,R=s.fy,s.ry,s.R;E3=np.eye(3,dtype='f4');lite=st=='lite';retro=st=='retro';h=Hard(C);fc,rc=D3(0,fy,R),D3(0,ry_,R);X=lambda x:D3(x,0,0);o0=one(0);ab=lambda P:np.stack([np.abs(P[:,0]),P[:,1]-fy,P[:,2]],1);w1=1.+.0
    mk=lambda f,lo,hi,vox,tri,m,pt=(),wf=o0,**k:sdf(C,f,A(*lo)+A(0,fy,0),A(*hi)+A(0,fy,0),vox,tri,m,wf,pt,eps=(.02,.009,.0035),**k)
    # leg shield with the front face
    SH=[(.30,.120),(.42,.150),(.60,.165),(.76,.150),(.90,.110)] if not retro else [(.28,.135),(.42,.185),(.60,.200),(.78,.185),(.94,.125)]
    if lite:SH=[(.36,.075),(.45,.100),(.62,.105),(.78,.090),(.88,.070)]
    zs=np.array([a for a,_ in SH],'f4');ws=np.array([b for _,b in SH],'f4');yc=lambda z:np.interp(z,[.28,.45,.70,.95],[.235,.195,.245,.300]).astype('f4')
    def shield(P):
        q=ab(P);w=np.interp(q[:,2],zs,ws).astype('f4');c=yc(q[:,2])+(1.9 if retro else 1.1)*q[:,0]**2;d=smax(np.abs(q[:,1]-c)-(.018 if not lite else .022),q[:,0]-w,.022);d=smax(smax(d,zs[0]-q[:,2],.03),q[:,2]-zs[-1],.03)
        if not lite:d=smin(d,rbox(q,A(0,.205,.60) if not retro else A(0,.200,.60),rx(-8).astype('f4'),(.055 if not retro else .035,.050,.250),.03),.03)
        return d
    pt=[(lambda P:np.maximum(ab(P)[:,1]*-1+yc(ab(P)[:,2])+1.1*ab(P)[:,0]**2+.004,0*P[:,0]-1),s.c2,None,1)]
    if st=='modern':pt.append((lambda P:(lambda q:np.where(q[:,1]<yc(q[:,2]),np.abs(q[:,0]-.098-.10*(q[:,2]-.6))-.010,.05))(ab(P)),'decal',.03,2))
    mk(shield,(-.23,.05,.24),(.23,.42,.99),.0062,(620,170,18),s.c,pt)
    # board, tunnel under the seat, tail
    bz=s.board
    def belly(P):
        q=ab(P);d=rbox(q,A(0,.40,bz-.028),E3,(.135 if not lite else .115,.215,.026),.018);d=smin(d,rbox(q,A(0,.70,.335),E3,(.105,.150,.075),.04),.05);return smin(d,rbox(q,A(0,.235,.315),rx(-24).astype('f4'),(.10,.03,.060),.02),.03)
    ribs=[(lambda P:(lambda q:np.where((P[:,2]>bz-.006)&(np.abs(q[:,1]-.40)<.17)&(q[:,0]<.108),np.abs(((q[:,1])%.040)-.020)-.006,.05))(ab(P)),'plasg',None,2)]
    mk(belly,(-.18,.12,.22),(.18,.90,.50),.0066,(520,130,16),'plas',ribs)
    y1=(ry_-fy)
    def tail(P):
        q=ab(P);z=q[:,2];y=q[:,1]
        if lite:d=rbox(q,A(0,.70,.52),rx(-14).astype('f4'),(.075,.060,.190),.045);d=smin(d,rbox(q,A(0,.93,.655),rx(7).astype('f4'),(.085,.27,.030),.028),.06);return d
        wd=np.interp(y,[.56,.66,.95,1.22,1.42],[.105,.140,.150,.125,.060]).astype('f4');zt=np.interp(y,[.56,.8,1.42],[.690,.705,.735]).astype('f4');zb=np.interp(y,[.56,.70,.86,1.02,1.25,1.42],[.33,.36,.44,.535,.60,.655]).astype('f4');zm=(zt+zb)/2;hh=(zt-zb)/2;k=2.3 if retro else 3.4
        e=(np.abs(q[:,0]/wd)**k+np.abs((z-zm)/hh)**k)**(1/k);d=(e-1)*np.minimum(wd,hh)*.8;d=smax(d,.545-y,.035);return smax(d,y-1.425,.03)
    pt=[(lambda P:(lambda q:np.where(q[:,0]>.05,rbox(np.stack([q[:,0]*0,q[:,1],q[:,2]],1),A(0,.80,.565),rx(9).astype('f4'),(.1,.150,.045),.03),.05))(ab(P)),s.c2,.02,1)] if st=='modern' else [(lambda P:(lambda q:np.where(q[:,0]>.05,np.abs(q[:,2]-.585-.10*(q[:,1]-.8))-.007,.05))(ab(P)),'chrome',.02,2)] if retro else []
    mk(tail,(-.20,.48,.26),(.20,1.50,.80),.0066,(700,190,22),s.c,pt)
    # saddle
    L0,L1=(.56,1.20) if not lite else (.60,.98)
    def seat(P):
        q=ab(P);y=q[:,1];z=q[:,2];wd=np.interp(y,[L0,L0+.14,L0+.34,L1],[.075,.105,.142,.125]).astype('f4');zt=s.sz+.010*np.sin((y-L0)*9)*(1 if L1>1 else 0)+.030*sst(L0+.36,L0+.46,y)*(L1>1)-.10*np.maximum(L0+.05-y,0);d=smax(smax(q[:,0]-wd,z-zt+1.0*q[:,0]**2,.045),s.sz-.062-z,.02);return smax(smax(d,L0-y,.04),y-L1,.04)
    mk(seat,(-.18,.50,.62),(.18,1.26,.82),.0058,(360,110,14),s.seat,[(lambda P:np.abs(P[:,2]-(s.sz-.040))-.0035,'decal' if retro else 'plasg',None,2)])
    # head: lamp, dash, bars
    T=s.top-D3(0,fy,0);ty,tz=float(T[1]),float(T[2])
    def head_(P):
        q=ab(P)
        if retro:d=smin(ell(q,(0,ty-.045,tz-.010),(.105,.105,.080)),limb(q,A(0,ty+.01,tz+.006),A(.215,ty+.055,tz+.018),[0,1],[.050,.026]),.05)
        elif lite:d=rbox(q,A(0,ty-.050,tz-.045),rx(10).astype('f4'),(.062,.045,.062),.03);d=smin(d,rbox(q,A(0,ty+.01,tz+.010),rx(24).astype('f4'),(.075,.050,.014),.012),.03)
        else:d=rbox(q,A(0,ty-.045,tz-.035),rx(9).astype('f4'),(.108,.060,.085),.045);d=smin(d,limb(q,A(0,ty+.01,tz+.012),A(.205,ty+.050,tz+.018),[0,1],[.046,.024]),.04)
        return d
    lz,ly=(tz-.015,ty-.15) if retro else (tz-.055,ty-.09);lr=.066 if retro else .040
    pt=[(lambda P:(lambda q:np.where(q[:,1]>ty+.012,.03-(q[:,2]-tz+.004)*1.0-.03,.05))(ab(P)),'plas',None,1)]
    mk(head_,(-.27,-.12+ty-.05,tz-.16),(.27,ty+.13,tz+.09),.0050,(420,120,14),s.c,pt)
    f=D3(0,fy+ly+.012,lz)
    h.turn(f,[(-.030,lr+.012),(.004,lr+.012),(.006,lr)],(16,8,0),'chrome' if retro else 'gloss',ax=(0,-1,-.14),closed=False);h.turn(f,[(.004,lr),(.012,lr*.7),(.016,.0002)],(16,8,4),'l8',ax=(0,-1,-.14),closed=False)
    if not retro:h.box(D3(0,fy+ty-.105,tz-.004),(.070,.008,.010),'gloss',rx(9),lvs=(2,))
    dc=D3(0,fy+ty+.040,tz+.046);h.box(dc,(.052,.030,.004),'gloss',rx(24),lvs=(2,))
    for g in SD:
        G,u,_=s.grips[0 if g>0 else 1];u=un(u);G=np.asarray(G,float);h.tube([D3(g*.18,fy+ty+.05,tz+.018),G+u*.05],.0115,'plas',(6,3,0));h.tube([G-u*.060,G-u*.054,G+u*.054,G+u*.064],[.0150,.0172,.0172,.0160],'plas',(8,4,0),cap=True);h.box(G-u*.085,(.020,.022,.019),'plas',lvs=(2,));q=G-u*.075+D3(0,-.030,-.004);h.tube([q,q+u*.05+D3(0,-.020,-.004),q+u*.14+D3(0,-.016,-.012)],[.0065,.0065,.0055],'alu',(5,3,0),flat=(D3(0,0,1),.6),cap=True)
        h.tube([G-u*.08+D3(0,-.03,-.01),D3(g*.10,fy+ty-.05,tz-.05),D3(g*.03,fy+ty-.03,tz-.16)],.003,'plas',(3,0,0))
        if mirrors:
            a=G-u*.09;b=a+D3(g*.045,-.035,.150);h.tube(catm([a,a+D3(g*.012,-.02,.07),b],2),.0045,'plas',(4,3,0));n=un(D3(-g*.18,1,.05));h.turn(b+D3(g*.030,0,.010),[(-.013,.0002),(-.011,.032),(-.002,.044),(.004,.044),(.004,.0002)],(12,5,3),['plas','plas','plas','chrome'],ax=n,closed=False)
        # front fork, rear arm and shock, blinkers, side stand
        h.tube([fc+D3(.070*g,0,0),fc+D3(.070*g,.030,.13),D3(.052*g,fy+.115,R+.255)],[.017,.019,.024],'steel',(7,4,3 if g>0 else 0));h.turn(fc+X(.072*g),[(.012,.0002),(.012,.014),(-.012,.014),(-.012,.0002)],(6,0,0),'steel',closed=False)
        h.tube([rc+X(.082*g),rc+D3(.075*g,-.20,.035),rc+D3(.07*g,-.36,.09)],[.018,.017,.017],'steel',(6,3,0),flat=(X_,.6));h.tube([rc+D3(.092*g,-.01,.03),rc+D3(.092*g,-.06,.17)],.011,'chrome',(6,3,0));h.tube([rc+D3(.092*g,-.025,.075)+D3(.018*math.cos(a),.018*math.sin(a),a*.0048) for a in np.linspace(0,22,20)],.0046,s.o.get('spring','refl'),(3,0,0));h.tube([rc+D3(.092*g,-.055,.17),(rc+D3(.080*g,-.095,.31) if not lite else rc+D3(.056*g,-.12,.425))],.014,'steel',(6,3,0))
        for y,z,sg in((ly+.09,lz-.115 if not lite else lz-.09,-1),(1.40 if not lite else 1.16,.625,1)):
            q=D3((.105 if sg<0 else .085)*g,fy+y,z);h.tube([q-X(.05*g),q+X(.030*g)],.006,'plas',(4,0,0));h.turn(q+X(.045*g),[(.024,.0002),(.018,.012),(-.022,.013)],(7,0,0),'amber',closed=False)
    h.tube([D3(0,fy+.115,R+.255),s.top-D3(0,.0,.05)],[.030,.026],'steel',(8,4,3));h.tube([D3(-.056,fy+.115,R+.250),D3(.056,fy+.115,R+.250)],.024,'steel',(8,4,0),cap=True)
    # wheels
    for c,bn,m in((fc,15,0),(rc,16,1)):
        w=.043 if not lite else .032;T=[(w*math.cos(a)*1.02,R-.040+.040*math.sin(a)/math.sin(math.pi*3/8)) for a in np.arange(8)*2*math.pi/8+math.pi/8];h.turn(c,T,(34,0,0),'tyre',bn,ang=70);h.turn(c,[(w,R-.03),(w*.55,R),(-w*.55,R),(-w,R-.03),(-w*.7,R-.078),(w*.7,R-.078)],(0,16,0),'tyre',bn,ang=70);h.turn(c,[(w,R-.012),(-w,R-.012),(-w*.7,R-.078),(w*.7,R-.078)],(0,0,8),'tyre',bn,ang=70);ri=R-.072;h.turn(c,[(-w*.72,ri+.012),(-w*.66,ri-.012),(w*.66,ri-.012),(w*.72,ri+.012)],(24,8,0),s.o.get('rim','alu'),bn,closed=False,ang=40,raw=True)
        for g in SD:
            if m:h.turn(c+X(g*w*.55),[(.012,.0002),(.010,ri*.72),(.0,ri-.006)] if g>0 else [(0,ri-.006),(-.010,ri*.72),(-.012,.0002)],(18,8,5),'alu' if g>0 else 'alu',bn,closed=False)
        if not m or True:
            for i in range(6):
                a=2*math.pi*i/6;q=lambda r,e:c+D3(0,r*math.cos(a+e),r*math.sin(a+e))
                if not m:h.tube([q(.03,0),q(ri-.004,.18)],[.017,.012],s.o.get('rim','alu'),(5,3,0),bn,flat=(X_,.55))
                else:
                    for g in SD:e1,e2=D3(0,math.cos(a),math.sin(a)),D3(0,-math.sin(a),math.cos(a));o_=c+X(g*(w*.55+.0085))+e1*ri*.62;q_=[o_-e1*.017+X(g*.0028)-e2*.007,o_+e1*.017-X(g*.0016)-e2*.007,o_+e1*.017-X(g*.0016)+e2*.007,o_-e1*.017+X(g*.0028)+e2*.007];h.quad(q_ if g>0 else q_[::-1],'plasg',bn,(2,),False)
        if not m:h.turn(c,[(.050,.0002),(.050,.030),(-.050,.030),(-.050,.0002)],(12,4,3),'steel',bn,closed=False);h.turn(c+X(.040),[(.0015,.045),(.0015,.078),(-.0015,.078),(-.0015,.045)],(20,0,0),'chrome',bn)
        a0,a1=(12,158) if not m else (22,150);r0=R+(.020 if not m else .034);gw=w*1.55;h.turn(c,[(gw,r0-.022),(gw*.8,r0+.012),(0,r0+.024),(-gw*.8,r0+.012),(-gw,r0-.022),(-gw*.7,r0),(gw*.7,r0)],(12,5,2),s.c if (not m and not lite) else 'plas',a0=a0,a1=a1,ang=60)
    # tail lamp, plate, grab rail, stand
    yt=1.425 if not lite else 1.20;q=D3(0,fy+yt+.002,.690 if not lite else .655);h.box(q,(.062,.010,.022),'plas');h.quad([q+D3(-.055,.0115,-.017),q+D3(-.055,.0115,.017),q+D3(.055,.0115,.017),q+D3(.055,.0115,-.017)],'l9',None,(2,1,0),False)
    q=D3(0,fy+yt-.01,.505);R_=rx(10);h.box(q+D3(0,-.014,.06),(.035,.004,.10),'plas',R_,lvs=(2,1));h.box(q,(.088,.0035,.050),'plate',R_)
    for i,x in enumerate((-.064,-.040,-.018,.004,.026,.048,.068)):h.box(q+R_@D3(x,.0042,0),(.0075 if i%3 else .0045,.0008,.020),'ink',R_,lvs=(2,),face=1)
    if not lite:h.tube(catm([(-.110,fy+1.00,.745),(-.125,fy+1.22,.785),(-.080,fy+1.40,.795),(.080,fy+1.40,.795),(.125,fy+1.22,.785),(.110,fy+1.00,.745)],3),.0095,'chrome' if retro else 'plas',(6,3,0))
    h.tube([D3(.10,fy+.66,.30),D3(.155,fy+.78,.255),D3(.160,fy+.80,.262)],.009,'steel',(5,0,0),cap=True);s.lamps=[f-D3(0,.02,0),D3(0,fy+yt+.02,.690 if not lite else .655)]
    if lite:h.tube([D3(-.20,fy+ty+.050,tz+.018),D3(-.09,fy+ty+.012,tz+.008),D3(.09,fy+ty+.012,tz+.008),D3(.20,fy+ty+.050,tz+.018)],.0115,'plas',(7,4,3));h.tube([D3(0,fy+.72,.36),D3(0,fy+.60,bz-.02),D3(0,fy+.30,bz-.02),D3(0,fy+.175,.44),D3(0,fy+.215,.66)],.030,s.c,(8,4,3));h.tube(catm([(-.065,fy+.98,.665),(-.070,fy+1.14,.680),(.070,fy+1.14,.680),(.065,fy+.98,.665)],3),.007,'alu',(5,3,0))
    if basket:
        c=D3(0,fy+ty-.175,.80);n=30;rg=lambda f:[(( .125+.035*f)*math.copysign(abs(math.cos(t))**.42,math.cos(t)),c[1]+(.085+.025*f)*math.copysign(abs(math.sin(t))**.42,math.sin(t)),.665+.215*f) for t in (np.arange(n)+.5)*2*math.pi/n]
        for ft in(0,.35,.7,1):h.tube(rg(ft)[::3],.0045 if ft==1 else .0022,'bask',(4 if ft==1 else 3,3 if ft==1 else 0,0),closed=True)
        for a,b in zip(rg(0),rg(1)):h.tube([a,b],.0019,'bask',(3,0,0))
        for x in np.linspace(-.09,.09,6):h.tube([(x,c[1]-.08,.665),(x,c[1]+.08,.665)],.0019,'bask',(3,0,0))
        r0,r1=rg(0),rg(1)
        for i in range(0,n,3):q=un(D3(*r1[i])-D3(*r1[i-1]))*.0035;h.quad([D3(*r0[i])-q,D3(*r0[i])+q,D3(*r1[i])+q,D3(*r1[i])-q],'bask',None,(1,))
        h.box((0,c[1],.77),(.13,.085,.10),'bask',lvs=(0,))
    if box:
        if box=='case':
            c=A(0,fy+1.28,.955);f=lambda P:rbox(P,c,E3,(.195,.170,.145),.060)-.010*np.exp(-((P[:,2]-c[2]-.045)/.012)**2)*.6;sdf(C,f,c-A(.23,.21,.18),c+A(.23,.21,.18),.0058,(460,130,14),s.o.get('boxc','e_bk'),o0,[(lambda P:np.abs(P[:,2]-c[2]-.045)-.006,'plas',None,1),(lambda P:np.where(P[:,1]>c[1]+.10,np.maximum(np.abs(np.abs(P[:,0])-.095)-.045,np.abs(P[:,2]-c[2]+.04)-.018),.05),'refl',.02,1)],eps=(.02,.009,.0035));h.box((0,fy+1.28,.800),(.10,.13,.012),'plas')
        else:
            m1,m2=box;c=A(0,fy+1.30,1.045);f=lambda P:rbox(P,c,E3,(.225,.205,.235),.028)-.004*np.sin(P[:,2]*23+P[:,0]*9)*np.sin(P[:,0]*17+1);sdf(C,f,c-A(.26,.24,.26),c+A(.26,.24,.26),.0064,(520,150,16),m1,o0,[(lambda P:P[:,2]-c[2]+.200,m2,None,1)],eps=(.02,.010,.004));h.box((0,fy+1.28,.800),(.17,.17,.010),'plas')
            for z_,r_,mm_ in((.165,.007,m2),(-.055,.015,'refs')):x_,y_,e_=.2300,.2100,.019;h.tube([c+A(a,b,z_) for a,b in((x_,-y_+e_),(x_,y_-e_),(x_-e_,y_),(-x_+e_,y_),(-x_,y_-e_),(-x_,-y_+e_),(-x_+e_,-y_),(x_-e_,-y_))],.0032,mm_,(4,4,0),closed=True,flat=(D3(0,0,1),r_/.0032))
            for g in SD:h.tube([(g*.10,fy+1.30+.209,1.24),(g*.10,fy+1.30+.211,.84)],.013,m2,(4,0,0),flat=(D3(0,1,0),.25))
            h.tube(catm([(-.05,fy+1.30,1.283),(-.04,fy+1.30,1.312),(.04,fy+1.30,1.312),(.05,fy+1.30,1.283)],2),.010,m2,(5,3,0),flat=(D3(0,1,0),2.))
    if apron:
        def quilt(P):
            q=ab(P);z=q[:,2];x=P[:,0];wd=np.interp(z,[.30,.45,.75,.95,1.06],[.27,.33,.36,.37,.33]).astype('f4');y=np.interp(z,[.30,.60,.90,1.06],[.085,.045,.095,.215]).astype('f4')+2.1*np.maximum(q[:,0]-.10,0)**2;dq=.013*np.abs(np.sin(x*math.pi/.088))**.55*np.clip(np.abs(((z-.30)%.25)-.125)*-1+.125,0,.02)/.02*1.;d=np.abs(q[:,1]-y)*.86-.011-dq;d=smax(d,q[:,0]-wd,.02);return smax(smax(d,.30+.02*np.sin(x*14)-z,.02),z-1.055-.012*np.sin(x*9),.02)
        sdf(C,quilt,A(-.42,fy-.05,.24),A(.42,fy+.45,1.12),.0068,(1500,300,30),apron,o0,[(lambda P:np.minimum(np.abs(P[:,2]-1.035),np.abs(P[:,2]-.325))-.010,'plas',None,1)],eps=(.03,.012,.005))
        for i,g in enumerate(SD):
            G,u,_=s.grips[i];G,u=np.asarray(G,'f4'),un(u).astype('f4')
            def muff(P,G=G,u=u):
                d=ell(P,G+u*.005+A(0,.0,.0),(.075,.105,.078),frame(u,D3(0,0,1))[:,[2,1,0]].astype('f4')*A(1,1,1));q=(P-G)@u;d=d-.005*np.abs(np.sin(q*math.pi/.05))**.5-.005*np.abs(np.sin((P[:,1]-G[1])*math.pi/.05))**.5;return smax(d,(P[:,1]-G[1])-.085,.012)
            sdf(C,muff,G-.13,G+.13,.0054,(420,110,12),apron,o0,eps=(.03,.012,.005))
    h.done();return s
# ------------------------------------------------------------------ movement: skin matrices of 48 phases
def aff(R,o0,o1):M=np.zeros((3,4));M[:,:3]=R;M[:,3]=np.asarray(o1,float)-R@np.asarray(o0,float);return M
def limbm(a0,b0,a1,b1,ref=X_):return aff(frame(b1-a1,ref)@frame(b0-a0,ref).T,a0,a1)
def moved(m,dO,roll,crl,cyaw,cpit,ank,Rf,W=None,nod=0.,kpole=None):
    """matrices of one phase for a person m: pelvis shift and roll, chest roll, yaw and pitch, ankles with foot rotations; the hands stay on their grips unless W is given"""
    b=m.b;M={};Rp=ry(roll)@rz(-cyaw*.6);O1=m.O+dO;M[b['pel']]=aff(Rp,m.O,O1);c0=m.fw((0,0,.12));c1=O1+Rp@(c0-m.O);Rc=rz(cyaw)@ry(crl)@rx(cpit);M[b['ch']]=aff(Rc,c0,c1);T=lambda p:c1+Rc@(p-c0);M[b['hd']]=aff(rx(nod),m.nm,T(m.nm))
    for i,g in enumerate(SD):
        if ank is not None:
            h=O1+Rp@(m.hip[i]-m.O);pl=kpole[i] if kpole else (g*.10,-1,.25);k=ik2(h,ank[i],m.th,m.sh,pl);M[b['th'][i]]=limbm(m.hip[i],m.kn[i],h,k);M[b['sh'][i]]=limbm(m.kn[i],m.ank[i],k,ank[i]);M[b['ft'][i]]=aff(Rf[i]@m.Rf[i].T,m.ank[i],ank[i])
            gap=np.linalg.norm(ank[i]-h)-(m.th+m.sh)
            if gap>0:m.C.over=max(getattr(m.C,'over',0),gap)
        S1=T(m.S[i]);w1=m.W[i] if W is None else W[i];e=ik2(S1,w1,m.ua,m.fa,m.E[i]-(m.S[i]+m.W[i])/2);M[b['ua'][i]]=limbm(m.S[i],m.E[i],S1,e);M[b['fa'][i]]=limbm(m.E[i],m.W[i],e,w1)
    return M
def full(Ms):
    R=np.zeros((NF,NB,3,4));R[...,:3]=np.eye(3)
    for j,M in enumerate(Ms):
        for b,q in M.items():R[j,b]=q
    return R
def tailm(m,M,p,amp=5):
    """loose hair, scarf ends: they hang from the head and lag"""
    h=M[m.b['hd']];o=m.hw((0,.10,.0));o1=h[:,:3]@o+h[:,3];return aff(h[:,:3]@rx(amp*math.sin(p)+amp*.3*math.sin(2*p+1))@ry(amp*.35*math.sin(p+.8)),o,o1)
def pedalling(m,b,extra=None,sway=1.):
    Ms=[]
    for j in range(NF):
        t=360*j/NF;p=math.radians(t);an=[];Rf=[]
        for g,o in((1,270),(-1,90)):an.append(foot_ankle(b,m.H,'m' if m.m else 'f',t+o,g));Rf.append(rz(g*4)@rx(pitch(t+o)))
        M=moved(m,D3(.004*math.sin(p),0,.0025*math.cos(2*p))*sway,1.4*math.sin(p)*sway,-1.0*math.sin(p)*sway,1.0*math.sin(p)*sway,.35*math.cos(2*p)*sway,an,Rf,nod=-.5*math.cos(2*p)*sway)
        M[14]=aff(rx(t),b.bb,b.bb);M[15]=aff(rx(t*b.turns),(0,b.fy,b.R),(0,b.fy,b.R));M[16]=aff(rx(t*b.turns),(0,b.ry,b.R),(0,b.ry,b.R));M[20]=tailm(m,M,p)
        if extra:extra(M,p)
        Ms.append(M)
    return full(Ms)
def seated(m,wheels,turns,extra=None,sway=1.):
    """feet stay where they are (e-bike, kick scooter)"""
    Ms=[]
    for j in range(NF):
        t=360*j/NF;p=math.radians(t);M=moved(m,D3(.0015*math.sin(p),0,.0022*math.sin(2*p+.5))*sway,.35*math.sin(p)*sway,-.5*math.sin(p+.4)*sway,.5*math.sin(p)*sway,.45*math.sin(2*p)*sway,m.ank,m.Rf,nod=-.6*math.sin(2*p+.6)*sway,kpole=[m.kn[i]-(m.hip[i]+m.ank[i])/2 for i in(0,1)])
        for bn,c in wheels:M[bn]=aff(rx(t*turns),c,c)
        M[20]=tailm(m,M,p)
        if extra:extra(M,p)
        Ms.append(M)
    return full(Ms)
def rider(C,b,H,sex,ext=.90,tp=8,tc=22,look=(4,0),pole=(.55,.35,-.8),dy=.0,**k):
    """a person fitted to a bicycle; right foot forward"""
    O=b.fit(H,ext,sex);O=O+D3(0,dy,0);m=Man(C,H,sex,O=O,tp=tp,tc=tc,look=look,**k);m.legs([foot_ankle(b,H,sex,270,1),foot_ankle(b,H,sex,90,-1)],[pitch(270),pitch(90)]);m.arms(grips=b.grips,pole=pole)
    while max(np.linalg.norm(m.W[i]-m.S[i]) for i in(0,1))>.945*(m.ua+m.fa) and tc<62:   # lean forward until the arms reach the bars with bent elbows
        tc+=1.5;tp+=.7;C.occ=[];m=Man(C,H,sex,O=O,tp=tp,tc=tc,look=look,**k);m.legs([foot_ankle(b,H,sex,270,1),foot_ankle(b,H,sex,90,-1)],[pitch(270),pitch(90)]);m.arms(grips=b.grips,pole=pole)
    print('   lean',round(tp,1),round(tc,1))
    print('   saddle',np.round(b.sad,3).tolist(),'elbow angle',[round(math.degrees(math.acos(np.clip(un(m.S[i]-m.E[i])@un(m.W[i]-m.E[i]),-1,1)))) for i in(0,1)]);return m
def on_moped(C,s,H,sex,tp=4,tc=9,look=(3,0),pole=(.62,.35,-.8),back=0.,fwd=0.,knee=.30,**k):
    m=Man(C,H,sex,O=s.seat_o(H,back),tp=tp,tc=tc,look=look,**k);m.legs(s.feet(H,fwd),(0,0),pole=(knee,-1,.8),yaw=(10,10));m.arms(grips=s.grips,pole=pole);print('   elbow',[round(math.degrees(math.acos(np.clip(un(m.S[i]-m.E[i])@un(m.W[i]-m.E[i]),-1,1)))) for i in(0,1)],'knee',round(math.degrees(math.acos(np.clip(un(m.hip[0]-m.kn[0])@un(m.ank[0]-m.kn[0]),-1,1)))));return m
WM=lambda s:[(15,(0,s.fy,s.R)),(16,(0,s.ry,s.R))]
PB=dict(pel=17,ch=17,hd=18,th=(17,17),sh=(19,21),ft=(19,21),ua=(17,17),fa=(17,17),hn=(17,17))
def carried(X,m,c0,amp=3.):
    """movement of somebody carried: sways with the bike, lower legs dangle; X = placement (R,t) of his frame"""
    R,t=X;w=lambda p:R@np.asarray(p,float)+t
    def f(M,p):
        Rr=ry(.9*math.sin(p-.5))@rx(.4*math.sin(2*p));a=aff(Rr,c0,c0);M[17]=a;n=w(m.nm);n1=a[:,:3]@n+a[:,3];M[18]=aff(Rr@rx(.7*math.sin(2*p+1)),n,n1)
        for b,i,q in((19,0,0),(21,1,.7)):k=w(m.kn[i]);k1=a[:,:3]@k+a[:,3];M[b]=aff(Rr@R@rx(amp*math.sin(p+q))@R.T,k,k1)
    return f
def pushing(C,H,sex,kind,mx,bx,right,my=-.02,tc=8,look=(8,-6),turns=2/3,**o):
    """somebody walks on the left of a bicycle and pushes it: planted feet as in movers.py"""
    from movers import Step
    b=Bike(kind,**o);b.fit(H,.88,sex);b.off=D3(bx,0,0);S_=turns*2*math.pi*b.R;m=Man(C,H,sex,O=(mx,my,.526*H-.024*H/1.7-.008),tp=3,tc=tc,look=look,seed=o.get('seed',0),prot=.02);F,an=m.foot,m.an;st=Step(S_,.62,-S_*.25,an,.0405*H,-.46*F,17,.09,.34,-48,[(.74,S_*.155,an+.080*H,-32),(.87,-S_*.185,an+.030*H,4)]);hz=lambda ph:-(.014*H/1.7)*math.cos(4*math.pi*(ph-.03))
    def feet(ph):
        an_,Rf,tw=[],[],[]
        dl=lambda q:float(st.stance(q)[0])-(st.y0+st.S*q)   # way of the ankle over heel or ball: it runs along the foot, which is turned out by 6 degrees
        for i,g in enumerate(SD):q=(ph+(.5 if i else 0))%1;y,z,p,t=st(q);k=float(sst(st.D,1,q));e=dl(q) if q<=st.D else dl(st.D)*(1-k)+dl(0)*k;an_.append(D3(mx+g*.052-math.sin(math.radians(6*g))*e,my+y,z));Rf.append(rz(g*6)@rx(-p));tw.append(t)
        return an_,Rf,tw
    a0,R0,_=feet(.03);m.O=m.O+D3(0,0,hz(.03));m.hip=[h+D3(0,0,hz(.03)) for h in m.hip];m.S=[q+D3(0,0,hz(.03)) for q in m.S];m.nm=m.nm+D3(0,0,hz(.03));m.nk=m.nk+D3(0,0,hz(.03));m.Oh=m.Oh+D3(0,0,hz(.03));m.legs(a0,(0,0),pole=(.06,-1,.1));m.Rf=R0;m.toe=(19,21);G=[(D3(*b.grips[0][0])+b.off,b.grips[0][1],None),right(b)];m.arms(grips=G if not callable(G[1]) else None,pole=(.6,.7,-.8));print('   elbow',[round(math.degrees(math.acos(np.clip(un(m.S[i]-m.E[i])@un(m.W[i]-m.E[i]),-1,1)))) for i in(0,1)])
    def mats():
        Ms=[]
        for j in range(NF):
            ph=j/NF;a,R,t=feet(ph);c=math.cos(2*math.pi*ph);M=moved(m,D3(.010*math.cos(2*math.pi*(ph-.2)),0,hz(ph)-hz(.03)),-1.6*math.sin(2*math.pi*ph),1.0*math.sin(2*math.pi*ph),-3.2*c,.4*math.cos(4*math.pi*ph),a,R,kpole=[(g*.06,-1,.1) for g in SD],nod=.6*math.cos(4*math.pi*ph))
            for i,g in enumerate(SD):h=m.ank[i]+m.Rf[i]@D3(0,-.46*F,-an);h1=a[i]+R[i]@D3(0,-.46*F,-an);M[(19,21)[i]]=aff(R[i]@rx(-t[i])@m.Rf[i].T,h,h1)
            for bn,y in((15,b.fy),(16,b.ry)):M[bn]=aff(rx(240*j/NF),(bx,y,b.R),(bx,y,b.R))
            M[20]=tailm(m,M,2*math.pi*ph);Ms.append(M)
        return full(Ms)
    return b,m,mats,S_   # two thirds of a turn in one double step: the wheels are the same three times round
PUSHB=dict(fr=0,cr=0,f=15,r=16,p=(0,0))
def kick(C):
    """electric kick scooter; returns grips and board height"""
    h=Hard(C);R=.112;fy,ry_=-.50,.42;o0=one(0);E3=np.eye(3,dtype='f4');f=lambda P:smin(rbox(P,A(0,-.02,.118),E3,(.073,.335,.030),.024),limb(P,A(0,-.32,.125),A(0,-.425,.205),[0,1],[.036,.030]),.05);sdf(C,f,A(-.12,-.50,.05),A(.12,.36,.27),.0050,(420,120,16),'plas',o0,[(lambda P:np.maximum(.1465-P[:,2],np.maximum(np.abs(P[:,0])-.060,np.abs(P[:,1]+.0)-.30)),'plasg',None,1),(lambda P:np.maximum(np.abs(P[:,2]-.118)-.004,.066-np.abs(P[:,0])),'refl',None,1)],eps=(.02,.009,.003))
    for c,b in((D3(0,fy,R),15),(D3(0,ry_,R),16)):
        T=[(.022*math.cos(a),R-.022+.022*math.sin(a)) for a in np.arange(6)*math.pi/3+math.pi/6];h.turn(c,T,(22,10,6),'tyre',b,ang=70);h.turn(c,[(.016,.0002),(.018,.030),(.016,R-.040),(-.016,R-.040),(-.018,.030),(-.016,.0002)],(18,8,0),'steel',b,closed=False,ang=30)
        for i in range(5):a=2*math.pi*i/5;h.box(c+D3(0,.050*math.cos(a),.050*math.sin(a)),(.0175,.016,.008),'alu',np.stack([X_,D3(0,math.cos(a),math.sin(a)),D3(0,-math.sin(a),math.cos(a))],1),b,lvs=(2,))
    for g in SD:h.tube([(g*.036,fy,R),(g*.038,fy+.025,R+.10),(g*.020,fy+.055,R+.155)],[.011,.013,.018],'plas',(6,4,0),flat=(X_,.6));h.tube([(g*.034,.30,.115),(g*.036,ry_,R)],.014,'plas',(6,3,0),flat=(X_,.5))
    top_=D3(0,-.325,1.075);h.tube([D3(0,fy+.055,R+.15),D3(0,fy+.07,.33),top_],[.026,.024,.0185],'plas',(9,5,3));h.turn((0,fy,R),[(.030,R+.012),(0,R+.022),(-.030,R+.012),(0,R+.016)],(10,5,0),'plas',a0=25,a1=165);h.turn((0,ry_,R),[(.030,R+.012),(0,R+.022),(-.030,R+.012),(0,R+.016)],(10,5,0),'plas',a0=5,a1=150)
    gr=[(top_+D3(g*.185,.018,.006),D3(g,.10,.0),None) for g in SD];h.tube([top_+D3(-.12,.004,.004),top_+D3(.12,.004,.004)],.0125,'plas',(7,4,3));h.box(top_+D3(0,.0,.012),(.035,.028,.012),'gloss',rx(18))
    for (G,u,_),g in zip(gr,SD):u=un(u);h.tube([G-u*.07,G+u*.055,G+u*.060],[.0155,.0168,.015],'plas',(8,4,3),cap=True);q=G-u*.075;h.tube([q,q+u*.04+D3(0,-.035,-.004),q+u*.11+D3(0,-.036,-.01)],[.006,.006,.005],'alu',(5,3,0))
    l=D3(0,-.36,.99);h.turn(l,[(-.03,.018),(.006,.021)],(10,5,0),'plas',ax=(0,-1,-.1),closed=False);h.turn(l,[(.006,.021),(.010,.0002)],(10,5,3),'l8',ax=(0,-1,-.1),closed=False);h.box((0,ry_+.120,R+.075),(.026,.006,.012),'l9');h.tube([(.03,-.05,.105),(.085,-.01,.03)],.006,'alu',(4,0,0));h.done();return gr,.150,[(15,(0,fy,R)),(16,(0,ry_,R))],2*math.pi*R,[l,D3(0,ry_+.128,R+.075)]
# ------------------------------------------------------------------ cache of finished assets
def finish(C,kind,mpc,mats,h,share=1.,cold=None,lamps=None):
    if getattr(C,'over',0)>.001:print('   LEG SHORT by',round(C.over,3))
    cull(C)
    d={};n=[]
    for lv in(2,1,0):
        Ps,Ks,Fs=[],[],[];o=0
        for P,F,M,N,w,a in C.T[lv]:
            ms=sorted(set(M.tolist()));mi={q:i for i,q in enumerate(ms)};MI=np.array([mi[q] for q in M]);K=np.stack([F.ravel(),np.repeat(MI,3)],1);u,i=np.unique(K,axis=0,return_inverse=True);i=i.ravel().reshape(-1,3);v,mm=u[:,0],u[:,1];T=np.array([[*MT[q][0],MT[q][1],MT[q][2],MT[q][3]] for q in ms])[mm]
            ww=w[v];ix=np.argsort(-ww,1,kind='stable')[:,:4];g=np.take_along_axis(ww,ix,1);g/=np.maximum(g.sum(1,keepdims=True),1e-9);g8=np.floor(g*255+.5).astype(int);g8[:,0]+=255-g8.sum(1);ix=np.where(g8>0,ix,0);nn=N[v]/np.maximum(np.linalg.norm(N[v],axis=1,keepdims=True),1e-9)
            c=np.sqrt(np.clip(T[:,:3]*a[v],0,1));Ps.append(np.c_[np.round(P[v]*8000),T[:,5],np.round(nn*127),np.round(T[:,4]*127),np.round(c*255),np.clip(np.round(T[:,3]*255),1,255),ix,g8].astype('i4'));Fs.append(i+o);o+=len(v)
        V_=np.concatenate(Ps);F=np.concatenate(Fs);K=V_.copy();K[:,4:7]=np.round(K[:,4:7]/12);K[:,8:11]=np.round(K[:,8:11]/6);K=np.ascontiguousarray(K).view([('',K.dtype)]*K.shape[1]).ravel();_,i,inv=np.unique(K,return_index=True,return_inverse=True);F=inv.ravel()[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];V_=V_[i];assert np.abs(V_[:,:3]).max()<32767 and len(V_)<65536 and (V_[:,16:20].sum(1)==255).all(),'range'
        x_=V_[F][:,:,:3].astype(float);F=F[np.linalg.norm(np.cross(x_[:,1]-x_[:,0],x_[:,2]-x_[:,0]),axis=1)>.5]   # triangles without area
        nl_=np.linalg.norm(V_[:,4:7],axis=1);k_=nl_<118
        if k_.any():   # no normal: that of the triangles, or of one triangle where two lie back to back
            x_=V_[F][:,:,:3].astype(float);fn=np.cross(x_[:,1]-x_[:,0],x_[:,2]-x_[:,0]);fn/=np.linalg.norm(fn,axis=1,keepdims=True);g_=vnorm(V_[:,:3].astype(float),F);w_=np.zeros_like(g_)
            for j in range(3):w_[F[:,j]]=fn
            g_=np.where(np.linalg.norm(g_,axis=1,keepdims=True)>.9,g_,w_);V_[k_,4:7]=np.round(g_[k_]*127)
        u_,i_=np.unique(F,return_inverse=True);F=i_.reshape(-1,3);V_=V_[u_]
        d[f'v{lv}']=V_;d[f'f{lv}']=F;n.append((len(F),len(V_)))
    P=d['v2'][:,:3]/8000;meta=dict(name=C.name,kind=kind,mpc=round(float(mpc),4),half=[round(float(v),3) for v in np.abs(P).max(0)],h=round(h,3),share=share);meta.update(dict(cold=cold) if cold else {});meta.update(dict(lamps=[[round(float(x),3) for x in l] for l in lamps]) if lamps else {})
    os.makedirs(CACHE,exist_ok=True);np.savez_compressed(CACHE+C.name+'.tmp.npz',mats=mats.astype('f4'),meta=json.dumps(meta),**d);os.replace(CACHE+C.name+'.tmp.npz',CACHE+C.name+'.npz');print('ASSET',C.name,'tris/verts',n,'kB',round((sum(24*v+6*f for f,v in n)+NF*NB*48)/1000),round(time.time()-t0,1),'s',flush=True)
ORDER=[]
def pack(names=None):
    B=[];off=0;As=[];Mt=[]
    def blob(a):
        nonlocal off
        b=a.tobytes();o=off;B.append(b);off+=len(b);q=-off%4;B.append(b'\0'*q);off+=q;return o
    have=[n for n in ORDER if os.path.exists(CACHE+n+'.npz') and (not names or n in names)]
    for n in have:
        z=np.load(CACHE+n+'.npz');a=json.loads(str(z['meta']));L=[]
        if 'cold' in a and a['cold'] not in have:del a['cold']
        for lv in(2,1,0):V_=z[f'v{lv}'];F=z[f'f{lv}'];L.append(dict(nv=len(V_),ni=int(F.size),pos=blob(V_[:,:4].astype('<i2')),nor=blob(V_[:,4:8].astype('i1')),col=blob(V_[:,8:12].astype('u1')),bid=blob(V_[:,12:16].astype('u1')),bwt=blob(V_[:,16:20].astype('u1')),idx=blob(F.astype('<u2'))))
        a['lod']=L;As.append(a);Mt.append(z['mats'])
    o=blob(np.stack(Mt).astype('<f4'));j=json.dumps(dict(frames=NF,bones=NB,mats=o,scale=1/8000,assets=As),separators=(',',':'));open(OUT+'.bin.tmp','wb').write(b''.join(B));open(OUT+'.json.tmp','w').write(j);os.replace(OUT+'.bin.tmp',OUT+'.bin');os.replace(OUT+'.json.tmp',OUT+'.json');print('PACK',len(As),'assets',round(off/1e6,2),'MB; missing',[n for n in ORDER if n not in have])
# ------------------------------------------------------------------ pictures from the written pack
class Pack:
    def __init__(s,f=OUT):
        s.d=json.load(open(f+'.json'));s.b=open(f+'.bin','rb').read();s.A={a['name']:(i,a) for i,a in enumerate(s.d['assets'])};n=s.d['frames']*s.d['bones']*12;s.M=np.frombuffer(s.b,'<f4',n*len(s.A),s.d['mats']).reshape(len(s.A),NF,NB,3,4)
    def get(s,name,lod,ph):
        i,a=s.A[name];l=a['lod'][lod];g=lambda k,t,w=4:np.frombuffer(s.b,t,l['nv']*w,l[k]).reshape(-1,w);P=g('pos','<i2');N=g('nor','i1');c=g('col','u1');b=g('bid','u1').astype(int);w=g('bwt','u1')/255.;F=np.frombuffer(s.b,'<u2',l['ni'],l['idx']).reshape(-1,3).astype(int);f=(ph%1)*NF;f0=int(f);t=f-f0;M=s.M[i,f0]*(1-t)+s.M[i,(f0+1)%NF]*t;T=np.einsum('nk,nkij->nij',w,M[b]);p=P[:,:3]*s.d['scale'];return np.einsum('nij,nj->ni',T[:,:,:3],p)+T[:,:,3],np.einsum('nij,nj->ni',T[:,:,:3],N[:,:3]/127.),(c[:,:3]/255.)**2,c[:,3]/255.,N[:,3]/127.,P[:,3],F,w,b
def scene_():
    sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=88
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices();[setattr(d,'use',d.type=='METAL') for d in pr.devices];sc.cycles.device='GPU'
    except Exception as e:print('no gpu',e)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.62,.74,.92,1);bg.inputs[1].default_value=.75
    su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.4;su.data.angle=.02;su.data.color=(1,.95,.86);bpy.context.collection.objects.link(su);su.rotation_euler=(math.radians(48),0,math.radians(-38))
    mt=bpy.data.materials.new('v');mt.use_nodes=True;nt=mt.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='col';nt.links.new(at.outputs['Color'],bs.inputs['Base Color']);nt.links.new(at.outputs['Alpha'],bs.inputs['Roughness']);am=nt.nodes.new('ShaderNodeAttribute');am.attribute_name='met';nt.links.new(am.outputs['Fac'],bs.inputs['Metallic'])
    # back faces glow pink: holes and turned triangles show
    ge=nt.nodes.new('ShaderNodeNewGeometry');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(1,0,.8,1);mx=nt.nodes.new('ShaderNodeMixShader');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]);nt.links.new(bs.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],out.inputs[0])
    gm=bpy.data.materials.new('g');gm.use_nodes=True;next(n for n in gm.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.33,.32,.30,1);me=bpy.data.meshes.new('g');me.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]);me.materials.append(gm);bpy.context.collection.objects.link(bpy.data.objects.new('g',me))
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(cam);sc.camera=cam;return sc,cam,mt
def shot(sc,cam,mt,K,items,fn,tgt,frm,fov,res):
    from mathutils import Vector as V
    ob=[]
    for name,lod,ph,pos,yaw in items:
        P,N,c,r,m,_,F,_,_=K.get(name,lod,ph);R=rz(yaw);P=P@R.T+D3(*pos,0);N=N@R.T;N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],F.tolist());at=me.color_attributes.new('col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[c,r].astype('f4').ravel());am=me.attributes.new('met','FLOAT','POINT');am.data.foreach_set('value',m.astype('f4'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.normals_split_custom_set_from_vertices(N.tolist());me.materials.append(mt);o=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(o);ob.append(o)
    cam.location=frm;cam.rotation_euler=(V(tgt)-V(frm)).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.angle=math.radians(fov);cam.data.clip_start=.02;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=fn;bpy.ops.render.render(write_still=True);[bpy.data.objects.remove(o) for o in ob]
def test(kind,names):
    K=Pack();names=names or list(K.A);sc,cam,mt=scene_();im=[];f=lambda i:f'{ROOT}/out/_mvr_{kind}_{i}.jpg';mg='magick '
    def join(tag,per):
        rows=[]
        for i in range(0,len(im),per):r=f'{ROOT}/out/_mvr_row{i}.jpg';os.system(mg+' '.join(im[i:i+per])+' +append '+r);rows.append(r)
        os.system(mg+' '.join(rows)+f' -append -quality 88 {ROOT}/out/movers_ride_{tag}.jpg');[os.remove(q) for q in im+rows];print('SHEET',tag,round(time.time()-t0,1),flush=True)
    if kind in('side','front','back','near','far'):
        lod={'near':1,'far':2}.get(kind,0);yaw=dict(side=62,front=22,back=205,near=62,far=62)[kind]
        for i,n in enumerate(names):shot(sc,cam,mt,K,[(n,lod,.10,(0,0),yaw)],f(i),(0,0,.86),(0,-4.6,1.55),25,(460,520));im.append(f(i))
        join(kind,min(6,max(3,len(names))) if len(names)>3 else len(names))
    elif kind=='phase':
        for n in names[:2]:
            for i in range(6):shot(sc,cam,mt,K,[(n,0,i/6,(0,0),90)],f(len(im)),(0,0,.84),(0,-4.6,1.3),25,(430,480));im.append(f(len(im)))
        join('phase',6)
    elif kind in('face','hand','foot','torso','legs','faceside','rear'):
        for n in names:
            i_,a=K.A[n];P,N,c,r,m,fl,F,w,b=K.get(n,0,.1);B=dict(face=3,faceside=3,hand=0,foot=8,torso=2,legs=4,rear=2)[kind];v=P[np.argmax(w,1)*0+(b[np.arange(len(b)),0])==B] if False else P[(b[:,0]==B)&(w[:,0]>.9)];yaw=dict(face=24,faceside=95,hand=35,foot=80,torso=40,legs=70,rear=200)[kind]
            if kind=='hand':v=P[(P[:,2]>.80)&(P[:,0]>.12)&(P[:,1]<-.10)&(P[:,2]<1.25)]
            if not len(v):v=P
            t=(v.min(0)+v.max(0))/2;t=rz(yaw)@t;s_=dict(face=.42,faceside=.42,hand=.42,foot=.52,torso=.85,legs=.9,rear=.95)[kind];shot(sc,cam,mt,K,[(n,0,.10,(0,0),yaw)],f(len(im)),t,t+D3(0,-1.9,.12 if kind!='hand' else .55),2*math.degrees(math.atan(s_/2/1.9)),(520,520));im.append(f(len(im)))
        join(kind,4 if len(names)>4 else len(names))
    elif kind=='line':
        for k in range(0,len(names),7):
            q=names[k:k+7];shot(sc,cam,mt,K,[(n,0,.13*i,(1.25*(i-(len(q)-1)/2),.25*(i%2)),28) for i,n in enumerate(q)],f(len(im)),(0,0,.85),(0,-7.8,1.6),17,(1900,560));im.append(f(len(im)))
        join('line',1)
# ------------------------------------------------------------------ the people.  c_* cloth; flag 3 / 4 = plain cloth that may take any colour
for n,h,f in [('tee_w','dfe0de',3),('tee_g','6f8f7c',3),('tee_n','2b3a5c',3),('tee_k','24262b',3),('tee_y','d9b45a',3),('tee_p','d8a9ab',3),('tee_b','7f9fc0',3),('polo','8794a0',3),('shirt_b','9fb7d0',3),('shirt_w','dcdeda',3),('hood_g','8b9097',3),('hood_p','6d5494',3),('blouse','cdbfae',3),('sun_','c9d3de',3),('knit','b59a7a',3),
  ('puff_n','27324d',3),('puff_k','1f2024',3),('puff_r','7c2b33',3),('puff_b','a7947a',3),('coat','3b3f47',3),('coat_c','9a7b58',3),('jean','4b6489',4),('jeand','2c3b57',4),('chino','9c8a6b',4),('trk','25272c',4),('trg','5d6168',4),('shortk','2a2d33',4),('shortb','6b6552',4),('wide','c9c0ae',4),('skirt','3f4d63',4)]:mat(n,h,.9,0,f)
for n,h,r in [('inner','d9d9d5',.9),('innerk','23252a',.9),('print','2f4a6d',.85),('trim','e6e6e2',.85),('trimk','202126',.85),('jersey','2a6fa8',.6),('jersey2','e4e6e6',.6),('lycra','16171a',.5),('bag_k','232529',.8),('bag_n','2f4a78',.8),('bag_g','56635a',.8),('bag_r','9a3b36',.8),('bag_c','c6b99c',.9),('bag_p','8d7fa8',.8),('fur','b7a58c',.95),('scarf','a8413f',.95),('scarfg','8f949a',.95),('scarfy','c9a24a',.95),('knitcap','3a4663',.95),('knitw','e2ddd2',.95),('pom','ece8de',.98),('glove','25262a',.85),('glover','7a2f38',.9),('straw','cbb283',.9),('capn','2a3550',.85),('hw','e3e5e4',.22),('hk','1b1c1f',.25),('hb','3f79a8',.24),('hp','d9a7ae',.24),('hy','eab21a',.24),('hg','6f8f86',.24),('hr','a93434',.24),('maskw','dfe6ea',.9),('maskb','8fb4d0',.9),('dv','eab21a',.62),('dv2','25262a',.7),('dbox','eab21a',.55),('dbox2','1d1e21',.6),('dbb','1f8fd6',.55),('refs','d8dbdc',.3),('bootb','5e4632',.6),('bootk','202124',.6)]:mat(n,h,r)
AS={}
def asset(share=1.,cold=None,kind='ride'):
    def d(f):AS[f.__name__]=(f,share,cold,kind);ORDER.append(f.__name__);return f
    return d
zip_=lambda m='trimk':(lambda q,P:np.where(q[:,1]<0,np.abs(q[:,0])-.0042,.05),m,.012,1)
def opened(m='inner',z0=.20,w=.55):return (lambda q,P:np.where(q[:,1]<0,np.abs(q[:,0])-(.012+w*np.clip(q[:,2]-z0,0,1)),.05),m,.016,1)
def band(z,h,m):return (lambda q,P:np.maximum(np.abs(q[:,2]-z)-h,0*z),m,None,1)
FZ=lambda a=.50,b=.03,n=8:[(0,z) for z in np.linspace(a,b,n)]
def cyc(C,b,m,H,**k):
    if C.q<1:k.setdefault('spokes',16)
    bicycle(C,b,**k);finish(C,'ride',b.mpc,pedalling(m,b,k.pop('extra',None) if 'extra' in k else getattr(C,'extra',None)),H,lamps=b.lamps,**C.kw)
def mop(C,s,m,H):finish(C,'ride',s.mpc,seated(m,WM(s),s.turns,getattr(C,'extra',None)),H,lamps=s.lamps,**C.kw)
def winter(m,puffc,trou,boot='bootk',glove_='glove',neck=None,k=.012,hem=-.12):
    """padded jacket, long trousers, boots, gloves"""
    m.trousers(trou,1.95,1.10,.016);m.shoes(boot,'soleb','boot');m.top(puffc,2,.020,.0,hem,.535,puff=k,cuff=.97);m.line(FZ(),.0052,'trimk');m.armskin(1.86,glove_,.0035)
    if neck:m.scarf(neck)
@asset(5,'ride_city_girl_cold')
def ride_city_girl(C):
    b=Bike('lady',fr='f_sky');H=1.64;m=rider(C,b,H,'f',tp=6,tc=17,seed=1);m.legskin(.45,.10);m.shoes('shoew','sole');m.trousers('shortb',.52,1.02);m.top('tee_w',.64,.016,.03,-.10);m.decal('print',.335,.05,.022);m.armskin(.42);m.head();m.hair('pony','hair0',bangs=True);m.backpack('bag_n','trimk',.128,.180,.058,.300);cyc(C,b,m,H,basket='bask',bag=('sack','bag_c'),chaincase='half')
@asset(0)
def ride_city_girl_cold(C):
    b=Bike('lady',fr='f_sky');H=1.64;m=rider(C,b,H,'f',tp=6,tc=15,look=(5,0),seed=1);winter(m,'puff_r','jeand','bootb',neck='knitw');m.head(covered=.02);m.hair('low','hair0',helmet=True,nl=20);m.cap('beanie','knitw','pom');m.backpack('bag_n','trimk',.130,.185,.060,.300);cyc(C,b,m,H,basket='bask',bag=('pack','bag_g'),chaincase='half')
@asset(2,'ride_roadster_man_cold')
def ride_roadster_man(C):
    b=Bike('old',fr='f_blk',springs=1,sm='saddb',cc='f_blk');H=1.71;m=rider(C,b,H,'m',.90,8,15,(5,0),seed=2,skin='skin1',age='o',bulk=1.05);m.trousers('chino',1.93,1.12);m.shoes('leather','leather','leather');m.top('polo',.66,.018,.03,-.09,.524);m.collar('polo');m.line([(0,z) for z in(.50,.46,.42,.39)],.007,'polo');m.armskin(.44);m.head(glasses=True,stubble=True);m.hair('side','hair3');cyc(C,b,m,H,basket='bask',bag=('tote','bag_k'),chaincase='full',guard='f_blk')
@asset(0)
def ride_roadster_man_cold(C):
    b=Bike('old',fr='f_blk',springs=1,sm='saddb',cc='f_blk');H=1.71;m=rider(C,b,H,'m',.90,8,14,(5,0),seed=2,skin='skin1',age='o',bulk=1.05);winter(m,'puff_k','trk',hem=-.10);m.head(glasses=True,stubble=True,covered=.02);m.hair('short','hair3',helmet=True,nl=0);m.cap('beanie','knitcap');m.collar('puff_k',.01);cyc(C,b,m,H,basket='bask',bag=('tote','bag_k'),chaincase='full',guard='f_blk')
@asset(4)
def ride_lady_long(C):
    b=Bike('lady',fr='f_pink',sm='saddb',grip='saddb');H=1.61;m=rider(C,b,H,'f',tp=5,tc=14,seed=4,look=(3,6),skin='skin3');m.trousers('wide',1.86,1.24,hem=.066);m.shoes('shoew','sole',c3='f_pink');m.top('blouse',2,.017,.03,-.07,.520,cuff=.96);m.line([(0,z) for z in np.linspace(.49,.06,8)],.0060,'trim');m.armskin(1.86);m.head();m.hair('long','hair1',wind=.05,bangs=False);m.sling('saddb','saddb',1);cyc(C,b,m,H,basket='pbaskb',bag=('tote','trim'),chaincase='half',guard='f_wht')
@asset(5,'ride_mtb_boy_cold')
def ride_mtb_boy(C):
    b=Bike('mtb',fr='f_blk',f2='f_blk',disc=1,rim='plas');H=1.77;m=rider(C,b,H,'m',.92,14,34,(8,0),seed=3);m.legskin(.50,.22);m.shoes('shoeb','sole',c3='trim');m.trousers('shortk',.60,1.10);m.top('tee_n',.66,.018,.04,-.09);m.decal('trim',.33,.075,.018);m.armskin(.44);m.head();m.hair('short','hair0');m.backpack('bag_k','plasg',.142,.195,.062,.290,c3='refs');cyc(C,b,m,H,rack=False,guard=None,stand=True)
@asset(0)
def ride_mtb_boy_cold(C):
    b=Bike('mtb',fr='f_blk',f2='f_blk',disc=1,rim='plas');H=1.77;m=rider(C,b,H,'m',.92,14,32,(8,0),seed=3);m.trousers('trk',1.95,1.05,.014);m.shoes('shoeb','sole',c3='trim');m.top('puff_n',2,.018,.0,-.10,.535,puff=.010,cuff=.97);m.line(FZ(),.0052,'trimk');m.armskin(1.86,'glove',.0030);m.head(mask='maskb');m.hair('short','hair0');m.hood('puff_n');m.backpack('bag_k','plasg',.142,.195,.062,.290,c3='refs');cyc(C,b,m,H,rack=False,guard=None)
@asset(1.2)
def ride_road_sport(C):
    b=Bike('road',fr='f_wht',f2='f_turq',rim='plas',pm='steel');H=1.76;m=rider(C,b,H,'m',.945,24,48,(12,0),pole=(.35,.3,-.9),seed=5,bulk=.95,skin='skin1');m.legskin(.57,.38,flag=False);m.shoes('shoew','soleb',c3='f_turq');m.trousers('lycra',.62,.90,.006,folds=.4);m.top('jersey',.60,.006,.05,-.07,.535,paint=[band(.30,.030,'jersey2'),band(.245,.008,'jersey2')],folds=.8);m.line(FZ(.50,.10,7),.0045,'trim');m.armskin(.46,flag=False);m.head(sung=True,covered=.05);m.hair('short','hair0',helmet='hat',nl=14);m.helmet('bike','hw');cyc(C,b,m,H,rack=False,guard=None,stand=False,bell=False,spokes=24)
@asset(1.5)
def ride_fold_woman(C):
    b=Bike('fold',fr='f_orange',f2='plas');H=1.63;m=rider(C,b,H,'f',tp=5,tc=15,seed=7,look=(4,0));m.trousers('trg',1.88,.98);m.shoes('leather','leather','leather');m.top('shirt_b',2,.015,.03,-.08,.520,cuff=.90);m.collar('shirt_b');m.line([(0,z) for z in np.linspace(.49,.06,8)],.0060,'shirt_b');m.armskin(1.80);m.head(glasses=True);m.hair('bob','hair1',bangs=True);m.sling('bag_c','saddb',-1);cyc(C,b,m,H,rack=False)
SY=dict(fr='f_sy',f2='plas',hw='plas',rk='plas')
@asset(3,'ride_share_yellow_cold')
def ride_share_yellow(C):
    b=Bike('share',**SY);H=1.74;m=rider(C,b,H,'m',.88,7,17,(6,0),seed=6,skin='skin1');m.trousers('jean',1.93,1.04);m.shoes('shoew','sole',c3='tee_k');m.top('tee_k',.68,.021,.02,-.10);m.decal('trim',.325,.060,.040);m.armskin(.45);m.head();m.hair('fringe','hair0');m.sling('bag_k','plasg',1);cyc(C,b,m,H,basket='pplas',rack=False,guard='plas',chaincase='full')
@asset(0)
def ride_share_yellow_cold(C):
    b=Bike('share',**SY);H=1.74;m=rider(C,b,H,'m',.88,7,16,(6,0),seed=6,skin='skin1');m.trousers('jeand',1.93,1.06);m.shoes('bootb','soleb','boot');m.top('coat',2,.026,.0,-.16,.532,r=(.064,.058,.051,.047,.041),cuff=.98);m.line(FZ(.49,-.02,8),.0055,'trimk');m.hood('coat','fur');m.armskin(1.86,'glove',.0030);m.head(covered=.02);m.hair('short','hair0',helmet=True,nl=0);m.cap('beanie','trimk');cyc(C,b,m,H,basket='pplas',rack=False,guard='plas',chaincase='full')
@asset(3)
def ride_share_blue(C):
    b=Bike('share',fr='f_sb',f2='f_wht',hw='plas',mag=1,rim='f_wht',tyre='tyre');H=1.62;m=rider(C,b,H,'f',.88,5,14,(4,-5),seed=8);m.trousers('jean',1.88,1.0);m.shoes('shoew','sole');m.top('tee_y',.60,.018,.02,-.08);m.armskin(.40);m.head(glasses=True);m.hair('bob','hair0',bangs=True);m.backpack('bag_c','saddb',.120,.165,.055,.305);cyc(C,b,m,H,basket='pf_wht',rack=False,guard='f_wht',chaincase='full')
@asset(2.5)
def ride_share_turq(C):
    b=Bike('share',fr='f_st',f2='f_st',hw='plas');H=1.78;m=rider(C,b,H,'m',.87,8,19,(7,0),seed=9,skin='skin2');m.trousers('chino',1.90,1.0);m.shoes('shoeb','soleb');m.top('shirt_b',.92,.026,.03,-.09,.522,paint=[(lambda q,P:np.where(q[:,1]<0,q[:,0],.05),'shirt_b',.030,1),opened('tee_w',.0,.075)],r=(.066,.064,.068));m.collar('shirt_b',.05);m.armskin(.70);m.head();m.hair('side','hair0');m.backpack('bag_g','trimk',.140,.200,.064,.295);cyc(C,b,m,H,basket='pplas',rack=False,guard='plas',chaincase='full')
@asset(1.5)
def ride_pair(C):
    C.q=.72;b=Bike('lady',fr='f_navy',cc='f_navy');H=1.76;m=rider(C,b,H,'m',.89,7,16,(4,0),seed=11);m.trousers('jeand',1.92,1.02);m.shoes('shoew','sole');m.top('tee_g',.66,.018,.02,-.08);m.armskin(.44);m.head();m.hair('short','hair0')
    occ=C.occ;C.occ=[];H2=1.62;X=(rz(90),D3(-.01,.565,0));C.X=X;g=Man(C,H2,'f',O=(0,.02,.815),tp=-2,tc=4,look=(2,-28),bone=PB,seed=12,skin='skin3');g.legs([D3(.075,-.385,.365),D3(-.060,-.375,.350)],(24,20),pole=(.1,-1,.5));Li=X[0].T
    g.arms(W=[g.kn[0]+D3(.02,.10,.085),Li@(m.fw((-.135,.03,.06))-X[1])],hands=[dict(f=(-.35,-1,-.15),n=(0,-.1,-1),grip='flat'),dict(f=(-1,-.55,-.05),n=(0,-1,.2),grip='hold')],pole=(.5,.6,-.7))
    g.skirt('skirt',.46,1.);g.legskin(.9,flag=False);g.shoes('shoew','sole',lace='shoew');g.top('tee_p',.60,.016,.02,-.05);g.armskin(.40,flag=False);g.head();g.hair('long','hair0',wind=.03,tailb=18);C.X=None;C.occ=occ;C.extra=carried(X,g,D3(0,.565,.75))
    cyc(C,b,m,H,chaincase='full',seatpad='trimk')
@asset(1.5)
def ride_parent(C):
    C.q=.74;b=Bike('lady',fr='f_red',cc='f_red');H=1.63;m=rider(C,b,H,'f',.88,5,13,(4,0),seed=13,bulk=1.03);m.trousers('jean',1.90,1.04);m.shoes('shoew','sole');m.top('knit',2,.018,.02,-.08,.522,rib=True);m.armskin(1.84);m.head();m.hair('low','hair1')
    occ=C.occ;C.occ=[];z=.722;y=.545;c=Man(C,1.04,'k','k',O=(0,y+.01,z+.115),tp=2,tc=6,look=(2,10),bone=PB,seed=14,skin='skin3');c.legs([D3(g*.135,y-.225,z-.115) for g in SD],(12,12),pole=(.45,-1,.7));c.arms(grips=[(D3(g*.055,y-.205,z+.245),D3(g,0,0),None) for g in SD],pole=(.5,.5,-.8));q=C.q;C.q=.52;c.trousers('tee_b',1.85,1.05);c.shoes('f_red','sole');c.top('tee_y',.72,.018,.0,-.09);c.armskin(.5,flag=False);c.head(covered=.03);c.hair('fringe','hair0',helmet=True,nl=10);c.helmet('bike','hb');C.q=q;C.occ=occ
    yb=lambda x,zz:y+.185+.13*(zz-z-.20)-4.6*x*x+.9*np.clip(x-.118,0,1);wd=lambda zz:np.interp(zz-z,[0,.12,.24,.33,.40,.47,.52],[.135,.155,.160,.142,.142,.128,.100]).astype('f4')
    def f(P):x,yy,zz=np.abs(P[:,0]),P[:,1],P[:,2];d=np.abs(yy-yb(x,zz))/np.sqrt(1+(8.*x)**2)-.0095;d=smax(d,x-wd(zz),.012);d=smax(smax(d,zz-(z+.52),.02),z-.005-zz,.01);return smin(d,rbox(np.stack([x,yy,zz],1),A(0,y+.02,z+.030),np.eye(3,dtype='f4'),(.132,.165,.020),.02),.03)
    sdf(C,f,A(-.20,y-.20,z-.03),A(.20,y+.30,z+.56),.0052,(560,170,20),'e_sl',one(17),[(lambda P:np.maximum(np.maximum(P[:,1]-yb(np.abs(P[:,0]),P[:,2])+.002,np.abs(P[:,0])-wd(P[:,2])+.020),z+.030-P[:,2]),'seatb',.03,1),(lambda P:np.maximum(np.minimum.reduce([np.maximum(np.abs(np.abs(P[:,0])-.045)-.028,np.abs(P[:,2]-z-q)-.010) for q in(.20,.28,.36)]),yb(np.abs(P[:,0]),P[:,2])-P[:,1]),'trimk',.02,2)],eps=(.02,.01,.004),maxpaint=2.4)
    for g in SD:c.lay(c.topf,[c.fw((g*(.050+.010*t),-.24,.44-.22*t)) for t in np.linspace(0,1,5)],c.fw((0,0,.3))-c.fw((0,-.2,.3)),.012,'trimk',c.wtop,.003)
    h=Hard(C,bone=17);h.tube(catm([(-.125,y-.10,z+.06),(-.110,y-.18,z+.20),(-.075,y-.205,z+.245),(.075,y-.205,z+.245),(.110,y-.18,z+.20),(.125,y-.10,z+.06)],2),.011,'f_red',(6,3,0))
    for g in SD:h.tube([(g*.125,y-.05,z+.02),(g*.155,y-.14,z-.09),(g*.150,y-.235,z-.165)],.012,'trimk',(5,3,0));h.box((g*.145,y-.235,z-.172),(.034,.062,.008),'trimk',lvs=(2,1))
    h.done();C.extra=carried((np.eye(3),np.zeros(3)),c,D3(0,y,z),0.);cyc(C,b,m,H,basket='baskw',bag=('sack','bag_r'),chaincase='full')
@asset(1.5)
def ride_elder(C):
    b=Bike('small',fr='f_purple',cc='f_purple',sm='saddb');H=1.60;m=rider(C,b,H,'f',.87,8,20,(3,0),seed=15,age='o',bulk=1.08,skin='skin1');m.trousers('trk',1.88,1.16);m.shoes('leather','soleb','leather');m.top('sun_',.95,.020,.02,-.10,.522);m.collar('sun_');m.line([(0,z) for z in np.linspace(.49,.06,8)],.0060,'trim');m.armskin(.70);m.head(glasses=True,covered=.03);m.hair('bob','hair2',helmet='hat');m.cap('straw','straw','scarf');cyc(C,b,m,H,spokes=16,basket='baskw',bag=('sack','f_lime'),chaincase='full')
# ---- e-bikes and scooters
@asset(5,'ride_ebike_man_cold')
def ride_ebike_man(C):
    s=Moped('modern','e_wh','e_bk');H=1.73;m=on_moped(C,s,H,'m',5,10,seed=16,skin='skin1',bulk=1.05);m.trousers('chino',1.92,1.04);m.shoes('shoeb','sole');m.top('polo',.66,.019,.0,-.09,.524);m.collar('polo');m.armskin(.44);m.head(covered=.03);m.hair('short','hair0',helmet=True,nl=0);m.helmet('moped','hk');moped(C,s);mop(C,s,m,H)
@asset(0)
def ride_ebike_man_cold(C):
    s=Moped('modern','e_wh','e_bk');H=1.73;m=on_moped(C,s,H,'m',5,9,seed=16,skin='skin1',bulk=1.05);m.trousers('trk',1.95,1.10,.016);m.shoes('bootk','soleb','boot');m.top('puff_k',2,.022,.0,-.11,.535,puff=.012,cuff=.97);m.line(FZ(),.0052,'trimk');m.armskin(1.86,'glove',.0035);m.collar('puff_k',.01);m.head(mask='maskw',covered=.03);m.hair('short','hair0',helmet=True,nl=0);m.helmet('moped','hk');moped(C,s,apron='quiltn');mop(C,s,m,H)
@asset(5,'ride_ebike_woman_cold')
def ride_ebike_woman(C):
    s=Moped('retro','e_mt','e_cr','seatt');H=1.62;m=on_moped(C,s,H,'f',3,7,seed=17,knee=.10,skin='skin3');m.trousers('jean',1.88,.98);m.shoes('shoew','sole',c3='f_pink');m.top('sun_',2,.024,.0,-.09,.532,cuff=1.02);m.line(FZ(),.0050,'trim');m.hood('sun_');m.armskin(1.9);m.head(mask='maskb',covered=.03);m.hair('low','hair1',helmet=True,nl=16);m.helmet('moped','hp');moped(C,s);mop(C,s,m,H)
@asset(0)
def ride_ebike_woman_cold(C):
    s=Moped('retro','e_mt','e_cr','seatt');H=1.62;m=on_moped(C,s,H,'f',3,7,seed=17,knee=.10,skin='skin3');m.trousers('jeand',1.93,1.02);m.shoes('bootb','soleb','boot');m.top('puff_b',2,.021,.0,-.14,.535,puff=.012,cuff=.97);m.line(FZ(),.0052,'trimk');m.armskin(1.86,'glover',.0035);m.scarf('scarfg');m.head(covered=.03);m.hair('low','hair1',helmet=True,nl=16);m.helmet('moped','hp');moped(C,s,apron='quiltp');mop(C,s,m,H)
@asset(4)
def ride_ebike_student(C):
    s=Moped('modern','e_gr','e_bk',boxc='e_bk');H=1.79;m=on_moped(C,s,H,'m',7,14,seed=18,back=.05);m.legskin(.5,.20);m.shoes('shoew','sole',c3='tee_n');m.trousers('shortb',.62,1.12);m.top('hood_g',2,.024,.0,-.09,.528,rib=True,r=(.064,.058,.052,.048,.042));m.hood('hood_g');m.armskin(1.86);m.head(glasses=True,covered=.03);m.hair('short','hair0',helmet=True,nl=0);m.helmet('moped','hw');moped(C,s,box='case');mop(C,s,m,H)
@asset(4)
def ride_ebike_lite(C):
    s=Moped('lite','e_cr','e_bk','seatt',rim='plas');H=1.60;m=on_moped(C,s,H,'f',4,10,seed=19,knee=.12);m.legskin(.45);m.shoes('shoew','sole');m.trousers('jean',.50,1.04);m.top('tee_p',.62,.018,.0,-.08);m.armskin(.41);m.head(covered=.04);m.hair('bob','hair0',helmet='hat');m.helmet('bike','hw');m.backpack('bag_p','trimk',.120,.170,.055,.300);moped(C,s,basket=True,mirrors=False);mop(C,s,m,H)
def courier(C,cold):
    s=Moped('modern','e_bk','e_gr',spring='refl');H=1.72;m=on_moped(C,s,H,'m',8,16,seed=20,skin='skin2',back=-.04);m.trousers('trk',1.92,1.08 if not cold else 1.16,.012 if not cold else .018);m.shoes('shoeb' if not cold else 'bootk','soleb','sneaker' if not cold else 'boot');pt=[band(.275,.013,'refs'),(lambda q,P:np.minimum(.40-.35*np.abs(q[:,0])-q[:,2],np.minimum.reduce([np.minimum(seg(P,m.S[i],m.E[i]),seg(P,m.E[i],m.W[i])) for i in(0,1)])-.088),'dv2',.022,0)]
    if not cold:m.top('dv',.70,.022,.0,-.09,.526,paint=pt);m.collar('dv2');m.line(FZ(),.0050,'dv2');m.armskin(.47,flag=False)
    else:m.top('dv',2,.026,.0,-.12,.535,puff=.008,paint=pt,cuff=.97);m.line(FZ(),.0052,'dv2');m.armskin(1.86,'glove',.0035);m.scarf('trimk')
    m.head(covered=.03,mask='maskw' if cold else None,stubble=True);m.hair('short','hair0',helmet=True,nl=0);m.helmet('moped','hy');moped(C,s,box=('dbox2','dbox'),apron='muf' if cold else None);mop(C,s,m,H)
@asset(4,'ride_delivery_cold')
def ride_delivery(C):courier(C,False)
@asset(0)
def ride_delivery_cold(C):courier(C,True)
@asset(2)
def ride_kick(C):
    gr,z,wh,p,l=kick(C);H=1.75;m=Man(C,H,'m',O=(0,.095,z+.526*H-.052),tp=4,tc=8,look=(5,0),seed=21);m.legs([D3(.030,-.135,z+m.an+.003),D3(-.035,.175,z+m.an+.003)],(0,0),pole=(.12,-1,.1),yaw=(10,26));m.arms(grips=gr,pole=(.6,.5,-.8));m.trousers('trg',1.90,1.0);m.shoes('shoew','sole',c3='tee_k');m.top('tee_b',.66,.020,-.03,-.10);m.decal('trim',.33,.05,.030);m.armskin(.44);m.head();m.hair('side','hair4');m.backpack('bag_k','plasg',.140,.205,.066,.295);finish(C,'ride',4*p,seated(m,wh,4),H,lamps=l,**C.kw)
# ---- on foot beside the bicycle
@asset(1,kind='walk')
def push_girl(C):
    b,m,mt,S_=pushing(C,1.65,'f','lady',.13,-.25,lambda b:(b.sad+b.off+D3(.0,-.09,.012),D3(-1,.25,0),D3(0,-1,-.45)),my=.02,tc=11,fr='f_turq',seed=22);m.trousers('jean',1.86,1.04);m.shoes('shoew','sole');m.top('tee_w',.62,.017,-.02,-.10);m.decal('print',.33,.045,.030);m.armskin(.41);m.head();m.hair('long','hair0',wind=.0,bangs=True);m.backpack('bag_r','trimk',.122,.175,.058,.300);bicycle(C,b,PUSHB,basket='bask',bag=('tote','bag_c'),chaincase='half',spokes=24);finish(C,'walk',S_,mt(),1.65,lamps=b.lamps,**C.kw)
@asset(1,kind='walk')
def push_boy(C):
    b,m,mt,S_=pushing(C,1.76,'m','mtb',.15,-.23,lambda b:(b.sad+b.off+D3(.0,-.09,.012),D3(-1,.25,0),D3(0,-1,-.45)),my=.02,tc=11,fr='f_orange',f2='f_blk',rim='plas',seed=23);m.trousers('trk',1.92,1.04);m.shoes('shoew','sole',c3='tee_n');m.top('hood_g',2,.022,-.02,-.10,.528,rib=True,r=(.064,.058,.052,.047,.041));m.hood('hood_g');m.armskin(1.86);m.head(glasses=True);m.hair('fringe','hair0');m.backpack('bag_n','trimk',.140,.200,.064,.295);bicycle(C,b,PUSHB,rack=False,guard=None,spokes=24);finish(C,'walk',S_,mt(),1.76,**C.kw)
# ------------------------------------------------------------------
def build(names):
    for n in names:
        f,sh,cold,kind=AS[n];qf=CACHE+'q.json';QA=json.load(open(qf)) if os.path.exists(qf) else {};Q={int(k):v for k,v in QA[n].items()} if n in QA else dict(Ctx('').Q)
        MEMO.clear()
        for it in range(4):
            MEMO['n']=0
            [bpy.data.objects.remove(o) for o in list(bpy.data.objects)];C=Ctx(n);C.Q=Q;C.flags=not cold;C.kw=dict(share=sh,cold=cold);f(C);bad=0;C.Q=dict(Q)
            Q0=dict(Q)
            for lv,g in((2,12900 if C.big else 12500),(1,2700),(0,290)):
                tot=sum(len(q[1]) for q in C.T[lv]);so=C.soft[lv]
                if (tot>g*1.03 or(tot<g*.88 and Q[lv]<.99*Ctx('').Q[lv])) and it<3:Q[lv]=float(min(Q[lv]*max((g-(tot-so))/max(so,1),.5),Ctx('').Q[lv]));Q[lv]=max(Q[lv],{2:.12,1:.22,0:.50}[lv]);bad=1
            if not any(abs(Q[l]/Q0[l]-1)>.03 for l in Q):break
        QA[n]=Q;json.dump(QA,open(qf,'w'));print('   budget',{k:round(v,2) for k,v in Q.items()})
        if os.environ.get('MV_PARTS'):
            for lv in(2,1,0):print('  lod',lv,sorted([(len(P),len(F),sorted(set(M.tolist()))[0]) for P,F,M,_,_,_ in C.T[lv]])[::-1][:16])
if __name__=='__main__':
    av=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['build']
    if av[0]=='build':build(av[1:] or ORDER)
    elif av[0]=='pack':pack(av[1:])
    elif av[0]=='test':test(av[1],av[2:])
