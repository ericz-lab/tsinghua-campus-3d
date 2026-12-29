"""Motor vehicles. ASSETS={name: fn(lod)}: one object at the origin on z=0, facing -y, metres. lod 2 close-up, 1 web near (<=2k tris), 0 web middle distance (<=200 tris).
A body is a smooth skin made of two patches: the 'band' (runs round the car from the front centre to the rear centre, sill to belt line) and the 'top' (belt line to centre line: bonnet, screens, roof, boot).
Windows, lamps, shut lines, wheel arches and livery are cut into the skin exactly (Skin.cut / Skin.hole), so there are no floating decals. Inside this file s = distance behind the front bumper (y = s - L/2)."""
from kit import *
import numpy as np
from mathutils.bvhtree import BVHTree
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(round(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4,4) for q in c)
for k,v in dict(v_white=('#e6e8e8',.22,0),v_black=('#111317',.16,.1),v_silver=('#a9adb0',.28,.55),v_blue=('#1d3f78',.22,.25),v_red=('#8d1420',.2,.1),v_mint=('#b9cdc6',.25,.1),v_glass=('#1a2226',.05,0),v_glass2=('#1a2124',.06,0),v_gap=('#0a0a0b',.8,0),
  v_trim=('#1b1c1e',.55,0),v_gloss=('#0b0c0e',.12,0),v_under=('#0c0c0d',.9,0),v_tyre=('#1a1a1b',.85,0),v_alloy=('#b4b7ba',.3,.75),v_alloydark=('#3b3e42',.35,.6),v_steel=('#c4c5c4',.35,.7),v_chrome=('#cdd0d2',.12,.95),v_lamp=('#c9d2d6',.08,.25),v_lampin=('#4a5156',.12,.3),
  v_led=('#f4f8ff',.2,0),v_lampred=('#8e0d12',.12,0),v_lampred2=('#4d070b',.12,0),v_amber=('#d97a18',.25,0),v_plateblue=('#143b84',.35,0),v_plategreen=('#3c9a5e',.35,0),v_platemint=('#cfe8d2',.35,0),v_plateyellow=('#e2a416',.35,0),v_platewhite=('#eef0f0',.35,0),
  v_purple=('#5d2570',.24,.15),v_violet=('#40306d',.24,.15),v_lavender=('#7a66a6',.26,.15),v_gold=('#94804a',.27,.35),v_goldlight=('#b9a678',.27,.25),v_curtain=('#6d6466',.3,0),v_seat=('#2c2928',.25,0),v_livery=('#f1f1f3',.4,0),v_navy=('#16285f',.35,0),v_cabblue=('#24539b',.28,.05),
  v_teal=('#2f7f86',.38,.05),v_forkgrey=('#6d7274',.4,.4),v_saddle=('#17171a',.6,0),v_bedfloor=('#56595a',.6,.4),v_coach=('#c3c8cc',.25,.35)).items():PLAIN[k]=(srgb(v[0]),v[1],v[2])
PAINT=('v_white','v_black','v_silver','v_blue','v_red','v_mint','v_purple','v_violet','v_lavender','v_gold','v_goldlight','v_cabblue','v_coach')
FONT='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/13b8ce423f920875b28b551f9406bf1014e0a656.asset/AssetData/Xingkai.ttc';HEI='/System/Library/Fonts/Hiragino Sans GB.ttc';SONG='/System/Library/Fonts/Supplemental/Songti.ttc'
# ---------------------------------------------------------------- skin
def lin(tab,x,h=.07):
    """piecewise linear table with rounded knots (box filter of half width h); linear beyond the ends"""
    t=np.asarray(tab,float);X=t[:,0];Y=t[:,1:];x=np.atleast_1d(np.asarray(x,float));o=np.zeros((len(x),Y.shape[1]));K=np.linspace(-1,1,9);W=1-abs(K)*.8;W/=W.sum()
    for k,w in zip(K,W):
        q=x+k*h
        for c in range(Y.shape[1]):
            v=np.interp(q,X,Y[:,c]);v=np.where(q<X[0],Y[0,c]+(q-X[0])*(Y[1,c]-Y[0,c])/(X[1]-X[0]),v);v=np.where(q>X[-1],Y[-1,c]+(q-X[-1])*(Y[-1,c]-Y[-2,c])/(X[-1]-X[-2]),v);o[:,c]+=w*v
    return o
def corner(W,Lf,n,N):
    """quarter outline from the front centre (0,0) to the side (W,Lf): N+1 points, denser where it turns"""
    t=np.linspace(0,math.pi/2,1500);x=W*np.sin(t)**(2/n);y=Lf*(1-np.cos(t)**(2/n));dx,dy=np.diff(x),np.diff(y);l=np.hypot(dx,dy);a=np.unwrap(np.arctan2(dy,dx));c=np.r_[0,np.cumsum(l)];c/=c[-1];b=np.r_[0,a-a[0]];b/=max(b[-1],1e-6)
    p=.6*c+.4*b;p=np.maximum.accumulate(p+np.linspace(0,1e-9,len(p)));p/=p[-1];q=np.linspace(0,1,N+1);r=np.c_[np.interp(q,p,x),np.interp(q,p,y)];r[0]=0,0;r[-1]=W,Lf;return r
def convex(P):
    n=len(P);return all((P[(i+1)%n][0]-P[i][0])*(P[(i+2)%n][1]-P[(i+1)%n][1])-(P[(i+1)%n][1]-P[i][1])*(P[(i+2)%n][0]-P[(i+1)%n][0])>=-1e-9 for i in range(n))
def ccw(P):
    P=[tuple(map(float,p)) for p in P];a=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]));return P if a>0 else P[::-1]
def rnd(P,r,n=4):
    """polygon with rounded corners (r: number or one per corner)"""
    P=ccw(P);m=len(P);o=[]
    for i in range(m):
        a,c,d=(np.array(P[j%m]) for j in(i-1,i,i+1));q=r[i] if hasattr(r,'__len__') else r;u,v=a-c,d-c;lu,lv=np.hypot(*u),np.hypot(*v);q=min(q,lu*.48,lv*.48)
        if q<1e-4 or n<1:o.append(tuple(c));continue
        p0,p1=c+u/lu*q,c+v/lv*q
        for k in range(n+1):t=k/n;o.append(tuple((1-t)**2*p0+2*t*(1-t)*c+t*t*p1))
    return o
def inset(P,d):
    P=ccw(P);m=len(P);o=[]
    for i in range(m):
        a,c,e=(np.array(P[j%m]) for j in(i-1,i,i+1));u=(c-a)/np.hypot(*(c-a));v=(e-c)/np.hypot(*(e-c));n0,n1=np.array((-u[1],u[0])),np.array((-v[1],v[0]));k=n0+n1;o.append(tuple(c+k*(2*d/max(k@k,.3))))
    return o
def circ(cx,cy,r,n=32,a0=0):return [(cx+r*math.cos(a0+2*math.pi*i/n),cy+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)]
def bar(p,q,w):
    """thin strip polygon along a line"""
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.hypot(*(q-p))*w/2;n=np.array((-d[1],d[0]));return ccw([p-n,q-n,q+n,p+n])
AX=dict(side=(1,2),front=(0,2),rear=(0,2),top=(0,1),wf=(6,2),wr=(7,2),scr=(7,6))
class Skin:
    """list of [vertex rows, material, patch]; a row = x,s,z, normal, and two chart coordinates: band: arc length from the front / rear centre; top: station, q (0 centre line, 1 rail, 2 belt)"""
    def __init__(s):s.F=[];s.R=[];s.bv=None
    def grid(s,P,A,B,tag,m):s.R.append((np.asarray(P,float),A,B,tag,m))
    def finish(s,crease=38):
        """mirror, weld, corner normals"""
        Q=[];T=[]
        for P,A,B,tag,m in s.R:
            I,J=P.shape[:2]
            for sg in(1,-1):
                for i in range(I-1):
                    for j in range(J-1):
                        k=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];k=k if sg>0 else k[::-1];v=np.array([[P[c][0]*sg,P[c][1],P[c][2],0,0,0,A[c]*(sg if tag=='b' else 1),B[c]*sg] for c in k]);e=[l for l in range(4) if np.abs(v[l,:3]-v[l-1,:3]).max()>1e-6]
                        if len(e)>2:Q.append([v[e],m,tag])
        N=[];D={}
        for f in Q:
            v=f[0][:,:3];n=np.cross(v[2]-v[0],(v[3] if len(v)>3 else v[1])-(v[1] if len(v)>3 else v[0]));n=n if len(v)>3 else np.cross(v[1]-v[0],v[2]-v[0]);l=np.linalg.norm(n);N.append(n)
        for i,f in enumerate(Q):
            for p in f[0]:D.setdefault(tuple(np.round(p[:3]*2000).astype(int)),[]).append(i)
        U=[n/max(np.linalg.norm(n),1e-12) for n in N];c=math.cos(math.radians(crease))
        for i,f in enumerate(Q):
            for p in f[0]:
                a=sum((N[j] for j in D[tuple(np.round(p[:3]*2000).astype(int))] if U[j]@U[i]>c),np.zeros(3));p[3:6]=a/max(np.linalg.norm(a),1e-12)
        s.F=[f for f,n in zip(Q,N) if np.linalg.norm(n)>1e-9];V_=[];G=[]
        for f in s.F:G.append(tuple(range(len(V_),len(V_)+len(f[0]))));V_+=[tuple(p[:3]) for p in f[0]]
        s.bv=BVHTree.FromPolygons(V_,G)
    def cut(s,pr,P,m=None,sym=False,x=0,sel=None,tag=None,only=None,hole=False):
        """give the part of the skin inside polygon P (projection pr) material m, or remove it (hole). x=+1/-1: that side only. only: act on faces of these materials"""
        if sym:
            r=s.cut(pr,P,m,False,x,sel,tag,only,hole);r2=s.cut(pr,[(-a,b) for a,b in P],m,False,x,sel,tag,only,hole);return r,r2
        P=ccw(P)
        if not convex(P):
            E=[]
            for t in tessellate_polygon([[V((*p,0)) for p in P]]):E+=s.cut(pr,[P[i] for i in t],m,False,x,sel,tag,only,hole) or []
            return E
        a,b=AX[pr];tag=tag or dict(wf='b',wr='b',scr='t').get(pr);C=np.array(P);lo,hi=C.min(0),C.max(0);D=np.roll(C,-1,0)-C;D/=np.maximum(np.hypot(D[:,0],D[:,1]),1e-12)[:,None];O=[];S=[]
        for f in s.F:
            v=f[0];q=v[:,(a,b)]
            if (tag and f[2]!=tag) or (only and f[1] not in only) or (q.max(0)<=lo+1e-7).any() or (q.min(0)>=hi-1e-7).any():O.append(f);continue
            n=v[:,3:6].mean(0);xc=v[:,0].mean()
            if (x and xc*x<0) or (sel and not sel(v,n)) or (not sel and ((pr=='side' and abs(n[0])<.3) or (pr=='front' and n[1]>-.2) or (pr=='rear' and n[1]<.2) or (pr=='top' and n[2]<.25))):O.append(f);continue
            cur=v;out=[]
            for c,d in zip(C,D):
                h=d[0]*(cur[:,b]-c[1])-d[1]*(cur[:,a]-c[0]);h[abs(h)<1e-7]=0
                if (h>=0).all():continue
                if (h<=0).all():cur=None;break
                I=[];X=[]
                for i in range(len(cur)):
                    j=(i+1)%len(cur);p,r=cur[i],cur[j]
                    if h[i]>=0:I.append(p)
                    if h[i]<=0:X.append(p)
                    if h[i]*h[j]<0:w=p+(r-p)*(h[i]/(h[i]-h[j]));I.append(w);X.append(w)
                if len(X)>2:out.append(np.array(X))
                cur=np.array(I)
            if cur is None or len(cur)<3:O.append(f);continue
            O+=[[o,f[1],f[2]] for o in out]
            if not hole:O.append([cur,m,f[2]])
            else:
                for i in range(len(cur)):
                    p,r=cur[i],cur[(i+1)%len(cur)]
                    if any(abs(d[0]*(p[b]-c[1])-d[1]*(p[a]-c[0]))<2e-6 and abs(d[0]*(r[b]-c[1])-d[1]*(r[a]-c[0]))<2e-6 for c,d in zip(C,D)):S.append((p[:3].copy(),r[:3].copy()))
        s.F=O;return S
    def ray(s,o,d):
        h=s.bv.ray_cast(V(o),V(d).normalized());return (h[0],h[1]) if h[0] else (None,None)
    def sx(s,y,z,sg=1):
        """x of the side at (s,z)"""
        h=s.ray((3*sg,y,z),(-sg,0,0))[0];return h.x if h else None
def walls(b,S,off,m,smooth=True):
    """reveal of a hole: from its border segments to border+off (vector or function)"""
    g=off if callable(off) else (lambda p:p+np.array(off,float))
    for p,q in S:b.face([p,q,g(q),g(p)],m,None,smooth)
def skin(Lv,rows,Sf,Sr,L,det,m,sadd=(),ns=None,hz=.2,crease=None):
    """Lv: levels bottom..belt (W,F,R,nf,nr,ztable, taper); rows: top patch table (Es, Rfx, Rs, Rz, Cs, Cz, r, bulge)"""
    nf,ns_,nv,ng,nc,nt=dict([(3,(30,46,4,9,5,12)),(2,(24,34,3,7,4,9)),(1,(5,5,1,1,1,2)),(0,(2,3,1,1,1,1))])[det];ns_=ns or ns_
    S=np.unique(np.round(np.r_[np.linspace(Sf,Sr,ns_+1),[q for q in sadd if Sf<q<Sr]],4))
    if det<2 and len(sadd):S=np.unique(np.r_[Sf,[q for q in sadd if Sf<q<Sr],Sr])
    keep=[S[0]]
    for q in S[1:]:
        if q-keep[-1]>.012:keep.append(q)
    S=np.array(keep);C=[]
    for W,F,R,n0,n1,zt,tp in Lv:
        a=corner(W,Sf-F,n0,nf);a[:,1]+=F;c=corner(W,R-Sr,n1,nf);c[:,1]=R-c[:,1];q=np.r_[a[:-1],np.c_[np.full(len(S),W),S],c[::-1][1:]];q[:,0]*=1-tp*np.clip(abs(q[:,1]-L/2)/(L/2),0,1)**2;C.append(np.c_[q,lin(zt,q[:,1],hz)[:,0]])
    C=np.array(C)                                                     # level, sample, xyz
    ref=C[len(C)//2];u=np.r_[0,np.cumsum(np.hypot(*np.diff(ref[:,:2],axis=0).T))];n=len(u);O=[]
    for i in range(n):                                                # smooth between the levels
        Z=np.arange(len(C));t=np.linspace(0,len(C)-1,(len(C)-1)*nv+1)
        if crease and det>1:t=np.sort(np.r_[t,crease-.09,crease+.09])
        if det>1:O.append(np.array([lin(np.c_[Z,C[:,i]],q,min(.42,max(abs(q-crease),.001)) if crease else .42)[0] for q in t]))
        else:O.append(np.array([[np.interp(q,Z,C[:,i,c]) for c in range(3)] for q in t]))
        O[-1][0]=C[0,i];O[-1][-1]=C[-1,i]
    P=np.array(O);U=np.repeat(u[:,None],P.shape[1],1);k=Skin();k.grid(P,U,u[-1]-U,'b',m);k.U=u[-1];k.S=ref[:,1]
    E=P[:,-1];r=lin(rows,E[:,1],.07 if det>1 else 0);T=[];A=[];Q=[]
    for e,(fx,Rs,Rz,Cs,Cz,rr,bu) in zip(E,r):
        Rr=np.array((e[0]*fx,Rs,Rz));l=np.linalg.norm(e-Rr);ce=np.array((0,Cs,Cz));w=Rr[0];d=min(rr,l*.45,w*.45)
        para=lambda x:np.array((x,Rs+(Cs-Rs)*(1-(x/max(w,1e-9))**2),Rz+(Cz-Rz)*(1-(x/max(w,1e-9))**2)))
        a=Rr+(e-Rr)*(d/max(l,1e-9));c=para(w-d);pts=[];qs=[]
        for t in np.linspace(0,1,ng+1):p=e+(a-e)*t;p=p+np.array((bu*4*t*(1-t),0,0));pts.append(p);qs.append(2-.95*t)
        for t in np.linspace(0,1,nc+1)[1:]:pts.append((1-t)**2*a+2*t*(1-t)*Rr+t*t*c);qs.append(1.05-(1.05-(w-d)/max(w,1e-9))*t if w>1e-6 else 1.05-t)
        for t in np.linspace(0,1,nt+1)[1:]:pts.append(para((w-d)*(1-t)));qs.append((w-d)/max(w,1e-9)*(1-t) if w>1e-6 else 0)
        T.append(pts);Q.append(qs);A.append([e[1]]*len(pts))
    k.grid(np.array(T),np.array(A),np.array(Q),'t',m);k.lev=C;k.edge=E;k.finish();return k
# ---------------------------------------------------------------- output
def emit(name,k,b,dy,lod,fix=None):
    """skin + detail builder -> one object with exact normals"""
    F=[(f[0][:,:3],f[0][:,3:6],f[1]) for f in (k.F if k else [])]
    if k is not None and lod>1:F=[(p,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9),m) for p,n,m in F]
    vv=np.array(b.v) if b.v else np.zeros((0,3));D={};N=[];cs=math.cos(math.radians(48))
    for f in b.f:
        v=vv[list(f)];n=np.zeros(3)
        for i in range(1,len(v)-1):n+=np.cross(v[i]-v[0],v[i+1]-v[0])
        N.append(n)
    for i,f in enumerate(b.f):
        if b.sm[i]:
            for j in f:D.setdefault(tuple(np.round(vv[j]*4000).astype(int)),[]).append(i)
    U=[n/max(np.linalg.norm(n),1e-15) for n in N]
    for i,f in enumerate(b.f):
        v=vv[list(f)];n=np.repeat(U[i][None],len(v),0)
        if b.sm[i]:
            for c,j in enumerate(f):a=sum((N[q] for q in D[tuple(np.round(vv[j]*4000).astype(int))] if U[q]@U[i]>cs),np.zeros(3));n[c]=a/max(np.linalg.norm(a),1e-15)
        F.append((v,n,b.mats[b.m[i]]))
    ix={};VV=[];FF=[];NN=[];MM=[];ms=[]
    for p,n,m in F:
        g=[];h=[]
        for a,c in zip(p,n):
            q=tuple(np.round(a*3000).astype(int));i=ix.get(q)
            if i is None:i=ix[q]=len(VV);VV.append(a)
            if i not in g:g.append(i);h.append(c)
        if len(g)<3:continue
        w=np.array([VV[i] for i in g]);ar=np.zeros(3)
        for i in range(1,len(w)-1):ar+=np.cross(w[i]-w[0],w[i+1]-w[0])
        if np.linalg.norm(ar)<1.3e-6:continue
        if m not in ms:ms.append(m)
        FF.append(g);NN.append(h);MM.append(ms.index(m))
    if lod>1:                                                         # close T junctions left by the cuts
        E={}
        for g in FF:
            for i in range(len(g)):e=(g[i],g[(i+1)%len(g)]);k_=(min(e),max(e));E[k_]=E.get(k_,0)+1
        bd=[e for e,c in E.items() if c==1];bv=sorted({i for e in bd for i in e});X=np.array([VV[i] for i in bv]);ins={}
        for e in bd:
            a,c=VV[e[0]],VV[e[1]];d=c-a;l=np.linalg.norm(d)
            if l<.002:continue
            t=(X-a)@d/l/l;h=np.linalg.norm(X-a-t[:,None]*d,axis=1);w=np.where((h<2.5e-4)&(t>1e-3)&(t<1-1e-3))[0]
            if len(w):ins[e]=[(t[i],bv[i]) for i in w[np.argsort(t[w])]]
        for q,g in enumerate(FF):
            if not any((min(g[i],g[i-1]),max(g[i],g[i-1])) in ins for i in range(len(g))):continue
            G=[];H=[];n=len(g)
            for i in range(n):
                j=(i+1)%n;G.append(g[i]);H.append(NN[q][i]);l=ins.get((min(g[i],g[j]),max(g[i],g[j])))
                if l:
                    for t,vx in (l if g[i]<g[j] else [(1-t,x) for t,x in l[::-1]]):
                        if vx not in g and vx not in G:G.append(vx);H.append(NN[q][i]*(1-t)+NN[q][j]*t)
            FF[q]=G;NN[q]=H
    me=bpy.data.meshes.new(name);me.from_pydata([(p[0],p[1]-dy,p[2]) for p in VV],[],FF)
    for m in ms:
        t=mat(m);me.materials.append(t)
        if m in PAINT:c=t.node_tree.nodes['Principled BSDF'].inputs;c['Coat Weight'].default_value=.8;c['Coat Roughness'].default_value=.03
    me.polygons.foreach_set('material_index',MM);me.polygons.foreach_set('use_smooth',[True]*len(FF));l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',[c for g in FF for i in g for c in(VV[i][1],VV[i][2])]);me.update()
    me.normals_split_custom_set([tuple(c/max(np.linalg.norm(c),1e-9)) for h in NN for c in h]);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
def loft(b,R,m,cap=True,smooth=True):
    """rings of equal length, each CCW seen against the travel direction reversed (outward = right-hand)"""
    for A,C in zip(R,R[1:]):
        n=len(A)
        for i in range(n):j=(i+1)%n;b.face([A[i],A[j],C[j],C[i]],m,None,smooth)
    if cap:b.face(R[0][::-1],m);b.face(R[-1],m)
def pipe(b,pts,r,m,seg=8,cap=True):
    P=[V(p) for p in pts];n=len(P);u=None;R=[];t0=None
    for i in range(n):
        t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized();u=t.orthogonal().normalized() if u is None else (t0.rotation_difference(t)@u);t0=t;w=t.cross(u).normalized();R.append([P[i]+(u*math.cos(2*math.pi*j/seg)+w*math.sin(2*math.pi*j/seg))*r for j in range(seg)])
    loft(b,R,m,cap)
def lath(b,c,axis,prof,m,seg,smooth=True):
    q=V(axis).to_track_quat('Z','Y').to_matrix().to_4x4();b.push(Matrix.Translation(c)@q)
    if len(prof) and isinstance(prof[0][0],(int,float)):prof=[(prof,m)]
    for p,mm in prof:b.lathe(p,mm,seg,smooth=smooth)
    b.pop()
def wheel(b,x,y,r,w,sg,lod,style='alloy5',rim=None,wide=None):
    """wheel with its outer face at |x|; axis along x; sg side"""
    rr=rim or r*.70;c=(x-sg*w,y,r);q=V((sg,0,0)).to_track_quat('Z','Y').to_matrix().to_4x4();ma='v_steel' if style=='steel' else 'v_alloy'
    if lod==0:
        n=8;p=[(y+r*math.cos(math.pi*(2*i+1)/n),r/math.cos(math.pi/n)*0+r+r*math.sin(math.pi*(2*i+1)/n)) for i in range(n)];z0=min(h for _,h in p);p=[(a,h-z0*0) for a,h in p]
        f=[(x,a,max(h-(r-r*math.cos(math.pi/n))*(1 if h<r else 0),0)) for a,h in p];b.face(f if sg>0 else f[::-1],'v_tyre')
        i=[(x+sg*.004,y+rr*.9*math.cos(2*math.pi*i/4+.785),r+rr*.9*math.sin(2*math.pi*i/4+.785)) for i in range(4)];b.face(i if sg>0 else i[::-1],ma)
        for a,h in((3,4),(4,5),(5,6),(6,7)):
            if h in(5,6):e=[f[a],f[h]];g=[(x-sg*w,*p[1:]) for p in e];t=[e[0],g[0],g[1],e[1]];b.face(t if sg>0 else t[::-1],'v_tyre')
        return
    b.push(Matrix.Translation(c)@q);sh=r*.955
    if lod==1:
        n=12;b.lathe([(r*.985,0),(r,w*.85),(rr,w)],'v_tyre',n);b.lathe([(rr,w),(rr*.86,w*.86)],ma,n)
        b.face([(rr*.86*math.cos(2*math.pi*i/n),rr*.86*math.sin(2*math.pi*i/n),w*.86) for i in range(n)],'v_alloydark')
        for i in range(5):
            a=2*math.pi*(i+.25)/5;d=V((math.cos(a),math.sin(a),0));e=V((-d.y,d.x,0));z=V((0,0,w*.9));b.face([d*rr*.93-e*rr*.10+z,d*rr*.93+e*rr*.10+z,e*rr*.2+z,-e*rr*.2+z],ma)
        b.pop();return
    n=40;t=[(rr*.98,0),(rr*1.05,.004),(sh,.010),(r*.99,.028),(r,.05)]
    for i in range(3):zc=w*(.26+.24*i);t+=[(r,zc-.004),(r-.008,zc-.003),(r-.008,zc+.003),(r,zc+.004)]
    t+=[(r,w-.05),(r*.99,w-.028),(sh,w-.009),(rr*1.12,w-.001),(rr*1.07,w-.004),(rr*1.04,w-.004),(rr*1.02,w-.008)];b.lathe(t,'v_tyre',n)
    b.lathe([(rr*1.02,w-.008),(rr*1.01,w-.002),(rr*.965,w-.003),(rr*.94,w-.018),(rr*.92,w*.55),(rr*.90,.02)],ma,n)
    b.lathe([(rr*.90,w*.30),(rr*.62,w*.32),(rr*.60,w*.40),(rr*.30,w*.42),(0,w*.42)],'v_under',24);b.lathe([(rr*.66,w*.34),(rr*.66,w*.40),(rr*.38,w*.40)],'v_steel',32)
    if style=='steel':        # pressed steel disc with hand holes, bus and truck
        b.lathe([(rr*.93,w*.72),(rr*.80,w*.80),(rr*.62,w*.83),(rr*.45,w*.70),(rr*.40,w*.70)],ma,n);b.lathe([(rr*.40,w*.70),(rr*.38,w*.92),(rr*.30,w*1.0),(rr*.12,w*1.03),(0,w*1.03)],ma,24)
        for i in range(10):
            a=2*math.pi*i/10;d=V((math.cos(a),math.sin(a),0));e=V((-d.y,d.x,0));o=d*rr*.71+V((0,0,w*.822));b.face([o+(d*math.cos(j*math.pi/5)*rr*.075+e*math.sin(j*math.pi/5)*rr*.10)+V((0,0,-.0*j)) for j in range(10)],'v_under')
        for i in range(6):a=2*math.pi*(i+.5)/6;b.at(rr*.50*math.cos(a),rr*.50*math.sin(a),w*.72);b.lathe([(.017,0),(.017,.02),(.010,.032),(0,.032)],'v_chrome',6);b.pop()
    else:
        ns=dict(alloy5=5,alloy10=10,cover=9,aero=5)[style];dish=w-.022
        for i in range(ns):
            a=2*math.pi*(i+.25)/ns;d=V((math.cos(a),math.sin(a),0));e=V((-d.y,d.x,0))
            for off in ((-1,1) if style=='alloy5' else (0,)):
                w0,w1=dict(alloy5=(.052,.075),alloy10=(.085,.075),cover=(.13,.17),aero=(.20,.44))[style];R=[]
                for t in(0,.25,.6,.9,1):
                    rad=rr*(.16+.80*t);h=rr*(w0+(w1-w0)*t);ce=d*rad+e*(off*rr*(.075+.10*t));z=dish-.016*math.sin(math.pi*t)-.006*(1-t);dp=.024
                    R.append([ce-e*h+V((0,0,z-dp)),ce+e*h+V((0,0,z-dp)),ce+e*h+V((0,0,z-.004)),ce+e*h*.8+V((0,0,z)),ce-e*h*.8+V((0,0,z)),ce-e*h+V((0,0,z-.004))])
                loft(b,[q[::-1] for q in R] if (R[0][1]-R[0][0]).cross(R[0][2]-R[0][1]).dot(d)<0 else R,ma if not(style=='alloy10' and i%2) else 'v_alloydark',smooth=False)
        b.lathe([(rr*.25,w*.45),(rr*.25,dish-.004),(rr*.22,dish),(rr*.14,dish+.002),(rr*.13,dish-.003),(0,dish-.001)],ma,24)
        for i in range(5):a=2*math.pi*(i+.75)/5;b.at(rr*.185*math.cos(a),rr*.185*math.sin(a),dish-.002);b.lathe([(.008,0),(.008,.004),(0,.004)],'v_alloydark',6);b.pop()
    b.pop()
def plate(b,k,z,front,lod,kind='blue',y=None,w=.44,h=.14):
    """number plate (no characters) standing just clear of the bumper"""
    o,n=k.ray((0,-5 if front else 20,z),(0,1 if front else -1,0));sg=-1 if front else 1;yy=(y if y is not None else o.y)+sg*.012;m='v_plate'+kind;w=.48 if kind=='green' else w
    q=lambda x0,x1,z0,z1,d,mm:b.face([(x0,yy+sg*d,z0),(x1,yy+sg*d,z0),(x1,yy+sg*d,z1),(x0,yy+sg*d,z1)][::1 if front else -1],mm)
    if lod<2:q(-w/2,w/2,z-h/2,z+h/2,0,m);return
    b.box(-w/2-.008,w/2+.008,yy-.010*sg,yy,z-h/2-.008,z+h/2+.008,'v_trim');q(-w/2,w/2,z-h/2,z+h/2,.0015,'v_platewhite' if kind in('blue','green') else 'v_gap')
    if kind=='green':q(-w/2+.005,w/2-.005,z-h/2+.005,z,.003,m);q(-w/2+.005,w/2-.005,z,z+h/2-.005,.003,'v_platemint')
    else:q(-w/2+.005,w/2-.005,z-h/2+.005,z+h/2-.005,.003,m)
def text(b,s,f,h,m,font=HEI,al='CENTER',sp=1.0,res=2,ix=0):
    """lettering laid on a surface: f(u,v)->xyz just above it"""
    try:fo=bpy.data.fonts.load(font,check_existing=True)
    except Exception:fo=bpy.data.fonts.load(HEI,check_existing=True)
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=fo;c.size=h;c.align_x=al;c.space_character=sp;c.resolution_u=res;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o)
    P=[tuple(v.co) for v in me.vertices];G=[(tuple(p.vertices),p.normal.z) for p in me.polygons];bpy.data.objects.remove(o);bpy.data.meshes.remove(me);bpy.data.curves.remove(c)
    for g,z in G:
        q=[V(f(P[i][0],P[i][1])) for i in g];b.face(q if z>0 else q[::-1],m)
def arches(k,b,A,R,depth,lod,floor=.2,m='v_under',flare=None,zc=None):
    """wheel arches at stations A: hole, liner, inner wall"""
    n={2:40,1:10}[lod]
    for a in A:
        for sg in(1,-1):
            S=k.cut('side',circ(a,zc or R[0],R[1],n,math.pi/n),None,x=sg,hole=True);xi=depth*sg
            xw=max((abs(p[0]) for e in S for p in e),default=.9)
            if lod>1:walls(b,S,lambda p:np.array((p[0]-sg*.018,p[1],p[2])),flare or m);S=[(np.array((p[0]-sg*.018,p[1],p[2])),np.array((q[0]-sg*.018,q[1],q[2]))) for p,q in S]
            walls(b,S,lambda p:np.array((xi,p[1],p[2])),m)
            c=[(xi,y,max(z,floor)) for y,z in circ(a,zc or R[0],R[1],n,math.pi/n)];b.fill(c if sg>0 else c[::-1],m)
def floor(k,b,A,r,xi,zf,lod,zc):
    """dark underside following the sill line, narrow between the wheels"""
    C=k.lev[0];h=math.sqrt(max(r*r-(zc-zf)**2,1e-6));Y=[(p[1],p[0],p[2]) for p in C];e=[]
    for (y0,x0,z0),(y1,x1,z1) in zip(Y,Y[1:]):
        if y1-y0<1e-5:continue
        T=[0]+sorted((q-y0)/(y1-y0) for a in A for q in(a-h,a+h) if y0<q<y1)+[1]
        for t0,t1 in zip(T,T[1:]):
            ym=y0+(y1-y0)*(t0+t1)/2;inn=any(abs(ym-a)<h for a in A);g=lambda t:(min(x0+(x1-x0)*t,xi) if inn else x0+(x1-x0)*t,y0+(y1-y0)*t,z0+(z1-z0)*t);p,q=g(t0),g(t1);e.append((p,q))
            if lod>1 or inn==0 or 1:b.face([(-p[0],p[1],p[2]),(-q[0],q[1],q[2]),q,p],'v_under')
def mirror(b,k,s,z,paint,lod,sg,sc=1.0):
    x=k.sx(s,z,sg)
    if x is None:x=.75*sg
    if lod==1:
        c=(x+sg*.13*sc,s-.03,z+.06*sc);b.box(c[0]-.09*sc,c[0]+.09*sc,c[1]-.04,c[1]+.05,c[2]-.055*sc,c[2]+.06*sc,paint,'b');return
    R=[]
    for t,w,h,dz in((-.095,.20,.20,0),(-.085,.55,.52,0),(-.055,.84,.80,.002),(-.01,.97,.96,.004),(.035,1.0,1.0,.004),(.050,.98,.98,.004)):
        R.append([(x+sg*(.145*sc+.105*sc*w*math.copysign(abs(math.cos(a))**.72,math.cos(a))),s+t*sc,z+.075*sc+dz+.068*sc*h*math.copysign(abs(math.sin(a))**.75,math.sin(a))-.012*(1-w)) for a in np.linspace(0,2*math.pi,25)[:-1]])
    R=[r if sg<0 else r[::-1] for r in R];n=len(R[0])
    for A,C in zip(R,R[1:]):
        for i in range(n):
            j=(i+1)%n;zz=(A[i][2]+A[j][2])/2;b.face([A[j],A[i],C[i],C[j]][::-1],paint if zz>z+.075*sc-.035*sc else 'v_trim',None,True)
    b.face(R[0],paint);c=np.mean(R[-1],0);I=[tuple(c+(np.array(p)-c)*.9) for p in R[-1]]
    for i in range(n):j=(i+1)%n;b.face([R[-1][i],R[-1][j],I[j],I[i]],'v_trim')
    b.face([(p[0],p[1]-.003,p[2]) for p in I],'v_chrome')
    q=[V((x-sg*.02,s-.035,z-.01)),V((x-sg*.02,s+.045,z-.01)),V((x-sg*.02,s+.045,z+.028)),V((x-sg*.02,s-.035,z+.028))];w=[V((x+sg*.09*sc,s-.03,z+.022)),V((x+sg*.09*sc,s+.03,z+.022)),V((x+sg*.09*sc,s+.03,z+.052)),V((x+sg*.09*sc,s-.03,z+.052))]
    loft(b,[q,w] if sg>0 else [q[::-1],w[::-1]],'v_trim')
def handle(b,k,s,z,sg,m,l=.20):
    """pull handle: raised bar over a small dark cup"""
    P=[]
    for t in np.linspace(0,1,9):
        y=s-l/2+l*t;x=k.sx(y,z,sg);d=.012+.020*min(1,6*min(t,1-t));P.append((x+sg*d,y,z+.004*math.sin(math.pi*t)))
    R=[[(p[0]+sg*.008*math.cos(a),p[1],p[2]+.013*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]] for p in P];loft(b,R if sg<0 else [r[::-1] for r in R],m)
def wiper(b,k,pts,up=.012,blade=True):
    P=[]
    for x,s in pts:
        o,n=k.ray((x,s,6),(0,0,-1));P.append(o+n*up)
    pipe(b,P[:2]+[P[1]+(P[2]-P[1])*.35],.006,'v_trim',5)
    Q=[P[1]+(P[2]-P[1])*t for t in np.linspace(0,1,6)];R=[]
    for q in Q:
        o,n=k.ray((q.x,q.y,6),(0,0,-1));R.append(o+n*.008)
    pipe(b,R,.0065,'v_trim',5)
# ---------------------------------------------------------------- passenger cars
def car(name,C,paint,lod,plate_='blue'):
    """C: dict of one body style"""
    L=C['L'];b=B(name);tr,tw=C['tyre'];ar=C.get('arch',tr+.045);A=C['ax'];zc=C.get('zc',tr+.012);h=math.sqrt(ar*ar-(zc-.2)**2)
    if lod==0:return car0(name,C,paint,plate_)
    sadd=[q for a in A for q in(a-h,a+h)]+list(C.get('knots',())) if lod==2 else list(C['knots1']);k=skin(C['lev'],C['rows'],C['Sf'],C['Sr'],L,2 if lod==2 else 1,paint,sadd,crease=C.get('crease'))
    C['cuts'](k,b,lod,paint);arches(k,b,A,(zc,ar),C['lev'][2][0]-.30,lod,m='v_under');floor(k,b,A,ar,C['lev'][2][0]-.30,.2,lod,zc)
    xo=C['lev'][2][0]-C.get('tuck',.022)
    for a in A:
        for sg in(1,-1):wheel(b,sg*xo,a,tr,tw,sg,lod,C['wheel'])
    plate(b,k,C['pz'][0],True,lod,plate_);plate(b,k,C['pz'][1],False,lod,plate_)
    for sg in(1,-1):mirror(b,k,C['mir'][0],C['mir'][1],paint,lod,sg)
    if lod>1:
        for sg in(1,-1):
            for s,z in C['hand']:handle(b,k,s,z,sg,C.get('hm') or paint)
        for w in C['wip']:wiper(b,k,w)
    return emit(name,k,b,L/2,lod)
def car0(name,C,paint,plate_):
    """under 200 triangles: 3 lines round the body and flat colours"""
    L=C['L'];b=B(name);W,F,R=C['lev'][2][:3];zb=.24;e=C['lev'][-1];st=C['st0'];r=lin(C['rows'],[q[0] for q in st],.05);zE=lin(e[5],[q[0] for q in st],.1)[:,0];P=[]
    N=len(st)
    for i,((Es,xe,kind),(fx,Rs,Rz,Cs,Cz,_,_),z) in enumerate(zip(st,r,zE)):x=e[0]*xe;y=F if i==0 else F+.15 if i==1 else R-.10 if i==N-2 else R if i==N-1 else Es;P.append(((W*xe,y,zb),(x,Es,z),(x*fx,Rs,Rz),(0,Cs,Cz)))
    def q(p,m,sm=False):
        for sg in(1,-1):
            v=[(a[0]*sg,a[1],a[2]) for a in p];v=v if sg>0 else v[::-1];w=[a for i,a in enumerate(v) if (V(a)-V(v[i-1])).length>1e-3]
            if len(w)>2:b.face(w,m,None,sm)
    for i,(a,c) in enumerate(zip(P,P[1:])):
        k=st[i][2];q([a[0],c[0],c[1],a[1]],paint,True);q([a[1],c[1],c[2],a[2]],'v_glass' if k in('g','ws') else paint);q([a[2],c[2],c[3],a[3]],'v_glass' if k in('ws','rs') else paint,True)
    def end(x,z,rear):                                                # point just clear of the nose or tail
        c,d=(P[-1],P[-2]) if rear else (P[0],P[1]);t=min(x/d[0][0],1);f=lambda p:p[0][1]+(p[1][1]-p[0][1])*(z-zb)/(p[1][2]-zb);return (x,f(c)+(f(d)-f(c))*t+(.012 if rear else -.012),z)
    for a in C['ax']:
        for sg in(1,-1):wheel(b,sg*(W+.004),a,C['tyre'][0]+.01,.22,sg,0)
    zl=C['lz'];x0,x1=W*.45,W*.835;z=zl[0];q([end(x0,z,0),end(x1,z,0),end(x1,z+.11,0),end(x0,z+.11,0)],'v_lamp');z=zl[1];q([end(x1,z,1),end(x0,z,1),end(x0,z+.14,1),end(x1,z+.14,1)],'v_lampred')
    n=.24 if plate_=='green' else .22;m='v_plate'+plate_
    def pl(n,z0,z1,m,rear):v=[(sg*n,end(0,z,rear)[1],z) for sg,z in((-1,z0),(1,z0),(1,z1),(-1,z1))];b.face(v[::-1] if rear else v,m)
    pl(n,C['pz'][0]-.07,C['pz'][0]+.07,m,0);pl(n,C['pz'][1]-.07,C['pz'][1]+.07,m,1)
    if plate_=='blue':x=W*.40;z=zl[0]-.02;q([end(0,z,0),end(x,z,0),end(x,z+.12,0),end(0,z+.12,0)],'v_trim')
    return emit(name,None,b,L/2,0)
def slots(k,b,pr,P,lod,depth=.05,bars=0,bm='v_trim',back='v_gap',x=0,ax=1,vert=0,bw=.012):
    """recess with a dark back and horizontal bars (grilles, intakes)"""
    if lod<2:k.cut(pr,P,back,x=x);return
    S=k.cut(pr,P,None,x=x,hole=True)
    if not S:return
    sg=1 if pr in('front','wf') else -1;walls(b,S,(0,sg*depth,0),back);yb=[p for e in S for p in e];ym=max(p[1]*sg for p in yb)*sg+sg*(depth+.02);xs=[p[0] for p in yb];zs=[p[2] for p in yb];x0,x1,z0,z1=min(xs),max(xs),min(zs),max(zs)
    q=[(x0,ym,z0),(x1,ym,z0),(x1,ym,z1),(x0,ym,z1)];b.face(q if sg>0 else q[::-1],back)
    pts=np.array(yb)
    def lim(z):
        X=[]
        for p,q in S:
            if (p[2]-z)*(q[2]-z)<=0 and abs(p[2]-q[2])>1e-9:X.append(p+(q-p)*((z-p[2])/(q[2]-p[2])))
        return sorted(X,key=lambda v:v[0])
    H=Skin();
    for i in range(bars):
        z=z0+(z1-z0)*(i+.5)/bars;X=lim(z)
        if len(X)<2:continue
        a,c=X[0],X[-1];n=12;R=[]
        for t in np.linspace(0,1,n+1):
            xx=a[0]+(c[0]-a[0])*t;h=k.ray((xx,-5 if sg>0 else 20,z),(0,sg,0))[0];y=(h.y if h else a[1])+sg*.010;R.append([(xx,y,z-bw/2),(xx,y+sg*.022,z-bw/2),(xx,y+sg*.022,z+bw/2),(xx,y,z+bw/2)])
        loft(b,R if sg>0 else [r[::-1] for r in R],bm)
def seam(k,pr,pts,w=.007,m='v_gap',**kw):
    for p,q in zip(pts,pts[1:]):k.cut(pr,bar(p,q,w),m,**kw)
def lamp_front(k,b,lod,P,drl,proj=((.62,.665),(.80,.668)),r=.036):
    """headlamp: dark bezel, clear lens, projector units, light strip"""
    k.cut('wf',P,'v_lampin' if lod>1 else 'v_lamp',sym=True)
    if lod<2:return
    k.cut('wf',inset(P,.007),'v_lamp',sym=True)
    I=inset(P,.022)
    k.cut('wf',I,'v_lampin',sym=True)
    for u,z in proj:
        for q,m in((r*1.22,'v_chrome'),(r,'v_glass2'),(r*.5,'v_lamp')):k.cut('wf',circ(u,z,q,14),m,sym=True)
    for d in drl:k.cut('wf',d,'v_led',sym=True)
def lamp_rear(k,lod,P,strips=(),amber=(),white=()):
    k.cut('wr',P,'v_lampred2' if lod>1 else 'v_lampred',sym=True)
    if lod<2:return
    k.cut('wr',inset(P,.010),'v_lampred',sym=True)
    for L,m in((strips,'v_lampred2'),(amber,'v_amber'),(white,'v_lamp')):
        for d in L:k.cut('wr',d,m,sym=True)
def quad(x0,x1,z0,z1):return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
from collections import OrderedDict as OD
def body_cuts(W):
    """W: options -> cut function (same work for every passenger car; shapes come from the options)"""
    def f(k,b,lod,paint):
        hi=lod>1;D=W['dlo'];C=W['C']                                  # window outline in side view, front bottom first, CCW
        if W.get('clad'):
            z=W['clad'];k.cut('side',[(-1,-1),(9,-1),(9,z),(-1,z)],'v_trim',tag='b')
            k.cut('wf',[(-1.6,-1),(1.6,-1),(1.6,z),(-1.6,z)],'v_trim');k.cut('wr',[(-1.6,-1),(1.6,-1),(1.6,z+W.get('cladr',.1)),(-1.6,z+W.get('cladr',.1))],'v_trim')
            for a in C['ax']:k.cut('side',circ(a,C.get('zc',C['tyre'][0]+.012),C.get('arch',.4)+.055,32 if hi else 10,math.pi/10),'v_trim',tag='b')
        if hi:
            dr=W['dr'];k.cut('side',rnd(inset(D,-.016),dr,4),W.get('surr','v_chrome'),tag='t');k.cut('side',rnd(inset(D,-.004),dr,4),'v_gloss',tag='t');k.cut('side',rnd(inset(D,.012),[q*.8 for q in dr],4),'v_glass',tag='t')
        else:k.cut('side',W.get('dlo1',D),'v_glass',tag='t')
        for a,c,w in W['pil'][:None if hi else 1]:k.cut('side',bar(a,c,w),W.get('pilm','v_gloss'),tag='t',only=('v_glass',))
        a,c,q0,q1=W['ws'];
        if hi:
            k.cut('scr',rnd([(-q0,a),(q0,a),(q1,c),(-q1,c)],.06,4),'v_gloss');k.cut('scr',rnd([(-q0+.045,a+.05),(q0-.045,a+.05),(q1-.045,c-.035),(-q1+.045,c-.035)],.06,4),'v_glass')
            k.cut('scr',[(-.10,c-.12),(.10,c-.12),(.12,c-.03),(-.12,c-.03)],'v_gloss')
            k.cut('scr',rnd([(-.93,a-.075),(.93,a-.075),(.95,a-.006),(-.95,a-.006)],.02,2),'v_trim')
        else:k.cut('scr',[(-q0,a),(q0,a),(q1,c),(-q1,c)],'v_glass')
        a,c,q0,q1=W['rs']
        if hi:k.cut('scr',rnd([(-q0,a),(q0,a),(q1,c),(-q1,c)],.05,4),'v_gloss');k.cut('scr',rnd([(-q0+.04,a+.025),(q0-.04,a+.025),(q1-.04,c-.03),(-q1+.04,c-.03)],.05,4),'v_glass')
        else:k.cut('scr',[(-q0,a),(q0,a),(q1,c),(-q1,c)],'v_glass')
        W['face'](k,b,lod,paint,W)
        if not hi:return
        if W.get('roof'):
            a,c=W['roof'];k.cut('scr',rnd([(-.82,a),(.82,a),(.82,c),(-.82,c)],.05,3),'v_gloss');seam(k,'scr',[(-.82,(a+c)/2),(.82,(a+c)/2)],.008)
        for l in W['doors']:seam(k,'side',l,.0075)
        for l in W['hood']:
            seam(k,'scr',l,.009);seam(k,'scr',[(-q,z) for q,z in l],.009)
        s,z=W['fuel'];k.cut('side',rnd(quad(s-.08,s+.08,z-.08,z+.08),.03,3),'v_gap',x=1,only=(paint,));k.cut('side',rnd(quad(s-.074,s+.074,z-.074,z+.074),.026,3),paint,x=1)
        for l in W.get('strip',()):k.cut('side',l,W.get('stripm','v_trim'),tag='b')
    return f
def fogs(k,b,lod,P,bars=2):
    if lod<2:return
    for sg in(1,-1):slots(k,b,'front',[(x*sg,z) for x,z in P],lod,.045,bars,'v_trim',x=sg)
def rear_bumper(k,z,w=1.45):
    """bumper joint and reflectors"""
    seam(k,'wr',[(-w,z),(w,z)],.007)
def face_sedan(k,b,lod,paint,W):
    lamp_front(k,b,lod,[(.47,.635),(.80,.640),(1.12,.690),(1.32,.775),(1.12,.785),(.80,.768),(.47,.752)],[[(.49,.644),(.80,.650),(.80,.662),(.49,.656)],[(.80,.650),(1.14,.704),(1.14,.716),(.80,.662)]],((.60,.703),(.77,.709)),.031)
    slots(k,b,'front',[(-.455,.60),(.455,.60),(.475,.752),(-.475,.752)] if W.get('grille')!='dark' else rnd([(-.47,.56),(.47,.56),(.50,.752),(-.50,.752)],.03),lod,.05,5 if W.get('grille')!='dark' else 7,'v_chrome' if W.get('grille')!='dark' else 'v_gloss',bw=.011)
    slots(k,b,'front',rnd([(-.52,.225),(.52,.225),(.46,.365),(-.46,.365)],.03,3 if lod>1 else 0),lod,.06,4,'v_trim',bw=.014)
    fogs(k,b,lod,[(.60,.27),(.82,.29),(.84,.41),(.68,.385)])
    lamp_rear(k,lod,[(.40,.830),(.74,.825),(1.12,.875),(1.17,.965),(.74,.968),(.40,.955)],[[(.42,.888),(1.10,.905),(1.10,.915),(.42,.898)]],[[(.76,.850),(1.06,.888),(1.06,.900),(.76,.876)]],[[(.44,.845),(.68,.842),(.68,.876),(.44,.876)]])
    if lod>1:
        k.cut('front',quad(-.45,.45,.208,.218),'v_chrome');k.cut('wr',[(-.28,.900),(.28,.900),(.28,.918),(-.28,.918)],'v_chrome')
        seam(k,'wr',[(-.62,.62),(.62,.62)],.008);seam(k,'wr',[(.62,.62),(.68,.83)],.008);seam(k,'wr',[(-.62,.62),(-.68,.83)],.008);k.cut('wr',rnd([(-.60,.25),(.60,.25),(.54,.40),(-.54,.40)],.03,3),'v_trim')
        k.cut('wr',rnd([(.62,.30),(.80,.31),(.79,.36),(.61,.36)],.02,3),'v_chrome',sym=True);k.cut('wr',rnd([(.635,.312),(.785,.32),(.778,.35),(.628,.35)],.015,3),'v_gap',sym=True);k.cut('wr',quad(.80,1.02,.46,.485),'v_lampred2',sym=True)
        seam(k,'wf',[(1.33,.76),(1.40,.60),(1.40,.45)],.006);seam(k,'wf',[(-1.33,.76),(-1.40,.60),(-1.40,.45)],.006);seam(k,'wr',[(1.13,.875),(1.18,.70),(1.18,.60),(1.30,.58)],.006);seam(k,'wr',[(-1.13,.875),(-1.18,.70),(-1.18,.60),(-1.30,.58)],.006)
        k.cut('side',[(1.33,.225),(3.22,.225),(3.22,.262),(1.33,.262)],'v_trim',tag='b')
SEDAN=dict(L=4.75,Sf=.92,Sr=4.02,tyre=(.335,.215),ax=(.90,3.63),arch=.368,wheel='alloy10',pz=(.485,.735),mir=(1.76,.985),crease=4,
 lev=[(.80,.11,4.62,3.0,3.0,[(0,.20),(.9,.19),(2.4,.19),(3.9,.20),(4.75,.26)],.02),(.880,.030,4.71,3.0,3.0,[(0,.27),(.9,.25),(2.4,.25),(3.9,.27),(4.75,.34)],.02),(.908,.0,4.75,2.9,3.0,[(0,.45),(.9,.45),(2.4,.46),(3.9,.48),(4.75,.55)],.02),
  (.905,.010,4.74,2.8,2.9,[(0,.62),(.9,.66),(2.4,.67),(3.9,.69),(4.75,.74)],.025),(.915,.035,4.72,2.8,2.8,[(0,.715),(.9,.80),(2.4,.835),(3.9,.87),(4.75,.93)],.03),(.866,.085,4.70,2.7,2.8,[(0,.800),(.5,.868),(1.4,.925),(2.4,.955),(3.9,1.00),(4.75,1.035)],.03)],
 rows=[(.085,.95,.085,.806,.085,.810,.03,0),(.24,.90,.24,.842,.22,.862,.05,0),(.6,.86,.6,.900,.55,.925,.08,0),(1.0,.86,1.0,.935,.92,.965,.08,0),(1.45,.93,1.47,.945,1.25,1.00,.06,0),(2.25,.675,2.32,1.380,2.08,1.430,.07,.012),(2.7,.675,2.72,1.412,2.62,1.468,.09,.016),(3.1,.67,3.1,1.405,3.1,1.466,.09,.016),(3.5,.66,3.5,1.360,3.5,1.422,.08,.014),(3.68,.665,3.72,1.31,3.70,1.38,.07,.012),
  (4.15,.86,4.24,1.055,4.28,1.115,.06,.006),(4.35,.91,4.37,1.045,4.40,1.09,.05,0),(4.58,.93,4.59,1.045,4.61,1.085,.05,0),(4.70,.95,4.70,1.035,4.70,1.05,.03,0)],
 knots=(1.45,2.25,2.72,3.5),knots1=(1.35,2.25,3.05,3.68),hand=[(2.58,.80),(3.48,.825)],wip=[((-.55,1.37),(-.40,1.40),(.10,1.36)),((.10,1.27),(.18,1.34),(.66,1.46))],
 st0=[(.02,0,'h'),(.18,.84,'h'),(.95,1,'h'),(1.45,1,'ws'),(2.25,1,'g'),(3.60,1,'rs'),(4.25,1,'b'),(4.66,.84,'b'),(4.74,0,'')],lz=(.64,.82),ly=(.0,.17,.0,.16))
SEDW=dict(C=SEDAN,dlo=[(1.72,.975),(3.80,1.018),(3.97,1.090),(3.66,1.255),(3.40,1.332),(3.05,1.362),(2.50,1.357),(2.30,1.322)],dr=(.02,.03,.06,.1,.1,.1,.1,.06),pil=[((2.74,.9),(2.70,1.4),.085),((3.55,.95),(3.50,1.4),.035),((1.97,.9),(1.97,1.4),.028)],ws=(1.50,2.21,.955,.92),rs=(3.72,4.19,.90,.93),face=face_sedan,
 doors=[[(1.52,.94),(1.47,.80),(1.47,.42),(1.50,.27)],[(2.76,.955),(2.76,.27)],[(1.50,.27),(3.20,.275)],[(3.20,.275),(3.30,.52),(3.42,.66),(3.62,.80),(3.72,.90),(3.72,1.0)]],hood=[[(.0,.17),(.88,.17)],[(.88,.17),(.90,.6),(.95,1.40)],[(.0,4.40),(.90,4.38)],[(.90,4.38),(.92,4.70)]],fuel=(3.98,.80))
SEDAN['cuts']=body_cuts(SEDW)
def _v(k,**o):
    d=dict(k);d.update(o);return d
ASSETS=OD()
# --- compact hatchback (the white one parked at the 学生区 arcade, ref/seats/student_arcade.jpg)
def face_hatch(k,b,lod,paint,W):
    ev=W.get('ev')
    if ev:                                                            # closed nose, light bar, slim lamps
        lamp_front(k,b,lod,[(.50,.700),(1.16,.735),(1.24,.785),(1.10,.80),(.50,.775)],[[(.52,.758),(1.08,.783),(1.08,.793),(.52,.770)]],((.64,.732),(.82,.742)),.024)
        k.cut('wf',quad(-.50,.50,.752,.768),'v_led' if lod>1 else 'v_lamp')
        slots(k,b,'front',rnd([(-.44,.235),(.44,.235),(.52,.40),(-.52,.40)],.05,3 if lod>1 else 0),lod,.06,4,'v_trim',bw=.014)
    else:                                                             # big lower trapezoid mouth, thin upper slot
        lamp_front(k,b,lod,[(.44,.665),(.80,.655),(1.12,.715),(1.36,.820),(1.10,.822),(.80,.775),(.44,.725)],[[(.46,.672),(.80,.664),(.80,.674),(.46,.682)]],((.66,.707),(.86,.722)),.030)
        slots(k,b,'front',[(-.43,.668),(.43,.668),(.43,.718),(-.43,.718)],lod,.04,2,'v_gloss',bw=.010)
        slots(k,b,'front',rnd([(-.56,.225),(.56,.225),(.40,.50),(-.40,.50)],.04,3 if lod>1 else 0),lod,.06,7,'v_trim',bw=.013)
    fogs(k,b,lod,[(.63,.27),(.78,.29),(.80,.44),(.70,.42)],1)
    if ev:
        lamp_rear(k,lod,[(-.02,.945),(.62,.945),(1.02,.93),(1.10,.985),(.62,1.03),(-.02,1.015)] if lod<2 else [(.0,.945),(.62,.945),(1.02,.93),(1.10,.985),(.62,1.03),(.0,1.015)],[[(.0,.975),(1.0,.965),(1.0,.980),(.0,.990)]])
    else:lamp_rear(k,lod,[(.50,.86),(.86,.80),(1.18,.90),(1.22,1.02),(.92,1.03),(.62,.96)],[],[[(.80,.86),(1.08,.93),(1.08,.955),(.80,.89)]],[[(.60,.875),(.76,.85),(.78,.89),(.66,.92)]])
    if lod>1:
        seam(k,'wr',[(-.60,.50),(.60,.50)],.008)
        for q in(1,-1):seam(k,'wr',[(q*.60,.50),(q*.66,.80),(q*.56,.94)],.008);seam(k,'wf',[(q*1.30,.80),(q*1.34,.60),(q*1.34,.45)],.006);seam(k,'wr',[(q*1.14,.88),(q*1.16,.62),(q*1.26,.60)],.006)
        k.cut('wr',rnd([(-.62,.25),(.62,.25),(.54,.40),(-.54,.40)],.03,3),'v_trim');k.cut('wr',quad(.72,.92,.44,.468),'v_lampred2',sym=True);k.cut('wr',quad(-.26,.26,.80,.822),'v_chrome' if not ev else 'v_gloss')
        k.cut('side',[(1.22,.225),(2.98,.225),(2.98,.265),(1.22,.265)],'v_trim',tag='b')
HATCH=dict(L=4.12,Sf=.84,Sr=3.42,tyre=(.305,.185),ax=(.80,3.34),arch=.342,wheel='alloy10',pz=(.42,.72),mir=(1.50,1.005),crease=4,tuck=.03,
 lev=[(.76,.10,4.00,2.9,2.9,[(0,.20),(.8,.19),(2,.19),(3.4,.20),(4.12,.28)],.02),(.835,.028,4.08,2.9,2.9,[(0,.27),(.8,.25),(2,.25),(3.4,.27),(4.12,.36)],.02),(.862,.0,4.12,2.7,2.8,[(0,.45),(.8,.46),(2,.47),(3.4,.50),(4.12,.56)],.02),
  (.860,.012,4.10,2.6,2.7,[(0,.62),(.8,.67),(2,.70),(3.4,.74),(4.12,.78)],.025),(.868,.045,4.06,2.5,2.6,[(0,.73),(.8,.82),(2,.87),(3.4,.93),(4.12,.98)],.03),(.822,.10,4.02,2.5,2.5,[(0,.815),(.5,.90),(1.2,.965),(2,1.00),(3.4,1.065),(4.12,1.09)],.03)],
 rows=[(.10,.95,.10,.82,.10,.825,.03,0),(.25,.90,.25,.868,.23,.888,.05,0),(.55,.86,.55,.940,.50,.965,.08,0),(.9,.86,.9,.985,.82,1.015,.08,0),(1.2,.93,1.22,.995,1.00,1.045,.06,0),(2.0,.70,2.08,1.425,1.82,1.468,.07,.012),(2.5,.70,2.52,1.448,2.42,1.502,.09,.016),(3.0,.69,3.0,1.435,3.0,1.495,.09,.016),(3.5,.68,3.52,1.395,3.58,1.455,.08,.012),(3.70,.68,3.72,1.36,3.80,1.425,.05,.01),
  (3.90,.86,3.92,1.13,3.97,1.16,.05,.004),(3.97,.93,3.98,1.10,4.00,1.115,.04,0),(4.02,.95,4.02,1.09,4.02,1.095,.03,0)],
 knots=(1.2,2.0,2.42,3.0,3.5,3.7,3.9),knots1=(1.2,2.0,2.8,3.4),hand=[(2.30,.85),(3.10,.885)],wip=[((-.50,1.12),(-.36,1.16),(.12,1.12)),((.10,1.03),(.18,1.10),(.60,1.21))],
 st0=[(.02,0,'h'),(.16,.84,'h'),(.86,1,'h'),(1.2,1,'ws'),(2.0,1,'g'),(3.62,1,'rs'),(3.95,1,'b'),(4.0,.84,'b'),(4.02,0,'')],lz=(.67,.86),ly=(.0,.16,.03,.2))
HATW=dict(C=HATCH,dlo=[(1.46,1.030),(3.40,1.105),(3.60,1.18),(3.52,1.30),(3.36,1.365),(2.8,1.400),(2.30,1.398),(2.06,1.355)],dr=(.02,.04,.06,.06,.1,.1,.1,.06),surr='v_gloss',pil=[((2.44,.95),(2.40,1.45),.085),((3.16,1.0),(3.14,1.45),.05),((1.72,.95),(1.72,1.45),.028)],ws=(1.25,1.96,.955,.92),rs=(3.72,3.93,.93,.95),face=face_hatch,
 doors=[[(1.27,.975),(1.22,.80),(1.22,.42),(1.25,.27)],[(2.46,1.01),(2.46,.27)],[(1.25,.27),(2.93,.275)],[(2.93,.275),(3.03,.52),(3.14,.66),(3.30,.80),(3.38,.90),(3.38,1.06)]],hood=[[(.0,.16),(.88,.16)],[(.88,.16),(.90,.6),(.95,1.15)]],fuel=(3.62,.72))
HATCH['cuts']=body_cuts(HATW);EVH=_v(HATCH,wheel='aero',lz=(.70,.92));EVH['cuts']=body_cuts(_v(HATW,C=EVH,ev=1,roof=(2.1,3.4)))
# --- SUV
def face_suv(k,b,lod,paint,W):
    lamp_front(k,b,lod,[(.50,.835),(.84,.835),(1.16,.880),(1.36,.955),(1.16,.975),(.84,.955),(.50,.935)],[[(.52,.915),(.84,.932),(1.18,.955),(1.18,.965),(.84,.943),(.52,.926)]],((.66,.880),(.85,.888)),.030)
    slots(k,b,'front',rnd([(-.42,.62),(.42,.62),(.49,.78),(.485,.94),(-.485,.94),(-.49,.78)],.02,2 if lod>1 else 0),lod,.06,6,'v_chrome' if W.get('chr') else 'v_gloss',bw=.018)
    slots(k,b,'front',rnd([(-.58,.31),(.58,.31),(.50,.45),(-.50,.45)],.03,3 if lod>1 else 0),lod,.06,3,'v_trim',bw=.016)
    fogs(k,b,lod,[(.66,.50),(.84,.51),(.86,.66),(.72,.64)],1)
    lamp_rear(k,lod,[(.42,.945),(.80,.935),(1.16,.98),(1.24,1.075),(.80,1.095),(.42,1.065)],[[(.44,.995),(1.12,1.01),(1.12,1.022),(.44,1.007)]],[[(.80,.955),(1.08,.99),(1.08,1.003),(.80,.980)]],[[(.46,.960),(.70,.955),(.70,.985),(.46,.987)]])
    if lod>1:
        seam(k,'wr',[(-.62,.68),(.62,.68)],.008)
        for q in(1,-1):seam(k,'wr',[(q*.62,.68),(q*.68,.94)],.008);seam(k,'wf',[(q*1.36,.93),(q*1.42,.78),(q*1.42,.70)],.006);seam(k,'wr',[(q*1.18,.98),(q*1.20,.78),(q*1.30,.76)],.006)
        k.cut('wr',rnd(quad(-.46,.46,.34,.42),.03,3),'v_alloy');k.cut('front',rnd(quad(-.40,.40,.265,.30),.012,2),'v_alloy');k.cut('wr',quad(-.30,.30,1.01,1.032),'v_chrome');k.cut('wr',quad(.82,1.04,.56,.588),'v_lampred2',sym=True)
        for q in(1,-1):
            P=[]
            for y in np.linspace(2.25,4.02,12):
                x=q*(.602-.012*abs(y-3)**2);h=k.ray((x,y,4),(0,0,-1))[0]
                if h:P.append((x,y,h.z+(.034 if .05<(y-2.25)/1.77<.95 else -.005)))
            pipe(b,P,.013,'v_alloy',8)
SUV=dict(L=4.65,Sf=.94,Sr=3.86,tyre=(.360,.225),ax=(.92,3.62),arch=.398,wheel='alloy5',pz=(.535,.80),mir=(1.70,1.115),crease=4,tuck=.03,
 lev=[(.83,.10,4.53,3.0,3.0,[(0,.26),(.9,.25),(2.4,.25),(3.8,.26),(4.65,.32)],.02),(.910,.028,4.61,3.0,3.0,[(0,.34),(.9,.33),(2.4,.33),(3.8,.35),(4.65,.42)],.02),(.935,.0,4.65,2.9,3.0,[(0,.55),(.9,.56),(2.4,.56),(3.8,.58),(4.65,.63)],.02),
  (.930,.010,4.64,2.8,2.9,[(0,.77),(.9,.80),(2.4,.81),(3.8,.83),(4.65,.88)],.025),(.940,.035,4.61,2.8,2.8,[(0,.90),(.9,.965),(2.4,.995),(3.8,1.02),(4.65,1.07)],.03),(.885,.085,4.56,2.7,2.7,[(0,.985),(.5,1.04),(1.3,1.075),(2.4,1.10),(3.8,1.15),(4.65,1.18)],.03)],
 rows=[(.085,.95,.085,.99,.085,.995,.03,0),(.24,.90,.24,1.022,.22,1.042,.05,0),(.6,.86,.6,1.075,.55,1.10,.08,0),(1.0,.86,1.0,1.095,.92,1.13,.08,0),(1.35,.93,1.37,1.095,1.13,1.155,.06,0),(2.1,.70,2.18,1.575,1.92,1.622,.07,.012),(2.6,.70,2.62,1.615,2.5,1.672,.09,.016),(3.3,.695,3.32,1.610,3.3,1.670,.09,.016),(3.9,.685,3.92,1.565,3.96,1.632,.08,.012),(4.12,.69,4.14,1.52,4.22,1.590,.05,.01),
  (4.38,.86,4.41,1.235,4.46,1.265,.05,.004),(4.48,.93,4.50,1.19,4.53,1.205,.04,0),(4.56,.95,4.56,1.175,4.56,1.18,.03,0)],
 knots=(1.35,2.1,2.6,3.3,3.9,4.12,4.38),knots1=(1.35,2.1,3.1,3.8),hand=[(2.55,.955),(3.42,.985)],hm='v_chrome',wip=[((-.55,1.27),(-.40,1.30),(.10,1.25)),((.10,1.16),(.18,1.23),(.66,1.36))],
 st0=[(.02,0,'h'),(.18,.84,'h'),(.97,1,'h'),(1.35,1,'ws'),(2.1,1,'g'),(4.05,1,'rs'),(4.45,1,'b'),(4.52,.84,'b'),(4.55,0,'')],lz=(.84,.98),ly=(.0,.17,.02,.18))
SUVW=dict(C=SUV,clad=.40,cladr=.17,dlo=[(1.62,1.125),(3.88,1.185),(4.10,1.27),(4.02,1.40),(3.84,1.495),(3.2,1.545),(2.45,1.542),(2.20,1.500)],dr=(.02,.04,.06,.08,.1,.1,.1,.06),pil=[((2.70,1.05),(2.66,1.6),.09),((3.56,1.05),(3.50,1.6),.08),((1.88,1.05),(1.88,1.6),.028)],ws=(1.40,2.06,.955,.92),rs=(4.15,4.43,.93,.95),face=face_suv,
 doors=[[(1.44,1.085),(1.40,.95),(1.40,.55),(1.43,.36)],[(2.74,1.11),(2.74,.36)],[(1.43,.36),(3.20,.365)],[(3.20,.365),(3.27,.60),(3.40,.76),(3.60,.92),(3.70,1.02),(3.70,1.14)]],hood=[[(.0,.15),(.90,.15)],[(.90,.15),(.91,.6),(.95,1.30)]],fuel=(3.98,.95))
SUV['cuts']=body_cuts(_v(SUVW,chr=1));SUV_B=_v(SUV,wheel='alloy10',hm=None);SUV_B['cuts']=body_cuts(_v(SUVW,C=SUV_B,surr='v_gloss',roof=(2.3,3.7)))
# --- white MPV / van
def face_van(k,b,lod,paint,W):
    lamp_front(k,b,lod,[(.52,.780),(.84,.775),(1.14,.835),(1.30,.940),(1.10,.950),(.84,.905),(.52,.885)],[[(.54,.790),(.84,.786),(.84,.797),(.54,.801)]],((.68,.842),(.87,.845)),.034)
    slots(k,b,'front',rnd([(-.46,.64),(.46,.64),(.505,.885),(-.505,.885)],.03,2 if lod>1 else 0),lod,.05,6,'v_chrome',bw=.013)
    slots(k,b,'front',rnd([(-.58,.265),(.58,.265),(.52,.43),(-.52,.43)],.03,3 if lod>1 else 0),lod,.06,4,'v_trim',bw=.014);fogs(k,b,lod,[(.66,.34),(.82,.35),(.84,.47),(.70,.46)],1)
    lamp_rear(k,lod,[(.62,.88),(.94,.89),(.97,1.10),(.90,1.30),(.70,1.30),(.66,1.10)],[],[[(.71,1.12),(.90,1.12),(.90,1.18),(.71,1.18)]],[[(.67,.94),(.90,.94),(.90,1.0),(.67,1.0)]])
    if lod>1:
        seam(k,'wr',[(-.66,.52),(.66,.52)],.008)
        for q in(1,-1):seam(k,'wr',[(q*.66,.52),(q*.66,1.10)],.008);seam(k,'wf',[(q*1.34,.92),(q*1.40,.72),(q*1.40,.62)],.006);seam(k,'wr',[(q*.97,.90),(q*1.0,.62),(q*1.12,.60)],.006);k.cut('side',bar((3.02,.965),(4.62,1.000),.016),'v_gap',x=q,tag='b')   # sliding door rail
        k.cut('wr',quad(-.42,.42,.93,.955),'v_chrome');k.cut('wr',quad(.70,.92,.44,.468),'v_lampred2',sym=True);k.cut('wr',rnd(quad(-.60,.60,.28,.36),.03,3),'v_trim')
VAN=dict(L=5.12,Sf=.96,Sr=4.45,tyre=(.335,.215),ax=(.97,4.03),arch=.374,wheel='alloy10',pz=(.545,.80),mir=(1.72,1.085),crease=4,tuck=.03,
 lev=[(.84,.10,5.00,3.0,3.6,[(0,.22),(.9,.21),(2.4,.21),(4.2,.22),(5.12,.28)],.02),(.910,.028,5.09,3.0,3.8,[(0,.29),(.9,.27),(2.4,.27),(4.2,.29),(5.12,.36)],.02),(.935,.0,5.12,2.9,3.8,[(0,.50),(.9,.50),(2.4,.51),(4.2,.52),(5.12,.58)],.015),
  (.932,.010,5.11,2.8,3.8,[(0,.71),(.9,.74),(2.4,.75),(4.2,.77),(5.12,.82)],.018),(.938,.045,5.10,2.7,3.7,[(0,.84),(.9,.90),(2.4,.93),(4.2,.96),(5.12,1.00)],.02),(.900,.11,5.08,2.6,3.6,[(0,.93),(.5,1.00),(1.3,1.045),(2.4,1.065),(4.2,1.085),(5.12,1.10)],.02)],
 rows=[(.11,.95,.11,.935,.11,.94,.03,0),(.26,.90,.26,.98,.24,1.005,.05,0),(.6,.87,.6,1.055,.55,1.085,.08,0),(.95,.88,.95,1.095,.86,1.135,.08,0),(1.20,.94,1.22,1.085,.98,1.18,.06,0),(2.1,.76,2.18,1.650,1.90,1.690,.08,.012),(2.7,.76,2.72,1.690,2.6,1.745,.10,.016),(3.6,.76,3.62,1.700,3.6,1.758,.10,.016),(4.5,.76,4.52,1.675,4.5,1.735,.10,.014),(4.80,.76,4.83,1.62,4.86,1.690,.07,.012),
  (5.00,.94,5.02,1.16,5.04,1.19,.05,.004),(5.05,.96,5.05,1.115,5.06,1.125,.03,0),(5.08,.97,5.08,1.10,5.08,1.105,.02,0)],
 knots=(1.2,2.1,2.6,3.6,4.5,4.8,5.0),knots1=(1.2,2.1,3.3,4.45),hand=[(2.62,.90),(3.08,.905)],hm='v_chrome',wip=[((-.60,1.13),(-.45,1.16),(.08,1.06)),((.08,1.03),(.18,1.08),(.70,1.22))],
 st0=[(.02,0,'h'),(.18,.84,'h'),(.92,1,'h'),(1.2,1,'ws'),(2.1,1,'g'),(4.72,1,'rs'),(5.0,1,'b'),(5.05,.84,'b'),(5.08,0,'')],lz=(.79,.95),ly=(.0,.17,.0,.10))
VANW=dict(C=VAN,dlo=[(1.60,1.085),(4.62,1.135),(4.80,1.22),(4.72,1.50),(4.58,1.59),(3.6,1.635),(2.50,1.625),(2.22,1.575)],dr=(.02,.05,.06,.08,.1,.1,.1,.06),pil=[((2.86,1.0),(2.80,1.7),.10),((3.96,1.0),(3.92,1.7),.09),((1.95,1.0),(1.95,1.7),.035)],ws=(1.25,2.05,.955,.92),rs=(4.83,5.02,.93,.95),face=face_van,
 doors=[[(1.56,1.06),(1.50,.90),(1.50,.50),(1.53,.30)],[(2.88,1.075),(2.88,.30)],[(1.53,.30),(3.55,.305)],[(3.55,.305),(3.56,.60),(3.66,.80),(3.98,.93),(3.98,1.09)]],hood=[[(.0,.17),(.88,.17)],[(.88,.17),(.90,.6),(.95,1.15)]],fuel=(4.42,.78))
VAN['cuts']=body_cuts(VANW)
SEDAN_B=_v(SEDAN,wheel='alloy5');SEDAN_B['cuts']=body_cuts(_v(SEDW,C=SEDAN_B,grille='dark',surr='v_gloss',roof=(2.35,3.45)))
for n_,B_,p_,q_ in(('white',SEDAN,'v_white','blue'),('black',SEDAN_B,'v_black','blue'),('silver',SEDAN,'v_silver','blue'),('blue',SEDAN_B,'v_blue','green'),('red',SEDAN,'v_red','blue')):ASSETS['car_sedan_'+n_]=(lambda n,B,p,q:lambda lod:car('car_sedan_'+n,B,p,lod,q))(n_,B_,p_,q_)
# ---------------------------------------------------------------- box bodies: campus bus, coach, truck cab
def boxskin(lev,L,Sf,Sr,lod,m,crown,sadd,k1=(),hz=.2,ends=None):
    """whole wall from the sill to the roof edge in one band; the roof is a low crown"""
    W,F,R=lev[-1][:3];z=lev[-1][5][0][1];Q=ends or [(F,z),(F+.35,z+crown),(R-.35,z+crown),(R,z)];rows=[(a,.93,a,z+(h-z)*.42,a,h,.05,0) for a,h in Q]
    return skin(lev,rows,Sf,Sr,L,2 if lod==2 else 1,m,sadd if lod==2 else k1,ns=40,hz=hz)
def on(k,sg,s0,z0,off=.004,al=1):
    """text frame on a side wall: u runs to the reader's right"""
    def f(u,v):
        y=s0+sg*u*al;x=k.sx(y,z0+v,sg);return (x+sg*off,y,z0+v)
    return f
def seal(b,k,sg,s0,z0,R,m='v_livery'):
    """round university seal: two rings, star, ring lettering, spokes"""
    f=on(k,sg,s0,z0,.0045)
    def ring(r0,r1,n=48):
        for i in range(n):
            a,c=2*math.pi*i/n,2*math.pi*(i+1)/n;b.face([f(r0*math.cos(a),r0*math.sin(a)),f(r1*math.cos(a),r1*math.sin(a)),f(r1*math.cos(c),r1*math.sin(c)),f(r0*math.cos(c),r0*math.sin(c))],m)
    ring(R*.95,R);ring(R*.60,R*.64);ring(R*.36,R*.39,32);star=[f(R*(.24 if i%2==0 else .095)*math.sin(math.pi*i/5),R*(.24 if i%2==0 else .095)*math.cos(math.pi*i/5)) for i in range(10)][::-1];b.fill(star,m)
    for T,a0,st,h in(('清華大學',58,-38.7,.26),('TSINGHUA UNIVERSITY 1911',-160-0,13.4,.17)):
        for i,c in enumerate(T):
            if c==' ':continue
            top=T[0]=='清';a=math.radians(a0+st*i+(90 if top else 0)-(58 if top else 0)) if top else math.radians(a0+st*i);r=R*(.70 if top else .87);q=a-math.pi/2 if top else a+math.pi/2;ca,sa=math.cos(q),math.sin(q)
            text(b,c,lambda u,v,a=a,r=r,ca=ca,sa=sa:f(r*math.cos(a)+u*ca-v*sa,r*math.sin(a)+u*sa+v*ca),R*h,m,SONG if top else HEI,res=1)
    for i in range(12):
        a=2*math.pi*i/12;d,e=(math.cos(a),math.sin(a)),(-math.sin(a),math.cos(a));g=lambda r,w:f(R*(d[0]*r+e[0]*w),R*(d[1]*r+e[1]*w));b.face([g(.43,-.035),g(.56,-.05),g(.56,.05),g(.43,.035)],m)
def pane(k,x,P,lod,curt=(),seats=(),r=.03,z0=1.6,z1=2.4,m='v_glass'):
    """window pane with drawn-back curtains and seat backs seen through the glass"""
    k.cut('side',rnd(P,r,3) if lod>1 else P,m,x=x,tag='b')
    if lod<2:return
    for a,c in curt:
        n=max(3,int(abs(c-a)/.028))
        for i in range(n):k.cut('side',quad(min(a,c)+abs(c-a)*(i+.12)/n,min(a,c)+abs(c-a)*(i+.70)/n,z0,z1),'v_curtain',x=x,tag='b',only=(m,))
    for s in seats:k.cut('side',rnd(quad(s-.15,s+.15,z0-.1,z0+.30),.05,3),'v_seat',x=x,tag='b',only=(m,))
def arch_lip(b,k,a,zc,r,mats,zf):
    for sg in(1,-1):
        P=[]
        for t in np.linspace(-.35,math.pi+.35,36):
            y,z=a+r*math.cos(t),zc+r*math.sin(t)
            if z<zf:continue
            x=k.sx(y,z,sg)
            if x:P.append((x+sg*.002,y,z))
        pipe(b,P,.014,mats,6)
def campus_bus(lod):
    n='campus_bus';L=6.96;W=1.09;b=B(n);A=(1.45,5.65);r,ar,zc=.385,.462,.39
    if lod==0:return bus0(n,L,W,2.62,A,.385,[.40,.92,1.56,2.45,2.62],[0,.06,.06,.56,.70],[(.8,0),(1,.42),(1,2.1),(1,5.35)],lambda i,j,y:'v_glass' if i==2 else ('v_gold' if y<2 else 'v_violet' if y<5.3 else 'v_lavender') if i==0 else ('v_violet' if y>5.3 else 'v_purple'),(3.25,5.6,.74,2.94),'v_plateyellow')
    lev=[(1.05,.12,6.88,4.2,5,[(0,.37),(7,.37)],.01),(1.085,.015,6.95,4.0,5,[(0,.50),(7,.50)],.01),(1.09,.0,6.96,3.8,5,[(0,.74),(7,.74)],.01),(1.09,.03,6.96,3.6,5,[(0,1.02),(7,1.02)],.01),(1.088,.085,6.95,3.4,5,[(0,1.25),(7,1.25)],.01),
      (1.07,.31,6.92,3.0,4.5,[(0,1.90),(7,1.90)],.01),(1.025,.56,6.86,2.8,4,[(0,2.44),(7,2.44)],.01),(.945,.72,6.76,2.6,3.5,[(0,2.605),(7,2.605)],.01)]
    if lod==1:lev=[lev[i] for i in(0,2,4,6,7)]
    h=math.sqrt(ar*ar-(zc-.37)**2);k=boxskin(lev,L,1.08,6.45,lod,'v_purple',.075,[q for a in A for q in(a-h,a+h)],(1.95,5.2))
    c=k.cut
    # livery
    c('side',quad(1.0,9,-1,.92),'v_violet');c('wf',quad(-1.75,1.75,-1,.92),'v_gold');c('side',[(.5,-1),(1.95,-1),(2.62,.92),(.5,.92)],'v_gold')
    c('side',[(1.40,.92),(2.40,.92),(2.40,1.44),(1.86,1.44)],'v_goldlight');c('side',quad(2.40,2.62,.92,1.44),'v_gold')
    c('side',[(4.90,-1),(9,-1),(9,.92),(5.33,.92)],'v_lavender');c('side',quad(5.36,9,.92,1.52),'v_violet');c('side',quad(6.0,9,1.52,3),'v_violet');c('wr',quad(-1.6,1.6,-1,.92),'v_lavender');c('wr',quad(-1.1,1.1,.92,3),'v_violet');c('scr',quad(-3,3,6.0,9),'v_violet')
    # side glass
    for x in(1,-1):
        band=[(6.62,1.54),(.66,1.54),(.80,2.05),(1.02,2.38),(1.22,2.46),(6.52,2.46)]
        c('side',rnd(band,.06,4) if lod>1 else band,'v_gloss',x=x,tag='b')
        pane(k,x,[(1.36,1.50),(.68,1.50),(.64,1.13),(.98,1.13)],lod);
        if lod>1:c('side',rnd(inset([(1.44,1.52),(.64,1.52),(.60,1.09),(.95,1.09)],0),.03,3),'v_gloss',x=x,tag='b');pane(k,x,[(1.36,1.50),(.70,1.50),(.66,1.13),(.98,1.13)],lod)
        P=[([(2.30,1.58),(.74,1.58),(.86,2.02),(1.06,2.34),(1.24,2.42),(2.30,2.42)],[(2.27,2.12),(.95,1.12)],[]),(quad(3.24,3.62,1.58,2.42),[(3.28,3.36)],[]),(quad(3.69,4.92,1.58,2.42),[(3.71,3.83),(4.78,4.90)],[4.02,4.62]),(quad(4.99,6.10,1.58,2.42),[(5.90,6.05)],[5.15,5.72]),([(6.17,1.58),(6.56,1.58),(6.50,2.42),(6.17,2.42)],[(6.40,6.50)],[])]
        P.append((quad(2.50,3.06,1.64,2.40),[(2.56,2.98)] if x<0 else [(2.94,3.04)],[] if x<0 else [2.72]))
        for q,cu,se in P[:None if lod>1 else 0]:pane(k,x,q,lod,cu,se)
        if lod==1:c('side',[(2.30,1.58),(.76,1.58),(1.2,2.42),(2.30,2.42)],'v_glass',x=x,tag='b',only=('v_gloss',));c('side',quad(3.24,6.5,1.58,2.42),'v_glass',x=x,tag='b',only=('v_gloss',));c('side',quad(2.50,3.06,1.62,2.42),'v_glass',x=x,tag='b',only=('v_gloss',))
        elif x<0 or 1:
            for l in([(3.76,1.62),(3.76,2.38)],[(5.55,1.62),(5.55,2.38)]):seam(k,'side',l,.022,'v_gloss',x=x,tag='b')
            for z in(2.12,):seam(k,'side',[(5.02,z),(6.07,z)],.018,'v_gloss',x=x,tag='b')
    # windscreen, back window
    c('wf',rnd([(-1.12,1.12),(1.12,1.12),(1.03,2.51),(-1.03,2.51)],.12,5) if lod>1 else [(-1.12,1.12),(1.12,1.12),(1.03,2.51),(-1.03,2.51)],'v_gloss')
    c('wf',rnd([(-1.08,1.29),(1.08,1.29),(1.0,2.41),(-1.0,2.41)],.08,4) if lod>1 else [(-1.08,1.29),(1.08,1.29),(1.0,2.41),(-1.0,2.41)],'v_glass')
    if lod>1:c('wf',quad(-1.0,1.0,2.24,2.41),'v_glass2',only=('v_glass',))
    c('wr',rnd(quad(-.92,.92,1.52,2.38),.10,4) if lod>1 else quad(-.92,.92,1.52,2.38),'v_gloss');c('wr',rnd(quad(-.87,.87,1.57,2.33),.08,4) if lod>1 else quad(-.87,.87,1.57,2.33),'v_glass')
    # front: lamps, grille, bumper openings
    P=[(.60,.715),(1.18,.715),(1.24,.80),(1.22,.93),(.52,.93)]
    c('wf',P,'v_lampin' if lod>1 else 'v_lamp',sym=True)
    if lod>1:
        c('wf',inset(P,.010),'v_lamp',sym=True)
        for u,z,q in((.77,.815,.072),(.96,.815,.072),(1.115,.825,.050)):
            for f,m in((1,'v_chrome'),(.86,'v_lampin'),(.62,'v_lamp'),(.25,'v_led')):c('wf',circ(u,z,q*f,18),m,sym=True)
    slots(k,b,'front',[(-.47,.715),(.47,.715),(.535,.925),(-.535,.925)],lod,.05,6,'v_chrome',bw=.014)
    slots(k,b,'front',rnd([(-.36,.415),(.36,.415),(.44,.575),(-.44,.575)],.03,2 if lod>1 else 0),lod,.05,0)
    for sg in(1,-1):
        slots(k,b,'front',rnd([(sg*.60,.45),(sg*.90,.45),(sg*.93,.56),(sg*.62,.55)],.02,2) if lod>1 else quad(.60*sg,.9*sg,.45,.56),lod,.05,1,'v_trim',x=sg)
        if lod>1:
            o=k.ray((sg*.72,-5,.505),(0,1,0))[0];y=(o.y if o else .02);lath(b,(sg*.72,y+.05,.505),(0,-1,0),[([(.048,0),(.048,.03),(.040,.034)],'v_chrome'),([(.040,.034),(.02,.040),(0,.041)],'v_lamp')],'v_lamp',16)
    if lod>1:
        o=k.ray((0,-5,.84),(0,1,0))[0];y=-.012;b.push(Matrix.Translation((0,y,.825))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Diagonal((1,.72,1,1)));b.lathe([(.075,-.03),(.075,.004),(.062,.010),(.058,.004),(0,.006)],'v_chrome',28);b.pop()
        seam(k,'wf',[(-1.25,.70),(1.25,.70)],.007);seam(k,'wf',[(-1.25,.93),(1.25,.93)],.007)
    # rear lamps
    P=quad(.80,1.02,.66,.94);c('wr',P,'v_lampred',sym=True)
    if lod>1:c('wr',quad(.815,1.005,.675,.735),'v_lamp',sym=True);c('wr',quad(.815,1.005,.745,.80),'v_amber',sym=True);seam(k,'wr',[(-.74,.62),(.74,.62),(.74,1.40),(-.74,1.40),(-.74,.62)],.008);seam(k,'wr',[(-1.3,.60),(-.80,.60)],.007);seam(k,'wr',[(.80,.60),(1.3,.60)],.007)
    if lod>1:
        # doors, flaps, lamps
        seam(k,'side',[(2.38,.38),(2.38,2.50),(3.18,2.50),(3.18,.38)],.011,x=-1);seam(k,'side',[(.50,.92),(6.8,.92)],.006)
        for x in(1,-1):
            for q in(quad(3.72,4.95,.47,.86),quad(5.98-.02+.18,6.48,.50,.86),quad(.60,.90,.46,.86)):seam(k,'side',q+q[:1],.006,x=x)
            if x>0:seam(k,'side',[(2.38,.40),(2.38,1.5)],.006,x=1);seam(k,'side',[(3.18,.40),(3.18,1.5)],.006,x=1)
            for a,z in((4.77,.60),(2.27,.52),(6.28,.60)):c('side',rnd(quad(a-.055,a+.055,z-.022,z+.022),.008,2),'v_amber',x=x)
            q=[(2.13+.085*math.cos(t),.80+.030*math.sin(t)) for t in np.linspace(0,2*math.pi,17)[:-1]];c('side',q,'v_amber',x=x)
            c('side',circ(2.14,.57,.075,20),'v_goldlight',x=x);c('side',circ(2.14,.57,.050,20),'v_lampred',x=x)
            c('side',rnd(quad(1.62,2.02,1.00,1.33),.05,3),'v_gold',x=x);f=on(k,x,1.82,1.175,.004);text(b,'宇通',f,.155,'v_livery',HEI,sp=1.0,res=1);text(b,'纯电动',on(k,x,1.82,1.055,.004),.098,'v_livery',HEI,res=1)
            for d in(-.07,.07):c('side',quad(1.82+d-.008,1.82+d+.008,1.33,1.41),'v_gold',x=x)
            text(b,'宇通客车',on(k,x,3.50,1.455,.004),.095,'v_chrome',HEI,sp=1.05,res=1)
            # lettering reads towards the front on the right side, towards the rear on the left
            a=4.72 if x<0 else 3.70;seal(b,k,x,a,1.205,.235);t=4.45 if x<0 else 3.97
            text(b,'清华大学',on(k,x,t,1.205,.004),.42,'v_livery',FONT,'LEFT',.90,res=2);text(b,'TSINGHUA UNIVERSITY',on(k,x,t+(.02 if x>0 else -.02),1.045,.004),.105,'v_livery',SONG,'LEFT',.88,res=1)
        text(b,'核载20人',on(k,-1,.86,.985,.004),.085,'v_gap',HEI,res=1)
        c('side',rnd(quad(2.60,2.80,1.14,1.26),.02,2),'v_gap',x=-1);handle(b,k,2.70,1.20,-1,'v_trim',.13)
        for a in A:arch_lip(b,k,a,zc,ar+.012,'v_gold' if a<3 else 'v_lavender',.40)
    else:
        for x in(1,-1):
            f=on(k,x,4.70 if x<0 else 3.72,1.205,.006);b.face([f(.2*math.cos(math.pi*i/4),.2*math.sin(math.pi*i/4)) for i in range(8)],'v_livery');b.face([f(.13*math.cos(math.pi*i/4),.13*math.sin(math.pi*i/4)) for i in range(8)],'v_purple') if 0 else None
            f=on(k,x,4.47 if x<0 else 3.95,1.225,.006)
            for i in range(4):b.face([f(.03+i*.2,-.02),f(.18+i*.2,-.02),f(.17+i*.2,.20),f(.05+i*.2,.20)],'v_livery')
            c('side',quad(1.64,2.0,1.0,1.33),'v_gold',x=x)
    arches(k,b,A,(zc,ar),.74,lod,.34);floor(k,b,A,ar,.74,.37,lod,zc)
    for a in A:
        for sg in(1,-1):wheel(b,sg*1.055,a,r,.215 if a<3 or lod<2 else .24,sg,lod,'steel',rim=r*.60)
    plate(b,k,.495,True,lod,'yellow',y=.0);plate(b,k,.80,False,lod,'yellow')
    ac(b,3.25,5.62,.76,2.63,2.94,'v_purple',lod);roofbox(b,1.75,2.55,.42,2.66,2.715,'v_lavender' if 0 else 'v_purple',lod)
    # mirrors
    for sg in(1,-1):
        c0=(sg*1.09,.02,1.47)
        if lod>1:
            rb(b,(c0[0],c0[1],c0[2]),(.085,.075,.17),'v_trim',.035);b.face([(c0[0]-sg*0+x,c0[1]+.0765,c0[2]+z) for x,z in((.07,-.15),(-.07,-.15),(-.07,.15),(.07,.15))],'v_chrome')
            pipe(b,[(k.sx(.42,1.22,sg)-sg*.02,.42,1.22),(sg*1.04,.12,1.19),(sg*1.09,.03,1.23),(sg*1.09,.02,1.31)],.014,'v_trim',8);pipe(b,[(k.sx(.62,1.76,sg)-sg*.02,.62,1.76),(sg*1.06,.18,1.76),(sg*1.09,.04,1.71),(sg*1.09,.02,1.63)],.012,'v_trim',8)
        else:b.box(c0[0]-.08,c0[0]+.08,c0[1]-.07,c0[1]+.07,c0[2]-.17,c0[2]+.17,'v_trim','')
    if lod>1:
        pipe(b,[(-.99,.52,2.22),(-1.02,.30,2.26),(-.92,.12,2.22),(-.80,.02,2.10)],.010,'v_trim',8);pipe(b,[(-1.0,.44,2.06),(-1.0,.25,2.14),(-.92,.12,2.22)],.008,'v_trim',6);lath(b,(-.80,.03,2.05),(0,-.9,.25),[([(0,0),(.09,.012),(.105,.028),(.10,.034)],'v_trim'),([(.10,.034),(.06,.045),(0,.049)],'v_chrome')],'v_chrome',24)
        for x0,x1,z1 in((.12,-.78,1.28),(.20,.90,1.34)):
            P=[]
            for t in np.linspace(0,1,9):
                x,z=x0+(x1-x0)*t,1.20+(z1+.22*(1-abs(1-2*t)**1.5)-1.20)*t if 0 else 1.17+(.30*t);h=k.ray((x,-5,z),(0,1,0))[0]
                if h:P.append((h.x,h.y-.018,h.z))
            pipe(b,P,.010,'v_trim',6)
            for sgx in(0,):lath(b,(P[0][0],P[0][1]-.012,P[0][2]),(0,1,0),[(0,0),(.022,0),(.022,.03)],'v_trim',10)
        b.box(-.04,.04,.585,.65,2.525,2.565,'v_trim')
    return emit(n,k,b,L/2,lod)
def rb(b,c,h,m,r=.03,n=4):
    """rounded box (corners rounded in plan and at top and bottom)"""
    def ring(z,d):
        o=[]
        for q,(sx_,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(n+1):t=math.pi/2*(q+i/n);o.append((c[0]+sx_*(h[0]-r)+(r-d)*math.cos(t),c[1]+sy*(h[1]-r)+(r-d)*math.sin(t),c[2]+z))
        return o
    R=[ring(-h[2]+r*(1-math.cos(t))*1.0,r*(1-math.sin(t))) for t in np.linspace(.35,math.pi/2,4)];R+=[ring(h[2]-r*(1-math.cos(t)),r*(1-math.sin(t))) for t in np.linspace(math.pi/2,.35,4)];loft(b,R,m)
def ac(b,s0,s1,w,z0,z1,m,lod):
    """rooftop air conditioner with a sloped nose"""
    if lod<2:
        P=[(s0,z0-.03),(s0+.55,z1),(s1-.1,z1),(s1,z0-.03)];b.push(Matrix());A,C=[(w,y,z) for y,z in P],[(-w,y,z) for y,z in P];b.face(A[::1] if 1 else A,m);b.face(C[::-1],m)
        for i in range(3):b.face([A[i],C[i],C[i+1],A[i+1]][::-1],m)
        b.pop();return
    R=[]
    for s,h,q in((s0,.0,.88),(s0+.10,.10,.93),(s0+.30,.62,.97),(s0+.55,.93,1),(s0+.75,1,1),(s0+1.30,1,1),(s0+1.32,.93,.99),(s0+1.34,.93,.99),(s0+1.36,1,1),(s1-.25,.98,1),(s1-.08,.86,.98),(s1,.5,.95),(s1+.03,.0,.93)):
        zt=z0+(z1-z0)*h;o=[]
        for t in np.linspace(0,math.pi,21):o.append((w*q*math.copysign(abs(math.cos(t))**.45,math.cos(t)),s,z0-.05+(zt-z0+.05)*(math.sin(t)**.42)))
        R.append(o)
    for A,C in zip(R,R[1:]):
        for i in range(len(A)-1):b.face([A[i],C[i],C[i+1],A[i+1]],m,None,True)
    b.fill(R[-1][::-1],m)
    for x in(-.32,.32):b.lathe([(.23,z1-.03),(.23,z1+.025),(.20,z1+.035)],m,28,x,s1-.62);b.lathe([(.20,z1+.035),(.20,z1+.01),(0,z1+.01)],'v_gap',28,x,s1-.62);b.lathe([(.05,z1+.01),(.05,z1+.03),(0,z1+.032)],m,12,x,s1-.62);[b.at(x,s1-.62,0,a) and (b.box(.05,.20,-.006,.006,z1+.018,z1+.030,m),b.pop()) for a in range(0,360,45)]
def roofbox(b,s0,s1,w,z0,z1,m,lod):
    if lod<2:return
    rb(b,(0,(s0+s1)/2,(z0+z1)/2),(w,(s1-s0)/2,(z1-z0)/2+.01),m,.03)
def bus0(n,L,W,H,A,r,Z,F,pts,col,acd,pl):
    """far version: five heights, flat colours"""
    b=B(n);O=[[(0,f)]+[(W*x,max(f,y+f*(1 if x<1 or y<1 else 0))) for x,y in pts]+[(W,L-.02),(0,L-.02)] for f in F];O[-1]=[(x*.95,y) for x,y in O[-1]]
    for i in range(len(Z)-1):
        for j in range(len(O[0])-1):
            p,q,r1,s1=(*O[i][j],Z[i]),(*O[i][j+1],Z[i]),(*O[i+1][j+1],Z[i+1]),(*O[i+1][j],Z[i+1]);y=(p[1]+q[1])/2;m='v_glass' if i==2 else col(i,j,y)
            for sg in(1,-1):v=[(a*sg,c,d) for a,c,d in(p,q,r1,s1)];b.face(v if sg>0 else v[::-1],m)
    T=[(x,y,Z[-1]) for x,y in O[-1]];b.fill(T+[(-x,y,z) for x,y,z in T[::-1]][1:-1],col(3,0,3))
    if acd:ac(b,acd[0],acd[1],acd[2],Z[-1],acd[3],col(3,0,3),0)
    for a in A:
        for sg in(1,-1):wheel(b,sg*(W+.004),a,r,.25,sg,0,'steel',rim=r*.6)
    y=-.012
    for sg in(1,-1):
        v=[(sg*.5,y,.72),(sg*.85,y+.03,.72),(sg*.85,y+.03,.92),(sg*.5,y,.92)];b.face(v if sg>0 else v[::-1],'v_lamp');v=[(sg*(W-.06),L-.008,.68),(sg*(W-.28),L-.008,.68),(sg*(W-.28),L-.008,.94),(sg*(W-.06),L-.008,.94)];b.face(v if sg>0 else v[::-1],'v_lampred')
    b.face([(-.22,y,.45),(.22,y,.45),(.22,y,.58),(-.22,y,.58)],pl);return emit(n,None,b,L/2,0)
def coach_silver(lod):
    """hired 12 m coach (首汽集团), seen before the 主楼"""
    n='coach_silver';L=12.0;W=1.275;H=3.45;b=B(n);A=(2.65,8.75);r,ar,zc=.50,.575,.505;pt='v_coach'
    if lod==0:return bus0(n,L,W,H,A,r,[.40,1.0,1.95,3.12,H],[0,.0,.10,.42,.70],[(.8,0),(1,.55),(1,L*.5)],lambda i,j,y:pt,(7.2,10.0,.95,3.72),'v_plateyellow')
    lev=[(1.22,.10,11.93,4.6,6,[(0,.34),(12,.34)],.0),(1.265,.01,11.99,4.4,6,[(0,.48),(12,.48)],.0),(1.275,.0,12,4.2,6,[(0,.85),(12,.85)],.0),(1.275,.03,12,4.0,6,[(0,1.30),(12,1.30)],.0),(1.272,.09,11.98,3.8,6,[(0,1.85),(12,1.85)],.0),
      (1.25,.24,11.93,3.4,5,[(0,2.60),(12,2.60)],.0),(1.21,.46,11.84,3.2,4.5,[(0,3.18),(12,3.18)],.0),(1.10,.68,11.70,3.0,4,[(0,3.42),(12,3.42)],.0)]
    if lod==1:lev=[lev[i] for i in(0,2,4,6,7)]
    h=math.sqrt(ar*ar-(zc-.34)**2);k=boxskin(lev,L,1.25,11.3,lod,pt,.08,[q for a in A for q in(a-h,a+h)]+[.1],(2.65,5.7,8.75));c=k.cut
    band=[(11.55,1.93),(2.15,1.93),(1.62,1.62),(.60,1.62),(.78,3.08),(11.45,3.08)]
    for x in(1,-1):
        c('side',quad(1.9,11.55,1.93,3.08),'v_gloss',x=x,tag='b');c('side',[(2.15,1.93),(1.62,1.60),(.66,1.60),(.86,3.08),(2.15,3.08)],'v_gloss',x=x,tag='b')
        if lod>1:
            for i in range(6):a=2.42+1.53*i;pane(k,x,quad(a,a+1.45 if i<5 else 11.46,2.0,3.02),lod,[(a+.04,a+.17)],[a+.45,a+1.1],r=.04,z0=2.0,z1=3.02)
            pane(k,x,[(2.33,2.02),(1.72,1.70),(1.62,1.70),(1.62,3.02),(2.33,3.02)],lod)
        else:c('side',quad(2.42,11.46,2.0,3.02),'v_glass',x=x,tag='b',only=('v_gloss',))
        P=[(1.52,.52),(1.52,2.95),(.90,2.95),(.72,1.62),(.60,.52)] if x<0 else [(1.52,1.68),(1.52,3.0),(.94,3.0),(.76,1.68)];pane(k,x,P,lod,r=.05)
        if lod>1:
            if x<0:seam(k,'side',[(1.57,.42),(1.57,3.0)],.012,x=x);seam(k,'side',[(1.08,.55),(1.16,2.92)],.02,'v_gloss',x=x)
            for i in range(5):a=3.42+.95*i;q=quad(a,a+.93,.46,1.16);seam(k,'side',q+q[:1],.008,x=x);k.cut('side',rnd(quad(a+.40,a+.53,1.04,1.09),.01,2),'v_trim',x=x)
            q=quad(9.5,11.2,.50,1.70);seam(k,'side',q+q[:1],.008,x=x)
            for i in range(7):k.cut('side',quad(9.65,11.05,.62+.07*i,.65+.07*i),'v_gap',x=x)
            for a in(3.30,5.6,8.0,11.4):k.cut('side',quad(a-.05,a+.05,.44,.475),'v_amber',x=x)
        c('side',quad(1.9,11.8,1.80,1.825),'v_navy',x=x)
        f=on(k,x,6.1 if x<0 else 6.0,1.35,.005)
        if lod>1:text(b,'首汽集团',f,.40,'v_navy',HEI,'CENTER',1.25,res=1);q=[f(1.32*1+.16*math.cos(t),.15+.16*math.sin(t)) for t in np.linspace(0,2*math.pi,25)[:-1]];b.face(q,'v_red')
        else:[b.face([f(u,0),f(u+.36,0),f(u+.36,.36),f(u,.36)],'v_navy') for u in(-1.0,-.5,0,.5)]
    q=[(-1.38,1.30),(1.38,1.30),(1.24,3.16),(-1.24,3.16)];c('wf',rnd(q,.12,5) if lod>1 else q,'v_gloss');q=[(-1.33,1.42),(1.33,1.42),(1.20,3.04),(-1.20,3.04)];c('wf',rnd(q,.10,5) if lod>1 else q,'v_glass')
    if lod>1:
        c('wf',quad(-.012,.012,1.42,3.04),'v_gloss')
        for x0,x1 in((.10,-.95),(.16,1.05)):
            P=[]
            for t in np.linspace(0,1,8):
                h_=k.ray((x0+(x1-x0)*t,-5,1.33+.42*t),(0,1,0))[0]
                if h_:P.append((h_.x,h_.y-.02,h_.z))
            pipe(b,P,.012,'v_trim',6)
    q=quad(-1.05,1.05,2.0,3.0);c('wr',rnd(q,.12,4) if lod>1 else q,'v_gloss');q=quad(-1.0,1.0,2.05,2.95);c('wr',rnd(q,.10,4) if lod>1 else q,'v_glass')
    P=[(.78,.66),(1.36,.72),(1.44,.96),(.84,.90)];c('wf',P,'v_lampin' if lod>1 else 'v_lamp',sym=True)
    if lod>1:
        c('wf',inset(P,.012),'v_lamp',sym=True)
        for u,z in((.96,.785),(1.16,.805),(1.32,.84)):
            for f,m in((1,'v_chrome'),(.84,'v_lampin'),(.55,'v_lamp')):c('wf',circ(u,z,.075*f,16),m,sym=True)
        seam(k,'wf',[(-1.4,.62),(1.4,.62)],.008);seam(k,'wf',[(-.74,.64),(-.74,1.22),(.74,1.22),(.74,.64)],.008);seam(k,'wr',[(-.85,.75),(-.85,1.80),(.85,1.80),(.85,.75),(-.85,.75)],.008)
        for i in range(8):c('wr',quad(-.7,.7,.90+.06*i,.925+.06*i),'v_gap')
    slots(k,b,'front',rnd([(-.55,.42),(.55,.42),(.62,.54),(-.62,.54)],.02,2),lod,.05,1);P=[(1.05,.80),(1.20,.80),(1.20,1.55),(1.05,1.55)];c('wr',P,'v_lampred',sym=True)
    if lod>1:c('wr',quad(1.06,1.19,.82,.98),'v_lamp',sym=True);c('wr',quad(1.06,1.19,1.0,1.16),'v_amber',sym=True)
    arches(k,b,A,(zc,ar),.85,lod,.34);floor(k,b,A,ar,.85,.34,lod,zc)
    if lod>1:
        for a in A:arch_lip(b,k,a,zc,ar+.01,pt,.36)
    for a in A:
        for sg in(1,-1):wheel(b,sg*1.245,a,r,.28,sg,lod,'steel',rim=r*.60)
    plate(b,k,.70,True,lod,'yellow',y=.0);plate(b,k,.62,False,lod,'yellow');ac(b,7.2,10.0,.95,3.45,3.70,pt,lod)
    for sg in(1,-1):                                                  # horn mirrors
        if lod>1:pipe(b,[(sg*1.02,.62,3.22),(sg*1.20,.25,3.26),(sg*1.36,-.12,3.16),(sg*1.42,-.26,2.92)],.035,pt,10);rb(b,(sg*1.42,-.27,2.62),(.11,.07,.30),pt,.045);b.face([(sg*1.42+x,-.199,2.62+z) for x,z in((.09,-.27),(-.09,-.27),(-.09,.27),(.09,.27))],'v_chrome')
        else:b.box(sg*1.42-.10,sg*1.42+.10,-.33,-.20,2.32,2.95,pt,'')
    return emit(n,k,b,L/2,lod)
def truck_small(lod):
    """cab-over light truck with a drop-side bed (inferred: common campus maintenance truck)"""
    n='truck_small';L=5.35;b=B(n);A=(.98,4.02);r,ar,zc=.355,.425,.36;pt='v_cabblue';W=.86;w=.94
    if lod==0:
        Z=[.42,1.10,1.88,2.05];O=[[(0,f),(W*.85,f+.02),(W,f+.22),(W,1.66),(0,1.66)] for f in(0,.03,.36,.48)];O[-1]=[(x*.92,y) for x,y in O[-1]]
        for i in range(3):
            for j in range(4):
                p,q,t,u=(*O[i][j],Z[i]),(*O[i][j+1],Z[i]),(*O[i+1][j+1],Z[i+1]),(*O[i+1][j],Z[i+1]);m='v_glass' if i==1 and j<3 else pt
                for sg in(1,-1):v=[(a*sg,c,d) for a,c,d in(p,q,t,u)];b.face(v if sg>0 else v[::-1],m)
        T=[(x,y,Z[-1]) for x,y in O[-1]];b.fill(T+[(-x,y,z) for x,y,z in T[::-1]][1:-1],pt)
    else:
        lev=[(.80,.09,1.66,3.6,8,[(0,.40),(5,.40)],0),(.85,.012,1.67,3.6,8,[(0,.52),(5,.52)],0),(W,.0,1.67,3.4,8,[(0,.80),(5,.80)],0),(W,.03,1.67,3.2,8,[(0,1.08),(5,1.08)],0),(.845,.10,1.66,3.0,8,[(0,1.24),(5,1.24)],0),(.80,.33,1.64,2.8,7,[(0,1.74),(5,1.74)],0),(.755,.44,1.62,2.6,6,[(0,1.94),(5,1.94)],0),(.68,.55,1.58,2.5,5,[(0,2.03),(5,2.03)],0)]
        if lod==1:lev=[lev[i] for i in(0,2,4,6,7)]
        h=math.sqrt(ar*ar-(zc-.40)**2);k=boxskin(lev,1.67,.84,1.50,lod,pt,.05,[A[0]-h,A[0]+h],(1.2,));c=k.cut
        q=[(-.93,1.14),(.93,1.14),(.83,1.88),(-.83,1.88)];c('wf',rnd(q,.07,4) if lod>1 else q,'v_gloss');q=[(-.89,1.19),(.89,1.19),(.79,1.84),(-.79,1.84)];c('wf',rnd(q,.05,4) if lod>1 else q,'v_glass')
        for x in(1,-1):
            q=[(1.40,1.16),(.50,1.16),(.72,1.84),(1.40,1.84)];c('side',rnd(q,.05,3) if lod>1 else q,'v_gloss',x=x,tag='b');q=[(1.37,1.19),(.62,1.19),(.78,1.81),(1.37,1.81)];pane(k,x,q,lod)
            if lod>1:seam(k,'side',[(.98,.84),(1.44,.84),(1.44,1.88),(.70,1.88),(.44,1.18),(.44,.62),(.52,.50)],.008,x=x);seam(k,'side',[(.86,1.19),(.86,1.81)],.02,'v_gloss',x=x);handle(b,k,1.30,1.08,x,'v_trim',.14);k.cut('side',quad(.25,.33,.92,.98),'v_amber',x=x)
        q=quad(-.62,.62,1.15,1.85);c('rear',rnd(q,.05,3) if lod>1 else q,'v_glass')
        P=[(.50,.70),(.90,.70),(.98,.86),(.50,.86)];c('wf',P,'v_lampin' if lod>1 else 'v_lamp',sym=True);c('wf',quad(-.90,.90,-1,.56),'v_trim')
        if lod>1:
            c('wf',inset(P,.01),'v_lamp',sym=True);[c('wf',circ(u,.78,q_,16),m,sym=True) for u,a_ in((.61,.062),(.78,.062)) for q_,m in((a_,'v_chrome'),(a_*.8,'v_lampin'),(a_*.5,'v_lamp'))]
            slots(k,b,'front',[(-.44,.72),(.44,.72),(.44,.85),(-.44,.85)],lod,.04,3,'v_trim',bw=.016);seam(k,'wf',[(-.98,.90),(.98,.90)],.007)
            for x0,x1 in((.05,-.60),(.10,.66)):
                P=[]
                for t in np.linspace(0,1,7):
                    h_=k.ray((x0+(x1-x0)*t,-5,1.16+.24*t),(0,1,0))[0]
                    if h_:P.append((h_.x,h_.y-.015,h_.z))
                pipe(b,P,.008,'v_trim',5)
        arches(k,b,A[:1],(zc,ar),.52,lod,.4);floor(k,b,A[:1],ar,.52,.40,lod,zc);plate(b,k,.50,True,lod,'blue')
        for sg in(1,-1):
            if lod>1:rb(b,(sg*1.0,.20,1.52),(.075,.05,.14),'v_trim',.03);b.face([(sg*1.0+x,.2515,1.52+z) for x,z in((.06,-.12),(-.06,-.12),(-.06,.12),(.06,.12))],'v_chrome');pipe(b,[(k.sx(.62,1.70,sg)-sg*.02,.62,1.70),(sg*.98,.24,1.71),(sg*1.0,.20,1.66)],.010,'v_trim',6);pipe(b,[(k.sx(.40,1.28,sg)-sg*.02,.40,1.28),(sg*.98,.22,1.30),(sg*1.0,.20,1.38)],.010,'v_trim',6)
            else:b.box(sg*1.0-.07,sg*1.0+.07,.15,.25,1.39,1.66,'v_trim','')
    # frame and bed
    y0,y1,z0,z1=1.76,5.33,.84,1.22
    if lod:
        for sg in(1,-1):b.box(sg*.33-.035,sg*.33+.035,1.45,5.25,.60,.76,'v_under','t')
        b.box(-.30,.30,1.9,2.6,.48,.62,'v_under');b.box(.42,.80,2.1,2.75,.42,.72,'v_forkgrey');b.box(-.78,-.42,2.1,2.6,.46,.72,'v_under')
    for a in A:
        for sg in(1,-1):
            wheel(b,sg*(W+.03 if a<2 else w-.03),a,r,.19 if a<2 else .20,sg,lod,'steel',rim=r*.60)
            if a>2 and lod>1:wheel(b,sg*(w-.27),a,r,.19,sg,1,'steel',rim=r*.6)
    if lod==0:b.box(-w,w,y0,y1,z0-.12,z1,pt,'t');b.face([(-w,y0,z1-.1),(w,y0,z1-.1),(w,y1,z1-.1),(-w,y1,z1-.1)],'v_bedfloor')
    else:
        b.box(-w+.02,w-.02,y0+.02,y1-.02,z0-.08,z0,'v_under' if lod<2 else 'v_trim','' if lod<2 else '');b.face([(-w+.03,y0+.03,z0+.002),(w-.03,y0+.03,z0+.002),(w-.03,y1-.03,z0+.002),(-w+.03,y1-.03,z0+.002)],'v_bedfloor')
        for sg in(1,-1):b.box(sg*w,sg*(w-.03),y0,y1,z0-.005,z1,pt,'')
        b.box(-w+.03,w-.03,y0,y0+.03,z0,z1,pt);b.box(-w+.03,w-.03,y1-.03,y1,z0-.005,z1,pt,'')
        if lod>1:
            for sg in(1,-1):
                for y in np.linspace(y0+.06,y1-.06,8):b.box(sg*w,sg*(w+.018),y-.025,y+.025,z0,z1,pt,'w' if sg>0 else 'e')
                for z in(z0+.03,z0+.19,z1-.03):
                    for a,c_ in zip(np.linspace(y0+.06,y1-.06,8)[:-1],np.linspace(y0+.06,y1-.06,8)[1:]):b.box(sg*w,sg*(w+.012),a+.025,c_-.025,z-.018,z+.018,pt,'wns' if sg>0 else 'ens')
                for y in(2.9,4.2):b.box(sg*(w+.012),sg*(w+.03),y-.03,y+.03,z0-.05,z0+.08,'v_steel','w' if sg>0 else 'e')
                b.box(sg*.70,sg*.93,3.52,3.54,.30,.72,'v_under');b.box(sg*.70,sg*.93,4.52,4.54,.24,.72,'v_under')   # mudguards
                pipe(b,[(sg*(w-.05),1.80,z1),(sg*(w-.05),1.80,1.95)],.022,pt,8);pipe(b,[(sg*.30,1.80,z1),(sg*.30,1.80,1.95)],.016,pt,8)
                pipe(b,[(sg*(w-.10),2.85,.52),(sg*(w-.10),3.45,.52)],.018,'v_steel',8);pipe(b,[(sg*(w-.10),2.85,.36),(sg*(w-.10),3.45,.36)],.018,'v_steel',8);[pipe(b,[(sg*(w-.10),y,.76),(sg*(w-.10),y,.36)],.014,'v_steel',6) for y in(2.88,3.42)]
            for x in np.linspace(-w+.10,w-.10,5):b.box(x-.025,x+.025,y1,y1+.018,z0,z1,pt,'n' if 0 else 's')
            pipe(b,[(-(w-.05),1.80,1.95),(w-.05,1.80,1.95)],.022,pt,8);pipe(b,[(-(w-.05),1.80,1.60),(w-.05,1.80,1.60)],.016,pt,8)
            for y in np.linspace(2.2,5.0,9):b.box(-.30,.30,y-.03,y+.03,.66,.75,'v_under')
            lath(b,(-.30,4.02,.36),(1,0,0),[(0,0),(.05,0),(.05,.18),(.13,.22),(.13,.38),(.05,.42),(.05,.60),(0,.60)],'v_under',12);pipe(b,[(.10,2.6,.55),(.10,3.85,.38)],.035,'v_under',8)
    z=.62;b.box(-.80,.80,y1-.10,y1-.05,z-.06,z+.06,'v_trim','') if lod else None
    for sg in(1,-1):
        yy=y1-.05 if lod else y1;x0,x1=sorted((sg*.48,sg*.78));b.box(x0,x1,yy,yy+.03,z-.05,z+.05,'v_lampred','s')
        if lod>1:b.box(sg*.48+(.0 if sg<0 else .0),sg*.56,yy+.03,yy+.032,z-.04,z+.04,'v_lamp','s');b.box(sg*.70,sg*.77,yy+.03,yy+.032,z-.04,z+.04,'v_amber','s')
    b.box(-.22,.22,y1-.05,y1-.035,z-.07,z+.07,'v_plateblue','s')
    if lod==0:
        for sg in(1,-1):b.face([(sg*.65-.18,-.010,.70),(sg*.65+.18,-.010 if 0 else .0,.70),(sg*.65+.18,.0,.86),(sg*.65-.18,-.010,.86)],'v_lamp')
        b.face([(-.22,-.012,.43),(.22,-.012,.43),(.22,-.012,.57),(-.22,-.012,.57)],'v_plateblue')
    return emit(n,k if lod else None,b,L/2,lod)
def trike(lod):
    """open cargo e-trike (East Main Street photo): teal pressed-steel bed, grey crash bars, round headlamp, two-seat bench"""
    n='trike_cargo_teal';b=B(n);L=2.90;T='v_teal';G='v_forkgrey';r=.275;f=(0,.30,r);ra=2.28;K=8 if lod>1 else 4
    bx,b0,b1,bz,bt=.53,1.38,2.86,.60,.96
    def tw(x,y,w,sg):                                                 # moulded five spoke wheel
        if lod==0:wheel(b,x,y,r,w,sg,0,'x',rim=r*.8);return
        wheel(b,x,y,r,w,sg,1 if lod<2 else 2,'alloy5' if lod<2 else 'cover',rim=r*.72)
    if lod==0:
        tw(.05,f[1],.05,1);tw(-.05,f[1],.05,-1);tw(bx-.02,ra,.12,1);tw(-bx+.02,ra,.12,-1);b.box(-bx,bx,b0,b1,bz,bt,T,'t');b.face([(-bx,b0,bz+.08),(bx,b0,bz+.08),(bx,b1,bz+.08),(-bx,b1,bz+.08)],'v_bedfloor')
        b.box(-.26,.26,.92,1.36,.36,.76,'v_saddle');b.box(-.24,.24,.50,.96,.24,.32,G);b.box(-.20,.20,.42,.56,.30,.80,G);b.box(-.09,.09,.24,.40,.78,.96,'v_lamp');b.box(-.40,.40,.46,.50,.98,1.01,'v_chrome');b.box(-.42,.42,2.86,2.875,.62,.70,'v_lampred','s');return emit(n,None,b,L/2,0)
    if lod==1:tw(.05,f[1],.10,1);
    else:wheel(b,.05,f[1],r,.10,1,2,'cover',rim=r*.74)
    if lod>1:                                                         # other face of the front wheel: ring + disc
        lath(b,(-.03,f[1],r),(-1,0,0),[(r*.74,.018),(r*.68,.012),(r*.62,.0),(r*.3,.0),(r*.26,.016),(0,.016)],'v_alloy',24)
    for sg in(1,-1):tw(sg*(bx-.03),ra,.11,sg)
    hd=V((0,.62,.86))                                                 # steering head
    for sg in(1,-1):
        a=V((sg*.085,f[1],r));t=V((sg*.085,.545,.72))
        if lod>1:pipe(b,[a,a+(t-a)*.5],.024,'v_steel',10);pipe(b,[a+(t-a)*.48,t],.030,'v_red',10);lath(b,a-V((sg*.02,0,0)),(sg,0,0),[(.022,0),(.022,.05),(0,.05)],'v_steel',10)
        else:pipe(b,[a,t],.028,'v_steel',4)
        # crash bars: two loops of grey pipe each side
        if lod>1:
            for y,z0,z1,x1 in((.50,.30,.66,.44),(.60,.24,.60,.46)):pipe(b,[(sg*.10,y,z1),(sg*(x1-.06),y,z1),(sg*x1,y+.01,z1-.05),(sg*x1,y+.03,z0+.06),(sg*(x1-.05),y+.05,z0),(sg*.12,y+.08,z0)],.021,G,8)
            pipe(b,[(sg*.45,.53,.50),(sg*.47,.80,.40),(sg*.44,.98,.30)],.018,G,8)
        else:pipe(b,[(sg*.10,.50,.66),(sg*.43,.50,.66),(sg*.44,.60,.28),(sg*.12,.66,.26)],.022,G,3)
    # mudguard
    P=[(math.cos(t),math.sin(t)) for t in np.linspace(.35,2.75,14 if lod>1 else 5)];R=r+.035
    for (c0,s0),(c1,s1) in zip(P,P[1:]):
        for (x0,d0),(x1,d1) in zip([(-.075,-.03),(-.05,0),(0,.006),(.05,0)],[(-.05,0),(0,.006),(.05,0),(.075,-.03)]) if lod>1 else [((-.07,0),(.07,0))]:
            q=lambda x,d,c,s_:(x,f[1]-c*(R+d),r+s_*(R+d));v=[q(x0,d0,c0,s0),q(x1,d1,c0,s0),q(x1,d1,c1,s1),q(x0,d0,c1,s1)];b.face(v,'v_steel',None,True);b.face([V(p)-V((0,0,.003)) for p in v[::-1]],'v_under',None,True)
    # front shroud, head lamp, instruments, bars
    q=[(-.17,.47),(.17,.47),(.22,.56),(.22,.66),(-.22,.66),(-.22,.56)];b.prism(q,.30,.74,G,bottom=True)
    if lod>1:
        b.box(-.10,.10,.455,.47,.36,.62,'v_trim','n');lath(b,(0,.42,.88),(0,-1,0),[([(0,-.10),(.06,-.09),(.095,-.03),(.105,.0),(.108,.03)],'v_trim'),([(.108,.03),(.112,.045),(.100,.052)],'v_chrome'),([(.100,.052),(.085,.060),(.05,.070),(0,.074)],'v_lamp')],'v_lamp',28)
        for sg in(1,-1):lath(b,(sg*.20,.44,.80),(0,-1,0),[(0,-.05),(.03,-.04),(.042,0),(.04,.02),(.02,.035),(0,.038)],'v_amber',14);pipe(b,[(sg*.08,.46,.80),(sg*.18,.45,.80)],.010,'v_trim',6)
        rb(b,(0,.56,.985),(.13,.07,.035),'v_trim',.03);pipe(b,[(0,.62,.70),(0,.60,.98)],.028,'v_trim',10)
        pipe(b,[(-.37,.86,1.045),(-.33,.74,1.055),(-.22,.62,1.06),(-.10,.57,1.01),(.10,.57,1.01),(.22,.62,1.06),(.33,.74,1.055),(.37,.86,1.045)],.012,'v_chrome',8)
        for sg in(1,-1):
            pipe(b,[(sg*.345,.78,1.053),(sg*.375,.88,1.044)],.018,'v_saddle',10);pipe(b,[(sg*.32,.70,1.05),(sg*.40,.76,1.02),(sg*.43,.86,1.01)],.006,'v_chrome',6)
            pipe(b,[(sg*.28,.67,1.06),(sg*.33,.60,1.16),(sg*.36,.58,1.22)],.005,'v_trim',6);rb(b,(sg*.375,.575,1.27),(.055,.014,.038),'v_trim',.013);b.face([(sg*.375+x,.5895,1.27+z) for x,z in((.045,-.03),(-.045,-.03),(-.045,.03),(.045,.03))],'v_chrome')
    else:b.box(-.09,.09,.36,.50,.78,.98,'v_lamp');pipe(b,[(-.37,.84,1.05),(-.2,.60,1.05),(.2,.60,1.05),(.37,.84,1.05)],.014,'v_chrome',3)
    # frame, footboard, battery box under the bench
    b.box(-.25,.25,.62,1.40,.24,.30,G);b.box(-.25,.25,.98,1.36,.30,.66,G)
    if lod>1:
        rb(b,(0,1.16,.715),(.30,.215,.055),'v_saddle',.04);b.box(-.20,.20,.70,.95,.30,.306,'v_trim','b')
        for sg in(1,-1):b.box(sg*.25,sg*.256,1.02,1.32,.34,.60,'v_trim','w' if sg>0 else 'e');pipe(b,[(sg*.22,1.36,.36),(sg*.30,1.60,.52),(sg*.32,2.80,.54)],.024,T,8);pipe(b,[(sg*.20,.60,.42),(sg*.22,.75,.26)],.02,G,8)
        for i in range(6):
            for sg in(1,-1):b.box(sg*.30-.022,sg*.30+.022,1.96,2.60,.40+.013*i,.408+.013*i,'v_trim')
        lath(b,(-.46,ra,r),(1,0,0),[(0,0),(.028,0),(.028,.34),(.09,.37),(.10,.46),(.09,.55),(.028,.58),(.028,.92),(0,.92)],'v_under',16);lath(b,(-.10,ra-.10,.34),(1,0,0),[(0,0),(.075,0),(.075,.20),(0,.20)],G,16)
        # suspension: front spring dampers
    else:b.box(-.28,.28,.95,1.37,.66,.77,'v_saddle');pipe(b,[(-.48,ra,r),(.48,ra,r)],.03,'v_under',3)
    # cargo bed
    b.box(-bx+.02,bx-.02,b0+.02,b1-.02,bz-.05,bz,T);
    if lod==1:
        b.box(-bx,bx,b0,b1,bz,bt,T,'tb')
        i=.02;v=[(-bx+i,b0+i),(bx-i,b0+i),(bx-i,b1-i),(-bx+i,b1-i)]
        for p,q in zip(v,v[1:]+v[:1]):b.face([(*q,bz),(*p,bz),(*p,bt),(*q,bt)],T)
        b.face([(*p,bz+.004) for p in v],'v_bedfloor')
        o=[(-bx,b0),(bx,b0),(bx,b1),(-bx,b1)]
        for j in range(4):m=(j+1)%4;b.face([(*o[j],bt),(*o[m],bt),(*v[m],bt),(*v[j],bt)],T)
        for sg in(1,-1):pipe(b,[(sg*bx,b0+.05,bt),(sg*bx,b0+.05,1.05),(sg*bx,b1-.05,1.05),(sg*bx,b1-.05,bt)],.016,T,3)
        pipe(b,[(-.46,b0,bt),(-.42,b0,1.22),(.42,b0,1.22),(.46,b0,bt)],.016,T,3)
    else:
        b.face([(-bx+.03,b0+.03,bz+.002),(bx-.03,b0+.03,bz+.002),(bx-.03,b1-.03,bz+.002),(-bx+.03,b1-.03,bz+.002)],'v_bedfloor')
        for i in range(9):y=b0+.12+(b1-b0-.24)*i/8;b.box(-bx+.04,bx-.04,y-.012,y+.012,bz+.002,bz+.010,'v_bedfloor','b')
        def panel(M,l,n):                                              # pressed side: outer frame, sunk field, two raised bars
            b.push(M);b.box(0,l,0,.018,bz,bt,T);y=-.012
            for x0,x1,z0,z1 in [(0,l,bz,bz+.045),(0,l,bt-.045,bt)]+[(l*i/n-(.0 if i==0 else .045 if i==n else .022),l*i/n+(.045 if i==0 else .0 if i==n else .022),bz+.045,bt-.045) for i in range(n+1)]:b.box(x0,x1,y,0,z0,z1,T,'n')
            for i in range(n):
                a,c=l*i/n+.075,l*(i+1)/n-.075
                for z in(bz+.12,bz+.22):b.box(a,c,-.009,0,z-.028,z+.028,T,'n')
            for i in range(1,n):b.box(l*i/n-.012,l*i/n+.012,-.026,-.012,bt-.09,bt-.01,'v_steel','n')
            b.pop()
        R_=lambda x,y,a:Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z')
        panel(R_(-bx,b0,0),2*bx,2);panel(R_(bx,b0+.013,90),b1-b0-.026,3);panel(R_(bx,b1,180),2*bx,2);panel(R_(-bx,b1-.013,-90),b1-b0-.026,3)
        for sg in(1,-1):pipe(b,[(sg*(bx-.01),b0+.04,bt-.01),(sg*(bx-.01),b0+.04,1.02),(sg*(bx-.01),b0+.08,1.055),(sg*(bx-.01),b1-.08,1.055),(sg*(bx-.01),b1-.04,1.02),(sg*(bx-.01),b1-.04,bt-.01)],.014,T,8);[pipe(b,[(sg*(bx-.01),y,bt-.01),(sg*(bx-.01),y,1.055)],.010,T,6) for y in(1.80,2.32)]
        pipe(b,[(-.47,b0+.01,bt-.02),(-.47,b0-.02,1.12),(-.42,b0-.03,1.20),(-.32,b0-.03,1.235),(.32,b0-.03,1.235),(.42,b0-.03,1.20),(.47,b0-.02,1.12),(.47,b0+.01,bt-.02)],.016,T,8);[pipe(b,[(x,b0+.005,bt-.02),(x,b0-.03,1.235)],.010,T,6) for x in(-.18,.18)]
        for sg in(1,-1):                                               # mudguards, tail lamps
            b.box(sg*.36,sg*.55,ra-.30,ra+.30,bz-.085,bz-.05,T);b.box(sg*.40,sg*.52,b1-.02,b1+.012,bz-.13,bz-.065,'v_lampred','s');b.box(sg*.30,sg*.39,b1-.02,b1+.010,bz-.125,bz-.07,'v_amber','s');b.box(sg*.40,sg*.52,b1-.035,b1-.031,.24,bz-.13,'v_under')
        b.box(-.56 if 0 else -.52,.52,b1-.03,b1-.02,bz-.13,bz-.05,T)
    if lod==1:[b.box(sg*.34,sg*.52,b1,b1+.012,bz-.10,bz-.02,'v_lampred','s') for sg in(1,-1)]
    return emit(n,None,b,L/2,lod)
def _reg(n,B,p,q='blue'):ASSETS[n]=lambda lod:car(n,B,p,lod,q)
_reg('car_suv_white',SUV,'v_white');_reg('car_suv_black',SUV,'v_black');_reg('car_suv_silver',SUV_B,'v_silver','green');_reg('car_hatch_white',HATCH,'v_white');_reg('ev_hatch_green',EVH,'v_mint','green');_reg('car_van_white',VAN,'v_white')
ASSETS.update(campus_bus=campus_bus,coach_silver=coach_silver,truck_small=truck_small,trike_cargo_teal=trike)
def build(lod=None,only=None):
    lod=int(os.environ.get('LOD',2)) if lod is None else lod;only=os.environ.get('ONLY') if only is None else only;x=0;R=[]
    for n,f in ASSETS.items():
        if only and not any(n.startswith(q) for q in only.split(',')):continue
        o=f(lod);w=max(abs(v.co.x) for v in o.data.vertices);x+=w+(1 if R else -w);o.location.x=x;x+=w+1;R.append(o);o.data.calc_loop_triangles();print('ASSET',n,'lod',lod,'faces',len(o.data.polygons),'tris',len(o.data.loop_triangles),flush=True)
    return R
