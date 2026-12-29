"""The ground of the whole campus from data/ground2.json (made by lay_ground.py). build() -> objects ground_<ix>_<iy>, kerb_<ix>_<iy>, water_<ix>_<iy> (200 m tiles) and farland.
LV 2 stills (kerb joints, detailed covers), 1 web near, 0 middle distance (flat, no kerbs, paint only from 15 cm), -1 far (simplified surfaces, no paint).
G_ONLY=ix_iy,... builds only some tiles; G_BOX=x0,y0,x1,y1 the tiles that touch a box."""
import bpy,json,math,os,random
import numpy as np
import kit
from kit import PLAIN,SIZE,mat,ROOT
import a_groundtex
from mathutils import noise
def _l(h):return tuple(round(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92,4) for i in(0,2,4))
for n,h,r in(('mint','a9cfc4',.8),('salmon','dd9f95',.8),('violet','6a73b0',.8),('pink','d6a3c6',.8),('lilac','a688b4',.8),('maroon','8a5359',.85),('olive','8b936a',.85),('clay','a9563f',.9),('navy','353e6c',.8),('cyan','8ab8c6',.8),('courtblue','4a66a8',.8),
  ('cream','d3bb83',.8),('brown','6b554a',.85),('cycblue','587291',.85),('cycred','8f5a50',.85),('cycdark','6b4741',.9),('pool','4fa3ad',.1),('kerbhall','5f5049',.9),('kerbyellow','d99a1c',.7),('joint','4b4741',.95),('far','6f7857',.95),('far2','757c5e',.95),('far3','6a7253',.95),('bedmud','6d6552',.95)):PLAIN['gr_'+n]=(_l(h),r,0)
PLAIN['gr_pool']=((.05,.30,.34),.05,0);PLAIN['water']=((.052,.064,.020),.09,0)        # opaque olive green (水木清華.jpg, 清華大學荷塘.jpg)
SIZE.update(lk_pave=7.8,lk_paved=5.515,lk_crazy=4);SIZE['gt_turf']=1.8                                        # paving of the 理科楼 court (blender/b_likelou_tex.py, laid by patch_likelou.py)
LV=int(os.environ.get('LV',2))
class M:
    """fast triangle soup: numpy arrays per material"""
    def __init__(s,name):s.name=name;s.P=[];s.U=[];s.m=[];s.mats=[];s.S=[]
    def idx(s,m):
        if m not in s.mats:s.mats.append(m)
        return s.mats.index(m)
    def tris(s,m,P,U=None,smooth=False,r=0.,c=(0,0)):
        """P (n,3,3); planar uv from x,y turned by r about c when U is None"""
        P=np.asarray(P,float).reshape(-1,3,3)
        if not len(P):return
        if U is None:
            k=SIZE.get(m,1);a=math.radians(r);X,Y=P[...,0]-c[0],P[...,1]-c[1];U=np.stack([(X*math.cos(a)+Y*math.sin(a))/k,(-X*math.sin(a)+Y*math.cos(a))/k],-1)
        s.P.append(P);s.U.append(np.asarray(U,float).reshape(-1,3,2));s.m.append(np.full(len(P),s.idx(m)));s.S.append(np.full(len(P),smooth))
    def quads(s,m,Q,U=None):
        """Q (n,4,3) counter-clockwise from the visible side"""
        Q=np.asarray(Q,float).reshape(-1,4,3)
        if not len(Q):return
        if U is None:
            k=SIZE.get(m,1);d=np.linalg.norm(Q[:,1]-Q[:,0],axis=1);h=np.linalg.norm(Q[:,3]-Q[:,0],axis=1);o=(Q[:,0,0]+Q[:,0,1]*1.7)%7;z=np.zeros(len(Q));U=np.stack([np.stack(q,-1) for q in((o,z),(o+d,z),(o+d,h),(o,h))],1)/k
        U=np.asarray(U,float).reshape(-1,4,2);i=[0,1,2,0,2,3];s.tris(m,Q[:,i].reshape(-1,3,3),U[:,i].reshape(-1,3,2))
    def build(s):
        if not s.P:return None
        P,U,m,S=np.concatenate(s.P),np.concatenate(s.U),np.concatenate(s.m),np.concatenate(s.S);n=len(P)
        K=np.round(P.reshape(-1,3)*1000).astype(np.int64);_,first,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();V=P.reshape(-1,3)[first];I=inv.reshape(-1,3)
        ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]);I,U,m,S=I[ok],U[ok],m[ok],S[ok];n=len(I)
        me=bpy.data.meshes.new(s.name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel().astype('f4'));me.loops.add(n*3);me.loops.foreach_set('vertex_index',I.ravel().astype('i4'));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype='i4')*3)
        for q in s.mats:me.materials.append(mat(q))
        me.polygons.foreach_set('material_index',m.astype('i4'));me.polygons.foreach_set('use_smooth',S);me.uv_layers.new(name='UVMap').data.foreach_set('uv',U.ravel().astype('f4'));me.update();me.validate()
        o=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(o);return o
def T3(v,t,z):
    v=np.asarray(v,float).reshape(-1,2);z=np.broadcast_to(np.asarray(z,float),(len(v),));P=np.c_[v,z];return P[np.asarray(t,int)].reshape(-1,3,3)
def offs(c,w):
    """offset points of a polyline by w to the left of travel, mitres limited"""
    c=np.asarray(c,float);cl=np.hypot(*(c[0]-c[-1]))<1e-6 and len(c)>3
    if cl:c=c[:-1]
    d=np.roll(c,-1,0)-c;l=np.maximum(np.hypot(d[:,0],d[:,1]),1e-9);n=np.c_[-d[:,1]/l,d[:,0]/l]
    if not cl:n[-1]=n[-2] if len(n)>1 else n[-1]
    p=np.roll(n,1,0)
    if not cl:p[0]=n[0]
    b=n+p;q=(b*b).sum(1);k=np.minimum(2/np.maximum(q,.5),1.9)[:,None];o=c+b*k*w
    if cl:c=np.r_[c,c[:1]];o=np.r_[o,o[:1]]
    return c,o
def sweep(b,c,prof,m):
    """strip on the left of travel. prof [(distance to the left, z)] from the front foot over the top to the back"""
    c=np.asarray(c,float)
    if len(c)<2:return
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];k=SIZE.get(m,1);R={o:offs(c,o) for o in {p[0] for p in prof}};h=0
    for (o0,z0),(o1,z1) in zip(prof,prof[1:]):
        A,B=R[o0],R[o1];A=A[0] if o0==0 else A[1];B=B[0] if o1==0 else B[1];n=len(A)-1;f=lambda P,z,a,e:np.c_[P[a:e],np.full(n,z)];d=math.hypot(o1-o0,z1-z0)
        Q=np.stack([f(A,z0,0,n),f(A,z0,1,n+1),f(B,z1,1,n+1),f(B,z1,0,n)],1);U=np.stack([np.c_[L[:n],np.full(n,h)],np.c_[L[1:],np.full(n,h)],np.c_[L[1:],np.full(n,h+d)],np.c_[L[:n],np.full(n,h+d)]],1)/k;b.quads(m,Q,U);h+=d
    if np.hypot(*(c[0]-c[-1]))>1e-6:                      # close the two ends
        for i,s in((0,1),(-1,-1)):
            for (o0,z0),(o1,z1) in zip(prof,prof[1:]):
                if abs(o1-o0)<1e-6:continue
                p=lambda o,z:[*((R[o][0] if o==0 else R[o][1])[i]),z];zb=min(prof[0][1],prof[-1][1]);q=[p(o1,zb),p(o0,zb),p(o0,z0),p(o1,z1)];b.quads(m,[q if s>0 else q[::-1]])
KERB=dict(main=(.12,.13,'g_granite'),xtl=(.15,.24,'g_granite'),path=(.10,.085,'g_concrete'),hall=(.10,.082,'gr_kerbhall'),flush=(.14,.075,'g_granite_dark'),road=(.13,.045,'g_granite'))
STONE=dict(main=.75,xtl=1.,hall=.8)
def kerb(b,ty,c,lv):
    w,zt,m=KERB[ty];ch=.018 if lv>1 and ty not in('flush','road') else 0
    prof=[(0,-.03),(0,zt-ch),(ch,zt),(w,zt),(w,.02)] if ch else [(0,-.03),(0,zt),(w,zt),(w,.02)];sweep(b,c,prof,m)
    if lv<2 or ty not in STONE:return
    q=[];s=STONE[ty];e=.0025
    for a,d in zip(c,c[1:]):                              # joints between the stones: thin dark lines on front and top
        a,d=np.array(a),np.array(d);l=np.hypot(*(d-a));n=int(l/s)
        if n<1:continue
        u=(d-a)/l;v=np.array([-u[1],u[0]])
        for i in range(n):
            p=a+u*(s*(i+.5)+(l-n*s)/2);P=lambda t,o,z:[*(p+u*t+v*o),z];z=zt+.0012;f=-.0012;q+=[[P(-e*1.6,f,-.02),P(e*1.6,f,-.02),P(e*1.6,f,zt-ch),P(-e*1.6,f,zt-ch)],[P(-e*1.6,ch,z),P(e*1.6,ch,z),P(e*1.6,w-.002,z),P(-e*1.6,w-.002,z)]]
    b.quads('gr_joint',q)
def ico(n):
    import bmesh
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=n,radius=.5);v=np.array([p.co[:] for p in bm.verts]);f=np.array([[q.index for q in t.verts] for t in bm.faces]);bm.free();return v,f
_R={}
def rock(var,n):
    """boulder of about 1 m: noise plus a few flat cuts, so it has faces and edges like the 房山 stones"""
    if (var,n) not in _R:
        v,f=ico(n);r=random.Random(var*7+1);o=np.array([r.uniform(-9,9) for _ in range(3)]);v=np.array([p*(1+.42*noise.noise((p*2.1+o).tolist())+.16*noise.noise((p*5+o).tolist())) for p in v])
        for _ in range(9):
            d=np.array([r.gauss(0,1),r.gauss(0,1),r.gauss(.15,.8)]);d/=np.linalg.norm(d);h=r.uniform(.30,.42);e=np.maximum(v@d-h,0);v-=np.outer(e,d)*.92
        _R[(var,n)]=(v,f)
    return _R[(var,n)]
_A={}
def asset(n,lod):
    if (n,lod) not in _A:
        o=a_groundtex.FLAT[n](lod);me=o.data;me.calc_loop_triangles();V=np.array([v.co[:] for v in me.vertices]);uv=me.uv_layers[0].data;D={}
        for t in me.loop_triangles:D.setdefault(me.materials[t.material_index].name.split('.')[0],[]).append(([V[i] for i in t.vertices],[uv[i].uv[:] for i in t.loops]))
        _A[(n,lod)]={m:(np.array([q[0] for q in L]),np.array([q[1] for q in L])) for m,L in D.items()};bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    return _A[(n,lod)]
FOCUS=[(12,-185),(0,-305),(290,10),(690,-300),(495,348),(0,-45)]
FLOORK=('g_soil','g_litter')
def tile(key,t,lv):
    O=[];b=M('ground_'+key);flat=lv<=0
    if lv<0:
        for s in t['f']:b.tris(s['m'],T3(s['v'],s['t'],0.),r=3.3)
    else:
        for s in t['s']:b.tris(s['m'],T3(s['v'],s['t'],0. if flat else s['z']),r=s['r'],c=s['c'])
        for s in t['k']:
            if flat and (s['w']<.15 or s['m']=='g_granite_dark'):continue
            b.tris(s['m'],T3(s['v'],s['t'],.02 if flat else s['z']),r=3.3)
    if lv>0:
        for q in t.get('p',[]):                           # small steps between surfaces of different height, face towards the lower one (left of travel)
            z0,z1=q[:2];c=np.array(q[3:]).reshape(-1,2)[::-1];n=len(c)-1;b.quads(q[2],np.stack([np.c_[c[:n],np.full(n,z0)],np.c_[c[1:],np.full(n,z0)],np.c_[c[1:],np.full(n,z1)],np.c_[c[:n],np.full(n,z1)]],1))
        k=SIZE['g_tactile'];Q=[];U=[]
        for x0,y0,x1,y1 in t.get('t',[]):
            l=math.hypot(x1-x0,y1-y0);nx,ny=-(y1-y0)/l*.15,(x1-x0)/l*.15;Q.append([(x0-nx,y0-ny,.004),(x1-nx,y1-ny,.004),(x1+nx,y1+ny,.004),(x0+nx,y0+ny,.004)][::-1]);U.append([(0,0),(0,l/k),(.3/k,l/k),(.3/k,0)][::-1])
        if Q:
            Q=np.array(Q);N=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0])[:,2]<0;U=np.array(U);Q[N]=Q[N][:,::-1];U[N]=U[N][:,::-1];b.quads('g_tactile',Q,U)
        for a,x,y,r,z in t.get('i',[]):
            near=lv>1 and any(math.hypot(x-p[0],y-p[1])<70 for p in FOCUS);A=asset(a,2 if near else 1 if lv>1 else 0);c,s=math.cos(math.radians(r)),math.sin(math.radians(r))
            for m,(P,Uv) in A.items():P=np.stack([P[...,0]*c-P[...,1]*s+x,P[...,0]*s+P[...,1]*c+y,P[...,2]+z],-1);b.tris(m,P,Uv)
    for q in t['b']:                                       # earth banks
        P=T3(q['v'],q['t'],q['z']);N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);C=P.mean(1);south=(N[:,1]>0)&(C[:,1]<-308)&(C[:,1]>-345)&(C[:,0]>-40)&(C[:,0]<170);b.tris('g_lawn',P[~south],smooth=True,r=3.3);b.tris('g_litter',P[south],smooth=True,r=3.3)
    if lv>=0:
        for x,y,z,s,r,fl,tone,var in t.get('r',[]):
            v,f=rock(var,2 if lv>1 else 1 if lv>0 else 1);c,q=math.cos(math.radians(r)),math.sin(math.radians(r));p=np.c_[(v[:,0]*1.25*c-v[:,1]*.85*q)*s+x,(v[:,0]*1.25*q+v[:,1]*.85*c)*s+y,v[:,2]*s*fl+z];P=p[f];N=np.abs(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]));m=('g_concrete_smooth','g_granite','g_concrete')[tone];k=SIZE[m]
            i=N.argmax(1);U=np.where((i==2)[:,None,None],P[...,[0,1]],np.where((i==1)[:,None,None],P[...,[0,2]],P[...,[1,2]]))/k+var*.13;b.tris(m,P,U,smooth=False)
    O.append(b.build())
    if lv>0:
        b=M('kerb_'+key)
        for e in t['e']:kerb(b,e[0],np.array(e[1:]).reshape(-1,2),lv)
        O.append(b.build())
    b=M('water_'+key)
    for w in t['w']:
        b.tris('gr_pool' if w['k']=='pool' else 'water',T3(w['v'],w['t'],w['z']))
    W={};ch=[]
    for q in t.get('q',[]):
        k,ax,ay,bx,by,z0,z1,cp=q;m={'canal':'g_slate_path','conc':'g_concrete','pool':'gr_cyan'}[k];b.quads(m,[[(bx,by,z0),(ax,ay,z0),(ax,ay,z1),(bx,by,z1)]])
        if cp:
            if ch and ch[-1][0]==k and math.dist(ch[-1][1][-1],(ax,ay))<.002:ch[-1][1].append((bx,by))
            else:ch.append((k,[(ax,ay),(bx,by)]))
    if lv>=0:
        for k,c in ch:                                    # stone coping of the canal walls, on the land side
            if k=='pool':continue
            c=np.array(c)[::-1];sweep(b,c,[(0,-.02),(0,.22),(.38,.22),(.38,.0)] if lv>0 else [(0,-.02),(0,.22),(.38,.22),(.38,.0)],'g_pebble' if k=='canal' else 'g_concrete')
    for v in t['d']:                                       # bridge slab below the deck surface
        c=np.array(v).reshape(-1,2);n=len(c);e=np.roll(c,-1,0);z=lambda P,h:np.c_[P,np.full(len(P),h)];top=-.013 if lv>0 else -.002;b.quads('g_concrete',np.stack([z(c,-.55),z(e,-.55),z(e,top),z(c,top)],1));P=z(c,-.55);m=n//2;b.tris('g_concrete',[[P[0],P[i+1],P[i]] for i in range(1,n-1)] if n<5 else [q for i in range(m-1) for q in([P[i],P[n-1-i],P[i+1]],[P[i+1],P[n-1-i],P[n-2-i]])])
    O.append(b.build());return O
def ripple():
    for k in GRASS:                                       # no sheen on turf seen at a flat angle, else it differs from the blades
        q=bpy.data.materials.get(k)
        if q:q.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.06
    m=bpy.data.materials.get('water')
    if not m or m.get('ripple'):return
    m['ripple']=1;T=m.node_tree;N=T.nodes;b=N['Principled BSDF'];g=N.new('ShaderNodeNewGeometry');p=N.new('ShaderNodeMapping');p.inputs['Scale'].default_value=(1,1.7,1);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=3.2;n.inputs['Detail'].default_value=4;u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.10;u.inputs['Distance'].default_value=.05
    T.links.new(g.outputs['Position'],p.inputs[0]);T.links.new(p.outputs[0],n.inputs['Vector']);T.links.new(n.outputs[0],u.inputs['Height']);T.links.new(u.outputs[0],b.inputs['Normal'])
def mound(cx,cy,rx,ry,h,name,m='g_lawn'):
    """gentle grass mound over a flat lawn: z = .05 + h cos^2"""
    b=M(name);nr,na=(10,48) if LV>0 else (5,20);P=lambda i,j:(cx+rx*i/nr*math.cos(6.28318*j/na),cy+ry*i/nr*math.sin(6.28318*j/na),.045+h*math.cos(math.pi/2*i/nr)**2+(.006 if i<nr else -.01));T=[]
    for i in range(nr):
        for j in range(na):
            a,c,d,e=P(i,j),P(i+1,j),P(i+1,(j+1)%na),P(i,(j+1)%na);T.append((a,c,d))
            if i:T.append((a,d,e))
    b.tris(m,np.array(T,float),smooth=True) if 'smooth' in b.tris.__code__.co_varnames else b.tris(m,np.array(T,float));return b.build()
def build():
    G=json.load(open(ROOT+'/data/ground2.json'));TS=G['tile'];only=os.environ.get('G_ONLY');bx=os.environ.get('G_BOX');O=[]
    for key,t in G['tiles'].items():
        i,j=map(int,key.split('_'))
        if only and key not in only.split(','):continue
        if bx:
            x0,y0,x1,y1=map(float,bx.split(','))
            if (i+1)*TS<x0 or i*TS>x1 or (j+1)*TS<y0 or j*TS>y1:continue
        for q in('s','f','k','e','w','b','d'):t.setdefault(q,[])
        O+=tile(key,t,LV)
    x0,y0,x1,y1=G['ext'];F=6000;z=-.03;b=M('farland');X=[-F,x0,x1,F];Y=[-F,y0,y1,F]
    for i in range(3):
        for j in range(3):
            if (i,j)!=(1,1):b.quads('gr_far',[[(X[i],Y[j],z),(X[i+1],Y[j],z),(X[i+1],Y[j+1],z),(X[i],Y[j+1],z)]])
    O.append(b.build());O.append(mound(112,215,21,18,1.9,'ground_mound'));O=[o for o in O if o];ripple()
    if os.environ.get('Z_STAT'):
        D={}
        for o in O:k=o.name.split('_')[0];D[k]=D.get(k,0)+len(o.data.polygons)
        print('STAT ground LV',LV,D,sum(D.values()),flush=True)
    return O

# ------------------------------------------------------------------ grass blades for a camera at eye height (called by campus_scene after assembly)
GRASS=('g_lawn','g_lawn_dark')
def _patch(name,size,n,L,W,seed,weeds=0,over=.0,cols=((.128,.212,.042),(.098,.175,.030),(.160,.232,.055),(.200,.205,.085))):
    """size x size m of mown blades: bent strips of 3 points, per blade colour in a corner attribute; weeds = clover leaves and broad-leaf rosettes"""
    r=np.random.default_rng(seed);g=int(math.ceil(math.sqrt(n)));p=(np.stack(np.meshgrid(np.arange(g),np.arange(g)),-1).reshape(-1,2)[r.permutation(g*g)[:n]]+r.uniform(-.4,1.4,(n,2)))/g*size;p=np.mod(p,size)-size/2
    cl=np.sin(p[:,0]*9+seed)*np.sin(p[:,1]*8.3+seed*2);l=r.uniform(*L,n)*(1+.15*cl);w=r.uniform(*W,n);a=r.uniform(0,6.283,n);t=np.radians(np.abs(r.normal(24,20,n)).clip(2,78));d=np.c_[np.cos(a),np.sin(a)];q=np.c_[-d[:,1],d[:,0]]
    mid=np.c_[p+d*(l*.45*np.sin(t*.55))[:,None],l*.55*np.cos(t*.55)];tip=np.c_[p+d*(l*np.sin(t))[:,None],np.maximum(l*np.cos(t*1.1),.006)];z0=np.full(n,-.004);h=(w/2)[:,None]
    V=np.stack([np.c_[p-q*h,z0],np.c_[p+q*h,z0],np.c_[mid[:,:2]+q*h*.8,mid[:,2]],np.c_[mid[:,:2]-q*h*.8,mid[:,2]],tip],1).reshape(-1,3);k=np.arange(n)*5
    C=np.array(cols)[r.choice(4,n,p=(.42,.30,.22,.06))]*(1+.10*r.normal(0,1,n)+.10*cl)[:,None];C=np.clip(C,.01,.5)
    F=np.r_[np.stack([k,k+1,k+2],1),np.stack([k,k+2,k+3],1),np.stack([k+3,k+2,k+4],1)];CV=np.repeat(C,5,0);sh=np.tile([.42,.42,.9,.9,1.18],n);CV=CV*sh[:,None]
    if weeds:                                             # clover: trefoils of 3 round leaflets, white-ish mark left out; a few flat rosettes of broad leaves
        P=[];FF=[];CC=[];b=len(V)
        for _ in range(weeds):
            if r.random()<.72:
                c=r.uniform(-size/2,size/2,2);m=int(r.integers(14,34))
                for x,y in c+r.normal(0,.07,(m,2)):
                    z=r.uniform(.022,.045);a0=r.uniform(0,6.28);R=r.uniform(.007,.011);col=np.array((.060,.135,.030))*r.uniform(.8,1.25)
                    for j in range(3):
                        aa=a0+j*2.094;cx,cy=x+math.cos(aa)*R*.95,y+math.sin(aa)*R*.95;i=len(P)+b;tx,ty=r.normal(0,.35,2);P+=[(cx+R*math.cos(u*1.0472),cy+R*math.sin(u*1.0472),z+.003*math.cos(u*2.1)+R*(tx*math.cos(u*1.0472)+ty*math.sin(u*1.0472))) for u in range(6)];FF+=[(i,i+1,i+2),(i,i+2,i+3),(i,i+3,i+4),(i,i+4,i+5)];CC+=[col]*6
            else:
                x,y=r.uniform(-size/2,size/2,2);m=int(r.integers(6,10))
                for j in range(m):
                    aa=6.283*j/m+r.normal(0,.2);le=r.uniform(.045,.08);wi=r.uniform(.011,.017);e=np.array((math.cos(aa),math.sin(aa)));o=np.array((-e[1],e[0]));i=len(P)+b;c=np.array((x,y));col=np.array((.085,.150,.040))*r.uniform(.8,1.2)
                    P+=[(*c,.008),(*(c+e*le*.6-o*wi),.024),(*(c+e*le),.012),(*(c+e*le*.6+o*wi),.024)];FF+=[(i,i+1,i+2),(i,i+2,i+3)];CC+=[col]*4
        if P:V=np.r_[V,np.array(P)];F=np.r_[F,np.array(FF)];CV=np.r_[CV,np.array(CC)]
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel().astype('f4'));me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.ravel().astype('i4'));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(len(F),dtype='i4')*3)
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[CV,np.ones(len(CV))].ravel().astype('f4'));me.update();me.materials.append(_bladem());return bpy.data.objects.new(name,me)
def _bladem():
    m=bpy.data.materials.get('grass_blade')
    if m:return m
    m=bpy.data.materials.new('grass_blade');m.use_nodes=True;T=m.node_tree;N=T.nodes;N.clear();a=N.new('ShaderNodeVertexColor');a.layer_name='Col';d=N.new('ShaderNodeBsdfPrincipled');d.inputs['Roughness'].default_value=.75;d.inputs['Specular IOR Level'].default_value=.10
    t=N.new('ShaderNodeBsdfTranslucent');x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.28;o=N.new('ShaderNodeOutputMaterial');K=T.links.new;K(a.outputs[0],d.inputs['Base Color']);h=N.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=1.35;K(a.outputs[0],h.inputs['Color']);K(h.outputs[0],t.inputs['Color']);K(d.outputs[0],x.inputs[1]);K(t.outputs[0],x.inputs[2]);K(x.outputs[0],o.inputs['Surface']);return m
def _lawns(cam,R):
    """world triangles of all grass surfaces near the camera (ground tiles, banks beside the hall): (n,3,3)"""
    O=[];c=np.array(cam[:2])
    for o in bpy.data.objects:
        if o.type!='MESH' or not(o.name.startswith('ground_') or o.name.startswith('aud_bank')):continue
        me=o.data;ids=[i for i,m in enumerate(me.materials) if m and m.name.split('.')[0] in GRASS]
        if not ids:continue
        me.calc_loop_triangles();n=len(me.loop_triangles);v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);t=np.empty(n*3,'i4');me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);mi=np.empty(n,'i4');me.loop_triangles.foreach_get('material_index',mi)
        M=np.array(o.matrix_world);P=(v@M[:3,:3].T+M[:3,3])[t[np.isin(mi,ids)]];lo,hi=P[...,:2].min(1),P[...,:2].max(1);k=((lo<c+R)&(hi>c-R)).all(1);O.append(P[k])
    return np.concatenate(O) if O else np.zeros((0,3,3))
def _on(T,p):
    """height of the grass surface under points p, nan where there is none (points are sorted into the triangles by brute force in slices)"""
    z=np.full(len(p),np.nan)
    if not len(T) or not len(p):return z
    for a,b,c in T:
        lo=np.minimum(np.minimum(a,b),c);hi=np.maximum(np.maximum(a,b),c);k=np.nonzero((p[:,0]>=lo[0])&(p[:,0]<=hi[0])&(p[:,1]>=lo[1])&(p[:,1]<=hi[1]))[0]
        if not len(k):continue
        d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9:continue
        q=p[k]-a[:2];u=(q[:,0]*(c[1]-a[1])-q[:,1]*(c[0]-a[0]))/d;w=((b[0]-a[0])*q[:,1]-(b[1]-a[1])*q[:,0])/d;ok=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6);z[k[ok]]=a[2]+u[ok]*(b[2]-a[2])+w[ok]*(c[2]-a[2])
    return z
def blades(cam,radius=35):
    """short mown blades with a little clover and a few flat weeds on every lawn within `radius` of an eye-level camera; three rings, shorter and sparser outwards so that the edge does not show"""
    if cam[2]>14:return
    import scene as S
    r=np.random.default_rng(5);T=_lawns(cam,radius+1)
    if not len(T):return
    base=dict(near=[_patch(f'bl_n{i}',.5,1700,(.024,.046),(.0022,.0040),40+i,weeds=(0,1,0,2,0,1)[i],over=.02) for i in range(6)],mid=[_patch(f'bl_m{i}',.5,700,(.022,.042),(.0040,.0065),60+i,weeds=(0,0,1,0)[i],over=.03) for i in range(4)],
      far=[_patch(f'bl_f{i}',1.,1100,(.018,.036),(.007,.011),80+i,over=.05) for i in range(3)],edge=[_patch(f'bl_e{i}',.10,60,(.026,.056),(.0022,.0040),90+i,over=.0) for i in range(5)])
    def grid(st,r0,r1):
        n=int(r1/st)+2;x0,y0=[math.floor(v/st)*st for v in cam[:2]];g=np.stack(np.meshgrid(np.arange(-n,n+1),np.arange(-n,n+1)),-1).reshape(-1,2)*st+[x0+st/2,y0+st/2];d=np.hypot(*(g-np.array(cam[:2])).T);return g[(d>=r0)&(d<r1)]
    def full(g,st):
        """cells whose centre and corners lie on grass"""
        h=st/2;z=_on(T,g);ok=~np.isnan(z);cn=np.ones(len(g),bool)
        for e in((-h,-h),(h,-h),(h,h),(-h,h),(h,0),(-h,0),(0,h),(0,-h)):cn&=~np.isnan(_on(T,g+np.array(e)))
        return z,ok&cn,~cn
    n=0
    for k,st,r0,r1,sub in(('near',.5,0,11,1),('mid',.5,11,21,1),('far',1.,21,radius+3,0)):
        g=grid(st,r0,r1);z,ok,part=full(g,st)
        if k=='far':ok&=r.random(len(g))>np.clip((np.hypot(*(g-np.array(cam[:2])).T)-21)/(radius-18),0,1)**.8
        q=g[ok];m=len(q)
        if m:s=np.ones(m);S.scatter('grass_'+k,np.c_[q,z[ok],(r.integers(0,4,m)*math.pi/2 if k!='far' else r.uniform(0,6.283,m)),s,r.integers(0,len(base[k]),m)],base[k]);n+=m
        if part.any():                                    # border cells in tufts of 10 cm, for the irregular fringe over the kerb
            c=g[part];nn=int(round(st/.1)) if sub else 4;w=st/nn;e=(np.stack(np.meshgrid(np.arange(nn),np.arange(nn)),-1).reshape(-1,2)+.5)*w-st/2;p=(c[:,None]+e[None]).reshape(-1,2)+r.uniform(-.02,.02,(len(c)*nn*nn,2));zz=_on(T,p);p,zz=p[~np.isnan(zz)],zz[~np.isnan(zz)]
            if len(p):S.scatter('grass_edge_'+k,np.c_[p,zz,r.uniform(0,6.283,len(p)),r.uniform(.85,1.2,len(p))*(1 if sub else 1.6),r.integers(0,5,len(p))],[o if i==0 and False else bpy.data.objects.new(o.name+'_'+k,o.data) for i,o in enumerate(base['edge'])]);n+=len(p)
    print('grass patches',n,'triangles of lawn',len(T),flush=True)
