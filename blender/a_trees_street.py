"""Street and lawn broadleaves, one model per species: 国槐 sophora, 杜仲 eucommia, 刺槐 robinia, 白蜡 ash, 栾树 goldenrain, 蒙古栎 oak.
ASSETS['<kind>_<n>'](lod) -> one object, trunk base at the origin. lod 2: modelled leaves; lod 1: <=7k triangles, lod 0: <=500, both with cards (material card_<kind>, tex/leaf_<kind>.png).
Every kind has its own bark texture tex/bark_<kind>_*, its own way of branching (SP) and its own leaf (LF). The skeleton is the same at every lod, so the levels swap without a jump."""
import bpy,math,os,fcntl
import numpy as np
import kit
import plants as P
from kit import PLAIN,SIZE,TEX
from plants import unit,rnd_unit,grow,sample,tubes,along,Fbm,tint,patchy,frame,Z
PLACE=(0,0,0);VER=1
# ------------------------------------------------------------------ mesh with real polygons (a leaf blade is one or two faces, not a fan of triangles)
class M(P.Mesh):
    quad=False
    def add(s,v,f,mat,col=None,uv=None,smooth=False,nrm=None):
        if len(f)==0:return
        if mat not in s.mats:s.mats.append(mat)
        if s.quad and not isinstance(f,list):f=np.asarray(f).reshape(-1,6)[:,[0,1,2,5]]  # tubes() writes triangle pairs: one quad each
        n=len(v);s.v.append(np.asarray(v,np.float32));s.c.append(np.ones((n,3),np.float32) if col is None else np.asarray(col,np.float32));s.uv.append(np.zeros((n,2),np.float32) if uv is None else np.asarray(uv,np.float32));s.nr.append(np.zeros((n,3),np.float32) if nrm is None else np.asarray(nrm,np.float32))
        for q in (f if isinstance(f,list) else [f]):s.f.append(np.asarray(q,np.int32)+s.n);s.m.append(np.full(len(q),s.mats.index(mat),np.int32));s.sm.append(np.full(len(q),smooth))
        s.n+=n
    def tris(s):return sum(len(f)*(f.shape[1]-2) for f in s.f)
    def faces(s):return sum(len(f) for f in s.f)
    def build(s,normals=False):
        v=np.concatenate(s.v);lt=np.concatenate([np.full(len(f),f.shape[1],np.int32) for f in s.f]);L=np.concatenate([f.ravel() for f in s.f]);me=bpy.data.meshes.new(s.name)
        me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(len(L));me.loops.foreach_set('vertex_index',L);me.polygons.add(len(lt));me.polygons.foreach_set('loop_start',(np.cumsum(lt)-lt).astype(np.int32));me.polygons.foreach_set('loop_total',lt)
        me.polygons.foreach_set('material_index',np.concatenate(s.m));me.polygons.foreach_set('use_smooth',np.concatenate(s.sm))
        for n in s.mats:me.materials.append(get_mat(n))
        u=me.uv_layers.new(name='UVMap');u.data.foreach_set('uv',np.concatenate(s.uv)[L].ravel())
        a=me.color_attributes.new('Col','BYTE_COLOR','POINT');c=np.concatenate(s.c);a.data.foreach_set('color',np.concatenate([np.clip(c,0,1),np.ones((len(c),1),np.float32)],1).ravel());me.update()
        if normals:
            n=np.concatenate(s.nr);z=np.linalg.norm(n,axis=1)<1e-6;b=np.empty(len(v)*3,np.float32);me.vertex_normals.foreach_get('vector',b);n[z]=b.reshape(-1,3)[z];me.normals_split_custom_set_from_vertices(n.tolist())
        o=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(o);return o
def get_mat(n):
    if n.startswith('bark_'):bark(n[5:])
    if n.startswith('card_') and not fresh(TEX+f'leaf_{n[5:]}.png'):card_texture(n[5:])
    return card_mat(n) if n.startswith('card_') and n not in kit._m else P.get_mat(n)
def card_mat(n):
    """foliage cards that take light from both sides, so a card turned away from the sun does not go black between its neighbours (the page keeps the crown normals and draws both sides)"""
    m=P.card_mat(n[5:]);nt=m.node_tree;b=nt.nodes['Principled BSDF'];out=nt.nodes['Material Output'];N=nt.nodes.new;L=nt.links.new;src=b.inputs['Base Color'].links[0].from_socket;al=b.inputs['Alpha'].links[0].from_socket;nt.links.remove(b.inputs['Alpha'].links[0])
    tr=N('ShaderNodeBsdfTranslucent');sc=N('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(1.12,1.12,.72);L(src,sc.inputs[0]);L(sc.outputs[0],tr.inputs[0]);mx=N('ShaderNodeMixShader');mx.inputs[0].default_value=.5;L(b.outputs[0],mx.inputs[1]);L(tr.outputs[0],mx.inputs[2])
    tp=N('ShaderNodeBsdfTransparent');ma=N('ShaderNodeMixShader');L(al,ma.inputs[0]);L(tp.outputs[0],ma.inputs[1]);L(mx.outputs[0],ma.inputs[2]);L(ma.outputs[0],out.inputs[0]);return m
def fresh(p):return os.path.exists(p) and not os.environ.get('REMAKE')
# ------------------------------------------------------------------ bark
# n: ridges across .8 m; l: length of a mesh (m); cross: how much the ridges weave; fur: share of furrow; plate: cross cracks; rough: flaky relief; rel: depth; colours of furrow / ridge / worn top (sRGB)
BARK=dict(
 sophora=dict(n=25,l=.13,cross=.85,fur=.27,plate=.65,ph=.035,rough=.30,rel=15.,lo=(.085,.075,.066),hi=(.315,.285,.25),top=(.43,.40,.355),lich=.10),
 eucommia=dict(n=44,l=.050,cross=.8,fur=.20,plate=.75,ph=.022,rough=.42,rel=9.,lo=(.21,.19,.165),hi=(.47,.45,.41),top=(.60,.585,.545),lich=.22),
 robinia=dict(n=13,l=.20,cross=1.15,fur=.33,plate=.50,ph=.05,rough=.22,rel=26.,lo=(.095,.078,.062),hi=(.37,.325,.265),top=(.52,.465,.385),lich=.12),
 ash=dict(n=30,l=.10,cross=.95,fur=.28,plate=.55,ph=.03,rough=.30,rel=13.,lo=(.165,.15,.13),hi=(.42,.39,.34),top=(.54,.515,.46),lich=.14),
 goldenrain=dict(n=17,l=.24,cross=.55,fur=.10,plate=.35,ph=.07,rough=.26,rel=10.,lo=(.20,.15,.12),hi=(.40,.365,.32),top=(.50,.46,.405),lich=.22),
 oak=dict(n=20,l=.12,cross=.75,fur=.27,plate=.9,ph=.045,rough=.32,rel=18.,lo=(.085,.08,.075),hi=(.29,.275,.255),top=(.41,.395,.37),lich=.12))
for _k in BARK:SIZE['bark_'+_k]=.8
def _blur(a,s):
    f=np.fft.fftfreq(len(a));w=np.exp(-2*(math.pi*s)**2*(f[None]**2+f[:,None]**2));return np.fft.ifft2(np.fft.fft2(a)*w).real
def bark(kind,n=1024):
    """two families of vertical ridges lean against each other and cross, which leaves the long lozenge-shaped furrows of real bark; cracks across the ridges break them into plates"""
    if fresh(TEX+f'bark_{kind}_r.jpg'):return
    b=BARK[kind];rng=np.random.default_rng(sum(map(ord,kind)));N=P._blur_noise;px=n/.8;w=n/b['n'];sv=b['l']*px*.42;u=np.arange(n)[None]/w*np.ones((n,1));tri=lambda f:1-np.abs(2*(f%1)-1)
    big=N(n,n*.10,n*.22,rng)*.55;a=N(n,w*2.3,sv,rng)*b['cross']*.40;c_=N(n,w*2.3,sv,rng)*b['cross']*.40;j=.10*N(n,w*.16,w*.35,rng)+.05*N(n,w*.07,w*.12,rng);r1=tri(u+big+a+j);r2=tri(u+big+.5-a*.8+c_*.6+j)
    amp=np.clip(1+.30*N(n,w*1.4,sv*1.1,rng),.35,1.6);h=np.clip((np.maximum(r1*amp,r2*.96*(2-amp)*.9)-b['fur'])/(1-b['fur']),0,1.2)**.58
    ch=b['ph']*px*.45;cr=np.abs(N(n,w*.34,ch*.55,rng)+.5*N(n,w*.12,ch*.2,rng));pl=1-np.clip(cr/.22,0,1);cr2=1-np.clip(np.abs(N(n,w*.2,sv*.3,rng))/.13,0,1)
    rough=.42*N(n,7,11,rng)+.32*N(n,3.2,4.6,rng)+.26*N(n,1.3,1.9,rng);H=h*(1-b['plate']*.55*pl-.25*cr2)+rough*b['rough']*.42*(.35+.65*np.clip(h,0,1))
    g=b['rel']/2.;dx=(np.roll(H,-1,1)-np.roll(H,1,1))*g;dy=(np.roll(H,1,0)-np.roll(H,-1,0))*g;nr=np.stack([-dx,-dy,np.ones_like(H)],-1);nr/=np.linalg.norm(nr,axis=-1,keepdims=True)
    ao=np.clip(.62+(H-_blur(H,w*.34))*.95,0,1);t=np.clip(.25*np.clip(H,0,1)+.95*ao-.18,0,1)[...,None];c=np.array(b['lo'])*(1-t)+np.array(b['hi'])*t;q=np.clip((H-.80)*1.5+.2*(ao-.6),0,1)[...,None];c=c*(1-q)+np.array(b['top'])*q
    c=c*(1+.05*N(n,1.2,2.2,rng)+.07*N(n,60,100,rng))[...,None];m=np.clip(N(n,22,30,rng)*.7+N(n,4,5,rng)*.5-.9,0,1)[...,None]*b['lich']*2*t;c=c*(1-m)+np.array([.50,.52,.45])*m
    P._save(TEX+f'bark_{kind}_c.jpg',c);P._save(TEX+f'bark_{kind}_n.png',nr*.5+.5);P._save(TEX+f'bark_{kind}_r.jpg',np.repeat((.96-.10*t),3,-1))
for _k,_c in dict(sophora=(.030,.026,.021),eucommia=(.072,.062,.050),robinia=(.052,.042,.032),ash=(.085,.080,.066),goldenrain=(.070,.053,.040),oak=(.050,.045,.040)).items():PLAIN['twig_'+_k]=(_c,.85,0)
PLAIN['tree_cut']=((.135,.105,.075),.85,0)
# ------------------------------------------------------------------ leaves
P.LEAF.update(leaf_sophora=((.082,.150,.024),.45,.45),leaf_eucommia=((.058,.132,.032),.36,.34),leaf_robinia=((.088,.158,.040),.50,.45),leaf_ash=P.LEAF['leaf_ash'],leaf_ashtree=((.068,.138,.030),.38,.40),
  leaf_goldenrain=((.076,.152,.036),.48,.42),leaf_goldenflower=((.68,.60,.016),.6,.35),leaf_oak=((.072,.145,.028),.40,.34))
for _k in('leaf_sophora','leaf_eucommia','leaf_robinia','leaf_ashtree','leaf_goldenrain','leaf_goldenflower','leaf_oak'):PLAIN[_k]=(P.LEAF[_k][0],P.LEAF[_k][1],0)
def half(pts):
    """leaf blade from its right edge (along, across): two faces folded along the midrib"""
    k=len(pts);a=[[0,0,0]]+[[x,y,abs(y)*.28] for x,y in pts]+[[1,0,0]]+[[x,-y,abs(y)*.28] for x,y in pts];return np.array(a,float),[np.array([list(range(0,k+2))]),np.array([[0,k+1]+list(range(2*k+1,k+1,-1))])]
def flat(pts):
    k=len(pts);a=[[0,0,0]]+[[x,y,abs(y)*.2] for x,y in pts]+[[1,0,0]]+[[x,-y,abs(y)*.2] for x,y in pts[::-1]];return np.array(a,float),[np.array([list(range(2*k+2))])]
KITE=(P.KITE[0],[np.array([[0,1,2,3]])]);QUAD=(np.array([[0,0,0],[.40,.52,.10],[1,0,0],[.52,-.52,.10]]),[np.array([[0,1,2,3]])])
T=dict(oval=half([(.24,.44),(.64,.42)]),ovalf=flat([(.24,.44),(.66,.40)]),            # sophora: egg-shaped, pointed
  blunt=half([(.16,.38),(.50,.52),(.88,.36)]),bluntf=flat([(.30,.52),(.85,.42)]),       # robinia: rounded at both ends
  lance=half([(.22,.46),(.55,.40),(.82,.16)]),lancef=flat([(.26,.46),(.68,.32)]),        # ash: long pointed
  cut=half([(.10,.34),(.20,.30),(.30,.50),(.38,.33),(.50,.43),(.57,.24),(.70,.29),(.78,.11)]),cutf=flat([(.24,.46),(.40,.32),(.56,.40),(.72,.17)]),  # goldenrain: incised
  euc=half([(.07,.20),(.25,.47),(.52,.46),(.76,.22),(.88,.055)]),eucf=flat([(.26,.47),(.60,.40),(.84,.08)]), # eucommia: broad, long drip tip
  oakl=half([(.12,.13),(.25,.22),(.33,.16),(.43,.36),(.52,.26),(.62,.50),(.71,.38),(.82,.47),(.90,.24)]),oakf=flat([(.16,.12),(.42,.35),(.50,.25),(.68,.50),(.88,.34)]))
def put(ms,o,d,up,L,W,t,mat,col,droop=.15,fold=1.):
    n=len(o)
    if n==0:return
    d,s,u=frame(d,up);V,F=T.get(t) if isinstance(t,str) else t;L=np.broadcast_to(L,(n,))[:,None];W=np.broadcast_to(W,(n,))[:,None];fo=np.broadcast_to(fold,(n,))[:,None];dr=np.broadcast_to(droop,(n,))[:,None];k=len(V)
    v=o[:,None]+d[:,None]*(V[None,:,0]*L)[...,None]+s[:,None]*(V[None,:,1]*W)[...,None]+u[:,None]*(V[None,:,2]*W*fo-dr*L*V[None,:,0]**2)[...,None];q=np.arange(n)[:,None,None]*k
    ms.add(v.reshape(-1,3),[(f[None]+q).reshape(-1,f.shape[1]) for f in F],mat,np.repeat(col,k,0),np.tile(V[:,:2]+[0,.5],(n,1)))
def pinnate(ms,o,d,up,L,rng,mat,col,near,pairs,ll,lw,tn,tf,ang=64,opp=True,droop=(.15,.5),a0=.26,stalk=True):
    """pinnate leaves: near ones with folded leaflets, the rest with one face per leaflet. ll, lw: leaflet length and width in m"""
    n=len(o)
    if n==0:return
    d,s,u=frame(d,up);K=2*pairs+1;L=np.broadcast_to(L,(n,));b=np.linspace(a0,.90,pairs);a=np.stack([b,b+(0 if opp else (b[1]-b[0])*.5)],1).ravel();a=np.append(np.minimum(a,.95),.99);sg=np.append(np.tile([1,-1],pairs),0)
    dr=rng.uniform(*droop,n)[:,None]*L[:,None];x=a[None]*L[:,None];pos=o[:,None]+d[:,None]*x[...,None]-u[:,None]*(dr*a**2)[...,None];td=unit(d[:,None]-u[:,None]*(2*dr*a/L[:,None])[...,None]);tu=np.cross(np.broadcast_to(s[:,None],td.shape),td)
    an=np.radians(ang+rng.normal(0,9,(n,K)))*sg;ld=td*np.cos(an)[...,None]+s[:,None]*np.sin(an)[...,None]-tu*(np.abs(sg)*rng.normal(.18,.18,(n,K)))[...,None];lu=tu+s[:,None]*rng.normal(0,.26,(n,K))[...,None]+td*rng.normal(0,.20,(n,K))[...,None]
    sz=np.append(np.repeat(np.interp(np.linspace(0,1,pairs),[0,.35,1],[.72,1.,.92]),2),1.08)*rng.uniform(.84,1.16,(n,K))*(L/L.mean())[:,None]**.6;keep=rng.random((n,K))>.04;c=np.repeat(col[:,None],K,1)*np.exp(rng.standard_normal((n,K,1))*.09)
    for k,t in((near==2,tn),(near==1,tf),(near==0,QUAD)):
        q=keep&k[:,None]
        z=1.24 if t is QUAD else 1.
        if q.any():put(ms,pos[q],ld[q],lu[q],sz[q]*ll*z,sz[q]*lw*z*rng.uniform(.88,1.1,q.sum()),t,mat,c[q],.14,rng.uniform(.3,2.,q.sum()))
    if stalk:
        i=np.where(near==2)[0];Q=np.stack([o[i]+d[i]*(L[i]*t)[:,None]-u[i]*(dr[i,0]*t*t)[:,None] for t in(0,.5,1.)],1);ms.quad=True;tubes(ms,Q,np.array([.0014,.0010,.0006])*np.ones((len(i),1)),3,mat,np.repeat(col[i]*[1.15,1.05,.9],3*4,0),uvsize=1);ms.quad=False
# ------------------------------------------------------------------ skeletons
def base(k):return 'sophora' if k.startswith('sophora') else k
def rot(v,ax,a):
    ax=unit(ax);return v*math.cos(a)+np.cross(ax,v)*math.sin(a)+ax*np.dot(ax,v)*(1-math.cos(a))
class Tree:
    """trunk, forked limbs that kink where a side limb leaves them, then a colonised crown gathered in clouds round the limb ends"""
    D=.22
    def limb(s,n0,d,L,lv,kink,side,r):
        sk,rng,D=s.sk,s.rng,s.D;p=sk.p[n0].copy();cur=n0;d=unit(np.asarray(d,float));w=rng.normal(0,1,3);left=L;nxt=rng.uniform(.35,.8)*s.sp['bend']*(1.4 if lv==0 else 1);sg=rng.choice([-1,1]);h0=unit(d*[1,1,0]+1e-6);first=len(sk.p)
        while left>0:
            t=1-left/L;w=.8*w+.6*rng.normal(0,1,3);d=unit(d+w*.045+Z*(s.sp['rise'](t,lv))*D/L*2+h0*.02)
            if d[2]>.97:d=unit(d+h0*.2)
            if p[2]<s.sp['zlow']+.5 and d[2]<.12 and p[2]>s.zf-.3:d=unit(d*[1,1,0]+Z*.22)
            p=p+d*D;sk.p.append(p.copy());sk.par.append(cur);cur=len(sk.p)-1;left-=D;nxt-=D
            if nxt<=0 and left>D*2:
                ax=unit(np.cross(d,rnd_unit(rng,1)[0]*.55+unit(np.cross(d,Z+1e-3*rnd_unit(rng,1)[0]))*0+Z*.8));a=math.radians(rng.uniform(.6,1.25)*kink)*sg;nd=rot(d,ax,a)
                if lv<s.sp['lv']:
                    cd=rot(d,ax,-math.radians(rng.uniform(*side))*sg);cd=unit(cd+Z*.12);s.limb(cur,cd,max(.6,left*rng.uniform(.62,.95)),lv+1,kink,side,r)
                d=nd;sg=-sg;nxt=rng.uniform(.55,1.25)*s.sp['bend']*(1. if lv<2 else .7)
        s.ends.append((p,d,lv));return cur
    def __init__(s,kind,var):
        s.sp=sp={**SP[kind],**SP[kind]['var'][var]};s.kind=kind;s.rng=rng=np.random.default_rng(sp.get('seed',0)+977*var+sum(map(ord,kind)));s.sk=sk=P.Skel();s.ends=[];D=s.D;H,R,zf=sp['H'],sp['R'],sp['zf'];s.H=H;s.R=R;s.zf=zf
        az=sp.get('laz',rng.uniform(0,6.28));ln=sp['lean']*np.array([math.cos(az),math.sin(az)]);ph=rng.uniform(0,6,2);tw=sp.get('wave',.06);top=H*sp['leader'] if sp['leader'] else zf;lz=lambda z:zf*1.15*(1-math.exp(-max(z,0)/(zf*1.15))) if sp['leader'] else z
        tr=[np.array([ln[0]*lz(z)+tw*(math.sin(z*1.15+ph[0])-math.sin(ph[0]))*min(max(z,0),1),ln[1]*lz(z)+tw*(math.sin(z*.95+ph[1])-math.sin(ph[1]))*min(max(z,0),1),z]) for z in np.arange(-.16,top+.01,D)];tp=sk.chain(tr,-1);nt=len(tr);a=sp.get('a0',rng.uniform(0,6.28));cen0=tr[int(nt*.999)-1] if not sp['leader'] else np.array([tr[-1][0],tr[-1][1],0])
        fork=int(zf/D)
        if sp['leader']:
            n=sp['nl'];z=zf+(top-zf)*np.linspace(0,1,n)**.9
            for k in range(n):
                a+=2.4+rng.normal(0,.3);f=(z[k]-zf)/(H-zf);el=math.radians(rng.uniform(*sp['el'])+sp.get('elup',18)*f);L=R*np.interp(f,sp['prof'][0],sp['prof'][1])*rng.uniform(.75,1.05)/math.cos(el)**.5*.78;s.limb(min(nt-1,int((z[k]+.16)/D)),[math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)],max(.5,L),1,sp['kink'],sp['side'],0)
        else:
            for k in range(sp['nl']):
                aa=a+k*2*math.pi/sp['nl']+rng.normal(0,.22);e=sp['els'][k] if 'els' in sp else rng.uniform(*sp['el']);el=math.radians(e);L=sp['limb']*rng.uniform(.85,1.12)*(H-zf);s.limb(tp-(int(rng.integers(0,3)) if k else 0),[math.cos(aa)*math.cos(el),math.sin(aa)*math.cos(el),math.sin(el)],L,0,sp['kink'],sp['side'],0)
        scaf=len(sk.p);s.scaf=scaf
        E=np.array([e[0] for e in s.ends]);dE=np.array([e[1] for e in s.ends]);zc=zf+(H-zf)*sp['cz'];cxy=(np.median(E[:,:2],0)*.6+ln*zf*.4) if not sp['leader'] else np.array([tr[nt//2][0],tr[nt//2][1]]);s.cen=cen=np.array([*cxy,zc]);s.rad=rad=np.array([R,R,(H-zf)*sp['rz']])
        # clouds: on the ends of the limbs, and over the crown envelope to close it
        c1=E+dE*rng.uniform(.1,.7,(len(E),1))+Z*.15;q=np.linalg.norm((c1-cen)/rad,axis=1);c1=cen+(c1-cen)*np.minimum(1,.84/np.maximum(q,1e-6))[:,None]
        c2,_=P.lobes(rng,sp['env'],cen,rad*.96,sp['zmin'],(.18,.30));c=np.concatenate([c1,c2]);prof=sp.get('shape')
        if prof:f=np.clip((c[:,2]-zf)/(H-zf),0,1);g=np.interp(f,*prof);c[:,:2]=cxy+(c[:,:2]-cxy)*np.minimum(1,(g*R*.9/np.maximum(np.linalg.norm(c[:,:2]-cxy,axis=1),.05)))[:,None]
        order=rng.permutation(len(c));keep=[];mr=sp['cloud'];
        for i in order:
            if all(np.linalg.norm((c[i]-c[j])*[1,1,1.3])>mr*sp.get('gap',.85) for j in keep):keep.append(i)
        c=c[keep];c=c[c[:,2]>sp['zlow']+.35];r=mr*rng.uniform(.75,1.25,len(c));s.lc,s.lr=c,r
        A,_=P.in_lobes(rng,c,r,int(len(c)*sp.get('pts',95)),sp.get('flat',.68),.8);A=A[A[:,2]>sp['zlow']+.5*rng.random(len(A))]
        sk.p=list(sk.p);kc=np.bincount(np.array([q for q in sk.par if q>=0]),minlength=len(sk.p));block=[i for i in range(fork)]
        P.colonise(sk,A,rng,D=D,di=3.2,dk=sp.get('dk',.40),inertia=.55,jitter=.24,trop=sp.get('ctrop',lambda p:np.stack([0*p[:,0],0*p[:,0],np.full(len(p),.06)],1)),start=max(0,fork-1),block=block)
        lo=sp['zlow']-.25;s.clear(lo);P.radii(sk,sp.get('tip',.0062),sp['rt']);P.smooth_nodes(sk,2,.45);s.out=lambda p:unit((p-cen)*[1,1,.7])
    def clear(s,lo):
        """cut every shoot that would hang into the head room under the crown"""
        sk=s.sk;n=len(sk.p);dead=np.zeros(n,bool)
        for i in range(s.scaf,n):dead[i]=dead[sk.par[i]] or sk.p[i][2]<lo or (sk.par[i]<s.scaf and sk.p[sk.par[i]][2]<s.zf+.5)
        new=np.cumsum(~dead)-1;k=~dead;sk.p=sk.p[k];sk.dir=sk.dir[k];q=sk.par[k];sk.par=np.where(q>=0,new[q],-1)
    def cloud(s,p):
        """nearest foliage cloud: vector from its centre in units of its radius"""
        b=None;D=np.full(len(p),1e9)
        for c,r in zip(s.lc,s.lr):
            v=(p-c)/[r,r,r*.7];d=np.linalg.norm(v,axis=1);m=d<D;D=np.where(m,d,D);b=np.where(m[:,None],v,b) if b is not None else v
        return b,D
    def wood(s,ms,lod):
        ms.quad=lod==2
        sk=s.sk;rng=np.random.default_rng(5);bk,tw='bark_'+base(s.kind),'twig_'+base(s.kind);fl=P.flare(rng,s.sp.get('fh',.28),s.sp.get('fa',.7));C=[]
        for q,c in enumerate(P.chains(sk)):
            if q>0 and sk.par[c[0]]>=0:c=[sk.par[c[0]]]+c
            p=sk.p[c];r=sk.r[c].copy()
            if q>0:k=min(2,len(r)-1);r[:k]=np.minimum(r[:k],r[k]*1.25);r[0]*=.5
            r[-1]*=.35
            if len(r)>4:r[1:-1]=np.convolve(r,[.25,.5,.25],'valid')
            C.append((r.max(),q==0,p,r,np.concatenate([[0],np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()])))
        if lod<2:
            lim={1:1500,0:170}[lod];used=0;K=[]
            for c in sorted(C,key=lambda c:-c[0]*(1+c[4][-1]*.25)):
                sd=({1:8 if c[1] else 6 if c[0]>.10 else 4 if c[0]>.045 else 3,0:5 if c[1] else 3})[lod];n=({1:min(9,max(3,int(c[4][-1]/.7)+1)),0:min(5,max(2,int(c[4][-1]/1.8)+1))})[lod]
                if used+sd*(n-1)*2>lim:break
                used+=sd*(n-1)*2;K.append((c,sd,n))
        else:
            K=[]
            for c in C:
                rm=c[0];sd=20 if rm>.16 else 12 if rm>.08 else 7 if rm>.035 else 4 if rm>.014 else 3;ds=.16 if rm>.08 else .26 if rm>.03 else .36 if rm>.012 else .55;n=max(3,int(math.ceil(c[4][-1]/ds))+1);K.append((c,sd,min([m for m in(3,4,5,6,8,10,13,17,22,28,36,48,64,96) if m>=n] or [96])))
        G={}
        for (rm,tr,p,r,l),sd,n in K:
            t=l[-1]*np.linspace(0,1,n)**(1.12 if tr else 1.);G.setdefault((sd,n,tr,rm>.04),[]).append(np.column_stack([np.interp(t,l,p[:,0]),np.interp(t,l,p[:,1]),np.interp(t,l,p[:,2]),np.interp(t,l,r)]))
        for (sd,n,tr,th),L in sorted(G.items(),key=lambda x:-x[0][0]):
            a=np.stack(L);tubes(ms,a[...,:3],a[...,3],sd,bk if th else tw,uvsize=.8,wrap=sd>=7,tweak=fl if tr and lod else knobs if sd>=12 and lod==2 else None)
        if lod==2 and s.sp.get('stubs'):s.stubs(ms,rng)
        ms.quad=False
    def stubs(s,ms,rng):
        """sawn-off limbs: short collars with a pale cut face"""
        sk=s.sk;k=np.where((sk.r[:s.scaf]>.045)&(sk.p[:s.scaf,2]>1.5))[0]
        for i in rng.choice(k,min(len(k),s.sp['stubs']),replace=False):
            r=min(sk.r[i]*rng.uniform(.35,.6),.07);d=unit(np.cross(sk.dir[i] if i<len(sk.dir) and np.any(sk.dir[i]) else Z,rnd_unit(rng,1)[0])+Z*.35);l=sk.r[i]+rng.uniform(.04,.13);t=np.array([0,sk.r[i]*.8,l*.8,l]);Q=sk.p[i]+d*t[:,None];tubes(ms,Q[None],np.array([[r*1.7,r*1.35,r*1.02,r]]),9,'bark_'+base(s.kind),uvsize=.8)
            tubes(ms,(sk.p[i]+d*np.array([l-.004,l+.001,l+.002])[:,None])[None],np.array([[r*.99,r*.9,.0005]]),9,'tree_cut',uvsize=1)
    def twigs(s,n,L,rmax=.016,mix=(.7,.5,.7,.05),trop=(0,0,-.4),M_=4,inner=.2,wander=.22,pw=.6,rng=None):
        rng=rng or np.random.default_rng(77);sk=s.sk
        def w(p):b,d=s.cloud(p);e=np.linalg.norm((p-s.cen)/s.rad,axis=1);return np.clip(e-inner,.04,1)*np.where(d<1.25,1,.25)
        o,pd,_=P.twig_sites(sk,rng,n,rmax,w,pw);b,_=s.cloud(o);a,q,c,u=mix;q1=unit(s.out(o)*.7+b*.5);return grow(o,unit(pd*a+q1*q+rnd_unit(rng,n)*[1,1,.6]*c+Z*u),rng.uniform(*L,n),M_,rng,trop=trop,wander=wander)
def knobs(P_,r,a):return r*(1+.05*np.sin(a*2+P_[...,2,None]*7)+.045*np.sin(a*3-P_[...,2,None]*4.3+P_[...,0,None]*5)+.04*np.sin(P_[...,2,None]*9+P_[...,0,None]*8+P_[...,1,None]*6))
# ------------------------------------------------------------------ species
# H height, R crown radius, zf first fork, rt trunk radius (m); leader = share of H the stem runs through (0: it dissolves in the fork); limb = length of a main limb / (H-zf); kink, side = angles where a side limb leaves
SP=dict(
 sophora=dict(H=10.5,R=4.6,zf=2.2,rt=.235,lean=.16,wave=.07,leader=0,nl=3,el=(46,64),limb=.60,kink=30,side=(36,60),bend=1.05,rise=lambda t,lv:.22-.55*t,lv=2,cz=.50,rz=.52,env=60,zmin=-.55,zlow=2.7,cloud=1.0,gap=.72,flat=.66,stubs=6,tip=.0060,
  var=[dict(),dict(H=12.2,R=5.2,zf=2.7,rt=.30,lean=.06,nl=4,els=[74,52,48,56],limb=.58),dict(H=9.6,R=4.7,zf=1.9,rt=.215,lean=.34,laz=0.,a0=.9,nl=2,els=[62,40],limb=.70),dict(H=9.0,R=4.0,zf=2.3,rt=.18,lean=.10,nl=3,limb=.56,cloud=.9,env=48)]),
 eucommia=dict(H=11.2,R=3.8,zf=2.1,rt=.17,lean=.05,wave=.05,leader=0,nl=3,el=(62,76),limb=.72,kink=15,side=(32,50),bend=1.1,rise=lambda t,lv:.30-.1*t,lv=2,cz=.48,rz=.54,env=80,zmin=-.80,zlow=2.2,cloud=.85,gap=.70,flat=.85,stubs=2,shape=([0,.2,.45,.75,1.],[.72,1.,1.,.68,.22]),
  var=[dict(),dict(H=10.2,R=3.6,zf=1.7,rt=.15,nl=2,els=[74,64],limb=.76)]),
 robinia=dict(H=14.5,R=3.9,zf=4.2,rt=.21,lean=.08,wave=.13,leader=0,nl=3,el=(56,76),limb=.74,kink=30,side=(34,60),bend=1.25,rise=lambda t,lv:.28-.2*t,lv=2,cz=.55,rz=.50,env=46,zmin=-.7,zlow=4.4,cloud=.92,flat=.70,gap=.86,stubs=5,shape=([0,.25,.5,.8,1.],[.65,.95,1.,.8,.4]),
  var=[dict(),dict(H=12.6,R=3.7,zf=3.2,rt=.18,nl=2,els=[76,54],lean=.14)]),
 ash=dict(H=11.4,R=3.7,zf=2.9,rt=.165,lean=.02,wave=.03,leader=.62,nl=13,el=(36,50),elup=26,limb=.6,kink=13,side=(34,50),bend=1.0,rise=lambda t,lv:.30,lv=2,cz=.48,rz=.55,env=40,zmin=-.85,zlow=2.7,cloud=.85,flat=.8,prof=([0,.3,.6,1.],[.95,1.,.8,.4]),shape=([0,.15,.4,.7,1.],[.62,.95,1.,.78,.30]),
  var=[dict(),dict(H=9.6,R=3.2,zf=2.6,rt=.13,nl=11)]),
 goldenrain=dict(H=9.6,R=4.3,zf=2.3,rt=.17,lean=.05,wave=.06,leader=0,nl=4,el=(44,64),limb=.58,kink=20,side=(36,58),bend=1.0,rise=lambda t,lv:.18-.25*t,lv=2,cz=.46,rz=.54,env=36,zmin=-.6,zlow=2.4,cloud=.95,flat=.72,stubs=1,shape=([0,.2,.5,.8,1.],[.8,1.,.97,.72,.3]),
  var=[dict(),dict(H=8.2,R=3.7,zf=2.0,rt=.14,nl=3,els=[70,52,50])]),
 oak=dict(H=8.8,R=2.9,zf=1.9,rt=.12,lean=.02,wave=.04,leader=.80,nl=15,el=(22,40),elup=26,limb=.6,kink=22,side=(40,62),bend=.8,rise=lambda t,lv:.16,lv=2,cz=.45,rz=.57,env=46,zmin=-.9,zlow=1.4,cloud=.72,flat=.66,gap=.80,prof=([0,.25,.6,1.],[.95,1.,.70,.25]),shape=([0,.2,.5,.8,1.],[.80,1.,.80,.48,.16]),
  var=[dict(),dict(H=7.4,R=2.6,zf=1.6,rt=.10,nl=13)]))
MAT=dict(ash='leaf_ashtree',sophora_old='leaf_sophora',sophora_pendula='leaf_sophora');CARD=dict(ash='ashtree',sophora_old='sophora',sophora_pendula='sophora')
# leaf: how many per twig, what one costs in faces (near, far), and how it is laid out
def f_sophora(ms,p,d,up,rng,col,near):
    L=rng.uniform(.17,.26,len(p));pinnate(ms,p,d,up,L,rng,'leaf_sophora',col,near,5,.057,.031,'oval','ovalf',62,True,(.12,.42),.22)
def f_old(ms,p,d,up,rng,col,near):
    L=rng.uniform(.27,.38,len(p));pinnate(ms,p,d,up,L,rng,'leaf_sophora',col,near,5,.090,.050,'oval','ovalf',62,True,(.12,.42),.22)
def f_robinia(ms,p,d,up,rng,col,near):
    L=rng.uniform(.17,.27,len(p));pinnate(ms,p,d,up,L,rng,'leaf_robinia',col,near,6,.050,.029,'blunt','bluntf',68,True,(.15,.55),.20)
def f_ash(ms,p,d,up,rng,col,near):
    L=rng.uniform(.17,.25,len(p));pinnate(ms,p,d,up,L,rng,'leaf_ashtree',col,near,3,.088,.036,'lance','lancef',52,True,(.10,.45),.34)
def f_goldenrain(ms,p,d,up,rng,col,near):
    L=rng.uniform(.26,.40,len(p));pinnate(ms,p,d,up,L,rng,'leaf_goldenrain',col,near,5,.088,.054,'cut','cutf',60,False,(.15,.55),.20)
def f_eucommia(ms,p,d,up,rng,col,near):
    L=rng.uniform(.105,.165,len(p));W=L*rng.uniform(.47,.58,len(p));d=unit(d-Z*rng.uniform(.25,1.1,(len(p),1)));o=p+d*.018
    for k,t in((near==2,'euc'),(near<2,'eucf')):put(ms,o[k],d[k],up[k],L[k],W[k],t,'leaf_eucommia',col[k],rng.uniform(.10,.34,k.sum()),rng.uniform(.6,2.,k.sum()))
def f_oak(ms,p,d,up,rng,col,near):
    L=rng.uniform(.10,.165,len(p));W=L*rng.uniform(.56,.66,len(p));o=p+d*.01
    for k,t in((near==2,'oakl'),(near<2,'oakf')):put(ms,o[k],d[k],up[k],L[k],W[k],t,'leaf_oak',col[k],rng.uniform(.02,.22,k.sum()),rng.uniform(.3,1.8,k.sum()))
# twigs per tree, length range, droop, direction mix; faces per leaf near, far; stations: start on twig, twist from leaf to leaf; ld: forward, side, out, sag of a leaf
LF=dict(sophora=dict(n=5200,L=(.24,.60),trop=(0,0,-.35),mix=(.7,.7,.7,.12),cost=(28,11),t0=.05,ang=3.0,ld=(.55,1.,.25,.35),shade=16000,fol=f_sophora,val=.15,yel=.0015),
 robinia=dict(n=4300,L=(.25,.70),trop=(0,0,-.5),mix=(.7,.6,.8,.05),shade=7000,cost=(32,13),t0=.05,ang=2.6,ld=(.5,1.,.2,.45),fol=f_robinia,val=.15,yel=.004),
 ash=dict(n=5600,L=(.22,.55),trop=(0,0,.15),mix=(.8,.6,.6,.25),cost=(20,7),t0=.10,ang=math.pi/2*1.02,ld=(.75,.9,.2,.25),fol=f_ash,val=.14,yel=.001),
 goldenrain=dict(n=3900,L=(.18,.45),trop=(0,0,.1),mix=(.7,.7,.6,.2),cost=(24,11),t0=.2,ang=2.4,ld=(.6,1.,.3,.35),fol=f_goldenrain,val=.15,yel=.001),
 eucommia=dict(n=5600,L=(.30,.75),trop=(0,0,-.1),mix=(.8,.6,.6,.18),cost=(2,1),t0=.08,ang=2.4,ld=(.6,.9,.2,.2),fol=f_eucommia,val=.16,yel=.001,leaves=88000),
 oak=dict(n=5200,L=(.15,.40),trop=(0,0,.25),mix=(.8,.6,.6,.25),cost=(2,1),t0=.45,ang=2.4,ld=(.6,.9,.25,.0),fol=f_oak,val=.15,yel=.001,leaves=66000))
def dress(kind,ms,Pt,rng,n,upf,near,cap=1e9):
    """n leaves on the twigs Pt"""
    f=LF[kind];K=max(3,int(round(n/len(Pt)/.96)));i,p,tt,sd=along(Pt,rng,K,f['t0'],.96,.03,f['ang'])
    if len(i)>cap:q=np.sort(rng.permutation(len(i))[:int(cap)]);i,p,tt,sd=i[q],p[q],tt[q],sd[q]
    N=len(i);a,b,c,g=f['ld'];u=upf(p);d=unit(tt*a*rng.uniform(.5,1.4,(N,1))+sd*[1,1,.65]*b+u*c-Z*g*rng.uniform(.2,1.6,(N,1)));up=unit(Z*.8+u*.6+rng.standard_normal((N,3))*.38)
    m=MAT.get(kind,'leaf_'+kind);col=patchy(rng,p,tint(rng,m,N,f['val'],.12,f['yel'])*np.repeat(np.exp(rng.standard_normal((len(Pt),1))*.09),1,1)[i],2.2,.15);f['fol'](ms,p+sd*.006,d,up,rng,col,near(p));return N
def panicles(ms,o,d,rng,h=(.22,.38),dens=1.):
    """yellow flower heads of the goldenrain tree: loose upright cones of small four-petalled flowers"""
    n=len(o);L=rng.uniform(*h,n);A=grow(o,d,L,4,rng,trop=(0,0,.3),wander=.12);tubes(ms,A,np.linspace(.0035,.0012,4)*np.ones((n,1)),3,'twig_goldenrain',uvsize=1);k=int(9*dens);i=np.repeat(np.arange(n),k);t=np.tile(np.linspace(.12,.92,k),n);p,tt=sample(A,i,t);sd=unit(np.cross(tt,rnd_unit(rng,len(i))));B_=grow(p,unit(sd+tt*.7),L[i]*(.68*(1-t)+.12),3,rng,trop=(0,0,.2),wander=.1)
    q=int(8*dens);j=np.repeat(np.arange(len(i)),q);u=rng.uniform(.15,1,len(j));p,tt=sample(B_,j,u);r=rnd_unit(rng,len(j));c=np.array(P.LEAF['leaf_goldenflower'][0])*np.exp(rng.standard_normal((len(j),1))*.18);g=rng.random(len(j))<.22;c[g]=np.array([.30,.34,.05]);l=rng.uniform(.018,.030,len(j));put(ms,p+r*.008,r,Z+rnd_unit(rng,len(j))*.8,l,l*.95,KITE,'leaf_goldenflower',c,0,.5)
BUDGET=340000
def shade(t,ms,kind,n,rng):
    """leaves deep inside the clouds: only ever seen as the dark between the outer ones, so few and large"""
    w=t.lr**3;i=rng.choice(len(w),n,p=w/w.sum());u=rnd_unit(rng,n);p=t.lc[i]+u*(t.lr[i]*.70*rng.random(n)**.4)[:,None]*[1,1,.62];k=p[:,2]>t.sp['zlow']+.7;p=p[k];n=len(p);l=rng.uniform(.13,.21,n)*(1 if kind in('eucommia','oak') else .55);m=MAT.get(kind,'leaf_'+kind);put(ms,p,rnd_unit(rng,n),unit(Z+rnd_unit(rng,n)*.6),l,l*.55,'ovalf',m,tint(rng,m,n,.15,.10)*.48,.2)
def full(kind,var):
    t=tree(kind,var);f=LF[kind];ms=M(f'{kind}_{var}');rng=np.random.default_rng(31+var);t.wood(ms,2);R=1. if '_' in kind else (t.R/4.2)**1.6;n=int(f['n']*np.clip(R,.7,1.25));Pt=t.twigs(n,f['L'],trop=f['trop'],mix=f['mix'],rng=rng)
    ms.quad=True;tubes(ms,Pt[:,[0,1,3]],np.array([.0034,.0026,.0010])*np.ones((n,1)),3,'twig_'+base(kind),uvsize=1);ms.quad=False;zn=max(t.zf+.9,t.sp['zlow']+.45);near=lambda p:np.where(p[:,2]<zn,2,np.where(p[:,2]<zn+1.8,1,0))
    if kind=='goldenrain':
        o=Pt[:,-1];b,d=t.cloud(o);k=np.where((b[:,2]>-.1)&(np.linalg.norm((o-t.cen)/t.rad,axis=1)>.72)&(t.out(o)[:,2]>-.35))[0];k=rng.permutation(k)[:850];panicles(ms,o[k]+t.out(o[k])*.20+Z*.14,unit(Z*.7+t.out(o[k])*.9+rnd_unit(rng,len(k))*.25),rng,(.28,.46),.85)
    if kind=='sophora_old':props(t,ms)
    if f.get('shade',1):shade(t,ms,kind,f.get('shade',12000),np.random.default_rng(9))
    s=(near(Pt[:,2])==2).mean();cost=f['cost'][0]*s+f['cost'][1]*(1-s);cap=(BUDGET-ms.faces())/cost;N=min(cap,f.get('leaves',1e9)*np.clip(R,.6,1.3));dress(kind,ms,Pt,rng,N,t.out,near,cap);return ms.build()
# ------------------------------------------------------------------ the 382-year-old tree between 三教 and 六教, and the weeping form by the doors
SP['sophora_old']={**SP['sophora'],**dict(H=18.,R=7.2,zf=3.4,rt=.60,lean=.05,wave=.10,nl=4,els=[72,46,50,42],limb=.56,kink=34,bend=1.5,env=70,zlow=4.2,cloud=1.45,gap=.78,dk=.55,stubs=12,tip=.0085,fa=.55,fh=.5,pts=80,var=[{}])}
LF['sophora_old']={**LF['sophora'],**dict(n=6800,L=(.35,.85),shade=22000,fol=f_old)}
SP['sophora_pendula']={**SP['sophora'],**dict(H=3.7,R=1.95,zf=2.25,rt=.085,zlow=1.2,stubs=0,fa=.35,fh=.15,var=[{},{}])}
LF['sophora_pendula']={**LF['sophora'],**dict(n=2300,L=(.25,.70),trop=(0,0,-2.6),mix=(.6,.5,.4,-.2),shade=0,ld=(.6,1.,.25,.7),leaves=14500)}
class Weep(Tree):
    """龙爪槐: a straight stem grafted at 2 m, crooked limbs that rise, turn over and hang down like an umbrella"""
    def __init__(s,kind,var):
        s.sp=sp={**SP[kind],**SP[kind]['var'][var]};s.kind=kind;s.rng=rng=np.random.default_rng(520+var*7);s.H,s.R,s.zf=sp['H'],sp['R'],sp['zf'];s.sk=sk=P.Skel();D=.11;zf=s.zf;tr=[np.array([.03*math.sin(z*2+var),.03*math.sin(z*1.7+var),z]) for z in np.arange(-.16,zf+.01,D)];tp=sk.chain(tr,-1);n=9;az=np.arange(n)*2.39996+rng.normal(0,.2,n);el=np.radians(rng.uniform(30,66,n));d=np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],1);top=np.array([sk.p[tp-int(k%3)] for k in range(n)])
        L=rng.uniform(2.3,3.1,n)*s.R/1.95;A=grow(top,d,L,26,rng,trop=lambda t:np.array([0,0,-1.2 if t<.25 else -4.2]),wander=.75);ends=[];m1=[]
        for k in range(n):
            q=[tp-int(k%3)];
            for x in A[k][1:]:
                if x[2]<1.2:break
                sk.p.append(x);sk.par.append(q[-1]);q.append(len(sk.p)-1)
            m1.append(q)
        for lv in(0,1):
            I=[i for q in m1 for i in q[3:] if rng.random()<(.42,.30)[lv]];p0=np.array([sk.p[i] for i in I]);h=unit((p0-[0,0,0])*[1,1,0]);side=np.stack([-h[:,1],h[:,0],0*h[:,0]],1)*rng.choice([-1,1],(len(I),1));dd=unit(h*rng.uniform(.1,.9,(len(I),1))+side*rng.uniform(.3,1.,(len(I),1))+Z*rng.uniform(.0,.5,(len(I),1)));Q=grow(p0,dd,rng.uniform(.6,1.5,len(I))*(1,.7)[lv],14,rng,trop=lambda t:np.array([0,0,-1. if t<.25 else -4.5]),wander=.5);m1=[]
            for i,c in zip(I,Q):
                q=[i]
                for x in c[1:]:
                    if x[2]<1.15 or np.linalg.norm(x[:2])>s.R*1.08:break
                    sk.p.append(x);sk.par.append(q[-1]);q.append(len(sk.p)-1)
                m1.append(q)
        sk.p=np.array(sk.p);sk.par=np.array(sk.par);sk.dir=np.tile(Z,(len(sk.p),1));k=sk.par>=0;sk.dir[k]=unit(sk.p[k]-sk.p[sk.par[k]]);P.radii(sk,.0040,sp['rt']);P.smooth_nodes(sk,1,.35);s.scaf=0;s.cen=np.array([0,0,1.75]);s.rad=np.array([s.R,s.R,1.75])
        o=sk.p[(sk.r<.012)&(sk.p[:,2]>1.3)];keep=[]
        for x in o[rng.permutation(len(o))]:
            if all(np.linalg.norm(x-y)>.42 for y in keep):keep.append(x)
        s.lc=np.array(keep);s.lr=np.full(len(keep),.42);s.out=lambda p:unit((p-[0,0,1.2])*[1,1,.8])
def tree(kind,var):return Weep(kind,var) if kind=='sophora_pendula' else Tree(kind,var)
def props(t,ms):
    """steel posts under the long low limbs (published for this tree; their number and place are assumed)"""
    sk=t.sk;i=np.arange(t.scaf);h=np.linalg.norm(sk.p[i][:,:2],axis=1);k=i[(h>3.2)&(h<5.2)&(sk.p[i][:,2]<8.2)&(sk.r[i]>.07)];got=[]
    for j in k[np.argsort(sk.p[k][:,2])]:
        q=sk.p[j]
        if len(got)<3 and all(np.linalg.norm((q-g)[:2])>3 for g in got):
            got.append(q);f=q*[1.10,1.10,0];tubes(ms,np.array([[f-[0,0,.1],f*.6+q*.4,q-Z*sk.r[j]*.8]]),np.array([[.055,.055,.055]]),10,'iron',uvsize=1)
# ------------------------------------------------------------------ cards
def sprig(kind,ms,rng):
    """a leafy shoot of about 1 m, its stem at the bottom edge, seen face on from -y"""
    f=LF[kind];F=-np.array([0,1.,0]);a=grow(np.array([[0,0,-.49]]),Z[None],.78,10,rng,wander=.2);tubes(ms,a,np.linspace(.011,.004,10)[None],5,'twig_'+kind,uvsize=1);k=11;t=np.linspace(.06,.98,k);p,tt=sample(a,np.zeros(k,int),t);sg=np.where(np.arange(k)%2,1.,-1.);an=np.radians(rng.uniform(35,70,k));d=np.stack([np.sin(an)*sg,rng.normal(0,.3,k),np.cos(an)],1);L=np.interp(t,[0,.4,1],[.40,.48,.18])*rng.uniform(.6,1.15,k);Q=grow(p,d,L,5,rng,wander=.22);tubes(ms,Q,np.linspace(.004,.0015,5)*np.ones((k,1)),3,'twig_'+kind,uvsize=1)
    return Q,dict(sophora=165,robinia=150,ash=150,goldenrain=90,eucommia=300,oak=260)[kind]
def clump(kind,ms,rng,flower):
    """a whole foliage cloud 2.5 m across"""
    n=170;q=rnd_unit(rng,400)[:,[0,1]]*rng.uniform(.25,.86,(400,1));c=[]
    for x in q:
        if len(c)<9 and all(np.linalg.norm(x-y)>.44 for y in c):c.append(x)
    c=np.array(c);k=rng.integers(0,len(c),n);rr=rng.uniform(.17,.33,len(c))[k];r=rng.random(n)**.5;a=rng.uniform(0,6.28,n);o=np.stack([c[k,0]+rr*r*np.cos(a),rng.uniform(-.3,.3,n)+.25*(k%3-1),c[k,1]+rr*.8*r*np.sin(a)],1);d=unit(o*[1,.4,1]+[0,0,.25]+rnd_unit(rng,n)*.45);P0=grow(o-d*.25,d,rng.uniform(.22,.42,n),4,rng,trop=(0,0,-.2),wander=.25);tubes(ms,P0,np.linspace(.008,.002,4)*np.ones((n,1)),3,'twig_'+kind,uvsize=1)
    w=grow(np.tile([0,.3,-1.0],(7,1)),unit(np.stack([rng.uniform(-1,1,7),np.zeros(7),rng.uniform(.5,1.2,7)],1)),1.3,6,rng,wander=.2);tubes(ms,w,np.linspace(.022,.006,6)*np.ones((7,1)),4,'twig_'+kind,uvsize=1)
    return P0,dict(sophora=950,robinia=800,ash=850,goldenrain=430,eucommia=1500,oak=1100)[kind]
def tile(kind,q,rng,ox,oy):
    ms=M('sprig');F=np.array([0,-1.,0]);big=q>1;Q,n=clump(kind,ms,rng,0) if big else sprig(kind,ms,rng)
    f=LF[kind];K=max(3,int(round(n/len(Q))));i,p,tt,sd=along(Q,rng,K,.06,1.,.03,f['ang']);N=len(p);fl=np.array([1,.45,1]);d=unit(tt*f['ld'][0]+sd*fl+unit(p*[1,.2,1])*.25-Z*.15);up=unit(F+rng.standard_normal((N,3))*.42+Z*.35);m=MAT.get(kind,'leaf_'+kind);c=tint(rng,m,N,.17,.12,.002)
    if big:c=c*np.clip(.72+.35*p[:,2:],.4,1.1)
    f['fol'](ms,p,d,up,rng,c,np.full(N,1 if big else 2))
    if kind=='goldenrain' and q in(1,3):
        if big:k=np.where(p[:,2]>.15)[0];k=rng.choice(k,24,replace=False);panicles(ms,p[k]*[1,1,.95]-[0,.35,0],unit(Z+rnd_unit(rng,24)*.4),rng,(.22,.36),1.)
        else:panicles(ms,np.array([[0,-.05,.08],[.12,-.05,.03]]),np.array([[0,0,1.],[.5,0,1]]),rng,(.30,.36),1.5)
    s=.94/(1. if not big else 2.45);V=np.concatenate(ms.v);e=max(np.abs(V[:,0]).max(),np.abs(V[:,2]).max());s=min(s,.496/e) if big else min(s,.496/np.abs(V[:,0]).max(),.496/np.abs(V[:,2]).max());o=ms.build();o.scale=(s,s,s);o.location=(ox,0,oy);return o
def card_texture(kind,res=1024):
    """tex/leaf_<kind>.png, 2x2 atlas: bottom row two shoots (1 m, for lod 1), top row two whole foliage clouds (2.5 m, for lod 0). Straight alpha, colour bled outwards"""
    import preview
    k0='ash' if kind=='ashtree' else kind;path=TEX+f'leaf_{kind}.png';win=bpy.context.window;old=win.scene;sc=bpy.data.scenes.new('card');win.scene=sc;rng=np.random.default_rng(sum(map(ord,kind)));obs=[tile(k0,q,rng,-.5+(q%2),-.5+(q//2)) for q in range(4)]
    w=bpy.data.worlds.new('cardw');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.
    cd=bpy.data.cameras.new('cardc');cd.type='ORTHO';cd.ortho_scale=2;c=bpy.data.objects.new('cardc',cd);sc.collection.objects.link(c);c.location=(0,-6,0);c.rotation_euler=(math.pi/2,0,0);sc.camera=c
    preview.cycles(res,res,48);sc.render.film_transparent=True;sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.filepath=path
    with open('/tmp/tsinghua_gpu.lock','w') as f: fcntl.flock(f,fcntl.LOCK_EX);bpy.ops.render.render(write_still=True,scene=sc.name)
    im=bpy.data.images.load(path);a=np.empty(res*res*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);a=a.reshape(res,res,4);al=a[...,3];rgb=a[...,:3]*(al>.35)[...,None];k=(al>.35).astype(np.float32)
    lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);want=np.array(P.LEAF[MAT.get(k0,'leaf_'+k0)][0]).mean()
    for q in range(4):  # same mean brightness in every tile; yellow flowers are left out of the measure
        s=(slice((q//2)*res//2,(q//2+1)*res//2),slice((q%2)*res//2,(q%2+1)*res//2));z=lin[s];g=(k[s]>0)&(z[...,0]<z[...,1]*1.05);lin[s]*=want/max(z[g].mean(),1e-4)
    rgb=np.where(lin<=.0031308,lin*12.92,1.055*np.clip(lin,0,1)**(1/2.4)-.055)*k[...,None];acc=rgb.copy();wt=k.copy();fill=rgb.copy();done=k>0
    for r in range(11):
        h=1 if r<4 else 2**(r-3);acc=sum(np.roll(np.roll(acc,i*h,0),j*h,1) for i in(-1,0,1) for j in(-1,0,1));wt=sum(np.roll(np.roll(wt,i*h,0),j*h,1) for i in(-1,0,1) for j in(-1,0,1));m=(~done)&(wt>1e-6);fill[m]=acc[m]/wt[m][:,None];done|=m;s=wt.max();acc/=s;wt/=s
    P._save(path,np.concatenate([fill,al[...,None]],-1)[::-1]);win.scene=old
    for o in obs+[c]:bpy.data.objects.remove(o)
    bpy.data.scenes.remove(sc)
def light(kind,var,lod):
    t=tree(kind,var);ms=M(f'{kind}_{var}_lod{lod}');rng=np.random.default_rng(61+var);t.wood(ms,lod)
    if kind=='sophora_old' and lod:props(t,ms)
    f=LF[kind];n=int(f['n']*1.2);Pt=t.twigs(n,f['L'],trop=f['trop'],mix=f['mix'],rng=np.random.default_rng(31+var));o=np.concatenate([Pt[:,1],Pt[:,3]])
    room={1:6900,0:498}[lod]-ms.tris();target=room//2;lo=o.min(0);a,b=.1,4.;K=np.array([1,4096,4096**2])
    for _ in range(24):
        h=(a+b)/2;u=np.unique(np.floor((o-lo)/[h,h,h*.85]).astype(np.int64)@K).size;a,b=(h,b) if u>target*1.12 else (a,h)
    ids,inv,cnt=np.unique(np.floor((o-lo)/[h,h,h*.85]).astype(np.int64)@K,return_inverse=True,return_counts=True);p=np.zeros((len(ids),3));np.add.at(p,inv.ravel(),o);p/=cnt[:,None];keep=np.argsort(-cnt*(1+.2*rng.random(len(cnt))))[:target];p,cnt=p[keep],cnt[keep];m=len(p)
    b_,dc=t.cloud(p);ec=np.clip(np.linalg.norm((p-t.cen)/t.rad,axis=1),0,1.1);oc=t.out(p);ou=unit(oc*.75+b_*.55+Z*.12);dep=np.clip(.55*ec+.45*np.clip(dc,0,1.1),0,1);v=(.46+.66*dep**1.4)*(.90+.14*np.clip(b_[:,2],-1,1))*np.exp(rng.standard_normal(m)*.07);hue=rng.standard_normal((m,1))*.05
    col=np.clip(v[:,None]*[1,1,1]*np.concatenate([1+hue,np.ones_like(hue),1-hue],1),.05,1);R=rnd_unit(rng,m);up=unit(ou*.8+Z*.22+R*.6-Z*max(f['ld'][3]-.2,0)*.8);nr=unit((ou*(.45 if lod else .9)+R)*[1,1,1. if lod else .6]);s=unit(np.cross(up,nr));g=np.cross(s,up);s[(g*ou).sum(1)<0]*=-1
    sz=(h*rng.uniform(.88,1.18,m)*np.clip(cnt/np.median(cnt),.5,1.6)**.2)[:,None]*({1:1.62,0:1.42}[lod]);w=s*sz/2;q=up*sz/2;V=np.stack([p-w-q,p+w-q,p+w+q,p-w+q],1);nv=unit(np.repeat(ou[:,None],4,1)*.9+unit(V-t.cen)*.5+Z*.22)
    T_=rng.integers(0,2,m)+(2 if lod==0 else 0)
    if kind=='goldenrain':fl_=(b_[:,2]>-.3)&(oc[:,2]>-.4)&(ec>.5);T_=np.where(fl_,1+2*(rng.random(m)<.6),0) if lod else np.where(fl_,3,2)
    elif lod==1:T_=np.where(rng.random(m)<.35,T_+2,T_)
    u0=(T_%2)*.5;v0=(T_//2)*.5;e=.003;fl=rng.random(m)<.5;x0,x1=np.where(fl,u0+.5-e,u0+e),np.where(fl,u0+e,u0+.5-e);uv=np.stack([np.stack([x0,v0+e],1),np.stack([x1,v0+e],1),np.stack([x1,v0+.5-e],1),np.stack([x0,v0+.5-e],1)],1)
    ms.add(V.reshape(-1,3),(np.array([[0,1,2],[0,2,3]])[None]+np.arange(m)[:,None,None]*4).reshape(-1,3),'card_'+CARD.get(kind,kind),np.repeat(col,4,0),uv.reshape(-1,2),True,nv.reshape(-1,3));return ms.build(normals=True)
def make(kind,var):return lambda lod=2:full(kind,var) if lod>=2 else light(kind,var,max(lod,0))
ASSETS={f'{k}_{v}':make(k,v) for k in SP for v in range(len(SP[k]['var']))}
from tree_tune import tuned
ASSETS=tuned(ASSETS)                                     # lod 1 and 0 corrected to the colour and density of lod 2
# ------------------------------------------------------------------ previews
def _env(n,d):return os.environ.get(n,d)
def build():
    """A=sophora_0,ash_0 L=2,1,0 GAP=11: the named assets in a row along x, one block of lods after the other"""
    import time
    x=0;g=float(_env('GAP','11'))
    for l in map(int,_env('L','2').split(',')):
        for a in _env('A',','.join(ASSETS)).split(','):
            t=time.time();o=ASSETS[a](l);o.location.x=x;x+=g;me=o.data;print('FACES',a,'lod',l,len(me.polygons),'tris',sum(len(p.vertices)-2 for p in me.polygons),round(time.time()-t,1),'s',[round(q,1) for q in o.dimensions],flush=True)
def row():
    """five of a kind, 7.5 m apart along y, instanced and turned (A, L as above)"""
    A=_env('A','sophora_0,sophora_1,sophora_2,sophora_3').split(',');l=int(_env('L','2'));g=float(_env('GAP','7.5'));O=[ASSETS[a](l) for a in A];rng=np.random.default_rng(3)
    for k in range(int(_env('N','5'))):P.inst(O[k%len(O)],0,k*g,rng.uniform(0,360),rng.uniform(.93,1.07))
    for o in O:o.location.z=-80
