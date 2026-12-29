"""Mesh kit: every building is written in metres in its own frame, faces are grouped by material, UVs are in metres / texture size."""
import bpy, math, os
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'));TEX=ROOT+'/tex/'
SIZE=dict(redbrick=2,orangebrick=2,greybrick=2,marble=4,stucco=4,granite=4,grass=3,paving=3.2,sidewalk=2,asphalt=4,soil=3,bark=1,copper=4,tile_orange=2.6,tile_red=2.5,tile_brown=2.5,tile_grey=2.4)
# name: (texture or None, tint, roughness override, metallic, normal strength)
PLAIN=dict(glass=((.018,.024,.030),.04,0),frame_dark=((.022,.026,.028),.45,0),frame_green=((.018,.040,.038),.4,0),frame_red=((.055,.016,.014),.4,0),frame_white=((.62,.61,.57),.5,0),
  bronze=((.030,.026,.024),.42,.35),iron=((.015,.016,.018),.5,.2),white=((.72,.71,.68),.5,0),globe=((.90,.87,.78),.25,0),redpaint=((.28,.045,.03),.5,0),wood_eave=((.13,.10,.06),.7,0),wood_dark=((.05,.032,.022),.6,0),
  gold=((.55,.36,.08),.35,.6),flagred=((.55,.02,.02),.7,0),blue=((.03,.10,.32),.4,0),ink=((.012,.012,.012),.6,0),water=((.012,.022,.016),.03,0),lattice=((.09,.022,.016),.55,0),yellow=((.62,.38,.03),.5,0),steel=((.5,.5,.5),.35,.8),rubber=((.02,.02,.02),.7,0),curtain=((.42,.40,.35),.9,0))
_m={}
def mat(name):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];_m[name]=m
    if name in PLAIN:
        c,r,me=PLAIN[name];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me
        if name=='globe': b.inputs['Emission Color'].default_value=(1,.95,.8,1);b.inputs['Emission Strength'].default_value=.25
        return m
    tex=name.split('@')[0]
    def img(s,nc):
        n=nt.nodes.new('ShaderNodeTexImage');ext='png' if s=='n' else 'jpg';n.image=bpy.data.images.load(f'{TEX}{tex}_{s}.{ext}',check_existing=True)
        if nc:n.image.colorspace_settings.name='Non-Color'
        return n
    c=img('c',0);nt.links.new(c.outputs[0],b.inputs['Base Color'])
    # large scale weathering keeps big walls from looking tiled (Cycles only; the web build has its own version)
    if tex not in('bark',):
        geo=nt.nodes.new('ShaderNodeNewGeometry');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.22 if tex=='grass' else .35;no.inputs['Detail'].default_value=6;no.inputs['Roughness'].default_value=.62
        mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,.45);nt.links.new(geo.outputs['Position'],mp.inputs[0]);nt.links.new(mp.outputs[0],no.inputs['Vector'])
        r=nt.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.72;r.inputs[3].default_value=.74 if tex!='grass' else .8;r.inputs[4].default_value=1.12
        nt.links.new(no.outputs[0],r.inputs[0]);mx=nt.nodes.new('ShaderNodeVectorMath');mx.operation='SCALE';nt.links.new(c.outputs[0],mx.inputs[0]);nt.links.new(r.outputs[0],mx.inputs['Scale']);nt.links.new(mx.outputs[0],b.inputs['Base Color'])
    n=img('n',1);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=1;nt.links.new(n.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    r=img('r',1);nt.links.new(r.outputs[0],b.inputs['Roughness'])
    return m
class B:
    """polygon soup builder"""
    def __init__(s,name): s.name=name;s.v=[];s.f=[];s.m=[];s.uv=[];s.sm=[];s.mats=[];s.M=[Matrix()]
    def push(s,M): s.M.append(s.M[-1]@M)
    def pop(s): s.M.pop()
    def at(s,x=0,y=0,z=0,r=0): s.push(Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Z'));return s
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def face(s,pts,mat_,uv=None,smooth=False):
        pts=[V(p) for p in pts]
        if uv is None:
            n=V((0,0,0))
            for i in range(len(pts)):
                a,b=pts[i],pts[(i+1)%len(pts)];n+=V(((a.y-b.y)*(a.z+b.z),(a.z-b.z)*(a.x+b.x),(a.x-b.x)*(a.y+b.y)))
            if n.length<1e-12: return
            n.normalize();k=SIZE.get(mat_.split('@')[0],1)
            if abs(n.z)>.97: uv=[(p.x/k,p.y/k) for p in pts]
            else:
                t=V((-n.y,n.x,0)).normalized();b=n.cross(t);uv=[(p.dot(t)/k,(p.z/k if abs(n.z)<.05 else p.dot(b)/k)) for p in pts]
        i0=len(s.v);M=s.M[-1];s.v+=[tuple(M@p) for p in pts];s.f.append(tuple(range(i0,i0+len(pts))));s.uv.append(uv);s.sm.append(smooth)
        if mat_ not in s.mats:s.mats.append(mat_)
        s.m.append(s.mats.index(mat_))
    def box(s,x0,x1,y0,y1,z0,z1,m,skip=''):
        if x1<x0:x0,x1=x1,x0
        if y1<y0:y0,y1=y1,y0
        a,b,c,d,e,f,g,h=(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)
        for k,q in dict(b=(d,c,b,a),t=(e,f,g,h),s=(a,b,f,e),e=(b,c,g,f),n=(c,d,h,g),w=(d,a,e,h)).items():
            if k not in skip:s.face(q,m)
    def prism(s,poly,z0,z1,m,top=True,bottom=False,mt=None):
        """poly CCW list of (x,y)"""
        n=len(poly)
        for i in range(n):
            a,b=poly[i],poly[(i+1)%n];s.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],m)
        if top:s.fill([(*p,z1) for p in poly],mt or m)
        if bottom:s.fill([(*p,z0) for p in poly][::-1],m)
    def fill(s,pts,m,holes=()):
        L=[[V(p) for p in pts]]+[[V(p) for p in h] for h in holes];A=[p for l in L for p in l]
        n=V((0,0,0))
        for i in range(len(L[0])):
            a,b=L[0][i],L[0][(i+1)%len(L[0])];n+=a.cross(b)
        for t in tessellate_polygon(L):
            q=[A[i] for i in t]
            if (q[1]-q[0]).cross(q[2]-q[0]).dot(n)<0:q=q[::-1]
            s.face(q,m)
    def xz(s,poly,y0,y1,m,holes=(),ms=None):
        """shape in the x-z plane (CCW seen from the front, -y), extruded y0(front)->y1(back)"""
        s.fill([(x,y0,z) for x,z in poly],m,[[(x,y0,z) for x,z in h] for h in holes]);s.fill([(x,y1,z) for x,z in poly][::-1],m,[[(x,y1,z) for x,z in h] for h in holes])
        for k,L in enumerate([poly,*holes]):
            for i in range(len(L)):
                a,b=L[i],L[(i+1)%len(L)]
                q=[(a[0],y1,a[1]),(b[0],y1,b[1]),(b[0],y0,b[1]),(a[0],y0,a[1])]
                s.face(q if k==0 else q[::-1],ms or m)
    def lathe(s,prof,m,seg=32,cx=0,cy=0,a0=0,a1=360,flute=None,smooth=True,uvr=None):
        """prof: [(r,z)] bottom->top"""
        k=SIZE.get(m.split('@')[0],1);full=abs(a1-a0-360)<1e-6
        def P(r,z,j):
            t=math.radians(a0+(a1-a0)*j/seg)
            if flute and r>.01:r=r*(1-flute[1]*abs(math.sin(flute[0]*t/2))**.5)
            return (cx+r*math.cos(t),cy+r*math.sin(t),z)
        L=0
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            d=math.hypot(r1-r0,z1-z0);R=uvr or max(r0,r1);
            for j in range(seg):
                u0,u1=[math.radians((a1-a0)*q/seg)*R/k for q in(j,j+1)]
                q=[P(r0,z0,j),P(r0,z0,j+1),P(r1,z1,j+1),P(r1,z1,j)];uv=[(u0,L/k),(u1,L/k),(u1,(L+d)/k),(u0,(L+d)/k)]
                if r1<1e-5:q,uv=q[:3],uv[:3]
                elif r0<1e-5:q,uv=[q[0],q[2],q[3]],[uv[0],uv[2],uv[3]]
                s.face(q,m,uv,smooth and abs(r1-r0)<3*d and d>1e-6)
            L+=d
    def cyl(s,r,z0,z1,m,cx=0,cy=0,seg=16,cap=True): s.lathe([(r,z0),(r,z1)]+([(0,z1)] if cap else []),m,seg,cx,cy)
    def ball(s,r,x,y,z,m,seg=16):
        s.lathe([(r*math.sin(math.pi*i/seg),z-r*math.cos(math.pi*i/seg)) for i in range(seg+1)],m,seg,x,y)
    def tube(s,a,b,r,m,seg=8,r2=None):
        a,b=V(a),V(b);d=(b-a);q=d.to_track_quat('Z','Y').to_matrix().to_4x4();s.push(Matrix.Translation(a)@q);s.lathe([(0,0),(r,0),(r2 or r,d.length),(0,d.length)],m,seg);s.pop()
    def sweep(s,path,prof,m,closed=False,z=0):
        """prof [(out,z)] swept along path (x,y); 'out' is to the right of travel. Mitred corners. Closed CCW path -> outwards."""
        P=[V((p[0],p[1])) for p in path];n=len(P);O=[]
        for i in range(n):
            def nd(a,b): d=(b-a).normalized();return V((d.y,-d.x))
            pr=nd(P[i-1],P[i]) if closed or i>0 else None;nx=nd(P[i],P[(i+1)%n]) if closed or i<n-1 else None
            a=pr or nx;b=nx or pr;c=(a+b);c=c/max(c.length_squared,1e-6)*2 if c.length>1e-3 else a;O.append(c)
        k=SIZE.get(m.split('@')[0],1);S=0
        for i in range(n if closed else n-1):
            j=(i+1)%n;l=(P[j]-P[i]).length;L=0
            for (o0,z0),(o1,z1) in zip(prof,prof[1:]):
                d=math.hypot(o1-o0,z1-z0)
                if d<1e-6: continue
                f=lambda q,o,h:(P[q].x+O[q].x*o,P[q].y+O[q].y*o,z+h)
                s.face([f(i,o0,z0),f(j,o0,z0),f(j,o1,z1),f(i,o1,z1)],m,[(S/k,L/k),((S+l)/k,L/k),((S+l)/k,(L+d)/k),(S/k,(L+d)/k)]);L+=d
            S+=l
        if not closed:
            for q,rev in((0,0),(n-1,1)):
                pts=[(P[q].x+O[q].x*o,P[q].y+O[q].y*o,z+h) for o,h in prof]
                try:s.fill(pts if rev else pts[::-1],m)
                except Exception:pass
    def build(s,loc=(0,0,0),rot=0,merge=True,shade=30):
        me=bpy.data.meshes.new(s.name);me.from_pydata(s.v,[],s.f)
        for m in s.mats:me.materials.append(mat(m))
        me.polygons.foreach_set('material_index',s.m);me.polygons.foreach_set('use_smooth',s.sm)
        ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',[c for f in s.uv for p in f for c in p]);me.validate();me.update()
        o=bpy.data.objects.new(s.name,me);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler.z=math.radians(rot)
        import bmesh
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004);bm.to_mesh(me);bm.free()
        return o
def arch(x0,x1,z0,zs,n=14,rise=None):
    """opening outline: rect to spring zs then arch (semicircle, or segmental with given rise)"""
    c=(x0+x1)/2;w=(x1-x0)/2;h=w if rise is None else rise
    if rise is None or rise>=w-1e-6: top=[(c+w*math.cos(math.pi*i/n),zs+h*math.sin(math.pi*i/n)) for i in range(n+1)]
    else:
        R=(w*w+h*h)/(2*h);a=math.asin(w/R);top=[(c+R*math.sin(a-2*a*i/n),zs+h-R+R*math.cos(a-2*a*i/n)) for i in range(n+1)]
    return [(x0,z0),(x1,z0)]+top
def rect(x0,x1,z0,z1): return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def window(b,out,y,fm,cols,rows,fw=.07,bar=.028,dep=.07,glass='glass',rail=None,curtain=0):
    """glazing for an opening outline 'out' (CCW, first two points are the sill) at depth y (front of frame)"""
    x0,x1=min(p[0] for p in out),max(p[0] for p in out);z0,z1=min(p[1] for p in out),max(p[1] for p in out);cx=(x0+x1)/2;cz=(z0+z1)/2
    sx=1-2*fw/(x1-x0);sz=1-2*fw/(z1-z0);inn=[(cx+(x-cx)*sx,cz+(z-cz)*sz) for x,z in out]
    b.fill([(x,y,z) for x,z in out],fm,[[(x,y,z) for x,z in inn]])
    for i in range(len(inn)):
        p,q=inn[i],inn[(i+1)%len(inn)];b.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y+dep,q[1]),(p[0],y+dep,p[1])],fm)
    b.fill([(x,y+dep*.75,z) for x,z in inn],glass)
    def topz(x):
        L=[]
        for i in range(len(inn)):
            p,q=inn[i],inn[(i+1)%len(inn)]
            if min(p[0],q[0])-1e-9<=x<=max(p[0],q[0])+1e-9 and abs(p[0]-q[0])>1e-9:L.append(p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0]))
        return max(L) if L else z1
    def spanx(z):
        L=[]
        for i in range(len(inn)):
            p,q=inn[i],inn[(i+1)%len(inn)]
            if min(p[1],q[1])-1e-9<=z<=max(p[1],q[1])+1e-9 and abs(p[1]-q[1])>1e-9:L.append(p[0]+(q[0]-p[0])*(z-p[1])/(q[1]-p[1]))
        return (min(L),max(L)) if L else (x0,x1)
    a0,a1=x0+fw,x1-fw;c0,c1=z0+fw,z1-fw
    for i in range(1,cols):
        x=a0+(a1-a0)*i/cols;b.box(x-bar/2,x+bar/2,y+.012,y+dep,c0,topz(x),fm,'nbt')
    for j in range(1,rows):
        z=c0+(c1-c0)*j/rows;l,r=spanx(z);w=bar*(2.1 if rail and j in rail else 1);b.box(l,r,y+(.0 if rail and j in rail else .014),y+dep,z-w/2,z+w/2,fm,'nwe')
def wall(b,x0,x1,z0,z1,m,ops,y=0,rev=.22,rm=None,poly=None):
    """front wall facing -y with openings (outlines); adds reveals"""
    out=poly or rect(x0,x1,z0,z1);b.fill([(x,y,z) for x,z in out],m,[[(x,y,z) for x,z in o] for o in ops])
    for o in ops:
        for i in range(len(o)):
            p,q=o[i],o[(i+1)%len(o)];b.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y+rev,q[1]),(p[0],y+rev,p[1])],rm or m)
def hip(b,x0,x1,y0,y1,z,h,m,over=.0,ends='hh',thick=.12,em='wood_eave',ridge=None):
    """hip/gable roof over a rectangle; ridge along the long side. ends: h(ip) or g(able) for low/high end"""
    x0-=over;x1+=over;y0-=over;y1+=over;L=x1-x0>=y1-y0
    if L: c=(y0+y1)/2;d=(y1-y0)/2;p=(x0+(d if ends[0]=='h' else 0),c,z+h);q=(x1-(d if ends[1]=='h' else 0),c,z+h)
    else: c=(x0+x1)/2;d=(x1-x0)/2;p=(c,y0+(d if ends[0]=='h' else 0),z+h);q=(c,y1-(d if ends[1]=='h' else 0),z+h)
    A,Bb,C_,D=(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)
    if L:F=[[A,Bb,q,p],[C_,D,p,q],[D,A,p],[Bb,C_,q]]
    else:F=[[Bb,C_,q,p],[D,A,p,q],[A,Bb,p],[C_,D,q]]
    for f in F:b.face(f,m)
    if thick:
        for a,c2 in((A,Bb),(Bb,C_),(C_,D),(D,A)):b.face([(a[0],a[1],z-thick),(c2[0],c2[1],z-thick),c2,a],em)
        b.face([(D[0],D[1],z-thick),(C_[0],C_[1],z-thick),(Bb[0],Bb[1],z-thick),(A[0],A[1],z-thick)],em)
    # ridge and hip caps
    r=ridge or .11
    for a,c2 in [(p,q)]+[(e,p if (e in(A,D) if L else e in(A,Bb)) else q) for e in(A,Bb,C_,D)]:
        if (V(a)-V(c2)).length>.3:b.tube(V(a)+V((0,0,.02)),V(c2)+V((0,0,.02)),r,m,6)
