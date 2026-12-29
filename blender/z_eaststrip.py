"""East strip of the campus (x 730-1040): 工物馆, 刘卿/英士/伟清, 自强科技楼 group (百川, 吕大龙, 2/3/5号), 供热中心 with its seven flues, 罗姆楼 (电子工程馆), 蒙民伟科技大楼, labs and sheds.
Photos used: ref/bld_center/*, ref/eaststrip/* (罗姆楼 from the east corner, 自强科技楼 from the west), research/sat.jpg. All sizes in metres in the building frame of context.Bld."""
from zkit import *
import glob
from contextlib import contextmanager
PLAIN.update(es_stone=((.62,.555,.485),.7,0),es_stonej=((.40,.36,.32),.8,0),es_sill=((.30,.30,.295),.5,.1),es_tan=((.52,.415,.33),.72,0),es_tanj=((.30,.225,.17),.8,0),es_soffit=((.26,.18,.13),.8,0),
  es_brick=((.205,.056,.038),.85,0),es_brickj=((.15,.042,.028),.9,0),es_white=((.62,.605,.56),.85,0),es_whitej=((.30,.29,.27),.9,0),es_rohm=((.215,.064,.049),.75,0),es_rohmj=((.40,.17,.13),.8,0),
  es_sky=((.17,.29,.42),.06,.5),es_sky2=((.09,.16,.25),.06,.5),es_conc=((.40,.395,.365),.9,0),es_blue=((.085,.135,.19),.06,.5),es_blued=((.030,.060,.095),.08,.45),es_bluel=((.17,.25,.32),.15,.3),es_dome=((.10,.27,.29),.12,.3),es_fin=((.33,.44,.42),.18,.1),es_glass=((.040,.055,.070),.05,.4),es_glassl=((.13,.18,.20),.08,.35),es_perf=((.12,.13,.13),.5,.3),
  es_pink=((.53,.335,.275),.85,0),es_pinkd=((.38,.20,.155),.85,0),es_salmon=((.27,.115,.085),.85,0),es_inox=((.62,.62,.62),.22,.95),es_mblue=((.045,.13,.42),.45,.2),es_mpale=((.55,.57,.55),.45,.3),es_mgreen=((.26,.33,.31),.45,.3),es_mlight=((.36,.45,.55),.45,.3),
  es_gw=((.51,.44,.345),.8,0),es_gwj=((.30,.25,.19),.85,0),es_rock=((.175,.17,.15),.9,0),es_redtxt=((.50,.03,.02),.6,0),es_letter=((.13,.135,.14),.45,.5),es_canopy=((.028,.030,.033),.4,.4),es_louv=((.10,.095,.09),.6,.2),es_louvb=((.085,.078,.072),.6,.1),es_brown=((.13,.085,.065),.8,0),es_frb=((.050,.036,.030),.55,.1))
def _font(*n):
    for k in n:
        g=glob.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{k}.ttc')
        if g:return g[0]
    return '/System/Library/Fonts/Supplemental/Songti.ttc'
XK=_font('Xingkai','Kaiti');KT=_font('Kaiti','Xingkai');LB=_font('Libian','Kaiti');HEI='/System/Library/Fonts/Hiragino Sans GB.ttc'
# ------------------------------------------------------------------ facade tools (wall frame: x along the wall, -y outside)
def qz(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def rev(b,x0,x1,z0,z1,d,m,ms=None):
    """reveal of an opening cut in y=0"""
    b.face([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],m);b.face([(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)],m);b.face([(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],m)
    if ms is not False:b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],ms or m)
def pan(b,x0,x1,z0,z1,y,fr,vs=(),hs=(),g='es_glass',fw=.07,t=.03,cell=None):
    """glazing at depth y; vs, hs = bar positions as fractions; cell={(col,row):material} overrides single panes"""
    if cell and LV>=0:
        X=[x0]+[x0+(x1-x0)*v for v in vs]+[x1];Z=[z0]+[z0+(z1-z0)*h for h in hs]+[z1]
        for i in range(len(X)-1):
            for j in range(len(Z)-1):qz(b,X[i],X[i+1],Z[j],Z[j+1],y,cell.get((i,j),cell.get((None,j),g)))
    else:qz(b,x0,x1,z0,z1,y,g)
    if LV<0:return
    if LV<2:
        e=y-.012
        for q in((x0,x0+fw,z0,z1),(x1-fw,x1,z0,z1),(x0+fw,x1-fw,z0,z0+fw),(x0+fw,x1-fw,z1-fw,z1)):qz(b,*q,e,fr)
        if LV:
            for v in vs:x=x0+(x1-x0)*v;qz(b,x-t,x+t,z0+fw,z1-fw,e,fr)
            for h in hs:z=z0+(z1-z0)*h;qz(b,x0+fw,x1-fw,z-t,z+t,e-.003,fr)
        return
    d=y-.07
    for q in((x0,x0+fw,z0,z1,'nbtw'),(x1-fw,x1,z0,z1,'nbte'),(x0+fw,x1-fw,z0,z0+fw,'nbwe'),(x0+fw,x1-fw,z1-fw,z1,'ntwe')):b.box(q[0],q[1],d,y,q[2],q[3],fr,q[4])
    for v in vs:x=x0+(x1-x0)*v;b.box(x-t,x+t,d+.01,y,z0+fw,z1-fw,fr,'nbt')
    for h in hs:z=z0+(z1-z0)*h;b.box(x0+fw,x1-fw,d+.013,y,z-t,z+t,fr,'nwe')
def facade(b,L,z0,z1,m,rows=(),jt=None,jp=1.5,jh=1.0):
    """wall 0..L with rows=[(za,zb,[(x0,x1,fn),...])]; fn(b,x0,x1,za,zb) fills the hole. jt = joint line material (stills only)"""
    z=z0;R_=sorted((r for r in rows if r[2]),key=lambda r:r[0]);J=jt and LV>1
    def vj(a,c,x0,x1): # upright joints of a plain field, level joints every jh
        if not J:return
        if x1-x0>jp*1.4:
            n=round((x1-x0)/jp)
            for i in range(1,n):x=x0+(x1-x0)*i/n;qz(b,x-.011,x+.011,a,c,-.004,jt)
        n=int((c-a)/jh+.5)
        for i in range(1,n):q=a+(c-a)*i/n;qz(b,x0,x1,q-.011,q+.011,-.0045,jt)
    for za,zb,ops in R_:
        if za-z>1e-3:
            qz(b,0,L,z,za,0,m);vj(z,za,0,L)
        x=0
        for o in sorted(ops,key=lambda o:o[0]):
            if o[0]-x>1e-3:
                qz(b,x,o[0],za,zb,0,m)
                if o[0]-x>jp*1.4:vj(za,zb,x,o[0])
                elif J and zb-za>1.4*jh:
                    k=max(2,round((zb-za)/jh))
                    for i in range(1,k):q=za+(zb-za)*i/k;qz(b,x,o[0],q-.011,q+.011,-.0045,jt)
            o[2](b,o[0],o[1],za,zb);x=o[1]
        if L-x>1e-3:
            qz(b,x,L,za,zb,0,m)
            if L-x>jp*1.4:vj(za,zb,x,L)
        if J:
            for q in(za,zb):
                x=0
                for o in sorted(ops,key=lambda o:o[0])+[(L,L)]:
                    if o[0]-x>.05:qz(b,x,o[0],q-.011,q+.011,-.005,jt)
                    x=o[1]
        z=zb
    if z1-z>1e-3:qz(b,0,L,z,z1,0,m);vj(z,z1,0,L)
def cols(a,c,n,w,fn):
    """n equal bays between a and c, windows w wide"""
    p=(c-a)/n;return [(a+p*(i+.5)-w/2,a+p*(i+.5)+w/2,fn) for i in range(n)]
SIDES=dict(S=lambda x0,x1,y0,y1:((x0,y0),(x1,y0)),E=lambda x0,x1,y0,y1:((x1,y0),(x1,y1)),N=lambda x0,x1,y0,y1:((x1,y1),(x0,y1)),W=lambda x0,x1,y0,y1:((x0,y1),(x0,y0)))
def vol(b,x0,x1,y0,y1,z0,z1,m,rows={},par=1.0,rm='roof_mid',cop=None,jt=None,jp=1.5,jh=1.0,skip='',mats={},cope=.0):
    """box with facades; rows={'S':fn(L)->rows}; roof lies par below the top z1"""
    for k,f in SIDES.items():
        if k in skip:continue
        p,q=f(x0,x1,y0,y1);L=math.dist(p,q);r=rows.get(k)
        with edge(b,p,q):facade(b,L,z0,z1,mats.get(k,m),r(L) if r else (),jt,jp,jh)
    q=R(x0,x1,y0,y1);cop=cop or m
    if cope and LV>=0:b.sweep(q,[(0,z1-.12),(cope,z1-.12),(cope,z1+.03),(-.35,z1+.03),(-.35,z1-par)],cop,True)
    else:b.sweep(q,[(0,z1),(-.35,z1),(-.35,z1-par)],cop,True)
    b.face([(x0+.3,y0+.3,z1-par+.01),(x1-.3,y0+.3,z1-par+.01),(x1-.3,y1-.3,z1-par+.01),(x0+.3,y1-.3,z1-par+.01)],rm)
def plant(s,x0,x1,y0,y1,z,n,m='acbox'):
    """rows of condensers and vents on a roof"""
    if LV<0:return
    n=n if LV else n//2;rg=s.rng
    for _ in range(n):
        x,y=rg.uniform(x0,x1),rg.uniform(y0,y1);t=rg.random()
        if t<.6:
            for i in range(rg.randint(2,4)):
                if x+i*1.3<x1+1:s.b.box(x+i*1.3-.5,x+i*1.3+.5,y-.42,y+.42,z-.45,z+1.4,m,'b')
        elif t<.85:s.b.box(x-.5,x+.5,y-.5,y+.5,z-.45,z+.8,'conc','b')
        else:s.b.cyl(.2,z-.45,z+1.2,'steel',x,y,8)
def pent(b,x0,x1,y0,y1,z,h,m,rm='roof_pale',jt=None):vol(b,x0,x1,y0,y1,z-.3,z+h,m,{},.25,rm,jt=jt,jp=1.6,jh=1.2)
def steps(b,x0,x1,y,z,n,m='granite',run=.34,cheek=0,cm='granite'):
    """straight flight down to the ground in front of y (towards -y)"""
    h=z/n
    for i in range(n):b.box(x0,x1,y-run*(n-i),y,h*i,h*(i+1),m,'nb')
    if cheek:
        for a in(x0-cheek,x1):b.box(a,a+cheek,y-run*n-.1,y,0,z+.35,cm,'nb')
_text=text
def text(*a,**k):
    if LV>=0:_text(*a,**k)
def vtext(b,s,x,y,z,h,m,font,pitch=None):
    """lettering written downwards, z = top of the first character"""
    for i,c in enumerate(s):text(b,c,x,y,z-h*.86-i*(pitch or h*1.12),h,m,font,.08)
def louvre(m='es_louv',fm='es_canopy',gap=.22,d=.16):
    def f(b,x0,x1,z0,z1):
        rev(b,x0,x1,z0,z1,d,fm);qz(b,x0,x1,z0,z1,d,m)
        if LV>0:
            n=int((z1-z0)/(gap if LV>1 else gap*2.5))
            for i in range(n):z=z0+(z1-z0)*(i+.15)/n;g_=.03 if LV>1 else .06;b.face([(x0,.03,z),(x1,.03,z),(x1,d,z+gap*.6),(x0,d,z+gap*.6)],fm);b.face([(x0,d,z+gap*.6-g_),(x1,d,z+gap*.6-g_),(x1,.03,z-g_),(x0,.03,z-g_)],fm);b.face([(x0,.03,z-g_),(x1,.03,z-g_),(x1,.03,z),(x0,.03,z)],fm)
    return f
def dark(g='es_glass',d=.35,m=None,fr='frame_dark',vs=(.5,),hs=(.7,)):
    """plain window: reveal in m, glass"""
    def f(b,x0,x1,z0,z1):
        if LV<0:qz(b,x0,x1,z0,z1,0,g);return
        rev(b,x0,x1,z0,z1,d,m or 'conc');pan(b,x0,x1,z0,z1,d,fr,vs,hs,g)
    return f
# ------------------------------------------------------------------ 自强科技楼 group
ZS='es_stone';ZJ='es_stonej'
def zw(b,x0,x1,z0,z1):
    """window with the sloped grey sill: narrow casement left, large pane right"""
    if LV<0:qz(b,x0,x1,z0,z1,0,'es_glass');return
    d=.42;s=.58;rev(b,x0,x1,z0,z1,d,ZS,False)
    b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0+s),(x0,d,z0+s)],'es_sill')
    if LV>0:
        for a in(x0,x1-.07):b.box(a,a+.07,.10,d,z0+.1,z1,'es_canopy','nbt')
        b.box(x0+.07,x1-.07,.10,d,z1-.07,z1,'es_canopy','nt')
    pan(b,x0+.02,x1-.02,z0+s,z1,d,'es_canopy',(.36,),(.80,),'es_glass',.07,.035,{(1,0):'es_glassl'})
def zt(b,x0,x1,z0,z1):
    """tall top-storey window, glass set back"""
    if LV<0:qz(b,x0,x1,z0,z1,0,'es_glass');return
    d=.75;w=x1-x0;rev(b,x0,x1,z0,z1,d,ZS,'es_sill');pan(b,x0,x1,z0,z1,d,'es_canopy',(.2,.8) if w>2.6 else (.5,),(.34,.67),'es_glass',.08,.035,{(1,1):'es_glassl',(1,2):'es_glassl'} if w>2.6 else None)
def zb(b,x0,x1,z0,z1):
    """base window two to three storeys high: dark glass, pale glass shelf at each floor, dark apron"""
    if LV<0:qz(b,x0,x1,z0,z1,0,'es_glass');return
    d=.55;rev(b,x0,x1,z0,z1,d,ZS);qz(b,x0,x1,z0,z0+.8,d-.08,'es_canopy');b.face([(x0,d-.08,z0+.8),(x1,d-.08,z0+.8),(x1,d,z0+.8),(x0,d,z0+.8)],'es_canopy');pan(b,x0,x1,z0+.8,z1,d,'es_canopy',(),(.18,.36,.55,.73,.87),'es_glass',.09,.03)
    if LV>0:
        for z in(z0+1.0,z0+(z1-z0)*.45,z0+(z1-z0)*.68):b.box(x0,x1,.12,d,z,z+.16,'es_fin','nwe')
def zp(b,x0,x1,z0,z1):dark('es_glass',.4,ZS,'es_canopy',(.5,),(.75,))(b,x0,x1,z0,z1)
Z0,ZF,ZN=9.3,3.62,10 # base, storey, ordinary storeys; tall storey above
ZT=Z0+ZF*ZN;ZH=52.0
def zrows(L,a,c,n,w=2.05,top=None,base=zb,nr=ZN,zn=None,bz=(.35,8.2)):
    C=cols(a,c,n,w,zw);r=[]
    if base:r.append((bz[0],bz[1],cols(a,c,n,w*.92,base)))
    for k in range(nr):z=Z0+ZF*k;r.append((z+.55,z+3.2,C))
    if top:r.append((ZT+.5,ZT+5.2,top))
    return r
def crown(b,L,ops,z0,z1,ex=1.05,w=.72):
    """raised stone frames round the wide top windows; they stand above the lower parapet between them"""
    for a,c in ops:
        for q in((a-w,a,z0,z1+ex),(c,c+w,z0,z1+ex)):b.box(q[0],q[1],-.3,.9,q[2],q[3],ZS,'')
        b.box(a,c,-.3,.9,z1-.95,z1+ex,ZS,'');b.box(a,c,-.3,.0,z0,z0+.42,ZS,'')
def zband(b,x0,x1,y0,y1,z=Z0-.35,skip=''):
    if LV<0:return
    for k,f in SIDES.items():
        if k not in skip:
            p,q=f(x0,x1,y0,y1)
            with edge(b,p,q):b.box(-.05,math.dist(p,q)+.05,-.05,0,z,z+.16,ZJ,'n')
def zcanopy(b,xc,w=9,z=5.4,d=4.2):
    """black steel canopy hung from two rods, dark glazed doors behind"""
    b.box(xc-w/2,xc+w/2,-d,0,z,z+.75,'es_canopy','n')
    if LV<0:return
    b.box(xc-w/2+.5,xc+w/2-.5,-d+.5,-.3,z-.02,z,'es_louv','tnsew')
    for i in range(1,4):b.box(xc-w/2+w*i/4-.03,xc-w/2+w*i/4+.03,-d-.015,-d,z,z+.75,'es_louv','n')
    for e in(-1,1):b.tube((xc+e*(w/2-1.1),-d+.5,z+.7),(xc+e*(w/2-1.1),-.02,z+3.4),.09,'steel',8)
    if LV>0:
        for x in(xc-1.15,xc-.12,xc+.05,xc+1.08):b.box(x,x+.05,.38,.5,1.0,2.4,'steel','n')
def zdoor(b,x0,x1,z0,z1):
    if LV<0:qz(b,x0,x1,z0,z1,0,'es_glass');return
    rev(b,x0,x1,z0,z1,.5,'es_canopy');pan(b,x0,x1,z0,z1,.5,'es_canopy',[i/6 for i in range(1,6)],(.55,.75),'es_glass',.1,.04)
def tower_west(s,x0,x1,x2,x3,y0,y1,frames,door=True,pen=()):
    """百川楼 / 2号楼: lower west block (x0-x1) with 6 narrow windows on its end, main block (x1-x2), recessed dark link (x2-x3).  frames=True: raised top frames"""
    b=s.b;t=2.0;WT=48.4
    top6=lambda L:[(z0+.5+ZF*k,z0+.5+ZF*k+(2.65 if k<9 else 4.9),cols(2.6,L-2.9,6,1.75,zw if k<9 else zt)) for z0 in(Z0,) for k in range(10)]+[(.35,8.2,cols(2.6,L-2.9,6,1.75,zb))]
    side=lambda a,c,n:(lambda L:[(Z0+.5+ZF*k,Z0+.5+ZF*k+(2.65 if k<9 else 4.9),cols(a,c,n,1.75,zw if k<9 else zt)) for k in range(10)]+[(.35,8.2,cols(a,c,n,1.75,zb))])
    vol(b,x0,x1,y0+t,y1-t,0,WT,ZS,dict(W=top6,S=side(x1-x0-4.9,x1-x0-.3,2),N=side(.3,4.9,2)),1.1,'roof_dark',jt=ZJ,skip='E');zband(b,x0,x1,y0+t,y1-t,skip='E')
    L=x2-x1;n=16;a,c=2.0,L-3.4
    if frames:
        p=(c-a)/6;T=[(a+p*(i+.5)-2.55,a+p*(i+.5)+2.55,zt) for i in range(6)];G=[(a+p*i-.55,a+p*i+.55,zt) for i in range(1,6)]
    else:T=[(a+(c-a)*(i+.5)/10-1.65,a+(c-a)*(i+.5)/10+1.65,zt) for i in range(10)];G=[]
    def south(L):
        r=zrows(L,a,c,n)
        if door:r[0]=(.35,8.2,[o for o in r[0][2] if abs((o[0]+o[1])/2-L/2)>5.2]+[(L/2-4.6,L/2+4.6,zdoor)])
        r.append((ZT+.5,ZT+5.2,T+G));return r
    north=lambda L:zrows(L,L-c,L-a,n)+[(ZT+.5,ZT+5.2,[(L-o[1],L-o[0],zt) for o in T+G])]
    H=ZH-(1.0 if frames else 0);vol(b,x1,x2,y0,y1,0,H,ZS,dict(S=south,N=north),H-50.76,'roof_mid',jt=ZJ);zband(b,x1,x2,y0,y1)
    if frames:
        with edge(b,(x1,y0),(x2,y0)):crown(b,L,[(o[0],o[1]) for o in T],ZT+.05,ZH-.9)
        with edge(b,(x2,y1),(x1,y1)):crown(b,L,[(L-o[1],L-o[0]) for o in T],ZT+.05,ZH-.9)
    if door:
        with edge(b,(x1,y0),(x2,y0)):zcanopy(b,L/2)
        b.box((x1+x2)/2-7,(x1+x2)/2+7,y0-5,y0,0,.3,'granite','nb');b.box((x1+x2)/2-7.5,(x1+x2)/2+7.5,y0-5.4,y0,0,.15,'granite','nb')
    # link: louvred bays, then a glass slot, two storeys lower
    def link(L):
        g=min(1.4,L*.3);return [(Z0+ZF*k+.5,Z0+ZF*k+3.0,[(.35,L-g-.3,louvre('es_louv','es_canopy',.42)),(L-g,L-.05,dark('es_glassl',.2,ZJ,'es_canopy',(),(.3,)))]) for k in range(10)]
    vol(b,x2,x3,y0+4.2,y1-4.2,0,ZT+1.2,'es_louvb',dict(S=link,N=link),.8,'roof_mid',skip='W')
    for q in pen:pent(b,*q,ZS,jt=ZJ)
def baichuan(s):
    # local y -14.6..11, x -42.5..21.2
    tower_west(s,-42.5,-33.5,19.6,21.3,-14.6,11.0,True,True,((-31,-14,-8,7,ZH-2.2,6.6),(-24,-17,-6,5,ZH+4.3,2.4),(-12,4,-1,8,ZH-2.2,3.6),(8,18,-10,6,ZH-2.2,4.6)))
    b=s.b
    for x in(-6,2,10):b.box(x,x+3.4,-13.2,-10.4,ZH-2.2,ZH+.6,'alu_white','b')
    plant(s,-30,17,-13,-9.5,ZH-1.22,8)
    if LV>=0: # shallow terrace, wall and grass bank along the south (sat)
        b.box(-28,14,-19.4,-14.9,0,.45,'granite','b')
def ziqiang2(s):
    tower_west(s,-37.9,-29.5,17.6,25.2,-15.6,10.3,False,True,((-26,14,-11,5,ZH-2.2,3.2),(-22,-12,-9,3,ZH+1,2.2)))
    plant(s,-26,14,6,9,ZH-1.22,14);plant(s,-5,12,-9,3,ZH+1.01,8)
def lvdalong(s):
    b=s.b;x0,x1,y0,y1=-36.0,17.4,-15.6,10.3;L=x1-x0;a,c=1.3,L-4.4;n=16;p=(c-a)/n
    # south top row: one single window at the corner, then ten windows of 1.5 bays
    T=[(a+(c-a-p)*(i+.5)/10-1.65,a+(c-a-p)*(i+.5)/10+1.65,zt) for i in range(10)]+[(c-p/2-1.0,c-p/2+1.0,zt)]
    def south(L):
        r=[(5.5,8.5,cols(a,c,n,1.95,zp))]+[(Z0+.55+ZF*k,Z0+3.2+ZF*k,cols(a,c,n,2.05,zw)) for k in range(ZN)]+[(ZT+.5,ZT+5.2,T)]
        r.insert(0,(.3,4.3,[(1.6,3.6,zp),(4.8,6.8,zp),(8.2,14.6,zdoor),(16.0,18.0,zp),(19.4,21.4,zp)]));return r
    def east(L): # blank corner, five bays, dark slot, blank strip with two low windows
        C=[(4.2+2.85*i+.42,4.2+2.85*i+2.42) for i in range(5)];r=[(5.5,7.6,[(q[0],q[1],zp) for q in C])]
        slot=lambda b,x0,x1,z0,z1:dark('es_glass',.7,'es_canopy','es_canopy',(),(.45,))(b,x0,x1,z0,z1)
        for k in range(ZN):r.append((Z0+.55+ZF*k,Z0+3.2+ZF*k,[(q[0],q[1],zw) for q in C]+[(19.0,20.6,slot)]+([(22.0,23.8,zw)] if k<3 else [])))
        r.append((ZT+.5,ZT+5.2,[(q[0],q[1],zt) for q in C]+[(19.0,20.6,slot)]));return r
    north=lambda L:[(.35,8.2,cols(4.4,L-1.3,n,1.9,zb))]+[(Z0+.55+ZF*k,Z0+3.2+ZF*k,cols(4.4,L-1.3,n,2.05,zw)) for k in range(ZN)]+[(ZT+.5,ZT+5.2,[(L-o[1],L-o[0],zt) for o in T])]
    vol(b,x0,x1,y0,y1,0,ZH,ZS,dict(S=south,E=east,N=north),1.2,'roof_pale',jt=ZJ);zband(b,x0,x1,y0,y1)
    with edge(b,(x0,y0),(x1,y0)):
        zcanopy(b,11.4,8.4);vtext(b,'吕大龙楼',L-1.75,-.02,26.4,1.85,'es_letter',HEI,2.15)
        if LV>0:
            with b.at(L-3.15,-.02,26.2):b.push(Matrix.Rotation(math.radians(90),4,'Y'));text(b,'LYU DALONG BUILDING',4.1,0,0,.52,'es_letter',HEI,.05,1.0);b.pop()
        # one-storey podium: row of louvred openings, steel band above, glazed ramp porch at the east end
        h=4.0;d=4.6;q0=23.5
        with edge(b,(q0,-d),(L,-d)):
            W=L-q0;facade(b,W,0,h,ZS,[(.7,3.3,[(1.0+1.62*i,2.05+1.62*i,louvre('es_louv',ZS)) for i in range(13)])],ZJ,1.6,1.0)
        b.box(q0,L,-d,0,h,h+.02,'roof_mid','bnsew')
        b.face([(q0,0,0),(q0,-d,0),(q0,-d,h),(q0,0,h)],ZS)
        b.box(q0,L+.02,-1.3,0,h+.02,h+.95,'es_canopy','nb')
        b.box(L-6.2,L+.6,-d-2.4,-d,3.3,4.15,ZS,'n');b.box(L-6.2,L-5.7,-d-2.4,-d,0,3.3,ZS,'nt');b.box(L+.1,L+.6,-d-2.4,-d,0,3.3,ZS,'nt')
        qz(b,L-5.7,L+.1,0,3.3,-d-.05,'glass_green')
        if LV>0:
            for i in range(1,4):x=L-5.7+5.8*i/4;b.box(x-.05,x+.05,-d-.14,-d-.05,0,3.3,'es_canopy','nbt')
        b.box(L,L+3.2,-d,0,0,4.7,'es_canopy','b')
    # one-storey plant annex on the east side
    ax0,ax1=x1,x1+6.4;vol(b,ax0,ax1,y0+1.5,y0+17.5,0,5.1,ZS,dict(E=lambda L:[(1.4,3.9,[(1.0,5.4,louvre()),(12.2,14.8,louvre())]),(.1,.1+.01,[])][:1]+[],S=lambda L:[(1.4,3.9,[(.8,4.8,louvre())])]),.7,'roof_pale',jt=ZJ,skip='W')
    b.box(ax1,ax1+.9,y0+1.3,y0+17.7,4.3,5.5,ZS,'')
    with edge(b,(ax1,y0+1.5),(ax1,y0+17.5)):b.box(8.9,9.9,-.03,0,0,2.4,'es_canopy','nb')
    for i in range(4):b.box(ax0+1,ax0+2.2,y0+3+3.4*i,y0+5+3.4*i,4.41,5.9,'acbox' if i%2 else 'es_mblue','b')
    pent(b,-20,10,-8,3,ZH-1.2,3.4,ZS);pent(b,-6,8,-6,1,ZH+2.2,2.0,ZS);plant(s,-33,14,4,8,ZH-1.19,14)
def ziqiang3(s):
    b=s.b;x0,x1,y0,y1=-28.3,22.4,-14.4,12.1;L=x1-x0;a,c=4.2,L-3.6;n=14;p=(c-a)/n
    # south top row from the east: single, single, double, single, single, double ...
    U=[];x=c
    for k in(1,1,2,1,1,2,1,1,2,1,1):U.append((x-p*k+.5,x-.5,zt));x-=p*k
    U=U[::-1]
    f=lambda L:[(.35,8.2,cols(a,c,n,1.9,zb))]+[(Z0+.55+ZF*k,Z0+3.2+ZF*k,cols(a,c,n,2.05,zw)) for k in range(ZN)]+[(ZT+.5,ZT+5.2,U)]
    g=lambda L:[(.35,8.2,cols(L-c,L-a,n,1.9,zb))]+[(Z0+.55+ZF*k,Z0+3.2+ZF*k,cols(L-c,L-a,n,2.05,zw)) for k in range(ZN)]+[(ZT+.5,ZT+5.2,[(L-o[1],L-o[0],zt) for o in U])]
    e=lambda L:[(.35,8.2,cols(4.2,18.4,6,1.5,zb))]+[(Z0+.55+ZF*k,Z0+3.2+ZF*k,cols(4.2,18.4,6,1.5,zw)) for k in range(ZN)]+[(ZT+.5,ZT+5.2,cols(4.2,18.4,6,1.5,zt))]
    vol(b,x0,x1,y0,y1,0,ZH-.9,ZS,dict(S=f,N=g,E=e),.34,'roof_pale',jt=ZJ);zband(b,x0,x1,y0,y1)
    W=[(o[0],o[1]) for o in U if o[1]-o[0]>4]
    with edge(b,(x0,y0),(x1,y0)):crown(b,L,W,ZT+.05,ZH-.9,.9,.5)
    with edge(b,(x1,y1),(x0,y1)):crown(b,L,[(L-q,L-o) for o,q in W],ZT+.05,ZH-.9,.9,.5)
    pent(b,-16,10,-6,6,ZH-2.1,3.6,ZS);pent(b,-10,6,-5,2,ZH+1.5,2,ZS);plant(s,-25,19,-12.5,-8,ZH-1.22,16)
def ziqiang5(s):
    b=s.b;z=23.6;yS,yN=-27.4,21.4
    def low(L): # three storeys of windows with a louvred bay every fourth, louvre strip, blank base
        n=16;C=lambda fn,lf:[(o[0],o[1],lf if i%4==3 else fn) for i,o in enumerate(cols(3.4,L-1.2,n,2.0,fn))];lv_=louvre('es_louv','es_sill',.3)
        return [(6.3,8.1,cols(3.4,L-1.2,n,2.0,lv_))]+[(8.9+3.95*k,11.7+3.95*k,C(zw,lv_)) for k in range(3)]
    vol(b,17.6,31.7,yS,yN,0,z,ZS,dict(E=low),1.0,'roof_mid',jt=ZJ);b.box(31.7,34.6,2,14,0,5.2,ZS,'wb')
    def slot(b,x0,x1,z0,z1): # storey-high strips of glass with dark aprons between flat piers
        if LV<0:qz(b,x0,x1,z0,z1,0,'es_glass');return
        d=.75;rev(b,x0,x1,z0,z1,d,ZS);pan(b,x0,x1,z0,z1,d,'es_canopy',(.72,),(.22,.27,.49,.54,.76,.81),'es_glass',.08,.04)
        for z in(.22,.49,.76):b.box(x0+.03,x1-.03,d-.09,d,z0+(z1-z0)*z,z0+(z1-z0)*(z+.05),'es_canopy','n')
    def west(L): # eleven tall windows across the whole front, plain band above (自強科技樓.jpg)
        C=cols(1.6,L-1.6,13,1.95,slot);m=len(C)//2;x0,x1=C[m-1][0],C[m+1][1]
        return [(.35,4.3,[(o[0],o[1],zb) for o in C[:m-1]+C[m+2:]][:0]+[(x0,x1,zdoor)]),(4.9,18.2,C[m-1:m+2])] if 0 else [(.6,18.2,C)]
    vol(b,-25.6,-13.9,-23.2,20.7,0,z-1.2,ZS,dict(W=west),1.0,'roof_mid',jt=ZJ);zs=17.6
    with edge(b,(-25.6,20.7),(-25.6,-23.2)):
        if LV>=0:zcanopy(b,43.9/2,8.4,4.3,3.4);b.box(43.9/2-4.4,43.9/2+4.4,.02,.70,.3,4.2,'es_canopy','nb')
    vol(b,-13.9,17.6,-17.7,13.0,0,zs,ZS,dict(S=lambda L:[(1.0,5.0,cols(1,L-1,9,2.2,zb))]+[(6.6+3.7*k,9.3+3.7*k,cols(1,L-1,9,2.05,zw)) for k in range(3)],N=lambda L:[(1.0,5.0,cols(1,L-1,9,2.2,zb))]+[(6.6+3.7*k,9.3+3.7*k,cols(1,L-1,9,2.05,zw)) for k in range(3)]),.8,'roof_mid',jt=ZJ,skip='EW')
    # atrium roof
    X0,X1,Y0,Y1=-12,15.5,-7.4,3.4;b.box(X0,X1,Y0,Y1,zs-.8,zs+.5,'es_sill','bt');zc=zs+1.5;ym=(Y0+Y1)/2
    b.face([(X0,Y0,zs+.5),(X1,Y0,zs+.5),(X1,ym,zc),(X0,ym,zc)],'skylight');b.face([(X1,Y1,zs+.5),(X0,Y1,zs+.5),(X0,ym,zc),(X1,ym,zc)],'skylight')
    for x,f in((X0,0),(X1,1)):q=[(x,Y1,zs+.5),(x,Y0,zs+.5),(x,ym,zc)];b.face(q[::-1] if f else q,'es_glass')
    if LV>0:
        for i in range(12):
            x=X0+(X1-X0)*i/11
            for q in((Y0,zs+.5),(Y1,zs+.5)):b.tube((x,q[0],q[1]),(x,ym,zc),.05,'alu_white',4)
    plant(s,19,30,-22,18,z-.99,26);plant(s,-24,-16,-20,18,z-2.19,8)
def garden(s):
    """two stone pavilions with grilles joined by a flat stone link; a sunken court rail of steel and glass"""
    b=s.b;h=4.3;g=louvre('es_louv',ZS,.2)
    for y0,y1 in((10.6,21.6),(-23.4,-12.9)):
        vol(b,-8.5,5.8,y0,y1,0,h,ZS,dict(W=lambda L:[(.7,3.4,[(1.2,4.6,g),(L-4.6,L-1.2,g)])],S=lambda L:[(.7,3.4,[(1.4,6.0,g),(8.4,12.6,g)])],N=lambda L:[(.7,3.4,[(1.4,6.0,g),(8.4,12.6,g)])],E=lambda L:[(0,2.6,[(3.5,5.5,zdoor)])]),.5,'roof_pale',jt=ZJ);plant(s,-6,3,y0+2,y1-2,h-.49,5,'steel')
    vol(b,-1.8,12.2,-12.9,10.6,0,3.7,ZS,dict(W=lambda L:[(.3,2.9,cols(1,L-1,6,2.6,zdoor))],E=lambda L:[(.3,2.9,cols(1,L-1,6,2.6,zdoor))]),.4,'roof_pale',jt=ZJ)
    n=28;P=[(-9.5+8.2*math.cos(i*2*math.pi/n),0+2.9*math.sin(i*2*math.pi/n)) for i in range(n)];b.sweep(P,[(0,0),(0,.55),(-.12,.55),(-.12,0)],'es_sill',True);b.sweep(P,[(-.05,.55),(-.05,1.35),(-.07,1.35),(-.07,.55)],'es_fin',True);b.fill([(*p,.05) for p in P],'es_glass')
# ------------------------------------------------------------------ 刘卿楼, 英士楼, 伟清楼
TS='es_tan';TJ='es_tanj'
def hwin(rng):
    """4 lights with transom and perforated apron, one light a projecting blue glass box"""
    def f(b,x0,x1,z0,z1):
        if LV<0:qz(b,x0,x1,z0,z1,0,'es_glass');return
        d=.55;w=x1-x0;rev(b,x0,x1,z0,z1,d,TS);k=rng.choice((0,1,2,2,3,3));V_=(.25,.5,.75)
        pan(b,x0,x1,z0,z1,d,'es_canopy',V_,(.22,.80),'es_glass',.06,.028,{(None,0):'es_perf',(rng.randrange(4),1):'es_glassl'})
        a=x0+w*.25*k+.03;c=a+w*.25-.06;e=.04
        b.box(a,c,e,d-.08,z0+.02,z1-.02,'es_blue','nb')
        if LV>0:
            b.box(a-.02,c+.02,e-.02,d-.08,z0+(z1-z0)*.22-.03,z0+(z1-z0)*.22+.03,'es_canopy','n')
            for x in(a,c):b.box(x-.025,x+.025,e-.025,e+.02,z0,z1,'es_canopy','nbt')
        if LV>1:b.box(a-.1,c+.1,-.06,d-.1,z0-.1,z0+.03,TS,'n')
    return f
def loggia(b,x0,x1,z0,z1):
    """open balcony: stone back wall with a dark door-window, thin rail, upright strips of patterned glass"""
    if LV<0:qz(b,x0,x1,z0,z1,0,'es_soffit');return
    d=1.7;w=x1-x0;rev(b,x0,x1,z0,z1,d,TS,'conc');n=max(1,round(w/4.2))
    qz(b,x0,x1,z0,z1,d,TS)
    for i in range(n):
        a=x0+w*(i+.5)/n;b.box(a-1.1,a+.9,d-.06,d,z0+.05,z1-.35,'es_glass','nb')
        if LV>0:
            for x in(a-1.1,a-.1,a+.86):b.box(x,x+.05,d-.1,d-.06,z0+.05,z1-.35,'es_canopy','nb')
        x=a+(.75 if i%2 else -.6);b.box(x-.38,x+.38,.12,.17,z0,z1,'es_fin','bt')
    if LV>0:
        for i in range(5):b.box(x0,x1,.28,.31,z0+.3+i*.19,z0+.32+i*.19,'steel','n')
        m=max(2,int(w/1.3))
        for i in range(m+1):x=x0+w*i/m;b.box(min(x,x1-.04),min(x,x1-.04)+.04,.27,.33,z0,z0+1.12,'es_canopy','nb')
def hslot(b,x0,x1,z0,z1): # small square stair window
    if LV<0:return qz(b,x0,x1,z0,z1,0,'es_glass')
    rev(b,x0,x1,z0,z1,.15,TS);pan(b,x0,x1,z0,z1,.15,'es_canopy',(),(),'es_glass',.05)
def hribbon(b,x0,x1,z0,z1):
    if LV<0:return qz(b,x0,x1,z0,z1,0,'es_glass')
    n=max(2,round((x1-x0)/.95));rev(b,x0,x1,z0,z1,.12,'es_canopy');pan(b,x0,x1,z0,z1,.12,'es_canopy',[i/n for i in range(1,n)],(.25,.5,.75),'es_glass',.06,.03,{(1,2):'es_glassl',(n-2,1):'es_glassl'})
HS=3.9
def hgfloor(b,x0,x1,z0,z1):
    if LV<0:return qz(b,x0,x1,z0,z1,0,'es_glass')
    d=.9;rev(b,x0,x1,z0,z1,d,TS);pan(b,x0,x1,z0,z1,d,'es_canopy',(.25,.5,.75),(.2,.62,.8),'es_glass',.08,.035,{(None,0):'es_perf'})
def hrow(s,L,n,nf=10,ent=None,log=(),top=True,lob=()):
    """square stone grid. ent=first bay of the three-bay entrance; log={(floor,bay,span)}"""
    p=L/n;W=hwin(s.rng);r=[]
    for k in range(nf):
        za,zb_=(.35,4.0) if k==0 else (HS*k+.95,HS*k+4.05);ops=[];i=0
        if ent is not None and k==1:za=HS*k+.95
        while i<n:
            sp=next((q[2] for q in log if q[0]==k and q[1]==i),0)
            if ent is not None and k<2 and ent<=i<ent+3:i+=1;continue
            fn=loggia if sp else W;sp=sp or 1
            if k==0:fn=loggia if (0,i) in lob else hgfloor
            e=.98 if k==0 else .62;ops.append((p*i+(e if i==0 else .48),p*(i+sp)-(e if i+sp>=n else .48),fn));i+=sp
        r.append((za,zb_,ops))
    if ent is None:return r
    # the entrance spans two storeys: split wall drawing into three x ranges
    return r
def hfront(b,s,L,n,H,nf=10,ent=None,log=(),lob=(),label=None):
    """front with a double-height entrance recess of 1+2 bays starting at bay `ent`"""
    if ent is None:facade(b,L,0,H,TS,hrow(s,L,n,nf,None,log,lob=lob),TJ,1.25,.975);return
    p=L/n;a,c=p*ent,p*(ent+3);rows=hrow(s,L,n,nf,ent,log,lob=lob);zt_=HS*2-.05
    for x0,x1 in((0,a),(c,L)):
        if x1-x0<.1:continue
        with b.at(x0):facade(b,x1-x0,0,zt_,TS,[(r[0],r[1],[(o[0]-x0,o[1]-x0,o[2]) for o in r[2] if x0<=o[0]<x1]) for r in rows[:1]]+[(rows[1][0],zt_-.4,[(o[0]-x0,o[1]-x0,o[2]) for o in rows[1][2] if x0<=o[0]<x1])],TJ,1.25,.975)
    facade_up=[r for r in rows[2:]]
    b.push(Matrix.Translation((0,0,0)));facade(b,L,zt_,H,TS,facade_up,TJ,1.25,.975);b.pop()
    # recess: side piers, one free pier, two glazed bays set back 2.4 m
    d=2.4;zs=zt_-.9;px=a+p
    b.box(a,a+.48,0,d,0,zt_,TS,'nbtw');b.box(c-.48,c,0,d,0,zt_,TS,'nbte');b.box(px-.48,px+.48,0,.9,0,zt_,TS,'bt');qz(b,a+.48,px-.48,zs,zt_,0,TS);qz(b,px+.48,c-.48,zs,zt_,0,TS)
    b.face([(a+.48,0,zs),(a+.48,d,zs),(c-.48,d,zs),(c-.48,0,zs)],'es_soffit')
    b.box(a+.48,c-.48,0,d,0,.36,'granite','nb');zd=.36
    qz(b,a+.48,c-.48,zd,zs,d,'es_glass')
    if LV>=0:
        m=round((c-a)/1.05);t=.045
        for i in range(m+1):x=a+.48+(c-a-.96)*i/m;b.box(x-t,x+t,d-.1,d,zd,zs,'es_canopy','nbt')
        for z in(zd+.9,3.0,3.9,4.6,5.5,6.3):b.box(a+.48,c-.48,d-.08,d,z-t,z+t,'es_canopy','nwe')
        x=px+1.6;b.box(x-.9,x+.9,d-.55,d,zd,3.0,'es_canopy','nb');qz(b,x-.8,x+.8,zd+.05,2.9,d-.56,'es_glass')
        for e in(-.12,.08):b.box(x+e,x+e+.04,d-.65,d-.56,1.2,2.3,'steel','n')
    # glass canopy on steel beams, two hanging rods
    zc=4.15;b.box(a-.2,c+.2,-2.6,.4,zc,zc+.05,'es_fin','')
    if LV>=0:
        for i in range(6):x=a+.3+(c-a-.6)*i/5;b.box(x-.07,x+.07,-2.75,.3,zc+.12,zc+.42,'es_canopy','')
        b.tube((a,-2.2,zc+.5),(c,-2.2,zc+.5),.09,'steel',8)
        for x in(a+(c-a)*.27,a+(c-a)*.83):b.tube((x,-2.2,zc+.5),(x,-.1,zt_+.5),.10,'steel',8);b.box(x-.3,x+.3,-.14,0,zt_+.25,zt_+.85,'es_canopy','n')
    for i in range(2):b.box(a-.4-i*.35,c+.8+i*.35,-1.1-i*.36,0,0,.36-.18*i,'granite','nb')
    if LV>1: # brass-lettered board on the free pier
        b.box(px-.25,px+.25,-.05,0,1.75,3.25,'ink','n')
        if label:vtext(b,label,px,-.05,3.14,.23,'gold',KT,.27)
def hside(L,wide,nf,right=True,n0=0):
    """blind end wall: column of ribbon windows on one side, small square windows staggered beside it"""
    r=[]
    for k in range(n0,nf):
        z=HS*k;a,c=(1.1,1.1+wide) if right else (L-1.1-wide,L-1.1);x=(c+2.6 if k%2 else c+5.2) if right else (a-2.6 if k%2 else a-5.2)
        r.append((z+.85,z+3.65,[(a,c,hribbon)])) 
    return r
def hsmall(b,L,wide,nf,right): # small windows sit on the blind part as framed panes
    if LV<0:return
    for k in range(1,nf):
        z=HS*k+1.7;x=(1.1+wide+(2.4 if k%2 else 4.6)) if right else (L-1.1-wide-(2.4 if k%2 else 4.6))
        b.box(x-.36,x+.36,-.03,0,z,z+.72,'es_canopy','n');qz(b,x-.30,x+.30,z+.06,z+.66,-.035,'es_glass')
def hvol(s,x0,x1,y0,y1,nf,front,n,side='W',wide=6.4,ns=None,**k):
    """one 化工 tower: S/N square grids, one end ribbon + blind, the other end windows"""
    b=s.b;H=HS*nf+1.0;L=x1-x0;D_=y1-y0;ns=ns or round(D_/4.2)
    with edge(b,(x0,y0),(x1,y0)):hfront(b,s,L,n,H,nf,**front)
    with edge(b,(x1,y1),(x0,y1)):facade(b,L,0,H,TS,hrow(s,L,n,nf,None,[(nf-1,i,1) for i in range(1,n-1,3)]),TJ,1.25,.975)
    for q,p in(('W',((x0,y1),(x0,y0))),('E',((x1,y0),(x1,y1)))):
        with edge(b,*p):
            if q==side:facade(b,D_,0,H,TS,hside(D_,wide,nf,True),TJ,1.25,.975);hsmall(b,D_,wide,nf,True)
            else:facade(b,D_,0,H,TS,hrow(s,D_,ns,nf),TJ,1.25,.975)
    b.sweep(R(x0,x1,y0,y1),[(0,H),(-.4,H),(-.4,H-.81)],TS,True);b.face([(x0+.3,y0+.3,H-.8),(x1-.3,y0+.3,H-.8),(x1-.3,y1-.3,H-.8),(x0+.3,y1-.3,H-.8)],'roof_mid')
    return H-.8
def hlow(s,x0,x1,y0,y1,nf,n,skip=''):
    b=s.b;H=HS*nf+.9
    vol(b,x0,x1,y0,y1,0,H,TS,{k:(lambda L:hrow(s,L,max(1,round(L/4.2)),nf)) for k in'SENW' if k not in skip},.7,'roof_mid',jt=TJ,jp=1.25,jh=.975,skip=skip);return H-.69
def liuqing(s):
    b=s.b;x0,x1,y0,y1=-35.0,21.5,-13.3,9.5
    # south face steps back 4.5 m east of the entrance part
    xs=2.5;n1,n2=9,5;H=HS*10+1.0
    def fr(x,L):
        text(b,'刘卿楼',x,-.0,HS*2+.32,1.0,'es_letter',LB,.12,1.35)
    with edge(b,(x0,y0),(xs,y0)):
        L=xs-x0;hfront(b,s,L,n1,H,10,ent=6,log=((3,6,2),(9,0,1),(9,1,1),(9,2,1),(9,4,1),(9,5,1),(9,7,1),(5,1,2)),label='工程物理系');fr(L/n1*7.55,L)
    with edge(b,(xs,y0),(xs,y0+4.2)):facade(b,4.2,0,H,TS,(),TJ,1.25,.975)
    with edge(b,(xs,y0+4.2),(x1,y0+4.2)):facade(b,x1-xs,0,H,TS,hrow(s,x1-xs,n2,10,None,((9,1,1),(9,3,1),(6,2,2))),TJ,1.25,.975)
    with edge(b,(x1,y1),(x0,y1)):facade(b,x1-x0,0,H,TS,hrow(s,x1-x0,14,10,None,[(9,i,1) for i in range(0,14,2)]+[(4,3,2),(6,8,2)]),TJ,1.25,.975)
    D_=y1-y0
    with edge(b,(x0,y1),(x0,y0)):facade(b,D_,0,H,TS,hside(D_,6.4,10),TJ,1.25,.975);hsmall(b,D_,6.4,10,True)
    with edge(b,(x1,y0+4.2),(x1,y1)):facade(b,D_-4.2,0,H,TS,hside(D_-4.2,5.2,10),TJ,1.25,.975)
    q=[(x0,y0),(xs,y0),(xs,y0+4.2),(x1,y0+4.2),(x1,y1),(x0,y1)];b.sweep(q,[(0,H),(-.4,H),(-.4,H-.81)],TS,True);z=H-.8;b.fill([(x,y,z) for x,y in q],'roof_mid')
    # sunken plant yard on the north half (sat): three framed boxes
    for a,c in((-26,-18),(-10,4),(5,13)):vol(b,a,c,-.5,8.5,z,z+2.6,TS,{},2.2,'roof_dark')
    plant(s,-9,3,1,7,z+.4,6)
    for x,y in((15,1),(18,-.5)):b.lathe([(0,z+.9),(.9,z+1.3),(1.35,z+2.0)],'white',12,x,y);b.lathe([(1.35,z+2.0),(.88,z+1.34),(0,z+.95)],'white',12,x,y);b.cyl(.12,z,z+1.0,'steel',x,y,6)
    # low east wing, four storeys
    h=hlow(s,x1,50.5,-11.8,8.6,4,7,'W')
    with edge(b,(x1,y0+4.2),(x1,-11.8)):qz(b,0,y0+4.2+11.8,0,h,0,TS)
    plant(s,34,46,-9,6,h+.01,18)
def yingshi(s):
    b=s.b;x0,x1,y0,y1=-14.8,21.6,-13.8,9.3;L=x1-x0;n=9;p=L/n
    z=hvol(s,x0,x1,y0,y1,10,dict(ent=1,log=((9,0,1),(9,1,1),(9,2,1),(9,3,1),(9,4,1),(9,5,1),(9,6,1),(6,0,2),(3,4,2)),label='化学工程系'),n)
    with edge(b,(x0,y0),(x1,y0)):
        text(b,'英士楼',p*.5-.1,0,HS+.12,1.0,'gold',XK,.14,1.15)
        if LV>0:b.box(p-.62,p-.38,-.04,0,HS+.02,HS+.26,'es_redtxt','n')
    for q in((-9,3,-3.5,7.5),(4,12,1,8)):vol(b,*q,z,z+2.4,TS,{},2.0,'roof_dark')
    pent(b,13,20,-2,7.5,z,3.0,TS);plant(s,-12,16,-11,-5,z+.01,26);plant(s,-7,2,-2,6,z+.45,8)
def weiqing(s):
    b=s.b;x0,x1,y0,y1=-13.4,20.0,-15.8,10.5;L=x1-x0;n=8;p=L/n
    z=hvol(s,x0,x1,y0,y1,10,dict(ent=2,log=((3,5,2),(4,1,1),(5,0,2),(7,3,2),(9,2,1),(9,5,1),(9,6,1)),lob=((0,5),(0,6))),n)
    with edge(b,(x0,y0),(x1,y0)):
        text(b,'伟清楼',p*3.55,0,HS*2+.32,1.0,'es_letter',LB,.12,1.35)
        a=p*5+.6;b.box(a,a+9,-1.7,-.3,0,.02,'granite','bn');b.face([(a,-1.7,.36),(a+9,-1.7,.03),(a+9,-.3,.03),(a,-.3,.36)],'granite');b.face([(a,-1.7,0),(a+9,-1.7,0),(a+9,-1.7,.03),(a,-1.7,.36)],'granite') # ramp
        if LV>0:
            for y in(-1.7,-.4):
                for h in(.55,.95):b.tube((a,y,.36+h),(a+9,y,.03+h),.03,'steel',6)
                for i in range(8):x=a+9*i/7;q=.36-.33*i/7;b.box(x-.025,x+.025,y-.025,y+.025,q,q+.95,'steel','bt')
    vol(b,-11,18,2,9.6,z,z+2.4,TS,{},2.0,'roof_dark')
    for x,y in((-3,5.4),(2,7),(7,6),(12,7.4)):b.lathe([(1.35,z),(1.35,z+2.9),(0,z+3.4)],'white',14,x,y)
    plant(s,-10,17,-12,-1,z+.01,10)
def lowhall(s): # two-storey hall west of the bamboo path: blank stone wall, narrow windows, open columns at the north end
    b=s.b;H=8.6;nar=dark('es_glass',.35,TS,'es_canopy',(),(.5,))
    def east(L):return [(5.2,8.0-.4,[(x,x+.75,nar) for x in(2,3.6,7,9.4,13,15.6,17.2,20.4)])]
    vol(b,-13,12.5,-11.5,-4,0,H,TS,dict(E=lambda L:[(5.2,7.6,[(1.5,2.2,nar),(4.2,4.9,nar)])],S=lambda L:[(.4,3.6,cols(1,L-1,6,2.6,hgfloor)),(5.2,7.6,cols(1,L-1,6,2.6,hribbon))]),.7,'roof_pale',jt=TJ,skip='N')
    vol(b,-13,7.2,-4,10.4,4.2,H,TS,dict(E=lambda L:[(5.2,7.6,[(x,x+.75,nar) for x in(1.6,5,6.5,10,11.4)])],W=lambda L:[(5.2,7.6,cols(1,L-1,3,2.4,hribbon))]),.7,'roof_pale',jt=TJ,skip='S')
    vol(b,-13,4.6,-4,10.4,0,4.2,TS,dict(E=lambda L:[(.2,3.9,cols(.4,L-.4,3,3.8,hgfloor))]),0,'es_soffit',skip='S')
    with edge(b,(12.5,-4),(7.2,-4)):qz(b,0,5.3,0,H,0,TS)
    with edge(b,(7.2,-4),(4.6,-4)):qz(b,0,2.6,0,4.2,0,TS)
    b.face([(4.6,-4,4.2),(4.6,10.4,4.2),(7.2,10.4,4.2),(7.2,-4,4.2)],'es_soffit')
    for y in(-3.4,1.2,5.8,9.9):b.box(6.4,7.2,y-.4,y+.4,0,4.2,TS,'bt')
    b.box(-12.6,-11,-11,10,H-.7,H-.1,'roof_dark','b')
    for i in range(7):b.box(-12.8,-11.2,-9.6+2.8*i,-8+2.8*i,H-.1,H+.8,'acbox','b')
def pergola(): # stone portal frame round the court, three storeys high (photo 化工電大樓), coffers cut in the slab
    b=B('es_huagong_frame');z0,z1=11.6,13.0;q=0.0417
    def slab(x0,x1,y0,y1,n,ax):
        H=[]
        for i in range(n):
            if ax=='x':p=(x1-x0)/n;H.append((x0+p*i+p*.28,x0+p*i+p*.72,y0+1.5,y1-1.5))
            else:p=(y1-y0)/n;H.append((x0+1.5,x1-1.5,y0+p*i+p*.28,y0+p*i+p*.72))
        if LV<0:H=[]
        o=R(x0,x1,y0,y1);h=[R(*k) for k in H]
        b.fill([(*p,z1) for p in o],'roof_mid',[[(*p,z1) for p in k] for k in h]);b.fill([(*p,z0) for p in o][::-1],'es_soffit',[[(*p,z0) for p in k] for k in h])
        for k in h:
            for i in range(4):a,c=k[i],k[(i+1)%4];b.face([(*c,z0),(*a,z0),(*a,z1),(*c,z1)],'es_soffit')
        for i in range(4):
            a,c=o[i],o[(i+1)%4];b.face([(*a,z0),(*c,z0),(*c,z1),(*a,z1)],TS)
            if LV>1:
                with edge(b,a,c):
                    L=math.dist(a,c)
                    for t in range(1,int(L/1.6)):qz(b,1.6*t-.01,1.6*t+.01,z0,z1,-.004,TJ)
    def post(x,y,w=.5):
        b.box(x-w,x+w,y-w,y+w,0,z0,TS,'bt')
        if LV>1:
            for z in range(1,8):b.box(x-w-.004,x+w+.004,y-w-.004,y+w+.004,1.45*z,1.45*z+.02,TJ,'bt')
    # frame corner = south-west corner of the court
    with b.at(942.2,-112.2,0,2.2):
        W,D_,w=52.5,29,6.6;slab(0,W,0,w,7,'x');slab(0,w,w+.002,D_,3,'y');slab(W-w,W,w+.002,D_-2,3,'y')
        for i in range(8):
            post(.56+(W-1.12)*i/7,.56)
            if i in(1,3,5):post(.56+(W-1.12)*i/7,w-.56)
        for i in range(1,4):
            for x in(.56,W-.56)+((w-.56,W-w+.56) if i==3 else ()):post(x,w+(D_-w-3)*i/3)
    # small two-storey portal at the mouth of the path to 刘卿楼
    with b.at(963.2,-83.2,0,2.2):
        for x in(0,9.4):b.box(x,x+1,0,1,0,7,TS,'bt')
        b.box(-.2,10.6,-.1,1.1,7,8.1,TS,'')
    return b.build()
# ------------------------------------------------------------------ 罗姆楼 (电子工程馆)
RS='es_rohm'
def rwin(tall=False):
    """structural bay: two windows with a brick post between, steel sunshade above"""
    def f(b,x0,x1,z0,z1):
        if LV<0:qz(b,x0,x1,z0,z1,0,'es_glass');return
        d=.55;rev(b,x0,x1,z0,z1,d,RS);m=(x0+x1)/2;p=.32;b.box(m-p,m+p,.12,d,z0,z1,RS,'nbt')
        for a,c in((x0,m-p),(m+p,x1)):pan(b,a,c,z0,z1,d,'frame_dark',(.33,.67),(.33,.67,.84) if tall else (.30,.74),'es_glass',.07,.032,{(1,1):'es_glassl'} if not tall else {(0,1):'es_glassl',(1,2):'es_glassl'})
        if LV>0: # louvred shade: frame and blades
            z=z1-.35
            for a,c in((x0+.1,m-p-.1),(m+p+.1,x1-.1)):
                n=5 if LV>1 else 2
                for i in range(n):y=-.5+.8*i/n;b.box(a,c,y,y+(.035 if LV>1 else .1),z,z+.03,'frame_dark','')
                for x in(a,c-.05):b.box(x,x+.05,-.52,d,z-.05,z,'frame_dark','')
    return f
RF=4.05
def rrows(L,a=1.9,c=None,n=None,ground=True):
    c=c or L-1.6;n=n or max(1,round((c-a)/7.4));p=(c-a)/n;r=[]
    for k in range(10):
        z=RF*k+.35;w=[(a+p*i+.55,a+p*(i+1)-.55,rwin(k==9)) for i in range(n)]
        r.append((z+.25,z+3.3,w) if k==0 else (z+.62,z+3.25,w) if k<9 else (z+.35,z+3.7,w))
    return r
def rohm(s):
    b=s.b;H=42.3;cx,cy,Rd=-2.5,-6.0,16.5;W0,W1,yS,yN=-47.5,-2.0,-24.8,-5.8;X0,X1,Y0,Y1=-2.2,16.6,-7.5,45.6
    def wing(q,rows,skip):
        vol(b,*q,0,H,RS,rows,1.0,'roof_mid',cop='frame_dark',jt='es_rohmj',jp=99,jh=1.35,skip=skip,cope=.55)
    end=lambda L:[(RF*k+1.3,RF*k+3.5,[(L/2-1,L/2+1,dark('es_glass',.4,RS,'frame_dark',(.5,),(.3,)))]) for k in range(1,10)]
    wing((W0,W1,yS,yN),dict(S=rrows,N=rrows,W=end),'');wing((X0,X1,Y0,Y1),dict(E=rrows,W=rrows,N=end),'')
    # corner drum: blue curtain wall from the first floor up, open ground floor with round columns
    seg=lambda a0,a1:max(4,round((a1-a0)/(4.75 if LV>0 else 9.5 if LV==0 else 16)));z0=5.3;zt_=45.6
    def ring(a0,a1,r,za,zb_,m,n,sm=True,inv=False,r1=None):
        r1=r1 or r
        for i in range(n):
            t0,t1=(math.radians(a0+(a1-a0)*(i+k)/n) for k in(0,1));q=[(cx+r*math.cos(t0),cy+r*math.sin(t0),za),(cx+r*math.cos(t1),cy+r*math.sin(t1),za),(cx+r1*math.cos(t1),cy+r1*math.sin(t1),zb_),(cx+r1*math.cos(t0),cy+r1*math.sin(t0),zb_)];b.face(q[::-1] if inv else q,m,None,sm)
    A0,A1=-95,6;n=seg(A0,A1)
    ring(A0,A1,Rd,z0,z0+.45,'es_blued',n)
    for k in range(9): # storeys 2-10: spandrel, vision glass, pale slab edge seen through the glass
        z=z0+.45+RF*k;top=k==8
        ring(A0,A1,Rd,z,z+.8,'es_blue',n);ring(A0,A1,Rd,z+.8,z+3.55,'es_sky' if k<2 or top else 'es_sky2',n) if LV>=0 else ring(A0,A1,Rd,z+.8,z+3.55,'es_sky2',n);ring(A0,A1,Rd,z+3.55,z+RF,'es_bluel' if 2<=k<8 else 'es_blued',n)
    zr=z0+.45+RF*9;ring(A0,A1,Rd,zr,zr+.35,'frame_dark',n);ring(A0,A1,Rd,zr+.35,zt_,'es_sky',n);ring(A0,A1,Rd-.06,zr-.6,zt_,'es_sky',n,True,True);ring(A0,A1,Rd-.06,zt_,zt_,'frame_dark',n,False,True,Rd)
    P=lambda t,r:(cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t)))
    if LV>0:
        for i in range(n+1):
            t=A0+(A1-A0)*i/n
            with b.at(*P(t,Rd),0,t+90):b.box(-.03,.03,-.09,.0,z0,zt_,'frame_dark','nbt')
        for z in [z0,zt_]+[z0+.45+RF*k+e for k in range(9) for e in((.0,.8,2.0,3.55) if LV>1 else (.8,3.55))]:ring(A0,A1,Rd+.07,z-.03,z+.03,'frame_dark',n)
        if LV>1:
            for k in range(2,8):z=z0+.45+RF*k;[ring(A0,A1,Rd+.012,z+.8+e,z+.84+e,'es_bluel',n) for e in(.25,.5,.95)] # rails behind the glass
            for k in range(2,8):
                z=z0+.45+RF*k
                for t in range(-86,4,27):
                    with b.at(*P(t,Rd),0,t+90):qz(b,-.3,.3,z+.8,z+3.55,-.012,'es_bluel') # white columns inside
    # soffit, recessed ground floor, columns
    m_=seg(A0,A1);ri=12.4
    for i in range(m_):
        t0,t1=(A0+(A1-A0)*(i+k)/m_ for k in(0,1));b.face([(*P(t0,ri),z0),(*P(t1,ri),z0),(*P(t1,Rd),z0),(*P(t0,Rd),z0)],'es_canopy')
    ring(A0-6,A1+6,ri,.75,z0,'es_glass',m_)
    if LV>=0:
        for i in range(m_+1):
            t=A0+(A1-A0)*i/m_
            with b.at(*P(t,ri),0,t+90):b.box(-.04,.04,-.1,0,.75,z0,'es_canopy','nbt')
        for z in(3.3,4.2):ring(A0,A1,ri+.08,z-.04,z+.04,'es_canopy',m_)
        for t in(-86,-59,-32,-5):b.cyl(.5,.75,z0,'render_grey',*P(t,15.4),16,False)
        for t in(-53,-45,-37):
            with b.at(*P(t,ri),0,t+90):b.box(-.95,.95,-.5,0,.75,3.2,'es_canopy','nb');qz(b,-.85,.85,.8,3.1,-.51,'es_glass')
    # back of the drum to the court: brick wall with ribbon windows
    B0,B1=A1,A0+360;nb=max(8,seg(B0,B1)//2)
    for i in range(nb):
        t0,t1=(B0+(B1-B0)*(i+k)/nb for k in(0,1));p,q=P(t0,Rd-1),P(t1,Rd-1);L=math.dist(p,q)
        with edge(b,p,q):facade(b,L,0,H,RS,[(RF*k+1.3,RF*k+3.4,[(.25,L-.25,dark('es_glass',.3,RS,'frame_dark',(.5,),(.3,)))]) for k in range(10)] if 90<(t0+t1)/2<200 else (),'es_rohmj',99,1.35)
    zz=42.42;b.fill([(*P(t,Rd-.05 if t<=A1 or t>=A0+360 else Rd-1.28),zz) for t in sorted(set([0,A1,A1+.01,A0+360-.01,A0+360]+list(range(12,360,12))))],'roof_mid');ring(B0,B1,Rd-1,H,H+1.1,RS,nb);ring(B0,B1,Rd-1.3,zz,H+1.1,RS,nb,True,True);ring(B0,B1,Rd-1.3,H+1.1,H+1.1,RS,nb,False,True,Rd-1)
    # glass dome on a low ring
    dn=32 if LV>=0 else 12;b.lathe([(9.2,zz),(9.2,zz+.8),(8.6,zz+.8)],'es_sill',dn,cx,cy);b.lathe([(8.6,zz+.8),(7.4,zz+1.9),(5.4,zz+2.8),(2.8,zz+3.35),(0,zz+3.5)],'es_dome',dn,cx,cy)
    if LV>0:
        DP=[(8.6,.8),(7.4,1.9),(5.4,2.8),(2.8,3.35),(0,3.5)]
        for i in range(-7,8): # parallel ribs, NW-SE, as in the satellite picture
            u=i*1.12;h=math.sqrt(max(0,8.5**2-u*u));L_=[]
            for j in range(17):
                v=-h+2*h*j/16;r=math.hypot(u,v);z=zz-.02+next(p[1]+(q[1]-p[1])*(p[0]-r)/(p[0]-q[0]) for p,q in zip(DP,DP[1:]) if r>=q[0]);c,q=math.cos(math.radians(-45)),math.sin(math.radians(-45));L_.append((cx+u*c-v*q,cy+u*q+v*c,z+.05))
            for a,c in zip(L_,L_[1:]):b.tube(a,c,.045,'alu_white',4)
    # roof lights and plant on the wings (sat)
    zz2=H-.99
    if LV>=0:
        for i in range(5):b.box(-27,-20,-21.5+2.6*i,-20+2.6*i,zz2,zz2+1.6,'es_mpale','b')
        for i in range(6):b.box(.6+2.4*i,2+2.4*i,26,33.5,zz2,zz2+1.6,'es_mpale','b')
        b.box(.5,13.5,34.5,42.5,zz2,zz2+1.0,'es_blued','b');b.box(0,9,13,24,zz2,zz2+3.2,RS,'b');b.box(-18.5,-13,-23,-13,zz2,zz2+3.2,'render_grey','b');b.box(-45,-42,-20,-8,zz2,zz2+2.6,RS,'b')
        for i in range(14):(b.box(-41+i*1.02,-40+i*1.02,-22.3,-20.6,zz2+.6,zz2+.66,'solar',''),b.box(-40.6+i*1.02,-40.4+i*1.02,-22.0,-20.9,zz2,zz2+.6,'steel','tb'))
    # granite terrace: five steps round the drum, planter and ramp with rails on the east
    T0,T1=-93,1
    for i in range(5):
        r=22.4+.36*(4-i);z=.15*(i+1);k_=seg(T0,T1)
        ring(T0,T1,r,z-.15,z,'granite',k_)
        for j in range(k_):
            t0,t1=(T0+(T1-T0)*(j+k)/k_ for k in(0,1));r0=r-.36 if i<4 else ri-.4;b.face([(*P(t0,r0),z),(*P(t0,r),z),(*P(t1,r),z),(*P(t1,r0),z)],'granite')
        for t,f in((T0,0),(T1,1)):
            q=[(*P(t,ri),z-.15),(*P(t,r),z-.15),(*P(t,r),z),(*P(t,ri),z)];b.face(q if not f else q[::-1],'granite')
    if LV>=0:
        with b.at(*P(2.5,22.2),0,92):
            b.box(-.4,3.2,-1.4,1.2,0,1.25,'granite','b') # planter
            b.face([(3.4,-1.6,.75),(12.4,-1.6,.02),(12.4,0,.02),(3.4,0,.75)],'granite');b.face([(3.4,-1.6,0),(12.4,-1.6,0),(12.4,-1.6,.02),(3.4,-1.6,.75)],'granite');b.face([(12.4,0,.0),(3.4,0,0),(3.4,0,.75),(12.4,0,.02)],'granite')
            for y in(-1.55,-.05):
                for h in(.5,.95):b.tube((3.4,y,.75+h),(12.4,y,.02+h),.028,'steel',6)
                for i in range(9):x=3.4+9*i/8;q=.75-.73*i/8;b.box(x-.022,x+.022,y-.022,y+.022,q,q+.95,'steel','bt')
        with edge(b,(X1,Y0),(X1,Y1)):b.box(.35,.95,-.05,0,2.2,2.6,'gold','n');b.box(1.05,1.65,-.05,0,2.2,2.6,'gold','n')
def rock():
    """the long grey stone with 电子工程馆 in red on the island before the corner entrance (photo 2016, 2025)"""
    b=B('es_rohm_stone');rg=random.Random(5);n,K=(72,10) if LV>1 else (44,7) if LV>0 else (20,3)
    # seen from the south-east: 5.6 m long, 2.6 m high, upright right end, broken top falling to the left
    rib=[rg.uniform(-1,1) for _ in range(n)];rib=[(rib[i-1]+2*rib[i]+rib[(i+1)%n])/2.6 for i in range(n)];bump=[[rg.uniform(-1,1) for _ in range(n)] for _ in range(K+1)]
    def top(u):return 2.62-.10*math.cos(u*5+1)-.16*max(0,-u-.35)**1.2*3.2-.10*max(0,u-.6)*2
    M=[(math.copysign(abs(math.cos(a))**.55,math.cos(a)),math.copysign(abs(math.sin(a))**.6,math.sin(a))) for a in(2*math.pi*k/720 for k in range(721))];A_=[0]
    for p,q in zip(M,M[1:]):A_.append(A_[-1]+math.hypot(2.8*(p[0]-q[0]),p[1]-q[1]))
    import bisect
    U=[]
    for i in range(n):
        a=A_[-1]*i/n;k=max(1,min(720,bisect.bisect_left(A_,a)));w=(a-A_[k-1])/max(1e-9,A_[k]-A_[k-1]);U.append(tuple(M[k-1][e]*(1-w)+M[k][e]*w for e in(0,1))) # even steps round the outline
    def pt(i,j):
        u,v=U[i];f=j/K;flat=max(0,-v)*max(0,min(1,(u-.3)*4));q=(1-flat*.9)*(1-.6*f**6) # the dressed face with the characters stays smooth
        sh=1-.05*f-.16*f**7;h=top(u)
        return (2.8*u*sh+.05*bump[j][i]*q,1.0*v*(1-.10*f-.30*f**7)+(.16*rib[i]+.03*bump[j][i]+.05*math.sin(6*u+3*f))*q,-.1+(h+.1)*f+.03*bump[j][i]*(j<K)*(j>0))
    G=[[pt(i,j) for i in range(n)] for j in range(K+1)]
    with b.at(1034.5,152.5,.0,38):
        for j in range(K):
            for i in range(n):b.face([G[j][i],G[j][(i+1)%n],G[j+1][(i+1)%n],G[j+1][i]],'es_rock',None,True)
        c=(0,0,2.66)
        for i in range(n):b.face([G[K][i],G[K][(i+1)%n],c],'es_rock',None,True)
        if LV>0:vtext(b,'电子工程馆',1.75,-.90,2.1,.36,'es_redtxt',XK,.37)
    return b.build()
# ------------------------------------------------------------------ 蒙民伟科技大楼
MB='es_brick';MJ='es_brickj';MW='es_white';MF=4.05
def bwin(rng):
    def f(b,x0,x1,z0,z1):
        if LV<0:return qz(b,x0,x1,z0,z1,0,'es_glass')
        rev(b,x0,x1,z0,z1,.28,MB);w=x1-x0
        pan(b,x0,x1,z0,z1,.28,'frame_dark',() if w<1.6 else ((.5,) if w<2.4 else (.33,.67)),(.32,),'es_glass' if rng.random()<.6 else 'es_blue',.06,.03)
        if LV>1 and w<1.3 and rng.random()<.13: # top-hung light pushed open
            a,c=x0+.01,x1-.01;q=[(a,-.28,z0+1.05),(c,-.28,z0+1.05),(c,.22,z1-.08),(a,.22,z1-.08)];b.face(q,'es_bluel');b.face([(x,y+.03,z) for x,y,z in q[::-1]],'es_bluel')
    return f
def screen(b,x0,x1,z0,z1): # pierced brick
    if LV<0:return qz(b,x0,x1,z0,z1,0,'es_brickj')
    rev(b,x0,x1,z0,z1,.3,MB);qz(b,x0,x1,z0,z1,.3,'es_brown')
    n,m=(7,10) if LV>1 else (4,6)
    for i in range(1,n):x=x0+(x1-x0)*i/n;b.box(x-.05,x+.05,.02,.3,z0,z1,MB,'nbt')
    for j in range(1,m):z=z0+(z1-z0)*j/m;b.box(x0,x1,.03,.3,z-.04,z+.04,MB,'nwe')
def openf(b,x0,x1,z0,z1): # open frame at roof level: you see through it
    rev(b,x0,x1,z0,z1,.5,MB)
def mslab(s,x0,x1,ym,y0,y1,south):
    """one slab. y0..ym white render half with a grid front (south), ym..y1 brick half (north), 11 levels; the brick wall stands free round an open plant yard at the top"""
    b=s.b;H=45.0;HW=44.0;zr=40.8;L=x1-x0;W=bwin(s.rng)
    # north, brick: 2.0 m bays; glass slot at the east corner; two lower floors joined
    def north(L):
        n=int((L-6.5-(1.6 if south else 0))/2.02);far=LV<0;a=3.6+(1.6 if south else 0);wd=[(1.1,2.9,W)] if south else [];C=[(a+2.02*i+.5,a+2.02*i+1.5) for i in range(n)]
        if far:C=[(C[i][0]+.4,C[i+1][1]-.4) for i in range(0,n-1,2)];n=len(C) # far level: windows joined in pairs
        r=[(.4,7.3,[(q[0]-.12,q[1]+.12,W) for q in C]+wd)]
        for k in range(2,10):r.append((MF*k+.55,MF*k+3.45,[(q[0],q[1],W) for q in C]+wd))
        r.append((MF*10+.55,MF*10+3.45,[(q[0]-.1,q[1]+.1,W if i<(2 if far else 4) or i>n-(5 if far else 8) else openf) for i,q in enumerate(C)]+wd));return r
    with edge(b,(x1,y1),(x0,y1)):
        facade(b,L,0,H,MB,north(L),MJ,99,2.02)
        if not south:b.box(.55,2.35,-.06,.0,.4,H-.6,'es_blued','n')
        if LV>0 and not south:
            for k in range(11):b.box(.5,2.4,-.12,0,MF*k+.35,MF*k+.45,'frame_dark','n');b.box(.5,2.4,-.12,0,MF*k+1.2,MF*k+1.26,'frame_dark','n')
            b.box(1.42,1.48,-.11,0,.4,H-.6,'frame_dark','n')
    # yard behind the free wall
    xa,xb=x0+18,x1-9
    for p,q in(((x0+.5,y1-.5),(x1-.5,y1-.5)),):
        with edge(b,p,q):facade(b,L-1,zr,H,MB,[(MF*10+.55,MF*10+3.45,[(L-.5-o[1],L-.5-o[0],lambda *a:None) for o in north(L)[-1][2] if o[2] is openf])])
    b.face([(x0,y1-.5,H),(x1,y1-.5,H),(x1,y1,H),(x0,y1,H)],MB);b.face([(x0,ym,zr),(x1,ym,zr),(x1,y1-.5,zr),(x0,y1-.5,zr)],'roof_dark')
    vol(b,x0,xa,ym,y1-.5,zr,H,MB,{},.8,'roof_pale',skip='NW');vol(b,xb,x1,ym,y1-.5,zr,H,MB,{},.8,'roof_pale',skip='NE')
    with edge(b,(x1,ym),(xb-.0,ym)):qz(b,0,x1-xb,zr,HW,0,MB) if False else None
    if LV>=0: # steel frames over the yard, plant below
        for i in range(6):x=xa+(xb-xa)*i/5;b.box(x-.12,x+.12,ym,y1-.5,H-.75,H-.45,'steel','')
        for y in(ym+.4,(ym+y1)/2):b.box(xa,xb,y-.1,y+.1,H-.72,H-.5,'steel','')
        plant(s,xa+1,xb-5,ym+2,y1-2,zr+.01,26,'steel')
    # east end, brick half
    D_=y1-ym
    def eastb(L):
        z=[MF*k for k in range(11)]
        if south:return [(z[k]+.6,z[k]+3.5,[(L-2.9,L-1.3,W)]) for k in range(1,11)]+[(.4,3.6,[(L-2.9,L-1.3,W)])]
        return [(.4,7.4,[(L-5.0,L-1.7,W)])]+[(z[k]+.5,z[k]+3.55,[(L-5.0,L-1.7,W)]) for k in range(2,11)]
    with edge(b,(x1,ym),(x1,y1)):
        facade(b,D_,0,H,MB,eastb(D_),MJ,99,2.02);qz(b,.0,1.0,.4,H-.8,-.01,'es_glass')
        if south:vtext(b,'蒙民伟科技大楼',D_-5.0,0,42.2,2.5,'white',XK,4.05)
    # west end, brick half: raised on columns, column of pierced screens, glass slot
    zv=8.0;v=9.0
    with edge(b,(x0,y1),(x0,ym)):
        facade(b,D_,zv,H,MB,[(MF*k+.75,MF*k+3.55,[(1.2,3.7,screen)]) for k in range(2,11)],MJ,99,2.02);b.box(D_-1.5,D_,-.05,0,zv if False else 0,HW-.4,'es_blued','n')
        if LV>0:
            for k in range(22):b.box(D_-1.5,D_,-.09,0,MF*k/2+.35,MF*k/2+.42,'frame_dark','n')
    # south, white grid: big light + casement, or two narrow lights with brick between
    def big(b,x0,x1,z0,z1):
        if LV<0:return qz(b,x0,x1,z0,z1,0,'es_glass')
        d=.45;rev(b,x0,x1,z0,z1,d,MW);b.box(x0,x1,.1,d,z0,z0+.32,MB,'nwe');pan(b,x0,x1,z0+.32,z1,d,'frame_dark',(.66,),(),'es_glassl' if s.rng.random()<.35 else 'es_glass',.07,.035)
        if LV>1:qz(b,x0+(x1-x0)*.68,x1-.08,z0+1.1,z0+1.15,d-.08,'frame_dark')
    def nar(b,x0,x1,z0,z1):
        if LV<0:m=(x0+x1)/2;qz(b,x0,m,z0,z1,0,'es_glass');qz(b,m,x1,z0,z1,0,MB);return
        d=.45;rev(b,x0,x1,z0,z1,d,MW);b.box(x0,x1,.1,d,z0,z0+.32,MB,'nwe');b.box(x0+.75,x1-.75,.1,d,z0+.32,z1,MB,'nb')
        for a in(x0,x1-.75):pan(b,a,a+.75,z0+.32,z1,d,'frame_dark',(),(.3,),'es_glass',.06,.03)
    n=24 if LV>=0 else 12;a=.55;p=(L-1.1)/n
    def southw(L):
        r=[(.3,3.7,[(a+p*i+.3,a+p*(i+1)-.3,big) for i in range(n)])]
        for k in range(10):z=4.25+3.95*k;r.append((z,z+3.2,[(a+p*i+.29,a+p*(i+1)-.29,nar if i%3==1 else big) for i in range(n)]))
        return r
    with edge(b,(x0,y0),(x1,y0)):facade(b,L,0,HW,MW,southw(L))
    # white end walls with level grooves in pairs
    for p_,q_ in(((x1,y0),(x1,ym)),((x0,ym),(x0,y0))):
        with edge(b,p_,q_):
            D2=ym-y0;facade(b,D2,0,HW,'es_conc' if p_[0]==x1 else MW)
            if LV>0:
                for k in range(11):
                    for e in(.0,.38):qz(b,0,D2,3.95*k+3.9+e-.035,3.95*k+3.9+e+.035,-.006,'es_whitej')
    b.sweep([(x0,ym),(x0,y0),(x1,y0),(x1,ym)],[(0,HW),(-.35,HW),(-.35,HW-1)],MW);b.face([(x0+.34,y0+.34,HW-.985),(x1-.34,y0+.34,HW-.985),(x1-.34,ym,HW-.985),(x0+.34,ym,HW-.985)],'roof_pale')
    with edge(b,(x1,ym),(x0,ym)):qz(b,0,L,zr,HW,0,MW)
    with edge(b,(x0+.35,ym-.3),(x1-.35,ym-.3)):qz(b,0,x1-x0-.7,HW-1,HW,0,MW)
    b.box(x0+.35,x1-.35,ym-.3,ym,HW,HW+.02,MW,'bsnew')
    if south:plant(s,x0+4,x1-15,y0+2,ym-3,HW-.99,26)
    else:plant(s,x0+3,x0+12,y0+2,ym-3,HW-.99,5)
    # void under the west end: soffit, columns, bowed glass vestibule
    with edge(b,(x0,y1-.35),(x0+v,y1-.35)):qz(b,0,v,0,zv,0,MB)
    b.face([(x0,ym,zv),(x0,y1,zv),(x0+v,y1,zv),(x0+v,ym,zv)],'conc');b.face([(x0+v,y1-.35,0),(x0+v,ym,0),(x0+v,ym,zv),(x0+v,y1-.35,zv)],MB)
    return zv,v
def mengmw_tech(s):
    b=s.b
    for x0,x1,y0,ym,y1,so in((-31.0,41.7,21.3,31.2,41.1,False),(-29.7,43.2,-40.7,-31.2,-21.6,True)):
        # the brick north wall is cut away at the west foot, so build it with the opening
        zv,v=mslab(s,x0,x1,ym,y0,y1,so)
        with b.at(x0,0):
            for y in(ym+1.0,y1-.55):b.box(0,1.1,y-.55,y+.55,0,zv,MB,'bt')
            b.box(0,1.1,ym-.0,ym+.5,0,zv,MB,'bt')
            c=(3.6,ym+3.6);b.lathe([(3.1,0),(3.1,zv)],'es_fin',28 if LV>=0 else 10,*c)
            if LV>0:
                for i in range(20):t=i*2*math.pi/20;b.tube((c[0]+3.12*math.cos(t),c[1]+3.12*math.sin(t),0),(c[0]+3.12*math.cos(t),c[1]+3.12*math.sin(t),zv),.035,'es_canopy',4)
                b.lathe([(3.16,3.7),(3.16,3.95)],'es_canopy',28,*c);b.box(-.0,.2,c[1]-1,c[1]+1,0,2.7,'es_canopy','b')
    # low brick drum with a roof garden, and the curved wing that ties the two slabs along the street
    cx,cy,r,h=31.2,1.0,12.8,12.6;zb_=3.9;n=56 if LV>0 else 32 if LV==0 else 16
    b.lathe([(r,zb_),(r,h),(r-.5,h),(r-.5,h-1.2)],MB,n,cx,cy);b.lathe([(r-.5,h-1.19),(0,h-1.19)],'grass',n,cx,cy);b.face([(cx+r*math.cos(-t*2*math.pi/n),cy+r*math.sin(-t*2*math.pi/n),zb_) for t in range(n)],'conc')
    b.lathe([(r-2.6,0),(r-2.6,zb_)],'es_glass',n,cx,cy)
    if LV>=0:
        for i in range(-2,3):b.box(cx-r+1.2+abs(i)*.8,cx+r-1.2-abs(i)*.8,cy+i*4-.25,cy+i*4+.25,h-1.18,h-1.1,'paving','b')
        for i in range(12):t=i*math.pi/6+.2;b.cyl(.35,0,zb_,'render_grey',cx+(r-1)*math.cos(t),cy+(r-1)*math.sin(t),12,False)
    # pierced panel facing the street
    with b.at(cx+r*math.cos(math.radians(14)),cy+r*math.sin(math.radians(14)),0,104):
        b.box(-1,1,-.12,.4,4.6,10.3,'es_brown','nb')
        for i in range(7):x=-1+2*i/6;b.box(x-.07,x+.07,-.2,-.1,4.6,10.3,MB,'nb')
        for j in range(15):z=4.6+5.7*j/14;b.box(-1.05,1.05,-.22,-.1,z-.06,z+.06,MB,'n')
    def cat(P,k=5):
        o=[];P=[V(p) for p in P];Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]
        for i in range(1,len(Q)-2):
            a,c,d,e=Q[i-1:i+3]
            for j in range(k):t=j/k;o.append(tuple(.5*((2*c)+(d-a)*t+(2*a-5*c+4*d-e)*t*t+(3*c-a-3*d+e)*t**3)))
        return o+[tuple(P[-1])]
    zw0,zw1=4.0,10.0;wd=5.4
    def sash(b,x0,x1,z0,z1):
        dark('es_glass',.35,MB,'frame_dark',(),())(b,x0,x1,z0,z1)
        if LV>0:q=[(x0+.01,-.55,z0+.15),(x1-.01,-.55,z0+.15),(x1-.01,.2,z1-.01),(x0+.01,.2,z1-.01)];b.face(q,'es_bluel');b.face([(x,y+.03,z) for x,y,z in q[::-1]],'es_bluel') # tilted lights
    for out in([(43.0,-21.6),(41.0,-17.5),(39.6,-13.5),(39.0,-9.0)],[(41.4,8.6),(39.8,12.5),(38.9,16.5),(38.6,21.3)]): # street side, south to north, dying into the drum
        O=cat(out,3 if LV>=0 else 1);I=[]
        for i,p in enumerate(O):
            a,c=V(O[max(0,i-1)]),V(O[min(len(O)-1,i+1)]);d=(c-a).normalized();I.append((p[0]-d.y*wd,p[1]+d.x*wd))
        for i in range(len(O)-1):
            L=math.dist(O[i],O[i+1])
            with edge(b,O[i],O[i+1]):facade(b,L,zw0,zw1,MB,[(5.3,8.7,[(L*.5-.34,L*.5+.34,sash)])] if LV>=0 else (),MJ,99,1.0)
            with edge(b,I[i+1],I[i]):L=math.dist(I[i],I[i+1]);facade(b,L,zw0,zw1,MB,[(5.3,8.7,[(.3,L-.3,dark('es_blue',.35,MB,'frame_dark',(),()))])] if LV>=0 and L>1.05 else ())
            b.face([(*O[i],zw1),(*O[i+1],zw1),(*I[i+1],zw1),(*I[i],zw1)],'paving');b.face([(*O[i],zw0),(*I[i],zw0),(*I[i+1],zw0),(*O[i+1],zw0)],'conc')
            if LV>=0 and i%4==1:b.cyl(.35,0,zw0,'render_grey',O[i][0]*.85+I[i][0]*.15,O[i][1]*.85+I[i][1]*.15,12,False)
            a,c=[(O[k][0]*.45+I[k][0]*.55,O[k][1]*.45+I[k][1]*.55) for k in(i,i+1)]
            with edge(b,a,c):qz(b,0,math.dist(a,c),0,zw0,0,'es_glass')
            with edge(b,c,a):qz(b,0,math.dist(a,c),0,zw0,-.05,'es_glass')
# ------------------------------------------------------------------ 工物馆
GW='es_gw';GJ='es_gwj'
def gwin(vs=(.5,),d=.22):
    return lambda b,x0,x1,z0,z1:dark('es_glass',d,GW,'es_frb',vs,(.5,) if z1-z0<2.4 else (.3,.78))(b,x0,x1,z0,z1)
def gongwu(s):
    b=s.b;pl=2.25;st=[4.1,3.7,3.7,3.6];H=pl+sum(st)+.9;Z_=[pl,pl+4.1,pl+7.8,pl+11.5]
    # window stack between piers, as in the photo: window, ledge, transom strip, ledge, window with rail
    def bays(L,n,dr=(),pr=True):
        p=L/n;r=[];o=[(p*i+.55,p*(i+1)-.55) for i in range(n)]
        zz=[(pl+.15,pl+3.05,0),(pl+3.35,pl+4.95,0),(pl+5.2,pl+5.8,1),(pl+6.05,pl+8.55,2),(pl+8.8,pl+9.4,1),(pl+9.65,pl+11.95,2),(pl+12.2,pl+12.75,1),(pl+12.95,pl+14.6,0)]
        for z0,z1,k in zz:r.append((z0,z1,[(q[0],q[1],(gdoor if z0<pl+1 and i in dr else gwin((.36,.72) if k!=1 else (.36,.72)))) for i,q in enumerate(o)]))
        return r
    def gdoor(b,x0,x1,z0,z1): # bronze doors in a stone surround
        if LV<0:return qz(b,x0,x1,z0,z1,0,'es_glass')
        rev(b,x0,x1,z0,z1,.3,GW);b.box(x0,x0+.26,-.06,.42,z0-.12,z1,GW,'nb');b.box(x1-.26,x1,-.06,.42,z0-.12,z1,GW,'nb');b.box(x0+.26,x1-.26,-.06,.42,z1-.28,z1,GW,'nwe');z1-=.28;x0+=.06;x1-=.06;qz(b,x0+.2,x1-.2,z0-.1,z1,.42,'es_glass')
        for x in((x0+x1)/2-.09,(x0+x1)/2+.04):b.box(x,x+.05,.27,.35,z0+.2,z0+1.9,'bronze','n')
        for x in(x0+.2,(x0+x1)/2-.02,x1-.26):b.box(x,x+.06,.34,.42,z0-.1,z1,'bronze','nbt')
        b.box(x0+.2,x1-.2,.34,.42,z0+2.05,z0+2.13,'bronze','n')
    def piers(L,n,z1,d=.42,w=.5):
        if LV<0:return
        p=L/n
        for i in range(n+1):
            x=min(max(p*i,w),L-w);b.box(x-w,x+w,-d,0,0,z1,GW,'nb')
            if LV>1:
                for k in range(1,11):b.box(x-w-.004,x+w+.004,-d-.004,0,1.55*k,1.55*k+.02,GJ,'nbt')
    # entrance block at the south-west corner, 23 m wide, 3 m in front of the wing
    x0,x1,y0,y1=-46.3,-23.0,-48.4,-27.1;L=x1-x0;n=7;p=L/n
    vol(b,x0,x1,y0,y1,0,H,GW,dict(S=lambda L:bays(L,n,(2,3,4)),N=lambda L:[(q[0],q[1],[(1.3,3.7,gwin((.36,.72)))]) for q in bays(L,n)[2:]],W=lambda L:bays(L,6)),.9,'roof_olive',jt=GJ,jp=1.65,jh=1.5)
    with edge(b,(x0,y0),(x1,y0)):
        piers(L,n,H-.02);nst=15;d=.36;land=3.2;xa,xb=p*.55,p*6.45
        b.box(xa,xb,-land,0,0,pl,'granite','nb')
        for i in range(nst-1):b.box(xa,xb,-land-d*(nst-1-i),-land,pl/nst*i,pl/nst*(i+1),'granite','nb')
        for e,(a,c) in enumerate(((0.05,xa),(xb,L-.05))): # planters stepping down beside the flight
            b.box(a,c,-land-1.2,-.4,0,pl+1.05,GW,'nb');b.box(a-.06,c+.06,-land-1.26,-.4,pl+1.05,pl+1.2,'granite','n');b.box(a,c,-land-3.6,-land-1.2,0,pl*.55,GW,'nb');b.box(a-.06,c+.06,-land-3.66,-land-1.2,pl*.55,pl*.55+.14,'granite','n')
        if LV>0:
            for i in(2,3,4,5):
                x=p*i;b.box(x-.05,x+.05,-.62,-.42,pl+3.0,pl+3.1,'iron','');b.lathe([(.0,pl+2.62),(.05,pl+2.7),(.11,pl+2.84)],'iron',8,x,-.66);b.lathe([(.11,pl+2.84),(.15,pl+3.14)],'globe',8,x,-.66,flute=(8,.05));b.lathe([(.2,pl+3.14),(.1,pl+3.3),(.0,pl+3.42)],'iron',8,x,-.66);b.lathe([(0,pl+3.139),(.2,pl+3.14)][::-1],'iron',8,x,-.66)
            for i,t in((3,'化學工程系'),(4,'工程物理系')):x=p*i;b.box(x-.24,x+.24,-.47,-.42,pl+1.0,pl+2.35,'ink','n');vtext(b,t,x,-.47,pl+2.26,.22,'white',KT,.24)
    # rails in the tall upper windows
    if LV>1:
        with edge(b,(x0,y0),(x1,y0)):
            for i in range(n):
                for z in(pl+6.05,pl+9.65):
                    b.box(p*i+.55,p*(i+1)-.55,-.02,.02,z+.85,z+.9,'frame_white','')
                    for k in range(11):x=p*i+.6+(p-1.2)*k/10;b.box(x-.012,x+.012,-.015,.015,z,z+.85,'frame_white','bt')
    # wings: same bays, 3.3 m, slim piers
    H2=H-.4
    def w(q,skip='',h=H2,rm='roof_olive'):
        RW=lambda L:[o for o in bays(L,max(1,round(L/3.35))) if o[1]<h-.3]
        vol(b,*q,0,h,GW,{k:RW for k in'SENW' if k not in skip},.8,rm,jt=GJ,jp=1.65,jh=1.5,skip=skip,cope=.25)
        for k in skip and [c for c in'SENW' if c not in skip] or 'SENW':
            a,c=SIDES[k](*q)
            with edge(b,a,c):L=math.dist(a,c);piers(L,max(1,round(L/3.35)),h-.3,.16,.36)
    w((-23.0,36.4,-45.3,-27.1),'W',rm='roof_dark');w((-46.3,-28.8,-27.1,21.3),'SN');w((-46.3,-1.0,21.3,40.1),'');w((-1.0,16.2,24.0,40.1),'W',H-4.4,'roof_dark');w((16.2,36.0,20.5,40.1),'',H+2.2,'roof_pale')
    # low parts: labs in the court, east range with plant on its roof, one-storey link
    LW=style(bay=3.3,w=2.0,h=1.9,sill=1.0,cols=3,rows=2,fr='frame_dark',sm='conc',lint=None,rev=.18,ac=.1)
    s.mass(R(16.2,36.0,5.0,20.5),[4.2,3.6],GW,LW,('flat','roof_mid',.6,'conc'),pl=.5);s.mass(R(-10,3.8,8.4,21.3),[4.2],GW,LW,('flat','roof_mid',.5,'conc'),pl=.4);s.mass(R(20,36.3,-27.1,-1.1),[4.4],GW,LW,('flat','roof_dark',.5,'conc'),pl=.4);s.mass(R(-28.8,-22,-1,14),[3.8],GW,LW,('flat','roof_mid',.4,'conc'),pl=.4)
    zr=H2-.79
    for q,k in(((-44,-30,-24,18),16),((-44,-4,23,38),18),((-20,34,-43,-30),16)):plant(s,*q,zr,k)
    plant(s,18,34,7,19,8.35,30);plant(s,18,34,23,38,H+1.4,12)
    pent(b,-44,-32,28,36,zr,2.6,GW)
    for i in range(12):b.box(-20+4.5*i,-17.6+4.5*i,-37.4,-36.4,zr,zr+.9,'steel','b') if LV>=0 else None
# ------------------------------------------------------------------ 供热中心
def heating(s):
    """东区锅炉房: pink walls, 20 m, four storeys (tsinghua.edu.cn 1181/45316), seven shining steel flues in one row on the roof (2965/105279)"""
    b=s.b;m='es_pink';H=19.6;x0,x1=-13.3,20.1
    W=lambda vs,hs:dark('es_glass',.3,m,'frame_al',vs,hs)
    def office(L):
        n=max(1,round((L-1.5)/3.9));return [(1.2+4.7*k,3.8+4.7*k,cols(.8,L-.8,n,2.4,W((.33,.67),(.7,)))) for k in range(4)]
    def hall(L): # tall boiler hall windows in pairs, high row above
        n=max(1,round((L-2)/6.4));return [(1.4,5.2,cols(1,L-1,n,3.6,louvre('es_louv','es_pinkd',.35))),(6.6,12.2,cols(1,L-1,n,3.6,W((.25,.5,.75),(.25,.5,.75)))),(13.8,16.0,cols(1,L-1,n,3.6,W((.25,.5,.75),())))]
    ys,yn=-37.0,27.5
    vol(b,x0,x1,-55.9,ys,0,H+1.6,m,dict(S=office,E=office,W=office),1.1,'roof_mid',cope=.12,cop='band');vol(b,x0+.6,x1-.6,ys,yn,0,H-1.2,m,dict(E=hall,W=hall),1.0,'roof_mid',cope=.1,cop='band',skip='NS');vol(b,x0,x1,yn,37.3,0,H+.6,m,dict(N=office,E=office,W=office),1.8,'roof_dark',cope=.12,cop='band')
    for q in(((x0,-55.9),(x1,-55.9)),((x1,-55.9),(x1,ys)),((x0,ys),(x0,-55.9)),((x1-.6,ys),(x1-.6,yn)),((x0+.6,yn),(x0+.6,ys)),((x1,yn),(x1,37.3)),((x1,37.3),(x0,37.3)),((x0,37.3),(x0,yn))):
        with edge(b,*q):
            L=math.dist(*q);b.box(0,L,-.10,0,0,1.0,'es_pinkd','nb')
            if LV>=0:z=5.6 if L>40 else 4.62;b.box(0,L,-.08,0,z,z+.22,'band','n')
            if LV>0 and L>40:
                n=round((L-2)/6.4)
                for i in range(n+1):x=min(L-.35,max(.35,1+(L-2)*i/n));b.box(x-.35,x+.35,-.3,0,1.0,H-1.6,m,'nb')
    # entrance on the south
    with edge(b,(x0,-55.9),(x1,-55.9)):
        c=(x1-x0)/2;b.box(c-3.2,c+3.2,-2.8,0,4.0,4.35,'band','n');b.box(c-2,c+2,-.06,0,.3,3.6,'es_glass','n');b.box(c-3,c+3,-2.4,0,0,.3,'granite','nb')
        if LV>0:
            for x in(c-2,c-1,c,c+1,c+1.94):b.box(x,x+.06,-.12,-.06,.3,3.6,'frame_al','nb')
            for e in(-2.8,2.6):b.box(c+e,c+e+.25,-2.6,-2.35,.0,4.0,'band','bt')
    zr=H-2.19
    # rooflight/vent houses in three rows (sat), seven flues along the east side
    for x in(-9.6,-1.8,5.0):
        for y in(-30.6,-17.5,-12.6,-1.4,13.6):b.box(x-1.0,x+1.0,y-2.2,y+2.2,zr,zr+2.7,'es_mpale','b');b.box(x-1.15,x+1.15,y-2.35,y+2.35,zr+2.7,zr+2.85,'es_mpale','')
    for i in range(7):
        y=-27.5+7.0*i;x=13.8;b.lathe([(.85,zr),(.85,zr+.5),(.62,zr+.7),(.62,zr+10.6),(.70,zr+10.6),(.70,zr+10.9),(.5,zr+10.9),(.5,zr+10.2),(0,zr+10.2)],'es_inox',18 if LV>=0 else 8,x,y)
        if LV>0:
            for z in(3.4,6.9):b.lathe([(.66,zr+z),(.66,zr+z+.12)],'steel',18,x,y)
            for e in(-2.2,2.2):b.tube((x-1.6,y+e,zr),(x-.4,y+e*.15,zr+7.0),.05,'steel',5)
            b.box(x-5.5,x-.5,y-.45,y+.45,zr+.5,zr+1.4,'es_inox','')
    zs=H+.51;vol(b,-6.5,9.5,-40.5,ys-.2,zs,zs+1.6,m,{},1.4,'roof_dark');pent(b,-1.5,5,-46,-41,zs,3.0,m);plant(s,-11,18,-53,-47,zs,5);b.box(-1,6,29.5,35.5,H-1.19,H+.3,'es_mpale','b')
def heat_annex(s): # sheet-metal hall south of the boiler house, long shed to its north, yard
    b=s.b;m='es_mpale';s.mass(R(-14.8,16.5,-17.0,-1.0),[5.6],'es_pink',style(bay=5.2,w=3.4,h=1.6,sill=3.0,cols=4,rows=2,fr='frame_al',sm='band',lint=None,rev=.15),('gable',.10,'roof_pale',.35,'x'),[('s',0,'flush',4.0,4.2)],pl=.3)
    s.mass(R(-20.4,24.6,5.0,10.0),[3.2],'es_pink',style(bay=3.6,w=1.6,h=1.3,sill=1.1,cols=2,rows=2,fr='frame_al',sm='band',lint=None,rev=.12),('gable',.08,'roof_pale',.25,'x'),pl=.2)
    if LV>=0: # painted wall with iron grilles round the yard (right edge of the 吕大龙楼 photo)
        for p,q in(((-21.4,-18.6),(29,-18.6)),((-21.4,13),(-21.4,-18.6))):
            with edge(b,p,q):
                L=math.dist(p,q);n=round(L/4.6)
                b.box(0,L,-.15,.15,0,.95,'es_salmon','b')
                for i in range(n+1):x=L*i/n;b.box(x-.32,x+.32,-.32,.32,0,2.5,'es_salmon','b');b.box(x-.4,x+.4,-.4,.4,2.5,2.62,'es_salmon','')
                if LV>0:
                    for i in range(n):
                        a,c=L*i/n+.32,L*(i+1)/n-.32
                        for z in(1.05,2.25):b.box(a,c,-.025,.025,z,z+.04,'iron','')
                        for k in range(1,17):x=a+(c-a)*k/17;b.box(x-.013,x+.013,-.013,.013,.95,2.29,'iron','bt')
                        for k in range(16): # short cross bars, stepped from bay to bay as in the photo
                            if LV>1:x=a+(c-a)*(k+.5+.5)/17;z=(1.35,1.75,2.0,1.55)[k%4];b.box(x,x+(c-a)/17,-.012,.012,z,z+.026,'iron','')
# ------------------------------------------------------------------ laboratories, workshops and sheds (roofs from the satellite picture; walls assumed)
LAB=style(bay=3.4,w=2.0,h=1.9,sill=.95,cols=3,rows=2,fr='frame_al',sm='conc',lint=None,rev=.18,ac=.22);LABG=dict(LAB,fr='frame_white');OFF=style(bay=3.6,w=2.3,h=1.9,sill=.95,cols=3,rows=2,fr='frame_al',sm='band',lint=None,rev=.18,ac=.18)
HIW=style(bay=4.8,w=2.6,h=1.5,sill=4.6,cols=4,rows=2,fr='frame_al',sm='conc',lint=None,rev=.16);HALLW=style(bay=5.0,w=1.8,h=4.2,sill=1.6,cols=3,rows=5,fr='frame_al',sm='conc',lint=None,rev=.2);SHW=style(bay=4.2,w=1.5,h=1.2,sill=1.3,cols=2,rows=1,fr='frame_al',sm='conc',lint=None,rev=.1,min=3)
def fl(rm='roof_mid',p=.6,cop='conc'):return ('flat',rm,p,cop)
def bar(q,n,m,S=OFF,rm='roof_mid',cl=5,h=3.6,doors=(),pl=.5,p=.6,cop='conc',str1=True):
    def f(s):
        qq=q or ortho(s.fp);M=s.mass(qq,[h+.2]+[h]*(n-1),m,S,fl(rm,p,cop),doors,pl=pl,str_=((pl+h+.2,) if str1 and n>1 else ()),strm=cop)
        if cl and LV>=0:s.clutter(M['q'],M['top']+.02,cl if LV else cl//2)
    return f
def multi(*F):
    def f(s):
        for g in F:g(s)
    return f
def shed(tile='roof_pale',m='render_grey',h=3.4,sl=.12,ax='x',q=None,S=SHW,over=.25,doors=()):
    def f(s):
        qq=q or ortho(s.fp,1.6);X=[p[0] for p in qq] if isinstance(qq[0],tuple) else [qq[0],qq[1]];Y=[p[1] for p in qq] if isinstance(qq[0],tuple) else [qq[2],qq[3]]
        s.mass(R(min(X),max(X),min(Y),max(Y)),[h],m,S,('gable',sl,tile,over,ax),doors,pl=.2)
    return f
def roller(b,p,q,xs,w=4.2,h=4.4,m='es_mpale'):
    """steel roller doors on the wall p->q"""
    if LV<0:return
    with edge(b,p,q):
        for x in xs:
            b.box(x-w/2-.12,x+w/2+.12,-.06,0,0,h+.35,'conc','nb');b.box(x-w/2,x+w/2,-.09,-.06,.02,h,m,'nb')
            if LV>0:
                for k in range(1,int(h/.35)):b.box(x-w/2,x+w/2,-.105,-.09,.35*k,.35*k+.04,'steel','n')
def bianjiao(s): # 编教中心
    s.mass(R(-24.9,37.3,-20.1,-6.4),[3.9,3.5,3.5,3.5],'render_cream',OFF,fl('roof_mid',.8,'band'),[('s',6,'canopy',3.0,3.0)],pl=.6,str_=(4.6,));s.mass(R(-29,-20.5,-6.4,4),[3.9,3.5,3.5],'render_cream',OFF,fl('roof_mid',.7,'band'),pl=.6);s.mass(R(-20.5,37.3,-6.4,1.5),[4.2],'render_cream',OFF,fl('roof_dark',.5,'band'),pl=.5)
    s.clutter(R(-22,35,-19,-8),15.0,8 if LV>=0 else 0);s.head(-12,-6,-14,-8.5,15.0,2.8,'render_cream');s.head(30,36,-13,-8,15.0,2.6,'render_cream')
def yinshua(s): # 印刷厂
    m='redbrick';s.mass(R(-24.1,-5.8,-22.9,19.2),[4.2,3.6,3.6],m,OFF,fl('roof_pale',.7,'band'),pl=.4,str_=(4.6,));s.mass(R(-5.8,42,-22.9,-6),[4.2,3.6,3.6],m,OFF,fl('roof_mid',.7,'band'),[('s',14,'canopy',3,3)],pl=.4,str_=(4.6,))
    z=11.82
    if LV>=0:
        for x in range(3):s.ac(4+8*x,-18,z,5,'x');s.ac(4+8*x,-11,z,4,'x')
        s.clutter(R(-22,-8,-20,17),z,6)
    s.head(-13,-7.5,10,17,z,2.6,m)
def wujinku(s): # 大五金库: one large store hall, high windows
    b=s.b;q=R(-9.9,14.9,-47.2,31.4);s.mass(R(-9.9,14.9,-47.2,24),[9.2],'render_grey',dict(HIW,sill=5.9,h=1.8),('gable',.07,'roof_mid',.3,'y'),pl=.4);s.mass(R(-9.9,14.9,24,31.4),[4.0,3.4],'render_grey',OFF,fl('roof_pale',.6,'conc'),pl=.4)
    roller(b,(14.9,-47.2),(14.9,24),(12,35.6,59));roller(b,(-9.9,24),(-9.9,-47.2),(18,50))
def jiasuqi(s): # 加速器实验室
    b=s.b;m='render_cream'
    s.mass(R(-28,1.7,-13,1.2),[4.0,3.6],m,OFF,fl('roof_pale',.6,'band'),[('s',-12,'canopy',2.4,2.8)],pl=.5);s.mass(R(1.7,11.8,-12.7,9.4),[4.0,3.6],m,OFF,fl('roof_mid',.6,'band'),pl=.5);s.mass(R(-12,11.8,9.4,24),[4.6],m,LAB,fl('roof_mid',.5,'band'),pl=.4)
    # octagonal hall
    q=[(4+7.2*math.cos(math.radians(22.5+45*i)),17.4+7.2*math.sin(math.radians(22.5+45*i))) for i in range(8)];b.prism(q,4.4,8.2,m,False);b.sweep(q,[(0,8.2),(.25,8.2),(.25,8.45),(0,8.45)],'band',True);c=(4,17.4,9.6)
    for i in range(8):b.face([(*q[i],8.45),(*q[(i+1)%8],8.45),c],'roof_mid')
    # white folded roof hall: three cross gables on a long shed
    s.mass(R(11.8,29.5,-12,26.4),[7.6],m,dict(HIW,sill=5.2,h=1.4),('gable',.32,'white',.4,'y'),pl=.4)
    for y in(-6,7,20):s.mass(R(11.6,29.7,y-4.4,y+4.4),[7.6],m,dict(HIW,sill=5.2,h=1.4),('gable',.36,'white',.4,'x'),pl=.4)
    s.mass(R(11.8,35.4,-24.9,-12),[4.2],m,LAB,fl('roof_mid',.5,'band'),pl=.4);s.mass(R(29.5,35.4,-12,26.4),[4.2],m,LAB,fl('roof_pale',.5,'band'),pl=.4)
def gaoya(s): # 高电压: tall blind test hall and a lower wing
    b=s.b;m='orangebrick';s.mass(R(-1.1,15.6,-26.3,2.9),[11.6],m,dict(HALLW,h=5.2,sill=3.6,bay=5.6),fl('roof_dark',.9,'conc'),pl=.5);s.mass(R(-9.6,15.6,2.9,15.6),[4.0,3.6],m,OFF,fl('roof_mid',.7,'conc'),[('n',0,'canopy',2.4,2.8)],pl=.5)
    roller(b,(-1.1,-26.3),(15.6,-26.3),(8.4,),5.5,7.0)
def pengzhuang(s): # 汽车碰撞实验室: four boxes in a row
    b=s.b;m='alu_white';st='es_mlight'
    for q,h,w in(((-46.1,-19.2,-10.2,15.9),11.8,None),((-19.2,5.7,-5.4,15.9),10.6,None),((5.7,28.7,-1.5,9.6),5.6,1),((28.7,50.8,-6.0,9),9.8,None)):
        s.mass(R(*q),[h],m,dict(HIW,sill=h-2.6,h=1.5) if not w else LAB,fl('roof_dark' if not w else 'roof_mid',.6,'es_mlight'),pl=.6)
    s.mass(R(43,51,9,15.9),[7],m,None,fl('roof_dark',.4,'es_mlight'),pl=.4);s.mass(R(5.7,28.7,9.6,15.5),[3.4],m,None,('gable',.1,'es_mlight',.2,'x'),pl=.2)
    if LV>0: # upright ribs of the sheet metal
        for (x0,y0),(x1,y1),h in(((-46.1,-10.2),(-19.2,-10.2),11.8),((-46.1,15.9),(-46.1,-10.2),11.8),((-19.2,-5.4),(5.7,-5.4),10.6),((28.7,-6),(50.8,-6),9.8),((50.8,-6),(50.8,9),9.8)):
            with edge(b,(x0,y0),(x1,y1)):
                L=math.dist((x0,y0),(x1,y1))
                for i in range(1,int(L/1.2)):b.box(1.2*i-.03,1.2*i+.03,-.04,0,.7,h-2.9,m,'nbt')
    roller(b,(-46.1,-10.2),(-19.2,-10.2),(6,17),5,5);roller(b,(-19.2,-5.4),(5.7,-5.4),(6,17),4.6,4.6);roller(b,(28.7,-6),(50.8,-6),(5.5,15.5),4.6,4.6)
def north_lab(s): # 915703011: blue metal shed at the west, felt-roofed bar, white low part
    s.mass(R(-33,-11.8,-7.2,6.3),[6.6],'es_mlight',HIW|dict(sill=4.4,h=1.3) if False else dict(HIW,sill=4.4,h=1.3),('gable',.10,'es_mlight',.3,'y'),pl=.3);roller(s.b,(-33,-7.2),(-11.8,-7.2),(6,15),4.5,4.2)
    s.mass(R(-11.8,10,-8,3),[4.0,3.2],'render_grey',LAB,fl('roof_pale',.4,'conc'),pl=.4);s.mass(R(10,45.7,-9.4,2.6),[4.0,3.4],'render_grey',LAB,fl('roof_mid',.5,'conc'),pl=.4);s.clutter(R(12,44,-8,1),7.85,5 if LV>=0 else 0)
def huagong_lab(s): # 化学工程实验楼: two long white-roofed halls side by side
    m='es_brown';m='redbrick'
    for y in((-7.7,-2.8),(.2,5.1)):s.mass(R(-12.8,19.1,*y),[6.8],m,dict(HALLW,h=3.2,sill=2.2,bay=4),('gable',.22,'es_mpale',.3,'x'),pl=.4)
    s.mass(R(-12.6,19.0,-2.8,.2),[4.6],m,None,fl('roof_dark',.2,'conc'),pl=.4)
def lixue(s):s.mass(R(-13.1,18.4,-8.4,4.3),[3.8,3.4,3.4],'redbrick',LABG,fl('roof_mid',.6,'band'),[('s',2,'canopy',2.2,2.7)],pl=.5,str_=(4.3,));s.clutter(R(-12,17,-7,3),11.15,5 if LV>=0 else 0)
def liuti(s): # 流体力学: U plan
    for q in(R(-13,15.9,-.2,9.5),):s.mass(q,[3.6,3.2],'redbrick',LABG,fl('roof_mid',.5,'band'),pl=.4)
    s.mass(R(-13,-5.6,-6.8,-.2),[3.6],'redbrick',LABG,fl('roof_mid',.5,'band'),pl=.4);s.mass(R(9.1,15.9,-7.3,-.2),[3.6],'redbrick',LABG,fl('roof_mid',.5,'band'),pl=.4)
def qiche(s): # 汽车研究所: three separate east-west ranges
    b=s.b;m='orangebrick'
    s.mass(R(-28,22,20.6,31.1),[4.0,3.5,3.5],m,OFF,fl('roof_mid',.7,'band'),pl=.5,str_=(4.5,));s.mass(R(-19,-8,31.1,35.6),[4.0,3.5,3.5],m,OFF,fl('roof_mid',.7,'band'),pl=.5)
    s.mass(R(-27.5,21.5,-3.0,9.2),[4.0,3.5,3.5],m,OFF,fl('roof_dark',.7,'band'),[('s',4,'canopy',3,3)],pl=.5,str_=(4.5,));s.mass(R(-26,21,9.2,20.6),[4.2],m,None,fl('roof_dark',.4,'band'),pl=.3)
    s.mass(R(-24.4,20.5,-34.6,-20.9),[7.0],m,dict(HALLW,h=3.4,sill=1.8),fl('roof_dark',.6,'band'),pl=.5)
    for y,x0,x1 in((-22.6,-16,19.6),(-25.4,-16,19.6),(-28.3,-16,19.6),(-31.4,-9,16),(-33.4,-9,16)): # glass ridges on the south hall
        b.box(x0,x1,y-.75,y+.75,7.4,8.5,'band','bt');b.face([(x0,y-.75,8.5),(x1,y-.75,8.5),(x1,y,9.2),(x0,y,9.2)],'es_mpale');b.face([(x1,y+.75,8.5),(x0,y+.75,8.5),(x0,y,9.2),(x1,y,9.2)],'es_mpale')
        for x,f in((x0,0),(x1,1)):q=[(x,y+.75,8.5),(x,y-.75,8.5),(x,y,9.2)];b.face(q[::-1] if f else q,'es_mpale')
    b.box(-18,8,-40.2,-35.2,3.4,3.55,'es_mblue','') # blue canopy on posts, south
    if LV>=0:
        for i in range(7):
            for y in(-39.9,-35.5):b.box(-17.8+4.25*i,-17.65+4.25*i,y-.07,y+.07,0,3.4,'steel','bt')
        s.clutter(R(-26,20,-1.5,8),11.55,7);s.clutter(R(-26,20,22,30),11.55,7)
def trap_hall(s): # 1177716107: trapezoid metal hall by the railway road
    b=s.b;q=s.fp;h=11.6;b.prism(q,0,h,'es_mpale',False);b.fill([(*p,h) for p in q],'roof_pale');b.sweep(q,[(0,h-.5),(.12,h-.5),(.12,h+.15),(-.2,h+.15),(-.2,h)],'band',True)
    for p,r,L in edges(q):
        with edge(b,p,r):
            if LV>=0:
                b.box(0,L,-.06,0,0,1.1,'render_grey','nb')
                n=int(L/5.4)
                for i in range(n):x=L*(i+.5)/n;b.box(x-1.7,x+1.7,-.05,0,h-3.2,h-1.6,'es_glass','n')
            if LV>0:
                for i in range(1,int(L/1.1)):b.box(1.1*i-.03,1.1*i+.03,-.05,0,1.1,h-3.4,'es_mpale','nbt')
    with b.at(0,0,0,-10):
        for y in(-15,-4,6):b.box(-2.8,0,y-3,y+3,h,h+2.1,'es_mpale','b')
def metal_L(s): # 1177716099: grey-green ridged metal roofs round two yards
    m='render_grey';t='es_mgreen'
    s.mass(R(-16.5,14,20.85,28.65),[6.0],m,dict(HIW,sill=3.4,h=1.6),('gable',.28,t,.4,'x'),pl=.4);s.mass(R(8.6,19.5,-48.6,28.8),[6.0],m,dict(HIW,sill=3.4,h=1.6),('gable',.28,t,.4,'y'),pl=.4)
    s.mass(R(-14.5,8.6,-15,-.4),[5.4],m,dict(HIW,sill=3.0,h=1.6),fl('es_mgreen',.4,'conc'),pl=.4)
    for i in range(4):s.b.box(-14.1+2.6*i,-12.5+2.6*i,-11,-3,5.7,6.1,'white','b') if LV>=0 else None
def yard16108(s):s.mass(R(-18.3,27.4,-11.2,7.4),[9.4],'render_grey',dict(HALLW,h=5.0,sill=2.2,bay=5.2),fl('roof_mid',.8,'conc'),[('s',2,'flush',4,4.2)],pl=.4);[s.b.box(-10+8*i,-9+8*i,-8+9*j,-5.4+9*j,9.6,11.0,'conc','b') for i in range(4) for j in range(2)]
def bar98802(s): # two-storey bar west of the test yard, blue lean-to roofs
    s.mass(R(-4.2,6.1,-24,20.4),[3.6,3.2],'redbrick',LABG,fl('roof_mid',.5,'band'),pl=.4);s.mass(R(-4.2,6.2,-30.9,-24),[3.4],'redbrick',LABG,fl('roof_dark',.4,'band'),pl=.3);s.clutter(R(-3,5,-22,19),7.25,6 if LV>=0 else 0)
    s.mass(R(-8.6,-4.2,10,20),[2.8],'render_grey',SHW,('gable',.08,'es_mlight',.2,'y'),pl=.2);s.mass(R(-8,-4.2,-24,-5),[2.8],'render_grey',SHW,('gable',.08,'es_mpale',.2,'y'),pl=.2);s.b.box(6.2,8,-31,-24,2.8,2.95,'es_mblue','')
def hv_yard():
    """outdoor high-voltage test yard: steel gantries, insulator stands, 8 m cage tower (sat x 885-935, y 400-437)"""
    b=B('es_hv_yard')
    if LV<0:
        with b.at(925.4,410,0,2):b.box(-4,4,-4,4,0,10,'iron','bt') if False else None
    st='steel'
    with b.at(0,0,0,0):
        # wall-less cage: four corner posts, lattice, platform
        x0,x1,y0,y1,h=921.6,929.6,405.8,414.4,11.5
        for x in(x0,x1):
            for y in(y0,y1):b.box(x-.2,x+.2,y-.2,y+.2,0,h,'iron','b')
        for z in([h] if LV<0 else [2.9,5.8,8.7,h]):
            for x in(x0,x1):b.box(x-.12,x+.12,y0,y1,z-.14,z+.14,'es_mpale' if z==h else 'iron','')
            for y in(y0,y1):b.box(x0,x1,y-.12,y+.12,z-.14,z+.14,'es_mpale' if z==h else 'iron','')
        if LV>0:
            for k in range(4):
                z=2.9*k
                for x in(x0,x1):b.tube((x,y0,z),(x,y1,z+2.9),.05,'iron',4);b.tube((x,y1,z),(x,y0,z+2.9),.05,'iron',4)
                for y in(y0,y1):b.tube((x0,y,z),(x1,y,z+2.9),.05,'iron',4);b.tube((x1,y,z),(x0,y,z+2.9),.05,'iron',4)
        if LV<0:return b.build()
        def gantry(xa,xb,y,h):
            for x in(xa,xb):b.tube((x-.7,y,0),(x,y,h),.09,st,5);b.tube((x+.7,y,0),(x,y,h),.09,st,5)
            b.box(xa-.6,xb+.6,y-.14,y+.14,h-.3,h,st,'')
            for i in range(3):
                x=xa+(xb-xa)*(i+.5)/3
                for k in range(8 if LV>0 else 1):b.lathe([(0,h-.5-k*.17),(.15,h-.45-k*.17),(0,h-.29-k*.17)],'es_brown',8,x,y) if LV>0 else b.box(x-.08,x+.08,y-.08,y+.08,h-1.9,h-.3,'es_brown','')
        gantry(899,908,435.3,9);gantry(912.5,921.5,431,9);gantry(899,908,414,8);gantry(921,929,422,8.5)
        rg=random.Random(3)
        for i in range(26): # equipment on stands
            x=rg.uniform(895,931);y=rg.choice((411,420,425,429))+rg.uniform(-1,1)
            if x>919 and y<416:continue
            h=rg.uniform(1.8,2.6);b.box(x-.3,x+.3,y-.3,y+.3,0,.25,'conc','b');b.tube((x,y,.25),(x,y,h),.07,st,5)
            t=rg.random()
            if t<.6:
                b.lathe([(0,h-.02),(.11,h-.02),(.11,h+1.5)],'es_brown',8,x,y)
                for k in range(6 if LV>0 else 0):b.lathe([(.11,h+.15+k*.23),(.2,h+.2+k*.23),(.11,h+.25+k*.23)],'es_brown',8,x,y)
                b.lathe([(0,h+1.5),(.16,h+1.5),(.16,h+1.75),(0,h+1.75)],'es_mpale',8,x,y)
            else:b.box(x-.6,x+.6,y-.4,y+.4,h-.02,h+1.1,'es_mgreen','');[b.cyl(.09,h+1.09,h+1.9,'es_brown',x+e,y,8) for e in(-.35,0,.35)]
    return b.build()
def extra():return [pergola(),rock(),hv_yard()]
from b_rohm_mengmw_tech import rohm,mengmw_tech,rock                              # rebuilt from photos: these replace the functions of the same name above
SPEC={79699802:gongwu,662609741:liuqing,757329010:yingshi,757329011:weiqing,1190946803:lowhall,1211983171:baichuan,1478832599:lvdalong,1478832598:ziqiang2,1478832600:ziqiang3,1478832601:ziqiang5,1472764075:garden,
 155287911:rohm,451335314:mengmw_tech,757477174:heating,1060943344:heat_annex,451335318:bianjiao,451335315:yinshua,451335317:wujinku,915703015:jiasuqi,451318334:gaoya,915703010:pengzhuang,915703011:north_lab,915703012:huagong_lab,915703013:lixue,915703014:liuti,83892807:qiche,
 1177716107:trap_hall,1177716099:metal_L,1177716100:bar(R(-4.2,6.4,-38.5,25.6),2,'render_grey',LAB,'roof_dark',4),1177716101:multi(shed('es_mgreen','render_grey',5.0,.2,'y',R(1.9,12.4,-10.9,10)),shed('es_mgreen','render_grey',4.4,.2,'x',R(-15.2,1.9,-10.9,-4.2))),
 1177716108:yard16108,1379298802:bar98802,1177716102:shed('es_mpale','es_mpale',4.6,.1,'y'),1177716103:multi(bar(R(-8.8,-1.3,-10,8.5),1,'es_mpale',SHW,'es_mpale',3,3.4,pl=.2,p=.15),bar(R(-1.3,14.4,-10,-2.5),1,'es_mpale',SHW,'es_mpale',3,3.4,pl=.2,p=.15)),
 1177716104:shed('es_mpale','render_grey',6.4,.12,'y',S=dict(HIW,sill=4.2,h=1.4)),1177716105:bar(None,2,'render_grey',LAB,'roof_mid',2),1177716106:bar(None,1,'redbrick',LABG,'roof_mid',2,3.6),
 1060943345:bar(None,1,'render_grey',SHW,'roof_dark',3,3.2,pl=.3,p=.35),1060943346:multi(bar(None,2,'render_cream',LAB,'roof_pale',3,3.0,pl=.3,p=.4)),
 1379298789:shed('es_mblue','render_white',3.6,.14,'y'),1379298790:shed('roof_mid','redbrick',3.2,.3,'x'),1379298791:shed('es_mblue','render_white',3.8,.12,'x'),1379298792:shed('roof_mid','redbrick',3.2,.3,'y'),1379298793:shed('roof_mid','redbrick',3.2,.3,'x'),1379298794:shed('roof_mid','redbrick',3.4,.28,'y'),
 1379298796:shed('roof_mid','redbrick',2.8,.2,'x'),1379298797:shed('roof_mid','render_grey',3.0,.2,'y'),1379298798:shed('roof_mid','redbrick',4.0,.25,'x'),1379298799:bar(None,1,'redbrick',LABG,'roof_mid',2,3.4,pl=.3,p=.4),1379298800:bar(R(-16.3,21,-6.6,2),1,'redbrick',LABG,'roof_pale',3,3.8,pl=.3,p=.4)}
_build=zone(SPEC,extra)
def build():
    O=_build()
    return O+extra() if os.environ.get('Z_ONLY') and os.environ.get('Z_EXTRA') else O
if __name__!='__main__':
    import json as _j
    _miss=set(_j.load(open(ROOT+'/data/zones.json'))['eaststrip'])-set(SPEC)
    if _miss:print('z_eaststrip: ids without a builder',_miss)
