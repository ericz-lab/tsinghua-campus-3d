"""Sculpting kit for the campus statues and stone carvings (sc_<name>.py).   from sckit import *
IDEA  1 field: a signed distance function f(P) (P float32 n x 3, metres, negative inside) built from ell/limb/rbox/chain + smin/smax   2 M=sculpt(f,lo,hi,h): dense mesh (h 3-6 mm; draft 10-12 mm)
      3 carve on the dense mesh like with a brush: M.stroke / M.disp / M.smooth / M.blobs    4 M.paint(...) colour + weathering   5 save('name',[parts]) reduces, moves the fine normals and cavities onto the light mesh, writes data/sculpt/<name>.npz
a_monuments.py loads the npz (ASSETS[name]); nothing is computed again at bake time.  FRONT = -y, z up, ground z=0, figure's own left = +x.
Run: blender -b -P blender/sc_<name>.py [-- draft]     look: blender -b -P blender/scview.py -- name out/sc_name.jpg --az 0,40,90,180 [--dist 4 --lens 60 --look x,y,z] (see there)"""
import sys,os,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,openvdb
from concurrent.futures import ThreadPoolExecutor
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import kit
from kit import B,arch,rect
ROOT=kit.ROOT;DIR=ROOT+'/data/sculpt/';os.makedirs(DIR,exist_ok=True)
DRAFT='draft' in sys.argv;EX=ThreadPoolExecutor(int(os.environ.get('SC_THREADS',4)));t0=time.time();rad=math.radians
A=lambda *a:np.array(a,np.float32)
def unit(v):v=np.asarray(v,float);return v/max(np.linalg.norm(v),1e-12)
def ln(a):return np.sqrt(np.einsum('ij,ij->i',a,a))
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def lin(h):h=h.lstrip('#');return np.array([(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4))])
def Rx(a):c,s=math.cos(rad(a)),math.sin(rad(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]],np.float32)
def Ry(a):c,s=math.cos(rad(a)),math.sin(rad(a));return np.array([[c,0,s],[0,1,0],[-s,0,c]],np.float32)
def Rz(a):c,s=math.cos(rad(a)),math.sin(rad(a));return np.array([[c,-s,0],[s,c,0],[0,0,1]],np.float32)
# ------------------------------------------------------------------ field primitives. R: 3x3 matrix whose columns are the local axes in world space
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def un(D,k=.03):
    r=D[0]
    for d in D[1:]:r=smin(r,d,k)
    return r
def ell(P,c,r,R=None):
    q=P-A(*c);q=q@np.asarray(R,np.float32) if R is not None else q;r=A(*r);k0=ln(q/r);return k0*(k0-1)/np.maximum(ln(q/(r*r)),1e-6)
def limb(P,a,b,rs=(.05,.05),hs=None,flat=None):
    """tapered capsule a->b, radii rs at hs (0..1, default even); flat=((dir),scale>1 squeezes along dir)"""
    a,b=A(*a),A(*b);d=b-a;h=np.clip((P-a)@d/max(float(d@d),1e-9),0,1);q=P-a-h[:,None]*d
    if flat is not None:f=A(*unit(flat[0]));q=q+((q@f)*(flat[1]-1))[:,None]*f
    return ln(q)-np.interp(h,np.linspace(0,1,len(rs)) if hs is None else hs,rs).astype(np.float32)
def chain(P,pts,rs,k=.02,flat=None):
    """bent tube through pts with radius rs at every point"""
    return un([limb(P,a,c,(r,s),flat=flat) for a,c,r,s in zip(pts,pts[1:],rs,rs[1:])],k)
def rbox(P,c,h,r=.01,R=None):
    q=P-A(*c);q=q@np.asarray(R,np.float32) if R is not None else q;q=np.abs(q)-(A(*h)-r);return ln(np.maximum(q,0))+np.minimum(q.max(1),0)-r
def torus(P,c,R0,r,ax=1):
    q=P-A(*c);i=[k for k in range(3) if k!=ax];return np.hypot(np.hypot(q[:,i[0]],q[:,i[1]])-R0,q[:,ax])-r
def plane(P,p,n):
    """>0 on the side n points to"""
    return (P-A(*p))@A(*unit(n))
def poly2(u,v,pl):
    """signed distance to a closed polygon in 2D, negative inside"""
    d=np.full(len(u),1e9,np.float32);s=np.ones(len(u),np.float32);n=len(pl)
    for i in range(n):
        ax,ay=pl[i];bx,by=pl[(i+1)%n];ex,ey=bx-ax,by-ay;wx,wy=u-ax,v-ay;t=np.clip((wx*ex+wy*ey)/max(ex*ex+ey*ey,1e-9),0,1);d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2);c1,c2,c3=v>=ay,v<by,ex*wy>ey*wx;s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return np.sqrt(d)*s
def extr(d2,w,h,k=.005):
    """2D distance d2 extruded: |w|<=h"""
    return smax(d2,np.abs(w)-h,k)
def lathe(P,prof,c=(0,0),k=0):
    """solid of revolution about z; prof closed polygon [(r,z)..] with r>=0"""
    return poly2(np.hypot(P[:,0]-c[0],P[:,1]-c[1]),P[:,2],prof)
def balls(P,C,r,k=0,shape=None):
    """many balls, fast (only those near the points are looked at). r one radius or one each; shape(dist,r)->extra displacement (snail curls ...)"""
    C=np.asarray(C,np.float32);r=np.broadcast_to(np.asarray(r,np.float32),len(C));lo,hi=P.min(0)-.03,P.max(0)+.03;m=((C+r[:,None]*1.6>lo)&(C-r[:,None]*1.6<hi)).all(1);o=np.full(len(P),9.,np.float32)
    if not m.any():
        q=np.maximum(np.maximum(C.min(0)-r.max()-P,P-C.max(0)-r.max()),0);return np.maximum(ln(q),.03)
    for c,s in zip(C[m],r[m]):
        d=ln(P-c)-s
        if shape:d=d+shape(d+s,s)
        o=smin(o,d,k) if k else np.minimum(o,d)
    return o
def far(P,c,R):
    """True when this packet of points is farther than R from c: skip costly parts:  if not far(P,(0,0,1.2),.3): d=smin(d,...)"""
    lo,hi=P.min(0),P.max(0);q=np.maximum(np.maximum(lo-A(*c),A(*c)-hi),0);return float(q@q)>R*R
class Noise:
    """smooth noise about -1..1, wave length wl (one number or one per axis)"""
    def __init__(s,seed,wl,n=10):r=np.random.default_rng(seed);d=r.normal(size=(n,3));d/=np.linalg.norm(d,axis=1)[:,None];wl=np.broadcast_to(np.array(wl,float),3);s.k=(d*2*math.pi/wl*r.uniform(.7,1.5,(n,1))).astype(np.float32);s.p=r.uniform(0,6.28,n).astype(np.float32);s.n=n
    def __call__(s,P):return np.sin(np.asarray(P,np.float32)@s.k.T+s.p).sum(1)/math.sqrt(s.n/2)
def spline(pts,n=40,closed=False):
    """Catmull-Rom, n samples evenly by length"""
    p=np.array(pts,float);q=np.concatenate([p[-1:],p,p[:2]]) if closed else np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]);o=[]
    for i in range(len(q)-3):
        a,b,c,d=q[i:i+4]
        for t in np.linspace(0,1,12,endpoint=False):o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[0] if closed else p[-1]);o=np.array(o);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];s=np.linspace(0,l[-1],n);return np.stack([np.interp(s,l,o[:,k]) for k in range(o.shape[1])],1)
# ------------------------------------------------------------------ dense mesh
def _edges(F):e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);k=np.unique(e[:,0].astype(np.int64)<<32|e[:,1]);return np.stack([k>>32,k&0xffffffff],1)
def _normals(P,F):
    x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);N=np.stack([sum(np.bincount(F[:,j],n[:,k],len(P)) for j in range(3)) for k in range(3)],1);return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15)
class Mesh:
    def __init__(s,P,F):s.P=np.asarray(P,float);s.F=np.asarray(F,int);s._t=None;s.C=None;s.dirty()
    def dirty(s):s._n=None;s._t=None
    @property
    def N(s):
        if s._n is None:s._n=_normals(s.P,s.F)
        return s._n
    @property
    def E(s):
        if not hasattr(s,'_e'):s._e=_edges(s.F);s._d=np.maximum(np.bincount(s._e.ravel(),minlength=len(s.P)),1)[:,None]
        return s._e
    def lap(s,w,n=1,k=.6):
        """smooth any per-vertex array (n,) or (n,m)"""
        e=s.E;w=np.asarray(w,float);one=w.ndim==1;w=w[:,None] if one else w
        for _ in range(n):q=np.stack([np.bincount(e[:,0],w[e[:,1],j],len(w))+np.bincount(e[:,1],w[e[:,0],j],len(w)) for j in range(w.shape[1])],1);w=(1-k)*w+k*q/s._d
        return w[:,0] if one else w
    def smooth(s,n=3,mask=None,keep=True):
        """polish (Taubin: keeps the volume); mask 0..1 per vertex"""
        q=s.P
        for _ in range(n):q=s.lap(q,1,.5);q=s.lap(q,1,-.52) if keep else q
        s.P=q if mask is None else s.P+(q-s.P)*np.asarray(mask)[:,None];s.dirty();return s
    def disp(s,d):
        """move along the normals by d (metres, array or function of P,N)"""
        d=d(s.P,s.N) if callable(d) else d;s.P=s.P+s.N*np.asarray(d)[:,None];s.dirty();return s
    def tree(s):
        if s._t is None:s._t=BVHTree.FromPolygons(s.P.tolist(),s.F.tolist())
        return s._t
    def cast(s,pts,frm=(0,-1,0)):
        """drop points along -frm onto the surface, e.g. cast([(x,0,z)..]) = project a drawing seen from the front. frm = side you look from. Misses are dropped"""
        f=unit(frm);o=[]
        for p in np.asarray(pts,float):
            h=s.tree().ray_cast(V(p-f*(p@f)+f*20),V(-f))
            if h[0] is not None:o.append(tuple(h[0]))
        return np.array(o).reshape(-1,3)
    def onto(s,pts):
        """nearest surface points"""
        return np.array([tuple(s.tree().find_nearest(V(p))[0]) for p in np.asarray(pts,float)])
    def stroke(s,pts,w,d,kind='groove',taper=(.18,.18),n=None,side=1,ref=None):
        """brush along a 3D line that lies on the surface (use cast/onto/spline). w = half width, d = depth (metres, both may be lists along the line).
        groove round furrow | cut sharp V chisel line | ridge rounded welt | fold ridge with a furrow at its foot on 'side' (drapery) | step the 'side' (left of travel seen from outside = 1) is raised, fading out over w (garment edges)"""
        p=np.asarray(pts,float)
        if len(p)<2:return s
        p=spline(p,n or max(8,min(160,int(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()/(np.mean(w)*.6)))));m=len(p)-1;W=np.interp(np.linspace(0,1,m+1),np.linspace(0,1,np.size(w)),np.atleast_1d(w));D=np.interp(np.linspace(0,1,m+1),np.linspace(0,1,np.size(d)),np.atleast_1d(d));r=W.max()*1.9
        i=np.where(((s.P>p.min(0)-r)&(s.P<p.max(0)+r)).all(1))[0]
        if not len(i):return s
        X=s.P[i];best=np.full(len(i),1e9);T=np.zeros(len(i));q=np.zeros((len(i),3));tg=np.zeros((len(i),3))
        for j in range(m):
            a,b=p[j],p[j+1];e=b-a;t=np.clip((X-a)@e/max(e@e,1e-12),0,1);v=X-a-t[:,None]*e;l=np.einsum('ij,ij->i',v,v);k=l<best;best[k]=l[k];T[k]=(j+t[k])/m;q[k]=v[k];tg[k]=e/max(np.linalg.norm(e),1e-9)
        N=s.N[i];w_=np.interp(T,np.linspace(0,1,m+1),W);d_=np.interp(T,np.linspace(0,1,m+1),D);l=np.sqrt(best);u=np.einsum('ij,ij->i',q,np.cross(N,tg))*side/w_;x=l/w_;tp=sst(0,max(taper[0],1e-6),T)*sst(0,max(taper[1],1e-6),1-T) if max(taper)>0 else 1.
        if ref is not None:tp=tp*(N@unit(ref)>0)
        g={'groove':lambda:-np.exp(-2.2*x*x),'cut':lambda:-np.clip(1-x,0,1),'ridge':lambda:np.exp(-2.2*x*x),'fold':lambda:np.exp(-3*(u+.25)**2)-.75*np.exp(-5*(u-.75)**2),'step':lambda:sst(-.12,.12,u)*np.clip(1-u,0,1)}[kind]()*(x<1.9)
        s.P[i]+=N*(g*d_*tp)[:,None];s.dirty();return s
    def tone(s,col,mask):
        """paint a colour (hex) where mask (0..1 per vertex)"""
        s.C=s.C if s.C is not None else np.ones((len(s.P),3));m=np.asarray(mask,float)[:,None];s.C=s.C*(1-m)+lin(col)*m;return s
    def paint(s,base,cav=.55,edge=.12,var=.08,streak=.0,top=None,foot=None,seed=1,dark=None,cs=(.006,.02)):
        """stone or bronze colour with weathering. base hex. cav: how dark hollows get (dark = their hex colour); edge: lighter worn edges; var: cloudy variation; streak: dirt running down; top=(hex,share) dust/patina on faces looking up; foot=(hex,height) soil at the bottom"""
        c=np.tile(lin(base),(len(s.P),1));h=np.sqrt(np.mean(np.linalg.norm(s.P[s.E[:4000,0]]-s.P[s.E[:4000,1]],axis=1)**2));k=np.zeros(len(s.P));q=s.P;last=0
        for r in cs:
            n=max(1,min(60,int((r/h)**2)));q=s.lap(q,max(1,n-last));last=n;k+=np.clip(np.einsum('ij,ij->i',q-s.P,s.N)/r*4,-1,1)/len(cs)
        k=s.lap(k,2);g=Noise(seed,.35)(s.P)*.6+Noise(seed+1,.06)(s.P)*.4;c*=(1+var*g)[:,None];hol=np.clip(k*1.5,0,1)*cav;dk=lin(dark) if dark else lin(base)*.28;c=c*(1-hol[:,None])+dk*hol[:,None];c*=(1+edge*np.clip(-k*1.6,0,1))[:,None]
        if streak:t=np.clip(Noise(seed+2,(.05,.05,1.2))(s.P)*.6+Noise(seed+3,(.02,.02,.7))(s.P)*.4-.25,0,1)*streak*np.clip(1-s.N[:,2],0,1);c=c*(1-t[:,None])+dk*t[:,None]
        if top:t=(np.clip(s.N[:,2],0,1)**2*top[1]*np.clip(.7+.5*g,0,1))[:,None];c=c*(1-t)+lin(top[0])*t
        if foot:z0=s.P[:,2].min();t=(np.clip(1-(s.P[:,2]-z0)/foot[1]+.25*g,0,1)*.6)[:,None];c=c*(1-t)+lin(foot[0])*t
        s.C=np.clip(c,0,1);return s
def sculpt(f,lo,hi,h=.005,biggest=True):
    """dense triangle mesh of the field f in the box lo..hi; draft runs use 2.4 h. biggest: drop crumbs"""
    h=h*(2.4 if DRAFT else 1);K=5;lo=np.array(lo,float)-3*h;n=np.ceil((np.array(hi)+3*h-lo)/(h*K)).astype(int)+1;H=h*K;g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3)
    def run(I,X):
        key=I//8 if len(I) else I;k=key[:,0]*1000003+key[:,1]*1009+key[:,2];o=np.argsort(k,kind='stable');cut=np.where(np.diff(k[o]))[0]+1;out=np.empty(len(I),np.float32);J=[q for j in np.split(o,cut) for q in np.array_split(j,max(1,len(j)//40000))]
        def one(j):out[j]=f(X(I[j]).astype(np.float32))
        list(EX.map(one,J));return out
    d=run(g,lambda I:lo+(I+.5)*H-.5*h);D=np.empty(n*K,np.float32);D[:]=np.kron(np.sign(d).reshape(n),np.ones((K,K,K),np.float32))*3*h;b=g[np.abs(d)<H*1.6];o=np.stack(np.meshgrid(*[np.arange(K)]*3,indexing='ij'),-1).reshape(-1,3);I=(b[:,None]*K+o[None]).reshape(-1,3)
    k=(I//40);key=k[:,0]*1000003+k[:,1]*1009+k[:,2];od=np.argsort(key,kind='stable');cut=np.where(np.diff(key[od]))[0]+1;v=np.empty(len(I),np.float32)
    def one(j):v[j]=f((lo+I[j]*h).astype(np.float32))
    list(EX.map(one,[q for j in np.split(od,cut) for q in np.array_split(j,max(1,len(j)//40000))]));D[I[:,0],I[:,1],I[:,2]]=np.clip(v,-3*h,3*h)
    G=openvdb.FloatGrid(3*h);G.copyFromArray(D);G.gridClass=openvdb.GridClass.LEVEL_SET;p,q=G.convertToQuads(isovalue=0);q=q.astype(int)[:,::-1];P=np.asarray(p,float)*h+lo;F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
    if biggest:
        e=_edges(F);l=np.arange(len(P));u,v_=e.T
        while True:   # connected parts (hook + pointer jumping)
            z=l.copy();np.minimum.at(z,l[u],l[v_]);np.minimum.at(z,l[v_],l[u]);np.minimum.at(z,u,l[v_]);np.minimum.at(z,v_,l[u])
            while True:
                y=z[z]
                if (y==z).all():break
                z=y
            if (z==l).all():break
            l=z
        c=np.bincount(l,minlength=len(P));k=c[l]>max(60,c.max()*.002);nw=np.cumsum(k)-1;F=nw[F[k[F].all(1)]];P=P[k]
    M=Mesh(P,F);M.h=h;print('  sculpt',len(P),'points h',round(h*1000,1),'mm',round(time.time()-t0,1),'s',flush=True);return M
class Hard:
    """crisp parts (plinths, plates, lettering) from a kit.B builder; colours by its PLAIN material names, or col={material:hex}"""
    def __init__(s,b,col=None,cut=.10):s.b=b;s.col=col or {};s.cut=cut
    def tris(s):
        from mathutils.geometry import tessellate_polygon
        P=[];C=[]
        for f,m in zip(s.b.f,s.b.m):
            n=s.b.mats[m];c=lin(s.col[n]) if n in s.col else np.array(kit.PLAIN[n][0]);p=[np.array(s.b.v[i]) for i in f];T=[(0,1,2)] if len(p)==3 else [(0,1,2),(0,2,3)] if len(p)==4 else tessellate_polygon([[V(q) for q in p]]);nn=sum((np.cross(p[i]-p[0],p[(i+1)]-p[0]) for i in range(1,len(p)-1)),np.zeros(3))
            for t in T:
                q=[p[i] for i in t]
                if np.cross(q[1]-q[0],q[2]-q[0])@nn<0:q=q[::-1]
                P.append(q);C.append(c)
        P=np.array(P).reshape(-1,3,3);C=np.array(C).reshape(-1,3)
        for _ in range(9):   # cut long edges so that shading in the colours has something to sit on
            L=np.linalg.norm(P-np.roll(P,-1,1),axis=2);j=L.argmax(1);m=(L.max(1)>s.cut*2)
            if not m.any():break
            i=np.where(m)[0];a,b,c=P[i,j[i]],P[i,(j[i]+1)%3],P[i,(j[i]+2)%3];h=(a+b)/2;P=np.concatenate([P[~m],np.stack([a,h,c],1),np.stack([h,b,c],1)]);C=np.concatenate([C[~m],C[m],C[m]])
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-10;return P[k],(n/np.maximum(l,1e-12)[:,None])[k],C[k]
def _obj(P,F):me=bpy.data.meshes.new('t');me.from_pydata(P.tolist(),[],F.tolist());o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);return o
def reduce_(P,F,n,keep=None):
    """collapse to n triangles; keep 0..1 per vertex = stays denser there (faces, hands)"""
    if len(F)<=n:return P,F
    o=_obj(P,F);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True
    if keep is not None:
        g=o.vertex_groups.new(name='k');q=np.round(np.clip(keep,0,1)*10).astype(int)
        for v in np.unique(q):g.add(np.where(q==v)[0].tolist(),float(v)/10,'REPLACE')
        m.vertex_group='k';m.invert_vertex_group=True;m.vertex_group_factor=1.
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=e.to_mesh();p=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',p);r.calc_loop_triangles();t=np.empty(len(r.loop_triangles)*3,int);r.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();me=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return p.reshape(-1,3),t.reshape(-1,3)
def _ao(P,N,t,r,n=18):
    ph=2*math.pi*(np.arange(n)*.618%1);z=np.sqrt((np.arange(n)+.5)/n);q=np.sqrt(1-z*z);D=np.stack([q*np.cos(ph),q*np.sin(ph),z],1);a=np.cross(N,np.where(np.abs(N[:,:1])>.7,[[0,1.,0]],[[1.,0,0]]));a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9);b=np.cross(N,a);W=D[None,:,0,None]*a[:,None]+D[None,:,1,None]*b[:,None]+D[None,:,2,None]*N[:,None];O=P+N*.004;out=np.ones(len(P))
    for i in range(len(P)):
        o=V(O[i]);k=0.
        for d in W[i]:
            h=t.ray_cast(o,V(d),r)
            if h[0] is not None:k+=1-h[3]/r
        out[i]=1-k/n
    return out
def save(name,parts,near=50000,far_=1200,ao=.55,ao_r=.30,keep=None):
    """parts: Mesh (sculpted, painted) and Hard. near/far_: triangle budgets of all sculpted parts together, shared by area (Mesh.share=2 doubles a part's part; Mesh.keep = 0..1 per vertex: stays denser, use it for faces and hands).
    ao: how much occlusion goes into the colours (the page adds its own soft shadows, so stay under .7)"""
    S=[p for p in parts if isinstance(p,Mesh)];Hd=[p for p in parts if isinstance(p,Hard)];ar=[getattr(m,'share',1.)*np.linalg.norm(np.cross(m.P[m.F[:,1]]-m.P[m.F[:,0]],m.P[m.F[:,2]]-m.P[m.F[:,0]]),axis=1).sum() for m in S];out={};near=int(near*(.5 if DRAFT else 1))
    for lv,bud in((1,near),(0,far_)):
        P=[];N=[];C=[];F=[];o=0
        for m,a in zip(S,ar):
            p,f=reduce_(m.P,m.F,max(60,int(bud*a/sum(ar))),getattr(m,'keep',None) if lv else None);kd=KDTree(len(m.P))
            if not hasattr(m,'_kd'):
                for i,v in enumerate(m.P):kd.insert(v,i)
                kd.balance();m._kd=kd
            j=np.array([m._kd.find(v)[1] for v in p]);n=m.N if len(m.P)<1 else m.lap(m.N,1,.5);n=n[j];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);g=_normals(p,f);bad=np.einsum('ij,ij->i',n,g)<(.35 if lv else .8);n[bad]=g[bad];P.append(p);N.append(n);C.append((m.C if m.C is not None else np.full((len(m.P),3),.5))[j]);F.append(f+o);o+=len(p)
        for h in Hd:
            p,n,c=h.tris()
            if not lv:   # far: no lettering, only big faces
                q=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2;h2=Hard(h.b,h.col,9);p,n,c=h2.tris();q=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2;k=q>.004;p,n,c=p[k],n[k],c[k]
            P.append(p.reshape(-1,3));N.append(np.repeat(n,3,0));C.append(np.repeat(c,3,0));F.append(np.arange(len(p)*3).reshape(-1,3)+o);o+=len(p)*3
        P,N,C,F=(np.concatenate(x) for x in(P,N,C,F));nl=len(F)
        if lv:
            k=P[:,2].min();gr=[(-9,-9,k-.001),(9,-9,k-.001),(9,9,k-.001),(-9,9,k-.001)];t=BVHTree.FromPolygons(P.tolist()+gr,F.tolist()+[(len(P),len(P)+1,len(P)+2),(len(P),len(P)+2,len(P)+3)]);a_=_ao(P,N,t,ao_r);C=C*(1-ao*(1-a_))[:,None];keepao=(P,a_)
        else:
            kd=KDTree(len(keepao[0]));[kd.insert(v,i) for i,v in enumerate(keepao[0])];kd.balance();C=C*(1-ao*(1-np.array([keepao[1][kd.find(v)[1]] for v in P])))[:,None]
        out.update({f'P{lv}':P.astype('f4'),f'N{lv}':N.astype('f4'),f'C{lv}':C.astype('f4'),f'F{lv}':F.astype('i4')});print('  SAVE',name,'lod',lv,nl,'tris box',P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),flush=True)
    np.savez_compressed(DIR+name+('_draft' if DRAFT else '')+'.npz',**out);print('SAVED',name,round(os.path.getsize(DIR+name+('_draft' if DRAFT else '')+'.npz')/1e6,2),'MB',round(time.time()-t0,1),'s',flush=True)
def has(name):return os.path.exists(DIR+name+'.npz')
def load(name,lod=1):
    """object of a saved sculpture, vertex colours in 'Col', material sc_vc"""
    f=DIR+name+'.npz';z=np.load(f);l=min(lod,1);P,N,C,F=(z[k+str(l)] for k in 'PNCF');F=F[np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1)>1e-11];F=F[np.sort(np.unique(np.sort(F,1),axis=0,return_index=True)[1])];me=bpy.data.meshes.new(name);me.from_pydata(P.tolist(),[],F.tolist());a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel());me.uv_layers.new(name='UVMap');me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.normals_split_custom_set_from_vertices(N.tolist())
    kit.PLAIN['sc_vc']=((1,1,1),.8,0);m=kit.mat('sc_vc')
    if not m.get('vc'):
        m['vc']=1;nt=m.node_tree;n=nt.nodes.new('ShaderNodeVertexColor');n.layer_name='Col';nt.links.new(n.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    me.materials.append(m);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
def text(b,s,x,z,h,m,font='kai',y=-.003,vert=False,step=1.1):
    """lettering laid on a plane facing -y (thin flat glyphs a few mm before the surface): fonts kai song hei wei xing li zhuan... see a_monuments.FONT"""
    import a_monuments as MO;MO.L=1;MO.say(b,s,x,z,h,m,font,y,vert,step)
# ------------------------------------------------------------------ people: an anatomical head and hands (from hero.py), to be reshaped into the portrait
_H={}
def _skel():
    if 'k' not in _H:import hero;_H['h']=hero;_H['k']=hero.Skel('m');_H['f']=hero.Face(_H['k'])
    return _H['h'],_H['k'],_H['f']
def head(c,R=None,s=1.,warp=None,neck=False,eyes=True):
    """field of a man's head. c = point between the pupils over the ear canal (about the middle of the skull), R = rotation matrix (Rz(yaw)@Rx(pitch)...; identity looks along -y), s = scale (1 = life size: chin -.107, crown +.115, face front -.10 from c).
    warp(q)->q reshapes: q is in millimetres of the life-size head, columns x (|own side|: symmetric), w forward, z up from the pupils; landmarks: brows z+15, nose tip (0,104,-34), mouth z-66, chin z-103, ears (74,-6,-14), hairline z+60.
    To make the face WIDER by 6 % return q with x/1.06, a longer nose: pull z in that region ... Add features (beard, brows, hair, glasses, folds) as own fields in the same frame with hframe(). eyes=False leaves the lids open and hollow."""
    h,k,f=_skel();R=np.eye(3,dtype=np.float32) if R is None else np.asarray(R,np.float32);c=A(*c)
    def g(P):
        Q=((P-c)@R)/s+f.C
        fc=_Face(f,warp,neck);d=h.Face.__call__(fc,Q)
        if eyes:q=fc.loc(Q);d=np.minimum(d,(ln((q-A(*f.eye))*A(.80,1,1))-f.er+.25)*f.sc)
        return d*s
    return g
class _Face:
    def __init__(s,f,warp,neck):s.__dict__.update(f.__dict__);s.f0=f;s.w=warp;s.nk=neck
    def loc(s,P):q=s.f0.loc(P);return q if s.w is None else np.asarray(s.w(q),np.float32)
    def neck(s,P):return s.f0.neck(P) if s.nk else np.full(len(P),9.,np.float32)
    def __getattr__(s,n):return getattr(s.f0,n)
def hframe(P,c,R=None,s=1.):
    """head-frame millimetres of world points: columns x (own left +), w forward, z up. Multiply distances computed there by .001*s"""
    q=(P-A(*c));q=q@np.asarray(R,np.float32) if R is not None else q;q=q/s*1000;return np.stack([q[:,0],-q[:,1],q[:,2]],1).astype(np.float32)
def hand(wrist,along,palm,side='L',s=1.,curl=(8,10,8),spread=1.,thumb=None):
    """field of a hand: wrist point, along = direction wrist->fingers, palm = direction the palm faces, side 'L'/'R' (own), curl = bend in degrees of the three finger joints: one triple or four triples (index..little), thumb = extra bend toward the palm in degrees. s=1 is a 19 cm hand"""
    f=unit(along);i=np.asarray(palm,float);i=unit(i-f*(i@f));t=np.cross(f,i)*(-1 if side=='L' else 1);R=np.stack([t,f,i],1).astype(np.float32);O=A(*wrist);cu=np.array(curl,float);cu=np.tile(cu,(4,1)) if cu.ndim==1 else cu;S=[]
    for (tt,ff,sp,l,r),c in zip(((.0285,.095,.030,(.045,.024,.020),.0088),(.0093,.098,.004,(.048,.028,.021),.0090),(-.0098,.095,-.022,(.045,.026,.021),.0085),(-.0275,.088,-.060,(.036,.019,.019),.0075)),cu):
        p=A(tt,ff,-.001);a=0.;q=[]
        for j in range(3):a+=rad(c[j]);d=A(math.sin(sp*spread)*math.cos(a),math.cos(sp*spread)*math.cos(a),math.sin(a));e=p+d*l[j];q.append((p,e,r*(1.04,.97,.90)[j],r*(.98,.92,.78)[j],A(-math.sin(sp)*math.sin(a),-math.sin(a),math.cos(a))));p=e
        S.append(q)
    b=rad(thumb or 0);tr=lambda v:(lambda u:A(u[0]*math.cos(b),u[1],u[2]+u[0]*math.sin(b)))(unit(v));p0=A(.0215,.026,.008);p1=p0+tr([.60,.78,.10])*.046;p2=p1+tr([.36,.93,.06])*.033;p3=p2+tr([.28-.5*math.sin(b),.95,.08])*.025;tb=((p0,p1,.0140,.0112),(p1,p2,.0112,.0104),(p2,p3,.0104,.0084))
    def g(P):
        if far(P,O+A(*f)*.09*s,.16*s):return ln(P-(O+A(*f)*.09*s))-.12*s
        q=((P-O)@R)/s;d=un([limb(q,A(t_*.52,.004,-.002),A(t_,f_,-.002),(r0*1.06,r1)) for t_,f_,r0,r1 in((.024,.092,.0100,.0096),(.0085,.095,.0112,.0102),(-.0085,.092,.0108,.0096),(-.0235,.085,.0098,.0086))],.016)
        d=smin(d,ell(q,(.0175,.040,.010),(.0165,.030,.0125),Rz(-22)),.014);d=smin(d,ell(q,(-.0215,.040,.0075),(.0125,.034,.0115)),.014);d=smin(d,limb(q,(0,-.05,.001),(0,.004,0),(.0275,.0262,.0255),flat=((0,0,1),1.32)),.018);fg=None
        for F_ in S:
            e=un([limb(q,a,b_,(r0,r1)) for a,b_,r0,r1,_ in F_],.0035)
            for a,b_,r0,r1,up in F_[1:]:e=smin(e,ell(q,a-up*.0016,(r0*.93,.0075,r0*.98)),.004)
            a,b_,r0,r1,up=F_[2];e=smax(e,-ell(q,b_-(b_-a)*.10-up*r1*1.45,(r1*.80,r1*1.15,r1*.62)),.0012);fg=e if fg is None else smin(fg,e,.0022);d=smin(d,ell(q,F_[0][0]+A(0,-.002,-.0035),(.0085,.0100,.0088)),.007)
        d=smin(d,fg,.0065);return smin(d,un([limb(q,a,b_,(r0,r1)) for a,b_,r0,r1 in tb],.005),.011)*s
    return g
