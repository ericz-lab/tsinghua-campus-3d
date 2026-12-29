"""学生文化活动中心 (蒙民伟楼), building 80341746. Facts, levels, camera solutions and what is inferred: research/b_mengmw.md; photos ref/mengmw (CREDITS.txt).
Frame of the building (origin (-254.5,56), turned 3.46 deg), z of mmw() below = metres above the ground floor, which lies 0.90 m above the pavement."""
from zkit import *
import glob as _g
# ---- small helpers, copied from z_sci_west.py (that module imports this one)
def _l(h):return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
_ft=lambda n:next(iter(_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+n)),'/System/Library/Fonts/Supplemental/Songti.ttc')
XK,WB,LB=_ft('Xingkai.ttc'),_ft('WeibeiSC-Bold.otf'),_ft('Libian.ttc')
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
def Q(b,x0,x1,z0,z1,m,y=0):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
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
SIZE.update(mm_brick=2,mm_conc=4)
PLAIN.update(mm_fr=(_l('#3d2b26'),.45,.1),mm_concj=(_l('#8f8c84'),.9,0),mm_black=((.016,.017,.019),.42,.3),mm_mir=((.040,.056,.068),.03,.25),mm_mir2=((.032,.046,.058),.03,.25),mm_teal=((.040,.074,.078),.05,.1),mm_white=((.70,.70,.67),.6,0),mm_wfr=(_l('#aeb8b0'),.4,.1),
  mm_red=(_l('#8a3430'),.5,0),mm_ink=((.030,.028,.030),.5,.2),mm_brass=(_l('#b08d4c'),.32,.65),mm_roof=((.080,.080,.084),.9,0),mm_salmon=(_l('#c98d73'),.75,0),mm_gran=(_l('#aba59a'),.8,0),mm_grand=(_l('#8d867b'),.85,0),mm_soil=((.055,.040,.028),.95,0),mm_drip=(_l('#4c2320'),.8,0),mm_void=((.010,.010,.011),.9,0),mm_curt=((.27,.265,.245),.8,0),mm_barw=((.13,.125,.115),.5,.1),mm_joint=(_l('#a8897a'),.9,0),mm_pyr=((.16,.20,.20),.12,.1),mm_wood=(_l('#6e3a2a'),.6,0),mm_lamp=((.85,.83,.74),.3,0))
BR,CC='mm_brick','mm_conc'
F=.90                                                     # ground floor above the pavement: six risers
ZB,ZF=6.83,8.42                                           # lower and upper edge of the concrete fascia of the low part
TB,TT=10.57,12.11                                         # the same of the tall parts
G_=(('sw_glx',0),)
GL=(('glass',4),('mm_mir',3),('mm_mir2',2))
WU=sty(cv=(),rh=(.30,.73),fr='mm_fr',fw=.055,rev=.16,sill='mm_white',half=.0,g=GL)             # narrow upper windows
WG=sty(cv=(.5,),rh=(.42,),fr='mm_fr',fw=.075,bar=.07,rev=.16,sill='mm_white',half=0,g=GL)
WT=sty(cv=(1/3,2/3),rh=(.68,),fr='mm_fr',fw=.055,rev=.16,sill='mm_white',half=.12,g=GL,cm='mm_curt')
WD=sty(cv=(.5,),rh=(.78,),fr='mm_fr',fw=.07,rev=.14,half=.0,g=GL)
WS=sty(cv=(.5,),rh=(),fr='mm_fr',fw=.055,rev=.16,sill='mm_white',half=0,g=GL)
def sold(b,x0,x1,z0=2.26,z1=2.54,y=-.004):
    """course of bricks on end: the brick texture turned a quarter"""
    if LV>0:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],BR,[((z0)/2+.012,x0/2),((z0)/2+.012,x1/2),((z0)/2+.012+.125,x1/2),((z0)/2+.012+.125,x0/2)])
def conc(b,q,z0,z1,m=CC):b.prism(q,z0,z1,m,True,True)
def band(b,P,z0,z1,zr,closed=False,t=.35,o=.04,jo=2.05):
    """deep concrete fascia along P (outside to the right of travel), joints every ~2 m, inner face down to the roof zr"""
    b.sweep(P,[(-t,z0),(o,z0),(o,z1),(-t,z1),(-t,zr)] if zr<z1 else [(-t,z0),(o,z0),(o,z1),(-t,z1)],CC,closed)
    if LV>0:
        for p,q in list(zip(P,P[1:]))+([(P[-1],P[0])] if closed else []):
            L=math.dist(p,q);n=round(L/jo)
            with edge(b,p,q):
                for i in range(1,n):Q(b,L*i/n-.011,L*i/n+.011,z0,z1,'mm_concj',-o-.004)
def bar(b,p,q,r,m='mm_black'):
    """square bar"""
    p,q=V(p),V(q);d=q-p;L=d.length;h=d.to_track_quat('Z','Y').to_matrix().to_4x4();b.push(Matrix.Translation(p)@h);b.box(-r,r,-r,r,0,L,m,'' if LV>1 else 'bt');b.pop()
def glazing(b,x0,x1,zs,nx,y,g='mm_mir',fr='mm_black',w=.05,skip=()):
    """flush mirror glazing with thin dark joints; zs = transoms"""
    if LV<1:
        Q(b,x0,x1,zs[0],zs[-1],g,y)
        if LV<0:return
    H=(x1-x0)/nx
    for i in range(nx):
        for z,k in zip(zs,zs[1:]):
            if LV>0:Q(b,x0+H*i,x0+H*(i+1),z,k,g if (i*7+int(z*10)*3)%5 else ('mm_mir2' if g=='mm_mir' else g),y)
    for i in range(nx+1):
        x=x0+H*i
        if LV>1:b.box(x-w/2,x+w/2,y-.03,y,zs[0],zs[-1],fr,'nbt')
        else:Q(b,x-w/2,x+w/2,zs[0],zs[-1],fr,y-.01)
    for z in zs:
        if LV>1:b.box(x0,x1,y-.025,y,z-w/2,z+w/2,fr,'nwe')
        else:Q(b,x0,x1,z-w/2,z+w/2,fr,y-.012)
def leaf(b,x0,x1,z0,z1,y,n,fr='mm_black',g='glass',tr=None):
    """glazed doors in a wall frame"""
    Q(b,x0,x1,z0,z1,g,y)
    if LV<0:return
    for i in range(n+1):
        x=x0+(x1-x0)*i/n
        if LV>0:b.box(max(x0,x-.045),min(x1,x+.045),y-.05,y,z0,z1,fr,'nbt')
        else:Q(b,max(x0,x-.045),min(x1,x+.045),z0,z1,fr,y-.01)
    for z in [z1-.05,z0+.10]+([tr] if tr else []):
        if LV>0:b.box(x0,x1,y-.045,y,z-.05,z+.05,fr,'nwe')
        else:Q(b,x0,x1,z-.05,z+.05,fr,y-.012)
    if LV>0:
        for i in range(1,n):
            if i%2:b.box(x0+(x1-x0)*i/n-.13,x0+(x1-x0)*i/n-.10,y-.11,y,z0+.75,z0+1.5,'steel','n')
def side(b,p,q,z0,z1,ops=(),m=BR,rng=random,sol=True,pl=True,z=None):
    """one brick wall p->q (outside right): openings, soldier course, concrete plinth down to the pavement"""
    L=math.dist(p,q)
    with edge(b,p,q):
        wl(b,0,L,z0,z1,m,ops,LV,rng)
        if sol and z0<=0:
            x=0
            for a,c in sorted((o[0],o[1]) for o in ops if o[2]<2.5 and o[3]>2.3)+[(L,L)]:
                if a>x+.05:sold(b,x,a)
                x=max(x,c)
        if pl and z0<=0:b.box(0,L,-.035,0,-F,0,CC,'nb' if LV>0 else 'nbwe')
def grid(L,n,w,rows,S,off=0):
    """n equal bays with a window w wide in each, rows=(z0,z1)"""
    return [(L*(i+.5)/n-w/2+off,L*(i+.5)/n+w/2+off,a,c,S) for i in range(n) for a,c in rows]
def cornerbay(b,A,C,B,z0,z1,rng,fr='mm_fr'):
    """window that turns the corner C (A and B on the two walls), set a little behind the brick"""
    for p,q,k in((A,C,2),(C,B,2)):
        L=math.dist(p,q)
        with edge(b,p,q):
            e=.10;x0,x1=(0,L-e) if p==A else (e,L)
            Q(b,x0,x1,z0,z1,'mm_teal' if p==A else 'glass',e)
            if LV<0:continue
            for i in range(k+1):x=x0+(x1-x0)*i/k;b.box(max(x0,x-.045),min(x1,x+.045),e-.05,e,z0,z1,fr,'nbt')
            for z in(z0+.045,z0+(z1-z0)*.45,z1-.045):b.box(x0,x1,e-.045,e,z-.04,z+.04,fr,'nwe')
            if LV>0:Q(b,x0+.05,x0+(x1-x0)*.42,z0+.08,z1-.08,'mm_curt',e-.004)
def mmw(s):
    b,lv,rng=s.b,s.lv,s.rng;b.at(0,0,F);near=lv>0
    XE,XG,YN=18.79,15.60,21.60;D0,D1=(XG,3.30),(XE,6.15)
    # ================================================================ low part: foyer glass, brick wing to the north, light court
    FA=[(14.16,-14.11),(XG,-12.65),D0,D1,(XE,YN),(7.15,YN)]
    CT=(-7.9,4.2,2.7,15.1)                                # light court x0 x1 y0 y1
    # ---- east wall of the wing: 8 narrow windows over 4 wide ones, corner window with its concrete box, door under it
    E0,EC=D1[1],20.15;w=lambda a,c:(a-E0,c-E0)
    up=[(6.75,7.51),(8.30,9.06),(9.68,10.44),(11.22,11.98),(12.64,13.40),(14.20,14.95),(15.60,16.36),(17.15,17.90)];lo=[(7.23,8.55),(10.14,11.48),(13.10,14.42),(16.12,17.40)]
    ops=[(*w(*q),4.58,6.66,WU) for q in up]+[(*w(*q),.48,2.26,WG) for q in lo]
    side(b,D1,(XE,EC),0,ZB,ops,rng=rng)
    if near:
        with edge(b,D1,(XE,EC)):
            for q in up+[(20.13,21.6)]:
                x=w(*q)[0]-.02 if q[0]>18 or up.index(q)%2==0 else w(*q)[1]+.02;Q(b,x-.028,x+.028,3.94,4.48,'mm_drip',-.006)
            for q in lo:                                                       # square brick rosettes between the storeys, white bars behind the ground-floor panes (video_9)
                a,c=w(*q);xm=(a+c)/2
                for h in(.29,.215,.14,.065):
                    for x0_,x1_,z0_,z1_ in((-h,h,-h,-h+.014),(-h,h,h-.014,h),(-h,-h+.014,-h+.014,h-.014),(h-.014,h,-h+.014,h-.014)):Q(b,xm+x0_,xm+x1_,3.22+z0_,3.22+z1_,'mm_joint',-.004)
                for i in range(8):x=a+.075+(c-a-.15)*(i+.5+(.1 if i<4 else -.1))/8;Q(b,x-.007,x+.007,.56,2.18,'mm_barw',.146);Q(b,x-.05,x+.05,1.62+.16*(i%2),1.64+.16*(i%2),'mm_barw',.147);Q(b,x-.05,x+.05,.86-.12*(i%2),.88-.12*(i%2),'mm_barw',.147)
    CN=(XE,YN);NW_=(17.25,YN)
    for p,q in(((XE,EC),CN),(CN,NW_)):
        L=math.dist(p,q)
        with edge(b,p,q):Q(b,0,L,6.72,ZB,BR);Q(b,0,L,3.62,4.46,BR);b.box(0,L+(.05 if q==CN else 0),-.07,.10,4.46,4.55,'mm_white','n')
    cornerbay(b,(XE,EC),CN,NW_,4.55,6.72,rng)
    for x,y0,y1,f in((NW_[0],0,0,0),):b.face([(x,YN,4.5),(x,YN,6.72),(x,YN-.1,6.72),(x,YN-.1,4.5)],BR)
    b.face([(XE-.1,EC,4.55),(XE,EC,4.55),(XE,EC,6.72),(XE-.1,EC,6.72)][::-1],BR);b.fill([(XE,EC,6.72),(XE-.12,EC,6.72),(XE-.12,YN-.12,6.72),(NW_[0],YN-.12,6.72),(NW_[0],YN,6.72),(XE,YN,6.72)],BR)
    conc(b,[(NW_[0]-.05,YN-.4),(XE-.4,YN-.4),(XE-.4,EC-.08),(XE+.12,EC-.08),(XE+.12,YN+.12),(NW_[0]-.05,YN+.12)],2.90,3.62)
    # recess under the box with the garden door
    x=18.25
    with edge(b,(x,EC),(x,YN)):wl(b,0,YN-EC,0,2.95,BR,[(.03,1.27,.0,2.12,sty(cv=(.5,),rh=(.5,),fr='mm_fr',fw=.07,rev=.1,half=0,g=GL))],lv,rng);sold(b,0,1.42,2.15,2.42)
    b.face([(XE,EC,0),(x,EC,0),(x,EC,2.92),(XE,EC,2.92)],BR);b.face([(x,EC,.0),(XE,EC,.0),(XE,YN,.0),(x,YN,.0)],CC);b.face([(x,EC,2.92),(x,YN,2.92),(XE,YN,2.92),(XE,EC,2.92)],CC)
    b.box(x,XE+.03,EC,YN+.03,-F,0,CC,'bwst')
    # ---- north wall: blank, canted bay on a concrete slab, plain windows further west (hall1.jpg; west of x = 2 inferred)
    with edge(b,CN,(-9.8,YN)):pass
    side(b,(x,YN),(7.95,YN),0,2.95,(),rng=rng);side(b,(NW_[0],YN),(7.95,YN),2.95,ZB,(),rng=rng,pl=False);Q_=lambda a,c,z0,z1:b.face([(a,YN,z0),(c,YN,z0),(c,YN,z1),(a,YN,z1)],BR);Q_(x,NW_[0],2.95,3.62) if 0 else None
    side(b,(7.95,YN),(2.75,YN),0,ZB,[(.10,1.40,0,2.95,None),(1.75,3.30,0,2.95,None)],rng=rng,sol=False)
    for a,c in((7.85,6.55),(6.20,4.65)):
        with b.at(0,YN,0,180):b.box(-a,-c,.0,.55,0,2.95,'x','') if 0 else None;b.face([(-a,.5,0),(-c,.5,0),(-c,.5,2.95),(-a,.5,2.95)],BR);b.face([(-a,0,0),(-a,.5,0),(-a,.5,2.95),(-a,0,2.95)],BR);b.face([(-c,.5,0),(-c,0,0),(-c,0,2.95),(-c,.5,2.95)],BR);b.face([(-a,0,0),(-c,0,0),(-c,.5,0),(-a,.5,0)],CC);b.face([(-a,.5,2.95),(-c,.5,2.95),(-c,0,2.95),(-a,0,2.95)],CC)
    BY=[(6.75,YN),(5.60,YN+.88),(2.75,YN+.88),(2.75,YN)]
    for (p,q),o in zip(zip(BY,BY[1:]),([(.12,.85,4.66,5.25,WS)],[(.30,1.05,4.6,6.62,WU),(1.45,2.20,4.6,6.62,WU)],())):
        with edge(b,p,q):wl(b,0,math.dist(p,q),3.62,ZB,BR,o,lv,rng)
    conc(b,[(8.0,YN-.02),(2.7,YN-.02),(2.7,YN+1.0),(5.72,YN+1.0)][::-1],2.95,3.66);conc(b,[(7.35,YN-.3),(2.6,YN-.3),(2.6,YN+1.0),(5.72,YN+1.0),(7.35,YN+.03)][::-1],ZB,ZF)
    LN=2.75+9.8;side(b,(2.75,YN),(-9.8,YN),0,ZB,grid(LN,4,1.32,((.48,2.26),),WG)+grid(LN,6,.76,((4.58,6.66),),WU),rng=rng)
    b.box(7.35,7.3501,0,0,0,0,CC) if 0 else None
    # ---- fascia of the low part, roof with the light court, red pipe rail
    ZR=7.75
    band(b,FA,ZB,ZF,ZR);band(b,[(2.6,YN),(-9.8,YN),(-9.8,18.6)],ZB,ZF,ZR);side(b,(-9.8,YN),(-9.8,18.6),0,ZB,(),rng=rng)
    cin=[(CT[0],CT[2]),(CT[1],CT[2]),(CT[1],CT[3]),(CT[0],CT[3])]
    b.fill([(*p,ZR) for p in [(-9.8,-9.2),(9.2,-9.2),(14.0,-13.9),(XG-.3,-12.5),(XG-.3,3.4),(XE-.3,6.3),(XE-.3,YN-.3),(-9.8,YN-.3)]],'mm_roof',[[(*p,ZR) for p in cin]])
    if lv>=0:
        r=.028;P=[(13.95,-13.75),(XG-.18,-12.55),(XG-.18,3.36),(XE-.18,6.22),(XE-.18,YN-.18),(7.3,YN-.18)]
        for p,q in zip(P,P[1:]):b.tube((*p,ZF+.20),(*q,ZF+.20),r,'mm_red',6 if near else 3)
        if near:
            for p,q in zip(P,P[1:]):
                n=max(1,round(math.dist(p,q)/2.05));[b.tube((p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,ZF-.02),(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,ZF+.20),.02,'mm_red',5) for i in range(n+1)]
    # light court: walls look inwards (inferred), floor on the ground
    for p,q in zip(cin,cin[-1:]+cin[:-1]):
        pass
    for p,q in zip(cin[1:]+cin[:1],cin):
        with edge(b,p,q):
            L=math.dist(p,q);wl(b,0,L,0,ZR+.35,BR,grid(L,3,1.9,((.5,2.4),(4.4,6.4)),WT) if lv>=0 else (),lv,rng)
    b.face([(*p,0) for p in cin],'mm_gran')
    for p,q in zip(cin,cin[1:]+cin[:1]):
        with edge(b,p,q):L=math.dist(p,q);b.face([(0,0,ZR),(L,0,ZR),(L,0,ZR+.35),(0,0,ZR+.35)],CC);b.face([(0,0,ZR+.35),(L,0,ZR+.35),(L,.0001,ZR+.35),(0,.0001,ZR+.35)],CC) if 0 else None
    b.sweep(cin,[(.28,ZR),(.28,ZR+.36),(0,ZR+.36)],CC,True) if lv>=0 else None
    # ================================================================ foyer glass
    zs=[.03,1.46,2.10,3.08,4.62,5.22,ZB];Y0=-12.65;GE=1.50;PE=-4.50
    with edge(b,(XG,Y0),(XG,GE)):
        L=GE-Y0;n=14;k=8;xm=L*k/n
        glazing(b,0,xm,zs,k,.03);glazing(b,xm,L,zs[3:],n-k,.03)
    b.face([(XG-.03,GE,3.08),(XG-.03,GE,ZB),(XG,GE,ZB),(XG,GE,3.08)],BR)
    with edge(b,(XG,GE),D0):Q(b,0,D0[1]-GE,3.08,ZB,BR)
    b.fill([(XG-.02,Y0,ZB),(XG-.02,GE,ZB),(14.6,GE,ZB),(14.6,Y0,ZB)],CC) if 0 else None
    p,q=(13.05,-13.0),(XG-.03,Y0+.03)
    with edge(b,p,q):glazing(b,0,math.dist(p,q),zs,3,.0)
    b.fill([(14.16,-14.11,ZB),(XG,-12.65,ZB),(XG-.4,-12.5,ZB),(12.9,-12.95,ZB)][::-1],CC)
    # ---- entrance recess: glazed cheek, doors, round brick column, white soffit, canted brick wall with two more doors and the brass plates
    BL_,TP_=(17.79,-20.30),(19.40,-20.30);X1=13.40;yd0,yd1=-2.55,3.42;cy=(XG-.03,PE),(X1,yd0)
    with edge(b,cy[1],cy[0]):L=math.dist(*cy);b.push(Matrix.Rotation(math.pi,4,'Z')@Matrix.Translation((-L,0,0)));glazing(b,0,L,zs[:4],2,0,'mm_mir2');b.pop()
    with edge(b,(X1,yd0),(X1,yd1)):
        L=yd1-yd0;leaf(b,0,1.35,.0,2.95,0,1,tr=2.2);leaf(b,1.35,4.30,.0,2.95,0,4,tr=2.2);wl(b,4.30,L,0,3.05,BR,(),lv,rng)
        if near:
            for i in range(4):
                x=1.35+.7375*i;[b.box(x+.09,x+.65,-.012,0,z,z+.05,'mm_white','n') for z in(1.25,)]
    side(b,(X1,yd1),D0,0,3.08,(),rng=rng,sol=False,pl=False)
    b.fill([(XG,PE,3.05),(XG,D0[1],3.05),(X1,yd1,3.05),(X1,yd0,3.05)][::-1],'mm_white');conc(b,[(XG+.02,PE+.12),(XG+.42,PE+.12),(XG+.42,2.3),(XG+.02,2.3)],2.74,3.06,'mm_white')
    b.lathe([(.30,0),(.30,3.05)],BR,20 if lv>1 else 12 if near else 6,15.05,-2.45)
    LD=math.dist(D0,D1)
    side(b,D0,D1,0,ZB,[(.96,1.80,0,2.25,WD),(2.98,3.78,0,2.25,WD)],rng=rng,pl=False)
    if near:
        with edge(b,D0,D1):
            for a,c,z0,z1,T in((.19,.72,1.62,2.25,('国家艺术','文化传承基地')),(2.26,2.82,1.38,2.27,('清华大学','艺术教育中心','学生文化活动中心'))):
                b.box(a,c,-.03,0,z0,z1,'mm_brass','n')
                if lv>1:[text(b,t,(a+c)/2,-.031,z1-.17-(z1-z0-.12)/len(T)*i,.5*min(.09,.62*(c-a)/len(t)*1.6),'mm_ink',LB,.012,1.05) for i,t in enumerate(T)]
            b.box(1.98,2.12,-.10,0,2.62,2.76,'mm_white','n')
    if near:                                                                   # wall cameras (video_9, video_14.3), downpipes (inferred on the west and north walls)
        for p,q,x_,z in((D1,(XE,EC),.45,3.02),(D1,(XE,EC),13.2,2.75),(CN,(NW_[0]-6,YN),.9,3.0),((20.32,-20.30),(19.40,-19.38),.45,2.85)):
            with edge(b,p,q):b.box(x_-.05,x_+.05,-.34,0,z,z+.07,'mm_white','n');b.box(x_-.06,x_+.06,-.40,-.28,z-.12,z,'mm_white','');b.ball(.09,x_,-.34,z-.18,'mm_white',8)
        for p,q,L_ in(((-33.0,12.6),(-32.6,-24.5),(8.24,20.61,32.97)),((-9.8,18.6),(-22.6,18.6),(4.3,8.5)),((2.75,YN),(-9.8,YN),(6.3,))):
            with edge(b,p,q):
                for x_ in L_:b.lathe([(.055,-F),(.055,ZB if L_==(6.3,) else TB)],'pipe',6,x_,-.075)
    # ---- pergola porch: round black posts, two black chords with short uprights, little glass pyramids, round lamps
    xa,xb,ya,yb=17.20,18.75,-3.05,-4.60;zl,zt=3.17,4.08;yn=[ya+(6.1-ya)*i/6 for i in range(7)]
    if lv>=0:
        r=.075;ch=[(XG,yb),(xa,yb),(xa,ya),(xb,ya),(xb,6.12)]
        for z in(zl,zt):
            for p,q in zip(ch,ch[1:]):bar(b,(*p,z),(*q,z),r)
            bar(b,(xa,ya,z),(xa,4.65,z),r);bar(b,(XG+.05,ya,z),(xa,ya,z),r*.9)
        for y in yn[1:]:
            q=XG+.05 if y<3.3 else XG+(y-3.3)*1.12
            for z in(zl,zt):bar(b,(q,y,z),(xb,y,z),r*.8)
        yy=[(yn[i]+yn[i+1])/2 for i in range(6)]
        for y in yn+yy if near else yn:b.lathe([(.07,zl),(.07,zt)],'mm_black',8 if near else 4,xb,y)
        for x_,y in[(xa,yb),(xa,ya),((xa+XG)/2,yb)]+[(xa,y) for y in yn[1:5]]:b.lathe([(.07,zl),(.07,zt)],'mm_black',8 if near else 4,x_,y)
        for x_,y in((xb,ya),(xa,ya),(xa,yb),(xb,3.30),(xa,2.75),(xa,4.10)):b.lathe([(.105,0),(.105,zl)],'mm_black',14 if near else 5,x_,y)
        cells=[(XG+.05,xa,yb,ya)]+[(a,c,yn[i],yn[i+1]) for i in range(6) for a,c in((XG+.05,xa),(xa,xb)) if not(a<xa and i>3)]
        for a,c,e,g in cells:
            q=[(a+.09,e+.09,zl+.08),(c-.09,e+.09,zl+.08),(c-.09,g-.09,zl+.08),(a+.09,g-.09,zl+.08)];h=((a+c)/2,(e+g)/2,zl+.62)
            for i in range(4):b.face([q[i],q[(i+1)%4],h],'mm_pyr')
            if near:
                for i in range(4):b.tube(q[i],h,.018,'mm_black',4)
            b.face(q[::-1],'mm_pyr')
        if near:
            for y in yn[1:]:b.ball(.075,xb-.55,y-.2,zl-.06,'mm_lamp',8);b.ball(.075,xa-.4,y-.6,zl-.06,'mm_lamp',8)
    else:b.box(XG,xb,yb,5.6,zl,zt,'mm_black','')
    # ---- concrete column with two cross arms where the glass meets the blank wall
    b.lathe([(.285,0),(.285,ZB+.1)],CC,24 if lv>1 else 14 if near else 6,14.72,-14.08)
    with b.at(14.84,-14.06,0,-6):b.box(-.30,.30,-1.34,1.26,3.04,3.70,CC,'')
    with b.at(14.84,-14.06,0,-6):b.box(-.30,.30,-1.34,.9,6.87,7.50,CC,'')
    # ================================================================ wedge: blank sign wall, cut tip, south wall with the deep recess
    T0,T1,TS,TN,TW=(17.70,-20.30),(17.70,-17.70),(8.66,-20.30),(8.00,-8.00),None;W0=[TS,T0,T1,TN]
    with edge(b,T1,TN):
        L=math.dist(T1,TN);wl(b,0,L,0,TB,BR,(),lv,rng);sold(b,0,6.6,2.20,2.46)
        b.box(0,6.6,-.035,0,-F,-.02,CC,'nb')
        if near:                                                               # 蒙民偉樓, written from right to left; the characters do not stand on one line
            for i,(c,h,d) in enumerate(zip('樓偉民蒙',(.56,.50,.46,.56),(.0,.03,.05,-.03))):text(b,c,1.04+.52*i,-.0,2.56+d,h,'mm_ink',XK,.07,1)
    with edge(b,T0,T1):wl(b,0,2.6,0,TB,BR,(),lv,rng);b.box(0,2.6,-.035,0,-F,0,CC,'nb');sold(b,0,2.6,2.20,2.46)
    with edge(b,TN,TS):wl(b,0,math.dist(TN,TS),ZR if 0 else 0,TB,BR,(),lv,rng)
    RW,RE,RD=8.98,14.50,-17.5                                                  # recess x0 x1 and its back
    with edge(b,TS,T0):
        o=TS[0];L=T0[0]-o;wl(b,0,L,0,TB,BR,[(RW-o,RE-o,0,7.45,None),(11.72-o,12.76-o,8.36,9.67,WS)],lv,rng)
        for a,c in((0,RW-o),(RE-o,L)):sold(b,a,c,2.20,2.46)
        b.box(0,L,-.035,0,-F,-.0,CC,'nb')
    with edge(b,(RW,RD),(RE,RD)):wl(b,0,RE-RW,0,7.45,BR,[(.6,2.5,.4,2.7,WT),(3.0,4.9,.4,2.7,WT),(.6,2.5,4.3,6.4,WT),(3.0,4.9,4.3,6.4,WT)],lv,rng)
    b.face([(RW,-20.3,0),(RW,RD,0),(RW,RD,7.45),(RW,-20.3,7.45)],BR);b.face([(RE,RD,0),(RE,-20.3,0),(RE,-20.3,7.45),(RE,RD,7.45)],BR);b.face([(RW,-20.3,7.45),(RW,RD,7.45),(RE,RD,7.45),(RE,-20.3,7.45)],CC);b.face([(RW,-20.3,0),(RE,-20.3,0),(RE,RD,0),(RW,RD,0)],'mm_gran')
    for z0,z1 in((3.12,3.70),(6.74,7.45)):b.box(RW,RE,-20.34,-19.75,z0,z1,CC,'we' if z1<7 else 'wet')
    band(b,W0,TB,TT,11.6,True,o=.05);b.fill([(*p,11.6) for p in W0],'mm_roof')
    with edge(b,T1,TN):                                                        # the wall ends in a concrete T that carries the coping (video_36)
        L=math.dist(T1,TN);b.box(L-1.75,L+.55,-.02,.45,TB-.62,TB+.01,CC,'');b.box(L-.55,L-.05,.02,.42,ZR,TB-.6,CC,'bt')
    # ---- the free pier at the tip: slots on both sides, concrete slab across, black steel lattice above it
    TP=(20.32,-20.30);BL=[(19.40,-20.30),TP,(19.40,-19.38)]
    b.prism(BL,-F,-.0,CC,False)
    for p,q in zip(BL,BL[1:]+BL[:1]):
        with edge(b,p,q):L=math.dist(p,q);Q(b,0,L,0,10.78,BR);sold(b,0,L,2.20,2.46)
    b.fill([(*p,10.78) for p in BL],BR);conc(b,[(17.60,-20.34),(19.40,-20.34),(19.40,-19.36),(17.28,-17.24),(17.0,-17.75),(17.68,-18.2)],6.76,7.60)
    with edge(b,(17.79,-20.30),(19.40,-20.30)):Q(b,0,1.61,-F,0,CC);Q(b,0,1.61,0,6.78,BR);sold(b,0,1.61,2.20,2.46)
    b.face([(17.79,-20.3,-F),(17.79,-20.3,6.8),(17.79,-20.0,6.8),(17.79,-20.0,-F)],'mm_void');b.face([(17.70,-20.05,-F),(17.79,-20.05,-F),(17.79,-20.05,6.8),(17.70,-20.05,6.8)],'mm_void');b.box(17.62,17.82,-20.36,-20.1,3.04,3.70,CC,'n')
    with edge(b,(19.40,-20.12),(17.70,-18.42)):glazing(b,0,math.dist((19.4,-20.12),(17.7,-18.42)),[0,1.02,2.12,3.15,3.70,4.80,5.85,6.78],2,0,'mm_teal','mm_fr',.09)
    b.face([(19.40,-20.12,0),(17.70,-18.42,0),(17.70,-17.70,0),(19.40,-19.40,0)][::-1],'mm_gran')
    with edge(b,(19.40,-19.40),(17.70,-17.70)):Q(b,0,2.404,-F,0,CC)
    A1,A2,A3=(19.12,-19.92,12.75),(17.86,-19.72,14.08),(17.86,-18.20,14.36);z0=7.6
    if lv>=0:
        nk=3 if near else 1;ht=lambda t,p,q:p[2]+(q[2]-p[2])*t;RZ=[z0+h for h in(.60,1.14,2.22,2.76,3.30,3.84,4.38,4.92,5.46,6.0,6.54)]
        for p,q in((A1,A2),(A2,A3),(A3,A1)):
            for i in range(nk):
                t=i/nk;x_,y_=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t;bar(b,(x_,y_,z0),(x_,y_,ht(t,p,q)),.048 if i==0 else .038)
            bar(b,p,q,.05)
            for z in RZ if near else RZ[::3]:
                if z>max(p[2],q[2])-.2:continue
                t0,t1=0,1
                if z>min(p[2],q[2]):
                    t=(z-p[2])/(q[2]-p[2]);t0,t1=(t,1) if q[2]>p[2] else (0,t)
                if t1-t0>.08:bar(b,(p[0]+(q[0]-p[0])*t0,p[1]+(q[1]-p[1])*t0,z),(p[0]+(q[0]-p[0])*t1,p[1]+(q[1]-p[1])*t1,z),.034)
        if near:                                                               # two stiffening rings with a cross piece
            for z in(RZ[2],RZ[6]):bar(b,((A1[0]+A2[0])/2,(A1[1]+A2[1])/2,z),(A3[0],A3[1],z),.03);bar(b,((A1[0]+A3[0])/2,(A1[1]+A3[1])/2,z),(A2[0],A2[1],z),.03)
    else:
        for p,q in((A1,A2),(A2,A3),(A3,A1)):bar(b,p,q,.06);bar(b,(p[0],p[1],z0),p,.06)
    # ================================================================ tall west part (three storeys), low roof, middle part to the south
    # its south-east corner is a bay 1.15 m proud of the main wall (arts2.jpg, video_57: corner v = -24.5, jog at v = -22.15)
    WB=-18.75;WM=-19.90;WS_=-24.50;WJ=-22.15
    WQ=[(-32.6,WS_),(WB,WS_),(WB,WJ),(WM,WJ),(WM,-3.9),(-9.8,-3.9),(-9.8,18.6),(-22.6,18.6),(-33.0,12.6)];R3=((.85,2.26),(4.45,6.35),(7.95,9.85))
    SEc=(WB,WS_);c0,c1=(-20.45,WS_),(WB,-23.55);SW_=sty(cv=(),rh=(),fr='mm_fr',fw=.06,rev=.14,half=0,g=GL)
    side(b,WQ[0],c0,0,TB,grid(math.dist(WQ[0],c0),3,2.1,R3,WT),rng=rng)
    side(b,c1,WQ[2],3.70,TB,(),rng=rng);side(b,WQ[2],WQ[3],3.70,TB,(),rng=rng)
    side(b,c0,(WM,WS_),0,3.70,(),rng=rng);side(b,(WM,WS_),WQ[3],0,3.70,(),rng=rng)
    side(b,WQ[3],WQ[4],0,TB,[(.12,.80,8.35,9.02,SW_),(.12,.80,4.95,5.60,SW_)],rng=rng)
    for i,(p,q) in enumerate(zip(WQ,WQ[1:]+WQ[:1])):
        if i<4:continue
        L=math.dist(p,q);o=grid(L,2,2.1,(R3[2],),WT) if i==4 else grid(L,5,2.1,(R3[2],),WT) if i==5 else grid(L,9,2.1,R3,WT) if i==8 else grid(L,3,2.1,R3,WT)
        side(b,p,q,0,TB,o,rng=rng)
    for z0,zs_,z1,z2 in((3.70,4.66,6.62,6.90),(7.54,8.38,10.45,TB)):              # corner windows above the concrete boxes (video_57, video_53)
        for p,q in((c0,SEc),(SEc,c1)):
            L=math.dist(p,q)
            with edge(b,p,q):Q(b,0,L,z0,zs_,BR);b.box(0,L+(.05 if p==c0 else 0),-.07,.1,zs_,zs_+.09,'mm_white','n');Q(b,0,L,z1,z2,BR)
        cornerbay(b,c0,SEc,c1,zs_+.09,z1,rng);k,j=c0[0],c1[1]
        b.face([(k,WS_,zs_),(k,WS_+.12,zs_),(k,WS_+.12,z1),(k,WS_,z1)],BR);b.face([(WB-.12,j,zs_),(WB,j,zs_),(WB,j,z1),(WB-.12,j,z1)],BR);b.fill([(k,WS_,z1),(WB,WS_,z1),(WB,j,z1),(WB-.12,j,z1),(WB-.12,WS_+.12,z1),(k,WS_+.12,z1)][::-1],BR)
    for z0,z1,yn_ in((3.12,3.70,-21.13),(6.90,7.54,-21.95)):conc(b,[(c0[0]-.05,WS_-.12),(WB+.12,WS_-.12),(WB+.12,yn_),(WM-.05,yn_),(WM-.05,WS_+.4),(c0[0]-.05,WS_+.4)],z0,z1)
    if near:b.lathe([(.06,-F),(.06,3.12),(.06,6.7)],'mm_red',8,WM+.10,-20.95)                 # red downpipe in the corner (arts2.jpg)
    band(b,WQ,TB,TT,11.6,True);b.fill([(*p,11.6) for p in WQ],'mm_roof')
    # ---- low flat roof between them with the white plant box; sheet roof on the tall part (satellite, video_57)
    b.face([(WM,-14.3,7.3),(-9.8,-14.3,7.3),(-9.8,-3.9,7.3),(WM,-3.9,7.3)],'mm_roof');b.face([(-9.8,-14.3,7.3),(-8.95,-14.3,7.3),(-8.95,-9.2,7.3),(-9.8,-9.2,7.3)],'mm_roof');b.face([(-8.95,-14.3,6.9),(-8.95,-9.2,6.9),(-8.95,-9.2,7.3),(-8.95,-14.3,7.3)],CC)
    if lv>=0:
        b.box(-16.0,-9.85,-12.0,-8.95,7.3,9.5,'alu_white','b');[Q(b,-15.7+1.48*i,-14.45+1.48*i,7.7,9.3,'grille',-12.01) for i in range(4)] if near else None
        b.box(-26.3,-20.9,-18.7,-14.8,11.6,12.40,'grille','bt');b.box(-26.8,-20.4,-19.1,-14.4,12.40,12.52,'alu_grey','')
    # ---- south part on a grid of 5.87 m: shallow arcade under a gallery, ribbon windows behind a brick parapet, concrete beams standing on the roof
    #      (arts2.jpg enlarged: pillars, fins, soffit and beams meet the same lines; beam spacing 2.94 m also on the satellite picture)
    YP,GY,AY,EY=-22.60,-20.28,-19.10,-20.65;X0,X2,X8=WM,8.66,-8.80;GU=(2.94,-2.93,X8,-14.67);YT=-20.65;XW=-14.5;ST_='mm_gran'
    b.fill([(XW,YT,0),(8.60,YT,0),(8.60,-20.28,0),(X2,-20.28,0),(X2,AY,0),(X8,AY,0),(X8,GY,0),(XW,GY,0)],ST_);Q(b,XW,8.60,-F,0,ST_,YT)
    with edge(b,(XW,GY),(XW,YT)):Q(b,0,GY-YT,-F,0,CC)
    with edge(b,(8.60,YT),(8.60,-20.28)):Q(b,0,.37,-F,0,CC)
    if lv>=0:
        with edge(b,(XW,YT),(8.60,YT)):
            for i in range(5):b.box(0,8.60-XW,-.30*(5-i),0,-F+.15*i,-F+.15*(i+1),ST_,'nb')
    # dark glazing behind the pillars, with slim pale door frames
    with edge(b,(X8,AY),(X2,AY)):
        L=X2-X8;Q(b,0,L,0,3.14,'glass')
        if lv>=0:
            for i in range(24):x=L*i/23;b.box(max(0,x-.03),min(L,x+.03),-.05,0,0,3.14,'mm_wfr' if i%6 in(2,3,4) else 'mm_fr','nbt') if near else Q(b,max(0,x-.03),min(L,x+.03),0,3.14,'mm_fr',-.01)
            for z in(.10,2.25,3.08):b.box(0,L,-.045,0,z-.05,z+.05,'mm_fr','nwe') if near else Q(b,0,L,z-.05,z+.05,'mm_fr',-.012)
    if lv>=0:
        for x_ in(3.24,-2.68):b.box(x_-.38,x_+.38,-20.40,-19.92,0,3.14,BR,'bt')
    b.box(X8,X2,YP,AY,3.14,3.70,CC,'n')
    if near:[b.box(max(X8,x_-.09),x_+.09,YP-.14,YP,3.08,3.72,CC,'n') for x_ in(2.94,-2.93,X8+.09)];[b.lathe([(.0,3.125),(.09,3.125),(.09,3.14)][::-1],'mm_void',8,5.87-2.94*i,-21.5) for i in range(5)]
    # brick parapet of the gallery with its concrete coping; it stops short of the tall wall, a red rail closes the gap
    b.box(X8,X2,YP,YP+.22,3.70,4.87,BR,'tb');b.box(X8-.03,X2+.03,YP-.04,YP+.26,4.87,4.99,CC,'')
    for x_,e in((X2-.22,X2),(X8,X8+.22)):
        yq=-20.53 if e==X2 else GY;b.box(x_,e,YP+.22,yq,3.70,4.87,BR,'sbt');b.box(x_-.03,e+.03,YP+.26,yq,4.87,4.99,CC,'s')
    b.box(X2-.22,X2,-20.53,-20.30,3.70,4.09,BR,'nsb')
    if near:b.tube((X2-.11,-20.55,4.93),(X2-.11,-20.28,4.93),.03,'mm_red',6)
    # ribbon windows: piers on the grid lines, pale green metal frames, five panes over five
    ze=6.72
    with edge(b,(X0,GY),(X2,GY)):
        o=X0;L=X2-X0;ps=sorted(g-.36 for g in GU);xs=[0,.35]
        for g in sorted(GU):xs+=[g-.36-o,g+.36-o]
        xs+=[L];Q(b,0,L,3.70,4.52,BR)
        for i,(a,c) in enumerate(zip(xs,xs[1:])):
            if i%2==0:Q(b,a,c,4.52,ze,BR);continue
            y_=.09;b.face([(a,0,4.52),(a,y_,4.52),(a,y_,ze),(a,0,ze)],BR);b.face([(c,y_,4.52),(c,0,4.52),(c,0,ze),(c,y_,ze)],BR);b.box(a,c,-.05,y_,4.44,4.52,CC,'n')
            curtain(b,a,c,4.52,ze,5,1,y_,'mm_mir','mm_wfr',.075,.06);b.box(a,c,y_-.05,y_,5.62,5.70,'mm_wfr','nwe') if near else None
    # ground storey west of the arcade: brick wall with two wide windows, pier end towards the arcade
    WW=sty(cv=(.25,.5,.75),rh=(.72,),fr='mm_fr',fw=.07,rev=.14,sill='mm_white',half=0,g=GL)
    side(b,(X0,GY),(X8,GY),0,3.70,[(.35,3.92,.85,3.12,WW),(5.68,10.45,.85,3.12,WW)],rng=rng,sol=False)
    b.face([(X8,GY,0),(X8,AY,0),(X8,AY,3.14),(X8,GY,3.14)],BR)
    b.box(X0,X2,EY,GY+.10,ze,ze+.22,CC,'n');b.face([(-9.0,EY,ze+.225),(X2,EY,ze+.225),(X2,-9.2,ze+.225),(-9.0,-9.2,ze+.225)],'mm_roof')
    with edge(b,(-9.8,-9.2),(9.2,-9.2)):Q(b,0,17.8,ze+.2,ZF-.3,BR);b.face([(17.8,.25,ZR-.1),(0,.25,ZR-.1),(0,.25,ZF-.3),(17.8,.25,ZF-.3)],BR);b.box(0,17.8,-.03,.3,ZF-.32,ZF,CC,'b')
    # salmon-red roof over the west half, its low edge over the ribbon windows
    XS,YS=-8.62,-20.90;q=[(X0,YS,6.95),(XS,YS,6.95),(XS,-14.3,7.75),(X0,-14.3,7.75)];b.face(q,'mm_salmon');b.face([(X0,YS,6.68),(XS,YS,6.68),(XS,YS,6.95),(X0,YS,6.95)],'mm_salmon');b.face([(XS,YS,6.68),(XS,-14.3,6.68),q[2],q[1]],'mm_salmon');b.face([(X0,-14.3,7.0),(XS,-14.3,7.0),(XS,-14.3,7.75),(X0,-14.3,7.75)][::-1],'mm_salmon');b.face([(X0,YS,6.68),(X0,EY,6.68),(XS,EY,6.68),(XS,YS,6.68)],'mm_salmon')
    gx=[5.93-2.94*i for i in range(5)]
    for x_ in gx if lv>=0 else gx[::2]:b.box(x_-.16,x_+.16,EY-.02,-9.2,ze+.2,7.62,CC,'bn')
    if lv>=0:
        b.box(-8.62,X2,-14.46,-14.14,ze+.2,7.58,CC,'b');b.box(-8.92,-8.62,-14.2,-9.2,ze+.2,7.62,CC,'bn')
        b.box(gx[0]+.16,X2,-20.42,-20.24,ze+.2,7.62,CC,'bwe')                                   # upstand between the first beam and the tall wall (arts2.jpg)
    # skylights over the foyer: two rows of small pyramids (arts3.jpg, satellite)
    if near:
        for i in range(8):
            for j in range(2):
                x_,y=-2.2+1.42*i,-3.6+1.5*j;q=[(x_-.6,y-.6),(x_+.6,y-.6),(x_+.6,y+.6),(x_-.6,y+.6)];b.prism(q,ZR,ZR+.25,'mm_white',False);[b.face([(*q[k],ZR+.25),(*q[(k+1)%4],ZR+.25),(x_,y,ZR+.75)],'mm_teal') for k in range(4)]
    elif lv==0:b.box(-2.9,8.6,-4.3,-1.4,ZR,ZR+.4,'mm_teal','b')
    # ================================================================ ground that belongs to the house: terrace, steps, beds
    ST='mm_gran';xe=20.15;y0,y1=-9.5,3.95
    b.prism([(12.6,-12.6),(17.75,-17.75),(19.45,-19.45),(20.32,-20.28),(22.6,-18.2),(22.6,y0),(xe,y0),(xe,y1),(16.4,y1),(12.6,3.6)],-F,-.004,CC,True,False,ST)
    with edge(b,(xe,y0),(xe,y1)):
        L=y1-y0
        if lv<0:b.box(0,L,-1.0,0,-F,-.3,ST,'nb')
        else:
            for i in range(5):b.box(0,L,-.34*(5-i),0,-F+.15*i,-F+.15*(i+1),ST,'nb')
    if lv>=0:
        b.box(xe,xe+1.9,y1,y1+.35,-F,.02,CC,'b')
        PL=[(18.82,19.3),(24.4,19.6),(25.2,25.0),(16.9,23.3),(16.9,21.66),(18.82,21.66)]                     # planter with the tree at the north-east corner (hall1, video_9)
        b.sweep([(18.82,19.3),(24.4,19.6),(25.2,25.0),(16.9,23.3)],[(0,-F),(0,-.10),(-.2,-.10),(-.2,-.25)],CC,False);b.fill([(*p,-.22) for p in PL],'mm_soil')
        b.sweep([(xe+1.0,4.35),(23.3,4.35),(23.7,19.3)],[(0,-F),(0,-.78),(-.12,-.78),(-.12,-.85)],CC,False);b.fill([(*p,-.84) for p in [(18.83,4.35),(23.3,4.35),(23.7,19.3),(18.83,19.3)]],'mm_soil')
        # low walls and the round timber seat round the juniper at the south-east corner (video_57)
        b.box(-9.0,3.0,-28.75,-28.35,-F,-F+.50,CC,'b');b.box(-6.0,6.6,-27.5,-27.1,-F,-F+.42,CC,'b');b.sweep([(6.6,-27.5),(12.6,-27.6),(17.4,-27.1)],[(0,-F),(0,-F+.18),(-.2,-F+.18),(-.2,-F)],CC,False)
        cx,cy_,r0=21.2,-24.5,2.40;n=48 if near else 20
        b.lathe([(r0,-F),(r0,-F+.34)],'mm_void' if near else 'mm_wood',n,cx,cy_);b.lathe([(r0+.10,-F+.34),(r0+.10,-F+.44),(r0-.42,-F+.44),(r0-.42,-F+.30)],'mm_wood',n,cx,cy_);b.lathe([(r0,-F+.34),(r0+.10,-F+.34)],'mm_wood',n,cx,cy_);b.lathe([(r0-.42,-F+.30),(0,-F+.30)],'mm_soil',n,cx,cy_)
        if near:
            for i in range(90):
                with b.at(cx,cy_,0,4*i):b.box(r0,r0+.045,-.075,.075,-F+.02,-F+.34,'mm_wood','wbt')
    b.pop()
