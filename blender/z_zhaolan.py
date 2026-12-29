"""Zone zhaolan: 照澜院 villas and courtyards, towers 高1/高2, 服务楼, 邮局, market and shopping block, 新林院 villas, 熊知行楼, 普吉院 bungalows, 普吉1号楼, 联盛馆, 丁香书苑.
Photos: ref/z_zhaolan, ref/bld_student; the rest from the satellite picture (research/crop.py)."""
from zkit import *
def _capfoot(b,a,c,r,m,_r=context.ridge):
    """ridge cap with its underside: the edges stand clear of the tiles, from below one looked into the hollow"""
    _r(b,a,c,r,m);a,c=V(a),V(c);d=c-a
    if d.length<.25:return
    t=V((-d.y,d.x,0)).normalized();up=d.cross(t).normalized();up=up if up.z>0 else -up;p,q=t*r*1.15-up*r*.35,-t*r*1.15-up*r*.35;b.face([a+q,a+p,c+p,c+q],m)
ridge=context.ridge=_capfoot
import glob as _g
_X=_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Xingkai.ttc');XING=_X[0] if _X else '/System/Library/Fonts/Supplemental/Songti.ttc'
HEI='/System/Library/Fonts/STHeiti Medium.ttc'
PLAIN.update(zh_panel=((.50,.50,.475),.85,0),zh_rib=((.40,.40,.38),.85,0),zh_joint=((.16,.155,.145),.9,0),zh_tan=((.40,.285,.19),.85,0),zl_beige=((.52,.47,.38),.85,0),zh_gable=((.50,.45,.37),.88,0),zh_darkbrick=((.135,.045,.035),.8,0),zh_brickln=((.09,.032,.026),.85,0),
  zh_blue=((.03,.075,.20),.4,.1),zh_offw=((.60,.585,.54),.8,0),zl_steel=((.42,.44,.46),.3,.7),zl_red=((.45,.02,.015),.5,0),zh_sign_r=((.42,.03,.02),.5,0),zh_sign_g=((.02,.17,.09),.5,0),zh_sign_b=((.03,.09,.30),.5,0),zl_brown=((.075,.04,.03),.45,0),
  zh_greyb=((.135,.145,.135),.85,0),zl_cream=((.70,.65,.54),.75,0),zh_cage=((.10,.06,.035),.6,.2),zh_lantern=((.55,.02,.015),.5,0),zh_slate=((.20,.195,.17),.85,0),zh_rust=((.20,.09,.05),.8,0),zh_bluesheet=((.13,.22,.36),.5,.1),zh_metal=((.36,.37,.36),.5,.3),zh_leafdoor=((.10,.035,.028),.45,.1),zh_canopy=((.50,.48,.40),.6,0),zh_ware=((.62,.60,.54),.6,0))
SIZE.setdefault('g_brick_grey',4);SIZE.setdefault('g_greybrick',4.8)
RG=random.Random(7);GB='g_brick_grey';SB='g_greybrick' # tan-grey house brick, dark green-grey school brick
def q4(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def wl(b,L,z0,z1,m,ops=(),x0=0.):
    """wall in the current edge frame, x0..L by z0..z1, with rectangular openings (x0,x1,z0,z1,fill)"""
    ops=[o for o in ops if o];X=sorted({x0,L}|{max(x0,min(L,e)) for o in ops for e in o[:2]});prev=None;run=None;runs=[]
    for a,c in zip(X,X[1:]):
        if c-a<1e-6:continue
        t=(a+c)/2;g=[];z=z0
        for o in sorted((o for o in ops if o[0]<t<o[1]),key=lambda o:o[2]):
            if o[2]>z+1e-6:g.append((z,o[2]))
            z=max(z,o[3])
        if z<z1-1e-6:g.append((z,z1))
        if prev==g and run:run[1]=c
        else:
            run=[a,c,g];runs.append(run);prev=g
    for a,c,g in runs:
        for u,v in g:q4(b,a,c,u,v,0,m)
    for o in ops:
        if o[4]:o[4](b,*o[:4])
def wn(nx=2,nz=1,fr='frame_white',d=.14,rm='conc',sill=None,tz=None,glass=None,mul=.05,rows=(),ac=0,cage=False,lint=None):
    """window filling: reveal, glass, mullions; tz = height share of a transom"""
    def f(b,x0,x1,z0,z1):
        g=glass or('glass_c' if RG.random()<.22 else 'glass' if RG.random()<.7 else 'glass_b')
        if LV<0:q4(b,x0,x1,z0,z1,0,g);return
        for q in([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],[(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)],[(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)]):b.face(q,rm)
        q4(b,x0,x1,z0,z1,d,g);Z=list(rows)+([z0+(z1-z0)*tz] if tz else [])+[z0+(z1-z0)*k/nz for k in range(1,nz)]
        V_=[x0+mul/2]+[x0+(x1-x0)*k/nx for k in range(1,nx)]+[x1-mul/2]
        if LV<1:
            for x in V_:q4(b,x-mul/2,x+mul/2,z0,z1,d-.01,fr)
            for z in Z+[z0+mul/2,z1-mul/2]:q4(b,x0,x1,z-mul/2,z+mul/2,d-.012,fr)
        else:
            for x in V_:b.box(x-mul/2,x+mul/2,d-.05,d,z0,z1,fr,'nbt')
            for z in Z+[z0+mul/2,z1-mul/2]:b.box(x0+mul,x1-mul,d-.045,d,z-mul/2,z+mul/2,fr,'nwe')
        if sill:b.box(x0-.06,x1+.06,-.07,0,z0-.1,z0,sill,'n')
        if lint and LV>0:b.box(x0-.18,x1+.18,-.03,0,z1,z1+.2,lint,'n')
        if ac and RG.random()<ac:acu(b,(x0+x1)/2+RG.choice((-.3,.3)),z0-.72)
        if cage and LV>0:cagef(b,x0-.08,x1+.08,z0-.1,z1+.08)
    return f
def acu(b,x,z,y=0):
    if LV<0:return
    b.box(x-.42,x+.42,y-.40,y-.08,z,z+.58,'acbox','n')
    if LV>0:b.face([(x-.1+.21*math.cos(t*math.pi/4),y-.405,z+.29+.21*math.sin(t*math.pi/4)) for t in range(8)],'grille');b.box(x-.45,x+.45,y-.42,y,z-.05,z,'pipe','n')
def cagef(b,x0,x1,z0,z1,y=-.02,d=.3,m='zh_cage'):
    n=max(2,int((x1-x0)/.22))
    for i in range(n+1):x=x0+(x1-x0)*i/n;b.box(x-.012,x+.012,y-d,y-d+.024,z0,z1,m,'bt')
    for z in(z0,(z0+z1)/2,z1):
        b.box(x0,x1,y-d-.01,y-d+.02,z-.015,z+.015,m,'n')
        for x in(x0,x1):b.box(x-.015,x+.015,y-d,0,z-.015,z+.015,m,'n')
def rail(b,p,q,z0,z1,m='zl_steel',step=1.1,bars=3,r=.025):
    if LV<0:return
    p,q=V((*p,z0)),V((*q,z1));L=(q-p).length;n=max(1,round(L/step));sg=5 if LV>1 else 3;u=V((0,0,1))
    for i in range(n+1):a=p.lerp(q,i/n);b.tube(a,a+u*.95,r,m,sg)
    b.tube(p+u*.95,q+u*.95,r*1.3,m,sg)
    if LV>0:
        for k in range(1,bars):b.tube(p+u*.95*k/bars,q+u*.95*k/bars,r*.7,m,sg)
def steps(b,x0,x1,y,z,n,m='granite',t=.32,land=1.2):
    """flight in front (-y) of a wall at depth y, landing at the top"""
    for i in range(n):b.box(x0,x1,y-land-(n-1-i)*t,y,z*i/n,z*(i+1)/n,m,'nb')
def topq(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def parapet(b,P,z,h,rm,m,cop='conc',t=.24):
    """flat roof slab at z inside outline P with an upstand of height h (outer wall already drawn up to z+h)"""
    b.fill([(x,y,z) for x,y in P],rm);b.sweep(P,[(0,z+h-.02),(.05,z+h),(.05,z+h+.1),(-t,z+h+.12),(-t,z)],cop,True)
def rolls(b,pts,m,pitch=.31,r=.052):
    """half-round tile rolls down the slope of one convex roof face (Roman cement tile, seen at 照澜院)"""
    if LV<1:return
    P=[V(p) for p in pts];n=(P[1]-P[0]).cross(P[2]-P[0])
    for i in range(2,len(P)-1):
        if n.length>1e-3:break
        n=(P[i]-P[0]).cross(P[i+1]-P[0])
    if n.length<1e-3:return
    n.normalize()
    if n.z<.3 or n.z>.99:return
    t=V((-n.y,n.x,0)).normalized();s=n.cross(t);Q=[(p.dot(t),p.dot(s)) for p in P];h=n*P[0].dot(n);w=pitch*.26;u0,u1=min(q[0] for q in Q),max(q[0] for q in Q)
    def chord(u):
        L=[]
        for i in range(len(Q)):
            a,c=Q[i-1],Q[i]
            if (a[0]-u)*(c[0]-u)<=0 and abs(a[0]-c[0])>1e-9:L.append(a[1]+(c[1]-a[1])*(u-a[0])/(c[0]-a[0]))
        return (min(L),max(L)) if len(L)>1 else None
    for k in range(math.ceil((u0+w)/pitch),int((u1-w)/pitch)+1):
        u=k*pitch;A,C=chord(u-w),chord(u+w)
        if not A or not C:continue
        v0,v1=max(A[0],C[0]),min(A[1],C[1])
        if v1-v0<.25:continue
        pt=lambda x,z,v:h+t*x+s*v+n*z
        pr=[(u-w,0),(u-w*.55,r),(u+w*.55,r),(u+w,0)]
        for a,c in zip(pr,pr[1:]):b.face([pt(*a,v0),pt(*c,v0),pt(*c,v1),pt(*a,v1)],m)
        b.face([pt(*x,v0) for x in pr[::-1]],m)
def rroof(b,P,tile,cap=.13,pitch=.31):
    orig=b.face
    def rec(pts,m,*a,**k):
        orig(pts,m,*a,**k)
        if m==tile:got.append(pts)
    got=[];b.face=rec
    try:roof(b,P,tile,cap,'zh_ridge')
    finally:del b.face
    for f in got:rolls(b,f,tile,pitch)
def eaves(b,P,z,o,th,fas='white',sof='white',closed=True):b.sweep(P,[(0,z-th),(o,z-th),(o,z)],fas if fas==sof else sof,closed) if fas==sof else (b.sweep(P,[(0,z-th),(o,z-th)],sof,closed),b.sweep(P,[(o,z-th),(o,z)],fas,closed))
def hiproof(s,P,z,slope,o,tile,cap=.1):
    q=maxrects(P);roof(s.b,[Pitch(R(*r),z,slope,None,o) for r in q],tile,cap)
# ------------------------------------------------------------------ 高1 高2: ribbed white panels, tan galleries on the north (seen, ref/z_zhaolan/高1樓高2樓)
FL=2.9;NS=16;Z0=.55
def post2(b,x0,x1,y,z0,z1,m='alu_white',w=.09):
    """corner posts of a glazed balcony"""
    if LV<0:return
    b.box(x0,x0+w,y,y+w,z0,z1,m,'bt');b.box(x1-w,x1,y,y+w,z0,z1,m,'bt')
def tower(name):
    def f(s):
        b=s.b;H=Z0+NS*FL;PH=1.0;P=ortho(s.fp);X=sorted({round(p[0],2) for p in P});xw,xe=X[0],X[-1];ys=min(p[1] for p in P if abs(p[0]-xe)<.1);yn=max(p[1] for p in P);yc=sorted({round(p[1],2) for p in P})[-2];na=[p[0] for p in P if abs(p[1]-yc)<.1];nw,ne=min(na),max(na);yb=min(p[1] for p in P);ba=[p[0] for p in P if abs(p[1]-yb)<.1];bw,be=min(ba),max(ba)
        fl=[Z0+FL*k for k in range(NS)]
        def ribs(b,a,c,z0,z1):
            if LV<1:return
            n=max(1,int((c-a)/(.27 if LV>1 else .54)))
            for i in range(n+1):x=a+(c-a)*i/n;b.box(x-.045,x+.045,-.035,0,z0,z1,'zh_rib','nbt')
        def joints(b,L,xs=()):
            if LV<0:return
            for z in fl[1:]+[H]:b.box(0,L,-.045,0,z-.03,z+.03,'zh_joint','we') if LV>0 else q4(b,0,L,z-.03,z+.03,-.012,'zh_joint')
            for x in xs:q4(b,x-.03,x+.03,Z0,H,-.05 if LV>0 else -.014,'zh_joint')
        def side(b,L,cols,ends=()):
            """cols: (x,w,kind) kind w=window in white panel with AC, t=tan column with wide window, c=corner balcony, b=ribbed blank"""
            ops=[]
            for x,w,k in cols:
                for i,z in enumerate(fl):
                    if k=='w':ops.append((x,x+w,z+.95,z+2.4,wn(2,1,'alu_white',.12,'zh_panel',ac=.75,cage=i==0)))
                    elif k in'tc':ops.append((x,x+w,z,z+FL,None))
            wl(b,L,0,H+PH,'zh_panel',ops)
            for x,w,k in cols:
                if k in'tc':
                    d=.14
                    for i,z in enumerate(fl):
                        q4(b,x,x+w,z,z+.95,d,'zh_tan');wn(3 if w>1.7 else 2,1,'alu_white',.05,'zh_tan')(b.at(0,d),x,x+w,z+.95,z+2.55);b.pop();q4(b,x,x+w,z+2.55,z+FL,d,'zh_tan')
                        if LV>=0:b.box(x,x+w,d-.1,d,z+.87,z+.95,'zh_tan','nwe')
                        if i==0 and LV>0:cagef(b,x+.05,x+w-.05,z+.9,z+2.6,.0,.2)
                    if LV>=0:b.face([(x,0,fl[0]),(x,d,fl[0]),(x,d,H),(x,0,H)],'zh_panel');b.face([(x+w,0,H),(x+w,d,H),(x+w,d,fl[0]),(x+w,0,fl[0])],'zh_panel');b.face([(x,0,H),(x,d,H),(x+w,d,H),(x+w,0,H)],'zh_panel')
                elif k=='b':ribs(b,x,x+w,Z0,H)
            joints(b,L,[x for x,w,k in cols if k=='b' and x>.3])
            b.box(0,L,-.06,0,0,Z0-.05,'zh_joint','nwb') if LV>=0 else None
        L=yn-ys;EW=[(0.02,1.35,'c'),(1.55,4.7,'b'),(6.6,1.35,'w'),(8.15,1.7,'t'),(10.1,L-10.1-2.0,'b'),(L-1.75,1.25,'w')]
        with edge(b,(xe,ys),(xe,yn)):
            side(b,L,EW)
            if LV>0:
                b.box(10.35,11.35,-.09,-.05,4.9,5.35,'zh_sign_b','');text(b,name,10.85,-.09,5.02,.24,'white',HEI,.01)
        with edge(b,(xw,yn),(xw,ys)):side(b,L,[(L-x-w,w,k) for x,w,k in EW])
        # wings north ends: white panel with one window, tan glazed balcony stack at the inner corner
        for sg,(p,q) in((1,((xe,yn),(ne,yn))),(-1,((nw,yn),(xw,yn)))):
            Lw=abs(p[0]-q[0])
            with edge(b,p,q):
                bx=(Lw-3.4,Lw) if sg>0 else (0,3.4);wx=1.25 if sg>0 else Lw-1.25-1.6
                side(b,Lw,[(wx,1.6,'w'),(.15,.85,'b') if sg>0 else (Lw-1.0,.85,'b')])
                pr=1.0
                for i,z in enumerate(fl):
                    b.box(bx[0]+.02,bx[1]-.02,-pr,-.002,z,z+1.0,'zh_tan','n');b.box(bx[0]+.02,bx[1]-.02,-pr,-.002,z+2.55,z+FL,'zh_tan','n')
                    with b.at(bx[0]+.02,-pr+.05):wn(4,1,'alu_white',.05,'zh_tan',tz=.7)(b,0,3.36,z+1.0,z+2.55)
                    for e,(a,c) in((0,((bx[0]+.07,-.002),(bx[0]+.07,-pr+.05))),(1,((bx[1]-.07,-pr+.05),(bx[1]-.07,-.002)))):
                        with edge(b,a,c):wn(1,1,'alu_white',.04,'zh_tan')(b,0,pr-.05,z+1.0,z+2.55)
                    post2(b,bx[0]+.02,bx[1]-.02,-pr,z+1.0,z+2.55)
                    if i==0 and LV>0:cagef(b,bx[0]+.1,bx[1]-.1,z+.95,z+2.6,-pr,.2)
        # inner sides of the notch (plain), then the gallery with tan bands and dark many-light windows
        for p,q in(((ne,yn),(ne,yc)),((nw,yc),(nw,yn))):
            with edge(b,p,q):wl(b,yn-yc,0,H+PH,'zh_panel',[]);joints(b,yn-yc)
        with edge(b,(ne,yc),(nw,yc)):
            Lg=ne-nw;D=Lg/2;ops=[(0,Lg,z+1.05,z+2.5,wn(14,1,'iron',.12,'zh_tan',tz=.62,mul=.07,glass='glass')) for z in fl[1:]]
            ops+=[(D-1.1,D+1.1,Z0,Z0+2.4,None),(.6,D-1.8,Z0+1,Z0+2.3,wn(4,1,'iron',.12,'zh_tan',cage=True)),(D+1.8,Lg-.6,Z0+1,Z0+2.3,wn(4,1,'iron',.12,'zh_tan',cage=True))]
            wl(b,Lg,0,H+PH,'zh_tan',ops)
            if LV>=0:
                for z in fl[1:]:b.box(0,Lg,-.05,0,z+2.5,z+2.62,'zl_beige','nwe');b.box(0,Lg,-.07,0,z+.97,z+1.05,'zl_beige','nwe')
            with b.at(D-1.1,.35):
                leafdoor(b,0,2.2,Z0,Z0+2.4,0,'alu_grey',2,.5) if LV>=0 else q4(b,0,2.2,Z0,Z0+2.4,0,'glass')
            for q in([(D-1.1,0,Z0),(D-1.1,.35,Z0),(D-1.1,.35,Z0+2.4),(D-1.1,0,Z0+2.4)],[(D+1.1,0,Z0+2.4),(D+1.1,.35,Z0+2.4),(D+1.1,.35,Z0),(D+1.1,0,Z0)],[(D-1.1,0,Z0+2.4),(D-1.1,.35,Z0+2.4),(D+1.1,.35,Z0+2.4),(D+1.1,0,Z0+2.4)],[(D-1.1,0,Z0),(D+1.1,0,Z0),(D+1.1,.35,Z0),(D-1.1,.35,Z0)]):b.face(q,'conc')
            b.box(D-2.4,D+2.4,-3.0,0,3.35,3.55,'conc','n');b.box(D-2.4,D+2.4,-3.05,-2.9,3.3,3.7,'zl_beige','')
            for e in(-2.1,2.1):b.box(D+e-.15,D+e+.15,-2.85,-2.55,0,3.35,'conc','bt')
            steps(b,D-2.2,D+2.2,0,Z0,4,'conc')
        # south: projecting centre with loggias, balcony stacks beside it (inferred from the plan and the north side)
        def south(b,L,bal,wins):
            ops=[]
            for i,z in enumerate(fl):
                for x,w in wins:ops.append((x,x+w,z+.9,z+2.4,wn(3 if w>1.7 else 2,1,'alu_white',.12,'zh_panel',ac=.5,cage=i==0)))
                for x,w in bal:ops.append((x,x+w,z,z+FL,None))
            wl(b,L,0,H+PH,'zh_panel',ops)
            for x,w in bal:
                pr=.55
                for i,z in enumerate(fl):
                    b.box(x,x+w,-pr,.02,z,z+1.0,'zh_tan','n');b.box(x,x+w,-pr,.02,z+2.5,z+FL,'zh_tan','n')
                    with b.at(x,-pr+.05):wn(max(3,round(w/.75)),1,'alu_white',.05,'zh_tan',tz=.72)(b,0,w,z+1.0,z+2.5)
                    for a,c in(((x+.04,.02),(x+.04,-pr+.05)),((x+w-.04,-pr+.05),(x+w-.04,.02))):
                        with edge(b,a,c):wn(1,1,'alu_white',.03,'zh_tan')(b,0,pr-.03,z+1.0,z+2.5)
                    post2(b,x,x+w,-pr,z+1.0,z+2.5)
            joints(b,L)
        a=bw-xw;c=xe-be
        with edge(b,(xw,ys),(bw,ys)):south(b,a,[(1.4,3.6)],[(a-3.2,1.7)]);ribs(b,.15,1.2,Z0,H);ribs(b,a-1.2,a-.15,Z0,H)
        with edge(b,(be,ys),(xe,ys)):south(b,c,[(c-1.4-3.6,3.6)],[(1.5,1.7)]);ribs(b,c-1.2,c-.15,Z0,H);ribs(b,.15,1.2,Z0,H)
        W_=be-bw
        with edge(b,(bw,yb),(be,yb)):south(b,W_,[(W_/2-1.7,3.4)],[(.7,1.5),(W_-2.2,1.5)])
        for p,q in(((bw,ys),(bw,yb)),((be,yb),(be,ys))):
            with edge(b,p,q):wl(b,ys-yb,0,H+PH,'zh_panel',[]);ribs(b,.2,ys-yb-.2,Z0,H);joints(b,ys-yb)
        parapet(b,P,H,PH,'roof_mid','zh_panel')
        # lift and machine storey: beige panels, pairs of narrow windows, flush with the gallery wall
        hx0,hx1,hy0,hy1=nw+2.4,ne+2.1,-4.2,yc-.02;hz=H+5.6
        for p,q in(((hx0,hy0),(hx1,hy0)),((hx1,hy0),(hx1,hy1)),((hx1,hy1),(hx0,hy1)),((hx0,hy1),(hx0,hy0))):
            Lh=math.dist(p,q);n=4 if Lh>11 else 2
            with edge(b,p,q):
                ops=[(x0,x0+.42,H+2.6,H+3.9,wn(1,1,'zl_brown',.14,'zl_beige')) for k in range(n) for x0 in(Lh*(k+.5)/n-.55,Lh*(k+.5)/n+.13)]
                wl(b,Lh,H,hz,'zl_beige',ops)
                if LV>0:
                    for k in range(1,4):q4(b,0,Lh,H+1.4*k-.012,H+1.4*k+.012,-.004,'zh_joint')
                    for k in range(1,n):q4(b,Lh*k/n-.012,Lh*k/n+.012,H,hz,-.005,'zh_joint')
        parapet(b,R(hx0,hx1,hy0,hy1),hz-.35,.35,'roof_mid','zl_beige')
        if LV>=0:
            s.ac(hx0-4,-1,H,3);s.ac(hx1+1.2,1,H,2);b.box(xw+2.5,xw+6,ys+3,ys+6.5,H,H+2.4,'zl_beige','b')
            for x,y in((hx0+2,0),(hx1-3,-2)):b.box(x,x+.8,y,y+.8,hz-.35,hz+.5,'conc','b')
            b.tube((hx1-1,hy1-1,hz-.3),(hx1-1,hy1-1,hz+5),.05,'steel',5)
    return f
# ------------------------------------------------------------------ 熊知行楼 (老年活动中心): dark red brick, white 1.9 m eaves, blue-mullioned glass (seen, ref/z_zhaolan/熊知行樓)
def tridorm(s,x,y,z,r,w,h,slope,tile):
    """triangular dormer: glazed gable with white edges; (x,y,z) foot on the slope, front to local -y"""
    b=s.b;k=w/2
    with b.at(x,y,z,r):
        yb=h/slope;b.face([(-k,0,-.1),(k,0,-.1),(0,0,h)],'glass')
        for d in(-1,1):
            f=[(d*(k+.2),-.22,-.12),(0,-.22,h+.1),(0,yb+.3,h+.1),(d*(k+.2),.0,-.12)];b.face(f if d<0 else f[::-1],tile)
            f=[(d*(k+.2),-.24,-.3),(0,-.24,h-.1),(0,-.24,h+.12),(d*(k+.2),-.24,-.1)];b.face(f if d<0 else f[::-1],'white')
            if LV>0:f=[(d*(k+.2),-.24,-.1),(0,-.24,h+.12),(0,-.15,h+.12),(d*(k+.2),-.15,-.1)];b.face(f if d<0 else f[::-1],'white')
            if LV>0:f=[(d*(k+.2),-.24,-.3),(d*(k+.2),0,-.3),(0,0,h-.1),(0,-.24,h-.1)];b.face(f if d<0 else f[::-1],'white')
        if LV>0:b.box(-.04,.04,-.05,0,-.1,h-.1,'white','nbt');b.box(-k*.55,k*.55,-.05,0,h*.42,h*.42+.07,'white','n')
def bigglass(nx,rows,fr='zh_blue',tilt=None):
    """blue framed curtain window with a row of open white hoppers"""
    def f(b,x0,x1,z0,z1):
        d=.18 if LV>=0 else 0
        if LV>=0:
            for q in([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],[(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)],[(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)]):b.face(q,'white')
        with b.at(x0,d):
            curtain(b,0,x1-x0,z0,z1,nx,rows,0,'glass_b',fr,.055,.09)
            if tilt and LV>0:
                n=max(1,nx//1);w=(x1-x0)/n;zt=z0+(z1-z0)*tilt
                for i in range(n):b.face([(i*w+.05,-.55,zt-.52),((i+1)*w-.05,-.55,zt-.52),((i+1)*w-.05,-.1,zt),(i*w+.05,-.1,zt)],'white');b.face([(i*w+.05,-.1,zt-.03),((i+1)*w-.05,-.1,zt-.03),((i+1)*w-.05,-.55,zt-.55),(i*w+.05,-.55,zt-.55)],'white')
    return f
def xiong(s):
    b=s.b;M='zh_darkbrick';ZE=9.7;o=1.9;TH=.62;SL=.46;zp=.75;T='tile_brown'
    E=(8.4,30.2,-20.8,19.2);Wx=(-30.4,8.4,.8,14.2);P=[(Wx[0],Wx[2]),(E[0],Wx[2]),(E[0],E[2]),(E[1],E[2]),(E[1],E[3]),(E[0],E[3]),(E[0],Wx[3]),(Wx[0],Wx[3])];zs=ZE-TH
    def courses(b,L):  # faint horizontal joints of the brickwork keep the big blank walls alive
        if LV>1:
            for k in range(1,int(zs/.6)):q4(b,0,L,k*.6-.01,k*.6+.01,-.003,'zh_brickln')
    # north front of the east wing: blank pier with the name, tall glass between white posts, brick pier
    with edge(b,(E[1],E[3]),(E[0],E[3])):
        L=E[1]-E[0];z0,z1=3.75,zs-.35;zd=3.35;x=5.6
        ops=[(x,x+1.9,z0,z1,bigglass(2,7,tilt=.27)),(x+2.35,x+7.05,z0,z1,bigglass(4,7,tilt=.27)),(x+7.5,x+9.4,z0,z1,bigglass(2,7)),(x+2.35,x+7.05,zp,zd,None),(x+7.5,x+9.4,zp,zd,wn(2,2,'zh_blue',.18,'white'))]
        ops+=[(17.6,20.4,1.6,3.4,wn(3,1,'zh_blue',.18,'white',ac=1)),(17.6,20.4,5.6,8.2,bigglass(3,3))]
        wl(b,L,0,zs,M,ops);courses(b,5.2)
        for a,c in((x+1.9,x+2.35),(x+7.05,x+7.5)):b.box(a,c,-.12,.18,zp,z1,'white','nbt')
        b.box(x-.15,x+9.55,-.06,0,z1,zs,'white','n');b.box(x-.12,x+9.52,-.1,0,z0-.16,z0,'white','n')
        # recessed doors
        with b.at(x+2.35,.6):
            leafdoor(b,0,4.7,zp,zd,0,'zh_blue',4,.6) if LV>=0 else q4(b,0,4.7,zp,zd,0,'glass')
        a,c=x+2.35,x+7.05
        for q in([(a,0,zp),(a,.6,zp),(a,.6,zd),(a,0,zd)],[(c,0,zd),(c,.6,zd),(c,.6,zp),(c,0,zp)],[(a,0,zd),(a,.6,zd),(c,.6,zd),(c,0,zd)],[(a,0,zp),(c,0,zp),(c,.6,zp),(a,.6,zp)]):b.face(q,'white')
        # flat white canopy with open trellis
        cx0,cx1,cy=x-.3,x+9.7,-4.6;cz=3.5
        if LV>=0:
            for u,v,p,q in((cx0,cx1,cy,cy+.35),(cx0,cx1,-.35,-.0),(cx0,cx0+.35,cy+.35,-.35),(cx1-.35,cx1,cy+.35,-.35)):b.box(u,v,p,q,cz-.12,cz+.28,'zh_canopy','')
            b.box(cx0+.35,cx1-.35,-1.7,-.35,cz+.05,cz+.2,'zh_canopy','n')
            n=9
            for i in range(1,n):xx=cx0+(cx1-cx0)*i/n;b.box(xx-.06,xx+.06,cy+.35,-1.7,cz-.05,cz+.2,'zh_canopy','ns')
            b.box(cx0-.05,cx1+.05,cy-.05,cy+.02,cz-.17,cz+.33,'zh_canopy','')
        else:b.box(cx0,cx1,cy,0,cz-.12,cz+.28,'zh_canopy','n')
        b.box(4.3,17.2,-3.6,0,0,zp,'granite','nb')
        n=5
        for i in range(n-1):b.box(6.4,17.2,-3.6-.33*(n-1-i),-3.6,zp*i/n,zp*(i+1)/n,'granite','nb')
        # ramp with blue rails along the pier
        b.face([(-3.2,-3.6,.02),(4.3,-3.6,zp),(4.3,-2.1,zp),(-3.2,-2.1,.02)],'conc');b.face([(-3.2,-3.6,0),(4.3,-3.6,0),(4.3,-3.6,zp),(-3.2,-3.6,.02)],'granite');b.face([(4.3,-2.1,0),(-3.2,-2.1,0),(-3.2,-2.1,.02),(4.3,-2.1,zp)],'granite')
        for y in(-3.55,-2.15):rail(b,(-3.1,y),(4.3,y),.02,zp,'zh_blue',1.5)
        rail(b,(4.4,-3.55),(6.3,-3.55),zp,zp,'zh_blue')
        for xx in(13.6,):rail(b,(xx,-3.65),(xx,-5.1),zp,.1,'zh_blue',1.4)
        if LV>0:
            for i,ch in enumerate('熊知行楼'):text(b,ch,3.0,0,6.9-i*.95,.78,'gold',XING,.08)
            for u,w in((15.4,1.3),(16.9,2.4)):b.box(u-.0,u+w*.5+.2,-.08,0,1.6,2.9,'zl_steel','n');q4(b,u+.05,u+w*.5+.15,1.65,2.85,-.085,'zl_red')
    # east side: brick piers, white strips over recessed brick, tall blue windows, side door under a white band
    with edge(b,(E[1],E[2]),(E[1],E[3])):
        L=E[3]-E[2];ops=[];n=6;bw=(L-4.6)/n
        for i in range(n):
            x=.6+bw*i
            if i<n-1:ops+=[(x+.55,x+bw-.55,4.4,zs-.5,bigglass(4,5,tilt=.3 if i%2 else None)),(x+.55,x+bw-.55,zp+.2,3.5,bigglass(4,3) if i!=n-2 else None)]
        wl(b,L,0,zs,M,ops);courses(b,L)
        x=.6+bw*(n-2)
        with b.at(x+.55,.3):
            w=bw-1.1;leafdoor(b,0,w,zp+.2,3.5,0,'zh_blue',4,.7) if LV>=0 else q4(b,0,w,zp+.2,3.5,0,'glass')
        a,c=x+.55,x+bw-.55
        for q in([(a,0,zp+.2),(a,.3,zp+.2),(a,.3,3.5),(a,0,3.5)],[(c,0,3.5),(c,.3,3.5),(c,.3,zp+.2),(c,0,zp+.2)],[(a,0,3.5),(a,.3,3.5),(c,.3,3.5),(c,0,3.5)]):b.face(q,'white')
        b.box(x+.2,x+bw-.2,-1.5,0,3.55,4.3,'white','n');steps(b,x+.2,x+bw-.2,0,zp+.2,6,'granite')
        if LV>0:text(b,'清华大学老年学研究中心',x+bw/2,-1.5,3.78,.36,'ink',XING,.03)
        for i in range(n+1):
            x=.6+bw*i
            if LV>=0 and i<n:b.box(max(.05,x-.42),x+.42,-.3,0,0,zs,M,'nbt')
        x=.6+bw*(n-1)+.6 # blank bay near the corner with five white strips
        for k in range(5):b.box(x,L-3.3,-.05,0,5.2+k*.72,5.3+k*.72,'white','n')
    # south end and courtyard side
    with edge(b,(E[0],E[2]),(E[1],E[2])):
        L=E[1]-E[0];ops=[];n=4;bw=(L-3)/n
        for i in range(n):x=1.5+bw*i;ops+=[(x+.5,x+bw-.5,4.5,zs-.6,bigglass(4,4)),(x+.5,x+bw-.5,1.3,3.5,bigglass(4,2))]
        wl(b,L,0,zs,M,ops);courses(b,L)
    with edge(b,(E[0],Wx[2]),(E[0],E[2])):
        L=Wx[2]-E[2];ops=[];n=4;bw=(L-1)/n
        for i in range(n):x=.5+bw*i;ops+=[(x+.7,x+bw-.7,4.6,zs-.6,bigglass(3,4)),(x+.7,x+bw-.7,1.3 if i!=1 else zp,3.5,bigglass(3,2))]
        wl(b,L,0,zs,M,ops);courses(b,L)
        steps(b,1.0+bw,bw*2,0,zp,5,'granite')
    # west wing: three storeys of smaller windows, white shelf balconies on the south (sat)
    def row(b,L,n,g=(1.1,3.9,6.7),w=2.0,h=1.75,skip=()):
        bw=L/n;ops=[(bw*i+bw/2-w/2,bw*i+bw/2+w/2,z,z+h if z+h<zs-.3 else zs-.3,wn(3,1,'zh_blue',.16,'white',sill='white',tz=.7,ac=.18)) for z in g for i in range(n) if (i,z) not in skip];wl(b,L,0,zs,M,ops);courses(b,L)
    L=Wx[1]-Wx[0]
    with edge(b,(Wx[0],Wx[2]),(Wx[1],Wx[2])):
        row(b,L,11)
        for a,c in((2.2,9.2),(9.8,15.6),(20.5,24.5)):
            b.box(a,c,-1.3,0,3.35,3.55,'white','n');rail(b,(a+.05,-1.25),(c-.05,-1.25),3.55,3.55,'zh_blue',1.4)
        steps(b,16.6,20,0,zp,5,'granite');b.box(16.4,20.2,-1.6,0,3.2,3.45,'white','n')
    with edge(b,(Wx[0],Wx[3]),(Wx[0],Wx[2])):row(b,Wx[3]-Wx[2],3)
    ya=E[3]+.9 # the low range in front of the north side starts west of the entrance wing
    with edge(b,(E[0],E[3]),(E[0],Wx[3])):wl(b,E[3]-Wx[3],0,zs,M,[])
    with edge(b,(E[0],Wx[3]),(Wx[0],Wx[3])):
        n=11;bw=L/n;wl(b,L,0,zs,M,[(bw*i+bw/2-1.1,bw*i+bw/2+1.1,6.1,8.4,wn(3,1,'zh_blue',.16,'white',tz=.7)) for i in range(n)])
    x0,x1,y0,y1=Wx[0]+3.5,E[0],Wx[3],E[3];zl=4.9
    with edge(b,(x1,y1),(x0,y1)):
        Ln=x1-x0;ops=[];n=8;bw=(Ln-4.4)/n
        for i in range(n):x=4.2+bw*i;ops.append((x+.5,x+bw-.5,1.3,3.9,wn(3,2,'zh_blue',.16,'white',sill='white',ac=.3)))
        wl(b,Ln,0,zl-.35,M,ops);courses(b,Ln)
        if LV>0:
            for u,w in((.6,1.2),(2.1,1.7)):b.box(u,u+w,-.08,0,1.5,2.8,'zl_steel','n');q4(b,u+.05,u+w-.05,1.55,2.75,-.085,'zl_red')
    with edge(b,(x0,y1),(x0,y0)):wl(b,y1-y0,0,zl-.35,M,[(1.6,3.6,1.3,3.6,wn(3,1,'zh_blue',.16,'white'))])
    # low roof: tiled skirt rising to a flat white-railed deck
    b.sweep([(x1,y1+.01),(x0,y1+.01),(x0,y0)],[(0,zl-.35),(1.25,zl-.35),(1.25,zl-.05),(1.3,zl-.03)],'white');b.sweep([(x1,y1+.01),(x0,y1+.01),(x0,y0)],[(1.3,zl-.03),(-.9,zl+.75),(-1.0,zl+.75),(-1.0,zl+.25)],T)
    topq(b,x0+.9,x1,y0,y1-.9,zl+.3,'roof_pale')
    # main roof
    eaves(b,P,ZE,o,TH);b.sweep(P,[(o+.02,ZE-.16),(o+.12,ZE-.14),(o+.12,ZE+.06),(o,ZE+.08),(o,ZE-.02)],'white',True)
    b.sweep(P,[(0,zs-.45),(.06,zs-.43),(.06,zs-.28),(0,zs-.26)],'white',True)
    hiproof(s,P,ZE,SL,o,T,.12)
    zr=lambda d:ZE+(d+o)*SL
    for x in(-23.6,-15.9,-8.3,-.8):tridorm(s,x,Wx[2]+2.6,zr(2.6),0,3.0,1.6,SL,T);tridorm(s,x,Wx[3]-2.6,zr(2.6),180,3.0,1.6,SL,T)
    for y in(11.2,4.8,-1.6,-8.0):tridorm(s,E[1]-4.2,y,zr(4.2),90,3.1,1.65,SL,T)
    for y in(-3.2,-10.2):tridorm(s,E[0]+2.6,y,zr(2.6),-90,3.1,1.65,SL,T)
    xm=(E[0]+E[1])/2
    for y,r in((E[3]-4.2,180),(E[2]+4.2,0)):tridorm(s,xm,y,zr(4.2),r,3.2,1.7,SL,T)
    if LV>=0: # white rain pipes: elbow from the eave back to the wall
        for p,q,xs in(((E[1],E[3]),(E[0],E[3]),(5.25,15.6)),((E[1],E[2]),(E[1],E[3]),(E[3]-E[2]-3.0,))):
            with edge(b,p,q):
                for x in xs:b.tube((x,-o+.25,zs+.02),(x,-o+.25,zs-.45),.06,'white',6);b.tube((x,-o+.25,zs-.45),(x,-.12,zs-.95),.06,'white',6);b.tube((x,-.12,zs-.95),(x,-.12,.1),.06,'white',6)
def xiong_sign(b0):
    """white stone name wall before the entrance (seen): 7.6 x 3 m with a square opening"""
    b=B('zh_xiong_sign');i=226632802;cx,cy=world(i,28.6,27.2)
    b.at(cx,cy,0,s_deg(i)+180);W,H=7.6,3.0;h=rect(1.95,4.35,1.05,2.4);h0=[(x-W/2,z) for x,z in h];w=[(x-W/2,z) for x,z in rect(0,W,.42,H)]
    b.box(-W/2+.12,W/2-.12,-.27,.27,0,.42,'conc','bt');b.xz(w,-.36,.36,'zh_stonew',[h0])
    if LV>1:
        for x in(1.95,4.35,5.98):
            for z0,z1 in(((.42,1.05),(2.4,H)) if x<5 else ((.42,H),)):q4(b,x-W/2-.006,x-W/2+.006,z0,z1,-.363,'zh_joint')
        for z in(1.05,2.4):
            for u,v in((0,1.95),(4.35,W)):q4(b,u-W/2,v-W/2,z-.006,z+.006,-.363,'zh_joint')
    if LV>0:text(b,'清华大学',5.95-W/2,-.36,1.88,.52,'zh_sign_r',XING,.03);text(b,'老年学研究中心',5.95-W/2,-.36,1.28,.36,'zh_sign_r',XING,.03)
    b.pop();return b.build()
def s_deg(i):return math.degrees(angle(BLD[i]['outer'][0]))
# ------------------------------------------------------------------ 邮局 (三层, arch on the parapet; seen, ref/z_zhaolan/照瀾院.jpg and 清華大學照瀾院.jpg). Front = north
def slabjoints(b,L,z0,z1,xs,zs,m='zh_joint',y=-.004,skip=()):
    if LV<1:return
    for z in zs:q4(b,0,L,z-.014,z+.014,y,m)
    for x in xs:q4(b,x-.014,x+.014,z0,z1,y-.002,m)
def post(s):
    b=s.b;x0,x1,y0,y1=-19.8,11.6,-8.0,5.4;H=11.9;PT=13.3;M='zh_beige2'
    pr=wn(2,1,'alu_white',.16,M,sill=M,ac=.45);dk=wn(1,1,'alu_grey',.16,M,glass='glass')
    with edge(b,(x1,y1),(x0,y1)):
        L=x1-x0;c=L/2;ops=[]
        for z in(6.35,9.75):
            for d in((0,) if z>9 else ())+(-13.2,-10.7,-7.4,-4.9,4.9,7.4,10.7,13.2):ops.append((c+d-.62,c+d+.62,z,z+1.5,wn(2,1,'alu_white',.16,M,sill=M,ac=.5,cage=z<9)))
        ops+=[(c-9.9,c-7.8,1.55,3.75,dk),(c-6.4,c-4.3,1.55,3.75,dk),(c-13.6,c-11.6,1.55,3.75,dk),(c+4.6,c+6.2,1.55,3.75,dk),(c+11.4,c+14.0,1.55,3.75,dk),(c+7.5,c+9.6,.15,3.2,None),(c-3.3,c+3.3,.15,4.6,None)]
        wl(b,L,0,PT,M,ops)
        with b.at(c+7.5,.25):leafdoor(b,0,2.1,.15,3.2,0,'zl_brown',2,.7) if LV>=0 else q4(b,0,2.1,.15,3.2,0,'glass')
        for a,e,z in((c+7.5,c+9.6,3.2),(c-3.3,c+3.3,4.6)):
            for q in([(a,0,.15),(a,.25,.15),(a,.25,z),(a,0,z)],[(e,0,z),(e,.25,z),(e,.25,.15),(e,0,.15)],[(a,0,z),(a,.25,z),(e,.25,z),(e,0,z)],[(a,0,.15),(e,0,.15),(e,.25,.15),(a,.25,.15)]):b.face(q,M)
        # post office front: tiled wall with a dark slot, glazed door at its left end, poster boards
        with b.at(c-3.3,.25):
            q4(b,0,6.6,.15,4.6,0,'tile_beige')
            if LV>0:
                for k in range(1,11):q4(b,k*.6-.008,k*.6+.008,.15,4.6,-.003,'zh_joint')
                for k in range(1,8):q4(b,0,6.6,.15+k*.6-.008,.15+k*.6+.008,-.003,'zh_joint')
                b.box(.8,5.9,-.12,0,3.55,4.35,'alu_grey','n')
                for k in range(4):q4(b,.92+k*1.23,.92+k*1.23+1.15,3.62,4.28,-.125,'white')
            q4(b,3.1,3.6,.15,3.4,-.006,'glass')
            with b.at(0,-.04):leafdoor(b,.02,.78,.15,2.9,0,'frame_white',1,.5) if LV>=0 else None
        z=[1.0,4.35,5.15,7.9,9.0,11.35,12.3];slabjoints(b,L,.2,PT-.05,[1.3,3.55,6.35,9.4,12.6,c+3.1,c+6.15,L-6.3,L-3.6,L-1.3],z)
        # projecting centre strip above the canopy carries the arch
        w=3.5;zc=12.1;b.box(c-w+.25,c-.62-.35,-.35,0,8.35,zc,M,'nb');b.box(c+.97,c+w-.25,-.35,0,8.35,zc,M,'nb')
        n=18 if LV>0 else 8;o=[(c+w*.93*math.cos(math.pi*i/n),zc+w*.93*math.sin(math.pi*i/n)) for i in range(n+1)];h=[(c+2.15*math.cos(math.pi*i/n),zc+.35+2.15*math.sin(math.pi*i/n)) for i in range(n+1)]
        b.xz([(c-w*.93,zc-.5),(c+w*.93,zc-.5)]+o,-.55,.35,M,[h[::1]])
        b.box(c-.65,c+.65,-.25,.25,zc+.36,zc+1.55,'zh_ware','b')
        if LV>0:
            for i in range(1,6):
                a=math.pi*i/6;b.face([(c+r*math.cos(a+e),-.555,(zc if r>3 else zc+.35)+r*math.sin(a+e)) for r,e in((2.2,-.006),(3.08,-.004),(3.08,.004),(2.2,.006))],'zh_joint')
        # green canopy: deep box with a soffit running back to the wall
        G='zh_postgreen';a,e=c-5.9,c+5.9;zb,zt=6.25,8.35;d=3.4
        for q,m in(([(a,-d,zb),(e,-d,zb),(e,-d,zt),(a,-d,zt)],G),([(a,0,zb),(a,-d,zb),(a,-d,zt),(a,0,zt)],G),([(e,-d,zb),(e,0,zb),(e,0,zt),(e,-d,zt)],G),([(a,-d,zt),(e,-d,zt),(e,0,zt),(a,0,zt)],'roof_mid'),([(a+2.2,0,zb-1.25),(e-2.2,0,zb-1.25),(e,-d,zb),(a,-d,zb)],'conc'),([(a,-d,zb),(a,0,zb),(a+2.2,0,zb-1.25)],'conc'),([(e,0,zb),(e,-d,zb),(e-2.2,0,zb-1.25)],'conc')):b.face(q,m)
        if LV>0:
            b.box(a-.04,e+.04,-d-.04,-d,zb-.04,zb+.05,'zl_steel','');b.box(a-.04,e+.04,-d-.04,-d,zt-.05,zt+.04,'zl_steel','')
            text(b,'中国邮政',c+.9,-d,zb+1.0,.85,'yellow',HEI,.05,1.12);text(b,'CHINA POST',c+.9,-d,zb+.42,.46,'yellow','/System/Library/Fonts/Helvetica.ttc',.04,1.1)
            for k in range(3): # stylised postal emblem
                b.xz([(c-3.35+k*.0,zb+.45+k*.42),(c-2.35,zb+.45+k*.42),(c-2.15,zb+.72+k*.42),(c-3.15,zb+.72+k*.42)],-d-.05,-d,'yellow')
            b.tube((e-1.6,-1.4,5.3),(e-2.1,-.15,3.9),.05,'white',6);b.tube((e-2.1,-.15,3.9),(e-2.1,-.15,.1),.05,'white',6)
            for x,r in((a+1.0,.42),):b.ball(r*.9,x,-d+.5,5.35,'zh_lantern',12);b.tube((x,-d+.5,5.7),(x,-d+.5,zb),.012,'iron',4)
        # shop boards left and right
        def board(x,y,z0,z1,m):b.box(x,y,-.28,0,z0,z1,m,'n')
        board(c-11.2,c-4.0,4.15,5.75,'zh_purple');board(c-15.4,c-11.3,4.15,5.75,'yellow');board(c+3.9,L-.3,4.75,6.15,'zh_offw');board(c+3.9,L-.3,3.95,4.65,'zh_ledboard')
        if LV>0:
            text(b,'清华大学·青春驿站',c-7.9,-.28,4.95,.55,'white',HEI,.03);text(b,'Tsinghua University   Youth Dream',c-7.9,-.29,4.45,.24,'white','/System/Library/Fonts/Helvetica.ttc',.0)
            text(b,'ICBC',c+6.0,-.28,5.12,.72,'ink','/System/Library/Fonts/Supplemental/Arial Bold.ttf',.03);text(b,'中国工商银行',c+11.3,-.28,5.1,.72,'ink',HEI,.03);b.lathe([(.42,0),(0,0)],'zh_sign_r',20) if 0 else None
            for r,m,yy in((.5,'zh_sign_r',-.285),(.40,'zh_offw',-.29),(.33,'zh_sign_r',-.295)):b.fill([(c+8.3+r*math.cos(k*math.pi/10),yy,5.45+r*math.sin(k*math.pi/10)) for k in range(20)],m)
            text(b,'工银服务 个人账户贵金属 多种业务欢迎垂询',c+9.4,-.292,4.12,.36,'zl_led',HEI,.0)
            for x in(c-6.6,c+6.4):b.lathe([(.38,0),(.42,.22),(.95,.78),(1.0,.86),(.88,.86),(.8,.66),(0,.66)],'conc',18,x,-3.6) # stone bowls by the front
            b.box(c-3.95,c-3.2,-1.7,-1.0,0,2.35,'zh_postgreen','b');b.box(c-3.85,c-3.3,-1.72,-1.7,1.2,2.1,'white','n')
        steps(b,c+6.9,c+10.2,0,.15,1,'granite');b.box(c-3.6,c+3.6,-1.1,0,0,.15,'granite','nb')
    for p,q,n in(((x0,y1),(x0,y0),3),((x1,y0),(x1,y1),3)):
        with edge(b,p,q):
            L=math.dist(p,q);ops=[(L*(k+.5)/n-.62,L*(k+.5)/n+.62,z,z+1.5,wn(2,1,'alu_white',.16,M,sill=M,ac=.4)) for z in((6.35,9.75) if p[0]==x1 else (1.7,6.35,9.75)) for k in range(n)]
            wl(b,L,0,PT,M,ops);slabjoints(b,L,.2,PT-.05,[L/3,2*L/3],[4.35,5.15,7.9,9.0,11.35,12.3])
    with edge(b,(x0,y0),(x1,y0)):
        L=x1-x0;ops=[(L*(k+.5)/11-.62,L*(k+.5)/11+.62,z,z+1.5,wn(2,1,'alu_white',.16,M,sill=M,ac=.5,cage=z<9)) for z in(1.7,6.35,9.75) for k in range(11) if (k,z) not in((3,1.7),(8,1.7))]
        ops+=[(L*(k+.5)/11-.75,L*(k+.5)/11+.75,.15,2.75,wn(2,1,'zl_brown',.2,M,tz=.8)) for k in(3,8)];wl(b,L,0,PT,M,ops);slabjoints(b,L,.2,PT-.05,[L*k/11 for k in range(1,11)],[4.35,5.15,7.9,9.0,11.35,12.3])
        for k in(3,8):b.box(L*(k+.5)/11-1.2,L*(k+.5)/11+1.2,-1.2,0,2.95,3.1,'conc','n')
    parapet(b,R(x0,x1,y0,y1),H,PT-H-.12,'roof_mid',M,M)
    if LV>=0:s.clutter(R(x0,x1,y0,y1),H,5)
    # low annex on the east: savings bank with a green fascia, set on a small terrace
    ax0,ax1=x1+.02,17.3;ay=y1-2.2;zt=4.6
    for p,q in(((ax0,y0+.6),(ax1,y0+.6)),((ax1,y0+.6),(ax1,ay)),((ax1,ay),(ax0,ay))):
        with edge(b,p,q):
            L=math.dist(p,q)
            if q[0]==ax0:
                ops=[(.4,2.1,.6,3.1,wn(2,1,'iron',.15,'stone_grey')),(2.6,5.0,.45,3.1,wn(2,1,'alu_grey',.4,'stone_grey',tz=.8))];wl(b,L,0,zt,'zh_ledboard',ops);b.box(-.1,L-.05,-1.1,0,3.2,4.5,'zh_postgreen','n')
                if LV>0:text(b,'中国邮政储蓄银行',L/2,-1.1,3.95,.40,'gold',HEI,.03);text(b,'POSTAL SAVINGS BANK OF CHINA',L/2,-1.112,3.55,.17,'gold','/System/Library/Fonts/Helvetica.ttc',.0)
                b.box(-.3,L-.05,-4.2,0,0,.45,'granite','nb')
                for i in range(2):b.box(.3,L-.4,-4.2-.35*(2-i),-4.2,.15*i,.15*(i+1),'granite','nb')
            else:wl(b,L,0,zt,M,[(L*(k+.5)/4-.8,L*(k+.5)/4+.8,1.2,2.9,wn(2,1,'alu_white',.14,M)) for k in range(4)] if L>12 else [])
    parapet(b,R(ax0,ax1,y0+.6,ay),4.3,.3,'roof_dark',M);b.box(ax0+.2,ax1-.3,-1.6,ay-.3,4.32,4.75,'membrane','b');b.box(ax0+.2,ax1-.5,y0+.9,-2.4,4.32,4.75,'membrane','b')
# ------------------------------------------------------------------ 服务楼: off-white jointed panels, 4 storeys (seen, ref/bld_student/清華園街道服務樓). Front = south
def fuwu(s):
    b=s.b;x0,x1,y0,y1=-10.2,27.8,-1.9,11.5;P0=1.05;F=3.45;H=P0+4*F;PT=H+.75;M='zh_panel2';L=x1-x0;c=L/2
    fl=[P0+F*k for k in range(4)];br=lambda n,**k:wn(n,1,'zl_brown',.18,'zh_offw',sill='zh_offw',tz=.68,**k)
    def face(b,L,xs,front=False,door=()):
        ops=[]
        for i,z in enumerate(fl):
            for x,w in xs:
                if front and i==0 and abs(x-c)<2.5:continue
                if x in door and i==0:continue
                ops.append((x-w/2,x+w/2,z+(.85 if i else .75),z+2.45,br(3 if w>2 else 2) if i else wn(2,1,'alu_white',.18,'zh_offw',sill='zh_offw',cage=True)))
        if front:ops.append((c-1.75,c+1.75,P0,P0+2.75,None))
        for x in door:ops.append((x-.9,x+.9,P0-.6,P0+2.1,wn(2,1,'zl_brown',.25,M,tz=.8)))
        wl(b,L,0,PT,M,ops)
        if LV>0:
            for o in ops:
                if o[2]>P0+.3:
                    for a,e,u,v in((o[0]-.14,o[0],o[2],o[3]),(o[1],o[1]+.14,o[2],o[3]),(o[0]-.14,o[1]+.14,o[3],o[3]+.14)):b.box(a,e,-.05,0,u,v,'zh_offw','n')
        slabjoints(b,L,P0,PT-.05,[k*L/round(L/2.75) for k in range(1,round(L/2.75))],[z+d for z in fl for d in(0,1.75)]+[H])
        b.sweep([(0,0),(L,0)],[(.08,0),(.08,P0-.1),(0,P0)],'conc') if LV>=0 else None
        for x,w in xs:
            if RG.random()<.4 and abs(x-c)>2.5:acu(b,x+w/2+.65,P0+.35)
    with edge(b,(x0,y0),(x1,y0)):
        face(b,L,[(c,3.4)]+[(c+e*d,1.7) for e in(-1,1) for d in(5.4,9.0,12.6,16.4)],True)
        a,e=c-1.75,c+1.75;z0,z1=P0,P0+2.75;d=.4
        for q in([(a,0,z0),(a,d,z0),(a,d,z1),(a,0,z1)],[(e,0,z1),(e,d,z1),(e,d,z0),(e,0,z0)],[(a,0,z1),(a,d,z1),(e,d,z1),(e,0,z1)],[(a,0,z0),(e,0,z0),(e,d,z0),(a,d,z0)]):b.face(q,M)
        with b.at(a,d):leafdoor(b,0,3.5,z0,z1,0,'zl_brown',4,.65) if LV>=0 else q4(b,0,3.5,z0,z1,0,'glass')
        # canopy with a corrugated edge, gold name standing on it
        b.box(c-2.7,c+2.7,-1.7,0,z1+.35,z1+.75,'zh_offw','n');b.box(c-2.85,c+2.85,-1.9,0,z1+.75,z1+.95,'conc','n')
        if LV>0:
            for i in range(28):x=c-2.8+i*.205;b.box(x,x+.1,-1.94,-1.9,z1+.72,z1+.98,'zh_ware','n')
        if LV>=0:
            for ch,x in zip('服务楼',(-1.45,0,1.45)):text(b,ch,c+x,-1.45,z1+1.02,1.0,'gold',XING,.1)
        if LV>0:
            for e_,t1 in((-1,'中共清华大学清华园街道工作委员会'),(1,'清华大学清华园街道办事处')):
                x=c+e_*2.15;b.box(x-.17,x+.17,-.08,0,P0+.3,P0+2.55,'white','n');n=len(t1)
                for i,ch in enumerate(t1):text(b,ch,x,-.08,P0+2.4-(i+.6)*2.1/n,1.75/n,'ink',HEI,.01)
                x=c+e_*2.95;b.ball(.38,x,-1.2,z1-.1,'zh_lantern',12);b.cyl(.16,z1+.24,z1+.32,'gold',x,-1.2,8);b.tube((x,-1.2,z1-.75),(x,-1.2,z1-.45),.07,'gold',5);b.tube((x,-1.2,z1+.3),(x,-1.2,z1+.5),.012,'iron',4)
        b.box(c-3.2,c+3.2,-2.3,0,0,P0,'granite','nb')
        for i in range(6):b.box(c-3.2-.3*(5-i),c+3.2+.3*(5-i),-2.3-.36*(6-i),-2.3 if i<5 else -2.3,P0*i/7,P0*(i+1)/7,'granite','nb')
        for e_ in(-1,1):rail(b,(c+e_*3.15,-.1),(c+e_*3.15,-2.3),P0,P0,'zl_steel',1.1,4);rail(b,(c+e_*3.15,-2.35),(c+e_*4.7,-4.5),P0,.05,'zl_steel',1.1,4)
        if LV>=0:b.tube((c+3.9,-.08,.2),(c+3.9,-.08,PT),.055,'pipe',6)
    with edge(b,(x1,y1),(x0,y1)):face(b,L,[(L*(k+.5)/11,1.7) for k in range(11)],door=(L*2.5/11,L*8.5/11))
    with edge(b,(x1,y0),(x1,y1)):face(b,y1-y0,[((y1-y0)/2,1.7)])
    with edge(b,(x0,y1),(x0,y0)):face(b,y1-y0,[((y1-y0)/2,1.7)])
    parapet(b,R(x0,x1,y0,y1),H,.62,'roof_mid',M,'zh_offw')
    for x in(-7.4,2.2):
        b.box(x,x+4.6,4.2,9.8,H,H+2.7,M,'bt');parapet(b,R(x,x+4.6,4.2,9.8),H+2.6,.1,'roof_mid',M)
    if LV>=0:s.ac(14,4,H,2);s.ac(20,6,H,2)
    # the west leg of the OSM outline is an open terrace in the satellite picture (people with shadows on it)
    for k in range(3):b.box(-16+.35*k,-10.22,-6.5+.35*k,11.5-.35*k,.16*k,.16*(k+1),'granite','b')
# ------------------------------------------------------------------ 普吉1号楼: 6 storeys, red brick, beige jointed gables, grey fins (seen, ref/z_zhaolan/普吉院.jpg)
def puji1(s):
    b=s.b;x0,x1,y0,y1=-43.5,29.1,-5.8,8.6;F=2.8;P0=.55;H=P0+6*F;M='redbrick';G='zh_gable';C='zl_fin';L=x1-x0
    fl=[P0+F*k for k in range(6)];nU=5;u=L/nU
    for p,q in(((x0,y1),(x0,y0)),((x1,y0),(x1,y1))):
        with edge(b,p,q):
            l=y1-y0;w0=l*.36 if p[0]==x0 else l*.64-1.75
            wl(b,l,0,H,G,[(w0,w0+1.75,z+.9,z+2.4,wn(2,1,'alu_white' if i else 'iron',.14,'conc',cage=i==0)) for i,z in enumerate(fl)])
            if LV>=0:
                for z in fl[1:]:q4(b,0,l,z-.025,z+.025,-.004,'zh_joint');q4(b,0,l,z+1.35,z+1.38,-.004,'zh_joint') if LV>0 else None
                for x in(l*.27,l*.61):q4(b,x-.02,x+.02,P0,H,-.006,'zh_joint')
                x=l*.88 if p[0]==x0 else l*.12;b.box(x-.75,x+.75,-.05,0,7.1,7.75,'white','n');text(b,'普吉 1',x,-.05,7.24,.42,'zh_postgreen',HEI,.01) if LV>0 else None
    def long(b,L,north):
        ops=[];nb=5;bw=u/nb
        for k in range(nU):
            for j in range(nb):
                x=k*u+bw*(j+.5);st=north and j==2
                for i,z in enumerate(fl):
                    if st:
                        if i<5:ops.append((x-.6,x+.6,z+F-.35,z+F+.75,wn(2,1,'iron',.14,C)))
                        continue
                    t=(j+k)%2
                    if north or j in(0,2,4):w=1.75 if t else 1.45;ops.append((x-w/2,x+w/2,z+.9,z+2.4,wn(2 if w<1.6 else 3,1,'alu_white' if RG.random()<.7 else 'zl_brown',.13,'conc',lint='conc',ac=0 if north and i and (i+j+k)%2 else .55,cage=i==0)))
                    else:ops.append((x-1.35,x+1.35,z,z+F,None)) # enclosed balcony
        wl(b,L,0,H,M,ops)
        for k in range(nU):
            for j in range(nb):
                x=k*u+bw*(j+.5)
                if north and j==2: # stair bay in grey concrete with fins, porch box below
                    for e in(-1,1):b.box(x+e*(bw/2-.12)-.22,x+e*(bw/2-.12)+.22,-.45,0,P0,H,C,'nb')
                    for i in range(5):z=fl[i]+F;b.box(x-bw/2+.1,x-.62,-.10,0,z-1.7 if i else P0+2.4,z+1.1,C,'nwb');b.box(x+.62,x+bw/2-.1,-.10,0,z-1.7 if i else P0+2.4,z+1.1,C,'neb');b.box(x-.62,x+.62,-.10,0,z-1.7 if i else P0+2.4,z-.36,C,'nb')
                    b.box(x-bw/2-.35,x+bw/2+.35,-2.2,0,2.95,3.2,C,'n')
                    for e in(-1,1):b.box(x+e*(bw/2+.1)-.14,x+e*(bw/2+.1)+.14,-2.05,0,0,2.95,C,'nbt')
                    b.box(x-bw/2+.3,x+bw/2-.3,-2.0,0,0,.15,'conc','nb');q4(b,x-1.0,x+1.0,.15,2.6,-.012,'grille')
                    if LV>=0:leafdoor(b.at(x-.7,-.02),0,1.4,.15,2.35,0,'zl_brown',2,.35);b.pop()
                elif not north and j in(1,3) and LV<0:
                    b.box(x-1.35,x+1.35,-1.05,.02,P0-.08,H-.08,C,'n')
                    for z in fl:q4(b,x-1.25,x+1.25,z+1.0,z+2.45,-1.07,'glass')
                elif not north and j in(1,3):
                    for i,z in enumerate(fl):
                        b.box(x-1.35,x+1.35,-1.05,.02,z-.08,z+1.0,C if i%1==0 else M,'n');b.box(x-1.35,x+1.35,-1.05,.02,z+2.45,z+F-.08,C,'nt' if i<5 else 'n')
                        with b.at(x-1.35,-1.0):wn(4,1,'alu_white',.04,C,tz=.72)(b,0,2.7,z+1.0,z+2.45)
                        for a,c in(((x-1.32,.02),(x-1.32,-1.0)),((x+1.32,-1.0),(x+1.32,.02))):
                            with edge(b,a,c):wn(1,1,'alu_white',.03,C)(b,0,1.02,z+1.0,z+2.45)
                        post2(b,x-1.35,x+1.35,-1.05,z+1.0,z+2.45)
                        if i==0 and LV>0:cagef(b,x-1.3,x+1.3,z+.95,z+2.5,-1.0,.15)
                elif north and LV>=0:
                    for i,z in enumerate(fl):
                        if i and (i+j+k)%2:b.box(x-.55,x+.55,-.45,0,z+.35,z+.9,C,'n') # concrete boxes under the windows
        b.sweep([(0,0),(L,0)],[(.07,0),(.07,P0-.08),(0,P0)],'conc') if LV>=0 else None
        if LV>=0:
            for k in range(1,nU):b.tube((k*u,-.09,.1),(k*u,-.09,H),.055,'pipe',6)
    with edge(b,(x1,y1),(x0,y1)):long(b,L,True)
    with edge(b,(x0,y0),(x1,y0)):long(b,L,False)
    P=R(x0,x1,y0,y1);b.sweep(P,[(0,H-.02),(.55,H),(.55,H+.16),(.2,H+.3)],'conc',True);b.fill([(x+(.2 if x<0 else -.2)*-1,y+(.2 if y<0 else -.2)*-1,H+.3) for x,y in P],'roof_mid')
    if LV>=0:
        for k in range(nU):x=x0+u*(k+.5);b.box(x-.7,x+.7,3,4.2,H+.3,H+1.4,'conc','b');b.cyl(.09,H+.3,H+1.3,'pipe',x+4,1,6)
# ------------------------------------------------------------------ houses: hipped villas of 照澜院 and 新林院
def yardgate(b,xc,w=2.4,h=2.3,wall=2.2,tile=False):
    """gate in a yard wall along x (outside -y): brick piers on render bases, brown steel leaves, sheet hood (seen at 新林院8号)"""
    for e in(-1,1):b.box(xc+e*(w/2+.28)-.28,xc+e*(w/2+.28)+.28,-.12,.32,0,.75,'conc','b');b.box(xc+e*(w/2+.28)-.25,xc+e*(w/2+.28)+.25,-.08,.28,.75,h+.12,'redbrick','b')
    b.box(xc-w/2-.56,xc+w/2+.56,-.06,.26,h+.12,h+.75,'conc','')
    b.box(xc-w/2,xc+w/2,.06,.14,.05,h+.12,'zh_leafdoor','b')
    if LV>0:
        for k in range(2):
            a=xc-w/2+k*w/2
            for z0,z1 in((.25,.95),(1.1,2.1)):b.box(a+.12,a+w/2-.12,.03,.06,z0,z1,'zh_leafdoor','n')
        b.box(xc-.02,xc+.02,.04,.06,.05,h+.1,'iron','n');b.box(xc+.06,xc+.1,.0,.06,1.0,1.25,'steel','n')
    if LV>=0:
        f=[(xc-w/2-.75,-.95,h+.02),(xc+w/2+.75,-.95,h+.02),(xc+w/2+.75,-.06,h+.34),(xc-w/2-.75,-.06,h+.34)];b.face(f,'zh_bluesheet' if tile else 'zh_metal');b.face([(x,y,z-.03) for x,y,z in f[::-1]],'zh_metal')
        for p_,r_ in zip(f,f[1:]+f[:1]):b.face([(p_[0],p_[1],p_[2]-.03),(r_[0],r_[1],r_[2]-.03),r_,p_],'zh_metal')
def yardwall(b,p,q,gate=None,h=2.1,m='redbrick',plaque=None):
    """garden wall p->q, outside to the right of travel; gate = position along it"""
    L=math.dist(p,q)
    with edge(b,p,q):
        parts=[(0,L)] if gate is None else [(0,gate-1.75),(gate+1.75,L)]
        for a,c in parts:
            if c-a<.3:continue
            b.box(a,c,0,.24,0,.55,'conc','b');b.box(a,c,.02,.22,.55,h,m,'bt');b.box(a,c,-.06,.30,h,h+.12,'conc','')
        if gate is not None:yardgate(b,gate)
        if plaque and LV>0:b.box(gate+2.3,gate+3.3,-.05,.02,1.35,1.95,'ink','n');text(b,'新林院 8号',gate+2.8,-.05,1.55,.2,'steel',HEI,.01)
WV=lambda fr,lm,**k:wn(3,1,fr,.16,'conc',sill='conc',tz=.68,lint=lm,**k)
def villa(s,px,py,wall_='redbrick',n=0,annex=True,mir=False):
    """新林院 house: square hipped body and a lower cross bar sharing the south eave (sat); peak at (px,py) in the frame of the building"""
    b=s.b;zp=.55;ZE=3.75;SL=.78;o=.6;T='tile_brown';M=wall_;mx=-1 if mir else 1
    a=(-5.7,5.7);bb=(-8.9,10.0) if not mir else (-10.0,8.9);S,Nb,Na=-5.6,1.9,5.9
    P=[(bb[0],S),(bb[1],S),(bb[1],Nb),(a[1],Nb),(a[1],Na),(a[0],Na),(a[0],Nb),(bb[0],Nb)];b.at(px,py)
    fr=('frame_white','zl_brown','frame_green')[n%3];zs=ZE-.18
    for p,q,l in edges(P):
        with edge(b,p,q):
            ops=[];sth=p[1]==q[1]==S
            if sth:
                c=-p[0];ops=[(c-1.0,c+1.0,zp,zp+2.5,None)]+[(c+d-w/2,c+d+w/2,zp+.75,zp+2.45,WV(fr,'zh_offw' if n%2 else None)) for d,w in((-7.0*1,1.9),(-3.6,2.0),(3.6,2.0),(7.4,1.9)) if .4<c+d-w/2 and c+d+w/2<l-.4]
            elif l>4:
                k=max(1,round(l/3.8));ops=[(l*(i+.5)/k-.7,l*(i+.5)/k+.7,zp+.9,zp+2.4,WV(fr,None)) for i in range(k) if not(annex and p[1]==q[1]==Na and i==1)]
            wl(b,l,0,ZE+.25,M,ops);
            if LV>=0:b.sweep([(0,0),(l,0)],[(.07,0),(.07,zp-.08),(0,zp)],'conc')
            if sth:
                x=c-1.0;d=.3
                for q_ in([(x,0,zp),(x,d,zp),(x,d,zp+2.5),(x,0,zp+2.5)],[(x+2,0,zp+2.5),(x+2,d,zp+2.5),(x+2,d,zp),(x+2,0,zp)],[(x,0,zp+2.5),(x,d,zp+2.5),(x+2,d,zp+2.5),(x+2,0,zp+2.5)],[(x,0,zp),(x+2,0,zp),(x+2,d,zp),(x,d,zp)]):b.face(q_,'conc')
                with b.at(x,d):leafdoor(b,0,2,zp,zp+2.5,0,fr,2,.55) if LV>=0 else q4(b,0,2,zp,zp+2.5,0,'glass')
                steps(b,c-1.6,c+1.6,0,zp,3,'conc',.32,1.5)
                if LV>=0: # arched brick hood on two piers (published for No 8)
                    for e in(-1,1):b.box(c+e*1.45-.2,c+e*1.45+.2,-1.5,-1.1,zp,zp+2.0,M,'b')
                    n_=10 if LV>0 else 5;R0,R1=1.27,1.65;z0=zp+2.0;pt=lambda r,i:(c+r*math.cos(math.pi*i/n_),z0+.62*r/1.27*math.sin(math.pi*i/n_))
                    for i in range(n_):
                        A,B_,C,D_=pt(R0,i),pt(R1,i),pt(R1,i+1),pt(R0,i+1)
                        b.face([(A[0],-1.5,A[1]),(B_[0],-1.5,B_[1]),(C[0],-1.5,C[1]),(D_[0],-1.5,D_[1])],M);b.face([(B_[0],-1.5,B_[1]),(B_[0],0,B_[1]),(C[0],0,C[1]),(C[0],-1.5,C[1])],'conc');b.face([(A[0],0,A[1]),(A[0],-1.5,A[1]),(D_[0],-1.5,D_[1]),(D_[0],0,D_[1])],'zh_offw')
                    for x0_ in(c-R1,c+R0):b.face([(x0_,0,z0),(x0_+R1-R0,0,z0),(x0_+R1-R0,-1.5,z0),(x0_,-1.5,z0)],'conc')   # springing
    eaves(b,P,ZE,o,.18,'zh_offw','zh_offw')
    rroof(b,[Pitch(R(*r),ZE,SL,None,o) for r in maxrects(P)],T,.13)
    zr=ZE+(5.75+o)*SL
    if LV>=0:
        for x,y,h in((-3.4*mx,1.4,zr-.1),(6.6*mx,-1.6,ZE+4.6)):s.chimney(x,y,ZE+1.2,h,'redbrick',.75,.55)
    if annex: # flat-roofed kitchen at the back
        X0,X1,Y1=-3.5,2.9,8.0;z=2.85
        for p,q in(((X1,Na+.01),(X1,Y1)),((X1,Y1),(X0,Y1)),((X0,Y1),(X0,Na+.01))):
            with edge(b,p,q):l=math.dist(p,q);wl(b,l,0,z,M if n%2 else 'zh_offw',[(.7,1.6,.1,2.1,wn(1,1,fr,.1,'conc',tz=.7)),(3,4.2,1,2.1,wn(2,1,fr,.12,'conc'))] if l>5 else [])
        b.box(X0-.2,X1+.2,Na+.01,Y1+.25,z,z+.14,'conc','s')
    b.pop()
def xl(n,wall_='redbrick',mir=False):
    def f(s):q=ortho(s.fp);villa(s,.6,min(p[1] for p in q)+5.6,wall_,n,True,mir)
    return f
def xlyard(n,px,py,gate='w',wall_='redbrick'):
    """OSM outline is the garden: villa placed by its peak in the satellite picture, wall and gate on the outline"""
    def f(s):
        cx,cy=s.cx,s.cy;c,q=math.cos(math.radians(s.A)),math.sin(math.radians(s.A));dx,dy=px+1.3-cx,py+1.0-cy;x=dx*c+dy*q;y=-dx*q+dy*c
        X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];x0,x1,y0,y1=min(X),max(X),min(Y),max(Y);x=max(x0+9.4,min(x1-8.4,x)) if x1-x0>17 else x;y=max(y,y0+7.2)
        villa(s,x*.0+((x0+x1)/2-.4),y,wall_,n)
        P=R(x0-.5,x1+.5,y0,y1)
        for (p,q_,l),sd in zip(edges(P),'senw'):yardwall(s.b,p,q_,l*.5 if sd==gate else None,2.1+.1*(n%3),'redbrick' if n%2 else 'zh_offw')
    return f
def xlhouse(n,px,py):
    def f(s):
        c,q=math.cos(math.radians(s.A)),math.sin(math.radians(s.A));dx,dy=px+.9-s.cx,py+.9-s.cy;villa(s,dx*c+dy*q,-dx*q+dy*c,'redbrick',n)
    return f
def porch(m,fr):
    """open veranda bay: 1.7 m deep recess with a window in the back wall"""
    def f(b,x0,x1,z0,z1):
        d=1.7 if LV>=0 else .3
        for q in([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],[(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)]):b.face(q,m)
        b.face([(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],'zh_offw');b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],'conc')
        with b.at(x0,d):w=x1-x0;wl(b,w,z0,z1,m,[(.25,w-.25,z0+.8,z0+2.4,wn(3,2,fr,.1,'conc',tz=.7))])
    return f
def zlvilla(num):
    """照澜院 western houses: grey painted brick, wide hipped roof of weathered cement tile, glazed-in veranda with round columns on a terrace to the south (seen: 1号, 5号)"""
    def f(s):
        b=s.b;q=ortho(s.fp,1.3)
        if num==4:q=[(-14.8,12.0),(-8.0,12.0),(-8.0,-.6),(-4.8,-.6),(-4.8,7.3),(4.2,7.3),(4.2,-.6),(11.6,-.6),(11.6,3.8),(17.8,3.8),(17.8,-11.3),(11.6,-11.3),(11.6,-6.9),(-7.6,-6.9),(-7.6,-9.6),(-14.8,-9.6)]
        if area(q)<0:q=q[::-1]
        zp=.75;ZE=4.1;o=.75;SL=.56;M='zh_greypaint' if num==1 else GB;fr='frame_white';ys=min(p[1] for p in q)
        i0=max(range(len(q)),key=lambda i:(q[(i+1)%len(q)][0]-q[i][0])) # longest south wall = veranda
        for i,(p,r,l) in enumerate(edges(q)):
            with edge(b,p,r):
                if i==i0:
                    n=max(4,round(l/3.1));w=l/n;ops=[]
                    for k in range(n):
                        dr=k%4==1;solid=(k*7+num)%5==0
                        ops.append((k*w+.28,k*w+w-.28,zp,zp+2.75,porch(GB,fr)) if k%4==0 else (k*w+.28,k*w+w-.28,zp+(0 if dr else .8),zp+2.75,wn(3,1,fr if (k+num)%4 else 'zh_rust',.24,M,tz=.72)) if not solid else (k*w+.7,k*w+w-.7,zp+1.0,zp+2.4,wn(2,1,fr,.18,M,sill='conc')))
                    wl(b,l,0,ZE,M,ops)
                    for k in range(1,n):
                        if LV>=0:b.lathe([(.17,zp),(.15,zp+2.5),(.22,zp+2.62),(.22,zp+2.75)],'zh_offw',10 if LV>0 else 6,k*w,-.06)
                    b.box(-.3,l+.3,-2.4,0,0,zp,'conc','nb');b.box(-.36,l+.36,-2.46,-2.2,zp-.02,zp+.1,'granite','') if LV>0 else None
                    for k in range(n):
                        if k%4==1:
                            for j in range(4):b.box(k*w+.3,k*w+w-.3,-2.4-.32*(4-j),-2.4,zp*j/4,zp*(j+1)/4,'granite','nb')
                            if LV>0:rail(b,(k*w-w+.6,-2.3),(k*w+.2,-2.3),zp,zp,'zh_rust',1.0,2)
                    if LV>0:
                        for k in range(n):
                            if k%4 in(2,3):
                                m=int(w/.14)
                                for j in range(m):x=k*w+j*w/m;b.box(x-.012,x+.012,-2.32,-2.29,zp,zp+1.15,'zh_rust','nb')
                                b.box(k*w,k*w+w,-2.33,-2.28,zp+1.1,zp+1.16,'zh_rust','')
                else:
                    n=max(1,round(l/3.6)) if l>2.2 else 0;ops=[]
                    for k in range(n):
                        x=l*(k+.5)/n;w=1.15 if l>3 else .8
                        if p[1]==r[1] and p[0]>r[0] and k==n//2 and l>5:ops.append((x-.5,x+.5,zp,zp+2.3,wn(1,1,'zh_sign_b',.2,M,tz=.75,glass='zh_sign_b')));b.box(x-.9,x+.9,-1.1,0,0,zp,'conc','nb');b.box(x-.9,x+.9,-1.45,-1.1,0,zp/2,'conc','nb')
                        else:ops.append((x-w/2,x+w/2,zp+.9,zp+2.5,wn(2,1,fr,.18,M,sill='conc',tz=.7,ac=.25)))
                    wl(b,l,0,ZE,M,ops)
                if i==i0 and num==4: # addition under the eave with a corrugated sheet roof and the red door of No 5 (seen)
                    a,c,d=l-9.6,l-.1,2.9
                    with b.at(a,-d):
                        w=c-a;wl(b,w,0,2.75,'zh_greypaint',[(3.3,4.35,.18,2.35,wn(1,1,'zh_reddoor',.1,'zl_brown',glass='zh_reddoor'))]);b.box(3.1,4.55,-.5,0,0,.18,'conc','nb')
                        if LV>0:
                            for z0,z1 in((.35,1.05),(1.2,2.15)):b.box(3.5,4.15,.03,.1,z0,z1,'zh_reddoor','n')
                            b.box(4.15,4.22,.0,.1,1.05,1.3,'gold','n');acu(b,6.6,1.5);b.box(4.75,5.1,-.05,0,1.7,2.0,'bronze','n')
                    b.face([(a,-d,0),(a,-d,2.75),(a,0,3.0),(a,0,0)],'zh_greypaint');b.face([(c,0,0),(c,0,3.0),(c,-d,2.75),(c,-d,0)],'zh_greypaint')
                    n=48 if LV>0 else 1;w=(c-a+.4)/n
                    for k in range(n):x=a-.2+k*w;e=.03*(k%2);g=.03-e;b.face([(x,-d-.35,2.72+e),(x+w,-d-.35,2.72+g),(x+w,.0,3.02+g),(x,.0,3.02+e)],'zh_metal')
                    b.face([(a-.2,0,3.0),(c+.2,0,3.0),(c+.2,-d-.35,2.69),(a-.2,-d-.35,2.69)],'zh_metal')
                if LV>=0 and i!=i0:b.sweep([(0,0),(l,0)],[(.08,0),(.08,zp-.1),(0,zp)],'conc')
        eaves(b,q,ZE+.08,o,.22,'zh_offw','zh_offw');rroof(b,[Pitch(R(*r),ZE+.08,SL,None,o) for r in maxrects(q)],'tile_brown',.15)
        if LV>=0:
            for x,y in((q[i0][0]+5,-1.6),(q[(i0+1)%len(q)][0]-5,-1.6)):s.chimney(x,y,ZE+1,ZE+4.9,GB,.8,.6)
            if num==1: # number plate on the grey west end
                with edge(b,(min(p[0] for p in q),q[0][1]),(min(p[0] for p in q),ys)):b.box(2.2,3.0,-.05,0,2.6,3.0,'ink','n');text(b,'照澜院 1',2.6,-.05,2.7,.19,'white',HEI,.01) if LV>0 else None
    return f
# ------------------------------------------------------------------ 照澜院 courtyards (16号 seen: red columns, green lattice, grey tube tile); rows placed from the satellite picture
def loc(s,x,y):
    c,q=math.cos(math.radians(s.A)),math.sin(math.radians(s.A));dx,dy=x-s.cx,y-s.cy;return dx*c+dy*q,-dx*q+dy*c
def row(s,x,y,W,D,face_,nice=False,nb=None,he=2.55,r=-1.5,tile='tile_grey'):
    """grey-tile house centred on world (x,y), front direction n/s/e/w; nice = full joinery at LV>=1"""
    b=s.b;lx,ly=loc(s,x,y);rot={'s':0,'e':90,'n':180,'w':-90}[face_]+r-s.A
    with b.at(lx,ly,0,rot):
        if nice and LV>0:hall(b,W,D,he,'juan' if D<4.4 else 'ying',nb,0,None,0,.3,steps=1);return
        Z=he+.35;SL=.62;H=D/2;zr=Z+(H+.35)*SL;n=nb or max(1,round(W/3.3));bw=W/n
        ops=[(bw*k+.3,bw*k+bw-.3,1.15 if k%3!=1 else .3,Z-.35,wn(4,1,'zh_lat',.1,'redcol',tz=.72,glass='glass_c' if RG.random()<.4 else None)) for k in range(n)] if nice else [(bw*(k+.5)-(.5 if k%3==1 else .75),bw*(k+.5)+(.5 if k%3==1 else .75),.25 if k%3==1 else 1.1,2.35,wn(1 if k%3==1 else 2,1,('zl_brown','frame_white','zh_rust')[(n+k)%3],.12,'greybrick',tz=.72)) for k in range(n)]
        with edge(b,(-W/2,-H),(W/2,-H)):wl(b,W,0,Z,'greybrick',ops);b.box(0,W,-.04,0,Z-.3,Z-.02,'redcol','n') if nice and LV>=0 else None
        with edge(b,(W/2,H),(-W/2,H)):wl(b,W,0,Z,'greybrick',[(bw*(k+.5)-.45,bw*(k+.5)+.45,1.5,2.2,wn(2,1,'zl_brown',.1,'greybrick')) for k in range(n) if k%2] if LV>=0 else [])
        for sg in(-1,1):
            with b.at(sg*W/2,0,0,90*sg):
                b.fill([(-H,0,0),(H,0,0),(H,0,Z+.33*SL-.05),(0,0,zr-.05),(-H,0,Z+.33*SL-.05)],'greybrick')
                for d in(-1,1):
                    f=[(d*(H+.35),-.06,Z-.12),(0,-.06,zr-.12),(0,-.06,zr+.06),(d*(H+.35),-.06,Z+.06)];b.face(f if d<0 else f[::-1],'greytrim');f=[(x,.03,z) for x,y,z in f[::-1]];b.face(f if d<0 else f[::-1],'greytrim');f=[(d*(H+.35),-.06,Z+.06),(0,-.06,zr+.06),(0,.03,zr+.06),(d*(H+.35),.03,Z+.06)];b.face(f if d<0 else f[::-1],'greytrim')
        for d in(-1,1):
            f=[(-W/2-.07,d*(H+.35),Z),(W/2+.07,d*(H+.35),Z),(W/2+.07,0,zr),(-W/2-.07,0,zr)];b.face(f if d<0 else f[::-1],tile);f=[(-W/2-.07,d*(H+.35),Z-.12),(W/2+.07,d*(H+.35),Z-.12),(W/2+.07,d*(H+.35),Z),(-W/2-.07,d*(H+.35),Z)];b.face(f if d<0 else f[::-1],'greytrim');f=[(-W/2-.07,d*H,Z-.02),(W/2+.07,d*H,Z-.02),(W/2+.07,d*(H+.35),Z-.12),(-W/2-.07,d*(H+.35),Z-.12)];b.face(f if d<0 else f[::-1],'zl_brown')
        b.box(-W/2-.07,W/2+.07,-.13,.13,zr-.06,zr+.16,'greytrim','b')
def cywall(s,p,q,h=2.3,gate=None):
    b=s.b;p,q=loc(s,*p),loc(s,*q);L=math.dist(p,q)
    with edge(b,p,q):
        for a,c in([(0,L)] if gate is None else [(0,gate-1.0),(gate+1.0,L)]):
            if c-a>.1:b.box(a,c,0,.3,0,h,'greybrick','bt');b.box(a,c,-.08,.38,h,h+.1,'greytrim','');b.box(a,c,.02,.28,h+.1,h+.22,'tile_grey','b')
        if gate is not None: # small gate house with a tiled roof
            for e in(-1,1):b.box(gate+e*1.0-.2,gate+e*1.0+.2,-.35,.6,0,h+.35,'greybrick','b')
            b.box(gate-.8,gate+.8,.05,.14,.1,h-.05,'redcol','b');b.box(gate-.8,gate+.8,-.05,.25,h-.05,h+.35,'redwood','')
            for d,yy in((-1,-.75),(1,1.0)):f=[(gate-1.45,yy,h+.35),(gate+1.45,yy,h+.35),(gate+1.45,.125,h+1.0),(gate-1.45,.125,h+1.0)];b.face(f if d<0 else f[::-1],'tile_grey')
            for e in(-1,1):f=[(gate+e*1.4,-.7,h+.35),(gate+e*1.4,.95,h+.35),(gate+e*1.4,.125,h+.98)];b.face(f if e>0 else f[::-1],'greybrick')
            b.face([(gate-1.45,1.0,h+.34),(gate+1.45,1.0,h+.34),(gate+1.45,-.75,h+.34),(gate-1.45,-.75,h+.34)],'redwood');b.box(gate-1.45,gate+1.45,.03,.22,h+.93,h+1.12,'greytrim','')
            b.box(gate-.8,gate+.8,-.4,.05,0,.1,'granite','nb')
def courts(s):
    X0,X1=5.6,40.6;xm=23.3;Rw=[-377.7,-390.6,-407.3];D=4.9
    for j,y in enumerate(Rw):
        for k,(a,c) in enumerate(((X0,xm-.15),(xm+.15,X1))):row(s,(a+c)/2,y-.02*(a+c)/2+.02*xm,c-a,D,'s' if j!=1 else 'n' if k else 's',nice=(k==0 and j<2),nb=5)
    row(s,20.0,-426.3,17.5,5.0,'n',nice=False,nb=5);row(s,37.2,-427.0,16.3,5.0,'n',nb=5)
    # side wings of the six courts: 16号 is the west court of the middle band
    for j,(yt,yb) in enumerate(((-380.6,-387.8),(-393.4,-404.5),(-410.1,-423.4))):
        ym=(yt+yb)/2;ln=min(yt-yb-.5,8.8)
        for k,(x,f) in enumerate(((X0+1.9,'e'),(xm-2.0,'w'),(xm+2.0,'e'),(X1-1.9,'w'))):row(s,x,ym,ln,3.7,f,nice=(k<2 and j==1),nb=2,he=2.3)
        cywall(s,(X0-.05,yt+.4),(X0-.05,yb-.4),2.3,(yt-yb)/2+(2.2 if j!=1 else 0)*0) if 0 else None
    for x0,x1 in((30.6,33.8),(39.6,44.4)):row(s,(x0+x1)/2,-435.4,11.4,x1-x0,'e' if x0<35 else 'w',nb=3,he=2.3)
    row(s,29.0,-435.2,11.0,3.0,'w',nb=3,he=2.3)
    cywall(s,(34.0,-441.0),(39.5,-441.0),2.3,2.7);cywall(s,(X0,-422.8),(X0,-410.6),2.3,6.2);cywall(s,(X1,-410.6),(X1,-423.4),2.3,6.2);cywall(s,(X0,-404.3),(X0,-393.6),2.3)if 0 else None
def row12(s):
    """照澜院 11-14号: one long low range with wings to the south"""
    y=-429.3;row(s,59.9,y+.35,26.0,5.6,'s',nb=8);row(s,79.6,y-.4,13.0,5.6,'s',nb=4)
    for x in(63.2,73.9):row(s,x,-437.2,9.6,5.2,'w' if x<70 else 'e',nb=3,he=2.4)
    cywall(s,(47,-441.8),(60.4,-441.8),2.2,6);cywall(s,(76.7,-441.8),(86.0,-441.8),2.2,4.5)
    cywall(s,(86.0,-441.8),(86.0,-432.8),2.2);cywall(s,(47,-432.0),(47,-441.8),2.2)
    b=s.b
    for x,y0,w,d in((68.5,-436.2,4.8,3.4),(81.5,-436.0,3.2,2.6)):
        lx,ly=loc(s,x,y0);b.box(lx-w/2,lx+w/2,ly-d/2,ly+d/2,0,2.3,'zh_offw','bt');b.box(lx-w/2-.15,lx+w/2+.15,ly-d/2-.15,ly+d/2+.15,2.3,2.42,'zh_bluesheet','')
# ------------------------------------------------------------------ bungalow rows (普吉院 and the service rows of 新林院): grey brick, cement tile gables, sheds in the yards (sat)
def bungalow(n=0,he=2.95,wall_=GB,sheds=True,side=1):
    def f(s):
        b=s.b;q=ortho(s.fp);X=[p[0] for p in q];Y=[p[1] for p in q];x0,x1=min(X),max(X);T='tile_brown' if n%4 else 'tile_grey'
        ann=None;ys=sorted({round(y,2) for y in Y});y0=ys[0];y1=ys[1] if len(ys)>2 else ys[-1]
        if len(ys)>2:up=[p[0] for p in q if abs(p[1]-ys[-1])<.1];ann=(min(up),max(up),ys[-1])
        W=x1-x0;D=y1-y0;H=D/2;yc=(y0+y1)/2;SL=.56;o=.4;Z=he+(n%3)*.1;zr=Z+(H+o)*SL;M=wall_;nb=max(2,round(W/3.3));bw=W/nb;fr=['zl_brown','frame_white','frame_green','zh_rust','alu_white']
        with edge(b,(x0,y0),(x1,y0)):
            ops=[]
            for k in range(nb):
                x=bw*(k+.5);F_=fr[(k//3+n)%5]
                if k%3==1:ops+=[(x-1.25,x-.35,.2,2.45,wn(1,1,F_,.12,'conc',tz=.8)),(x+.0,x+1.1,1.05,2.45,wn(2,1,F_,.12,'conc',sill='conc',tz=.7))]
                else:ops.append((x-.8,x+.8,1.05,2.45,wn(3,1,F_,.12,'conc',sill='conc',tz=.7,ac=.2)))
            wl(b,W,0,Z,M,ops);b.box(0,W,-.05,0,0,.35,'conc','nb') if LV>0 else None
        with edge(b,(x1,y1),(x0,y1)):
            ops=[(bw*(k+.5)-.5,bw*(k+.5)+.5,1.45,2.3,wn(2,1,fr[(k+n)%5],.12,'conc')) for k in range(nb) if not(ann and ann[0]-1<x1-bw*(k+.5)<ann[1]+1)];wl(b,W,0,Z,M,ops)
        for sg in(-1,1):
            with b.at(x1 if sg>0 else x0,yc,0,90*sg):
                b.fill([(-H,0,0),(H,0,0),(H,0,Z+o*SL-.06),(0,0,zr-.06),(-H,0,Z+o*SL-.06)],M)
                for d in(-1,1):f=[(d*(H+o),-.12,Z-.13),(0,-.12,zr-.13),(0,-.12,zr),(d*(H+o),-.12,Z)];b.face(f if d<0 else f[::-1],'conc');f=[(d*(H+o),-.12,Z-.13),(0,-.12,zr-.13),(0,0,zr-.13),(d*(H+o),0,Z-.13)];b.face(f if d>0 else f[::-1],'conc')
                if LV>0:b.box(-.3,.3,-.03,0,Z+.2,Z+.65,'grille','n')
        e=.12
        for d in(-1,1):
            f=[(x0-e,yc+d*(H+o),Z),(x1+e,yc+d*(H+o),Z),(x1+e,yc,zr),(x0-e,yc,zr)];b.face(f if d<0 else f[::-1],T);rolls(b,f if d<0 else f[::-1],T) if n%4 else None
            f=[(x,y,z-.12) if i<2 else (x,y,Z) for i,(x,y,z) in enumerate([f[0],f[1],f[1],f[0]])];b.face(f if d<0 else f[::-1],'zl_brown');f=[(x0-e,yc+d*H,Z-.02),(x1+e,yc+d*H,Z-.02),(x1+e,yc+d*(H+o),Z-.12),(x0-e,yc+d*(H+o),Z-.12)];b.face(f if d<0 else f[::-1],'zl_brown')
        ridge(b,(x0-e,yc,zr),(x1+e,yc,zr),.13,'greytrim')
        if LV>=0:
            for k in range(1,nb,3):x=x0+bw*k;b.box(x-.3,x+.3,yc+.5,yc+1.0,Z+1.0,zr+.55,'redbrick' if n%2 else 'greybrick','b')
        if ann:
            a,c,ya=ann;z=2.55;M2=('zh_offw',GB,'redbrick')[n%3]
            for p,r in(((c,y1+.01),(c,ya)),((c,ya),(a,ya)),((a,ya),(a,y1+.01))):
                with edge(b,p,r):l=math.dist(p,r);wl(b,l,0,z,M2,[(l*.3-.45,l*.3+.45,.1,2.1,wn(1,1,'zl_brown',.1,'conc',tz=.75)),(l*.7-.6,l*.7+.6,1.0,2.1,wn(2,1,'frame_white',.1,'conc'))])
            b.box(a-.25,c+.25,y1+.35,ya+.25,z,z+.13,'conc','');b.box(a-.02,c+.02,y1+.01,y1+.35,z-.05,z+.05,'conc','n')
        if sheds and LV>=0: # built-up yards behind the row
            x=x0+.2;yb=y1+.05;rg=s.rng;top=ann[2] if ann else yb+3.6
            while x<x1-1.5:
                w=rg.uniform(2.2,4.2);w=min(w,x1-x)
                if not(ann and x+w>ann[0]-.3 and x<ann[1]+.3) and rg.random()<.72:
                    d=rg.uniform(1.8,min(3.6,top-yb));z=rg.uniform(2.1,2.45);m=rg.choice(['zh_offw',GB,'redbrick','zh_metal']);b.box(x,x+w-.1,yb+.5,yb+.5+d,0,z,m,'bt');b.box(x-.12,x+w+.02,yb+.42,yb+.65+d,z,z+.08,rg.choice(['zh_metal','zh_bluesheet','conc','roof_mid','zh_offw']),'')
                    if LV>0:q4(b.at(x+w,yb+.5+d,0,180),w*.3,w*.3+.8,.05,1.95,-.01,rg.choice(['zl_brown','zh_postgreen','zh_rust']));b.pop();
                x+=w
            for xx in(x0,x1-.24):b.box(xx,xx+.24,yb,top,0,2.0,GB,'b')
    return f
def flat2(n):
    """two-storey brick flats with hipped roof beside 新林院 and a flat stair annex at the east end (sat; walls after the 1950s 公寓 type)"""
    def f(s):
        b=s.b;x0,x1,y0,y1=-20.3,13.6,-4.2,5.6;xm=8.6;P0=.6;F=3.0;Z=P0+2*F+.15;M='orangebrick' if n%2 else 'redbrick';o=.6;P=R(x0,xm,y0,y1)
        for p,q,l in edges(P):
            with edge(b,p,q):
                k=max(2,round(l/3.4));w=l/k;ops=[];dr=()
                if p[1]==q[1]:dr=(k//4,k-1-k//4) if p[1]==y0 else ()
                for i in range(k):
                    x=w*(i+.5)
                    for z in(P0,P0+F):
                        if i in dr:
                            if z==P0:ops.append((x-.65,x+.65,P0,P0+2.4,wn(2,1,'zl_brown',.2,'conc',tz=.78)))
                            else:ops.append((x-.6,x+.6,z+.9,z+2.3,wn(2,1,'zl_brown',.14,'conc',sill='conc',tz=.7)))
                        else:ops.append((x-.85,x+.85,z+.85,z+2.35,wn(3,1,('frame_white','zl_brown','alu_white')[(i+n)%3],.14,'conc',sill='conc',lint='conc',tz=.7,ac=.3)))
                wl(b,l,0,Z,M,ops)
                if LV>=0:
                    b.sweep([(0,0),(l,0)],[(.07,0),(.07,P0-.1),(0,P0)],'conc');b.box(0,l,-.05,0,P0+F-.22,P0+F,'conc','n')
                    for i in dr:x=w*(i+.5);b.box(x-1.1,x+1.1,-1.2,0,P0+2.55,P0+2.7,'conc','n');steps(b,x-.9,x+.9,0,P0,4,'conc',.3,1.0)
        eaves(b,P,Z,o,.2,'zh_offw','zh_offw');roof(b,[Pitch(P,Z,.52,None,o)],'tile_brown',.13)
        if LV>=0:
            for x in(-14,-2.5):s.chimney(x,1.6,Z+1,Z+3.6,M,.8,.6)
        Q=[(xm+.01,y0+.8),(x1,y0+.8),(x1,y1-.8),(xm+.01,y1-.8)]
        for (p,q,l) in edges(Q)[:3]:
            with edge(b,p,q):wl(b,l,0,3.5,M if n%3 else 'zh_offw',[(l/2-.8,l/2+.8,1.1,2.6,wn(2,1,'alu_white',.12,'conc'))])
        parapet(b,Q,3.2,.3,'roof_mid',M)
    return f
def gatehouse(s):
    b=s.b;q=ortho(s.fp);
    for p,r,l in edges(q):
        with edge(b,p,r):wl(b,l,0,3.5,SB,[(l/2-1.2,l/2+1.2,.9 if p[1]!=r[1] or p[0]<r[0] else .1,2.5,wn(3,1,'zh_dgreen',.12,'zl_cream'))]);b.box(0,l,-.06,0,2.75,3.5,'zl_cream','n')
    parapet(b,q,3.3,.2,'roof_pale','zl_cream','zl_cream')
# ------------------------------------------------------------------ 照澜院 shops and 购物中心 (sat; published: 购物中心 2000, market below, staff canteen on floors 2-3)
def shops(b,L,z1,rng,seed=0,w=4.3,z0=0.):
    """ground-floor shop fronts with sign boards"""
    n=max(1,round(L/w));w=L/n;C=['zh_offw','zh_sg1','zh_ledboard','zh_offw','zh_sr1','zh_ware','zh_sb1','zh_offw','zh_sg1','zh_ware'];ops=[];i=0
    while i<n: # boards run over one, two or three bays; no names are known from photos, so they stay blank
        k=min(n-i,(1,2,1,3,2)[(i*3+seed)%5]);b.box(i*w+.18,(i+k)*w-.18,-.22,0,3.05,3.9,C[(i*7+seed)%10],'n');i+=k
    for i in range(n):
        dr=(i+seed)%2;ops.append((i*w+.35,(i+1)*w-.35,.15 if dr else .55,2.85,wn(4 if dr else 3,1,'alu_grey' if (i+seed)%3 else 'alu_white',.2,'conc',tz=.8)))
        if LV>=0 and dr:b.box(i*w+.8,(i+1)*w-.8,-.9,0,0,.15,'granite','nb')
    return ops
def block(s,x0,x1,y0,y1,z0,z1,m,roof_='roof_mid',win_=None,shop='',hide='',ph=.6,seed=0,fl=3.4,cop='conc',band=True):
    """rectangular part: z0 = height of what stands around it (walls start there), win_=(w,h,bay) for upper storeys, shop = sides with shop fronts"""
    b=s.b;P=R(x0,x1,y0,y1)
    for (p,q,l),sd in zip(edges(P),'senw'):
        if sd in hide:   # plain wall: it shows above a lower neighbour
            with edge(b,p,q):q4(b,0,l,z0,z1+ph,0,m)
            continue
        with edge(b,p,q):
            ops=[];zz=z0
            if sd in shop:ops=shops(b,l,4.0,RG,seed+ord(sd));zz=4.1
            elif z0==0:
                n=max(1,round(l/4));ops=[(l*(i+.5)/n-.8,l*(i+.5)/n+.8,1.3,2.8,wn(2,1,'alu_white',.14,m,ac=.3)) for i in range(n)] if win_ else [];zz=4.1
            if win_:
                w,h,bay=win_;n=max(1,round((l-1)/bay));bw=(l-1)/n;z=zz
                while z+.8+h<z1-.25:
                    ops+=[(.5+bw*(i+.5)-w/2,.5+bw*(i+.5)+w/2,z+.85,z+.85+h,wn(3 if w>1.6 else 2,1,'alu_white',.14,m,sill=m,ac=.25)) for i in range(n)];z+=fl
            wl(b,l,z0,z1+ph,m,ops)
            if band and z0==0 and LV>=0:b.box(0,l,-.06,0,4.0,4.2,cop,'n')
    parapet(b,P,z1,ph,roof_,m,cop)
def skylight(b,x0,x1,y0,y1,z,h=1.5,m='zh_poly',n=14):
    yc=(y0+y1)/2;b.box(x0,x1,y0,y1,z-.6,z,'zh_offw','bt')
    b.face([(x0,y0,z),(x1,y0,z),(x1,yc,z+h),(x0,yc,z+h)],m);b.face([(x1,y1,z),(x0,y1,z),(x0,yc,z+h),(x1,yc,z+h)],m);b.face([(x0,y1,z),(x0,y0,z),(x0,yc,z+h)],m);b.face([(x1,y0,z),(x1,y1,z),(x1,yc,z+h)],m)
    if LV>=0:
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            for y in(y0,y1):b.tube((x,y,z+.02),(x,yc,z+h+.02),.05,'alu_white',4)
def duct(b,P,z,w=.7,h=.55,m='zl_steel'):
    for (x0,y0),(x1,y1) in zip(P,P[1:]):b.box(min(x0,x1)-w/2,max(x0,x1)+w/2,min(y0,y1)-w/2,max(y0,y1)+w/2,z,z+h,m,'')
    if LV<0:return
    for (x0,y0),(x1,y1) in zip(P,P[1:]):   # feet down to the roof
        n=max(1,round(math.dist((x0,y0),(x1,y1))/4))
        for i in range(n+1):x,y=x0+(x1-x0)*i/n,y0+(y1-y0)*i/n;b.box(x-.06,x+.06,y-.06,y+.06,z-.36,z,m,'tb')
def market(s):
    W='zh_ware';U=(1.9,1.6,3.6)
    block(s,-40.2,-26.4,-20.9,.5,0,7.7,W,'roof_mid',U,'swn',hide='',seed=1);block(s,40.4,60.2,-20.9,14,0,7.9,'tile_beige','roof_mid',U,'sen',seed=4)
    block(s,-26.4,40.4,-20.6,-11.2,0,7.9,W,'roof_mid',U,'s',hide='ew',seed=2)
    block(s,-40.0,-26.4,.52,14,0,4.8,W,'roof_pale',None,'nw',hide='s',seed=3)
    block(s,-26.4,40.4,-11.18,-4.3,0,4.6,W,'roof_dark',None,hide='sew');block(s,-26.4,31.4,1.4,4.6,0,4.5,W,'roof_dark',None,hide='nsew')
    skylight(s.b,-26.35,31.3,-4.28,1.38,5.1,1.3)
    block(s,-26.4,-14.4,4.62,11.2,0,4.4,'zh_offw','roof_mid',None,'n',hide='se',seed=6);block(s,-14.4,-3,4.62,13.4,0,6.0,W,'roof_mid',(1.6,1.0,3.6),'n',hide='s',seed=5)
    block(s,-3,17.9,4.62,12.9,0,5.6,'zh_offw','roof_mid',None,'n',hide='sw',seed=7);block(s,17.9,31.4,4.62,13.2,0,6.4,W,'membrane',(1.8,1.1,3.4),'n',hide='s',seed=8);block(s,31.4,40.4,-4.28,13.6,0,6.9,'zh_offw','membrane',(1.8,1.4,3.6),'n',hide='e',seed=9)
    if LV>=0:
        s.ac(-35,-6,7.72,3);s.ac(-22,-15,7.92,4);s.ac(6,-14,7.92,3);s.ac(46,4,7.92,4);s.ac(50,-10,7.92,3);duct(s.b,[(10,-6),(24,-6),(24,-9.5)],4.9);duct(s.b,[(30,-15),(38,-15)],8.2);s.b.box(-1,6,-19,-13,7.9,10.3,W,'b');s.b.box(-39,-36,-19,-15,7.7,9.9,W,'b')
        for x in(-20,-8,14,26):s.b.cyl(.35,7.9,9.0,'steel',x,-18,10)
    if LV>0:
        with edge(s.b,(-26.4,-20.6),(40.4,-20.6)):s.b.box(26,40,-.35,0,6.35,7.75,'zh_offw','n');text(s.b,'照澜院商业区',33,-.35,6.65,.95,'zh_sign_r',HEI,.06)
def mall(s):
    """照澜院购物中心: three storeys, kitchen ducts all over the west roof, white metal roof with ridges on the east part (sat)"""
    b=s.b;W='tile_beige';H=12.4
    block(s,-18.2,10.6,-20.2,13.6,0,H,W,'roof_dark',(2.2,1.7,4.0),'nsw',hide='e',seed=2,fl=4.0);block(s,10.6,27.4,-20.2,13.4,0,10.6,'zh_ware','membrane',(2.2,1.7,4.0),'nse',hide='w',seed=5,fl=4.0)
    with edge(b,(10.6,-20.2),(10.6,13.6)):wl(b,33.8,10.6,H+.6,W,[])
    for y in(-17.5,-13.2,-8.9,-4.6,-.3):
        b.face([(12,y,11.0),(25.4,y,11.0),(25.4,y+2.6,12.0),(12,y+2.6,12.0)],'membrane');b.face([(25.4,y+2.6,11.0),(12,y+2.6,11.0),(12,y+2.6,12.0),(25.4,y+2.6,12.0)],'glass_b')
        b.box(12,25.4,y,y+2.6,10.6,11.0,'zh_offw','tb')
        b.face([(25.4,y,11.0),(25.4,y+2.6,11.0),(25.4,y+2.6,12.0)],'zh_offw');b.face([(12,y+2.6,11.0),(12,y,11.0),(12,y+2.6,12.0)],'zh_offw')
    if LV>=0:
        rg=s.rng
        for k,y in enumerate((10,6.4,2.6,-1.4,-5.2,-9,-12.8,-16.6)):
            xa=-16.5+rg.uniform(0,3);xb=rg.uniform(1,9);duct(b,[(xa,y),(xb,y)],H+.35,.8,.6);b.box(xa-1.1,xa+1.1,y-.9,y+.9,H+.02,H+1.7,'acbox','b')
            if LV>0:rg.random();b.cyl(.3,H,H+2.6,'steel',xb+1,y,10);b.lathe([(0,H+2.6),(.5,H+2.6),(0,H+3.0)],'steel',10,xb+1,y);s.ac(xa+3,y-1.6,H,rg.randint(1,3))
        b.box(-17.8,-11,-14,-6,H,H+2.8,W,'b')
    # entrance on the north-east (published) with glass canopy and name
    with edge(b,(27.4,13.4),(10.6,13.4)):
        b.box(1.5,11.5,-2.6,0,4.25,4.5,'zl_steel','');b.box(1.4,11.6,-.35,0,8.0,9.35,'zh_offw','n') if LV>=0 else None
        if LV>0:text(b,'照澜院购物中心',6.5,-.35,8.25,.95,'zh_sign_r',HEI,.08)
    with edge(b,(27.4,-20.2),(27.4,13.4)):
        if LV>0:b.box(20,31.5,-.35,0,8.0,9.35,'zh_offw','n');text(b,'照澜院购物中心',25.7,-.35,8.25,.95,'zh_sign_r',HEI,.08)
def oldshops(s):
    """yard block 80716851: two-storey bar on the north, block on the west, low kitchens on the south round a planted court (sat)"""
    W='zh_ware';U=(1.7,1.5,3.5)
    block(s,-7.6,26.6,7.4,17.2,0,7.0,W,'roof_mid',U,'n',seed=1);block(s,-17.4,-7.6,-5.2,15.4,0,6.8,'zh_offw','roof_pale',U,'w',seed=3)
    block(s,15.4,26.2,-20,-3.4,0,7.0,W,'roof_mid',U,'es',seed=2);block(s,4.4,15.4,-17.6,-9.4,0,3.9,'zh_offw','roof_mid',(1.6,1.2,3),hide='e',seed=5);block(s,-6.2,4.4,-19.8,-9.8,0,4.2,W,'roof_pale',(1.6,1.2,3),'w',hide='e',seed=6)
    b=s.b;b.box(9.6,14.2,-15.6,-10.4,3.9,4.5,'zh_bluesheet','b')
    with edge(b,(26.6,-3.4),(26.6,7.4)):b.box(0,10.8,0,.24,0,2.6,'greybrick','b')
    if LV>=0:s.ac(2,12,7,3);s.ac(-14,4,6.8,2);s.ac(18,-9,7,2);b.box(18,22,9,12,7,9.4,W,'b')
# ------------------------------------------------------------------ 清华附小: grey brick, cream bands, green frames (ref/bld_student/fuxiao_web1-3)
def liansheng(s):
    b=s.b;q=R(-8.4,15.1,-19.4,10.4);H=9.6;G=SB;C='zl_cream'
    for (p,r,l),sd in zip(edges(q),'senw'):
        with edge(b,p,r):
            n=round(l/4.9);w=l/n;ops=[]
            for i in range(n):
                x=w*(i+.5);ops.append((x-1.75,x+1.75,6.0,8.2,wn(4,2,'zh_dgreen',.2,C)))
                if sd in'w' and i in(2,3):ops.append((x-1.4,x+1.4,.3,3.0,wn(4,1,'zh_dgreen',.4,C,tz=.8)))
                elif sd!='e':ops.append((x-1.0,x+1.0,1.2,2.9,wn(2,1,'zh_dgreen',.2,C,sill=C)))
            wl(b,l,0,H+.7,G,ops)
            for z0,z1 in((3.6,4.5),(H-.25,H+.7)):b.box(-.08 if z0>5 else 0,l+.08 if z0>5 else l,-.08,0,z0,z1,C,'n')
            if LV>=0:
                for i in range(1,n):b.box(w*i-.25,w*i+.25,-.16,0,0,H-.25,G,'nbt')
            if sd=='w':
                b.box(w*2-.2,w*4+.2,-2.6,0,3.35,3.65,C,'n')
                for x in(w*2,w*3,w*4):b.box(x-.2,x+.2,-2.5,-2.1,0,3.35,C,'bt')
                b.box(w*2-.2,w*4+.2,-2.6,0,0,.3,'granite','nb');b.box(w*2-.2,w*4+.2,-2.95,-2.6,0,.15,'granite','nb')
                if LV>=0:text(b,'联盛馆',w*3,-.08,3.78,.6,'gold',HEI,.05)
    b.fill([(x,y,H) for x,y in q],'membrane');b.sweep(q,[(.08,H+.68),(.08,H+.76),(-.3,H+.78),(-.3,H)],C,True)
    if LV>=0:
        b.box(3.2,3.5,-19,10,H,H+.12,'zh_offw','b');b.box(-8,14.8,-4.7,-4.4,H,H+.121,'zh_offw','b');s.ac(11,7,H,2)
def dingxiang(s):
    """丁香书苑: two-storey open galleries with white square columns round a court that opens west (seen inside), glass-roofed strips"""
    b=s.b;G=SB;C='zl_cream';F=3.6;H=.3+2*F;PT=H+.95;wx=['zh_pinkfr','zh_dgreen','zh_pinkfr','yellow']
    N=(-19.7,23,10.2,19.9);E=(18.6,23,-4.9,10.2);S=(-14.6,23,-16.7,-4.9);g=2.5
    P=[(-19.7,10.2),(18.6,10.2),(18.6,-4.9),(-14.6,-4.9),(-14.6,-16.7),(23,-16.7),(23,19.9),(-19.7,19.9)]
    def outer(p,q,doors=()):
        l=math.dist(p,q)
        with edge(b,p,q):
            n=max(1,round(l/4.2));w=l/n;ops=[(w*(i+.5)-1.05,w*(i+.5)+1.05,z+.9,z+2.6,wn(3,1,'zh_dgreen',.18,C,sill=C,tz=.7)) for z in(.3,.3+F) for i in range(n) if not(i in doors and z<1)]+[(w*(i+.5)-1.2,w*(i+.5)+1.2,.3,2.9,wn(4,1,'zh_dgreen',.3,C,tz=.8)) for i in doors]
            wl(b,l,0,PT,G,ops)
            for z0,z1 in((.3+F-.45,.3+F+.45),(H-.25,PT)):b.box(0,l,-.06,0,z0,z1,C,'n')
            for i in doors:b.box(w*i+.2,w*(i+1)-.2,-1.6,0,3.0,3.2,C,'n');steps(b,w*i+.4,w*(i+1)-.4,0,.3,2,'granite',.32,1.4)
    outer((-14.6,-16.7),(23,-16.7));outer((23,-16.7),(23,19.9),(4,));outer((23,19.9),(-19.7,19.9),(3,));outer((-19.7,19.9),(-19.7,12.7));outer((-14.6,-7.4),(-14.6,-16.7))
    def gallery(p,q,ends=(0,0)):
        """open two-storey gallery along p->q (outside = court): columns, slabs, rails, back wall with coloured windows"""
        l=math.dist(p,q);n=max(2,round(l/4.2));w=l/n
        with edge(b,p,q):
            b.box(0,l,0,g,0,.3,'conc','nb');b.box(0,l,0,g,.3+F-.55,.3+F+.05,C,'n');b.box(0,l,0,g,H-.35,H,C,'nt');b.box(0,l,-.05,.28,H-.6,PT-.01,C,'')
            for i in range(n+1):
                x=min(l-.2,max(.2,w*i));b.box(x-.2,x+.2,.02,.42,.3,.3+F-.55,'white','bt');b.box(x-.2,x+.2,.02,.42,.35+F,H-.6,'white','bt')
            if LV>=0:
                for i in range(n):
                    a,c=max(.2,w*i)+.2,min(l-.2,w*(i+1))-.2;z=.35+F;b.box(a,c,.14,.20,z+1.0,z+1.06,'iron','');b.box(a,c,.15,.19,z+.1,z+.14,'iron','')
                    if LV>0:
                        k=int((c-a)/(.14 if LV>1 else .28))
                        for j in range(1,k):x=a+(c-a)*j/k;b.box(x-.01,x+.01,.16,.18,z+.14,z+1.0,'iron','bt')
            for x,s_ in((0,1),(l,-1)):
                if ends[0 if x==0 else 1]:q=[(x,0,.3),(x,g,.3),(x,g,H),(x,0,H)];b.face(q if s_>0 else q[::-1],G)
            with b.at(0,g):
                ops=[]
                for z in(.3,.35+F):
                    for i in range(n):
                        a=w*i+.35;fr=wx[(i+int(z))%4];ops+=[(a,a+.95,z,z+2.2,wn(1,1,'zh_leafy',.08,C,tz=.6)),(a+1.35,w*(i+1)-.4,z+.8,z+2.4,wn(3,1,fr,.1,C,tz=.7,glass='glass_c'))]
                wl(b,l,.3,H-.35,'zh_offw',ops)
    gallery((-19.7,10.2),(18.6,10.2),(0,1));gallery((18.6,-4.9),(-14.6,-4.9),(1,0))
    # east side: open walk below, dark brick storey with a strip window above, picture frames under it (seen)
    with edge(b,(18.6,10.2),(18.6,-4.9)):
        l=15.1;wl(b,l,0,PT,G,[(1,l-1,.3+F+2.2,.3+F+2.9,wn(12,1,'zh_dgreen',.15,C)),(l*.45,l*.45+1.6,.3,2.6,wn(2,1,'zh_dgreen',.25,C,tz=.8)),(l*.3,l*.3+.9,1.2,2.6,wn(1,1,'zh_dgreen',.15,C))]);b.box(0,l,-.06,0,.3+F-.35,.3+F+.25,C,'n');b.box(0,l,-.06,0,H-.25,PT,C,'n')
        if LV>0:
            for i in range(4):b.box(l*.62+i*1.25,l*.62+i*1.25+.85,-.05,0,1.2,2.4,'white','n')
    for y0,y1,x in((10.25,12.7,-19.7),(-7.4,-4.95,-14.6)):b.box(x,x+.3,y0,y1,H,PT,C,'bt');b.box(x,x+.3,y0,y1,.3+F-.55,PT-1.55 if 0 else .3+F-.5,C,'')
    b.fill([(x,y,H) for x,y in P],'zh_greenroof');b.sweep(P,[(0,PT-.02),(.07,PT),(.07,PT+.08),(-.3,PT+.1),(-.3,H)],C,True)
    if LV>=0:
        for x0,x1,y0,y1 in((-18,0,12.8,18.8),(-12.5,16,-15.6,-8.4)):
            b.box(x0,x1,y0,y1,H,H+.35,'alu_white','bt');topq(b,x0,x1,y0,y1,H+.35,'zh_poly');n=int((x1-x0)/2.4)
            for i in range(1,n):x=x0+(x1-x0)*i/n;b.box(x-.05,x+.05,y0,y1,H+.352,H+.42,'alu_white','b')
        b.box(2,13,12.6,18.6,H,H+1.6,C,'bt');topq(b,2,13,12.6,18.6,H+1.6,'zh_poly')
# ------------------------------------------------------------------
PLAIN.update(zh_sg1=((.035,.12,.075),.55,0),zh_sr1=((.26,.03,.02),.55,0),zh_sb1=((.05,.085,.16),.55,0),zh_reddoor=((.21,.022,.016),.35,0),zh_ridge=((.20,.19,.165),.85,0),zh_stonew=((.60,.565,.50),.6,0),zh_beige2=((.43,.395,.335),.88,0),zh_panel2=((.47,.455,.415),.85,0),zh_postgreen=((.008,.115,.062),.4,0),zh_purple=((.10,.02,.16),.45,0),zh_ledboard=((.035,.03,.032),.5,0),zl_led=((.75,.05,.02),.5,0),zl_fin=((.36,.345,.315),.88,0),zh_greypaint=((.33,.34,.35),.85,0),zh_lat=((.02,.10,.085),.5,0),
  zh_dgreen=((.018,.055,.040),.4,0),zh_poly=((.36,.46,.52),.25,0),zh_greenroof=((.33,.38,.34),.7,0),zh_pinkfr=((.42,.05,.14),.5,0),zh_leafy=((.33,.45,.10),.5,0))
N=[1377421122,1377421123,1377421111,1377421106,1377421126,1377421113,1377421127,1377421107,1377421112,1377421108,1377421128,1377421114,1377421129,1377421109,1377421110,1377421119,1377421138,1377421116,1377421115,1377421120,1377421125,1377421117,1377421121,1377421124,1377421118]
import b_staff_canteens as _sc   # 澜园 / 照澜院购物中心, rebuilt from photographs (mall above is the old version)
SPEC={1059885283:tower('高1楼'),226669472:tower('高2楼'),226632802:xiong,80916617:fuwu,84727245:post,80716853:market,80716852:_sc.lanyuan,80716851:oldshops,226669364:puji1,
 1378009799:zlvilla(1),1378009815:zlvilla(2),1378009800:zlvilla(4),18997426:courts,1378009823:row12,1059201726:liansheng,1059201727:dingxiang,1341538892:gatehouse,
 1377427393:xl(0),1377427394:xl(1,'zh_offw'),1377427395:xl(2),1376099626:xl(1),1376099627:xl(3,'zh_offw'),1376099628:xl(5),1376099629:xl(4),1348018223:xl(6),
 1337334015:xlhouse(1,-11.3,-747),1337334014:xlhouse(2,-5.8,-781.6),1337334013:xlhouse(3,-.4,-818),1337334016:xlyard(1,66.8,-732.5,'w'),1337334017:xlyard(2,93.2,-727.2,'e'),1337334018:xlyard(3,77.9,-770.9,'w'),1337334019:xlyard(4,100.3,-766.5,'e'),1337334021:xlyard(5,81.6,-811.5,'w'),1337334024:xlyard(6,88.7,-850.8,'w')}
SPEC.update({i:bungalow(k) for k,i in enumerate(N)});SPEC.update({1376099630+k:bungalow(k+1,2.8,'redbrick' if k%2 else GB,False) for k in range(4)});SPEC.update({i:flat2(k) for k,i in enumerate((226668725,226668726,226668723,226668727,226668728,226668724,226668729))})
def yards():
    """garden walls that belong to the houses but have no OSM outline: 新林院8号 with its photographed gate, fronts of the northern villas"""
    b=B('zh_yards');rot=lambda cx,cy,A,P:[(cx+x*math.cos(A)-y*math.sin(A),cy+x*math.sin(A)+y*math.cos(A)) for x,y in P];A=math.radians(9)
    P=rot(-9.4,-744.8,A,R(-11.5,12.2,-10.4,11.6))
    for k,(p,q,l) in enumerate(edges(P)):yardwall(b,p,q,l*.45 if k==1 else None,2.1,'redbrick',plaque=k==1)
    for i in(1377427393,1377427394,1377427395,1376099626,1376099627,1376099628,1376099629):
        x0,y0=world(i,-9.8,-14.6);x1,y1=world(i,11.6,-14.6);x2,y2=world(i,11.6,-8.2);x3,y3=world(i,-9.8,-8.2)
        yardwall(b,(x0,y0),(x1,y1),9.0+(i%3)*2,2.0,'redbrick' if i%2 else 'zh_offw');yardwall(b,(x1,y1),(x2,y2),None,2.0);yardwall(b,(x3,y3),(x0,y0),None,2.0)
    return b.build()
def extra():return [xiong_sign(None),yards()]
build=zone(SPEC,extra)
