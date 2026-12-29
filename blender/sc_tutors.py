"""國學院四大導師 (李鹤, bronze group, 人文社科圖書館 south lawn), from the left 梁啟超 趙元任 王國維 陳寅恪: shared drawing frame, granite block, plate, wall, and the merge.
blender -b -P blender/sc_tutors.py -- merge   takes data/sculpt/mon_tutors_t1..t4.npz as they are (figures 1, 2: sc_tutors_a.py; 3, 4: sc_tutors_b.py), adds block, plate and wall -> mon_tutors.npz
Measured in the photo mon_tutors3_full.jpg (f 3378 px): crop 1380x1040+1300+1000 at 1100 px = the u,v used here. Every figure is built life size with (u,v) as its drawing (K m per px), then scaled by S and set on the plate. See research/sc_zhu_tutors.md"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
import sckit as SK
_red=SK.reduce_
def even(P,F,n,keep=None):
    """keep as in the kit, but as a little noise before the collapse (denser where there is more), then back to the surface: the vertex group way cannot get below the kept part"""
    if len(F)<=n or n<2500:return _red(P,F,n)
    N=SK._normals(P,F);h=np.sqrt(np.mean(np.linalg.norm(P[F[:,0]]-P[F[:,1]],axis=1)**2));p,f=_red(P+N*(np.random.default_rng(1).normal(size=len(P))*h*.16*(1 if keep is None else keep))[:,None],F,n);t=BVHTree.FromPolygons(P.tolist(),F.tolist());return np.array([tuple(t.find_nearest(V(q))[0]) for q in p]),f
ip=lambda z,zs,vs:np.interp(z,zs,vs).astype(np.float32)
K=.002283;PZ=.57
class Fig:
    """drawing frame of one figure: uc,vf = the pixel of its foot point"""
    def __init__(s,uc,vf,S,at):s.uc,s.vf,s.S,s.at=uc,vf,S,at
    def x(s,u):return (u-s.uc)*K
    def z(s,v):return (s.vf-v)*K
    def p(s,u,v,y=0.):return np.array([(u-s.uc)*K,y,(s.vf-v)*K])
    def L(s,pts):return np.array([s.p(*q) for q in pts])
F1=Fig(160,812,1.124,(-1.168,-.23));F2=Fig(395,795,1.196,(-.527,.21));F3=Fig(615,803,1.168,(.074,.03));F4=Fig(922,795,1.188,(.912,.16))
def shell(P,rows,n=2.35):
    """cloth tube: rows (z, half width, half depth, cx, cy)"""
    R=np.array(sorted(rows));x,y,z=P.T;hw,hd,cx,cy=(ip(z,R[:,0],R[:,i]) for i in(1,2,3,4));u,v=np.abs(x-cx)/hw,np.abs(y-cy)/hd;a=(u**n+v**n)**(1/n);return (a-1)*np.minimum(hw,hd)*.93
_c=np.random.default_rng(77);JT=_c.uniform(0,1,(4096,3)).astype(np.float32);DT=_c.normal(size=(4096,3));DT=(DT/np.linalg.norm(DT,axis=1)[:,None]).astype(np.float32)
def block():
    """long split granite block: flat top with a ragged arris, front leaning out to the foot in slanting buttresses, broken at every size from 1 to 8 cm, pits near the foot"""
    from sc_tutors_a import chips
    f32=np.float32;W=[Noise(5+i,.55) for i in range(3)];w2=[Noise(15+i,.13) for i in range(3)];nb,nc,nd=Noise(31,(.24,.30,1.6)),Noise(32,(.12,.15,.42)),Noise(33,(.10,.10,.055));ne,nf=Noise(34,.045),Noise(35,(.30,.30,.10));ng=Noise(36,.40)
    pl=[(-1.93,-.555),(-1.2,-.60),(.3,-.585),(1.2,-.605),(1.70,-.55),(1.77,.50),(1.58,.84),(-1.45,.86),(-1.74,.60)]
    def f(P):
        x,y,z=P.T;q=(P+.035*np.stack([n(P) for n in W],1)+.010*np.stack([n(P) for n in w2],1)).astype(f32);s=q.copy();s[:,0]=q[:,0]-.55*q[:,2]*np.sign(.5-0*x);h=np.clip(z/.48,0,1.05)
        lean=(.10+.05*ng(P*A(1,1,0)))*(1-h)**1.2-.03*h+sst(-1.55,-1.95,x)*(.10-.20*h)
        rd=lambda n,p:1-2*np.abs(np.clip(n(p),-1.2,1.2))          # ridged: sharp crests, broad troughs
        k=.032*rd(nb,s)*(1.15-.55*h)+.021*rd(nc,s)+.012*rd(nd,q)*(1.2-.5*h)-.030*sst(.75,1.35,nf(q))*(1.2-.6*h)
        c=chips(q,(.17,.15,.11),.020,3)+chips(q,(.085,.08,.055),.024,5)+chips(P,(.036,.034,.024),.010,8)+.0045*ne(P)
        cr=1-.65*sst(.32,.45,z);d=poly2(x,y,pl)-lean-(k*1.25+c*.95)*cr;top=z-.478-.010*ng(P)-chips(q,(.16,.16,.5),.007,2)-.004*ne(P)+.030*sst(-.10,.0,poly2(x,y,pl))*(1+.8*ng(P*A(3,3,0)))
        return smax(d,top,.018)
    M=sculpt(f,(-2.25,-.92,-.03),(2.05,1.10,.53),.010);n=M.N;M.near=skin(M,pl);M.far=skin(M,pl,24,3)
    M.paint('d3cdba',cav=.95,edge=.16,var=.07,dark='66645e',streak=.05,foot=('8a8468',.05),cs=(.012,.040));g=np.random.default_rng(4).normal(size=len(M.P));side=(M.P[:,2]<.46);sp=Noise(9,(.060,.050,.022))(M.P)*.6+Noise(10,.028)(M.P)*.4
    M.tone('54534f',np.clip(sst(.10,.75,sp+.35*nb((M.P+[0,0,0]).astype(f32)))*.80,0,1)*(.30+.70*side)*np.clip(1.15-M.P[:,2]*.8,0,1));M.tone('c4b698',np.clip(sst(.5,1.5,Noise(11,(.35,.35,.16))(M.P))*.16,0,1));M.C=np.clip(M.C*(1+.10*np.clip(g,-1.5,1.5))[:,None],0,1);return M
def skin(M,pl,cols=176,side=12):
    """light mesh of the block: an even net of 4 cm cells laid round the front, the ends and over the arris to the plate (open under the plate), wide cells at the back; every knot is dropped on the dense stone"""
    c=spline(np.array(pl)*.98,700,True);seg=np.linalg.norm(np.diff(c,axis=0),axis=1);w=seg*np.where((c[:-1,1]>.62),.34,1.);L=np.r_[0,np.cumsum(w)];g=np.random.default_rng(6);u=(np.arange(cols)+0.)*L[-1]/cols;t=BVHTree.FromPolygons(M.lap(M.P,9,.5).tolist(),M.F.tolist());rows=[]
    at=lambda u:np.stack([np.interp(u%L[-1],L,c[:,k]) for k in(0,1)],1)
    def nrm(u):e=at(u+.10)-at(u-.10);n=np.stack([e[:,1],-e[:,0]],1);return n/np.linalg.norm(n,axis=1)[:,None]
    J=.28*L[-1]/cols
    for k in range(side):          # knots of the sides: rays from outside
        v=u+g.uniform(-J,J,cols);p,n=at(v),nrm(v);z=np.zeros(cols)-.015+.450*k/(side-1)+(g.uniform(-.010,.010,cols) if k else 0);z=np.minimum(z,.445);o=np.c_[p+n*.45,z];d=np.c_[-n,0*z];q=[]
        for a_,b_ in zip(o,d):h=t.ray_cast(V(a_),V(b_));q.append(tuple(h[0]) if h[0] is not None else (np.nan,)*3)
        q=np.array(q);bad=np.isnan(q[:,0]);q[bad]=np.c_[p,z][bad];rows.append(q)
    down=lambda q,lo:np.array([max(l,h[0][2]) if h[0] is not None else l+.02 for h,l in((t.ray_cast(V((*a_,1.)),V((0,0,-1))),l) for a_,l in zip(q,lo))])
    G=np.stack(rows);H=G.copy();H[1:-1]=.70*G[1:-1]+.075*(G[2:]+G[:-2]+np.roll(G,1,1)[1:-1]+np.roll(G,-1,1)[1:-1]);rows=list(H)          # no torn slivers
    q=rows[-1][:,:2]-nrm(u)*.030;rows.append(np.c_[q,down(q,rows[-1][:,2]+.008)])          # over the arris
    e=rows[-1];r=np.c_[np.clip(e[:,0],-1.47,1.33),np.clip(e[:,1],-.49,.43)]
    for s_ in(.40,.75,1.):
        q=e[:,:2]*(1-s_)+r*s_+(g.uniform(-.012,.012,(cols,2)) if s_<1 else 0);
        z=down(q,np.full(cols,.455))
        rows.append(np.c_[q,z])
    P=np.concatenate(rows);F=[]
    for k in range(len(rows)-1):
        for i in range(cols):
            j=(i+1)%cols;a,b,c_,d=k*cols+i,k*cols+j,(k+1)*cols+j,(k+1)*cols+i
            F+=[(a,b,c_),(a,c_,d)] if np.linalg.norm(P[a]-P[c_])<np.linalg.norm(P[b]-P[d]) else [(a,b,d),(b,c_,d)]
    F=np.array(F);x=P[F];ar=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1);F=F[ar>2e-6];m=P[F].mean(1);n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    if (n[:,1]*(m[:,1]<-.5)).sum()<0:F=F[:,::-1]
    return P,F
def marks(b,mat,y):
    """columns of worn painted writing where the photo shows it, as GENERIC marks: every mark is its own handful of thin strokes, none is a real character"""
    r=np.random.default_rng(12);sx=lambda u:(u-550)*9.77/921-.04;sz=lambda v:1.5+(429-v)*9.77/921;n_=0
    def st(x,z,x2,z2,w0,w1):
        nonlocal n_
        t=unit((x2-x,z2-z));n=(-t[1],t[0]);q=[(x+n[0]*w0,y,z+n[1]*w0),(x-n[0]*w0,y,z-n[1]*w0),(x2-n[0]*w1,y,z2-n[1]*w1),(x2+n[0]*w1,y,z2+n[1]*w1)];a=(q[1][0]-q[0][0])*(q[2][2]-q[0][2])-(q[1][2]-q[0][2])*(q[2][0]-q[0][0]);b.face(q if a>0 else q[::-1],mat);n_+=2
    for ua,ub,n,m,last,vt in((268,184,7,20,18,232),(480,388,6,20,12,232),(690,592,6,18,16,232),(884,792,6,18,6,232)):
        for i in range(n):
            x0=sx(ua+(ub-ua)*i/(n-1));z=sz(vt)
            for _ in range(m if i<n-1 else last):
                h=.047*r.uniform(.82,1.1);w=.0034;x=x0+r.normal()*.005;k=r.integers(3,6);o=r.permutation(['h','h','v','l','r','d','v','h'])[:k]
                for c in o:
                    a,e=r.uniform(-.75,.75,2)*h
                    if c=='h':l=r.uniform(.35,.95)*h;st(x+a*.25-l,z+e,x+a*.25+l,z+e+.12*l,w*.8,w*1.1)
                    elif c=='v':l=r.uniform(.45,1.)*h;st(x+a*.7,z+l*.9+e*.1,x+a*.7-.03*l,z-l+e*.1,w*1.2,w*.7)
                    elif c=='l':st(x+a*.3,z+.45*h,x+a*.3-.75*h,z-.75*h,w*1.2,w*.3)
                    elif c=='r':st(x+a*.2,z+.1*h,x+a*.2+.75*h,z-.72*h,w*.6,w*1.5)
                    else:st(x+a,z+e,x+a+.24*h,z+e-.2*h,w*.6,w*1.4)
                z-=.153
    print('  marks',n_,'tris')
def setting():
    b=B('t');import a_monuments as MO;MO.L=2
    b.box(-1.50,1.36,-.52,.46,.44,PZ-.004,'m_ps','b');b.box(-1.496,1.356,-.516,.456,PZ-.004,PZ,'m_pl','b')          # plate under the feet: dusty light top, dark edge
    x0,x1,y0,y1,h,t=-5.45,5.25,2.6,6.4,3.95,.35;MO.bx(b,x0,x1,y0,y0+t,0,h,'m_wall',.012);b.box(x0,x1,y1-t,y1,0,h,'m_wall','b');b.box(x0,x0+t,y0+t,y1-t,0,h,'m_wall','bns');b.box(x1-t,x1,y0+t,y1-t,0,h,'m_wall','bns')
    marks(b,'m_ink',y0-.003)
    for x in(-3.3,-1.0,1.35,3.6):b.box(x-.003,x+.003,y0-.0012,y0,0,h,'m_jt','n')
    for z in(1.92,):b.box(x0,x1,y0-.0012,y0,z-.002,z+.002,'m_jt','n')
    return b,{'m_wall':'cfc7b2','m_pl':'97988f','m_ps':'3f423f','m_ink':'4b3a26','m_jt':'b3ab97'}
def merge():
    from sc_tutors_a import pack
    M=block();out={}
    b,col=setting();n_blk=int(os.environ.get('BLK',6400));tmp='zz_tut_block';pack(tmp,[(M,n_blk,1,'rock')],far_=260,ao=.62,ao_r=.25,crease=16,ground=0.)
    for lv,want in((1,None),(0,1800)):
        P=[];N=[];C=[];F=[];o=0;cnt={}
        for nm in('mon_tutors_t1','mon_tutors_t2','mon_tutors_t3','mon_tutors_t4',tmp):
            z=np.load(DIR+nm+'.npz');p,n,c,f=(z[k+str(lv)] for k in'PNCF')
            if not lv and len(f)>320 and nm!=tmp:      # far: a figure may bring more than its share
                p2,f=_red(p.astype(float),f.astype(int),300 if nm[-1] in '34' else 200);kd=KDTree(len(p));[kd.insert(v,i) for i,v in enumerate(p)];kd.balance();c=c[[kd.find(v)[1] for v in p2]];p=p2;n=SK._normals(p,f)
            P.append(p);N.append(n);C.append(c);F.append(f+o);o+=len(p);cnt[nm]=len(f)
        h=Hard(b,col,.6 if lv else 9);p,n,c=h.tris()
        if not lv:q=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2;k=q>.004;p,n,c=p[k],n[k],c[k]
        q=p.reshape(-1,3);nn=np.repeat(n,3,0);cc=np.repeat(c,3,0)
        if lv:      # contact shade of the feet on the plate, of the block foot
            t=BVHTree.FromPolygons(np.concatenate(P).tolist(),np.concatenate(F).tolist());i=np.where((q[:,2]>.4)&(q[:,2]<.58)&(np.abs(q[:,1])<.6))[0];a=SK._ao(q[i],nn[i],t,.25);cc[i]*=(1-.35*(1-a))[:,None]
        P.append(q);N.append(nn);C.append(cc);F.append(np.arange(len(q)).reshape(-1,3)+o);cnt['setting']=len(p);P,N,C,F=(np.concatenate(v) for v in(P,N,C,F));out.update({f'P{lv}':P.astype('f4'),f'N{lv}':N.astype('f4'),f'C{lv}':C.astype('f4'),f'F{lv}':F.astype('i4')});print('  MERGE lod',lv,len(F),cnt,P.min(0).round(2).tolist(),P.max(0).round(2).tolist())
    np.savez_compressed(DIR+'mon_tutors.npz',**out);os.remove(DIR+tmp+'.npz');print('SAVED mon_tutors',round(os.path.getsize(DIR+'mon_tutors.npz')/1e6,2),'MB')
if __name__=='__main__' and 'merge' in sys.argv:merge()
