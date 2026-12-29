"""观畴园餐厅 = 万人食堂 (OSM 33432033).  Facts, photo list, solved cameras and what is inferred: research/b_guanchou.md.
Building frame: origin (-185.6,349.4), turned 3.83 deg; u east, v north, z above the forecourt.  The name front faces EAST (学堂路); second front SOUTH with a white terrace and two outdoor stairs; service court WEST.
Heights: string lines at the storey levels 6.05 and 10.95, main parapet 16.6, pylons 15.8, fascia 8.0-11.85, service wings in the west 19.2."""
from zkit import *
import glob as _g
def _h(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
SIZE.update(gc_brick=2)
PLAIN.update(gc_cop=(_h('D9D5C9'),.75,0),gc_white=(_h('E2DFD6'),.65,0),gc_wshade=(_h('C9C6BC'),.7,0),gc_stone=(_h('B3AB9E'),.8,0),gc_stoned=(_h('9A9388'),.85,0),gc_step=(_h('B8B0A2'),.8,0),gc_stepd=(_h('8F887C'),.85,0),gc_col=(_h('D5D0C2'),.6,0),
  gc_frk=(_h('2A2624'),.45,.2),gc_steel=(_h('8D9192'),.35,.5),gc_doorf=(_h('8E8D89'),.35,.45),gc_joint=(_h('1D2426'),.4,.2),gc_fin=(_h('C4DAD1'),.2,0),gc_find=(_h('A3BDB4'),.2,0),
  gc_g1=(_h('262F34'),.05,0),gc_g2=(_h('303B40'),.05,0),gc_g3=(_h('3E4C50'),.06,0),gc_g4=(_h('1F2C32'),.05,0),gc_sky=(_h('7E99AB'),.08,0),gc_curt=(_h('8F9390'),.5,0),
  gc_soff=(_h('E4DFD0'),.6,0),gc_soffl=(_h('B5AF9F'),.7,0),gc_lamp=(_h('FFF6DE'),.3,0),gc_pipe=(_h('DDD8CA'),.6,0),gc_dark=(_h('24201E'),.85,0),gc_perf=(_h('8E5A45'),.9,0),gc_conc=(_h('BFBBB0'),.85,0),gc_concd=(_h('8F8C84'),.88,0),
  gc_bronze=(_h('B08D45'),.36,.35),gc_text=(_h('A9A08A'),.5,0),gc_board=(_h('8FA6A0'),.15,.05),gc_colj=(_h('B4AE9F'),.7,0),gc_ribbon=(_h('8E8A83'),.45,.3),gc_plaque=(_h('17181A'),.25,0),gc_roof=(_h('74716A'),.92,0),gc_roofl=(_h('B5AFA2'),.9,0),gc_terr=(_h('CBBBA0'),.85,0),gc_eave=(_h('7A3B2C'),.7,0),gc_lodge=(_h('D8DAD8'),.6,0),gc_gate=(_h('6C7C8C'),.5,.2),gc_solar=(_h('5E6E7A'),.15,.1),gc_duct=(_h('A9AEB0'),.4,.4),gc_clear=(_h('B9CBCB'),.12,0),gc_tape=(_h('5B3F8C'),.5,0))
XK=next((p for p in _g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Xingkai.ttc')),'/System/Library/Fonts/Supplemental/Songti.ttc')
BR='gc_brick';L1,L2=6.05,10.95;ZP=1.48;HM=16.6;HPY=15.8;HW=19.2;HR=18.6;Z0=.65
XF,XM,XB=38.6,32.1,28.0;SY0,SY1,NY0,NY1=-19.9,-15.5,20.9,25.3;YS,YN=-23.3,28.3;UW=-32.2;UN=-28.8
GLS=(('gc_g1',4),('gc_g2',4),('gc_g4',3),('gc_sky',1),('gc_curt',1))
def Q(b,x0,x1,z0,z1,y,m,uv=None):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,uv)
def pick(r,g=GLS):
    t=r.random()*sum(w for _,w in g)
    for n,w in g:
        t-=w
        if t<=0:return n
    return g[0][0]
def soldier(b,x0,x1,z0,z1,y=0):
    """course of bricks on end"""
    if LV<1:return
    Q(b,x0,x1,z0,z1,y-.006,BR,[((z0 if i<2 else z1)/2,(x0 if i in(0,3) else x1)/2) for i in range(4)])
def line(b,x0,x1,z,y=0,h=.085):
    if LV<0:return
    b.box(x0,x1,y-.02,y,z-h/2,z+h/2,'gc_white','n');soldier(b,x0,x1,z+h/2,z+h/2+.24,y);soldier(b,x0,x1,z-h/2-.24,z-h/2,y)
def win(b,x0,x1,z0,z1,y,rng,nu=2,nl=2,mid=None,rev=.2,fr='gc_frk',rm=BR,sill='gc_stone',low=None,g=GLS):
    """window in a hole of the wall plane y: reveal, dark frame, nu lights above the rail at `mid`, nl below; low: extra rail (lower fixed lights)"""
    if LV<0:Q(b,x0,x1,z0,z1,y-.03,pick(rng,g));return
    r=y+rev;b.face([(x0,y,z0),(x0,r,z0),(x0,r,z1),(x0,y,z1)],rm);b.face([(x1,y,z1),(x1,r,z1),(x1,r,z0),(x1,y,z0)],rm);b.face([(x0,y,z1),(x0,r,z1),(x1,r,z1),(x1,y,z1)],rm)
    if sill and LV>0:b.box(x0-.04,x1+.04,y-.05,r,z0-.09,z0,sill,'n')
    else:b.face([(x0,y,z0),(x1,y,z0),(x1,r,z0),(x0,r,z0)],sill or rm)
    f=.055;d=.05
    def bar(a,c,e,h,o=.0):
        if LV>0:b.box(a,c,r-d-o,r,e,h,fr,'n')
        else:Q(b,a,c,e,h,r-.03-o*.5,fr)
    bar(x0,x0+f,z0,z1);bar(x1-f,x1,z0,z1);bar(x0+f,x1-f,z0,z0+f);bar(x0+f,x1-f,z1-f,z1)
    zs=[z0+f]+([low] if low else [])+([mid] if mid else [])+[z1-f]
    for k,zz in enumerate(zs[1:-1]):bar(x0+f,x1-f,zz-.03,zz+.03,.004)
    for k,(a,c) in enumerate(zip(zs,zs[1:])):
        top=k==len(zs)-2;n=nu if top and mid else nl
        for i in range(n):
            u0,u1=x0+f+(x1-x0-2*f)*i/n,x0+f+(x1-x0-2*f)*(i+1)/n
            Q(b,u0,u1,a,c,r-.012,pick(rng,g) if LV>0 or i==0 else 'gc_g1')
            if i and (LV>0 or n<4):bar(u0-.022,u0+.022,a,c,.002)
def holes(b,x0,x1,z0,z1,m,O,y=0):
    """wall plane with bare rectangular holes (x0,x1,z0,z1)"""
    if LV<0:Q(b,x0,x1,z0,z1,y,m);return
    xs=sorted({x0,x1}|{v for o in O for v in o[:2] if x0<v<x1})
    for a,c in zip(xs,xs[1:]):
        z=z0
        for o in sorted((o for o in O if o[0]<(a+c)/2<o[1]),key=lambda o:o[2]):
            if o[2]>z+1e-4:Q(b,a,c,z,o[2],y,m)
            z=max(z,o[3])
        if z<z1-1e-4:Q(b,a,c,z,z1,y,m)
def plinth(b,x0,x1,O=()):
    P=[]
    for a,c in O:P.append((a,c))
    x=x0
    for a,c in sorted(P)+[(x1,x1)]:
        if a>x+.01 and LV<0:Q(b,x,a,0,ZP,-.03,'gc_stone')
        elif a>x+.01:
            b.box(x,a,-.05,0,0,ZP-(.09 if LV>0 else 0),'gc_stone','nbt' if LV>0 else 'nb')
            if LV>0:b.box(x-.0,a,-.085,0,ZP-.09,ZP,'gc_stone','n')
        x=c
    if LV>1:
        k=x0+.95
        while k<x1-.3:
            if not any(a-.05<k<c+.05 for a,c in P):Q(b,k-.006,k+.006,0,ZP-.09,-.052,'gc_stoned')
            k+=.95
def pipe(b,x,z1,z0=.35,hop=True,y=0,kick=0):
    """cream downpipe with sockets; kick: bend at the foot"""
    if LV<0:return
    n=8 if LV>0 else 5;b.tube((x,y-.12,z0+(.45 if kick else 0)),(x,y-.12,z1),.075,'gc_pipe',n)
    if kick:b.tube((x,y-.12,z0+.5),(x+kick,y-.16,z0+.05),.07,'gc_pipe',n)
    if LV>0:
        z=z0+1.6
        while z<z1-.3:b.box(x-.10,x+.10,y-.20,y,z-.05,z+.05,'gc_pipe','n');z+=2.4
        if hop:b.box(x-.14,x+.14,y-.26,y,z1-.02,z1+.24,'gc_pipe','n')
def perf(b,x0,x1,z0,z1,nx,nz,y=0):
    """panel of perforated brickwork"""
    if LV<1:Q(b,x0,x1,z0,z1,y,'gc_perf');return
    px,pz=(x1-x0)/nx,(z1-z0)/nz;H=[(x0+(i+.24)*px,x0+(i+.76)*px,z0+(j+.22)*pz,z0+(j+.78)*pz) for i in range(nx) for j in range(nz)]
    if LV>1:
        holes(b,x0,x1,z0,z1,BR,H,y);Q(b,x0,x1,z0,z1,y+.115,'gc_dark')
        for a,c,e,g in H:b.face([(a,y,e),(a,y+.11,e),(a,y+.11,g),(a,y,g)],BR);b.face([(c,y,g),(c,y+.11,g),(c,y+.11,e),(c,y,e)],BR);b.face([(a,y,e),(c,y,e),(c,y+.11,e),(a,y+.11,e)],BR);b.face([(a,y+.11,g),(c,y+.11,g),(c,y,g),(a,y,g)],BR)
    else:
        Q(b,x0,x1,z0,z1,y,BR)
        for h in H:Q(b,*h,y-.008,'gc_dark')
def slab(b,p,q,y0,y1,t,m):
    """sloped plate between (x,z) points p,q (top edge), t thick, across y0..y1"""
    if p[0]>q[0]:p,q=q,p
    b.xz([(p[0],p[1]-t),(q[0],q[1]-t),q,p],y0,y1,m)
def rails(b,p,q,z,zz=None,h=.86,y=.0,bay=1.75,m='gc_white',lowc=False):
    """white balustrade from p to q (plan), top of the deck z at p and zz at q: square posts, broad hand rail, two thin rails"""
    zz=z if zz is None else zz;L=math.dist(p,q)
    if L<.3:return
    if LV<0:return
    with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
        f=lambda x:z+(zz-z)*x/L;w=.07
        slab(b,(0,f(0)+h),(L,f(L)+h),-w,w,.10,m)
        for k in((.60,.34) if LV>0 else (.45,)):slab(b,(0,f(0)+k),(L,f(L)+k),-.035,.035,.07 if LV>0 else .16,m)
        n=max(1,round(L/bay))
        for i in range(n+1):
            x=min(max(L*i/n,.075),L-.075);o=.075 if LV>0 else .06
            b.xz([(x-o,f(x-o)),(x+o,f(x+o)),(x+o,f(x+o)+h-.09),(x-o,f(x-o)+h-.09)],-.055,.055,m)
# ================================================================== south and north fronts: eight bays between brick piers
P_=7.04;C0=-.5;BAYS=[C0+P_*(k-3.5) for k in range(8)];WB=5.09
def bayfront(b,xs,L,rng,south):
    """b in the frame of the wall (x along, -y outside); xs centres of the bays along x; ends keep a column of narrow windows"""
    r=.34;ZL=13.74;RW=5.5;zb=0. if south else ZP
    # pier plane: everything outside the recesses
    x=0;ends=[]
    for c in xs+[None]:
        a=(c-RW/2) if c is not None else L
        O=[]
        if c==xs[0] or c is None:                                                                                    # end walls with a slit of three windows
            k=(a-1.0) if c is not None else (x+1.0)
            if (a-x)>3:O=[(k-.42,k+.42,z0,z1) for z0,z1 in((1.9,4.35),(6.6,9.47),(11.5,13.7))]
        holes(b,x,a,ZP if not south or O else 0,ZL,BR,O)
        if not south or O:plinth(b,x,a)
        for o in O:win(b,*o,0,rng,1,1,o[3]-.75,rev=.2)
        x=(c+RW/2) if c is not None else L
    Q(b,0,L,ZL,HM-.4,0,BR);line(b,xs[0]-RW/2-(1.45 if xs[0]>4 else 0),xs[-1]+RW/2+(1.45 if L-xs[-1]>4 else 0),ZL+.055)
    soldier(b,0,L,HM-.74,HM-.42)
    for i,c in enumerate(xs):
        a,e=c-RW/2,c+RW/2;x0,x1=c-WB/2,c+WB/2;door=south and i in(1,6)
        O=[(x0,x1,6.57 if not door else 5.86,9.47)]+[(c+s*1.55-1.1,c+s*1.55+1.1,11.5,ZL-.04) for s in(-1,1)]+([(x0,x1,.5,4.45)] if south else [(x0,x1,1.9,4.35)])
        holes(b,a,e,0 if south else 0,ZL,BR,O,r)
        zj=0 if south else ZP;b.face([(a,0,zj),(a,r,zj),(a,r,ZL),(a,0,ZL)],BR);b.face([(e,r,zj),(e,0,zj),(e,0,ZL),(e,r,ZL)],BR)
        if not south:b.face([(a,-.05,0),(a,r-.05,0),(a,r-.05,ZP),(a,-.05,ZP)],'gc_stone');b.face([(e,r-.05,0),(e,-.05,0),(e,-.05,ZP),(e,r-.05,ZP)],'gc_stone')
        b.face([(a,0,ZL),(a,r,ZL),(e,r,ZL),(e,0,ZL)],'gc_white')
        if not south:b.box(a,e,r-.05,r,0,ZP,'gc_stone','nbew')
        o=O[0];g=GLS
        if door:
            win(b,*o,r,rng,6,3,8.14,g=(('gc_g1',3),('gc_g2',3),('gc_g3',2)))
            if LV>0:
                for t in(-.85,.0,.85):b.box(c+t-.04,c+t+.04,r+.06,r+.19,5.9,8.12,'gc_frk','n')
                b.tube((c-.1,r+.04,6.6),(c-.1,r+.04,7.6),.02,'gc_steel',5);b.tube((c+.1,r+.04,6.6),(c+.1,r+.04,7.6),.02,'gc_steel',5)
        else:win(b,*o,r,rng,6,3,8.14,low=7.3)
        if LV>0:b.box(o[0]-.06,o[1]+.06,r-.045,r,9.47,9.59,'gc_wshade','n');soldier(b,o[0]-.1,o[1]+.1,9.6,9.84,r)
        for o in O[1:3]:
            win(b,*o,r,rng,2,2,12.72)
            if LV>=0:b.box(o[0],o[1],r+.03,r+.17,12.60,12.84,'gc_white','ew')                                              # white transom bar
            if LV>0:                                                                                              # sunk panel under each window: a frame of shadow joints
                for q in((o[0]-.05,o[1]+.05,10.98,11.02),(o[0]-.05,o[1]+.05,9.98,10.02),(o[0]-.05,o[0]-.01,10.02,10.98),(o[1]+.01,o[1]+.05,10.02,10.98)):Q(b,*q,r-.005,'gc_dark')
        o=O[3]
        if south:
            win(b,*o,r,rng,4,4,3.35,g=(('gc_g1',3),('gc_g2',2),('gc_g4',3),('gc_curt',1)))
        else:win(b,*o,r,rng,4,4,3.55)
        if LV>0 and south and i in(2,5):
            for t in(-.75,.75):b.box(c+t-.05,c+t+.05,r+.05,r+.19,.5,3.33,'gc_frk','n')
    if LV>=0:                                                                                                    # light expansion joints on the piers
        for c,d in zip(xs,xs[1:]):
            m=(c+d)/2
            if LV>0:Q(b,m-.022,m+.022,5.9 if south else ZP,HM-.42,-.007,'gc_wshade')
# ================================================================== outdoor terrace and stairs (south)
DV=-27.2;ZD=5.8;UD=20.0
def terrace(b,rng):
    b=b;edge_=[(-UD,DV),(-11.,DV)]+[(-11+22*k/10,DV-.45-1.0*math.sin(math.pi*k/10)) for k in range(11)]+[(11.,DV),(UD,DV)]
    with b.at(C0,0):
        poly=edge_+[(UD,YS),(-UD,YS)]
        b.fill([(x,y,ZD) for x,y in poly],'gc_step');b.fill([(x,y,ZD-.62) for x,y in poly][::-1],'gc_wshade')
        b.sweep([(-UD,YS)]+edge_+[(UD,YS)],[(-.25,ZD-.98),(0,ZD-.98),(0,ZD-.28),(.09,ZD-.28),(.09,ZD+.05),(-.16,ZD+.05),(-.16,ZD),(-.25,ZD-.98)] if LV>0 else [(-.2,ZD-.98),(0,ZD-.98),(0,ZD+.05),(-.16,ZD+.05)][1 if LV<0 else 0:3 if LV<0 else 4],'gc_white')
        for p,q in zip(edge_,edge_[1:]):
            if math.dist(p,q)>.9:rails(b,p,q,ZD+.03)
        if LV>=0:
            for x in(-18.6,-11.6,-4.,4.,11.6,18.6):b.box(x-.29,x+.29,DV+.12,DV+.70,0,ZD-.98,'gc_white','bt')
            for x in(-18.6,-11.6,-4.,4.,11.6,18.6):b.box(x-.2,x+.2,DV+.7,YS+.3,ZD-1.15,ZD-.6,'gc_wshade','tn')
        # ground floor gallery: raised floor with a low white balustrade between the columns
        b.box(-UD,UD,DV+.1,YS+.35,0,.45,'gc_step','bn')
        if LV>=0:
            for x0,x1 in((-18.3,-11.9),(-11.3,-4.3),(4.3,11.3),(11.9,18.3)):rails(b,(x0,DV+.4),(x1,DV+.4),.45,h=.75)
            for i in range(2):b.box(-3.6,3.6,DV+.1-.34*(i+1),DV+.1-.34*i,0,.45-.15*(i+1),'gc_step','bn')
        # stairs: along the wall to a landing, then towards the lawn
        for sg in(-1,1):
            n1,n2=17,18;zl=2.95;a,c=UD,25.2;W0,W1=DV,YS-.45;e=28.6
            X=lambda x:sg*x
            def bx(x0,x1,*r):b.box(X(x0),X(x1),*r)
            t=(c-a)/n1;h=(ZD-zl)/n1
            slab(b,(X(a),ZD-.05),(X(c),zl-.05),W0,W1,.42,'gc_wshade')
            if LV>0:
                for i in range(n1):bx(a+t*i,a+t*(i+1)+.02,W0+.16,W1-.16,ZD-h*(i+1)-.17,ZD-h*(i+1),'gc_step','b')
            for y in(W0+.08,W1-.08):
                slab(b,(X(a),ZD+.12),(X(c),zl+.12),y-.09,y+.09,.62,'gc_white');rails(b,(X(a),y),(X(c),y),ZD+.1,zl+.1,h=.8)
            bx(c,e,W0,YS,zl-.62,zl,'gc_white','')
            if LV>=0:
                for x,y in((c+.35,W0+.4),(e-.35,W0+.4),(e-.35,YS-.7)):bx(x-.24,x+.24,y-.24,y+.24,0,zl-.62,'gc_white','bt')
            rails(b,(X(e-.09),W0),(X(e-.09),YS),zl);rails(b,(X(c),YS-.09-.0),(X(e),YS-.09),zl)
            run=6.3;t=run/n2;h=zl/n2
            with b.at(0,0,0,90):                                                                                 # x' runs north, -y' east: plan (x,y) -> (y,-x)
                yy=sorted((-X(c),-X(e)));slab(b,(W0-run,.0),(W0,zl-.05),yy[0],yy[1],.38,'gc_wshade')
                if LV>0:
                    for i in range(n2):b.box(W0-run+t*i,W0-run+t*(i+1)+.02,yy[0]+.18,yy[1]-.18,max(0,h*(i+1)-.17),h*(i+1),'gc_step','b')
                for y in(yy[0]+.09,yy[1]-.09):slab(b,(W0-run,.17),(W0,zl+.12),y-.09,y+.09,.6,'gc_white')
            for x in(c+.09,e-.09):rails(b,(X(x),W0-run),(X(x),W0),.17,zl+.1,h=.8)
# ================================================================== foyer front (east)
def behind(b,L,zf,y):
    """what shows through the glass, as muted flat shapes on the straight part of it (x>20): stair, upper floor, column, white panels and painted boards at the north end; places from the rays of sv13_e376 and sv13_e353"""
    if LV<1:return
    def P(q,m,d=.004):b.face([(x,y-d,z) for x,z in q],m)
    P(R(20.,29.4,5.05,5.70),'gc_v2');P([(22.0,Z0+.02),(23.0,Z0+.02),(29.4,5.05),(29.4,5.70),(28.9,5.70)],'gc_v5',.005)
    P([(23.5,Z0+.02),(26.2,Z0+.02),(26.2,2.55)],'gc_v4',.006)
    for d in(.40,.66,.92):P([(21.9,Z0+d),(28.9,5.55+d),(28.9,5.59+d),(21.9,Z0+d+.04)],'gc_v1',.007)
    P(R(28.55,29.15,Z0,zf),'gc_v1',.009);P(R(29.6,L-.1,4.15,5.75),'gc_v1',.006)
    for k in range(4):P(R(29.6+1.45*k+1.30,29.6+1.45*k+1.40,4.2,5.72),'gc_v2',.008)
    for k,m in enumerate(('gc_pan1','gc_pan3','gc_pan2','gc_pan1','gc_pan4','gc_pan3')):P(R(29.6+1.12*k,30.68+1.12*k,6.10,6.80),m,.006)
def foyer(b,rng):
    """b: x north from the south pylon, -y towards the street, y=0 the pylon fronts"""
    L=NY0-SY1;zf,zt=7.98,11.85;yb=XF-XB
    # fascia, .8 behind the pylons; a dark gap at both ends
    g=.10;Q(b,g,L-g,zf+.33,zt-.4,.8,BR);soldier(b,g,L-g,zt-.66,zt-.41,.8);soldier(b,g,L-g,zf+.33,zf+.58,.8)
    b.box(g,L-g,.72,1.25,zt-.42,zt,'gc_cop','');b.box(g,L-g,.74,1.25,zf,zf+.34,'gc_cop','');b.face([(L-g,1.25,zf),(g,1.25,zf),(g,1.25,zt),(L-g,1.25,zt)],'gc_conc')
    for x in(g,L-g):
        q=[(x,.8,zf+.33),(x,.8,zt-.4),(x,1.25,zt-.4),(x,1.25,zf+.33)];b.face(q if x>1 else q[::-1],BR)
    for x,s in((0.,1),(L,-1)):q=[(x,1.1,zf),(x+s*g,1.1,zf),(x+s*g,1.1,zt-.1),(x,1.1,zt-.1)];b.face(q if s>0 else q[::-1],'gc_dark')
    # soffit: cream strips with small lamps
    b.face([(0,1.2,zf+.05),(0,yb,zf+.05),(L,yb,zf+.05),(L,1.2,zf+.05)],'gc_soff')
    # glass wall: straight and 5.15 deep over the first nine metres, then a long S out to the fascia; plan read off the edge glass / soffit in four solved pictures (Commons, e344, e353, e376), good to .2 m
    GX,GY=(-9.,0.,8.6,9.4,10.7,12.3,13.6,15.,16.1,17.4,19.,21.,50.),(5.15,5.15,5.15,5.03,4.62,4.10,3.52,2.72,2.08,1.62,1.34,1.25,1.25)
    def g0(x):
        k=max(i for i in range(len(GX)-1) if GX[i]<=x or i==0);return GY[k]+(GY[k+1]-GY[k])*(x-GX[k])/(GX[k+1]-GX[k])
    gy=lambda x:sum(g0(x+d) for d in(-.8,-.4,0,.4,.8))/5
    N=24 if LV>0 else (12 if LV==0 else 7);D=[(.02+(L-.04)*k/200,gy(L*k/200)) for k in range(201)];A=[0.]                 # joints at equal steps along the curve
    for p,q in zip(D,D[1:]):A.append(A[-1]+math.dist(p,q))
    def al(t):
        k=min(next((i for i,a in enumerate(A) if a>=t),200),200) or 1;f=(t-A[k-1])/(A[k]-A[k-1]);return tuple(D[k-1][i]+(D[k][i]-D[k-1][i])*f for i in(0,1))
    G=[al(A[-1]*k/N) for k in range(N+1)]
    if LV>0:                                                                                                      # soffit: narrow boards that run from the fascia to the glass, one row of small lamps
        k=.30
        while k<21.:
            if gy(k)>1.3:b.face([(k-.012,1.25,zf+.044),(k-.012,gy(k),zf+.044),(k+.012,gy(k),zf+.044),(k+.012,1.25,zf+.044)],'gc_soffl')
            k+=.30
        for k in range(7):
            x=.62+1.93*k;b.lathe([(.0,zf+.035),(.085,zf+.035)][::-1],'gc_dark',8,x,2.5,smooth=False);b.lathe([(.0,zf+.030),(.055,zf+.030)][::-1],'gc_lamp',8,x,2.5,smooth=False)
    T1=(('gc_g1',4),('gc_g2',3),('gc_g4',2));T2=(('gc_g2',4),('gc_g3',3),('gc_g1',2))
    for k,(p,r_) in enumerate(zip(G,G[1:])):
        l=math.dist(p,r_)
        with edge(b,p,r_):
            if LV<0:Q(b,0,l,Z0,zf+.05,0,'gc_g1');continue
            sky=(('gc_g3',4),('gc_g2',3)) if k>N*.55 else T1
            for e,h,tt in((Z0,3.35,T1),(3.35,5.95,T1 if k<N*.55 else T2),(5.95,zf+.05,sky)):Q(b,0,l,e,h,0,pick(rng,tt))
            if LV>0:
                Q(b,.03,.03+(.10 if k<N*.4 else .17),Z0,zf+.04,-.012,'gc_find' if k<N*.4 else 'gc_fin');b.box(-.012,.012,-.024,0,Z0,zf+.05,'gc_joint','nbt')
                for zz in(3.35,5.95):b.box(0,l,-.018,0,zz-.012,zz+.012,'gc_joint','n')
                for zz in(Z0+.12,3.35,5.95,zf-.25):
                    if LV>1:b.ball(.045,0,-.05,zz,'gc_steel',6)
                    else:Q(b,-.045,.045,zz-.045,zz+.045,-.024,'gc_steel')
            else:Q(b,-.02,.13,Z0,zf+.05,-.006,'gc_find')
    b.box(0,L,.0,yb,0,Z0,'gc_step','nbs' if LV>=0 else 'nb')
    if LV<0:
        b.box(-1.,L+1.3,-4.2,0,0,Z0,'gc_step','nb');b.lathe([(.6,Z0),(.55,zf+.05)],'gc_col',8,7.03,2.2);b.box(.06,8.85,.43,5.,4.,4.3,'gc_white','');return
    behind(b,L,zf,gy(L))
    # doors: dark glass in grey steel, in front of the glass wall
    def doors(x0,n,y,w=1.17):
        """n leaves in pairs, a broad post between the pairs"""
        zt_=3.25;W=n*w;b.box(x0,x0+W,y,y+.5,zt_-.16,zt_+.02,'gc_doorf','n');b.box(x0,x0+W,y+.05,y+.5,Z0,zt_-.1,'gc_joint','nbts')
        for i in range(n):
            a=x0+w*i;Q(b,a,a+w,Z0,zt_-.16,y+.06,'gc_g4' if (i//2)%2 else 'gc_g1')
            h_=.075 if i%2==0 else .022;b.box(a-h_ if i else a,a+h_,y,y+.06,Z0,zt_-.16,'gc_doorf','nbt')
            if LV>0:
                b.box(a+.05,a+w-.05,y+.03,y+.06,Z0,Z0+.10,'gc_doorf','nb')
                if i%2:
                    for t in(.10,-.10):b.box(a+t-.012,a+t+.012,y-.03,y+.06,Z0+.95,Z0+.98,'gc_steel','');b.box(a+t-.012,a+t+.012,y-.03,y+.06,zt_-.8,zt_-.77,'gc_steel','');b.tube((a+t,y-.03,Z0+.75),(a+t,y-.03,zt_-.55),.018,'gc_steel',6)
                Q(b,a+.06,a+w-.06,Z0+1.0,Z0+1.07,y+.055,'gc_tape')
        b.box(x0+W-.07,x0+W,y,y+.06,Z0,zt_-.16,'gc_doorf','nbt')
    doors(1.55,4,gy(3)-.55)
    with edge(b,(9.35,4.78),(14.05,3.18)):doors(0,4,0,w=1.24)
    doors(30.05,4,gy(30)-.60)
    # white stone column with a flared foot
    cx,cy=7.03,2.2;sg=28 if LV>1 else 18 if LV>0 else 10;b.lathe([(.80,Z0),(.80,Z0+.09),(.75,Z0+.13),(.665,Z0+.22),(.62,Z0+.38),(.595,Z0+.75),(.575,Z0+2.2),(.55,zf-1.4),(.55,zf+.05)] if LV>0 else [(.78,Z0),(.62,Z0+.3),(.55,zf+.05)],'gc_col',sg,cx,cy)
    if LV>0:
        for k in range(1,8):z=Z0+.05+.98*k;q=(.598 if k<2 else .586 if k<3 else .572 if k<5 else .555);b.lathe([(q+.003,z),(q+.003,z+.014)],'gc_colj',sg,cx,cy)
    # hung canopy: glass below white steel, from the pylon to 1.8 m past the column and back to the glass wall [corners and rods triangulated from four pictures]
    x1,ya,yc,zc=8.85,.50,5.0,4.10
    b.box(.06,x1,ya-.07,ya+.07,zc-.02,zc+.20,'gc_white','');b.box(.06,x1,yc-.05,yc+.05,zc-.02,zc+.14,'gc_white','');b.box(x1-.10,x1,ya+.07,yc-.05,zc,zc+.14,'gc_white','sn')
    b.box(.10,x1-.02,ya+.12,yc-.10,zc-.17,zc-.145,'gc_clear','')
    if LV>0:
        for k in range(7):
            x=.55+1.30*k
            if abs(x-cx)<.62:continue
            with b.at(x,0,0,90):b.xz([(ya+.07,zc-.14),(yc-.05,zc-.14),(yc-.05,zc+.02),(ya+1.0,zc+.02),(ya+.07,zc+.12)],-.035,.035,'gc_white')
            b.box(x-.09,x+.09,ya-.02,ya+.16,zc-.13,zc-.06,'gc_ribbon','');b.ball(.055,x,ya+.06,zc-.20,'gc_steel',6)                      # small spotlights under the front beam
        for sx in(-1,1):
            x=cx+sx*1.32
            for y in(ya+.12,yc-.35):
                f=y<cy;b.tube((cx+sx*.36,cy+(-.45 if f else .45),6.12),(x,y,zc+.36),.045,'gc_white',6)
                with b.at(x,y,0,0):b.box(-.09,.09,-.11,.11,zc+.10,zc+.42,'gc_white','b')
                b.tube((cx+sx*.35,cy+(-.42 if f else .42),zc+.10),(x,y,zc+.20),.04,'gc_white',6)
        with b.at(cx,cy,0,0):b.lathe([(.60,zc-.02),(.66,zc-.02),(.66,zc+.12),(.60,zc+.12)],'gc_white',sg)
    # terrace floor; steps wrap round the corner of the pylon; planter in the middle; steps again at the north door
    # [foot of the steps 5.3 before the pylons in e344, Commons, Zhihu and e376; square corners; the wall between the flights stands 6.8 out]
    S1,S2,S3,YT=15.0,30.0,L+1.3,-4.2
    for i in range(4):
        o=.37*(3-i);zz=Z0*i/4;zu=Z0*(i+1)/4
        b.prism([(-.8-o,-.086),(-.8-o,YT-o),(S1,YT-o),(S1,0),(0,0),(0,-.086)],zz,zu,'gc_step');b.prism([(S2,0),(S2,YT-o),(S3+o,YT-o),(S3+o,-.086),(L,-.086),(L,0)],zz,zu,'gc_step')
        if LV>0:                                                                                                 # shadow under the nosing
            for a,c,y in((-.8-o,S1,YT-o),(S2,S3+o,YT-o)):Q(b,a,c,zu-.05,zu-.032,y-.003,'gc_stepd')
            for q in((-.8-o-.003,YT-o),):b.face([(q[0],-.1,zu-.05),(q[0],q[1],zu-.05),(q[0],q[1],zu-.032),(q[0],-.1,zu-.032)],'gc_stepd')
    yw=-6.8;b.box(S1,S2,yw,0,0,Z0,'gc_stone','nb');b.box(S1-.0,S2+.0,yw-.03,yw+.32,Z0,Z0+.10,'gc_step','b');b.box(S1,S1+.32,yw+.32,YT+.3,Z0,Z0+.10,'gc_step','bs');b.box(S2-.32,S2,yw+.32,YT+.3,Z0,Z0+.10,'gc_step','bs')
    if LV>1:
        for k in range(1,16):x=S1+.95*k;Q(b,x-.006,x+.006,0,Z0,yw-.003,'gc_stoned')
    # glazed notice board beside the south pylon [e344, e376, e353]
    if LV>0:
        with b.at(.30,1.05,0,90):
            for x in(0.,1.75):b.tube((x,0,Z0),(x,0,3.0),.035,'gc_steel',6)
            b.box(.10,1.65,-.03,.03,1.55,2.75,'gc_board','');b.box(.06,1.69,-.045,.045,2.75,2.81,'gc_steel','');b.box(.06,1.69,-.045,.045,1.49,1.55,'gc_steel','')
    if LV>0:
        for k in range(1,24):x=.0+1.5*k;yq=YT+.02 if x<S1 or x>S2 else -6.45;Q_=[(x-.006,yq,Z0+.004),(x+.006,yq,Z0+.004),(x+.006,1.1,Z0+.004),(x-.006,1.1,Z0+.004)];b.face(Q_,'gc_stepd')
        for k in range(5):                                                                                       # potted plants before the glass
            x=(14.3,17.4,21.1,23.2,26.2)[k];b.lathe([(.16,Z0),(.24,Z0+.34),(0,Z0+.35)],'gc_eave',8,x,.75,smooth=False)
            for j in range(11):
                t=j*2.4;c,q=math.cos(t),math.sin(t);h=.1*(j%3);f=[(x,.75,Z0+.34),(x+.20*c-.05*q,.75+.20*q+.05*c,Z0+.78+h),(x+.46*c,.75+.46*q,Z0+.72+h),(x+.20*c+.05*q,.75+.20*q-.05*c,Z0+.78+h)];b.face(f,'gc_leaf');b.face(f[::-1],'gc_leafd')
PLAIN.update(gc_v1=(_h('8A9896'),.12,0),gc_v2=(_h('4C5757'),.12,0),gc_v3=(_h('66726F'),.12,0),gc_v4=(_h('6E4434'),.12,0),gc_v5=(_h('38434A'),.12,0),gc_pan1=(_h('4F6670'),.12,0),gc_pan2=(_h('7C7763'),.12,0),gc_pan3=(_h('6E8389'),.12,0),gc_pan4=(_h('6C5148'),.12,0),gc_leaf=(_h('6E8A3E'),.7,0),gc_leafd=(_h('4F6B33'),.75,0),gc_rose=(_h('C2475C'),.6,0))
def pylon(b,y0,y1,rng,name):
    for i,(p,r_,L) in enumerate(edges(R(XB,XF,y0,y1))):
        side=(i==0 and name) or (i==2 and not name)                                                              # the outer flank carries the slit window beside the main wall
        with edge(b,p,r_):
            if i==3:Q(b,0,L,HM-2,HPY-.75,0,BR);continue
            O=[]
            if side:
                w0=XM-XB+.08 if i==0 else L-(XM-XB)-.08-1.15;O=[(w0,w0+1.15,ZP,13.1)]
            a,c=(XM-XB,L) if i==0 and side else ((0,L-(XM-XB)) if i==2 and side else (0,L))
            holes(b,0,L,ZP if side or i==1 else 0,HPY-.75,BR,O);plinth(b,a-(.05 if a==0 else 0),c+(.05 if c==L else 0)) if side or i==1 else None
            line(b,-.035,L+.035,HPY-1.08)
            for z in(L1,L2):
                for a,c in(((O[0][1],L+.035),) if O and i==0 else ((-.035,O[0][0]),) if O else ((-.035,L+.035),)):line(b,a,c,z)
            soldier(b,0,L,HPY-.99,HPY-.75)
            for o in O:
                n=9;win(b,*o,0,rng,1,1,None,rev=.28,sill=None,g=(('gc_g4',1),))
                if LV>=0:
                    b.box(o[0]-.12,o[1]+.12,-.05,0,o[3],o[3]+.17,'gc_white','n')
                    for k in range(1,n*1+1):
                        z=o[2]+(o[3]-o[2])*k/(n+1);b.box(o[0]+.05,o[1]-.05,.20,.27,z-.035,z+.035,'gc_frk','n') if LV>0 else Q(b,o[0],o[1],z-.04,z+.04,.24,'gc_frk')
                    if LV>0:
                        m=(o[0]+o[1])/2;b.box(m-.025,m+.025,.205,.27,o[2],o[3],'gc_frk','nbt')
                        for k in(2,5,7):z=o[2]+(o[3]-o[2])*(k+.5)/(n+1);b.face([(m+.05,.02,z-.42),(o[1]-.08,.02,z-.42),(o[1]-.08,.22,z+.45),(m+.05,.22,z+.45)],'gc_g3');b.face([(m+.05,.22,z+.45),(o[1]-.08,.22,z+.45),(o[1]-.08,.02,z-.42),(m+.05,.02,z-.42)],'gc_frk')
    b.sweep(R(XB,XF,y0,y1),[(0,HPY-.75),(.05,HPY-.75),(.05,HPY),(-.35,HPY),(-.35,HPY-.8)],'gc_cop',True);b.fill([(x,y,HPY-.6) for x,y in R(XB+.3,XF-.3,y0+.3,y1-.3)],'gc_roof')
def wing(b,q,skipE,rng,tag):
    """service wing in the west; q CCW outline"""
    for i,(p,r_,L) in enumerate(edges(q)):
        with edge(b,p,r_):
            east=abs(p[0]+24.5)<.01 and abs(r_[0]+24.5)<.01
            if east:Q(b,0,L,HM-2,HW-.55,0,BR);continue
            west=r_[1]<p[1]-.01 and abs(p[0]-r_[0])<.01;O=[];W=[];U=[]
            if west and abs(p[0]+31.2)<.01:
                a=L-2.45 if tag=='N' else .55;U=[(a,a+2.1)]
                O=[(U[0][0],U[0][1],L1+.18,15.75)]
                if tag=='S':W=[(1.0,3.0,.95,3.75),(5.0,7.0,.95,3.75)]
            if west and tag=='S' and abs(p[0]+32.2)<.01:W=[(.05,.95,ZP,13.1),(1.75,3.05,.9,3.75)]
            inner=(tag=='N' and i==0) or (tag=='S' and abs(p[1]+9.8)<.01 and abs(r_[1]+9.8)<.01)
            if inner:
                s=0 if tag=='S' else L-4.9;U=[(s+.25,s+2.4),(s+2.6,s+4.75)];O=[(u0,u1,L1+.35,17.0) for u0,u1 in U]
            holes(b,0,L,0,HW-.55,BR,O+W)
            for a,c in U:
                z0,z1=O[0][2:];n=4
                if LV<0:Q(b,a,c,z0,z1,-.02,'gc_perf');continue
                for k in range(n):
                    e,h=z0+(z1-z0)*k/n,z0+(z1-z0)*(k+1)/n;perf(b,a,c,e+(.13 if k else 0),h-(.13 if k<n-1 else 0),8,7,.12)
                    if k:b.box(a,c,-.01,.14,e-.13,e+.13,'gc_conc','new')
                b.face([(a,0,z0),(a,.12,z0),(a,.12,z1),(a,0,z1)],BR);b.face([(c,.12,z0),(c,0,z0),(c,0,z1),(c,.12,z1)],BR);b.face([(a,0,z1),(a,.12,z1),(c,.12,z1),(c,0,z1)],BR);b.face([(a,.12,z0),(a,0,z0),(c,0,z0),(c,.12,z0)],BR)
            for w in W:
                slit=w[3]>10;dr=w[2]==.9
                if slit:
                    win(b,*w,0,rng,1,1,None,rev=.25,sill=None,g=(('gc_g4',1),))
                    if LV>0:
                        for k in range(1,11):z=w[2]+(w[3]-w[2])*k/11;b.box(w[0]+.05,w[1]-.05,.17,.24,z-.03,z+.03,'gc_frk','n')
                elif dr:
                    win(b,*w,0,rng,2,2,3.05,rev=.3,sill=None,g=(('gc_g3',2),('gc_g1',1)))
                    if LV>0:
                        for x0,x1,z0,z1 in((w[0]+.1,w[1]-.1,4.25,4.29),(w[0]+.1,w[1]-.1,4.75,4.79)):Q(b,x0,x1,z0,z1,-.006,'gc_dark')
                else:win(b,*w,0,rng,1,2,2.55,rev=.25)
            if not inner:
                for z in((L1,L2,16.) if not W or west else (L1,L2,16.)):
                    if U and z==L2:
                        a,c=U[0];line(b,-.03,a,z) if a>.3 else None;line(b,c,L+.03,z)
                    elif W and W[0][3]>10 and z<13:line(b,W[0][1],L+.03,z)
                    else:line(b,-.03,L+.03,z)
            if west and tag=='S' and abs(p[0]+32.2)<.01:plinth(b,0,L,[(1.75,3.05)])
            if west and tag=='S' and abs(p[0]+32.8)<.01:plinth(b,0,L)
            if west and tag=='N' and LV>0:
                for x in(L-2.6,):
                    for q_ in((x,x+1.7,3.0,3.03),(x,x+1.7,3.9,3.93),(x,x+.03,3.03,3.9),(x+1.67,x+1.7,3.03,3.9)):Q(b,*q_,-.005,'gc_dark')
    b.sweep(q,[(0,HW-.55),(.05,HW-.55),(.05,HW),(-.35,HW),(-.35,HW-1.0)],'gc_cop',True);b.fill([(x,y,HW-.9) for x,y in q],'gc_roof')
def recess(b,rng):
    """perforated brick in a concrete grid between the two wings; b: x from north to south, -y west"""
    L=22.3;gw,pr=6.85,.875;z0,z1=L1+.35,17.0;zb=4.42
    Q(b,0,L,z1,HR-.45,0,BR);b.box(0,L,-.05,.35,HR-.45,HR,'gc_cop','');b.box(0,L,.0,.35,HM-2,HR-.45,BR,'tbs')
    Q(b,0,L,zb+.2,z0,0,BR);b.box(0,L,-.06,.3,zb,zb+.2,'gc_white','') if LV>=0 else Q(b,0,L,zb,zb+.2,0,'gc_white')
    for j in range(4):x=(gw+pr)*j;w=pr if 0<j<3 else 0;(b.box(x-pr,x,-.0,.4,0,zb,BR,'bt'),Q(b,x-pr,x,z0,z1,0,BR)) if 0<j<3 else None
    b.box(0,L,3.2,3.21,0,zb,'gc_concd','bnetw');b.face([(0,0,.01),(L,0,.01),(L,3.2,.01),(0,3.2,.01)],'gc_conc');b.face([(0,0,zb),(0,3.2,zb),(L,3.2,zb),(L,0,zb)],'gc_conc')
    b.face([(0,0,0),(0,3.2,0),(0,3.2,zb),(0,0,zb)],'gc_concd');b.face([(L,3.2,0),(L,0,0),(L,0,zb),(L,3.2,zb)],'gc_concd')
    if LV>=0:
        for x in(2.2,9.6,16.8):b.box(x,x+2.4,3.1,3.2,0,2.9,'gc_gate','nb')
    for j in range(3):
        a=(gw+pr)*j;c=a+gw
        if LV<0:Q(b,a,c,z0,z1,0,'gc_perf');continue
        for i in range(3):
            for k in range(4):
                e,h=z0+(z1-z0)*k/4,z0+(z1-z0)*(k+1)/4;p,q=a+gw*i/3,a+gw*(i+1)/3;perf(b,p+(.1 if i else 0),q-(.1 if i<2 else 0),e+(.13 if k else 0),h-(.13 if k<3 else 0),8,7,.16)
        for i in(1,2):x=a+gw*i/3;b.box(x-.1,x+.1,-.04,.17,z0,z1,'gc_conc','nbt')
        for k in(1,2,3):z=z0+(z1-z0)*k/4;b.box(a,c,-.02,.17,z-.13,z+.13,'gc_conc','new')
        b.face([(a,0,z0),(a,.16,z0),(a,.16,z1),(a,0,z1)],BR);b.face([(c,.16,z0),(c,0,z0),(c,0,z1),(c,.16,z1)],BR);b.face([(a,0,z1),(a,.16,z1),(c,.16,z1),(c,0,z1)],BR);b.face([(a,.16,z0),(a,0,z0),(c,0,z0),(c,.16,z0)],BR)
def yard(b,rng):
    """service court in the west: lodge, brick wall with pale coping and spikes, two steel gates, ramp and steps at the south wing"""
    b.box(-38.2,-31.21,0,9.5,0,4.1,'gc_lodge','bt');b.box(-38.7,-31.21,-.5,10.0,4.1,4.32,'gc_eave','')
    if LV>=0:
        for x0,x1,z0,z1,n in((1.0,2.9,1.75,3.4,3),(3.3,5.9,1.75,3.4,4),(6.3,8.7,1.75,3.4,3)):
            with b.at(-38.2,9.5,0,-90):
                b.box(x0-.06,x1+.06,-.04,0,z0-.06,z1+.06,'gc_white','n')
                for i in range(n):w=(x1-x0)/n;Q(b,x0+w*i+.03,x0+w*(i+1)-.03,z0,z1,-.045,'gc_g3' if i%2 else 'gc_g1')
        with b.at(-31.2,9.5,0,180):
            for x0 in(1.0,3.6):b.box(x0-.05,x0+1.7,-.04,0,1.7,3.45,'gc_white','n');Q(b,x0,x0+.8,1.75,3.4,-.045,'gc_g1');Q(b,x0+.85,x0+1.65,1.75,3.4,-.045,'gc_g3')
    U=-40.;H=2.25
    def fw(p,q,panels=True):
        L=math.dist(p,q)
        with edge(b,p,q):
            b.box(0,L,0,.26,0,H-.28,BR,'bt');b.box(-.04,L+.04,-.10,.36,H-.28,H,'gc_cop','');b.box(0,L,-.03,.29,0,.28,'gc_stoned','bt')
            if LV>0:
                n=max(1,round(L/3.1));w=L/n
                for i in range(n):
                    for s,y in((1,-.006),):
                        for r_ in((w*i+.4,w*(i+1)-.4,.5,.53),(w*i+.4,w*(i+1)-.4,1.72,1.75),(w*i+.4,w*i+.43,.53,1.72),(w*(i+1)-.43,w*(i+1)-.4,.53,1.72)):Q(b,*r_,y,'gc_dark')
                x=.15
                while x<L:b.box(x-.012,x+.012,.12,.145,H,H+.62,'gc_frk','b');x+=.16 if LV>1 else .32
                b.box(0,L,.12,.145,H+.42,H+.45,'gc_frk','')
    A=[(U,28.0),(U,15.3)],[(U,12.0),(U,0.0)],[(U,-1.9),(U,-10.7)],[(U,-10.7),(-31.2,-10.7)]
    for p,q in A:fw(p,q)
    for a,c,op in((15.3,12.0,1),(0.,-1.9,0)):
        n=2
        for s in(0,1):
            y=a if s==0 else c;w=(a-c)/2
            if op and s==0:b.box(U+.1,U+.1+w,y-.06,y,.08,2.35,'gc_gate','')                                          # north leaf stands open
            else:b.box(U+.1,U+.16,min(y,y+(w if s else -w)),max(y,y+(w if s else -w)),.08,2.35,'gc_gate','')
    if LV>0:
        for v in(16.4,10.5):
            with b.at(U,v,0,-90):b.box(0,1.3,-.03,0,1.35,1.62,'gc_white','n');[Q(b,.14+.18*i,.25+.18*i,1.44,1.53,-.034,'gc_gate') for i in range(6)]
    # ramp with white rail along the south wing, steps with cheek walls before its doors
    with b.at(-31.2,-10.96,0,-90):
        zz=.9;L=6.2;b.xz([(0,0),(L,0),(L,zz),(0,.02)],-1.6,0,'gc_stoned')
        if LV>=0:
            for h in((1.0,.7,.4) if LV>0 else (1.0,)):b.tube((.1,-1.5,h),(L,-1.5,zz+h),.03,'gc_white',6)
            for i in range(6):x=.1+(L-.1)*i/5;b.box(x-.025,x+.025,-1.53,-1.47,zz*x/L,zz*x/L+1.0,'gc_white','')
    b.box(-34.4,-32.2,-23.1,-17.16,0,.9,'gc_step','be')
    if LV>=0:
        for i in range(5):b.box(-34.4-.34*(i+1),-34.4-.34*i,-22.6,-18.2,0,.9-.15*(i+1),'gc_step','be')
        for v in(-18.2,-20.35,-23.1):b.box(-36.3,-34.2,v,v+.5,0,1.15,'gc_stone','b')
# ================================================================== roof
def roof(b,rng):
    z=HM-.75;q=[(UW,YS),(XM,YS),(XM,SY0),(XB,SY0),(XB,NY1),(XM,NY1),(XM,YN),(UN,YN),(UN,24.),(-24.4,24.),(-24.4,-21.),(UW,-21.)]
    cx0,cx1,cy0,cy1=-9.6,12.0,-9.8,12.6;zc=11.2;W=[(28.6,31.7,24.6+1.,27.9),(28.6,31.7,-22.9,-20.3)] if LV>=0 else []
    H=[R(cx0,cx1,cy0,cy1)]+[R(*w) for w in W];b.fill([(x,y,z) for x,y in q],'gc_roof',[[(x,y,z) for x,y in h][::-1] for h in H])
    for h,zd in zip(H,(zc,14.3,14.3)):
        for p,r_,L in edges(h[::-1]):
            with edge(b,p,r_):Q(b,0,L,zd,z,0,BR if zd==zc else 'gc_concd')
        b.fill([(x,y,zd) for x,y in h],'gc_roof')
    b.sweep([(UW,-21.02),*q[:8],(UN,24.02)],[(0,HM-.42),(.05,HM-.42),(.05,HM),(-.35,HM),(-.35,z)],'gc_cop')                       # not behind the service wings and the brick grid, which stand higher
    # things in the sunken court: plant rooms, light roofs, ducts
    b.box(cx0+.5,cx0+2.,1.,cy1-1.,zc,zc+2.4,'gc_roofl','b');b.box(5.,8.6,2.5,cy1-1.,zc,zc+2.2,'gc_terr','b')
    if LV>=0:
        for x in(-6.6,-2.6):b.lathe([(2.0,zc),(2.0,zc+1.9),(0,zc+2.3)],'gc_terr',10,x,-5.2)
        b.box(.5,6.2,-.6,2.4,zc,zc+1.7,'gc_duct','b');b.box(1.4,3.4,-8.4,-4.,zc,zc+1.4,'gc_duct','b');b.tube((1.6,-7.6,zc+1.3),(1.6,2.,zc+2.2),.22,'gc_duct',8);b.tube((2.8,-7.6,zc+1.3),(2.8,2.,zc+2.2),.22,'gc_duct',8);b.box(-6.,-1.6,4.5,8.5,zc,zc+2.6,'gc_concd','b')
        # three rows of collectors behind the service wall
        for y,n,x0 in((8.4,4,-23.9),(1.8,4,-23.9),(-5.6,3,-21.4)):
            for k in range(n):
                x=x0+3.*k;b.box(x+.08,x+2.8,y,y+3.6,z,z+.35,'gc_duct','bt');b.box(x+.08,x+2.8,y,y+3.6,z+.35,z+.38,'gc_solar','bnews');b.box(x+.08,x+.6,y+.02,y+3.58,z+.38,z+.44,'gc_white','b')
        for x,y,w,d in((-20.4,-14.,4.,3.),(-20.4,-17.9,4.,3.),(-12.8,-16.8,4.,3.1),(9.9,-16.9,6.2,3.4),(17.1,-16.9,4.1,3.4)):
            b.box(x,x+w,y,y+d,z+.25,z+1.9,'acbox','');b.box(x+.15,x+w-.15,y+.15,y+d-.15,z,z+.25,'gc_concd','bt')
            for k in range(int(w//2)):
                if LV>0:b.lathe([(.55,z+1.905),(.0,z+1.92)],'grille',12,x+1.+2*k,y+d/2,smooth=False)
        for x,y,w,d,h in((-20.3,16.2,3.3,2.8,1.3),(-15.2,16.4,3.2,2.8,1.3),(-20.,13.5,3.,1.4,1.),(11.6,17.2,7.,2.6,1.6),(12.4,13.,5.6,2.2,1.3),(20.,-11.6,3.2,2.,2.2),(-2.5,21.,3.,1.6,1.1)):b.box(x,x+w,y,y+d,z,z+h,'gc_duct' if h>1.2 else 'gc_concd','b')
        for x,y,h in((6.2,15.6,2.4),(4.8,18.2,1.8),(-9.,-20.,1.4),(1.,-20.6,1.4),(7.4,-19.8,1.4),(16.6,24.,2.2)):b.lathe([(.22,z),(.22,z+h),(.36,z+h),(.36,z+h+.18),(0,z+h+.3)],'gc_duct',8,x,y)
    # terrace over the foyer, square brick vents of the north wing
    zt=11.05;b.face([(XB,SY1,zt),(XF-1.25,SY1,zt),(XF-1.25,NY0,zt),(XB,NY0,zt)],'gc_terr')
    if LV>0:
        for k in range(1,24):y=SY1+1.517*k;b.face([(XB,y-.02,zt+.004),(XF-1.25,y-.02,zt+.004),(XF-1.25,y+.02,zt+.004),(XB,y+.02,zt+.004)],'gc_stoned')
    for x,y in((-31.7,20.6),(-28.6,13.6)):
        b.box(x-.45,x+.45,y-.45,y+.45,HW-.9,HW+2.1 if y>20 else HW+.35,'gc_conc','bt');b.box(x-.55,x+.55,y-.55,y+.55,HW+2.1 if y>20 else HW+.35,HW+2.3 if y>20 else HW+.5,'gc_stoned','')
def guanchou(s):
    b,rng=s.b,s.rng
    # ---- main walls
    with edge(b,(UW,YS),(XM,YS)):bayfront(b,[c-UW for c in BAYS],XM-UW,rng,True)
    with edge(b,(XM,YN),(UN,YN)):bayfront(b,[XM-c for c in BAYS[::-1]],XM-UN,rng,False)
    for p,q,k in(((XM,YS),(XM,SY0),0),((XM,NY1),(XM,YN),1)):                                                       # blank flanks beside the pylons, each with two cream downpipes
        L=math.dist(p,q)
        with edge(b,p,q):
            Q(b,0,L,ZP,HM-.42,0,BR);plinth(b,-.05 if not k else 0,L+(.05 if k else 0));line(b,0,L,HM-.75);soldier(b,0,L,HM-.66,HM-.42)
            pipe(b,.95 if not k else L-.95,15.6);pipe(b,2.05 if not k else L-2.05,9.75,hop=False)
    with edge(b,(XB,SY1),(XB,NY0)):                                                                              # wall above the foyer terrace
        L=NY0-SY1;Q(b,0,L,11.05,HM-.42,0,BR);line(b,0,L,HM-.75)
        if LV>=0:
            for k in range(6):x=3.6+5.84*k;win(b,x-1.3,x+1.3,12.2,14.6,-.02,rng,2,2,13.9,rev=.05,sill=None)
        Q(b,0,L,Z0,8.05,.0,'gc_dark')
    for p,q in(((XM,SY0),(XB,SY0)),((XB,NY1),(XM,NY1))):                                                          # upper strip of the main parapet over the pylon roofs
        with edge(b,p,q):Q(b,0,XM-XB,HPY-.8,HM-.42,0,BR)
    for p,q in(((UN,YN),(UN,24.)),((UW,-21.),(UW,YS))):
        L=math.dist(p,q)
        with edge(b,p,q):
            Q(b,0,L,ZP if q[0]==UW else 0,HM-.42,0,BR);[line(b,0,L,z) for z in(L1,L2,HM-.75)]
            if q[0]==UW:plinth(b,0,L);pipe(b,1.35,15.4,1.0,kick=.55)
    pylon(b,SY0,SY1,rng,True);pylon(b,NY0,NY1,rng,False)
    with b.at(XF,SY1,0,90):
        foyer(b,rng)
        if LV>=0:
            for i,t in enumerate('观畴园'):text(b,t,-2.24,0,(9.12,7.93,6.68)[i],1.40,'gc_bronze',XK,.075)                      # running script, bronze, right of the middle of the pylon
            b.box(-4.10,-3.32,-.085,-.05,.56,1.10,'gc_plaque','n')
            if LV>1:
                text(b,'观畴园',-3.71,-.086,.985,.075,'gc_text',XK,.003,1.6)
                for k in range(8):Q(b,-4.02,-3.40 if k<7 else -3.72,.925-.042*k,.935-.042*k,-.0865,'gc_text')
    terrace(b,rng)
    wing(b,[(-24.5,-21.),(-24.5,-9.8),(-31.2,-9.8),(-31.2,-17.2),(-32.8,-17.2),(-32.8,-18.1),(-32.2,-18.1),(-32.2,-21.)],0,rng,'S')
    wing(b,[(-31.2,12.5),(-24.5,12.5),(-24.5,24.),(-33.2,24.),(-33.2,19.1),(-31.2,19.1)],0,rng,'N')
    with edge(b,(-24.5,12.5),(-24.5,-9.8)):recess(b,rng)
    yard(b,rng);roof(b,rng)
