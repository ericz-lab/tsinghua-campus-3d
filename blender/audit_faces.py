"""Face audit of the baked buildings. blender -b -P blender/audit_faces.py -- MODULE[,MODULE..]|all [LV] [--top N] [--only text] [--min m2] [--json f]
Per object: (a) back faces that a walker (eye 1.6 m, open ground 1.5..30 m round and inside the footprint) or a viewer from above sees first; the page culls them, so they are gaps.
(b) islands: parts that touch neither the ground nor, directly or through others, anything that stands on it (welded at 1 mm, contact 3 cm), with their distance to the next part.
(c) see-through: places under a roof that a horizontal ray crosses without meeting any face, and footprint area without a roof."""
import sys,os,json,math,glob,time,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'));CA=R+'/out/cache/';CB=os.environ.get('CACHE',CA).rstrip('/')+'/'
OWN=['auditorium','gate','xuetang','science','teach','library']
def mods():return OWN+sorted(os.path.basename(f)[:-3] for f in glob.glob(R+'/blender/z_*.py') if os.path.basename(f)!='z_ground.py')
SKIP=('leaf','plant','ins_')
def load(mod,lv):
    f=f'{CB if lv!=-1 else CA}{mod}_{lv}.blend'
    if not os.path.exists(f):print('NO CACHE',mod,lv);return []
    with bpy.data.libraries.load(f) as (a,b):b.objects=list(a.objects)
    r=[o for o in b.objects if o]
    for o in r:bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update();return [o for o in r if o.type=='MESH']
def clear():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
def merged(L):
    """the pieces of one building (old campus modules) as one mesh"""
    T=[(o.name,tris(o)) for o in L];T=[q for q in T if q[1]];v,t,mi,pi,M=[],[],[],[],[];n=k=0
    for name,(a,b,c,d,e) in T:v.append(a);t.append(b+n);mi.append(c+len(M));pi.append(d+k);M+=[f'{name}/{q}' for q in e];n+=len(a);k+=d.max()+1
    return np.concatenate(v),np.concatenate(t),np.concatenate(mi),np.concatenate(pi),M
def green(t):
    """creepers are not audited"""
    v,T,mi,pi,M=t;g=np.array([m.split('/')[-1].startswith(SKIP) or 'ivy' in m for m in M]);k=~g[np.minimum(mi,len(M)-1)];return v,T[k],mi[k],pi[k],M
def tris(o):
    me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles)
    if not n:return None
    def g(c,a,k,d='f4'):b=np.empty(k,d);c.foreach_get(a,b);return b
    v=g(me.vertices,'co',len(me.vertices)*3).reshape(-1,3).astype('f8');M=np.array(o.matrix_world);v=v@M[:3,:3].T+M[:3,3]
    return v,g(me.loop_triangles,'vertices',n*3,'i4').reshape(-1,3),g(me.loop_triangles,'material_index',n,'i4'),g(me.loop_triangles,'polygon_index',n,'i4'),[m.name if m else '?' for m in me.materials] or ['?']
def surroundings():
    """all buildings at the far level: they hide party walls"""
    f=R+'/out/fc_far.npz';c=[CA+m+'_-1.blend' for m in mods()];new=max(os.path.getmtime(q) for q in c if os.path.exists(q))
    if not os.path.exists(f) or os.path.getmtime(f)<new-6*3600 or '--far' in sys.argv:
        A,N=[],[]
        for m in mods():
            for o in load(m,-1):
                t=tris(o)
                if t:A.append(t[0][t[1]]);N+=[o.name.split('.')[0]]*len(t[1])
            clear()
        np.savez_compressed(f,t=np.concatenate(A).astype('f4'),n=np.array(N))
    z=np.load(f);return z['t'],z['n']
def comps(v,t):
    """component label per triangle, vertices welded at 1 mm"""
    _,k=np.unique(np.round(v*1000).astype('i8'),axis=0,return_inverse=True);k=k.ravel();q=k[t];p=np.arange(k.max()+1)
    while True:
        m=p[q].min(1);n=p.copy()
        for j in range(3):np.minimum.at(n,q[:,j],m)
        n=n[n]
        if (n==p).all():break
        p=n
    return np.unique(p[q[:,0]],return_inverse=True)[1].ravel()
class UF:
    def __init__(s,n):s.p=list(range(n))
    def f(s,i):
        while s.p[i]!=i:s.p[i]=s.p[s.p[i]];i=s.p[i]
        return i
    def u(s,a,b):s.p[s.f(a)]=s.f(b)
def eyes(v,bvh,far,rng):
    a,b=v[:,:2].min(0),v[:,:2].max(0);st=max(3.5,math.sqrt((b[0]-a[0]+60)*(b[1]-a[1]+60)/700));E=[];U=[]
    for x in np.arange(a[0]-30,b[0]+30.1,st):
        for y in np.arange(a[1]-30,b[1]+30.1,st):
            p=V((x+rng.uniform(-1,1),y+rng.uniform(-1,1),300));h=bvh.ray_cast(p,V((0,0,-1)));z=h[0].z if h[0] else 0
            f=far.ray_cast(p,V((0,0,-1)));zf=f[0].z if f[0] else 0
            if max(z,zf)<1.3:E.append((p.x,p.y,max(z,zf,0)+1.6))
    c=(a+b)/2;r=max(b-a)/2
    for i in range(16):t=i*math.pi/8;U.append((c[0]+(r+25)*math.cos(t),c[1]+(r+25)*math.sin(t),v[:,2].max()+25))
    U.append((c[0],c[1],v[:,2].max()+90));return np.array(E or [(a[0]-10,a[1]-10,1.6)]),np.array(U)
def audit(name,t,far_t,far_n,lv,minA):
    if t is None:return None
    t=green(t)
    if not len(t[1]):return None
    v,T,mi,pi,mats=t;rng=random.Random(1);nr=np.random.default_rng(1);P=v[T];N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(N,axis=1)/2;N/=np.maximum(2*A,1e-12)[:,None];C=P.mean(1)
    lo,hi=v.min(0),v.max(0);bvh=BVHTree.FromPolygons(v.tolist(),T.tolist(),all_triangles=True)
    w=((far_t[:,:,0].min(1)<hi[0]+40)&(far_t[:,:,0].max(1)>lo[0]-40)&(far_t[:,:,1].min(1)<hi[1]+40)&(far_t[:,:,1].max(1)>lo[1]-40)&(~np.isin(far_n,[n.split('.')[0] for n in SELF] if SELF else [name.split('.')[0]])));F=far_t[w];far=BVHTree.FromPolygons(F.reshape(-1,3).tolist() or [(0,0,-99),(1,0,-99),(0,1,-99)],np.arange(max(3,len(F)*3)).reshape(-1,3).tolist(),all_triangles=True)
    Ew,Eu=eyes(v,bvh,far,rng);res=dict(name=name,faces=len(T),back=[],isl=[],see=[],noroof=0)
    # ---- (a)
    def scan(E,k,tag):
        idx=np.nonzero(A>.004)[0]
        for s in range(0,len(idx),20000):
            I=idx[s:s+20000];d=E[None]-C[I][:,None];l=np.linalg.norm(d,axis=2);g=np.einsum('ijk,ik->ij',d,N[I])/l
            sc=np.where(g<-.09,1/(l+8)*nr.uniform(.35,1,l.shape),-1);J=np.argsort(-sc,axis=1)[:,:k];ok=np.take_along_axis(sc,J,1)>0
            for a,i in enumerate(I):
                sp=[C[i]] if A[i]<.6 else [C[i]]+[C[i]*.3+P[i][j]*.7 for j in range(3)]
                if A[i]>6:   # large faces: one sample per 2 m2
                    w=nr.random((min(80,int(A[i]/2)),2));w=np.where(w.sum(1,keepdims=True)>1,1-w,w);sp+=list(P[i][0]+w[:,:1]*(P[i][1]-P[i][0])+w[:,1:]*(P[i][2]-P[i][0]))
                n=0;w_=None
                for q in sp:
                    if q[2]<-.05:continue      # below grade: the ground that hides it is not loaded
                    for j in J[a][ok[a]]:
                        e=V(E[j]);x=V(q);D=(x-e).length;dr=(x-e)/D;h=bvh.ray_cast(e,dr,D+.004)
                        if h[0] is None or h[3]<D-.004:continue
                        if N[h[2]].dot(dr)<0:continue
                        if any(N[m[2]].dot(dr)<-.02 for m in bvh.find_nearest_range(x,.004)):continue
                        f=far.ray_cast(e,dr,D+.3)
                        if f[0] is not None:continue
                        ok2=0   # a ray can slip through the seam of two faces: look twice more, slightly beside
                        for m_ in(1,2):
                            y=x*.985+V(P[i].mean(0) if q is not C[i] else P[i][m_])*.015;e2=e+V((rng.uniform(-.05,.05),rng.uniform(-.05,.05),rng.uniform(-.05,.05)));d2=(y-e2).normalized();h2=bvh.ray_cast(e2,d2,400)
                            ok2+=h2[0] is not None and N[h2[2]].dot(d2)>0
                        if ok2<2:continue
                        n+=1;w_=E[j];c_=np.array(q);break
                if n:res['back'].append((tag,int(i),float(A[i]*n/len(sp)),c_,w_))
    scan(Ew,5,'eye');scan(Eu,3,'top')
    # ---- (b)
    L=comps(v,T);n=L.max()+1;uf=UF(n+1);zmin=np.full(n,9e9);np.minimum.at(zmin,L,P[:,:,2].min(1));ar=np.zeros(n);np.add.at(ar,L,A)
    for i in np.nonzero(zmin<.15)[0]:uf.u(int(i),n)
    near=lambda x,r:bvh.find_nearest_range(V(x),r)
    if n>1:
        big=int(np.argmax(ar));seen=set()
        for i in range(len(T)):
            a=int(L[i])
            if a==big:continue
            for j in range(3):
                for x in(P[i][j],(P[i][j]+P[i][j-1])/2):
                    k=(a,round(x[0]*200),round(x[1]*200),round(x[2]*200))
                    if k in seen:continue
                    seen.add(k)
                    for m in near(x,.03):
                        if L[m[2]]!=a:uf.u(a,int(L[m[2]]))
        # the big part's own corners against small ones, then edges that pierce something
        for x in np.unique(np.round(P[L==big].reshape(-1,3),3),axis=0):
            for m in near(x,.03):
                if L[m[2]]!=big:uf.u(big,int(L[m[2]]))
        for i in range(len(T)):
            a=int(L[i])
            if uf.f(a)==uf.f(n):continue
            for j in range(3):
                x,y=V(P[i][j]),V(P[i][j-1]);D=(y-x).length
                if D<.05:continue
                dr=(y-x)/D;s=x;left=D
                for _ in range(6):
                    h=bvh.ray_cast(s,dr,left)
                    if h[0] is None:break
                    if L[h[2]]!=a:uf.u(a,int(L[h[2]]))
                    s=h[0]+dr*.002;left-=h[3]+.002
                    if left<=0:break
        # edges of the standing parts that pierce an island
        loose=np.array([uf.f(int(a))!=uf.f(n) for a in range(n)])
        if loose.any():
            I=np.nonzero(loose[L])[0];lb=BVHTree.FromPolygons(v.tolist(),T[I].tolist(),all_triangles=True)
            l0,l1=P[I].reshape(-1,3).min(0)-.1,P[I].reshape(-1,3).max(0)+.1;K=np.nonzero(~loose[L]&(P.max(1)>l0).all(1)&(P.min(1)<l1).all(1))[0]
            for i in K:
                for j in range(3):
                    x,y=V(P[i][j]),V(P[i][j-1]);D=(y-x).length
                    if D<.05:continue
                    h=lb.ray_cast(x,(y-x)/D,D)
                    if h[0] is not None:uf.u(int(L[i]),int(L[I[h[2]]]))
        G={}
        for a in range(n):
            q=uf.f(a)
            if q!=uf.f(n):G.setdefault(q,[]).append(a)
        for g in G.values():
            I=np.nonzero(np.isin(L,g))[0]
            if A[I].sum()<.01:continue
            q=P[I].reshape(-1,3);O=np.setdiff1d(np.nonzero((P.max(1)>q.min(0)-1.5).all(1)&(P.min(1)<q.max(0)+1.5).all(1))[0],I)
            d=9.
            if len(O):
                ob=BVHTree.FromPolygons(v.tolist(),T[O].tolist(),all_triangles=True)
                for x in q[::max(1,len(q)//400)]:
                    h=ob.find_nearest(V(x),d)
                    if h[0] is not None:d=min(d,h[3])
            if d>.03:res['isl'].append((float(A[I].sum()),d,q.min(0),q.max(0),mats[min(mi[I[0]],len(mats)-1)],len(I)))
    # ---- (c)
    b=CAMP.get(name)
    if b:
        ring=np.array(b['outer'][0]);inn=[np.array(q) for q in b.get('inner',[])]
        def inside(p,r):
            x,y=p;c=False
            for (x0,y0),(x1,y1) in zip(r,np.roll(r,-1,0)):
                if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0:c=not c
            return c
        def edge(p):
            q0,q1=ring,np.roll(ring,-1,0);d=q1-q0;l=np.maximum((d**2).sum(1),1e-9);s=np.clip(((p-q0)*d).sum(1)/l,0,1);return np.linalg.norm(q0+d*s[:,None]-p,axis=1).min()
        area=abs(sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(ring,np.roll(ring,-1,0))))/2;st=max(1.,math.sqrt(area/500));bad=[]
        for x in np.arange(ring[:,0].min(),ring[:,0].max(),st):
            for y in np.arange(ring[:,1].min(),ring[:,1].max(),st):
                p=np.array((x,y))
                if not inside(p,ring) or any(inside(p,q) for q in inn) or edge(p)<1.5:continue
                h=bvh.ray_cast(V((x,y,300)),V((0,0,-1)));z=h[0].z if h[0] else 0
                if z<1.:res['noroof']+=st*st;bad.append((x,y));continue
                for zz in np.arange(1.,z-.4,2.):
                    for k in range(8):
                        dr=V((math.cos(k*math.pi/8+.1),math.sin(k*math.pi/8+.1),0));o_=V((x,y,zz))
                        if bvh.ray_cast(o_,dr,400)[0] is None and bvh.ray_cast(o_,-dr,400)[0] is None:res['see'].append((x,y,zz,k*22.5+6));break
        if bad:res['nr_at']=np.mean(bad,0)
    M=[mats[min(m,len(mats)-1)] for m in mi];res['_M']=M;res['_P']=P;return res
def cluster(B,M,r=6.):
    """back faces gathered by material and place, biggest first"""
    C=[]
    for tag,i,a,c,e in sorted(B,key=lambda q:-q[2]):
        for k in C:
            if k[0]==tag and k[1]==M[i] and np.linalg.norm(k[3]/k[2]-c)<r:k[2]+=a;k[3]=k[3]+c*a;k[5]+=1;break
        else:C.append([tag,M[i],a,c*a,e,1])
    return sorted(((t,m,a,s/a,e,n) for t,m,a,s,e,n in C),key=lambda q:-q[2])
if __name__=='__main__':
    av=sys.argv[sys.argv.index('--')+1:];opt=lambda k,d:type(d)(av[av.index(k)+1]) if k in av else d
    ms=mods() if av[0]=='all' else av[0].split(',');lv=int(av[1]) if len(av)>1 and av[1].lstrip('-').isdigit() else 1;top=opt('--top',12);only=opt('--only','');mn=opt('--min',.3)
    CAMP={}
    try:
        for q in json.load(open(R+'/data/campus.json'))['buildings']:CAMP[f"b_{q['id']}_{q['name'] or ''}"[:60]]=q
    except Exception as e:print('campus.json',e)
    ft,fn=surroundings()
    for m in ms:
        t0=time.time();tot=dict(eye=0.,top=0.,isl=0,isa=0.,see=0,nr=0.);LN=[]
        L=load(m,lv);SELF=[o.name for o in L] if m in OWN else None
        for o in ([None] if m in OWN else L):
            name=o.name if o else m
            if only and only not in name:continue
            r=audit(name,tris(o) if o else merged(L),ft,fn,lv,mn)
            if not r:continue
            K=cluster(r['back'],r['_M'])
            e=sum(q[2] for q in K if q[0]=='eye');u=sum(q[2] for q in K if q[0]=='top');tot['eye']+=e;tot['top']+=u;tot['isl']+=len(r['isl']);tot['isa']+=sum(q[0] for q in r['isl']);tot['see']+=len(r['see']);tot['nr']+=r['noroof']
            head=f"{name} faces {r['faces']} back eye {e:.1f} top {u:.1f} m2, islands {len(r['isl'])}, see-through {len(r['see'])}, no roof {r['noroof']:.0f} m2"+(f" at {r['nr_at'][0]:.0f},{r['nr_at'][1]:.0f}" if 'nr_at' in r else '');D=[]
            for t,q,a,c,ey,n in [q for q in K if q[2]>=mn][:top]:D.append(f"   back {t} {a:6.2f} m2 x{n:<4} {q:22} at {c[0]:.1f},{c[1]:.1f},{c[2]:.1f} from {ey[0]:.0f},{ey[1]:.0f},{ey[2]:.0f}")
            if '--verts' in av:
                for t,i,a,c,ey in sorted(r['back'],key=lambda q:-q[2])[:top]:D.append(f"   tri {r['_M'][i]} {a:.2f} seen {','.join(f'{q:.2f}' for q in ey)} {','.join(f'{q:.2f}' for q in c)} {np.round(r['_P'][i],2).tolist()}")
            for a,d,l,h,q,n in sorted(r['isl'],key=lambda q:-q[0])[:top]:D.append(f"   island {a:6.2f} m2 gap {'>1.5' if d>8 else f'{d:.2f}'} m {q:22} {l[0]:.2f}..{h[0]:.2f}, {l[1]:.2f}..{h[1]:.2f}, {l[2]:.2f}..{h[2]:.2f}")
            for x,y,z,k in r['see'][::max(1,len(r['see'])//3)][:3]:D.append(f'   see-through at {x:.1f},{y:.1f},{z:.1f} along {k:.0f} deg')
            LN.append((e*2+u+len(r['isl'])*.5+len(r['see'])*.3+r['noroof']*.1,head,D))
        for s,h,D in sorted(LN,key=lambda q:-q[0]):
            if s>.5:print(h);[print(d) for d in D]
        print(f"TOTAL {m:15} back eye {tot['eye']:8.1f} top {tot['top']:8.1f} m2 | islands {tot['isl']:4} ({tot['isa']:.0f} m2) | see-through {tot['see']:4} | no roof {tot['nr']:.0f} m2 | {time.time()-t0:.0f} s",flush=True);clear()
