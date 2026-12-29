"""北园教工食堂 (OSM 451304710).  Facts, photo list, solved street-view cameras and what is inferred: research/b_beiyuan.md.
One storey. Frame: origin = corner of the eaves beside the diagonal entrance, world (-473.4,912.0), turned 4.6 deg; u east, v north.  Name front WEST (中关村北大街) with a diagonal entrance, glass porch SOUTH, kitchen EAST (roof from the satellite)."""
from zkit import *
def _h(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
PLAIN.update(by_wall=(_h('968E89'),.9,0),by_walld=(_h('8A827D'),.9,0),by_eave=(_h('BFB5AB'),.8,0),by_soff=(_h('8C827B'),.9,0),by_roof=(_h('83736C'),.55,.15),by_rib=(_h('6A5B55'),.55,.15),by_black=(_h('26262A'),.6,.1),by_deck=(_h('97907F'),.92,0),by_deckl=(_h('B0A893'),.92,0),
  by_white=(_h('E6E6E2'),.45,0),by_g1=(_h('1A2226'),.05,0),by_g2=(_h('2A3639'),.05,0),by_gp=(_h('7E8C8A'),.07,0),by_alu=(_h('8C8D8D'),.4,.45),by_alul=(_h('A6A49E'),.38,.5),by_purple=(_h('56337A'),.5,0),by_gold=(_h('DDBB6A'),.3,.35),by_fas=(_h('8E8A85'),.42,.4),by_frm=(_h('75777A'),.4,.4),by_gu=(_h('56645F'),.07,0),by_gr=(_h('9B9993'),.8,0),by_grd=(_h('7D7B75'),.85,0),
  by_blk=(_h('232222'),.18,0),by_blkt=(_h('4A4846'),.2,0),by_pipe=(_h('A89A8F'),.6,0),by_red=(_h('C23B2E'),.45,.1),by_pan=(_h('2A3550'),.1,.1),by_hdr=(_h('D8D8D6'),.3,.5),by_yel=(_h('D3AE6A'),.85,0),by_con=(_h('BDBAB0'),.9,0),by_conl=(_h('97948B'),.9,0),by_pole=(_h('B9B6AE'),.85,0),by_wood=(_h('7F4837'),.6,0),by_yell=(_h('A98A52'),.85,0),by_cop=(_h('B79F78'),.85,0),by_ac=(_h('D9D8D2'),.6,0),by_acd=(_h('6A6D6E'),.6,.2),
  by_brick=(_h('A69D85'),.8,0),by_bj=(_h('8C8573'),.85,0),by_seat=(_h('CFC9B4'),.5,0),by_dark=(_h('1D1E20'),.8,0),by_rail=(_h('8D9196'),.4,.4),by_poster=(_h('B23A34'),.6,0),by_paper=(_h('E9E7E2'),.7,0))
AW=math.radians(4.6);O0=(-473.4,912.0)
UN,US=1.0,5.2;V0,V1=.75,-2.7;VS,VN=-13.6,15.2;UE,UE2=12.2,14.6;VK=-9.1
HALL=[(UN,V0),(US,V1),(US,VS),(UE2,VS),(UE2,VK),(UE,VK),(UE,VN),(UN,VN)]
CAN=[(.2,.98),(-.36,.30),(4.4,-3.8)]                       # eaves of the canopy over the diagonal entrance: junction with the west eaves, outer corner, junction with the south part [entrance photo and sv23_n909_h92 cut]
ZE,ZB,ZT,ZU=4.42,4.62,5.36,5.5                        # soffit, eave edge, top of the mansard, black upstand
HE='/System/Library/Fonts/STHeiti Medium.ttc'
def Q(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def holes(b,x0,x1,z0,z1,m,O):
    if LV<0:Q(b,x0,x1,z0,z1,0,m);return
    x=x0
    for a,c,e,g in sorted(O):
        if a>x:Q(b,x,a,z0,z1,0,m)
        if e>z0:Q(b,a,c,z0,e,0,m)
        if g<z1:Q(b,a,c,g,z1,0,m)
        x=c
    if x1>x:Q(b,x,x1,z0,z1,0,m)
def sash(b,x0,x1,z0,z1,y,f=.09,rail=None,g='by_g1',fr='by_white'):
    """white window frame in the plane y (outside is -y), glass just behind its face"""
    Q(b,x0,x1,z0,z1,y,g)
    if LV<0:return
    d=.045
    def bar(a,c,e,h):
        if LV>0:b.box(a,c,y-d,y,e,h,fr,'n')
        else:Q(b,a,c,e,h,y-.02,fr)
    bar(x0,x0+f,z0,z1);bar(x1-f,x1,z0,z1);bar(x0+f,x1-f,z0,z0+f);bar(x0+f,x1-f,z1-f,z1)
    if rail:
        bar(x0+f,x1-f,rail-.06,rail+.06)
        if LV>1:Q(b,x0+f,x1-f,z0+(rail-z0)*.62,z0+(rail-z0)*.62+.02,y-.004,'by_white')
def bay(b,c):
    """bay window: front light 1.22, two angled side lights, slab above and block below [photos]"""
    z0,z1=1.5,3.38;w,k,d=.61,.4,.45;P=[(c-w-k,0),(c-w,-d),(c+w,-d),(c+w+k,0)];off=lambda o:[(c-w-k-o*1.3,0),(c-w-o*.45,-d-o),(c+w+o*.45,-d-o),(c+w+k+o*1.3,0)]
    if LV<0:
        b.box(c-w-.2,c+w+.2,-d,0,1.06,3.68,'by_wall','n');Q(b,c-w-.1,c+w+.1,z0,z1,-d-.01,'by_g1');return
    b.prism(off(.08),1.06,z0,'by_wall',True,True);b.prism(off(.12),z1,z1+.3,'by_wall',True,True)
    for i,(p,q) in enumerate(zip(P,P[1:])):
        with edge(b,p,q):sash(b,0,math.dist(p,q),z0,z1,0,.1 if i==1 else .075,2.2 if i==1 else None,'by_g1' if i==1 else 'by_g2')
def flatwin(b,c,w,z0,z1,cols=2):
    a=c-w/2
    if LV<0:Q(b,a,a+w,z0,z1,-.01,'by_g1');return
    r=.12;b.face([(a,0,z0),(a,r,z0),(a,r,z1),(a,0,z1)],'by_wall');b.face([(a+w,0,z1),(a+w,r,z1),(a+w,r,z0),(a+w,0,z0)],'by_wall');b.face([(a,0,z1),(a,r,z1),(a+w,r,z1),(a+w,0,z1)],'by_wall');b.face([(a,0,z0),(a+w,0,z0),(a+w,r,z0),(a,r,z0)],'by_wall')
    for i in range(cols):sash(b,a+w*i/cols,a+w*(i+1)/cols,z0,z1,r,.07,None,'by_g1')
def pier(b,x,w=.36,d=.13,z1=ZE,m='by_wall'):b.box(x-w/2,x+w/2,-d,0,0,z1,m,'nb')
def drain(b,x,z1=ZE,y=0):
    if LV<0:return
    n=8 if LV>0 else 5;b.tube((x,y-.11,.12),(x,y-.11,z1),.055,'by_pipe',n);b.tube((x,y-.11,.12),(x+.12,y-.2,.03),.055,'by_pipe',n)
    if LV>0:
        for z in(1.2,2.55,3.8):b.cyl(.068,z,z+.05,'by_pipe',x,y-.11,8);b.box(x-.08,x+.08,y-.05,y,z,z+.03,'by_pipe','n')
def shift(L,d):
    """polyline moved to its left by d (mitred)"""
    R_=[]
    for i,p in enumerate(L):
        n=[]
        for a,c in((i-1,i),(i,i+1)):
            if a<0 or c>=len(L):continue
            dx,dy=L[c][0]-L[a][0],L[c][1]-L[a][1];l=math.hypot(dx,dy);n.append((-dy/l,dx/l))
        if len(n)==1:R_.append((p[0]+n[0][0]*d,p[1]+n[0][1]*d))
        else:
            k=1+n[0][0]*n[1][0]+n[0][1]*n[1][1];R_.append((p[0]+(n[0][0]+n[1][0])*d/k,p[1]+(n[0][1]+n[1][1])*d/k))
    return R_
def mansard(b,L,hip=(0,0),run=.72,pitch=.29,up=0.,deep=2.6):
    """metal skirt along the eave line L (building on its left): soffit, pale eave edge, ribbed slope, black upstand; hip: how much the top line is cut back at the ends"""
    ZT=globals()['ZT']+up;ZU=globals()['ZU']+up;T=shift(L,run);W=shift(L,deep);B=shift(L,run+.3)
    def cut(P,h):
        P=list(P)
        for e,i,j in((h[0],0,1),(h[1],-1,-2)):
            if e:l=math.dist(P[i],P[j]);P[i]=tuple(P[i][k]+(P[j][k]-P[i][k])*e/l for k in(0,1))
        return P
    T=cut(T,hip);B=cut(B,hip);n=len(L)
    for i in range(n-1):
        p,q,t,u=L[i],L[i+1],T[i],T[i+1];a,c=B[i],B[i+1];w,x=W[i],W[i+1]
        b.face([(*p,ZE),(*w,ZE),(*x,ZE),(*q,ZE)],'by_soff')
        b.face([(*p,ZE),(*q,ZE),(*q,ZB),(*p,ZB)],'by_eave')
        b.face([(*p,ZB),(*q,ZB),(*u,ZT),(*t,ZT)],'by_roof')
        b.face([(*t,ZT),(*u,ZT),(*u,ZU),(*t,ZU)],'by_black');b.face([(*t,ZU),(*u,ZU),(*c,ZU),(*a,ZU)],'by_black');b.face([(*c,5.12),(*a,5.12),(*a,ZU),(*c,ZU)],'by_black')
        if LV>0:
            l=math.dist(p,q);k=int(l/pitch);D=((q[0]-p[0])/l,(q[1]-p[1])/l);N=(-D[1],D[0]);f0=(t[0]-p[0])*D[0]+(t[1]-p[1])*D[1];f1=(u[0]-p[0])*D[0]+(u[1]-p[1])*D[1]
            for j in range(k+1):
                x0=(j+.5)*l/(k+1);top=1.
                if x0<f0:top=x0/f0
                elif x0>f1:top=(l-x0)/(l-f1)
                if top<.06:continue
                P=lambda s,h,o:(p[0]+D[0]*(x0+o)+N[0]*run*s,p[1]+D[1]*(x0+o)+N[1]*run*s,ZB+(ZT-ZB)*s+h)
                for o,m,s0 in((-.02,'by_rib',1),(.02,'by_rib',-1)):
                    f=[P(0,0,o),P(0,.05,o),P(top,.05,o),P(top,0,o)];b.face(f if s0>0 else f[::-1],m)
                b.face([P(0,.05,-.02),P(0,.05,.02),P(top,.05,.02),P(top,.05,-.02)],'by_rib');b.face([P(0,0,-.02),P(0,0,.02),P(0,.05,.02),P(0,.05,-.02)],'by_rib')
    for e,i,s in((hip[0],0,1),(hip[1],-1,-1)):
        p,t,a,w=L[i],T[i],B[i],W[i];o=shift(L,run+.3)[i]
        if e:                                                                                     # hipped end
            f=[(*p,ZB),(*t,ZT),(*a,ZT),(*o,ZB)];b.face(f if s>0 else f[::-1],'by_roof');q=shift(L,2.0)[i];g=[(*o,ZE),(*o,ZB),(*q,ZB),(*q,ZE)];b.face(g if s<0 else g[::-1],'by_wall');f=[(*t,ZT),(*t,ZU),(*a,ZU),(*a,ZT)];b.face(f[::-1] if s<0 else f,'by_black');f=[(*p,ZE),(*p,ZB),(*o,ZB),(*o,ZE)];b.face(f if s>0 else f[::-1],'by_eave')
        else:
            f=[(*p,ZE),(*p,ZB),(*t,ZT),(*t,ZU),(*a,ZU),(*a,ZE)];b.face(f if s>0 else f[::-1],'by_wall')
def fin(b,x0,x1):
    """gable slab with stepped corbels, standing on the wall end; frame of the wall, x0..x1 = its thickness"""
    P=[(.8,ZE-.8),(0.,ZE-.8),(0.,3.5),(-.3,3.5),(-.3,3.78),(-.55,3.78),(-.55,4.08),(-.98,4.08),(-.98,4.74),(-.1,5.56),(.8,5.56)]
    if LV<0:P=[(.8,3.5),(-.2,3.5),(-.98,4.08),(-.98,4.74),(-.1,5.56),(.8,5.56)]
    b.face([(x0,y,z) for y,z in P],'by_wall');b.face([(x1,y,z) for y,z in P[::-1]],'by_wall')
    for (y,z),(y2,z2) in zip(P,P[1:]+P[:1]):b.face([(x0,y2,z2),(x0,y,z),(x1,y,z),(x1,y2,z2)],'by_eave' if (y,z)==(-.98,4.74) else 'by_wall')
def door_lights(b,xs,z0,z1,y,trans,ups,doors,g,fr='by_alul',band=1.32):
    """row of glazed lights with a transom rail; doors = indices of leaves; purple band across"""
    Q(b,xs[0],xs[-1],z0,z1,y,g)
    if LV<0:return
    d=.07;bx=lambda a,c,e,h,o=0:b.box(a,c,y-d-o,y,e,h,fr,'n') if LV>0 else Q(b,a,c,e,h,y-d,fr)
    for i,x in enumerate(xs):a=x-.035 if 0<i<len(xs)-1 else(x if i==0 else x-.07);bx(a,a+.07,z0,trans)
    for x in ups:a=min(max(x-.035,xs[0]),xs[-1]-.07);bx(a,a+.07,trans+.06,z1-.06)
    bx(xs[0],xs[-1],trans,trans+.06,.01);bx(xs[0],xs[-1],z1-.06,z1,.01)
    for a,c in zip(xs,xs[1:]):Q(b,a+.035,c-.035,z0+band-.07,z0+band+.07,y-.02,'by_purple')
    for i in doors:
        a,c=xs[i]+.035,xs[i+1]-.035;f=.085
        for q in((a,a+f,z0+.02,trans),(c-f,c,z0+.02,trans),(a+f,c-f,z0+.02,z0+.24),(a+f,c-f,trans-f,trans)):b.box(q[0],q[1],y-.1,y-.0,q[2],q[3],fr,'n') if LV>0 else Q(b,*q,y-.08,fr)
        if LV>0:
            h=c-.05 if (i-doors[0])%2==0 else a+.05
            b.tube((h,y-.17,z0+.75),(h,y-.17,z0+1.75),.018,'by_alul',6)
            for zz in(.85,1.65):b.tube((h,y-.17,z0+zz),(h,y-.09,z0+zz),.012,'by_alul',5)
def rail(b,P,h=.95,m='by_rail'):
    """tubular hand rail along the polyline P (x,y,z of the ground), with uprights"""
    if LV<0:return
    n=7 if LV>0 else 4;T=[(x,y,z+h) for x,y,z in P]
    for a,c in zip(T,T[1:]):b.tube(a,c,.03,m,n)
    for a,c in zip(P,P[1:]):
        l=math.dist(a,c);k=max(1,round(l/(.14 if LV>0 else 1.2)))
        for i in range(k+1):
            t=i/k;p=tuple(a[j]+(c[j]-a[j])*t for j in range(3));b.tube(p,(p[0],p[1],p[2]+h),.022 if i%7==0 else .011,m,5 if LV>0 else 4)
def acunit(b,x,y,z,r=0,w=.95,h=1.2,d=.38):
    with b.at(x,y,0,r):
        if z>1:b.box(-w/2+.05,w/2-.05,-d/2+.04,d/2-.04,z,z+.12,'by_acd','b');z+=.12
        b.box(-w/2,w/2,-d/2,d/2,z,z+h,'by_ac','' if z>1.05 else 'b')
        if LV>0:
            for k in((.5,) if h<.9 else(.27,.75)):
                c=[(-.1+.27*math.cos(math.radians(a)),-d/2-.006,z+h*k+.27*math.sin(math.radians(a))) for a in range(0,360,30)];b.face(c,'by_acd')
def beiyuan(s):
    b,rng=s.b,s.rng;cx,cy,A=s.cx,s.cy,math.radians(s.A);dx,dy=O0[0]-cx,O0[1]-cy
    with b.at(dx*math.cos(A)+dy*math.sin(A),-dx*math.sin(A)+dy*math.cos(A),0,math.degrees(AW-A)):_by(b,rng)
def _by(b,rng):
    W='by_wall'
    # ---- west front, north part: four bays between piers
    with edge(b,(UN,VN),(UN,V0)):
        L=VN-V0;Q(b,0,L,0,ZE+.05,0,W)
        for v in(13.25,9.5,5.95,2.47):bay(b,VN-v)
        for v in(11.4,7.75,4.2):pier(b,VN-v)
        pier(b,L-.2,.4,.1);fin(b,0,.5);drain(b,VN-7.45);b.box(0,.5,-.02,0,0,3.52,W,'nb')
    # ---- west front, south part: three bays
    with edge(b,(US,V1),(US,VS)):
        L=V1-VS;Q(b,0,L,0,ZE+.05,0,W)
        for v in(-4.35,-7.95,-11.55):bay(b,V1-v)
        for v in(-6.15,-9.75):pier(b,V1-v)
        fin(b,L-.5,L);drain(b,.42);drain(b,L-.75);b.box(L-.5,L,-.02,0,0,3.52,W,'nb')
    # ---- diagonal entrance
    with edge(b,(UN,V0),(US,V1)):
        L=math.dist((UN,V0),(US,V1));c=L/2+.05;d0,d1=c-1.2,c+1.2;z0=.35
        holes(b,0,L,0,ZE+.05,W,[(d0,d1,0,3.4)])
        if LV>=0:
            r=.16;b.face([(d0,0,0),(d0,r,0),(d0,r,3.4),(d0,0,3.4)],W);b.face([(d1,0,3.4),(d1,r,3.4),(d1,r,0),(d1,0,0)],W);b.face([(d0,0,3.4),(d0,r,3.4),(d1,r,3.4),(d1,0,3.4)],W);Q(b,d0,d1,0,z0,r,'by_blk')
            b.box(d0,d1,0,r,0,z0,'by_blkt','snb')
        else:r=-.02
        door_lights(b,[d0,c-.8,c,c+.8,d1],z0,3.4,r,2.85,[d0,c-.8,c+.8,d1],[1,2],'by_g1')
        if LV>0:
            for x,w_,h_,m in((c-.6,.24,.34,'by_purple'),(c+.27,.42,.62,'by_purple')):Q(b,x,x+w_,1.76,1.76+h_,r-.03,m);Q(b,x+w_*.2,x+w_*.8,1.76+h_*.25,1.76+h_*.72,r-.034,'by_paper')
            Q(b,c-.33,c-.1,1.78,2.08,r-.03,'by_paper')
        if LV>=0:
            b.box(c-1.52,c+1.52,-.2,0,3.54,3.78,W,'n');b.box(c-1.42,c+1.42,-.12,0,3.45,3.54,W,'nt');text(b,'北园',c,0,3.86,.62,'by_gold',HE,.05,1.45)
            for x in(c-1.9,c+1.95):b.box(x-.22,x+.22,-.16,0,0,ZE,W,'nb');b.box(x-.23,x+.23,-.17,-.16,z0,z0+.17,'by_blk','nb')
            for a,e in((d0-.45,d0),(d1,d1+.5)):b.box(a,e,-.03,0,z0,z0+.17,'by_blk','nb')
            pier(b,.2,.4,.1);pier(b,L-.12,.24,.06)
            Y=[(c-2.2,0),(c-2.2,-.75),(c-1.62,-1.3),(c+1.62,-1.3),(c+2.2,-.75),(c+2.2,0)];b.prism(Y[::1],0,z0,'by_blk',mt='by_blkt')
            Y2=[(c-3.0,0),(c-3.0,-.7),(c-1.95,-1.72),(c+1.95,-1.72),(c+3.0,-.7),(c+3.0,0)];b.prism(Y2,0,.17,'by_blk',mt='by_blkt')
            for e in(-1,1):
                P=[(c+e*2.22,0),(c+e*3.02,0),(c+e*3.02,-.62),(c+e*2.62,-1.02),(c+e*2.22,-.8)];b.prism(P if sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(P,P[1:]+P[:1]))>0 else P[::-1],0,.6,'by_blk')
            b.lathe([(0,ZE-.13),(.17,ZE-.1),(.21,ZE-.03),(.21,ZE)],'by_white',14,c,-.75) if LV>0 else None
    if LV>0:                                                                                      # the loose cable from the eaves to the pipe [photo]
        P=[(4.5,-3.6,4.6),(4.35,-3.75,4.3),(4.5,-3.55,3.85),(4.75,-3.3,3.55),(5.0,-3.0,3.62)]
        for p,q in zip(P,P[1:]):b.tube(p,q,.02,'by_eave',5)
    # ---- south front with the glass porch
    with edge(b,(US,VS),(UE2,VS)):
        L=UE2-US;p0,p1=9.05-2.35-US,9.05+2.35-US;D=.62
        holes(b,0,L,0,ZT-.35,W,[(p0+.2,p1-.2,0,3.7),(12.9-US,14.0-US,1.55,3.45)]);flatwin(b,13.45-US,1.1,1.55,3.45)
        fin(b,0,.5);b.box(0,.5,-.02,0,0,3.52,W,'nb');fin(b,p1+.25,p1+.75);drain(b,p1+1.05);b.box(p1+1.0,L+.02,-.06,.24,ZT-.36,ZT-.16,'by_black','')
        porch(b,(p0+p1)/2,D,rng)
    # ---- north front
    with edge(b,(UE,VN),(UN,VN)):
        L=UE-UN;O=[(L-2.6,1.7),(L-5.2,1.7),(L-8.4,1.7)];holes(b,0,L,0,ZE+.05,W,[(x-w/2,x+w/2,1.4,3.3) for x,w in O])
        for x,w in O:flatwin(b,x,w,1.4,3.3)
        fin(b,L-.5,L);b.box(L-.5,L,-.02,0,0,3.52,W,'nb')
        for x in(L-3.9,L-6.8):pier(b,x)
    # ---- east walls above the kitchen and the small return in the south-east
    with edge(b,(UE2,VS),(UE2,VK)):Q(b,0,VK-VS,0,ZT-.35,0,W);b.box(0,VK-VS,-.06,.24,ZT-.36,ZT-.16,'by_black','')
    with edge(b,(UE,VK),(UE,VN)):Q(b,0,8.3-VK,4.0,ZT-.2,0,W);Q(b,8.3-VK,VN-VK,0,ZT-.2,0,W);b.box(0,VN-VK,-.05,.25,ZT-.21,ZU,'by_black','')
    with edge(b,(UE2,VK),(UE,VK)):Q(b,0,UE2-UE,4.0,ZT-.2,0,W);b.box(0,UE2-UE+.05,-.05,.25,ZT-.21,ZU,'by_black','')
    # ---- roof
    mansard(b,[(.2,VN-.5),*CAN,(4.4,VS+.5)],deep=1.3);mansard(b,[(6.25,VS-.8),(11.75,VS-.8)],(.55,.55),up=.2);mansard(b,[(UE,VN+.8),(UN+.5,VN+.8)])
    b.box(US+.5,6.75,VS-.03,VS+.3,ZE+.03,4.95,'by_black','');b.box(11.3,11.7,VS-.03,VS+.3,ZE+.03,4.95,'by_black','')
    DK=shift([(.2,VN),*CAN,(4.4,VS)],.75)+[(UE2,VS),(UE2,VK),(UE,VK),(UE,VN)];b.fill([(x,y,ZT-.2) for x,y in DK],'by_deck')
    if LV>=0:roof(b)
    # ---- kitchen: low flat roof east, a taller block with a louvred box, a store in the north (all from the satellite; walls inferred)
    K=[(UE,VK),(22.6,VK),(20.2,8.3),(UE,8.3)]
    for i,(p,q) in enumerate(zip(K[:3],K[1:])):
        with edge(b,p,q):
            l=math.dist(p,q);O=[]
            if i==0:O=[(l-2.6,l-1.6,.1,2.4),(l-6.2,l-4.6,1.3,2.7)] 
            elif i==1:O=[(x,x+1.5,1.3,2.7) for x in(1.6,5.2,8.8,12.4)]
            holes(b,0,l,0,3.95,'by_walld',O)
            for x0,x1,a,c in O:
                if a<1:Q(b,x0,x1,a-.1,c,.1 if LV>=0 else -.01,'by_acd');[b.face(f,'by_walld') for f in([(x0,0,a),(x0,.1,a),(x0,.1,c),(x0,0,c)],[(x1,0,c),(x1,.1,c),(x1,.1,a),(x1,0,a)],[(x0,0,c),(x0,.1,c),(x1,.1,c),(x1,0,c)])] if LV>=0 else 0
                else:flatwin(b,(x0+x1)/2,x1-x0,a,c)
            b.box(-.0,l,-.07,.25,3.95,4.25,'by_eave','');drain(b,l*.5+.6,3.95) if i else 0
    b.fill([(x,y,4.1) for x,y in K],'by_deckl')
    k0,k1,j0,j1=13.2,19.9,VK+.02,-5.2;b.box(k0,k1,j0,j1,4.1,6.3,W,'b');b.box(k0-.12,k1+.12,j0-.12,j1+.12,6.3,6.5,'by_eave','')
    louvre(b,15.2,17.6,-7.0,-5.4,6.5,7.75,.25,.95)                                                                # louvred box seen over the roof from the street
    louvre(b,4.9,5.95,.7,2.15,ZT-.2,8.0,1.95,2.75)                                                                 # white cabin with panes on the hall roof, seen from two street views
    N=(11.3,18.6,10.2,15.0);b.box(UE+.05,N[1],N[2],N[3],0,5.0,'by_walld','b');b.box(UE+.02,N[1]+.2,N[2]-.2,N[3]+.2,5.0,5.25,'by_eave','')
    if LV>=0:
        with edge(b,(N[1],N[2]),(N[1],N[3])):
            for x in(1.3,3.4):flatwin2(b,x,1.3,1.4,3.0)
    # ---- street wall, ochre panels: from the south-west corner to the street and southward, and north from the north-west corner [street view]
    ywall(b,[(US-.02,VS-.35),(.9,VS-.35),(.9,-31.)]);ywall(b,[(UN+.1,23.5),(UN+.1,VN+.03)])
    if LV>=0:                                                                                     # two benches before the wall beside the porch [photo]
        for u in(2.0,3.95):
            for k in range(4 if LV>0 else 1):w_=.1 if LV>0 else .46;b.box(u,u+1.75,-14.85+k*.12,-14.85+k*.12+w_,.42,.46,'by_wood','')
            for k in range(3 if LV>0 else 1):w_=.1 if LV>0 else .34;b.box(u,u+1.75,-14.4,-14.36,.52+k*.12,.52+k*.12+w_,'by_wood','')
            for x in(u+.08,u+1.61):b.box(x,x+.06,-14.82,-14.36,0,.42,'by_black','b');b.box(x,x+.06,-14.36,-14.32,0,.86,'by_black','b')
    # ---- cage round the outdoor units on the forecourt (yellow and black bar) [street view]
    pole(b,-5.,-4.5)                                                                              # concrete power pole on the pavement [street view]
    cage(b,-.35,7.75,-90);cage(b,2.3,-12.7,0)
def louvre(b,x0,x1,y0,y1,z0,z1,a,c):
    b.box(x0,x1,y0,y1,z0,z1,'by_white','b')
    if LV<0:return
    for p,q in(((x1,y1),(x0,y1)),((x0,y1),(x0,y0)),((x0,y0),(x1,y0))):
        with edge(b,p,q):
            l=math.dist(p,q)
            for i in range(4):Q(b,.1+(l-.2)*i/4+.04,.1+(l-.2)*(i+1)/4-.04,z0+a,z0+c,-.012,'by_dark')
def pole(b,u,v):
    b.cyl(.16,0,9.,'by_pole',u,v,12 if LV>0 else 6)
    if LV<0:return
    for i in range(8):b.cyl(.168,.5+i*.1,.6+i*.1,'by_black' if i%2 else 'gold',u,v,12,False)
    b.box(u-.06,u+.06,v-.9,v+.9,8.3,8.42,'by_acd','')
def flatwin2(b,c,w,z0,z1):
    """window laid on a wall without a hole"""
    sash(b,c-w/2,c,z0,z1,-.012,.07);sash(b,c,c+w/2,z0,z1,-.012,.07)
def ywall(b,L,h=2.4):
    for p,q in zip(L,L[1:]):
        with edge(b,p,q):
            l=math.dist(p,q);b.box(0,l,-.1,.0,0,h-.12,'by_yel','btn');b.box(0,l,.0,.12,0,h-.12,'by_con','bts');b.box(-.14,l+.14 if q!=L[-1] or len(L)==2 else l,-.15,.17,h-.12,h,'by_cop','')
            if LV>0:
                n=max(1,round(l/1.7))
                for y in(-.103,.123):
                    for i in range(1,n):x=l*i/n;f=[(x-.008,y,0),(x+.008,y,0),(x+.008,y,h-.12),(x-.008,y,h-.12)];b.face(f if y<0 else f[::-1],'by_yell' if y<0 else 'by_conl')
                    for z in(.75,1.5):f=[(0,y,z-.008),(l,y,z-.008),(l,y,z+.008),(0,y,z+.008)];b.face(f if y<0 else f[::-1],'by_yell' if y<0 else 'by_conl')
def cage(b,u,v,r):
    w,d,h=.75,.5,1.75
    with b.at(u,v,0,r):
        for x in(-.36,.38):acunit(b,x,0,0,0,.68,1.25,.34)
        if LV<0:return
        for x in(-w,w):
            for y in(-d,d):b.box(x-.02,x+.02,y-.02,y+.02,0,h,'by_rail','b')
        for y in(-d,d):b.box(-w+.02,w-.02,y-.015,y+.015,h-.04,h,'by_rail','');b.box(-w+.02,w-.02,y-.015,y+.015,.1,.14,'by_rail','')
        for x in(-w,w):b.box(x-.015,x+.015,-d+.02,d-.02,h-.04,h,'by_rail','');b.box(x-.015,x+.015,-d+.02,d-.02,.1,.14,'by_rail','')
        for i in range(10):b.box(-w+i*.15,-w+(i+1)*.15,-d-.035,-d-.015,1.28,1.38,'by_black' if i%2 else 'gold','')
        b.box(-.22,.2,-d-.04,-d-.015,1.5,1.66,'by_purple','')
        if LV>0:
            for i in range(1,12):x=-w+i*2*w/12;b.box(x-.004,x+.004,-d-.004,-d+.004,.14,h-.04,'by_rail','bt');b.box(x-.004,x+.004,d-.004,d+.004,.14,h-.04,'by_rail','bt')
            for i in range(1,11):
                z=.14+i*.145
                for y in(-d,d):b.box(-w+.02,w-.02,y-.003,y+.003,z-.004,z+.004,'by_rail','we')
                for x in(-w,w):b.box(x-.003,x+.003,-d+.02,d-.02,z-.004,z+.004,'by_rail','sn')
def roof(b):
    z=ZT-.2
    # solar collectors on red frames: high edge north with a pale header pipe [street view, satellite]
    y0,y1,zl,zh=4.9,7.9,z+.3,z+2.4;X=[2.4,4.8,7.2,9.6,11.6]
    P=lambda x,t,h=0:(x,y0+(y1-y0)*t,zl+(zh-zl)*t+h)
    for i,(a,c) in enumerate(zip(X,X[1:])):
        a+=.03;c-=.03;b.face([P(a,0,.08),P(c,0,.08),P(c,1,.08),P(a,1,.08)],'by_pan');b.face([P(a,1,.02),P(c,1,.02),P(c,0,.02),P(a,0,.02)],'by_acd')
        for q,r in((P(a,0),P(c,0)),(P(c,0),P(c,1)),(P(c,1),P(a,1)),(P(a,1),P(a,0))):b.face([(q[0],q[1],q[2]+.02),(r[0],r[1],r[2]+.02),(r[0],r[1],r[2]+.08),(q[0],q[1],q[2]+.08)],'by_hdr')
        if LV>0:
            for k in range(1,8):x=a+(c-a)*k/8;b.face([P(x-.012,0,.086),P(x+.012,0,.086),P(x+.012,1,.086),P(x-.012,1,.086)],'by_hdr')
    b.tube((X[0]-.1,y1+.05,zh+.12),(X[-1]+.1,y1+.05,zh+.12),.1,'by_hdr',8)
    for x in X:
        n=6 if LV>0 else 4;b.tube((x,y1,z),(x,y1,zh+.02),.05,'by_red',n);b.tube(P(x,0,-.02),P(x,1,-.02),.045,'by_red',n);b.tube((x,y0,z),P(x,0),.045,'by_red',n);b.tube((x,y0,z+.06),(x,y1,z+.06),.04,'by_red',n)
        if LV>0:
            for t in(.3,.65):q=P(x,t);b.tube((q[0],q[1],z+.06),q,.035,'by_red',5);b.tube((x,q[1],z+.06),P(x,t+.33 if t<.6 else 1),.028,'by_red',5)
    for x,y in((8.2,-1.2),(9.8,-1.2),(9.4,12.6)):acunit(b,x,y,z,0,1.2,1.0,.7)
    for x,y in((7.5,-6.8),(10.6,-9.4),(6.6,2.2)):b.tube((x,y,z),(x,y,z+.7),.09,'by_acd',8);b.lathe([(.16,z+.7),(.02,z+.86)],'by_acd',10,x,y);b.lathe([(.0,z+.7),(.16,z+.7)],'by_acd',10,x,y)
    b.box(7.0,8.3,-10.4,-9.1,z,z+.5,'by_acd','b');b.box(9.0,9.4,-6.,-1.8,z,z+.42,'by_ac','b')
    for x,y in((15.5,2.9),(16.6,3.0),(14.2,6.5)):acunit(b,x,y,4.1,0,1.1,1.1,.6)
    b.box(13.6,14.0,-5.1,5.5,4.1,4.5,'by_ac','b')
def porch(b,c,D,rng):
    """glass porch 4.7 x 2.5 on granite steps, sign 北园 on a metal fascia [Commons photo]; frame of the south wall"""
    w,d=2.35,2.5;F='by_frm'
    b.box(c-w,c+w,-d,0,0,D,'by_gr','nb')
    if LV<0:
        b.box(c-w,c+w,-d,0,D,3.7,'by_gp','nbt');b.box(c-w-.15,c+w+.15,-d-.2,0,3.7,4.28,'by_alul','n');b.box(c-w-.1,c+1.05,-d-1.5,-d,0,.45,'by_gr','nb');b.face([(c+1.05,-d-6.2,.02),(c+2.45,-d-6.2,.02),(c+2.45,-d,D),(c+1.05,-d,D)],'by_gr');return
    xs=[-2.35,-1.62,-.75,0,.75,1.58,2.35]
    # inside: pale brick wall with a dark opening, a table with two chairs
    Q(b,c-w+.2,c+w-.2,D,3.7,.0,'by_brick');Q(b,c-w+.2,c+w-.2,0,D,0,'by_dark');b.box(c-.75,c+.75,-.03,0,D,2.95,'by_dark','nb')
    if LV>0:
        for i in range(1,20):Q(b,c-w+.2,c+w-.2,D+i*.155-.006,D+i*.155+.006,-.004,'by_bj')
        for i in range(6):Q(b,c-.66+i*.23,c-.58+i*.23,D+.05,2.85,-.035,'by_acd')
        b.box(c-1.95,c-.95,-1.5,-.8,D+.72,D+.76,'by_seat','');b.box(c-1.5,c-1.4,-1.2,-1.1,D,D+.72,'by_acd','bt')
        for x in(-1.95,-1.25):b.box(c+x,c+x+.42,-2.05,-1.65,D+.42,D+.46,'by_seat','');b.box(c+x,c+x+.42,-2.09,-2.05,D+.42,D+.9,'by_seat','');b.box(c+x+.17,c+x+.25,-1.9,-1.8,D,D+.42,'by_acd','bt')
        Q(b,c+.95,c+1.35,D+.9,D+2.2,-.012,'by_red' if False else 'by_g2')
    b.box(c-w-.15,c+w+.15,-d-.2,0,3.7,4.28,'by_fas','n')
    if LV>0:
        for x in(-.95,1.0):Q(b,c+x-.006,c+x+.006,3.71,4.27,-d-.203,'by_acd')
        b.box(c-w-.02,c+w+.02,-d-.05,-.0,3.62,3.7,'by_acd','nt')
    text(b,'北园',c,-d-.2,3.77,.54,'by_gold',HE,.05,1.3)
    # frames: open lights so that the inside shows; the panes are thin two-sided strips only where the picture shows reflections
    fr=lambda x0,x1,y0,y1,z0,z1:b.box(x0,x1,y0,y1,z0,z1,F,'')
    for x in xs:a=min(max(c+x-.04,c-w),c+w-.08);fr(a,a+.08,-d-.0,-d+.08,D,2.9)
    for x in(-2.35,-.75,.75,2.35):a=min(max(c+x-.035,c-w),c+w-.07);fr(a,a+.07,-d,-d+.08,2.97,3.66)
    fr(c-w,c+w,-d-.01,-d+.09,2.9,2.97)
    for e in(-1,1):
        x0=c+e*w-(.08 if e>0 else 0)
        fr(x0,x0+.08,-d+.08,0,2.9,2.97);fr(x0,x0+.08,-1.25,-1.17,D,2.9);fr(x0,x0+.08,-d+.08,0,D,D+.06)
        y=c+e*(w-.045);b.face([(y,-d+.08,D+1.12),(y,0,D+1.12),(y,0,D+1.25),(y,-d+.08,D+1.25)],'by_purple');b.face([(y-.01,0,D+1.12),(y-.01,-d+.08,D+1.12),(y-.01,-d+.08,D+1.25),(y-.01,0,D+1.25)],'by_purple')
        # tinted upper lights
        b.face([(y,-d+.08,2.97),(y,0,2.97),(y,0,3.62),(y,-d+.08,3.62)][::e],'by_gp');b.face([(y-e*.01,-d+.08,2.97),(y-e*.01,0,2.97),(y-e*.01,0,3.62),(y-e*.01,-d+.08,3.62)][::-e],'by_g2')
    [Q(b,c+x0,c+x1,2.97,3.62,-d+.04,m) for x0,x1,m in((-w,-.75,'by_gp'),(-.75,.75,'by_gu'),(.75,w,'by_gu'))];b.face([(c+w,-d+.05,2.97),(c-w,-d+.05,2.97),(c-w,-d+.05,3.62),(c+w,-d+.05,3.62)],'by_g2')
    for i,(a,e) in enumerate(zip(xs,xs[1:])):
        a+=c+.04;e+=c-.04
        b.box(a,e,-d+.03,-d+.045,D+1.12,D+1.25,'by_purple','')
        if i in(1,2,3,4):
            f=.09
            for q in((a,a+f,D+.02,2.9),(e-f,e,D+.02,2.9),(a+f,e-f,D+.02,D+.26),(a+f,e-f,2.9-f,2.9)):b.box(q[0],q[1],-d-.02,-d+.06,q[2],q[3],F,'')
            if LV>0:
                h=e-.05 if i in(1,2) else a+.05;b.tube((h,-d-.1,D+.8),(h,-d-.1,D+1.85),.018,'by_alul',6)
                for zz in(.9,1.75):b.tube((h,-d-.1,D+zz),(h,-d-.01,D+zz),.012,'by_alul',5)
        else:fr(a,e,-d,-d+.06,D,D+.06)
    if LV>0:
        for x,z,w_,h_,m in((-.62,1.86,.4,.56,'by_purple'),(.2,1.86,.24,.34,'by_purple'),(-1.3,1.86,.22,.3,'by_paper'),(-.28,3.05,.56,.36,'by_poster')):
            y=-d+.028 if z<3 else -d+.034;b.box(c+x,c+x+w_,y,y+.004,z,z+h_,m,'');Q(b,c+x+w_*.2,c+x+w_*.8,z+h_*.2,z+h_*.7,y-.003,'by_paper') if h_>.25 and m!='by_paper' else 0
    # landing 1.05 deep, four risers on the left two thirds, the ramp before the right third; granite, tubular rails [places cut from the porch photo]
    x0,x1,la=c-w-.12,c+1.05,1.05;r0,r1=x1+.06,c+2.45;R0=-d-6.2;G='by_gr'
    b.box(x0,x1,-d-la,-d,0,D-.035,'by_grd','nbt');b.box(x0-.02,x1,-d-la-.03,-d,D-.035,D,G,'n')
    for i in range(3):
        e=la+.29*(3-i);z=.155*(i+1);b.box(x0,x1,-d-e,-d-la,0 if i==0 else z-.155,z-.035,'by_grd','nbt');b.box(x0-.02,x1,-d-e-.03,-d-la,z-.035,z,G,'n')
    b.box(x1,r1,-d,0,0,D,G,'nbw') if r1>c+w else None
    b.face([(x1,R0,.02),(r1,R0,.02),(r1,-d-.3,D),(x1,-d-.3,D)],G);b.face([(x1,-d-.3,D),(r1,-d-.3,D),(r1,-d,D),(x1,-d,D)],G)
    for x,s_ in((r1,1),(x1,-1)):
        f=[(x,R0,0),(x,-d,0),(x,-d,D),(x,-d-.3,D),(x,R0,.02)];b.face(f[::s_],G)
    b.face([(x1,R0,0),(r1,R0,0),(r1,R0,.02),(x1,R0,.02)],G)
    b0=-d-la-.87
    rail(b,[(x0+.06,b0-.05,.02),(x0+.06,-d-la,D),(x0+.06,-d-.02,D)]);rail(b,[(x1-.05,b0-.05,.02),(x1-.05,-d-la,D),(x1-.05,-d-.12,D)])
    rail(b,[(r0+.05,R0,.02),(r0+.05,-d-.3,D),(r0+.05,-d-.12,D)]);rail(b,[(r1-.06,R0,.02),(r1-.06,-d-.3,D),(r1-.06,-d-.02,D)])
