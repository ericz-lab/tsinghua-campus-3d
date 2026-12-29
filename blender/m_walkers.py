"""People on foot for the web page, second generation: blender -b -P blender/m_walkers.py -- build [name ...]   -> out/mw_cache/<name>.npz (one figure, all three levels)
                                                       blender -b -P blender/m_walkers.py -- pack              -> web/public/c/movers_walk.json + .bin
                                                       blender -b -P blender/m_walkers.py -- test <sheet> ...  renders the packed files -> out/movers_walk_<sheet>.jpg
Format of movers.json (blender/movers.py), with three levels per figure [close, near, far], roughness in colour byte 4 and metalness in normal byte 4.
Every figure is made of signed distance fields on one body of 1.72 m with the arms held away ("canonical" space), decimated and pulled back onto the field; normals come from the field, so no
facets show.  Then it is warped to its own proportions (child, height), skinned smoothly to the 22 bones of movers.py and posed for 48 phases with planted feet.
Ordinary people in everyday clothes; no real person and no brand is shown.   Frame: faces -y, z up; bone and list index 0 = the body's right = -x."""
import sys,os,math,json,time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,openvdb
import a_people_walk as W
from a_people_walk import smin,smax,ell,limb,rbox,Noise,reduce_,cut,length,Rx,Ry,Rz
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PK=os.environ.get('MW_PACK') or 'movers_walk';CACHE=ROOT+'/out/mw_cache/';OUT=(ROOT+'/web/public/c/' if PK=='movers_walk' else CACHE)+PK;t0=time.time();NF,NB=48,22;TH=6
os.makedirs(CACHE,exist_ok=True)
A=lambda *a:np.array(a,np.float32);D3=lambda *a:np.array(a,float);un=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9);I3=np.eye(3)
def sst(a,b,x):t=np.clip((np.asarray(x)-a)/(b-a),0,1);return t*t*(3-2*t)
def rot(ax,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));i,j=[(1,2),(2,0),(0,1)][ax];M=np.eye(3);M[i,i]=M[j,j]=c;M[i,j]=-s;M[j,i]=s;return M
def arc(a,b):
    """smallest turn that brings direction a to b"""
    a,b=un(a),un(b);v=np.cross(a,b);c=float(a@b);K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return I3+K+K@K/(1+c+1e-9)
def fold(ph):return .64-np.abs(np.sin(ph*.5))
def seg(P,a,b):a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;t=np.clip((P-a)@d/(d@d),0,1);return length(P-a-t[:,None]*d)
# ------------------------------------------------------------------ materials: linear colour, roughness, metalness, recolour flag
def lin(h):return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))
def mat(c,r=.88,me=0.,fl=0):return (*(lin(c) if isinstance(c,str) else c),r,me,fl)
TOP=lambda c,r=.9:mat(c,r,0,3)
BOT=lambda c,r=.9:mat(c,r,0,4)
def shade(m,k):return (m[0]*k,m[1]*k,m[2]*k,*m[3:])
SKIN=dict(light=(.655,.432,.325),fair=(.70,.475,.375),mid=(.60,.372,.262),warm=(.545,.325,.215),tan=(.44,.255,.16),brown=(.27,.145,.085),dark=(.115,.060,.038),old=(.565,.36,.265))
LIP=dict(light=(.50,.205,.175),fair=(.54,.23,.205),mid=(.47,.19,.155),warm=(.43,.17,.135),tan=(.34,.135,.105),brown=(.20,.085,.065),dark=(.115,.050,.042),old=(.43,.20,.165))
HAIR=dict(black=(.026,.0205,.018),dark=(.034,.0245,.019),brown=(.075,.043,.026),light=(.20,.115,.055),blond=(.42,.28,.13),grey=(.20,.195,.19),salt=(.095,.09,.087),white=(.55,.54,.52))
# ------------------------------------------------------------------ meshing (threads: numpy lets go of the interpreter while it computes)
POOL=ThreadPoolExecutor(TH)
def pf(f,P,n=60000):
    P=np.asarray(P,np.float32)
    if len(P)<=n:return np.asarray(f(P),np.float32)
    return np.concatenate(list(POOL.map(lambda i:np.asarray(f(P[i:i+n]),np.float32),range(0,len(P),n))))
def mesh_sdf(f,lo,hi,h):
    """as a_people_walk.mesh_sdf: coarse blocks first, fine samples only near the surface"""
    B=5;lo=np.array(lo,float)-3*h;n=np.ceil((np.array(hi)+3*h-lo)/(h*B)).astype(int)+1;H=h*B
    g=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3);d=pf(f,lo+(g+.5)*H-.5*h);near=np.abs(d)<H*1.35
    D=np.repeat(np.repeat(np.repeat(np.sign(d).reshape(n)*3*h,B,0),B,1),B,2).astype(np.float32);b=g[near]
    o=np.stack(np.meshgrid(*[np.arange(B)]*3,indexing='ij'),-1).reshape(-1,3);I=(b[:,None,:]*B+o[None]).reshape(-1,3);D[I[:,0],I[:,1],I[:,2]]=np.clip(pf(f,lo+I*h),-3*h,3*h)
    G=openvdb.FloatGrid(3*h);G.copyFromArray(D);G.gridClass=openvdb.GridClass.LEVEL_SET;p,q=G.convertToQuads(isovalue=0)
    if not len(q):raise RuntimeError('empty field')
    q=q.astype(int)[:,::-1];return np.asarray(p,float)*h+lo,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def grad(f,P,e=.0012):
    P=P.astype('f4');g=np.stack([pf(f,P+A(*d)*e)-pf(f,P-A(*d)*e) for d in((1,0,0),(0,1,0),(0,0,1))],1).astype(float);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def tidy(P,F,M):
    _,i,inv=np.unique(np.round(P/.0002).astype(int),axis=0,return_index=True,return_inverse=True);F=inv.ravel()[F];P=P[i];k=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);F,M=F[k],M[k];x=P[F];k=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>2e-9;return P,F[k],M[k]
def used(P,F):u,i=np.unique(F,return_inverse=True);return P[u],i.reshape(-1,3)
def reduce_w(P,F,n,dens,sym=True):
    """collapse that keeps more triangles where dens is 1, mirrored left and right"""
    if len(F)<=n:return P,F
    me=bpy.data.meshes.new('t');me.from_pydata(P.tolist(),[],F.tolist());o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);g=o.vertex_groups.new(name='d');w=1-dens(P.astype('f4'))*.93
    for q in range(16):
        ix=np.where(np.clip((w*16).astype(int),0,15)==q)[0]
        if len(ix):g.add(ix.tolist(),(q+.5)/16,'REPLACE')
    m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True;m.vertex_group='d';m.vertex_group_factor=1.4;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=e.to_mesh()
    p=np.empty(len(r.vertices)*3);r.vertices.foreach_get('co',p);r.calc_loop_triangles();t=np.empty(len(r.loop_triangles)*3,int);r.loop_triangles.foreach_get('vertices',t);e.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return p.reshape(-1,3),t.reshape(-1,3)
class Loft:
    """sections over z: rows (z, half width, half depth, centre y), smoothed; p>2 squares the corners"""
    def __init__(s,rows,sm=.022,p=2.):
        r=np.array(sorted(rows),float);s.p=p;s.z=np.linspace(r[0,0]-.12,r[-1,0]+.12,256);k=np.exp(-.5*((s.z-s.z.mean())/sm)**2);k/=k.sum();s.t=[]
        for i in(1,2,3):v=np.interp(s.z,r[:,0],r[:,i]);n=128;s.t.append(np.convolve(np.pad(v,n,mode='edge'),k,'same')[n-1:-n-1])
    def at(s,z):return [np.interp(z,s.z,t).astype(np.float32) for t in s.t]
    def __call__(s,q):
        a,b,c=s.at(q[:,2]);x=np.abs(q[:,0])/a;y=np.abs(q[:,1]-c)/b
        if s.p==2:k0=np.sqrt(x*x+y*y);k1=np.sqrt((x/a)**2+(y/b)**2);return k0*(k0-1)/np.maximum(k1,1e-5)
        p=s.p;k0=(x**p+y**p)**(1/p);g=np.maximum(k0,1e-4)**(1-p)*np.sqrt((x**(p-1)/a)**2+(y**(p-1)/b)**2);return (k0-1)/np.maximum(g,1/np.maximum(a,b)*.8)
# ------------------------------------------------------------------ the body all clothes are cut on (1.72 m, metres)
ZH,ZK,ZA,ZW,ZS,ZN=.886,.482,.086,1.045,1.355,1.440;HX=.088;UA,FA=.284,.247;HC=A(0,-.010,1.6095);HP=D3(0,.014,1.525);ARM=31
TORM=[(.757,.078,.056,.004),(.808,.088,.062,.008),(.86,.0915,.066,.011),(.93,.086,.0625,.006),(1.03,.0795,.0575,-.001),(1.135,.0855,.0615,-.005),(1.238,.0925,.065,-.001),(1.316,.0895,.059,.006),(1.376,.070,.046,.012),(1.419,.048,.038,.014),(1.462,.034,.035,.012)]
TORF=[(.757,.082,.060,.006),(.808,.094,.067,.011),(.86,.0975,.0705,.014),(.93,.089,.0625,.008),(1.03,.0705,.0515,-.001),(1.10,.0700,.0505,-.005),(1.187,.0765,.0535,-.004),(1.264,.0800,.0535,.002),(1.324,.0755,.0475,.008),(1.376,.060,.041,.012),(1.419,.043,.034,.014),(1.462,.030,.031,.012)]
LEGM=[(.92,.080,.088,.006),(.80,.078,.084,.002),(.70,.070,.077,-.002),(.60,.061,.067,-.005),(.52,.053,.058,-.006),(.482,.0500,.0555,-.006),(.44,.0475,.0530,.000),(.36,.0500,.0565,.012),(.30,.0475,.0535,.013),(.20,.036,.040,.007),(.135,.0295,.034,.003),(.09,.030,.038,.004),(.03,.030,.04,.004)]
class Body:pass
class Fig:
    """one figure; parts are added in canonical space"""
    def __init__(s,name,H=1.72,sex='m',seed=0,bulk=1.,belly=0.,kid=0,skin='mid',hh=None,face=None,arms=None,cold=None,share=1.,**gait):
        s.dk=dict(w_old_man=.82,w_old_woman=.81,w_old_stick=.75,c_m_parka=.76,w_guard=.75,c_int_afro=.74,w_int_f_afro=.68,w_int_m_tall=.66,w_grad_m=.52,w_grad_f=.52,w_parent=.52).get(name,.475);s.name,s.H,s.sex,s.m,s.seed,s.bulk,s.belly,s.kid,s.sk=name,H,sex,sex=='m',seed,bulk,belly,kid,skin;s.k=H/1.72;s.g=gait;s.cold=cold;s.share=share;s.face=dict(face or {});s.parts=([],[]);s.src=([],[]);s.tr=[None,None];s.fields=[];s.mats=[];s.mi={}
        s.f_=1. if s.m else .88;HH=hh or (.150*H+.017 if kid else (.226 if s.m else .218)*(1+.45*(H/(1.72 if s.m else 1.60)-1)));s.hs=HH/.223/s.k
        s.zc=np.array([0,.086,.482,.886,1.045,1.364,1.440,1.70]);q=dict(kid=[0,.094,.452,.838,.985,1.290,1.365,1.62],long=[0,.086,.492,.905,1.062,1.385,1.462,1.71],short=[0,.086,.468,.866,1.032,1.373,1.459,1.707],norm=[0,.086,.484,.890,1.050,1.382,1.462,1.71]);s.zt=np.array(q['kid' if kid else gait.get('legs','norm')])
        s.SX=(.163 if s.m else .146)*(1+.35*(bulk-1))*(.97 if kid else 1);s.skin=mat(SKIN[skin],.52);s.lip=mat(LIP[skin],.45)
        J=s.J={'O':D3(0,0,ZH),'C':D3(0,0,ZW),'H':HP.copy()}
        s.arm={}
        for i,sg in enumerate((-1,1)):
            J['hip',i],J['kn',i],J['an',i]=D3(sg*HX,0,ZH),D3(sg*HX,0,ZK),D3(sg*HX,0,ZA);S=D3(sg*s.SX,.008,ZS);a=Body();q=dict((arms or {}).get(sg,{}));a.s=sg;a.i=i;a.q=q;a.mode=q.get('mode','swing');a.grip=q.get('grip','relax')
            if a.mode=='swing':u=rot(1,-ARM*sg)@D3(0,0,-1);v=un(u+D3(0,-.10,0));a.Q=I3;a.S,a.E,a.W=S,S+u*UA,S+u*UA+v*FA;a.f=v;a.n=un(D3(-sg,.12,0)-v*(D3(-sg,.12,0)@v))
            else:
                E,Wr=W.ik(S.astype('f4'),np.array(q['W'],'f4'),UA,FA,q.get('pole',(sg*.5,.6,-1)));a.E0,a.W0=E.astype(float),Wr.astype(float);a.Q=rot(1,-q.get('ab',20)*sg)@rot(2,-q.get('tw',0)*sg);f=un(q.get('f',a.W0-a.E0));n=D3(*q.get('n',(-sg,.1,0)));n=un(n-f*(n@f));a.f0,a.n0=f,n;a.S=S;a.E,a.W=S+a.Q@(a.E0-S),S+a.Q@(a.W0-S);a.f,a.n=a.Q@f,a.Q@n
            a.t=un(np.cross(a.n,a.f)*sg);a.u=un(a.E-a.S);a.v=un(a.W-a.E);s.arm[sg]=a;J['sh',i],J['el',i],J['wr',i]=a.S,a.E,a.W
        b=[(z,w*1.72,d*1.72,y*1.72) for z,w,d,y in (TORM if s.m else TORF)];s.tor=[(z,w*(1+(bulk-1)*(1 if z<1.36 else .3))*1.0*(1.06 if kid else 1),d*(1+(bulk-1)*1.15*(1 if z<1.36 else .3))*(1.07 if kid else 1)+belly*max(0,1-abs(z-1.03)/.17),y-belly*.8*max(0,1-abs(z-1.03)/.17)) for z,w,d,y in b]
        # shoulders of the loft follow the shoulder joints
        s.TOR=Loft(s.tor,p=2.25);s.lk=(1. if s.m else .97)*(1+.7*(bulk-1))*(.96 if kid else 1);s.LEG=[(z,a*s.lk,b*s.lk,c) for z,a,b,c in LEGM];s.Lsk=Loft(s.LEG,.018)
        s.NS=Noise(seed+5,(.12,.12,.19));s.ND=Noise(seed+9,(.25,.25,.33))
    # ---- own real-size objects on the figure: metres -> canonical
    def r(s,x):return x/s.k
    def mt(s,m):
        if m not in s.mi:s.mi[m]=len(s.mats);s.mats.append(m)
        return s.mi[m]
    # ---- space
    def T(s,P,head=False):
        P=np.asarray(P,float)
        if head:return (P-HC)*s.hs+D3(HC[0],HC[1],1.72-.1115*s.hs)
        Q=P.copy();Q[...,2]=np.interp(P[...,2],s.zc,s.zt)+np.maximum(P[...,2]-1.70,0);return Q
    # ---- skin weights: one field in space, so that nested layers stay nested
    def spinew(s,P):
        w=np.zeros((len(P),NB));t=sst(.965,1.205,P[:,2]+.10*P[:,1]);w[:,0],w[:,1]=1-t,t;return w
    def topw(s,P):return s.bodyw(P,soft=.085)
    def bodyw(s,P,arms=True,legs=True,soft=.012):
        w=s.spinew(P);J=s.J
        if legs:
            for i,sg in enumerate((-1,1)):
                x=P[:,0]*sg;y=P[:,1];side=sst(-soft,soft,x);v=ZH-P[:,2]+.42*(x-HX)-.22*np.clip(y,-.08,.12);up=sst(-.055-.02*sst(0,-.06,y),.075+.045*sst(0,-.06,y),v)*side
                lo=sst(-.056,.056,ZK-P[:,2]+.10*y);w*=(1-up)[:,None];w[:,3+i]+=up*(1-lo);w[:,5+i]+=up*lo
        if arms:
            to=s.TOR(P.astype('f4')).astype(float)
            for a in s.arm.values():
                t=(P-a.S)@a.u;d=np.minimum(seg(P,a.S,a.E),seg(P,a.E,a.W));ga=getattr(s,'aw',0.);far=sst(.10,.17,length(P-a.S));free=sst(.012,.045,to-(.012 if s.m else .010));up=sst(-.050,.085,t)*(1-sst(.070+ga*sst(.05,.25,t),.112+ga*sst(.05,.25,t),d));up=np.maximum(up,((P-a.E)@a.v>.10)&(d<.09+ga))*(1-far*(1-free))
                lo=sst(-.040,.040,(P-a.E)@un(a.u+a.v));w*=(1-up)[:,None];w[:,11+a.i]+=up*(1-lo);w[:,13+a.i]+=up*lo
        return w
    def coatw(s,top=.93,ln=.18):
        def f(P):
            w=s.bodyw(P,legs=False);k=sst(top,top-ln,P[:,2])*w[:,0]/np.maximum(w[:,0]+w[:,1],1e-6);x=sst(-.075,.075,P[:,0]);y=sst(-.065,.065,P[:,1]-.006);o=w[:,0]*k;w[:,0]-=o
            for j,v in((18,(1-x)*(1-y)),(19,x*(1-y)),(20,(1-x)*y),(21,x*y)):w[:,j]+=o*v
            return w
        return f
    def armw(s,a,hand=True):
        def f(P):
            w=np.zeros((len(P),NB));t=(P-a.S)@a.u;up=sst(-.05,.085,t);lo=sst(-.038,.038,(P-a.E)@un(a.u+a.v));h=sst(-.024,.012,(P-a.W)@a.v) if hand else 0*t;w[:,1]=1-up;w[:,11+a.i]=up*(1-lo);w[:,13+a.i]=up*lo*(1-h);w[:,15+a.i]=up*lo*h;return w
        return f
    def legw(s,P):
        """bare legs and socks: the ankle bends too"""
        w=s.bodyw(P,arms=False)
        for i,sg in enumerate((-1,1)):h=sst(.115,.070,P[:,2])*(P[:,0]*sg>0);w[:,7+i]=w[:,5+i]*h;w[:,5+i]*=1-h
        return w
    def shoew(s,i):
        def f(P):w=np.zeros((len(P),NB));t=sst(-.022,.022,-P[:,1]-.118);w[:,7+i],w[:,9+i]=1-t,t;return w
        return f
    def headw(s,P):
        w=np.zeros((len(P),NB));t=sst(1.465,1.560,P[:,2]-.30*P[:,1]);w[:,2],w[:,1]=t,1-t;return w
    def rigid(s,b):
        def f(P):w=np.zeros((len(P),NB));w[:,b]=1;return w
        return f
    def skirtw(s,top=.93,ln=.18):
        def f(P):
            w=s.bodyw(P,legs=False);k=sst(top,top-ln,P[:,2]);x=sst(-.075,.075,P[:,0]);y=sst(-.065,.065,P[:,1]-.006);o=w[:,0]*0+k;w*=(1-o)[:,None]
            for j,v in((18,(1-x)*(1-y)),(19,x*(1-y)),(20,(1-x)*y),(21,x*y)):w[:,j]+=o*v
            return w
        return f
    # ---- parts
    def _add(s,lv,P,F,M,N,w,a,head):s.parts[lv].append((P,F,M,N,w,a,head))
    def sdf(s,f,lo,hi,vox,n,c,wf,paint=(),keep=None,eps=.0012,sm=0,tone=None,head=False,far=True,npaint=None,ao=1.,line=(),dens=None,infl=0.,trim=None,ff=None,src=False,liner=.03):
        """field -> mesh of about n=(close,near) triangles; paint: (region field, material, refine) cut exactly; line: fields whose zero line gets vertices;
        trim: cloth ends where this field turns negative, with a turned hem and a dark lining (liner = its height), ff = the closed field for the far level; src: straps, zips and pockets lie on this part"""
        lo,hi=np.minimum(lo,hi),np.maximum(lo,hi);P0,F0=mesh_sdf(f,lo,hi,vox);ci=s.mt(c)
        if keep is not None:F0=F0[keep(P0[F0].mean(1).astype('f4'))]
        P0,F0=used(P0,F0);n=(int(n[0]*(s.dk if n[0]>500 else 1)),int(n[1]*(1. if head else .47 if n[1]>160 else .72)))
        for lv in(0,1):
            if not n[lv]:continue
            P,F=reduce_(P0,F0,n[lv]) if dens is None else reduce_w(P0,F0,n[lv],dens);P0,F0=(P,F) if lv==0 else (P0,F0);P,F=used(P,F);M=np.full(len(F),ci,int)
            if trim is not None:P,F,M=cut(P,F,M,trim,-1,None);k=M!=-1;P,F=used(P,F[k]);M=np.full(len(F),ci,int)
            if lv==0:
                for g in line:M_=np.full(len(F),0,int);P,F,M_=cut(P,F,M_,g,1,None);M=np.full(len(F),ci,int)
            for g,m,h in (paint if lv==0 else (paint if npaint is None else npaint)):P,F,M=cut(P,F,M,g,s.mt(m),h if lv==0 or npaint is not None else (h*1.5 if h else None),n[lv]*1.7)
            P,F,M=tidy(P,F,M);e=eps*(1 if lv==0 else 2.5)
            for _ in range(2):N=grad(f,P,e);P=P-N*np.clip(pf(f,P).astype(float)-infl*lv,-.0015-infl,.0015)[:,None]
            N=grad(f,P,e);gn=np.zeros_like(P,dtype=float);x=P[F];fn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
            for i_ in range(3):np.add.at(gn,F[:,i_],fn)
            gn/=np.maximum(np.linalg.norm(gn,axis=1,keepdims=True),1e-12);N=np.where((((N*gn).sum(1)<.15)&((gn*gn).sum(1)>.5))[:,None],gn,N);N=np.where(((N*N).sum(1)<.25)[:,None],np.array([0,0,1.]),N);a=np.ones((len(P),3));a=a if tone is None else a*tone(P.astype('f4'));w=wf(P)
            if sm:w=smooth_w(w,F,sm if lv==0 else 1)
            s._add(lv,P,F,M,N,w,a*1.,head)
            if src:s.src[lv].append((P,F,w));s.tr[lv]=None
            if trim is not None:s.hem_(lv,f,P,F,N,w,trim,c,wf,liner,head,.013 if liner<.04 else .018)
        if far:s.fields.append((ff or f,lo,hi,ci,list(paint if npaint is None else npaint),wf,head))
        return s
    def hem_(s,lv,f,P,F,N,w,g,c,wf,ln,head,ins=.011):
        """turned edge of cloth along the open border on g=0, and a dark strip of its inside"""
        E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);k=np.sort(E,1);_,i,n=np.unique(k,axis=0,return_inverse=True,return_counts=True);v=np.abs(g(P.astype('f4')));E=E[(n[i.ravel()]==1)&(v[E].max(1)<.006)]
        if not len(E):return
        u,j=np.unique(E,return_inverse=True);j=j.reshape(-1,2);m=len(u);B=P[u];n_=N[u];G=grad(g,B,.003);G_=G-n_*(G*n_).sum(1,keepdims=True);G=np.where((np.linalg.norm(G_,axis=1)>.6)[:,None],G_,G);G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-6);B2=B-n_*.0030+G*.0006;B3=B-n_*.0045+G*ln
        from mathutils.bvhtree import BVHTree
        for _ in range(3):B3=B3-n_*np.clip(pf(f,B3)+.0045,-.02,.02)[:,None]
        T=BVHTree.FromPolygons(P.tolist(),F.tolist())
        for q,(p,d) in enumerate(zip(B3,n_)):
            l=T.ray_cast((p+d*.03).tolist(),(-d).tolist(),.07)[0];B3[q]=p-d*max(0,ins-(float((np.array(l)-p)@d) if l is not None else ins))
        z=B3-(B+G*ln);h=np.linalg.norm(z,axis=1);B3=np.where((h>.024)[:,None],B-n_*ins+G*ln*.5,B3)
        a,b=j[:,0],j[:,1];t2=lambda p,q,r_,s_:np.concatenate([np.stack([p,q,r_],1),np.stack([p,r_,s_],1)]);w2=w[u];keep=s.src,s.tr;s.src=([(P,F,w)],)*2;s.tr=[None,None];w3=s.nearw(lv,B3,wf);s.src,s.tr=keep;dk=s.mt(mat(tuple(.55*q for q in c[:3]),.95));dd=s.mt(mat(tuple(.66*q for q in c[:3]),.97));ok=np.linalg.norm(B3[a]-B3[b],axis=1)<2.5*np.linalg.norm(B[a]-B[b],axis=1)+.006;a3,b3=a[ok],b[ok]
        if lv==0:s._add(lv,np.concatenate([B,B2]),t2(b,a,a+m,b+m),np.full(2*len(a),dk,int),np.concatenate([n_*.45-G,-G]),np.concatenate([w2,w2]),np.ones((2*m,3)),head)
        s._add(lv,np.concatenate([B2 if lv==0 else B,B3]),t2(b3,a3,a3+m,b3+m),np.full(2*len(a3),dd,int),np.concatenate([-n_,-n_]),np.concatenate([w2,w3]),np.ones((2*m,3)),head)
    # ---- what is sewn or laid on cloth follows the very triangles of the cloth
    def tree(s,lv):
        if not s.src[lv]:return None
        if s.tr[lv] is None:
            from mathutils.bvhtree import BVHTree
            o=0;P,F,w=[],[],[]
            for p,f,q in s.src[lv]:P.append(p);F.append(f+o);w.append(q);o+=len(p)
            P,F,w=np.concatenate(P),np.concatenate(F),np.concatenate(w);s.tr[lv]=(BVHTree.FromPolygons(P.tolist(),F.tolist()),P,F,w)
        return s.tr[lv]
    def nearw(s,lv,X,wf):
        q=s.tree(lv)
        if q is None:return wf(X)
        T,P,F,w=q;out=np.empty((len(X),NB))
        for i,x in enumerate(X):
            l,_,k,_=T.find_nearest(x.tolist());a,b,c=P[F[k]];e,g,h=b-a,c-a,np.array(l)-a;d00,d01,d11,d20,d21=e@e,e@g,g@g,h@e,h@g;dn=d00*d11-d01*d01
            v,u=((d11*d20-d01*d21)/dn,(d00*d21-d01*d20)/dn) if dn>1e-14 else (0.,0.);out[i]=(1-v-u)*w[F[k][0]]+v*w[F[k][1]]+u*w[F[k][2]]
        return np.maximum(out,0)
    def lift(s,lv,P,N,up=.022):
        """height of the cloth triangles over points P along N (nan: nothing there)"""
        q=s.tree(lv)
        if q is None:return np.full(len(P),np.nan)
        o=[]
        for p,n in zip(P,N):l=q[0].ray_cast((p+n*up).tolist(),(-n).tolist(),.05)[0];o.append(np.nan if l is None else float((np.array(l)-p)@n))
        return np.array(o)
    def poly(s,P,F,c,wf,ang=40,head=False,lv=(0,1),tone=None,N=None):
        """polygons with split normals: edges sharper than ang stay sharp; c: material or one per triangle"""
        P=np.asarray(P,float);T,C=[],[]
        for i,q in enumerate(F):
            for j in range(1,len(q)-1):T.append((q[0],q[j],q[j+1]));C.append(s.mt(c[i] if isinstance(c,list) else c))
        F,M=np.array(T),np.array(C);x=P[F];n=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-11;F,M,n=F[k],M[k],n[k];u=n/np.linalg.norm(n,axis=1,keepdims=True)
        if N is None:
            _,w=np.unique(np.round(P/1e-5).astype(int),axis=0,return_inverse=True);w=w.ravel()[F];adj={}
            for i,t in enumerate(w):
                for v in t:adj.setdefault(int(v),[]).append(i)
            co=math.cos(math.radians(ang));Q=np.empty((len(F),3,3))
            for i,t in enumerate(w):
                for j,v in enumerate(t):a=np.array(adj[int(v)]);a=a[u[a]@u[i]>co];q=n[a].sum(0);Q[i,j]=q/max(np.linalg.norm(q),1e-12)
        else:Q=np.asarray(N,float)[F]
        X=P[F].reshape(-1,3);w=None if getattr(wf,'att',0) else wf(X);a=np.ones((len(X),3)) if tone is None else tone(X.astype('f4'))
        for l in lv:s._add(l,X,np.arange(len(X)).reshape(-1,3),M,Q.reshape(-1,3),s.nearw(l,X,wf) if w is None else w,a,head)
    def tube(s,pts,r,c,wf,n=6,ends=True,**k):
        p=np.array(pts,float);r=np.broadcast_to(np.asarray(r,float),len(p));t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);u=np.cross(t[0],[0,0,1.]);u=np.cross(t[0],[1.,0,0]) if np.linalg.norm(u)<.2 else u;P,F=[],[]
        for i in range(len(p)):
            u=un(u-t[i]*(u@t[i]));v=np.cross(t[i],u);P+=[p[i]+(u*math.cos(a)+v*math.sin(a))*r[i] for a in np.arange(n)*2*math.pi/n]
        for i in range(len(p)-1):
            for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        if ends:o=(len(p)-1)*n;F+=[tuple(range(n))[::-1],tuple(o+j for j in range(n))]
        s.poly(P,F,c,wf,k.pop('ang',60),**k)
    def sheet(s,G,th,c,wf,back=None,rim=True,close=False,ang=50,**k):
        """thin cloth: grid G[i][j] of points, thickness th to the side away from its normal; back: material of the underside"""
        G=np.asarray(G,float);n,m=G.shape[:2];du=np.gradient(G,axis=0) if not close else (np.roll(G,-1,0)-np.roll(G,1,0));dv=np.gradient(G,axis=1);N=np.cross(du,dv);N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9);P=np.concatenate([G.reshape(-1,3),(G-N*th).reshape(-1,3)]);o=n*m;F,C=[],[];back=back or c
        for i in range(n if close else n-1):
            for j in range(m-1):a,b,d,e=i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+j+1,i*m+j+1;F+=[(a,b,d,e),(o+a,o+e,o+d,o+b)];C+=[c,back]
        if rim:
            for i in range(n if close else n-1):
                i2=(i+1)%n;a,b=i*m,i2*m;F.append((a,o+a,o+b,b));C.append(c);a,b=i*m+m-1,i2*m+m-1;F.append((b,o+b,o+a,a));C.append(c)
            if not close:
                for j in range(m-1):F+=[(j+1,o+j+1,o+j,j),((n-1)*m+j,o+(n-1)*m+j,o+(n-1)*m+j+1,(n-1)*m+j+1)];C+=[c,c]
        s.poly(P,F,C,wf,ang,**k)
    def strap(s,pts,nrm,wd,th,c,wf,**k):
        """flat band along pts, lying with its back on a surface with normals nrm"""
        p=np.array(pts,float);N=np.array([un(q) for q in nrm]);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);b=np.cross(t,N);b/=np.linalg.norm(b,axis=1,keepdims=True);wd=np.broadcast_to(np.asarray(wd,float),len(p));P,F=[],[];n=len(p)
        for i in range(n):P+=[p[i]-b[i]*wd[i]/2,p[i]-b[i]*wd[i]*.42+N[i]*th,p[i]+b[i]*wd[i]*.42+N[i]*th,p[i]+b[i]*wd[i]/2]
        for i in range(n-1):
            for j in range(4):F.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j)) if j<3 else None
        F=[q for q in F if q];F+=[(3,2,1,0),((n-1)*4,(n-1)*4+1,(n-1)*4+2,(n-1)*4+3)];s.poly(P,[tuple(q) for q in F],c,wf,k.pop('ang',50),**k)
    def box(s,c,R,h,m,wf,**k):
        q=np.array([(x,y,z) for z in(-1,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],float)*np.array(h);P=np.asarray(c,float)+q@np.asarray(R,float).T;s.poly(P,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,wf,**k)
def smooth_w(w,F,n):
    e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0);d=np.bincount(e.ravel(),minlength=len(w))[:,None]
    for _ in range(n):q=np.zeros_like(w);np.add.at(q,e[:,0],w[e[:,1]]);np.add.at(q,e[:,1],w[e[:,0]]);w=.5*w+.5*q/np.maximum(d,1)
    return w
def onto(f,p,d,n=60):
    """march from p along d to the surface of f"""
    p=np.array(p,float)
    for _ in range(n):
        v=float(f(p[None].astype('f4'))[0]);p=p+np.asarray(d,float)*np.clip(v,-.02,.02)*.7
        if abs(v)<2e-4:break
    return p
def march(f,P,d,n=60):
    P=np.array(P,float);d=np.asarray(d,float)
    for _ in range(n):v=pf(f,P);P=P+d*(np.clip(v,-.02,.02)*.7)[:,None]
    return P
def nrm(f,p):return grad(f,np.asarray(p,float)[None],.004)[0]
# ------------------------------------------------------------------ head; h = place from the middle of a 223 mm head, face towards -y
EY=(.0315,-.0725,.0055);ER=.0125;CRC=A(0,.012,.030);CR=A(.0735,.093,.0815)
FEM=dict(w=.955,jaw=.90,chin=.86,nw=.88,nl=.90,eye=1.10,lip=1.12,brow=.72,cheek=1.0,age=0);MAN=dict(w=1.,jaw=1.,chin=1.,nw=1.,nl=1.,eye=1.,lip=1.,brow=1.,cheek=1.,age=0)
def almond(a,op=1.):
    u=(a[:,0]-EY[0])/.0148;z=a[:,2]-EY[2]-.0012*u;up=.0050*op*(1-np.clip(np.abs(u+.10),0,1.2)**2.4);dn=-.0040*op*(1-np.clip(np.abs(u-.08),0,1.2)**2.2);return np.maximum(np.maximum(z-up,dn-z),(np.abs(u)-1)*.010).astype('f4')
def lips(a,k=1.):x,z=a[:,0],a[:,2]+.0550-1.3*a[:,0]**2;return np.maximum(np.maximum(z-.0058*k*np.sqrt(np.clip(1-(x/.0226)**2,0,1))*(1-.16*np.exp(-(x/.0035)**2)),-z-.0080*k*np.clip(1-(x/.0212)**2,0,1)),x-.0222)
def headf(q,nk=1.):
    w,jw,cn,nw,nl,op=[q[k] for k in('w','jaw','chin','nw','nl','eye')];ag=q['age']
    def f(P):
        h=P-HC;a=h.copy();a[:,0]=np.abs(a[:,0]);v=a.copy();lowf=sst(.03,-.03,h[:,2]).astype('f4');v[:,0]=a[:,0]/(1+(w-1)*lowf);g=v.copy();g[:,0]=v[:,0]*np.where(h[:,0]<0,-1,1)
        d=ell(h,CRC,CR);d=smin(d,ell(g,(0,-.028,-.024),(.0590,.0590,.070)),.035);d=smin(d,ell(v,(.0245*jw,-.022,-.057),(.0250,.040,.028)),.03)
        d=smin(d,ell(h,(0,-.0625,-.0865),(.0195*cn,.0205,.0180)),.032)
        d=smin(d,ell(v,(.0375,-.054,-.018),(.0225*q['cheek'],.026,.024)),.024);d=smin(d,ell(a,(.026,-.0735,.0290),(.025,.0140 if q['brow']<.8 else .0150,.0100)),.020)
        d=smin(d,limb(h,A(0,-.0800,.013),A(0,-.0965-.012*(nl-1),-.0210),[0,1],[.0050*(.6+.4*nl),.0078*(.5+.5*nw)]),.014);d=smin(d,ell(a,(.0098*nw,-.0885,-.0250),(.0070*nw,.0085,.0060)),.006)
        d=smax(d,-ell(a,(.0315,-.1000-.003*(1-nl),.0070),(.0180,.0165,.0110)),.014)
        d=smin(d,ell(h,(0,-.0775,-.0540),(.021,.0110,.0110)),.012);lk=q['lip'];d=smin(d,ell(a,(.0052,-.0850,-.0502),(.0105,.0052*lk,.0036*lk)),.005);d=smin(d,ell(h,(0,-.0835,-.0595),(.0135,.0057*lk,.0043*lk)),.005)
        d=d+.0014*np.exp(-(np.abs(h[:,2]+.0550-1.3*a[:,0]**2)/.0016)**2)*(a[:,0]<.024)*(h[:,1]<-.05)                      # line of the mouth
        if ag:
            t=np.clip((-.024-h[:,2])/.034,0,1);d=d+.0016*ag*np.exp(-((a[:,0]-.0185-.0135*t)/.0032)**2)*(h[:,1]<-.05)*np.clip((-.020-h[:,2])/.008,0,1)*np.clip((h[:,2]+.062)/.01,0,1)   # folds beside the mouth
            d=d-.0012*ag*np.exp(-((h[:,2]-EY[2]+.0125+.004*np.cos((a[:,0]-.0315)*110))/.0030)**2)*np.exp(-((a[:,0]-.0315)/.012)**2)*(h[:,1]<-.05)
            for z0 in(.048,.057):d=d+.0007*ag*np.exp(-((h[:,2]-z0-.6*a[:,0]**2)/.0016)**2)*np.exp(-(a[:,0]/.036)**2)*(h[:,1]<-.05)
        e=length(a-A(*EY));d=smin(d,e-(ER+.0012),.006);d=smax(d,-np.maximum(np.maximum(almond(a,op)-.0012,(h[:,1]+.060)),-(e-(ER-.0022))),.0015)
        R=Rz(-24);r=(a-A(.0785,.012,-.006))@R;ear=ell(r,(0,0,0),(.0065,.0165,.0290));ear=smax(ear,-ell(r,(.0068,-.0015,.003),(.0066,.0110,.0200)),.003);ear=smin(ear,ell(r,(.0020,-.0085,-.0075),(.0048,.0050,.0065)),.003);d=smin(d,ear,.006)
        return smax(smin(d,limb(P,A(0,.016,1.385),HC+A(0,.020,-.030),[0,.4,1],np.array([.060,.0520,.0520])*nk),.030),1.405-P[:,2],.003)
    return f
def hsym(g):
    def f(P):h=P-HC;return g(np.stack([np.abs(h[:,0]),h[:,1],h[:,2]],1)).astype('f4')
    return f
def flush(P):
    """blood under the skin: cheeks, nose, ears warmer"""
    a=P-HC;a=np.stack([np.abs(a[:,0]),a[:,1],a[:,2]],1);g=lambda c,r:np.exp(-(((a-A(*c))/r)**2).sum(1));k=np.clip(.6*g((.044,-.062,-.020),.020)+.5*g((0,-.098,-.022),.013)+.7*g((.080,.012,-.006),.022)+.25*g((0,-.08,-.09),.02),0,1)[:,None];q=(a-A(.0785,.012,-.006))@Rz(-24);b=np.exp(-((q[:,1]/.0095)**2+((q[:,2]-.003)/.0185)**2)**2)*(q[:,0]>-.004);return (1+k*np.array([.05,-.17,-.16]))*(1-.38*b)[:,None]
def head(s,brow='black',iris=(.045,.025,.015),glasses=None,beard=None,makeup=1.,buds=False):
    q=dict(MAN if s.m else FEM);q.update(s.face);nk=(1. if s.m else .86)*(.92 if s.kid else 1);s.hf=f=headf(q,nk);op=q['eye'];wf=s.headw;bk=q['brow'];skin=s.skin;H=lambda *a:HC+A(*a);one=s.rigid(2);HB=HAIR[brow] if brow in('grey','white','salt') else tuple(.62*c+.38*k*.5 for c,k in zip(HAIR[brow],skin))
    pt=[];skt=flush
    if beard:
        bf=hsym(lambda a:np.where(a[:,1]<.004,np.maximum(np.maximum(np.where(a[:,0]>.022,a[:,2]+.040-3.0*np.maximum(a[:,0]-.050,0)-.25*np.maximum(.050-a[:,0],0),a[:,2]+.037),-a[:,2]-.108),-lips(a,1.15)),.05));rb=np.array(HAIR[beard])*1.35/np.array(skin[:3]);deep=hsym(lambda a:np.exp(-((a[:,2]+.090)/.022)**2)*np.exp(-(a[:,0]/.026)**2)+.8*np.exp(-((a[:,2]+.041)/.006)**2)*(np.abs(a[:,0]-.010)<.020))
        skt=lambda P:(lambda t:flush(P)*(1-t)+rb*t)((np.clip(.46+.34*deep(P),0,.85)*sst(.006,-.010,bf(P)))[:,None])
    ne=(hsym(lambda a:np.where(a[:,1]<-.045,np.sqrt(((a[:,0]-.0315)/.0145)**2+((a[:,2]-.006)/.0062)**2)-1,1.)*.006),mat((.060,.040,.034),.4),.024);nl_=(hsym(lambda a:np.where(a[:,1]<-.055,lips(a,q['lip']*1.1),.05)),s.lip,.030)
    dens=lambda P:(lambda h:np.clip(sst(-.035,-.062,h[:,1])*sst(-.092,-.078,h[:,2])*sst(.050,.036,h[:,2])+.75*np.exp(-(length(np.stack([np.abs(h[:,0]),h[:,1],h[:,2]],1)-A(.0785,.012,-.006))/.024)**4),0,1))(P-HC)
    s.sdf(f,A(-.11,-.15,1.37),A(.11,.13,1.745),.0021,(1560,215),skin,wf,pt,tone=skt,eps=.0008,head=True,npaint=[ne,nl_],dens=dens)
    front=lambda x,z,o=0.:(lambda B:(lambda N:(B+N*np.broadcast_to(np.asarray(o,float),len(B))[:,None],N))(grad(f,B,.0015)))(march(f,np.stack([np.asarray(x,float),np.full(len(x),-.135),np.asarray(z,float)],1)+HC,(0,1,0)))
    def grid(X,Z,O,c,tone,lv=(0,)):
        """patch lying on the face: rows of x, z and height over the skin"""
        n,m=np.shape(X);P,N=front(np.ravel(X),np.ravel(Z),np.ravel(O));F=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n-1) for j in range(m-1)];s.strips(P,F,N,np.broadcast_to(tone,(n,m)).ravel(),c,lv,None,True,(0,-1,0))
    k=q['lip'];xl=np.array([-1,-.8,-.5,-.2,0,.2,.5,.8,1.])*.0222;c0=-.0550+1.3*xl**2;u1=np.sqrt(np.clip(1-(xl/.0226)**2,0,1));u2=np.clip(1-(xl/.0226)**2,0,1);hi=c0+.0056*k*u1*(1-.17*np.exp(-(xl/.0035)**2));lo_=c0-.0078*k*u2;e0=.0014+0*xl
    grid(np.array([xl]*5),np.array([hi,(hi*.45+c0*.55),c0,(lo_*.5+c0*.5),lo_]),np.array([e0,.0014*u2+.0014,e0*1.0,.0017*u2+.0014,e0*.8]),s.lip,np.array([[.98],[.92],[.42],[1.06],[1.0]]));q_=[0,4,8];grid(np.array([xl[q_]]*3),np.array([hi[q_]+.0012,c0[q_],lo_[q_]-.0012]),np.full((3,3),.0032),s.lip,np.array([[.9],[.6],[1.0]]),(1,))
    for sg in(1,-1):
        x=np.linspace(.0165,.0535,7);zc=.0262-9*(x-.040)**2-.10*np.maximum(x-.042,0);w=np.interp(x,[.0165,.024,.040,.0535],np.array([.0018,.0032,.0028,.0006])*(.55+.45*bk));grid(np.array([x*sg]*3),np.array([zc+w,zc,zc-w]),np.array([0*x+.0004,0*x+.0016,0*x+.0004]),mat(HB,.75),np.array([[.95],[1.],[.9]]))
        xn=np.array([-.0042,-.0015,.0015,.0042])*q['nw']+.0080*q['nw'];zn=np.array([-.0308,-.0322]);v=[]
        for z_,w_ in((0,.7),(1,1.)):v.append([HC+D3(sg*(.0080*q['nw']+(x_-.0080*q['nw'])*w_),-.0915-.012*(q['nl']-1)*.5+.0055*z_,-.0296-.0010*z_) for x_ in xn])
        c=HC+A(sg*EY[0],EY[1],EY[2]);n=9;u=np.linspace(-1,1,n);up=.0050*op*(1-np.clip(np.abs(u+.10),0,1.2)**2.4)+.0012*u;dn=-.0040*op*(1-np.clip(np.abs(u-.08),0,1.2)**2.2)+.0012*u;up=np.maximum(up,dn+.0002);x=u*.0148
        on=lambda x,z,r:np.stack([c[0]+sg*x,c[1]-np.sqrt(np.maximum(r*r-x*x-z*z,1e-9)),c[2]+z],1);Q=lambda n,m,o=0:[(o+i*m+j,o+(i+1)*m+j,o+(i+1)*m+j+1,o+i*m+j+1) for i in range(n-1) for j in range(m-1)]
        nb=lambda P:(P-c)/np.linalg.norm(P-c,axis=1,keepdims=True)
        P=np.concatenate([on(x,z,ER) for z in(up,up*.45+dn*.55,dn)]);s.strips(P,Q(3,n),nb(P),np.repeat([.50,1.,.86],n),mat((.60,.575,.55),.25),(0,),None,True,(0,-1,0))
        for r_,rr,co,o_ in((.0064,ER+.0003,iris,1.),(.0029,ER+.0005,(.006,.005,.005),1.)):
            t=np.arange(14)*2*math.pi/14;xx=r_*np.cos(t);zz=np.clip(r_*np.sin(t)+.0004,np.interp(xx,x,dn),np.interp(xx,x,up));P=np.concatenate([on(np.zeros(1),np.zeros(1)+.0002,rr),on(xx,zz,rr)]);s.strips(P,[(0,1+j,1+(j+1)%14) for j in range(14)],nb(P),np.concatenate([[1.6],np.where(zz>.0025,.35,.75)]) if r_>.005 else np.ones(15),mat(co,.10),(0,),None,True,(0,-1,0))
        P=on(np.array([-.0021,-.0009,-.0021,-.0009])*1.+.0000,np.array([.0026,.0026,.0014,.0014])*min(op,1.),ER+.0007);s.strips(P,[(0,1,3,2)],nb(P),np.ones(4),mat((.80,.82,.85),.3),(0,),None,True,(0,-1,0))
        ll=.0011 if s.m else .0018;xo=x*(1+.05*(u>.9));P0=on(xo,up-.0004,ER+.0021);P1=on(xo*1.01,up+ll,ER+.0024);s.strips(np.concatenate([P1,P0]),Q(2,n),nb(np.concatenate([P1,P0])),np.ones(2*n),mat((.050,.030,.026),.6),(0,),None,True,(0,-1,0))   # lashes
        U,Nu=front((HC[0]*0+EY[0]+x*1.04)*sg,EY[2]+up+.0052*np.sqrt(np.clip(1-u*u*.72,0,1))+.0004,0*x+.0002);P=np.concatenate([U,P1+[0,-.0001,0]]);N=np.concatenate([Nu,nb(P1)*.8+D3(0,-.2,-.35)]);s.strips(P,Q(2,n),N,np.repeat([.97,.80],n),skin,(0,),None,True,(0,-1,0))   # upper lid
        L_,Nl=front((EY[0]+x*1.04)*sg,EY[2]+dn-.0030*np.sqrt(np.clip(1-u*u*.8,0,1))-.0003,0*x+.0002);P2=on(x,dn+.0002,ER+.0012);P=np.concatenate([P2,L_]);N=np.concatenate([nb(P2)+D3(0,0,.5),Nl]);s.strips(P,Q(2,n),N,np.repeat([.93,.98],n)[:,None]*np.array([[1,.93,.92]]),skin,(0,),None,True,(0,-1,0))
    if glasses:
        g=mat(glasses,.3);C=lambda x,y,z:HC+A(x,y,z);bend=lambda x:-.0985+2.2*max(abs(x)-.012,0)**2*3
        for sg in(-1,1):
            for l,n,k,rr in((0,12,4,.0013),(1,6,3,.0022)):
                t=np.linspace(0,2*math.pi,n,endpoint=False)+math.pi/n;ring=[C(sg*.0335+.0215*np.sign(math.cos(a))*abs(math.cos(a))**.8,bend(sg*.0335+.0215*math.cos(a)),.0035+.0165*np.sign(math.sin(a))*abs(math.sin(a))**.8) for a in t];s.tube(ring+[ring[0]],rr,g,s.rigid(2),k,False,head=True,lv=(l,))
            s.tube([C(sg*.055,bend(.055),.0085),C(sg*.0745,-.062,.0085),C(sg*.0790,.008,.0045),C(sg*.0765,.022,-.008)],.0014,g,s.rigid(2),4,head=True)
        s.tube([C(-.0125,bend(0),.0055),C(0,bend(0)-.0012,.0075),C(.0125,bend(0),.0055)],.0013,g,s.rigid(2),4,head=True,lv=(0,))
    if buds:
        for sg in(-1,1):s.tube([H(sg*.0800,.004,-.006),H(sg*.0835,-.004,-.008),H(sg*.0835,-.008,-.034)],[.0055,.0055,.0030],mat('e9eaec',.3),s.rigid(2),6,head=True,lv=(0,))
Fig.head=head
# ------------------------------------------------------------------ hair: a close cap and flat pointed locks that run from the crown over it; each lock carries strands in its normals and shades
def cap_at(u,g=0.):r=CR+g;return CRC+u*(1/np.linalg.norm(u/r))
YL=[-.12,-.085,-.070,-.052,-.040,-.030,-.018,-.006,.010,.030,.045,.070,.110]
LINES=dict(short=[.074,.073,.071,.060,.036,.004,-.012,-.008,.026,.018,-.026,-.060,-.066],crop=[.080,.079,.077,.062,.040,.016,.004,.004,.028,.022,-.014,-.044,-.050],pulled=[.074,.073,.071,.062,.046,.028,.010,.004,.024,.012,-.030,-.052,-.056],
  back=[.078,.077,.075,.066,.048,.022,-.004,-.004,.026,.018,-.026,-.054,-.060],bald=[.30,.30,.30,.30,.30,.10,.035,.022,.026,.014,-.030,-.058,-.064],long=[.064,.064,.063,.055,.036,.014,-.012,-.030,-.045,-.055,-.065,-.075,-.075])
def capf(line,g,bump=None,rim=.004):
    hh=np.array(LINES[line])
    def f(P):
        h=P-HC;x=np.abs(h[:,0]);l=np.interp(h[:,1],YL,hh)+np.where(h[:,1]<-.055,.35*np.maximum(x-.040,0)-.10*x,0);d=ell(h,CRC,CR+A(*g));d=d if bump is None else d-bump(h);l=l.astype('f4');d=d+max(min(g)-.0022,0)*sst(.017,.0,h[:,2]-l)*(1 if rim<.008 else 0);return smax(d,l-h[:,2],min(rim,.002) if rim<.008 else rim)
    return f
def locks(s,layers,c,seed=4,crown=(.016,.40,1.),low=None,K=4,part=None,flat=0.,sweep=0.,fringe=.25,messy=1.,lv=(0,)):
    """layers: (start angle from the crown, length, count, height at root, at tip, half width)"""
    r=np.random.default_rng(seed);cr=un(crown);e1=un(np.cross(cr,[1,0,0]));e1=-e1 if e1[1]>0 else e1;e2=np.cross(cr,e1);PP,FF,NN,TT=[],[],[],[];n0=0;u=lambda al,ph:math.cos(al)*cr+math.sin(al)*(math.cos(ph)*e1+math.sin(ph)*e2)
    for li,(a0,da,n,h0,h1,w) in enumerate(layers):
        for i in range(n):
            ph=2*math.pi*(i+.5*(li%2)+r.uniform(-.28,.28))/n;fr=max(math.cos(ph),0)**2;L_=da*r.uniform(.82,1.22)*(1+fringe*fr*(li>1));sw=(r.uniform(.05,.42)*(1 if li>2 else .45))*messy+sweep*fr;w_=w*r.uniform(.8,1.2);lift=(r.uniform(0,.0030)+.0030*fr*(li>2))*messy
            lw=low or (lambda e:(.039+.008*math.sin(ph*9+li)+.003*li-1.0*max(abs(e[0])-.046,0) if e[1]<-.056 else float(np.interp(e[1],[-.056,-.040,-.028,-.018,-.004,.010,.030,.045,.070],[.030,.012,-.010,-.016,-.006,.018,.012,-.032,-.070]))))
            for _ in range(16):
                e=cap_at(u(a0+L_,ph+sw))
                if e[2]<lw(e):L_*=.9
                else:break
            e=cap_at(u(a0,ph))
            if L_<.14 or (e[1]<-.040 and e[2]<.058+.012*(li<2)):continue
            c_=[]
            for k in range(K+1):t=k/K;v=u(a0+L_*t,ph+sw*t*t);c_.append(cap_at(v)+v*((h0+(h1-h0)*t+.0030*math.sin(math.pi*min(t*1.15,1)))*(1-flat)+lift*t))
            c_=np.array(c_);tg=np.gradient(c_,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True);nr=(c_-CRC)/(CR**2);nr/=np.linalg.norm(nr,axis=1,keepdims=True);lt=np.cross(tg,nr);lt/=np.linalg.norm(lt,axis=1,keepdims=True)
            V=np.array([-1,-.36,.36,1.]);m=len(V);prof=np.array([-1.,.5,.45,-1.])+r.uniform(-.16,.16,m);jit=r.uniform(-.34,.34,m);sh=np.array([.60,1.10,.98,.62])*r.uniform(.84,1.16,m)*r.uniform(.80,1.18);tk=.0042;P=[]
            for k in range(K+1):
                t=k/K;wd=w_*(.62+.38*math.sin(math.pi*min(t*1.3+.18,1)*.5))*max(1-t**1.9,.03);kt=tk*(1-.55*t)
                for j in range(m):P.append(c_[k]+lt[k]*V[j]*wd+nr[k]*(prof[j]*kt if t<.99 else 0));NN.append(un(nr[k]+lt[k]*(V[j]*.62+jit[j]*(1 if t<.95 else .3))+tg[k]*(.25*(t-.4))));TT.append(sh[j]*(.70+.44*math.sin(math.pi*min(t*.95+.05,1)))*(1.0+.08*li/6))
            F=[(n0+k*m+j,n0+k*m+j+1,n0+(k+1)*m+j+1,n0+(k+1)*m+j) for k in range(K) for j in range(m-1)];x=np.array(P);q=F[m];fn=np.cross(x[q[1]-n0]-x[q[0]-n0],x[q[2]-n0]-x[q[0]-n0]);F=[q[::-1] for q in F] if fn@nr[1]<0 else F;PP+=P;FF+=F;n0+=len(P)
    s.strips(np.array(PP)+HC,FF,NN,TT,c,lv)
def strips(s,P,F,N,T,c,lv=(0,),wf=None,head=True,face=None):
    P=np.array(P,float);F=[(q[0],q[j],q[j+1]) for q in F for j in range(1,len(q)-1)];F=np.array(F);x=P[F];F=F[np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)>1e-10];wf=wf or s.rigid(2);T=np.array(T,float);T=T if T.ndim==2 else np.repeat(T[:,None],3,1);N=np.array(N,float);N/=np.linalg.norm(N,axis=1,keepdims=True)
    if face is not None:x=P[F];k=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])@np.array(face,float)<0;F=np.where(k[:,None],F[:,::-1],F)
    for l in lv:s._add(l,P,F,np.full(len(F),s.mt(c),int),N,wf(P),T,head)
Fig.locks=locks;Fig.strips=strips
LY=dict(short=[(1.60,.50,18,.0045,.0040,.0135),(1.24,.52,17,.0068,.0052,.0145),(.90,.60,17,.0098,.0068,.0150),(.52,.68,15,.0130,.0095,.0155),(.16,.70,9,.0145,.0118,.0150),(.0,.50,5,.0152,.0138,.0140)],
  crop=[(1.55,.40,20,.0020,.0020,.0120),(1.20,.45,18,.0036,.0030,.0135),(.85,.50,16,.0060,.0045,.0140),(.45,.55,12,.0085,.0065,.0140),(.0,.55,7,.0100,.0085,.0130)])
# ------------------------------------------------------------------ cloth
def at_rows(rows,z,i):r=sorted(rows);return float(np.interp(z,[q[0] for q in r],[q[i] for q in r]))
def shirtloft(s,ease,hem,flare=0.,drape=1.,waist=0.):
    """the torso with room; below the chest loose cloth hangs down instead of following the waist"""
    wv,dv=max(q[1] for q in s.tor if 1.1<q[0]<1.35),max(q[2] for q in s.tor if 1.1<q[0]<1.35);R=[]
    for z,w,d,y in s.tor:
        e=ease*np.interp(z,[1.20,1.40],[1,.45]);dn=max(0,1.17-z)
        if z<1.17:w=max(w,(wv*(.985 if s.m else .955)-waist*math.exp(-((z-1.05)/.09)**2))*drape+w*(1-drape)+flare*dn);d=max(d,dv*(1.0 if s.m else .99)*drape+d*(1-drape)+flare*dn*.8);y=y*.6
        R.append((z,w+e,d+e,y))
    z,w,d,y=min(R)
    if hem<z:R.append((hem-.02,w+flare*(z-hem),d+flare*(z-hem)*.8,y))
    return Loft(R,p=2.3 if s.m else 2.15)
def bustf(s,P,d,o):
    if s.m or s.kid:return d
    b=s.face.get('bust',1.)
    for sg in(-1,1):d=smin(d,ell(P,(sg*.071,-.050,1.222),(.056*b+o,.044*b+o,.060*b+o)),.05)
    return d
def sleeve(s,a,P,sl,r,N,fa=1.):
    """sl: end of the sleeve, 0..1 along the upper arm, 1..2 along the forearm; r: radii at shoulder, elbow, end"""
    k=s.f_*s.lk**.5;S=a.S-a.u*.012+A(-a.s*.006,0,-.011);r=(*r,);r0=r[0]*.86
    if sl<=1:
        T=sl*UA;t=(P-a.S)@a.u;d=limb(P,S,a.S+a.u*T,[0,.30,.55,1],np.array([r0,r[0]*.99,r[1],r[2]])*k,ext=(0,.3));g=P@np.cross(a.u,A(0,1,0)).astype('f4')
        d=d-.0042*fa*fold(t*62+2.4*np.sin(g*26+a.s)+1.3*N)*np.clip(t/T*1.6-.4,0,1);return smax(d,t-T,.0035),t-T
    n=sl-1;d=limb(P,S,a.E,[0,.22,.5,1],np.array([r0,r[0]*.97,r[0]*.90,r[1]])*k);e=limb(P,a.E,a.W,[0,.45,1],np.array([r[1],(r[1]+r[2])*.52,r[2]])*k);d=smin(d,e,.022);t=(P-a.E)@a.v;t2=(P-a.E)@a.u;g=np.exp(-(length(P-a.E)/.085)**2);q=P@A(13,17,5)
    d=d-.0062*fa*fold(t*88+3.4*np.sin(q+a.s)+N)*g-.0042*fa*np.exp(-((t-n*FA+.045)/.035)**2)*fold(t*120+2*N+np.sin(q*2))-.0036*fa*(1-g)*fold(t2*40+2.6*np.sin(q*1.3)+2*N);return smax(d,t-n*FA,.0035),t-n*FA
def neckhole(P,neck):
    """>0 inside the opening"""
    z0,fr,rx,ry=dict(crew=(1.453,.36,.0665,.066),tight=(1.464,.24,.0615,.062),scoop=(1.430,.62,.080,.078),vee=(1.447,.56,.068,.068),polo=(1.447,.42,.066,.066),boat=(1.448,.30,.090,.072))[neck];y=P[:,1]-.016;rho=np.sqrt((P[:,0]/rx)**2+(y/(ry*np.where(y>0,.91,1.)))**2)-1;return rho*min(rx,ry),P[:,2]-(z0+fr*np.clip(y,-.12,.07)+(-1.1*np.maximum(-.02-y,0)*np.maximum(1-np.abs(P[:,0])/.052,0) if neck=='vee' else 0))
def top(s,c,ease=.012,sl=.62,r=(.047,.053,.058),hem=.815,tuck=False,neck='crew',flare=0.,drape=1.,waist=0.,folds=1.,n=(1620,330),paint=(),trim=None,rib=.012,inner=None,open_=None,quilt=None,cuff=None,hemband=None,vox=.0052,over=None,name='top',fa=1.,slitz=None,line=(),far=True,extra=None,meld=True,vf=0.):
    s.openf=open_;s.tophem=hem
    lf=shirtloft(s,ease,hem if not tuck else .95,flare,drape,waist);N_=s.NS;fw=s.f_;rib=0 if neck=='scoop' else rib;bott=(over or getattr(s,'botf',None)) if meld and hem>.70 else None;trim=trim or c
    def body(P):
        d=bustf(s,P,lf(P),ease*.5)
        for a in s.arm.values():d=smin(d,limb(P,A(0,.016,1.411),A(a.s*(s.SX-.012),.008,ZS-.016),[0,.45,1],np.array([.053,.0505,.0425 if sl else .036])*(fw if fw==1 else .93)*s.lk**.5+ease*.45),.036)
        return d
    s.bodyf=body
    hz_=lambda P:hem if not slitz else hem+slitz*sst(.05,0,np.abs(P[:,1]))*sst(.06,.10,np.abs(P[:,0]))
    def f(P,cl=True):
        z=P[:,2];n_=N_(P);an=np.arctan2(P[:,0],-P[:,1]);lo=sst(1.30,1.02,z);d=body(P)
        if vf:d=d-vf*sst(1.25,.55,z)*fold(an*9+1.2*n_+.8*z)
        if quilt:
            zq,h,am=quilt;d=d-am*(np.abs(np.sin((z-zq)*math.pi/h))**.5-.55)*sst(1.45,1.40,z)-.0016*fold(an*16+3*n_+z*30)*(am>0)
        else:
            d=d-folds*1.25*(.0075*lo*fold(an*7+2.0*n_+9*z)+.0030*lo*fold(an*13-2.4*n_+17*z)*(ease>.009))-.0014*n_
            for sg in(-1,1):
                l=np.hypot(P[:,0]-sg*.146,z-1.325);t=np.arctan2(z-1.325,-sg*(P[:,0]-sg*.146));d=d-folds*.0055*np.exp(-((l-.105)/.062)**2)*fold(t*11+1.4*n_)
            if tuck:d=d-folds*.0070*np.exp(-((z-1.075)/.045)**2)*fold(z*82+2.2*np.sin(an*2+s.seed)+n_)
            elif hemband:d=d-folds*.0060*np.exp(-((z-hem-.075)/.035)**2)*fold(z*95+2.2*np.sin(an*2)+n_)
        if bott is not None and not tuck:d=smin(d,bott(P)-.0052+1.2*np.maximum(z-(ZW-.02),0),.014)
        if tuck:d=smax(d,1.005-z,.004)
        else:
            d=smax(d,hz_(P)-z,.004) if cl else np.maximum(d,hem-.035-z)
        if sl:
            for a in s.arm.values():
                e,te=sleeve(s,a,P,sl,r,n_,fa*folds)
                if quilt:t3=np.where((P-a.E)@un(a.u+a.v).astype('f4')<0,(P-a.S)@a.u,UA+(P-a.E)@a.v);e=e-quilt[2]*.8*(np.abs(np.sin(t3*math.pi/quilt[1]))**.5-.55)
                d=smin(d,e,.030)
        else:
            for a in s.arm.values():d=smax(d,-(limb(P,a.S+A(a.s*.016,0,.02),a.S+A(a.s*.03,0,-.075),[0,1],[.040*fw,.045*fw])),.006)
        rh,zz=neckhole(P,neck);d=smax(d,zz-.002,.005);d=smax(d,-smax(rh,-zz,.004),.0030)
        if rib:d=smin(d,smax(smax(np.abs(rh-.0015)-.0036,np.abs(zz+.004)-rib*.5,.002),body(P)-.006,.002),.0025)
        if open_ is not None:d=smax(d,np.where(P[:,1]<-.0,open_(P),-.05).astype('f4'),.004)
        if extra is not None:d=extra(P,d)
        return d
    def quiltg(P):
        v=np.sin((P[:,2]-quilt[0])*math.pi/quilt[1])
        if sl:
            for a in s.arm.values():
                t=(P-a.S)@a.u;m=(np.minimum(seg(P,a.S,a.E),seg(P,a.E,a.W))<.078)&(t>.09)&(lf(P)>.012);t3=np.where((P-a.E)@un(a.u+a.v)<0,t,UA+(P-a.E)@a.v);v=np.where(m,np.sin(t3*math.pi/quilt[1]),v)
        return v.astype('f4')
    s.topf=f;s._q=quilt[1] if quilt else 0;s._hz=min(.80,hem+.16)
    if neck in('scoop','vee','boat','polo') and inner is None:nf=s.neckf();g=lambda P:smax(smin(body(P)+.007+ease*.4,nf(P)-.0010+.0045*sst(1.425,1.452,P[:,2]+.25*P[:,1]),.012),ell(P,(0,-.012,1.405),(.092 if neck!='boat' else .108,.098,.070)),.002);s.sdf(g,A(-.13,-.14,1.32),A(.13,.12,1.49),.0050,(230,44),s.skin,lambda P:s.headw(P)*sst(1.42,1.45,P[:,2])[:,None]+spinef(s)(P)*(1-sst(1.42,1.45,P[:,2]))[:,None],keep=lambda P:(s.TOR(P)>-.02)&(nf(P)>-.004),far=False)
    X=max(abs(a.W[0]) for a in s.arm.values())+max(.09,max(r)+.03) if sl>1 else max(abs(a.E[0]) for a in s.arm.values())+.05 if sl else .24;pt=[]
    Y0=min(-.20-ease-s.belly*1.9-flare*.4,min(a.W[1] for a in s.arm.values())-max(.08,max(r)+.03) if sl>1 else -.2);Y1=max(.19+ease+flare*.4,max(a.E[1] for a in s.arm.values())+max(.09,max(r)+.03))
    if rib and trim is not c:pt.append((lambda P:smax(neckhole(P,neck)[0]-.0062,-rib*.55-.004-neckhole(P,neck)[1],.001),trim,None))
    if hemband:pt.append((lambda P:np.maximum(P[:,2]-hem-hemband,np.abs(P[:,0])-.24),trim,None))
    if cuff:pt.append((lambda P:np.min([np.where((length(P-(a.W if sl>1 else a.E))<.19)&(length(np.cross(P-(a.E if sl>1 else a.S),a.v if sl>1 else a.u))<.080),((sl*UA-(P-a.S)@a.u) if sl<=1 else ((sl-1)*FA-(P-a.E)@a.v))-cuff,.05) for a in s.arm.values()],axis=0).astype('f4'),trim,None))
    dk=mat(tuple(.60*q for q in c[:3]),.95)   # the end faces of cloth lie in shade
    if sl:pt.append((lambda P:np.min([np.where((length(P-(a.S+a.u*sl*UA if sl<=1 else a.E+a.v*(sl-1)*FA))<.070),(sl*UA-(P-a.S)@a.u if sl<=1 else (sl-1)*FA-(P-a.E)@a.v)-.0016,.05) for a in s.arm.values()],axis=0).astype('f4'),dk,None))
    def keep(P):   # nothing of the inside that nobody sees
        return ~((s.TOR(P)<-.014)&(P[:,2]<1.41)&(P[:,2]>hem+.05))
    s.sdf(f if tuck else (lambda P:f(P,False)),A(-X,Y0,min(hem-.03 if not tuck else .99,min(a.W[2] for a in s.arm.values())-max(.05,max(r)+.01) if sl>1 else 9)-.02),A(X,Y1,1.52),vox,n,c,(s.topw if not tuck else s.bodyw) if hem>.66 else s.coatw(),pt+list(paint),keep=keep,sm=7,line=line+((lambda P:quiltg(P),) if quilt else ()),far=far,infl=.0035,trim=None if tuck else (lambda P:(P[:,2]-hz_(P)-9*((np.abs(P[:,0])>.30)&(P[:,2]<0)))),ff=f,src=True,liner=.022 if hem>.7 else .045)
Fig.top=top
LEGR=dict(tapered=[(.97,.078,.090,.006),(.83,.078,.089,.002),(.70,.0725,.080,-.002),(.58,.0660,.0725,-.004),(.482,.0610,.0665,-.004),(.36,.0580,.0645,.006),(.22,.0520,.0590,.008),(.10,.0470,.0580,.008)],
  straight=[(.97,.079,.091,.006),(.83,.080,.091,.002),(.70,.0755,.083,-.001),(.58,.0705,.0775,-.002),(.482,.0670,.0740,-.001),(.36,.0650,.0725,.004),(.22,.0625,.0715,.006),(.08,.0615,.0735,.008)],
  wide=[(.97,.080,.093,.006),(.83,.084,.098,.004),(.70,.0835,.097,.003),(.58,.0835,.096,.003),(.482,.0835,.0955,.003),(.36,.0835,.0955,.004),(.22,.0835,.0965,.006),(.05,.0835,.0980,.006)],
  slim=[(.97,.077,.088,.006),(.83,.0755,.0855,.002),(.70,.0680,.0755,-.002),(.58,.0605,.0665,-.005),(.482,.0550,.0600,-.005),(.36,.0535,.0595,.010),(.22,.0490,.0560,.006),(.10,.0510,.0610,.002)],
  tights=[(.97,.0760,.0870,.006),(.83,.0790,.0850,.002),(.70,.0715,.0785,-.002),(.60,.0625,.0685,-.005),(.482,.0515,.0570,-.006),(.36,.0515,.0580,.012),(.22,.0400,.0445,.007),(.10,.0330,.0400,.005)],
  shorts=[(.97,.080,.092,.006),(.83,.085,.096,.003),(.70,.0870,.0965,.001),(.58,.0885,.0985,.000),(.45,.0890,.0995,.000)],
  run=[(.97,.080,.092,.006),(.83,.0880,.0990,.004),(.70,.0935,.1050,.003),(.55,.0965,.1100,.003)])
def trousers(s,c,cut='straight',hem=.075,n=(1180,265),folds=1.,cuff=None,band=None,trim=None,paint=(),wz=1.045,vox=.0056,crease=False,ease=0.,knees=None,line=()):
    k=s.lk*(1. if s.m else (.97 if cut in('wide','straight') else 1.));L_=Loft([(z,min(a*k+ease,.0865 if z>.75 else .0800),b*k+ease,y) for z,a,b,y in LEGR[cut]],.018);short=cut in('shorts','run');trim=trim or shade(c,.8);tight=cut=='tights';fo=folds*(.25 if tight else 1)
    def smooth(P):
        x=np.abs(P[:,0]);q=P.copy();q[:,0]=x-HX;iz=np.interp(P[:,2],[.50,.64,.76],[1.,1.05,1.12]).astype('f4');q[:,0]=np.where(q[:,0]<0,q[:,0]/iz,q[:,0]);d=smax(L_(q),.0022-x,.006);t=smin(s.TOR(P)-.005,ell(np.stack([x,P[:,1],P[:,2]],1),(.062,.050,.885),(.072*(1 if s.m else 1.05),.058,.080)),.03)
        return smin(d+.8*np.maximum(P[:,2]-.935,0),smax(t,(.836 if not tight else .848)-P[:,2]+.35*x,.03),.040)
    def f(P,cl=True):
        x=np.abs(P[:,0]);n_=s.NS(P);z=P[:,2];an=np.arctan2(x-HX,-P[:,1]);d0=smooth(P);sd=np.where(P[:,0]>0,1.3,0.);d=d0
        if fo:
            b=np.clip(P[:,1]/.05,-1,1);kn=np.exp(-((z-.49)/.060)**2);rl=np.hypot(z-.855,x-.040);rd=np.arctan2(z-.855,x-.040)
            d=d-fo*(.0040*np.exp(-((rl-.09)/.05)**2)*(P[:,1]<0)*fold(rd*9+1.5*n_+sd)+.0036*sst(.93,.72,z)*fold(an*3+2.4*n_+z*22+sd))
            if not short:d=d-fo*(.0062*kn*(.35+.65*np.clip(b+.4,0,1))*fold(z*120+2.0*np.sin(an*1.5+n_)+n_+sd)+.0062*np.exp(-((z-hem-.075)/.045)**2)*fold(z*100+2.4*np.sin(an+1.5*n_+sd))+.0036*np.exp(-((z-.64)/.06)**2)*fold(z*58+2*np.sin(an+1)+2.6*n_+sd))
            else:d=d-fo*.0050*sst(.80,.62,z)*fold(an*4+2.6*n_+sd)
        if crease:d=d-.0035*np.exp(-(np.abs(x-HX)/.006)**2)*(P[:,1]<0)*sst(.84,.76,z)
        d=smax(d,hem-z,.004) if cl else np.maximum(d,hem-.03-z);return smax(d,z-wz,.004)
    s.botf=smooth;pt=[]
    if band is not None:pt.append((lambda P:wz-band-P[:,2],trim,None))
    if cuff:pt.append((lambda P:P[:,2]-hem-cuff,trim,None))
    s.sdf(lambda P:f(P,False),A(-.21,-.17-s.belly,hem-.04),A(.21,.18,wz+.02),vox,n,c,lambda P:s.bodyw(P,arms=False),pt+list(paint),sm=6,line=line,trim=lambda P:P[:,2]-hem,ff=f,src=True,liner=.03);return f
Fig.trousers=trousers
def bareleg(s,top_,sock=None,sk=(.14,.88),n=(620,130),feet=False,flag=0):
    """leg skin from under the hem into the shoe, with a sock"""
    L_=s.Lsk
    def f(P):x=np.abs(P[:,0]);q=P.copy();q[:,0]=x-HX;kn=np.exp(-((P[:,2]-.485)/.030)**2);d=L_(q)-.0035*kn*np.exp(-((x-HX)/.030)**2)*(P[:,1]<0);d=d-(.0022*sst(sk[0]+.004,sk[0]-.002,P[:,2]) if sock else 0);return smax(smax(d,P[:,2]-top_,.004),.045-P[:,2],.003)
    c=(*s.skin[:3],.5,0,flag);wm=lambda P:(1+(.10*np.exp(-((P[:,2]-.485)/.05)**2))[:,None]*np.array([.2,-.8,-.8]));s.sdf(f,A(-.2,-.14,.03),A(.2,.14,top_+.01),.0044,n,c,s.legw,[(lambda P:P[:,2]-sk[0],sock,None)] if sock else [],tone=wm)
Fig.bareleg=bareleg
CURL=dict(relax=[(22,30,18),(28,34,20),(32,38,22),(36,40,24)],fist=[(80,95,55)]*4,hold=[(62,72,40)]*4,cup=[(40,52,28),(42,54,30),(44,56,30),(50,58,32)],flat=[(8,10,6)]*4,phone=[(38,48,25)]*4,book=[(28,30,15)]*4,hook=[(48,88,40)]*4,run=[(62,70,40),(66,72,40),(68,74,42),(70,74,44)])
THUMB=dict(relax=(.50,.45,1.),fist=(.35,1.0,.75),hold=(.35,1.,.75),cup=(.75,.95,.55),flat=(.6,.2,1.),phone=(.55,.62,1.),book=(.6,-.2,1.),hook=(.35,.8,.9),run=(.30,.95,.80))
def handf(a,k=1.):
    """hand field: metacarpals melted into a palm, jointed fingers, thumb with its ball; f along the hand, n out of the palm, t towards the thumb"""
    W_,f,n,t=[np.asarray(v,'f4') for v in(a.W,a.f,a.n,a.t)];cur,th=CURL[a.grip],THUMB[a.grip];pts=[a.W];palm,fing=[],[]
    for i,(o,l,r,*ph) in enumerate([(.0275,.092,.0083,.043,.026,.021),(.0090,.096,.0085,.047,.029,.022),(-.0095,.093,.0081,.043,.027,.022),(-.0270,.085,.0072,.034,.021,.019)]):
        p=W_+(f*l+t*o-n*.002*(i in(0,3)))*k;palm.append((W_+(f*.012+t*o*.55)*k,p,.0125*k,(r+.0022)*k));base=un(f+t*math.tan(math.radians([2,.5,-1.5,-4][i])));ang=0
        for q,L_ in enumerate(ph):ang+=cur[i][q];e=p+(base*math.cos(math.radians(ang))+n*math.sin(math.radians(ang))).astype('f4')*L_*k;fing.append((p,e,r*k*(1-.07*q),r*k*(1-.07*q-.08)));p=e
        pts.append(p)
    p0=W_+(f*.024+t*.020+n*.006)*k;d=un(t*th[0]+n*th[1]+f*th[2]).astype('f4');p1=p0+d*.046*k;d2=un(d+(f*.4-t*.25)+(-t*.9 if a.grip in('fist','hold','run') else 0)).astype('f4');p2=p1+d2*.046*k;pts.append(p2);palm.append((p0,p1,.0155*k,.0115*k));fing.append((p1,p2,.0108*k,.0082*k))
    def g(P):
        d=None
        for x,y,r0,r1 in palm:e=limb(P,x,y,[0,1],[r0,r1]);d=e if d is None else smin(d,e,.016)
        for x,y,r0,r1 in fing:d=smin(d,limb(P,x,y,[0,1],[r0,r1]),.0055)
        return d
    return g,pts
def arms(s,frm=.45,n=(540,150),flag=0,glove=None,far=True):
    """skin from inside the sleeve to the finger tips; frm as sl of the sleeve"""
    for a in s.arm.values():
        g,pts=handf(a,(1.0 if s.m else .93)*(.97 if s.kid else 1));k=s.f_*s.lk**.5;up=(sst(-.03,.03,0))
        def f(P,a=a,g=g):
            tv=(P-a.E)@a.v;d=limb(P,a.E,a.W,[0,.25,.6,1],np.array([.0395,.0405,.0335,.0265])*k,flat=(a.n.astype('f4'),1.10));d=smin(d,g(P),.016)
            if frm<=1:
                d=smin(d,limb(P,a.S,a.E,[0,.35,.75,1],np.array([.041,.0455,.0405,.0375])*k),.02);cutp=(P-a.S)@a.u-frm*UA if frm<=1 else tv-(frm-1)*FA
                d=smax(d,-np.where((P-a.E)@un(a.u+a.v).astype('f4')<0 if frm<=1 else True,cutp,.05).astype('f4'),.003)
            else:d=smax(d,(frm-1)*FA-tv,.003)
            return d
        q=np.array(pts+[a.W+a.f*.1]+([a.E,a.S+a.u*frm*UA] if frm<=1 else [a.E+a.v*(frm-1)*FA]));R=a.W;tone=lambda P,R=R,a=a:1+(sst(.055,.10,(P-R)@a.f)*.5)[:,None]*np.array([.03,-.10,-.10]);c=glove or (*s.skin[:3],.5,0,0);full=frm<=1.45
        pt=[] if glove or not flag else [(lambda P,a=a:np.where(True,(P-a.W)@a.v+.012,0).astype('f4'),(*s.skin[:3],.5,0,flag),None)]
        s.sdf(f,q.min(0)-.05,q.max(0)+.05,.0032,(n[0] if full else int(n[0]*.80),n[1] if full else int(n[1]*.7)),c,s.armw(a),pt,tone=None if glove else tone,eps=.0008)
Fig.arms=arms
# ------------------------------------------------------------------ shoes; local frame: x outwards, f forward from the ankle, z height
def shell(q,sz=1.,pt=0.):
    q=q.copy();q[:,2]=(q[:,2]-.012)/sz+.1035;q[:,1]=q[:,1]*(1-pt*sst(.10,.2,q[:,1]));x=np.abs(q[:,0]-.003);d=smin(ell(q,(.003,.128,.126),(.0475,.088,.0395)),ell(np.stack([x,q[:,1],q[:,2]],1),(.016,.142,.124),(.0310,.070,.0365)),.02);d=smin(d,ell(q,(.001,.060,.138),(.0415,.105,.050)),.03);d=smin(d,ell(q,(0,-.016,.133),(.0385,.057,.062)),.03);return smin(d,ell(q,(0,.002,.1775),(.0420,.0455,.050)),.03)*min(1,sz)
def fsk(q,u=0.,v=0.):return np.maximum(np.interp(q[:,1],[-.075,-.045,.0,.06,.10],[.058,.050,.036,.030,.026])+u-q[:,2],q[:,1]-.128+v+7*q[:,0]**2)
def shoes(s,kind='sneaker',c=None,sole=None,trim=None,lace=None,n=(290,54)):
    c=c or mat('e6e6e3',.6);sole=sole or mat('dcdad4',.7);trim=trim or shade(c,.75);lace=lace or mat('f0efec',.8);hs=.215/.2145*(.97 if not s.m else 1)
    kw=dict(sneaker=dict(col=.092,so=.027,sz=.90),runner=dict(col=.090,so=.032,sz=.90),canvas=dict(col=.088,so=.026,sz=.86),high=dict(col=.150,so=.026,sz=.88),leather=dict(col=.080,so=.014,sz=.86,pt=.06),flat=dict(col=.088,so=.010,sz=.84,pt=.05),boot=dict(col=.235,so=.024,sz=1.),ankle=dict(col=.165,so=.022,sz=.92,pt=.05),slide=dict(col=.0,so=.028,sz=.9),cloth=dict(col=.088,so=.012,sz=.86))[kind];col_,so,sz,pt_=kw['col'],kw['so'],kw['sz'],kw.get('pt',0.)
    for i,sg in enumerate((-1,1)):
        loc=lambda P,sg=sg:np.stack([(P[:,0]-sg*HX)*sg/hs,-P[:,1]/hs,P[:,2]],1)
        up=lambda q:shell(q,sz,pt_)
        def f(P,loc=loc):
            q=loc(P);f_,z=q[:,1],q[:,2];d0=up(q)
            if kind in('boot','ankle','high'):d0=smin(d0,limb(q,A(0,.004,.07),A(0,.0,.26),[0,.5,1],[.043,.045,.049],flat=(A(0,1,0),.94)),.03)
            d=smax(d0,z-.088,.004) if kind in('flat','cloth') else smax(d0,z-(col_-(.45 if kind in('sneaker','runner','canvas') else .75 if kind in('leather','cloth','flat') else .05)*np.clip(f_,-.03,.05)),.004)
            if kind=='flat':d=d+.0028*sst(.0020,-.0010,fsk(q))
            if kind=='cloth':d=d+.0028*sst(.0020,-.0010,fsk(q,.010,.012))
            if kind in('sneaker','runner','canvas','high'):   # throat with tongue and rows of laces
                th=np.exp(-(np.maximum(np.abs(q[:,0])-.019,0)/.004)**2)*sst(.135,.125,f_)*sst(.0,.012,f_);d=d+.0030*th
                d=smin(d,smax(d0-.0012,np.maximum(np.abs(q[:,0])-.0165,np.maximum(z-col_-.012,.02-f_)),.003),.002)
            return smax(d,.008-z,.002)
        spf=lambda q:np.maximum(q[:,1]-.16,0)**2*3
        P_=[]
        if kind=='flat':P_.append((lambda P,loc=loc:fsk(loc(P)).astype('f4'),s.skin,.012))
        if kind=='cloth':P_.append((lambda P,loc=loc:fsk(loc(P),.010,.012).astype('f4'),lace,.012))
        if kind in('sneaker','runner'):P_.insert(0,(lambda P,loc=loc:(lambda q:np.maximum(-.030-q[:,1],0)*0+np.maximum(q[:,1]+.034+.25*(q[:,2]-.06),so-q[:,2]))(loc(P)),trim,None))
        if kind=='runner':P_.insert(0,(lambda P,loc=loc:(lambda q:np.maximum(np.abs(q[:,1]-.055-.55*(q[:,2]-.05))-.0075,np.maximum(so-q[:,2],q[:,2]-.072)))(loc(P)),lace,.010))
        if kind=='canvas' or kind=='high':P_.insert(0,(lambda P,loc=loc:(lambda q:np.maximum(.176-q[:,1],so-q[:,2]))(loc(P)),sole,None))
        lo,hi=A(sg*HX-.07,-.27,-.01),A(sg*HX+.07,.085,col_+.03 if kind!='boot' else .262);s.sdf(f,lo,hi,.0032,n,c,s.shoew(i),P_,eps=.001,npaint=P_[-1:]);s.sole(i,sg,up,loc,so,hs,kind,sole,sz)
        if kind in('sneaker','runner','canvas','high'):
            inw=lambda x,f_,z:np.array([sg*HX+sg*x*hs,-f_*hs,z])
            if kind=='high':
                for z_ in(.108,.126):s.tube([onto(f,inw(x,.13,z_+.004*(x>0)),(0,1,0))-np.array([0,.0022,0]) for x in(-.019,-.007,.007,.019)],.0024,lace,s.shoew(i),4,False,lv=(0,))
            for f_ in((.050,.070,.090,.110) if kind!='high' else (.088,.104,.120)):
                q=[onto(f,inw(x,f_+.004*(x>0),.14),(0,0,-1))+np.array([0,0,.0024]) for x in(-.021,-.007,.007,.021)];s.tube(q,.0024,lace,s.shoew(i),4,False,lv=(0,))
        if kind in('leather',):
            inw=lambda x,f_,z:np.array([sg*HX+sg*x*hs,-f_*hs,z])
            for f_ in(.060,.075,.090):s.tube([onto(f,inw(x,f_,.14),(0,0,-1))+np.array([0,0,.0008]) for x in(-.012,0,.012)],.0018,trim,s.shoew(i),4,False,lv=(0,))
def sole_(s,i,sg,up,loc,so,hs,kind,c,kwz=.9):
    """a clean band round the foot: outline cast from inside against the shoe at sole height"""
    ov=dict(runner=.0060,leather=.0030,flat=.0015,cloth=.0020,slide=.006).get(kind,.0042);inv=lambda q:np.stack([sg*HX+sg*q[...,0]*hs,-q[...,1]*hs,q[...,2]],-1)
    for lv,n in((0,24),(1,10)):
        O=[]
        for t in np.arange(n)*2*math.pi/n:
            d=D3(math.sin(t),math.cos(t),0);b=D3(0,.075+.085*math.cos(t)*abs(math.cos(t)),.0915*(kwz-1)*0+.036*kwz);q=b+d*.2
            for _ in range(60):q=q-d*float(np.clip(up(q[None].astype('f4'))[0],-.02,.02))*.7
            O.append(q[:2]+un(d+D3(0,0,0))[:2]*ov)
        O=np.array(O);sp=np.maximum(O[:,1]-.16,0)**2*3.;hz=so+0*O[:,0]+(.006*sst(-.0,-.05,O[:,1]) if kind=='runner' else 0)+(.003*sst(.16,.21,O[:,1]) if kind in('sneaker','canvas','high') else 0)
        cen=O.mean(0);rin=cen+(O-cen)*.90;R=[np.c_[rin,hz+.001],np.c_[O,hz-.002],np.c_[O,sp+.004],np.c_[cen+(O-cen)*.97,sp]];P=np.concatenate([inv(r) for r in R]);F=[];P=np.concatenate([P,inv(np.array([[cen[0]*0,f_,0.] for f_ in(.19,.115,.03,-.035)]))])
        for r in range(3):
            for j in range(n):F.append((r*n+j,r*n+(j+1)%n,(r+1)*n+(j+1)%n,(r+1)*n+j))
        for j in range(n):
            j2=(j+1)%n;kk=[int(np.argmin(np.abs(np.array([.19,.115,.03,-.035])-O[v,1]))) for v in(j,j2)];F.append((3*n+j,3*n+j2,4*n+kk[0]))
            if kk[0]!=kk[1]:F.append((3*n+j2,4*n+kk[1],4*n+kk[0]))
        if sg<0:F=[q[::-1] for q in F]
        F=[q[::-1] for q in F];s.poly(P,F,c,s.shoew(i),45,lv=(lv,))
Fig.shoes=shoes;Fig.sole=sole_
# ------------------------------------------------------------------ details of clothes
def neckf(s):q=dict(MAN if s.m else FEM);q.update(s.face);return headf(q,(1. if s.m else .86)*(.92 if s.kid else 1))
Fig.neckf=neckf
def blk(x,z,hx,hz,r=.004):
    """paint field of a rounded block on the chest"""
    return lambda P:np.maximum(np.hypot(np.maximum(np.abs(P[:,0]-x)-hx+r,0),np.maximum(np.abs(P[:,2]-z)-hz+r,0))-r+np.minimum(np.maximum(np.abs(P[:,0]-x)-hx+r,np.abs(P[:,2]-z)-hz+r),0),P[:,1]+.03).astype('f4')
def disc(x,z,r):return lambda P:np.maximum(np.hypot(P[:,0]-x,P[:,2]-z)-r,P[:,1]+.03).astype('f4')
def snap(f,P,o,n=12):
    """points -> the surface of f raised by o, with normals"""
    P=np.array(P,float);o=np.broadcast_to(np.asarray(o,float),len(P))
    for _ in range(n):N=grad(f,P,.004);P=P-N*np.clip(pf(f,P)-o,-.03,.03)[:,None]*.85
    return P,grad(f,P,.006)
def spinef(s):
    f=lambda P:s.bodyw(P,arms=False);f.att=1;return f
def patch(s,X,Z,c,o=.003,back=False,wf=None,f=None,rim=True):
    """cloth patch on the front (or back) of the top: pocket, print, panel"""
    f=f or s.topf;X,Z=np.array(X,float),np.array(Z,float);n,m=X.shape;P=np.stack([X.ravel(),np.full(X.size,.34 if back else -.34),Z.ravel()],1);P=march(f,P,(0,-1 if back else 1,0));P,N=snap(f,P,o,4);h=np.nan_to_num(s.lift(0,P,N));P=P+N*np.maximum(np.clip(h,-.01,.015)+max(o,.0015),0)[:,None];s.sheet_n(P.reshape(n,m,3),N.reshape(n,m,3),c,wf or spinef(s),o+.001 if rim else 0)
def sheet_n(s,G,N,c,wf,rim=0.,lv=(0,),face=None,head=False,tone=None):
    """one-sided patch with given normals and a turned-down rim"""
    G=np.asarray(G,float);n,m=G.shape[:2];F=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n-1) for j in range(m-1)];P=G.reshape(-1,3);Q=np.asarray(N,float).reshape(-1,3)
    x=P[list(F[len(F)//2])];
    if np.cross(x[1]-x[0],x[2]-x[0])@Q[F[len(F)//2][0]]<0:F=[q[::-1] for q in F]
    s.poly(P,F,c,wf,head=head,N=Q,lv=lv,tone=tone)
    if rim:
        ed=[j for j in range(m)]+[i*m+m-1 for i in range(1,n)]+[(n-1)*m+j for j in range(m-2,-1,-1)]+[i*m for i in range(n-2,0,-1)];e=np.array(ed);k=len(e);P2=np.concatenate([P[e],P[e]-Q[e]*rim]);cen=P.mean(0);F2=[]
        for i in range(k):
            a,b=i,(i+1)%k;q=(a,b,k+b,k+a);x=P2[list(q)];F2.append(q if np.cross(x[1]-x[0],x[2]-x[0])@(x.mean(0)-cen)>0 else q[::-1])
        s.poly(P2,F2,c,wf,30,head=head,lv=lv)
def band(s,pts,wd,th,c,f=None,wf=None,o=.0012,n=None,lv=(0,1),side=None):
    """strap laid over the figure: pts are guides, refined and pressed onto the surface"""
    f=f or s.topf;p=np.array(pts,float)
    if n:t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,t[-1],n);p=np.stack([np.interp(u,t,p[:,i]) for i in range(3)],1)
    P,N=snap(f,p,o)
    for _ in range(2):N[1:-1]=N[1:-1]+.5*(N[:-2]+N[2:]);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)
    if n and np.ndim(wd):wd=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(wd)),wd)
    t=np.gradient(P,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);b=np.cross(t,N);hw=np.broadcast_to(np.asarray(wd,float),len(P))[:,None]*.46
    for l in lv:
        up=np.stack([s.lift(l,P+b*hw*k,N) for k in(-1,-.5,0,.5,1)]);md=np.stack([s.lift(l,(P[1:]+P[:-1])/2+(b*hw*k)[1:],N[1:]) for k in(-1,0,1)])
        h=np.full((3,len(P)),np.nan);import warnings
        with warnings.catch_warnings():warnings.simplefilter('ignore');h[0]=np.nanmax(up,0);m_=np.nanmax(md,0);h[1,1:]=m_;h[2,:-1]=m_;h=np.nanmax(h,0)
        h=np.where(np.isnan(h),0,np.clip(h,-.012,.022)+max(o,.0015)-o);h[1:-1]=np.maximum(h[1:-1],.5*(h[:-2]+h[2:]));s.strap(P+N*h[:,None],N,wd,th,c,wf or spinef(s),lv=(l,))
def button(s,p,r,c,f=None,back=False,wf=None,n=6,o=.0035):
    f=f or s.topf;P=march(f,np.array([[p[0],.34 if back else -.34,p[1]]]),(0,-1 if back else 1,0));P,N=snap(f,P,o,3);p,N=P[0],N[0];h=float(np.nan_to_num(s.lift(0,p[None],N[None])[0]));p=p+N*max(h+o,0);u=un(np.cross(N,[0,0,1.]));v=np.cross(N,u);t=np.arange(n)*2*math.pi/n;R=[p+(u*math.cos(a)+v*math.sin(a))*r for a in t];B=[q-N*.004 for q in R];F=[tuple(range(n))]+[(j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n)];x=np.array(R);F=[q[::-1] for q in F] if np.cross(x[1]-x[0],x[2]-x[0])@N<0 else F;s.poly(R+B,F,c,wf or spinef(s),30,lv=(0,))
def placket(s,z0,z1,c,bt=None,w=.030,nb=0,o=.0014,x=0.):
    qu=getattr(s,'_q',0);o=max(o,.0028 if w<.02 else o);z=np.linspace(z0,z1,max(3,int(abs(z0-z1)/(qu/3.6 if qu else .075 if abs(z0-z1)>.25 else .036))+1));P=march(s.topf,np.stack([0*z+x,0*z-.34,z],1),(0,1,0));s.band(P,w,.0022,c,o=o,lv=(0,))
    for q in np.linspace(z0-.018 if nb>1 else z0-.02,z1+.03,nb):s.button((x,q),.0058,bt or shade(c,.8),o=o+.0036)
def collar(s,c,kind='shirt',f=None,stand=.030,leaf=.047,gap=16,point=.030,lv=(0,1)):
    """a turned-down collar: from the fold round the neck out and down onto the shoulders"""
    f=f or s.bodyf;n=17;t=np.linspace(-180+gap,180-gap,n);G=[];inn=[];nf=s.neckf()
    def ring_(a,z):
        r=math.radians(a);u=np.linspace(.035,.095,61);Q=np.stack([math.sin(r)*u,.016+math.cos(r)*u,0*u+z],1);return max(float(np.interp(0,pf(nf,Q),u)),.040)
    for a in t:   # angle from the back; +-180 is the front
        r=math.radians(a);x,y=math.sin(r),math.cos(r);fr=sst(100,165,abs(a));zc=1.453+.40*(y*.066);R=.063
        zt=zc+stand*(1-.42*fr);R=ring_(a,zt)+.0045;top=D3(x*R,.016+y*R,zt);mid=D3(x*(R+.009),.016+y*(R+.009),zt-.012);bk=max(-math.cos(math.radians(180-abs(a))),0);d=un(D3(x*(1.0+.25*fr),y*(1-.55*fr),-.62-1.15*fr-1.3*bk**2));pt_=leaf+point*fr**2;edge=mid+d*pt_;hold=mid*.5+edge*.5+D3(x,y,0)*.003;inn.append([D3(x*(R-.0015),.016+y*(R-.0015),zc-.030),top-D3(x,y,0)*.0012+D3(0,0,.0006)]);G.append([top,mid,hold,edge])
    G=np.array(G);q=G[:,1:].reshape(-1,3);v=pf(f,q).astype(float);nn=grad(f,q,.004);need=np.tile([.007,.0055,.0045],n);ps=np.maximum(need-v,0).reshape(n,3)
    for _ in range(2):ps[1:-1]=np.maximum(ps[1:-1],.25*ps[:-2]+.5*ps[1:-1]+.25*ps[2:])
    q=q+nn*ps.reshape(-1)[:,None];G[:,1:]=q.reshape(n,3,3)
    s.sheet(G[:,::-1],.0022,c,lambda P:spinef(s)(np.minimum(P,[9,9,1.40])),rim=True,ang=70,lv=lv);s.sheet(np.array(inn)[:,::-1],-.0020,shade(c,.8),spinef(s),rim=False,ang=70,lv=(0,))
def hoodf(s,o=0.):
    k=1.72/1.74;HR=[(0,-.094,1.498,.0125),(.034,-.086,1.522,.0150),(.066,-.055,1.548,.0165),(.083,-.008,1.570,.0170),(.078,.042,1.582,.0175),(.046,.080,1.580,.019),(0,.094,1.576,.020)];HR=[(x*k,y*k+.004,(z-.098)*k-.004,r+o) for x,y,z,r in HR];N_=s.NS
    def f(P):
        q=P.copy();q[:,0]=np.abs(q[:,0]);d=None
        for a,b in zip(HR,HR[1:]):e=limb(q,A(*a[:3]),A(*b[:3]),[0,1],[a[3],b[3]]);d=e if d is None else smin(d,e,.012)
        for a,b in zip(HR[1:],HR[2:]):d=smin(d,limb(q,A(*a[:3])+A(.010,.004,-.026),A(*b[:3])+A(.012,.008,-.030),[0,1],[a[3],b[3]]),.018)
        p=smin(ell(q,(0,.102,1.402),(.122,.034+o,.068),Rx(16)),ell(q,(0,.120,1.345),(.090,.030+o,.070),Rx(8)),.04);n=N_(P);d=smin(d,p,.040);an=np.arctan2(P[:,0],1.49-P[:,2]);bk=sst(.05,.10,q[:,1]);return d-.0045*bk*fold(an*5+2.0*n)-.0022*fold(P[:,2]*60+an*4+2*n)
    return f
def hood(s,c,n=(600,110),cord=None,o=0.):
    f=hoodf(s,o);s.sdf(f,A(-.16,-.13,1.25),A(.16,.19,1.52),.0046,n,c,s.rigid(1),src=True);t0=s.topf;s.topu=lambda P:np.minimum(t0(P),f(P))
    if cord:
        for sg in(1,-1):P=march(s.topu,np.array([[sg*x,-.30,z] for x,z in((.022,1.392),(.027,1.365),(.030,1.330),(.030,1.290),(.031,1.262+.012*sg))]),(0,1,0));s.tube(P+[0,-.0020,0],.0026,cord,spinef(s),4,lv=(0,))
def skirt(s,c,wz=1.03,hem=.52,flare=.16,pl=9,amp=.012,n=(1150,210),hip=.012,pleat=False,paint=(),band_=None,vox=.0056,folds=1.):
    k=1+.6*(s.bulk-1);wa=at_rows(s.tor,wz,1)+.006;wd=at_rows(s.tor,wz,2)+.006;hw=max(at_rows(s.tor,.86,1)+hip,.165*k);hd_=max(at_rows(s.tor,.86,2)+hip,.120*k);L_=Loft([(1.10,wa,wd,0),(wz,wa,wd,0),(.95,(wa+hw*1.4)/2.4,(wd+hd_*1.4)/2.4,.006),(.86,hw,hd_,.012),(hem,hw+flare*(.86-hem),hd_+flare*(.86-hem),.010),(hem-.1,hw+flare*(.96-hem),hd_+flare*(.96-hem),.010)],.024);N_=s.NS
    def f(P,cl=True):
        z=P[:,2];an=np.arctan2(P[:,0],-P[:,1]);n_=N_(P);dn=sst(wz-.03,max(hem,wz-.45),z);d=L_(P)
        if pleat:d=d-amp*(np.abs(((an*pl/math.pi+.5)%1)*2-1)-.5)*sst(wz+.01,wz-.10,z)
        else:d=d-amp*folds*dn*fold(an*pl+1.3*n_)-.003*folds*sst(wz-.12,wz-.02,z)*fold(an*17+2*n_)
        return smax(smax(d,hem-z,.004) if cl else np.maximum(d,hem-.03-z),z-wz,.004)
    s.skirtf=f;pt=[]
    if band_:pt.append((lambda P:wz-.035-P[:,2],band_,None))
    X=hw+flare*(.86-hem)+.05;s.sdf(lambda P:f(P,False),A(-X,-X,hem-.04),A(X,X,wz+.02),vox,n,c,s.skirtw(),pt+list(paint),sm=4,trim=lambda P:P[:,2]-hem,ff=f,src=True,liner=.041,line=(lambda P:np.sin(np.arctan2(P[:,0],-P[:,1])*pl).astype('f4'),) if pleat else ())
def belt(s,c,buckle=None,z=1.022,w=.034,f=None):
    f=f or s.topf;t=np.arange(20)*2*math.pi/20;P=np.stack([.215*np.sin(t),-.235*np.cos(t),0*t+z],1)
    for _ in range(50):v=pf(f,P);d=-P*[1,1,0];d/=np.linalg.norm(d,axis=1,keepdims=True);P=P+d*(np.clip(v-.002,-.02,.02)*.7)[:,None]
    G=np.stack([P*[1,1,0]*1.012+[0,0,z+w/2],P*[1,1,0]*1.012+[0,0,z-w/2]],1);s.sheet(G,.006,c,spinef(s),close=True,rim=True,ang=50)
    if buckle:s.box(D3(0,P[0][1]*1.012-.003,z),I3,(.020,.004,.016),buckle,spinef(s),lv=(0,))
for q in(patch,sheet_n,band,button,placket,collar,hood,skirt,belt):setattr(Fig,q.__name__,q)
# ------------------------------------------------------------------ things people carry; sizes are real, so they are divided by the scale of the figure
def backpack(s,c,c2=None,w=.30,h=.43,d=.15,z=1.375,kind='day',strapc=None,pocket=True,bottle=None,n=(520,110)):
    q=1/s.k;w,h,d=w*q/2,h*q,d*q/2;c2=c2 or shade(c,.75);sc=strapc or c2;zc=z-h/2;yb=max(float(march(s.topf,np.array([[0,.34,zz]]),(0,-1,0))[0,1]) for zz in(z-.10,zc,z-h+.12));cy=yb+d*.92;r=dict(day=.055,box=.028,roll=.05,school=.045)[kind]*q
    def f(P):
        p=P.copy();p[:,1]=p[:,1]+.10*np.maximum(p[:,2]-zc-h*.2,0);b=rbox(p,(0,cy,zc),np.eye(3,dtype='f4'),(w,d,h/2),min(r,d*.95));b=smin(b,ell(p,(0,cy+d*.35,zc-h*.10),(w*.92,d*.95,h*.40)),.03)
        if pocket:b=smin(b,rbox(p,(0,cy+d*1.05,zc-h*.17),np.eye(3,dtype='f4'),(w*.78,d*.50,h*.24),.028*q),.008)
        for sg in(-1,1):b=smin(b,ell(p,(sg*w*.98,cy,zc-h*.27),(.030*q,d*.72,h*.20)),.008)
        if kind=='roll':b=smin(b,limb(p,A(-w*.85,cy,zc+h*.52),A(w*.85,cy,zc+h*.52),[0,1],[.034*q,.034*q]),.012)
        return b
    zl=lambda p:np.abs(p[:,2]-(zc+h*.30)-.25*(p[:,1]-cy))-.0035*q
    pt=[(lambda P:np.maximum(zl(P),.002-(P[:,1]-cy+.01)).astype('f4'),shade(c2,.6),None)]
    if pocket:pt.append((lambda P:np.maximum(np.abs(P[:,2]-(zc+h*.015))-.0035*q,np.maximum(cy+d*.9-P[:,1],np.abs(P[:,0])-w*.70)).astype('f4'),shade(c2,.6),None))
    pt.append((lambda P:P[:,2]-(zc-h*.40),c2,None))
    s.sdf(f,A(-w-.06,cy-d-.05,zc-h/2-.03),A(w+.06,cy+d*2.2+.03,zc+h/2+.07),.0062,n,c,s.rigid(1),pt,npaint=pt[-1:],sm=0);s.bagf=f
    s.tube([(-.030*q,cy-d*.4,zc+h*.47),(-.026*q,cy-d*.5,zc+h*.5+.022),(.026*q,cy-d*.5,zc+h*.5+.022),(.030*q,cy-d*.4,zc+h*.47)],.006*q,c2,s.rigid(1),4,False,lv=(0,))
    top_=min(z,1.40);X=.098 if s.m else .087
    for sg in(-1,1):
        g=[(sg*X*.85,yb*.98,top_-.035),(sg*X*.95,.055,1.425),(sg*X*1.05,.0,1.435),(sg*X*1.12,-.055,1.39),(sg*X*1.25,-.12,1.30),(sg*X*1.42,-.12,1.21),(sg*X*1.75,-.08,1.13),(sg*X*2.05,-.01,1.075),(sg*X*1.95,.07,max(zc-h*.36,.99))];s.band(g,[.052*q,.056*q,.056*q,.054*q,.046*q,.030*q,.022*q],.007,sc,n=17)
    if bottle:
        x0=D3((w+.022*q)*(1 if bottle[1] else -1),cy,zc-h*.38);s.lathe(x0,(0,0,1),[(0,.030*q),(.17*q,.031*q),(.185*q,.020*q),(.20*q,.020*q),(.20*q,.0)],9,[bottle[0],bottle[0],shade(bottle[0],.5),shade(bottle[0],.5)],s.rigid(1))
def lathe(s,o,ax,prof,n,cols,wf,ang=40,head=False,lv=(0,1),R=None):
    """profile (height, radius) turned round ax at o; cols: material per profile step"""
    ax=un(ax);u=un(np.cross(ax,[0,1,0]) if abs(ax[1])<.9 else np.cross(ax,[1,0,0]));v=np.cross(ax,u);k=len(prof);P=[np.asarray(o,float)+ax*z+(u*math.cos(a)+v*math.sin(a))*r for a in np.arange(n)*2*math.pi/n for z,r in prof];F,C=[],[]
    for i in range(n):
        for j in range(k-1):F.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1));C.append(cols[j] if isinstance(cols,list) else cols)
    P.append(np.asarray(o,float)+ax*prof[0][0]);
    for i in range(n):F.append((len(P)-1,((i+1)%n)*k,i*k));C.append(cols[0] if isinstance(cols,list) else cols)
    s.poly(P,F,C,wf,ang,head=head,lv=lv)
def grip(s,sg,fw=.085,up=.022):
    """middle of what the closed hand holds, and the hand's own axes there (rest pose)"""
    a=s.arm[sg];k=.93 if not s.m else 1;return a.W+a.f*fw*k+a.n*up*k,a
def handframe(s,sg):
    """map from the pose the arm is meant for to the rest pose, for things that should hang or stand upright"""
    a=s.arm[sg];return (lambda p:a.S+(np.asarray(p,float)-a.S)@a.Q.T) if a.mode!='swing' else (lambda p:np.asarray(p,float))
def phone(s,sg,c=None,case=None):
    q=1/s.k;a=s.arm[sg];g=a.W+(a.f*.108+a.n*.026+a.t*.004);R=np.stack([a.t,a.f,a.n],1);case=case or mat('24262b',.4);wf=s.rigid(15+a.i);s.box(g,R,(.036*q,.078*q,.0042*q),case,wf,lv=(0,1));s.box(g+a.n*.0043*q,R,(.0335*q,.075*q,.0004*q),mat((.10,.17,.26),.08),wf,lv=(0,));s.box(g+a.f*.035*q-a.n*.0048*q+a.t*.016*q,R,(.011*q,.016*q,.0012*q),mat('0c0d10',.2),wf,lv=(0,))
def cup(s,sg,kind='coffee',c=None):
    q=1/s.k;a=s.arm[sg];g,_=grip(s,sg,.080,.043);up=un(a.t);wf=s.rigid(15+a.i);o=g-up*.060*q
    if kind=='coffee':c=c or mat('e9e4da',.6);sl=mat('a67c52',.85);ld=mat('f1f0ec',.4) if c[0]<.6 else mat('2a2524',.4);s.lathe(o,up,[(0,.027*q),(.030*q,.0305*q),(.0302*q,.0318*q),(.085*q,.0368*q),(.0852*q,.0355*q),(.112*q,.0385*q),(.113*q,.0405*q),(.121*q,.0400*q),(.124*q,.0355*q),(.121*q,.0)],12,[c,sl,sl,sl,c,ld,ld,ld,ld],wf,35)
    elif kind=='tea':c=c or mat((.52,.33,.18),.15);s.lathe(o,up,[(0,.028*q),(.10*q,.038*q),(.128*q,.041*q),(.129*q,.043*q),(.134*q,.043*q),(.150*q,.026*q),(.151*q,.0)],12,[c,mat((.70,.56,.42),.2)]+[mat('e8ecee',.15)]*4,wf,35);s.tube([o+up*.14*q,o+up*.225*q+a.f*.012],.0052*q,mat('2b2b2e',.5),wf,5,lv=(0,))
    else:c=c or mat('5d7f78',.35,.35);s.lathe(o-up*.03*q,up,[(0,.032*q),(.004*q,.0335*q),(.165*q,.0335*q),(.172*q,.029*q),(.176*q,.029*q),(.178*q,.0315*q),(.212*q,.0305*q),(.216*q,.026*q),(.216*q,.0)],12,[c,c,c,mat('1d1f22',.5)]+[mat('c5c9cc',.3,.7)]*4,wf,35)
def handbag(s,sg,c,w=.26,h=.24,d=.10,kind='lunch',c2=None,drop=.13,n=(150,50)):
    """hangs from the closed hand and swings a little (bone 17)"""
    q=1/s.k;a=s.arm[sg];g=a.W+a.f*.085+a.n*.018;wf=s.rigid(17);w,h,d,drop=w*q/2,h*q,d*q/2,drop*q;c2=c2 or shade(c,.7);z1=g[2]-drop;o=D3(g[0],g[1],z1-h/2)   # long side fore and aft
    if kind=='paper':
        s.box(o,I3,(d,w,h/2),c,wf);s.box(o+D3(a.s*(d+.0006),0,0),I3,(.0006,w*.55,h*.16),c2,wf,lv=(0,))
    else:
        soft=.35 if kind=='lunch' else .12;f=lambda P:smin(rbox(P,o,np.eye(3,dtype='f4'),(d*(1-soft*.3),w*.96,h/2),min(d*.6,.035)),ell(P,o-A(0,0,h*.15),(d*1.12,w*1.02,h*.40)),.03)-(.0035*fold(P[:,1]*75+P[:,2]*30+s.ND(P)*3) if kind=='lunch' else 0);s.sdf(f,o-A(d*1.4,w*1.2,h*.7),o+A(d*1.4,w*1.2,h*.7),.0066,n,c,wf,[(lambda P:np.where(True,np.abs(P[:,2]-o[2])-h*.13,0).astype('f4'),c2,.03)] if kind=='case' else [])
    for e in((-1,1) if kind!='lunch' else (0,)):
        s.tube([(g[0]+e*d*.7,g[1]-w*.45,z1-.005),(g[0]+e*d*.35,g[1]-w*.30,z1+drop*.6),(g[0],g[1]-.030,g[2]+.004),(g[0],g[1]+.030,g[2]+.004),(g[0]+e*d*.35,g[1]+w*.30,z1+drop*.6),(g[0]+e*d*.7,g[1]+w*.45,z1-.005)],.0040*q if kind!='lunch' else .0060*q,c2,wf,4,False,lv=(0,1))
    a.q['bag']=1
def tote(s,sg,c,c2=None,w=.36,h=.36,d=.09,z=1.10,n=(200,60)):
    """on the shoulder, straps over it, the bag at the side behind the elbow"""
    q=1/s.k;w,h,d=w*q/2,h*q/2,d*q/2;c2=c2 or c;x0=sg*(at_rows(s.tor,1.05,1)+.030+d);o=D3(x0,.055,z-h);R=(rot(1,-5*sg)@rot(2,-6*sg)).astype('f4');wf=lambda P:lerp2(P,NB,0,1,sst(.95,1.3,P[:,2]));f=lambda P:rbox(P,o,R,(d,w,h),.026)-.004*fold(P[:,1]*42+s.ND(P)*3+P[:,2]*20);s.sdf(f,o-A(.12,w+.05,h+.04),o+A(.12,w+.05,h+.04),.0066,n,c,wf,[(lambda P:np.maximum(np.abs((P-o)@R[:,1])-w*.42,np.abs((P-o)@R[:,2]+h*.1)-h*.22).astype('f4'),c2,.02)] if c2 is not c else [])
    S=D3(sg*(s.SX-.045),.008,1.43)
    for e,yy in((-1,-.030),(1,.030)):
        top_=snap(s.topf,[S+D3(0,yy,0)],.005)[0][0];p=[o+R@D3(e*d*.8,-w*.45,h-.02),top_+D3(sg*.045,-.055 if e<0 else -.045,-.10),top_+D3(0,-.02,-.004),top_+D3(0,.02,-.004),top_+D3(sg*.045,.06,-.10),o+R@D3(e*d*.8,w*.45,h-.02)];s.tube(p,.0055*q,shade(c,.85) if c2 is c else c2,wf,4,False)
def lerp2(P,n,a,b,t):w=np.zeros((len(P),n));w[:,a]=1-t;w[:,b]=t;return w
def messenger(s,sg,c,c2=None,w=.34,h=.25,d=.08,z=.99,strapc=None,n=(220,60),y=.04):
    """strap across the body, bag at the hip on side sg"""
    q=1/s.k;w,h,d=w*q/2,h*q/2,d*q/2;c2=c2 or shade(c,.7);x0=sg*(max(at_rows(s.tor,.90,1),.158*s.lk)+.028+d);o=D3(x0,y,z-h);R=(rot(2,-8*sg)@rot(1,-6*sg)).astype('f4');f=lambda P:np.minimum(rbox(P,o,R,(d,w,h),.018),rbox(P,o+R@A(sg*d*.95,0,h*.12),R,(.007,w*1.01,h*.90),.006));wf=s.rigid(0);s.sdf(f,o-A(.13,w+.05,h+.04),o+A(.13,w+.05,h+.04),.0062,n,c,wf,[(lambda P:np.maximum((P-o)@R[:,2]+h*.70,-((P-o)@R[:,0]*sg-d*.9)).astype('f4'),c2,None)])
    ff=lambda P:np.minimum(s.topf(P),s.bodyf(P));g=[(sg*(abs(x0)-d*.6),y-w*.80,z-.02),(sg*.13,-.13,1.10),(sg*.02,-.16,1.24),(-sg*.06,-.12,1.36),(-sg*.082,-.02,1.43),(-sg*.080,.05,1.42),(-sg*.04,.14,1.30),(sg*.06,.14,1.14),(sg*(abs(x0)-d*.6),y+w*.80,z-.02)];s.band(g,.034*q,.0035,strapc or c2,f=ff,n=23,o=.010 if hasattr(s,'_lap') else .002)
def umbrella(s,sg,c,c2=None,r=.50,h=.70,tilt=8):
    q=1/s.k;a=s.arm[sg];M=handframe(s,sg);wf=s.rigid(15+a.i);g0=a.W0+a.f0*.078+a.n0*.022;ax=un(D3(-sg*math.sin(math.radians(tilt))*.6,math.sin(math.radians(tilt)),1));P=lambda t:g0+ax*t;s.tube([M(P(-.055*q)),M(P(.07*q))],.013*q,mat('2a2320',.5),wf,6);s.tube([M(P(.06*q)),M(P(h*q))],.0045*q,mat('b9bdc2',.3,.8),wf,5);s.tube([M(P(h*q)),M(P((h+.05)*q))],.006*q,mat('2a2320',.5),wf,4,lv=(0,))
    u=un(np.cross(ax,[1,0,0]));v=np.cross(ax,u);nr=16;G=[]
    for i in range(nr):
        t=2*math.pi*i/nr;rib=i%2==0;row=[]
        for k_ in np.linspace(.03,1,6):a_=k_*r*(1 if rib else .955);z=h+.015-.24*r/.5*(k_**2.1)*(.90 if rib else 1.);row.append(M(P(z*q)+(u*math.cos(t)+v*math.sin(t))*a_*q))
        G.append(row)
    x=np.array(G);nn=np.cross(x[1,2]-x[0,2],x[0,3]-x[0,2]);up=(M(P(1))-M(P(0)));G=x if nn@up>0 else x[::-1];s.sheet(G,.0016,c,wf,back=c2 or shade(c,.7),close=True,ang=24)
    for i in range(0,nr,2):s.tube([M(P((h-.20)*q)),G[i][3]-un(up)*.009],.0016*q,mat('8d9196',.35,.7),wf,3,False,lv=(0,))
    s.fields.append((lambda W_:np.where((d0:=(np.asarray(W_)-M(P(h*q)))@un(up))>-.3,np.maximum(np.abs(d0+.10*q)-.03,np.linalg.norm(np.asarray(W_)-M(P(h*q)),axis=1)-r*.88*q),.5).astype('f4'),np.min(G.reshape(-1,3),0).astype('f4')-.03,np.max(G.reshape(-1,3),0).astype('f4')+.03,s.mt(c),[],wf,False))
def books(s,sg,cols,w=.19,h=.26,ths=(.022,.016,.012),spiral=False):
    """held against the front with one arm"""
    q=1/s.k;a=s.arm[sg];M=handframe(s,sg);wf=s.rigid(15+a.i);y=a.W0[1]+.048;R=a.Q@rot(1,-6*sg);x=a.W0[0]-sg*.055;z=a.W0[2]+.045
    for c,t in zip(cols,ths):
        y+=t*q/2+.0006;s.box(M(D3(x,y,z)),R,(w*q/2,t*q/2,h*q/2),c,wf);
        if t>.013:s.box(M(D3(x+sg*0-.002,y,z+.0012)),R,(w*q/2+.0008-.004,t*q/2-.0024,h*q/2+.0004),mat('e8e3d6',.9),wf,lv=(0,))
        y+=t*q/2
def headphones(s,c,c2=None,z=.0):
    c2=c2 or shade(c,.6);G=[]
    for t in np.linspace(-84,84,13):r=math.radians(t);x,zz=math.sin(r),math.cos(r);G.append([HC+D3(.0865*x,.010+y_,.030+.0965*zz) for y_ in(-.011,.011)])
    s.sheet(G,.005,c,s.rigid(2),head=True,ang=70)
    for sg in(-1,1):s.lathe(HC+D3(sg*.070,.012,-.004),(sg,0,.06),[(0,.030),(.012,.036),(.020,.036),(.0205,.032),(.030,.029),(.033,.020),(.033,0)],12,[c2,c2,c2,c,c,shade(c,1.15)],s.rigid(2),35,head=True)
def cap(s,c,c2=None,kind='cap',n=(430,84)):
    c2=c2 or c;t=.0030
    def f(P):
        h=P-HC;h=h@Rx(-4)
        if kind=='cap':
            d=smax(ell(h,(0,.012,.040),(.0895,.1085,.094)),.040+.16*h[:,1]-h[:,2],.005);zb=.040-3.2*h[:,0]**2+.12*(h[:,1]+.09);b=np.maximum(np.abs(h[:,2]-zb)-t,(np.sqrt((h[:,0]/.074)**2+((h[:,1]+.082)/.094)**2)-1)*.074);return smin(d,np.maximum(b,h[:,1]+.055),.006)
        if kind=='beanie':
            d=ell(h,(0,.012,.038),(.0925,.1115,.110));d=smax(d,(.026+.30*np.maximum(h[:,1],0)*-1)-h[:,2],.004);b=smax(ell(h,(0,.012,.036),(.0975,.1165,.115)),np.abs(h[:,2]-(.046-.28*np.maximum(h[:,1],0)))-.022,.006);an=np.arctan2(h[:,0],h[:,1]);return smin(d,b,.004)-.0011*np.sin(an*44)*(h[:,2]<.11)
        if kind=='peak':
            a=h[:,2]-.10*(-h[:,1]);bd=smax(ell(h,(0,.012,.052),(.0880,.107,.20)),np.abs(a-.068)-.022,.004);tp=smax(ell(h,(0,.008,.112),(.122,.136,.030)),-(a-.082),.01);cn=smax(limb(h,A(0,.010,.080),A(0,.008,.112),[0,1],[.092,.118]),np.abs(a-.098)-.018,.006);zb=.038-3.5*h[:,0]**2+.50*(h[:,1]+.095);b=np.maximum(np.maximum(np.abs(h[:,2]-zb)-t,(np.sqrt((h[:,0]/.080)**2+((h[:,1]+.080)/.066)**2)-1)*.066),h[:,1]+.07);return np.minimum(smin(np.minimum(bd,cn),tp,.008),b)
        R,sl,hz,cr=dict(bucket=(.130,.62,.052,.082),straw=(.178,.10,.052,.088),sun=(.165,.20,.050,.080))[kind];r=np.sqrt(h[:,0]**2+((h[:,1]-.012)*.95)**2);d=smax(ell(h,(0,.012,.046),(.090,.108,cr)),hz-.004-h[:,2],.006);zb=hz-sl*(r-.085)+.006*np.sin(3*np.arctan2(h[:,1],h[:,0])+1);return smin(d,smax(np.abs(h[:,2]-zb)-t,np.maximum(r-R,.070-r),.003),.008)
    pt=[]
    if kind=='peak':pt=[(lambda P:np.maximum((P-HC)[:,1]+.064,(P-HC)[:,2]-.052),mat('121214',.25),None),(lambda P:np.where((P-HC)[:,1]<-.05,np.hypot((P-HC)[:,0],(P-HC)[:,2]-.104)-.015,.05),mat('c9ccd0',.3,.8),.007)]
    elif kind in('bucket','straw','sun') and c2 is not c:pt=[(lambda P:np.maximum(np.abs((P-HC)[:,2]-.064)-.012,np.hypot((P-HC)[:,0],(P-HC)[:,1]-.018)-.119),c2,.012)]
    elif kind=='cap' and c2 is not c:pt=[(lambda P:np.maximum((P-HC)[:,1]+.066,(P-HC)[:,2]-.058),c2,None)]
    elif kind=='beanie' and c2 is not c:pt=[(lambda P:np.abs((P-HC)[:,2]-(.046-.28*np.maximum((P-HC)[:,1],0)))-.023,c2,.014)]
    s.sdf(f,HC-.20,HC+.20,.0032 if kind in('cap','peak') else .0034,n,c,s.rigid(2),pt,head=True)
    if kind=='cap':s.poly(*_ball(HC+D3(0,.018,.134),.006),c2,s.rigid(2),80,head=True,lv=(0,))
def _ball(c,r,n=6):
    P=[np.asarray(c,float)+[0,0,r*.7]]+[np.asarray(c,float)+[r*math.cos(t),r*math.sin(t),0] for t in np.arange(n)*2*math.pi/n];return P,[(0,1+j,1+(j+1)%n) for j in range(n)]
def scarf(s,c,c2=None,tail=.34,n=(520,90),side=1):
    N_=s.NS
    def f(P):
        q=P-A(0,.012,1.452);r=np.sqrt((q[:,0]/1.02)**2+(q[:,1]/1.0)**2);z=q[:,2]+.25*np.minimum(q[:,1],0)*-1-.05*q[:,1];an=np.arctan2(q[:,0],-q[:,1]);n_=N_(P);d=None
        for rr,zz,t in((.088,.020,.026),(.094,-.018,.030)):e=np.sqrt((r-rr-.006*np.sin(an*2+zz*60))**2+((z-zz-.010*np.sin(an+zz*50))*.80)**2)-t;d=e if d is None else smin(d,e,.010)
        return d-.0040*fold(z*150+an*2.6+2*n_)
    s.sdf(f,A(-.16,-.16,1.36),A(.16,.17,1.54),.0044,n,c,s.rigid(1));t0=getattr(s,'topu',None) or s.topf;s.topu=lambda P:np.minimum(t0(P),f(P));base=(lambda P:np.minimum(s.topf(P),s.innf(P))) if hasattr(s,'innf') else getattr(s,'topf',f);ff=lambda P:np.minimum(base(P)-(.009 if hasattr(s,'_lap') else 0)*(P[:,2]<1.40),f(P))
    for e,l,x in((0,tail,side*.045),(1,tail*.82,side*.012)):
        z=np.linspace(1.405,1.405-l,7);P=march(ff,np.stack([x+.012*np.sin(z*14+e),0*z-.34,z],1),(0,1,0));s.band(P,[.060,.080,.086,.088,.088],.012,c if e==0 or not c2 else c,f=ff,n=8,o=.004)
        if c2 and e==0:
            for u in(.030,.050):s.band(march(ff,np.array([[x+dx,-.34,1.405-l+u+.006] for dx in(-.040,0,.040)]),(0,1,0)),.010,.015,c2,f=ff,o=.004,lv=(0,))
for q in(backpack,lathe,phone,cup,handbag,tote,messenger,umbrella,books,headphones,cap,scarf):setattr(Fig,q.__name__,q)
def inner(s,c,neck='crew',z0=1.0,w=.105,n=(300,60),trim=None):
    """what shows in the opening of a jacket"""
    lf=shirtloft(s,.003,.80,0,.25);s.nf_=s.neckf();op=getattr(s,'openf',None)
    def f(P):
        if op is not None:sink=.0095*sst(-.004,-.022,np.where(P[:,1]<0,op(P),-.05))*sst(1.485,1.455,P[:,2])
        else:sink=0
        d=smin(bustf(s,P,lf(P),.002),limb(P,A(-.10,.012,1.385),A(.10,.012,1.385),[0,.5,1],[.052,.055,.052]),.03);d=smin(d,smax(s.nf_(P)-.0045,np.abs(P[:,2]-1.43)-.05,.004),.012);b_=smin(s.bodyf(P)+.0075,s.nf_(P)-.0045,.004);b_=np.maximum(d,b_);rh,zz=neckhole(P,neck);d=smax(d,zz-.002,.005);d=smax(d,-smax(rh,-zz,.004),.003);d=smin(d,smax(smax(np.abs(rh-.0015)-.0036,np.abs(zz+.004)-.006,.002),b_-.0050,.002),.0025);d=smax(d,-.013+smin(s.bodyf(P)+.0075,s.nf_(P)-.0045,.004),.003);return smax(d,np.maximum(np.maximum(np.abs(P[:,0])-w,z0-P[:,2]),P[:,1]-.03),.004)+sink
    s.innf=f;s.sdf(f,A(-w-.02,-.24-s.belly,z0-.02),A(w+.02,.05,1.50),.0050,n,c,spinef(s),[(lambda P:neckhole(P,neck)[0]-.0066,trim,None)] if trim else [],keep=lambda P:s.TOR(P)>-.016,src=True)
def vopen(z0,k=.42,w0=.0,zfull=None):
    """opening of a jacket: a V down to z0, or open all the way with half width w0"""
    def f(P):v=k*np.maximum(P[:,2]-z0,0)*(P[:,2]<1.60);v=np.minimum(v,.078);return ((v if not w0 else np.maximum(v,w0+.10*np.maximum(1.0-P[:,2],0)))-np.abs(P[:,0])-(.0 if w0 else .02*(P[:,2]<z0))).astype('f4')
    return f
def lapels(s,c,z0=1.12,k=.42,wd=.055,notch=True):
    s._lap=1
    ff=lambda P:np.minimum(s.topf(P),s.innf(P)) if hasattr(s,'innf') else s.topf(P)
    for sg in(-1,1):
        z=np.linspace(z0+.01,1.405,6);xi=np.minimum(k*(z-z0),.076);w=wd*np.array([.10,.62,1.,1.12,.95,.62]);X=np.stack([sg*(xi-.004),sg*(xi+w*.5),sg*(xi+w)],1);Z=np.stack([z,z-.004,z-.010],1);P=march(ff,np.stack([X.ravel(),np.full(X.size,-.34),Z.ravel()],1),(0,1,0));N=grad(ff,P,.012);P=P+N*np.tile([.007,.0085,.0045],6)[:,None];s.sheet_n(P.reshape(6,3,3),N.reshape(6,3,3),c,spinef(s),.007,lv=(0,1))
def stripe(s,c,z,h=.035,back=True):s._stripe=(z,h)
for q in(inner,lapels):setattr(Fig,q.__name__,q)
def print_(s,tone):
    """printed cloth: tones on the vertices of the part added last"""
    for lv in(0,):
        i=[j for j,q in enumerate(s.parts[lv]) if len(q[1])>900][-1];q=list(s.parts[lv][i]);q[5]=q[5]*tone(q[0].astype('f4'));s.parts[lv][i]=tuple(q)
def camera(s,c):
    """small camera on a neck strap"""
    p=march(s.topf,np.array([[0.,-.34,1.13]]),(0,1,0))[0];wf=spinef(s);o=p-[0,.032,0];s.box(o,I3,(.058,.026,.038),c,wf);s.lathe(o-[0,.024,-.002],(0,-1,0),[(0,.030),(.034,.030),(.038,.026),(.034,.022),(.034,0)],10,[shade(c,1.5),shade(c,2.),c,mat('1c2a38',.08)],wf,lv=(0,))
    for sg in(-1,1):s.band([(sg*.055,p[1],1.155),(sg*.066,-.13,1.26),(sg*.080,-.08,1.38),(sg*.072,-.025,1.418)],.018,.0025,c,n=7,o=.003,lv=(0,))
Fig.print_=print_;Fig.camera=camera
def trolley(s,sg,c):
    """shopping trolley pulled behind; its wheels turn (bone 18)"""
    q=1/s.k;a=s.arm[sg];g=a.W0+a.f0*.085+a.n0*.018;wf=s.rigid(17);r=s.g['S']/(4*math.pi)*q;ax=D3(g[0],g[1]+.42*q,r);up=un(g-ax);bk=un(np.cross([1.,0,0],up));L=float(np.linalg.norm(g-ax));R_=np.stack([D3(1,0,0),-bk if bk[1]<0 else bk,up],1);y=R_[:,1];m=mat('8f959b',.35,.8)
    for e in(-1,1):s.tube([ax+D3(e*.10*q,0,0)+up*.02,ax+D3(e*.10*q,0,0)+up*L*.96],.0055*q,m,wf,5,False)
    s.tube([ax+D3(-.115*q,0,0)+up*L,g-D3(.0,0,0),ax+D3(.115*q,0,0)+up*L],.011*q,mat('26282b',.6),wf,6)
    o=(ax+up*(.36*q)+y*.10*q).astype('f4');Rf=R_.astype('f4');f=lambda P:rbox(P,o,Rf,(.155*q,.085*q,.255*q),.03)-.003*fold(P[:,2]*50+s.ND(P)*3);s.sdf(f,o-.36,o+.36,.0072,(230,70),c,wf,[(lambda P:-((P-o)@Rf[:,2])+.19*q,shade(c,.6),None),(lambda P:np.abs((P-o)@Rf[:,2]+.02*q)-.006*q,shade(c,1.5),None)])
    for e in(-1,1):
        s.lathe(ax+D3(e*.150*q,0,0),(e,0,0),[(0,r*.93),(.004,r),(.020,r),(.024,r*.93),(.024,r*.62),(.018,r*.58),(.018,0)],14,[mat('1d1e20',.8)]*4+[mat('b9bdc0',.5)]*2,s.rigid(18),40);s.lathe(ax+D3(e*.150*q,0,0),(-e,0,0),[(0,r*.93),(.001,0)],14,mat('55585c',.6),s.rigid(18),40,lv=(0,))
    s.tube([ax-D3(.15*q,0,0),ax+D3(.15*q,0,0)],.007*q,m,wf,4,False,lv=(0,));A0=(s.T(ax[None])[0]*s.k)
    def cu(ph,M,J):
        b=D3(0,0,.0012*math.cos(8*math.pi*ph));M[17]=rel(I3,b,D3(0,0,0));M[18]=rel(rot(0,720*ph),A0,A0)
    s.custom=cu
def still(sg,k=1.):
    """wrist kept at its place in the frame of the walk (not swinging with the chest)"""
    def f(ph,s):a=s.arm[sg];return s.T(a.W0[None])[0]*s.k+D3(0,.010*math.cos(2*math.pi*ph)*k,.006*math.cos(4*math.pi*(ph-.03))*k)
    return f
def stick(s,sg,c):
    """walking stick: its tip stands on the ground while the opposite foot is down"""
    a=s.arm[sg];g0=a.W0+a.f0*.082+a.n0*.022;q=1/s.k;s.tube([D3(g0[0],g0[1],.004),D3(g0[0],g0[1],.05),D3(g0[0],g0[1],g0[2]-.02)],[.011*q,.010*q,.011*q],c,s.rigid(17),6);s.tube([D3(g0[0],g0[1]+.055,g0[2]-.006),D3(g0[0],g0[1]+.02,g0[2]+.004),D3(g0[0],g0[1]-.03,g0[2]+.004),D3(g0[0],g0[1]-.055,g0[2]-.004)],[.012*q,.0135*q,.0135*q,.011*q],c,s.rigid(17),6)
    G0=s.T(g0[None])[0]*s.k;W0=s.T(a.W0[None])[0]*s.k;L=G0[2]-.004*s.k
    def at(ph,S):
        p=(ph-(.5 if sg<0 else 0))%1;D=.58;y0=G0[1]-S*.36
        if p<D:ty,tz=y0+S*p,0.
        else:u=(p-D)/(1-D);e=u*u*(3-2*u);ty=y0+S*D*(1-e);tz=.075*math.sin(math.pi*u)
        gy=G0[1]+.42*(ty-G0[1]-S*(.29-.36));gz=tz*.4+math.sqrt(L*L-(gy-ty)**2);return D3(G0[0],gy,gz),D3(G0[0],ty,tz)
    a.q['path']=lambda ph,s_:at(ph,s_.S)[0]+W0-G0
    def cu(ph,M,J):g,t=at(ph,s.S);M[17]=rel(arc(D3(0,0,-1),t-g),g,G0)
    s.custom=cu
def pole(s,sg,p0,p1,r,c,wf=None,lv=(0,1),n=6):M=handframe(s,sg);s.tube([M(p0),M((D3(*p0)+D3(*p1))/2),M(p1)],r,c,wf or s.rigid(15+s.arm[sg].i),n,lv=lv)
def carton(s,o,h,c,yaw=0,tape=True,wf=None):
    q=1/s.k;R=rot(2,yaw);wf=wf or s.rigid(1);h=D3(*h)*q/2;s.box(o,R,h,c,wf)
    if tape:s.box(D3(*o)+R@D3(0,0,.0006),R,(.024*q,h[1]+.0008,h[2]+.0002),mat('c9a368',.35),wf,lv=(0,));s.box(D3(*o)+R@D3(-h[0]*.45,-.0012,h[2]*.1),R,(h[0]*.32,h[1],h[2]*.45),mat('eceae4',.7),wf,lv=(0,))
for q in(trolley,stick,pole,carton):setattr(Fig,q.__name__,q)
def mortar(s,tas):
    k=mat('17171a',.85);s.sdf(lambda P:(lambda h:smax(ell(h,(0,.012,.040),(.0900,.109,.098)),.046+.10*h[:,1]-h[:,2],.006))(P-HC),HC-.15,HC+.17,.0044,(190,50),k,s.rigid(2),head=True);R=rot(0,4)@rot(2,3);o=HC+D3(0,.012,.134);s.box(o,R,(.120,.120,.0035),k,s.rigid(2),head=True);C=lambda x,y,z:o+R@D3(x,y,z)
    s.tube([C(0,0,.006),C(.075,-.045,.006),C(.121,-.062,.004),C(.124,-.063,-.02),C(.124,-.063,-.075)],.0022,tas,s.rigid(2),4,head=True,lv=(0,));s.tube([C(.124,-.063,-.070),C(.124,-.063,-.088),C(.124,-.063,-.165)],[.004,.0075,.0095],tas,s.rigid(2),6,head=True)
Fig.mortar=mortar
def slides(s,c):
    """bare foot in a bathing slipper"""
    for i,sg in enumerate((-1,1)):
        loc=lambda P,sg=sg:np.stack([(P[:,0]-sg*HX)*sg,-P[:,1],P[:,2]],1);up=lambda q:shell(q,.80)+.0045
        def f(P,loc=loc):
            q=loc(P);d=up(q);x=q[:,0];g=np.min([np.abs(x+.030-u) for u in(.016,.031,.046,.060)],axis=0);d=d+.0035*np.exp(-(g/.0035)**2)*sst(.165,.180,q[:,1]);d=smin(d,limb(q,A(0,.0,.05),A(0,0,.17),[0,1],[.033,.026]),.02);st=smax(np.abs(q[:,1]-.118+.25*(q[:,2]-.05))-.036,.012-q[:,2],.003);d=smin(d,smax(d-.0045,st,.002),.001);return smax(smax(d,.020-q[:,2],.002),q[:,2]-.128,.004)
        s.sdf(f,A(sg*HX-.07,-.24,.01),A(sg*HX+.07,.085,.14),.0032,(330,60),(*s.skin[:3],.5,0,0),s.shoew(i),[(lambda P,loc=loc:(lambda q:smax(np.abs(q[:,1]-.118+.25*(q[:,2]-.05))-.0365,.012-q[:,2],.001))(loc(P)),c,.012)]);s.sole(i,sg,up,loc,.026,1.,'slide',c,.8)
Fig.slides=slides
# ------------------------------------------------------------------ hair styles
def drape(s,f,axis,ang,c,w=.016,K=6,seed=3,z0=0.,z1=1.,o=.0022,wf=None,head=True,wild=.10,horiz=True,lv=(0,)):
    """locks that hang on a volume f: each follows the axis (points) at its own angle; 0 = behind"""
    r=np.random.default_rng(seed);ax=np.array(axis,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ax,axis=0),axis=1))];t/=t[-1];n=len(ang);m=4;V=np.array([-1,-.36,.36,1.]);P=[];W_=[]
    for i,a in enumerate(ang):
        b,e=z0+r.uniform(0,.12),z1-r.uniform(0,.10);u=np.linspace(b,e,K+1);a=a+r.uniform(-.10,.10);sw=r.uniform(-1,1)*wild
        for k,q in enumerate(u):C=np.array([np.interp(q,t,ax[:,j]) for j in range(3)]);b_=a+sw*(k/K)**2;P.append(np.r_[C,math.sin(b_),math.cos(b_)]);W_.append(w*r.uniform(.8,1.2) if k==0 else W_[-1])
    P=np.array(P);d=np.c_[P[:,3],P[:,4],0*P[:,3]];X=P[:,:3]+d*.16;oo=np.tile(np.r_[-.0015,np.full(K,o)],n)
    for _ in range(50):X=X-d*(np.clip(pf(f,X)-oo,-.02,.02)*.75)[:,None]
    bad=(np.abs(pf(f,X)-oo)>.010).reshape(n,K+1);X=X.reshape(n,K+1,3)
    for i in range(n):
        for k in range(1,K+1):
            if bad[i,k]:X[i,k]=X[i,k-1]-[0,0,.004]
    ok=~bad[:,:3].any(1);X=X.reshape(-1,3);N=grad(f,X,.007);X=X.reshape(n,K+1,3);N=N.reshape(n,K+1,3);W_=np.array(W_).reshape(n,K+1);PP,FF,NN,TT=[],[],[],[];n0=0
    for i in range(n):
        if not ok[i]:continue
        c_=X[i];tg=np.gradient(c_,axis=0);tg/=np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),1e-9);nr=N[i]-tg*(N[i]*tg).sum(1,keepdims=True);nr/=np.linalg.norm(nr,axis=1,keepdims=True);lt=np.cross(tg,nr);pr=np.array([-1.,.5,.45,-1.])+r.uniform(-.16,.16,m);jit=r.uniform(-.34,.34,m);sh=np.array([.62,1.10,.98,.64])*r.uniform(.86,1.14,m)*r.uniform(.80,1.18);h=r.uniform(0,.0018)
        for k in range(K+1):
            q=k/K;wd=W_[i,k]*(.55+.45*math.sin(math.pi*min(q*1.2+.12,1)*.5))*max(1-q**2.4,.05)*(.45 if k==0 else 1)
            for j in range(m):PP.append(c_[k]+lt[k]*V[j]*wd+nr[k]*(pr[j]*.0032*(q<.99)+h));NN.append(un(nr[k]+lt[k]*(V[j]*.6+jit[j])));TT.append(sh[j]*(.80+.30*math.sin(math.pi*min(q+.05,1))))
        F=[(n0+k*m+j,n0+k*m+j+1,n0+(k+1)*m+j+1,n0+(k+1)*m+j) for k in range(K) for j in range(m-1)];x=np.array(PP[n0:]);q=[v-n0 for v in F[m]];fn=np.cross(x[q[1]]-x[q[0]],x[q[2]]-x[q[0]]);F=[q[::-1] for q in F] if fn@nr[1]<0 else F;FF+=F;n0+=len(x)
    s.strips(PP,FF,NN,TT,c,lv,wf,head)
def rootline(line,a):
    """point of the hair line seen from the crown at angle a (0 = front)"""
    hh=np.array(LINES[line])
    for e in np.radians(np.arange(88,-62,-1.)):
        p=cap_at(np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]));l=float(np.interp(p[1],YL,hh))+(.35*max(abs(p[0])-.040,0)-.10*abs(p[0]) if p[1]<-.055 else 0)
        if p[2]<l:break
    return p
def tress(s,C,Nr,W_,c,r,tk=.0036,lv=(0,)):
    """locks along given centre lines C[i][k] with normals, half widths; thin at both edges, a strand pattern in tone and normal"""
    PP,FF,NN,TT=[],[],[],[];n0=0;V=np.array([-1,-.36,.36,1.]);m=4
    for c_,nr,wd in zip(C,Nr,W_):
        K=len(c_)-1;tg=np.gradient(c_,axis=0);tg/=np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),1e-9);nr=nr-tg*(nr*tg).sum(1,keepdims=True);nr/=np.linalg.norm(nr,axis=1,keepdims=True);lt=np.cross(tg,nr);pr=np.array([-1.,.5,.45,-1.])+r.uniform(-.16,.16,m);jit=r.uniform(-.30,.30,m);sh=np.array([.66,1.10,.98,.68])*r.uniform(.88,1.12,m)*r.uniform(.82,1.16)
        for k in range(K+1):
            q=k/K
            for j in range(m):PP.append(c_[k]+lt[k]*V[j]*wd[k]+nr[k]*pr[j]*tk*(.4+.6*math.sin(math.pi*min(q*.9+.1,1))));NN.append(un(nr[k]+lt[k]*(V[j]*.6+jit[j])));TT.append(sh[j]*(.78+.32*math.sin(math.pi*min(q+.08,1))))
        F=[(n0+k*m+j,n0+k*m+j+1,n0+(k+1)*m+j+1,n0+(k+1)*m+j) for k in range(K) for j in range(m-1)];x=np.array(PP[n0:]);q=[v-n0 for v in F[m]];fn=np.cross(x[q[1]]-x[q[0]],x[q[2]]-x[q[0]]);FF+=[q[::-1] for q in F] if fn@nr[1]<0 else F;n0+=len(x)
    s.strips(np.array(PP),FF,NN,TT,c,lv)
def combed(s,c,tie,seed,line='pulled',n=30,K=4,g=.0086):
    """hair combed back from the hair line to the tie"""
    r=np.random.default_rng(seed);ut=un(np.array(tie)-CRC);C,N,W_=[],[],[]
    for i in range(n):
        a=2*math.pi*(i+r.uniform(-.2,.2))/n;p=rootline(line,a);u0=un(p-CRC);sp=max(np.linalg.norm(p[:2]-CRC[:2]),.03)*2*math.pi/n*.80;q=[]
        an=math.acos(np.clip(u0@ut,-1,1));K=4 if an<1.3 else 8
        if an<.35 or (tie[2]<.02 and p[2]<.034 and p[1]<.016):continue   # nothing through the ear
        t=np.linspace(-r.uniform(0,.016),1,K+1);sl=lambda a,b,x:(lambda w:(math.sin((1-x)*w)*a+math.sin(x*w)*b)/math.sin(w))(max(math.acos(np.clip(a@b,-1,1)),1e-3))
        if an>1.9:md=un((u0[0]*1.15,.10,.75 if abs(u0[0])<.75 else .45));v=np.array([un(sl(u0,md,x*2) if x<.5 else sl(md,ut,x*2-1)) for x in t])
        else:v=np.array([sl(u0,ut,x) for x in t])
        h=(g+.0012)*np.clip((t+.03)/(.30 if K==4 else .16),.03,1)+r.uniform(0,.0014)*(t>.1);q=np.array([cap_at(un(b))+un(b)*y for b,y in zip(v,h)]);C.append(q+HC);N.append(np.array([un((x-CRC)/CR**2) for x in q]));W_.append(sp*np.interp(t,[0,.35,.7,1],[1.,1.12,.80,.30])*r.uniform(.9,1.15))
    s.tress(C,N,W_,c,r,.0030)
def fall(s,paths,c,w,seed,K=6,o=.0045,tip=2.6,f=None):
    """locks that hang free over the face or the cap; paths in head space, kept outside the head"""
    r=np.random.default_rng(seed);f=f or s.hf;C,N,W_=[],[],[]
    for P in paths:
        P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t/=t[-1];u=np.linspace(0,1,K+1);m=np.gradient(P,t,axis=0);q=[]
        for x in u:
            i=int(np.clip(np.searchsorted(t,x)-1,0,len(t)-2));h=t[i+1]-t[i];z=(x-t[i])/h;q.append(P[i]*(1+2*z)*(1-z)**2+m[i]*h*z*(1-z)**2+P[i+1]*z*z*(3-2*z)-m[i+1]*h*z*z*(1-z))
        q=np.array(q)+HC;oo=np.linspace(o,o*.8,K+1)+r.uniform(0,.0012)
        pl=sst(.95,.45,u)
        for _ in range(10):n_=grad(f,q,.004);v=oo-pf(f,q);q=q+n_*(np.clip(v,-.02,.02)*np.where(v<0,pl*.8,1.))[:,None]
        n_=grad(f,q,.010)*.6+un([0,0,0.])*0+np.array([un((x-HC-CRC)*[1,1,.3]) for x in q])*.4;C.append(q);N.append(n_);W_.append(w*r.uniform(.8,1.2)*(.55+.45*np.sin(np.pi*np.minimum(u*1.1+.12,1)*.5))*np.maximum(1-u**tip,.06))
    s.tress(C,N,W_,c,r,.0034)
def curtain(k=1.,x0=.006,drop=1.,sides=(1,-1),many=3):
    """strands that part on the forehead and frame the face"""
    b=np.array([(x0,-.066,.101),(.026,-.093,.082),(.053,-.090,.048),(.069,-.072,.008),(.0765,-.055,-.034),(.0755,-.050,-.074*drop)]);r=np.random.default_rng(int(k*10)+3);o=[]
    for sg in sides:
        for i in range(many):q=b.copy();q[1:,0]+=.004*i-.004;q[:,1]+=.010*i;q[-1,2]+=.018*i*drop;q+=r.uniform(-.0015,.0015,q.shape);q[:,0]*=sg;o.append(q)
    return o
def fringe(seed,n=14,w=.053,z=.022):
    r=np.random.default_rng(seed);o=[]
    for i in range(n):x=(-1+2*(i+.5)/n)*w;e=z+r.uniform(-.006,.006)-.10*max(abs(x)-.036,0);o.append([(x*.45,-.045+r.uniform(-.006,.006),.121),(x*.78,-.084,.094),(x*.97,-.0985,.060),(x*1.04+r.uniform(-.003,.003),-.100+6*x*x,e)])
    return o
for q in(tress,combed,fall):setattr(Fig,q.__name__,q)
def hair(s,st,hc='black',hat=False,seed=None,n=None,bangs=True):
    rgb=HAIR[hc] if isinstance(hc,str) else hc;s.hat_=hat;c=mat(rgb,.52);dk=mat(tuple(q*.72 for q in rgb),.62);seed=s.seed+3 if seed is None else seed;one=s.rigid(2);lo,hi=HC+A(-.13,-.14,-.13),HC+A(.13,.15,.15);N1=Noise(seed+5,(.022,.030,.06));tn=lambda k=1.:(lambda P:np.clip(k*(1+.22*N1(P)),.3,1.6)[:,None]*np.ones((1,3)));H=lambda x,y,z:HC+A(x,y,z);hk=s.k*s.hs
    def capsdf(line,g,n=(330,140),c_=dk,**k):f=capf(line,g,**k);s.sdf(f,lo,hi,.0036,n,c_,one,head=True,tone=tn(),infl=.0040);return f
    if st in('short','side','crop','back','boy'):
        if st=='crop':
            if hat:capsdf('crop',(.0035,.0045,.004),c_=c)
            else:capsdf('crop',(.0050,.0060,.0085));s.locks(LY['crop'],c,seed,low=lambda e:(.050+.008*math.sin(e[0]*150+seed) if e[1]<-.056 else float(np.interp(e[1],[-.056,-.040,-.028,-.018,-.004,.010,.030,.045,.070],[.050,.030,.010,.004,.006,.024,.020,-.018,-.050]))),messy=1.2,fringe=.9)
        elif hat:capsdf('short',(.0045,.0055,.004),c_=c);s.locks([(1.60,.45,18,.0045,.0040,.0135),(1.30,.45,16,.0055,.0045,.0145)],c,seed)
        else:
            capsdf('short' if st!='back' else 'back',(.0072,.0090,.0140));k=dict(short={},side=dict(crown=(.34,.30,1.),sweep=-.35,fringe=.30,messy=.75),back=dict(crown=(.0,-.80,.95),fringe=.0,messy=.7),boy=dict(crown=(.12,.40,1.),fringe=.35,messy=1.2))[st];s.locks(LY['short'],c,seed,**k)
    elif st=='curly':
        c=mat(rgb,.95);r=np.random.default_rng(seed);q=r.normal(size=(130,3));q/=np.linalg.norm(q,axis=1,keepdims=True);q=q[(q[:,2]>-.35)|(q[:,1]>.2)];g=float(s.face.get('curl',.014));B=np.array([cap_at(v,g*.55) for v in q]).astype('f4');f0=capf('crop' if s.m else 'short',(g,g*1.1,g*1.2),rim=.010)
        def f(P):
            h=P-HC;d=f0(P);m=np.full(len(P),9.,'f4')
            for i in range(0,len(B),30):m=np.minimum(m,np.sqrt(((h[:,None]-B[None,i:i+30])**2).sum(2)).min(1))
            return d+np.clip(m-.012,-.008,.010)*1.0
        s.sdf(f,lo-.03,hi+.03,.0034,n or (1500,240),c,one,head=True,tone=lambda P:tn()(P)*1.0)
    elif st=='bald':
        _b=capf('bald',(.0030,.0035,.004));s.sdf(lambda P:(lambda h:smax(_b(P),h[:,2]-.066+.25*np.minimum(h[:,1]-.03,0)*-1-.0025*np.sin(h[:,0]*160+2),.0035))(P-HC),lo,hi,.0036,(420,110),c,one,head=True,tone=tn());s.locks([(1.66,.42,20,.0035,.0030,.0110),(1.50,.40,20,.0045,.0035,.0110)],c,seed,low=lambda e:float(np.interp(e[1],[-.03,-.018,-.004,.010,.030,.045,.070],[.10,.0,.006,.018,.012,-.032,-.070])) if e[1]>-.03 and e[2]<.052 else .5)
    elif st in('pony','bun','lowpony'):
        if hat:f0=capsdf('pulled',(.0045,.0055,.004),c_=c,n=(420,140))
        else:f0=capsdf('pulled',(.0060,.0070,.0080),n=(300,140),c_=mat(tuple(q*.85 for q in rgb),.6));s.combed(c,(0,.100,.052 if st!='lowpony' else -.024),seed)
        zt=.050 if st!='lowpony' else -.026;yb=.108 if st!='lowpony' else .100;tie=mat('26262c' if s.seed%2 else '7a3f52',.7)
        if st=='bun':
            f=lambda P:(lambda h:ell(h,(0,.122,zt+.010),(.036,.028,.034))-.0022*fold(np.arctan2(h[:,0],h[:,2]-zt-.01)*7+h[:,1]*160))(P-HC);s.sdf(f,H(-.05,.07,-.06),H(.05,.17,.13),.0034,(300,56),c,one,head=True,tone=tn());s.lathe(H(0,.095,zt+.006),(0,1,0),[(0,.022),(.004,.026),(.010,.026),(.013,.022)],10,tie,one,60,head=True,lv=(0,))
        else:
            L_=-.150 if st!='lowpony' else -.155;pts=[H(0,yb-.004,zt),H(0,yb+.032,zt+.002),H(0,yb+.044,zt-.045),H(.003,yb+.036,zt+L_*.75),H(.006,yb+.022,zt+L_)]
            if hat:pts=[q-A(0,.004,.045) for q in pts]
            def f(P):
                d=None
                for a,b,r0,r1 in zip(pts,pts[1:],(.013,.022,.026,.019),(.022,.026,.019,.005)):e=limb(P,a,b,[0,1],[r0,r1]);d=e if d is None else smin(d,e,.012)
                return d-.0016*fold(P[:,0]*260+N1(P))
            if hasattr(s,'topf') and st=='lowpony':g_=f;f=lambda P:smax(g_(P),.004-s.topf(P),.004)
            q=np.array(pts);s.sdf(f,q.min(0)-.04,q.max(0)+.04,.0036,(230,64),dk,one,head=True,tone=tn());s.drape(f,pts[1:],np.linspace(-math.pi,math.pi,9,endpoint=False),c,.0135,5,seed,0.,1.04,wf=one);s.lathe(pts[0]+A(0,.004,0),(0,1,.05),[(0,.012),(.002,.0165),(.012,.0165),(.014,.013)],10,tie,one,60,head=True,lv=(0,))
        fh=lambda P:smin(s.hf(P),f0(P),.004)
        if bangs=='air':s.fall(fringe(seed+9,9,.040,.028),c,.0070,seed+9,f=fh);s.fall(curtain(1.1,.040,.75,many=1),c,.0075,seed+8,f=fh)
        elif bangs and not hat:s.fall(curtain(1.,.010 if seed%2 else -.004,.95,many=3),c,.0100,seed+9,f=fh)
        elif not hat:s.fall([[(sg*.050,-.070,.074),(sg*.0665,-.0665,.040+.010*q),(sg*.0745,-.058+.006*q,.0),(sg*.0765,-.054+.008*q,-.046+.016*q)] for sg in(1,-1) for q in(0,1)],c,.0052,seed+9,f=fh)
    else:   # hair that hangs: bob, long
        bob=st=='bob';end=-.100 if bob else None;w0=(.052,.066) if bob else (.047,.062);bk=[A(0,.118,1.400),A(0,.134,1.290),A(0,.130,1.205 if st!='verylong' else 1.12)]
        def f(P):
            h=P-HC;a=h.copy();a[:,0]=np.abs(a[:,0]);d=ell(h,(0,.013,.031),(.0855,.1035,.0935));d=smin(d,ell(a,(.036,.024,-.045),(w0[0],w0[1],.075)),.03)
            if not bob:
                e=np.minimum(limb(P,H(0,.050,-.03),bk[0],[0,1],[.050,.036],flat=(A(1,0,0),.62)),limb(P,bk[0],bk[2],[0,.6,1],[.036,.030,.016],flat=(A(1,0,0),.42)));d=smin(d,e,.035)
            else:d=smax(d,end-h[:,2]+.12*np.clip(-h[:,1],-.05,.05),.010)
            d=smax(d,-(ell(h,(0,-.114,-.030),(.0560,.082,.0950)) if bangs or hat else ell(h,(0,-.114,-.018),(.0570,.082,.108))),.006)
            if not bob:d=smax(d,-(h[:,1]+.062+.6*np.maximum(h[:,2]-.02,0)),.012)
            if hasattr(s,'topf'):d=smax(d,.0035-getattr(s,'topu',s.topf)(P),.006)
            if hat:d=np.where(h[:,2]>.040,np.maximum(d,ell(h,(0,.012,.040),(.083,.102,.086))),d)
            return d-.0016*fold(np.arctan2(h[:,0],h[:,1])*22+3*N1(P))
        wf=one if bob else (lambda P:lerp2(P,NB,1,2,sst(1.33,1.50,P[:,2])));b=H(-.12,-.13,-.13) if bob else A(-.13,-.14,1.06);s.sdf(f,b,H(.12,.21,.16),.0040,n or (620,230),dk,wf,head=True,tone=tn(.95),infl=.0025,keep=lambda P:~((s.hf(P)<-.010)))
        sm=lambda P:f(P);tz=(lambda q:[H(0,.018,.030),*q[2:]]) if hat else (lambda q:q)
        if bob:
            s.drape(sm,tz([H(0,.030,.112),H(0,.020,.060),H(0,.014,-.01),H(0,.014,-.112)]),np.linspace(-2.05,2.05,19),c,.0165,6,seed,.02,1.03,wf=wf);s.drape(sm,tz([H(0,.022,.115),H(0,.018,.070),H(0,.014,-.01),H(0,.014,-.105)]),np.linspace(-1.95,1.95,14),c,.0175,6,seed+1,.0,.86,o=.0045,wf=wf)
        else:
            e=bk[2]-A(0,0,.012);s.drape(sm,tz([H(0,.030,.112),H(0,.020,.060),H(0,.020,-.02),H(0,.030,-.10),bk[0]*[1,.75,1],e*[1,.8,1]]),np.linspace(-1.05,1.05,13),c,.0165,8,seed,.02,1.0,wf=wf,wild=.05);s.drape(sm,tz([H(0,.030,.115),H(0,.020,.060),H(0,.010,-.02),H(0,.010,-.108)]),[*np.linspace(-1.95,-1.0,5),*np.linspace(1.0,1.95,5),-.5,0,.5],c,.0170,6,seed+1,.0,.98,o=.0042,wf=wf)
        if hat:pass
        elif bangs:fh=lambda P:smin(s.hf(P),f(P),.004);s.fall(fringe(seed+9),c,.0098,seed+9,f=fh,tip=4.,o=.0035);s.fall(curtain(1.3,.046,.8 if bob else 1.1,many=2),c,.0095,seed+8,f=fh)
        else:
            a=[]
            for q in curtain(1.,.004,1.0,many=4):a.append(np.array([*q[:-1],q[-1]*[1.02,.9,.9],[q[-1][0]*.98,q[-1][1]*.6,-.105 if bob else -.135]]))
            s.fall(a,c,.0110,seed+9,K=8,f=lambda P:smin(s.hf(P),f(P),.004),o=.0030);r_=np.random.default_rng(seed+4);top_=[[(sg*.002,y,z),(sg*.030,y*1.02,z-.008),(sg*.062,y*.9-.002,z*.72),(sg*.080,y*.72,z*.30)] for sg in(1,-1) for y,z in((-.050,.114),(-.026,.123),(.0,.127),(.028,.125),(.056,.116))];s.fall(top_,c,.0150,seed+5,K=5,f=f,o=.0030)
def hl(e):return float(np.interp(e[1],YL,LINES['pulled']))-.004
Fig.drape=drape;Fig.hair=hair
# ------------------------------------------------------------------ from parts to the three levels
def union(s,P,skipfar=False,far=False):
    """distance to the whole figure and the nearest part"""
    P=np.asarray(P,'f4');D=np.full(len(P),9.,'f4');K=np.zeros(len(P),int);pad=.12
    for i,(f,lo,hi,*_) in enumerate(s.fields):
        k=((P>lo-pad)&(P<hi+pad)).all(1)
        if not k.any():continue
        v=pf(f,P[k]);j=np.where(k)[0];m=v<D[j];D[j[m]]=v[m];K[j[m]]=i
    return D,K
def finish(s,nfar=150):
    out=[]
    if os.environ.get('MW_DBG'):print('   close',[len(p[1]) for p in s.parts[0] if len(p[1])>99],'small',sum(len(p[1]) for p in s.parts[0] if len(p[1])<=99),'near',[len(p[1]) for p in s.parts[1]])
    def place(P,N,head):
        Q=s.T(P,head)
        if head:return Q*s.k,N
        e=1e-3;sl=(np.interp(P[:,2]+e,s.zc,s.zt)-np.interp(P[:,2]-e,s.zc,s.zt))/(2*e);sl=np.where((P[:,2]>.002)&(P[:,2]<1.698),sl,1.);N=N/np.stack([1+0*sl,1+0*sl,np.maximum(sl,.2)],1);return Q*s.k,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    col=np.array([m[:3] for m in s.mats]);rf=np.array([m[3] for m in s.mats]);me=np.array([m[4] for m in s.mats]);fl=np.array([m[5] for m in s.mats])
    for lv in(0,1):
        R=[]
        for P,F,M,N,w,a,h in s.parts[lv]:
            ao=np.ones(len(P));
            for r,k in((.010,.20),(.030,.26),(.075,.28)):ao*=1-k*np.clip(1-union(s,P+N*r)[0]/r,0,1)
            u0=union(s,P)[0];hid=(u0<(-.0046 if lv==0 else -.0022))&(w[:,11:].sum(1)<.02)&(P[:,2]>getattr(s,'_hz',.80))&(P[:,2]<1.42);k=~hid[F].all(1);F,M=F[k],M[k]   # what other clothes cover is never seen
            if not len(F):continue
            q=F.ravel();Mi=np.repeat(M,3);p2,n2=place(P,N,h);R.append((p2[q],n2[q],np.clip(col[Mi]*a[q]*ao[q][:,None],0,1),rf[Mi],me[Mi],fl[Mi],w[q]))
        out.append([np.concatenate(x) for x in zip(*R)])
    # far: one skin round everything
    lo=np.min([f[1] for f in s.fields],0);hi=np.max([f[2] for f in s.fields],0);gap=not hasattr(s,'skirtf') and getattr(s,'tophem',.8)>.7;g=lambda P:(lambda u:np.maximum(u,np.where(P[:,2]<.80,.011-np.abs(P[:,0]),-1.)) if gap else u)(union(s,P)[0]-.004);P,F=mesh_sdf(g,lo,hi,.013);P,F=reduce_w(P,F,nfar,lambda P:.75*sst(1.43,1.50,P[:,2])*sst(.20,.14,np.abs(P[:,0])));P,F=used(P,F);N=grad(g,P,.018);x=P[F];fn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);gn=np.zeros_like(P,dtype=float)
    for i_ in range(3):np.add.at(gn,F[:,i_],fn)
    gn/=np.maximum(np.linalg.norm(gn,axis=1,keepdims=True),1e-12);N=N*.35+gn;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);C=P[F].mean(1);_,K=union(s,C);Mi=np.array([s.fields[k][3] for k in K]);H=np.array([s.fields[k][6] for k in K])
    _,Kv=union(s,P);top3=F[np.arange(len(F)),P[F][:,:,2].argmax(1)];K=np.where(C[:,2]>1.635,Kv[top3],K);Mi=np.array([s.fields[k][3] for k in K]);wv=np.zeros((len(P),NB))
    for k in np.unique(Kv):j=Kv==k;wv[j]=s.fields[k][5](P[j])
    for k in np.unique(K):
        j=np.where(K==k)[0]
        for g_,m,_ in s.fields[k][4]:Mi[j[g_(C[j].astype('f4'))<0]]=s.mt(m)
    col=np.array([m[:3] for m in s.mats]);rf=np.array([m[3] for m in s.mats]);me=np.array([m[4] for m in s.mats]);fl=np.array([m[5] for m in s.mats])
    hv=np.array([s.fields[k][6] for k in Kv]);a1,b1=place(P,N,False);a2,b2=place(P,N,True);p2=np.where(hv[:,None],a2,a1);n2=np.where(hv[:,None],b2,b1);q=F.ravel();Mi=np.repeat(Mi,3);out.append([p2[q],n2[q],col[Mi],rf[Mi],me[Mi],fl[Mi],wv[q]]);return out
def rel(R,o,o0):M=np.zeros((3,4));M[:,:3]=R;M[:,3]=np.asarray(o,float)-R@np.asarray(o0,float);return M
def spline(x,y,d0,d1):
    x,y=np.array(x,float),np.array(y,float);n=len(x);h=np.diff(x);A_=np.zeros((n,n));b=np.zeros(n);A_[0,0]=A_[-1,-1]=1;b[0],b[-1]=d0,d1
    for i in range(1,n-1):A_[i,i-1:i+2]=h[i],2*(h[i]+h[i-1]),h[i-1];b[i]=3*(h[i]*(y[i]-y[i-1])/h[i-1]+h[i-1]*(y[i+1]-y[i])/h[i])
    m=np.linalg.solve(A_,b)
    def f(q):i=int(np.clip(np.searchsorted(x,q)-1,0,n-2));t=(q-x[i])/h[i];return y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+y[i+1]*t*t*(3-2*t)-m[i+1]*h[i]*t*t*(1-t)
    return f
class Step:
    """path of one foot (as in movers.py): in the stance it is fixed on the ground that passes below, S metres per cycle"""
    def __init__(s,S,D,y0,an,heel,ball,p0,flat,off,p1,swing,toe=60):
        s.S,s.D,s.y0,s.an,s.heel,s.ball,s.toe=S,D,y0,an,heel,ball,toe;s.p=spline([0,flat,off,(off+D)/2,D],[p0,0,0,p1*.36,p1],-p0/flat,0);e=1e-3
        a,b=s.stance(D),s.stance(D-e);c,d=s.stance(0),s.stance(e);k=[D]+[q[0] for q in swing]+[1.];V=lambda i:[a[i]]+[q[i+1] for q in swing]+[c[i]]
        s.y=spline(k,V(0),(a[0]-b[0])/e,(d[0]-c[0])/e);s.z=spline(k,V(1),(a[1]-b[1])/e,min((d[1]-c[1])/e,-.30 if D>.5 else 0));s.q=spline(k,V(2),(a[2]-b[2])/e*.4,0)
    def stance(s,ph):
        p=float(s.p(ph));g=s.y0+s.S*ph;piv,loc=(g+s.heel,D3(0,s.heel,-s.an)) if p>0 else (g+s.ball,D3(0,s.ball,-s.an));o=rot(0,-p)@loc;return piv-o[1],-o[2],p
    def __call__(s,ph):
        ph%=1
        if ph<=s.D:y,z,p=s.stance(ph);toe=min(max(-p,0),s.toe)
        else:y,z,p=s.y(ph),s.z(ph),s.q(ph);toe=min(max(-p,0),s.toe)*(1-sst(s.D,s.D+.12,ph))
        return y,z,p,toe
def poses(s):
    """48 x 22 skin matrices"""
    g=s.g;k=s.k;H=s.H;amp=g.get('amp',1.);jog=g.get('jog',0);J={n:s.T(v[None],n=='H')[0]*k for n,v in s.J.items()};an=J['an',0][2];hz=J['hip',0][2];th,sh=hz-J['kn',0][2],J['kn',0][2]-an;kk=hz/.886
    if jog:
        S=g.get('S',2.0*kk);D=.36;st=Step(S,D,-.265*kk,an,.066*k,-.128*k,7,.05,.15,-48,[(.47,.52*kk,an+.32*kk,-86),(.60,.36*kk,an+.47*kk,-88),(.74,-.02*kk,an+.36*kk,-40),(.87,-.33*kk,an+.18*kk,2)])
    else:S=g.get('S',.735*H*hz/.886/k*(.32+.68*amp));D=.62;q=.85+.15*amp;y0=-S*.25;yA=S*(D-.25);st=Step(S,D,y0,an,.066*k,-.128*k,18*q,.09,.34,-50*q,[(.74,yA*.42,an+.085*H*q*g.get('lift',1),-34*q),(.87,-yA*.50,an+.030*H,4)])
    s.S=S;ms=[];wd=g.get('width',.040 if s.m else .032)*H*(.45 if jog else 1);dbg=[]
    for j in range(NF):
        ph=j/NF;c,sn=math.cos(2*math.pi*ph),math.sin(2*math.pi*ph);lean=g.get('lean',2.);stoop=g.get('stoop',0.);M=np.zeros((NB,3,4));M[:,:,:3]=I3
        if jog:z=hz-.028*k*0-.030*kk+.026*kk*math.cos(4*math.pi*(ph-.43));Rp=rot(2,7*c)@rot(0,lean*.6)@rot(1,3.5*sn);Rc=rot(2,-9*c)@rot(0,lean);lat=-.008*math.cos(2*math.pi*(ph-.2))
        else:z=hz-.018*H/1.7-.006*k-(.018*H/1.7*(.4+.6*amp))*math.cos(4*math.pi*(ph-.03))-g.get('drop',0.);Rp=rot(2,(6.5 if s.m else 8)*c*amp)@rot(0,2+lean*.4)@rot(1,(2.6 if s.m else 4.2)*sn*amp);Rc=rot(2,-6.5*c*amp)@rot(0,lean+stoop)@rot(1,-1.3*sn*amp);lat=-.016*g.get('sway',1.)*math.cos(2*math.pi*(ph-.31))
        Op=D3(lat,g.get('back',0.),z);M[0]=rel(Rp,Op,J['O']);Oc=Op+Rp@(J['C']-J['O']);M[1]=rel(Rc,Oc,J['C']);ch=lambda p:Oc+Rc@(np.asarray(p,float)-J['C']);Hp=ch(J['H']);Rh=rot(2,g.get('look',0)+(-6.5*c*amp*.25))@rot(0,g.get('head',0.)+1.2*math.cos(4*math.pi*(ph-.1))*amp)@rot(1,g.get('tilt',0));M[2]=rel(Rh,Hp,J['H']);ang=[]
        for i,sg in enumerate((-1,1)):
            y,zf,p,t=st(ph+(.5 if i else 0));hp=Op+Rp@(J['hip',i]-J['O']);kn,ank=W.ik(hp.astype('f4'),np.array((sg*wd+lat*.3,y,zf),'f4'),th,sh,(sg*g.get('knee',.05),-1,.1));kn,ank=kn.astype(float),ank.astype(float);x=Rp[:,0]
            def fr(d):zz=un(d);xx=un(x-zz*(x@zz));return np.stack([xx,np.cross(zz,xx),zz],1)
            F0=np.stack([D3(1,0,0),np.cross(D3(0,0,-1),D3(1,0,0)),D3(0,0,-1)],1);M[3+i]=rel(fr(kn-hp)@F0.T,hp,J['hip',i]);M[5+i]=rel(fr(ank-kn)@F0.T,kn,J['kn',i]);R=rot(2,sg*g.get('out',7))@rot(0,-p);M[7+i]=rel(R,ank,J['an',i]);b=D3(0,-.128*k,-an);M[9+i]=rel(R@rot(0,-t),ank+R@b,J['an',i]+b)
            ang.append([math.degrees(math.atan2(-(v[1]-hp[1]),hp[2]-v[2])) for v in(kn,ank)]);dbg.append(np.linalg.norm(ank-D3(sg*wd+lat*.3,y,zf)))
        lg=g.get('hemlong',0);sm=lambda *v:4*math.log(sum(math.exp(x/4) for x in v));an_=[(max(q) if lg else q[0],min(q) if lg else q[0]) for q in ang]
        for i in(0,1):hp=Op+Rp@(J['hip',i]-J['O']);M[18+i]=rel(rot(0,-sm(an_[i][0],an_[1-i][0]*.55,-4)),hp,J['hip',i]);M[20+i]=rel(rot(0,sm(-an_[i][1],-an_[1-i][1]*.55,-4)),hp,J['hip',i])
        for a in s.arm.values():
            i=a.i;sg=a.s;S0,E0,W0=J['sh',i],J['el',i],J['wr',i];u0,v0=un(E0-S0),un(W0-E0);ua,fa=np.linalg.norm(E0-S0),np.linalg.norm(W0-E0);Sp=ch(S0+D3(0,0,a.q.get('lift',0)*k))
            if a.mode=='swing':
                c1,c2=[math.cos(2*math.pi*(ph+(.5 if sg>0 else 0)-l)) for l in(.02,.07)];ab=a.q.get('abd',g.get('abd',8.));d=lambda t,b:un(D3(sg*math.sin(math.radians(b)),-math.sin(math.radians(t))*math.cos(math.radians(b)),-math.cos(math.radians(t))*math.cos(math.radians(b))))
                if jog:sw=-22-26*c1;el=92-12*c2;u1=d(sw,ab+6);v1=un(d(sw+el,ab)+D3(-sg*(.22-.12*c2),0,0))
                else:A_s=(23*amp)*a.q.get('swing',g.get('swing',1.));sw=1-A_s*c1+a.q.get('sw',0);el=17-11*c2*min(1,A_s/23)+a.q.get('el',0);u1=d(sw,ab);v1=d(sw+el,ab*.35)
                A1=arc(u0,u1);A2=arc(A1@v0,v1)@A1;E=Sp+Rc@u1*ua;Wp=E+Rc@v1*fa;Rh_=Rc@A2;M[11+i]=rel(Rc@A1,Sp,S0);M[13+i]=rel(Rc@A2,E,E0);M[15+i]=rel(Rh_,Wp,W0)
            else:
                world=a.q.get('path');Rb=I3 if world else Rc;Ec,Wc=[s.T(v[None])[0]*k for v in(a.E0,a.W0)]
                if world:tg=np.asarray(world(ph,s),float);pol=a.q.get('pole',(sg*.5,.6,-1))
                else:b=a.q.get('bob',1.);tg=ch(Wc+D3(0,.004*math.cos(2*math.pi*ph+i*3),.006*math.cos(4*math.pi*(ph-.1)))*b*k);pol=Rc@(Ec-(ch(S0)*0+S0+Wc)/2)
                E,Wp=[v.astype(float) for v in W.ik(Sp.astype('f4'),tg.astype('f4'),ua,fa,pol)];A1=arc(Rc@u0,un(E-Sp))@Rc;A2=arc(A1@v0,un(Wp-E))@A1;Rh_=Rb@a.Q.T if not a.q.get('free') else A2;M[11+i]=rel(A1,Sp,S0);M[13+i]=rel(A2,E,E0);M[15+i]=rel(Rh_,Wp,W0)
                if world:dbg.append(np.linalg.norm(Wp-tg))
            if a.q.get('bag'):g0=s.T((a.W+a.f*.085+a.n*.018)[None])[0]*k;g1=M[15+i][:,:3]@g0+M[15+i][:,3];M[17]=rel(rot(0,7*math.cos(2*math.pi*(ph+(.5 if sg>0 else 0)-.12))*amp),g1,g0)
        if getattr(s,'custom',None):s.custom(ph,M,J)
        ms.append(M)
    s.reach=max(dbg);return np.array(ms)
def save(s,kind='walk'):
    lods=finish(s);mats=poses(s);d=dict(name=s.name,kind=kind,mpc=s.S,h=s.H,share=s.share,cold=s.cold or '',mats=mats.astype('f4'))
    for i,L in enumerate(lods):
        P,N,c,rg,me,fl,w=L;ids,wt=skin4(w);d.update({f'l{i}':np.array(weld(P,N,c,rg,me,fl,ids,wt),object)}) if 0 else None;r=weld(P,N,c,rg,me,fl,ids,wt)
        for q,v in zip('pncbwf',r):d[f'{q}{i}']=v
    np.savez_compressed(CACHE+s.name+'.tmp.npz',**d);os.replace(CACHE+s.name+'.tmp.npz',CACHE+s.name+'.npz');check(s.name,lods[0],mats,s.S)
    print('FIG',s.name,'mpc',round(s.S,3),'tris',[len(d[f'f{i}']) for i in(0,1,2)],'verts',[len(d[f'p{i}']) for i in(0,1,2)],'reach',round(s.reach,4),round(time.time()-t0,1),'s',flush=True)
def skin4(w):
    ix=np.argsort(-w,1,kind='stable')[:,:4];v=np.take_along_axis(w,ix,1);v=np.maximum(v,0);v/=np.maximum(v.sum(1,keepdims=True),1e-9);q=np.floor(v*255+.5).astype(int);q[:,0]+=255-q.sum(1);ix=np.where(q>0,ix,0);return ix.astype('u1'),q.astype('u1')
def weld(P,N,c,rg,me,fl,ids,wt):
    """triangle soup -> indexed vertices; flat positions in 1/8000 m, colours stored as square roots"""
    p=np.round(P*8000);assert np.abs(p).max()<32767,np.abs(P).max();N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);p=np.c_[p,fl].astype('i2');n=np.c_[np.round(N*127),np.round(me*127)].astype('i1');c=np.c_[np.round(np.sqrt(np.clip(c,0,1))*255),np.clip(np.round(rg*255),1,255)].astype('u1')
    K=np.ascontiguousarray(np.c_[p,np.round(n/3),np.round(c/2.),ids,wt].astype('i4'));K=K.view([('',K.dtype)]*K.shape[1]).ravel();_,i,inv=np.unique(K,return_index=True,return_inverse=True);F=inv.reshape(-1,3);F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    u,F=np.unique(F,return_inverse=True);i=i[u];F=F.reshape(-1,3);return p[i],n[i],c[i],ids[i],wt[i],F.astype('u2')
def check(name,L,mats,mpc):
    P,w=L[0],L[6];k=w[:,7:11].sum(1)>.9;P,w=P[k],w[k];H=np.c_[P,np.ones(len(P))];Q=np.array([np.einsum('nb,bij,nj->ni',w,M,H) for M in mats]);lo=Q[...,2].min(1);sl=[]
    for i in range(NF):
        a,b=Q[i],Q[(i+1)%NF];g=(a[:,2]<lo[i]+.012)&(b[:,2]<lo[(i+1)%NF]+.012)
        if g.any() and lo[i]<.02:sl.append(np.median((b-a)[g,1])*NF-mpc)
    print('  sole z',round(lo.min(),3),'..',round(lo.max(),3),'slip m/cycle median',round(float(np.median(np.abs(sl))),3),'max',round(float(np.abs(sl).max()),3))
# ------------------------------------------------------------------ pack
def pack():
    import glob
    B=[];off=0;J=[];MT=[]
    def blob(a):
        nonlocal off
        b=a.tobytes();o=off;B.append(b);off+=len(b);q=-off%4;B.append(b'\0'*q);off+=q;return o
    names=[n for n in ORDER if os.path.exists(CACHE+n+'.npz')] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(CACHE+'*.npz'))]
    for n in names:
        d=np.load(CACHE+n+'.npz');L=[]
        for i in(0,1,2):F=d[f'f{i}'];p=d[f'p{i}'];assert len(p)<65536 and F.max()<len(p);L.append(dict(nv=len(p),ni=int(F.size),pos=blob(p),nor=blob(d[f'n{i}']),col=blob(d[f'c{i}']),bid=blob(d[f'b{i}']),bwt=blob(d[f'w{i}']),idx=blob(F.astype('u2'))))
        mx=np.abs(d['p0'][:,:3].astype(float)/8000).max(0);a=dict(name=n,kind=str(d['kind']),mpc=round(float(d['mpc']),4),half=[round(float(v),3) for v in mx],lod=L,h=round(float(d['h']),3),share=SHARE.get(n,round(float(d['share']),3)));cd=COLD.get(n) or str(d['cold'])
        if cd and cd in names:a['cold']=cd
        J.append(a);MT.append(d['mats'])
    mt=np.stack(MT).astype('<f4');assert mt.shape[1:]==(NF,NB,3,4) and np.isfinite(mt).all();o=blob(mt);b=b''.join(B);js=json.dumps(dict(frames=NF,bones=NB,mats=o,scale=1/8000,assets=J),separators=(',',':'))
    open(OUT+'.bin.tmp','wb').write(b);open(OUT+'.json.tmp','w').write(js);os.replace(OUT+'.bin.tmp',OUT+'.bin');os.replace(OUT+'.json.tmp',OUT+'.json')
    T_=[sum(a['lod'][i]['ni']//3 for a in J) for i in(0,1,2)];print('PACK',len(J),'assets',round(len(b)/1e6,2),'MB; mean triangles',[round(t/len(J)) for t in T_],'close range',min(a['lod'][0]['ni']//3 for a in J),max(a['lod'][0]['ni']//3 for a in J))
# ------------------------------------------------------------------ pictures of the packed files
class Packed:
    def __init__(s,path=None):
        path=path or OUT;s.d=json.load(open(path+'.json'));s.b=open(path+'.bin','rb').read();s.i={a['name']:i for i,a in enumerate(s.d['assets'])};n=len(s.i);s.M=np.frombuffer(s.b,'<f4',n*NF*NB*12,s.d['mats']).reshape(n,NF,NB,3,4).astype(float)
    def posed(s,name,ph,lod):
        a=s.d['assets'][s.i[name]];l=a['lod'][lod];g=lambda k,t:np.frombuffer(s.b,t,l['nv']*4,l[k]).reshape(-1,4);p=g('pos','<i2');n=g('nor','i1')/127.;c=g('col','u1')/255.;bi=g('bid','u1').astype(int);bw=g('bwt','u1')/255.;F=np.frombuffer(s.b,'<u2',l['ni'],l['idx']).reshape(-1,3).astype(int)
        x=ph*NF;i=int(x)%NF;t=x-int(x);M=s.M[s.i[name]][i]*(1-t)+s.M[s.i[name]][(i+1)%NF]*t;Q=np.einsum('nk,nkij->nij',bw,M[bi]);P=np.einsum('nij,nj->ni',Q[:,:,:3],p[:,:3]*s.d['scale'])+Q[:,:,3];N=np.einsum('nij,nj->ni',Q[:,:,:3],n[:,:3]);return P,N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),np.c_[c[:,:3]**2,c[:,3]],n[:,3],p[:,3],F
def scene(sun=(48,0,-38)):
    sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=90
    try:pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices();[setattr(d,'use',d.type=='METAL') for d in pr.devices];sc.cycles.device='GPU'
    except Exception as e:print('no gpu',e)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.62,.74,.92,1);bg.inputs[1].default_value=.8
    su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.4;su.data.angle=.02;su.data.color=(1,.95,.86);bpy.context.collection.objects.link(su);su.rotation_euler=[math.radians(q) for q in sun]
    mt=bpy.data.materials.new('v');mt.use_nodes=True;nt=mt.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='col';nt.links.new(at.outputs['Color'],bs.inputs['Base Color']);nt.links.new(at.outputs['Alpha'],bs.inputs['Roughness']);am=nt.nodes.new('ShaderNodeAttribute');am.attribute_name='met';nt.links.new(am.outputs['Fac'],bs.inputs['Metallic'])
    ge=nt.nodes.new('ShaderNodeNewGeometry');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');ou=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');nt.links.new(ge.outputs['Backfacing'],mx.inputs[0]);nt.links.new(bs.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],ou.inputs[0])   # the page draws front faces only
    gm=bpy.data.materials.new('g');gm.use_nodes=True;next(n for n in gm.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.30,.29,.27,1);me=bpy.data.meshes.new('g');me.from_pydata([(-99,-99,0),(99,-99,0),(99,99,0),(-99,99,0)],[],[(0,1,2,3)]);me.materials.append(gm);bpy.context.collection.objects.link(bpy.data.objects.new('g',me))
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(cam);sc.camera=cam;return mt,cam
def putfig(pk,mt,name,ph,lod,at=(0,0),yaw=0):
    P,N,c,met,fl,F=pk.posed(name,ph,lod);R=rot(2,yaw);P=P@R.T+D3(*at,0);N=N@R.T;me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],F.tolist());a=me.color_attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',c.astype('f4').ravel());a=me.attributes.new('met','FLOAT','POINT');a.data.foreach_set('value',met.astype('f4'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.normals_split_custom_set_from_vertices(N.tolist());me.materials.append(mt);o=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(o);return o,P
def shot(cam,eye,to,ang,res,f):
    from mathutils import Vector as V
    sc=bpy.context.scene;cam.location=eye;cam.rotation_euler=(V(to)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.angle=math.radians(ang);cam.data.clip_start=.02;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=f;bpy.ops.render.render(write_still=True)
def montage(im,f,geo=None,tile=None):
    os.system('magick montage '+' '.join(im)+f' -background "#888" -geometry +3+3 -tile {tile or str(len(im))+"x1"} -quality 88 {f} 2>/dev/null');[os.remove(q) for q in im]
def test(av):
    kind,names=av[0],av[1:];pk=Packed();mt,cam=scene();o_=ROOT+f'/out/{PK}_'+os.environ.get('MW_TAG',kind);im=[];tmp=ROOT+f'/out/_{PK}_{os.getpid()}_';names=names or [a['name'] for a in pk.d['assets']];lod=int(os.environ.get('MW_LOD','0'));yaw=float(os.environ.get('MW_YAW','0'));jw=lambda n,ph,b,p:(lambda M:M[:,:3]@np.asarray(p,float)+M[:,3])(pk.M[pk.i[n]][int(ph*NF)%NF][b])
    clr=lambda:[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('m')]
    if kind=='line':   # a row at eye height
        per=int(os.environ.get('MW_PER','8'))
        for r in range(0,len(names),per):
            q=names[r:r+per];clr();r_=np.random.default_rng(r+3)
            for i,n in enumerate(q):putfig(pk,mt,n,float(r_.uniform()),lod,((i-(len(q)-1)/2)*.95,0),yaw+(0 if yaw else -18+36*(i%2)))
            w=len(q)*.95;f=tmp+f'{r}.jpg';di=6.;shot(cam,(0,-di,1.55),(0,0,.90),2*math.degrees(math.atan(1.06/di)),(int(760*w/2.12),760),f);im.append(f)
        montage(im,o_+'.jpg',tile='1x'+str(len(im)))
    elif kind=='pair':   # parent and child hand in hand
        for a_,b_ in(('w_parent','w_child'),('c_parent','c_child')):
            for i in range(6):
                clr();y=yaw or -25;R=rot(2,y);putfig(pk,mt,a_,i/6,lod,(0,0),y);d=R@D3(GAP,0,0);putfig(pk,mt,b_,i/6,lod,(d[0],d[1]),y);f=tmp+f'{len(im)}.jpg';shot(cam,(.2,-4.6,1.4),(.2,0,.82),2*math.degrees(math.atan(.98/4.6)),(560,720),f);im.append(f)
        montage(im,o_+'.jpg',tile='6x')
    elif kind=='turn':
        for n in names:
            for y in(0,45,90,180,225):clr();putfig(pk,mt,n,.12,lod,(0,0),y);h=pk.d['assets'][pk.i[n]]['h'];f=tmp+f'{len(im)}.jpg';shot(cam,(0,-4.6,1.5),(0,0,h*.5),2*math.degrees(math.atan((h*.5+.14)/4.6)),(460,820),f);im.append(f)
        montage(im,o_+'.jpg',tile='5x')
    elif kind=='cycle':
        for n in names:
            for i in range(8):clr();putfig(pk,mt,n,i/8,lod,(0,0),yaw or 90);h=pk.d['assets'][pk.i[n]]['h'];f=tmp+f'{len(im)}.jpg';shot(cam,(0,-4.6,1.1),(0,0,h*.5),2*math.degrees(math.atan((h*.5+.12)/4.6)),(360,640),f);im.append(f)
        montage(im,o_+'.jpg',tile='8x')
    else:   # close-ups: face, hands, shoes, torso, back
        for n in names:
            a=pk.d['assets'][pk.i[n]];h=a['h'];kz=h/1.72
            for y in dict(face=(0,35,90,180),torso=(20,160),back=(180,130),hands=(90,270),shoes=(35,120),skirt=(0,90,180)).get(kind,(20,)):
                clr();ph=.12;o,P=putfig(pk,mt,n,ph,lod,(0,0),y);R=rot(2,y);t,r,di=dict(face=(jw(n,ph,2,(0,-.0,1.60*kz)),.19,1.6),torso=(D3(0,0,1.18*kz),.42,2.6),back=(D3(0,0,1.18*kz),.42,2.6),shoes=(D3(0,0,.13),.30,1.8),skirt=(D3(0,0,.75*kz),.5,3.)).get(kind,(None,.17,1.4))
                if t is None:
                    b=15 if y==90 else 16;l=a['lod'][0];bi=np.frombuffer(pk.b,'u1',l['nv']*4,l['bid']).reshape(-1,4)[:,0];bw=np.frombuffer(pk.b,'u1',l['nv']*4,l['bwt']).reshape(-1,4)[:,0];q=(bi==b)&(bw>200);t=(P[q].mean(0) if q.any() else D3(0,0,.8))
                else:t=R@t
                f=tmp+f'{len(im)}.jpg';shot(cam,(t[0]*.9,t[1]-di,t[2]+di*.10),t,2*math.degrees(math.atan(r/di)),(520,560),f);im.append(f)
        montage(im,o_+'.jpg',tile=os.environ.get('MW_TILE',f'{min(len(im),8)}x'))
    print('SHEET',o_+'.jpg',round(time.time()-t0,1),'s')
# ------------------------------------------------------------------ the people
FIG={};ORDER=[];SHARE={};COLD={}
def person(kind='walk'):
    def deco(f):FIG[f.__name__]=(f,kind);ORDER.append(f.__name__);return f
    return deco
COLD.update(w_m_slides='c_m_parka',w_int_m_tall='c_int_tall',w_m_day='c_m_puffer',w_f_skirt='c_f_coat',w_gardener='c_m_parka',w_grad_f='c_f_puffer',w_grad_m='c_m_puffer',w_f_shorts='c_f_puffer',w_int_f_afro='c_int_afro')
WH,BK,GY=mat('e6e6e3',.6),mat('26282c',.6),mat('9a9ea5',.6)
def cable(s,c=None):pass
# ---- students, men
@person()
def w_m_day():
    s=Fig('w_m_day',1.76,'m',seed=1,share=8,amp=1.05);s.trousers(BOT('2f3f5c'),'straight',cuff=.028);s.top(TOP('dedcd6'),neck='crew',trim=mat('d2d0ca'),paint=[(blk(0,1.262,.082,.020),mat('3f5f86'),.02)]);s.arms(.45);s.shoes('sneaker',WH,mat('d8d6d0',.7),mat('6f7f95',.7));s.head(glasses='1a1a1c');s.hair('side');s.backpack(mat('24272d',.8),mat('3a3f48'));return s
@person()
def w_m_hoodie():
    s=Fig('w_m_hoodie',1.72,'m',seed=2,share=6,skin='warm',face=dict(w=1.03,jaw=1.08),lean=3);s.trousers(BOT('43474f'),'tapered',cuff=.045);c=TOP('8d9298');s.top(c,ease=.017,sl=1.96,r=(.056,.055,.037),hem=.81,cuff=.05,hemband=.05,trim=shade(c,.86));s.hood(c,cord=mat('e8e6e0'));s.arms(1.9);s.shoes('runner',mat('dcdcd8'),mat('eeeeec'),mat('8fa3b5'),mat('30343a'));s.head();s.hair('short');s.backpack(mat('4b5a4a',.85),mat('2c342d'),w=.29,h=.46,d=.15,kind='roll',pocket=False);return s
@person()
def w_m_shorts():
    s=Fig('w_m_shorts',1.80,'m',seed=3,share=6,skin='tan',cold='c_m_parka',face=dict(jaw=1.06,cheek=1.05),arms={-1:dict(grip='cup',swing=.45,el=10)},amp=1.02);c=TOP('2e3338');s.trousers(BOT('6d6f66'),'shorts',hem=.56);s.top(c,ease=.018,sl=.70,r=(.050,.060,.068),hem=.80,paint=[(disc(0,1.235,.056),mat('d8b45a'),.02),(lambda P:np.maximum(disc(0,1.235,.056)(P),P[:,2]-1.232+.9*np.abs(np.abs(P[:,0]+.004)-.018)).astype('f4'),mat('4f6a78'),.02)]);s.bareleg(.62,mat('e9e9e6'),(.17,));s.arms(.5);s.shoes('runner',mat('3a3e46'),mat('e4e4e2'),mat('c9502e'),mat('e0e0de'));s.head();s.hair('crop');s.cup(-1,'thermos',mat('3f6f8c',.35,.35));return s
@person()
def w_m_shirt():
    s=Fig('w_m_shirt',1.78,'m',seed=4,share=5,skin='light',face=dict(w=.96,jaw=.94,nl=1.05),arms={1:dict(abd=13,swing=.6)});s.trousers(BOT('a8987a'),'slim',hem=.085);c=TOP('a9bccf');s.top(c,ease=.012,sl=1.52,r=(.050,.049,.045),hem=.80,neck='polo',rib=0,slitz=.03,cuff=.035,trim=shade(c,.88));s.collar(c);s.placket(1.415,.85,shade(c,.97),mat('eceae4',.4),nb=6);s.patch(np.array([[.045,.075,.105]]*2),np.array([[1.27]*3,[1.19]*3]),shade(c,.94),.0024);s.arms(1.42);s.shoes('canvas',mat('3b4658'),mat('e6e4de'));s.head(glasses='6b4a2a');s.hair('side','dark',seed=9);s.messenger(1,mat('5a4634',.7),mat('3f3024',.6));return s
@person()
def w_m_phone():
    s=Fig('w_m_phone',1.70,'m',seed=5,share=5,amp=.72,face=dict(w=1.04,chin=.92),head=20,stoop=5,arms={-1:dict(mode='hold',W=(-.085,-.265,1.13),grip='phone',f=(.32,-.50,.60),n=(.12,.75,.60))});s.trousers(BOT('32353b'),'wide',hem=.06,band=.04);c=TOP('e0ddd4');k=mat('4b6076');s.top(c,ease=.018,sl=.72,r=(.050,.060,.067),hem=.80,trim=k,paint=[(lambda P:np.maximum(np.abs(P[:,2]-1.205)-.034,np.abs(P[:,0])-.21).astype('f4'),k,.022)]);s.arms(.5,flag=1);s.shoes('canvas',mat('23252a'),mat('e6e4de'));s.head();s.hair('boy');s.phone(-1);return s
@person()
def w_m_slides():
    s=Fig('w_m_slides',1.74,'m',seed=6,share=3,skin='warm',amp=.86,face=dict(w=1.02),arms={1:dict(grip='hook',swing=.45,abd=12)},bulk=1.05);s.trousers(BOT('3c4a63'),'shorts',hem=.58,band=.035);s.top(TOP('c4cad0'),ease=.016,sl=.66,r=(.049,.058,.064),hem=.80);s.bareleg(.64);s.slides(mat('2c3138',.6));s.arms(.5);s.head();s.hair('short',seed=17);s.handbag(1,mat('dfe3e6',.35),.20,.17,.16,'lunch',mat('cfd4d8',.4),.10);return s
@person()
def w_m_sport():
    s=Fig('w_m_sport',1.89,'m',seed=7,share=3,skin='tan',amp=1.06,bulk=1.05,face=dict(jaw=1.10,chin=1.08),arms={-1:dict(grip='hook',swing=.4,abd=13)});s.trousers(BOT('1f2329',.6),'tapered',cuff=.03,paint=[(lambda P:np.maximum(np.abs(P[:,1]-.004)-.010,.150-np.abs(P[:,0])).astype('f4'),mat('dcdcdc'),.03)] if 0 else ());c=TOP('2f4f7d',.55);s.top(c,ease=.016,sl=1.95,r=(.054,.054,.038),hem=.82,neck='tight',cuff=.03,hemband=.035,trim=mat('1e2c44'),paint=[(lambda P:np.maximum(1.325-P[:,2],-np.minimum(1,1)*.0+np.abs(P[:,0])-.155).astype('f4'),mat('e2e2e0',.6),None)]);s.placket(1.445,.83,mat('c9ccd0',.3,.6),w=.010,nb=0);s.collar(c,gap=6,stand=.022,leaf=.030,point=.0);s.arms(1.9);s.shoes('runner',WH,mat('f0f0ee'),mat('2f4f7d'),mat('2f4f7d'));s.head();s.hair('crop',seed=8);s.handbag(-1,mat('30333a',.7),.46,.24,.22,'sport',mat('b9402f'),.12,n=(200,60));return s
@person()
def w_m_big():
    s=Fig('w_m_big',1.75,'m',seed=8,share=3,bulk=1.20,belly=.030,skin='mid',face=dict(w=1.14,jaw=1.22,chin=1.15,cheek=1.18),amp=.92,abd=13,arms={-1:dict(mode='hold',W=(-.20,-.26,1.10),grip='cup',f=(.12,-1,.10),n=(1,.1,0))});s.trousers(BOT('5a5247'),'straight');c=TOP('46604f');s.top(c,ease=.012,sl=.66,r=(.050,.056,.060),hem=.80,neck='polo',rib=0,cuff=.018,trim=mat('d6cfb8'));s.collar(mat('d6cfb8'));s.placket(1.41,1.26,c,mat('d6cfb8'),nb=3);s.arms(.5,flag=1);s.shoes('sneaker',mat('6d7077'),mat('dcdad4'));s.head(glasses='22242a');s.hair('short',seed=12);s.cup(-1,'coffee');return s
# ---- students, women
@person()
def w_f_dress():
    s=Fig('w_f_dress',1.63,'f',seed=2,skin='light',share=4,cold='c_f_coat',arms={-1:dict(mode='hold',W=(-.115,-.135,1.245),grip='fist',f=(.25,-.30,1.),n=(.6,.7,0),pole=(-.6,.5,-1))});c=TOP('dcc684');s.top(c,ease=.006,tuck=True,sl=.5,r=(.046,.050,.056),neck='scoop',rib=0,drape=.3);s.skirt(c,hem=.55,pl=7,amp=.013);s.belt(shade(c,.8)[:5]+(0,),z=1.018,w=.022,f=lambda P:np.minimum(s.topf(P),s.skirtf(P)));s.bareleg(.63,mat('e9e9e6'));s.arms(.36);s.shoes('canvas',mat('ecebe6'));s.head();s.hair('long','dark',bangs=False);s.tote(-1,mat('d9d2bd',.9),mat('55705d',.8));return s
@person()
def w_f_jeans():
    s=Fig('w_f_jeans',1.66,'f',seed=11,share=8,cold='c_f_puffer',face=dict(w=.97),amp=1.0);s.trousers(BOT('7f9cba'),'wide',hem=.058,cuff=.02);s.top(TOP('e6e2dc'),ease=.013,sl=.58,r=(.046,.052,.056),hem=.86,paint=[(disc(.052,1.285,.015),mat('c8655a'),.008)]);s.arms(.42);s.shoes('sneaker',WH,mat('e2e0da'),mat('c9a0a0'));s.head();s.hair('pony','black');s.backpack(mat('b9a58c',.85),mat('6e5a46'),w=.27,h=.36,d=.13,kind='school',bottle=(mat('9fc3cf',.2),1));return s
@person()
def w_f_hoodie():
    s=Fig('w_f_hoodie',1.68,'f',seed=4,share=5,amp=.74,head=18,stoop=4,face=dict(w=.94,nl=.95),arms={-1:dict(mode='hold',W=(-.085,-.265,1.14),grip='phone',f=(.35,-.45,.62),n=(.10,.75,.60))});s.trousers(BOT('6a6e75'),'tapered',cuff=.04);c=TOP('6f9c8c');s.top(c,ease=.015,sl=1.96,r=(.054,.052,.036),hem=.82,cuff=.05,hemband=.05,trim=shade(c,.85));s.hood(c,cord=mat('e8e6e0'));s.arms(1.9);s.shoes('runner',mat('2d3036'),mat('e6e6e6'),lace=mat('c94f3a'));s.head();s.hair('pony','dark',bangs=False);s.phone(-1,case=mat('d9a7b0',.4));s.headphones(mat('e6e2da',.4));return s
@person()
def w_f_skirt():
    s=Fig('w_f_skirt',1.60,'f',seed=13,share=5,skin='fair',face=dict(w=1.0,chin=.8,eye=1.18),arms={1:dict(mode='hold',W=(.075,-.205,1.095),grip='flat',f=(-1,-.05,.12),n=(-.1,1,0),pole=(.8,.5,-1))});c=TOP('f0eeea');s.top(c,ease=.010,tuck=True,sl=.52,r=(.046,.052,.056),drape=.6,neck='polo',rib=0);s.collar(c,leaf=.036,point=.016);s.placket(1.415,1.05,c,nb=4);s.skirt(BOT('39435c'),hem=.60,pleat=True,pl=14,amp=.012,band_=mat('2f374d'),flare=.20);s.bareleg(.68,mat('2b2d33'),(.30,));s.arms(.4);s.shoes('leather',mat('2a2322',.3),mat('1c1a1a'));s.head();s.hair('bob');s.books(1,[mat('7a3f46',.6),mat('3d6a78',.6),mat('d6b25c',.6)]);return s
@person()
def w_f_shade():
    s=Fig('w_f_shade',1.64,'f',seed=14,share=4,skin='light',cold='c_f_long',amp=.9,arms={-1:dict(mode='hold',W=(-.155,-.215,1.245),grip='fist',f=(.22,-.62,.55),n=(.95,.30,0),pole=(-.7,.6,-1))});s.trousers(BOT('cfc4ae'),'wide',hem=.06);c=TOP('d9b3ad',.7);s.top(c,ease=.014,sl=1.98,r=(.050,.049,.036),hem=.82,neck='crew',rib=0,open_=vopen(1.0,.1,.030),drape=.9);s.inner(mat('efece6'),z0=.98);s.hood(c,n=(460,90));s.arms(1.92);s.shoes('flat',mat('b98a72',.5),mat('6a5144'));s.bareleg(.16,None,n=(160,0));s.head();s.hair('bob','black',bangs=False);s.umbrella(-1,mat('b9a7c9',.55),mat('3b3a44',.6));return s
@person()
def w_f_office():
    s=Fig('w_f_office',1.67,'f',seed=15,share=4,face=dict(w=.93,jaw=.86,nl=1.0),arms={1:dict(grip='hook',swing=.45,abd=12)});s.trousers(BOT('2b2e36',.8),'straight',hem=.07,crease=True);c=TOP('b7c6d6',.7);s.top(c,ease=.011,tuck=True,sl=1.94,r=(.050,.050,.036),neck='vee',rib=0,cuff=.035,trim=shade(c,.92),drape=.75);s.collar(c,gap=26,leaf=.036,point=.02);s.arms(1.9);s.shoes('flat',mat('1d1c1e',.35),mat('141414'));s.bareleg(.16,None,n=(160,0));s.head();s.hair('bun','dark',bangs=False);s.handbag(1,mat('4a4f5a',.7),.37,.27,.05,'case',mat('2e3238'),.10);return s
@person()
def w_f_shorts():
    s=Fig('w_f_shorts',1.70,'f',seed=16,share=4,skin='warm',legs='long',arms={1:dict(mode='hold',W=(.165,-.235,1.12),grip='cup',f=(-.12,-1,.12),n=(-1,.1,0))});s.trousers(BOT('8fa9c6'),'shorts',hem=.70);s.top(TOP('c7cfe0'),ease=.018,sl=.74,r=(.048,.058,.066),hem=.80,paint=[(blk(0,1.268,.060,.013),mat('46507e'),.02),(blk(0,1.232,.060,.013),mat('c87f6a'),.02)]);s.bareleg(.76,mat('e9e9e6'),(.135,),n=(700,150));s.arms(.55);s.shoes('runner',mat('e6e0da'),mat('efefec'),mat('d79a8c'),mat('8f98b8'));s.head();s.hair('long','brown',hat=True);s.cap(mat('d8cdb6',.85),mat('7f5a40',.85));s.cup(1,'tea');return s
@person()
def w_f_long():
    s=Fig('w_f_long',1.61,'f',seed=17,share=4,skin='mid',hemlong=1,amp=.9,face=dict(w=1.03,cheek=1.08),arms={1:dict(abd=14,swing=.55)});s.skirt(BOT('5f6f63'),hem=.27,flare=.10,pl=9,amp=.014,n=(980,200));c=TOP('b98f6e',.95);s.top(c,ease=.017,sl=1.92,r=(.054,.054,.042),hem=.90,neck='crew',rib=0,open_=vopen(1.0,.2,.028),drape=.7,over=s.skirtf);s.inner(mat('efe9df'),z0=.99);s.bareleg(.36,mat('dedad0'),(.25,),n=(280,60));s.arms(1.86);s.shoes('canvas',mat('8a3f3a'),mat('ece8df'));s.head(glasses='8f8f95');s.hair('lowpony','black');s.messenger(1,mat('d4c3a3',.8),mat('8a6a48'),w=.24,h=.19,d=.07);return s
# ---- lecturers
@person()
def w_m_lecturer():
    s=Fig('w_m_lecturer',1.73,'m',seed=20,share=3,skin='mid',cold='c_m_coat',belly=.012,bulk=1.05,face=dict(age=.8,w=1.02),amp=.96,arms={-1:dict(grip='hook',swing=.45,abd=12)});s.trousers(BOT('30343c',.8),'straight',crease=True);c=TOP('d3dbe4',.8);s.top(c,ease=.010,tuck=True,sl=1.93,r=(.052,.052,.038),neck='polo',rib=0,cuff=.04,trim=shade(c,.93),drape=.8);s.collar(c);s.placket(1.415,1.05,shade(c,.97),mat('f0f0ee',.4),nb=5);s.belt(mat('1e1916',.35),mat('b9bbbd',.3,.8));s.arms(1.9);s.shoes('leather',mat('211a17',.28),mat('141210'));s.head('dark',glasses='2a2a2e');s.hair('side','salt');s.handbag(-1,mat('3a2c22',.45),.39,.28,.08,'case',mat('2a1f18',.4),.09);return s
@person()
def w_f_lecturer():
    s=Fig('w_f_lecturer',1.62,'f',seed=21,share=2.5,skin='mid',cold='c_f_coat2',bulk=1.06,face=dict(age=.6,w=1.02,jaw=.98),amp=.94,arms={-1:dict(abd=13,swing=.6)});s.trousers(BOT('4a4f5c',.8),'straight',hem=.07,crease=True);c=mat('7f3f4c',.8,0,3);s.top(c,ease=.018,sl=1.90,r=(.053,.052,.042),hem=.79,neck='vee',rib=0,open_=vopen(1.13,.40),drape=.55,folds=.6);s.inner(mat('ece7de'),neck='crew',z0=1.08);s.lapels(c,1.13,.40,.045);s.button((0,1.09),.008,mat('3a2026',.4));s.arms(1.85);s.shoes('flat',mat('2b2326',.4),mat('161314'));s.bareleg(.16,None,n=(160,0));s.head('dark',glasses='5a2f38');s.hair('bob','dark',seed=30);s.messenger(-1,mat('2b2326',.45),mat('3b3034',.45),w=.28,h=.22,d=.09,y=.03);return s
# ---- residents
def old_man(n,**k):return Fig(n,1.65,'m',seed=22,skin='old',belly=.022,face=dict(age=1.2,w=1.0,lip=.8,eye=.86),amp=.66,stoop=11,head=6,lean=4,legs='short',width=.050,**k)
@person()
def w_old_man():
    s=old_man('w_old_man',share=2,cold='c_old_man',arms={-1:dict(mode='hold',W=(-.055,.190,.960),grip='relax',f=(1,.05,-.25),n=(0,1,.1),pole=(-1,.5,-.1),ab=18),1:dict(mode='hold',W=(.075,.215,.985),grip='relax',f=(-1,.0,-.25),n=(0,1,.1),pole=(1,.5,-.1),ab=18)});s.trousers(BOT('8a8577'),'straight',hem=.08);c=TOP('cdd3cf',.8);s.top(c,ease=.018,sl=.80,r=(.052,.060,.064),hem=.80,neck='polo',rib=0,slitz=.02);s.collar(c);s.placket(1.415,.84,shade(c,.96),mat('8d8f8c',.5),nb=6);s.patch(np.array([[.045,.078,.110]]*2),np.array([[1.26]*3,[1.17]*3]),shade(c,.93),.0024);s.arms(.6);s.shoes('cloth',mat('1f2023',.9),mat('e8e6df'));s.head('grey');s.hair('bald','white');return s
def old_woman(n,**k):return Fig(n,1.54,'f',seed=23,skin='old',bulk=1.14,belly=.020,face=dict(age=1.0,w=1.06,jaw=1.08,eye=.90),amp=.70,stoop=7,head=3,lean=3,legs='short',width=.044,S=.80,arms={-1:dict(mode='hold',W=(-.235,.235,.890),grip='fist',f=(0,.62,-.80),n=(.95,.0,.1),pole=(-.4,.2,-1),ab=10),1:dict()},**k)
@person()
def w_old_woman():
    s=old_woman('w_old_woman',share=2,cold='c_old_woman');s.arm[-1].q['path']=still(-1);r=Noise(77,(.05,.05,.05),8);tn=lambda P:np.where(r(P)[:,None]>.55,np.array([[1.5,.95,.9]]),np.where(r(P)[:,None]<-.75,np.array([[.62,.72,.95]]),1.))
    s.trousers(BOT('3e3f45'),'straight',hem=.085);c=mat('a77f94',.85);s.top(c,ease=.017,sl=.95,r=(.052,.058,.060),hem=.78,neck='scoop',rib=.010,trim=mat('7c5569'),slitz=.03);s.print_(tn);s.arms(.7);s.shoes('cloth',mat('5a3040',.9),mat('e6e2da'));s.head('grey');s.hair('curly','grey',n=(1050,190));s.trolley(-1,mat('8c3b4a',.8));return s
@person()
def w_old_stick():
    s=Fig('w_old_stick',1.68,'m',seed=24,share=1,skin='old',bulk=.96,face=dict(age=1.4,w=.95,eye=.84,lip=.75),amp=.58,stoop=14,head=4,lean=5,legs='short',width=.052,arms={-1:dict(mode='hold',W=(-.225,-.160,.900),grip='fist',f=(0,-.80,-.55),n=(.35,.55,-.80),pole=(-.4,.8,-.6),ab=12)});s.trousers(BOT('5d6068'),'straight',hem=.085);c=TOP('8b8f86',.9);s.top(c,ease=.020,sl=1.9,r=(.054,.054,.042),hem=.79,neck='polo',rib=0);s.collar(c);s.placket(1.415,.82,shade(c,.94),mat('4a4c48',.5),nb=5)
    for x in(-1,1):s.patch(np.array([[x*.05,x*.09,x*.135]]*2),np.array([[.98]*3,[.86]*3]),shade(c,.92),.004)
    s.arms(1.85);s.shoes('cloth',mat('25262a',.9),mat('d9d6cc'));s.head('grey');s.hair('short','white',hat=True);s.cap(mat('6a6f66',.9));s.stick(-1,mat('5a3a22',.45));return s
# ---- a parent and a child who walk hand in hand: same step length; the child goes .50 m to the parent's left with the same phase and scale, then the hands meet
GAP,HANDZ=.50,.765
def clasp(side):
    def f(ph,s):a=s.arm[side];c=math.cos(2*math.pi*ph);G=D3(GAP/2 if side>0 else -GAP/2,-.055+.075*c,HANDZ+.012*c*c);return G-(a.f0*.082+a.n0*.012)*s.k
    return f
def parent(n,**k):
    s=Fig(n,1.65,'f',seed=25,skin='mid',face=dict(age=.25,w=.98),S=1.02,amp=.80,arms={1:dict(mode='hold',W=(.215,-.05,.865),grip='hold',f=(.20,-.20,-1),n=(1,.15,.2),pole=(.6,.9,-.4),ab=16),-1:dict(abd=10)},**k);s.arm[1].q['path']=clasp(1);return s
def child(n,**k):
    s=Fig(n,1.24,'m',seed=26,kid=1,skin='light',S=1.02,amp=1.0,bulk=.98,face=dict(w=1.02,jaw=.80,chin=.70,nw=.80,nl=.72,eye=1.32,lip=1.0,brow=.5,cheek=1.12),arms={-1:dict(mode='hold',W=(-.255,-.06,1.135),grip='hold',f=(-.30,-.12,.35),n=(-1,.1,-.3),pole=(-.5,.8,-.5),ab=14)},**k);s.arm[-1].q['path']=clasp(-1);return s
@person()
def w_parent():
    s=parent('w_parent',share=2,cold='c_parent');s.trousers(BOT('454b59'),'tapered',hem=.095);c=TOP('c98f7a',.85);s.top(c,ease=.014,sl=.90,r=(.048,.053,.056),hem=.80,neck='scoop',rib=.010);s.arms(.7);s.shoes('sneaker',mat('d9d5cc'),mat('e4e2dc'),mat('b59a7a'));s.head();s.hair('lowpony','dark');s.messenger(-1,mat('6b5a4c',.6),w=.24,h=.18,d=.08);return s
@person()
def w_child():
    s=child('w_child',share=2,cold='c_child');s.trousers(BOT('3d4a63'),'shorts',hem=.52);s.top(TOP('e0c65a'),ease=.014,sl=.66,r=(.048,.054,.060),hem=.80,paint=[(disc(0,1.225,.052),mat('3f7f8c'),.02),(disc(.004,1.232,.026),mat('e8e4d8'),.014)]);s.bareleg(.58,mat('e9e9e6'),(.18,));s.arms(.5);s.shoes('sneaker',mat('4a78a8'),mat('ececea'),mat('d9573a'));s.head();s.hair('boy');s.backpack(mat('3f7fa8',.75),mat('d9573a',.75),w=.27,h=.34,d=.13,z=1.36,kind='school');return s
# ---- students and guests from other countries
@person()
def w_int_m_beard():
    s=Fig('w_int_m_beard',1.85,'m',seed=31,share=2.5,skin='fair',face=dict(w=.95,jaw=1.0,nl=1.22,nw=.98,eye=.98,brow=1.1),amp=1.04);s.trousers(BOT('3c4f6b'),'slim');c=TOP('6f7d5a',.9);s.top(c,ease=.018,sl=1.5,r=(.053,.052,.049),hem=.79,neck='polo',rib=0,open_=vopen(1.0,.10,.050),drape=.95,cuff=.04,trim=shade(c,.85));s.inner(mat('dcdad4'),z0=.83);s.collar(c,gap=34);s.arms(1.4);s.shoes('high',mat('4a3a2e',.7),mat('dcd6c8'));s.head('light',(.05,.13,.20),beard='light');s.hair('back','light');s.backpack(mat('6a4a34',.7),mat('3a2a20'),w=.31,h=.47,d=.17,kind='day',bottle=(mat('8a979c',.3,.5),0));return s
@person()
def w_int_f_afro():
    s=Fig('w_int_f_afro',1.69,'f',seed=32,share=2,skin='dark',face=dict(w=.98,nw=1.18,nl=.90,lip=1.42,eye=1.14,curl=.032),arms={-1:dict(abd=10)});s.trousers(BOT('57759a'),'slim',hem=.09);s.top(TOP('d08a3c'),ease=.009,sl=.60,r=(.046,.050,.052),hem=.84,neck='scoop',rib=.009);s.arms(.42);s.shoes('high',mat('b8443a',.7),mat('ece8df'));s.head(makeup=1);s.hair('curly','black',n=(1700,260));s.messenger(1,mat('3f3a36',.6),w=.26,h=.22,d=.09);return s
@person()
def w_int_m_south():
    s=Fig('w_int_m_south',1.72,'m',seed=33,share=2.5,skin='brown',face=dict(w=.98,nl=1.15,nw=1.05,eye=1.12,brow=1.25,lip=1.1));s.trousers(BOT('23262d'),'tapered',hem=.085);c=TOP('5d2f38',.6);s.top(c,ease=.020,sl=1.95,r=(.058,.057,.040),hem=.86,neck='crew',rib=0,open_=vopen(1.0,.15,.034),cuff=.04,hemband=.045,trim=mat('2b1f22'),drape=.95);s.inner(mat('c9c9c6'),z0=.87);s.arms(1.9);s.shoes('sneaker',mat('2b2d31'),mat('dcdad4'),mat('5d2f38'));s.head('black',beard='black');s.hair('short',seed=41);s.backpack(mat('4a5568',.8),w=.29,h=.42,d=.14,kind='box');return s
@person()
def w_int_m_tall():
    s=Fig('w_int_m_tall',1.90,'m',seed=34,share=2,skin='dark',legs='long',face=dict(w=.97,nw=1.28,nl=.92,lip=1.45,jaw=1.04),amp=1.0,arms={1:dict(mode='hold',W=(.215,-.085,.930),grip='book',f=(-.05,-.35,-1),n=(-1,.0,.0),pole=(.6,.9,-.5),ab=14)});s.trousers(BOT('8b8f84'),'straight',band=.04);s.top(TOP('3f6b6b'),ease=.014,sl=.64,r=(.049,.057,.062),hem=.81);s.arms(.45);s.shoes('sneaker',WH,mat('e2e0da'),mat('3f6b6b'));s.head('black');s.hair('crop','black');s.box(handframe(s,1)(D3(.175,-.135,.905)),s.arm[1].Q@rot(0,14),(.011,.110,.155),mat('7c8288',.35,.6),s.rigid(16),lv=(0,1));return s
@person()
def w_int_f_dress():
    s=Fig('w_int_f_dress',1.73,'f',seed=35,share=1.8,skin='fair',hemlong=1,face=dict(w=.93,nl=1.15,nw=.90,eye=1.12,jaw=.94));c=TOP('6d86a6',.85);s.top(c,ease=.005,tuck=True,sl=.40,r=(.044,.048,.054),neck='vee',rib=0,drape=.2);s.skirt(c,hem=.36,flare=.15,pl=8,amp=.016,n=(1000,200));s.belt(mat('5a3d2a',.5),z=1.02,w=.022,f=lambda P:np.minimum(s.topf(P),s.skirtf(P)));s.bareleg(.45,None,n=(340,70),flag=2);s.arms(.3,flag=1);s.shoes('flat',mat('a87a55',.5),mat('5a4030'));s.head('light',(.06,.14,.10));s.hair('long','light',bangs=False);s.messenger(-1,mat('8a5a38',.5),mat('6a4228',.5),w=.22,h=.18,d=.07);return s
@person()
def w_m_visitor():
    s=Fig('w_m_visitor',1.69,'m',seed=36,share=3,skin='warm',belly=.026,bulk=1.08,face=dict(age=.5,w=1.08,jaw=1.08),amp=.84,arms={1:dict(swing=.6)});s.trousers(BOT('b3a789'),'straight',hem=.08);c=TOP('54677d',.8);s.top(c,ease=.014,sl=.66,r=(.050,.056,.060),hem=.80,neck='polo',rib=0);s.collar(c);s.placket(1.415,1.27,c,nb=3);s.arms(.5,flag=1);s.shoes('runner',mat('8a8d90'),mat('dedede'),mat('54677d'));s.head(glasses='2a2a2e');s.hair('short',hat=True);s.cap(mat('ddd6c2',.9),mat('8a7f68',.9),kind='bucket');s.camera(mat('1b1c1f',.45));return s
# ---- people at work
@person()
def w_courier():
    s=Fig('w_courier',1.72,'m',seed=41,share=1.5,skin='tan',face=dict(w=1.02,cheek=1.08),amp=1.0,arms={q:dict(mode='hold',W=(q*.155,-.245,1.035),grip='book',f=(-q*.12,-1,-.02),n=(-q*.45,.05,1),bob=0,ab=16) for q in(-1,1)});s.trousers(BOT('2a2d33'),'tapered',hem=.085);c=mat('2f6fa0',.8);y=mat('e0a23a',.8);s.top(c,ease=.015,sl=.68,r=(.050,.057,.062),hem=.80,neck='polo',rib=0,paint=[(lambda P:np.maximum(1.335-P[:,2],np.abs(P[:,0])-.17).astype('f4'),y,None)]);s.collar(y);s.placket(1.41,1.27,y,nb=2);s.arms(.5,flag=1);s.shoes('runner',mat('2b2d31'),mat('c9c9c6'));s.head();s.hair('short',hat=True);s.cap(c,y)
    s.carton(D3(0,-.335,1.155),(.38,.27,.25),mat('b98f5f',.9));s.carton(D3(.03,-.325,1.355),(.26,.22,.14),mat('a87f52',.9),8);return s
@person()
def w_cleaner():
    s=Fig('w_cleaner',1.62,'f',seed=42,share=1.2,skin='tan',bulk=1.10,face=dict(age=.8,w=1.05,jaw=1.05),amp=.80,stoop=4,arms={-1:dict(mode='hold',W=(-.225,-.130,.985),grip='fist',f=(.1,-.75,-.45),n=(.95,.1,.0),pole=(-.5,.8,-.6),ab=14),1:dict(grip='hook',swing=.3,abd=13)});s.trousers(BOT('3b4048'),'straight',hem=.085);o,y=mat('e2652a',.75),mat('d3d8d4',.35);s.top(o,ease=.022,sl=1.90,r=(.056,.055,.042),hem=.78,neck='polo',rib=0,paint=[(lambda P:np.maximum(np.abs(P[:,2]-1.12)-.022,np.abs(P[:,0])-.215).astype('f4'),y,.03)]);s.collar(o);s.placket(1.415,.80,shade(o,.85),w=.012);s.arms(1.85,glove=mat('b9b4a8',.9));s.shoes('cloth',mat('2a2c30',.9),mat('d8d4ca'));s.head();s.hair('lowpony','black',hat=True);s.cap(mat('e2652a',.8),kind='sun')
    g=s.arm[-1];p=g.W0+g.f0*.082+g.n0*.022;d=un(D3(.06,-.40,-1));s.pole(-1,p-d*.42,p+d*.645,.0125,mat('b08a55',.6));M=handframe(s,-1);e=p+d*.645;s.lathe(M(e),un(M(e+d)-M(e)),[(0,.016),(.04,.032),(.10,.045),(.26,.070),(.265,.0)],9,[mat('3d6a4a',.6)]*2+[mat('8f9a52',.95)]*2,s.rigid(15),40);q=s.arm[1];G=q.W+q.f*.085+q.n*.018;s.tube([G+[0,.03,.003],G+[0,-.03,.003]],.012,mat('2f3f6a',.5),s.rigid(17),5,lv=(0,));s.tube([G,G-[0,0,.40]],.009,mat('2f3f6a',.5),s.rigid(17),5);s.box(G-D3(0,0,.52),I3,(.012,.12,.12),mat('3a5590',.5),s.rigid(17));q.q['bag']=1;return s
@person()
def w_gardener():
    s=Fig('w_gardener',1.67,'m',seed=43,share=1,skin='tan',face=dict(age=.9,w=1.0,cheek=1.05),amp=.86,stoop=4,arms={-1:dict(mode='hold',W=(-.205,-.215,1.150),grip='fist',f=(.18,-.35,.85),n=(.9,.4,0),pole=(-.6,.5,-1)),1:dict(grip='hook',swing=.35,abd=13)});g=mat('4d6b4a',.9);s.trousers((*g[:5],0),'straight',hem=.10);s.top(g,ease=.020,sl=1.45,r=(.055,.055,.050),hem=.79,neck='polo',rib=0);s.collar(g);s.placket(1.415,.81,shade(g,.85),mat('d0cfc8',.5),nb=5)
    for x in(-1,1):s.patch(np.array([[x*.040,x*.075,x*.110]]*2),np.array([[1.27]*3,[1.17]*3]),shade(g,.88),.0035)
    s.arms(1.3);s.shoes('high',mat('4a5a3f',.7),mat('6a5a45'));s.head();s.hair('short','salt',hat=True);s.cap(mat('cbb283',.95),mat('6a4a30',.9),kind='straw');a=s.arm[-1];p=a.W0+a.f0*.075+a.n0*.022;d=un(D3(-.16,.80,.50));s.pole(-1,p-d*.35,p+d*1.05,.0130,mat('a9824f',.7));M=handframe(s,-1);e=p+d*1.05;v=un(np.cross(d,[1,0,0]));m=mat('6d7276',.45,.6)
    s.box(M(e),a.Q@np.stack([D3(1,0,0),d,-v],1),(.17,.012,.010),m,s.rigid(15))
    for x in np.linspace(-.16,.16,8):s.tube([M(e+D3(x,0,0)),M(e+D3(x,0,0)+v*.085)],.0045,m,s.rigid(15),3,False,lv=(0,))
    b=s.arm[1];G=b.W+b.f*.085+b.n*.018;c=mat('3d4247',.6);s.lathe(G-D3(0,0,.42),(0,0,1),[(0,.095),(.24,.135),(.25,.140),(.235,.128),(.10,.105),(.10,.0)],14,[c,c,c,shade(c,.6),mat('5b4a33',.95)],s.rigid(17));s.tube([G+D3(0,y,z) for y,z in((-.135,-.18),(-.11,-.07),(-.035,.003),(.035,.003),(.11,-.07),(.135,-.18))],.0040,m,s.rigid(17),4,False);b.q['bag']=1;return s
@person()
def w_guard():
    s=Fig('w_guard',1.78,'m',seed=44,share=1.2,skin='warm',bulk=1.05,face=dict(jaw=1.12,chin=1.08),amp=.92);n=mat('232b3c',.85);s.trousers((*n[:5],0),'straight',crease=True);c=mat('8fa3bb',.8);s.top(c,ease=.010,tuck=True,sl=.72,r=(.050,.056,.058),neck='polo',rib=0,drape=.8);s.collar(c);s.placket(1.415,1.05,shade(c,.96),mat('d6d8da',.35,.4),nb=0);t=march(s.topf,np.array([[x,-.34,z] for x,z in((0,1.415),(0,1.36),(0,1.28),(0,1.20),(0,1.10))]),(0,1,0));s.band(t,[.034,.030,.044,.056,.060],.005,mat('1b2230',.7),o=.004)
    for x in(-1,1):s.patch(np.array([[x*.045,x*.077,x*.108]]*2),np.array([[1.275]*3,[1.185]*3]),shade(c,.92),.0030);s.band([(x*.085,.004,1.43),(x*.150,.006,1.42)],.040,.006,n,n=3,o=.002)
    s.patch(np.array([[.060,.077,.094]]*2),np.array([[1.315]*3,[1.300]*3]),mat('c9a548',.3,.8),.004);s.belt(mat('15161a',.35),mat('c9ccd0',.3,.8),w=.038);s.box(D3(-.175,.02,1.0),rot(2,10),(.016,.026,.055),mat('17181b',.5),s.rigid(0));s.tube([(-.175,.03,1.05),(-.175,.03,1.13)],.005,mat('17181b',.5),s.rigid(0),4,lv=(0,));s.arms(.55,flag=1);s.shoes('leather',mat('141416',.22),mat('0e0e10'));s.head();s.hair('crop','black',hat=True);s.cap(n,kind='peak');return s
# ---- graduates
def gown(s,pan):
    r=mat('33286a',.60);s.aw=.06;s.trousers(mat('22242a'),'straight',hem=.08,n=(520,110));s.top(r,ease=.026,sl=1.90,r=(.062,.070,.120),hem=.30,neck='vee',rib=0,flare=.13,drape=1.,meld=False,folds=.35,vf=.026,n=(2100,420),paint=[(lambda P:np.maximum(np.abs(P[:,0])-.085-.05*np.maximum(1.0-P[:,2],0),P[:,1]+.02).astype('f4'),pan,None)]);s.inner(mat('ecebe6'),neck='polo',z0=1.30,n=(120,0));s.collar(mat('ecebe6'),leaf=.030,point=.012,f=lambda P:np.minimum(s.innf(P),s.topf(P)))
    for sg in(-1,1):s.band([(sg*.030,-.16,1.235),(sg*.062,-.13,1.33),(sg*.098,-.05,1.41),(sg*.100,.04,1.40),(sg*.060,.14,1.30),(sg*.012,.16,1.16)],[.045,.055,.060,.062,.070,.070],.006,mat('7a2350',.55),n=9,o=.003);s.band([(sg*.052,-.16,1.225),(sg*.092,-.13,1.32),(sg*.135,-.05,1.395),(sg*.138,.04,1.385),(sg*.098,.14,1.28),(sg*.046,.16,1.12)],.018,.007,mat('efc02e',.5),n=9,o=.003,lv=(0,))
    s.arms(1.55);s.shoes('leather',mat('1a1819',.28),mat('121112'))
@person()
def w_grad_f():
    s=Fig('w_grad_f',1.64,'f',seed=51,share=.5,skin='light',hemlong=1,amp=.86,abd=13);gown(s,mat('8a1f66',.62));s.head();s.hair('long','black',hat=True);s.mortar(mat('74184f',.6));return s
@person()
def w_grad_m():
    s=Fig('w_grad_m',1.77,'m',seed=52,share=.45,hemlong=1,amp=.88,abd=13,arms={1:dict(mode='hold',W=(.150,-.225,1.09),grip='hold',f=(-.75,-.45,.25),n=(-.2,.6,.7))});gown(s,mat('2454a6',.62));s.head(glasses='1d1d20');s.hair('short',hat=True);s.mortar(mat('1c3fa8',.6));s.box(handframe(s,1)(D3(.075,-.289,1.145)),s.arm[1].Q@rot(2,-25)@rot(0,-20),(.110,.010,.150),mat('2f4b4c',.4),s.rigid(16));return s
# ---- joggers
@person('jog')
def j_m_red():
    s=Fig('j_m_red',1.77,'m',seed=61,share=3,skin='tan',jog=1,lean=8,head=2,S=2.10,bulk=.98,arms={q:dict(grip='run') for q in(-1,1)});s.trousers(mat('1d1f24',.7,0,0),'run',hem=.64);s.top(mat('c23a2e',.75,0,3),ease=.010,sl=.16,r=(.047,.0505,.052),hem=.85,neck='scoop',rib=.008,trim=mat('e8e8e6'),drape=.8);s.bareleg(.72,mat('e9e9e6'),(.15,),n=(700,150),flag=2);s.arms(.04,flag=1);s.shoes('runner',mat('d9e04a',.6),mat('f0f0ee'),mat('2b2d31'),mat('2b2d31'));s.head();s.hair('crop');return s
@person('jog')
def j_f_pony():
    s=Fig('j_f_pony',1.65,'f',seed=62,share=3,skin='mid',jog=1,lean=7,head=1,S=1.90,arms={q:dict(grip='run') for q in(-1,1)});s.trousers(mat('262a38',.7,0,4),'tights',hem=.20);s.top(mat('5fa7b0',.75,0,3),ease=.011,sl=.46,r=(.046,.050,.056),hem=.82,neck='crew',rib=.008,drape=.6);s.bareleg(.212,mat('e9e9e6'),(.13,),n=(220,50),flag=2);s.arms(.35,flag=1);s.shoes('runner',mat('e06a7a',.6),mat('f0f0ee'),mat('f2d0c8'),mat('e8e8e6'));s.head(buds=True);s.hair('pony','black',bangs=False);return s
@person('jog')
def j_m_senior():
    s=Fig('j_m_senior',1.70,'m',seed=63,share=2,skin='old',jog=1,lean=6,head=2,S=1.74,belly=.010,face=dict(age=1.),arms={q:dict(grip='run') for q in(-1,1)});s.trousers(mat('2f3540',.8,0,4),'tapered',hem=.09,cuff=.03);c=mat('d2d6d8',.75,0,3);s.top(c,ease=.012,sl=1.95,r=(.050,.049,.036),hem=.80,neck='tight',rib=.010,trim=mat('3f6a94'),cuff=.02);s.placket(1.44,1.27,mat('3f6a94',.5),w=.012);s.arms(1.9);s.shoes('runner',mat('4b6f9c'),mat('ececea'),mat('dfe3e6'));s.head('grey');s.hair('short','salt',hat=True);s.cap(mat('e8e8e4',.8),mat('3f6a94',.8));return s
@person('jog')
def j_f_bob():
    s=Fig('j_f_bob',1.60,'f',seed=64,share=2,skin='light',jog=1,lean=7,S=1.82,face=dict(w=1.02),arms={q:dict(grip='run') for q in(-1,1)});s.trousers(mat('8d8fa8',.75,0,4),'run',hem=.68);s.top(mat('ebe9e4',.8,0,3),ease=.013,sl=.6,r=(.046,.052,.056),hem=.80,neck='crew',trim=mat('d77f5a'));s.bareleg(.76,mat('30343c'),(.17,),n=(700,150),flag=2);s.arms(.45,flag=1);s.shoes('runner',mat('8d8fc8',.6),mat('f0f0ee'),mat('d77f5a'));s.head();s.hair('pony','dark',seed=71,bangs=True);return s
@person('jog')
def j_int_m():
    s=Fig('j_int_m',1.83,'m',seed=65,share=1.6,skin='dark',jog=1,lean=9,head=3,S=2.24,legs='long',face=dict(nw=1.25,lip=1.4,w=.96),arms={q:dict(grip='run') for q in(-1,1)});s.trousers(mat('39424e',.7,0,4),'run',hem=.60);s.top(mat('e07b3a',.75,0,3),ease=.013,sl=.6,r=(.048,.053,.056),hem=.86,neck='crew',rib=.009,trim=mat('30343c'));s.bareleg(.68,mat('24262a'),(.20,),n=(680,150),flag=2);s.arms(.42,flag=1);s.shoes('runner',mat('e9e9e6'),mat('38c1d6'),mat('39424e'),mat('e07b3a'));s.head(buds=True);s.hair('crop','black');return s
@person('jog')
def j_int_f():
    s=Fig('j_int_f',1.72,'f',seed=66,share=1.4,skin='fair',jog=1,lean=8,S=1.98,face=dict(w=.94,nl=1.12),arms={q:dict(grip='run') for q in(-1,1)});s.trousers(mat('1f2126',.7,0,4),'tights',hem=.15);s.top(mat('6a5a9a',.7,0,3),ease=.009,sl=1.95,r=(.047,.045,.034),hem=.80,neck='tight',rib=.010,drape=.6);s.placket(1.44,1.26,mat('3c3458',.5),w=.012);s.bareleg(.163,mat('e9e9e6'),(.12,),n=(180,40),flag=2);s.arms(1.9);s.shoes('runner',mat('f0f0ee'),mat('e8d8f0'),mat('6a5a9a'));s.head('light',(.06,.14,.18));s.hair('pony','blond',bangs=False);return s
# ---- winter: the same people warmly dressed
def puffer(s,c,hem=.80,ease=.034,h=.080,am=.011,**k):
    s.top(c,ease=ease,sl=1.95,r=(.065,.062,.043) if s.m else (.062,.058,.041),hem=hem,neck='tight',rib=0,quilt=(hem,h,am),meld=False,drape=.85,folds=.6,vox=.0060,n=k.pop('n',(1900,360)),**k)
def ring(s,c,r=.024,z=1.455,R=.078,n=(300,64)):
    """soft standing collar"""
    f=lambda P:(lambda q,an:np.sqrt((np.sqrt(q[:,0]**2+q[:,1]**2)-R-.10*q[:,2])**2+(q[:,2]*.62)**2)-r+.004*np.exp(-(q[:,0]/.006)**2)*(q[:,1]<0)-.0016*fold(an*13))(P-A(0,.014,z+.0),np.arctan2(P[:,0],-P[:,1]));g=lambda P:f(np.stack([P[:,0],P[:,1],P[:,2]-.34*(P[:,1]-.014)],1));s.sdf(g,A(-.16,-.16,1.34),A(.16,.18,1.56),.0050,n,c,s.rigid(1))
GL,BO=mat('26272c',.9),mat('3a2c22',.6)
@person()
def c_m_puffer():
    s=Fig('c_m_puffer',1.76,'m',seed=1,share=0,amp=1.05,abd=13);s.trousers(BOT('2f3f5c'),'straight',cuff=.028);c=mat('232a38',.5,0,3);puffer(s,c);s.placket(1.44,.81,mat('b9bcc0',.3,.7),w=.010);ring(s,c);s.arms(1.85);s.shoes('high',mat('5a4632',.7),mat('d8cfbb'));s.head(glasses='1a1a1c');s.hair('side');s.backpack(mat('24272d',.8),mat('3a3f48'));return s
@person()
def c_m_parka():
    s=Fig('c_m_parka',1.80,'m',seed=3,share=0,skin='tan',face=dict(jaw=1.06,cheek=1.05),amp=1.02,abd=12);s.trousers(BOT('33363c'),'tapered',hem=.095);c=mat('4c5442',.8,0,3);s.top(c,ease=.034,sl=1.95,vf=.010,r=(.064,.062,.047),hem=.56,neck='tight',rib=0,flare=.03,drape=.95,meld=False,cuff=.05,trim=shade(c,.75),n=(1800,350),folds=1.2);s.placket(1.43,.58,shade(c,.82),w=.050,o=.002,nb=6,bt=mat('8f8a78',.4,.5));s.hood(c,o=.006)
    for x in(-1,1):s.patch(np.array([[x*.055,x*.10,x*.150]]*2),np.array([[.92]*3,[.78]*3]),shade(c,.88),.0055)
    s.arms(1.85,glove=GL);s.shoes('high',mat('2f2b28',.7),mat('6a5a48'));s.head();s.hair('crop',hat=True);s.cap(mat('3b3f47',.95),kind='beanie');return s
@person()
def c_m_coat():
    s=Fig('c_m_coat',1.73,'m',seed=20,share=0,skin='mid',belly=.012,bulk=1.05,face=dict(age=.8,w=1.02),amp=.96,abd=10,hemlong=0,arms={-1:dict(grip='hook',swing=.45,abd=14)});s.trousers(BOT('30343c',.8),'straight',crease=True);c=mat('3d3a3c',.92,0,3);s.top(c,ease=.026,sl=1.94,vf=.010,folds=.55,r=(.058,.056,.046),hem=.52,neck='vee',rib=0,flare=.05,open_=vopen(1.14,.36),drape=.85,meld=False,n=(1750,340));s.inner(mat('6a7078',.9),neck='crew',z0=1.10,n=(160,40));s.lapels(c,1.14,.36,.062);s.collar(c,gap=40,leaf=.050,point=.0)
    for z in(1.09,.97,.85):s.button((.018,z),.011,mat('1d1b1c',.4))
    s.scarf(mat('7d2f35',.95),mat('b98a5a',.95),side=-1,tail=.26);s.arms(1.88,glove=GL);s.shoes('leather',mat('211a17',.28),mat('141210'));s.head('dark',glasses='2a2a2e');s.hair('side','salt');s.handbag(-1,mat('3a2c22',.45),.39,.28,.08,'case',mat('2a1f18',.4),.09);return s
@person()
def c_f_coat():
    s=Fig('c_f_coat',1.63,'f',seed=2,skin='light',share=0,abd=11,arms={-1:dict(mode='hold',W=(-.125,-.165,1.245),grip='fist',f=(.25,-.30,1.),n=(.6,.7,0),pole=(-.6,.5,-1))});s.trousers(BOT('2a2c33'),'tights',hem=.185,ease=.002,folds=2.);c=mat('b48a5e',.92,0,3);s.top(c,ease=.024,sl=1.94,vf=.010,folds=.55,r=(.055,.053,.044),hem=.50,neck='vee',rib=0,flare=.08,open_=vopen(1.14,.36),drape=.6,meld=False,n=(1750,340));s.inner(mat('e6e0d6',.95),neck='tight',z0=1.10,n=(160,40));s.lapels(c,1.14,.36,.058);s.collar(c,gap=40,leaf=.046,point=.0);s.belt(shade(c,.85)[:5]+(0,),z=1.035,w=.040);s.scarf(mat('d9d2c6',.95),tail=.24);s.arms(1.88,glove=mat('5a3a2a',.6));s.shoes('boot',BO,mat('221a15'));s.head();s.hair('bob','dark',bangs=False);s.tote(-1,mat('3f3a38',.7),mat('6a625c',.6));return s
@person()
def c_f_puffer():
    s=Fig('c_f_puffer',1.66,'f',seed=11,share=0,face=dict(w=.97),amp=1.0,abd=13);s.trousers(BOT('5f7a98'),'wide',hem=.058,cuff=.02);c=TOP('d9d6cf',.5);puffer(s,c,.84);s.placket(1.44,.85,mat('b9bcc0',.3,.7),w=.010);s.scarf(mat('a8505a',.95),tail=.28);s.arms(1.85,glove=mat('a8505a',.95));s.shoes('high',mat('d8d2c8',.7),mat('e8e4da'));s.head();s.hair('bob','black',hat=True);s.cap(mat('a8505a',.95),kind='beanie');s.backpack(mat('b9a58c',.85),mat('6e5a46'),w=.27,h=.36,d=.13,kind='school');return s
@person()
def c_f_long():
    s=Fig('c_f_long',1.64,'f',seed=14,share=0,skin='light',amp=.9,hemlong=1,abd=14);s.trousers(BOT('2c2f36'),'tights',hem=.185,ease=.002,folds=2.);c=mat('6f7f78',.5,0,3);puffer(s,c,.40,.032,.088,.010,flare=.03,n=(2300,420));s.placket(1.44,.42,mat('b9bcc0',.3,.7),w=.010);s.hood(shade(c,.92)[:5]+(3,),o=.008);s.arms(1.85,glove=GL);s.shoes('boot',mat('4a4c50',.7),mat('26272a'));s.head();s.hair('bob','black');return s
@person()
def c_f_coat2():
    s=Fig('c_f_coat2',1.62,'f',seed=21,share=0,skin='mid',bulk=1.06,face=dict(age=.6,w=1.02,jaw=.98),amp=.94,hemlong=1,abd=11,arms={-1:dict(abd=15,swing=.6)});s.trousers(BOT('2b2d34'),'tights',hem=.185,ease=.002,folds=2.);c=mat('4a2f38',.92,0,3);s.top(c,ease=.028,sl=1.94,vf=.012,folds=.55,r=(.057,.055,.046),hem=.44,neck='tight',rib=0,flare=.07,drape=.7,meld=False,n=(1800,350));s.collar(c,gap=22,leaf=.055,point=.02)
    for z in(1.33,1.21,1.09,.97,.85):s.button((.0,z),.011,mat('241a1d',.35))
    s.scarf(mat('8a8f98',.95),tail=.22);s.arms(1.88,glove=GL);s.shoes('boot',mat('241f20',.4),mat('161314'));s.head('dark',glasses='5a2f38');s.hair('bob','dark',seed=30);s.messenger(-1,mat('2b2326',.45),mat('3b3034',.45),w=.28,h=.22,d=.09,y=.03);return s
@person()
def c_int_tall():
    s=Fig('c_int_tall',1.90,'m',seed=34,share=0,skin='dark',legs='long',face=dict(w=.97,nw=1.28,nl=.92,lip=1.45,jaw=1.04),amp=1.0,abd=13);s.trousers(BOT('4a4b48'),'straight',band=.04);c=mat('2f5a5a',.6,0,3);puffer(s,c);s.placket(1.44,.81,mat('b9bcc0',.3,.7),w=.010);ring(s,c);s.arms(1.85,glove=GL);s.shoes('high',mat('3a3431',.7),mat('6f665a'));s.head('black');s.hair('crop','black',hat=True);s.cap(mat('3d4046',.95),kind='beanie');return s
@person()
def c_int_afro():
    s=Fig('c_int_afro',1.69,'f',seed=32,share=0,skin='dark',face=dict(w=.98,nw=1.18,nl=.90,lip=1.42,eye=1.14,curl=.032),abd=13);s.trousers(BOT('57759a'),'slim',hem=.09);c=mat('b5762f',.6,0,3);puffer(s,c,.84);s.placket(1.44,.85,mat('b9bcc0',.3,.7),w=.010);s.scarf(mat('3f6b66',.95),tail=.26);s.arms(1.85,glove=mat('3f6b66',.95));s.shoes('high',mat('5a3a2a',.6),mat('cfc6b4'));s.head(makeup=1);s.hair('curly','black',n=(1700,260));return s
@person()
def c_old_man():
    s=old_man('c_old_man',share=0,abd=13,swing=.7);s.trousers(BOT('3a3c42'),'straight',hem=.08);c=mat('343d4c',.7,0,3);puffer(s,c,.74,.034,.115,.008);s.placket(1.44,.75,shade(c,.7),w=.012);ring(s,c);s.arms(1.85,glove=GL);s.shoes('high',mat('26262a',.8),mat('4a4540'));s.head('grey');s.hair('short','white',hat=True);s.cap(mat('4a4d50',.95),kind='beanie');return s
@person()
def c_old_woman():
    s=old_woman('c_old_woman',share=0,abd=13);s.arm[-1].q['path']=still(-1);s.trousers(BOT('2f3036'),'straight',hem=.085);c=mat('7a3340',.6,0,3);puffer(s,c,.72,.034,.095,.009);s.placket(1.44,.73,shade(c,.7),w=.012);s.scarf(mat('b9a58c',.95),tail=.18);s.arms(1.85,glove=GL);s.shoes('high',mat('2b282a',.8),mat('5a5048'));s.head('grey');s.hair('curly','grey',n=(900,180));s.trolley(-1,mat('3b5a7a',.8));return s
@person()
def c_parent():
    s=parent('c_parent',share=0,hemlong=1);s.trousers(BOT('30333b'),'tights',hem=.185,ease=.002,folds=2.);c=mat('a8a093',.55,0,3);puffer(s,c,.52,.032,.085,.010,flare=.03,n=(2100,400));s.placket(1.44,.54,mat('8a8478',.4,.4),w=.012);ring(s,c);s.arms(1.85,glove=GL);s.shoes('boot',mat('5a4636',.7),mat('2a221c'));s.head();s.hair('lowpony','dark',hat=True);s.cap(mat('5b6470',.95),kind='beanie');return s
@person()
def c_child():
    s=child('c_child',share=0,abd=17);s.trousers(BOT('2f3a4e'),'straight',hem=.095);c=mat('c8432f',.5);puffer(s,c,.80,.036,.095,.011);s.placket(1.44,.81,mat('e8e4d8',.4),w=.012);s.scarf(mat('3f7f8c',.95),tail=.20,side=-1);s.arms(1.85,glove=mat('2f3a4e',.9));s.shoes('high',mat('4a5a78',.8),mat('dedad0'));s.head();s.hair('boy',hat=True);s.cap(mat('3f7f8c',.95),mat('e0c65a',.95),kind='beanie');s.backpack(mat('3f7fa8',.75),mat('d9573a',.75),w=.27,h=.34,d=.13,z=1.36,kind='school');return s
def main():
    av=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['pack']
    if av[0]=='build':
        
        for n in av[1:] or ORDER:
            try:save(FIG[n][0](),FIG[n][1])
            except Exception as e:
                import traceback;print('FAILED',n,repr(e)[:300]);print('   '.join(traceback.format_exc().splitlines()[-7:])[-500:],flush=True)
    elif av[0]=='pack':pack()
    elif av[0]=='test':test(av[1:])
if __name__=='__main__':main()
