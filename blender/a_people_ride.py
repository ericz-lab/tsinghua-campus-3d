"""People who are not simply standing: cyclists, people sitting on the lawn or on a bench, joggers, two pushing a bike.
Body = signed distance fields around a posed skeleton (lofted anatomical sections, smooth unions), meshed with surface nets.  Clothes = looser fields over the same
skeleton, cut open at neck, sleeves and hems, then draped for ~30 frames with Blender's cloth solver.  Skeleton measures: GB/T 10000-2023 (research/people.md 7).
Frame: faces -y, z up, the person's LEFT is +x.  ASSETS[name](lod) -> one object.  Draped meshes are cached in out/people_ride_cache (safe to delete, rebuilt in ~10 s per person)."""
import bpy,math,os,hashlib,pickle
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import kit
from kit import PLAIN,mat,ROOT
A3=lambda *a:np.array(a,float)
def nrm(v):v=np.asarray(v,float);return v/max(np.linalg.norm(v),1e-9)
def lin(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def C(h,r=.85,m=0):
    """plain material from an sRGB hex"""
    n=f'pr_{h}_{int(r*100)}'+('m' if m else '')
    PLAIN.setdefault(n,(tuple(lin(int(h[i:i+2],16)/255) for i in(0,2,4)),r,m));return n
# ------------------------------------------------------------------ rotations, fields, meshing
def rot(p=0,y=0,r=0):
    """columns X (left), F (front), U (up). p>0 leans forward, y>0 turns to the person's left, r>0 tips to the left"""
    p,y,r=map(math.radians,(p,y,r));X,F,U=A3(1,0,0),A3(0,-1,0),A3(0,0,1)
    def ax(k,a):
        k=nrm(k);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
    return ax((0,0,1),y)@ax((1,0,0),p)@ax((0,1,0),r)@np.stack([X,F,U],1)
def orth(M):
    U=nrm(M[:,2]);X=nrm(M[:,0]-U*(M[:,0]@U));return np.stack([X,np.cross(X,U),U],1)   # F = X x U  (left-handed person frame: X left, F front)
def lerpR(A,B,t):return orth(A*(1-t)+B*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ell(p,c,r):
    q=p-np.asarray(c,float);l=np.linalg.norm(q,axis=1)+1e-9;k=np.linalg.norm(q/np.asarray(r,float),axis=1)+1e-9;return l*(1-1/k)
def cone(p,a,b,ra,rb):
    a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;t=np.clip((p-a)@d/(d@d),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1)-(ra+(rb-ra)*t)
class Loft:
    """sections (half width w, front f, back b) along a curve of centres with axes X, F"""
    def __init__(s,c,X,F,S,w,f,b=None,n=2.2,end=.7):
        s.c=np.asarray(c,float);N=len(s.c);s.X=np.broadcast_to(X,(N,3)).astype(float);s.F=np.broadcast_to(F,(N,3)).astype(float)
        d=np.gradient(s.c,axis=0);s.T=d/np.linalg.norm(d,axis=1,keepdims=True);s.L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(s.c,axis=0),axis=1))])
        S=np.asarray(S,float);s.S=S;s.w,s.f=[np.asarray(q,float) for q in(w,f)];s.b=s.f if b is None else np.asarray(b,float);s.n=n;s.end=end
    def par(s,p):
        i=np.empty(len(p),int)
        for a in range(0,len(p),150000):
            q=p[a:a+150000];i[a:a+150000]=np.argmin((s.c**2).sum(1)[None]-2*q@s.c.T,1) if len(s.c)>2 else 0
        if len(s.c)==2:return (p-s.c[0])@s.T[0],i
        return s.L[i]+((p-s.c[i])*s.T[i]).sum(1),i
    def __call__(s,p,g=0):
        """distance; g = extra girth"""
        l,i=s.par(p);t=np.clip(l,0,s.L[-1]);a=l-t;c=np.stack([np.interp(t,s.L,s.c[:,k]) for k in range(3)],1);q=p-c
        X=np.stack([np.interp(t,s.L,s.X[:,k]) for k in range(3)],1);F=np.stack([np.interp(t,s.L,s.F[:,k]) for k in range(3)],1)
        u=np.abs((q*X).sum(1));v=(q*F).sum(1);w,f,b=[np.interp(t/s.L[-1],s.S,z)+g for z in(s.w,s.f,s.b)];h=np.where(v>0,f,b);v=np.abs(v);re=np.minimum(w,h)*s.end
        k=((u/w)**s.n+(v/h)**s.n+(np.abs(a)/re)**s.n)**(1/s.n)+1e-9;return np.sqrt(u*u+v*v+a*a+1e-12)*(1-1/k)
    def box(s,g=0):r=max(s.w.max(),s.f.max(),s.b.max())+g;return s.c.min(0)-r,s.c.max(0)+r
def nets(f,lo,hi,h,it=2):
    """surface nets on a narrow band; returns vertices, quads (outward)"""
    st=4;H=h*st;n=np.maximum(np.ceil((np.asarray(hi)-lo)/H).astype(int),1);lo=np.asarray(lo,float)
    def grid(n,h):return np.stack(np.meshgrid(*[lo[k]+h*np.arange(n[k]+1) for k in range(3)],indexing='ij'),-1)
    D=f(grid(n,H).reshape(-1,3)).reshape(n+1);A=np.abs(D);m=np.full(n,9.)
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):m=np.minimum(m,A[i:n[0]+i,j:n[1]+j,k:n[2]+k])
    m=m<H*1.7;N=n*st;M=np.zeros(N+1,bool);R=m.repeat(st,0).repeat(st,1).repeat(st,2)
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):M[i:N[0]+i,j:N[1]+j,k:N[2]+k]|=R
    G=D[:-1,:-1,:-1].repeat(st,0).repeat(st,1).repeat(st,2);G=np.pad(G,((0,1),)*3,mode='edge');ix=np.argwhere(M);G[M]=f(lo+ix*h)
    s=G<0;cnt=np.zeros(N,int);cs=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)];sl=lambda c:tuple(slice(c[q],N[q]+c[q]) for q in range(3))
    for c in cs:cnt+=s[sl(c)]
    ac=(cnt>0)&(cnt<8);I=np.argwhere(ac);idx=np.full(N,-1);idx[ac]=np.arange(len(I));P=np.zeros((len(I),3));w=np.zeros(len(I))
    for c in cs:
        for ax in range(3):
            if c[ax]:continue
            e=list(c);e[ax]=1;a=G[tuple((I+c).T)];b=G[tuple((I+e).T)];x=(a<0)!=(b<0);t=np.where(x,a/np.where(x,a-b,1),0);q=np.array(c)+t[:,None]*np.eye(3)[ax];P[x]+=q[x];w[x]+=1
    V=lo+(I+P/w[:,None])*h;Q=[]
    for ax in range(3):
        o=[k for k in range(3) if k!=ax];s0=[slice(None)]*3;s1=[slice(None)]*3;s0[ax]=slice(0,-1);s1[ax]=slice(1,None);x=np.argwhere(s[tuple(s0)]!=s[tuple(s1)])
        ok=(x[:,o[0]]>0)&(x[:,o[1]]>0)&(x[:,o[0]]<N[o[0]])&(x[:,o[1]]<N[o[1]]);x=x[ok];e0,e1=np.eye(3,dtype=int)[o[0]],np.eye(3,dtype=int)[o[1]]
        q=np.stack([idx[tuple((x-d).T)] for d in(e0+e1,e1,0*e0,e0)],1);ins=s[tuple(x.T)];fl=ins if ax!=1 else ~ins;q=np.where(fl[:,None],q,q[:,::-1]);Q.append(q)
    Q=np.concatenate(Q);Q=Q[(Q>=0).all(1)]
    for _ in range(it):
        e=h*.35;d0=f(V);g=np.stack([f(V+e*np.eye(3)[k])-f(V-e*np.eye(3)[k]) for k in range(3)],1)/(2*e);g2=(g*g).sum(1);V=V-np.clip(d0/np.maximum(g2,.2),-h*.6,h*.6)[:,None]*g
    return V,Q
def bbox(L,pad=.02):lo=np.min([q[0] for q in L],0)-pad;hi=np.max([q[1] for q in L],0)+pad;return lo,hi
def tri(F):
    F=np.asarray(F);return F if F.shape[1]==3 else np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def compact(V,F):
    u,i=np.unique(F,return_inverse=True);return V[u],i.reshape(F.shape)
def split(V,F,s):
    """cut triangles along s=0. Returns V, F_inside (s<0), F_outside"""
    F=tri(F);s=np.where(np.abs(s)<1e-7,1e-7,s).copy();ng=s[F]<0;c=ng.sum(1);E={};NV=[];n0=len(V);A_=[F[c==3]];B_=[F[c==0]];ia,ib=[],[]
    def cut(a,b):
        k=(a,b) if a<b else (b,a)
        if k not in E:t=s[k[0]]/(s[k[0]]-s[k[1]]);E[k]=n0+len(NV);NV.append(V[k[0]]*(1-t)+V[k[1]]*t)
        return E[k]
    for q,g in zip(F[(c==1)|(c==2)].tolist(),ng[(c==1)|(c==2)]):
        k=int(np.argmax(g)) if g.sum()==1 else int(np.argmin(g));a,b,d=q[k],q[(k+1)%3],q[(k+2)%3];x,y=cut(a,b),cut(a,d);one=[[a,x,y]];two=[[x,b,d],[x,d,y]]
        (ia if g[k] else ib).extend(one);(ib if g[k] else ia).extend(two)
    f=lambda l,m:np.concatenate([l[0],np.array(m,int).reshape(-1,3)]);return (np.concatenate([V,np.array(NV)]) if NV else V),f(A_,ia),f(B_,ib)
def tobj(V,F,name='tmp',coll=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],[tuple(map(int,q)) for q in F]);o=bpy.data.objects.new(name,me);(coll or bpy.context.collection).objects.link(o);return o
def drop(o):me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
def getm(o,dg):
    e=o.evaluated_get(dg);me=e.to_mesh();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();return v.reshape(-1,3),t.reshape(-1,3)
def deci(V,F,n,keep=None):
    """collapse to about n triangles; keep = weight 0..1 of vertices to spare"""
    F=tri(F)
    if len(F)<=n:return V,F
    o=tobj(V,F);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F)
    if keep is not None:
        g=o.vertex_groups.new(name='k')
        for i,w in enumerate(keep):
            if w>0:g.add([i],float(w),'REPLACE')
        m.vertex_group='k';m.invert_vertex_group=True
    dg=bpy.context.evaluated_depsgraph_get();r=getm(o,dg);drop(o);return r
def comps(F,n):
    """vertex component labels"""
    l=np.arange(n)
    while 1:
        m=l[F].min(1);k=l.copy();np.minimum.at(k,F.ravel(),np.repeat(m,F.shape[1]));k=k[k]
        if (k==l).all():return l
        l=k
def drape(V,F,pin,col,frames=28,grow=.05,bend=.4,mass=.18,floor=None,stiff=12):
    """cloth solver on a scratch scene"""
    sc=bpy.data.scenes.new('drape');sc.frame_start=1;sc.frame_end=frames+1;sc.gravity=(0,0,-9.81);cc=sc.collection;ob=[]
    try:
        c=tobj(*col,'body',cc);ob.append(c);c.modifiers.new('c','COLLISION');c.collision.thickness_outer=.003;c.collision.thickness_inner=.03;c.collision.cloth_friction=12
        if floor is not None:
            y0=-2 if floor<.1 else -.20;g=tobj([(-2,y0,floor),(2,y0,floor),(2,2,floor),(-2,2,floor)],[(0,1,2,3)],'floor',cc);ob.append(g);g.modifiers.new('c','COLLISION');g.collision.thickness_outer=.003
        o=tobj(V,F,'cloth',cc);ob.append(o);gr=o.vertex_groups.new(name='p')
        for i in np.nonzero(pin>0)[0]:gr.add([int(i)],float(pin[i]),'REPLACE')
        m=o.modifiers.new('k','CLOTH');s=m.settings;s.quality=6;s.mass=mass;s.tension_stiffness=s.compression_stiffness=stiff;s.shear_stiffness=stiff*.4;s.bending_stiffness=bend;s.tension_damping=s.compression_damping=8;s.shear_damping=6;s.air_damping=3
        s.vertex_group_mass='p';s.pin_stiffness=1;s.shrink_min=-grow;s.shrink_max=-grow;m.collision_settings.distance_min=.004;m.collision_settings.collision_quality=3;m.collision_settings.use_self_collision=False;m.point_cache.frame_start=1;m.point_cache.frame_end=frames+1
        vl=sc.view_layers[0]
        for f in range(1,frames+2):sc.frame_set(f)
        vl.update();r,_=getm(o,vl.depsgraph);bad=~np.isfinite(r).all(1)|(np.linalg.norm(r-V,axis=1)>.25)
        if bad.mean()>.02 or len(r)!=len(V):print('DRAPE rejected',bad.mean());return V
        r[bad]=V[bad];return r
    finally:
        for q in ob:drop(q)
        bpy.data.scenes.remove(sc)
def ridge(x):return (1-np.abs(np.sin(x)))**1.6-.33
def folds(b,V,F,kind,amp,seed=0):
    """seed creases before the cloth solver: hanging folds, crush at the waist and in the joints"""
    d=np.zeros(len(V));ph=seed*1.7
    if kind=='shirt':
        s_=b.spine(V);i=np.clip(np.round(np.interp(s_,b.St,np.arange(40))).astype(int),0,39);q=V-b.cs[i];x=(q*b.XX[i]).sum(1);y=(q*b.FF[i]).sum(1);u=np.arctan2(x,y)*.15;v=s_*b.k;w=.012*np.sin(v*22+ph)+.010*np.sin(u*31+ph*2)
        lo=sst(.40,.18,s_);d+=lo*(.75*ridge(34*(u+w)+7*v+ph)+.55*ridge(27*(u*.8-v*1.0+w)+ph*3)*sst(.05,.16,np.abs(u)+.05));d+=.9*np.exp(-((s_-.11)/.075)**2)*ridge(48*(v+w*.8)+14*np.abs(u)+ph);d+=.45*sst(.30,.40,s_)*ridge(30*(v+np.abs(x)*.9+w)+ph)*sst(.05,.12,np.abs(x))
        for k in(0,1):
            a,e,z=b.sh[k],b.el[k],b.wr[k];t=(V-a)@nrm(e-a);on=(b.up[k](V)<.045)&(np.abs(x)>.13*b.k);r_=V-a-np.outer(t,nrm(e-a));c=np.cos(np.arctan2(r_@nrm(np.cross(e-a,A3(0,0,1))),r_@A3(0,0,1))+k);d=np.where(on,.42*ridge(38*t+9*c+ph+k)*(.45+.55*np.abs(c)),d)
            f=b.fo[k](V)<np.minimum(b.up[k](V),.04);t=(V-e)@nrm(z-e);d=np.where(f,.9*ridge(46*t+7*c+k)*(.35+.65*np.maximum(np.exp(-(t/.06)**2),np.exp(-((t-.2)/.07)**2))),d)
    else:
        L=np.where(np.minimum(b.th[0](V),b.shn[0](V))<np.minimum(b.th[1](V),b.shn[1](V)),0,1)
        for k in(0,1):
            a,e,z=b.hip[k],b.kn[k],b.an[k];t=(V-a)@nrm(e-a)/b.lt;v=(V-e)@nrm(z-e)/b.ls;sh_=(b.shn[k](V)<b.th[k](V))&(v>0);u=np.where(sh_,1+v,np.minimum(t,1));P=np.where(sh_[:,None],z-e,e-a);P=P/np.linalg.norm(P,axis=1,keepdims=True);r_=V-e;pl=b.pl[k];c=(r_@pl)/(np.linalg.norm(r_-(r_*P).sum(1)[:,None]*P,axis=1)+.02);l=np.cross(P[0],pl);sd=(r_@l)*12
            m=.95*np.exp(-((u-1)/.16)**2)*(1.15-c*.6)+.75*np.exp(-((u-1.93)/.17)**2)+.6*np.exp(-((u-.05)/.17)**2)+.22;d=np.where(L==k,m*ridge(24*u+sd*1.1+2.2*c+ph+k*1.3+.8*np.sin(sd*2+u*9)),d)
    return V+vnorm(V,F)*(d*amp)[:,None]
def smooth(V,F,n=1,l=.5,mask=None):
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0)
    for _ in range(n):
        a=np.zeros_like(V);c=np.zeros(len(V))
        for i,j in((0,1),(1,0)):np.add.at(a,E[:,i],V[E[:,j]]);np.add.at(c,E[:,i],1)
        d=(a/np.maximum(c,1)[:,None]-V)*l;V=V+(d if mask is None else d*mask[:,None])
    return V
def vnorm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);r=np.zeros_like(V)
    for k in range(3):np.add.at(r,F[:,k],n)
    return r/np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-12)
def border(F):
    """directed boundary edges"""
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);S=set(map(tuple,e.tolist()));return np.array([x for x in S if (x[1],x[0]) not in S],int).reshape(-1,2)
def lip(V,F,body,th=.004,deep=.035):
    """turn the open edge of a garment inwards: cloth thickness, then a dark-free closure down to the body"""
    e=border(F)
    if not len(e):return V,F
    V=V.copy();nx,pv=np.full(len(V),-1),np.full(len(V),-1);nx[e[:,0]]=e[:,1];pv[e[:,1]]=e[:,0];u=np.nonzero((nx>=0)&(pv>=0))[0]   # hems are cut clean: even out the edge line
    for _ in range(14):V[u]+=.5*((V[nx[u]]+V[pv[u]])*.5-V[u])
    for _ in range(2):V=smooth(V,F,1,.5,np.isin(np.arange(len(V)),np.setdiff1d(np.unique(F[np.isin(F,u).any(1)]),u)).astype(float))
    N=vnorm(V,F);u=np.unique(e);inn=np.zeros_like(V);cn=np.zeros(len(V))     # direction into the garment, along the surface
    fc=V[F].mean(1);
    for k in range(3):np.add.at(inn,F[:,k],fc);np.add.at(cn,F[:,k],1)
    d=inn[u]/cn[u][:,None]-V[u];d-=N[u]*(d*N[u]).sum(1)[:,None];d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9);a=V[u]-N[u]*th;b=a+d*deep;eps=.004
    for _ in range(3):
        q=body(b);g=np.stack([body(b+eps*np.eye(3)[k])-body(b-eps*np.eye(3)[k]) for k in range(3)],1);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9);b=b-np.clip(q+.004,-.02,.05)[:,None]*g
    n=len(V);m=np.zeros(len(V),int);m[u]=np.arange(len(u));i,j=e.T;k=len(u);R=[]
    for p0,p1 in((lambda x:x,lambda x:n+m[x]),(lambda x:n+m[x],lambda x:n+k+m[x])):R+=[np.stack([p0(j),p0(i),p1(i)],1),np.stack([p0(j),p1(i),p1(j)],1)]
    return np.concatenate([V,a,b]),np.concatenate([F,*R])
# ------------------------------------------------------------------ explicit parts (bike, props)
class Acc:
    def __init__(s):s.v=[];s.f=[];s.m=[];s.sm=[];s.T=[(np.eye(3),np.zeros(3))]
    def add(s,V,F,m,sm=True):
        R,t=s.T[-1];n=len(s.v);s.v+=[tuple(R@np.asarray(p,float)+t) for p in V]
        for q in F:s.f.append(tuple(int(i)+n for i in q));s.m.append(m);s.sm.append(sm)
    def push(s,R=np.eye(3),t=(0,0,0)):R0,t0=s.T[-1];s.T.append((R0@R,R0@np.asarray(t,float)+t0))
    def pop(s):s.T.pop()
    def pipe(s,P,r,m,seg=8,cap=True,closed=False,flat=None,up=None):
        """round tube along points; flat=(half width, half thickness) makes a strap lying with its width along 'up x tangent'"""
        P=np.asarray(P,float);n=len(P);r=np.broadcast_to(r,n);T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0);T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9)
        a=np.array(up if up is not None else ((0,0,1) if abs(T[0][2])<.9 else (0,1,0)),float) ;V=[];ov=None
        for i in range(n):
            if flat is not None and np.ndim(up)==2:a=np.asarray(up[i],float)
            a=nrm(a-T[i]*(a@T[i]));b=np.cross(T[i],a)
            for k in range(seg):
                t=2*math.pi*(k+.5)/seg;c_,s_=math.cos(t),math.sin(t)
                if flat:V.append(P[i]+b*flat[0]*np.sign(c_)*abs(c_)**.4+a*flat[1]*np.sign(s_)*abs(s_)**.4)
                else:V.append(P[i]+(b*c_+a*s_)*r[i])
        F=[(i*seg+k,i*seg+(k+1)%seg,((i+1)%n)*seg+(k+1)%seg,((i+1)%n)*seg+k) for i in range(n if closed else n-1) for k in range(seg)];s.add(V,F,m,seg>4 or flat is None and seg>3)
        if cap and not closed and seg>2:
            s.add(V[:seg],[tuple(range(seg))[::-1]],m,False);s.add(V[-seg:],[tuple(range(seg))],m,False)
    def torus(s,c,R,r,m,n=40,k=8,w=None,a0=0,a1=360,axis=0):
        """ring in the y-z plane"""
        full=abs(a1-a0-360)<1e-6;N=n if full else n+1;V=[]
        for i in range(N):
            t=math.radians(a0+(a1-a0)*i/n)
            for j in range(k):
                u=2*math.pi*(j+.5)/k;q=R+r*math.cos(u);V.append((c[0]+(w or r)*math.sin(u),c[1]+q*math.cos(t),c[2]+q*math.sin(t)))
        F=[(i*k+j,((i+1)%N)*k+j,((i+1)%N)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)];s.add(V,F,m)
    def guard(s,c,R,w,m,a0,a1,n=22,k=5,h=.012,th=.0025):
        """mudguard: arched strip, both faces"""
        V=[];N=n+1
        for sgn in(1,0):
            for i in range(N):
                t=math.radians(a0+(a1-a0)*i/n)
                for j in range(k):
                    u=-1+2*j/(k-1);q=R+h*(1-u*u)-(0 if sgn else th);V.append((c[0]+w*u,c[1]+q*math.cos(t),c[2]+q*math.sin(t)))
        F=[]
        for i in range(n):
            for j in range(k-1):a,b,d,e=i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j;F+=[(a,b,d,e),(N*k+e,N*k+d,N*k+b,N*k+a)]
        if a1<a0:F=[q[::-1] for q in F]
        s.add(V,F,m)
    def box(s,c,h,m,R=np.eye(3)):
        c=np.asarray(c,float);V=[c+R@(np.array(q)*h) for q in((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))];F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        if np.linalg.det(R)<0:F=[q[::-1] for q in F]
        s.add(V,F,m,False)
    def disc(s,c,r,m,ax=(1,0,0),n=16,th=.004):s.pipe([np.asarray(c)-nrm(ax)*th/2,np.asarray(c)+nrm(ax)*th/2],r,m,n)
def bez(*P,n=8):
    """Catmull-Rom through points"""
    P=[np.asarray(p,float) for p in P];Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for k in range(n):t=k/n;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
RUB,ALU,BLK,SAD=C('242424',.8),C('b9bcbe',.35,.8),C('1c1d20',.45),C('1e1e1e',.55)
def bike(a,kind,col,lod,steer=0,crank=30,sad=.82,basket=None,rack=True,mud='c4c6c6',saddle=None,lean=0):
    """kind city|mtb|road(ster). Returns contact points: grips, pedals, saddle. Forward = -y."""
    R=.33 if kind!='mtb' else .336;tr=.018 if kind!='mtb' else .026;wb=1.08;ry,fy=.54,-.54;fr=C(col,.32);g2=lod>1;X3=lambda y,z,x=0:A3(x,y,z);sg={2:10,1:4,0:3}[lod]
    ha=math.radians(69);ax=A3(0,math.cos(ha),math.sin(ha));A0=X3(fy+.045*math.sin(ha),R+.045*math.cos(ha));at=lambda l:A0+ax*l
    bb=X3(.085,.275);st=A3(0,math.cos(math.radians(71)),math.sin(math.radians(71)));sl=(sad-.055-bb[2])/st[2];stop=bb+st*(sl);cr=.165
    def wheel(c,rear):
        n=(44,12,7)[2-lod]
        if lod==0:
            V=[];F=[]
            for i in range(7):
                t=math.pi*2*i/7
                for q in(R,R-.05):V.append((c[0],c[1]+q*math.cos(t),c[2]+q*math.sin(t)))
            for i in range(7):j=(i+1)%7;q=(2*i,2*j,2*j+1,2*i+1);F+=[q,q[::-1]]
            a.add(V,F,RUB,False);return
        a.torus(c,R-tr,tr,RUB,n,10 if g2 else 4)
        if g2:
            a.torus(c,R-2*tr-.006,.008,ALU if kind!='mtb' else BLK,n,6,w=.012);a.pipe([c-A3(.045,0,0),c-A3(.03,0,0),c+A3(.03,0,0),c+A3(.045,0,0)],[.012,.019,.019,.012],ALU,12)
            for i in range(32):
                t=2*math.pi*i/32;s_=1 if i%2 else -1;q=t+(.32 if i%4<2 else -.32);a.pipe([c+A3(.028*s_,.018*math.cos(q),.018*math.sin(q)),c+A3(.003*s_,(R-2*tr-.01)*math.cos(t),(R-2*tr-.01)*math.sin(t))],.0011,ALU,3,cap=False)
        else:
            for i in range(9):
                t=2*math.pi*i/9;u=A3(0,math.cos(t),math.sin(t));v=A3(0,-u[2],u[1])*.0022;p,q=c+u*.01,c+u*(R-tr);a.add([p-v,q-v,q+v,p+v],[(0,1,2,3),(3,2,1,0)],ALU,False)
            a.pipe([c-A3(.04,0,0),c+A3(.04,0,0)],.018,ALU,4)
    # rear + frame
    rc=X3(ry,R);wheel(rc,1);p=lambda P,r,m=fr,k=None,**q:a.pipe(P,r,m,k or sg,cap=lod>0,**q)
    hb,ht=at(.37),at(.51 if kind!='mtb' else .47)
    if kind=='city':
        p(bez(hb+ax*.02,X3(-.24,.52),X3(-.06,.36),bb,n=6 if g2 else 2),.017)
        if lod:p(bez(hb+ax*.10,X3(-.20,.60),X3(-.02,.44),bb+st*.13,n=6 if g2 else 2),.013)
    else:
        p([hb+ax*.02,bb],.018);p([ht-ax*.02,bb+st*(.46 if kind=='mtb' else .50)],.015)
    p([bb,bb+st*(.50 if kind!='mtb' else .48)],.015);p([hb,ht],.02)
    if lod==0:p([rc,bb],.012);p([rc,bb+st*.44],.01)
    else:
        for x in(-1,1):p([bb+A3(.02*x,.03,0),rc+A3(.052*x,-.12,0),rc+A3(.056*x,0,0)] if g2 else [bb,rc+A3(.05*x,0,0)],.009);p([bb+st*.46+A3(.014*x,0,0),rc+A3(.052*x,-.10,.17),rc+A3(.056*x,0,0)] if g2 else [bb+st*.46,rc+A3(.05*x,0,0)],.008)
        p([bb+st*.40,stop],.012,ALU)
    # saddle
    sm=C(saddle or '1e1e1e',.5);yy=stop[1];S=[(-.15,.012,.0),(-.13,.02,.004),(-.04,.03,.004),(.03,.062,.004),(.08,.088,.010),(.115,.075,.012),(.128,.03,.004)];k={2:12,1:6,0:4}[lod]
    if lod==0:S=[S[1],S[4]]
    V=[];F=[]
    for s_,w,u in S:
        for j in range(k):
            t=2*math.pi*(j+.5)/k;V.append((w*math.cos(t),yy+s_,sad+u+(.0 if math.sin(t)>0 else 0)+(-.022+.022*math.sin(t) if math.sin(t)>0 else -.022+.034*math.sin(t))))
    n=len(S);F=[(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k)[::-1] for i in range(n-1) for j in range(k)]+([tuple(range(k)),tuple(range((n-1)*k,n*k))[::-1]] if lod else []);a.add(V,F,sm)
    if g2:
        for x in(-1,1):p([(.02*x,yy-.09,sad-.05),(.03*x,yy+.07,sad-.05)],.004,ALU,6)
    # front, turned by steer about the head axis
    th=math.radians(steer);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);Rt=np.eye(3)+math.sin(th)*K+(1-math.cos(th))*K@K;a.push(Rt,A0-Rt@A0);fc=X3(fy,R);wheel(fc,0)
    if lod==0:p([fc,at(.60)],.012)
    else:
        for x in(-1,1):p([at(.355)+A3(.04*x,0,0),at(.18)+A3(.052*x,0,0),fc+A3(.054*x,0,0)] if g2 else [at(.36),fc+A3(.05*x,0,0)],.010)
        p([at(.355)-A3(.045,0,0),at(.355)+A3(.045,0,0)],.014)
    if kind=='mtb':
        c=at(.60)+A3(0,-.07,0);p([at(.5),at(.60),c],.014,BLK);B=[A3(-.31,.02,.01)+c,A3(-.12,0,0)+c,A3(.12,0,0)+c,A3(.31,.02,.01)+c];p(B,.0125,BLK);G=[(c+A3(.25*x,.013,.007),nrm(A3(x,.1,.05))) for x in(1,-1)]
    else:
        c=at(.655);p([at(.5),c],.0115,ALU)
        H=[(.0,-.0,.0),(.05,-.012,.004),(.12,-.022,.028),(.19,.0,.05),(.245,.06,.053),(.272,.135,.045),(.282,.20,.035)] if kind=='city' else [(0,0,0),(.06,-.012,.0),(.14,-.015,.012),(.215,.02,.02),(.258,.09,.012),(.27,.17,.0)]
        if lod==0:H=[H[0],H[-2]]
        hp=[A3(-x,y,z)+c for x,y,z in H[:0:-1]]+[A3(x,y,z)+c for x,y,z in H];p(bez(*hp,n=4) if g2 else hp,.011,ALU if kind=='city' else BLK);G=[]
        E_=[A3(*H[-1]),A3(*H[-2])] if lod else [A3(.28,.2,.03),A3(.27,.13,.04)]
        for x in(1,-1):e,d=E_[0]*(x,1,1)+c,E_[1]*(x,1,1)+c;G.append(((e*.45+d*.55),nrm(e-d)))
    if lod:
        for q,d in G:p([q-d*.062,q+d*.062],.0165,BLK,10 if g2 else 5)
    if g2:
        for q,d in G:
            f_=q-d*.075;p(bez(f_,f_+A3(0,-.035,-.02),q+A3(0,-.055,-.03),q+d*.02+A3(0,-.06,-.03),n=3),.004,ALU,6)
        p(bez(G[0][0]-G[0][1]*.08,at(.60)+A3(.03,-.10,.0),at(.42)+A3(.02,-.06,0),at(.3)+A3(.02,-.03,0),n=5),.0025,BLK,5);a.disc(G[1][0]-G[1][1]*.10+A3(0,0,.028),.024,ALU,(0,0,1),14,.022)
    if basket and lod:
        y1=at(.50)[1]-.045;zt=.945;wt,wb_,dt,db,h=.17,.135,.25,.19,.235;m=C(basket,.5);cy=lambda f:(y1-dt/2)*(1)-(0);
        def ring(f):w=wb_+(wt-wb_)*f;d=db+(dt-db)*f;return [A3(x*w,y1-(d if y else 0),zt-h+h*f) for x,y in((-1,0),(1,0),(1,1),(-1,1))]
        if g2:
            def rr(f,n=6):
                q=ring(f);o=[]
                for i in range(4):
                    a_,b_,c_=q[i-1],q[i],q[(i+1)%4];u,v=nrm(a_-b_)*.03,nrm(c_-b_)*.03
                    for k_ in range(4):t=k_/3;o.append((b_+u)*(1-t)**2+2*b_*t*(1-t)+(b_+v)*t*t)
                return np.array(o)
            solid=basket in('a9b4bd','e8e8e4','7a3b2c');T_,Bt=rr(1),rr(0);
            for f in np.linspace(0,1,9 if not solid else 12):a.pipe(rr(f),.0045 if f in(0,1) else (.0016 if not solid else .0062),m,6 if f in(0,1) else 4,closed=True)
            def smp(P,n):
                P=np.concatenate([P,P[:1]]);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);t=np.linspace(0,L[-1],n,endpoint=False);return np.stack([np.interp(t,L,P[:,k_]) for k_ in range(3)],1)
            for q,w in zip(smp(Bt,46 if not solid else 60),smp(T_,46 if not solid else 60)):a.pipe([q,w],.0016 if not solid else .005,m,4,cap=False)
            for x in np.linspace(-.12,.12,12):a.pipe([(x,y1-.004,zt-h),(x,y1-db+.004,zt-h)],.0016,m,4,cap=False)
            for y in np.linspace(.02,db-.02,7):a.pipe([(-.13,y1-y,zt-h),(.13,y1-y,zt-h)],.0016,m,4,cap=False)
            for x in(-1,1):p([(.08*x,y1-.05,zt-h),fc+A3(.058*x,0,0)],.004,ALU,6)
        else:
            t,q=ring(1),ring(0);V=t+q;S_=[(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3),(7,6,5,4)];a.add(V,[f_ for z in S_ for f_ in(z,z[::-1])],m,False)
        bk=(A3(0,y1-.105,zt-.16),Rt,A0-Rt@A0)
    else:
        if basket:y1=at(.50)[1]-.045;V=[(x*w,y1-y,z) for z,w,d in((.945,.17,.25),(.71,.135,.19)) for x,y in((-1,0),(1,0),(1,d),(-1,d))];a.add(V,[(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3),(7,6,5,4)],C(basket,.5),False)
        bk=(A3(0,at(.50)[1]-.15,.785),Rt,A0-Rt@A0)
    if mud and lod:
        mm=C(mud,.35,.6 if mud=='c4c6c6' else 0);a.guard(fc,R+.012,.026,mm,-25,150,22 if g2 else 5,5 if g2 else 2)
    a.pop()
    if mud and lod:
        a.guard(rc,R+.012,.028,mm,-12,172,26 if g2 else 6,5 if g2 else 2);q=math.radians(12);pr=rc+A3(0,math.cos(q),math.sin(q))*(R+.024)
        if g2:a.disc(pr,.022,C('c8202a',.25),(0,math.cos(q),math.sin(q)),16,.012)
        for x in(-1,1):
            if g2:p([rc+A3(.05*x,0,0),rc+A3(.026*x,.24,.25)],.002,ALU,4)
    if rack and lod:
        z=.735;m=ALU if rack is True else BLK
        for x in((-1,0,1) if g2 else (-1,1)):p([(.062*x,.30,z),(.062*x,.66,z)],.005 if x else .004,m,6 if g2 else 3)
        for y in((.30,.42,.54,.66) if g2 else (.32,.65)):p([(-.062,y,z),(.062,y,z)],.0045,m,6 if g2 else 3)
        for x in(-1,1):p([(.062*x,.60,z),rc+A3(.06*x,0,0)],.004,m,6 if g2 else 3)
    # cranks: crank angle of the LEFT pedal, 0 = forward (-y), 90 = up
    P=[]
    for x,o in((1,0),(-1,180)):
        t=math.radians(crank+o);q=bb+A3(0,-math.cos(t),math.sin(t))*cr+A3(.075*x,0,0);P.append(q+A3(.045*x,0,0))
        if lod:
            p([bb+A3(.062*x,0,0),q],.009 if g2 else .011,ALU if kind!='mtb' else BLK);a.box(q+A3(.05*x,0,0),(.042,.036,.011),BLK)
    if lod:
        if kind=='mtb' or not g2:a.disc(bb-A3(.05,0,0),.085,ALU if g2 else BLK,n=28 if g2 else 7,th=.004)
        if kind!='mtb' and g2:
            cc=C(col,.32) if mud!='c4c6c6' else C('c4c6c6',.35,.6);Q=[(bb[1]-.092*math.cos(t),bb[2]+.092*math.sin(t)) for t in np.linspace(-1.5,1.5,14)]+[(rc[1]+.034*math.cos(t),rc[2]+.034*math.sin(t)) for t in np.linspace(1.4,-1.4,8)];n=len(Q)
            for w in(1,):
                V=[(-.045,y,z) for y,z in Q]+[(-.062,y,z) for y,z in Q];a.add(V,[(i,(i+1)%n,n+(i+1)%n,n+i)[::-1] for i in range(n)],cc,False);a.add(V[n:],[tuple(range(n))[::-1]],cc,False);a.add(V[:n],[tuple(range(n))],cc,False)
        elif g2:
            for s_ in(-1,1):p([bb+A3(-.05,0,.083*s_),rc+A3(-.045,0,.04*s_)],.004,BLK,5)
            a.disc(rc-A3(.042,0,0),.048,BLK,n=20,th=.012)
        if g2:p([rc+A3(.045,-.05,-.02),rc+A3(.055,.24,-.03)],.007,ALU if kind!='mtb' else BLK,8)
    return dict(grips=[(Rt@q+A0-Rt@A0,Rt@d) for q,d in G],pedals=P,saddle=A3(0,yy+.035,sad),basket=bk,frame=[bb,rc])
# ------------------------------------------------------------------ body
def ik(a,c,l1,l2,pole):
    d=c-a;D=np.linalg.norm(d);m=(l1+l2)*.995
    if D>m:c=a+d/D*m;D=m;d=c-a
    u=d/D;x=(l1*l1-l2*l2+D*D)/(2*D);h=math.sqrt(max(l1*l1-x*x,0));p=pole-u*(pole@u);return a+u*x+nrm(p)*h,c
class Body:
    def __init__(s,H=1.72,sex='m',girth=1.,O=(0,0,.895),pelvis=None,chest=None,head=None,hands=None,feet=None,shr=0):
        """hands: [left,right] dicts wrist w, finger direction d, palm normal n, pole, curl; feet: ankle a, toe direction t, pole, up"""
        s.H,s.sex,s.g=H,sex,girth;f=sex=='f';k=s.k=H/1.72;s.O=A3(*O);s.Rp=rot() if pelvis is None else pelvis;s.Rc=s.Rp if chest is None else chest;s.Rh=s.Rc if head is None else head
        St=np.linspace(-.09,.56,40);c=[];p=s.O.copy();X=[];F=[]
        R=lambda q:lerpR(s.Rp,s.Rc,float(sst(.02,.36,q)));i0=int(np.argmin(abs(St)));cs=np.zeros((40,3));cs[i0]=s.O+R(0)[:,2]*St[i0]*k
        for i in range(i0+1,40):cs[i]=cs[i-1]+R((St[i]+St[i-1])/2)[:,2]*(St[i]-St[i-1])*k
        for i in range(i0-1,-1,-1):cs[i]=cs[i+1]-R((St[i]+St[i+1])/2)[:,2]*(St[i+1]-St[i])*k
        s.St=St;s.cs=cs;s.Rs=[R(q) for q in St];XX=np.array([r[:,0] for r in s.Rs]);FF=np.array([r[:,1] for r in s.Rs])
        z=[-.09,-.05,0,.06,.11,.17,.24,.31,.37,.43,.475,.51,.54,.56]
        if not f:w=[.09,.135,.160,.160,.150,.140,.146,.156,.162,.160,.142,.105,.066,.058];fr=[.05,.078,.092,.094,.093,.091,.097,.108,.112,.100,.080,.062,.050,.048];b=[.06,.102,.115,.104,.092,.085,.090,.100,.104,.100,.090,.076,.062,.056]
        else:w=[.09,.140,.172,.166,.144,.126,.128,.138,.146,.144,.128,.092,.055,.049];fr=[.05,.076,.090,.092,.088,.082,.086,.094,.098,.090,.072,.054,.043,.041];b=[.06,.108,.122,.108,.088,.078,.082,.092,.098,.095,.084,.068,.054,.048]
        sc=k*(girth if girth<1.05 else 1);g=np.interp(z,[-.09,.05,.17,.35,.45,.56],[1,1,1,1,1,1])*(1+(girth-1)*np.interp(z,[-.09,.05,.2,.4,.5,.56],[.7,1,1.3,.8,.5,.3]));s.tw,s.tf,s.tb=[np.array(q)*k*g for q in(w,fr,b)];s.tz=np.array(z)
        nz=(s.tz-St[0])/(St[-1]-St[0]);s.torso=Loft(cs,XX,FF,nz,s.tw,s.tf,s.tb,2.35)
        s.ns=nz;s.XX,s.FF=XX,FF
        c,Rr=s.at(.456);s.sh=[c+Rr[:,0]*x*(.168 if not f else .150)*k+Rr[:,2]*.0 for x in(1,-1)]
        c,Rr=s.at(0);s.hip=[c+Rr[:,0]*x*.088*k-Rr[:,2]*.0 for x in(1,-1)]
        u,l=(.300*k,.250*k) if not f else (.296*k,.243*k);s.la=(u,l);s.lt,s.ls=.425*k,.415*k;s.el,s.wr,s.hand=[],[],hands;s.kn,s.an,s.feet=[],[],feet
        for i in(0,1):
            h=hands[i];d=h['w']-s.sh[i];s.sh[i]=s.sh[i]+nrm(d)*min(max(np.linalg.norm(d)-.80*(u+l),0)*.45,.035*k)+A3(0,0,shr);e,w_=ik(s.sh[i],h['w'],u,l,nrm(h.get('pole',(0,1,-1))));s.el.append(e);s.wr.append(w_)
            q=feet[i];e,w_=ik(s.hip[i],q['a'],s.lt,s.ls,nrm(q.get('pole',(0,-1,.3))));s.kn.append(e);s.an.append(w_)
        ag=(1 if not f else .86)*k*(1+(girth-1)*.6);lg=(1 if not f else .97)*k*(1+(girth-1)*.6);s.ag,s.lg=ag,lg
        def limb(a,b,front,t,w,fr,bk,g,n=2.05):ax=nrm(b-a);fr_=nrm(front-ax*(front@ax));X=np.cross(ax,fr_);return Loft([a,b],X,fr_,t,np.array(w)*g,np.array(fr)*g,np.array(bk)*g,n)
        s.limb=limb;s.up,s.fo,s.th,s.shn,s.pl=[],[],[],[],[]
        for i in(0,1):
            a,e,w_=s.sh[i],s.el[i],s.wr[i];bi=-nrm((a+w_)/2-e) if np.linalg.norm((a+w_)/2-e)>.01 else -nrm(hands[i].get('pole',(0,1,0)))   # points to the inside of the bend
            s.up.append(limb(a,e,-bi,[0,.12,.3,.55,.8,1],[.047,.052,.049,.043,.040,.039],[.046,.050,.049,.047,.041,.037],[.047,.052,.050,.044,.040,.040],ag))
            hs=nrm(hands[i]['s']);ax=nrm(w_-e);fz=np.cross(ax,hs);s.fo.append(limb(e,w_,fz,[0,.12,.3,.6,.85,1],[.040,.044,.044,.036,.030,.029],[.038,.040,.038,.031,.023,.021],[.038,.040,.038,.031,.023,.021],ag))
            a,kk,an=s.hip[i],s.kn[i],s.an[i];q=kk-(a+an)/2;pl=nrm(q) if np.linalg.norm(q)>.02 else nrm(feet[i].get('pole',(0,-1,.3)));s.pl.append(pl)
            s.th.append(limb(a,kk,pl,[0,.15,.35,.6,.85,1],[.082,.084,.077,.066,.055,.052],[.080,.086,.083,.071,.057,.052],[.092,.090,.078,.066,.055,.050],lg*(1.03 if f else 1)));s.shn.append(limb(kk,an,pl,[0,.1,.28,.5,.75,1],[.051,.052,.053,.047,.037,.033],[.051,.050,.045,.041,.036,.034],[.047,.053,.064,.058,.042,.037],lg))
        # head: origin between the ears at eye level
        s.hs=(.1315*H+.004)/.225*(1 if not f else .985);c,Rr=s.at(.548);Rn=lerpR(s.Rc,s.Rh,.45);s.hc=c+(Rn[:,1]*.026+Rn[:,2]*.144)*k*(1 if not f else .99);nk=1 if not f else .86
        a,_=s.at(.47);b_=s.hc-s.Rh[:,1]*.012*s.hs-s.Rh[:,2]*.03*s.hs;m,_=s.at(.55);cv=bez(a,m,b_,n=6);s.neck=Loft(cv,s.Rc[:,0],np.array([lerpR(s.Rc,s.Rh,t)[:,1] for t in np.linspace(0,1,len(cv))]),[0,.45,.7,1],np.array([.075,.057,.054,.055])*k*nk,np.array([.06,.052,.053,.056])*k*nk,np.array([.07,.058,.056,.058])*k*nk)
    def at(s,q):
        i=np.interp(q,s.St,np.arange(40));c=np.array([np.interp(i,np.arange(40),s.cs[:,k]) for k in range(3)]);return c,s.Rs[int(round(i))]
    def spine(s,p):l,_=s.torso.par(p);return np.interp(l,s.torso.L,s.St)+(np.minimum(l,0)+np.maximum(l-s.torso.L[-1],0))/s.k
    def trunk(s,p):
        d=s.torso(p)
        if s.sex=='f':
            c,R=s.at(.345)
            for x in(1,-1):d=smin(d,ell((p-c)@R,(x*.066*s.k,.082*s.k,0),np.array((.056,.046,.054))*s.k),.035)
        else:
            c,R=s.at(.375)
            for x in(1,-1):d=smin(d,ell((p-c)@R,(x*.07*s.k,.075*s.k,0),np.array((.075,.045,.055))*s.k),.04)
        for i in(0,1):
            d=smin(d,smin(np.linalg.norm(p-s.sh[i],axis=1)-.048*s.ag,s.up[i](p),.02),.045)
        return smin(d,s.neck(p),.03)
    def legs(s,p):
        a=[smin(s.th[i](p),s.shn[i](p),.022) for i in(0,1)];return np.minimum(*a)
    def whole(s,p):
        d=smin(s.trunk(p),smin(s.th[0](p),s.th[1](p),.01),.04)
        for i in(0,1):d=np.minimum(d,np.minimum(s.fo[i](p),s.shn[i](p)))
        return d
def handf(b,i):
    """field of forearm + hand i"""
    h=b.hand[i];W=b.wr[i];d,n=nrm(h['d']),h['n'];n=nrm(n-d*(n@d));s_=nrm(h['s']);s_=np.cross(d,n)*np.sign(np.cross(d,n)@s_);k=b.k*(1 if b.sex=='m' else .92);cu=h.get('curl',(12,18,10));M=np.stack([s_,d,n],1)
    J=[]
    for q,(x,y,L,r) in enumerate(((.029,.090,.074,.0088),(.009,.095,.082,.0090),(-.011,.090,.076,.0086),(-.029,.080,.060,.0076))):
        P=A3(x,y,-.002);t=0;L=np.array((.46,.30,.24))*L;spr=h.get('spread',.06)*(x/.03);J.append([]);cc=h.get('fing',[cu]*4)[q]
        for j in range(3):
            t+=math.radians(cc[j]);e=P+A3(math.sin(spr)*math.cos(t),math.cos(t)*math.cos(spr),math.sin(t))*L[j];J[-1].append((P,e,r*(1-.1*j),r*(1-.1*(j+1))));P=e
    tb=h.get('thumb',((.024,.022,.008),(.050,.052,.016),(.056,.080,.022),(.050,.104,.026)));bx=nrm(A3(0,0,1))
    def f(p):
        q=(p-W)@M/k;e=np.clip(q[:,1],-.012,.088);u=np.abs(q[:,0]-.0*e);w=np.interp(e,[-.012,.0,.03,.07,.088],[.025,.027,.036,.041,.038]);t=np.interp(e,[-.012,0,.04,.088],[.018,.018,.0165,.0125]);a=q[:,1]-e
        kk=((u/w)**2.6+(np.abs(q[:,2])/t)**2.6+(np.abs(a)/.010)**2.6)**(1/2.6)+1e-9;dd=np.sqrt(u*u+q[:,2]**2+a*a)*(1-1/kk);dd=smin(dd,ell(q,(.020,.030,.010),(.016,.030,.013)),.010)
        fi=np.full(len(p),9.)
        for g in J:
            o=np.full(len(p),9.)
            for a_,b_,r0,r1 in g:o=smin(o,cone(q,a_,b_,r0,r1),.003)
            fi=np.minimum(fi,o)
        dd=smin(dd,fi,.007);o=np.full(len(p),9.)
        for a_,b_,r0,r1 in zip(tb,tb[1:],(.0125,.0105,.0092),(.0105,.0092,.0075)):o=smin(o,cone(q,a_,b_,r0,r1),.004)
        return smin(smin(dd,o,.009)*k,b.fo[i](p),.012)
    f.M=M;f.k=k;return f
def headf(b,fem):
    """head field in local units: x left, y front, z up; eyes at z=0; 0.225 high"""
    j=.93 if fem else 1.;Z=[-.113,-.107,-.095,-.075,-.050,-.022,.0,.03,.062];w=np.array([.017,.030,.0445,.0560,.0625,.0668,.0675,.0665,.058])*np.array([j,j,j,j,.97 if fem else 1,1,1,1,1])
    fr=np.array([.050,.060,.0645,.066,.0645,.0615,.0615,.0645,.054]);bk=np.array([.018,.028,.04,.05,.055,.06,.06,.06,.05])
    L=Loft([(0,.022,Z[0]),(0,.022,Z[-1])],A3(1,0,0),A3(0,1,0),[(z-Z[0])/(Z[-1]-Z[0]) for z in Z],w,fr,bk,2.35,.5)
    def f(q):
        x=np.abs(q[:,0]);m=np.stack([x,q[:,1],q[:,2]],1);d=smin(L(q),ell(q,(0,-.010,.030),(.0765,.0925,.0825)),.02)
        d=smin(d,ell(m,(.046,.050,-.027),(.019,.0175,.015)),.02);d=smin(d,ell(m,(.036,.052,-.056),(.022,.021,.024)),.022)                                     # cheek bones
        d=smin(d,ell(m,(.021,.078,.017),(.024,.0085,.006)),.010)                                       # brow
        d=smax(d,-ell(m,(.030,.098,.002),(.017,.0110,.0092)),.012)                                     # eye hollows
        d=smin(d,np.linalg.norm(m-A3(.0305,.0705,-.0005),axis=1)-.0140,.005)                         # lids over the ball
        no=smin(cone(q,(0,.079,.004),(0,.0985,-.042),.0062,.0088),cone(m,(.0,.095,-.045),(.0115,.0875,-.0475),.0085,.0062),.006);d=smin(d,no,.0075)
        d=smax(d,-cone(m,(.0052,.0985,-.0560),(.0075,.088,-.048),.0030,.0030),.002)                    # nostrils
        d=smin(d,ell(q,(0,.0795,-.0725),(.027,.0135,.0135)),.010)                                      # muzzle
        lx=x/(.0215 if fem else .0240);ar=np.maximum(1-lx**2,0)
        d=smin(d,ell(q,(0,.0872,-.0685),(.020,.0062,.0040)),.004);d=smin(d,ell(q,(0,.0862,-.0785),(.017,.0064,.0048)),.004)
        lz=-.0748+.0042*np.minimum(lx,1.1)**2-.0006*np.exp(-(lx/.25)**2);d=d+.0024*np.exp(-((q[:,2]-lz)/.0014)**2)*(ar>0)*np.minimum(ar*3,1)*(q[:,1]>.05)   # line of the mouth
        d=smin(d,ell(q,(0,.0745,-.100),(.017,.011,.010)),.012)                                         # chin
        # ears
        c,s_=math.cos(.42),math.sin(.42);e=m-A3(.0735,-.004,-.014);u=e[:,0]*c+e[:,1]*s_*1.0;v=-e[:,0]*s_+e[:,1]*c;ez=e[:,2];v2=v+ez*.16
        ear=np.stack([u,v2,ez],1);ed=ell(ear,(.004,-.004,.002),(.0055,.0165,.0305));ed=smax(ed,-ell(ear,(.0115,-.002,.004),(.0075,.0105,.0205)),.003);ed=smax(ed,-(.0 -ell(ear,(.0,.0,-.0),(.05,.05,.05))),.001);return smin(d,ed,.004)
    return f
def eyefields(q,fem=0):
    x=np.abs(q[:,0]);u=(x-.0305)/.0142;z=q[:,2]-(.0004+.0016*u);h=1-u*u;up=z-.0050*h*(1-.12*u);lo=-z-.0036*h;al=np.maximum(up,lo);fr=q[:,1]>.05;lash=np.maximum(np.maximum(up-.0015,-z),(np.abs(u)-1.03)*.0142)
    iris=np.hypot(x-.0302,q[:,2]-.0008)-.0058;bx=(x-.033)/.0195;bz=q[:,2]-.0190-.0021*(1-(bx-.2)**2)+.0006*bx;brow=np.maximum(np.abs(bz)-.0031*np.clip(1.0-.55*np.maximum(bx,0)-.25*np.maximum(-bx,0),.2,1),(np.abs(bx)-1)*.0195)
    mw=.0205 if fem else .0230;lx=x/mw;top=.0060*(1-lx**2)*(1-.18*np.exp(-(x/.003)**2));bot=.0082*np.sqrt(np.maximum(1-lx**2,0));zl=q[:,2]+.0748-.0040*np.minimum(lx,1)**2;lip_=np.maximum(np.maximum(zl-top,-zl-bot),(lx-1)*mw);return al,lash,iris,brow,lip_,fr
def hairf(b,style):
    fem=b.sex=='f'
    def cap(q,zb,g=(.0,.0,.0),amp=.0017,fr=34):
        ph=np.degrees(np.abs(np.arctan2(q[:,0],q[:,1]+.012)));zz=np.interp(ph,*zb);d=ell(q,(0,-.012,.034),(.0815+g[0],.0985+g[1],.0885+g[2]))
        a=np.arctan2(q[:,0]-.012,q[:,1]+.045);r=np.hypot(q[:,0]-.012,q[:,1]+.045);w=a+.9*np.exp(-r/.03)+.12*np.sin(a*3+1.3);tex=np.sin(w*fr+2*np.sin(a*7)+q[:,2]*30)*.55+np.sin(w*fr*1.9+1+3*np.sin(a*5+q[:,2]*25))*.35
        return smax(d-amp*tex*np.clip(r/.03,0,1),zz+.002*tex-q[:,2],.007)
    man=([0,25,45,58,70,82,92,112,124,140,180],[.046,.047,.046,.034,.004,-.012,.016,.020,-.018,-.048,-.062]);frg=([0,25,45,58,72,83,92,112,124,140,180],[.026,.027,.031,.028,.006,-.010,.018,.022,-.015,-.045,-.060])
    wom=([0,20,38,52,66,80,92,112,124,140,180],[.050,.050,.047,.034,.006,-.016,.012,.016,-.012,-.032,-.040]);wfr=([0,22,36,48,60,74,86,96,112,124,140,180],[.027,.028,.030,.018,-.020,-.040,-.022,.010,.014,-.012,-.032,-.040]);bob=([0,25,40,52,60,75,110,180],[.024,.025,.026,-.02,-.062,-.082,-.085,-.088])
    def lof(P,w,f):
        P=bez(*P,n=6);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);F=np.cross(T,A3(1,0,0));return Loft(P,A3(1,0,0),F,np.linspace(0,1,len(w)),w,f,None,2.2)
    if style=='short':return lambda q:cap(q,man,(-.001,.0,.004))
    if style=='crop':return lambda q:cap(q,man,(-.004,-.004,-.003),.0010,46)
    if style=='fringe':return lambda q:smin(cap(q,frg,(.003,.002,.008),.0024,28),1e3,.001)
    if style=='bob':return lambda q:cap(q,bob,(.006,.004,.002),.0018,40)
    if style=='pony':
        L=lof([(0,-.098,.055),(0,-.135,.045),(0,-.150,-.02),(0,-.142,-.10),(0,-.130,-.185)],[.014,.024,.027,.022,.006],[.014,.022,.024,.019,.005])
        return lambda q:smin(cap(q,wfr if round(b.H*100)%2 else wom,(.0005,.002,.003),.0014,40),L(q)-.0016*np.sin(q[:,0]*620+q[:,1]*200),.006)
    if style=='bun':return lambda q:smin(cap(q,wom,(.0005,.002,.003),.0014,40),ell(q,(0,-.105,.055),(.032,.03,.03))-.0015*np.sin(q[:,0]*500+q[:,2]*300),.005)
    if style=='long':
        g=b.Rh.T@A3(0,0,-1);g[0]*=.3;g=nrm(A3(0,-.10,-1)*.62+g*.38);L=lof([(0,-.055,.03),(0,-.066,-.05),A3(0,-.074,-.05)+g*.09,A3(0,-.076,-.05)+g*.185],[.080,.084,.088,.060],[.045,.042,.030,.010])
        return lambda q:smin(cap(q,wfr if round(b.H*100)%2==0 else wom,(.003,.002,.001),.0016,40),smax(L(q)-.0018*np.sin(q[:,0]*430+4*np.sin(q[:,2]*18)),-(ell(q,(0,.05,-.07),(.062,.085,.11))),.012),.012)
SKIN=['d8a987','cf9c78','e0b596','c79270'];HAIR='1a1512'
# ------------------------------------------------------------------ person: list of parts (V,F,mat,lod1 triangles)
class Person:
    def __init__(s,b,top=None,bottom=None,shoes=None,hair='short',skin=0,haircol=HAIR,glasses=False,hat=None,seat=None,ground=False,sim=True,seed=0):
        s.b,s.parts=b,[];s.skin=C(SKIN[skin],.55);s.top,s.bottom,s.seat,s.sim=top or {},bottom or {},seat,sim;s.ground=ground;s.hat=hat;s.fields=[]
        s.collider();s.garments();s.limbs(shoes or {});s.head(hair,C(haircol,.62),glasses,hat)
    def add(s,V,F,m,n2,n1,keep=None):
        F=tri(F);V,F=compact(V,F)
        if len(F)<4:return
        a=deci(V,F,n2,keep);c=deci(V,F,n1) if n1 else None;s.parts.append((a[0],a[1],m,c))
    def collider(s):
        b=s.b;f=b.whole;L=[b.torso.box(.05)]+[q.box() for q in b.up+b.fo+b.th+b.shn]+[b.neck.box()];V,F=nets(f,*bbox(L),.013,1);s.col=(V,tri(F))
    def garments(s):
        b=s.b;k=b.k;t=s.top;z=np.linspace(-.09,.56,40);nz=np.linspace(0,1,40);S_=lambda a:np.interp(z,b.tz,a)
        W,Fr,Bk=S_(b.tw),S_(b.tf),S_(b.tb)
        # trousers / shorts first (the shirt hangs over them)
        p=s.bottom;kind=p.get('kind','long')
        if kind!='none':
            ez=p.get('ease',.012);wz=p.get('waist',.115);To=Loft(b.cs,b.XX,b.FF,nz,W+.007,Fr+.008,Bk+.008,2.35);LG=[]
            T1={'long':1.93,'shorts':.80,'hot':.36,'run':.45,'crop':1.62,'skirt':.72}[kind] if 'len' not in p else p['len']
            for i in(0,1):
                th,sn=b.th[i],b.shn[i];e0=np.interp([0,.15,.35,.6,.85,1],[0,.4,1],[.008,ez,ez*(1.7 if T1<1 else 1.15)]);a=Loft(th.c,th.X,th.F,th.S,th.w+e0,th.f+e0*.8,th.b+e0,2.1,1.0)
                e1=np.interp(sn.S,[0,.3,1],[ez*1.25,ez*1.1,ez*p.get('flare',1.9)+.006]);c=Loft(sn.c,sn.X,sn.F,sn.S,sn.w+e1,sn.f+e1,sn.b+e1*.7,2.1,1.0);LG.append((a,c))
            def leg(q,i):a,c=LG[i];return smin(a(q),c(q),.03) if T1>.85 else a(q)
            def f(q):return smin(smin(leg(q,0),leg(q,1),.012 if kind!='skirt' else .14),To(q),.045)
            def lt(q):
                o=[]
                for i in(0,1):u=(q-b.hip[i])@nrm(b.kn[i]-b.hip[i])/b.lt;v=(q-b.kn[i])@nrm(b.an[i]-b.kn[i])/b.ls;o.append(np.where((b.th[i](q)<b.shn[i](q))|(v<0),np.minimum(u,1.0) if T1>1 else u,1+np.maximum(v,0)))
                if kind=='skirt':return (o[0]+o[1])/2
                return np.where(b.th[0](q)<b.th[1](q),o[0],o[1]) if T1<1 else np.where(leg(q,0)<leg(q,1),o[0],o[1])
            bx=[To.box()]+[q.box(.03) for a in LG for q in(a[:1] if T1<.85 else a)];h=.0105 if T1>1 else .009;V,F=nets(f,*bbox(bx),h);V,F,_=split(V,F,(lt(V)-T1)*b.lt);sp=b.spine(V);tm=lt(V);V,F,_=split(V,F,np.where(To(V)<np.minimum(LG[0][0](V),LG[1][0](V)),(sp-wz)*k,-1));V,F=compact(V,F);l=comps(F,len(V));u,c=np.unique(l,return_counts=True)
            V,F=compact(V,F[l[F[:,0]]==u[c.argmax()]]) if c.max()>.85*len(V) else (V,F);sp=b.spine(V);tm=lt(V);pin=np.where((sp>wz-.05)&(To(V)<.012)&(tm<.4),1.,0.)
            if T1>1.7:pin=np.maximum(pin,np.where(tm>T1-.03,.15,0))
            s.trs=f;V=folds(b,V,F,'leg',p.get('fold',.013 if T1>1 else .008),b.H*100%7);V=s.fold(V,F,pin,p,.03)
            F0=F;s.trm=(V,F);V,F=lip(V,F,b.whole);s.add(V,F,p.get('mat',C('2b2d33',.9)),p.get('n2',9000 if T1>1 else 5000),p.get('n1',330 if T1>1 else 260));s.trv=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(map(int,q)) for q in F0])
        if t.get('kind')!='none':
            ez=t.get('ease',.016);sl=t.get('sleeve',.58);hem=t.get('hem',-.015);ch=S_(b.tw);iw=int(np.argmin(abs(z-.36)));lo=z<.36
            w=W+ez;fr=Fr+ez;bk=Bk+ez*.9;hang=t.get('hang',.75);w=np.where(lo,np.maximum(w,w*(1-hang)+hang*(W[iw]+ez)*np.interp(z,[-.09,.36],[1.04,1])),w);fr=np.where(lo,np.maximum(fr,fr*(1-hang)+hang*(Fr[iw]+ez+.006)*np.interp(z,[-.09,.36],[.98,1])),fr);bk=np.where(lo,np.maximum(bk,bk*(1-hang)+hang*(Bk[iw]+ez)*np.interp(z,[-.09,.36],[1.06,1])),bk)
            if b.sex=='f':fr=fr+np.interp(z,[.2,.33,.42],[.0,.018,0])
            w=np.where(z>.46,W+.006,w);To=Loft(b.cs,b.XX,b.FF,nz,w,fr,bk,2.4,1.1);SL=[]
            for i in(0,1):
                u,o=b.up[i],b.fo[i];e=np.interp(u.S,[0,.3,.6,1],[-.002,.011,.013,.013])+t.get('sl_ease',.011)*np.interp(u.S,[0,.3,1],[.0,.8,1.2])*(1 if sl<1 else .7);a=Loft(u.c,u.X,u.F,u.S,u.w+e,u.f+e,u.b+e,2.05,.6)
                if sl<1:   # the tube ends just past the hem, so it cannot melt into the chest
                    fr_=min(1,max(sl,.1)+.12);Sq=np.linspace(0,1,7);iq=lambda z_:np.interp(Sq*fr_,u.S,z_);a=Loft([u.c[0],u.c[0]+(u.c[1]-u.c[0])*fr_],u.X[0],u.F[0],Sq,iq(a.w),iq(a.f),iq(a.b),2.05,.6)
                e=np.interp(o.S,[0,1],[.014,.007]);c=Loft(o.c,o.X,o.F,o.S,o.w+e,o.f+e+.004,o.b+e+.004,2.05,.8);SL.append((a,c))
            def slv(q,i):a,c=SL[i];return a(q) if sl<1 else smin(a(q),c(q),.025)
            def sho(q,i):return smin(np.linalg.norm(q-b.sh[i],axis=1)-.048*b.ag-.007,slv(q,i),.02)
            tank=sl<=0;dress=t.get('dress')
            if dress:
                TH=[Loft(b.th[i].c,b.th[i].X,b.th[i].F,b.th[i].S,b.th[i].w+.022,b.th[i].f+.02,b.th[i].b+.014,2.1,1.) for i in(0,1)];mc=[(b.hip[0]+b.hip[1])/2,(b.kn[0]+b.kn[1])/2];sw=np.linalg.norm(b.kn[0]-b.kn[1])/2;ax=nrm(mc[1]-mc[0]);lat=nrm(b.Rp[:,0]-ax*(b.Rp[:,0]@ax));TH.append(Loft(mc,lat,np.cross(ax,lat)*(1 if np.cross(ax,lat)[2]>0 else -1),[0,1],[.15,sw+.05],[.09,.065],[.09,.05],2.6,1.))
            def f(q):
                d=To(q)
                for i in(0,1):
                    d=smin(d,sho(q,i),.034) if not tank else smin(d,np.linalg.norm(q-b.sh[i],axis=1)-.052*b.ag-.004,.03)
                d=smin(d,b.neck(q)-.006,.02)
                if dress:
                    for g in TH:d=smin(d,g(q),.05)
                return d
            bx=[To.box(.01)]+[q.box() for a in SL for q in(a if sl>1 else a[:1])]+([g.box() for g in TH] if dress else []);V,F=nets(f,*bbox(bx),.0098)
            nc,Rn=b.at(.525);nk=t.get('neck',(.078,.062));q=(V-nc-Rn[:,1]*.022*k)@Rn;V,F,_=split(V,F,np.where(b.spine(V)>.40,(1-np.sqrt((q[:,0]/nk[0]/k)**2+(np.where(q[:,1]>0,q[:,1]/(nk[1]+t.get('vee',.0)),q[:,1]/.098)/k)**2+(np.minimum(q[:,2],0)/(.050+t.get('vee',0))/k)**2))*.07,-1));V,F,_=split(V,F,np.where(b.spine(V)>.45,(b.spine(V)-.552)*k,-1))
            for i in(0,1):
                if tank:
                    R=b.Rc;q=V-b.sh[i];m=np.abs(q@R[:,0])*0+ (q@R[:,0])*(1 if i==0 else -1);V,F,_=split(V,F,np.where(b.spine(V)>.27,np.minimum(.062*k-np.linalg.norm(q-R[:,2]*((q@R[:,2])*.25)[:,None],axis=1),m+.045),-1));continue
                u=(V-b.sh[i])@nrm(b.el[i]-b.sh[i])/b.la[0];v=(V-b.el[i])@nrm(b.wr[i]-b.el[i])/b.la[1];uu=u if sl<1 else np.where((b.up[i](V)<b.fo[i](V))|(v<0),np.minimum(u,1.),1+np.maximum(v,0));lim=np.minimum((uu-sl)*b.la[0],To(V)-.010);V,F,_=split(V,F,np.where(sho(V,i)<.02,lim,-1))
            if 0<sl<1:   # an arm held across the chest: the sleeve mouth would leave a hole in the shirt front, close it with a patch of the plain torso
                Vp,Fp=nets(lambda q:To(q)+.003,*bbox([To.box()]),.013);c=Vp[Fp].mean(1);ok=np.zeros(len(Fp),bool);sp=b.spine(c)
                for i in(0,1):
                    u=(c-b.sh[i])@nrm(b.el[i]-b.sh[i])/b.la[0];n_=(sho(c,i)<0)&(u>sl-.03)&(sp<.44)
                    if n_.any():m0=c[n_].mean(0);R_=np.linalg.norm(c[n_]-m0,axis=1).max()+.045;ok|=(np.linalg.norm(c-m0,axis=1)<R_)&(sp<.47)&(sp>hem+.05)
                if ok.any():s.add(Vp,Fp[ok],t.get('mat',C('f4f4f2',.9)),700,40)
            if dress:
                u=(V-mc[0])@ax/np.linalg.norm(mc[1]-mc[0]);V,F,_=split(V,F,(u-dress)*b.lt)
            else:
                sp=b.spine(V);V,F,_=split(V,F,np.where(To(V)<.02,(hem-sp)*k,-1))
            V,F=compact(V,F);l=comps(F,len(V));u,c=np.unique(l,return_counts=True);V,F=compact(V,F[l[F[:,0]]==u[c.argmax()]]);sp=b.spine(V);e=np.unique(border(F));pin=np.zeros(len(V));q=(V-nc)@Rn
            near=np.min(np.linalg.norm(V[:,None]-V[e[sp[e]>.45]][None][:,::3],axis=2),1) if (sp[e]>.45).any() else np.ones(len(V));pin=np.where(near<.022,1.,0.)
            if sl>1:
                for i in(0,1):pin=np.maximum(pin,np.where(np.linalg.norm(V-b.wr[i],axis=1)<.06,.4,0))
            s.shf=f;V0=V;V=folds(b,V,F,'shirt',t.get('fold',.014),b.H*100%7);V=V0+(V-V0)*np.clip((near-.01)/.05,0,1)[:,None];V=s.fold(V,F,pin,t,.03,getattr(s,'trm',None),near)
            if t.get('rib',1):V=V+vnorm(V,F)*(np.where(near<.014,.0025,0))[:,None]
            F0=F;V,F=lip(V,F,lambda q:np.minimum(b.whole(q),s.trs(q)) if kind!='none' else b.whole(q),deep=.03);m=t.get('mat',C('f4f4f2',.9))
            if t.get('stripes'):
                P,sm=t['stripes'];q=b.spine(V)*k;V,Fa,Fb=split(V,F,np.sin(q/P*2*math.pi)+.25);V2,F2=compact(V,Fa);s.add(V2,F2,m,5000,205);s.add(*compact(V,Fb),C(sm,.9),5000,205)
            else:s.add(V,F,m,t.get('n2',9000),t.get('n1',390))
            s.shv=BVHTree.FromPolygons([tuple(v) for v in V],[tuple(map(int,q)) for q in F0 if max(q)<len(V)])
            if t.get('print'):s.badge(*t['print'])
    def fold(s,V,F,pin,o,grow,under=None,fade=None):
        if s.sim and not os.environ.get('NOSIM'):
            col=s.col if under is None else (np.concatenate([s.col[0],under[0]]),np.concatenate([s.col[1],under[1]+len(s.col[0])]))
            r=drape(V,F,pin,col,o.get('frames',26),o.get('grow',grow),o.get('bend',.06),floor=0.004 if s.ground else s.seat,stiff=o.get('stiff',9));m=np.where(pin>=1,.3,1.);r=smooth(r,F,1,.25,m)
            r=folds(s.b,r,F,'shirt' if under is not None or o is s.top else 'leg',o.get('fold',.011)*(np.clip((fade-.01)/.05,0,1) if fade is not None else 1),s.b.H*100%7)
            if under is not None:
                t=BVHTree.FromPolygons([tuple(v) for v in under[0]],[tuple(map(int,q)) for q in under[1]])
                low=np.nonzero((s.b.spine(r)<.20)&(s.b.torso(r)<.075))[0]
                for _ in range(3):
                    for i in low:
                        v=r[i]
                        c,n,_i,d=t.find_nearest(Vector(v),.06)
                        if c is not None:
                            h=(Vector(v)-c).dot(n)
                            if h<.010:r[i]=v+np.array(n)*(.010-h)
                    r=smooth(r,F,1,.2)
            return r
        return V
    def badge(s,sm,cx,cz,w,h,shape='rect'):
        """flat print on the chest: small patch projected onto the draped shirt"""
        b=s.b;c,R=b.at(cz);n,m_=10,8;V=[];ok=1
        for i in range(n+1):
            for j in range(m_+1):
                u,v=(2*i/n-1),(2*j/m_-1)
                if shape=='disc':u,v=u*math.sqrt(1-v*v/2),v*math.sqrt(1-u*u/2)
                o=c+R[:,0]*(cx+u*w)+R[:,2]*v*h+R[:,1]*.5;h_=s.shv.ray_cast(Vector(o),Vector(-R[:,1]),.6)
                if h_[0] is None:return
                V.append(np.array(h_[0])+R[:,1]*.0022)
        F=[(i*(m_+1)+j,(i+1)*(m_+1)+j,(i+1)*(m_+1)+j+1,i*(m_+1)+j+1) for i in range(n) for j in range(m_)];s.parts.append((np.array(V),tri(np.array(F)),C(sm,.9),None))
    def limbs(s,sh):
        b=s.b;t=s.top;sl=t.get('sleeve',.58);hid=lambda V,F,f,m=.012:F[~(f(V[F].mean(1))<-m)]
        tf=getattr(s,'shf',None) if t.get('kind')!='none' else None;pf=getattr(s,'trs',None)
        for i in(0,1):
            hf=handf(b,i);lo,hi=bbox([b.fo[i].box()] + ([b.up[i].box()] if sl<1 else [])+[(b.wr[i]-.02,b.wr[i]+.02)],.02);e=b.wr[i]+nrm(b.hand[i]['d'])*.13;lo=np.minimum(lo,e-.10);hi=np.maximum(hi,e+.10)
            f=lambda q:smin(hf(q),b.up[i](q),.018) if sl<1.05 else hf(q)
            if sl<=0:lo,hi=np.minimum(lo,b.sh[i]-.14),np.maximum(hi,b.sh[i]+.14);f=lambda q:np.minimum(hf(q),b.trunk(q))
            V,F=nets(f,lo,hi,.0036 if sl>0 else .0042);F=tri(F)
            if sl<=0:
                c=V[F].mean(1);F=F[(np.minimum(b.up[i](c),hf(c))<.012)|(np.linalg.norm(c-b.sh[i],axis=1)<.125)]
            if sl>0:
                a=(V-b.sh[i])@nrm(b.el[i]-b.sh[i])/b.la[0]
                if sl<1:F=F[~((a[F]<sl-.20).all(1)&(b.up[i](V[F].mean(1))<.03))]
                else:
                    v=(V-b.el[i])@nrm(b.wr[i]-b.el[i])/b.la[1];F=F[~(v[F]<min(sl-1.12,.9)).all(1)]
            V,F=compact(V,F);d=np.linalg.norm(V-b.wr[i],axis=1);q=(V-b.wr[i])@hf.M;keep=np.clip((q[:,1]-.05)/.04,0,1)*.6;s.add(V,F,s.skin,4200 if sl<1 else 3000,200 if sl<1 else 150,keep)
        # legs below the hem
        T1=s.bottom.get('len',{'long':1.93,'shorts':.80,'hot':.36,'run':.45,'crop':1.62,'skirt':.72,'none':t.get('dress') or .5}[s.bottom.get('kind','long')])
        for i in(0,1):
            if T1<1.8 and sh.get('kind')!='none':
                L=[b.shn[i].box()]+([b.th[i].box()] if T1<1.1 else []);f=(lambda q:smin(b.th[i](q),b.shn[i](q),.022)) if T1<1.1 else b.shn[i]
                def f2(q,f=f):  # knee cap, ankle bones
                    d=f(q);return smin(d,np.linalg.norm(q-b.kn[i]-b.pl[i]*.022*b.lg,axis=1)-.036*b.lg,.02) if T1<1.1 else d
                V,F=nets(f2,*bbox(L),.0085);F=tri(F);a=(V-b.hip[i])@nrm(b.kn[i]-b.hip[i])/b.lt;v=(V-b.kn[i])@nrm(b.an[i]-b.kn[i])/b.ls;F=F[~((a[F]<T1-.16).all(1)&(b.th[i](V[F].mean(1))<.03))] if T1<1.1 else F[~(v[F]<T1-1.15).all(1)];s.add(V,F,s.skin,2600,120)
            s.shoe(i,sh)
    def shoe(s,i,o):
        b=s.b;k=b.k*(1 if b.sex=='m' else .97);ft=b.feet[i];t=nrm(ft['t']);sh=b.shn[i];up=ft.get('u');up=nrm(up) if up is not None else nrm(np.cross(t,np.cross(A3(0,0,1),t)));up=nrm(up-t*(up@t));X=np.cross(t,up);sg=1 if X@b.Rp[:,0]>0 else -1;X=X*sg;inn=-1 if i==0 else 1
        M=np.stack([X,t,up],1);O=b.an[i]-up*.082*k;kind=o.get('kind','trainer');S=np.array([-.062,-.05,-.02,.02,.07,.115,.155,.19,.205]);hw=np.array([.014,.027,.033,.032,.038,.0465,.0465,.036,.017]);cx=np.array([0,0,0,.001,.004,.006,.002,-.006,-.010])*(1 if i==0 else -1);cx=-cx*-1
        zt=np.array([.050,.066,.080,.086,.073,.056,.046,.036,.024])
        def out(q):y=np.clip(q[:,1],S[0],S[-1]);w=np.interp(y,S,hw);return y,w,np.interp(y,S,cx)
        def sole(q,g=.004,z1=.026):
            q=q/k;y,w,c=out(q);d2=np.hypot(np.maximum(np.abs(q[:,0]-c)-w,0),q[:,1]-y)+np.minimum(np.maximum(np.abs(q[:,0]-c)-w,np.abs(q[:,1]-.0715)-.1335),0)-g;top=z1+.010*sst(.15,.21,q[:,1])+.006*sst(0,-.05,q[:,1]);bot=.008*sst(.13,.21,q[:,1]);dz=np.maximum(q[:,2]-top,bot-q[:,2]);return smax(d2,dz,.006)*k
        def upper(q):
            q=q/k;y,w,c=out(q);h=np.interp(y,S,zt);u=np.abs(q[:,0]-c)/(w+.001);v=np.abs(q[:,2]-.012)/(h-.012);a=np.abs(q[:,1]-y)/.012;K=(u**2.4+v**2.2+a**2.2)**(1/2.3)+1e-9;d=np.sqrt((q[:,0]-c)**2+(q[:,2]-.012)**2+(q[:,1]-y)**2)*(1-1/K);return d*k
        lo,hi=O-.23*k,O+.23*k;loc=lambda q:(q-O)@M;leg=lambda q:sh(q);cu=C({'f3f3f1':'e9e8e3','f0f0ee':'e4e3de','efe6da':'e8dccb'}.get(o.get('col','f0f0ee'),o.get('col','f0f0ee')),.7);cs=C(o.get('sole','f2f2ef'),.7);bx=lambda a,c:(np.min([O+M@A3(x,y,z)*k for x in(-.07,.07) for y in(-.09,.23) for z in(a,c)],0),np.max([O+M@A3(x,y,z)*k for x in(-.07,.07) for y in(-.09,.23) for z in(a,c)],0))
        if kind=='trainer':
            col_=lambda q:cone(q/k,(0,-.012,.06),(0,-.022,.098),.040,.040)*k
            f=lambda p:(lambda q:smax(smin(upper(q),col_(q),.02),q[:,2]-.094*k,.006))(loc(p));V,F=nets(f,*bx(-.01,.13),.0062);q=loc(V)/k;y=q[:,1]
            V,Fa,Fb=split(V,F,np.maximum(np.maximum(np.abs(q[:,0]-np.interp(y,S,cx))-.0135-.004*sst(.02,.10,y),.028-y),np.maximum(y-.112,.045-q[:,2])));V,Fc,Fb=split(V,Fb,np.maximum(loc(V)[:,1]/k+.030,.034-loc(V)[:,2]/k));s.add(*compact(V,Fc),C(o.get('tab',{'f3f3f1':'c9d2cf','f0f0ee':'2f5f8a','2c3038':'6f7680'}.get(o.get('col','f0f0ee'),o.get('sole','f2f2ef'))),.8),200,0);s.parts[-1]=(*s.parts[-1][:3],None);s.add(*compact(V,Fb),cu,1200,60);s.add(*compact(V,Fa),C(o.get('tongue','cfcfcb' if o.get('col','f0f0ee')[0] in 'ef' else o.get('sole','f2f2ef')),.8),260,0)
            lc=Acc();lc.push(M*k,O)
            for y in(.036,.054,.072,.090):
                z=float(np.interp(y,S,zt));xc=float(np.interp(y,S,cx))
                for q in(1,-1):lc.pipe([(xc-.0185,y-.004*q,z-.0052),(xc-.007,y-.0015*q,z+.0012),(xc+.007,y+.0015*q,z+.0012),(xc+.0185,y+.004*q,z-.0052)],.0021,C(o.get('lace','e9e9e6' if o.get('col','f0f0ee')[0] not in 'ef' else 'f7f7f5'),.8),4,cap=False)
            s.acc(lc);V,F=nets(lambda p:sole(loc(p)),*bx(-.02,.06),.0062);s.add(V,F,cs,800,36)
            c=C(o.get('sock','eeeeec'),.9);T1=s.bottom.get('len',{'long':1.93,'shorts':.80,'hot':.36,'run':.45,'crop':1.62,'skirt':.72,'none':.5}[s.bottom.get('kind','long')]);h=o.get('sockh',.10)
            ax=nrm(b.kn[i]-b.an[i]);L=b.limb(b.an[i]-ax*.02,b.an[i]+ax*(h if T1<1.7 else .12),b.pl[i],[0,1],[.0335,.035+.03*h],[.0345,.0355+.02*h],[.037,.0375+.05*h],b.lg*(1.05 if T1<1.7 else .95));V,F=nets(L,*bbox([L.box()]),.0085);V,F=compact(V,F);s.add(V,F,c,420,24)
        else:   # slides / sandals: bare foot on a thick sole
            foot=lambda p:(lambda q:smin(np.where(1,upper(q*A3(1.10,1.05,1.12)+A3(0,0,-.018)*k),0),leg(p),.03))(loc(p));V,F=nets(foot,*bx(-.0,.14),.0062);s.add(V,F,s.skin,1100,60);V,F=nets(lambda p:sole(loc(p),.005,.024),*bx(-.02,.06),.0065);s.add(V,F,cs,700,36)
            st=lambda p:(lambda q:smax(upper(q*A3(1.08,1.04,1.10)+A3(0,0,-.018)*k)-.0045,np.abs(q[:,1]-.10*k)-.034*k,.002))(loc(p));V,F=nets(st,*bx(-.0,.10),.0045);s.add(V,F,cu,900,30)
    def head(s,style,hc,glasses,hat):
        b=s.b;fem=b.sex=='f';hf=headf(b,fem);sc=b.hs;Rh=b.Rh;loc=lambda p:(p-b.hc)@Rh/sc;tf=getattr(s,'shf',None)
        def f(p):
            q=loc(p);return smin(hf(q)*sc,smin(b.neck(p),b.torso(p),.03),.022)
        nc,_=b.at(.44);lo,hi=np.minimum(b.hc-.135*sc,nc-A3(.13,.13,0)),np.maximum(b.hc+.135*sc,nc+A3(.13,.13,0));V,F=nets(f,lo,hi,.0040);F=tri(F);q=loc(V);sp=b.spine(V);bad=(q[:,2]<-.12)&(sp<.425);F=F[~bad[F].any(1)]
        if s.top.get('kind')!='none':
            # keep only what the neck opening can show
            rc,Rn=b.at(.525);c=V[F].mean(1);w=(c-rc)@Rn/b.k;F=F[~((np.hypot(w[:,0]*.85,w[:,1])>.095+s.top.get('vee',0)*.6+(.03 if s.top.get('sleeve',.58)<=0 else 0))&((loc(c)[:,2])<-.12))]
        V,F=compact(V,F);q=loc(V);keep=np.clip((q[:,1]-.045)/.03,0,1)*np.clip((.05-q[:,2])/.02,0,1)*(q[:,2]>-.11);n1=400
        a=deci(V,F,n1);V,F=deci(V,F,8600,keep*.9);al,la,ir,br,lp,fr=eyefields(loc(V),fem);e=.05;V,Fe,F=split(V,F,np.where(fr,al,1));q=loc(V)
        def sub(V,F,s_,m,n1=0,mv=None):
            V,Fi,Fo=split(V,F,s_)
            if len(Fi):
                P,G=compact(V,Fi)
                if mv is not None:P=mv(P)
                s.parts.append((P,G,m,(P,G) if n1 else None))
            return V,Fo
        X_=lambda k_,V:(lambda r:np.where(r[5],r[k_],1.))(eyefields(loc(V),fem));back=lambda P:P-Rh[:,1]*.0009*sc
        V,Fe=sub(V,Fe,X_(2,V),C('1d130e',.12),0,back);s.parts.append((*[(back(x[0]),x[1]) for x in[compact(V,Fe)]][0],C('e6e2dc',.25),None))
        V,F=sub(V,F,X_(1,V),C('241a16',.6));lc={'d8a987':'bd7467','cf9c78':'b06a5c','e0b596':'c9777a','c79270':'a5604f'}
        V,F=sub(V,F,X_(4,V),C([lc[h] for h in SKIN if C(h,.55)==s.skin][0],.4));P,G=compact(V,F);s.parts.append((P,G,s.skin,None));bv=BVHTree.FromPolygons([tuple(v) for v in P],[tuple(map(int,f_)) for f_ in G])
        for x in(1,-1):
            B_=[]
            for u in np.linspace(0,1,12):
                xx=.0125+.0385*u;z=.0185+.0052*math.sin(math.pi*min(u*.86+.02,1))+(-.0006 if fem else .0004);hw=(.0021 if fem else .0032)*(min(1,.55+3*u) if u<.5 else 1-.85*((u-.5)/.5)**1.3)
                for v in(-1,1):
                    o=b.hc+Rh@A3(x*xx,.2,z+hw*v)*sc;h=bv.ray_cast(Vector(o),Vector(-Rh[:,1]),.3);B_.append(np.array(h[0])+Rh[:,1]*.0011*sc if h[0] is not None else b.hc+Rh@A3(x*xx,.08,z)*sc)
            G=np.array([(2*i,2*i+2,2*i+3,2*i+1) for i in range(11)]);G=G if np.cross(B_[2]-B_[0],B_[1]-B_[0])@Rh[:,1]>0 else G[:,::-1];s.parts.append((np.array(B_),tri(G),C('2a211c' if hc!=C('8d8a86',.62) else '77736e',.8),None))
        # lod 1 head: decimated head, eyes / brows / mouth as few triangles
        s.parts.append((None,None,s.skin,a));dk=C('241a16',.6);bv=BVHTree.FromPolygons([tuple(v) for v in a[0]],[tuple(map(int,f_)) for f_ in a[1]])
        for m,L in((dk,[[(x*.017,0),(x*.030,.0048),(x*.044,.0015),(x*.030,-.0035)] for x in(1,-1)]),(hc,[[(x*.014,.016),(x*.030,.0245),(x*.052,.018),(x*.030,.0195)] for x in(1,-1)]),(C([lc[h] for h in SKIN if C(h,.55)==s.skin][0],.4),[[(-.022,-.0735),(0,-.067),(.022,-.0735),(0,-.082)]])):
            for pl in L:
                P=[]
                for x,z in pl:
                    o=b.hc+Rh@A3(x,.2,z)*sc;h=bv.ray_cast(Vector(o),Vector(-Rh[:,1]),.3);P.append(np.array(h[0]) + Rh[:,1]*.0015 if h[0] is not None else b.hc+Rh@A3(x,.09,z)*sc)
                P=np.array(P);n=np.cross(P[1]-P[0],P[2]-P[0]);G=np.array([(0,1,2),(0,2,3)]);G=G if n@Rh[:,1]>0 else G[:,::-1];s.parts.append((None,None,m,(P,G)))
        h=hairf(b,style)
        def ff(p):
            q=loc(p);d=h(q)
            if hat:d=np.where(q[:,2]>.036,smax(d,ell(q,(0,-.012,.034),(.081,.0975,.10 if hat[0]!='straw' else .087)),.004),d)
            return d*sc
        V,F=nets(ff,b.hc-(.17 if style!='long' else .27)*sc,b.hc+.17*sc,.0043);c=hf(loc(V[F].mean(1)));F=tri(F[c>-.006]);V=smooth(V,F,1,.4);l=comps(F,len(V));u,ct=np.unique(l[F[:,0]],return_counts=True);F=F[np.isin(l[F[:,0]],u[ct>60])];s.add(V,F,hc,3600 if style!='long' else 4600,270)
        s.locks(style,hc,hf,hat)
        ac=Acc();ac.push(Rh*sc,b.hc);a1=Acc();a1.push(Rh*sc,b.hc)
        if glasses:
            m=C('1a1a1c',.35) if glasses is True else C(glasses,.3,.8)
            for x in(1,-1):
                P=[(x*(.0335+.0245*math.copysign(abs(math.cos(t))**.75,math.cos(t))),.0935-.004*abs(math.cos(t)),-.003+.0195*math.copysign(abs(math.sin(t))**.8,math.sin(t))) for t in np.linspace(0,2*math.pi,20,endpoint=False)];ac.pipe(P,.0013,m,5,closed=True);ac.pipe([(x*.058,.0895,.004),(x*.0755,.075,.006),(x*.0785,.0,.004),(x*.077,-.012,-.006)],.0014,m,5);a1.pipe([P[i] for i in(0,4,10,16)],.0022,m,3,closed=True)
            ac.pipe([(-.0095,.0925,.002),(0,.0955,.004),(.0095,.0925,.002)],.0013,m,5)
        if hat:s.hatm(ac,a1,hat)
        for A_,j in((ac,0),(a1,1)):
            if A_.v:
                V=np.array(A_.v)
                for m in dict.fromkeys(A_.m):
                    F=[(q if np.linalg.det(Rh)>0 else q[::-1]) for q,mm in zip(A_.f,A_.m) if mm==m];F=np.array([t for q in F for t in[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]]);P,G=compact(V,F);s.parts.append((P,G,m,None) if j==0 else (None,None,m,(P,G)))
    def locks(s,style,hc,hf,hat):
        """tapered strands over the hair volume: they break the outline and make the parting, fringe and nape"""
        b=s.b;rg=np.random.default_rng(int(b.H*1000)+len(style));ac=Acc();ac.push(b.Rh*b.hs,b.hc);K=A3(.012,-.045,.0);c0=A3(0,-.012,.034);E={'short':(.0835,.1005,.0935),'crop':(.0785,.0955,.0865),'fringe':(.0855,.1015,.0975),'bob':(.0885,.1035,.0915),'long':(.0855,.1015,.0905),'pony':(.083,.1015,.0925),'bun':(.083,.1015,.0925)}[style];E=A3(*E)
        def pt(ph,z,lift):   # point of the hair surface at azimuth ph, height z
            zz=(z-c0[2])/E[2];r_=math.sqrt(max(1-min(max(zz,-.35),1)**2,0)) if zz>-.35 else math.sqrt(1-.35**2)*(1-.10*(-.35-zz));return A3(math.sin(ph)*(E[0]*r_+lift),c0[1]+math.cos(ph)*(E[1]*r_+lift),z)
        def edge(ph):
            a=abs(math.degrees(ph));T_={'short':([0,30,50,62,75,86,95,112,126,145,180],[.040,.044,.040,.026,.002,-.006,.018,.022,-.012,-.040,-.056]),'crop':([0,30,50,62,75,86,95,112,126,145,180],[.043,.044,.042,.030,.002,-.006,.016,.020,-.012,-.042,-.056]),'fringe':([0,30,48,62,75,86,95,112,126,145,180],[.020,.023,.024,.014,.0,-.012,.012,.016,-.016,-.044,-.062]),'bob':([0,30,42,52,60,80,120,180],[.022,.023,.022,-.01,-.074,-.086,-.09,-.092]),'long':([0,28,40,52,62,75,88,100,180],[.024,.026,.022,-.01,-.055,-.075,-.05,-.03,-.03]),'pony':([0,30,42,52,62,70,80,180],[.022,.024,.026,.014,-.028,-.052,.05,.05]),'bun':([0,20,38,52,62,72,82,180],[.052,.050,.046,.030,-.012,-.040,.05,.05])}[style];return float(np.interp(a,*T_))
        n={'crop':120,'short':200,'fringe':210,'bob':210,'long':150,'pony':62,'bun':62}[style]
        for i in range(n):
            ph=rg.uniform(-math.pi,math.pi) if style not in('pony','bun') else rg.uniform(-1.25,1.25);ze=edge(ph)+rg.normal(0,.0045);top=.112 if not hat else .040
            if hat and ze>.024:continue
            lay=rg.uniform(0,1)**.7;z1=ze+(1-lay)*(.085-ze)*(.75 if style in('short','fringe','crop') else .25);z0=min(z1+rg.uniform(.05,.08),top-.001) if z1<top-.02 else z1+.01
            if z0<=z1+.008:continue
            tw=rg.normal(0,.20)+(.25 if style!='crop' else .1)*(1 if ph>-.3 else -1)*(1 if abs(ph)<1.2 else .2);P=[];m=5
            for j in range(m+1):
                t=j/m;lf=-.004+.0065*math.sin(math.pi*min(t*1.15,1))*rg.uniform(.6,1.2)+(.0035*t if style in('short','fringe') else -.001*t);P.append(pt(ph-tw*(1-t),z0+(z1-z0)*t**.9,lf))
            P=np.array(P);w=rg.uniform(.0045,.0085)*(.8 if style=='crop' else 1);R_=np.array([.5,1,1.05,.9,.6,.08])*w;N=P-c0;N[:,2]*=.8
            T_=np.gradient(P,axis=0);V=[]
            for q,r_,n_,t_ in zip(P,R_,N,T_):
                t_=nrm(t_);n_=nrm(n_-t_*(n_@t_));x=np.cross(t_,n_);V+=[q+x*r_,q+n_*r_*.42,q-x*r_,q-n_*r_*.3]
            F=[(j*4+k,(j+1)*4+k,(j+1)*4+(k+1)%4,j*4+(k+1)%4) for j in range(m) for k in(0,1)];ac.add(V,F,hc)
        V=np.array(ac.v)
        if len(V):
            F=tri(np.array(ac.f));N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);o=(V[F].mean(1)-(b.hc+b.Rh@c0*b.hs));F=np.where(((N*o).sum(1)<0)[:,None],F[:,::-1],F);s.parts.append((V,F,hc,None))
    def hatm(s,ac,a1,hat):
        kind,col=hat[:2];m=C(col,.85)
        for A_,n,r in((ac,36,9),(a1,12,3)):
            V=[];F=[]
            if kind=='cap':
                cx=lambda t,u:(.0880*math.cos(u)*math.cos(t),-.012+.1055*math.cos(u)*math.sin(t),.045+.077*math.sin(u))
                for j in range(r):
                    u=-.12+(math.pi/2+.10)*j/(r-1)*.995
                    for i in range(n):V.append(cx(2*math.pi*i/n,u))
                F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(r-1) for i in range(n)]+[tuple(range((r-1)*n,r*n))];A_.add(V,F,m)
                V=[];N=n//2;q=[(0,0),(.5,.0),(1,0)]
                for top in(1,0):
                    for j in range(3):
                        for i in range(N+1):
                            t=math.radians(25+130*i/N);g=j/2;x,y=.0865*math.cos(t),-.012+.102*math.sin(t);ex=math.sin(math.pi*i/N)**.6*.068*g;V.append((x*(1+.05*g),y+ex,.040-.020*g*g-.028*(x/.0865)**2*g-(0 if top else .003)))
                w=N+1;F=[]
                for j in range(2):
                    for i in range(N):a,b_,c,d=j*w+i,(j+1)*w+i,(j+1)*w+i+1,j*w+i+1;F+=[(a,b_,c,d),(3*w+d,3*w+c,3*w+b_,3*w+a)]
                F+=[(2*w+i,5*w+i,5*w+i+1,2*w+i+1) for i in range(N)];A_.add(V,F,m)
                if n>20:A_.disc((0,-.012,.1205),.006,m,(0,0,1),10,.004)
            else:
                pr=[(.165,.012),(.150,.030),(.10,.046),(.090,.050),(.088,.085),(.078,.118),(.04,.128),(.0,.129)] if n>20 else [(.165,.012),(.09,.05),(.08,.118),(0,.129)]
                for q,z in pr:
                    for i in range(n):t=2*math.pi*i/n;V.append((q*math.cos(t)*.94,-.012+q*1.06*math.sin(t),z+(.008*math.cos(2*t) if q>.14 else 0)))
                R=len(pr);F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(R-1) for i in range(n)];A_.add(V,F,m);nb=2 if n>20 else 1;A_.add([(x,y,z-.003) for x,y,z in V[:(nb+2)*n]],[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(nb+(1 if n>20 else 0)) for i in range(n)],m)
                bd=hat[2] if len(hat)>2 else '3a3a3a';A_.pipe([(.0915*math.cos(t)*.94,-.012+.0915*1.06*math.sin(t),.060) for t in np.linspace(0,2*math.pi,n,endpoint=False)],0,C(bd,.8),6 if n>20 else 3,closed=True,flat=(.004,.012),up=(0,0,1))
    # ---- things carried
    def surf(s,o,d):
        h=s.shv.ray_cast(Vector(o),Vector(nrm(d)),1.2);return np.array(h[0]) if h[0] is not None else None
    def backpack(s,col='2f3a52',tr='1c1e22',w=.140,h=.205,d=.075,z=.27):
        b=s.b;c,R=b.at(z);k=1.;hit=[s.surf(b.at(q)[0]-b.at(q)[1][:,1]*.6,b.at(q)[1][:,1]) for q in(.16,.27,.38)];y=np.median([((q-c)@R[:,1]) for q in hit if q is not None])-.002
        Rr=R.copy();cc=c+R[:,1]*(y-d*.92)
        def sb(q,c0,r,n=4.):q=(q-A3(*c0))/A3(*r);k_=(np.abs(q)**n).sum(1)**(1/n)+1e-9;return np.linalg.norm(q*A3(*r),axis=1)*(1-1/k_)
        def f(p):
            q=(p-cc)@Rr;t=q[:,2]/h;q=q.copy();q[:,0]/=1-.10*np.clip(t,0,1)**2;q[:,1]/=1-.18*np.clip(t,-.2,1);d_=sb(q,(0,0,0),(w,d,h),3.4);return smin(d_,sb(q,(0,-d*.80,-h*.42),(w*.80,d*.48,h*.42),3.6),.006)
        V,F=nets(f,cc-.33,cc+.33,.0085);s.add(V,F,C(col,.85),2600,120);ac,a1=Acc(),Acc();m=C(tr,.8);W_=lambda x,y_,z_:cc+Rr@A3(x,y_,z_)
        ac.pipe([W_(w*.70*math.cos(t),-d*1.29,-h*.05+.012*math.sin(t*2)) for t in np.linspace(math.pi,0,9)],.003,m,5);ac.pipe(bez(*[W_(w*1.0*x,-d*.30,z_*h) for x,z_ in((-1.0,-.1),(-.93,.6),(-.62,.93),(0,1.0),(.62,.93),(.93,.6),(1.0,-.1))],n=4),.0032,m,5);ac.pipe(bez(W_(-.035,d*.5,h*.94),W_(-.02,d*.4,h*1.13),W_(.02,d*.4,h*1.13),W_(.035,d*.5,h*.94),n=4),.005,m,6)
        for x in(1,-1):
            cs,Rs=b.at(.36);o=cs+Rs[:,0]*x*.092*b.k+Rs[:,2]*.0;P=[];U=[]
            for a in np.linspace(-62,205,26):
                t=math.radians(a);dr=Rs[:,1]*math.cos(t)+Rs[:,2]*math.sin(t);lat=Rs[:,0]*x*(.050*b.k*sst(20,-62,a)+.02*sst(150,205,a));q=s.surf(o+lat+dr*.6,-dr)
                if q is None:continue
                if (q-cc)@Rr[:,1]<d*.15 and (q-cc)@Rr[:,2]<h*.8 and a>120:continue
                P.append(q+dr*.006);U.append(dr)
            if len(P)<5:continue
            P,U=np.array(P),np.array(U)
            for _ in range(2):P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
            ac.pipe(P,0,m,8,flat=(.019,.006),up=U);j=np.linspace(0,len(P)-1,6).astype(int);a1.pipe(P[j],0,m,4,flat=(.03,.008),up=U[j]);e=P[0];q=W_(x*w*.85,d*.4,-h*.80);ac.pipe(bez(e,(e+q)/2+Rs[:,0]*x*.035,q,n=5),0,m,6,flat=(.010,.002),up=Rs[:,0]*x);a1.pipe([e,(e+q)/2+Rs[:,0]*x*.03,q],.008,m,3)
        s.acc(ac,a1)
    def strap(s,col,x0=.13,x1=-.16,bag=None):
        """cross-body strap from the right shoulder to the left hip"""
        b=s.b;ac,a1=Acc(),Acc();P=[];U=[]
        for a in np.linspace(0,360,44,endpoint=False):
            t=math.radians(a);n=np.array
            c0,R=b.at(.27);tilt=nrm(R[:,0]*-.62+R[:,2]*.78);dr=R[:,1]*math.cos(t)+tilt*math.sin(t);q=s.surf(c0+dr*.7,-dr)
            if q is not None:P.append(q+dr*.0125);U.append(dr)
        P,U=np.array(P),np.array(U)
        for _ in range(2):P=P*.5+(np.roll(P,1,0)+np.roll(P,-1,0))*.25
        ac.pipe(P,0,C(col,.8),6,closed=True,flat=(.016,.002),up=U);a1.pipe(P[::4],0,C(col,.8),3,closed=True,flat=(.02,.004),up=U[::4])
        if bag:
            c,R=b.at(.10);i=int(np.argmin((P-c)@R[:,2]));p=P[i];o=U[i];Z=R[:,2];o=nrm(o-Z*(o@Z));Y=np.cross(Z,o);M=np.stack([nrm(Y),nrm(o),Z],1);q=p+o*.030-Z*.035;f=lambda v:(lambda w:np.linalg.norm(w,axis=1)*(1-1/((np.abs(w/A3(.12,.042,.085))**3.6).sum(1)**(1/3.6)+1e-9)))((v-q)@M);V,F=nets(f,q-.17,q+.17,.0085);s.add(V,F,C(bag,.7),900,60)
        s.acc(ac,a1)
    def acc(s,ac,a1=None):
        """explicit geometry -> parts"""
        for A_,j in((ac,0),(a1,1)):
            if A_ is None or not A_.v:continue
            V=np.array(A_.v)
            for key in dict.fromkeys(zip(A_.m,A_.sm)):
                F=np.array([t for q,m,sm in zip(A_.f,A_.m,A_.sm) if (m,sm)==key for t in[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]]);P,G=compact(V,F);s.parts.append((P,G,key,None) if j==0 else (None,None,key,(P,G)))
# ------------------------------------------------------------------ far version straight from the skeleton
def far(p,a,hair,rich=False):
    b=p.b;t=p.top;tm=t.get('mat',C('f4f4f2',.9));bm=p.bottom.get('mat',C('2b2d33',.9));sk=p.skin;T1=p.bottom.get('len',{'long':1.93,'shorts':.80,'hot':.36,'run':.45,'crop':1.62,'skirt':.72,'none':0}[p.bottom.get('kind','long')])
    n=7 if rich else 5;V=[]
    Z=[(-.03,1.05),(.36,1.12),(.50,.80)]
    for z,g in Z:
        c,R=b.at(z);w,f,bk=[float(np.interp(z,b.tz,q))*g+.008 for q in(b.tw,b.tf,b.tb)]
        for i in range(n):q=2*math.pi*(i+.25)/n;V.append(c+R[:,0]*w*1.1*math.cos(q)+R[:,1]*math.sin(q)*1.1*(f if math.sin(q)>0 else bk))
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)[::-1] for j in range(2) for i in range(n)]+[tuple(range(2*n,3*n))[::-1]];a.add(V,F,tm)
    def lim(P,r,m):a.pipe(P,np.array(r)*(.93 if rich else 1),m,5 if rich else 3,cap=False)
    for i in(0,1):
        s_=t.get('sleeve',.58)
        lim([b.sh[i],b.el[i]],[.062*b.ag,.047*b.ag],tm if s_>.3 else sk);lim([b.el[i],b.wr[i]+nrm(b.hand[i]['d'])*.10],[.044*b.ag,.034*b.ag],tm if s_>1 else sk);lim([b.hip[i],b.kn[i]],[.098*b.lg,.068*b.lg],(bm if T1>.3 else tm));lim([b.kn[i],b.an[i]],[.062*b.lg,.048*b.lg],bm if T1>1 else sk)
        f=b.feet[i];d=nrm(f['t']);u=nrm(A3(0,0,1)-d*d[2]);x=np.cross(d,u);o=b.an[i]-u*.08*b.k;P=[o-d*.06-x*.036,o-d*.06+x*.036,o+d*.2+x*.036,o+d*.2-x*.036,b.an[i]+d*.01+u*.02];a.add(P,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],p.shoecol,False)
    R=b.Rh;V=[];m=7 if rich else 5;fr=[math.sin(2*math.pi*(i+.75)/m) for i in range(m)]
    for z,r,y in((-.105,.045,.030),(-.012,.074,.006),(.058,.078,-.010)):
        for i in range(m):q=2*math.pi*(i+.25)/m;V.append(b.hc+(R@A3(r*math.cos(q),y+(r*1.15)*math.sin(q),z))*b.hs)
    Q=lambda j,i:(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i)[::-1];a.add(V,[Q(0,i) for i in range(m) if fr[i]>-.5]+[Q(1,i) for i in range(m) if fr[i]>.3],sk);a.add(V+[b.hc+R@A3(0,-.012,.122)*b.hs],[Q(0,i) for i in range(m) if fr[i]<=-.5]+[Q(1,i) for i in range(m) if fr[i]<=.3]+[(2*m+i,2*m+(i+1)%m,3*m)[::-1] for i in range(m)],hair);lim([b.at(.50)[0],b.hc-R[:,2]*.09*b.hs],[.06*b.k,.052*b.k],sk)
# ------------------------------------------------------------------ poses
def grip(p,ax,side,down=.42,fw=(0,-1,0)):
    """hand closed round a bar at p with axis ax; side +1 left hand, -1 right hand"""
    s_=nrm(ax)*-1;s_=s_ if s_[0]*side<0 or abs(s_[0])<.3 else -s_;d=nrm(A3(*fw)*1.+A3(0,0,-down));d=nrm(d-s_*(d@s_));n=np.cross(d,s_);n=n if n[2]<0 else -n
    return dict(w=p-d*.080-n*.027,d=d,n=n,s=s_,curl=(52,88,55),spread=0,thumb=((.024,.022,.008),(.044,.050,.026),(.040,.074,.044),(.024,.088,.056)),pole=(side*.55,.45,-.8))
def H_(w,d,n,side,curl=(14,22,12),pole=None,**k):
    d=nrm(d);n=nrm(n);s_=np.cross(d,n)*side*-1;return dict(w=A3(*w),d=d,n=n,s=k.pop('s',s_),curl=curl,pole=pole if pole is not None else (side*.4,.6,-.7),**k)
def thumb_side(d,n,side):
    """left hand, fingers forward (-y), palm down: thumb to -x"""
    s_=np.cross(nrm(d),nrm(n));ref=np.cross(A3(0,-1,0),A3(0,0,-1));return s_*(-side if ref[0]>0 else side)
def HH(w,d,n,side,**k):return H_(w,d,n,side,s=thumb_side(d,n,side),**k)
def ride(H,sex,kind,crank,sad=None,girth=1.,look=(4,0),steer=0,**bk):
    k=H/1.72;sad=sad or .835+.80*(H-1.72)*.75;ghost=Acc();B_=bike(ghost,kind,'000000',0,steer,crank,sad,**{q:v for q,v in bk.items() if q in('basket','rack')});sd=B_['saddle'];O=sd+A3(0,.0,.088*k);feet=[]
    for i,p in enumerate(B_['pedals']):
        ph=math.radians(crank+(0 if i==0 else 180));pit=math.radians(-14+16*math.sin(ph)-6*math.cos(ph));t=A3(0,-math.cos(pit),math.sin(pit));u=A3(0,math.sin(pit),math.cos(pit));sg=1 if i==0 else -1;t=nrm(t+A3(.06*sg,0,0));feet.append(dict(a=p-A3(.022*sg,0,0)+u*(.013+.082*k)-t*.115*k,t=t,u=u,pole=A3(.10*sg,-1,.35)))
    best=None
    for lean in np.arange(6,46,1.):
        P=rot(lean*.75);Cc=rot(lean+4);hands=[grip(q,d,1 if i==0 else -1) for i,(q,d) in enumerate(B_['grips'])];b=None
        c=O+P[:,2]*.2*k+Cc[:,2]*.27*k;sh=c+A3(.17*k,0,0);D=np.linalg.norm(sh-hands[0]['w'])
        if D<.93*.55*k:break
    return Body(H,sex,girth,O,P,Cc,rot(max(lean*.25,0)+look[0],look[1]),hands,feet),B_
def sit(H,sex,seat=0,pel=(0,-.0),lean=(-8,4),head=(18,0),hands=None,feet=None,twist=0,girth=1.):
    k=H/1.72;O=A3(pel[0],pel[1],seat+.098*k);return Body(H,sex,girth,O,rot(lean[0],twist*.3),rot(lean[1],twist),rot(head[0],head[1]),hands,feet)
def foot(a,t,side,pole=None,u=None):return dict(a=A3(*a),t=nrm(t),pole=pole if pole is not None else (side*.15,-1,.6),u=u)
# ------------------------------------------------------------------ props
def book(ac,a1,c,R,w=.13,h=.19,open_=24,cover='7a2b2b'):
    """open book: spine at c, R columns x (across), y (towards the head of the page), z (page normal)"""
    m,pg=C(cover,.6),C('efece2',.9);t=math.radians(open_)
    for A_,n in((ac,7),(a1,2)):
        for s_ in(1,-1):
            V=[]
            for j in range(n+1):
                u=j/n;x=s_*w*u*math.cos(t);z=w*u*math.sin(t)+.010*math.sin(math.pi*min(u*1.5,1));
                for y in(-1,1):V+=[(x,y*h/2,z),(x,y*h/2,z*.92-.010)]
            V=[c+R@A3(*v) for v in V];F=[];G=[]
            for j in range(n):
                a=j*4;b=a+4;q=[(a,a+2,b+2,b),(a+1,b+1,b+3,a+3),(a,b,b+1,a+1),(a+2,a+3,b+3,b+2)];q=[f[::-1] if s_>0 else f for f in q];F+=[q[0],q[2],q[3]];G+=[q[1]]
            a=n*4;e=(a,a+2,a+3,a+1);F+=[e[::-1] if s_>0 else e]
            if np.linalg.det(R)<0:F,G=[f[::-1] for f in F],[f[::-1] for f in G]
            A_.add(V,F,pg,False);A_.add(V,G,m,False)
def slab(ac,a1,c,R,h,m,scr=None):
    for A_ in(ac,a1):
        A_.box(c,h,m,R)
        if scr:q=c+R[:,2]*(h[2]+.0006);A_.add([q+R[:,0]*x*h[0]*.93+R[:,1]*y*h[1]*.95 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3) if np.linalg.det(R)>0 else (3,2,1,0)],scr,False)
def bottle(ac,a1,c,R,m,cap,r=.033,h=.2):
    for A_,n in((ac,14),(a1,5)):P=[c+R[:,2]*z for z in((0,h*.02,h*.70,h*.82,h*.86) if n>5 else (0,h*.75,h*.86))];A_.pipe(P,[r*.9,r,r,r*.6,r*.5] if n>5 else [r,r,r*.5],m,n);A_.pipe([c+R[:,2]*h*.86,c+R[:,2]*h],r*.52,cap,n)
# ------------------------------------------------------------------ the cast
def T(col,**k):return dict(mat=C(col,.92),**k)
def person_rider(H,sex,kind,frame,crank,look=(4,0),steer=0,girth=1.,sad=None,bk=None,**p):
    bk=bk or {};b,B_=ride(H,sex,kind,crank,sad,girth,look,steer,**bk);s=sad or .835+.80*(H-1.72)*.75
    return [(b,p)],[dict(kind=kind,col=frame,steer=steer,crank=crank,sad=s,**bk)],B_
def bag_in_basket(col):
    def f(P,B_):
        c,R,t=B_['basket'];c=R@c+t;f=lambda v:(lambda w:np.linalg.norm(w,axis=1)*(1-1/((np.abs(w/A3(.115,.075,.10))**4.).sum(1)**(1/4.)+1e-9))-.004*np.sin(w[:,0]*70+w[:,2]*40))(v-c);V,F=nets(f,c-.15,c+.15,.009);P.add(V,F,C(col,.85),900,50);ac=Acc()
        for y in(-.025,.03):ac.pipe(bez(c+A3(-.06,y,.10),c+A3(-.045,y,.19),c+A3(.045,y,.19),c+A3(.06,y,.10),n=5),.005,C(col,.85),6)
        P.acc(ac)
    return f
R0=dict(basket='1a1a1a')
def rider(i):
    if i==0:return person_rider(1.74,'m','mtb','8f9498',-62,(6,4),bk=dict(rack=None,mud=None),top=T('f1f2f2',print=('26304d',.055,.40,.022,.014)),bottom=T('8b909a',ease=.017),shoes=dict(kind='slide',col='3a2d26',sole='2a2522'),hair='crop',skin=1)
    if i==1:return person_rider(1.77,'m','mtb','3f9a3c',28,(8,-6),steer=3,bk=dict(rack=None,mud=None),top=T('23252b'),bottom=T('17181b',ease=.010,flare=1.2),shoes=dict(col='b8232c',sole='eeeeea'),hair='fringe',glasses=True,after=[('backpack',dict(col='3b3f47'))])
    if i==2:return person_rider(1.63,'f','city','9fc4d6',-50,(3,6),bk=dict(basket='1a1a1a',mud='e8e8e4'),top=T('f5f4f0',sleeve=.52),bottom=T('5d83b0',kind='hot',len=.42,ease=.012),shoes=dict(col='f3f3f1'),hair='pony',skin=2,after=[('backpack',dict(col='33425e',w=.130,h=.19))])
    if i==3:return person_rider(1.60,'f','city','58c0b8',12,(4,-10),steer=-4,bk=dict(basket='7a3b2c'),top=T('f0b9b2',sleeve=.40,dress=.86,ease=.012,hang=.25,n2=13000,n1=410,neck=(.085,.068)),bottom=dict(kind='none'),shoes=dict(col='efe6da',sole='d8c8ac'),hair='long',skin=2,hat=('straw','d9c69a','6b3a2e'),after=[bag_in_basket('e4ddcc')])
    if i==4:return person_rider(1.70,'m','city','2a6fa8',118,(5,0),bk=dict(basket='1a1a1a'),top=T('8fb4d6'),bottom=T('b9ae93',kind='shorts',ease=.018),shoes=dict(col='2c3038',sole='e9e9e6',sockh=.12),hair='short',glasses=True,after=[('backpack',dict(col='1f2126'))])
    if i==5:return person_rider(1.62,'f','city','f2b90f',160,(2,12),steer=4,bk=dict(basket='1a1a1a',mud='1a1a1a',rack=None),top=T('d6e3ee',sleeve=1.94,ease=.020,sl_ease=.007,hang=.8),bottom=T('4a6488',ease=.007,flare=.6),shoes=dict(col='f3f3f1'),hair='long',skin=2,after=[bag_in_basket('b45a4a')])
    if i==6:return person_rider(1.72,'m','roadster','1c1d20',75,(4,-4),bk=dict(rack=True,mud='1c1d20'),top=T('eceae4',stripes=(.052,'2b3d63')),bottom=T('34507a',ease=.012),shoes=dict(col='22242a',sole='f0f0ec'),hair='fringe',skin=1,after=[('strap',dict(col='23252b',bag='2a2c31'))])
    if i==7:return person_rider(1.66,'f','city','b3262e',-20,(6,2),bk=dict(basket='a9b4bd'),top=T('20201f',sleeve=.50,ease=.012,hang=.45),bottom=T('e6e3da',kind='shorts',len=.62,ease=.020),shoes=dict(col='f3f3f1',sockh=.14),hair='bob',glasses='8b7a52',skin=0,after=[bag_in_basket('5a2e84')])
    if i==8:return person_rider(1.66,'m','roadster','202226',40,(3,0),girth=1.08,sad=.80,bk=dict(rack=True,mud='c4c6c6',basket='b9bcbe'),top=T('dcd9cf',ease=.022,print=None),bottom=T('6f747c',ease=.022),shoes=dict(col='2a2a2c',sole='3a3632'),hair='crop',haircol='8d8a86',skin=3,hat=('straw','cfc3a2'))
    if i==9:return person_rider(1.79,'m','mtb','1f2c4c',2,(2,-14),steer=-3,bk=dict(rack=None,mud=None),top=T('5e2a84',print=('f2f0f4',0,.33,.05,.05,'disc')),bottom=T('1c1c1f',kind='run',len=.66,ease=.022),shoes=dict(col='d8dadd',sole='f2f2ef',sockh=.15),hair='short',skin=1,after=[('backpack',dict(col='7d8288',tr='3a3c40'))])
def ground(i):
    if i==0:   # cross-legged, book in the lap
        k=1;h=[HH((.115,-.235,.245),(-.55,-.75,.30),(-.55,.10,.85),1,curl=(20,30,20),pole=(.8,.5,-.5)),HH((-.115,-.235,.245),(.55,-.75,.30),(.55,.10,.85),-1,curl=(20,30,20),pole=(-.8,.5,-.5))]
        f=[foot((-.150,-.245,.075),(-.70,-.55,-.10),1,(1,-.35,.25),(-.45,.45,.75)),foot((.150,-.330,.075),(.70,-.55,-.10),-1,(-1,-.35,.25),(.45,.45,.75))]
        def pr(P):ac,a1=Acc(),Acc();z=nrm(A3(0,.45,.9));y=nrm(A3(0,-.9,.45));book(ac,a1,A3(0,-.315,.262),np.stack([np.cross(y,z),y,z],1),cover='2f4a78');P.acc(ac,a1)
        b=sit(1.73,'m',0,(0,.05),(-6,20),(40,0),h,f);return [(b,dict(top=T('f3f3f1',hem=.02),bottom=T('2b2d33',kind='shorts',ease=.018),shoes=dict(col='34373e'),hair='short',glasses=True,ground=True,after=[pr]))],[],None
    if i==1:   # knees up, arms round the shins
        h=[HH((.045,-.335,.330),(-1,-.12,-.10),(0,1,.1),1,pole=(1,.2,-.4)),HH((-.045,-.350,.325),(1,-.12,-.10),(0,1,.1),-1,pole=(-1,.2,-.4))]
        f=[foot((.105,-.36,.088),(.12,-1,0),1,(.1,-.6,1)),foot((-.105,-.37,.088),(-.12,-1,0),-1,(-.1,-.6,1))]
        b=sit(1.62,'f',0,(0,.12),(-4,22),(8,16),h,f);return [(b,dict(top=T('f2c9cf',hem=.02),bottom=T('5d83b0',ease=.007,flare=.6),shoes=dict(col='f3f3f1'),hair='long',skin=2,ground=True))],[],None
    if i==2:   # legs stretched, propped on the hands behind
        h=[HH((.25,.33,.080),(.45,.85,-.12),(0,0,-1),1,curl=(4,10,6),pole=(.2,1,.2)),HH((-.25,.33,.080),(-.45,.85,-.12),(0,0,-1),-1,curl=(4,10,6),pole=(-.2,1,.2))]
        f=[foot((.13,-.80,.10),(.35,-.45,1),1,(.1,-.1,1)),foot((-.10,-.53,.088),(-.15,-1,0),-1,(-.05,-.3,1))]
        b=sit(1.76,'m',0,(0,.03),(-28,-20),(-2,-14),h,f);return [(b,dict(top=T('2b3d63',hem=.015),bottom=T('b9ae93',kind='shorts',ease=.018),shoes=dict(col='e8e8e5',sockh=.12),hair='fringe',skin=1,ground=True))],[],None
    if i==3:   # legs folded to one side, dress, phone
        h=[HH((.085,-.25,.345),(-.45,-.50,.65),(-.15,.75,.60),1,curl=(25,38,25),pole=(.6,.7,-.7)),HH((-.235,.02,.080),(-.75,.10,-.12),(0,0,-1),-1,curl=(5,10,6),pole=(-.3,1,.2))]
        f=[foot((.40,.12,.075),(.70,.70,-.05),1,(-.35,-1,.1),(.6,-.6,.45)),foot((.32,-.10,.070),(.80,.55,-.05),-1,(-.8,-.8,.1),(.5,-.7,.45))]
        def pr(P):ac,a1=Acc(),Acc();z=nrm(A3(-.1,.72,.62));y=nrm(A3(-.1,-.6,.7));y=nrm(y-z*(y@z));slab(ac,a1,A3(.030,-.330,.418),np.stack([np.cross(y,z),y,z],1),(.037,.078,.004),C('1c1e22',.3),C('0f1a26',.08));P.acc(ac,a1)
        b=sit(1.61,'f',0,(0,.06),(-2,8),(26,6),h,f,twist=6);return [(b,dict(top=T('e6e9ee',sleeve=.42,dress=.80,ease=.012,hang=.25,n2=13000,n1=410,neck=(.085,.066)),bottom=dict(kind='none'),shoes=dict(col='efe6da',sole='d8c8ac'),hair='pony',skin=2,ground=True,after=[pr]))],[],None
    if i==4:   # two friends chatting: cross-legged and knees up
        h=[HH((.21,-.17,.300),(.1,-.9,-.25),(0,-.2,-1),1,curl=(10,22,14),pole=(.7,.6,-.5)),HH((-.18,-.30,.44),(-.1,-.75,.60),(.75,.10,.55),-1,curl=(12,24,16),pole=(-.6,.6,-.7))]
        f=[foot((-.150,-.235,.075),(-.70,-.55,-.10),1,(1,-.35,.25),(-.45,.45,.75)),foot((.150,-.320,.075),(.70,-.55,-.10),-1,(-1,-.35,.25),(.45,.45,.75))]
        a=sit(1.70,'m',0,(0,.03),(-5,10),(4,0),h,f);h=[HH((.10,-.33,.40),(-.9,-.35,-.25),(-.1,.5,-.8),1,pole=(1,.3,-.4)),HH((-.22,.20,.080),(-.5,.8,-.12),(0,0,-1),-1,curl=(5,10,6),pole=(-.3,1,.2))]
        f=[foot((.09,-.40,.088),(.10,-1,0),1,(.05,-.6,1)),foot((-.17,-.58,.088),(-.3,-1,.15),-1,(-.2,-.6,1))]
        c=sit(1.63,'f',0,(0,.05),(-12,2),(6,8),h,f)
        return [(a,dict(top=T('3f8f8a',hem=.02,n2=8000,n1=250),bottom=T('2b2d33',kind='shorts',ease=.018,n2=4200,n1=190),shoes=dict(col='eeeeea'),hair='short',skin=1,ground=True,loc=(.70,0,-80))),(c,dict(top=T('f6f5f1',hem=.02,n2=8000,n1=250),bottom=T('26282e',ease=.007,flare=.6,n2=6000,n1=210),shoes=dict(col='f3f3f1'),hair='pony',skin=2,ground=True,loc=(-.70,.10,82)))],[],None
    if i==5:   # kneeling, sitting on the heels (the group photo pose on the lawn)
        h=[HH((.125,-.275,.265),(-.25,-.95,-.15),(0,-.1,-1),1,curl=(8,16,10),pole=(.6,.7,-.5)),HH((-.125,-.275,.265),(.25,-.95,-.15),(0,-.1,-1),-1,curl=(8,16,10),pole=(-.6,.7,-.5))]
        f=[foot((.075,.185,.055),(-.05,1,-.42),1,(.12,-1,.0),(0,-.45,-.9)),foot((-.075,.185,.055),(.05,1,-.42),-1,(-.12,-1,.0),(0,-.45,-.9))]
        b=Body(1.62,'f',1.,A3(0,.075,.222),rot(2),rot(4),rot(2,-6),h,f);return [(b,dict(top=T('f5f4f0',hem=-.01),bottom=T('5d83b0',ease=.008,flare=.6),shoes=dict(col='2c3038',sole='eeeeea'),hair='long',skin=2,ground=True,after=[('backpack',dict(col='1f2126',w=.13,h=.19))]))],[],None
SEAT=.43
def bench(i):
    y=.065;kz=.51
    if i==0:   # phone in both hands
        h=[HH((.10,-.265,.735),(-.55,-.55,.60),(-.45,.55,.60),1,curl=(28,42,28),pole=(.7,.5,-.6)),HH((-.10,-.265,.735),(.55,-.55,.60),(.45,.55,.60),-1,curl=(28,42,28),pole=(-.7,.5,-.6))]
        f=[foot((.13,-.40,.088),(.15,-1,0),1,(.05,-.8,1)),foot((-.13,-.33,.088),(-.12,-1,0),-1,(-.05,-.8,1))]
        def pr(P):ac,a1=Acc(),Acc();z=nrm(A3(0,.66,.62));y=nrm(A3(0,-.62,.66));slab(ac,a1,A3(0,-.342,.800),np.stack([np.cross(y,z),y,z],1),(.038,.080,.004),C('1c1e22',.3),C('0f1a26',.08));P.acc(ac,a1)
        b=sit(1.72,'m',SEAT,(0,y),(-8,10),(36,0),h,f);return [(b,dict(top=T('20222a',hem=.02),bottom=T('34507a',ease=.012),shoes=dict(col='f0f0ee'),hair='fringe',seat=SEAT,after=[pr]))],[],None
    if i==1:   # reading a book on the lap
        h=[HH((.125,-.20,.705),(-.50,-.80,.25),(-.50,.10,.85),1,curl=(20,30,20),pole=(.7,.6,-.5)),HH((-.125,-.20,.705),(.50,-.80,.25),(.50,.10,.85),-1,curl=(20,30,20),pole=(-.7,.6,-.5))]
        f=[foot((.085,-.36,.088),(.05,-1,0),1,(.02,-.8,1)),foot((-.085,-.40,.088),(-.05,-1,0),-1,(-.02,-.8,1))]
        def pr(P):ac,a1=Acc(),Acc();z=nrm(A3(0,.45,.9));y=nrm(A3(0,-.9,.45));book(ac,a1,A3(0,-.29,.722),np.stack([np.cross(y,z),y,z],1),cover='7a2b2b');P.acc(ac,a1)
        b=sit(1.62,'f',SEAT,(0,y),(-6,8),(36,0),h,f);return [(b,dict(top=T('f2c9cf',hem=.02),bottom=T('26282e',ease=.010),shoes=dict(col='f3f3f1'),hair='long',skin=2,glasses=True,seat=SEAT,after=[pr]))],[],None
    if i==2:   # leaning back, ankle on knee, water bottle
        h=[HH((.23,-.13,.655),(-.1,-.95,-.20),(0,-.15,-1),1,curl=(10,20,12),pole=(.7,.6,-.4)),HH((-.20,-.205,.640),(.35,-.90,.05),(.85,.35,-.25),-1,curl=(42,55,35),pole=(-.8,.6,-.4),thumb=((.024,.022,.008),(.044,.050,.026),(.046,.074,.044),(.036,.092,.058)))]
        f=[foot((-.10,-.415,.590),(-.75,-.55,-.05),1,(1,-.45,.5),(-.35,.30,.85)),foot((-.13,-.41,.088),(-.10,-1,0),-1,(-.05,-.8,1))]
        def pr(P):ac,a1=Acc(),Acc();bottle(ac,a1,A3(-.118,-.283,.565),rot(0),C('c4dbe6',.12),C('2f6fb8',.4));P.acc(ac,a1)
        b=sit(1.76,'m',SEAT,(0,y-.02),(-16,-9),(0,18),h,f,twist=4);return [(b,dict(top=T('f3f3f1',hem=.02),bottom=T('4b4f57',ease=.013),shoes=dict(col='2c3038',sole='eeeeea'),hair='short',skin=1,seat=SEAT,after=[pr]))],[],None
    if i==3:   # legs crossed, hand on the bag beside her
        h=[HH((.045,-.215,.655),(-.80,-.55,-.10),(0,-.15,-1),1,curl=(10,20,12),pole=(.8,.6,-.4)),HH((-.255,-.03,.605),(-.25,-.85,-.30),(-.1,-.3,-1),-1,curl=(18,26,16),pole=(-.6,.9,-.2))]
        f=[foot((-.165,-.52,.265),(-.10,-.80,-.55),1,(-.05,-.8,1)),foot((-.045,-.36,.088),(.05,-1,0),-1,(.02,-.8,1))]
        def pr(P):
            c=A3(-.285,-.03,SEAT+.10);f=lambda v:(lambda w:np.linalg.norm(w,axis=1)*(1-1/((np.abs(w/A3(.065,.135,.105))**3.4).sum(1)**(1/3.4)+1e-9))-.003*np.sin(w[:,1]*60+w[:,2]*30))(v-c);V,F=nets(f,c-.17,c+.17,.009);P.add(V,F,C('d9cdb6',.85),900,60)
        b=sit(1.64,'f',SEAT,(0,y),(-6,3),(6,-22),h,f,twist=-6);return [(b,dict(top=T('fbfbf8',hem=.02),bottom=T('6b8fb6',ease=.010,flare=1.),shoes=dict(col='f3f3f1'),hair='bob',skin=0,seat=SEAT,after=[pr]))],[],None
def jog(i):
    H,sex=((1.75,'m'),(1.63,'f'),(1.70,'m'),(1.66,'f'))[i];k=H/1.72;fl=1 if i%2==0 else -1      # fl: side of the stance leg
    lean=(9,8,7,10)[i];air=i in(1,2)
    O=A3(0,.0,(.885 if not air else .905)*k);S=dict(a=(.055*fl*k,-.045*k,.092*k) if not air else (.06*fl*k,.44*k,.335*k),t=(.03*fl,-1,.0) if not air else (0,-.62,-.80));Q=dict(a=(-.07*fl*k,.44*k,.47*k),t=(0,-.35,-.95)) if not air else dict(a=(-.065*fl*k,-.40*k,.155*k),t=(0,-1,.28))
    L=[foot(S['a'],S['t'],fl,(.05*fl,-1,.3)),foot(Q['a'],Q['t'],-fl,(-.03*fl,-1,.25))];L=L if fl>0 else L[::-1]
    c=O+rot(lean)[:,2]*.47*k;hd=[]
    for sd in(1,-1):
        fw=(sd==-fl) == (not air)   # arm opposite the forward leg swings forward
        fw=not fw if not air else fw
        w=c+(A3(.135*sd,-.30,-.115)*k if fw else A3(.225*sd,.085,-.255)*k);d=nrm(A3(-.28*sd,-.72,.62) if fw else A3(-.02*sd,-.90,-.25));hd.append(HH(w,d,(-sd*.9,.25,-.1),sd,curl=(52,70,45),spread=0,thumb=((.024,.022,.008),(.044,.050,.026),(.040,.072,.044),(.024,.086,.054)),pole=(.45*sd,.8,-.65)))
    b=Body(H,sex,1.,O,rot(lean*.8,5*fl),rot(lean,-9*fl),rot(3),hd,L);P=[dict(top=T('e8332a',ease=.012),bottom=T('1c1c1f',kind='run',ease=.024),shoes=dict(col='38c1d6',sole='f2f2ef',sockh=.08),hair='crop',skin=1),
      dict(top=T('38a9c1',sleeve=0,ease=.006,hang=.2,hem=.02,grow=.02),bottom=T('1c1c22',kind='run',len=.40,ease=.018),shoes=dict(col='f05a7a',sole='f2f2ef',sockh=.06),hair='pony',skin=2),
      dict(top=T('f3f3f1',sleeve=0,ease=.012),bottom=T('2b3d63',kind='run',len=.52,ease=.024),shoes=dict(col='f0f0ee',sole='e2f04a',sockh=.12),hair='short',skin=3),
      dict(top=T('f2c9cf',ease=.010,sleeve=.45,hang=.5),bottom=T('1b1c20',len=1.75,ease=.003,grow=.0,flare=1.),shoes=dict(col='2c3038',sole='f2f2ef'),hair='pony',skin=0,hat=('cap','f4f4f2'))][i]
    return [(b,P)],[],None
def push(i):
    """walks on the left of the bike: left hand on the near grip, right hand on the saddle"""
    H,sex,kind=((1.73,'m','mtb'),(1.63,'f','city'))[i];k=H/1.72;bk=(dict(rack=None,mud=None),dict(basket='1a1a1a'))[i];sad=(.88,.80)[i];st=0;ghost=Acc();B_=bike(ghost,kind,'000000',0,st,150,sad,**{q:v for q,v in bk.items() if q!='mud'});bx=-.28;off=A3(bx,0,0)
    gl,gd=B_['grips'][0];gl=gl+off;sd=B_['saddle']+off;O=A3(.115,(.035,.16)[i],.885*k);sw=1 if i==0 else -1;g=O*A3(1,1,0)
    f=[foot(g+A3(.075*k,(-.27 if sw>0 else .34)*k,(.108 if sw>0 else .188)*k),(.08,-1,.18) if sw>0 else (0,-.80,-.55),1,(.05,-1,.25)),foot(g+A3(-.065*k,(.34 if sw>0 else -.27)*k,(.188 if sw>0 else .108)*k),(0,-.80,-.55) if sw>0 else (-.02,-1,.18),-1,(-.02,-1,.25))]
    a=grip(gl,gd,1);a['pole']=(.9,-.30,-.45);c=HH((sd[0]+.045,sd[1]-.075,sad+.040),(-.35,-.93,-.12),(0,-.08,-1),-1,curl=(16,24,16),pole=(-.10,.95,-.35));b=Body(H,sex,1.,O,rot(3,0),rot(8,6),rot(7,8 if i else -4),[a,c],f)
    P=[dict(top=T('c9ccd0',ease=.018),bottom=T('22242a',ease=.014),shoes=dict(col='f0f0ee'),hair='fringe',glasses=True,after=[('backpack',dict(col='26364f'))]),dict(top=T('fafaf7',sleeve=.52),bottom=T('5d83b0',ease=.010,flare=1.2),shoes=dict(col='f3f3f1'),hair='long',skin=2,after=[('strap',dict(col='5b4636',bag='7a5a42'))])][i]
    return [(b,P)],[dict(kind=kind,col=('b3262e','e3d9bc')[i],steer=st,crank=150,sad=sad,x=bx,**bk)],B_
# ------------------------------------------------------------------ assembly
CACHE=ROOT+'/out/people_ride_cache';_mem={};SRC=hashlib.md5(open(os.path.abspath(__file__).replace('.pyc','.py'),'rb').read()).hexdigest()[:10]
def make(name,spec):
    """-> {2:[(V,F,mat,smooth)],1:[...],0:[...]} arrays"""
    fn=f'{CACHE}/{name}_{SRC}.pkl';key=name
    if key in _mem:return _mem[key]
    if os.path.exists(fn) and not os.environ.get('NOCACHE'):
        d=pickle.load(open(fn,'rb'));PLAIN.update({k:v for k,v in d['plain'].items() if k not in PLAIN});_mem[key]=d;return d
    ppl,bikes,B_=spec();D={2:[],1:[],0:[]};fa=Acc();fa.nb=[];two=len(ppl)>1
    for b,p in ppl:
        p=dict(p);after=p.pop('after',[]);loc=p.pop('loc',None);P=Person(b,**p);P.shoecol=C(p['shoes'].get('col','f0f0ee'),.7);a=math.radians(loc[2]) if loc else 0;R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);t=A3(loc[0],loc[1],0) if loc else A3(0,0,0)
        for q in after:
            if callable(q):q(P,B_) if q.__code__.co_argcount==2 else q(P)
            else:getattr(P,q[0])(**q[1])
            if callable(q) and False:pass
        sc=.5 if two else 1
        for V,F,m,l1 in P.parts:
            m,sm=m if isinstance(m,tuple) else (m,True)
            if V is not None:
                if two and len(F)>900:V,F=deci(V,F,int(len(F)*.62))
                V=V@R.T+t
                if P.ground:V[:,2]=np.maximum(V[:,2],.0015)
                D[2].append((V,F,m,sm))
            if l1 is not None:
                V,F=l1
                if two and len(F)>40:V,F=deci(V,F,int(len(F)*.55))
                V=V@R.T+t
                if P.ground:V[:,2]=np.maximum(V[:,2],.0015)
                D[1].append((V,F,m,sm))
        fa.push(R,t);h=C(p.get('haircol',HAIR),.62);far(P,fa,C(p['hat'][1],.85) if p.get('hat') else h,not bikes and not two);
        if any(not callable(q) and q[0]=='backpack' for q in after):
            c,Q=b.at(.27);m=C([q[1]['col'] for q in after if not callable(q) and q[0]=='backpack'][0],.85);fa.box(c-Q[:,1]*.19,(.13,.065,.19),m,Q);k_=next(i for i in range(len(fa.f)-6,len(fa.f)) if (lambda e:(e.mean(0)-(R@(c-Q[:,1]*.19)+t))@(R@Q[:,1])>.05)(np.array([fa.v[j] for j in fa.f[i]])));del fa.f[k_],fa.m[k_],fa.sm[k_]   # the face against the back is never seen
        fa.pop()
    for L in(2,1,0):
        a=Acc() if L else fa
        for q in bikes:
            q=dict(q);k,c=q.pop('kind'),q.pop('col');x=q.pop('x',0);a.push(np.eye(3),(x,0,0));bike(a,k,c,L,**q);a.pop()
        if a.v:
            V=np.array(a.v)
            for key2 in dict.fromkeys(zip(a.m,a.sm)):
                F=[f for f,m,s_ in zip(a.f,a.m,a.sm) if (m,s_)==key2];u=sorted({i for f in F for i in f});r={j:i for i,j in enumerate(u)};D[L].append((V[u],[tuple(r[i] for i in f) for f in F],*key2))
    for L,lim in((2,59800),(1,2960)):   # hold the triangle budget: thin out the big smooth parts evenly
        n=lambda F:sum(len(q)-2 for q in F);tot=sum(n(q[1]) for q in D[L]);big=[i for i,q in enumerate(D[L]) if isinstance(q[1],np.ndarray) and q[3] and len(q[1])>(1500 if L==2 else 110)];b_=sum(n(D[L][i][1]) for i in big)
        if tot>lim and b_:
            for i in big:V,F,m,sm=D[L][i];V,F=deci(V,F,int(n(F)*(1-(tot-lim)/b_)-2));D[L][i]=(V,F,m,sm)
    if any(p.get('ground') for _,p in ppl):D[0]=[(np.maximum(V,A3(-9,-9,.0015)),F,m,sm) for V,F,m,sm in D[0]]
    D['plain']={k:v for k,v in PLAIN.items() if k.startswith('pr_')};_mem[key]=D
    try:
        os.makedirs(CACHE,exist_ok=True)
        for f in os.listdir(CACHE):
            if f.startswith(name+'_') and SRC not in f:os.remove(f'{CACHE}/{f}')
        tmp=f'{fn}.{os.getpid()}';pickle.dump(D,open(tmp,'wb'));os.replace(tmp,fn)
    except OSError as e:print('cache not written',e)
    return D
def asset(name,spec):
    def fn(lod=2):
        D=make(name,spec)[max(0,min(2,lod))];V=[];F=[];M=[];S=[];ms=[]
        for v,f,m,s in D:
            n=len(V);V+=[tuple(map(float,q)) for q in v]
            if m not in ms:ms.append(m)
            i=ms.index(m)
            for q in f:F.append(tuple(int(j)+n for j in q));M.append(i);S.append(s)
        me=bpy.data.meshes.new(name);me.from_pydata(V,[],F)
        for m in ms:me.materials.append(mat(m))
        me.polygons.foreach_set('material_index',M);me.polygons.foreach_set('use_smooth',S);uv=me.uv_layers.new(name='UVMap');co=np.array(V)[[i for f in F for i in f]];uv.data.foreach_set('uv',np.stack([co[:,0]+co[:,1],co[:,2]],1).ravel());me.validate();me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
        if os.environ.get('Z_STAT')=='2':print('STAT',[(m if isinstance(m,str) else m[0],len(f)) for v,f,m,s in D if len(f)>300])
        if os.environ.get('Z_STAT'):print('STAT',name,'lod',lod,'faces',len(me.polygons),'tris',sum(len(p.vertices)-2 for p in me.polygons),'z',round(min(q[2] for q in V),3),round(max(q[2] for q in V),3),flush=True)
        return o
    return fn
ASSETS={}
for _n,_f,_c in(('rider',rider,10),('sit_ground',ground,6),('sit_bench',bench,4),('jog',jog,4),('push_bike',push,2)):
    for _i in range(_c):ASSETS[f'{_n}_{_i:02d}']=asset(f'{_n}_{_i:02d}',(lambda f=_f,i=_i:f(i)))
def build(lod=None):
    """all assets 2 m apart along x; PR_ONLY=rider_00,... picks some, LV=lod"""
    lod=int(os.environ.get('LV',2)) if lod is None else lod;only=[q for q in os.environ.get('PR_ONLY','').split(',') if q];L=[n for n in ASSETS if not only or n in only];O=[]
    for i,n in enumerate(L):
        try:o=ASSETS[n](lod);o.location.x=2.*i;O.append(o)
        except Exception:
            import traceback;print('FAILED',n);traceback.print_exc()
    return O
def show():
    """preview: every picked asset twice in one picture, front and back three-quarter view. PR_ONLY, LV, SX (spacing)"""
    lod=int(os.environ.get('LV',2));only=[q for q in os.environ.get('PR_ONLY','').split(',') if q];L=[n for n in ASSETS if not only or n in only];sx=float(os.environ.get('SX',1.3));A=[float(q) for q in os.environ.get('ANG','35,215').split(',')];k=0
    for n in L:
        try:o=ASSETS[n](lod)
        except Exception:
            import traceback;print('FAILED',n);traceback.print_exc();continue
        for j,a in enumerate(A):
            q=o if j==0 else o.copy()
            if j:bpy.context.collection.objects.link(q)
            q.location=(sx*k,0,0);q.rotation_euler.z=math.radians(a);k+=1
