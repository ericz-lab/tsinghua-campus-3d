"""Tsinghua Grand Auditorium. Own frame: origin = dome centre on the ground, main front facing -y.
All heights below are relative to the portico floor (FL = 2.1 m above ground); build() lifts everything by FL.
Dimensions come from a joint camera fit of three photos (aud13, aud15, aud24) scaled by the 3.8 m column spacing."""
from kit import *
import random
PLACE=(1.3,.9,3.1)
FL=2.1
PLAIN['copperseam']=((.062,.070,.056),.55,0)
PLAIN['bronzedoor']=((.032,.028,.028),.42,.30)
PLAIN['lampiron']=((.030,.034,.034),.5,.25)
PLAIN['ventdark']=((.010,.010,.011),.8,0)
X=10.15            # half width of front block and south arm
XP=6.08            # half width of the marble portico
YF=-22.6;YW=-22.05 # brick front, marble wall behind the columns
YG=-15.2;YN=14.2   # south gable, north gable
AX=14.9;AY=10.4    # east/west arms
F=10.37;A=4.82     # drum: half flats, half length of the long faces
COL=(-5.7,-1.9,1.9,5.7);YC=-22.54
S='stucco';M='marble';BR='w_brick_hall';SIZE[BR]=2;G='granite'
R=random.Random(7)
# ---------------------------------------------------------------- helpers
def tilt(b,y=0):
    """frame whose x-y plane is the wall plane (x, z) and whose +z points out of the wall (-y)"""
    b.push(Matrix.Translation((0,y,0))@Matrix.Rotation(math.pi/2,4,'X'));return b
def vsweep(b,*a):
    """sweep whose stone grain follows the path (jambs): swaps the texture axes of the new faces"""
    n=len(b.uv);b.sweep(*a);b.uv[n:]=[[(v,u) for u,v in f] for f in b.uv[n:]]
def axis_y(b,x,y,z):
    """frame whose z axis runs along +y (into the wall)"""
    b.push(Matrix.Translation((x,y,z))@Matrix.Rotation(-math.pi/2,4,'X'));return b
def axis_out(b,x,y,z):
    """frame whose z axis runs along -y (out of the wall); its x-y plane is the wall plane"""
    b.push(Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'X'));return b
def bracket(b,prof,x0,x1,m):
    """prof: CCW list (out,z) seen with out to the right; extruded along local x; out = -y"""
    n=len(prof);P=lambda x,p:(x,-p[0],p[1])
    b.fill([P(x1,p) for p in prof][::-1],m);b.fill([P(x0,p) for p in prof],m)
    for i in range(n):
        p,q=prof[i],prof[(i+1)%n];b.face([P(x0,p),P(x1,p),P(x1,q),P(x0,q)],m)
def frames(path,off,closed=False):
    """segments of the path moved outwards by off: (x,y,angle,length)"""
    P=[V((p[0],p[1])) for p in path];n=len(P);O=[]
    nd=lambda a,c:(lambda d:V((d.y,-d.x)))((c-a).normalized())
    for i in range(n):
        pr=nd(P[i-1],P[i]) if closed or i>0 else None;nx=nd(P[i],P[(i+1)%n]) if closed or i<n-1 else None
        a=pr or nx;c=nx or pr;s=a+c;O.append(P[i]+s/max(s.length_squared,1e-6)*2*off)
    for i in range(n if closed else n-1):
        p,q=O[i],O[(i+1)%n];d=q-p
        yield p.x,p.y,math.degrees(math.atan2(d.y,d.x)),d.length
def along(b,path,off,pitch,fn,closed=False,minlen=0,margin=0):
    for x,y,r,l in frames(path,off,closed):
        l2=l-2*margin
        if l2<max(minlen,pitch*.6):continue
        n=max(1,round(l2/pitch));p=l2/n
        with b.at(x,y,0,r):
            for i in range(n):fn(margin+p*(i+.5))
def slab(b,x0,x1,y0,y1,z0,z1,ch=.018,sides=True,back=False):
    """one granite slab (front at y0) with a worn nose; UVs keep it inside one block of the texture"""
    r=R.randrange(6);c=R.randrange(3);u0=(c-.5*(r%2))/3+.006;v0=1-(r+1)/6+.006;w=min(1/3-.012,(x1-x0)/4);sc=w/(x1-x0)
    def q(p,vf):b.face(p,G,[(u0+(a[0]-x0)*sc,v0+vf(a)) for a in p])
    q([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1-ch),(x0,y0,z1-ch)],lambda a:(a[2]-z0)/4)
    q([(x0,y0,z1-ch),(x1,y0,z1-ch),(x1,y0+ch,z1),(x0,y0+ch,z1)],lambda a:.03+(a[1]-y0)/4)
    if y1-y0>.62:b.face([(x0,y0+ch,z1),(x1,y0+ch,z1),(x1,y1,z1),(x0,y1,z1)],G)
    else:q([(x0,y0+ch,z1),(x1,y0+ch,z1),(x1,y1,z1),(x0,y1,z1)],lambda a:(a[1]-y0)/4)
    if sides:
        b.face([(x0,y1,z0),(x0,y0,z0),(x0,y0,z1-ch),(x0,y0+ch,z1),(x0,y1,z1)],G);b.face([(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0+ch,z1),(x1,y0,z1-ch)],G)
def course(b,x0,x1,y0,y1,z0,z1,lo=1.7,hi=3.3):
    """a run of slabs of uneven length with open joints and tiny settlement"""
    x=x0
    while x<x1-1e-6:
        l=R.uniform(lo,hi)
        if x1-(x+l)<lo*.7:l=x1-x
        dz=R.uniform(-.004,.004);dy=R.uniform(-.006,.006);slab(b,x+.004,x+l-.004,y0+dy,y1,z0-.02,z1+dz);x+=l
def coping(b,T,Bm,y0,y1,m=S,block=1.55,gap=.012):
    """stone coping from matching top and bottom outlines (x,z); real blocks with open joints over a set-back core"""
    for i in range(len(T)-1):
        t0,t1,b0,b1=[V((p[0],p[1])) for p in(T[i],T[i+1],Bm[i],Bm[i+1])];n=max(1,round((t1-t0).length/block))
        for k in range(n):
            g0=gap/2/(t1-t0).length if k else 0;g1=gap/2/(t1-t0).length if k<n-1 else 0
            f=lambda a,c,t:tuple(a+(c-a)*t);u,w=k/n+g0,(k+1)/n-g1;e=R.uniform(-.004,.004)
            b.xz([f(b0,b1,u),f(b0,b1,w),f(t0,t1,w),f(t0,t1,u)],y0+e,y1,m)
        ins=.02;c=lambda p,q:(p.x+(q.x-p.x)*ins*2,p.y+(q.y-p.y)*ins*2)
        b.xz([c(b0,t0),c(b1,t1),c(t1,b1),c(t0,b0)],y0+ins,y1-ins,G)
def soldier(b,x0,x1,y,z0,z1,m=BR):
    """brick-on-end course: texture turned by 90 degrees"""
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,[(z0/2,x0/2),(z0/2,x1/2),(z1/2,x1/2),(z1/2,x0/2)])
def tiles(b,O,U,Vd,wu,lv,vr=None,m='tile_orange'):
    """Roman tiles with real barrels. O upper left corner, U along the ridge, Vd down the slope, vr(u) -> (v0,v1) clips a column"""
    O,U,Vd=V(O),V(U).normalized(),V(Vd).normalized();N=U.cross(-Vd);pt,pr=.26,.325
    prof=[(0,0),(.09,.026),(.2,.047),(.31,.055),(.42,.047),(.53,.026),(.62,0),(.81,-.011),(1,0)]
    us=[];k=0
    while k*pt<wu-1e-6:
        for f,h in prof[:-1]:
            if (k+f)*pt<wu:us.append(((k+f)*pt,h))
        k+=1
    us.append((wu,0));vr=vr or(lambda u:(0,lv));rows=math.ceil(lv/pr)
    P=lambda u,v,h:O+U*u+Vd*v+N*h
    for (u0,h0),(u1,h1) in zip(us,us[1:]):
        a0,a1=vr(u0);c0,c1=vr(u1)
        for r in range(rows):
            cl=lambda v,lo,hi:min(max(v,lo),hi);v0,v1=r*pr,(r+1)*pr
            p0,q0,p1,q1=cl(v0,a0,a1),cl(v1,a0,a1),cl(v0,c0,c1),cl(v1,c0,c1)
            if q0-p0<1e-4 and q1-p1<1e-4:continue
            l=lambda v:(v-v0)/pr*.024
            q=[P(u0,q0,h0+l(q0)),P(u1,q1,h1+l(q1)),P(u1,p1,h1+l(p1)),P(u0,p0,h0+l(p0))]
            uv=[(u0/2.6,-q0/2.6),(u1/2.6,-q1/2.6),(u1/2.6,-p1/2.6),(u0/2.6,-p0/2.6)]
            if q0-p0<1e-4:q,uv=q[1:],uv[1:]
            elif q1-p1<1e-4:q,uv=[q[0],q[2],q[3]],[uv[0],uv[2],uv[3]]
            b.face(q,m,uv,True)
            if q0-v1>-1e-6 and q1-v1>-1e-6:b.face([P(u0,v1,h0),P(u1,v1,h1),P(u1,v1,h1+.024),P(u0,v1,h0+.024)],m,[(u0/2.6,-(v1-.02)/2.6),(u1/2.6,-(v1-.02)/2.6),(u1/2.6,-(v1-.03)/2.6),(u0/2.6,-(v1-.03)/2.6)])
# ---------------------------------------------------------------- order
def shaft(b,x,y,z0,z1,r0,r1,m=S,n=24):
    """24 flutes with fillets, rounded flute ends, entasis"""
    per=[(0,0),(.12,0),(.2,.55),(.34,.9),(.5+.06,1),(.72+.06,.9),(.92,.55),(1,0)][:-1]
    H=z1-z0;zs=[z0,z0+.05,z0+.09,z0+.12,z0+.16,z0+.22]+[z0+.22+(H-.44)*i/9 for i in range(1,10)]+[z1-.16,z1-.12,z1-.09,z1-.05,z1]
    def rad(z):
        t=(z-z0)/H;e=0 if t<.3 else ((t-.3)/.7)**1.7
        q=r0+(r1-r0)*e;d=min(z-z0,z1-z)
        return q+(.045*(1-d/.06)**2 if d<.06 else 0)
    def dep(z):
        d=min(z-z0,z1-z)-.085
        return 0 if d<=0 else .040*min(1,math.sqrt(max(0,1-(1-min(d,.12)/.12)**2)))
    ring=[(2*math.pi*(k+f)/n,h) for k in range(n) for f,h in per];N=len(ring)
    pt=lambda z,i:(lambda t,h:(x+(rad(z)-dep(z)*h)*math.cos(t),y+(rad(z)-dep(z)*h)*math.sin(t),z))(*ring[i%N])
    for a,c in zip(zs,zs[1:]):
        for i in range(N):
            u0,u1=ring[i][0]*r0/4,(ring[i+1][0] if i<N-1 else 2*math.pi)*r0/4
            b.face([pt(a,i),pt(a,i+1),pt(c,i+1),pt(c,i)],m,[(u0+x*.13,a/4),(u1+x*.13,a/4),(u1+x*.13,c/4),(u0+x*.13,c/4)],ring[i%N][1]+ring[(i+1)%N][1]>0)
def arcp(cx,cz,r,a0,a1,n=8,rz=None):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+(rz or r)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def base(b,x,y):
    b.box(x-.6,x+.6,y-.6,y+.45,0,.11,S,'b')
    b.lathe([(.555,.11)]+arcp(.52,.18,.07,-80,80)+[(.505,.255),(.505,.27)]+[(.505-.045*math.sin(math.pi*i/8)-.012*i/8,.27+.055*i/8) for i in range(1,9)]+[(.495,.335)]+arcp(.485,.372,.037,-80,80,6)+[(.472,.412),(.472,.43)],S,64,x,y)
def volute(b,cx,cz,y,s,R0=.225,turns=2.6,m=S):
    k=math.log(R0/.042)/(2*math.pi*turns);n=int(turns*22)
    pt=lambda f,o=0:(cx+s*(R0*math.exp(-k*f)-o)*math.sin(f),cz+(R0*math.exp(-k*f)-o)*math.cos(f))
    c=[pt(2*math.pi*i/26) for i in range(26)];c=c[::-1] if s>0 else c
    b.fill([(p[0],y,p[1]) for p in c],m)
    w=lambda f:.034*math.exp(-k*f*.8)+.004;h=.032
    for i in range(n):
        f,g=2*math.pi*turns*i/n,2*math.pi*turns*(i+1)/n;a,e,c1,d=pt(f),pt(g),pt(g,w(g)),pt(f,w(f))
        Q=[[(*a,-h),(*e,-h),(*c1,-h),(*d,-h)],[(*a,.04 if f<2*math.pi else 0),(*e,.04 if f<2*math.pi else 0),(*e,-h),(*a,-h)],[(*c1,0),(*d,0),(*d,-h),(*c1,-h)]]
        for q in Q:
            q=[(p[0],y+p[2],p[1]) for p in q];b.face(q if s<0 else q[::-1],m,smooth=False)
    axis_out(b,cx,y,cz);b.lathe([(.05,0),(.05,.03),(.034,.045),(0,.05)],m,14);b.pop()
    axis_y(b,cx,y,cz-.018);b.lathe([(0,.012),(.182,.012),(.19,.02),(.19,.06),(.17,.12),(.135,.25),(.125,.34),(.14,.345),(.14,.40),(.125,.405),(.135,.5),(.17,.63),(.198,.7),(.198,.75),(0,.75)],m,24);b.pop()
def capital(b,x,y):
    zt=7.90;yf=y-.40
    b.lathe([(.385,7.36),(.41,7.375),(.418,7.395),(.41,7.415),(.392,7.42),(.392,7.47)]+[(.392+.085*math.sin(math.pi/2*i/6),7.47+.12*(1-math.cos(math.pi/2*i/6))) for i in range(1,7)]+[(.477,7.63)],S,48,x,y)
    for i in range(22):   # egg and dart on the echinus
        t=2*math.pi*(i+.5)/22
        if math.sin(t)<.35:b.lathe([(0,7.475),(.026,7.49),(.043,7.52),(.050,7.555),(.046,7.59),(.03,7.615),(0,7.62)],S,8,x+.435*math.cos(t),y+.435*math.sin(t));t+=math.pi/22;b.ball(.016,x+.44*math.cos(t),y+.44*math.sin(t),7.55,S,6)
    for i in range(40):
        t=2*math.pi*i/40
        if math.sin(t)<.3:b.ball(.015,x+.418*math.cos(t),y+.418*math.sin(t),7.395,S,6)
    cz=7.90-.105-.225
    for s in(-1,1):volute(b,x+s*.365,cz,yf,s)
    # channel between the volutes with its two fillets, lower one sagging
    b.box(x-.37,x+.37,yf,y+.35,7.655,7.80,S)
    b.box(x-.37,x+.37,yf-.032,yf,7.762,7.796,S,'n')
    n=10;sg=lambda i:7.655-.028*math.sin(math.pi*i/n);px=lambda i:x-.30+.60*i/n
    for i in range(n):
        b.face([(px(i),yf-.032,sg(i)),(px(i+1),yf-.032,sg(i+1)),(px(i+1),yf-.032,sg(i+1)+.032),(px(i),yf-.032,sg(i)+.032)],S)
        b.face([(px(i),yf+.05,sg(i)),(px(i+1),yf+.05,sg(i+1)),(px(i+1),yf-.032,sg(i+1)),(px(i),yf-.032,sg(i))],S)
        b.face([(px(i),yf-.032,sg(i)+.032),(px(i+1),yf-.032,sg(i+1)+.032),(px(i+1),yf,sg(i+1)+.032),(px(i),yf,sg(i)+.032)],S)
    for i in range(5):   # palmette leaves in the corners between channel and echinus
        for s in(-1,1):
            c=(x+s*(.17+.024*i),yf-.02,7.62-.017*i);b.ball(.02-.002*i,*c,S,6)
    # abacus: ogee slab with a flower
    e=.50;b.sweep([(x-e,y+.45),(x-e,y-e+.06),(x+e,y-e+.06),(x+e,y+.45)],[(-.05,7.79),(-.04,7.80),(.0,7.82),(.03,7.85),(.045,7.856),(.045,zt)],S);b.fill([(x-e-.045,y-e+.015,zt),(x+e+.045,y-e+.015,zt),(x+e+.045,y+.45,zt),(x-e-.045,y+.45,zt)],S);b.fill([(x+e+.05,y+.45,7.795),(x+e+.0,y-e+.06,7.795),(x-e,y-e+.06,7.795),(x-e-.05,y+.45,7.795)],S)
    axis_out(b,x,y-e+.015,7.845);b.lathe([(.055,-.03),(.06,.02),(.03,.05),(0,.055)],S,12)
    for i in range(6):
        t=math.pi*i/3+.5;b.ball(.026,.05*math.cos(t),.05*math.sin(t),.03,S,6)
    b.pop()
# ---------------------------------------------------------------- portico bay
def door(b,cx):
    hw=.965;zs=3.12;yr=.36
    # leaves
    y=YW+yr-.02;b.box(cx-hw,cx+hw,y+.06,y+.1,0,2.84,'bronzedoor','btn');b.box(cx-hw,cx+hw,y-.004,y+.07,2.79,2.845,'bronzedoor','n')
    for s in(-1,1):
        x0,x1=(cx-hw,cx-.008) if s<0 else (cx+.008,cx+hw);c=(x0+x1)/2-s*.01
        P=[rect(c-.205,c+.205,z-.205,z+.205) for z in(.66,1.205,1.75,2.295)]
        b.fill([(x,y,z) for x,z in rect(x0,x1,.02,2.80)],'bronzedoor',[[(x,y,z) for x,z in h] for h in P])
        b.face([(x1,y,.02),(x1,y+.08,.02),(x1,y+.08,2.8),(x1,y,2.8)],'bronzedoor');b.face([(x0,y+.08,.02),(x0,y,.02),(x0,y,2.8),(x0,y+.08,2.8)],'bronzedoor')
        tilt(b,y)
        fr=[(.0,0),(.0,.012),(-.012,.018),(-.026,.012),(-.026,-.0)]
        b.sweep([(x0+.1,.32),(x1-.1,.32),(x1-.1,2.71),(x0+.1,2.71)],[(.012,0),(.012,.008),(-.012,.008),(-.012,0)],'bronzedoor',True)
        b.sweep([(x0+.03,.05),(x1-.03,.05),(x1-.03,.26),(x0+.03,.26)],[(.01,0),(.01,.007),(-.01,.007),(-.01,0)],'bronzedoor',True)
        for z in(.66,1.205,1.75,2.295):
            q=[(c-.205,z-.205),(c+.205,z-.205),(c+.205,z+.205),(c-.205,z+.205)]
            b.sweep(q,[(.035,0),(.032,.014),(.015,.02),(0,.012),(-.0,-.03),(-.02,-.034),(-.028,-.05)],'bronzedoor',True)
            b.push(Matrix.Translation((c,z,-.05)))
            b.lathe([(.165,0),(.163,.014),(.150,.022),(.137,.014),(.130,.005),(.110,.007),(.10,.015),(.09,.007),(.085,.004),(.05,.007),(.043,.017),(.025,.024),(0,.025)],'bronzedoor',28)
            for i in range(8):
                t=math.pi*i/4;b.push(Matrix.Rotation(t,4,'Z'));b.fill([(.06,-.012,.010),(.088,-.018,.013),(.1,0,.016),(.088,.018,.013),(.06,.012,.010)],'bronzedoor');b.pop()
            b.pop()
        b.pop()
        b.box(cx+s*.05-.01,cx+s*.05+.01,y-.006,y,1.22,1.48,'bronze','n')
    # transom
    b.box(cx-hw,cx+hw,YW+.10,y+.1,2.84,3.12,S,'n')
    b.sweep([(cx-hw,YW+.10),(cx+hw,YW+.10)],[(0,2.84),(.03,2.84),(.03,2.96),(.05,2.965),(.05,3.0),(.075,3.03),(.085,3.075),(.085,3.10),(0,3.12)],S)
    for i in range(22):b.ball(.018,cx-hw+.045+i*(2*hw-.09)/21,YW+.052,2.98,S,6)
    # fan light
    yg=YW+.24;H=arch(cx-hw,cx+hw,3.12,zs+.001,24)[2:];b.fill([(x,yg+.06,z) for x,z in H],'glass')
    ax=lambda r,t:(cx+r*math.cos(t),yg,zs+r*math.sin(t))
    def arc(r,rad,t0=0,t1=math.pi,n=28):
        for i in range(n):b.tube(ax(r,t0+(t1-t0)*i/n),ax(r,t0+(t1-t0)*(i+1)/n),rad,'bronze',5)
    b.fill([ax(.965,math.pi*i/24) for i in range(25)],'bronze',[[ax(.90,.02+(math.pi-.04)*i/24) for i in range(25)]])
    b.box(cx-hw,cx+hw,yg-.02,yg+.03,3.12,3.165,'bronze','n')
    arc(.90,.014);arc(.70,.012);arc(.20,.014,n=12);arc(.11,.011,n=10)
    n=17
    for i in range(n):
        t=math.pi*(i+.5)/n;b.tube(ax(.20,t),ax(.70,t),.0115,'bronze',5)
        if i<n-1:   # small scallops between the bars
            c=ax(.70,math.pi*(i+1)/n);d=.70*math.pi/n/2;tt=math.pi*(i+1)/n
            pp=[(c[0]+d*math.cos(tt+q)*1.0+0,yg,c[2]+d*math.sin(tt+q)) for q in(-math.pi/2,-math.pi/4,0,math.pi/4,math.pi/2)]
            for p,q in zip(pp,pp[1:]):b.tube(p,q,.009,'bronze',4)
    for i in range(9):
        t=math.pi*(i+.5)/9;c=ax(.81,t);b.ball(.022,*c,'bronze',8)
    for s in(-1,0,1):
        c=(cx+s*.085,yg-.005,zs+.075+(.03 if s==0 else 0))
        axis_out(b,*c);b.lathe([(.045,0),(.045,.012),(.03,.012),(.03,0)],'bronze',12);b.pop()
    # archivolt with its reveal, plinth blocks
    o=arch(cx-hw,cx+hw,.30,zs,28);path=o[1:]+o[:1];tilt(b,YW)
    vsweep(b,path,[(.34,0),(.34,.085),(.325,.10),(.30,.105),(.285,.09),(.275,.062),(.25,.055),(.05,.055),(.04,.04),(.012,.04),(0,.028),(0,-yr)],S)
    b.pop()
    for s in(-1,1):b.box(cx+s*hw,cx+s*(hw+.36),YW-.075,YW+yr,0,.30,S,'bn')
    b.box(cx-hw-.02,cx+hw+.02,YW-.02,YW+yr+.1,-.02,.035,G,'bn')
def console(b,cx,yw,zt,h,w,d,m=S):
    pr=[(0,zt-h*.98)]+[(d*.40+d*.16*math.cos(math.radians(a)),zt-h*.80+h*.18*math.sin(math.radians(a))) for a in range(-110,60,24)]+[(d*.52,zt-h*.52)]+[(d*.78+d*.22*math.cos(math.radians(a)),zt-h*.28+h*.22*math.sin(math.radians(a))) for a in range(-70,80,25)]+[(d*.95,zt),(0,zt)]
    with b.at(0,yw,0):
        bracket(b,pr,cx-w/2,cx+w/2,m);pr2=[(p[0]+.018,p[1]) for p in pr[1:-2]];
        bracket(b,[(0,pr2[0][1]+.03)]+pr2+[(0,zt-.02)],cx-w*.18,cx+w*.18,m)
        for s in(-1,1):
            for (o,z,r) in((d*.78,zt-h*.28,h*.13),(d*.40,zt-h*.80,h*.09)):b.tube((cx+s*w/2,-o,z),(cx+s*(w/2+.014),-o,z),r,m,10)
def balcony(b,cx):
    d=.46;y0=YW-d;hw=.955
    b.box(cx-hw+.05,cx+hw-.05,y0+.045,YW,4.88,5.72,M,'btn')
    for s in(-1,1):
        x0,x1=sorted((cx+s*hw,cx+s*(hw-.20)));b.box(x0,x1,y0,y0+.2,4.88,5.72,S,'bt');b.box(x0+(.0 if s<0 else .15),x1-(.15 if s<0 else .0),y0+.2,YW,4.88,5.72,S,'btn')
    b.box(cx-hw+.2,cx+hw-.2,y0,y0+.05,5.62,5.72,S,'btn');b.box(cx-hw+.2,cx+hw-.2,y0,y0+.05,4.88,4.97,S,'bn')
    P=[(cx-hw,YW),(cx-hw,y0),(cx+hw,y0),(cx+hw,YW)]
    b.sweep(P,[(0,5.70),(.03,5.72),(.05,5.76),(.085,5.785),(.095,5.80),(.095,5.845),(.07,5.86),(-.3,5.865)],S)
    b.fill([(cx-hw,y0,5.862),(cx+hw,y0,5.862),(cx+hw,YW,5.862),(cx-hw,YW,5.862)],S)
    b.sweep(P,[(-.3,4.74),(.06,4.745),(.075,4.76),(.075,4.80),(.05,4.83),(.03,4.87),(0,4.89)],S);b.fill([(cx-hw,YW,4.742),(cx+hw,YW,4.742),(cx+hw,y0,4.742),(cx-hw,y0,4.742)],S)
    # carved front: interlaced rings with a flower in each eye
    nx,nz=7,3;w=1.51;h=.65
    for i in range(nx):
        for j in range(nz):
            x=cx-w/2+w*(i+.5)/nx;z=4.97+h*(j+.5)/nz;axis_out(b,x,y0+.045,z)
            b.lathe([(.122,0),(.120,.028),(.104,.028),(.100,0)],S,16);b.lathe([(.045,0),(.042,.022),(.02,.034),(0,.036)],S,8)
            for q in range(4):
                t=math.pi/4+math.pi/2*q;b.push(Matrix.Rotation(t,4,'Z'));b.fill([(.045,-.012,.012),(.075,-.02,.02),(.095,0,.02),(.075,.02,.02),(.045,.012,.012)],S);b.pop()
            b.pop()
    for i in range(1,nx):
        for j in range(1,nz):
            axis_out(b,cx-w/2+w*i/nx,y0+.045,4.97+h*j/nz);b.lathe([(.03,0),(.022,.024),(0,.028)],S,4);b.pop()
    for s in(-1,1):console(b,cx+s*(hw-.12),YW,4.745,.30,.19,.40)
def upper_window(b,cx):
    hw=.645;z0,z1=5.80,7.40;o=rect(cx-hw,cx+hw,z0,z1)
    window(b,o,YW+.16,'frame_dark',4,3,.055,.032,.05)
    path=[(cx+hw,5.86),(cx+hw,z1),(cx-hw,z1),(cx-hw,5.86)];tilt(b,YW)
    vsweep(b,path,[(.24,0),(.24,.055),(.225,.07),(.20,.07),(.185,.05),(.14,.045),(.13,.03),(.055,.03),(.05,.045),(.02,.045),(0,.03),(0,-.18)],S)
    b.pop()
    for s in(-1,1):   # beads and the ears at the head
        for i in range(21):b.ball(.021,cx+s*(hw+.092),YW-.034,5.92+i*.074,S,6)
        x0,x1=sorted((cx+s*(hw+.239),cx+s*(hw+.31)));b.box(x0,x1,YW-.055,YW,7.33,7.64,S,'n')
    for i in range(18):
        x=cx-hw+.035+i*(2*hw-.07)/17
        if abs(x-cx)>.17:b.ball(.021,x,YW-.034,z1+.092,S,6)
    # keystone cartouche
    with b.at(0,YW,0):
        bracket(b,[(0,7.36),(.09,7.37),(.115,7.42),(.10,7.50),(.115,7.60),(.17,7.68),(.18,7.735),(.15,7.77),(0,7.77)],cx-.135,cx+.135,S)
        for s in(-1,1):b.tube((cx+s*.135,-.115,7.70),(cx+s*.165,-.115,7.70),.055,S,10);b.tube((cx+s*.135,-.07,7.42),(cx+s*.155,-.07,7.42),.04,S,10)
        b.box(cx-.19,cx+.19,-.20,0,7.77,7.82,S,'n')
    axis_out(b,cx,YW-.10,7.55);b.lathe([(.075,0),(.07,.022),(.04,.04),(0,.045)],S,12);b.pop()
def portico(b):
    D=(-3.8,0,3.8);ops=[]
    for c in D:ops+=[arch(c-.965,c+.965,0,3.12,28),rect(c-.645,c+.645,5.80,7.40)]
    # marble wall behind the columns: the notch for doors starts at the floor
    out=[(-XP-.1,0)]
    for c in D:out+=[(c-.965,0),(c-.965,3.12)]+[(c+.965*math.cos(math.pi*(1-i/28)),3.12+.965*math.sin(math.pi*i/28)) for i in range(1,28)]+[(c+.965,3.12),(c+.965,0)]
    out+=[(XP+.1,0),(XP+.1,8.0),(-XP-.1,8.0)]
    b.fill([(x,YW,z) for x,z in out],M,[[(x,YW,z) for x,z in o] for o in ops[1::2]])
    for c in D:
        b.box(c-.965,c+.965,YW+.55,YW+.6,0,8,'ventdark','btnew');door(b,c);balcony(b,c);upper_window(b,c)
    b.sweep([(-XP-.1,YW),(-3.8-.965-.36,YW)],[(.05,0),(.05,.26),(.03,.29),(0,.30)],S)   # wall base between the openings
    for a in(-3.8+1.325,1.325):b.sweep([(a,YW),(a+1.15,YW)],[(.05,0),(.05,.26),(.03,.29),(0,.30)],S)
    b.sweep([(3.8+.965+.36,YW),(XP+.1,YW)],[(.05,0),(.05,.26),(.03,.29),(0,.30)],S)
    for x in COL:base(b,x,YC);shaft(b,x,YC,.43,7.40,.45,.385)
    # architrave beam soffit, with a sunk panel between the columns
    y0=-22.95;b.face([(-XP,YW,7.9),(XP,YW,7.9),(XP,y0,7.9),(-XP,y0,7.9)],S)
    for c in D:
        for (x0,x1,ya,yb_) in((c-1.25,c+1.25,y0+.13,y0+.17),(c-1.25,c+1.25,YW-.17,YW-.13),(c-1.25,c-1.21,y0+.17,YW-.17),(c+1.21,c+1.25,y0+.17,YW-.17)):b.box(x0,x1,ya,yb_,7.875,7.9,S,'t')
    b.box(-XP-.03,XP+.03,y0+.4,YF+.05,8.4,10.16,M,'btn');b.box(-XP,XP,y0,YF+.05,7.9,10.16,M,'btn')
# ---------------------------------------------------------------- entablature
ARCHI=[(0,7.895),(.02,7.90),(.02,8.06),(.045,8.065),(.045,8.25),(.055,8.26),(.075,8.285),(.09,8.32),(.115,8.37),(.12,8.40),(.14,8.405),(.14,8.47),(0,8.50)]
FRONT=[(-X,YG+.1),(-X,YF),(-XP,YF),(-XP,-22.95),(XP,-22.95),(XP,YF),(X,YF),(X,YG+.1)]
def cornice(b):
    b.sweep(FRONT,ARCHI,S)
    prof=[(0,9.08),(.035,9.09),(.05,9.12),(.09,9.16),(.10,9.165),(.10,9.305),(.20,9.31),(.205,9.33),(.225,9.37),(.265,9.415),(.28,9.42),(.28,9.70),(.30,9.705),(.30,9.73),(.80,9.735),(.80,9.705),(.825,9.705),(.825,9.845),(.84,9.85),(.845,9.875)]+[(.845+.095*(i/6),9.875+.13*(i/6)-.02*math.sin(2*math.pi*i/6)) for i in range(1,7)]+[(.95,10.01),(.95,10.06),(.6,10.09),(-.02,10.16)]
    b.sweep(FRONT,prof,S)
    along(b,FRONT,.10,.145,lambda x:b.box(x-.045,x+.045,-.085,0,9.172,9.306,S,'nt'))
    along(b,FRONT,.225,.145,lambda x:b.ball(.024,x,-.012,9.364,S,6),minlen=.3)
    mod=[(0,9.50)]+[(.12+.055*math.sin(math.radians(a)),9.545-.055*math.cos(math.radians(a))) for a in(-20,0,30,60)]+[(.23,9.575),(.33,9.555)]+[(.415+.065*math.cos(math.radians(a)),9.61+.07*math.sin(math.radians(a))) for a in(-90,-50,-10,40)]+[(.465,9.70),(0,9.70)]
    def m(x):
        bracket(b,mod,x-.10,x+.10,S);b.box(x-.118,x+.118,-.49,0,9.697,9.732,S,'nt')
        for s in(-1,1):b.tube((x+s*.10,-.415,9.61),(x+s*.112,-.415,9.61),.045,S,8)
    along(b,FRONT,.28,.655,m,minlen=.6,margin=.06)
# plain bands round the arms and the stage
SX0,SX1,YS=-10.6,9.4,21.9
RING=[(X,YG),(AX,YG),(AX,AY),(X,AY),(X,YN),(SX1,YN),(SX1,YS),(SX0,YS),(SX0,YN),(-X,YN),(-X,AY),(-AX,AY),(-AX,YG),(-X,YG)]
def bands(b):
    b.sweep(RING,[(0,7.95),(.05,7.955),(.05,8.44),(.08,8.47),(.08,8.54),(0,8.58)],S)
    b.sweep(RING,[(0,9.74),(.06,9.745),(.06,10.02),(.09,10.04),(.09,10.10),(0,10.12)],S)
    full=RING+FRONT[1:-1]
    b.sweep(full,[(.10,-FL),(.10,-.16),(.085,-.12),(.085,-.03),(.05,0),(0,.03)],G,True)
# ---------------------------------------------------------------- brick body
def panel_wall(b,x0,x1,z0,z1,y,px0,px1,ops=(),lo=.12,mid=5.50,hi=7.28,d0=.035,d1=.075):
    """brick wall with the shallow sunk panel seen on both sides of the portico; the lower part lies a little deeper"""
    P=rect(px0,px1,lo,hi);b.fill([(x,y,z) for x,z in rect(x0,x1,z0,z1)],BR,[[(x,y,z) for x,z in P]])
    f=lambda x,d,z:(x,y+d,z);b.face([f(px0,d0,mid),f(px1,d0,mid),f(px1,d0,hi),f(px0,d0,hi)],BR)
    for (za,zb,d) in((lo,mid,d1),(mid,hi,d0)):
        b.face([f(px0,0,za),f(px0,d,za),f(px0,d,zb),f(px0,0,zb)],BR);b.face([f(px1,d,za),f(px1,0,za),f(px1,0,zb),f(px1,d,zb)],BR)
    b.face([f(px0,0,hi),f(px0,d0,hi),f(px1,d0,hi),f(px1,0,hi)],BR);b.face([f(px0,d0,mid),f(px0,d1,mid),f(px1,d1,mid),f(px1,d0,mid)],BR);b.face([f(px0,d1,lo),f(px0,0,lo),f(px1,0,lo),f(px1,d1,lo)],BR)
    wall(b,px0,px1,lo,mid,BR,list(ops),y+d1,.2)
def low_window(b,x0,x1,z0,z1,y,cols=4,rows=4,grille=True):
    o=rect(x0,x1,z0,z1);window(b,o,y+.13,'frame_dark',cols,rows,.06,.03,.05)
    b.box(x0-.06,x1+.06,y-.05,y+.14,z0-.09,z0+.005,S,'n')
    n=round((x1-x0)/.075);k=[x0+(x1-x0)*(i+.5)/n for i in range(n)]
    with b.at(0,y-.004,0):   # flat brick arch, bricks on end
        soldier(b,x0-.06,x1+.06,0,z1,z1+.24)
def vent(b,x0,x1,z0,z1,y):
    y-=.10;b.box(x0-.09,x1+.09,y-.03,y,z1,z1+.09,G,'n');b.box(x0-.09,x1+.09,y-.045,y,z0-.07,z0,G,'n')
    for s in((x0-.09,x0),(x1,x1+.09)):b.box(*s,y-.03,y,z0,z1,G,'nbt')
    b.face([(x0,y-.004,z0),(x1,y-.004,z0),(x1,y-.004,z1),(x0,y-.004,z1)],'ventdark')
    for i in range(1,9):x=x0+(x1-x0)*i/9;b.box(x-.009,x+.009,y-.028,y-.004,z0,z1,'iron','nbt')
    b.box(x0,x1,y-.024,y-.004,(z0+z1)/2-.012,(z0+z1)/2+.012,'iron','n')
def gable(b,y,hw,z0,th,flat,ops=(),apex=18.63,sh=13.63,wall_=True,cap=.42):
    sl=(apex-sh)/(hw-flat);vt=cap*math.sqrt(1+sl*sl);zb=sh-.34;xb=(apex-vt-zb)/sl;ov=.12
    T=[(-hw-ov,sh),(-hw+flat,sh),(0,apex),(hw-flat,sh),(hw+ov,sh)];Bm=[(-hw-ov,zb),(-xb,zb),(0,apex-vt),(xb,zb),(hw+ov,zb)]
    poly=[(-hw,z0),(hw,z0),(hw,zb+.05),(xb,zb+.05),(0,apex-vt+.05),(-xb,zb+.05),(-hw,zb+.05)]
    if wall_:wall(b,0,0,0,0,BR,list(ops),y,.0005,poly=poly)
    b.fill([(max(-hw+.45,min(hw-.45,x)),y+th,z) for x,z in poly][::-1],BR)
    coping(b,T,Bm,y-.12,y+th+.06)
    w=.62;zz=apex-vt-w*sl*1.0;b.xz([(-w,zz),(w,zz),(0,apex-vt+.02)],y-.085,y+.05,S)
def arm_faces(b):
    """south and north faces of the east/west arms, all four gables"""
    for r in(0,180):
        with b.at(r=r):
            for s in(-1,1):
                x0,x1=sorted((s*X,s*AX));w0,w1=sorted((s*12.0,s*12.97));o=rect(w0,w1,.93,2.70)
                if r:wall(b,x0,x1,0,13.3,BR,[o],-AY,.2);low_window(b,w0,w1,.93,2.70,-AY,3,5);vent(b,w0,w1,-1.35,-.55,-AY);
                else:wall(b,x0,x1,9.4,13.3,BR,[],-AY)
                e0,e1=sorted((s*(X-.1),s*(AX-.72)));coping(b,[(e0,13.63),(e1,13.63)],[(e0,13.29),(e1,13.29)],-AY-.12,-AY+.5)
                b.box(e0,e1,-AY+.45,-AY+.5,11.5,13.3,BR,'btew')
    for r in(-90,90):
        with b.at(r=r):
            ops=[arch(c-1.05,c+1.05,1.30,5.75,20) for c in(-5.6,0,5.6)]
            gable(b,-AX,AY,0,.62,1.75,ops)
            for c,o in zip((-5.6,0,5.6),ops):side_window(b,c,o,-AX);vent(b,c-.6,c+.6,-1.15,-.60,-AX)
    with b.at(r=0):gable(b,YG,X,10.9,.55,1.54)
    with b.at(r=180):gable(b,-YN,X,0,.55,1.54)
def annexes(b):
    """low flat-roofed blocks in the two front corners between portico block and arms (aud13, aud15 and the satellite picture)"""
    for s in(-1,1):
        x0,x1=sorted((s*X,s*AX));w0,w1=sorted((s*12.0,s*12.97));wall(b,x0,x1,0,9.8,BR,[rect(w0,w1,.93,2.70)],YG,.2);low_window(b,w0,w1,.93,2.70,YG,3,5);vent(b,w0,w1,-1.35,-.55,YG)
        b.box(x0,x1,YG+.35,-AY+.05,9.45,9.55,'asphalt','b');b.box(x0,x1,YG+.35,YG+.40,9.5,10.12,BR,'bew')
        b.face([(x0,YG,10.118),(x1,YG,10.118),(x1,YG+.40,10.118),(x0,YG+.40,10.118)],S)
        q0,q1=sorted((s*AX,s*(AX-.4)));b.face([(q0,YG+.4,10.118),(q1,YG+.4,10.118),(q1,-AY,10.118),(q0,-AY,10.118)],S);b.box(q0+(.0 if s>0 else .35),q1-(.35 if s>0 else .0),YG+.4,-AY,9.5,10.12,BR,'btns')
    for r in(-90,90):   # outer side walls, flush with the arm gables (inferred)
        with b.at(r=r):
            f=lambda p,q:sorted((p,q) if r>0 else (-p,-q));x0,x1=f(YG,-AY);w0,w1=f(-13.3,-12.33);wall(b,x0,x1,0,10.12,BR,[rect(w0,w1,.93,2.70)],-AX,.2);low_window(b,w0,w1,.93,2.70,-AX,3,5);vent(b,w0,w1,-1.35,-.55,-AX)
def side_window(b,c,o,y):
    """tall arched window in the language of the front (no photo shows these faces)"""
    window(b,o,y+.18,'frame_dark',5,8,.07,.035,.06,rail=(4,6));tilt(b,y)
    vsweep(b,o[1:]+o[:1],[(.26,0),(.26,.06),(.245,.075),(.21,.075),(.195,.05),(.05,.045),(.035,.03),(0,.025),(0,-.2)],S);b.pop()
    b.box(c-1.42,c+1.42,y-.16,y+.2,1.14,1.305,S,'n')
    for s in(-1,1):console(b,c+s*1.18,y,1.145,.32,.18,.14)
    with b.at(0,y,0):bracket(b,[(0,6.72),(.10,6.73),(.13,6.9),(.17,7.12),(.17,7.20),(0,7.20)],c-.15,c+.15,S)
def front_block(b):
    for s in(-1,1):
        x0,x1=sorted((s*XP+s*.02,s*X));p0,p1=sorted((s*6.70,s*9.66));panel_wall(b,x0,x1,0,11.7,YF,p0,p1)
        with b.at(0,YF-.003,0):soldier(b,x0,x1,0,10.12,10.44)
        # return into the portico recess
        q=[(s*(XP+.02),YF,0),(s*(XP+.02),YW,0),(s*(XP+.02),YW,8),(s*(XP+.02),YF,8)];b.face(q if s<0 else q[::-1],BR)
    for r in(-90,90):   # side walls, frame facing outwards
        with b.at(r=r):
            f=lambda a,c:sorted((a,c) if r>0 else (-a,-c))
            x0,x1=f(YF,YG);p0,p1=f(-21.6,-16.2);w0,w1=f(-19.6,-18.2);panel_wall(b,x0,x1,0,11.7,-X,p0,p1,[rect(w0,w1,.92,3.12)]);low_window(b,w0,w1,.92,3.12,-X+.075);vent(b,w0+.15,w1-.15,-1.15,-.60,-X)
            x0,x1=f(YG,-AY);wall(b,x0,x1,0,13.3,BR,[],-X);c0,c1=f(YG+.6,-AY+.0);coping(b,[(c0,13.63),(c1,13.63)],[(c0,13.29),(c1,13.29)],-X-.12,-X+.45)
            b.box(c0,c1,-X+.4,-X+.45,11,13.3,BR,'btew')
            x0,x1=f(AY,YN);wall(b,x0,x1,0,13.3,BR,[],-X);c0,c1=f(AY,YN-.6);coping(b,[(c0,13.63),(c1,13.63)],[(c0,13.29),(c1,13.29)],-X-.12,-X+.45)
            c0,c1=f(YF+.42,YG+.02);coping(b,[(c0,11.98),(c1,11.98)],[(c0,11.65),(c1,11.65)],-X-.10,-X+.45);b.box(c0,c1,-X+.38,-X+.43,10.9,11.7,BR,'btew')
    for s in(-1,1):
        x0,x1=sorted((s*6.02,s*(X+.10)));coping(b,[(x0,11.98),(x1,11.98)],[(x0,11.65),(x1,11.65)],YF-.10,YF+.45);b.box(*sorted((s*6.02,s*(X-.02))),YF+.38,YF+.43,10.9,11.7,BR,'btew')
        axis=s*9.1   # round floodlights on the parapet, seen in aud15 and aud24
        b.box(axis-.06,axis+.06,YF+.1,YF+.25,11.98,12.2,'steel','b');b.ball(.15,axis,YF+.12,12.33,'globe',14)
    b.box(-X+.3,X-.3,YF+.3,YG+.1,10.8,10.9,'asphalt','b')
    b.box(2.2,5.4,-20.4,-19.0,10.9,11.5,'steel','b');b.box(-5.6,-3.4,-20.2,-18.9,10.9,11.6,'steel','b')   # plant on the flat roof (satellite)
def attic(b):
    y0=-22.90;y1=-21.95;hw=5.98;pw=.88;yp=y0-.05
    b.box(-hw+.01,hw-.01,y0+.06,y1,10.10,12.40,M,'bt')
    for s in(-1,1):   # closes the parapet against the attic
        x0,x1=sorted((s*5.9,s*6.14));b.box(x0,x1,YF,YF+.44,8.4,11.66,BR,'b')
    P=[(-hw,y1),(-hw,yp),(-hw+pw,yp),(-hw+pw,y0),(hw-pw,y0),(hw-pw,yp),(hw,yp),(hw,y1)]
    b.sweep(P,[(.09,10.10),(.09,10.40),(.075,10.42),(.05,10.44),(.035,10.48),(.012,10.52),(0,10.53),(-.06,10.53)],S)
    b.sweep(P,[(-.06,12.13),(.012,12.13),(.02,12.15),(.02,12.20),(0,12.205),(0,12.27),(.03,12.28),(.05,12.32),(.10,12.36),(.12,12.37),(.16,12.375),(.16,12.50),(.18,12.51),(.18,12.58),(.1,12.63),(-.2,12.65)],S)
    b.fill([(-hw,y0,12.648),(hw,y0,12.648),(hw,y1,12.648),(-hw,y1,12.648)],S);b.face([(hw,y1,12.3),(-hw,y1,12.3),(-hw,y1,12.648),(hw,y1,12.648)],S)
    for s in(-1,1):
        x0,x1=sorted((s*hw,s*(hw-pw)));b.box(x0,x1,yp,y0+.07,10.50,12.16,M,'btn')
        x0,x1=sorted((s*(hw-.10),s*(hw-pw+.10)));tilt(b,yp);b.sweep([(x0,10.68),(x1,10.68),(x1,12.02),(x0,12.02)],[(.02,0),(.02,.014),(-.02,.014),(-.02,0)],S,True);b.pop()
    b.box(-hw+pw,hw-pw,y0+.02,y0+.07,10.53,10.62,M,'bn')
    b.sweep([(-hw+pw,y0+.06),(hw-pw,y0+.06)],[(0,11.90),(.03,11.905),(.05,11.94),(.075,11.97),(.08,12.02),(.06,12.03),(.06,12.13),(0,12.13)],S)
    for s in(-1,1):x0,x1=sorted((s*(hw-pw),s*(hw-pw-.07)));b.box(x0,x1,y0+.025,y0+.07,10.62,11.92,S,'btn')
# ---------------------------------------------------------------- roofs, drum, dome
def roofs(b):
    zr=18.12;sl=5/8.61;c=1/math.sqrt(1+sl*sl);sn=sl*c;top=.10
    for r,y0,y1 in((0,YG+.5,-9.9),(180,-YN+.5,-9.9),(90,-AX+.6,-9.9),(-90,-AX+.6,-9.9)):
        hw=9.62 if r in(0,180) else 9.88
        with b.at(r=r):
            L=(hw-top)/c
            tiles(b,(top,y0,zr-top*sl),(0,1,0),(c,0,-sn),y1-y0,L)
            tiles(b,(-top,y1,zr-top*sl),(0,-1,0),(-c,0,-sn),y1-y0,L)
            n=int((y1-y0)/.36)
            for i in range(n):   # ridge tiles
                p=y0+(y1-y0)*i/n;q=y0+(y1-y0)*(i+1)/n;b.push(Matrix.Translation((0,p,zr-.05))@Matrix.Rotation(-math.pi/2,4,'X'));b.lathe([(.135,0),(.125,q-p+.02)],'tile_orange',12,a0=180,a1=360);b.pop()
            for s in(-1,1):   # gutters behind the parapets
                x0,x1=sorted((s*(hw-.25),s*(hw+.45)));b.face([(x0,y0,zr-hw*sl-.12),(x1,y0,zr-hw*sl-.12),(x1,y1,zr-hw*sl-.12),(x0,y1,zr-hw*sl-.12)],'copper')
    # lean-to roofs in the four re-entrant corners, falling from the drum's diagonal faces
    d0=(A+F)/math.sqrt(2);h=(F-A)/math.sqrt(2)
    for k in range(4):
        with b.at(r=-45+90*k):
            h2=3.36;sl2=.70;c2=1/math.sqrt(1+sl2*sl2);lv=h2/c2;U=(1,0,0);w=h-.02
            tiles(b,(-w,-d0,15.42),U,(0,-c2,-sl2*c2),2*w,lv,lambda u:(0,max(0,lv*(1-abs(u-w)/h))))
            for s in(-1,1):   # flashing closes the step to the arm roofs
                q=[(s*w,-d0,15.40),(0,-d0-h2,15.40-h2*sl2),(0,-d0-h2,12.0),(s*w,-d0,12.0)];b.face(q if s>0 else q[::-1],G)
                b.tube((s*w,-d0,15.44),(0,-d0-h2,15.44-h2*sl2),.035,G,6)
            b.sweep([(-w,-d0),(w,-d0)],[(0,15.38),(.07,15.40),(.07,15.45),(0,15.52)],G)
OCT=[(-A,-F),(A,-F),(F,-A),(F,A),(A,F),(-A,F),(-F,A),(-F,-A)]
def drum(b):
    b.prism(OCT,11,20.4,BR,top=False)
    b.sweep(OCT,[(0,19.05),(.055,19.06),(.055,19.115),(.04,19.12),(.04,20.02),(.075,20.03),(.075,20.10),(.10,20.105),(.10,20.33),(.27,20.335),(.27,20.36),(.33,20.365),(.33,20.375)],BR,True)
    along(b,OCT,.10,.135,lambda x:b.box(x-.036,x+.036,-.115,0,20.12,20.335,BR,'nt'),True)
    for x,y,r,l in frames(OCT,.33,True):
        with b.at(x,y,0,r):
            soldier(b,0,l,0,20.375,20.69);n=int(l/2.1)
    b.sweep(OCT,[(.33,20.685),(.36,20.69),(.36,20.735),(.30,20.75),(-1.2,20.80)],'copperseam',True)
    b.fill([(x*.97,y*.97,20.79) for x,y in OCT],'copperseam')
    # lozenge brickwork: two crossing zigzags of projecting headers, a stone every fourth lozenge
    zc=19.575
    for i in range(8):
        main=i%2==0;d=F if main else (A+F)/math.sqrt(2);L=A if main else (F-A)/math.sqrt(2);p=.49 if main else .4825
        sh=0 if main else (.38 if i in(3,7) else -.38);ks=2 if main else 1   # the stones of the diagonal faces sit nearer the long faces
        with b.at(r=45*i):
            tilt(b,-d-.04)
            stones=[sh+k*4*p for k in range(-ks,ks+1)];cs=[sh+k*p for k in range(-20,21) if abs(sh+k*p)+p/2<L-.06]
            def strip(xa,za,xb,zb,w=.058,h=.034):
                a,c=V((xa,za)),V((xb,zb));t=(c-a).normalized()*(w/2);m_=V((-t.y,t.x));q=[a-t-m_,c+t-m_,c+t+m_,a-t+m_];b.prism([tuple(v) for v in q],0,h,BR)
            for c in cs:
                s=p/2;x=c-s
                for g,e in((1,0),(-1,0),(1,.115),(-1,.115)):
                    zz=zc+g*e;h=.034 if e==0 else .022
                    strip(x+.03,zz+g*.03,c-.03,zz+g*(s-.03),h=h);strip(c+.03,zz+g*(s-.03),x+p-.03,zz+g*.03,h=h)
                if min(abs(c-q) for q in stones)>.1:strip(c-.03,zc,c+.03,zc,.09,.03)
            for q in stones:b.prism([(q,zc-.195),(q+.195,zc),(q,zc+.195),(q-.195,zc)],0,.055,S)
            b.pop()
def dome(b):
    f=lambda r0,z0,r1,z1:[(r0,z0),(r0,z1-.13),(r0+.03,z1-.125),(r0+.03,z1-.06),(r0+.005,z1-.02),(r0-.05,z1),(r1,z1+.05)]
    b.lathe([(10.14,20.76),(10.14,20.82)]+f(10.05,20.82,9.38,21.42)+f(9.36,21.46,8.76,21.88)[1:]+f(8.74,21.92,8.5,22.20)[1:]+[(8.30,22.32),(8.20,22.40),(8.20,22.46),(8.14,22.49)],'copper',128)
    r=8.12;h=26.0-22.48;Rr=(r*r+h*h)/(2*h);n=26;am=math.asin(r/Rr);P=[(Rr*math.sin(am*(1-i/n)),22.48+h-Rr*(1-math.cos(am*(1-i/n)))) for i in range(n+1)]
    ns=52;sub=3   # sheet-metal gores between the seams: every gore has its own piece of the texture
    for k in range(ns):
        uo,vo=R.random(),R.random()
        for j in range(sub):
            t0,t1=[2*math.pi*(k+.5+(j+q)/sub)/ns for q in(0,1)]
            for i in range(n):
                (r0,z0),(r1,z1)=P[i],P[i+1];g=lambda rr,t:rr*(t-2*math.pi*(k+1)/ns)/4+uo;a0,a1=am*Rr*i/n/4+vo,am*Rr*(i+1)/n/4+vo
                q=[(r0*math.cos(t0),r0*math.sin(t0),z0),(r0*math.cos(t1),r0*math.sin(t1),z0),(r1*math.cos(t1),r1*math.sin(t1),z1),(r1*math.cos(t0),r1*math.sin(t0),z1)];uv=[(g(r0,t0),a0),(g(r0,t1),a0),(g(r1,t1),a1),(g(r1,t0),a1)]
                if i==n-1:q,uv=q[:3],uv[:3]
                b.face(q,'copper',uv,True)
    for k in range(ns):
        t=2*math.pi*(k+.5)/ns;ct,st=math.cos(t),math.sin(t);last=n-2 if k%2==0 else n-4
        at=lambda i,s,e:(lambda q,z:(q*ct-s*st,q*st+s*ct,z))(P[i][0]+e*.35,P[i][1]+e)
        w=.028;hh=.07
        for i in range(last):
            b.face([at(i,w,0),at(i,w*.6,hh),at(i+1,w*.6,hh),at(i+1,w,0)][::-1],'copperseam');b.face([at(i,-w*.6,hh),at(i,-w,0),at(i+1,-w,0),at(i+1,-w*.6,hh)][::-1],'copperseam')
            b.face([at(i,w*.6,hh),at(i,-w*.6,hh),at(i+1,-w*.6,hh),at(i+1,w*.6,hh)][::-1],'copperseam')
        b.face([at(0,-w,0),at(0,w,0),at(0,w*.6,hh),at(0,-w*.6,hh)],'copperseam');b.face([at(last,w,0),at(last,-w,0),at(last,-w*.6,hh),at(last,w*.6,hh)],'copperseam')
    for q in(6,13):   # horizontal laps of the sheets
        r0,z0=P[q];b.lathe([(r0+.010,z0+.0),(r0+.011,z0+.016),(r0-.03,z0+.022)],'copper',104)
    b.lathe([(.80,25.96),(.80,26.03),(.76,26.06),(.42,26.08),(.40,26.13),(.34,26.16),(0,26.18)],'copperseam',32)
    # vertical joints on the three rings, and the down conductor on the south side
    for k in range(32):
        t=2*math.pi*k/32
        for r0,z0,z1 in((10.055,20.86,21.20),(9.365,21.48,21.66),(8.745,21.94,21.98)):b.tube((r0*math.cos(t),r0*math.sin(t),z0),(r0*math.cos(t),r0*math.sin(t),z1),.016,'copperseam',4)
    c=[(0,-8.20,22.52),(0,-8.62,22.29),(0,-8.82,22.16),(0,-8.82,21.95),(0,-9.38,21.92),(0,-9.45,21.8),(0,-9.45,21.5),(0,-10.08,21.46),(0,-10.13,21.35),(0,-10.17,20.85),(0,-F-.38,20.78),(0,-F-.38,20.35)]
    for p,q in zip(c,c[1:]):b.tube(p,q,.013,'copperseam',5)
    for p in c[2:9:3]:b.ball(.035,*p,'copperseam',8)
def stage(b):
    """north: lower stage block whose end wall carries a segmental coping (seen above the trees in aud25)"""
    c=(SX0+SX1)/2;hw=(SX1-SX0)/2;zs=10.12;Rr=7.2;zt=12.65;ha=math.sqrt(Rr*Rr-(Rr-(zt-zs-.02))**2);n=22;a=math.asin(ha/Rr)
    arcs=lambda e:[((Rr-e)*math.sin(a-2*a*i/n),zt-Rr+(Rr-e)*math.cos(a-2*a*i/n)) for i in range(n+1)]
    with b.at(c,0,0,180):
        top=arcs(.34);poly=[(-hw,0),(hw,0),(hw,9.85)]+[(x,max(z,9.85)) for x,z in top]+[(-hw,9.85)]
        ops=[rect(-1.5,1.5,.05,3.6)]+[rect(s*x-.7,s*x+.7,.92,3.12) for s in(-1,1) for x in(4.2,7.4)]+[rect(s*x-.7,s*x+.7,5.0,7.2) for s in(-1,0,1) for x in((4.2,7.4) if s else (0,))]
        wall(b,0,0,0,0,BR,ops,-YS,.25,poly=poly);T=arcs(0)[::-1]
        coping(b,T,[(x,max(z,zs-.33)) for x,z in arcs(.36)[::-1]],-YS-.12,-YS+.5,block=.9)
        for s in(-1,1):x0,x1=sorted((s*(ha-.05),s*(hw+.12)));coping(b,[(x0,zs),(x1,zs)],[(x0,zs-.33),(x1,zs-.33)],-YS-.13,-YS+.5)
        for o in ops[1:]:low_window(b,o[0][0],o[1][0],o[0][1],o[2][1],-YS)
        window(b,ops[0],-YS+.15,'frame_dark',4,5,.09,.04,.07);b.box(-1.8,1.8,-YS-.9,-YS+.1,3.72,3.95,S,'n');b.box(-2.4,2.4,-YS-1.9,-YS-.05,-FL,.0,G,'n')
        for i in range(5):b.box(-2.4,2.4,-YS-1.9-.32*(i+1),-YS-1.9-.32*i,-FL,-.35*(i+1),G,'n')
        # shallow vaulted roof behind the end wall
        q=arcs(.55)[::-1]
        for (x0,z0),(x1,z1) in zip(q,q[1:]):b.face([(x0,-YS+.4,z0),(x1,-YS+.4,z1),(x1,-YN-.02,z1),(x0,-YN-.02,z0)],'asphalt')
        for (x,z),s in((q[0],-1),(q[-1],1)):
            w=[(x,-YS+.4,9.5),(x,-YN,9.5),(x,-YN,z),(x,-YS+.4,z)];b.face(w if s>0 else w[::-1],'copper')
        for s in(-1,1):
            x0,x1=sorted((s*(ha-.4),s*(hw-.3)));b.box(x0,x1,-YS+.3,-YN,9.4,9.6,'asphalt','b')
        b.fill([(x,-YS+.42,max(z,9.4)) for x,z in poly][::-1],BR)
    wall(b,SX0,-X+.02,0,10.12,BR,[],YN)
    for r in(-90,90):
        with b.at(r=r):
            f=lambda p,q:sorted((p,q) if r>0 else (-p,-q));y=-(SX1 if r>0 else -SX0);x0,x1=f(YN,YS);ops=[]
            for q in(16.0,19.2):
                w0,w1=f(q,q+1.4);ops+=[rect(w0,w1,.92,3.12),rect(w0,w1,5.0,7.2)]
            wall(b,x0,x1,0,9.85,BR,ops,y,.2)
            for o in ops:low_window(b,o[0][0],o[1][0],o[0][1],o[2][1],y)
            coping(b,[(x0,zs),(x1,zs)],[(x0,zs-.33),(x1,zs-.33)],y-.12,y+.45)
            b.box(x0,x1,y+.4,y+.43,9.4,9.85,BR,'btew')
# ---------------------------------------------------------------- steps and lamps
def lamp(b,x,y,z):
    I='lampiron'
    with b.at(x,y,z):
        b.box(-.41,.41,-.41,.41,0,.05,I,'b');b.sweep([(-.38,-.38),(.38,-.38),(.38,.38),(-.38,.38)],[(0,.05),(.02,.06),(.02,.10),(-.03,.13),(-.10,.14)],I,True);b.box(-.30,.30,-.30,.30,.13,.145,I,'b')
        T=[-90,30,150];Rb,Rt=.165,.235
        for t in T:
            with b.at(r=t):
                # tapering leg with a sunk face, on a lion's paw
                for (z0,z1,w0,w1) in((.30,1.86,.036,.055),):
                    q=lambda z,sx,sy:((Rb+(Rt-Rb)*(z-.3)/1.56)+sx,sy,z);f=lambda z:w0+(w1-w0)*(z-z0)/(z1-z0)
                    a=[q(z0,sx*f(z0),sy*f(z0)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))];c=[q(z1,sx*f(z1),sy*f(z1)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
                    for i in range(4):b.face([a[i],a[(i+1)%4],c[(i+1)%4],c[i]],I)
                    b.tube(q(z0+.05,f(z0)+.004,0),q(z1-.05,f(z1)+.004,0),.011,I,6)
                b.tube((Rb,0,.32),(Rb+.03,0,.20),.05,I,10,.07);b.ball(.075,Rb+.05,0,.205,I,10)
                for k in(-1,0,1):b.tube((Rb+.04,k*.035,.20),(Rb+.15,k*.055,.165),.032,I,8,.026);b.ball(.027,Rb+.155,k*.055,.165,I,6)
                b.ball(.06,Rt+.05,0,1.80,I,8)
        def tri(z,h,w,k):
            P=[((Rb+(Rt-Rb)*(z-.3)/1.56+k)*math.cos(math.radians(t)),(Rb+(Rt-Rb)*(z-.3)/1.56+k)*math.sin(math.radians(t))) for t in T]
            for i in range(3):
                p,q=V((*P[i],z)),V((*P[(i+1)%3],z));d=(q-p).normalized();n_=V((d.y,-d.x,0))*w
                b.prism([tuple((p-n_).xy),tuple((p+n_).xy),tuple((q+n_).xy),tuple((q-n_).xy)][::-1] if False else [tuple((p+n_).xy),tuple((q+n_).xy),tuple((q-n_).xy),tuple((p-n_).xy)],z,z+h,I,True,True)
        tri(.50,.055,.018,0);tri(1.50,.06,.02,0)
        b.lathe([(.05,.14),(.06,.2),(.035,.3),(.028,.8),(.03,1.4),(.05,1.75),(.10,1.84)],I,16)
        # concave triangular capital plate
        def plate(r,s):
            P=[]
            for i in range(3):
                a0=math.radians(T[i]);a1=math.radians(T[(i+1)%3]);p,q=V((r*math.cos(a0),r*math.sin(a0))),V((r*math.cos(a1),r*math.sin(a1)));am=(a0+a1)/2 if a1>a0 else (a0+a1+2*math.pi)/2
                tn=(q-p).normalized();P+=[tuple(p-tn*s*.0+V((-math.sin(a0),math.cos(a0)))*s)]
                for k in range(1,8):
                    u=k/8;c=p.lerp(q,u);P.append(tuple(c+V((math.cos(am),math.sin(am)))*(r*.22-r*.30*math.sin(math.pi*u)*.5)))
                P.append(tuple(q+V((math.sin(a1),-math.cos(a1)))*s))
            return P
        for r,s,z0,z1 in((.285,.06,1.84,1.875),(.31,.065,1.875,1.92),(.335,.07,1.92,1.95)):b.prism(plate(r,s),z0,z1,I,True,True)
        b.lathe([(.18,1.95),(.185,1.975),(.17,1.985),(.165,2.01),(.14,2.05),(.08,2.09),(.068,2.11),(.075,2.125),(.14,2.14),(.17,2.155),(.17,2.18),(.12,2.185)],I,24)
        b.ball(.20,0,0,2.355,'globe',28)
def steps(b):
    zl=-1.32;rise=-zl/7;t=.36;y0=-23.55
    b.box(-7.72,7.72,y0+.25,YW,-.3,-.004,G,'bn')                     # floor
    for i in range(7):
        w=7.62 if i<6 else 8.35;z=-i*rise;course(b,-w,w,y0-i*t,y0-(i-1)*t+.05,z-rise,z)
    # cheek blocks
    for s in(-1,1):
        x0,x1=sorted((s*7.52,s*10.22));y=-25.42;b.box(x0,x1,y,YF-.02,-FL,-.20,G,'bn')
        xs=[(x0,YF-.02),(x0,y),(x1,y),(x1,YF-.02)]
        b.sweep(xs,[(.0,-.24),(.05,-.20),(.07,-.16),(.07,-.10),(.045,-.08),(.045,.02),(.02,.045),(-.5,.05)],G);b.fill([(x0,y,.047),(x1,y,.047),(x1,YF,.047),(x0,YF,.047)],G)
        b.sweep(xs,[(.06,-FL),(.06,zl+.10),(.03,zl+.13),(0,zl+.14)],G)
        tilt(b,y);p0,p1=x0+.28,x1-.28;b.sweep([(p0,zl+.32),(p1,zl+.32),(p1,-.36),(p0,-.36)],[(.05,0),(.05,.03),(.035,.04),(0,.04),(-.04,.005),(-.04,0)],G,True);b.pop()
    # landing, long and slightly falling to the front
    yn=-36.76;yb_=y0-6*t+.02;zn=-1.42;n=6
    for i in range(n):
        a,c=yb_+(yn+.45-yb_)*i/n,yb_+(yn+.45-yb_)*(i+1)/n;za,zc_=zl+(zn-zl)*i/n,zl+(zn-zl)*(i+1)/n
        w=8.66;k=-w
        while k<w-1e-6:
            l=min(R.uniform(2.2,3.4),w-k);l=w-k if w-k-l<1.2 else l;r=R.randrange(6);q=R.randrange(3);u0=(q-.5*(r%2))/3+.006;v0=1-(r+1)/6+.006
            b.face([(k+.004,c+.004,zc_),(k+l-.004,c+.004,zc_),(k+l-.004,a-.004,za),(k+.004,a-.004,za)],G,[(u0,v0),(u0+.32,v0),(u0+.32,v0+.155),(u0,v0+.155)]);k+=l
    for s in(-1,1):
        q=[(s*8.66,yn+.45,-FL),(s*8.66,yb_,-FL),(s*8.66,yb_,zl),(s*8.66,yn+.45,zn)];b.face(q if s>0 else q[::-1],G)
    for s in(-1,1):   # kerb stones along the open sides of the landing
        x0,x1=sorted((s*8.67,s*8.47));b.box(x0,x1,yn+2.1,yb_+.2,-FL,zl+.03,G,'b')
    # lower flight
    m=6;rl=(zn+FL)/m;tl=.35
    for i in range(m):course(b,-7.62,7.62,yn-i*tl,yn-(i-1)*tl+(.06 if i else .12),zn-(i+1)*rl,zn-i*rl)
    for s in(-1,1):
        xi,xo=7.62,8.72;x0,x1=sorted((s*xi,s*xo));yb0=-35.95;zb=-.84
        # lamp block
        b.box(x0,x1,yb0,yb0+1.32,-FL,zb-.05,G,'bt');b.sweep([(x0,yb0),(x1,yb0),(x1,yb0+1.32),(x0,yb0+1.32)],[(0,zb-.05),(.0,zb-.02),(-.02,zb),(-.3,zb)],G,True);b.box(x0+.2,x1-.2,yb0+.2,yb0+1.12,zb-.02,zb,G,'b')
        lamp(b,s*8.17,-35.28,zb)
        # sloping cheek of the lower flight
        x0,x1=sorted((s*xi,s*8.68));ya=yb0+.01;yf=-38.62;zt=-1.36;zf=-1.86
        b.face([(x0,yf,zf),(x1,yf,zf),(x1,ya,zt),(x0,ya,zt)],G,[(.02,.85),(.31,.85),(.31,.98),(.02,.98)]);b.face([(x0,yf,-FL),(x1,yf,-FL),(x1,yf,zf),(x0,yf,zf)],G)
        b.face([(x1,yf,-FL),(x1,ya,-FL),(x1,ya,zt),(x1,yf,zf)],G);b.face([(x0,ya,-FL),(x0,yf,-FL),(x0,yf,zf),(x0,ya,zt)],G)
def bank(b):
    """grass banks either side of the stair landing behind a low stone kerb, with the low green rail on top (aud13)"""
    Y=[-38.5,-37.6,-36.4,-34,-31,-28,-25.6];H=[.20,.26,.40,.50,.55,.55,.52];W=[10.5,10.5,10.5,10.5,10.,9.,8.];N=10
    def z(t,h):return -FL+.055+(h-.055)*(1-t*t*(3-2*t))
    for s in(-1,1):
        x0=lambda y:8.70
        for j in range(len(Y)-1):
            for i in range(N):
                q=[]
                for (jj,ii) in((j,i),(j,i+1),(j+1,i+1),(j+1,i)):t=ii/N;q.append((s*(x0(Y[jj])+W[jj]*t),Y[jj],z(t,H[jj])))
                b.face(q if s>0 else q[::-1],'g_lawn',None,True)
        for i in range(9):                                  # kerb stones, sinking into the turf outwards
            a,c=8.70+1.17*i,8.70+1.17*(i+1);za,zc=[max(-FL+.10,z((v-8.7)/10.5,.20)+.03) for v in(a,c)];u0,u1=sorted((s*(a+.004),s*(c-.004)));z0,z1=(za,zc) if s>0 else (zc,za)
            b.face([(u0,-38.68,-FL),(u1,-38.68,-FL),(u1,-38.68,z1),(u0,-38.68,z0)],G);b.face([(u0,-38.68,z0),(u1,-38.68,z1),(u1,-38.46,z1),(u0,-38.46,z0)],G);b.face([(u1,-38.46,-FL),(u0,-38.46,-FL),(u0,-38.46,z0),(u1,-38.46,z1)],G)
        yr=-33.4;P=[(8.85+1.5*i) for i in range(7)]         # rail behind the lamp blocks
        for x in P:t=(x-8.7)/10.4;b.box(s*x-.02,s*x+.02,yr-.02,yr+.02,z(t,.5)-.02,-FL+1.12,'gr_rail','b')
        for h in(.70,.92,1.10):b.tube((s*P[0],yr,-FL+h),(s*P[-1],yr,-FL+h),.016,'gr_rail',6)
PLAIN['gr_rail']=((.030,.115,.070),.5,.1)
def build():
    global R
    R=random.Random(7);O=[]
    for name,parts in(('aud_body',(front_block,arm_faces,annexes,stage,bands)),('aud_portico',(portico,cornice,attic)),('aud_roof',(roofs,)),('aud_drum',(drum,)),('aud_dome',(dome,)),('aud_steps',(steps,)),('aud_bank',(bank,))):
        b=B(name)
        with b.at(z=FL):
            for p in parts:p(b)
        O.append(b.build())
    from thin import thin;return thin(O)
