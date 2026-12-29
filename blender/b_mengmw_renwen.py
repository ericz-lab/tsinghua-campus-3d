"""蒙民伟人文楼, building 80717723. World coordinates (see W), z = metres above the square on the west side. Facts, camera solutions, what is inferred: research/b_renwen.md; photos ref/mengmw (CREDITS.txt).
In reality the ground climbs 2.4 m from the west square to the drive-through in the east. The ground of this model is flat, so the eastern floor is at ZT and a ramp, a lawn bank and the north stair make the difference."""
from b_mengmw import *
from b_mengmw import _l
SIZE.update(mm_stone=6,mm_timb=3.8);SIZE.setdefault('g_brick_red',4)
PLAIN.update(mm_stp=(_l('#a98c78'),.8,0),mm_dk=((.030,.032,.035),.45,.3),mm_gls=((.030,.044,.055),.03,.25),mm_glb=((.045,.070,.102),.05,.2),mm_gll=((.075,.10,.12),.05,.15),mm_cap=((.05,.05,.052),.6,.2),mm_gran=(_l('#a8a499'),.85,0),mm_grand=(_l('#8f8b83'),.9,0),mm_well=((.03,.03,.03),.9,0),mm_deck=(_l('#8a5a3e'),.8,0),mm_wht=(_l('#d9d9d4'),.6,0),mm_led=((.95,.90,.78),.4,0),mm_lamp=(_l('#54585a'),.6,.2),mm_lampw=(_l('#cfd2d0'),.6,0),mm_rroof=(_l('#a9a69c'),.95,0),mm_red=(_l('#7c3a26'),.7,0),mm_pav=(_l('#775b53'),.85,0))
ST,TI,PL='mm_stone','mm_timb','mm_stp'
H=20.7;Zb,Zs,ZN,ZT=8.15,8.94,8.87,1.5;ZL=9.72;ZC=19.95                         # roof edge; undersides west, south, north; eastern floor; ledge top; canopy soffit
NW,SW,SB,CE,SE,NE,NB=(314.3,-4.8),(318.9,-33.8),(345.76,-29.79),(380.86,-31.0),(412.47,-26.79),(412.45,3.56),(340.73,.2)
D=math.dist;T3=(.05,)
_o=lambda p,q,x,i:(p[0]+((q[0]-p[0])*x-(q[1]-p[1])*i)/D(p,q),p[1]+((q[1]-p[1])*x+(q[0]-p[0])*i)/D(p,q))
SLIT=[_o(SW,SB,9.,-.03),_o(SB,SE,0,-.03),_o(SB,SE,33.2,-.03),_o(SB,SE,33.2,-.58),_o(SB,SE,.02,-.58),_o(SW,SB,9.,-.34)]          # the canopy stands free of the wall: a slit lets the sun fall on the piers (renwen_south, renwen_cw3)
class W:
    """with W(s) as b: the builder takes world coordinates"""
    def __init__(w,s):w.s=s
    def __enter__(w):s=w.s;s.b.push(Matrix.Rotation(-math.radians(s.A),4,'Z')@Matrix.Translation((-s.cx,-s.cy,0)));return s.b
    def __exit__(w,*a):w.s.b.pop()
def fr(p,q):
    """points of a wall p->q: at(along, inward)"""
    L=D(p,q);u=((q[0]-p[0])/L,(q[1]-p[1])/L);n=(-u[1],u[0]);return lambda x,i=0.:(p[0]+u[0]*x+n[0]*i,p[1]+u[1]*x+n[1]*i)
def gz(b,x0,x1,z0,z1,y,X,Z,g='mm_gls',sp=(),t=.05,d=.07,m='mm_dk'):
    """glazing in the plane y: mullions at X, transoms at Z, sp: (z0,z1,material) of the spandrel panes"""
    zz=[z0]
    for a,c,k in sorted(sp):
        if LV<1:continue
        if a>zz[-1]+.01:Q(b,x0,x1,zz[-1],a,g,y)
        Q(b,x0,x1,a,c,k,y);zz.append(c)
    if z1>zz[-1]+.01:Q(b,x0,x1,zz[-1],z1,g,y)
    if LV<0:return
    X=[x0+t/2,*[x for x in X if x0+t<x<x1-t],x1-t/2];Z=[z0+t/2,*[z for z in Z if z0+t<z<z1-t],z1-t/2]
    if LV>1:
        for x in X:b.box(x-t/2,x+t/2,y-d,y,z0,z1,m,'nbt')
        for z in Z:b.box(x0,x1,y-d*.7,y,z-t/2,z+t/2,m,'nwe')
    else:
        for x in X:Q(b,x-t/2,x+t/2,z0,z1,m,y-.03)
        for z in Z[1:-1] if LV<1 else Z:Q(b,x0,x1,z-t/2,z+t/2,m,y-.035)
def rv(b,x0,x1,z0,z1,y0,y1,m,sk='',mt=None):
    """reveals of an opening"""
    if 'l' not in sk:b.face([(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],m)
    if 'r' not in sk:b.face([(x1,y1,z0),(x1,y0,z0),(x1,y0,z1),(x1,y1,z1)],m)
    if 't' not in sk:b.face([(x0,y0,z1),(x0,y1,z1),(x1,y1,z1),(x1,y0,z1)],mt or m)
    if 'b' not in sk:b.face([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],mt or m)
SPZ=(16.86,16.,14.34,13.43,12.64,10.94)                                            # transoms of the slots, read on renwen_west.jpg
SPB=((16.,16.86,'mm_glb'),(12.64,13.43,'mm_glb'),(9.6,10.94,'mm_glb'))
def slot(b,x0,x1,z0,z1,ribs=0,d=1.5,gx=.35,side='l'):
    """deep upright window slot: stone reveals, glass strip against the right reveal; ribs: three stone slabs step in along the other one"""
    if LV<0:Q(b,x0+.25,x1-.05,z0,z1,'mm_gls',-.05);return
    if side=='r':
        rv(b,x0,x1,z0,z1,0,d,ST,mt=PL);g0,g1=x0,x1-gx;Q(b,g1,x1,z0,z1,ST,d)
    elif ribs and LV>0:
        x=x0;y=0
        for i in range(4):
            y1=(.4,.8,1.2,d)[i];b.face([(x,y,z0),(x,y1,z0),(x,y1,z1),(x,y,z1)],ST)
            if i<3:Q(b,x,x+.18,z0,z1,ST,y1);x+=.18
            y=y1
        rv(b,x0,x1,z0,z1,0,d,ST,'l',PL);g0,g1=x,x1
    else:rv(b,x0,x1,z0,z1,0,d,ST,mt=PL);g0,g1=x0+gx,x1;Q(b,x0,g0,z0,z1,ST,d)
    gz(b,g0,g1,z0,z1,d-.02,(),SPZ,sp=SPB)
def tim(b,x0,x1,z0,z1,ops,y,zs,sp=()):
    """timber coloured panels with windows between them: ops (x0,x1), wider ones get a middle mullion"""
    x=x0
    for a,c in [*ops,(x1,x1)]:
        a_=max(min(a,x1),x0)
        if a_>x+.01:
            if LV>0:b.box(x,a_,y-.12,y,z0,z1,TI,'nbt')
            else:Q(b,x,a_,z0,z1,TI,y-.12)
        c=min(c,x1)
        if c>a_+.05:gz(b,a_,c,z0,z1,y,[(a_+c)/2] if c-a_>1.6 else (),zs,sp=sp)
        x=max(x,c)
def openw(b,x,z,w,y,h=1.55,a=.45):
    """top hung window pushed open"""
    if LV<1:return
    p=[(x,y,z),(x+w,y,z),(x+w,y-a*h*.8,z-h*.93),(x,y-a*h*.8,z-h*.93)][::-1];q=[(u,v-.03,w_-.02) for u,v,w_ in p];b.face(p[::-1],'mm_dk');b.face(q,'mm_gll')
    for i in range(4):b.tube(q[i],q[(i+1)%4],.025,'mm_dk',4)
def led(b,x,y,z,r=.055):
    if LV>1:b.face([(x+r*math.cos(-k*math.pi/3),y+r*math.sin(-k*math.pi/3),z) for k in range(6)],'mm_led')
    elif LV>0:b.face([(x-r,y+r,z),(x+r,y+r,z),(x+r,y-r,z),(x-r,y-r,z)],'mm_led')
def drum(b,x,y,r=1.33,h=2.41,z0=0):
    """revolving door with its dark drum head"""
    if LV<0:return
    n=20 if LV>1 else 12;b.lathe([(r,z0),(r,z0+h)],'mm_gll',n,x,y);b.lathe([(r+.07,z0+h),(r+.07,z0+h+.62),(0,z0+h+.62)],'mm_dk',n,x,y)
    for i in range(6):q=math.pi*(1+i/5);b.tube((x+(r+.01)*math.cos(q),y+(r+.01)*math.sin(q),z0),(x+(r+.01)*math.cos(q),y+(r+.01)*math.sin(q),z0+h),.045,'mm_dk',5 if LV>1 else 3)
WS=[(-20.06,-17.81),(-16.58,-15.46),(-13.19,-11.12),(-8.98,-7.91),(-6.89,-4.9),(-2.91,-1.82),(-.01,1.08),(2.16,4.3),(6.57,7.59),(9.87,11.98),(14.31,15.35),(16.5,18.62),(20.84,22.12),(23.25,25.42),(27.85,28.97),(30.12,32.29)]      # ground floor windows of the south side, along SB->SE, measured on renwen_south.jpg
SS=[-11.55,-8.4,-5.28,-2.33,.8,4.1,7.15,10.3,12.75,15.2,17.7,19.95,22.25,24.5,26.75,28.85,30.85]                              # left edges of the 17 slots over the ledge: the rhythm tightens to the east, seen from two cameras
SN=[1.66,5.1,8.4,11.5,14.5,17.2,19.8,22.2,24.5,26.8,29.1,31.2,33.2,35.1]                                                       # north side beyond the bend, 14 slots, the same tightening rhythm
ZW=(7.74,6.94,6.14,4.39,3.58,2.72);SPW=((6.14,6.94,'mm_glb'),(2.72,3.58,'mm_glb'))
def wid(L,i,w):return min(w,.66*((L[i+1]-L[i]) if i+1<len(L) else L[i]-L[i-1]))
STRP=[(43.18,44.05),(45.3,46.17),(47.25,48.12),(49.2,50.07),(51.15,52.02),(53.1,53.97),(55.05,55.92),(57.35,58.26)]            # glass strips over the drive-through
def porch(b,x0,x1,j0,j1,z0,zt,strips,low=8.4,lv_=True):
    """framed recess of the east block: splayed stone jambs, three storeys of glass strips between timber panels; open below `low` when low>z0"""
    if LV<0:
        Q(b,x0,x1,low,zt,TI,-.03)
        for a,c in strips:Q(b,a,c,low,zt,'mm_gls',-.06)
        return
    zi=zt-.26;b.face([(x0,0,z0),(j0,1.,z0),(j0,1.,zi),(x0,0,zt)],ST);b.face([(j1,1.,z0),(x1,0,z0),(x1,0,zt),(j1,1.,zi)],ST);b.face([(x0,0,zt),(j0,1.,zi),(j1,1.,zi),(x1,0,zt)],TI);b.face([(j0,1.,zi),(j0,1.14,zi),(j1,1.14,zi),(j1,1.,zi)],TI)
    zs=[];sp=[];h=(zi-low-.75)/3
    for i in range(3):z=low+.75+i*h;zs+=[z,z+.22*h,z+.80*h];sp+=[(z,z+.22*h,'mm_glb'),(z+.80*h,z+h,'mm_glb')]
    sp.append((low,low+.75,'mm_glb'));tim(b,j0,j1,low,zi,strips,1.12,zs,sp)

def flat(b,P,z,m,up=True):
    q=[(x,y,z) for x,y in P];b.fill(q if up else q[::-1],m)
def renwen(s):
    fW,fN1,fN2,fS1,fS2,fE,fC=fr(NW,SW),fr(NB,NW),fr(NE,NB),fr(SW,SB),fr(SB,SE),fr(SE,NE),fr(SW,CE);LW,L1,L2,LS1,LS2,LE,LC=D(NW,SW),D(NB,NW),D(NE,NB),D(SW,SB),D(SB,SE),D(SE,NE),D(SW,CE);rg=random.Random(7)
    with W(s) as b:
        # ================= west front: stone box, seven ribbed slots, gold name
        with edge(b,NW,SW):
            X=[2.02+3.38*i for i in range(7)];zo,z1=9.68,19.5;o=[(x,x+1.88,zo,z1,None) for x in X] if LV>=0 else []
            wl(b,0,28.58,Zb,H,ST,o);Q(b,28.58,LW,Zs,H,ST)
            for x in X:slot(b,x,x+1.88,zo,z1,ribs=1)
            if LV>0:
                for i,c in enumerate('蒙民伟人文楼'):text(b,c,26.75,-.05,18.02-i*1.0,.82,'gold',XK,.09)
        # splayed stone wall under the south end, free pier at the north-west corner
        q=[fW(24.3,1.2),fW(28.58,0),fW(28.58,2.6),fW(24.3,2.3)];b.prism(q,0,ZN,ST,False,False);b.face([(*fW(28.58,0),ZN),(*fW(28.58,2.6),ZN),(*fW(28.58,2.6),Zs),(*fW(28.58,0),Zs)],ST)
        b.face([(*fW(24.3,1.2),Zb),(*fW(24.3,0),Zb),(*fW(28.58,0),Zb)],TI)
        # soffit: from the west edge up to the height of the north and south undersides
        rn=lambda r,x:fW(x,r);hall=5.2
        a_=lambda r:Zb+(ZN-Zb)*max(0,min(1,(r-1.65)/4.2))
        for r0,r1 in((0,1.65),(1.65,5.85)):b.face([(*fW(0,r0),a_(r0)),(*fN1(L1-r1,0),a_(r1)),(*fW(28.58,r1),a_(r1)),(*fW(28.58,r0),a_(r0))] if r0 else [(*NW,Zb),(*fN1(L1-r1),Zb),(*fW(28.58,r1),Zb),(*fW(28.58,0),Zb)],TI)
        for r0,r1 in((2.6,5.2),):b.face([(*fW(28.58,r0),a_(r0)),(*fW(28.58,r1),a_(r1)),(*fW(28.58,r1),Zs),(*fW(28.58,r0),Zs)],TI)
        if LV>0:
            for i in range(9):
                for r in(1.2,3.2):b.push(Matrix());led(b,*fW(1.5+i*2.7,r),a_(r)-.02);b.pop()
        # ================= entrance hall
        p,q=fW(7.7,hall),fW(28.3,hall);zt=8.35;TR=(7.15,6.58,5.55,3.97,3.26,2.41)
        with edge(b,p,q):
            Lh=D(p,q);e=lambda *v:[(x-7.7,y-7.7) for x,y in v];wd=e((7.7,8.3),(9.4,10.45),(11.5,17.5),(18.5,19.6),(20.65,22.3),(23.4,25.2))
            tim(b,0,Lh,0,zt,wd,0,TR,((5.55,6.58,'mm_glb'),(2.41,3.26,'mm_dk')));Q(b,0,Lh,zt,a_(hall),TI,-.1)
            if LV>0:gz(b,3.8,9.8,0,zt,-.02,[3.8+i for i in range(1,6)],TR,sp=((2.41,3.26,'mm_dk'),))
            drum(b,6.75,-.35);openw(b,13.0,5.5,.8,-.02);openw(b,15.75,5.5,.85,-.02)
        P=[(7.7,5.2),(6.85,5.2),(6.85,6.3),(6.,6.3),(6.,7.5),(5.15,7.5),(5.15,8.7),(4.35,8.7)];nq=fN1(L1-8.9,4.1)       # saw-tooth glass corner
        P=[fW(*v) for v in P][::-1];P=[nq,*P[1:]] if LV>=0 else [nq,P[-1]]
        for u,v in zip(P,P[1:]):
            with edge(b,u,v):gz(b,0,D(u,v),0,8.86,0,(),TR,t=.07)
        b.fill([(*q,ZN) for q in(fN1(L1-5.85,4.1),nq,fW(7.9,9.),fW(7.9,5.85))],TI)
        w=[fN1(L1-5.85,0),fN1(L1-5.85,4.1),fW(7.9,5.85)]                                       # wedge between the west and the north soffit (the corner is not square)
        if (w[1][0]-w[0][0])*(w[2][1]-w[0][1])-(w[1][1]-w[0][1])*(w[2][0]-w[0][0])>0:w=w[::-1]
        b.face([(*q,ZN) for q in w],TI)
        # ================= north side
        zo,z1=10.1,19.45
        with edge(b,NB,NW):
            R=[12.7,16.6,20.58,24.57];o=[(L1-d-1.92,L1-d,zo,z1,None) for d in R] if LV>=0 else [];xa,xb=L1-5.83,L1-1.65
            wl(b,0,xa,ZN,H,ST,o);Q(b,xa,xb,z1,H,ST);Q(b,xb,L1,Zb,H,ST)
            for d in R:slot(b,L1-d-1.92,L1-d,zo,z1,d=.75,gx=.15)
            if LV>=0:
                b.face([(xa,.7,ZN),(xb,0,Zb),(xb,0,z1),(xa,.7,z1)],ST);b.face([(xa,0,ZN),(xa,.7,ZN),(xa,.7,z1),(xa,0,z1)],ST);b.face([(xa,0,z1),(xa,.7,z1),(xb,0,z1)],PL);b.face([(xa,0,ZN+.01),(xb,0,Zb+.01),(xa,.7,ZN+.01)],PL)
            else:b.face([(xa,0,ZN),(xb,0,Zb),(xb,0,z1),(xa,0,z1)],ST)
        m0,m1=L2-65.1,L2-47.6;xw=L2-43.                                                        # mouth of the drive-through; stone west of it down to the ground
        with edge(b,NE,NB):
            o=[];S_=[(L2-d-wid(SN,i,1.92),L2-d,zo,z1) for i,d in enumerate(SN)];S_.append((L2-40.93,L2-39.07,zo,z1));f0,f1=L2-63.1,L2-45.87
            o=[(*q,None) for q in S_]+[(f0,f1,9.85,19.35,None)] if LV>=0 else []
            wl(b,xw,L2,ZN,H,ST,[q for q in o if q[0]>=xw]);wl(b,0,xw,0,H,ST,[*[q for q in o if q[0]<xw],(m0,m1,ZT if LV>=0 else 0,8.4,None)])
            for q in S_:slot(b,*q,d=.75,gx=.12)
            k=(f1-f0-2)/(STRP[-1][1]-STRP[0][0]);st=[(f0+1+(a-43.18)*k,f0+1+(a-43.18)*k+.87) for a,_ in STRP]
            if LV<0:Q(b,f0,f1,9.85,19.35,TI,-.03);[Q(b,a,c,9.85,19.35,'mm_gls',-.06) for a,c in st]
            else:
                porch(b,f0,f1,f0+1,f1-1,9.85,19.35,st,low=9.85);b.face([(f0,0,9.85),(f1,0,9.85),(f1-1,1.,9.85),(f0+1,1.,9.85)],PL);b.face([(f0+1,1.,9.85),(f1-1,1.,9.85),(f1-1,1.14,9.85),(f0+1,1.14,9.85)],PL);rv(b,m0,m1,ZT,8.4,0,.6,ST,mt=PL,sk='b')
        # gallery behind the piers
        nw,nb=fN1(L1-8.9,4.1),None
        d1=((NB[0]-NW[0])/L1,(NB[1]-NW[1])/L1);d2=((NE[0]-NB[0])/L2,(NE[1]-NB[1])/L2);k=math.tan(math.atan2(d1[1]*d2[0]-d1[0]*d2[1],d1[0]*d2[0]+d1[1]*d2[1])/2)*4.1     # mitre of the inner wall at the bend
        nb=fN1(k,4.1);ne=fN2(xw,4.1)
        z0N=0 if LV<1 else 0
        for u,v,ph in((nb,nw,0),(ne,nb,3)):
            with edge(b,u,v):
                L=D(u,v);o=[];x=.9
                i=ph
                while x<L-1.2:w=(2.1,1.05)[i%2];o.append((x,min(L-.4,x+w)));x+=w+(1.25,2.0,1.4)[i%3];i+=1
                tim(b,0,L,z0N,ZN,o,0,ZW,SPW)
        with edge(b,fN2(xw,0),ne):Q(b,0,4.1,0,ZN,ST)
        b.fill([(*q,ZN) for q in(NB,fN2(xw,0),ne,nb,nw,fN1(L1-5.85,4.1),fN1(L1-5.85))],TI)
        if LV>0:
            for i in range(20):b.push(Matrix());led(b,*(fN1(1+i*2.6,.6) if i<8 else fN2(xw+1+(i-8)*2.4,.6)),ZN-.02);b.pop()
        PI=[(fN1,L1-7.33,L1-6.48,0),(fN1,L1-14.27,L1-13.18,0),(fN1,L1-16.88,L1-15.75,0),(fN1,L1-21.65,L1-20.4,0)]+[(fN2,L2-d-1.15,L2-d,0) for d in(.4,4.75,8.55,12.2,19.,26.2,33.2,39.6)]
        for f,x0,x1,_ in PI:b.prism([f(x0,1.2),f(x0,2.5),f(x1,2.5),f(x1,1.2)][::-1],0,ZN,ST,False,False)
        # ================= south side: blank stone, 17 slots over a ledge, canopy that widens from the corner
        e34=34.3
        with edge(b,SW,SB):
            o=[(x+LS1,x+LS1+wid(SS,i,1.87),ZL,19.25) for i,x in enumerate(SS) if x<0];wl(b,0,LS1,ZL if LV>=0 else Zs,ZC,ST,[(*q,None) for q in o] if LV>=0 else [])
            for q in o:slot(b,*q,side='r',d=1.05)
        with edge(b,SB,SE):
            o=[(x,x+wid(SS,i,1.87),ZL,19.25) for i,x in enumerate(SS) if x>0];wl(b,0,e34+.8,ZL if LV>=0 else Zs,ZC,ST,[(*q,None) for q in o] if LV>=0 else [])
            for q in o:slot(b,*q,side='r',d=1.05)
        ws=lambda x:fS2(x,0);C1=CE;C0=fC(LC-.82,0);I0,I1=ws(e34),ws(e34+.8)
        if LV>=0:b.prism([SW,CE,I1,SB],Zs,ZL,ST,False,False);flat(b,[SW,CE,I1,SB],ZL,PL);
        b.fill([(*q,Zs) for q in(SW,SB,I1,CE)],TI)
        if LV>=0:
            with edge(b,SW,CE):Q(b,0,LC,ZC,H,ST)
            with edge(b,CE,I1):Q(b,0,D(CE,I1),Zs,H,ST)
            b.fill([(*q,ZC) for q in(SW,SB,I0,C0)],TI,[[(*q,ZC) for q in SLIT]]);b.face([(*C0,ZL),(*I0,ZL),(*I0,ZC),(*C0,ZC)][::-1],TI);b.face([(*fC(LC-.82),ZL),(*CE,ZL),(*CE,ZC),(*fC(LC-.82),ZC)],ST)
            pr=[(*fC(x,.09),ZL) for x in(8.98,LC-.9)];rail(b,pr,.95,'mm_dk',1.6,.03,0,6 if LV>1 else 3)
            if LV>0:
                for f,x in((fS1,LS1-4.2),*[(fS2,2.7+i*6.9) for i in range(5)]):b.push(Matrix());b.tube((*f(x,.02),19.87),(*f(x,-.8),19.87),.075,'mm_dk',5);b.pop()
        else:
            with edge(b,SW,CE):Q(b,0,LC,ZC,H,ST);Q(b,0,LC,Zs,ZL,ST)
            with edge(b,CE,I1):Q(b,0,D(CE,I1),Zs,H,ST)
            b.fill([(*q,ZC) for q in(SW,SB,I0,C0)],TI);b.face([(*C0,ZL),(*I0,ZL),(*I0,ZC),(*C0,ZC)][::-1],TI);b.fill([(*q,ZL) for q in(SW,CE,I1,SB)],PL)
        # ground floor under the ledge
        g0=fS1(5.2,.8);kk=math.atan2((SE[1]-SB[1])*(SB[0]-SW[0])-(SE[0]-SB[0])*(SB[1]-SW[1]),(SE[0]-SB[0])*(SB[0]-SW[0])+(SE[1]-SB[1])*(SB[1]-SW[1]));gb=fS1(LS1+.8*math.tan(-kk/2)*-1,.8);xl=37.7
        with edge(b,g0,gb):
            L=D(g0,gb);sh=L+(0);o=[(a+L,c+L) for a,c in WS if a<-1];o=[q for q in o if q[1]>.2]+[(L-.01,L)];tim(b,0,L,0,Zs,o[:-1],0,ZW,SPW);b.box(-.17,.02,-.12,.15,0,Zs,TI,'bt')
        g1=fS2(xl,.8)
        with edge(b,gb,g1):
            L=D(gb,g1);o=[(max(0,a),c) for a,c in WS if a>-1]+[(36.2,L)];tim(b,0,L,0,Zs,o,0,ZW,SPW)
        if LV>0:
            with edge(b,gb,g1):
                for i,(a,c) in enumerate(WS):
                    if a>-1 and i in(7,9,11,14):openw(b,a+.05,5.95,(c-a)/2 if c-a>1.6 else c-a-.1,-.02)
            with edge(b,g0,gb):
                L=D(g0,gb)
                for i in(1,2,4):a,c=WS[i];openw(b,a+L+.05,6.1,(c-a)/2-.05 if c-a>1.6 else c-a-.1,-.02);(c-a>1.6) and openw(b,(a+c)/2+L+.02,6.1,(c-a)/2-.05,-.02)
        with edge(b,fW(28.3,hall),g0):Q(b,0,D(fW(28.3,hall),g0),0,ZN,TI,-.12)
        b.fill([(*q,Zs) for q in(SW,g0,gb,fS2(xl,.8),fS2(xl,0),SB)],TI)
        b.fill([(*q,Zs) for q in(SW,fW(28.58,0),fW(28.58,5.2),g0)],TI)
        # stone slab and glass link beside the east block
        with edge(b,SB,SE):
            Q(b,35.1,36.2,Zs,H,ST,.6);b.face([(35.1,0,Zs),(35.1,.6,Zs),(35.1,.6,H),(35.1,0,H)],ST)
            zs=[Zs+1.0+i*q for i in range(3) for q in(3.75,)];gz(b,36.2,xl,Zs,H-.25,.8,(),[Zs+i*1.24 for i in range(1,10)],sp=[(Zs+1.24*k_,Zs+1.24*(k_+1),'mm_glb') for k_ in(1,4,7)]);Q(b,36.2,xl,H-.25,H,'mm_dk',.8);b.face([(36.2,.6,Zs),(36.2,.8,Zs),(36.2,.8,H),(36.2,.6,H)],ST);b.face([(36.2,.6,H-.7),(36.2,.8,H-.7),(xl,.8,H-.7),(xl,.6,H-.7)],ST)
            b.face([(xl,.8,0),(xl,0,0),(xl,0,H),(xl,.8,H)],ST)
            # ================= east block
            o=[(42.2,59.03,ZT if LV>=0 else 0,19.9,None)];wl(b,xl,LS2,0,H,ST,o);porch(b,42.2,59.03,43.18,58.26,ZT,19.9,STRP)
            if LV>0:
                b.box(LS2-1.3,LS2-.75,-.5,-.38,.02,4.2,'mm_lamp','b')
        # drive-through
        A0,A1=fS2(43.18,1.),fS2(58.26,1.);B1,B0=fN2(m0,.6),fN2(m1,.6);zl=8.4
        if LV>=0:
            b.fill([(*q,zl) for q in(A0,B0,B1,A1)],TI)
            with edge(b,A0,B0):
                L=D(B0,A0);o=[(2.6,3.6),(4.6,5.4),(6.4,7.3),(8.3,15.),(16.,16.9),(17.9,18.7),(19.7,20.8)];tim(b,0,L,ZT,zl,o,0,(ZT+2.5,ZT+3.1,ZT+4.6,ZT+5.7),((ZT+2.5,ZT+3.1,'mm_dk'),))
                if LV>0:gz(b,8.3,15.,ZT,zl,-.02,[9.4+i*1.12 for i in range(5)],(ZT+2.5,ZT+3.1,ZT+4.6,ZT+5.7),sp=((ZT+2.5,ZT+3.1,'mm_dk'),))
                drum(b,12.2,-.3,1.2,2.4,ZT)
            with edge(b,B1,A1):
                L=D(A1,B1);tim(b,0,L,ZT,zl,[(3.,14.5),(15.1,19.5),(19.9,L-.05)],0,(ZT+2.6,ZT+4.4),());
                if LV>0:gz(b,3.,14.5,ZT,zl,-.02,[3+1.15*i for i in range(1,10)],(ZT+2.6,ZT+4.4));b.box(5.2,8.2,-1.9,0,ZT,ZT+2.75,'mm_gll','bn');b.box(5.1,8.3,-2.0,0,ZT+2.75,ZT+3.05,'mm_dk','n');[b.box(x-.04,x+.04,-1.96,-1.88,ZT,ZT+2.75,'mm_dk','bt') for x in(5.2,6.2,7.2,8.2)]
            for r in range(6):
                for i in range(15):
                    if LV>0:t=(i+.4)/15;u=(r+.5)/6;P0=(A0[0]+(A1[0]-A0[0])*u,A0[1]+(A1[1]-A0[1])*u);P1=(B0[0]+(B1[0]-B0[0])*u,B0[1]+(B1[1]-B0[1])*u);b.push(Matrix());led(b,P0[0]+(P1[0]-P0[0])*t,P0[1]+(P1[1]-P0[1])*t,zl-.02,.105);b.pop()
        # east end: nine full-height strips
        with edge(b,SE,NE):
            zb=.12;o=[(3.42+i*2.29,5.18+i*2.29,zb,19.5) for i in range(9)];wl(b,0,LE,0,H,ST,[(*q,None) for q in o] if LV>=0 else [])
            for x0,x1,z0,z1 in o:
                xg=x0+.58
                if LV<0:Q(b,xg,x1,z0,z1,'mm_gls',-.05);continue
                b.face([(x0,0,z0),(xg,.6,z0),(xg,.6,z1),(x0,0,z1)],ST);b.face([(x1,.6,z0),(x1,0,z0),(x1,0,z1),(x1,.6,z1)],ST);b.face([(x0,0,z1),(xg,.6,z1),(x1,.6,z1),(x1,0,z1)],PL);b.face([(x0,0,z0),(x1,0,z0),(x1,.6,z0),(xg,.6,z0)],PL)
                zs=[1.6+k_*3.62+d_ for k_ in range(5) for d_ in(0,1.05,2.75)];gz(b,xg,x1,z0,z1,.58,(),zs,sp=[(1.6+k_*3.62,2.65+k_*3.62,'mm_glb') for k_ in range(5)])
            for k_,z in((1,8.8),(2,12.5),(3,12.4),(7,8.4),(8,19.35),(9,19.35)):openw(b,4.04+(k_-1)*2.29,z,1.1,.52,1.5,.4)          # windows seen open
            if LV>0:
                b.box(1.95,2.62,-.02,0,.9,6.9,ST,'n')                                                        # one tall louvre in the tone of the stone
                for i in range(30 if LV>1 else 12):h=5.8/(30 if LV>1 else 12);Q(b,2.,2.57,1.+i*h,1.+i*h+h*.42,'mm_pav',-.03)
        roof(b,fr);site(b,fN1,fN2,fS1,fS2,fC,fW,fE,L1,L2,LS1,LS2,LC,LE,xw,m0,m1)
def roof(b,fr):
    q=[SW,CE,fr(SB,SE)(35.1),fr(SB,SE)(35.1,.6),fr(SB,SE)(37.7,.6),fr(SB,SE)(37.7),SE,NE,NB,NW];zr=H-.68 if LV>=0 else H
    ct=[(388.2,-16.5),(402.2,-15.9),(401.8,-7.3),(387.8,-7.9)];sk=[(357.6,-19.0),(365.,-18.7),(364.6,-9.1),(357.2,-9.4)];b.fill([(*p,zr) for p in q],'mm_rroof',[[(*p,zr) for p in ct],[(*p,zr) for p in sk],*([[(*p,zr) for p in SLIT]] if LV>=0 else [])])
    if LV>=0:b.sweep(SLIT,[(0,ZC),(0,H-.03),(-.02,H-.03),(-.02,zr)],ST,True)                                # sides of the slit, as deep as the canopy is thick
    if LV>=0:b.sweep(q,[(0,H),(.05,H),(.05,H+.07),(-.34,H+.07),(-.34,zr)],'mm_cap',True)
    zf=zr-3.75;flat(b,ct,zf,'mm_deck')
    for p,r in zip(ct,ct[1:]+ct[:1]):
        with edge(b,r,p):
            L=D(p,r);Q(b,0,L,zf+2.25,zr+.35,TI,0);n=round(L/1.28)
            gz(b,0,L,zf,zf+2.25,.02,[L*i/n for i in range(1,n)],(),t=.07)
    if LV>=0:b.sweep(ct[::-1],[(0,zr+.35),(-.12,zr+.35),(-.12,zr)],TI,True)                                               # parapet of the court
    b.prism(sk,zr,zr+.55,'mm_wht',False,False);c=[(sk[0][0]+3.6,sk[0][1]+1.2,zr+1.35),(sk[2][0]-3.8,sk[2][1]-1.2,zr+1.35)];p=[(*v,zr+.55) for v in sk]
    for f in([p[0],p[1],c[0]],[p[1],p[2],c[1],c[0]],[p[2],p[3],c[1]],[p[3],p[0],c[0],c[1]]):b.face(f,'mm_glb')
    if LV<0:return
    if LV>0:
        for i in range(1,8):
            y=i/8;u=[sk[0][j]+(sk[3][j]-sk[0][j])*y for j in(0,1)];v=[sk[1][j]+(sk[2][j]-sk[1][j])*y for j in(0,1)];cc=[c[0][j]+(c[1][j]-c[0][j])*min(1,max(0,(y*9.7-1.2)/7.3)) for j in(0,1,2)];b.tube((*u,zr+.58),tuple(cc),.035,'mm_wht',4);b.tube((*v,zr+.58),tuple(cc),.035,'mm_wht',4)
    def unit(x,y,w,d,h,m='mm_wht',fan=0):
        with b.at(x,y,zr,2):
            b.box(-w/2,w/2,-d/2,d/2,.25,h,m,'b')
            for u in(-w/2+.15,w/2-.35):b.box(u,u+.2,-d/2+.1,d/2-.1,0,.25,'mm_dk','bt')
            if LV>0:
                n=max(1,int(d/.55))
                for i in range(int((h-.7)/.28)):
                    for yy in(-d/2-.01,d/2+.01):pass
                    Q(b,-w/2+.15,w/2-.15,.55+i*.28,.68+i*.28,'mm_grand',-d/2-.012)
                for i in range(fan):b.lathe([(.55,h),(.55,h+.25),(.45,h+.25),(.45,h+.05),(0,h+.05)],'mm_dk',12,(-w/2+w*(i+.5)/fan) if w>d else 0,0 if w>d else -d/2+d*(i+.5)/fan)
    # units read from the satellite picture
    for i in range(5):unit(352.9,-19.-(-1)*(i*2.1),3.6,1.5,1.7,'mm_wht',2)
    unit(377.2,-4.6,4.4,6.2,3.2,'mm_wht',3);unit(370.6,-2.2,3.2,3.4,2.2,'mm_wht',1);unit(383.4,-15.8,6.,1.6,1.5,'mm_wht',3);unit(326.,-16.6,3.,3.,1.6,'mm_wht',1);unit(336.2,-17.4,3.4,3.6,1.8,'mm_wht',1);unit(329.5,-13.4,1.6,1.8,1.4);unit(343.2,-9.2,3.6,1.6,1.5,'mm_wht',2);unit(406.6,-14.,2.8,4.,1.9,'mm_wht',1);unit(403.4,-2.4,4.4,3.,2.2,'mm_wht',2);unit(384.,-7.6,2.6,3.6,3.,'mm_wht',1);unit(385.4,-11.6,2.2,2.6,3.,'mm_wht',1)
    for p,r in(((321.5,-10.6),(334.4,-8.)),((334.4,-8.),(345.,-6.4)),((345.6,-3.),(345.6,-20.)),((371.4,-6.),(371.4,-20.4)),((388.,-4.2),(388.,-1.)),((394.6,-3.6),(394.6,1.8)),((352.,-22.4),(384.,-20.8))):
        b.tube((*p,zr+.3),(*r,zr+.3),.13,'steel',6 if LV>1 else 4)
    b.box(366.2,369.,-15.6,-11.8,zr,zr+2.5,'mm_red','b');b.box(371.2,373.8,-.6,1.2,zr,zr+2.3,'mm_wht','b')
def post(b,x,y,z,h=3.35):
    """square lamp post, bamboo pattern cut into the upper three quarters"""
    b.box(x-.16,x+.16,y-.16,y+.16,z,z+h,'mm_lamp','b')
    if LV<1:return
    rg=random.Random(int(x*7+y));
    for k in range(4):
        with b.at(x,y,z,90*k):
            for i in range(9 if LV>1 else 4):
                u=rg.uniform(-.11,.09);w=rg.uniform(.35,.8);v=rg.uniform(1.,h-.95);Q(b,u,u+.02,v,v+w,'mm_lampw',-.163);Q(b,max(-.15,u-.05),min(.15,u+.07),v+w*.5,v+w*.5+.02,'mm_lampw',-.164)
def site(b,fN1,fN2,fS1,fS2,fC,fW,fE,L1,L2,LS1,LS2,LC,LE,xw,m0,m1):
    """what stands on the ground: north stair and terrace, lawn strips, light well, shelter over the basement stair, ramp of the drive-through, lamp posts"""
    n=10;r=ZT/n;t=.42;d0=9.2;oN=-6.2;d1=d0+n*t                                                            # stair climbs east along the north front
    G,GD='mm_gran','mm_grand'
    if LV>=0:
        for i in range(n):
            a=[fN1(L1-d0-i*t,4.1),fN1(L1-d0-i*t,oN)];c=[fN1(L1-d0-(i+1)*t,4.1),fN1(L1-d0-(i+1)*t,oN)];z=r*(i+1)
            b.face([(*a[1],z-r),(*a[0],z-r),(*a[0],z),(*a[1],z)],GD if LV>1 else G)
            if i<n-1:b.face([(*a[1],z),(*a[0],z),(*c[0],z),(*c[1],z)],G)
    else:b.face([(*fN1(L1-d0,oN),0),(*fN1(L1-d0,4.1),0),(*fN1(L1-d1,4.1),ZT),(*fN1(L1-d1,oN),ZT)],G)
    dk=[fN1(L1-d1+t,4.1),fN1(0,4.1),fN2(m1,4.1),fN2(m1,.6),fS2(43.18,1.),fS2(42.2,0),fS2(59.03,0),fS2(58.26,1.),fN2(m0,.6),fN2(m0,0),fN2(0,0),fN2(0,oN),fN2(L2,oN),fN1(L1-d1+t,oN)];b.fill([(*p,ZT) for p in dk],G)
    b.fill([(*q,.012) for q in(NW,fW(28.58,0),fW(28.58,5.2),fW(0,5.2))],'mm_pav')                   # the pavers of the square run on under the upper storeys
    # terrace edge: retaining wall, stepped lawns with pale kerbs
    ed=[fN2(0,oN),fN2(L2,oN),fN1(L1-d0,oN)]
    for p,q in zip(ed,ed[1:]):
        with edge(b,p,q):
            L=D(p,q)
            if LV<0:Q(b,0,L,0,ZT,G);continue
            b.box(0,L,-.32,0,0,ZT+.42,G,'b');xs,Le,dz=(3,L+.46,.004) if p==ed[0] else (-.02,L-.02,0)
            for k,(o0,o1,z) in enumerate(((-.32,-1.7,1.0-dz),(-1.7,-3.1,.5-dz))):b.box(xs,Le,o1,o1+.3,0,z+.16,G,'b');b.box(xs,Le,o1+.3,o0,0,z,G,'bnts');b.face([(xs,o1+.3,z),(Le,o1+.3,z),(Le,o0,z),(xs,o0,z)],'grass')
    with edge(b,fN2(0,0),fN2(0,oN)) as _:Q(b,0,-oN,0,ZT,G)
    if LV>=0:rail(b,[(*fN2(.12,-.1),ZT),(*fN2(.12,oN+.2),ZT)],1.05,'mm_dk',1.5,.024)
    # south: light well with railing, lawn with lamp posts, brick path that sinks to the square in the west, lawn islands with pale kerbs along the road (renwen_south, renwen_se)
    zl=1.4;S1=fC;x0,x1=6.4,LC+5.6;ya,y1,y2,yc=.9,-3.3,-4.6,-6.0;zp=lambda x:max(0,min(.9,(x-2.6)*.9/11.4));xs=[x0,14.,x1]         # metres inside the canopy edge line; height of the path
    with b.at(*SW,0,math.degrees(math.atan2(CE[1]-SW[1],CE[0]-SW[0]))):
        def slab(p,m,t,mk=None):
            """tilted slab standing t above the ground quad p"""
            q=[(x,y,z+t) for x,y,z in p];b.face(q,m)
            if LV>0:
                for k in range(4):b.face([(*p[k][:2],p[k][2]-.08),(*p[(k+1)%4][:2],p[(k+1)%4][2]-.08),q[(k+1)%4],q[k]],mk or m)
        for a,c in zip(xs,xs[1:]):
            b.face([(a,y1,zp(a)),(c,y1,zp(c)),(c,ya,zl)],'grass');b.face([(a,y1,zp(a)),(c,ya,zl),(a,ya,zl)],'grass')
        for a,c in((2.6,14.),(14.,x1)):b.face([(a,y2,zp(a)+.02),(c,y2,zp(c)+.02),(c,y1,zp(c)+.02),(a,y1,zp(a)+.02)],'g_brick_red')
        b.face([(x1,yc,0),(x1,ya,0),(x1,ya,zl),(x1,y1,zp(x1)),(x1,y2,zp(x1)),(x1,yc,.03)],G);Q_=[(2.6,y2,0),(14.,y2,0),(14.,y2,zp(14.)+.02),(2.6,y2,.02)];b.face(Q_,G);b.face([(x0,y1,0),(2.6,y1,0),(2.6,y1,.02),(x0,y1,zp(x0)+.02)],G)
        b.face([(x1,ya,0),(x0,ya,0),(x0,ya,zl),(x1,ya,zl)],G);b.face([(x0,ya,0),(x0,y1,0),(x0,y1,zp(x0)),(x0,ya,zl)],ST)
        # islands between openings in the kerb; the brick runs through the openings
        X=[8.4,14.9,28.,41.,54.,x1] if LV>=0 else [8.4,x1];b.face([(8.4,yc,0),(8.4,y2,0),(8.4,y2,zp(8.4)),(8.4,yc,.03)][::-1],G)
        for a,c in zip([8.4,14.,*X[1:-1]],[14.,*X[1:]]):b.face([(a,yc,.03),(c,yc,.03),(c,y2,zp(c)+.02),(a,y2,zp(a)+.02)],'g_brick_red' if LV>=0 else 'grass')
        for k,(a,c) in enumerate(zip(X,X[1:])):
            if LV<0:break
            a+=.0 if k==0 else .9;c-=.9 if c<x1 else 0;h=lambda x,y:.03+(zp(x)-.01)*(y-yc)/(y2-yc);w=.17;ps=[]
            n=5 if LV>1 else 3 if LV>0 else 1;R=.62                                                                 # rounded corners
            for cx,cy,q0 in((c-R,y2-R,0),(a+R,y2-R,90),(a+R,yc+R,180),(c-R,yc+R,270)):ps+=[(cx+R*math.cos(math.radians(q0+90*t/n)),cy+R*math.sin(math.radians(q0+90*t/n))) for t in range(n+1)]
            gx,gy=(a+c)/2,(y2+yc)/2;pi=[(gx+(x-gx)*(1-2*w/(c-a)),gy+(y-gy)*(1-2*w/(y2-yc))) for x,y in ps];up=lambda q,t:(*q,h(min(q[0],99),q[1])+t+(.09 if k==0 else 0))
            b.fill([up(q,.10) for q in pi],'grass')
            for q,r_ in zip(range(len(ps)),[*range(1,len(ps)),0]):
                b.face([up(ps[q],.10),up(ps[r_],.10),up(pi[r_],.10),up(pi[q],.10)],G)
                if LV>0:b.face([up(ps[r_],.10),up(ps[q],.10),up(ps[q],-.17),up(ps[r_],-.17)],G)
        if LV>=0:
            for x in(14.7,27.8,40.8,53.8) if LV>0 else ():slab([(x,y2,zp(x)+.02),(x+.45,y2,zp(x)+.02),(x+.45,y1,zp(x)+.02),(x,y1,zp(x)+.02)],G,.012)      # pale bands across the bricks
            for a,c in zip(xs,xs[1:]):slab([(a,y1-.08,zp(a)+.02),(c,y1-.08,zp(c)+.02),(c,y1+.08,zp(c)+.02),(a,y1+.08,zp(a)+.02)],G,.09)                    # kerb of the inner lawn
            b.box(x0-.05,x1,ya-.16,ya,zl-.0,zl+.12,G,'b');rail(b,[(x0,ya-.08,zl+.12),(x1,ya-.08,zl+.12)],1.0,'mm_dk',1.8,.026,0,2)
            if LV>0:
                k=int((x1-x0)/(.13 if LV>1 else .3))
                for i in range(1,k):x=x0+(x1-x0)*i/k;b.box(x-.009,x+.009,ya-.089,ya-.071,zl+.2,zl+1.08,'mm_dk','bt')
            t0,t1=zl+.14,zp(x0)+.2;A,B_=(x0-.24,x0);pq=[(ya,0),(ya,t0),(y1,t1),(y1,0)]                                                                   # low stone wall that ends the lawn
            for x,sg in((A,-1),(B_,1)):b.face([(x,*q) for q in pq][::sg],ST)
            for u,v in zip(pq[:3],pq[1:]):b.face([(A,*v),(B_,*v),(B_,*u),(A,*u)],ST)
            for x in(8.2,21.9,35.2,47.6,61.2):post(b,x,y1+.5,zp(x)+.02)
            # planter of pale granite with grass at the corner of the square, both ends rounded
            K=8 if LV>1 else 4;arc=lambda cx,q0:[(cx+1.3*math.cos(math.radians(q0+180*k/K)),-4.3+1.3*math.sin(math.radians(q0+180*k/K))) for k in range(K+1)]
            pl=[*arc(-13.9,90),*arc(.4,270)];b.sweep(pl,[(0,0),(0,.86),(.04,.86),(.04,.98),(-.34,.98),(-.34,.84)],G,True);b.fill([(x,y,.86) for x,y in pl],'grass')
            # shelter over the basement stair: dark steel posts with brackets, thin roof
            u0,u1,v0,v1=56.4,66.4,-2.9,.86;b.box(u0,u1,v0,v1,.6,zl+.35,ST,'b');h=zl+3.0
            b.box(u0-.3,u1+.3,v0-.3,v1+.3,h,h+.16,'mm_dk','');b.box(u0-.22,u1+.22,v0-.22,v1+.22,h+.16,h+.26,'mm_grand','b')
            for y in(v0+.02,v1-.18):b.box(u0-.1,u1+.1,y,y+.16,h-.3,h,'mm_dk','t')
            U=[u0+.12+(u1-u0-.24)*k/3 for k in range(4)]
            for x in U:
                for y in(v0+.1,v1-.1):
                    b.box(x-.12,x+.12,y-.12,y+.12,zl+.35,h-.3,'mm_dk','bt')
                    if LV>1:b.box(x-.42,x+.42,y-.07,y+.07,h-.46,h-.3,'mm_dk','t');b.box(x-.27,x+.27,y-.07,y+.07,h-.62,h-.46,'mm_dk','t')
            rail(b,[(u0+.1,v1-.1,zl+.35),(u0+.1,v0+.1,zl+.35),(u1-.1,v0+.1,zl+.35),(u1-.1,v1-.1,zl+.35)],1.0,'mm_dk',.18 if LV>1 else .8,.022)
    # ramp to the drive-through
    P=[fS2(40.6,0),fS2(40.2,-8.4),fS2(61.,-9.8),fS2(61.,0)];b.face([(*P[1],.03),(*P[2],.03),(*P[3],ZT),(*P[0],ZT)],G)
    b.face([(*P[0],0),(*P[1],0),(*P[1],.03),(*P[0],ZT)],G);b.face([(*P[2],0),(*P[3],0),(*P[3],ZT),(*P[2],.03)],G)
    if LV>=0:
        with edge(b,fS2(40.6,0),fS2(61.,0)):b.box(-.0,1.6,-.02,0,0,ZT,G,'nbt')
        for d,o in((4.,-9.8),(13.2,-6.9),(24.,-6.9)):
            x,y=(fN1(L1-d,o) if d<27 else fN2(L2-d,o));post(b,x,y,0 if d<8 else .5)
        for d in(12.,28.,44.):x,y=fN2(L2-d,-7.);post(b,x,y,1.0)
