"""Three inscribed stones: wang (海寧王靜安先生紀念碑), lianda (replica of the 西南聯大 stele in its white frame), 318 (三一八斷碑 / 韋杰三 column).   blender -b -P blender/sc_stele.py -- wang|lianda|318
Flat stone faces are triangulated around the carved outlines (class Out.panel): every heading, key pattern and ornament is a real cut with sloping walls and a painted floor; edges are chamfers of irregular width with chips.
Mouldings, petals, rubble are fields (sckit.sculpt).  Body text = W marks: loose chisel wedges in the photo's rows and columns, NOT characters.  Outlines: sc_stele_shapes.py."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
from sckit import _ao,_normals
import json
from mathutils.geometry import delaunay_2d_cdt
SH=np.load(DIR+'sc_stele_shapes.npz')
def shape(n):return [([np.array(r) for r in o],[np.array(r) for r in i if len(r)>2]) for o,i in json.loads(str(SH[n]))]
def inside(p,loops):
    """even-odd test of points in a set of loops"""
    c=np.zeros(len(p),bool)
    for l in loops:
        lo,hi=l.min(0),l.max(0);k=np.where((p>lo).all(1)&(p<hi).all(1))[0]
        if not len(k):continue
        a=l;b=np.roll(l,-1,0);x,y=p[k,0][:,None],p[k,1][:,None];t=((a[:,1]>y)!=(b[:,1]>y))&(x<(b[:,0]-a[:,0])*(y-a[:,1])/np.where(b[:,1]==a[:,1],1e-12,b[:,1]-a[:,1])+a[:,0]);c[k]^=(t.sum(1)%2).astype(bool)
    return c
def mv(l,dx=0,dy=0,s=1.,mir=False):q=np.array(l,float)*s;q=q*[-1,1] if mir else q;return q+[dx,dy]
def cut(o,i,d,floor=None,wall=None,name=None):return dict(o=o,i=i,d=d,floor=floor,wall=wall)
def bar(x0,y0,x1,y1,w,d,floor,ins=None,wall=None):
    """straight groove with sloping walls"""
    a,b=np.array([x0,y0],float),np.array([x1,y1],float);t=(b-a)/np.linalg.norm(b-a);n=np.array([-t[1],t[0]]);q=lambda h,e:np.array([a-t*e-n*h,b+t*e-n*h,b+t*e+n*h,a-t*e+n*h]);i=ins if ins is not None else w*.28
    return cut([q(w/2,w/2)],[q(w/2-i,w/2-i)],d,floor,wall)
class Out:
    def __init__(s,seed=1):s.T={1:[],0:[]};s.r=np.random.default_rng(seed)
    def put(s,p,n,c,lv=(1,)):
        """triangles: p (t,3,3), normals (t,3,3) or None = flat, colours (t,3,3) or (3,)"""
        p=np.asarray(p,float).reshape(-1,3,3)
        if not len(p):return
        if n is None:
            n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-13;p=p[k];n=np.repeat((n[k]/l[k][:,None])[:,None],3,1);c=np.asarray(c,float);c=c[k] if c.ndim==3 else c
        c=np.broadcast_to(np.asarray(c,float),p.shape)
        for l in lv:s.T[l].append((p,n,c))
    def quads(s,q,col,lv=(1,)):
        """q (n,4,3) counter clockwise"""
        q=np.asarray(q,float).reshape(-1,4,3);t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);s.put(t,None,col(t.reshape(-1,3)).reshape(t.shape) if callable(col) else col,lv)
    def panel(s,out,fr,cuts=(),grid=(.035,.045),disp=None,col=None,nz=0.,bend=None,edge=0.):
        """stone face: outline (n,2) counter clockwise, frame (origin,eu,ev,en), cuts from cut()/shape; disp(p3)->metres outwards; col(p3)->rgb; nz: random tilt of the normals (tooling)"""
        out=np.asarray(out,float);o,eu,ev,en=(np.array(v,float) for v in fr);V2=[];E=[];D=[]
        def loop(l,d):
            n=len(V2);V2.extend(l.tolist());E.extend((n+i,n+(i+1)%len(l)) for i in range(len(l)));D.extend([d]*len(l) if not callable(d) else [d(q) for q in l])
        loop(out,0.);AO=[];AI=[]
        for c in cuts:
            [loop(l,0.) for l in c['o']];[loop(l,c['d']) for l in c['i']]
        lo,hi=out.min(0),out.max(0);nx,ny=(max(1,int(round((hi[k]-lo[k])/grid[k]))) for k in(0,1));g=np.stack(np.meshgrid(np.arange(1,nx),np.arange(1,ny)),-1).reshape(-1,2)
        if len(g):
            g=lo+(g+s.r.uniform(-.28,.28,g.shape))*(hi-lo)/[nx,ny];g=g[inside(g,[out])];k=np.array(V2);keep=np.ones(len(g),bool);m=min(grid)*.3
            for j in range(0,len(k),400):keep&=(np.linalg.norm(g[:,None]-k[None,j:j+400],axis=2).min(1)>m)
            g=g[keep]
            for c in cuts:
                if c.get('clear',1) and len(g):g=g[~inside(g,c['o'])]
            V2+=g.tolist();D+=[0.]*len(g)
        if edge:   # a row of points just inside the edge keeps the face flat up to it
            k=out;t=np.roll(k,-1,0)-np.roll(k,1,0);t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];q=k+np.stack([-t[:,1],t[:,0]],1)*edge;q=q[inside(q,[out])];w_=np.array(V2)[len(out):]
            if len(w_):q=q[[np.linalg.norm(w_-a,axis=1).min()>.006 for a in q]]
            for c in cuts:q=q[~inside(q,c['o'])] if len(q) else q
            V2+=q.tolist();D+=[0.]*len(q)
        for c in cuts:
            if c.get('fill'):
                a,b=np.concatenate(c['i']).min(0),np.concatenate(c['i']).max(0);q=np.stack(np.meshgrid(np.arange(a[0],b[0],c['fill']),np.arange(a[1],b[1],c['fill'])),-1).reshape(-1,2);q=q+s.r.uniform(-.3,.3,q.shape)*c['fill'];q=q[inside(q,c['i'])];V2+=q.tolist();D+=[c['d'](a) for a in q]
        v,_,f,ov,_,_=delaunay_2d_cdt([V(p) for p in V2],E,[],0,1e-7);v=np.array([tuple(p) for p in v]);f=np.array([t for t in f if len(t)==3]);d=np.array([max((D[j] for j in q if j<len(D)),key=abs,default=0.) if q else 0. for q in ov]);bd=np.array([any(j<len(out) for j in q) for q in ov])
        m=v[f].mean(1);a=v[f];A2=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);f[A2<0]=f[A2<0][:,::-1];k=inside(m,[out])&(np.abs(A2)>1e-10);f=f[k];m=m[k];cl=np.zeros(len(f),int);wh=np.full(len(f),-1)
        for n,c in enumerate(cuts):
            q=inside(m,c['o']);i=inside(m,c['i']) if c['i'] else np.zeros(len(m),bool);cl[q]=1;wh[q]=n;cl[i]=2;wh[i]=n
        P0=o+v[:,:1]*eu+v[:,1:]*ev;h=np.zeros(len(v)) if disp is None else np.where(bd,0,disp(v if bend else P0));P=bend(v,h-d) if bend else P0+en*(h-d)[:,None];P0=P if bend else P0;tri=P[f];N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);z=cl==0;vn=np.zeros_like(P);[np.add.at(vn,f[z][:,j],N[z]) for j in range(3)];vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-15)
        if nz:vn+=s.r.normal(0,1,(len(vn),1))*eu*nz+s.r.normal(0,.3,(len(vn),1))*ev*nz;vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-9)
        C=col(P0) if callable(col) else np.tile(lin(col),(len(P),1));s.put(tri[z],vn[f[z]],C[f[z]]);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-15);rr=s.r
        for t in(1,2):
            k=np.where(cl==t)[0]
            if not len(k):continue
            c=C[f[k]].copy()
            for n in np.unique(wh[k]):
                q=wh[k]==n;cu=cuts[n];h_=cu['floor'] if t==2 else (cu['wall'] or cu['floor'])
                if h_ is not None:e=(lin(h_)*(1+cu.get('var',.22)*rr.normal(size=(q.sum(),3,1))));w=np.clip(rr.normal(.12,.12,(q.sum(),3,1)),0,.5);w=w if t==2 or not cu['wall'] else w+.15;e=e*(np.clip(.95-.75*(N[k[q]]@ev),.3,1.1)[:,None,None] if t==1 else 1.);c[q]=e*(1-w)+c[q]*w
            s.put(tri[k],np.repeat(N[k][:,None],3,1),c)
        return v,P,C
    def box(s,hx,hy,z0,z1,col,c0=.004,chips=.03,big=.012,step=.035,cuts={},grid=(.035,.045),gt=None,disp=None,nz=0.,at=(0,0),faces='fbrlt',wear=1.12,ring=.014,far=True):
        """dressed block: five faces (f -y, b +y, r +x, l -x, t top) whose edges are irregular chamfers; cuts={'f':[...]} in face coordinates (u from the middle to the right seen from outside, v = z; top: x,y)"""
        r=s.r;X=np.array([at[0],at[1],0.])
        def edge(L0,L1):
            n=max(3,int((L1-L0)/step));t=np.linspace(L0+c0,L1-c0,n);t[1:-1]+=r.uniform(-.3,.3,n-2)*step;c=np.full(n,c0)
            for i in range(1,n-1):
                if r.random()<chips:c[i]=r.uniform(.5,1)*big
            c[0]=c[-1]=c0;return t,c,np.where(c>c0,c*r.uniform(.6,1.2,n),c0)
        def E(a,b):t,c,e=edge(a,b);e[0]=e[-1]=c0;return t,c,e
        # vertical edges at (sx,sy); bottom end has no top corner
        ve={}
        for sx,sy in((1,-1),(1,1),(-1,1),(-1,-1)):t,c,e=E(z0-c0,z1);t[0]=z0;ve[sx,sy]=(t,c,e)
        te={k:E(-w,w) for k,w in(('f',hx),('b',hx),('r',hy),('l',hy))}
        cr={'f':((-1,-1),(1,-1),hx,hy),'r':((1,-1),(1,1),hy,hx),'b':((1,1),(-1,1),hx,hy),'l':((-1,1),(-1,-1),hy,hx)};FR={'f':((1,0,0),(0,-1,0)),'r':((0,1,0),(1,0,0)),'b':((-1,0,0),(0,1,0)),'l':((0,-1,0),(-1,0,0))}
        wc=(lambda P:np.clip(col(P)*wear,0,1)) if wear else col
        for k in 'fbrl':
            (a,b,hw,hd),(eu,en)=cr[k],FR[k];eu=np.array(eu,float);en=np.array(en,float);tl,cl,el=ve[a];tr_,cr_,er=ve[b];tt,ct,et=te[k]
            # on each vertical edge the face to its left (its right end) uses c, the next face uses e
            L=np.stack([-hw+el,tl],1);R=np.stack([hw-cr_,tr_],1);Tp=np.stack([tt,z1-ct],1);o=np.concatenate([L[:1],R,Tp[::-1][1:-1],L[::-1][:-1]])
            if k in faces:s.panel(o,(X+en*hd,eu,(0,0,1),en),cuts.get(k,()),grid if k in 'fb' else (gt or grid),disp,col,nz,edge=ring)
            # vertical edge at the right end b
            ea=np.array(cr[k][1]);A_=X+eu*(hw-cr_)[:,None]+en*hd+np.array([0,0,1.])*tr_[:,None];nk={'f':'r','r':'b','b':'l','l':'f'}[k];e2,n2=(np.array(q,float) for q in FR[nk]);h2,d2=cr[nk][2:];B_=X+e2*(-h2+er)[:,None]+n2*d2+np.array([0,0,1.])*tr_[:,None]
            Mi=(A_+B_)/2+(en+n2)*(np.where(cr_>c0,r.uniform(-.2,.05,len(tr_)),.05)*cr_)[:,None];Mi[0]=(A_[0]+B_[0])/2;Mi[-1]=(A_[-1]+B_[-1])/2
            s.quads(np.concatenate([np.stack([A_[:-1],Mi[:-1],Mi[1:],A_[1:]],1),np.stack([Mi[:-1],B_[:-1],B_[1:],Mi[1:]],1)]),wc)
            # top edge
            A_=X+eu*tt[:,None]+en*hd+np.array([0,0,1.])*(z1-ct)[:,None];B_=X+eu*tt[:,None]+en*(hd-et)[:,None]+np.array([0,0,1.])*z1;Mi=(A_+B_)/2+(en+[0,0,1])*(np.where(ct>c0,r.uniform(-.2,.05,len(tt)),.05)*ct)[:,None];Mi[0]=(A_[0]+B_[0])/2;Mi[-1]=(A_[-1]+B_[-1])/2
            s.quads(np.concatenate([np.stack([A_[:-1],A_[1:],Mi[1:],Mi[:-1]],1),np.stack([Mi[:-1],Mi[1:],B_[1:],B_[:-1]],1)]),wc)
            c1=X+np.array([b[0]*hx,b[1]*hy,z1]);s.put([[c1-eu*c0-np.array([0,0,c0]),c1-en*c0-np.array([0,0,c0]),c1-eu*c0-en*c0]],None,wc(c1[None])[0])
        if 't' in faces:
            f,rr_,b,l=(te[k] for k in 'frbl');o=np.concatenate([np.stack([f[0],-hy+f[2]],1),np.stack([hx-rr_[2],rr_[0]],1)[1:],np.stack([-b[0],hy-b[2]],1)[1:],np.stack([-hx+l[2],-l[0]],1)[1:-1]]);s.panel(o,(X+[0,0,z1],(1,0,0),(0,1,0),(0,0,1)),cuts.get('t',()),gt or grid,disp,col,nz)
        q=np.array([[-hx,-hy],[hx,-hy],[hx,hy],[-hx,hy]])+at;b0=np.c_[q,np.full(4,z0)];b1=np.c_[q,np.full(4,z1)];s.quads([[b0[i],b0[(i+1)%4],b1[(i+1)%4],b1[i]] for i in range(4)]+[list(b1)],col,(0,)) if far else None
    def marks(s,cells,fr,h,col,n=3,w=.0026,off=.0011,d=1.0):
        """loose chisel wedges standing for writing that is not reproduced: cells = (u,v) centres, h = size. Two facets each, tilted like a V cut. No characters: single strokes that never join"""
        o,eu,ev,en=(np.array(v,float) for v in fr);r=s.r;T=[];N=[];C=[];c=lin(col)
        for u,v in cells:
            for j in range(n):
                y=v+h*(.33-.33*j+r.uniform(-.05,.05));x=u+h*r.uniform(-.17,.17);L=h*r.uniform(.20,.40);a=r.choice([.10,1.40,1.0,-.85],p=[.52,.24,.10,.14])+r.uniform(-.07,.07)
                if abs(a)>.5:L*=.62
                e=np.array([math.cos(a),math.sin(a)]);q=np.array([-e[1],e[0]]);g=[np.array([x,y])+p for p in(-e*L,-q*w*.5+e*L*.3,e*L,q*w*.5+e*L*.3)];p=[o+eu*k[0]+ev*k[1]+en*off for k in g];m=eu*q[0]+ev*q[1]
                for t,sg in(((0,1,2),1),((0,2,3),-1)):T.append([p[i] for i in t]);nn=unit(en+m*sg*.7);N.append([nn]*3);C.append([c*r.uniform(.7,1.35)]*3)
        s.put(T,np.array(N),np.array(C))
    def cells(s,cells,fr,h,col,n=6,w=.09,off=.0011):
        """writing that is not reproduced: a square of n separate straight strokes per cell (horizontals, one vertical, a slant), placed so that no two touch: no characters, real or invented"""
        o,eu,ev,en=(np.array(v,float) for v in fr);r=s.r;T=[];C=[];c=lin(col)
        A_=[((-.46,.38),(.04,.40)),((.24,.44),(.24,-.26)),((-.46,.12),(.04,.14)),((-.46,-.14),(.04,-.12)),((-.44,-.44),(.44,-.42)),((.44,.30),(.40,.06)),((-.10,-.22),(-.30,-.33))]
        B_=[((-.46,.42),(.46,.44)),((0,.06),(0,-.44)),((-.40,.20),(.40,.21)),((-.44,-.10),(-.14,-.09)),((.14,-.09),(.46,-.10)),((-.14,-.20),(-.42,-.44)),((.14,-.22),(.40,-.42))]
        for u,v in cells:
            L=(A_ if r.random()<.6 else B_)[:n if n<6 else r.integers(5,8)];sg=r.choice([-1,1]);hh=h*r.uniform(.93,1.04)
            for a,b in L:
                a,b=(np.array(k)*[sg,1]*hh+r.normal(0,.018*h,2)+[u,v] for k in(a,b));e=(b-a)/np.linalg.norm(b-a);q=np.array([-e[1],e[0]])*w*h*.5*r.uniform(.8,1.2);g=[o+eu*k[0]+ev*k[1]+en*off for k in(a-q,b-q*1.15,b+q*1.15,a+q)];g=g if np.cross(g[1]-g[0],g[2]-g[0])@en>0 else g[::-1];T+=[[g[0],g[1],g[2]],[g[0],g[2],g[3]]];C+=[[c*r.uniform(.8,1.25)]*3]*2
        s.put(T,np.tile(en,(len(T),3,1)),np.array(C))
    def tooling(s,fr,hw,z0,z1,n,col,L=(.015,.05),w=.0026,off=.0007,a0=1.5708,k=(.74,.97),skip=()):
        """rows of shallow chisel dressing lines on a face"""
        o,eu,ev,en=(np.array(v,float) for v in fr);r=s.r;u=r.uniform(-hw,hw,n);l=r.uniform(*L,n)/2;v=r.uniform(z0+l,z1-l);a=a0+r.normal(0,.05,n);T=[];N=[];C=[]
        for u_,v_,l_,a_ in zip(u,v,l,a):
            if skip and inside(np.array([[u_,v_]]),skip)[0]:continue
            e=np.array([math.cos(a_),math.sin(a_)]);q=np.array([-e[1],e[0]]);g=[np.array([u_,v_])+p for p in(-e*l_,-q*w/2,e*l_,q*w/2)];p=[o+eu*k_[0]+ev*k_[1]+en*off for k_ in g];m=eu*q[0]+ev*q[1];c=col(p[0][None])[0]
            for t,sg,f in(((0,1,2),1,k[0]),((0,2,3),-1,k[1])):T.append([p[i] for i in t]);N.append([unit(en+m*sg*.5)]*3);C.append([c*f*r.uniform(.85,1.1)]*3)
        s.put(T,np.array(N),np.array(C))
    def far_glyphs(s,shapes,fr,col,off=.004,step=3):
        """the headings as flat colour on the far level"""
        o,eu,ev,en=(np.array(v,float) for v in fr)
        for c in shapes:
            V2=[];E=[];L=[l[::max(1,min(step,len(l)//4))] for l in c['o']]
            for l in L:n=len(V2);V2+=l.tolist();E+=[(n+i,n+(i+1)%len(l)) for i in range(len(l))]
            v,_,f,_,_,_=delaunay_2d_cdt([V(p) for p in V2],E,[],0,1e-6);v=np.array([tuple(p) for p in v]);f=np.array(f);f=f[inside(v[f].mean(1),L)]
            if len(f):s.put((o+v[:,:1]*eu+v[:,1:]*ev+en*off)[f],None,lin(col),(0,))
    def far_grid(s,fr,hw,z0,z1,nx,nz,col,sg=1):
        o,eu,ev,en=(np.array(v,float) for v in fr);x=np.linspace(-hw,hw,nx+1);z=np.linspace(z0,z1,nz+1);p=lambda i,j:o+eu*x[i]+ev*z[j];s.quads([(p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)) for i in range(nx) for j in range(nz)],col,(0,))
    def mesh(s,M,near,far_,keep=None):
        """sculpted, painted Mesh -> light mesh with the fine normals"""
        kd=KDTree(len(M.P));[kd.insert(v,i) for i,v in enumerate(M.P)];kd.balance();Nn=M.lap(M.N,1,.5)
        for lv,b in((1,near),(0,far_)):
            if not b:continue
            p,f=reduce_(M.P,M.F,b,keep if lv else None);j=np.array([kd.find(v)[1] for v in p]);n=Nn[j];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);g=_normals(p,f);bad=np.einsum('ij,ij->i',n,g)<(.35 if lv else .8);n[bad]=g[bad];s.T[lv].append((p[f],n[f],M.C[j][f]))
    def save(s,name,ao=.5,r=.30):
        out={};ka=None
        for lv in(1,0):
            P=np.concatenate([t[0].reshape(-1,3) for t in s.T[lv]]);N=np.concatenate([np.asarray(t[1]).reshape(-1,3) for t in s.T[lv]]);C=np.concatenate([np.asarray(t[2]).reshape(-1,3) for t in s.T[lv]])
            _,i,j=np.unique(np.round(np.c_[P*1e4,N*60,C*200]).astype(np.int64),axis=0,return_index=True,return_inverse=True);P,N,C=P[i],N[i],np.clip(C[i],0,1);F=j.reshape(-1,3);N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
            if lv:
                k=max(P[:,2].min(),0)-.002;t=BVHTree.FromPolygons(P.tolist()+[(-9,-9,k),(9,-9,k),(9,9,k),(-9,9,k)],F.tolist()+[(len(P),len(P)+1,len(P)+2),(len(P),len(P)+2,len(P)+3)]);a=_ao(P+N*.003,N,t,r);ka=(P,a);kd=KDTree(len(P));[kd.insert(v,n) for n,v in enumerate(P)];kd.balance()
            else:a=np.array([np.mean([ka[1][q[1]] for q in kd.find_n(v,6)]) for v in P])
            C=C*(1-ao*(1-a))[:,None];out.update({f'P{lv}':P.astype('f4'),f'N{lv}':N.astype('f4'),f'C{lv}':C.astype('f4'),f'F{lv}':F.astype('i4')});print('  SAVE',name,'lod',lv,len(F),'tris',len(P),'verts box',P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),flush=True)
        np.savez_compressed(DIR+name+'.npz',**out);print('SAVED',name,round(os.path.getsize(DIR+name+'.npz')/1e6,2),'MB',round(time.time()-t0,1),'s',flush=True)
def ribbon(p,w):
    """closed outline of a line of width w (corners mitred)"""
    p=np.array(p,float);t=np.gradient(p,axis=0);a=np.diff(p,axis=0);a/=np.linalg.norm(a,axis=1)[:,None];n=np.stack([-a[:,1],a[:,0]],1);m=np.concatenate([n[:1],n[:-1]+n[1:],n[-1:]]);k=np.concatenate([n[:1],n[1:],n[-1:]]);m=m/np.maximum(np.einsum('ij,ij->i',m,k),.55)[:,None];return np.concatenate([p-m*w/2,(p+m*w/2)[::-1]])
def line(p,w,d,floor,wall=None,k=.42):p=np.array(p,float);q=p.copy();e=w*(1-k)/2;q[0]+=unit(p[1]-p[0])*e;q[-1]+=unit(p[-2]-p[-1])*e;return cut([ribbon(p,w)],[ribbon(q,w*k)],d,floor,wall)
def stone(base,var=.10,seed=1,wl=.35,vein=None,top=None,foot=None,streak=.25,dark='3c3a36',speck=.05,tool=None,grime=()):
    """colour field of weathered stone: clouds, slanting veins (hex,share,direction), rain streaks, dark crust under the top edge (hex?,height,share) and soil at the foot"""
    a,b,c,d=Noise(seed,wl),Noise(seed+1,.07),Noise(seed+2,(.05,.05,1.3)),Noise(seed+3,(.5,.5,.07));v=Noise(seed+4,(.35,.35,.06),14);bc=lin(base);dk=lin(dark);rg=np.random.default_rng(seed);tl=Noise(seed+6,(.03,.03,.25));br=Noise(seed+7,(.16,.16,.3))
    def f(P):
        P=np.asarray(P,float);g=a(P)*.6+b(P)*.4;C=bc*(1+var*g+speck*rg.normal(size=len(P)))[:,None]
        if tool:C=C*(1+tool*np.clip(tl(P),-1.2,1.2))[:,None]
        if vein:h,sh,an=vein;q=P.copy();q[:,2]=P[:,2]*math.cos(an)-P[:,0]*math.sin(an);q[:,0]=P[:,0]*math.cos(an)+P[:,2]*math.sin(an);t=(np.clip(v(q)-.35,0,1)*sh)[:,None];C=C*(1-t)+lin(h)*t
        t=(np.clip(c(P)*.6+.35*b(P)-.15,0,1)*streak)[:,None];C=C*(1-t)+dk*t
        if top:z,h,sh=top;t=(np.clip(1-(z-P[:,2]-.04*c(P))/h,0,1)*sh)[:,None];C=C*(1-t)+dk*t
        if foot:z,h,sh,hx=foot;t=(np.clip(1-(P[:,2]-z-.03*a(P))/h,0,1)*sh)[:,None];C=C*(1-t)+lin(hx)*t
        for z,h,sh in grime:t=(np.clip(1-np.abs(P[:,2]-z)/h,0,1)**.7*sh*np.clip(.35+1.1*br(P),0,1))[:,None];C=C*(1-t)+lin('2f2c27')*t
        return C
    return f
def pits(r,n,lo,hi,d=.004,floor='2b2a28',s=(.003,.009)):
    """dark holes of the stone"""
    o=[]
    for _ in range(n):
        c=r.uniform(lo,hi);q=r.uniform(*s);a=np.sort(r.uniform(0,6.28,6))
        if np.diff(np.r_[a,a[0]+6.28]).max()>2.2:a=np.linspace(0,5.5,6)
        k=np.stack([np.cos(a)*q*1.4,np.sin(a)*q],1)*r.uniform(.7,1.2,(6,1));o.append(cut([c+k],[c+k*.45],d,floor,'4a4844'))
    return o
def clear(ps,cuts,m=.012):
    """drop the pieces whose outline comes near a cut"""
    A=np.concatenate([l for c in cuts for l in c['o']]);L=[l for q in cuts for l in q['o']];return [p for p in ps if min(np.linalg.norm(A-q,axis=1).min() for q in p['o'][0])>m and not inside(p['o'][0],L).any()]
def free(ps,cuts,m=.012):
    """drop the pits that touch a cut"""
    A=np.concatenate([l for c in cuts for l in c['o']]) if cuts else np.zeros((0,2));o=[]
    for p in ps:
        c=p['o'][0].mean(0)
        if len(A)==0 or np.linalg.norm(A-c,axis=1).min()>m and not inside(c[None],[l for q in cuts for l in q['o']])[0]:o.append(p);A=np.concatenate([A,p['o'][0]])
    return o
# =============================================================== 海寧王靜安先生紀念碑
def wang():
    O=Out(3);r=O.r
    # measured with a camera solve of ref/monuments/WangGuoweiStele_Stele.jpg, slab height 2.30 (published 7 chi)
    SL,PL,TB,WA=(.465,.071),(.505,.112),(.610,.217),(.504,.111);z=dict(slab=.86,pl=.608,tb=.498,wt=.367,wb=.152)
    slab=stone('606166',.012,11,.4,None,(3.16,.10,.35),None,.10,'2f2e2c',.035,grime=((3.15,.09,.75),));tool=stone('787674',.10,21,.3,None,(z['slab'],.05,.35),(z['pl'],.10,.5,'48443e'),.45,speck=.06);tab=stone('86847f',.10,31,.3,None,(z['pl'],.012,.10),(z['tb'],.03,.4,'443f37'),.35,grime=((z['pl'],.030,.85),(.555,.05,.45)));ochre=stone('8f8672',.12,41,.22,None,(z['wt'],.05,.35),None,.45,'3c352b',.05,grime=((z['wt'],.05,.9),))
    dsp=None   # true planes: masonry carries no displacement
    # --- slab: big clerical heading on the front (facing the path), seal heading and the long inscription (marks only) on the back
    G='1f3b2c';gl=lambda n,d,fl:[cut([mv(l,0,z['slab']) for l in o],[mv(l,0,z['slab']) for l in i],d,fl,None) for o,i in shape(n)]
    F=gl('wang_front',.0075,G);B_=gl('wang_back',.0040,'1c3029')
    F+=free(pits(r,22,(-.44,.89),(.44,3.12)),F);F+=[bar(.28,1.145,.345,1.14,.018,.006,'1c1b1a')]
    B_+=[cut([np.array(q)+[x,y]],[np.array(q)*.5+[x,y]],.005,'2a2826','4a4844') for x,y,q in((.250,2.903,[(-.015,.012),(-.012,-.004),(.004,-.018),(.017,-.010),(.013,.006),(0,.015)]),(.195,2.728,[(-.012,.0),(-.004,-.012),(.012,-.008),(.010,.009)]),(.297,2.835,[(-.017,-.006),(.012,.002),(.014,.008),(-.006,.004)]))]
    B_+=free(pits(r,18,(-.44,.89),(.44,3.12)),B_)
    # pale broken streaks of the stone, lower left to upper right
    def veins(cu,k,seed):
        q=np.random.default_rng(seed);o=[]
        for j in range(k):
            a=rad(q.uniform(40,54));e=np.array([math.cos(a),math.sin(a)]);nn=np.array([-e[1],e[0]]);c=np.array([q.uniform(-.42,.42),.95+2.1*(j+.5)/k]);x=-.5
            while x<.5:
                l=q.uniform(.10,.24);w=q.uniform(.012,.040);m=5;t=np.linspace(0,l,m)+q.uniform(-.1,.1,m)*l/m;b=c+e*x;sh=np.array([.35,.9,1,.85,.3]);u=w/2*sh*q.uniform(.35,1.5,m);d=w/2*sh*q.uniform(.35,1.5,m);P_=np.concatenate([b+e*t[:,None]-nn*d[:,None],(b+e*t[:,None]+nn*u[:,None])[::-1]]);x+=l+q.uniform(.03,.22)
                if (np.abs(P_[:,0])<.44).all() and P_[:,1].min()>.95 and P_[:,1].max()<3.10:v=cut([P_],[],0.,None,q.choice(['6f6e72','737175','78757a']));v['var']=.03;v['clear']=0;o+=clear([v],cu+o,.008)
        return o
    sp=np.array([(355,765),(352,748),(364,733),(385,722),(400,705),(430,699),(441,689),(490,685),(530,697),(552,694),(600,705),(640,709),(668,717),(720,716),(752,728),(790,735),(812,731),(850,742),(905,748),(925,765)],float);sp=np.stack([(sp[:,0]-553)*.000869,.872+(765-sp[:,1])*.000869],1)[::-1];ce_=sp.mean(0);spall=cut([sp],[ce_+(sp-ce_)*[.975,.84]],.006,'57565a','2a2927');spall['var']=.10
    B_=[c for c in B_ if not inside(np.concatenate(c['o']),[sp]).any()]+[spall];F=veins(F,9,5)+F;B_=veins(B_,9,6)+B_
    stain=Noise(77,.045)
    def back(P):
        C=slab(P);d=np.hypot((-P[:,0]-.0)/.17,(P[:,2]-1.70)/.19)-.75*stain(P);t=np.clip(.75-d,0,.7)[:,None]*(P[:,1]>.05)[:,None];return C*(1-t)+lin('3a3a35')*t
    O.box(*SL,z['slab']-.004,3.16,back,.004,.03,.013,.05,{'f':F,'b':B_},(.062,.072),(.04,.10),dsp,far=False)
    ff,fb=((0,-SL[1],0),(1,0,0),(0,0,1),(0,-1,0)),((0,SL[1],0),(-1,0,0),(0,0,1),(0,1,0));O.far_grid(ff,SL[0],.856,3.16,3,7,back);O.far_grid(fb,SL[0],.856,3.16,5,9,back);O.far_glyphs(gl('wang_front',.007,G),ff,G,step=4);O.far_glyphs(gl('wang_back',.004,G),fb,'1c3029',step=5)
    for x in(1,-1):O.quads([[(x*SL[0],-x*SL[1],.856),(x*SL[0],x*SL[1],.856),(x*SL[0],x*SL[1],3.16),(x*SL[0],-x*SL[1],3.16)]],slab,(0,))
    O.quads([[(-SL[0],-SL[1],3.16),(SL[0],-SL[1],3.16),(SL[0],SL[1],3.16),(-SL[0],SL[1],3.16)]],slab,(0,))
    cells=[]
    for k in range(12):   # 12 columns 66 mm apart, 31 rows 44.7 mm apart (counted in the photo); three short columns
        x=.358-.0664*k;a,b=((0,31),)[0] if k<8 else ((0,5),(4,30),(2,29),(0,30))[k-8]
        cells+=[(x,2.385-.0447*i) for i in range(a,b) if not(k in(9,10) and i in(9,10,18,19))]
    O.cells(cells,((0,SL[1],0),(-1,0,0),(0,0,1),(0,1,0)),.0365,'1d1e1d',6,.10)
    # --- plinth with the vertical chisel dressing and the old break on the back
    def scar():
        q=np.array([(-.330,.812),(-.334,.790),(-.325,.768),(-.322,.742),(-.314,.722),(-.296,.711),(-.285,.697),(-.262,.690),(-.250,.679),(-.232,.674),(-.222,.665),(-.205,.664),(-.196,.679),(-.180,.690),(-.176,.704),(-.156,.717),(-.148,.733),(-.128,.744),(-.120,.757),(-.103,.765),(-.098,.780),(-.083,.789),(-.080,.808),(-.105,.822),(-.13,.825),(-.17,.835),(-.20,.830),(-.24,.834),(-.27,.826),(-.305,.826)])+[-.02,0];c=np.array([-.22,.77]);i=c+(q-c)*[.94,.92]
        k=cut([q],[i],lambda p:.004+.011*float(np.clip((.80-p[1])/.13,0,1)),'716f6d','4a4744');k['fill']=.022;return k
    TG=(.034,.05);O.box(*PL,z['pl']-.003,z['slab'],tool,.004,.03,.013,.04,{'b':[scar()]},TG,TG)
    for e,y in((1,-1),(-1,1)):O.tooling(((0,y*PL[1],0),(e,0,0),(0,0,1),(0,y,0)),PL[0]-.01,z['pl']+.008,z['slab']-.008,260,tool,skip=scar()['o'] if y>0 else ())
    for x in(1,-1):O.tooling(((x*PL[0],0,0),(0,x,0),(0,0,1),(x,0,0)),PL[1]-.01,z['pl']+.008,z['slab']-.008,90,tool)
    # --- table with the key pattern (interlocked T: 198 mm repeat, 6 mm grooves)
    def keys(hw):
        zb,zt,u0,u1=.521,.588,.545,.565;K='5f5c56';w=.0062;d=.0042;L=hw-.016;o=[]
        q=lambda a,b:np.array([(-a,b[0]),(a,b[0]),(a,b[1]),(-a,b[1])]);T=[];h=w/2;n=int(L/.0987)
        def H(x,up):   # one T with its foot on the frame line, as a closed outline
            y0,y1=(zt,u0) if up else (zb,u1);s=1 if up else -1;a0,a1=max(x-.079,-L+.012),min(x+.079,L-.012)
            o=[(x-h,y0-s*h*.0),(x-h,y1+s*h),(a0,y1+s*h),(a0,y1-s*h),(a1,y1-s*h),(a1,y1+s*h),(x+h,y1+s*h),(x+h,y0)];i=w*.27;p=[(x-h+i,y0),(x-h+i,y1+s*(h-i)),(a0+i,y1+s*(h-i)),(a0+i,y1-s*(h-i)),(a1-i,y1-s*(h-i)),(a1-i,y1+s*(h-i)),(x+h-i,y1+s*(h-i)),(x+h-i,y0)];return o,p
        for k in range(-n,n+1):
            if abs(k*.0987)<L-.02:
                a,b=H(k*.0987,k%2==0);y=zt if k%2==0 else zb;s=-1 if k%2==0 else 1;a=np.array(a);b=np.array(b);a[[0,-1],1]=y+s*h;b[[0,-1],1]=y+s*(h+w*.27);o.append(cut([a],[b],d,K))
        i=w*.27;o.append(cut([q(L+h,(zb-h,zt+h)),q(L-h,(zb+h,zt-h))],[q(L+h-i,(zb-h+i,zt+h-i)),q(L-h+i,(zb+h-i,zt-h+i))],d,K));return o
    O.box(*TB,z['tb'],z['pl'],tab,.004,.03,.012,.045,{'f':keys(TB[0]),'b':keys(TB[0]),'r':keys(TB[1]),'l':keys(TB[1])},(.05,.05),(.05,.05),dsp)
    O.quads([[(-.61,-.217,z['tb']),(-.61,.217,z['tb']),(.61,.217,z['tb']),(.61,-.217,z['tb'])]],tab)
    # --- waist with the dragons: a sunk line round them, the ornament 3 mm proud
    B0=[l for o,_ in shape('dragonb') for l in o];dr=lambda:[cut(o,i,.0040,'69604f','6f6654') for o,i in shape('dragon')]
    def prd(P):return np.where(inside(np.stack([np.where(P[:,1]<0,P[:,0],-P[:,0]),P[:,2]],1),B0)&(np.abs(P[:,1])>.10),.0032,0)
    O.box(*WA,z['wb']-.01,z['wt']+.01,ochre,.003,.02,.006,.05,{'f':dr(),'b':dr()},(.045,.045),None,prd,faces='fbrl')
    # --- steps and petal mouldings, unrolled along their profile and mitred at the corners
    low=stone('908e8a',.10,51,.25,None,None,(0,.07,.5,'4e473d'),.55,'3a362f',.06);up=stone('989079',.12,61,.2,None,(z['tb'],.03,.3),None,.45,'3a3329',.05,grime=((z['tb']-.02,.03,.6),(z['wt']+.02,.03,.8)));C0=WA[0]-WA[1]
    O.box(.632,.632-C0,-.02,.0275,low,.004,.03,.010,.06,{},(.10,.03),(.3,.3),dsp);O.box(.619,.619-C0,.026,.0545,low,.003,.02,.007,.06,{},(.10,.03),(.3,.3),dsp)
    def band(prof,cnt,q,a,b,col,far_):
        pr=np.array(prof,float);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))];S_=sl[-1];tg=np.gradient(pr,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];nn=np.stack([tg[:,1],-tg[:,0]],1);W=lambda s:np.interp(s,sl,pr[:,0])
        for k,(hd,n) in enumerate(((C0,cnt[0]),(0,cnt[1]),(C0,cnt[0]),(0,cnt[1]))):   # front, right, back, left
            a_=k*math.pi/2;eu=np.array([round(math.cos(a_)),round(math.sin(a_)),0.]);en=np.array([eu[1],-eu[0],0.]);cu=[];du=0 if hd else C0;pet=[]
            def bend(v,h):s=v[:,1];nr=np.interp(s,sl,nn[:,0]);nz=np.interp(s,sl,nn[:,1]);w=W(s)-hd;return eu*v[:,:1]+en*(w+h*nr)[:,None]+np.array([0,0,1.])*(np.interp(s,sl,pr[:,1])+h*nz)[:,None]
            sg=1 if b>a else -1;g_=.0072;hw=q/2-.0078
            for i in range(-1,n+1):
                x=(i-(n-1)/2)*q;lim=lambda s:W(s)-du-.004
                P_=[(-hw,a+(b-sg*.026-a)*k_/5) for k_ in range(5)]+[(-hw,b-sg*.026),(-hw*.93,b-sg*.010),(-hw*.72,b-sg*.002),(-hw*.42,b),(-hw*.14,b-sg*.005),(0,b-sg*.013),(hw*.14,b-sg*.005),(hw*.42,b),(hw*.72,b-sg*.002),(hw*.93,b-sg*.010),(hw,b-sg*.026)]+[(hw,a+(b-sg*.026-a)*k_/5) for k_ in range(4,-1,-1)]
                P_=[(x+u+O.r.normal(0,.0006),s+O.r.normal(0,.0005)) for u,s in P_]
                if i in(-1,n):   # the corner petal runs on round the corner
                    m=1 if i==n else -1;P_=P_ if m>0 else P_[::-1];P_=[p for p in P_[:13] if m*p[0]<lim(p[1])];s_=P_[-1][1] if len(P_)>4 else b;e=(m*lim(b),b)
                    if len(P_)>2 and m*(e[0]-P_[-1][0])>.004:P_.append(e)
                cu.append(line(P_,g_,.0050,'5d594f' if a<b and b>.1 and prof[0][1]<.2 else '675c46','6f6a5f' if prof[0][1]<.2 else '776a50'));pet.append(x)
            pe=np.array(pet)
            def pil(v):
                e=np.abs(v[:,:1]-pe[None]).min(1);t=sst(0,.036,hw-e)*sst(0,.030,sg*(b-v[:,1]));return .0058*t-.0016*(e>hw)
            sv=np.unique(np.r_[sl[np.r_[True,np.diff(sl)>.004]],S_]);lr=np.stack([W(sv)-du,sv],1);out=np.concatenate([lr*[-1,1],lr[::-1]])[::-1]
            O.panel(out,((0,0,0),eu,(0,0,1),en),cu,(.027,.026),pil,col,0,bend)
            j=np.linspace(0,len(pr)-1,4).astype(int);R=lambda i:(eu*(pr[i,0]-du)+en*(pr[i,0]-hd)+[0,0,pr[i,1]],-eu*(pr[i,0]-du)+en*(pr[i,0]-hd)+[0,0,pr[i,1]])
            O.quads([(R(j[m_])[1],R(j[m_])[0],R(j[m_+1])[0],R(j[m_+1])[1]) for m_ in range(3)],col,(0,))
    t=np.linspace(0,1,12);lo=[(WA[0]+.108*math.sin(k*math.pi/2),.0535+.100*math.cos(k*math.pi/2)) for k in t][::-1];lo=[(.612,.0535)]+lo
    L_=sum(math.dist(p,q) for p,q in zip(lo,lo[1:]));band(lo,(10,2),.1008,L_-.004,.018,low,1)
    hi=[(WA[0]+.082*math.sin(k*math.pi/2),.486-.119*math.cos(k*math.pi/2)) for k in t]+[(.592,.4865),(.592,.499)];L2=sum(math.dist(p,q) for p,q in zip(hi[:12],hi[1:12]));band(hi,(9,2),.1115,.004,L2-.010,up,1)
    O.save('mon_wangguowei')
def frame(o,eu,en):return (np.array(o,float),np.array(eu,float),(0,0,1),np.array(en,float))
# =============================================================== 韋杰三 column (三一八斷碑)
def duan():
    O=Out(8);r=O.r
    # sizes from ref/street/韋杰三君死難紀念碑.jpg: eye height 1.60 m, pitch 13 deg (cylinder edges, drum joint, ground points agree within 3 %)
    blk=stone('aeada7',.03,3,.3,None,None,(.05,.05,.35,'55534e'),.30,'4c4b48',.05);mar=stone('d2d2cf',.02,5,.25,None,None,None,.55,'8f9194',.025);kerb=stone('a0a5ab',.06,7,.4,None,None,(0,.06,.35,'4b4a45'),.35,'474744',.06);flo=stone('6f6d69',.10,9,.3,None,None,None,.0,'3c3a36',.10);INK='1b1e1c'
    def g(n):return [cut(o,i,.0045 if n=='duan_a' else .003,INK,None) for o,i in shape(n)]
    O.box(.84,.79,-.02,.05,kerb,.004,.03,.012,.06,{},(.2,.2),(.16,.16),None,0,(0,-.05))
    A_,B_=g('duan_a'),g('duan_b')
    O.box(.62,.62,.045,.49,blk,.005,.03,.014,.06,{'f':A_},(.09,.09),(.10,.10));O.box(.53,.53,.485,.68,blk,.005,.03,.012,.06,{'f':B_},(.09,.07),(.10,.09));O.box(.37,.37,.675,.84,blk,.004,.03,.010,.06,{},(.08,.06),(.08,.08))
    O.cells([(.058*(k-4.5),.770) for k in range(10)],((0,-.37,0),(1,0,0),(0,0,1),(0,-1,0)),.045,INK,6,.09)   # a line of writing stands here behind the flowers: only its place is known
    # faint dressing on the lower half of the big block, as in the photo
    for e,n,h in(((1,0,0),(0,-1,0),.62),((0,1,0),(1,0,0),.62),((-1,0,0),(0,1,0),.62),((0,-1,0),(-1,0,0),.62)):O.tooling(frame(np.array(n)*h,e,n),.60,.06,.29,170,blk,(.02,.05),.0030,k=(.86,.98))
    O.far_glyphs(A_,frame((0,-.62,0),(1,0,0),(0,-1,0)),INK,step=6)
    # --- the column: 20 flutes, drum joint, plain foot with a torus, rough break rising to the back
    R=.275;n=20;Nb=Noise(31,.13);Nf=Noise(32,.055);zt=lambda x,y:2.165+.50*y+.0045*Nb(np.stack([x,y,x*0],1))+.0035*Nf(np.stack([x,y,x*0],1))
    def ring(z,w,dr=0.):
        """points and normals of one flute period set; w 0..1 opens the flutes"""
        P=[];T=2*math.pi/n;c=.447*T*R;d=.019;rho=(c*c+d*d)/(2*d)
        for k in range(n):
            for q in(-1,-.6,-.2,.2,.6,1):s=q*c*max(w,.02);h=(math.sqrt(max(rho*rho-(q*c)**2,0))-(rho-d))*w;a=(k+.5)*T+s/R;P.append(((R-dr-h),a,-q*c/rho*w))
        P=np.array(P);x,y=np.cos(P[:,1]),np.sin(P[:,1]);Q=np.stack([P[:,0]*x,P[:,0]*y],1);m=np.stack([x-P[:,2]*y*-1*-1,y+P[:,2]*x],1);return Q,np.c_[m/np.linalg.norm(m,axis=1)[:,None],np.zeros(len(P))],P[:,1]
    rows=[(.942,0,0)]+[(.942+.045*(1-math.cos(t)),math.sin(t),0) for t in np.linspace(0,math.pi/2,6)[1:]]+[(z,1,0) for z in(1.05,1.10,1.13,1.16,1.1875)]+[(1.1900,1,.004)]+[(z,1,0) for z in(1.1925,1.28,1.38,1.5,1.62,1.74,1.84,1.93)]
    Q1,_,an=ring(0,1);jag=.006*np.clip(Noise(33,.10)(np.c_[Q1,Q1[:,0]*0])-.4,0,2);rim=zt(Q1[:,0],Q1[:,1])-.013-jag;G=[]
    for z,w,dr in rows:q,m,_=ring(z,w,dr);G.append((np.c_[q,np.minimum(z,rim-.03)],m))
    q,m,_=ring(0,1);G.append((np.c_[q,rim],m))
    patch=lambda P:(np.abs(np.arctan2(P[:,0],-P[:,1])-.33-.25*(1.19-P[:,2]))<.075*np.clip((P[:,2]-1.09)/.08,0,1))&(P[:,2]<1.189)&(P[:,2]>1.09)
    def cm(P):C=mar(P);k=np.abs(P[:,2]-1.19)<.0012;C[k]=lin('4d4a45');k=patch(P);C[k]=lin('9b8d78')*r.uniform(.85,1.1,(k.sum(),1));return C
    for (a,na),(b,nb) in zip(G,G[1:]):
        N=len(a);j=np.arange(N);k=(j+1)%N;fil=j%6==5
        for F_ in((a[j],a[k],b[k],na[j],na[k],nb[k]),(a[j],b[k],b[j],na[j],nb[k],nb[j])):
            p=np.stack(F_[:3],1);nn=np.stack(F_[3:],1);fn=np.stack([p[:,0,0]+p[:,1,0],p[:,0,1]+p[:,1,1],np.zeros(N)],1);fn/=np.linalg.norm(fn,axis=1)[:,None];nn[fil]=fn[fil][:,None];O.put(p,nn,cm(p.reshape(-1,3)).reshape(p.shape))
    # broken top: facets
    rg=[G[-1][0]];Rm=np.hypot(Q1[:,0],Q1[:,1])
    for t,m_ in((.965,66),(.88,60),(.79,54),(.69,46),(.59,40),(.48,32),(.37,24),(.25,16),(.12,8)):
        a=np.arange(m_)*2*math.pi/m_+r.uniform(-.03,.03,m_);rr=R*t*r.uniform(.96,1.04,m_);x,y=rr*np.cos(a),rr*np.sin(a);rg.append(np.c_[x,y,zt(x,y)+r.normal(0,.0016,m_)])
    pt=np.concatenate(rg+[[[0,0,2.165]]]);v,_,f,ov,_,_=delaunay_2d_cdt([V(p[:2]) for p in pt],[(i,(i+1)%len(an)) for i in range(len(an))],[],0,1e-7);z=np.array([pt[o[0],2] if o else 2.16 for o in ov]);v=np.c_[np.array([tuple(p) for p in v]),z];f=np.array(f);c=v[f].mean(1);ou=np.append(Q1,Q1[:1],0);f=f[inside(c[:,:2],[Q1])];t=v[f];nz=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2];t[nz<0]=t[nz<0][:,::-1]
    fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);key=np.unique(np.round(t.reshape(-1,3)*1e5).astype(int),axis=0,return_inverse=True)[1].reshape(-1);vn=np.stack([np.bincount(key,np.repeat(fn[:,k],3)) for k in range(3)],1);vn/=np.linalg.norm(vn,axis=1)[:,None];fn/=np.linalg.norm(fn,axis=1)[:,None];nn=vn[key].reshape(-1,3,3)*4+fn[:,None];nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    O.put(t,nn,r.uniform(.90,1.04,(len(t),3,1))*lin('dcdcd9'))
    def lathe_(pr,m,col,lv,cr=30):
        a=np.arange(m+1)*2*math.pi/m;pr=np.array(pr);t=np.diff(pr,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];ns=np.stack([t[:,1],-t[:,0]],1);vn=np.concatenate([ns[:1],ns[:-1]+ns[1:],ns[-1:]]);vn/=np.linalg.norm(vn,axis=1)[:,None]
        for i in range(len(pr)-1):
            n0=vn[i] if vn[i]@ns[i]>math.cos(rad(cr)) else ns[i];n1=vn[i+1] if vn[i+1]@ns[i]>math.cos(rad(cr)) else ns[i];p=lambda j,k:np.stack([pr[k,0]*np.cos(a[j]),pr[k,0]*np.sin(a[j]),np.full(len(j),pr[k,1])],1);w=lambda j,q:np.stack([q[0]*np.cos(a[j]),q[0]*np.sin(a[j]),np.full(len(j),q[1])],1);j=np.arange(m);A,B,C,D=p(j,i),p(j+1,i),p(j+1,i+1),p(j,i+1)
            P=np.concatenate([np.stack([A,B,C],1),np.stack([A,C,D],1)]);N=np.concatenate([np.stack([w(j,n0),w(j+1,n0),w(j+1,n1)],1),np.stack([w(j,n0),w(j+1,n1),w(j,n1)],1)]);k=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-12;O.put(P[k],N[k],col(P[k].reshape(-1,3)).reshape(P[k].shape),lv)
    lathe_([(.300,.84),(.325,.843),(.337,.855),(.340,.870),(.337,.885),(.325,.897),(.305,.900),(.305,.910),(.293,.914),(.284,.922),(.278,.932),(.275,.942)],56,mar,(1,))
    lathe_([(.33,.84),(.33,.90),(.275,.94),(.275,1.5),(.275,2.10)],14,mar,(0,));a=np.arange(14)*2*math.pi/14;x,y=.275*np.cos(a),.275*np.sin(a);T=np.c_[x,y,2.165+.5*y];O.put([[(0,0,2.17),T[i],T[(i+1)%14]] for i in range(14)],None,lin('c3c3c1'),(0,));O.put([[(x[i],y[i],2.05),(x[(i+1)%14],y[(i+1)%14],2.05),T[(i+1)%14]] for i in range(14)]+[[(x[i],y[i],2.05),T[(i+1)%14],T[i]] for i in range(14)],None,lin('b4b5b5'),(0,))
    # --- kerb: four piers, bowed sides and front, straight back; long stones with open joints
    def post(hx,hy,h_,x,y,c=.035):
        O.box(hx,hy,-.02,h_-c,kerb,.004,.05,.012,.06,{},(.12,.10),(.12,.12),None,0,(x,y),'fbrl');k=[(-1,-1),(1,-1),(1,1),(-1,1)];lo=[(x+a*(hx-.004),y+b*(hy-.004),h_-c) for a,b in k];hi=[(x+a*(hx-c),y+b*(hy-c),h_) for a,b in k];O.quads([[lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]] for i in range(4)]+[hi],lambda P:kerb(P)*1.06,(1,0))
    for x in(-1,1):post(.145,.14,.354,x*1.265,-1.49);post(.138,.15,.375,x*1.256,.85)
    def sweep(pts,w,h,joints,lv0=6,b=.006,bi=.028):   # +normal = outside; the inner top edge has the wide chamfer seen in the photo
        """kerb stones along a curve (centre line)"""
        p=spline(np.array(pts,float),25);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];st=sorted(set(np.linspace(0,l[-1],13).tolist()+[l[-1]*j+e for j in joints for e in(-.0035,-.003,.003,.0035)]));q=np.stack([np.interp(st,l,p[:,k]) for k in(0,1)],1);t=np.gradient(p,axis=0);t=np.stack([np.interp(st,l,t[:,k]) for k in(0,1)],1);t/=np.linalg.norm(t,axis=1)[:,None];nr=np.stack([t[:,1],-t[:,0]],1);jo=np.array([any(abs(s-l[-1]*j)<.0032 for j in joints) for s in st]);sec=[(w/2,-.02),(w/2,h-b),(w/2-b,h),(-w/2+bi,h),(-w/2,h-bi),(-w/2,-.02)];sn=[(1,0),(.707,.707),(0,1),(-.707,.707),(-1,0)]
        for i in range(len(st)-1):
            for k in range(5):
                f=lambda i,k:np.r_[q[i]+nr[i]*(sec[k][0]-np.sign(sec[k][0])*.006*jo[i]),sec[k][1]-.006*jo[i]];N_=lambda i:np.r_[nr[i]*sn[k][0],sn[k][1]];P=np.array([f(i,k),f(i,k+1),f(i+1,k+1),f(i+1,k)])[[0,3,2,1]] ;Nn=np.array([N_(i),N_(i+1),N_(i+1),N_(i)]);C=kerb(P)*(1.12 if k in(1,3) else 1)
                if jo[i] and jo[i+1]:C=C*.35
                if np.cross(P[1]-P[0],P[2]-P[0])@Nn[0]<0:P=P[::-1];Nn=Nn[[3,2,1,0]];C=C[::-1]
                O.put([P[[0,1,2]],P[[0,2,3]]],[Nn[[0,1,2]],Nn[[0,2,3]]],[C[[0,1,2]],C[[0,2,3]]])
        for i in range(0,24,lv0):
            i2=min(i+lv0,24)
            for a,c in(((w/2,0),(w/2,h)),((w/2,h),(-w/2,h)),((-w/2,h),(-w/2,0))):
                f=lambda i,k:np.r_[p[i]+unit(np.r_[np.gradient(p,axis=0)[i]][::-1]*[1,-1])*k[0],k[1]];P=np.array([f(i,a),f(i2,a),f(i2,c),f(i,c)]);O.quads([P],kerb,(0,))
    CY=[-1.36,-1.2,-.9,-.57,-.30,.02,.35,.70];CX=[1.262,1.272,1.365,1.430,1.432,1.350,1.280,1.268];O_=lambda y:np.interp(y,CY,CX)+.10
    for x in(-1,1):sweep([(x*a,y) for a,y in zip(CX,CY)][::x],.20,.256,(.62 if x>0 else .38,))
    sweep([(-1.12,-1.49),(-.6,-1.645),(0,-1.70),(.6,-1.645),(1.12,-1.49)],.20,.256,(.33,.67));sweep([(1.118,.845),(0,.845),(-1.118,.845)],.20,.256,(.5,))
    # --- bed of pebbles set in rows
    O.quads([[(-1.4,-1.48,.030),(-.6,-1.62,.030),(.6,-1.62,.030),(1.4,-1.48,.030)],[(-1.4,-1.48,.030),(1.4,-1.48,.030),(1.4,.75,.030),(-1.4,.75,.030)]],flo,(1,0));T=[];N=[];C=[]
    for i,y in enumerate(np.arange(-1.60,.74,.060)):
        for x in np.arange(-1.38,1.39,.068)+(.034 if i%2 else 0):
            x_,y_=x+r.uniform(-.010,.010),y+r.uniform(-.009,.009)
            if (abs(x_)<.87 and y_>-.87) or abs(x_)>O_(y_)-.235 or y_<-1.585+.20*(x_/1.12)**2:continue
            a=r.normal(0,.35);l,w=r.uniform(.020,.029),r.uniform(.010,.015);e=np.array([math.cos(a),math.sin(a)]);q=np.array([-e[1],e[0]]);c=np.array([x_,y_]);g_=[np.r_[c+e*l*math.cos(t)+q*w*math.sin(t),.030] for t in np.arange(6)*math.pi/3+.3];tp=np.r_[c,.030+r.uniform(.008,.014)];co=lin(r.choice(['4c4a47','5b5853','3f4043','6b665d']))*r.uniform(.8,1.15)
            for k in range(6):o=np.r_[(g_[k][:2]+g_[(k+1)%6][:2])/2-c,0];o=unit(o);T.append([g_[k],g_[(k+1)%6],tp]);N.append([unit(o+[0,0,.35]),unit(o+[0,0,.35]),(0,0,1)]);C.append([co*.8,co*.8,co*1.2])
    O.put(T,np.array(N),np.array(C))
    # --- explanation stone in front: sloping slab, green lettering; the text itself is not reproduced
    lab=stone('e6e4dd',.012,13,.3,None,None,None,.08,'a5a39c',.015);k0={l:len(O.T[l]) for l in(1,0)};hy=.225;c_=[dict(cut([mv(l,0,0) for l in o],[mv(l,0,0) for l in i],.003,'1c1c1c','2a2a29')) for o,i in shape('duan_c')];yc=-2.09
    for c in c_:
        for k in 'oi':c[k]=[l*[1,1]-[0,.225+.0] for l in c[k]]
    O.box(.275,hy,-.02,.120,lab,.004,.12,.012,.035,{'t':c_},(.08,.07),(.055,.055),None,0,(0,yc))
    f1=((0,yc,.120),(1,0,0),(0,1,0),(0,0,1))
    O.box(.305,.262,-.02,.010,stone('8b8982',.05,15,.2),.003,.05,.010,.05,{},(.2,.2),(.2,.2),None,0,(0,yc))
    O.cells([(.119-.0382*k,.170-.034*i) for k in range(9) for i in range((1,0,0,0,1,0,0,0,0)[k],(11,11,11,7,10,11,11,11,11)[k])],f1,.0295,'1c1c1c',6,.11)
    sl=math.tan(rad(16.5))
    for l in(1,0):
        for q in range(k0[l],len(O.T[l])):
            p,nn,c=O.T[l][q];p=p.copy();k=np.clip(p[...,2]/.120,0,1);d=(p[...,1]-yc+hy);zt_=1/.120;J33=1+sl*d*zt_*(p[...,2]>0);J32=sl*k;p[...,2]+=sl*d*k;nn=np.array(np.broadcast_to(nn,p.shape));nz=nn[...,2]/J33;nn=np.stack([nn[...,0],nn[...,1]-J32*nz,nz],-1);nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-9);O.T[l][q]=(p,nn,c)
    O.save('mon_318')
# =============================================================== replica of the 西南聯大 stele in its white frame
def lianda():
    O=Out(4);r=O.r;h=1.05;H=3.98;b=.005
    # ref/sculpt/mon_lianda_front.jpg, mon_lianda_left.jpg, ref/monuments/國立西南聯合大學紀念碑2.jpg (back); camera solves, width 2.10
    white=stone('e1e0d7',.018,3,.6,None,(H,.10,.10),(0,.16,.22,'8d8a80'),.05,'8c8b84',.012);inn=stone('e1e0d7',.012,5,.6,None,None,None,.03,'8c8b84',.008);seat=stone('c4c1b6',.03,6,.4,None,None,None,.06,'8c8b84',.02);blk=stone('14171c',.06,7,.5,None,None,None,0,'0c0d0e',.04);GD='a88a48';GW='56451f';GM='c4a55c'
    X=lambda f:np.array(f,float)
    def P4(q,col=inn,n=None,lv=(1,)):
        """plane quad split for the colours, turned towards n"""
        q=X(q);nn=np.cross(q[1]-q[0],q[2]-q[0]);q=q[::-1] if nn@X(n)<0 else q;a=max(1,int(np.linalg.norm(q[1]-q[0])/.5));c=max(1,int(np.linalg.norm(q[3]-q[0])/.5));p=lambda i,j:(q[0]*(1-i/a)+q[1]*i/a)*(1-j/c)+(q[3]*(1-i/a)+q[2]*i/a)*j/c;O.quads([(p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)) for i in range(a) for j in range(c)],col,(1,));O.quads([q],col,(0,))
    TX={'lianda_head':[],'lianda_names':[]};oL=.155;op=np.array([(-h+oL,0),(-h+oL,3.45),(-.60,3.45),(-.60,3.72),(.60,3.72),(.60,3.45),(h-oL,3.45),(h-oL,0)])
    def streaks(fr,hw,n,gap=0):   # rain streaks from the coping
        o,eu,ev,en=(X(v) for v in fr);u=np.r_[r.uniform(-hw,hw,n),hw*r.choice([-1,1])*r.uniform(.55,.95,n//2)];T=[];C=[]
        for u_ in u:
            l=r.uniform(.06,.75)*r.random()+.05;l=min(l,.24) if gap and abs(u_)<.62 else l;w=r.uniform(.0015,.0045);p=lambda a,z:o+eu*a+ev*z+en*.0008;T.append([p(u_-w,H-.012),p(u_,H-l),p(u_+w,H-.012)]);c_=lin(r.choice(['a9a9a2','b8b8b0','c4c3bb']));C.append([c_,lin('d6d5cc'),c_])
        O.put(T,np.tile(en,(len(T),3,1)),C)
    for s in(1,-1):   # s=1 front (-y): the long inscription; s=-1 back: the names. The two sides are the same frame turned round
        E=X((s,0,0));N_=X((0,-s,0));at=lambda x,y,z:E*x+N_*(-y)+X((0,0,z));fr=(N_*h,E,(0,0,1),N_)
        out=np.concatenate([[(-h+b,0)],op,[(h-b,0),(h-b,H-b),(-h+b,H-b)]])
        O.panel(out,fr,(),(.16,.20),None,white,edge=.0);O.quads([[at(*q) for q in c] for c in(((-h,-h,0),(-h+oL,-h,0),(-h+oL,-h,H),(-h,-h,H)),((h-oL,-h,0),(h,-h,0),(h,-h,H),(h-oL,-h,H)),((-h+oL,-h,3.45),(h-oL,-h,3.45),(h-oL,-h,H),(-h+oL,-h,H)))],white,(0,))
        streaks(fr,1.0,10,1)
        yj,yw,xi=-h+.32,-h+.81,h-oL;xp=h-.30
        for m in(-1,1):
            P4([at(m*xi,-h,0),at(m*xi,yj,0),at(m*xi,yj,3.45),at(m*xi,-h,3.45)],n=E*-m);P4([at(m*xi,yj,.475),at(m*xp,yj,.475),at(m*xp,yj,3.45),at(m*xi,yj,3.45)],n=N_);P4([at(m*xp,yj,.475),at(m*xp,yw,.475),at(m*xp,yw,3.45),at(m*xp,yj,3.45)],n=E*-m)
            P4([at(m*xi,-h,3.45),at(m*.60,-h,3.45),at(m*.60,yj,3.45),at(m*xi,yj,3.45)],n=(0,0,-1));O.quads([[at(m*.60,y0,z0),at(m*.60,y1,z0),at(m*.60,y1,z1),at(m*.60,y0,z1)][::(-1 if (m*s>0)==(s>0) else 1)] for y0,y1,z0,z1 in((-h,-h+.148,3.45,3.72),(-h+.148,yj,3.45,3.57))],inn,(1,0))
        P4([at(-xp,yj,3.45),at(xp,yj,3.45),at(xp,yw,3.45),at(-xp,yw,3.45)],n=(0,0,-1))
        for (y0,z0),(y1,z1),n in(((yj,3.45),(yj,3.57),N_),((yj,3.57),(-h+.148,3.57),X((0,0,-1))),((-h+.148,3.57),(-h+.148,3.72),N_),((-h+.148,3.72),(-h,3.72),X((0,0,-1)))):P4([at(-.6,y0,z0),at(.6,y0,z0),at(.6,y1,z1),at(-.6,y1,z1)],n=n)
        # seat with its shadow gap
        yf=-h+.028;P4([at(-xi,yf,0),at(xi,yf,0),at(xi,yf,.232),at(-xi,yf,.232)],white,N_);P4([at(-xi,yf,.246),at(xi,yf,.246),at(xi,yf,.471),at(-xi,yf,.471)],white,N_);P4([at(-xi,yf,.471),at(xi,yf,.471),at(xi,yf+.004,.475),at(-xi,yf+.004,.475)],seat,N_+X((0,0,1)))
        P4([at(-xi,yf+.03,.230),at(xi,yf+.03,.230),at(xi,yf+.03,.248),at(-xi,yf+.03,.248)],lambda P:np.tile(lin('24241f'),(len(P),1)),N_);P4([at(-xi,yf,.232),at(xi,yf,.232),at(xi,yf+.03,.232),at(-xi,yf+.03,.232)],seat,(0,0,1));P4([at(-xi,yf+.004,.475),at(xi,yf+.004,.475),at(xi,yw+.03,.475),at(-xi,yw+.03,.475)],seat,(0,0,1))
        # back wall cut out for the round-topped stone
        a=np.linspace(0,math.pi,33);ar=np.stack([.572*np.cos(a),2.655+.545*np.sin(a)],1);ol=np.concatenate([[(.418,.475),(.418,2.655)],ar,[(-.418,2.655),(-.418,.475)]]);wl=np.concatenate([[(-xp,.475),(-xp,3.45),(xp,3.45),(xp,.475)][::-1],ol[::-1][:0]]) if 0 else np.concatenate([[(.418,.475),(xp,.475),(xp,3.45),(-xp,3.45),(-xp,.475)],ol[::-1][:-1]])
        fw=(N_*-yw,E,(0,0,1),N_);fs=(N_*-(yw+.03),E,(0,0,1),N_);O.panel(wl,fw,(),(.25,.3),None,inn);q=np.array([[at(p[0],yw,p[1]),at(k[0],yw,k[1]),at(k[0],yw+.03,k[1]),at(p[0],yw+.03,p[1])] for p,k in zip(ol,ol[1:])]);O.quads(q,inn)
        O.quads([[at(-xp,yw,.475),at(xp,yw,.475),at(xp,yw,3.45),at(-xp,yw,3.45)]],inn,(0,));kk=np.array([at(p[0],yw-.004,p[1]) for p in np.concatenate([ol[:2],ol[2:-2][::4],ol[-2:]])]);cc=at(0,yw-.004,2.0);O.put([[cc,kk[i],kk[(i+1)%len(kk)]] for i in range(len(kk))],None,lin('14171c'),(0,))
        nm='lianda_head' if s>0 else 'lianda_names';cu=[cut(o,i,.0042 if s>0 else .0030,GD,GW) for o,i in shape(nm)];O.panel(ol,fs,cu,(.13,.16),None,blk);O.far_glyphs(cu,(N_*-(yw-.005),E,(0,0,1),N_),GD,.0,7)
        O.quads([[at(-.418,yw+.03,2.628),at(.418,yw+.03,2.628),at(.418,yw+.0288,2.632),at(-.418,yw+.0288,2.632)]],lambda P:np.tile(lin('2e3134'),(len(P),1)))   # joint between head and body
        r.shuffle([0])
        if s>0:   # 20 columns 33.6 mm apart, 67 rows 28.2 mm apart; a short title column on the right, its lower part signed
            ce=[(.320-.0336*k,2.603-.0282*i) for k in range(20) for i in range(67) if not(k==0 and 9<i<37) and not(k==19 and i>47)];O.cells(ce,fs,.0225,GM,3,.13)
            O.far_grid((N_*-(yw-.005),E,(0,0,1),N_),.33,.70,2.57,8,1,lambda P:np.tile(lin('1f1d18'),(len(P),1)))
        else:     # names: 27 bands of short columns
            ce=[(.372-.0276*k,2.588-.0768*j-.0205*i) for j in range(27) for k in range(28) for i in range(3) if r.random()>(.03,.03,.35)[i]];O.cells(ce,fs,.0175,GM,2,.15)
    # --- the sides: tall slot, black plate standing in it
    for m in(-1,1):
        N_=X((m,0,0));E=X((0,m,0));at=lambda u,d,z:N_*(h-d)+E*u+X((0,0,z));fr=(N_*h,E,(0,0,1),N_);sl=np.array([(-.32,.45),(.32,.45),(.32,3.43),(-.32,3.43)]);c=cut([sl],[],0);O.panel([(-h+b,0),(h-b,0),(h-b,H-b),(-h+b,H-b)],fr,[dict(o=[sl],i=[sl*.9999+[0,.0002]],d=.13,floor=None,wall=None,clear=1)] if 0 else [],(.3,.3),None,white) if 0 else None
        ring_=[((-h+b,0),(h-b,0),(h-b,.45),(-h+b,.45)),((-h+b,.45),(-.32,.45),(-.32,3.43),(-h+b,3.43)),((.32,.45),(h-b,.45),(h-b,3.43),(.32,3.43)),((-h+b,3.43),(h-b,3.43),(h-b,H-b),(-h+b,H-b))]
        for q in ring_:P4([at(u,0,z) for u,z in q],white,N_)
        streaks(fr,1.0,13)
        P4([at(-.32,.13,.45),at(.32,.13,.45),at(.32,.13,3.43),at(-.32,.13,3.43)],inn,N_)
        for (a_,b_),n in zip(((sl[0],sl[1]),(sl[1],sl[2]),(sl[2],sl[3]),(sl[3],sl[0])),(X((0,0,1)),-E,X((0,0,-1)),E)):P4([at(a_[0],0,a_[1]),at(b_[0],0,b_[1]),at(b_[0],.13,b_[1]),at(a_[0],.13,a_[1])],inn,n)
        w,z0,z1,d0=.2375,.66,3.0,.075;e=.003;fp=(N_*(h-d0),E,(0,0,1),N_)
        cu=[cut(o,i,.0032,GD,GW) for o,i in shape('motto')] if m<0 else [];pl=[(-w+e,z0+e),(w-e,z0+e),(w-e,z1-e),(-w+e,z1-e)];O.panel(pl,fp,cu,(.12,.18),None,blk);P4([at(-w,d0-.001,z0),at(w,d0-.001,z0),at(w,d0-.001,z1),at(-w,d0-.001,z1)],blk,N_) if 0 else O.quads([[at(-w,d0,z0),at(w,d0,z0),at(w,d0,z1),at(-w,d0,z1)][::1]],blk,(0,))
        k=[(-w,z0),(w,z0),(w,z1),(-w,z1)]
        for i in range(4):
            (a0,b0),(a1,b1)=k[i],k[(i+1)%4];(c0,g0),(c1,g1)=pl[i],pl[(i+1)%4];n=E*np.sign(a0+a1)*(abs(a0+a1)>.1)+X((0,0,np.sign(b0+b1-3.66)*(abs(a0+a1)<.1)));O.quads([[at(c0,d0,g0),at(a0,d0+e,b0),at(a1,d0+e,b1),at(c1,d0,g1)]],lambda P:np.tile(lin('3a3e42'),(len(P),1)));P4([at(a0,d0+e,b0),at(a1,d0+e,b1),at(a1,.13,b1),at(a0,.13,b0)],blk,n)
        if m<0:O.far_glyphs(cu,(N_*(h-d0+.004),E,(0,0,1),N_),GD,.0,7)
        else:O.cells([(.19-.0345*k,2.90-.0345*i) for k in range(12) for i in range(62) if not(k==0 and i>18) and not(k==11 and i<44)],fp,.026,GM,3,.12)
    # bevels: four upright arrises, top, coping
    for sx,sy in((1,1),(1,-1),(-1,1),(-1,-1)):
        q=[(sx*h,sy*(h-b)),(sx*(h-b),sy*h)];P4([(*q[0],0),(*q[1],0),(*q[1],H-b),(*q[0],H-b)],white,(sx,sy,0));O.put([[(sx*h,sy*(h-b),H-b),(sx*(h-b),sy*h,H-b),(sx*(h-b),sy*(h-b),H)][::(1 if sx*sy>0 else -1)]],None,white(X([(sx*h,sy*h,H)]))[0])
    k=h-b;P4([(-k,-h,H-b),(k,-h,H-b),(k,-k,H),(-k,-k,H)],white,(0,-1,1));P4([(-k,h,H-b),(k,h,H-b),(k,k,H),(-k,k,H)],white,(0,1,1));P4([(-h,-k,H-b),(-h,k,H-b),(-k,k,H),(-k,-k,H)],white,(-1,0,1));P4([(h,-k,H-b),(h,k,H-b),(k,k,H),(k,-k,H)],white,(1,0,1));P4([(-k,-k,H),(k,-k,H),(k,k,H),(-k,k,H)],white,(0,0,1))
    # rusty steel plate, 4.70 m across, in sectors
    n1,n2=Noise(41,1.1),Noise(42,.16)
    def rust(P):
        g=n1(P)*.6+n2(P)*.4;C=lin('3d312b')*(1+.05*g)[:,None];d=np.hypot((P[:,0]+1.62)/.50,(P[:,1]+.05)/.56);t=np.clip(1.25-d+.12*n2(P),0,.9)[:,None];return C*(1-t)+lin('6e5c44')*t
    R=2.35;zt=.008;jo=[-105,-15,75,165]
    for lv,na,rs in((1,72,(0,.7,1.0,1.2,1.4,1.6,1.8,2.0,2.2,R-.004)),(0,20,(0,R))):
        a=np.arange(na+1)*2*math.pi/na;p=lambda i,q:(q*math.cos(a[i]),q*math.sin(a[i]),zt)
        O.quads([(p(i,q0),p(i,q1),p(i+1,q1),p(i+1,q0)) for i in range(na) for q0,q1 in zip(rs,rs[1:]) if q0>0],rust,(lv,)) if len(rs)>2 else None;O.quads([((R*math.cos(a[i]),R*math.sin(a[i]),-.01),(R*math.cos(a[i+1]),R*math.sin(a[i+1]),-.01),(rs[-1]*math.cos(a[i+1]),rs[-1]*math.sin(a[i+1]),zt),(rs[-1]*math.cos(a[i]),rs[-1]*math.sin(a[i]),zt)) for i in range(na)],rust,(lv,))
        t=[[(0,0,zt),p(i,rs[1]),p(i+1,rs[1])] for i in range(na)];O.put(t,None,rust(X(t).reshape(-1,3)).reshape(-1,3,3),(lv,))
    for g in jo:u=X((math.cos(rad(g)),math.sin(rad(g)),0));v=X((-u[1],u[0],0))*.004;z=X((0,0,zt+.0010));O.quads([[u*.9-v+z,u*2.345-v+z,u*2.345+v+z,u*.9+v+z]],lambda P:np.tile(lin('1f1815'),(len(P),1)))
    O.save('mon_lianda')
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];[globals()[{'318':'duan'}.get(k,k)]() for k in a if k!='draft']
