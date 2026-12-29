"""二校门 (Second Gate). Frame: x along the front, front = -y, ground z=0, centre plane of the gate y=0.
Sizes come from a three-photo camera solve (ref gate05, gate03, gate02) scaled to a total width of 13.3 m; the rear follows gate14."""
from kit import *
import numpy as np
PLACE=(0.5,-304,4)
PLAIN.setdefault('tablet',((.78,.78,.76),.28,0));PLAIN.setdefault('calligraphy',((.004,.004,.005),.8,0));PLAIN.setdefault('sealred',((.36,.035,.025),.55,0));PLAIN.setdefault('polegrey',((.20,.22,.26),.45,.2))
W='stucco@white';G='g_granite';SIZE[G]=3;K='w_brick_gate';SIZE[K]=2
PITCH=.4565;Z0=.87          # rustication: band pitch and first joint
JO=1.62;ZS=4.03;R=1.62      # main arch: half opening, spring line, radius
YW,YP,YWG,YPR=.22,.33,.20,.40 # half depths: white arch wall, brick pier, wing wall, wing pier
YB,YBR=.95,.62              # front of the brick block over the columns; same over the rear pilasters

# ---------------------------------------------------------------- traced inscriptions
_tr={}
def _trace(png,step=2,tol=.4):
    """contours of the ink and the seal colour in an RGBA png -> {'ink':[(outer,[holes])],..}, coordinates 0..1 (x right, z up)"""
    if png in _tr:return _tr[png]
    im=bpy.data.images.load(png if os.path.isabs(png) else TEX+png,check_existing=True);w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)
    h2,w2=h//step,w//step;a=a[:h2*step,:w2*step].reshape(h2,step,w2,step,4).mean((1,3));out={}
    T={1:[(0,3)],2:[(1,0)],3:[(1,3)],4:[(2,1)],5:[(0,3),(2,1)],6:[(2,0)],7:[(2,3)],8:[(3,2)],9:[(0,2)],10:[(1,0),(3,2)],11:[(1,2)],12:[(3,1)],13:[(0,1)],14:[(3,0)]}
    for key,sel in(('ink',a[...,0]<.25),('sealred',a[...,0]>=.25)):
        # colour is stored straight, so soft edge pixels keep their class; grow the class a little to keep full edges
        g=np.pad(a[...,3]*sel,2);b=g>.5;c=b[:-1,:-1]*1+b[:-1,1:]*2+b[1:,1:]*4+b[1:,:-1]*8;nxt={}
        def P(i,j,e):
            (r0,c0),(r1,c1)={0:((i,j),(i,j+1)),1:((i,j+1),(i+1,j+1)),2:((i+1,j),(i+1,j+1)),3:((i,j),(i+1,j))}[e]
            u,v=g[r0,c0],g[r1,c1];t=(.5-u)/(v-u) if abs(v-u)>1e-6 else .5;return (c0+(c1-c0)*t,r0+(r1-r0)*t)
        E=lambda i,j,e:{0:(i,j,0),1:(i,j+1,1),2:(i+1,j,0),3:(i,j,1)}[e];pt={}
        for i,j in zip(*np.nonzero((c>0)&(c<15))):
            for s,e in T[int(c[i,j])]:
                A,Z=E(i,j,s),E(i,j,e);nxt[A]=Z;pt[A]=P(i,j,s);pt[Z]=P(i,j,e)
        loops=[]
        while nxt:
            s,n=nxt.popitem();L=[pt[s]]
            while n!=s and n in nxt:L.append(pt[n]);n=nxt.pop(n)
            if len(L)>8:loops.append(np.array(L))
        def dp(L):
            keep={0,len(L)-1};st=[(0,len(L)-1)]
            while st:
                i,j=st.pop()
                if j-i<2:continue
                d=L[j]-L[i];q=L[i+1:j]-L[i];l=math.hypot(*d);e=np.abs(q[:,0]*d[1]-q[:,1]*d[0])/l if l>1e-9 else np.hypot(q[:,0],q[:,1]);k=int(e.argmax())
                if e[k]>tol:keep.add(i+1+k);st+=[(i,i+1+k),(i+1+k,j)]
            return L[sorted(keep)]
        S=[]
        for L in loops:
            k=int(np.hypot(*(L-L[0]).T).argmax());q=np.concatenate([dp(L[:k+1])[:-1],dp(np.concatenate([L[k:],L[:1]]))[:-1]])
            if len(q)<3:continue
            x,y=q.T;ar=.5*float((x*np.roll(y,-1)-np.roll(x,-1)*y).sum())
            if abs(ar)>6:S.append((ar,q))
        def inside(p,q):
            x,y=q.T;x2,y2=np.roll(x,-1),np.roll(y,-1);m=(y>p[1])!=(y2>p[1]);return bool((m&(p[0]<(x2-x)*(p[1]-y)/np.where(y2==y,1e-9,y2-y)+x)).sum()%2)
        O=[(ar,q,[]) for ar,q in S if ar>0]
        for ar,q in S:
            if ar<0:
                c2=[o for o in O if o[0]>-ar and inside(q[0],o[1])]
                if c2:min(c2,key=lambda o:o[0])[2].append(q)
        f=lambda q:[((x-1.5)/w2,(y-1.5)/h2) for x,y in q];out[key]=[(f(q),[f(k) for k in H]) for _,q,H in O]
    _tr[png]=out;return out
def inscription(b,png,x0,x1,z0,z1,y,depth=.008):
    """Traced calligraphy as raised strokes. b: a kit builder (faces are added to it) or a name (own object is built and returned).
    png: file in tex/ ('ins_gate.png', 'ins_xuetang.png'); it covers the marble slabs x0..x1, z0..z1 whose front face is at y (facing -y).
    Aspect ratios (w/h): ins_gate 5.48, ins_xuetang 7.90."""
    own=isinstance(b,str);bb=B(b) if own else b;S=lambda L:[(x0+(x1-x0)*u,z0+(z1-z0)*v) for u,v in L]
    for m,L in _trace(png).items():
        d=depth if m=='ink' else depth*.35
        for o,H in L:
            o=S(o);H=[S(k) for k in H];mm='calligraphy' if m=='ink' else m;bb.fill([(x,y-d,z) for x,z in o],mm,[[(x,y-d,z) for x,z in k] for k in H])
            for q in[o,*H]:
                for i in range(len(q)):
                    p,r=q[i],q[(i+1)%len(q)];bb.face([(p[0],y,p[1]),(r[0],y,r[1]),(r[0],y-d,r[1]),(p[0],y-d,p[1])],mm)
    if own:_paint()
    return bb.build() if own else bb

# ---------------------------------------------------------------- helpers
def white():
    """whitewashed render: the stucco texture lifted to the paint colour of the photos (Cycles; the web build falls back to 'stucco')"""
    import kit
    if W in kit._m:return
    m=mat(W);nt=m.node_tree;p=nt.nodes['Principled BSDF'];l=p.inputs['Base Color'].links[0];s=l.from_socket
    N=lambda t,**k:[n:=nt.nodes.new('ShaderNode'+t),[setattr(n,a,v) for a,v in k.items()]][0];L=nt.links.new
    x=N('Mix',data_type='RGBA');x.inputs[0].default_value=.55;x.inputs[7].default_value=(.72,.72,.70,1);L(s,x.inputs[6])
    # rain streaks: strongest on the cornice and the attic, as in gate05/gate17; a little dirt in the corners
    g=N('NewGeometry');mp=N('Mapping');mp.inputs['Scale'].default_value=(9,9,.5);no=N('TexNoise');no.inputs['Scale'].default_value=1;no.inputs['Detail'].default_value=5;no.inputs['Roughness'].default_value=.65;L(g.outputs['Position'],mp.inputs[0]);L(mp.outputs[0],no.inputs['Vector'])
    st=N('MapRange');[setattr(st.inputs[i],'default_value',v) for i,v in((1,.50),(2,.74),(3,0),(4,1))];L(no.outputs[0],st.inputs[0])
    xyz=N('SeparateXYZ');L(g.outputs['Position'],xyz.inputs[0]);z=N('ValToRGB');z.color_ramp.elements[0].position=.0;z.color_ramp.elements[0].color=(.10,)*3+(1,);z.color_ramp.elements[1].position=1;z.color_ramp.elements[1].color=(.38,)*3+(1,)
    for pos,v in((.70,.10),(.725,.5),(.772,.62),(.782,.30)):e=z.color_ramp.elements.new(pos);e.color=(v,v,v,1)
    dv=N('Math',operation='DIVIDE');dv.inputs[1].default_value=10;L(xyz.outputs[2],dv.inputs[0]);L(dv.outputs[0],z.inputs[0])
    mu=N('Math',operation='MULTIPLY');L(st.outputs[0],mu.inputs[0]);L(z.outputs[0],mu.inputs[1])
    d=N('Mix',data_type='RGBA');d.inputs[7].default_value=(.36,.32,.24,1);L(mu.outputs[0],d.inputs[0]);L(x.outputs[2],d.inputs[6])
    ao=N('AmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.10;ar=N('MapRange');[setattr(ar.inputs[i],'default_value',v) for i,v in((1,.25),(2,.85),(3,.68),(4,1))];L(ao.outputs['AO'],ar.inputs[0])
    sc=N('VectorMath',operation='SCALE');L(d.outputs[2],sc.inputs[0]);L(ar.outputs[0],sc.inputs['Scale']);L(sc.outputs[0],p.inputs['Base Color'])
def _paint():
    """flat black paint, no sheen (Cycles)"""
    mat('calligraphy').node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12
def cbox(b,x0,x1,y0,y1,z0,z1,m,c=.01,skip=''):
    """box with chamfered edges; granite gets one block of the texture per face"""
    if c<=0:return b.box(x0,x1,y0,y1,z0,z1,m,skip)
    X,Y,Z=((x0,x0+c,x1-c,x1),(y0,y0+c,y1-c,y1),(z0,z0+c,z1-c,z1));P=lambda i,j,k:(X[i],Y[j],Z[k])
    F=dict(s=[P(1,0,1),P(2,0,1),P(2,0,2),P(1,0,2)],n=[P(2,3,1),P(1,3,1),P(1,3,2),P(2,3,2)],e=[P(3,1,1),P(3,2,1),P(3,2,2),P(3,1,2)],w=[P(0,2,1),P(0,1,1),P(0,1,2),P(0,2,2)],t=[P(1,1,3),P(2,1,3),P(2,2,3),P(1,2,3)],b=[P(1,2,0),P(2,2,0),P(2,1,0),P(1,1,0)])
    E=dict(sb=[P(1,1,0),P(2,1,0),P(2,0,1),P(1,0,1)],st=[P(1,0,2),P(2,0,2),P(2,1,3),P(1,1,3)],nb=[P(2,2,0),P(1,2,0),P(1,3,1),P(2,3,1)],nt=[P(2,3,2),P(1,3,2),P(1,2,3),P(2,2,3)],
      eb=[P(2,1,0),P(2,2,0),P(3,2,1),P(3,1,1)],et=[P(3,1,2),P(3,2,2),P(2,2,3),P(2,1,3)],wb=[P(1,2,0),P(1,1,0),P(0,1,1),P(0,2,1)],wt=[P(0,2,2),P(0,1,2),P(1,1,3),P(1,2,3)],
      se=[P(2,0,1),P(3,1,1),P(3,1,2),P(2,0,2)],sw=[P(0,1,1),P(1,0,1),P(1,0,2),P(0,1,2)],ne=[P(3,2,1),P(2,3,1),P(2,3,2),P(3,2,2)],nw=[P(1,3,1),P(0,2,1),P(0,2,2),P(1,3,2)])
    for k,q in F.items():
        if k not in skip:gface(b,q,m)
    for k,q in E.items():
        if not(k[0] in skip or k[1] in skip):gface(b,q,m)
    for i,I in((1,0),(2,3)):
        for j,J in((1,0),(2,3)):
            for k,KK in((1,0),(2,3)):
                q=[P(I,j,k),P(i,J,k),P(i,j,KK)];s=(i*2-3)*(j*2-3)*(k*2-3);b.face(q if s>0 else q[::-1],m)
def gface(b,q,m):
    if m!=G:return b.face(q,m)
    n=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0]));n.normalize()
    if abs(n.z)>.9:U=[(p[0],p[1]) for p in q]
    else:
        t=V((-n.y,n.x,0)).normalized();w=n.cross(t);U=[(V(p).dot(t),V(p).dot(w)) for p in q]
    a0,a1=min(u for u,_ in U),max(u for u,_ in U);b0,b1=min(v for _,v in U),max(v for _,v in U);k=min(1/6,.31/max(a1-a0,1e-6),.15/max(b1-b0,1e-6))
    s=(int(abs(a0*7.3+b0*3.1+n.x*5+n.y*3))%3)/3;r=(int(abs(a1*5.7+b1*2.3))%3)/3  # block centres of the texture: 3 columns, 6 rows
    b.face(q,m,[(s+(u-(a0+a1)/2)*k,r+.0833+(v-(b0+b1)/2)*k) for u,v in U])
def bricks(b,x0,x1,y0,y1,z0,z1,skip='',pitch=.0985):
    """brick box whose courses start at its bottom edge"""
    f=pitch*32;L=[((x0,y0),(x1,y0),'s'),((x1,y0),(x1,y1),'e'),((x1,y1),(x0,y1),'n'),((x0,y1),(x0,y0),'w')]
    for p,q,k in L:
        if k in skip:continue
        l=math.dist(p,q);o=(p[0]*.37+p[1]*.21+z0*.77)%1;o=round(o*8)/8
        b.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],K,[(o,0),(o+l/2,0),(o+l/2,(z1-z0)/f),(o,(z1-z0)/f)])
    b.box(x0,x1,y0,y1,z0,z1,K,'snew')
def rusticated(b,x0,x1,y0,y1,z1,g=.036,d=.032,skip=''):
    """banded brick pier from Z0 to z1 with recessed joints"""
    e=lambda s:0 if s in skip else d
    bricks(b,x0+e('w'),x1-e('e'),y0+e('s'),y1-e('n'),Z0-.05,z1,skip+'')
    z=Z0
    while z<z1-.02:
        t=min(z+PITCH-g,z1);bricks(b,x0,x1,y0,y1,z+(0 if z==Z0 else 0),t,skip);z+=PITCH
def arcsweep(b,prof,cx,cz,a0,a1,n,y,m,uv=4,ex=1):
    """prof [(r,out)] turned about the y axis through (cx,cz); out = towards -y from plane y. Travelling profile from inner r to outer r faces -y."""
    P=lambda r,o,t:(cx+r*math.cos(t),y-o,cz+r*math.sin(t)*ex);A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)];L=0
    for (r0,o0),(r1,o1) in zip(prof,prof[1:]):
        d=math.hypot(r1-r0,o1-o0)
        for t0,t1 in zip(A,A[1:]):
            R=max(r0,r1);b.face([P(r0,o0,t1),P(r0,o0,t0),P(r1,o1,t0),P(r1,o1,t1)],m,[(t1*R/uv,L/uv),(t0*R/uv,L/uv),(t0*R/uv,(L+d)/uv),(t1*R/uv,(L+d)/uv)],True)
        L+=d
def dome(b,x,z,y,r,h,m,seg=20,n=5,ring=None):
    """button on a wall plane y facing -y; ring=(r0,r1,height)"""
    if ring:arcsweep(b,[(ring[0]-.006,0),(ring[0],ring[2]),(ring[1]-.004,ring[2]),(ring[1],0)],x,z,0,360,seg+8,y,m)
    pr=[(max(r*math.cos(math.pi/2*(1-i/n)),0),h*math.sin(math.pi/2*(1-i/n))) for i in range(n+1)]
    for (r0,o0),(r1,o1) in zip(pr,pr[1:]):
        for j in range(seg):
            t0,t1=2*math.pi*j/seg,2*math.pi*(j+1)/seg;P=lambda q,o,t:(x+q*math.cos(t),y-o,z+q*math.sin(t))
            q=[P(r0,o0,t1),P(r0,o0,t0),P(r1,o1,t0),P(r1,o1,t1)]
            b.face(q[1:] if r0<1e-6 else q,m,None,True)
def drops(b,x,z,y,m,L=(.17,.21,.17),w=.02,g=.045,h=.014,up=False):
    """the three hanging strips of the 1909 ornament"""
    for i,l in enumerate(L):
        c=x+(i-1)*g;s=1 if up else -1;b.box(c-w/2,c+w/2,y-h,y+.004,z,z+s*l,m,'n')
        if not up:dome(b,c,z+s*(l+.018),y,w*.6,h,m,8,2)
def offset(poly):
    """[(x,z,inset)] CCW; every edge moves inwards by the inset stored at its first point"""
    n=len(poly);L=[]
    for i in range(n):
        (x0,z0,d),(x1,z1,_)=poly[i],poly[(i+1)%n];l=math.hypot(x1-x0,z1-z0);nx,nz=-(z1-z0)/l,(x1-x0)/l;L.append((x0+nx*d,z0+nz*d,(x1-x0)/l,(z1-z0)/l))
    o=[]
    for i in range(n):
        x0,z0,ax,az=L[i-1];x1,z1,bx,bz=L[i];D=ax*bz-az*bx
        if abs(D)<.02:o.append((x1,z1));continue
        t=((x1-x0)*bz-(z1-z0)*bx)/D;o.append((x0+ax*t,z0+az*t))
    return o
def shaft(b,cx,cy,z0,z1,m=W,seg=48):
    """Tuscan column between pedestal and abacus, shaft diameter .57 -> .50"""
    r0,r1=.283,.250;pr=[(0,z0),(.348,z0)]
    pr+=[(.348+.022*math.sin(math.pi*i/8),z0+.105*i/8) for i in range(1,9)]+[(.318,z0+.105),(.318,z0+.128)]+[(.283+.035*(1-math.sin(math.pi/2*i/6)),z0+.128+.075*(1-math.cos(math.pi/2*i/6))) for i in range(1,7)]
    za=z1-.19;zb=z0+.205
    for i in range(1,13):
        t=i/12;e=0 if t<.3 else ((t-.3)/.7)**1.7;pr.append((r0+(r1-r0)*e,zb+(za-.03-zb)*t))
    pr+=[(r1+.004,za-.02),(r1+.024,za-.018)]+[(r1+.024+.014*math.sin(math.pi*i/6),za-.018+.036*i/6) for i in range(1,7)]+[(r1+.002,za+.022),(r1+.002,z1-.105)]
    pr+=[(r1+.02,z1-.10),(r1+.02,z1-.088)]+[(r1+.02+.07*math.sin(math.pi/2*i/6),z1-.088+.088*(1-math.cos(math.pi/2*i/6))) for i in range(1,7)]
    b.lathe(pr,m,seg,cx,cy)

# ---------------------------------------------------------------- parts
def cornice_path(rear=False):
    """CCW outline of the wall planes under the main cornice"""
    f=[(-4.18,-YWG),(-3.86,-YWG),(-3.86,-YP),(-3.51,-YP),(-3.51,-YB),(-2.26,-YB),(-2.26,-YP),(-1.93,-YP),(-1.93,-YW)];f+=[(-x,y) for x,y in f[::-1]]
    r=[(x,-y if abs(y)!=YB else YBR) for x,y in f[::-1]];return f+r
def face_half(b,rear):
    """everything on one face of the main body, from the centre plane outwards; rear = rotated 180 degrees"""
    yb=YBR if rear else YB
    # white arch wall with sunk spandrels
    n=40;arc=[(R*math.cos(math.pi*i/n),ZS+R*math.sin(math.pi*i/n)) for i in range(n+1)]
    ring=lambda s,r,x,zt:[(s*x,ZS+math.sqrt(r*r-x*x))]+[(s*r*math.cos(t),ZS+r*math.sin(t)) for t in np.linspace(math.acos(x/r),math.asin((zt-ZS)/r),14)[1:]]+[(s*x,zt)]
    H=[];Hi=[]
    for s in(1,-1):
        a,c=ring(s,2.19,1.81,6.08),ring(s,2.25,1.765,6.035);H.append(a[::-1] if s>0 else a);Hi.append(c[::-1] if s>0 else c)
    H=[h if _ccw(h) else h[::-1] for h in H];Hi=[h if _ccw(h) else h[::-1] for h in Hi]
    pol=[(-1.97,.5),(-JO,.5)]+arc[::-1]+[(JO,.5),(1.97,.5),(1.97,7.2),(-1.97,7.2)]
    b.fill([(x,-YW,z) for x,z in pol],W,[[(x,-YW,z) for x,z in h] for h in H])
    for h,i in zip(H,Hi):
        y1,y2,y3=-YW,-YW+.042,-YW+.056;m=len(h)
        b.fill([(x,y2,z) for x,z in h],W,[[(x,y2,z) for x,z in i]]);b.fill([(x,y3,z) for x,z in i],W)
        for q,ya,yb_ in((h,y1,y2),(i,y2,y3)):
            for k in range(m):
                p,r=q[k],q[(k+1)%m];b.face([(p[0],ya,p[1]),(r[0],ya,r[1]),(r[0],yb_,r[1]),(p[0],yb_,p[1])][::1 if _ccw(q) else -1],W)
    # intrados and archivolt
    for p,q in zip([(-JO,.5)]+arc[::-1],arc[::-1]+[(JO,.5)]):
        b.face([(p[0],0,p[1]),(p[0],-YW,p[1]),(q[0],-YW,q[1]),(q[0],0,q[1])][::-1],W,None,True)
    arcsweep(b,[(R,0),(R,.034),(R+.004,.038),(R+.135,.038),(R+.14,.052),(R+.152,.058),(R+.262,.058),(R+.272,.066),(R+.278,.082),(R+.292,.092),(R+.312,.092),(R+.328,.082),(R+.336,.062),(R+.336,0)],0,ZS,0,180,64,-YW,W)
    # keystone
    kf=-YW-.125;kp=[(-.138,5.56),(.138,5.56),(.232,6.17),(-.232,6.17)];b.xz(kp,kf,0,W);b.xz([(-.232,6.165),(.232,6.165),(.268,6.20),(.268,6.245),(-.268,6.245),(-.268,6.20)],kf-.03,-.1,W)
    dome(b,0,5.985,kf,.052,.04,W,22,5,(.062,.088,.016));drops(b,0,5.892,kf,W,(.15,.20,.15),.026,.052,.018)
    # band under the frieze and the frieze frame
    b.sweep([(-1.95,-YW),(1.95,-YW)],[(0,6.235),(.028,6.235),(.028,6.285),(.04,6.292),(.052,6.305),(.052,6.352),(.03,6.366),(0,6.372)],W)
    fr=[(-1.93,6.36),(1.93,6.36),(1.93,7.14),(-1.93,7.14)]
    ho=[(-1.72,6.415),(1.72,6.415),(1.72,6.655),(1.79,6.745),(1.79,7.055),(-1.79,7.055),(-1.79,6.745),(-1.72,6.655)] if not rear else [(-1.72,6.47),(1.72,6.47),(1.72,7.02),(-1.72,7.02)]
    b.xz(fr,-YW-.02,-YW,W,[ho])
    # pier entablature, brick band, main brick pier
    for s in(1,-1):
        X=lambda a,c:(a,c) if s>0 else (-c,-a)
        x0,x1=X(1.92,3.86);b.sweep([(x0,-.12),(x0,-YP),(x1,-YP),(x1,-.12)],[(0,6.20),(.03,6.20),(.03,6.262),(.046,6.272),(.046,6.334),(.066,6.346),(.074,6.36),(.074,6.612),(0,6.625)],W)
        b.box(x0,x1,-YP,0,6.202,6.3,W,'n')
        x0,x1=X(1.93,3.86);bricks(b,x0,x1,-YP,0,6.62,7.2,'n',.0834)
        x0,x1=X(2.26,3.51);bricks(b,x0,x1,-yb,-YP,6.62,7.2,'n',.0834)
        # entablature block over the pair of columns
        x0,x1=X(2.20,3.53);yf=yb+.03;b.box(x0,x1,-yf,-YP,6.17,6.63,W,'n')
        b.sweep([(x0,-YP),(x0,-yf),(x1,-yf),(x1,-YP)],[(0,6.20),(.022,6.20),(.022,6.308),(.034,6.318),(.044,6.33),(.044,6.43),(.056,6.442),(.066,6.455),(.066,6.508),(.082,6.53),(.10,6.546),(.10,6.61),(.09,6.62),(0,6.632)],W)
        for c in(2.51,3.23):
            c*=s
            if not rear:
                cbox(b,c-.345,c+.345,-yb-.085,-YP,6.028,6.202,W,.008,'n');shaft(b,c,-.715,1.88,6.03)
            else:
                cbox(b,c-.345,c+.345,-yb-.085,-YP,6.028,6.202,W,.008,'n');h=.285;y0=-(yb-.01)
                b.box(c-h,c+h,y0,-YP,1.9,6.05,W,'nbt');P=[(c-h,-YP),(c-h,y0),(c+h,y0),(c+h,-YP)]
                b.sweep(P,[(0,1.88),(.065,1.88),(.065,1.975),(.058,1.985)]+[(.055*(1-math.sin(math.pi/2*i/6)),1.985+.10*(1-math.cos(math.pi/2*i/6))) for i in range(1,7)],W)
                b.sweep(P,[(0,5.83),(.022,5.832),(.03,5.845),(.022,5.86),(0,5.864)],W);b.sweep(P,[(0,5.94),(.014,5.945)]+[(.014+.04*math.sin(math.pi/2*i/5),5.95+.078*(1-math.cos(math.pi/2*i/5))) for i in range(1,6)],W)
        # granite pedestal: plinth, die with sunk panel, two cap stones
        x0,x1=X(2.10,3.64);f=1.075 if not rear else yb+.125
        cbox(b,x0,x1,-f-.012,-.3,0,.578,G,.009,'nb');cbox(b,x0,(x0+x1)/2,-f,-.3,1.692,1.88,G,.007,'n');cbox(b,(x0+x1)/2,x1,-f,-.3,1.692,1.88,G,.007,'n')
        z0,z1=.578,1.692;p0,p1=x0+.27,x1-.27;q=rect(x0,x1,z0,z1);h1=rect(p0,p1,.79,1.49);h2=rect(p0+.075,p1-.075,.865,1.415)
        U=lambda L,y:[(x,y,z) for x,z in L]
        for side in range(4):  # flat margin around the panel
            a,c=q[side],q[(side+1)%4];d,e=h1[(side+1)%4],h1[side];gface(b,[(a[0],-f,a[1]),(c[0],-f,c[1]),(d[0],-f,d[1]),(e[0],-f,e[1])],G)
            a,c,d,e=h1[side],h1[(side+1)%4],h1[(side+1)%4],h1[side];gface(b,[(a[0],-f,a[1]),(c[0],-f,c[1]),(c[0],-f+.028,c[1]),(a[0],-f+.028,a[1])],G)
            d,e=h2[(side+1)%4],h2[side];gface(b,[(a[0],-f+.028,a[1]),(c[0],-f+.028,c[1]),(d[0],-f+.028,d[1]),(e[0],-f+.028,e[1])],G)
            a,c=h2[side],h2[(side+1)%4];gface(b,[(a[0],-f+.028,a[1]),(a[0],-f+.012,a[1]),(c[0],-f+.012,c[1]),(c[0],-f+.028,c[1])][::-1],G)
        gface(b,U(h2,-f+.012),G);gface(b,[(x1,-f,z0),(x1,-.3,z0),(x1,-.3,z1),(x1,-f,z1)],G);gface(b,[(x0,-.3,z0),(x0,-f,z0),(x0,-f,z1),(x0,-.3,z1)],G)
def _ccw(q): return sum(q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1] for i in range(len(q)))>0
def attic(b):
    c,t=.30,.036;yf,yr=.86,.56
    b.box(-2.4,2.4,-c,c,7.7,8.64,W,'b');P=[(-2.4,-c),(2.4,-c),(2.4,c),(-2.4,c)];b.sweep(P,[(0,8.615),(t,8.64),(t,8.66)],W,True)
    b.box(-2.4,2.4,-c-t,c+t,8.66,8.99,W,'b');cbox(b,-1.03,1.03,-c-t,c+t,8.985,9.125,W,.006,'b');cbox(b,-.385,.385,-c-t,c+t,9.12,9.27,W,.006,'b')
    b.sweep(P,[(.05,7.70),(.05,7.90),(0,7.93)],W,True)
    for s in(1,-1):
        x0,x1=(2.375,3.41) if s>0 else (-3.41,-2.375);b.box(x0,x1,-yf,yr,7.7,9.0,W,'bt');cbox(b,x0,x1,-yf,yr,8.99,9.15,W,.007,'b')
        Q=[(x0,-yf),(x1,-yf),(x1,yr),(x0,yr)];b.sweep(Q,[(0,8.60),(.032,8.625),(.036,8.64),(.036,8.785),(0,8.82)],W,True);b.sweep(Q,[(.022,7.70),(.022,7.92),(0,7.945)],W,True)
        for r,y in((0,yf),(180,yr)):
            with b.at(0,0,0,r):
                k=(x0+x1)/2*(1 if r==0 else -1);dome(b,k,8.71,-y-.036,.055,.032,W,20,4,(.075,.10,.014));drops(b,k,8.835,-y,W,(.19,.23,.19),.022,.05,.012,True);drops(b,k,8.585,-y,W,(.20,.26,.20),.022,.05,.012)
        # low outer block with its swept foot
        a0,a1=(3.40,3.745) if s>0 else (-3.745,-3.40);y=.40
        pr=[(.30,7.70),(.30,8.02),(.275,8.045)]+[(.275-.275*math.sin(math.pi/2*i/8),8.045+.46*(1-math.cos(math.pi/2*i/8))) for i in range(1,9)]+[(0,8.60),(.034,8.63),(.034,8.955),(.026,8.965),(0,8.97)]
        T=[(a0,-y),(a1,-y),(a1,y),(a0,y)];b.sweep(T if s>0 else [(a1,y),(a0,y),(a0,-y),(a1,-y)],pr,W);b.box(a0,a1,-y,y,8.9,8.97,W,'b')
def voussoirs(b,cx,w,r,zs,yh,s):
    """Gibbs surround of a wing arch: blocks right through the wall, cx centre, w half width of the white field, s=+1/-1 side of the gate"""
    P=lambda t:(r*math.cos(math.radians(t)),zs+r*math.sin(math.radians(t)));g=.019
    arc=lambda a,c,n=7:[P(a+(c-a)*i/n) for i in range(n+1)]
    J=[.56,Z0,Z0+PITCH,Z0+2*PITCH,Z0+3*PITCH];za,zb=Z0+4*PITCH,Z0+5*PITCH;zt=3.60;A,Bm,C=22,47,75
    a,bb,c=P(A),P(Bm),P(C);bl=[]
    for i in range(4):bl.append([(r,J[i],g if i else 0),(w,J[i],0),(w,J[i+1],g),(r,J[i+1],0)])
    L=arc(0,A);bl.append([(r,J[4],g),(w,J[4],0),(w,za,g),(.75,za,g)]+[(x,z,0) for x,z in L[::-1]])
    L=arc(A,Bm);bl.append([(*a,g),(.75,za,g),(w,za,0),(w,zb,g),(.62,zb,g)]+[(x,z,0) for x,z in L[::-1]][:-1])
    L=arc(Bm,C);bl.append([(*bb,g),(.62,zb,g),(w,zb,0),(w,zt,0),(.285,zt,g),(.285,3.30,g)]+[(x,z,0) for x,z in L[::-1]][:-1])
    for q in bl:
        o=offset(q)
        b.xz([(cx+x,z) for x,z in o],-yh,yh,W);b.xz([(cx-x,z) for x,z in o[::-1]],-yh,yh,W)
    L=arc(C,180-C,8);q=[(*P(180-C),0)];q=[(x,z,0) for x,z in L[::-1]][:-1]+[(*c,g),(.285,3.30,g),(.285,zt,0),(-.285,zt,g),(-.285,3.30,g)]
    b.xz([(cx+x,z) for x,z in offset(q)],-yh,yh,W)
    d=.03;k=24;op=[(cx+(r+d)*math.cos(math.pi*i/k),zs+(r+d)*math.sin(math.pi*i/k)) for i in range(k+1)]
    e=w+.06;b.xz([(cx-e,.5),(cx-r-d,.5)]+op[::-1]+[(cx+r+d,.5),(cx+e,.5),(cx+e,3.7),(cx-e,3.7)],-yh+.045,yh-.045,W)
def spiral(b,cx,cz,a,c,y,s,turns=2.15,w=.030,h=.022):
    """volute relief on the plane y facing -y, a x c half axes; s mirrors"""
    n=int(turns*40);pts=[]
    for i in range(n+1):
        t=i/n;ang=math.radians(90)+2*math.pi*turns*t;k=.93*(1-t)**1.05+.20*t;pts.append((k*math.cos(ang),k*math.sin(ang)))
    wd=lambda t:w*(1-.45*t)
    for i in range(n):
        q=[]
        for j in(i,i+1):
            x,z=pts[j];l=math.hypot(x,z);k0,k1=(l-wd(j/n)/a)/l,1.;q.append(((cx+s*x*k0*a,cz+z*k0*c),(cx+s*x*a,cz+z*c)))
        (i0,o0),(i1,o1)=q;m=lambda p,o:(p[0],y-o,p[1]);mi=lambda p,r_,t:(p[0]+(r_[0]-p[0])*t,p[1]+(r_[1]-p[1])*t)
        prof=[(0,0),(.12,h),(.8,h*.75),(1,0)]
        for (t0,o_0),(t1,o_1) in zip(prof,prof[1:]):
            f=[m(mi(i0,o0,t0),o_0),m(mi(i1,o1,t0),o_0),m(mi(i1,o1,t1),o_1),m(mi(i0,o0,t1),o_1)];b.face(f if s<0 else f[::-1],W,None,True)
    dome(b,cx,cz,y,.062,.045,W,20,5,(.075,.095,.014))
def wing(b,s):
    X=lambda a,c:(a,c) if s>0 else (-c,-a);M=lambda L:[(s*x,z) for x,z in (L if s>0 else L[::-1])]
    voussoirs(b,s*4.78,.92,.585,2.295,YWG,s)
    # cornice of the wing breaking forward over the pier
    path=[(3.80,-YWG),(5.70,-YWG),(5.70,-YPR),(6.55,-YPR),(6.55,YPR),(5.70,YPR),(5.70,YWG),(3.80,YWG)]
    if s<0:path=[(-x,y) for x,y in path[::-1]]
    b.sweep(path,[(0,3.585),(.02,3.585),(.02,3.632),(.032,3.642),(.045,3.668),(.05,3.70),(.05,3.742),(.088,3.765),(.088,4.008),(.078,4.022),(0,4.075)],W)
    b.fill([(x,y,4.075) for x,y in path],W);b.box(*X(3.8,5.75),-YWG,YWG,3.55,3.8,W,'bt')
    # brick pier, fillet, cartouche with guttae
    x0,x1=X(5.70,6.55);rusticated(b,x0,x1,-YPR,YPR,3.60)
    b.sweep([(x0,-YPR),(x1,-YPR),(x1,YPR),(x0,YPR)],[(0,3.140),(.034,3.146),(.044,3.158),(.044,3.196),(.03,3.206),(0,3.212)],W,True)
    for r in(0,180):
        with b.at(0,0,0,r):
            c=s*6.12*(1 if r==0 else -1);y=-YPR;cbox(b,c-.232,c+.232,y-.046,y+.05,3.02,3.62,W,.005,'n')
            b.box(c-.232,c+.232,y-.062,y,3.46,3.60,W,'n');b.sweep([(c-.232,y-.046),(c+.232,y-.046)],[(0,3.137),(.036,3.143),(.044,3.158),(.044,3.196),(.03,3.206),(0,3.212)],W)
            dome(b,c,3.455,y-.060,.05,.035,W,20,4,(.062,.092,.014));drops(b,c,3.355,y-.046,W,(.07,.09,.07),.016,.05,.01)
            for i in range(5):
                q=c+(i-2)*.098;p=[(q-.036,2.935),(q+.036,2.935),(q+.027,3.02),(q-.027,3.02)];b.xz(p,y-.05,y,W)
    # pad, volute drum, swept wall, raised band
    sg=[(5.68,4.02),(6.50,4.02),(6.46,4.09),(6.36,4.125),(6.30,4.16),(5.80,4.16),(5.68,4.13)];b.xz(M(sg),-.37,.37,W)
    a,c,cx,cz=.41,.305,6.08,4.432;e=[(cx+a*math.cos(t),cz+c*math.sin(t)) for t in np.linspace(math.pi/2,-math.pi*.62,40)[::-1]]
    out=[(5.70,4.15)]+e+[(5.70,4.742)];yv=.30;o=M(out);b.xz(o,-yv,yv,W)
    A,Bz,k=1.54,1.38,2.42;cur=[]
    for i in range(33):
        t=math.pi/2*i/32;u,v=math.sin(t)**(2/k),math.cos(t)**(2/k);cur.append((5.72-A*u,6.22-Bz*v))
    b.xz(M([(3.80,4.0),(5.72,4.0)]+cur+[(3.80,6.22)]),-YWG,YWG,W)
    b.xz(M([(3.80,4.17),(3.96,4.27),(4.856,5.005),(4.872,5.055),(4.60,5.235),(4.545,5.195),(3.90,4.32),(3.80,4.22)]),-YWG-.026,YWG+.026,W)
    p=[(3.80,-YWG),(4.18,-YWG),(4.18,YWG),(3.80,YWG)];p=p if s>0 else [(-x,y) for x,y in p[::-1]]
    b.sweep(p,[(0,6.205),(.018,6.205),(.018,6.29),(.03,6.30),(.044,6.315),(.044,6.60),(.034,6.612),(0,6.625)],W);x0,x1=X(3.8,4.18);b.box(x0,x1,-YWG,YWG,6.2,6.64,W,'b');bricks(b,x0,x1,-YWG,YWG,6.62,7.2,'',.0834)
def granite_base(b,s):
    X=lambda a,c:(a,c) if s>0 else (-c,-a)
    for (a,c),y in((X(1.92,3.86),YP),(X(5.70,6.55),YPR)):
        P=[(a,-y),(c,-y),(c,y),(a,y)];o=.165
        for i in range(4):   # plinth block and its weathered top, face by face so that no texture joint falls in the wrong place
            p,q=P[i],P[(i+1)%4];d=((q[1]-p[1]),-(q[0]-p[0]));l=math.hypot(*d);d=(d[0]/l,d[1]/l);t=((q[0]-p[0])/l,(q[1]-p[1])/l)
            E=lambda h,z,z_:[(p[0]+d[0]*h-t[0]*h,p[1]+d[1]*h-t[1]*h,z),(q[0]+d[0]*h+t[0]*h,q[1]+d[1]*h+t[1]*h,z_)]
            A=E(o,0,0);Bq=E(o,.562,.562);C=E(o-.012,.575,.575);D=E(.004,.868,.868);gface(b,[A[0],A[1],Bq[1],Bq[0]],G);gface(b,[Bq[0],Bq[1],C[1],C[0]],G);gface(b,[C[0],C[1],D[1],D[0]],G)
            if i in(0,2) and l>1.5:continue
    # plinths of the white jambs
    x0,x1=X(1.59,1.95);cbox(b,x0,x1,-YW-.03,YW+.03,0,.53,G,.01,'b')
    for a,c in(X(3.82,4.225),X(5.335,5.74)):cbox(b,a,c,-YWG-.03,YWG+.03,0,.565,G,.01,'b')
def build():
    white();_paint();b=B('gate')
    for r in(0,1):
        with b.at(0,0,0,180*r):face_half(b,bool(r))
    for s in(1,-1):
        x0,x1=(1.92,3.86) if s>0 else (-3.86,-1.92);rusticated(b,x0,x1,-YP,YP,6.22);wing(b,s);granite_base(b,s)
        # impost
        P=[(1.95,YW),(JO,YW),(JO,-YW),(1.95,-YW)];P=P if s>0 else [(-x,y) for x,y in P[::-1]]
        b.sweep(P,[(0,3.655),(.012,3.665),(.03,3.70),(.045,3.725),(.045,3.875),(.056,3.885),(.068,3.90),(.068,3.955),(.058,3.968),(0,3.98)],W)
    c=cornice_path();b.sweep(c,[(0,7.11),(.034,7.11),(.034,7.162),(.058,7.168),(.058,7.184),(.064,7.21),(.078,7.238),(.102,7.262),(.132,7.278),(.160,7.284),(.160,7.302),(.192,7.306),(.192,7.360),(.350,7.372),(.350,7.350),(.372,7.350),(.372,7.505),(.386,7.510),(.386,7.530),(.392,7.552),(.404,7.585),(.428,7.618),(.462,7.640),(.488,7.652),(.488,7.664),(.51,7.668),(.51,7.712),(.50,7.722),(0,7.775)],W,True)
    b.fill([(x,y,7.775) for x,y in c],W);attic(b)
    # marble tablet
    y=-YW-.012
    for i in range(3):
        x0=-1.635+i*1.09;cbox(b,x0+.003,x0+1.087,y,-YW+.004,6.43,7.03,'tablet',.004,'n')
        for x in(x0+.043,x0+1.047):
            for z in(6.472,6.988):dome(b,x,z,y,.0135,.009,'bronze',10,3)
    inscription(b,'ins_gate.png',-1.635,1.635,6.43,7.03,y)
    b.lathe([(.075,9.25),(.075,9.30),(.05,9.31),(.045,9.6),(.043,9.62),(.028,13.50),(0,13.50)],'polegrey',16,0,-.05);b.ball(.055,0,-.05,13.55,'polegrey',14)
    from thin import thin;return thin([b.build()])
