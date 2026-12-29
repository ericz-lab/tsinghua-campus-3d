"""Street furniture (research/street.md). ASSETS[name](lod) -> one object at the origin, z=0, FRONT = -y, metres. lod 2 stills, 1 web near (<=1k tris), 0 web middle (<=100 tris).
Rails: 2 m pieces along x from -1 to +1 with their post at x=-1, so pieces tile without doubled posts; close a run with <name>_post.
Banner lamps: globe on the -x side (it hangs towards the lane). Road signs: put them parallel to the road, -x = 北 or 西: rotate EW signs by 0, NS signs by -90 (ROAD_ROT).
Preview: A_ONLY=a,b (prefix match) A_LOD=1; build() lines the assets up along x."""
from zkit import *
import props,random,math,os
from props import pipe
def _c(h):
    h=h.lstrip('#');f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4);return tuple(round(f(int(h[i:i+2],16)/255),4) for i in(0,2,4))
for n_,(h_,r_,m_) in dict(black=('17191a',.42,.1),blackrail=('24282b',.45,.2),clear=('cfd2cc',.06,0),bulb=('f6f1de',.3,0),cream=('e8dea0',.25,0),milk=('f0efe9',.2,0),galv=('8f9496',.45,.5),head=('b9bcbb',.45,.3),mast=('c4c7c6',.45,.2),
  signpurple=('3b2657',.35,0),panel=('f1f1f2',.4,0),magenta=('9b1c8a',.4,0),text=('2b2b31',.6,0),rule=('b9b9c0',.6,0),steelp=('c9cbc8',.18,.9),blue=('1f4fa3',.4,0),red=('c8202c',.4,0),whitep=('f4f4f2',.5,0),tile=('4b4b55',.5,0),
  mapblue=('5fb0dc',.6,0),mapred=('dc4a6c',.6,0),mapgreen=('d3e6c4',.6,0),mapgrey=('cfcfd4',.6,0),mapwater=('b9dcec',.6,0),teal=('a4cfc8',.4,0),tealdk=('23504e',.5,0),plum=('4a1a37',.35,0),goldline=('c08a4a',.5,0),mapcyan=('8cc5d2',.35,0),
  bpur1=('43206e',.8,0),bpur2=('5a2680',.8,0),bpur3=('8a2f8e',.8,0),bmag=('d23aa0',.8,0),bcrest=('4c1f66',.8,0),bcrest2=('6e2f7c',.8,0),bred=('c9342b',.8,0),bor=('d9552f',.8,0),bor2=('e98a45',.8,0),bor3=('f0b066',.8,0),byel=('cdd07a',.8,0),bpink=('d9798a',.8,0),
  bpink2=('e79aa6',.8,0),bpink3=('f0c0b8',.8,0),bgrey=('aeb0b2',.8,0),bmaroon=('7c2347',.8,0),bcy=('3f9cb8',.8,0),bcy2=('8cc9cf',.8,0),bcy3=('4b7f86',.8,0),bw1=('5b3a8c',.8,0),bw2=('b86a96',.8,0),bw3=('c9b9a8',.8,0),bartext=('f3eef4',.8,0),
  concpole=('a39a8c',.85,0),camwhite=('dcdedd',.35,0),camglass=('191b1f',.08,0),boothblue=('9fb6cc',.5,0),boothglass=('b9c9cd',.1,0),bronzelet=('6b4a2c',.45,.4),ledoff=('26282a',.4,0),led=('e01d1d',.5,0),poster=('4f9fc4',.35,0),posterpink=('e39aa8',.4,0),posterwh=('e6e4df',.4,0),
  postery=('d8b45a',.4,0),cream_stone=('c8bfa8',.85,0),marble2=('d8d2c2',.7,0),marblecut=('b9b09c',.8,0),rail=('f0f1f1',.35,.1),railblue=('1c2f7c',.35,0),railgrey=('7f8a95',.4,.4),handwood=('8f5630',.35,0),orange=('e0672a',.4,0),yell=('d9c94a',.45,0),conered=('c33a26',.45,0),coneyel=('d2b04a',.45,0),
  ph1=('8fa3ad',.5,0),ph2=('6f6256',.5,0),ph3=('5f6b4c',.5,0),ph4=('8c6250',.5,0),ph5=('3f5468',.5,0),ph6=('b9b3a4',.5,0),boothred=('6f2c27',.5,0),pebble=('9c8b7a',.9,0),pansyw=('e9e6ea',.6,0),pansyp=('5a2a78',.6,0),timber2=('7d6840',.6,0),
  hydrant=('b21e1a',.35,.1),cabinet=('9aa79c',.5,.1),cabdk=('5d6a62',.5,.1),mirror=('dfe5e8',.03,1),mirorange=('e4631f',.4,0),stainless=('b9bcbd',.22,.95),adteal=('3f9f88',.15,0),busgreen=('3d6f5e',.4,0),
  gran=('a9a7a2',.8,0),granred=('8d6a5c',.7,0),pillar=('b7a88c',.85,0),iron2=('2a2825',.5,.4),bud=('ece3b4',.35,0),brickred=('824030',.85,0),timber=('a9814f',.6,0),soil2=('4a3a2a',.95,0),leaf1=('4d6b2c',.65,0),leaf2=('2f4a20',.65,0),leaf3=('a7b43a',.6,0),leaf4=('6d8a35',.6,0),
  leafred=('5a2430',.65,0),fred=('d3222a',.6,0),fpink=('e0608c',.6,0),firis=('5b4a9c',.6,0),frose=('d98c97',.6,0),fyel=('e9b52c',.6,0),urn=('dcdad2',.6,0),paperred=('a3161c',.6,0)).items():PLAIN.setdefault('s_'+n_,(_c(h_),r_,m_))
# printed cloth: colours were read off sunlit photos, so the cloth itself is darker; gradients are 16 steps
_dk=lambda h,k:tuple(round(v*k,4) for v in _c(h))
GRAD=dict(qinghua=(('2f1a58',0),('43206e',.45),('6a2b88',.75),('8e2f92',1)),crest=(('45195f',0),('4c1f66',.6),('752f80',.85),('86408a',1)),motto=(('c02a28',0),('cb3a2a',.45),('dc6a35',.7),('e89a52',1)),pink=(('cf6c80',0),('dc8494',.45),('e8a9a8',.75),('f0c8b4',1)),
  dusk=(('43307c',0),('6a4596',.4),('c47a9c',.62),('d9c0ac',.78),('6c8f92',.9),('3f6468',1)),cyan=(('2f8bab',0),('4ba6bd',.4),('8fcfd2',.7),('a9d6cf',.8),('4b7f86',.92),('3c6468',1)))
for k_,g_ in GRAD.items():
    for i_ in range(16):
        t_=i_/15
        for (a_,ta),(b_,tb) in zip(g_,g_[1:]):
            if ta<=t_<=tb+1e-9:f_=(t_-ta)/(tb-ta);PLAIN[f's_g{k_}{i_}']=(tuple(round((x*(1-f_)+y*f_)*.72,4) for x,y in zip(_c(a_),_c(b_))),.8,0);break
for n_,h_ in dict(bmag='c9359a',bmag2='9a3aa0',bgrey='a4a6a8',bmaroon='6a1d3c',bor3='f0b066',byel='c4c572',bpink3='f0c0b8',bpink4='e8d2b4',blav='b99ad0',bred='b02a22').items():PLAIN['s_'+n_]=(_dk(h_,.72),.8,0)
for n_ in('magenta','mapred','mapblue','signpurple','plum','blue','red','handwood','orange','conered','mirorange','hydrant','marble2','cream_stone','timber','timber2','mapcyan','teal'):PLAIN['s_'+n_]=(tuple(round(v*.72,4) for v in PLAIN['s_'+n_][0]),*PLAIN['s_'+n_][1:])
_AS='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/';_H=os.path.expanduser('~/Library/Fonts/')
def _font(*c):
    import glob
    for p in c:
        g=glob.glob(p)
        if g:return g[0]
    return '/System/Library/Fonts/Hiragino Sans GB.ttc'
_SUP='/System/Library/Fonts/Supplemental/'
FONT=dict(hei=_font(_H+'SourceHanSansSC-Regular.otf'),heim=_font('/System/Library/Fonts/STHeiti Medium.ttc'),heib=_font(_H+'SourceHanSansSC-Bold.otf','/System/Library/Fonts/STHeiti Medium.ttc'),xing=_font(_AS+'*/AssetData/Xingkai.ttc',_SUP+'Songti.ttc'),wei=_font(_AS+'*/AssetData/WeibeiTC-Bold.otf',_SUP+'Songti.ttc'),
  kai=_font(_AS+'*/AssetData/Kaiti.ttc',_SUP+'Songti.ttc'),lat=_font(_SUP+'Arial.ttf'),latn=_font(_SUP+'Arial Narrow.ttf'),latb=_font(_SUP+'Arial Bold.ttf'),tim=_font(_SUP+'Times New Roman.ttf'))
L=2                                                         # current level of detail
def q(l2,l1,l0):return (l0,l1,l2)[L]
ASSETS={}
def asset(name,*a):
    def dec(f):
        def make(lod=2):
            global L;L=lod;b=B(name);r=f(b,*a);o=r if r is not None else b.build()
            if lod==2:stone(*[m.name for m in o.data.materials if m and m.name in('s_cream_stone','s_marble2','s_gran','s_pillar','s_concpole','s_pebble','s_urn')])
            o.name=o.data.name=name;return o
        ASSETS[name]=make;return f
    return dec
# ---------------------------------------------------------------- lettering
_G={};_K={}
def fscale(font):
    """Blender sizes a font by its line height; bring every font to a real em (国 = .92 high, H = .716)"""
    if font not in _K:
        _K[font]=1.;_,x0,x1,z0,z1=glyph('H' if font.startswith(('lat','tim')) else '国',font,0,999);_K[font]=(.716 if font.startswith(('lat','tim')) else .92)/max(z1-z0,.01);_G.clear()
    return _K[font]
def simple(me,cap):
    """outline of flat letters thinned to about `cap` triangles: the corners that matter least go first (Visvalingam), then filled again"""
    import bmesh,heapq
    from mathutils.geometry import tessellate_polygon
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);nx={}
    for f in bm.faces:
        if f.normal.z<0:f.normal_flip()
    for e in bm.edges:
        if len(e.link_loops)==1:l=e.link_loops[0];nx.setdefault(l.vert.index,[]).append(l.link_loop_next.vert.index)
    co=[tuple(v.co[:2]) for v in bm.verts];bm.free();LL=[]
    while nx:
        a=next(iter(nx));P=[a];k=a
        while True:
            w=nx[k].pop();
            if not nx[k]:del nx[k]
            if w==a or w not in nx:break
            P.append(w);k=w
        LL.append([co[i] for i in P])
    ar=lambda a,b,c:abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2;A=lambda P:sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))/2
    LL=[P for P in LL if len(P)>2 and abs(A(P))>4e-4];cnt=lambda:sum(len(P) for P in LL)-2*sum(A(P)>0 for P in LL)+2*sum(A(P)<0 for P in LL)
    while cnt()>cap:
        best=min(((ar(P[i-1],P[i],P[(i+1)%len(P)]),k,i) for k,P in enumerate(LL) if len(P)>3 for i in range(len(P))),default=None)
        if not best:break
        LL[best[1]].pop(best[2])
    out=[];O=[P for P in LL if A(P)>0];H=[P for P in LL if A(P)<0]
    def inside(p,P):
        c=False
        for i in range(len(P)):
            a,b=P[i-1],P[i]
            if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:c=not c
        return c
    for P in O:
        hs=[h for h in H if inside(h[0],P)];L_=[P]+hs;Al=[p for q_ in L_ for p in q_]
        for t in tessellate_polygon([[V((*p,0)) for p in q_] for q_ in L_]):
            if ar(*(Al[i] for i in t))>1e-6:out.append([(*Al[i],0.) for i in t])
    return out
def glyph(s,font,ex,cap,sp=1.):
    """triangles of a text line of em size 1, baseline 0, left 0 (solid when ex>0: front and sides, no back). cap = triangles allowed per letter (outline gets coarser until it fits)"""
    k=(s,font,round(ex,4),cap,sp);K=_K[font] if font in _K else fscale(font)
    if k in _G:return _G[k]
    import bmesh
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(FONT[font],check_existing=True);c.size=K;c.space_character=sp;c.resolution_u=2 if cap>99 else 1;c.fill_mode='FRONT';c.extrude=ex;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o);n=max(1,len(s.replace(' ','')))
    if cap<900 and not ex and len(me.polygons)>cap*n:F=simple(me,int(cap*n))
    else:F=[[tuple(me.vertices[v].co) for v in p.vertices] for p in me.polygons]
    for i,f in enumerate(F):          # flat letters must look at +z
        if not ex:
            a=sum(f[j][0]*f[(j+1)%len(f)][1]-f[(j+1)%len(f)][0]*f[j][1] for j in range(len(f)))
            if a<0:F[i]=f[::-1]
    X=[p[0] for f in F for p in f] or [0,0];Z=[p[1] for f in F for p in f] or [0,0];bpy.data.objects.remove(o);bpy.data.meshes.remove(me);_G[k]=(F,min(X),max(X),min(Z),max(Z));return _G[k]
def T(b,s,x,z,h,m='s_text',font='hei',al='c',y=-.0025,ex=0,rot=0,warp=None,cap=(999,30,0),lo='text',sx=1.,mid=False,sp=1.):
    """text with em size h; (x,z) = anchor on the baseline (mid: on the middle of the letters); rot clockwise; lo = what lod 1 shows: 'text', 'bar', None; cap = triangles per letter for lod 2,1"""
    if L==0 and cap[2]==0 or L==1 and lo is None:return
    F,x0,x1,z0,z1=glyph(s,font,ex/h if L==2 else 0,cap[2-L] or 20,sp);w=(x1-x0)*h*sx;ox=dict(c=-(x0+x1)/2,l=-x0,r=-x1)[al];oz=-(z0+z1)/2 if mid else 0
    if L==1 and lo=='bar':F=[[(x0,z0+.18*(z1-z0),0),(x1,z0+.18*(z1-z0),0),(x1,z0+.72*(z1-z0),0),(x0,z0+.72*(z1-z0),0)]]
    c,t=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    for f in F:
        P=[]
        for p in f:
            u,v=(p[0]+ox)*h*sx,(p[1]+oz)*h;X,Zz=x+u*c+v*t,z-u*t+v*c;P.append((X,y-p[2]*h+(warp(X,Zz) if warp else 0),Zz))
        b.face(P,m)
    return w
def Tv(b,s,x,z,h,m,font,step=1.05,**k):
    """vertical line of characters, centred on x, top of the first at z"""
    for i,ch in enumerate(s):
        if ch!=' ':T(b,ch,x,z-h*(.5+i*step),h,m,font,mid=True,**k)
# ---------------------------------------------------------------- small geometry
def Q(b,x0,x1,z0,z1,m,y=-.002):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def rr(w,h,r,cx=0,cz=0,n=None):
    n=n or q(6,2,1);P=[]
    for sx,sz,a0 in((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)):
        for i in range(n+1):a=math.radians(a0+90*i/n);P.append((cx+sx*(w/2-r)+r*math.cos(a),cz+sz*(h/2-r)+r*math.sin(a)))
    return P
def poly(b,P,m,y=-.002,holes=()):b.fill([(x,y,z) for x,z in P],m,[[(x,y,z) for x,z in h] for h in holes])
def circ(x,z,r,n):return [(x+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def ring(b,x,z,r,w,m,y=-.002,n=None,warp=None):
    n=n or q(40,14,6);f=warp or (lambda x,z:0)
    for i in range(n):
        a,c=2*math.pi*i/n,2*math.pi*(i+1)/n;e=[(x+R*math.cos(t),z+R*math.sin(t)) for R,t in((r,a),(r,c),(r-w,c),(r-w,a))];b.face([(X,y+f(X,Z_),Z_) for X,Z_ in e],m)
def ball(b,r,x,y,z,m,nu=None,nv=None,sz=1.,rib=0):
    nu=nu or q(32,10,5);nv=nv or q(20,6,3)
    b.lathe([((r-(rib if i%2 and 0<i<nv else 0))*math.sin(math.pi*i/nv),z-r*sz*math.cos(math.pi*i/nv)) for i in range(nv+1)],m,nu,x,y)
def bar(b,x0,x1,y0,y1,z0,z1,m,r=.006,skip=''):
    """box with bevelled long edges at lod 2"""
    if L<2 or r<=0:b.box(x0,x1,y0,y1,z0,z1,m,skip);return
    try:props.cbox(b,x0,x1,y0,y1,z0,z1,m,r,skip)
    except Exception:b.box(x0,x1,y0,y1,z0,z1,m,skip)
def both(b):
    for r in(0,180):
        with b.at(0,0,0,r):yield r
def lin(b,p,qq,w,m,y=-.002):
    """flat stroke between two points in the x-z plane"""
    d=math.dist(p,qq)
    if d<1e-6:return
    n=(-(qq[1]-p[1])/d*w/2,(qq[0]-p[0])/d*w/2);b.face([(p[0]-n[0],y,p[1]-n[1]),(qq[0]-n[0],y,qq[1]-n[1]),(qq[0]+n[0],y,qq[1]+n[1]),(p[0]+n[0],y,p[1]+n[1])],m)
def arrow(b,x,z,w,h,m,d=1,y=-.002):
    """solid triangle pointing to d*x"""
    P=[(x-d*w/2,z-h/2),(x+d*w/2,z),(x-d*w/2,z+h/2)];poly(b,P if d>0 else P[::-1],m,y)
def thin(b,pts,r,m,seg=6,cl=False):pipe(b,pts,r,m,q(seg,4 if seg>4 else 3,3),cl,cap=not cl and L==2)
def soften(name,**k):
    """Cycles only: node inputs of a plain material"""
    n=mat(name).node_tree.nodes['Principled BSDF']
    for a,v in k.items():
        i=n.inputs.get(a.replace('_',' '))
        if i:i.default_value=v
def stone(*names):
    """Cycles only: stains and grain on plain stone (the web takes the flat colour)"""
    for n in names:
        nt=mat(n).node_tree;p=nt.nodes['Principled BSDF']
        if p.inputs['Base Color'].links:continue
        c=PLAIN[n][0];N=nt.nodes.new;Lk=nt.links.new;co=N('ShaderNodeTexCoord');a=N('ShaderNodeTexNoise');a.inputs['Scale'].default_value=3.2;a.inputs['Detail'].default_value=9;a.inputs['Roughness'].default_value=.72;g=N('ShaderNodeTexNoise');g.inputs['Scale'].default_value=170;Lk(co.outputs['Object'],a.inputs['Vector']);Lk(co.outputs['Object'],g.inputs['Vector'])
        r=N('ShaderNodeMapRange');[setattr(r.inputs[i],'default_value',v) for i,v in((1,.34),(2,.66),(3,.66),(4,1.16))];Lk(a.outputs[0],r.inputs[0]);r2=N('ShaderNodeMapRange');[setattr(r2.inputs[i],'default_value',v) for i,v in((1,.3),(2,.7),(3,.80),(4,1.18))];Lk(g.outputs[0],r2.inputs[0]);m=N('ShaderNodeMath');m.operation='MULTIPLY';Lk(r.outputs[0],m.inputs[0]);Lk(r2.outputs[0],m.inputs[1])
        x=N('ShaderNodeVectorMath');x.operation='SCALE';x.inputs[0].default_value=c;Lk(m.outputs[0],x.inputs['Scale']);Lk(x.outputs[0],p.inputs['Base Color']);bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=.25;bu.inputs['Distance'].default_value=.003;Lk(g.outputs[0],bu.inputs['Height']);Lk(bu.outputs[0],p.inputs['Normal'])
def cloth_mats():
    for n in PLAIN:
        if n.startswith(('s_b','s_g')) and PLAIN[n][1]==.8:soften(n,Specular_IOR_Level=.1)
# ================================================================ lamps
def crook_pole(b,top=4.0,s=1):
    """type A 单球弯臂灯: globe on side s"""
    k='s_black';lite=L==1 and 'banner' in b.name;n=6 if lite else q(24,8,4)
    if L:b.lathe([(.105,0),(.105,.018),(.082,.022),(.080,1.13),(.086,1.135),(.086,1.155),(.078,1.165),(.052,1.235),(.050,1.24),(.050,top),(0,top)] if L==2 else [(.08,0),(.08,1.15),(.05,1.235),(.05,top),(0,top)],k,n)
    else:b.lathe([(.08,0),(.08,1.2),(.05,1.2),(.05,top)],k,4);
    R=.26;xl=.185;zb=3.62;xc=xl+R;N=5 if lite else q(20,7,3)
    P=[(s*xl,0,3.19),(s*xl,0,zb)]+[(s*(xc-R*math.cos(math.pi*i/N)),0,zb+R*math.sin(math.pi*i/N)) for i in range(1,N)]+[(s*(xl+2*R),0,zb),(s*(xl+2*R),0,3.52)]
    if L:pipe(b,P,.0155,k,3 if lite else q(10,5,3),cap=L==2)
    else:pipe(b,[P[0],P[2],P[4],P[-1]],.016,k,3,cap=False)
    for z in(3.46,3.21)[:q(2,2,0)]:
        pipe(b,[(s*.045,0,z),(s*(xl+.02),0,z)],.013,k,q(8,4,3))
        if L==2:b.lathe([(.052,z-.022),(.060,z-.02),(.060,z+.02),(.052,z+.022)],k,24);b.cyl(.010,z-.012,z+.012,'s_galv',s*.0,-.062,6)
    x=s*(xl+2*R)
    if L:b.lathe([(0,3.455),(.105,3.455),(.105,3.478),(.085,3.49),(.035,3.505),(.03,3.54),(0,3.54)] if L==2 else [(.10,3.455),(.10,3.48),(.02,3.51)],k,q(24,8,4),x)
    if L==2:
        ball(b,.2,x,0,3.275,'s_clear',48,44,1.,.0022);b.cyl(.035,3.40,3.455,'s_galv',x,0,14);b.lathe([(0,3.235),(.028,3.245),(.04,3.28),(.034,3.33),(.022,3.40)],'s_bulb',14,x);b.lathe([(0,3.045),(.016,3.05),(.02,3.075),(.012,3.08)],'s_clear',10,x)
        soften('s_clear',Alpha=.24,Roughness=.08)
    else:ball(b,.2,x,0,3.275,'s_clear',*((8,5) if lite else ()))
@asset('lamp_crook')
def _(b):crook_pole(b)
def five_pole(b):
    """type B 五球灯 of the main axis"""
    k='s_black';n=6 if L==1 and 'banner' in b.name else q(24,8,4)
    b.lathe([(.19,0),(.19,.03),(.125,.035),(.125,.98),(.13,.985),(.13,1.01),(.105,1.05),(.080,1.09),(.078,4.55),(.10,4.555),(.10,4.60),(.115,4.605),(.115,4.64),(.085,4.65)] if L==2 else [(.125,0),(.125,1.0),(.08,1.08),(.078,4.62)] if L else [(.10,0),(.08,4.6)],k,n)
    lite=L==1 and 'bannerpole' in b.name
    for i in range(4):
        with b.at(0,0,0,45+90*i):
            if L:bar(b,.05,.53,-.028,.028,3.985,4.065,k,.004,'w')
            else:b.face([(.05,0,4.0),(.53,0,4.0),(.53,0,4.07),(.05,0,4.07)],k)
            if L:b.lathe([(0,3.88),(.048,3.88),(.048,4.17),(.074,4.18),(.074,4.225),(.06,4.24)] if L==2 else [(.05,3.88),(.05,4.24)],k,4 if lite else q(18,6,3),.53)
            if L==2:
                b.lathe([(.055,4.24),(.078,4.25),(.078,4.262)],k,18,.53)
            ball(b,.2,.53,0,4.425,'s_cream',6 if lite else q(32,9,4),4 if lite else q(20,6,2),.94)
    ball(b,.2,0,0,4.835,'s_cream',6 if lite else q(32,9,4),q(20,6,2),.94)
    if L==2:
        soften('s_cream',Subsurface_Weight=.25);b.box(-.05,.05,-.132,-.124,.35,.75,k);[b.cyl(.012,.03,.05,'s_galv',.158*math.cos(a),.158*math.sin(a),6) for a in(.785,2.356,3.927,5.498)]
        for z in(4.3,3.7,1.2):b.lathe([(.079,z),(.088,z+.004),(.088,z+.03),(.079,z+.034)],k,24)
@asset('lamp_five')
def _(b):five_pole(b)
def road_mast(b,h=8.,arm=1.35,m='s_galv'):
    n=q(20,8,4)
    if L==2:
        b.box(-.19,.19,-.19,.19,0,.02,m,'b');[b.cyl(.016,.02,.055,m,sx*.15,sy*.15,6) for sx in(-1,1) for sy in(-1,1)];[b.box(-.004,.004,s*.10,s*.16,.02,.12,m) for s in(-1,1)]
        bar(b,-.05,.05,-.108,-.09,.45,.85,m,.004)
    b.lathe([(.10,0),(.099,.3),(.052,h-.45)],m,n)
    N=q(8,4,2);P=[(0,0,h-.46)]+[(arm*(i/N)**1.5*.72,0,h-.46+.42*math.sin(math.pi/2*i/N)) for i in range(1,N+1)]+[(arm,0,h+.02)];pipe(b,P,.050,m,q(14,6,3),r2=.028,cap=False)
    return P[-1]
@asset('lamp_road')
def _(b):
    """type C: grey tapered mast, upward arm towards +x, flat cobra head"""
    x,_,z=road_mast(b);W=[(-.05,.032,.03,.02),(.10,.045,.045,.03),(.22,.12,.07,.045),(.48,.14,.075,.05),(.66,.10,.05,.035),(.72,.03,.02,.015)];n=q(14,6,4);W=W if L else [W[0],W[2],W[-1]]
    R=[[(x+u,w*math.cos(2*math.pi*j/n),z+.02+u*.05+(up if math.sin(2*math.pi*j/n)>0 else dn)*math.sin(2*math.pi*j/n)) for j in range(n)] for u,w,up,dn in W]
    for A,C_ in zip(R,R[1:]):
        for j in range(n):b.face([A[j],A[(j+1)%n],C_[(j+1)%n],C_[j]],'s_head',None,True)
    b.face(R[-1],'s_head')
    if L==2:b.face([(x+.62,.085,z-.012),(x+.62,-.085,z-.012),(x+.24,-.095,z-.036),(x+.24,.095,z-.036)],'s_bulb')
@asset('lamp_sports')
def _(b):
    """type C2 (C楼 square): white-grey mast with a wedge-shaped top and a ribbed teardrop head"""
    m='s_mast';n=q(20,8,4)
    b.lathe([(.17,0),(.17,.02),(.075,.03),(.07,4.4)] if L==2 else [(.075,0),(.07,4.4)],m,n);b.lathe([(.078,4.36),(.078,4.44)],m,n) if L==2 else None
    P=[(-.07,4.4),(.07,4.4),(.07,5.45),(.20,5.93),(.52,5.80),(.52,5.88),(-.16,6.12)];b.xz(P,-.045,.045,m)
    W=[(.48,.03,.03),(.60,.10,.05),(.78,.155,.07),(.98,.14,.06),(1.12,.05,.03)];n=q(16,6,4);W=W if L else W[::2]
    R=[[(u,w*math.cos(2*math.pi*j/n),5.84-(u-.5)*.22+(h if math.sin(2*math.pi*j/n)>0 else h*.6)*math.sin(2*math.pi*j/n)) for j in range(n)] for u,w,h in W]
    for A,C_ in zip(R,R[1:]):
        for j in range(n):b.face([A[j],A[(j+1)%n],C_[(j+1)%n],C_[j]],'s_head',None,True)
    b.face(R[-1],'s_head')
    if L==2:
        for i in range(5):u=.66+i*.075;w=.15-.012*abs(i-2.5);b.box(u,u+.012,-w*.8,w*.8,5.84-(u-.5)*.22+.03,5.84-(u-.5)*.22+.082,'s_galv')
@asset('lamp_trumpet')
def _(b):
    """type D: upturned cone on a black post (紫荆 dormitory yards)"""
    k='s_black';n=q(32,12,6)
    b.lathe([(.13,0),(.13,.02),(.095,.03),(.095,1.0),(.10,1.01),(.10,1.04),(.08,1.08),(.078,3.36),(.10,3.37),(.10,3.41),(.084,3.42),(.088,3.47),(.115,3.56),(.150,3.72),(.185,3.84),(.262,3.945),(.275,3.95),(.275,4.0),(.255,4.0)] if L==2 else [(.095,0),(.095,1.04),(.078,1.08),(.078,3.4),(.12,3.56),(.19,3.84),(.27,3.95),(.27,4.0)] if L else [(.085,0),(.08,3.4),(.27,3.95)],k,n)
    b.lathe([(.255,4.0),(.24,3.99),(0,4.02)] if L==2 else [(.27,q(4,4,3.95)),(0,4.0)],'s_milk' if L else k,n)
    if L==2:
        for i in range(8):
            with b.at(0,0,0,45*i):pipe(b,[(.118,0,3.56),(.153,0,3.72),(.188,0,3.84),(.262,0,3.94)],.006,k,5)
@asset('lamp_bell')
def _(b):
    """type E: crook with bell shade, west gate"""
    k='s_black';b.lathe([(.12,0),(.12,.02),(.078,.03),(.075,1.05),(.08,1.06),(.08,1.08),(.052,1.14),(.05,3.42),(.058,3.425),(.058,3.45),(0,3.47)] if L==2 else [(.075,0),(.075,1.08),(.05,1.14),(.05,3.45),(0,3.46)] if L else [(.065,0),(.05,3.45)],k,q(20,8,4))
    N=q(18,7,3);R=.26;P=[(.10,0,3.1),(.10,0,3.6)]+[(.10+R-R*math.cos(math.pi*i/N),0,3.6+R*math.sin(math.pi*i/N)) for i in range(1,N)]+[(.10+2*R,0,3.6),(.10+2*R,0,3.52)];pipe(b,P,.018,k,q(10,5,3),cap=L==2);x=.10+2*R
    for z in(3.15,3.38)[:q(2,2,0)]:pipe(b,[(.04,0,z),(.115,0,z)],.013,k,q(8,4,3))
    b.lathe([(.205,3.245),(.20,3.255),(.175,3.27),(.125,3.32),(.10,3.38),(.085,3.44),(.045,3.48),(.03,3.49),(.03,3.54),(0,3.55)] if L==2 else [(.20,3.25),(.11,3.35),(.08,3.45),(.02,3.53)] if L else [(.20,3.25),(.03,3.5)],k,q(28,10,6),x)
    b.lathe([(0,3.215),(.05,3.225),(.075,3.26),(.20,3.246)] if L==2 else [(0,3.24),(.20,3.25)],'s_bulb',q(28,10,6),x)
@asset('lamp_lawn')
def _(b):
    """type F 草坪灯 in the mall hedges"""
    k='s_black';h=.11
    if L==0:b.box(-h,h,-h,h,0,.62,k,'bt');b.box(-.095,.095,-.095,.095,.62,.87,'s_cream','bt');b.box(-.125,.125,-.125,.125,.87,.95,k);return
    bar(b,-h,h,-h,h,0,.60,k,.004,'b');b.box(-.092,.092,-.092,.092,.60,.875,'s_milk','bt')
    for sx in(-1,1):
        for sy in(-1,1):b.box(sx*.082,sx*h,sy*.082,sy*h,.60,.875,k,'bt')
    bar(b,-.128,.128,-.128,.128,.875,.95,k,.006)
    if L==2:
        for r in range(4):
            with b.at(0,0,0,90*r):[b.box(-.092,.092,-.105,-.094,.64+.055*i,.648+.055*i,k) for i in range(4)];b.box(-.0025,.0025,-.1115,-.11,.02,.58,'s_blackrail')
@asset('lamp_library')
def _(b):
    """type H, west door of the old library (cast columns, balls)"""
    if L==2:return props.library_lamp()
    m='p_lampblue';b.lathe([(.25,0),(.25,.22),(.17,.25),(.10,.43),(.085,.55),(.085,1.2),(.17,1.37),(.17,1.42),(.07,1.5),(.10,1.70)] if L else [(.22,0),(.10,.4),(.09,1.7)],m,q(8,8,4),smooth=False)
    for i in range(3):
        with b.at(0,0,0,-30+120*i):
            if L:b.box(.05,.28,-.045,.045,1.34,1.46,m);b.lathe([(.05,1.22),(.06,1.38)],m,6,.215)
            ball(b,.112,.215,0,1.66,'globe',q(12,10,4),q(8,6,2))
    ball(b,.172,0,0,1.87,'globe',q(12,10,5),q(8,6,3))
@asset('lamp_hydraulic')
def _(b):
    """新水利館 door: fluted stone pillar with an iron crown of five bud-shaped glasses (stands on the stair wall)"""
    s='s_pillar'
    if L==2:
        n=48;p=lambda r,z,j:(lambda a,k:((r-k)*math.cos(a),(r-k)*math.sin(a),z))(2*math.pi*j/n,.012*(j%4==0));b.box(-.24,.24,-.24,.24,0,.16,s,'b');b.lathe([(.225,.16),(.225,.19),(.20,.22)],s,8,smooth=False)
        for z0,z1,r0,r1 in((.2,1.72,.19,.165),):
            for j in range(n):b.face([p(r0,z0,j),p(r0,z0,j+1),p(r1,z1,j+1),p(r1,z1,j)],s)
        b.lathe([(.165,1.70),(.20,1.74),(.20,1.80),(.18,1.84),(.21,1.88),(.21,1.94),(0,1.94)],s,32)
    else:b.box(-.24,.24,-.24,.24,0,.18,s,'b') if L else None;b.lathe([(.19,.18 if L else 0),(.165,1.72),(.2,1.8),(.2,1.94),(0,1.94)] if L else [(.2,0),(.18,1.94)],s,q(8,8,4))
    i2='s_iron2';b.lathe([(.05,1.94),(.05,2.06),(.12,2.09),(.05,2.14),(.04,2.24)],i2,q(20,8,4)) if L else None
    for i in range(5):
        x,z=(.24,2.22) if i<4 else (0,2.32)
        with b.at(0,0,0,45+90*i):
            if i<4 and L:thin(b,[(.04,0,2.08),(.14,0,2.04),(.22,0,2.08),(.24,0,2.20)],.016,i2,8)
            if L:b.lathe([(.02,z-.03),(.055,z),(.05,z+.01)],i2,q(14,6,4),x)
            pr=[(.045,z),(.085,z+.05),(.098,z+.10),(.085,z+.16),(.05,z+.21),(0,z+.225)] if L else [(.05,z),(.095,z+.1),(0,z+.22)]
            if L==2:   # petals
                n=16
                for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
                    for j in range(n):
                        f=lambda r,zz,j:(x+(r*(1+.07*(j%2)))*math.cos(2*math.pi*j/n),(r*(1+.07*(j%2)))*math.sin(2*math.pi*j/n),zz);P=[f(r0,z0,j),f(r0,z0,j+1),f(r1,z1,j+1),f(r1,z1,j)];b.face(P if r1>0 else P[:3],'s_bud',None,True)
            else:b.lathe(pr if i<9 and L else pr,'s_bud',q(8,7,4),x)
@asset('lamp_ground')
def _(b):
    b.lathe([(.12,0),(.12,.006),(.095,.008)],'s_stainless',q(28,12,6));b.lathe([(.095,.007),(0,.009)],'s_bulb',q(28,12,6))
# ================================================================ banners
def seal(b,x,z,r,m,warp=None):
    """清华大学校徽 outline: rings, star, motto, ring lettering"""
    ring(b,x,z,r,r*.045,m,-.0035,q(40,8,6),warp)
    if L==0:return
    if L==1:ring(b,x,z,r*.60,r*.28,m,-.0035,5);return
    ring(b,x,z,r*.90,r*.02,m,-.0035,40,warp);ring(b,x,z,r*.66,r*.03,m,-.0035,36,warp);ring(b,x,z,r*.34,r*.02,m,-.0035,28,warp)
    f=warp or(lambda x,z:0);P=[(x+(r*.26 if i%2==0 else r*.10)*math.sin(math.pi*i/5),z+(r*.26 if i%2==0 else r*.10)*math.cos(math.pi*i/5)) for i in range(10)]
    for i in range(10):a,c=P[(i+1)%10],P[i];b.face([(x,-.0035+f(x,z),z),(a[0],-.0035+f(*a),a[1]),(c[0],-.0035+f(*c),c[1])],m)
    for s,a0,da,R,h,fo in(('自强不息厚德載物',-22.5,45,.50,.24,'wei'),('學大華清',52,-34.7,.78,.21,'wei'),):
        for i,ch in enumerate(s):a=a0+da*i;t=math.radians(a);T(b,ch,x+R*r*math.sin(t),z+R*r*math.cos(t),h*r,m,fo,rot=a,mid=True,y=-.0035,warp=warp,cap=(60,0,0),lo=None)
    s='TSINGHUA UNIVERSITY'
    for i,ch in enumerate(s):
        if ch!=' ':a=250-140*i/(len(s)-1);t=math.radians(a);T(b,ch,x+.78*r*math.sin(t),z+.78*r*math.cos(t),.17*r,m,'latb',rot=a+180,mid=True,y=-.0035,warp=warp,cap=(40,0,0),lo=None)
def banner(b,s,w,H,zt,kind,x0=.075,seed=1):
    """flag on side s (+1/-1) of a pole; every flag is printed on both faces"""
    rng=random.Random(seed);W='s_bartext'
    wave=lambda X,Z_:0 if L<2 else (.016*math.sin((X*s-x0)/w*3.6+(zt-Z_)/H*2.6+seed)*math.sin(math.pi*min(1,max(0,(zt-Z_)/H)))+.006*math.sin((X*s)*21+Z_*3))
    for sg in(1,-1):
        with b.at(0,0,0,0 if sg>0 else 180):
            f=lambda X,Z_:sg*wave(sg*X,Z_);xa,xb=sorted((sg*s*x0,sg*s*(x0+w)));zb=zt-H
            def cloth(cols,z0=0.,z1=1.):
                """cols: material per height band from the top"""
                if L and isinstance(cols,str):cols=[f's_g{cols}{i}' for i in(range(16) if L==2 else (1,6,10,14))]
                elif isinstance(cols,str):cols=[f's_g{cols}5']
                n=len(cols);nx=q(8,1,1);R=q(max(1,round(16*(z1-z0)/n)),1,1)
                for i in range(n):
                    for r in range(R):
                        t0,t1=z0+(z1-z0)*(i+r/R)/n,z0+(z1-z0)*(i+(r+1)/R)/n
                        for j in range(nx):
                            u0,u1=xa+(xb-xa)*j/nx,xa+(xb-xa)*(j+1)/nx;A,C_=zt-H*t1,zt-H*t0;b.face([(u0,-.0012+f(u0,A),A),(u1,-.0012+f(u1,A),A),(u1,-.0012+f(u1,C_),C_),(u0,-.0012+f(u0,C_),C_)],cols[i],None,L==2)
            k=dict(warp=f,y=-.005);cx=lambda u:xa+(xb-xa)*u;cz=lambda v:zt-H*v
            if kind=='qinghua':                                  # aud07: 清華 in running script, flowers at the foot
                cloth('qinghua')
                T(b,'清',cx(.37),cz(.18),.28*H,W,'xing',mid=True,cap=(500,54,0),**k);T(b,'華',cx(.54),cz(.42),.27*H,W,'xing',mid=True,cap=(500,54,0),**k)
                T(b,'Tsinghua University',cx(.07),cz(.58),.088*H,'s_blav','tim',rot=90,mid=True,cap=(60,0,0),lo='bar',**k)
                if L:
                    for i in range(q(46,3,0)):       # heads of fine petals, dense at the lower right
                        u,v=cx(1-.72*rng.random()**1.4),cz(.985-.34*rng.random()**1.5);r=.022+.030*rng.random() if L==2 else .085;n=q(8,5,3);a0=rng.random()*6
                        for j in range(n):
                            a=a0+2*math.pi*j/n;e_=q(.16,.45,1);P=[(u,v),(u+r*.8*math.cos(a-e_),v+r*.8*math.sin(a-e_)),(u+r*1.2*math.cos(a+.1),v+r*1.2*math.sin(a+.1)),(u+r*.8*math.cos(a+e_),v+r*.8*math.sin(a+e_))];P=[(min(xb-.004,max(xa+.004,X)),max(zb+.01,Z_)) for X,Z_ in P];b.face([(X,-.004+f(X,Z_),Z_) for X,Z_ in P],'s_bmag' if i%3 else 's_bmag2')
            elif kind=='crest':                                  # aud11, School of Law
                cloth('crest');seal(b,cx(.49),cz(.165),.34*w,W,f)
                for i,ch in enumerate('清華大学'):T(b,ch,cx((.64,.65,.68,.70)[i]),cz((.385,.53,.66,.79)[i]),(.155,.15,.12,.135)[i]*H,W,'xing',mid=True,cap=(500,(30,46,10,24)[i] if b.name.endswith('pink') else (36,56,12,28)[i],0),**k)
                T(b,'Tsinghua University',cx(.335),cz(.575),.066*H,W,'tim',rot=90,mid=True,cap=(80,0,0),lo='bar',**k)
            elif kind in('motto','pink'):
                c=('s_bred','s_bor','s_bor2','s_bor3','s_byel') if kind=='motto' else ('s_bpink','s_bpink','s_bpink2','s_bpink3','s_bpink4')
                cloth(kind)
                for u,v0,s_ in((.70,.125,'自强不息'),(.30,.232,'厚德載物')):
                    for i,ch in enumerate(s_):T(b,ch,cx(u),cz(v0+.107*i),.098*H,W,'wei',mid=True,cap=(300,(18 if ch in '不自物' else 25)-(6 if kind=='pink' else 0),0),**k)
                if L:   # the old gate fading out at the foot
                    n=q(14,5,3);ux,vz=cx(.55),zb;R0,R1=.40*w,.52*w
                    for i in range(n):
                        a,e=math.pi*i/n,math.pi*(i+1)/n;P=[(ux+R*math.cos(t),vz+R*.9*math.sin(t)) for R,t in((R0,a),(R1,a),(R1,e),(R0,e))];P=[(min(xb,max(xa,X)),Z_) for X,Z_ in P];b.face([(X,-.004+f(X,Z_),Z_+.002) for X,Z_ in P],c[3])
                        P=[(ux,vz),(ux+R0*math.cos(a),vz+R0*.9*math.sin(a)),(ux+R0*math.cos(e),vz+R0*.9*math.sin(e))];b.face([(X,-.004+f(X,Z_),Z_+.002) for X,Z_ in P],c[4])
                    if L==2:
                        for z0,z1,m_ in((.205,.225,3),(.30,.31,3),(.335,.36,3)):
                            for j in range(6):b.face([(X,-.004+f(X,Z_),Z_) for X,Z_ in((cx(j/6),zb+z0*H),(cx((j+1)/6),zb+z0*H),(cx((j+1)/6),zb+z1*H),(cx(j/6),zb+z1*H))],c[m_])
                        for i,ch in enumerate('園華清'):T(b,ch,cx(.22+.28*i),zb+.262*H,.052*H,'s_bred','wei',mid=True,cap=(80,0,0),**k)
            elif kind in('grey','maroon'):                       # main square: small print, only UNIVERSITY is legible
                g=kind=='grey';cloth(['s_bgrey' if g else 's_bmaroon']);ink='s_text' if g else W
                Tv(b,'清華大学',cx(.76),cz(.10),.13*w*1.4,ink,'wei',cap=(200,32,0),**k);T(b,'TSINGHUA',cx(.46),cz(.36),.16*w*1.3,ink,'latb',rot=90,mid=True,cap=(60,12,0),lo='bar',**k);T(b,'UNIVERSITY',cx(.22),cz(.42),.16*w*1.3,ink,'latb',rot=90,mid=True,cap=(60,12,0),lo='bar',**k)
                if L:ring(b,cx(.6),cz(.88),.17*w,.05*w,'s_bmaroon' if g else 's_bpink',-.004,q(24,8,4),f)
            elif kind in('dusk','cyan'):                         # west gate, road masts
                cloth(kind)
                if kind=='cyan':Tv(b,'富强',cx(.70),cz(.12),.24*w,W,'wei',cap=(300,60,0),**k);Tv(b,'文明',cx(.36),cz(.24),.24*w,W,'wei',cap=(300,50,0),**k)
                elif L:         # four short columns of print, not legible in the photo
                    for i in range(4):
                        for j in range(q(7,2,0)):
                            v=.10+.05*i+.062*j if L==2 else .10+.05*i+.2*j;u=.80-.2*i;P=[(cx(u-.04),cz(v+(.045 if L==2 else .17))),(cx(u+.04),cz(v+(.045 if L==2 else .17))),(cx(u+.04),cz(v)),(cx(u-.04),cz(v))];b.face([(X,-.004+f(X,Z_),Z_) for X,Z_ in P],W)
def flags(b,left,right,w,H,zt,rp=.05,bar_='s_rail',x0=None):
    x0=x0 or rp+.03
    for z in(zt+.008,zt-H-.008):
        if L==1:b.box(-(x0+w+.05),x0+w+.05,-.011,.011,z-.011,z+.011,bar_,'ew')
        if L==2:thin(b,[(-(x0+w+.05),0,z),(x0+w+.05,0,z)],.011,bar_,8)
        if L==2:b.lathe([(rp+.001,z-.03),(rp+.012,z-.028),(rp+.012,z+.028),(rp+.001,z+.03)],'s_black',20)
    banner(b,-1,w,H,zt,left,x0,1);banner(b,1,w,H,zt,right,x0,2);cloth_mats()
@asset('bannerpole_purple')
def _(b):crook_pole(b,s=-1);flags(b,'qinghua','qinghua',.55,1.10,2.86)
@asset('bannerpole_red')
def _(b):crook_pole(b,s=-1);flags(b,'crest','motto',.55,1.58,3.02,bar_='s_black')
@asset('bannerpole_pink')
def _(b):five_pole(b);flags(b,'pink','crest',.55,1.70,3.80,.08)
@asset('bannerpole_grey')
def _(b):five_pole(b);flags(b,'grey','maroon',.60,1.70,3.80,.08)
@asset('bannerpole_cyan')
def _(b):ASSET_road(b);flags(b,'dusk','cyan',.60,1.50,5.0,.08)
def ASSET_road(b):
    road_mast(b);x,z=1.35,8.02;b.lathe([(.04,z-.03),(.14,z-.01),(.12,z+.06),(0,z+.08)],'s_head',q(16,8,4),x+.3);b.box(x-.03,x+.3,-.03,.03,z-.01,z+.04,'s_head')
# ================================================================ road name signs
ROADS=[('学堂路','XUETANG LU','NS'),('清华路','QINGHUA LU','EW'),('新民路','XINMIN LU','NS'),('至善路','ZHISHAN LU','EW'),('日新路','RIXIN LU','EW'),('明德路','MINGDE LU','NS'),('近春路','JINCHUN LU','NS'),('熙春路','XICHUN LU','NS'),('光华路','GUANGHUA LU','NS'),('紫荆路','ZIJING LU','EW')]
ROAD_ROT=dict(EW=0,NS=-90)   # degrees about z so that -x of the sign points to 西 / 北
def _road(b,zh,py,ax):
    W,H,z=.75,.40,2.20;ends=(('北','N'),('南','S')) if ax=='NS' else (('西','W'),('东','E'))
    b.lathe([(.075,0),(.075,.008),(.040,.012),(.038,.02),(.038,1.90),(.026,1.985),(.026,2.004)] if L==2 else [(.038,0),(.038,1.90),(.028,2.004)] if L else [(.036,0),(.036,2.0)],'s_steelp',q(24,8,3))
    for side,r in enumerate((0,180)):
        with b.at(0,0,z,r):
            if L==2:
                N=6;F=[(rr(W,H,.062,n=N),-.002),(rr(W,H,.062,n=N),-.026),(rr(W-.004,H-.004,.060,n=N),-.032),(rr(W-.014,H-.014,.055,n=N),-.036),(rr(W-.030,H-.030,.047,n=N),-.036),(rr(W-.040,H-.040,.042,n=N),-.032),(rr(W-.044,H-.044,.040,n=N),-.0255)]
                for (A,ya),(C_,yc) in zip(F,F[1:]):
                    for i in range(len(A)):j=(i+1)%len(A);b.face([(A[i][0],ya,A[i][1]),(A[j][0],ya,A[j][1]),(C_[j][0],yc,C_[j][1]),(C_[i][0],yc,C_[i][1])],'s_steelp',None,True)
                poly(b,[(-x,z) for x,z in rr(W,H,.062)],'s_steelp',-.002) if 0 else None;poly(b,rr(W-.044,H-.044,.042),'s_signpurple',-.026);y=-.0275
                poly(b,rr(W-.066,H-.066,.032),'s_whitep',y,[rr(W-.078,H-.078,.027)])
                for sx in(-1,1):b.cyl(.005,-.001,.001,'s_galv',0,0,6) if 0 else None
            elif L==1:
                P=rr(W,H,.062,n=2);n=len(P)
                for i in range(n):p,e=P[i],P[(i+1)%n];b.face([(p[0],0,p[1]),(e[0],0,e[1]),(e[0],-.03,e[1]),(p[0],-.03,p[1])],'s_steelp')
                poly(b,P,'s_steelp',-.03);poly(b,rr(W-.044,H-.044,.042,n=1),'s_signpurple',-.032);y=-.034
            else:Q(b,-W/2,W/2,-H/2,H/2,'s_signpurple',-.02);Q(b,-.21,.21,-.03,.10,'s_whitep',-.024);b.face([(-W/2,0,H/2),(-W/2,-.02,H/2),(W/2,-.02,H/2),(W/2,0,H/2)],'s_steelp');continue
            [T(b,ch,(i-1)*.142,.045,.140,'s_whitep','heim',mid=True,y=y,cap=(400,60,0)) for i,ch in enumerate(zh)];T(b,py,0,-.110,.066,'s_whitep','latn',mid=True,y=y,cap=(99,9,0),sp=1.22)
            for d in(-1,1):
                e=ends[(0 if d<0 else 1)^side];x=d*.292;w_=.092;P=[(x+d*.046,.0),(x-d*.004,.062),(x-d*.004,.036),(x-d*.046,.036),(x-d*.046,-.036),(x-d*.004,-.036),(x-d*.004,-.062)];poly(b,P if d<0 else P[::-1],'s_whitep',y)
                if L==2:T(b,e[0],x-d*.005+(-.014 if d<0 else .016),0,.040,'s_signpurple','heib',mid=True,y=y-.001,cap=(200,0,0));T(b,e[1],x-d*.005+(.022 if d<0 else -.022),0,.032,'s_signpurple','latn',mid=True,y=y-.001,cap=(60,0,0))
for i_,r_ in enumerate(ROADS):asset(f'sign_road_{i_+1}',*r_)(_road)
# ================================================================ wayfinding slabs 双语导视 (2016-17)
def slab(b,W,H=2.0,D=.10,e=.018):
    """white aluminium panels, magenta edge strips"""
    if L==2:
        b.box(-W/2+.03,W/2-.03,-D/2+.02,D/2-.02,0,.05,'s_tile','bt')
    z0=.04 if L==2 else 0
    for s in(-1,1):b.box(s*W/2,s*(W/2-e),-D/2,D/2,z0,H,'s_magenta','' if L==2 else 'b')
    b.box(-W/2+e,W/2-e,-D/2+.004,D/2-.004,z0,H-.004,'s_panel','ew' if L==2 else 'ewb')
def tiles(b,W,H,left,right,m,y,big=.068):
    for d,(c,en) in((-1,left),(1,right)):
        x=d*(W/2-.147) if big>.06 else d*(W/2-.075);z=H-.105;Q(b,x-big/2,x+big/2,z-big/2,z+big/2,m,y)
        if L==2:T(b,c,x,z+.010,big*.58,'s_panel','hei',mid=True,y=y-.001,cap=(200,0,0));T(b,en,x,z-.029*big/.068,big*.27,'s_panel','lat',y=y-.001,cap=(40,0,0),mid=True)
        if big>.06:arrow(b,d*(W/2-.075),z,.034,.050,m,d,y)
def rows(b,W,H,R,y,z0=.24,pitch=.125,one=False,bars=False):
    """R: (中文, English or [two lines], metres, arrow)"""
    for i,(zh,en,dist,ar) in enumerate(R):
        z=H-z0-pitch*i;x=-W/2+.113
        if L:Q(b,-W/2+.03,W/2-.03,z+(.052 if not one else .062),z+(.0535 if not one else .0635),'s_rule',y+.0005)
        T(b,zh,x,z,.046,'s_text','heim' if L==1 else 'hei','l',y,cap=(220,13 if one else 25,0),lo='bar' if bars else 'text')
        if one:
            ln=en if isinstance(en,list) else [en]
            for j,e in enumerate(ln):T(b,e,x+max(.20,.047*len(zh)+.03),z+(.022-.03*j if len(ln)>1 else .004),.026,'s_text','lat','l',y,cap=(40,0,0),lo='bar')
        else:T(b,en,x,z-.045,.026,'s_text','lat','l',y,cap=(40,0,0),lo='bar')
        if dist:T(b,dist,W/2-.032,z+.004,.026,'s_text','lat','r',y,cap=(40,0,0),lo='bar')
        if ar and L==2:lin(b,(-W/2+.045,z+.014),(-W/2+.085,z+.014),.003,'s_text',y);lin(b,(-W/2+.068,z+.032),(-W/2+.086,z+.0135),.003,'s_text',y);lin(b,(-W/2+.068,z-.004),(-W/2+.086,z+.0145),.003,'s_text',y)
XT=[('校团委','Youth League Committee','10m',1),('文北楼','Wenbei Building','100m',0),('资产管理处','Office of Asset Management','200m',0),('房屋管理服务中心','Housing Service and Management Center','200m',0),('新水利馆','New Building of Hydraulic Engineering','200m',0),('大礼堂','Auditorium','350m',0),('图书馆','Tsinghua University Library','350m',0)]
@asset('sign_way_1')
def _(b):
    """path class, seen by 学堂路: exact wording"""
    W,H=.65,2.0;slab(b,W,H)
    for r in(0,180):
        with b.at(0,0,0,r):
            y=-.049;a=(('东','East'),('西','West'));a=a if r==0 else a[::-1]
            if L==0:Q(b,-.21,.20,H-1.05,H-.22,'s_mapgrey',y);Q(b,-.27,.27,H-.14,H-.07,'s_magenta',y);continue
            tiles(b,W,H,*a,'s_magenta',y);rows(b,W,H,XT,y,bars=r>0)
_MAP={}
def campus_map(b,x0,x1,z0,z1,ctr,scale,up='N',y=-.049,bld=('s_mapblue','s_mapred'),road='s_mapgrey',split=None,roads=True,minarea=300,rw=8,green=None,lines=False,maxb=999):
    """real footprints and roads (campus.json) as a printed map. up: compass direction at the top; scale: metres of panel per metre of campus"""
    c,s={'N':(1,0),'W':(0,1),'E':(0,-1),'S':(-1,0)}[up];cx,cz=(x0+x1)/2,(z0+z1)/2
    P=lambda p:(cx+((p[0]-ctr[0])*c+(p[1]-ctr[1])*s)*scale,cz+(-(p[0]-ctr[0])*s+(p[1]-ctr[1])*c)*scale);ins=lambda p:x0<=p[0]<=x1 and z0<=p[1]<=z1
    if roads:
        for w in CAMPUS['ways']:
            t=w['tags'];n=t.get('name','')
            if not('highway' in t and (n.endswith('路') or (L==2 and t['highway'] in('residential','service','tertiary') and not lines))):continue
            k=rw if n.endswith('路') else rw*.45
            pt=w['pts'] if L==2 else w['pts'][:-1][::4]+w['pts'][-1:]
            for a,e in zip(pt,pt[1:]):
                a,e=P(a),P(e)
                if ins(a) and ins(e):lin(b,a,e,k*scale,road,y-.0004)
    from mathutils.geometry import tessellate_polygon
    k=0
    for g in sorted(CAMPUS['buildings'],key=lambda g:-g['area']):
        if g['area']<minarea or k>=maxb or bld is None:continue
        o=[P(p) for p in g['outer'][0][:-1]]
        if not all(map(ins,o)):continue
        if L<2 or len(o)>14:xs=[p[0] for p in o];zs=[p[1] for p in o];o=[(min(xs),min(zs)),(max(xs),min(zs)),(max(xs),max(zs)),(min(xs),max(zs))] if L<2 else o
        poly(b,o,bld[1] if split and split(g['c']) else bld[0],y-.0010 if not lines else y-.0006);k+=1
@asset('sign_way_2')
def _(b):
    """large slab at 至善路: map (west up, as the photo's blue/red halves show) in front, list behind"""
    W,H=.90,2.0;slab(b,W,H)
    for r in(0,180):
        with b.at(0,0,0,r):
            y=-.049
            if L==0:Q(b,-.36,.36,.75,1.70,'s_mapblue' if r==0 else 's_mapgrey',y);Q(b,-.2,.2,1.84,1.92,'s_magenta',y);continue
            tiles(b,W,H,('南','South') if r==0 else ('北','North'),('北','North') if r==0 else ('南','South'),'s_tile',y,.058)
            for d in(-1,1):arrow(b,d*.235,H-.10,.040,.062,'s_magenta',d,y)
            T(b,'至善路',0,H-.125,.092,'s_text','hei',y=y,cap=(200,44,0));T(b,'ZHISHAN ROAD',0,H-.168,.032,'s_text','lat',y=y,cap=(40,0,0),lo='bar')
            if r==0:
                Q(b,-.40,.40,.82,1.76,'s_whitep',y-.0002);sc=.00098;campus_map(b,-.40,.40,.82,1.76,(80,170),sc,'W',y-.0004,split=lambda c:c[1]>235,minarea=q(250,1500,0),maxb=q(400,45,0))
                if L==2:
                    lin(b,(-.40,.82),(.40,.82),.002,'s_rule',y);[lin(b,p,e,.003,'s_magenta',y-.0016) for p,e in(((.03,1.28),(.09,1.28)),((.06,1.25),(.06,1.31)))];ring(b,.06,1.28,.024,.005,'s_magenta',y-.0016,24)
                    for i,m in enumerate(('s_mapblue','s_mapred','s_mapgreen','s_mapwater')):Q(b,-.38,-.355,.755-.045*i,.775-.045*i,m,y);Q(b,-.34,-.34+.10+.03*(i%3),.760-.045*i,.770-.045*i,'s_tile',y)   # legend not legible
                Q(b,.08,.38,.36,.70,'s_whitep',y-.0002)
                if L==2:campus_map(b,.08,.38,.36,.70,(60,330),.00115,'W',y-.0004,bld=('s_mapgrey','s_mapred'),split=lambda c:math.hypot(c[0]-60,c[1]-300)<70,minarea=300)
            else:rows(b,W,H,TS,y,.29,.098,True,bars=True)
TS=[('电子工程馆',['Building of Department of','Electronic Engineering'],'900m',0),('综合科技一号楼',['Integrated Science &','Technology Building No.1'],'1400m',0),('信息科学技术大楼',['Information Science &','Technology Building'],'700m',0),('第三~第五教室楼',['Teaching Building','No.3~No.5'],'200m',0),('人文社科图书馆',['Humanities and Social','Sciences Library'],'400m',0),
  ('校团委','Youth League Committee','400m',0),('伟清楼','Weiqing Building','400m',0),('环境学院','Building for Environmental Science','700m',0),('紫荆学生公寓区','Zijing Student Dormitory','900m',0),('学生服务中心','Student Services Center','1200m',0)]
@asset('sign_way_3')
def _(b):
    """main road class, list with one-line English (left photo of web_wayfinding.jpg)"""
    W,H=.90,2.0;slab(b,W,H)
    for r in(0,180):
        with b.at(0,0,0,r):
            y=-.049;a=(('东','East'),('西','West'));a=a if r==0 else a[::-1]
            if L==0:Q(b,-.33,.40,H-1.35,H-.22,'s_mapgrey',y);Q(b,-.38,.38,H-.14,H-.07,'s_magenta',y);continue
            tiles(b,W,H,*a,'s_magenta',y);rows(b,W,H,TS,y,.27,.112,True,bars=r>0)
# ================================================================ boards
def leg(b,x,z0,z1,m='s_galv',r=.03,y=0):b.lathe([(r,z0),(r,z1),(0,z1)],m,q(14,6,3),x,y)
@asset('board_map')
def _(b):
    """older slab at the 紫荆路 crossing: green top with the road name, plum map panel with gold roads"""
    W,H,D=.95,2.15,.14;b.box(-W/2,W/2,-D/2,D/2,q(.08,.08,0),H,'s_mast',q('','b','b'))
    if L:b.box(-W/2+.04,W/2-.04,-D/2+.03,D/2-.03,0,.08,'s_tile','bt')
    for r in(0,180):
        with b.at(0,0,0,r):
            y=-D/2-.002;Q(b,-W/2,W/2,1.28,H,'s_teal',y);Q(b,-W/2,W/2,.40,1.28,'s_plum',y)
            if L==0:continue
            T(b,'紫荆路',0,H-.145,.095,'s_tealdk','heib',y=y-.002,cap=(200,60,0),sx=1.15);T(b,'ZIJING ROAD',0,H-.19,.036,'s_tealdk','latb',y=y-.002,cap=(40,0,0),lo='bar')
            for d in(-1,1):
                for k in(-1,1):lin(b,(d*.25,H-.11+k*.035),(d*.285,H-.11),.012,'s_tealdk',y-.002)
            for i,(t,ic) in enumerate((('紫荆学生公寓',1),('C楼',1),('学生服务中心',1),('东北门(紫荆门)',0),('清芬园',1),('紫荆操场',0),('主校门',0),('西门',0))):
                z=H-.30-.068*i;T(b,t,-.20,z,.042,'s_tealdk','hei','l',y-.002,cap=(160,0,0),lo='bar')
                if ic and L==2:poly(b,circ(-.24,z+.015,.017,16),'s_tealdk',y-.002)
            campus_map(b,-.42,.42,.44,1.24,(120,-30),.00041,'N',y-.001,bld=None,road='s_goldline',rw=16,lines=True)
            if L==2:campus_map(b,-.42,.42,.44,1.24,(120,-30),.00041,'N',y-.001,bld=('s_goldline','s_goldline'),roads=False,minarea=3500,lines=True)
@asset('board_map_west')
def _(b):
    """pale blue campus map board inside the west gate"""
    b.box(-.55,.55,-.08,.08,q(.05,0,0),2.2,'s_galv',q('','b','b'))
    if L==2:b.box(-.5,.5,-.05,.05,0,.05,'s_tile','bt')
    for r in(0,180):
        with b.at(0,0,0,r):
            y=-.082;Q(b,-.49,.49,.35,2.1,'s_mapcyan',y)
            if L==0:continue
            B_=CAMPUS['boundary'];B_=B_[0] if isinstance(B_[0][0],(list,tuple)) else B_;st=q(1,max(1,len(B_)//28),1);B_=B_[::st];k=.00062;P=lambda p:(max(-.47,min(.47,(p[0]-90)*k*.72)),1.24+(p[1]+90)*k*1.12*.62)
            for a,e in zip(B_,B_[1:]+B_[:1]):lin(b,P(a),P(e),.012,'s_tealdk',y-.002)
            if L==2:campus_map(b,-.42,.42,.6,1.9,(90,-90),.00043,'N',y-.0005,bld=('s_mapblue','s_mapgreen'),split=lambda c:c[1]>400,road='s_panel',rw=14,minarea=900)
def photo(b,x0,x1,z0,z1,y,r):
    """print of a building or a lawn: sky, a mass, ground"""
    h=z1-z0;Q(b,x0,x1,z0,z1,'s_ph1',y)
    if L<2:Q(b,x0,x1,z0,z0+h*.55,r.choice(['s_ph2','s_ph3','s_ph4']),y-.0008);return
    a,c=sorted((r.uniform(.02,.45),r.uniform(.55,.98)));w=x1-x0;Q(b,x0+a*w,x0+c*w,z0+.2*h,z0+r.uniform(.55,.85)*h,r.choice(['s_ph2','s_ph4','s_ph6','s_ph5']),y-.0008);Q(b,x0,x1,z0,z0+r.uniform(.2,.38)*h,r.choice(['s_ph3','s_ph6','s_ph3','s_ph2']),y-.0014)
    k=r.uniform(.05,.8);Q(b,x0+k*w,x0+(k+.16)*w,z0+.15*h,z0+.62*h,'s_ph3',y-.002)
def poster(b,x0,x1,z0,z1,y,m,seed,photos=True):
    """a poster with title, picture blocks and lines of print (no legible wording in the photos)"""
    r=random.Random(seed);w,h=x1-x0,z1-z0;Q(b,x0,x1,z0,z1,m,y)
    if L==0:return
    dk,wh='s_text','s_posterwh';Q(b,x0+.1*w,x1-.12*w,z1-.12*h,z1-.06*h,r.choice(['s_whitep','s_paperred','s_postery']),y-.0012)
    if photos:
        for i in range(q(4,2,0)):a=x0+(.1+.42*(i%2))*w;c=z1-(.36+.22*(i//2))*h;photo(b,a,a+.36*w,c,c+.17*h,y-.0012,r)
    for i in range(q(8,2,0)):z=z0+(.05+.028*i*(1 if L==2 else 3))*h;Q(b,x0+.1*w,x1-(.1+.3*r.random())*w,z,z+.012*h,wh if m!='s_posterwh' else dk,y-.0012)
@asset('board_notice')
def _(b):
    """lit glass cases inside the west gate: black frame, slatted canopy, red LED strip; 2.6 m bay"""
    W=2.6;k='s_black'
    for x in(-W/2,0,W/2) if L else (-W/2,W/2):b.box(x-.05,x+.05,-.06,.06,0,2.55,k,'b')
    b.box(-W/2+.05,W/2-.05,-.05,.05,.55,.65,k,'ew');b.box(-W/2+.05,W/2-.05,-.05,.05,2.15,2.28,k,'ew');b.box(-W/2+.05,W/2-.05,.0,.05,.65,2.15,k,'ewtb')
    for i in(0,1):x0=-W/2+.05+i*W/2+(.0);poster(b,x0+.02,x0+W/2-.12,.67,2.13,-.012,('s_poster','s_poster')[i],3+i)
    for i in range(q(5,3,1)):n=q(5,3,1);y=-.10-.55*i/n;z=2.32+.055*i*5/n;b.box(-W/2-.05,W/2+.05,y-.075*5/n*.8,y+.03,z,z+.03,k) if L else b.box(-W/2,W/2,-.6,-.05,2.32,2.40,k)
    b.box(-W/2,W/2,-.16,.02,2.62,3.02,k)
    if L==0:Q(b,-W/2+.05,W/2-.05,2.68,2.96,'s_led',-.165);return
    r=random.Random(9)          # running LED text, not legible in the photo: dot blobs, no invented wording
    for i in range(9):
        x=-W/2+.10+.27*i
        for j in range(q(30,4,0)):
            if L==2:a,c=r.randrange(8),r.randrange(8);Q(b,x+.027*a,x+.027*a+.024*(1+r.randrange(3)*(a<6)),2.71+.027*c,2.71+.027*c+.022,'s_led',-.1625-.0002*(j%5))
            else:Q(b,x+.02*(j%2),x+.2,2.71+.055*j,2.735+.055*j,'s_led',-.1625)
@asset('board_poster')
def _(b):
    """roofed poster wall of the 紫荆 area road; 3.75 m bay with three cases"""
    W=3.75;m='s_mast'
    for i in range(4) if L else (0,3):x=-W/2+i*1.25;b.box(x-.04,x+.04,-.05,.05,0,2.15,m,'b')
    b.box(-W/2+.04,W/2-.04,-.06,.06,.62,.70,m,'ew');b.box(-W/2+.04,W/2-.04,-.06,.06,1.95,2.03,m,'ew');b.box(-W/2+.04,W/2-.04,.02,.06,.70,1.95,m,'ewtb')
    for i in range(3):x=-W/2+1.25*i;poster(b,x+.08,x+1.17,.74,1.92,-.0,'s_posterpink' if i<2 else 's_posterwh',11+i)
    P=[(-.45,2.10),(.32,2.10),(.32,2.16),(-.0,2.26),(-.45,2.16)]
    b.face([(-W/2-.1,-.5,2.12),(W/2+.1,-.5,2.12),(W/2+.1,.05,2.30),(-W/2-.1,.05,2.30)],'s_cabdk');b.face([(W/2+.1,.40,2.16),(-W/2-.1,.40,2.16),(-W/2-.1,.05,2.30),(W/2+.1,.05,2.30)],'s_cabdk')
    b.face([(-W/2-.1,-.5,2.07),(W/2+.1,-.5,2.07),(W/2+.1,-.5,2.12),(-W/2-.1,-.5,2.12)],m);b.face([(-W/2-.1,.40,2.07),(W/2+.1,.40,2.07),(W/2+.1,-.5,2.07),(-W/2-.1,-.5,2.07)],m);b.face([(W/2+.1,.4,2.07),(-W/2-.1,.4,2.07),(-W/2-.1,.4,2.16),(W/2+.1,.4,2.16)],m)
    for s in(-1,1):
        x=s*(W/2+.1);P=[(x,-.5,2.07),(x,.40,2.07),(x,.40,2.16),(x,.05,2.30),(x,-.5,2.12)];b.face(P if s>0 else P[::-1],m)
@asset('board_info')
def _(b):
    """white framed board with rows of pictures, on the terrace wall by the lawn (tb01)"""
    W,H,z0=2.6,1.65,.55;m='s_mast'
    for s in(-1,1):b.box(s*1.05-.04,s*1.05+.04,.0,.08,0,z0+H-.05,m,'b')
    b.box(-W/2,W/2,-.06,.0,z0,z0+H,m,'') if L<2 else b.xz(rr(W,H,.05,0,z0+H/2),-.06,0,m);Q(b,-W/2+.1,W/2-.1,z0+.1,z0+H-.1,'s_posterwh',-.063)
    if L==0:Q(b,-1.1,1.1,z0+.3,z0+H-.25,'s_bcy3',-.066);return
    r=random.Random(4)
    for j in range(3):
        for i in range(4):x=-1.1+.555*i;z=z0+H-.55-.44*j;photo(b,x,x+.50,z,z+.32,-.0645,r);Q(b,x,x+.35,z-.06,z-.035,'s_text',-.0645) if L==2 else None
@asset('board_led')
def _(b):
    """dark LED screen on two pairs of posts, 紫荆路 crossing"""
    W,H,z0=5.,3.,1.6;m='s_mast'
    for x in(-1.75,1.75):
        for d in(-.18,.18)[:q(2,2,1)]:b.lathe([(.09,0),(.09,z0)],m,q(18,8,4),x+d,.25)
    b.box(-W/2,W/2,0,.55,z0,z0+H,m);
    if L==2:b.xz(rect(-W/2,W/2,z0,z0+H),-.06,0,'s_stainless',[rect(-W/2+.14,W/2-.14,z0+.14,z0+H-.14)]);Q(b,-W/2+.14,W/2-.14,z0+.14,z0+H-.14,'s_ledoff',-.012);[b.box(W/2,W/2+.03,.08,.47,z0+.3+.8*i,z0+.95+.8*i,'s_whitep','w') for i in range(3)];[Q(b,-W/2+.14+(W-.28)*i/8-.002,-W/2+.14+(W-.28)*i/8+.002,z0+.14,z0+H-.14,'s_text',-.014) for i in range(1,8)];[Q(b,-W/2+.14,W/2-.14,z0+.14+(H-.28)*i/5-.002,z0+.14+(H-.28)*i/5+.002,'s_text',-.014) for i in range(1,5)]
    else:Q(b,-W/2+.14,W/2-.14,z0+.14,z0+H-.14,'s_ledoff',-.012)
def blueboard(b,W,H,z0,posts=True,m='s_blue'):
    if posts:
        for s in(-1,1):leg(b,s*W*.36,0,z0+H-.1,'s_galv',.03,.045)
    b.box(-W/2,W/2,-.012,.012,z0,z0+H,'s_whitep') if L<2 else b.xz(rr(W,H,.05,0,z0+H/2),-.012,.012,'s_whitep')
    e=.018;poly(b,rr(W-2*e,H-2*e,.04,0,z0+H/2),m,-.0135) if L else Q(b,-W/2+e,W/2-e,z0+e,z0+H-e,m,-.0135)
@asset('sign_quiet')
def _(b):
    """您已进入静音区, exact wording (至善路)"""
    W,H,z=1.55,1.05,.95;blueboard(b,W,H,z);y=-.016
    if L==0:Q(b,-.2,.65,z+.6,z+.85,'s_whitep',y);Q(b,-.6,.6,z+.2,z+.35,'s_whitep',y);return
    T(b,'您已进入静音区',.22,z+.80,.142,'s_whitep','heib',y=y,cap=(200,46,0),sx=.98);T(b,'You are in the',.22,z+.665,.095,'s_whitep','latb',y=y,cap=(50,0,0),lo='bar');T(b,'Zone of Quietness',.22,z+.555,.095,'s_whitep','latb',y=y,cap=(50,0,0),lo='bar')
    T(b,'禁止使用各种报警装置',0,z+.30,.142,'s_whitep','heib',y=y,cap=(200,46,0));T(b,'No alarm',0,z+.13,.095,'s_whitep','latb',y=y,cap=(50,12,0))
    x,zc,r=-.555,z+.74,.15;poly(b,circ(x,zc,r,q(40,14,6)),'s_whitep',y);ring(b,x,zc,r,.028,'s_red',y-.001);poly(b,[(x-.075,zc-.03),(x-.035,zc-.03),(x+.03,zc-.075),(x+.03,zc+.075),(x-.035,zc+.03),(x-.075,zc+.03)],'s_text',y-.001);lin(b,(x-.095,zc+.095),(x+.095,zc-.095),.024,'s_red',y-.002)
@asset('sign_noentry')
def _(b):
    """为保证学生上下课道路畅通… exact wording (学堂路 south part)"""
    W,H,z=1.60,1.05,1.25;blueboard(b,W,H,z);y=-.016;P=(.46,z+.68)
    poly(b,circ(*P,.235,q(48,16,8)),'s_red',y);Q(b,P[0]-.165,P[0]+.165,P[1]-.035,P[1]+.035,'s_whitep',y-.0015)
    if L==0:Q(b,-.72,-.05,z+.2,z+.88,'s_mapblue',y);return
    for i,t in enumerate(('为保证学生','上下课道路','畅通,机动车','禁止通行时间')):T(b,t,-.735,z+.80-.215*i,.155,'s_whitep','heib','l',y,cap=(200,38,0),sx=.95)
    T(b,'11:30-12:30',.46,z+.27,.115,'s_whitep','latb',y=y,cap=(60,12,0),sx=.86)
@asset('sign_limit25')
def _(b):
    """gantry board 校园内限速25公里/小时 on a mast with an arm (seen over 学堂路)"""
    b.lathe([(.13,0),(.13,.02),(.08,.03),(.07,5.3),(0,5.32)] if L==2 else [(.08,0),(.07,5.3)],'s_galv',q(16,8,4),1.9);[thin(b,[(1.9,0,z),(-.75,0,z)],.03,'s_galv',10) for z in(4.75,5.1)[:q(2,2,1)]]
    with b.at(0,-.045,0):
        W,H,z=1.7,.86,4.5;blueboard(b,W,H,z,False);y=-.016
        if L==0:Q(b,-.7,.7,z+.5,z+.72,'s_whitep',y);Q(b,-.7,.7,z+.14,z+.36,'s_whitep',y);return
        T(b,'校园内限速',0,z+.51,.27,'s_whitep','heib',y=y,cap=(200,60,0));T(b,'25公里/小时',0,z+.14,.25,'s_whitep','heib',y=y,cap=(200,60,0))
def disc_sign(b,z,kind,r=.30,x=0,y=-.045):
    n=q(48,16,8);y0=y
    if L==2:
        with b.at(x,y0,z):props.disc(b,(0,.012,0),(0,-1,0),r,.012,'s_galv',48)
    poly(b,circ(x,z,r,n),dict(stop='s_red',bikeped='s_whitep').get(kind,'s_red' if kind!='bikeped' else 's_whitep'),y0-.002);b.fill([(X,y0+.012,Z_) for X,Z_ in circ(x,z,r,n)][::-1],'s_galv') if L else None
    if kind=='bikeped':
        poly(b,circ(x,z,r-.012,n),'s_blue',y0-.004)
        for dx,dz,s in((-.10,.05,1),(.09,.05,1)):
            P=[(x+dx-.028,z+dz-.19),(x+dx+.028,z+dz-.19),(x+dx+.028,z+dz+.05),(x+dx+.07,z+dz+.05),(x+dx,z+dz+.15),(x+dx-.07,z+dz+.05),(x+dx-.028,z+dz+.05)]
            if L:poly(b,P,'s_whitep',y0-.0055)
        if L==2:lin(b,(x-.08,z-.20),(x+.07,z-.225),.03,'s_whitep',y0-.0055)
    elif kind=='stop':
        poly(b,circ(x,z,r-.045,n),'s_blue',y0-.004)
        if L:
            for s in(-1,1):lin(b,(x-.18,z-.18*s),(x+.18,z+.18*s),.042,'s_red',y0-.0055-.001*(s>0))
    else:
        poly(b,circ(x,z,r-.05,n),'s_whitep',y0-.004)
        if kind=='horn' and L:
            P=[(-.16,-.03),(-.06,-.03),(.13,-.10),(.13,.10),(-.06,.03),(-.16,.03)];poly(b,[(x+a,z+c) for a,c in P],'s_text',y0-.0055);poly(b,rr(.10,.05,.02,x-.09,z-.06),'s_text',y0-.0052) if L==2 else None;lin(b,(x-.19,z+.19),(x+.19,z-.19),.04,'s_red',y0-.007)
        elif kind.isdigit():T(b,kind,x,z,.33,'s_text','latb',mid=True,y=y0-.0055,cap=(120,24,0))
@asset('sign_round')
def _(b):
    """no stopping + blue cycle/pedestrian disc on a galvanised post, 清华路 bridge"""
    leg(b,0,0,3.0,'s_galv',.035);disc_sign(b,2.62,'stop');disc_sign(b,1.95,'bikeped')
    if L==2:Q(b,-.2,.2,2.235,2.29,'s_whitep',-.047);b.box(-.2,.2,-.046,-.036,2.23,2.295,'s_whitep')
@asset('sign_speed')
def _(b):
    """25 km/h, no horn, no stopping, inside the west gate"""
    leg(b,0,0,3.2,'s_galv',.035);disc_sign(b,2.85,'25',x=-.32);disc_sign(b,2.85,'horn',x=.32);disc_sign(b,2.25,'stop');b.box(-.5,.5,-.036,-.02,2.82,2.86,'s_galv')
@asset('sign_bikepark')
def _(b):
    """blue P plate of 听涛园: 自行车停放处 / Parking for Bicycle"""
    b.lathe([(.20,0),(.19,.04),(.06,.22),(.03,.24),(.025,.24),(.025,1.62),(0,1.63)] if L else [(.12,0),(.02,.3),(.02,1.6)],'s_brickred' if L<2 else 's_iron2',q(18,8,4));W,H,z=.55,.80,.88
    with b.at(0,-.03,0):
        blueboard(b,W,H,z,False);y=-.016
        if L==0:Q(b,-.12,.05,z+.42,z+.72,'s_whitep',y);return
        T(b,'P',-.10,z+.40,.42,'s_whitep','latb',y=y,cap=(80,20,0))
        for x in(.09,.21):ring(b,x-.0,z+.47,.05,.010,'s_whitep',y,q(20,8,4))
        for p,e in(((.09,.47),(.135,.55)),((.135,.55),(.19,.55)),((.09,.47),(.15,.47)),((.15,.47),(.19,.56)),((.19,.57),(.21,.47)),((.15,.47),(.13,.57))):lin(b,(p[0],z+p[1]),(e[0],z+e[1]),.010,'s_whitep',y)
        T(b,'自行车停放处',0,z+.24,.078,'s_whitep','heib',y=y,cap=(160,50,0));T(b,'Parking for Bicycle',0,z+.13,.052,'s_whitep','lat',y=y,cap=(50,0,0),lo='bar')
@asset('sign_plaque')
def _(b):
    """purple name plate on a stalk in the lawns of the main square"""
    b.lathe([(.022,0),(.022,.42)],'s_signpurple',q(12,6,3))
    with b.at(0,0,.45):
        b.push(Matrix.Rotation(math.radians(-55),4,'X'))
        if L==2:props.cbox(b,-.21,.21,-.015,.015,-.13,.13,'s_signpurple',.005)
        else:b.box(-.21,.21,-.015,.015,-.13,.13,'s_signpurple')
        for i in range(q(6,2,0)):Q(b,-.16,.16-.05*(i%3),.06-.035*i*(1 if L==2 else 2),.072-.035*i*(1 if L==2 else 2),'s_whitep',-.017)
        b.pop()
# ================================================================ bollards and cones
@asset('bollard_gate')
def _(b):
    """granite post with pyramid head and chain eyes, 二校门"""
    if L==2:return props.bollard()
    G_='granite';b.box(-.235,.235,-.235,.235,0,.13,G_,'b') if L else None
    for (r0,z0),(r1,z1) in((( .205,.13 if L else 0),(.145,.71)),((.145,.71),(0,.845))):
        A,C_=props.sq(r0),props.sq(r1)
        for i in range(4):j=(i+1)%4;P=[(*A[i],z0),(*A[j],z0),(*C_[j],z1),(*C_[i],z1)];b.face(P if r1 else P[:3],G_)
@asset('bollard_round')
def _(b):b.lathe([(.11,0),(.11,.30),(.10,.335),(.07,.35),(0,.355)] if L else [(.11,0),(.11,.35),(0,.35)],'s_gran',q(28,10,5))
@asset('bollard_steel')
def _(b):
    """silver bollards of the 明德路 cycle track"""
    b.lathe([(.085,0),(.085,.01),(.055,.014),(.055,.70),(.057,.70),(.057,.76),(.055,.76),(.055,.88),(.045,.905),(0,.915)] if L==2 else [(.055,0),(.055,.90),(0,.915)],'s_stainless',q(28,10,5))
    if L:b.lathe([(.0585,.70),(.0585,.76)],'s_red',q(28,10,5))
@asset('bollard_flex')
def _(b):
    """white post with red bands, west main building"""
    b.lathe([(.10,0),(.10,.02),(.04,.04),(.04,.80),(0,.81)] if L else [(.04,0),(.04,.8)],'s_whitep',q(18,8,4))
    for z in(.50,.66):b.lathe([(.0415,z),(.0415,z+.09)],'s_red',q(18,8,4))
@asset('bollard_cone')
def _(b):
    """square black and yellow rubber cone, 0.7 m, 清华路 centre line"""
    k='rubber';b.box(-.19,.19,-.19,.19,0,.035,k,'b');n=q(8,8,3);r=lambda z:.135-.095*(z-.035)/.60
    for r_ in range(4):
        with b.at(0,0,0,90*r_):
            if L==0:
                for i in range(3):z0,z1=.035+.2*i,.235+.2*i;b.face([(-r(z0),-r(z0),z0),(r(z0),-r(z0),z0),(r(z1),-r(z1),z1),(-r(z1),-r(z1),z1)],(k,'s_yell')[i%2])
                continue
            N=4;hz=.60/6      # chevrons: bands folded at the middle of every face
            Z=lambda i:.035+hz*i
            b.face([(-r(.035),-r(.035),.035),(r(.035),-r(.035),.035),(r(.635),-r(.635),.635),(-r(.635),-r(.635),.635)],k)
            for i in range(0,3):
                for s in(-1,1):
                    z0=.10+.19*i;f=lambda u,z:(u*r(z)*s,-r(z)-.0015,z);P=[f(0,z0+.05),f(1,z0-.03),f(1,z0+.055),f(0,z0+.135)];b.face(P if s>0 else P[::-1],'s_yell')
    if L:b.box(-.045,.045,-.045,.045,.635,.665,k);thin(b,[(-.03,0,.66),(-.03,0,.70),(0,0,.725),(.03,0,.70),(.03,0,.66)],.008,k,6)
@asset('bollard_cone_red')
def _(b):
    """red-yellow cone with tape hooks, west gate"""
    k='rubber';b.lathe([(.21,0),(.21,.025),(.17,.05)] if L else [(.2,0),(.15,.05)],k,q(24,8,4));p=[(.150,.05),(.030,.70)];r=lambda z:.15-.12*(z-.05)/.65
    for z0,z1,m in((.05,.17,'s_conered'),(.17,.27,'s_coneyel'),(.27,.44,'s_conered'),(.44,.54,'s_coneyel'),(.54,.70,'s_conered')) if L else ((.05,.7,'s_conered'),):b.lathe([(r(z0),z0),(r(z1),z1)],m,q(24,9,5))
    if L:b.lathe([(.034,.70),(.034,.715),(0,.72)],k,q(24,9,5))
@asset('bollard_block')
def _(b):
    """pale stone block with a round no-entry sign at the lawn corners of the main square"""
    m='s_marble2';a,c,h=.34,.27,.92
    A=[(-a,-.24),(a,-.24),(a,.24),(-a,.24)];C_=[(-c,-.17),(c,-.17),(c,.17),(-c,.17)];D=[(-c+.05,-.11),(c-.05,-.11),(c-.05,.11),(-c+.05,.11)]
    for P0,P1,z0,z1 in((A,C_,.0,h-.05),(C_,D,h-.05,h)):
        for i in range(4):j=(i+1)%4;b.face([(*P0[i],z0),(*P0[j],z0),(*P1[j],z1),(*P1[i],z1)],m)
    b.face([(*p,h) for p in D],m)
    b.push(Matrix.Translation((0,-.205,.50))@Matrix.Rotation(math.radians(-4.6),4,'X'));poly(b,circ(0,0,.235,q(40,14,7)),'s_whitep',-.006);poly(b,circ(0,0,.22,q(40,14,7)),'s_red',-.009);Q(b,-.15,.15,-.035,.035,'s_whitep',-.012);b.pop()
# ================================================================ rails (2 m, x -1..1, post at x=-1)
def canal_post(b,x):
    m='s_cream_stone'
    if L==0:b.box(x-.14,x+.14,-.14,.14,0,1.08,m,'b');return
    b.box(x-.16,x+.16,-.17,.17,0,.14,m,'b');bar(b,x-.13,x+.13,-.13,.13,.14,.98,m,.010,'bt');bar(b,x-.155,x+.155,-.155,.155,.98,1.04,m,.008)
    A=[(x-.14,-.14),(x+.14,-.14),(x+.14,.14),(x-.14,.14)]
    for i in range(4):b.face([(*A[i],1.04),(*A[(i+1)%4],1.04),(x,0,1.085)],m)
@asset('rail_canal')
def _(b):
    """cream stone balustrade of the 清华路 bridge and canal: rounded coping, two slots, panel, plinth"""
    m='s_cream_stone';x0,x1=-.87,.87;canal_post(b,-1)
    if L==0:b.box(x0,x1,-.10,.10,0,.52,m,'ewb');b.box(x0,x1,-.13,.13,.74,.93,m,'ew');b.box(-.09,.09,-.08,.08,.52,.74,m,'tb');return
    b.box(x0,x1,-.15,.15,0,.12,m,'ewb');n=q(10,4,2);P=[(-.09,.72),(.09,.72)]+[(.13*math.cos(math.pi*i/n),.80+.13*math.sin(math.pi*i/n)) for i in range(n+1)]
    for (a,z0),(c,z1) in zip(P,P[1:]+P[:1]):b.face([(x0,a,z0),(x0,c,z1),(x1,c,z1),(x1,a,z0)][::-1] if 0 else [(x0,c,z1),(x0,a,z0),(x1,a,z0),(x1,c,z1)],m,None,L==2 and z0>=.8 and z1>=.8)
    b.box(x0,x1,-.085,.085,.12,.52,m,'ewb')
    for x in(-.87+.05,0,.87-.05):b.box(x-(.05 if x else .08),x+(.05 if x else .08),-.08,.08,.52,.72,m,'tb')
    if L==2:
        for s in(0,180):
            with b.at(0,0,0,s):
                for c in(-.435,.435):b.xz(rect(c-.39,c+.39,.15,.49),-.10,-.085,m,[rect(c-.33,c+.33,.20,.44)])
@asset('rail_canal_post')
def _(b):canal_post(b,0)
@asset('rail_canal_pebble')
def _(b):
    """solid parapet with exposed-pebble finish and thick coping: 二校門 bridge and its canal walls (2015)"""
    m='s_pebble';b.box(-1,1,-.12,.12,0,.48,m,'b' if L==2 else 'b');h=.62
    if L<2:b.box(-1,1,-.21,.21,.46,h,m);return
    P=[(-.18,.46),(.18,.46),(.21,.48),(.21,.59),(.17,h),(-.17,h),(-.21,.59),(-.21,.48)]
    for (a,z0),(c,z1) in zip(P,P[1:]+P[:1]):b.face([(-1,c,z1),(-1,a,z0),(1,a,z0),(1,c,z1)],m)
    b.face([(1,*p) for p in P],m);b.face([(-1,*p) for p in P[::-1]],m);[b.box(-1,1,s*.12,s*.135,.06,.12,m) for s in(-1,1)]
def lotus_post(b,x):
    m='s_marble2'
    if L==0:b.box(x-.11,x+.11,-.11,.11,0,1.24,m,'b');return
    bar(b,x-.115,x+.115,-.115,.115,0,.96,m,.012,'b');b.lathe([(.085,.96),(.085,.99),(.112,1.0),(.112,1.23),(.10,1.25),(0,1.25)] if L==2 else [(.11,.96),(.11,1.25),(0,1.25)],m,q(28,10,6),x)
    if L==2:
        for i in range(12):      # carved cloud scrolls round the head
            a=2*math.pi*i/12;c=V((x+.112*math.cos(a),.112*math.sin(a),1.06+.11*(i%2)));u=V((-math.sin(a),math.cos(a),0));pipe(b,[c+u*(.022*(1-.08*j)*math.cos(j*.7))+V((0,0,.026*(1-.08*j)*math.sin(j*.7))) for j in range(10)],.0055,'s_marblecut',4)
        for r in range(4):
            with b.at(x,0,0,90*r):b.xz(rect(-.09,.09,.06,.92),-.121,-.114,m,[rect(-.07,.07,.08,.90)])
def lotus(b,ch=None,post=True):
    """莲桥 white marble rail; ch = carved red character"""
    m='s_marble2';x0,x1=-.885,.885;post and lotus_post(b,-1)
    if L==0:b.box(x0,x1,-.08,.08,0,.60,m,'ewb');b.box(x0,x1,-.08,.08,.76,.86,m,'ew');b.box(-.05,.05,-.05,.05,.6,.76,m,'tb');return
    b.box(x0,x1,-.16,.16,0,.13,m,'ewb')
    def cloud(c,w):          # opening with stepped cloud corners
        z0,z1=.60,.755;P=[(-w,z0+.035),(-w+.05,z0),(w-.05,z0),(w,z0+.035),(w,z0+.07),(w-.045,z0+.085),(w-.06,z1-.03),(w-.13,z1-.02),(w-.16,z1),(-w+.16,z1),(-w+.13,z1-.02),(-w+.06,z1-.03),(-w+.045,z0+.085),(-w,z0+.07)];return [(c+a,z) for a,z in P]
    b.xz(rect(x0,x1,.13,.86),-.075,.075,m,[cloud(-.42,.36),cloud(.42,.36)])
    if L==2:
        b.lathe([(.03,.60),(.045,.63),(.03,.66),(.022,.69),(.045,.72),(.05,.755)],m,18);b.box(-.057,.057,-.074,.074,.6,.755,m,'tb') if 0 else None;b.box(x0,x1,-.095,.095,.86,.885,m,'ew')
        for s in(0,180):
            with b.at(0,0,0,s):b.xz(rect(-.82,.82,.17,.565),-.083,-.075,m,[rect(-.795,.795,.195,.54)])
    if ch:
        for s in(0,180):
            with b.at(0,0,0,s):T(b,ch,0,.37,.30,'s_paperred','kai',mid=True,y=-.0775,cap=(400,60,0))
@asset('rail_canal_lotus')
def _(b):lotus(b)
@asset('rail_canal_lotus_lian')
def _(b):lotus(b,'蓮')
@asset('rail_canal_lotus_qiao')
def _(b):lotus(b,'橋')
@asset('rail_canal_lotus_post')
def _(b):lotus_post(b,0)
BELL=[(-.055,.0),(-.02,-.012),(.0,.0),(.02,-.012),(.055,.0),(.046,.05),(.038,.12),(.032,.165),(.018,.19),(-.018,.19),(-.032,.165),(-.038,.12),(-.046,.05)]
def west_post(b,x):
    m='s_railgrey'
    if L==0:b.box(x-.08,x+.08,-.05,.05,0,1.10,m,'b');return
    if L==2:b.xz(rect(x-.085,x+.085,0,1.0),-.05,.05,m,[[(x+a,.70+z) for a,z in BELL]])
    else:b.box(x-.085,x+.085,-.05,.05,0,1.0,m,'b')
    b.box(x-.04,x+.04,-.045,.045,1.0,1.12,m,'b')
@asset('rail_canal_west')
def _(b):
    """footbridges of the west gate bridge (2019): grey steel, bell cut-outs, broad sloping wooden handrail"""
    m='s_railgrey';west_post(b,-1);x0,x1=-.915,.915;c=[(-.20,1.13),(.12,1.17),(.12,1.22),(-.20,1.18)]
    for i in range(4):p,e=c[i],c[(i+1)%4];b.face([(-1,p[0],p[1]),(1,p[0],p[1]),(1,e[0],e[1]),(-1,e[0],e[1])] if 0 else [(-1,e[0],e[1]),(-1,p[0],p[1]),(1,p[0],p[1]),(1,e[0],e[1])],'s_handwood')
    for x,o in((-1,1),(1,0)):b.face([(x,*p) for p in (c[::-1] if o else c)],'s_handwood')
    if L==0:b.box(x0,x1,-.02,.02,.90,.95,m,'ew');b.box(x0,x1,-.02,.02,.10,.15,m,'ew');Q(b,x0,x1,.15,.9,m,0) if 0 else [b.box(x-.012,x+.012,-.01,.01,.15,.9,m,'tb') for x in(-.6,-.2,.2,.6)];return
    thin(b,[(x0,0,.93),(x1,0,.93)],.024,m,12);b.box(x0,x1,-.02,.02,.10,.14,m,'ew');b.box(x0,x1,-.012,.012,.80,.825,m,'ew')
    n=q(15,8,4)
    for i in range(n):x=x0+(i+.5)*(x1-x0)/n;b.box(x-.009,x+.009,-.009,.009,.14,.80,m,'tb')
@asset('rail_canal_west_post')
def _(b):west_post(b,0)
def road_post(b,x):
    m='s_rail'
    if L==0:b.box(x-.05,x+.05,-.05,.05,0,1.04,m,'b');b.box(x-.16,x+.16,-.13,.13,0,.06,'rubber','b');return
    Lv=[(.21,.17,0),(.21,.17,.025),(.085,.075,.115),(.07,.062,.19)]
    for (a0,c0,z0),(a1,c1,z1) in zip(Lv,Lv[1:]):
        A,C_=[(x-a0,-c0),(x+a0,-c0),(x+a0,c0),(x-a0,c0)],[(x-a1,-c1),(x+a1,-c1),(x+a1,c1),(x-a1,c1)]
        for j in range(4):k=(j+1)%4;b.face([(*A[j],z0),(*A[k],z0),(*C_[k],z1),(*C_[j],z1)],'rubber')
    bar(b,x-.045,x+.045,-.045,.045,.15,1.03,m,.006,'b');b.box(x-.052,x+.052,-.052,.052,1.03,1.045,m);b.lathe([(.05,1.045),(.05,1.058),(.044,1.075),(.028,1.088),(0,1.092)] if L==2 else [(.05,1.045),(0,1.09)],'s_orange',q(18,8,4),x)
    if L==2:[b.box(x-.015,x+.015,s*.045,s*.052,.78,.90,'s_orange') for s in(-1,1)]
@asset('rail_road')
def _(b):
    """white road railing with blue inserts and orange reflectors, 清华路"""
    m='s_rail';road_post(b,-1);x0,x1=-.955,.955
    for z,d in((.845,.024),(.30,.022)):bar(b,x0,x1,-d,d,z-.03,z+.03,m,.008,'ew')
    n=q(7,7,4)
    for j in range(n):
        x=x0+(j+.5)*(x1-x0)/n;b.box(x-.026,x+.026,-.013,.013,.33,.815,m,'tb')
        if L==2:[b.box(x-.020,x+.020,s*.0125,s*.0155,.44,.73,'s_railblue') for s in(-1,1)]
        elif L==1:Q(b,x-.02,x+.02,.44,.73,'s_railblue',-.0145);b.face([(x+.02,.0145,.44),(x-.02,.0145,.44),(x-.02,.0145,.73),(x+.02,.0145,.73)],'s_railblue')
@asset('rail_road_post')
def _(b):road_post(b,0)
def hoop_post(b,x):
    m='s_rail';b.box(x-.03,x+.03,-.03,.03,.03 if L else 0,.88,m,'b')
    if L:b.lathe([(.16,0),(.16,.03),(.06,.07),(.045,.12)],'s_gran',q(16,8,4),x,smooth=False)
@asset('rail_road_hoop')
def _(b):
    """white hoop-top railing (西主楼, main gate, 二校门)"""
    m='s_rail';hoop_post(b,-1);x0,x1=-.97,.97;n=q(11,8,4);p=(x1-x0)/n;r=p*.36
    b.box(x0,x1,-.014,.014,.16,.195,m,'ew');b.box(x0,x1,-.012,.012,.60,.625,m,'ew')
    for i in range(n):
        x=x0+(i+.5)*p;N=q(8,3,2);P=[(x-r,0,.195),(x-r,0,.80)]+[(x-r*math.cos(math.pi*j/N),0,.80+r*math.sin(math.pi*j/N)) for j in range(1,N)]+[(x+r,0,.80),(x+r,0,.195)]
        if L:pipe(b,P,.010,m,q(8,3,3),cap=False)
        else:[b.box(x+s*r-.012,x+s*r+.012,-.008,.008,.195,.82,m,'tb') for s in(-1,1)] if i%2==0 else None;b.box(x-r,x+r,-.01,.01,.82,.85,m,'b') if i%2==0 else None
@asset('rail_road_hoop_post')
def _(b):hoop_post(b,0)
@asset('rail_lawn')
def _(b):
    """low dark-green rail beside the 2016 benches (gift2016 photos)"""
    PLAIN.setdefault('s_railgreen',(_c('1f4a3a'),.45,.1));m='s_railgreen'
    b.box(-1.025,-.975,-.025,.025,0,.36,m,'b');ball(b,.034,-1,0,.39,m,q(14,7,4),q(10,5,2))
    for z in(.15,.31):b.box(-.975,.975,-.014,.014,z-.014,z+.014,m,'ew')
@asset('rail_lace')
def _(b):
    """white cast tulip fence of the flower island at the main gate, 0.45 m"""
    m='s_rail'
    for x in(-1,0) if L else (-1,):b.box(x-.022,x+.022,-.022,.022,0,.42,m,'b');ball(b,.03,x,0,.45,m,q(12,6,4),q(8,4,2))
    for z in(.10,.355):b.box(-1,1,-.010,.010,z-.010,z+.010,m,'ew' if L<2 else '')
    n=q(4,4,2)
    for i in range(n):
        x=-1+(i+.5)*2/n;w=.21 if L else .4
        if L==0:lin(b,(x-w,.11),(x,.34),.02,m,0);lin(b,(x+w,.34),(x,.11),.02,m,0);continue
        S=q(5,3,3);k=q(9,4,2)
        for s in(-1,1):
            pipe(b,[(x+s*(.20*math.sin(math.pi/2*t/k)**1.4),0,.11+.24*(t/k)**1.6) for t in range(k+1)],.008,m,S,cap=False);pipe(b,[(x+s*(.028+.075*math.sin(math.pi*.62*t/k)),0,.16+.19*t/k) for t in range(k+1)],.008,m,S,cap=False)
        pipe(b,[(x,0,.11),(x,0,.35)],.009,m,S,cap=False)
        if L==2:ball(b,.018,x,0,.375,m,8,6);pipe(b,[(x+.03*math.cos(a*.785),0,.055+.03*math.sin(a*.785)) for a in range(8)],.006,m,5,True)
@asset('chain_post')
def _(b):
    """二校门: granite post with 1.9 m of iron chain to the next post (posts 2 m apart, chain on +x)"""
    if L<2:
        m='granite'
        for (r0,z0),(r1,z1) in(((.205,0),(.145,.71)),((.145,.71),(0,.845))):
            A,C_=props.sq(r0),props.sq(r1)
            for i in range(4):j=(i+1)%4;P=[(*A[i],z0),(*A[j],z0),(*C_[j],z1),(*C_[i],z1)];b.face(P if r1 else P[:3],m)
        n=q(9,9,4);pipe(b,[(.16+1.68*i/n,0,.56-.62*(i/n)*(1-i/n)) for i in range(n+1)],.016,'iron',q(4,4,3),cap=False);return
    o=props.bollard();c=props.chain((.205,0,.545),(1.795,0,.545),.24);bpy.ops.object.select_all(action='DESELECT');c.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join();return o
# ================================================================ utilities
@asset('hydrant')
def _(b):
    """standard Beijing above-ground hydrant SS100 (no campus photo)"""
    m='s_hydrant';n=q(28,9,5)
    b.lathe([(.14,0),(.14,.03),(.085,.035),(.08,.05),(.08,.42),(.095,.44),(.095,.62),(.11,.625),(.11,.655),(.085,.67),(.06,.72),(.03,.735),(.03,.77),(0,.775)] if L==2 else [(.13,0),(.13,.03),(.08,.04),(.08,.43),(.10,.44),(.10,.65),(.05,.73),(0,.76)] if L else [(.09,0),(.10,.6),(0,.76)],m,n)
    if L:
        for a,r,d in((-1,.062,(0,-1,0)),(0,.04,(1,0,0)),(1,.04,(-1,0,0))):
            c=V((0,0,.53))+V(d)*.085;props.disc(b,c,d,r,.05,m,q(20,8,5));props.disc(b,c+V(d)*.05,d,r*1.12,.03,m,q(20,8,5),None);props.disc(b,c+V(d)*.08,d,r*.3,.025,m,q(6,4,4)) if L==2 else None
        if L==2:[b.cyl(.009,.03,.048,'s_galv',.115*math.cos(i*math.pi/4),.115*math.sin(i*math.pi/4),6) for i in range(8)];b.lathe([(.0815,.20),(.0815,.27)],'s_whitep',28)
@asset('cabinet_electric')
def _(b):
    """grey-green distribution cabinet on a concrete base (common Beijing type, no campus photo)"""
    m='s_cabinet';b.box(-.62,.62,-.27,.27,0,.12,'s_gran','b');bar(b,-.58,.58,-.23,.23,.12,1.42,m,.008,'b');b.box(-.63,.63,-.29,.27,1.42,1.47,m)
    if L==0:return
    for s in(0,180):
        with b.at(0,0,0,s):
            y=-.232;Q(b,-.003,.003,.16,1.38,'s_cabdk',y)
            for x in(-.29,.29):
                if L==2:b.xz(rect(x-.265,x+.265,.17,1.37),-.236,-.23,m,[rect(x-.235,x+.235,.20,1.34)])
                for z0 in(.28,1.16):[b.box(x-.15,x+.15,-.242,-.23,z0+.026*i,z0+.026*i+.010,'s_cabdk','n') if L==2 else Q(b,x-.15,x+.15,z0+.05*i,z0+.05*i+.02,'s_cabdk',y) for i in range(q(6,2,0))]
            if L==2:b.box(.03,.05,-.255,-.23,.72,.88,'s_cabdk')
            P=[(-.29-.095,.72),(-.29+.095,.72),(-.29,.885)];poly(b,P,'s_text',-.237);poly(b,[(-.29-.078,.73),(-.29+.078,.73),(-.29,.866)],'s_fyel',-.2385);poly(b,[(-.305,.79),(-.283,.79),(-.30,.745),(-.262,.80),(-.285,.80),(-.276,.835)],'s_text',-.240) if L==2 else None
            T(b,'有电危险',-.29,.645,.062,'s_hydrant','heib',y=-.237,cap=(200,40,0))
def dome(b,x,y,z,arm=.22):
    """white speed dome on a wall arm; mast at x+arm"""
    m='s_camwhite';b.box(x,x+arm,y-.02,y+.02,z+.10,z+.14,m,'e' if L<2 else '');b.lathe([(.05,z+.14),(.075,z+.10),(.09,z+.05),(.095,z),(.088,z-.05)] if L else [(.03,z+.12),(.09,z-.05)],m,q(24,8,4),x,y);b.lathe([(0,z-.13),(.045,z-.12),(.075,z-.09),(.085,z-.05)] if L else [(0,z-.13),(.09,z-.05)],'s_camglass',q(24,8,4),x,y)
@asset('camera_pole')
def _(b):
    """学堂路 crossing (259,278): tapering concrete post, black arm with a no-horn disc, two domes, a small lamp on top"""
    m='s_concpole';h=6.2;a,c=.15,.10
    for i in range(4):
        with b.at(0,0,0,90*i):b.face([(-a,-a,0),(a,-a,0),(c,-c,h),(-c,-c,h)],m)
    b.face([(-c,-c,h),(c,-c,h),(c,c,h),(-c,c,h)],m)
    P=[(-.05,-.02,5.52),(-2.35,-.02,5.18)];thin(b,P,.035,'s_black',12);disc_sign(b,5.15,'horn',.33,-2.62,-.06)
    dome(b,-.42,0,5.12,.32);dome(b,-.42,0,4.45,.32)
    if L:
        thin(b,[(0,0,5.95),(-.35,0,6.12),(-.6,0,6.1)],.02,'s_galv',8);b.box(-.95,-.55,-.09,.09,6.06,6.14,'s_head')
        for z in(5.5,4.55,5.22,3.2)[:q(4,2,0)]:t=a+(c-a)*z/h+.004;b.box(-t,t,-t,t,z-.02,z+.02,'s_galv')
        thin(b,[(.11,-.02,6.0),(.13,0,4.2),(.165,0,.3)],.012,'s_black',6)
@asset('camera_mast')
def _(b):
    """slim white mast with box and dome cameras along 清华路 and at the west gate"""
    m='s_mast';b.lathe([(.12,0),(.12,.02),(.065,.03),(.05,4.4),(0,4.42)] if L else [(.06,0),(.05,4.4)],m,q(18,8,4))
    thin(b,[(-.55,0,4.15),(.45,0,4.15)],.022,m,8);dome(b,-.55,0,3.95,.0001) if 0 else None
    b.lathe([(.05,4.14),(.09,4.05),(.088,3.98)] if L else [(.04,4.14),(.09,3.98)],'s_camwhite',q(20,8,4),-.5);b.lathe([(0,3.9),(.06,3.92),(.085,3.98)] if L else [(0,3.9),(.09,3.98)],'s_camglass',q(20,8,4),-.5)
    b.box(.36,.46,-.22,.08,4.18,4.27,'s_camwhite');Q(b,.372,.448,4.19,4.26,'s_camglass',-.222)
    if L:b.box(-.13,.13,-.17,-.06,1.6,2.0,m)
@asset('traffic_mirror')
def _(b):
    """orange convex mirror 0.8 m (common type, no campus photo)"""
    k='s_mirorange';b.lathe([(.12,0),(.12,.012),(.038,.02),(.038,2.62),(0,2.63)] if L==2 else [(.038,0),(.038,2.6)],k,q(16,8,3))
    b.push(Matrix.Translation((0,-.07,2.25))@Matrix.Rotation(math.radians(90+8),4,'X'));n=q(48,16,8)
    b.lathe([(.40,.0),(.415,.015),(.43,.04),(.43,.055),(.405,.06)] if L==2 else [(.42,0),(.42,.05)],k,n);b.lathe([(.40 if L==2 else .42,.045),(.30,.075),(.15,.095),(0,.10)] if L else [(.42,.05),(0,.08)],'s_mirror',n);b.lathe([(0,-.03),(.2,-.025),(.40,.0)] if L else [(0,0),(.42,0)],k,n)
    if L==2:  # visor
        for i in range(16):
            a,e=math.radians(20+140*i/16),math.radians(20+140*(i+1)/16);A,C_=[(.435*math.cos(t),.435*math.sin(t)) for t in(a,e)];b.face([(*A,.03),(*C_,.03),(*C_,.17),(*A,.17)],k,None,True);b.face([(A[0]*.99,A[1]*.99,.17),(C_[0]*.99,C_[1]*.99,.17),(C_[0]*.99,C_[1]*.99,.03),(A[0]*.99,A[1]*.99,.03)],k,None,True)
    b.pop();[b.box(-.05,.05,-.08,.045,z-.03,z+.03,k) for z in(2.05,2.42)] if L else None
@asset('booth_security')
def _(b):
    """治安亭, north end of 学堂路: white box, pale blue corner posts, ribbed fascia, brown letters"""
    w,h='s_whitep',1.2;f='s_boothblue';b.box(-h+.04,h-.04,-h+.04,h-.04,0,2.42,w,'bt')
    for sx in(-1,1):
        for sy in(-1,1):b.box(sx*(h-.09),sx*h,sy*(h-.09),sy*h,0,2.42,f,'b')
    o=.28;b.box(-h-o,h+o,-h-o,h+o,2.42,2.84,w)
    if L==0:Q(b,-.95,-.05,1.05,2.05,'s_boothglass',-h+.035);Q(b,.1,.95,1.05,2.05,'s_boothglass',-h+.035);Q(b,-.7,.7,2.52,2.76,'s_bronzelet',-h-o-.004);return
    y=-h+.04
    for r in range(4):
        with b.at(0,0,0,90*r):
            b.box(-h+.09,h-.09,-h+.01,y,0,.10,f,'n');b.box(-h+.09,h-.09,-h+.01,y,2.30,2.42,f,'n')
            if L==2:[b.box(x-.012,x+.012,-h-o-.010,-h-o,2.43,2.83,w,'n') for x in[-1.44+.0823*i for i in range(36)]] if r else [b.box(x-.006,x+.006,-h-o-.005,-h-o,2.43,2.83,w,'n') for x in[-1.44+.0823*i for i in range(36)]]
            for a,c,z0 in(((-1.02,-.06,1.0),(.06,1.02,.12)) if r==0 else ((-.95,-.02,1.0),(.02,.95,1.0)) if r%2 else ()):
                z1=2.22;b.box(a,c,-h+.0,y,z0,z1,w,'n') if L==2 else None;yy=-h-.002 if L==2 else y-.004
                g0=max(z0+.07,1.06);Q(b,a+.09,c-.09,g0,z1-.10,'s_boothglass',yy)
                if L==2:b.xz(rect(a,c,z0,z1),-h-.03,-h,w,[rect(a+.08,c-.08,g0-.01,z1-.09)]+([rect(a+.08,c-.08,z0+.08,.96)] if z0<.5 else []));Q(b,c-.075,c-.03,1.0,1.06,'s_bronzelet',-h-.034) if 0 else None
            if r==0 and L==2:ball(b,.03,.11,-h-.06,1.08,'s_bronzelet',12,8)
    T(b,'治安亭',0,2.63,.30,'s_bronzelet','kai',mid=True,y=-h-o-.012,ex=.02,cap=(400,60,0),sx=1.15) if 0 else [T(b,ch,(i-1)*.52,2.63,.30,'s_bronzelet','kai',mid=True,y=-h-o-.012,ex=.02,cap=(400,50,0)) for i,ch in enumerate('治安亭')]
@asset('booth_gate')
def _(b):
    """small watch box on the bridge before 二校門 (2015): dark red panels and posts, tall white sashes"""
    r_,w='s_boothred','s_whitep';h=.72;b.box(-h+.03,h-.03,-h+.03,h-.03,0,2.25,r_,'bt');b.box(-h-.05,h+.05,-h-.05,h+.05,2.25,2.40,r_)
    for sx in(-1,1):
        for sy in(-1,1):b.box(sx*(h-.10),sx*h,sy*(h-.10),sy*h,0,2.25,r_,'bt')
    for r in range(4):
        with b.at(0,0,0,90*r):
            y=-h+.03
            for a,c in((-.60,-.02),(.02,.60)):
                if L==0:Q(b,a,c,.95,2.1,w,y-.004);continue
                if L==2:b.xz(rect(a,c,.92,2.14),y-.03,y,w,[rect(a+.07,c-.07,1.0,1.48),rect(a+.07,c-.07,1.55,2.07)])
                else:Q(b,a,c,.92,2.14,w,y-.003)
                for z0,z1 in((1.0,1.48),(1.55,2.07)):Q(b,a+.07,c-.07,z0,z1,'s_boothglass',y-.005)
            if L==2 and r==2:b.xz(rect(-.40,.40,.04,.90),y-.02,y,r_,[rect(-.33,.33,.12,.82)])
@asset('bus_stop')
def _(b):
    """city stop 清华园 outside the campus: steel timetable slab with blue name plate (seen; no stop sign was found on the campus shuttle route)"""
    s='s_stainless'
    for sx in(-1,1):b.box(sx*.40,sx*.46,-.07,.07,0,2.62,s,'b')
    b.box(-.40,.40,-.05,.05,.35,2.50,s,'ew');bar(b,-.60,.60,-.22,.22,2.68,2.74,s,.01);[b.box(x-.02,x+.02,-.02,.02,2.5,2.68,s,'tb') for x in(-.3,.3)]
    for r in(0,180):
        with b.at(0,0,0,r):
            y=-.052;Q(b,-.37,.37,2.12,2.46,'s_blue',y)
            if L==0:Q(b,-.36,.36,.45,2.06,'s_posterwh',y);continue
            T(b,'清华园',0,2.255,.185,'s_whitep','heib',y=y-.002,cap=(200,60,0));T(b,'QINGHUAYUAN',0,2.165,.055,'s_whitep','lat',y=y-.002,cap=(40,0,0),lo='bar')
            for i in range(7):
                z=1.86-.215*i;Q(b,-.36,.36,z,z+.20,'s_posterwh',y);Q(b,-.36,.36,z,z+.06,'s_busgreen',y-.0015);Q(b,-.34,-.20,z+.10,z+.17,'s_red',y-.0015)
                if L==2:[Q(b,-.16+.028*j,-.145+.028*j,z+.075,z+.185-.02*(j%3),'s_text',y-.0015) for j in range(17)]
@asset('busstop')
def _(b):
    """city bus shelter 清华园 (stainless posts, curved roof, light box), seen 2019"""
    s='s_stainless';W=4.6
    for x in(-1.95,1.95):[b.lathe([(.075,0),(.075,2.55)],s,q(20,8,4),x+d,.18) for d in(-.09,.09)[:q(2,2,1)]]
    P=[(-1.05,2.62),(-.5,2.74),(.1,2.80),(.55,2.78),(.85,2.70)] if L else [(-1.05,2.62),(.85,2.72)]
    for (y0,z0),(y1,z1) in zip(P,P[1:]):b.face([(-W/2,y0,z0+.07),(W/2,y0,z0+.07),(W/2,y1,z1+.07),(-W/2,y1,z1+.07)],s,None,L==2);b.face([(-W/2,y1,z1),(W/2,y1,z1),(W/2,y0,z0),(-W/2,y0,z0)],s,None,L==2)
    (ya,za),(yb,zb)=P[0],P[-1];b.face([(-W/2,ya,za),(W/2,ya,za),(W/2,ya,za+.07),(-W/2,ya,za+.07)],s);b.face([(W/2,yb,zb),(-W/2,yb,zb),(-W/2,yb,zb+.07),(W/2,yb,zb+.07)],s)
    for sx in(-1,1):
        R=[(sx*W/2,y,z) for y,z in P]+[(sx*W/2,y,z+.07) for y,z in P[::-1]];b.face(R if sx>0 else R[::-1],s)
    if L:[b.box(x-.03,x+.03,-.9,.7,2.56,2.66,s) for x in(-1.95,0,1.95)]
    b.box(-1.80,1.80,.09,.29,.38,2.32,s);[Q(b,-1.68,1.68,.50,2.20,'s_adteal',.088-.002) for _ in(0,)]
    b.face([(1.68,.292,.50),(-1.68,.292,.50),(-1.68,.292,2.20),(1.68,.292,2.20)],'s_adteal')
    if L==2:b.xz(rect(-1.80,1.80,.38,2.32),.06,.09,s,[rect(-1.68,1.68,.50,2.20)]);Q(b,-1.78,-1.52,2.335,2.42,'s_posterwh',.06);[b.box(x-.02,x+.02,.14,.22,2.32,2.56,s,'tb') for x in(-1.4,1.4)]
# ================================================================ planters and flower beds
def leaves(b,rng,n,site,lmin,lmax,wd,mats):
    """n small folded leaves; site() -> point, outward normal"""
    for i in range(n):
        p,n_=site();p,n_=V(p),V(n_).normalized();a=n_.orthogonal().normalized();a=Matrix.Rotation(rng.uniform(0,6.283),3,n_)@a;c=n_.cross(a);l=rng.uniform(lmin,lmax);w=l*wd;k=n_*l*rng.uniform(.15,.55);t=p+a*l+k*.5;m=rng.choice(mats)
        if L==2:b.face([p,p+a*l*.45+c*w+k,t],m);b.face([p,t,p+a*l*.45-c*w+k],m)
        else:b.face([p-c*w,p+a*l,p+c*w],m) if (a.cross(c)).dot(n_)*-1>0 else b.face([p-c*w,p+c*w,p+a*l],m)
def urn(b,kind):
    """white stone flower urn of 二校门: octagonal foot, fluted waist, volutes, lotus bowl"""
    rng=random.Random(3)
    if L==2:return props.planter(kind)
    m='s_urn';n=q(12,12,6);b.lathe([(.29,0),(.29,.10)],m,8,smooth=False) if L else None
    b.lathe([(.25,.10),(.155,.36),(.17,.50),(.36,.585),(.50,.73),(.505,.83),(.56,.90),(.50,.925)] if L else [(.27,0),(.155,.36),(.50,.73),(.55,.92)],m,n)
    h,M=dict(red=(.27,['s_fred','s_fred','s_leaf1']),yellow=(.34,['s_leaf2','s_leaf1']),purple=(.16,['s_leafred','s_firis']))[kind];top=dict(red='s_fred',yellow='s_leaf2',purple='s_leafred')[kind]
    if L==0:b.lathe([(.53,.90),(.60 if kind=='yellow' else .53,.98),(.38,.92+h*.8),(0,.92+h)],'s_leaf3' if kind=='yellow' else top,6);return
    b.lathe([(.50,.90),(.50,.96),(.38,.92+h*.75),(0,.92+h)],'s_leaf2' if kind!='red' else 's_leaf1',10)
    def dome_():
        a=rng.uniform(0,6.283);s=math.sqrt(rng.random());return (.52*s*math.cos(a),.52*s*math.sin(a),.93+h*math.sqrt(max(0,1-s*s))),(s*math.cos(a),s*math.sin(a),.5+math.sqrt(1-s*s))
    leaves(b,rng,300,dome_,.07,.11,.35,M)
    if kind=='yellow':
        def skirt():a=rng.uniform(0,6.283);d=rng.random();r=.52+.12*math.sin(d*2.2);return (r*math.cos(a),r*math.sin(a),1.0-.30*d**1.4),(math.cos(a),math.sin(a),.4)
        leaves(b,rng,210,skirt,.09,.14,.40,['s_leaf3','s_leaf3','s_leaf4'])
    if kind=='red':
        def rim():a=rng.uniform(0,6.283);return (.54*math.cos(a),.54*math.sin(a),.94+.05*rng.random()),(math.cos(a),math.sin(a),.5)
        leaves(b,rng,90,rim,.05,.08,.45,['s_fpink'])
for k_ in('red','yellow','purple'):asset('planter_'+k_,k_)(urn)
@asset('planter_brick')
def _(b):
    """至善路: red planter 1.2 x 1.0 x 0.85 with upright ribs in a frame, thick rough granite cap, low grass"""
    x,y,h=.56,.46,.68;m='s_brickred'
    if L==0:b.box(-x,x,-y,y,0,h,m,'bt');b.box(-.62,.62,-.52,.52,h,.85,'granite');b.face([(-.45,-.35,.853),(.45,-.35,.853),(.45,.35,.853),(-.45,.35,.853)],'s_leaf1');return
    b.box(-x+.03,x-.03,-y+.03,y-.03,0,h,m,'bt')
    for r in range(4):
        w,d=(x,y) if r%2==0 else (y,x)
        with b.at(0,0,0,90*r):
            for a,c in((-w,-w+.09),(w-.09,w)):b.box(a,c,-d,-d+.03,0,h,m,'bnt')
            b.box(-w+.09,w-.09,-d,-d+.03,0,.09,m,'bnew');b.box(-w+.09,w-.09,-d,-d+.03,h-.06,h,m,'tnew')
            n=q(int((2*w-.2)/.066),q(0,6,0),0)
            for i in range(n):
                a=-w+.10+(2*w-.20)*i/n;e=(2*w-.20)/n;P=[(a,-d+.03),(a+e*.28,-d+.003),(a+e*.72,-d+.003),(a+e,-d+.03)]
                for (u,v),(u2,v2) in zip(P,P[1:]):b.face([(u,v,.09),(u2,v2,.09),(u2,v2,h-.06),(u,v,h-.06)],m)
    G_='granite';X,Y_=.62,.52;t=.17
    b.box(-X,X,-Y_,-Y_+t,h,.85,G_);b.box(-X,X,Y_-t,Y_,h,.85,G_);b.box(-X,-X+t,-Y_+t,Y_-t,h,.85,G_,'ns');b.box(X-t,X,-Y_+t,Y_-t,h,.85,G_,'ns')
    b.face([(-X+t,-Y_+t,.80),(X-t,-Y_+t,.80),(X-t,Y_-t,.80),(-X+t,Y_-t,.80)],'s_leaf1' if L<2 else 's_soil2');rng=random.Random(2)
    if L:b.push(Matrix.Translation((0,0,.80)));blades(b,rng,q(1500,60,0),X-t-.02,Y_-t-.02,.10 if L==2 else .13,['s_leaf4','s_leaf1','s_leaf1'],.004 if L==2 else .012);b.pop()
@asset('planter_tub')
def _(b):
    """low white tub with pansies in the axis behind the 二校門 arch (ref/gate17.jpg)"""
    m='s_urn';n=q(64,14,6);rng=random.Random(6);b.push(Matrix.Diagonal((1.45,1,1,1)))
    b.lathe([(.40,0),(.40,.05),(.44,.07),(.46,.12),(.50,.20),(.53,.34),(.545,.40),(.56,.41),(.575,.44),(.575,.49),(.55,.50),(.50,.50),(.49,.46),(0,.46)] if L==2 else [(.40,0),(.44,.08),(.53,.36),(.575,.44),(.575,.50),(.50,.50)] if L else [(.40,0),(.575,.5)],m,n)
    if L==2:
        for i in range(24):      # moulded scroll band
            a=2*math.pi*i/24;c=V((.532*math.cos(a),.532*math.sin(a),.30));u=V((-math.sin(a),math.cos(a),0));pipe(b,[c+u*.055*math.cos(k*.785)+V((0,0,.035*math.sin(k*.785))) for k in range(8)],.007,m,5,True)
    b.lathe([(.51,.47),(.42,.56),(0,.62)] if L else [(.55,.5),(0,.62)],'s_leaf1' if L else 's_pansyp',q(24,10,6));b.pop()
    if L:
        def site():a=rng.uniform(0,6.283);u=math.sqrt(rng.random());return (.76*u*math.cos(a),.53*u*math.sin(a),.50+.13*math.sqrt(1-u*u*.95)),(.6*u*math.cos(a),.6*u*math.sin(a),1)
        leaves(b,rng,q(1500,110,0),site,.03 if L==2 else .07,.05 if L==2 else .11,.45,['s_leaf1','s_leaf2','s_leaf4'])
        for i in range(q(230,60,0)):
            p,n_=site();p=V(p)+V((0,0,.02));n_=(V(n_)+V((rng.gauss(0,.3),rng.gauss(0,.3)-.35,0))).normalized();a=n_.orthogonal().normalized();c=n_.cross(a);m_=rng.choice(['s_pansyp','s_pansyp','s_pansyw']);r=.034 if L==2 else .06
            b.face([p+(a*math.cos(t)+c*math.sin(t))*r*(1 if k%2 else .82) for k,t in enumerate([2*math.pi*j/q(8,4,4) for j in range(q(8,4,4))])],m_)
            if L==2:b.face([p+n_*.004+(a*math.cos(t)+c*math.sin(t))*.010 for t in(0,2.09,4.19)],'s_fyel')
@asset('planter_tri')
def _(b):
    """祖龙广场: fixed triangular planter with three timber seat units on wheels, one with a second tier (published drawing)"""
    t='s_timber2';R=.95;A=[(R*math.cos(math.radians(a)),R*math.sin(math.radians(a))) for a in(90,210,330)];In=[(x*.93,y*.93) for x,y in A];b.prism(A,0,.46,t,top=False)
    for i in range(3):j=(i+1)%3;b.face([(*A[i],.46),(*A[j],.46),(*In[j],.46),(*In[i],.46)],t);b.face([(*In[i],.46),(*In[j],.46),(*In[j],.42),(*In[i],.42)][::-1],t)
    b.face([(*p,.42) for p in In],'s_leaf1');rng=random.Random(5);n=q(14,5,2);a0=R/2+.03
    for i in range(3):
        with b.at(0,0,0,-120+120*i):
            P=[(.80,-a0),(-.80,-a0)]+[(.80*math.cos(math.pi+math.pi*k/n)*(1 if 0<k<n else .97),-a0-.72*abs(math.sin(math.pi*k/n))**.62) for k in range(1,n)]
            if L:b.prism([(x*.9,(y+a0)*.9-a0-.02) for x,y in P],0,.09,'rubber',top=False)
            b.prism(P,.09 if L else 0,.40,t)
            if L:
                b.face([(-.05,-a0-.70,.402),(.05,-a0-.70,.402),(.05,-a0-(.30 if i==1 else .01),.402),(-.05,-a0-(.30 if i==1 else .01),.402)],'s_panel')
                for x in[-.6,-.4,-.2,.2,.4,.6][:q(6,0,0)]:b.face([(x-.002,-a0-.55,.4015),(x+.002,-a0-.55,.4015),(x+.002,-a0-(.30 if i==1 else .01),.4015),(x-.002,-a0-(.30 if i==1 else .01),.4015)],'s_soil2')
                if i==1:b.box(-.78,.78,-a0-.28,-a0,.40,.62,t,'b')
    if L:
        for i in range(q(6,3,0)):
            a=rng.uniform(0,6.28);d=rng.uniform(.25,.5);S=[(.08*math.cos(a),.08*math.sin(a),.42),(.03+d*.35*math.cos(a),d*.35*math.sin(a),1.15),(d*math.cos(a),d*math.sin(a),2.0+.3*rng.random())];thin(b,S,.016,'s_iron2',6)
        C_=[(rng.uniform(-.45,.45),rng.uniform(-.45,.45),rng.uniform(1.35,2.25),rng.uniform(.28,.45)) for _ in range(9)]
        def site():c=rng.choice(C_);v=V((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1))).normalized();return V(c[:3])+v*c[3]*rng.uniform(.5,1),(v.x,v.y,abs(v.z)+.6)
        leaves(b,rng,q(2400,330,0),site,.05 if L==2 else .11,.08 if L==2 else .17,.36,['s_leaf4','s_leaf1','s_leaf1','s_leaf2'])
    else:b.lathe([(0,.45),(.03,1.2),(.6,1.8),(0,2.4)],'s_leaf1',5)
@asset('planter_stone')
def _(b):
    """low granite-topped tree planter of the path 二校门 - sundial, 3 x 2 m ring open in the middle"""
    x,y,h=1.5,1.0,.45;m='greybrick';G_='granite'
    P=[(-x,-y),(x,-y),(x,y),(-x,y)];b.sweep(P,[(0,0),(0,h-.08)],m,True)
    b.sweep(P,[(-.30,h-.02),(-.30,h-.10),(0,h-.10),(.03,h-.10),(.03,h),(-.30,h)][2:] if 0 else [(0,h-.08),(.035,h-.08),(.035,h),(-.30,h),(-.30,h-.10)],G_,True);b.face([(-x+.3,-y+.3,h-.10),(x-.3,-y+.3,h-.10),(x-.3,y-.3,h-.10),(-x+.3,y-.3,h-.10)],'s_soil2')
def bed(b,rng,n,X,Y_,z,lmin,lmax,wd,mats):
    def site():return (rng.uniform(-X,X),rng.uniform(-Y_,Y_),z*rng.uniform(.55,1.05)),(rng.gauss(0,.5),rng.gauss(0,.5),1)
    leaves(b,rng,n,site,lmin,lmax,wd,mats)
def blades(b,rng,n,X,Y_,H,mats,w=.016):
    for i in range(n):
        x,y=rng.uniform(-X,X),rng.uniform(-Y_,Y_);a=rng.uniform(0,6.283);d=V((math.cos(a),math.sin(a),0));s=V((-d.y,d.x,0))*w*rng.uniform(.8,1.3);h=H*rng.uniform(.75,1.15);p=V((x,y,0));m1=p+d*h*.22+V((0,0,h*.75));t=p+d*h*rng.uniform(.55,.8)+V((0,0,h*rng.uniform(.6,.95)));m=rng.choice(mats)
        for sg in(1,-1):
            F=[[p-s,p+s,m1+s*.8,m1-s*.8],[m1-s*.8,m1+s*.8,t]] if L==2 else [[p-s*2.2,p+s*2.2,t]]
            for f in F:b.face(f if sg>0 else [q_-d*.002 for q_ in f[::-1]],m)   # 2 mm apart: kit.build merges coincident faces and keeps only one
@asset('flowerbed_iris')
def _(b):
    """2 x 1 m of yellow-green iris with a few violet flowers (main gate island, science park side)"""
    rng=random.Random(1)
    if L==0:b.box(-1,1,-.5,.5,0,.38,'s_leaf4','b');return
    b.face([(-1,-.5,.01),(1,-.5,.01),(1,.5,.01),(-1,.5,.01)],'s_soil2');blades(b,rng,q(2300,400,0),.98,.48,.52,['s_leaf4','s_leaf3','s_leaf1','s_leaf4'])
    for i in range(q(26,12,0)):
        x,y=rng.uniform(-.95,.95),rng.uniform(-.45,.45);z=rng.uniform(.5,.62)
        for k in range(q(6,3,0)):a=2*math.pi*k/q(6,3,1)+x;d=V((math.cos(a),math.sin(a),0));s=V((-d.y,d.x,0));p=V((x,y,z));f=[p-V((0,0,.01)),p+d*.045+s*.022+V((0,0,.02)),p+d*.065-V((0,0,.012)),p+d*.045-s*.022+V((0,0,.02))];b.face(f,'s_firis');b.face([q_-V((0,0,.002)) for q_ in f[::-1]],'s_firis') if L==2 else None
@asset('flowerbed_rose')
def _(b):
    """2 x 1 m: clipped plum-leaf barberry in front, rose bushes behind (紫荆路 crossing)"""
    rng=random.Random(2);b.box(-1,1,-.46,.02,0,.42,'s_leafred','b')
    if L==0:b.box(-1,1,.02,.5,0,.65,'s_leaf1','b');return
    b.box(-.97,.97,.02,.48,0,.50,'s_leaf2','b')
    def front():
        if rng.random()<.45:return (rng.uniform(-1,1),-.46,rng.uniform(.02,.42)),(rng.gauss(0,.3),-1,rng.gauss(.2,.3))
        return (rng.uniform(-1,1),rng.uniform(-.46,.02),.42),(rng.gauss(0,.4),rng.gauss(0,.4),1)
    leaves(b,rng,q(3300,300,0),front,.03 if L==2 else .07,.045 if L==2 else .10,.42,['s_leafred','s_leafred','s_bronzelet'])
    def back():a=rng.uniform(0,6.283);u=rng.random();k=rng.choice((-.65,0,.65));r=math.sqrt(1-u*u);return (k+.36*r*math.cos(a),.26+.26*r*math.sin(a),.32+.45*u),(r*math.cos(a),r*math.sin(a),u+.2)
    leaves(b,rng,q(2600,330,0),back,.04 if L==2 else .08,.06 if L==2 else .13,.38,['s_leaf1','s_leaf2','s_leaf4'])
    for i in range(q(34,14,0)):
        p,n=back();p,n=V(p)*1.0,V(n).normalized();a=n.orthogonal().normalized();c=n.cross(a);m=rng.choice(['s_frose','s_frose','s_fred','s_fyel'])
        for k in range(q(3,1,0)):r=.045-.012*k;P=[p+n*(.012+.012*k)+(a*math.cos(t)+c*math.sin(t))*r for t in[k+2*math.pi*j/5 for j in range(5)]];b.face(P,m)
def massed(b,cols,H=.32,n2=2600):
    rng=random.Random(8);k=len(cols)
    if L==0:
        for i,m in enumerate(cols):b.box(-1,1,-.5+i/k,-.5+(i+1)/k,0,H,m,'b')
        return
    b.box(-1,1,-.5,.5,0,H*.6,'s_leaf2','b')
    for i,m in enumerate(cols):
        def site(i=i):return (rng.uniform(-1,1),rng.uniform(-.5+i/k,-.5+(i+1)/k),H*rng.uniform(.62,1.05)),(rng.gauss(0,.45),rng.gauss(0,.45),1)
        leaves(b,rng,q(n2,290,0)//k,site,.03 if L==2 else .07,.05 if L==2 else .11,.45,[m,m,m,'s_leaf1'])
    def side():s=rng.choice((-1,1));return ((rng.uniform(-1,1),s*.5,rng.uniform(.02,H)),(0,s,.3)) if rng.random()<.67 else ((s,rng.uniform(-.5,.5),rng.uniform(.02,H)),(s,0,.3))
    leaves(b,rng,q(1500,120,0),side,.04 if L==2 else .08,.06 if L==2 else .12,.42,['s_leaf1','s_leaf2','s_leaf4'])
@asset('flowerbed_red')
def _(b):massed(b,['s_fpink','s_fred','s_fred'])
@asset('flowerbed_mixed')
def _(b):massed(b,['s_fyel','s_fred','s_firis'])
# ================================================================ preview
WIDE=dict(board_led=5,board_poster=4,board_notice=3,board_info=3,booth_security=3,busstop=5,lamp_road=2.5,bannerpole_cyan=3,camera_pole=3.5,sign_limit25=3.6,planter_tri=2.4,planter_stone=3)
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def build():
    only=[x for x in os.environ.get('A_ONLY','').split(',') if x];lod=int(os.environ.get('A_LOD',2));gap=float(os.environ.get('A_GAP',2));x=0;O=[]
    for n,f in ASSETS.items():
        if only and not any(n==p or (p.endswith('*') and n.startswith(p[:-1])) for p in only):continue
        o=f(lod);w=WIDE.get(n,1);x+=(w-1)/2;o.location=(x,0,0);x+=gap+(w-1)/2;O.append(o);print('ASSET',n,'lod',lod,'x',round(o.location.x,2),'faces',len(o.data.polygons),'tris',tris(o),flush=True)
    return O
def stats():
    """table of triangle counts for the three levels"""
    for n,f in ASSETS.items():
        r=[]
        for l in(2,1,0):o=f(l);r.append((len(o.data.polygons),tris(o)));bpy.data.objects.remove(o)
        print('STAT',n,*r,'OVER' if r[0][0]>25000 or r[1][1]>1000 or r[2][1]>100 else '',flush=True)
