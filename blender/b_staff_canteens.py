"""Staff canteens rebuilt from photographs: 澜园 (照澜院购物中心, 80716852) lanyuan, 南园 (226629272) nanyuan, 寓园 (226625472) yuyuan, 荷园 (84273997) heyuan, 熙春园 (84273995) xichunyuan.
Imported by z_zhaolan, z_southeast_res, z_southwest, z_jinchun (one SPEC entry each). Facts, measured sizes and what is inferred: research/b_lanyuan.md b_nanyuan.md b_yuyuan.md b_heyuan.md b_xichunyuan.md.
Photographs: ref/<name>/commons_full.jpg (camera of each solved, elevation rectified, scale from counted tile and brick courses), ref/lanyuan/thu_news_2022_mall_front.jpg; roofs from research/sat.jpg.
Wall frame everywhere: x along the wall to the right seen from outside, -y outside. Forecourts: patch_staff_canteens.py. Facings: b_staff_canteens_tex.py."""
import glob as _g
from zkit import *
SC_SIZE=dict(sc_nan=2.,sc_lan=2.,sc_hbr=2.,sc_xbr=2.,sc_fan=1.6);SIZE.update(SC_SIZE)
def _h(h,r=.8,m=0.):
    f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4);return (tuple(round(f(int(h[i:i+2],16)/255),4) for i in(0,2,4)),r,m)
PLAIN.update(sc_white=_h('E6E4DE'),sc_plast=_h('E2DED6',.9),sc_broof=_h('55808F',.55),sc_dglass=((.010,.012,.013),.08,.0),sc_solar=_h('2A3344',.2,.2),sc_wood=_h('7A5638',.6),sc_post=_h('1E6B3C',.5),sc_lroof=_h('8FB2D6',.3),sc_dgreen=_h('1F2E2A',.45,.2),sc_conc=_h('B9B4A9',.9),sc_chim=_h('B59A7C',.9),sc_nand=_h('6A3F33',.9),sc_brown=_h('3A2A25',.45,.2),sc_felt=_h('2B2B2D',.85),sc_soff=_h('A9A49B',.9),sc_gran=_h('424448',.5),sc_granl=_h('7A7670',.75),sc_joint=_h('4A4A4B',.9),
  sc_tan=_h('AB9078',.9),sc_tanj=_h('8B745F',.9),sc_slate=_h('46525B',.45,.3),sc_dark=_h('2C3135',.45,.3),sc_fascia=_h('34373A',.6,.2),sc_vault=_h('A6A79F',.45,.35),sc_vrib=_h('BDBEB8',.4,.4),
  sc_terra=_h('8E4936',.85),sc_terrad=_h('6E3526',.9),sc_alu=_h('B4B6B3',.4,.4),sc_canopy=_h('3A3333',.5,.2),sc_purple=_h('7B2B66',.5),sc_teal=_h('2DAFA4',.45),sc_lock=_h('8C969C',.45),sc_cream=_h('E3D8C0',.9),sc_tile=_h('424C5A',.55),
  sc_stone=_h('ABA08C',.8),sc_stoned=_h('6E6656',.85),sc_black=_h('1B1B1D',.4),sc_blackm=_h('232326',.35,.2),sc_ball=_h('B7B4AB',.8),sc_red=_h('B0191C',.6),sc_gold=((.62,.36,.05),.35,.5),sc_silver=((.56,.57,.57),.3,.75),sc_poster=_h('8E8B78',.6),
  sc_leaf=_h('2F4A20',.9),sc_soil=_h('4C4034',.95),sc_steel=_h('55595C',.5,.3),sc_blue=_h('2E50A8',.6),sc_strip=_h('D8D4E2',.5),sc_lav=_h('7F7AA8',.5),sc_roofw=_h('D4D5D2',.7),sc_curt=_h('4B4744',.6),sc_pot=_h('85402F',.75),sc_wbar=_h('D2D1CA',.6))
SONG='/System/Library/Fonts/Supplemental/Songti.ttc';HEI='/System/Library/Fonts/STHeiti Medium.ttc'
XING=(_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Xingkai.ttc')+[SONG])[0]
# ------------------------------------------------------------------ parts
def q4(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def wl(b,x0,x1,z0,z1,m,ops=()):
    """wall in the plane y=0 with rectangular openings (x0,x1,z0,z1,fill)"""
    ops=[o for o in ops if o];X=sorted({x0,x1}|{max(x0,min(x1,e)) for o in ops for e in o[:2]});runs=[];prev=None
    for a,c in zip(X,X[1:]):
        if c-a<1e-6:continue
        t=(a+c)/2;g=[];z=z0
        for o in sorted((o for o in ops if o[0]<t<o[1]),key=lambda o:o[2]):
            if o[2]>z+1e-6:g.append((z,o[2]))
            z=max(z,o[3])
        if z<z1-1e-6:g.append((z,z1))
        if runs and prev==g:runs[-1][1]=c
        else:runs.append([a,c,g]);prev=g
    for a,c,g in runs:
        for u,v in g:q4(b,a,c,u,v,0,m)
    for o in ops:
        if o[4]:o[4](b,*o[:4])
def reveal(b,x0,x1,z0,z1,d,m,y=0):
    for q in([(x0,y,z0),(x0,d,z0),(x0,d,z1),(x0,y,z1)],[(x1,y,z1),(x1,d,z1),(x1,d,z0),(x1,y,z0)],[(x0,y,z1),(x0,d,z1),(x1,d,z1),(x1,y,z1)],[(x0,y,z0),(x1,y,z0),(x1,d,z0),(x0,d,z0)]):b.face(q,m)
def wn(V_=(.5,),H_=(),fr='sc_dark',d=.14,rm='sc_white',mul=.055,glass='glass',sill=None,vz=None,blind=None):
    """window: V_ shares of the width with a mullion, H_ shares of the height with a transom; vz = height shares between which the mullions stand; blind = (material, share from the top)"""
    def f(b,x0,x1,z0,z1):
        w,h=x1-x0,z1-z0
        if LV<0:q4(b,x0,x1,z0,z1,0,glass);return
        reveal(b,x0,x1,z0,z1,d,rm);q4(b,x0,x1,z0,z1,d,glass);bx=lambda a,c,u,v,t:b.box(a,c,d-t,d,u,v,fr,'n') if LV>0 else q4(b,a,c,u,v,d-.012,fr)
        if blind and LV>0:q4(b,x0+mul,x1-mul,z1-h*blind[1],z1-mul,d-.004,blind[0])
        for a,c in((x0,x0+mul),(x1-mul,x1)):bx(a,c,z0,z1,.055)
        for z in(z0+mul/2,z1-mul/2,*[z0+h*t for t in H_]):bx(x0+mul,x1-mul,z-mul/2,z+mul/2,.05)
        for t in V_:
            for u,v in(vz or((0,1),)):bx(x0+w*t-mul/2,x0+w*t+mul/2,z0+h*u+mul/2,z0+h*v-mul/2,.045)
        if sill:b.box(x0-.05,x1+.05,-.06,0,z0-.09,z0,sill,'n')
    return f
def acu(b,x,z,y=0):
    if LV<0:return
    b.box(x-.42,x+.42,y-.42,y-.10,z,z+.6,'acbox')
    if LV>0:b.face([(x-.1+.21*math.cos(t*math.pi/4),y-.425,z+.3+.21*math.sin(t*math.pi/4)) for t in range(8)],'grille');b.box(x-.45,x+.45,y-.44,y,z-.05,z,'pipe','n')
def rail(b,p,q,h=.95,m='sc_steel',step=1.,bars=3,r=.022,bal=0):
    """p, q foot points (x,y,z)"""
    if LV<0:return
    p,q=V(p),V(q);L=(q-p).length;n=max(1,round(L/step));sg=6 if LV>1 else 4;u=V((0,0,h))
    for i in range(n+1):a=p.lerp(q,i/n);b.tube(a,a+u,r,m,sg)
    b.tube(p+u,q+u,r*1.25,m,sg)
    if LV<1:return
    if bal:
        b.tube(p+u*.12,q+u*.12,r*.8,m,sg);k=int(L/bal)
        for i in range(1,k):a=p.lerp(q,i/k);b.tube(a+u*.12,a+u,.009,m,4)
    else:
        for k in range(1,bars):b.tube(p+u*k/bars,q+u*k/bars,r*.7,m,sg)
def steps(b,x0,x1,y,z,n,m,t=.33,land=.6,grow=0.,skip='nb',zb=0.):
    """n risers in front of y; landing on top; every lower step wider by grow on both sides"""
    for i in range(n):e=grow*(n-1-i);b.box(x0-e,x1+e,y-land-(n-1-i)*t,y,zb+(z-zb)*i/n,zb+(z-zb)*(i+1)/n,m,skip)
def flat(b,P,z,h,rm,wall,cop,t=.24,ov=.05,ct=.1):
    """roof at z inside outline P, upstand h (its outer face drawn here), coping"""
    b.fill([(x,y,z) for x,y in P],rm);b.sweep(P,[(0,z),(0,z+h)],wall,True);b.sweep(P,[(0,z+h),(ov,z+h),(ov,z+h+ct),(-t,z+h+ct),(-t,z)],cop,True)
def ductz(b,x,z0,z1,w=.9,d=.6,y=-.12,m='sc_silver',over=2.4,foot=True,r=None):
    """square sheet-metal duct standing in front of a wall, bent over the parapet at z1 and into the wall at the foot"""
    if LV<0:b.box(x-w/2,x+w/2,y-d,y,z0,z1,m,'n');return
    r=r or d*.75;K=5 if LV>0 else 2;C=[(y-d,z0),(y-d,z1-r)]+[(y-d+r*(1-math.cos(math.pi/2*k/K)),z1-r+r*math.sin(math.pi/2*k/K)) for k in range(1,K+1)]+[(y+over,z1)];I=[(y,z0),(y,z1-d)]+[(y+.02*k,z1-d) for k in range(1,K+1)]+[(y+over,z1-d)]
    for s_,e in((x-w/2,1),(x+w/2,-1)):
        for i in range(len(C)-1):f=[(s_,*C[i]),(s_,*I[i]),(s_,*I[i+1]),(s_,*C[i+1])];b.face(f[::-1] if e>0 else f,m)
    for i in range(len(C)-1):b.face([(x-w/2,*C[i]),(x+w/2,*C[i]),(x+w/2,*C[i+1]),(x-w/2,*C[i+1])],m);b.face([(x+w/2,*I[i]),(x-w/2,*I[i]),(x-w/2,*I[i+1]),(x+w/2,*I[i+1])],m)
    b.face([(x-w/2,y+over,z1-d),(x-w/2,y+over,z1),(x+w/2,y+over,z1),(x+w/2,y+over,z1-d)],m)
    if foot:b.box(x-w/2,x+w/2,y-d,0,z0-.55,z0,m,'n')
    else:b.face([(x-w/2,y-d,z0),(x-w/2,y,z0),(x+w/2,y,z0),(x+w/2,y-d,z0)],m)
    if LV>0:
        n=int((z1-r-z0)/.95)
        for k in range(n+1):z=z0+.02+(z1-r-z0-.06)*k/max(1,n);b.box(x-w/2-.03,x+w/2+.03,y-d-.03,y+.01,z,z+.035,'sc_steel','n')
        for z in(z0+1.2,z1-1.6):
            for e in(-1,1):b.box(x+e*(w/2+.02)-.02,x+e*(w/2+.02)+.02,y,0,z,z+.05,'sc_steel','n')
def roofduct(b,P,z,w=.8,h=.6,m='sc_silver',zr=None):
    if LV<0:return
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        b.box(min(x0,x1)-w/2,max(x0,x1)+w/2,min(y0,y1)-w/2,max(y0,y1)+w/2,z,z+h,m)
        if zr is not None:
            n=max(1,round(math.dist((x0,y0),(x1,y1))/(3 if LV>0 else 7)))
            for i in range(n+1):x,y=x0+(x1-x0)*i/n,y0+(y1-y0)*i/n;b.box(x-.05,x+.05,y-.05,y+.05,zr-.05,z,'sc_steel','b')
def rw(b,x0,x1,z0,z1,d,m,mb=None,trim=None):
    """blind recessed panel"""
    if LV<0:q4(b,x0,x1,z0,z1,0,m);return
    reveal(b,x0,x1,z0,z1,d,m);q4(b,x0,x1,z0,z1,d,mb or m)
def letters(b,t,x0,p,y,z,h,m,f,dep=.05):
    """single characters at pitch p starting with the centre x0; middle distance: only their front faces"""
    if LV<0:return
    org=b.face
    if LV<1:b.face=lambda pts,*a,**k:org(pts,*a,**k) if max(q[1] for q in pts)-min(q[1] for q in pts)<1e-4 and abs(pts[0][1]-(y-dep))<1e-3 else None
    for i,c in enumerate(t):text(b,c,x0+p*i,y,z,h,m,f,dep)
    if LV<1:del b.face
# ------------------------------------------------------------------ 澜园: 照澜院购物中心, three storeys
def lanyuan(s):
    b,rng=s.b,s.rng;T='sc_lan';x0,x1,y0,y1=-19.8,25.1,-22.5,17.8;xt=11.8;H=14.2;HT=14.5;Z2,Z3=(6.1,8.35),(10.2,12.7);xe_=20.0;xw,yw=-16.9,-14.6
    big=wn((.2,.4,.6,.8),(.25,.5,.75),'sc_dark',.2,'sc_white',.06,'glass',blind=None);shop=wn((.25,.5,.75),(.72,),'sc_dark',.25,'sc_dark',.07,'glass_b')
    def bays(b,L,n,ground,skip2=(),m0=.62,m1=.62):
        w=L/n;ops=[]
        for i in range(n):
            a=w*i+(m0 if i==0 else .62);c=w*(i+1)-(m1 if i==n-1 else .62)
            for k,Z in enumerate((Z2,Z3)):
                if (i,k) not in skip2:ops.append((a,c,*Z,big))
            g=ground(i,a,c)
            if g:ops+=g
        wl(b,0,L,0,H,T,ops)
        if LV<0:return
        for i in range(n+1):
            x=min(max(w*i,.11),L-.11);b.box(x-.11,x+.11,-.14,0,.3,H-.35,'sc_white','nbt' if LV<1 else 'n')
            if LV>0:b.tube((x+.24 if i<n else x-.24,-.09,.2),(x+.24 if i<n else x-.24,-.09,H-.2),.055,'sc_white',6)
        for z in(Z2[0],Z3[0]):b.box(.22,L-.22,-.07,0,z-.32,z-.02,'sc_white','n')
    # ---- south front, west part: five bays, ducts over the parapet, dark shop canopy, red panels beside the entrance
    with edge(b,(xw,y0),(xt,y0)):
        L=xt-xw
        def g(i,a,c):return [(a,c,.35,3.3,shop)] if i<4 else [(c-3.9,c,.35,2.5,shop)]
        bays(b,L,5,g,m0=.2);w=L/5
        for x,z in((L-1.05,8.9),(L-2.05,8.9),(L-w-.95,5.0),(L-w-1.95,8.7),(L-2*w-1.1,8.5),(L-2*w-2.1,5.0),(L-3*w-1.2,8.7)):ductz(b,x,z,H+1.05,r=1.05)
        if LV>=0:
            b.box(.3,3*w+.8,-1.9,0,3.55,3.75,'sc_canopy','n');b.box(.3,3*w+.8,-1.95,-1.9,3.4,3.85,'sc_canopy','')
            for i in range(4):
                x=L-4.7+i*.98;b.box(x,x+.92,-.06,0,2.62,3.5,'sc_red','n')
            for i,z in((2,4.05),(3,4.05),(1,9.1)):acu(b,w*i+3.1+rng.uniform(-1,1),z)
            if LV>0:
                for k in range(5):b.tube((1+k*4.2,-1.7,3.75),(1+k*4.2,0,4.9),.03,'sc_steel',5)
    # ---- the taller east strip: entrance bay with the curtain wall, blind panels
    with edge(b,(xt,y0),(x1,y0)):
        L=x1-xt;ca,cc=2.25,7.35;ra,rc=7.95,L-.45
        pan=lambda b,a,c,u,v:rw(b,a,c,u,v,.34,T)
        def cw(b,a,c,u,v):
            reveal(b,a,c,u,v,.1,'sc_dark') if LV>=0 else None;curtain(b,a,c,u,v,3,12,.1,'glass_b','sc_dark',.07,.12)
        def ent(b,a,c,u,v):
            q4(b,a,c,u,v,.5,'glass')
            if LV<0:return
            reveal(b,a,c,u,v,.5,'sc_dark');[b.box(x-.05,x+.05,.38,.5,u,v,'sc_dark','nbt') for x in(a+.05,a+.95,a+1.75,(a+c)/2,c-1.75,c-.95,c-.05)];b.box(a,c,.38,.5,2.55,2.7,'sc_dark','n');b.box(a,c,.38,.5,.0,.12,'sc_dark','nb')
            if LV>0:
                for x in(a+1.62,a+1.88,(a+c)/2-.13,(a+c)/2+.13,c-1.62,c-1.88):b.tube((x,.33,.9),(x,.33,1.75),.02,'sc_silver',6);[b.tube((x,.33,z),(x,.5,z),.014,'sc_silver',4) for z in(1.0,1.65)]
        lou=lambda b,a,c,u,v:(q4(b,a,c,u,v,0,'sc_white'),[b.box(a,c,-.03,0,u+.09*k,u+.09*k+.05,'sc_white','n') for k in range(int((v-u)/.09))] if LV>0 else None)
        wl(b,0,L,0,HT,T,[(ca,cc,4.55,13.2,cw),(ca+.1,cc-.1,0,3.7,ent),(ra,rc,.5,4.7,pan),(ra,rc,5.8,10.2,pan),(ra,rc,11.1,13.7,lambda b,a,c,u,v:(rw(b,a,c,u,v,.34,T,'sc_poster'))),(1.0,1.85,1.75,3.2,lou)])
        if LV>=0:
            c0,c1=ca-.35,cc+.35;b.box(c0,c1,-3.4,0,3.78,4.2,'sc_canopy','n');b.box(c0-.05,c1+.05,-3.46,-3.36,3.98,4.26,'sc_canopy','');b.box(c0+.1,c1-.1,-3.3,-.05,3.76,3.79,'sc_steel','nt') 
            letters(b,'照澜院购物中心',c0+.4,.56,-3.25,4.46,.70,'sc_white',XING,.07)
            if LV>0:
                for i in range(7):
                    for e in(-.15,.15):b.box(c0+.42+.56*i+e-.012,c0+.42+.56*i+e+.012,-3.25,-3.225,4.2,4.64,'sc_steel','b')
                for x in(c0+.7,c0+2.2,c1-2.2,c1-.7):
                    for y in(-2.6,-1.1):b.face([(x+.07*math.cos(-t*math.pi/4),y+.07*math.sin(-t*math.pi/4),3.755) for t in range(8)],'sc_white')
            for x in(c0+.55,c1-.75):
                b.lathe([(0,2.72),(.17,2.72),(.32,2.85),(.37,3.02),(.32,3.2),(.17,3.33),(.12,3.33),(0,3.33)],'sc_red',14 if LV>0 else 8,x,-2.95)
                for z in((2.66,2.73),(3.32,3.39)):b.cyl(.16,*z,'sc_gold',x,-2.95,12)
                if LV>0:b.lathe([(.05,2.28),(.07,2.34),(.07,2.665),(.16,2.665)],'sc_gold',8,x,-2.95);b.tube((x,-2.95,3.38),(x,-2.95,3.78),.012,'sc_red',4)
            b.box(ca-.2,cc+.2,-1.6,0,0,.08,'sc_gran','nb')
            for x in(1.5,ca+3.2,L-1.6):   # floodlights on the parapet
                b.box(x-.03,x+.03,-.12,-.06,HT-.3,HT+.7,'sc_white','b');b.box(x-.04,x+.04,-.10,.0,HT-.25,HT-.18,'sc_white','n');b.box(x-.14,x+.14,-.24,.0,HT+.6,HT+1.6,'sc_white','')
    # ---- east front: brick part, glass hall of the escalator, terracotta corner with square holes
    YG0,YG1=-7.0,9.65;XG=26.2;ZG=13.0
    def seg_(cx,w,z0,h,n):
        """segmental arch as points from the right springing over the crown to the left one"""
        r=(w*w+h*h)/(2*h);c=z0+h-r;t0=math.asin((z0-c)/r);return [(cx+r*math.cos(q),c+r*math.sin(q)) for q in[t0+(math.pi-2*t0)*i/n for i in range(n+1)]]
    def round_(b,cx,w,z0,h,d=.2,nl=5,gl='glass_b'):
        """reveal, glass and posts of a round-headed window; returns its outline as a hole"""
        A=seg_(cx,w,z0,h,20 if LV>0 else 8)
        if LV<0:b.fill([(x,-.01,z) for x,z in A],gl);return []
        for (x,z),(u,v) in zip(A,A[1:]):b.face([(x,0,z),(x,d,z),(u,d,v),(u,0,v)][::-1],T)
        b.face([(cx-w,0,z0),(cx+w,0,z0),(cx+w,d,z0),(cx-w,d,z0)],T);b.fill([(x,d,z) for x,z in A],gl);r=(w*w+h*h)/(2*h);c=z0+h-r
        for i in range(1,nl):x=cx-w+2*w*i/nl;b.box(x-.035,x+.035,d-.06,d,z0,c+math.sqrt(max(0,r*r-(x-cx)**2)),'sc_alu','nbt')
        return [[(x,0,z) for x,z in A[::-1]]]
    with edge(b,(x1,y0),(x1,YG0)):
        L=YG0-y0;zs=4.9;p_=.69;o=(L-21*p_)/2;q=.46;ho=round_(b,3.6,2.9,.7,2.5)+round_(b,L-3.9,2.9,.7,2.5)
        b.fill([(0,0,0),(L,0,0),(L,0,zs),(0,0,zs)],T,ho)
        pane=lambda b,a,c,u,v:(q4(b,a,c,u,v,0,'glass_b') if LV<1 else (reveal(b,a,c,u,v,.26,T),q4(b,a,c,u,v,.26,'glass_b'),b.box(a,c,.22,.26,u,u+.04,'sc_dark','n')))
        lo_=(0,0,2,2,3);up_=(2,3,3,5,5)       # first column of every row, counted from the bottom (stepped south end)
        cells=[(o+p_*i+.115,o+p_*i+.115+q,z+.72*j,z+.72*j+.48,pane) for z,S_ in((5.35,lo_),(9.6,up_)) for j in range(5) for i in range(S_[j],21)]
        if LV>=0:wl(b,0,L,zs,HT,T,cells)
        else:q4(b,0,L,zs,HT,0,T);[q4(b,o+p_*2,L-o,z,z+3.2,-.01,'glass') for z in(5.35,9.6)]
        if LV>=0:
            acu(b,L-1.15,4.1);acu(b,L-1.15,3.2);b.box(6.9,8.0,-1.5,-.7,.12,1.75,'acbox','b');b.box(6.8,8.1,-1.6,-.6,0,.12,'sc_granl','b');b.lathe([(.36,1.75),(.36,1.92),(0,1.92)],'grille',10,7.45,-1.1)
            b.tube((L-.12,-.1,.1),(L-.12,-.1,HT-.3),.06,'sc_white',6)
    with edge(b,(x1,YG0),(XG,YG0)):
        W_=XG-x1;wl(b,0,W_,0,5.45,T)
        if LV<0:q4(b,0,W_,5.45,ZG,0,'glass_b')
        else:q4(b,0,W_,5.45,ZG,.05,'glass_b');[b.box(x,x+.06,-.04,.05,5.45,ZG,'sc_alu','nbt') for x in(.0,.52,W_-.06)];[b.box(.06,W_-.06,-.03,.05,z-.03,z+.03,'sc_alu','n') for z in(5.48,6.02,7.15,8.26,9.4,10.49,11.61,12.5,ZG-.03)]
    with b.at(XG,2.1,0,90):        # x = 0 at the foot of the photographer
        a0,a1=YG0-2.1,YG1-2.1;gx=7.07;p=.905;n=18;gl=gx-n*p;dl,dr=gx-2*p,gx;ZR=[1.1,2.67,3.82,4.91,6.02,7.15,8.26,9.40,10.49,11.61,12.5,ZG];za=1.1;sl=.715;xs=1.78;xe=xs-(5.45-za)/sl
        edge_=lambda x:za if x>=xs else min(5.45,za+(xs-x)*sl);zd=.65;AC,AW,AH=-4.72,3.2,2.5
        # tile field under the glass, cut by the slope of the escalator and by the round window (five lights, tile ring)
        ho=round_(b,AC,AW,.83,AH);b.fill([(x,0,z) for x,z in [(a0,0),(dl,0),(dl,za),(xs,za),(xe,5.45),(a0,5.45)]],T,ho);q4(b,dl,dr,0,zd,0,T)
        if LV>0:                     # ring of tiles on edge
            AR=(AW*AW+AH*AH)/(2*AH);AZ=.83+AH-AR;t0=math.asin((.83-AZ)/AR);K=80;f=lambda r,t,y=-.025:(AC+r*math.cos(t),y,AZ+r*math.sin(t))
            for i in range(K):
                q0,q1,tm=[t0+(math.pi-2*t0)*(i+e)/K for e in(0,1,.9)]
                for ra_,rb_ in((AR,AR+.2),(AR+.215,AR+.42)):b.face([f(ra_,q0),f(rb_,q0),f(rb_,tm),f(ra_,tm)],'sc_lanp')
                for r,g_ in((AR,1),(AR+.42,-1)):q=[f(r,q0,0),f(r,q1,0),f(r,q1,-.024),f(r,q0,-.024)];b.face(q if g_>0 else q[::-1],'sc_lanp')
                b.face([f(AR,q0,-.024),f(AR+.42,q0,-.024),f(AR+.42,q1,-.024),f(AR,q1,-.024)],'sc_wjoint')
        # glass
        yg=.06;P=[(xe,5.45),(xs,za),(dl,za),(dl,3.67),(dr,3.67),(dr,ZG),(a0,ZG),(a0,5.45)];b.fill([(x,yg,z) for x,z in P],'glass_b')
        if LV>0:
            for x in(-7.2,-2.6,2.05,4.35):b.fill([(x,yg-.004,max(1.15,edge_(x)+.08)),(x+.34,yg-.004,max(1.15,edge_(x+.34)+.08)),(x+.34,yg-.004,ZG-.4),(x,yg-.004,ZG-.4)],'sc_seen')
            H_=lambda e:[(xe+.2,5.45+e+.05),(xs-.1+.9,za+.0+e),(xs+2.7,za+e-.1)]
            for e,w_,m_ in((1.02,.07,'sc_blackm'),(.62,.34,'sc_seen2')):
                Q=H_(e);U=[(x,z+w_) for x,z in Q]
                for (x,z),(u,v),(u2,v2),(x2,z2) in zip(Q,Q[1:],U[1:],U):b.face([(x,yg-.008,z),(u,yg-.008,v),(u2,yg-.008,v2),(x2,yg-.008,z2)],m_)
        if LV>=0:
            bar=lambda u,v,z0,z1:b.box(u,v,-.05,yg,z0,z1,'sc_alu','n') if LV>0 else q4(b,u,v,z0,z1,yg-.02,'sc_alu')
            for k in range(n+1):
                x=gx-p*k;x=max(x,a0+.03);z=edge_(x) if k>2 else 3.67
                if k==2:z=0+zd
                bar(x-.03,x+.03,z,ZG)
            for z in ZR:
                xl=a0 if z>=5.45 else xs-(z-za)/sl if z>za else xs;xr=dr if z>3.7 else dl
                bar(xl,xr,z-.03,z+.03)
            # sloping sill
            for q in([(xe,-.07,5.41),(xs,-.07,za-.04),(xs,-.07,za+.05),(xe,-.07,5.50)],[(xe,-.07,5.50),(xs,-.07,za+.05),(xs,yg,za+.05),(xe,yg,5.50)],[(xs,-.07,za-.04),(xe,-.07,5.41),(xe,yg,5.41),(xs,yg,za-.04)]):b.face(q,'sc_alu')
            b.box(a0,xe,-.07,yg,5.41,5.50,'sc_alu','n');b.box(xs,dl,-.07,yg,za-.05,za+.04,'sc_alu','n')
        # door with the purple name, glass canopy, steps
        if LV<0:q4(b,dl,dr,zd,3.67,yg,'glass')
        else:
            reveal(b,dl,dr,zd,3.67,.3,T);q4(b,dl,dr,zd,2.86,.3,'glass');b.box(dl,dr,.1,.3,2.86,3.45,'sc_alu','n');q4(b,dl,dr,3.45,3.67,.28,'glass_b')
            for x in(dl+.04,(dl+dr)/2,dr-.04):b.box(x-.035,x+.035,.22,.3,zd,2.86,'sc_alu','nbt')
            q4(b,dl+.95,dr-.1,zd+.05,2.8,.285,'sc_curt')
            letters(b,'澜园',dl+.33,.24,.095,3.02,.25,'sc_purple',HEI,.02);letters(b,'教工餐厅',dl+.86,.24,.095,3.02,.25,'sc_purple',HEI,.02)
            if LV>0:
                for x in((dl+dr)/2-.16,(dl+dr)/2+.16):b.tube((x,.14,.95),(x,.14,2.15),.02,'sc_silver',8);[b.tube((x,.14,z),(x,.28,z),.014,'sc_silver',5) for z in(1.1,2.0)]
                for x in(dl+.25,dr-.1):b.box(x-.03,x+.03,-1.15,.0,3.78,3.88,'sc_alu','n');b.box(x-.03,x+.03,-.55,.0,3.66,3.78,'sc_alu','n')
            b.box(dl-.15,dr+.55,-1.3,.0,3.90,3.925,'glass_b','n');b.box(dl-.15,dr+.55,-1.32,-1.3,3.88,3.94,'sc_alu','')
            steps(b,dl-.45,dr+.45,0,zd,4,'sc_granl',.32,.75);b.box(dl-.0,dr,0,.3,zd-.02,zd,'sc_granl','nb')
            if LV>0:rail(b,(dr+.35,-.3,zd),(dr+.35,-.8,zd),.9,'sc_silver',1,2);rail(b,(dr+.35,-.8,zd),(dr+.35,-1.9,.0),.9,'sc_silver',1.2,2)
        wl(b,dr,a1,0,ZG,T)          # brick pier north of the door
        if LV>0:
            for x,z in((-5.9,3.6),(2.6,3.72)):b.box(x-.17,x+.17,-.32,-.1,z,z+.2,'sc_dark','');b.box(x-.03,x+.03,-.12,.06,z+.05,z+.1,'sc_dark','')
    with edge(b,(XG,YG1),(23.0,YG1)):wl(b,0,XG-23.0,0,ZG,T)
    with edge(b,(23.0,YG1),(xe_,YG1)):wl(b,0,23.0-xe_,0,HT,T)
    flat_=[(23.0,YG0),(XG,YG0),(XG,YG1),(23.0,YG1)];top(b,23.0,XG,YG0,YG1,ZG,'roof_mid');b.sweep(flat_,[(0,ZG-.12),(.08,ZG-.12),(.08,ZG+.22),(-.2,ZG+.22),(-.2,ZG)],'sc_alu',False)
    with edge(b,(23.0,YG0),(23.0,YG1)):q4(b,0,YG1-YG0,ZG,HT,0,T)
    with edge(b,(x1,YG0),(23.0,YG0)):q4(b,0,x1-23.0,ZG,HT,0,T)
    # north-east block, terracotta: barred window, two fields of square windows, round window with blue panes (street view 2013, photograph 2020)
    TC='sc_terra';band=lambda n,fr='sc_frame',m_=T:(lambda b,a,c,u,v:(q4(b,a,c,u,v,0,'glass') if LV<0 else (reveal(b,a,c,u,v,.16,m_),curtain(b,a,c,u,v,n,4,.16,'glass_b',fr,.055,.06),[b.box(p,q,-.09,0,r,w_,'sc_soff','n') for p,q,r,w_ in((a-.1,c+.1,u-.12,u),(a-.1,c+.1,v,v+.1),(a-.1,a,u,v),(c,c+.1,u,v))])))
    with edge(b,(xe_,YG1),(xe_,y1)):
        L=y1-YG1;zs=4.4;ho=round_(b,L-3.1,2.3,1.35,2.15,.25,5,'sc_bpane');b.fill([(0,0,0),(L,0,0),(L,0,zs),(0,0,zs)],TC,ho)
        pn=lambda b,a,c,u,v:(q4(b,a,c,u,v,0,'glass_b') if LV<1 else (reveal(b,a,c,u,v,.3,'sc_terrad'),q4(b,a,c,u,v,.3,'glass_b'),b.box(a,c,.26,.3,u,u+.04,'sc_dark','n')))
        wl(b,0,L,zs,HT,TC,[(L-.7-.76*(k+1)+.12,L-.7-.76*k-.12,z+.72*j,z+.72*j+.49,pn) for z,n in((5.4,4),(9.55,5)) for j in range(n) for k in range(6)]+[(.7,2.2,6.4,9.6,wn((.25,.5,.75),(.17,.33,.5,.67,.83),'sc_white',.16,TC,.05,'glass'))] if LV>=0 else ())
        if LV>=0:
            b.tube((.3,-.1,.1),(.3,-.1,HT-.3),.06,'sc_white',6);acu(b,L-3.9,4.25);acu(b,L-2.8,4.35);b.box(L-4.1,L-2.0,-1.35,-.7,0,.28,'sc_granl','b');acu(b,L-3.55,.33,-.68);acu(b,L-2.55,.33,-.68)
    # ---- north front (照澜院商业街): long window bands in pale metal frames, a downpipe between two bands, shops behind a raised terrace (Baidu street view 2013)
    with edge(b,(xe_,y1),(x0,y1)):
        L=xe_-x0;B_=[(8.9,16.4),(17.2,24.5),(25.2,32.2)];sm=(33.6,35.0);D_=6.4
        wl(b,0,D_,0,HT,TC,[(.8,5.6,Z3[0]-.3,Z3[1]+.05,band(5,m_=TC)),(.9,5.5,1.95,3.75,shop)])
        ops=[(a,c,*Z,band(7)) for a,c in B_ for Z in(Z2,Z3)]+[(*sm,*Z,band(2)) for Z in(Z2,Z3)]+[(a,c,1.95,3.75,shop) for a,c in B_]+[(36.2,38.6,Z3[0]+.3,Z3[1]-.3,band(3)),(36.2,38.6,Z2[0]+.2,Z2[1]-.2,band(3))]
        wl(b,D_,xe_-xt,0,HT,T,[o for o in ops if o[1]<=xe_-xt]);wl(b,xe_-xt,L,0,H,T,[o for o in ops if o[0]>=xe_-xt])
        if LV>=0:
            for (a,c),m_ in zip(B_,('sc_blue','sc_white','sc_white')):b.box(a+.05,c-.05,-.16,0,4.35,5.6,m_,'n')
            for x in(8.35,16.8,24.85,32.7):b.tube((x,-.12,1.5 if x<31 else .1),(x,-.12,H-.3),.075,'sc_steel',6)
            # terrace with its brick parapet, white rail at the east end, canopy with lanterns
            b.box(.0,31.6,-2.3,0,0,1.5,T,'nb');b.box(.0,31.6,-2.36,-2.12,1.5,2.05,T,'b') if LV<1 else (b.box(6.1,31.6,-2.3,-2.06,1.5,2.2,T,'b'),b.box(6.0,31.7,-2.36,-2.0,2.2,2.28,'sc_soff',''))
            b.box(.3,6.3,-2.1,0,4.35,4.55,'sc_steel','n');b.box(.5,6.1,-.14,0,3.78,4.35,'sc_poster','nt')
            if LV>0:
                rail(b,(.1,-2.2,1.5),(6.0,-2.2,1.5),.95,'sc_white',1.3,4);rail(b,(.1,-2.2,1.5),(.1,-.05,1.5),.95,'sc_white',1.1,4)
                for x in(1.0,3.3,5.6):b.lathe([(.1,3.55),(.3,3.68),(.38,3.88),(.3,4.08),(.1,4.2),(0,4.2)],'sc_red',10,x,-1.75);b.tube((x,-1.75,4.2),(x,-1.75,4.36),.012,'sc_red',4)
            steps(b,31.6,33.4,-.4,1.5,9,'sc_granl',.3,1.9,skip='nb') if LV>0 else None
            [acu(b,x,z) for x,z in((34.3,4.4),(37.4,4.4),(35.6,8.9))]
    # west front: the north part stands 3 m further out with separate windows, the south part is glazed in bands round the corner
    w4=wn((.25,.5,.75),(.25,.5,.75),'sc_dark',.18,T,.055,'glass')
    with edge(b,(x0,y1),(x0,yw)):
        L=y1-yw;wl(b,0,L,0,H,T,[(L-2.6-4.2*k-2.3,L-2.6-4.2*k,z,z+2.05,w4) for k in range(6) for z in(Z2[0]+.05,Z3[0]+.2)]+[(L-4.9-4.2*k,L-2.6-4.2*k,1.0,2.9,w4) for k in range(1,6)]);LV>0 and [acu(b,L-1.2-4.2*k,Z2[0]+.6) for k in(0,2,3)]
        if LV>=0:b.box(L-5.6,L-.2,-1.3,0,3.5,3.62,'sc_red','n')
    with edge(b,(x0,yw),(xw,yw)):wl(b,0,xw-x0,0,H,T)
    with edge(b,(xw,yw),(xw,y0)):
        L=yw-y0;wl(b,0,L,0,H,T,[(.45,L-.2,*Z,big) for Z in(Z2,Z3)]+[(1.6,L-.6,.9,3.2,big)])
        if LV>=0:
            for z in(3.55,Z2[0]-.02,Z2[1]+.22,Z3[0]-.02,Z3[1]+.22):b.box(0,L+.3,-.32,0,z-.2,z,'sc_soff','n')
            ductz(b,2.2,Z2[1]-.4,H+.5,.95,.7,-.34,'sc_rust')
    # ---- roofs: plant on the west part, ridged skylights on the white east strip (satellite)
    PW=[(xw,y0),(xt,y0),(xt,y1),(x0,y1),(x0,yw),(xw,yw)];zr=H-1.0;b.fill([(x,y,zr) for x,y in PW],'roof_dark')
    for p,q in(((xw,y0),(xt,y0)),((xt,y1),(x0,y1)),((x0,y1),(x0,yw)),((x0,yw),(xw,yw)),((xw,yw),(xw,y0))):
        with edge(b,p,q):L=math.dist(p,q);b.box(-.06,L+.06,-.06,.24,H,H+.12,'sc_white','')
        with edge(b,q,p):L=math.dist(p,q);q4(b,0,L,zr,H,-.24,'roof_mid')
    with edge(b,(xt,y1),(xt,y0)):q4(b,0,y1-y0,zr,HT+.12,0,T)
    PE=[(xt,y0),(x1,y0),(x1,YG0),(23.0,YG0),(23.0,YG1),(xe_,YG1),(xe_,y1),(xt,y1)];ze=HT-.7;b.fill([(x,y,ze) for x,y in PE],'sc_roofw');b.sweep(PE,[(0,HT),(.08,HT),(.08,HT+.14),(-.26,HT+.14),(-.26,ze)],'sc_white',True)
    if LV>=0:
        for k in range(6):
            yc=-17.4+4.06*k;a,c=xt+.5,xt+9.9;zz=ze+.55;h=1.1;d=1.45
            b.box(a,c,yc-d,yc+d,ze,zz,'sc_white','bt')
            for e in(-1,1):f=[(a,yc+e*d,zz),(c,yc+e*d,zz),(c-.8,yc,zz+h),(a+.8,yc,zz+h)];b.face(f if e<0 else f[::-1],'glass_b')
            for x,u in((a,a+.8),(c,c-.8)):f=[(x,yc-d,zz),(x,yc+d,zz),(u,yc,zz+h)];b.face(f if x==c else f[::-1],'glass_b')
            if LV>0:
                for i in range(1,6):
                    x=a+.8+(c-a-1.6)*i/6
                    for e in(-1,1):b.tube((x,yc+e*d,zz+.01),(x,yc,zz+h+.01),.03,'sc_alu',4)
                b.tube((a+.8,yc,zz+h),(c-.8,yc,zz+h),.045,'sc_alu',5)
        for i,x in enumerate((-13.5,-9.5,-5.4,-1.5,2.7)):roofduct(b,[(x,y0+2.4),(x,y0+11),(x+1.8,y0+11)],zr+.75,.9,.65,zr=zr);roofduct(b,[(x+.8,1.5),(x+.8,y1-3.2)],zr+.8,.8,.6,zr=zr)
        for x,y in((-17,-4),(-15.5,3),(-6,-7),(-1,-6),(4,-7),(8.5,-3),(8.5,5),(-10,-7.5)):s.ac(x,y,zr,3,'x')
        b.cyl(1.0,zr-.05,zr+2.0,'sc_white',-9.3,-1.6,16 if LV>0 else 8);b.box(-18.6,-13.6,-13.5,-7.5,zr-.02,zr+2.4,'render_grey','b');b.box(-18.7,-13.5,-13.6,-7.4,zr+2.4,zr+2.55,'sc_white','')
        b.box(5,11,-3.0,1.6,zr-.02,zr+2.2,'sc_white','b');s.clutter(R(x0+1,xt-1,y0+1,y1-1),zr+.3,8)
PLAIN.update(sc_frame=_h('6F7678',.4,.35),sc_rust=_h('8A5A3A',.75),sc_bpane=((.012,.045,.16),.15,.1),sc_seen=_h('3B474C',.3),sc_seen2=_h('313E43',.3),sc_lanp=_h('A85A42',.55),sc_wjoint=_h('C4A894',.9))
# ------------------------------------------------------------------ 南园
def nanyuan(s):
    b,rng=s.b,s.rng;T='sc_nan';x0,x1,y0,y1=-10.9,13.6,-20.6,13.6;H=7.13;ys=y0+.8;yw=-1.95;yb=11.9;HS=4.3
    main=[(5.2,yw),(x1,yw),(x1,y1),(5.2,y1),(5.2,yb),(x0,yb),(x0,3.4),(5.2,3.4)]     # two storeys: only the north part of the street front, and the north block set back behind its end wall (street view 2013, satellite)
    # window: fixed light, pair of casements, fixed light; one white rendered surround takes two windows
    cas=wn((.5,),(.262,.70),'sc_brown',.13,'sc_white',.06,'glass',vz=((.262,.70),))
    def sur(xs,w,z,h,l,r,u,d,pr=.035):
        """opening of the surround, filled by it: windows xs (left edges) of width w"""
        a,c,z0,z1=xs[0]-l,xs[-1]+w+r,z-d,z+h+u
        def f(b,a,c,z0,z1):
            with b.at(0,-pr if LV>=0 else 0):wl(b,a,c,z0,z1,'sc_white',[(x,x+w,z,z+h,cas) for x in xs])
            if LV>=0:
                for q in([(a,0,z0),(a,-pr,z0),(a,-pr,z1),(a,0,z1)],[(c,-pr,z0),(c,0,z0),(c,0,z1),(c,-pr,z1)],[(a,-pr,z1),(c,-pr,z1),(c,0,z1),(a,0,z1)],[(a,0,z0),(c,0,z0),(c,-pr,z0),(a,-pr,z0)]):b.face(q,'sc_white')
                if LV>0:
                    for x in xs:           # casements stand proud of the fixed lights
                        for k in(0,1):u0=x+.07+k*(w-.14)/2+.015;u1=u0+(w-.14)/2-.03;v0,v1=z+h*.262+.03,z+h*.70-.03;[b.box(p,q,.05,.10,v,t,'sc_brown','') for p,q,v,t in((u0,u0+.03,v0,v1),(u1-.03,u1,v0,v1),(u0+.03,u1-.03,v0,v0+.03),(u0+.03,u1-.03,v1-.03,v1))]
        return (a,c,z0,z1,f)
    up=lambda x:sur([x-3.21,x-1.17],1.14,4.92,1.70,.12,.08,.21,.27)              # x: right edge of the surround
    lo=lambda x:sur([x-3.17,x-1.27],1.14,1.45,1.42,.13,.13,.17,.16)
    one=lambda a,c,z,h,u=.2,d=.26:sur([a+.12],c-a-.24,z,h,.12,.12,u,d)
    def portal(F,dz):
        """white portal, brown aluminium doors, gold characters each on its own small frame; dz lowers the head"""
        a,c=F-1.22,F+1.09;yp=-.45;h0,h1=3.42+dz,3.78+dz
        b.box(a-.28,a,yp,0,0,h1,'sc_plast','nbt');b.box(c,c+.29,yp,0,0,h1,'sc_plast','nbt');b.box(a-.28,c+.29,yp,0,h0,h1,'sc_plast','n');q4(b,a,c,.62,h0,-.18,'glass')
        if LV<0:return
        fr=lambda u,v,z0,z1,d=.07:b.box(u,v,-.18-d,-.18,z0,z1,'sc_brown','n')
        for x,w in((a+.05,.1),(a+.38,.12),(F-.05,.13),(c-.36,.12),(c-.05,.1)):fr(x-w/2,x+w/2,.62,2.72 if abs(x-F+.05)<.01 else h0)
        for z,w in((.70,.16),(2.76,.12),(h0-.05,.10)):fr(a,c,z-w/2,z+w/2,.06)
        fr(a+.38,c-.36,1.58,1.68,.065);q4(b,a+.5,c-.48,2.83,h0-.12,-.19,'sc_curt')
        if LV>0:
            for x in(F-.2,F+.1):b.box(x-.02,x+.02,-.31,-.25,1.35,1.95,'sc_brown','n')
        for k in range(3):b.box(F-1.32-.27*k,F+1.3+.3*k,yp-.28-.33*k,yp if k else 0,.205*(2-k),.205*(3-k),'sc_gran','nb')
        b.box(a,c,yp,0,.0,.41,'sc_gran','nbt')
        if dz:letters(b,'南园',F-.78,1.5,-.0,h1+.08,.52,'sc_gold',XING,.05);return
        letters(b,'南园',F-.75,1.38,yp+.2,4.06,.66,'sc_gold',XING,.05)
        if LV>0:
            for x in(F-.75,F+.63):
                for e in(-.25,.25):b.box(x+e-.01,x+e+.01,yp+.2,yp+.22,4.03,4.65,'sc_steel','')
                for z in(4.04,4.64):b.box(x-.25,x+.25,yp+.2,yp+.22,z-.01,z+.01,'sc_steel','')
                b.box(x-.05,x-.02,yp+.2,yp+.22,3.78,4.05,'sc_steel','b');b.box(x+.03,x+.06,yp+.2,yp+.22,3.78,4.05,'sc_steel','b')
    F=9.97-yw         # foot of the photographer, in front of the north door, from the south corner of the two-storey wing
    for i,(p,r,L) in enumerate(edges(main)):
        with edge(b,p,r):
            ops=[]
            if i==1:
                ops=[up(F+.49-4.27*k) for k in range(3)]+[one(F+1.60,F+2.83,4.92,1.70,.21,.27),one(F-2.95,F-1.57,1.45,1.42,.17,.16),one(F+1.52,F+2.90,1.45,1.42,.17,.16)]+[lo(F+.49-4.27*k) for k in(1,2)]
                ops.append((F-1.22,F+1.09,.62,3.42,None))
            elif i==4:ops=[up(3.9),up(8.0)]+[one(a,a+1.38,4.92,1.70,.21,.27) for a in(9.2,11.5,13.8)]+[lo(3.9)]+[one(a,a+1.38,1.45,1.42,.17,.16) for a in(5.0,7.1,9.2,11.5,13.8)]
            elif i==6:ops=[up(4.1+4.0*k) for k in range(4)]
            elif i==7:ops=[up(L/2+1.65)]
            wl(b,0,L,0,H,T,ops)
            if LV>=0 and i==1:b.box(0,.33,-.14,0,0,H,T,'nbt'),b.box(L-.33,L,-.14,0,0,H,T,'nbt')
            if LV>0 and i==0:      # two steel ladders on the red end wall, above the low roof
                for x in(3.3,7.3):
                    for e in(-.22,.22):b.box(x+e-.025,x+e+.025,-.2,-.15,HS+.5,H+.9,'sc_steel','')
                    for k in range(10):b.box(x-.2,x+.2,-.19,-.16,HS+.65+.3*k,HS+.68+.3*k,'sc_steel','')
                    [b.box(x+e-.02,x+e+.02,-.15,0,z,z+.04,'sc_steel','n') for e in(-.22,.22) for z in(HS+.8,H-.4)]
            if LV>=0 and i in(1,4):b.tube((.2 if i==1 else L-.2,-.2 if i==1 else -.1,.05),(.2 if i==1 else L-.2,-.2 if i==1 else -.1,H),.055,'sc_cream',6)
            if i==1:portal(F,0.)
            if i==1 and LV>=0:b.prism([(F-3.15,-.0),(F-3.15,-1.0),(F-2.95,-1.3),(F-2.6,-1.42),(F-1.62,-1.42),(F-1.62,-1.28),(F-2.55,-1.28),(F-2.86,-1.18),(F-3.01,-.95),(F-3.01,-.0)],0,.82,'sc_cream',True,False);b.fill([(F-3.01,-.95,.7),(F-2.86,-1.18,.7),(F-2.55,-1.28,.7),(F-1.62,-1.28,.7),(F-1.62,0,.7),(F-3.01,0,.7)],'sc_soil')      # cream planter left of the door
            if i==1 and LV>0:
                for x,z in((F+1.26,3.62),(L-.2,4.0)):b.box(x-.17,x+.17,-.59 if x<L-1 else -.42,-.45 if x<L-1 else -.14,z,z+.24,'sc_dark','')
                b.box(F-3.52,F-3.48,-.04,0,2.75,4.0,'sc_soff','n');b.box(F-3.58,F-3.42,-.09,0,2.65,2.8,'sc_soff','n');b.box(F-3.56,F-3.44,-.34,0,4.05,4.17,'sc_white','')   # camera on its conduit
    # ---- one-storey hall south of the wing: two large dark windows, pale concrete edge, second portal with the same gold name (street view 2013)
    def big_(b,a,c,z0,z1):
        if LV<0:q4(b,a,c,z0,z1,0,'glass_b');return
        reveal(b,a,c,z0,z1,.16,'sc_dgreen');q4(b,a,c,z0,z1,.16,'glass_b');w=c-a;bx=lambda u,v,s_,e:b.box(u,v,.08,.16,s_,e,'sc_dgreen','n')
        for u,v in((a,a+.08),(c-.08,c),(a+.2*w-.04,a+.2*w+.04),(a+.82*w-.04,a+.82*w+.04)):bx(u,v,z0,z1)
        for z in(z0+.04,z1-.04,2.84):bx(a+.08,c-.08,z-.04,z+.04)
    G=-14.3-ys;HL=[(5.2,ys),(x1,ys),(x1,yw),(5.2,yw)]
    with edge(b,(x1,ys),(x1,yw)):
        L=yw-ys;wl(b,0,L,0,HS,T,[(-9.2-ys,-6.35-ys,.85,3.6,big_),(-5.9-ys,-3.05-ys,.85,3.6,big_),(G-1.22,G+1.09,.62,3.24,None)]);portal(G,-.18)
        if LV>=0:
            b.tube((L-.35,-.1,.05),(L-.35,-.1,HS),.055,'sc_cream',6);[b.box(u-ys,v-ys,-.1,0,.77,.85,'sc_soff','n') for u,v in((-9.3,-6.25),(-6.0,-2.95))]
    with edge(b,(5.2,ys),(x1,ys)):wl(b,0,x1-5.2,0,HS,T,[(1.0,3.9,.85,3.6,big_),(4.6,7.5,.85,3.6,big_)])
    with edge(b,(5.2,yw),(5.2,ys)):q4(b,0,yw-ys,0,HS,0,T)
    E_=[(5.2,yw),(5.2,ys),(x1,ys),(x1,yw)]
    for o0,o1,z0,z1,m_ in((0,.42,HS,HS,'sc_soff'),(.42,.42,HS,HS+.42,'sc_conc')):b.sweep(E_,[(o0,z0),(o1,z1)],m_,False)
    b.fill([(5.2-.42,yw,HS+.42),(5.2-.42,ys-.42,HS+.42),(x1+.42,ys-.42,HS+.42),(x1+.42,yw,HS+.42)],'sc_felt')
    b.face([(x1+.42,yw,HS),(x1+.42,yw,HS+.42),(x1,yw,HS+.42),(x1,yw,HS)],'sc_conc')
    # ---- chimneys on the south edge of the wing, white penthouse with a thin blue lean-to roof behind the corner one
    if LV>=0:
        for x in(8.4,12.9):
            b.box(x-.42,x+.42,yw+.1,yw+.94,H+.3,H+2.1,'sc_chim','b');b.box(x-.56,x+.56,yw-.04,yw+1.08,H+2.1,H+2.26,'sc_soff','');b.box(x-.3,x+.3,yw+.22,yw+.82,H+2.26,H+2.42,'sc_dark','b')
        u0,u1,v0,v1=8.5,10.9,-.7,3.0;za,zb_=H+1.75,H+2.15;b.box(u0,u1,v0,v1,H+.33,za,'sc_white','bt')
        A_=[(u0-.3,v0-.25,za+.0),(u1+.3,v0-.25,za+.0),(u1+.3,v1+.25,zb_),(u0-.3,v1+.25,zb_)];b.face([(x,y,z+.04) for x,y,z in A_],'sc_blue');b.face(A_[::-1],'sc_alu')
        for q in((0,1),(1,2),(2,3),(3,0)):p_,r_=A_[q[0]],A_[q[1]];b.face([p_,r_,(r_[0],r_[1],r_[2]+.04),(p_[0],p_[1],p_[2]+.04)],'sc_alu')
        zz=lambda y:za+(zb_-za)*(y-v0+.25)/(v1-v0+.5)
        b.face([(u1,v0,za),(u1,v1,za),(u1,v1,zz(v1)),(u1,v0,zz(v0))],'sc_white');b.face([(u0,v1,za),(u0,v0,za),(u0,v0,zz(v0)),(u0,v1,zz(v1))],'sc_white');b.face([(u1,v1,za),(u0,v1,za),(u0,v1,zz(v1)),(u1,v1,zz(v1))],'sc_white');b.face([(u0,v0,za),(u1,v0,za),(u1,v0,zz(v0)),(u0,v0,zz(v0))],'sc_white')
    # overhanging roof slab: grey sloping soffit, fascia wrapped in black felt
    b.sweep(main,[(0,H),(.56,H+.17)],'sc_soff',True);b.sweep(main,[(.56,H+.17),(.58,H+.17),(.58,H+.42),(.40,H+.45),(0,H+.34)],'sc_felt',True);b.fill([(x,y,H+.34) for x,y in main],'sc_felt')
    zr=H+.36
    if LV>=0:   # three white smoke domes on the north block, condensers (satellite)
        for i in range(3):b.push(Matrix.Translation((-.1+i*3.25,8.4,zr-.05))@Matrix.Diagonal((1.05,2.5,1,1)));b.lathe([(1,0),(.95,.5),(.75,.85),(.4,1.05),(0,1.12)],'sc_white',14 if LV>0 else 8);b.pop()
        top(b,x0+.6,-1.9,4.2,11.2,zr,'roof_mid')
        for x,y in((-5,9),(9.6,8)):s.ac(x,y,zr+.01,2)
        s.ac(9.4,-12,HS+.43,2)
    # low kitchens in the yard and the strip in the west: no photograph
    kit_=wn((.5,),(.7,),'sc_brown',.12,'sc_white',.05,'glass',sill='sc_white')
    for (a,c,u,v,h,m,rm,sk) in((-7.6,5.2,-8.0,3.4,3.9,T,'sc_felt',(1,2)),(-2.6,5.2,-19.6,-8.0,3.7,T,'sc_roofw',(1,2))):
        P=R(a,c,u,v)
        for i,(p,r,L) in enumerate(edges(P)):
            if i in sk and not(m!=T):continue
            with edge(b,p,r):n=max(1,int(L/3.4));w=L/n;wl(b,0,L,0,h,m,[] if i in sk else [(w*k+w/2-.7,w*k+w/2+.7,1.1,2.5,kit_) for k in range(n)])
        b.fill([(x,y,h) for x,y in P],rm);b.sweep(P,[(0,h-.14),(.2,h-.1),(.2,h+.1),(-.2,h+.1),(-.2,h)],'sc_soff',True)
    P=R(-16.0,x0,4.2,yb-.25);sm=wn((.5,),(),'sc_brown',.14,'sc_soff',.05,'glass',sill='sc_soff');HW=5.9       # darker brick block at the north-west corner, about 1.2 m lower (street view 2013, satellite)
    for i,(p,r,L) in enumerate(edges(P)):
        if i==1:continue
        with edge(b,p,r):
            wl(b,0,L,0,HW,'sc_nand',[(1.0,2.0,4.0,4.9,sm),(2.7,3.7,4.0,4.9,sm),(3.2,4.4,1.3,2.6,sm),(1.0,2.0,.05,2.3,lambda b,a,c,u,v:(reveal(b,a,c,u,v,.12,'sc_soff'),q4(b,a,c,u,v,.12,'sc_brown')))] if i==2 else [(L*k-.6,L*k+.6,z,z+1.0,sm) for k in(.3,.7) for z in(1.4,4.0)])
    b.fill([(x,y,HW-.0) for x,y in P],'sc_felt');b.sweep(P,[(0,HW-.14),(.18,HW-.1),(.18,HW+.14),(-.2,HW+.14),(-.2,HW)],'sc_soff',True)
    b.box(x0-.16,x0+.16,yb-.25,yb+.42,0,H-.0,T,'b')
    if LV>=0:
        for x,y,w,d,h in((-5,-1,3.2,1.6,1.1),(1,1.2,2.2,3.2,1.5),(3.2,-4,2,2,1.2),(-1,-6,4.5,1.2,.9)):b.box(x-w/2,x+w/2,y-d/2,y+d/2,3.88,3.92+h,'sc_silver','b')
        for x in(-.4,3.0):b.box(x-1.9,x+1.9,-11.2,-9.4,3.68,4.5,'sc_white','b')
        b.box(1.6,2.3,.6,1.3,5.35,8.6,'sc_silver','b')
        # food lockers under a blue roof beside the door (left as in the photograph of 2020)
        with b.at(x1,yw,0,90):
            a,c=F+1.88,F+4.5;y_=-1.55;b.box(a+.05,c-.05,y_,y_+.75,0,.36,'sc_plast','b')
            b.box(a,c,y_-.02,y_+.75,.36,2.02,'sc_teal','b');b.face([(a-.12,y_-.35,2.12),(c+.12,y_-.35,2.12),(c+.12,y_+.95,2.38),(a-.12,y_+.95,2.38)],'sc_lroof');b.box(a-.12,c+.12,y_-.36,y_-.33,2.06,2.14,'sc_alu','');b.face([(a-.12,y_-.35,2.10),(a-.12,y_+.95,2.36),(c+.12,y_+.95,2.36),(c+.12,y_-.35,2.10)],'sc_alu')
            for x in(a+.03,c-.03):b.box(x-.02,x+.02,y_-.30,y_-.26,0,2.12,'sc_alu','b');b.box(x-.02,x+.02,y_+.77,y_+.81,0,2.33,'sc_alu','b')
            w=(c-a-.2)/4
            for i in range(4):
                for j in range(3):
                    u,z=a+.1+w*i,.46+.49*j;b.box(u+.01,u+w-.01,y_-.045,y_-.02,z+.01,z+.47,'sc_lock','n')
                    if LV>0:q4(b,u+.05,u+w-.05,z+.20,z+.43,y_-.047,'glass');q4(b,u+.05,u+w-.05,z+.11,z+.18,y_-.047,'sc_white')
# ------------------------------------------------------------------ 寓园
def yuyuan(s):
    """hall under five barrel vaults running east-west; vestibule under a barrel hood with a glazed prow; one-storey kitchen east of it. The hall stands 4 m west and 2 m south of the OSM outline (satellite)"""
    b,rng=s.b,s.rng;T='sc_tan';hx0,hx1,hy0,hy1=-19.7,-.1,-24.0,14.4;fl=.84;zb=4.50;ze=5.42;Lh=hx1-hx0
    ww=wn((.5,),(.135,.30,.40,.63,.755),'sc_slate',.16,'sc_tan',.07,'glass',vz=((0,.135),(.63,.755)))
    def wall_(L,xs,w,z0=1.38,z1=4.36,skirt=True,joints=True):
        wl(b,0,L,0,zb,T,[(x,x+w,z0,z1,ww) for x in xs]);q4(b,0,L,zb,ze+.1,-.0,'sc_white')
        if LV>=0:b.box(0,L,-.05,0,zb-.1,zb+.02,T,'n')
        if LV>0 and joints:
            X=sorted([0]+[e for x in xs for e in(x,x+w)]+[L])
            for a,c in zip(X[::2],X[1::2]):
                for z in(1.0,1.75,2.5,3.25,4.0):q4(b,a,c,z-.012,z+.012,-.004,'sc_tanj')
    # north front: x = 0 at the east corner of the hall; the photographer's foot is at x = -1.16
    with b.at(hx1,hy1,0,180):
        W=[5.0,7.4,10.05,12.45,15.1,17.5];wall_(Lh,W,1.78);D=16.5;fx=-1.16     # depth from the photographer -> y = depth-16.5
        P=lambda x,d:(x+fx,d-D)
        # ---- steps: plan read off the photograph, nosing by nosing
        BL,BA,BR,BE=(.45,11.75),(2.98,9.35),(5.58,9.35),(8.55,12.0);TL,TA,TR,TE=(1.95-.35,11.75),(3.42,10.85),(4.35,10.80),(6.15,12.4);BL=(-.35,11.95);n=7
        for i in range(n):
            t=i/(n-1);m_=lambda u,v:P(u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t);l,a,r,e=m_(BL,TL),m_(BA,TA),m_(BR,TR),m_(BE,TE);
            Q=[(min(l[0]-.45*(1-t)-.1,-.0),-1.05),l,a,r,e,(e[0]+.0,-1.35)];h0,h1=fl*i/n,fl*(i+1)/n
            for p,q in zip(Q,Q[1:]):b.face([(*p,h0),(*q,h0),(*q,h1),(*p,h1)],'sc_granl')
            b.fill([(*p,h1) for p in Q],'sc_granl')
            if LV>0:b.sweep(Q,[(.0,h1-.035),(.02,h1-.035),(.02,h1),(0,h1)],'sc_gran',False)
        # floor behind the steps and the ramp along the wall
        xr0,xr1=5.0,15.6;top(b,-.0,xr0,-1.36,0,fl,'sc_granl')
        f=[(xr0,-1.35,0),(xr1,-1.35,0),(xr0,-1.35,fl)];b.face(f,'sc_gran');b.face([(xr0,-1.35,fl),(xr1,-1.35,0),(xr1,0,0),(xr0,0,fl)],'sc_granl');b.face([(-.0,-1.36,0),(xr0,-1.36,0),(xr0,-1.36,fl),(-.0,-1.36,fl)],'sc_gran')
        if LV>0:rail(b,(xr0-.0,-1.28,fl),(xr1,-1.28,.0),.95,'sc_dark',1.6,2,.025,.16);rail(b,(xr1,-1.28,0),(xr1+1.2,-1.28,0),.95,'sc_dark',1.2,2,.025,.16);b.tube((4.8,-.12,1.12),(Lh-.2,-.12,1.12),.035,'sc_pipey',6);[b.box(x-.02,x+.02,-.13,0,1.10,1.14,'sc_steel','n') for x in(6.,9.,12.,15.,18.)]
        # ---- vestibule: tan side walls, barrel hood, glazed prow
        vl,vr=P(1.9,0)[0],P(5.28,0)[0];xc=(vl+vr)/2;yv=12.95-D;zp=3.08;hr=1.28;zc=2.95
        for x,sg in((vl,-1),(vr,1)):
            g=[(x,yv,fl-.84),(x,0,fl-.84),(x,0,zp+.1),(x,yv,zp+.1)];b.face(g if sg>0 else g[::-1],T)
        k=20 if LV>0 else 8
        def hood(r,y,a0=0.):return [(xc+r*math.cos(math.pi*i/k),y,zc+r*math.sin(math.pi*i/k)) for i in range(k+1)]
        O,I=hood(hr+.12,yv-.1),hood(hr-.02,yv-.1);OB=hood(hr+.12,0);I2=hood(hr-.02,yv+.16);J=hood(hr-.24,yv+.16);J2=hood(hr-.24,yv+.3)
        for i in range(k):
            b.face([I[i],O[i],O[i+1],I[i+1]],'sc_slate')          # dark rim
            b.face([O[i],OB[i],OB[i+1],O[i+1]],'sc_slate')
            b.face([I[i+1],I2[i+1],I2[i],I[i]],'sc_white')
            if LV>=0:b.face([J[i],I2[i],I2[i+1],J[i+1]],'sc_white');b.face([J[i+1],J2[i+1],J2[i],J[i]],'sc_white')
        b.fill([p for p in(J2 if LV>=0 else I2)],'glass_b')
        A_=P(3.80,11.35);PL=(vl-.02,P(0,12.55)[1]);PR=(vr+.02,P(0,12.40)[1])
        for x,sg,pl in((vl,-1,PL),(vr,1,PR)):          # slot between side wall and glass front, flat strip beside the barrel
            g=[(x,pl[1],fl-.84),(x,yv,fl-.84),(x,yv,zp-.05),(x,pl[1],zp-.05)];b.face(g if sg>0 else g[::-1],'glass_b')
            a,c=sorted((x,xc+sg*(hr+.05)));top(b,a,c,yv+.3,0,zp+.02,'sc_dark')
        roof=[(vl-.12,yv+.3),(vl-.12,PL[1]-.06),(A_[0],A_[1]-.14),(vr+.14,PR[1]-.06),(vr+.14,yv+.3)]
        b.prism(roof,zp-.05,zp+.03,'sc_dark',True,True)
        for p,q,ds in((PL,A_,((.33,.52),(.77,.52))),(A_,PR,((.36,.45),(.74,.45)))):
            L=math.dist(p,q)
            with edge(b,p,q):
                q4(b,0,L,fl,zp-.05,0,'glass_b')
                if LV<0:continue
                b.face([(L,.03,fl),(0,.03,fl),(0,.03,zp-.05),(L,.03,zp-.05)],'glass_b')
                bx=lambda u,v,z0,z1,d=.07:b.box(u,v,-d,.0,z0,z1,'sc_dark','n')
                bx(0,L,fl,fl+.12);bx(0,L,zp-.17,zp-.05)
                E=[.03,L*.17,L*.55,L*.90,L-.03] if p==PL else [.1,L*.18,L*.55,L*.90,L-.03]
                for x in E:bx(x-.035,x+.035,fl+.12,zp-.17)
                q4(b,.05,L-.05,fl+.98,fl+1.12,-.012,'sc_strip');q4(b,.05,L-.05,fl+.92,fl+.98,-.012,'sc_lav')
                if LV>0:     # glazed leaves standing ajar, with full-height black handles
                    for (u,v,t) in((E[1],E[2],-72),(E[2],E[3],-64)) if p==PL else((E[2],E[1],180+24),):
                        w=abs(v-u)-.06
                        with b.at(u,-.08,0,t):
                            for a,c,z0,z1 in((0,.06,fl+.03,zp-.16),(w-.06,w,fl+.03,zp-.16),(.06,w-.06,fl+.03,fl+.13),(.06,w-.06,zp-.26,zp-.16)):b.box(a,c,-.025,.025,z0,z1,'sc_dark','')
                            b.box(.06,w-.06,-.006,.006,fl+.13,zp-.26,'glass_b','');b.tube((w-.03,-.09,fl+.05),(w-.03,-.09,zp-.2),.024,'sc_blackm',6)
                            for z in(fl+.1,zp-.25):b.tube((w-.03,-.09,z),(w-.03,0,z),.02,'sc_blackm',5)
        if LV>=0:
            b.box(A_[0]-.12,A_[0]+.12,A_[1]-.11,A_[1]+.13,fl,zp-.05,'sc_dark','b')
            letters(b,'寓园',xc-.27,.56,yv-.09,3.26,.47,'sc_white',HEI,.07)
            if LV>0:
                b.tube((xc-.72,yv-.11,3.64),(xc+.72,yv-.11,3.64),.012,'sc_steel',4);b.tube((xc,yv-.11,3.64),(xc,yv-.11,zc+hr),.012,'sc_steel',4);b.tube((xc-.72,yv-.11,3.22),(xc+.72,yv-.11,3.22),.012,'sc_steel',4)
            b.box(vl-.78,vl-.0,yv-.35,0,zp-.12,zp+.06,'sc_dark','')    # small dark roof over the side wall
        # ---- planter with the juniper, stone balls along the kerb, ash post
        if LV>=0:
            x,y=P(11.1,13.7);b.lathe([(.85,0),(.85,.36),(.62,.36),(.62,.28),(0,.28)],'sc_granl',20 if LV>0 else 10,x,y);b.lathe([(.60,.285),(0,.285)],'sc_soil',10,x,y)
            for u,d in((-3.75,8.33),(-1.7,8.33),(.35,8.38),(2.39,8.43),(4.39,8.31),(6.34,8.21),(8.4,8.1),(10.4,8.0),*[(-5.8-2.05*k,8.33) for k in range(8)]):
                u,v=P(u,d);b.ball(.27,u,v,.265,'sc_ball',16 if LV>0 else 8)
            u,v=P(3.78,7.95);b.lathe([(.14,0),(.13,.03),(.05,.22),(.05,.98),(0,.98)],'sc_silver',12 if LV>0 else 6,u,v)
    # gable walls with condensers, west and south walls: no photograph, the same bays
    for p,q in(((hx0,hy1),(hx0,hy0)),((hx1,hy0),(hx1,hy1))):
        with edge(b,p,q):
            L=hy1-hy0;wall_(L,[L/5*(i+.5)-1.2 for i in range(5)] if p[0]==hx0 else [],2.4)
            if p[0]==hx1:acu(b,L-.75,3.85);acu(b,L-.8,3.1)
    with edge(b,(hx0,hy0),(hx1,hy0)):wall_(Lh,[1.2,3.6,6.4,8.8,11.6,14.0,16.6],1.78)
    # five sheet-metal vaults with standing seams
    seg=12 if LV>0 else 6 if LV==0 else 3;pv=(hy1-hy0)/5;rz=1.35;ov=.5
    for i in range(5):
        ya,yb=hy0+pv*i,hy0+pv*(i+1);yc=(ya+yb)/2;Rr=(pv*pv/4+rz*rz)/(2*rz);A=math.asin(pv/2/Rr);pt=[(yc+Rr*math.sin(-A+2*A*k/seg),ze+.2+rz-Rr+Rr*math.cos(-A+2*A*k/seg)) for k in range(seg+1)]
        for (u,zu),(v,zv) in zip(pt,pt[1:]):
            b.face([(hx0-ov,u,zu),(hx1+ov,u,zu),(hx1+ov,v,zv),(hx0-ov,v,zv)],'sc_vault',smooth=True)
            if LV>=0:
                for xe,e in((hx1+ov,1),(hx0-ov,-1)):
                    f=[(xe,u,zu-.2),(xe,v,zv-.2),(xe,v,zv),(xe,u,zu)];b.face(f if e>0 else f[::-1],'sc_fascia');xi=xe-e*ov;f=[(xi,u,zu-.2),(xi,v,zv-.2),(xe,v,zv-.2),(xe,u,zu-.2)];b.face(f if e>0 else f[::-1],'sc_white')
        for x,e in((hx1,1),(hx0,-1)):g=[(x,ya,ze-.0)]+[(x,yb,ze-.0)]+[(x,v,zv-(.2 if LV>=0 else 0)) for v,zv in pt[::-1]];g=[q for j,q in enumerate(g) if math.dist(q,g[j-1])>1e-4];b.fill(g if e>0 else g[::-1],'sc_white')
        if LV>0:
            for k in range(int((Lh+2*ov)/.62)+1):
                x=hx0-ov+.03+k*.62
                for (u,zu),(v,zv) in zip(pt,pt[1:]):b.face([(x-.025,u,zu),(x,u,zu+.05),(x,v,zv+.05),(x-.025,v,zv)],'sc_vrib');b.face([(x,u,zu+.05),(x+.025,u,zu),(x+.025,v,zv),(x,v,zv+.05)],'sc_vrib')
    for y,e in((hy1,1),(hy0,-1)):        # eaves
        a,c=(y,y+e*.55) if e>0 else (y+e*.55,y);b.box(hx0-ov,hx1+ov,a,c,ze,ze+.2,'sc_fascia','')
    # kitchen: front range, higher range behind, shiny ducts between them, walled yard in the east
    kx1=9.9;kf=hy1+1.05;K=R(hx1+.0,kx1,3.6,kf);zk=3.2
    win_=wn((.5,),(),'sc_slate',.12,'sc_tan',.06,'glass')
    with edge(b,(kx1,kf),(hx1,kf)):
        L=kx1-hx1;wl(b,0,L,0,zk,T,[(L-5.2,L-3.7,1.35,2.6,win_),(L-7.6,L-6.3,1.35,2.6,win_),(L-9.6,L-8.5,1.35,2.6,win_)])
        if LV>0:         # one light of the window hangs open
            b.push(Matrix.Translation((L-4.45,-.02,2.58))@Matrix.Rotation(math.radians(-24),4,'X'));b.box(-.72,0,-.04,0,-1.18,0,'sc_slate','');q4(b,-.66,-.06,-1.12,-.06,-.045,'glass');b.pop()
    with edge(b,(kx1,3.6),(kx1,kf)):wl(b,0,kf-3.6,0,zk,T,[(1,2.5,1.35,2.6,win_),(4.5,6,1.35,2.6,win_)])
    with edge(b,(hx1,kf),(hx1,hy1)):q4(b,0,kf-hy1,0,zk,0,T)
    b.prism([(hx1-.5,hy1+.0),(kx1+.04,hy1+.0),(kx1+.04,kf+.5),(hx1-.5,kf+.5)],zk,zk+.2,'sc_fascia',True,True);b.prism([(hx1,3.6),(kx1+.04,3.6),(kx1+.04,hy1),(hx1,hy1)],zk,zk+.2,'sc_fascia',True,True)
    zr=zk+.2;KB=(hx1,kx1,-19.2,10.2);zh=4.75
    for p,q in(((KB[1],KB[3]),(KB[0],KB[3])),((KB[0],KB[2]),(KB[1],KB[2])),((KB[1],KB[2]),(KB[1],KB[3]))):
        with edge(b,p,q):
            L=math.dist(p,q);n=max(2,round(L/2.6));w=L/n;zs=0 if p[1]!=KB[3] else 0;wl(b,0,L,zs,zh,T,[(w*k+.55,w*k+w-.55,3.72,4.35,win_) for k in range(n)]+([(w*k+.5,w*k+w-.5,1.3,2.6,win_) for k in range(0,n,2)] if p[1]!=KB[3] else []))
            if LV>=0:[b.box(max(0,w*k-.17),min(L,w*k+.17),-.09,0,zr if p[1]==KB[3] else 0,zh,T,'nbt') for k in range(n+1)]
    KP=R(*KB);b.fill([(x,y,zh) for x,y in KP],'roof_dark');b.sweep(KP,[(0,zh-.06),(.4,zh-.06),(.4,zh+.14),(-.2,zh+.14),(-.2,zh)],'sc_fascia',True)
    if LV>=0:
        for x,y0_,h in((1.4,9.4,.5),(4.3,9.0,.75),(5.35,9.0,.95),(7.7,9.2,.5),(9.0,9.3,.7)):      # ducts climbing out of the low roof onto the high one
            w=.85 if LV>0 else .8;b.box(x-w/2,x+w/2,11.3,12.1,zr-.02,zh+h-.4,'sc_silver','b')
            kk=5 if LV>0 else 2;C=[(12.1-.8*(1-math.cos(math.pi/2*j/kk)),zh+h-.4+.8*math.sin(math.pi/2*j/kk)) for j in range(kk+1)]
            for (y_,z_),(v_,t_) in zip(C,C[1:]):b.face([(x+w/2,y_,z_),(x-w/2,y_,z_),(x-w/2,v_,t_),(x+w/2,v_,t_)],'sc_silver')
            for xx,e in((x+w/2,1),(x-w/2,-1)):g=[(xx,11.3,zh+h-.4)]+[(xx,y_,z_) for y_,z_ in C];b.fill(g if e>0 else g[::-1],'sc_silver')
            b.box(x-w/2,x+w/2,7.4,11.3,zh+h-.35,zh+h+.4,'sc_silver','');b.box(x-w/2-.1,x+w/2+.1,6.0,7.4,zh+.02,zh+h+.5,'sc_silver','b')
            if LV>0:
                for z in(zr+.5,zr+1.3):b.box(x-w/2-.03,x+w/2+.03,11.27,12.13,z,z+.035,'sc_steel','')
                for y_ in(10.6,9.6,8.6):b.box(x-w/2-.03,x+w/2+.03,y_,y_+.035,zh+h-.38,zh+h+.43,'sc_steel','')
        roofduct(b,[(3,4),(3,-12),(8,-12)],zh+.7,.9,.7,zr=zh);roofduct(b,[(9.1,3),(9.1,-17.5)],zh+.7,.8,.6,zr=zh);b.box(4.6,8,-6,-1,zh-.02,zh+1.9,'sc_silver','b');b.box(2,5.5,-18,-15,zh-.02,zh+1.6,'sc_white','b')
        for x,y in((2.2,-3),(6,2.5),(7.4,-15)):s.ac(x-1,y,zh+.1,2)
    BK=R(.4,9.6,-27.,-19.2)        # low block with a blue sheet roof at the back (satellite)
    for i,(p,q,L) in enumerate(edges(BK)):
        if i==2:continue
        with edge(b,p,q):n=max(1,round(L/3.2));w=L/n;wl(b,0,L,0,3.9,T,[(w*(k+.5)-.7,w*(k+.5)+.7,1.2,2.6,win_) for k in range(n)])
    u0,u1,v0,v1=.0,10.,-27.4,-19.3;ym=(v0+v1)/2;b.face([(u0,v0,3.9),(u1,v0,3.9),(u1,ym,4.7),(u0,ym,4.7)],'sc_broof');b.face([(u0,ym,4.7),(u1,ym,4.7),(u1,v1,3.9),(u0,v1,3.9)],'sc_broof')
    b.face([(u1,v0,3.9),(u1,v1,3.9),(u1,ym,4.7)],T);b.face([(u0,v1,3.9),(u0,v0,3.9),(u0,ym,4.7)],T);b.face([(u0,v0,3.9),(u0,v1,3.9),(u1,v1,3.9),(u1,v0,3.9)],'sc_soff')
    # ---- one-storey east wing: tan walls, white band, broad eaves, tall barred windows, wide glazed timber door, three tilted solar-collector frames (street view 2013; outline and south arm: satellite)
    W0,W1,WS,WM,WN=9.95,21.6,-6.5,11.5,18.0;W=[(14.6,WS),(W1,WS),(W1,WN),(W0,WN),(W0,WM),(14.6,WM)];hw=4.75
    bar=wn((.25,.5,.75),(.33,.66),'sc_dgreen',.18,'sc_tan',.05,'glass',sill='sc_soff')
    def bar_(b,a,c,u,v):
        bar(b,a,c,u,v)
        if LV>0:n=int((c-a)/.14);[b.box(a+(c-a)*k/n-.008,a+(c-a)*k/n+.008,-.035,-.02,u+.03,v-.03,'sc_white','') for k in range(1,n)];[b.box(a,c,-.04,-.015,z,z+.025,'sc_white','') for z in(u+.03,(u+v)/2,v-.05)]
    def tdoor(b,a,c,u,v):
        if LV<0:q4(b,a,c,u,v,0,'glass_b');return
        reveal(b,a,c,u,v,.2,T);q4(b,a,c,u,v,.2,'glass_b');n=6;bx=lambda p,q,r,s_:b.box(p,q,.12,.2,r,s_,'sc_wood','n')
        for k in range(n+1):x=a+.05+(c-a-.1)*k/n;bx(x-.05,x+.05,u,v)
        b.box(a+.1,c-.1,.15,.2,u,u+1.0,'sc_wood','n')
        for z in(u+.08,u+1.0,u+2.45,v-.05):bx(a+.1,c-.1,z-.05,z+.05)
    for i,(p,q,L) in enumerate(edges(W)):
        with edge(b,p,q):
            if i==2:ops=[(2.95,4.5,1.25,4.35,bar),(5.1,8.5,.3,3.7,tdoor),(8.8,10.1,1.95,4.35,bar_)]
            elif i==1:n=6;w=L/n;ops=[(w*(k+.5)-.8,w*(k+.5)+.8,1.3,4.35,bar_) for k in range(n)]
            elif i in(0,5):n=round(L/4.2);w=L/n;ops=[(w*(k+.5)-.75,w*(k+.5)+.75,1.3,3.3,bar) for k in range(n)]
            else:ops=[]
            wl(b,0,L,0,hw,T,ops);q4(b,0,L,hw,hw+.42,0,'sc_white')
            if LV>=0:b.box(0,L,-.05,0,hw-.1,hw,T,'n')
            if i==2 and LV>=0:
                b.box(0,L,-.08,0,0,.3,'sc_conc','n');b.box(4.7,8.9,-1.5,-.08,0,.15,'sc_granl','b');b.box(4.9,8.7,-1.2,-.08,.15,.3,'sc_granl','b');b.box(4.7,8.8,-1.1,0,3.84,3.94,'sc_red','n')
                if LV>0:[b.tube((x,-1.05,3.9),(x,-.02,4.55),.015,'sc_steel',4) for x in(4.9,8.6)];b.box(10.5,10.9,-.24,0,1.55,2.1,'sc_post','n');b.box(10.55,10.85,-.25,-.24,1.92,1.96,'sc_dark','n')
    b.sweep(W,[(0,hw+.40),(.6,hw+.42),(.6,hw+.56),(0,hw+.62)],'sc_conc',True);b.fill([(x,y,hw+.62) for x,y in W],'sc_conc')
    if LV>=0:
        zr=hw+.62
        for k in range(3):
            u=W0+.55+3.65*k;v=u+3.3;y0_,y1_=WN-4.6,WN-1.0;g=[(u,y0_,zr+.25),(v,y0_,zr+.25),(v,y1_,zr+1.6),(u,y1_,zr+1.6)];LV<1 and (b.face(g,'sc_solar'),b.face([(x,y,z-.05) for x,y,z in g[::-1]],'sc_solar'))
            if LV>0:[b.tube(g[j],g[(j+1)%4],.035,'sc_white',5) for j in range(4)]       # open rack: the sky shows between the tubes
            if LV>0:
                n=26;[b.tube((u+.04,y0_+(y1_-y0_)*j/n,zr+.25+1.35*j/n),(v-.04,y0_+(y1_-y0_)*j/n,zr+.25+1.35*j/n),.045,'sc_solar',5) for j in range(1,n)]
            if LV>0:[b.box(x-.025,x+.025,y1_-.05,y1_,zr+.1,zr+1.6,'sc_white','') for x in(u+1.1,u+2.2)]
            b.tube((u,y1_,zr+1.72),(v,y1_,zr+1.72),.17,'sc_silver',10 if LV>0 else 6)
            for x in(u+.1,v-.1):b.box(x-.03,x+.03,y1_-.06,y1_,zr-.02,zr+1.56,'sc_steel','b');b.box(x-.03,x+.03,y0_,y0_+.06,zr-.02,zr+.25,'sc_steel','b')
# ------------------------------------------------------------------ 荷园
def _sq(b,x0,x1,z0,z1,y,m):
    """soldier course: brick facing turned upright"""
    k=SIZE[m];b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,[(z0/k,x0/k),(z0/k,x1/k),(z1/k,x1/k),(z1/k,x0/k)])
def _boxwin(b,x0,x1,z0,z1):
    """deep black window box standing proud of the render"""
    if LV<0:q4(b,x0,x1,z0,z1,0,'glass');return
    for a,c,u,v in((x0,x0+.07,z0,z1),(x1-.07,x1,z0,z1),(x0+.07,x1-.07,z0,z0+.07),(x0+.07,x1-.07,z1-.07,z1)):b.box(a,c,-.10,.2,u,v,'sc_blackm','')
    q4(b,x0,x1,z0,z1,.18,'glass');b.box((x0+x1)/2-.03,(x0+x1)/2+.03,.12,.18,z0,z1,'sc_blackm','nbt')
def _bay(b,x0,x1,z0,z1):
    """wide window of the north wing: four lights with a transom, dark box frame"""
    if LV<0:q4(b,x0,x1,z0,z1,0,'glass');return
    w,h=x1-x0,z1-z0
    for a,c,u,v in((x0,x0+.07,z0,z1),(x1-.07,x1,z0,z1),(x0+.07,x1-.07,z0,z0+.07),(x0+.07,x1-.07,z1-.07,z1)):b.box(a,c,-.10,.2,u,v,'sc_blackm','')
    q4(b,x0,x1,z0,z1,.18,'glass')
    for k in(.16,.5,.84):b.box(x0+w*k-.03,x0+w*k+.03,.11,.18,z0+.07,z1-.07,'sc_blackm','nbt')
    b.box(x0+.07,x1-.07,.115,.18,z0+h*.74,z0+h*.74+.06,'sc_blackm','n')
def heyuan(s):
    """two white storeys; east door: black fish-scale screen, grey brick piers, stone moon gate under a steel and glass pergola. x = 0 is the centre of the gate"""
    b,rng=s.b,s.rng;W='sc_whiteh';S='sc_stone';G='sc_hbr';M='sc_fan';K='sc_black';H=8.9;fl=.45;XE,YC=15.8,-11.5;yN=YC+5.6;xN=XE+.52;x0=-19.6;xw=9.0
    Z=((1.3,2.85),(5.4,7.6));reg_=lambda L,p=3.7,w=1.75,z=Z:[(L/n*(k+.5)-w/2,L/n*(k+.5)+w/2,*q,_boxwin) for n in(max(1,round(L/p)),) for k in range(n) for q in z]
    def wall_(p,q,ops=None,h=H,z=0):
        with edge(b,p,q):
            L=math.dist(p,q);wl(b,0,L,z,h,W,reg_(L) if ops is None else ops)
            if z==0 and LV>=0:b.box(0,L,-.03,0,0,.55,'sc_gran','n')
    # ---- white blocks
    wall_((x0,-17.3),(xw,-17.3));wall_((xN,yN),(xN,16.6),[(.45,2.2,*z,_boxwin) for z in Z]+[(a,a+5.1,*z,_bay) for a in(3.0,9.8,16.55) for z in((.95,3.05),(5.4,7.6))]);wall_((xN,16.6),(-4.9,16.6),[(.6,2.5,*z,_boxwin) for z in Z]+[(4.7,5.9,.15,2.6,_boxwin)]+[(8.+3.7*k,9.8+3.7*k,*z,_boxwin) for k in range(4) for z in Z]+[(4.4,6.2,*Z[1],_boxwin)]);wall_((-4.9,16.6),(-4.9,9.3));wall_((-4.9,9.3),(x0,9.3));wall_((x0,9.3),(x0,-17.3))
    wall_((xw,-17.3),(xw,yN),[(3.2,5.0,7.0,8.1,_boxwin),(7.0,8.8,7.0,8.1,_boxwin)],H,5.6);wall_((xw,yN),(xN,yN),[],H,0)
    MP=[(x0,-17.3),(xw,-17.3),(xw,yN),(xN,yN),(xN,16.6),(-4.9,16.6),(-4.9,9.3),(x0,9.3)];zr=H-.6;b.fill([(x,y,zr) for x,y in MP],'roof_mid');b.sweep(MP,[(0,H-.0),(.04,H),(.04,H+.09),(-.24,H+.09),(-.24,zr)],'sc_white',True)
    if LV>=0:       # condensers at the foot of the piers, door canopy at the north end (street view 2013)
        with b.at(xN,yN,0,90):[acu(b,x,z) for x in(8.95,15.72) for z in(.3,.98)];[b.box(x-.04,x+.04,-.1,-.02,.3,H-.3,'sc_white','n') for x in(9.6,16.35)]
        with b.at(xN,16.6,0,180):b.box(4.4,6.2,-1.0,0,2.75,2.87,'sc_steel','n');b.box(4.4,6.2,-1.1,0,0,.15,'sc_gran','nb')
    # one-storey range behind the gate
    b.fill([(xw,-17.3,5.6),(XE+.02,-17.3,5.6),(XE+.02,YC+3.46,5.6),(XE-1.82,YC+3.46,5.6),(XE-1.82,yN,5.6),(xw,yN,5.6)],'roof_mid')
    with edge(b,(xw,-17.3),(XE,-17.3)):wl(b,0,XE-xw,0,6.0,W,[(2.2,4.0,1.3,2.85,_boxwin)]);b.box(0,XE-xw,-.05,.25,5.5,6.0,S,'')
    with b.at(XE,YC,0,90):
        xs=-17.3-YC
        # screen of black sheet cut in overlapping scales, stone coping, tall light box
        q4(b,xs,-2.42,0,5.5,0,M);b.box(xs-.05,-2.42,-.06,.3,5.5,6.0,S,'')
        if LV>=0:
            b.box(-4.20,-3.92,-.13,0,.62,5.0,K,'n');q4(b,-4.18,-3.94,.66,4.96,-.132,'sc_white');b.box(xs,-2.42,-.75,-.62,0,.4,'sc_gran','');b.box(xs,-2.42,-.62,0,.0,.3,'sc_soil','nb')
            if LV>0:
                for k in range(1,5):x=xs+(-2.42-xs)*k/5;b.box(x-.006,x+.006,-.004,0,.4,5.5,K,'nbt')
        # piers of blue-grey block
        for a,c in((-2.42,-2.02),(2.89,3.46)):b.box(a,c,-.58,.3,0,6.44,G,'b')
        q4(b,2.02,2.89,fl,6.0,0,G);b.box(2.02,3.46,-.0,.25,5.72,6.0,S,'n')
        # between them, from the top: ledge, beam, scales with the plaque, lintel, gate
        b.box(-2.02,2.02,-.32,.2,5.72,5.96,S,'');q4(b,-2.02,2.02,5.25,5.72,0,S);q4(b,-2.02,2.02,4.1,5.25,.10,M);b.box(-2.02,2.02,-.04,.12,3.91,4.1,S,'n');q4(b,-2.02,2.02,fl,3.91,.02,S) if LV<0 else None
        if LV>=0:
            b.face([(-2.02,0,5.25),(2.02,0,5.25),(2.02,.10,5.25),(-2.02,.10,5.25)][::-1],S)
            n=36 if LV>0 else 14;R_,zc=1.52,1.80;t0=math.asin((fl-zc)/R_);c_=[(R_*math.cos(t),zc+R_*math.sin(t)) for t in[t0+(math.pi-2*t0)*i/n for i in range(n+1)]]
            b.fill([(x,.06,z) for x,z in [(-1.87,fl),(c_[-1][0],fl)]+c_[::-1][1:-1]+[(c_[0][0],fl),(1.87,fl),(1.87,3.78),(-1.87,3.78)]],S)
            for a,c,u,v in((-2.02,-1.87,fl,3.91),(1.87,2.02,fl,3.91),(-1.87,1.87,3.78,3.91)):b.box(a,c,-.03,.06,u,v,'sc_white','n')
            for a,c,u,v in((-1.87,-1.815,fl,3.78),(1.815,1.87,fl,3.78),(-1.815,1.815,3.725,3.78)):b.box(a,c,-.0,.06,u,v,K,'n')
            for (x,z),(u,v) in zip(c_,c_[1:]):
                k=1.055;f=lambda x,z,k,y:(x*k,y,zc+(z-zc)*k)
                for g in([(x,-.01,z),(x,.72,z),(u,.72,v),(u,-.01,v)][::-1],[f(x,z,1,-.01),f(u,v,1,-.01),f(u,v,k,-.01),f(x,z,k,-.01)][::-1],[f(x,z,k,-.01),f(u,v,k,-.01),f(u,v,k,.06),f(x,z,k,.06)][::-1]):b.face(g,K)
            b.fill([(x,.72,z) for x,z in c_],K)
            # double door
            for a,c in((-.76,-.03),(.03,.76)):
                q4(b,a+.09,c-.09,fl+.12,2.56,.655,'glass');b.box(a,a+.09,.60,.72,fl,2.64,'sc_blackm','nb');b.box(c-.09,c,.60,.72,fl,2.64,'sc_blackm','nb')
                for u,v in((fl,fl+.14),(1.36,1.46),(2.52,2.64)):b.box(a+.09,c-.09,.62,.72,u,v,'sc_blackm','n')
                if LV>0:
                    e=1 if a>0 else -1;x=.0+e*.03;H8=[(x+e*q,1.45+w) for q,w in((0,.0),(.17,.0),(.24,.07),(.24,.33),(.17,.40),(0,.40))];b.xz(H8 if e>0 else H8[::-1],.52,.60,'sc_blackm');b.box(min(x+e*.03,x+e*.12),max(x+e*.03,x+e*.12),.505,.52,1.60,1.70,'sc_silver','n')
                    b.box(a+.2,c-.2,.63,.65,1.78,2.12,'sc_silver','n');q4(b,a+.24,c-.24,1.82,2.08,.628,'glass')
            b.box(-1.52,1.52,.0,.72,fl-.02,fl,'sc_gran','nsewb')
            # plaque with stepped corners, gold characters
            pc,hw,hh,d=4.62,.92,.36,.11;QP=[(-hw,-hh+d),(-hw+d,-hh+d),(-hw+d,-hh),(hw-d,-hh),(hw-d,-hh+d),(hw,-hh+d),(hw,hh-d),(hw-d,hh-d),(hw-d,hh),(-hw+d,hh),(-hw+d,hh-d),(-hw,hh-d)]
            b.xz([(x,pc+z) for x,z in QP],-.06,.10,'sc_stonel')
            if LV>0:
                k_=.93;L_=[(x*k_+(.0),pc+z*(k_-.06)) for x,z in QP]
                for (x,z),(u,v) in zip(L_,L_[1:]+L_[:1]):b.box(min(x,u)-.006,max(x,u)+.006,-.064,-.06,min(z,v)-.006,max(z,v)+.006,'sc_stoned','n')
            letters(b,'荷园',-.38,.76,-.06,pc-.20,.56,'sc_gold',XING,.03)
        # platform and steps of dark granite
        b.box(-2.42,3.46,-.60,.0,0,fl,'sc_gran','nb')
        for i in(0,1):b.box(-2.42,3.46,-.60-.32*(2-i),-.60,.15*i,.15*(i+1),'sc_gran','nb')
        q4(b,-2.02,2.02,0,fl,0,'sc_gran') if LV<0 else None
        # steel pergola, its south end bent down; the clear panes on it are left out: in the photograph the sky shows through
        y0_,y1_=-1.95,.55;zb,zt=6.44,6.62;a,c=-2.74,3.0
        if LV>=0:
            for y,z in((y0_,zb),(-.85,zb),(y1_,zb)):b.box(a,c,y-.07,y+.07,z,zt,'sc_steel','')
            for x in(a+.06,-.85,1.05,c-.06):b.box(x-.06,x+.06,y0_+.07,y1_-.07,zb+.03,zt-.01,'sc_steel','ns')
            for y in(y0_,):b.box(a,a+.14,y-.07,y+.07,5.62,zb,'sc_steel','t');b.box(a+.14,a+.44,y-.07,y+.07,5.62,5.74,'sc_steel','w')
            for x,z in((-2.22,6.44),(3.17,6.44)):b.box(x-.08,x+.08,.3,.46,5.6,6.44,'sc_steel','bt')
            if LV>0:b.box(3.3,3.42,-.8,-.58,5.75,5.85,'sc_white','')
        # recessed white corner north of the gate, planter in front
        with b.at(3.46,1.82):wl(b,0,2.14,0,7.7,W,[(1.0,1.95,1.3,2.87,_boxwin),(.95,1.9,6.4,7.35,_boxwin)]);b.box(0,2.14,-.03,0,0,.55,'sc_gran','n')
        f=[(3.46,.3,0),(3.46,1.82,0),(3.46,1.82,6.0),(3.46,.3,6.0)];b.face(f,W);b.box(3.46,5.6,1.76,2.05,7.7,7.8,'sc_white','');top(b,3.46,5.6,1.82,XE-xw,7.7,'roof_mid')
        with b.at(3.46,XE-xw,0,-90):q4(b,0,XE-xw-1.82,5.6,7.7,0,W)
        if LV>=0:b.box(3.5,5.55,-1.0,-.82,0,.38,'sc_gran','b');b.box(5.37,5.55,-.82,-.52,0,.38,'sc_gran','nb');b.box(3.46,5.6,-.82,1.79,0,.30,'sc_soil','b')
    # ---- roof plant (satellite): duct runs, round vents, lantern
    if LV>=0:
        for P in([(-17,4.5),(-4,4.5),(-4,8.2)],[(-9,-6),(3,-6)],[(2,-2),(2,8)],[(-14,-14),(-14,1)],[(-16,-10),(2,-10)]):roofduct(b,P,zr+.5,.8,.6,zr=zr)
        for x,y in((-1,2),(1,5),(4,1),(5,4),(3.4,-3)):b.cyl(.55,zr-.02,zr+1.1,'sc_silver',x,y,12 if LV>0 else 8);b.lathe([(.5,zr+1.1),(.75,zr+1.1),(.45,zr+1.45),(0,zr+1.5)],'sc_silver',12 if LV>0 else 8,x,y)
        b.box(6.5,14.5,-4.6,-.8,zr-.02,zr+.6,'sc_white','b')
        for k in range(4):b.face([(6.7+k*2,-4.4,zr+.63),(8.3+k*2,-4.4,zr+.63),(8.3+k*2,-1.0,zr+.95),(6.7+k*2,-1.0,zr+.95)],'glass_b');b.face([(6.7+k*2,-1.0,zr+.95),(8.3+k*2,-1.0,zr+.95),(8.3+k*2,-1.0,zr+.6),(6.7+k*2,-1.0,zr+.6)],'sc_white');[b.face(g,'sc_white') for g in([(6.7+k*2,-4.4,zr+.6),(6.7+k*2,-4.4,zr+.63),(6.7+k*2,-1.0,zr+.95),(6.7+k*2,-1.0,zr+.6)],[(8.3+k*2,-1.0,zr+.6),(8.3+k*2,-1.0,zr+.95),(8.3+k*2,-4.4,zr+.63),(8.3+k*2,-4.4,zr+.6)])]
        for x,y in((-17,-2),(-10,-14),(8,10),(-1,13),(-7,1)):s.ac(x,y,zr,2)
PLAIN.update(sc_whiteh=_h('D3D0CA',.9),sc_stonel=_h('BDB29C',.8),sc_glasst=((.50,.55,.57),.1,.1),sc_tilep=_h('4F4D4A',.7))
# ------------------------------------------------------------------ 熙春园
def lattice(b,x0,x1,z0,z1):
    """window with the dark lattice border: two frames joined by short bars"""
    F='sc_dark'
    if LV<0:q4(b,x0,x1,z0,z1,0,'glass');return
    reveal(b,x0,x1,z0,z1,.2,'sc_xbr');q4(b,x0,x1,z0,z1,.2,'glass');bx=lambda a,c,u,v:b.box(a,c,.10,.15,u,v,F,'' if LV>1 else 'n') if LV>0 else q4(b,a,c,u,v,.15,F)
    for d,t in((0,.05),(.13,.03),(.24,.03)) if LV>0 else((0,.05),(.2,.04)):
        for a,c,u,v in((x0+d,x0+d+t,z0+d,z1-d),(x1-d-t,x1-d,z0+d,z1-d),(x0+d+t,x1-d-t,z0+d,z0+d+t),(x0+d+t,x1-d-t,z1-d-t,z1-d)):bx(a,c,u,v)
    if LV>0:
        w,h=x1-x0,z1-z0
        for t in(.16,.33,.5,.67,.84):
            for e in(-.03,.03):
                x=x0+w*t+e;bx(x-.011,x+.011,z0+.05,z0+.24);bx(x-.011,x+.011,z1-.24,z1-.05)
                z=z0+h*t+e;bx(x0+.05,x0+.24,z-.011,z+.011);bx(x1-.24,x1-.05,z-.011,z+.011)
def xichunyuan(s):
    """one-storey restaurant in the Huizhou manner: cream wall, tiled lean-to over a glass porch, stepped wing walls, black granite plinths; brick screen wall with lattice windows, junipers in the narrow court behind it. x = 0 is the middle of the porch"""
    b,rng=s.b,s.rng;C='sc_cream';G='sc_xbr';X1,YC=7.3,10.3;x0=-4.9;XW=X1-1.4;K='sc_blackm';fl,zp=.60,.70
    hall=(x0,XW,YC-5.4,YC+5.4)
    def par(P,z,h,rm,m=G,cop=True):
        b.fill([(x,y,z) for x,y in P],rm);b.sweep(P,[(0,z+h),(.03,z+h),(.03,z+h+.06),(-.24,z+h+.06),(-.24,z)],'sc_tilep',True)
    # ---- entrance hall
    with b.at(XW,YC,0,90):
        sl=lambda b,a,c,u,v:q4(b,a,c,u,v,0,'glass') if LV<0 else (reveal(b,a,c,u,v,.16,K),q4(b,a,c,u,v,.16,'glass'),[b.box(p,q,.08,.16,u,v,K,'nbt') for p,q in((a,a+.05),(c-.05,c))])
        wl(b,-5.4,5.4,0,5.35,C,[(-2.72,2.72,0,3.42,None),(4.66,5.05,.76,3.6,sl),(-5.05,-4.66,.76,3.6,sl)])
    for p,q in(((x0,YC+5.4),(x0,YC-5.4)),):
        with edge(b,p,q):wl(b,0,10.8,0,5.35,G,[(1.4+3*k,3.0+3*k,1.32,3.2,lattice) for k in range(3)])
    for y,r in((YC-5.4,0),(YC+5.4,180)):
        with b.at(x0 if r==0 else XW,y,0,r):q4(b,0,XW-x0,0,5.35,0,C)
    par(R(*hall),5.0,.35,'roof_mid')
    with b.at(X1,YC,0,90):
        # stepped wing walls with upright-tile copings
        for e in(-1,1):
            x=e*5.58;a,c=x-.2,x+.2
            for u,v,h,k in((-.4,.75,4.24,.52),(.75,1.4,5.92,.54)):
                b.box(a,c,u,v,0,h-k,C,'bt');[_sq(b.at(*w_),0,L_,h-k,h,0,G) or b.pop() for w_,L_ in(((a-.03,u-.03,0,0),c-a+.06),((c+.03,u-.03,0,90),v-u+.03),((a-.03,v,0,-90),v-u+.03),((c+.03,v,0,180),c-a+.06))]
                top(b,a-.03,c+.03,u-.03,v,h,'sc_tilep');b.face([(a-.03,v,h-k),(c+.03,v,h-k),(c+.03,u-.03,h-k),(a-.03,u-.03,h-k)],'sc_tilep')
        if LV>0:b.box(5.56,5.72,-.62,-.43,3.52,3.62,'sc_white','');b.box(5.60,5.68,-.5,-.41,3.62,3.68,'sc_white','')
        # glass porch
        gl,yg=2.76,-1.2;zg=3.42
        for (px,py,r,w,V_) in((-gl,yg,0,2*gl,(0,.259,.50,.735,1)),(gl,yg,90,2.6,(0,1)),(-gl,1.4,-90,2.6,(0,1))):
            with b.at(px,py,0,r):
                q4(b,0,w,fl,zg,.05,'sc_dglass')
                if LV>=0:
                    for t in V_:h=.05 if t!=.5 else .008;x=min(max(w*t,h),w-h);b.box(x-h,x+h,-.02 if t!=.5 else .03,.05,fl,zg,K,'nbt')
                    for u,v in((fl,fl+.05),(zg-.12,zg)):b.box(0,w,-.02,.05,u,v,K,'n')
                    q4(b,.08,w-.08,1.80,1.90,.043,'sc_strip')
        if LV>=0:           # the name board hangs inside behind the glass: drawn on it
            q4(b,-1.0,1.05,2.62,3.02,yg+.043,'sc_black');letters(b,'熙春园',-.40,.40,yg+.042,2.72,.26,'sc_goldd',XING,.004)
        # lean-to of barrel tiles, concave
        he,hr_=3.18,3.14;ye,yr=-1.95,.45;ze,zr_=3.70,4.80;nt=7 if LV>0 else 3 if LV==0 else 1;S=lambda t:(ye+(yr-ye)*t,ze+(zr_-ze)*(.5*t+.5*t*t));T=[S(i/nt) for i in range(nt+1)]
        for (y,z),(v,w) in zip(T,T[1:]):b.face([(-he,y,z),(he,y,z),(he,v,w),(-he,v,w)],'sc_tile')
        if LV>0:
            n=33;p=2*he/n;r=.062
            for k in range(n+1):
                x=-he+p*k;x=max(-he+.05,min(he-.05,x));A=[(-.075,.0),(-.05,.05),(0,.075),(.05,.05),(.075,.0)] if LV>1 else [(-.075,0),(0,.085),(.075,0)]
                for (y,z),(v,w) in zip(T,T[1:]):
                    for (a,h),(c,g) in zip(A,A[1:]):b.face([(x+a,y,z+h),(x+c,y,z+g),(x+c,v,w+g),(x+a,v,w+h)],'sc_tile',smooth=True)
                b.face([(x+a,ye,ze+h) for a,h in A],'sc_tilee')
                if LV>1:             # lap joints of the tiles
                    for t in[i/11 for i in range(1,11)]:
                        y,z=S(t);y2,z2=S(t+.012);q=[(x+a*1.12,y,z+h*1.12+.004) for a,h in A];g=[(x+a*1.12,y2,z2+h*1.12+.004) for a,h in A]
                        for i in range(len(q)-1):b.face([q[i],q[i+1],g[i+1],g[i]],'sc_tilee')
        b.box(-hr_-.02,hr_+.02,yr-.10,yr+.12,zr_-.10,zr_+.15,'sc_tilee','')
        b.box(-he,he,ye-.02,ye+.05,ze-.13,ze,'sc_blackm','')
        # white sloping soffit, cheeks, wall over the porch roof
        yb=yg+.02;b.face([(-gl-.02,yb,zg),(gl+.02,yb,zg),(he-.08,ye+.05,ze-.09),(-he+.08,ye+.05,ze-.09)],'sc_white')
        for e in(-1,1):
            f=[(e*(he-.02),ye+.05,ze-.09)]+[(e*(he-.02),y,z) for y,z in T]+[(e*(hr_-.0),yr,zg)]+[(e*(he-.02),yb,zg)];b.fill(f[::-1] if e>0 else f,C)
            f=[(e*(gl+.02),yb,zg),(e*(he-.02),yb,zg),(e*(he-.02),ye+.05,ze-.09),(e*(he-.08),ye+.05,ze-.09)];b.face(f if e>0 else f[::-1],'sc_white')
            f=[(e*gl,yb,zg),(e*(he-.02),yb,zg),(e*(he-.02),1.4,zg),(e*gl,1.4,zg)];b.face(f if e<0 else f[::-1],'sc_white');f=[(e*(he-.02),yr,zg),(e*(he-.02),1.4,zg),(e*(he-.02),1.4,zr_-.1),(e*(he-.02),yr,zr_-.1)];b.face(f if e>0 else f[::-1],C)
        top(b,-he+.02,he-.02,yr,1.4,zr_-.1,'sc_tilep')
        if LV>0:
            for x in(-1.7,.0,1.7):b.face([(x+.09*math.cos(-t*math.pi/4),-1.55+.09*math.sin(-t*math.pi/4),3.515) for t in range(8)],'sc_silver')
            for x in(-.75,.75):b.box(x-.09,x+.09,yg-.06,yg-.02,3.33,3.39,'sc_silver','n')
        # steps, black plinths, pots, carved stone drums
        b.box(-gl-.12,gl+.12,yg-.52,1.4,0,fl,'sc_granl','nb');[b.box(-gl-.12-.07*(3-i),gl+.12+.07*(3-i),yg-.52-.35*(3-i),yg-.52,.15*i,.15*(i+1),'sc_granl','nb') for i in range(3)]
        for e in(-1,1):
            a,c=sorted((e*2.89,e*5.05));b.box(a,c,-2.95,1.4,0,zp,'sc_black','nb');a,c=sorted((e*5.05,e*5.86));b.box(a,c,-.62,1.4,0,zp,'sc_black','nb')
            if LV<0:continue
            sg=16 if LV>0 else 8;x,y=e*3.42,-1.95;b.lathe([(.24,zp),(.31,zp+.40),(.36,zp+.40),(.36,zp+.48),(.30,zp+.48),(.30,zp+.43),(0,zp+.43)],'sc_pot',sg,x,y);b.tube((x,y,zp+.40),(x,y,zp+.75),.03,'sc_brown',5)
            x,y=e*4.15,.15;b.lathe([(.44,zp),(.46,zp+.10),(.38,zp+.16),(.40,zp+.26),(.45,zp+.45),(.45,zp+.95),(.40,zp+1.14),(.38,zp+1.2),(.44,zp+1.25),(.44,zp+1.34),(0,zp+1.34)],'sc_stonel',sg,x,y)
            if LV>0:
                for i in range(12):
                    for z in(zp+.36,zp+.70):
                        t=2*math.pi*(i+(.5 if z>zp+.5 else 0))/12;d=.455;cx,cy=x+d*math.cos(t),y+d*math.sin(t);u=(-math.sin(t),math.cos(t));b.face([(cx+u[0]*.09*q,cy+u[1]*.09*q,z+w) for q,w in((0,-.0),(1,.14),(0,.28),(-1,.14))],'sc_stoned')
        # ---- brick screen walls, north (four windows) and south (three)
        def brick(a,c,xs):
            wl(b,a,c,0,4.0,G,[(x,x+2.12,1.32,3.49,lattice) for x in xs]);b.box(a,c,-.03,0,4.0,4.12,'sc_white','n');_sq(b,a,c,4.12,4.43,-.05,G);b.face([(a,-.05,4.12),(c,-.05,4.12),(c,0,4.12),(a,0,4.12)][::-1],G);top(b,a,c,-.05,.24,4.43,'sc_tilep')
            with b.at(c,.24,0,180):q4(b,0,c-a,0,4.43,0,G)
            for x in xs:
                if LV>=0:_sq(b,x-.12,x+2.24,3.50,3.74,-.006,G);_sq(b,x-.12,x+2.24,1.06,1.31,-.006,G)
            if LV>=0:       # planting bed with its brick edge
                y=-2.7;b.box(a+.1,c-.05,y,y+.24,0,.36,G,'b');b.box(c-.29,c-.05,y+.24,-.0,0,.36,G,'nb');b.box(a+.1,c-.29,y+.24,0,0,.26,'sc_soil','nb')
        brick(5.78,20.2,[5.88+3.35*k for k in range(4)]);brick(-30.7,-5.78,[-8.0-3.35*k for k in range(7)])
        b.face([(20.2,0,0),(20.2,.24,0),(20.2,.24,4.43),(20.2,-.05,4.43)],G)
    # ---- north range behind the court, its tall parapet of dark upright tiles; court floor
    xb=3.9;N=(x0,xb,YC+5.4,30.5)
    for p,q in(((xb,YC+5.4),(xb,30.5)),((xb,30.5),(x0,30.5)),((x0,30.5),(x0,YC+5.4))):
        with edge(b,p,q):L=math.dist(p,q);n=round(L/3.4);wl(b,0,L,0,4.95,G,[(L/n*(k+.5)-.95,L/n*(k+.5)+.95,1.2,3.3,lattice) for k in range(n)]);_sq(b,0,L,4.95,5.8,-.02,G);b.face([(0,-.02,4.95),(L,-.02,4.95),(L,0,4.95),(0,0,4.95)][::-1],G)

    par(R(*N),5.3,.5,'roof_mid')
    with edge(b,(x0,YC+5.4),(xb,YC+5.4)):q4(b,0,xb-x0,5.0,5.8,0,G)
    with b.at(X1,30.5,0,180):q4(b,0,X1-xb,0,4.43,0,G)
    with b.at(xb,30.26,0,0):q4(b,0,X1-xb,0,4.43,0,G);top(b,0,X1-xb,0,.24,4.43,'sc_tilep')
    top(b,xb,X1-.24,YC+5.4,30.26,.04,'sc_soil')
    # ---- south of the hall: narrow court, louvred steel pergola on white beams, roof block, service yard (satellite)
    ys=(YC-5.4,-3.6,-13.6,-20.4)
    with edge(b,(x0,ys[0]),(x0,ys[3])):wl(b,0,ys[0]-ys[3],0,4.55,G,[(2+3.6*k,3.7+3.6*k,1.32,3.2,lattice) for k in range(6)]);b.box(0,ys[0]-ys[3],-.04,.24,4.55,4.65,'sc_tilep','')
    with edge(b,(x0,ys[3]),(X1,ys[3])):wl(b,0,X1-x0,0,4.55,G,[(2,3.7,1.32,3.2,lattice),(7.6,9.3,1.32,3.2,lattice)]);b.box(0,X1-x0,-.04,.24,4.55,4.65,'sc_tilep','')
    for p,q,z in(((x0+.24,ys[3]+.24),(x0+.24,ys[0]),3.5),((X1-.24,ys[3]+.24),(x0+.24,ys[3]+.24),3.5)):      # inner sides of the upstands
        with edge(b,p,q):q4(b,0,math.dist(p,q),z,4.6,0,G)
    b.fill([(x0+.2,ys[1],4.2),(X1-.2,ys[1],4.2),(X1-.2,ys[0],4.2),(x0+.2,ys[0],4.2)],'roof_dark');b.fill([(x0+.2,ys[3]+.2,3.6),(X1-.2,ys[3]+.2,3.6),(X1-.2,ys[2],3.6),(x0+.2,ys[2],3.6)],'roof_dark')
    BR=R(x0+.3,X1-.35,ys[2],ys[1])
    for p,q,_ in edges(BR):
        with edge(b,p,q):q4(b,0,math.dist(p,q),3.5,5.0,0,G)
    par(BR,4.7,.3,'roof_mid')
    if LV>=0:
        u0,u1,v0,v1=x0+.5,X1-1.5,-3.0,YC-5.9;zl=6.9
        for x in(u0+.1,(u0+u1)/2,u1-.1):
            for y in(v0+.1,v1-.1):b.box(x-.05,x+.05,y-.05,y+.05,4.18,zl-.14,'sc_steel','bt')
        for y in(v0+.1,(v0+v1)/2,v1-.1):b.box(u0,u1,y-.06,y+.06,zl-.14,zl,'sc_steel','')
        for x in(u0,u1):b.box(x-.06,x+.06,v0,v1,zl-.0,zl+.12,'sc_steel','')
        n=44 if LV>0 else 10;w=.045 if LV>0 else .2
        for k in range(n):x=u0+.12+(u1-u0-.24)*k/(n-1);b.box(x-w/2,x+w/2,v0+.02,v1-.02,zl,zl+.09,'sc_wbar','')
        for k in range(4):x=x0+1.2+3.1*k;b.box(x-.14,x+.14,v0-.2,v1-1.6,4.18,4.62,'sc_white','')
        roofduct(b,[(x0+1,-15),(3.6,-15),(3.6,-17.4)],4.1,.7,.6,zr=3.6);s.ac(4.6,-18.4,3.62,2);b.box(x0+.6,x0+3.4,-18.6,-16.2,3.55,5.0,'sc_white','b');s.ac(-3.6,-12.2,4.7,2)
PLAIN.update(sc_goldd=((.20,.125,.03),.5,.3),sc_tilee=_h('3E454E',.6),sc_pipey=_h('A8873F',.6))
