"""水木清華: the terrace of the back hall of 工字厅 with its stairs and balustrades (terrace(), called by z_gongzi.gongzi in the compound frame) and the solid landscape round the pond (extra(), world frame, called by z_gongzi.extra):
layered rock banks, marble landing, lookout with standing stones, rock falls, hill with its paths, base of 闻亭, parapets of 自清亭, bollards and chains. Outlines and levels come from patch_shuimu.py, facts and sources from research/b_shuimu.md."""
from zkit import *
import random,math
import patch_shuimu as PS
import kit as _k
_k.SIZE.update(sh_rock=2.4,sh_rocky=2.4,sh_rockd=2.4)
PLAIN.update(sh_marble=((.365,.375,.355),.6,0),sh_marbled=((.31,.32,.305),.7,0),sh_joint=((.10,.10,.095),.9,0),sh_post=((.020,.020,.022),.4,.3),sh_fall=((.50,.56,.57),.2,0),sh_pada=((.060,.125,.034),.38,0),sh_padb=((.13,.175,.050),.42,0),sh_padc=((.20,.19,.055),.5,0),sh_pale=((.47,.45,.40),.8,0),sh_carve=((.20,.215,.225),.8,0),sh_far=((.27,.26,.235),.9,0),sh_farhill=((.075,.085,.045),.95,0))
M_,MD,J='sh_marble','sh_marbled','sh_joint'
T_=.54                                                     # terrace paving above the ground; hall floor .92 (z_gongzi), water -.55: joint solution of four photos, 2.1 px rms
D_=7.34;E_=9.49;SG=1.62;LANDZ=-.42                         # rail line north of the columns; half width; half stair gap (post centres); landing stone
def _sm(b):return b
# ------------------------------------------------------------------ balustrade
def post(b,x,y,z,lv,h=.85,r=.10):
    """square shaft with a sunk field, cap = thick disc with four rings (水木清华堂.JPG)"""
    s=h-.27
    if lv<0:b.box(x-r*.8,x+r*.8,y-r*.8,y+r*.8,z,z+h,M_,'b');return
    b.box(x-r,x+r,y-r,y+r,z,z+s,M_,'b')
    if lv<1:b.box(x-r*.85,x+r*.85,y-r*.85,y+r*.85,z+s,z+h,M_,'b');return
    if lv>1:
        for a in range(4):
            with b.at(x,y,z,90*a):
                for q0,q1,z0,z1 in((-.066,-.056,.07,s-.06),(.056,.066,.07,s-.06),(-.056,.056,.07,.08),(-.056,.056,s-.07,s-.06)):b.face([(q0,-r-.0015,z0),(q1,-r-.0015,z0),(q1,-r-.0015,z1),(q0,-r-.0015,z1)],MD)
    q=.094;c=z+s;n=18 if lv>1 else 8
    if lv<2:b.lathe([(.078,c),(.078,c+.03),(q,c+.034),(q,z+h-.012),(q-.02,z+h),(0,z+h)],M_,n,x,y);return
    b.lathe([(.086,c),(.086,z+h-.02)],MD,n,x,y);a=(z+h-c-.034)/4                 # neck, seen as the dark grooves between the rings
    for i in range(4):
        z0=c+.030+a*i;z1=z0+a-.007;b.lathe([(.086,z0),(q-.002,z0+.001),(q,z0+.003),(q,z1-.003),(q-.002,z1-.001),(.086 if i<3 else 0,z1)],M_,n,x,y)
def _clouds(w,h,lv):
    """the pierced field: two openings with cusped edges left and right of the carved knot, a thin branch between (x along, z)"""
    n=11 if lv>1 else 6;O=[]
    for s in(-1,1):
        cx=s*w*.225;L=[]
        for i in range(n):
            t=2*math.pi*i/n;c=1+(.16*math.cos(3*t+.5) if lv>1 else 0);L.append((cx+w*.175*math.cos(t)*c,h*.5+h*.185*math.sin(t)*c))
        O.append(L)
    return O
def panel(b,p,q,z0,z1,lv,h=.56,t=.055):
    """solid slab between two posts on a low sill: raised frame, sunk field, two pierced openings and carved lotus between them. z0,z1 = level at p and at q"""
    L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));sl=(z1-z0)/L;e=.10
    with b.at(p[0],p[1],z0,a):
        b.push(Matrix(((1,0,0,0),(0,1,0,0),(sl,0,1,0),(0,0,0,1))))
        b.box(e*.6,L-e*.6,-.10,.10,0,.10,M_,'b' if lv>0 else 'bwe')
        x0,x1=e*.9,L-e*.9;w=x1-x0
        if lv<1:b.box(x0,x1,-t,t,.10,h,M_,'bwe')
        else:
            H=_clouds(w,h-.10,lv);b.xz([(x0,.10),(x1,.10),(x1,h),(x0,h)],-t,t,M_,[[(x0+w/2+u,.10+v) for u,v in o] for o in H])
            for sd in(-1,1):
                y=sd*(t+.002);F=lambda u0,u1,v0,v1,m,d=0:b.face([(u0,y+sd*d,v0),(u1,y+sd*d,v0),(u1,y+sd*d,v1),(u0,y+sd*d,v1)][::-sd],m)
                g=.03
                for u0,u1,v0,v1 in((x0+g,x1-g,h-.050,h-.042),(x0+g,x1-g,.135,.143),(x0+g,x0+g+.008,.143,h-.05),(x1-g-.008,x1-g,.143,h-.05)):F(u0,u1,v0,v1,MD)
                if lv>1:                               # knot, branch and buds in relief
                    c=x0+w/2;zc=.10+(h-.10)*.5
                    for du,dv,r,rz in((0,.0,.085,.07),(-.075,.055,.05,.04),(.075,.055,.05,.04),(0,.09,.05,.038),(-.40*w,.0,.035,.05),(.40*w,.0,.035,.05),(-.22*w,-.125,.09,.022),(.22*w,-.125,.09,.022),(-.22*w,.115,.10,.022),(.22*w,.115,.10,.022)):
                        n=9;R=[(c+du+r*math.cos(2*math.pi*i/n),y+sd*.004,zc+dv+rz*math.sin(2*math.pi*i/n)) for i in range(n)];C=(c+du,y+sd*.026,zc+dv)
                        for i in range(n):b.face([R[i],R[(i+1)%n],C][::-sd],M_,None,True)
                else:
                    c=x0+w/2;zc=.10+(h-.10)*.5;b.face([(c-.07,y+sd*.012,zc-.06),(c+.07,y+sd*.012,zc-.06),(c+.09,y+sd*.012,zc+.05),(c,y+sd*.012,zc+.12),(c-.09,y+sd*.012,zc+.05)][::-sd],MD)
        b.pop()
def drum(b,x,y,z,a,lv,L=1.55,sl=0.,h=.56,r=.215):
    """end stone in direction a: quarter hollow from the post, drum with rings, then cloud lumps running out; sheared with the slope of its base"""
    with b.at(x,y,z,a):
        b.push(Matrix(((1,0,0,0),(0,1,0,0),(sl,0,1,0),(0,0,0,1))))
        c=(.40,.37);n=9 if lv>1 else 5;P=[(0,0),(L,0),(L,.07)]
        if lv>=0:
            k=3 if lv>0 else 1;xs=c[0]+r*.72
            for i in range(k):                         # cloud lumps, low to high, going back to the drum
                u1=L-(L-xs)*i/k;u0=L-(L-xs)*(i+1)/k;hh=.10+.075*(i+1);m=4 if lv>1 else 2
                for j in range(m+1):t=math.pi*.5*j/m;P.append((u1-(u1-u0)*(1-math.cos(t))*.95,hh-.075+.075*math.sin(t)+.02*(i>0)))
        for j in range(n+1):t=math.radians(-20+(200-(-20))*j/n);P.append((c[0]+r*math.cos(t),c[1]+r*math.sin(t)))
        P+=[(.10,h-.10),(.05,h-.02),(0,h)];b.xz(P,-.07,.07,M_)
        if lv>0:
            for sd in(-1,1):
                for q,d,m in((r*.86,.018,M_),(r*.50,.034,MD),(r*.30,.046,M_)):
                    N=16 if lv>1 else 8;R=[(c[0]+q*math.cos(2*math.pi*i/N),c[1]+q*math.sin(2*math.pi*i/N)) for i in range(N)];y=sd*(.07+d)
                    b.fill([(u,y,v) for u,v in R][::-sd],m)
                    for i in range(N):
                        (u0,v0),(u1,v1)=R[i],R[(i+1)%N];b.face([(u0,sd*.07,v0),(u1,sd*.07,v1),(u1,y,v1),(u0,y,v0)][::-sd],m)
        b.pop()
def flight(b,w,z0,z1,n,t,lv,side=.30,zb=-.7,m=M_):
    """steps going out along +x from x=0 at level z0 down to z1: n risers, treads t, open width w; sloping side stones"""
    r=(z0-z1)/n;L=(n-1)*t
    for i in range(1,n):b.box((i-1)*t,i*t,-w/2,w/2,zb,z0-r*i,m,'bw' if i>1 else 'b')
    for s in(-1,1):
        y0,y1=(w/2,w/2+side) if s>0 else (-w/2-side,-w/2);b.xz([(0,zb),(L+.30,zb),(L+.30,z1+.05),(0,z0+.0)],y0,y1,m)
def terrace(b,xc,yc,lv):
    """frame of the compound: xc = axis of the back hall, yc = its column line; v = y-yc towards the water"""
    with b.at(xc,yc,0,0):
        X,Y=E_+.12,D_+.12;s=.13;zt=T_;v0=.55
        b.box(-X,X,v0,Y,-1.15,zt-.24,'g_granite','bt');b.box(-X-s,X+s,v0,Y+s,zt-.24,zt,M_,'t' if lv>=0 else '')
        if lv>=0:
            g=.36;b.fill([(-X-s,v0,zt),(-X+g,v0,zt),(-X+g,Y-g,zt),(X-g,Y-g,zt),(X-g,v0,zt),(X+s,v0,zt),(X+s,Y+s,zt),(-X-s,Y+s,zt)],M_);b.face([(-X+g,v0,zt),(X-g,v0,zt),(X-g,Y-g,zt),(-X+g,Y-g,zt)],'g_slate_path')           # broken grey-blue slabs inside a marble border
            b.box(-X-.06,X+.06,Y-.2,Y+.07,-1.15,PS.SH_Z+.07,'g_granite','b');[b.box(k*(X-.2) if k>0 else -X-.06,X+.06 if k>0 else -X+.2,v0+4.2,Y,-1.15,PS.SH_Z+.07,'g_granite','b') for k in(-1,1)]     # projecting foot course at the water line
        if lv>0:                                          # joints of the ashlar: three courses, 1-1.4 m stones
            rg=random.Random(4);Z=[PS.SH_Z+.07,-.18,.05,zt-.24]
            def jl(fr,L):
                with b.at(*fr):
                    for z in Z[1:3]:b.face([(0,-.004,z-.007),(L,-.004,z-.007),(L,-.004,z+.007),(0,-.004,z+.007)],J)
                    for z0,z1 in zip(Z,Z[1:]):
                        x=rg.uniform(.4,1.1)
                        while x<L-.2:b.face([(x,-.004,z0),(x+.012,-.004,z0),(x+.012,-.004,z1),(x,-.004,z1)],J);x+=rg.uniform(.85,1.5)
                    x=rg.uniform(1.,1.8)
                    while x<L-.4:b.face([(x,-s-.003,zt-.24),(x+.010,-s-.003,zt-.24),(x+.010,-s-.003,zt),(x,-s-.003,zt)],J);x+=rg.uniform(1.3,2.3)
            jl((X,Y,0,180),2*X);jl((-X,Y,0,-90),Y-v0);jl((X,v0,0,90),Y-v0)
        # ---- balustrade: five panels each side of the stair, two on each short side before the side stair, two behind it
        N=[E_-(E_-SG)*i/5 for i in range(6)]
        for sd in(-1,1):
            F=[(sd*x,D_) for x in N];S=[(sd*E_,D_-1.12*i) for i in range(3)];B=[(sd*E_,3.55-1.12*i) for i in range(3)]
            for L in(F,S,B):
                for p,q in zip(L,L[1:]):panel(b,p,q,zt,zt,lv)
                if lv<0 and L is S:break
            if lv<0:continue
            for p in F+S[1:]+B:post(b,*p,zt,lv)
            # side stair, going out to the paths along the shore
            y=(S[-1][1]+B[0][1])/2;w=S[-1][1]-B[0][1]-.30;out=0 if sd>0 else 180
            with b.at(sd*(X+s),y,0,out):flight(b,w,zt,0.,3,.40,lv,.30,-.6)
            for q in(S[-1],B[0]):drum(b,q[0]+sd*.10,q[1],zt-.01,out,lv,1.5,-.42)
        # ---- stair to the water and the big landing stone
        n=6;t=.30;L=(n-1)*t
        with b.at(0,Y+s,0,90):flight(b,2*SG-.34,zt,LANDZ,n,t,lv,.34,-1.15)
        b.box(-3.25,1.95,Y+s-.02,10.55,LANDZ-.20,LANDZ,M_,'' if lv>=0 else 'b');b.box(-3.05,1.75,Y+s,10.35,-1.15,LANDZ-.20,'granite','bt')
        if lv>0:
            for x in(-1.62,.02):b.face([(x,Y+s+L+.31,LANDZ+.003),(x+.012,Y+s+L+.31,LANDZ+.003),(x+.012,10.55,LANDZ+.003),(x,10.55,LANDZ+.003)],J)
        sl=(LANDZ+.05-zt)/(L+.30)
        for sd in(-1,1):
            if lv<0:break
            x=sd*SG;y0,y1=D_+.02,8.62;zq=zt+sl*(y1-Y-s);panel(b,(x,y0),(x,y1),zt+.0,zq,lv);post(b,x,y1,zq-.02,lv,.85);drum(b,x,y1+.10,zq+sl*.10,90,lv,.82,sl,.56,.20)
        # ---- one long step before the middle of the hall platform
        b.box(-2.75,2.85,v0,1.12,zt-.02,zt+.19,'granite' if lv<1 else 'g_granite','b')
# ------------------------------------------------------------------ layered stone
ROCKM=('sh_rock','sh_rocky','sh_rockd')
def ledge(b,x,y,z0,z1,L,W,a,tone,lv,rg,wild=.13,bed=.27,lean=0.):
    """block of bedded stone: irregular plan, beds that step in and out a little, nearly flat broken top. L along direction a"""
    n=(12,8,6)[2-max(lv,0)];bed*=rg.uniform(.75,1.7);nb=max(1,min((7,2,1)[2-max(lv,0)],round((z1-z0)/bed)));m=ROCKM[tone];ph=rg.uniform(0,6.28);R=[]
    e=rg.uniform(2.6,4.2);J0=[1+rg.uniform(-wild,wild*.6) for _ in range(n)];an=[2*math.pi*(i+rg.uniform(-.28,.28))/n+ph for i in range(n)]
    ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a))
    def ring(k,z,dz=0.):
        o=[]
        for i in range(n):
            c,s=math.cos(an[i]),math.sin(an[i]);r=1/(abs(c)**e+abs(s)**e)**(1/e)*J0[i]*k*(1+rg.uniform(-.035,.035));u,v=c*r*L/2,s*r*W/2;o.append((x+u*ca-v*sa+lean*(z-z0)*ca,y+u*sa+v*ca+lean*(z-z0)*sa,z+(rg.uniform(-dz,dz))))
        return o
    rs=[];q=[rg.uniform(.35,1.6) for _ in range(nb)];zz=[z0+(z1-z0)*sum(q[:i])/sum(q) for i in range(nb+1)];k=1.
    for i in range(nb):
        k=(1.02-.05*i/max(1,nb-1) if nb>1 else 1.)+rg.uniform(-.085,.085);d=.0 if lv<1 else .02
        rs.append(ring(k,zz[i]+(.02 if i else 0),0 if i==0 else d));
        if lv>1 and zz[i+1]-zz[i]>.2:rs.append(ring(k*1.03,(zz[i]+zz[i+1])/2,.03))
        rs.append(ring(k*(.985 if i<nb-1 else .97),zz[i+1]-(.0 if i<nb-1 else .05+.04*rg.random()),d if i<nb-1 else .03))
    if lv>0:rs.append(ring(.80,z1,.045))
    for A,C in zip(rs,rs[1:]):
        for i in range(n):
            j=(i+1)%n;b.face([A[i],A[j],C[j]],m);b.face([A[i],C[j],C[i]],m)
    A=rs[-1];c=(sum(p[0] for p in A)/n,sum(p[1] for p in A)/n,z1+rg.uniform(-.02,.05))
    for i in range(n):b.face([A[i],A[(i+1)%n],c],m)
def standing(b,x,y,z0,h,w,a,tone,lv,rg):
    """tall pitted stone set on end, narrow at the foot and broken at the head (水木清華池塘.jpg)"""
    from mathutils import noise
    n=(22,11,6)[2-max(lv,0)];k=(26,11,4)[2-max(lv,0)];o0=V((rg.uniform(0,50),rg.uniform(0,50),rg.uniform(0,50)));rs=[];ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a));m=ROCKM[tone]
    P=[(0,.86),(.12,.80),(.30,.62),(.48,.86),(.66,1.02),(.82,.90),(.93,.72),(1.,.42)]                  # foot, waist, shoulders, blunt head
    def pr(t):
        for (a0,b0),(a1,b1) in zip(P,P[1:]):
            if t<=a1:return b0+(b1-b0)*(t-a0)/(a1-a0)
        return P[-1][1]
    for i in range(k+1):
        t=i/k;o=[];ox=.10*w*math.sin(4*t+o0.x)
        for j in range(n):
            q=2*math.pi*j/n;c,s=math.cos(q),math.sin(q);v=V((c*.9,s*.9,h*t*.95))+o0;f=1+.48*noise.noise(v*1.15)+(.40*noise.noise(v*2.6) if lv>0 else 0)-(.55*max(0,noise.noise(v*3.3+V((9,0,0)))-.12) if lv>0 else 0)
            r=w/2*pr(t)*f;u,l=ox+r*c,r*.68*s;o.append((x+u*ca-l*sa,y+u*sa+l*ca,z0+h*t+(.10*h*noise.noise(v*1.7) if 0<i else 0)))
        rs.append(o)
    for A,C in zip(rs,rs[1:]):
        for i in range(n):j=(i+1)%n;b.face([A[i],A[j],C[j]],m);b.face([A[i],C[j],C[i]],m)
    A=rs[-1];c=(sum(p[0] for p in A)/n,sum(p[1] for p in A)/n,z0+h*1.03)
    for i in range(n):b.face([A[i],A[(i+1)%n],c],m)
def banks(b,lv):
    """earth face under the rocks, from the bed of the pond up to the ground"""
    for L in(PS.SH_POND,PS.SH_CREEK):
        n=len(L)
        for i in range(n):p,q=L[i],L[(i+1)%n];b.face([(*q,-1.1),(*p,-1.1),(*p,.0),(*q,.0)],'sh_rock' if lv>0 else 'sh_far')
def _uv(x,y):
    a=math.radians(PS.SH_GA);X,Y=x-PS.SH_GC[0],y-PS.SH_GC[1];return X*math.cos(a)+Y*math.sin(a)-PS.SH_AX,-X*math.sin(a)+Y*math.cos(a)-PS.SH_YC
def shore(b,ring,lv,rg,mode):
    """two rows of ledges: one standing in the water, one set back and higher. mode(x,y) -> None (nothing here) or (top of the front row, top of the back row, tone probability of the warm stone, size)"""
    n=len(ring);step=(1.,1.,1.9)[2-max(lv,0)]
    S=[0]
    for i in range(n):S.append(S[-1]+math.dist(ring[i],ring[(i+1)%n]))
    def at(d):
        d%=S[-1];i=max(k for k in range(n) if S[k]<=d);p,q=ring[i],ring[(i+1)%n];l=S[i+1]-S[i] or 1;t=(d-S[i])/l;return p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
    for row in(0,1):
        d=0.
        while d<S[-1]:
            x,y,a=at(d);m=mode(x,y);L=rg.uniform(.8,1.9)*step*(.85 if row else 1.)
            if m is None:d+=.5;continue
            f,k,w,sz=m;L*=sz;x,y,a=at(d+L*.45);m2=mode(x,y);nx,ny=math.sin(math.radians(a)),-math.cos(math.radians(a))          # CCW ring: (nx, ny) points to the land
            if m2 is not None and (row==0 or lv>0 or rg.random()<.5):
                W=rg.uniform(.75,1.15)*sz;o=(-.14 if row==0 else .62)*max(.8,sz)+rg.uniform(-.08,.12);top=(f if row==0 else k)+rg.uniform(-.17,.17)
                if not(row==1 and rg.random()<.16):ledge(b,x+nx*o,y+ny*o,-1.0 if row==0 else -.35,top,L*1.10,W,a+rg.uniform(-9,9),1 if rg.random()<w else 0,lv,rg)
            d+=L*.92
def filler(b,lv,rg):
    """small stones between the big ones and the paving at both side stairs (清華大學水木清華堂.jpg)"""
    if lv<1:return
    for x0,y0,x1,y1,n in((-146.5,-51.6,-137.6,-53.6,16),(-137.4,-53.2,-134.2,-55.8,9),(-104.6,-54.8,-100.4,-53.6,8)):
        for i in range(n):
            t=(i+rg.random()*.7)/n;s=rg.uniform(.35,.8);ledge(b,x0+(x1-x0)*t+rg.uniform(-.3,.3),y0+(y1-y0)*t+rg.uniform(-.45,.45),-.25,rg.uniform(.06,.26),s,s*rg.uniform(.6,.9),rg.uniform(0,180),0 if rg.random()<.7 else 1,lv,rg,.14)
def mode_pond(x,y):
    u,v=_uv(x,y)
    if abs(u)<9.75 and v<12:return None                                   # terrace front
    if abs(u)<16 and v<14:return(.02,.30,.25,.88)                       # big blocks at both side stairs
    if math.hypot(x-PS.SH_LAND[0],y-PS.SH_LAND[1])<2.2:return None
    if x<-212.5:return(.02,.30,.55,1.25)                                  # broad stone place at the west end
    if y<-42 and -140.6<x<-129.6:return(-.30,.05,.3,.74)                    # low flat stones: open water up to the foot of the terrace (水木清华堂.JPG)
    if y<-42 and x<-141:return(-.03,.17,.35,1.)                           # south shore west of the terrace
    if y<-42:return(-.05,.18,.35,1.)
    if x>-93.5:return(-.22,.12,.7,.95)                                    # east end below the pavilion: low warm stones
    if -123<x<-101:return(-.38,.06,.3,.75)                                # reeds stand here
    if x>-101:return(-.25,.10,.5,.9)
    if -146<x<-123:return(-.10,.30,.6,1.1)                                # lookout and the yellow boulders beside it
    if math.hypot(x-PS.SH_ZHU[0],y-PS.SH_ZHU[1])<2.6:return(-.10,-.05,.3,1.1)
    if -187<x<-171:return(-.12,.04,.3,1.15)                               # flat ledge of the statue
    return(-.06,.24,.3,1.05)
def mode_creek(x,y):
    if x<-75.6 and y>-25.4+.0*x and (x+79)*.77+(y+23.8)*-.64<0 and x>-81.6:return None
    if x<-79.5:return(-.10,.16,.2,.8)                                    # rock fall
    if y<-20.2 or x>-67:return(-.04,.12,.2,.8)
    return(.05,.62,.2,1.05)                                               # far bank: ledges two high
def fall(b,x,y,a,w,H,lv,rg,tone=0):
    """rock fall facing -y of its own frame: three shelves of bedded stone, a pair of tall boulders at the head, thin sheets of water"""
    ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a));W=lambda u,v:(x+u*ca-v*sa,y+u*sa+v*ca)
    tiers=[(.0,.30*H,1.00),(.75,.62*H,.86),(1.65,H,.66)]
    for i,(v,z,f) in enumerate(tiers):
        n=3 if lv>0 else 2
        for j in range(n):
            u=(j-(n-1)/2)*w*f/n+rg.uniform(-.1,.1);p=W(u,v+.55);ledge(b,*p,-1.0 if i==0 else z-.9,PS.SH_Z+.55+z+rg.uniform(-.05,.05)-.02,w*f/n*1.22,1.5,a+rg.uniform(-5,5),tone if rg.random()<.85 else 0,lv,rg,.12)
    if lv<0:return
    top=PS.SH_Z+.55+H
    for u,v,h,r in((-.22*w,2.6,1.15,.95),(-.44*w,2.7,.75,.8),(.34*w,2.5,.55,1.2)) if tone==1 else ((-.24*w,2.3,.38,1.5),(.14*w,2.5,.22,1.7),(-.50*w,1.9,-.15,1.3)):ledge(b,*W(u,v),top-2.1,top+h,r,r*.9,a+rg.uniform(-30,30),tone,lv,rg,.2)
    for s in(-1,1):
        for k in range(3 if lv>0 else 1):ledge(b,*W(s*w*(.62+.04*k),.4+.95*k),-1.0 if k==0 else -.5,.15+.33*k*H/1.6+rg.uniform(-.1,.1),1.3,1.1,a+rg.uniform(-30,30),tone,lv,rg)
    if lv>0:
        Z=[top+.05]+[PS.SH_Z+.55+z+.045 for _,z,_ in tiers[1::-1]]+[PS.SH_Z+.01];V=[1.62,.70,-.10]
        m=7 if lv>1 else 3;thin=tone==2
        for i in range(3):                                # water over each edge: many strips of unequal width, breaking up on the way down
            u=-.36*w
            while u<.36*w:
                ww=rg.uniform(.03,.09) if thin else rg.uniform(.10,.30);g=rg.uniform(.10,.75) if thin else rg.uniform(.02,.20);o=rg.uniform(-.05,.05);e=rg.uniform(.55,1.0) if thin else 1.;L=[]
                for j in range(m+1):
                    t=j/m*e;v=V[i]+o+(.30-.48*t**.5 if j else .30);k=(1-.35*t) if thin else (1+.25*t);c=u+ww/2+.015*math.sin(9*t+u*7);L.append((c-ww/2*k,c+ww/2*k,v-.10,Z[i]+.01-(Z[i]-Z[i+1])*t**1.7))
                for A,C in zip(L,L[1:]):b.face([(*W(C[0],C[2]),C[3]),(*W(C[1],C[2]),C[3]),(*W(A[1],A[2]),A[3]),(*W(A[0],A[2]),A[3])],'sh_fall',None,True)
                u+=ww+g
def pads(b,lv):
    """single floating lotus leaves in loose drifts (水木清華與工字廳.jpg, 水木清華池.jpg); thinner towards the west end"""
    rg=random.Random(21);D=[(-139.5,-28.,5.5,3.,46),(-131.,-33.5,6.,4.5,54),(-146.,-33.,6.,4.,34),(-143.5,-25.,3.,2.,16),(-126.,-39.,6.,4.,34),(-124.,-30.,6.,4.,40),(-155.,-30.5,7.,4.,34),(-168.,-31.5,7.,4.,60),(-180.,-34.5,8.,3.,70),(-196.,-30.,7.,4.,46),(-150.,-41.5,9.,4.,24),(-162.,-44.,8.,3.5,18),(-115.,-44.,5.,4.,26),(-190.,-41.,9.,4.,20)];k=0
    for x,y,p,q,n in D:
        for _ in range(n if lv>0 else n//3):
            a,c=rg.gauss(x,p*.55),rg.gauss(y,q*.55);k+=1
            if PS.LOTUS_OUT(a,c) and not(a<-160 and _inpond(a,c,1.2)) or not _inpond(a,c,1.0) or math.hypot(a-PS.SH_PLAT[0],c-PS.SH_PLAT[1])<5:continue
            r=rg.uniform(.10,.27)*(1 if lv>0 else 1.5);m=(9 if lv>1 else 7) if lv>0 else 5;t=rg.uniform(0,6.28);z=PS.SH_Z+.012+.0006*(k%12);P=[(a+r*math.cos(t+.12+i*(6.283-.24)/(m-1)),c+r*math.sin(t+.12+i*(6.283-.24)/(m-1))*rg.uniform(.92,1.),z) for i in range(m)]
            C=(a+r*.12*math.cos(t),c+r*.12*math.sin(t),z)
            mt=('sh_pada','sh_pada','sh_padb','sh_pada','sh_padb','sh_pada','sh_padc')[k%7]
            b.fill([C]+P,mt)
def _inpond(x,y,d):
    ins=False;e=9e9
    for (ax,ay),(bx,by) in zip(PS.SH_POND,PS.SH_POND[1:]+PS.SH_POND[:1]):
        dx,dy=bx-ax,by-ay;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/max(dx*dx+dy*dy,1e-9)));e=min(e,math.hypot(x-ax-t*dx,y-ay-t*dy))
        if (ay>y)!=(by>y) and x<ax+(y-ay)*dx/dy:ins=not ins
    return ins and e>d
# ------------------------------------------------------------------ hill
def _smoothmesh(b,X,Y,Z,m,keep):
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if max(Z[p] for p in q)>keep:
                P=[(X[p],Y[r],Z[p,r]) for p,r in q];mm=m(P)
                b.face([P[0],P[1],P[2]],mm,None,True);b.face([P[0],P[2],P[3]],mm,None,True)
def hill(lv):
    b=B('shuimu_hill');st={2:.8,1:1.45,0:3.2,-1:7.}[lv];X=[-213+st*i for i in range(int(168/st)+2)];Y=[-23.5+st*i for i in range(int(43/st)+2)]
    Z={(i,j):max(PS.HILL_Z(x,y,True),-.35) for i,x in enumerate(X) for j,y in enumerate(Y)};m='g_litter' if lv>=0 else 'sh_farhill'
    for k in Z:Z[k]+=.0 if lv<0 else (.035*math.sin(X[k[0]]*1.7)*math.sin(Y[k[1]]*1.9) if Z[k]>.4 and math.hypot(X[k[0]]-PS.SH_WEN[0],Y[k[1]]-PS.SH_WEN[1])>4 else 0)
    _smoothmesh(b,X,Y,Z,lambda P:m,-.30)
    if lv<0:return b.build()
    # trodden ways draped over it
    for L,w in PS.SH_HILLP:
        P=[];d=(1.0,1.3,2.6)[2-lv]
        for p,q in zip(L,L[1:]):
            n=max(1,round(math.dist(p,q)/d));P+=[(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for i in range(n)]
        P.append(L[-1]);R=[]
        for i,p in enumerate(P):
            a,c=P[max(0,i-1)],P[min(len(P)-1,i+1)];l=math.dist(a,c);nx,ny=-(c[1]-a[1])/l,(c[0]-a[0])/l;R.append([(p[0]+nx*w/2*s,p[1]+ny*w/2*s) for s in(-1,0,1)])
        h=lambda q,e=0:max(PS.HILL_Z(*q,True),-.02)+(.075 if lv>0 else .16)-e
        for A,C in zip(R,R[1:]):
            for i in(0,1):b.face([(*A[i],h(A[i])),(*C[i],h(C[i])),(*C[i+1],h(C[i+1])),(*A[i+1],h(A[i+1]))][::-1] if False else [(*A[i],h(A[i])),(*C[i],h(C[i])),(*C[i+1],h(C[i+1])),(*A[i+1],h(A[i+1]))],'g_soil' if w<1.6 else 'g_brick_brown')
            for i,s in((0,-1),(2,1)):                     # skirts, so that no gap shows below the ribbon
                e=[(*A[i],h(A[i])),(*A[i],h(A[i],.35)),(*C[i],h(C[i],.35)),(*C[i],h(C[i]))];b.face(e if s<0 else e[::-1],'g_soil')
    return b.build()
def zhusteps(b,lv,rg):
    """rough slab steps up the slope behind 朱自清像 (tp_zhu_far.jpg, 清華大學朱自清像.jpg)"""
    p=(-183.2,-21.6);q=(-185.2,-13.6);L=math.dist(p,q);ux,uy=(q[0]-p[0])/L,(q[1]-p[1])/L;a=math.degrees(math.atan2(uy,ux))-90;t=0.;i=1
    while i<=13 and t<L:
        while t<L and (PS.HILL_Z(p[0]+ux*t,p[1]+uy*t) or 0)<.168*i-.13:t+=.05
        ledge(b,p[0]+ux*(t+.22),p[1]+uy*(t+.22),.168*i-.42,.168*i+.03,rg.uniform(1.45,1.8),.66,a,1 if rg.random()<.6 else 0,lv,rg,.05,.4);i+=1;t+=.30
# ------------------------------------------------------------------ small built things
def landing(b,lv):
    """little marble landing on the south-west shore: slab just above the water, two risers up to the path, balustrade on the water sides, sloping rails (水木清華池.jpg)"""
    with b.at(*PS.SH_LAND,0,2):
        z=-.36;X=1.25;y0,y1=-.75,.75;b.box(-X-.14,X+.14,y0-.05,y1+.14,z-.16,z,M_,'');b.box(-X,X,y0-.3,y1,-1.15,z-.16,'granite','bt')
        with b.at(0,y0-.05-.60,0,90):
            for i in range(2):b.box(-1.,.30*(2-i)-.0,-X+.12,X-.12,-.6,z+.137*(i+1),M_,'bw')
            b.box(-1.1,.0,-X-.1,X+.1,-.6,.05,M_,'bw')
        P=[(-X,y0),(-X,y1),(0,y1),(X,y1),(X,y0)]
        for p,q in zip(P,P[1:]):panel(b,p,q,z,z,lv,.52)
        for p in P:post(b,*p,z,lv,.80)
        for s in(-1,1):panel(b,(s*X,y0),(s*X,y0-1.15),z,.05,lv,.52);post(b,s*X,y0-1.25,.05,lv,.80)
def lookout(b,lv,rg):
    """paved lookout: rock base in the water with irregular slabs on top, standing stones on its west side and yellow boulders (朱自清像.jpg, 水木清華池塘.jpg, 水木清華朱自清像.jpg)"""
    x,y=PS.SH_PLAT;zt=.12;P=[(x+u,y+v) for u,v in((-1.5,-2.1),(-.5,-2.45),(1.0,-2.3),(1.7,-1.3),(1.75,1.2),(1.5,4.6),(-1.4,4.6),(-1.7,.6))]
    b.prism(P,-1.1,zt,'sh_rock',True,False,'g_slate_path')
    for p,q in zip(P[:5]+P[7:],P[1:5]+P[7:]+P[:1]):
        L=math.dist(p,q);n=max(1,round(L/1.5));a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
        for i in range(n if L>.1 else 0):t=(i+.5)/n;ledge(b,p[0]+(q[0]-p[0])*t+.25*math.sin(math.radians(a)),p[1]+(q[1]-p[1])*t-.25*math.cos(math.radians(a)),-1.05,zt+rg.uniform(-.22,.10),L/n*1.15,1.0,a,1 if rg.random()<.5 else 0,lv,rg)
    for u,v,h,w,a in((-2.9,3.1,2.9,1.35,10),(-1.95,3.5,2.0,1.0,70),(-4.1,2.5,1.7,1.05,-20),(-3.3,1.9,1.15,.9,40),(-5.2,3.0,1.3,1.1,0)):standing(b,x+u,y+v,-.9,h+.9,w,a,0,lv,rg)
    for u,v,h,l in((2.7,2.6,.55,1.4),(3.9,3.0,.35,1.3),(3.3,1.7,.15,1.2),(4.9,2.3,.1,1.1),(2.7,.8,-.05,1.1),(5.8,1.6,-.15,1.)):ledge(b,x+u,y+v,-1.05,h,l,l*.8,rg.uniform(0,180),1,lv,rg,.2)
def chains(b,lv):
    """black posts with ball heads and slack chains along the near side of the pool (聞亭與清華校河.jpg)"""
    P=[(-80.6,-27.7),(-79.3,-26.6),(-78.,-25.4),(-76.4,-24.3),(-74.8,-23.3),(-73.1,-22.8),(-71.2,-22.6)]
    for x,y in P:
        if lv<1:b.box(x-.045,x+.045,y-.045,y+.045,0,.86,'sh_post','b')
        else:b.lathe([(.075,0),(.075,.07),(.05,.09),(.05,.70),(.062,.71),(.062,.74),(.035,.755),(.052,.79),(.058,.83),(.04,.87),(0,.885)],'sh_post',12 if lv>1 else 7,x,y)
    if lv<1:return
    for p,q in zip(P,P[1:]):
        n=10 if lv>1 else 5;c=[(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,.64-.22*(1-(2*i/n-1)**2)) for i in range(n+1)]
        for u,w in zip(c,c[1:]):b.tube(u,w,.014,'sh_post',4)
def wenbase(b,lv,rg):
    """stones holding the top of the hill round 闻亭 and three flat steps where the trodden way arrives"""
    x,y,z=PS.SH_WEN
    for i in range(9 if lv>0 else 5):
        a=2*math.pi*i/(9 if lv>0 else 5)+.4;r=rg.uniform(3.7,4.4)
        if math.cos(a-math.radians(-45))>.86:continue
        px,py=x+r*math.cos(a),y+r*math.sin(a);g0=min((PS.HILL_Z(px,py) or z-.6),*[PS.LAND_Z(px+.9*math.cos(q),py+.9*math.sin(q)) for q in(0,1.05,2.1,3.14,4.2,5.2)])
        if g0<z-2.2:continue
        ledge(b,px,py,g0-.4,z-rg.uniform(.22,.5),rg.uniform(1.,1.7),.8,math.degrees(a)+90,0,lv,rg)
def slopes(b,lv,rg):
    """loose ledges in the earth slopes: behind the statue, above the pool, along the pond path"""
    S=[(-178.2,-20.3,1.9,.55),(-175.6,-19.6,1.5,.5),(-177.0,-18.2,2.0,.5),(-174.,-17.8,1.5,.45),(-179.2,-16.6,1.7,.5),(-176.2,-15.7,1.5,.5),(-172.8,-20.6,1.3,.4),(-188.2,-20.4,1.5,.4),(-190.6,-20.,1.2,.35)]
    S+=[(-74.2,-16.9,1.7,.55),(-71.6,-15.9,1.8,.55),(-68.8,-15.1,1.6,.5),(-66.,-15.2,1.4,.5),(-72.8,-14.6,1.5,.5),(-69.8,-13.9,1.3,.45),(-64.,-17.2,1.2,.4)]
    S+=[(-146.4,-17.9,1.4,.4),(-141.4,-11.6,1.3,.4),(-130.,-11.7,1.4,.4),(-119.,-14.3,1.3,.35),(-109.6,-10.7,1.2,.35),(-154.,-20.6,1.5,.4),(-161.,-21.6,1.4,.4),(-196.,-19.8,1.4,.4),(-203.,-17.9,1.5,.4),(-92.,-15.4,1.3,.4),(-87.,-19.2,1.4,.4)]
    for i,(x,y,l,h) in enumerate(S):
        if lv<1 and i%2:continue
        g=max(0,PS.HILL_Z(x,y) or 0);g0=min(PS.LAND_Z(x+l*.72*math.cos(q),y+l*.62*math.sin(q)) for q in(0,.8,1.6,2.4,3.1,3.9,4.7,5.5))
        if g-g0>1.15:continue                              # would hang over the steep bank
        ledge(b,x,y,min(g-.9,g0-.35),g+h*(.62 if g<.7 else .34),l*1.25,l*1.05,rg.uniform(-20,20),1 if rg.random()<.3 else 0,lv,rg)
    for x,y,l,h in((-87.3,-32.2,1.6,.62),(-86.9,-31.2,1.2,.85),(-87.2,-38.,1.7,.6),(-86.6,-39.1,1.3,.42),(-81.2,-31.4,1.2,.7),(-80.7,-38.6,1.2,.6)):ledge(b,x,y,-.4,h,l,l*.7,rg.uniform(60,120),1,lv,rg)       # stones beside 自清亭 (tp_ziqingting.jpg)
    x,y=PS.sh_w(-11.7,5.75);R=[(-.05,.88,1.02,1.25,1.05,1),(-1.5,.85,.62,1.5,1.0,0),(-2.9,.75,.66,1.15,1.1,0),(-1.0,1.35,.30,1.9,1.05,1),(-2.6,1.55,.18,1.6,1.1,0),(-.9,2.3,-.12,1.4,1.0,0),(-2.5,2.7,-.10,1.5,1.05,0),(-4.3,1.1,.36,1.5,1.2,0)]       # the heap at the west stair (水木清华堂.JPG), one by one
    for s in(1,-1):
        for u,v,h,l,w,t in(R if s>0 else R[1:]):p=PS.sh_w(s*(-10.75+u),4.85+v);ledge(b,*p,-1.05,h*(1 if s>0 else .7),l,w,rg.uniform(-25,25),t,lv,rg)
def extra():
    lv=LV;O=tings(lv);rg=random.Random(8);O.append(hill(lv))
    if lv<0:
        b=B('shuimu_shore')
        for ring in(PS.SH_POND[::2],PS.SH_CREEK):
            n=len(ring)
            for i in range(n):
                p,q=ring[i],ring[(i+1)%n]
                if mode_pond(*[(p[k]+q[k])/2 for k in(0,1)]) is None:continue
                L=math.dist(p,q);nx,ny=(q[1]-p[1])/L,-(q[0]-p[0])/L;e=1.3;P=[(p[0]-nx*.2,p[1]-ny*.2),(q[0]-nx*.2,q[1]-ny*.2),(q[0]+nx*e,q[1]+ny*e),(p[0]+nx*e,p[1]+ny*e)]
                b.face([(*P[1],-.7),(*P[0],-.7),(*P[0],.02),(*P[1],.02)],'sh_far');b.face([(*P[1],.02),(*P[0],.02),(*P[3],.12),(*P[2],.12)],'sh_far')
        landing(b,lv);O.append(b.build());return O
    b=B('shuimu_shore');banks(b,lv);shore(b,PS.SH_POND,lv,rg,mode_pond);filler(b,lv,rg);O.append(b.build())
    b=B('shuimu_rocks');shore(b,PS.SH_CREEK,lv,rg,mode_creek);fall(b,-78.9,-22.2,40.,4.3,1.9,lv,rg,2);fall(b,-214.6,-27.6,78.,3.4,1.0,lv,rg,1);slopes(b,lv,rg);wenbase(b,lv,rg);zhusteps(b,lv,rg);lookout(b,lv,rg);O.append(b.build())
    b=B('shuimu_built');landing(b,lv);chains(b,lv);pads(b,lv);O.append(b.build())
    return O
def tings(lv):
    """自清亭, open to the pond, and 闻亭 on its hill: b_shuimu_ting.py"""
    import b_shuimu_ting as BT;O=[]
    for n,f,(x,y,z),a in(('shuimu_ziqing',BT.ziqing,(*PS.SH_ZIQ,0.),-90),('shuimu_wen',BT.wen,(PS.SH_WEN[0],PS.SH_WEN[1],PS.SH_WEN[2]-.06),38)):
        b=B(n)
        with b.at(x,y,z,a):f(b,lv)
        O.append(b.build())
    return O
def build():
    """alone, for previews: terrace in its place and everything round the pond"""
    b=B('shuimu_terrace');b.push(Matrix.Translation((*PS.SH_GC,0))@Matrix.Rotation(math.radians(PS.SH_GA),4,'Z'));terrace(b,PS.SH_AX,PS.SH_YC,LV);b.pop();O=[b.build()]+extra()
    if os.environ.get('Z_STAT'):print('STAT shuimu LV',LV,{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in O},flush=True)
    return O
