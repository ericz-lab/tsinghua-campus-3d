"""Crisp ornament for sc_sundial.py and sc_ding.py: everything is built on its final triangles, along its own feature lines, instead of being reduced from a dense field.
Soup collects triangles with a colour per corner; finish() gives every corner the area-weighted normal of the neighbours within the crease angle, so arrises stay sharp and ribbons stay round. save2() writes the same npz as sckit.save."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit
nr=np.array
FLAT=[(-1,0,0),(-.90,.80,0),(-.68,1,0),(.68,1,0),(.90,.80,0),(1,0,0)]
ROUND=[(-1,0,0),(-.80,.66,0),(-.36,1,0),(.36,1,0),(.80,.66,0),(1,0,0)]
SOFT=[(-1,0,0),(-.66,.82,0),(0,1,0),(.66,.82,0),(1,0,0)]
RIB2=[(-1,0,0),(-.84,.86,0),(-.42,1,0),(0,.52,1),(.42,1,0),(.84,.86,0),(1,0,0)]
RIB3=[(-1,0,0),(-.86,.80,0),(-.60,1,0),(-.33,.50,1),(0,1.04,0),(.33,.50,1),(.60,1,0),(.86,.80,0),(1,0,0)]
def col3(c):return lin(c) if isinstance(c,str) else np.asarray(c,float)
class Soup:
    def __init__(s,crease=42):s.T=[];s.C=[];s.cr=crease;s.tag=[]
    def tri(s,P,F,C,flip=False,tag=0):
        """P (n,3), F (m,3), C hex | (3,) | per point (n,3)"""
        P=np.asarray(P,float);F=np.asarray(F,int).reshape(-1,3);F=F[:,::-1] if flip else F;C=col3(C);s.T.append(P[F]);s.C.append(C[F] if C.ndim==2 else np.broadcast_to(C,(len(F),3,3)).copy());s.tag.append(np.full(len(F),tag));return s
    def grid(s,G,C,closed=False,flip=False,tag=0):
        """G (n,m,3): rows n, columns m; outside = left of (row direction x column direction)"""
        n,m=G.shape[:2];i=np.arange(n*m).reshape(n,m);j=np.roll(i,-1,1) if closed else i[:,1:];i=i if closed else i[:,:-1];a,b,c,d=i[:-1],j[:-1],j[1:],i[1:];F=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]);C=col3(C);return s.tri(G.reshape(-1,3),F,C.reshape(-1,3) if C.ndim==3 else C,flip,tag)
    def hard(s,b,col,cut=.10,tag=0):
        p,n,c=Hard(b,col,cut).tris();s.T.append(p);s.C.append(np.repeat(c[:,None],3,1));s.tag.append(np.full(len(p),tag));return s
    def n(s):return sum(len(t) for t in s.T)
    def all(s):
        T=np.concatenate(s.T);C=np.concatenate(s.C);g=np.concatenate(s.tag);k=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-10;s.T=[T[k]];s.C=[C[k]];s.tag=[g[k]];return s
    def finish(s):
        s.all();T,C=s.T[0],s.C[0];m=len(T);fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(fn,axis=1);un_=fn/ar[:,None];q=np.round(T.reshape(-1,3)/2e-5).astype(np.int64);_,v=np.unique(q,axis=0,return_inverse=True);v=v.ravel()
        o=np.argsort(v,kind='stable');vs=v[o];st=np.r_[0,np.where(np.diff(vs))[0]+1];ct=np.diff(np.r_[st,len(vs)]);f=np.repeat(np.arange(m),3)[o];N=np.zeros((3*m,3));cc=math.cos(rad(s.cr))
        for k in np.unique(ct):
            i=st[ct==k][:,None]+np.arange(k);g=f[i];A_=un_[g];w=(np.einsum('nic,njc->nij',A_,A_)>cc);N[o[i]]=np.einsum('nij,njc->nic',w.astype(float),fn[g])
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);P=T.reshape(-1,3);K=C.reshape(-1,3);key=np.c_[v,np.round(N*200).astype(np.int64),np.round(K*500).astype(np.int64)];_,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True);F=b.ravel().reshape(-1,3);g=np.sort(F,1);ok=(g[:,0]<g[:,1])&(g[:,1]<g[:,2]);_,i=np.unique(g,axis=0,return_index=True);u=np.zeros(len(F),bool);u[i]=1;F=F[ok&u];v,F=np.unique(F,return_inverse=True);a=a[v];return P[a],N[a],K[a],F.reshape(-1,3)      # no collapsed or double triangles: Blender crashes on them
def resample(p,step,sm=True,lo=3):
    p=np.asarray(p,float);L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();return spline(p,max(lo,int(L/step)+1)) if sm else p
def sweep(S,at,path,w,d,prof,col,dark=None,mir=1,sm=True,step=.012,closed=False,fade=None,sink=.004,tag=0,ends=True):
    """ribbon with cross-section prof [(x -1..1, height 0..1, groove 0/1)] along path (u,z) on the surface at(u,z,d)->points; w half width, d height (lists run along it); fade: list 0..1, how deep the grooves are"""
    p=resample(path,step,sm);n=len(p);t=np.linspace(0,1,n);it=lambda y:np.interp(t,np.linspace(0,1,np.size(y)),np.atleast_1d(y).astype(float));W,Dd,G=it(w),it(d),it(1. if fade is None else fade)
    e=np.diff(np.vstack([p[-1:],p,p[:1]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]),axis=0);e/=np.maximum(np.linalg.norm(e,axis=1)[:,None],1e-12);a,b=e[:-1],e[1:];tg=a+b;tg/=np.maximum(np.linalg.norm(tg,axis=1)[:,None],1e-9);nn=np.stack([-tg[:,1],tg[:,0]],1);k=1/np.clip(np.einsum('ij,ij->i',nn,np.stack([-a[:,1],a[:,0]],1)),.55,1)
    pr=np.asarray(prof,float);x=pr[:,0][None]*(W*k)[:,None];h=pr[:,1][None]+(1-pr[:,1][None])*pr[:,2][None]*(1-G[:,None])*.96;hh=h*Dd[:,None];hh=np.where(pr[:,1][None]==0,-sink,hh)
    if ends and not closed:hh[[0,-1]]=np.where(pr[:,1][None]==0,-sink,-sink*.5)
    U=(p[:,0][:,None]+nn[:,0][:,None]*x)*mir;Z=p[:,1][:,None]+nn[:,1][:,None]*x;P=at(U,Z,hh);c=np.broadcast_to(col3(col),P.shape).copy()
    if dark is not None:c=c+(col3(dark)-c)*(np.maximum(pr[:,2][None]*G[:,None],(pr[:,1][None]==0)*.8))[:,:,None]
    if closed:P=np.concatenate([P,P[:1]]);c=np.concatenate([c,c[:1]])
    S.grid(P,c,flip=mir>0,tag=tag);return p
def dome(S,at,c,r,h,col,seg=12,rings=3,mir=1,rot=0.,base=0.,ribs=0,dark=None,tag=0,full=False):
    """round boss (ellipse r=(a,b)) of height h on the surface"""
    a=np.linspace(0,2*math.pi,seg,endpoint=False);t=np.linspace(0,1,rings+1)[:-1];k=np.cos(t*math.pi/2);y=np.sin(t*math.pi/2)
    if full:k=np.r_[.80,k];y=np.r_[-.55,y]      # a ball: narrower where it leaves the ground
    else:k=np.r_[k[0],k];y=np.r_[-.25,y]
    x_,z_=np.outer(k,np.cos(a))*r[0],np.outer(k,np.sin(a))*r[1];H=np.outer(y,np.ones(seg))*h+base
    c_=np.broadcast_to(col3(col),H.shape+(3,)).copy()
    if ribs:g=np.abs(np.cos(a*ribs/2))[None]**6*(k[:,None]>.2);H=H-.10*h*g*(y[:,None]>-.1);c_=c_+(col3(dark or col)-c_)*(.5*g[:,:,None])
    u=x_*math.cos(rot)-z_*math.sin(rot);v=x_*math.sin(rot)+z_*math.cos(rot);P=at((c[0]+u)*mir,c[1]+v,H);top=at(nr([c[0]*mir]),nr([c[1]]),nr([base+h]));i=np.arange(seg);P2=np.concatenate([P[-1],top]);S.grid(P,c_,closed=True,flip=mir<0,tag=tag);S.tri(P2,np.stack([i,(i+1)%seg,np.full(seg,seg)],1),np.concatenate([c_[-1],c_[-1][:1]]),flip=mir<0,tag=tag)
def lathe_(S,prof,seg,col,R=None,at=(0,0,0),tip=None,tag=0):
    """prof [(r,z[,hex])] bottom outside to top; tip: height of the point that closes it"""
    a=np.linspace(0,2*math.pi,seg,endpoint=False);P=np.stack([np.stack([p[0]*np.cos(a),p[0]*np.sin(a),np.full(seg,p[1])],1) for p in prof]);C=np.stack([np.broadcast_to(col3(p[2] if len(p)>2 else col),(seg,3)) for p in prof]);P=P@(np.eye(3) if R is None else np.asarray(R,float)).T+nr(at,float);S.grid(P,C,closed=True,tag=tag)
    if tip is not None:t=(np.eye(3) if R is None else np.asarray(R,float))@nr([0,0,tip])+nr(at,float);S.tri(np.vstack([P[-1],t]),[(i,(i+1)%seg,seg) for i in range(seg)],np.vstack([C[-1],C[-1][:1]]),tag=tag)
def cring(prof,cham,cols,crown=None,ncor=1):
    """square body walked along prof (h,z) with cut corners: returns rows (n,m,3) going round once (closed). cols = shares -1..1 across a face"""
    prof=np.asarray(prof,float);h,z=prof.T;c=np.broadcast_to(np.asarray(cham,float),h.shape);ue=h-c;s=np.asarray(cols,float);o=[]
    for r in range(4):
        X=np.stack([ue[:,None]*s,np.repeat(-h[:,None],len(s),1),np.repeat(z[:,None],len(s),1)],-1);w=np.linspace(0,1,ncor+1)[1:-1]
        if len(w):a=np.stack([ue,-h,z],1)[:,None];b=np.stack([h,-ue,z],1)[:,None];q=a+(b-a)*w[None,:,None];q=q+((crown(z) if crown else 0*z)[:,None]*(4*w*(1-w))**.5)[:,:,None]*nr([math.sqrt(.5),-math.sqrt(.5),0]);X=np.concatenate([X,q],1)
        o.append(X@Rz(90*r).astype(float).T)
    return np.concatenate(o,1)
def save2(name,near,far,ao=.60,ao_r=.18,keep=None):
    """near: [(Soup, None = occlusion by rays | number = fixed share of light, for grounds whose corners lie under the ornament)], far: Soup"""
    out={};A0=None
    for lv,S in((1,near),(0,far)):
        if lv:
            q=[x.finish() for x,_ in S];o=np.cumsum([0]+[len(x[0]) for x in q]);fx=np.concatenate([np.full(len(x[0]),np.nan if a is None else a) for x,(_,a) in zip(q,S)]);P,N,C=(np.concatenate([x[k] for x in q]) for k in(0,1,2));F=np.concatenate([x[3]+i for x,i in zip(q,o)])
            k=P[:,2].min()-.001;t=BVHTree.FromPolygons(P.tolist()+[(-9,-9,k),(9,-9,k),(9,9,k),(-9,9,k)],F.tolist()+[(len(P),len(P)+1,len(P)+2),(len(P),len(P)+2,len(P)+3)]);a_=fx.copy();i=np.isnan(fx);a_[i]=np.maximum(sckit._ao(P[i],N[i],t,ao_r),.25);A0=(P,a_)
        else:
            P,N,C,F=S.finish();kd=KDTree(len(A0[0]));[kd.insert(v,i) for i,v in enumerate(A0[0])];kd.balance();a_=np.array([np.mean([A0[1][j] for _,j,_ in kd.find_n(v,8)]) for v in P])
        C=np.clip(C*(1-ao*(1-a_))[:,None],0,1);out.update({f'P{lv}':P.astype('f4'),f'N{lv}':N.astype('f4'),f'C{lv}':C.astype('f4'),f'F{lv}':F.astype('i4')});print('  SAVE',name,'lod',lv,len(F),'tris',len(P),'points, box',P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),flush=True)
    f=DIR+name+('_draft' if DRAFT else '')+'.npz';np.savez_compressed(f,**out);print('SAVED',name,round(os.path.getsize(f)/1e6,2),'MB',round(time.time()-t0,1),'s',flush=True)
