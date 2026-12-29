"""Bicycle and skateboard of the player: blender -b -P blender/gear.py -- [bike] [board]          -> web/public/c/bike.json/.bin, board.json/.bin
                                         blender -b -P blender/gear.py -- test <sheet> ...        pictures of the written files, posed by their joints -> out/gear_<sheet>.jpg
Rigid parts on joints, no textures: every colour, roughness and metalness is in the vertices.  Built in the axes of three.js: metres, y up, facing +z, the rider's left = +x (so the chain is at -x).
Standard dimensions of present-day parts (650B x 46 tyres, 71 deg head, 160 mm rotors, 12.7 mm chain; 8.0 x 31.7 deck, 53 mm wheels); own design, no brand, no lettering."""
import sys,os,math,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from a_people_walk import smin,smax,ell,limb,rbox,mesh_sdf,reduce_,cut,length
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));DIR=os.environ.get('GEAR_OUT') or ROOT+'/web/public/c';t0=time.time();TAU=2*math.pi
A=lambda *a:np.array(a,float);rad=math.radians;n8=lambda a:np.asarray(a,'f4');un=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-12)
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lin(h):return np.array([(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4))])
# ------------------------------------------------------------------ materials: linear colour, roughness, metalness
C={k:(lin(h),r,m) for k,(h,r,m) in dict(
  paint=('5a1a80',.25,.12),warm=('d9772e',.34,.35),copper=('d08a55',.26,.85),brass=('d9b060',.20,.95),black=('2a2b2f',.42,.15),satin=('232428',.50,.30),gloss=('1b1c20',.20,.10),rubber=('2b2a29',.86,0),tread=('343230',.93,0),
  wall=('b98a55',.78,0),bead=('2c2a28',.7,0),rim=('26272b',.36,.45),spoke=('b9bec4',.28,.85),nip=('c9ced3',.3,.85),hub=('2d2e33',.33,.5),steel=('a9adb2',.30,.9),dsteel=('6d7076',.36,.85),rotor=('b4b8bc',.24,.95),chain=('9a9ca0',.32,.9),chaind=('5d5f64',.42,.8),cog=('8f9297',.32,.9),
  grip=('26262a',.88,0),saddle=('222226',.58,0),saddle2=('2e2e33',.72,0),hose=('1d1d20',.55,0),lens=('eef3f6',.08,0),lamp=('c9d2d8',.15,.3),red=('c4141c',.16,0),redd=('7a0c12',.3,0),amber=('f08a1c',.16,0),white=('e9e7e0',.35,0),bottle=('dcd9d2',.32,0),bottle2=('6f2d97',.4,0),guard=('2a2b2e',.46,.05),
  tape=('2b2b2d',.97,0),tape2=('37373a',.95,0),maple=('d8b483',.55,0),maple2=('c39b69',.6,0),plyp=('6a2a90',.55,0),plyo=('d8762f',.55,0),gbase=('45176a',.30,0),gmid=('7d3fa8',.30,0),glil=('c7a3dc',.30,0),gcream=('f1e9d8',.30,0),gwarm=('ee8a37',.30,0),gdeep=('2a0d45',.30,0),
  alu=('b7bbc0',.30,.85),alud=('8c9096',.42,.75),ure=('efe9da',.38,0),ured=('dcd4c0',.62,0),core=('6a2a90',.38,0),bush=('e07a2c',.34,0),shield=('c98a58',.3,.7)).items()}
# ------------------------------------------------------------------ collecting
PARTS=[]
def put(part,P,F,M,N,a=None):
    P=np.asarray(P,float);F=np.asarray(F,int);M=np.full(len(F),M,object) if isinstance(M,str) else np.asarray(M,object);PARTS.append((part,P,F,M,np.asarray(N,float),np.ones(len(P)) if a is None else a))
def hard(part,P,F,M,ang=35):
    """triangles with split normals: edges sharper than ang stay sharp; normals weighted by area, so chamfers shade well"""
    P=np.asarray(P,float);F=np.asarray(F,int);x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-13;F,n,l=F[k],n[k],l[k];M=np.full(len(F),M,object) if isinstance(M,str) else np.asarray(M,object)[k]
    if not len(F):return
    q=n/l[:,None];_,w=np.unique(np.round(P/2e-6).astype(np.int64),axis=0,return_inverse=True);w=w.ravel()[F].ravel();fc=np.repeat(np.arange(len(F)),3);o=np.argsort(w,kind='stable');ws,fs=w[o],fc[o];st=np.flatnonzero(np.r_[True,ws[1:]!=ws[:-1]]);ct=np.diff(np.r_[st,len(ws)]);g=np.repeat(np.arange(len(st)),ct)
    i=np.repeat(np.arange(len(ws)),ct[g]);j=np.arange(len(i))-np.repeat(np.r_[0,np.cumsum(ct[g])[:-1]],ct[g])+np.repeat(st[g],ct[g]);ok=np.einsum('ij,ij->i',q[fs[i]],q[fs[j]])>math.cos(rad(ang));S=np.zeros((len(ws),3))
    for c in range(3):S[:,c]=np.bincount(i[ok],weights=n[fs[j[ok]],c],minlength=len(ws))
    N=np.empty_like(S);N[o]=S/np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-15);put(part,P[F].reshape(-1,3),np.arange(len(F)*3).reshape(-1,3),M,N)
def basis(d,up=None):
    """rows of the result are two directions across d"""
    d=un(d);u=A(0,1,0) if up is None else np.asarray(up,float)
    if abs(d@un(u))>.97:u=A(0,0,1)
    x=un(np.cross(u,d));return x,np.cross(d,x)
def grid(m,n,wrap=True):
    """triangles between m rings of n points"""
    j=np.arange(n if wrap else n-1);k=(j+1)%n;return np.concatenate([np.concatenate([np.stack([i*n+j,i*n+k,i*n+n+k],1),np.stack([i*n+j,i*n+n+k,i*n+n+j],1)]) for i in range(m-1)])
def sweep(part,pts,r,mat,n=8,caps=True,up=None,flat=1.,mats=None):
    """round (or flattened along `up`) bar along points; r one value or one per point"""
    Q=np.asarray(pts,float);m=len(Q);r=np.broadcast_to(np.asarray(r,float),(m,));T=np.gradient(Q,axis=0) if m>2 else np.repeat((Q[1]-Q[0])[None],2,0);T/=np.linalg.norm(T,axis=1,keepdims=True);x,y=basis(T[0],up);a=np.arange(n)*TAU/n;P=[];N=[]
    for i in range(m):
        if up is not None:x,y=basis(T[i],up)
        else:x=un(x-(x@T[i])*T[i]);y=np.cross(T[i],x)
        P.append(Q[i]+r[i]*(np.cos(a)[:,None]*x+flat*np.sin(a)[:,None]*y));N.append(np.cos(a)[:,None]*x*flat+np.sin(a)[:,None]*y)
    P=np.concatenate(P);N=np.concatenate(N);N/=np.linalg.norm(N,axis=1,keepdims=True);F=grid(m,n);put(part,P,F,mat if mats is None else np.array([mats[(i//(2*n))] for i in range(len(F))],object),N)
    if caps:
        for e,s in((0,-1),(m-1,1)):
            R=P[e*n:e*n+n];t=[[0,i,i+1] for i in range(1,n-1)];put(part,R,t if s>0 else [q[::-1] for q in t],mat if mats is None else mats[0 if s<0 else -1],np.repeat(s*T[e][None],n,0))
def crv(p,k=6):
    """Catmull-Rom through points"""
    p=np.asarray(p,float);q=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.arange(k)/k:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def lathe(part,o,d,prof,mat,n=24,ang=35,up=None,mf=None,closed=False):
    """turned body: prof = [(distance along d, radius[, material of the span that follows])]; mf(span, angle 0..1) -> material or None"""
    o=np.asarray(o,float);d=un(d);x,y=basis(d,up);a=np.arange(n)*TAU/n;R=np.cos(a)[:,None]*x+np.sin(a)[:,None]*y;P=np.concatenate([o+d*q[0]+R*max(q[1],0) for q in prof]);m=len(prof);F=grid(m,n);S=np.repeat(np.arange(m-1),2*n);an=np.tile(np.r_[np.arange(n),np.arange(n)],m-1)
    sm=[(q[2] if len(q)>2 else mat) for q in prof];M=np.array([(mf and mf(s,k/n)) or sm[s] for s,k in zip(S,an)],object);hard(part,P,F,M,ang)
def disc_ends(prof):return [(prof[0][0],0)]+list(prof)+[(prof[-1][0],0)]
def pip(p,loops):
    """even-odd test of points against closed loops"""
    c=np.zeros(len(p),bool)
    for L in loops:
        L=np.asarray(L,float);a,b=L,np.roll(L,-1,0)
        for i in range(0,len(L)):
            u,v=a[i],b[i]
            if u[1]==v[1]:continue
            k=(p[:,1]<u[1])!=(p[:,1]<v[1]);c^=k&(p[:,0]<(v[0]-u[0])*(p[:,1]-u[1])/(v[1]-u[1])+u[0])
    return c
def cdt(loops,extra=(),lines=()):
    V=[];E=[]
    for L in loops:n=len(V);V+=[tuple(q) for q in L];E+=[(n+i,n+(i+1)%len(L)) for i in range(len(L))]
    for L in lines:n=len(V);V+=[tuple(q) for q in L];E+=[(n+i,n+i+1) for i in range(len(L)-1)]
    V+=[tuple(q) for q in extra];r=delaunay_2d_cdt([Vector((float(a),float(b))) for a,b in V],E,[],0,1e-7,False);P=np.array([tuple(v) for v in r[0]],float);F=np.array([list(f) for f in r[2]],int);x=P[F];ar=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);F[ar<0]=F[ar<0][:,::-1];return P,F[np.abs(ar)>1e-11]
def plate(part,loops,o,ex,ey,th,mat,side=None,ang=35,mf=None,back=True):
    """flat plate with holes, th thick along ex x ey, centred on o"""
    P,F=cdt(loops);F=F[pip(P[F].mean(1),loops)];o,ex,ey=[np.asarray(v,float) for v in(o,ex,ey)];z=np.cross(ex,ey);g=lambda p,h:o+p[:,:1]*ex+p[:,1:2]*ey+z*h
    M=mat if mf is None else mf(P[F].mean(1));put(part,g(P,th/2),F,M,np.repeat(z[None],len(P),0))if back else None;put(part,g(P,-th/2),F[:,::-1],M,np.repeat(-z[None],len(P),0))
    for k,L in enumerate(loops):
        L=np.asarray(L,float);x,y=L[:,0],L[:,1]
        if ((x*np.roll(y,-1)-np.roll(x,-1)*y).sum()>0)==(k==0):L=L[::-1]
        n=len(L);W=np.concatenate([g(L,-th/2),g(L,th/2)]);hard(part,W,grid(2,n)[:,::-1],side or mat,ang)
def circ(r,n,c=(0,0),a0=0.):a=a0+np.arange(n)*TAU/n;return np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1)
def cbox(part,c,R,h,b,mat,ang=50):
    """box with chamfered edges; rows of R its axes, h half sizes, b chamfer"""
    c=np.asarray(c,float);R=np.asarray(R,float);h=np.asarray(h,float);P=[];ix={}
    for s in np.ndindex(2,2,2):
        g=np.array(s)*2-1
        for k in range(3):v=h-b;v=v.copy();v[k]=h[k];ix[(*s,k)]=len(P);P.append(c+(g*v)@R)
    F=[];P=np.array(P)
    def q(*i):
        p=P[list(i)];n=np.cross(p[1]-p[0],p[2]-p[0]);i=list(i) if n@(p.mean(0)-c)>0 else list(i)[::-1]
        for k in range(1,len(i)-1):F.append([i[0],i[k],i[k+1]])
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3
        for s in(0,1):
            def g(a,b_,kk):v=[0,0,0];v[k]=s;v[i]=a;v[j]=b_;return ix[(*v,kk)]
            q(g(0,0,k),g(1,0,k),g(1,1,k),g(0,1,k))
        for a in(0,1):
            for b_ in(0,1):
                def e(t,kk):v=[0,0,0];v[k]=t;v[i]=a;v[j]=b_;return ix[(*v,kk)]
                q(e(0,i),e(1,i),e(1,j),e(0,j))
    for s in np.ndindex(2,2,2):q(*[ix[(*s,k)] for k in range(3)])
    hard(part,P,F,mat,ang)
def bolt(part,p,d,r,h,mat='steel',n=6,sock=True):
    """hex or socket head: a low cylinder with a dark hole"""
    pr=[(0,r),(h*.75,r),(h,r*.82)]+([(h,r*.5,'satin'),(h*.45,r*.45,'satin'),(h*.45,0)] if sock else [(h,0)]);lathe(part,p,d,pr,mat,n,40)
def grad(f,P,e=.0005):
    P=P.astype('f4');I=np.eye(3,dtype='f4')*e;g=np.stack([f(P+d)-f(P-d) for d in I],1).astype(float);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def sdf(part,f,lo,hi,vox,n,c,paint=(),eps=.0006,keep=None):
    """field -> about n triangles with normals of the field; paint: (region field, material, edge length near the border)"""
    lo,hi=np.minimum(lo,hi),np.maximum(lo,hi);P,F=mesh_sdf(f,lo,hi,vox);x=P[F].mean(1)
    if keep is not None:F=F[keep(x)]
    P,F=reduce_(P,F,n);u,i=np.unique(F,return_inverse=True);P,F=P[u],i.reshape(-1,3);M=np.full(len(F),c,object)
    for g,m,h in paint:
        if isinstance(h,tuple):
            for e in h[:2]:P,F,M=cut(P,F,M,lambda q:g(q)-e,c)
    for g,m,h in paint:
        if isinstance(h,tuple):                                                          # band between two planes: g = height along an axis, h = (from, to, region)
            x=P[F].mean(1).astype('f4');v=g(x);M=M.copy();M[(v>h[0])&(v<h[1])&h[2](x)]=m
        else:P,F,M=cut(P,F,M,g,m,h,n*3)
    _,i,inv=np.unique(np.round(P/.00008).astype(int),axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];P=P[i];k=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F,M=F[k],M[k]
    for _ in range(2):N=grad(f,P,eps);P=P-N*np.clip(f(P.astype('f4')).astype(float),-.001,.001)[:,None]
    x=P[F];g=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);N=grad(f,P,eps)
    if np.einsum('ij,ij->i',g,N[F].mean(1)).sum()<0:F=F[:,::-1]
    put(part,P,F,M,N);print('  ',part,c,len(F),round(time.time()-t0,1),flush=True)
def tube(P,pts,rs,fl=None):
    """field of a bar through points"""
    d=None;pts=np.asarray(pts,'f4')
    for i in range(len(pts)-1):q=limb(P,pts[i],pts[i+1],[0,1],[rs[i],rs[i+1]],flat=fl);d=q if d is None else np.minimum(d,q)
    return d.astype('f4')
def cyl(P,c,d,r,h,b=.001):
    """round-edged cylinder about axis d with half height h"""
    d=un(d).astype('f4');q=P-np.asarray(c,'f4');t=q@d;w=np.sqrt(np.maximum(np.einsum('ij,ij->i',q,q)-t*t,0));x,y=w-(r-b),np.abs(t)-(h-b);return np.sqrt(np.maximum(x,0)**2+np.maximum(y,0)**2)+np.minimum(np.maximum(x,y),0)-b
def tab(x,y,w=.07):
    """radius table without kinks, for limb and interp"""
    k=np.exp(-.5*(np.arange(-32,33)/64/w)**2);return np.linspace(0,1,65),np.convolve(np.interp(np.linspace(-.5,1.5,129),x,y),k/k.sum(),'valid')
def bx(P,c,R,h,b=.002):return rbox(P,np.asarray(c,'f4'),np.asarray(R,'f4').T,h,b)
def mir(n0,part=None,to=None):
    """copy what was added since n0 to the other side"""
    for p,P,F,M,N,a in PARTS[n0:len(PARTS)]:
        if part is None or p==part:PARTS.append((to or p,P*A(-1,1,1),F[:,::-1],M,N*A(-1,1,1),a))
# ------------------------------------------------------------------ baked cavity shading and writing
def bake(groups,dist=.10,rays=72,amount=.62):
    if os.environ.get('NOAO'):return
    """share of the open sky over each vertex, seen past the parts of its own group; dark corners stay believable while wheels turn"""
    r=np.random.default_rng(3);u=(np.arange(rays)+.5)/rays;ph=np.arange(rays)*2.39996;L=np.stack([np.sqrt(u)*np.cos(ph),np.sqrt(u)*np.sin(ph),np.sqrt(1-u)],1);trees={}
    for i,(part,P,F,M,N,a) in enumerate(PARTS):
        g=groups.get(part,(part,))
        if g not in trees:
            Q=[];T=[];n=0
            for q in PARTS:
                if q[0] in g:k=~np.isin(q[3].astype(str),('hose','spoke','nip'));Q.append(q[1]);T.append(q[2][k]+n);n+=len(q[1])
            trees[g]=BVHTree.FromPolygons(np.concatenate(Q).tolist(),np.concatenate(T).tolist())
        t=trees[g];K=np.concatenate([np.round(P/2e-4),np.round(N*8)],1).astype(int);_,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);o=np.zeros(len(ix))
        for k,v in enumerate(ix):
            x,y=basis(N[v]);W=L[:,:1]*x+L[:,1:2]*y+L[:,2:]*N[v];p=Vector(P[v]+N[v]*.0007);s=0.
            for w in W:
                h=t.ray_cast(p,Vector(w),dist)[3]
                if h is not None:s+=1-h/dist*.75
            o[k]=s/rays
        if len(P)<.8*len(F):
            e=inv.ravel()[F];e=np.concatenate([e[:,[0,1]],e[:,[1,2]],e[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);d=np.maximum(np.bincount(e[:,0],minlength=len(ix)),1)
            for _ in range(3):o=.4*o+.6*np.bincount(e[:,0],weights=o[e[:,1]],minlength=len(ix))/d
        PARTS[i]=(part,P,F,M,N,a*(1-amount*np.clip(o[inv.ravel()]*1.15,0,1)))
    print('   baked',round(time.time()-t0,1),flush=True)
def tally():
    q={}
    for p,P,F,M,N,a in PARTS:
        for m in set(M.tolist()):q[p,m]=q.get((p,m),0)+int((M==m).sum())
    print(sorted(((v,*k) for k,v in q.items()),reverse=True)[:34])
def write(name,joints,order,jof,extra):
    B=[];off=0;js=[];tot=0
    def blob(a):
        nonlocal off
        b=a.tobytes();o=off;B.append(b);off+=len(b);p=-off%4;B.append(b'\0'*p);off+=p;return o
    ID={n:i for i,(n,_,_) in enumerate(joints)}
    for part in order:
        PP,NN,CC,FF=[],[],[],[];n=0
        for p,P,F,M,N,a in PARTS:
            if p!=part:continue
            ms=sorted(set(M.tolist()));mi=np.array([ms.index(m) for m in M]);K=F.ravel()*len(ms)+np.repeat(mi,3);u,i=np.unique(K,return_inverse=True);v,m=u//len(ms),u%len(ms);col=np.array([[*C[k][0],C[k][1],C[k][2]] for k in ms])[m];col[:,:3]*=a[v][:,None];PP.append(P[v]);NN.append(N[v]);CC.append(col);FF.append(i.reshape(-1,3)+n);n+=len(v)
        P,N,c,F=[np.concatenate(z) for z in(PP,NN,CC,FF)];K=np.c_[np.round(P*2e5),np.round(N*200),np.round(c*255)].astype('i4');_,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];P,N,c=P[i],N[i],c[i];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        x=P[F];w=np.einsum('ij,ij->i',np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),N[F].mean(1))<0;F[w]=F[w][:,::-1]      # winding always agrees with the normals
        assert np.isfinite(P).all() and np.isfinite(N).all() and F.max()<len(P);tot+=len(F);sid=np.zeros((len(P),4),'u1');sid[:,0]=ID[jof[part]];sw=np.zeros((len(P),4),'u1');sw[:,0]=255;u8=lambda a:np.round(np.clip(a,0,1)*255).astype('u1')
        js.append(dict(part=part,nv=len(P),ni=int(F.size),pos=blob(P.astype('<f4')),nor=blob(N.astype('<f4')),col=blob(u8(c[:,:4])),sid=blob(sid),swt=blob(sw),idx=blob(F.astype('<u4')),met=blob(u8(c[:,4]))));print('PART',part,'tris',len(F),'verts',len(P))
    r5=lambda v:[round(float(x),5) for x in v];b=b''.join(B);O=f'{DIR}/{name}';d=dict(joints=[dict(name=n,parent=-1 if q is None else ID[q],p=r5(p)) for n,q,p in joints],parts=js,norType='f32',bytes=len(b),**extra)
    open(O+'.bin.tmp','wb').write(b);open(O+'.json.tmp','w').write(json.dumps(d,separators=(',',':')));os.replace(O+'.bin.tmp',O+'.bin');os.replace(O+'.json.tmp',O+'.json');print('WROTE',name,'tris',tot,'bytes',len(b),round(time.time()-t0,1),'s',flush=True)
# ================================================================== BICYCLE
R=.338;WB=1.045;CS=.430;BBY=.285;CL=.170                                        # tyre radius, wheelbase, chainstay, bottom bracket height, crank
RA=A(0,R,-WB/2);FA=A(0,R,WB/2);BB=A(0,BBY,-WB/2+math.sqrt(CS*CS-(R-BBY)**2));PX=.138    # axles, bottom bracket, middle of a pedal from the centre plane
HA=rad(71);AX=A(0,math.sin(HA),-math.cos(HA));PF=A(0,math.cos(HA),math.sin(HA));Q0=FA-.045*PF;ax=lambda t,p=0.,x=0.:Q0+AX*t+PF*p+A(x,0,0)   # points of the steering axis
T_CR,T_H0,T_H1=.392,.400,.535;SA=rad(73.5);SD=A(0,math.sin(SA),-math.cos(SA));SN=A(0,math.cos(SA),math.sin(SA));st=lambda t,p=0.,x=0.:BB+SD*t+SN*p+A(x,0,0)
T_ST=.435;T_SAD=.672;T_STEM=T_H1+.052;BC=ax(T_STEM,.066);X_=A(1,0,0)
def barp(x):
    """middle of the handlebar at distance x from the centre plane"""
    a=np.abs(x);return A(x,BC[1]+.042*float(sst(.055,.150,a))+.05*max(a-.150,0),BC[2]-math.tan(rad(9))*float(np.log1p(np.exp((a-.085)/.012))*.012))
GX=.266;GDIR=un(barp(.30)-barp(.23));LF=un(A(0,-.42,.90))                              # grip centre; direction of the levers off the bar
def gear2(T,r,h=.0024,a0=0.):
    """outline of a sprocket: pitch radius r, T teeth with blunt tips, between them the round beds of the chain's rollers"""
    o=[]
    for i in range(T):
        for k,q in((.0,r-.0040),(.22,r-.0030),(.40,r+h),(.60,r+h),(.78,r-.0030)):a=a0+(i+k)*TAU/T;o.append((q*math.cos(a),q*math.sin(a)))
    return o
pitchr=lambda T:.0127/(2*math.sin(math.pi/T))
def wheel(part,c,front):
    nS=72;rc=R-.0243;a=.0231;S0=len(PARTS);pr=[]
    for q in list([-128,-116,-88,-60,-30,0,30,60,88,116,128]):
        f=rad(q);x,r=a*math.sin(f),rc+a*math.cos(f);z=abs(q);r-=.0004*(z<58);pr.append((x,r,'tread' if -60<=q<60 else 'wall' if -116<=q<116 else 'bead'))
    lathe(part,c,X_,pr,'tread',nS,50)
    # tread: short slanted blocks beside the middle groove, larger ones on the shoulders (short, so that their flat tops stay above the round casing)
    nT=56;V=[];F=[];sg=lambda x,ang:c+A(x,(rc+math.sqrt(max((a+.0013)**2-x*x,0)))*math.sin(ang),(rc+math.sqrt(max((a+.0013)**2-x*x,0)))*math.cos(ang))
    for i in range(nT):
        for k,(x0,x1,sk,ln) in enumerate(((.0009,.0066,.34,.70),(.0084,.0166,-.22,.60))):
            for s in(1,-1):
                b=(i+(.5 if s<0 else 0)+.40*k)*TAU/nT;w=TAU/nT*ln;t=TAU/nT*sk;Q=[(s*x0,b),(s*x1,b-t),(s*x1,b-t+w),(s*x0,b+w)];n=len(V);V+=[sg(x,g) for x,g in Q];m=np.mean(V[-4:],0)
                for x,g in Q:v=sg(x,g);e=A(0,math.sin(g),math.cos(g));q=c+A(0,rc*math.sin(g),rc*math.cos(g));V.append(q+(v-q)*((a-.0008)/(a+.0013))+(v-m)*.06)
                f=[[0,1,2],[0,2,3]]+[q for j in range(4) for q in([j,j+4,(j+1)%4+4],[j,(j+1)%4+4,(j+1)%4])];F+=[[n+q for q in (e if s<0 else e[::-1])] for e in f]
    F=np.array(F);x=np.array(V)[F].mean(1);F=F[(np.arange(len(F))%10<2)|(np.arange(len(F))%10!=8)&(np.arange(len(F))%10!=9)];hard(part,V,F,'tread',40)
    # rim with a warm arc on two sides, so that the turning shows
    rp=[(-.0138,.2970),(-.0138,.2840),(-.0122,.2765),(-.0070,.2700),(.0070,.2700),(.0122,.2765),(.0138,.2840),(.0138,.2970)];lathe(part,c,X_,rp,'rim',nS,38,mf=lambda s,g:'copper' if s in(1,5) and (abs(g-.25)<.052 or abs(g-.75)<.052) else None)
    v=lambda r,g,x=0.:c+A(x,r*math.sin(g),r*math.cos(g));lathe(part,v(.271,rad(5.6)),v(.2,rad(5.6))-v(.271,rad(5.6)),[(0,.0042,'nip'),(.003,.0042,'nip'),(.003,.0026,'satin'),(.030,.0026,'satin'),(.033,.0016,'satin'),(.033,0)],'nip',7)
    fl=((.0245,.0225),(-.0340,.0215)) if front else ((.0335,.0240),(-.0185,.0270))
    for si,(fx,fr) in enumerate(fl):
        for k in range(16):
            h=22.5*k+11.25*si+5;g=h+(67.5 if k%2==0 else -67.5);p0=v(fr,rad(h),fx+(.0017 if k%2==0 else -.0017)*(1 if fx>0 else -1));p1=v(.2705,rad(g),.0025*(1 if fx>0 else -1));d=un(p1-p0);sweep(part,[p0-d*.002,p1],.00105,'spoke',4,False);lathe(part,p1-d*.0135,d,[(0,.0014),(.0135,.0022)],'nip',4,95)
    if front:h=[(-.0480,.0060),(-.0480,.0095),(-.0390,.0100),(-.0372,.0265),(-.0325,.0270),(-.0300,.0135),(-.0150,.0110),(.0100,.0110),(.0200,.0150),(.0225,.0280),(.0270,.0280),(.0290,.0190),(.0370,.0190),(.0370,.0100),(.0480,.0095),(.0480,.0060)]
    else:h=[(-.0660,.0060),(-.0660,.0095),(-.0620,.0100),(-.0620,.0175),(-.0260,.0175),(-.0225,.0325),(-.0165,.0325),(-.0140,.0170),(0,.0150),(.0270,.0170),(.0315,.0290),(.0360,.0290),(.0380,.0190),(.0495,.0190),(.0495,.0110),(.0660,.0100),(.0660,.0060)]
    lathe(part,c,X_,h,'hub',18,30);xr=.0395 if front else .0520
    # rotor
    ro=[(.0785+.0015*math.cos(k*TAU/6))for k in range(96)];out=[(r*math.cos(k*TAU/96),r*math.sin(k*TAU/96)) for k,r in enumerate(ro)];hl=[];nA=6
    for k in range(18):
        g=k*TAU/18+.05;hl.append([((.0715+u)*math.cos(g+w+u*3),(.0715+u)*math.sin(g+w+u*3)) for u,w in((-.0042,-.035),(-.0042,.035),(.0040,.035),(.0040,-.035))])
    ph=[]
    for k in range(nA):
        g=k*TAU/nA;s=lambda r,u:(r*math.cos(g+u),r*math.sin(g+u));L=[s(.0612,.10),s(.0622,.36),s(.0622,.62),s(.0612,.84),s(.0480,.62),s(.0300,.42),s(.0262,.36),s(.0255,-.18),s(.0290,-.20),s(.0460,-.08)];ph.append(L)
    plate(part,[out]+hl+[circ(.0638,48)],c+A(xr,0,0),A(0,0,1),A(0,1,0),.0020,'rotor',ang=30);plate(part,[circ(.0660,36)]+ph+[circ(.0165,18)],c+A(xr,0,0),A(0,0,1),A(0,1,0),.0032,'gloss',ang=30);lathe(part,c+A(xr+.0008,0,0),X_,[(0,.0225),(.0035,.0220),(.0045,.0165),(.0045,.0110)],'copper',20,30)
    for g in(rad(39),rad(219)):   # reflectors between the spokes
        p=v(.205,g);e=un(v(1,g)-c);cbox(part,p+A(0,0,0),[X_,np.cross(e,X_),e],(0.0040,.0215,.0070),.0022,'amber')
    if not front:
        T=(11,13,15,18,22,27,32)
        for i,t in enumerate(T):
            x=-.0603+.0046*i;r=pitchr(t);inr=.0172 if i<2 else pitchr(T[i-1])-.0075
            n0=len(PARTS);plate(part,[gear2(t,r,.0022,.61*i)]+[circ(inr,max(12,t//2))],c+A(x,0,0),A(0,0,1),A(0,1,0),.0020,'cog',side='dsteel',ang=30,back=i==6)
            for k in range(n0,len(PARTS)):q=PARTS[k];w=np.linalg.norm(q[1][:,1:]-c[1:],axis=1);PARTS[k]=(*q[:5],q[5]*np.interp(w,[inr,r-.0050,r-.002],[.22,.80,1.12]))
        lathe(part,c+A(-.0614,0,0),-X_,[(0,.0185),(.0014,.0185),(.0022,.0165),(.0022,.0110)],'copper',18,30);lathe(part,c+A(-.0225,0,0),-X_,[(0,.0540),(.0012,.0545),(.004,.043),(.004,.030)],'satin',28,30)
def belt():
    """chain line (z,y): sprocket, ring, tension pulley, guide pulley"""
    cog,ring=pitchr(18),pitchr(40);gp=RA[1:][::-1]+A(.011,-.0725);tp=gp+A(.020,-.0530);S=[(RA[1:][::-1],cog,-1),(BB[1:][::-1],ring,-1),(tp,pitchr(11),-1),(gp,pitchr(11),1)];O=[];n=len(S);ln=[]
    for i in range(n):
        (c1,r1,s1),(c2,r2,s2)=S[i],S[(i+1)%n];D=c2-c1;L=np.linalg.norm(D);th=math.atan2(D[1],D[0])-math.asin((s2*r2-s1*r1)/L);nn=A(-math.sin(th),math.cos(th));ln.append((c1-s1*r1*nn,c2-s2*r2*nn))
    for i in range(n):
        c,r,s=S[(i+1)%n];p,q=ln[i][0],ln[(i+1)%n][0];O+=[p+(ln[i][1]-p)*t for t in np.linspace(0,1,60)[:-1]];a0=math.atan2(*(ln[i][1]-c)[::-1]);a1=math.atan2(*(q-c)[::-1]);da=(a1-a0)*s%TAU*s;O+=[c+r*A(math.cos(a0+da*t),math.sin(a0+da*t)) for t in np.linspace(0,1,80)[:-1]]
    return np.array(O),gp,tp
def bike():
    PARTS.clear()
    # ---- main frame: one field, so that the tubes flow into each other like smoothed welds
    ht0,ht1=ax(T_H0),ax(T_H1);tt0,tt1=ax(T_H1-.030,-.008),st(T_ST-.040);dt0,dt1=ax(T_H0+.040,-.010),BB+A(0,.004,.004)
    cs=[A(.024,-.002,-.020),A(.030,.002,-.075),A(.0385,.010,-.150),A(.0475,.025,-.250),A(.0640,.043,-.350),A(.0712,.052,-.405)];cs=crv([BB+q for q in cs],3);ss0=st(T_ST-.052);ss=crv([ss0+A(.010,0,0),ss0+A(.026,-.030,-.030),ss0+A(.0395,-.095,-.095),RA+A(.0530,.135,.128),RA+A(.0672,.040,.036),RA+A(.0712,.014,.011)],3)
    wd=un(dt1-dt0);wn=un(np.cross(wd,X_))
    def main(P):
        h=((P-n8(ht0))@n8(AX))/(T_H1-T_H0);rr=np.interp(h,*tab([0,.08,.20,.5,.84,.94,1],[.0262,.0258,.0226,.0206,.0202,.0226,.0227],.035)).astype('f4');q=P-n8(ht0);t=q@n8(AX);w=np.sqrt(np.maximum(np.einsum('ij,ij->i',q,q)-t*t,0));H=smax(w-rr,np.abs(t-(T_H1-T_H0)/2)-(T_H1-T_H0)/2,.002)
        t=np.clip(((P-n8(dt0))@n8(wd))/np.linalg.norm(dt1-dt0),0,1);D=limb(P,n8(dt0),n8(dt1),*tab([0,.10,.25,.75,.92,1],[.0210,.0204,.0190,.0190,.0205,.0215]),flat=(n8(X_),1.10));T=limb(P,n8(tt0),n8(tt1),*tab([0,.12,.3,.8,1],[.0180,.0168,.0150,.0140,.0148]),flat=(n8(X_),.94))
        S=limb(P,n8(BB),n8(st(T_ST)),*tab([0,.08,.2,1],[.0190,.0178,.0168,.0168]));S=smax(S,(P-n8(st(T_ST)))@n8(SD),.0015);B=cyl(P,BB,X_,.0232,.0365,.002)
        d=smin(H,smin(D,T,.012),.013);d=smin(d,S,.012);d=smin(d,B,.012);return smax(d,-np.maximum(cyl(P,ax(T_H0-.0115),AX,.036,.0150,.0005),.0268-w),.0006)
    def rear(P):
        a=P.copy();a[:,0]=np.abs(a[:,0]);n=len(cs);c=tube(a,cs,np.interp(np.arange(n)/(n-1),[0,.25,.6,1],[.0125,.0118,.0096,.0066]));m=len(ss);s=tube(a,ss,np.interp(np.arange(m)/(m-1),[0,.3,1],[.0092,.0080,.0064]));d=smin(c,s,.010)
        e=cyl(a,RA+A(.0708,.0,.0),X_,.0170,.0040,.0012);d=smin(d,e,.012);r=limb(P,n8(RA+A(-.0705,-.010,-.002)),n8(RA+A(-.0705,-.031,-.010)),[0,1],[.0095,.0085],flat=(n8(X_),2.2));d=smin(d,r,.006)      # dropouts and the hanger of the derailleur
        br=limb(P,n8(ss0+A(-.034,-.060,-.058)),n8(ss0+A(.034,-.060,-.058)),[0,1],[.0058,.0058]);cb=limb(P,n8(BB+A(-.030,.0045,-.070)),n8(BB+A(.030,.0045,-.070)),[0,1],[.0085,.0085]);d=smin(d,np.minimum(br,cb),.008)
        k=bx(P,RA+A(.0640,.034,.062),np.eye(3),(.006,.010,.024),.004);return smin(d,k,.010)
    f=lambda P:smin(main(P),rear(P),.009)
    sg_=lambda P:(P-n8(BB))@n8(SD);sr=lambda P:(np.abs((P-n8(BB))@n8(SN))<.026)&(np.abs(P[:,0])<.03)
    sdf('frame',f,A(-.085,BBY-.05,-WB/2-.03),A(.085,ax(T_H1)[1]+.01,.42),.0021,4950,'paint',[(sg_,'warm',(.243,.262,sr)),(sg_,'warm',(.268,.2725,sr))])
    for y in(.0370,-.0370):lathe('frame',BB+A(y,0,0),A(np.sign(y),0,0),[(0,.0225),(.006,.0225),(.008,.0200),(.008,.0120)],'satin',26,30)                            # bearing cups
    lathe('frame',st(T_ST-.012),SD,[(0,.0172),(0,.0204),(.013,.0204),(.0145,.0190),(.0145,.0150)],'copper',28,30);n0=len(PARTS);cbox('frame',st(T_ST-.0055,-.0215),[X_,SD,SN],(.0075,.0062,.0050),.0015,'copper');bolt('frame',st(T_ST-.0055,-.0215,-.0075),-X_,.0032,.003)
    hb=ax((T_H0+T_H1)/2+.010,.0213);n1=len(PARTS);ar=lambda w,h0,h1,n,x=0.:[(x+w*math.cos(t),h1-w+w*math.sin(t)) for t in np.linspace(0,math.pi,n)]+[(x+w*q,h0) for q in np.linspace(-1,1,7 if n>9 else 2)];plate('frame',[np.array(ar(.0135,-.0190,.0190,15)),np.array(ar(.0048,-.0125,.0105,9)),np.array(ar(.0020,-.0125,.0010,5,.0088)),np.array(ar(.0020,-.0125,.0010,5,-.0088))],hb+PF*.0010,X_,AX,.0026,'brass',ang=30)
    for k in range(n1,len(PARTS)):                                                      # laid onto the tube
        q=PARTS[k];h=np.where((q[1]-hb)@PF>.0010,.0015,-.0012);P=q[1]
        for _ in range(8):P=P+np.outer(h-f(P.astype('f4')),PF)
        N=q[4];k0=np.abs(N@PF)>.9;N=np.where(k0[:,None],grad(f,P)*np.sign(N@PF)[:,None],N);PARTS[k]=(q[0],P,q[2],q[3],N,q[5])
    # ---- seat post, saddle, rear light
    lathe('frame',st(T_ST-.01),SD,[(0,.0145),(T_SAD-T_ST-.052,.0145),(T_SAD-T_ST-.050,.0135)],'satin',22,40);sp=st(T_SAD);cl=st(T_SAD-.052)
    sdf('frame',lambda P:smin(limb(P,n8(cl-SD*.012),n8(cl+A(0,.004,0)),[0,1],[.0140,.0150]),bx(P,cl+A(0,.007,.0),np.eye(3),(.0255,.0075,.0170),.004),.012),cl-.045,cl+.045,.0016,300,'satin');cbox('frame',cl+A(0,.0190,.0),np.eye(3),(.0265,.0042,.0150),.002,'satin')
    for z in(.0110,-.0110):bolt('frame',cl+A(0,.0015,z),A(0,-1,0),.0040,.006,'steel')
    for s in(1,-1):sweep('frame',crv([sp+A(s*q[0],q[1],q[2]) for q in((.036,-.016,-.088),(.033,-.034,-.068),(.0225,-.0410,-.030),(.0220,-.0410,.040),(.0190,-.034,.090),(.010,-.026,.135))],3),.0035,'dsteel',6)
    def sad(P):
        q=P-n8(sp);x,y,z=np.abs(q[:,0]),q[:,1],q[:,2];w=np.interp(z,[-.105,-.095,-.075,-.050,-.020,.02,.06,.11,.150,.168],[.040,.056,.0680,.0700,.0600,.0400,.0265,.0195,.0170,.0120]).astype('f4');w2=w
        top=np.interp(z,[-.105,-.06,-.02,.04,.10,.168],[.006,.0045,.000,-.0030,-.0015,-.0045]).astype('f4');u=np.clip(x/np.maximum(w2,.001),0,1.2);yt=top-.0165*u**2.6-.0045*np.exp(-(x/.0095)**2)*sst(.115,.07,z)*sst(-.105,-.07,z)
        d=smax(y-yt,(x-w)*.82,.016);d=smax(d,-(y+.0310+.004*np.cos(z*22)-.006*u),.006);d=smax(d,z-.166,.022);d=smax(d,-.103-z,.024);return d*.85
    side=lambda P:P[:,1]-n8(sp)[1]+.0190
    sdf('frame',sad,sp+A(-.08,-.05,-.12),sp+A(.08,.02,.18),.0017,1250,'saddle',[(side,'saddle2',None)]);cbox('frame',sp+A(0,-.0205,-.1000),[X_,un(A(0,1,-.35)),un(A(0,.35,1))],(.013,.0050,.0030),.0012,'copper')
    rl=st(T_ST+.082,-.030);R_=[X_,SD,-SN];sdf('frame',lambda P:bx(P,rl,R_,(.0125,.0230,.0095),.0065),rl-.05,rl+.05,.0013,420,'satin',[(lambda P:np.maximum(.0010-(P-n8(rl))@n8(-SN),np.abs((P-n8(rl))@n8(SD))-.0195),'red',.006)]);lathe('frame',st(T_ST+.074),SD,[(0,.0145),(0,.0172),(.016,.0172),(.016,.0145)],'hose',20,30);cbox('frame',st(T_ST+.082,-.0180),R_,(.0060,.0080,.0060),.0015,'hose')
    # ---- bottle and cage on the down tube
    b0=dt0+wd*.215+wn*0;up=un(np.cross(X_,wd));up=up if up[1]>0 else -up;bo=b0+up*.0615;bd=-wd                                          # bd points to the head
    lathe('frame',bo-bd*.075,bd,[(0,0),(0,.0320),(.004,.0360),(.050,.0360),(.056,.0335),(.074,.0335),(.080,.0360),(.118,.0360),(.128,.0340),(.138,.0285,'satin'),(.138,.0305,'satin'),(.156,.0300,'satin'),(.163,.0230,'satin'),(.166,.0110,'warm'),(.176,.0095,'warm'),(.180,.0110,'warm'),(.186,.0085,'warm'),(.186,0)],'bottle',20,38,mf=lambda s,g:'bottle2' if s in(3,4,5) else None)
    fr=lambda t,x,u:bo+bd*t+X_*x+up*u
    for s in(1,-1):sweep('frame',crv([fr(-.074,s*.010,-.0405),fr(-.050,s*.017,-.0395),fr(-.005,s*.0345,-.0220),fr(.030,s*.0395,.0010),fr(.047,s*.0330,.0220),fr(.050,s*.0140,.0375),fr(.050,0,.0400)],3),.0026,'satin',5,False)
    sweep('frame',crv([fr(-.074,-.010,-.0405),fr(-.0795,-.013,-.0300),fr(-.0795,-.016,-.0040),fr(-.0795,0,.0110),fr(-.0795,.016,-.0040),fr(-.0795,.013,-.0300),fr(-.074,.010,-.0405)],3),.0026,'satin',5,False);cbox('frame',fr(-.030,0,-.0400),[X_,bd,up],(.0130,.0500,.0022),.001,'satin')
    # ---- mudguards with wire stays
    def guard(part,c,a0,a1,rg=R+.0135,w=.0255):
        n=27;m=np.linspace(-1,1,7);P=[];N=[]
        for i in range(n):
            g=rad(a0+(a1-a0)*i/(n-1));e=A(0,math.sin(g),math.cos(g));tp=min(1,(min(i,n-1-i)+1.2)/3.)**.5
            for k in(0,1):
                for u in(m if k==0 else m[::-1]):x=u*w*tp;r=rg-.0100*abs(u)**2.4-(.0016 if k else 0);P.append(c+e*r+X_*x);q=un(e+X_*(.024*np.sign(u)*abs(u)**1.4/w));N.append(-q if k else q)
        F=grid(n,14);e=[[0,i,i+1] for i in range(1,13)];F=np.concatenate([F,np.array(e),np.array(e)[:,::-1]+14*(n-1)]);P=np.array(P);x=P[F];s=np.einsum('ij,ij->i',np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),np.array(N)[F].mean(1)).sum();put(part,P,F if s>0 else F[:,::-1],'guard',N)
    guard('frame',RA,38,205);guard('steer',FA,62,196)
    for part,c,gs,sx in(('frame',RA,(152,196),.071),('steer',FA,(150,188),.060)):
        for g in gs:
            e=A(0,math.sin(rad(g)),math.cos(rad(g)));k=c+e*(R+.0060)
            for s in(1,-1):sweep(part,crv([c+A(s*sx,.012,-.010),c+A(s*sx,0,0)+(k-c)*.35,c+A(s*.050,0,0)+(k-c)*.86,k+A(s*.0262,0,0)],3),.0016,'satin',4,False);cbox(part,k+A(s*.0250,0,0),[X_,e,np.cross(X_,e)],(.0022,.0070,.0045),.001,'satin')
    # ---- rear brake: rotor side is the left
    def caliper(part,c,x,u,v):
        o=c+u*.0660+A(x,0,0);R3=[X_,u,v]
        def f(P):
            d=bx(P,o+u*.004,R3,(.0135,.0185,.0240),.006);d=smin(d,cyl(P,o+u*.002+X_*.012,X_,.0125,.0060,.002),.004);d=smin(d,bx(P,o+u*.0215,R3,(.0070,.0060,.0330),.0035),.006);return smax(d,-bx(P,o-u*.003,R3,(.0027,.0205,.0320),.0004),.001)
        sdf(part,f,o-.05,o+.05,.0012,500,'black');lathe(part,o+u*.002+X_*.0172,X_,[(0,.0085),(.0016,.0080),(.0016,.0050,'satin'),(.0004,.0040),(.0004,0)],'copper',14,30)
        for s in(1,-1):bolt(part,o+u*.0265+v*s*.0270,u,.0042,.0035,'steel',8)
        return o+u*.010+v*.024+X_*.006
    g=rad(17);u=A(0,math.sin(g),math.cos(g));v=un(np.cross(X_,u));v=v if v[1]>0 else -v;h0=caliper('frame',RA,.0520,u,v);sweep('frame',crv([h0,h0+A(.003,.020,.014),h0+A(.002,.020,.036),RA+A(.0570,.008,.118),RA+A(.0550,-.016,.122)],4),.0025,'hose',6);sweep('frame',crv([RA+A(-.0560,-.013,.105),RA+A(-.0660,-.024,.050),RA+A(-.0720,-.034,-.010),RA+A(-.0745,-.050,-.040),RA+A(-.0745,-.066,-.024)],4),.0023,'hose',6)
    lathe('frame',RA+A(-.0750,0,0),-X_,[(0,.0088),(.004,.0085),(.0055,.0070),(.0055,.0040,'satin'),(.002,.0036,'satin'),(.002,0)],'copper',14,30);lathe('frame',RA+A(.0750,0,0),X_,[(0,.0088),(.004,.0085),(.0055,.0070),(.0055,.0040,'satin'),(.002,.0036,'satin'),(.002,0)],'copper',14,30)
    # ---- derailleur
    path,gp,tp=belt();xc=-.0465;z3=lambda p,x:A(x,p[1],p[0]);kn=RA+A(-.0755,-.034,-.012);pk=z3(gp,-.0690)+A(0,-.002,-.010)
    def rd(P):
        d=cyl(P,kn+A(-.001,0,0),X_,.0115,.0085,.002);d=smin(d,cyl(P,pk,X_,.0125,.0110,.002),.003);m=smin(limb(P,n8(kn+A(-.007,-.002,0)),n8(pk+A(-.010,.004,0)),[0,1],[.0085,.0090],flat=(n8(X_),1.7)),limb(P,n8(kn+A(.003,-.005,-.006)),n8(pk+A(.002,.004,-.006)),[0,1],[.0060,.0060]),.004);return smin(d,m,.004)
    sdf('frame',rd,np.minimum(kn,pk)-.03,np.maximum(kn,pk)+.03,.0013,850,'black');lathe('frame',pk+A(-.0108,0,0),-X_,[(0,.0075),(.0012,.0070),(.0012,0)],'copper',14,30);lathe('frame',kn+A(-.0092,0,0),-X_,[(0,.0070),(.0015,.0062),(.0015,.0035,'satin'),(0.0,.003),(0.0,0)],'steel',14,30)
    d2=un(tp-gp);n2=A(-d2[1],d2[0]);L=np.linalg.norm(tp-gp);cage=[gp+(d2*math.cos(t)+n2*math.sin(t))*.0135 for t in np.linspace(math.pi/2,3*math.pi/2,9)]+[gp+d2*L*.5-n2*.0075]+[tp+(d2*math.cos(t)+n2*math.sin(t))*.0135 for t in np.linspace(-math.pi/2,math.pi/2,9)]+[gp+d2*L*.5+n2*.0075]
    for x,m in((xc-.0068,'satin'),(xc+.0068,'dsteel')):plate('frame',[np.array(cage)],A(x,0,0),A(0,0,1),A(0,1,0),.0018,m)
    for p in(gp,tp):plate('frame',[np.array(gear2(11,pitchr(11),.0020))+p],A(xc,0,0),A(0,0,1),A(0,1,0),.0032,'satin');bolt('frame',z3(p,xc-.0078),-X_,.0040,.0022,'steel',8);lathe('frame',z3(p,xc-.0060),X_,[(0,.0050),(.0120,.0050)],'dsteel',8)
    # ---- chain: plates and rollers of every link
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[path,path[:1]],axis=0),axis=1))];Lc=s[-1];n=int(round(Lc/.0127/2))*2;at=lambda q:A(np.interp(q%Lc,s,np.r_[path[:,0],path[0,0]]),np.interp(q%Lc,s,np.r_[path[:,1],path[0,1]]));pt=[at(i*Lc/n) for i in range(n)]
    for i in range(n):
        a,b=pt[i],pt[(i+1)%n];o=i%2;d=un(b-a);m=A(-d[1],d[0]);h=.0043 if o else .0039;l=np.linalg.norm(b-a);sh=[(-.0040,0),(-.0024,h),(.0022,h),(l/2,h*.62),(l-.0022,h),(l+.0024,h),(l+.0040,0),(l+.0024,-h),(l-.0022,-h),(l/2,-h*.62),(.0022,-h),(-.0024,-h)];sh=[sh[k] for k in((0,1,3,5,6,7,9,11))];xp=.0033 if o else .0022
        for sg in(-1,1):
            P=np.array([[xc+sg*xp,*(a+d*u+m*w)[::-1]] for u,w in sh]+[[xc+sg*(xp-.0011),*(a+d*u+m*w)[::-1]] for u,w in sh]);F=[[0,k,k+1] for k in range(1,7)]+[q for k in range(8) for q in([k,8+k,8+(k+1)%8],[k,8+(k+1)%8,(k+1)%8])];F=np.array(F);nr=np.cross(P[2]-P[0],P[4]-P[0]);F=F if nr[0]*sg>0 else F[:,::-1];hard('chain',P,F if o else F[:6],'chain' if o else 'chaind',40)
        ro=[a+A(math.cos(t),math.sin(t))*.0038 for t in np.arange(4)*TAU/4];P=np.array([[xc+x,q[1],q[0]] for x in(-.0014,.0014) for q in ro]);hard('chain',P,grid(2,4),'dsteel',95)
        if o:
            for q in(a,b):P=np.array([[xc-xp-.0006,*(q+A(math.cos(t),math.sin(t))*.0018)[::-1]] for t in np.arange(6)*TAU/6]);put('chain',P,[[0,k,k+1] for k in range(1,5)],'steel',np.repeat(A(-1,0,0)[None],6,0))
    # ---- crank set; left arm forward, right arm back
    def arm(s):
        e=BB+A(s*.0805,0,s*CL);b=BB+A(s*.0610,0,0)
        def f(P):
            d=limb(P,n8(b+A(s*.001,0,0)),n8(e),[0,.12,.45,.9,1],[.0165,.0140,.0118,.0118,.0135],flat=(n8(X_),1.65));d=smin(d,cyl(P,b,X_,.0185,.0110,.003),.008);d=smin(d,cyl(P,e,X_,.0145,.0075,.003),.006);g=limb(P,n8(b+A(s*.0125,0,s*.030)),n8(e+A(s*.0105,0,-s*.028)),[0,1],[.0042,.0042]);d=smax(d,-g,.003)
            if s<0:
                for k in range(4):t=rad(45+90*k);d=smin(d,limb(P,n8(b+A(.004,0,0)),n8(BB+A(-.0515,.0540*math.sin(t),.0540*math.cos(t))),[0,1],[.0085,.0062],flat=(n8(X_),1.5)),.010)
            return d
        sdf('crank',f,np.minimum(b,e)-A(.03,.075,.075 if s<0 else .03),np.maximum(b,e)+A(.03,.075,.075 if s<0 else .03),.0018,1150 if s<0 else 600,'black');o=b+A(s*.0128,0,0);lathe('crank',o,A(s,0,0),[(0,.0115),(.0012,.0108),(.0012,.0060,'satin'),(-.002,.0055,'satin'),(-.002,0)],'copper',16,30);lathe('crank',e+A(s*.0065,0,0),A(s,0,0),[(0,.0085),(.0035,.0085),(.0035,.0045)],'steel',8,30)
    arm(1);arm(-1);lathe('crank',BB+A(-.052,0,0),X_,[(0,.0120),(.104,.0120)],'dsteel',14);r=pitchr(40);win=[]
    for k in range(4):
        t0_=rad(90*k);win.append([(q*math.cos(t0_+w),q*math.sin(t0_+w)) for q,w in((.0690,-.50),(.0700,-.25),(.0705,0),(.0700,.25),(.0690,.50),(.0600,.42),(.0585,.2),(.0580,0),(.0585,-.2),(.0600,-.42))])
    plate('crank',[gear2(40,r,.0028)]+win+[circ(.0475,40)],BB+A(xc,0,0),A(0,0,1),A(0,1,0),.0034,'satin',side='dsteel',ang=30)
    for k in range(4):t=rad(45+90*k);bolt('crank',BB+A(-.0565,.0540*math.sin(t),.0540*math.cos(t)),-X_,.0055,.0030,'copper',10)
    # ---- platform pedals
    for s,nm in((1,'pedalL'),(-1,'pedalR')):
        c=BB+A(s*PX,0,s*CL)
        def f(P):
            q=P-n8(c);x,y,z=np.abs(q[:,0]),q[:,1],np.abs(q[:,2]);e=np.maximum(x-.0475+.10*np.maximum(z-.028,0)*3,0);d=bx(P,c,np.eye(3),(.0480,.0080,.0500),.0040);d=smax(d,(x*.55+z*.835)-.0640,.006);d=smax(d,np.abs(y)-(.0066+.35*np.maximum(z-.018,0)*.12+.0010*(z>1)),.002)
            for zc,hz in((.0300,.0110),):
                for x0,x1 in((-.036,-.0035),(.0035,.036)):w=rbox(np.stack([q[:,0],y,z],1),np.array([(x0+x1)/2,0,zc],'f4'),np.eye(3,dtype='f4'),((x1-x0)/2,.02,hz),.004);d=smax(d,-w,.0025)
            return smin(d,np.maximum(np.sqrt(y*y+z*z)-.0088,x-.047),.004)
        sdf(nm,f,c-.065,c+.065,.0015,780,'black');lathe(nm,c+A(-s*.0470,0,0),A(-s,0,0),[(-.005,.0070),(.006,.0070),(.0085,.0050)],'steel',10)
        for x in(-.0410,0,.0410):
            for z in(-.0445,.0445):
                if x==0:z*=1.0
                else:z*=.92
                for y in(1,-1):lathe(nm,c+A(x,y*.0062,z),A(0,y,0),[(0,.0021),(.0044,.0019),(.0044,0)],'steel',6,40)
        for z in(1,-1):cbox(nm,c+A(0,0,z*.0500),np.eye(3),(.0220,.0046,.0014),.0008,'amber')
    # ---- fork, stem, bar
    T0=T_CR
    def fork(P):
        a=P.copy();a[:,0]=np.abs(a[:,0]);l=crv([ax(T0-.012,.0,.030),ax(T0-.030,.002,.0470),ax(T0-.075,.006,.0540),FA+AX*.150-PF*.020+A(.0555,0,0),FA+AX*.050-PF*.006+A(.0560,0,0),FA+A(.0560,.012,-.002)],3);n=len(l);d=tube(a,l,np.interp(np.arange(n)/(n-1),[0,.3,.7,1],[.0150,.0148,.0115,.0092]),(n8(PF),.80));c=limb(P,n8(ax(T0-.014,0,-.030)),n8(ax(T0-.014,0,.030)),[0,.5,1],[.0150,.0185,.0150]);d=smin(d,c,.014);d=smin(d,cyl(P,ax(T0-.006),AX,.0258,.0100,.002),.010);d=smax(d,(P-n8(ax(T0+.0030)))@n8(AX),.0010);d=smin(d,cyl(a,FA+A(.0545,0,0),X_,.0140,.0040,.0015),.010)
        k=bx(P,FA+A(.0520,0,0)+(AX*.80-PF*.60)*.0930+PF*.004,[X_,un(AX*.80-PF*.60),un(AX*.60+PF*.80)],(.0060,.0090,.0300),.004);return smin(d,k,.012)
    fg=lambda P:(P-n8(FA))@n8(AX);al=lambda P:P[:,1]>0;sdf('steer',fork,A(-.085,FA[1]-.03,ax(T0)[2]-.05),A(.085,ax(T0+.02)[1],FA[2]+.05),.0019,2180,'paint',[(fg,'warm',(.205,.224,al)),(fg,'warm',(.1945,.199,al))])
    lathe('steer',FA+A(-.0585,0,0),-X_,[(0,.0085),(.004,.0085),(.0055,.0070),(.0055,.0040,'satin'),(.002,.0036,'satin'),(.002,0)],'copper',14,30);lathe('steer',FA+A(.0585,0,0),X_,[(0,.0085),(.004,.0085),(.0055,.0070),(.0055,.0040,'satin'),(.002,.0036,'satin'),(.002,0)],'copper',14,30)
    u=un(AX*.80-PF*.60);v=un(AX*.60+PF*.80);h0=caliper('steer',FA,.0395,u,v);sweep('steer',crv([h0,h0+AX*.030+PF*.012+A(.010,0,0),FA+AX*.175-PF*.0415+A(.0590,0,0),FA+AX*.250-PF*.0520+A(.0550,0,0),FA+AX*.290-PF*.0400+A(.0520,0,0)],4),.0025,'hose',6)
    lathe('steer',ax(T_H1),AX,[(0,.0226),(.002,.0230),(.009,.0205),(.012,.0180),(.012,.0178,'copper'),(.022,.0178,'copper'),(.022,.0178),(.032,.0178),(.032,.0150)],'satin',28,30)
    lathe('steer',ax(T_CR),AX,[(0,.0245),(.0004,.0274),(.0048,.0283),(.0100,.0283),(.0110,.0275),(.0110,.0240)],'copper',34,30);sc=ax(T_STEM)
    def stem(P):
        d=cyl(P,sc,AX,.0190,.0200,.0025);d=smin(d,limb(P,n8(sc+PF*.006),n8(BC-PF*.012),[0,.5,1],[.0150,.0138,.0165],flat=(n8(X_),.95)),.010);return smin(d,cyl(P,BC,X_,.0215,.0230,.003),.010)
    sdf('steer',stem,np.minimum(sc,BC)-.04,np.maximum(sc,BC)+.04,.0016,960,'black');lathe('steer',sc+AX*.0195,AX,[(0,.0175),(.004,.0170),(.0055,.0145),(.0055,.0050,'steel'),(.003,.0040,'satin'),(.003,0)],'copper',22,30)
    for x in(-.0155,.0155):
        for y in(-.0165,.0165):bolt('steer',BC+A(x,0,0)+AX*y+PF*.0125,PF,.0036,.0040,'steel',8)
    for y in(.0100,-.0100):bolt('steer',sc+AX*y-PF*.0165+A(-.0095,0,0),-PF,.0036,.0045,'steel',8)
    xs=np.r_[-.205,-.175,np.linspace(-.155,.155,21),.175,.205];sweep('steer',[barp(x) for x in xs],[float(np.interp(abs(x),[0,.046,.085,1],[.0158,.0158,.0111,.0111])) for x in xs],'satin',13)
    for s in(1,-1):
        S=A(s,1,1);n0=len(PARTS);g0=barp(.199);gl=.134;w=[(0,.0128),(0,.0166,'copper'),(.0085,.0166,'copper'),(.0085,.0150)];k=.0100
        while k<gl-.018:w+=[(k,.0150),(k+.0014,.0160),(k+.0086,.0160),(k+.0100,.0150)];k+=.0116
        w+=[(gl-.0105,.0150),(gl-.0105,.0166,'copper'),(gl-.002,.0166,'copper'),(gl-.002,.0160,'satin'),(gl+.001,.0140,'satin'),(gl+.001,0)];lathe('steer',g0,GDIR,w,'grip',18,30)
        b0=barp(.183);bu=un(np.cross(LF,GDIR));lathe('steer',b0-GDIR*.0055,GDIR,[(0,.0112),(0,.0150),(.011,.0150),(.011,.0112)],'black',20,30);L_=lambda x,o,u=0.:barp(x)+LF*o+bu*u
        def body(P):d=limb(P,n8(L_(.183,.012)),n8(L_(.176,.030)),[0,1],[.0085,.0090]);d=smin(d,limb(P,n8(L_(.186,.0300)),n8(L_(.118,.0270)),[0,.3,.85,1],[.0098,.0092,.0078,.0062]),.008);return smin(d,cyl(P,L_(.171,.0400),bu,.0080,.0085,.002),.006)
        sdf('steer',body,L_(.15,.02)-.055,L_(.15,.02)+.055,.0014,500,'black');lathe('steer',L_(.171,.0400)+bu*.0083,bu,[(0,.0052),(.0010,.0046),(.0010,0)],'copper',10)
        q=crv([L_(.171,.0400),L_(.186,.0520),L_(.212,.0600),L_(.245,.0610),L_(.272,.0605),L_(.292,.0660),L_(.299,.0705)],3);sweep('steer',q,np.interp(np.arange(len(q))/(len(q)-1),[0,.3,.85,1],[.0050,.0043,.0042,.0040]),'alud',9,True,up=bu,flat=1.5);bq=q[-1];lathe('steer',bq,un(q[-1]-q[-2]),[(-.0066,0),(-.0050,.0048),(0,.0070),(.0050,.0048),(.0066,0)],'alud',10,80)
        h=ax(T_H1+.006,.0205,.0085);sweep('steer',crv([L_(.121,.0270),L_(.098,.0330),A(.062,BC[1]+.012,BC[2]+.062),A(.028,BC[1]-.030,BC[2]+.052),h+PF*.012+A(.002,-.004,0),h-PF*.006],4),.0025,'hose',5,False)
        if s<0:
            for j in range(n0,len(PARTS)):p,P,F,M,N,a=PARTS[j];PARTS[j]=(p,P*A(-1,1,1),F[:,::-1],M,N*A(-1,1,1),a)
    # shifter on the right, bell on the left, front light under the stem
    s0=barp(-.150);sdf('steer',lambda P:smin(ell(P,s0+LF*.020-A(0,.010,0),(.0210,.0115,.0170)),limb(P,n8(s0),n8(s0+LF*.012),[0,1],[.0140,.0110],flat=(n8(X_),1.5)),.008),s0-.05,s0+.05,.0014,360,'black');sweep('steer',crv([s0+LF*.016-A(.004,.018,0),s0+LF*.004-A(.014,.026,.004),s0-LF*.012-A(.024,.027,.004)],4),[.0040]*8+[.0052],'alud',8,True,up=A(0,1,0),flat=.55)
    h=ax(T_H1+.006,.0205,-.0020);sweep('steer',crv([s0+LF*.024+A(.018,-.010,0),s0+LF*.034+A(.040,-.012,.006),A(-.066,BC[1]-.004,BC[2]+.050),A(-.026,BC[1]-.042,BC[2]+.044),h+PF*.010,h-PF*.006],5),.0023,'hose',5,False)
    b0=barp(.108);bu=un(A(.10,1,-.10));lathe('steer',b0-X_*.004,X_,[(0,.0110),(0,.0145),(.008,.0145),(.008,.0110)],'satin',18,30);lathe('steer',b0+bu*.0125,bu,[(0,.0060,'satin'),(.006,.0060,'satin'),(.0060,.0190),(.0075,.0215),(.0100,.0212),(.0160,.0185),(.0205,.0125),(.0222,.0060),(.0226,.0030),(.0246,.0026),(.0252,0)],'brass',26,42);sweep('steer',crv([b0+bu*.010+A(.010,0,.004),b0+bu*.013+A(.022,0,.012),b0+bu*.020+A(.026,0,.016)],4),.0022,'satin',6);lathe('steer',b0+bu*.020+A(.0225,0,.0135),bu,[(-.004,0),(-.003,.0026),(0,.0040),(.003,.0026),(.004,0)],'brass',8,80)
    lo=BC+A(0,-.040,.030);fz=un(A(0,-.05,1));lathe('steer',lo-fz*.030,fz,[(0,0),(0,.0110),(.003,.0135),(.030,.0150),(.034,.0190),(.052,.0200),(.055,.0190),(.055,.0178,'lamp'),(.049,.0165,'lamp'),(.048,.0090,'lens'),(.050,.0045,'lens'),(.0505,0)],'black',26,34);lathe('steer',lo+fz*.012,fz,[(0,.0196),(.004,.0203),(.006,.0203),(.010,.0204)],'copper',26,40);cbox('steer',lo+A(0,.0250,-.012),[X_,A(0,1,0),A(0,0,1)],(.0060,.0130,.0070),.002,'satin')
    # ---- wheels, stand
    wheel('wheelF',FA,True);wheel('wheelR',RA,False);sj=BB+A(.024,-.022,-.050);sd=un(A(.060,.018,-.300));sl=.258;cbox('frame',BB+A(.002,-.0125,-.052),np.eye(3),(.0240,.0055,.0150),.002,'satin');lathe('stand',sj-X_*.012,X_,[(0,0),(0,.0095),(.022,.0095),(.024,.0080),(.024,0)],'satin',14,30)
    q=crv([sj,sj+A(.016,-.004,-.022),sj+sd*.070+A(.010,-.004,0),sj+sd*.180+A(.004,0,0),sj+sd*(sl-.02),sj+sd*sl],4);sweep('stand',q,.0066,'alud',10,True);sweep('stand',[sj+sd*(sl-.045),sj+sd*(sl-.040),sj+sd*(sl-.002),sj+sd*(sl+.004)],[.0072,.0084,.0092,.0070],'hose',10)
    # folded leg -> leg down: smallest turn that brings it out to the side; `lean` = degrees the bicycle then tips to its left (turn the frame about +z by -lean)
    want=un(A(.40,-.90,.08));axs=un(np.cross(sd,want));deg=math.degrees(math.acos(float(sd@want)));q=np.concatenate([q[1] for q in PARTS if q[0]=='stand']);q=(q-sj)@turn(axs,deg).T+sj;lean=math.degrees(np.arctan2(q[:,1],q[:,0]).min())      # the foot just touches the ground
    tally();G=('frame','steer','chain');bake({k:G for k in('frame','steer')}|{'chain':('chain','frame'),'stand':('stand','frame')});pl,pr=BB+A(PX,0,CL),BB+A(-PX,0,-CL);g=barp(GX);bk=barp(.248)+LF*.0610
    m=lambda v:A(-v[0],v[1],v[2]);r5=lambda v:[round(float(x),5) for x in v]
    write('bike',[('frame',None,A(0,0,0)),('steer','frame',ax((T_H0+T_H1)/2)),('wheelF','steer',FA),('wheelR','frame',RA),('crank','frame',BB),('pedalL','crank',pl),('pedalR','crank',pr),('stand','frame',sj)],['frame','steer','wheelF','wheelR','crank','pedalL','pedalR','stand','chain'],dict(frame='frame',steer='steer',wheelF='wheelF',wheelR='wheelR',crank='crank',pedalL='pedalL',pedalR='pedalR',stand='stand',chain='frame'),
      dict(steerAxis=r5(AX),wheelRadius=R,wheelbase=WB,crankLength=CL,gearRatio=round(40/18,4),standDown=dict(axis=r5(axs),deg=round(deg,2),lean=round(lean,2)),
        points=dict(saddle=r5(sp+A(0,.003,-.055)),gripL=r5(g),gripR=r5(m(g)),gripDirL=r5(GDIR),gripDirR=r5(m(GDIR)),brakeL=r5(bk),brakeR=r5(m(bk)),pedalTopL=r5(pl+A(0,.0085,0)),pedalTopR=r5(pr+A(0,.0085,0))),pointParent=dict(saddle='frame',gripL='steer',gripR='steer',gripDirL='steer',gripDirR='steer',brakeL='steer',brakeR='steer',pedalTopL='pedalL',pedalTopR='pedalR'),gripDir=r5(GDIR),gripRadius=.016))
# ================================================================== SKATEBOARD
WR=.0265;DB=WR+.053;TH=.0112;DY=DB+TH;HW=.1016;S1,S0_=.4055,-.3997;TZ=.1810                 # wheel radius, bottom and top of the deck, half width, ends measured along the deck, truck positions
def bend(s):
    """middle line of the deck: length -> z, height, slope"""
    q=np.linspace(-.42,.42,1681);th=np.sign(q)*np.radians(np.where(q>0,20.5,21.5))*sst(.222,.300,np.abs(q));z=np.cumsum(np.cos(th))*(q[1]-q[0]);y=np.cumsum(np.sin(th))*(q[1]-q[0]);z-=np.interp(0,q,z);y-=np.interp(0,q,y);return np.interp(s,q,z),np.interp(s,q,y),np.interp(s,q,th)
def deck(p,h):
    """(across, along) of the flat blank and height over the bottom -> point"""
    x,s=p[:,0],p[:,1];z,y,t=bend(s);k=.0088*np.abs(x/HW)**2.3*(1-.55*sst(.27,.40,np.abs(s)));h=h+k;return np.stack([x,DB+y+h*np.cos(t),z-h*np.sin(t)],1)
def deckn(p,sg):
    e=1e-4;a=deck(p+A(e,0),0)-deck(p-A(e,0),0);b=deck(p+A(0,e),0)-deck(p-A(0,e),0);n=np.cross(b,a);return sg*n/np.linalg.norm(n,axis=1,keepdims=True)
def blank(d=0.,n=33):
    """outline of the deck, d inside the edge"""
    o=[]
    for e,sg,ex in((S1,1,2.25),(-S0_,-1,2.45)):
        L=e-.262;a=np.linspace(0,math.pi,n)[:: 1];c,s=np.cos(a),np.sin(a);o+=[(sg*np.sign(u)*abs(u)**(2/ex)*(HW-d),sg*(.262+abs(v)**(2/ex)*(L-d))) for u,v in zip(c,s)]
        o+=[(-sg*(HW-d),sg*.262-sg*.524*t) for t in (.022,.045,.068,.092,.12,.2,.35,.5,.65,.8,.88,.908,.932,.955,.978)]
    return np.array(o)
def fine(l,h=.013):
    """long straight edges get points, so that they follow the bent wood"""
    o=[]
    for a,b in zip(l,np.roll(l,-1,0)):k=max(1,int(math.ceil(np.linalg.norm(b-a)/h)));o+=[a+(b-a)*i/k for i in range(k)]
    return np.array(o)
def board():
    PARTS.clear();O=blank();n=len(O);T=np.roll(O,-1,0)-np.roll(O,1,0);Nn=np.stack([T[:,1],-T[:,0]],1);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)
    if ((O*Nn).sum(1)).sum()<0:Nn=-Nn
    ins=lambda d:O-Nn*d
    # edge: seven plies between two rounded corners
    ply=['maple','plyp','maple2','maple','plyo','maple2','maple'];lv=[(.0018,0.),(.0005,.0006)]+[(0.,.0016+(TH-.0032)*k/7) for k in range(8)]+[(.0005,TH-.0006),(.0018,TH)];P=[deck(ins(d),np.full(n,h)) for d,h in lv];u3=lambda v:(v.T/np.linalg.norm(v,axis=1)).T
    side=u3(deck(O+Nn*.001,TH/2)-deck(O-Nn*.001,TH/2));up=deckn(O,1)
    for k in range(len(lv)-1):
        m=ply[min(max(k-2,0),6)] if 2<=k<=8 else ('gbase' if k==0 else 'maple' if k==1 else 'maple2' if k==9 else 'maple');w=[]
        for j in(k,k+1):f=[-1,-.55,0,0,0,0,0,0,0,0,.55,1][j];w.append(u3(side*(1-abs(f))+up*f+1e-9))
        Q=np.concatenate([P[k],P[k+1]]);F=grid(2,n);x=Q[F];s=np.einsum('ij,ij->i',np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),np.concatenate(w)[F].mean(1)).sum();put('deck',Q,F if s>0 else F[:,::-1],m,np.concatenate(w))
    g=np.array([(x+(.007 if j%2 else 0),s) for j,s in enumerate(np.arange(-.39,.395,.0168)) for x in np.arange(-.098,.0981,.0178)]);inside=lambda p,d:pip(p,[ins(d)])
    # top: grip tape with a slanted cut over the front bolts, a thin wooden line
    cutl=[fine(np.array([(-.12,.246),(.12,.306),(.12,.3090),(-.12,.2490)]))];Et=ins(.0018);ex=g[inside(g,.006)];Pt,F=cdt([Et]+cutl,ex);c=Pt[F].mean(1);k=pip(c,[Et]);F,c=F[k],c[k];M=np.where(pip(c,cutl),'maple','tape').astype(object);r=np.random.default_rng(5);nn=deckn(Pt,1);tp=deck(Pt,np.full(len(Pt),TH));x=tp[F];s=np.einsum('ij,ij->i',np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),nn[F].mean(1)).sum()
    wear=1-.10*np.exp(-((np.abs(Pt[:,1])-.30)/.06)**2)+r.uniform(-.015,.015,len(Pt));put('deck',tp,F if s>0 else F[:,::-1],M,nn,wear)
    # bottom: the arches of the old gate, a sun behind them, and their reflection in the pond as broken stripes (plain shapes, u = across, v = towards the nose)
    def rect(x0,x1,y0,y1):return np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    def arch(x,w,y0,h,n=14):a=np.linspace(0,math.pi,n);return np.array([(x+w,y0)]+[(x+w*math.cos(t),y0+h-w+w*math.sin(t)) for t in a]+[(x-w,y0)])
    y0=-.098;L=[]                                                                         # list of (loop, material), later ones lie on top
    for k,rr in enumerate((.170,.152,.134)):L.append((circ(rr,72,(0,.140)),('gmid','gbase','gmid')[k]))
    L+=[(circ(.112,64,(0,.140)),'gwarm')]
    body=[rect(-.0860,.0860,y0,y0+.122),rect(-.0930,.0930,y0+.122,y0+.131),rect(-.0560,.0560,y0+.131,y0+.158),rect(-.0620,.0620,y0+.158,y0+.165),rect(-.0480,.0480,y0+.165,y0+.171),np.array([(.0360*math.cos(t),y0+.171+.0170*math.sin(t)) for t in np.linspace(0,math.pi,25)]),rect(-.0960,.0960,y0-.007,y0)]
    L+=[(b,'gcream') for b in body];dark=[arch(0,.0270,y0,.0980),arch(-.0610,.0125,y0,.0600),arch(.0610,.0125,y0,.0600)];L+=[(d,'gdeep') for d in dark];L.append((arch(0,.0205,y0,.0890),'gwarm'));L.append((arch(0,.0140,y0,.0800),'gdeep'))
    for s in(1,-1):
        for x in(.0338,.0428,.0800):L+=[(rect(s*x-.0023,s*x+.0023,y0+.006,y0+.108),'glil'),(rect(s*x-.0036,s*x+.0036,y0+.108,y0+.1115),'gmid'),(rect(s*x-.0036,s*x+.0036,y0+.0025,y0+.006),'gmid')]
        L.append((circ(.0052,16,(s*.0610,y0+.0840)),'gwarm'))
    L.append((rect(-.0860,.0860,y0+.1135,y0+.1165),'glil'));L.append((circ(.0070,20,(0,y0+.1450)),'gwarm'))
    yr=y0-.0150;sc_=1.18                                                                     # the pond
    for k in range(13):
        a=yr-.0205*k;b=a-.0205*(.70-.034*k);u=lambda q:(y0+(yr-q)/sc_);mid=u((a+b)/2)-y0;w=.0860 if mid<.122 else .0560 if mid<.158 else .030 if mid<.186 else 0;j=.0035*math.sin(k*2.1)
        if w:
            L.append((rect(-w+j,w+j,b,a),'glil' if k%2 else 'gmid'))
            if mid<.095:q=.0270 if mid<.071 else math.sqrt(max(.0270**2-(mid-.071)**2,1e-6));L.append((rect(-q-j,q-j,b,a),'gwarm'))
            if mid<.057:[L.append((rect(e*.061-.0125+j,e*.061+.0125+j,b,a),'gdeep')) for e in(1,-1)]
        else:q=math.sqrt(max(.075**2-((mid-.262)*1.)**2,0));L.append((rect(-max(q,.02)+j,max(q,.02)+j,b,a),'gwarm'))
    Eb=ins(.0018);Pb,F=cdt([Eb]+[fine(l,.028) for l,_ in L],g[inside(g,.006)]);c=Pb[F].mean(1);k=pip(c,[Eb]);F,c=F[k],c[k];M=np.full(len(F),'gbase',object)
    for l,m in L:M[pip(c,[l])]=m
    nn=deckn(Pb,-1);tp=deck(Pb,np.zeros(len(Pb)));x=tp[F];s=np.einsum('ij,ij->i',np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),nn[F].mean(1)).sum();put('deck',tp,F if s>0 else F[:,::-1],M,nn);print('   deck',sum(len(p[2]) for p in PARTS))
    # ---- trucks: z local points outwards; the kingpins look at each other
    U=A(0,1,0)
    for e,nm in((1,'truckF'),(-1,'truckR')):
        o=A(0,DB,e*TZ);Z=A(0,0,e);p=lambda x,y,z:o+A(x,y,0)+Z*z
        for x in(-.0206,.0206):
            for z in(-.0270,.0270):lathe('deck',A(x,DY-.0004+.0088*abs(x/HW)**2.3,e*TZ+z),U,[(0,.0046),(.0008,.0044),(.0010,.0036),(.0010,.0017,'satin'),(-.0005,.0015,'satin'),(-.0005,0)],'copper' if (x>0 and z*e>0) else 'dsteel',10,35);lathe('deck',p(x,-.0060,z),-U,[(0,.0052),(.0040,.0052),(.0048,.0042),(.0048,.0024),(.0105,.0024),(.0105,0)],'steel',6,35)
        kd=un(A(0,-.79,0)-Z*.61);k0=p(0,-.0065,-.001);ring=k0+kd*.0235;pc=p(0,-.0145,.0245);pd=un(p(0,WR-DB+.006,.002)-pc)
        def base(P):q=P-n8(o);x,y,z=np.abs(q[:,0]),q[:,1],q[:,2]*e;d=bx(P,p(0,-.0030,0),np.eye(3),(.0275,.0030,.0410),.0022);d=smin(d,cyl(P,k0-kd*.002,kd,.0150,.0060,.0012),.004);d=smin(d,cyl(P,pc-pd*.0065,pd,.0112,.0065,.0012),.004);return smax(d,y+.0002,.0004)
        sdf('deck',base,o-A(.035,.03,.05),o+A(.035,.004,.05),.0011,840,'alud');lathe('deck',pc,pd,[(-.001,.0088),(.0016,.0088),(.0030,.0074),(.0030,.0040)],'hose',14,30)
        sweep('deck',[k0,k0+kd*.0465],.0047,'steel',10);lathe('deck',k0+kd*.0385,kd,[(0,.0078),(.0050,.0078),(.0062,.0066),(.0062,.0046)],'copper',6,30);lathe('deck',k0+kd*.0365,kd,[(0,.0120),(.0016,.0120),(.0016,.005)],'steel',18,30);lathe('deck',k0+kd*.0050,kd,[(0,.005),(0,.0128),(.0014,.0128),(.0014,.005)],'steel',18,30)
        lathe('deck',k0+kd*.0064,kd,[(0,.0110),(.0015,.0125),(.0105,.0125),(.0120,.0112),(.0120,.004)],'bush',20,40);lathe('deck',k0+kd*.0275,kd,[(0,.004),(0,.0108),(.0014,.0120),(.0070,.0100),(.0090,.0085),(.0090,.004)],'bush',20,40)
        axl=p(0,WR-DB,0)
        def hang(P):
            a=P.copy();a[:,0]=np.abs(a[:,0]);d=cyl(P,axl,X_,.0086,.0655,.0008);web=lambda q,ra,rb:limb(a,n8(q),n8(axl+A(.0470,.0006,0)),[0,1],[ra,rb]);c=cyl(P,ring,kd,.0172,.0054,.0014)      # tube of the axle, wings from it to the seat of the bushings
            d=smin(d,web(ring+Z*.0125+A(.0085,.0010,0),.0050,.0058),.0045);d=smin(d,web(axl+U*.0060+Z*.0010,.0088,.0062),.0045);b=limb(P,n8(ring+Z*.010),n8(axl+U*.004),[0,1],[.0078,.0092],flat=(n8(X_),.55));d=smin(d,smin(c,b,.0045),.0050);d=smin(d,limb(P,n8(axl+Z*.002+U*.007),n8(pc+pd*.001),[0,.55,1],[.0105,.0084,.0062]),.006)
            d=smax(d,-cyl(P,ring-kd*.0074,kd,.0128,.0040,.0008),.0008);return smax(d,-cyl(P,ring,kd,.0052,.03,.0008),.0008)
        sdf(nm,hang,axl-A(.075,.02,.035),axl+A(.075,.055,.045),.0010,1480,'alu')
        for s in(1,-1):lathe(nm,axl+A(s*.0655,0,0),A(s,0,0),[(0,.0040),(.0385,.0040),(.0385,0)],'steel',8,40);lathe(nm,axl+A(s*.0985,0,0),A(s,0,0),[(0,.0030),(0,.0076),(.0050,.0076),(.0062,.0062),(.0062,.0040)],'dsteel',6,30);lathe(nm,axl+A(s*.0662,0,0),A(s,0,0),[(0,.0070),(.0010,.0070),(.0010,.004)],'steel',12,30)
        for s,w in((1,'L'),(-1,'R')):
            part='wheel'+('F' if e>0 else 'R')+w;c=axl+A(s*.0830,0,0);hw=.0160;half=[(-hw+.0030,.0115,'core'),(-hw+.0012,.0125,'core'),(-hw+.0008,.0150),(-hw,.0170),(-hw,.0192),(-hw+.0010,.0215),(-hw+.0035,.0243),(-hw+.0072,.0261),(-hw+.0100,.0265)];pr=half+[(-t,r) for t,r,*_ in half[::-1]];m=len(pr);pr=[(t,r,('core' if min(i,m-2-i)<2 else 'ure')) for i,(t,r,*_) in enumerate([(q[0],q[1]) for q in pr])]
            lathe(part,c,A(s,0,0),pr,'ure',32,44,mf=lambda S_,g:('gmid' if (g*3)%1<.55 else None) if S_==m-6 else ('gwarm' if (g*3)%1>.62 and (g*3)%1<.95 else None) if S_==m-5 else None)
            for t in(1,-1):lathe(part,c+A(t*.0095,0,0),A(t,0,0),[(0,.0112,'steel'),(.0028,.0112,'steel'),(.0028,.0094,'shield'),(.0024,.0092,'shield'),(.0024,.0062,'steel'),(.0032,.0060,'steel'),(.0032,.0040)],'steel',18,30)
    bake({'deck':('deck','truckF','truckR'),'truckF':('deck','truckF'),'truckR':('deck','truckR')});r5=lambda v:[round(float(x),5) for x in v];tz=lambda s:deck(np.array([[0.,s]]),TH)[0];ay=.0525
    write('board',[('deck',None,A(0,DY,0)),('truckF','deck',A(0,ay,TZ)),('truckR','deck',A(0,ay,-TZ))]+[(f'wheel{a}{b}','truck'+a,A(s*.0830,WR,e*TZ)) for a,e in(('F',1),('R',-1)) for b,s in(('L',1),('R',-1))],['deck','truckF','truckR','wheelFL','wheelFR','wheelRL','wheelRR'],{k:k for k in('deck','truckF','truckR','wheelFL','wheelFR','wheelRL','wheelRR')},
      dict(wheelRadius=WR,truckAxle=TZ,length=.8052,width=.2032,points=dict(noseTop=r5(tz(S1-.012)),tailTop=r5(tz(S0_+.012)),boltsF=r5(tz(TZ)),boltsR=r5(tz(-TZ))),ground=0))
# ================================================================== pictures of the written files
def load(name):
    O=f'{DIR}/{name}';d=json.load(open(O+'.json'));b=open(O+'.bin','rb').read();assert len(b)==d['bytes'];Q=[]
    for p in d['parts']:
        g=lambda k,t,w:np.frombuffer(b,t,p['nv']*w,p[k]).reshape(-1,w);Q.append((p['part'],g('pos','<f4',3).astype(float),g('nor','<f4',3).astype(float),g('col','u1',4)/255.,g('sid','u1',4).astype(int),g('swt','u1',4)/255.,np.frombuffer(b,'<u4',p['ni'],p['idx']).reshape(-1,3).astype(int),g('met','u1',1)[:,0]/255.))
    return d,Q
def turn(a,d):a=un(a);t=rad(d);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def posed(d,Q,po):
    G=[]
    for j in d['joints']:
        M=np.eye(3)
        for a,g in po.get(j['name'],[]):M=M@turn(a,g)
        p=np.array(j['p']);k=j['parent']
        if k<0:G.append((M,p+np.array(po.get('move',(0,0,0)),float)))
        else:q,o=G[k];G.append((q@M,o+q@(p-np.array(d['joints'][k]['p']))))
    R9=np.array([g[0] for g in G]);t=np.array([g[1]-g[0]@np.array(j['p']) for g,j in zip(G,d['joints'])]);O=[]
    for part,P,N,c,ix,w,F,m in Q:M=np.einsum('nk,nkij->nij',w,R9[ix]);O.append((part,np.einsum('nij,nj->ni',M,P)+np.einsum('nk,nkj->nj',w,t[ix]),np.einsum('nij,nj->ni',M,N),c,F,m))
    return O
def poses(d,name):
    X=A(1,0,0);Z=A(0,0,1)
    if name=='bike':
        a=A(*d['steerAxis']);s=d['standDown'];return dict(rest={},ride=dict(steer=[(a,14)],crank=[(X,50)],pedalL=[(X,-50)],pedalR=[(X,-50)],wheelF=[(X,33)],wheelR=[(X,71)]),park=dict(frame=[(Z,-s['lean'])],stand=[(s['axis'],s['deg'])],steer=[(a,22)]))
    return dict(rest={},lean=dict(deck=[(Z,-11)],truckF=[(Z,11)],truckR=[(Z,11)],wheelFL=[(X,40)]),flip=dict(deck=[(Z,180)]),kick=dict(deck=[(X,-28)]))
# sheet -> pictures: file, pose, direction the camera looks from (degrees from +z towards +x), elevation, target, distance, half height of the view, size
SH=dict(bike_side=[('bike','rest',-90,8,(0,.52,0),4.2,.62,(1240,820))],bike_game=[('bike','ride',a,16,(0,.55,0),3.6,.72,(620,620)) for a in(205,150,-60,35)],bike_drive=[('bike','rest',-90,6,(-.05,.31,-.32),1.6,.25,(1000,640)),('bike','rest',-130,14,(-.05,.27,-.42),1.4,.20,(800,640))],bike_front=[('bike','rest',28,14,(0,.86,.33),1.5,.24,(900,640)),('bike','rest',-150,25,(0,.92,.28),1.4,.24,(900,640))],
  bike_head=[('bike','rest',a,e,(0,.77,.32),1.0,.13,(640,640)) for a,e in((-90,8),(-20,12),(60,30))],bike_wheel=[('bike','rest',55,6,(0,.33,.50),1.7,.27,(700,640)),('bike','rest',8,4,(0,.45,.55),1.7,.33,(520,640)),('bike','rest',125,12,(0,.33,-.40),1.5,.24,(760,640))],bike_mid=[('bike','rest',-60,10,(0,.52,0),1.9,.27,(760,640)),('bike','rest',150,22,(0,.90,-.27),1.4,.20,(620,640)),('bike','rest',70,-4,(.05,.28,-.12),1.4,.20,(760,640))],bike_park=[('bike','park',60,10,(0,.5,0),4.0,.66,(900,700)),('bike','park',5,8,(0,.5,0),4.0,.66,(620,700))],
  board_game=[('board','rest',150,18,(0,.06,0),3.0,.30,(800,460)),('board','lean',30,20,(0,.06,0),3.0,.30,(800,460))],board_top=[('board','rest',40,32,(0,.07,0),1.8,.30,(1000,620)),('board','rest',90,3,(0,.07,0),1.8,.22,(1100,420))],board_under=[('board','flip',90,62,(0,.11,0),1.8,.24,(1240,620)),('board','flip',35,30,(0,.11,.1),1.5,.22,(800,620))],board_truck=[('board','flip',-120,32,(0,.12,.19),.9,.085,(800,640)),('board','rest',62,3,(.05,.055,.2),.9,.075,(860,640)),('board','kick',90,6,(0,.13,.0),1.8,.27,(900,640))])
def test(names):
    sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=90
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices();[setattr(d,'use',d.type=='METAL') for d in pr.devices];sc.cycles.device='GPU'
    except Exception as e:print('no gpu',e)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND');bg.inputs[1].default_value=.85;tc=nt.nodes.new('ShaderNodeTexCoord');sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tc.outputs['Generated'],sx.inputs[0]);mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;nt.links.new(sx.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);el=cr.color_ramp.elements;el[0].position=.46;el[0].color=(.20,.19,.17,1);el[1].position=1.;el[1].color=(.22,.42,.85,1);e=cr.color_ramp.elements.new(.505);e.color=(.80,.88,.98,1)
    su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.4;su.data.angle=.02;su.data.color=(1,.95,.86);bpy.context.collection.objects.link(su);su.rotation_euler=(rad(48),0,rad(-38))
    mt=bpy.data.materials.new('v');mt.use_nodes=True;nt=mt.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    for nm_,so,ks in(('col','Color',('Base Color',)),('col','Alpha',('Roughness',)),('met','Fac',('Metallic',))):at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name=nm_;[nt.links.new(at.outputs[so],bs.inputs[k]) for k in ks]
    gm=bpy.data.materials.new('g');gm.use_nodes=True;b_=next(n for n in gm.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b_.inputs['Base Color'].default_value=(.30,.29,.275,1);b_.inputs['Roughness'].default_value=.95;cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.clip_start=.01;bpy.context.collection.objects.link(cam);sc.camera=cam;D={}
    me=bpy.data.meshes.new('g');me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);me.materials.append(gm);bpy.context.collection.objects.link(bpy.data.objects.new('g',me))
    for nm in names:
        im=[]
        for i,(fl,po,az,elv,tg,di,hh,sz) in enumerate(SH[nm]):
            D.setdefault(fl,load(fl));d,Q=D[fl];O=posed(d,Q,poses(d,fl)[po]);lo=min(p[1][:,1].min() for p in O);ob=[]
            for part,P,N,c,F,m in O:
                P=P-A(0,lo if fl=='board' else 0,0);me=bpy.data.meshes.new('m');me.from_pydata(np.stack([P[:,0],-P[:,2],P[:,1]],1).tolist(),[],F.tolist());a_=me.color_attributes.new('col','FLOAT_COLOR','POINT');a_.data.foreach_set('color',c.astype('f4').ravel());a_=me.attributes.new('met','FLOAT','POINT');a_.data.foreach_set('value',m.astype('f4'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);me.normals_split_custom_set_from_vertices(np.stack([N[:,0],-N[:,2],N[:,1]],1).tolist());me.materials.append(mt);o=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(o);ob.append(o)
            a,e=rad(az),rad(elv);T=Vector((tg[0],-tg[2],tg[1]));C_=T+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*di;C_.z=max(C_.z,.03);cam.location=C_;cam.rotation_euler=(T-C_).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.angle=2*math.atan(hh/di);sc.render.resolution_x,sc.render.resolution_y=sz;f=f'{ROOT}/out/_gear_{nm}_{i}.jpg';sc.render.filepath=f;bpy.ops.render.render(write_still=True);im.append(f);[bpy.data.objects.remove(o) for o in ob]
        os.system('magick '+' '.join(im)+f' +append -quality 88 {ROOT}/out/gear_{nm}.jpg');[os.remove(f) for f in im];print('SHEET',nm,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    av=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if av and av[0]=='test':test(av[1:] or list(SH))
    else:
        if not av or 'bike' in av:bike()
        if not av or 'board' in av:board()
