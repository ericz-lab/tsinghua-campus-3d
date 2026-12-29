"""Tsinghua old library: 1919 south wings (Murphy) + 1931 corner block and west/north wings (Yang Tingbao).
Local frame: PLACE. The corner block is symmetric about local x = CX (its facade is the plane y=0); the wings are written in world
coordinates (OSM wall lines) and pushed into the local frame. Dimensions were solved from lib00/lib15/lib19 with a joint camera fit."""
import random
from kit import *
PLACE=(65.7,114.0,-43.3)
CX=-3.8
BR='orangebrick';ST='granite';WS='stucco'
PLAIN.update(lib_steel=((.40,.40,.37),.45,.05),lib_soffit=((.105,.078,.055),.7,0),lib_bracket=((.20,.155,.11),.7,0),lib_tip=((.47,.44,.37),.65,0),lib_crown=((.44,.40,.32),.6,0),
  lib_gutter=((.15,.045,.032),.45,0),lib_zinc=((.30,.32,.33),.42,.35),lib_green=((.010,.090,.046),.25,0),lib_red=((.27,.045,.03),.35,0),lib_flat=((.12,.12,.115),.9,0),lib_door=((.050,.026,.018),.38,0),
  lib_pale=((.115,.112,.10),.16,0),lib_mortar=((.36,.31,.25),.9,0),lib_brass=((.35,.25,.10),.35,.8),lib_white=((.60,.58,.53),.7,0))
R=random.Random(1931)
_a=math.radians(-PLACE[2]);_c,_s=math.cos(_a),math.sin(_a)
def loc(p):
    x,y=p[0]-PLACE[0],p[1]-PLACE[1];return (x*_c-y*_s,x*_s+y*_c)
MW=(Matrix.Translation((PLACE[0],PLACE[1],0))@Matrix.Rotation(math.radians(PLACE[2]),4,'Z')).inverted()
# ---- corner block plan (u = x-CX) ----
UI,UF,UB,TP=5.55,7.20,9.35,1.75          # tower: inner corner on the facade, front face from UF to UB, projection
DB=16.6;HW=9.35                          # depth and half width of the tall block
JL=2.02                                  # length of the towers' outer face before it meets the wing
JW=(55.01,123.98);JE=(70.73,109.17)      # where the wings' front walls meet the towers (world)
LV=(-.735,.678);EV=(.687,.727)           # directions of the outer walls behind the west / east tower
WIN=[(2.76,4.76),(6.26,8.18),(9.44,11.44)]
# ---- wings (world) ----
WL=dict(a=((-5.36,135.4),(-4.26,120.0)),b=((-4.26,120.0),(17.49,121.42)),c=((17.49,121.42),(17.67,117.69)),d=((17.67,117.69),(35.49,118.73)),e=((35.49,118.73),(35.21,122.77)),f=((35.21,122.77),JW),
 g=((16.61,137.23),(-5.36,135.4)),h=((15.12,162.86),(16.61,137.23)),i=((33.73,138.66),(31.75,165.63)),j=((31.75,165.63),(30.75,179.68)),k=((30.75,179.68),(-42.58,174.36)),l=((-42.16,160.13),(15.12,162.86)),m=((54.7,140.41),(33.73,138.66)),
 n=((-42.58,174.36),(-42.16,160.13)),
 s1=(JE,(71.45,92.17)),s2=((71.45,92.17),(67.56,91.91)),s3=((67.56,91.91),(68.58,75.32)),s4=((68.58,75.32),(72.36,75.45)),s5=((72.36,75.45),(74.09,53.07)),s6=((74.09,53.07),(89.29,53.79)),s7=((89.29,53.79),(88.23,76.01)),s8=((88.23,76.01),(99.3,76.4)),
 t1=((97.9,93.95),(84.35,93.04)),t2=((84.35,93.04),(83.13,110.2)))
SP=4.67
ARCH=dict(a=[7.72],b=[2.87+SP*i for i in range(4)],d=[8.92-SP,8.92,8.92+SP],f=[19.84-2.16-SP*i for i in range(3,-1,-1)],g=[3.0+SP*i for i in range(4)],h=[4.1+4.37*i for i in range(5)],i=[4.0+4.7*i for i in range(5)],j=[7.05],
 k=[3.6+4.72*i for i in range(15)],l=[4.0+4.7*i for i in range(12)],m=[3.8+4.6*i for i in range(4)],s1=[2.2+4.2*i for i in range(4)],s3=[4.1,8.5,12.9],s5=[3.0+4.0*i for i in range(5)],s6=[3.6,7.6,11.6],s7=[3.1+4.0*i for i in range(5)],s8=[3.6,8.0],t1=[3.4,7.6],t2=[4.6,8.9,13.2])
LOW={'g','h','i','j','k','l','m','n','s7','s8','t1','t2'}
AW,AS,AT,GW=1.10,6.64,7.74,.63
def _len(w):return math.dist(*WL[w])
def _ang(w):p,q=WL[w];return math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
# ================= small tools =================
_B=B
class B(_B):
    def sweep(s,path,prof,m,closed=False,z=0):
        """kit sweep with the end caps always facing out"""
        i0=len(s.f);super().sweep(path,prof,m,closed,z)
        if closed:return
        P=[V((*p[:2],0)) for p in path];k=i0+(len(P)-1)*sum(math.hypot(b[0]-a[0],b[1]-a[1])>=1e-6 for a,b in zip(prof,prof[1:]));R3=s.M[-1].to_3x3();t0,t1=R3@(P[0]-P[1]),R3@(P[-1]-P[-2]);e0=s.M[-1]@P[0]
        for i in range(k,len(s.f)):
            q=[V(s.v[j]) for j in s.f[i]];n=(q[1]-q[0]).cross(q[2]-q[0]);c=(q[0]+q[1]+q[2])/3-e0;d=t0 if abs(c.dot(t0.normalized()))<abs(((q[0]+q[1]+q[2])/3-s.M[-1]@P[-1]).dot(t1.normalized())) else t1
            if n.dot(d)<0:s.f[i]=s.f[i][::-1];s.uv[i]=s.uv[i][::-1]
def brick_uv(k=None):
    """uv rectangle of one random stretcher inside the brick texture"""
    rows=30 if BR=='orangebrick' else 32;r=R.randrange(rows);c=R.randrange(1,8);o=.5*(r%2);u0=(c-o+.05)/8;u1=(c-o+.95)/8;v0=1-(r+.86)/rows;v1=1-(r+.14)/rows
    return u0,u1,v0,v1
def bq(b,q,y,d,uvlong='v',m=None):
    """one brick: quad q=[(x,z)*4] CCW seen from the front (first edge = short bottom edge), front at y, sides going back d"""
    u0,u1,v0,v1=brick_uv();uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)]
    P=[(x,y,z) for x,z in q];b.face(P,m or BR,uv)
    for i in range(4):
        a,c=q[i],q[(i+1)%4];b.face([(a[0],y+d,a[1]),(c[0],y+d,c[1]),(c[0],y,c[1]),(a[0],y,a[1])],m or BR,[(u0,v0),(u1,v0),(u1,v0+.004),(u0,v0+.004)])
def soldier(b,x0,x1,z0,z1,y=-.03,yb=0,w=.076,g=.009):
    """course of bricks on end"""
    b.box(x0,x1,y+.007,yb,z0,z1,'lib_mortar','n');n=max(1,round((x1-x0)/w));w=(x1-x0)/n
    for i in range(n):
        a,c=x0+i*w+g/2,x0+(i+1)*w-g/2;e=R.uniform(-.0015,.0015);bq(b,[(a,z0+.004),(c,z0+.004),(c,z1-.004),(a,z1-.004)],y+e,.007)
def ring(b,cx,zs,r0,r1,y=-.009,a0=0,a1=180,w=.076,g=.010,stilt=None):
    """voussoirs of one brick ring; stilt: z where straight legs start"""
    n=round(math.radians(a1-a0)*(r0+r1)/2/w)
    N=n;pts=lambda r,t:(cx+r*math.cos(t),zs+r*math.sin(t))
    for i in range(N):
        t0,t1=[math.radians(a0+(a1-a0)*k/N) for k in(i,i+1)];mo=[pts(r0,t0),pts(r1,t0),pts(r1,t1),pts(r0,t1)];b.face([(x,y+.006,z) for x,z in mo],'lib_mortar')
        h0,h1=g/2/r0,g/2/r1;bq(b,[pts(r0,t1-h0),pts(r0,t0+h0),pts(r1,t0+h1),pts(r1,t1-h1)],y,.006)
        if y+.006<-.001:
            for r,s in((r1,1),(r0,-1)):
                p,q=pts(r,t0),pts(r,t1);f=[(p[0],y+.006,p[1]),(p[0],0,p[1]),(q[0],0,q[1]),(q[0],y+.006,q[1])];b.face(f if s>0 else f[::-1],BR)
    if stilt is not None:
        k=max(1,round((zs-stilt)/w));h=(zs-stilt)/k
        for s in(-1,1):
            xa,xb=sorted((cx+s*r0,cx+s*r1));b.box(xa,xb,y+.006,0,stilt,zs,'lib_mortar','n')
            for i in range(k):
                za,zb=stilt+i*h+g/2,stilt+(i+1)*h-g/2;u0,u1,v0,v1=brick_uv();bq2=[(xa+.003,y,za),(xb-.003,y,za),(xb-.003,y,zb),(xa+.003,y,zb)];b.face(bq2,BR,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
                b.box(xa+.003,xb-.003,y,y+.006,za,zb,BR,'sn')
def clip(P,x0,x1,z0,z1):
    for ax,lim,sg in((0,x0,1),(0,x1,-1),(1,z0,1),(1,z1,-1)):
        O=[]
        for i in range(len(P)):
            a,c=P[i-1],P[i];ia=(a[ax]-lim)*sg>=0;ic=(c[ax]-lim)*sg>=0
            if ia!=ic:
                t=(lim-a[ax])/(c[ax]-a[ax]);O.append((a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t))
            if ic:O.append(c)
        P=O
        if not P:return P
    return P
def sash(b,out,y,xs,zs,subs=1,fm='lib_steel',fw=.05,hv=.05,lt=.02,dep=.06,pale=0,heavyz=(),detail=True):
    """steel window: xs/zs boundaries of the main lights (including the ends), subs: panes in each light, every pane a little out of true"""
    x0,x1,z0,z1=xs[0],xs[-1],zs[0],zs[-1];cx,cz=(x0+x1)/2,(z0+z1)/2;sx=1-2*fw/(x1-x0);sz=1-2*fw/(z1-z0);inn=[(cx+(x-cx)*sx,cz+(z-cz)*sz) for x,z in out]
    b.fill([(x,y,z) for x,z in out],fm,[[(x,y,z) for x,z in inn]])
    for i in range(len(inn)):
        p,q=inn[i],inn[(i+1)%len(inn)];b.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y+dep,q[1]),(p[0],y+dep,p[1])],fm)
    def span(ax,v):
        L=[]
        for i in range(len(inn)):
            p,q=inn[i],inn[(i+1)%len(inn)];a,c=p[ax],q[ax]
            if min(a,c)-1e-9<=v<=max(a,c)+1e-9 and abs(a-c)>1e-9:L.append(p[1-ax]+(q[1-ax]-p[1-ax])*(v-a)/(c-a))
        return (min(L),max(L)) if L else None
    if isinstance(subs,int):subs=[subs]*(len(xs)-1)
    V_=[]
    for i in range(len(xs)-1):
        for k in range(subs[i]):V_.append((xs[i]+(xs[i+1]-xs[i])*k/subs[i],k==0))
    V_=V_[1:]
    for x,h in V_:
        s=span(0,x)
        if s:w=(hv if h else lt)/2;b.box(x-w,x+w,y+(.0 if h else .018),y+dep,s[0]-.01,s[1]+.012,fm,'nb')
    for j,z in enumerate(zs[1:-1],1):
        s=span(1,z)
        if s:h=j in heavyz;w=(hv if h else lt*1.4)/2;b.box(s[0]-.01,s[1]+.01,y+(.004 if h else .014),y+dep,z-w,z+w,fm,'nwe')
    pl={};X=[x0]+[x for x,_ in V_]+[x1] if detail else [x0,x1];Z=zs if detail else [z0,z1]
    for i in range(len(X)-1):
        for j in range(len(Z)-1):
            P=clip(inn,X[i],X[i+1],Z[j],Z[j+1])
            if len(P)<3:continue
            u=[P[0]]
            for p in P[1:]:
                if math.dist(p,u[-1])>1e-4:u.append(p)
            if len(u)>2 and math.dist(u[0],u[-1])<1e-4:u.pop()
            if len(u)<3:continue
            a,c=R.gauss(0,.006),R.gauss(0,.006);mx,mz=(X[i]+X[i+1])/2,(Z[j]+Z[j+1])/2;gm='lib_pale' if j<2 and pl.setdefault((sum(X[i]>=v-1e-6 for v in xs),j),R.random()<pale) else 'glass'
            b.face([(x,y+dep*.7+a*(x-mx)+c*(z-mz),z) for x,z in u],gm)
def reveal(b,o,y0,y1,m,skip=()):
    for i in range(len(o)):
        if i in skip:continue
        p,q=o[i],o[(i+1)%len(o)];b.face([(p[0],y0,p[1]),(q[0],y0,q[1]),(q[0],y1,q[1]),(p[0],y1,p[1])],m)
def sill(b,x0,x1,z,y0=-.06,y1=.14,h=.09,m=ST):
    b.box(x0,x1,y0,y1,z-h,z-.015,m,'nt');b.face([(x0,y0,z-.015),(x1,y0,z-.015),(x1,y1,z+.004),(x0,y1,z+.004)],m)
    for x,s in((x0,1),(x1,-1)):
        f=[(x,y0,z-.015),(x,y1,z+.004),(x,y1,z-.015)];b.face(f if s>0 else f[::-1],m)
def yz(b,poly,x0,x1,m):
    """outline [(y,z)] CCW seen from +x, extruded x0..x1"""
    b.fill([(x1,y,z) for y,z in poly],m);b.fill([(x0,y,z) for y,z in poly][::-1],m)
    for i in range(len(poly)):
        p,q=poly[i],poly[(i+1)%len(poly)];b.face([(x0,p[0],p[1]),(x0,q[0],q[1]),(x1,q[0],q[1]),(x1,p[0],p[1])],m)
def bracket(b,x,z,l,w=.16,h=.46,s=1.):
    """timber console under a soffit at z, wall at y=0, tip at y=-l; stepped underside with a pale block at the tip"""
    P=[(0,z),(-l+.10,z),(-l+.10,z-.15),(-l+.17,z-.19),(-l+.29,z-.18),(-l+.34,z-.215),(-l*.52,z-.26),(-l*.46,z-.315),(-l*.36,z-.30),(-l*.30,z-.345),(-.13,z-h+.05),(-.05,z-h),(0,z-h)]
    yz(b,P,x-w/2,x+w/2,'lib_bracket');b.box(x-w/2-.012,x+w/2+.012,-l-.03,-l+.12,z-.135,z,'lib_tip','t');b.box(x-w/2-.008,x+w/2+.008,-.05,0,z-h-.05,z-h+.02,'lib_tip','n')
def off_line(p,q,d):
    v=V((q[0]-p[0],q[1]-p[1])).normalized();n=V((v.y,-v.x))*d;return (V((p[0],p[1]))+n,v)
def meet(l1,l2):
    (p,u),(q,v)=l1,l2;d=u.x*v.y-u.y*v.x;w=q-p;t=(w.x*v.y-w.y*v.x)/d;return p+u*t
def hipq(b,A,Bb,C,D,z,h,e0='h',e1='h',m='tile_brown',posts=False,run=None):
    """roof over the eave quad A,B,C,D (CCW, AB = one long eave); e0 end at A-D, e1 end at B-C"""
    A,Bb,C,D=[V((p[0],p[1])) for p in(A,Bb,C,D)];a,c=(A+D)/2,(Bb+C)/2;v=(c-a).normalized();r0,r1=run or ((A-D).length/2,(Bb-C).length/2)
    p=a+v*(r0 if e0=='h' else 0);q=c-v*(r1 if e1=='h' else 0);Z=lambda P,k:(P.x,P.y,z+k)
    P,Q,a_,b_,c_,d_=Z(p,h),Z(q,h),Z(A,0),Z(Bb,0),Z(C,0),Z(D,0)
    for f in([a_,b_,Q],[a_,Q,P],[c_,d_,P],[c_,P,Q]):b.face(f,m)
    if e0=='h':b.face([d_,a_,P],m)
    if e1=='h':b.face([b_,c_,Q],m)
    lines=[(P,Q)]+([(a_,P),(d_,P)] if e0=='h' else [])+([(b_,Q),(c_,Q)] if e1=='h' else [])
    for i,(s,t) in enumerate(lines):
        s,t=V(s),V(t);L=(t-s).length
        if L<.3:continue
        n=max(1,int(L/.34));d=(t-s)/n                      # overlapping half-round ridge tiles
        for k in range(n):b.tube(s+d*k+V((0,0,.0)),s+d*(k+1.06)+V((0,0,.0)),.115,m,8,.095)
        if posts:
            k=max(1,round(L/3.4))
            for j in range(1,k+(i==0)):
                g=s+(t-s)*j/k
                b.push(Matrix.Translation(g)@Matrix.Rotation(R.uniform(-.2,.2),4,'Z'));b.box(-.11,.11,-.11,.11,-.05,.27,'lib_white','b');b.pop()
            b.tube(s+V((0,0,.42)),t+V((0,0,.42)),.007,'iron',5)
            for j in range(0,2*k+1):b.tube(s+(t-s)*j/(2*k),s+(t-s)*j/(2*k)+V((0,0,.43)),.006,'iron',4)
    return P,Q
def pipe(b,x,z0,z1,y=-.09,hop=True,r=.055,m='lib_zinc'):
    b.cyl(r,z0,z1,m,x,y,10,False)
    n=max(1,int((z1-z0)/1.9))
    for i in range(n):zc=z0+(z1-z0)*(i+.5)/n;b.lathe([(r,zc-.04),(r*1.25,zc-.04),(r*1.25,zc+.04),(r,zc+.04)],m,10,x,y)
    b.tube((x,y,z0+.02),(x,y-.16,z0-.12),r,m,10)
    if hop:
        w=.13;b.box(x-w,x+w,y-w,y+.09,z1+.02,z1+.24,m);b.box(x-w-.02,x+w+.02,y-w-.02,y+.09,z1+.20,z1+.27,m)
        for s in(0,):b.face([(x-r,y-r,z1-.12),(x+r,y-r,z1-.12),(x+w,y-w,z1+.02),(x-w,y-w,z1+.02)],m);b.face([(x-r,y+r,z1-.12),(x-r,y-r,z1-.12),(x-w,y-w,z1+.02),(x-w,y+.09,z1+.02)],m);b.face([(x+r,y-r,z1-.12),(x+r,y+r,z1-.12),(x+w,y+.09,z1+.02),(x+w,y-w,z1+.02)],m)
EAVE=[(0,0),(.98,0),(.98,.05),(1.03,.06),(1.03,.13),(1.06,.14),(1.11,.19),(1.13,.26),(1.13,.31),(1.17,.32),(1.17,.42),(1.12,.44),(0,.44)]
# ================= wings =================
def ground_ops(w):
    L=_len(w);c=ARCH.get(w,[])
    if w=='a':return [2.2,5.0,10.4,13.2]
    if w=='s3':return [4.1,12.9]
    return c
def wing_wall(b,w,brackets=True):
    p,q=WL[w];L=_len(w);A=ARCH.get(w,[]);G=ground_ops(w);hi=w not in LOW;door=8.5 if w=='s3' else None
    with b.at(p[0],p[1],0,_ang(w)):
        ops=[arch(c-AW,c+AW,3.45,AS,20 if hi else 12) for c in A];gw=[rect(c-GW,c+GW,.62,2.62) for c in G if (w!='s3')] if w!='s3' else [rect(c-GW,c+GW,.62,2.62) for c in G]
        if door:gw.append(rect(door-1.05,door+1.05,.95,3.0))
        # recessed panels between the ground floor windows
        ed=sorted([(c-GW,c+GW) for c in G]+([(door-1.6,door+1.6)] if door else []));pn=[]
        if hi:
            xs=[0]+[v for e in ed for v in e]+[L]
            for i in range(0,len(xs),2):
                a,c=xs[i]+.33,xs[i+1]-.33
                if c-a>.7:pn.append(rect(a,c,1.0,2.66))
        rd=[]
        if w not in('l','k','i','g','m') :
            m_=[(x+y)/2 for x,y in zip(A,A[1:])]
            if w=='a':m_=[7.72-6.4,7.72-2.65,7.72+2.65,7.72+6.4]
            elif hi and A:m_+=[x for x in(A[0]-SP/2,A[-1]+SP/2) if .5<x<L-.5]
            rd=[(x+.255*math.cos(math.tau*i/20),7.56+.255*math.sin(math.tau*i/20)) for x in m_ for i in range(20)];rd=[rd[i:i+20] for i in range(0,len(rd),20)]
        wall(b,0,L,.55,3.03,BR,gw+[],rev=.14) if not pn else None
        if pn:
            b.fill([(x,0,z) for x,z in rect(0,L,.55,3.03)],BR,[[(x,0,z) for x,z in o] for o in gw+pn])
            for o in gw:reveal(b,o,0,.14,BR)
            for o in pn:reveal(b,o,0,.022,BR);b.fill([(x,.022,z) for x,z in o],BR)
        b.fill([(x,0,z) for x,z in rect(0,L,3.03,8.48)],BR,[[(x,0,z) for x,z in o] for o in ops+rd])
        for o in ops:reveal(b,o,0,.17,BR)
        for o in rd:reveal(b,o,0,.03,BR);b.fill([(x,.03,z) for x,z in o],ST)
        b.box(0,L,0,.001,8.44,9.0,BR,'nbtwe')
        if hi:
            for o in rd:
                cx=sum(x for x,_ in o)/20;ring(b,cx,7.56,.262,.36,-.008,0,360,.062,.008)
        # plinth, string courses, soldier band
        b.box(0,L,-.06,.0,-.15,.53,ST,'nb');b.face([(0,-.06,.53),(L,-.06,.53),(L,0,.57),(0,0,.57)],ST)
        if hi:soldier(b,0,L,3.08,3.38)
        else:b.box(0,L,-.03,0,3.08,3.38,BR,'n')
        b.box(0,L,-.014,0,2.84,2.905,BR,'n');b.box(0,L,-.035,0,8.44,8.52,BR,'n')
        for c in A:
            o=arch(c-AW,c+AW,4.29,AS,20 if hi else 12);xs=[c-AW,c-.5,c+.5,c+AW];zs=[4.29,4.81,5.42,5.98,6.56,7.14,AT]
            sash(b,o,.12,xs,zs,[2,4,2] if hi else [1,2,1],heavyz=(2,),pale=.22 if hi else 0,detail=hi)
            # stone panel under the window
            b.box(c-AW,c+AW,.03,.17,3.45,4.19,ST,'nb');sill(b,c-AW,c+AW,4.29,-.01,.17,.1)
            if hi:
                for xa,xb in((-1.02,-.52),(-.46,.46),(.52,1.02)):
                    for r in(rect(c+xa,c+xb,3.53,4.10),):
                        i=.035;b.box(c+xa,c+xb,.018,.03,3.53,3.53+i,ST,'n');b.box(c+xa,c+xb,.018,.03,4.10-i,4.10,ST,'n');b.box(c+xa,c+xa+i,.018,.03,3.53+i,4.10-i,ST,'nbt');b.box(c+xb-i,c+xb,.018,.03,3.53+i,4.10-i,ST,'nbt')
                ring(b,c,AS,AW+.004,AW+.235)
                for s in(-1,1):b.box(c+s*(AW+.0),c+s*(AW+.48),-.014,.0,6.44,6.655,WS,'n');b.box(c+s*(AW-.0),c+s*(AW-.016),-.014,.17,6.44,6.64,WS,'n')
            else:
                for s in(-1,1):b.box(c+s*AW,c+s*(AW+.46),-.01,0,6.44,6.655,WS,'n')
        for c in G:
            xs=[c-GW,c,c+GW];zs=[.62,1.12,1.62,2.12,2.62];sash(b,rect(c-GW,c+GW,.62,2.62),.1,xs,zs,3 if hi else 1,fw=.04,detail=hi,pale=.3 if hi else 0);sill(b,c-GW-.04,c+GW+.04,.66,-.03,.14,.1)
        if w=='a':balcony(b,A[0])
        if door:side_door(b,door)
        if brackets:
            n=max(1,round((L-.0)/1.22)) if L>3 else 3
            for i in range(n):bracket(b,L*(i+.5)/n,8.998,.94)
def balcony(b,c):
    """stone balcony of the west end wall (lib18)"""
    b.box(c-1.55,c+1.55,-1.05,0,3.42,3.62,ST,'n');b.box(c-1.62,c+1.62,-1.12,0,3.62,3.70,ST,'n')
    for a in((c-1.5,c+1.5,-1.0,-.86),(c-1.5,c-1.36,-.86,0),(c+1.36,c+1.5,-.86,0)):b.box(*a,3.70,4.52,ST,'b');b.box(a[0]-.05,a[1]+.05,a[2]-.05,a[3]+.05,4.52,4.62,ST)
    b.box(c-1.1,c+1.1,-1.02,-1.0,3.84,4.38,WS,'n')
    for s in(-1.2,0,1.2):yz(b,[(0,2.75),(0,3.42),(-.9,3.42),(-.88,3.28),(-.62,3.2),(-.36,3.05),(-.2,2.86),(-.12,2.75)],c+s-.12,c+s+.12,ST)
def side_door(b,c):
    """the 1919 entrance in the west front of the cross hall: only the lamps and steps show in lib14, the rest is inferred"""
    for x0,x1 in((-1.42,-1.05),(1.05,1.42)):b.box(c+x0,c+x1,-.12,.14,.95,3.0,ST,'n')
    b.box(c-1.5,c+1.5,-.16,.0,3.0,3.42,ST,'n');b.box(c-1.05,c+1.05,0,.14,2.998,3.0,ST,'n');b.box(c-1.6,c+1.6,-.28,0,3.42,3.54,ST,'n')
    b.fill([(c+x,.14,z) for x,z in rect(-1.05,1.05,.95,3.0)],'lib_door')
    for s in(-1,1):
        xa,xb=sorted((c+s*.005,c+s*1.02));door_leaf(b,xa,xb,.97,2.56,.06,-s)
    b.box(c-1.05,c+1.05,.04,.14,2.56,2.64,'lib_door','n');sash(b,rect(c-1.05,c+1.05,2.64,3.0),.07,[c-1.05,c-.35,c+.35,c+1.05],[2.64,3.0],1,fm='lib_door')
    n=6
    for i in range(n):b.box(c-1.6,c+1.6,-.5-.32*(n-i),0 if i==n-1 else -.5-.32*(n-i-1)+.03,0,.95*(i+1)/n,ST,'nb')
    for s in(-1,1):
        xa,xb=sorted((c+s*1.6,c+s*2.05));b.box(xa,xb,-2.6,0,0,1.0,ST,'nb');b.box(xa-.05,xb+.05,-2.65,0,1.0,1.16,ST,'n')
def door_leaf(b,x0,x1,z0,z1,y,hand):
    """panelled leaf with a square glazed lattice; hand -1/1: side of the handle"""
    m='lib_door';w=x1-x0;t=.05;a=.13;zg0,zg1=z1-.16-.62,z1-.16;zp0,zp1=z0+.24,zg0-.16
    G=rect(x0+a,x1-a,zg0,zg1);Pn=rect(x0+a,x1-a,zp0,zp1)
    b.fill([(x,y,z) for x,z in rect(x0,x1,z0,z1)],m,[[(x,y,z) for x,z in o] for o in(G,Pn)])
    for s,sd in((x0,'e'),(x1,'w')):b.box(s-.0005,s+.0005,y,y+t,z0,z1,m,'nbts'+sd)
    reveal(b,G,y,y+.03,m);reveal(b,Pn,y,y+.028,m);b.fill([(x,y+.03,z) for x,z in G],'glass');b.fill([(x,y+.028,z) for x,z in Pn],m)
    P=[(x0+a+.06,zp0+.06),(x1-a-.06,zp0+.06),(x1-a-.06,zp1-.06),(x0+a+.06,zp1-.06)];b.fill([(x,y+.008,z) for x,z in P],m)
    for i in range(4):
        p,q=Pn[i],Pn[(i+1)%4];r,s=P[(i+1)%4],P[i];b.face([(p[0],y+.028,p[1]),(q[0],y+.028,q[1]),(r[0],y+.008,r[1]),(s[0],y+.008,s[1])],m)
    # lattice: 2x2 squares, each with a cross and a diagonal cross (lib01)
    X=[x0+a+(w-2*a)*i/2 for i in range(3)];Z=[zg0+(zg1-zg0)*i/2 for i in range(3)];h=.011
    for x in X[1:2]:b.box(x-h,x+h,y+.006,y+.03,zg0,zg1,m,'nbt')
    for z in Z[1:2]:b.box(x0+a,x1-a,y+.006,y+.03,z-h,z+h,m,'nwe')
    for i in range(2):
        for j in range(2):
            for p,q in(((X[i],Z[j]),(X[i+1],Z[j+1])),((X[i],Z[j+1]),(X[i+1],Z[j]))):
                d=V((q[0]-p[0],q[1]-p[1])).normalized()*.008;n=(-d.y,d.x);b.face([(p[0]-n[0],y+.012,p[1]-n[1]),(q[0]-n[0],y+.012,q[1]-n[1]),(q[0]+n[0],y+.012,q[1]+n[1]),(p[0]+n[0],y+.012,p[1]+n[1])],m)
    hx=x1-.07 if hand>0 else x0+.07;hz=z0+1.0;b.tube((hx,y-.055,hz-.13),(hx,y-.055,hz+.13),.012,'lib_brass',8)
    for s in(-.11,.11):b.tube((hx,y,hz+s),(hx,y-.055,hz+s),.009,'lib_brass',6)
    b.box(hx-.025,hx+.025,y-.006,y,hz-.32,hz-.22,'lib_brass','n')
def tile_ends(b,path,o,z,closed=False,w=.25):
    """butt ends of the eaves course of tiles, slightly uneven, over the gutter"""
    n=len(path);P=[V((p[0],p[1])) for p in path]
    def corner_(i):
        if not closed and i in(0,n-1):
            d=(P[1]-P[0] if i==0 else P[-1]-P[-2]).normalized();return P[i]+V((d.y,-d.x))*o
        a,c=(P[i]-P[i-1]).normalized(),(P[(i+1)%n]-P[i]).normalized();k=V((a.y,-a.x))+V((c.y,-c.x));return P[i]+k*(2*o/k.length_squared)
    for i in range(n if closed else n-1):
        a,c=corner_(i),corner_((i+1)%n);L=(c-a).length;k=int(L/w)
        if k<1:continue
        with b.at(a.x,a.y,z,math.degrees(math.atan2((c-a).y,(c-a).x))):
            for j in range(k):
                x0,x1=L*j/k+.006,L*(j+1)/k-.006;e=R.uniform(-.008,.008);y0=-.035+e;t=.032
                b.face([(x0,y0,-.03),(x1,y0,-.03),(x1,y0,t-.03),(x0,y0,t-.03)],'tile_brown');b.face([(x0,y0,t-.03),(x1,y0,t-.03),(x1,y0+.25,t+.105),(x0,y0+.25,t+.105)],'tile_brown');b.face([(x0,y0+.25,.075),(x1,y0+.25,.075),(x1,y0,-.03),(x0,y0,-.03)],'tile_brown')
                b.face([(x0,y0+.25,.075),(x0,y0,-.03),(x0,y0,t-.03),(x0,y0+.25,t+.105)],'tile_brown');b.face([(x1,y0,-.03),(x1,y0+.25,.075),(x1,y0+.25,t+.105),(x1,y0,t-.03)],'tile_brown');b.face([(x1,y0+.25,.075),(x0,y0+.25,.075),(x0,y0+.25,t+.105),(x1,y0+.25,t+.105)],'tile_brown')   # back end, seen from above over the roof edge
def wings():
    b=B('library_wings');b.push(MW)
    for w in WL:                                          # l h k j n: north wing and west front of the north-south wing, rebuilt from the photographs in b_yifu.py (north, eastwing)
        if w not in('l','h','k','j','n'):wing_wall(b,w)
    W=lambda *k:[WL[k[0]][0]]+[WL[i][1] for i in k]
    P1=W('m','i');P2=[WL['l'][1],WL['h'][1],WL['g'][1],WL['a'][1],WL['b'][1],WL['c'][1],WL['d'][1],WL['e'][1],WL['f'][1]]
    P3=[WL['s1'][0]]+[WL[k][1] for k in('s1','s2','s3','s4','s5','s6','s7','s8')];P4=[WL['t1'][0],WL['t1'][1],WL['t2'][1]]
    for P in(P1,P2,P3,P4):
        b.sweep(P,[(0,0),(.98,0)],'lib_soffit',False,9.0);b.sweep(P,EAVE[1:],'lib_crown',False,9.0);b.sweep(P,[(1.10,.435),(1.20,.425),(1.20,.465),(1.15,.485)],'tile_brown',False,9.0);tile_ends(b,P,1.19,9.50)
        for i in range(1,len(P)-1):                       # diagonal brackets at the outer corners
            a,c,d=V(P[i-1]),V(P[i]),V(P[i+1]);u,v=(c-a).normalized(),(d-c).normalized()
            if u.x*v.y-u.y*v.x>.5:
                n=(V((u.y,-u.x))+V((v.y,-v.x)));ang=math.degrees(math.atan2(n.y,n.x))+90
                with b.at(c.x,c.y,0,ang):bracket(b,0,8.998,1.21)
    # roofs: eave line = wall line + O
    O=1.17;ln=lambda w,o=O:off_line(*WL[w],o);Z=9.47
    def roof(f,e,bk,s,h,e0,e1,oe=O,os=O,**k):
        A=[meet(s,f),meet(f,e),meet(e,bk),meet(bk,s)];return hipq(b,*A,Z,h,e0,e1,**k)
    Ld=(JW,(JW[0]-math.sin(math.radians(4)),JW[1]+math.cos(math.radians(4))))
    lw=off_line(Ld[0],Ld[1],0);S1=off_line(WL['f'][0],WL['f'][1],O)
    roof(S1,lw,ln('m'),ln('a'),4.5,'h','g',posts=True)                                   # west wing
    roof(ln('i'),off_line(*WL['k'],-7.2),ln('h'),ln('d'),4.5,'h','g',posts=True)          # north-south wing with its south pavilion
    es=off_line(JE,(JE[0]+1,JE[1]+.055),0)
    roof(ln('t2'),es,ln('s1'),off_line((60,84.6),(110,87.0),0),4.35,'g','g')              # first-phase link
    roof(off_line(*WL['s8'],O),off_line((99.3,76.4),(97.9,94),0),ln('t1'),ln('s3'),4.6,'h','h',posts=True)
    hipq(b,*[meet(*t) for t in((ln('s6'),ln('s7')),(ln('s7'),off_line((60,84.6),(110,87.0),0)),(off_line((60,84.6),(110,87.0),0),ln('s5')),(ln('s5'),ln('s6')))],Z,4.5,'h','g',posts=True)
    # brick chimney by the crossing (lib07)
    with b.at(80.2,86.2,0,2):b.box(-.75,.75,-.55,.55,12.0,17.2,BR);b.box(-.85,.85,-.65,.65,16.6,16.85,BR);b.box(-.82,.82,-.62,.62,17.2,17.35,ST)
    # downpipes
    for w,x in(('f',19.84-.22),('b',21.5),('d',.25),('d',17.6),('s1',.22),('s1',16.9),('s3',.25),('s3',16.7),('s5',.3),('s5',21.5),('s6',.3),('s6',14.9)):
        p,_=WL[w]
        with b.at(p[0],p[1],0,_ang(w)):
            pipe(b,x,.18,8.55,hop=False);b.tube((x,-.09,8.53),(x,-1.22,9.0),.05,'lib_zinc',10);b.tube((x,-1.22,8.96),(x,-1.22,9.38),.05,'lib_zinc',10)
    return b.build()
# ================= flat-roofed stack and links =================
def plain_wall(b,p,q,z1,rows,step,w=.55,z0=0,m=BR,h=1.7):
    L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));n=int((L-1.4)/step);x0=(L-(n-1)*step)/2 if n else 0
    with b.at(p[0],p[1],0,a):
        O=[rect(x0+i*step-w,x0+i*step+w,r,r+h) for i in range(n) for r in rows];wall(b,0,L,z0-.15*(z0==0),z1,m,O,rev=.14)
        for o in O:sash(b,o,.1,[o[0][0],(o[0][0]+o[1][0])/2,o[1][0]],[o[0][1],o[0][1]+h/3,o[0][1]+2*h/3,o[2][1]],1,fw=.04,detail=False);sill(b,o[0][0]-.05,o[1][0]+.05,o[0][1]+.02,-.05,.14,.1)
        if z0==0:b.box(0,L,-.05,0,-.15,.5,ST,'nb')
def coping(b,path,z,closed=False,h=.16,o=.06,t=.32,m=WS):
    b.sweep(path,[(-t,-.35),(-t,h),(o-.02,h),(o,h-.03),(o,0),(0,0)][::-1],m,closed,z)
def stack():
    b=B('library_stack');b.push(MW)
    A,Bq,C,D=(99.3,76.4),(112.86,76.9),(110.05,122.9),(96.25,122.2);H=12.2
    for p,q in((A,Bq),(Bq,C),(C,D)):plain_wall(b,p,q,H,(1.1,4.0,6.9,9.6),2.55)
    plain_wall(b,D,A,H,(1.1,4.0,6.9,9.6),2.55)
    P=[A,Bq,C,D];b.fill([(*p,H-.3) for p in P],'lib_flat');coping(b,P,H,True)
    # link between the corner block and the stack, north of the court
    p,q,r,s=(83.3,109.6),(97.05,110.7),(96.25,122.2),(83.2,121.4)
    plain_wall(b,p,q,11.2,(1.1,4.0,6.9),2.6);plain_wall(b,r,s,11.2,(1.1,4.0,6.9),2.6);b.fill([(*x,10.95) for x in(p,q,r,s)],'lib_flat');coping(b,[p,q],11.2);coping(b,[r,s],11.2)
    return b.build()
# ================= corner block =================
FE=15.24                                                     # soffit of the great eaves
def cornerpts():
    B0=(-UB,-TP);J=(B0[0]+LV[0]*JL,B0[1]+LV[1]*JL);NW=(B0[0]+LV[0]*18.25,B0[1]+LV[1]*18.25)
    ND=(-17.9,DB);t=(NW,ND)
    E0=(UB,-TP);JR=(E0[0]+EV[0]*JL,E0[1]+EV[1]*JL);EE=(E0[0]+EV[0]*15.2,E0[1]+EV[1]*15.2);EN=(EE[0]-.68*11.6,EE[1]+.73*11.6)
    return B0,J,NW,ND,E0,JR,EE,EN
def capital(b,x0,x1,z0,z1,y=-.05):
    """carved impost block: two volutes under a moulded abacus (lib01, lib13)"""
    m=WS;b.box(x0,x1,y,.12,z0+.05,z1-.13,m,'nbt');b.box(x0-.03,x1+.03,y-.05,.12,z1-.14,z1-.09,m,'n');b.box(x0-.05,x1+.05,y-.08,.12,z1-.09,z1,m,'n');b.box(x0-.02,x1+.02,y-.03,.12,z0,z0+.06,m,'n')
    c=(x0+x1)/2;w=(x1-x0)/2;zc=z1-.31
    def strand(P,r0,r1=None):
        n=len(P)-1;r1=r0 if r1 is None else r1;Q=[]
        for i,(x,z) in enumerate(P):
            a,q=P[max(0,i-1)],P[min(n,i+1)];d=V((q[0]-a[0],q[1]-a[1])).normalized();k=r0+(r1-r0)*i/n;Q.append([(x+d.y*k*o,y-.001-k*h,z-d.x*k*o) for o,h in((1,0),(.62,.75),(0,1.05),(-.62,.75),(-1,0))])
        for i in range(n):
            for j in range(4):b.face([Q[i][j],Q[i+1][j],Q[i+1][j+1],Q[i][j+1]],m,None,True)
    def spiral(cx,cz,R0,s,a0,turn=1.6,k=30):return [(cx+s*R0*(1-.80*i/k)*math.cos(a0+math.tau*turn*i/k),cz+R0*(1-.80*i/k)*math.sin(a0+math.tau*turn*i/k)) for i in range(k+1)]
    for s in(-1,1):
        cx=c+s*(w-.155);strand([(c+s*.10,z0+.09),(c+s*.19,z0+.13),(c+s*.225,z0+.24),(c+s*.215,z0+.36)][::-1],.016,.012)
        strand(spiral(cx,zc,.125,s,-2.4),.019,.012);b.ball(.026,cx,y-.004,zc,m,6)
        strand(spiral(c+s*.125,z0+.155,.066,-s,2.2,1.4,22),.014,.009);strand(spiral(c+s*(w-.10),z0+.135,.055,s,1.6,1.3,20),.012,.008)
        strand([(cx+s*.09,zc-.115),(c+s*(w-.05),z0+.22)],.012)
    O=[(c+.155*math.cos(t),z0+.375+.165*math.sin(t)) for t in[math.tau*i/20 for i in range(20)]]
    b.fill([(x,y-.022,z) for x,z in [(c+(x-c)*.8,z0+.375+(z-z0-.375)*.8) for x,z in O]],m)
    for i in range(20):
        p,q=O[i],O[(i+1)%20];g=lambda e:(c+(e[0]-c)*.8,z0+.375+(e[1]-z0-.375)*.8);b.face([(p[0],y,p[1]),(q[0],y,q[1]),(g(q)[0],y-.022,g(q)[1]),(g(p)[0],y-.022,g(p)[1])],m,None,True)
def facade(b):
    A3=3.43;BW=1.27;AR=1.03;ZS=9.73;y1=.12
    # basement
    bas=[rect(s*3.4-.6,s*3.4+.6,.64,2.66) for s in(-1,1)];wall(b,-UI,UI,.6,3.05,BR,bas,rev=.16)
    for o in bas:
        c=(o[0][0]+o[1][0])/2;sash(b,o,.12,[c-.6,c-.2,c+.2,c+.6],[.64,1.14,1.65,2.15,2.66],1,fm='frame_white',fw=.05,hv=.05,lt=.03,pale=.0);sill(b,c-.66,c+.66,.66,-.06,.16,.1)
        soldier(b,c-.72,c+.72,2.66,2.885,-.012)
    b.box(-UI,UI,-.07,0,-.15,.55,ST,'nb');b.face([(-UI,-.07,.55),(UI,-.07,.55),(UI,0,.6),(-UI,0,.6)],ST)
    for a,c in((-UI,-1.0),(1.0,UI)):soldier(b,a,c,3.07,3.42,-.03,.1,w=.082)
    b.box(-1.0,1.0,0,.4,2.9,3.44,ST,'n')
    # piers, dado and the brick field above the arches
    for a,c in((-UI,-1.0),(1.0,UI)):b.fill([(x,0,z) for x,z in rect(a,c,3.05,3.44)],BR)
    for a,c in((-UI,-A3-BW),(-A3+BW,-BW),(BW,A3-BW),(A3+BW,UI)):
        b.fill([(x,0,z) for x,z in rect(a,c,4.36,ZS)],BR);b.box(a-(.0 if abs(a)>5 else .02),c+(.0 if abs(c)>5 else .02),-.03,.05,3.41,4.36,ST,'n');capital(b,a+(.16 if a==-UI else -.012),c-(.16 if c==UI else -.012),8.55,9.27)
    out=[(-UI,ZS)]
    for c in(-A3,0,A3):out+=[(c-BW*math.cos(math.pi*i/24),ZS+BW*math.sin(math.pi*i/24)) for i in range(25)]
    out+=[(UI,ZS),(UI,12.2),(-UI,12.2)];b.fill([(x,0,z) for x,z in out],BR)
    for c in(-A3,0,A3):
        o=arch(c-BW,c+BW,3.43,ZS,24);reveal(b,o[:2]+o[2:],0,y1,BR,skip=(0,))
        ring(b,c,ZS,BW,BW+.165,-.035,stilt=9.27);ring(b,c,ZS,BW+.175,BW+.345,-.065,stilt=9.27)
        # recessed plane: inner ring, arched window
        w=arch(c-AR,c+AR,8.55,ZS,24);oo=arch(c-BW,c+BW,8.44,ZS,24);b.fill([(x,y1,z) for x,z in oo],BR,[[(x,y1,z) for x,z in w]]);reveal(b,w,y1,y1+.14,BR)
        b.push(Matrix.Translation((0,y1,0)));ring(b,c,ZS,AR+.004,AR+.225,-.009);b.pop()
        sash(b,w,y1+.08,[c-AR,c-.42,c+.42,c+AR],[8.55,9.14,9.73,10.25,10.76],[2,3,2],heavyz=(2,),pale=.12)
        b.box(c-BW+.002,c+BW-.002,.02,y1+.14,8.40,8.50,ST,'nt');b.face([(c-BW,.02,8.50),(c+BW,.02,8.50),(c+BW,y1+.14,8.56),(c-BW,y1+.14,8.56)],ST)
        # stone spandrel with a framed panel
        z0=6.98 if c else 6.98;b.fill([(x,y1,z) for x,z in rect(c-BW,c+BW,z0,8.40)],WS)
        for r in((c-BW+.02,c+BW-.02,8.27,8.33),(c-BW+.02,c+BW-.02,7.16,7.22)):b.box(r[0],r[1],y1-.03,y1,r[2],r[3],WS,'n')
        for s in(-1,1):b.box(c+s*(BW-.02),c+s*(BW-.08),y1-.03,y1,7.22,8.27,WS,'nbt')
        b.box(c-BW,c+BW,.05,y1+.1,6.86,6.98,ST,'n');b.box(c-BW,c+BW,.02,y1,6.98,7.04,ST,'n')
        if c:
            m=rect(c-1.02,c+1.02,4.36,6.70);fr=[(c-BW,4.36),(c+BW,4.36),(c+BW,6.86),(c-BW,6.86)]
            b.fill([(x,.05,z) for x,z in fr],ST,[[(x,.05,z) for x,z in m]]);reveal(b,m,.05,.26,ST)
            for s in(-1,1):b.box(c+s*1.02,c+s*1.10,.03,.05,4.36,6.70,ST,'nb');yz_=[(c+s*1.02,6.70),(c+s*.90,6.70),(c+s*1.02,6.52)];b.xz(yz_ if s>0 else [yz_[0],yz_[2],yz_[1]],.05,.2,ST)
            b.box(c-1.10,c+1.10,.03,.05,6.70,6.79,ST,'n')
            sash(b,m,.2,[c-1.02,c-.40,c+.40,c+1.02],[4.36,4.86,5.42,5.98,6.70],[2,3,2],heavyz=(2,),pale=.25)
            b.box(c-BW,c+BW,.03,y1,3.41,4.26,ST,'nbwe');sill(b,c-BW,c+BW,4.36,-.02,.2,.1)
        else:
            m=rect(-1.0,1.0,3.45,6.56);fr=[(-BW,3.43),(BW,3.43),(BW,6.86),(-BW,6.86)];b.fill([(x,.04,z) for x,z in fr[:1]+[(-1.0,3.43),(-1.0,6.56),(1.0,6.56),(1.0,3.43)]+fr[1:]],ST)
            reveal(b,[(1.0,3.43),(1.0,6.56),(-1.0,6.56),(-1.0,3.43)],.04,.42,ST,skip=(3,))
            for s in(-1,1):b.box(s*1.0,s*1.07,.015,.04,3.45,6.56,ST,'nb')
            b.box(-1.07,1.07,.015,.04,6.56,6.63,ST,'n')
            b.box(-1.0,-.96,.30,.42,3.45,6.56,'lib_door','n');b.box(.96,1.0,.30,.42,3.45,6.56,'lib_door','n');b.box(-1,1,.30,.42,6.50,6.56,'lib_door','n');b.box(-1,1,.27,.42,5.92,6.05,'lib_door','n')
            sash(b,rect(-.96,.96,6.05,6.50),.33,[-.96,-.32,.32,.96],[6.05,6.50],1,fm='lib_door',fw=.03,hv=.04);door_leaf(b,-.955,-.006,3.47,5.92,.34,1);door_leaf(b,.006,.955,3.47,5.92,.34,-1)
            b.box(-1,1,.36,.42,3.45,5.92,'lib_door','n')
    # stone string and top floor
    b.sweep([(-UI,0),(UI,0)],[(0,0),(.05,0),(.05,.03),(.075,.05),(.075,.13),(.03,.17),(0,.18)],WS,False,12.2)
    tw=[rect(c*3.36-.58,c*3.36+.58,12.40,14.38) for c in(-1,0,1)];pn=[rect(-5.28,-4.35,12.67,14.27),rect(-2.40,-.98,12.67,14.27),rect(.98,2.40,12.67,14.27),rect(4.35,5.28,12.67,14.27)]
    b.fill([(x,0,z) for x,z in rect(-UI,UI,12.2,14.55)],BR,[[(x,0,z) for x,z in o] for o in tw+pn])
    for o in tw:
        c=(o[0][0]+o[1][0])/2;reveal(b,o,0,.17,BR);sash(b,o,.12,[c-.58,c,c+.58],[12.40,12.90,13.40,13.89,14.38],[2,2],pale=.1)
    for o in pn:reveal(b,o,0,.025,BR);b.fill([(x,.025,z) for x,z in o],BR)
    for s in(-1,1):pipe(b,s*5.36,.25,10.25,y=-.20)
def tower(b,s):
    """s=-1 west tower, 1 east tower: three brick faces and their openings"""
    B0,J,NW,ND,E0,JR,EE,EN=cornerpts()
    I,A=(s*UI,0),(s*UF,-TP);B_=B0 if s<0 else E0;J_=J if s<0 else JR
    faces=[(J_,B_,'L'),(B_,A,'F'),(A,I,'R')] if s<0 else [(I,A,'R'),(A,B_,'F'),(B_,J_,'L')];T=13.42
    for p,q,k in faces:
        L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        with b.at(p[0],p[1],0,a):
            ops=[];pn=[]
            if k=='F':c=L/2;ops=[rect(c-.59,c+.59,*z) for z in WIN];pn=[rect(c-.59,c+.59,1.0,2.42)]
            if k=='R':sx=.54 if s<0 else L-.54-.9;ops=[rect(sx,sx+.9,.66,1.69)];pn=[rect(.35,L-.35,1.95,2.66)]
            if k=='L':pn=[rect(.35,L-.45,.95,2.66)]
            b.fill([(x,0,z) for x,z in rect(0,L,.55,T)],BR,[[(x,0,z) for x,z in o] for o in ops+pn])
            for o in ops:reveal(b,o,0,.16,BR)
            for o in pn:reveal(b,o,0,.022,BR);b.fill([(x,.022,z) for x,z in o],BR)
            if k=='L':x0,x1=(-.5,0) if s<0 else (L,L+.5);b.fill([(x,0,z) for x,z in rect(x0,x1,-.1,9.3)],BR)
            b.box(0,L,-.06,0,-.15,.53,ST,'nb');b.face([(0,-.06,.53),(L,-.06,.53),(L,0,.57),(0,0,.57)],ST);soldier(b,0,L,3.08,3.38) if k!='F' else [soldier(b,0,c-.6,3.08,3.38),soldier(b,c+.6,L,3.08,3.38)]
            for (x0,x1) in ([(0,L)] if k!='F' else [(0,c-.6),(c+.6,L)]):b.box(x0,x1,-.014,0,2.84,2.905,BR,'n')
            if k=='F':
                for i,(z0,z1) in enumerate(WIN):
                    h=(z1-z0);sash(b,ops[i],.1,[c-.59,c,c+.59],[z0,z0+h*.25,z0+h*.5,z0+h*.75,z1],2,pale=.3 if i else .1,heavyz=(2,));sill(b,c-.62,c+.62,z0,-.04,.16,.12);soldier(b,c-.68,c+.68,z1,z1+.23,-.012)
                if s<0:b.box(L-.46,L-.20,-.012,0,1.70,2.06,'redpaint','n');b.box(L-.43,L-.23,-.015,-.012,1.80,1.98,WS,'n')
                # lozenge in a herringbone panel
                zc=13.07;d=.215;b.fill([(c,-.022,zc-d),(c+d,-.022,zc),(c,-.022,zc+d),(c-d,-.022,zc)],'lib_green')
                for p_,q_ in(((c,zc-d),(c+d,zc)),((c+d,zc),(c,zc+d)),((c,zc+d),(c-d,zc)),((c-d,zc),(c,zc-d))):b.face([(p_[0],0,p_[1]),(q_[0],0,q_[1]),(q_[0],-.022,q_[1]),(p_[0],-.022,p_[1])],'lib_green')
                b.push(Matrix.Translation((c,-.024,zc)));b.xz([(-.035,-.10),(.035,-.10),(.045,0),(.06,.08),(-.01,.115),(-.05,.08),(-.03,0)],0,.004,WS);b.pop()
                herring(b,c-.62,c+.62,zc-.33,zc+.33,c,zc,d+.03)
            if k=='R':
                if s<0:b.box(.05,.31,-.02,0,2.05,2.22,'lib_brass','n')
                o=ops[0];sash(b,o,.1,[o[0][0],(o[0][0]+o[1][0])/2,o[1][0]],[.66,1.0,1.35,1.69],1,fw=.035,hv=.03);sill(b,o[0][0]-.05,o[1][0]+.05,.68,-.05,.16,.1)
    # coping: continuous course, raised blocks at the corners
    path=[J_,B_,A,I] if s<0 else [I,A,B_,J_];cp=lambda P,z0,z1:b.sweep(P,[(0,z0),(.075,z0),(.075,z1-.05),(.045,z1),(-.36,z1),(-.36,z0-.3)],'marble',False)
    cp(path,13.39,13.66)
    v=lambda p,q,t:(p[0]+(q[0]-p[0])*t/math.dist(p,q),p[1]+(q[1]-p[1])*t/math.dist(p,q))
    e=[[J_,B_,v(B_,A,.55)],[v(A,B_,.55),A,v(A,I,1.77)]] if s<0 else [[v(A,I,1.77),A,v(A,B_,.55)],[v(B_,A,.55),B_,J_]]
    for P in e:cp(P,13.63,13.90)
    b.fill([(x,y,13.2) for x,y in ([J_,B_,A,I,(s*UI,1.2)] if s<0 else [(s*UI,1.2),I,A,B_,J_])],'lib_flat')
def herring(b,x0,x1,z0,z1,cx,cz,hole):
    """raked brick panel around the tower lozenge"""
    b.fill([(x,-.003,z) for x,z in rect(x0,x1,z0,z1)],BR,[[(cx,-.003,cz-hole),(cx+hole,-.003,cz),(cx,-.003,cz+hole),(cx-hole,-.003,cz)]]);b.fill([(cx,-.002,cz-hole),(cx+hole,-.002,cz),(cx,-.002,cz+hole),(cx-hole,-.002,cz)],BR)
    for sx in(-1,1):
        X0,X1=(x0,cx) if sx<0 else (cx,x1);w=.072;L=.31;n=16
        for i in range(-n,n):
            for j in(0,1,2):
                # bricks at 45 degrees, alternately leaning
                ox=X0+j*L*.7071;oz=z0+i*w*1.414;d=1 if (j+(sx>0))%2==0 else -1
                p=(ox,oz+(0 if d>0 else L*.7071));u=(.7071,.7071*d);nrm=(-u[1],u[0])
                q=[(p[0]+u[0]*a+nrm[0]*e,p[1]+u[1]*a+nrm[1]*e) for a,e in((.004,.004),(L-.004,.004),(L-.004,w-.008),(.004,w-.008))]
                q=clip(q,X0+.004,X1-.004,z0+.004,z1-.004)
                if len(q)<3:continue
                mx,mz=sum(a for a,_ in q)/len(q),sum(a for _,a in q)/len(q)
                if abs(mx-cx)+abs(mz-cz)<hole+.05:continue
                u0,u1,v0,v1=brick_uv();b.face([(x,-.010,z) for x,z in q],BR,[(u0+(u1-u0)*((x-p[0])*u[0]+(z-p[1])*u[1])/L,v0+(v1-v0)*((x-p[0])*nrm[0]+(z-p[1])*nrm[1])/w) for x,z in q])
                for i2 in range(len(q)):
                    a,c=q[i2],q[(i2+1)%len(q)];b.face([(a[0],-.003,a[1]),(c[0],-.003,c[1]),(c[0],-.010,c[1]),(a[0],-.010,a[1])],BR)
def stair(b):
    SY,SI,BY,BI=-7.72,-7.30,-4.07,-3.65;H=2.0;m=ST
    def para(P,y0,y1,cap):
        """P: top line [(x,z)] left to right of the wall below the cap"""
        b.xz([(P[0][0],-.15),(P[-1][0],-.15)]+P[::-1],y0,y1,m);t=.21
        T=[(x,z+t) for x,z in P];e=.07;Q=[(P[0][0]-e,P[0][1])]+P[1:-1]+[(P[-1][0]+e,P[-1][1])];U=[(Q[0][0],T[0][1])]+T[1:-1]+[(Q[-1][0],T[-1][1])]
        b.xz(Q+[(x,z-.03) for x,z in U][::-1],y0-e,y1+e,m)
        for (a,c) in zip(U,U[1:]):                       # weathered top of the cap, slightly crowned
            f=lambda p,y,h:(p[0],y,p[1]-.03+h);b.face([f(a,y0-e,0),f(c,y0-e,0),f(c,y0-e+.04,.03),f(a,y0-e+.04,.03)],m);b.face([f(a,y0-e+.04,.03),f(c,y0-e+.04,.03),f(c,y1+e-.04,.03),f(a,y1+e-.04,.03)],m);b.face([f(a,y1+e-.04,.03),f(c,y1+e-.04,.03),f(c,y1+e,0),f(a,y1+e,0)],m)
        for p,s in((U[0],1),(U[-1],-1)):
            g=[(p[0],y0-e,p[1]-.03),(p[0],y0-e+.04,p[1]),(p[0],y1+e-.04,p[1]),(p[0],y1+e,p[1]-.03)];b.face(g if s>0 else g[::-1],m)
    para([(-5.53,1.46),(-4.71,1.46),(-2.38,2.53),(2.38,2.53),(4.71,1.46),(5.53,1.46)],SY,SI,1)
    para([(-5.53,1.46),(-4.71,1.46),(-2.22,2.46),(-1.57,2.46)],BY,BI,1);para([(1.57,2.46),(2.22,2.46),(4.71,1.46),(5.53,1.46)],BY,BI,1)
    n=13;h=H/n;tr=.33
    def step(x0,x1,y0,y1,z0,z1,nose):
        """solid step; nose: side(s) with a rounded nosing"""
        b.box(x0,x1,y0,y1,z0,z1-.055,m,'b');e=.03
        X0,X1,Y0,Y1=x0-(e if 'w' in nose else 0),x1+(e if 'e' in nose else 0),y0-(e if 's' in nose else 0),y1+(e if 'n' in nose else 0);k=.014
        b.box(X0,X1,Y0,Y1,z1-.055,z1-k,m,'t')
        a=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)];i=[(X0+(k if 'w' in nose else 0),Y0+(k if 's' in nose else 0)),(X1-(k if 'e' in nose else 0),Y0+(k if 's' in nose else 0)),(X1-(k if 'e' in nose else 0),Y1-(k if 'n' in nose else 0)),(X0+(k if 'w' in nose else 0),Y1-(k if 'n' in nose else 0))]
        for j in range(4):b.face([(*a[j],z1-k),(*a[(j+1)%4],z1-k),(*i[(j+1)%4],z1),(*i[j],z1)],m)
        b.face([(*p,z1) for p in i],m)
    for s in(-1,1):
        for k in range(n):
            xf=6.25-tr*k;xb=(xf-tr) if k<n-1 else 0;Y0,Y1=(SI-.0,BY)
            a,c=sorted((s*xf,s*(xb-.04 if k<n-1 else xb)));nose='w' if s<0 else 'e'
            if k==0:a,c=sorted((s*xf,s*5.25));step(a,c,SY-.36,BI+.36,-.15,h,nose+'sn')
            elif k==1:a,c=sorted((s*xf,s*5.47));step(a,c,SY-.03,BI+.03,h,2*h,nose+'sn');a,c=sorted((s*5.60,s*5.2));step(a,c,Y0,Y1,h,2*h,'')
            else:step(a,c,Y0,Y1,max(0,(k-1)*h),(k+1)*h,nose)
    k9=9;h2=(3.45-H)/k9;t2=.355
    for k in range(k9):
        y0=BY+t2*k+.0;y1=(y0+t2+.04) if k<k9-1 else .30;step(-1.57,1.57,y0,y1,H+max(0,(k-1))*h2-.05,H+(k+1)*h2,'s')
    # cheek walls of the upper flight with their square blocks against the facade
    for s in(-1,1):
        x0,x1=sorted((s*1.57,s*2.03));P=[(0,0),(0,3.64),(-1.2,3.64),(-1.2,3.36),(-3.68,2.44),(-3.68,0)]
        yz(b,P,x0,x1,m);e=.06
        yz(b,[(0,3.64),(0,3.85),(-1.26,3.85),(-1.26,3.64)],x0-e,x1+e,m);yz(b,[(-1.2,3.36),(-1.2,3.57),(-3.72,2.64),(-3.72,2.43)],x0-e,x1+e,m)
        b.box(x0+.04,x1-.04,-3.7,-3.4,2.3,2.62,m)
def big_eave(b):
    P=[(-HW,0),(HW,0),(HW,DB),(-HW,DB)]
    b.sweep(P,[(0,FE),(1.0,FE)],'lib_soffit',True);b.sweep(P,[(1.0,FE),(1.0,FE+.05),(1.03,FE+.06),(1.03,FE+.12),(1.055,FE+.13),(1.08,FE+.19),(1.10,FE+.26),(1.10,FE+.30)],'lib_crown',True)
    b.sweep(P,[(1.10,FE+.30),(1.13,FE+.30),(1.18,FE+.34),(1.20,FE+.40),(1.20,FE+.46),(1.16,FE+.47),(1.12,FE+.42),(.9,FE+.42)],'lib_gutter',True)
    b.sweep(P,[(0,14.55),(.03,14.55),(.05,14.58),(.05,14.63),(0,14.66)],BR,True)
    for (p,q) in zip(P,P[1:]+P[:1]):
        L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));front=p==P[0];n=round(L/1.05)
        with b.at(p[0],p[1],0,a):
            b.fill([(x,0,z) for x,z in rect(0,L,14.55,FE)],BR)
            for i in range(n):
                x=L*(i+.5)/n;bracket(b,x,FE-.002,.96,.17)
                if i<n-1 and front:
                    x+=L/n/2;d=.115;zc=14.93;m='lib_green' if i%2 else 'lib_red';b.xz([(x,zc-d),(x+d,zc),(x,zc+d),(x-d,zc)],-.02,0,m)
                    # diaper of raked headers either side
                    for s in(-1,1):
                        for t in(.17,.245):
                            for u in(-1,1):
                                c0=(x+s*t,zc);v=(-s*.7071,u*.7071);w=(-v[1]*.03,v[0]*.03);l=.21;q4=[(c0[0]+w[0],c0[1]+w[1]),(c0[0]+v[0]*l+w[0],c0[1]+v[1]*l+w[1]),(c0[0]+v[0]*l-w[0],c0[1]+v[1]*l-w[1]),(c0[0]-w[0],c0[1]-w[1])]
                                ar=sum(q4[j-1][0]*q4[j][1]-q4[j][0]*q4[j-1][1] for j in range(4));q4=q4 if ar>0 else q4[::-1]
                                u0,u1,v0,v1=brick_uv();yy=-.009-.0015*(2*(t>.2)+(u>0));b.face([(X,yy,Z) for X,Z in q4],BR,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]);[b.face([(a_[0],0,a_[1]),(c_[0],0,c_[1]),(c_[0],yy,c_[1]),(a_[0],yy,a_[1])],BR) for a_,c_ in zip(q4,q4[1:]+q4[:1])]
        with b.at(p[0],p[1],0,a-45):bracket(b,0,FE-.002,1.24,.17)
    # gutter outlets with raking pipes to hoppers on the tower roofs (lib00, lib13)
    for s in(-1,1):
        x=s*6.45;b.tube((x,-1.23,FE+.36),(x,-1.23,FE-.10),.055,'lib_zinc',10);b.tube((x,-1.23,FE-.07),(x,-.17,14.12),.055,'lib_zinc',10);b.box(x-.17,x+.17,-.36,0,13.86,14.16,'lib_zinc','n');b.box(x-.21,x+.21,-.40,0,14.10,14.18,'lib_zinc','n');b.cyl(.06,13.2,13.9,'lib_zinc',x,-.14,10)
def inscription():
    """圖書館 in dark metal on the panel above the door, right to left (lib01, lib05); lettering drawn with a system Kai/Song face"""
    import glob
    c=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Libian.ttc')+glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Kaiti.ttc')+['/System/Library/Fonts/Supplemental/Songti.ttc','/System/Library/Fonts/STHeiti Medium.ttc']
    f=next((x for x in c if os.path.exists(x)),None)
    if not f:return []
    O=[]
    for i,ch in enumerate('館書圖'):
        t=bpy.data.curves.new('ins','FONT');t.body=ch;t.font=bpy.data.fonts.load(f,check_existing=True);t.size=.62;t.extrude=.012;t.align_x='CENTER';t.align_y='CENTER';t.resolution_u=4
        o=bpy.data.objects.new('ins',t);bpy.context.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
        me.materials.clear();me.materials.append(mat('bronze'));o=bpy.data.objects.new('library_sign',me);bpy.context.collection.objects.link(o);o.matrix_world=Matrix.Translation((CX+(i-1)*.68,.11,7.75))@Matrix.Rotation(math.pi/2,4,'X');O.append(o)
    return O
def corner():
    b=B('library_corner');b.push(Matrix.Translation((CX,0,0)));facade(b);tower(b,-1);tower(b,1);stair(b);big_eave(b)
    # top floor beyond the towers and on the other three sides
    B0,J,NW,ND,E0,JR,EE,EN=cornerpts()
    for a,c in((-HW,-UI),(UI,HW)):b.fill([(x,0,z) for x,z in rect(a,c,13.0,14.55)],BR)
    def side(p,q,z0,rows,xs):
        L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        with b.at(p[0],p[1],0,a):
            O=[rect(x-.62,x+.62,r,r+h) for x in xs for r,h in rows];wall(b,0,L,z0,14.55,BR,O,rev=.16)
            for o in O:
                c=(o[0][0]+o[1][0])/2;z=o[0][1];h=o[2][1]-z;sash(b,o,.11,[c-.62,c,c+.62],[z+h*i/4 for i in range(5)],1,detail=False);sill(b,c-.66,c+.66,z+.01,-.04,.16,.1)
            if z0==0:b.box(0,L,-.06,0,0,.55,ST,'nb');b.box(0,L,-.03,0,3.08,3.38,BR,'n')
            else:b.box(0,L,-.05,0,12.2,12.38,WS,'n')
    side((HW,0),(HW,DB),12.0,[(12.8,1.6)],[3.0,6.5,10.1,13.6]);side((-HW,DB),(-HW,0),12.0,[(12.8,1.6)],[3.0,6.5,10.1,13.6])
    side((HW,DB),(-HW,DB),0,[(.9,1.8),(4.36,2.3),(8.5,2.3),(12.4,1.98)],[2.35+3.5*i for i in range(5)])
    # outer walls of the three-storey part: west wall with the lozenge panels, following the roof of the wing
    L=18.25;a=math.degrees(math.atan2(-LV[1],-LV[0]));H=13.27
    with b.at(NW[0],NW[1],0,a):                                         # x runs from the north corner to the tower; s = L-x
        r=.08;xe=L-JL;rf=lambda x:9.43+4.5/9.3*(min(L-x,18.25-(L-x)+0)-JL+1.2 if L-x<10.2 else 18.3+1.2-(L-x))+.42
        x1=next((x for x in [xe-.05*i for i in range(400)] if rf(x)>H),2.);xm=L-10.2;x0=next((x for x in [.05*i for i in range(300)] if rf(x)>H),xm)
        T=[(0,H),(x0,H),(xm,rf(xm)),(x1,H),(xe,H)];b.fill([(x,r,z) for x,z in [(0,0),(xe,0)]+T[::-1]],BR)
        b.face([(xe,r,0),(xe,0,0),(xe,0,H+.1),(xe,r,H+.1)],BR);b.face([(0,r,0),(0,0,0),(0,0,H+.2),(0,r,H+.2)],BR);b.fill([(x,r+.29,z) for x,z in [(xe,12.9),(0,12.9)]+T],BR)
        for p,q in zip(T,T[1:]):
            for f in([(p[0],r-.06,p[1]),(q[0],r-.06,q[1]),(q[0],r-.06,q[1]+.2),(p[0],r-.06,p[1]+.2)],[(p[0],r-.06,p[1]+.2),(q[0],r-.06,q[1]+.2),(q[0],r+.3,q[1]+.2),(p[0],r+.3,p[1]+.2)],[(p[0],r,p[1]),(q[0],r,q[1]),(q[0],r-.06,q[1]),(p[0],r-.06,p[1])],[(q[0],r+.3,q[1]-.3),(p[0],r+.3,p[1]-.3),(p[0],r+.3,p[1]+.2),(q[0],r+.3,q[1]+.2)]):b.face(f,'marble')
        for s in(2.95,3.80,4.66):loz_panel(b,L-s,12.98,.32,r)
        # flashing and vent where the wing roof meets the wall
        for i in range(24):
            xa,xb=xe+1.0-(xe+1.0-xm)*i/24,xe+1.0-(xe+1.0-xm)*(i+1)/24;xa=min(xa,xe)
            if xa>xb:b.face([(xb,r-.24,rf(xb)-.46),(xa,r-.24,rf(xa)-.46),(xa,r,rf(xa)-.30),(xb,r,rf(xb)-.30)],'lib_white');b.face([(xb,r-.24,rf(xb)-.62),(xa,r-.24,rf(xa)-.62),(xa,r-.24,rf(xa)-.46),(xb,r-.24,rf(xb)-.46)],'lib_white')
        b.box(xe-.75,xe-.55,r-.22,r,10.35,10.62,'lib_zinc','n');b.box(xe-.55,xe-.45,r-.30,r,10.25,11.0,'lib_zinc','n')
    a=math.degrees(math.atan2(EV[1],EV[0]));Le=15.2
    with b.at(JR[0],JR[1],0,a):
        r=.08;b.fill([(x,r,z) for x,z in rect(0,Le-JL,0,H)],BR);b.box(0,Le-JL,r-.06,r+.3,H,H+.2,'marble','');b.face([(Le-JL,r+.29,12.9),(0,r+.29,12.9),(0,r+.29,H),(Le-JL,r+.29,H)],BR)
        for s in(.93,1.78,2.64):loz_panel(b,s,12.98,.32,r)
        b.face([(0,0,0),(0,r,0),(0,r,H+.1),(0,0,H+.1)],BR)
        xm=6.8+.3;k=4.35/7.35
        for i in range(24):
            xa,xb=[-1.0+(xm+1.0)*j/24 for j in(i,i+1)];xa=max(xa,0);g=lambda x:9.43+k*(x+1.2)
            if xb>xa:b.face([(xa,r-.24,g(xa)-.04),(xb,r-.24,g(xb)-.04),(xb,r,g(xb)+.12),(xa,r,g(xa)+.12)],'lib_white');b.face([(xa,r-.24,g(xa)-.2),(xb,r-.24,g(xb)-.2),(xb,r-.24,g(xb)-.04),(xa,r-.24,g(xa)-.04)],'lib_white')
    b.fill([(x,y,13.0) for x,y in((-HW,-TP+.2),(-HW,DB),(ND[0]+.3,ND[1]-.2),(NW[0]+.33,NW[1]+.02),(J[0]+.2,J[1]+.2))],'lib_flat');b.fill([(x,y,13.0) for x,y in((HW,-TP+.2),(JR[0]-.2,JR[1]+.2),(EE[0]-.3,EE[1]),(EN[0],EN[1]-.25),(HW,DB-.1))],'lib_flat')
    for p,q in((NW,ND),(ND,(-HW,DB)),((HW,DB),EN),(EN,EE)):
        p,q=(q,p);L=math.dist(p,q)
        if L>.5:
            aa=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
            with b.at(p[0],p[1],0,aa):
                xs=[L*(i+.5)/max(1,int(L/3.2)) for i in range(max(1,int(L/3.2)))];O=[rect(x-.6,x+.6,z,z+h) for x in xs for z,h in((4.4,2.2),(8.5,2.2))] if L>2 else [];wall(b,0,L,0,H,BR,O,rev=.16)
                for o in O:
                    c=(o[0][0]+o[1][0])/2;z=o[0][1];sash(b,o,.11,[c-.6,c,c+.6],[z,z+.55,z+1.1,z+1.65,z+2.2],1,detail=False);sill(b,c-.66,c+.66,z+.01,-.04,.16,.1)
                b.box(0,L,-.06,.3,H,H+.2,'marble','');b.face([(L,.29,12.9),(0,.29,12.9),(0,.29,H),(L,.29,H)],BR)
    tile_ends(b,[(-HW,0),(HW,0),(HW,DB),(-HW,DB)],1.17,FE+.475,True)
    e=1.17;hipq(b,(-HW-e,-e),(HW+e,-e),(HW+e,DB+e),(-HW-e,DB+e),FE+.44,4.65,posts=True)
    return b.build()
def loz_panel(b,x,z,h,y):
    """square white panel with a raised lozenge frame and a quatrefoil (lib13)"""
    b.box(x-h,x+h,y-.03,y,z-h,z+h,'marble','n');k=h*.94;i=h*.74
    b.fill([(x,y-.055,z-k),(x+k,y-.055,z),(x,y-.055,z+k),(x-k,y-.055,z)],'marble',[[(x,y-.055,z-i),(x+i,y-.055,z),(x,y-.055,z+i),(x-i,y-.055,z)]])
    for r,s in((k,1),(i,-1)):
        P=[(x,z-r),(x+r,z),(x,z+r),(x-r,z)]
        for j in range(4):
            p,q=P[j],P[(j+1)%4];f=[(p[0],y-.03,p[1]),(q[0],y-.03,q[1]),(q[0],y-.055,q[1]),(p[0],y-.055,p[1])];b.face(f if s>0 else f[::-1],'marble')
    for dx,dz in((.09,0),(-.09,0),(0,.09),(0,-.09)):b.push(Matrix.Translation((x+dx,y-.03,z+dz))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.075,0),(.075,.012),(.06,.02),(0,.02)],'marble',12);b.pop()
def creeper(name):
    """Boston ivy of the photos (lib13, lib14, lib15; sci05), part of the building since the campus is assembled from baked modules"""
    import os,plants
    o=plants.ivy(IVY,7,{2:245000,1:70000,0:26000}.get(int(os.environ.get('LV',2)),2500));o.name='ivy_'+name;return o
def build():
    R.seed(1931);O=[corner(),wings(),stack()]+inscription()+[creeper('library')]
    from thin import thin;return thin(O)
# ================= creeper and lamps for the other agents (local frame) =================
LAMPS=[(CX-1.94,-7.51,2.74),(CX+1.94,-7.51,2.74)]
def _ivy():
    I=[];add=lambda a,b_,z0,z1,h,d:I.append(dict(a=(round(a[0],3),round(a[1],3)),b=(round(b_[0],3),round(b_[1],3)),z0=z0,z1=z1,holes=[tuple(round(v,3) for v in q) for q in h],density=d))
    u=lambda x,y=0:(x+CX,y);A3=3.43;S=UI
    aw=[(S+c-1.03,S+c+1.03,8.45,10.76) for c in(-A3,0,A3)];mw=[(S+c-1.05,S+c+1.05,4.30,6.75) for c in(-A3,A3)]+[(S-1.05,S+1.05,3.45,6.56)];tw=[(S+c*3.36-.58,S+c*3.36+.58,12.4,14.38) for c in(-1,0,1)]
    add(u(-UI),u(UI),6.6,12.25,aw+mw,.92);add(u(-UI),u(UI),12.25,15.2,tw,.6);add(u(-UI),u(-1.3),4.4,6.6,[(x0,x1,z0,z1) for x0,x1,z0,z1 in mw[:1]],.35)
    s=S+1.3;add(u(1.3),u(UI),2.4,6.6,[(mw[1][0]-s,mw[1][1]-s,4.3,6.75)],.95)
    B0,J,NW,ND,E0,JR,EE,EN=cornerpts();t=lambda p:(p[0]+CX,p[1]);w=lambda c:[(c-.6,c+.6,*z) for z in WIN];LF=UB-UF
    add(u(UI),u(UF,-TP),.5,13.9,[],.97);add(u(UF,-TP),t(E0),.5,13.9,w(LF/2),.97);add(t(E0),t(JR),.5,13.9,[],.95)
    add(u(-UF,-TP),u(-UI),4.8,12.6,[],.28);add(u(-UB,-TP),u(-UF,-TP),5.0,6.2,[],.35);add(t(J),t(B0),5.0,6.2,[],.18)
    for k,d,z0,z1 in(('s1',.86,.3,9.3),('s2',.98,.2,9.4),('s3',.97,.2,9.4),('s4',.98,.2,9.4),('s5',.9,.2,9.2),('s6',.55,.2,8.4),('e',.25,.3,5.5)):
        h=[(c-AW,c+AW,3.45,AT) for c in ARCH.get(k,[])]+[(c-GW,c+GW,.62,2.62) for c in ground_ops(k)]
        if k=='s3':h.append((8.5-1.6,8.5+1.6,0,3.42))
        p,q=WL[k];add(loc(p),loc(q),z0,z1,h,d)
    p,q=WL['b'];v=lambda s:loc((p[0]+(q[0]-p[0])*s/_len('b'),p[1]+(q[1]-p[1])*s/_len('b')));add(v(.6),v(4.4),.3,6.6,[(2.87-.6-AW,2.87-.6+AW,3.45,AT)],.4)   # climber beside the first arch (lib18)
    return I
IVY=_ivy()
