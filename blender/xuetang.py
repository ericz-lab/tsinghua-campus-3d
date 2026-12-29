"""清華學堂 (grey brick, U plan, chamfered entrance tower at the south-west corner) and 同方部 in its courtyard.
Own frame: x along the south front, y along the west front, origin = where the west and south wall lines would meet.
Heights and window axes were solved from three photos (xt02, xt03, xt07) tied to the OSM footprint; see the constants."""
import kit,random
from kit import *
PLACE=(50.053,-167.561,4.93)
PLAIN['xt_red']=((.27,.062,.040),.5,0);PLAIN['xt_zinc']=((.085,.105,.125),.5,0);PLAIN['xt_dark']=((.006,.006,.007),.9,0);PLAIN['xt_sash']=((.042,.013,.012),.42,0);PLAIN['xt_door']=((.030,.0085,.007),.40,0)
PLAIN['xt_curtain']=((.085,.080,.070),.12,0);PLAIN['xt_brass']=((.42,.27,.06),.3,.8);PLAIN['xt_lamp']=((.30,.34,.30),.15,0);PLAIN['xt_deck']=((.10,.095,.09),.9,0)
WH,BR,ST,TI='stucco','w_brick_xt','granite','tile_red';SIZE['w_brick_xt']=2;S2=.5**.5
W,NW,NE,CUT,PAV,STEP=108.89,44.97,43.5,9.25,13.35,.12          # footprint
ZB0,ZB,G0,G1,U0,U1,ZC,ZT=.89,1.105,2.05,4.55,6.60,9.10,9.80,10.95  # white band, windows, cornice bottom / top
HC=.4717;ZR=14.45                                               # rustic course, ridge
HW,PJ=4.19,1.87                                                 # tower half width, projection
rnd=random.Random(7)
# ---------- helpers ----------
def mould(b,x0,x1,d,prof,m,y=0):
    """moulded shelf on a wall facing -y: profile (extra,z) around three sides of a block of depth d"""
    b.sweep([(x0,y),(x0,y-d),(x1,y-d),(x1,y)],prof,m)
    b.fill([(x0-prof[-1][0],y,prof[-1][1]),(x0-prof[-1][0],y-d-prof[-1][0],prof[-1][1]),(x1+prof[-1][0],y-d-prof[-1][0],prof[-1][1]),(x1+prof[-1][0],y,prof[-1][1])],m)
    b.fill([(x0-prof[0][0],y,prof[0][1]),(x1+prof[0][0],y,prof[0][1]),(x1+prof[0][0],y-d-prof[0][0],prof[0][1]),(x0-prof[0][0],y-d-prof[0][0],prof[0][1])],m)
def sash(b,x0,x1,z0,z1,y,cols=2,blind=False):
    """tall casement: transom light on top, one thin bar lower down, heavy centre mullion"""
    m='xt_sash';f=.075;d=.07;bx=lambda a,c,e,g,q=0:b.box(a,c,y+q,y+d,e,g,m,'n')
    bx(x0,x0+f,z0,z1);bx(x1-f,x1,z0,z1);bx(x0+f,x1-f,z1-f,z1);bx(x0+f,x1-f,z0,z0+f*1.2)
    h=z1-z0;zt=z1-h*.275;zb=z1-h*.53;a0,a1=x0+f,x1-f;y1=y+d*.7
    bx(a0,a1,zt-.045,zt+.03,-.012);bx(a0,a1,zb-.016,zb+.016,.02)
    for i in range(1,cols):
        x=a0+(a1-a0)*i/cols;w=.042 if cols==2 else .028;bx(x-w,x+w,z0+f,z1-f,.004)
    b.face([(a0,y1,z0+f),(a1,y1,z0+f),(a1,y1,z1-f),(a0,y1,z1-f)],'glass')
    if not blind and rnd.random()<.55:   # pleated curtains, seen through the panes
        for s in(-1,1):
            w=(a1-a0)*rnd.choice((.18,.24,.30,.38));n=6;e=a0 if s<0 else a1
            for i in range(n):
                p,q=e-s*w*i/n,e-s*w*(i+1)/n
                if p>q:p,q=q,p
                k=.0045 if i%2 else .001;b.face([(p,y1-.002-k,z0+f),(q,y1-.0065+k,z0+f),(q,y1-.0065+k,z1-f),(p,y1-.002-k,z1-f)],'xt_curtain')
def sill(b,x0,x1,z,feet):
    p=[(0,z-.13),(.03,z-.12),(.045,z-.06),(.045,z-.012),(.035,z)]
    mould(b,x0-.10,x1+.10,.10,p,WH);b.box(x0-.07,x1+.07,-.085,0,z-(.36 if feet else .42),z-.13,WH,'n')
    if feet:
        for a in(x0-.07,x1-.15):b.box(a,a+.22,-.085,0,z-.58,z-.36,WH,'nt')
def bracket(b,c,hw=.525,y=0,half=0):
    """stepped white capital under the cornice; half=-1/+1 keeps only that side"""
    z=ZC
    for w,h,d in((1.13,.075,.17),(1.05,.09,.145),(.80,.13,.125),(.60,.07,.115),(.43,.20,.10),(.33,.05,.075)):
        a,e=c-w*hw,c+w*hw
        if half<0:e=c
        if half>0:a=c
        b.box(a,e,y-d,y,z-h,z,WH,'nt' if z<ZC else 'n');z-=h
def rust(b,x0,x1,z0,z1,d=.045,y=0,m=BR,base=ZB):
    """rusticated courses with deep horizontal joints, on the common course grid"""
    k=math.floor((z0-base)/HC+1e-6)
    while base+k*HC<z1-.02:
        a,e=max(z0,base+k*HC+.014),min(z1,base+(k+1)*HC-.018);k+=1
        if e-a>.03:b.box(x0,x1,y-d,y,a,e,m,'n')
def brickwall(b,L,wins,z0=1.0,z1=10.6,extra=()):
    """wall sheet with openings; brick-on-edge lintels are separate faces with the bond turned through 90 degrees"""
    H=[];lin=.36
    for c,w,k in wins:
        for a,e in((G0,G1),(U0,U1)):
            if (k=='u' and a==G0) or (k=='g' and a==U0):continue
            H.append((c-w/2,c+w/2,a,e,k))
    hs=[rect(a,c,e,g+lin) for a,c,e,g,_ in H]+[o for o in extra]
    b.fill([(x,0,z) for x,z in rect(0,L,z0,z1)],BR,[[(x,0,z) for x,z in o] for o in hs])
    for a,c,e,g,k in H:
        q=[(a,0,g),(c,0,g),(c,0,g+lin),(a,0,g+lin)];s=SIZE[BR];b.face(q,BR,[(p[2]/s,-p[0]/s) for p in q])
        rv=.30
        for (x,z),(u,v) in zip(rect(a,c,e,g),rect(a,c,e,g)[1:]+rect(a,c,e,g)[:1]):b.face([(x,0,z),(u,0,v),(u,rv,v),(x,rv,z)],BR)
        sash(b,a,c,e,g,.215,3 if c-a>1.42 else 2);sill(b,a,c,e,e==G0)
def ashlar(b,x0,x1,y0,y1,z0,z1,r):
    """block whose face shows exactly one stone of the granite texture (that picture has joints every 1.333 x .667 m)"""
    b.box(x0,x1,y0,y1,z0,z1,ST,'ns');j=r.randrange(6);u=(r.randrange(3)-(j%2)*.5)/3+.012;v=1-(j+1)/6+.012
    b.face([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],ST,[(u,v),(u+(x1-x0)/4,v),(u+(x1-x0)/4,v+(z1-z0)/4),(u,v+(z1-z0)/4)])
def stones(b,L,e0,e1,vents=(),z1=ZB0,d=.135,seed=0,gaps=()):
    """two courses of big plinth stones; gaps: (x0,x1) left open"""
    r=random.Random(seed);h=z1/2
    spans=[];x=-e0
    for g0,g1 in sorted(gaps):spans.append((x,g0));x=g1
    spans.append((x,L+e1))
    for s0,s1 in spans:
        if s1-s0<.05:continue
        b.box(s0,s1,-d+.035,0,0,z1,ST,'nb')
        for j in(0,1):
            x=s0
            while x<s1-.01:
                w=r.uniform(.72,1.24);e=x+w
                if s1-e<.5:e=s1 if s1-x<1.24 else x+(s1-x)/2
                ashlar(b,x+.005,e-.005,-d+r.uniform(-.006,.006),-d+.036,j*h+.006,(j+1)*h-.004,r);x=e
    for v in vents:
        b.box(v-.16,v+.16,-d-.012,-d+.02,.36,.70,ST,'n');b.face([(v-.105,-d-.014,.41),(v+.105,-d-.014,.41),(v+.105,-d-.014,.65),(v-.105,-d-.014,.65)],'xt_dark')
        for i in range(1,4):b.box(v-.105+i*.0525-.006,v-.105+i*.0525+.006,-d-.022,-d-.014,.41,.65,'iron','n')
# carved relief: half-round strands with a width that varies along the line
def vine(b,pts,rad,y,m=WH,dep=.7,seg=5,full=False):
    P=[V((p[0],p[1])) for p in pts];n=len(P);R=rad if callable(rad) else (lambda t:rad);K=[]
    for i in range(n):
        t=(P[min(i+1,n-1)]-P[max(i-1,0)]);t=t.normalized() if t.length>1e-9 else V((1,0));nn=V((-t.y,t.x));r=max(R(i/(n-1)),.0015)
        A=[(2 if full else 1)*math.pi*j/(seg*(2 if full else 1)) for j in range((2*seg if full else seg)+1)]
        K.append([V((P[i].x+nn.x*r*math.cos(a),y-dep*r*math.sin(a),P[i].y+nn.y*r*math.cos(a))) for a in A])
    for i in range(n-1):
        c=(V((P[i].x,y,P[i].y))+V((P[i+1].x,y,P[i+1].y)))/2
        for j in range(len(K[0])-1):
            q=[K[i][j],K[i+1][j],K[i+1][j+1],K[i][j+1]]
            nn=(q[2]-q[0]).cross(q[3]-q[1])
            if nn.dot((q[0]+q[1]+q[2]+q[3])/4-c)<0:q=q[::-1]
            b.face(q,m,smooth=True)
def spiral(cx,cz,r0,r1,a0,a1,n=16):
    return [(cx+(r0+(r1-r0)*i/n)*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+(r0+(r1-r0)*i/n)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def bez(p0,p1,p2,p3,n=12):
    return [tuple((1-t)**3*a+3*t*(1-t)**2*c+3*t*t*(1-t)*d+t**3*e for a,c,d,e in zip(p0,p1,p2,p3)) for t in [i/n for i in range(n+1)]]
def leaf(b,x,z,ang,l,w,y,curl=.25,m=WH,dep=.8):
    a=math.radians(ang);u=(math.cos(a),math.sin(a));v=(-u[1],u[0])
    vine(b,[(x+u[0]*l*t+v[0]*l*curl*t*t,z+u[1]*l*t+v[1]*l*curl*t*t) for t in [i/7 for i in range(8)]],lambda t:w*math.sin(math.pi*min(1,.12+.88*t))**.75+.002,y,m,dep,4)
def boss(b,x,z,y,rx,rz,d,m=WH,n=14,k=4):
    R=[[V((x+rx*math.sin(math.pi/2*i/k)*math.cos(2*math.pi*j/n),y-d*math.cos(math.pi/2*i/k),z+rz*math.sin(math.pi/2*i/k)*math.sin(2*math.pi*j/n))) for j in range(n)] for i in range(k+1)]
    for i in range(k):
        for j in range(n):
            q=[R[i][j],R[i+1][j],R[i+1][(j+1)%n],R[i][(j+1)%n]];b.face(q[1:] if i==0 else q,m,smooth=True)
def ellipse(cx,cz,rx,rz,n=24): return [(cx+rx*math.cos(2*math.pi*i/n),cz+rz*math.sin(2*math.pi*i/n)) for i in range(n)]
# tiled planes: every course is a separate strip whose lower edge stands proud
def clip(poly,a,c,d):
    """keep a*x+c*y>=d of a convex polygon"""
    o=[]
    for i in range(len(poly)):
        p,q=poly[i],poly[(i+1)%len(poly)];e,f=a*p[0]+c*p[1]-d,a*q[0]+c*q[1]-d
        if e>=-1e-9:o.append(p)
        if (e>1e-9 and f<-1e-9) or (e<-1e-9 and f>1e-9):t=e/(e-f);o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return o
def area(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
PIT=2.5/8
def tiles(b,poly,wave=False,m=TI,lift=.04):
    """planar convex polygon given in 3D (outward side up)"""
    P=[V(p) for p in poly];n=V((0,0,0))
    for i in range(len(P)):n+=P[i].cross(P[(i+1)%len(P)])
    n.normalize()
    if n.z<0:P=P[::-1];n=-n
    s=V((-n.y,n.x,0)).normalized();u=n.cross(s);o=min(P,key=lambda p:p.z);Q=[((p-o).dot(s),(p-o).dot(u)) for p in P]
    ph=(o.x*s.x+o.y*s.y);v1=max(q[1] for q in Q);k=0
    def prof(x): return .017*math.cos(2*math.pi*(x+ph)/.125) if wave else 0
    while k*PIT<v1-1e-4:
        v0=k*PIT;R=clip(clip(Q,0,1,v0),0,-1,-(v0+PIT));k+=1
        if len(R)<3 or area(R)<1e-5:continue
        if wave:
            x0,x1=min(p[0] for p in R),max(p[0] for p in R);h=.25/8;i0=math.floor((x0+ph)/h);C=[]
            while i0*h-ph<x1:
                c=clip(clip(R,1,0,i0*h-ph),-1,0,-((i0+1)*h-ph));i0+=1
                if len(c)>2 and area(c)>1e-6:C.append(c)
        else:C=[R]
        g=lambda p,l=None:o+s*p[0]+u*p[1]+n*((lift*(1-(p[1]-v0)/PIT) if l is None else l)+prof(p[0]))
        for c in C:
            b.face([g(p) for p in c],m,[((p[0]+ph)/2.5,p[1]/2.5+.0008*0) for p in c],smooth=wave)
            lo=sorted([p for p in c if abs(p[1]-v0)<1e-6])
            if len(lo)>1 and lo[-1][0]-lo[0][0]>1e-4:
                a,e=lo[0],lo[-1];b.face([g(a,-.03),g(e,-.03),g(e),g(a)],m,[((a[0]+ph)/2.5,v0/2.5+.004),((e[0]+ph)/2.5,v0/2.5+.004),((e[0]+ph)/2.5,v0/2.5+.012),((a[0]+ph)/2.5,v0/2.5+.012)])
def capline(b,p,q,r=.115,m=TI,seg=6,L=.42):
    """overlapping half-round ridge tiles"""
    p,q=V(p),V(q);d=(q-p).length;n=max(1,round(d/L))
    for i in range(n):b.tube(p+(q-p)*(i/n),p+(q-p)*min(1,(i+1)/n+.04/d),r*1.12,m,seg,r*.93)
def cresting(b,p,q,h=.46):
    p,q=V(p),V(q);d=(q-p).length;n=max(2,round(d/.33));Z=V((0,0,1))
    for z in(.06,.27,h):b.tube(p+Z*z,q+Z*z,.013,'iron',4)
    for i in range(1,n):
        a=p+(q-p)*(i/n);b.tube(a,a+Z*(h+(.10 if i%2 else .03)),.011,'iron',4)
def finial(b,p,h=1.0):
    p=V(p);Z=V((0,0,1));b.tube(p,p+Z*h,.028,'iron',6,.012);b.ball(.05,p.x,p.y,p.z+h*.62,'iron',8);b.ball(.034,p.x,p.y,p.z+h,'iron',6)
    for k in range(4):
        a=math.pi/2*k+.4;q=V((math.cos(a),math.sin(a),0));b.tube(p+Z*h*.66,p+Z*h*.82+q*.13,.011,'iron',4);b.tube(p+Z*h*.82+q*.13,p+Z*h*.76+q*.19,.011,'iron',4)
def mansard(b,base,top,z0,z1,wave=False,crest=(1,1,1,1),band=.24,deck=True,fin=True):
    """steep tiled frustum; base/top = (x0,x1,y0,y1); red painted hips and fascia, iron cresting. sides s,e,n,w"""
    c=lambda r,z:[(r[0],r[2],z),(r[1],r[2],z),(r[1],r[3],z),(r[0],r[3],z)];A,T=c(base,z0),c(top,z1)
    for i in range(4):
        j=(i+1)%4;tiles(b,[A[i],A[j],T[j],T[i]],wave);b.tube(A[i],T[i],.085,'xt_red',6)
    x0,x1,y0,y1=top;P=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    b.sweep(P,[(0.02,-band),(.085,-band),(.085,-.03),(.14,-.02),(.14,.05),(.0,.09)],'xt_red',True,z1)
    if deck:b.fill([(x,y,z1+.09) for x,y in P],'xt_top')
    if any(crest):
        for i in range(4):
            if crest[i]:cresting(b,(*P[i],z1+.07),(*P[(i+1)%4],z1+.07))
        if fin:
            for i in range(4):
                if crest[i] or crest[i-1]:finial(b,(*P[i],z1+.07))
def dormer(b,x,y,z,rot,sl,w=.68,h=.78):
    """eyebrow dormer: red arched front with louvres, a half-round tiled back running into the slope sl (rise/run)"""
    with b.at(x,y,z,rot):
        o=arch(-w,w,0,h-w*.72,16,w*.72);i=arch(-w*.55,w*.55,.16,h-w*.72,12,w*.42);b.xz(o,-.03,.05,'xt_red',[i]);b.box(-w*1.04,w*1.04,-.08,.02,.02,.10,'xt_red')
        b.face([(p,.03,q) for p,q in i],'xt_dark')
        for k in range(1,6):
            zz=.16+k*.075
            if zz<h-.25:b.box(-w*.5,w*.5,-.0,.035,zz,zz+.028,'xt_red','n')
        O=arch(-w-.02,w+.02,-.3,h-w*.72+.03,16,w*.74)[1:]+[(-w-.02,-.3)];n=6
        for (a,c),(e,g) in zip(O,O[1:]):   # each strand goes back horizontally until it meets the slope
            f=lambda p,q:(p,max(max(q,-.3)/sl+.05,-.055),q);b.face([(a,-.06,c),(e,-.06,g),f(e,g),f(a,c)][::-1],TI,smooth=False)
        E=[(a,-.06,c) for a,c in O];I=[(a*.93,-.06,c*.95) for a,c in O]
        for k in range(len(O)-1):b.face([I[k],I[k+1],E[k+1],E[k]][::-1],TI)
# ---------- plan ----------
def outline():
    """walls CCW: (point, kind of the edge that starts there)"""
    m=W/2;c0,c1=m-4.6,m+4.6;L=W-PAV
    return [((0,NW),'wn'),((0,37.4),'wl'),((STEP,37.4),None),((STEP,PAV),None),((0,PAV),'wp'),((0,CUT),'sw'),((CUT,0),'sp'),((PAV,0),None),((PAV,STEP),'sl'),((c0,STEP),None),((c0,-.12),'sc'),((c1,-.12),None),((c1,STEP),'sr'),((L,STEP),None),
        ((L,0),'sq'),((W-CUT,0),'se'),((W,CUT),'ep'),((W,PAV),None),((W-STEP,PAV),'el'),((W-STEP,NE-7.5),None),((W,NE-7.5),'en'),((W,NE),'ne'),((96.04,NE),'ie'),((96.04,23.82),'ice'),((86.12,12.9),'is'),((24.18,12.9),'icw'),((12.05,24.04),'iw'),((12.05,NW),'nw')]
def fix(p):  # the long west bay sits STEP behind the pavilions
    out=[]
    for (q,k) in p:out.append((q,k))
    out[1]=((0,37.4),None);out[2]=((STEP,37.4),'wl');return out
def group(cs,w=1.2): return [(c,w,'') for c in cs]
def spec(k,L):
    """windows and rusticated strips (x0,x1,bracket centre,half) along an edge of length L"""
    pw=1.45
    if k=='wn':return group((2.57,4.97),1.3),[(0,1.05,.525,0),(L-1.05,L,L-.525,0)]
    if k in('wl','el'):
        w=group((1.5,),1.22)+group((4.28,6.25,8.23,10.2,13.25,15.22,17.2,19.17))+group((22.65,),1.36);s=[(0,.42,0,1),(2.35,3.4,2.87,0),(11.2,12.25,11.72,0),(20.55,21.6,21.07,0),(L-.45,L,L,-1)]
        if k=='el':f=L/24.05;w=[(L-c*f,a,q) for c,a,q in w];s=[(L-e,L-a,L-c,-h) for a,e,c,h in s]
        return w,s
    if k in('wp','sq'):return [(2.17,pw,'')],[(0,1.02,.51,0),(L-.98,L,L-.52,0)]
    if k in('sp','ep'):return [(L-2.17,pw,'')],[(0,.98,.52,0),(L-1.02,L,L-.51,0)]
    if k in('sl','sr'):
        w=group((1.5,),1.36)+group((3.45,))+[(c,1.2,'') for j in range(3) for c in [7.05+j*9.6+i*1.98 for i in range(4)]]+group((L-1.55,),1.3)
        s=[(0,.45,0,1)]+[(p-.52,p+.52,p,0) for p in(5.25,14.85,24.45)]+[(L-3.4-.0,L-2.45,L-2.92,0),(L-.42,L,L,-1)]
        if k=='sr':w=[(L-c,a,q) for c,a,q in w];s=[(L-e,L-a,L-c,-h) for a,e,c,h in s]
        return w,s
    if k=='sc':return group((2.35,4.6,6.85),1.3),[(0,1.05,.525,0),(L-1.05,L,L-.525,0)]
    if k=='en':return group((L-4.97,L-2.57),1.3),[(0,1.05,.525,0),(L-1.05,L,L-.525,0)]
    if k in('ne','nw'):return group((2.05,L/2-1.85,L/2+1.85,L-2.05),1.2),[(0,1.05,.525,0),(L-1.05,L,L-.525,0)]
    if k in('ie','iw','is','ice','icw'):
        n=round((L-1.6)/2.35);g=(L-1.6)/n;ex=[]
        return [(.8+g*(i+.5),1.15,'') for i in range(n)],ex
    return [],[]
def walls(b):
    P=fix(outline());n=len(P);pts=[p for p,_ in P]
    for i,(p,k) in enumerate(P):
        q=pts[(i+1)%n];r=pts[i-1];t=pts[(i+2)%n];d=lambda a,c:math.atan2(c[1]-a[1],c[0]-a[0]);L=math.dist(p,q);A=d(p,q)
        turn=lambda x,y:(y-x+math.pi)%(2*math.pi)-math.pi
        e0,e1=.135*math.tan(turn(d(r,p),A)/2),.135*math.tan(turn(A,d(q,t))/2)
        with b.at(*p,0,math.degrees(A)):
            w,s=spec(k,L) if k else ([],[])
            if k in('sw','se'):chamfer(b,L,k);stones(b,L,e0-.036,e1,seed=i);continue
            inner=k in('ie','iw','is','ice','icw');door=None;extra=[]
            if k in('is','ne','nw'):   # courtyard and end doors (inferred)
                c=L/2;w=[x for x in w if not(abs(x[0]-c)<1.2 and k=='is')]
                if k=='is':w.append((c,1.6,'u'))
                door=c;extra=[rect(c-.8,c+.8,ZB-.105,3.7)]
            brickwall(b,L,w,extra=extra)
            if door:
                c=door
                for (x,z),(u,v) in zip(extra[0][1:],extra[0][2:]+extra[0][:1]):b.face([(x,0,z),(u,0,v),(u,.4,v),(x,.4,z)],BR)
                leafdoor(b,c-.8,c+.8,.42,3.05,.30);window(b,rect(c-.8,c+.8,3.05,3.7),.30,'xt_sash',3,1);b.box(c-1.05,c+1.05,-.14,0,3.7,3.95,WH,'n');mould(b,c-1.08,c+1.08,.16,[(0,3.95),(.05,4.0),(.08,4.06),(.08,4.1)],WH)
                b.box(c-.8,c+.8,-.135,.32,.0,.42,ST,'nb')
                for j,(a,z) in enumerate(((1.2,.28),(1.5,.14))):b.box(c-a,c+a,-.135-.36*(j+1),0,0,z,ST,'nb')
            for a,e,c,h in s:
                rust(b,a,e,ZB,ZC)
                if c is not None:bracket(b,c,.525,-.0,h)
            v=[x[0] for x in w[1::2]] if not inner else [x[0] for x in w[1::3]]
            stones(b,L,e0-.036*(e0>0),e1,[x for x in v if not(door and abs(x-door)<1.8)],seed=i,gaps=[(door-.8,door+.8)] if door else ())
    b.sweep(pts,[(0,ZB0-.01),(.155,ZB0-.01),(.155,ZB-.05),(.12,ZB-.015),(0,ZB)],WH,True)
    SP=[(0,5.30),(.06,5.32),(.075,5.37),(.075,5.42),(.03,5.425),(.03,5.455),(.09,5.46),(.115,5.51),(.115,5.565),(0,5.60)];ch=CUT/S2;cp=lambda x:(x*S2,CUT-x*S2);k=[q for q in range(n) if P[q][1]=='sw'][0]
    b.sweep([cp(ch/2+6.07),*pts[k+1:],*pts[:k+1],cp(ch/2-6.07)],SP,'xt_zinc')
    for a,e in((ch/2-4.65,ch/2-HW+.1),(ch/2+HW-.1,ch/2+4.65)):b.sweep([cp(a),cp(e)],SP,'xt_zinc')
    # entablature: architrave with fasciae, plain frieze, bed mould, corona, gutter
    b.sweep(pts,[(0,ZC-.02),(.05,ZC-.02),(.05,ZC+.06),(.075,ZC+.065),(.075,ZC+.135),(.095,ZC+.14),(.13,ZC+.20),(.13,ZC+.235),(.06,ZC+.25),(.06,ZC+.60),(.085,ZC+.62),(.10,ZC+.66),(.10,ZC+.83),(.36,ZC+.83),(.36,ZC+.87),(.40,ZC+.88),(.40,ZC+1.02),(.43,ZC+1.03),(.50,ZC+1.13),(.50,ZT+.02),(.42,ZT+.02),(0,ZT+.02)],WH,True)
    for i in range(n):  # modillions
        p,q=pts[i],pts[(i+1)%n];L=math.dist(p,q)
        if L<1:continue
        A=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));m=round((L-.1)/.335)
        with b.at(*p,0,A):
            for j in range(m):
                x=.05+(L-.1)*(j+.5)/m
                if P[i][1]=='sw' and abs(x-L/2)<HW+.1:continue
                b.box(x-.085,x+.085,-.33,-.10,ZC+.70,ZC+.83,WH,'nt');b.box(x-.07,x+.07,-.27,-.10,ZC+.655,ZC+.70,WH,'nt')
    b.fill([(x,y,ZT-.02) for x,y in pts],'xt_deck')
    return pts
def panel(b,x0,x1):
    """tall white panel beside the tower: flange, raised field, cross band with a disc and incised rays"""
    c=(x0+x1)/2;b.box(x0,x1,-.07,0,2.53,9.11,WH,'n');b.box(x0+.17,x1-.17,-.05,0,2.04,2.53,WH,'nt')
    f0,f1=x0+.15,x1-.15
    for a,e,z0,z1 in((f0,f0+.035,2.04,8.92),(f1-.035,f1,2.04,8.92),(f0,f1,8.885,8.92)):b.box(a,e,-.105,-.07,max(z0,2.53),z1,WH,'n')
    b.box(f0+.02,f1-.02,-.088,-.05,2.04,2.6,WH,'nt');b.box(f0+.09,f1-.09,-.084,-.07,2.6,8.82,WH,'n')
    b.box(f0-.03,f1+.03,-.135,-.07,6.90,7.32,WH,'n')
    b.push(Matrix.Translation((c,-.135,7.11))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.195,0),(.195,.022),(.18,.036),(.0,.040)],WH,28,smooth=False);b.pop()
    for d,z0,z1 in((-.075,4.0,6.9),(0,3.45,6.9),(.075,4.0,6.9),(-.075,7.32,7.72),(0,7.32,8.02),(.075,7.32,7.72)):b.box(c+d-.013,c+d+.013,-.112,-.084,z0,z1,WH,'n')
    for a,e in((x0-.015,f0-.03),(f1+.03,x1+.015)):b.box(a,e,-.085,0,5.40,5.56,WH,'n')
def chamfer(b,L,k):
    brickwall(b,L,[] if k=='sw' else [(2.0,.95,''),(L-2.0,.95,'')]);c=L/2
    if k=='sw':
        P=[(c-6.07,c-4.65),(c+4.65,c+6.07)]
        for a,e in P:panel(b,a,e)
        for a,e in((0,c-HW+.2),(c+HW-.2,L)):rust(b,a,e,ZB,2.02);rust(b,a,e,9.13,ZC)
        for a,e in((0,P[0][0]),(P[0][1],c-HW+.2),(c+HW-.2,P[1][0]),(P[1][1],L)):rust(b,a,e,2.02,9.13)
    else:
        rust(b,0,1.1,ZB,ZC);rust(b,L-1.1,L,ZB,ZC)
def leafdoor(b,x0,x1,z0,z1,y):
    c=(x0+x1)/2
    for s in(-1,1):
        a,e=(x0,c-.004) if s<0 else (c+.004,x1);m=(a+e)/2;h=z1-z0
        g=rect(a+.13,e-.13,z0+h*.55,z1-.16);b.xz(rect(a,e,z0,z1),y,y+.05,'xt_door',[g]);b.face([(p,y+.03,q) for p,q in g],'glass');b.box(m-.015,m+.015,y+.005,y+.04,z0+h*.55,z1-.16,'xt_door','n')
        b.box(a+.13,e-.13,y-.018,y,z0+.18,z0+h*.46,'xt_door','n');b.box(a+.18,e-.18,y-.028,y-.018,z0+.23,z0+h*.41,'xt_door','n')
        b.ball(.028,c+s*.09,y-.05,z0+1.05,'xt_brass',8)
# ---------- tower ----------
def basket(w,z0,zs,h,n=22,p=2.5):
    return [(-w,z0),(w,z0)]+[(w*(abs(math.cos(t))**(2/p))*(1 if math.cos(t)>=0 else -1),zs+h*math.sin(t)**(2/p)) for t in [math.pi*i/n for i in range(n+1)]]
def archwall(b,x0,x1,z0,z1,m,o,rev):
    """wall round one arched opening that starts at the wall's foot (strips instead of a triangulated hole)"""
    a,c=o[0][0],o[1][0];q=lambda p,r,u,v:b.face([(p,0,u),(r,0,u),(r,0,v),(p,0,v)],m);q(x0,a,z0,z1);q(c,x1,z0,z1);T=o[2:]
    for p,r in zip(T[1:],T):
        if abs(p[0]-r[0])>1e-6:b.face([(p[0],0,p[1]),(r[0],0,r[1]),(r[0],0,z1),(p[0],0,z1)],m)
    for p,r in zip(o[1:],o[2:]+o[:1]):b.face([(p[0],0,p[1]),(r[0],0,r[1]),(r[0],rev,r[1]),(p[0],rev,p[1])],m)
def off(o,d,z0=None):
    """grow an arched outline sideways and up, feet stay on the ground"""
    c=(o[0][0]+o[1][0])/2;x=(o[1][0]-o[0][0])/2;zs=o[2][1];h=max(p[1] for p in o)-zs;return [(c+(x+d)*(p[0]-c)/x,p[1] if p[1]<=zs+1e-9 else zs+(p[1]-zs)*(h+d)/h) for p in o]
def surround(b,o,d,y0,y1,m=WH):
    """raised band around an arched opening (outline o starts with its two feet)"""
    q=off(o,d);A=o[1:]+[o[0]];C=q[1:]+[q[0]];n=len(A)
    for i in range(n-1):
        a,c,e,f=A[i],A[i+1],C[i+1],C[i];b.face([(a[0],y0,a[1]),(f[0],y0,f[1]),(e[0],y0,e[1]),(c[0],y0,c[1])],m)
        b.face([(f[0],y0,f[1]),(f[0],y1,f[1]),(e[0],y1,e[1]),(e[0],y0,e[1])],m);b.face([(a[0],y1,a[1]),(a[0],y0,a[1]),(c[0],y0,c[1]),(c[0],y1,c[1])],m)
def cartouche(b,s):
    """garland over the door: shield with volutes at the shoulder of the arch, acanthus stem running to the keystone"""
    y=-.05;g=lambda P:[(s*x,z) for x,z in P];ga=lambda a:a if s>0 else 180-a
    lf=lambda x,z,a,l,w,c=.3:leaf(b,s*x,z,ga(a),l,w,y,c*s,dep=1.0)
    tilt=lambda r,t:(1.19+r*(.165*math.cos(t)*.82-.225*math.sin(t)*.57),4.79+r*(.165*math.cos(t)*.57+.225*math.sin(t)*.82))
    for r,w in((1,.036),(.76,.013)):vine(b,g([tilt(r,2*math.pi*i/24) for i in range(25)]),w,y,dep=1.0)
    boss(b,s*1.19,4.79,y,.115,.135,.075);vine(b,g(bez((1.13,4.89),(1.25,4.87),(1.13,4.74),(1.26,4.70),8)),.017,y-.062)
    for t in range(9):lf(*tilt(1.06,.35+t*.70),math.degrees(math.atan2(tilt(1,.35+t*.7)[1]-4.79,tilt(1,.35+t*.7)[0]-1.19)),.075,.026,.1)   # shell rim
    # volutes above and the long leaf that falls along the arch
    vine(b,g(spiral(1.46,4.975,.095,.012,-70,470,26)),lambda t:.034*(1-.55*t),y,dep=1.1);boss(b,s*1.46,4.975,y,.030,.030,.05,n=10,k=3)
    vine(b,g(spiral(1.00,4.955,.080,.012,235,-230,20)),lambda t:.030*(1-.5*t),y,dep=1.1);boss(b,s*1.00,4.955,y,.026,.026,.045,n=10,k=3)
    vine(b,g(bez((1.42,4.89),(1.42,4.70),(1.48,4.56),(1.60,4.38),14)),lambda t:.050*(1-t)**.7+.010,y,dep=1.0)
    for z,x,a,l in((4.86,1.43,-125,.20),(4.80,1.44,-55,.17),(4.76,1.435,-118,.22),(4.70,1.45,-48,.17),(4.66,1.45,-110,.21),(4.60,1.475,-42,.15),(4.56,1.49,-100,.19),(4.50,1.52,-40,.13),(4.46,1.55,-88,.15)):lf(x,z,a,l,.042)
    for a in(20,50,80,110):lf(1.50,4.99,a-10,.12,.030,.2)
    # stem
    st=bez((1.02,4.83),(.86,4.62),(.74,5.10),(.54,4.90),16)+bez((.54,4.90),(.46,4.82),(.38,4.90),(.27,4.98),8)[1:];vine(b,g(st),lambda t:.044*(1-.45*t),y,dep=1.0)
    vine(b,g(spiral(.82,4.85,.105,.012,205,-235,22)),lambda t:.032*(1-.5*t),y,dep=1.1);boss(b,s*.82,4.85,y,.028,.028,.05,n=10,k=3)
    vine(b,g(spiral(.60,4.965,.085,.010,-60,370,20)),lambda t:.028*(1-.5*t),y,dep=1.1);boss(b,s*.60,4.965,y,.024,.024,.045,n=10,k=3)
    vine(b,g(spiral(.70,4.80,.050,.008,60,-290,14)),lambda t:.020*(1-.5*t),y)
    for x,z,a,l,w in((1.02,4.80,-140,.22,.045),(.98,4.75,-165,.21,.042),(.93,4.92,95,.14,.038),(.89,4.94,60,.12,.034),(.77,4.93,75,.13,.036),(.74,4.97,25,.10,.030),(.70,4.90,-70,.16,.040),(.66,4.94,-110,.17,.040),(.72,5.00,120,.09,.028),
        (.53,4.88,-125,.15,.040),(.50,4.86,-150,.19,.042),(.48,4.88,-170,.24,.044),(.47,4.91,172,.26,.046),(.47,4.94,155,.24,.044),(.48,4.96,135,.19,.040),(.50,4.98,112,.13,.034)):lf(x,z,a,l,w)
def scrollbracket(b,c):
    """beaded bar with leafy volutes above a side window"""
    b.box(c-.36,c+.36,-.075,0,3.82,3.97,WH,'n');b.box(c-.40,c+.40,-.105,0,3.97,4.015,WH,'n');b.box(c-.34,c+.34,-.088,0,3.80,3.825,WH,'n')
    for i in range(3):boss(b,c-.17+.17*i,3.895,-.075,.040,.040,.032,n=12,k=3)
    for s in(-1,1):
        g=lambda P:[(c+s*x,z) for x,z in P];ga=lambda a:a if s>0 else 180-a;y=-.06
        lf=lambda x,z,a,l,w,q=.25:leaf(b,c+s*x,z,ga(a),l,w,y,q*s,dep=1.2)
        vine(b,g(spiral(.475,3.945,.105,.012,175,-290,24)),lambda t:.038*(1-.55*t),y,dep=1.3);boss(b,c+s*.475,3.945,y,.032,.032,.06,n=10,k=3)
        vine(b,g(bez((.56,3.99),(.68,3.93),(.60,3.80),(.615,3.68),12)),lambda t:.036,y,dep=1.2);vine(b,g(spiral(.545,3.665,.075,.010,20,-400,20)),lambda t:.032*(1-.5*t),y,dep=1.3);boss(b,c+s*.545,3.665,y,.024,.024,.05,n=10,k=3)
        for x,z,a,l,w in((.46,3.86,-25,.17,.032),(.46,3.83,-45,.17,.032),(.47,3.80,-68,.15,.030),(.40,4.00,60,.12,.030),(.45,4.02,35,.14,.030),(.52,4.01,10,.13,.028)):lf(x,z,a,l,w)
def lantern(b,x):
    y=-.30;I='bronze'
    b.box(x-.05,x+.05,-.03,0,3.98,4.30,I,'n');b.tube((x,-.03,4.10),(x,y,4.13),.022,I);b.tube((x,-.03,4.02),(x,y+.03,4.11),.014,I);b.ball(.04,x,y,4.13,I,10)
    b.lathe([(0,4.08),(.03,4.10),(.03,4.18),(.055,4.22),(.035,4.27),(.09,4.33),(.115,4.35),(.115,4.38),(0,4.38)],I,6,x,y,smooth=False)
    b.lathe([(.085,4.37),(.125,4.70)],'xt_lamp',6,x,y,smooth=False)
    for k in range(6):
        a=math.pi/3*k;c,s=math.cos(a),math.sin(a);b.tube((x+.09*c,y+.09*s,4.37),(x+.13*c,y+.13*s,4.71),.009,I,4)
        b.tube((x+.14*c,y+.14*s,4.715),(x+.20*c,y+.20*s,4.745),.010,I,4)
    b.lathe([(.0,4.69),(.17,4.70),(.175,4.725),(.10,4.79),(.05,4.82),(.05,4.84),(.075,4.85),(.02,4.89),(.022,4.93),(0,4.96)],I,6,x,y,smooth=False)
def emblem(b,c):
    """shallow stepped motif behind the lantern"""
    y=-.012;B_=lambda a,e,f,g,d=.028:b.box(c+a,c+e,-d,0,f,g,WH,'n')
    B_(-.36,.36,5.00,5.04);B_(-.33,.33,4.80,4.825);B_(-.30,.30,4.72,4.745)
    for s in(-1,1):vine(b,[(c+s*.33,5.0),(c,4.83)],.012,0);vine(b,[(c+s*.36,4.72),(c+s*.36,5.02)],.010,0)
    vine(b,[(c+.24*math.cos(t),4.72-.24*math.sin(t)) for t in [math.pi*i/14 for i in range(15)]],.014,0)
def ring(b,cx,cz,rx,rz,t,y0,y1,x0,x1,n=32):
    """flat ring cut off at x0/x1"""
    o=ellipse(cx,cz,rx,rz,n);q=ellipse(cx,cz,rx-t,rz-t*1.1,n);f=lambda p:(min(max(p[0],x0),x1),p[1])
    for i in range(n):
        a,c,d,e=o[i],o[(i+1)%n],q[(i+1)%n],q[i]
        if max(a[0],c[0],d[0],e[0])<=x0 or min(a[0],c[0],d[0],e[0])>=x1:continue
        a,c,d,e=map(f,(a,c,d,e))
        b.fill([(p[0],y0,p[1]) for p in(a,e,d,c)][::-1],WH);b.fill([(p[0],y1,p[1]) for p in(a,e,d,c)],WH)
        b.face([(a[0],y0,a[1]),(a[0],y1,a[1]),(c[0],y1,c[1]),(c[0],y0,c[1])][::-1],WH);b.face([(e[0],y0,e[1]),(e[0],y1,e[1]),(d[0],y1,d[1]),(d[0],y0,d[1])],WH)
def ringpanel(b,x0,x1,z0,z1):
    """pierced balustrade field: a chain of overlapping rings with S-shaped acanthus, half rosettes at the ends"""
    y0,y1=.05,.17;c=(z0+z1)/2;rz=(z1-z0)/2+.010;m=(x0+x1)/2;sp=.362
    b.xz(rect(x0-.05,x1+.05,z0-.05,z1+.05),y0-.012,y0+.02,WH,[rect(x0,x1,z0,z1)])
    for i in range(-2,3):ring(b,m+sp*i,c,.238,rz,.050,y0+.004*(i%2),y1-.004*(i%2),x0,x1)
    F=dict(full=True,dep=1,seg=3);yy=.105
    for i in(-1,0,1):
        x=m+sp*i;vine(b,[(x+.050*math.sin(t*2*math.pi),c-.20+.40*t) for t in [k/14 for k in range(15)]],lambda t:.020+.018*math.sin(math.pi*t),yy,**F)
        for s in(-1,1):
            vine(b,spiral(x+s*.040,c+s*.165,.050,.012,90 if s>0 else 270,-250 if s>0 else -70,14),lambda t:.019,yy,**F)
            for k in range(4):leaf(b,x-s*(.035-.012*k),c-s*(.02+.045*k),(-20-24*k) if s>0 else (160-24*k),.115,.026,yy-.01,.35,dep=1)
    for s in(-1,1):   # rosettes and little scrolls at the ends
        x=(x1 if s>0 else x0)-s*.03;boss(b,x-s*.03,c,yy-.02,.05,.05,.05,n=10,k=3)
        for a in(-70,-35,0,35,70):leaf(b,x-s*.02,c,a if s<0 else 180-a,.16,.034,yy,.0,dep=1)
        for q in(-1,1):vine(b,[(x-s*(.055+.05*math.cos(t)),c+q*(.185+.05*math.sin(t))) for t in [k/12*5.2 for k in range(13)]],.016,yy,**F)
def triglyph(b,u,y=0):
    """tapered white bracket under the cornice: two scrolls, bell flowers, small foot"""
    z0,z1=10.10,11.22;P=[(-.075,z0),(.075,z0),(.115,z1-.12),(.115,z1),(-.115,z1),(-.115,z1-.12)]
    b.xz([(u+x,z) for x,z in P],y-.13,y+.02,WH);b.box(u-.085,u+.085,y-.15,y,z0-.03,z0+.10,WH,'n');boss(b,u,z0+.035,y-.15,.02,.02,.012,n=8,k=2)
    for s in(-1,1):
        b.tube((u+s*.068,y-.18,z1-.07),(u+s*.068,y-.06,z1-.07),.066,WH,12);b.tube((u+s*.068,y-.192,z1-.07),(u+s*.068,y-.17,z1-.07),.03,WH,8)
        vine(b,[(u+s*(.095-.03*t),z1-.16-.80*t) for t in(0,.5,1)],.009,y-.13)
    b.box(u-.125,u+.125,y-.175,y,z1-.015,z1+.03,WH,'n')
    for k,(z,l) in enumerate(((z1-.15,.15),(z1-.27,.14),(z1-.38,.12))):
        for a in(-118,-90,-62):leaf(b,u,z,a,l,.026-.004*k,y-.13,0)
def door(b):
    y=.42;m='xt_door';w=1.085;zt=3.47
    o=basket(w,.3,3.50,.91)
    # fanlight
    fo=[(-w,zt+.05),(w,zt+.05)]+o[2:];fi=[(x*.935,zt+.115 if i<2 else 3.50+(z-3.50)*.90) for i,(x,z) in enumerate(fo)]
    b.xz(fo,y-.02,y+.06,m,[fi]);b.face([(x,y+.03,z) for x,z in fi],'glass')
    top=lambda x:3.50+.82*max(0,1-abs(x/1.015)**2.5)**.4
    for x,t in((0,.022),):b.box(x-t,x+t,y-.01,y+.05,zt+.11,top(x),m,'n')
    b.box(-1.01,1.01,y,y+.05,3.80,3.835,m,'n')
    for s in(-1,1):
        P=[(s*.42,zt+.11),(s*.42,3.84)]+[(s*(1.0-.58*math.cos(t)),3.84+.40*math.sin(t)) for t in [math.pi/2*i/9 for i in range(1,8)]]
        for a,c in zip(P,P[1:]):b.tube((a[0],y+.02,a[1]),(c[0],y+.02,c[1]),.017,m,4)
    b.box(-w,w,y-.05,y+.06,zt-.07,zt+.05,m,'n');b.box(-w,w,y-.075,y+.02,zt+.02,zt+.055,m,'n')
    # leaves
    z0=.31;z1=zt-.07
    for s in(-1,1):
        g=lambda P:[(s*x,z) for x,z in P][::s]
        def hump(x0,x1,za,zb,h0,h1): # light with curved head and foot
            c=(x0+x1)/2;r=(x1-x0)/2;n=8;return [(x0+(x1-x0)*i/n,za+h0*(1-((x0+(x1-x0)*i/n-c)/r)**2)) for i in range(n+1)]+[(x1-(x1-x0)*i/n,zb+h1*(1-((x1-(x1-x0)*i/n-c)/r)**2)) for i in range(n+1)]
        H=[hump(.17,.90,2.86,3.14,.05,.10),hump(.17,.325,1.80,2.70,0,.02),hump(.40,.67,1.58,2.72,0,.05),hump(.745,.90,1.80,2.70,0,.02)]
        b.xz(g(rect(.006,w,z0,z1)),y,y+.055,m,[g(h) for h in H])
        for h in H:b.face([(x,y+.035,z) for x,z in g(h)],'glass')
        for h in H:   # bolection around each light
            q=g(h);vine(b,[*q,q[0]],.012,y,m,seg=3)
        b.box(min(s*.17,s*.90),max(s*.17,s*.90),y-.016,y,1.50,1.53,m,'n')
        for x in(.20,.80):b.box(min(s*x,s*(x+.09)),max(s*x,s*(x+.09)),y-.014,y,1.60,1.69,m,'n')
        vine(b,[(s*x,z) for x,z in bez((.47,1.44),(.40,1.05),(.20,.98),(.17,.62),12)],.014,y,m,seg=3);vine(b,[(s*x,z) for x,z in bez((.60,1.44),(.67,1.05),(.87,.98),(.90,.62),12)],.014,y,m,seg=3);vine(b,[(s*.17,.62),(s*.90,.62)],.014,y,m,seg=3)
        b.box(min(s*.03,s*1.06),max(s*.03,s*1.06),y-.012,y,.33,.52,m,'n')
        for dz in(0,-.27):   # slanting push bars
            a,c=V((s*.15,y-.07,1.62+dz)),V((s*.93,y-.07,1.34+dz));b.tube(a,c,.017,'steel',8)
            for e in(a,c):b.tube(e,e+V((0,.07,0)),.013,'steel',6);b.ball(.022,*e,'steel',8)
    b.box(-.012,.012,y-.015,y+.02,z0,z1,m,'n')
def ins_mat():
    if 'ins_xuetang' in kit._m:return kit._m['ins_xuetang']
    m=bpy.data.materials.new('ins_xuetang');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(TEX+'ins_xuetang.png',check_existing=True)
    nt.links.new(n.outputs[0],p.inputs['Base Color']);x=nt.nodes.new('ShaderNodeMath');x.operation='MULTIPLY';x.use_clamp=True;x.inputs[1].default_value=2.6;nt.links.new(n.outputs[1],x.inputs[0]);nt.links.new(x.outputs[0],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.85;p.inputs['Specular IOR Level'].default_value=.1;kit._m['ins_xuetang']=m;return m      # brush letters are full black in xt02, xt03
def band(b,do,m='stucco'):
    """arch band of the door with the measured crown (ref/sculpt/orn_xt2006.jpg): replaces  surround(b,q,.36,-.055,0);surround(b,off(do,.43),.035,-.085,0)  in xuetang.tower"""
    zs=do[2][1];h0=max(p[1] for p in do)-zs;w0=(do[1][0]-do[0][0])/2
    g=lambda dx,dh:[(p[0]*(w0+dx)/w0,p[1] if p[1]<=zs+1e-9 else zs+(p[1]-zs)*(h0+dh)/h0) for p in do]
    def strip(A,ya,C,yb):
        A=A[1:]+A[:1];C=C[1:]+C[:1]
        for p,q,r,s in zip(A,A[1:],C,C[1:]):b.face([(p[0],ya,p[1]),(r[0],yb,r[1]),(s[0],yb,s[1]),(q[0],ya,q[1])],m)
    a,c,d,e=g(.07,.07),g(.43,.285),g(.435,.29),g(.465,.32)
    strip(a,0,a,-.055);strip(a,-.055,c,-.055);strip(c,-.055,d,-.075);strip(d,-.075,e,-.070);strip(e,-.070,e,0)
def tower(b):
    c=CUT/2+PJ*-S2
    with b.at(c,c,0,-45):
        D=PJ+.75;w=2.79;z1=10.54;zt=11.86
        # plinth with the doorway left open
        for s in(-1,1):
            a,e=sorted((s*1.085,s*(HW+.15)));b.box(a,e,-.14,PJ+.2,0,ZB0,ST,'b')
            r=random.Random(5+s)
            for j in(0,1):
                x=a
                while x<e-.01:
                    q=x+r.uniform(.8,1.24);q=q if e-q>.5 else e if e-x<1.24 else x+(e-x)/2;ashlar(b,x+.004,q-.004,-.17+r.uniform(-.005,.005),-.139,j*.445+.006,(j+1)*.445-.004,r);x=q
                for i in range(1):b.box(s*(HW+.15),s*(HW+.18),-.17+.031,PJ-.05,j*.445+.006,(j+1)*.445-.004,ST)
            b.box(a-(0 if s>0 else .03),e+(.03 if s>0 else 0),-.20,PJ+.2,ZB0,ZB-.03,WH,'b');b.box(a-(0 if s>0 else .0),e,-.165,PJ+.2,ZB-.03,ZB,WH,'b')
            # brick pier: solid core, every course a wrapped block
            p,q=sorted((s*w,s*(HW-.045)));b.box(p,q,.045,D,ZB,z1,BR,'b')
            k=0
            while ZB+k*HC<z1-.02:
                b.box(*sorted((s*w,s*HW)),0,PJ+.1,ZB+k*HC+.014,min(ZB+(k+1)*HC-.018,z1),BR);k+=1
            # white capital zone with paired brackets
            b.box(*sorted((s*w,s*(HW-.02))),.02,D,z1,zt,WH,'b')
            b.sweep([(-HW+.02,D),(-HW+.02,.02),(-w,.02),(-w,.3)] if s<0 else [(w,.3),(w,.02),(HW-.02,.02),(HW-.02,D)],[(0,z1-.06),(.06,z1-.06),(.06,z1+.01),(.09,z1+.02),(.12,z1+.09),(.12,z1+.13),(.05,z1+.17),(.05,z1+.20),(0,z1+.22)],WH)
            b.sweep([(-HW+.02,D),(-HW+.02,.02),(-w,.02),(-w,.3)] if s<0 else [(w,.3),(w,.02),(HW-.02,.02),(HW-.02,D)],[(0,z1+.50),(.03,z1+.51),(.05,z1+.56),(.05,z1+.68),(0,z1+.70)],WH)
            # leaf-shaped iron tie plates at the outer edges
            for z in(5.75,10.05):b.push(Matrix.Translation((s*(HW+.06),-.03,z))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.0,-.02),(.15,-.02),(.165,.0),(.13,.02),(0,.021)],'white',9,smooth=False);b.pop()
        b.box(-1.75,1.75,-.85,.1,0,.155,ST,'b');b.box(-1.32,1.32,-.52,.1,0,.30,ST,'b');b.box(-1.085,1.085,-.17,.55,0,.305,ST,'b')
        # ---- ground floor, white
        do=basket(1.085,.305,3.50,.91);wo=[rect(-2.53,-1.73,1.95,3.65),rect(1.73,2.53,1.95,3.65)]
        wall(b,-w,w,.2,5.12,WH,[do,*wo],y=.0,rev=.50);do=basket(1.085,ZB,3.50,.91)
        for o in wo:window(b,o,.16,'xt_sash',1,1,.065,.05,.06);b.box(o[0][0]+.06,o[1][0]-.06,.155,.22,3.05,3.10,'xt_sash','n')
        surround(b,do,.045,-.075,0);band(b,do)
        for s in(-1,1):    # base blocks of the surround and its little shoulder
            b.box(*sorted((s*1.085,s*1.56)),-.10,0,ZB,1.52,WH,'n');b.box(*sorted((s*1.515,s*1.60)),-.10,0,3.18,3.26,WH,'n');b.box(*sorted((s*1.515,s*1.58)),-.092,0,3.26,3.32,WH,'n')
        b.xz([(-.13,4.34),(.13,4.34),(.20,4.98),(-.20,4.98)],-.17,0,WH);b.box(-.235,.235,-.21,0,4.98,5.05,WH,'n');b.xz([(-.085,4.44),(.085,4.44),(.13,4.90),(-.13,4.90)],-.185,-.17,WH)
        for s in(-1,1):
            c=s*2.13;lantern(b,c);emblem(b,c)
            for x in(c-.40,c+.40):b.box(x-.03,x+.03,-.025,0,1.95,3.83,WH,'n')
            mould(b,c-.52,c+.52,.09,[(0,1.80),(.03,1.82),(.05,1.89),(.05,1.94),(.03,1.955)],WH);b.box(c-.44,c+.44,-.045,0,1.62,1.80,WH,'n')
            for x in(c-.44,c+.22):b.box(x,x+.22,-.045,0,1.38,1.62,WH,'nt')
            vine(b,[(s*1.60,1.52),(s*1.60,3.18)],.008,0)
        door(b)
        # ---- balcony base: small cornice, framed band that breaks forward under the columns
        path=[(-w,.1),(-w,0),(-2.45,0),(-2.45,-.10),(-1.70,-.10),(-1.70,0),(1.70,0),(1.70,-.10),(2.45,-.10),(2.45,0),(w,0),(w,.1)]
        b.sweep(path,[(0,5.06),(.03,5.06),(.05,5.10),(.09,5.12),(.09,5.155),(.05,5.17),(.05,5.44),(.075,5.45),(.095,5.49),(.095,5.52),(0,5.54)],WH)
        b.box(-w,w,-.0,1.32,5.0,5.50,WH,'b')
        for s in(-1,1):b.box(*sorted((s*1.70,s*2.45)),-.10,.5,5.05,5.53,WH,'bn')
        for a,e,y in((-1.62,1.62,-.05),(-2.38,-1.77,-.15),(1.77,2.38,-.15),(-2.74,-2.52,-.05),(2.52,2.74,-.05)):   # incised frames
            for f in((a,e,5.205,5.22),(a,e,5.385,5.40),(a,a+.015,5.205,5.40),(e-.015,e,5.205,5.40)):b.box(f[0],f[1],y-.010,y,f[2],f[3],WH,'n')
        for s in(-1,1):b.box(*sorted((s*.45,s*1.35)),-.003,.02,5.555,5.59,'xt_dark','n')
        # ---- balustrade
        rp=[(-1.61,-.22),(.22,1.61)];b.xz(rect(-1.90,1.90,5.50,6.36),.05,.17,WH,[rect(a,e,5.76,6.30) for a,e in rp])
        for a,e in((-1.90,1.90),(-2.60,-2.25),(2.25,2.60)):
            b.box(a,e,.05,.17,5.50,6.36,WH,'b') if abs(a)>1.95 or a==2.25 or a==-2.6 else None
            b.sweep([(a,.20),(a,.02),(e,.02),(e,.20)],[(-.03,6.32),(.0,6.33),(.025,6.38),(.055,6.40),(.055,6.49),(.03,6.51),(-.09,6.51)],WH);b.box(a,e,.02,.21,6.34,6.505,WH)
        # ---- columns, pilasters, recess
        for s in(-1,1):
            u=s*2.07;y=.24
            b.box(u-.34,u+.34,y-.36,y+.34,5.50,5.80,WH,'b');b.lathe([(.325,5.80),(.335,5.83),(.335,5.88),(.30,5.91),(.275,5.92),(.265,5.95),(.255,5.99),(.256,6.8),(.250,7.6),(.238,8.4),(.222,9.17),(.222,9.20),(.245,9.215),(.25,9.24),(.245,9.265),(.222,9.28),(.222,9.42),(.24,9.44),(.29,9.51),(.30,9.54),(0,9.54)],WH,40,u,y)
            b.box(u-.32,u+.32,y-.32,y+.32,9.54,9.60,WH);b.box(u-.345,u+.345,y-.345,y+.345,9.60,9.68,WH)
            a,e=sorted((s*2.55,s*(w+.015)));b.box(a,e,-.03,1.32,5.50,9.68,WH,'')
            b.box(*sorted((s*2.52,s*(w+.03))),-.06,.4,5.50,5.80,WH);b.box(*sorted((s*2.535,s*(w+.025))),-.045,.38,5.80,5.86,WH)
            b.box(*sorted((s*2.535,s*(w+.025))),-.045,.40,9.20,9.25,WH);b.box(*sorted((s*2.51,s*(w+.03))),-.065,.42,9.50,9.60,WH);b.box(*sorted((s*2.48,s*(w+.03))),-.085,.44,9.60,9.68,WH)
        ops=[arch(-1.66,-.24,5.50,8.60,16,.40),arch(.24,1.66,5.50,8.60,16,.40)]
        with b.at(0,1.30,0):
            archwall(b,-2.56,0,5.50,9.70,WH,ops[0],.2);archwall(b,0,2.56,5.50,9.70,WH,ops[1],.2)
            for o in ops:
                surround(b,o,.035,-.05,0);q=off(o,.055);surround(b,q,.15,-.03,0);cx=(o[0][0]+o[1][0])/2
                b.xz([(cx-.075,8.98),(cx+.075,8.98),(cx+.105,9.32),(cx-.105,9.32)],-.085,0,WH);b.box(cx-.135,cx+.135,-.10,0,9.32,9.36,WH,'n');b.push(Matrix.Translation((cx,0,9.36))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.12,0),(.12,.06),(.10,.085),(0,.09)],WH,16,a0=0,a1=180);b.pop()
                french(b,o,.10,cx)
        b.box(-2.56,2.56,0,1.32,9.66,9.72,WH)
        # ---- entablature over the columns, tablet
        b.box(-w,w,.0,D,9.68,zt,WH,'')
        b.sweep([(-w,.1),(-w,0),(w,0),(w,.1)],[(0,9.68),(.02,9.68),(.02,9.75),(.045,9.755),(.045,9.84),(.075,9.86),(.095,9.90),(.095,9.93),(0,9.96)],WH)
        for f in((-w,w,9.99,10.02),(-w,w,10.71,10.74),(-w,-w+.03,10.02,10.71),(w-.03,w,10.02,10.71)):b.box(f[0],f[1],-.012,0,f[2],f[3],WH,'n')
        T=2.33;b.box(-T,T,-.035,0,10.045,10.685,'xt_slab','n')
        for i in range(5):
            x=-T+2*T*i/4
            for d in((-.05,.05) if 0<i<4 else (.06,) if i==0 else (-.06,)):
                for z in(10.09,10.64):boss(b,x+d,z,-.035,.013,.013,.008,'bronze',8,2)
            if 0<i<4:b.box(x-.002,x+.002,-.0362,-.03,10.045,10.685,'xt_dark','n')
        b.sweep([(-w,.1),(-w,0),(w,0),(w,.1)],[(0,10.75),(.03,10.76),(.03,10.785),(.0,10.79)],WH);n=62
        for i in range(n):x=-w+.02+(2*w-.04)*(i+.5)/n;b.box(x-.026,x+.026,-.055,0,10.80,10.885,WH,'nt')
        b.sweep([(-w,.1),(-w,0),(w,0),(w,.1)],[(0,10.885),(.075,10.885),(.075,10.92),(.09,10.93),(.09,10.955),(0,10.98)],WH)
        b.sweep([(-w,.1),(-w,0),(w,0),(w,.1)],[(0,11.10),(.02,11.11),(.02,11.13),(.045,11.14),(.045,11.17),(.07,11.19),(.07,11.25),(0,11.26)],WH)
        # ---- main cornice
        bk=PJ+.72;P=[(-HW+.02,bk),(-HW+.02,.02),(HW-.02,.02),(HW-.02,bk)]
        b.sweep(P,[(0,11.20),(.05,11.21),(.08,11.25),(.08,11.40),(.54,11.40),(.54,11.43),(.60,11.44),(.60,11.60),(.635,11.61),(.70,11.74),(.70,11.80),(.66,11.82),(0,11.88)],WH)
        L=2*HW+.9;n=round(L/.365)
        for i in range(n):
            x=-L/2+L*(i+.5)/n;b.box(x-.095,x+.095,-.45,-.05,11.29,11.40,WH,'nt');b.box(x-.08,x+.08,-.40,-.05,11.255,11.29,WH,'nt')
        for s in(-1,1):
            for i in range(6):
                y=.12+.365*i;b.box(*sorted((s*(HW+.05),s*(HW+.45))),y-.095,y+.095,11.29,11.40,WH,'t');b.box(*sorted((s*(HW+.05),s*(HW+.40))),y-.08,y+.08,11.255,11.29,WH,'t')
        # ---- parapet: fluted centre panel between two blocks
        z0=11.84;b.box(-2.75,2.75,.10,.42,z0,12.98,WH,'b');b.box(-2.75,2.75,.06,.44,12.98,13.05,WH);b.box(-2.75,2.75,.04,.10,z0,12.10,WH,'nb')
        for z in(12.16,12.78):b.box(-2.68,2.68,.065,.10,z,z+.03,WH,'n')
        for z in(12.21,12.74):b.box(-2.68,2.68,.08,.10,z,z+.02,WH,'n')
        for i in range(60):
            x=-2.45+4.9*(i+.5)/60
            if abs(x)>.24:b.box(x-.022,x+.022,.078,.10,12.25,12.72,WH,'n')
        b.box(-.19,.19,.055,.10,12.27,12.70,WH,'n');b.box(-.13,.13,.040,.055,12.33,12.64,WH,'n')
        for s in(-1,1):
            a,e=sorted((s*2.72,s*4.08));b.box(a,e,.05,1.15,z0,13.36,WH,'b');b.box(a-.0,e+.0,.03,1.17,13.36,13.42,WH);u=s*3.42
            b.xz([(u-.16,12.92),(u+.16,12.92),(u+.16,12.96),(u,13.12),(u-.0,12.96),(u-.16,12.96)] if 0 else rect(u-.17,u+.17,12.98,13.01),.02,.05,WH);b.xz([(u-.15,13.03),(u+.15,13.03),(u,13.17)],.025,.05,WH)
            for k in range(4):b.xz([(u-.05+.007*k,12.93-.11*k),(u,12.83-.11*k),(u+.05-.007*k,12.93-.11*k)],.028,.05,WH)
            a,e=sorted((s*3.72,s*4.06));b.box(a,e,1.15,bk+.2,z0,12.62,WH,'b')
def french(b,o,y,cx):
    """balcony windows: arched three-pane light over a pair of glazed leaves"""
    x0,x1=o[0][0],o[1][0];m='xt_sash';window(b,o,y,m,1,1,.075,.02,.08);zt=8.06;top=lambda x:8.60+.40-((x-cx)**2)*.40/.71**2-.075
    b.box(x0+.07,x1-.07,y-.02,y+.07,zt-.05,zt+.05,m,'n');b.box(x0+.07,x1-.07,y-.035,y+.02,zt+.03,zt+.055,m,'n')
    for i in(1,2):x=x0+.075+(x1-x0-.15)*i/3;b.box(x-.018,x+.018,y+.01,y+.07,zt+.04,top(x),m,'nt')
    b.box(cx-.075,cx+.075,y-.0,y+.06,5.5,zt-.04,m,'n');b.box(cx-.03,cx+.03,y-.022,y,5.5,zt-.05,m,'n')
    for a,e in((x0+.07,x0+.145),(x1-.145,x1-.07)):b.box(a,e,y+.005,y+.06,5.5,zt-.04,m,'n')
    for a,e in((x0+.145,cx-.075),(cx+.075,x1-.145)):
        b.box(a,e,y+.012,y+.06,7.22,7.25,m,'n');b.box(a,e,y+.005,y+.06,5.5,5.95,m,'n');z=zt-.05;n=8
        b.xz([(a,z),*[(a+(e-a)*i/n,z-.13+.10*math.sin(math.pi*i/n)) for i in range(n+1)],(e,z)],y+.005,y+.06,m)
        g=y+.055;k=5;s=1 if a<cx-.1 else -1;ed=a if s>0 else e
        for i in range(k):   # tied-back curtain
            f=lambda q,t:ed+s*(e-a)*(.62-.34*t)*q
            P=[(f(i/k,0),zt-.1),(f((i+1)/k,0),zt-.1),(f((i+1)/k,1),6.15),(f(i/k,1),6.15)];j=.004*(i%2)
            q=[(P[3][0],g-j,P[3][1]),(P[2][0],g-.004+j,P[2][1]),(P[1][0],g-.004+j,P[1][1]),(P[0][0],g-j,P[0][1])];b.face(q if s>0 else q[::-1],'xt_curtain')
# ---------- parapets and roofs ----------
def coping(b,P,y0,y1,m=WH):
    """thin slab following an open top line of (x,z) points"""
    for a,c in zip(P,P[1:]):
        h=.05;q=[(a[0],a[1]),(c[0],c[1]),(c[0],c[1]+h),(a[0],a[1]+h)]
        if abs(c[0]-a[0])<.01:continue
        b.xz(q,y0-.03,y1+.03,m)
def parapet(b,L,top,y0=.06,y1=.36,ribs=()):
    """upstand with a shaped top line [(x,z)…] left to right"""
    b.xz([(top[0][0],ZT-.02),(top[-1][0],ZT-.02),*top[::-1]],y0,y1,WH);coping(b,top,y0,y1);b.box(top[0][0],top[-1][0],y0-.04,y0,ZT-.02,ZT+.16,WH,'n')
    for r in ribs:b.box(r-.012,r+.012,y0-.012,y0,ZT+.16,min(z for x,z in top)-.12,WH,'n')
    b.box(top[0][0]+.05,top[-1][0]-.05,y0-.014,y0,min(z for x,z in top)-.12,min(z for x,z in top)-.09,WH,'n')
def hump(x0,x1,z0,z1,r=.18,n=5):
    """raised block with quarter-round shoulders"""
    h=z1-z0;return [(x0+r*(1-math.cos(math.pi/2*i/n)),z0+h*math.sin(math.pi/2*i/n)) for i in range(n+1)]+[(x1-r*(1-math.cos(math.pi/2*i/n)),z0+h*math.sin(math.pi/2*i/n)) for i in range(n,-1,-1)]
def ogee(x0,x1,z0,z1,n=10): return [(x0+(x1-x0)*i/n,z0+(z1-z0)*(.5-.5*math.cos(math.pi*i/n))) for i in range(n+1)]
def parapets(b):
    lo,hi=12.06,12.28
    side=lambda L:[(0.0,lo)]+hump(.0,1.02,lo,hi+.03)[0:]+hump(1.62,2.55,lo,hi-.02)+hump(L-1.0,L-.06,lo,hi+.12,.45)+[(L-.02,lo+.10)]
    L=PAV-CUT
    for p,a,mir in(((0,PAV),-90,0),((CUT,0),0,1),((W-PAV,0),0,0),((W,CUT),90,1)):
        with b.at(*p,0,a):
            t=side(L);t=[(L-x,z) for x,z in t][::-1] if mir else t;parapet(b,L,[q for i,q in enumerate(t) if i==0 or q[0]>t[i-1][0]+1e-4 or abs(q[1]-t[i-1][1])>1e-4],ribs=(1.3,2.0,2.8) if not mir else (L-1.3,L-2.0,L-2.8))
    ch=CUT/S2
    with b.at(0,CUT,0,-45):
        for a,e in((.02,ch/2-HW+.3),(ch/2+HW-.3,ch-.02)):parapet(b,ch,[(a,lo+.12),(e,lo+.12)],ribs=((a+e)/2,))
    for y0,y1,xx,rot in((37.4,NW,0,-90),(37.4,NW,12.05,90),(NE-7.5,NE,W,90),(NE-7.5,NE,96.04,-90)):   # end pavilions: raised centre with swept shoulders
        L=y1-y0
        with b.at(xx,y1 if rot<0 else y0,0,rot):
            parapet(b,L,[(.05,12.32),(2.0,12.32)]+ogee(2.0,2.75,12.32,12.62)[1:]+ogee(L-2.75,L-2.0,12.62,12.32)+[(L-.05,12.32)],ribs=(1.0,L/2-.9,L/2+.9,L-1.0))
    m=W/2
    with b.at(m-4.6,-.12,0,0):parapet(b,9.2,hump(.05,1.25,12.10,12.40)+ogee(1.6,2.5,12.10,12.55)+ogee(6.7,7.6,12.55,12.10)+hump(7.95,9.15,12.10,12.40),ribs=(1.42,3.2,6.0,7.78))
    with b.at(m+4.6,12.9,0,180):parapet(b,9.2,[(.05,12.1),(9.15,12.1)])
OV=.47
def longroofs(b):
    """main roofs: planes between eave and ridge, cut where wings meet and where the corner blocks stand"""
    z0=ZT+.01
    def plane(poly,ax,e,s,run,rid):  # poly in plan, height from distance to the eave line
        k=(rid-z0)/(run+OV);return [(x,y,z0+k*((x-e if ax=='x' else y-e)*s+OV)) for x,y in poly]
    rw,rs=6.03,6.45;xe=W-rw;C0,C1=CUT+1.0,CUT+2.85
    def add(poly,ax,e,s,run):
        # beside a parapet the tiles stop behind it; elsewhere they run out to the gutter
        i=0 if ax=='x' else 1;cuts=[]
        if e in(STEP,W-STEP) and ax=='x':N_=37.4 if e==STEP else NE-7.5;cuts=[(-9,PAV,1),(PAV,N_,0),(N_,99,1)]
        elif e==STEP:cuts=[(-9,PAV,1),(PAV,W/2-4.6,0),(W/2-4.6,W/2+4.6,1),(W/2+4.6,W-PAV,0),(W-PAV,199,1)]
        for a,c,pav in cuts or [(-9,199,0)]:
            q=clip(clip(poly,*((0,1) if i==0 else (1,0)),a),*((0,-1) if i==0 else (-1,0)),-c)
            if pav:q=clip(q,*((s,0) if i==0 else (0,s)),(e+s*.12)*s)
            if len(q)>2 and area(q)>1e-3:tiles(b,plane(q,ax,e,s,run,ZR))
    o=OV;far=6.95
    def beside(p,side):
        """cut the corner blocks out of a slope: behind them everything stays, next to them only the strip outside their side walls"""
        sm=lambda q,e,v:clip(q,-1 if e else 1,1,v-(W if e else 0));ns=lambda q,e,v:clip(q,1 if e else -1,-1,-v+(W if e else 0))   # X+y >= v, X+y <= v with X measured from that corner
        def one(q,e):
            mid=ns(sm(q,e,C0),e,C1);sg=-1 if side!='s' else 1   # south slope: X-y>=far, wings: y-X>=far
            if len(mid)>2:mid=clip(mid,sg*(-1 if e else 1),-sg,far-sg*(W if e else 0))
            return [r for r in(sm(q,e,C1),mid) if len(r)>2]
        L=one(p,side=='e')
        if side=='s':L=[r for q in L for r in one(q,1)]
        return L
    [add(q,'x',STEP,1,rw-STEP) for q in beside([(STEP-o,38.6),(rw,38.6),(rw,rs),(STEP-o,-o+STEP)],'w')];add([(rw,38.6),(12.05+o,38.6),(12.05+o,12.9+o),(rw,rs)],'x',12.05,-1,12.05-rw)
    [add(q,'x',W-STEP,-1,rw-STEP) for q in beside([(W-STEP+o,NE-6.4),(xe,NE-6.4),(xe,rs),(W-STEP+o,-o+STEP)],'e')];add([(xe,NE-6.4),(96.04-o,NE-6.4),(96.04-o,12.9+o),(xe,rs)],'x',96.04,1,xe-96.04)
    [add(q,'y',STEP,1,rs-STEP) for q in beside([(STEP-o,STEP-o),(W-STEP+o,STEP-o),(xe,rs),(rw,rs)],'s')];add([(rw,rs),(xe,rs),(96.04-o,12.9+o),(12.05+o,12.9+o)],'y',12.9,-1,12.9-rs)
    for p,q in(((rw,10),(rw,39)),((xe,10),(xe,NE-6.4)),((10,rs),(W/2-3.0,rs)),((W/2+3,rs),(W-10,rs))):capline(b,(*p,ZR+.05),(*q,ZR+.05))
    k=(ZR-z0)/(rw-STEP+OV)
    for y in(30.1,21.3):dormer(b,1.75,y,z0+k*(1.75-STEP+OV)+.02,-90,k)
    dormer(b,10.2,30.2,z0+k*(12.05-10.2+OV)+.02,90,k)
    for y in(31.2,23.3):dormer(b,W-1.75,y,z0+k*(1.75-STEP+OV)+.02,90,k)
    ks=(ZR-z0)/(rs-STEP+OV)
    for x in(16.8,24.7,39.5,W-39.5,W-24.7,W-16.8):dormer(b,x,1.85,z0+ks*(1.85-STEP+OV)+.02,0,ks)
    for x,y in((34.1,9.0),(74.4,9.0),(50.0,9.0),(59.0,9.0)):
        b.box(x-.32,x+.32,y-.32,y+.32,12.4,14.6,BR,'b');b.box(x-.38,x+.38,y-.38,y+.38,14.6,14.72,WH);b.box(x-.2,x+.2,y-.2,y+.2,14.72,14.95,'xt_dark','b')
    # guttering line at the eaves
def roofs(b):
    longroofs(b)
    mansard(b,(.30,11.75,37.55,NW+.35),(2.2,9.85,39.35,43.3),ZT,15.35);mansard(b,(96.34,W-.30,NE-7.35,NE+.35),(98.24,W-2.2,NE-5.6,NE-1.65),ZT,15.35)
    m=W/2;mansard(b,(m-4.35,m+4.35,.22,12.6),(m-2.3,m+2.3,2.2,10.7),ZT,15.25)
    # corner blocks behind the chamfers, on the diagonal axis
    for sx,x0,a in((1,0,-45),(-1,W,45)):
        c=CUT/2
        with b.at(x0+sx*c,c,0,a):   # y runs inwards along the diagonal, 0 = chamfer wall
            mansard(b,(-5.7,5.7,.42,11.0),(-4.45,4.45,2.05,9.2),ZT,14.75,wave=True,crest=(0 if sx>0 else 1,1,0,1))
            hw,e,r=4.3,19.0,14.70;z=ZT+.3;y0=6.0;f=(r-z)/hw
            tiles(b,[(-hw,y0,z),(-hw,e,z),(0,e-hw,r),(0,y0,r)][::-1]);tiles(b,[(hw,y0,z),(hw,e,z),(0,e-hw,r),(0,y0,r)]);tiles(b,[(hw,e,z),(-hw,e,z),(0,e-hw,r)])
            for p,q in(((0,9.3,r+.05),(0,e-hw,r+.05)),((0,e-hw,r+.05),(-hw,e,z+.05)),((0,e-hw,r+.05),(hw,e,z+.05))):capline(b,p,q)
            b.box(-hw,hw,y0,e,ZT-.05,z,WH,'tbs')
    # tower roof
    c=CUT/2-PJ*S2
    with b.at(c,c,0,-45):
        zb,zt=12.55,15.13;bs=(-3.02,3.02,.44,5.9);tp=(-2.16,2.16,1.72,5.0)
        b.box(-3.0,3.0,.46,5.8,11.6,zb,'xt_deck','bt');mansard(b,bs,tp,zb,zt,True,(0,0,0,0),.38,False)
        x0,x1,y0,y1=tp[0]-.20,tp[1]+.20,tp[2]-.20,tp[3]+.20;z=zt+.06;cy=(y0+y1)/2;A=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];p,q=(-.35,cy,16.40),(.35,cy,16.40)
        for f in([A[0],A[1],q,p],[A[1],A[2],q],[A[2],A[3],p,q],[A[3],A[0],p]):tiles(b,f,True)
        b.fill([(x,y,z-.03) for x,y,_ in A][::-1],'xt_red');b.sweep([v[:2] for v in A],[(-.02,-.03),(0,-.03),(0,.05)],TI,True,z)
        for v in A:capline(b,(v[0],v[1],z+.07),(p if v[0]<0 else q),.095)
        capline(b,p,q,.11)
        for v in A:b.ball(.13,v[0],v[1],z+.10,TI,8)
        # big red dormer
        dz=13.18;k=(zt-zb)/(tp[2]-bs[2]);dy=bs[2]+(dz-zb)/k
        with b.at(0,dy-.10,dz):
            o=arch(-.80,.80,-.1,.32,20,.80);i=arch(-.42,.42,.22,.32,14,.42);b.xz(o,-.02,.40,'xt_red',[i]);q=arch(-.80,.80,.30,.32,20,.80);qi=arch(-.56,.56,.30,.32,20,.56)
            b.xz([*q[1:],(-.80,.32),*qi[2:][::-1]] if 0 else q,-.0,.40,'xt_red');surround(b,arch(-.60,.60,.2,.32,20,.60),.20,-.07,0,'xt_red');surround(b,i,.05,-.09,0,'xt_red');b.box(-.86,.86,-.12,0,.12,.21,'xt_red')
            b.face([(x,-.004,z) for x,z in i],'xt_dark')
            for j in range(6):
                zz=.25+j*.075;hw=(.42**2-max(0,zz-.32)**2)**.5-.02;b.face([(-hw,-.05,zz),(hw,-.05,zz),(hw,-.012,zz+.055),(-hw,-.012,zz+.055)],'wood_dark')
            for s in(-1,1):b.box(*sorted((s*.80,s*.93)),.10,.42,-.1,.50,WH)
        b.tube((0,cy,16.4),(0,cy,21.35),.075,'xt_flag',10,.042);b.ball(.14,0,cy,21.45,'xt_flag',12);b.lathe([(.20,16.50),(.20,16.62),(.09,16.72)],'xt_red',10,0,cy)
PLAIN['xt_top']=((.17,.085,.065),.85,0);PLAIN['xt_slab']=((.60,.62,.64),.45,0);PLAIN['xt_flag']=((.045,.05,.055),.5,.2)
def sebay(b):
    """south-east corner: a plainer projecting bay with its own parapet (seen only on the satellite picture; the front is inferred)"""
    ch=CUT/S2;w=3.6;p=.95
    with b.at(W-CUT/2+p*S2,CUT/2-p*S2,0,45):
        ops=[(-2.0,1.2,''),(0,1.2,'u'),(2.0,1.2,'')]
        for x0,x1,r,t in((-w,w,0,0),):
            with b.at(-w,0,0,0):
                L=2*w;do=basket(.95,.40,3.05,.75);do=[(x+w,z) for x,z in do];brickwall(b,L,[(c+w,a,k) for c,a,k in ops],z0=.40,extra=[do])
                for a,e in((0,.9),(L-.9,L)):rust(b,a,e,ZB,ZC);bracket(b,(a+e)/2,.45)
                stones(b,L,.13,.13,seed=3,gaps=[(w-.95,w+.95)])
                for (x,z),(u,v) in zip(do[1:],do[2:]+do[:1]):b.face([(x,0,z),(u,0,v),(u,.4,v),(x,.4,z)],WH)
                with b.at(w,0,0):
                    o=[(-.95,ZB)]+[(.95,ZB)]+[(x-w,z) for x,z in do[2:]];surround(b,o,.24,-.07,0);surround(b,off(o,.24),.05,-.10,0);b.xz([(-.12,3.72),(.12,3.72),(.17,4.2),(-.17,4.2)],-.15,0,WH)
                    leafdoor(b,-.95,.95,.42,3.0,.30);f=[(-.95,3.0),(.95,3.0)]+[(x-w,z) for x,z in do[2:]];window(b,f,.30,'xt_sash',4,1);b.box(-.95,.95,-.13,.32,0,.42,ST,'nb');b.box(-1.3,1.3,-.5,0,0,.28,ST,'nb');b.box(-1.6,1.6,-.86,0,0,.14,ST,'nb')
        for s in(-1,1):   # returns
            with b.at(s*w,p if s<0 else 0,0,-90 if s<0 else 90):brickwall(b,p,[]);rust(b,0,p,ZB,ZC);stones(b,p,0,0,seed=4)
        P=[(-w,p),(-w,0),(w,0),(w,p)];ZA=ZC
        b.sweep(P,[(0,ZB0-.01),(.155,ZB0-.01),(.155,ZB-.05),(.12,ZB-.015),(0,ZB)],WH) if 0 else None
        for q in([(-w,p),(-w,0),(-1.24,0)],[(1.24,0),(w,0),(w,p)]):b.sweep(q,[(0,ZB0-.01),(.155,ZB0-.01),(.155,ZB-.05),(.12,ZB-.015),(0,ZB)],WH)
        b.sweep(P,[(0,5.30),(.06,5.32),(.075,5.42),(.03,5.425),(.03,5.455),(.09,5.46),(.115,5.51),(.115,5.565),(0,5.60)],'xt_zinc')
        b.sweep(P,[(0,ZC-.02),(.05,ZC-.02),(.05,ZC+.06),(.075,ZC+.065),(.075,ZC+.135),(.13,ZC+.20),(.13,ZC+.235),(.06,ZC+.25),(.06,ZC+.60),(.10,ZC+.66),(.10,ZC+.83),(.36,ZC+.83),(.36,ZC+.87),(.40,ZC+.88),(.40,ZC+1.02),(.50,ZC+1.13),(.50,ZT+.02),(0,ZT+.02)],WH)
        n=round(2*w/.335)
        for i in range(n):x=-w+2*w*(i+.5)/n;b.box(x-.085,x+.085,-.33,-.10,ZC+.66,ZC+.83,WH,'nt')
        b.box(-w,w,0,p+.6,ZT-.1,ZT+.01,'xt_deck','b')
        with b.at(-w,0,0):parapet(b,2*w,hump(.0,1.2,12.10,12.55)+ogee(1.9,2.8,12.10,12.70)+ogee(2*w-2.8,2*w-1.9,12.70,12.10)+hump(2*w-1.2,2*w,12.10,12.55),ribs=(1.5,2*w-1.5))
        for s in(-1,1):b.box(*sorted((s*(w-.36),s*(w-.06))),.3,p+.3,ZT,12.15,WH,'b')
    with b.at(W-CUT,0,0,45):
        L=ch
        for a,e in((.02,L/2-w+.2),(L/2+w-.2,L-.02)):parapet(b,L,[(a,12.18),(e,12.18)])
def tongfang():
    """同方部: one tall storey, tiled gable roof, small entrance gable to the south. Plan and roof from OSM / satellite; elevations inferred"""
    b=B('tongfang');X0,X1,XA,Y0,Y1=13.92,36.4,41.53,40.73,56.6;ZE=4.75;ZG=8.55;my=(Y0+Y1)/2
    def side(L,cs,door=None,z1=ZE):
        ops=[];dr=[]
        for c in cs:ops.append(arch(c-.62,c+.62,1.25,3.05,14,.34))
        if door is not None:dr=[arch(door-.8,door+.8,.36,2.75,14,.45)]
        b.fill([(x,0,z) for x,z in rect(0,L,0,z1)],BR,[[(x,0,z) for x,z in o] for o in ops+dr])
        for o in ops+dr:
            for (x,z),(u,v) in zip(o,o[1:]+o[:1]):b.face([(x,0,z),(u,0,v),(u,.28,v),(x,.28,z)],BR)
        for o in ops:
            window(b,o,.18,'xt_sash',2,4,.075,.03,.07,rail=(3,));surround(b,o,.24,-.03,0,BR);c=(o[0][0]+o[1][0])/2;b.box(c-.10,c+.10,-.07,0,3.36,3.72,WH,'n');mould(b,c-.72,c+.72,.07,[(0,1.12),(.03,1.15),(.04,1.22),(.0,1.25)],WH)
        for o in dr:c=door;leafdoor(b,c-.8,c+.8,.36,2.55,.22);window(b,[(c-.8,2.55),(c+.8,2.55)]+o[2:],.22,'xt_sash',3,1);surround(b,o,.26,-.05,0,WH);b.box(c-.12,c+.12,-.10,0,3.15,3.6,WH,'n');b.box(c-1.1,c+1.1,-.75,0,0,.18,ST,'nb');b.box(c-.9,c+.9,-.4,.24,0,.36,ST,'nb')
    def piers(L,cs):
        for c in cs:b.box(c-.24,c+.24,-.10,0,.7,ZE-.35,BR,'n');b.box(c-.29,c+.29,-.14,0,ZE-.47,ZE-.35,WH,'n')
    L=X1-X0;D=Y1-Y0;n=8;g=(L-1.2)/n;cs=[.6+g*(i+.5) for i in range(n)];pc=[.28]+[.6+g*i for i in range(1,n)]+[L-.28]
    pj=1.3;pw=2.3;m=L/2
    with b.at(X0,Y0):side(L,[c for c in cs if abs(c-m)>pw]);piers(L,[p for p in pc if abs(p-m)>pw])
    with b.at(X0+m-pw,Y0-pj):   # entrance gable
        side(2*pw,[],pw,3.9);b.xz([(0,3.9),(2*pw,3.9),(pw,5.75)],0,.3,BR);b.push(Matrix.Translation((pw,0,4.55))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.40,0),(.40,.05),(.30,.05),(.30,.02),(0,.02)],WH,24);b.pop()
        for s in(-1,1):
            P=[(pw+s*(pw+.32),3.72),(pw,5.92)] if s<0 else [(pw,5.92),(pw+s*(pw+.32),3.72)];b.xz([P[0],P[1],(P[1][0],P[1][1]+.18),(P[0][0],P[0][1]+.18)],-.22,.10,WH)
            x=0 if s<0 else 2*pw;with_=b.at(x,pj if s<0 else 0,0,-90 if s<0 else 90)
            with with_:b.face([(0,0,0),(pj,0,0),(pj,0,3.9),(0,0,3.9)],BR)
            e=pw+s*(pw+.34);tiles(b,[(e,-.22,3.86),(e,4.2,3.86),(pw,4.2,6.08),(pw,-.22,6.08)])
        capline(b,(pw,-.25,6.12),(pw,4.2,6.12),.10)
    with b.at(XA,Y1,0,180):side(XA-X0,[.95,3.6]+[XA-X1+c for c in cs]);piers(XA-X0,[XA-X1+p for p in pc])
    with b.at(X0,Y1,0,-90):
        side(D,[2.4,5.2,D/2,D-5.2,D-2.4]);piers(D,(.28,D-.28));b.xz([(0,ZE),(D,ZE),(D/2,ZG+.0)],0,.3,BR,[ellipse(D/2,6.55,.55,.55)]);b.face([(x,.15,z) for x,z in ellipse(D/2,6.55,.55,.55)],'glass')
        for k in range(4):a=math.pi/4*k;b.tube((D/2-.55*math.cos(a),.12,6.55-.55*math.sin(a)),(D/2+.55*math.cos(a),.12,6.55+.55*math.sin(a)),.02,'xt_sash',4)
        vine(b,[*ellipse(D/2,6.55,.66,.66),ellipse(D/2,6.55,.66,.66)[0]],.09,0,WH,dep=.6)
    with b.at(X1,Y0,0,90):b.xz([(0,3.8),(D,3.8),(D,ZE),(D/2,ZG),(0,ZE)],0,.3,BR)
    with b.at(XA,Y0,0,90):side(D,[2.4,5.2,D-5.2,D-2.4],D/2,4.35)     # flat-roofed east part
    with b.at(X1,Y0):side(XA-X1,[2.55],None,4.35)
    b.face([(X1,Y0,4.3),(XA,Y0,4.3),(XA,Y1,4.3),(X1,Y1,4.3)],'xt_deck');P=[(X1,Y0),(XA,Y0),(XA,Y1),(X1,Y1)]
    b.sweep(P,[(0,3.80),(.05,3.82),(.12,3.95),(.30,3.98),(.30,4.12),(.0,4.16)],WH);b.sweep(P,[(0,4.16),(.02,4.16),(.02,4.75),(.08,4.76),(.08,4.86),(-.32,4.86),(-.32,4.3)],WH)
    Q=[(X0,Y1),(X0,Y0),(X0+m-pw,Y0)],[(X0+m+pw,Y0),(XA,Y0),(XA,my-.8)],[(XA,my+.8),(XA,Y1),(X0,Y1)]
    for q in Q:b.sweep(q,[(0,0),(.12,0),(.12,.55),(.15,.56),(.15,.66),(.06,.72),(0,.74)],ST)
    for q in([(X0,Y0),(X1,Y0)],[(X1,Y1),(X0,Y1)]):b.sweep(q,[(0,ZE-.42),(.04,ZE-.41),(.08,ZE-.30),(.14,ZE-.27),(.14,ZE-.20),(.42,ZE-.18),(.42,ZE-.05),(0,ZE)],WH)
    k=(ZG+.12-ZE)/(D/2);e=.55;z0=ZE+.1-k*e;xa,xb=X0-.42,X1+.32
    tiles(b,[(xa,Y0-e,z0),(xb,Y0-e,z0),(xb,my,ZG+.22),(xa,my,ZG+.22)]);tiles(b,[(xb,Y1+e,z0),(xa,Y1+e,z0),(xa,my,ZG+.22),(xb,my,ZG+.22)])
    for y,s in((Y0-e,1),(Y1+e,-1)):q=[(xa,y,z0-.03),(xb,y,z0-.03),(xb,my,ZG+.10),(xa,my,ZG+.10)];b.face(q if s<0 else q[::-1],'wood_eave');q=[(xa,y,z0-.03),(xb,y,z0-.03),(xb,y,z0+.03),(xa,y,z0+.03)];b.face(q if s>0 else q[::-1],'xt_red')
    for x,rot,y in((xa,-90,Y1),(xb,90,Y0)):   # verge boards close the roof edge
        with b.at(x,y,0,rot):
            for p,q,u,v in((-e,D/2,z0,ZG+.22),(D/2,D+e,ZG+.22,z0)):b.xz([(p,u-.24),(q,v-.24),(q,v+.055),(p,u+.055)],-.03,.05,WH)
    capline(b,(xa,my,ZG+.27),(xb,my,ZG+.27),.13);dormer(b,X0+m,Y0+2.9,z0+k*(2.9+e)+.02,0,k,.75,.86)
    return b.build()
def tablet():
    c=CUT/2-PJ*S2;w,h=4.60,4.60*672/5310;zc=10.365;y=-.0385;me=bpy.data.meshes.new('xuetang_tablet');me.from_pydata([(-w/2,y,zc-h/2),(w/2,y,zc-h/2),(w/2,y,zc+h/2),(-w/2,y,zc+h/2)],[],[(0,1,2,3)]);uv=me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);me.materials.append(ins_mat());o=bpy.data.objects.new('xuetang_tablet',me);bpy.context.collection.objects.link(o);o.location=(c,c,0);o.rotation_euler.z=math.radians(-45);return o
def build():
    rnd.seed(7);b=B('xuetang');walls(b);tower(b);sebay(b);parapets(b);r=B('xuetang_roof');roofs(r)
    from thin import thin;from b_tongfang import tongfang as tongfang_;return thin([b.build(),r.build(),tablet(),tongfang_()])      # 同方部 rebuilt from photos in b_tongfang.py; the function above is the old guess
