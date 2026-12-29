"""桃李园餐厅 (OSM 79696971) and 紫荆园餐厅 (79696970): twin round canteens of the 紫荆 student quarter, one parametrised builder.  Facts, photo list, solved cameras and what is inferred: research/b_taoli_zijing.md.
Local frame: origin = centre of the round front, x to the right seen from the front, front towards -y, z up from the entrance terrace (terrace F above the road).
Seen on photos: frontispiece, whole round front, vent shafts, forecourt; roofs from the satellite and one aerial.  Inferred: rear walls, far sides of the wings."""
from zkit import *
from patch_taoli_zijing import TZ_BEDS,TZ_K,TZ_SHAFTS,TZ_ISLE
from b_taoli_zijing_glyph import GLYPH
def hx(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
SIZE.update(tzk_tl=2.5,tzk_tb=2.5,tzk_zj=2.522,tzk_crn=2.5,g_lawn=SIZE.get('g_lawn',4))
PLAIN.update(tz_white=(hx('E6E1D4'),.7,0),tz_led=(hx('D3CEC2'),.75,0),tz_soff=(hx('B9B4A8'),.8,0),tz_bar=(hx('E2DBCB'),.65,0),tz_joint=(hx('43484A'),.8,0),tz_frame=(hx('1D2122'),.4,.2),tz_post=(hx('38332F'),.5,.2),tz_vest=(hx('2B2F33'),.4,.35),
  tz_blue=(hx('4470A8'),.05,.1),tz_blue2=(hx('6796BC'),.05,.1),tz_deep=(hx('1F2C33'),.06,.1),tz_purp=(hx('34344C'),.07,.1),tz_purp2=(hx('5A5672'),.07,.1),tz_purp3=(hx('4B495F'),.1,.1),tz_scr=(hx('5F5A55'),.5,0),tz_g4=(hx('66747D'),.07,.05),tz_kerb=(hx('9C9488'),.85,0),tz_cope=(hx('7E807E'),.5,0),tz_milk=(hx('DAD5C3'),.3,0),tz_g1=(hx('1E2527'),.05,.05),tz_g2=(hx('2E3537'),.06,.05),tz_g3=(hx('474E4C'),.08,.05),tz_low=(hx('2C2A2C'),.12,.1),tz_curt=(hx('6F695F'),.2,0),tz_red=(hx('961433'),.6,0),tz_reddk=(hx('74152A'),.7,0),
  tz_gold=(hx('C09A55'),.4,.35),tz_plate=(hx('3B3575'),.4,0),tz_shaft=(hx('C9C7BF'),.7,0),tz_under=(hx('55565A'),.9,0),tz_div=(hx('DAD7CC'),.55,.1),tz_louv=(hx('8C8E8C'),.6,.1),tz_louvd=(hx('45484A'),.7,.1),tz_blk=(hx('26282B'),.18,.05),tz_step=(hx('83776C'),.75,0),tz_floor=(hx('8F857B'),.8,0),tz_terr=(hx('9B9C95'),.85,0))
F=.7;R0=29.2;PT=4.4                                                                 # terrace above the road; wall radius of the drum; bay pitch in degrees (posts at 19.8, 24.2, ...)
XA,XB,YF=3.65,8.1,-30.6;YK=YF+9.8                                                   # frontispiece: opening, half width, front and back plane
def q(b,x0,x1,z0,z1,y,m):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,P,z,m):b.fill([(x,y,z) for x,y in P],m)
def under(b,P,z,m):b.fill([(x,y,z) for x,y in P][::-1],m)
def side(b,x,y0,y1,z0,z1,m,sg):
    """wall in the y-z plane at x, looking to +x (sg 1) or -x"""
    f=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)];b.face(f if sg>0 else f[::-1],m)
def beamx(b,x0,z0,x1,z1,w,y0,y1,m):
    L=math.hypot(x1-x0,z1-z0);nx,nz=-(z1-z0)/L*w/2,(x1-x0)/L*w/2;b.xz([(x0-nx,z0-nz),(x1-nx,z1-nz),(x1+nx,z1+nz),(x0+nx,z0+nz)],y0,y1,m)
def lights(b,x0,x1,z0,z1,y,lv,L,fr='tz_frame',f=.06):
    """window: dark frame with panes L=[(u0,u1,v0,v1,glass)] in fractions"""
    if lv<=0:q(b,x0,x1,z0,z1,y,L[0][4]);return
    w,h=x1-x0,z1-z0
    if lv==1:
        q(b,x0,x1,z0,z1,y,fr)
        for u0,u1,v0,v1,g in L:q(b,x0+w*u0+f*(.5 if u0 else 1),x0+w*u1-f*(.5 if u1<1 else 1),z0+h*v0+f*(.5 if v0 else 1),z0+h*v1-f*(.5 if v1<1 else 1),y-.025,g)
        return
    for u0,u1,v0,v1,g in L:
        a,c,d,e=x0+w*u0,x0+w*u1,z0+h*v0,z0+h*v1;q(b,a,c,d,e,y,g);k=f*.55
        b.box(a,a+k,y-.05,y,d,e,fr,'nbt');b.box(c-k,c,y-.05,y,d,e,fr,'nbt');b.box(a+k,c-k,y-.05,y,d,d+k,fr,'nwe');b.box(a+k,c-k,y-.05,y,e-k,e,fr,'nwe')
def hole(b,x0,x1,z0,z1,m,o,y,lv,rev=.13):
    """wall strip with one opening o=(xa,xb,za,zb); returns the plane of the glass"""
    if lv<0:q(b,x0,x1,z0,z1,y,m);return y
    q(b,x0,o[0],z0,z1,y,m);q(b,o[0],o[1],z0,o[2],y,m);q(b,o[0],o[1],o[3],z1,y,m);q(b,o[1],x1,z0,z1,y,m)
    if lv<=0:return y
    r=y+rev;b.face([(o[0],y,o[2]),(o[0],r,o[2]),(o[0],r,o[3]),(o[0],y,o[3])],m);b.face([(o[1],r,o[2]),(o[1],y,o[2]),(o[1],y,o[3]),(o[1],r,o[3])],m)
    b.face([(o[0],y,o[2]),(o[1],y,o[2]),(o[1],r,o[2]),(o[0],r,o[2])],m);b.face([(o[0],r,o[3]),(o[1],r,o[3]),(o[1],y,o[3]),(o[0],y,o[3])],m);return r
def panels(b,x0,x1,y0,y1,z,n,lv,tilt=.28):
    h=(y1-y0)*tilt;b.face([(x0,y0,z+.3),(x1,y0,z+.3),(x1,y1,z+.3+h),(x0,y1,z+.3+h)],'solar')
    b.face([(x1,y1,z),(x0,y1,z),(x0,y1,z+.3+h),(x1,y1,z+.3+h)],'tz_under')
    if lv<0:return
    b.face([(x1,y0,z),(x1,y1,z),(x1,y1,z+.3+h),(x1,y0,z+.3)],'tz_under');b.face([(x0,y1,z),(x0,y0,z),(x0,y0,z+.3),(x0,y1,z+.3+h)],'tz_under');q(b,x0,x1,z,z+.3,y0,'tz_under')
    for i in range(n+1):x=x0+(x1-x0)*i/n;b.face([(x-.12,y0,z+.315),(x+.12,y0,z+.315),(x+.12,y1,z+.315+h),(x-.12,y1,z+.315+h)],'tz_div')
def shaft(b,x,y,r,h,lv,z0=-F):
    """round concrete vent shaft: drum, ring of louvred openings, cap"""
    n={2:28,1:18,0:10}.get(lv,6);zl=h-(1.15 if h>3 else .75)
    if lv<=0:b.cyl(r,z0,h,'tz_shaft',x,y,n);return
    b.lathe([(r,z0),(r,zl),(r-.14,zl)],'tz_shaft',n,x,y);b.lathe([(r-.14,zl),(r-.14,h-.2)],'tz_louvd',n,x,y);b.lathe([(r-.14,h-.2),(r+.05,h-.2),(r+.05,h-.04),(r-.05,h),(0,h)],'tz_shaft',n,x,y,smooth=False)
    for i in range(6):
        with b.at(x,y,0,60*i):b.box(-.17*r,.17*r,-r+.0,-r+.2,zl,h-.2,'tz_shaft','bt')
    for j in range(5 if lv>1 else 3):z=zl+(h-.2-zl)*(j+.5)/(5 if lv>1 else 3);b.lathe([(r-.14,z-.05),(r-.04,z-.04),(r-.14,z+.04)],'tz_louv',n,x,y,smooth=False)
def glyphs(b,k,z,y0,y1,m):
    for o,H in GLYPH[k]:b.xz([(x,z+h) for x,h in o],y0,y1,m,[[(x,z+h) for x,h in c[::-1]] for c in H])
def flap(b,x0,x1,z,h,y,g):
    """top-hung casement standing open: hinge at height z in the plane y"""
    c,n=.88,.47;A=lambda x,u,o:(x,y-h*n*u-o*c,z-h*c*u+o*n*0+o*n);o=.035
    b.face([A(x0,1,o),A(x1,1,o),A(x1,0,o),A(x0,0,o)],'tz_frame');b.face([A(x1,1,0),A(x0,1,0),A(x0,0,0),A(x1,0,0)],'tz_frame');b.face([A(x0+.07,.9,o+.006),A(x1-.07,.9,o+.006),A(x1-.07,.1,o+.006),A(x0+.07,.1,o+.006)],g)
    b.face([A(x0,1,0),A(x1,1,0),A(x1,1,o),A(x0,1,o)],'tz_frame');b.face([A(x0,0,0),A(x0,1,0),A(x0,1,o),A(x0,0,o)],'tz_frame');b.face([A(x1,1,0),A(x1,0,0),A(x1,0,o),A(x1,1,o)],'tz_frame')
def lantern(b,x,y,z,lv):
    """black post with a six-sided lantern (2020, 2021)"""
    m='tz_frame';n=10 if lv>1 else 6;b.lathe([(.15,z),(.15,z+.12),(.09,z+.2),(.075,z+.9),(.05,z+1.),(.04,z+3.2),(.07,z+3.25),(.04,z+3.32),(.13,z+3.4),(.14,z+3.44)],m,n,x,y)
    b.lathe([(.12,z+3.44),(.2,z+3.86)],'tz_milk',6,x,y,smooth=False);b.lathe([(0,z+3.84),(.26,z+3.84),(.26,z+3.88),(.1,z+4.06),(.03,z+4.1),(.03,z+4.2),(0,z+4.24)],m,6,x,y,smooth=False)
    if lv>1:
        for i in range(6):a=math.pi/3*i;b.tube((x+.12*math.cos(a),y+.12*math.sin(a),z+3.44),(x+.205*math.cos(a),y+.205*math.sin(a),z+3.86),.012,m,4)
P_=lambda r,t:(r*math.sin(math.radians(t)),-r*math.cos(math.radians(t)))
def house(name,C,A,cfg):
    """cfg: z of the tower joints (z0, pitch, rows), drum levels, wings, yb, roof kit, beds in world coordinates"""
    TL=name=='桃李园';KY='tl' if TL else 'zj';SH=TZ_SHAFTS[KY]
    def f(s):
        A0,cx0,cy0=s.A,s.cx,s.cy;s.A=A;c_,n_=math.cos(math.radians(A)),math.sin(math.radians(A));W=lambda x,y:((x-cx0)*c_+(y-cy0)*n_,-(x-cx0)*n_+(y-cy0)*c_)
        b,lv,rng=s.b,s.lv,s.rng;cx,cy=W(*C);b.at(cx,cy,F)
        tile='tzk_tl' if TL else 'tzk_zj';yb=cfg['yb'];wL,wR=cfg['wings'];lv_=cfg['lev'];ZP=lv_[-1];ZL0,ZL1=lv_[-3],lv_[-2]                # louvre storey floor, ring beam underside, parapet top
        # ---- the drum: two halves that start inside the frontispiece
        st={-1:4,0:2}.get(lv,1);T=[11.+PT*k for k in range(19)];T=T[::st]+([T[-1]] if (len(T)-1)%st else [])
        def path(sg):
            ye=(wR if sg>0 else wL)[2]+.3;a=[P_(R0,sg*t) for t in T];e=[(sg*R0,y) for y in((2.3,ye) if ye>3.5 and lv>=0 else (ye,))]
            return a+e if sg>0 else (a+e)[::-1]
        PH=[path(-1),path(1)]
        def sw(prof,m):
            for p in PH:b.sweep(p,prof,m)
        def bays(r,tmin=14.):
            """facets of the visible front as frames: (length, index)"""
            for p in PH:
                O=[(x*r/R0,y*r/R0 if y<0 else y) for x,y in p]
                for i,(a,c) in enumerate(zip(O,O[1:])):
                    t=math.degrees(math.atan2(abs(a[0]+c[0])/2,-(a[1]+c[1])/2))
                    if t>tmin and math.dist(a,c)>.8:yield a,c,i
        zg0,zg1,zt=.87,lv_[0],2.45;RC=27.3;sw([(-5,zg1),(0,zg1)],'tz_soff')
        for sg in(-1,1): # glass and plinth run straight from column to column
            G=[P_(RC,sg*t) for t in cfg['cols']]+[(sg*RC,(wR if sg>0 else wL)[2]+.3)];G=G if sg>0 else G[::-1]
            b.sweep(G,[(0,-F),(0,zg0)],'tz_white');b.sweep(G,[(0,zg0),(0,zg1)],'tz_low')
            if lv<0:continue
            for t in cfg['cols']:
                x,y=P_(RC+.05,sg*t)
                with b.at(x,y,0,sg*t):b.box(-.24,.24,-.24,.24,-F,zg1,'tz_white','bt')
            for i,(a,c) in enumerate(zip(G,G[1:])):
                L=math.dist(a,c);n=max(2,round(L/1.1));w=L/n;near=i==(0 if sg>0 else len(G)-2)
                with edge(b,a,c):
                    for z,h in((zg0,.1),(zt-.07,.14),(zg1-.16,.16)):b.box(0,L,-.1,0,z,z+h,'tz_frame','nwe')
                    b.box(0,L,-.16,0,zg0-.06,zg0,'tz_led','nwe')
                    for k in range(n+1):e=.11 if k%3==0 else .045;b.box(w*k-e,w*k+e,-.13 if k%3==0 else -.09,0,zg0+.1,zg1-.16,'tz_frame','nbt')
                    if lv<1:continue
                    for k in range(n):
                        for v0,v1 in((zg0+.1,zt-.07),(zt+.07,zg1-.16)):
                            q(b,w*k+.05,w*k+w-.05,v0,v1,-.02,rng.choice(('tz_g1','tz_g2','tz_g2','tz_g3')))
                            if k%3!=1:q(b,w*k+.13,w*k+w-.13,v0+.02,v1-.42,-.045,'tz_frame');q(b,w*k+.21,w*k+w-.21,v0+.1,v1-.5,-.06,'tz_scr' if rng.random()<.7 else 'tz_g3')
                    if TL and near:                                       # steel frames with wire mesh before the bays next to the towers
                        for u in(.02,.27,.52,.77,.98):b.box(L*u-.025,L*u+.025,-.42,-.37,zg0-.05,zg1-.05,'tz_louv')
                        for z in(zg0-.05,zt,zg1-.1):b.box(0,L,-.43,-.36,z,z+.05,'tz_louv')
        def ledge(z0,z1,o=.32,i=-.35):
            if lv>=0 or z1-z0>.13:sw([(i,z0),(o,z0),(o,z1),(i,z1)],'tz_led')
        def ribbon(z0,z1,up):
            r=-.35;sw([(r,z0),(r,z1)],'tz_g2')
            if lv<0:return
            for a,c,i in bays(R0+r):
                L=math.dist(a,c)
                with edge(b,a,c):
                    b.box(-.13,.13,-.1,.03,z0,z1,'tz_frame','nbt')
                    if lv<1:continue
                    g=lambda:rng.choice(('tz_g1','tz_g2','tz_g2','tz_g3','tz_curt') if TL else ('tz_g1','tz_g2','tz_g1','tz_g2','tz_g3','tz_g3','tz_g4'))
                    if TL:u=[(.1,.37),(.37,.68),(.68,.95)]
                    else:u=[(.06,.94)] if up else [(.06,.66),(.66,.94)]
                    lights(b,0,L,z0,z1,-.03,min(lv,1) if lv<2 else 2,[(u0,u1,v0,v1,'tz_scr' if TL and k!=1 and v0==0 and rng.random()<.75 else g()) for k,(u0,u1) in enumerate(u) for v0,v1 in(((0,.76),(.76,1.)) if TL and k!=1 else ((0,1.),))],f=.07)
        if TL:
            z=lv_;sw([(0,z[0]),(0,z[1]-.55),(.06,z[1]-.25),(.2,z[1])] if lv>=0 else [(0,z[0]),(0,z[1])],'tz_white');ledge(z[1],z[1]+.15);ribbon(z[1]+.15,z[2],0);ledge(z[2],z[2]+.12);ribbon(z[2]+.12,z[3],1);ledge(z[3],z[3]+.14);zb=z[3]+.14
        else:
            z=lv_;sw([(0,z[0]),(0,z[1]-.55),(.06,z[1]-.25),(.2,z[1])] if lv>=0 else [(0,z[0]),(0,z[1])],'tz_white');ledge(z[1],z[1]+.15);ribbon(z[1]+.15,z[2],0);ledge(z[2],z[2]+.12);ribbon(z[2]+.12,z[3],1);ledge(z[3],z[3]+.2)
            sw([(-.25,z[3]+.2),(-.25,z[4]-.7),(-.17,z[4]-.4),(-.02,z[4]-.18),(.2,z[4])],'tz_white');ledge(z[4],z[4]+.16);ribbon(z[4]+.16,z[5],0);ledge(z[5],z[5]+.12);ribbon(z[5]+.12,z[6],1);ledge(z[6],z[6]+.2);zb=z[6]+.2
        # band under the open storey: wall set back, underside flared out to the ledge
        sw([(-.25,zb),(-.25,ZL0-1.05),(-.2,ZL0-.8),(-.08,ZL0-.53),(.12,ZL0-.32),(.4,ZL0-.17)] if lv>0 else [(-.25,zb),(-.25,ZL0-.75),(.4,ZL0-.17)] if lv==0 else [(-.25,zb),(.4,ZL0-.17)],'tz_white');sw([(.4,ZL0-.17),(.45,ZL0-.17),(.45,ZL0),(-1.4,ZL0)],'tz_led')
        # ring beam
        sw([(-1.2,ZL1),(.3,ZL1),(.5,ZL1+.04),(.5,ZL1+.17),(0,ZL1+.2),(0,ZP),(-1.2,ZP),(-1.2,ZL1)],'tz_white')
        if lv>=0:
            n=7;h=(ZL1-ZL0)/(n+1)
            for j in range(1,n+1):
                if lv==0 and j%2:continue
                w,t=((.5,.12) if j==4 else (.2,.075)) if lv else (.3,.15);zc=ZL0+h*j;sw([(.4-w,zc-t/2),(.4,zc-t/2),(.4,zc+t/2),(.4-w,zc+t/2),(.4-w,zc-t/2)],'tz_white')
            for p in PH:
                for x,y in p[1:-1] if lv>0 else p[1:-1:2]:
                    a=math.degrees(math.atan2(x,-y)) if y<=0 else math.copysign(90,x);r=math.hypot(x,y) if y<0 else R0;X,Y=(x*(r+.1)/r,y*(r+.1)/r) if y<0 else (x+math.copysign(.1,x),y)
                    with b.at(X,Y,0,a):b.box(-.14,.14,-.1,.1,ZL0,ZL1,'tz_post','bt')
        else:sw([(-.2,ZL0),(-.2,ZL1)],'tz_louvd');sw([(-1.2,ZL0),(-1.2,ZL1)],'tz_white')
        # open terraces and the top storey that steps back behind them
        X=(22.,15.,8.);Y=(-7.5,-15.,-22.4);ZR=ZP-.85;yl,yr=wL[2]+.3,wR[2]+.3
        lf=[(-27.95,-2.5),(-26.9,Y[0]),(-X[0],Y[0]),(-X[0],Y[1]),(-X[1],Y[1]),(-X[1],Y[2]),(-X[2]+.1,Y[2])];rt=[(-x,y) for x,y in lf[::-1]];front=lf+rt
        base=[(-27.95,yl)]+front+[(27.95,yr),(wR[0]+.2,yr),(wR[0]+.2,yb),(wL[1]-.2,yb),(wL[1]-.2,yl)]
        if lv>=0:top(b,[P_(R0-1.,t) for t in range(-90,-17,12 if lv<1 else 9)]+[(-8.,-27.),(-8.,-21.),(8.,-21.),(8.,-27.)]+[P_(R0-1.,t) for t in (range(30,91,12) if lv<1 else range(18,91,9))]+[(R0-1.,yr),(-R0+1.,yl)],ZL0-.02,'tz_terr')
        for a,c in zip(front,front[1:]) if lv>=0 else ():
            L=math.dist(a,c)
            if abs(a[0])<8.1 and abs(c[0])<8.1:continue
            with edge(b,a,c):
                zg=ZL0+(ZL1-ZL0)*.80
                q(b,0,L,ZL0-.02,zg,0,'tz_low');q(b,0,L,zg,ZR,0,'tz_white')
                if lv>=0 and L>3:
                    n=max(2,round(L/1.9));b.box(0,L,-.06,0,zg-.12,zg,'tz_frame','n');b.box(0,L,-.06,0,ZL0+.75,ZL0+.85,'tz_frame','n')
                    for i in range(n+1):x=.05+(L-.1)*i/n;b.box(x-.05,x+.05,-.07,0,ZL0-.02,zg-.12,'tz_frame','nbt')
                    if lv>0:
                        for i in range(n):x=.05+(L-.1)*i/n;q(b,x+.06,x+(L-.1)/n-.06,ZL0+.87,zg-.14,-.02,rng.choice(('tz_g1','tz_g2','tz_g3')))
        top(b,base if lv>=0 else [(-R0+1.1,yl)]+[P_(R0-1.1,t) for t in range(-90,91,15)]+[(R0-1.1,yr),(wR[0]+.2,yr),(wR[0]+.2,yb),(wL[1]-.2,yb),(wL[1]-.2,yl)],ZR,'roof_pale')
        if lv>=0:under(b,base,ZR-.02,'tz_soff')                               # its lower side shows between the louvres from the road
        for l in(front[:7],front[7:]) if lv>=0 else ():b.sweep(l,[(0,ZR-.02),(0,ZP-.25),(.05,ZP-.25),(.05,ZP-.1),(-.3,ZP-.1),(-.3,ZR)],'tz_white')
        if lv>0: # white beams from the top storey to the ring, over the terraces
            for sg in(-1,1):
                for t in(24.2,33.,41.8,50.6,59.4,68.2):
                    d=P_(1,sg*t);k=min([u for u in range(150,285) if not any((abs(d[0]*u/10)<=xx and d[1]*u/10>=yy) for xx,yy in((X[0],Y[0]),(X[1],Y[1]),(X[2],Y[2])))] or [0])/10
                    if 0<k<R0-2.2:
                        with b.at(0,0,0,sg*t):b.box(-.16,.16,-(R0-1.1),-k+.3,ZL1+.02,ZL1+.42,'tz_white','sn')
        # rear wall between the wings (inferred: plain, small service windows)
        nr=len(lv_)>8;fl=[-F]+([4.9,9.9,ZL0] if nr or TL else []);fl=[-F,4.9,9.9]+([14.9] if not TL else [])+[ZP-.1];rx0,rx1=wL[1]-.2,wR[0]+.2;Lr=rx1-rx0
        side(b,rx0,wL[3]-.1,yb,-F,ZP-.1,'tz_white',-1);side(b,rx1,wR[3]-.1,yb,-F,ZP-.1,'tz_white',1);b.box(rx0,rx0+.3,wL[3]-.1,yb,ZR,ZP-.1,'tz_white','bw');b.box(rx1-.3,rx1,wR[3]-.1,yb,ZR,ZP-.1,'tz_white','be')
        with edge(b,(rx1,yb),(rx0,yb)):
            for k,(z0,z1) in enumerate(zip(fl,fl[1:])):
                n=9 if lv>=0 else 0;x=0
                if not n:q(b,0,Lr,z0,z1,0,'tz_white');continue
                for j in range(n):
                    xc=Lr*(j+.5)/n;o=(xc-1.1,xc+1.1,z0+(1.4 if k else 1.8),z0+(3.3 if k else 3.9));y=hole(b,Lr*j/n,Lr*(j+1)/n,z0,z1,'tz_white',o,0,min(lv,1));lights(b,*o,y,min(lv,1),[(k_/3,(k_+1)/3,0,1,rng.choice(('tz_g1','tz_g2'))) for k_ in range(3)])
                if lv>0 and k:b.box(0,Lr,-.08,0,z0-.1,z0+.1,'tz_led','n')
            b.box(0,Lr,.0,.3,ZR,ZP-.1,'tz_white','bsn' if 0 else 'bs')
        # wings beside the drum: same tile, parapet leaning outwards
        HW=ZP+cfg['hw']
        for sg,(x0,x1,y0,y1) in((-1,wL),(1,wR)):
            xo,xi=(x1,x0) if sg>0 else (x0,x1);le=1.15;zc=HW-(1.6 if TL else 2.3);Q=R(x0,x1,y0,y1);b.prism(Q,-F,4.9 if TL else zc,'tzk_tb' if TL else tile,top=False)
            if TL:b.prism(Q,4.9,zc,tile,top=False)
            xl=xo+sg*le;U=R(min(xi,xl),max(xi,xl),y0,y1)
            for (a,c),(d,e) in zip(zip(Q,Q[1:]+Q[:1]),zip(U,U[1:]+U[:1])):b.face([(*a,zc),(*c,zc),(*e,HW),(*d,HW)],tile)
            I=R(U[0][0]+.3,U[1][0]-.3,y0+.3,y1-.3);b.fill([(*p,HW) for p in U],'tz_led',[[(*p,HW) for p in I]]);J=R(x0+.3,x1-.3,y0+.3,y1-.3);top(b,J,HW-1.6,'roof_mid')
            for (a,c),(d,e) in zip(zip(J,J[1:]+J[:1]),zip(I,I[1:]+I[:1])):b.face([(*c,HW-1.6),(*a,HW-1.6),(*d,HW),(*e,HW)],'tz_led')
            ks=range(1 if lv>0 else 1,int((HW-1)/2.5))
            for (a,c),n in zip(((Q[0],Q[1]),(Q[1],Q[2]),(Q[2],Q[3]),(Q[3],Q[0])),(1,2,1,2)):
                L=math.dist(a,c)
                if (sg>0 and a[0]==x0 and c[0]==x0) or (sg<0 and a[0]==x1 and c[0]==x1):continue
                with edge(b,a,c):
                    for k in range(int((zc+.2)/2.5)+1):
                        z=2.5*k-.1
                        if lv>0 and k:b.box(0,L,-.012,0,z-.03,z+.03,'tz_joint','nwe')
                        if lv>=0 and z+2.2<zc:
                            for j in range(n):
                                xc=(L*.72 if (a[0]<c[0])==(sg>0) else L*.28) if n==1 else L*(.36+.28*j);b.box(xc-.7,xc+.7,-.03,0,z+.55,z+2.05,'tz_frame','n')
                                q(b,xc-.63,xc-.03,z+.62,z+1.98,-.045,'tz_g2');q(b,xc+.03,xc+.63,z+.62,z+1.98,-.045,'tz_g1')
        # ---- the frontispiece
        zj=[cfg['j0']+cfg['jp']*k for k in range(cfg['rows']+1)];HT=zj[-1];TT=HT+2.6;ln=1.15;YI=YF+3.2;RF=HT+1.1;CR='tzk_crn' if TL else tile;up=.18 if TL else 0
        for sg in(-1,1):
            a,c=(XA,XB) if sg>0 else (-XB,-XA)
            for k in range(cfg['rows']):
                z0,z1=zj[k],zj[k+1];o=(5.72,7.52) if sg>0 else (-7.52,-5.72);o=(*o,z1-.35-1.82,z1-.35);zz=-F if k==0 else z0
                y=hole(b,a,c,zz,z1,'tzk_tb' if TL and k<2 else tile,o,YF,lv)
                if lv<=0:lights(b,*o,YF-.02,0,[(0,1,0,1,'tz_g2' if TL else 'tz_purp')])
                elif TL:
                    g=lambda:rng.choice(('tz_g4','tz_g4','tz_g3') if k>2 else ('tz_g1','tz_g2','tz_g3','tz_g3'));w=.61;U=((0,w),(w,1)) if sg<0 else ((0,1-w),(1-w,1))
                    if k==0:U=((0,.5),(.5,1));g=lambda:'tz_g1'
                    lights(b,*o,y,lv,[(u0,u1,v0,v1,g()) for u0,u1 in U for v0,v1 in((0,.5),(.5,1))])
                else:
                    lo,hi=('tz_low','tz_low') if k==0 else rng.choice((('tz_purp','tz_purp3'),('tz_purp','tz_purp3'),('tz_purp2','tz_purp2')));op=k>0 and rng.random()<.24
                    lights(b,*o,y,lv,[(0,1,0,.54,lo),(0,.5,.54,1,'tz_deep' if op else hi),(.5,1,.54,1,'tz_deep' if op else hi)])
                    if op:
                        for u in(0,.9):flap(b,o[0]+u+.04,o[0]+u+.86,o[3]-.05,.8,y-.03,hi)
                if k==0 and lv>1 and not TL:
                    for i in range(1,7):x=o[0]+1.8*i/7;b.box(x-.012,x+.012,y-.1,y-.08,o[2]+.05,o[3]-.05,'tz_frame','bt')
                if lv>0:b.box(a,c,YF-.008,YF,z1-.026,z1+.026,'tz_joint','n');sx=XB*sg;b.box(min(sx,sx+sg*.008),max(sx,sx+sg*.008),YF,YK,z1-.026,z1+.026,'tz_joint','w' if sg>0 else 'e')
            # crown: only its front leans, 1.15 m
            fr=[(a,YF,HT+up),(c,YF,HT+up),(c,YF-ln,TT),(a,YF-ln,TT)];b.face(fr,CR);q(b,a,c,HT,HT+up,YF,tile)
            for x,s2 in((sg*XB,sg),(sg*XA,-sg)):
                yk=YK if s2==sg else YI+.4;g=[(x,YF,HT),(x,yk,HT),(x,yk,TT),(x,YF-ln,TT)]+([(x,YF,HT+up)] if up else []);b.face(g if s2>0 else g[::-1],CR)
            [(side(b,sg*XB,YF,YK,z0,z1,m,sg),side(b,sg*XA,YF,YI,z0,z1,m,-sg)) for z0,z1,m in(((-F,zj[2],'tzk_tb'),(zj[2],HT,tile)) if TL else ((-F,HT,tile),))]
            t=.3;ai,ci=a+t,c-t;yi=YI+.4
            b.fill([(a,YF-ln,TT),(c,YF-ln,TT),(c,yi,TT),(a,yi,TT)],'tz_led',[[(ai,YF-ln+t,TT),(ci,YF-ln+t,TT),(ci,yi-t,TT),(ai,yi-t,TT)]])
            zf=HT+1.0;yq=YF-ln*.4+t;b.face([(ai,yq,zf),(ci,yq,zf),(ci,yi-t,zf),(ai,yi-t,zf)],'roof_mid');b.face([(ci,yq,zf),(ai,yq,zf),(ai,YF-ln+t,TT),(ci,YF-ln+t,TT)],'tz_led');q(b,ai,ci,zf,TT,yi-t,'tz_led')
            b.face([(ai,yq,zf),(ai,yi-t,zf),(ai,yi-t,TT),(ai,YF-ln+t,TT)],'tz_led');b.face([(ci,yi-t,zf),(ci,yq,zf),(ci,YF-ln+t,TT),(ci,yi-t,TT)],'tz_led');b.face([(c,yi,RF),(a,yi,RF),(a,yi,TT),(c,yi,TT)],CR)
            xs=sg*XB;xn=xs-sg*.3;b.face([(min(xs,xn),yi,TT),(max(xs,xn),yi,TT),(max(xs,xn),YK,TT),(min(xs,xn),YK,TT)],'tz_led');side(b,xn,yi,YK,RF,TT,'tz_led',-sg)
            if TL and lv>0:
                for d in(-.18,.18):x=(a+c)/2+d;b.box(x-.13,x+.13,YF-ln+.0,YF-ln+.22,TT+.22,TT+.46,'tz_frame');b.box(x-.02,x+.02,YF-ln+.08,YF-ln+.12,TT,TT+.22,'tz_frame','bt')
        b.face([(XB,YK,ZR-.1),(-XB,YK,ZR-.1),(-XB,YK,TT),(XB,YK,TT)],tile);b.face([(-XB+.3,YK-.3,RF),(XB-.3,YK-.3,RF),(XB-.3,YK-.3,TT),(-XB+.3,YK-.3,TT)],'tz_led');b.face([(-XB,YK-.3,TT),(XB,YK-.3,TT),(XB,YK,TT),(-XB,YK,TT)],'tz_led')
        top(b,[(-XB+.05,YF+.2),(XB-.05,YF+.2),(XB-.05,YK-.05),(-XB+.05,YK-.05)],RF,'roof_pale')
        # the opening between the towers
        zl0,zl1=cfg['lint'];b.box(-XA,XA,YF+.02,YF+2,zl0,zl1,'tz_bar','we');y0,y1=YF+.02,YF+.5;BM='tz_bar';zs=cfg['soff'];yc=YF+.75;yr_=YF+3.1;zbx=cfg['box']
        def curtain(z0,z1,y,H,V,gl):
            q(b,-XA,XA,z0,z1,y,gl[0])
            if lv<0:return
            for z in H:b.box(-XA,XA,y-.07,y,z-.045,z+.045,'tz_frame','nwe')
            for x in V:b.box(x-.045,x+.045,y-.07,y,z0,z1,'tz_frame','nbt')
            if lv>0:
                HH=[z0]+list(H)+[z1];VV=[-XA]+list(V)+[XA]
                for a,c in zip(HH,HH[1:]):
                    for d,e in zip(VV,VV[1:]):
                        if rng.random()<.45:q(b,d+.04,e-.04,a+.04,c-.04,y-.01,rng.choice(gl))
        MW=.024 if TL else .045;BL=('tz_blue','tz_blue','tz_blue2','tz_blue','tz_deep')
        q(b,-XA,XA,zs,zl0,yc,'tz_blue')                                       # upper wall: three lights to each half, their cross bars staggered (2020, 2025, 2026)
        if lv>=0:
            b.box(-XA,XA,yc-.07,yc,zs,zs+.12,'tz_frame','nwe');b.box(-XA,XA,yc-.07,yc,zl0-.1,zl0,'tz_frame','nwe')
            for sg in(-1,1):
                for i,V in enumerate(((.5,),(.28,.7),(.42,.85)) if TL else ((.505,),(.3,.505),(.22,.505,.84))):
                    x0,x1=XA-1.17*i,XA-1.17*(i+1) if i<2 else .1;vv=[0,*V,1];b.box(sg*x0-MW,sg*x0+MW,yc-.075,yc,zs+.12,zl0-.1,'tz_frame','nbt') if i else None
                    for v0,v1 in zip(vv,vv[1:]):
                        za,ze=zs+(zl0-zs)*v0,zs+(zl0-zs)*v1;b.box(min(sg*x0,sg*x1),max(sg*x0,sg*x1),yc-.07,yc,ze-MW*.75,ze+MW*.75,'tz_frame','nwe') if v1<1 else None
                        if lv>0 and rng.random()<.35:q(b,min(sg*x0,sg*x1)+.05,max(sg*x0,sg*x1)-.05,za+.05,ze-.05,yc-.01,'tz_blue2')
        under(b,[(-XA,yc),(XA,yc),(XA,yr_),(-XA,yr_)],zs,'tz_soff')
        curtain(-F,zs,yr_,cfg['rh'],[-2.45,-1.25,-.06,1.25,2.45],BL)
        for z0,z1 in cfg['span']:b.box(-XA,XA,yr_-.12,yr_-.075,z0,z1,'tz_led','nwe')
        side(b,-XA,YI,yr_+.1,-F,zs,tile,1) if yr_+.1>YI else None;side(b,XA,YI,yr_+.1,-F,zs,tile,-1) if yr_+.1>YI else None
        if TL:
            zc=13.87;ro,ri=3.63,3.24;n=56 if lv>1 else 36 if lv>0 else 24 if lv==0 else 12;ci=lambda r:[(r*math.cos(2*math.pi*i/n),zc+r*math.sin(2*math.pi*i/n)) for i in range(n)]
            b.xz(ci(ro),y0-.03,y1+.05,BM,[ci(ri)]);h=[(4.85,5.24),(6.47,6.88),(8.13,8.54),(9.74,10.18),(12.62,13.02)];b.box(-.215,.215,y0+.01,y1,h[0][1],zl0,BM,'bt')
            for sg in(-1,1):t=math.radians(43.5);beamx(b,0,zc+.1,sg*3.4*math.cos(t),zc+.1+3.4*math.sin(t),.42,y0+.015,y1-.01,BM);b.box(sg*1.92-.19,sg*1.92+.19,y0+.012,y1-.012,h[0][0]-.12,h[-1][0],BM,'t')
            for k,(a,c) in enumerate(h):b.box(-XA,XA,y0+(.004 if k<4 else .02),y1+(.12 if k<4 else -.02),a,c,BM,'we' if lv>=0 else 'wentb')
            b.box(-1.74,1.74,y0+.02,y0+.14,h[0][1],h[1][0],'tz_white','bt')
            if lv>0:glyphs(b,'TL',5.36,y0-.09,y0+.012,'tz_gold')
            else:q(b,-1.5,1.5,5.5,6.3,y0+.012,'tz_gold') if lv==0 else None
            if lv>0:
                for sg in(-1,1):b.box(sg*3.3-.16,sg*3.3+.16,y0-.25,y0+.004,4.98,5.2,'tz_frame')
        else:
            zc=20.38;h=[(6.33,6.73),(7.99,8.37),(9.62,9.97),(11.24,11.62),(12.86,13.28),(14.51,14.89),(16.16,16.56),(17.8,18.18),(20.17,20.59)];n=48 if lv>1 else 32 if lv>0 else 18 if lv==0 else 10
            b.xz([(1.25*math.cos(2*math.pi*i/n),zc+1.25*math.sin(2*math.pi*i/n)) for i in range(n)],y0-.05,y1+.02,BM);b.box(-.225,.225,y0+.01,y1,h[0][0],zl0,BM,'t')
            for k,(a,c) in enumerate(h):b.box(-XA,XA,y0+(.004 if k<8 else .02),y1+(.2 if k<8 else -.02),a,c,BM,'we' if lv>=0 else 'wentb')
            if lv>0:glyphs(b,'ZJ',zbx+.12,YF-.42,YF-.31,'tz_gold');[lantern(b,sg*6.4,-40.5,-.12,lv) for sg in(-1,1)];[b.box(-2.0,2.0,YF-.335,YF-.27,z,z+.065,'tz_vest','') for z in ((zbx+.45,zbx+.905) if lv>0 else ())];[b.box(x-.03,x+.03,YF-.325,YF-.28,zbx,zbx+.95,'tz_vest','b') for x in((-1.95,0,1.95) if lv>0 else ())]
        # glazed entrance box across the opening
        xv,yv,zt=3.95,YF-.5,2.68;zb=zbx;b.box(-xv,xv,yv,yr_ if 0 else YF+.02,zb-.24,zb,'tz_vest','');under(b,[(-XA,YF),(XA,YF),(XA,yr_),(-XA,yr_)],zb-.24,'tz_soff');top(b,[(-XA,YF),(XA,YF),(XA,yr_),(-XA,yr_)],zb-.01,'tz_vest')
        q(b,-xv,xv,zt,zb-.24,yv+.12,'tz_deep');q(b,-xv,xv,0,zt,yv+.14,'tz_low')
        for sg in(-1,1):side(b,sg*(xv-.05),yv+.05,YF,0,zb-.24,'tz_deep',sg);b.box(sg*xv-.06,sg*xv+.06,yv,yv+.14,-F,zb-.24,'tz_vest','b');b.box(sg*xv-.06,sg*xv+.06,YF-.1,YF,-F,zb-.24,'tz_vest','b')
        b.box(-xv-.12,xv+.12,yv-.6,yv+.14,zt-.14,zt,'tz_vest')
        if lv>=0:
            for x in(-3.05,-1.52,0,1.52,3.05):b.box(x-.05,x+.05,yv+.02,yv+.12,zt,zb-.24,'tz_vest','nbt')
            if lv>0:
                for x0,x1 in((-3.0,-1.57),(-1.47,-.05),(.05,1.47),(1.57,3.0)):
                    if rng.random()<.7:q(b,x0,x1,zt+.04,zb-.28,yv+.11,rng.choice(('tz_g1','tz_g2','tz_g2')))
            if TL and lv<1:b.box(-xv+.12,xv-.12,yv-.02,yv+.05,.03,zt-.16,'tz_red')
            elif TL: # winter door curtains, March 2026
                n=14;w=2*(xv-.12)/n
                for i in range(n):
                    x=-xv+.12+w*i;d=.05 if i%2 else 0;b.box(x+.01,x+w-.01,yv-.02-d,yv+.05-d,.03,zt-.16,'tz_red','n' if 0 else '')
                    if lv>0:q(b,x+.1,x+w-.1,1.26,1.7,yv-.03-d,'tz_g1');q(b,x+.15,x+w-.15,1.82,1.89,yv-.03-d,'white')
            else:
                n=8;w=2*(xv-.35)/n
                for i in range(n+1):x=-xv+.35+w*i;b.box(x-.05,x+.05,yv+.02,yv+.14,0,zt-.14,'tz_vest','nbt')
                for i in range(n):
                    x=-xv+.35+w*i;q(b,x+(.09 if lv>0 else .04),x+w-(.09 if lv>0 else .04),.12,zt-.22,yv+.1,'tz_g2' if i%3 else 'tz_g3')
                    if lv>0:u=x+(w-.16 if i%2==0 else .13);b.box(u,u+.035,yv-.02,yv+.1,.8,1.6,'steel');b.box(x+.05,x+w-.05,yv+.03,yv+.1,.02,.12,'tz_vest','nbwe')
            if lv>0:
                for x in(-2.3,-.75,.75,2.3):b.box(x-.2,x+.2,yv-.63,yv-.6,zt-.13,zt-.01,'tz_plate','n')
        # ---- vent shafts, downpipe
        for x,y,r,h in SH if lv>=0 else SH[:1]:shaft(b,x,y,r,h,lv)
        if lv>0:
            for sg in(-1,1):b.tube((sg*(XB+.1),YK-7.1,-F),(sg*(XB+.1),YK-7.1,ZP-.3),.07,'tz_white',8)
        if not TL and lv>1:
            b.tube((0,YF+4.5,RF),(0,YF+4.5,RF+3.4),.03,'steel',6)
            for z,w in((2.6,.9),(3.1,.7)):b.box(-w,w,YF+4.48,YF+4.52,RF+z,RF+z+.03,'steel');b.box(-.02,.02,YF+4.5-w,YF+4.5+w,RF+z-.03,RF+z,'steel')
        if not TL and lv>=0:b.box(XB,XB+.55,YF+2.6,YF+4.2,HT+.9,HT+2.2,'acbox','w')
        # ---- roof
        cfg['kit'](s,b,ZR,lv,rng)
        # ---- terrace, steps, raised lawns behind the black stone wall
        ye=cfg['steps'];xs=4.4;b.box(-xs,xs,ye,YF+3.2,-F,-.0,'tz_step','bt');top(b,[(-xs,ye),(xs,ye),(xs,YF+3.15),(-xs,YF+3.15)],0,'tz_floor')
        for i in range(4):b.box(-xs,xs,ye-.36*(4-i),ye-.36*(3-i),-F,-F+.14*(i+1),'tz_step','bn')
        if lv>=0:
            for sg in(-1,1):b.box(sg*xs-.0 if sg>0 else -xs-.45,sg*xs+.45 if sg>0 else -xs,ye-1.6,ye+.2,-F,.08,'tz_blk','b')
        for O0,k in zip(TZ_BEDS[KY],TZ_K[KY]) if lv>=0 else ():
            rev=area(O0)<0;O=O0[::-1] if rev else O0;b.prism(O,-F,-.1,'tz_blk',top=False);top(b,O,-.1,'g_lawn')
            if lv>=0:K=[O0[-1]]+O0[:k];K=K[::-1] if rev else K;b.sweep(K,[(0,-.1),(.03,-.1),(.03,.04),(-.3,.04),(-.3,-.1)],'tz_cope');b.sweep(K,[(.3,-F),(.3,-F+.13),(0,-F+.13)],'tz_kerb')
        if lv>=0: # kerb of the traffic island before the forecourt
            O=TZ_ISLE[KY];O=O if area(O)>0 else O[::-1];b.sweep(O,[(.06,-F-.02),(.06,-F+.15),(.04,-F+.17),(-.14,-F+.17),(-.14,-F-.02)] if lv>0 else [(.06,-F-.02),(.06,-F+.17),(-.14,-F+.17),(-.14,-F-.02)],'tz_kerb',closed=True)
        b.pop()
    return f
def kit_tl(s,b,z,lv,rng):
    panels(b,-11.2,-2.,11.7,14.6,z,5,lv);panels(b,-10.5,10.5,-1.2,1.9,z,8,lv);panels(b,-11.5,10.5,-7.4,-4.2,z,8,lv)
    for x in(-14.,13.1):b.box(x-.65,x+.65,-23.3,-21.7,z-3.4,18.1,'tz_white','b')                               # white heads that show above the ring (two cameras)
    if lv<0:return
    b.box(14.,17.,5.,14.,z,z+1.3,'acbox','b');b.box(-18.5,-15.5,3.,12.,z,z+1.3,'acbox','b');b.box(5.,6.2,7.5,14.5,z,z+1.2,'steel','b');b.box(8.,9.4,7.5,14.5,z,z+1.8,'acbox','b')
    if lv>0:[s.ac(x,y,z+.35,2,'y') for x,y in((12.3,8.),(19.,-3.),(-21.,-2.),(-13.6,9.),(2.5,9.))]
def kit_zj(s,b,z,lv,rng):
    panels(b,-18.,17.5,.9,5.6,z,11,lv);panels(b,-18.,17.5,-11.6,-3.2,z,11,lv,.2);b.box(-6.,7.,-17.8,-13.,z,z+2.9,'tz_white','b');b.box(-1.4,2.6,-18.6,-12.4,z,z+4.,'tz_led','b')
    if lv<0:return
    for x,w in((-4.7,2.),(-2.2,1.2),(-.5,1.2),(2.2,2.2)):b.box(x-w/2,x+w/2,8.4,17.2,z+.45,z+1.7,'steel');b.box(x-w/2-.15,x+w/2+.15,7.2,8.6,z,z+2.1,'acbox','b')
    for x,y,w,d,h in((-15.,11.5,4.,3.4,2.),(-10.,12.,3.,4.,1.7),(8.5,10.5,4.,3.,2.1),(14.,12.5,4.,3.,1.6)):b.box(x-w/2,x+w/2,y-d/2,y+d/2,z,z+h,'acbox' if x<0 else 'tz_white','b')
    if lv>0:[s.ac(x,y,z+.35,2,'y') for x,y in((-18.6,9.5),(-7.2,8.6),(5.2,14.),(11.4,9.),(17.,8.5),(12.,-17.),(13.5,-14.2))]
TLY=house('桃李园',(139.6,806.),51.2,dict(j0=-.1,jp=2.5,rows=7,lev=(4.32,5.87,7.58,9.3,10.98,14.25,15.9),lint=(17.4,18.75),soff=12.75,ch=[14.4,16.],cv=[-2.75,-1.45,-.75,0,.75,1.45,2.75],rh=[4.9,6.5,7.6,9.0,10.0,11.4],span=[(9.65,10.4),(4.75,5.2)],box=4.72,
  cols=(14.7,33.6,52.5,71.4),yb=16.6,hw=1.2,wings=((-32.2,-20.5,4.8,16.),(20.5,32.2,4.8,16.)),steps=-42.2,kit=kit_tl))
ZJY=house('紫荆园',(360.3,900.8),1.9,dict(j0=-.11,jp=2.522,rows=9,lev=(4.43,6.02,7.65,9.13,10.86,12.5,14.04,15.87,19.04,20.54),lint=(22.63,23.77),soff=17.95,ch=[19.3,21.4],cv=[-2.45,-1.2,-.4,.4,1.2,2.45],rh=[5.2,6.9,8.4,9.9,11.4,13.2,14.9,16.4],span=[(9.75,10.3),(14.7,15.35)],box=4.95,
  cols=(16.8,32.4,48.,63.6,79.2),yb=19.,hw=2.4,wings=((-33.2,-20.3,5.2,15.),(18.9,31.4,9.,18.2)),steps=-45.4,kit=kit_zj))
SPEC={79696970:ZJY,79696971:TLY}
build=zone(SPEC)
