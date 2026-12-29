"""主楼 group. Dimensions come from a camera solve on Commons photos (Main building ... .JPG, ... 2.JPG, 清華大學自動化系系館中央主樓, 清華大學西主樓): +-0.2 m.
中央主楼 frame: x across the axis (0 = axis), y=0 the south face of the two end wings, y north, z=0 the plaza."""
from zkit import *
SIZE.update(zl_stone=4.07,zl_stone4=4.23,zl_span=4.07,zl_white=4,zl_step=3.965,zl_step2=3.965,zl_pave=3.6)
PLAIN.update(z_frame=((.23,.205,.165),.45,.1),z_framed=((.030,.038,.035),.4,.1),z_brown=((.075,.036,.026),.45,0),z_glassg=((.050,.060,.053),.07,0),z_glassm=((.090,.108,.094),.10,0),z_crown=((.135,.180,.155),.07,0),z_decal=((.30,.30,.27),.6,0),z_blind=((.19,.225,.205),.22,0),z_pale=((.27,.30,.33),.10,.45),
  z_felt=((.185,.185,.165),.92,0),z_brass=((.45,.31,.10),.33,.75),z_soffit=((.36,.32,.26),.85,0),z_edge=((.33,.34,.31),.6,.1),z_rust=((.30,.125,.055),.8,0),z_dish=((.70,.70,.68),.45,0),z_bluegl=((.045,.080,.090),.08,.1),z_barrel=((.09,.21,.29),.12,.1),z_lampgl=((.62,.60,.52),.3,0),z_mesh=((.46,.45,.42),.6,.1))
def q(b,x0,x1,z0,z1,y,m):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def jamb(b,x,y0,y1,z0,z1,m,left):
    f=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)];b.face(f if left else f[::-1],m)
def soff(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z)],m)
def flr(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def glaz(b,x0,x1,z0,z1,y,vs,hs,fm,lv,rng,t=.03,fw=.05,gl=None,open_=0):
    """glass plane at y+.05 with frame; vs, hs = relative bar positions"""
    r=rng.random();G=gl or('z_glassg' if r<.55 else 'z_glassm' if r<.86 else 'z_blind')
    if lv<0:q(b,x0,x1,z0,z1,y+.05,G);return
    zs=z0+(z1-z0)*hs[0] if hs else z1
    if gl is None and hs and rng.random()<.22:q(b,x0,x1,z0,zs,y+.05,G);q(b,x0,x1,zs,z1,y+.05,'z_blind')
    else:q(b,x0,x1,z0,z1,y+.05,G)
    if lv==0:
        for v in vs:x=x0+(x1-x0)*v;q(b,x-t,x+t,z0,z1,y+.035,fm)
        for h in hs:z=z0+(z1-z0)*h;q(b,x0,x1,z-t,z+t,y+.03,fm)
        return
    q(b,x0,x1,z0,z0+fw,y,fm);q(b,x0,x1,z1-fw,z1,y,fm);q(b,x0,x0+fw,z0+fw,z1-fw,y,fm);q(b,x1-fw,x1,z0+fw,z1-fw,y,fm)
    jamb(b,x0+fw,y,y+.05,z0+fw,z1-fw,fm,1);jamb(b,x1-fw,y,y+.05,z0+fw,z1-fw,fm,0);soff(b,x0+fw,x1-fw,y,y+.05,z1-fw,fm);flr(b,x0+fw,x1-fw,y,y+.05,z0+fw,fm)
    for v in vs:
        x=x0+(x1-x0)*v
        if lv>1:b.box(x-t,x+t,y,y+.05,z0+fw,z1-fw,fm,'nbt')
        else:q(b,x-t,x+t,z0+fw,z1-fw,y+.02,fm)
    for h in hs:
        z=z0+(z1-z0)*h
        if lv>1:b.box(x0+fw,x1-fw,y-.006,y+.05,z-t,z+t,fm,'nwe')
        else:q(b,x0+fw,x1-fw,z-t,z+t,y+.014,fm)
    if open_ and lv>1 and rng.random()<open_:                      # a casement standing open
        a=x0+fw if rng.random()<.5 else x1-fw;b.box(a-.02,a+.02,y-.45,y,z0+fw,zs,fm,'n')
def acbox(b,x,z,y=0,w=.84,h=.58):
    b.box(x-w/2,x+w/2,y-.42,y,z,z+h,'acbox','n');b.face([(x-.12+.23*math.cos(t*math.pi/4),y-.424,z+h/2+.23*math.sin(t*math.pi/4)) for t in range(8)],'grille');b.box(x-w/2,x+w/2,y-.44,y,z-.05,z,'pipe','n')
def column(b,xc,rec,w,rows,zb,zt,st,lv,rng):
    """a vertical recess with a stack of windows and spandrels"""
    d,r,sk,sp=st['d'],st['r'],st['sk'],st['sp'];x0,x1=xc-rec/2,xc+rec/2;w0,w1=xc-w/2,xc+w/2;e=st.get('edge',0) if lv>0 else 0
    if lv<0:                                                           # far away: one back panel, glass just in front of it
        jamb(b,x0,0,d,zb,zt,sk,1);jamb(b,x1,0,d,zb,zt,sk,0);q(b,x0,x1,zb,zt,d,sp)
        for a,c in rows:q(b,w0,w1,a,c,d-.05,'z_glassg' if rng.random()<.6 else 'z_glassm')
        return
    if e:                                                              # stepped pilaster edge
        X0,X1=x0-e,x1+e
        for X,x,l in((X0,x0,1),(X1,x1,0)):jamb(b,X,0,.07,zb,zt,sk,l);q(b,min(X,x),max(X,x),zb,zt,.07,sk);jamb(b,x,.07,d,zb,zt,sk,l)
        soff(b,X0,X1,0,.07,zt,sk);soff(b,x0,x1,.07,d,zt,sk);flr(b,X0,X1,0,.07,zb,sk);flr(b,x0,x1,.07,d,zb,sk)
    else:
        jamb(b,x0,0,d,zb,zt,sk,1);jamb(b,x1,0,d,zb,zt,sk,0)
        if lv>=0:soff(b,x0,x1,0,d,zt,sk);flr(b,x0,x1,0,d,zb,sk)
    if w<rec-.02:q(b,x0,w0,zb,zt,d,sp);q(b,w1,x1,zb,zt,d,sp)
    z=zb
    for i,(a,c) in enumerate(sorted(rows)):
        if st.get('flute') and lv>1 and a-z>.6 and i:
            q(b,w0,w1,z,z+.08,d,sp);q(b,w0,w1,a-.12,a,d,sp);n=11;k=(w1-w0)/n
            for j in range(n):
                p=w0+j*k;q(b,p,p+k*.5,z+.08,a-.12,d,sp);b.face([(p+k*.5,d,z+.08),(p+k*.75,d+.07,z+.08),(p+k*.75,d+.07,a-.12),(p+k*.5,d,a-.12)],sp);b.face([(p+k*.75,d+.07,z+.08),(p+k,d,z+.08),(p+k,d,a-.12),(p+k*.75,d+.07,a-.12)],sp)
        else:q(b,w0,w1,z,a,d,sp)
        if lv>=0:
            jamb(b,w0,d,d+r,a,c,sk,1);jamb(b,w1,d,d+r,a,c,sk,0);soff(b,w0,w1,d,d+r,c,sk)
            if lv>0:b.box(w0-.03,w1+.03,d-.09,d+r,a-.10,a+.02,sk,'n')
            else:flr(b,w0,w1,d,d+r,a,sk)
        glaz(b,w0,w1,a+(.02 if lv>0 else 0),c,d+(r if lv>=0 else 0),st['v'],st['h'],st['fr'],lv,rng,st.get('t',.03),open_=st.get('op',0))
        if a<2.5 and st.get('bars') and lv>1 and rng.random()<.7:
            for j in range(9):x=w0+(w1-w0)*(j+.5)/9;b.box(x-.012,x+.012,-.03,-.006,a+.05,c-.05,'z_dish' if st['bars']==2 else 'z_brown','n')
            for f in(.1,.5,.9):z_=a+(c-a)*f;b.box(w0,w1,-.02,.0,z_-.015,z_+.015,'z_dish' if st['bars']==2 else 'z_brown','n')
        if lv>0 and rng.random()<st.get('ac',0):acbox(b,xc+rng.choice((-1,1))*w*.3,a-.80,d-.02 if rng.random()<.6 else 0)
        z=c
    q(b,w0,w1,z,zt,d,sp)
def fac(b,p,r,z0,zb,zt,z1,xs,rec,w,rows,st,lv,rng,low=None,skip=None):
    """wall from p to r (CCW): plain z0..zb, recesses zb..zt at xs (metres from p), plain zt..z1; low=[(w,z0,z1)] windows in the base; skip(i,row)->True leaves a window out"""
    L=math.dist(p,r);sk=st['sk'];e=st.get('edge',0) if lv>0 else 0
    with edge(b,p,r):
        if low and zb>low[1]:
            wl,a,c=low;x=0;q(b,0,L,z0,a,0,sk);q(b,0,L,c,zb,0,sk)
            for xc in xs:
                q(b,x,xc-wl/2,a,c,0,sk);x=xc+wl/2
                if lv>=0:jamb(b,xc-wl/2,0,.25,a,c,sk,1);jamb(b,x,0,.25,a,c,sk,0);soff(b,xc-wl/2,x,0,.25,c,sk);flr(b,xc-wl/2,x,0,.25,a,sk)
                glaz(b,xc-wl/2,x,a,c,.25 if lv>=0 else 0,st['v'],st['h'],st['fr'],lv,rng)
            q(b,x,L,a,c,0,sk)
        else:q(b,0,L,z0,zb,0,sk)
        if z1>zt:q(b,0,L,zt,z1,0,sk)
        x=0
        for i,xc in enumerate(xs):
            q(b,x,xc-rec/2-e,zb,zt,0,sk);x=xc+rec/2+e
            R_=[k for j,k in enumerate(rows) if not(skip and skip(i,j))];column(b,xc,rec,w,R_,zb,zt,st,lv,rng)
        q(b,x,L,zb,zt,0,sk)
def spread(L,n,pitch):return [L/2+(i-(n-1)/2)*pitch for i in range(n)]
def cornice(b,path,closed,zf,zt,ov,sk,lv,lip='z_edge',par=.8,dp=.9,zc=None):
    """frieze fillet at zf, plain frieze, cove and slab up to zt; the slab returns inwards and drops to the roof at zt-dp"""
    zc=zc or zf+(zt-zf)*.48;h=zt-zc;k=1 if h>1.4 else h/1.4
    if lv<0:
        b.sweep(path,[(0,zc),(ov*.9,zc+h*.45),(ov,zc+h*.45),(ov,zt),(-par,zt),(-par,zt-dp)],sk,closed);return
    if lv>0:b.sweep(path,[(0,zf-.04),(.09,zf-.02),(.09,zf+.09),(.04,zf+.11),(.04,zf+.20),(.075,zf+.22),(.075,zf+.30),(0,zf+.32)],sk,closed)
    a=zc
    b.sweep(path,[(0,a-.02),(.12,a),(.14,a+.16*k),(.32,a+.22*k),(.36,a+.36*k),(ov-.16,a+.52*k),(ov-.14,a+.60*k),(ov-.05,a+.60*k)],'z_soffit',closed)
    b.sweep(path,[(ov-.05,a+.60*k),(ov-.05,zt-.30*k),(ov,zt-.28*k),(ov,zt-.05)],sk,closed);b.sweep(path,[(ov,zt-.05),(ov+.02,zt-.04),(ov+.02,zt),(-par,zt),(-par,zt-dp)],lip,closed)
def inset(poly,d):
    n=len(poly);o=[]
    for i in range(n):
        a,c,e=V(poly[i-1]),V(poly[i]),V(poly[(i+1)%n]);u=(c-a).normalized();w=(e-c).normalized();n1,n2=V((-u.y,u.x)),V((-w.y,w.x));m=n1+n2;m=m/max(m.length_squared,1e-6)*2;o.append((c.x+m.x*d,c.y+m.y*d))
    return o
def globe(b,x,y,z,m='globe',lv=2):
    b.box(x-.05,x+.05,y-.16,y,z-.32,z-.05,'iron','n');b.ball(.15,x,y-.16,z+.08,m,10 if lv>1 else 6)
def lantern(b,x,y,z,h=2.1,w=.36,ped=.95,lv=2):
    """black iron frame lamp on a stone block (portico, stair cheeks, road bridges)"""
    p=w*.78;b.box(x-p,x+p,y-p,y+p,z,z+ped,'zl_stone','b');z+=ped;t=.035;a=w/2
    for i in(-1,1):
        for j in(-1,1):b.box(x+i*a-t,x+i*a+t,y+j*a-t,y+j*a+t,z,z+h,'iron','b')
    zl=z+h*.58;b.box(x-a+.03,x+a-.03,y-a+.03,y+a-.03,zl,z+h-.12,'z_lampgl','')
    for f in(.15,.58,.78,.95):b.box(x-a-.03,x+a+.03,y-a-.03,y+a+.03,z+h*f-.025,z+h*f+.025,'iron','')
    b.box(x-w*1.05,x+w*1.05,y-w*1.05,y+w*1.05,z+h,z+h+.06,'iron','')
def dish(b,x,y,z,r,az,m='z_dish',el=40,lv=2):
    n=14 if lv>0 else 8;b.tube((x,y,z),(x,y,z+r*1.0-.03),.12,'steel',6)
    M=Matrix.Translation((x,y,z+r*1.0))@Matrix.Rotation(math.radians(-az),4,'Z')@Matrix.Rotation(math.radians(-(90-el)),4,'X')
    b.push(M);P=[(0,0),(r*.4,r*.045),(r*.75,r*.16),(r,r*.28)];b.lathe(P[::-1],m,n);b.lathe([(a,c-.05) for a,c in P]+[P[-1]],m,n)
    for t in range(3):b.tube((r*.9*math.cos(t*2.094),r*.9*math.sin(t*2.094),r*.23),(0,0,r*.85),.025,'steel',4)
    b.cyl(.12,r*.78,r*.95,'steel',0,0,6);b.box(-.14,.14,-.14,.14,-.12,.03,'steel','t');b.pop()
def mast(b,x,y,z,h,w=.5,lv=2):
    if lv<0:return
    for i in range(3):a=i*2.094;b.tube((x+w*math.cos(a),y+w*math.sin(a),z),(x,y,z+h*.75),.03,'steel',4)
    b.tube((x,y,z+h*.6),(x,y,z+h),.025,'steel',4)
    if lv>1:
        for k in range(1,8):
            f=k/8;s=w*(1-f)
            for i in range(3):
                a,c=i*2.094,(i+1)*2.094;b.tube((x+s*math.cos(a),y+s*math.sin(a),z+h*.75*f),(x+s*math.cos(c),y+s*math.sin(c),z+h*.75*f),.015,'steel',3)
# ------------------------------------------------------------------ 中央主楼
XW,XI,XC,YC,YL,YR,YLR,YW=54.2,36.63,26.43,7.5,9.25,27.1,25.5,36.9          # wing outer/inner, centre half width, front of centre and link, rear of centre and link, rear of wings
ZT=3.05                                                                     # terrace
ZF,ZW,ZB,ZK,ZC=37.72,39.75,41.65,49.5,52.5                                  # frieze line and cornice top of the wings, band, crown opening head, cornice top of the centre
COLS=3.97
MST=dict(d=.34,r=.12,edge=.11,sk='zl_stone',sp='zl_span',fr='z_frame',v=(.22,.78),h=(.45,),t=.028,op=.10)
def main(s):
    b,lv,rng=s.b,s.lv,s.rng;b.push(Matrix.Translation((1.9,-39.8,0)))
    wr=[(37.68-4.08*k-2.5,37.68-4.08*k) for k in range(7)]+[(5.6,8.15)];cr=[(41.6-4.07*k-2.45,41.6-4.07*k) for k in range(8)];lr=[r for r in wr if r[0]>9]
    rear=dict(MST,ac=.45,v=(.33,.67),h=(.52,));side=dict(MST,ac=.12)
    F=lambda p,r,xs,rows,st=MST,z0=0,zb=5.35,low=(1.9,1.5,3.9),w=2.0,rec=2.3:fac(b,p,r,z0,zb,ZF,39.0,xs,rec,w,rows,st,lv,rng,low)
    for sg in(-1,1):
        # outline of wing + link, travelled CCW; the edge inside the centre block is left out
        P=[(sg*(XC-.4),YL),(sg*XI,YL),(sg*XI,0),(sg*XW,0),(sg*XW,YW),(sg*XI,YW),(sg*XI,YLR),(sg*(XC-.4),YLR)]
        if sg<0:P=P[::-1]
        kinds=['link','ret','front','side','rear','rret','rlink'];kinds=kinds if sg>0 else kinds[::-1]
        for (p,r),k in zip(zip(P,P[1:]),kinds):
            L=math.dist(p,r)
            if k=='front':F(p,r,spread(L,4,3.82),wr)
            elif k=='link':
                xs=[abs(sg*X-p[0]) for X in(28.05,31.35,34.7)];F(p,r,sorted(xs),lr,z0=ZT,zb=9.8,low=None,w=1.75,rec=2.0)
            elif k=='ret':F(p,r,[abs(5.95-p[1])],wr[:7],zb=10.5,low=None)
            elif k=='side':F(p,r,spread(L,8,3.95),wr,side)
            elif k=='rear':F(p,r,spread(L,4,3.82),wr,rear)
            elif k=='rret':F(p,r,[abs(28.7-p[1])],wr[:7],rear,zb=9.5,low=None)
            else:F(p,r,sorted(abs(sg*X-p[0]) for X in(28.4,32.6)),wr[:7],rear,zb=9.5,low=None)
        cornice(b,P,False,ZF,ZW,1.0,'zl_stone',lv)
        I=[(sg*(XC-.4),YL+.8),(sg*(XI+.8),YL+.8),(sg*(XI+.8),.8),(sg*(XW-.8),.8),(sg*(XW-.8),YW-.8),(sg*(XI+.8),YW-.8),(sg*(XI+.8),YLR-.8),(sg*(XC-.4),YLR-.8)]
        b.fill([(x,y,ZW-.9) for x,y in(I if sg>0 else I[::-1])],'z_felt')
        if lv>=0:                                                       # base ledge at the foot of the pilasters
            W=[(sg*XI,YL),(sg*XI,0),(sg*XW,0),(sg*XW,YW),(sg*XI,YW)];b.sweep(W if sg>0 else W[::-1],[(0,5.12),(.10,5.14),(.10,5.28),(0,5.34)],'zl_stone')
            W=[(sg*XI,0),(sg*XW,0),(sg*XW,YW),(sg*XI,YW)];b.sweep(W if sg>0 else W[::-1],[(.12,0),(.12,.72),(0,.80)],'zl_stone4')
    # ---- centre block
    X13=[XC+(i-6)*3.95 for i in range(13)];C=[(-XC,YC),(XC,YC),(XC,YR),(-XC,YR)]
    G=lambda p,r,xs,rows,st,z0,zb:fac(b,p,r,z0,zb,ZB,ZB+1.0,xs,2.55,2.05,rows,st,lv,rng)
    G(C[0],C[1],X13,cr,MST,ZT,10.0);G(C[2],C[3],X13,cr,rear,7,9.8)
    for p,r in((C[1],C[2]),(C[3],C[0])):
        with edge(b,p,r):q(b,0,YR-YC,0,ZB+1,0,'zl_stone')
    b.sweep(C,[(0,ZB-.02),(.16,ZB),(.16,ZB+.95),(0,ZB+1.0)],'zl_stone',True)
    crown(b,C,lv,rng);cornice(b,C,True,ZK,ZC,1.25,'zl_stone',lv,zc=50.7);b.fill([(x,y,ZC-.9) for x,y in inset(C,.8)],'z_felt')
    roofs(b,lv);portico(b,lv,rng);terrace(b,lv);hall(b,lv,rng);b.pop()
def crown(b,C,lv,rng):
    z0,z1=ZB+1.0,ZK
    for e,(p,r) in enumerate(zip(C,C[1:]+C[:1])):
        L=math.dist(p,r);n=13 if e%2==0 else 4;pw=.95;ow=3.0 if e%2==0 else 3.35;m0=(L-n*ow-(n-1)*pw)/2
        with edge(b,p,r):
            q(b,0,L,z1,51.6,0,'zl_stone');q(b,0,m0,z0,z1,0,'zl_stone');q(b,L-m0,L,z0,z1,0,'zl_stone');D=.95
            for i in range(n):
                a=m0+i*(ow+pw);c=a+ow
                if i<n-1:q(b,c,c+pw,z0,z1,0,'zl_stone')
                jamb(b,a,0,D,z0,z1,'zl_stone',1);jamb(b,c,0,D,z0,z1,'zl_stone',0);soff(b,a,c,0,D,z1,'z_soffit');flr(b,a,c,0,D,z0,'zl_stone')
                if e or not 3<=i<=9:                                      # outer bays: pale mirror panel between dark slots
                    q(b,a,c,z0,z1,D,'z_framed');g0,g1=a+.40,c-.42;ztop=z1-.32
                    if lv<0:q(b,g0,g1,z0,ztop,D-.05,'z_pale');continue
                    b.box(g0,g1,.34,D-.02,z0+.03,ztop,'z_pale','nb')
                    for k in range(1,6):z=z0+(ztop-z0)*k/5.6;q(b,g0,g1,z-.015,z+.015,.332,'z_framed')
                    if lv>0:
                        for x0,x1 in((a,g0),(g1,c)):
                            q(b,x0+.02,x1-.02,z0+.1,ztop-.45,D-.06,'z_glassm')
                            for k in range(1,7):z=z0+(ztop-z0)*k/7;b.box(x0,x1,D-.12,D-.03,z-.03,z+.03,'z_framed','n')
                else:                                                      # seven middle bays: deep greenish glass behind a glass balustrade
                    q(b,a,c,z0,z1-.75,D,'z_crown');q(b,a,c,z1-.75,z1,D,'z_soffit')
                    if lv<0:continue
                    for v in(.20,.80):x=a+ow*v;b.box(x-.05,x+.05,D-.10,D,z0,z1-.75,'z_framed','nbt')
                    b.box(a,c,D-.08,D,z0+1.5-.03,z0+1.53,'z_framed','n');q(b,a+.02,a+ow*.2-.05,z0,z1-.8,D-.03,'z_blind')
                    if i in(3,9):q(b,a+ow*.2+.05,a+ow*.8-.05,z1-3.0,z1-.95,D-.03,'z_blind')
                    if lv>0:
                        q(b,a+.02,c-.02,z0+.1,z0+1.15,.22,'z_glassm');b.face([(a+.02,.24,z0+.1),(a+.02,.24,z0+1.15),(c-.02,.24,z0+1.15),(c-.02,.24,z0+.1)],'z_glassm');b.box(a,c,.19,.25,z0+1.15,z0+1.2,'steel','')
                        for v in(.06,.5,.94):x=a+ow*v;b.box(x-.025,x+.025,.17,.22,z0,z0+1.15,'steel','b')
                        if i in(4,8):
                            for v in(.28,.40,.52,.64):x=a+ow*v;b.box(x-.03,x+.03,.42,.48,z0+.05,z0+1.45,'white','b')
                            b.box(a+ow*.28,a+ow*.64,.42,.48,z0+1.40,z0+1.47,'white','b')
def roofs(b,lv):
    z=ZC-.9;b.box(-14.7,15.2,15.6,25.2,z,z+3.0,'zl_stone','bt');b.sweep([(-14.7,15.6),(15.2,15.6),(15.2,25.2),(-14.7,25.2)],[(0,z+2.75),(.25,z+2.8),(.25,z+3.0),(-.3,z+3.0)],'z_edge',True);flr(b,-14.4,14.9,15.9,24.9,z+3.0,'z_felt')
    for sg,y0,y1 in((-1,14,26.5),(1,14,25)):
        zz=ZW-.9;x0,x1=sorted((sg*40,sg*46.3));b.box(x0,x1,y0,y1,zz,zz+3.6,'zl_stone','bt');b.box(x0-.2,x1+.2,y0-.2,y1+.2,zz+3.6,zz+3.8,'z_edge','t');flr(b,x0-.2,x1+.2,y0-.2,y1+.2,zz+3.8,'z_felt')
    b.lathe([(2.35,z+3.0),(2.62,z+3.8),(2.6,z+4.6),(2.2,z+5.8),(1.35,z+6.7),(.6,z+7.0),(0,z+7.1)],'z_dish',20 if lv>0 else 10,11,19)      # white radome
    b.lathe([(.9,z+3.0),(1.0,z+4.6),(1.3,z+5.4),(1.2,z+6.1),(.65,z+6.75),(0,z+6.95)],'z_dish',14 if lv>0 else 8,-9,19)
    if lv<0:return
    zz=ZW-.9;dish(b,-44.5,6.5,zz,2.9,200,'z_mesh',55,lv);dish(b,42.6,4.8,zz,1.9,170,'z_dish',50,lv);dish(b,43,11,zz,1.5,150,'z_dish',45,lv);mast(b,39.3,10,zz,11,.55,lv);mast(b,-39.5,9,zz,8,.25,lv)
    mast(b,-11,17.5,z+3.0,4.5,.8,lv);mast(b,9.0,16.4,z+3,5,.15,lv)
    b.tube((-3.5,16.5,z+3),(-1.6,16.5,z+4.6),.04,'steel',4);b.tube((-1.6,16.5,z+3),(-1.6,16.5,z+4.6),.03,'steel',4)
    for i in range(4):
        x=-22+i*2;b.box(x-.6,x+.6,20,21,z,z+1.4,'acbox','b')
def cyl(b,x,y,r,z0,z1,m,lv):b.lathe([(r*1.04,z0),(r,z0+.05),(r,z1)] if lv>0 else [(r,z0),(r,z1)],m,24 if lv>1 else 14 if lv>0 else 8,x,y)
def portico(b,lv,rng):
    yk=-3.58;ZA,ZE,ZP=8.40,9.42,9.95;xe=26.5;ye=-4.12;W='zl_white';cols=[sg*COLS*(1.5+i) for i in range(6) for sg in(-1,1)];r=.45
    for x in cols:cyl(b,x,yk,r,ZT,ZE,W,lv)
    b.box(-26.05,26.05,yk-.27,yk+.27,ZA,ZE,W,'t')
    for sg in(-1,1):
        x0,x1=sorted((sg*25.55,sg*26.05));b.box(x0,x1,yk+.27,YC,ZA,ZE,W,'ts')
    P=[(-xe,YC),(-xe,ye),(xe,ye),(xe,YC)]
    b.sweep(P,[(-.62,ZE),(-.14,ZE),(-.12,ZE+.14),(-.02,ZE+.16),(-.02,ZE+.42),(.03,ZE+.43),(.03,ZP),(-.35,ZP),(-.35,ZP-.12)] if lv>0 else [(-.62,ZE),(0,ZE),(0,ZP),(-.35,ZP),(-.35,ZP-.12)],W)
    flr(b,-xe+.35,xe-.35,ye+.35,YC,ZP-.12,'z_felt');soff(b,-xe+.5,xe-.5,ye+.5,YC,ZE,'z_soffit')
    if lv>=0:
        for x in cols:b.box(x-.17,x+.17,yk+.27,YC,ZA+.25,ZE,'zl_stone','tns')
        for x in(-19.9,-16,-12.1,12.1,16,19.9):                          # white pyramid rooflights on the terrace over the portico
            b.box(x-.85,x+.85,3.75,5.45,ZP-.12,ZP+.1,'z_dish','bt');a=[(x-.85,3.75),(x+.85,3.75),(x+.85,5.45),(x-.85,5.45)]
            for i in range(4):b.face([(*a[i],ZP+.1),(*a[(i+1)%4],ZP+.1),(x,4.6,ZP+.95)],'z_dish')
        for x in(-14,-2.2,1.4,9.8,20.5):b.tube((x,ye+.5,ZP-.1),(x,ye+.5,ZP+.75),.03,'steel',5);b.box(x-.09,x+.09,ye+.34,ye+.62,ZP+.62,ZP+.8,'white','')
    # side bays, one step lower
    for sg in(-1,1):
        X=lambda a:sg*a
        for x in(28.95,32.3,35.65):cyl(b,X(x),1.75,.42,ZT,9.25,W,lv)
        x0,x1=sorted((X(26.05),X(XI)));b.box(x0,x1,1.5,2.0,8.2,9.25,W,'tew')
        Pp=[(X(26.5),1.2),(X(XI),1.2)];Pp=Pp if sg>0 else Pp[::-1]
        b.sweep(Pp,[(-.3,9.25),(-.1,9.25),(-.08,9.38),(0,9.40),(0,9.75),(-.35,9.75),(-.35,9.65)],W);x0,x1=sorted((X(26.5),X(XI)));flr(b,x0,x1,1.55,YL,9.65,'z_felt');soff(b,x0,x1,1.5,YL,9.25,'z_soffit')
        for x in cols:
            if x*sg>12:cyl(b,x,2.1,.42,ZT,9.0,'zl_stone',lv);b.box(x-.3,x+.3,1.8,2.4,9.0,ZE,'zl_stone','t') if lv>=0 else 0
    # vestibule with the three glazed doors
    yv=2.1;hw=12.0;dw=3.12;op=[(-3.98-dw/2,-3.98+dw/2),(-dw/2,dw/2),(3.98-dw/2,3.98+dw/2)];zd=7.88;sk='zl_stone';x=-hw
    for a,c in op:q(b,x,a,ZT,ZE,yv,sk);q(b,a,c,zd,ZE,yv,sk);x=c
    q(b,x,hw,ZT,ZE,yv,sk);jamb(b,hw,yv,YC,ZT,ZE,sk,1);jamb(b,-hw,yv,YC,ZT,ZE,sk,0)
    for a,c in op:
        d=.55;jamb(b,a,yv,yv+d,ZT,zd,sk,1);jamb(b,c,yv,yv+d,ZT,zd,sk,0);soff(b,a,c,yv,yv+d,zd,sk);y=yv+d;q(b,a,c,ZT,zd,y,'z_glassg')
        if lv<0:continue
        zt=5.62;b.box(a,c,y-.12,y,zt-.09,zt+.09,'z_framed','n');b.box(a,a+.09,y-.10,y,ZT,zd,'z_framed','nb');b.box(c-.09,c,y-.10,y,ZT,zd,'z_framed','nb');b.box(a,c,y-.10,y,zd-.10,zd,'z_framed','n')
        for f in(.25,.5,.75):x=a+(c-a)*f;b.box(x-.045,x+.045,y-.09,y,ZT,zt-.09,'z_framed','nb')
        for f in(.45,.55,.20,.80):x=a+(c-a)*f;b.box(x-.025,x+.025,y-.17,y-.12,ZT+.75,ZT+1.75,'steel','') if lv>0 else 0
        b.box(a,c,y-.09,y,ZT,ZT+.12,'z_framed','nb')
        if lv>1:                                                       # paper-cut style decal on the glass over the doors
            xm,zm=(a+c)/2,(zt+zd)/2+.05
            for i in range(-2,3):
                for j in range(-2,3):
                    if (i or j) and abs(i)+abs(j)<4 and (i+j)%2==0 or not(i or j):h=.10 if i or j else .14;q(b,xm+i*.24-h,xm+i*.24+h,zm+j*.24-h,zm+j*.24+h,y-.012,'z_decal');q(b,xm+i*.24-h*.5,xm+i*.24+h*.5,zm+j*.24-h*.5,zm+j*.24+h*.5,y-.02,'z_framed')
    if lv>0:
        for x in(-5.95,-1.99,1.99,5.95):lantern(b,x,yv-.60,ZT,1.35,.36,.50,lv);b.box(x-.19,x+.19,yv-.79,yv-.41,ZT+1.05,ZT+1.70,'z_lampgl','')
    # wall behind the outer columns: tall dark windows between flat piers
    for sg in(-1,1):
        for i in range(2,6):
            x=sg*COLS*(1+i);y=YC-.02
            if lv<0:q(b,x-1.2,x+1.2,3.9,7.9,y,'z_glassg');continue
            b.box(x-1.35,x+1.35,y-.12,YC,3.75,3.9,'zl_white','n');glaz(b,x-1.2,x+1.2,3.9,7.9,y-.06,(.25,.75),(.36,.68),'z_framed',lv,rng,.035)
            for e in(-1,1):b.box(x+e*1.3-.1,x+e*1.3+.1,y-.10,YC,3.9,8.05,'zl_stone','n')
            b.box(x-1.4,x+1.4,y-.10,YC,7.95,8.15,'zl_stone','n')
        for X in(29,32.3,35):                                          # behind the side bays
            y=YL-.02;x=sg*X
            if X<35:q(b,x-.9,x+.9,ZT+.02,6.6,y-.05,'z_glassg');b.box(x-.95,x+.95,y-.12,YL,6.6,6.75,'z_framed','n') if lv>=0 else 0
        if lv>0:lantern(b,sg*30.6,1.0,ZT,1.3,.32,.45,lv)
    if lv<0:return
    # open stairs up to the terrace roof, one at each end
    for sg in(-1,1):
        def flight(xa,za,xb,zb,y0,y1):
            n=max(6,round((zb-za)/.17));dx=(xb-xa)/n;dz=(zb-za)/n
            for k in range(n if lv>0 else 0):
                u,v=sorted((sg*(xa+dx*k),sg*(xa+dx*(k+1))));b.box(u,v,y0,y1,za+dz*k+dz*.35,za+dz*(k+1),'conc_dark' if lv<1 else 'zl_stone','')
            for y in(y0,y1):
                Pp=[(sg*xa,za-.02),(sg*xb,zb-.02),(sg*xb,zb-.34),(sg*xa,za-.34)];Pp=Pp if area(Pp)>0 else Pp[::-1];b.xz(Pp,y-.05,y+.05,'zl_stone')
                for h in(.95,.5):b.tube((sg*xa,y,za+h),(sg*xb,y,zb+h),.03 if h>.9 else .018,'z_dish',6 if lv>1 else 4)
                for k in range(0,n+1,2 if lv>1 else 4):x=sg*(xa+dx*k);b.tube((x,y,za+dz*k),(x,y,za+dz*k+.95),.016,'z_dish',4)
        flight(15.4,ZT+.1,20.9,6.35,3.0,4.5);u,v=sorted((sg*20.9,sg*23.6));b.box(u,v,3.0,6.4,6.15,6.35,'zl_stone','');flight(20.9,6.35,16.4,9.1,4.9,6.4)
        for y in(3.0,6.4):b.tube((sg*20.9,y,7.3),(sg*23.6,y,7.3),.03,'z_dish',5)
        b.tube((sg*23.6,3.0,7.3),(sg*23.6,6.4,7.3),.03,'z_dish',5)
def terrace(b,lv):
    y0=-17.3;n=20;d=.38;hw=22.9;S='zl_step';k=SIZE[S];yf=y0-n*d;cx,cy=24.5,-38.7;ro,ri0,ri1=32.5,21.4,20.0
    if lv<0:b.face([(-hw,yf,0),(hw,yf,0),(hw,y0,ZT),(-hw,y0,ZT)],S,[(0,0),(2*hw/k,0),(2*hw/k,2),(0,2)])
    else:
        r=ZT/n
        for i in range(n):
            y=yf+d*i;j=(i*7)%26;ns=26 if lv>0 else 1;w=2*hw/ns
            for t in range(ns):                                         # weathered patches: a slow noise over the whole flight, so nothing repeats
                a,c=-hw+w*t,-hw+w*(t+1);xm=a+w/2;v=math.sin(xm*.31+i*.42)+math.sin(xm*.83-i*.55+1.7)+.8*math.sin(xm*1.9+i*1.3);S='zl_step2' if ns>1 and v>1.45 else 'zl_step';o=.31*i
                U=lambda q0,q1:[(a/k+o,q0),(c/k+o,q0),(c/k+o,q1),(a/k+o,q1)]
                b.face([(a,y,r*i),(c,y,r*i),(c,y,r*(i+1)),(a,y,r*(i+1))],S,U(i/26,(i+1)/26));b.face([(a,y,r*(i+1)),(c,y,r*(i+1)),(c,y+d,r*(i+1)),(a,y+d,r*(i+1))],S,U((j+.12)/26,(j+.95)/26))
    # terrace floor
    N=14 if lv>0 else 6;A=[math.radians(90-62*t/N) for t in range(N+1)]
    arc=[(cx+ro*math.cos(a),cy+ro*math.sin(a)) for a in A]                   # upper edge of the car ramp
    cut=[p for p in arc if p[0]<XI-.01];yx=cy+math.sqrt(ro*ro-(XI-cx)**2);E=cut+[(XI,yx)]
    half=[(24.4,y0)]+E+[(XI,YL)];b.fill([(x,y,ZT) for x,y in half+[(-x,y) for x,y in half[::-1]]],'zl_pave')
    for sg in(-1,1):
        fl=lambda f:f if sg>0 else f[::-1];M=lambda p:(sg*p[0],*p[1:])
        # cheek wall of the stairs: two slopes with a landing between
        P=[(yf-.7,0),(yf-.7,.55),(yf,.55),(yf+3.0,1.95),(yf+4.4,1.95),(y0+.2,3.42),(y0+.9,3.42),(y0+.9,0)];P=P[::-1] if area(P)<0 else P
        with b.at(0,0,0,90):b.xz(P,-24.4 if sg>0 else hw,-hw if sg>0 else 24.4,'zl_stone4',ms='zl_white')
        if lv>=0:lantern(b,sg*23.65,yf+3.7,1.95,2.3,.42,.12,lv)
        # ramp
        Z=[ZT*(1-t/N) for t in range(N+1)];ri=[ri0+(ri1-ri0)*t/N for t in range(N+1)];pt=lambda r,t,z:M((cx+r*math.cos(A[t]),cy+r*math.sin(A[t]),z));kb=.28
        for t in range(N):
            z,w=Z[t],Z[t+1];a,c=ri[t],ri[t+1]
            b.face(fl([pt(a+kb,t,z),pt(c+kb,t+1,w),pt(ro-kb,t+1,w),pt(ro-kb,t,z)]),'zl_pave')
            for R0,R1,Q0,Q1 in((ro-kb,ro,ro-kb,ro),(a,a+kb,c,c+kb)):
                h=.38;b.face(fl([pt(R0,t,z+h),pt(Q0,t+1,w+h),pt(Q1,t+1,w+h),pt(R1,t,z+h)]),'zl_white')
                b.face(fl([pt(R1,t,z+h),pt(Q1,t+1,w+h),pt(Q1,t+1,0),pt(R1,t,0)]),'zl_stone4');b.face(fl([pt(Q0,t+1,w+h),pt(R0,t,z+h),pt(R0,t,0),pt(Q0,t+1,0)]),'zl_stone4')
        for r0,r1 in((ro-kb,ro),(ri[N],ri[N]+kb)):b.face(fl([pt(r0,N,0),pt(r1,N,0),pt(r1,N,.38),pt(r0,N,.38)]),'zl_stone4')
        for r0,r1 in((ro-kb,ro),(ri[0],ri[0]+kb)):b.face(fl([pt(r0,0,ZT),pt(r1,0,ZT),pt(r1,0,ZT+.38),pt(r0,0,ZT+.38)][::-1]),'zl_stone4')
        # retaining wall with a low parapet where the terrace stands above the ramp and the garden
        T=[M((x,y)) for x,y in E+[(XI,-.02)]];T=T if sg>0 else T[::-1];b.sweep(T,[(0,0),(0,ZT+.42),(-.28,ZT+.42),(-.28,ZT)],'zl_stone4')
def hall(b,lv,rng):
    """主楼后厅: D shaped hall, lower ring round a raised auditorium, glazed court between it and the tower"""
    ns=20 if lv>0 else 12 if lv==0 else 8;arc=lambda cx,rx,cy,ry:[(cx+rx*math.cos(math.pi*i/ns),cy+ry*math.sin(math.pi*i/ns)) for i in range(ns+1)]
    out=[(20.1,YR)]+arc(.55,19.6,65.3,14.3)+[(-19,YR)];h=7.6;st=dict(MST,d=.2,edge=0,sp='zl_stone',h=(.35,.7),v=(.5,))
    for p,r in zip(out,out[1:]):
        L=math.dist(p,r);n=max(1,int((L-1)/4));wd=1.7 if L>5 else 1.2;fac(b,p,r,0,1.6,6.6,h,spread(L,n,min(4,L/max(n,1))),wd,wd,[(1.7,6.5)],st,lv,rng)
    b.sweep(out,[(0,h-.3),(.12,h-.28),(.12,h+.5),(-.3,h+.5),(-.3,h)],'zl_stone');b.fill([(x,y,h) for x,y in out],'z_felt')
    I=[(15.2,46.6)]+arc(.5,14.7,59.8,14.6)+[(-14.2,46.6)];zt=12.2
    for p,r in zip(I,I[1:]+I[:1]):b.face([(*p,h),(*r,h),(*r,zt),(*p,zt)],'zl_stone')
    b.sweep(I,[(0,zt-.02),(.1,zt),(.1,zt+.35),(-.25,zt+.35),(-.25,zt)],'conc',True);b.fill([(x,y,zt) for x,y in I],'z_felt')
    if lv<0:b.box(-8.4,8.4,29,45,h,h+1.6,'z_bluegl','b');return
    for x in(-6,3.2):
        b.box(x,x+3.0,47.2,50.2,zt,zt+1.9,'conc','b');b.box(x+.3,x+2.7,47.18,47.2,zt+.35,zt+1.6,'grille','n')
        for k in range(2):
            for j in range(3):b.box(x+.2+k*1.5,x+1.5+k*1.5,51+j*1.35,52.2+j*1.35,zt,zt+1.25,'z_rust' if (j+k)%3 else 'steel','b')
    for k in range(12):b.cyl(.28,zt,zt+1.1,'steel',-8+.65*(k%6),60+.7*(k//6),8)
    for k in range(4):                                                   # glazed ridges with hipped ends
        y0=29.2+k*4;y1=y0+3.8;ym=(y0+y1)/2;x0,x1=-8.4,8.4;z0,z1=h+.35,h+2.35;G='z_bluegl'
        b.box(x0,x1,y0,y1,h,z0,'alu_dark','bt');p,r=(x0+1.9,ym,z1),(x1-1.9,ym,z1);a,c,d,e=(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)
        b.face([a,c,r,p],G);b.face([d,e,p,r],G);b.face([e,a,p],G);b.face([c,d,r],G);b.tube(p,r,.06,'alu_grey',5)
        for u in(a,e):b.tube(u,p,.05,'alu_grey',4)
        for u in(c,d):b.tube(u,r,.05,'alu_grey',4)
        if lv>0:
            for j in range(1,9):
                x=x0+(x1-x0)*j/9
                for yy in(y0,y1):b.tube((x,yy,z0+.02),(x,ym,min(z1,z0+min(x-x0,x1-x)*1.05)+.02) if 1.9<x-x0<x1-x0-1.9 else (x,yy+(ym-yy)*min(1,min(x-x0,x1-x)/1.9),z0+min(1,min(x-x0,x1-x)/1.9)*2+.02),.03,'alu_grey',3)
    for x in(-11.2,11.2):                                               # blue barrel rooflights beside them
        N=8
        for i in range(N):
            a,c=math.pi*i/N,math.pi*(i+1)/N;b.face([(x+1.7*math.cos(a),29.2,h+.3+1.2*math.sin(a)),(x+1.7*math.cos(a),45,h+.3+1.2*math.sin(a)),(x+1.7*math.cos(c),45,h+.3+1.2*math.sin(c)),(x+1.7*math.cos(c),29.2,h+.3+1.2*math.sin(c))],'z_barrel')
        for y,o in((29.2,1),(45,0)):
            f=[(x+1.7*math.cos(math.pi*i/N),y,h+.3+1.2*math.sin(math.pi*i/N)) for i in range(N+1)];b.fill(f if o else f[::-1],'z_barrel')
        b.box(x-1.75,x+1.75,29.15,45.05,h,h+.3,'conc','b')
# ------------------------------------------------------------------ 西主楼, 东主楼 and what belongs to them
FF,FC,FA=17.0,18.9,22.85                                                    # frieze line, cornice top, top of the corner tower
FST=dict(d=.20,r=.12,sk='zl_stone4',sp='zl_stone4',fr='z_framed',v=(.25,.5,.75),h=(.44,),t=.026,ac=.30,op=.12,bars=2)
TOPS=[(1.9,4.35),(5.95,8.55),(10.12,12.78),(14.2,16.98)]
def bays(L,m=2.2,pitch=4.1,w=2.07):n=max(1,int((L-2*m-w)/pitch+1.35));return spread(L,n,pitch if (n-1)*pitch+w+1.2<L else (L-w-1.6)/max(1,n-1))
def fwall(b,p,r,lv,rng,st=FST,xs=None,skip=None,doors=()):
    """four storeys of one window per bay in a full height recess; doors = bay numbers with a street door"""
    L=math.dist(p,r)
    if L<5 or xs==[]:
        with edge(b,p,r):q(b,0,L,0,FF+1,0,st['sk'])
        return
    xs=xs or bays(L);sk2=lambda i,k:(skip and skip(i,k)) or (k==0 and i in doors)
    fac(b,p,r,0,1.75,FF,FF+1,xs,2.07,2.07,TOPS,st,lv,rng,None,sk2)
    if lv<0:return
    with edge(b,p,r):
        if len(doors)==3:                                                # five steps in front of the three doors
            a,c=xs[doors[0]]-2.0,xs[doors[2]]+2.0
            for i in range(5):
                z=1-.2*i;o=.32*i;b.box(a-o,c+o,-1.6-o,-.12,z-.2,z,'zl_step','nbt');y=-1.6-o
                if i==0:flr(b,a,c,y,-.12,z,'zl_step')
                else:flr(b,a-o,c+o,y,y+.32,z,'zl_step');flr(b,a-o,a-o+.32,y+.32,-.12,z,'zl_step');flr(b,c+o-.32,c+o,y+.32,-.12,z,'zl_step')
        for i in doors:
            x=xs[i];doorleaf(b,x,1.0,3.35,1.75,-.02,lv,bk=st['d'])
def doorleaf(b,x,z0,h,w,y,lv,fm='z_framed',sk='zl_stone4',bk=None):
    """double glazed door in a moulded stone frame standing against a wall at depth y"""
    a,c,t=x-w/2,x+w/2,z0+h;q(b,a,c,z0,t,y-.05,'glass')
    b.box(a,a+.07,y-.12,y,z0,t,fm,'nb');b.box(c-.07,c,y-.12,y,z0,t,fm,'nb');b.box(a,c,y-.12,y,t-.08,t,fm,'n');b.box(x-.05,x+.05,y-.11,y,z0,t,fm,'nb');b.box(a,c,y-.10,y,z0,z0+.30,fm,'nb')
    if lv>0:
        for e in(-.12,.12):b.box(x+e-.018,x+e+.018,y-.19,y-.15,z0+.75,z0+2.2,'steel','')
    B_=y if bk is None else bk;b.box(a-.32,a,y-.17,B_,z0,t+.30,sk,'nb');b.box(c,c+.32,y-.17,B_,z0,t+.30,sk,'nb');b.box(a,c,y-.17,B_,t,t+.30,sk,'n')
    if lv>0:b.box(a-.36,c+.36,y-.24,y,t+.30,t+.42,sk,'n')
def giant(b,p,r,lv,rng,lamp='globe',z0=1.0,n=3):
    """street face of the corner tower: tall glazed strips between square piers, a door at the foot of each"""
    L=math.dist(p,r);o=2.57;pr=1.26;m=(L-n*o-(n-1)*pr)/2;D=.62;sk='zl_stone4'
    with edge(b,p,r):
        q(b,0,L,0,z0,0,sk);q(b,0,L,FF,FF+1,0,sk);q(b,0,m,z0,FF,0,sk);q(b,L-m,L,z0,FF,0,sk)
        for i in range(n):
            x0=m+i*(o+pr);x1=x0+o;xc=(x0+x1)/2;g=1.1
            if i<n-1:q(b,x1,x1+pr,z0,FF,0,sk)
            k=.185;y1=.30                                                # stepped jambs
            for X,x,l in((x0,xc-g,1),(x1,xc+g,0)):jamb(b,X,0,y1,z0,FF,sk,l);q(b,min(X,x),max(X,x),z0,FF,y1,sk);jamb(b,x,y1,D,z0,FF,sk,l)
            soff(b,x0,x1,0,y1,FF,sk);soff(b,xc-g,xc+g,y1,D,FF,sk);flr(b,x0,x1,0,y1,z0,'zl_step');flr(b,xc-g,xc+g,y1,D,z0,'zl_step')
            Z=[4.45,5.28,5.40,8.32,8.44,9.24,9.40,12.36,12.48,13.26,13.42,FF];q(b,xc-g,xc+g,z0,Z[0],D,sk)
            for a,c in zip(Z[::2],Z[1::2]):
                if lv<0:q(b,xc-g,xc+g,a,c,D,'z_glassg' if c-a>1.5 else 'z_blind');q(b,xc-g,xc+g,c,c+.17,D,sk) if c<FF-.1 else 0;continue
                tall=c-a>1.5;q(b,xc-g,xc+g,c,c+.17,D,sk) if c<FF-.1 else 0
                for u,v in((-g,-.70),(-.53,.53),(.70,g)):
                    gl='z_blind' if not tall and rng.random()<.8 else None
                    glaz(b,xc+u,xc+v,a,c,D-.07 if lv>=0 else D-.06,(),(.36,.70) if tall else (),'z_framed',lv,rng,.03,.045,gl)
                for u,v in((-.70,-.53),(.53,.70)):
                    if lv>0:b.box(xc+u,xc+v,D-.12,D+.07,a,c,sk,'nbt')
                    else:q(b,xc+u,xc+v,a,c,D-.02,sk)
                if lv>0 and c<FF-.1:b.box(xc-g,xc+g,D-.16,D,c,c+.15,sk,'n')
            if lv>=0:
                b.box(x0,x1,-.0+.05,D,4.25,4.45,sk,'n');doorleaf(b,xc,z0,3.0,1.65,D,lv,sk=sk)
        if lv<1:return
        for i in range(n+1):
            xp=m-.62 if i==0 else m+i*(o+pr)-pr/2 if i<n else L-m+.62
            if lamp=='globe':globe(b,xp,0,3.95,lv=lv)
            else:b.box(xp-.12,xp+.12,-.42,-.16,3.75,4.15,'z_lampgl','');b.box(xp-.15,xp+.15,-.45,-.13,4.15,4.2,'iron','');b.box(xp-.03,xp+.03,-.3,0,3.65,3.75,'iron','n')
            if lamp=='globe' or i in(0,2):b.box(xp-.46,xp+.46,-.04,0,2.75,3.42,'z_brass' if lamp=='globe' else 'zl_white','n');b.box(xp-.30,xp+.30,-.045,-.04,3.13,3.18,'ink','n');b.box(xp-.36,xp+.36,-.045,-.04,2.98,3.02,'ink','n')
        for i in range(n):
            if rng.random()<.5:acbox(b,m+i*(o+pr)+o+.15,rng.choice((5.5,9.6,13.0)))
def attic(b,q_,lv,rng,n=6):
    st=dict(FST,d=.16,r=.10,ac=0,v=(.5,),h=(.42,),bars=0)
    for p,r in edges_(q_):
        L=math.dist(p,r);k=max(2,round((L-1.4)/1.95));fac(b,p,r,FC-.9,FC+.12,21.65,FA-.1,spread(L,k,1.93),1.17,1.17,[(FC+.25,21.62)],st,lv,rng)
    if lv>=0:b.sweep(q_,[(0,22.30),(.05,22.32),(.05,22.40),(0,22.42),(0,22.50),(.09,22.52),(.09,FA),(-.45,FA),(-.45,FA-.6)],'zl_stone4',True)
    else:b.sweep(q_,[(0,FA-.1),(0,FA),(-.45,FA),(-.45,FA-.6)],'zl_stone4',True)
    b.fill([(x,y,FA-.6) for x,y in inset(q_,.45)],'z_felt')
def edges_(P):return list(zip(P,P[1:]+P[:1]))
def flank(s,mirror=False):
    """plan typed for 西主楼 in its building frame; 东主楼 is given by its own numbers, mirrored"""
    b,lv,rng=s.b,s.lv,s.rng;W=not mirror
    if W:X0,X1,XB,XT0,XT1=-29.9,27.2,8.75,11.45,24.25;Y0,Y1,YA,YB=-59.3,-42.6,-56.35,-43.35;N0,N1,NX,NT0,NT1,NTY=44.6,59.4,-28.8,9.2,24.6,54.1;sg=1
    else:X0,X1,XB,XT0,XT1=-32.3,24.9,6.1,9.15,21.95;Y0,Y1,YA,YB=-63.7,-48.5,-60.75,-47.75;N0,N1,NX,NT0,NT1,NTY=40.9,55.9,-32.0,7.7,20.4,51.6;sg=-1
    P=[(X0,Y0),(XT0,Y0),(XT0,YA),(XT1,YA),(XT1,YB),(X1,YB),(X1,N0-.2),(NT1,N0-.2),(NT1,NTY),(NT0,NTY),(NT0,N1),(NX,N1),(NX,N0),(XB,N0),(XB,Y1),(X0,Y1)]
    K=['S','b','TS','TE','b','E','b','NE','NN','b','N','NW','NS','W','SN','SW'];mir=lambda L:[(-x,y) for x,y in L][::-1]
    if not W:P=mir(P);K=K[:-1][::-1]+K[-1:]
    hx=(-15.1,-11.75,2.4) if W else (-1e3,-20.3,5.7)                    # lecture hall against the inner side
    lamp='globe' if W else 'lantern'
    for (p,r),k in zip(edges_(P),K):
        L=math.dist(p,r)
        if k=='b':fwall(b,p,r,lv,rng,xs=[])
        elif k in('TS','TE'):giant(b,p,r,lv,rng,lamp)
        elif k=='S':
            # the road bridge covers the third floor of the outer end
            br=(-28.4,-17.8) if W else (19.4,32.6);xs=bays(L);wx=[p[0]+(r[0]-p[0])*x/L for x in xs];st=dict(FST,flute=1,sp='zl_span') if W else FST
            fwall(b,p,r,lv,rng,st,xs,skip=lambda i,j:j<3 and br[0]-.8<wx[i]<br[1]+.8)
        elif k=='W':
            xs=bays(L);wy=[p[1]+(r[1]-p[1])*x/L for x in xs];fwall(b,p,r,lv,rng,FST,xs,skip=lambda i,j:j<2 and hx[1]-1<wy[i]<hx[2]+1)
        elif k=='E':
            xs=bays(L);wy=[p[1]+(r[1]-p[1])*x/L for x in xs];ly=(-5.9,2.7) if W else (-10,-1.9);fwall(b,p,r,lv,rng,FST,xs,skip=lambda i,j:j<3 and ly[0]-1<wy[i]<ly[1]+1,doors=())
        elif k=='NN':fwall(b,p,r,lv,rng,dict(FST,bars=0),spread(L,3,4.0),doors=(1,))
        elif k=='N':n=len(bays(L));fwall(b,p,r,lv,rng,FST,doors=(n-4,n-3,n-2) if W else (1,2,3))
        else:fwall(b,p,r,lv,rng)
    cornice(b,P,True,FF,FC,.80,'zl_stone4',lv,lip='zl_stone4',zc=FF+.92);b.fill([(x,y,FC-.9) for x,y in inset(P,.8)],'z_felt')
    if lv>=0:b.sweep(P,[(.12,0),(.12,1.0),(.02,1.06),(0,1.06)],'zl_stone4',True)
    T=[(XT0+.02,YA),(XT1,YA),(XT1,YB),(XT0+.02,YB)];N=[(NT0,N0),(NT1,N0),(NT1,NTY),(NT0,NTY)]
    for t in(T,N):attic(b,t if W else mir(t),lv,rng)
    # granite landing in the corner and six steps that wrap round it
    n=6;d=.36
    for i in range(n):
        z=1.0*(n-i)/n;e=d*i;x0,x1=(XT0,X1+e) if W else (-X1-e,-XT0);y0,y1=Y0-e,YB
        q0=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for (p,r),k in zip(edges_(q0),'senw'):
            if k=='s' or k==('e' if W else 'w'):b.face([(*p,z-1/n),(*r,z-1/n),(*r,z),(*p,z)],'zl_step')
        # tread as an L so that nothing overlaps
        if i==0:flr(b,x0,x1,y0,y1,z,'zl_pave')
        else:
            flr(b,x0,x1,y0,y0+d,z,'zl_step')
            u=(x1-d,x1) if W else (x0,x0+d);flr(b,*u,y0+d,y1,z,'zl_step')
    ck=[(XT0-.75,XT0,Y0-n*d-.25,Y0),(X1,X1+n*d+.25,YB,YB+.75)]
    for a,c,e,f in ck:
        a,c=(a,c) if W else (-c,-a);b.box(a,c,e,f,0,1.12,'zl_stone4','b')
    z=FC-.9;M=lambda x:x if W else -x
    if lv>=0:
        s.head(*sorted((M(13),M(17.5))),-9 if W else -12,-5.5 if W else -8.5,z,2.3,'zl_stone4','z_felt')
        for y in range(int(Y1)+12,int(N0)-4,12):                          # raised felt joints seen from the air
            u=sorted((M(XB+.9),M(XB+10)));b.box(*u,y-.12,y+.12,z,z+.16,'z_edge','b')
        for y in((N0+Y1)/2-6,(N0+Y1)/2+14):u=sorted((M(XB+.8),M(X1-.8)));b.box(*u,y-.15,y+.15,z,z+.55,'zl_stone4','b')
        for x in(-22,-13,-4):b.box(*sorted((M(x),M(x+.24))),Y0+2,Y1-2,z,z+.16,'z_edge','b')
        mast(b,M(16),(YA+YB)/2,FA-.6,7.5,.9,lv)
        s.clutter(P,z+.02,10) if lv>0 else 0
        if W:                                                            # solar panels on the west half of the south wing
            for i in range(3):
                for j in range(4 if i<2 else 3):
                    x,y=-27+i*7.3,-57.5+j*3.6+(0 if i<2 else 3.6);b.face([(x,y,z+.25),(x+6.6,y,z+.25),(x+6.6,y+1.9,z+1.25),(x,y+1.9,z+1.25)],'solar');b.box(x,x+6.6,y,y+.08,z,z+.25,'steel','bt');b.face([(x+6.6,y,z+.21),(x,y,z+.21),(x,y+1.9,z+1.21),(x+6.6,y+1.9,z+1.21)],'steel');b.box(x,x+6.6,y+1.8,y+1.88,z,z+1.24,'steel','bt')
        else:
            for x,y,r in((30.4,-53,1.7),(28.6,-58.3,1.9),(-5,-61.6,1.2)):dish(b,x,y,z,r,170,'z_dish',45,lv)
    if W:hallW(s)
def hallW(s):
    """西阶梯教室: single raked room behind the bar (no photo: height and openings assumed)"""
    b,lv,rng=s.b,s.lv,s.rng;P=[(8.7,2.4),(-15.1,2.4),(-15.1,-11.75),(8.7,-11.75)];lowhall(b,P,8.0,lv,rng)
def lowhall(b,P,h,lv,rng,closed=False):
    st=dict(FST,d=.15,ac=0,bars=0)
    for p,r in zip(P,P[1:]):
        L=math.dist(p,r)
        if L>7:fac(b,p,r,0,3.4,h-1.2,h,spread(L,max(1,int((L-2)/4)),4),1.7,1.7,[(3.6,h-1.25)],st,lv,rng)
        else:
            with edge(b,p,r):q(b,0,L,0,h,0,'zl_stone4')
    b.sweep(P,[(0,h-.62),(.10,h-.6),(.10,h-.5),(.45,h-.36),(.45,h),(-.35,h),(-.35,h-.4)] if lv>=0 else [(.3,h-.4),(.3,h),(-.35,h),(-.35,h-.4)],'zl_stone4')
    if lv>=0:b.sweep(P,[(.1,0),(.1,.9),(0,.95)],'zl_stone4')
    b.fill([(x,y,h-.4) for x,y in P],'z_felt')
def hallE(s):
    b,lv,rng=s.b,s.lv,s.rng;n=12;cx,ry=-.9,13.0;P=[(-12.0,-14.4),(cx,-14.3)]+[(cx+12.6*math.sin(math.pi*i/n),-1.4-12.95*math.cos(math.pi*i/n)) for i in range(1,n)]+[(cx,11.55),(-12.0,11.6)]
    st=dict(FST,d=.15,ac=0,bars=0);h=8.0
    for p,r in zip(P,P[1:]):
        L=math.dist(p,r)
        if L>9:fac(b,p,r,0,3.4,h-1.2,h,spread(L,2,4),1.7,1.7,[(3.6,h-1.25)],st,lv,rng)
        else:fac(b,p,r,0,3.4,h-1.2,h,[L/2],1.3,1.3,[(5.2,h-1.25)],st,lv,rng)
    b.sweep(P,[(0,h-.62),(.10,h-.6),(.10,h-.5),(.45,h-.36),(.45,h),(-.35,h),(-.35,h-.4)] if lv>=0 else [(.3,h-.4),(.3,h),(-.35,h),(-.35,h-.4)],'zl_stone4')
    if lv>=0:b.sweep(P,[(.1,0),(.1,.9),(0,.95)],'zl_stone4')
    b.fill([(x,y,h-.4) for x,y in P],'membrane')
BT,BW0,BW1,BU=13.9,10.05,12.6,8.6                                        # road bridge: top, window sill and head, underside
def span(b,L,D,plan,lv,rng,roof='z_felt'):
    """bridge of length L along x, depth D along y from 0 to D; both long faces get the same elevation"""
    sk='zl_stone4';st=dict(FST,d=.16,ac=.12,bars=0,v=(.25,.5,.75),h=(.45,));tot=sum(l for _,l in plan);plan=[(k,l*L/tot) for k,l in plan]
    zc=12.72
    for face in(0,1):
        with b.at(0 if face==0 else L,0 if face==0 else D,0,180*face):
            x=0
            for k,l in(plan if face==0 else plan[::-1]):
                a,c=x,x+l;x=c
                if k=='p':b.box(a,c,-.30,.9,0,zc,sk,'t' if face==0 else 't');b.box(a-.06,c+.06,-.36,.96,0,.8,sk,'b') if lv>=0 else 0;continue
                n=3 if k=='t' else 1;wd=2.45 if n==3 else 2.3;pit=min(3.05,(l-.3)/n) if n==3 else l
                xs=[(a+c)/2+(i-(n-1)/2)*pit for i in range(n)];solid=k=='s'
                q(b,a,c,(0 if solid else BU),BW0-.28,0,sk);u=a
                b.box(a,c,-.14,0,BW0-.28,BW0,sk,'n')
                for xc in xs:
                    q(b,u,xc-wd/2,BW0,BW1,0,sk);u=xc+wd/2
                    if lv>=0:jamb(b,xc-wd/2,0,.3,BW0,BW1,sk,1);jamb(b,u,0,.3,BW0,BW1,sk,0);soff(b,xc-wd/2,u,0,.3,BW1,sk);flr(b,xc-wd/2,u,0,.3,BW0,sk)
                    glaz(b,xc-wd/2,u,BW0,BW1,.25 if lv>=0 else 0,st['v'],st['h'],'z_framed',lv,rng)
                q(b,u,c,BW0,BW1,0,sk);q(b,a,c,BW1,zc+.3,0,sk)
                if solid:
                    for z0,z1 in((1.9,4.35),(5.95,8.4)):
                        xc=(a+c)/2;glaz(b,xc-1.0,xc+1.0,z0,z1,-.06,st['v'],st['h'],'z_framed',lv,rng)
                        if lv>=0:b.box(xc-1.1,xc+1.1,-.12,0,z0-.12,z0,sk,'n')
            b.sweep([(0,0),(L,0)],[(0,zc),(.34,zc),(.36,zc+.12),(.50,zc+.24),(.62,zc+.52),(.70,zc+.54),(.70,BT),(-.4,BT),(-.4,BT-.5)] if lv>=0 else [(0,zc),(.7,zc+.5),(.7,BT),(-.4,BT),(-.4,BT-.5)],sk)
    x=0
    for k,l in plan:                                                       # coffered soffit, side walls of solid bays
        a,c=x,x+l;x=c
        if k=='p':soff(b,a,c,.9,D-.9,BU-.55,'z_soffit');b.box(a,c,.9,D-.9,BU-.55,BU,sk,'tbns')
        if k in'tw':
            soff(b,a,c,0,D,BU,'z_soffit')
            if lv>0:
                for i in range(1,4):y=D*i/4;b.box(a,c,y-.18,y+.18,BU-.42,BU,'z_soffit','t')
                if k=='t':
                    for i in(1,2):xx=a+l*i/3;b.box(xx-.16,xx+.16,0,D,BU-.38,BU,'z_soffit','t')
        if k=='s':b.face([(a,D,0),(a,0,0),(a,0,BU),(a,D,BU)],sk);b.face([(c,0,0),(c,D,0),(c,D,BU),(c,0,BU)],sk)
    flr(b,0,L,.4,D-.4,BT-.5,roof)
    b.face([(0,D,BU),(0,0,BU),(0,0,BT-.5),(0,D,BT-.5)],sk);b.face([(L,0,BU),(L,D,BU),(L,D,BT-.5),(L,0,BT-.5)],sk)
    for y0,y1 in((-.70,.4),(D-.4,D+.70)):                                  # ends of the cornice slab
        b.face([(0,y1,zc+.3),(0,y0,zc+.3),(0,y0,BT),(0,y1,BT)],sk);b.face([(L,y0,zc+.3),(L,y1,zc+.3),(L,y1,BT),(L,y0,BT)],sk)
    if lv>0:
        x=0;P=[]
        for k,l in plan:
            if k=='t':P+=[x-.65,x+l+.65]
            x+=l
        for xx in P:
            for y in(-1.0,D+1.0):lantern(b,xx,y,0,2.15,.42,.95,lv)
def bridgeW(s):                                                             # south end (西配楼) is the solid bay
    b=s.b
    with b.at(-6.1,9.9,0,-90):span(b,24.9,10.2,[('w',3.5),('p',1.3),('t',9.3),('p',1.3),('w',3.3),('p',1.3),('s',4.6)],s.lv,s.rng)
def bridgeE(s):
    b=s.b
    with b.at(-5.0,17.5,0,-90):span(b,29.1,12.6,[('w',3.6),('p',1.4),('t',9.6),('p',1.4),('w',3.5),('p',1.4),('w',4.0),('p',1.2),('s',3.0)],s.lv,s.rng,'membrane')
def link(s):
    """two storeys open for cars and one glazed storey over them, between the flanks and 中央主楼 (no photo, modelled on the road bridges)"""
    X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];b=s.b
    with b.at(min(X),min(Y)):span(b,max(X)-min(X),max(Y)-min(Y),[('p',1.0),('w',4.6),('p',1.0),('w',5),('p',1.0),('w',4.6),('p',1.0)],s.lv,s.rng)
    if s.id==79699868 and s.lv>=0:                                        # the two long silver ducts on the east link
        for y in(-1.6,1.0):b.push(Matrix.Translation((min(X)+1.5,y,BT+.45)));b.tube((0,0,0),(max(X)-min(X)-3,0,0),.75,'alu_white',12 if s.lv>0 else 6);[b.box(u-.15,u+.15,-.5,.5,-.95,-.55,'steel','b') for u in(1,max(X)-min(X)-4)];b.pop()
def low(s):
    P=s.fp;lv,rng=s.lv,s.rng;b=s.b;h=8.2;st=dict(FST,bars=0,ac=.15)
    for p,r in edges_(P):
        L=math.dist(p,r);xs=spread(L,int((L-1.5)/4),4) if L>7 else []
        if xs:fac(b,p,r,0,1.0,h-.5,h,xs,2.0,2.0,[(1.2,3.6),(5.0,7.4)],st,lv,rng)
        else:
            with edge(b,p,r):q(b,0,L,0,h,0,'zl_stone4')
    b.sweep(P,[(0,h-.4),(.1,h-.38),(.1,h-.25),(.4,h-.1),(.4,h+.3),(-.3,h+.3),(-.3,h)],'zl_stone4',True);b.fill([(x,y,h) for x,y in P],'z_felt')
    if lv>0:s.clutter(P,h+.02,6)
def peilou(s):
    """东配楼: four storeys, U shaped, same skin and windows; three street doors in the long north front"""
    b,lv,rng=s.b,s.lv,s.rng;P=[(-38,-16),(-21.1,-16),(-21.1,-11.4),(35.3,-11.4),(35.3,-15.7),(52.5,-15.7),(52.5,12.5),(35.5,12.5),(35.5,3.6),(-22.4,3.6),(-22.4,10.8),(-38,10.8)]
    for (p,r),k in zip(edges_(P),['S','b','S','b','S','E','N','b','D','b','BR','W']):
        L=math.dist(p,r)
        if k=='D':
            xs=bays(L);n=len(xs);fwall(b,p,r,lv,rng,FST,xs,doors=(n-6,n-5,n-4))
        elif k=='BR':fwall(b,p,r,lv,rng,FST,spread(L,3,4.1),skip=lambda i,j:j<3)
        else:fwall(b,p,r,lv,rng,FST,[] if L<5 else None)
    cornice(b,P,True,FF,FC,.80,'zl_stone4',lv,lip='zl_stone4',zc=FF+.92);z=FC-.9;b.fill([(x,y,z) for x,y in inset(P,.8)],'z_felt')
    if lv>=0:
        b.sweep(P,[(.12,0),(.12,1.0),(.02,1.06),(0,1.06)],'zl_stone4',True);s.head(-29,-23.4,-1,2.6,z,2.6,'zl_stone4','z_felt')
        for x,y,r in((-33.5,-7.2,1.6),(-29.6,-6.6,1.4)):dish(b,x,y,z,r,170,'z_dish',50,lv)
        s.clutter(P,z+.02,14) if lv>0 else 0
SPEC={79699845:main,79699846:flank,84653294:lambda s:flank(s,True),817157929:hallE,79699857:link,79699868:link,743595592:bridgeW,79699858:bridgeE,1312433511:low,1312433512:low,84653292:peilou}
PLAIN.update(z_pole=((.47,.47,.46),.30,.75),z_flag=((.42,.012,.014),.8,0),z_flagy=((.80,.55,.03),.7,0),z_plinth=((.10,.10,.10),.45,0))
def flagpoles():
    """主楼 square: two staggered rows of steel poles on each side (清華大學東主樓與東配樓.jpg, 西主樓與西配樓.jpg: 3.6 m apart, 8.8 m and 7.2 m high, white domed foot) and the tall national flag on a flush dark plinth (Main_building_..._20190709103617_.jpg)"""
    b=B('z_zhulou_flagpoles');n=14 if LV>1 else 8 if LV>0 else 5
    if LV<0:return None
    def pole(x,y,h,r):
        if LV>0:b.lathe([(.24,.02),(.23,.045),(.12,.085),(r+.02,.12)],'tile_white',n+4,x,y)
        for z0,z1,a,c in((.02,h*.36,r,r*.86),(h*.36,h*.70,r*.82,r*.66),(h*.70,h,r*.62,r*.42)):b.lathe([(a,z0),(c,z1),(c*.95,z1)],'z_pole',n,x,y)
        if LV>0:b.ball(r*1.05,x,y,h+r*.9,'z_pole',8 if LV<2 else 12)
    cx=691.6;t=math.tan(math.radians(2.0))
    for s in(-1,1):
        for k in range(10):
            x=cx+s*(17.4+3.6*k);pole(x,-298.0+(x-cx)*t,8.8,.072)
        for k in range(9):
            x=cx+s*(18.6+3.6*k);pole(x,-299.7+(x-cx)*t,7.2,.060)
    x0,y0=690.9,-303.9;pole(x0,y0,17.2,.11)
    with b.at(x0,y0,0,2.0):
        for sx in(-1,1):
            for sy in(-1,1):b.box(sx*1.35-1.15,sx*1.35+1.15,sy*1.35-1.15,sy*1.35+1.15,0,.05,'z_plinth','b')
        # flag hanging in folds along the pole, no wind (Main_building_of_Tsinghua_University_20190709103617_.jpg)
        N=16 if LV>1 else 10 if LV>0 else 4;K=8 if LV>0 else 3
        def P(i,k):u=i/N;t=k/K;w=.62*(1-.35*t)+.12*math.sin(3*t);return (.10+w*u,(.13+.05*t)*math.sin(u*13+1.1*t)*min(1,u*4),16.85-2.55*t-(.75*u**1.4)*(1-t*.25))
        for sd in(0,1):
            for i in range(N):
                for k in range(K):q_=[P(i,k+1),P(i+1,k+1),P(i+1,k),P(i,k)];q_=[(x,y-.004*(1-2*sd),z) for x,y,z in q_];b.face(q_ if sd==0 else q_[::-1],'z_flag',None,True)
    return b.build()
build=zone(SPEC,lambda:[flagpoles()])
