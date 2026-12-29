"""智者樂水 仁者樂山 (mon_ren): three interlocking granite slabs and five bent stainless pipes = the character 人, with the tilted name stone in front.
Corners, planes and pipe curves are solved from the two photographs mon_ren_mp018.jpg (front) and mon_ren_full.jpg (back), see research/sc_ren_fountain.md. FRONT = -y (name stone).
Also holds the small hard-geometry helpers that sc_fountain.py uses: every part is a triangle soup (P,N,C) with its own normals, crisp where the mason left an edge.
Run: blender -b -P blender/sc_ren.py"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit,bmesh
from mathutils.geometry import delaunay_2d_cdt
nr=np.array
# ================================================================ helpers
def tn(P):n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1);return n/np.maximum(l,1e-12)[:,None],l/2
def split(P,s):
    """halve long edges until none is longer than s (thin strips such as bevels: 4 s)"""
    for _ in range(14):
        L=np.linalg.norm(P-np.roll(P,-1,1),axis=2);j=L.argmax(1);l=L.max(1);m=l>np.where(np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/np.maximum(l,1e-9)<.03,s*4,s)
        if not m.any():break
        i=np.where(m)[0];a,b,c=P[i,j[i]],P[i,(j[i]+1)%3],P[i,(j[i]+2)%3];h=(a+b)/2;P=np.concatenate([P[~m],np.stack([a,h,c],1),np.stack([h,b,c],1)])
    return P
def flat(P,s=9.):
    """soup with flat normals, cut to edge length s"""
    P=split(np.asarray(P,float).reshape(-1,3,3),s);n,a=tn(P);k=a>1e-9;return P[k],np.repeat(n[k][:,None],3,1)
def bm_solid(rings,cap=True):
    """closed solid lofted through rings of equal point count (each n x 3, counter-clockwise seen from above/outside end)"""
    b=bmesh.new();V_=[[b.verts.new(p) for p in r] for r in rings];n=len(rings[0])
    for r,q in zip(V_,V_[1:]):
        for i in range(n):b.faces.new((r[i],r[(i+1)%n],q[(i+1)%n],q[i]))
    if cap:b.faces.new(V_[0][::-1]);b.faces.new(V_[-1])
    b.normal_update();return b
def bevel(b,w=.004,ang=25):
    e=[x for x in b.edges if len(x.link_faces)==2 and x.calc_face_angle(0)>rad(ang)];bmesh.ops.bevel(b,geom=e,offset=w,offset_type='OFFSET',segments=1,profile=.5,affect='EDGES',clamp_overlap=True);return b
def bm_tris(b,free=True):
    bmesh.ops.triangulate(b,faces=b.faces[:]);P=nr([[v.co[:] for v in f.verts] for f in b.faces],float)
    if free:b.free()
    return P
def bm_obj(b):me=bpy.data.meshes.new('t');b.to_mesh(me);b.free();o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);return o
def cut(P,tools):
    """triangle soup of solid P minus closed triangle soups (engraving, chips)"""
    def ob(T):
        me=bpy.data.meshes.new('t');me.from_pydata(T.reshape(-1,3).tolist(),[],np.arange(len(T)*3).reshape(-1,3).tolist());b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=1e-5);b.to_mesh(me);b.free();o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);return o
    a=ob(P);t=ob(np.concatenate(tools));m=a.modifiers.new('b','BOOLEAN');m.operation='DIFFERENCE';m.object=t;m.solver='EXACT';m.use_self=True;bpy.context.view_layer.update();e=a.evaluated_get(bpy.context.evaluated_depsgraph_get());b=bmesh.new();b.from_mesh(e.to_mesh());R=bm_tris(b)
    for o in(a,t):bpy.data.objects.remove(o)
    return R
def _simple(q,T,tol):
    """fewer points along the outline of a letter (Douglas-Peucker), triangulated again"""
    E=set(e for t in T for e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])));nx={a:b for a,b in E if (b,a) not in E};L=[]
    while nx:
        a=next(iter(nx));l=[]
        while a in nx:l.append(a);a=nx.pop(a)
        L.append(q[l])
    def dp(p):
        if len(p)<3:return p
        d=p[-1]-p[0];n=np.linalg.norm(d);w=p-p[0];e=np.abs(w[:,0]*d[1]-w[:,1]*d[0])/n if n>1e-9 else np.linalg.norm(w,axis=1);i=int(e.argmax());return nr([p[0],p[-1]]) if e[i]<tol else np.concatenate([dp(p[:i+1])[:-1],dp(p[i:])])
    L=[(lambda c:dp(c)[:-1])(np.concatenate([l,l[:1]])) for l in L];L=[l for l in L if len(l)>2];Q=[V(p) for l in L for p in l];E=[];o=0
    for l in L:E+=[(o+i,o+(i+1)%len(l)) for i in range(len(l))];o+=len(l)
    V2,_,F2=delaunay_2d_cdt(Q,E,[],0,1e-6)[:3];V2=nr([v[:] for v in V2]);T=[]
    for f in F2:   # keep what the outlines wind round (overlapping strokes count once)
        c=V2[list(f)].mean(0);w=0.
        for l in L:a=np.arctan2(l[:,1]-c[1],l[:,0]-c[0]);w+=((np.roll(a,-1)-a+math.pi)%(2*math.pi)-math.pi).sum()
        if abs(w)>math.pi:T.append(tuple(f))
    return V2,T
def glyphs(s,font,h,x,z,d,step=1.1,vert=False):
    """closed letter solids, thickness d either side of the plane y=0, reading from -y; centred at x,z"""
    import a_monuments as MO;MO.L=1;out=[];cjk=font not in('tim','lat');cs=list(s) if cjk else [s]
    for i,ch in enumerate(cs):
        if ch==' ':continue
        P,F,w=MO.glyph(ch,font);P=np.asarray(P,float);o=(i-(len(cs)-1)/2)*h*step;q=P[:,:2]*h;q=q-(q.max(0)+q.min(0))/2+((x,z-o) if vert else (x+o,z));T=[]
        for f in F:
            for k in range(1,len(f)-1):T.append((f[0],f[k],f[k+1]))
        E={}
        for a,b,c in T:
            for e in((a,b),(b,c),(c,a)):E[e]=E.get(e,0)+1
        y=lambda i,s_:(q[i,0],s_*d,q[i,1]);ar=sum((q[b]-q[a])[0]*(q[c]-q[a])[1]-(q[b]-q[a])[1]*(q[c]-q[a])[0] for a,b,c in T);T=T if ar>0 else [(a,c,b) for a,b,c in T];E=set(e for t in T for e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])))
        q,T=_simple(q,T,h*.010);A2=lambda a,b,c:(q[b]-q[a])[0]*(q[c]-q[a])[1]-(q[b]-q[a])[1]*(q[c]-q[a])[0];T=[t if A2(*t)>0 else (t[0],t[2],t[1]) for t in T if abs(A2(*t))>1e-12];E=set(e for t in T for e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])))
        for a,b,c in T:out+=[(y(a,-1),y(b,-1),y(c,-1)),(y(a,1),y(c,1),y(b,1))]
        for a,b in E:
            if (b,a) not in E:out+=[(y(a,-1),y(a,1),y(b,1)),(y(a,-1),y(b,1),y(b,-1))]
    return nr(out,float)
def lathe_(prof,seg=36,c=(0,0),a0=0.,wob=None):
    """solid of revolution. prof = list of (r,z) bottom to top, None = sharp arris (the point before it is repeated by you). smooth normals inside each run"""
    runs=[[]]
    for p in prof:
        if p is None:runs.append([runs[-1][-1]])
        else:runs[-1].append(p)
    P=[];N=[];t=a0+2*math.pi*np.arange(seg+1)/seg;cs=np.stack([np.cos(t),np.sin(t)],1)
    for r in runs:
        r=nr(r,float)
        if len(r)<2:continue
        d=np.diff(r,axis=0);l=np.hypot(*d.T);nn=np.stack([d[:,1],-d[:,0]],1)/l[:,None];w=1/l;vn=np.zeros_like(r);vn[:-1]+=nn*w[:,None];vn[1:]+=nn*w[:,None];vn/=np.linalg.norm(vn,axis=1)[:,None]
        X=np.stack([c[0]+r[:,:1]*cs[:,0],c[1]+r[:,:1]*cs[:,1],np.repeat(r[:,1:],seg+1,1)],-1);M=np.stack([vn[:,:1]*cs[:,0],vn[:,:1]*cs[:,1],np.repeat(vn[:,1:],seg+1,1)],-1)
        if wob is not None:X=wob(X)
        for G,O in((X,P),(M,N)):
            a,b,c_,e=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];O.append(np.concatenate([np.stack([a,b,c_],2).reshape(-1,3,3),np.stack([a,c_,e],2).reshape(-1,3,3)]))
    P,N=np.concatenate(P),np.concatenate(N);k=tn(P)[1]>1e-9;return P[k],N[k]
def flip(P,N):return P[:,::-1],N[:,::-1]
def paint(P,N,base,var=.07,speck=.05,seed=1,streak=0,foot=None,dark=None,top=None):
    """colour of every corner. streak: rain dirt on upright faces; foot=(hex,height); top=(hex,share,scale) lichen or dust on faces that look up"""
    p=P.reshape(-1,3);n=N.reshape(-1,3);b=lin(base);g=.6*Noise(seed,.5)(p)+.4*Noise(seed+1,.11)(p);r=np.random.default_rng(seed);key=np.round(p*2000).astype(np.int64);h=((key@nr([73856093,19349663,83492791]))%1009)/1009.-.5
    c=b*(1+var*g+speck*2*h)[:,None];dk=lin(dark) if dark else b*.35
    if streak:t=np.clip(Noise(seed+2,(.05,.05,1.0))(p)*.6+Noise(seed+3,(.12,.12,.4))(p)*.5-.15,0,1)*streak*np.clip(1-np.abs(n[:,2]),0,1);c=c*(1-t[:,None])+dk*t[:,None]
    if top:t=np.clip(n[:,2],0,1)**2*np.clip(Noise(seed+5,top[2])(p)*.5+Noise(seed+6,top[2]*.2)(p)*.4+top[1]*2-.5,0,1)*.85;c=c*(1-t[:,None])+lin(top[0])*t[:,None]
    if foot:t=np.clip(1-(p[:,2]+.02)/foot[1]+.3*g,0,1)*.65;c=c*(1-t[:,None])+lin(foot[0])*t[:,None]
    return np.clip(c,0,1).reshape(P.shape)
def turn(part,a,o=(0,0,0)):R=Rz(a).astype(float);return (part[0]@R.T+nr(o,float),part[1]@R.T)+tuple(part[2:])
def _clean(P,F):
    """no zero triangles and no two triangles on the same three points: Blender's custom normals crash on them"""
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];F=F[np.sort(np.unique(np.sort(F,1),axis=0,return_index=True)[1])];return F[np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1)>2e-9]
def publish(name,near,far_,ao=.5,ao_r=.35,cap=45000):
    """near/far_: lists of (P,N,C) soups -> the npz that a_monuments loads"""
    out={};q={}
    for lv,S in((1,near),(0,far_)):
        P,N,C=(np.concatenate([s[i] for s in S]).reshape(-1,3) for i in range(3));assert not np.isnan(P).any();nt=len(P)//3;u,ix,iv=np.unique(np.round(np.c_[P*4000,N*50,C*200]).astype(np.int64),axis=0,return_index=True,return_inverse=True);P,N,C=P[ix],N[ix],C[ix];F=iv.reshape(-1,3);F=_clean(P,F);nt=len(F);N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);gr=[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)]
        t=BVHTree.FromPolygons(P.tolist()+gr,F.tolist()+[(len(P),len(P)+1,len(P)+2),(len(P),len(P)+2,len(P)+3)]);a=sckit._ao(P,N,t,ao_r,18);C=C*(1-ao*(1-a))[:,None];out.update({f'P{lv}':P.astype('f4'),f'N{lv}':N.astype('f4'),f'C{lv}':np.clip(C,0,1).astype('f4'),f'F{lv}':F.astype('i4')});print('  LOD',lv,nt,'tris',len(P),'verts',P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),flush=True)
        assert not lv or nt<=cap,nt
    np.savez_compressed(sckit.DIR+name+'.npz',**out);print('SAVED',name,round(os.path.getsize(sckit.DIR+name+'.npz')/1e6,2),'MB',round(time.time()-t0,1),'s',flush=True)
def remesh(P,s,sz=None,sw=None,zl=-9.):
    """closed soup of plane faces -> the same faces on an even net: s = spacing along the arrises and on level faces, sw x sz = spacing on upright faces and, below zl, on everything. No long splinters, so painted stains keep their shape. Shared arrises are divided alike on both sides"""
    sz=sz or s;sw=sw or s;P=np.asarray(P,float).reshape(-1,3);k,ix,iv=np.unique(np.round(P*2e4).astype(np.int64),axis=0,return_index=True,return_inverse=True);X=P[ix];T=iv.reshape(-1,3);T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];n,a=tn(X[T]);T,n=T[a>1e-9],n[a>1e-9];E={}
    for i,t in enumerate(T.tolist()):
        for e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):E[e]=i
    g=list(range(len(T)))
    def root(i):
        while g[i]!=i:g[i]=g[g[i]];i=g[i]
        return i
    for (a,b),i in E.items():
        j=E.get((b,a))
        if j is not None and n[i]@n[j]>.9998:g[root(i)]=root(j)
    G={}
    for i in range(len(T)):G.setdefault(root(i),[]).append(i)
    out=[]
    for m in G.values():
        nn=unit(n[m].sum(0));u=unit(np.cross((0,0,1),nn)) if abs(nn[2])<.95 else nr((1.,0,0));v=np.cross(nn,u);o=X[T[m[0],0]];su,sv=(s,s) if abs(nn[2])>.7 or X[T[m]][:,:,2].min()>zl>0 else (sw,sz);es=set(e for i in m for e in((T[i][0],T[i][1]),(T[i][1],T[i][2]),(T[i][2],T[i][0])));bd=[(a,b) for a,b in es if (b,a) not in es]
        idx={};Q=[];C=[]
        def add(k,p):
            if k not in idx:idx[k]=len(Q);Q.append(p)
            return idx[k]
        for a,b in bd:
            d=X[b]-X[a];q=max(1,math.ceil(math.sqrt((d[0]**2+d[1]**2)/(sw if max(X[a][2],X[b][2])<zl else s)**2+(d[2]/sz)**2)-.02));l=[add(a,X[a])]+[add((a,b,j),X[a]+d*j/q) for j in range(1,q)]+[add(b,X[b])];C+=list(zip(l,l[1:]))
        Q=nr(Q);q=np.stack([(Q-o)@u/su,(Q-o)@v/sv],1);c=nr(C);A_,B_=q[c[:,0]],q[c[:,1]]
        def ins(p):
            y=p[:,1:2];h=(A_[:,1]>y)!=(B_[:,1]>y);d=np.where(np.abs(B_[:,1]-A_[:,1])<1e-12,1e-12,B_[:,1]-A_[:,1]);return ((h&(p[:,:1]<A_[:,0]+(y-A_[:,1])*(B_[:,0]-A_[:,0])/d)).sum(1)%2)==1
        lo,hi=q.min(0),q.max(0)
        if min(hi-lo)>.8:
            r=np.random.default_rng(len(q));nx,ny=int(hi[0]-lo[0])+2,int((hi[1]-lo[1])/.866)+2;p=nr([(lo[0]+i+.5*(j%2)+.2,lo[1]+j*.866+.3) for j in range(ny) for i in range(nx)]);p+=r.uniform(-.16,.16,p.shape);p=p[ins(p)]
            if len(p):d=B_-A_;t=np.clip(((p[:,None]-A_)*d).sum(2)/np.maximum((d*d).sum(1),1e-12),0,1);p=p[np.sqrt((((A_+d*t[...,None])-p[:,None])**2).sum(2)).min(1)>.5]
            q=np.concatenate([q,p])
        W,_,F=delaunay_2d_cdt([V(x) for x in q],C,[],1,1e-7)[:3];W=nr([x[:] for x in W]);F=nr([f for f in F if len(f)==3]).reshape(-1,3)
        if not len(F):out.append(X[T[m]]);continue
        A2=lambda w,f:np.abs(np.cross(w[f[:,1]]-w[f[:,0]],w[f[:,2]]-w[f[:,0]])).sum()*su*sv/2;a0=tn(X[T[m]])[1].sum();F_=F[ins(W[F].mean(1))];F=F_ if abs(A2(W,F_)-a0)<abs(A2(W,F)-a0) else F
        if abs(A2(W,F)-a0)>.02*a0:out.append(split(X[T[m]],s));continue
        K=o+W[:,:1]*su*u+W[:,1:]*sv*v;R=K[F];f=tn(R)[0]@nn<0;R[f]=R[f][:,::-1];out.append(R)
    P=np.concatenate(out);n,a=tn(P);k=a>1e-9;return P[k],np.repeat(n[k][:,None],3,1)
def grain(n,F,seed):
    """-1..1 per vertex, every point unlike its neighbours: the finest even speckle a mesh can carry, no blotches"""
    h=np.random.default_rng(seed).uniform(-1,1,n);e=sckit._edges(F);c=np.maximum(np.bincount(e.ravel(),minlength=n),1)
    for _ in range(3):h=h-.8*(np.bincount(e[:,0],h[e[:,1]],n)+np.bincount(e[:,1],h[e[:,0]],n))/c;h=np.clip(h/max(np.abs(h).mean()*1.9,1e-9),-1,1)
    return h
def patch(poly,nrm,s,rough=0.,seed=1,edge=.03,chip=0.,field=None,gr=False):
    """one plane face (3D polygon, any order) meshed with an even net of size s; rough = depth of the picked surface, faded out at the arrises; chip = how far the arris itself is nibbled. Smooth normals inside the face, sharp at its borders"""
    poly=nr(poly,float);n=unit(nrm);u=unit(poly[1]-poly[0]);v=np.cross(n,u);o=poly[0];q=np.stack([(poly-o)@u,(poly-o)@v],1);r=np.random.default_rng(seed);m=len(q);B_=[];
    for i in range(m):
        a,b=poly[i],poly[(i+1)%m];k=max(1,round(np.linalg.norm(b-a)/s));B_+=[a+(b-a)*j/k for j in range(k)]
    B_=nr(B_);b2=np.stack([(B_-o)@u,(B_-o)@v],1);lo,hi=q.min(0),q.max(0);nx,ny=int((hi[0]-lo[0])/s)+2,int((hi[1]-lo[1])/(s*.866))+2;g=nr([(lo[0]+(i+.5*(j%2))*s,lo[1]+j*s*.866) for j in range(ny) for i in range(nx)]);g=g+r.uniform(-.22,.22,g.shape)*s*(1 if rough else 0)
    d=-poly2(g[:,0].astype('f4'),g[:,1].astype('f4'),q.tolist());g=g[d>s*.45];d=d[d>s*.45];p=np.concatenate([b2,g]);nb=len(b2);V2,_,F2=delaunay_2d_cdt([V(x) for x in p],[(i,(i+1)%nb) for i in range(nb)],[],1,1e-7)[:3];assert len(V2)==len(p);F2=nr([f if (V2[f[1]]-V2[f[0]]).cross(V2[f[2]]-V2[f[0]])>0 else f[::-1] for f in F2])
    P=o+p[:,:1]*u+p[:,1:]*v;w=np.r_[np.zeros(nb),sst(0,edge,d)]
    if gr:H=grain(len(P),F2,seed)
    if rough:h=.5-.5*H+.18*field(P) if gr else field(P);P=P-n*(w*h*rough)[:,None]
    if chip:P[:nb]+=chip_(P[:nb],poly,n,chip)
    N=_nv(P,F2,n);return (P[F2],N[F2],H[F2]) if gr else (P[F2],N[F2])
def _nv(P,F,n):
    N=sckit._normals(P,F);N[np.linalg.norm(N,axis=1)<.5]=n;return N
_cp=[None,None]
def chip_(P,poly,n,k):
    """the same small loss for both faces that meet at an arris: depends on the place only, directed to the middle of the stone"""
    c,f=_cp;return (c-P)/np.linalg.norm(c-P,axis=1,keepdims=True)*(k*np.clip(f(P)+.1,0,1.4))[:,None]
# ================================================================ the sculpture
SH=nr((1.2,-.45))
T=nr([(-.8395,4.156),(-.8926,2.684),(-2.005,.9554),(-2.456,1.630),(-1.856,2.1415),(-1.835,2.788)])+(1.2,0);TY=(0-.45,.877-.45)
HH=nr([(-1.337,2.6215),(-1.016,1.930),(-2.335-.064,-.06),(-3.265-.082,-.06)])+(1.2,0);HY=(.157-.45,.965-.45)
K=nr([(-1.419,1.302),(-1.256,.872),(-1.891-.045,-.06),(-2.339-.062,-.06)])+(1.2,0);KY=(.106-.45,.930-.45)
CTR=nr([(-.8989,3.115),(-.5049,3.059),(-.2310,2.771),(-.1247,2.496),(-.1389,2.089),(-.0607,1.690),(.2437,1.424),(.4106,1.151),(.4000,.678),(.5265,.1351),(.9944,-.1436)])+(1.2,0)
OFF=(-.037,.077,-.144,-.037,.127);TY_=(.172-.45,.174-.45,.373-.45,.517-.45,.441-.45);SK=.131;RT=.058;EXT=(0,.05,0,.26,.05)   # EXT: how much further the last sweep of each pipe runs along the ground (feet in the front photo)
def inside(P,poly,y,m):
    """signed distance to a slab, <0 inside"""
    return np.maximum(poly2(P[:,0].astype('f4'),P[:,2].astype('f4'),[tuple(p) for p in poly]),np.maximum(y[0]-P[:,1],P[:,1]-y[1]))
def slab(poly,y,s,rough,chip,seed,others):
    """soup of one stone; s = spacing on the front, the back and the end faces"""
    c=poly.mean(0);_cp[0]=nr((c[0],(y[0]+y[1])/2,c[1]));_cp[1]=Noise(seed,.07);f=Noise(seed+41,.30);n=len(poly);ar=sum(poly[i][0]*poly[(i+1)%n][1]-poly[(i+1)%n][0]*poly[i][1] for i in range(n));q=poly if ar>0 else poly[::-1];out=[]
    fs=[([(x,y[0],z) for x,z in q],(0,-1,0),0),([(x,y[1],z) for x,z in q[::-1]],(0,1,0),1)]
    for i in range(n):
        a,b=q[i],q[(i+1)%n];e=unit(b-a)
        if a[1]<0 and b[1]<0:continue
        fs.append(([(a[0],y[0],a[1]),(a[0],y[1],a[1]),(b[0],y[1],b[1]),(b[0],y[0],b[1])],(e[1],0,-e[0]),2))
    for i,(p,nn,w) in enumerate(fs):
        P,N,H=patch(p,nn,s[w],rough,seed*10+i,.02,chip,f,True)
        for o,yo in others:   # what is buried in the neighbour stone is never seen
            P_=P.reshape(-1,3);k=(inside(P_,o,yo,0)<-.02).reshape(-1,3).all(1);P,N,H=P[~k],N[~k],H[~k]
        k=(P[:,:,2]>-.055).any(1);out.append((P[k],N[k],H[k],np.full(k.sum(),nn[2])))
    return [np.concatenate([o[i] for o in out]) for i in range(4)]
def curve(p,n):return spline(np.c_[p,np.zeros(len(p))],n)[:,:2]
# mirror bands round one pipe: (degrees, brightness, share of open sky). 0 = outer (upper) side of the bend, 90 = back, 180 = inner side, 270 = front. Pairs lie close together where a band ends, so the lines stay sharp and run unbroken from the stone to the ground
BAND=[(0,.24,1),(20,.20,1),(42,.13,.4),(60,.09,0),(64,.88,0),(79,.88,0),(83,.012,0),(105,.014,0),(111,.15,0),(130,.20,0),(134,.55,0),(144,.55,0),(149,.02,0),(180,.008,0),(215,.009,0),(247,.012,0),(256,.10,0),(269,.17,0),(277,.95,0),(293,.95,0),(297,.008,0),(316,.012,0),(328,.15,.5),(343,.26,1)]
def pipes(near,n):
    C=curve(CTR,500);d=np.diff(C,axis=0);h=np.unwrap(np.arctan2(d[:,1],d[:,0]));l=np.r_[0,np.cumsum(np.hypot(*d.T)/.22+np.abs(np.gradient(np.convolve(np.pad(h,8,'edge'),np.ones(17)/17,'valid')))/rad(9))];i=np.interp(np.linspace(0,l[-1],n),l,np.arange(500));C=np.stack([np.interp(i,np.arange(500),C[:,k]) for k in(0,1)],1)   # rings closer together in the bends
    t=np.gradient(C,axis=0);t/=np.hypot(*t.T)[:,None];M=np.stack([-t[:,1],t[:,0]],1);out=[];B=nr(BAND if near else [(0,.45,0),(90,.2,0),(180,.03,0),(270,.2,0)],float);B=np.concatenate([B,B[:1]+(360,0,0)])
    for i,(o,y) in enumerate(zip(OFF,TY_)):
        q=C+M*o;q[:,0]+=EXT[i]*np.clip((.62-q[:,1])/.62,0,1.15)**2;tl=unit(q[-1]-q[-2]);q=np.concatenate([[q[0]-t[0]*.10],q,[q[-1]+tl*.12]]);X=np.stack([q[:,0],y+SK*(q[:,0]-.33),q[:,1]],1);tt=np.gradient(X,axis=0);tt/=np.linalg.norm(tt,axis=1)[:,None];s=np.cross(tt,(0,1,0));s/=np.linalg.norm(s,axis=1)[:,None];w=np.cross(s,tt);a=np.radians(B[:,0])
        N=s[:,None]*np.cos(a)[None,:,None]+w[:,None]*np.sin(a)[None,:,None];P=X[:,None]+N*RT;k=np.clip(N[:,:,2],0,1);v=B[None,:,1]*(1-B[None,:,2]*(1-k))+B[None,:,2]*np.minimum(k*2,.97);v=v*(1+.10*Noise(5+i,.8)(X))[:,None];blue=np.clip(B[None,:,2]*k*1.2,0,1)[:,:,None];warm=np.exp(-((B[:,0]-70)/40)**2)[None,:,None];L_=np.clip(v,.008,.95)[:,:,None]*(nr((.92,1.,1.09))*(1-blue)+nr((.84,.97,1.14))*blue)*(1-warm*nr((0,.06,.16)))
        foot=np.clip(1-P[:,:,2]/.05,0,1)[:,:,None]*.35;L_=np.clip(L_*(1-foot)+lin('#6b6052')*foot,0,1)
        def tri(G):A_,B_,C_,D_=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];return np.concatenate([np.stack([A_,B_,C_],2).reshape(-1,3,3),np.stack([A_,C_,D_],2).reshape(-1,3,3)])
        P2,N2,C2=tri(P),tri(N),tri(L_);g=tn(P2)[0];f=np.einsum('ij,ij->i',g,N2.mean(1))<0
        for G in(P2,N2,C2):G[f]=G[f][:,::-1]
        k=(P2[:,:,2]>-.02).any(1);out.append((P2[k],N2[k],C2[k]))
    return tuple(np.concatenate([o[i] for o in out]) for i in range(3))
def name_stone(near):
    BL,BR,FR,FL=(nr(p)+(1.2,-.45) for p in((-.02,-1.262),(.604,-1.247),(.640,-1.665),(.012,-1.680)));up=lambda p,z:(p[0],p[1],z);b=bm_solid([[up(FL,-.05),up(FR,-.05),up(BR,-.05),up(BL,-.05)],[up(FL,.022),up(FR,.022),up(BR,.197),up(BL,.197)]]);P=bm_tris(bevel(b,.004) if near else b);P,N=flat(P,.16 if near else 9);S=[(P,N,paint(P,N,'#23252a',.10,.05,3,foot=('#6e6152',.04)))]
    if near:
        o=nr(up(FL,.022));u=unit(nr(up(FR,.022))-o);w=unit(nr(up(BL,.197))-o);n=np.cross(u,w);R=np.stack([u,-n,w],1);L_=np.linalg.norm(nr(up(BL,.197))-o);G=[glyphs('智者樂水',*('kai',.056),.168,L_*.62,.0007,1.10),glyphs('仁者樂山','kai',.056,.462,L_*.62,.0007,1.10)]
        def marks(x0,x1,z,h,k,seed):   # small lines nobody can read in the photograph: worn marks only
            r=np.random.default_rng(seed);T=[]
            for i in range(k):
                x=x0+(x1-x0)*(i+.5)/k;q=h*.42
                for j in range(3):a,b_=(r.uniform(-q,-q*.2),r.uniform(q*.2,q));zz=z+(j-1)*h*.33;T+=[[(x+a,0,zz),(x+b_,0,zz+h*.05),(x+b_,0,zz+h*.17)],[(x+a,0,zz),(x+b_,0,zz+h*.17),(x+a,0,zz+h*.12)]]
                T+=[[(x-h*.05,0,z-q),(x+h*.05,0,z-q),(x+h*.05,0,z+q)],[(x-h*.05,0,z-q),(x+h*.05,0,z+q),(x-h*.05,0,z+q)]]
            return nr(T)
        G+=[marks(.13,.51,L_*.83,.026,14,1),marks(.40,.55,L_*.40,.026,6,2),marks(.10,.29,L_*.21,.022,9,3),marks(.14,.25,L_*.12,.020,6,4)];Q=np.concatenate(G)@R.T+o+n*.0012;q,m=flat(Q);k=m[:,0]@n>.5;S.append((q[k],m[k],paint(q[k],m[k],'#a33a32',.12,.12,6)))
    return S
def build(near=True):
    s=((.0275,.0285,.0315),(.10,.10,.10),(.0275,.0285,.0315)) if near else ((.9,)*3,)*3;r=(.0062,0.,.0062) if near else (0,0,0);c=(.0028,.0008,.0028) if near else (0,0,0);X=[(T,TY),(HH,HY),(K,KY)];S=[]
    for i,((p,y),col,sd) in enumerate(zip(X,('#8d777e','#80615a','#897279'),(3,5,8))):
        P,N,H,up=slab(p,y,s[i],r[i],c[i],sd,[X[j] for j in range(3) if j!=i] if near else []);C=paint(P,N,col,.02,.02,sd,streak=.05,dark='#5d463b',foot=('#6b5a4a',.10))
        if near:   # light feldspar on the grains, shade in the pits; the polished slab only a faint speck
            g=np.stack([np.where(H>0,1+.17*H,1+.27*H)]*3,-1) if r[i] else np.stack([1+.07*H]*3,-1);C=np.clip(C*g,0,1)
        if i:   # the upper ends of the two lower slabs carry the sky
            m=(up>.05);C[m]=C[m]*.18+lin('#cfcbe0' if i==1 else '#c9b9c0')*.82*(1+.06*H[m][:,:,None])
        S.append((P,N,np.clip(C,0,1)))
    S.append(pipes(near,42 if near else 14));return S+name_stone(near)
if __name__=='__main__':publish('mon_ren',build(),build(False))
