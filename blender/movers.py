"""Moving people, bicycles and cars for the web page: blender -b -P blender/movers.py   (MV_ONLY=person_walk_03,rider_00 for a quick test, writes mv_test.* then)
Each asset once per lod (1 near, 0 far) in a rest pose, smooth skin weights, and skin matrices for 48 phases of its cycle -> web/public/c/movers.json + movers.bin, drawn by web/movers.ts.
Feet are planted: in the stance the foot is fixed on the ground that passes below at `mpc` metres per cycle, the legs follow by inverse kinematics.  Frame: faces -y, z up.
The figures come from a_people_walk.py / a_people_ride.py / a_vehicles.py, which stay as they are (poses are patched here at run time)."""
import sys,os,math,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.environ['WEB']='1'
import bpy,numpy as np
import export_campus as E,kit,preview
import a_people_walk as W,a_people_ride as R,a_vehicles as VE
NF,NB=48,22;OUT=kit.ROOT+'/web/public/c/';ONLY=[q for q in os.environ.get('MV_ONLY','').split(',') if q];t0=time.time()
A3=lambda *a:np.array(a,float);un=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9);X_=A3(1,0,0)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rx(a):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def frame(d,ref=X_):z=un(d);x=un(ref-z*(np.asarray(ref,float)@z));return np.stack([x,np.cross(z,x),z],1)
def spline(x,y,d0,d1):
    """clamped cubic spline -> function"""
    x,y=np.array(x,float),np.array(y,float);n=len(x);h=np.diff(x);A=np.zeros((n,n));b=np.zeros(n);A[0,0]=A[-1,-1]=1;b[0],b[-1]=d0,d1
    for i in range(1,n-1):A[i,i-1:i+2]=h[i],2*(h[i]+h[i-1]),h[i-1];b[i]=3*(h[i]*(y[i]-y[i-1])/h[i-1]+h[i-1]*(y[i+1]-y[i])/h[i])
    m=np.linalg.solve(A,b)
    def f(q):i=int(np.clip(np.searchsorted(x,q)-1,0,n-2));t=(q-x[i])/h[i];return y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+y[i+1]*t*t*(3-2*t)-m[i+1]*h[i]*t*t*(1-t)
    return f
class Step:
    """path of the ankle under the pelvis over one cycle (0 = heel strike): stance pivots over heel, sole and ball on moving ground, swing is a spline"""
    def __init__(s,S,D,y0,an,heel,ball,p0,flat,off,p1,swing,toe=60):
        s.S,s.D,s.y0,s.an,s.heel,s.ball,s.toe=S,D,y0,an,heel,ball,toe;s.p=spline([0,flat,off,(off+D)/2,D],[p0,0,0,p1*.36,p1],-p0/flat,0);s.st=lambda q:s.stance(q);e=1e-3
        a,b=s.stance(D),s.stance(D-e);c,d=s.stance(0),s.stance(e);k=[D]+[q[0] for q in swing]+[1.];V=lambda i:[a[i]]+[q[i+1] for q in swing]+[c[i]]
        s.y=spline(k,V(0),(a[0]-b[0])/e,(d[0]-c[0])/e);s.z=spline(k,V(1),(a[1]-b[1])/e,min((d[1]-c[1])/e,0));s.q=spline(k,V(2),(a[2]-b[2])/e*.4,0)
    def stance(s,ph):
        p=float(s.p(ph));g=s.y0+s.S*ph   # g: where the ankle of the flat foot stands
        piv,loc=(g+s.heel,A3(0,s.heel,-s.an)) if p>0 else (g+s.ball,A3(0,s.ball,-s.an));o=rx(-p)@loc;return piv-o[1],-o[2],p
    def __call__(s,ph):
        ph%=1
        if ph<=s.D:y,z,p=s.stance(ph);toe=min(max(-p,0),s.toe)
        else:y,z,p=s.y(ph),s.z(ph),s.q(ph);toe=min(max(-p,0),s.toe)*(1-sst(s.D,s.D+.12,ph))
        return y,z,p,toe
# ------------------------------------------------------------------ skinning
def lerpw(n,pairs):
    """pairs (bone, weight array) -> dense weights"""
    w=np.zeros((n,NB))
    for b,v in pairs:w[:,b]+=v
    return w
def chain(P,a,b,c,r0=(-.03,.07),r1=(-.05,.05)):
    """limb a-b-c: share that has left the parent, share of the lower member"""
    u=un(b-a);v=un(c-b);return sst(*r0,(P-a)@u),sst(*r1,(P-b)@un(u+v)),(P-c)@v
def segd(P,a,b):d=b-a;t=np.clip((P-a)@d/(d@d),0,1);return np.linalg.norm(P-a-t[:,None]*d,axis=1)
def legs(P,J,base,soft=.03,hipr=(-.05,.11),shoe=False,one=False):
    """weights of trousers, skin and shoes; base = weights of what the hips hang on; J: joints with hip knee ankle foot frame"""
    n=len(P);D=np.stack([np.minimum(segd(P,l['hip'],l['knee']),segd(P,l['knee'],l['ankle'])) for l in J['legs']],1);s=sst(-soft,soft,D[:,0]-D[:,1])   # share of leg 1
    if one or shoe:s=np.full(n,float(s.mean()>.5))
    w=np.zeros((n,NB))
    for i,l in enumerate(J['legs']):
        up,lo,t=chain(P,l['hip'],l['knee'],l['ankle'],hipr);q=(P-l['ankle'])@l['R'];ft=np.maximum(sst(-.035,.012,t),sst(.045,.085,-q[:,1])*(q[:,2]<.035)) if not shoe else np.ones(n);toe=sst(-.018,.018,l['yb']-q[:,1])*(q[:,2]<.06);k=s if i else 1-s
        for b,v in((3+i,up*(1-lo)*(1-ft)),(5+i,up*lo*(1-ft)),(7+i,ft*(1-toe)),(9+i,ft*toe)):
            v=np.where(ft>0,v if b<7 else v,v);w[:,b]+=k*v
        w+=base*(k*(1-up)*(1-ft))[:,None]
    return w
# bones: 0 pelvis 1 chest 2 head 3,4 thigh 5,6 shank 7,8 foot 9,10 toes 11,12 upper arm 13,14 forearm 15,16 hand 17 carried bag 18,19 front of a skirt right, left 20,21 its back   (first of each pair = body's right in walkers, left in riders)
def skin4(w):
    ix=np.argsort(-w,1)[:,:4];v=np.take_along_axis(w,ix,1);v/=np.maximum(v.sum(1,keepdims=True),1e-9);q=np.floor(v*255+.5).astype(int);q[:,0]+=255-q.sum(1);ix=np.where(q>0,ix,0);return ix.astype('u1'),q.astype('u1')
def rel(pose,rest):
    """bones (R,o) posed and rest -> 3x4 skin matrices (NB,3,4)"""
    M=np.zeros((NB,3,4));M[:,:,:3]=np.eye(3)
    for b,(Q,o) in pose.items():
        Q0,o0=rest[b];A=np.asarray(Q,float)@np.asarray(Q0,float).T;M[b,:,:3]=A;M[b,:,3]=np.asarray(o,float)-A@np.asarray(o0,float)
    return M
ASS=[];BLOB=[];off=0
def blob(a):
    global off
    b=a.tobytes();o=off;BLOB.append(b);off+=len(b);q=-off%4;BLOB.append(b'\0'*q);off+=q;return o
def weld(P,N,c,fl,ids,wt):
    """triangle soup -> indexed vertices; flat positions in 1/8000 m, colours stored as square roots"""
    p=np.round(P.reshape(-1,3)*8000);assert np.abs(p).max()<32767;p=np.c_[p,fl].astype('i2');n=np.c_[np.round(N.reshape(-1,3)*127),np.zeros(len(p))].astype('i1');c=np.c_[np.round(np.sqrt(np.clip(c.reshape(-1,3),0,1))*255),np.zeros(len(p))].astype('u1')
    K=np.c_[p,np.round(n/4),np.round(c/2.),ids,wt].astype('i4');K=np.ascontiguousarray(K).view([('',K.dtype)]*K.shape[1]).ravel();_,i,inv=np.unique(K,return_index=True,return_inverse=True);F=inv.reshape(-1,3)
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];return p[i],n[i],c[i],ids[i],wt[i],F
def put(name,kind,mpc,lods,mats,**k):
    """lods {1:(P,N,c,flag,w),0:...}; mats (NF,NB,3,4)"""
    L=[]
    for lv in(1,0):
        P,N,c,fl,w=lods[lv];ids,wt=skin4(w);p,n,c,i,g,F=weld(P,N,c,fl,ids,wt);assert len(p)<65536
        L.append(dict(nv=len(p),ni=int(F.size),pos=blob(p),nor=blob(n),col=blob(c),bid=blob(i),bwt=blob(g),idx=blob(F.astype('u2'))))
    q=np.abs(lods[1][0].reshape(-1,3)).max(0);a=dict(name=name,kind=kind,mpc=round(float(mpc),4),half=[round(float(v),3) for v in q],lod=L,**k);ASS.append((a,mats.astype('f4')));check(name,lods,mats,mpc,kind);print('MOVER',name,'mpc',a['mpc'],'tris',[l['ni']//3 for l in L],'verts',[l['nv'] for l in L],round(time.time()-t0,1),'s',flush=True)
def check(name,lods,mats,mpc,kind):
    """sole on the ground and its slip against the passing ground, measured on the skinned mesh"""
    if kind in('car','bus','ride'):return
    P,_,_,_,w=lods[1];P=P.reshape(-1,3);k=w[:,7:11].sum(1)>.9;P,w=P[k],w[k];H=np.c_[P,np.ones(len(P))];Q=np.array([np.einsum('nb,bij,nj->ni',w,M,H) for M in mats]);lo=Q[...,2].min(1);sl=[]
    for i in range(NF):
        a,b=Q[i],Q[(i+1)%NF];g=(a[:,2]<lo[i]+.012)&(b[:,2]<lo[(i+1)%NF]+.012)
        if g.any() and lo[i]<.02:sl.append(np.median((b-a)[g,1])*NF-mpc)
    if os.environ.get('MV_DBG'):
        for q in(7,8):kk=w[:,q]+w[:,q+2]>.9;print('   foot',q,np.round(Q[::3,kk,2].min(1),3).tolist())
    print('  sole z',round(lo.min(),3),'..',round(lo.max(),3),'slip m/cycle median',round(float(np.median(np.abs(sl))),3),'max',round(float(np.abs(sl).max()),3))
# ------------------------------------------------------------------ walkers
REST=None;KW={};solve0=W.solve
def wjoints(b):return dict(legs=[dict(hip=l.hip,knee=l.knee,ankle=l.ankle,R=np.asarray(l.R,float),yb=-.46*b.foot) for l in b.legs])
def stepper(H,amp,kid):
    S=.735*H*(.32+.68*min(amp,1.));an=(.043*H+.012);F=.157*H+.018;D=.62;q=.85+.15*amp;y0=-S*.25;yA=S*(D-.25);h=.0405*H
    return Step(S,D,y0,an,h,-.46*F,18*q,.09,.34,-50*q,[(.74,yA*.42,an+.085*H*q,-34*q),(.87,-yA*.50,an+.030*H,4)])
def wpose(kw,ph):
    """the module's own pose at any phase, with planted feet and a smooth path of the pelvis; phase 0 = right heel strikes"""
    kw=dict(kw);amp=kw.get('amp',1.);H=kw['H'];arms={s:dict(a) for s,a in(kw.get('arms') or {}).items()}
    for s,a in arms.items():
        if 'W' not in a:a['sw']=a.get('sw',0)-math.cos(2*math.pi*(ph+(.5 if s>0 else 0)))*7
    kw['arms']=arms;kw['walk']=ph;b=solve0(**kw);st=stepper(H,amp,b.kid);z=b.hz-.024*H/1.7-.008-(.018*H/1.7*(.4+.6*amp))*math.cos(4*math.pi*(ph-.03));d=A3(-.015*math.cos(2*math.pi*(ph-.31)),0,z-b.Op[2])
    for q in('Op','Oc','Oh','neck'):setattr(b,q,getattr(b,q)+d)
    for a in b.arms:a.S,a.E,a.W=a.S+d,a.E+d,a.W+d
    legs_(b,st,ph);return b
def legs_(b,st,ph,toe=1.):
    for i,l in enumerate(b.legs):
        y,z,p,t=st(ph+(.5 if i else 0));l.hip=(b.Op+b.Rp@A3(l.s*b.hipx,0,0)).astype('f4');l.knee,l.ankle=[q.astype('f4') for q in W.ik(l.hip,np.array((l.s*.040*b.H,y,z),'f4'),b.th,b.sh,(l.s*.06,-1,.1))];l.R=W.Rz(l.s*6)@W.Rx(-p);l.toe=t*toe
def rsolve(*a,**kw):
    """rest pose used while the figure is meshed: legs apart, toes straight, free arms held away from the body"""
    KW.clear();KW.update(kw);skirt=REST=='skirt';k=dict(kw);arms={s:dict(q) for s,q in(kw.get('arms') or {}).items()}
    if kw.get('walk') is None:return solve0(*a,**kw)
    ph=.03
    for s in(-1,1):
        q=arms.setdefault(s,{})
        if 'W' not in q:q['ab']=38;q.setdefault('sw',0);q['el']=q.get('el',12)
    k['arms']=arms;k['amp']=kw.get('amp',1.)*(.30 if skirt else 1);b=wpose(k,ph)
    for l in b.legs:l.toe=0
    return b
W.solve=rsolve
def wbones(b,grip=None):
    B={0:(b.Rp,b.Op),1:(b.Rc,b.Oc),2:(b.Rh,b.Oh)}
    for i,l in enumerate(b.legs):
        x=b.Rp[:,0];T=A3(0,-.46*b.foot,-b.ank);R0=np.asarray(l.R,float);B[3+i]=(frame(l.knee-l.hip,x),l.hip);B[5+i]=(frame(l.ankle-l.knee,x),l.knee);B[7+i]=(R0,l.ankle);B[9+i]=(R0@rx(-l.toe),l.ankle+R0@T)
    for i,a in enumerate(b.arms):B[11+i]=(frame(a.E-a.S,b.Rc[:,0]),a.S);B[13+i]=(frame(a.W-a.E,a.n),a.E);B[15+i]=(np.stack([a.n,np.cross(a.f,a.n),a.f],1),a.W)
    long_=b.H*.24>getattr(b,'hem',9)*b.H;A=[]   # skirt: its front goes with the leg that is further forward, its back with the one behind, so knees never show through
    for l in b.legs:
        q=[math.degrees(math.atan2(-(v[1]-l.hip[1]),l.hip[2]-v[2])) for v in(l.knee,l.ankle)];A.append((max(q) if long_ else q[0],min(q) if long_ else q[0]))
    sm=lambda *v:4*math.log(sum(math.exp(x/4) for x in v))
    for i,l in enumerate(b.legs):B[18+i]=(rx(-sm(A[i][0],A[1-i][0]*.55,-4)),l.hip);B[20+i]=(rx(sm(-A[i][1],-A[1-i][1]*.55,-4)),l.hip)
    if grip is not None:
        a=b.arms[grip];B[17]=(rx(12*(a.E-a.S)[1]/b.ua),a.W+a.f*.085+a.n*.018)
    return B
TAG=[None];RAWT=[]
def tagged(n):
    f0=getattr(W.Figure,n)
    def f(s,*a,**k):
        o=TAG[0];TAG[0]=o or n
        try:return f0(s,*a,**k)
        finally:TAG[0]=o
    setattr(W.Figure,n,f)
for n in('umbrella','carry','phone','booklet','tote','crossbody','backpack','hat','tassel','neckfan','head','hair'):tagged(n)
_add,_poly=W.Figure.add,W.Figure.poly
def add_(s,*a,**k):p=_add(s,*a,**k);p.tag=TAG[0];p.side=(a[4] if len(a)>4 else None);return p
def poly_(s,*a,**k):_poly(s,*a,**k);s.raw[-1]=(*s.raw[-1],TAG[0])
W.Figure.add,W.Figure.poly=add_,poly_
def tris(g,lod):
    """as a_people_walk.assemble for one figure, but every triangle remembers its part: P,F,material,smooth,(tag,name),main material?"""
    lim=W.LIMIT[lod];tw_=sum(p.w for p in g.parts);raw=sum(len(r[1]) for r in g.raw);tgt=min((lim-raw)*(.93,.86)[lod],(200,2000)[lod]);cache={}
    for attempt in range(6):
        V,F,M,S,L,Q=[],[],[],[],[],[];n=0
        for i,p in enumerate(g.parts):
            if i not in cache:cache[i]=W.mesh_sdf(p.f,p.lo,p.hi,p.vox[2-lod])
            P,f=W.reduce_(*cache[i],max(int(tgt*p.w/tw_),4));m=np.full(len(f),p.mat,object);base=len(f)
            if lod:
                for q,mm,h in p.paint:P,f,m=W.bands(P,f,m,lambda X,b=g.b:W.tw(b,X),q,mm,lod) if isinstance(q,W.Bands) else W.cut(P,f,m,q,mm,h*(1+.25*attempt) if h and p.name=='head' else None,base*(1.7-.15*attempt)+3000)
            else:
                C=P[f].mean(1).astype('f4')
                for q,mm,h in p.paint:m[q(C)<0]=mm
            if len(f):V.append(P);F.append(f+n);M.append(m);S.append(np.ones(len(f),bool));L+=[(p.tag,p.name)]*len(f);Q.append(m==p.mat);n+=len(P)
        for P,f,m,flat,tag in g.raw:V.append(P);F.append(f+n);M.append(np.full(len(f),m,object));S.append(np.full(len(f),not flat));L+=[(tag,'raw')]*len(f);Q.append(np.zeros(len(f),bool));n+=len(P)
        P,f,M,S,Q=[np.concatenate(q) for q in(V,F,M,S,Q)]
        if len(f)<=lim:break
        tgt*=min(.93,(lim-raw)/max(len(f)-raw,1)*.97)
    return P,f,M,S,L,Q
def soup(P,F,M,S,lod):
    """normals and colours exactly as the static props have them"""
    me=bpy.data.meshes.new('mv');me.from_pydata(P.tolist(),[],F.tolist());ms=sorted(set(M.tolist()));[me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m)) for m in ms];d={m:i for i,m in enumerate(ms)};me.polygons.foreach_set('material_index',[d[m] for m in M]);me.polygons.foreach_set('use_smooth',S);me.update();me.set_sharp_from_angle(angle=math.radians((75,62)[lod]))
    o=bpy.data.objects.new('mv',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();assert len(me.polygons)==len(F);r=E.shaded(o);bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return r
def torso(b,P):
    z=W.tw(b,P.astype('f4'))[:,2];t=sst(0,1,np.clip((z/b.H-.55)/.15,0,1));return lerpw(len(P),[(0,1-t),(1,t)]),z
def wweights(b,P,lab,J):
    """P (n,3) vertices, lab (tag,name) of the part"""
    tag,name=lab;n=len(P);one=lambda k:lerpw(n,[(k,np.ones(n))]);H=b.H
    near=lambda f:np.argmin(np.stack([f(a) for a in b.arms],1),1)
    if tag in('hat','tassel'):return one(2)
    if tag in('head','hair') or name in('head','hair','cap'):
        k=sst(-.155*b.hs,-.075*b.hs,W.hd(b,P.astype('f4'))[:,2]*b.hs);return lerpw(n,[(2,k),(1,1-k)])
    if tag in('umbrella','phone','booklet'):i=int(np.argmin([np.linalg.norm(P-a.W,axis=1).min() for a in b.arms]));return one(15+i)
    if tag=='carry':return one(17)
    if tag=='backpack' and name!='over' or tag=='neckfan':return one(1)
    if tag=='crossbody' and name!='over':return one(0)
    if name in('tote',):return one(0)
    if name in('arm','hand'):
        i=int(np.argmin([segd(P,a.S,a.E).min()+segd(P,a.E,a.W).min() for a in b.arms]));a=b.arms[i];up,lo,t=chain(P,a.S,a.E,a.W,(-.02,.06),(-.035,.035));h=sst(-.025,.010,t);return lerpw(n,[(1,1-up),(11+i,up*(1-lo)),(13+i,up*lo*(1-h)),(15+i,up*lo*h)])
    base,z=torso(b,P)
    if name in('pants','leg'):return legs(P,J,base,one=name=='leg')
    if name=='shoe' or (name=='raw' and tag is None and np.max(np.minimum(*[np.linalg.norm(P-l['ankle'],axis=1) for l in J['legs']]))<.34 and P[:,2].max()<.25*H):return legs(P,J,base,shoe=True)
    if name in('skirt','gown'):
        dep=(b.Op[2]-P[:,2])/(.46*H);k=sst(-.06,.30,dep);s=sst(-.05*H,.05*H,P[:,0]-b.Op[0]);r=sst(-.045*H,.045*H,P[:,1]-b.Op[1]-.004*H);w=base*(1-k)[:,None]
        for j,v in((18,(1-s)*(1-r)),(19,s*(1-r)),(20,(1-s)*r),(21,s*r)):w[:,j]+=k*v
    else:w=base
    if name in('top','gown','over','vest'):
        for i,a in enumerate(b.arms):
            up,lo,t=chain(P,a.S,a.E,a.W,(-.015,.07),(-.04,.04));d=np.minimum(segd(P,a.S,a.E),segd(P,a.E,a.W));k=up*(1-sst(.046*H,.064*H,d))
            if name=='gown':dn=P-a.S;k=np.maximum(k,up*sst(.115*H,.15*H,np.abs(dn[:,0])+.098*H)*(P[:,2]>a.W[2]-.30))
            w=w*(1-k)[:,None];w[:,11+i]+=k*(1-lo);w[:,13+i]+=k*lo
    return w
def flags(M,L,Q,P,b,skins):
    """1 bare arm, 2 bare leg, 3 cloth of the top, 4 cloth of trousers or skirt"""
    f=np.zeros(len(M),int)
    for i,(m,(tag,name),main) in enumerate(zip(M,L,Q)):
        sk=m in skins
        if name in('arm',) and sk:
            c=P[i].mean(0);f[i]=1 if min((c-a.W)@un(a.W-a.E) for a in b.arms if np.linalg.norm(c-a.W)<.62*b.H)<-.012 or min(segd(P[i],a.S,a.W).min() for a in b.arms)>1 else 0
        elif name in('leg','shoe') and sk:f[i]=2
        elif name=='top' and main:f[i]=3
        elif name in('pants','skirt') and main:f[i]=4
    return f
def armflag(P,b):
    """arm skin above the wrist"""
    i=np.argmin(np.stack([np.minimum(segd(P,a.S,a.E),segd(P,a.E,a.W+a.f*.12)) for a in b.arms],1),1);t=np.stack([(P-a.W)@un(a.W-a.E) for a in b.arms],1)[np.arange(len(P)),i];e=np.stack([segd(P,a.S,a.E) for a in b.arms],1)[np.arange(len(P)),i];return (t<-.012)|(e<.05)
def walker(i):
    global REST
    name=f'person_walk_{i:02d}';out={};skirt=i in(3,8,10,11,12);REST='skirt' if skirt else 'x'
    for lv in(1,0):
        g=W.WALK[i](lv);b=g.b;b.hem=HEM.get(i,.5);kw=dict(KW);P,F,M,S,L,Q=tris(g,lv)
        if i==11:k=np.array([n!='pants' for _,n in L])|(P[F].mean(1)[:,2]<.27*b.H);F,M,S,Q,L=F[k],M[k],S[k],Q[k],[q for q,z in zip(L,k) if z]   # trousers under the gown: only the part that shows
        bp=[j for j,(t,n) in enumerate(L) if t=='backpack' and n=='backpack'];tp=[j for j,(t,n) in enumerate(L) if n=='top']
        if bp and tp:   # a small pack floats off the back in the source model: slide it on
            bi=np.unique(F[bp]);T=P[np.unique(F[tp])];B=P[bi];lo,hi=np.percentile(B[:,2],(25,75));m=np.abs(B[:,0]-b.Op[0])<.05*b.H;t=T[(np.abs(T[:,0]-b.Op[0])<.05*b.H)&(T[:,2]>lo)&(T[:,2]<hi)]
            if len(t):gap=B[m][:,1].min()-np.median(t[t[:,1]>b.Op[1]][:,1]);print('PACK',name,lv,'gap %.3f'%gap);P[bi,1]-=max(0,gap+.012)
        Ps,N,c=soup(P,F,M,S,lv);J=wjoints(b);w=np.zeros((len(F)*3,NB));f=np.zeros(len(F),int);Lk=np.array([f'{a}|{n}' for a,n in L]);sk=[m.startswith('pw_skin') for m in M];sk=np.array(sk)
        for q in dict.fromkeys(Lk.tolist()):
            t,n=[None if v=='None' else v for v in q.split('|')];k=Lk==q;ks=np.repeat(k,3)
            if n=='raw' or n in('arm','hand','leg','shoe','tote','bag'):   # several closed pieces of one name: one piece at a time
                r=R.comps(F[k],len(P))[F[k][:,0]];ix=np.where(k)[0]
                for u in np.unique(r):j=ix[r==u];w[(j[:,None]*3+np.arange(3)).ravel()]=wweights(b,Ps[j].reshape(-1,3),(t,n),J)
            else:w[ks]=wweights(b,Ps[k].reshape(-1,3),(t,n),J)
            if n=='arm':f[k]=np.where(sk[k]&armflag(Ps[k].mean(1),b),1,0)
            elif n in('leg','shoe'):f[k]=np.where(sk[k],2,0)
            elif n=='top':f[k]=np.where(Q[k],3,0)
            elif n in('pants','skirt'):f[k]=np.where(Q[k],4,0)
        out[lv]=(Ps,N,c,np.repeat(f,3),w);grip=next((0 if a[0]<0 else 1 for a in[GRIP[i]] if a),None) if i in GRIP else None;rest=wbones(b,grip)
    mats=np.array([rel(wbones(hemmed(wpose(kw,j/NF),i),grip),rest) for j in range(NF)]);S_=stepper(kw['H'],kw.get('amp',1.),kw.get('kid',0)).S;put(name,'walk',S_,out,mats,h=kw['H'])
HEM={3:.20,8:.335,10:.23,11:.165,12:.33}
def hemmed(b,i):b.hem=HEM.get(i,.5);return b
GRIP={4:(1,),7:(-1,),14:(1,)}
# ------------------------------------------------------------------ riders, joggers, people pushing a bike
RA={};ride0=R.ride
def ride_(*a,**k):RA['a'],RA['k']=a,k;return ride0(*a,**k)
R.ride=ride_
class Tag(R.Acc):
    """records which wheel a vertex belongs to"""
    def __init__(s):super().__init__();s.t=[]
    def add(s,V,F,m,sm=True):
        super().add(V,F,m,sm);t='';f=sys._getframe(1);box=0
        while f and f.f_code.co_name!='bike':
            if f.f_code.co_name=='wheel':t='r' if f.f_locals['rear'] else 'f'
            box|=f.f_code.co_name=='box';f=f.f_back
        s.t+=[t or('b' if box else '-')]*len(V)
def bikepts(q,lod):
    """{rounded position: bone tag} of the bicycle alone: r f wheels, c crank, 0/1 pedals"""
    q=dict(q);k,c,x=q.pop('kind'),q.pop('col'),q.pop('x',0);A=[]
    for d in(0,40):a=Tag();a.push(np.eye(3),(x,0,0));p=dict(q);p['crank']=q['crank']+d;R.bike(a,k,c,lod,**p);A.append(a)
    V,U=np.array(A[0].v),np.array(A[1].v);mv=np.abs(V-U).max(1)>1e-6;t=[(('0' if v[0]>x else '1') if g=='b' else 'c') if m and g in'-b' else g if g in'rf' else '-' for v,m,g in zip(V,mv,A[0].t)];return V,np.array(t)
def rbones(b,bk=None,toe=(0,0)):
    cs,_=b.at(.30);B={0:(b.Rp,b.O),1:(b.Rc,cs),2:(b.Rh,b.hc)}
    for i in(0,1):
        x=b.Rp[:,0];x=x if x[0]>0 else -x;t=un(b.feet[i]['t']);up=b.feet[i].get('u');up=un(up) if up is not None else un(np.cross(t,np.cross(A3(0,0,1),t)));up=un(up-t*(up@t));M=np.stack([np.cross(-t,up),-t,up],1);k=b.k*(1 if b.sex=='m' else .97)
        B[3+i]=(frame(b.kn[i]-b.hip[i],x),b.hip[i]);B[5+i]=(frame(b.an[i]-b.kn[i],x),b.kn[i]);B[7+i]=(M,b.an[i]);B[9+i]=(M@rx(-toe[i]),b.an[i]+M@A3(0,-.115*k,-.082*k));B[11+i]=(frame(b.el[i]-b.sh[i],x),b.sh[i]);h=un(b.wr[i]-b.el[i]);B[13+i]=(frame(h,un(b.hand[i]['s'])),b.el[i])
    return B
def rweights(b,P,comp,seated,hint=None):
    """by distance to the body's own lofted limbs"""
    n=len(P);lo=lambda f:np.concatenate([f(P[i:i+4000]) for i in range(0,n,4000)]);D=np.stack([lo(b.torso)]+[np.minimum(lo(b.up[i]),lo(b.fo[i])) for i in(0,1)]+[np.minimum(lo(b.th[i]),lo(b.shn[i])) for i in(0,1)],1)
    for i in(0,1):
        a=b.an[i];t=un(b.feet[i]['t']);D[:,3+i]=np.minimum(D[:,3+i],segd(P,a-A3(0,0,0),a+t*.14*b.k)-.055);e=b.wr[i]+un(b.hand[i]['d'])*.10;D[:,1+i]=np.minimum(D[:,1+i],segd(P,b.wr[i],e)-.045)
    s=b.spine(P);t=sst(.02,.36,s);w0=lerpw(n,[(0,1-t),(1,t)]);hd=sst(.50,.56,s);h=np.linalg.norm(P-b.hc,axis=1)<.17*b.hs/1;hd=np.where(h,sst(-.15,-.07,((P-b.hc)@b.Rh)[:,2]),0)
    J=dict(legs=[dict(hip=b.hip[i],knee=b.kn[i],ankle=b.an[i],R=rbones(b)[7+i][0],yb=-.115*b.k) for i in(0,1)]);wl=legs(P,J,w0,hipr=(-.04,.12))
    kl=np.zeros(n);W_=np.zeros((n,NB))
    for c in np.unique(comp):
        k=comp==c;d=D[k];m=np.argmin(d,1);leg=(m>=3).mean();arm=((m==1)|(m==2)).mean();zz=P[k];ax=np.minimum(*[np.linalg.norm(zz-b.an[i],axis=1) for i in(0,1)])
        if seated and ax.max()>.27*b.k and (np.median(d.min(1))>.05 or zz[:,1].mean()<-.42 and zz[:,2].mean()>.68 and leg>.4):W_[k]=lerpw(k.sum(),[(0,np.ones(k.sum()))]);continue   # bag in the basket
        if ax.max()<.27*b.k and leg>.5:W_[k]=legs(zz,J,w0[k],shoe=True);continue
        if np.linalg.norm(zz.mean(0)-b.hc)<.13 and hd[k].mean()>.4:q=hd[k];W_[k]=lerpw(k.sum(),[(2,q),(1,1-q)]);continue
        if leg>.62:W_[k]=wl[k];continue
        if hint is not None and hint(zz):W_[k]=lerpw(k.sum(),[(1,np.ones(k.sum()))]);continue
        a=np.zeros((k.sum(),NB));tot=np.zeros(k.sum())
        w=w0[k].copy();lg=sst(.02,-.02,d[:,3:].min(1)-d[:,:3].min(1))*(.35 if leg<.4 else 1);w=w*(1-lg)[:,None]+wl[k]*lg[:,None]
        for i in(0,1):
            up,lw,_=chain(zz,b.sh[i],b.el[i],b.wr[i],(-.02,.07),(-.035,.035));q=sst(.016,-.016,d[:,1+i]-np.minimum(d[:,0],d[:,2-i]))*up;w=w*(1-q)[:,None];w[:,11+i]+=q*(1-lw);w[:,13+i]+=q*lw
        W_[k]=w
    return W_
def rsoup(D,lod):
    """parts of a cached figure -> soup with material names and parts"""
    P,N,c,M,Cm=[],[],[],[],[];n=0
    for v,f,m,s in D:
        v=np.array(v,float);T=[]
        for q in f:q=[int(i) for i in q];T+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]
        T=np.array(T);x=v[T];T=T[np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>1e-10]
        _,ix=np.unique(np.round(v,5),axis=0,return_inverse=True);ix=ix.ravel();lab=R.comps(ix[T],ix.max()+1)[ix[T][:,0]]
        k=np.zeros(len(T));ps,ns,cs=soup2(v,T,m,s);P.append(ps);N.append(ns);c.append(cs);M+=[m]*len(T);Cm.append(lab+n);n+=ix.max()+1
    return np.concatenate(P),np.concatenate(N),np.concatenate(c),np.array(M,object),np.concatenate(Cm)
def soup2(v,T,m,s):
    x=v[T];fn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
    if s:q=np.zeros_like(v);[np.add.at(q,T[:,i],fn) for i in range(3)];N=q[T]
    else:N=np.repeat(fn[:,None],3,1)
    N=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-12);return x,N,np.broadcast_to(np.asarray(E.colour(m),float),(len(T),3,3)).copy()
def figure2(name,spec,kind,mpc,poser,toe=None):
    D=R.make(name,spec);ppl,bikes,B_=spec();b,p=ppl[0];ra=(RA.get('a'),dict(RA.get('k',{})));out={};top=p['top'].get('mat');bot=p['bottom'].get('mat');sk=R.C(R.SKIN[p.get('skin',0)],.55);cen={}
    for lv in(1,0):
        P,N,c,M,comp=rsoup(D[lv],lv);n=len(P);V=P.reshape(-1,3);bone=np.full(n*3,'',object)
        for q in bikes:
            BV,t=bikepts(q,lv);key={tuple(k):g for k,g in zip(np.round(BV,4).tolist(),t)};bone=np.array([key.get(tuple(k),'') for k in np.round(V,4).tolist()],object)
            if lv:cen={g:(BV[t==g].min(0)+BV[t==g].max(0))/2 for g in'rf'}
        isb=np.array([all(bone[i*3+j]!='' for j in range(3)) for i in range(n)]);w=np.zeros((n*3,NB));per=np.repeat(~isb,3);cv=np.repeat(comp,3)
        pack=lambda z:any(not callable(q) and q[0]=='backpack' for q in p.get('after',[])) and np.ptp(z[:,2])<.55 and ((z.mean(0)-b.at(.27)[0])@b.at(.27)[1][:,1])<-.10
        w[per]=rweights(b,V[per],cv[per],bool(bikes),pack)
        f=np.zeros(n,int);pc=P.mean(1)
        if bikes and kind=='ride':
            w[per]=w[per];q=w[:,[1,2,11,12,13,14,15,16]].sum(1);w[:,0]+=q;w[:,[1,2,11,12,13,14,15,16]]=0;w[:,7:9]+=w[:,9:11];w[:,9:11]=0   # the body of a rider keeps still above the hips; 9 10 11 = crank, front wheel, rear wheel
            WB={'c':9,'f':10,'r':11,'0':7,'1':8,'-':0}
        else:WB={'c':15,'f':15,'r':16,'0':15,'1':15,'-':15};
        for i in np.where(isb)[0]:
            for j in range(3):g=bone[i*3+j];w[i*3+j]=0;w[i*3+j,WB[g] if lv or g not in'rf' else WB['-']]=1
        for i in np.where(~isb)[0]:
            m=M[i];m=m[0] if isinstance(m,tuple) else m
            if m==sk:
                x=pc[i];dl=min(min(np.linalg.norm(x-b.an[k]) for k in(0,1)),*[segd(x[None],b.hip[k],b.kn[k])[0] for k in(0,1)],*[segd(x[None],b.kn[k],b.an[k])[0] for k in(0,1)]);da=[min(segd(x[None],b.sh[k],b.el[k])[0],segd(x[None],b.el[k],b.wr[k]+un(b.hand[k]['d'])*.12)[0]) for k in(0,1)];k=int(np.argmin(da))
                if np.linalg.norm(x-b.hc)<.16 or b.spine(x[None])[0]>.47 and da[k]>.05:continue
                if dl<min(da):f[i]=2
                elif (x-b.wr[k])@un(b.wr[k]-b.el[k])<-.012:f[i]=1
            elif m==top:f[i]=3
            elif m==bot:f[i]=4
        rb=rbones(b);kk=b.k*(1 if b.sex=='m' else .97)   # thinned shoe uppers hang below their soles: push them up into the sole
        for i in(0,1):
            j=(w[:,7+i]+(w[:,9+i] if kind!='ride' else 0)>.8)&per;Q,o=rb[7+i];q=(V[j]-o)@Q;q[:,2]=np.maximum(q[:,2],-.083*kk);V[j]=q@Q.T+o
        P=V.reshape(-1,3,3);out[lv]=(P,N,c,np.repeat(f,3),w)
    lamps={}
    if kind=='ride':
        BV,t=bikepts(bikes[0],1);v=BV[(np.abs(BV[:,0])<.2)&(BV[:,2]>.70)&(BV[:,2]<1.0)&(t=='-')];q=v[v[:,1].argmin()];sd=B_['saddle'];spots=[(A3(0,q[1]-.018,min(q[2],.90)),(.95,.95,.9),8,-1),(A3(0,sd[1]+.055,sd[2]-.115),(.32,.012,.012),9,1)];lamps=dict(lamps=[np.round(z[0],3).tolist() for z in spots])
        for lv in(1,0):
            P,N,c,f,w=out[lv];r=.020 if lv else .030
            for o,col,fl,sg in spots:
                C=np.array([o+A3(x*r,y*r*.8,z*r) for x,y,z in((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]);Q=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)];Q=Q if lv else [Q[0] if sg<0 else Q[2]]
                T=C[[i for q in Q for i in(q[0],q[1],q[2],q[0],q[2],q[3])]].reshape(-1,3,3);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True);face=np.repeat(n[:,1]*sg>.9,3);wq=np.zeros((len(T)*3,NB));wq[:,0]=1
                P=np.concatenate([P,T]);N=np.concatenate([N,np.repeat(n[:,None],3,1)]);c=np.concatenate([c,np.where(face.reshape(-1,3,1),np.array(col),.02)*np.ones((len(T),3,3))]);f=np.concatenate([f,np.where(face,fl,0)]);w=np.concatenate([w,wq])
            out[lv]=(P,N,c,f,w)
    rest,poses=poser(b,ra,cen,bikes);mats=np.array([rel(q,rest) for q in poses]);put(name,kind,mpc,out,mats,h=b.H,**lamps)
WHEEL=.33
def rider(i):
    def poser(b,ra,cen,bikes):
        def B(b,cr,th):
            q=rbones(b);r={0:(np.eye(3),A3(0,0,0)),**{k:q[k] for k in range(3,9)}};r[9]=(rx(cr),bb);r[10]=(Af@rx(th)@Af.T,cen['f']);r[11]=(rx(th),cen['r']);return r
        bb=A3(0,.085,.275);st=math.radians(bikes[0].get('steer',0));ax=A3(0,math.cos(math.radians(69)),math.sin(math.radians(69)));K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);Af=np.eye(3)+math.sin(st)*K+(1-math.cos(st))*K@K
        a,k=ra;c0=a[3];P=[]
        for j in range(NF):t=360*j/NF;q,_=ride0(*a[:3],c0-t,*a[4:],**k);P.append(B(q,t,2*t))
        return B(b,0,0),P
    figure2(f'rider_{i:02d}',lambda:R.rider(i),'ride',2*2*math.pi*WHEEL,poser)
def bodycycle(b,step,z,lean,arms,ph,hipx=.055,yaw=5,toes=1):
    """Body at a phase; leg 0 is the left one here, phase 0 = left heel strikes"""
    k=b.k;F=[];T=[]
    for i,sg in enumerate((1,-1)):
        y,zz,p,t=step(ph+(.5 if i else 0));q=rx(-p)@A3(0,-1,0);u=rx(-p)@A3(0,0,1);F.append(dict(a=A3(b.O[0]+hipx*sg*k,b.O[1]+y,zz),t=q,u=u,pole=(.04*sg,-1,.25)));T.append(t*toes)
    c=math.cos(2*math.pi*ph);O=A3(b.O[0]+.010*math.cos(2*math.pi*(ph-.2)),b.O[1],z(ph));q=R.Body(b.H,b.sex,b.g,O,R.rot(lean[0],-yaw*c),R.rot(lean[1],yaw*1.5*c if arms else lean[2]),R.rot(lean[3],lean[4]),b.hand if not arms else arms(ph,O),F);return q,T
def jogger(i):
    H,sex=((1.75,'m'),(1.63,'f'),(1.70,'m'),(1.66,'f'))[i];k=H/1.72;lean=(9,8,7,10)[i];S=2.02*k;an=.082*k;Y=lambda p:-.27*k+S*p;D=.36
    st=Step(S,D,-.265*k,an,.045*k,-.115*k,7,.05,.15,-48,[(.47,.52*k,.40*k,-86),(.60,.36*k,.55*k,-88),(.74,-.02*k,.44*k,-40),(.87,-.33*k,.26*k,2)])
    def arms(ph,O):
        c=O+R.rot(lean)[:,2]*.47*k;h=[]
        for sd in(1,-1):
            u=.5+.5*math.cos(2*math.pi*(ph+(.5 if sd>0 else 0)-.02));w=c+((A3(.135*sd,-.30,-.115)*u+A3(.225*sd,.085,-.255)*(1-u))+A3(.03*sd,0,-.03)*4*u*(1-u))*k;d=un(A3(-.28*sd,-.72,.62)*u+A3(-.02*sd,-.90,-.25)*(1-u));h.append(R.HH(w,d,(-sd*.9,.25,-.1),sd,pole=(.45*sd,.8,-.65)))
        return h
    z=lambda ph:(.858+.026*math.cos(4*math.pi*(ph-.43)))*k
    def poser(b,ra,cen,bikes):
        P=[]
        for j in range(NF):q,t=bodycycle(b,st,z,(lean*.8,lean,0,3,0),arms,j/NF);P.append(rbones(q,toe=t))
        return rbones(b),P
    figure2(f'jog_{i:02d}',lambda:R.jog(i),'jog',S,poser)
def pusher(i):
    H=(1.73,1.63)[i];k=H/1.72;S=6/9*2*math.pi*WHEEL;an=.082*k   # wheels have nine equal spokes: two thirds of a turn per cycle closes the loop
    st=Step(S*1.0,.62,-S*.25,an,.045*k,-.115*k,17,.09,.34,-46,[(.74,S*.155,an+.14*k,-32),(.87,-S*.185,an+.05*k,4)]);z=lambda ph:(.858-.016*math.cos(4*math.pi*(ph-.03)))*k
    def poser(b,ra,cen,bikes):
        x=lambda q,t,th:(lambda B:{**{n:v for n,v in B.items() if n<15},15:(np.eye(3),A3(0,0,0)),16:(rx(th),cen['r']),17:(rx(th),cen['f'])})(rbones(q,toe=t));P=[]
        for j in range(NF):q,t=bodycycle(b,st,z,(3,8,6,7,8 if i else -4),None,j/NF,.07,4);P.append(x(q,t,240*j/NF))
        return x(b,(0,0),0),P
    figure2(f'push_bike_{i:02d}',lambda:R.push(i),'walk',S,poser)
# ------------------------------------------------------------------ vehicles
CARS=['car_sedan_white','car_sedan_black','car_sedan_silver','car_sedan_blue','car_sedan_red','car_suv_white','car_suv_black','car_hatch_white','car_van_white','ev_hatch_green','campus_bus','trike_cargo_teal']
def vehicle(name):
    lamp={};out={};WH=[];w0=VE.wheel
    def wh(b,x,y,r,w,sg,lod,*a,**k):
        if lod:WH.append((y,r));
        return w0(b,x,y,r,w,sg,lod,*a,**k)
    VE.wheel=wh
    for lv in(1,0):
        o=VE.ASSETS[name](lv);bpy.context.view_layer.update();a=E.arrays(o);P,N,c=E.shaded(o);M=a[3];w=np.zeros((len(P)*3,NB));w[:,0]=1
        if lv:
            S=sorted(set((round(y,3),round(r,3)) for y,r in WH));L=P[...,1];dy=None
            for h in np.arange(1.,4.,.005):   # the module centres the length; find the shift from the tyres
                t=np.array([str(m)=='v_tyre' for m in M]);q=P[t].reshape(-1,3);e=min(abs(q[:,1].min()-(S[0][0]-S[0][1]-h)),9);dy=(e,h) if dy is None or e<dy[0] else dy
            ax=[(y-dy[1],r) for y,r in S];wm=np.isin(M.astype(str),['v_tyre','v_alloy','v_alloydark','v_steel'])
            for j,(y,r) in enumerate(ax[:2]):k=wm&(np.hypot(P[...,1]-y,P[...,2]-r).max(1)<r*1.03);ks=np.repeat(k,3);w[ks]=0;w[ks,1+j]=1;print('  axle',round(y,3),r,int(k.sum()),'tris')
        ms=M.astype(str);cy=P[...,1].mean(1);f=np.where(np.isin(ms,['v_lamp','v_lampin','v_led'])&(cy<0),6,np.where(np.isin(ms,['v_lampred','v_lampred2'])&(cy>0),7,0));out[lv]=(P,N,c,np.repeat(f,3),w);bpy.data.objects.remove(o)
        if lv:
            for q in(6,7):
                v=P[f==q].reshape(-1,3);v=v[(v[:,0]>.25)|(np.abs(v[:,0]).max()<.25)] if len(v) else np.zeros((1,3));a,b=v.min(0),v.max(0);lamp[q]=[round(float(z),3) for z in((a[0]+b[0])/2,a[1] if q==6 else b[1],(a[2]+b[2])/2)]
    VE.wheel=w0;rest={0:(np.eye(3),A3(0,0,0)),1:(np.eye(3),A3(0,ax[0][0],ax[0][1])),2:(np.eye(3),A3(0,ax[1][0],ax[1][1]))};mats=np.array([rel({0:rest[0],1:(rx(360*j/NF),rest[1][1]),2:(rx(360*j/NF*ax[0][1]/ax[1][1] if abs(ax[0][1]-ax[1][1])<1e-3 else 360*j/NF),rest[2][1])},rest) for j in range(NF)])
    put(name,'bus' if 'bus' in name else 'car',2*math.pi*ax[0][1],out,mats,h=float(out[1][0][...,2].max()),axles=[round(float(q[0]),3) for q in ax],lamps=[lamp[6],lamp[7]])
# ------------------------------------------------------------------
def main():
    preview.reset();jobs=[(f'person_walk_{i:02d}',lambda i=i:walker(i)) for i in range(16)]+[(f'push_bike_{i:02d}',lambda i=i:pusher(i)) for i in(0,1)]+[(f'jog_{i:02d}',lambda i=i:jogger(i)) for i in range(4)]+[(f'rider_{i:02d}',lambda i=i:rider(i)) for i in range(10)]+[(n,lambda n=n:vehicle(n)) for n in CARS if n in VE.ASSETS]
    for n,f in jobs:
        if ONLY and n not in ONLY:continue
        f()
    fn=OUT+('mv_test' if ONLY else 'movers');mt=np.stack([m for _,m in ASS]);o=blob(mt.astype('<f4'));json.dump(dict(frames=NF,bones=NB,mats=o,scale=1/8000,assets=[a for a,_ in ASS]),open(fn+'.json','w'),separators=(',',':'))
    open(fn+'.bin','wb').write(b''.join(BLOB));print('MOVERS',len(ASS),'assets',round(off/1e6,2),'MB',round(time.time()-t0,1),'s')
if __name__=='__main__':main()
