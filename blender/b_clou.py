"""C楼 (紫荆学生服务中心, OSM 79697037).  Facts, photo list, measuring method and what is inferred: research/b_clou.md.
Local frame: origin = centre of the ring, world (335,685.7), x east, y north, z from the foot of the entrance steps. Angles in degrees counter-clockwise from east; the ring is open to the east.
Wing frame: r along the radial end wall, off = distance in front of it (towards the opening).  Seen: court side, both end walls with shields, outer corners of both wings, roof from the satellite.
Outer sides west, north and south stand behind trees: storeys, terrace, wide windows and stair cores follow what shows through the gaps; the rest is inferred."""
from zkit import *
import runpy
def hx(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
PLAIN.update(cl_white=(hx('E3E3DE'),.75,0),cl_panel=(hx('DDDEDB'),.6,.02),cl_joint=(hx('77797A'),.85,0),cl_grey=(hx('A0A3A4'),.65,.02),cl_greyj=(hx('575B5D'),.85,0),cl_base=(hx('787C80'),.65,.02),cl_basej=(hx('4A4E51'),.85,0),cl_frame=(hx('20262A'),.4,.2),
  cl_conc=(hx('B9B9B2'),.85,0),cl_perf=(hx('B4B8BC'),.45,.3),cl_hole=(hx('3E4346'),.8,0),cl_steel=(hx('A9AEB0'),.35,.6),cl_shade=(hx('D2D3CF'),.55,.15),cl_shaded=(hx('8E9190'),.7,.1),cl_green=(hx('A9CDC4'),.15,0),cl_canopy=(hx('86A59C'),.12,.05),cl_dark=(hx('24292B'),.6,0),cl_roof=(hx('8B8C88'),.9,0),
  cl_roofd=(hx('6C6E6B'),.9,0),cl_door=(hx('8D9294'),.5,.2),cl_let=(hx('3A3E41'),.4,.4),cl_rail=(hx('7A5B45'),.6,.1),cl_step=(hx('4B4F52'),.55,0),cl_stept=(hx('6B6F71'),.6,0),cl_land=(hx('C9C6BC'),.8,0),cl_in=(hx('33393A'),.9,0),cl_lamp=(hx('E2DDC8'),.4,0),cl_kerb=(hx('A8A8A2'),.75,0),cl_notice=(hx('E9E9E4'),.6,0),cl_wire=(hx('9A9C9A'),.7,0),cl_soil=(hx('6E6A48'),.95,0),cl_stick=(hx('3F6E9E'),.5,0),cl_sticky=(hx('C9A93A'),.5,0))
RI,RO,AW=20.2,37.1,52.7                                       # inner and outer wall, angle of the end walls
ZB,FH=4.5,3.97                                                # foot of the white wall, storey height
ZH,ZL,RH,RL=17.9,13.85,17.0,12.75                             # parapets and roofs of the high and the low part
A0,PI_,HW=181.4,12.2,3.6                                      # inner windows: middle, pitch, half width in degrees
AN,AS=126.4,236.4                                             # ends of the high part
CORE=(84.5,146.,215.6,277.5);HC=2.9                            # stair towers on the outer side, half width in degrees
TN,TS=CORE[0]+HC,CORE[3]-HC                                   # where the pergola ends at the towers
ZT_=17.0                                                      # top of the two towers that rise over the low part
# outer windows come in mirrored pairs of bays about the angles PR: third floor and above two ribbons, second floor wide-narrow|narrow-wide  [street views 57 and 11 of 2013, aerial of the 2000s]
PR=[(66.8,1),(100.2,0),(117.,0),(134.,0),(157.2,0),(172.9,0),(188.7,0),(204.5,0),(227.,0),(243.7,0),(260.4,0),(293.2,2)]      # middle, kind: 0 bay of 4.3 m, 1 north corner (ribbons on both floors), 2 south corner
SM=((88.6,90.3),(271.2,272.9))                                # single small windows beside the towers, both floors
def owin(f):
    """outer windows of floor f (0 = second storey) as (from, to, id)"""
    W=[(*w,('s',i)) for i,w in enumerate(SM)] if f<2 else []
    for c,k in PR:
        if f==2 and not AN<c-7.3<c+7.3<AS:continue
        for sg in(-1,1):
            for u,v in(((1.9,3.7),(6.1,11.8)) if k==2 else ((1.2,2.6),(4.,7.8))) if f==0 and k!=1 else (((1.9,11.8),) if k else ((1.2,7.8 if f<2 else 7.3),)):
                W.append((*sorted((c+sg*u,c+sg*v)),(c,sg,u)))
    return sorted(W)
HEI='/System/Library/Fonts/Hiragino Sans GB.ttc'
def pt(r,a):return (r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def q(b,x0,x1,z0,z1,y,m):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def gls(rng):t=rng.random();return 'glass_c' if t<.2 else 'glass_b' if t<.5 else 'glass'
def brk(a0,a1,out=False):
    """the angles where the wall itself changes direction, so that copings and roof edges lie on the same chords"""
    if out:
        A=OUT()
    else:
        e=9*PI_+HW;A=[A0+k*PI_+d for k in range(-9,10) for d in(-HW,HW,PI_/2)][:-1]+[(AW+.5+A0-e)/2,(360-AW-.5+A0+e)/2]
    return [a0,*sorted(a for a in A if a0+.2<a<a1-.2),a1]
def OUT():
    A=sorted({AW+.6,360-AW-.6,AN,AS,*[c+d for c in CORE for d in(-HC,HC)],*[a for f in(0,1,2) for w in owin(f) for a in w[:2]]});return [a for i,a in enumerate(A) if i==0 or a-A[i-1]>.05]
def seg(a0,a1,n):
    if isinstance(n,list):return list(zip(n,n[1:]))
    return [(a0+(a1-a0)*j/n,a0+(a1-a0)*(j+1)/n) for j in range(n)]
def arcw(b,r,a0,a1,z0,z1,m,n,out=True):
    for u,v in seg(a0,a1,n):
        p,k=(pt(r,u),pt(r,v)) if out else (pt(r,v),pt(r,u));b.face([(*p,z0),(*k,z0),(*k,z1),(*p,z1)],m)
def arct(b,r0,r1,a0,a1,z,m,n,up=True):
    for u,v in seg(a0,a1,n):
        F=[(*pt(r0,u),z),(*pt(r1,u),z),(*pt(r1,v),z),(*pt(r0,v),z)];b.face(F if up else F[::-1],m)
def arcb(b,r0,r1,a0,a1,z0,z1,m,n,skip='',mb=None):
    """ring segment as a closed body; skip: i(nner) o(uter) t b e(nds)"""
    if 'i' not in skip:arcw(b,r0,a0,a1,z0,z1,m,n,False)
    if 'o' not in skip:arcw(b,r1,a0,a1,z0,z1,m,n,True)
    if 't' not in skip:arct(b,r0,r1,a0,a1,z1,m,n)
    if 'b' not in skip:arct(b,r0,r1,a0,a1,z0,mb or m,n,False)
    if 'e' not in skip:
        for a,f in((a0,1),(a1,-1)):
            F=[(*pt(r0,a),z0),(*pt(r1,a),z0),(*pt(r1,a),z1),(*pt(r0,a),z1)];b.face(F if f>0 else F[::-1],m)
def grid(b,x0,x1,zs,cols,y,lv,rng,g=None,f=.06,opn=0,e=(1,1)):
    """dark framed glazing at depth y; zs: levels from sill to head"""
    z0,z1=zs[0],zs[-1];g=g or gls(rng);q(b,x0,x1,z0,z1,y,g)
    if lv<1:return
    X=[x0+(x1-x0)*i/cols for i in range(cols+1)]
    for i,x in enumerate(X):
        a,c=(x,x+(f if e[0] else f*.45)) if i==0 else (x-(f if e[1] else f*.45),x) if i==cols else (x-f*.45,x+f*.45)
        if lv>1:b.box(a,c,y-.06,y,z0,z1,'cl_frame','nbt')
        else:q(b,a,c,z0,z1,y-.022,'cl_frame')
    for j,z in enumerate(zs):
        a,c=(z,z+f) if j==0 else (z-f,z) if j==len(zs)-1 else (z-f*.45,z+f*.45)
        if lv>1:
            for i in range(cols):b.box(X[i]+(f if i==0 else f*.45),X[i+1]-(f if i==cols-1 else f*.45),y-.055,y,a,c,'cl_frame','nwe')
        else:q(b,x0+f,x1-f,a,c,y-.024,'cl_frame')
    if opn and lv>0:                                          # one leaf tilted out at the foot
        i=rng.randrange(cols);xa,xb=X[i]+.03,X[i+1]-.03;za,zt=(zs[0]+.05,zs[1]-.03) if len(zs)>2 else (zs[0]+.05,zs[-1]-.05);d=.42*(zt-za)
        F=[(xa,y-.07-d,za),(xb,y-.07-d,za),(xb,y-.07,zt),(xa,y-.07,zt)];b.face(F,'cl_frame');b.face([(p[0],p[1]+.02,p[2]) for p in F][::-1],'cl_frame')
        b.face([(xa+.06,y-.075-d*.92,za+.05),(xb-.06,y-.075-d*.92,za+.05),(xb-.06,y-.078-d*.08,zt-.05),(xa+.06,y-.078-d*.08,zt-.05)],'glass_b')
def hole(b,x0,x1,z0,z1,m,ops,lv,rng,rev=.2,opn=0,g=None):
    """wall strip facing -y with windows (xa,xb,zs,cols)"""
    if lv<0:
        q(b,x0,x1,z0,z1,0,m)
        for o in ops:q(b,o[0],o[1],o[2][0],o[2][-1],-.05,gls(rng))
        return
    x=x0;r=rev if lv>0 else 0
    for xa,xb,zs,cols in sorted(ops,key=lambda o:o[0]):
        za,zb=zs[0],zs[-1];q(b,x,xa,z0,z1,0,m);q(b,xa,xb,z0,za,0,m);q(b,xa,xb,zb,z1,0,m);x=xb
        if r:
            b.face([(xa,0,za),(xa,r,za),(xa,r,zb),(xa,0,zb)],m);b.face([(xb,r,za),(xb,0,za),(xb,0,zb),(xb,r,zb)],m);b.face([(xa,0,za),(xb,0,za),(xb,r,za),(xa,r,za)],m);b.face([(xa,r,zb),(xb,r,zb),(xb,0,zb),(xa,0,zb)],m)
        grid(b,xa,xb,zs,cols,r,lv,rng,g,opn=opn and rng.random()<opn)
    q(b,x,x1,z0,z1,0,m)
def joints(b,x0,x1,zs,m,ops=(),y=-.006,h=.011):
    """horizontal joints between panels, cut at the openings (xa,xb,za,zb)"""
    for z in zs:
        x=x0
        for a,c in sorted((o[0]-.02,o[1]+.02) for o in ops if o[2]-.02<z<o[3]+.02)+[(x1,x1)]:q(b,x,min(a,x1),z-h,z+h,y,m);x=max(x,c)
def acu(b,x,y,z):
    b.box(x-.42,x+.42,y-.34,y,z,z+.6,'acbox','');b.face([(x-.1+.22*math.cos(t*math.pi/4),y-.345,z+.3+.22*math.sin(t*math.pi/4)) for t in range(8)],'grille')
def balcony(b,rw,ac,hw,z,lv,rng,inner,dep=.75,ac_=0,op=0):
    """concrete slab with two perforated metal panels; rw wall radius, ac middle angle, hw half width in degrees, z underside"""
    s=-1 if inner else 1;rf=rw+s*dep;r0,r1=min(rw,rf),max(rw,rf);n=3 if lv>0 else 1;arcb(b,r0,r1,ac-hw,ac+hw,z,z+.2,'cl_conc',n,'o' if inner else 'i')
    for u,v in((ac-hw+.1,ac-.12),(ac+.12,ac+hw-.1)) if not op else ((ac-hw+.1,ac-hw*.33),(ac-hw*.3,ac+hw*.35)) if op>0 else ((ac-hw*.35,ac+hw*.3),(ac+hw*.33,ac+hw-.1)):
        p,k=(pt(rf-s*.06,v),pt(rf-s*.06,u)) if inner else (pt(rf-s*.06,u),pt(rf-s*.06,v));L=math.dist(p,k)
        with edge(b,p,k):
            b.box(0,L,-.03,.0,z+.2,z+1.12,'cl_perf','b')
            if lv>0:
                nx,nz=(int(L/.115),6) if lv>1 else (int(L/.24),3);w=.05 if lv>1 else .085
                for i in range(nx):
                    for j in range(nz):x=L*(i+.5)/nx;zz=z+.36+.62*j/(nz-1);q(b,x-w/2,x+w/2,zz-w/2,zz+w/2,-.034,'cl_hole')
    if lv>0:
        for a in(ac-hw+.1,ac+hw-.1):
            p=pt(rw,a);k=pt(rf-s*.05,a)
            for zz in(z+.55,z+1.08):b.tube((*p,zz),(*k,zz),.018,'cl_steel',4)
        if op:x,y=pt(rf-s*.05,ac+op*(hw-.1));b.cyl(.022,z+.19,z+1.1,'cl_steel',x,y,5)       # corner post at the open end
        if ac_:
            a=ac+(op*.68 if op else rng.choice((-.3,.3)))*hw;p,k=(pt(rw,a+1),pt(rw,a-1)) if inner else (pt(rw,a-1),pt(rw,a+1))
            with edge(b,p,k):acu(b,math.dist(p,k)/2,-.06,z+.2)
def shade(b,r,a0,a1,z,d,lv,inner):
    """slatted sun shade along the wall"""
    n=max(1,round((a1-a0)/(6.1 if lv>0 else 12.2)));s=-1 if inner else 1
    if lv<=0:arcb(b,min(r,r+s*d),max(r,r+s*d),a0,a1,z,z+.05,'cl_shade',n,'o' if inner else 'i','cl_shaded');return
    m=4 if lv>1 else 3;w=.07 if lv>1 else .1
    for j in range(m):
        rr=r+s*(d-(d-.06)*j/(m-1)) if m>1 else r;arcb(b,rr-w/2,rr+w/2,a0,a1,z,z+.045,'cl_shade',n,'',)
    k=max(2,round((a1-a0)*math.pi/180*r/(.55 if lv>1 else 1.1)))
    for i in range(k+1):
        a=a0+(a1-a0)*i/k
        with b.at(0,0,0,a):b.box(min(r,r+s*d),max(r,r+s*d),-.02,.02,z-.07,z,'cl_shade','')
def court(b,lv,rng):
    """inner wall of the ring"""
    fl=lambda f:(5.9+FH*f,7.88+FH*f);zf=(ZB,8.75,12.72)
    def piece(u,v,win,high,k):
        p,e=pt(RI,v),pt(RI,u);L=math.dist(p,e);nf=3 if high else 2;zt=ZH if high else ZL
        with edge(b,p,e):
            if lv<0:hole(b,0,L,ZB,zt,'cl_white',[(.02,L-.02,fl(f),4) for f in range(nf)] if win else [],lv,rng)
            elif not win:q(b,0,L,ZB,zt,0,'cl_white')
            else:
                for f in range(nf):
                    z0,z1=fl(f);hole(b,0,L,zf[f],zt if f==nf-1 else zf[f+1],'cl_white',[(.02,L-.02,(z0,z0+1.18,z1),4)],lv,rng,.2,.16)
            if lv>0:
                for f in range(nf):
                    for z in(5.35,5.6) if lv>1 else (5.45,):q(b,0,L,z+FH*f-.012,z+FH*f+.012,-.008,'cl_wire')
            # ground floor: dark glazing between grey walls, white pilasters
        if lv<0:return
        p,e=pt(RI+.4,v),pt(RI+.4,u);L=math.dist(p,e)
        with edge(b,p,e):hole(b,0,L,0,ZB,'cl_base',[(.05,L-.05,(.45,2.75,3.55),4)] if win and abs(k)>1 else [],lv,rng,.1)
    for k in range(-9,10):
        a=A0+k*PI_;piece(a-HW,a+HW,1,abs(k)<=4,k)
        if k<9:
            m=a+PI_/2
            if lv<0:
                if k in(-5,4):piece(a+HW,m,0,k==4,k);piece(m,a+PI_-HW,0,k==-5,k)
                else:piece(a+HW,a+PI_-HW,0,-5<k<4,k)
            else:piece(a+HW,m,0,-5<k<=4,k);piece(m,a+PI_-HW,0,-5<=k<4,k)
            if lv>=0 and k not in(-2,-1,0,1):
                p=pt(RI-.02,m+.75);e=pt(RI-.02,m-.75)
                with edge(b,p,e):
                    L=math.dist(p,e);b.box(0,L,0,.45,0,ZB,'cl_white','bt')
                    if lv>0:b.box(L/2-.07,L/2+.07,-.2,0,2.6,2.95,'cl_lamp','')
    for a0,a1 in((AW+.5,A0-9*PI_-HW),(A0+9*PI_+HW,360-AW-.5)):
        arcw(b,RI,a0,a1,ZB,ZL,'cl_white',2,False);arcw(b,RI+(.4 if lv>=0 else .05),a0,a1,0,ZB,'cl_base',2,False)
    if lv<0:arcw(b,RI+.05,72,290,0,ZB,'cl_base',12,False);[arcw(b,RI,a0,a1,.45,3.55,'glass',4,False) for a0,a1 in((86,152),(212,286))]
    else:arct(b,RI,RI+.4,AW+.5,360-AW-.5,ZB,'cl_base',brk(AW+.5,360-AW-.5),False)
    if lv<0:return
    for f in range(3):
        a0,a1=(A0-4.5*PI_+.6,A0+4.5*PI_-.6) if f==2 else (A0-9*PI_-HW-.6,A0+9*PI_+HW+.6);shade(b,RI,a0,a1,8.02+FH*f,.55,lv,True)
        for k in(-7.5,-5.5,-3.5,-1.5,1.5,3.5,5.5,7.5):
            if f==2 and abs(k)>4:continue
            balcony(b,RI,A0+k*PI_,5.3,4.62+FH*f,lv,rng,True,ac_=rng.random()<.45)
    if lv>0:
        for k in(-7.5,-5.5,-3.5,-1.5,1.5,3.5,5.5,7.5):
            a=A0+k*PI_-1.2;x,y=pt(RI-.86,a);z0=0 if abs(k)>2 else 5.8;zt=14.7;b.cyl(.035,z0,zt,'cl_steel',x,y,6);b.tube((x,y,zt-.02),(*pt(RI-.3,a),zt+.35),.03,'cl_steel',5);b.tube((*pt(RI,a),13.5),(x,y,13.5),.02,'cl_steel',4)
        for a in(AN-.8,AS+.8):x,y=pt(RI-.09,a);b.cyl(.07,.0,13.4,'cl_white',x,y,8);b.box(x-.16,x+.16,y-.16,y+.16,13.3,13.65,'cl_white','')     # rainwater pipe with hopper at the step
def porch(b,lv,rng):
    """middle entrance: two splayed side walls, lintel with the name"""
    N=[pt(20.3,167.),pt(15.6,155.4)];S=[pt(20.3,196.6),pt(15.6,208.6)];H=5.8
    def fin(p,k,t):
        with edge(b,p,k):
            L=math.dist(p,k);y0,y1=(0,t) if t>0 else (t,0);b.box(0,L,y0,y1,0,H,'cl_grey','b')
            if lv>0:joints(b,0,L,[.61*j for j in range(1,10)],'cl_greyj',(),y0-.006)
            if lv>0:
                for j in range(1,10):z=.61*j;b.face([(L,y1+.006,z-.011),(0,y1+.006,z-.011),(0,y1+.006,z+.011),(L,y1+.006,z+.011)],'cl_greyj')
    fin(N[0],N[1],.32);fin(S[0],S[1],-.32)
    l=lambda A,t:(A[0][0]+(A[1][0]-A[0][0])*t,A[0][1]+(A[1][1]-A[0][1])*t);p,k=l(S,.5),l(N,.5);L=math.dist(p,k)
    with edge(b,p,k):
        b.box(.1,L-.1,0,.35,4.5,H,'cl_grey','we')
        if lv>0:joints(b,.1,L-.1,[5.1],'cl_greyj');text(b,'清华大学学生服务中心',L*.5,0,5.27,.44,'cl_let',HEI,.05,2.5)
        if lv>=0:                                             # light awning under the lintel: steel frame with slats, 1.5 m deep  [web_field_east, web_grad2022]
            b.box(.12,L-.12,-1.5,-1.42,4.3,4.5,'cl_shade','');b.box(.12,.2,-1.42,0,4.32,4.48,'cl_shade','ns');b.box(L-.2,L-.12,-1.42,0,4.32,4.48,'cl_shade','ns');b.box(.2,L-.2,-1.42,0,4.44,4.47,'cl_canopy','nsew')
            if lv>0:n=round(L/.55);[b.box(.2+(L-.4)*(i+.5)/n-.03,.2+(L-.4)*(i+.5)/n+.03,-1.42,0,4.33,4.439,'cl_shade','nst') for i in range(n)]
    P=[k,p,pt(20.5,196.6),pt(20.5,190),pt(20.5,181),pt(20.5,174),pt(20.5,167.)];P=P if area(P)>0 else P[::-1];b.fill([(*v,H-.25) for v in P],'cl_roofd');b.fill([(*v,4.5) for v in P][::-1],'cl_white')
    Q=[l(N,.93),l(S,.93),pt(20.5,196.6),pt(20.5,190),pt(20.5,181),pt(20.5,174),pt(20.5,167.)];Q=Q if area(Q)>0 else Q[::-1]
    b.prism(Q,0,.3,'cl_step',True,False,'cl_stept')
    if lv>=0:
        p,k=l(S,.93),l(N,.93);L=math.dist(p,k)
        with edge(b,p,k):b.box(.35,L-.35,-.38,0,0,.15,'cl_step','nb')
        p,k=(-14.45,5.25),(-11.1,2.35);L=math.dist(p,k)         # ramp with dark cheeks and steel rails on the north side of the steps  [web_field_east, 2022]
        with edge(b,p,k):
            for y in(-.8,.64):b.xz([(0,0),(L,0),(L,.1),(0,.4)],y,y+.16,'cl_step')
            b.face([(0,-.64,.301),(L,-.64,.004),(L,.64,.004),(0,.64,.301)],'cl_stept')
            if lv>0:
                for y in(-.72,.72):rail(b,[(.1,y,.39),(L-.1,y,.1)],lv,h=.9)
        for i in range(3):                                    # glazed doors
            u,v=167.6+28.4*i/3,167.6+28.4*(i+1)/3;p,k=pt(20.12,v),pt(20.12,u);L=math.dist(p,k)
            with edge(b,p,k):grid(b,0,L,(.3,2.7,4.5),4,0,lv,rng,'glass')
    else:arcw(b,20.1,167.6,196,.3,4.5,'glass',2,False)
def tower(b,c,lv,rng):
    """stair tower: white slab with one slim window strip between two fins; the two outer ones rise a storey over the terrace"""
    big=c in(CORE[0],CORE[3]);zt=ZT_ if big else ZH;ri=27.5 if big else RO-1.05;rf=RO+.1
    if lv<0:
        with b.at(0,0,0,c):b.box(ri,RO+.3,-2.02,2.02,3.5,zt+.4,'cl_white','b');b.face([(RO+.34,-.68,4.9),(RO+.34,.68,4.9),(RO+.34,.68,15.5),(RO+.34,-.68,15.5)],'glass');b.box(RO-.36,RO+2.3,-2.5,2.5,3.3,3.52,'cl_white','w')
        arcw(b,RO-.25,c-HC,c+HC,0,3.5,'glass',1);return
    p,k=pt(RO-.25,c-HC),pt(RO-.25,c+HC);L=math.dist(p,k)
    with edge(b,p,k):hole(b,0,L,0,3.4,'cl_base',[(.7,L-.7,(.3,2.5,3.2),4)],lv,rng,.15)
    p,k=pt(rf,c-HC),pt(rf,c+HC);L=math.dist(p,k)
    with edge(b,p,k):
        for za,zb,z0,z1 in((3.45,8.12,4.8,7.85),(8.12,12.1,8.4,11.8),(12.1,zt,12.4,15.6)):n=3;hole(b,0,L,za,zb,'cl_white',[(L/2-.68,L/2+.68,[z0+(z1-z0)*i/n for i in range(n+1)],2)],lv,rng,.15)
    for d in(-1,1):
        with b.at(0,0,0,c+d*(HC+.05)):b.box(ri,RO+.45,-.14,.14,0,zt+(.6 if big else .75),'cl_white','b')
    if big:
        arct(b,ri,rf-.25,c-HC,c+HC,zt-.4,'cl_roofd',1);arct(b,rf-.25,rf,c-HC,c+HC,zt,'cl_conc',1);arcw(b,rf-.25,c-HC,c+HC,zt-.4,zt,'cl_white',1,False);arcw(b,ri,c-HC,c+HC,RL,zt,'cl_white',1,False);arct(b,ri,ri+.2,c-HC,c+HC,zt,'cl_conc',1);arcw(b,ri+.2,c-HC,c+HC,zt-.4,zt,'cl_white',1)
    else:arct(b,RO-.001,rf,c-HC,c+HC,zt,'cl_conc',1)
    rr=RO+(2.4 if big else 2.)
    with b.at(0,0,0,c):
        b.box(RO-.36,rr,-2.5,2.5,3.3,3.52,'cl_white','w');b.box(RO-.36,RO+1.6,-1.72,1.72,0,.3,'cl_step','wb');b.box(RO+1.6,RO+1.95,-1.72,1.72,0,.15,'cl_step','wb')
        if big:
            for y in(-2.42,2.12):b.box(RO-.3,rr-.1,y,y+.3,0,3.3,'cl_white','bt')
def outer(b,lv,rng):
    """outer wall: recessed ground floor behind the light-well terrace, window ribbons, balconies, stair towers"""
    zf=(ZB,8.72,12.7);fl=lambda f:(5.52+4.03*f,7.6+4.03*f);A=OUT();WN=[owin(f) for f in(0,1,2)];tone={}
    G=[(AW+.6,CORE[0]-HC),(CORE[0]+HC,CORE[1]-HC),(CORE[1]+HC,CORE[2]-HC),(CORE[2]+HC,CORE[3]-HC),(CORE[3]+HC,360-AW-.6)]
    for c in CORE:tower(b,c,lv,rng)
    if lv<0:
        for g0,g1 in G:
            Q=sorted({g0,g1,*[a for a in(AN,AS) if g0<a<g1],*[a for w in owin(1) for a in w[:2] if g0<a<g1 and w[2][0]!='s']})
            for u,v in zip(Q,Q[1:]):arcw(b,RO,u,v,ZB,ZH if AN<(u+v)/2<AS else ZL,'cl_white',1)
            for f in(0,1,2):
                for u,v,w in owin(max(f,1)):
                    if g0<u<g1 and w[0]!='s':arcw(b,RO+.05,u,v,*fl(f),'glass',1)
            n=max(2,round((g1-g0)/12));arcw(b,RO-.1,g0,g1,0,ZB,'cl_base',n);arcw(b,RO-.04,g0+.8,g1-.8,1.2,3.5,'glass',n)
        return
    for u,v in zip(A,A[1:]):
        m=(u+v)/2
        if any(abs(c-m)<HC for c in CORE):continue
        high=AN<m<AS;zt=ZH if high else ZL;nf=3 if high else 2;p,k=pt(RO,u),pt(RO,v);L=math.dist(p,k)
        with edge(b,p,k):
            for f in range(nf):
                za,zb=zf[f],zt if f==nf-1 else zf[f+1];z0,z1=fl(f);w=next((w for w in WN[f] if w[0]-.03<m<w[1]+.03),None)
                if not w:q(b,0,L,za,zb,0,'cl_white');continue
                e=(abs(w[0]-u)<.06,abs(w[1]-v)<.06);r=.18;g=tone.setdefault((f,w[2]),gls(rng));q(b,0,L,za,z0,0,'cl_white');q(b,0,L,z1,zb,0,'cl_white')
                b.face([(0,0,z0),(L,0,z0),(L,r,z0),(0,r,z0)],'cl_white');b.face([(0,r,z1),(L,r,z1),(L,0,z1),(0,0,z1)],'cl_white')
                if e[0]:b.face([(0,0,z0),(0,r,z0),(0,r,z1),(0,0,z1)],'cl_white')
                if e[1]:b.face([(L,r,z0),(L,0,z0),(L,0,z1),(L,r,z1)],'cl_white')
                grid(b,0,L,(z0,z0+1.2,z1),max(1,round(L/.6)),r,lv,rng,g,opn=rng.random()<.16,e=e)
        arcb(b,RO-1.15,RO-.12,u,v,3.65,ZB,'cl_base',1,'ite');arct(b,RO-.12,RO,u,v,ZB,'cl_white',1,False)
    # ground floor, set back 1 m: glazing in every bay, grey wall, white piers
    for g0,g1 in G:
        S=[g0,g1];gz=[]
        for c,k in PR:
            if g0<c<g1:gz+=[tuple(sorted((c+sg*(1.9 if k else 1.2),c+sg*(9.7 if k else 7.6)))) for sg in(-1,1)]
        X=sorted({g0,g1,*[a for w in gz for a in(w[0],(w[0]+w[1])/2,w[1])]})
        for u,v in zip(X,X[1:]):
            w=next((w for w in gz if w[0]<(u+v)/2<w[1]),None);p,k=pt(RO-1.,u),pt(RO-1.,v);L=math.dist(p,k)
            with edge(b,p,k):
                if not w:q(b,0,L,0,3.7,0,'cl_base');continue
                q(b,0,L,0,1.25,0,'cl_base');q(b,0,L,3.5,3.7,0,'cl_base');b.face([(0,0,1.25),(L,0,1.25),(L,.08,1.25),(0,.08,1.25)],'cl_base');b.face([(0,.08,3.5),(L,.08,3.5),(L,0,3.5),(0,0,3.5)],'cl_base')
                e=(abs(w[0]-u)<.06,abs(w[1]-v)<.06)
                if e[0]:b.face([(0,0,1.25),(0,.08,1.25),(0,.08,3.5),(0,0,3.5)],'cl_base')
                if e[1]:b.face([(L,.08,1.25),(L,0,1.25),(L,0,3.5),(L,.08,3.5)],'cl_base')
                grid(b,0,L,(1.25,2.55,3.5),max(2,round(L/.7)),.08,lv,rng,'glass',opn=rng.random()<.2,e=e)
        C_=[(c,.9) for c,k in PR if g0<c<g1];C_+=[((x[0]+y[0])/2,.35) for x,y in zip(C_,C_[1:])]
        for c,h in C_:
            p,e=pt(RO-.55,c-h),pt(RO-.55,c+h);L=math.dist(p,e)
            with edge(b,p,e):b.box(0,L,0,.42,1.18,3.65,'cl_white','bt')
    for i,(a0,a1) in enumerate(G):
        n=max(1,round((a1-a0)/3.6))
        # terrace over the light wells: slab on a low wall with louvred openings
        arcb(b,RO-1.,RO+1.4,a0,a1,1.0,1.18,'cl_white',n,'i');arcw(b,RO+1.28,a0,a1,0,1.0,'cl_white',n)
        for e,f in((a0,0),(a1,1)):F=[(*pt(RO-1.,e),0),(*pt(RO+1.28,e),0),(*pt(RO+1.28,e),1.),(*pt(RO-1.,e),1.)];b.face(F[::-1] if f else F,'cl_white')
        for u,v in seg(a0,a1,n):
            p,e=pt(RO+1.28,u),pt(RO+1.28,v);p,e=(p[0]+(e[0]-p[0])*.07,p[1]+(e[1]-p[1])*.07),(e[0]-(e[0]-p[0])*.07,e[1]-(e[1]-p[1])*.07);L=math.dist(p,e)
            with edge(b,p,e):
                q(b,0,L,.3,.88,-.012,'cl_dark')
                if lv>0:
                    for x in range(int(L/(.12 if lv>1 else .3))):xx=.06+x*(.12 if lv>1 else .3);q(b,xx,xx+.035,.3,.88,-.02,'cl_conc')
        for c,k in PR:
            if lv>0 and a0<c<a1:
                for d in(-1,1):
                    if rng.random()<.55:
                        p,e=pt(RO-.35,c+d*2.6-.8),pt(RO-.35,c+d*2.6+.8)
                        with edge(b,p,e):acu(b,math.dist(p,e)/2,-.1,1.18)
    if lv>0:                                                  # a spare balcony panel leans on the terrace at the south corner [57]
        p,e=pt(RO+.95,303.),pt(RO+.95,305.2)
        with edge(b,p,e):L=math.dist(p,e);b.box(0,L,-.03,0,1.18,2.05,'cl_perf','b');[q(b,L*(i+.5)/9-.05,L*(i+.5)/9+.05,1.3+.12*j,1.38+.12*j,-.034,'cl_hole') for i in range(9) for j in range(6)]
    # corner piers beside the end walls
    for a0,a1 in((AW+.65,AW+1.9),(360-AW-1.9,360-AW-.65)):arcb(b,RO-.95,RO-.13,a0,a1,1.18,3.65,'cl_white',1,'tb')
    # sun shades: one continuous slatted band over every row of windows
    z=7.95
    for f in range(3):
        R=[(AN+.4,CORE[1]-3.3),(CORE[1]+3.3,CORE[2]-3.3),(CORE[2]+3.3,AS-.4)] if f==2 else [(g0+(.35 if i else .1),g1-(.35 if i<4 else .1)) for i,(g0,g1) in enumerate(G)]
        for a0,a1 in R:shade(b,RO,a0,a1,z+4.0*f,1.3,lv,False)
    # balconies: middle, half width, floors, open end with the air conditioner (sign), air conditioner
    BL=[(66.8,5.2,(0,1),-1),(293.2,5.2,(0,1),1),(305.05,1.9,(0,1),0),(282.4,1.75,(0,1),0),(269.5,2.4,(0,1),0),(92.2,2.4,(0,1),0)]
    BL+=[(c,2.9,(0,1) if not AN<c<AS else (0,1,2),0) for c,k in PR if not k]
    for ac,hw,F,op in BL:
        for f in F:balcony(b,RO,ac,hw,4.62+(4.0 if f==1 else 4.03)*f-(.25 if hw<2 or op else 0),lv,rng,False,.95 if op else .85,op or (hw>2 and rng.random()<.5),op)
    if lv>0:
        for c,k in PR:                                        # slim poles that carry the sun shades
            x,y=pt(RO+1.27,c+1.);b.cyl(.024,4.3,z+(8.0 if AN<c<AS else 4.0),'cl_steel',x,y,5)
        for f,a0,a1 in((1,293.4,294.8),(1,305.35,306.8),(0,297.4,298.9),(0,305.35,306.8)):    # louvred vents at window-head height, south corner [57]
            p,e=pt(RO+.01,a0),pt(RO+.01,a1);z1=fl(f)[1]
            with edge(b,p,e):
                L=math.dist(p,e);b.box(0,L,-.05,.05,z1-.62,z1,'cl_perf','n')
                for j in range(5):q(b,.04,L-.04,z1-.57+.115*j,z1-.52+.115*j,-.054,'cl_hole')
def roofs(b,lv,rng):
    N=lambda a,c:max(2,round((c-a)/(6.1 if lv>=0 else 12.2)))
    def par(a0,a1,zr,zt,rin=RI,rout=RO):
        n=N(a0,a1);e=.15 if lv>=0 else 0;arct(b,rin+e,rout-e,a0,a1,zr,'cl_roof' if zr>14 else 'cl_roofd',n)
        for r0,r1,o in((rin,rin+.3,1),(rout-.3,rout,0)) if lv>=0 else ():
            n=brk(a0,a1,not o);arct(b,r0,r1,a0,a1,zt,'cl_conc',n);arcw(b,r1 if o else r0,a0,a1,zr,zt,'cl_white',n,bool(o))
    par(AN,AS,RH,ZH);par(AW+.6,AN,RL,ZL);par(AS,360-AW-.6,RL,ZL)
    # radial end walls of the high part, door to the terrace
    for a,sg in((AN,1),(AS,-1)):
        p,k=(pt(RI,a),pt(RO,a)) if sg>0 else (pt(RO,a),pt(RI,a));L=RO-RI
        with edge(b,p,k):
            x=5.2 if sg>0 else L-5.2;hole(b,0,L,RL,ZH,'cl_white',[(x-.9,x+.9,(RL+.12,RL+1.7,RL+2.3),2)],lv,rng,.12);b.box(0,L,0,.3,RH,ZH,'cl_white','sb')
    # pergola
    ZT,D=16.75,.8;PA={0:(66.,88.9,101.8,113.7),1:(250.,263.,277.,298.)}      # corner beams 66 and 298; 277 dies into the south tower
    for i,(a0,a1) in enumerate(((TN,AN),(AS,TS))):
        n=N(a0,a1)*(2 if lv>1 else 1);e0,e1=(AW+.7,a1) if i==0 else (a0,360-AW-.7)
        arcb(b,RI,RI+.42,e0,e1,ZT-D,ZT,'cl_white',N(e0,e1)*(2 if lv>1 else 1),'');arcb(b,RO-.42,RO,a0,a1,ZT-D,ZT,'cl_white',n,'e')
        if lv>=0:arcb(b,28.2,28.5,a0,a1,ZT-.62,ZT-.06,'cl_white',n,'e')
        for a in PA[i]:
            end=a in(66.,298.);dead=a==277.
            with b.at(0,0,0,a):
                b.box(RI+.42,24.5 if end else 27.5 if dead else RO-.42,-.16,.16,ZT-.66,ZT-.03,'cl_white','w' if end else 'we')
                if lv>=0 or not end:b.box(RI+.02,RI+.42,-.28,.28,ZL,ZT-D,'cl_white','bt')
                if end:b.box(24.3,24.62,-.2,.2,RL,ZT-.66,'cl_white','bt')
                if not end and not dead:
                    b.box(RO-.42,RO-.02,-.28,.28,ZL,ZT-D,'cl_white','bt')
                    if lv>=0:b.box(28.15,28.55,-.2,.2,RL,ZT-.66,'cl_white','bt')
        if lv>0:
            for r,h0,h1 in((RI+.15,a0,a1),(RO-.15,a0,a1),(RO-.15,*((AW+.7,CORE[0]-HC-.2) if i==0 else (CORE[3]+HC+.2,360-AW-.7)))):
                arcb(b,r-.025,r+.025,h0+.3,h1-.3,ZL+.42,ZL+.46,'cl_rail',N(h0,h1));k=round((h1-h0)/4)
                for j in range(k+1):x,y=pt(r,h0+.4+(h1-h0-.8)*j/k);b.box(x-.015,x+.015,y-.015,y+.015,ZL,ZL+.42,'cl_rail','bt')
    # flag, mast, plant  [satellite; heights inferred]
    x,y=pt(21.2,180.8);b.cyl(.05,RH,25.4,'cl_steel',x,y,6)
    F=[(x,y+.03,23.),(x-.15,y+.55,22.4),(x-.05,y+1.05,22.3),(x-.05,y+1.05,23.6),(x-.15,y+.55,24.2),(x,y+.03,25.)];T=[(0,1,4),(0,4,5),(1,2,3),(1,3,4)];[b.face([F[k] for k in t],'flagred') for t in T];[b.face([(F[k][0]-.012,*F[k][1:]) for k in t[::-1]],'flagred') for t in T]
    if lv<0:return
    for r,a,w,d,h,m in((31.2,213.,3.4,2.6,1.1,'cl_dark'),(34.6,216.,3.,2.2,.9,'cl_dark'),(27.6,137.,2.6,1.2,.7,'cl_steel'),(26.,133.,2.6,.5,.5,'cl_roofd'),(26.6,131.,2.6,.5,.5,'cl_roofd'),(29.,177.,1.1,3.2,.6,'cl_steel'),(28.6,184.,1.,2.4,.5,'cl_steel'),(33.,146.,3.2,2.8,1.4,'cl_white')):
        x,y=pt(r,a)
        with b.at(x,y,RH,a):
            b.box(-w/2,w/2,-d/2,d/2,0,h,'cl_white' if m=='cl_dark' else m,'b')
            if m=='cl_dark':b.fill([(X,Y,h+.01) for X,Y in((-w/2+.2,-d/2+.2),(w/2-.2,-d/2+.2),(w/2-.2,d/2-.2),(-w/2+.2,d/2-.2))],'skylight')
    x,y=pt(30.2,98.)                                          # cooling unit on the north terrace: box and round hood
    with b.at(x,y,RL,8):b.box(-1.8,1.8,-1.4,1.4,0,1.7,'cl_perf','b');b.cyl(1.05,1.7,2.05,'cl_steel',0,0,16);[b.box(-1.7,1.7,-1.42,-1.4,z,z+.05,'cl_hole','nwe') for z in(.4,.7,1.,1.3)]
    if lv>0:
        for r,a,h in((24.,193.,21.6),(24.,137.,20.4)):x,y=pt(r,a);b.cyl(.025,RH,h,'cl_steel',x,y,5)
        for r,h in((29.3,.9),(29.7,.8),(30.1,.9)):x,y=pt(r,-AW);b.cyl(.012,16.5,16.5+h,'cl_steel',x-.16,y-.12,4)
        for r in(22.,26.2):x,y=pt(r,-AW);x-=.16;y-=.12;b.cyl(.03,16.5,17.,'cl_steel',x,y,6);b.box(x-.08,x+.14,y-.05,y+.05,16.97,17.08,'cl_perf','')
        for i in range(7):x,y=pt(25+rng.random()*9,150+i*11+rng.random()*4);b.box(x-.45,x+.45,y-.2,y+.2,RH,RH+.7,'acbox','b')
def rail(b,P,lv,m='cl_steel',h=.95,step=1.3):
    """steel rail along points (x,y,z): posts and two bars"""
    for (p,k) in zip(P,P[1:]):
        for d in(.5,h):b.tube((p[0],p[1],p[2]+d),(k[0],k[1],k[2]+d),.022,m,5 if lv>1 else 4)
        L=math.dist(p,k);n=max(1,round(L/step))
        for j in range(n+1):t=j/n;x,y,z=(p[i]+(k[i]-p[i])*t for i in range(3));b.box(x-.018,x+.018,y-.018,y+.018,z-.02,z+h,m,'bt')
def wing(b,sg,lv,rng):
    """end of the ring: white radial wall, grey shield before it, glazed stair between them, entrance with canopy. sg +1 north, -1 south (mirrored)"""
    with b.at(0,0,0,AW if sg>0 else 180-AW):
        def Q(r0,r1,z0,z1,off,m):q(b,min(sg*r0,sg*r1),max(sg*r0,sg*r1),z0,z1,-off,m)
        def B(r0,r1,o0,o1,z0,z1,m,skip=''):
            if sg<0:skip=skip.translate(str.maketrans('ew','we'))
            b.box(sg*r0,sg*r1,-o1,-o0,z0,z1,m,skip)               # skip: s = front, n = back, e = outer end, w = inner end
        def J(r0,r1,zs,m,off,ops=()):
            joints(b,min(sg*r0,sg*r1),max(sg*r0,sg*r1),zs,m,[(min(sg*o[0],sg*o[1]),max(sg*o[0],sg*o[1]),o[2],o[3]) for o in ops],-off-.006)
        def G(r0,r1,zs,cols,off,g=None):grid(b,min(sg*r0,sg*r1),max(sg*r0,sg*r1),zs,cols,-off,lv,rng,g)
        # white wall, grey foot
        zt=16.5;ze=4.1;B(19.9,37.9,-.45,0,ze,zt,'cl_panel');B(19.9,37.1,-.45,0,0,ze,'cl_base','bt')
        if lv>0:
            zs=[ze+.03+.655*j for j in range(1,19)];J(31.05,37.88,zs,'cl_joint',0);J(31.05,37.88,[ze+.02],'cl_joint',0);J(19.95,37.88,[z for z in zs if z>14.9],'cl_joint',0);J(31.1,37.08,[.68*j for j in range(1,6)],'cl_basej',0)
            x=sg*34.2;q(b,x-.01,x+.01,0,zt-.05,-.008,'cl_joint')
            for z in zs[::1]:                                     # joints run round the outer edge
                X=sg*37.906;F=[(X,0,z-.011),(X,.45,z-.011),(X,.45,z+.011),(X,0,z+.011)];b.face(F if sg>0 else F[::-1],'cl_joint')
        # shield with concave top
        top_=lambda r:13.82+(r-24.)**2*(.0195 if r>24 else .028)
        SO,SB=3.15,2.8;R0,R1=20.5,32.1;U=(23.42,26.4,8.35,11.55);L_=(23.42,26.4,4.5,7.72);E=(22.55,28.45,.6,3.6);n=14 if lv>0 else 6 if lv==0 else 4
        P=[(R0,0),(R1,0)]+[(R1+(R0-R1)*j/n,top_(R1+(R0-R1)*j/n)) for j in range(n+1)];rc=lambda o:[(o[0],o[2]),(o[1],o[2]),(o[1],o[3]),(o[0],o[3])]
        fx=lambda O:[(sg*r,z) for r,z in O][::sg]
        if lv<0:b.xz(fx(P),-SO,-SB,'cl_grey');[Q(*o,SO+.05,'glass') for o in(U,L_,E)]
        else:
            b.xz(fx(P),-SO,-SB,'cl_grey',[fx(rc(o)) for o in(U,L_,E)]);G(U[0],U[1],(U[2],10.55,U[3]),4,SB+.05);G(L_[0],L_[1],(4.5,5.65,6.7,7.72),4,SB+.05)
            G(E[0],E[1],(.6,2.72,3.6),6,SB+.05,'glass')
        B(31.65,32.1,2.3,SB,0,14.2,'cl_grey','sb')                # the outer tip is a free fin
        if lv>0:
            zs=[.31*j for j in range(1,45)];O=(U,L_,E)
            J(R0,R1,[z for z in zs if z<13.8],'cl_greyj',SO,O)
            for z in[.31*j for j in range(45,49)]:                # last courses run into the curve
                d=math.sqrt(max(0,(z-13.82)/.0195));J(min(R1,24+d+.05),R1,[z],'cl_greyj',SO)
            for z in[.62*j for j in range(1,24)]:
                X=sg*(R1+.006);F=[(X,-SO,z-.011),(X,-2.3,z-.011),(X,-2.3,z+.011),(X,-SO,z+.011)];b.face(F if sg>0 else F[::-1],'cl_greyj')
        # stair between shield and wall: glazed towards the road and, narrow, towards the court
        zr=12.9;B(20.5,31.,0,SB,zr,zr+.12,'cl_roof','n')
        def strip(r,a,c,out):                                     # vertical glazing across the gap
            p,k=((sg*r,-c),(sg*r,-a)) if out==(sg>0) else ((sg*r,-a),(sg*r,-c))
            L=abs(c-a);T=[.3,1.5,2.75,3.8,4.7,5.72,6.74,7.77,8.67,9.69,10.71,11.74,12.62]
            with edge(b,p,k):
                q(b,0,L,0,.3,0,'cl_base');q(b,0,L,12.62,13.02,0,'cl_panel')
                if lv<0:q(b,0,L,.3,12.62,0,'glass');return
                grid(b,0,L,T,4 if L>1.5 else 2,.06,lv,rng,'glass_b')
                for x0,x1,F in((0,.06,1),(L-.06,L,1)):b.box(x0,x1,0,.06,.3,12.62,'cl_frame','nbt')
                b.face([(0,0,.3),(L,0,.3),(L,.06,.3),(0,.06,.3)],'cl_base');b.face([(0,.06,12.62),(L,.06,12.62),(L,0,12.62),(0,0,12.62)],'cl_panel')
                if lv>0:
                    for z0,z1 in((3.8,4.7),(7.77,8.67)):
                        for i in range(4 if L>1.5 else 2):w=L/(4 if L>1.5 else 2);q(b,w*i+.05,w*(i+1)-.05,z0+.04,z1-.04,.045,'cl_green')
                else:[q(b,.06,L-.06,z0,z1,.045,'cl_green') for z0,z1 in((3.8,4.7),(7.77,8.67))]
        strip(31.,.0,SB,True);strip(20.55,1.2,SB,False)
        B(20.5,20.95,0,1.2,0,13.02,'cl_grey','be')
        # balcony of the upper opening
        B(22.75,27.1,SO,4.12,8.12,8.33,'cl_conc','n')
        if lv>=0:
            hr=8.33
            for z in((.27,.5,.73,.98) if lv>0 else (.5,.98)):
                B(22.85,27.,4.03,4.07,hr+z-.02,hr+z+.02,'cl_steel');B(22.85,22.89,SO,4.03,hr+z-.02,hr+z+.02,'cl_steel','ns');B(26.96,27.,SO,4.03,hr+z-.02,hr+z+.02,'cl_steel','ns')
            for r in(22.85,23.88,24.9,25.93,26.96):B(r,r+.04,4.03,4.07,hr,hr+.98,'cl_steel','bt')
        # sun frames of thin steel over the two openings: grid out from the wall, ends bent down
        if lv>0:
            for o in(U,L_):
                z=o[3]+.3;r0,r1=o[0]-.55,o[1]+.55;T=lambda p,k,w=.018:b.tube((sg*p[0],-p[1],p[2]),(sg*k[0],-k[1],k[2]),w,'cl_shaded',5 if lv>1 else 4);f=SO+.85
                for d in((.85,.45,.1) if lv>1 else (.85,.4)):T((r0,SO+d,z),(r1,SO+d,z))
                for k in range(9 if lv>1 else 6):r=r0+(r1-r0)*k/(8 if lv>1 else 5);T((r,SO,z+.03),(r,f,z+.03),.014)
                for r in(r0,r1):T((r,f,z),(r,f,z-.75));T((r,f-.02,z-.75),(r,SO,z-.75))
        # canopy: glass on white steel, hung from two pairs of rods
        r0,r1=21.75,30.45;zc=3.82;D=5.2
        if lv<0:B(r0,r1,SO,D,zc,zc+.16,'cl_canopy','n')
        else:
            B(r0,r1,D-.1,D,zc-.02,zc+.2,'cl_shade');B(r0,r0+.1,SO,D-.1,zc,zc+.18,'cl_shade','ns');B(r1-.1,r1,SO,D-.1,zc,zc+.18,'cl_shade','ns');B(r0+.1,r1-.1,SO,D-.1,zc+.13,zc+.16,'cl_canopy','n')
            for k in range(1,6):r=r0+(r1-r0)*k/6;B(r-.05,r+.05,SO,D-.1,zc,zc+.129,'cl_shade','nst')
            if lv>0:
                for r in(23.45,29.1):
                    B(r-.09,r+.09,SO,SO+.05,5.35,5.6,'cl_steel','n')
                    for d in(-1.15,1.15):b.tube((sg*r,-SO-.05,5.48),(sg*(r+d),-D+.12,zc+.19),.022,'cl_steel',6)
                for r in(E[0]-.45,E[1]+.45):b.ball(.13,sg*r,-SO-.13,2.65,'cl_lamp',10)
                B(E[1]+.35,E[1]+.75,SO,SO+.03,1.55,1.85,'cl_notice','n');B(E[0]-.85,E[0]-.5,SO,SO+.03,1.6,1.85,'cl_steel','n')
                if sg>0:                                       # clear glass pane that hangs at the outer end of the north canopy: only its edges and clamps show
                    for a,c,z0,z1 in((SO+.06,SO+.085,1.75,zc),(D-.47,D-.445,1.75,zc),(SO+.085,D-.47,1.75,1.775)):B(30.36,30.385,a,c,z0,z1,'cl_canopy')
        # steps, landing, ramp
        ra,rb=21.2,30.55
        for k in range(4) if lv>=0 else (3,):B(ra,rb,SO,4.55+.36*(3-k),.15*k if lv>=0 else 0,.15*(k+1),'cl_step','nb')
        B(ra+.02,rb-.02,SO,4.53,.6,.604,'cl_stept','nbews')
        if lv>=0:
            z0=.6;X0,X1=30.55,37.3;o0,o1=4.35,6.0                    # ramp with black cheeks
            for a,c in((o0,o0+.18),(o1-.18,o1)):
                F=[(X0,0),(X1,0),(X1,.12),(X0,z0+.12)];b.xz(fx(F),-c,-a,'cl_step')
            F=[(sg*X0,-o1+.18,z0),(sg*X0,-o0-.18,z0),(sg*X1,-o0-.18,.01),(sg*X1,-o1+.18,.01)];b.face(F if sg<0 else F[::-1],'cl_stept')
            B(32.15,34.2,.02,2.9,0,.32,'cl_land','bn');B(30.98,32.15,.0,2.28,0,.3,'cl_land','bn')            # low landing before the stair door
            if lv>0:
                for o in(o0+.09,o1-.09):rail(b,[(sg*X0,-o,z0+.12),(sg*X1,-o,.12)],lv)
                rail(b,[(sg*32.3,-2.8,.32),(sg*34.1,-2.8,.32)],lv);rail(b,[(sg*30.4,-4.4,.6),(sg*30.4,-3.3,.6)],lv)
                B(33.6,33.95,.0,.03,1.45,1.8,'cl_notice','n')
                for k in range(8):                             # white hoops for bicycles at the foot of the wall
                    r=34.7+k*.31
                    for d in(-.1,.1):b.tube((sg*(r+d),-1.2,0),(sg*(r+d),-1.2,.52),.016,'cl_white',5)
                    b.tube((sg*(r-.1),-1.2,.52),(sg*(r+.1),-1.2,.52),.016,'cl_white',5)
                B(34.5,37.1,1.18,1.22,.18,.22,'cl_white')
                # doors: bars, band of stickers on the glass
                for r in(24.45,24.6,25.4,25.55,26.4,26.55):b.tube((sg*r,-SB-(.125 if lv>1 else .088),1.35),(sg*r,-SB-(.125 if lv>1 else .088),2.),.016,'cl_steel',5)
                for k in range(6):r=E[0]+(E[1]-E[0])*(k+.5)/6;Q(r-.42,r+.42,1.76,1.84,SB+.055,'cl_stick');Q(r-.42,r+.42,1.71,1.755,SB+.055,'cl_sticky')
        # low corner house at the court end of the shield
        re,o_=(16.1,2.25) if sg>0 else (17.5,2.7)
        zq=4.4;gl=(re+.45,20.0,.35,3.55)
        B(re,20.5,o_-.3,o_,0,zq,'cl_grey','bnt') if lv<0 else (Q(re,gl[0],0,zq,o_,'cl_grey'),Q(gl[1],20.5,0,zq,o_,'cl_grey'),Q(gl[0],gl[1],0,gl[2],o_,'cl_grey'),Q(gl[0],gl[1],gl[3],zq,o_,'cl_grey'),G(gl[0],gl[1],(.35,2.6,3.55),3,o_-.12),
           B(gl[0]-.001,gl[0],o_-.12,o_,.35,3.55,'cl_frame','snbtw'),B(gl[1],gl[1]+.001,o_-.12,o_,.35,3.55,'cl_frame','snbte'),B(gl[0],gl[1],o_-.12,o_,.349,.35,'cl_frame','snbwe'),B(gl[0],gl[1],o_-.12,o_,3.55,3.551,'cl_grey','sntwe'))
        if lv<0:Q(*gl,o_+.05,'glass')
        if lv>0:J(re,20.5,[.61*j for j in range(1,7)],'cl_greyj',o_,[(gl[0],gl[1],gl[2],gl[3])])
    # its curved back along the ring wall, world angles
    re,o_=(16.1,2.25) if sg>0 else (17.5,2.7);rr=math.hypot(re,o_);a0=AW-math.degrees(math.atan2(o_,re));a1=86. if sg>0 else 63.;A_=[a0+(a1-a0)*j/6 for j in range(7)];S=lambda a:a if sg>0 else 360-a
    for u,v in zip(A_,A_[1:]):
        p,k=(pt(rr,S(v)),pt(rr,S(u))) if sg>0 else (pt(rr,S(u)),pt(rr,S(v)));L=math.dist(p,k)
        with edge(b,p,k):hole(b,0,L,0,4.4,'cl_grey',[(.25,L-.25,(.35,2.6,3.55),2)] if sg>0 and u>AW-2 else [],lv,rng,.12)
    e0,e1=pt(rr,S(a1)),pt(RI+.4,S(a1));p,k=(e1,e0) if sg>0 else (e0,e1)
    p,k=(e1,e0) if sg>0 else (e0,e1)
    with edge(b,p,k):q(b,0,math.dist(p,k),0,4.4,0,'cl_grey')
    cs,sn=math.cos(math.radians(S(AW))),math.sin(math.radians(S(AW)));nx,ny=(sn,-cs) if sg>0 else (-sn,cs);W=lambda r,o:(cs*r+nx*o,sn*r+ny*o)
    P=[W(20.5,o_)]+[pt(RI+.3,S(AW+(a1-AW)*j/5)) for j in range(0,6)]+[pt(rr,S(a)) for a in A_[::-1]]
    P=P if area(P)>0 else P[::-1];b.fill([(*p,4.397) for p in P],'cl_roofd')
def forecourt(b,lv,rng):
    """kerbs, soil, planters: outlines from patch_clou.py, which lays the paving round them"""
    if lv<0:return
    P=runpy.run_path(ROOT+'/blender/patch_clou.py');zk,zs=P['CL_BZ'];n=10 if lv>0 else 6 if lv==0 else 4;k=.24
    for r0,r1,a0,a1 in P['CL_BED']:
        arcb(b,r0,r0+k,a0,a1,0,zk,'cl_kerb',n,'be');arct(b,r0+k,r1,a0,a1,zs,'cl_soil',n);d=math.degrees(k/r1)
        for a in(a0,a1-d):
            with b.at(0,0,0,a+d/2):b.box(r0+.004,r1,-k/2,k/2,0,zk-.003,'cl_kerb','b')
    (x,y),r=P['CL_DISC']
    with b.at(x,y):m=n*3;arcb(b,r-.3,r,0,360,0,zk,'cl_kerb',m,'be');arct(b,0.001,r-.3,0,360,zs,'cl_soil',m)
    e=P['CL_PS'];zk,zs=P['CL_PZ']
    for x,y in P['CL_PL']:
        with b.at(x,y,0,3.3):
            for Q_ in((-e,e,-e,-e+.2),(-e,e,e-.2,e),(-e,-e+.2,-e+.2,e-.2),(e-.2,e,-e+.2,e-.2)):b.box(*Q_,0,zk,'cl_kerb','b')
            b.face([(-e+.2,-e+.2,zs),(e-.2,-e+.2,zs),(e-.2,e-.2,zs),(-e+.2,e-.2,zs)],'cl_soil')
def clou(s):
    s.A=0;b,lv,rng=s.b,s.lv,s.rng;b.at(335-s.cx,685.7-s.cy,0)
    court(b,lv,rng);porch(b,lv,rng);outer(b,lv,rng);roofs(b,lv,rng);wing(b,1,lv,rng);wing(b,-1,lv,rng);forecourt(b,lv,rng)
    b.pop()
