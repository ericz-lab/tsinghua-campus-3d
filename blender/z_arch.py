"""Zone "arch": 建筑馆 + 新馆 + 报告厅, 逸夫技术科学楼, 环境节能楼 SIEEB, 建筑设计中心 (伍舜德楼), piers of the 主校门.
Plan: OSM outlines and satellite; fronts: the photos in ref/bld_axis and ref/z_arch. All coordinates are in the building frame (see zkit)."""
from zkit import *
PLAIN.update(z_tile=((.60,.59,.55),.38,0),z_joint=((.27,.265,.25),.8,0),z_tile_g=((.45,.445,.42),.45,0),z_band_g=((.36,.365,.36),.5,0),z_silver=((.43,.455,.48),.38,.25),z_sjoint=((.15,.16,.17),.7,0),
  z_gran=((.148,.154,.148),.5,0),z_gran_a=((.158,.164,.158),.5,0),z_gran_b=((.138,.143,.138),.55,0),z_grand=((.075,.08,.08),.4,0),z_granj=((.08,.08,.075),.8,0),z_granw=((.27,.255,.225),.6,0),
  z_redtile=((.19,.075,.055),.6,0),z_cream=((.62,.56,.43),.5,0),z_screen=((.17,.25,.24),.08,0),z_rglass=((.44,.44,.37),.25,0),z_navy=((.02,.035,.055),.07,0),z_mull=((.30,.27,.21),.5,.2),
  z_pink=((.43,.325,.255),.75,0),z_pinkj=((.09,.07,.055),.9,0),z_fin=((.47,.36,.28),.6,0),z_rough=((.50,.485,.44),.95,0),z_rough2=((.42,.41,.37),.95,0),z_colg=((.36,.355,.34),.45,0),z_soffit=((.42,.37,.32),.8,0),
  z_blue=((.022,.058,.30),.12,0),z_bluej=((.006,.012,.09),.4,0),z_wing=((.075,.095,.10),.08,0),z_glass=((.040,.074,.076),.05,0),z_sheet=((.20,.30,.335),.07,.35),z_pvb=((.17,.185,.19),.4,.4),z_blade=((.50,.57,.58),.18,.15),z_steel=((.40,.41,.40),.45,.35),
  z_spand=((.045,.075,.095),.12,0),z_fascia=((.33,.34,.335),.45,.2),z_pv=((.16,.175,.20),.2,.2),z_grate=((.16,.15,.13),.8,0),z_ivy=((.075,.16,.025),.8,0),z_ivy2=((.13,.22,.04),.8,0),z_orange=((.42,.16,.03),.5,0),z_blind=((.34,.27,.17),.7,0),
  z_slab=((.405,.34,.295),.7,0),z_slab_b=((.365,.303,.26),.75,0),z_slab_c=((.43,.365,.32),.7,0),z_slabj=((.16,.12,.095),.9,0),z_led=((.75,.03,.03),.5,0),z_metalroof=((.42,.47,.48),.35,.3),z_white=((.68,.68,.65),.5,0),
  z_gate=((.42,.375,.32),.8,0),z_gate_b=((.38,.34,.29),.8,0),z_gatej=((.11,.095,.08),.9,0),z_deck=((.50,.38,.27),.8,0))
# ------------------------------------------------------------------ helpers
import glob
def _font(n,alt='/System/Library/Fonts/Hiragino Sans GB.ttc'):
    L=sorted(glob.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{n}.ttc'));return L[0] if L else alt
XK,KA,HEI=_font('Xingkai'),_font('Kaiti'),'/System/Library/Fonts/Hiragino Sans GB.ttc'
def w(xc,z,ww,h,k='w',**kw):return dict(x0=xc-ww/2,x1=xc+ww/2,z0=z,z1=z+h,k=k,**kw)
def rwall(b,x0,x1,z0,z1,m,ops=(),dz=None,dx=None,jm='z_joint',jw=.022,stag=.5,y=0,zr=None,rng=None):
    """wall facing -y with openings, cut into real courses (joints are own faces, nothing overlaps). m may be a list of tints. zr = height where the courses start"""
    ms=m if isinstance(m,(list,tuple)) else [m];m=ms[0];rg=rng or random.Random(7)
    if LV<0:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m);return
    zr=z0 if zr is None else zr;Z={z0,z1};J=[]
    for o in ops:Z|={max(z0,min(z1,o['z0'])),max(z0,min(z1,o['z1']))}
    if dz and LV>0:
        z=zr
        while z<z1-.04:
            if z>z0+.04:J.append(z);Z|={z,z+jw}
            z+=dz
    Z=sorted(Z)
    for a,c in zip(Z,Z[1:]):
        if c-a<1e-4:continue
        mid=(a+c)/2;x=x0;S=[]
        for o in sorted([o for o in ops if o['z0']<mid<o['z1']],key=lambda o:o['x0']):
            if o['x0']>x+1e-4:S.append((x,o['x0']))
            x=max(x,o['x1'])
        if x<x1-1e-4:S.append((x,x1))
        isj=any(z<mid<z+jw for z in J);row=int((mid-zr)//dz) if dz else 0
        for u,v in S:
            if isj:b.face([(u,y,a),(v,y,a),(v,y,c),(u,y,c)],jm);continue
            if dx and LV>1:
                k=math.ceil((u-x0)/dx-1);p=u
                while True:
                    q=x0+(k+(row%2)*stag)*dx;k+=1
                    if q<=p+.03:continue
                    if q>=v-.03:break
                    b.face([(p,y,a),(q,y,a),(q,y,c),(p,y,c)],rg.choice(ms));b.face([(q,y,a),(q+jw*.8,y,a),(q+jw*.8,y,c),(q,y,c)],jm);p=q+jw*.8
                b.face([(p,y,a),(v,y,a),(v,y,c),(p,y,c)],rg.choice(ms))
            else:b.face([(u,y,a),(v,y,a),(v,y,c),(u,y,c)],m)
_ST={}
def paint(b,o,m,rng,y=0):
    """what stands in an opening"""
    m=m[0] if isinstance(m,(list,tuple)) else m;x0,x1,z0,z1,k=o['x0'],o['x1'],o['z0'],o['z1'],o['k'];gl=o.get('glass','glass')
    if LV<0:
        b.face([(x0,y-.06,z0),(x1,y-.06,z0),(x1,y-.06,z1),(x0,y-.06,z1)],o.get('bm','grille') if k=='v' else gl)
        return
    r=y+o.get('rev',.2);rm=o.get('rm',m)
    b.face([(x0,y,z0),(x0,r,z0),(x0,r,z1),(x0,y,z1)],rm);b.face([(x1,r,z0),(x1,y,z0),(x1,y,z1),(x1,r,z1)],rm);b.face([(x0,y,z1),(x0,r,z1),(x1,r,z1),(x1,y,z1)],rm);b.face([(x0,y,z0),(x1,y,z0),(x1,r,z0),(x0,r,z0)],rm)
    if k=='v':b.face([(x0,r,z0),(x1,r,z0),(x1,r,z1),(x0,r,z1)],o.get('bm','grille'))
    elif k=='g':curtain(b,x0,x1,z0,z1,o.get('nx',max(1,round((x1-x0)/1.5))),o.get('nz',1),r,gl,o.get('fr','alu_grey'),.05,.07)
    else:
        c=o.get('cols',2);S=dict(fw=.06,fr=o.get('fr','frame_dark'),cols=c,rows=o.get('rows',2),curt=o.get('curt',.2));pane(b,x0,x1,z0,z1,r-.06,S,LV,rng)
    if LV<1:return
    if o.get('sill'):b.box(x0-.06,x1+.06,y-.08,y+.02,z0-.1,z0,o['sill'],'n')
    if o.get('hood'):
        e,h,d,hm=o['hood'];b.box(x0-e,x1+e,y-d,y,z1,z1+h,hm,'n')
    if o.get('shade'):zz=z0+(z1-z0)*.56;b.box(x0-.05,x1+.05,y-.55,r-.05,zz-.06,zz+.06,o['shade'],'n')
    if rng.random()<o.get('ac',0):
        x=x0+.45+rng.random()*max(.05,x1-x0-.9);q=z0-.75;b.box(x-.4,x+.4,y-.4,y-.02,q,q+.55,'acbox','');b.face([(x-.1+.2*math.cos(t*math.pi/4),y-.404,q+.28+.2*math.sin(t*math.pi/4)) for t in range(8)],'grille')
def grid(L,n,ww,h,zs,mg=1.2,**kw):
    bw=(L-2*mg)/n;return [w(mg+bw*(i+.5),z,ww,h,**kw) for z in zs for i in range(n)]
def block(s,q,z0,z1,m,ops={},dz=None,dx=None,jm='z_joint',roofm='roof_mid',ph=.9,cop='z_white',skip=(),jw=.022,stag=.5,zr=None,cap=True):
    """prism with coursed walls, openings by edge number (rectangles: 0 S, 1 E, 2 N, 3 W), roof and parapet"""
    b=s.b;q=R(*q) if not isinstance(q[0],tuple) else q
    for i,(p,r,L) in enumerate(edges(q)):
        if i in skip:continue
        with edge(b,p,r):
            O=ops.get(i,[]);rwall(b,0,L,z0,z1,m,O,dz,dx,jm,jw,stag,0,zr,s.rng)
            for o in O:paint(b,o,m,s.rng)
    if not cap:return
    if LV<0 or not ph:b.fill([(*p,z1) for p in q],roofm);return
    b.fill([(*p,z1-ph) for p in q],roofm);b.sweep(q,[(0,z1),(.05,z1),(.05,z1+.1),(-.28,z1+.1),(-.28,z1-ph)],cop,True)
class mirrored:
    """with mirrored(b,axis,c): everything is reflected at x=c or y=c, faces stay outwards"""
    def __init__(s,b,ax,c):s.b=b;s.M=Matrix.Translation((2*c,0,0) if ax=='x' else (0,2*c,0))@Matrix.Diagonal((-1,1,1,1) if ax=='x' else (1,-1,1,1))
    def __enter__(s):
        b=s.b;b.push(s.M);f=type(b).face;s.old=b.__dict__.get('face');b.face=lambda pts,m,uv=None,smooth=False:f(b,list(pts)[::-1],m,uv[::-1] if uv else None,smooth);return b
    def __exit__(s,*a):
        s.b.pop();del s.b.__dict__['face']
        if s.old:s.b.face=s.old
def sheet(b,q,m,t=.02,m2=None):
    """closed plate: q is its front (anticlockwise from outside), the back lies t behind it"""
    a,c,d=(V(q[i]) for i in(0,1,2));n=(c-a).cross(d-a).normalized()*t;u=[tuple(V(x)-n) for x in q];b.face(q,m);b.face(u[::-1],m2 or m)
    for i in range(len(q)):j=(i+1)%len(q);b.face([u[i],u[j],q[j],q[i]],m2 or m)
def quad2(b,q,m,m2=None):sheet(b,q,m,.02,m2)
def gbox(b,x0,x1,y0,y1,z0,z1,m,dz=.6,dx=.9,jm='z_granj',skip='bt',zr=0,rng=None):
    """box with stone joints on its four sides"""
    for k,(a,c,r,L) in dict(s=(x0,y0,0,x1-x0),e=(x1,y0,90,y1-y0),n=(x1,y1,180,x1-x0),w=(x0,y1,-90,y1-y0)).items():
        if k in skip:continue
        with b.at(a,c,0,r):rwall(b,0,L,z0,z1,m,(),dz,dx,jm,.015,0,0,zr,rng)
    mm=m[0] if isinstance(m,(list,tuple)) else m;b.box(x0,x1,y0,y1,z0,z1,mm,'snew'+('b' if 'b' in skip else '')+('t' if 't' in skip else ''))
def steps(b,x0,x1,y,z0,z1,n,t=.32,m='granite'):
    """flight descending towards -y from the edge y"""
    r=(z1-z0)/n
    if LV<0:b.face([(x0,y-n*t,z0),(x1,y-n*t,z0),(x1,y,z1),(x0,y,z1)],m);return
    for i in range(n-1):
        yy=y-(n-1-i)*t;zz=z0+r*(i+1);b.face([(x0,yy,zz-r),(x1,yy,zz-r),(x1,yy,zz-.035),(x0,yy,zz-.035)],'z_riser');b.box(x0,x1,yy-.03,yy,zz-.035,zz,m,'nt');b.face([(x0,yy-.03,zz),(x1,yy-.03,zz),(x1,yy+t if i<n-2 else y,zz),(x0,yy+t if i<n-2 else y,zz)],m)
        b.box(x0,x1,yy,y,zz-r,zz,m,'nbst')
def dish(b,x,y,z,r):
    b.lathe([(.12,z),(.12,z+r*1.25-.03)],'steel',8,x,y)
    b.push(Matrix.Translation((x,y,z+r*1.25))@Matrix.Rotation(math.radians(48),4,'X'));P=[(r*t,r*.32*t*t) for t in(0,.35,.65,.88,1)];n=20 if LV>1 else 12
    b.lathe([(a,c-.03) for a,c in P]+[(a,c) for a,c in P[::-1]],'z_white',n);b.tube((0,0,0),(0,0,r*.75),.03,'steel',5);b.pop()
# ------------------------------------------------------------------ 建筑馆 (梁銶琚楼)
GR=['z_gran','z_gran','z_gran_a','z_gran_b']
def arch_low(s):
    """north-west tower block, 4 storeys; its inner corner is cut away at the ground floor over one round column"""
    b=s.b;T=dict(dz=.35,dx=1.0);Q=[(-47.1,21.6),(-36,21.6),(-36,33.1),(-47.6,33.1),(-47.6,30.9),(-47.1,30.9)];G=[(-43.5,21.6),(-36,21.6),(-36,33.1),(-47.6,33.1),(-47.6,30.9),(-47.1,30.9),(-47.1,26.6),(-43.5,26.6)];zs=3.85
    K=dict(fr='alu_grey',curt=.35)
    sn=[w(x,z,ww,1.85,ac=.5,**K) for z in(5.0,8.6,12.2) for x,ww in((3.4,1.5),(7.6,1.15),(9.3,1.15))];nn=[w(x,z,1.15,1.95,cols=2,rows=2,**K) for z in(5.0,8.6,12.2) for x in(4.7,6.7)]
    ww=[w(1.85,z,1.3,1.75,cols=2,rows=2,**K) for z in(5.0,8.6,12.2)]
    block(s,G,0,zs,'z_tile',{2:[w(x,1.1,1.15,1.95,cols=2,rows=2,**K) for x in(4.7,6.7)],0:[w(3,1.0,1.4,1.9,**K)],7:[w(1.8,1.1,1.2,1.8,**K)]},cap=False,**T)
    block(s,Q,zs,15.75,'z_tile',{0:sn,2:nn,5:ww},zr=0,**T)
    b.face([(-47.1,26.6,zs),(-43.5,26.6,zs),(-43.5,21.6,zs),(-47.1,21.6,zs)],'z_white');b.cyl(.42,0,zs,'z_white',-46.6,22.1,20,False)
    if LV<0:return
    with edge(b,Q[5],Q[0]):
        for z in(6.75,10.35,13.95):
            b.box(0,2.5,-.5,0,z,z+.8,'z_tile','n')
            if LV>0:
                b.box(-.0,2.62,-.62,0,z-.07,z,'z_joint','n')
                for k in(1,2):b.box(0,2.5,-.504,-.5,z+.27*k,z+.27*k+.02,'z_joint','nbt')
    for y in(23.4,24.6):b.box(-43.85,-43.5,y-.42,y+.42,2.3,2.9,'acbox','e')
def arch_box(s):
    b=s.b;block(s,(-35.8,-21,17.6,24.7),18.4,23,'z_tile',{2:[w(3,19.6,1.2,1.6)]},dz=.35,dx=1.0,ph=.4);b.cyl(.07,18.6,22.6,'z_white',-35.95,20.2,6)
    if LV>0:b.tube((-34.5,24.4,23),(-34.5,24.4,31),.05,'steel',6,.02)
def arch_portal(s):
    """free-standing grey granite portal; frame x runs from north to south, -y to the west"""
    b=s.b;b.push(Matrix.Diagonal((1,1,1.045,1)))
    with b.at(-49.3,8.3,0,-90):
        W=21.;D=4.2;zs,zn,zb,zt=3.9,5.1,6.9,9.3;K=dict(zr=.9);a,c=3.4,17.6
        for x in(0,19.5):gbox(b,x,x+1.5,0,D,.9,zb,GR,**K)
        # front plane: beam + hanging box with two corner windows
        rwall(b,0,W,zb,zt,GR,(),.6,.9,'z_granj',.015,0,0,.9)
        O=[w(a+.72,zn,1.2,zb-zn,rev=.75,fr='z_mull',cols=2,rows=2,rm='z_gran'),w(c-.72,zn,1.2,zb-zn,rev=.75,fr='z_mull',cols=2,rows=2,rm='z_gran')]
        rwall(b,a,c,zs,zb,GR,O,.6,.9,'z_granj',.015,0,0,.9)
        for o in O:paint(b,o,'z_gran',s.rng)
        for x,r,d in((a,-90,1),(c,90,-1)):
            with b.at(x,6.2 if d>0 else 0,0,r):
                o=w(3.2 if d>0 else 3.0,zn,1.4,zb-zn,fr='z_mull');rwall(b,0,6.2,zs,zb,GR,[o],.6,.9,'z_granj',.015,0,0,.9);paint(b,o,'z_gran',s.rng)
        b.face([(a,6.2,zs),(c,6.2,zs),(c,0,zs),(a,0,zs)],'z_granw')
        b.face([(a,D,zb),(c,D,zb),(c,6.2,zb),(a,6.2,zb)],'z_gran')
        for u,v in((1.5,a),(c,19.5)):b.face([(u,D,zb),(v,D,zb),(v,0,zb),(u,0,zb)],'z_granw')
        with b.at(W,0,0,90):rwall(b,0,D,zb,zt,GR,(),.6,.9,'z_granj',.015,0,0,.9)
        with b.at(0,D,0,-90):rwall(b,0,D,zb,zt,GR,(),.6,.9,'z_granj',.015,0,0,.9)
        with b.at(W,D,0,180):rwall(b,0,W,zb,zt,GR,(),.6,.9,'z_granj',.015,0,0,.9)
        g=[(7,zt),(14,zt),(14,zt+.45),(10.5,zt+1.35),(7,zt+.45)] # gable block
        b.face([(0,0,zt),(7,0,zt),(7,D,zt),(0,D,zt)],'z_gran');b.face([(14,0,zt),(W,0,zt),(W,D,zt),(14,D,zt)],'z_gran')
        b.face([(x,0,z) for x,z in g],'z_gran');b.face([(x,D,z) for x,z in g[::-1]],'z_gran')
        for p,q in zip(g[1:],g[2:]+g[:1]):b.face([(p[0],0,p[1]),(p[0],D,p[1]),(q[0],D,q[1]),(q[0],0,q[1])],'z_gran')
        if LV>0:
            for z in(zt+.012,zt+.6):b.box(7 if z<zt+.4 else 7.65,14 if z<zt+.4 else 13.35,-.004,.0,z,z+.015,'z_granj','n')
            for x in(8.2,9.1,10.,10.9,11.8,12.7):b.box(x,x+.015,-.004,0,zt,zt+.45+.9*(1-abs(x-10.5)/3.5)-.02,'z_granj','nbt')
        b.box(8.25,12.75,-.05,0,7.55,8.75,'z_cream','n')
        for x0,x1 in((8.25,9.95),(10.2,10.8),(11.05,12.75)):b.box(x0,x1,-.012,0,8.95,9.75,'z_grand','n')
        for x0 in(6.9,13.5):b.box(x0,x0+.6,-.012,0,7.3,9.1,'z_grand','n')
        if LV>0:
            for x,t in((9.35,'館'),(10.55,'築'),(11.75,'建')):text(b,t,x,-.05,7.82,.72,'ink',XK,.02)
            hx=[(1*math.cos(math.radians(30+60*i)),math.sin(math.radians(30+60*i))) for i in range(6)];b.box(9.6,11.4,-.03,0,4.85,6.65,'z_gran_a','n')
            for i in range(6): # emblem: open hexagon of folded bars
                if i==4:continue
                p,q=hx[i],hx[(i+1)%6];o=[(p[0]*.78,p[1]*.78),(q[0]*.78,q[1]*.78),(q[0]*.52,q[1]*.52),(p[0]*.52,p[1]*.52)];b.xz([(10.5+x,5.75+z) for x,z in o][::-1] if area(o)<0 else [(10.5+x,5.75+z) for x,z in o],-.12,-.03,'z_granw')
        for x in(a+.2,5.9,14.2,c-1.1):gbox(b,x,x+.9,.5,1.4,.9,zs,['z_granw'],.75,None,'z_granj',zr=.9)
        # porch, steps, cheeks
        b.box(-1.2,W+1.2,-1.4,6.2,0,.9,'z_granw','b' if LV>1 else 'b');b.face([(-1.,-1.2,.905),(W+1.,-1.2,.905),(W+1.,6.2,.905),(-1.,6.2,.905)],'z_redtile')
        steps(b,4.2,13.2,-1.4,0,.9,6,.33,'z_granw')
        b.box(13.2,W+1.2,-3.2,-1.4,0,.82,'z_granw','bn');b.box(3.3,4.2,-3.2,-1.4,0,.82,'z_granw','bn')
        # back wall of the porch
        y=6.2;O=[w(10.5,.905,6.6,2.95,'g',nx=6,nz=2,fr='bronze',glass='glass',rev=.12)]
        rwall(b,a,c,.905,zs,['z_granw'],O,.75,None,'z_granj',.015,0,y);paint(b,O[0],'z_granw',s.rng,y)
        if LV>0:
            b.box(15.0,16.4,y-.04,y,1.9,2.5,'z_cream','n');text(b,'梁銶琚樓',15.7,y-.04,2.08,.24,'ink',KA,.01)
            for x in(9.0,9.7):b.box(x,x+.5,y-.03,y+.04,2.2,2.6,'gold','n')
    b.pop()
def f_arch(s):
    b=s.b;b.push(Matrix.Diagonal((1,1,1.1,1))) # camera fit of the 2021 photo: storeys are 4.0 m, not 3.6
    T=dict(dz=.35,dx=1.0);H=19.5;zf=[1.1,4.9,8.6,12.3,15.8];K=dict(fr='alu_grey',curt=.3)
    N=(-36,15.6,17.2,35.2);S=(-36,38,-40.6,-21.8)
    U=dict(dz=.35,dx=None)
    # north face: nearly blank, shadow grooves, windows only at its east end (清華大學主樓前廣場.jpg)
    block(s,N,0,H,'z_tile',{2:[o for o in grid(51.6,13,1.6,1.9,zf,1.5,ac=.25,**K) if o['x0']<14 and o['z0']>4],0:grid(51.6,13,1.6,1.9,zf,1.5,ac=.3,**K)[13:],1:grid(18,4,1.6,1.9,zf,1.5,**K)},**U)
    block(s,S,0,H,'z_tile',{0:grid(74,18,2.4,1.9,zf,1.5,cols=3,ac=.2,**K),2:grid(74,18,1.6,1.9,zf,1.5,ac=.3,**K),1:grid(18.8,4,1.6,1.9,zf[3:],1.5,**K)},**U)
    if LV>=0:
        with b.at(15.6,35.2,0,180):
            for i in range(9):x=16.4+4.1*i;b.box(x,x+.24,-.012,0,1.2,18.4,'alu_grey','n')
    if LV>=0: # sun ledges of the south front (white line on the satellite)
        for i in range(9):b.box(-35+8.2*i,-35+8.2*i+7.4,-41.5,-40.6,18.0,18.18,'z_white','n')
    for sg in(0,1):
        if sg:
            with mirrored(b,'y',-2.3):arch_low(s);arch_box(s);arch_mid(s)
        else:arch_low(s);arch_box(s);arch_mid(s)
    # middle: white wall, ribbon with two slots, sloping glass roof
    x0,zw,xr,zr=-29.5,15.2,-21.8,18.7;p=25/15
    with b.at(x0,10.2,0,-90):
        G=lambda i,j,z,nz:dict(x0=p*i,x1=p*j,z0=z,z1=zw,k='g',nx=j-i,nz=nz,glass='z_ribbon',fr='alu_dark',rev=.07)
        O=[G(0,4,13.4,1),G(4,5,11.7,2),G(5,10,14.2,1),G(10,11,11.7,2),G(11,15,13.4,1)];rwall(b,0,25,0,zw,'z_tile',O+[w(2,10,.6,1.1,fr='alu_grey',cols=1,rows=1)],.35,1.0,zr=0)
        for o in O+[w(2,10,.6,1.1,fr='alu_grey',cols=1,rows=1)]:paint(b,o,'z_tile',s.rng)
        d=xr-x0;sl=lambda t,e=0:(t*d-.25,zw+.1+(zr-zw)*t+e)
        A,C=sl(0),sl(1);b.face([(0,A[0],A[1]),(25,A[0],A[1]),(25,C[0],C[1]),(0,C[0],C[1])],'z_rglass');b.face([(0,A[0],A[1]-.18),(0,.02,A[1]-.18),(25,.02,A[1]-.18),(25,A[0],A[1]-.18)][::1],'alu_grey');b.face([(0,A[0],A[1]-.18),(25,A[0],A[1]-.18),(25,A[0],A[1]),(0,A[0],A[1])],'alu_grey')
        if LV>0:
            for i in range(16):x=p*i;b.face([(x-.04,A[0]-.01,A[1]+.03),(x+.04,A[0]-.01,A[1]+.03),(x+.04,C[0],C[1]+.03),(x-.04,C[0],C[1]+.03)],'alu_grey')
            for t in(.25,.5,.75):P,Q=sl(t-.006),sl(t+.006);b.face([(0,P[0],P[1]+.035),(25,P[0],P[1]+.035),(25,Q[0],Q[1]+.035),(0,Q[0],Q[1]+.035)],'alu_grey')
        b.face([(25,C[0],0),(0,C[0],0),(0,C[0],C[1]),(25,C[0],C[1])],'z_tile')
        for x,q in((0,1),(25,-1)):b.face([(x,C[0],zw-.1),(x,.02,zw-.1),(x,.02,A[1]),(x,C[0],C[1])][::q],'z_tile')      # gable ends under the glass roof
    b.box(-21.6,-16.9,-14.5,10,0,16.2,'z_tile','bw');block(s,(-17,-6.4,-16.5,13.5),0,17,'z_tile',{1:grid(30,7,2.4,1.9,zf[:4],1.2,cols=3,**K),2:grid(10.6,2,1.6,1.9,zf[:4]),0:grid(10.6,2,1.6,1.9,zf[:4])},**U)
    if LV>0:
        for i in range(8):b.box(-21.4,-17,-13.6+3.1*i,-13.3+3.1*i,16.5,16.7,'z_steel','')
    # hall behind the portal
    b.box(-43.1,-29.6,-20.5,15.9,0,8.0,'z_navy','bwe')
    for u,v in((15.9,2.2),(-6.8,-20.5)): # its front left and right of the porch: rough granite with diamonds, ribbon glazing
        with b.at(-43.1,u,0,-90):
            L=u-v;O=[dict(x0=.4,x1=L-.4,z0=2.0,z1=3.5,k='g',nx=6,glass='glass',fr='bronze',rev=.1),dict(x0=.4,x1=L-.4,z0=4.2,z1=7.7,k='g',nx=9,nz=2,glass='z_navy',fr='alu_dark',rev=.1)];rwall(b,0,L,0,8.0,['z_granw'],O,.5,.8,'z_granj',.02,.5)
            for o in O:paint(b,o,'z_granw',s.rng)
            if LV>0:
                for i in range(4):
                    x=L*(i+.5)/4
                    for r,m,e in((.62,'z_grand',.02),(.46,'z_gate',.035)):b.face([(x,-e,1.15-r),(x+r,-e,1.15),(x,-e,1.15+r),(x-r,-e,1.15)],m)
    b.box(-43.1,-43.05,-6.8,2.2,4,8,'z_gran','btnse')
    if LV>0:
        for i in range(8):b.box(-43,-29.6,-20.4+5.15*i,-20.25+5.15*i,8.0,8.12,'alu_grey','b')
    arch_portal(s)
    # tall antennas, dishes, solar rows, roof plant
    if LV>=0:
        for x,y,r in((-11.5,26.5,2.1),(-5.6,23.4,2.6),(-10,24.,.9),(1.9,25.4,1.0),(4.8,25.8,1.9),(9.2,25.3,2.3)):dish(b,x,y,18.6,r)
        for k,y in((0,-24.8),(1,-29.2)):
            for i in range(6):x=24.6+2.15*i;q=[(x,y-.9,19.0),(x+2.05,y-.9,19.0),(x+2.05,y+.9,20.0),(x,y+.9,20.0)];sheet(b,q,'solar',.05,'alu_grey');[b.box(u,u+.06,v-.03,v+.03,18.55,e,'alu_grey','bt') for u in(x+.3,x+1.7) for v,e in((y-.8,19.03),(y+.8,19.92))]
        s.clutter(R(-20,24,-39,-24),18.6,9);b.box(12,12.6,-24,-23.4,18.6,20,'conc','b')
    # east wing: silver panels, terrace with pergola on the roof, vent cowls; low blue-roofed shed at its north foot
    P=dict(dz=1.15,dx=2.4,jm='z_sjoint',jw=.03,stag=0);wo=lambda L,n:[w(L/2+(i-(n-1)/2)*5.2,z,3.6,1.9,cols=4,rows=2,fr='alu_grey') for z in(4.6,8.2,11.8) for i in range(n)]
    block(s,(39,55.2,-40.3,-12.4),0,17.5,['z_silver'],{2:[w(5,4.9,3.4,2,cols=4,fr='alu_grey'),w(5,9.2,3.4,2,cols=4,fr='alu_grey')],1:wo(27.9,4),0:wo(16.2,2)},roofm='z_deck',**P)
    block(s,(46,54,-12.2,-6.2),0,3.2,'render_white',{2:[w(5,1.2,1.0,1.0),w(2.6,.05,1.1,2.4,'v')]},ph=0,roofm='paint_blue');b.box(45.7,54.3,-12.3,-5.8,3.2,3.4,'paint_blue','')
    if LV>=0:
        for i in range(4):b.box(42.5,54.4,-38+6.6*i,-37.7+6.6*i,18.6,18.9,'z_white','');[b.box(x+.03,x+.27,-37.97+6.6*i,-37.73+6.6*i,16.3,18.6,'z_white','bt') for x in(42.6,47.8,54)]
        for x in(42.6,47.8,54):b.box(x,x+.3,-38,-17.9,18.9,19.1,'z_white','')
        for x in(43.5,46.2):b.box(x-.6,x+.6,-14.6,-13.4,16.6,18.7,'z_silver','b');b.box(x-.95,x+.95,-14.95,-13.05,18.7,18.9,'z_silver','');b.box(x-.5,x+.5,-14.5,-13.5,18.9,19.3,'z_silver','b');b.box(x-.75,x+.75,-14.75,-13.25,19.3,19.45,'z_silver','')
    block(s,(38,39.1,-39,-22),0,16,'z_tile',ph=0);block(s,(15.6,20.1,19,33),0,7.8,'z_tile',{1:grid(14,3,1.6,1.8,[1.1,4.7],**K)},ph=.4);b.pop()
def arch_mid(s):
    """wall piece beside the sloping glass roof and the green glass screen between portal and tower block"""
    b=s.b;block(s,(-29.5,-21,10.2,17.7),0,17.2,'z_tile',{3:[w(4.2,12.9,.95,1.5,fr='alu_grey',cols=1,rows=2)]},dz=.35,dx=1.0,ph=.4)
    ya,yb,x=8.5,21.5,-46.4;L=yb-ya
    with b.at(x,yb,0,-90):
        for k,(u,v) in enumerate(((3.7,5.1),(5.1,6.3),(6.3,7.3),(7.3,8.3))):
            for i in range(9 if LV>0 else 1):
                n=9 if LV>0 else 1;c,d=L*i/n+.012,L*(i+1)/n-.012;sheet(b,[(c,0,u),(d,0,u),(d,0,v),(c,0,v)],f'z_scr{k}',.03)
        if LV<0:return
        for i in range(10):
            xx=L*i/9;b.box(xx-.03,xx+.03,.03,.09,3.5,8.3,'steel','')
            if LV>0:
                for z in(4.2,6.,7.8):b.box(xx-.07,xx+.07,-.03,.03,z-.05,z+.05,'steel','n')
        for i in range(4):
            xx=.6+(L-1.2)*i/3;b.tube((xx,.35,0),(xx,.35,8.1),.09,'z_steel',8);b.tube((xx,.4,3.6),(xx,3.2,7.9),.06,'z_steel',6)
            if i<3 and LV>0:b.tube((xx,.3,3.8),(xx+(L-1.2)/3,.3,8),.05,'z_steel',6)
        for i in range(7):xx=.5+(L-1)*i/6;b.box(xx-.1,xx+.1,.1,3.3,7.9,8.25,'z_steel','')
PLAIN.update({f'z_scr{k}':(c,.08,0) for k,c in enumerate(((.055,.085,.085),(.075,.115,.112),(.11,.165,.155),(.17,.25,.235)))});PLAIN['z_ribbon']=((.10,.145,.165),.08,0)
def f_new(s):
    b=s.b;zs=[1.0,5.0,9.0]
    block(s,(-7,16.1,-15.6,8.2),0,13.2,['z_silver'],{i:[dict(x0=1.2,x1=L-1.2,z0=z,z1=z+2.2,k='g',nx=int(L/1.5),nz=2,glass='glass_b',rev=.12) for z in zs] for i,L in((0,23.1),(1,23.8),(2,23.1),(3,23.8))},dz=1.2,dx=1.8,jm='z_sjoint',jw=.03,stag=0,roofm='roof_mid')
    b.box(-.2,8.6,-6.4,4.2,12.3,13.9,'z_silver','b');b.box(-.2,8.6,1.8,4.4,13.9,14.1,'grille','b')
    b.box(-10.7,-7,-14,6,0,3.6,'z_navy','be')
# ------------------------------------------------------------------ 报告厅: block with portico, quarter drum with fins, taller set-back wall to the north
def f_hall(s):
    b=s.b;K=dict(dz=1.75,dx=1.35,jm='z_pinkj',jw=.025,stag=0);M=['z_pink'];zp=1.3;zt=8.3;zd=11.9;xe=14.2;yn=2.6
    cx,cy,rr=-13.3,11.2,25.6 # drum centre near the north-west corner
    b.box(-13.6,17.6,-15.6,11.6,0,zp,'g_granite' if 'g_granite' in SIZE else 'granite','b')
    if LV>0:
        for i in range(12):y=-2+1.15*i;b.box(17.6,17.63,y,y+.02,0,zp-.12,'z_granj','w')
        b.box(17.5,17.75,-2.6,11.6,zp-.14,zp+.02,'granite','b')
    with b.at(17.6,-15.4,0,90):steps(b,0,12.4,0,0,zp,8,.34,'granite')
    # lower block; portico = cut-out at its south-east corner
    yp=-14.8;yq=-14.8+8.5*1.35;xw=5.2 # portico from yp to yq, xe back to xw
    Q=[(-13.2,yp),(xw,yp),(xw,yq),(xe,yq),(xe,yn),(-13.2,yn)]
    O=[dict(x0=1.05,x1=1.5,z0=1.75,z1=6.1,k='w',cols=1,rows=5,rev=.35,fr='alu_dark',glass='glass_b')]
    b_=[dict(x0=3.4,x1=4.6,z0=zp+.02,z1=zp+2.5,k='g',nx=2,fr='alu_dark',rev=.15),dict(x0=5.2,x1=7.6,z0=zp+.02,z1=zp+2.8,k='g',nx=3,fr='alu_dark',rev=.15)]
    block(s,Q,zp,6.1,M,{3:O,1:b_},cap=False,zr=zt-7,**K) # walls up to the portico soffit level
    zs=6.1;B2=[(-13.2,yp),(xe,yp),(xe,yn),(-13.2,yn)];block(s,B2,zs,zt,M,{},zr=zt-7,cap=False,**K)
    b.fill([(*p,zt-.02) for p in B2],'z_soffit' if 0 else 'roof_pale')
    gx=[(xe-1.35,xe,yp,yp+1.35)]
    for g in gx:gbox(b,*g,zp,zs,M,1.75,None,'z_pinkj',zr=zt-7)
    # triangulated concrete soffit
    b.face([(xw,yq,zs+.55),(xe,yq,zs+.55),(xe,yp,zs+.55),(xw,yp,zs+.55)],'conc')
    if LV>=0:
        for a,c,d,e in((xw,xe,yp,yp+.35),(xw,xe,yq-.35,yq),(xw,xw+.35,yp,yq),(xe-.35,xe,yp,yq)):b.box(a,c,d,e,zs+.005,zs+.55,'z_pink','t')
        n=5;wx=(xe-xw)/n;wy=(yq-yp)/n
        for i in range(n):
            for j in range(n):
                A=(xw+wx*i,yp+wy*j);C=(A[0]+wx,A[1]+wy)
                for p,q in(((A[0],A[1]),(C[0],A[1])),((A[0],A[1]),(A[0],C[1])),((A[0],A[1]),(C[0],C[1]))):
                    with edge(b,p,q):b.box(0,math.dist(p,q),-.05,.05,zs+.12,zs+.55,'conc','twe')
    # sign
    if LV>=0:
        with b.at(xe,yq,0,90):b.box(1.3,3.5,-.22,-.05,3.2,3.85,'ink','');b.box(1.7,3.2,-.05,0,3.35,3.7,'steel','ns');text(b,'建筑馆报告厅',2.4,-.22,3.38,.28,'z_granw',HEI,.02)
    # north part: set back, higher; glass slot next to the corner
    xb=11.3;block(s,[(-13.2,yn),(xb,yn),(xb,11.3),(-13.2,11.3)],zp,zd,M,{2:[w(5,5,.6,5,cols=1,rows=5,rev=.35,fr='alu_dark'),w(12,5,.6,5,cols=1,rows=5,rev=.35,fr='alu_dark')]},zr=zt-7,roofm='roof_pale',**K)
    with b.at(xe,yn,0,180): # window slot in the short return wall
        b.box(1.4,2.85,-.06,0,2.9,8.2,'alu_dark','n');curtain(b,1.45,2.8,2.95,8.15,3,5,-.08,'z_navy','alu_dark',.05,.05)
        if LV>0:
            b.tube((.95,-.12,zp),(.95,-.12,7.6),.075,'z_fin',8);b.box(-.0,.75,-.4,0,zp+.1,zp+.75,'acbox','n')
    # drum: quarter circle with vertical fins
    a0,a1=-math.radians(82),math.radians(-18);n=96 if LV>1 else 48 if LV>0 else 20 if LV==0 else 8;P=lambda t,r:(cx+r*math.cos(t),cy+r*math.sin(t))
    T=[a0+(a1-a0)*i/n for i in range(n+1)]
    for t,u in zip(T,T[1:]):
        p,q=P(t,rr),P(u,rr);b.face([(*p,zt-.05),(*q,zt-.05),(*q,zd-.4),(*p,zd-.4)],'z_pinkj' if LV>0 else 'z_fin');p2,q2=P(t,rr-.4),P(u,rr-.4);b.face([(*q2,zt),(*p2,zt),(*p2,zd-.4),(*q2,zd-.4)],'z_fin');b.face([(*p,zd-.4),(*q,zd-.4),(*q2,zd-.4),(*p2,zd-.4)],'z_fin')
        if LV>0:
            m=(t+u)/2 if LV>1 else t
            for k in((t,(t+u)/2) if LV>1 else (t,)):
                x,y=P(k,rr)
                with b.at(x,y,0,math.degrees(k)+90):b.box(-.045,.045,-.28,.02,zt,zd,'z_fin','b')
    p,q=P(a0,rr),P(a0,rr-.4);b.face([(*q,zt-.05),(*p,zt-.05),(*p,zd-.4),(*q,zd-.4)],'z_fin')
    with b.at(-13.12,yn,0,-90):L=yn-(cy-rr*math.sin(-a0));b.box(0,L,0,.3,zt-.05,zd-.4,'z_fin','b')
    # drum roof and tilted skylight box
    F=[P(t,rr-.4) for t in T];F=[p for p in F if p[1]<yn];b.fill([(-13.1,F[0][1],zt+2.2)]+[(*p,zt+2.2) for p in F]+[(F[-1][0],yn,zt+2.2),(-13.1,yn,zt+2.2)],'g_gravel' if 'g_gravel' in SIZE else 'roof_pale')
    b.at(-4.5,3.4,0,40);b.box(-4.6,4.6,-4.6,4.6,zt+2.2,zd+1.5,'z_pink','b');b.box(-4.3,4.3,-4.3,4.3,zd+1.5,zd+1.6,'z_fin','b');b.pop()
# ------------------------------------------------------------------ 逸夫技术科学楼
TI=dict(dz=.45,dx=.9,jm='z_joint',jw=.02)
def shade_front(s,L,xs,zs,n=2):
    """north front windows: pairs under a fascia with a sun ledge across each pair"""
    O=[]
    for z in zs:
        for x in xs:
            for k in range(n):O.append(w(x+(k-(n-1)/2)*2.35,z,2.0,2.1,cols=2,rows=2,rev=.45,fr='alu_dark',curt=.3,ac=.3))
    return O
def ledges(s,p,q,xs,zs,n=2):
    if LV<1:return
    b=s.b
    with edge(b,p,q):
        for z in zs:
            for x in xs:h=n*2.35/2;b.box(x-h,x+h,-.6,.42,z+1.15,z+1.27,'z_tile_g','n');b.box(x-h-.05,x+h+.05,-.3,0,z+2.1,z+2.25,'z_tile_g','n')
def bands(s,q,zs,m='z_band_g',h=.45,skip=()):
    if LV<0:return
    for i,(p,r,L) in enumerate(edges(q)):
        if i in skip:continue
        with edge(s.b,p,r):
            for z in zs:s.b.box(0,L,-.035,0,z,z+h,m,'nwe')
def f_tech(s):
    b=s.b;H=21.6;y0,y1=-10,16;yc=3;W0,W1=-45.5,-19.5;zs,zp=14.0,3.0;G=dict(fr='alu_dark',curt=.25)
    zf=[1.2,5.4,9.5,13.5,17.6];hw=1.85
    def west(L,zz=zf,mg=1.0):
        n=max(1,round((L-2*mg)/6.2));bw=(L-2*mg)/n;O=[]
        for z in zz:
            for i in range(n):c=mg+bw*(i+.5);O+=[w(c-1.35,z,2.1,hw,cols=3,rows=2,ac=.2,**G),w(c+1.35,z,2.1,hw,cols=3,rows=2,ac=.2,**G)]
        return O
    K=dict(roofm='roof_mid',**TI)
    # west bar: two solid wings and a five-metre-deep upper floor over the open hall
    N=[(W0,y1),(W1,y1),(W1,45.2),(-36.7,45.2),(-36.7,37.6),(W0,37.6)];S=[(-37,-38.1),(W1,-38.1),(W1,y0),(W0,y0),(W0,-31.2),(-37,-31.2)]
    sl=lambda L,c:[dict(x0=c-.9,x1=c+.9,z0=zp+1.2,z1=zp+9,k='w',cols=2,rows=6,rev=.3,**G)]
    block(s,N,0,zs,'z_tile_g',{0:sl(26,6)+sl(26,16),5:west(21.6,zf[:3]),1:west(29.2,zf[:3]),3:west(7.6,zf[:3]),2:west(17.2,zf[:3])},cap=False,**K)
    block(s,S,0,zs,'z_tile_g',{2:sl(26,10)+sl(26,20),3:west(21.2,zf[:3]),1:west(28.1,zf[:3]),5:west(6.9,zf[:3]),0:west(17.5,zf[:3])},cap=False,**K)
    U=[(-37,-38.1),(W1,-38.1),(W1,45.2),(-36.7,45.2),(-36.7,37.6),(W0,37.6),(W0,-31.2),(-37,-31.2)]
    o5=[];L=68.8;c=37.6-yc
    for d,ww,n in((0,6.6,6),(-4.95,2.3,2),(4.95,2.3,2)):o5.append(dict(x0=c+d-ww/2,x1=c+d+ww/2,z0=17.55,z1=19.35,k='w',cols=n,rows=2,rev=.3,**G))
    for sg in(-1,1):
        for i in range(4):
            for d in(-1.35,1.35):o5.append(w(c+sg*(11+6.0*i)+d,17.55,2.2,1.8,cols=3,rows=2,rev=.3,**G))
    for x in(2.,L-2.):pass
    row4=[dict(o,z0=13.45+.6,z1=13.45+2.3) for o in o5 if abs((o['x0']+o['x1'])/2-c)>14.6]
    block(s,U,zs,H,'z_tile_g',{5:o5+row4,1:west(83.3,zf[4:]),0:west(17.5,zf[4:]),3:west(7.6,zf[4:]),2:west(17.2,zf[4:]),7:west(6.9,zf[4:])},ph=1.0,cop='z_tile_g',zr=0,**K)
    # rock-faced band over the hall
    with b.at(W0,37.6,0,-90):
        rg=s.rng;xa,xb=c-13,c+13
        if LV<1:b.box(xa,xb,-.12,0,zs-.02,17.0,'z_rough','n')
        else:
            b.box(xa,xb,-.05,0,zs-.02,17.0,'z_rough2','n')
            for j in range(8):
                x=xa+(.35 if j%2 else 0);z=zs+.375*j
                if j%2:b.box(xa,x-.02,-.1,-.05,z+.01,z+.355,'z_rough2','n')
                while x<xb-.05:
                    e=min(xb,x+rg.uniform(.6,1.0));d=rg.uniform(.09,.17);m=rg.choice(('z_rough','z_rough','z_rough2'));i=.035
                    A=[(x,-.05,z+.01),(e-.02,-.05,z+.01),(e-.02,-.05,z+.355),(x,-.05,z+.355)];B_=[(x+i,-d,z+.01+i),(e-.02-i,-d,z+.01+i),(e-.02-i,-d,z+.355-i),(x+i,-d,z+.355-i)]
                    b.face(B_,m)
                    if LV>0:
                        for k in range(4):b.face([A[k],A[(k+1)%4],B_[(k+1)%4],B_[k]],m)
                    x=e
    # coffered ceiling, columns, floor of the hall
    b.face([(W0,y1,zs+.02),(W1,y1,zs+.02),(W1,y0,zs+.02),(W0,y0,zs+.02)],'z_soffit')
    if LV>=0:
        for i in range(9):y=y0+(y1-y0)*i/8;y=min(max(y,y0+.15),y1-.15);b.box(W0+.02,W1-.02,y-.15,y+.15,zs-.55,zs+.02,'z_soffit','twe')
        for i in range(8):x=W0+(W1-W0)*i/7;x=min(max(x,W0+.17),W1-.17);b.box(x-.15,x+.15,y0,y1,zs-.54,zs+.015,'z_soffit','tns')
    for x,y,m in((W0+1.9,yc-6.7,'z_colg'),(W0+1.9,yc+6.7,'z_colg'),(W1-2.2,yc-6.7,'z_gran_b'),(W1-2.2,yc+6.7,'z_gran_b')):
        b.cyl(.68,zp,zs-1.1,m,x,y,28 if LV>1 else 14,False);b.cyl(.7,zs-1.1,zs-.5,'z_grand',x,y,28 if LV>1 else 14,True)
    b.box(W0,W1,y0,y1,0,zp,'z_granw','bns');b.box(W1,17.5,-19.3,17,0,zp,'sidewalk','bw')
    # grand stair between granite blocks, name on the southern one
    n=20;yy=11.8
    with b.at(W0,yc,0,-90):
        steps(b,-yy,yy,0,0,zp,n,.34,'z_granw')
        for sg in(-1,1):
            x0,x1=sorted((sg*yy,sg*(yy+4.6)));gbox(b,x0,x1,-2.2,0,0,4.6,['z_gran_a'],.75,1.5,'z_granj','b');gbox(b,x0,x1,-4.4,-2.2,0,3.0,['z_gran_a'],.75,1.5,'z_granj','b');gbox(b,x0,x1,-6.4,-4.4,0,1.5,['z_gran_a'],.75,1.5,'z_granj','b')
        if LV>0:text(b,'逸夫技术科学楼',yy+2.35,-2.2,3.55,.52,'ink',XK,.06)
        if LV>=0:
            for x in(-yy-1.2,yy+1.2,-7.8,7.8):
                q=4.6 if abs(x)>10 else zp;y=-.9 if abs(x)>10 else 1.2
                for a in range(3):b.cyl(.04,q,q+1.9,'iron',x+.14*math.cos(a*2.1),y+.14*math.sin(a*2.1),6)
                b.lathe([(.05,q+1.85),(.62,q+2.1),(.66,q+2.16),(.1,q+2.14)],'iron',16,x,y)
    if LV>0:
        for i in range(8):b.box(W1-.3,W1-.12,y0+1+3.4*i,y0+1.18+3.4*i,zp,zp+.95,'z_granw','b')
        b.box(W1-.28,W1-.14,y0,y1,zp+.7,zp+.82,'z_granw','ns')
    # glass pyramid
    px,py,r,zb,za=-35.4,yc,7.0,H+1.0,H+8.2;A=(px,py,za);C=[(px-r,py-r,zb+.3),(px+r,py-r,zb+.3),(px+r,py+r,zb+.3),(px-r,py+r,zb+.3)]
    b.box(px-r-.2,px+r+.2,py-r-.2,py+r+.2,H-1,zb+.32,'z_cream','b')
    L_=lambda p,q,t:tuple(p[k]+(q[k]-p[k])*t for k in range(3))
    for i in range(4):
        p,q=C[i],C[(i+1)%4]
        for u,v,m in((0,.55,'z_pyr'),(.55,1,'z_pyr2')):
            P=[L_(p,A,u),L_(q,A,u),L_(q,A,v),L_(p,A,v)];b.face(P if v<1 else P[:3],m)
        if LV>=0:
            b.tube(p,A,.075,'z_cream',6)
            for t in(.27,.55,.78):
                d=1.012;b.tube(L_(p,A,t),L_(q,A,t),.045,'z_cream',4)
            for k in range(1,8):
                f=L_(p,q,k/8);top=min(k,8-k)/4;e=tuple(f[j]+(L_(L_(p,A,0),L_(q,A,0),.5)[j]*0+(A[j]-L_(p,q,.5)[j]))*top for j in range(3));b.tube(f,e,.035,'z_cream',4)
    if LV>=0:b.tube((W0+.4,yc,H-1),(W0+.4,yc,H+5.6),.035,'steel',5)
    # roof houses, ducts on the parapet
    for q in((-40.5,-32.5,15,24.5),(-39.5,-32,-20.5,-10.5)):block(s,q,H-1,H+2.6,'z_tile_g',roofm='roof_mid',ph=.2)
    if LV>0:
        for i in range(3):
            for j in range(2):b.ball(.45,-38.6+j*2.4,17.2+i*2.6,H+2.83,'z_white',10)
        for y in(-24,-14,-3,12,20,29):b.box(W0+.05,W0+.6,y-.35,y+.35,H-.1,H+.55,'acbox','b')
    # south bar
    S2=(W1,48.7,-38.1,-19.4);HS=18.0;block(s,S2,0,HS,'z_tile_g',{0:west(68.2,zf[:4]),2:west(68.2,zf[:4]),1:west(18.7,zf[:4])},cop='z_tile_g',ph=.8,**K);bands(s,R(*S2),(4.2,8.2,12.2,16.6),skip=(3,))
    s.clutter(R(-10,46,-36,-22),HS-.8,9);block(s,(-19.4,-11,-24.5,-19.5),HS-.8,HS+1.4,'z_tile_g',ph=.2);block(s,(26,34,-24,-19.5),HS-.8,HS+1.6,'z_tile_g',ph=.2)
    if LV>=0:
        for i in range(3):b.box(35.4+4.4*i,39.2+4.4*i,-23.4,-21,HS-.8,HS+2,'z_white','b')
    # north bar, five storeys and an attic, over a colonnade
    HN=19.6;x0,x1=W1,23.;n5=[.0,5.05,8.75,12.45,16.05]
    NX=[2.8+5.3*i for i in range(8) if 2.8+5.3*i<40];NB=(x0,x1,31.0,45.2)
    block(s,NB,4.4,HN,'z_tile_g',{2:shade_front(s,42.5,NX,n5[1:]),0:west(42.5,[5.2,8.8,12.6,16.1])},cop='z_tile_g',**K);ledges(s,(x1,45.2),(x0,45.2),NX,n5[1:]);bands(s,R(*NB),(4.45,8.0,11.7,15.35,18.75),skip=(1,3))
    block(s,(x0,x1,31.0,41.5),0,4.4,'z_tile_g',{2:[w(3+5.3*i,1.0,1.6,2.2,**G) for i in range(8)],0:west(42.5,[1.2])},cap=False,**K);b.face([(x0,45.2,4.4),(x1,45.2,4.4),(x1,41.5,4.4),(x0,41.5,4.4)],'z_soffit')
    for i in range(7):x=x0+.6+6.88*i;b.box(x-.55,x+.55,44.1,45.2,0,4.4,'z_tile_g','bt')
    b.box(x0+1.5,16.9,34,43.6,HN-.8,HN+1.7,'z_silver','b')
    if LV>=0:
        for i in range(8):b.box(x0+3.5+3.6*i,x0+5+3.6*i,43.58,43.66,HN+.2,HN+1.2,'glass','s')
    b.box(x0,2,17.02,31,0,5.4,'z_tile_g','bnt');b.face([(x0,17.02,5.4),(2,17.02,5.4),(2,31,5.4),(x0,31,5.4)],'z_deck');b.sweep([(x0,17.02),(2,17.02),(2,31)],[(0,5.4),(.05,5.4),(.05,6.3),(-.2,6.3),(-.2,5.4)],'z_tile_g')
    # north-east block: seven storeys, cut corner, attic, light well
    HE=26.9;X0,X1,Y0,Y1=17.0,50.3,7.6,45.2;c_=6.0;E=[(X0,Y0),(X1,Y0),(X1,Y1),(X0+c_,Y1),(X0,Y1-c_)];z7=n5+[19.75,23.3];EX=[2.9+5.3*i for i in range(5)]
    Ln=X1-X0-c_;cl=math.dist(E[3],E[4])
    O={2:shade_front(s,Ln,EX,[1.2]+z7[1:]),3:[w(cl/2+d,z,2.0,1.9,cols=3,rows=2,fr='alu_dark') for z in(19.8,23.3) for d in(-1.9,1.9)],1:west(Y1-Y0,[1.2]+z7[1:]),0:west(X1-X0,[1.2]+z7[1:]),4:west(Y1-c_-Y0,z7[5:])+[w(8+6*i,z,2.0,1.9,**G) for z in z7[1:5] for i in(2,3)]}
    block(s,E,0,HE,'z_tile_g',O,cop='z_tile_g',ph=1,**K);ledges(s,E[2],E[3],EX,[1.2]+z7[1:]);bands(s,E,(4.2,8.0,11.7,15.35,19.0,22.55,26.0))
    ix0,ix1,iy0,iy1=26,38,17,33
    b.box(ix0,ix1,iy0,iy1,HE-.99,HE-.9,'grille','b');b.box(ix0-.3,ix1+.3,iy0-.3,iy0,HE-1,HE+.3,'z_white','b');b.box(ix0-.3,ix1+.3,iy1,iy1+.3,HE-1,HE+.3,'z_white','b');b.box(ix0-.3,ix0,iy0,iy1,HE-1,HE+.3,'z_white','bns');b.box(ix1,ix1+.3,iy0,iy1,HE-1,HE+.3,'z_white','bns')
    b.push(Matrix.Translation((0,0,0)));a=[(X0+c_+.5,Y1-1.2),(X0+1.4,Y1-c_-.8),(X0+1.4,34),(X0+8,34),(48,34),(48,Y1-1.2)][::1]
    b.prism([a[1],a[2],a[4],a[5],a[0]],HE-1,HE+2.4,'z_silver',True,False,'z_silver');b.pop()
    if LV>=0:
        for i in range(6):b.box(X0+c_+3+3.9*i,X0+c_+4.6+3.9*i,Y1-1.21,Y1-1.13,HE+.7,HE+1.8,'glass','s')
    s.clutter(R(20,48,9,16),HE-1,4)
    # stair block with the tall glass slit facing the court, low white link
    SB=(6.4,X0,7.5,20.5);block(s,SB,0,22,'z_silver',{3:[dict(x0=5.7,x1=7.3,z0=3.4,z1=20.6,k='g',nx=1,nz=12,glass='glass_blue',fr='alu_dark',rev=.12)]},dz=.9,dx=1.5,jm='z_sjoint',cop='z_tile_g',stag=.5);bands(s,R(*SB),(9,16),'z_white',.4,skip=(1,))
    LK=(17.5,33.1,-19.4,7.5);block(s,LK,0,10.6,'z_tile',{3:[w(3+3.3*i,z,1.7,1.7,cols=2,**G) for z in(4.2,7.6) for i in range(8)],1:[w(3+3.3*i,z,1.7,1.7,**G) for z in(1,4.2,7.6) for i in range(8)]},dz=.45,dx=.9,roofm='render_white')
PLAIN.update(z_riser=((.13,.123,.11),.8,0),z_pyr=((.50,.53,.50),.12,0),z_pyr2=((.09,.13,.17),.06,0))
# ------------------------------------------------------------------ 环境节能楼 SIEEB
FZ=lambda k:0 if k<2 else 4.3+3.74*(k-2)     # floor of storey k (1..10), FZ(11)=roof; from a camera fit of the 2011 photo
EDGE_W={10:10.,9:7.5,8:10.,7:-4.5,6:-2.,5:-7.5,4:-14.,3:-9.5,2:-18.5}
EDGE_E={10:8.,9:5.,8:8.,7:-6.5,6:-4.,5:-9.5,4:-17.5,3:-13.,2:-21.5}
def pv(b,x0,x1,yb,y0,y1,z0,z1,nb=4,ns=9,blade=.68):
    """steel frame reaching south from yb: castellated beams from (y0,z0) to (y1,z1), rows of tilted panels between"""
    zz=lambda y:z0+(z1-z0)*(y-y0)/(y1-y0)
    if LV>=0:
        for i in range(nb):
            x=x0+.12+(x1-x0-.24)*i/(nb-1);e=.13
            for a,c,h in(((yb,z0,0),(y0,z0,0),0),((y0,z0,0),(y1,z1,0),0)):
                if abs(a[0]-c[0])<.05:continue
                for t0,t1 in((.0,.12),(.33,.45)) if LV>1 else ((0,.45),):
                    P=[(a[0],a[1]-t1),(c[0],c[1]-t1),(c[0],c[1]-t0),(a[0],a[1]-t0)]
                    b.face([(x-e,y,z) for y,z in P],'z_steel');b.face([(x+e,y,z) for y,z in P[::-1]],'z_steel');b.face([(x-e,*P[3]),(x-e,*P[2]),(x+e,*P[2]),(x+e,*P[3])],'z_steel');b.face([(x-e,*P[0]),(x+e,*P[0]),(x+e,*P[1]),(x-e,*P[1])],'z_steel')
                if LV>1:
                    m=int(abs(a[0]-c[0])/.6)
                    for k in range(m):
                        y=a[0]+(c[0]-a[0])*(k+.5)/m;z=a[1]+(c[1]-a[1])*(k+.5)/m;b.face([(x-.02,y+.12,z-.35),(x-.02,y-.12,z-.35),(x-.02,y-.12,z-.1),(x-.02,y+.12,z-.1)],'z_steel');b.face([(x+.02,y-.12,z-.35),(x+.02,y+.12,z-.35),(x+.02,y+.12,z-.1),(x+.02,y-.12,z-.1)],'z_steel')
            b.face([(x-e,y1,z1-.45),(x+e,y1,z1-.45),(x+e,y1,z1),(x-e,y1,z1)],'z_steel')
    n=ns if LV>=0 else 4
    for i in range(n):
        y=y0-.25+(y1-y0+.35)*(i+.0)/(n-1);z=zz(y)+.08;t=math.radians(26);c,d=math.cos(t)*blade/2,math.sin(t)*blade/2
        if LV<0:c*=2.2
        q=[(x0-.25,y-c,z-d),(x1+.25,y-c,z-d),(x1+.25,y+c,z+d),(x0-.25,y+c,z+d)];sheet(b,q,'z_pv',.04,'z_pvb')
        if LV>0:b.box(x0-.25,x1+.25,y-c-.02,y-c+.04,z-d-.06,z-d+.01,'z_steel','')
        if LV>1:
            for x in(x0+(x1-x0)*k/8 for k in range(1,8)):b.face([(x-.012,y-c,z-d+.004),(x+.012,y-c,z-d+.004),(x+.012,y+c,z+d+.004),(x-.012,y+c,z+d+.004)],'z_steel')
def ivy(b,x0,x1,y,z,rng,n,drop=2.6,side='s'):
    """creepers hanging over a terrace edge at depth y"""
    if LV<1:return
    n=n if LV>1 else n//4;C=[rng.uniform(x0,x1) for _ in range(7)]
    for _ in range(n):
        c=rng.choice(C)+rng.gauss(0,.28);d=rng.uniform(.5,drop)*rng.uniform(.5,1)
        for k in range(int(d/.16)):
            zz=z+.45-k*.16;x=c+rng.gauss(0,.10+.03*k*.3);r=rng.uniform(.08,.16);a=rng.uniform(-.5,.5);yy=y-rng.uniform(.04,.16);m=rng.choice(('z_ivy','z_ivy','z_ivy2'))
            b.face([(x-r,yy+a*.1,zz),(x,yy-.03,zz-r),(x+r,yy-a*.1,zz),(x,yy+.03,zz+r)],m)
def rail(b,x0,x1,y,z):
    """glass balustrade: the panes are left out, clamps, handrail and pane edges stay"""
    b.box(x0,x1,y-.03,y+.03,z+1.05,z+1.1,'steel','');b.box(x0,x1,y-.012,y+.012,z,z+.1,'steel','b');n=max(1,round((x1-x0)/1.5))
    for i in range(n+1):x=x0+(x1-x0)*i/n;b.box(x-.022,x+.022,y-.022,y+.022,z,z+1.05,'steel','bt')
def flank(b,x,ya,yb,z,sgn,court,fl):
    """one storey of a side wall between ya (south) and yb: glazing inside, glass sheets (street) or louvres (court) outside, walkway grating"""
    L=yb-ya;t=(0,ya,90) if sgn>0 else (0,yb,-90);h=3.74 if fl>1 else 4.3
    with b.at(x,t[1],0,t[2]):
        g='z_glass';b.face([(0,0,z),(L,0,z),(L,0,z+h),(0,0,z+h)],g)
        if LV<0:
            b.face([(0,-.5,z+.5),(L,-.5,z+.5),(L,-.5,z+h-.1),(0,-.5,z+h-.1)],'z_sheet' if not court else 'z_blade2');return
        b.box(0,L,-.05,0,z+h-.55,z+h,'z_fascia','n');b.box(0,L,-.03,0,z,z+.75,'z_blind' if fl==2 else 'z_spand','n')
        b.box(0,L,-.85,0,z-.06,z+.04,'z_grate','n');b.box(0,L,-.9,-.85,z-.16,z+.1,'z_steel','n')
        n=max(1,round(L/1.25))
        if not court:
            for i in range(n):a,c=L*i/n+.012,L*(i+1)/n-.012;sheet(b,[(a,-.875,z+.1),(c,-.875,z+.1),(c,-.875,z+h-.18),(a,-.875,z+h-.18)],'z_sheet',.02,'z_glass')
            if LV>0:
                for i in range(n+1):b.box(L*i/n-.02,L*i/n+.02,-.855,-.76,z,z+h,'z_steel','bt')
            if LV>1:
                for zz in(z+.5,z+1.6,z+2.7,z+h-.35):b.box(0,L,-.875,-.862,zz,zz+.035,'z_blade','n')
        else:
            m=7 if LV>0 else 3
            for j in range(m):
                zz=z+.35+(h-.55)*j/(m-1);q=[(0,-.92,zz-.13),(L,-.92,zz-.13),(L,-.74,zz+.1),(0,-.74,zz+.1)];sheet(b,q,'z_blade')
            for i in range(0,n+1,1 if LV>0 else 3):b.box(L*i/n-.025,L*i/n+.025,-.80,-.66,z,z+h,'z_steel','bt')
def sieeb_arm(s,x0,x1,E,street):
    """x0..x1 arm, E south edge of every storey, street = side of the outer flank (-1 west, +1 east)"""
    b=s.b;rng=s.rng;yn=12.0
    for k in range(2,11):
        z,zt,y=FZ(k),FZ(k+1),E[k];up=E.get(k+1,yn+3);dn=E.get(k-1,-99);rec=dn<y-.5 and (k<10 and up<y-.5)
        # floor of the terrace in front, underside where the storey projects
        if up>y:b.face([(x0,y,zt),(x1,y,zt),(x1,up,zt),(x0,up,zt)],'z_terr');b.box(x0,x1,y,y+.25,zt,zt+.35,'z_fascia','b')
        if k>2 and dn>y:b.face([(x0,dn,z-.35),(x1,dn,z-.35),(x1,y,z-.35),(x0,y,z-.35)],'z_white');b.box(x0,x1,y,dn,z-.35,z,'z_fascia','nbt')
        with b.at(x0,y,0,0):
            L=x1-x0;curtain(b,0,L,z,zt-.6,11,2,0,'z_glass','alu_dark',.05,.06);b.box(0,L,-.10,0,zt-.6,zt+.02,'z_fascia','nb')
            if LV>=0:b.box(0,L,-.035,0,z,z+1.0,'z_spand','n')
            if LV>0 and k in(7,4,2):
                for i in range(11):
                    if rng.random()<.45:b.box(L*i/11+.05,L*(i+1)/11-.05,-.028,0,z+1.95+rng.random()*.6,zt-.62,'z_blind','n')
        flank(b,x0,y,yn if street<0 else 11.9,z,-1,street>0,k);flank(b,x1,y,yn if street>0 else 11.9,z,1,street<0,k)
    for k,out,dz,nb in((10,8.6,-.9,5),(9,9.4,-1.1,5),(7,10.4,-1.3,4),(4 if 1 else 5,9.5,-1.2,4),(2,7.8,-.8,4)):
        y=E[k]+1.2;z=FZ(k+1)+.55;pv(b,x0-.1,x1+.1,E[k]+3.6,y,y-out,z,z+dz,nb,int(out/.92)+1)
    y=E[5]+1;pv(b,x0-.1,x1+.1,E[5]+3,y,y-4.5,FZ(6)+.55,FZ(6)+.1,4,5)
    for k in(9,7,4):ivy(b,x0+.3,x1-.3,E[k]-.05,FZ(k+1)+.1,rng,70,3.6)
    for k in(7,4):
        if LV>0: # planted terrace edges
            for _ in range(260 if LV>1 else 60):
                yy=rng.uniform(E[k]+.2,E[k+1]-.2);x=rng.choice((x0+.4,x1-.4))+rng.gauss(0,.15);z=FZ(k+1)+rng.uniform(.3,.75);r=rng.uniform(.08,.2);b.face([(x-r,yy,z),(x,yy-r,z-r*.4),(x+r,yy,z),(x,yy+r,z+r*.5)],rng.choice(('z_ivy','z_ivy2')))
def f_sieeb(s):
    b=s.b;xw,xe=-24.9,30.9;yn,ys=27.8,11.9;ax,bx=-7.9,14.2;H=FZ(11);top=38.95;n=43;p=(xe-xw)/n;W=xe-xw
    # north front: one sheet of blue glass panels, 43 x 3 per storey, symmetrical windows
    cols=[8,11,13,14,17,18,19,20,22,23,24,25,28,29,31,34];i0,i1=13,30;zo=11.35
    with b.at(xe,yn,0,180):
        O=[]
        for k in range(2,11):
            for i in cols:
                j=n-1-i  # frame runs from east to west
                if k<4 and i0<=i<i1:continue
                O.append(dict(x0=j*p,x1=(j+1)*p,z0=FZ(k)+1.12,z1=FZ(k)+1.12+1.42,k='w',cols=1,rows=1,rev=.07,fr='z_bluej',glass='z_wing',curt=.25,rm='z_bluej'))
            if k>=9:j=n-1-21;O.append(dict(x0=j*p,x1=(j+1)*p,z0=FZ(k)+.1,z1=FZ(k)+2.6,k='w',cols=1,rows=1,rev=.05,fr='z_bluej',glass='ink',curt=0,rm='z_bluej'))
        op=dict(x0=(n-i1)*p,x1=(n-i0)*p,z0=0,z1=zo,k='v')
        # panel grid drawn over a joint-coloured sheet: every pane is its own face
        zb=4.1;Z=[]
        if LV<0:
            for x0,x1,z0,z1 in((0,op['x0'],zb,zo),(op['x1'],W,zb,zo),(0,W,zo,top)):b.face([(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)],'z_blue')
            for o in O:b.face([(o['x0'],-.05,o['z0']),(o['x1'],-.05,o['z0']),(o['x1'],-.05,o['z1']),(o['x0'],-.05,o['z1'])],'z_wing')
        else:
            Z=[zb]
            for k in range(2,11):Z+=[FZ(k)+1.12,FZ(k)+2.54,FZ(k)+3.74-.01]
            Z=sorted(set(Z))+[top];Z=[z for z in Z if z<zb+1e-6 or z>zb+.5];jw=.045;hit={}
            for a,c in zip(Z,Z[1:]):
                for j in range(n):
                    x0,x1=j*p,(j+1)*p;m=(a+c)/2;xm=(x0+x1)/2
                    if m<zo-.5 and op['x0']<xm<op['x1']:continue
                    if any(o['x0']<xm<o['x1'] and o['z0']<m<o['z1'] for o in O):continue
                    if LV<1 :b.face([(x0,0,a),(x1,0,a),(x1,0,c),(x0,0,c)],'z_blue');continue
                    q=jw/2;X=[x0,x0+q,x1-q,x1];Y=[a,a+q,c-q,c]
                    b.face([(X[1],0,Y[1]),(X[2],0,Y[1]),(X[2],0,Y[2]),(X[1],0,Y[2])],'z_blue' if s.rng.random()<.8 else 'z_blue2')
                    for f in([(X[0],0,Y[0]),(X[3],0,Y[0]),(X[2],0,Y[1]),(X[1],0,Y[1])],[(X[3],0,Y[0]),(X[3],0,Y[3]),(X[2],0,Y[2]),(X[2],0,Y[1])],[(X[3],0,Y[3]),(X[0],0,Y[3]),(X[1],0,Y[2]),(X[2],0,Y[2])],[(X[0],0,Y[3]),(X[0],0,Y[0]),(X[1],0,Y[1]),(X[1],0,Y[2])]):b.face(f,'z_bluej')
            for o in O:paint(b,o,'z_bluej',s.rng)
        for u,v in((0,op['x0']),(op['x1'],W)):curtain(b,u,v,0,zb,max(1,round((v-u)/1.62)),1,.12,'z_base','alu_dark',.06,.05);b.box(u,v,-.0,.12,zb-.05,zb,'alu_dark','nt')
        # cut-out entrance hall, three storeys: glass set back behind steel trusses
        u,v=op['x0'],op['x1'];d=5.5
        b.face([(u,d,zo),(v,d,zo),(v,0,zo),(u,0,zo)],'z_soff');b.face([(u,0,0),(u,d,0),(u,d,zo),(u,0,zo)],'z_bluej');b.face([(v,d,0),(v,0,0),(v,0,zo),(v,d,zo)],'z_bluej')
        curtain(b,u,v,0,zo,14,4,d,'z_glass','alu_grey',.06,.1);b.box(u,v,d-1.7,d-.02,7.4,7.75,'z_steel','n');b.box(u,v,.9,1.2,7.45,7.7,'z_steel','we');b.box(u,v,.9,1.2,zo-.3,zo-.02,'z_steel','we')
        if LV>=0:
            m=6
            for i in range(m):
                a,c=u+(v-u)*i/m,u+(v-u)*(i+1)/m
                b.tube((a+.05,1.05,7.6),(c-.05,1.05,zo-.2),.05,'alu_dark',6);b.tube((a+.05,1.05,zo-.2),(c-.05,1.05,7.6),.05,'alu_dark',6)
                if i:b.tube((a,1.05,7.5),(a,1.05,zo),.07,'z_steel',6)
            for i in(1,3,5):b.cyl(.28,0,zo,'z_white',u+(v-u)*i/6,d-1.4,16,False)
            b.box(u+7,u+11.5,d-2.6,d,2.9,3.1,'z_steel','n')
        if LV>0: # rail on the edge of the roof
            b.box(0,W,.02,.08,top+.42,top+.48,'z_steel','');[b.box(W*i/36-.03,W*i/36+.03,.02,.08,top,top+.42,'z_steel','bt') for i in range(37)]
    b.box(xw,xe,yn-.35,yn-.002,H-.5,top,'z_bluej','bn')
    for x0,x1 in((xw-.95,xw),(xe,xe+.95)):b.box(x0,x1,yn-.3,yn-.02,4.1,top,'z_blue','')
    # flanks of the north bar, storey by storey (they run on into the arms), court face with louvres
    for k in range(1,11):
        z=FZ(k)
        for x,sg in((xw,-1),(xe,1)):
            if k>1:flank(b,x,12.0,yn-.35,z,sg,False,k)
        if k>1:
            with b.at(ax,ys-.0,0,0):pass
            L=bx-ax
            with b.at(ax,ys,0,0):
                h=3.74;b.face([(0,0,z),(L,0,z),(L,0,z+h),(0,0,z+h)],'z_glass')
                if LV>=0:
                    b.box(0,L,-.05,0,z+h-.55,z+h,'z_fascia','n');b.box(0,L,-.8,0,z-.05,z+.04,'z_grate','n')
                    m=7 if LV>0 else 3
                    for j in range(m):zz=z+.35+(h-.55)*j/(m-1);q=[(.9,-.9,zz-.13),(L-.9,-.9,zz-.13),(L-.9,-.72,zz+.1),(.9,-.72,zz+.1)];sheet(b,q,'z_blade')
                    if LV>0:
                        for i in range(16):x=.9+(L-1.8)*i/15;b.box(x-.03,x+.03,-.78,-.63,z,z+h,'z_steel','bt')
    sieeb_arm(s,xw,ax,EDGE_W,-1);sieeb_arm(s,bx,xe,EDGE_E,1)
    # roof: terraces, plant, screens, stack
    b.face([(xw,10,H),(ax,10,H),(ax,ys,H),(bx,ys,H),(bx,8,H),(xe,8,H),(xe,yn-.35,H),(xw,yn-.35,H)],'z_terr') if 0 else (b.box(xw,xe,ys,yn-.34,H-.3,H,'z_terr','bnswe'))
    for x0,x1,y in((xw,ax,10.),(bx,xe,8.)):b.face([(x0,y,H+.001),(x1,y,H+.001),(x1,ys,H+.001),(x0,ys,H+.001)],'z_terr')
    for x0,x1,y0,y1,h,m in((-16.5,-10.5,13.5,18.5,2.4,'z_white'),(14.5,21,13.5,18.5,2.4,'z_white'),(-9,-2,18.8,21.4,2.8,'z_silver'),(4.8,11.6,19.4,22,2.8,'z_silver'),(-8,14,13,17.4,3.2,'z_white'),(-17,-3,23.5,26,2.2,'z_silver'),(9,22,23,26,2.2,'z_silver')):b.box(x0,x1,y0,y1,H,H+h,m,'b')
    if LV>=0:
        for x in(-7.5,-3.6,.4,4.4,8.4,12.4):b.box(x-.15,x+.15,12.0,17.45,H+3.2,H+3.45,'z_steel','')
        for x,y in((xw+3.5,14.5),(xe-4,14.5)):
            for k in range(4):b.cyl(.9,H,H+1.6,'acbox',x+(k%2)*2.4-1,y+(k//2)*2.6,14);b.lathe([(.7,H+1.62),(0,H+1.62)],'grille',12,x+(k%2)*2.4-1,y+(k//2)*2.6)
        x,y=xe-7,24.5  # lattice stack
        for i in range(4):b.cyl(.09,H,H+8,'z_steel',x+(i%2)*1.1,y+(i//2)*1.1,6)
        for k in range(8):
            for i in range(4):
                P=[(x,y),(x+1.1,y),(x+1.1,y+1.1),(x,y+1.1)];u,v=P[i],P[(i+1)%4];b.tube((*u,H+k),(*v,H+k+1),.03,'z_steel',4);b.tube((*u,H+k+1),(*v,H+k+1),.03,'z_steel',4)
        b.cyl(.3,H,H+8.8,'steel',x+.55,y+.55,14)
    # ground storey: glazed base wider than the arms, dark band with a glass balustrade
    Tb=4.1;E1=5.35
    for x0,x1,y0,west in((xw,-1.5,-25.3,1),(9.2,xe,-28.4,0)):
        q=[(x0,y0),(x1,y0),(x1,ys),(x0,ys)] if west else [(x0,y0),(x1,y0),(x1,ys),(x0,ys)]
        for (a,c,L) in edges(q)[:2]+edges(q)[3:]:
            with edge(b,a,c):
                nn=max(1,round(L/1.55));curtain(b,0,L,0,3.95,nn,1,0,'z_glass','alu_dark',.06,.07)
                if LV<0:b.face([(0,-.05,3.95),(L,-.05,3.95),(L,-.05,E1),(0,-.05,E1)],'z_spand');continue
                b.box(0,L,-.12,0,3.95,E1,'z_spand','n')
                if LV>0:
                    for i in range(nn+1):x=L*i/nn;b.box(x-.03,x+.03,-.14,-.12,3.95,E1,'alu_grey','nbt')
                    rail(b,0,L,.12,E1)
        b.face([(x0,y0,E1-.01),(x1,y0,E1-.01),(x1,ys,E1-.01),(x0,ys,E1-.01)],'z_terr')
        for i,(a,c,L) in enumerate(edges(q)):
            if i!=0:continue
            with edge(b,a,c): # south front: garage mouth, service door, timber-lined entrance
                if LV<0:continue
                u=.6 if west else L-6.4
                b.box(u,u+5.4,-.13,-.05,.02,3.75,'ink','');b.box(u-.1,u+5.5,-.2,-.05,3.75,3.92,'alu_grey','n');b.box(u-.12,u,-.2,-.05,0,3.75,'alu_grey','n');b.box(u+5.4,u+5.52,-.2,-.05,0,3.75,'alu_grey','n')
                e=u+7.0 if west else u-9.5;b.box(e,e+1.5,-.1,-.05,.02,3.0,'z_steel','n')
                e=e+2.2 if west else e-1.0
                for k in range(6):
                    if k in(1,4,5):b.box(e+1.45*k+.1,e+1.45*k+.75,-.075,-.05,.1,3.5,'z_orange','n')
                b.box(e+2.95,e+4.4,-.12,-.05,.02,2.6,'steel','n');b.box(e+3.05,e+4.3,-.125,-.12,.1,2.5,'z_glass','n')
                if LV>0:
                    for a_,c_ in((u-.2,u+9),) if west else ((u-3.5,u+5.7),):rail(b,a_,c_,-3.2,0)
    b.box(ax,bx,ys,ys+.1,0,FZ(2),'z_glass','bne');b.box(-1.5,9.2,ys-.0,ys+.2,0,5,'z_glass','bnwe')
    for x,sg in((xw,-1),(xe,1)):
        with b.at(x,yn if sg<0 else ys,0,-90*1 if sg<0 else 90):curtain(b,0,yn-ys,0,3.95,10,1,0,'z_glass','alu_dark',.06,.07);b.box(0,yn-ys,-.12,0,3.95,FZ(2),'z_spand','n')
PLAIN.update(z_terr=((.33,.32,.29),.9,0),z_blade2=((.20,.24,.25),.2,.1),z_blue2=((.027,.068,.33),.12,0),z_base=((.052,.092,.088),.06,0),z_soff=((.10,.115,.14),.4,0))
# ------------------------------------------------------------------ 建筑设计中心 (伍舜德楼): west sun wall, glazed stair, shaded roofs, south atrium
SL=['z_slab','z_slab','z_slab_c','z_slab_b']
def f_dc(s):
    b=s.b;H=14.6;xw=-23.4;zb=4.0;zt=15.2;K=dict(dz=.92,dx=1.35,jm='z_slabj',jw=.02,stag=0);bx=-20.4;ex=31.0;ys,yn=-23.4,16.0
    G=dict(fr='alu_dark',curt=.3);zf=[4.7,8.2,11.7]
    # sun wall, 0.5 m thick, in two lengths with the stair gap between
    def wall_(y1,y0,O):
        L=y1-y0
        with b.at(xw,y1,0,-90):
            rwall(b,0,L,zb,zt,SL,O,.86,1.0,'z_slabj',.026,0,0,zb,s.rng)
            for o in O:
                b_=dict(o);paint(b,b_,'z_white',s.rng)
                if LV>=0 and o['k']=='v' and o.get('port'):
                    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];t=.11
                    for q in((x0-t,x1+t,z0-t,z0),(x0-t,x1+t,z1,z1+t),(x0-t,x0,z0,z1),(x1,x1+t,z0,z1)):b.box(q[0],q[1],-.06,0,q[2],q[3],'z_white','n')
        b.box(xw,xw+.5,y0,y1,zb,zt,'z_slab_b','w')
        if LV>=0:b.box(xw-.02,xw+.52,y0-.02,y1+.02,zt,zt+.06,'z_white','b')
    port=lambda x,z:dict(x0=x-.27,x1=x+.27,z0=z,z1=z+.54,k='v',rev=.45,bm='z_grand',port=1,rm='z_white')
    gap=2.3
    wall_(gap,-24.6,[port(1.9,12.9),port(3.9,12.9),port(5.9,12.9),port(13.9,12.9),port(15.8,12.9),port(16.2,11.1),dict(x0=19.3,x1=24.5,z0=12.0,z1=13.4,k='v',rev=.45,bm='glass')])
    wall_(16.2,7.4,[port(7.6,12.9)])
    for y in(8.0,11.8,15.4):
        for z in(7.6,11.1,14.0):b.box(xw+.5,bx,y-.15,y+.15,z,z+.35,'z_slab_b','ew')          # concrete ties back to the block
    if LV>=0: # white balcony on the wall
        with b.at(xw,gap,0,-90):
            u,v=15.4,24.6;b.box(u,v,-1.5,0,7.7,8.45,'z_white','n');b.box(u+.02,v,-1.5,0,7.55,7.7,'z_white','nt')
            if LV>0:
                for z in(8.75,8.98,9.2,9.45):b.tube((u+.05,-1.45,z),(v,-1.45,z),.025,'z_white',5);b.tube((u+.05,-1.45,z),(u+.05,0,z),.025,'z_white',5)
                for i in range(8):x=u+.05+(v-u-.1)*i/7;b.tube((x,-1.45,8.4),(x,-1.45,9.45),.03,'z_white',5)
            b.box(u,v,-.03,0,zb,7.55,'z_slab_b','n')
    # main block behind the wall
    M=(bx,ex,-12.6,yn);wx=lambda L,n:[dict(x0=.9+(L-1.8)*i/n+.35,x1=.9+(L-1.8)*(i+1)/n-.35,z0=z,z1=z+1.9,k='w',cols=3,rows=2,**G) for z in[1.0]+zf for i in range(n)]
    gw=[dict(x0=u,x1=v,z0=.15,z1=3.5,k='g',nx=2,nz=2,glass='glass',fr='alu_dark',rev=.15) for u,v in((14.6,17.4),(24.6,27.4))]
    nw=[dict(x0=2.2+5.1*i,x1=2.2+5.1*i+1.75,z0=z,z1=z+1.75,k='w',cols=2,rows=2,**G) for z in[1.2,4.75,8.3] for i in range(10)]+[dict(x0=2.2+5.1*i,x1=2.2+5.1*i+3.9,z0=11.75,z1=13.35,k='w',cols=4,rows=1,**G) for i in range(10)]   # 清華大學建築設計中心伍舜德樓.jpg
    block(s,M,0,H,'z_dctile',{2:nw,1:wx(yn+12.6,5),3:[dict(x0=.8+3.9*i,x1=3.9+3.9*i,z0=z,z1=z+2.2,k='w',cols=3,rows=2,**G) for z in zf for i in range(7)]+[dict(x0=x,x1=x+2.9,z0=.15,z1=3.5,k='g',nx=2,nz=2,glass='glass',fr='alu_dark',rev=.15) for x in(8.6,12.4,24.2) if x<25.5]},ph=.6,cop='z_slab_c',**K)
    wy=-12.6
    for x0,x1 in((bx,-10.6),(20.6,ex)): # south wings
        L=x1-x0;block(s,(x0,x1,ys,wy),0,H-.6,'z_slab_b',{0:[dict(x0=.6,x1=L-.6,z0=z,z1=z+2.3,k='g',nx=6,nz=2,glass='z_glass',fr='alu_grey',rev=.2) for z in[.6]+zf],1:wx(10.8,3) if x1==ex else [],3:wx(10.8,3) if x0==bx else []},skip=(2,),ph=.5,cop='z_slab_c',**K)
        if LV>0:
            for z in[.6]+zf:
                for k in range(3):b.box(x0+.4,x1-.4,ys-.75+.02*k,ys-.45+.02*k,z+2.35-.32*k,z+2.4-.32*k,'steel','')
                for x in(x0+.5,(x0+x1)/2,x1-.5):b.box(x-.03,x+.03,ys-.73,ys,z+1.66,z+2.42,'steel','n')
    # atrium: sloping glass between the wings with white sun strips
    a0,a1=-10.6,20.6;L=a1-a0
    with b.at(a0,ys+1.6,0,0):
        z1=9.4;d=wy-(ys+1.6);curtain(b,0,L,0,z1,20,6,0,'z_glass','alu_grey',.06,.12);b.face([(0,0,z1),(L,0,z1),(L,d,13.6),(0,d,13.6)],'z_navy')
        if LV>=0:
            for i in range(21):x=L*i/20;b.tube((x,0,z1+.03),(x,d,13.63),.05,'alu_grey',4)
            for t,wd in((.22,1.3),(.62,1.9),(.93,.7)):
                y,z=d*t,z1+(13.6-z1)*t;q=[(0,y-wd/2,z+.45),(L,y-wd/2,z+.45),(L,y+wd/2,z+.45+wd*.4),(0,y+wd/2,z+.45+wd*.4)];sheet(b,q,'z_white',.08);[b.box(x-.05,x+.05,y-.05,y+.05,z,z+.45+wd*.2,'alu_grey','bt') for x in(L*i/5 if 0<i<5 else .1+(L-.2)*i/5 for i in range(6))]
            for k in range(4):b.box(0,L,-.7,-.4,2.3+2.2*k,2.36+2.2*k,'steel','')
    # raised roof planes (shade the flat roof under them)
    for x0,x1,y0,y1,z,m in((-20.6,24.8,-12.0,-4.9,15.7,'z_metalroof'),(-20.6,24.8,-4.5,.4,15.9,'z_metalroof'),(-12.2,30.8,1.0,4.6,16.3,'z_white'),(-12.2,24.2,8.6,12.0,16.3,'z_white')):
        b.box(x0,x1,y0,y1,z,z+.22,m,'')
        if LV>=0:
            n=int((x1-x0)/6)
            for i in range(n+1):
                for y in(y0+.4,y1-.4):x=x0+.3+(x1-x0-.6)*i/n;b.box(x-.09,x+.09,y-.09,y+.09,H-.6,z,'z_steel','bt')
    b.box(-20,-14.5,8,13.5,H-.6,H+2.2,'z_scr2','b');b.box(-19,-13,2.2,6.8,H-.6,H+1.4,'z_steel','b');b.box(25.5,30,9,13,H-.6,H+1.8,'z_slab_b','b')
    # curved garden wall at the south-east corner
    P=[(20,-27.0)]+[(26.4+8.4*math.sin(t),-18.6-8.4*math.cos(t)) for t in[math.pi/2*i/10 for i in range(11)]]+[(34.8,-15)];b.sweep(P,[(0,0),(0,2.6),(-.35,2.6),(-.35,0)],'z_slab_b')
    # glazed stair tower standing in front of the gap on a round column
    x0,x1,y0,y1=xw-1.7,xw+1.6,3.5,6.4;zz=[4.3,7.1,9.9,12.7,15.6]
    b.box(x0,x1,y0,y1,zz[0]-.3,zz[0],'conc','');b.box(x0,x1,y0,y1,zz[-1],zz[-1]+.2,'alu_grey','')
    for (p,q,L) in edges(R(x0,x1,y0,y1)):
        with edge(b,p,q):
            curtain(b,0,L,zz[0],zz[-1],3,8,0,'z_stair','alu_grey',.06,.08)
            if LV>=0:
                for z in zz[1:-1]:b.box(0,L,-.03,0,z-.22,z+.1,'z_white','n')
    b.cyl(.36,0,zz[0]-.3,'z_marb',x0+1.3,(y0+y1)/2,20,False);b.cyl(.38,2.9,zz[0]-.3,'iron',x0+1.3,(y0+y1)/2,20,False)
    if LV>0: # tilted louvre fans at every half floor, west and south
        for z in zz[:-1]:
            z+=2.0
            for (p,q) in(((x0,y1),(x0,y0)),((x0,y0),(x1,y0))):
                with edge(b,p,q):
                    L=math.dist(p,q)
                    for k in range(7):t=k/6;yy=-.25-.85*t;zk=z-.0+.75*t if p[0]==q[0] else z+.75*t;b.tube((-.15,yy,zk),(L+.15,yy,zk),.035,'z_steel',5)
                    for x in(.1,L/2,L-.1):b.tube((x,0,z-.1),(x,-1.15,z+.78),.03,'alu_dark',5)
        for z in zz[1:4]:b.box(xw,bx,2.3,3.4,z-.5,z-.1,'conc','')
    # entrance: glass canopy on two light round columns, red LED line, doors
    yc=-5.3
    with b.at(xw,yc,0,-90):
        W=3.6
        for x in(-W+.4,W-.4):b.cyl(.37,.3,3.55,'z_marb',x,-1.9,24 if LV>1 else 12,False);b.cyl(.39,3.55,3.75,'iron',x,-1.9,20 if LV>1 else 12,False)
        b.box(-W-.3,W+.3,-2.9,.0,3.75,4.15,'z_canopy','');b.box(-W-1,W+1,-3.6,.0,4.32,4.36,'z_scr3','')
        if LV>0:
            for x in(-1.9,0,1.9):b.box(x-.05,x+.05,-2.8,0,3.62,3.75,'redpaint','t')
        d=2.6 # doors stand under the wall
        b.box(-3.0,3.0,d-.6,d+.25,.3,3.45,'z_white','bn');b.box(-2.7,2.7,d-.62,d-.56,.32,2.95,'glass','n');b.box(-3.4,3.4,-.6,-.4,3.1,3.66,'ink','')
        if LV>0:
            text(b,'清华大学建筑设计研究院有限公司',0,-.6,3.24,.29,'z_led',HEI,.02)
            for i in range(7):x=-2.7+.9*i;b.box(x-.05,x+.05,d-.68,d-.6,.32,2.95,'alu_dark','nb')
            b.box(-2.7,2.7,d-.67,d-.62,1.25,1.42,'z_glassfilm','n');b.box(-2.7,2.7,d-.68,d-.62,2.35,2.45,'alu_dark','n')
        b.box(-8.2,16,-2.9,d+.3,0,.3,'z_granw','bn');b.box(-8,8,-3.25,-2.9,0,.15,'z_granw','bn')
    # rough stone garden wall with the plate 伍舜德楼
    with b.at(xw-2.6,8.0,0,-90):
        L=6.6;b.box(.04,L-.04,.04,.5,0,2.3,'z_wst2','b');rg=random.Random(5)
        if LV>0:
            for k in range(8):
                x=0;z=.29*k
                while x<L-.05:
                    e=min(L,x+rg.uniform(.35,.95));dp=rg.uniform(0,.05);b.box(x,e-.02,-dp,.06,z,z+.27,rg.choice(('z_wst','z_wst2','z_wst')),'n');x=e
            b.box(3.6,5.6,-.1,-.05,1.35,1.95,'z_white','n');text(b,'伍舜德楼',4.15,-.1,1.52,.24,'gold',KA,.02);text(b,'清华大学设计中心楼',5.02,-.1,1.56,.1,'gold',KA,.02)
    b.box(xw,xw+3,-24.5,-18,0,.0+2.2,'z_slab_b','b') # outer stair to the balcony end
PLAIN.update(z_dctile=((.235,.195,.165),.7,0),z_stair=((.22,.29,.27),.08,0),z_marb=((.50,.51,.50),.35,0),z_canopy=((.05,.065,.08),.35,.3),z_wst=((.27,.26,.23),.95,0),z_wst2=((.20,.19,.17),.95,0),z_glassfilm=((.25,.30,.30),.4,0))
# ------------------------------------------------------------------ 主校门 (2001): pier and beam of one side; the east side is the mirror image
def gate_half(s):
    """west half in the frame of 1128051495: road side is +x"""
    b=s.b;M=['z_gate','z_gate','z_gate_b'];H=9.6;zc=8.0
    x0,x1,y0,y1=6.9,10.5,-7.2,-.9
    b.box(x0-.35,x1+.35,y0-.55,y1+.55,0,.55,'z_gate_b','b')
    # body cut by deep horizontal grooves
    n=9;h=(zc-.55)/n;P=(x0,x1,y0+.55,y1-.55);r=.10
    niche=dict(a0=-1.05,a1=1.05,z0=5.2,zs=6.0)
    b.box(P[0]+r,P[1]-r,P[2]+r,P[3]-r,.55,zc,'z_gatej','btw' if 0 else 'bte')
    for k in range(n):
        z=.55+h*k
        for q in((P[0],P[0]+.6,P[2],P[3]),):b.box(q[0],q[1],q[2],q[3],z+.05,z+h-.05,s.rng.choice(M),'')
        b.box(P[0]+.6,P[1]-.75,P[2],P[2]+.5,z+.05,z+h-.05,s.rng.choice(M),'');b.box(P[0]+.6,P[1]-.75,P[3]-.5,P[3],z+.05,z+h-.05,s.rng.choice(M),'')
        for a,c in((P[2],P[2]+1.35),(P[3]-1.35,P[3])):b.box(P[1]-.75,P[1],a,c,z+.05,z+h-.05,s.rng.choice(M),'')
    # smooth road face with the arched niche, a slot below it and three square holes above
    ym=(P[2]+P[3])/2;hw=(P[3]-P[2])/2-1.35
    with b.at(P[1]-.12,ym,0,90):
        O=[arch(-.95,.95,4.9,5.75,14 if LV>1 else 8),rect(-.75,.75,.6,3.6)]+[rect(x-.2,x+.2,7.15,7.6) for x in(-.75,0,.75)]
        if LV<0:b.box(-hw,hw,0,.1,.55,zc,'z_gate','n');b.face([(-.9,-.05,4.9),(.9,-.05,4.9),(.9,-.05,6.5),(-.9,-.05,6.5)],'z_gatej')
        else:wall(b,-hw,hw,.55,zc,'z_gate',O,0,.55);b.face([(-hw,.55,.55),(hw,.55,.55),(hw,.55,zc),(-hw,.55,zc)],'z_gatej')
        if LV>=0: # bracket lamp with four globes
            b.tube((0,0,4.35),(0,-.6,4.45),.05,'iron',6);b.tube((-.62,-.6,4.45),(.62,-.6,4.45),.045,'iron',6)
            for x in(-.6,-.2,.2,.6):b.tube((x,-.6,4.45),(x,-.6,4.75),.05,'iron',6);b.ball(.19,x,-.6,4.93,'globe',14 if LV>1 else 8)
    # half-free columns, two on the south and two on the north
    for y,sg in((y0+.55,-1),(y1-.55,1)):
        for x in(x0+1.12,x1-1.12):
            sg_=28 if LV>1 else 14 if LV>=0 else 8;b.cyl(.47,.55,zc-.12,'z_gate',x,y+sg*.02,sg_,False);b.cyl(.55,zc-.24,zc,'z_gate',x,y+sg*.02,sg_,False)
    # stepped cornice
    for d,z,e in((.42,zc,8.35),(.75,8.35,9.0),(.32,9.0,H)):
        b.box(x0-d,x1+d,y0-d+.35,y1+d-.35,z,e,'z_gate','')
    if LV>0:
        for x in(x0-.75,(x0+x1)/2,x1+.75):b.box(x-.01,x+.01,y0-.42,y0-.39,8.36,8.99,'z_gatej','nbt')
    # beam over the foot passage and the guard house behind it
    b.box(-6.4,x0,-6.2,-4.6,4.0,5.3,'z_gate','e');b.box(-7.1,-6.4,-7.4,-1.3,0,5.3,'z_gate','b')
    b.box(-6.4,x0,-4.6,-1.3,4.0,4.6,'z_gate_b','se' if 0 else 's');b.box(3.0,3.9,-6.2,-1.3,0,4.0,'z_gate','bt')
    b.box(-6.4,3.0,-4.9,-1.35,0,4.0,'z_gate_b','bts');curtain(b,-6.4,3.0,.0,4.0,6,2,-4.9,'glass','z_mull',.09,.1);b.box(-6.4,-5.6,-5.0,-4.9,0,4,'z_gate','nbt')
    b.box(-7.1,-.95,-1.35,6.0,0,4.6,'z_gate','bs')
    with b.at(-.95,-1.3,0,90):paint(b,dict(x0=2,x1=5.5,z0=1.0,z1=3,k='g',nx=3,nz=1,rev=-.03,glass='glass',fr='z_mull'),'z_gate',s.rng) if 0 else b.box(2,5.5,-.05,0,1.0,3.0,'glass','n')
    if LV>0:
        for x in(-4.2,-1.8,.6,5.2):b.box(x-.008,x+.008,-6.206,-6.2,4.0,5.3,'z_gatej','nbt')
        b.box(-6.4,x0,-6.206,-6.2,4.62,4.635,'z_gatej','nbt')
def f_gate_w(s):gate_half(s)
def f_gate_e(s):
    with mirrored(s.b,'x',0):gate_half(s)
SPEC={80342017:f_arch,743595594:f_new,1113711563:f_hall,81151484:f_tech,158134858:f_sieeb,226667897:f_dc}
def _gates_elsewhere():
    """the main gate belongs to z_gates.py if that module builds it (two models would fight)"""
    try:t=open(ROOT+'/blender/z_gates.py').read();return '主校门' in t or '1128051495' in t
    except OSError:return False
if not _gates_elsewhere() or os.environ.get('ARCH_GATE'):from b_gates import f_gate_w,f_gate_e;SPEC.update({1128051495:f_gate_w,1128051496:f_gate_e})
PLAIN.update(z_ftn=((.022,.024,.027),.12,0),z_ftnled=((.05,.13,.42),.4,0),z_ftnw=((.035,.055,.055),.03,0))
def fountain():
    """raised pool on the 主楼 axis (清華主樓前旱噴泉.jpg: black granite rim 0.55 m high that leans out over a recessed foot; plan from the satellite)"""
    b=B('z_arch_fountain');h=7.05
    with b.at(699.0,-536.9,0,2.0):
        P=[(-h,-h),(h,-h),(h,h),(-h,h)]
        b.sweep(P,[(-.28,0),(-.28,.10),(-.02,.12),(0,.14),(.07,.55),(-.16,.56),(-.17,.50)],'z_ftn',True)
        if LV>0:b.sweep(P,[(-.275,.045),(-.275,.075)],'z_ftnled',True)
        w=h-.165;b.face([(-w,-w,.535),(w,-w,.535),(w,w,.535),(-w,w,.535)],'z_ftnw')
        if LV>0:
            for x,y in[(0,0)]+[(sx*3.1,sy*3.1) for sx in(-1,1) for sy in(-1,1)]:
                b.lathe([(.16,.53),(.16,.60),(.05,.62),(.04,.70),(0,.70)],'alu_grey',10,x,y)
    return b.build()
build=zone(SPEC,lambda:[fountain()])
