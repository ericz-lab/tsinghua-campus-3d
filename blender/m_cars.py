"""Vehicles that drive on the campus roads: blender -b -P blender/m_cars.py                  -> web/public/c/movers_cars.json + .bin   (format of movers.py, three levels: close, near, far)
                                       blender -b -P blender/m_cars.py -- only a,b       builds those only into the parts cache
                                       blender -b -P blender/m_cars.py -- pack           packs what the cache holds
                                       blender -b -P blender/m_cars.py -- test SHEET ..  decodes the written pack and renders it -> out/movers_cars_SHEET.jpg
Generic shapes with the proportions of present-day cars, no brand marks; number plates carry the letters I and O, which real plates never use.
How a body is made: `Shell` lays one fine surface over the whole car (plan outlines at several heights, then windows, roof, bonnet; character lines and wheel-arch swellings are added as displacement),
takes smooth normals from the fine surface and keeps only as many columns and rows as the level needs.  Windows, lamps, grilles, shut lines are then cut into it exactly (`Sk.cut`), sunk (`sink`) or raised.
Frame while building: x to the car's left when it faces -y, s = distance behind the front bumper (y = s - L/2), z up.  Bones: 0 body, 1 front wheels, 2 rear wheels."""
import sys,os,math,json,time,pickle,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Vector as V,Matrix
import kit,a_vehicles as VE
from kit import B
from a_vehicles import lin,corner,rnd,inset,circ,bar,quad,ccw,convex,loft,pipe,lath,tessellate_polygon,AX
ROOT=kit.ROOT;OUT=ROOT+'/web/public/c/movers_cars';CACHE=os.environ.get('MC_CACHE') or ROOT+'/out/movers_cars_cache';NF,NB=48,22;SCALE=1/5800;t0=time.time()
A3=lambda *a:np.array(a,float)
def sst(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
# ---------------------------------------------------------------- materials: linear colour, roughness, metalness, vertex flag
def srgb(h):return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in (int(h[i:i+2],16)/255 for i in(0,2,4)))
MAT={}
def mt(n,h,r=.5,m=0.,f=0):MAT[n]=(srgb(h) if isinstance(h,str) else h,r,m,f);return n
for k,v in dict(paint=('e9ebec',.21,.0,12),white=('e9ebea',.22),yellow=('f0b414',.22),tblue=('1f56a5',.22),tgreen=('1d7a4c',.22),purple=('7d3a8c',.22),violet=('51407c',.22),lavender=('8a78b4',.24),gold=('c9a262',.25,.15),goldlight=('d9bd86',.25,.1),silver=('b4b8bb',.26,.35),
  cream=('dcd6c6',.25),green=('2f7d46',.25),orange=('d9661c',.28),navy=('1d2f66',.28),red=('a3161d',.22),sky=('6fa9d6',.25),greycab=('8d9398',.28,.2),
  glass=('10181a',.04),lens=('1a2023',.04),oglass=('0d1113',.05),gloss=('08090a',.10),frit=('050506',.12),gap=('050506',.85),trim=('191a1c',.58),trim2=('26282b',.65),under=('08080a',.92),tyre=('17181a',.86),groove=('070708',.95),alloy=('b9bdc1',.27,.75),alloyd=('33363a',.33,.55),alloyb=('101114',.22,.2),
  machined=('d3d6d8',.18,.85),steel=('b5b8b9',.38,.6),disc=('8d9092',.35,.7),caliper=('3c3f43',.5,.3),chrome=('d6dadd',.10,.95),mirror=('aebfca',.04,.9),lampin=('1b1e22',.22,.3,6*0),reflect=('aab0b6',.14,.8),drl=('f6faff',.15,0,6),proj=('bfd0dc',.05,.3,6),lamp=('8d969b',.10,.1,6),lampc=('d3dbdf',.10,.1),
  tail=('8f0c12',.10,0,7),taild=('45060b',.10),tailled=('d41f26',.2,0,7),tailw=('cfc9c7',.12),amber=('d97c1a',.18),reflr=('7a0a10',.15),plateb=('123f94',.35),plateg=('49a86b',.35),platem=('d9efdc',.35),platey=('e6a90f',.35),platew=('f0f2f2',.35),platek=('0b0b0c',.4),
  dash=('1c1d20',.7),dash2=('8b7f70',.65),seat=('1f2023',.62),seatb=('b9a98f',.62),seatr=('6b3b22',.6),seatg=('54585e',.75),seatv=('4b3a78',.75),head=('b9b6ae',.9),door=('26272a',.75),carpet=('0e0e10',.95),screen=('0a1622',.08),screenl=('31597a',.15),belt=('17181a',.7),plastic=('3b3e42',.6),grey=('6e7376',.55),lgrey=('a9adae',.5),
  bed=('4a4d50',.65,.2),alu=('c6c9cb',.33,.6),reflw=('e8e4d8',.3),stripe=('f2f3f2',.35),brush=('2a5fae',.9),brushy=('d9a21b',.9),rubber=('121214',.85),canvas=('48566b',.9),curtain=('6d6468',.9),beacon=('1c54c8',.12),beaconr=('c0141c',.12),water=('dfe6ea',.3),card=('b08b5c',.9),tarp=('3f6f8f',.85)).items():mt(k,*v)
def C(h,r=.85,m=0.,f=0):
    n=f'c_{h}_{int(r*100)}_{f}'
    if n not in MAT:mt(n,h,r,m,f)
    return n
OLD=dict(v_gap='gap',v_trim='trim',v_gloss='gloss',v_under='under',v_tyre='tyre',v_chrome='chrome',v_lamp='lampc',v_alloy='alloy',v_steel='steel',v_amber='amber',v_livery='stripe',v_lampin='lampin')
# ---------------------------------------------------------------- the surface with cuts
class Sk(VE.Skin):
    """faces [vertex rows (x,s,z, normal, two chart coordinates), material, patch 'b' band | 't' top]; cut() finds the few faces concerned at once"""
    def __init__(s,F=()):super().__init__();s.F=list(F);s._b=None
    def box(s):
        if s._b is None or s._b[2]!=len(s.F) or s._b[3] is not s.F:
            s._b=(np.array([f[0].min(0) for f in s.F]).reshape(-1,8),np.array([f[0].max(0) for f in s.F]).reshape(-1,8),len(s.F),s.F,np.array([f[0][:,3:6].mean(0) for f in s.F]).reshape(-1,3),np.array([f[2] for f in s.F]))
        return s._b
    def cut(s,pr,P,m=None,sym=False,x=0,tag=None,only=None,hole=False,sel=None,edge=False):
        """the part of the surface inside polygon P (projection pr) gets material m, or is taken out (hole -> (border segments, faces)).  x=+1/-1 that side only; only: act on these materials; m may be a function of the old material"""
        if sym:
            r=s.cut(pr,P,m,False,x,tag,only,hole,sel,edge);r2=s.cut(pr,[(-a,b) for a,b in P],m,False,x,tag,only,hole,sel,edge);return r,r2
        P=ccw(P);full=np.array(P)
        if not convex(P):
            S,G=[],[]
            for t in tessellate_polygon([[V((*p,0)) for p in P]]):
                q=s.cut(pr,[P[i] for i in t],m,False,x,tag,only,hole,sel,edge)
                if q:S+=q[0];G+=q[1]
            if hole or edge:   # drop what lies on the inner diagonals
                a,b=AX[pr];E0=full;E1=np.roll(full,-1,0);D=E1-E0;l2=(D**2).sum(1)
                def on(p):t=np.clip(((p-E0)*D).sum(1)/l2,0,1);return (np.hypot(*(E0+t[:,None]*D-p).T)<2e-5).any()
                S=[(p,q) for p,q in S if on(((p+q)/2)[[a,b]])]
            return S,G
        a,b=AX[pr];tag=tag or dict(wf='b',wr='b',scr='t').get(pr);C_=np.array(P);lo,hi=C_.min(0),C_.max(0);D=np.roll(C_,-1,0)-C_;D/=np.maximum(np.hypot(D[:,0],D[:,1]),1e-12)[:,None]
        if not s.F:return [],[]
        L,H,_,_,N,T=s.box();ok=(H[:,a]>lo[0]+1e-7)&(H[:,b]>lo[1]+1e-7)&(L[:,a]<hi[0]-1e-7)&(L[:,b]<hi[1]-1e-7)
        if tag:ok&=T==tag
        if x:ok&=(L[:,0]+H[:,0])*x>0
        if not sel:ok&={'side':np.abs(N[:,0])>.3,'front':N[:,1]<-.2,'rear':N[:,1]>.2,'top':N[:,2]>.25}.get(pr,True)
        ix=np.where(ok)[0]
        if not len(ix):return [],[]
        O=[];S=[];G=[];gone=set()
        for i in ix:
            f=s.F[i];v=f[0]
            if (only and f[1] not in only) or (sel and not sel(v,N[i])):continue
            cur=v;out=[]
            for c,d in zip(C_,D):
                h=d[0]*(cur[:,b]-c[1])-d[1]*(cur[:,a]-c[0]);h[abs(h)<1e-7]=0
                if (h>=0).all():continue
                if (h<=0).all():cur=None;break
                I=[];X=[]
                for i_ in range(len(cur)):
                    j=(i_+1)%len(cur);p,r=cur[i_],cur[j]
                    if h[i_]>=0:I.append(p)
                    if h[i_]<=0:X.append(p)
                    if h[i_]*h[j]<0:w=p+(r-p)*(h[i_]/(h[i_]-h[j]));I.append(w);X.append(w)
                if len(X)>2:out.append(np.array(X))
                cur=np.array(I)
            if cur is None or len(cur)<3:continue
            gone.add(i);O+=[[o,f[1],f[2]] for o in out]
            if hole or edge:
                for i_ in range(len(cur)):
                    p,r=cur[i_],cur[(i_+1)%len(cur)]
                    if any(abs(d[0]*(p[b]-c[1])-d[1]*(p[a]-c[0]))<2e-6 and abs(d[0]*(r[b]-c[1])-d[1]*(r[a]-c[0]))<2e-6 for c,d in zip(C_,D)):S.append((p.copy(),r.copy()))
            if hole:G.append([cur,f[1],f[2]])
            else:O.append([cur,m(f[1]) if callable(m) else m,f[2]])
        if gone:s.F=[f for i,f in enumerate(s.F) if i not in gone]+O;s._b=None
        return S,G
    def pt(s,pr,u,w,x=0,tag=None):
        """row of the surface at chart point (u,w), or None"""
        a,b=AX[pr];tag=tag or dict(wf='b',wr='b',scr='t').get(pr);L,H,_,_,N,T=s.box();ok=(H[:,a]>=u-1e-9)&(H[:,b]>=w-1e-9)&(L[:,a]<=u+1e-9)&(L[:,b]<=w+1e-9)
        if tag:ok&=T==tag
        if x:ok&=(L[:,0]+H[:,0])*x>0
        ok&={'side':np.abs(N[:,0])>.25,'front':N[:,1]<-.2,'rear':N[:,1]>.2,'top':N[:,2]>.25}.get(pr,True)
        for i in np.where(ok)[0]:
            v=s.F[i][0]
            for j in range(1,len(v)-1):
                p,q,r=v[0],v[j],v[j+1];d=(q[a]-p[a])*(r[b]-p[b])-(r[a]-p[a])*(q[b]-p[b])
                if abs(d)<1e-14:continue
                k=((u-p[a])*(r[b]-p[b])-(r[a]-p[a])*(w-p[b]))/d;l=((q[a]-p[a])*(w-p[b])-(u-p[a])*(q[b]-p[b]))/d
                if k>-1e-6 and l>-1e-6 and k+l<1+1e-6:o=p+(q-p)*k+(r-p)*l;o[3:6]=unit(o[3:6]);return o
        return None
class Body:
    """one vehicle under construction: the shell k (k0 = untouched copy for looking places up), further surfaces, and loose parts by bone"""
    def __init__(s,name,L,lod):s.name=name;s.L=L;s.lod=lod;s.hi=lod>1;s.k=s.k0=None;s.sub=[];s.b=B(name);s.w=[B('w1'),B('w2')];s.ax=[];s.soups=[];s.lamps=[None,None]
    def cut(s,*a,**k):return s.k.cut(*a,**k)
    def pt(s,pr,u,w,x=0,**k):
        r=s.k0.pt(pr,u,w,x,**k)
        if r is None:raise ValueError(f'{s.name}: no surface at {pr} {u:.3f} {w:.3f}')
        return r
    def sink(s,pr,P,depth,back='gap',wall=None,lens=None,x=0,dirn=None,tag=None,only=None):
        """recess with the surface's own curve as its floor; lens: transparent cover left in the surface.  Returns the floor (an Sk) for more cuts"""
        if not s.hi:s.cut(pr,P,back,x=x,tag=tag,only=only);return None
        S,G=s.cut(pr,P,None,x=x,hole=True,tag=tag,only=only)
        if not G:return Sk()
        sg=-1 if depth<0 else 1;wall=wall or back;d=A3(*dirn) if dirn is not None else None
        def off(p):return p[:3]+(d if d is not None else -p[3:6])*depth
        for p,q in S:
            a,b=p[:3],q[:3]
            if np.linalg.norm(a-b)>1e-6:s.b.face([a,b,off(q),off(p)],wall,None,True)
        F=[]
        for v,m,t in G:
            r=v.copy();r[:,:3]=[off(p) for p in v];F.append([r,back,t])
            if lens:s.k.F.append([v,lens,t])
        s.k._b=None;q=Sk(F);s.sub.append(q);return q
    def rise(s,q,pr,P,h,m,wall=None,x=0,only=None,tag=None):
        """raise part of a surface q (shell or floor of a recess) by h"""
        if not s.hi:q.cut(pr,P,m,x=x,only=only,tag=tag);return
        S,G=q.cut(pr,P,None,x=x,hole=True,only=only,tag=tag);off=lambda p:p[:3]+p[3:6]*h
        for a,b in S:
            if np.linalg.norm(a[:3]-b[:3])>1e-6:s.b.face([a[:3],b[:3],off(b),off(a)],wall or m,None,True)
        F=[]
        for v,_,t in G:r=v.copy();r[:,:3]+=r[:,3:6]*h;F.append([r,m,t])
        s.sub.append(Sk(F))
    def seam(s,pr,pts,w=.0055,m='gap',x=0,sym=False,**k):
        if not s.hi:return
        for p,q in zip(pts,pts[1:]):
            e=(np.array(q)-p)/max(np.hypot(*(np.array(q)-p)),1e-9)*w*.45;s.cut(pr,bar(np.array(p)-e,np.array(q)+e,w),m,x=x,sym=sym,**k)
    def strip(s,pr,U,w,d,h,m,x=0,n=None,ch=.25,cap=True,tag=None,taper=None):
        """bar laid along chart points U, w wide across, standing from depth -d to height h over the surface"""
        if n:
            U=np.array(U,float);l=np.r_[0,np.cumsum(np.hypot(*np.diff(U,axis=0).T))];q=np.linspace(0,l[-1],n+1);U=np.c_[np.interp(q,l,U[:,0]),np.interp(q,l,U[:,1])]
        ch=ch if w>.0155 else 0;R=[];P=[s.k0.pt(pr,u,z,x,tag=tag) for u,z in U];P=[p for p in P if p is not None]
        if len(P)<2:return
        X=np.array([p[:3] for p in P]);N=np.array([p[3:6] for p in P]);T=np.gradient(X,axis=0);T=unit(T);A=unit(np.cross(N,T));N=np.cross(T,A)
        for i in range(len(X)):
            ww=w*(taper[0]+(taper[1]-taper[0])*i/(len(X)-1) if taper else 1);a,o=A[i]*ww/2,N[i];c=min(ch*ww,.4*(h+d));R.append([X[i]+a-o*d,X[i]+a+o*(h-c),X[i]+a*(1-2*c/ww)+o*h,X[i]-a*(1-2*c/ww)+o*h,X[i]-a+o*(h-c),X[i]-a-o*d] if ch else [X[i]+a-o*d,X[i]+a+o*h,X[i]-a+o*h,X[i]-a-o*d])
        for u,v in zip(R,R[1:]):
            for j in range(len(u)-1):s.b.face([u[j],u[j+1],v[j+1],v[j]],m,None,True)
        if cap:s.b.face(R[0][::-1],m);s.b.face(R[-1],m)
# ---------------------------------------------------------------- the shell
def pchip(x,Y,q):
    """monotone cubic through (x,Y) along axis 0"""
    x=np.asarray(x,float);h=np.diff(x);d=np.diff(Y,axis=0)/h[:,None];m=np.zeros_like(Y);m[0],m[-1]=d[0],d[-1]
    a,b=d[:-1],d[1:];w1,w2=(2*h[1:]+h[:-1])[:,None],(h[1:]+2*h[:-1])[:,None]
    with np.errstate(divide='ignore',invalid='ignore'):k=np.where(a*b>0,(w1+w2)/(w1/a+w2/b),0)
    m[1:-1]=k;i=np.clip(np.searchsorted(x,q)-1,0,len(x)-2);t=((q-x[i])/h[i])[:,None];H=h[i][:,None]
    return Y[i]*(1+2*t)*(1-t)**2+m[i]*H*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)-m[i+1]*H*t*t*(1-t)
def pick(G,NN,n,ax,must=(),k=.55):
    """n+1 indices along axis ax of a fine grid: more where it turns, `must` kept"""
    P=np.moveaxis(G,ax,0);M=np.moveaxis(NN,ax,0);d=np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1);d/=d.sum();a=np.linalg.norm(np.diff(M,axis=0),axis=2);a=np.sort(a,1)[:,-max(2,a.shape[1]//3):].mean(1);a=np.minimum(a,np.quantile(a,.97));a/=a.sum()
    c=np.r_[0,np.cumsum((1-k)*d+k*a)];ix=set(np.searchsorted(c,np.linspace(0,1,n+1)-1e-9).clip(0,len(c)-1).tolist())|{0,len(c)-1};ix=sorted(ix)
    for m in must:ix=[i for i in ix if abs(i-m)>1 or i in(0,len(c)-1) or i in must]+[m]
    return np.array(sorted(set(ix)))
def shell(C,lod,n=None):
    """C: L, Sf, Sr (stations where the corners end), lev [(W,F,R,nf,nr,ztable,taper)], rows [(Es,fx,Rs,Rz,Cs,Cz,r,bulge)], disp(X,S,Z)->outward, tdisp(X,S,Z,q)->up, creases [zc(s)], hz"""
    if '_m' not in C:
        L=C['L'];Sf,Sr=C['Sf'],C['Sr'];S=np.linspace(Sf,Sr,C.get('ns',96)+1);nf=26;K=[]
        for W,F,R,n0,n1,zt,tp in C['lev']:
            a=corner(W,Sf-F,n0,nf);a[:,1]+=F;c=corner(W,R-Sr,n1,nf);c[:,1]=R-c[:,1];q=np.r_[a[:-1],np.c_[np.full(len(S),W),S],c[::-1][1:]];q[:,0]*=1-tp*np.clip(abs(q[:,1]-L/2)/(L/2),0,1)**2;K.append(np.c_[q,lin(zt,q[:,1],C.get('hz',.22))[:,0]])
        K=np.array(K);nl,I=K.shape[:2];t=np.linspace(0,nl-1,(nl-1)*13+1);P=pchip(np.arange(nl),K.reshape(nl,-1),t).reshape(len(t),I,3).transpose(1,0,2);T=np.repeat((t/(nl-1))[None],I,0)
        ref=K[nl//2];u=np.r_[0,np.cumsum(np.hypot(*np.diff(ref[:,:2],axis=0).T))]
        d=np.gradient(P[...,:2],axis=0);nr=np.stack([d[...,1],-d[...,0]],-1);nr/=np.maximum(np.linalg.norm(nr,axis=-1,keepdims=True),1e-9);nr[0]=(0,-1);nr[-1]=(0,1)
        if C.get('disp'):e=C['disp'](P[...,0],P[...,1],P[...,2])*(1-sst(.93,1,T));P[...,:2]+=nr*e[...,None];P[0,:,0]=P[-1,:,0]=0
        E=P[:,-1];r=lin(C['rows'],E[:,1],C.get('hr',.06));r=np.where(np.isnan(r),0,r);Q=[];TP=[];ng,nc,nt=12,12,40
        for e,(fx,Rs,Rz,Cs,Cz,rr,bu) in zip(E,r):
            Rr=np.array((e[0]*fx,Rs,Rz));l=np.linalg.norm(e-Rr);w=Rr[0];d_=min(rr,l*.45,w*.45);pw=C.get('crown',2.2)
            para=lambda x:np.array((x,Rs+(Cs-Rs)*(1-(x/max(w,1e-9))**2),Rz+(Cz-Rz)*(1-abs(x/max(w,1e-9))**pw)))
            a=Rr+(e-Rr)*(d_/max(l,1e-9));c=para(w-d_);pts=[];qs=[]
            for t_ in np.linspace(0,1,ng+1):p=e+(a-e)*t_;p=p+np.array((bu*4*t_*(1-t_),0,0));pts.append(p);qs.append(2-.95*t_)
            for t_ in np.linspace(0,1,nc+1)[1:]:pts.append((1-t_)**2*a+2*t_*(1-t_)*Rr+t_*t_*c);qs.append(1.05-(1.05-(w-d_)/max(w,1e-9))*t_ if w>1e-6 else 1.05-t_)
            for t_ in np.linspace(0,1,nt+1)[1:]:pts.append(para((w-d_)*(1-t_)));qs.append((w-d_)/max(w,1e-9)*(1-t_) if w>1e-6 else 0)
            TP.append(pts);Q.append(qs)
        TP=np.array(TP);Q=np.array(Q)
        if C.get('tdisp'):TP[...,2]+=C['tdisp'](TP[...,0],E[:,1][:,None]*np.ones_like(Q),TP[...,2],Q)*sst(2,1.9,Q)
        G=np.concatenate([P,TP[:,1:]],1);J=P.shape[1];v=G.reshape(-1,3);_,inv=np.unique(np.round(v/2e-5).astype(int),axis=0,return_inverse=True);inv=inv.ravel();ii=np.arange(len(v)).reshape(G.shape[:2])
        n_=np.cross(G[1:,1:]-G[:-1,:-1],G[:-1,1:]-G[1:,:-1]);s_=np.zeros((inv.max()+1,3))
        for q in(ii[:-1,:-1],ii[1:,:-1],ii[1:,1:],ii[:-1,1:]):np.add.at(s_,inv[q.ravel()],n_.reshape(-1,3))
        mid=np.zeros(len(s_),bool);mid[inv[np.abs(v[:,0])<1e-6]]=1;s_[mid,0]=0;N=unit(s_)[inv].reshape(G.shape);A=np.repeat(u[:,None],G.shape[1],1);Bc=np.empty(G.shape[:2]);Bc[:,:J]=u[-1]-u[:,None];A[:,J-1+1:]=E[:,1][:,None];Bc[:,J:]=Q[:,1:]
        C['_m']=dict(G=G,N=N,A=A,B=Bc,J=J,E=E,U=u[-1],T=T,S=ref[:,1],lev0=P[:,0])
    m=C['_m'];G,N,J=m['G'],m['N'],m['J'];nc,nb,nt=n or C.get('n',{}).get(lod) or {3:(150,40,34),2:(35,8,10),1:(11,4,5),0:(7,2,2)}[lod];st=m['S'];must=[int(np.argmin(abs(m['E'][:,1]-q))) for q in (C.get('knots',()) if lod>1 else C.get('knots1',()))]
    if lod==0 and must:must=must[:-1]+[14,len(G)-13]
    ci=pick(G,N,nc,0,must) if lod or not must else np.array(sorted({0,len(G)-1,*must}));tb=pick(G[:,:J],N[:,:J],nb,1,k=.4);tt=pick(G[:,J-1:],N[:,J-1:],nt,1,k=.45)
    if lod==1:tt=np.array([0,12,18,24,64]) if nt==5 else tt
    if lod==0:tb=np.array([0,int((J-1)*.55),J-1]);tt=np.array([0,18,64])
    tb=(tb/(J-1)).tolist();cr=[c for c in C.get('creases',()) if lod>1];TC=[]
    for zc in cr:
        z=G[:,:J,2];s_=G[:,J//2,1];tc=np.array([np.interp(zc(s_[i]),z[i],np.linspace(0,1,J)) for i in range(len(G))]).clip(.06,.94);TC.append(tc)
    TC.sort(key=lambda q:q.mean());mean=[q.mean() for q in TC]
    if TC:
        e=.011;tb=sorted([q for q in tb if all(abs(q-w)>.028 for w in mean)]+[w+o for w in mean for o in(-e,0,e)])
    tb=np.array(tb);F=[];rows=[]
    for i in ci:
        t=np.interp(tb,[0,*mean,1],[0,*[q[i] for q in TC],1])*(J-1);j=np.minimum(t.astype(int),J-2);f=(t-j)[:,None];a=G[i,j]*(1-f)+G[i,j+1]*f;nn=unit(N[i,j]*(1-f)+N[i,j+1]*f);b_=np.c_[a,nn,m['A'][i,j],m['B'][i,j]]
        t_=tt[1:]+J-1;c_=np.c_[G[i,t_],N[i,t_],m['A'][i,t_],m['B'][i,t_]];top0=np.r_[a[-1],nn[-1],m['E'][i,1],2.];rows.append((b_,np.r_[top0[None],c_]))
    k=Sk();P0=C.get('paint','paint')
    for tag,ix in(('b',0),('t',1)):
        g=np.array([r[ix] for r in rows])
        for sg in(1,-1):
            h=g.copy()
            if sg<0:h[...,0]*=-1;h[...,3]*=-1;h[...,6 if tag=='b' else 7]*=-1
            if sg<0 and tag=='b':h[...,7]*=-1
            for i in range(h.shape[0]-1):
                for j in range(h.shape[1]-1):
                    v=np.array([h[i,j],h[i+1,j],h[i+1,j+1],h[i,j+1]]);v=v if sg>0 else v[::-1];e=[l for l in range(4) if np.abs(v[l,:3]-v[l-1,:3]).max()>2e-5]
                    if len(e)>2:F.append([v[e],P0,tag])
    k.F=F;return k
# ---------------------------------------------------------------- triangles out
def tj(F):
    """polygons [(rows, material)] welded; vertices of neighbours put into edges they lie on, so that no hairline gaps open"""
    ix={};X=[];P=[]
    for v,m in F:
        g=[];h=[]
        for r in v:
            q=(round(r[0]*2500),round(r[1]*2500),round(r[2]*2500));i=ix.get(q)
            if i is None:i=ix[q]=len(X);X.append(r[:3])
            if i not in g:g.append(i);h.append(r[3:6])
        if len(g)>2:P.append((g,h,m))
    E={}
    for g,_,_ in P:
        for i in range(len(g)):a,b=g[i],g[(i+1)%len(g)];e=(min(a,b),max(a,b));E[e]=E.get(e,0)+1
    bd=[e for e,c in E.items() if c==1]
    if bd:
        bv=np.array(sorted({i for e in bd for i in e}));Y=np.array(X)[bv];ins={}
        for e in bd:
            a,c=X[e[0]],X[e[1]];d=c-a;l=np.linalg.norm(d)
            if l<.0015:continue
            t=(Y-a)@d/l/l;w=np.where((t>1e-3)&(t<1-1e-3))[0];h=np.linalg.norm(Y[w]-a-t[w][:,None]*d,axis=1);w=w[h<3.5e-4]
            if len(w):ins[e]=[(t[i],int(bv[i])) for i in w[np.argsort(t[w])]]
        for q,(g,h,m) in enumerate(P):
            n=len(g);G=[];H=[]
            if not any((min(g[i],g[i-1]),max(g[i],g[i-1])) in ins for i in range(n)):continue
            for i in range(n):
                j=(i+1)%n;G.append(g[i]);H.append(h[i]);l=ins.get((min(g[i],g[j]),max(g[i],g[j])))
                for t,x in (() if not l else l if g[i]<g[j] else [(1-t,x) for t,x in l[::-1]]):
                    if x not in g and x not in G:G.append(x);H.append(h[i]*(1-t)+h[j]*t)
            P[q]=(G,H,m)
    return X,P
def tri_poly(X,g):
    """triangles of a nearly flat polygon without slivers or lost points: ears with the best shape first"""
    if len(g)==3:return [(0,1,2)]
    p=np.array([X[i] for i in g]);n=np.zeros(3)
    for i in range(1,len(p)-1):n+=np.cross(p[i]-p[0],p[i+1]-p[0])
    ix=list(range(len(g)));T=[]
    while len(ix)>3:
        best=None
        for i in range(len(ix)):
            a,b,c=p[ix[i-1]],p[ix[i]],p[ix[(i+1)%len(ix)]];cr=np.cross(b-a,c-a)@n;l=max(np.linalg.norm(b-a),np.linalg.norm(c-b),np.linalg.norm(a-c));s=cr/(l*l+1e-12)
            if best is None or s>best[0]:best=(s,i)
        i=best[1];T.append((ix[i-1],ix[i],ix[(i+1)%len(ix)]));ix.pop(i)
    T.append(tuple(ix));return T
def soup_skin(ks):
    """-> triangles P (n,3,3), N, material names"""
    P,N,M=[],[],[]
    for k in ks:
        if not k.F:continue
        X,Q=tj([(f[0],f[1]) for f in k.F])
        for g,h,m in Q:
            for t in tri_poly(X,g):P.append([X[g[i]] for i in t]);N.append([h[i] for i in t]);M.append(m)
    return (np.array(P),unit(np.array(N)),np.array(M,object)) if P else (np.zeros((0,3,3)),np.zeros((0,3,3)),np.zeros(0,object))
def soup_b(b,crease=50):
    if not b.f:return np.zeros((0,3,3)),np.zeros((0,3,3)),np.zeros(0,object)
    v=np.array(b.v);T=[];M=[];S=[]
    for f,m,sm in zip(b.f,b.m,b.sm):
        for i in range(1,len(f)-1):T.append((f[0],f[i],f[i+1]));M.append(b.mats[m]);S.append(sm)
    T=np.array(T);M=np.array(M,object);S=np.array(S);P=v[T];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-10;P,n,M,S,T=P[k],n[k],M[k],S[k],T[k];un=unit(n);N=np.repeat(un[:,None],3,1)
    if S.any():
        _,w=np.unique(np.round(P.reshape(-1,3)/2e-5).astype(int),axis=0,return_inverse=True);w=w.ravel().reshape(-1,3);D={}
        for i in np.where(S)[0]:
            for q in w[i]:D.setdefault(int(q),[]).append(i)
        c=math.cos(math.radians(crease))
        for i in np.where(S)[0]:
            for j in range(3):a=np.array(D[int(w[i,j])]);a=a[un[a]@un[i]>c];N[i,j]=n[a].sum(0)
        N=unit(N)
    return P,N,M
def bake(o):
    """Body -> {P,N,M,bone,glass}; y centred"""
    out=[]
    for bone,q in((0,soup_skin([o.k]+o.sub if o.k else o.sub)),(0,soup_b(o.b)),(1,soup_b(o.w[0])),(2,soup_b(o.w[1])),*((0,s) for s in o.soups)):
        if len(q[0]):out.append((q[0],q[1],q[2],np.full(len(q[0]),bone),q[3] if len(q)>3 else np.ones((len(q[0]),3,3))))
    P,N,M,W,T=[np.concatenate([q[i] for q in out]) for i in range(5)];P=P-A3(0,o.L/2,0);a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);k=a>2e-8;M=np.array([OLD.get(m,m) for m in M],object);return dict(P=P[k],N=N[k],M=M[k],W=W[k],T=T[k])
# ---------------------------------------------------------------- pack
BLOB=[];off=0
def blob(a):
    global off
    b=a.tobytes();o=off;BLOB.append(b);off+=len(b);q=-off%4;BLOB.append(b'\0'*q);off+=q;return o
GLASS=('glass','lens')
def calm(P,N,k,lim=.90):
    """corners at one place with the same material and nearly the same normal share one normal: fewer vertices"""
    p=np.round(P.reshape(-1,3)/SCALE).astype(int);n=N.reshape(-1,3).copy();K=np.c_[p,np.repeat(k,3)];_,inv=np.unique(K,axis=0,return_inverse=True);inv=inv.ravel();o=np.argsort(inv,kind='stable');e=np.r_[0,np.flatnonzero(np.diff(inv[o]))+1,len(o)]
    for a,b in zip(e,e[1:]):
        if b-a<2:continue
        ix=o[a:b];q=n[ix];free=np.ones(len(ix),bool)
        if (q@q[0]>.99999).all():continue
        while free.any():
            s=np.flatnonzero(free)[0];g=free&(q@q[s]>lim);g[s]=True;m=q[g].sum(0);n[ix[g]]=m/max(np.linalg.norm(m),1e-9);free&=~g
    return n.reshape(N.shape)
def weld(d,glass):
    P,N,M,W=d['P'],d['N'],d['M'],d['W'];fn=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));N=np.where((np.linalg.norm(N,axis=2)<.5)[...,None],fn[:,None],N);n=len(P);_,mi=np.unique(M.astype(str),return_inverse=True);N=calm(P,N,mi.ravel()*8+W);c=np.array([MAT[m][0] for m in M]);r=np.array([MAT[m][1] for m in M]);me=np.array([MAT[m][2] for m in M]);f=np.array([MAT[m][3] for m in M]);r3=lambda a:np.repeat(a,3)
    p=np.round(P.reshape(-1,3)/SCALE);assert np.abs(p).max()<32767,np.abs(p).max();p=np.c_[p,r3(f)].astype('i2');N=N.reshape(-1,3);nn=np.c_[np.round(N*127),r3(np.round(me*127))].astype('i1');c=np.c_[np.round(np.sqrt(np.clip(np.repeat(c,3,0)*d['T'].reshape(-1,3),0,1))*255),r3(np.clip(np.round(r*255),1,255))].astype('u1')
    ids=np.zeros((n*3,4),'u1');ids[:,0]=r3(W);wt=np.zeros((n*3,4),'u1');wt[:,0]=255;fg=r3(np.array([str(x)[:2]=='f_' for x in M]));K=np.c_[p,np.round(nn/np.where(r3(f)==12,3.,np.where(fg,26.,12.))[:,None]),np.where(fg[:,None],c//14,c),ids].astype('i4');K=np.ascontiguousarray(K).view([('',K.dtype)]*K.shape[1]).ravel();_,i,inv=np.unique(K,return_index=True,return_inverse=True);F=inv.reshape(-1,3);k=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);g=np.isin(M,GLASS) if glass else np.zeros(n,bool);u,q=np.unique(F[k],return_inverse=True);i=i[u];F_=np.zeros_like(F);F_[k]=q.reshape(-1,3);return p[i],nn[i],c[i],ids[i],wt[i],F_[k&~g],F_[k&g]
def rx(a):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def matrices(ax,r):
    """body still, both axles one turn in 48 steps"""
    m=np.zeros((NF,NB,3,4),'f4');m[:,:,:3,:3]=np.eye(3)
    for j in range(NF):
        for b,y in enumerate(ax):R=rx(360*j/NF);o=A3(0,y,r[b]);m[j,b+1,:,:3]=R;m[j,b+1,:,3]=o-R@o
    return m
def write(parts,fn=OUT):
    global BLOB,off
    BLOB=[];off=0;A=[];MM=[];tot=[]
    for d in parts:
        L=[];MAT.update(d.get('mat',{}))
        for lv in(2,1,0):
            p,n,c,i,w,F,G=weld(d['lod'][lv],lv==2);assert len(p)<65536;q=dict(nv=len(p),ni=int(F.size),pos=blob(p),nor=blob(n),col=blob(c),bid=blob(i),bwt=0,idx=blob(F.astype('u2')))
            if len(G):q.update(gidx=blob(G.astype('u2')),gni=int(G.size))
            L.append(q)
        P=d['lod'][2]['P'].reshape(-1,3);h=np.abs(P).max(0);A.append(dict(name=d['name'],kind=d['kind'],mpc=round(2*math.pi*d['r'][0],4),half=[round(float(v),3) for v in h],h=round(float(P[:,2].max()),3),share=d['share'],axles=[round(float(v),3) for v in d['ax']],lamps=[[round(float(v),3) for v in q] for q in d['lamps']],lod=L));MM.append(matrices(d['ax'],d['r']))
        t=[(q['ni']+q.get('gni',0))//3 for q in L];tot.append(t);print('ASSET',d['name'],d['kind'],'tris',t,'glass',L[0].get('gni',0)//3,'verts',[q['nv'] for q in L],'half',A[-1]['half'],'share',d['share'],flush=True)
    one=np.zeros((max(q['nv'] for a in A for q in a['lod']),4),'u1');one[:,0]=255;one=blob(one)     # every corner hangs on one bone: all levels read the same weights
    for a in A:
        for q in a['lod']:q['bwt']=one
    o=blob(np.stack(MM).astype('<f4'));open(fn+'.bin.tmp','wb').write(b''.join(BLOB));json.dump(dict(frames=NF,bones=NB,mats=o,scale=SCALE,assets=A),open(fn+'.json.tmp','w'),separators=(',',':'));os.replace(fn+'.bin.tmp',fn+'.bin');os.replace(fn+'.json.tmp',fn+'.json');print('PACK',len(A),'assets',round(off/1e6,2),'MB',round(time.time()-t0,1),'s',flush=True)
def cache(d):
    os.makedirs(CACHE,exist_ok=True);d['mat']={m:MAT[m] for lv in d['lod'].values() for m in set(lv['M'].tolist())};f=f"{CACHE}/{d['name']}.pkl";pickle.dump(d,open(f+'.tmp','wb'));os.replace(f+'.tmp',f)
def _bv(s):
    if s.bv is None:
        from mathutils.bvhtree import BVHTree
        X=[];G=[]
        for f in s.F:G.append(tuple(range(len(X),len(X)+len(f[0]))));X+=[tuple(p[:3]) for p in f[0]]
        s.bv=BVHTree.FromPolygons(X,G)
    return s.bv
def ray(s,o,d):
    h=_bv(s).ray_cast(V(o),V(d).normalized());return (h[0],h[1]) if h[0] else (None,None)
Sk.ray=ray
def clip(P,p,q):
    """part of a convex polygon to the left of the line p->q"""
    P=ccw(P);p,q=np.array(p,float),np.array(q,float);d=q-p;h=[d[0]*(a[1]-p[1])-d[1]*(a[0]-p[0]) for a in P];O=[]
    for i in range(len(P)):
        j=(i+1)%len(P)
        if h[i]>=0:O.append(P[i])
        if h[i]*h[j]<0:t=h[i]/(h[i]-h[j]);O.append(tuple(np.array(P[i])*(1-t)+np.array(P[j])*t))
    return O
def mirrorx(P):return [(-a,b) for a,b in P]
# ---------------------------------------------------------------- parts
def pad(b,c,h,m,R=None,r=.35,n=1,puff=0.):
    """cushion: box with rounded edges, all smooth; h half sizes, R columns = axes"""
    c=np.asarray(c,float);h=np.asarray(h,float);R=np.eye(3) if R is None else np.asarray(R,float);q=min(h)*2*r;a=np.linspace(-1,1,3 if puff else 2);seg=2*n+2
    def P(u,v):   # lat-long superellipsoid with flat faces
        cu,su,cv,sv=np.cos(u),np.sin(u),np.cos(v),np.sin(v);f=lambda t,e:np.sign(t)*abs(t)**e;return A3(f(cv,.32)*f(cu,.32),f(cv,.32)*f(su,.32),f(sv,.32))
    U=np.concatenate([np.linspace(k*math.pi/2+.32,k*math.pi/2+math.pi/2-.32,3) for k in range(4)]);Vv=[-math.pi/2,-1.05,-.62,.62,1.05,math.pi/2] if n else [-math.pi/2,-.8,.8,math.pi/2]
    G=[[c+R@(P(u,v)*h) for u in U] for v in Vv]
    for i in range(len(Vv)-1):
        for j in range(len(U)):
            k=(j+1)%len(U)
            if i==0:b.face([G[0][0],G[1][k],G[1][j]],m,None,True)
            elif i==len(Vv)-2:b.face([G[i][j],G[i][k],G[-1][0]],m,None,True)
            else:b.face([G[i][j],G[i][k],G[i+1][k],G[i+1][j]],m,None,True)
def rotx(a):return rx(a)
def xf(sg,x,y,z):return Matrix.Translation((x,y,z))@V((sg,0,0)).to_track_quat('Z','Y').to_matrix().to_4x4()
def lathe(b,prof,m,n):
    b.lathe(prof,m,n,smooth=True)
    if len(prof)>1:   # flat rings too take smooth normals, which shares their corners
        for i in range(len(b.sm)-1,-1,-1):
            if b.sm[i]:break
            b.sm[i]=True
def spoke(b,a,path,m,ms,sg=1):
    """one arm of a wheel, open at the back; path: (radius, sideways, half width, z of its face)"""
    d=A3(math.cos(a),math.sin(a),0);e=A3(-d[1],d[0],0);k=A3(0,0,1);R=[]
    for r,s,h,z in path:c=d*r+e*s+k*z;R.append([c-e*h*1.06-k*.026,c-e*h,c+e*h,c+e*h*1.06-k*.026])
    for A,C_ in zip(R,R[1:]):
        for i in range(3):b.face([A[i],A[i+1],C_[i+1],C_[i]][::-1],m if i==1 else ms,None,True)
def wheel(o,x,s,r,w,sg,ax,style='twin5',rim=None,cols=('alloy','alloyd'),spin=.0):
    """outer tyre face at |x|, axle ax (0 front, 1 rear)"""
    b=o.w[ax];rr=rim or r*.70;f,sd=cols
    if o.lod==0:
        n=8;p=[(s+r*math.sin(2*math.pi*(i+.5)/n),r-r*math.cos(2*math.pi*(i+.5)/n)) for i in range(n)];q=[(x,y,z) for y,z in p];b.face(q if sg>0 else q[::-1],'tyre')
        i=[(x+sg*.012,s+rr*.92*math.sin(2*math.pi*(j+.5)/4),r-rr*.92*math.cos(2*math.pi*(j+.5)/4)) for j in range(4)];b.face(i if sg>0 else i[::-1],f);return
    b.push(xf(sg,x-sg*w,s,r));L=lambda prof,m,n,sm=True:lathe(b,prof,m,n)
    if o.lod==1:
        n=12;L([(0,w*.15),(rr,w*.15)],'under',n);L([(rr,w*.15),(r,w*.2),(r,w*.86),(rr,w*.97)],'tyre',n);L([(rr,w*.96),(rr*.88,w*.8),(0,w*.72)],sd,n)
        k=5 if style!='steel' else 6
        for i in range(k):
            a=2*math.pi*(i+.25)/k;d=V((math.cos(a),math.sin(a),0));e=V((-d.y,d.x,0));z=V((0,0,w*.94));h=.13 if style not in('aero','steel') else .24;b.face([d*rr*.95-e*rr*h+z,d*rr*.95+e*rr*h+z,e*rr*.17+z,-e*rr*.17+z],f)
        b.pop();return
    n=28;L([(rr*.98,.012),(r*.97,.004),(r,.036)],'tyre',n);z=[.036,w*.47,w*.53,w-.040]
    for i in range(3):L([(r,z[i]),(r,z[i+1])],'groove' if i%2 else 'tyre',n)
    L([(r,w-.040),(r*.988,w-.018),(r*.955,w-.006),(rr*1.16,w),(rr*1.055,w-.005),(rr*1.02,w-.011)],'tyre',n)
    if style!='bike':L([(0,w*.09),(rr*.90,w*.09),(rr*.99,.013)],'under',14);L([(rr*1.02,w-.011),(rr*1.005,w-.003),(rr*.965,w-.005),(rr*.94,w-.022),(rr*.89,w*.10)],f if style!='aero' else sd,n);L([(rr*.89,w*.12),(0,w*.12)],'under',16);L([(rr*.70,w*.34),(rr*.70,w*.42),(rr*.36,w*.42),(rr*.34,w*.55)],'disc',18)
    D=w-.016;tw=2*math.pi;P=lambda *q:[(rr*a,rr*c,rr*h,D-z) for a,c,h,z in q]
    if style=='twin5':
        for i in range(5):
            a=tw*(i+spin)/5
            for q in(-1,1):spoke(b,a,P((.17,q*.055,.050,.026),(.42,q*.085,.048,.014),(.72,q*.135,.050,.003),(.965,q*.185,.062,.004)),f,sd)
    elif style=='y5':
        for i in range(5):
            a=tw*(i+spin)/5;spoke(b,a,P((.15,0,.105,.030),(.36,0,.088,.016),(.50,0,.095,.010)),f,sd)
            for q in(-1,1):spoke(b,a,P((.46,q*.045,.050,.012),(.70,q*.150,.042,.004),(.965,q*.265,.050,.004)),f,sd)
    elif style=='multi10':
        for i in range(10):spoke(b,tw*(i+spin)/10,P((.17,0,.046,.028),(.42,0,.040,.013),(.72,0,.044,.003),(.965,0,.060,.004)),f,sd)
    elif style=='turbine':
        for i in range(9):spoke(b,tw*(i+spin)/9,P((.17,0,.050,.024),(.42,.045,.062,.012),(.70,.060,.080,.004),(.965,.020,.105,.004)),f if i%1==0 else sd,sd)
    elif style=='five':
        for i in range(5):spoke(b,tw*(i+spin)/5,P((.15,0,.130,.030),(.42,0,.105,.012),(.72,0,.115,.003),(.965,0,.160,.004)),f,sd)
    elif style=='aero':   # flat cover with five wide blades
        for i in range(5):
            a=tw*(i+spin)/5;spoke(b,a,P((.12,0,.120,.010),(.45,.01,.215,.006),(.80,.02,.340,.003),(.965,.02,.330,.004)),f,sd)
            spoke(b,a+tw/10,P((.40,0,.050,.018),(.70,0,.085,.015),(.95,0,.120,.013)),sd,sd)
    elif style=='steel':  # pressed steel disc with hand holes
        L([(rr*.95,w-.030),(rr*.84,w-.016),(rr*.64,w-.012),(rr*.47,w-.036),(rr*.42,w-.036)],f,n);L([(rr*.42,w-.036),(rr*.40,w-.006),(rr*.32,w+.004),(rr*.12,w+.008),(0,w+.008)],sd,20)
        for i in range(8):
            a=tw*i/8;d=V((math.cos(a),math.sin(a),0));e=V((-d.y,d.x,0));c=d*rr*.745+V((0,0,w-.0125));b.face([c+d*math.cos(j*tw/9)*rr*.062+e*math.sin(j*tw/9)*rr*.085+V((0,0,-.016*math.cos(j*tw/9)*.18)) for j in range(9)],'under')
        for i in range(6):a=tw*(i+.5)/6;b.at(rr*.53*math.cos(a),rr*.53*math.sin(a),w-.030);b.lathe([(.013,0),(.013,.014),(0,.020)],'chrome',6);b.pop()
    elif style=='cap':    # plastic trim of a small city car or van: seven holes
        L([(rr*.99,w-.012),(rr*.80,w-.006),(rr*.45,w-.002),(rr*.20,w-.004),(0,w-.002)],f,n)
        for i in range(7):
            a=tw*i/7;d=V((math.cos(a),math.sin(a),0));e=V((-d.y,d.x,0));z_=V((0,0,w-.0025));b.face([d*rr*.84-e*rr*.13+z_-V((0,0,.003)),d*rr*.84+e*rr*.13+z_-V((0,0,.003)),d*rr*.50+e*rr*.055+z_,d*rr*.50-e*rr*.055+z_],'under')
    if style not in('steel','cap','bike'):
        L([(rr*.22,w*.35),(rr*.215,D-.026),(rr*.185,D-.020),(rr*.10,D-.017),(rr*.095,D-.019),(0,D-.018)],sd if style=='aero' else f,15)
        for i in range(5):a=tw*(i+.5+spin)/5;b.face([(rr*.155*math.cos(a)+.010*math.cos(j*tw/6),rr*.155*math.sin(a)+.010*math.sin(j*tw/6),D-.0145) for j in range(6)],'alloyb')
    b.pop()
    if style not in('steel','cap','bike','aero'):   # the caliper stands still
        c=[];q=o.b;a0=.5 if ax==0 else -.5
        for t in np.linspace(-.42,.42,5):
            a=t+(0 if ax else math.pi);c.append([(x-sg*(w*.58),s+rr*k*math.cos(a),r+rr*k*math.sin(a)) for k in(.50,.80)]+[(x-sg*(w*.30),s+rr*k*math.cos(a),r+rr*k*math.sin(a)) for k in(.78,.52)])
        loft(q,c if sg<0 else [e[::-1] for e in c],'caliper',True,True)
def arches(o,A,zc,R,xi,lip='paint',zf=.2):
    n={2:32,1:12,0:0}[o.lod]
    if not n:return
    for a in A:
        for sg in(1,-1):
            S,_=o.cut('side',circ(a,zc,R,n,math.pi/n),None,x=sg,hole=True)
            if o.hi:
                g=lambda p:A3(p[0]-sg*.022,a+(p[1]-a)*.985,zc+(p[2]-zc)*.985)
                for p,q in S:o.b.face([p[:3],q[:3],g(q),g(p)],lip,None,True)
                S=[(g(p),g(q)) for p,q in S]
            for p,q in S:o.b.face([p[:3],q[:3],(xi*sg,q[1],q[2]),(xi*sg,p[1],p[2])],'under',None,True)
            c=[(xi*sg,y,max(z,zf)) for y,z in circ(a,zc,R,18 if o.hi else n,math.pi/n)];o.b.fill(c if sg>0 else c[::-1],'under')
def under(o,C,A,R,xi,zf,zc):
    """dark underside, narrow between the wheels"""
    if o.lod==0:return
    P=C['_m']['lev0'];P=P[np.unique(np.r_[np.linspace(0,len(P)-1,22 if o.hi else 8).astype(int)])];h=math.sqrt(max(R*R-(zc-zf)**2,1e-6));Y=[q for a in A for q in(a-h,a+h)];s=np.unique(np.r_[P[:,1],[y+e for y in Y for e in(-1e-4,1e-4)]])
    x=np.interp(s,P[:,1],P[:,0]);z=np.interp(s,P[:,1],P[:,2]);x=np.where([any(abs(q-a)<h for a in A) for q in s],np.minimum(x,xi),x)
    for i in range(len(s)-1):
        if s[i+1]-s[i]>2e-3:o.b.face([(-x[i],s[i],z[i]),(-x[i+1],s[i+1],z[i+1]),(x[i+1],s[i+1],z[i+1]),(x[i],s[i],z[i])],'under')
def sidemirror(o,s,z,sg,paint='paint',sc=1.,low='gloss',stalk=True):
    """door mirror on a foot"""
    r=o.pt('side',s,z,sg,tag='t') if o.k0.pt('side',s,z,sg,tag='t') is not None else o.pt('side',s,z,sg);x=r[0];b=o.b
    if o.lod==0:return
    if o.lod==1:c=(x+sg*.15*sc,s-.03,z+.06*sc);b.box(c[0]-.095*sc,c[0]+.095*sc,c[1]-.045,c[1]+.05,c[2]-.06*sc,c[2]+.06*sc,paint,'b');return
    R=[];n=18;cx,cz=x+sg*.165*sc,z+.070*sc
    for t,w,h in((-.092,.30,.26),(-.082,.62,.58),(-.055,.86,.83),(-.010,.98,.97),(.030,1.,1.),(.046,.985,.985)):
        q=[]
        for a in np.linspace(0,2*math.pi,n+1)[:-1]:
            u,v=math.copysign(abs(math.cos(a))**.62,math.cos(a)),math.copysign(abs(math.sin(a))**.70,math.sin(a));q.append((cx+sg*.108*sc*w*u,s+t*sc+.018*abs(u)*u*sc,cz+(.066 if v>0 else .058)*sc*h*v*(1-.16*u)-.006*u))
        R.append(q if sg<0 else q[::-1])
    for A_,D in zip(R,R[1:]):
        for i in range(n):j=(i+1)%n;zz=(A_[i][2]+A_[j][2])/2;b.face([A_[i],A_[j],D[j],D[i]],paint if zz>cz-.030*sc else low,None,True)
    b.face(R[0][::-1],paint,None,True);E=R[-1];c=np.mean(E,0);I=[tuple(c+(np.array(p)-c)*.90) for p in E];J=[(p[0],p[1]-.012,p[2]) for p in I]
    for i in range(n):j=(i+1)%n;b.face([E[i],E[j],I[j],I[i]],low);b.face([I[i],I[j],J[j],J[i]],low)
    b.face(J,'mirror')
    q=[(cx+sg*u*sc*.108,s-.078*sc+.030*abs(u)**2.4+.018*abs(u)*u*sc,cz-.004) for u in np.linspace(.15,.93,6)];pipe(b,q,.0055,'amber',5)     # turn signal
    if stalk:
        f=[(x-sg*.03,s-.045,z-.012),(x-sg*.03,s+.050,z-.012),(x-sg*.03,s+.050,z+.030),(x-sg*.03,s-.045,z+.030)];g=[(cx-sg*.045,s-.035*sc,cz-.040*sc),(cx-sg*.045,s+.030*sc,cz-.040*sc),(cx-sg*.045,s+.030*sc,cz-.010),(cx-sg*.045,s-.035*sc,cz-.010)];loft(b,[f,g] if sg>0 else [f[::-1],g[::-1]],low)
def handle(o,s,z,sg,m='paint',kind='pull',l=.21):
    if not o.hi:return
    if kind=='flush':
        o.cut('side',rnd(quad(s-l/2-.004,s+l/2+.004,z-.018,z+.018),.012,3),'gap',x=sg,tag='b');o.cut('side',rnd(quad(s-l/2,s+l/2,z-.014,z+.014),.010,3),m,x=sg,tag='b');return
    o.sink('side',rnd(quad(s-l*.30,s+l*.22,z-.026,z+.022),.022,3),.014,m,x=sg,tag='b');P=[]
    for t in np.linspace(0,1,8):y=s-l/2+l*t;r=o.pt('side',y,z,sg);P.append(r[:3]+r[3:6]*(.004+.026*min(1,5*min(t,1-t)))+A3(0,0,.003*math.sin(math.pi*t)))
    R=[[(p[0]+sg*.007*math.cos(a),p[1],p[2]+.0125*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]] for p in P];loft(o.b,R if sg<0 else [r[::-1] for r in R],m)
def wiper(o,pts,rear=False):
    """arm and blade on the glass; pts in the top view: pivot, elbow, tip"""
    if not o.hi:return
    f=lambda x,s:(lambda r:r[0] is not None and (np.array(r[0]),np.array(r[1])))(o.k0.ray((x,s,6),(0,0,-1)));Q=[f(*p) for p in pts]
    if not all(Q):return
    a,e,t=[q[0]+q[1]*h for q,h in zip(Q,(.004,.024,.012))];pipe(o.b,[a,a*.75+e*.25+A3(0,0,.012),e,e*.55+t*.45],.0055,'trim',5);R=[]
    for u in np.linspace(0,1,6):q=pts[1][0]+(pts[2][0]-pts[1][0])*u,pts[1][1]+(pts[2][1]-pts[1][1])*u;r=f(*q);R.append(r[0]+r[1]*.009)
    pipe(o.b,R,.0065,'trim',4);b=o.b
    b.push(Matrix.Translation(V(a)));b.lathe([(.016,-.01),(.014,.012),(0,.016)],'trim',7);b.pop()
DIN='/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf';HEIB='/System/Library/Fonts/STHeiti Medium.ttc'
def text(b,s,f,h,m,*a,**k):
    n=len(b.sm)
    if not a and 'font' not in k:k['font']=HEIB
    VE.text(b,s,f,h,m,*a,**{'res':2,**k});b.sm[n:]=[True]*(len(b.sm)-n)
def plate(o,front,z,kind='b',num='I8O36',y=None,frame='trim',prov='京'):
    """number plate standing just clear of the bumper: blue, g green, y yellow"""
    r=o.k0.pt('front' if front else 'rear',0.0001,z);sg=-1 if front else 1;yy=(r[1] if y is None else y)+sg*.010;w=.48 if kind=='g' else .44;h=.14;b=o.b
    def q(x0,x1,z0,z1,d,mm):b.face([(x0,yy+sg*d,z0),(x1,yy+sg*d,z0),(x1,yy+sg*d,z1),(x0,yy+sg*d,z1)][::1 if front else -1],mm)
    m=dict(b='plateb',g='plateg',y='platey')[kind]
    if o.lod<2:q(-w/2,w/2,z-h/2,z+h/2,.004,m if kind!='g' else 'plateg');return
    b.box(-w/2-.009,w/2+.009,yy-.014*sg,yy+.001*sg,z-h/2-.009,z+h/2+.009,frame);q(-w/2,w/2,z-h/2,z+h/2,.002,'platew' if kind!='y' else 'platek');e=.004
    if kind=='g':
        for i in range(4):c=f'plg{i}';t=i/3;MAT[c]=(tuple(np.array(MAT['platem'][0])*(1-t)+np.array(MAT['plateg'][0])*t),.35,0,0);q(-w/2+e,w/2-e,z+h/2-e-(h-2*e)*(i+1)/4,z+h/2-e-(h-2*e)*i/4,.003,c)
    else:q(-w/2+e,w/2-e,z-h/2+e,z+h/2-e,.003,m)
    num+=str(sum(map(ord,num))%10);T=prov+num[0];tc='platew' if kind=='b' else 'platek';xs=-w/2;u=w/(len(num)+1.55);X=[xs+u*.62,xs+u*1.62]+[xs+u*(2.95+i) for i in range(len(num)-1)]
    for c,x in zip(prov+num,X):text(b,c,lambda a,v,x=x,k=.94 if c!=prov else .66:((x+a*k)*(1 if front else -1),yy+sg*.0042,z-(.045 if c!=prov else .036)+v),.124 if c!=prov else .092,tc,DIN if c!=prov else HEIB,al='CENTER',res=1)
    q(-w/2+u*2.18,-w/2+u*2.26,z-.006,z+.006,.004,tc) if front else q(w/2-u*2.26,w/2-u*2.18,z-.006,z+.006,.004,tc)
    for x in(-w*.30,w*.30):b.push(Matrix.Translation((x,yy+sg*.003,z+h/2-.012))@Matrix.Rotation(math.pi/2*(1 if front else -1),4,'X'));b.lathe([(.005,0),(.004,.002),(0,.0025)],'steel',6);b.pop()
def lampunit(o,pr,u,z,r,x=0,m='chrome',core='proj',depth=.0,floor=None,sz=1.,seg=14):
    """projector: chrome ring, dark collar, round lens; faces forward (or back)"""
    if not o.hi:return
    p=o.pt(pr,u,z,x);sg=-1 if pr in('wf','front') else 1;d=V((p[3]*.25,sg,0)).normalized();c=V(p[:3])-V(p[3:6])*depth
    lath(o.b,c,d,[([(r*1.18,-.004),(r*1.18,.006),(r*1.02,.010),(r*.98,.004)],m),([(r*.98,.004),(r*.86,.002)],'gloss'),([(r*.86,.002),(r*.70,.012),(r*.38,.019),(0,.021)],core)],m,seg)
# ---------------------------------------------------------------- people: the figures of m_riders.py (distance fields, painted faces, shaped hands), seated
import a_people_ride as R                      # its triangle tools
WHEEL=dict(c=(0,-.44,.40),r=.185,tilt=24)      # steering wheel seen from the hip point on the seat: forward -y
def steer_hand(side,a=18,W=WHEEL):
    """grip for a hand on the wheel: place, direction of the little finger (down along the rim)"""
    t=math.radians(W['tilt']);u=A3(0,-math.sin(t),math.cos(t));e=A3(side,0,0);k=math.radians(a);return A3(*W['c'])+W['r']*(e*math.cos(k)+u*math.sin(k)),e*math.sin(k)-u*math.cos(k),None
def seat_(H,sex,pose='pass',top=('tee','e9eaea'),bottom='2b2e36',shoes='3a3c40',hair='short',skin=1,seed=1,lean=(-19,-12),look=(6,0),W=WHEEL,glasses=False,hat=None,own=True,kid=False,hc='hair0',bulk=1.,knee=.12):
    """somebody seated: the seat is z=0, the floor .30 below.  own: a private driver, whose clothes the page may recolour (flags 1 3 4); the others only cover their arms in winter (flag 1)"""
    def f(q):
        import m_riders as MR
        G=MR.Ctx('seated');G.q=q;G.Q={2:1.,1:.8,0:.3};cl=lambda n,h,r=.9,fl=0:MR.mat(f'mc_{n}{h}{fl}',h,r,0.,fl)
        m=MR.Man(G,H,'k' if kid else sex,'k' if kid else 'y',bulk,O=(0,.02,.100 if not kid else .085),tp=lean[0],tc=lean[1],look=look,skin=f'skin{skin}',seed=seed);k=m.k;fl=-.30+m.an+.004
        s_=m.th/.413;A_k=[A3(.115*k,.02-.50*s_,fl),A3(-.115*k,.02-.545*s_,fl)]
        if pose in('drive','bar'):A_k[0][1]+=.05
        m.legs(A_k,(0,0),pole=(knee,-1,1.2),yaw=(8,8));lap=lambda i,dx,dy,dz:m.kn[i]*.42+m.hip[i]*.58+A3(dx,dy,dz)
        if pose in('drive','bar'):m.arms(grips=[steer_hand(1,18,W),steer_hand(-1,18,W)],pole=(.55,.35,-.8))
        elif pose=='one':m.arms(W=[None,lap(1,.02,0,.115)],grips=[steer_hand(1,24,W),None],hands=[None,dict(f=(.25,-1,-.10),n=(0,-.1,-1),grip='relax')],pole=(.55,.5,-.7))
        elif pose=='phone':
            cp=m.fw((0,-.27,.30));m.arms(W=[cp+A3(.055,.055,-.065),cp+A3(-.055,.055,-.065)],hands=[dict(f=(-.45,-.45,.75),n=(-.5,.55,.35),grip='phone'),dict(f=(.45,-.45,.75),n=(.5,.55,.35),grip='phone')],pole=(.6,.5,-.7))
        else:m.arms(W=[lap(0,-.03,-.01,.115),lap(1,.03,-.03,.115)],hands=[dict(f=(-.30,-1,-.10),n=(0,-.1,-1),grip='relax'),dict(f=(.30,-1,-.10),n=(0,-.1,-1),grip='relax')],pole=(.6,.5,-.7))
        m.trousers(cl('tr',bottom,.9,4 if own else 0),1.90,1.03 if sex=='m' else .98);m.shoes(cl('sh',shoes,.6),'sole' if shoes[0] in'de' else 'soleb',tris=(330 if q>.4 else 200,90,12));kd,hx=top;c=cl('tp',hx,.9,3 if own else 0);sl=2 if kd in('shirt','jacket') else .62
        m.top(c,sl,.016 if kd!='jacket' else .022,.02,-.055,.528 if kd=='tee' else .522,cuff=.93)
        if kd in('polo','shirt','jacket'):m.collar(c);m.line([(0,z) for z in np.linspace(.49,.40 if kd=='polo' else .10,6)],.0055,c if kd=='polo' else 'trim')
        m.armskin(1.80 if sl==2 else .43,flag=sl!=2,tris=(480 if q>.4 else 300 if q>.28 else 240,150,14));m.head(glasses=glasses,covered=.03 if hat else .045,tris=(800 if q>.4 else 480 if q>.22 else 380,250,16));tt=(420,170,20) if q<=.4 else (760,200,22)
        if hat:m.hair('short',hc,helmet=True,nl=0,tris=(300,90,10));m.cap('cap',cl('cap',hat,.85))
        else:m.hair(hair,hc,wind=.0,tris=tt,nl=0,tailb=16 if q>.4 else 7)
        if pose=='phone':h=MR.Hard(G);t=math.radians(38);Q=np.array([[1,0,0],[0,math.cos(t),math.sin(t)],[0,-math.sin(t),math.cos(t)]]).T;h.box(cp+A3(0,0,.012),(.037,.004,.076),'plas',R=Q);h.done()
        L={}
        for lv in(2,1):
            L[lv]=[]
            for P,F,M,N,w,a in G.T[lv]:L[lv].append((P[F],N[F],np.array(['f_'+str(x) for x in M],object),a[F],{('f_'+x):MR.MT[x] for x in set(M.tolist())}))
        return L
    return f
CAST=dict(
 dm1=seat_(1.74,'m','drive',('shirt','cfd6de'),'2b2e36',seed=31),dm2=seat_(1.72,'m','one',('polo','27364f'),'3b3d42','2a2c30','side',2,32,glasses=True,look=(4,-6)),
 df1=seat_(1.63,'f','drive',('tee','cfa8a4'),'2b2e36','e8e8e5','bob',0,33,look=(5,5),hc='hair1'),df2=seat_(1.65,'f','drive',('shirt','5a6f63'),'2b2e36','e8e8e5','low',3,34),
 pm1=seat_(1.73,'m','pass',('tee','6b7178'),'2b3040','3a3c40','fringe',1,35,look=(5,12),own=False),pf1=seat_(1.61,'f','phone',('tee','e8e2d6'),'4a6488','e8e8e5','bob',3,36,look=(24,-4),own=False,lean=(-14,-7)),
 pf2=seat_(1.62,'f','pass',('shirt','8fa9c4'),'2b2e36','e8e8e5','low',0,37,look=(4,-16),lean=(-12,-6),glasses=True,own=False),pm2=seat_(1.70,'m','pass',('polo','3f5a48'),'4b4f57','e8e8e5','short',2,38,look=(6,18),lean=(-12,-5),own=False),
 pk=seat_(1.24,'m','pass',('tee','e0b23c'),'34507a','e8e8e5','fringe',3,39,look=(2,-22),lean=(-8,-3),own=False,kid=True),
 busd=seat_(1.74,'m','drive',('shirt','dfe5ea'),'17181b','1c1d20','side',2,40,lean=(-10,-3),W=dict(c=(0,-.44,.36),r=.215,tilt=50),own=False),cartd=seat_(1.74,'m','drive',('polo','e6e7e6'),'20222a','1c1d20','side',2,41,lean=(-9,-2),W=dict(c=(0,-.42,.38),r=.18,tilt=30),own=False),
 courier=seat_(1.73,'m','bar',('polo','2c6aa8'),'23252b','3a3c40','short',2,42,lean=(-2,6),W=dict(c=(0,-.44,.36),r=.24,tilt=70),hat='2c5f98',look=(2,0),own=False),
 guard=seat_(1.76,'m','drive',('shirt','1d2740'),'191d2b','17181b','short',1,43,lean=(-9,-2),W=dict(c=(0,-.42,.38),r=.18,tilt=30),hat='151c30',look=(3,0),own=False),guard2=seat_(1.74,'m','pass',('shirt','1d2740'),'191d2b','17181b','short',2,44,lean=(-9,-2),hat='151c30',look=(3,14),own=False),
 worker=seat_(1.70,'m','drive',('shirt','e2701c'),'2d3a52','2a2c30','short',2,45,lean=(-6,2),W=dict(c=(0,-.44,.36),r=.185,tilt=45),hat='d9661c',look=(8,0),own=False))
def slim(L,q_):
    """the close level brought to a budget: face and hair stay as they are, clothes and arms get fixed numbers of triangles; shading and colours come from the nearest old corner"""
    from mathutils.kdtree import KDTree
    lv=0 if q_>.4 else 1 if q_>.28 else 2;GO=dict(f_mc_tp=(700,440,360),f_mc_tr=(480,300,170),f_skin=(230,160,150),f_mc_sh=(180,96,40));R_=[]
    for q in L[2]:
        P,N,M,A,mt=q
        ms=set(M.tolist());go=next((v[lv] for k,v in GO.items() if any(m.startswith(k) for m in ms) and not any('brow' in m for m in ms)),9e9)
        if go>.94*len(P):R_.append(q);continue
        u,i=np.unique(np.round(P.reshape(-1,3)/2e-5).astype(int),axis=0,return_inverse=True);i=i.ravel();X=np.zeros((len(u),3));X[i]=P.reshape(-1,3);F=i.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];Y,G=R.deci(X,F,go)
        kd=KDTree(len(P)*3);[kd.insert(p,j) for j,p in enumerate(P.reshape(-1,3))];kd.balance();kf=KDTree(len(P));[kf.insert(p,j) for j,p in enumerate(P.mean(1))];kf.balance();nr=N.reshape(-1,3);ar=A.reshape(-1,3);T=Y[G];fn=unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]));Q=np.zeros_like(T);B=np.ones_like(T)
        for a in range(len(T)):
            for b in range(3):
                c=[j for _,j,d in kd.find_n(T[a,b],4)];w=nr[c]@fn[a];j=int(np.argmax(w>.2));Q[a,b]=nr[c[j]] if w[j]>.2 else fn[a];B[a,b]=ar[c[j]]
        R_.append((T,Q,M[[kf.find(t.mean(0))[1] for t in T]],B,mt))
    return {2:R_,1:L[1]}
_P={};FIGV='12'
def fig(name,q):
    """{level: parts} of one figure, kept in the cache"""
    k=(name,q);f=f'{CACHE}/people/{name}_{q}_{FIGV}.pkl'
    if k not in _P:
        if os.path.exists(f):_P[k]=pickle.load(open(f,'rb'))
        else:_P[k]=slim(CAST[name](q),q);os.makedirs(CACHE+'/people',exist_ok=True);pickle.dump(_P[k],open(f+'.tmp','wb'));os.replace(f+'.tmp',f)
        print('   figure',name,q,{lv:sum(len(p[0]) for p in L) for lv,L in _P[k].items()},flush=True)
    return _P[k]
def person(o,name,c,q=.5,cutz=None,rot=0,sc=1.,n=0,lite=False):
    """put a seated figure with its seat at c.  q: how fine; cutz: leave out what lies lower than this over the seat; n: only so many triangles (near level)"""
    L=fig(name,q)[2 if o.hi and not lite else 1];tot=sum(len(p[0]) for p in L);S=[]
    for P,N,M,A,mt_ in L:
        MAT.update({a:tuple(b) for a,b in mt_.items()})
        if o.hi and q<=.4 and set(M.tolist())<={'f_lace','f_sock'}:continue
        if cutz is not None and o.hi:g=P[...,2].max(1)>cutz;P,N,M,A=P[g],N[g],M[g],A[g]
        if not len(P):continue
        if n:   # the near level: one colour a part, few triangles
            u,i=np.unique(np.round(P.reshape(-1,3)/2e-5).astype(int),axis=0,return_inverse=True);X=np.zeros((len(u),3));X[i.ravel()]=P.reshape(-1,3);F=i.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];t=int(len(F)*n/tot)
            nm=set(M.tolist())
            if any(k in m for m in nm for k in('sock','lace','trim')):continue
            if any(m.startswith('f_skin') for m in nm):t=max(t,34 if not any('brow' in m or 'lid' in m for m in nm) else 42)
            if t<6:continue
            v,k=np.unique(M.astype(str),return_counts=True);mm=str(v[k.argmax()]);X,F=R.deci(X,F,t);vn=R.vnorm(X,F)[F];fn=unit(np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]))[:,None];vn=np.where((vn*fn).sum(2,keepdims=True)<.15,fn,vn);P,N,M,A=X[F],vn,np.full(len(F),mm,object),np.ones((len(F),3,3))
        S.append((P,N,M,A))
    if not S:return
    P,N,M,A=[np.concatenate([s[i] for s in S]) for i in range(4)];a=math.radians(rot);Q=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);o.soups.append((P@Q.T*sc+A3(*c),N@Q.T,M,A))
# ---------------------------------------------------------------- cabin
def steering(b,c,W=WHEEL,m='dash',seg=20):
    c=A3(*c)+A3(*W['c']);t=math.radians(W['tilt']);b.push(Matrix.Translation(V(c))@Matrix.Rotation(math.pi/2-t,4,'X'));r=W['r'];k=5
    for i in range(seg):
        a,e=2*math.pi*i/seg,2*math.pi*(i+1)/seg
        for j in range(k):
            f,g=2*math.pi*j/k,2*math.pi*(j+1)/k;P=lambda t,q:((r+.015*math.cos(q))*math.cos(t),(r+.015*math.cos(q))*math.sin(t),.015*math.sin(q));b.face([P(a,f),P(e,f),P(e,g),P(a,g)],m,None,True)
    pad(b,(0,0,-.012),(.062,.052,.020),m,n=0)
    for a in(0,180,270):q=math.radians(a);d=A3(math.cos(q),math.sin(q),0);e=A3(-d[1],d[0],0);b.face([d*.05-e*.018,d*r-e*.014,d*r+e*.014,d*.05+e*.018],'trim2');b.face([d*.05+e*.018,d*r+e*.014,d*r-e*.014,d*.05-e*.018],'trim2')
    b.pop();b.tube(tuple(c+A3(0,-.02,-.01)),tuple(c+A3(0,-.30*math.cos(t)-.02,-.30*math.sin(t))),.028,'trim2',6)
def chair(b,x,s,z,m,w=.25,back=24,hr=True,tall=.66):
    """front seat: hips at (x,s,z)"""
    pad(b,(x,s-.17,z-.085),(w,.27,.085),m,rx(6));Q=rx(-back);c=A3(x,s+.10,z);pad(b,c+Q@A3(0,.030,tall*.46),(w*.94,.065,tall*.50),m,Q)
    if hr:pad(b,c+Q@A3(0,.045,tall+.105),(.125,.045,.085),m,Q);[b.tube(tuple(c+Q@A3(q*.05,.045,tall-.04)),tuple(c+Q@A3(q*.05,.045,tall+.06)),.006,'steel',4) for q in(1,-1)]
def bench_(b,s,z,m,w=.62,back=24,n=3,tall=.60):
    pad(b,(0,s-.19,z-.085),(w,.27,.085),m,rx(5));Q=rx(-back);c=A3(0,s+.10,z);pad(b,c+Q@A3(0,.03,tall*.46),(w,.065,tall*.50),m,Q)
    for i in range(n):x=(i-(n-1)/2)*w*2/n*.95;pad(b,c+Q@A3(x,.045,tall+.07),(.115,.040,.065),m,Q,n=0)
def cabin(o,C,W,I):
    """what is seen through the glass.  I: sf front hip station, zf its height, rows [(s,z)], dash (s,z top), sc screen, who [(name,x,row)], range (s0,s1), cols (seat, dash)"""
    if not o.hi:return
    b=o.b;s0,s1=I['range'];ms,md=I.get('cols',('seat','dash'));xw=C['lev'][2][0]-.12;zf,sf=I['zf'],I['sf'];fl=zf-.30
    q=shell(dict(C,creases=(),paint='door'),1,(18,4,6))
    for pr,P,t in o.panes:q.cut(pr,P,None,tag=t,hole=True)
    F=[];s2=C['ax'][1]-C.get('arch',.4)-.03
    for v,m,t in q.F:
        if t=='b' and (v[:,2].max()<fl or v[:,1].max()>s2 and v[:,2].min()<.8) or v[:,1].max()<s0 or v[:,1].min()>s1:continue
        r=v[::-1].copy();r[:,:3]-=r[:,3:6]*.036;r[:,2]=np.maximum(r[:,2],fl);r[:,3:6]*=-1;F.append([r,'door' if t=='b' or v[:,2].mean()<I.get('belt',.95) else 'head',t])
    o.sub.append(Sk(F));b.face([(-xw,s0,fl),(xw,s0,fl),(xw,s1,fl),(-xw,s1,fl)],'carpet');b.face([(-xw,s0,fl),(-xw,s0,fl+.6),(xw,s0,fl+.6),(xw,s0,fl)],'carpet')
    if I.get('shelf'):a,e,z=I['shelf'];b.face([(-xw+.02,a,z),(xw-.02,a,z),(xw-.10,e,z+.02),(-xw+.10,e,z+.02)],'door')
    ds,dz=I['dash'];n=6;prof=[(-.55,dz-.045),(-.18,dz),(-.03,dz-.012),(.015,dz-.06),(.0,dz-.15),(-.06,dz-.24),(-.10,dz-.42)];X=np.linspace(-1,1,n+1)*(xw+.02);G=[[(x,ds+p[0]-.10*(x/xw)**2,p[1]-.015*(x/xw)**2) for p in prof] for x in X]
    for i in range(n):
        for j in range(len(prof)-1):b.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]][::-1],md if j<3 else I.get('dash2',ms if j==3 else 'dash'),None,True)
    dx=I.get('dx',.36);sw=I.get('sc','big')
    if sw=='big':b.push(Matrix.Translation((0,ds+.01,dz+.035))@Matrix.Rotation(math.radians(-14),4,'X'));b.box(-.17,.17,0,.014,-.10,.10,'gloss','n');b.face([(.163,.0145,-.093),(-.163,.0145,-.093),(-.163,.0145,.093),(.163,.0145,.093)],'screen');b.face([(.155,.015,-.085),(.02,.015,-.085),(.02,.015,.085),(.155,.015,.085)],'screenl');b.pop();b.box(dx-.12,dx+.12,ds-.07,ds-.055,dz-.005,dz+.06,'screen')
    else:
        pad(b,(dx,ds-.10,dz+.012),(.17,.12,.050),md,n=0);b.box(-.12,.12,ds+.002,ds+.012,dz-.15,dz-.06,'gloss')
        for x in(-.22,.22):b.box(x-.05,x+.05,ds+.002,ds+.010,dz-.09,dz-.04,'gap')
    pad(b,(0,sf-.12,fl+.22),(.10,.34,.075),'trim2',n=0);H=A3(dx,sf,zf);steering(b,H)
    if I.get('front',1):[chair(b,x,sf,zf,ms) for x in(dx,-dx)]
    for r in I.get('rows',()):
        s,z=r[:2]
        if len(r)>2 and r[2]=='cap':[chair(b,x,s,z,ms,w=.27,back=26) for x in(dx+.02,-dx-.02)]
        else:bench_(b,s,z,ms,w=r[2] if len(r)>2 else min(xw-.10,.66))
    for name,x,r in I.get('who',()):
        s,z=(sf,zf) if r==0 else I['rows'][r-1][:2];person(o,name,(x,s,z),.26,cutz=.03,lite=r>0)
        if r==0:c=A3(x,s,z);w=.20*(1 if x>0 else -1);pipe(b,[c+A3(w,.10,.52),c+A3(w*.55,-.085,.43),c+A3(-w*.35,-.13,.20),c+A3(-w*.9,-.09,.03)],.010,'belt',4)
    if I.get('rv'):x=I['rv'];pad(b,(0,x[0],x[1]),(.115,.016,.034),'gloss',n=0);b.face([(.10,x[0]+.017,x[1]-.026),(-.10,x[0]+.017,x[1]-.026),(-.10,x[0]+.017,x[1]+.026),(.10,x[0]+.017,x[1]+.026)],'mirror');b.tube((0,x[0]-.01,x[1]+.02),(0,x[0]-.06,x[1]+.09),.008,'trim',5)
# ---------------------------------------------------------------- light units, grilles
def headlamp(o,P,drl=(),proj=(),depth=.045,strips=(),amber=(),floor='lampin',lens='lens',frame=.004):
    if not o.hi:
        o.cut('wf',P,'lamp',sym=True)
        return
    for sg in(1,-1):
        M=(lambda L:[(sg*a,b) for a,b in L]);o.seam('wf',M(list(P)+[P[0]]),.007);o.sink('wf',M(inset(P,.003)),depth,floor,'gloss',lens,x=sg)
        for pts,w in strips:o.strip('wf',M(pts),w,depth,-.020,'reflect',sg,n=8,ch=0,cap=False)
        for pts,w in drl:o.strip('wf',M(pts),w,depth,-.008,'drl',sg,n=max(6,3*len(pts)))
        for pts,w in amber:o.strip('wf',M(pts),w,depth,-.018,'amber',sg,n=6)
        for u,z,r in proj:lampunit(o,'wf',sg*u,z,r,sg,depth=.034)
def taillamp(o,P,led=(),white=(),amber=(),dark=(),sym=True,base='tail',pr='wr'):
    for sg in((1,-1) if sym else (0,)):
        M=(lambda L:[((sg or 1)*a,b) for a,b in L])
        if not o.hi:o.cut(pr,M(P),'tail');continue
        o.cut(pr,M(P),'gap');o.rise(o.k,pr,M(inset(P,.004)),.005,'taild','taild')
        q=o.sub[-1]
        q.cut(pr,M(inset(P,.012)),base)
        for d in dark:q.cut(pr,M(d),'taild')
        for d,m in [(d,'tailw') for d in white]+[(d,'amber') for d in amber]:q.cut(pr,M(d),m)
        for pts,w in led:
            for a,b in zip(pts,pts[1:]):q.cut(pr,bar(M([a])[0],M([b])[0],w),'tailled')
def span(P,z):
    X=[]
    for (a,b),(c,d) in zip(P,P[1:]+P[:1]):
        if (b-z)*(d-z)<=0 and abs(b-d)>1e-9:X.append(a+(c-a)*(z-b)/(d-b))
    return (min(X),max(X)) if len(X)>1 else None
def grille(o,P,depth=.05,kind='h',n=5,m='gloss',w=.012,frame=None,back='gap',pr='front',x=0,floor=None,inn=.004,nr=.02,near=None):
    """opening with bars: h lying, v standing, x diamond mesh, d short dashes, None empty"""
    P=ccw(P)
    if not o.hi:o.cut(pr,P,near or 'gloss',x=x);return
    Q=rnd(P,nr,3);o.sink(pr,Q,depth,floor or back,back,x=x);z0,z1=min(p[1] for p in P),max(p[1] for p in P);x0,x1=min(p[0] for p in P),max(p[0] for p in P);d=depth-.004;S=lambda U,ww=w,k=10,h=-inn:o.strip(pr,U,ww,min(d,.03),h,m,x,n=k,cap=False,ch=0)
    if kind=='h':
        for i in range(n):
            z=z0+(z1-z0)*(i+.5)/n;s=span(P,z)
            if s:S([(s[0]+.001,z),(s[1]-.001,z)],k=max(4,int((s[1]-s[0])/.09)))
    elif kind=='v':
        for i in range(n):
            u=x0+(x1-x0)*(i+.5)/n;s=span([(b,a) for a,b in P],u)
            if s:S([(u,s[0]+.001),(u,s[1]-.001)],k=3)
    elif kind in('x','d'):
        e=(z1-z0)/n
        if kind=='x':
            for sg in(1,-1):
                for i in range(int((x1-x0+z1-z0)/(e*2))+2):
                    c=x0+i*e*2 if sg<0 else x0-(z1-z0)+i*e*2;U=[(c+(t if sg>0 else -t+0),z0+t) for t in np.linspace(0,z1-z0,9)];U=[p for p in U if (s:=span(P,min(max(p[1],z0+1e-4),z1-1e-4))) and s[0]<=p[0]<=s[1]]
                    if len(U)>1:o.strip(pr,[U[0],U[-1]],w*.6,.012,-inn,m,x,n=2,cap=False,ch=0)
        else:
            for i in range(n):
                z=z0+e*(i+.5);s=span(P,z)
                if not s:continue
                k=max(1,int((s[1]-s[0])/(e*2.2)));l=(s[1]-s[0])/k
                for j in range(k):a=s[0]+l*(j+(.5 if i%2 else 0)*0+.14);o.strip(pr,[(a,z),(a+l*.72,z)],w,.014,-inn,m,x,n=1,ch=0,cap=False)
    if frame:o.strip(pr,Q+[Q[0]],frame[1],.004,.005,frame[0],x,cap=False)
# ---------------------------------------------------------------- a passenger car from its tables
def sculpt(ax,zc,R,flare=.014,fw=.07,lines=(),low=(),top=9.):
    """displacement of the flanks: swellings over the wheels, crisp lines (zc(s), depth, width below, s0, s1) and lower lines that flare out downwards"""
    def f(X,S,Z):
        e=np.zeros_like(S)
        for a in ax:d=np.hypot(S-a,Z-zc)-R;e+=flare*np.exp(-(np.maximum(d,0)/fw)**1.6)*(1-sst(top-.12,top,Z))
        for fn,A,h,s0,s1 in lines:x=np.maximum(fn(S)-Z,0)/h;e-=1.15*A*x*np.exp(1-x)*sst(s0-.25,s0+.15,S)*(1-sst(s1-.15,s1+.25,S))
        for fn,A,h,s0,s1 in low:x=np.maximum(Z-fn(S),0)/h;e-=1.4*A*x*np.exp(1-x)*sst(s0-.12,s0+.12,S)*(1-sst(s1-.12,s1+.12,S))
        return e
    return f
def dome(xc,h,s1,s0=.25,w=.024,lines=None):
    """bonnet with a raised middle: xc(s) half width of the raised part"""
    def f(X,S,Z,Q):return 1.9*h*(1-sst(-w,w,np.abs(X)-xc(S)))*sst(s0-.15,s0+.25,S)*(1-sst(s1-.12,s1,S))
    return f
def line(*P):P=np.array(P,float);return lambda s:np.interp(s,P[:,0],P[:,1])
def wrap(C,zf,zl,zr=None,zb=None):
    """the flank lines bent at both ends: in front to zf (edge under the lamps) and zl (lip), behind to zr (edge under the tail lamps) and zb (shelf of the bumper), with the steps that belong to them"""
    u,l=C['creases'];a,e=C['ax'];R=C['arch'];L=C['L'];s0,s1=a-R,e+R;d0=C['disp']
    def bend(fn,f,r):
        def g(s):
            s=np.asarray(s,float);z=fn(s);k=1-sst(s0-.10,a,s);z=z*(1-k)+f*k
            if r is not None:k=sst(e,s1+.10,s);z=z*(1-k)+r*k
            return z
        return g
    U,D=bend(u,zf,zr),bend(l,zl,zb)
    def disp(X,S,Z):
        q=d0(X,S,Z);wf=1-sst(s0-.12,s0+.12,S);x=np.maximum(U(S)-Z,0);q=q-wf*.021*(x/.075)*np.exp(1-x/.075)+wf*.024*(1-sst(-.010,.010,Z-D(S)))
        if zr is not None:wr=sst(s1-.10,s1+.12,S);x=np.maximum(U(S)-Z,0);y=np.maximum(D(S)-Z,0);q=q-wr*.013*(x/.06)*np.exp(1-x/.06)+wr*.022*(1-sst(-.010,.010,Z-D(S)))*np.exp(-(y/.17)**2)
        return q
    C.update(creases=[U,D],disp=disp)
def soft(l,c=.10):
    """a shut line with its corners rounded"""
    l=[np.array(p,float) for p in l];R=[l[0]]
    for a,b,d in zip(l,l[1:],l[2:]):
        u,v=a-b,d-b;p,q=b+u*min(.38,c/np.hypot(*u)),b+v*min(.38,c/np.hypot(*v));R+=([p,(p+2*b+q)/4,q] if u@v>-.5*np.hypot(*u)*np.hypot(*v) else [p,q]) if abs(u[0]*v[1]-u[1]*v[0])>.06*np.hypot(*u)*np.hypot(*v) else [b]
    return [tuple(p) for p in R+[l[-1]]]
def joined(L):
    R=[]
    for l in L:
        if R and np.hypot(*(np.array(R[-1][-1])-l[0]))<1e-6:R[-1]=R[-1]+list(l[1:])
        else:R.append(list(l))
    return R
def car(name,C,W,lod,kind='b',num='I8O36',shr=1.,k='car'):
    o=Body(name,C['L'],lod);o.kind=k;A=C['ax'];r,tw=C['tyre'];zc=C.get('zc',r+.008);R_=C.get('arch',r+.04);o.ax=[(a,r) for a in A];o.C=C;hi=o.hi;P0=C.get('paint','paint');o.k=shell(C,lod);o.k0=Sk([list(f) for f in o.k.F]);o.panes=[];c=o.cut
    if W.get('clad') is not None and (lod or W.get('cladm','trim')=='trim'):      # unpainted lower edge and wheel surrounds
        z=W['clad'];mc=W.get('cladm','trim');c('side',quad(-1,9,-1,z),mc,tag='b');c('wf',quad(-1.7,1.7,-1,W.get('cladf',z)),mc);c('wr',quad(-1.7,1.7,-1,W.get('cladr',z+.1)),mc)
        for a in A if lod else ():c('side',circ(a,zc,R_+W.get('cladw',.05),32 if hi else 10,.1),mc,tag='b')
    if W.get('pre'):W['pre'](o,W)
    # side windows
    D=W['dlo'] if lod else ccw([W['dlo'][i] for i in(0,1,3,5,7)]);dr=W['dr'];GP=[]
    if lod==0:     # the far level wants one convex window: drop what makes a dent
        while not convex(D):D=min((D[:i]+D[i+1:] for i in range(len(D))),key=lambda q:(not convex(q),-abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1])))))
    I_=inset(D,W.get('ring',.014));cutl=W['pil'];lines_=[((p,q),w) for p,q,w in cutl]
    for i in range(len(lines_)+1):
        q=I_
        if i>0:(p,t),w=lines_[i-1];q=clip(q,(t[0]+w/2,t[1]),(p[0]+w/2,p[1]))
        if i<len(lines_):(p,t),w=lines_[i];q=clip(q,(p[0]-w/2,p[1]),(t[0]-w/2,t[1]))
        if len(q)>2:GP.append(rnd(q,W.get('pr',.028),2) if hi else q)
    if hi:c('side',rnd(inset(D,-.013),dr,4),W.get('surr','chrome'),tag='t');c('side',rnd(D,dr,4),'gloss',tag='t')
    else:c('side',D,'gloss' if lod else 'oglass',tag='t')
    if lod==0:GP=[]
    for q in GP:
        S,_=c('side',q,'glass' if W.get('see',1) else 'oglass',tag='t',edge=True) or ([],0)
        if hi:
            o.panes.append(('side',q,'t'))
            for a,b in S:o.b.face([a[:3],b[:3],b[:3]-b[3:6]*.034,a[:3]-a[3:6]*.034],'gloss',None,True)
    for nm,(a,e,q0,q1),mg in(('ws',W['ws'],(.042,.055,.030)),('rs',W['rs'],W.get('rsm',(.036,.030,.030)))):
        if nm=='rs' and W.get('norear'):continue
        P=[(-q0,a),(q0,a),(q1,e),(-q1,e)];g=rnd([(-q0+mg[0],a+mg[1]),(q0-mg[0],a+mg[1]),(q1-mg[0],e-mg[2]),(-q1+mg[0],e-mg[2])],.05,3)
        if not hi:c('scr',P,'oglass');continue
        c('scr',rnd(P,.05,3),'frit');S,_=c('scr',g,'glass',edge=True);o.panes.append(('scr',g,'t'))
        for p,q in S:o.b.face([p[:3],q[:3],q[:3]-q[3:6]*.034,p[:3]-p[3:6]*.034],'gloss',None,True)
        if nm=='ws':
            u=.13;c('scr',[(-u,e-.115),(u,e-.115),(u*1.2,e-.02),(-u*1.2,e-.02)],'frit')
            c('scr',rnd([(-.95,a-.085),(.95,a-.085),(.96,a-.004),(-.96,a-.004)],.02,2),'trim')      # cowl
    if W.get('roof') and lod:
        a,e=W['roof'];q=W.get('roofq',.84)
        if hi:c('scr',rnd([(-q,a),(q,a),(q,e),(-q,e)],.05,3),'oglass');[o.seam('scr',[(-q,t),(q,t)],.008) for t in W.get('roofs',((a+e)/2,))]
        else:c('scr',[(-q,a),(q,a),(q,e),(-q,e)],'oglass')
    if W.get('roofm'):a,e=W['roofm'];c('scr',[(-1.08,a),(1.08,a),(1.08,e),(-1.08,e)],W.get('roofc','gloss'),only=(P0,))
    if lod:W['face'](o,W)
    if hi:
        for l in W['doors']:o.seam('side',soft(l))
        for l in joined(W['hood']):o.seam('scr',soft(l),.0065,sym=True)
        if W.get('fuel'):
            s,z=W['fuel'];c('side',rnd(quad(s-.082,s+.082,z-.075,z+.075),.035,3),'gap',x=W.get('fuelx',1),only=(P0,));c('side',rnd(quad(s-.077,s+.077,z-.070,z+.070),.031,3),P0,x=W.get('fuelx',1),only=('gap',))
        for l,m in W.get('strip',()):c('side',l,m,tag='b')
    arches(o,A,zc,R_,C['lev'][2][0]-.31,lip=W.get('lip','trim' if W.get('clad') is not None else P0));under(o,C,A,R_,C['lev'][2][0]-.31,.2,zc)
    xo=C['lev'][2][0]-C.get('tuck',.012)
    if lod==0:xo+=.02
    for i,a in enumerate(A):
        for sg in(1,-1):wheel(o,sg*xo,a,r,tw,sg,i,*C['wheel'][:1],cols=C['wheel'][1] if len(C['wheel'])>1 else ('alloy','alloyd'))
    if lod:
        plate(o,True,W['pz'][0],kind,num,y=W.get('py',(None,None))[0]);plate(o,False,W['pz'][1],kind,num,y=W.get('py',(None,None))[1])
        for sg in(1,-1):sidemirror(o,*W['mir'],sg,W.get('mirp',P0),W.get('mirs',1.))
    if hi:
        for s,z in W['hand']:
            for sg in(1,-1):handle(o,s,z,sg,W.get('hm') or P0,W.get('hk','pull'))
        for w in W['wip']:wiper(o,w)
        if W.get('rwip'):rearwiper(o,*W['rwip'])
        if W.get('extra'):W['extra'](o,W)
        cabin(o,C,W,W['int'])
    if lod==0:farface(o,W,kind)
    if lod<2 and W.get('near'):W['near'](o,W)
    return o
def rearwiper(o,u,s0,s1):
    p,q,t=[o.k0.ray((x,9,z),(0,-1,0)) for x,z in((0,s0),(u*.5,s0+.03),(u,s1))]
    if p[0] and q[0] and t[0]:
        a,b,c=[np.array(k[0])+np.array(k[1])*.012 for k in(p,q,t)];pipe(o.b,[a,b,c],.007,'trim',5);o.b.push(Matrix.Translation(V(a)));o.b.ball(.018,0,0,0,'trim',6);o.b.pop()
def farface(o,W,kind):
    """lamps and plate of the smallest level: small patches lying on the body"""
    def patch(pr,x0,x1,z0,z1,m,sg):
        q=[]
        for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1)):
            h=o.k0.ray((x,-9 if pr=='f' else 19,z),(0,1 if pr=='f' else -1,0))[0]
            if not h:return
            q.append((x,h.y,z))
        m_=o.k0.ray(((x0+x1)/2,-9 if pr=='f' else 19,(z0+z1)/2),(0,1 if pr=='f' else -1,0))[0];a=sum(v[1] for v in q)/4;e=.02+max(0,(a-m_.y) if pr=='f' else (m_.y-a)) if m_ else .02;q=[(v[0],v[1]+(-e if pr=='f' else e),v[2]) for v in q]
        o.b.face(q if (pr=='f')==(x1>x0) else q[::-1],m)
    zf,zr=W['lz'];w=o.C['lev'][2][0]
    for sg in(1,-1):patch('f',sg*w*.45,sg*w*.80,zf-.05,zf+.05,'lamp',sg);patch('r',sg*w*.45,sg*w*.82,zr-.06,zr+.06,'tail',sg)
    patch('f',-.22,.22,W['pz'][0]-.07,W['pz'][0]+.07,'plateb' if kind=='b' else 'plateg' if kind=='g' else 'platey',1);patch('r',.22,-.22,W['pz'][1]-.07,W['pz'][1]+.07,'plateb' if kind=='b' else 'plateg' if kind=='g' else 'platey',1)
def lampspot(P,M,W):
    out=[]
    for f,sgn in((6,-1),(7,1)):
        k=np.array([MAT[m][3]==f for m in M]);v=P[k].reshape(-1,3);v=v[(v[:,1]*sgn>0)] if len(v) else v;w=v[v[:,0]>.25] if len(v) else v
        if len(w)>2:v=w
        if not len(v):v=np.array([[.0,sgn*1.,.7]])
        a,b=v.min(0),v.max(0);out.append([float((a[0]+b[0])/2) if len(w)>2 else 0.,float(a[1] if f==6 else b[1]),float((a[2]+b[2])/2)])
    return out
def unseen(q,name):
    """leave out what no eye outside can see: from four points of every fixed triangle rays go out in all directions an eye can be (from below only for what stands higher than an eye of a child), through glass and through faces turned away; turning parts neither hide nor vanish"""
    from mathutils.bvhtree import BVHTree
    P,M,W=q['P'],q['M'],q['W'];fn=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));oc=np.where((W==0)&~np.isin(M,GLASS))[0];bv=BVHTree.FromPolygons([tuple(p) for p in P[oc].reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(oc))]);on=fn[oc]
    D=[];g=np.random.default_rng(3)
    for e,n in((-42,18),(-27,22),(-14,26),(-5,26),(3,26),(12,26),(25,26),(42,22),(62,16),(82,10)):
        for i in range(n):a=2*math.pi*(i+g.random())/n;f=math.radians(e+g.uniform(-3,3));D.append((math.cos(a)*math.cos(f),math.sin(a)*math.cos(f),math.sin(f)))
    D=np.array(D)[g.permutation(len(D))];keep=np.ones(len(P),bool);C=P.mean(1);dv=[V(d) for d in D]
    ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    for t in np.where((W==0)&~np.isin(M,GLASS+('gap','under'))&(ar<.012))[0]:
        zt=C[t,2];f=D@fn[t];ix=np.where((f>.02)&(D[:,2]>(0 if zt<.45 else -.13 if zt<1.05 else -1.)))[0]
        if not len(ix):keep[t]=False;continue
        S_=[V(C[t]+fn[t]*.0008)]+[V(C[t]*.2+P[t,j]*.8+fn[t]*.0008) for j in range(3)];ok=False
        for j in ix:
            for s in S_:
                o=s;free=False
                for _ in range(12):
                    h,_n,i,_d=bv.ray_cast(o,dv[j])
                    if h is None:free=True;break
                    if on[i]@D[j]>0:break
                    o=h+dv[j]*.0005
                if free:ok=True;break
            if ok:break
        keep[t]=ok
    print('  ',name,'unseen',int((~keep).sum()),'of',len(P),dict(sorted(((m,int(((M==m)&~keep).sum())) for m in set(M.tolist())),key=lambda x:-x[1])[:9]),flush=True);return {k:v[keep] for k,v in q.items()}
def farlamps(d):
    """two lamps in front and two behind for a far level that has none: they shine at night"""
    from mathutils.bvhtree import BVHTree
    q=d['lod'][0];P=q['P'];bv=BVHTree.FromPolygons([tuple(p) for p in P.reshape(-1,3)],[(3*i,3*i+1,3*i+2) for i in range(len(P))])
    for f,m,sg,(x,y,z) in((6,'lamp',-1,d['lamps'][0]),(7,'tail',1,d['lamps'][1])):
        if any(MAT[k][3]==f for k in set(q['M'].tolist())):continue
        w=.09 if d['half2'][0]<1.0 else .13
        for g in(1,-1):
            c=[(g*x-w,z-.05),(g*x+w,z-.05),(g*x+w,z+.06),(g*x-w,z+.06)];Y=[bv.ray_cast(V((a,sg*20,b)),V((0,-sg,0)))[0] for a,b in c];Y=[h.y for h in Y if h];yy=(max(Y) if sg>0 else min(Y))+sg*.02 if Y else y;F=[(a,yy,b) for a,b in c];F=F if sg<0 else F[::-1];T=np.array([[F[0],F[1],F[2]],[F[0],F[2],F[3]]])
            for k,v in(('P',T),('N',np.tile(A3(0,sg,0),(2,3,1))),('M',np.array([m]*2,object)),('W',np.zeros(2,q['W'].dtype)),('T',np.ones((2,3,3)))):q[k]=np.concatenate([q[k],v])
REG={}
def reg(name,fn,share=1.,kind='car'):REG[name]=(fn,share,kind)
def make(name):
    fn,share,kind=REG[name];d=dict(name=name,kind=kind,share=share,lod={});L=[int(c) for c in os.environ.get('MC_LODS','210')]     # MC_LODS=0 rebuilds the far level only
    if 2 not in L:d=pickle.load(open(f'{CACHE}/{name}.pkl','rb'));MAT.update(d['mat'])
    for lod in L:
        o=fn(lod);d['lod'][lod]=unseen(bake(o),name) if lod==2 else bake(o)
        if lod==2:d['half2']=np.abs(d['lod'][2]['P'].reshape(-1,3)).max(0);d['ax']=[a-o.L/2 for a,_ in o.ax];d['r']=[r for _,r in o.ax];q=d['lod'][2];d['lamps']=o.lamps if o.lamps[0] else lampspot(q['P'],q['M'],q['W'])
        if lod==0 and 2 in d['lod']:farlamps(d)
        print('  ',name,'lod',lod,'tris',len(d['lod'][lod]['P']),round(time.time()-t0,1),'s',flush=True)
    cache(d);return d
# ---------------------------------------------------------------- the cars
def _v(k,**o):d={q:v for q,v in k.items() if q!='_m'};d.update(o);return d
# --- mid-size saloon, wide grille with chrome bars
class Face:
    """front and rear of one car: chart points as drawn for a mid-size car, scaled by (u, z) and lifted"""
    def __init__(s,o,W):s.o=o;s.hi=o.hi;s.W=W;s.fu,s.fz,s.dz=W.get('fs',(1.,1.,0.))
    def p(s,P):return [(a*s.fu,b*s.fz+s.dz) for a,b in P]
    def L(s,Q):return [(s.p(a),*r) for a,*r in Q]
    def head(s,P,drl=(),proj=(),strips=(),amber=(),**k):headlamp(s.o,s.p(P),s.L(drl),[(u*s.fu,z*s.fz+s.dz,r) for u,z,r in proj],strips=s.L(strips),amber=s.L(amber),**k)
    def tail(s,P,led=(),white=(),amber=(),dark=(),**k):taillamp(s.o,s.p(P),s.L(led),[s.p(q) for q in white],[s.p(q) for q in amber],[s.p(q) for q in dark],**k)
    def grille(s,P,*a,**k):grille(s.o,s.p(P),*a,**k)
    def pair(s,P,*a,**k):
        for g in(1,-1):grille(s.o,[(g*x,z) for x,z in s.p(P)],*a,x=g,**k)
    def cut(s,pr,P,m,**k):s.o.cut(pr,s.p(P),m,**k)
    def strip(s,pr,U,w,d,h,m,sym=False,**k):
        if s.hi:
            for g in((1,-1) if sym else (0,)):s.o.strip(pr,[((g or 1)*a,b) for a,b in s.p(U)],w,d,h,m,g,**k)
        elif w>.03 and len(U)==2:s.o.cut(pr,bar(*s.p(U),w),m,sym=sym)
    def seam(s,pr,U,sym=True,**k):s.o.seam(pr,s.p(U),sym=sym,**k)
    def rise(s,pr,P,h,m,sym=False,**k):
        for g in((1,-1) if sym else (0,)):s.o.rise(s.o.k,pr,[((g or 1)*a,b) for a,b in s.p(P)],h,m,x=g,**k)
    def sink(s,pr,P,d,m,sym=False,**k):
        for g in((1,-1) if sym else (0,)):s.o.sink(pr,[((g or 1)*a,b) for a,b in s.p(P)],d,m,x=g,**k)
    def bumper(s,z=.60,x=.62,zt=.835,xt=.70,exhaust=2,diff=(.23,.36),refl=.45,lid=True):
        """rear: boot joint, corner joints, exhaust ends, dark lower part, reflectors"""
        if not s.hi:s.o.cut('wr',s.p([(-.60,-.5),(.60,-.5),(.52,diff[1]),(-.52,diff[1])]),'trim');return
        if lid:s.seam('wr',[(x,z),(xt,zt)]);s.seam('wr',[(-x,z),(x,z)],False)
        s.seam('wr',[(1.17,zt+.05),(1.17,z+.02),(1.28,z)]);s.sink('wr',rnd([(-.62,diff[0]),(.62,diff[0]),(.52,diff[1]),(-.52,diff[1])],.03,2),.02,'trim')
        for q in(-.24,0,.24):s.strip('wr',[(q,diff[0]+.008),(q*.9,diff[1]-.008)],.010,.018,.012,'gloss',ch=0)
        if exhaust:
            E=rnd([(.66,.250),(.86,.262),(.85,.318),(.67,.308)],.02,2)
            for g in((1,-1) if exhaust==2 else (1,)):s.o.sink('wr',s.p([(g*a,b) for a,b in E]),.06,'gap',x=g);s.o.strip('wr',s.p([(g*a,b) for a,b in E+E[:1]]),.010,.004,.007,'chrome',g,ch=0,cap=False)
        if refl:s.cut('wr',[(.84,refl),(1.05,refl+.012),(1.05,refl+.034),(.84,refl+.022)],'reflr',sym=True)
def face_mid(o,W):
    f=Face(o,W);f.head([(.52,.655),(.86,.650),(1.10,.690),(1.24,.755),(1.10,.775),(.86,.755),(.52,.738)],drl=[([(.535,.728),(.86,.742),(1.10,.763),(1.20,.760)],.010),([(.66,.668),(.86,.664),(1.02,.692)],.008)],proj=[(.63,.697,.027),(.78,.702,.027),(.92,.710,.022)],strips=[([(.55,.668),(.60,.720)],.02)])
    f.grille([(-.40,.535),(.40,.535),(.500,.640),(.505,.735),(-.505,.735),(-.500,.640)],.055,'h',6,'chrome',.011,('chrome',.014),nr=.03,near='alloyd')
    f.grille([(-.60,.225),(.60,.225),(.52,.335),(-.52,.335)],.05,'d',3,'trim',.016,nr=.03)
    f.pair([(.645,.285),(.800,.315),(.815,.430),(.700,.400)],.05,'h',2,'gloss',.010,nr=.02);f.strip('wf',[(.66,.262),(.86,.275),(1.00,.31)],.014,.002,.007,'chrome',True,n=8)
    f.tail([(.44,.845),(.80,.835),(1.14,.880),(1.20,.965),(.80,.965),(.44,.950)],led=[([(.46,.930),(.80,.944),(1.16,.945)],.012),([(.46,.866),(.80,.858),(1.10,.898)],.009)],white=[[(.47,.882),(.62,.880),(.62,.915),(.47,.916)]],amber=[[(.86,.880),(1.04,.900),(1.04,.925),(.86,.918)]])
    f.strip('wr',[(-.43,.902),(.43,.902)],.016,.002,.006,'chrome',n=8);f.seam('wf',[(1.235,.735),(1.33,.60),(1.34,.42)]);f.bumper()
def face_sport(o,W):
    """compact car: dark honeycomb mouth, sharp lamps, tail lamps drawn out sideways"""
    f=Face(o,W);f.head([(.50,.660),(.74,.640),(1.04,.688),(1.27,.785),(1.06,.780),(.74,.745),(.52,.735)],drl=[([(.525,.672),(.74,.652),(1.03,.698),(1.22,.775)],.011)],proj=[(.64,.700,.029),(.81,.708,.026)],strips=[([(.93,.715),(1.08,.750)],.02)])
    f.grille([(-.44,.560),(.44,.560),(.495,.650),(.480,.725),(-.480,.725),(-.495,.650)],.05,W.get('gk','x'),W.get('gn',4),'gloss',.010,('gloss',.018),nr=.03)
    f.strip('front',[(-.47,.738),(0,.742),(.47,.738)],.013,.002,.007,'chrome',n=8)
    f.grille([(-.56,.225),(.56,.225),(.64,.375),(-.64,.375)],.05,'h',3,'trim',.016,nr=.03);f.pair([(.76,.270),(.90,.300),(.93,.470),(.86,.445)],.05,None,nr=.02)
    f.tail([(.36,.875),(.74,.845),(1.12,.875),(1.23,.955),(1.0,.975),(.60,.945),(.36,.920)],led=[([(.38,.900),(.74,.905),(1.17,.945)],.012),([(.74,.862),(1.08,.888)],.010)],white=[[(.50,.878),(.66,.868),(.66,.888),(.50,.892)]],amber=[[(.90,.925),(1.10,.945),(1.05,.960),(.90,.948)]])
    f.seam('wf',[(1.255,.77),(1.34,.62),(1.34,.42)]);f.bumper(exhaust=1)
def face_ev(o,W):
    """closed nose: slim lamps, light bar across, low intake; full-width rear light"""
    f=Face(o,W);b=W.get('bar',1)
    f.head([(.56,.680),(.90,.690),(1.16,.725),(1.26,.765),(1.10,.768),(.90,.752),(.56,.735)],drl=[([(.57,.726),(.90,.741),(1.21,.760)],.010)],proj=[(.68,.705,.021),(.80,.710,.021),(.92,.717,.019)])
    if b:f.cut('wf',[(-.56,.712),(.56,.712),(.56,.735),(-.56,.735)],'gloss');f.strip('wf',[(-.55,.7235),(.55,.7235)],.010,.001,.003,'drl',n=12)
    f.seam('front',[(-.50,.60),(-.44,.565),(.44,.565),(.50,.60)],False)
    f.grille([(-.62,.225),(.62,.225),(.70,.345),(.56,.395),(-.56,.395),(-.70,.345)],.055,W.get('gk','h'),3,'trim',.018,nr=.04)
    f.pair([(.90,.300),(1.02,.335),(1.04,.520),(.985,.505)],.05,None,nr=.02);f.strip('wf',[(-.70,.208),(.70,.208)],.014,.002,.010,'gloss',n=14)
    f.tail([(-1.18,.890),(-.60,.885),(.60,.885),(1.18,.890),(1.24,.950),(.60,.955),(-.60,.955),(-1.24,.950)],led=[([(-1.20,.925),(-.60,.932),(.60,.932),(1.20,.925)],.015)],dark=[[(-.42,.893),(.42,.893),(.42,.915),(-.42,.915)]],amber=[[(.80,.895),(1.12,.898),(1.12,.908),(.80,.905)],[(-1.12,.898),(-.80,.895),(-.80,.905),(-1.12,.908)]],white=[[(.62,.895),(.76,.895),(.76,.905),(.62,.905)],[(-.76,.895),(-.62,.895),(-.62,.905),(-.76,.905)]],sym=False)
    f.seam('wf',[(1.245,.755),(1.33,.62),(1.34,.42)]);f.bumper(exhaust=0,diff=(.23,.40),zt=.88)
def lift(o,W,xt=.60):
    """tailgate joints of a car with an upright back"""
    pass
AX0=(.965,3.805)
MID=dict(L=4.88,Sf=.86,Sr=4.10,tyre=(.338,.225),ax=AX0,arch=.372,wheel=('y5',('machined','alloyb')),knots=(1.43,2.28,2.95,3.62,4.36),knots1=(1.43,2.28,3.1,3.75,4.4),
 lev=[(.80,.13,4.74,2.5,2.6,[(0,.200),(.9,.185),(2.4,.180),(4,.195),(4.88,.27)],.03),(.885,.045,4.835,2.4,2.6,[(0,.265),(.9,.245),(2.4,.240),(4,.26),(4.88,.34)],.03),(.925,.0,4.88,2.35,2.55,[(0,.44),(.9,.44),(2.4,.44),(4,.46),(4.88,.54)],.03),
  (.925,.010,4.872,2.3,2.5,[(0,.60),(.9,.63),(2.4,.65),(4,.68),(4.88,.74)],.03),(.922,.045,4.845,2.3,2.45,[(0,.705),(.9,.775),(2.4,.82),(4,.865),(4.88,.925)],.035),(.905,.080,4.82,2.25,2.4,[(0,.748),(.9,.838),(2.4,.892),(4,.945),(4.88,.990)],.04),(.862,.120,4.82,2.2,2.5,[(0,.775),(.5,.835),(1.4,.915),(2.4,.950),(4,1.005),(4.88,1.035)],.045)],
 rows=[(.12,.95,.12,.782,.12,.788,.03,0),(.24,.90,.24,.815,.21,.840,.05,0),(.6,.87,.6,.872,.52,.905,.08,0),(1.0,.87,1.0,.925,.90,.962,.08,0),(1.38,.93,1.40,.945,1.17,.998,.05,0),(1.46,.925,1.50,.965,1.25,1.010,.05,0),(2.32,.675,2.42,1.372,2.10,1.414,.07,.010),(2.6,.670,2.66,1.398,2.48,1.446,.09,.014),(3.0,.665,3.02,1.396,2.96,1.450,.09,.015),(3.4,.655,3.42,1.362,3.44,1.420,.09,.014),(3.66,.66,3.70,1.315,3.76,1.375,.07,.012),
  (4.30,.84,4.38,1.105,4.42,1.150,.06,.006),(4.42,.90,4.46,1.075,4.50,1.120,.05,0),(4.68,.94,4.71,1.064,4.745,1.108,.03,0),(4.815,.955,4.815,1.037,4.815,1.045,.02,0)])
_z=line((0,.69),(.9,.762),(2.4,.800),(4,.842),(4.88,.90));_l=line((0,.36),(1.2,.36),(2.4,.375),(3.5,.42),(4.9,.45))
MID.update(disp=sculpt(AX0,.346,.372,.016,.075,[(_z,.019,.075,.75,4.6)],[(_l,.013,.080,1.45,3.3)],.80),creases=[_z,_l],tdisp=dome(line((.2,.50),(1.4,.66)),.012,1.42))
wrap(MID,.612,.226,.822,.585)
MIDW=dict(dlo=[(1.78,.972),(3.95,1.030),(4.13,1.098),(3.82,1.250),(3.52,1.336),(3.12,1.378),(2.62,1.374),(2.40,1.340)],dr=(.02,.03,.05,.1,.1,.1,.1,.06),pil=[((2.86,.9),(2.82,1.45),.085),((3.66,.95),(3.61,1.45),.030)],ws=(1.50,2.26,.950,.915),rs=(3.74,4.32,.90,.92),face=face_mid,pz=(.42,.735),mir=(1.80,.985),
 doors=[[(1.570,.945),(1.545,.80),(1.540,.42),(1.56,.27)],[(2.87,.955),(2.87,.27)],[(1.56,.27),(3.36,.275)],[(3.36,.275),(3.44,.50),(3.57,.66),(3.75,.80),(3.86,.92),(3.86,1.01)]],hood=[[(.0,.185),(.90,.185)],[(.90,.185),(.905,.6),(.945,1.395)],[(.0,4.455),(.89,4.44)],[(.89,4.44),(.90,4.76)]],fuel=(4.12,.80),hand=[(2.68,.845),(3.60,.875)],hm=None,wip=[((-.58,1.37),(-.42,1.41),(.12,1.33)),((.12,1.28),(.22,1.33),(.70,1.47))],lz=(.70,.90),
 strip=[(quad(1.40,3.42,.262,.285),'chrome')],int=dict(sf=2.60,zf=.50,rows=[(3.42,.52)],dash=(2.02,.985),shelf=(3.45,4.25,1.0),range=(1.60,4.25),rv=(2.34,1.30),belt=.97,who=[('dm1',.36,0),('pf1',-.36,0)]))
def scaled(C,W,fs=1.,fx=1.,fz=1.,c={},w={}):
    """a sister model: lengths, widths, heights scaled; c, w: what is new"""
    s=lambda P:[(a*fs,b*fz) for a,b in P];D=_v(C);D.update(L=C['L']*fs,Sf=C['Sf']*fs,Sr=C['Sr']*fs,ax=tuple(a*fs for a in C['ax']),lev=[(W_*fx,F*fs,R_*fs,a,b,s(z),t) for W_,F,R_,a,b,z,t in C['lev']],rows=[(E*fs,f,Rs*fs,Rz*fz,Cs*fs,Cz*fz,r,b) for E,f,Rs,Rz,Cs,Cz,r,b in C['rows']],knots=tuple(q*fs for q in C['knots']),knots1=tuple(q*fs for q in C['knots1']))
    D['creases']=[(lambda q:lambda x:q(np.asarray(x)/fs)*fz)(q) for q in C.get('creases',())]
    d0,t0_=C.get('disp'),C.get('tdisp')
    if d0:D['disp']=lambda X,S,Z:d0(X/fx,S/fs,Z/fz)
    if t0_:D['tdisp']=lambda X,S,Z,Q:t0_(X/fx,S/fs,Z/fz,Q)
    D.update(c);U=dict(W);U.update(dlo=s(W['dlo']),pil=[(*s([p,q]),w_) for p,q,w_ in W['pil']],ws=(W['ws'][0]*fs,W['ws'][1]*fs,*W['ws'][2:]),rs=(W['rs'][0]*fs,W['rs'][1]*fs,*W['rs'][2:]),doors=[s(l) for l in W['doors']],hood=[[(q,a*fs) for q,a in l] for l in W['hood']],hand=s(W['hand']),mir=(W['mir'][0]*fs,W['mir'][1]*fz),pz=tuple(z*fz for z in W['pz']),lz=tuple(z*fz for z in W['lz']),wip=[tuple((a*fx,b*fs) for a,b in l) for l in W['wip']],strip=[(s(l),m) for l,m in W.get('strip',())])
    if W.get('fuel'):U['fuel']=s([W['fuel']])[0]
    a=W.get('fs',(1,1,0));U['fs']=(a[0]*fx,a[1]*fz,a[2]*fz);I=dict(W['int']);I.update(sf=I['sf']*fs,zf=I['zf']*fz,rows=[(r[0]*fs,r[1]*fz,*r[2:]) for r in I['rows']],dash=(I['dash'][0]*fs,I['dash'][1]*fz),range=tuple(q*fs for q in I['range']),belt=I.get('belt',.95)*fz)
    if I.get('rv'):I['rv']=(I['rv'][0]*fs,I['rv'][1]*fz)
    if I.get('shelf'):a,b,z=I['shelf'];I['shelf']=(a*fs,b*fs,z*fz)
    U['int']=I;I.update(w.pop('int',{}) if 'int' in w else {});U.update(w);return D,U
def put(name,share,C,W,kind='b',num='I8O36'):reg(name,lambda lod:car(name,C,W,lod,kind,num),share)
put('saloon_mid',12,MID,MIDW,'b','I8O36')
CMP,CMPW=scaled(MID,MIDW,.957,.972,1.012,dict(tyre=(.318,.205),arch=.350,wheel=('multi10',('alloy','alloyd'))),dict(face=face_sport,surr='gloss',strip=(),pz=(.425,.735),int=dict(who=[('df1',.35,0)],cols=('seat','dash'),sc='small')))
put('saloon_compact',13,CMP,CMPW,'b','O61I5')
# --- long electric fastback
_z2=line((0,.66),(.9,.735),(2.4,.775),(4,.835),(5,.90));_l2=line((0,.38),(1.3,.36),(2.5,.40),(3.6,.47),(5,.50))
FB=dict(L=4.98,Sf=.86,Sr=4.18,tyre=(.352,.245),ax=(.915,3.925),arch=.388,wheel=('turbine',('alloy','alloyb')),knots=(1.27,2.22,2.95,3.85,4.6),knots1=(1.27,2.22,3.1,3.85,4.6),
 lev=[(.83,.13,4.84,2.5,2.6,[(0,.190),(.9,.175),(2.4,.170),(4,.185),(4.98,.27)],.03),(.915,.045,4.935,2.4,2.6,[(0,.255),(.9,.235),(2.4,.230),(4,.25),(4.98,.34)],.03),(.950,.0,4.98,2.35,2.5,[(0,.42),(.9,.43),(2.4,.43),(4,.46),(4.98,.55)],.03),
  (.950,.012,4.972,2.3,2.45,[(0,.565),(.9,.61),(2.4,.63),(4,.67),(4.98,.75)],.03),(.946,.055,4.955,2.25,2.4,[(0,.665),(.9,.745),(2.4,.79),(4,.855),(4.98,.945)],.04),(.925,.095,4.94,2.2,2.4,[(0,.705),(.9,.805),(2.4,.865),(4,.945),(4.98,1.010)],.045),(.880,.140,4.93,2.15,2.4,[(0,.730),(.5,.795),(1.3,.880),(2.4,.925),(4,1.010),(4.98,1.050)],.05)],
 rows=[(.14,.95,.14,.737,.14,.743,.03,0),(.26,.90,.26,.772,.23,.795,.05,0),(.6,.87,.6,.832,.52,.868,.08,0),(.95,.87,.95,.885,.86,.930,.08,0),(1.22,.93,1.24,.905,1.00,.965,.05,0),(1.30,.925,1.34,.925,1.08,.980,.05,0),(2.26,.675,2.38,1.372,2.02,1.416,.07,.010),(2.6,.670,2.66,1.402,2.46,1.452,.09,.014),(3.0,.660,3.02,1.398,2.96,1.455,.09,.015),(3.45,.645,3.48,1.355,3.50,1.415,.09,.014),(3.84,.640,3.90,1.280,3.96,1.345,.07,.012),
  (4.58,.82,4.66,1.095,4.70,1.135,.05,.006),(4.72,.90,4.77,1.078,4.80,1.118,.04,0),(4.84,.95,4.87,1.068,4.89,1.105,.02,0),(4.925,.96,4.925,1.052,4.925,1.060,.02,0)],
 disp=sculpt((.915,3.925),.360,.388,.020,.085,[(_z2,.017,.080,.7,4.6)],[(_l2,.016,.090,1.45,3.4)],.80),creases=[_z2,_l2],tdisp=dome(line((.2,.46),(1.3,.62)),.014,1.26))
wrap(FB,.630,.212,.862,.585)
FBW=dict(dlo=[(1.60,.945),(4.10,1.035),(4.30,1.095),(3.98,1.235),(3.60,1.330),(3.12,1.382),(2.62,1.378),(2.34,1.335)],dr=(.02,.03,.05,.1,.1,.1,.1,.06),surr='gloss',pil=[((2.82,.9),(2.78,1.45),.085),((3.80,.95),(3.70,1.45),.028)],ws=(1.33,2.19,.950,.915),rs=(3.88,4.62,.90,.92),face=face_ev,pz=(.46,.70),mir=(1.66,.955),roof=(2.32,3.72),roofs=(3.05,),
 doors=[[(1.42,.905),(1.395,.77),(1.39,.42),(1.41,.27)],[(2.84,.935),(2.84,.27)],[(1.41,.27),(3.42,.275)],[(3.42,.275),(3.50,.50),(3.63,.68),(3.83,.84),(3.96,.95),(3.97,1.02)]],hood=[[(.0,.205),(.90,.205)],[(.90,.205),(.905,.6),(.945,1.24)],[(.0,4.79),(.93,4.77)],[(.93,4.77),(.93,4.0),(.93,3.95)]],hand=[(2.66,.815),(3.68,.86)],hk='flush',mirp='gloss',wip=[((-.60,1.20),(-.44,1.24),(.12,1.15)),((.12,1.10),(.22,1.15),(.72,1.30))],lz=(.69,.92),
 int=dict(sf=2.52,zf=.47,rows=[(3.52,.49)],dash=(1.92,.945),range=(1.45,4.55),shelf=(3.62,4.55,1.02),rv=(2.26,1.31),belt=.95,cols=('seatb','dash2'),who=[('dm2',.37,0)]))
put('fastback_ev',8,FB,FBW,'g','IO7I2O')
# --- hatchbacks
def face_hatch(o,W):
    """city hatchback: thin upper slot, wide lower mouth, tail lamps high in the corners"""
    f=Face(o,W);f.head([(.47,.665),(.80,.650),(1.10,.705),(1.32,.815),(1.10,.812),(.80,.762),(.47,.730)],drl=[([(.49,.678),(.80,.664),(1.02,.700),(1.06,.745)],.011)],proj=[(.64,.707,.030),(.84,.717,.027)],strips=[([(1.12,.745),(1.24,.790)],.02)])
    f.grille([(-.45,.672),(.45,.672),(.45,.722),(-.45,.722)],.04,'h',2,'gloss',.012,('chrome',.010),nr=.01)
    f.grille([(-.60,.225),(.60,.225),(.44,.470),(-.44,.470)],.055,'x',4,'gloss',.012,nr=.03);f.pair([(.70,.270),(.86,.300),(.89,.440),(.80,.430)],.05,'h',2,'trim',.012,nr=.02)
    f.tail([(.50,.865),(.86,.815),(1.16,.900),(1.24,1.035),(.94,1.050),(.60,.985)],led=[([(.52,.880),(.86,.836),(1.13,.915),(1.20,1.02)],.012)],white=[[(.62,.910),(.76,.890),(.78,.925),(.65,.940)]],amber=[[(.86,.930),(1.10,.985),(1.10,1.012),(.86,.965)]])
    f.seam('wf',[(1.30,.80),(1.34,.62),(1.34,.42)])
    if f.hi:f.seam('wr',[(.60,.50),(.66,.72),(.58,.88)]);f.seam('wr',[(-.60,.50),(.60,.50)],False);f.cut('wr',[(-.24,.800),(.24,.800),(.24,.824),(-.24,.824)],'chrome')
    f.bumper(exhaust=1,lid=False,z=.50,zt=.80)
def face_evh(o,W):
    """friendly electric hatch: dark smile between round-cornered lamps, light bar at the back"""
    f=Face(o,W);f.cut('wf',rnd([(-.60,.665),(.60,.665),(.60,.765),(-.60,.765)],.03,3) if f.hi else quad(-.6,.6,.665,.765),'gloss')
    f.head([(.56,.660),(.86,.650),(1.12,.710),(1.25,.800),(1.06,.805),(.80,.785),(.56,.765)],drl=[([(.575,.752),(.80,.771),(1.06,.792),(1.18,.785)],.011),([(.60,.676),(.86,.664),(1.05,.704)],.008)],proj=[(.69,.716,.028),(.86,.722,.026)])
    f.strip('wf',[(-.55,.745),(.55,.745)],.008,.001,.003,'chrome',n=10)
    f.grille([(-.58,.240),(.58,.240),(.66,.355),(-.66,.355)],.05,'d',3,'trim',.018,nr=.04);f.strip('wf',[(.74,.300),(.88,.355),(.96,.460)],.018,.002,.010,'gloss',True,n=6)
    f.tail([(-1.10,.930),(-.60,.925),(.60,.925),(1.10,.930),(1.20,1.010),(.60,.995),(-.60,.995),(-1.20,1.010)],led=[([(-1.14,.975),(-.60,.965),(.60,.965),(1.14,.975)],.015)],white=[[(.62,.934),(.76,.934),(.76,.946),(.62,.946)],[(-.76,.934),(-.62,.934),(-.62,.946),(-.76,.946)]],amber=[[(.82,.935),(1.06,.937),(1.06,.949),(.82,.947)],[(-1.06,.937),(-.82,.935),(-.82,.947),(-1.06,.949)]],sym=False)
    f.seam('wf',[(1.24,.79),(1.31,.62),(1.31,.42)])
    if f.hi:f.seam('wr',[(.60,.50),(.66,.72),(.62,.92)]);f.seam('wr',[(-.60,.50),(.60,.50)],False)
    f.bumper(exhaust=0,lid=False,z=.50,zt=.86,diff=(.24,.42))
def face_mini(o,W):
    """two-door electric city car: round lamps in a dark band"""
    f=Face(o,W);f.cut('wf',rnd(quad(-.72,.72,.70,.86),.06,4) if f.hi else quad(-.72,.72,.70,.86),'gloss')
    for g in(1,-1):
        if f.hi:o.sink('wf',circ(g*.55,.78,.068,20),.03,'lampin','chrome','lens',x=g);lampunit(o,'wf',g*.55,.78,.040,g,depth=.026);o.strip('wf',[(g*.55+.056*math.cos(a),.78+.056*math.sin(a)) for a in np.linspace(0,2*math.pi,17)],.009,.02,-.004,'drl',g,ch=0,cap=False)
        else:o.cut('wf',quad(g*.55-.06,g*.55+.06,.72,.84),'lamp',x=g)
    f.grille([(-.42,.27),(.42,.27),(.38,.38),(-.38,.38)],.04,'h',3,'trim',.014,nr=.03);f.strip('wf',[(-.36,.78),(.36,.78)],.012,.001,.004,'chrome',n=6)
    f.tail([(.52,.80),(.66,.80),(.68,.98),(.54,.98)],led=[([(.555,.82),(.565,.96)],.016),([(.645,.82),(.655,.96)],.016)],white=[[(.575,.81),(.63,.81),(.635,.85),(.58,.85)]]);f.cut('wr',quad(-.50,.50,.84,.94),'gloss')
    if f.hi:f.seam('wr',[(.50,.52),(.50,1.02)]);f.seam('wr',[(-.50,.52),(.50,.52)],False);f.seam('wf',[(-.80,.56),(.80,.56)],False)
    f.cut('wr',quad(-.44,.44,.24,.34),'trim')
_z3=line((0,.70),(.8,.80),(2,.845),(3.4,.90),(4.3,.95));_l3=line((0,.36),(1.1,.36),(2,.385),(3.1,.44),(4.3,.47));AXH=(.84,3.48)
HB=dict(L=4.26,Sf=.80,Sr=3.62,tyre=(.316,.205),ax=AXH,arch=.350,wheel=('five',('machined','alloyb')),knots=(1.24,2.02,2.6,3.45,3.80,4.05),knots1=(1.24,2.02,2.9,3.6,4.0),
 lev=[(.78,.12,4.13,2.5,2.7,[(0,.205),(.8,.19),(2,.185),(3.4,.20),(4.26,.28)],.03),(.862,.040,4.215,2.4,3.1,[(0,.27),(.8,.25),(2,.245),(3.4,.265),(4.26,.35)],.03),(.895,.0,4.26,2.3,3.1,[(0,.45),(.8,.45),(2,.45),(3.4,.48),(4.26,.56)],.03),
  (.895,.012,4.25,2.25,3.0,[(0,.615),(.8,.655),(2,.68),(3.4,.72),(4.26,.78)],.03),(.890,.050,4.22,2.2,2.9,[(0,.72),(.8,.80),(2,.86),(3.4,.92),(4.26,.97)],.04),(.872,.090,4.185,2.15,2.8,[(0,.765),(.8,.865),(2,.930),(3.4,.995),(4.26,1.04)],.045),(.830,.135,4.15,2.1,2.7,[(0,.795),(.5,.865),(1.2,.940),(2,.985),(3.4,1.055),(4.26,1.09)],.05)],
 rows=[(.135,.95,.135,.802,.135,.808,.03,0),(.25,.90,.25,.838,.22,.862,.05,0),(.55,.87,.55,.898,.48,.930,.08,0),(.88,.87,.88,.950,.78,.988,.08,0),(1.16,.93,1.18,.968,.95,1.020,.05,0),(1.24,.925,1.28,.985,1.02,1.032,.05,0),(2.04,.69,2.14,1.402,1.84,1.442,.07,.010),(2.4,.685,2.46,1.430,2.28,1.476,.09,.014),(2.9,.68,2.92,1.428,2.88,1.482,.09,.015),(3.4,.665,3.42,1.396,3.46,1.452,.08,.013),(3.68,.66,3.74,1.350,3.82,1.412,.05,.01),
  (3.96,.84,4.04,1.140,4.09,1.170,.05,.004),(4.08,.93,4.10,1.110,4.12,1.125,.04,0),(4.145,.95,4.145,1.092,4.145,1.098,.02,0)],
 disp=sculpt(AXH,.324,.350,.017,.075,[(_z3,.019,.075,.6,4.0)],[(_l3,.013,.080,1.25,2.95)],.86),creases=[_z3,_l3],tdisp=dome(line((.2,.46),(1.2,.60)),.012,1.2))
wrap(HB,.615,.212,.800,.485)
HBW=dict(dlo=[(1.52,1.010),(3.52,1.090),(3.72,1.165),(3.64,1.285),(3.44,1.356),(2.86,1.398),(2.36,1.394),(2.12,1.352)],dr=(.02,.04,.06,.06,.1,.1,.1,.06),surr='gloss',pil=[((2.52,.95),(2.48,1.46),.085),((3.28,1.0),(3.24,1.46),.05)],ws=(1.29,1.98,.950,.915),rs=(3.72,4.03,.93,.95),face=face_hatch,pz=(.49,.735),mir=(1.55,1.015),
 doors=[[(1.33,.975),(1.305,.82),(1.30,.42),(1.32,.27)],[(2.53,1.00),(2.53,.27)],[(1.32,.27),(3.06,.275)],[(3.06,.275),(3.13,.50),(3.25,.66),(3.42,.80),(3.52,.92),(3.52,1.07)]],hood=[[(.0,.20),(.89,.20)],[(.89,.20),(.90,.6),(.945,1.18)]],fuel=(3.78,.80),hand=[(2.36,.885),(3.26,.925)],wip=[((-.54,1.14),(-.38,1.18),(.12,1.10)),((.12,1.05),(.21,1.10),(.66,1.24))],rwip=(.34,1.16,1.24),lz=(.72,.93),
 int=dict(sf=2.28,zf=.53,rows=[(3.08,.54)],dash=(1.78,1.01),range=(1.36,3.95),shelf=(3.3,3.95,1.04),rv=(2.06,1.33),belt=1.0,sc='small',who=[('df2',.34,0),('pf2',-.33,1)]))
put('hatch_city',8,HB,HBW,'b','I3O68')
EVB,EVBW=scaled(HB,HBW,.972,.985,1.055,dict(tyre=(.318,.205),arch=.352,wheel=('aero',('alloy','alloyb')),ax=(.79,3.45)),dict(face=face_evh,roof=(2.08,3.45),roofs=(2.8,),mirp='gloss',hk='pull',hm='gloss',rwip=None,ring=.012,pz=(.43,.76),fs=(.985,1.03,0),int=dict(sc='big',cols=('seatb','dash2'),who=[('df1',.35,0),('pf1',-.35,0)])))
EVB['disp']=sculpt(EVB['ax'],.326,.352,.018,.08,[(_z3,.016,.10,.6,4.0)],[(_l3,.018,.09,1.2,2.95)],.9)
EVB['creases']=[_z3,_l3];wrap(EVB,.640,.222,.900,.485);put('ev_hatch',9,EVB,EVBW,'g','OI6O3I')
_z4=line((0,.80),(3,.86))
MN=dict(L=2.95,Sf=.34,Sr=2.55,tyre=(.272,.150),ax=(.43,2.40),arch=.305,wheel=('cap',('alloy','alloyd')),knots=(.62,1.12,1.9,2.50,2.74),knots1=(.62,1.12,1.8,2.5,2.74),tuck=.035,
 lev=[(.655,.06,2.87,3.6,3.4,[(0,.23),(1.5,.22),(2.95,.27)],.02),(.725,.02,2.925,3.5,3.4,[(0,.29),(1.5,.28),(2.95,.33)],.02),(.750,.0,2.95,3.4,3.3,[(0,.46),(1.5,.46),(2.95,.50)],.02),(.750,.010,2.945,3.2,3.2,[(0,.64),(1.5,.68),(2.95,.72)],.02),(.745,.035,2.925,2.5,2.9,[(0,.78),(1.5,.86),(2.95,.90)],.02),(.728,.070,2.90,2.5,2.8,[(0,.86),(1.5,.945),(2.95,.985)],.02),(.695,.11,2.87,2.4,2.8,[(0,.905),(.6,.965),(1.5,.995),(2.95,1.035)],.02)],
 rows=[(.11,.95,.11,.915,.11,.922,.03,0),(.22,.90,.22,.948,.19,.968,.05,0),(.42,.88,.42,.985,.36,1.015,.06,0),(.60,.93,.62,1.000,.46,1.045,.05,0),(1.10,.80,1.20,1.520,.98,1.565,.08,.010),(1.4,.80,1.44,1.560,1.36,1.612,.10,.014),(1.9,.80,1.92,1.565,1.92,1.622,.10,.014),(2.40,.79,2.44,1.530,2.50,1.590,.09,.012),(2.56,.79,2.60,1.47,2.67,1.535,.06,.010),(2.77,.92,2.80,1.09,2.83,1.12,.04,.003),(2.865,.95,2.865,1.038,2.865,1.045,.02,0)],
 disp=sculpt((.43,2.40),.28,.305,.032,.06,[(_z4,.012,.10,.4,2.7)],[],.8),creases=[_z4])
MNW=dict(dlo=[(.86,1.045),(2.42,1.085),(2.52,1.16),(2.46,1.40),(2.30,1.500),(1.8,1.525),(1.42,1.515),(1.22,1.465)],dr=(.02,.05,.08,.1,.1,.1,.1,.06),surr='gloss',pil=[((1.74,1.0),(1.72,1.6),.09)],ws=(.655,1.06,.950,.92),rs=(2.58,2.75,.93,.94),face=face_mini,pz=(.50,.60),mir=(.90,1.05),mirs=.85,roofm=(1.18,2.52),roofc='gloss',
 doors=[[(.76,.99),(.75,.80),(.75,.45),(.79,.31)],[(1.77,1.01),(1.77,.31)],[(.79,.31),(1.77,.31)]],hood=[[(.0,.16),(.88,.16)],[(.88,.16),(.93,.58)]],fuel=(2.10,.80),hand=[(1.62,.90)],hm='gloss',wip=[((-.42,.56),(-.28,.60),(.20,.52)),((.18,.50),(.26,.54),(.55,.63))],rwip=(.26,1.10,1.18),lz=(.78,.89),
 int=dict(sf=1.46,zf=.58,dx=.31,rows=[(2.12,.60,.50)],dash=(1.02,1.03),range=(.70,2.72),rv=(1.20,1.44),belt=1.0,sc='small',who=[('df2',.31,0)]))
put('ev_mini',5,MN,MNW,'g','IOI74O')
# --- sport utility vehicles
def railsroof(o,x,s0,s1,m='alloy',h=.040,r=.013):
    for g in(1,-1):
        P=[]
        for s in np.linspace(s0,s1,12):
            q=o.k0.ray((g*x,s,5),(0,0,-1))[0]
            if q:u=(s-s0)/(s1-s0);P.append((g*x,s,q.z+h*min(1,7*min(u,1-u)+.05)))
        if len(P)>2:pipe(o.b,P,r,m,6)
def fin(o,s,m='paint',sc=1.):
    """shark-fin aerial"""
    q=o.k0.ray((0,s,5),(0,0,-1))[0]
    if q:
        z=q.z-.004;h=.055*sc;b=o.b
        for g in(1,-1):P=[(g*.022*sc,s-.09*sc,z),(g*.028*sc,s+.05*sc,z),(g*.004,s+.055*sc,z+h),(g*.003,s-.005,z+h*.75)];b.face(P if g>0 else P[::-1],m,None,True)
        b.face([(.028*sc,s+.05*sc,z),(-.028*sc,s+.05*sc,z),(-.004,s+.055*sc,z+h),(.004,s+.055*sc,z+h)],m)
def spoiler(o,s0,s1,z,w,m='paint'):
    """roof edge over the back window"""
    b=o.b;n=8;R=[]
    for i in range(n+1):
        x=-w+2*w*i/n;c=.05*(x/w)**2;q=o.k0.ray((x,s0,5),(0,0,-1))[0];zz=q.z if q else z;R.append([(x,s0,zz-.004),(x,s1-c,zz-.028),(x,s1-c,zz-.046),(x,s0+.02,zz-.05)])
    for a,c in zip(R,R[1:]):
        for j in(0,1,2):b.face([a[j],c[j],c[j+1],a[j+1]],m if j<1 else 'gloss',None,True)
    b.face(R[0],m);b.face(R[-1][::-1],m);o.strip  # ends
    b.box(-.14,.14,s1+.0005,s1+.003,R[n//2][1][2]-.014,R[n//2][1][2]-.004,'tailled')
def lidrear(f,z=.62,zt=.92,x=.64):
    if f.hi:f.seam('wr',[(x,z),(x+.06,zt)]);f.seam('wr',[(-x,z),(x,z)],False)
def face_suv(o,W):
    f=Face(o,W);f.head([(.56,.850),(.86,.838),(1.14,.880),(1.33,.960),(1.14,.968),(.86,.945),(.56,.925)],drl=[([(.575,.912),(.86,.931),(1.14,.954),(1.27,.956)],.011),([(.58,.864),(.80,.856)],.010)],proj=[(.68,.888,.026),(.82,.893,.026),(.96,.903,.022)])
    f.grille([(-.44,.600),(.44,.600),(.550,.720),(.545,.925),(-.545,.925),(-.550,.720)],.055,W.get('gk','x'),W.get('gn',5),W.get('gm','gloss'),.013,W.get('gf',('chrome',.014)),nr=.03)
    f.grille([(-.58,.300),(.58,.300),(.52,.425),(-.52,.425)],.05,'h',3,'trim',.018,nr=.03);f.pair([(.70,.470),(.86,.480),(.92,.640),(.80,.620)],.05,'h',2,'trim',.012,nr=.02);f.strip('wf',[(.90,.48),(.96,.63)],.014,.002,.006,'drl',True,n=2)
    f.rise('wf',rnd(quad(-.50,.50,.235,.285),.02,2) if f.hi else quad(-.5,.5,.235,.285),.010,'alu')
    f.tail([(.36,.965),(.80,.950),(1.16,.995),(1.27,1.080),(.92,1.085),(.36,1.035)],led=[([(.38,1.018),(.92,1.060),(1.22,1.070)],.013),([(.80,.966),(1.12,1.006)],.010)],white=[[(.42,.978),(.62,.972),(.62,.994),(.42,.998)]],amber=[[(.84,1.005),(1.12,1.035),(1.12,1.050),(.84,1.028)]]);f.cut('wr',quad(-.36,.36,.985,1.020),'taild' if W.get('bar',1) else 'chrome')
    f.seam('wf',[(1.31,.94),(1.38,.80),(1.38,.68)]);lidrear(f,.64,.95)
    if f.hi:
        f.rise('wr',rnd(quad(-.52,.52,.335,.415),.03,2),.012,'alu');f.seam('wr',[(1.20,.99),(1.22,.80),(1.32,.78)])
        for g in(1,-1):E=rnd([(g*.62,.330),(g*.82,.342),(g*.81,.402),(g*.63,.395)],.02,2);o.sink('wr',f.p(E),.05,'gap',x=g);o.strip('wr',f.p(E+E[:1]),.010,.004,.007,'chrome',g,ch=0,cap=False)
        f.cut('wr',[(.86,.56),(1.08,.575),(1.08,.60),(.86,.585)],'reflr',sym=True)
def face_suvev(o,W):
    f=Face(o,W);f.head([(.62,.800),(.92,.808),(1.16,.850),(1.27,.905),(1.10,.905),(.90,.885),(.62,.868)],drl=[([(.635,.857),(.90,.873),(1.10,.893),(1.22,.897)],.011),([(.64,.812),(.92,.820)],.007)],proj=[(.72,.836,.021),(.84,.842,.021),(.96,.850,.019)])
    f.strip('wf',[(-.60,.862),(.60,.862)],.008,.001,.003,'gloss',n=12);f.grille([(-.60,.300),(.60,.300),(.72,.440),(.56,.500),(-.56,.500),(-.72,.440)],.055,'d',4,'trim',.020,nr=.04)
    f.pair([(.92,.400),(1.03,.430),(1.06,.640),(1.00,.620)],.05,None,nr=.02);f.seam('front',[(-.52,.70),(-.46,.665),(.46,.665),(.52,.70)],False);f.strip('wf',[(-.64,.268),(.64,.268)],.022,.002,.010,'gloss',n=12)
    f.tail([(-1.20,.985),(-.60,.980),(.60,.980),(1.20,.985),(1.26,1.055),(.60,1.050),(-.60,1.050),(-1.26,1.055)],led=[([(-1.22,1.020),(-.60,1.015),(.60,1.015),(1.22,1.020)],.016)],dark=[[(-.42,.990),(.42,.990),(.42,1.003),(-.42,1.003)]],white=[[(.62,.990),(.78,.990),(.78,1.001),(.62,1.001)],[(-.78,.990),(-.62,.990),(-.62,1.001),(-.78,1.001)]],amber=[[(.86,.991),(1.14,.994),(1.14,1.005),(.86,1.003)],[(-1.14,.994),(-.86,.991),(-.86,1.003),(-1.14,1.005)]],sym=False)
    f.seam('wf',[(1.255,.895),(1.33,.76),(1.34,.62)]);lidrear(f,.60,.98);f.bumper(exhaust=0,lid=False,diff=(.30,.50),refl=.56,zt=.98,z=.62)
def face_big(o,W):
    """large upright car: standing bars, square lamps, tall tail lamps"""
    f=Face(o,W);f.head([(.60,.835),(.90,.830),(1.18,.850),(1.34,.880),(1.33,.985),(1.12,.985),(.88,.975),(.60,.965)],drl=[([(.62,.850),(.62,.952),(.90,.960),(1.26,.970)],.014),([(1.10,.865),(1.24,.885)],.010)],proj=[(.72,.900,.030),(.87,.904,.030),(1.01,.908,.026)])
    f.grille([(-.50,.620),(.50,.620),(.575,.700),(.580,.970),(-.580,.970),(-.575,.700)],.06,'v',15,'chrome',.018,('chrome',.022),nr=.04,near='alloyd')
    f.grille([(-.64,.330),(.64,.330),(.56,.470),(-.56,.470)],.05,'h',3,'trim',.020,nr=.03);f.pair([(.70,.470),(.85,.480),(.87,.660),(.78,.650)],.05,'h',3,'gloss',.012,nr=.02);f.strip('wf',[(.69,.455),(.87,.465),(.895,.66)],.014,.002,.008,'chrome',True,n=4)
    f.rise('wf',rnd(quad(-.54,.54,.255,.315),.02,2) if f.hi else quad(-.54,.54,.255,.315),.012,'alu')
    f.tail([(.70,.900),(1.06,.905),(1.18,.930),(1.19,1.165),(1.05,1.175),(.86,1.170),(.84,1.010),(.70,1.000)],led=[([(.88,1.150),(1.15,1.150)],.013),([(1.155,.950),(1.165,1.150)],.013),([(.72,.985),(.90,.990)],.010)],white=[[(.73,.915),(.88,.915),(.88,.955),(.73,.955)]],amber=[[(.92,1.030),(1.12,1.032),(1.12,1.070),(.92,1.068)]]);f.strip('wr',[(-.68,.955),(.68,.955)],.030,.002,.008,'chrome',n=8)
    f.seam('wf',[(1.335,.87),(1.39,.74)]);lidrear(f,.66,.90,.70)
    if f.hi:
        f.rise('wr',rnd(quad(-.56,.56,.330,.420),.03,2),.012,'alu')
        for g in(1,-1):E=rnd([(g*.66,.330),(g*.90,.345),(g*.89,.410),(g*.67,.400)],.02,2);o.sink('wr',f.p(E),.05,'gap',x=g);o.strip('wr',f.p(E+E[:1]),.012,.004,.007,'chrome',g,ch=0,cap=False)
        f.cut('wr',[(.92,.58),(1.12,.595),(1.12,.62),(.92,.605)],'reflr',sym=True)
_z5=line((0,.88),(.9,.955),(2.4,.985),(3.9,1.02),(4.7,1.06));_l5=line((0,.52),(1.4,.52),(2.4,.535),(3.3,.60),(4.7,.62));AXS=(.93,3.625)
SV=dict(L=4.62,Sf=.84,Sr=3.92,tyre=(.362,.225),ax=AXS,arch=.402,wheel=('twin5',('machined','alloyb')),knots=(1.38,2.16,2.7,3.86,4.14,4.40),knots1=(1.38,2.16,3.1,3.9,4.35),
 lev=[(.81,.12,4.49,2.6,2.8,[(0,.27),(.9,.25),(2.4,.245),(3.8,.26),(4.62,.34)],.03),(.900,.040,4.58,2.5,3.3,[(0,.35),(.9,.33),(2.4,.325),(3.8,.345),(4.62,.43)],.03),(.930,.0,4.62,2.4,3.3,[(0,.55),(.9,.56),(2.4,.56),(3.8,.58),(4.62,.65)],.03),
  (.930,.008,4.612,2.35,3.2,[(0,.77),(.9,.80),(2.4,.81),(3.8,.83),(4.62,.88)],.03),(.928,.040,4.585,2.3,3.1,[(0,.91),(.9,.965),(2.4,1.00),(3.8,1.035),(4.62,1.08)],.035),(.910,.080,4.55,2.25,3.0,[(0,.955),(.9,1.030),(2.4,1.065),(3.8,1.11),(4.62,1.15)],.04),(.868,.125,4.51,2.2,2.9,[(0,.985),(.5,1.045),(1.3,1.095),(2.4,1.120),(3.8,1.17),(4.62,1.20)],.045)],
 rows=[(.125,.95,.125,.992,.125,.998,.03,0),(.25,.90,.25,1.030,.22,1.055,.05,0),(.6,.87,.6,1.080,.52,1.112,.08,0),(1.0,.87,1.0,1.112,.90,1.150,.08,0),(1.31,.93,1.33,1.120,1.10,1.172,.05,0),(1.38,.925,1.42,1.138,1.17,1.185,.05,0),(2.16,.705,2.26,1.565,1.98,1.606,.07,.012),(2.6,.70,2.66,1.605,2.48,1.655,.09,.016),(3.2,.695,3.22,1.602,3.18,1.660,.09,.016),(3.8,.680,3.82,1.560,3.86,1.622,.08,.013),(4.06,.68,4.12,1.505,4.22,1.575,.05,.01),
  (4.34,.85,4.42,1.265,4.46,1.295,.05,.004),(4.44,.93,4.46,1.225,4.48,1.240,.04,0),(4.505,.95,4.505,1.202,4.505,1.208,.02,0)],
 disp=sculpt(AXS,.370,.402,.018,.080,[(_z5,.021,.085,.7,4.4)],[(_l5,.015,.090,1.45,3.1)],1.0),creases=[_z5,_l5],tdisp=dome(line((.2,.52),(1.35,.66)),.016,1.34))
wrap(SV,.800,.292,.930,.622)
SVW=dict(clad=.385,cladr=.52,cladw=.050,dlo=[(1.68,1.145),(3.84,1.215),(4.06,1.300),(3.98,1.415),(3.80,1.495),(3.16,1.548),(2.52,1.546),(2.27,1.502)],dr=(.02,.04,.06,.08,.1,.1,.1,.06),pil=[((2.74,1.05),(2.70,1.6),.09),((3.54,1.05),(3.48,1.6),.07)],ws=(1.43,2.11,.950,.915),rs=(4.14,4.40,.93,.95),face=face_suv,pz=(.52,.80),mir=(1.73,1.140),
 doors=[[(1.47,1.10),(1.445,.95),(1.44,.55),(1.46,.36)],[(2.75,1.12),(2.75,.36)],[(1.46,.36),(3.16,.365)],[(3.16,.365),(3.23,.62),(3.36,.78),(3.56,.93),(3.68,1.05),(3.68,1.17)]],hood=[[(.0,.185),(.90,.185)],[(.90,.185),(.91,.6),(.945,1.33)]],fuel=(4.00,.94),hand=[(2.57,1.000),(3.42,1.035)],wip=[((-.58,1.29),(-.42,1.33),(.12,1.25)),((.12,1.20),(.22,1.25),(.70,1.40))],rwip=(.36,1.27,1.35),lz=(.89,1.02),
 extra=lambda o,W:(railsroof(o,.615,2.30,3.95),fin(o,3.80),spoiler(o,4.06,4.28,1.55,.60)),int=dict(sf=2.44,zf=.72,rows=[(3.28,.74)],dash=(1.92,1.155),range=(1.52,4.35),shelf=(3.52,4.35,1.16),rv=(2.18,1.50),belt=1.13,who=[('dm1',.37,0),('pf2',-.38,1)]))
put('suv_compact',12,SV,SVW,'b','IOO5I')
_z6=line((0,.80),(.9,.885),(2.4,.92),(3.9,.97),(4.8,1.02));_l6=line((0,.46),(1.4,.44),(2.5,.48),(3.6,.56),(4.8,.58));AXE=(.92,3.81)
SE=dict(L=4.75,Sf=.84,Sr=4.02,tyre=(.366,.245),ax=AXE,arch=.404,wheel=('turbine',('machined','alloyb')),knots=(1.28,2.12,2.8,3.85,4.50),knots1=(1.28,2.12,3.1,3.9,4.5),
 lev=[(.83,.13,4.61,2.5,2.7,[(0,.25),(.9,.23),(2.4,.225),(3.9,.24),(4.75,.33)],.03),(.922,.042,4.705,2.4,2.7,[(0,.325),(.9,.305),(2.4,.30),(3.9,.32),(4.75,.41)],.03),(.955,.0,4.75,2.3,2.6,[(0,.51),(.9,.52),(2.4,.52),(3.9,.55),(4.75,.62)],.03),
  (.955,.012,4.742,2.25,2.5,[(0,.70),(.9,.74),(2.4,.75),(3.9,.79),(4.75,.85)],.03),(.950,.055,4.72,2.2,2.4,[(0,.83),(.9,.90),(2.4,.94),(3.9,.99),(4.75,1.05)],.04),(.928,.100,4.695,2.15,2.4,[(0,.875),(.9,.965),(2.4,1.01),(3.9,1.07),(4.75,1.115)],.045),(.882,.150,4.67,2.1,2.4,[(0,.900),(.5,.965),(1.2,1.030),(2.4,1.070),(3.9,1.135),(4.75,1.160)],.05)],
 rows=[(.15,.95,.15,.907,.15,.913,.03,0),(.27,.90,.27,.945,.24,.970,.05,0),(.6,.87,.6,1.005,.52,1.040,.08,0),(.95,.87,.95,1.048,.85,1.088,.08,0),(1.22,.93,1.24,1.060,1.00,1.115,.05,0),(1.29,.925,1.33,1.078,1.07,1.128,.05,0),(2.14,.690,2.26,1.530,1.92,1.572,.07,.010),(2.6,.685,2.66,1.566,2.48,1.616,.09,.015),(3.1,.675,3.12,1.560,3.08,1.618,.09,.016),(3.6,.655,3.63,1.505,3.66,1.566,.09,.014),(3.90,.65,3.96,1.435,4.02,1.500,.07,.012),
  (4.44,.83,4.52,1.215,4.56,1.250,.05,.005),(4.54,.91,4.58,1.180,4.62,1.212,.03,0),(4.60,.94,4.62,1.172,4.65,1.200,.02,0),(4.665,.955,4.665,1.163,4.665,1.170,.02,0)],
 disp=sculpt(AXE,.374,.404,.021,.085,[(_z6,.017,.085,.7,4.5)],[(_l6,.018,.095,1.45,3.3)],.95),creases=[_z6,_l6],tdisp=dome(line((.2,.48),(1.25,.62)),.014,1.24))
wrap(SE,.765,.280,.955,.585)
SEW=dict(clad=.345,cladr=.42,cladw=.030,cladm='gloss',lip='gloss',dlo=[(1.60,1.090),(4.02,1.185),(4.20,1.250),(3.92,1.390),(3.58,1.480),(3.06,1.532),(2.54,1.528),(2.28,1.485)],dr=(.02,.04,.05,.1,.1,.1,.1,.06),surr='gloss',pil=[((2.78,1.0),(2.74,1.6),.09),((3.70,1.05),(3.60,1.6),.05)],ws=(1.33,2.08,.950,.915),rs=(3.97,4.47,.91,.93),face=face_suvev,pz=(.575,.79),mir=(1.64,1.085),mirp='gloss',roof=(2.24,3.75),roofs=(2.95,),
 doors=[[(1.42,1.045),(1.395,.90),(1.39,.50),(1.41,.33)],[(2.79,1.075),(2.79,.33)],[(1.41,.33),(3.32,.335)],[(3.32,.335),(3.40,.60),(3.53,.78),(3.73,.94),(3.86,1.06),(3.86,1.15)]],hood=[[(.0,.215),(.90,.215)],[(.90,.215),(.905,.6),(.945,1.24)]],hand=[(2.60,.955),(3.58,1.000)],hk='flush',wip=[((-.60,1.19),(-.44,1.23),(.12,1.15)),((.12,1.10),(.22,1.15),(.72,1.30))],lz=(.85,1.02),
 extra=lambda o,W:fin(o,3.86,'gloss'),int=dict(sf=2.44,zf=.66,rows=[(3.36,.68)],dash=(1.88,1.095),range=(1.45,4.45),shelf=(3.60,4.45,1.14),rv=(2.18,1.46),belt=1.08,cols=('seatb','dash2'),who=[('df1',.38,0),('pm1',-.38,0),('pk',.36,1)]))
put('suv_ev',11,SE,SEW,'g','O9IO4I')
SB,SBW=scaled(SV,SVW,1.088,1.055,1.055,dict(n={2:(33,8,9)},tyre=(.392,.255),arch=.434,ax=(.95,3.96),wheel=('y5',('machined','alloyb')),zc=.400),dict(face=face_big,clad=.40,cladr=.50,cladw=.045,hm='chrome',surr='chrome',fs=(1.03,1.055,0),pz=(.60,.79),pil=[((2.98,1.05),(2.94,1.8),.09),((3.88,1.05),(3.84,1.8),.10)],
 rs=(4.52,4.80,.93,.95),extra=lambda o,W:(railsroof(o,.65,2.45,4.35,'chrome',.05,.016),fin(o,4.18),spoiler(o,4.45,4.66,1.66,.62)),int=dict(who=[('dm2',.39,0),('pm1',-.39,0),('pf1',.38,1)],cols=('seatr','dash'))))
_z7=line((0,.95),(.9,1.01),(2.6,1.045),(4.3,1.075),(5.1,1.10));_l7=line((0,.56),(1.5,.56),(2.6,.57),(3.6,.61),(5.1,.63))
SB['lev']=[(a,b,c+(.04 if i>3 else 0),d,3.4,z,tp) for i,(a,b,c,d,e,z,tp) in enumerate(SB['lev'])]
SB['rows']=SB['rows'][:8]+[(3.5,.72,3.52,1.700,3.5,1.755,.09,.016),(4.2,.715,4.22,1.672,4.24,1.730,.08,.013),(4.50,.715,4.55,1.620,4.63,1.690,.05,.01),(4.82,.87,4.88,1.330,4.92,1.360,.05,.004),(4.90,.94,4.91,1.292,4.92,1.305,.03,0),(4.945,.955,4.945,1.268,4.945,1.274,.02,0)]
SBW['dlo']=[(1.84,1.210),(4.36,1.270),(4.52,1.360),(4.46,1.520),(4.32,1.600),(3.46,1.640),(2.76,1.634),(2.49,1.588)]
SBW['doors']=[[(1.60,1.16),(1.575,1.00),(1.57,.58),(1.59,.38)],[(2.99,1.18),(2.99,.38)],[(1.59,.38),(3.46,.385)],[(3.46,.385),(3.53,.65),(3.66,.82),(3.88,.99),(4.00,1.10),(4.00,1.24)]]
SB.update(disp=sculpt((.95,3.96),.400,.434,.018,.085,[(_z7,.018,.085,.7,4.8)],[(_l7,.015,.090,1.55,3.4)],1.06),creases=[_z7,_l7],knots=(1.50,2.35,2.94,4.2,4.55,4.86),knots1=(1.50,2.35,3.3,4.25,4.8))
wrap(SB,.800,.322,.880,.645)
put('suv_large',7,SB,SBW,'b','I46O2')
# --- taxis: yellow with a coloured band along the flanks
def taxi(col,word='出租'):
    def pre(o,W):
        s=lambda z0,z1:quad(.62,4.30,z0,z1);o.cut('side',s(.415,.755),col,tag='b');o.cut('side',s(.385,.405),'stripe',tag='b') if o.lod else 0
    def extra(o,W):
        q=o.k0.ray((0,2.30,5),(0,0,-1))[0];z=q.z-.01;b=o.b;y=2.32;P=lambda x,s,h:(x,y+s,z+h);R_=[]
        for h,w,d in((.0,.19,.060),(.02,.19,.060),(.10,.165,.040),(.115,.150,.028)):R_.append([P(-w,-d,h),P(w,-d,h),P(w,d,h),P(-w,d,h)])
        loft(b,R_,'cream',True,False);[text(b,'出租',lambda u,v,g=g:(u*(1 if g<0 else -1),y+g*(.0555-.020*(v+.035)/.08),z+.030+v),.062,'gap',res=2) for g in(-1,1)]
        for g in(1,-1):
            text(b,'TAXI',VE.on(o.k0,g,3.06 if g>0 else 3.06,.555,.004),.115,'stripe')
            text(b,word,VE.on(o.k0,g,2.02,.545,.004),.115,'stripe');text(b,'O1I6O',VE.on(o.k0,g,2.02,.455,.004),.055,'stripe')
        fin(o,3.42,'yellow',.8)
    def near(o,W):z=o.k0.ray((0,2.30,5),(0,0,-1))[0].z;o.b.box(-.18,.18,2.265,2.375,z-.01,z+.105,'cream','b')
    return dict(pre=pre,extra=extra,near=near,surr='gloss',strip=(),mirp='yellow',pz=(.425,.735),int=dict(who=[('dm2',.35,0),('pm1',-.36,1)],cols=('seatg','dash'),sc='small'))
TX,TXW=scaled(MID,MIDW,.957,.972,1.012,dict(tyre=(.318,.205),arch=.350,paint='yellow',wheel=('cap',('alloy','alloyd'))),dict(taxi('tblue'),face=face_mid));put('taxi_blue',4,TX,TXW,'b','OI16O')
TX2,TXW2=scaled(MID,MIDW,.957,.972,1.012,dict(tyre=(.318,.205),arch=.350,paint='yellow',wheel=('aero',('alloy','alloyb'))),dict(taxi('tgreen'),face=face_ev,bar=0,gk='d'));put('taxi_green',3,TX2,TXW2,'g','IO61OI')
# --- business van with sliding doors
def face_mpv(o,W):
    f=Face(o,W);f.head([(.58,.835),(.84,.800),(1.08,.835),(1.28,.945),(1.12,.985),(.84,.945),(.60,.925)],drl=[([(.60,.850),(.84,.818),(1.06,.850),(1.10,.905)],.013),([(.62,.915),(.84,.934),(1.10,.972)],.009)],proj=[(.72,.875,.028),(.87,.880,.028)],strips=[([(1.0,.90),(1.18,.945)],.02)])
    f.grille([(-.40,.430),(.40,.430),(.560,.700),(.570,.915),(-.570,.915),(-.560,.700)],.055,'h',10,'chrome',.013,('chrome',.018),nr=.03,near='alloyd')
    f.grille([(-.56,.255),(.56,.255),(.52,.350),(-.52,.350)],.05,'h',2,'trim',.018,nr=.03);f.pair([(.68,.350),(.86,.375),(.88,.650),(.76,.620)],.05,'h',5,'gloss',.012,nr=.03);f.strip('wf',[(.60,.330),(.90,.350),(.945,.430),(.93,.66)],.016,.002,.008,'chrome',True,n=6)
    f.tail([(.72,.930),(1.00,.935),(1.06,.960),(1.05,1.300),(.98,1.330),(.86,1.320),(.82,1.090),(.72,1.060)],led=[([(1.035,.98),(1.025,1.30)],.014),([(.84,1.075),(.88,1.30)],.012),([(.73,1.045),(.83,1.070)],.010)],white=[[(.74,.945),(.90,.945),(.90,.985),(.74,.985)]],amber=[[(.89,1.10),(1.00,1.10),(1.00,1.16),(.90,1.16)]]);f.strip('wr',[(-.70,.990),(.70,.990)],.034,.002,.008,'chrome',n=8)
    f.seam('wf',[(1.265,.925),(1.35,.78),(1.36,.60)])
    if f.hi:f.seam('wr',[(.70,.50),(.70,.93)]);f.seam('wr',[(-.70,.50),(.70,.50)],False)
    f.bumper(exhaust=1,lid=False,z=.50,zt=.84,diff=(.25,.37),refl=.44)
_z8=line((0,.88),(.9,.955),(2.6,.985),(4.4,1.01),(5.2,1.03));_l8=line((0,.42),(1.4,.42),(2.6,.43),(3.6,.46),(5.2,.48));AXV=(.965,4.055)
VN=dict(L=5.20,Sf=.88,Sr=4.60,tyre=(.345,.225),ax=AXV,arch=.382,wheel=('multi10',('machined','alloyb')),knots=(1.24,2.12,2.7,4.6,4.88,5.08),knots1=(1.24,2.12,3.3,4.6,5.05),
 lev=[(.83,.12,5.08,2.6,4.0,[(0,.225),(.9,.21),(2.4,.205),(4.2,.22),(5.2,.29)],.025),(.915,.040,5.165,2.5,4.0,[(0,.29),(.9,.27),(2.4,.265),(4.2,.285),(5.2,.37)],.025),(.940,.0,5.20,2.4,4.0,[(0,.50),(.9,.50),(2.4,.51),(4.2,.53),(5.2,.60)],.02),
  (.940,.010,5.195,2.35,4.0,[(0,.72),(.9,.75),(2.4,.76),(4.2,.78),(5.2,.84)],.02),(.936,.050,5.185,2.3,3.8,[(0,.87),(.9,.93),(2.4,.965),(4.2,.99),(5.2,1.03)],.022),(.924,.095,5.17,2.2,3.7,[(0,.925),(.9,1.005),(2.4,1.040),(4.2,1.065),(5.2,1.095)],.025),(.895,.140,5.15,2.2,3.6,[(0,.955),(.5,1.025),(1.2,1.080),(2.4,1.105),(4.2,1.125),(5.2,1.14)],.025)],
 rows=[(.14,.95,.14,.962,.14,.968,.03,0),(.27,.90,.27,1.005,.24,1.032,.05,0),(.6,.87,.6,1.070,.52,1.105,.08,0),(.93,.88,.93,1.112,.82,1.155,.08,0),(1.18,.94,1.20,1.125,.96,1.200,.06,0),(1.25,.935,1.30,1.150,1.04,1.215,.05,0),(2.12,.775,2.24,1.690,1.88,1.735,.08,.012),(2.7,.775,2.74,1.728,2.56,1.785,.10,.016),(3.6,.775,3.62,1.738,3.6,1.798,.10,.016),(4.5,.77,4.52,1.712,4.5,1.775,.10,.014),(4.86,.77,4.90,1.655,4.95,1.725,.06,.012),
  (5.07,.93,5.10,1.200,5.12,1.230,.05,.004),(5.12,.96,5.125,1.155,5.13,1.165,.03,0),(5.148,.97,5.148,1.142,5.148,1.147,.02,0)],
 disp=sculpt(AXV,.352,.382,.014,.080,[(_z8,.017,.085,.7,5.0)],[(_l8,.014,.085,1.45,3.6)],.95),creases=[_z8,_l8],tdisp=dome(line((.2,.50),(1.2,.64)),.014,1.2))
wrap(VN,.765,.245,.900,.485)
VNW=dict(dlo=[(1.66,1.130),(4.70,1.175),(4.90,1.270),(4.80,1.540),(4.62,1.640),(3.6,1.682),(2.58,1.674),(2.32,1.625)],dr=(.02,.05,.06,.08,.1,.1,.1,.06),pil=[((1.97,1.0),(1.95,1.75),.035),((2.92,1.0),(2.86,1.75),.10),((4.02,1.0),(3.98,1.75),.10)],ws=(1.31,2.06,.955,.92),rs=(4.89,5.075,.93,.95),face=face_mpv,pz=(.56,.80),mir=(1.76,1.130),
 doors=[[(1.62,1.085),(1.575,.95),(1.57,.50),(1.60,.31)],[(2.94,1.10),(2.94,.31)],[(1.60,.31),(3.58,.315)],[(3.58,.315),(3.60,.62),(3.72,.82),(4.04,.96),(4.04,1.13)],[(3.08,1.045),(4.72,1.070)]],hood=[[(.0,.20),(.89,.20)],[(.89,.20),(.90,.6),(.95,1.20)]],fuel=(4.50,.80),hand=[(2.74,.945),(3.10,.950)],hm='chrome',wip=[((-.60,1.16),(-.45,1.20),(.10,1.10)),((.10,1.07),(.20,1.12),(.72,1.27))],rwip=(.36,1.24,1.32),lz=(.86,1.10),
 strip=[(quad(1.45,3.62,.285,.312),'chrome')],extra=lambda o,W:fin(o,4.35),int=dict(sf=2.62,zf=.74,rows=[(3.50,.72,'cap'),(4.38,.74,.60)],dash=(1.94,1.125),range=(1.42,5.0),rv=(2.14,1.60),belt=1.10,cols=('seatb','dash2'),who=[('dm1',.40,0),('pm2',-.42,1),('pf2',.42,1)]))
put('mpv',6,VN,VNW,'b','O5I7O')
# --- small white van that brings goods
def face_van(o,W):
    f=Face(o,W);f.head([(.44,.780),(.74,.760),(.98,.840),(1.02,1.000),(.90,1.010),(.66,.900),(.46,.870)],drl=[],proj=[(.62,.820,.042),(.82,.860,.040)],amber=[([(.955,.86),(.985,.975)],.03)],floor='reflect',lens='lens')
    f.grille([(-.36,.790),(.36,.790),(.39,.860),(-.39,.860)],.035,'x',2,'trim',.012,nr=.02);f.grille([(-.50,.50),(.50,.50),(.46,.615),(-.46,.615)],.04,'h',3,'trim',.016,nr=.03)
    f.pair([(.62,.44),(.80,.45),(.80,.56),(.64,.55)],.04,None,nr=.02);f.seam('wf',[(-1.10,.700),(1.10,.700)],False)
    f.tail([(.70,.80),(.86,.80),(.88,1.18),(.73,1.18)],led=[([(.745,1.02),(.845,1.02)],.05)],white=[[(.715,.82),(.84,.82),(.845,.90),(.72,.90)]],amber=[[(.72,.92),(.845,.92),(.85,.985),(.725,.985)]])
    if f.hi:f.seam('wr',[(.68,.52),(.68,1.25)]);f.seam('wr',[(-.68,.52),(.68,.52)],False);f.strip('wr',[(-.36,.90),(.36,.90)],.030,.002,.010,'chrome',n=6)
    f.cut('wr',quad(-.50,.50,.32,.40),'trim')
_z9=line((0,.86),(5,.90))
WV=dict(L=4.42,Sf=.52,Sr=3.98,tyre=(.298,.175),ax=(.70,3.62),arch=.335,paint='white',wheel=('steel',('alloy','alloyd')),tuck=.03,knots=(.60,1.34,2.0,3.9,4.16,4.32),knots1=(.60,1.34,2.6,3.9,4.3),
 lev=[(.755,.07,4.33,3.4,5,[(0,.30),(2,.28),(4.42,.32)],.015),(.815,.02,4.41,3.2,5,[(0,.36),(2,.34),(4.42,.40)],.015),(.835,.0,4.42,3.0,5,[(0,.54),(2,.54),(4.42,.58)],.012),(.835,.020,4.415,2.8,4.6,[(0,.74),(2,.76),(4.42,.80)],.012),(.830,.060,4.405,2.7,4.4,[(0,.90),(2,.96),(4.42,1.00)],.012),(.818,.105,4.395,2.6,4.2,[(0,.985),(2,1.055),(4.42,1.085)],.012),(.798,.145,4.38,2.6,4.2,[(0,1.030),(.6,1.085),(2,1.115),(4.42,1.135)],.012)],
 rows=[(.145,.95,.145,1.036,.145,1.042,.03,0),(.25,.92,.25,1.075,.22,1.095,.05,0),(.44,.92,.44,1.115,.38,1.140,.05,0),(.56,.945,.58,1.125,.44,1.160,.05,0),(1.32,.85,1.42,1.765,1.16,1.800,.09,.008),(1.7,.855,1.74,1.812,1.64,1.866,.12,.010),(2.6,.855,2.62,1.822,2.6,1.880,.12,.010),(3.7,.85,3.72,1.805,3.7,1.862,.12,.010),(4.12,.85,4.16,1.755,4.20,1.815,.07,.008),(4.31,.95,4.33,1.210,4.34,1.230,.04,.002),(4.35,.97,4.355,1.150,4.36,1.158,.02,0),(4.378,.975,4.378,1.137,4.378,1.141,.02,0)],
 disp=sculpt((.70,3.62),.306,.335,.012,.05,[(_z9,.010,.08,.6,4.2)],[],.86),creases=[_z9])
WVW=dict(dlo=[(.88,1.150),(4.02,1.165),(4.12,1.25),(4.05,1.60),(3.90,1.715),(2.6,1.742),(1.74,1.735),(1.46,1.680)],dr=(.02,.05,.06,.08,.1,.1,.1,.06),surr='white',ring=.010,pil=[((1.12,1.0),(1.12,1.8),.030),((2.02,1.0),(1.98,1.8),.13),((3.02,1.0),(3.00,1.8),.12)],ws=(.63,1.28,.955,.93),rs=(4.17,4.31,.92,.94),face=face_van,pz=(.60,.70),mir=(1.00,1.145),mirs=.95,mirp='white',
 doors=[[(.92,1.10),(.90,.90),(.93,.72),(1.03,.40)],[(2.04,1.10),(2.04,.38)],[(1.05,.38),(3.06,.385)],[(3.06,.385),(3.08,1.13)],[(2.10,.80),(4.10,.82)]],hood=[[(.0,.18),(.90,.18)],[(.90,.18),(.93,.54)]],fuel=(3.30,.62),hand=[(1.88,.93),(2.20,.94)],hm='trim',wip=[((-.52,.50),(-.38,.54),(.12,.46)),((.10,.45),(.20,.49),(.62,.58))],rwip=(.34,1.22,1.30),lz=(.85,1.0),
 int=dict(sf=1.62,zf=.80,rows=[],dash=(1.02,1.150),range=(.68,4.3),belt=1.12,sc='small',cols=('seatg','dash'),who=[('dm2',.36,0)]))
def vanload(o,W):
    b=o.b;rs=np.random.RandomState(4);b.box(-.70,.70,1.98,2.0,.5,1.35,'grey','b')
    for s,x,w,d,z,h in((2.35,-.40,.32,.26,.5,.75),(2.40,.32,.30,.30,.5,.92),(2.95,-.30,.40,.24,.5,.88),(2.98,.42,.24,.26,.5,.70),(3.55,-.32,.34,.28,.5,.80),(3.60,.38,.30,.28,.5,.95),(2.42,.30,.22,.22,1.42,.28)):b.box(x-w,x+w,s-d,s+d,z,z+h,'card','b');b.box(x-w-.001,x+w+.001,s-.03,s+.03,z,z+h+.002,'cream','b')
    for g in(1,-1):text(b,'同城配送',VE.on(o.k0,g,2.62 if g>0 else 2.62,.62,.004),.20,'tblue')
WVW['extra']=vanload;put('van_white',5,WV,WVW,'b','I2OO8')
# --- pickup with a double cab
def face_pick(o,W):
    f=Face(o,W);f.head([(.62,.880),(.92,.875),(1.18,.900),(1.30,.950),(1.27,1.035),(1.05,1.040),(.64,1.030)],drl=[([(.64,1.012),(1.02,1.022),(1.02,.960),(1.22,.965)],.013)],proj=[(.75,.945,.032),(.90,.948,.032)])
    f.grille([(-.52,.700),(.52,.700),(.595,.780),(.595,1.020),(-.595,1.020),(-.595,.780)],.06,'h',4,'chrome',.034,('chrome',.024),nr=.04,near='alloyd');f.grille([(-.56,.390),(.56,.390),(.50,.520),(-.50,.520)],.05,'d',3,'trim',.020,nr=.03);f.pair([(.70,.490),(.90,.500),(.92,.600),(.74,.590)],.05,None,nr=.02)
    f.rise('wf',rnd(quad(-.58,.58,.305,.365),.02,2) if f.hi else quad(-.58,.58,.305,.365),.012,'alu')
    f.tail([(.78,.800),(.98,.800),(1.00,1.130),(.80,1.130)],led=[([(.965,.82),(.975,1.115)],.016),([(.80,1.110),(.97,1.110)],.014),([(.80,.955),(.96,.955)],.012)],white=[[(.80,.815),(.94,.815),(.945,.865),(.80,.865)]],amber=[[(.80,.885),(.945,.885),(.945,.935),(.80,.935)]])
    if f.hi:f.seam('wr',[(.76,.62),(.76,1.16)]);f.seam('wr',[(-.76,.62),(.76,.62)],False);f.sink('wr',rnd(quad(-.10,.10,1.01,1.07),.02,3),.03,'gap')
    f.cut('wr',[(-.95,.38),(.95,.38),(.95,.56),(-.95,.56)],'alu');f.cut('wr',quad(-.50,.50,.42,.55),'trim');f.seam('wf',[(1.29,.94),(1.36,.80)])
_z10=line((0,.95),(.9,1.02),(2.6,1.05),(5.4,1.07));_l10=line((0,.58),(1.6,.60),(2.6,.61),(5.4,.66));AXP=(.955,4.185)
PK=dict(L=5.36,Sf=.80,Sr=4.96,tyre=(.388,.255),ax=AXP,arch=.436,wheel=('five',('machined','alloyb')),knots=(1.46,2.28,2.8,3.24,3.39,3.43,3.47,3.51,3.56,3.66),knots1=(1.46,2.28,3.2,3.40,3.53),n={2:(50,11,9),1:(16,4,5)},
 lev=[(.84,.10,5.25,2.8,6,[(0,.36),(2.4,.34),(5.36,.40)],.02),(.915,.030,5.34,2.7,6,[(0,.43),(2.4,.41),(5.36,.48)],.02),(.945,.0,5.36,2.6,6,[(0,.62),(2.4,.62),(5.36,.68)],.02),(.945,.006,5.355,2.5,6,[(0,.84),(2.4,.86),(5.36,.88)],.02),(.942,.030,5.345,2.4,6,[(0,.98),(.9,1.035),(2.4,1.07),(5.36,1.08)],.022),(.930,.065,5.335,2.4,6,[(0,1.035),(.9,1.10),(2.4,1.13),(5.36,1.135)],.024),(.900,.105,5.32,2.3,6,[(0,1.065),(.5,1.120),(1.3,1.160),(2.4,1.175),(5.36,1.175)],.026)],
 rows=[(.105,.95,.105,1.072,.105,1.078,.03,0),(.22,.90,.22,1.108,.19,1.130,.05,0),(.6,.87,.6,1.150,.52,1.180,.08,0),(1.0,.87,1.0,1.180,.90,1.215,.08,0),(1.36,.93,1.38,1.185,1.16,1.235,.05,0),(1.44,.925,1.48,1.205,1.23,1.250,.05,0),(2.24,.74,2.34,1.692,2.06,1.735,.08,.012),(2.6,.74,2.64,1.735,2.50,1.790,.10,.015),(3.0,.74,3.02,1.738,3.0,1.796,.10,.015),(3.33,.73,3.35,1.700,3.36,1.765,.07,.012),(3.42,.745,3.42,1.655,3.43,1.715,.05,.010),(3.50,.93,3.485,1.215,3.485,1.222,.03,0),(3.56,.965,3.56,1.192,3.56,1.196,.025,0),(4.5,.965,4.5,1.192,4.5,1.196,.025,0),(5.25,.965,5.25,1.192,5.25,1.196,.025,0),(5.318,.97,5.318,1.178,5.318,1.182,.02,0)],
 hr=.045,disp=sculpt(AXP,.396,.436,.030,.085,[(_z10,.016,.085,.7,5.2)],[(_l10,.012,.090,1.55,3.6)],1.04),creases=[_z10,_l10],tdisp=dome(line((.2,.52),(1.4,.66)),.022,1.38))
def bedbox(o,W):
    b=o.b;P=[(-.80,3.64),(.80,3.64),(.80,5.24),(-.80,5.24)]
    if not o.hi:o.cut('top',P,'bed',tag='t');return
    S,G=o.cut('top',P,None,hole=True,tag='t');zf=.74
    for p,q in S:b.face([p[:3],q[:3],(q[0],q[1],zf),(p[0],p[1],zf)],'bed')
    b.face([(-.80,3.64,zf),(.80,3.64,zf),(.80,5.24,zf),(-.80,5.24,zf)],'bed')
    for i in range(9):x=-.72+i*.18;b.box(x-.025,x+.025,3.66,5.22,zf,zf+.014,'trim2','b')
    for a in AXP[1:]:[b.box(g*.80,g*.60,a-.42,a+.42,zf,zf+.22,'bed','b') for g in(1,-1)]
    for g in(1,-1):   # sports bar and rails
        pipe(b,[(g*.80,4.28,1.205),(g*.78,3.98,1.40),(g*.74,3.72,1.60),(g*.60,3.68,1.655),(0,3.68,1.665)],.030,'gloss',8);pipe(b,[(g*.80,3.74,1.205),(g*.76,3.72,1.57)],.024,'gloss',6);pipe(b,[(g*.835,4.36,1.215),(g*.835,4.40,1.245),(g*.835,5.10,1.245),(g*.835,5.14,1.215)],.012,'alloyd',6)
        b.box(g*.90,g*1.00,1.62,3.36,.375,.415,'trim');[b.box(g*.80,g*.92,q,q+.05,.36,.40,'under') for q in(1.8,3.1)]
    b.box(-.42,-.05,4.1,4.7,zf+.014,zf+.36,'card','b');b.box(.05,.52,4.35,4.95,zf+.014,zf+.27,'tarp','b')
wrap(PK,.845,.378)
PKW=dict(clad=None,dlo=[(1.72,1.195),(3.26,1.215),(3.34,1.27),(3.28,1.60),(3.18,1.670),(2.9,1.690),(2.56,1.682),(2.34,1.635)],dr=(.02,.04,.04,.08,.06,.1,.1,.06),pil=[((2.60,1.05),(2.56,1.75),.09)],ws=(1.49,2.18,.955,.92),rs=(3.427,3.482,.90,.93),rsm=(.03,.006,.008),face=face_pick,pz=(.625,.72),mir=(1.79,1.190),
 doors=[[(1.54,1.15),(1.51,1.00),(1.51,.60),(1.53,.44)],[(2.62,1.165),(2.62,.44)],[(1.53,.44),(3.38,.445)],[(3.38,.445),(3.42,.80),(3.42,1.165)],[(3.555,.445),(3.555,1.18)]],hood=[[(.0,.165),(.90,.165)],[(.90,.165),(.905,.6),(.945,1.40)]],fuel=(3.78,.98),hand=[(2.44,1.075),(3.24,1.085)],hm='chrome',wip=[((-.58,1.35),(-.42,1.39),(.12,1.31)),((.12,1.26),(.22,1.31),(.70,1.45))],lz=(.95,.97),lip='trim',
 pre=bedbox,extra=lambda o,W:(railsroof(o,.64,2.42,3.22,'alloyd',.035),fin(o,3.1)),int=dict(sf=2.46,zf=.80,rows=[(3.14,.80)],dash=(1.98,1.205),range=(1.6,3.40),rv=(2.26,1.60),belt=1.18,sc='big',who=[('dm1',.38,0),('pm1',-.38,0)]))
put('pickup',4,PK,PKW,'b','I7O4O')
# ---------------------------------------------------------------- vehicles that are not cars: a cab or a whole body from the shell, everything else from solids
def cvx(b,R,m,cap=True,smooth=True):
    """convex solid through rings of equal length; faces turned outwards by themselves; m: one material or one per band"""
    X=[np.array(r,float) for r in R];c=np.concatenate(X).mean(0);n=len(X[0])
    def put_(q,mm):
        q=np.array(q);nn=sum(np.cross(q[i]-q[0],q[i+1]-q[0]) for i in range(1,len(q)-1));b.face([tuple(v) for v in (q if nn@(q.mean(0)-c)>0 else q[::-1])],mm,None,smooth)
    for k,(p,q) in enumerate(zip(X,X[1:])):
        for i in range(n):j=(i+1)%n;put_([p[i],p[j],q[j],q[i]],m[k] if isinstance(m,(list,tuple)) else m)
    if cap:put_(X[0],m[0] if isinstance(m,(list,tuple)) else m);put_(X[-1],m[-1] if isinstance(m,(list,tuple)) else m)
def rbox(b,x0,x1,s0,s1,z0,z1,m,r=.03,e=.012,n=2):
    """box with rounded edges along x and a small bevel at its sides"""
    P=rnd(quad(s0,s1,z0,z1),r,n);Q=inset(P,e*.8);cvx(b,[[(x0,*q) for q in Q],[(x0+e,*q) for q in P],[(x1-e,*q) for q in P],[(x1,*q) for q in Q]],m)
def bx(o,x0,x1,s0,s1,z0,z1,m,r=.03,**k):
    if o.hi:rbox(o.b,x0,x1,s0,s1,z0,z1,m,r,**k)
    else:o.b.box(min(x0,x1),max(x0,x1),s0,s1,z0,z1,m,'' if o.lod else 'b')
def body(name,L,C,lod,kind='car'):
    o=Body(name,L,lod);o.kind=kind;o.C=C;o.panes=[];o.k=shell(C,lod);o.k0=Sk([list(f) for f in o.k.F]);return o
def win(o,pr,P,x=0,tag='b',ring=.022,r=.05,open_=False,g='glass',frame='gloss'):
    if not o.hi:o.cut(pr,P,'under' if open_ else 'oglass',x=x,tag=tag);return
    if ring:o.cut(pr,rnd(inset(P,-ring),r+ring*.6,3),frame,x=x,tag=tag)
    q=rnd(P,r,3);S,_=o.cut(pr,q,None if open_ else g,x=x,tag=tag,edge=True,hole=open_);o.panes.append((pr,q,tag))
    for a,b in S:o.b.face([a[:3],b[:3],b[:3]-b[3:6]*.032,a[:3]-a[3:6]*.032],frame,None,True)
def lining(o,s0,s1,fl,belt,low='door',up='head',n=(24,6,6),fs=None):
    """inner side of the shell, seen through the windows"""
    if not o.hi:return
    q=shell(dict(o.C,creases=(),paint='door'),1,n);F=[]
    for pr,P,t in o.panes:q.cut(pr,P,None,tag=t,hole=True)
    for v,m,t in q.F:
        if t=='b' and v[:,2].max()<fl or v[:,1].max()<s0 or v[:,1].min()>s1:continue
        r=v[::-1].copy();r[:,:3]-=r[:,3:6]*.036;r[:,2]=np.maximum(r[:,2],fl);r[:,3:6]*=-1;F.append([r,low if v[:,2].mean()<belt else up,t])
    o.sub.append(Sk(F));w=o.C['lev'][2][0]-.05;fs=fs or s0;o.b.face([(-w,fs,fl),(w,fs,fl),(w,s1,fl),(-w,s1,fl)],'carpet')
def dashb(o,xw,ds,dz,m='dash',deep=.5,h=.42):
    if not o.hi:return
    n=5;prof=[(-deep,dz-.04),(-.16,dz),(-.03,dz-.012),(.015,dz-.06),(0,dz-.18),(-.08,dz-h)];X=np.linspace(-1,1,n+1);G=[]
    def half(s,z):
        h=o.k0.ray((5,s,z),(-1,0,0))[0];return min(xw,h.x-.05) if h and h.x>.15 else .1
    H=[half(ds+p[0]-.05,p[1]) for p in prof];G=[[(x*w,ds+p[0]-.05*x*x,p[1]) for p,w in zip(prof,H)] for x in X]
    for i in range(n):
        for j in range(len(prof)-1):o.b.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]][::-1],m,None,True)
def armmirror(o,sg,s,z,x,h=.17,w=.085,att=((.35,-.25),(.35,.25)),m='trim'):
    """tall mirror held in front of the cab by two arms"""
    b=o.b
    if o.lod==0:return
    if o.lod==1:b.box(sg*x-w,sg*x+w,s-.03,s+.03,z-h,z+h,m);return
    rbox(b,sg*x-w,sg*x+w,s-.045,s+.028,z-h,z+h,m,.022,.018);P=[(sg*x+a,s+.0295,z+c) for a,c in rnd(quad(-w*.84,w*.84,-h*.88,h*.88),.02,2)];b.face(P[::-1],'mirror')
    for ds,dz in att:
        r=o.k0.pt('side',s+ds,z+dz,sg)
        if r is not None:pipe(b,[tuple(r[:3]-r[3:6]*.01),(sg*x,s+.06+ds*.3,z+dz*.95),(sg*x,s-.005,z+max(-.86*h,min(.86*h,dz*.55)))],.011,m,6)
def fender(o,a,r,x0,x1,m='trim',zc=None,t0=-.15,t1=math.pi+.15,th=.012):
    """half ring over a wheel, x0 inner, x1 outer (signed)"""
    n=12 if o.hi else 6;zc=zc or r;b=o.b
    if o.lod==0:return
    T_=np.linspace(t0,t1,n+1);f=lambda t,x,q:(x,a+q*math.cos(t),zc+q*math.sin(t));s=1 if x1>x0 else -1
    for u,v in zip(T_,T_[1:]):
        for F_ in([f(u,x0,r),f(u,x1,r),f(v,x1,r),f(v,x0,r)],[f(u,x1,r),f(u,x1,r-.045),f(v,x1,r-.045),f(v,x1,r)],[f(u,x1,r-.045),f(u,x0,r-.045),f(v,x0,r-.045),f(v,x1,r-.045)]):b.face(F_ if s<0 else F_[::-1],m,None,True)
def wheels(o,A,x,r,w,style='steel',cols=('alloy','alloyd'),rim=None,ax=None):
    o.ax=o.ax or [(a,r) for a in A]
    for i,a in enumerate(A):
        for sg in(1,-1):wheel(o,sg*x,a,r,w,sg,i if ax is None else ax,style,rim,cols)
def midwheel(o,s,r,w,style='steel',cols=('alloy','alloyd'),rim=None):
    for sg in(1,-1):wheel(o,sg*w/2,s,r,w/2+.004,sg,0,style,rim,cols)
def flatplate(o,sg,y,z,num,kind='y',x=0,w=.44,h=.14):
    """plate at a fixed place, sg -1 front"""
    class K:pass
    k=o.k0;q=k.pt
    try:k.pt=lambda *a,**kw:np.array((0,y,z,0,sg,0,0,0));plate(o,sg<0,z,kind,num,y=y)
    finally:k.pt=q
def emblem(o,sg,s,z,R_,m='stripe'):
    """round university seal in outline: rings, star, spokes, four characters"""
    b=o.b;f=VE.on(o.k0,sg,s,z,.0045)
    if not o.hi:b.face([f(R_*math.cos(math.pi*i/4),R_*math.sin(math.pi*i/4)) for i in range(8)],m);return
    def ring(a,c,n):
        for i in range(n):p,q=2*math.pi*i/n,2*math.pi*(i+1)/n;b.face([f(a*math.cos(p),a*math.sin(p)),f(c*math.cos(p),c*math.sin(p)),f(c*math.cos(q),c*math.sin(q)),f(a*math.cos(q),a*math.sin(q))],m)
    ring(R_*.94,R_,32);ring(R_*.58,R_*.62,28);ring(R_*.35,R_*.39,20);b.fill([f(R_*(.25 if i%2==0 else .10)*math.sin(math.pi*i/5),R_*(.25 if i%2==0 else .10)*math.cos(math.pi*i/5)) for i in range(10)][::-1],m)
    for i,c in enumerate('清華大學'):
        a=math.radians(148-38.7*i);q=a-math.pi/2;ca,sa=math.cos(q),math.sin(q);text(b,c,lambda u,v,a=a,ca=ca,sa=sa:f(R_*.68*math.cos(a)+u*ca-v*sa,R_*.68*math.sin(a)+u*sa+v*ca),R_*.26,m,VE.SONG,res=1)
    for i in range(11):
        a=math.pi*(1.12+.76*i/10);d,e=(math.cos(a),math.sin(a)),(-math.sin(a),math.cos(a));g=lambda r,w:f(R_*(d[0]*r+e[0]*w),R_*(d[1]*r+e[1]*w));b.face([g(.70,-.022),g(.86,-.022),g(.86,.022),g(.70,.022)],m)
def curtain(o,sg,s0,s1,z0,z1,x,m='curtain'):
    if not o.hi:return
    n=6;P=[(sg*(x-(.022 if i%2 else 0)),s0+(s1-s0)*i/n) for i in range(n+1)]
    for (a,s),(c,q) in zip(P,P[1:]):F=[(a,s,z0),(c,q,z0),(c,q,z1),(a,s,z1)];o.b.face(F,m,None,True);o.b.face(F[::-1],m,None,True)
def boxlev(L,W,F,Z,nf=3.6,nr=5,back=(.08,.01,0,0,0,.02,.06,.14)):
    """levels of a flat-sided body: W, F, Z per level; Z a number or a table"""
    return [(w,f,L-g,nf,nr,z if isinstance(z,list) else [(0,z),(L,z)],.01) for w,f,z,g in zip(W,F,Z,back)]
def toprows(C,crown,S=(.0,.04,.14,.35,.65,.86,.96,1.)):
    """a low roof over the top level"""
    W,F,R_=C['lev'][-1][:3];zt=C['lev'][-1][5];out=[]
    for u in S:
        s=F+(R_-F)*u;z=float(np.interp(s,*np.array(zt).T));k=min(1,5*min(u,1-u));out.append((s,.92,s,z+crown*.6*k+.003,s,z+crown*k+.006,.05,0))
    return out
# --- purple shuttle bus of the campus, after the photographs in ref/people (web_bus22_a, web_bus16_side)
def campus_bus(lod):
    L=6.96;A=(1.45,5.65);r=.385
    C=dict(L=L,Sf=1.08,Sr=6.45,paint='purple',tyre=(r,.22),ax=A,arch=.462,n={2:(40,13,6),1:(14,7,4),0:(5,3,2)},knots=(1.95,3.2,5.2),lev=boxlev(L,(1.05,1.085,1.09,1.09,1.088,1.07,1.025,.945),(.12,.015,0,.03,.085,.31,.56,.72),(.37,.50,.74,1.02,1.25,1.90,2.44,2.605),3.4,5,(.08,.01,0,0,.01,.04,.10,.20)))
    C['rows']=toprows(C,.075);o=body('bus_campus',L,C,lod,'bus');c=o.cut;b=o.b;hi=o.hi
    c('side',quad(1.0,9,-1,.92),'violet',tag='b');c('wf',quad(-1.75,1.75,-1,.92),'gold');c('side',[(.4,-1),(1.95,-1),(2.62,.92),(.4,.92)],'gold',tag='b')
    c('side',[(4.90,-1),(9,-1),(9,.92),(5.33,.92)],'lavender',tag='b')
    if lod:c('side',[(1.40,.92),(2.40,.92),(2.40,1.44),(1.86,1.44)],'goldlight',tag='b');c('side',quad(2.40,2.62,.92,1.44),'gold',tag='b');c('side',quad(5.36,9,.92,1.52),'violet',tag='b');c('side',quad(6.0,9,1.52,3),'violet',tag='b')
    c('wr',quad(-1.6,1.6,-1,.92),'lavender');c('wr',quad(-1.1,1.1,.92,3),'violet')
    # glass
    for x in(1,-1):
        if lod:c('side',[(6.62,1.54),(.70,1.54),(.84,2.02),(1.06,2.36),(1.26,2.46),(6.52,2.46)],'gloss',x=x,tag='b')
        if lod==0:c('side',[(6.5,1.56),(.9,1.56),(1.2,2.42),(6.5,2.42)],'oglass',x=x,tag='b');continue
        G=[[(2.30,1.58),(.92,1.58),(1.03,2.00),(1.18,2.30),(1.32,2.42),(2.30,2.42)],quad(3.24,3.62,1.58,2.42),quad(3.69,4.92,1.58,2.42),quad(4.99,6.10,1.58,2.42),[(6.17,1.58),(6.54,1.58),(6.48,2.42),(6.17,2.42)]]
        for q in G:win(o,'side',q,x,ring=0,r=.03)
        win(o,'side',[(1.36,1.46),(.80,1.46),(.74,1.13),(.98,1.13)],x,ring=.03,r=.03)
        if x<0:c('side',rnd(quad(2.40,3.16,.40,2.50),.03,2) if hi else quad(2.40,3.16,.40,2.50),'gloss',x=x,tag='b');[win(o,'side',q,x,ring=0,r=.02) for q in(quad(2.47,2.755,.62,2.42),quad(2.805,3.09,.62,2.42))]
        else:win(o,'side',quad(2.40,3.16,1.58,2.42),x,ring=0,r=.03)
    fr=[(-1.10,1.12),(1.10,1.12),(1.02,2.51),(-1.02,2.51)];c('wf',rnd(fr,.12,4) if hi else fr,'gloss');win(o,'wf',[(-1.04,1.24),(1.04,1.24),(.97,2.41),(-.97,2.41)],ring=0,r=.08);win(o,'wr',quad(-.87,.87,1.57,2.33),ring=.04,r=.08)
    # face
    if lod:
        f=Face(o,{});f.head([(.60,.715),(1.18,.715),(1.24,.80),(1.22,.93),(.52,.93)],drl=[([(.56,.905),(1.18,.905)],.016)],proj=[(.77,.805,.058),(.96,.805,.058)],amber=[([(1.10,.74),(1.17,.80)],.03)])
        f.grille([(-.47,.715),(.47,.715),(.535,.925),(-.535,.925)],.05,'h',6,'chrome',.014,('chrome',.010));f.grille([(-.36,.415),(.36,.415),(.44,.575),(-.44,.575)],.05,'h',3,'trim',.014,nr=.03);f.pair([(.60,.45),(.90,.45),(.93,.56),(.62,.55)],.05,'h',1,'trim',.012,nr=.02)
        f.tail([(.80,.64),(1.03,.64),(1.03,.94),(.80,.94)],led=[([(.83,.86),(1.0,.86)],.04),([(.83,.91),(1.0,.91)],.02)],white=[[(.815,.655),(1.015,.655),(1.015,.715),(.815,.715)]],amber=[[(.815,.735),(1.015,.735),(1.015,.795),(.815,.795)]])
        for x in(1,-1):
            c('side',quad(1.64,2.02,1.02,1.32),'gold',x=x,tag='b');a=4.72 if x<0 else 3.70;emblem(o,x,a,1.205,.235);q=4.45 if x<0 else 3.97
            if hi:text(b,'清华大学',VE.on(o.k0,x,q,1.205,.004),.42,'stripe',VE.FONT,'LEFT',.90);text(b,'TSINGHUA UNIVERSITY',VE.on(o.k0,x,q+(.02 if x>0 else -.02),1.045,.004),.105,'stripe',VE.SONG,'LEFT',.88,res=1);text(b,'纯电动',VE.on(o.k0,x,1.83,1.14,.004),.10,'stripe',res=1)
            else:
                g=VE.on(o.k0,x,4.47 if x<0 else 3.95,1.225,.006)
                for i in range(4):b.face([g(.03+i*.2,-.02),g(.18+i*.2,-.02),g(.17+i*.2,.20),g(.05+i*.2,.20)],'stripe')
    if hi:
        for x in(1,-1):
            for q in(quad(3.72,4.95,.47,.86),quad(6.16,6.48,.50,.86),quad(.60,.90,.46,.86)):o.seam('side',q+q[:1],.007,x=x)
            o.seam('side',[(.50,.925),(6.8,.925)],.007,x=x)
            for q in(4.77,2.27,6.28):c('side',rnd(quad(q-.055,q+.055,.57,.614),.008,2),'amber',x=x,tag='b')
            for q in((3.76,1.62,2.38),(5.55,1.62,2.38)):o.strip('side',[(q[0]+.5,q[1]),(q[0]+.5,q[2])],.024,.002,.004,'gloss',x,n=2)
        o.seam('side',[(2.78,.42),(2.78,2.48)],.014,x=-1);o.seam('wf',[(-1.25,.70),(1.25,.70)],.007,sym=False);o.seam('wr',[(-.74,.62),(.74,.62),(.74,1.44),(-.74,1.44),(-.74,.62)],.008)
        text(b,'核载20人',VE.on(o.k0,-1,.92,1.02,.004),.075,'gap',res=1)
        for x0,x1 in((.12,-.72),(.86,.16)):
            P=[(lambda q:tuple(q[:3]+q[3:6]*.016))(o.pt('wf',x0+(x1-x0)*t,1.16+.36*t)) for t in np.linspace(0,1,7)];pipe(b,P,.011,'trim',6);q=P[0];pipe(b,[(q[0],q[1],q[2]-.05),q],.02,'trim',8)
    zc=.39
    arches(o,A,zc,.462,.74,'gold' if 0 else 'trim',zf=.34);under(o,C,A,.462,.74,.37,zc);wheels(o,A,1.055,r,.22,'steel',('steel','alloyd'),r*.62)
    if lod:plate(o,True,.495,'y','I61O2',y=0.);plate(o,False,.80,'y','I61O2')
    # roof: air conditioner and hatch
    for s0,s1,w,z0,z1 in((3.25,5.62,.76,2.62,2.94),(1.75,2.5,.40,2.64,2.73)):
        if lod==0 and w<.5:continue
        R_=[[(x*k,s0+(s1-s0)*(.5+(s-.5)*k2),z) for x,s in rnd(quad(-w,w,0,1),.0) ] for k,k2,z in((1,1,z0),(1,1,z0+(z1-z0)*.55),(.92,.965,z1-.02),(.86,.94,z1))] if not hi else [[(x*k,(s-s0/2-s1/2)*k2+s0/2+s1/2,z) for x,s in rnd(quad(-w,w,s0,s1),.10,3)] for k,k2,z in((1,1,z0),(1,1,z0+(z1-z0)*.55),(.94,.972,z1-.03),(.86,.94,z1))]
        cvx(b,R_ if lod else [R_[0],R_[2]],'purple')
        if hi and w>.5:
            for q in(.30,.70):b.push(Matrix.Translation((0,s0+(s1-s0)*q,z1)));lathe(b,[(.27,-.01),(.27,.012),(.24,.018),(.235,.006),(0,.006)],'trim',20);b.pop();[b.box(-.24,.24,s0+(s1-s0)*q+j*.075-.007,s0+(s1-s0)*q+j*.075+.007,z1+.006,z1+.016,'trim2','b') for j in(-2,-1,0,1,2)]
            for g in(1,-1):[b.box(g*(w-.001),g*(w+.004),s0+.35+j*.30,s0+.57+j*.30,z0+.06,z0+.15,'trim') for j in range(6)]
    for sg in(1,-1):armmirror(o,sg,.02,1.47,1.13,att=((.45,-.25),(.62,.28)))
    if not hi:return o
    # inside
    lining(o,.45,6.75,.78,1.52,low='grey',up='cream');dashb(o,1.0,.72,1.24,deep=.45);H=(.52,1.62,1.22);w=dict(c=(0,-.44,.36),r=.215,tilt=50);steering(b,H,w);chair(b,*H[:1],H[1],H[2],'seatv');person(o,'busd',(H[0],H[1],H[2]),.34,cutz=-.02);b.box(.20,.98,1.98,2.01,.8,1.95,'grey')
    for i,s in enumerate((3.35,4.10,4.85,5.60)):
        for g in(1,-1):
            if g<0 and i==0:continue
            for x in(.76,.36):chair(b,g*x,s,1.20,'seatv',w=.18,back=16,hr=False,tall=.62)
    b.box(-1,1,6.05,6.60,.8,1.10,'seatv')
    for n_,x,s in(('pf1',.76,3.35),('pm1',-.76,4.10),('pf2',.36,4.10),('pm2',.76,4.85),('df1' if 0 else 'pk',-.76,5.60)):person(o,n_,(x,s,1.20),.24,lite=True,cutz=-.02)
    for x,s in((.28,2.3),(-.28,3.3),(.28,4.6),(-.28,4.6)):b.tube((x,s,.8),(x,s,2.55),.015,'brushy',6)
    for x in(.45,-.45):b.tube((x,2.2,2.36),(x,6.2,2.36),.014,'brushy',5)
    for g in(1,-1):
        for a,e in((3.70,3.84),(4.76,4.90),(5.94,6.08))+(((3.26,3.36),) if 1 else ()):curtain(o,g,a,e,1.56,2.44,.985)
    return o
reg('bus_campus',campus_bus,5,'bus')
# --- touring coach, silver and white with a violet sweep
def coach(lod):
    L=10.9;A=(2.35,8.35);r=.50
    C=dict(L=L,Sf=1.1,Sr=10.3,paint='white',tyre=(r,.29),ax=A,arch=.60,n={2:(40,13,6),1:(14,7,4),0:(5,3,2)},knots=(1.7,3.0,7.7,9.0),lev=boxlev(L,(1.17,1.23,1.25,1.25,1.25,1.23,1.19,1.10),(.16,.03,0,.02,.06,.22,.46,.66),(.34,.50,.80,1.15,1.60,2.40,3.05,3.26),3.4,5.5,(.10,.02,0,0,.01,.05,.12,.26)))
    C['rows']=toprows(C,.09);o=body('coach',L,C,lod,'bus');c=o.cut;b=o.b;hi=o.hi
    c('side',quad(-1,12,-1,.62),'silver',tag='b');c('side',[(5.2,.3),(12,.3),(12,1.62),(9.4,1.62),(7.2,1.05)],'violet',tag='b')
    if lod:c('side',[(4.3,.3),(5.15,.3),(7.15,1.12),(9.3,1.72),(9.1,1.72),(6.9,1.20)],'gold',tag='b');c('side',[(9.0,1.62),(9.9,1.62),(11.2,3.4),(10.2,3.4)],'violet',tag='b')
    c('wr',quad(-1.7,1.7,.30,1.62),'violet')
    for x in(1,-1):
        T=[(1.02,1.62),(9.75,1.62),(9.95,3.0),(1.40,3.0),(1.18,2.45)];c('side',T,'gloss' if lod else 'oglass',x=x,tag='b')
        if lod==0:continue
        for q in([(2.20,1.70),(1.16,1.70),(1.30,2.42),(1.50,2.92),(2.20,2.92)],*(quad(2.28+i*1.28,3.50+i*1.28,1.70,2.92) for i in range(5)),[(8.68,1.70),(9.64,1.70),(9.82,2.92),(8.68,2.92)]):win(o,'side',q,x,ring=0,r=.04)
        if x<0:q=quad(1.06,1.92,.52,2.96);c('side',rnd(q,.05,2) if hi else q,'gloss',x=x,tag='b');win(o,'side',[(1.18,.95),(1.84,.95),(1.84,2.88),(1.46,2.88),(1.18,2.0)],x,ring=0,r=.04)
    q=[(-1.18,1.32),(1.18,1.32),(1.12,3.02),(-1.12,3.02)];c('wf',rnd(q,.14,4) if hi else q,'gloss');win(o,'wf',[(-1.12,1.44),(1.12,1.44),(1.06,2.72),(-1.06,2.72)],ring=0,r=.09);win(o,'wr',quad(-1.0,1.0,2.10,2.95),ring=.05,r=.10,g='oglass')
    if lod:
        f=Face(o,{});f.head([(.62,.74),(1.20,.76),(1.36,.86),(1.34,1.02),(1.05,.98),(.66,.93)],drl=[([(.68,.905),(1.05,.950),(1.32,.995)],.018)],proj=[(.80,.835,.056),(1.00,.850,.056)],amber=[([(1.22,.80),(1.32,.87)],.03)])
        f.grille([(-.56,.72),(.56,.72),(.60,.92),(-.60,.92)],.05,'h',4,'chrome',.02,('chrome',.012));f.grille([(-.60,.42),(.60,.42),(.66,.58),(-.66,.58)],.05,'h',3,'trim',.016,nr=.03);f.pair([(.78,.42),(1.12,.44),(1.14,.56),(.80,.55)],.04,'h',1,'trim',.014,nr=.02)
        f.tail([(.92,.80),(1.18,.80),(1.18,1.42),(.92,1.42)],led=[([(.96,1.28),(1.14,1.28)],.09),([(.96,1.14),(1.14,1.14)],.05)],white=[[(.94,.83),(1.16,.83),(1.16,.93),(.94,.93)]],amber=[[(.94,.97),(1.16,.97),(1.16,1.07),(.94,1.07)]])
    if hi:
        for x in(1,-1):
            for i,(a,e) in enumerate(((3.2,4.35),(4.45,5.60),(5.70,6.85),(6.95,7.60),(9.2,10.4))):q=quad(a,e,.42,1.40);o.seam('side',q+q[:1],.008,x=x);c('side',rnd(quad((a+e)/2-.07,(a+e)/2+.07,.60,.65),.01,2),'gap',x=x,tag='b')
            o.seam('side',quad(1.05,1.72,.46,1.40)+[(1.05,.46)],.008,x=x) if x>0 else None
            for s in(1.5,3.9,6.3,9.8):c('side',rnd(quad(s-.06,s+.06,.485,.53),.01,2),'amber',x=x,tag='b')
        o.seam('wr',[(-.86,.62),(.86,.62),(.86,1.85),(-.86,1.85),(-.86,.62)],.009);[o.strip('wr',[(-.62,z),(.62,z)],.03,.004,.008,'trim',n=2) for z in np.linspace(.78,1.12,5)];o.seam('wf',[(-1.4,1.20),(1.4,1.20)],.008)
        for x0,x1 in((-.06,-.96),(.92,.06)):
            P=[(lambda q:tuple(q[:3]+q[3:6]*.018))(o.pt('wf',x0+(x1-x0)*t,1.37+.40*t)) for t in np.linspace(0,1,7)];pipe(b,P,.013,'trim',6);b.ball(.03,*P[0],'trim',8)
        text(b,'旅游客车',VE.on(o.k0,1,9.75,.92,.004),.20,'stripe',res=1);text(b,'旅游客车',VE.on(o.k0,-1,9.75,.92,.004),.20,'stripe',res=1)
    zc=.505
    arches(o,A,zc,.60,.80,'trim',zf=.34);under(o,C,A,.60,.80,.36,zc);wheels(o,A,1.215,r,.30,'steel',('steel','alloyd'),r*.58)
    if lod:plate(o,True,.62,'y','O26IO',y=-.004);plate(o,False,.98,'y','O26IO')
    cvx(b,[[(x*k,(s-5.2)*k+5.2,z) for x,s in (rnd(quad(-.86,.86,3.9,6.5),.18,3) if hi else quad(-.86,.86,3.9,6.5))] for k,z in(((1,3.30),(1,3.44),(.95,3.51),(.88,3.53)) if lod else((1,3.30),(.95,3.52)))],'white')
    for sg in(1,-1):armmirror(o,sg,-.06,2.05,1.27,.21,.095,att=((.62,.45),(.75,.62)))
    if not hi:return o
    lining(o,.4,10.2,1.10,1.64,low='grey',up='cream',n=(26,6,5));dashb(o,1.12,.86,1.55,deep=.5);H=(.60,1.72,1.40);steering(b,H,dict(c=(0,-.44,.36),r=.23,tilt=50));chair(b,*H,'seatg');person(o,'busd',H,.34,cutz=-.02);b.box(-1.1,1.1,9.98,10.0,1.1,3.2,'grey')
    for i in range(8):
        for g in(1,-1):
            for x in(.92,.48):s=3.0+i*.86;Q=rx(-18);pad(b,A3(g*x,s+.12,1.55)+Q@A3(0,.03,.36),(.205,.06,.42),'seatv' if (i+(x>.6))%5 else 'seat',Q,n=0);pad(b,(g*x,s-.14,1.50),(.205,.24,.07),'seatv',n=0)
            if i%2:curtain(o,g,2.28+i*.86*.9,2.42+i*.86*.9,1.70,2.92,1.14)
    for n_,x,s in(('pf2',.92,3.86),('pm1',-.92,3.0),('pf1',-.92,5.58),('pm2',.92,6.44)):person(o,n_,(x,s,1.58),.24,lite=True,cutz=-.02)
    return o
reg('coach',coach,.6,'bus')
# --- light box truck
def truck(lod):
    L=5.95;A=(1.06,4.42);r=.375;Lc=1.86
    C=dict(L=Lc,Sf=.62,Sr=1.62,paint='sky',tyre=(r,.21),ax=A[:1],arch=.455,n={2:(34,13,6),1:(12,6,4),0:(4,3,2)},lev=boxlev(Lc,(.90,.945,.955,.955,.950,.925,.885,.82),(.10,.02,0,.015,.05,.19,.36,.48),(.50,.60,.80,1.02,1.22,1.65,2.02,2.14),3.2,9,(0,)*8))
    C['rows']=toprows(C,.07);o=body('truck_box',L,C,lod);c=o.cut;b=o.b;hi=o.hi
    c('side',quad(-1,3,-1,.70),'trim',tag='b');c('wf',quad(-1.5,1.5,-1,.70),'trim')
    for x in(1,-1):win(o,'side',[(.50,1.22),(1.40,1.22),(1.40,1.94),(.78,1.94),(.58,1.62)],x,ring=.03,r=.05)
    q=[(-.96,1.12),(.96,1.12),(.90,2.03),(-.90,2.03)];c('wf',rnd(q,.10,4) if hi else q,'gloss');win(o,'wf',[(-.90,1.20),(.90,1.20),(.85,1.96),(-.85,1.96)],ring=0,r=.07)
    if lod:
        f=Face(o,{});f.head([(.52,.74),(.88,.74),(1.06,.80),(1.08,.94),(.90,.95),(.56,.90)],drl=[([(.56,.775),(.86,.775)],.014)],proj=[(.68,.845,.045),(.86,.850,.045)],amber=[([(1.00,.80),(1.04,.92)],.03)])
        f.grille([(-.46,.76),(.46,.76),(.50,.94),(-.50,.94)],.04,'h',3,'chrome',.018,('gloss',.012));f.grille([(-.50,.50),(.50,.50),(.54,.60),(-.54,.60)],.04,'h',2,'trim2',.014);f.pair([(.66,.54),(.80,.54),(.80,.62),(.66,.62)],.04,None,nr=.02)
    if hi:
        for x in(1,-1):
            o.seam('side',[(.42,.74),(.42,1.20),(.52,1.60),(.74,2.0),(1.46,2.0),(1.46,.74)],.008,x=x);o.sink('side',rnd(quad(1.24,1.38,1.06,1.12),.02,2),.016,'gap',x=x);o.strip('side',[(1.22,1.10),(1.40,1.10)],.022,.002,.022,'trim',x,n=3);c('side',rnd(quad(.20,.32,.96,1.0),.01,2),'amber',x=x,tag='b')
        for x0,x1 in((-.04,-.74),(.72,.02)):
            P=[(lambda q:tuple(q[:3]+q[3:6]*.016))(o.pt('wf',x0+(x1-x0)*t,1.15+.28*t)) for t in np.linspace(0,1,6)];pipe(b,P,.010,'trim',5);b.ball(.02,*P[0],'trim',7)
        rbox(b,-.80,.80,.55,1.55,2.19,2.21,'sky',.01)     # low spoiler foot
        cvx(b,[[(x*k,s,z) for x,s in rnd(quad(-.80,.80,s0,1.62),.05,2)] for k,s0,z in((1,.62,2.19),(1,.78,2.32),(.97,1.02,2.50),(.93,1.10,2.52))],'sky')
    arches(o,A[:1],.38,.455,.62,'trim',zf=.45);under(o,C,A[:1],.455,.62,.5,.38)
    # frame and load box
    W=1.03;z0,z1,s0,s1=.98,2.92,1.95,5.92
    for g in(1,-1):bx(o,g*.34,g*.42,1.5,5.85,.62,.80,'under') if lod else None
    if lod==0:b.box(-W,W,s0,s1,z0,z1,'white');b.box(-.6,.6,1.7,5.8,.55,z0,'under','tb')
    else:
        b.box(-W+.012,W-.012,s0+.012,s1-.012,z0+.01,z1-.01,'white')
        for x in(-W,W-.05):
            for z in(z0,z1-.05):b.box(x,x+.05,s0,s1,z,z+.05,'alu')
        for s in(s0,s1-.05):
            for x in(-W,W-.05):b.box(x-.002,x+.052,s,s+.05,z0,z1,'alu')
            for z in(z0,z1-.05):b.box(-W,W,s,s+.05,z,z+.052,'alu')
        b.box(-W+.02,W-.02,s0+.03,s1-.04,z0-.09,z0,'trim2')
    if lod<2:[b.face([(g*(W+.004),s,z) for s,z in quad(3.02,4.98,1.73,2.29)][::1 if g>0 else -1],'sky') for g in(1,-1)]
    if hi:
        for g in(1,-1):   # corrugated sides
            n=22;S=np.linspace(s0+.06,s1-.06,n*2+1)
            for i in range(n*2):
                if i%2==0:a,e=S[i],S[i]+.045;x=g*(W-.012);y=g*(W+.0);F=[[(x,a,z0+.05),(y,a+.012,z0+.05),(y,a+.012,z1-.05),(x,a,z1-.05)],[(y,a+.012,z0+.05),(y,e-.012,z0+.05),(y,e-.012,z1-.05),(y,a+.012,z1-.05)],[(y,e-.012,z0+.05),(x,e,z0+.05),(x,e,z1-.05),(y,e-.012,z1-.05)]];[b.face(q if g>0 else q[::-1],'white',None,True) for q in F]
            f=lambda u,v,g=g:(g*(W+.0035),4.0+g*u,1.95+v);b.face([f(-.98,-.22),f(.98,-.22),f(.98,.34),f(-.98,.34)],'sky');text(b,'同城货运',lambda u,v,f=f:(lambda q:(q[0]+g*.002,q[1],q[2]))(f(u,v-.10)),.40,'stripe')
            for s in(2.5,3.5,5.4):b.box(g*(W-.02),g*(W+.004),s-.05,s+.05,z0-.055,z0-.015,'amber')
            for z in(.52,.70):b.box(g*.90,g*.94,2.45,3.80,z,z+.055,'alu')
            for s in(2.6,3.6):b.box(g*.82,g*.90,s,s+.04,.50,.95,'trim2')
            fender(o,A[1],.44,g*.60,g*1.0,'trim',.40,.25,math.pi-.25);b.box(g*.62,g*.99,4.92,4.93,.30,.86,'rubber')
        rbox(b,.46,.88,2.0,2.42,.52,.86,'alu',.06);rbox(b,-.88,-.50,1.98,2.36,.54,.84,'trim2',.02)
        y=s1+.001
        for x in(-.98,.01):q=quad(x,x+.97,z0+.07,z1-.07);b.xz([(a,c_) for a,c_ in q],y,y+.012,'white')
        for x in(-.62,-.22,.22,.62):b.tube((x,y+.03,z0+.02),(x,y+.03,z1-.03),.013,'steel',6);[b.box(x-.035,x+.035,y+.012,y+.045,z,z+.05,'steel') for z in(z0+.10,1.55,z1-.16)];b.box(x-.10 if x<0 else x,x if x<0 else x+.10,y+.04,y+.052,1.50,1.53,'steel')
        for g in(1,-1):[b.box(g*.98,g*1.02,y,y+.02,z,z+.07,'steel') for z in(1.2,1.7,2.2,2.7)]
    if lod:
        for g in(1,-1):
            b.box(g*.62,g*.98,5.86,5.92,.72,.86,'trim');b.box(g*.64,g*.78,5.92,5.93,.74,.84,'tail');b.box(g*.79,g*.87,5.92,5.93,.74,.84,'amber');b.box(g*.88,g*.96,5.92,5.93,.74,.84,'tailw')
        b.box(-.95,.95,5.84,5.90,.42,.52,'trim2');flatplate(o,1,5.90,.79,'I2O7I','y');plate(o,True,.62,'y','I2O7I')
        if hi:[b.box(-.93+i*.31,-.93+i*.31+.155,5.90,5.902,.43,.51,'reflr' if i%2 else 'reflw') for i in range(6)]
    wheels(o,A[:1],.94,r,.21,'steel',('steel','alloyd'),r*.60,0);wheels(o,A[1:],.99,r,.40,'steel',('steel','alloyd'),r*.60,1);o.ax=[(a,r) for a in A]
    for sg in(1,-1):armmirror(o,sg,.12,1.60,1.06,.16,.08,att=((.36,-.16),(.52,.24)))
    if hi:lining(o,.35,1.80,.86,1.20,low='door',up='head',n=(16,6,5));dashb(o,.88,.66,1.27,deep=.42);H=(.46,1.32,1.18);chair(b,*H,'seatg');chair(b,-.46,1.32,1.18,'seatg');steering(b,H,dict(c=(0,-.44,.36),r=.205,tilt=45));person(o,'worker' if 0 else 'dm1',H,.34,cutz=-.02,sc=.95)
    return o
reg('truck_box',truck,2)
# --- express three-wheelers: a small cab on one front wheel, a parcel box behind
def bargrip(o,H,r=.24,tilt=70,m='trim',sc=1.):
    """handlebar where the courier's hands are; H = hip point"""
    W=dict(c=(0,-.44,.36),r=r,tilt=tilt);q=[]
    for s in(1,-1):
        t=math.radians(tilt);u=A3(0,-math.sin(t),math.cos(t));k=math.radians(18);q.append(A3(*H)+sc*(A3(*W['c'])+r*(A3(s,0,0)*math.cos(k)+u*math.sin(k))))
    c=(q[0]+q[1])/2;b=o.b
    for g in q:d=A3(g[0]-c[0],0,0)/abs(g[0]-c[0]);b.tube(tuple(g-d*.07),tuple(g+d*.07),.018,'rubber',7);b.tube(tuple(g-d*.07),tuple(c+A3(0,-.05,.0)+d*.04),.012,m,6)
    b.tube(tuple(c+A3(0,-.05,0)),tuple(c+A3(0,-.14,-.42)),.024,m,7);rbox(b,c[0]-.10,c[0]+.10,c[1]-.14,c[1]-.06,c[2]-.05,c[2]+.05,'gloss',.02);b.face([(c[0]+.07,c[1]-.0595,c[2]-.03),(c[0]-.07,c[1]-.0595,c[2]-.03),(c[0]-.07,c[1]-.0595,c[2]+.03),(c[0]+.07,c[1]-.0595,c[2]+.03)][::-1],'screenl')
def trike(name,open_,col,low,boxc,word,num):
    def fn(lod):
        L=3.02;Lc=1.34;Wb=.53;s0,s1,z0,z1=1.30,2.98,.50,1.66;rf,rr=.235,.235;af,ar=.40,2.36
        C=dict(L=Lc,Sf=.58,Sr=1.22,paint=col,ax=(af,),tyre=(rf,.11),n={2:(30,11,7),1:(11,6,4),0:(4,3,2)},lev=[(w,f,Lc-g,nf,9,zt,.01) for w,f,g,nf,zt in((.36,.12,.0,2.2,[(0,.46),(.6,.40),(.9,.30),(1.4,.30)]),(.455,.035,0,2.1,[(0,.56),(.7,.50),(1.4,.44)]),(.50,.0,0,2.1,[(0,.76),(1.4,.72)]),(.505,.055,0,2.1,[(0,.94),(1.4,.92)]),(.495,.17,0,2.2,[(0,1.26),(1.4,1.26)]),(.475,.27,0,2.3,[(0,1.54),(1.4,1.54)]),(.43,.345,0,2.3,[(0,1.635),(1.4,1.655)]))])
        C['rows']=toprows(C,.045,(0,.05,.2,.5,.8,.95,1));o=body(name,L,C,lod);c=o.cut;b=o.b;hi=o.hi
        c('side',quad(-1,3,-1,.58),low,tag='b');c('wf',quad(-1,1,-1,.60),low)
        for x in(1,-1):
            if open_:win(o,'side',[(.60,.50),(1.20,.50),(1.20,1.50),(.62,1.50),(.52,1.30),(.50,.92)],x,ring=.018,r=.05,open_=True,frame='trim')
            else:win(o,'side',[(.50,.98),(1.17,.98),(1.17,1.49),(.62,1.49)],x,ring=.02,r=.05,frame='gloss')
        q=[(-.50,.91),(.50,.91),(.46,1.55),(-.46,1.55)];c('wf',rnd(q,.09,4) if hi else q,'gloss');win(o,'wf',[(-.455,.95),(.455,.95),(.42,1.51),(-.42,1.51)],ring=0,r=.07)
        if lod:
            f=Face(o,{});f.head([(.26,.66),(.42,.68),(.50,.76),(.46,.83),(.27,.80)],drl=[([(.28,.785),(.45,.812)],.012)],proj=[(.345,.735,.040)],amber=[([(.455,.72),(.475,.79)],.022)]);f.cut('wf',rnd(quad(-.20,.20,.68,.76),.03,2) if hi else quad(-.2,.2,.68,.76),'gloss');f.cut('wf',quad(-.42,.42,.60,.612),'trim')
        if hi:
            for x in(1,-1):
                if not open_:o.seam('side',[(.44,.52),(.46,.95),(.60,1.53),(1.21,1.53),(1.21,.42),(.62,.42),(.44,.52)],.008,x=x);o.sink('side',rnd(quad(1.05,1.17,.84,.90),.02,2),.014,'gap',x=x);o.strip('side',[(1.04,.88),(1.18,.88)],.02,.002,.018,'trim',x,n=2)
                o.strip('side',[(.30,.60),(1.32,.60)],.022,.002,.008,'trim',x,n=8)
            P=[(lambda q:tuple(q[:3]+q[3:6]*.014))(o.pt('wf',.02-.36*t,.97+.30*t)) for t in np.linspace(0,1,5)];pipe(b,P,.008,'trim',5);b.ball(.016,*P[0],'trim',6)
        for sg in(1,-1):armmirror(o,sg,.44,1.20,.66,.085,.055,att=((.10,-.22),(.13,-.12)))
        under(o,C,(),.2,.2,.4,.3);midwheel(o,af,rf,.115,'steel',('steel','alloyd'),rf*.60);o.ax=[(af,rf),(ar,rr)]
        if hi:
            fender(o,af,.272,-.075,.075,'trim',rf,.40,math.pi-.70);[b.tube((g*.075,af,rf),(g*.075,af+.10,.62),.016,'steel',6) for g in(1,-1)]
            for g in(1,-1):b.push(xf(g,g*.058,af,rf));lathe(b,[(.02,0),(.02,.03),(0,.03)],'steel',8);b.pop()
        # parcel box
        if lod==0:b.box(-Wb,Wb,s0,s1,z0,z1,boxc);b.box(-.5,.5,1.2,2.9,.3,z0,'under','tb')
        elif lod==1:
            b.box(-Wb,Wb,s0,s1,z0,z1,boxc)
            for g in(1,-1):[b.face([(g*(Wb+.004),s,z) for s,z in quad(*q)][::1 if g>0 else -1],low) for q in((1.44,2.84,1.34,1.40),(1.84,2.10,1.00,1.24),(2.18,2.44,1.00,1.24))]
            b.box(-.42,.42,1.2,2.94,.30,z0,'under','t');[b.box(g*(Wb-.03),g*(Wb+.006),s,s+.04,z0,z1,'trim' if 0 else low) for g in(1,-1) for s in(s0,s1-.04)]
        else:
            rbox(b,-Wb,Wb,s0,s1,z0,z1,boxc,.05,.03,3);b.box(-.40,.40,1.25,2.90,.30,z0+.02,'under','t');b.box(-Wb-.004,Wb+.004,s0+.05,s1-.03,z0-.03,z0+.045,low)
            for g in(1,-1):
                f=lambda u,v,g=g:(g*(Wb+.003),2.14+g*u,1.10+v);b.face([f(-.70,.30),f(-.70,.24),f(.70,.24),f(.70,.30)],low);text(b,word,lambda u,v,f=f:f(u,v-.10),.30,low);text(b,'校园服务  当日送达',lambda u,v,f=f:f(u,v-.26),.075,low,res=1)
                for q in(quad(s0+.09,s1-.09,z0+.09,z1-.09),):[pipe(b,[(g*(Wb-.001),*p),(g*(Wb-.001),*r)],.005,'trim',4) for p,r in zip(q,q[1:]+q[:1])]
                b.box(g*.47,g*.475,ar+.29,ar+.30,.10,.48,'rubber')
            y=s1+.001;[b.box(x0,x1,y-.012,y+.010,z0+.07,z1-.06,boxc) for x0,x1 in((-.485,-.004),(.004,.485))];[b.tube((x,y+.022,z0+.04),(x,y+.022,z1-.04),.010,'steel',6) for x in(-.07,.07)]
            for x in(-.07,.07):b.box(x-.03,x+.03,y+.012,y+.034,1.02,1.06,'steel')
            for g in(1,-1):[b.box(g*.47,g*.51,y+.008,y+.02,z,z+.05,'steel') for z in(.70,1.10,1.48)]
            text(b,word,lambda u,v:(-u,y+.0125,1.34+v),.17,low,res=1);b.box(-.5,.5,s1-.02,s1+.03,.385,.445,'trim2')
        if lod:
            for g in(1,-1):b.box(g*.33,g*.49,s1-.01,s1+.022,z0-.055,z0+.015,'tail');b.box(g*.27,g*.325,s1-.01,s1+.022,z0-.055,z0+.015,'amber')
        wheels(o,(ar,),Wb-.02,rr,.13,'steel',('steel','alloyd'),rr*.62,1);o.ax=[(af,rf),(ar,rr)]
        if lod:
            for g in(1,-1):fender(o,ar,.275,g*.36,g*(Wb+.006),'trim',rr,.62,math.pi-.62)
        H=(0,1.05,.61)
        if hi:
            lining(o,.10,1.32,.45,.92,low='trim2',up='head',n=(14,6,5),fs=.62);b.face([(-.47,1.32,.38),(.47,1.32,.38),(.47,1.32,1.64),(-.47,1.32,1.64)][::-1] if 0 else [(-.47,1.325,.38),(.47,1.325,.38),(.47,1.325,1.64),(-.47,1.325,1.64)],'trim2')
            rbox(b,-.30,.30,.86,1.28,.40,.53,'trim2',.03);pad(b,(0,1.04,.565),(.28,.22,.055),'seat');pad(b,(0,1.27,.86),(.25,.035,.17),'seat');dashb(o,.44,.40,.90,'trim2',.28,.4);bargrip(o,H,sc=.89);person(o,'courier',H,.5,sc=.89,cutz=-.21)
            rbox(b,-.42,-.22,.70,.90,.38,.60,'card',.01,.004,1)
        elif open_ and lod:person(o,'courier',H,.5,sc=.89,n=260)
        return o
    return fn
reg('trike_blue',trike('trike_blue',False,'tblue','trim','white','快递','I04'),8)
reg('trike_green',trike('trike_green',True,'green','trim','green' if 0 else 'cream','快递','O17'),6)
# --- electric carts with open sides
def cart(name,L,rows,A,col,band,who,roofc='white',word='校园观光车',beacon=False,seatm='seatb'):
    def fn(lod):
        r=.275;W=.72;sR=L-.02;fl=.42
        zt=lambda a,m,c:[(0,a),(.70,m),(.92,c),(L,c)]
        C=dict(L=L,Sf=.60,Sr=L-.35,paint=col,tyre=(r,.17),ax=A,arch=.325,hz=.07,ns=110,n={2:(44,11,5),1:(13,6,3),0:(7,2,2)},knots=(.70,.78,.86,.94),knots1=(.70,.92),
          lev=[(.61,.09,L-.07,2.9,5,zt(.29,.28,.24),.01),(.69,.02,L-.01,2.7,5,zt(.38,.37,.30),.01),(W,.0,L,2.6,5,zt(.56,.56,.34),.01),(W,.03,L,2.5,5,zt(.72,.76,.375),.01),(.705,.09,L-.01,2.4,5,zt(.84,.92,.40),.01),(.68,.14,L-.03,2.4,5,zt(.89,.985,fl),.01)])
        zz=lambda s:float(lin(C['lev'][-1][5],np.array([s]),.07)[0][0]);C['rows']=[(s,.93,s,zz(s)+.012,s,zz(s)+k,.04,0) for s,k in((.14,.016),(.22,.035),(.42,.045),(.66,.04),(.72,.03),(.78,.02),(.84,.018),(.90,.016),(.96,.014),(1.05,.014),(L-.3,.014),(L-.03,.013))]
        o=body(name,L,C,lod);c=o.cut;b=o.b;hi=o.hi
        c('side',quad(-1,9,-1,.355),'trim2',tag='b');c('wf',quad(-1.2,1.2,-1,.40),'trim2');c('top',quad(-2,2,.90,9),'trim',tag='t')
        c('side',[(.0,.60),(.95,.62),(.95,.72),(.0,.70)],band,tag='b')
        if lod:
            f=Face(o,{});f.head([(.34,.60),(.56,.61),(.66,.67),(.62,.76),(.36,.73)],drl=[([(.37,.715),(.60,.742)],.012)],proj=[(.45,.668,.040),(.555,.676,.030)],amber=[([(.615,.66),(.625,.73)],.02)]);f.grille([(-.24,.44),(.24,.44),(.26,.52),(-.26,.52)],.03,'h',2,'trim',.014,nr=.02);f.cut('wf',quad(-.20,.20,.655,.70),band)
        if hi:o.seam('scr',[(-.92,.18),(.92,.18)],.007);o.seam('wf',[(-1.0,.43),(1.0,.43)],.006,sym=False)
        arches(o,A[:1],.285,.325,.40,'trim',zf=.24);under(o,C,A,.325,.40,.26,.285);wheels(o,A,W-.02,r,.17,'cap' if not beacon else 'five',('alloy','alloyd'),r*.62)
        for g in(1,-1):fender(o,A[1],.325,g*.50,g*(W+.012),'trim',.285,.10,math.pi-.10);fender(o,A[0],.332,g*.50,g*(W+.014),'trim',.285,.18,math.pi-.10)
        # benches
        for k,s in enumerate(rows):
            wb=.67;near_wheel=abs(s-A[1])<.62
            if lod==0:b.box(-wb,wb,s-.38,s+.12,fl,.72,seatm,'b');b.box(-wb,wb,s+.08,s+.16,.72,1.18,seatm,'b');continue
            x=.49 if near_wheel else .64;bx(o,-x,x,s-.36,s+.12,fl,.60,col if k else col,.03);bx(o,-wb,wb,s-.38,s+.14,.595,.625,'trim2',.01) if hi else None
            if hi:
                n=2 if k==0 else 3
                for i in range(n):x=(i-(n-1)/2)*2*wb/n;pad(b,(x,s-.14,.668),(wb/n*.97,.245,.050),seatm,rx(3));Q=rx(-14);pad(b,A3(x,s+.115,.72)+Q@A3(0,.02,.25),(wb/n*.97,.045,.25),seatm,Q)
                for x in(-.60,.60):b.tube((x,s+.13,.60),(x,s+.235,1.02),.014,'trim',6)
                for g in(1,-1):pipe(b,[(g*.69,s+.10,.63),(g*.69,s+.08,.86),(g*.69,s-.06,.90),(g*.69,s-.30,.90),(g*.69,s-.34,.86),(g*.69,s-.34,.62)],.013,'trim' if beacon else 'chrome',6)
                if k:b.tube((-.60,s-.60 if 0 else rows[k-1]+.27,1.06),(.60,rows[k-1]+.27,1.06),.013,'chrome',6)
            else:b.box(-wb,wb,s-.38,s+.10,.60,.72,seatm,'b');b.box(-wb,wb,s+.12,s+.20,.72,1.20,seatm,'b')
        # rear end
        sr=rows[-1]+.18
        if lod:
            bx(o,-.68,.68,sr,L-.02,.36,.80 if L-sr>.35 else .74,col,.05)
            for g in(1,-1):bx(o,g*.48,g*.64,L-.05,L+.004,.56,.66,'tail',.015,n=1);b.box(g*.36,g*.47,L-.04,L+.002,.57,.65,'amber')
            b.box(-.70,.70,L-.05,L+.02,.30,.38,'trim2')
        else:b.box(-.66,.66,sr,L-.02,.36,.76,col,'b')
        # posts, windscreen, roof
        zr=2.0;P0=[(.70,.80,.99),(.68,.72,1.35),(.655,.58,zr)]
        for g in(1,-1):
            if lod==0:b.box(g*.62,g*.68,.62,.70,.95,zr,'trim','tb');b.box(g*.62,g*.68,sr+.02,sr+.08,.5,zr,'trim','tb');continue
            pipe(b,[(g*a,s,z) for a,s,z in P0],.024,'trim',8 if hi else 4,False)
            for s in ((rows[0]+.22,) if len(rows)>1 else ())+((rows[2]+.22,) if len(rows)>3 else ())+(sr+.06,):pipe(b,[(g*.675,s,fl),(g*.675,s,1.2),(g*.655,s,zr)],.020,'trim',8 if hi else 4,False)
        if lod:
            F=[(-.68,.785,1.02),(.68,.785,1.02),(.64,.60,1.94),(-.64,.60,1.94)]
            if hi:b.face(F,'glass');pipe(b,F+F[:1],.012,'trim',5);pipe(b,[(.02,.768,1.04),(-.10,.745,1.12),(-.42,.70,1.36)],.008,'trim',5);b.face([tuple(A3(*p)+A3(0,.006,0)) for p in F][::-1],'glass')
        re=sr+.16 if L-sr<.5 else sr+.30;ro=rnd(quad(-.75,.75,.38,re),.12,4) if hi else quad(-.75,.75,.38,re);m_=(np.array(ro).min(0)+np.array(ro).max(0))/2
        cvx(b,[[(m_[0]+(x-m_[0])*k,m_[1]+(s-m_[1])*k,z) for x,s in ro] for k,z in(((.95,1.985),(1,2.0),(1,2.045),(.97,2.075),(.80,2.105)) if hi else ((1,2.0),(.9,2.10)))],roofc)
        if hi:
            for g in(1,-1):text(b,word,lambda u,v,g=g:(g*.7515,(.38+re)/2+g*u,2.004+v),.044,band,res=1);armmirror(o,g,.60,1.28,.82,.075,.05,att=((.03,-.42),(.06,-.45)));pipe(b,[(g*.69,.735,1.28),(g*.80,.64,1.30)],.010,'trim',5)
            b.face([(-.70,.42,1.984),(.70,.42,1.984),(.70,re-.04,1.984),(-.70,re-.04,1.984)][::-1],'cream')
            if beacon:rbox(b,-.42,.42,1.0,1.16,2.10,2.13,'trim',.01);rbox(b,.04,.41,.99,1.17,2.12,2.21,'beacon',.03);rbox(b,-.41,-.04,.99,1.17,2.12,2.21,'beaconr',.03);b.box(-.04,.04,1.0,1.16,2.12,2.20,'trim')
            S=VE.on(o.k0,1,.0,.0)
        elif lod and beacon:b.box(0,.42,.99,1.17,2.10,2.21,'beacon');b.box(-.42,0,.99,1.17,2.10,2.21,'beaconr')
        if beacon:
            for g in(1,-1):
                bx(o,g*.655,g*.70,rows[0]-.36,rows[-1]+.14,.43,.585,'white',.01)
                if hi:b.face([(g*.7015,s,z) for s,z in quad(rows[0]-.34,rows[-1]+.12,.45,.565)][::1 if g>0 else -1],band);text(b,'校园巡逻',lambda u,v,g=g:(g*.7035,(rows[0]+rows[-1])/2-.1+g*u,.468+v),.095,'stripe')
        H=(.34,rows[0]-.10,.735)
        if hi:dashb(o,.63,.86,1.00,'trim2',.14,.50);steering(b,H,dict(c=(0,-.42,.38),r=.18,tilt=30));b.tube((.34,.80,.86),(.34,H[1]-.45,1.08),.02,'trim',6)
        for n_,k,x in who:
            if lod==0:
                if k==0 or k==2:b.box(x-.2,x+.2,rows[k]-.14,rows[k]+.08,.74,1.28,'seat','b');b.box(x-.09,x+.09,rows[k]-.16,rows[k]+.02,1.30,1.55,'card','b')
            else:person(o,n_,(x,rows[k]-.10,.735),.5 if k==0 or beacon else .30,n=0 if hi else 200 if beacon else 130)
        return o
    return fn
reg('cart_sight',cart('cart_sight',4.55,(1.52,2.28,3.04,3.80),(.50,3.52),'purple','gold',(('cartd',0,.34),('pf1',1,.40),('pm1',1,-.42),('pk',2,.02),('pf2',2,-.44),('pm2',3,.40)),'white'),3)
reg('cart_patrol',cart('cart_patrol',3.05,(1.52,2.34),(.50,2.40),'white','tblue',(('guard',0,.34),('guard2',0,-.34)),'white','校园巡逻',True,'seat'),3)
# --- small street sweeper
def sweeper(lod):
    L=3.35;Lc=1.42;af,ar=1.16,2.62;r=.265
    C=dict(L=Lc,Sf=.62,Sr=1.26,paint='white',ax=(),tyre=(r,.15),n={2:(30,11,7),1:(11,6,4),0:(4,3,2)},lev=[(w,f,Lc,nf,9,zt,.01) for w,f,nf,zt in((.46,.20,2.5,[(0,.44),(1.5,.44)]),(.565,.10,2.4,[(0,.54),(1.5,.54)]),(.60,.05,2.4,[(0,.74),(1.5,.74)]),(.61,.04,2.4,[(0,.94),(1.5,.94)]),(.60,.10,2.4,[(0,1.30),(1.5,1.30)]),(.575,.22,2.4,[(0,1.72),(1.5,1.72)]),(.52,.32,2.4,[(0,1.84),(1.5,1.86)]))])
    C['rows']=toprows(C,.05,(0,.05,.2,.5,.8,.95,1));o=body('sweeper',L,C,lod);c=o.cut;b=o.b;hi=o.hi
    c('side',quad(-1,3,-1,.86),'orange',tag='b');c('wf',quad(-1.2,1.2,-1,.80),'orange')
    for x in(1,-1):win(o,'side',[(.54,.98),(1.24,.98),(1.24,1.70),(.70,1.70)],x,ring=.022,r=.06)
    q=[(-.60,.86),(.60,.86),(.56,1.75),(-.56,1.75)];c('wf',rnd(q,.10,4) if hi else q,'gloss');win(o,'wf',[(-.555,.90),(.555,.90),(.52,1.71),(-.52,1.71)],ring=0,r=.08)
    if lod:f=Face(o,{});f.head([(.32,.62),(.52,.63),(.60,.68),(.58,.76),(.33,.75)],drl=[([(.345,.738),(.56,.746)],.012)],proj=[(.42,.685,.040),(.52,.690,.030)])
    if hi:
        for x in(1,-1):o.seam('side',[(.44,.70),(.46,.96),(.66,1.74),(1.29,1.74),(1.29,.58),(.60,.58),(.44,.70)],.008,x=x);o.sink('side',rnd(quad(1.12,1.25,.88,.93),.02,2),.014,'gap',x=x);o.strip('side',[(1.10,.915),(1.27,.915)],.02,.002,.018,'trim',x,n=2)
        P=[(lambda q:tuple(q[:3]+q[3:6]*.014))(o.pt('wf',.02-.42*t,.93+.36*t)) for t in np.linspace(0,1,5)];pipe(b,P,.009,'trim',5)
    under(o,C,(),.2,.2,.4,.3)
    for g in(1,-1):armmirror(o,g,.34,1.34,.78,.11,.06,att=((.22,-.25),(.28,.16)))
    # hopper with sloping back, tank, motor hood
    if lod==0:b.box(-.60,.60,1.46,3.25,.55,1.66,'orange');b.box(-.42,.42,.6,3.1,.28,.56,'under','tb')
    else:
        P=[(1.47,.52),(3.20,.52),(3.30,.70),(3.30,1.30),(3.05,1.62),(1.47,1.72)];Q=rnd(P,.08,3) if hi else P;I_=inset(Q,.02);cvx(b,[[(-.61,*p) for p in I_],[(-.585,*p) for p in Q],[(.585,*p) for p in Q],[(.61,*p) for p in I_]],'orange');b.box(-.42,.42,.55,3.15,.30,.54,'under','t')
        for g in(1,-1):
            if hi:
                for l in([(1.98,.56),(1.98,1.66)],[(1.98,.98),(3.27,.98)]):b.face([(g*.6115,s,z) for s,z in bar(l[0],l[1],.010)][::1 if g>0 else -1],'gap')
                b.face([(g*.612,s,z) for s,z in quad(2.04,3.10,.80,.92)][::1 if g>0 else -1],'stripe');f=lambda u,v,g=g:(g*.6125,2.52+g*u,1.16+v);text(b,'校园保洁',f,.21,'stripe')
                for j in range(7):b.box(g*.60,g*.617,1.56,1.90,1.10+j*.062,1.125+j*.062,'trim')
                fender(o,ar,.315,g*.36,g*.635,'trim',r,.15,math.pi-.15)
            for y in(L-.05,):b.box(g*.42,g*.57,y-.02,y+.012,.60,.70,'tail');b.box(g*.33,g*.41,y-.02,y+.012,.60,.70,'amber')
        if hi:
            b.box(-.50,.50,3.298,3.31,.78,1.26,'orange');[b.box(-.46,.46,3.31,3.313,.84+j*.09,.875+j*.09,'reflr' if j%2 else 'reflw') for j in range(4)];b.box(-.56,.56,3.20,3.34,.40,.48,'trim2')
            pipe(b,[(-.30,1.60,1.68),(-.30,1.62,1.80),(-.30,1.80,1.86),(-.30,2.5,1.80),(-.30,2.72,1.62)],.055,'trim2',9)
    # brushes in front of the wheels, turning discs with bristles
    for g in(1,-1):
        x,s=g*.50,.36
        if lod==0:b.box(x-.24,x+.24,s-.24,s+.24,.02,.20,'brush','b');continue
        n=26 if hi else 8;b.push(Matrix.Translation((x,s,.021))@Matrix.Rotation(math.radians(5*g),4,'Y'))
        if hi:
            for i in range(n):
                a,e=2*math.pi*i/n,2*math.pi*(i+.72)/n;h=.012*(i%3);f=lambda t,q,z:(q*math.cos(t),q*math.sin(t),z);F=[f(a,.13,.17),f(a+.05,.30+h,.015),f(e+.05,.30+h,.015),f(e,.13,.17)];m='brush' if i%4 else 'brushy';b.face(F,m,None,True);b.face([(q[0]*.985,q[1]*.985,q[2]-.006) for q in F][::-1],m,None,True)
            lathe(b,[(.15,.155),(.15,.185),(.06,.20),(.05,.30),(0,.30)],'trim',16)
        else:b.lathe([(.30,.02),(.13,.17),(0,.20)],'brush',n)
        b.pop()
        if hi:pipe(b,[(x,s,.30),(x*.9,s+.12,.42),(g*.34,s+.42,.44)],.026,'orange',7);b.push(Matrix.Translation((x,s,.29)));lathe(b,[(.055,0),(.055,.10),(0,.11)],'trim2',10);b.pop()
    if hi:rbox(b,-.40,.40,1.70,2.05,.10,.32,'trim2',.03);b.push(Matrix.Translation((0,.95,1.905)));lathe(b,[(.075,-.02),(.075,.02),(.06,.03)],'trim',14);lathe(b,[(.058,.03),(.055,.10),(.03,.125),(0,.13)],'amber',14);b.pop()
    elif lod:b.box(-.06,.06,.89,1.01,1.89,2.02,'amber')
    wheels(o,(af,ar),.585,r,.16,'steel',('steel','alloyd'),r*.60)
    if hi:
        [fender(o,af,.31,g*.36,g*.60,'trim',r,.35,math.pi-.35) for g in(1,-1)]
        lining(o,.12,1.40,.56,.92,low='trim2',up='head',n=(14,6,5),fs=.60);b.face([(-.56,1.405,.5),(.56,1.405,.5),(.56,1.405,1.84),(-.56,1.405,1.84)],'trim2');H=(0,1.06,.92);chair(b,*H,'seat',w=.24,back=12,hr=False,tall=.55);dashb(o,.54,.50,.96,'trim2',.36,.42);steering(b,H,dict(c=(0,-.44,.36),r=.185,tilt=45));person(o,'worker',H,.34,cutz=-.12)
    return o
reg('sweeper',sweeper,2)
# ---------------------------------------------------------------- pictures of the written pack
PAINTS=['e9ebec','101215','9da2a6','2c4f86','8c1a22','5c6166','d9d5c8','3e5a50','b7c4cf','e9ebec','15171b']
def load(fn=OUT):
    J=json.load(open(fn+'.json'));return J,open(fn+'.bin','rb').read()
def decode(J,D,a,lv,frame=0,paint=None,night=0):
    """asset -> Blender object, from the packed data alone (positions, weights, matrices, colours)"""
    l=a['lod'][lv];n=l['nv'];g=lambda o,t,c:np.frombuffer(D,t,n*c,o).reshape(n,c);p=g(l['pos'],'<i2',4);nn=g(l['nor'],'i1',4);c=g(l['col'],'u1',4);bi=g(l['bid'],'u1',4);bw=g(l['bwt'],'u1',4)/255.;i=[q['name'] for q in J['assets']].index(a['name'])
    M=np.frombuffer(D,'<f4',NF*NB*12,J['mats']+i*NF*NB*48).reshape(NF,NB,3,4)[frame];P=p[:,:3]*J['scale'];N=nn[:,:3]/127.;Q=np.zeros_like(P);O=np.zeros_like(P)
    for k in range(4):m=M[bi[:,k]];Q+=bw[:,k:k+1]*(np.einsum('nij,nj->ni',m[:,:,:3],P)+m[:,:,3]);O+=bw[:,k:k+1]*np.einsum('nij,nj->ni',m[:,:,:3],N)
    rgb=(c[:,:3]/255.)**2;f=p[:,3];rgb=np.where((f==12)[:,None],np.array(srgb(paint))[None],rgb) if paint else rgb
    F=np.frombuffer(D,'<u2',l['ni'],l['idx']).reshape(-1,3).astype(int);G=np.frombuffer(D,'<u2',l['gni'],l['gidx']).reshape(-1,3).astype(int) if l.get('gni') else np.zeros((0,3),int);T=np.concatenate([F,G]);me=bpy.data.meshes.new(a['name']);me.from_pydata(Q.tolist(),[],T.tolist())
    me.materials.append(viewmat(0));me.materials.append(viewmat(1));me.polygons.foreach_set('material_index',np.r_[np.zeros(len(F),int),np.ones(len(G),int)]);me.polygons.foreach_set('use_smooth',np.ones(len(T),bool))
    for nm,v in(('Col',np.c_[rgb,np.ones(n)]),('Rm',np.c_[c[:,3]/255.,nn[:,3]/127.,np.where(np.isin(f,(6,7)),night,0),np.ones(n)])):at=me.attributes.new(nm,'FLOAT_COLOR','POINT');at.data.foreach_set('color',v.astype('f4').ravel())
    me.update();me.normals_split_custom_set_from_vertices(unit(O).tolist());ob=bpy.data.objects.new(a['name'],me);bpy.context.collection.objects.link(ob);return ob
_vm={}
def viewmat(glass):
    if glass in _vm:return _vm[glass]
    m=bpy.data.materials.new('view%d'%glass);m.use_nodes=True;m.use_backface_culling=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];_vm[glass]=m;a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='Col';r=nt.nodes.new('ShaderNodeAttribute');r.attribute_name='Rm';s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(r.outputs['Color'],s.inputs[0])
    nt.links.new(a.outputs['Color'],b.inputs['Base Color']);nt.links.new(s.outputs[0],b.inputs['Roughness']);nt.links.new(s.outputs[1],b.inputs['Metallic']);nt.links.new(a.outputs['Color'],b.inputs['Emission Color']);nt.links.new(s.outputs[2],b.inputs['Emission Strength'])
    ge=nt.nodes.new('ShaderNodeNewGeometry');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
    if glass:b.inputs['Alpha'].default_value=.38
    nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]);return m
def scene(res=(1300,800),spp=40,sun=(205,42),ev=-.35):
    import preview;preview.reset();_vm.clear();preview.SUN=sun;preview.world(*sun);preview.cycles(*res,spp,ev);bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.002));g=bpy.context.object;m=bpy.data.materials.new('g');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.07,.07,.073,1);q.inputs['Roughness'].default_value=.85;g.data.materials.append(m)
    # something for the paint to mirror: rows of trees and houses as plain blocks
    for i in range(26):
        for sg in(1,-1):
            bpy.ops.mesh.primitive_cube_add(size=1,location=(sg*(22+(i*7)%9),-78+i*6.3,3.5));c=bpy.context.object;c.scale=(5,4.4,7+(i*5)%6);mm=bpy.data.materials.new('c');mm.use_nodes=True;mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=((.05,.09,.03,1),(.30,.17,.12,1),(.07,.11,.04,1),(.35,.33,.30,1))[i%4];c.data.materials.append(mm)
    return preview
def test(args):
    J,D=load(os.environ.get('MC_IN') or OUT);A={a['name']:a for a in J['assets']};names=list(A)
    for sh in args:
        t,*q=sh.split(':');
        if t=='q':      # q:name  four views of one vehicle, close level
            a=A[q[0]];pv=scene();ob=decode(J,D,a,int(q[1]) if len(q)>1 else 0,5,PAINTS[int(q[2]) if len(q)>2 else 0]);L=a['half'][1];d=max(1,L/2.4)
            for i,(c,l,le) in enumerate((((3.1*d,-4.9*d,1.55),(0,-.35,.62*a['h']/1.45),34),((-2.9*d,4.9*d,1.75),(0,.35,.62*a['h']/1.45),34),((6.4*d,.0,1.35),(0,0,.66*a['h']/1.45),38),((1.15,-L-2.0,1.45),(.15,-L+.6,.70),32))):pv.camera(c,l,le);pv.render(f"{ROOT}/out/movers_cars_{q[0]}_{i}.jpg")
        elif t=='c':     # c:name:x,y,z:x,y,z:lens:tag  free camera
            a=A[q[0]];pv=scene();decode(J,D,a,0,5,PAINTS[int(q[5]) if len(q)>5 else 0]);f=lambda s:tuple(float(v) for v in s.split(','));pv.camera(f(q[1]),f(q[2]),float(q[3]));pv.render(f"{ROOT}/out/movers_cars_{q[0]}_{q[4]}.jpg")
        elif t=='line':  # line:first:count:level  row of vehicles at eye height
            i0,k,lv=[int(v) for v in q[:3]];pv=scene((1800,560),32);x=0;X=[]
            for i,n in enumerate(names[i0:i0+k]):a=A[n];w=a['half'][0];x+=w+(.7 if i else -w);ob=decode(J,D,a,lv,5,PAINTS[(i+i0)%len(PAINTS)]);ob.location.x=x;ob.rotation_euler.z=math.radians(-28 if len(q)<4 else 180-28);x+=w+.7+.5*a['half'][1]*.6;X.append(ob)
            bpy.context.view_layer.update();xs=[(o_.matrix_world@V(v)).x for o_ in X for v in o_.bound_box];c_=(min(xs)+max(xs))/2;x=max(xs)-min(xs)
            for o_ in X:o_.location.x-=c_
            pv.camera((0,-1.25*x-2,1.65),(0,0,1.0),44);pv.render(f"{ROOT}/out/movers_cars_line_{i0}_{lv}{'r' if len(q)>3 else ''}.jpg")
def main():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if a and a[0]=='test':return test(a[1:])
    import preview;preview.reset()
    if a and a[0]=='only':
        import traceback
        for n in a[1].split(','):
            try:make(n)
            except Exception:traceback.print_exc()
        return
    if not a:[make(n) for n in REG]
    P=[]
    for n,(_,s,k) in REG.items():
        f=f'{CACHE}/{n}.pkl'
        if os.path.exists(f):d=pickle.load(open(f,'rb'));d['share']=s;d['kind']=k;P.append(d)
        else:print('MISSING',n)
    write(P,os.environ.get("MC_IN") or OUT)
if __name__=='__main__':main()
