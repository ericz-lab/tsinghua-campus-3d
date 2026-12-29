"""Shared parts of sc_angel / sc_graduation / sc_fenjin: ready triangles, sheets (wings, cloth, boards), the purple name plate."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sckit import *
from sc_anatomy import Body,foot,clay,pits,bite
class Tri(Hard):
    """ready flat-shaded triangles for the near level (P n x 3 x 3, colours n x 3 linear); far = kit.B builder with the simple form for the far level"""
    def __init__(s,P,C,far,col=None):s.P3=np.asarray(P,float);s.C3=np.asarray(C,float);super().__init__(far,col)
    def tris(s):
        n=np.cross(s.P3[:,1]-s.P3[:,0],s.P3[:,2]-s.P3[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-11;return s.P3[k],(n/np.maximum(l,1e-14)[:,None])[k],s.C3[k]
def quota(M,n):
    """give this part n of the near triangles (use with save(near=sum of quotas))"""
    M.q=n;M.share=n/np.linalg.norm(np.cross(M.P[M.F[:,1]]-M.P[M.F[:,0]],M.P[M.F[:,2]]-M.P[M.F[:,0]]),axis=1).sum();return M
def near_(parts):return sum(getattr(m,'q',0) for m in parts)
def grid(X,close_u=False,close_v=False,flip=False):
    """mesh of a point grid nu x nv x 3"""
    nu,nv=X.shape[:2];I=np.arange(nu*nv).reshape(nu,nv);a=np.concatenate([I,I[:1]]) if close_u else I;a=np.concatenate([a,a[:,:1]],1) if close_v else a;q=np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]],-1).reshape(-1,4);F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);return Mesh(X.reshape(-1,3),F[:,::-1] if flip else F)
def pieces(f,lo,hi,h,balls_,h2=.0028,gap=.010):
    """main mesh of field f without the balls [(centre,radius)..] plus one finer mesh per ball (heads, hands, feet get their own triangles); they overlap by gap"""
    B_=[(np.asarray(c,float),r) for c,r in balls_]
    def m(P):
        d=f(P)
        for c,r in B_:
            if not far(P,c,r+.05):d=np.maximum(d,r-gap-ln(P-A(*c)))
        return d
    o=[sculpt(m,lo,hi,h)]
    for c,r in B_:o.append(sculpt(lambda P:np.maximum(f(P),ln(P-A(*c))-r),c-r,c+r,h2))
    return o
def lerp(t,K,V_):
    V_=np.asarray(V_,float);return np.interp(t,K,V_) if V_.ndim==1 else np.stack([np.interp(t,K,V_[:,i]) for i in range(V_.shape[1])],-1)
def cr(N,n,at=None):
    """Catmull-Rom through nodes; at = node positions 0..len-1 for every sample"""
    N=np.asarray(N,float);p=np.vstack([2*N[0]-N[1],N,2*N[-1]-N[-2]]);m=len(N)-1;t=np.linspace(0,m,n) if at is None else np.asarray(at,float);t=np.clip(t,0,m-1e-9);i=t.astype(int);u=(t-i)[...,None];a,b,c,d=p[i],p[i+1],p[i+2],p[i+3];return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
def rip(P,wl,seed,warp=1.6,ax=(0,0,1),sharp=1.5):
    """crisp wavy cloth ripples across ax: 0 in the hollows, 1 on the crests"""
    s=np.asarray(P,np.float32)@A(*unit(ax));n=Noise(seed,.16)(P)*warp+Noise(seed+1,.06)(P)*warp*.35;return (1-np.abs(np.sin(s*math.pi/wl+n)))**sharp
_GL={}
def lab(b,t,x,z,h,m,y=-.003,step=1.08,al=0,font='/System/Library/Fonts/Hiragino Sans GB.ttc',ang=.35):
    """small lettering with few triangles (nearly straight outline points dissolved), about 29 per character; al 0 centred, -1 starts at x, 1 ends at x"""
    import bmesh,a_monuments as MO
    font=MO.FONT.get(font,font);w=h*step;x0=x-(w*(len(t)-1)/2 if al==0 else -h/2 if al<0 else w*(len(t)-1)+h/2)
    for i,ch in enumerate(t):
        if ch in' \u3000':continue
        k=(ch,font)
        if k not in _GL:
            if 0xE000<=ord(ch)<0xE200:P,F,_=MO.worn_glyph(ord(ch));_GL[k]=(P*.8,F)
            else:
                c=bpy.data.curves.new('t','FONT');c.body=ch;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=1;c.resolution_u=1;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o);q=bmesh.new();q.from_mesh(me);bmesh.ops.remove_doubles(q,verts=q.verts,dist=.012);bmesh.ops.dissolve_limit(q,angle_limit=ang,verts=q.verts,edges=q.edges);bmesh.ops.triangulate(q,faces=q.faces);q.verts.index_update();P=np.array([v.co[:2] for v in q.verts],float).reshape(-1,2);F=np.array([[v.index for v in f.verts] for f in q.faces],int).reshape(-1,3);bpy.data.objects.remove(o);q.free();wide=ord(ch)>0x2e80;P=P-[P[:,0].min()*.5+P[:,0].max()*.5 if not(wide and ch in'，。：；、') else .5,.38]
                e=P[F];A_=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);F[A_<0]=F[A_<0][:,::-1];_GL[k]=(P,F)
        P,F=_GL[k]
        if len(F):MO.tri(b,np.c_[P[:,0]*h+x0+i*w,np.full(len(P),y),P[:,1]*h+z],F,m,False)
def nameplate(x,y,r,rows,w=.50,d=.34,h0=.26,h1=.40,logo='清华大学'):
    """grey stone block with the sloping purple plate. rows: (text, x, line z 0..1 down, height, font)"""
    b=B('plate');import a_monuments as MO;from mathutils import Matrix;MO.L=2
    b.push(Matrix.Translation((x,y,0))@Matrix.Rotation(rad(r),4,'Z'));e=w/2;K=[(-e,-d/2,0),(e,-d/2,0),(e,d/2,0),(-e,d/2,0)];T=[(-e,-d/2,h0),(e,-d/2,h0),(e,d/2,h1),(-e,d/2,h1)]
    for i in range(4):j=(i+1)%4;b.face([K[i],K[j],T[j],T[i]],'ps')
    b.face(T,'ps');L_=math.hypot(d,h1-h0);an=math.atan2(h1-h0,d)
    b.push(Matrix.Translation((0,-d/2,h0))@Matrix.Rotation(an-math.pi/2,4,'X'))   # now x right, z up along the slope, -y out of the face
    g=.018;b.box(-e+g,e-g,-.010,0,g,L_-g,'pp','b');q=.030
    for x0,x1,z0,z1 in((-e+q,e-q,q,q+.0025),(-e+q,e-q,L_-q-.0025,L_-q),(-e+q,-e+q+.0025,q,L_-q),(e-q-.0025,e-q,q,L_-q)):b.face([(x0,-.0106,z0),(x1,-.0106,z0),(x1,-.0106,z1),(x0,-.0106,z1)],'pl')
    zt=L_-.062   # white gate emblem of the university, then its name
    b.fill([(-.085+.024*math.cos(t),-.0112,zt-.010+.022*math.sin(t)) for t in np.linspace(0,math.pi,11)],'pt')
    for s in(-1,1):b.face([(-.085+s*.013,-.0112,zt-.018),(-.085+s*.031,-.0112,zt-.018),(-.085+s*.031,-.0112,zt+.004),(-.085+s*.013,-.0112,zt+.004)][::s],'pt')
    for t,x_,zz,h,f in rows:
        lab(b,t,x_,L_*(1-zz),h,'pt',-.0114,1.06,-1,f)
    b.pop();b.pop();return Hard(b,dict(ps='79837c',pp='8a3f9a',pl='c9a5d6',pt='eadcf0'),.12)
