"""Zone "sci_west": 西体育馆 (1919 front, 1931 hall behind), 理科楼 with its arcades and the sunken amphitheatre, 天文台, 生命科学馆 (伟伦馆), 医学科学楼, 郑裕彤医学楼, 蒙民伟楼, 生物技术馆 (old foreign students' house), one small house.
Evidence: research/bld_west.md sections 1-6, 12, 13; photos ref/bld_west; roofs from the satellite. Everything is written in the frame of its building; fr(b,side,pos) is a wall frame: u = +x (s), +y (e), -x (n), -y (w), -y' outside.
Parts no photo shows are marked 'inferred'.   Textures sw_* were painted for this file (pantiles, standing-seam metal, ivy, brick colours)."""
from zkit import *
def _capfoot(b,a,c,r,m,_r=context.ridge):
    """ridge cap with its underside: the edges stand clear of the tiles, from below one looked into the hollow"""
    _r(b,a,c,r,m);a,c=V(a),V(c);d=c-a
    if d.length<.25:return
    t=V((-d.y,d.x,0)).normalized();up=d.cross(t).normalized();up=up if up.z>0 else -up;p,q=t*r*1.15-up*r*.35,-t*r*1.15-up*r*.35;b.face([a+q,a+p,c+p,c+q],m)
ridge=context.ridge=_capfoot
import glob as _g
SIZE.update(sw_tile=2.64,sw_seam=3.6,sw_seamd=3.6,sw_ivy=1.6,sw_brick=2,sw_orange=2,sw_dred=2,sw_old=2,sw_tan=2,sw_tand=2);[SIZE.setdefault(k,4) for k in('g_lawn','g_lawn_dark')]
def _l(h):return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
PLAIN.update(sw_conc=(_l('#aca9a1'),.85,0),sw_concj=(_l('#8d8b85'),.9,0),sw_concw=(_l('#cbc7bb'),.85,0),sw_fr=(_l('#2f3234'),.45,.2),sw_red=(_l('#8e2b2b'),.5,0),sw_stone=(_l('#928c83'),.85,0),sw_stoned=(_l('#7c776f'),.9,0),sw_tower=(_l('#c5bdaa'),.8,0),sw_towerd=(_l('#a89f8e'),.85,0),sw_rail=(_l('#5e3d3a'),.6,.1),sw_basalt=(_l('#5d5c56'),.85,0),sw_basaltj=(_l('#45443f'),.9,0),
  sw_dome=(_l('#b9bcc0'),.38,.45),sw_domed=(_l('#9a9da2'),.4,.45),sw_gl1=((.045,.065,.075),.05,0),sw_gl2=((.10,.14,.165),.08,0),sw_curt=((.36,.37,.36),.4,0),sw_curtr=((.17,.03,.05),.5,0),sw_teal=((.10,.20,.20),.12,0),sw_teal2=((.16,.27,.26),.15,0),sw_blue=((.045,.115,.21),.05,0),sw_blue2=((.07,.17,.29),.06,0),sw_bluef=((.09,.24,.40),.35,.2),sw_mirror=((.10,.20,.33),.02,.25),sw_mirrorg=((.035,.075,.05),.03,.2),
  sw_black=((.014,.016,.018),.4,.3),sw_void=((.010,.010,.010),.9,0),sw_white=((.74,.73,.69),.6,0),sw_ink=((.03,.028,.027),.5,.2),sw_cream=(_l('#d8cfa8'),.8,0),sw_green=(_l('#5fb491'),.5,.1),sw_greend=(_l('#3b7a66'),.5,.1),sw_roof=((.075,.075,.08),.9,0),sw_lant=((.33,.47,.33),.3,.1),sw_lantb=((.60,.66,.58),.4,.1),sw_gran=(_l('#b9ae9d'),.8,0),sw_grand=(_l('#948a7c'),.85,0),sw_riser=(_l('#6b6157'),.9,0),
  sw_leaf1=((.040,.100,.017),.6,0),sw_leaf2=((.062,.142,.024),.6,0),sw_leaf3=((.095,.19,.034),.6,0),sw_mesh=((.018,.040,.036),.5,.2),sw_salmon=(_l('#d99a7c'),.7,0),sw_brickd=(_l('#7d3f30'),.85,0),sw_glroof=((.13,.18,.155),.14,.1),sw_board=((.45,.33,.12),.35,.5),sw_grass=((.075,.16,.028),.9,0),sw_pave=(_l('#cbb8a2'),.85,0),sw_redsign=((.20,.018,.015),.6,0),sw_dent=(_l('#8a4f38'),.9,0),sw_dirt=(_l('#6b6459'),.95,0),sw_ring=(_l('#7f5346'),.88,0))
_ft=lambda n:next(iter(_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+n)),'/System/Library/Fonts/Supplemental/Songti.ttc')
XK,WB,LB=_ft('Xingkai.ttc'),_ft('WeibeiSC-Bold.otf'),_ft('Libian.ttc')
H2=2**.5
_tc={}
def text(b,s,xc,y,z,h,m='gold',font='/System/Library/Fonts/Supplemental/Songti.ttc',dep=.06,sp=1.08):
    """as zkit.text, but none in the middle and far levels, coarser curves for small letters and no side walls on thin ones"""
    if LV<1:return
    import bpy
    res=2 if h>.45 and LV>1 else 1;thin=dep<=.035;k=(s,font,h,sp,dep)
    if k not in _tc:
        c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=h;c.align_x='CENTER';c.space_character=sp;c.resolution_u=res;c.extrude=0 if thin else dep/2;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(o);F=[[tuple(me.vertices[v].co) for v in p.vertices] for p in me.polygons if thin or p.normal.z>-.5]
        if thin:F=[f if sum(f[i-1][0]*f[i][1]-f[i][0]*f[i-1][1] for i in range(len(f)))>0 else f[::-1] for f in F]
        _tc[k]=F;bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    for f in _tc[k]:b.face([(xc+p[0],y-(.006 if thin else dep/2+p[2]),z+p[1]) for p in f],m)
# ------------------------------------------------------------------ frames, glazing, walls
def fr(b,side,pos):
    """wall frame of an axis-parallel wall at x or y = pos"""
    return b.at(0,pos,0,0) if side=='s' else b.at(pos,0,0,90) if side=='e' else b.at(0,pos,0,180) if side=='n' else b.at(pos,0,0,-90)
def Q(b,x0,x1,z0,z1,m,y=0):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def sty(**k):
    """cv/rh: relative positions of mullions and transoms, ex: extra bars (kind,t,from,to), g: glass choice"""
    d=dict(cv=(.5,),rh=(.7,),fr='sw_fr',fw=.06,bar=.05,rev=.20,sill=None,sm=None,rm=None,g=(('glass',5),('sw_gl1',4),('sw_gl2',1),('sw_curt',1)),ex=(),half=.25,cm='sw_curt');d.update(k)
    for q in('cv','rh'):
        if isinstance(d[q],int):d[q]=tuple(i/d[q] for i in range(1,d[q]))
    return d
def pick(rng,g):
    t=rng.random()*sum(w for _,w in g)
    for n,w in g:
        t-=w
        if t<=0:return n
    return g[0][0]
def pn(b,x0,x1,z0,z1,y,S,lv,rng):
    fm,f,bw=S['fr'],S['fw'],S['bar']/2;G=pick(rng,S['g']);a,c,e,g=(x0+f,x1-f,z0+f,z1-f) if lv>=0 else (x0,x1,z0,z1);d=.05 if lv>1 else .012
    if lv>=0:
        o=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)];i=[(a,y,e),(c,y,e),(c,y,g),(a,y,g)]
        for k in range(4):b.face([o[k],o[(k+1)%4],i[(k+1)%4],i[k]],fm)
        if lv>1:
            for k in range(4):p,q=i[k],i[(k+1)%4];b.face([p,q,(q[0],y+d,q[2]),(p[0],y+d,p[2])],fm)
    b.face([(a,y+d,e),(c,y+d,e),(c,y+d,g),(a,y+d,g)],G)
    if lv<0:return
    if lv>0 and rng.random()<S['half']:
        t=rng.choice((.25,.35,.5));u,v=(a,a+(c-a)*t) if rng.random()<.5 else (c-(c-a)*t,c);Q(b,u,v,e,g,S['cm'],y+d-.004)
    X=lambda t:a+(c-a)*t;Z=lambda t:e+(g-e)*t
    for k,t,u,v in [('v',t,0,1) for t in S['cv']]+[('h',t,0,1) for t in S['rh']]+(list(S['ex']) if lv>0 else []):
        q=(X(t)-bw,X(t)+bw,Z(u),Z(v)) if k=='v' else (X(u),X(v),Z(t)-bw,Z(t)+bw);yf=y+(.008 if k=='v' else .014) if lv>1 else y+d-(.006 if k=='v' else .009)
        if lv>1:b.box(q[0],q[1],yf,y+d,q[2],q[3],fm,'nbt' if k=='v' else 'nwe')
        else:Q(b,*q,fm,yf)
def wl(b,xa,xb,z0,z1,m,ops=(),lv=LV,rng=random):
    """one wall plane with openings (x0,x1,z0,z1,style or None for a bare hole)"""
    if lv<0:
        for o in ops:
            if o[4]:pn(b,o[0],o[1],o[2],o[3],-.04,o[4],-1,rng)
    ops_=[o for o in ops if lv>=0 or o[4] is None];xs=sorted({xa,xb}|{o[k] for o in ops_ for k in(0,1)});runs=[]
    for a,c in zip(xs,xs[1:]):
        if c-a<1e-4:continue
        k=tuple(sorted({(o[2],o[3]) for o in ops_ if o[0]<(a+c)/2<o[1]}))
        if runs and runs[-1][2]==k:runs[-1][1]=c
        else:runs.append([a,c,k])
    for a,c,k in runs:
        z=z0
        for e,g in k:
            if e>z+1e-4:Q(b,a,c,z,e,m)
            z=max(z,g)
        if z<z1-1e-4:Q(b,a,c,z,z1,m)
    if lv<0:return
    for x0,x1,e,g,S in ops:
        if S is None:continue
        r=S['rev'];rm=S['rm'] or m
        if r>.01:
            b.face([(x0,0,e),(x0,r,e),(x0,r,g),(x0,0,g)],rm);b.face([(x1,0,g),(x1,r,g),(x1,r,e),(x1,0,e)],rm);b.face([(x0,0,g),(x0,r,g),(x1,r,g),(x1,0,g)],rm);b.face([(x0,0,e),(x1,0,e),(x1,r,e),(x0,r,e)],S['sm'] or rm)
        pn(b,x0,x1,e,g,r-.05 if r>.06 else -.02,S,lv,rng)
        if S['sill'] and lv>0:b.box(x0-.06,x1+.06,-.07,0,e-.1,e,S['sill'],'n')
def cap(b,q,z0,z1,m='sw_conc',o=.05,t=.35,zi=None,jo=2.4,joints=True):
    """concrete parapet band round a closed outline: outer face z0..z1, flat top, inner face down to zi"""
    b.sweep(q,[(0,z0),(o,z0),(o,z1),(-t,z1),(-t,z0 if zi is None else zi)],m,True)
    if LV>0 and joints:
        for p,r in zip(q,q[1:]+q[:1]):
            L=math.dist(p,r);n=int(L/jo)
            with edge(b,p,r):
                for i in range(1,n):x=L*i/n;Q(b,x-.012,x+.012,z0,z1,'sw_concj',-o-.004)
def flat(b,q,z,m='sw_roof',holes=()):b.fill([(*p,z) for p in q],m,[[(*p,z) for p in h] for h in holes])
def acu(b,x,z,y=0,w=.84):
    if LV<0:return
    if LV<1:return b.box(x-w/2,x+w/2,y-.42,y-.08,z,z+.58,'acbox','n')
    b.box(x-w/2,x+w/2,y-.42,y-.08,z,z+.58,'acbox','');r=.22;b.face([(x-.12+r*math.cos(t*math.pi/4),y-.424,z+.29+r*math.sin(t*math.pi/4)) for t in range(8)],'grille')
    for e in(-.3,.3):b.box(x+e-.02,x+e+.02,y-.44,y,z-.05,z,'pipe','n')
def feet(b,x0,x1,y0,y1,z0,z1,m='pipe'):
    """two cross stands under a roof duct"""
    for x in(x0+.35,x1-.35):b.box(x-.05,x+.05,y0+.06,y1-.06,z0,z1,m,'bt')
def cond(b,x,y,z,n=1,dx=1.2):
    """roof condensers"""
    if LV<0:return
    for i in range(n):
        u=x+i*dx;b.box(u-.5,u+.5,y-.42,y+.42,z,z+1.25,'acbox','b')
        if LV>0:b.lathe([(.35,z+1.262),(0,z+1.262)],'grille',8,u,y)
def vents(b,P,z,r=.32):
    """silver ball ventilators"""
    if LV<0:return
    for x,y in P:
        b.cyl(r*.55,z,z+.7,'steel',x,y,8 if LV>0 else 5,False)
        if LV>0:b.ball(r,x,y,z+.85,'steel',8)
        else:b.lathe([(r,z+.7),(0,z+1.2)],'steel',5,x,y)
def steps(b,x0,x1,y,z,m='sw_gran',tr=.33,ends=0):
    """flight down to the ground in front of y; ends: treads also turn round both ends"""
    n=max(1,round(z/.15));r=z/n
    if LV<0:return b.box(x0,x1,y-n*tr*.6,y,0,z*.7,m,'nb')
    for i in range(n):k=(n-1-i)*tr*ends;b.box(x0-k,x1+k,y-(n-1-i)*tr-tr,y,r*i,r*(i+1),m,'nb')
def tubes(b,P,r,m,seg=6):
    for p,q in zip(P,P[1:]):b.tube(p,q,r,m,seg)
def rail(b,P,h=1.0,m='iron',gap=1.6,r=.022,bars=0,n=2):
    """railing along points (x,y,z): posts every gap, n horizontals, or pickets every `bars` metres"""
    if LV<0:return
    for p,q in zip(P,P[1:]):
        L=math.dist(p,q);k=max(1,round(L/gap));f=lambda t,h_:tuple(p[j]+(q[j]-p[j])*t+(h_ if j==2 else 0) for j in range(3))
        if LV>0:
            for i in range(k+1):b.tube(f(i/k,0),f(i/k,h),r,m,5)
            if bars:
                j=max(1,round(L/bars))
                for i in range(1,j):b.tube(f(i/j,.08),f(i/j,h),r*.5,m,4)
        for j in range(n):b.tube(f(0,h*(1-j/n)),f(1,h*(1-j/n)),r if j==0 else r*.7,m,5 if LV>0 else 3)
def vtext(b,s,x,z,h,m='gold',font=XK,step=1.18,y=0,dep=.05):
    if LV<1:return
    for i,c in enumerate(s):text(b,c,x,y,z-h*(.9+step*i),h,m,font,dep)
def board(b,x,z,w,h,s,m='sw_white',ink='sw_ink',th=.1,size=None,y=0,font=WB):
    """vertical name board"""
    b.box(x-w/2,x+w/2,y-th,y,z,z+h,m,'n')
    if LV>0:k=size or min(w*.62,h/len(s)*.80);vtext(b,s,x,z+h-(h-k*1.12*len(s))/2+k*.06,k,ink,font,1.12,y-th,.02)
def archw(b,x0,x1,z0,z1,m,ops,rev=.3,back=False,lv=None,n=8):
    """wall 0..rev thick with arched holes ops=(xa,xb,za,zs,rise)"""
    O=[arch(a,c,e,s,n if LV>0 else 4,r) for a,c,e,s,r in ops]
    for o,q in zip(O,ops):
        if q[2]<=z0+1e-6:o[0]=(o[0][0],z0);o[1]=(o[1][0],z0)
    # holes that start at the floor become notches in the outline
    P=[(x0,z0)]
    for o,q in sorted(zip(O,ops),key=lambda t:t[1][0]):
        if q[2]<=z0+1e-6:P+=[(q[0],z0)]+o[2:][::-1]+[(q[1],z0)]
    P+=[(x1,z0),(x1,z1),(x0,z1)];q2=[];[q2.append(p) for p in P if not q2 or math.dist(p,q2[-1])>1e-5];H=[o for o,q in zip(O,ops) if q[2]>z0+1e-6]
    b.fill([(x,0,z) for x,z in q2],m,[[(x,0,z) for x,z in h] for h in H])
    if back:
        b.fill([(x,rev,z) for x,z in q2][::-1],m,[[(x,rev,z) for x,z in h] for h in H])
        b.face([(x0,rev,z0),(x0,0,z0),(x0,0,z1),(x0,rev,z1)],m);b.face([(x1,0,z0),(x1,rev,z0),(x1,rev,z1),(x1,0,z1)],m)
    for o,q in zip(O,ops):
        k=len(o);F=q[2]<=z0+1e-6
        for i in range(k):
            if F and i==0:continue
            p,r=o[i],o[(i+1)%k]
            if math.dist(p,r)>1e-5:b.face([(p[0],0,p[1]),(r[0],0,r[1]),(r[0],rev,r[1]),(p[0],rev,p[1])],m)
# ------------------------------------------------------------------ Boston ivy: a bulging sheet with ragged edges, single leaves on top of it when near
class Noise:
    def __init__(s,rng,k):s.k=k;s.a=[[rng.random() for _ in range(64)] for _ in range(64)]
    def __call__(s,x,y):
        x=x/s.k+90;y=y/s.k+90;i,j=int(x),int(y);u,v=x-i,y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);A=s.a;g=lambda p,q:A[p%64][q%64];return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def ivy(b,x0,x1,z0,z1,rng,holes=(),dens=.8,low=None,high=None,lv=None,thick=.16,y=0,leaves=1.):
    """on a wall frame. dens 0..1 cover; low(x)/high(x): ragged lower/upper limit; holes: (x0,x1,z0,z1) kept free"""
    lv=LV if lv is None else lv;c={2:.3,1:.45,0:.8,-1:1.7}[lv];nx=max(1,round((x1-x0)/c));nz=max(1,round((z1-z0)/c));dx,dz=(x1-x0)/nx,(z1-z0)/nz;n1,n2,n3=Noise(rng,1.7),Noise(rng,.55),Noise(rng,.9)
    lo=low or (lambda x:z0-9);hi=high or (lambda x:z1+9)
    def cov(x,z):
        v=(dens-.5)*1.5+(n1(x,z*.6)-.5)*1.5+(n2(x,z)-.5)*.5
        if lv>=0:
            v=min(v,(z-lo(x))*1.2+(n2(x*2.2,3)-.5)*1.3,(hi(x)-z)*1.4+(n2(x*1.7,9)-.5)*.8+.2)
            for a,d,e,g in holes:
                o=max(a-x,x-d,e-z,z-g);v=min(v,o*4+.05+(n2(x*2,z*2)-.5)*.25)
        else:v=min(v,z-lo(x)+.5,hi(x)-z+.5)
        return v
    C=[[cov(x0+dx*(i+.5),z0+dz*(j+.5))>0 for j in range(nz)] for i in range(nx)];at=lambda i,j:0<=i<nx and 0<=j<nz and C[i][j];D={}
    def P(i,j):
        if (i,j) not in D:
            k=sum(at(i-p,j-q) for p in(0,1) for q in(0,1));x,z=x0+dx*i,z0+dz*j;d=.02+(thick*(.35+1.1*n3(x,z)) if k==4 else 0)
            if k<4 and lv>=0:x=min(max(x+rng.uniform(-.3,.3)*dx,x0),x1);z=min(max(z+rng.uniform(-.3,.3)*dz,z0),z1)
            D[i,j]=(x,y-d,z)
        return D[i,j]
    for i in range(nx):
        for j in range(nz):
            if C[i][j]:b.face([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],'sw_ivy',None,lv>0)
    if lv<1 or not leaves:return
    n=int((x1-x0)*(z1-z0)*(42 if lv>1 else 9)*leaves);s0=.085 if lv>1 else .15
    for _ in range(n):
        x,z=rng.uniform(x0,x1),rng.uniform(z0,z1);v=cov(x,z)
        if v<-.03 or z<.05:continue
        i,j=min(nx-1,int((x-x0)/dx)),min(nz-1,int((z-z0)/dz));d=.03+(thick*(.35+1.1*n3(x,z)) if C[i][j] and v>.12 else .03)+rng.uniform(0,.05);l=s0*rng.uniform(.8,1.4);a=rng.gauss(0,.45);t=rng.uniform(.12,.65);ca,sa=math.cos(a),math.sin(a)
        L=[(0,.35),(-.62,.18),(-.5,-.35),(0,-1.05),(.5,-.35),(.62,.18)];q=[]
        for u,w in L:uu,ww=(u*ca-w*sa)*l,(u*sa+w*ca)*l;q.append((x+uu,y-d-(l*.3-ww)*t*.8,z+ww))
        b.face(q,'sw_leaf1' if v<.5 and rng.random()<.5 else rng.choice(('sw_leaf2','sw_leaf2','sw_leaf1','sw_leaf3')))
# ------------------------------------------------------------------ 西体育馆
def gym(s):
    b,lv,rng=s.b,s.lv,s.rng;BR='sw_old';TL='sw_tile';XF=31.2;XB=10.0;YC=3.0;HW=15.6;Y0,Y1=YC-HW,YC+HW;VA=8.75;RI=13.35;SL=(RI-VA)/((XF-XB)/2);XM=(XF+XB)/2;ST='sw_stone'
    # ---- centre front, u = y-YC
    pk=(-9.55,0,9.55);pr=[]
    for c in pk:pr+=[(c-3.55,VA),(c-1.9,VA+.88),(c-.25,VA+1.92),(c+.25,VA+1.92),(c+1.9,VA+.88),(c+3.55,VA)]
    prof=[(-HW,VA)]+pr+[(HW,VA)]
    lun=[arch(c-2.46,c+2.46,5.9,6.28,18 if lv>0 else 8) for c in pk];TE=4.12
    for sd,X in(('e',XF),('w',XB)):
        F=1 if sd=='e' else -1
        with b.at(X,YC,0,90*F):
            z0=0 if sd=='e' else 0
            if lv>=0:
                b.fill([(x,0,z) for x,z in [(-HW,z0),(HW,z0)]+prof[::-1]],BR,[[(x,0,z) for x,z in o] for o in lun]+([[(-.85,0,.35),(.85,0,.35),(.85,0,3.0),(-.85,0,3.0)]] if F>0 else []))
                for c,o in zip(pk,lun):
                    for i in range(len(o)):
                        p,q=o[i],o[(i+1)%len(o)];b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],.22,q[1]),(p[0],.22,p[1])],BR)
                    window(b,o,.12,'sw_mesh',8,5,.10,.05 if lv>0 else .07,.06,'sw_gl1')
                    # red-painted frame and the brick ring round it
                    for r0,r1,yy,mm in((2.36,2.48,-.035,'sw_red'),(2.48,2.84,-.012,'sw_ring')):
                        k=18 if lv>0 else 8;A=[math.pi*i/k for i in range(k+1)];I=[(c+r0,5.9)]+[(c+r0*math.cos(a),6.28+r0*math.sin(a)) for a in A]+[(c-r0,5.9)];O=[(c+r1,5.9)]+[(c+r1*math.cos(a),6.28+r1*math.sin(a)) for a in A]+[(c-r1,5.9)]
                        for i in range(len(I)-1):b.face([(I[i][0],yy,I[i][1]),(O[i][0],yy,O[i][1]),(O[i+1][0],yy,O[i+1][1]),(I[i+1][0],yy,I[i+1][1])],mm)
                        if mm=='sw_red' and lv>0:
                            for i in range(len(I)-1):b.face([(I[i][0],yy,I[i][1]),(I[i+1][0],yy,I[i+1][1]),(I[i+1][0],.12,I[i+1][1]),(I[i][0],.12,I[i][1])],mm);b.face([(O[i][0],yy,O[i][1]),(O[i][0],0,O[i][1]),(O[i+1][0],0,O[i+1][1]),(O[i+1][0],yy,O[i+1][1])],mm)
                    b.box(c-2.48,c+2.48,-.05,.12,5.82,5.92,'sw_red','n')
                xs=[-HW]+[c+e*2.02 for c in pk for e in(-1,1)]+[HW]
                for i in range(0,len(xs),2):b.box(xs[i],xs[i+1],-.05,0,7.80,7.98,'sw_red','n')
            else:
                b.fill([(x,0,z) for x,z in [(-HW,z0),(HW,z0)]+prof[::-1]],BR)
                for o in lun:b.fill([(x,-.05,z) for x,z in arch(o[0][0],o[1][0],5.9,6.28,6)],'sw_gl1')
                b.box(-HW,HW,-.03,0,7.80,7.98,'sw_red','n')
            b.fill([(x,.42,z) for x,z in [(-HW+.4,VA-.3),(HW-.4,VA-.3)]+[(max(-HW+.4,min(HW-.4,x)),z) for x,z in prof[::-1]]][::-1],BR)
            # stone coping along the wave, knob on each peak
            P=prof
            for (x0,z0_),(x1,z1_) in zip(P,P[1:]):
                a=[(x0,-.09,z0_-.02),(x1,-.09,z1_-.02),(x1,-.09,z1_+.13),(x0,-.09,z0_+.13)];b.face(a,ST);b.face([a[3],a[2],(x1,.48,z1_+.13),(x0,.48,z0_+.13)],ST);b.face([(x0,0,z0_-.02),(x1,0,z1_-.02),a[1],a[0]],ST);b.face([(x1,.48,z1_-.02),(x0,.48,z0_-.02),(x0,.48,z0_+.13),(x1,.48,z1_+.13)],ST)
            if lv>=0:
                for c in pk:b.box(c-.24,c+.24,-.14,.5,VA+1.9,VA+2.22,ST,'b')
                for x in(-4.35,4.35):  # downpipes with a red hopper
                    b.box(x-.06,x+.06,-.14,-.02,TE if F>0 else .2,8.0,'pipe','n');b.box(x-.16,x+.16,-.24,0,7.55,8.25,'sw_red','n')
                for x in(-14.35,-4.95,5.0,14.35):  # diamond stones with dark funnels
                    b.fill([(x+.36*q,-.03,6.75+.42*w) for q,w in((0,-1),(1,0),(0,1),(-1,0))],ST)
                    if lv>0:b.tube((x,-.02,6.9),(x,-.42,6.62),.10,'iron',10,.21);b.tube((x+.05,-.12,6.95),(x+.12,-.12,7.5),.07,'iron',8)
            if F<0:continue
            # ---- granite portico
            D=4.0;y1=-D-.55
            b.box(-HW+.05,HW-.05,-D-.45,0,0,.34,'sw_stoned','nb');b.box(-HW-.45,HW+.45,-D-.95,0,0,.17,'sw_stoned','nb')
            cx=[-14.9,-14.08]+[-11.5+2.5*i-.05 for i in range(0)]+[(-12.5+2.5*i)+1.0 for i in range(10)]+[14.08,14.9];cx=[-14.9,-14.1]+[-11.45+2.545*i for i in range(10)]+[14.1,14.9]
            sg=18 if lv>1 else 12 if lv>0 else 8 if lv==0 else 5
            def col(x,y):
                if lv>=0:b.box(x-.29,x+.29,y-.29,y+.29,.34,.44,ST,'b');b.box(x-.29,x+.29,y-.29,y+.29,3.18,3.30,ST,'t')
                b.lathe([(.28,.44),(.28,.50),(.225,.55),(.215,.62),(.215,1.6),(.18,2.98),(.18,3.02),(.21,3.03),(.21,3.07),(.26,3.18)] if lv>0 else [(.23,.44),(.195,3.18)],ST,sg,x,y)
            for x in cx:col(x,-D)
            for e in(-1,1):
                for yy in(-2.0,-.3):col(e*14.9,yy)
            X=15.3
            for yb,o,z0,z1 in((0,0,3.30,3.72),(0,.07,3.72,3.80),(0,.22,3.80,TE)):b.box(-X-o,X+o,-D-.3-o,0,z0,z1,ST,'nt')
            top(b,-X-.22,X+.22,-D-.52,0,TE,'sw_stoned');b.face([(-X+.6,-D+.3,3.302),(-X+.6,0,3.302),(X-.6,0,3.302),(X-.6,-D+.3,3.302)],'sw_stoned')
            for e in(-1,1): # solid stone blocks at the ends, side parapets that climb to the wall
                x0,x1=(-X-.1,-X+1.15) if e<0 else (X-1.15,X+.1);b.box(x0,x1,-D-.38,-D+.02,TE,TE+1.0,ST,'b');b.box(x0-.05,x1+.05,-D-.43,-D+.07,TE+1.0,TE+1.1,ST,'')
                x0,x1=(-X-.1,-X+.28) if e<0 else (X-.28,X+.1);P=[(-D+.02,TE),(0,TE),(0,TE+1.55),(-2.2,TE+1.5),(-2.9,TE+1.02),(-D+.02,TE+1.0)]
                b.fill([(x0,y,z) for y,z in P][::-1],ST);b.fill([(x1,y,z) for y,z in P],ST)
                for (ya,za),(yb,zb) in zip(P[2:],P[3:]):b.face([(x0,ya,za),(x0,yb,zb),(x1,yb,zb),(x1,ya,za)],ST)
            ps=cx[2:12]
            for x in ps:
                b.box(x-.19,x+.19,-D-.36,-D+.02,TE,TE+.92,ST,'b');b.box(x-.23,x+.23,-D-.40,-D+.06,TE+.92,TE+1.02,ST,'')
            if lv>=0:
                E=[-X+1.15]+ps+[X-1.15]
                for i in range(len(E)-1):
                    p,q=E[i]+(.19 if i else 0),E[i+1]-(.19 if i<len(E)-2 else 0);y=-D-.17
                    for z in((.12,.80) if lv>0 else (.80,)):b.box(p,q,y-.018,y+.018,TE+z-.018,TE+z+.018,'iron','we')
                    if lv>0:
                        m=(p+q)/2;w=.34
                        for t in range(1,8):
                            x=p+(q-p)*t/8
                            if abs(x-m)>w:b.box(x-.009,x+.009,y-.009,y+.009,TE+.13,TE+.79,'iron','bt')
                        L=[(m,TE+.14),(m+w,TE+.46),(m,TE+.78),(m-w,TE+.46)]
                        for u,v in zip(L,L[1:]+L[:1]):b.tube((u[0],y,u[1]),(v[0],y,v[1]),.012,'iron',4)
                # under the terrace: door, stairs along the wall, stone course on the terrace
                b.box(-1.0,1.0,-.95,0,.34,.5,'sw_stoned','nb');leafdoor(b,-.85,.85,.35,3.0,.2,'wood_dark',2)
                for q in([(-.85,.35),(-.85,3.0)],[(.85,3.0),(.85,.35)],[(-.85,3.0),(.85,3.0)]):b.face([(q[0][0],0,q[0][1]),(q[1][0],0,q[1][1]),(q[1][0],.2,q[1][1]),(q[0][0],.2,q[0][1])][::-1],BR)
                for e in(-1,1):
                    for i in range(10 if lv>0 else 5):
                        k=10 if lv>0 else 5;w=3.1/k;x=e*(12.6-w*i);b.box(x,x-e*w,-1.15,0,.34,.34+1.7*(i+1)/k,'sw_stoned','nb')
                    b.box(e*9.5,e*7.6,-1.15,0,1.86,2.04,'sw_stoned','n')
                    if lv>0:rail(b,[(e*12.6,-1.1,.5),(e*9.5,-1.1,2.04),(e*7.6,-1.1,2.04)],.95,'iron',1.0,.02);Q(b,*sorted((e*9.2,e*8.0)),2.05,3.25,'wood_dark',-.02);Q(b,*sorted((e*4.9,e*6.3)),1.3,2.8,'glass',-.02);b.box(*sorted((e*4.85,e*6.35)),-.05,0,1.2,1.3,ST,'n')
                for p,q in((-6.2,-1.2),(1.3,6.2),(-13.2,-8),(12,14.9)):b.box(p,q,-.12,0,TE,TE+.42,'sw_gran','n')
                for x,w,h in((-13.2,.55,.75),(-12.55,.45,.35),(-11.95,.42,.55)):b.box(x-w/2,x+w/2,-.22,0,TE+.95,TE+.95+h,'alu_grey','n')
                if lv>0:rail(b,[(-10.5,-.6,TE),(-5.8,-.6,TE)],1.0,'iron',1.2,.014,.3);rail(b,[(6.4,-.6,TE),(11.6,-.6,TE)],1.0,'iron',1.2,.014,.3)
                b.tube((0,-.55,TE),(0,-.55,TE+7),.075,'iron',8);b.tube((0,-.55,TE+7),(0,-.55,20.2),.055,'iron',6)
                ivy(b,14.2,HW+.1,TE+.1,TE+2.4,rng,dens=.75,y=-.3)
    # ---- centre roof with skylights and monitor, parapet gables
    zr=lambda x:VA-.1+SL*(XF-.4-x if x>XM else x-XB-.4);GT=.42
    for d in(1,-1):
        xe=XF-.42 if d>0 else XB+.42;f=[(xe,Y0+GT,zr(xe)),(xe,Y1-GT,zr(xe)),(XM,Y1-GT,zr(XM)),(XM,Y0+GT,zr(XM))];b.face(f if d>0 else f[::-1],TL)
        Rr=90 if d>0 else -90;x0_=5.25;x1_=.55  # skylight strip in the slope: distances from the ridge
        zz=lambda t:zr(XM)-SL*t
        with b.at(XM,YC,0,Rr):
            HL=12.6;y=lambda t:-t;q=lambda t,o:zz(t)+o
            b.face([(-HL,-x0_,q(x0_,.14)),(HL,-x0_,q(x0_,.14)),(HL,-x1_,q(x1_,.14)),(-HL,-x1_,q(x1_,.14))],'sw_teal2')
            b.face([(-HL,-x0_-.06,q(x0_,-.05)),(HL,-x0_-.06,q(x0_,-.05)),(HL,-x0_-.06,q(x0_,.17)),(-HL,-x0_-.06,q(x0_,.17))],'sw_mesh');b.face([(-HL,-x0_-.06,q(x0_,.17)),(HL,-x0_-.06,q(x0_,.17)),(HL,-x0_+.05,q(x0_,.19)),(-HL,-x0_+.05,q(x0_,.19))],'sw_mesh')
            for e in(-1,1):f=[(e*HL,-x0_,q(x0_,-.05)),(e*HL,-x1_,q(x1_,-.05)),(e*HL,-x1_,q(x1_,.17)),(e*HL,-x0_,q(x0_,.17))];b.face(f if e>0 else f[::-1],'sw_mesh')
            if lv>=0:
                n=44 if lv>0 else 22
                for i in range(n+1):x=-HL+2*HL*i/n;b.face([(x-.025,-x0_,q(x0_,.165)),(x+.025,-x0_,q(x0_,.165)),(x+.025,-x1_,q(x1_,.165)),(x-.025,-x1_,q(x1_,.165))],'sw_mesh')
                t=(x0_+x1_)/2;b.face([(-HL,-t-.04,q(t+.04,.175)),(HL,-t-.04,q(t+.04,.175)),(HL,-t+.04,q(t-.04,.175)),(-HL,-t+.04,q(t-.04,.175))],'sw_mesh')
            # dark ridge monitor, half of it
            zt=zr(XM);b.face([(-HL+.2,-.72,zt-.25),(HL-.2,-.72,zt-.25),(HL-.2,-.72,zt+.42),(-HL+.2,-.72,zt+.42)],'sw_mesh');b.face([(-HL+.05,-.9,zt+.42),(HL-.05,-.9,zt+.42),(HL-.05,-.9,zt+.50),(-HL+.05,-.9,zt+.50)],ST);b.face([(-HL+.05,-.9,zt+.50),(HL-.05,-.9,zt+.50),(HL-.05,0,zt+.62),(-HL+.05,0,zt+.62)],'roof_mid');b.face([(-HL+.05,0,zt+.42),(HL-.05,0,zt+.42),(HL-.05,-.9,zt+.42),(-HL+.05,-.9,zt+.42)],'sw_mesh')
            for e in(-1,1):f=[(e*(HL-.05),-.72,zt-.25),(e*(HL-.05),0,zt-.25),(e*(HL-.05),0,zt+.62),(e*(HL-.05),-.9,zt+.5)];b.face(f if e>0 else f[::-1],'sw_mesh')
    for e in(-1,1): # gable walls standing above the roof
        with b.at(XM,YC+e*HW,0,0 if e<0 else 180):
            h=(XF-XB)/2;sl=lambda x:VA+.42+(RI-VA)*(1-abs(x)/h);P=[(-h,0),(h,0),(h,VA+.12),(h-.9,VA+.12),(h-.9,sl(h-.9)),(.62,sl(.62)),(-.62,sl(.62)),(-h+.9,sl(h-.9)),(-h+.9,VA+.12),(-h,VA+.12)]
            b.fill([(x,0,z) for x,z in P],BR);b.fill([(x,GT,z) for x,z in P[2:]][::-1],BR)
            b.face([(h-.9,0,VA+.12),(h,0,VA+.12),(h,GT,VA+.12),(h-.9,GT,VA+.12)],ST);b.face([(-h,0,VA+.12),(-h+.9,0,VA+.12),(-h+.9,GT,VA+.12),(-h,GT,VA+.12)],ST)
            for d in(-1,1):
                a,c=(d*(h-.8),sl(h-.8)),(d*.55,sl(.55));v=[(a[0],-.12,a[1]-.02),(c[0],-.12,c[1]-.02),(c[0],-.12,c[1]+.16),(a[0],-.12,a[1]+.16)];w=[(x,GT+.12,z) for x,_,z in v]
                for f in([v[0],v[1],v[2],v[3]],[w[1],w[0],w[3],w[2]],[v[3],v[2],w[2],w[3]],[v[1],v[0],w[0],w[1]],[v[0],v[3],w[3],w[0]]):b.face(f if d<0 else f[::-1],ST)
                b.box(d*(h-1.45)-.35,d*(h-1.45)+.35,-.14,GT+.14,sl(h-.9)-.2,sl(h-1.45)+.36,ST,'b')
            b.box(-.62,.62,-.16,GT+.16,sl(.62)-.1,RI+1.0,ST,'b');b.box(-.42,.42,-.10,GT+.10,RI+1.0,RI+1.3,ST,'b')
    # ---- the two hipped wings
    WF,WB_=30.5,12.9;EV=7.2
    S1=sty(cv=2,rh=(.72,),fr='sw_mesh',rev=.24,sill=None,g=(('glass',5),('sw_gl1',3)),half=.12);S0=sty(cv=3,rh=(),fr='sw_mesh',rev=.24,sill='sw_stone',half=.1,g=(('glass',5),('sw_gl1',3)))
    for e in(-1,1):
        ya,yb=(Y0-18.0,Y0) if e<0 else (Y1,Y1+17.2);L=yb-ya;cu=[2.6,5.7,8.85,12.0,15.1] if e<0 else [L-15.1+.6,L-12.0+.4,L-8.85-.1,L-5.7-.3,L-2.6-.3]
        cu=cu if e<0 else [1.6,4.6,7.7,10.85,13.95];di=2
        def ow(cs,door=None):
            o=[]
            for i,c in enumerate(cs):
                o.append((c-.74,c+.74,4.45,6.72,S1))
                if i==door:o.append((c-.72,c+.72,.62,3.05,None))
                else:o.append((c-.74,c+.74,1.62,3.12,S0))
            return o
        with b.at(WF,ya,0,90):
            wl(b,0,L,.55,EV,BR,ow(cu,di),lv,rng);Q(b,0,L,0,.55,'sw_stone',-.08);b.face([(0,-.08,.55),(L,-.08,.55),(L,0,.55),(0,0,.55)],'sw_stone')
            for i,c in enumerate(cu):
                if i!=di and lv>0:b.box(c-.76,c+.76,-.015,.03,3.55,4.42,'sw_stone','n')
            c=cu[di];b.box(c-1.05,c-.72,-.10,.05,.55,3.05,'sw_gran','n');b.box(c+.72,c+1.05,-.10,.05,.55,3.05,'sw_gran','n')
            if lv>=0:
                leafdoor(b,c-.72,c+.72,.62,3.05,.25,'wood_dark',2,.35);b.face([(c-.72,0,3.05),(c-.72,.25,3.05),(c+.72,.25,3.05),(c+.72,0,3.05)],BR);b.face([(c-.72,0,.62),(c+.72,0,.62),(c+.72,.25,.62),(c-.72,.25,.62)],'sw_stone')
                for q in(-1,1):f=[(c+q*.72,0,.62),(c+q*.72,.25,.62),(c+q*.72,.25,3.05),(c+q*.72,0,3.05)];b.face(f if q<0 else f[::-1],BR)
            else:Q(b,c-.72,c+.72,.62,3.05,'wood_dark',-.03)
            steps(b,c-1.3,c+1.3,-.08,.60,'sw_stoned',.32)
            for q in(-1,1):b.box(c+q*1.5-.2,c+q*1.5+.2,-1.25,-.08,0,.75,'sw_stone','nb')
            if lv>0:
                b.box(c+1.25,c+1.95,-.05,0,2.1,2.6,'gold','n');b.box(c-1.95,c-1.25,-.05,0,2.1,2.6,'gold','n')
                b.box((.55 if e<0 else L-.55)-.06,(.55 if e<0 else L-.55)+.06,-.16,-.04,.3,EV-.1,'pipe','');acu(b,(12.0 if e<0 else .9),.12,-.08);acu(b,(16.2 if e<0 else 3.3),.12,-.08);b.tube((c-1.3,-.35,2.85),(c-1.3,-.35,3.2),.14,'globe',8);b.tube((c-1.3,-.35,3.0),(c-1.3,0,3.0),.025,'iron',5)
            # creeper: south wing from the door to the centre, hanging free; north wing nearly all
            h=[(c-.95,c+.95,0,3.0)]
            if e<0:ivy(b,7.1,L+.05,.3,EV+.25,rng,h,.98,lambda x:(6.9 if x<7.2 else 2.9 if x<10.2 else .9 if x<12.2 else 2.3+.7*math.sin(x*2.2)),None,thick=.34);ivy(b,5.4,7.6,6.55,EV+.1,rng,(),.9,thick=.2)
            else:ivy(b,-.05,L-.1,.25,6.75,rng,h,1.0,lambda x:(.2 if x<6.4 else 3.0-.5*math.sin(x*3.1) if x<13.4 else 2.3+.8*math.sin(x*4)),lambda x:6.45+.35*math.sin(x*1.9),thick=.30)
        for sd,ln in(('s' if e<0 else 'n',WF-WB_),('w',L)):
            with (b.at(WB_,ya) if sd=='s' else b.at(WF,yb,0,180) if sd=='n' else b.at(WB_,yb,0,-90)):
                n=5;cs=[ln*(i+.5)/n for i in range(n)];wl(b,0,ln,.55,EV,BR,ow(cs),lv,rng);Q(b,0,ln,0,.55,'sw_stone',-.08);b.face([(0,-.08,.55),(ln,-.08,.55),(ln,0,.55),(0,0,.55)],'sw_stone')
                if sd!='w':b.box(-.08,0,-.08,.02,0,.55,'sw_stone','');b.box(ln,ln+.08,-.08,.02,0,.55,'sw_stone','')
        o=1.0;sl=.475;ho=EV+.05-o*sl+.36;q=[(WB_,ya),(WF,ya),(WF,yb),(WB_,yb)]
        yy0,yy1=(ya,yb+3) if e<0 else (ya-3,yb);P=Pitch(R(WB_,WF,yy0,yy1),ho,sl,'hhgh' if e<0 else 'ghhh',o,0)
        # the roof stops at the gable wall of the centre
        P.plan=clip(P.plan,(0,-1,yb) if e<0 else (0,1,-ya));P.ed.append((0,-1,yb) if e<0 else (0,1,-ya));P.core.append(P.ed[-1]);roof(b,[P],TL,.13,'sw_tile');xm=(WB_+WF)/2;g=[(WB_-o,ho-.16),(WF+o,ho-.16),(WF+o,ho),(xm,ho+sl*(xm-WB_+o)),(WB_-o,ho)];yj=yb if e<0 else ya;b.face([(x,yj,z) for x,z in (g[::-1] if e<0 else g)],BR)
        L_=[(WB_-o,yb),(WB_-o,ya-o),(WF+o,ya-o),(WF+o,yb)] if e<0 else [(WF+o,ya),(WF+o,yb+o),(WB_-o,yb+o),(WB_-o,ya)]
        b.sweep(L_,[(-o,ho-.16+.0),(-.05,ho-.16),(-.02,ho-.10),(0,ho+.01)],'sw_stoned')
        if lv>0:
            for (p,r) in zip(L_,L_[1:]):
                l=math.dist(p,r);n=int(l/1.45)
                with edge(b,p,r):
                    for i in range(n):x=l*(i+.5)/n;b.box(x-.06,x+.06,.12,o-.02,ho-.36,ho-.16,'sw_stone','nt')
    # corner of creeper climbing on the centre wall, left of the terrace
    with b.at(XF,YC,0,90):ivy(b,-HW-.02,-HW+1.1,4.2,VA+.3,rng,(),.95,thick=.3);ivy(b,-HW,-HW+3.0,VA-.55,VA+.28,rng,(),.8,thick=.25,y=-.05)
    # ---- 1931 hall: long gabled roof between parapet gables, buttressed brick walls (sides inferred)
    X0,X1,YA,YB=-39.5,-11.3,-16.4,21.8;EH=9.6;SH=.43;rz=EH+SH*(X1-X0)/2
    SW=sty(cv=4,rh=4,fr='sw_mesh',rev=.3,g=(('glass',4),('sw_gl1',4)),half=0,sill='sw_stone')
    for sd,x in(('e',X1),('w',X0)):
        with b.at(x,YA if sd=='e' else YB,0,90 if sd=='e' else -90):
            L=YB-YA;n=8;o=[(L*(i+.5)/n-1.35,L*(i+.5)/n+1.35,5.2,8.6,SW) for i in range(n)];wl(b,0,L,0,EH,BR,o,lv,rng);Q(b,0,L,0,.6,'sw_stone',-.06);b.face([(0,-.06,.6),(L,-.06,.6),(L,0,.6),(0,0,.6)],'sw_stone')
            for i in range(n+1):x_=min(max(L*i/n,.4),L-.4);b.box(x_-.35,x_+.35,-.32,0,0,EH-.9,BR,'nb');b.face([(x_-.35,-.32,EH-.9),(x_+.35,-.32,EH-.9),(x_+.35,0,EH-.45),(x_-.35,0,EH-.45)],'sw_stone')
            b.box(0,L,-.42,0,EH-.05,EH+.12,'sw_stoned','n')
            if sd=='w':ivy(b,0,L,.2,8.8,rng,[(a-.05,c+.05,e,g) for a,c,e,g,_ in o],.72)
    for e in(-1,1):
        with b.at((X0+X1)/2,YA if e<0 else YB,0,0 if e<0 else 180):
            h=(X1-X0)/2;g=lambda x:EH+.55+(rz-EH)*(1-abs(x)/h);P=[(-h,0),(h,0),(h,EH+.55),(h-1.1,EH+.55),(h-1.1,g(h-1.1)),(.9,g(.9)),(.9,rz+1.05),(-.9,rz+1.05),(-.9,g(.9)),(-h+1.1,g(h-1.1)),(-h+1.1,EH+.55),(-h,EH+.55)]
            lunb=arch(-3,3,8.2,8.8,14 if lv>0 else 6);b.fill([(x,0,z) for x,z in P],BR,[[(x,0,z) for x,z in lunb]] if lv>=0 else []);b.fill([(x,.4,z) for x,z in P[2:]+[(-h,EH),(h,EH)]][::-1],BR)
            for xs_,z0_,z1_ in((.9,g(.9),rz+1.05),(h-1.1,EH+.55,g(h-1.1))):
                for d in(-1,1):f=[(d*xs_,0,z0_),(d*xs_,.4,z0_),(d*xs_,.4,z1_),(d*xs_,0,z1_)];b.face(f if d>0 else f[::-1],BR)
            if lv>=0:
                for i in range(len(lunb)):p,q=lunb[i],lunb[(i+1)%len(lunb)];b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],.25,q[1]),(p[0],.25,p[1])],BR)
                window(b,lunb,.18,'sw_mesh',8,5,.1,.05,.06,'sw_gl1')
            for d in(-1,1):
                a,c=(d*(h-1.1),g(h-1.1)),(d*.9,g(.9));v=[(a[0],-.1,a[1]),(c[0],-.1,c[1]),(c[0],-.1,c[1]+.18),(a[0],-.1,a[1]+.18)];w=[(x,.5,z) for x,_,z in v]
                for f in([v[0],v[1],v[2],v[3]],[w[1],w[0],w[3],w[2]],[v[3],v[2],w[2],w[3]],[v[1],v[0],w[0],w[1]],[v[0],v[3],w[3],w[0]]):b.face(f if d<0 else f[::-1],ST)
                x0,x1=sorted((d*h,d*(h-1.15)));b.box(x0-.06,x1+.06,-.1,.5,EH+.55,EH+.75,ST,'')
            b.box(-1.0,1.0,-.1,.5,rz+1.05,rz+1.25,ST,'');Q(b,-h,h,0,.6,'sw_stone',-.06);b.face([(-h,-.06,.6),(h,-.06,.6),(h,0,.6),(-h,0,.6)],'sw_stone')
            if e>0:ivy(b,-h,h,.2,EH+3.2,rng,[(-3.1,3.1,8.1,11.8)],.93,None,lambda x:g(x)-.5)
    for d in(1,-1):
        xe,xm=(X1 if d>0 else X0)+d*.35,(X0+X1)/2;f=[(xe,YA+.4,EH+.12-.0),(xe,YB-.4,EH+.12),(xm,YB-.4,rz+.27),(xm,YA+.4,rz+.27)];b.face(f if d>0 else f[::-1],TL)
    ridge(b,((X0+X1)/2,YA+.4,rz+.27),((X0+X1)/2,YB-.4,rz+.27),.16,TL)
    # low rooms on its west side, pool hall between the two buildings, flat yards (satellite)
    s.mass(R(-46.3,X0-.33,-13.6,3.4),[3.2],BR,style(bay=3.6,w=1.2,h=1.5,fr='frame_green',rows=2,lint=None),('flat','roof_mid',.25),pl=.3);s.mass(R(-46.3,X0-.33,4.0,21.2),[3.2],BR,style(bay=3.6,w=1.2,h=1.5,fr='frame_green',rows=2,lint=None),('flat','roof_mid',.25),pl=.3)
    PX0,PX1=X1+.33,XB-.42;s.mass(R(PX0,PX1,-6.0,11.6),[6.2],BR,style(bay=3.8,w=1.9,h=3.2,sill=1.8,fr='frame_green',cols=3,rows=3,lint=None),('gable',.34,TL,.5,'x'),pl=.4,blank='ew')
    s.mass(R(PX0,PX1,12.4,25.6),[3.8],BR,style(bay=3.6,w=1.4,h=1.7,fr='frame_green',lint=None),('flat','roof_mid',.35),pl=.3);s.mass(R(PX0,PX1+2.2,-18.6,-6.8),[3.8],BR,style(bay=3.6,w=1.4,h=1.7,fr='frame_green',lint=None),('flat','roof_mid',.35),pl=.3,blank='e')
    zq=6.6+.5*.34;yy=lambda y:zq+(y+6.0)*.34+.10;b.face([(-6.5,-3.4,yy(-3.4)),(8,-3.4,yy(-3.4)),(8,1.2,yy(1.2)),(-6.5,1.2,yy(1.2))],'membrane')
    for q in([(-6.5,-3.4),(8,-3.4)],[(8,-3.4),(8,1.2)],[(-6.5,1.2),(-6.5,-3.4)]):b.face([(q[0][0],q[0][1],yy(q[0][1])-.25),(q[1][0],q[1][1],yy(q[1][1])-.25),(q[1][0],q[1][1],yy(q[1][1])),(q[0][0],q[0][1],yy(q[0][1]))],'alu_white')
#@@
# ------------------------------------------------------------------ a plain flat-roofed brick block with storeys, used for wings nobody photographed
def block(s,q,fl,m,S,w,h,sill,bay,z=0,pz=1.0,cm='sw_conc',rm='sw_roof',holes=(),blank=(),hid=None,mg=.7,pl=.5,plm='sw_gran',doors={},o=.05,wide=None,band=None):
    """q CCW outline, fl storey heights; windows w x h every bay; holes: light courts (CCW); hid(x,y,z): True where a neighbour covers the wall"""
    b,lv,rng=s.b,s.lv,s.rng;zt=z+sum(fl)
    for ci,C in enumerate([q]+[h_[::-1] for h_ in holes]):
        for i,(p,r,L) in enumerate(edges(C)):
            if L<.02:continue
            ux,uy=(r[0]-p[0])/L,(r[1]-p[1])/L;ops=[];n=int((L-2*mg)/bay+.35) if L>w+2*mg else 0
            if not(ci==0 and i in blank):
                za=z
                for f in fl:
                    for j in range(n):
                        x=mg+(L-2*mg)*(j+.5)/n;zz=za+sill
                        if hid and hid(p[0]+ux*x+uy*.6,p[1]+uy*x-ux*.6,zz+h/2):continue
                        ops.append((x-w/2,x+w/2,zz,min(zz+h,za+f-.05),S))
                    za+=f
            with edge(b,p,r):
                if ci==0 and i in doors:
                    dx,dw,dh=doors[i];ops=[o_ for o_ in ops if o_[1]<dx-dw/2-.2 or o_[0]>dx+dw/2+.2 or o_[2]>dh+.6];ops.append((dx-dw/2,dx+dw/2,.35,.35+dh,None));Q(b,dx-dw/2,dx+dw/2,.35,.35+dh,'glass',.25)
                    if lv>=0:
                        leafdoor(b,dx-dw/2,dx+dw/2,.35,.35+dh,.24,'sw_fr',2 if dw<2.4 else 4);b.box(dx-dw/2-.6,dx+dw/2+.6,-1.4,0,.6+dh,.8+dh,'sw_conc','n');steps(b,dx-dw/2-.4,dx+dw/2+.4,-1.0,.35);b.box(dx-dw/2-.4,dx+dw/2+.4,-1.0,.25,0,.35,'sw_gran','nb')
                        for e,ff in((dx-dw/2,0),(dx+dw/2,1)):g=[(e,0,.35),(e,.25,.35),(e,.25,.35+dh),(e,0,.35+dh)];b.face(g[::-1] if ff else g,m)
                        b.face([(dx-dw/2,0,.35+dh),(dx-dw/2,.25,.35+dh),(dx+dw/2,.25,.35+dh),(dx+dw/2,0,.35+dh)],m)
                wl(b,0,L,z,zt,m,ops,lv,rng)
                if band and lv>=0:
                    za=z
                    for f in fl[:-1]:za+=f;b.box(0,L,-.04,0,za-.12,za+.12,band,'nwe')
        if pl and z<.1 and ci==0:b.sweep(C,[(.06,0),(.06,pl-.06),(0,pl)],plm,True)
        if pz:cap(b,C,zt,zt+pz,cm,o,.3,zt-.05)
    flat(b,q,zt,rm,holes);return zt
# ------------------------------------------------------------------ 理科楼
def likelou(s):
    b,lv,rng=s.b,s.lv,s.rng;BR='sw_orange';CC='sw_conc';GR='sw_seam';AX=8.6;ZP,ZT=13.8,15.2;AR=4.1;SL=(4.5,8.0,11.5);WH=1.9
    W=sty(cv=2,rh=(.70,),rm='sw_fr',rev=.16,half=.45);W3=sty(cv=(.33,.67),rh=(.70,),rm='sw_fr',rev=.16,half=.45);WN=sty(cv=(),rh=(.70,),rm='sw_fr',rev=.16,half=.4);WT=sty(cv=2,rh=(.12,.36,.5,.74),rm='sw_fr',rev=.16,half=0,g=(('sw_teal',3),('glass',1)))
    def spand(u,w,k):
        if lv<1 or not k:return
        z=SL[k]-.42;b.box(u-w/2+.06,u+w/2-.06,-.035,0,z-.86,z,BR,'n');b.box(u-w/2-.05,u+w/2+.05,-.05,0,z+.32,z+.41,'sw_brickd','n')
    def sq(u):
        if lv>0:
            for r,y,m in((.30,-.03,'sw_brickd'),(.23,-.034,BR)):Q(b,u-r,u+r,12.45-r,12.45+r,m,y)
    pipe=lambda u,z0=AR:b.box(u-.06,u+.06,-.16,-.03,z0,ZP+.1,'alu_white','') if lv>=0 else None
    q=[(-42.2,-.2),(-32.7,-9.6),(49.9,-9.6),(59.4,-.1),(59.4,42),(49,42),(49,12.1),(35.9,-1),(-18.7,-1),(-31.8,12.1),(-31.8,41.5),(-42.2,41.5)]
    # ---- wings to the court: narrow window, then four bays of window pairs
    def wing(p,r,flip):
        L=math.dist(p,r);U=lambda s_:L-s_ if flip else s_
        with edge(b,p,r):
            o=[]
            for k,z in enumerate(SL):
                g=[(1.35,.95,WN)]+[(5.7+6.35*i+e*1.42,1.75,W) for i in range(4) for e in(-1,1)]
                for u,w,S in g:u=U(u);o.append((u-w/2,u+w/2,z,z+WH,S));spand(u,w,k)
            wl(b,0,L,AR,ZP,BR,o,lv,rng)
            for i in range(4):sq(U(2.65+6.35*i))
            for i in(0,2,4):pipe(U(2.55+6.3*i if i<4 else L-.4))
            # ground floor behind the arcade
            g=[(U(3+6.1*i)-1.5,U(3+6.1*i)+1.5,1.0,3.1,W3) for i in range(5)];wl(b,0,L,0,AR,BR,g,lv,rng)
            if lv>=0:
                for i in range(int(L/1.9)):
                    if rng.random()<.72:acu(b,1+1.9*i,AR+.05,-.05)
    wing((-31.8,12.1),(-31.8,41.5),0);wing((49,42),(49,12.1),1)
    # ---- court side of the south bar, u from the axis
    def sbar(y,rot,court):
        with b.at(AX,y,0,rot):
            o=[];HL=27.3 if court else 41.3
            for e in(-1,1):
                o.append((*sorted((e*2.6,e*3.6)),8.0,13.4,sty(cv=(),rh=(.22,.36,.62,.88),rm='sw_fr',rev=.12,half=0,g=(('sw_teal',2),('glass',2)))));o.append((*sorted((e*5.65,e*7.35)),SL[2],SL[2]+WH,W));o.append((*sorted((e*5.65,e*7.35)),4.6,10.5,WT))
                for c in(11.4,17.4,23.4)+(() if court else (29.4,35.4)):
                    for d in(-1.55,0,1.55):o.append((e*(c+d)-.55,e*(c+d)+.55,SL[2],SL[2]+WH,WN if lv<1 else sty(cv=(.5,),rh=(.70,),rm='sw_fr',rev=.16,bar=.045,half=.4)));spand(e*(c+d),1.1,2)
                    for d in(-1.32,1.32):
                        for k in(0,1):o.append((e*(c+d)-.85,e*(c+d)+.85,SL[k],SL[k]+WH,W));spand(e*(c+d),1.7,k)
                    sq(e*(c+3));pipe(e*(c+2.72)) if c>12 else None
                for k in range(3):o.append((e*26.55-.4,e*26.55+.4,SL[k],SL[k]+WH,WN)) if court else None
            o.append((-1.9,1.9,8.0,13.45,None));wl(b,-HL,HL,AR,ZP,BR,o,lv,rng)
            # glazed bay over the passage, concrete balcony and balconettes
            Y=-.55;P=[(-1.9,0),(-2.05,Y),(2.05,Y),(1.9,0)]
            for (p,r,nx) in((P[0],P[1],1),(P[1],P[2],4),(P[2],P[3],1)):
                with edge(b,p,r):curtain(b,0,math.dist(p,r),7.95,13.45,nx,1,0,'glass','sw_fr',.09,.05,lv=lv);l=math.dist(p,r);[b.box(0,l,-.05,0,z-.05,z+.05,'sw_fr','nwe') for z in(8.6,10.15,11.6,12.75) if lv>=0];Q(b,.05,l-.05,10.2,11.55,'sw_teal',-.004)
            b.face([(-2.05,Y,13.45),(2.05,Y,13.45),(1.9,0,13.45),(-1.9,0,13.45)],CC);b.box(-1.9,1.9,0,.05,13.4,13.45,CC,'') if lv>0 else None
            b.box(-3.7,3.7,-1.25,0,6.65,7.95,CC,'n')
            for e in(-1,1):b.box(*sorted((e*5.45,e*7.55)),-.85,0,10.55,11.45,CC,'n')
            if court and lv>=0:
                for e in(-1,1):
                    for i in range(9):
                        if rng.random()<.8:acu(b,e*(9.3+1.85*i),AR+.05,-.05)
            if not court:return
            H=[(a-.08,c+.08,z,g) for a,c,z,g,_ in o]+[(-2,2,7.9,13.5)];ivy(b,-3.9,3.9,6.5,7.9,rng,(),.8,y=-1.25,leaves=.7)
            ivy(b,-26,10,AR,ZT-.2,rng,H,.70,None,lambda x:11.8+2.2*math.sin(x*.55+1)+1.5*math.sin(x*1.3),leaves=.6,thick=.10);ivy(b,10,24,AR,ZP,rng,H,.47,None,lambda x:12.5-.5*(x-10),leaves=.5,thick=.08);ivy(b,7.5,9.4,AR,ZT+.05,rng,H,.95,leaves=.7)
    sbar(-1,180,True);sbar(-9.6,0,False)
    # ground floor of the south bar with the open passage
    for y,rot in((-1,180),(-9.6,0)):
        with b.at(AX,y,0,rot):
            for e in(-1,1):
                x0,x1=sorted((e*7.7,e*(27.3 if rot else 41.3)));wl(b,x0,x1,0,AR,BR,[(e*c-1.5,e*c+1.5,1.0,3.1,W3) for c in(11.4,17.4,23.4)] if rot else [(e*c-1.1,e*c+1.1,1.0,3.1,W) for c in(36.4,)],lv,rng)
    b.face([(AX-7.7,3,AR-.12),(AX+7.7,3,AR-.12),(AX+7.7,-9.6,AR-.12),(AX-7.7,-9.6,AR-.12)],'sw_concw')
    for e in(-1,1):
        x=AX+e*7.7;f=[(x,-9.6,0),(x,3,0),(x,3,AR),(x,-9.6,AR)];b.face(f if e<0 else f[::-1],BR);x+=e*.03;f=[(x,-1,0),(x,3,0),(x,3,AR),(x,-1,AR)];b.face(f if e>0 else f[::-1],BR)
        for y0,y1 in((-9.3,-7.9),(-5.4,-4.2),(-1.6,-.2)):
            x=AX+e*4.75;b.box(x-.5,x+.5,y0,y1,0,AR-.12,BR,'bt');b.box(x-.56,x+.56,y0-.06,y1+.06,0,1.0,'sw_gran','b')
    with b.at(AX,-9.6,0,0):archw(b,-7.7,7.7,0,AR,BR,[(-4.2,4.2,0,2.75,1.15),(-7.3,-5.3,0,2.95,.01),(5.3,7.3,0,2.95,.01)],.4,True)
    # ---- arcade round the court: segmental arches on piers with pointed granite caps
    def arcade(p,r,ops,x0=0,x1=None,ivyd=.95,both=False,piers=(),low=2.95,hh=2.45):
        L=math.dist(p,r)
        with edge(b,p,r):
            x1_=L if x1 is None else x1;archw(b,x0,x1_,0,AR,BR,[(c-w/2,c+w/2,0,2.35,.95) for c,w in ops],.42,True,n=10);b.box(x0,x1_,-.1,.52,AR,AR+.16,CC,'b');b.face([(x0,-.1,AR),(x0,0,AR),(x1_,0,AR),(x1_,-.1,AR)],CC)
            for u in piers:
                b.box(u-.42,u+.42,-.24,0,.95,2.65,BR,'nbt');b.box(u-.48,u+.48,-.30,0,0,.95,'sw_gran','nb');P=[(u-.46,-.28,2.65),(u+.46,-.28,2.65),(u,-.28,3.0)];b.face(P,'sw_gran');b.face([P[1],(u+.46,0,2.65),(u,0,3.0),P[2]],'sw_gran');b.face([(u-.46,0,2.65),P[0],P[2],(u,0,3.0)],'sw_gran')
                if both and lv>=0:b.box(u-.46,u+.46,.36,.5,0,.95,'sw_gran','b')
            if ivyd:ivy(b,x0,x1_,1.9,AR+.28,rng,[(c-w/2+.1,c+w/2-.1,0,hh) for c,w in ops],ivyd,lambda x:low+.35*math.sin(x*2.1)+(0 if any(abs(x-c)<w/2 for c,w in ops) else -.5*rng.random()),y=-.02,thick=.28)
    A3=[(-27.8,54),(-27.8,13.76),(-17.04,3),(34.24,3),(45,13.76),(45,56)]
    # south arcade (seen from the court it runs right to left)
    p,r=(34.24,3),(-17.04,3);L=51.28;m=L/2;ops=[(m+e*c,4.7) for e in(-1,1) for c in(11.4,17.4,23.2)]
    for x0,x1,o_ in((0,m-7.7,[q_ for q_ in ops if q_[0]<m]),(m+7.7,L,[q_ for q_ in ops if q_[0]>m])):arcade(p,r,o_,x0,x1,piers=[m+e*c for e in(-1,1) for c in(8.45,14.4,20.4) if x0<m+e*c<x1],ivyd=1.0,low=1.7,hh=1.75)
    with edge(b,p,r):
        b.push(Matrix.Translation((m,0,0)));archw(b,-7.7,7.7,0,AR,BR,[(-4.2,4.2,0,2.75,1.15),(-7.3,-5.3,0,2.95,.01),(5.3,7.3,0,2.95,.01)],.42,True);b.box(-7.7,7.7,-.1,.52,AR,AR+.16,CC,'b');b.face([(-7.7,-.1,AR),(-7.7,0,AR),(7.7,0,AR),(7.7,-.1,AR)],CC)
        for e in(-1,1):b.box(e*4.75-.6,e*4.75+.6,-.12,.5,0,1.0,'sw_gran','b')
        ivy(b,-7.7,7.7,2.6,AR+.3,rng,[(-4.0,4.0,0,3.35),(-3.2,3.2,0,3.62),(-1.8,1.8,0,3.85),(-7.2,-5.4,0,2.9),(5.4,7.2,0,2.9)],.97,thick=.28,y=-.02);b.pop()
    for sg,(p,r),bl in((-1,((-27.8,13.76),(-27.8,54)),41.5),(1,((45,56),(45,13.76)),42)):
        L=math.dist(p,r);n=7;k=L/n;ops=[(k*(i+.5),k-1.05) for i in range(n)];arcade(p,r,ops,piers=[k*i if 0<i<n else (.55 if i==0 else L-.55) for i in range(n+1)],low=2.9)
        # outer side north of the wing, and the flat roof
        X=-31.8 if sg<0 else 49;Y1=54 if sg<0 else 56;n=2 if sg<0 else 2;pp,rr=((X,Y1),(X,bl)) if sg<0 else ((X,bl),(X,Y1));L2=Y1-bl;k=L2/n
        arcade(pp,rr,[(k*(i+.5),k-1.1) for i in range(n)],piers=[k*i if 0<i<n else (.55 if i==0 else L2-.55) for i in range(n+1)],ivyd=.7)
    zr=AR+.02;Rf=lambda *P:(b.face([(x,y,zr) for x,y in P],'sw_roof'),b.face([(x,y,AR-.12) for x,y in P[::-1]],'sw_concw'))
    Rf((-31.8,12.1),(-27.8,13.76),(-27.8,54),(-31.8,54));Rf((45,13.76),(49,12.1),(49,56),(45,56));Rf((-18.7,-1),(AX-7.7,-1),(AX-7.7,3),(-17.04,3));Rf((AX+7.7,-1),(35.9,-1),(34.24,3),(AX+7.7,3));b.face([(x,y,zr) for x,y in((AX-7.7,-1),(AX+7.7,-1),(AX+7.7,3),(AX-7.7,3))],'sw_roof')
    # ---- cut corners: frontispieces 物理 (SE) and 數學 (SW) with their porches
    for (p,r,nm,arc) in(((49,12.1),(35.9,-1),'物理',1),((-18.7,-1),(-31.8,12.1),'數學',0)):
        L=math.dist(p,r);M=L/2
        with edge(b,p,r):
            b.push(Matrix.Translation((M,0,0)));o=[(e*7.2-.65,e*7.2+.65,z,z+WH,W) for e in(-1,1) for z in SL]
            wl(b,-M,M,AR,ZP,BR,o,lv,rng);[spand(e*7.2,1.3,k) for e in(-1,1) for k in(1,2)];wl(b,-M,M,0,AR,BR,[(-1.9,1.9,.75,3.3,None)],lv,rng);[pipe(e*(M-.3)) for e in(-1,1)]
            F=-1.5;HB=5.15
            body=[(-HB,AR),(HB,AR),(HB,15.15),(3.5,15.15),(3.5,15.75),(1.35,15.75),(1.35,14.55),(-1.35,14.55),(-1.35,15.75),(-3.5,15.75),(-3.5,15.15),(-HB,15.15)];rec=rect(-3.4,3.4,5.9,13.55)
            b.fill([(x,F,z) for x,z in body],BR,[[(x,F,z) for x,z in rec]])
            for e in(-1,1):
                f=[(e*HB,F,AR),(e*HB,0,AR),(e*HB,0,15.15),(e*HB,F,15.15)];b.face(f if e>0 else f[::-1],BR);f=[(e*3.4,F,5.9),(e*3.4,.15,5.9),(e*3.4,.15,13.55),(e*3.4,F,13.55)];b.face(f if e<0 else f[::-1],BR)
                x0,x1=sorted((e*3.42,e*(HB+.06)));b.box(x0,x1,F-.07,.25,15.15,15.72,CC,'');x0,x1=sorted((e*1.35,e*3.56));b.box(x0,x1,F-.07,.25,15.75,16.32,CC,'');f=[(e*3.5,F,15.7),(e*3.5,0,15.7),(e*3.5,0,15.8),(e*3.5,F,15.8)]
                f=[(e*1.35,F,14.55),(e*1.35,0,14.55),(e*1.35,0,15.75),(e*1.35,F,15.75)];b.face(f if e<0 else f[::-1],BR)
            for x0,x1,z0,z1 in((-HB,HB,ZT-.1,15.15),(1.35,3.5,15.1,15.75),(-3.5,-1.35,15.1,15.75)):b.face([(x1,.2,z0),(x0,.2,z0),(x0,.2,z1),(x1,.2,z1)],BR)
            b.box(-1.35,1.35,F,.2,14.4,14.55,CC,'b');b.box(-1.35,1.35,-.35,.15,15.05,15.45,CC,'we')
            if arc:
                k=12 if lv>0 else 5;seg=lambda w,zs,h:[(w*(2*i/k-1),zs-((w*w+h*h)/(2*h)-h)+math.sqrt(max(0,((w*w+h*h)/(2*h))**2-(w*(2*i/k-1))**2))) for i in range(k+1)]
                O=[(-1.95,16.32)]+seg(1.95,16.40,.95)+[(1.95,16.32)];I=[(-1.35,15.7)]+seg(1.35,16.05,.66)+[(1.35,15.7)]
            else:O=[(-1.95,16.32),(-1.95,16.55),(-1.5,16.55),(0,17.45),(1.5,16.55),(1.95,16.55),(1.95,16.32)];I=[(-1.35,15.7),(-1.35,16.0),(-1.05,16.1),(0,16.8),(1.05,16.1),(1.35,16.0),(1.35,15.7)]
            y0,y1=F-.07,.25
            for (a,c,d,e_) in zip(O,O[1:],I[1:],I):
                b.face([(e_[0],y0,e_[1]),(d[0],y0,d[1]),(c[0],y0,c[1]),(a[0],y0,a[1])],CC);b.face([(a[0],y1,a[1]),(c[0],y1,c[1]),(d[0],y1,d[1]),(e_[0],y1,e_[1])],CC);b.face([(a[0],y0,a[1]),(c[0],y0,c[1]),(c[0],y1,c[1]),(a[0],y1,a[1])],CC);b.face([(e_[0],y1,e_[1]),(d[0],y1,d[1]),(d[0],y0,d[1]),(e_[0],y0,e_[1])],CC)
            for e in(-1,1):f=[(e*1.95,y0,16.3),(e*1.95,y0,16.33)]
            # lintel, plaque, recess with two white columns and the canted glass bay
            b.box(-3.55,3.55,F-.14,.15,13.0,13.58,CC,'');b.box(-1.15,1.15,F-.85,F+.1,13.62,14.72,'sw_white','n');text(b,nm,0,F-.85,13.86,.72,'sw_ink',LB,.04,1.45)
            b.box(-3.4,3.4,F,.15,5.75,5.9,CC,'b');Q(b,-3.4,3.4,5.9,13.0,'sw_fr',.14)
            for e in(-1,1):
                b.cyl(.37,5.9,13.0,'white',e*2.95,F+.42,20 if lv>1 else 12 if lv>0 else 6,False)
                if lv>0:[b.lathe([(.374,z-.01),(.374,z+.01)],'sw_concj',16,e*2.95,F+.42) for z in(7.3,8.7,10.1,11.5)]
            G=[(-2.45,.13),(-1.62,F+.25),(1.62,F+.25),(2.45,.13)]
            for i,nx in((0,1),(1,3),(2,1)):
                a,c=G[i],G[i+1];l=math.dist(a,c)
                with edge(b,a,c):
                    Q(b,0,l,5.95,13.0,'sw_gl1');Q(b,.05,l-.05,8.75,10.35,'sw_teal',-.004);Q(b,.05,l-.05,10.4,12.9,'sw_gl2',-.003)
                    if nm=='數學':Q(b,.05,l-.05,6.5,8.7,'sw_curtr',-.004)
                    if lv>=0:
                        X=[0,l*.24,l*.76,l] if nx==3 else [0,l]
                        for x in X:b.box(x-.06,x+.06,-.07,0,5.95,13.0,'sw_fr','nbt')
                        for z in(6.02,8.1,8.72,10.38,12.3,12.94):b.box(0,l,-.055,0,z-.05,z+.05,'sw_fr','nwe')
                        if nx==3 and lv>0:
                            for z0,z1 in((6.05,8.05),(10.42,12.25)):b.box(l/2-.035,l/2+.035,-.05,0,z0,z1,'sw_fr','nbt')
                            for z in(6.5,6.75):b.tube((.05,-.1,z),(l-.05,-.1,z),.018,'steel',5)
            b.box(-1.95,1.95,F-.55,F+.3,4.95,5.92,CC,'');
            if lv>0:
                for e in(-1,1):b.tube((e*4.35,F-.15,6.1),(e*4.35,F-.15,6.45),.07,'bronze',6)
            # porch over the arcade line, all creeper; granite steps
            D=-5.35;PW=6.1;ZF=.75;archw_=[(-2.95,2.95,0,2.9,.75)]
            b.push(Matrix.Translation((0,D,0)));archw(b,-PW,PW,0,4.95,BR,archw_,.6,True)
            for e in(-1,1):
                x0,x1=sorted((e*4.5,e*PW));b.box(x0,x1,-.12,1.35,4.95 if lv<0 else 3.9,5.75,BR,'b');b.box(x0-.06,x1+.06,-.18,1.41,5.75,5.9,CC,'');b.box(*sorted((e*2.95,e*3.75)),-.06,.66,0,1.6,'sw_gran','b')
                f=[(e*PW,0,0),(e*PW,1.4,0),(e*PW,1.4,4.95),(e*PW,0,4.95)];b.face(f if e>0 else f[::-1],BR)
            b.pop();b.box(-PW,PW,D-.06,D+.66,4.95,5.1,CC,'b');b.face([(-PW,D+.6,4.97),(PW,D+.6,4.97),(PW,0,4.97),(-PW,0,4.97)],'sw_roof');b.face([(-PW,0,4.3),(PW,0,4.3),(PW,D+.6,4.3),(-PW,D+.6,4.3)],'sw_concw')
            for e in(-1,1):f=[(e*PW,D+1.4,AR),(e*PW,0,AR),(e*PW,0,4.97),(e*PW,D+1.4,4.97)];b.face(f if e>0 else f[::-1],BR);f=[(e*PW,D+.6,0),(e*PW,0,0),(e*PW,0,4.3),(e*PW,D+.6,4.3)];b.face(f[::-1] if e>0 else f,BR);xw=e*(PW+.03);f=[(xw,-3.58,0),(xw,0,0),(xw,0,AR),(xw,-3.58,AR)];b.face(f if e>0 else f[::-1],BR)
            b.box(-PW+.02,PW-.02,D+.62,0,0,ZF,'sw_gran','b');steps(b,-3.6,3.6,D+.62,ZF,'sw_gran',.36,.0);Q(b,-1.9,1.9,ZF,3.3,'glass',.12);leafdoor(b,-1.9,1.9,ZF,3.3,.1,'sw_fr',4) if lv>=0 else None
            if lv>0:board(b,-3.0 if arc else 2.6,1.7,.42,2.1,'物理系' if arc else '数学科学系','sw_white','sw_ink',.06,.3)
            if lv>=0:
                for e in(-1,1):b.box(e*4.9-.75,e*4.9+.75,D-1.3,D-.55,.35,1.0,'sw_concw','');b.box(e*4.9-.55,e*4.9+.55,D-1.15,D-.7,0,.35,BR,'bt')
            ivy(b,-PW-.05,PW+.05,.1,6.05,rng,[(-2.6,2.6,0,3.1)],.97,None,lambda x:6.05 if abs(x)>4.4 else 5.25,thick=.34,y=D-.02,leaves=1.0)
            for e in(-1,1):
                for i in range(4 if lv>0 else 0): # hanging sprays in the opening
                    x=e*rng.uniform(.2,2.4);ivy(b,x-.16,x+.16,rng.uniform(1.9,2.6),3.6,rng,(),1.2,thick=.1,y=D+.25,leaves=2)
            for e in(-1,1):arcade_x=sorted((e*PW,e*7.62))
            b.push(Matrix.Translation((0,-4,0)))
            for e in(-1,1):x0,x1=sorted((e*PW,e*7.61));wl(b,x0,x1,0,AR,BR);b.box(x0,x1,-.1,.52,AR,AR+.16,CC,'b');b.face([(x1,.42,0),(x0,.42,0),(x0,.42,AR),(x1,.42,AR)],BR);ivy(b,x0,x1,.2,AR+.3,rng,(),.95,y=-.02,thick=.28)
            b.pop()
            for e in(-1,1):f=[(e*PW,0,zr),(e*PW,-4,zr),(e*7.61,-4,zr),(e*M,0,zr)];b.face(f if e>0 else f[::-1],'sw_roof');f=[(x,y,AR-.12) for x,y,_ in f];b.face(f[::-1] if e>0 else f,'sw_concw')
            if arc:ivy(b,-HB,HB,AR,15.2,rng,[(-3.5,3.5,5.0,13.6),(-1.4,1.4,13.4,14.9)],.80,y=F,leaves=.8);ivy(b,HB,M,AR,ZP,rng,[(7.2-.7,7.2+.7,z-.05,z+WH) for z in SL],.6,leaves=.7)
            b.pop()
    # ---- outer walls (south front inferred), ends, parapet
    ow=lambda L:[(L*(i+.5)/n-.85,L*(i+.5)/n+.85,z,z+WH,W) for n in [max(1,int(L/3.25))] for i in range(n) for z in(.95,)+SL]
    for i in(0,2,3,5-1,11,10):
        p,r=q[i],q[(i+1)%12];L=math.dist(p,r)
        with edge(b,p,r):
            if i==4 or i==10:wl(b,0,L,0,ZP,BR,[(L/2-.6,L/2+.6,8.0,10.1,WN)] if i==10 else [],lv,rng)
            else:wl(b,0,L,0,ZP,BR,ow(L),lv,rng)
            if i==4:ivy(b,0,L,.2,ZT-.3,rng,(),.95,leaves=.8)
            if i==10:[(b.box(x-.45,x+.45,-.5,-.02,12.0,13.6,'acbox',''),[b.fill([(x+.3*math.cos(t*math.pi/5),-.505,z+.3*math.sin(t*math.pi/5)) for t in range(10)],'grille') for z in(12.42,13.18)]) for x in(4.6,6.0)] if lv>=0 else None
    with b.at(AX,-9.6,0,0):pass
    cap(b,q,ZP,ZT,CC,.06,.32,ZP);flat(b,q,14.25,'sw_roof')
    # ivy hanging over the northern half of the east wing
    with edge(b,(49,42),(49,12.1)):ivy(b,0,7.5,AR,ZT+.1,rng,[(a-.1,c+.1,z,z+WH) for z in SL for a,c in((29.9-26.17-.9,29.9-26.17+.9),(29.9-23.33-.9,29.9-23.33+.9))],.78,lambda x:4+x*.6,leaves=.8);ivy(b,7,16,ZP-1.2,ZT+.05,rng,(),.55,leaves=.7)
    # ---- green metal roof, dormers
    zb=14.4;d_=lambda a,d:((a-d)/2,(a+d)/2);C1=[d_(-37.5,41),d_(-37.5,20.6),d_(-21.4,20.6),d_(-21.4,41)];C2=[(2*AX-x,y) for x,y in C1][::-1]
    roof(b,[Pitch(R(-41.1,-33.0,5,40.4),zb,.67),Pitch(R(2*AX+33.0,2*AX+41.1,5,40.9),zb,.67),Pitch(R(-28,2*AX+28,-8.5,-2.0),zb,.83),Pitch(C1,zb,.67),Pitch(C2,zb,.67)],GR,.10,'sw_green')
    for o in(R(-41.1,-33.0,5,40.4),R(2*AX+33.0,2*AX+41.1,5,40.9),R(-28,2*AX+28,-8.5,-2.0),C1,C2):b.sweep(o,[(0,14.2),(0,zb)],'sw_greend',True)
    def dorm(x,y,rot,hw,sl):
        zR=zb+hw*sl
        with b.at(x,y,0,rot):
            f=-(hw-.75);zf=zb+.75*sl;w=1.8;zt0,zt1=zR-.08,zR-.32
            b.face([(-w,f,zf-.1),(w,f,zf-.1),(w,f,zt1),(-w,f,zt1)],'sw_green')
            for e in(-1,1):v=[(e*w,f,zf-.1),(e*w,0,zR-.1),(e*w,f,zt1)];b.face(v if e>0 else v[::-1],'sw_green')
            b.box(-w-.08,w+.08,f-.12,f,zt1-.02,zt1+.08,'sw_greend','n');b.face([(-w-.08,f-.12,zt1+.08),(w+.08,f-.12,zt1+.08),(w+.08,-.05,zt0+.1),(-w-.08,-.05,zt0+.1)],'sw_seam')
            for e in(-1,1):v=[(e*(w+.08),f-.12,zt1-.02),(e*(w+.08),-.05,zt0),(e*(w+.08),-.05,zt0+.1),(e*(w+.08),f-.12,zt1+.08)];b.face(v if e>0 else v[::-1],'sw_greend')
            Q(b,-1.3,1.3,zf+.22,zt1-.28,'sw_void' if lv<1 else 'sw_gl1',-.0+f-.01)
            if lv>0:
                for x_ in(-.43,.43):b.box(x_-.03,x_+.03,f-.05,f,zf+.22,zt1-.28,'sw_fr','nbt')
                b.box(-1.36,1.36,f-.07,f,zt1-.30,zt1-.22,'sw_greend','n')
    for e in(-1,1):
        for c in(12,18,24):
            for r in(0,180):dorm(AX+e*c,-5.25,r,3.25,.83)
        for y in(17.5,24,30.5):
            for r in(90,-90):dorm(AX+e*45.65,y,r,4.05,.67)
    # ---- annexes: west (ivy, glass roof), east round a light court, L-wing to the south-east
    WA=sty(cv=2,rh=(.7,),rm='sw_fr',rev=.16,half=.4)
    zt=block(s,R(-64,-42.25,7.9,41.8),[3.7,3.5],BR,WA,1.7,1.9,1.0,3.3,pz=.9,blank=(1,))
    for p,r,d in(((-42.25,41.8),(-64,41.8),.93),((-64,41.8),(-64,7.9),.85),((-64,7.9),(-42.25,7.9),.6)):
        with edge(b,p,r):L=math.dist(p,r);ivy(b,0,L,.1,8.0,rng,[(x-.95,x+.95,z,z+1.9) for n in [int((L-1.4)/3.3+.35)] for i in range(n) for x in [.7+(L-1.4)*(i+.5)/n] for z in(1.0,4.7)],d,leaves=.5)
    x0,x1,y0,y1=-57.5,-42.6,14.6,31;b.box(x0,x1,y0,y1,zt,zt+.75,'sw_conc','bt');top(b,x0,x1,y0,y1,zt+.75,'sw_glroof')
    if lv>=0:
        for i in range(8):x=x0+(x1-x0)*i/7;b.box(x-.05,x+.05,y0,y1,zt+.75,zt+.82,'frame_al','b')
        for i in range(8):y=y0+(y1-y0)*i/7;b.box(x0,x1,y-.05,y+.05,zt+.75,zt+.80,'frame_al','b')
        cond(b,-61,17,zt,1);cond(b,-61,20,zt,1);cond(b,-56,10.5,zt,4,1.6);cond(b,-45.5,34,zt,2,1.4);b.box(-61.8,-59,23,28,zt,zt+1.1,'steel','b')
    EA=[(56,-5.2),(82.4,-5.2),(82.2,41.7),(56,41.7)];zt=block(s,EA,[3.5,3.3,3.2],BR,WA,1.7,1.8,1.0,3.3,pz=1.0,holes=[R(59.6,72.3,14.3,31.8)],blank=(3,))
    with edge(b,EA[2],EA[3]):ivy(b,0,26.2,.1,11.2,rng,(),.93,leaves=.5)
    if lv>=0:cond(b,64,36,zt,2,1.6);cond(b,76,20,zt,1);cond(b,77,33,zt,2,1.5);cond(b,63,5,zt,1);b.box(74.6,76.5,36,38,zt,zt+1.6,'conc','b')
    LW=[(47.8,-3),(48.3,-45.1),(84.2,-45.1),(84.1,-30.2),(57.9,-30.4),(57.6,-3)];zt=block(s,LW,[3.8,3.6],BR,WA,1.7,1.9,1.0,3.3,pz=1.0,blank=(5,))
    if lv>=0:cond(b,56,-26,zt,1);cond(b,68,-37,zt,4,1.8);cond(b,61,-41,zt,3,1.4);cond(b,76,-36,zt,2,1.6);b.box(50,52.5,-39,-36,zt,zt+2.2,'conc','b')
    # ---- octagonal lecture hall south-west with a short link
    cx,cy=-49.9,-18.3;O=[(cx+8.62*math.cos(math.radians(22.5+45*i)),cy+8.62*math.sin(math.radians(22.5+45*i))) for i in range(8)];I=[(cx+(x-cx)*.56,cy+(y-cy)*.56) for x,y in O];E=[(cx+(x-cx)*1.03,cy+(y-cy)*1.03) for x,y in O]
    for i,(p,r,L) in enumerate(edges(O)):
        with edge(b,p,r):wl(b,0,L,0,5.4,BR,[(L/2-1.5,L/2+1.5,1.2,3.8,W3)] if i%2 else [],lv,rng)
    b.sweep(O,[(0,5.4),(.22,5.4),(.22,6.3),(0,6.3)],CC,True)
    for i in range(8):
        j=(i+1)%8;b.face([(*E[i],6.3),(*E[j],6.3),(*I[j],8.7),(*I[i],8.7)],GR);ridge(b,(*E[i],6.32),(*I[i],8.72),.12,'sw_green')
    b.sweep(I,[(-.0,8.6),(.12,8.7),(.12,8.95),(-.25,8.95),(-.25,8.8)],'sw_greend',True);flat(b,I,8.82,GR);flat(b,E[::1],6.3,CC)
    with b.at(-38.7,-7.0,0,-46):b.box(-1.7,1.7,-7.2,1.5,0,3.7,BR,'bt');b.box(-1.8,1.8,-7.3,1.6,3.7,4.1,CC,'');[Q(b,-1.3,1.3,.5,3.0,'glass',-7.21)]
    # ---- single-storey porticoes either side of the southern axis: brick arches, stone balustrade (inferred from the satellite)
    for x0,x1 in((-25.4,-4.5),(2*AX+4.5,2*AX+25.4)):
        with b.at(x0,-12.9,0,0):
            L=x1-x0;n=4;k=L/n;archw(b,0,L,0,4.1,BR,[(k*i+.6,k*(i+1)-.6,0,2.4,.9) for i in range(n)],.42,True,n=10);b.box(-.1,L+.1,-.12,3.3,4.1,4.4,'sw_gran','n')
            if lv>=0:
                for i in range(n+1):x=min(max(k*i,.25),L-.25);b.box(x-.25,x+.25,-.05,.4,4.4,5.4,'sw_gran','b');b.box(k*i-.55 if 0<i else 0,k*i+.55 if i<n else L,-.08,.45,0,.9,'sw_gran','b')
                b.box(0,L,.05,.32,5.15,5.35,'sw_gran','');b.box(0,L,.05,.32,4.4,4.55,'sw_gran','b')
                if lv>0:
                    for i in range(int(L/.3)):x=.15+.3*i;b.lathe([(.06,4.55),(.10,4.75),(.05,5.0),(.07,5.15)],'sw_gran',6,x,.18)
            else:b.box(0,L,.05,.32,4.4,5.35,'sw_gran','b')
            for x in(0,L):f=[(x,0,0),(x,3.3,0),(x,3.3,4.1),(x,0,4.1)];b.face(f if x else f[::-1],BR);x=.3 if x==0 else L-.3;f=[(x,.42,0),(x,3.3,0),(x,3.3,3.9),(x,.42,3.9)];b.face(f[::-1] if x>1 else f,BR)
            b.face([(0,3.3,3.9),(L,3.3,3.9),(L,.42,3.9),(0,.42,3.9)],'sw_concw')
    # ---- open pavilions at the north ends of the arcades
    for x,y in((-30.9,57.5),(48.1,59.5)):
        with b.at(x,y,0,0):
            h=3.5
            for a in range(4):
                b.push(Matrix.Rotation(math.pi/2*a,4,'Z')@Matrix.Translation((0,-h,0)));archw(b,-h,h,0,5.6,BR,[(-2.3,2.3,0,3.1,1.35)],.75,True,n=10);[b.box(e*2.9-.62,e*2.9+.62,-.07,0,0,1.0,'sw_gran','nb') for e in(-1,1)]
                if lv>0:Q(b,-3.0,3.0,4.95,5.1,'sw_brickd',-.01)
                b.pop()
            O=R(-h,h,-h,h);b.sweep(O,[(0,5.6),(.12,5.6),(.12,6.6),(-.8,6.6),(-.8,5.6),(0,5.6)],CC,True)
            for i in range(4):
                a=[(-2.7,-2.7),(2.7,-2.7),(2.7,2.7),(-2.7,2.7)];p,r=a[i],a[(i+1)%4];b.face([(*p,6.3),(*r,6.3),(0,0,8.0)],'sw_glroof');b.face([(*r,6.26),(*p,6.26),(0,0,7.96)],'sw_glroof');b.tube((*p,6.33),(0,0,8.05),.05,'sw_fr',5 if lv>0 else 3)
# sunken amphitheatre: needs a hole in the ground (AMPHI in world metres), all of it lies below z=0 except the stage walls
def _amp(k):
    """outline of tier k (0 = rim, 6 = lawn) in the frame of 理科楼, from the NW end round the south to the NE end"""
    t=(0,3.4,5.0,6.6,8.2,9.8,11.4)[k];w=26-t;y=12+t;c=9.5-t*.45;return [(8.6-w,46.5),(8.6-w,y+c),(8.6-w+c,y),(8.6+w-c,y),(8.6+w,y+c),(8.6+w,46.5)]
AMPHI=[world(20710857,*p) for p in _amp(0)+[(34.6,55.6),(-17.4,55.6)]]
def amphi():
    i=20710857;cx,cy,A,_=frame(i);b=B('b_likelou_amphitheatre');lv=LV;ZL=-2.0;GS='g_lawn_dark';T=[_amp(k) for k in range(7)];Z=[0,-.25,-.6,-.95,-1.3,-1.65,ZL]
    for k in range(6):
        a,c=T[k],T[k+1]
        for j in range(5):
            f=[a[j],a[j+1],c[j+1],c[j]] # tread between two outlines; the upper lawn slopes a little
            zo,zi=(-.06,Z[1]+.08) if k==0 else (Z[k+1]+.05,Z[k+1]+.08);b.face([(*f[0],zo),(*f[1],zo),(*f[2],zi),(*f[3],zi)],GS)
            p,r=c[j+1],c[j]
            if k<5: # granite riser with a pale coping along the inner edge of the tread
                L=math.dist(p,r)
                with edge(b,p,r):b.box(0,L,.03,.34,Z[k+2],Z[k+1]-.02,'sw_riser','nbwet');b.box(0,L,0,.34,Z[k+1]-.02,Z[k+1]+.05,'sw_gran','nwe')        # dark stone wall, pale coping, grass behind it (清華大學理科樓.jpg)
        for j in(1,2,3,4): # stair flights on the corners
            if k<5:
                for h in range(2):
                    t0,t1=h/2,(h+1)/2;g=lambda t:(T[k+1][j][0]+(T[k+2][j][0]-T[k+1][j][0])*t,T[k+1][j][1]+(T[k+2][j][1]-T[k+1][j][1])*t);u,v=g(t0),g(t1);dx,dy=v[0]-u[0],v[1]-u[1];l=math.hypot(dx,dy);z1=Z[k+1]-(Z[k+1]-Z[k+2])*h/2+.07
                    with b.at(u[0],u[1],0,math.degrees(math.atan2(dy,dx))):b.box(0,l+.05,-.9,.9,ZL-.05,z1,'sw_gran','b')
    b.fill([(*p,ZL) for p in T[6]],GS)
    # low granite planter with a clipped hedge on it round the rim, open at the four stairs (清華大學蒙民偉理科館.jpg, 清華大學理科樓.jpg)
    for j in range(5):
        p,r=T[0][j],T[0][j+1];L=math.dist(p,r)
        with edge(b,p,r):
            x0,x1=(1.3 if j else 0),L-(1.3 if j<4 else 0);b.box(x0,x1,.15,1.35,-.3,.40,'sw_gran','b');b.face([(x0+.12,.27,.36),(x1-.12,.27,.36),(x1-.12,1.23,.36),(x0+.12,1.23,.36)],'g_soil') if False else None
    # stage, its cut corners and the brick walls with granite coping behind it
    S_=[(-3.4,46.5),(1.6,42.8),(15.6,42.8),(20.6,46.5),(20.6,53),(-3.4,53)];b.prism(S_,ZL-.1,ZL+.16,'sw_gran',True,False,'sw_pave')
    for x0,x1 in((-17.4,-3.4),(20.6,34.6)):b.face([(x0,46.5,ZL),(x1,46.5,ZL),(x1,46.9,ZL),(x0,46.9,ZL)],GS)
    for x0,x1,y0,y1,z in((-5.6,22.8,53,53.7,.75),(-4.1,-3.4,46.5,53,.75),(20.6,21.3,46.5,53,.75),(-17.4,-4.1,46.9,47.6,.55),(21.3,34.6,46.9,47.6,.55)):b.box(x0,x1,y0,y1,ZL-.1,z,'sw_brick','bt');b.box(x0-.08,x1+.08,y0-.08,y1+.08,z,z+.16,'sw_gran','')
    return b.build((cx,cy,0),A)
def amphi_up():
    o=amphi();o.location.z=2.06;return [o]
# ------------------------------------------------------------------ 天文台: tapering octagon of 1931, one storey and the dome added after 1997, on a grown-over mound
def octo(cx,cy,ap,a0=0):
    r=ap/math.cos(math.pi/8);return [(cx+r*math.cos(math.radians(a0-22.5+45*i)),cy+r*math.sin(math.radians(a0-22.5+45*i))) for i in range(8)]   # edge i faces a0+45*i
def observatory(s):
    b,lv,rng=s.b,s.lv,s.rng;W='sw_tower';TZ=3.9;ZL=TZ+4.4;N=48 if lv>1 else 32 if lv>0 else 16 if lv==0 else 10
    b.push(Matrix.Rotation(math.radians(3.5-s.A),4,'Z'))
    SW=sty(cv=2,rh=(.74,),fr='sw_fr',rev=.12,half=.5,g=(('sw_gl1',3),('glass',2)));SL=sty(cv=2,rh=(.7,),fr='sw_fr',rev=.3,half=.3,g=(('glass',1),))
    # lower storey and its ledge
    O=octo(0,0,4.62)
    for i,(p,r,L) in enumerate(edges(O)):
        with edge(b,p,r):
            wl(b,0,L,TZ,ZL,W,[(L/2-.72,L/2+.72,TZ+.75,TZ+3.55,SL)],lv,rng)
            if lv>0:[jl(b,0,L,z,[(L/2-.72,L/2+.72,TZ+.75,TZ+3.55)]) for z in(TZ+.6,TZ+1.2,TZ+1.8,TZ+2.4,TZ+3.0,TZ+3.6)]
    b.sweep(O,[(0,ZL-.42),(.10,ZL-.38),(.16,ZL-.12),(.30,ZL-.08),(.30,ZL+.04),(-.05,ZL+.16),(-.32,ZL+.18)],W,True);b.sweep(O,[(.22,TZ),(.22,TZ+.45),(0,TZ+.55)],W,True)
    # shaft: every face = two corner pilasters and a sunk middle strip; windows and balconies on alternate faces
    O=octo(0,0,4.30);H=17.2-4.4+.0;ZC=ZL+12.75;ZP=ZL+14.6;ZM=ZL+14.05
    for i,(p,r,L) in enumerate(edges(O)):
        wf=i%2==0;c=L/2;hw=.72
        with edge(b,p,r):
            if lv<0:
                Q(b,0,L,ZL,ZP,W)
                if wf:[Q(b,c-.5,c+.5,ZL+z0,ZL+z1,'sw_gl1',-.03) for z0,z1 in((1.9,4.15),(6.5,8.75),(10.05,12.2))]
                continue
            for x0,x1 in((0,c-hw),(c+hw,L)):Q(b,x0,x1,ZL,ZC,W)
            for x,e in((c-hw,0),(c+hw,1)):f=[(x,0,ZL),(x,.15,ZL),(x,.15,ZC),(x,0,ZC)];b.face(f if e==0 else f[::-1],W)
            b.push(Matrix.Translation((0,.15,0)));ops=[(c-.52,c+.52,ZL+z0,ZL+z1,SW) for z0,z1 in((1.9,4.15),(6.5,8.75),(10.05,12.2))] if wf else [];wl(b,c-hw,c+hw,ZL,ZC,W,ops,lv,rng);b.pop()
            if wf:
                for z in(1.9,6.5): # dentil sill and sunk panel under each window
                    b.box(c-.62,c+.62,.05,.15,ZL+z-.12,ZL+z,W,'n')
                    if lv>0:
                        for k in range(8):x=c-.56+1.12*(k+.5)/8;b.box(x-.035,x+.035,.07,.15,ZL+z-.25,ZL+z-.12,'sw_towerd','nt')
                        for x0,x1,z0,z1 in((c-.5,c+.5,ZL+z-1.7,ZL+z-1.65),(c-.5,c+.5,ZL+z-.45,ZL+z-.4),(c-.5,c-.45,ZL+z-1.65,ZL+z-.45),(c+.45,c+.5,ZL+z-1.65,ZL+z-.45)):b.box(x0,x1,.12,.15,z0,z1,'sw_towerd','n')
                # half-round balcony on a corbel, iron rail
                zb=ZL+9.95;k=10 if lv>0 else 6;A=[math.pi+math.pi*j/k for j in range(k+1)];b.push(Matrix.Translation((c,.15,0)))
                for r0,r1,z0,z1 in((1.02,1.02,zb-.14,zb),(.62,.98,zb-.42,zb-.14),(.22,.62,zb-.72,zb-.42),(.16,.22,zb-1.0,zb-.72)):
                    for u,v in zip(A,A[1:]):b.face([(r0*math.cos(u),r0*math.sin(u),z0),(r0*math.cos(v),r0*math.sin(v),z0),(r1*math.cos(v),r1*math.sin(v),z1),(r1*math.cos(u),r1*math.sin(u),z1)],W if r0>1 else 'sw_towerd',None,r0<1)
                b.fill([(1.02*math.cos(u),1.02*math.sin(u),zb) for u in A],W)
                if lv>0:rail(b,[(.95*math.cos(u),.95*math.sin(u),zb) for u in A],.95,'sw_rail',.6,.016,.16)
                b.pop()
            elif lv>0:
                for x0,x1,z0,z1 in((c-.6,c+.6,ZL+12.1,ZL+12.16),(c-.6,c-.55,ZL+.9,ZL+12.1),(c+.55,c+.6,ZL+.9,ZL+12.1)):b.box(x0,x1,.12,.15,z0,z1,'sw_towerd','n')
            if lv>0:
                for k in range(1,17):z=ZL+.75*k;Q(b,.0,c-hw,z-.008,z+.008,'sw_towerd',-.004);Q(b,c+hw,L,z-.008,z+.008,'sw_towerd',-.004)
            # stepped top: fascia, pilaster heads with chamfer, lower parapet between them with a sunk panel
            b.box(c-hw,c+hw,.04,.15,ZC,ZC+.38,W,'nwe');Q(b,c-hw,c+hw,ZC+.38,ZM,W,.15);b.face([(c-hw,.15,ZM),(c+hw,.15,ZM),(c+hw,.55,ZM),(c-hw,.55,ZM)],W);b.face([(c+hw,.55,ZC),(c-hw,.55,ZC),(c-hw,.55,ZM),(c+hw,.55,ZM)],W)
            if lv>0:b.box(c-.5,c+.5,.12,.15,ZC+.62,ZC+.68,'sw_towerd','n');b.box(c-.5,c+.5,.12,.15,ZM-.32,ZM-.26,'sw_towerd','n')
            for x0,x1 in((0,c-hw),(c+hw,L)):
                Q(b,x0,x1,ZC,ZP-.22,W);b.box(x0,x1,-.10,0,ZC+.02,ZC+.36,W,'nwe');b.face([(x0,0,ZP-.22),(x1,0,ZP-.22),(x1,.18,ZP),(x0,.18,ZP)],W);b.face([(x0,.18,ZP),(x1,.18,ZP),(x1,.6,ZP),(x0,.6,ZP)],W);b.face([(x1,.6,ZC),(x0,.6,ZC),(x0,.6,ZP),(x1,.6,ZP)],W)
            for x,e in((c-hw,1),(c+hw,0)):f=[(x,0,ZC),(x,.6,ZC),(x,.6,ZP),(x,.18,ZP),(x,0,ZP-.22)];b.face(f if e else f[::-1],W)
            if i==1 and lv>=0:b.box(c-hw-.22,c-hw-.08,-.18,-.04,TZ,ZC+.5,'sw_fr','b')
    b.fill([(*p,ZC+.2) for p in octo(0,0,3.8)],'sw_conc')
    # added storey, gallery, dome
    zd=ZL+16.7;b.lathe([(3.28,ZC+.2),(3.28,zd-.75)],W,N,smooth=True);b.lathe([(3.32,ZL+15.6),(3.34,ZL+15.64),(3.34,ZL+15.7),(3.28,ZL+15.72)],W,N)
    for i in range(0,8,2):
        with b.at(0,0,0,90+45*i):
            y=-3.31;x0,x1=.62-.0,1.62;b.push(Matrix.Rotation(math.radians(0),4,'Z'));Q(b,-.5,.5,ZL+14.25,ZL+15.5,'sw_gl2',y-.03);[b.box(u,u+.06,y-.07,y+.05,ZL+14.2,ZL+15.55,'alu_white','n') for u in(-.55,-.03,.49) if lv>=0];[b.box(-.55,.55,y-.07,y+.05,z,z+.06,'alu_white','n') for z in(ZL+14.2,ZL+15.5) if lv>=0];b.pop()
    b.lathe([(3.28,zd-.78),(3.5,zd-.70),(3.95,zd-.45),(4.22,zd-.18),(4.22,zd),(0,zd)],W,N,smooth=True)
    if lv>=0:
        R0=4.08;n=72 if lv>1 else 40 if lv>0 else 12;P=[(R0*math.cos(2*math.pi*j/n),R0*math.sin(2*math.pi*j/n)) for j in range(n)]
        for j in range(n):
            p,q=P[j],P[(j+1)%n]
            for h,r in((.95,.028),(.82,.014),(.12,.014)):b.tube((*p,zd+h),(*q,zd+h),r,'sw_rail',5 if lv>1 else 3)
            if lv>0:b.tube((*p,zd),(*p,zd+.95),.02 if j%6==0 else .010,'sw_rail',4 if lv>1 else 3)
    RD=3.5;zc=zd+1.5;K=10 if lv>0 else 6 if lv==0 else 4;a0=-math.asin(1.5/RD);D=[(RD*math.cos(a0+(math.pi/2-a0)*j/K),zc+RD*math.sin(a0+(math.pi/2-a0)*j/K)) for j in range(K+1)];D[-1]=(0,zc+RD);b.lathe(D,'sw_dome',40 if lv>=0 else 12)
    if lv>=0:
        for i in range(40):
            t=2*math.pi*i/40;ca,sa=math.cos(t),math.sin(t);w=.022
            for (r0,z0),(r1,z1) in zip(D[:-2],D[1:-1]):
                k=1.007;g=lambda r,z,e:((r*k)*ca-e*w*sa,(r*k)*sa+e*w*ca,zc+(z-zc)*k);b.face([g(r0,z0,-1),g(r0,z0,1),g(r1,z1,1),g(r1,z1,-1)],'sw_domed')
        b.lathe([(3.2,zd),(3.26,zd+.12),(3.26,zd+.3),(3.16,zd+.34)],'sw_domed',40)
    # slit shutter: broad band from the rail over the zenith, open side towards the south
    k=16 if lv>0 else 8;w=.95;R1=RD+.30;A=[math.radians(9+97*j/k) for j in range(k+1)];b.push(Matrix.Rotation(math.radians(-76),4,'Z'))
    for u,v in zip(A,A[1:]):
        P=lambda r,t,y:(r*math.cos(t),y,zc+r*math.sin(t));b.face([P(R1,u,-w),P(R1,u,w),P(R1,v,w),P(R1,v,-w)],'sw_dome',None,True)
        for e in(-1,1):f=[P(RD-.05,u,e*w),P(R1,u,e*w),P(R1,v,e*w),P(RD-.05,v,e*w)];b.face(f[::-1] if e>0 else f,'sw_domed')
    for t,sg in((A[0],1),(A[-1],-1)):f=[(RD*.98*math.cos(t),-w,zc+RD*.98*math.sin(t)),(RD*.98*math.cos(t),w,zc+RD*.98*math.sin(t)),(R1*math.cos(t),w,zc+R1*math.sin(t)),(R1*math.cos(t),-w,zc+R1*math.sin(t))];b.face(f if sg<0 else f[::-1],'sw_domed')
    b.pop()
    # terrace on a stone-faced basement with the arched door to the south, grass mound round the other three sides
    X,Y0,Y1=6.3,-8.2,6.6;G='sw_basalt';b.fill([(-X,Y0+.35,TZ),(X,Y0+.35,TZ),(X,Y1-3,TZ),(X-3,Y1,TZ),(-X+3,Y1,TZ),(-X,Y1-3,TZ)],'granite');bt=.35
    with b.at(0,Y0,0,0):
        do=arch(-.95,.95,0,1.35,14 if lv>0 else 6)
        f=lambda x,z:(x,bt*z/TZ,z);P=[(-X,0),(-.95,0)]+do[2:][::-1]+[(.95,0),(X,0),(X,TZ+.12),(-X,TZ+.12)];b.fill([f(x,z) for x,z in P],G)
        for p,r in zip(do[1:],do[2:]+do[:1]):
            if math.dist(p,r)>1e-5:b.face([f(*p),f(*r),(r[0],.75,r[1]),(p[0],.75,p[1])],G)
        b.fill([(x,.74,z) for x,z in do],'sw_void');b.box(-X,X,bt-.02,bt+.55,TZ-.25,TZ+.12,G,'bs')
        if lv>=0:
            leafdoor(b,-.9,.9,.02,1.5,.70,'wood_dark',2,.3);L=lambda x0,z0,x1,z1,w=.014:b.face([(x0-(w if abs(x1-x0)<abs(z1-z0) else 0),bt*z0/TZ-.006,z0-(w if abs(x1-x0)>=abs(z1-z0) else 0)),(x1+(w if abs(x1-x0)<abs(z1-z0) else 0) if abs(x1-x0)>=abs(z1-z0) else x0+w,bt*(z0 if abs(x1-x0)>=abs(z1-z0) else z0)/TZ-.006,z1-w if abs(x1-x0)>=abs(z1-z0) else z0),(x1+(w if abs(x1-x0)<abs(z1-z0) else 0),bt*z1/TZ-.006,z1+(w if abs(x1-x0)>=abs(z1-z0) else 0)),(x0-(w if abs(x1-x0)<abs(z1-z0) else 0),bt*z1/TZ-.006,z1+(w if abs(x1-x0)>=abs(z1-z0) else 0))],'sw_basaltj')
            for z in(.55,1.2,1.85,2.55,3.35):
                for x0,x1 in(((-X,-1.75),(1.75,X)) if z<2.4 else ((-X,X),)):b.face([(x0,bt*z/TZ-.006,z-.014),(x1,bt*z/TZ-.006,z-.014),(x1,bt*z/TZ-.004,z+.014),(x0,bt*z/TZ-.004,z+.014)],'sw_basaltj')
            for z0,z1,xs in((2.55,3.35,(-4.4,-1.5,1.5,4.4)),(3.35,TZ,(-5.2,-2.4,0,2.4,5.2)),(1.85,2.55,(-5,-2.8,2.8,5)),(1.2,1.85,(-4.2,4.2,-2.2,2.2)),(.55,1.2,(-5,-3,3,5))):
                for x in xs:b.face([(x-.014,bt*z0/TZ-.006,z0),(x+.014,bt*z0/TZ-.006,z0),(x+.014,bt*z1/TZ-.006,z1),(x-.014,bt*z1/TZ-.006,z1)],'sw_basaltj')
            for t in range(1,8):a_=math.pi*t/8;c_,s_=math.cos(a_),math.sin(a_);b.tube((c_*.97,bt*(1.35+.97*s_)/TZ+.01,1.35+.97*s_),(c_*1.55,bt*(1.35+1.55*s_)/TZ+.01,1.35+1.55*s_),.016,'sw_basaltj',4)
            yq=bt*2.95/TZ;b.box(-1.28,1.28,yq-.05,yq+.02,2.62,2.68,G,'n');b.box(-1.28,1.28,yq-.05,yq+.04,3.24,3.30,G,'n');b.box(-1.28,-1.22,yq-.05,yq+.03,2.68,3.24,G,'n');b.box(1.22,1.28,yq-.05,yq+.03,2.68,3.24,G,'n')
            text(b,'天文台',0,yq-.0,2.73,.50,'gold',XK,.05,1.6);b.box(2.0,2.75,.10,.17,1.35,2.15,'sw_board','n')
    ME=[(X,Y0),(X,Y1),(-X,Y1),(-X,Y0)];MO=[(X+8.5,Y0-1.5),(X+10,Y1-2),(X+5,Y1+9.5),(-X-5,Y1+9.5),(-X-10,Y1-2),(-X-8.5,Y0-1.5)];E=[(X,Y0+.3),(X,Y1-3),(X-3.0,Y1),(-X+3.0,Y1),(-X,Y1-3),(-X,Y0+.3)];M_=[((a[0]*.6+c[0]*.4),(a[1]*.6+c[1]*.4)) for a,c in zip(E,MO)]
    for i in range(5):
        a,c,d,e=E[i],E[i+1],MO[i+1],MO[i];m0,m1=M_[i],M_[i+1];b.face([(*m0,TZ*.72),(*m1,TZ*.72),(*c,TZ-.02),(*a,TZ-.02)],'g_lawn_dark',None,True);b.face([(*e,-.02),(*d,-.02),(*m1,TZ*.72),(*m0,TZ*.72)],'g_lawn_dark',None,True)
    for i in(2,4):b.face([(*E[i],TZ-.02),(E[i-1 if i==2 else i][0],0,0),(0,0,0)],'sw_grass') if 0 else None
    b.face([(X,Y1-3,TZ-.02),(X,Y1,TZ-.02),(X-3,Y1,TZ-.02)],'granite') if 0 else None
    for sg in(1,-1): # retaining walls closing the mound beside the door front
        a,m,o=(sg*X,Y0+.3,TZ-.02),(sg*(X+3.4),Y0-.42,TZ*.72),(sg*(X+8.5),Y0-1.5,-.02);f=[a,(sg*X,Y0+.3,-.05),(sg*(X+3.4),Y0-.42,-.05),o,m];b.face(f if sg>0 else f[::-1],G)
    if lv>=0:rail(b,[(X-.2,Y0+.7,TZ),(X-.2,Y1-3.1,TZ)],1.0,'iron',1.5,.02,n=3);rail(b,[(-X+.2,Y0+.7,TZ),(-X+.2,Y1-3.1,TZ)],1.0,'iron',1.5,.02,n=3)
    b.pop()
def jl(b,x0,x1,z,holes=(),m='sw_towerd',y=-.005,t=.008):
    """horizontal joint broken at the openings"""
    S=[(x0,x1)]
    for a,c,e,g in holes:
        if e<z<g:S=[q for u,v in S for q in((u,min(v,a)),(max(u,c),v)) if q[1]-q[0]>.02]
    for u,v in S:Q(b,u,v,z-t,z+t,m,y)
# ------------------------------------------------------------------ 生命科学馆 (伟伦馆)
def lattice(b,x0,x1,z0,z1,nx,nz,y=0,m='sw_orange',bw=.12,dep=.22):
    """open brickwork: square holes between bars, dark behind"""
    Q(b,x0,x1,z0,z1,'sw_void',y+dep)
    if LV<0:return
    px,pz=(x1-x0-bw)/nx,(z1-z0-bw)/nz
    for i in range(nx+1):x=x0+px*i;b.box(x,x+bw,y,y+dep,z0,z1,m,'nbt' if LV>0 else 'nbtwe')
    for j in range(nz+1):z=z0+pz*j;b.box(x0,x1,y+.004,y+dep,z,z+bw,m,'nwe')
def dent(b,x0,x1,z0,z1,m='sw_orange',holes=()):
    """soldier-course band: two rows of upright brick teeth"""
    b.box(x0,x1,-.05,0,z0,z1,m,'nwe') if LV<1 else None
    if LV<1:return
    h=(z1-z0)/3;Q(b,x0,x1,z0,z1,'sw_dent',-.008)
    for k in range(4):z=z0+h*k-.03;b.box(x0,x1,-.05,0,z,z+.06,m,'nwe')
    n=int((x1-x0)/(.17 if LV>1 else .34));w=(x1-x0)/n
    for i in range(n):
        for k in range(3):Q(b,x0+w*(i+.25),x0+w*(i+.75),z0+h*k+.03,z0+h*(k+1)-.03,m,-.045)
def life(s):
    b,lv,rng=s.b,s.lv,s.rng;BR='sw_orange';CC='sw_concw';GR='sw_seamd';W=sty(cv=2,rh=(),rm='sw_fr',rev=.18,half=.4);WV=sty(cv=(),rh=(),rm='sw_fr',rev=.18,half=.2);ZF=.6
    cx,cy,ap=-16.6,.6,7.0;O=octo(cx,cy,ap);T1=12.6
    XW=cx-ap
    # ---- octagonal tower; edge 4 faces west, 3 north-west, 2 north
    for i,(p,r,L) in enumerate(edges(O)):
        if i in(0,1,7):
            with edge(b,p,r):Q(b,0,L,0 if i==1 else 10,18.1,BR)
            continue
        op=i in(2,3,4)
        with edge(b,p,r):
            c=L/2;hw=1.95;zb=0 if op else 8;ops=[]
            if op:ops.append((c-hw,c+hw,0,4.0,None))
            if op:ops.append((c-hw,c+hw,5.75,11.95,None))
            ops.append((c-hw,c+hw,12.75,15.5,None));wl(b,0,L,zb,16.4,BR,ops if lv>=0 else [],lv,rng)
            if lv<0:
                if op:Q(b,c-hw,c+hw,0,4,'glass',-.02);Q(b,c-hw,c+hw,5.75,11.95,'sw_dent',-.02)
                Q(b,c-hw,c+hw,12.75,15.5,'sw_dent',-.02)
            else:
                for z0,z1,nz in([(5.75,11.95,17)] if op else [])+[(12.75,15.5,7)]:
                    for x,e in((c-hw,0),(c+hw,1)):f=[(x,0,z0),(x,.12,z0),(x,.12,z1),(x,0,z1)];b.face(f if e==0 else f[::-1],BR)
                    b.face([(c-hw,0,z1),(c-hw,.12,z1),(c+hw,.12,z1),(c+hw,0,z1)],BR);b.face([(c-hw,0,z0),(c+hw,0,z0),(c+hw,.12,z0),(c-hw,.12,z0)],BR)
                    lattice(b,c-hw,c+hw,z0,z1,10 if lv>0 else 5,nz if lv>0 else nz//2,.12)
                if op:
                    b.box(c-hw,c+hw,-.05,0,11.98,12.70,CC,'n');dent(b,0,L,5.1,5.55)
                    for e in(-1,1):
                        x0,x1=sorted((c+e*hw,c+e*L/2));b.box(x0,x1,-.06,.5,0,1.35,'sw_gran','b');f=[(c+e*hw,0,1.35),(c+e*hw,.5,1.35),(c+e*hw,.5,4),(c+e*hw,0,4)];b.face(f if e<0 else f[::-1],BR)
                    b.face([(c-hw,0,4),(c-hw,.5,4),(c+hw,.5,4),(c+hw,0,4)],BR);[b.face([(x1,.5,ZF),(x0,.5,ZF),(x0,.5,4),(x1,.5,4)],BR) for x0,x1 in((.2,c-hw),(c+hw,L-.2))]
            Q(b,0,L,17.4,18.1,'sw_brickd',.28);[ (Q(b,c+k*1.16-.33,c+k*1.16+.33,17.46,18.06,'glass',.24),lv>0 and b.box(c+k*1.16-.36,c+k*1.16+.36,.19,.28,17.42,17.48,'sw_fr','n')) for k in(-1.5,-.5,.5,1.5)]
            if i==3:text(b,'館倫偉',c-.1,-.0,4.36,.62,'sw_ink',WB,.06,1.7) if lv>0 else None
    b.sweep(O,[(0,16.4),(.30,16.4),(.30,17.4),(-.28,17.4)],CC,True);b.sweep(O,[(-.28,18.1),(-.04,18.1),(-.12,19.65),(-.55,19.65),(-.55,18.9)],CC,True)
    if lv>0:
        for (p,r,L) in edges(O):
            with edge(b,p,r):Q(b,L/2-.012,L/2+.012,16.4,17.4,'sw_concj',-.306);Q(b,L/2-.012,L/2+.012,18.15,19.6,'sw_concj',-.02+.05*0+.0)if 0 else None
    P=octo(cx,cy,ap-.5)
    for i in range(8):p,r=P[i],P[(i+1)%8];b.face([(*p,18.95),(*r,18.95),(cx,cy,21.3)],GR);ridge(b,(*p,18.97),(cx,cy,21.32),.08,'sw_greend')
    b.cyl(.05,21.2,26.4,'steel',cx,cy,6,False)
    I=octo(cx,cy,ap-2.1);b.fill([(*p,ZF) for p in O],'sw_gran');b.fill([(*p,4.0) for p in O][::-1],CC)
    for i in(2,3,4):
        p,r=I[i],I[(i+1)%8];L=math.dist(p,r)
        with edge(b,p,r):curtain(b,0,L,ZF,4.0,4,2,0,'glass','sw_fr',.08,.06,lv=lv)
    b.face([(*O[2],ZF),(*I[2],ZF),(*I[2],4),(*O[2],4)],BR);b.face([(*I[5],ZF),(*O[5],ZF),(*O[5],4),(*I[5],4)],BR)
    for k in range(4 if lv>=0 else 1): # broad granite steps before the west and north-west openings
        d=1.0+.36*(3-k);q=octo(cx,cy,ap+d);P=[(cx,cy-3.2),(q[5][0],cy-3.2),q[4],q[3],(q[2][0]+2.4,q[2][1]) if 0 else q[2],(cx+2.9,q[2][1]),(cx+2.9,cy)];b.prism(P[::-1] if area(P)<0 else P,0,ZF*(k+1)/4,'sw_gran')
    # ---- saw-tooth west front of the south wing, u = -y
    def tooth(c,top_=10.75,dz=((5.1,5.55),(8.55,9.0)),side=True):
        w=1.55;D=1.15
        for z0,z1 in((4.65,top_),):Q(b,c-w,c+w,z0,z1,BR,-D);[b.face(f if e<0 else f[::-1],BR) for e in(-1,1) for f in [[(c+e*w,0,z0),(c+e*w,-D,z0),(c+e*w,-D,z1),(c+e*w,0,z1)]]]
        b.box(c-w-.05,c+w+.05,-D-.05,0,top_,top_+.75,CC,'n');b.box(c-w-.03,c+w+.03,-D-.04,0,3.95,4.65,CC,'n');b.box(c-w-.02,c+w+.02,-D-.05,0,0,1.6,'sw_gran','nb')
        b.push(Matrix.Translation((0,-D,0)));lattice(b,c-w,c+w,1.6,3.95,9 if lv>0 else 4,7 if lv>0 else 3);[dent(b,c-w,c+w,*z) for z in dz];b.pop()
        for e in(-1,1):f=[(c+e*w,0,1.6),(c+e*w,-D,1.6),(c+e*w,-D,3.95),(c+e*w,0,3.95)];b.face(f if e<0 else f[::-1],'sw_fr')
    TC=[10.8,16.8,22.8,28.8];UE=34.3
    with b.at(XW,0,0,-90):
        o=[(5.6,6.65,z,z+1.75,W) for z in(5.95,9.35)]+[(c+e*2.0-.36,c+e*2.0+.36,z,z+1.75,WV) for c in TC for e in(-1,1) for z in(5.95,9.35)]+[(c+e*2.0-.34,c+e*2.0+.34,1.1,3.9,WV) for c in TC for e in(-1,1)]+[(3.0,7.6,0,4.0,None)]
        wl(b,2.3,UE,0,11.85,BR,o if lv>=0 else o[:-1],lv,rng)
        if lv>=0:
            for x,e in((3.0,0),(7.6,1)):f=[(x,0,0),(x,1.7,0),(x,1.7,4),(x,0,4)];b.face(f if e==0 else f[::-1],BR)
            Q(b,3.0,7.6,0,4,BR,1.7);b.face([(3.0,0,4),(3.0,1.7,4),(7.6,1.7,4),(7.6,0,4)],CC);b.box(3.0,7.6,-.9,1.7,0,ZF,'sw_gran','b')
            for i in range(4):b.box(3.5+.95*i,4.25+.95*i,1.62,1.7,1.9,2.45,'sw_board' if i<3 else 'sw_white','n');b.box(3.5+.95*i,4.25+.95*i,1.62,1.7,2.6,3.15,'sw_board' if i!=2 else 'sw_fr','n')
            zs=[2.3]+[v for c in TC for v in(c-1.55,c+1.55)]+[UE]
            for i in range(0,len(zs),2):dent(b,zs[i],zs[i+1],5.1,5.55);dent(b,zs[i],zs[i+1],8.55,9.0);b.box(zs[i] if i else 7.6,zs[i+1],-.05,0,0,1.15,'sw_gran','nb')
        for i,c in enumerate(TC):tooth(c)
        b.box(2.3,UE,-.05,.35,11.85,12.65,CC,'')
        # set-back attic with house-shaped fins above the teeth
        AT=2.4;b.face([(2.3,.35,12.0),(UE,.35,12.0),(UE,AT,12.0),(2.3,AT,12.0)],'sw_roof');wl(b,2.3,UE-.2,12.0,14.25,BR,[(c-3+e-.8,c-3+e+.8,12.5,13.9,W) for c in TC for e in(-1.0,1.0) if c-3+e>5] ,lv,rng) if 0 else None
        b.push(Matrix.Translation((0,AT,0)));wl(b,2.3,UE-.2,12.0,14.3,BR,[(c-3-.85,c-3+.85,12.35,13.95,W) for c in TC+[UE+.2]],lv,rng);b.box(2.3,UE-.2,-.25,0,14.1,14.35,CC,'n');b.pop()
        for c in TC:
            w=1.32;ze,za=14.95,15.85;yf=-.03;yb=6.5;P=[(-w,11.9),(w,11.9),(w,ze),(0,za),(-w,ze)];b.fill([(c+x,yf,z) for x,z in P],BR)
            for e in(-1,1):f=[(c+e*w,yf,11.9),(c+e*w,yb,11.9),(c+e*w,yb,ze),(c+e*w,yf,ze)];b.face(f if e>0 else f[::-1],BR)
            I_=[(-w+.34,11.9),(-w+.34,ze-.22),(0,za-.40),(w-.34,ze-.22),(w-.34,11.9)];U=[(-w-.06,11.9),(-w-.06,ze+.05),(0,za+.07),(w+.06,ze+.05),(w+.06,11.9)]
            for (a,d,e,g) in zip(I_,I_[1:],U[1:],U):
                b.face([(c+a[0],yf-.09,a[1]),(c+d[0],yf-.09,d[1]),(c+e[0],yf-.09,e[1]),(c+g[0],yf-.09,g[1])],CC);b.face([(c+a[0],yf-.09,a[1]),(c+d[0],yf-.09,d[1]),(c+d[0],yf,d[1]),(c+a[0],yf,a[1])][::-1],CC)
            for e in(-1,1):
                f=[(c,yf-.09,za+.07),(c+e*(w+.06),yf-.09,ze+.05),(c+e*(w+.06),yb,ze+.05),(c,yb,za+.07)];b.face(f if e>0 else f[::-1],CC);f=[(c+e*w,yf,ze+.04),(c+e*w,yb,ze+.04),(c+e*(w+.06),yb,ze+.04),(c+e*(w+.06),yf,ze+.04)];b.face(f if e>0 else f[::-1],CC)
                f=[(c+e*(w+.06),yf-.09,11.9),(c+e*(w+.06),yf+.35,11.9),(c+e*(w+.06),yf+.35,ze+.05),(c+e*(w+.06),yf-.09,ze+.05)];b.face(f if e>0 else f[::-1],CC)
        if lv>=0: # the many split units
            for x,z in((3.6,5.55),(4.75,5.55),(5.85,5.75),(7.6,5.65),(3.6,9.15),(4.75,9.15),(5.75,9.25),(7.2,9.2),(8.0,9.0),(13.5,8.95),(14.2,6.1),(13.7,4.9),(14.8,4.9),(14.1,12.7),(15.3,12.7),(19.8,8.8),(20.0,6.0),(19.6,4.6),(20.4,3.4),(20.9,5.0),(25.8,9),(25.9,6),(26.4,4.8),(32,9),(32.3,5.9)):acu(b,x,z,0 if z<12 else -.05,.86 if rng.random()<.7 else .66)
            pp=[(8.2,-.12,5.9),(8.2,-.12,2.7),(8.45,-.12,2.55)];tubes(b,pp,.035,'white',6);b.tube((4.8,-.08,6.6),(4.8,-.08,8.0),.02,'pipe',5)
    # body of the two green-roofed arms
    h3=[4.6,3.6,3.6];s_=lambda *a:None
    Wn=sty(cv=2,rh=(),rm='sw_fr',rev=.18,half=.4)
    def rows_(L,n,zs,w=1.6,h=1.75):return [(L*(i+.5)/n-w/2,L*(i+.5)/n+w/2,z,z+h,Wn) for z in zs for i in range(n)]
    for p,r,n,zs in(((XW,-UE),(-8.2,-UE),0,()),((-8.2,-26),(-8.2,-7.6),6,(1.0,5.95,9.35,12.4)),((-8.2,-7.6),(6.4,-7.6),4,(1.0,5.95,9.35,12.4)),((6.4,4.4),(-11,4.4),5,(1.0,5.95,9.35,12.4)),((6.4,-7.6),(6.4,4.4),0,()),((-8.2,-UE),(-8.2,-26),0,())):
        L=math.dist(p,r)
        with edge(b,p,r):wl(b,0,L,0,14.3,BR,rows_(L,n,zs,1.6,1.7) if n else [],lv,rng);b.box(0,L,-.25,0,14.1,14.35,CC,'n');p==(XW,-UE) and b.box(0,2.35,0,.25,11.9,14.35,BR,'sb')
    roof(b,[Pitch(R(XW+2.3,-8.2,-UE,4.0),14.3,.36),Pitch(R(-19,6.4,-7.6,4.4),14.3,.36)],GR,.09,'sw_greend')
    # ---- rear blocks: north with a light court, south-east
    B1=[(-11,11.9),(.9,11.9),(.9,18.4),(12,18.4),(12,6.8),(6.3,6.8),(6.3,-7.5),(29.8,-7.5),(29.8,31),(-11,31)];zt=block(s,B1,[4.0,3.3,3.3],BR,Wn,1.7,1.75,1.1,3.6,pz=1.0,cm=CC,blank=(5,9))
    with b.at(-11,0,0,-90): # its west end repeats the saw-tooth
        o=[(u-.4,u+.4,z,z+1.75,WV) for u in(-28.9,-24.4,-22.7,-18.0,-14.6) for z in(5.3,8.2)];wl(b,-31,-11.9,0,10.6,BR,o,lv,rng) if 0 else None
        b.push(Matrix.Translation((0,-.01,0)));[Q(b,a,c,e,g,'glass',-.01) for a,c,e,g,_ in o];b.pop()
        for c in(-26.7,-16.3):tooth(c,9.7,((5.0,5.4),(7.9,8.3)))
        if lv>=0:[acu(b,x,z,-.02) for x,z in((-29.6,6.9),(-24,7.3),(-23.2,5.0),(-22.6,3.6),(-21.4,3.6),(-20.6,6.9),(-14,6.9),(-13.4,4.4))]
    B2=[(XW,-UE+.0),(-17.2,-39.8),(29.6,-39.8),(29.6,-26.3),(-8.1,-26.3),(-8.1,-UE)];zt2=block(s,B2,[4.0,3.3,3.3],BR,Wn,1.7,1.75,1.1,3.6,pz=1.0,cm=CC,blank=(4,5))
    if lv>=0:
        for i in range(5):b.cyl(.22,zt,zt+1.6,'steel',-4+6.0*i,27.5,8);b.tube((-4+6.0*i,27.5,zt+1.5),(-4+6.0*i,28.6,zt+1.5),.2,'steel',8)
        cond(b,17,14,zt,2,1.5);cond(b,18,2,zt,1);cond(b,22,-4,zt,2,1.4);b.cyl(.35,zt,zt+3.2,'membrane',9.5,-2,10);b.box(11,15,-1,1.2,zt+.4,zt+1.0,'steel','');feet(b,11,15,-1,1.2,zt,zt+.4);b.box(10,12.5,3.2,4.0,zt,zt+1.8,'steel','b');cond(b,2,-30,zt2,3,2.2);b.box(8,13,-29.5,-28.6,zt2+.3,zt2+.9,'steel','');feet(b,8,13,-29.5,-28.6,zt2,zt2+.3)
    # ---- five granite blocks with the name, on the lawn edge
    for i,ch in enumerate('生命科學館'):
        with b.at(-30.7,1.3-i*1.06,0,-90+rng.uniform(-5,5)):
            z=(.0,.22,.08,.0,.14)[i];h=.92;b.box(-.39,.39,-.4,.4,0,z,'sw_grand','bt') if z>.03 else None;P=[(-.40+rng.uniform(-.03,.03),0),(.40+rng.uniform(-.03,.03),0),(.40+rng.uniform(-.03,.02),h),(-.40+rng.uniform(-.02,.03),h+rng.uniform(-.04,.04))];b.xz([(x,zz+z) for x,zz in P],-.42,.40,'sw_grand')
            if lv>0:text(b,ch,0,-.42,z+.20,.56,'sw_redsign',WB,.03)
# ------------------------------------------------------------------ 医学科学楼
def medical(s):
    b,lv,rng=s.b,s.lv,s.rng;BR='sw_brick';CC='sw_conc';GR='sw_seam';F=4.0;T=11.9;TP=13.0
    W=sty(cv=(.24,),rh=(),fr='sw_fr',fw=.07,bar=.08,rm='sw_fr',rev=.14,half=.6,g=(('sw_gl1',4),('glass',3),('sw_gl2',2),('sw_curt',2)));WL=sty(cv=(),rh=(),fr='sw_fr',fw=.05,rm='sw_fr',rev=.14,half=.3,g=(('sw_gl2',3),('glass',2),('sw_curt',2)));WR=sty(cv=(.76,),rh=(),fr='sw_fr',fw=.07,bar=.08,rm='sw_fr',rev=.14,half=.6,g=W['g'])
    def facade(b,x0,x1,n,L=None,z0=0,flip=False,lv=lv):
        """concrete-and-brick frame: n bays of big windows with a spandrel light, cream stones on the crossings"""
        k=(x1-x0)/n;w=k-.78;o=[]
        for i in range(n):
            c=x0+k*(i+.5);S_=WR if (i%2)^flip else W
            for j in range(3):
                z=F*j;o.append((c-w/2,c+w/2,z+(1.0 if j else .78),z+3.42,S_))
                if j and lv>=0:o.append((c-w/2,c+w/2,z+.10,z+.76,WL))
        wl(b,0 if L is None else 0,x1 if L is None else L,z0,T,BR,o,lv,rng)
        if lv>=0:
            for i in range(n+1):
                x=min(max(x0+k*i,.13),(x1 if L is None else L)-.13);b.box(x-.05,x+.05,-.07,0,0,T,BR,'nbt') if lv>1 and 0 else None
                for z in(3.72,4.83,7.72,8.83,11.68):
                    if lv>0:b.box(x-.13,x+.13,-.025,0,z-.13,z+.13,'sw_cream','n')
                    elif lv==0:Q(b,x-.13,x+.13,z-.13,z+.13,'sw_cream',-.01)
            if lv>0:
                for z in(3.72,7.72):Q(b,x0,x1,z-.10,z-.07,'sw_dent',-.004);Q(b,x0,x1,z+.10,z+.13,'sw_dent',-.004)
    q=[(-45.8,88.8),(-46,2),(-33.5,2),(-33.5,-29.5),(-27.3,-33.7),(-16.7,-33.7),(-16.7,-50),(-26.2,-50),(-31.8,-56.3),(-31.7,-68),(23,-68),(23,-83),(42.5,-83),(42.5,-50),(-2.7,-50),(-2.7,-4.1),(5.1,3.7),(38.2,3.7),(38.2,20),(2.4,20),(2.4,39.6),(35.8,39.6),(35.8,56),(1.6,56),(1.6,75),(35.2,75),(35.2,89.5)]
    ENT,ENDS=15,(17,21,25);court=[R(-34.5,-23,60.5,68),R(-33.5,-21,26,32.8)]
    for i,(p,r,L) in enumerate(edges(q)):
        with edge(b,p,r):
            if i==ENT:continue
            if i in ENDS:Q(b,0,L,0,T,BR);continue
            e0,e1=.35+3.3*(i-1 in ENDS),L-.35-3.3*(i+1 in ENDS);n=max(1,round((e1-e0-.3)/3.62)) if L>4 else 0;facade(b,e0,e1,n,L,lv=lv if i in(13,14,16) else min(lv,1)) if n else Q(b,0,L,0,T,BR)
            b.sweep if 0 else None
    for h in court:
        for p,r,L in edges(h[::-1]):
            with edge(b,p,r):facade(b,.3,L-.3,max(1,round(L/3.6)),L,lv=min(lv,0))
        b.fill([(*p,.05) for p in h],'roof_mid')
    b.sweep(q,[(.05,0),(.05,.42),(0,.48)],'sw_gran',True)
    # ---- entrance on the cut corner
    p,r=q[ENT],q[ENT+1];L=math.dist(p,r)
    with edge(b,p,r):
        b.push(Matrix.Translation((L/2,0,0)));H=L/2;wl(b,-H,H,0,T,BR,[(*sorted((e*3.3,e*5.15)),z0,z1,sty(cv=(),rh=(),rm=BR,rev=.55,half=0,g=(('glass',3),('sw_gl1',2)))) for e in(-1,1) for z0,z1 in((.6,3.45),(4.1,4.76),(5.0,7.42),(8.1,8.76),(9.0,11.42))]+[(-2.9,2.9,.3,3.5,None)],lv,rng)
        for e in(-1,1):
            for z in(4.83,7.72,8.83,11.68):b.box(e*3.05-.13,e*3.05+.13,-.05,0,z-.13,z+.13,'sw_cream','n') if lv>=0 else None
            f=[(e*2.9,0,.3),(e*2.9,.3,.3),(e*2.9,.3,3.5),(e*2.9,0,3.5)];b.face(f if e<0 else f[::-1],BR)
        b.face([(-2.9,0,3.5),(-2.9,.3,3.5),(2.9,.3,3.5),(2.9,0,3.5)],BR);b.box(-2.98,2.98,-.12,0,3.6,T,BR,'nb');curtain(b,-2.9,2.9,.3,3.5,6,2,.3,'glass','sw_fr',.09,.07,lv=lv)
        # concrete parapet with a shallow gable and the white name board
        P=[(-H,T),(H,T),(H,TP),(3.4,TP),(3.4,TP+.25),(0,TP+.75),(-3.4,TP+.25),(-3.4,TP),(-H,TP)];b.xz(P,-.14,.3,CC);b.box(-1.85,1.85,-.22,-.14,T+.12,T+.93,'sw_white','n');text(b,'醫學科學樓',0,-.22,T+.30,.48,'sw_ink',LB,.03,1.35)
        # folded steel and glass canopy on two brick piers
        D=-5.4
        for e in(-1,1):
            b.box(e*5.15-.42,e*5.15+.42,D+.3,D+1.15,0,3.75,BR,'b');b.box(e*5.15-.48,e*5.15+.48,D+.24,D+1.21,0,.95,'sw_gran','b');b.box(e*5.15-.40,e*5.15+.40,D+1.15,0,0,.75,'sw_gran','b')
        R_=[(-5.75,3.85),(-3.6,6.05),(3.6,6.05),(5.75,3.85)]
        for (xa,za),(xb,zb) in zip(R_,R_[1:]):
            b.face([(xa,D,za+.06),(xb,D,zb+.06),(xb,-.12,zb+.06),(xa,-.12,za+.06)],'sw_black');b.face([(xa,D,za),(xa,-.12,za),(xb,-.12,zb),(xb,D,zb)],'sw_gl1' if xa!=-3.6 else 'conc_dark')
            for y in((D,D+1.35,D+2.7,D+4.05) if lv>=0 else (D,)):
                l=math.dist((xa,za),(xb,zb));b.push(Matrix.Translation(((xa+xb)/2,y,(za+zb)/2))@Matrix.Rotation(-math.atan2(zb-za,xb-xa),4,'Y'));b.box(-l/2-.05,l/2+.05,-.07,.07,-.12,.20,'sw_black','');b.pop()
        for x,z in R_:b.box(x-.09,x+.09,D-.1,-.12,z-.1,z+.22,'sw_black','')
        if lv>0:
            for x in(-4.7,4.7):z=3.85+(5.75-abs(x))/2.15*2.2;b.box(x-.05,x+.05,D,-.12,z+.03,z+.2,'sw_black','')
            b.box(-3.3,3.3,D+.35,D+.5,4.0,5.6,'sw_basaltj','');[b.box(x-.04,x+.04,D+.39,D+.46,5.6,6.06,'sw_black','bt') for x in(-2.6,0,2.6)];b.box(-2.55,2.55,-.55,-.12,3.6,3.95,'sw_black','n')
            b.box(-4.95,-3.35,-.06,0,1.6,2.6,'sw_concw','n');text(b,'清华一协和',-4.15,-.06,2.15,.24,'sw_ink',XK,.02);text(b,'医学研究中心',-4.15,-.06,1.78,.22,'sw_ink',XK,.02);b.box(3.5,4.1,-.06,0,1.5,2.7,'sw_board','');b.box(3.76,3.84,-.01,.55,2.05,2.13,'sw_fr','')
        b.box(-4.7,4.7,D-.3,0,0,.15,'sw_gran','b');b.box(-3.2,3.2,D+1.2,0,.15,.3,'sw_gran','b')
        b.pop()
    q2=q[:ENT]+[q[ENT]]+q[ENT+1:]
    # parapet band in stretches, leaving out the entrance and the end pavilions
    for i,(p,r,L) in enumerate(edges(q)):
        if i==ENT or i in ENDS:continue
        with edge(b,p,r):
            b.box(0,L,-.06,.32,T,TP,CC,'b');b.face([(0,-.06,T),(0,0,T),(L,0,T),(L,-.06,T)],CC)
            if lv>0:[Q(b,L*j/int(L/2.4+1)-.012,L*j/int(L/2.4+1)+.012,T,TP,'sw_concj',-.066) for j in range(1,int(L/2.4)+1)]
    flat(b,q,T+.1,'roof_mid',court)
    for h in court:b.sweep(h[::-1],[(0,T),(.02,T),(.02,TP-.3),(-.25,TP-.3),(-.25,T)],CC,True)
    # ---- end pavilions on the road: blank brick shoulders, glazed slot under a raised concrete cap, green lean-to
    for i in ENDS:
        p,r=q[i],q[i+1];L=math.dist(p,r)
        with edge(b,p,r):
            b.push(Matrix.Translation((L/2,0,0)));H=L/2;w=1.9;A=[(-H,T),(-w,T),(-w,16.2),(-4.6,14.2),(-5.6,T+.5),(-H,T+.5)];b.fill([(x,0,z) for x,z in [(-H,T),(-w,T),(-w,16.0),(-5.4,13.3),(-6.4,13.1),(-H,13.1)]],BR);b.fill([(x,0,z) for x,z in [(w,T),(H,T),(H,13.1),(6.4,13.1),(5.4,13.3),(w,16.0)]],BR)
            Q(b,-w,w,0,16.2,'glass',-.02);b.face([(w,.03,T),(-w,.03,T),(-w,.03,16.2),(w,.03,16.2)],'glass')
            for e in(-1,1):f=[(e*w,.2,T),(e*H,.2,T),(e*H,.2,13.1),(e*6.4,.2,13.1),(e*5.4,.2,13.3),(e*w,.2,16.0)];b.fill(f[::-1] if e>0 else f,BR)   # inner side of the shoulders above the roof
            if lv>=0:
                for x in(-w,-.55,.55,w):b.box(x-.05,x+.05,-.10,-.02,0,16.2,'sw_fr','nbt')
                for z in(3.3,4.2,7.4,8.4,10.4,11.4,12.6,14.4):b.box(-w,w,-.08,-.02,z-.05,z+.05,'sw_fr','nwe')
            # raised cap and sloped copings, all .5 thick walls
            for e in(-1,1):
                x0,x1=sorted((e*w,e*(w+.75)));b.box(x0,x1,-.5,2.4,0 if 0 else 8.6,16.2,BR,'')
                S_=[(H+.06,13.05),(6.3,13.05),(5.3,13.4),(2.6,16.1)];U=[(H+.06,14.0),(6.2,14.0),(5.0,14.6),(2.6,17.0)]
                for (a,c,d,g) in zip(S_,S_[1:],U[1:],U):
                    f=[(e*a[0],-.08,a[1]),(e*c[0],-.08,c[1]),(e*d[0],-.08,d[1]),(e*g[0],-.08,g[1])];b.face(f if e<0 else f[::-1],CC);k=[(x,2.4,z) for x,_,z in f];b.face(k[::-1] if e<0 else k,CC);b.face([f[3],f[2],k[2],k[3]] if e<0 else [f[2],f[3],k[3],k[2]],CC);b.face([f[1],f[0],k[0],k[1]] if e<0 else [f[0],f[1],k[1],k[0]],CC)
                f=[(e*(H+.06),-.08,13.05),(e*(H+.06),2.4,13.05),(e*(H+.06),2.4,14.0),(e*(H+.06),-.08,14.0)];b.face(f if e>0 else f[::-1],CC)
                f=[(e*H,0,T),(e*H,2.4,T),(e*H,2.4,13.1),(e*H,0,13.1)];b.face(f if e>0 else f[::-1],BR);x0,x1=sorted((e*2.6,e*H));Q(b,x0,x1,T,13.1,BR,2.38) if 0 else b.face([(x1,2.38,T),(x0,2.38,T),(x0,2.38,13.6),(x1,2.38,13.1)] if e<0 else [(x1,2.38,T),(x0,2.38,T),(x0,2.38,13.6),(x1,2.38,13.1)],BR)
            b.box(-2.75,2.75,-.65,2.6,16.2,17.5,CC,'')
            b.face([(-2.5,-1.7,7.4),(2.5,-1.7,7.4),(1.9,-.1,9.6),(-1.9,-.1,9.6)],GR);b.box(-2.5,2.5,-1.7,0,7.05,7.4,'sw_greend','tn')
            for e in(-1,1):f=[(e*2.5,-1.7,7.4),(e*2.5,-.0,7.4),(e*1.9,-.1,9.6)];b.face(f if e>0 else f[::-1],'sw_greend')
            b.pop()
    # ---- set-back clerestory and green roofs of the bars
    ZE=14.2;Rr=[(R(-1.5,35.9,5.6,18.1),'x'),(R(-14.9,-4.5,-66.1,2),'y'),(R(-14.9,31,-66.1,-51.9),'x'),(R(24.9,32.6,-70,-51.9),'y'),(R(-40.5,-8,41.5,54.2),'x'),(R(-2,33.5,41.5,54.2),'x'),(R(-40.5,33,76.8,87.7),'x'),(R(-44.2,-22,4.0,18.1),'x')]
    WC=sty(cv=2,rh=(),rm='sw_fr',rev=.08,fr='sw_fr',half=.2)
    for q_,ax in Rr:
        for p,r,L in edges(q_):
            with edge(b,p,r):
                n=int(L/3.6);wl(b,0,L,T,ZE,BR,[(L*(j+.5)/n-1.1,L*(j+.5)/n+1.1,13.3,14.15,WC) for j in range(n)] if L>12 and lv>=0 else [],lv,rng);b.box(-.45,L+.45,-.45,0,ZE-.62,ZE+.12,'sw_green','n')
    roof(b,[Pitch(q_,ZE+.13,.27,None,.4) for q_,_ in Rr],GR,.10,'sw_green')
    V_=[(x,y) for x0,x1,y in((8,34,9),(-38,-16,46),(2,32,46),(-38,31,81)) for x in [x0+2.2*j for j in range(int((x1-x0)/2.2))] if rng.random()<.55];vents(b,V_,ZE+.8,.30)
    vents(b,[(-10.5,y) for y in(-62,-55,-48,-40,-33,-26,-20,-12)],ZE+1.3,.3)
    # glazed spine over the atrium
    x0,x1,y0,y1=-22.4,-8.6,33.5,71.5;zt=15.2;b.box(x0,x1,y0,y1,T,zt,'alu_grey','bt');xm=(x0+x1)/2
    for xa,xb,za,zb in((x0,x0+3.6,zt,zt+.9),(x0+3.6,x1-3.6,zt+1.3,zt+1.3),(x1-3.6,x1,zt+.9,zt)):b.face([(xa,y0,za),(xb,y0,zb),(xb,y1,zb),(xa,y1,za)],'sw_glroof')
    b.box(x0+3.6,x1-3.6,y0,y1,zt+.2,zt+1.29,'alu_grey','bt')
    for y in(y0,y1):
        for xa,xb,e in((x0,x0+3.6,1),(x1,x1-3.6,-1)):f=[(xa,y,zt),(xb,y,zt),(xb,y,zt+.9)];b.face(f if (y==y0)==(e>0) else f[::-1],'alu_grey')
    if lv>=0:
        for j in range(20):y=y0+(y1-y0)*j/19;b.box(x0+3.6,x1-3.6,y-.05,y+.05,zt+1.3,zt+1.38,'alu_white','b');[b.tube((xa,y,za+.03),(xb,y,zb+.03),.05,'alu_white',4) for xa,xb,za,zb in((x0,x0+3.6,zt,zt+.9),(x1-3.6,x1,zt+.9,zt))]
    # ---- octagonal drum with its lantern
    cx,cy=-12.6,12.2;O=octo(cx,cy,11.2,0);ze=18.1
    for i,(p,r,L) in enumerate(edges(O)):
        with edge(b,p,r):
            Q(b,.0,L,T,ze,BR)
            if lv>=0:
                for u in(.35,L-.35):b.box(u-.09,u+.09,-.02,0,T,ze,'sw_fr','nbt')
                for u in(0,L):b.box(u-.15,u+.15,-.08,.1,T,ze,BR,'bt')
    E=octo(cx,cy,11.2);b.sweep(E,[(0,ze-.3),(.35,ze-.25),(.95,ze-.05),(.95,ze+1.0),(.55,ze+1.0)],CC,True)
    A1,A2,A3,A4=octo(cx,cy,11.75),octo(cx,cy,11.6),octo(cx,cy,7.3),octo(cx,cy,6.6);z1,z2,z3,z4,z5=ze+1.0,ze+1.75,ze+4.6,ze+4.75,ze+6.1;GG='sw_lant';RB='sw_lantb'
    for i in range(8):
        j=(i+1)%8
        for P0,P1,za,zb,n in((A1,A2,z1,z2,14),(A2,A3,z2,z3,8),(A3,A4,z4,z5,10)):
            a,c,d,e=(*P0[i],za),(*P0[j],za),(*P1[j],zb),(*P1[i],zb);b.face([a,c,d,e],'sw_gl2' if n!=8 else GG)
            if lv>=0:
                for k in range(n+1):
                    t_=k/n;u=tuple(a[m]+(c[m]-a[m])*t_ for m in range(3));v=tuple(e[m]+(d[m]-e[m])*t_ for m in range(3))
                    if n==8 and lv<1 and k not in(0,8):continue
                    b.tube(u,v,.05 if 0<k<n else .13,RB,4)
                if n==8:[b.tube(tuple(a[m]+(e[m]-a[m])*h for m in range(3)),tuple(c[m]+(d[m]-c[m])*h for m in range(3)),.045,RB,4) for h in(.03,.35,.68)]
    b.sweep(A3,[(-.1,z3-.05),(.15,z3),(.15,z4),(-.3,z4)],RB,True);b.sweep(A4,[(-.05,z5-.1),(.2,z5-.05),(.2,z5+.18),(-.3,z5+.18)],RB,True)
    for i in range(8):b.face([(*A4[i],z5+.1),(*A4[(i+1)%8],z5+.1),(cx,cy,z5+.75)],'membrane')
    b.fill([(*p,z1-.0) for p in octo(cx,cy,12.1)],CC)
    # ---- plant on the flat western roofs
    if lv>=0:
        for _ in range(46 if lv>0 else 16):
            x,y=rng.uniform(-44,-25),rng.uniform(20,75)
            if 40<y<56 or any(h[0][0]-2<x<h[1][0]+2 and h[0][1]-2<y<h[2][1]+2 for h in court):continue
            cond(b,x,y,T+.1,rng.randint(1,3)) if rng.random()<.6 else (b.box(x-1.5,x+1.5,y-.3,y+.3,T+.4,T+1.0,'steel',''),feet(b,x-1.5,x+1.5,y-.3,y+.3,T+.1,T+.4))
        for x in range(36,42):[cond(b,x+.3,y,T+.1) for y in(-80,-76,-60,-55) if rng.random()<.6]
        for y in range(-30,0,4):cond(b,-29+rng.uniform(-2,2),y,T+.1,2)
    # ---- glass pyramids over the basement in the entrance court
    ax=1/H2
    for d,e in((9.5,6.2),(9.5,-6.2),(16.5,7.6),(16.5,-7.6),(17.5,16),(17.5,-16),(26,9),(26,-9),(27.5,18),(28,-17.5)):
        x,y=1.2+ax*d+ax*e,-.2-ax*d+ax*e
        if x<3 or y>-2:continue
        with b.at(x,y,0,0):
            h=1.75;b.box(-h,h,-h,h,0,.55,'sw_concw','b')
            for k in range(4):
                b.push(Matrix.Rotation(math.pi/2*k,4,'Z'));b.face([(-h+.12,-h+.12,.56),(h-.12,-h+.12,.56),(0,0,1.55)],'sw_gl2');b.tube((-h+.12,-h+.12,.58),(0,0,1.57),.035,'sw_fr',4 if lv>=0 else 3)
                if lv>0:
                    for t_ in(.33,.66):b.tube((-h+.12+(2*h-.24)*t_,-h+.12,.58),((-h+.12+(2*h-.24)*t_)*.35,(-h+.12)*.35,1.22),.02,'sw_fr',4);b.tube((-(h-.12)*(1-t_),-(h-.12)*(1-t_),.58+t_),((h-.12)*(1-t_),-(h-.12)*(1-t_),.58+t_),.02,'sw_fr',4)
                b.pop()
def eave(b,q,z,o,sl,m,h=.12):
    """boxed eave under a hipped roof whose planes start at z on the wall line"""
    b.sweep(q,[(-.05,z-h),(o,z-o*sl-h),(o,z-o*sl+.004)],m,True)
# ------------------------------------------------------------------ 郑裕彤医学楼
def on(P,Q_,u,o=0):
    """point at u along P->Q_, o outside"""
    L=math.dist(P,Q_);x,y=(Q_[0]-P[0])/L,(Q_[1]-P[1])/L;return (P[0]+x*u+y*o,P[1]+y*u-x*o)
def zyt(s):
    b,lv,rng=s.b,s.lv,s.rng;BR='sw_tan';BD='sw_tand';CC='sw_concw';F=4.1;ZB=.5;ZT=ZB+4*F;ZL=ZB+3*F;PZ=1.35
    P0,P1=(25.7,-25.2),(31.4,-2.5);U1,U2,U3,U4=4.7,11.2,19.2,23.0;at=lambda u,o=0:on(P0,P1,u,o)
    W=sty(cv=2,rh=(.72,),fr='sw_fr',rev=.18,half=.35,g=(('sw_blue',5),('glass',3),('sw_blue2',2)));SL=sty(cv=(),rh=(.27,.72),fr='sw_fr',fw=.07,bar=.09,rev=.16,half=0,g=(('sw_blue2',1),('sw_blue',2)));SD=sty(cv=(),rh=(.5,),fr='sw_fr',fw=.07,rev=.16,half=0,g=(('glass',1),))
    def bands(L,z1,holes=(),x0=0,z0=1.2):
        if lv<0:return
        z=z0+.95
        while z<z1-.2:
            for zz in((z,) if lv<1 else (z,)):
                S=[(x0,L)]
                for a,c,e,g in holes:
                    if e<zz+.42 and g>zz:S=[q for u,v in S for q in((u,min(v,a)),(max(u,c),v)) if q[1]-q[0]>.02]
                for u,v in S:Q(b,u,v,zz,zz+.42,BD,-.006)
            z+=F/2
    def wall(p,r,z0,z1,o,bd=True):
        with edge(b,p,r):
            L=math.dist(p,r);wl(b,0,L,z0,z1,BR,o,lv,rng)
            if bd:bands(L,z1,[q[:4] for q in o],0,max(z0,1.2) if z0<2 else z0-.95+((1.2+.95-z0)%(F/2)))
    def rows(L,fl,w=2.0,h=2.0,bay=3.7,z=ZB,mg=.8,sill=1.0):
        n=int((L-2*mg)/bay+.3);return [(mg+(L-2*mg)*(j+.5)/n-w/2,mg+(L-2*mg)*(j+.5)/n+w/2,z+F*k+sill,z+F*k+sill+h,W) for k in range(fl) for j in range(n)]
    # ---- main block, four storeys
    A,B_=at(U1),at(U4);M=[(-34.0,-18.0),(15.9,-16.3),A,B_,(29.6,.5),(17.5,6.9),(17.3,17.2),(-34.0,16.6)]
    for i,(p,r,L) in enumerate(edges(M)):
        if i==2:continue
        o=[]
        if i in(0,1):o=[q for q in rows(L,1,z=ZL,sill=1.15,h=1.9)]
        elif i in(5,6,7):o=rows(L,4)
        elif i==3:o=[(.8,1.2,ZL+.9,ZL+2.6,SD)] if L>2 else []
        elif i==4:o=[(.6,1.7,ZL+.8,ZL+2.6,SD)]
        wall(p,r,0 if i>2 else ZL-.2,ZT,o)
    # ---- entrance front u from the south corner of the high part to the glazed slot next to the wing
    with edge(b,at(0),P1):
        c0,c1=U2,U3;ops=[(8.05,8.55,z0,z1,S_) for z0,z1,S_ in((.95,4.3,SD),(4.75,8.6,SL),(9.0,12.9,SL))]+[(c0,c1,.6,17.45,None),(21.2,22.6,.6,13.4,None)]
        wl(b,U1,U4,0,ZT,BR,ops if lv>=0 else ops[3:],lv,rng);bands(U4,ZT,[q[:4] for q in ops],U1)
        if lv>=0:
            for z in(8.8,4.52):b.box(8.18,8.42,-.03,0,z-.12,z+.12,'sw_cream','n')
            Q(b,U1,U4,ZT-.45,ZT,BD,-.008)
        for x,e in((c0,0),(c1,1),(21.2,0),(22.6,1)):h=17.45 if x<20 else 13.4;g=[(x,0,.6),(x,.55,.6),(x,.55,h),(x,0,h)];b.face(g if e==0 else g[::-1],BR)
        b.face([(c0,0,17.45),(c0,.55,17.45),(c1,.55,17.45),(c1,0,17.45)],BD);b.face([(21.2,0,13.4),(21.2,.55,13.4),(22.6,.55,13.4),(22.6,0,13.4)],BD)
        # curtain wall: black frame, bright blue rails, brick panels in the spandrels
        b.push(Matrix.Translation((c0,.42,0)));K=[0,1.60,2.18,3.02,4.98,5.82,6.40,8.0];G='sw_blue2'
        Q(b,0,8,.6,17.45,'sw_blue',.05);RW=[(.6,4.0,'d'),(4.0,4.9,'n'),(4.9,8.0,'b'),(8.0,8.35,'n'),(8.35,9.3,'s'),(9.3,9.65,'n'),(9.65,12.55,'g'),(12.55,12.9,'n'),(12.9,13.8,'s'),(13.8,14.15,'n'),(14.15,17.45,'t')]
        if lv>=0:
            for z0,z1,k in RW:
                for i,(a,c) in enumerate(zip(K,K[1:])):
                    if k=='d':m='glass'
                    elif k=='s':m=BR if i in(2,3,4) or i in(0,6) else 'sw_bluef'
                    elif k=='n':m='sw_bluef' if i in(1,5) else G
                    elif k=='b':m=BR if i in(1,5) else rng.choice((G,'sw_blue','sw_blue2'))
                    else:m=rng.choice((G,'sw_blue',G))
                    if k=='s' and i in(0,6):
                        u=a+.75 if i==0 else a;Q(b,a,c,z0,z1,G,.03);Q(b,u,u+.85,z0,z1,BD,.01)
                    else:Q(b,a,c,z0,z1,m,.03 if m!=BR else 0)
            bar=lambda x0,x1,z0,z1,m,y=0:b.box(x0,x1,-.07-y,.05,z0,z1,m,'') if lv>1 else Q(b,x0,x1,z0,z1,m,-.03-y)
            for x in K:bar(max(0,x-.05),min(8,x+.05),.6,17.45,'sw_black')
            for x in(1.60,2.18,5.82,6.40):bar(x-.10 if x in(1.60,6.40) else x+.05,x-.05 if x in(1.60,6.40) else x+.10,4,14.1,'sw_bluef',-.01)
            for x in(.75,7.25):bar(x-.04,x+.04,4.9,12.6,'sw_black')
            for z0,z1,k in RW:
                bar(0,8,z0-.05,z0+.05,'sw_black',.01)
                if k=='n':bar(0,8,z0+.10,z0+.17,'sw_bluef',.0);bar(0,8,z1-.17,z1-.10,'sw_bluef',.0)
            bar(0,8,17.3,17.45,'sw_black',.02)
            b.xz([(2.25,9.65),(5.75,9.65),(4.0,10.75)],-.14,-.05,'sw_white') if lv>0 else b.face([(2.25,-.08,9.65),(5.75,-.08,9.65),(4,-.08,10.75)],'sw_white')
            if lv>0:
                for p,q in(((2.15,9.62),(4,10.82)),((4,10.82),(5.85,9.62))):b.tube((p[0],-.12,p[1]),(q[0],-.12,q[1]),.05,'sw_black',4)
        b.pop()
        curtain(b,21.2,22.6,.6,13.4,1,6,.45,'sw_blue','sw_black',.09,.07,lv=lv) if lv>=0 else Q(b,21.2,22.6,.6,13.4,'sw_blue',.4)
        # brick portal with a stone lintel and a small glass gable roof
        m=(c0+c1)/2+.15;D=-3.0
        for e in(-1,1):b.box(m+e*2.72-.42,m+e*2.72+.42,D,D+.9,.6,3.55,BR,'b');b.box(m+e*2.72-.4,m+e*2.72+.4,D+.9,.4,3.2,4.35,BR,'') if lv>=0 else 0;lv>0 and b.box(m+e*2.72-.17,m+e*2.72+.17,D-.02,D,1.5,1.84,'sw_cream','n')
        b.box(m-3.2,m+3.2,D-.06,D+.95,3.55,4.35,BR,'');b.box(m-3.15,m-2.35,D-.09,D-.05,3.55,4.35,'sw_cream','n');b.box(m+2.35,m+3.15,D-.09,D-.05,3.55,4.35,'sw_cream','n')
        text(b,'鄭裕彤醫學樓',m,D-.06,3.70,.56,'sw_redsign' if 0 else 'gold',WB,.05,1.25);a=2.75
        for e in(-1,1):f=[(m+e*(a+.15),D-.15,4.33),(m+e*(a+.15),.35,4.33),(m,.35,6.15),(m,D-.15,6.15)];b.face(f if e>0 else f[::-1],'sw_teal',None,True)
        b.face([(m-a,D+.02,4.35),(m+a,D+.02,4.35),(m,D+.02,6.1)],'sw_teal2')
        if lv>=0:
            for p,q in(((m-a-.15,4.36),(m,6.2)),((m,6.2),(m+a+.15,4.36)),((m-a,4.4),(m+a,4.4)),((m,4.4),(m,6.2))):b.tube((p[0],D-.02,p[1]),(q[0],D-.02,q[1]),.06,'sw_black',5)
            if lv>0:
                for e in(-1,1):
                    for k in range(1,5):y=D-.15+(.5-D)*k/5;b.tube((m+e*(a+.15),y,4.38),(m,y,6.2),.03,'sw_black',4)
                for x,w in((-2.9,.28),(2.9,.28)):b.box(m+x-w/2,m+x+w/2,D-.22,D-.1,4.38,4.56,'white','b')
        b.box(m-2.3,m+2.3,D+.95,.42,3.45,3.54,'conc_dark','')
        if lv>=0:leafdoor(b,m-1.7,m+1.7,.62,3.2,.36,'sw_fr',4)
        b.box(c0-.6,U4+3,D-1.0,0,0,.6,'sw_gran','b');steps(b,c0-.4,c1+.9,D-1.0,.6,'sw_gran',.36)
        # ramp with steel rails to the south, plaques
        for k in range(1):b.face([(U1+.4,D+.6,.02),(c0-.6,D+.6,.6),(c0-.6,D+2.0,.6),(U1+.4,D+2.0,.02)],'sw_gran');b.face([(U1+.4,D+.6,0),(c0-.6,D+.6,0),(c0-.6,D+.6,.6)],'sw_gran')
        for y in(D+.65,D+1.95):rail(b,[(U1+.4,y,.02),(c0-.6,y,.6)],1.0,'steel',1.5,.025,n=3)
        if lv>0:
            for x,z,w,h,m_ in((9.65,3.55,.75,.45,'sw_white'),(9.6,2.85,1.0,.6,'sw_board'),(9.6,2.05,1.0,.65,'sw_board'),(9.6,1.45,.8,.45,'sw_board'),(20.35,3.75,.95,.6,'sw_board'),(20.35,3.0,.95,.6,'sw_board')):b.box(x-w/2,x+w/2,-.05,0,z,z+h,m_,'n')
            b.box(21.0,24.2,-1.0,-.2,.6,2.75,'bluegrey' if 'bluegrey' in PLAIN else 'sw_fr','b');[Q(b,21.05+.45*j,21.45+.45*j,.7,2.65,'sw_blue2' if j%2 else 'steel',-1.004) for j in range(7)]
    cap(b,M,ZT,ZT+PZ,CC,.10,.3,ZT-.05);flat(b,M[:3]+[at(U2),at(U2,-.5),at(U3,-.5),at(U3)]+M[3:],ZT,'sw_roof')
    with edge(b,at(0),P1):b.box(U2-.05,U3+.05,.48,.62,ZT-.1,17.47,CC,'b');top(b,U2-.05,U3+.05,.28,.62,17.475,CC);b.face([(U2,-.1,ZT-.04),(U2,.3,ZT-.04),(U3,.3,ZT-.04),(U3,-.1,ZT-.04)],CC)
    # ---- southern and western strip, one storey lower, with terrace and the corner column
    q0=on(P0,P1,2.9);w0=(23.0,-25.25);ZS=9.9
    SE=[(-39.9,-26.2),(23.0,-25.25)];lo=[(-39.3,-26.2),w0,(23.4,-23.2),q0,A];hi=[(-39.3,-26.2),P0,A]
    for i,(p,r) in enumerate(zip(lo,lo[1:])):
        L=math.dist(p,r)
        if i==0:wall(p,r,0,ZS,[q for q in rows(L,3,2.2,2.1,3.8) if q[3]<ZS])
        elif i in(1,2):
            with edge(b,p,r):
                curtain(b,0,L,.5,ZS,2 if i==2 else 1,6,0,'sw_blue','sw_black',.08,.06,lv=lv) if lv>=0 else Q(b,0,L,.5,ZS,'sw_blue');b.box(0,L,-.02,.1,0,.5,'sw_gran','b')
        else:wall(p,r,0,ZS,[])
    b.fill([(*p,ZS) for p in (w0,(23.4,-23.2),q0,P0)],CC)
    L=math.dist(hi[0],hi[1]);wall(hi[0],hi[1],ZS,ZL,[(q[0],q[1],ZS+.35,ZS+2.0,W) for q in rows(L-3,1,2.2,2.0,3.8)]);wall(P0,A,ZS,ZL,[]);wall((-39.3,16.4),(-39.3,-26.2),0,ZL,rows(42.6,3));wall((-34.0,16.6),(-39.3,16.4),0,ZL,rows(5.3,3))
    with edge(b,P0,A):b.box(-.1,2.9,-.1,.4,ZS-.28,ZS+.02,CC,'')
    with edge(b,(-39.3,-26.2),P0):b.box(L-2.75,L+.1,-.1,.4,ZS-.28,ZS+.02,CC,'')
    cx,cy=on(P0,P1,.75,-.75);b.lathe([(.62,0),(.62,.5),(.55,.55),(.55,ZS-.28)],'sw_conc',28 if lv>0 else 10,cx,cy,smooth=True)
    if lv>0:[b.lathe([(.553,z),(.553,z+.03)],'sw_concj',28,cx,cy) for z in(2.4,4.3,6.2,8.1)]
    St=[(-39.3,-26.2),P0,A,(15.9,-16.3),(-34.0,-18.0),(-34.0,16.6),(-39.3,16.4)];flat(b,St,ZL,'sw_pave')
    for p,r in((St[0],St[1]),(St[1],St[2]),(St[6],St[0]),(St[5],St[6])):
        with edge(b,p,r):L=math.dist(p,r);b.box(0 if p!=St[1] else -.1,L,-.10,.30,ZL-.05,ZL+PZ,CC,'');rail(b,[(0,.1,ZL+PZ),(L if r!=A else 2.3,.1,ZL+PZ)],.42,'iron',2.4,.025,n=1)
    with edge(b,P0,P1): # scrolled end of the terrace parapet against the high part
        C=[(2.3,ZL+PZ)]+[(2.3+1.5*math.sin(a),ZL+PZ+.05+1.25*(1-math.cos(a))) for a in[math.pi/2*j/8 for j in range(9)]]+[(3.8,ZL+PZ+1.9),(3.95,ZL+PZ+2.1),(4.35,ZL+PZ+2.15),(4.7,ZL+PZ+2.15),(4.7,ZL+PZ)];b.xz(C[1:][::-1],-.10,.30,CC)
        if lv>0:
            for r_ in(.42,.22):K=[(4.0+r_*math.cos(j*math.pi/8),-.12,ZL+PZ+.7+r_*math.sin(j*math.pi/8)) for j in range(17)];tubes(b,K,.025,'sw_concj',4)
    # ---- north-east wing, lower
    ZW=14.6;Wg=[(31.6,-6.4),(36.0,-6.6),(36.2,7.0),(24,7.2),(24,-1),(30.6,-1.0)]
    SH=sty(cv=2,rh=(.34,.68),fr='sw_black',fw=.07,rev=.2,half=0,g=(('sw_blue',2),('sw_blue2',2)));SR=sty(cv=3,rh=(),fr='sw_black',rev=.2,half=0,g=(('sw_teal',1),('sw_blue2',2)))
    for i,(p,r,L) in enumerate(edges(Wg)):
        if i==3:wall(p,r,0,ZW-1.3,[]);continue
        if i in(0,5):o=[(x-.24,x+.24,z0,z1,S_) for x in((1.0,3.2) if i==0 else (L*.5,)) for z0,z1,S_ in((.95,3.6,SD),(4.5,8.2,SL),(8.9,12.9,SL))]
        elif i==1:o=[(u,u+4.6,z,z+2.45,SH) for u in(1.6,7.6) for z in(1.3,5.75,10.2)]+[(u,u+4.6,z,z+.75,SR) for u in(1.6,7.6) for z in(4.3,8.75)]
        else:o=[q for q in rows(L,3)]
        wall(p,r,0,ZW-1.3,o)
        if lv>0 and i in(0,1):
            with edge(b,p,r):
                for x in((.5,1.0,3.2,3.9) if i==0 else (1.2,6.9,12.9)):[b.box(x-.12,x+.12,-.03,0,z-.12,z+.12,'sw_cream','n') for z in((4.05,8.55,13.05) if i==0 else (3.95,5.35,8.4,9.85,12.95))]
                if i==1:
                    for u in(1.6,7.6):
                        for z in(5.75,10.2):[b.box(u+.1,u+4.5,.0,.06,z+1.65+.16*k,z+1.70+.16*k,'sw_black','n') for k in range(5)]
    cap(b,Wg,ZW-1.3,ZW,CC,.10,.3,ZW-1.35);flat(b,Wg,ZW-1.3,'sw_roof');rail(b,[(31.9,-6.1,ZW),(35.7,-6.3,ZW),(35.9,6.7,ZW)],.45,'sw_red',2.2,.025,n=1)
    for p,r in((M[4],M[5]),(M[5],M[6]),(M[6],M[7]),(St[0],St[1]),(St[6],St[0]),(Wg[0],Wg[1]),(Wg[1],Wg[2]),(Wg[2],Wg[3]),(at(U1+0),at(U2)),(A,at(3))):
        with edge(b,p,r):L=math.dist(p,r);b.box(0,L,-.08,.0,0,.85,'sw_gran','b') if (p,r)!=(A,at(3)) else None
    with edge(b,at(2.9),A):b.box(0,1.8,-.08,0,0,.85,'sw_gran','b')
    # ---- the plant deck: ducts in rows, louvred houses, fans
    if lv>=0:
        for y in(-13.5,-8.5,1.5,7.5):
            x=-32
            while x<14:
                l=rng.uniform(6,13);b.box(x,min(x+l,15),y-.4,y+.4,ZT+.5,ZT+1.2,'steel','');feet(b,x,min(x+l,15),y-.4,y+.4,ZT,ZT+.5);x+=l+1.2
        for x in range(-31,14,5 if lv>0 else 12):b.box(x,x+.6,2,15,ZT+.6,ZT+1.1,'steel','');[b.box(x+.05,x+.55,y-.05,y+.05,ZT,ZT+.6,'pipe','bt') for y in(4.3,10.5,14.6)];cond(b,x+2.5,-11,ZT,2) if x%2 else b.cyl(.55,ZT,ZT+2.0,'steel',x+2.5,-3,10)
        b.box(-32,-27,-3,13,ZT,ZT+3.0,'sw_conc','b');b.box(-20,-15,3,7,ZT,ZT+2.8,'steel','b');b.box(18,24,-10,-3,ZT,ZT+2.6,'sw_conc','b');[b.box(27.0+.0,28.0,-8+3*j,-7+3*j,ZT,ZT+1.75,'steel','b') for j in range(2)];b.cyl(.14,ZT,ZT+3.2,'pipe',25.5,1.5,8)
        cond(b,33,1,ZW-1.3,2)
# ------------------------------------------------------------------ 学生文化活动中心 (蒙民伟楼)
def mmw(s):
    b,lv,rng=s.b,s.lv,s.rng;BR='sw_dred';CC='sw_conc';ZG,ZF=7.25,9.1;PL=.5;Z=8.0
    W=sty(cv=3,rh=(.72,),fr='sw_fr',rev=.2,half=.3,g=(('sw_gl1',4),('glass',3)))
    GX=19.05;YA,YB=-9.6,3.6;CA=(16.2,-12.75);NA=(21.4,6.4)
    A,T=(11.5,-11.5),(22.2,-22.6);LW=math.dist(A,T)
    # ---- brick body: L of flat two-storey wings round a light court
    B=[(-28.0,-28.1),(-14.8,-28.1),(-14.8,-6.6),(-4.6,-6.6),(-4.6,-11.5),(11.5,-11.5),(16.0,-11.5),(18.4,-9.2),(18.4,3.9),NA,(21.4,18.7),(-10.4,18.7),(-10.4,16.8),(-22.5,16.6),(-28.2,10.6)];CO=R(-3.4,9.0,.5,12.0)
    block(s,B,[4.2,3.8],BR,W,2.4,1.9,1.05,4.2,pz=1.1,cm=CC,holes=[CO],blank=(5,6,7,8),doors={11:(3,2,2.4)})
    # ---- mirror-glass front, deep concrete fascia with the cut corner
    P=[(CA[0]-2.6,CA[1]),CA,(GX+.45,YA),(GX+.45,YB),(NA[0]+.35,NA[1]),(NA[0]+.35,18.95)]
    GS_=[(on(CA,P[2],.0,-1.0),on(CA,P[2],4.9,-1.0),4,5),((GX,-8.65),(GX,YB),13,6),((GX,YB),NA,4,6)]
    for p,r,n,m_ in GS_:
        L=math.dist(p,r)
        with edge(b,p,r):
            if lv<0:Q(b,0,L,PL,ZG,'sw_mirror');continue
            H=(ZG-PL)/m_
            for i in range(n):
                for j in range(m_):Q(b,L*i/n,L*(i+1)/n,PL+H*j,PL+H*(j+1),'sw_mirror',rng.uniform(0,.008))
            for i in range(n+1):Q(b,L*i/n-.028,L*i/n+.028,PL,ZG,'sw_black',-.02) if lv<2 else b.box(L*i/n-.028,L*i/n+.028,-.03,.02,PL,ZG,'sw_black','nbt')
            for j in range(m_+1):Q(b,0,L,PL+H*j-.028,PL+H*j+.028,'sw_black',-.022) if lv<2 else b.box(0,L,-.032,.02,PL+H*j-.028,PL+H*j+.028,'sw_black','nwe')
    IN=[(CA[0]-2.6,CA[1]+1.4),(CA[0]-.6,CA[1]+1.4),(GX-1.0,YA+.3),(GX-1.0,YB),(NA[0]-1.6,NA[1]),(NA[0]-1.6,18.95)]
    for (p,r,p2,r2) in zip(P,P[1:],IN,IN[1:]):
        L=math.dist(p,r)
        b.face([(*p,ZG),(*r,ZG),(*r,ZF),(*p,ZF)],CC);b.face([(*r,ZG),(*p,ZG),(*p2,ZG),(*r2,ZG)],CC);b.face([(*p,ZF),(*r,ZF),(*r2,ZF),(*p2,ZF)],CC);b.face([(*r2,Z),(*p2,Z),(*p2,ZF),(*r2,ZF)],CC)
        if lv>0:
            with edge(b,p,r):
                n=max(1,int(L/2.05));[Q(b,L*j/n-.012,L*j/n+.012,ZG,ZF,'sw_concj',-.005) for j in range(1,n)]
    b.face([(*P[5],ZG),(*IN[5],ZG),(*IN[5],ZF),(*P[5],ZF)],CC);b.face([(*IN[0],ZG),(*P[0],ZG),(*P[0],ZF),(*IN[0],ZF)],CC)
    b.fill([(*p,Z+.02) for p in (IN[0],IN[1],IN[2],IN[3],(18.3,YB),(18.3,-9),(16,-11.4),(13.6,-11.4))],'sw_roof')
    rail(b,[(P[1][0]-.2,P[1][1]+.4,ZF),(P[2][0]-.3,P[2][1]+.1,ZF),(P[3][0]-.3,P[3][1],ZF),(P[4][0]-.3,P[4][1],ZF),(P[5][0]-.3,P[5][1],ZF)],.28,'sw_red',2.1,.025,n=1)
    # plinth terrace along the glass
    b.prism([(CA[0]-2,CA[1]-.3),(CA[0]+.2,CA[1]-.3),(GX+1.2,YA-.4),(GX+1.2,-2.2),(24.6,-2.2),(24.6,8.0),(18,8.0),(18,-9),(14,-11)],0,PL,'sw_gran');b.push(Matrix.Translation((24.6,0,0))@Matrix.Rotation(math.pi/2,4,'Z'));steps(b,-2.2,8.0,0,PL);b.pop()
    # concrete column with cross arms at the cut corner
    d=45
    with b.at(CA[0]+.55,CA[1]+.15,0,d):
        b.box(-.30,.30,-.30,.30,0,ZG+.1,CC,'bt');b.box(-1.35,1.5,-.36,.36,ZG-.05-.0,ZG+.75,CC,'');b.box(-1.25,1.5,-.33,.33,3.35,4.15,CC,'')
    # ---- the blank wall that rises to the tip
    cw=1.25;V0=3.9;VE=LW+2.0;zt=lambda v:9.6+(13.2-9.6)*min(1,max(0,(LW-v))/LW)   # v runs from the tip along the wall to the building
    with edge(b,T,A):
        wt=.45;Cp=lambda y,a,c:[(a,y,zt(a)-cw),(c,y,zt(c)-cw),(c,y,zt(c)),(a,y,zt(a))]
        b.face([(V0,0,0),(LW,0,0),(VE,0,0),(VE,0,zt(VE)-cw),(LW,0,zt(LW)-cw),(V0,0,zt(V0)-cw)],BR);b.face([(VE,wt,0),(V0,wt,0),(V0,wt,zt(V0)-cw),(LW,wt,zt(LW)-cw),(VE,wt,zt(VE)-cw)],BR);b.face([(V0,wt,0),(V0,0,0),(V0,0,zt(V0)-cw),(V0,wt,zt(V0)-cw)],BR)
        for a_,c_ in((V0-.05,LW),(LW,VE)):
            p,q=Cp(-.08,a_,c_),Cp(wt+.08,a_,c_);b.face(p,CC);b.face(q[::-1],CC);b.face([p[3],p[2],q[2],q[3]],CC);b.face([p[1],p[0],q[0],q[1]],CC)
            if a_<V0:b.face([q[0],p[0],p[3],q[3]],CC)
            else:b.face([p[1],q[1],q[2],p[2]],CC)
        if lv>0:
            for j in range(1,8):x=V0+(LW-V0)*j/8;Q(b,x-.012,x+.012,zt(x)-cw+.02,zt(x)-.02,'sw_concj',-.086)
            Q(b,V0,VE,2.25,2.65,'sw_stoned',-.004);n=int((VE-V0)/.13)
            if lv>1:[Q(b,V0+.13*i+.012,V0+.13*i+.118,2.265,2.635,BR,-.012) for i in range(n)]
            b.box(V0,VE,-.02,0,2.65,2.72,BR,'n')
        text(b,'樓偉民蒙',V0+2.5,-.0,2.90,.80,'sw_ink',XK,.09,1.12)
        # glazed slot, beam, lattice tower and the outer pier
        S0,S1=1.75,V0-.05;zb=7.1
        if lv>=0:curtain(b,S0,S1,.35,zb,2,7,.5,'sw_blue','sw_black',.09,.07,lv=lv)
        else:Q(b,S0,S1,0,zb,'glass',.5)
        b.box(S0-.05,S1+.05,-.1,.7,0,.35,'sw_gran','b');b.box(S0-.1,S1+1.0,-.75,.5,zb,zb+1.15,CC,'')
        x0,x1=0,S0;za=zt(0)-.7;b.box(x0,x1,-.35,3.4,0,za,BR,'bt');b.box(x0-.06,x1+.06,-.42,3.46,za,za+.75,CC,'')
        # black steel lattice above the beam
        X=(S0+.12,(S0+S1)/2,S1-.12);Y=(-.55,.35);zs=[zb+1.15+.92*k for k in range(10)];zq=zs[-1]
        for x in X:
            for y in Y:b.box(x-.055,x+.055,y-.055,y+.055,zb+1.1,zq+.3,'sw_black','b') if lv>=0 or x!=X[1] else None
        for i,z in enumerate(zs if lv>=0 else zs[::4]):
            for y in Y:b.box(X[0],X[2],y-.04,y+.04,z-.04,z+.04,'sw_black','we')
            for x in X:b.box(x-.04,x+.04,Y[0],Y[1],z-.04,z+.04,'sw_black','sn')
        if lv>0:
            for z0,z1 in zip(zs,zs[1:]):b.tube((X[0],Y[0],z0),(X[2],Y[0],z1),.028,'sw_black',4)
    # wedge behind it with flat roof at the upper level
    n_=(-(T[1]-A[1])/LW,(T[0]-A[0])/LW);n_=(-n_[0],-n_[1]);WQ=[A,(13.4,-22.9),(21.6,-22.9)];
    for p,r in((WQ[0],WQ[1]),(WQ[1],WQ[2])):
        with edge(b,p,r):L=math.dist(p,r);wl(b,0,L,0,9.2,BR,[(L*(j+.5)/2-1.1,L*(j+.5)/2+1.1,z,z+1.9,W) for j in range(2) for z in(1.1,5.2)],lv,rng);b.box(0,L,-.06,.3,9.2,10.1,CC,'b')
    b.fill([(*p,9.4) for p in WQ],'sw_roof')
    with edge(b,T,A):Q(b,.4,V0+.1,0,9.2,BR,.72);Q(b,.4,V0+.1,9.2,10.1,CC,.72)
    # ---- entrance porch: black steel frame with little glass pyramids
    px0,px1,py0,py1=GX+.1,24.2,-1.9,7.4
    if lv>=0:
        for x in(px1,px1-2.6):
            for k in range(4):
                y=py0+(py1-py0)*k/3
                if x<px1 and 0:continue
                b.box(x-.11,x+.11,y-.11,y+.11,PL,3.95,'sw_black','b');[b.tube((x,y,3.0),(x+dx,y+dy,3.95),.05,'sw_black',4) for dx,dy in((.6,0),(-.6,0),(0,.6),(0,-.6))] if lv>1 and 0 else None
        for z in(3.95,4.85):
            for x in(px0,px1-2.6,px1):b.box(x-.08,x+.08,py0-.1,py1+.1,z-.08,z+.08,'sw_black','')
            for k in range(7 if z<4 else 4):y=py0+(py1-py0)*k/(6 if z<4 else 3);b.box(px0,px1+.1,y-.07,y+.07,z-.07,z+.07,'sw_black','')
        for x in(px1-2.6,px1):
            for k in range(7):y=py0+(py1-py0)*k/6;b.box(x-.06,x+.06,y-.06,y+.06,3.95,4.85,'sw_black','bt')
        for i in range(2):
            for k in range(3):
                xa,xb=(px0,px1-2.6) if i==0 else (px1-2.6,px1);w=(py1-py0)/3;y=py0+w*k;q=[(xa+.1,y+.1,4.05),(xb-.1,y+.1,4.05),(xb-.1,y+w-.1,4.05),(xa+.1,y+w-.1,4.05)];h=((xa+xb)/2,y+w/2,4.75);[b.face([q[j],q[(j+1)%4],h],'sw_blue2') for j in range(4)];b.face(q[::-1],'sw_mesh')
        b.box(px0+.1,21.6,py0+.4,py1,3.45,3.8,'sw_concw','');b.lathe([(.42,PL),(.42,3.5)],BR,20 if lv>0 else 8,20.8,1.0,smooth=True)
        with fr(b,'e',GX-.02):leafdoor(b,1.2,4.6-1.1,PL,3.0,-.12,'sw_black',4)
    else:b.box(px0,px1,py0,py1,3.9,4.85,'sw_black','')
    # ---- back parts: sunk terrace, concrete beam grid, salmon-roofed hall, light-court walls (roof plan from the satellite)
    b.face([(-15,-24.4,.35),(12.9,-24.4,.35),(12.9,-11.6,.35),(-15,-11.6,.35)],'sw_pave');gx=[-4.2+2.85*i for i in range(7)];gy=[-23.7,-17.7,-11.7]
    for x in gx:
        b.box(x-.16,x+.16,gy[0]-.2,gy[2],6.6,7.2,'sw_concw','')
        if lv>=0:[b.box(x-.2,x+.2,y-.2,y+.2,.3,6.6,'sw_concw','bt') for y in gy[:2]]
    for y in gy:b.box(gx[0]-.2,gx[-1]+.2,y-.16,y+.16,6.62,7.22,'sw_concw','')
    S=R(-15.5,-4.4,-24.6,-17.0)
    for p,r,L in edges(S):
        with edge(b,p,r):n=int(L/3.6);wl(b,0,L,0,7.4,BR,[(L*(j+.5)/n-1.0,L*(j+.5)/n+1.0,z,z+1.9,W) for j in range(n) for z in(1.1,4.7)],lv,rng)
    eave(b,S,7.4,.35,.06,CC,.2);roof(b,[Pitch(S,7.379,.06,None,.35)],'sw_salmon',.12,'sw_salmon');b.box(-22.2,-15.9,-23.2,-17.6,Z,Z+1.1,'alu_grey','b');b.box(-11.6,-5.4,-13.6,-10.8,.35,3.2,'sw_white','b')
    if lv>=0:
        b.box(3.5,5.2,14.2,16.4,Z,Z+1.8,CC,'b');cond(b,-4,15.5,Z,2,1.5);cond(b,-20,-2,Z,2);vents(b,[(-24,y) for y in(0,-8,-16)],Z,.3)
# ------------------------------------------------------------------ 生物技术馆 (old foreign students' house): no photograph; form from the outline and the satellite
def bio(s):
    b,lv,rng=s.b,s.lv,s.rng;q=s.fp if area(s.fp)>0 else s.fp[::-1];W=sty(cv=3,rh=(.72,),fr='alu_white',rev=.16,sill='sw_concw',half=.4);E=edges(q);D={}
    big=sorted((i for i,(p,r,L) in enumerate(E) if (r[0]-p[0])/L>.9 and L>18),key=lambda i:-E[i][2])[:3]
    for i in big:D[i]=(E[i][2]/2,2.6,2.5)
    zt=block(s,q,[3.6,3.3,3.3],'sw_brick',W,1.8,1.6,1.0,3.6,pz=.75,cm='sw_concw',doors=D,band='sw_concw')
    if lv<0:return
    for i,(p,r,L) in enumerate(E):
        if L<14:continue
        for u in[L*(k+.5)/max(1,int(L/16)) for k in range(max(1,int(L/16)))]:x,y=on(p,r,u,-5.5);k=rng.randint(1,2);all(inside(q,x+dx,y+dy) for dx in(-.6,.6+1.2*(k-1)) for dy in(-.5,.5)) and cond(b,x,y,zt,k)
        if lv>0:
            with edge(b,p,r):[acu(b,.7+3.6*rng.randint(1,max(1,int(L/3.6)-1)),z,0) for z in(4.0,7.3,7.3) if L>18];b.tube((.35,-.08,.3),(.35,-.08,zt),.05,'pipe',6)
    xs=[p[0] for p in q];ys=[p[1] for p in q];n=0
    while n<4:
        x,y=rng.uniform(min(xs),max(xs)),rng.uniform(min(ys),max(ys))
        if all(inside(q,x+dx,y+dy) for dx in(-4,4) for dy in(-4,4)):b.box(x-2,x+2,y-1.5,y+1.5,zt,zt+2.6,'sw_brick','b');b.box(x-2.15,x+2.15,y-1.65,y+1.65,zt+2.6,zt+2.8,'sw_concw','');n+=1
# ------------------------------------------------------------------ small hipped house north-west of the gymnasium (inferred)
def hut(s):
    b,lv,rng=s.b,s.lv,s.rng;q=s.fp if area(s.fp)>0 else s.fp[::-1];W=sty(cv=3,rh=(.7,),fr='alu_white',rev=.14,sill='sw_concw');E=edges(q);d=max(range(len(E)),key=lambda i:(E[i][1][0]-E[i][0][0]))
    for i,(p,r,L) in enumerate(E):
        with edge(b,p,r):
            n=max(1,round(L/3.1));o=[]
            for j in range(n):
                c=L*(j+.5)/n
                if i==d and j==n//2:o.append((c-.8,c+.8,.3,2.6,None));Q(b,c-.8,c+.8,.3,2.6,'glass',.18);lv>=0 and leafdoor(b,c-.8,c+.8,.3,2.6,.16,'wood_dark',2);[b.face(f,'sw_old') for f in([(c-.8,0,.3),(c-.8,.18,.3),(c-.8,.18,2.6),(c-.8,0,2.6)],[(c+.8,0,2.6),(c+.8,.18,2.6),(c+.8,.18,.3),(c+.8,0,.3)],[(c-.8,0,2.6),(c-.8,.18,2.6),(c+.8,.18,2.6),(c+.8,0,2.6)],[(c-.8,0,.3),(c+.8,0,.3),(c+.8,.18,.3),(c-.8,.18,.3)])];steps(b,c-1.2,c+1.2,0,.3)
                else:o.append((c-.75,c+.75,1.15,2.65,W))
            wl(b,0,L,0,3.5,'sw_old',o,lv,rng);b.box(0,L,-.06,0,0,.4,'sw_gran','nb') if i!=d else None
    eave(b,q,3.5,.5,.5,'wood_dark');roof(b,[Pitch(q,3.25,.5,None,.5)],'sw_tile',.10,'sw_stoned')
#@@
from b_mengmw import mmw                                       # 蒙民伟楼, rebuilt from photographs (blender/b_mengmw.py)
from b_likelou import likelou,observatory,extra                 # 理科楼 with its court and 天文台, rebuilt from photographs (blender/b_likelou.py)
SPEC={226623363:gym,20710857:likelou,1070554922:observatory,226666846:life,226667035:medical,757329008:zyt,80341746:mmw,255748953:bio,1178530410:hut}
build=zone(SPEC,extra)
