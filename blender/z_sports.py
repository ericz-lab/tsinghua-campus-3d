"""Zone "sports": 综合体育馆, 陈明游泳馆, 北体育馆 (hall, rink tent, terrace), the two stands of 东大操场 (东区体育馆 west, 射击馆 east) and two sheds.
Every big building has its own local frame laid on the satellite picture (OSM outlines are 4-8 m off there): loc(s,x,y,deg) = world point and turn.
Sizes: photos in ref/bld_center solved for the camera (stairs, eaves and arch of the gymnasium; bays, eave and sign wall of the natatorium; stands), satellite for the plans."""
from zkit import *
from contextlib import contextmanager
def H(h,r=.7,m=0,k=1.0):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple(min(1,k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)) for v in c),r,m
PLAIN.update(sp_gs=H('93897D',.88),sp_gsr=H('857A6D',.9),sp_gsd=H('3F3831',.95),sp_fblk=H('23282B',.5,.4),sp_fgrn=H('1E5138',.5,.3),sp_metal=H('B3AB9E',.42,.25),sp_metal2=H('C6C0B4',.42,.25),sp_arch=H('BFC4C5',.5),sp_conc=H('BDBDB8',.75),sp_conc2=H('A09F9A',.8),sp_tile=H('BDB1A2',.45),sp_joint=H('9A8C7B',.7),sp_deck=H('CFCAC0',.8),sp_dark=H('7B7873',.8),
  sp_step=H('A0958A',.85),sp_step2=H('6F665E',.9),sp_panel=H('C2B9AB',.75),sp_ringroof=H('6E6A62',.9),sp_skylight=H('7FA3A6',.12,.1),sp_teal=H('3C5C63',.06,.1),sp_teal2=H('48696F',.06,.1),sp_dkglass=H('2B383E',.07),sp_bronze=H('4A4038',.4,.4),
  sp_c1=H('ABA390',.9),sp_c2=H('9E9685',.9),sp_c3=H('B3AB9B',.9),sp_mosaic=H('9A7A52',.75),sp_c4=H('8D8577',.9),sp_r1=H('7F7868',.95),sp_r2=H('8E8675',.95),sp_wall=H('C9C3B5',.85),sp_grey=H('B1AEA5',.85),sp_or1=H('E8433A',.6),sp_or2=H('F0603A',.6),sp_or3=H('F58A3C',.6),sp_green=H('2E6B4A',.5),sp_seat=H('C9553F',.5),sp_seat2=H('D8D2C4',.5),
  sp_purple=H('5C4A78',.5),sp_brass=((.55,.38,.12),.22,1.0),sp_stone=H('A09180',.7),sp_stone2=H('766A5C',.8),sp_nroof=H('C2B8A5',.4,.25),sp_nseam=H('A79E8D',.5,.2),sp_louv=H('E4E6E0',.5),sp_post=H('BCC4CC',.3,.35),sp_tile2=H('CDB9A2',.5),sp_blue=H('4E92BE',.5),
  sp_np=H('B9BBBA',.7),sp_np2=H('A6A8A8',.7),sp_soff=H('8D8984',.45,.2),sp_nwhite=H('D9D7CF',.65),sp_w1=H('C6AC8C',.6),sp_w2=H('A98A6C',.6),sp_w3=H('8A6A52',.6),sp_ter=H('C3BCB0',.8),sp_ter2=H('D0C9BA',.9),sp_deckw=H('74442F',.6),sp_memb=((.95,.95,.92),.6,0),
  sp_cl1=H('A9ABAF',.7),sp_cl2=H('85878D',.7),sp_cl3=H('BCBEC2',.7),sp_h1=H('B52A55',.4),sp_h2=H('2F8F4A',.4),sp_h3=H('78B8D0',.4),sp_h4=H('2C5FA8',.4),sp_h5=H('E8772E',.4),sp_h6=H('6D3F8C',.4),sp_h7=H('EBCB3A',.4),sp_rink=H('A9C6CF',.5),sp_rinkred=H('B0303A',.5),sp_alu=H('D3D8DA',.32,.35),sp_soil=H('5A5140',.95),sp_hedge=H('4C5C33',.95))
W_=lambda:LV
import glob as _gl
KAIT=(_gl.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Kaiti.ttc')+['/System/Library/Fonts/Supplemental/Songti.ttc'])[0]
@contextmanager
def loc(s,x,y,deg):
    """work in a frame at world (x,y) turned by deg, inside building s"""
    M=Matrix.Rotation(-math.radians(s.A),4,'Z')@Matrix.Translation((x-s.cx,y-s.cy,0))@Matrix.Rotation(math.radians(deg),4,'Z')
    s.b.push(M);yield s.b;s.b.pop()
def Q(b,pts,m,n,smooth=False):
    """face turned towards direction n"""
    P=[V(p) for p in pts];c=V((0,0,0))
    for i in range(len(P)):
        a,d=P[i],P[(i+1)%len(P)];c+=(a-P[0]).cross(d-P[0])
    b.face(P if c.dot(V(n))>=0 else P[::-1],m,None,smooth)
def twin(b,pts,m,n,m2=None,d=.025):
    """thin sheet with two sides (the page draws front faces only): the back lies d behind, further apart than build() merges"""
    P=[V(p) for p in pts];c=V((0,0,0))
    for i in range(len(P)):c+=P[i].cross(P[(i+1)%len(P)])
    c.normalize();c=c if c.dot(V(n))>=0 else -c;Q(b,P,m,n);Q(b,[p-c*d for p in P],m2 or m,-c)
def bar(b,p,q,r,m):
    """square tube; far levels skip it"""
    p,q=V(p),V(q);d=q-p
    if d.length<1e-4:return
    t=d.cross(V((0,0,1)));t=(t if t.length>1e-4 else d.cross(V((1,0,0)))).normalized()*r;u=d.cross(t).normalized()*r;k=[t+u,t-u,-t-u,-t+u]
    for i in range(4):
        a,c=k[i],k[(i+1)%4];Q(b,[p+a,p+c,q+c,q+a],m,a+c)
def rail(b,pts,z=1.0,m='white',n=3,step=2.0,r=.03):
    """posts and n rails along a 3D polyline"""
    if LV<0:return
    if LV<1:n=1
    for p,q in zip(pts,pts[1:]):
        p,q=V(p),V(q)
        for i in range(n):h=V((0,0,z*(i+1)/n));bar(b,p+h,q+h,r,m)
        if LV>0:
            k=max(1,round((q-p).length/step))
            for i in range(k+1):a=p+(q-p)*i/k;bar(b,a,a+V((0,0,z)),r*.9,m)
def steps(b,x0,x1,yb,yt,z0,z1,m,m2=None,n=None):
    """flight climbing towards +y from yb to yt"""
    if LV<0:Q(b,[(x0,yb,z0),(x1,yb,z0),(x1,yt,z1),(x0,yt,z1)],m,(0,-1,1))
    n=n or round((z1-z0)/.152)
    for i in range(n if LV>=0 else 0):
        y,ya=yb+(yt-yb)*i/n,yb+(yt-yb)*(i+1)/n;z,za=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n
        b.face([(x0,y,z),(x1,y,z),(x1,y,za),(x0,y,za)],m2 or m);b.face([(x0,y,za),(x1,y,za),(x1,ya,za),(x0,ya,za)],m)
        for x,e in((x0,-1),(x1,1)):Q(b,[(x,y,z),(x,y,za),(x,ya,za)],m,(e,0,0))
    for x,e in((x0,-1),(x1,1)):Q(b,[(x,yb,z0),(x,yt,z0),(x,yt,z1)],m,(e,0,0))
def gsteps(b,x0,x1,yb,yt,z0,z1):
    """weathered granite flight: every riser dark under a lighter nosing, so that the steps read from the square (清華大學綜合體育館.jpg)"""
    if LV<0:return steps(b,x0,x1,yb,yt,z0,z1,'sp_gsr')
    n=round((z1-z0)/.152)
    for i in range(n):
        y,ya=yb+(yt-yb)*i/n,yb+(yt-yb)*(i+1)/n;z,za=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n;k=za-.055
        b.face([(x0,y+.03,z),(x1,y+.03,z),(x1,y+.03,k),(x0,y+.03,k)],'sp_gsd');b.face([(x0,y,k),(x1,y,k),(x1,y,za),(x0,y,za)],'sp_gsr');b.face([(x0,y+.03,k),(x1,y+.03,k),(x1,y,k),(x0,y,k)],'sp_gsd');b.face([(x0,y,za),(x1,y,za),(x1,ya+.03,za),(x0,ya+.03,za)],'sp_gs')
    for x,e in((x0,-1),(x1,1)):Q(b,[(x,yb,z0),(x,yt,z0),(x,yt,z1)],'sp_gsr',(e,0,0))
def panels(b,x0,x1,z0,z1,m,nx,nz,y=0,j='sp_joint',t=.02):
    """flat wall facing -y with joint lines"""
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
    if LV<1:return
    for i in range(1,nx):x=x0+(x1-x0)*i/nx;b.face([(x-t,y-.008,z0),(x+t,y-.008,z0),(x+t,y-.008,z1),(x-t,y-.008,z1)],j)
    for i in range(1,nz):z=z0+(z1-z0)*i/nz;b.face([(x0,y-.009,z-t),(x1,y-.009,z-t),(x1,y-.009,z+t),(x0,y-.009,z+t)],j)
# ================================================================== 综合体育馆
def gym(s):
    lv=LV;P=5.0;Ra=72.;TOP=29.4
    zt=lambda x:TOP-(Ra-math.sqrt(Ra*Ra-x*x))                       # arch crown line
    dv=lambda x:(2.0+1.3*(x/57)**2)/math.sqrt(1-(x/Ra)**2)            # vertical depth of the box arch
    with loc(s,677.6,80.3,2.5) as b:
        # ---- podium
        Y0,Y1=-44.3,45.6;deck=[(-49.4,Y0),(49.4,Y0),(49.4,43),(20,43),(18.6,Y1),(-18.6,Y1),(-20,43),(-49.4,43)]
        b.fill([(x,y,P) for x,y in deck],'sp_deck')
        for x,e in((-49.4,-1),(49.4,1)):
            with b.at(x,Y0 if e>0 else 43,0,90*e):
                panels(b,0,43-Y0,0,P,'sp_conc',58,4,0,'sp_conc2');b.box(0,43-Y0,0,.35,P,P+.45,'sp_conc','b')
                rail(b,[(0,.17,P+.45),(43-Y0,.17,P+.45)],.6,'white',2,3)
        if lv>=0:
            for i in range(-15,16):
                x=i*3.2;b.box(x-.12,x+.12,Y0+.4,(43 if abs(x)>19.5 else Y1-.4)-.1,P,P+.014,'sp_dark','bnsew' if lv<1 else 'b')
        # ---- ellipse ring: 84 bays between fins, a column under every third
        A,Bq,N=43.5,34.8,84;NN=N if lv>=0 else 42
        th=[0.];n=2000;L=[0.]
        for i in range(1,n+1):
            a,c=2*math.pi*(i-1)/n,2*math.pi*i/n;L.append(L[-1]+math.hypot(A*(math.cos(c)-math.cos(a)),Bq*(math.sin(c)-math.sin(a))))
        def T(k):   # bay coordinate -> angle; k=0 is the middle of the south side
            t=((k/N+.75)%1)*L[-1];lo,hi=0,len(L)-1
            while hi-lo>1:
                m=(lo+hi)//2
                if L[m]<=t:lo=m
                else:hi=m
            return 2*math.pi*(lo+(t-L[lo])/(L[hi]-L[lo]))/(len(L)-1)
        cs={}
        def E(o,k,z):
            k%=N
            if k not in cs:t=T(k);cs[k]=(math.cos(t),math.sin(t))
            c,q=cs[k];return ((A-o)*c,(Bq-o)*q,z)
        K=[N*i/NN+.5 for i in range(NN)];dk=N/NN
        def band(o0,z0,o1,z1,m,ks=None,smooth=True):
            for k in ks or K:b.face([E(o0,k,z0),E(o0,k+dk,z0),E(o1,k+dk,z1),E(o1,k,z1)],m,None,smooth and abs(z1-z0)>.6)
        wo=3.3;G=8.45
        near=lambda k,c:abs((k-c+N/2)%N-N/2)
        gl=[k for k in K if min(near(k+dk/2,0),near(k+dk/2,42))<7.4];rest=[k for k in K if k not in gl]
        band(wo,P,wo,11.7,'sp_tile',rest);band(wo,G,wo,11.7,'sp_tile',gl);band(wo+.12,P,wo+.12,G,'sp_dkglass',gl);band(wo+.12,G,wo,G,'sp_conc',gl)
        if lv>0:
            for z in(5.55,6.45,7.35,8.25,9.15,10.05,10.95):band(wo-.012,z-.018,wo-.012,z+.018,'sp_joint',rest if z<G else None,False)
            for k in K:
                for q in(.0,.25,.5,.75):
                    z0=P if k in rest else G;b.face([E(wo-.014,k+q-.006,z0),E(wo-.014,k+q+.006,z0),E(wo-.014,k+q+.006,11.7),E(wo-.014,k+q-.006,11.7)],'sp_joint')
                    if k in gl:b.face([E(wo+.06,k+q-.014,P),E(wo+.06,k+q+.014,P),E(wo+.06,k+q+.014,G),E(wo+.06,k+q-.014,G)],'alu_dark')
            band(wo-.03,P,wo-.03,P+.3,'sp_dark',rest,False)
        band(0,11.7,0,12.5,'sp_conc');band(wo,11.7,0,11.7,'sp_conc2');band(0,12.5,2.1,12.5,'sp_conc2')
        band(2.1,12.5,2.1,14.9,'glass');band(2.1,14.9,0,14.9,'sp_conc2');band(0,14.9,0,15.55,'sp_conc');band(0,15.55,.5,15.6,'sp_conc')
        for i,k in enumerate(K):b.face([E(.5,k,15.6),E(.5,k+dk,15.6),(0,0,15.6)],'sp_ringroof')
        def radial(k,prof,w,m):
            """prof (o,z) polygon in the radial plane, thickness w"""
            c=V(E(0,k,0));d=V((c.x/A**2,c.y/Bq**2,0)).normalized();t=V((-d.y,d.x,0))*w/2;P3=[c-d*o+V((0,0,z)) for o,z in prof]
            PQ=list(zip(P3,P3[1:]+P3[:1]));w_=1 if sum((q-p).cross(t).dot(p-P3[0]) for p,q in PQ)>0 else -1;Q(b,[p+t for p in P3],m,t);Q(b,[p-t for p in P3],m,-t)
            for p,q in PQ:Q(b,[p-t,q-t,q+t,p+t],m,(q-p).cross(t)*w_)
        if lv>=0:
            for i in range(N):
                k=i+.5;radial(k,[(1.9,12.45),(-.05,11.95),(-.62,12.2),(-.95,15.2),(-.95,15.7),(1.9,15.5)] if lv>0 else [(1.9,12.3),(-.6,12),(-.95,15.7),(1.9,15.6)],.3,'sp_conc')
                if i%3==1:radial(k,[(wo+.1,P),(wo-.55,P),(wo-.75,9.6),(.35,11.7),(wo+.1,11.7)],.85,'sp_conc')
                if lv>0:
                    for h in(12.78,13.03,13.28):bar(b,E(.3,k+.05,h),E(.3,k+.95,h),.035,'sp_conc')
                    for q in(.33,.66):
                        bar(b,E(2.05,k+q,12.5),E(2.05,k+q,14.9),.035,'sp_conc2')
                    bar(b,E(2.05,k,14.2),E(2.05,k+1,14.2),.03,'sp_conc2')
        else:
            for i in range(0,N,2):k=i+.5;c=E(0,k,0);d=E(-.9,k,0);t=(-(d[1]-c[1])*.35,(d[0]-c[0])*.35);b.face([(d[0]-t[0],d[1]-t[1],12.2),(d[0]+t[0],d[1]+t[1],12.2),(d[0]+t[0],d[1]+t[1],15.6),(d[0]-t[0],d[1]-t[1],15.6)],'sp_conc')
        # ---- the two shells
        ya=9.1;X0=34.;zb=15.75;zs=lambda x:zb+9.35*(math.sqrt(66.5**2-x*x)-math.sqrt(66.5**2-X0**2))/(66.5-math.sqrt(66.5**2-X0**2))
        nu,nv={2:(204,12),1:(204,8),0:(60,8),-1:(20,4)}[lv]
        for sg in(-1,1):
            def S(u,v,h=0):
                xa=X0*u;x=xa*(1+.05*v*(1-u*u));ye=max(ya,31.9*math.sqrt(max(0,1-(x/35.4)**2)));z=zs(xa)
                return (x+u*h*.3,sg*(ya+(ye-ya)*v),zb+(z-zb)*math.cos(v*math.pi/2)**.92+h)
            for i in range(nu):
                a,c=-1+2*i/nu,-1+2*(i+1)/nu;h0,h1=((.11 if i%2 else 0),(0 if i%2 else .11)) if lv>0 else (0,0)
                for j in range(nv):
                    p,q=j/nv,(j+1)/nv;L4=[S(a,p,h0),S(c,p,h1),S(c,q,h1),S(a,q,h0)]
                    b.face(L4[::-1] if sg<0 else [L4[1],L4[0],L4[3],L4[2]][::-1],'sp_metal',None,lv<1)
            if lv>=0:
                for i in range(-4,5):
                    u=i*7.3/X0;w=.28/X0;m=nv*2 if lv>0 else nv
                    for j in range(m):p,q=j/m,(j+1)/m;Q(b,[S(u-w,p,.15),S(u+w,p,.15),S(u+w,q,.15),S(u-w,q,.15)],'sp_metal2',(0,sg,2))
        # ---- arches, clerestory with truss, cross beams, skylight
            na=56 if lv>=0 else 20;ex=57.6;hw=.85;X=[-ex+2*ex*i/na for i in range(na+1)];yc=sg*ya
            for x,x1 in zip(X,X[1:]):
                a=[(x,yc-hw,zt(x)),(x1,yc-hw,zt(x1)),(x1,yc+hw,zt(x1)),(x,yc+hw,zt(x))];d=[(p[0],p[1],p[2]-dv(p[0])) for p in a]
                b.face(a,'sp_arch');b.face([d[0],d[1],a[1],a[0]],'sp_arch');b.face([d[2],d[3],a[3],a[2]],'sp_arch');b.face(d[::-1],'sp_arch')
            for e in(-1,1):b.box(e*57.6-1.7,e*57.6+1.7,yc-1.6,yc+1.6,0,2.6,'sp_conc','b')
            nt=28;xs=[-X0+2*X0*i/nt for i in range(nt+1)]
            for i,(x,x1) in enumerate(zip(xs,xs[1:])):
                y=yc-sg*.25;Q(b,[(x,y,zs(x)-.3),(x1,y,zs(x1)-.3),(x1,y,zt(x1)-dv(x1)+.05),(x,y,zt(x)-dv(x)+.05)],'glass_b' if i%5 else 'sp_deckw',(0,sg,0))
                Q(b,[(x,yc-sg*.3,zs(x)-.3),(x1,yc-sg*.3,zs(x1)-.3),(x1,yc-sg*.3,zt(x1)-dv(x1)+.05),(x,yc-sg*.3,zt(x)-dv(x)+.05)],'glass_b',(0,-sg,0))
                if lv>=0:
                    y=yc+sg*.35;lo=lambda q:(q,y,zs(q)+.22);hi=lambda q:(q,y,zt(q)-dv(q)-.05);xm=(x+x1)/2;r=.13 if lv>0 else .16
                    bar(b,lo(x),hi(xm),r,'sp_alu');bar(b,hi(xm),lo(x1),r,'sp_alu');bar(b,lo(x),lo(x1),.15,'sp_alu')
            for e in(-1,1):
                x,x1=e*X0,e*38.4
                for o,q in((-.25,1),(-.3,-1)):y=yc+sg*o;Q(b,[(x,y,15.5),(x1,y,15.5),(x1,y,zt(x1)-dv(x1)+.05),(x,y,zt(x)-dv(x)+.05)],'glass_b',(0,sg*q,0))
        cx=[-39.4+78.8*i/11 for i in range(12)]
        for x in cx:
            z=zt(x)-.15;b.box(x-.3,x+.3,-8.3,8.3,z-1.0,z,'sp_arch')
        if lv>=0:
            for i in(1,5,9):
                x,x1=cx[i],cx[i+1];z,z1=zt(x)-.6,zt(x1)-.6
                bar(b,(x,-8,z),(x1,8,z1),.1,'sp_arch');bar(b,(x,8,z),(x1,-8,z1),.1,'sp_arch')
                if lv>0:
                    for q in(-4,4):bar(b,((x+x1)/2,q,(z+z1)/2),(x,q*.0,z),.06,'sp_arch');bar(b,((x+x1)/2,q,(z+z1)/2),(x1,0,z1),.06,'sp_arch')
        ns=40 if lv>=0 else 12;xs=[-38+76*i/ns for i in range(ns+1)];zk=lambda x,y:max(15.65,zt(x)-3.3+(.55 if abs(y)<4.1 else .0)-.02*abs(y))
        for x,x1 in zip(xs,xs[1:]):
            for y,y1,m in((-8.6,-4.1,'sp_ringroof'),(-4.1,4.1,'sp_skylight'),(4.1,8.6,'sp_ringroof')):
                f=lambda q,w:(q,w,max(15.65,zt(q)-3.4+(.5 if m=='sp_skylight' else 0)));b.face([f(x,y),f(x1,y),f(x1,y1),f(x,y1)],m)
            for y in(-4.1,4.1):g=lambda q,h:(q,y,max(15.65,zt(q)-3.4+h));Q(b,[g(x,0),g(x1,0),g(x1,.5),g(x,.5)],'sp_conc',(0,y,0))
            if lv>0:bar(b,(x,-4.1,max(15.7,zt(x)-2.87)),(x,4.1,max(15.7,zt(x)-2.87)),.05,'sp_alu')
        for e in(-1,1):twin(b,[(e*38,-8.6,15.6),(e*38,8.6,15.6),(e*38,8.6,zt(38)-1.2),(e*38,-8.6,zt(38)-1.2)],'glass_b',(e,0,0))
        # ---- entrance canopies and doors, south and north
        for r in(0,180):
            with b.at(0,0,0,r):
                yf=-(Bq-wo);Q(b,[(-13.6,yf-3.7,9.25),(13.6,yf-3.7,9.25),(13.6,yf+2.6,9.32),(-13.6,yf+2.6,9.32)],'glass_green',(0,0,1));Q(b,[(-13.6,yf-3.7,9.22),(13.6,yf-3.7,9.22),(13.6,yf+2.6,9.29),(-13.6,yf+2.6,9.29)],'glass_green',(0,0,-1))
                if lv<0:continue
                b.box(-13.8,13.8,yf-3.85,yf-3.65,9.2,9.38,'white');b.box(-13.8,13.8,yf-2.2,yf-2.1,9.1,9.2,'white')
                for i in range(15):
                    x=-13.6+27.2*i/14;y1=-(Bq-wo)*math.sqrt(1-(x/(A-wo))**2);b.xz([(0,9.2),(0,8.6 if i%2==0 else 8.95),(0,9.2)],0,0,'white') if 0 else None
                    for d in(-.05,.05):Q(b,[(x+d,yf-3.7,9.2),(x+d,yf-3.7,9.05),(x+d,y1,8.65 if i%2 else 8.95),(x+d,y1,9.2)],'white',(d,0,0))
                    b.face([(x+.05,yf-3.7,9.05),(x-.05,yf-3.7,9.05),(x-.05,y1,8.65 if i%2 else 8.95),(x+.05,y1,8.65 if i%2 else 8.95)],'white')
                b.box(-2.9,2.9,yf-1.5,yf+.3,P,P+3.0,'white','b');b.box(-2.55,2.55,yf-1.52,yf-1.5,P,P+2.35,'sp_dkglass','bn')
                for i in range(8):x=-2.55+5.1*i/7;b.box(x-.09,x+.09,yf-1.62,yf-1.5,P,P+2.35,'white','bn')
                if lv>0:text(b,'综合体育馆',0,yf-1.51,P+2.5,.36,'ink','/System/Library/Fonts/STHeiti Medium.ttc',.02)
        # ---- south front: tunnel, stairs, granite terraces, planters, ramps
        F=-57.;hh=4.05
        b.face([(-hh,F-.0,.012),(hh,F,.012),(hh,-38,.012),(-hh,-38,.012)],'sp_step')
        for e in(-1,1):
            Q(b,[(e*hh,F,0),(e*hh,-48.4,0),(e*hh,-48.4,4.234),(e*hh,F,.95)],'sp_panel',(-e,0,0));Q(b,[(e*hh,-48.4,0),(e*hh,-38,0),(e*hh,-38,2.75),(e*hh,-48.4,2.75)],'sp_panel',(-e,0,0));Q(b,[(e*hh,-48.4,2.75),(e*hh,-44.3,2.75),(e*hh,-44.3,5.8),(e*hh,-48.4,4.234)],'sp_panel',(-e,0,0))
            Q(b,[(e*(hh+.7),F,0),(e*(hh+.7),-44.3,0),(e*(hh+.7),-44.3,5.8),(e*(hh+.7),F,.95)],'sp_panel',(e,0,0))
            Q(b,[(e*hh,F,.95),(e*(hh+.7),F,.95),(e*(hh+.7),-44.3,5.8),(e*hh,-44.3,5.8)],'sp_panel',(0,-1,2));Q(b,[(e*hh,F,0),(e*(hh+.7),F,0),(e*(hh+.7),F,.95),(e*hh,F,.95)],'sp_panel',(0,-1,0))
            rail(b,[(e*(hh+.35),F+.3,1.05),(e*(hh+.35),-44.4,5.75)],.75,'white',1,2.6)
        b.face([(-hh,-48.4,2.75),(hh,-48.4,2.75),(hh,-48.4,4.05),(-hh,-48.4,4.05)],'sp_panel');Q(b,[(-hh,-48.4,2.75),(hh,-48.4,2.75),(hh,-38,2.75),(-hh,-38,2.75)],'sp_conc2',(0,0,-1))
        Q(b,[(-hh,-48.4,4.05),(hh,-48.4,4.05),(hh,-44.35,5.8),(-hh,-44.35,5.8)],'sp_panel',(0,-1,2));b.box(-hh-.7,hh+.7,-44.35,-43.9,P,5.8,'sp_panel','b')
        if lv>0:
            for i in range(1,9):x=-hh+2*hh*i/9;Q(b,[(x-.015,-48.42,4.06),(x+.015,-48.42,4.06),(x+.015,-44.37,5.81),(x-.015,-44.37,5.81)],'sp_joint',(0,-1,2));b.face([(x-.015,-48.41,2.75),(x+.015,-48.41,2.75),(x+.015,-48.41,4.05),(x-.015,-48.41,4.05)],'sp_joint')
            b.face([(-hh,-48.41,3.39),(hh,-48.41,3.39),(hh,-48.41,3.42),(-hh,-48.41,3.42)],'sp_joint')
            with b.at(0,-48.4,4.05):
                b.push(Matrix.Rotation(-math.atan2(4.05,1.75),4,'X'));text(b,'清华大学综合体育中心',0,0,2.75,.55,'ink','/System/Library/Fonts/Supplemental/Songti.ttc',.05,1.25);text(b,'THE GYMNASIUM OF TSINGHUA UNIVERSITY',0,0,2.25,.26,'ink','/System/Library/Fonts/Supplemental/Arial.ttf',.03,1.1);b.pop()
            text(b,'曹光彪馆',0,-48.4,3.45,.5,'ink',KAIT,.05,1.0)
        rail(b,[(-hh,-48.2,4.15),(hh,-48.2,4.15)],.55,'white',2,2);rail(b,[(-hh-.6,-44.1,5.8),(hh+.6,-44.1,5.8)],.55,'white',2,2)
        b.box(-hh,hh,-38.2,-38,0,2.75,'sp_tile','nbt')
        for i in range(4):x=-1.95+i*1.2;b.box(x,x+1.12,-38.3,-38.2,0,2.6,'sp_bronze','nb');b.box(x+.1,x+1.02,-38.31,-38.3,.1,2.5,'sp_dkglass','nb')
        for e in(-1,1):
            f=lambda a,c:(a,c) if e>0 else (-c,-a)
            gsteps(b,*f(hh+.7,11.2),F,Y0,0,P)
            for x in(6.2,10.6):
                rail(b,[(e*x,F+.3,.15),(e*x,-51.2,2.3)],.95,'white',1,1.6);rail(b,[(e*x,-50.4,2.6),(e*x,Y0,P)],.95,'white',1,1.6)
            for i in range(8 if lv>=0 else 1):
                n=8 if lv>=0 else 1;z,z1=4.0*i/n,4.0*(i+1)/n;y=F+.4+i*1.2
                x0,x1=f(11.2,26.5);b.face([(x0,y,z),(x1,y,z),(x1,y,z+.16),(x0,y,z+.16)],'sp_gsd');b.face([(x0,y,z+.16),(x1,y,z+.16),(x1,y,z1),(x0,y,z1)],'sp_gsr');b.face([(x0,y,z1),(x1,y,z1),(x1,y+1.2 if i<n-1 else -47.2,z1),(x0,y+1.2 if i<n-1 else -47.2,z1)],'sp_gs');[Q(b,[(x,y,z),(x,-47.2,z),(x,-47.2,z1),(x,y,z1)],'sp_step',(q,0,0)) for x,q in((x0,-1),(x1,1))]
            x0,x1=f(11.9,25.8);b.box(x0,x1,-47.2,-44.0,3.2,6.0,'sp_panel','b');b.box(x0+.3,x1-.3,-46.9,-44.3,6.0,6.03,'sp_soil','bnsew')
            if lv>=0:b.box(x0+.5,x1-.5,-46.6,-44.6,6.0,6.45,'sp_hedge','b')
            rail(b,[(x0,-47.0,6.0),(x1,-47.0,6.0)],.5,'white',2,2.5)
            if lv>0:
                for i in range(1,12):x=x0+(x1-x0)*i/12;b.face([(x-.015,-47.21,4),(x+.015,-47.21,4),(x+.015,-47.21,6),(x-.015,-47.21,6)],'sp_joint')
                b.face([(x0,-47.21,4.95),(x1,-47.21,4.95),(x1,-47.21,5.0),(x0,-47.21,5.0)],'sp_joint')
            for x in((11.2,11.9),(25.8,26.5)):x0,x1=f(*x);b.box(x0,x1,-47.2,Y0,3.2,P,'sp_step','bn')
            gsteps(b,*f(26.5,33),F,Y0,0,P);x0,x1=f(33,33.6);b.box(x0,x1,F-.3,Y0,0,1.2,'sp_panel','bt');Q(b,[(x0,F-.3,1.2),(x1,F-.3,1.2),(x1,Y0,6),(x0,Y0,6)],'sp_panel',(0,-1,1))
            for x,w in((x0,-1),(x1,1)):Q(b,[(x,F-.3,1.2),(x,Y0,1.2),(x,Y0,6)],'sp_panel',(w,0,0))
            # switchback ramp: its parapets are the white bars of the satellite picture
            for i in range(4):
                y,y1=F+.6+i*3.05,F+.6+(i+1)*3.05;z,z1=P*i/4,P*(i+1)/4;a,c=(33.6,49.4) if i%2==0 else (49.4,33.6);ax,cx_=e*a,e*c
                Q(b,[(ax,y+.3,z+.02),(cx_,y+.3,z1),(cx_,y1,z1),(ax,y1,z+.02)],'sp_deck',(0,0,1));lo=[(ax,y,0),(cx_,y,0),(cx_,y,z1+.95),(ax,y,z+.95)];Q(b,lo,'sp_conc',(0,-1,0));Q(b,[(p[0],y+.3,max(p[2],0)) for p in lo],'sp_conc',(0,1,0))
                for v,w,h_ in((ax,ax-cx_,z+.95),(cx_,cx_-ax,z1+.95)):Q(b,[(v,y,0),(v,y+.3,0),(v,y+.3,h_),(v,y,h_)],'sp_conc',(w,0,0))
                Q(b,[(ax,y-.08,z+.97),(cx_,y-.08,z1+.97),(cx_,y+.38,z1+.97),(ax,y+.38,z+.97)],'white',(0,0,1));Q(b,[(ax,y-.08,z+.8),(cx_,y-.08,z1+.8),(cx_,y-.08,z1+.97),(ax,y-.08,z+.97)],'white',(0,-1,0))
                rail(b,[(ax,y+.1,z+.97),(cx_,y+.1,z1+.97)],.3,'white',1,3)
                if lv>0:
                    for k in range(1,11):
                        x=ax+(cx_-ax)*k/11;zz=z+(z1-z)*k/11+.8;b.face([(x-.015,y-.01,0),(x+.015,y-.01,0),(x+.015,y-.01,zz),(x-.015,y-.01,zz)],'sp_conc2')
            x0,x1=f(49.1,49.4);b.box(x0,x1,F+.6,Y0,0,6,'sp_conc','b');x0,x1=f(33.6,49.4);b.box(x0,x1,Y0-.25,Y0,0,5.95,'sp_conc','b')
        # ---- dark granite aprons at the ring, glazed pits, lamp poles on the deck
        for x in(-30.5,30.5):b.box(x-3.2,x+3.2,-27,-21.6,P,P+.03,'sp_dark','b')
        for x in(-18.6,-9.8,-1,7.9,16.6):b.box(x-1.7,x+1.7,37.4,40.8,P,P+.35,'sp_dkglass','b')
        if lv>=0:
            for e in(-1,1):
                for i in range(3):bar(b,(e*(44.5-i*.5),-25+i*5.5,P),(e*(44.5-i*.5),-25+i*5.5,P+3.6),.07,'sp_louv')
        # ---- north side towards the track: open gallery under the deck, two seating wings with stepped inner ends
        b.box(-20.4,20.4,45.0,Y1,3.9,P+.4,'sp_conc');Q(b,[(-20.4,38,3.9),(20.4,38,3.9),(20.4,45,3.9),(-20.4,45,3.9)],'sp_conc2',(0,0,-1))
        with b.at(20.4,38,0,180):
            b.face([(0,0,0),(40.8,0,0),(40.8,0,3.9),(0,0,3.9)],'sp_conc2')
            for i in range(6):b.face([(1.6+i*6.6,-.02,0),(5+i*6.6,-.02,0),(5+i*6.6,-.02,2.9),(1.6+i*6.6,-.02,2.9)],'sp_dkglass')
        for e in(-1,1):b.box(e*20.65-.25,e*20.65+.25,38,Y1,0,P,'sp_conc','b')
        for i in range(8):x=-19.6+i*5.6;b.box(x-.35,x+.35,44.4,45.1,0,3.9,'sp_conc','bt')
        b.box(-17,20,47.3,47.6,0,1.5,'sp_conc','b');rail(b,[(-20.4,45.3,P+.4),(20.4,45.3,P+.4)],.7,'white',2,2.5)
        nr=8
        for e in(-1,1):
            f=lambda a,c:(a,c) if e>0 else (-c,-a);LL=[];b.box(*f(20.4,49.0),42.6,43,P-.6,P+.002,'sp_step','sb')
            for i in range(nr):
                z=P-.42*i-.0;y=43+i*.98;xi=20.4+(i+1)*2.05;LL.append((xi,y));x0,x1=f(xi,49.0)
                b.box(x0,x1,y,y+.98,z-.85,z-.42*(1 if i>=0 else 0),'sp_step','sb' if 1 else '')
                b.box(*f(xi-.1,xi+.55),y+.02,y+1.35,z-1.1,z-.1,'sp_conc','b');b.box(*f(xi+.1,xi+2.3),y,y+.96,0,z-.84,'sp_conc','bt')
            zb_=P-.42*nr-.45;b.box(*f(37.2,49.4),50.85,51.3,zb_,zb_+1.15,'sp_conc','')
            with b.at(e*49.4,51.0,0,180) if e>0 else b.at(-37.2,51.0,0,180):panels(b,0,12.2,0,zb_+.2,'sp_conc',8,2,0,'sp_conc2')
            pp,qq=(e*20.4,45.4),(e*37.2,51.0)
            p,q=(qq,pp) if e>0 else (pp,qq)
            with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
                l=math.dist(p,q);panels(b,0,l,0,2.3,'sp_conc',12,2,0,'sp_conc2');b.box(0,l,0,.25,0,2.3,'sp_conc','sb')
                b.box(4,5.3,-.05,0,0,2.1,'sp_teal','nb')
            b.box(*f(49.0,49.4),43,51.3,0,5.4,'sp_conc','b')
            if lv>=0:
                for i in range(nr*2):z=P-.21*i;b.box(*f(42.6,43.8),43+i*.49,43+(i+1)*.49+.02,z-.6,z-.21,'sp_conc2','bs')
            rail(b,[(e*49.2,43,5.4),(e*49.2,51.2,5.4)],.6,'white',1,2);rail(b,[(e*21,43,P),(e*49,43,P)],1.0,'white',2,2.5)
        # glass stair boxes at both corners
        for e,y in((-1,39),(1,40)):
            c=[(e*42-3.6,y-3.4),(e*42+3.6,y-3.4),(e*42+3.6,y+1.6),(e*42+1.6,y+3.4),(e*42-1.6,y+3.4),(e*42-3.6,y+1.6)];b.prism(c,P,11.6,'sp_teal2',True,False,'sp_teal')
            if lv>=0:
                for p,q,l in edges(c):
                    with edge(b,p,q):
                        for i in range(max(1,round(l/1.2))+1):x=l*i/max(1,round(l/1.2));b.box(x-.05,x+.05,-.09,0,P,11.6,'sp_alu','nbt')
                        for z in(P+.1,6.6,8.3,10,11.55):b.box(0,l,-.07,0,z-.05,z+.05,'sp_alu','nwe')
        # LED screen in a white portal frame, facing the track
        yq=43.4;x0,x1=-15,11.8
        for x in(x0,x0+3,x1-3,x1):b.box(x-.35,x+.35,yq-.7,yq,P,14.3 if x in(x0+3,x1-3) else 13,'white','b')
        for z in(P+.5,9,12.6):b.box(x0,x0+3,yq-.6,yq-.1,z,z+.5,'white');b.box(x1-3,x1,yq-.6,yq-.1,z,z+.5,'white')
        b.box(x0+2.4,x1-2.4,yq-.1,yq+.75,P+.9,14.5,'ink')
        if lv>0:
            for i in range(12):x=x0+3+i*1.85;bar(b,(x,yq-.15,P+1),(x,yq-.15,14.3),.05,'steel')
# ================================================================== east stand of 东大操场 (射击馆 below)
E0=(742.6,228.4,2.43);LE=87.4
VOM=[76.7,45.7,15.3,-14.6,-45.3,-75.6]
def rnd(s):return s.rng.choice(('sp_c1','sp_c2','sp_c3','sp_c1','sp_c2','sp_c4'))
def tier(s,b,y0,y1,x0,z0,n,tr,ri,gaps=(),dx=1):
    """n seating rows along y climbing towards dx; gaps (y0,y1,rows): the first rows left open for a vomitory"""
    L=[(y0,y1)] if LV<0 or not gaps else None
    for i in range(n):
        x=x0+dx*tr*i;z=z0+ri*(i+1);seg=[(y0,y1)]
        for a,c,k in gaps:
            if i<k:seg=[t for p,q in seg for t in((p,min(q,a)),(max(p,c),q)) if t[1]-t[0]>.05]
        for p,q in seg:
            k=max(1,round((q-p)/5.07)) if LV>0 else 1
            for j in range(k):
                a,c=p+(q-p)*j/k,p+(q-p)*(j+1)/k;m=rnd(s) if LV>0 else('sp_c1' if i%2 else 'sp_c2')
                Q(b,[(x,a,z-ri),(x,c,z-ri),(x,c,z),(x,a,z)],'sp_r1' if (i+j)%3 else 'sp_r2',(-dx,0,0));Q(b,[(x,a,z),(x,c,z),(x+dx*tr,c,z),(x+dx*tr,a,z)],m if j%3 else 'sp_c3',(0,0,1))
def aisle(b,y,x0,z0,n,tr,ri,dx=1,w=1.2):
    if LV<1:return
    for i in range(n):
        x=x0+dx*tr*i;z=z0+ri*i;b.box(x-dx*tr*.5,x,y-w/2,y+w/2,z-.05,z+ri*.5,'sp_c3','b')
def sheh(s):
    """射击馆: rooms under the stand: white track front with paired windows, plain back"""
    with loc(s,*E0) as b:
        x=-11.0;L=LE
        with b.at(x,L,0,-90):       # front faces west: local x runs north -> south
            ops=[];p=30.4/8
            for i in range(46):
                c=1.9+i*p
                if c<2*L-1.5:ops.append(c)
            z0,z1=1.05,2.8;w=1.3;q=0
            for c in ops:
                b.face([(q,0,0),(c-w,0,0),(c-w,0,3.2),(q,0,3.2)],'sp_wall');b.face([(c-w,0,0),(c+w,0,0),(c+w,0,z0),(c-w,0,z0)],'sp_wall');b.face([(c-w,0,z1),(c+w,0,z1),(c+w,0,3.2),(c-w,0,3.2)],'sp_wall');q=c+w
                if LV>=0:
                    S=dict(style(w=2*w,h=z1-z0,cols=4,rows=2,fr='alu_dark',sm='sp_wall',lint=None,rev=.25,curt=.35));win(b,c,z0,S,'sp_wall',min(LV,1),s.rng,2*w,z1-z0)
                else:b.face([(c-w,0,z0),(c+w,0,z0),(c+w,0,z1),(c-w,0,z1)],'glass')
            b.face([(q,0,0),(2*L,0,0),(2*L,0,3.2),(q,0,3.2)],'sp_wall');b.box(0,2*L,-.12,0,0,.42,'sp_green','nb')
            if LV>0:
                for c in ops[::2]:b.box(c-1.6,c+2.4,-.14,-.12,.08,.3,'grille','nb')
        # back: piers, two rows of windows (assumed, no picture)
        with b.at(11.2,-L,0,90):
            n=23;bw=2*L/n;b.face([(0,0,0),(2*L,0,0),(2*L,0,10.6),(0,0,10.6)],'sp_grey')
            for i in range(n+1 if LV>=0 else 0):b.box(max(0,i*bw-.25),min(2*L,i*bw+.25),-.4,0,0,10.6,'sp_grey','nb')
            for i in range(n):
                for z,h in((1.1,1.8),(4.7,1.6)):
                    a,c=i*bw+1.1,(i+1)*bw-1.1;b.face([(a,-.02,z),(c,-.02,z),(c,-.02,z+h),(a,-.02,z+h)],'glass')
                    if LV>0:
                        b.box(a-.05,c+.05,-.09,0,z-.1,z,'sp_wall','n')
                        for k in range(1,4):x=a+(c-a)*k/4;b.box(x-.03,x+.03,-.06,-.02,z,z+h,'frame_al','nbt')
def estand(s):
    """concrete seating of 射击馆, facing the track (west), and the ten boards"""
    L=LE;zf=3.4;x0=-9.6;n1,t1,r1=8,.95,.43;xa=x0+n1*t1;za=zf+n1*r1;xb=xa+1.5;n2,t2,r2=9,1.13,.475;xc=xb+n2*t2;zt=za+n2*r2
    with loc(s,*E0) as b:
        b.box(-11.4,-11.05,-L,L,3.1,4.3,'sp_wall');b.face([(-11.05,-L,zf),(x0,-L,zf),(x0,L,zf),(-11.05,L,zf)],'sp_c2')
        g=[(v-2.1,v+2.1,4) for v in VOM];tier(s,b,-L,L,x0,zf,n1,t1,r1);b.face([(xa,-L,za),(xb,-L,za),(xb,L,za),(xa,L,za)],'sp_c2');tier(s,b,-L,L,xb,za,n2,t2,r2,g)
        b.box(xc,xc+.35,-L,L,zt-.5,zt+1.45,'sp_wall','b');b.box(xc+.35,11.4,-L,L,zt-.2,zt+.25,'sp_c3','w');b.box(11.2,11.4,-L,L,10.4,zt-.2,'sp_grey','t')
        # walkway parapet, open at the vomitories
        q=-L
        for v in sorted(VOM)+[None]:
            e=L if v is None else v-1.3
            b.box(xa-.02,xa+.2,q,e,za-.05,za+.75,'sp_wall','b');rail(b,[(xa+.1,q+.6,za+.75),(xa+.1,e-.6,za+.75)],.4,'steel',1,2.5);q=(v or 0)+1.3
        for v in VOM:
            xe=xb+4*t2;ze=za+4*r2
            Q(b,[(xe,v-2.1,za-1.2),(xe,v+2.1,za-1.2),(xe,v+2.1,ze+.45),(xe,v-2.1,ze+.45)],'sp_wall',(-1,0,0));Q(b,[(xb,v-2.1,za),(xb,v+2.1,za),(xe,v+2.1,za),(xe,v-2.1,za)],'sp_c4',(0,0,1))
            b.box(xe-.03,xe,v-1.7,v+1.7,za,ze-.35,'ink','eb');b.box(xe,xe+.25,v-2.3,v+2.3,ze,ze+.45,'sp_wall','b')
            for e in(-1,1):
                y=v+e*2.1;P3=[(xb-.1,za),(xe,za),(xe,ze+.45),(xb-.1,za+.7)]
                Q(b,[(x,y-e*.25,z) for x,z in P3],'sp_grey',(0,-e,0));Q(b,[(x,y,z) for x,z in P3],'sp_grey',(0,e,0));Q(b,[(xb-.1,y-e*.25,za),(xb-.1,y,za),(xb-.1,y,za+.7),(xb-.1,y-e*.25,za+.7)],'sp_grey',(-1,0,0));Q(b,[(xb-.1,y-e*.25,za+.7),(xb-.1,y,za+.7),(xe,y,ze+.45),(xe,y-e*.25,ze+.45)],'sp_wall',(0,0,1))
                rail(b,[(xb-.1,y,za+.7),(xe,y,ze+.45)],.5,'steel',1,2)
        for i in range(-5,6):
            y=i*15.23
            if i:aisle(b,y,x0,zf,n1,t1,r1);aisle(b,y,xb,za,n2,t2,r2) if i%2==0 else None
        # central joint: a stair between two sloping walls
        for y in(-1.0,1.0):
            P3=[(x0-.4,zf-.2),(xc,zt-.2),(xc,zt+.75),(xb,za+.75),(xa,za+.75),(x0-.4,zf+.7)]
            for d in(-.13,.13):Q(b,[(x,y+d,z) for x,z in P3],'sp_wall',(0,d,0))
            for (a,z),(c,w) in((P3[2],P3[3]),(P3[3],P3[4]),(P3[4],P3[5])):Q(b,[(a,y-.13,z),(a,y+.13,z),(c,y+.13,w),(c,y-.13,w)],'sp_wall',(0,0,1))
            Q(b,[(x0-.4,y-.13,zf-.2),(x0-.4,y+.13,zf-.2),(x0-.4,y+.13,zf+.7),(x0-.4,y-.13,zf+.7)],'sp_wall',(-1,0,0));rail(b,[(x0-.4,y,zf+.7),(xa,y,za+.75),(xb,y,za+.75),(xc,y,zt+.75)],.5,'steel',1,3)
        # end walls
        for e in(-1,1):
            P3=[(-11.4,0),(11.4,0),(11.4,zt+.25),(xc+.35,zt+1.5),(xc-.2,zt+1.5),(x0,zf+.9),(-11.4,zf+.9)];y=e*L
            Q(b,[(x,y+e*.3,z) for x,z in P3],'sp_grey',(0,e,0));Q(b,[(x,y,z) for x,z in P3],'sp_wall',(0,-e,0))
            for (a,z),(c,w) in zip(P3[2:],P3[3:]+P3[:1]):Q(b,[(a,y,z),(a,y+e*.3,z),(c,y+e*.3,w),(c,y,w)],'sp_wall',(0 if a!=c else -1,0,1 if a!=c else 0))
            Q(b,[(11.4,y,0),(11.4,y+e*.3,0),(11.4,y+e*.3,zt+.25),(11.4,y,zt+.25)],'sp_grey',(1,0,0))
        for f in(.45,.9):rail(b,[(-11.2,-L,4.3),(-11.2,L,4.3)],f,'steel',1,6) if f<.5 or LV>0 else None
        # 为祖国健康工作五十年, first character at the north end
        for i,c in enumerate('为祖国健康工作五十年'):
            y=69.0-15.28*i
            with b.at(xa-.35,y,0,-90):
                w,h,z=1.6,4.5,za+.15;K=['sp_or3','sp_or2','sp_or1','sp_or1'];k=len(K)
                for j,m in enumerate(K):a,d=z+h*j/k*.72 if j<3 else z+h*.54,(z+h*(j+1)/k*.72 if j<2 else z+h*.54) if j<3 else z+h;b.face([(-w,-.06,a),(w,-.06,a),(w,-.06,d),(-w,-.06,d)],m)
                b.box(-w,w,-.05,.05,z,z+h,'sp_or1','s')
                if LV>=0:
                    text(b,c,0,-.06,z+1.35,2.6,'white','/System/Library/Fonts/Supplemental/Songti.ttc',.03)
                    for e in(-1.4,1.4):bar(b,(e,.05,z+h*.8),(e,2.2,za+.4),.04,'steel')   # foot on the first row
        for i in range(4):y=69.0-15.28*2-i*30.4;[bar(b,(xc+.2,y+d,zt+1.4),(xc+.2,y+d,zt+3.2),.05,'steel') for d in(-.45,.45)] if LV>0 else None
# ================================================================== west stand: 东区体育馆
import glob
LI=(glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Libian.ttc')+['/System/Library/Fonts/Supplemental/Songti.ttc'])[0]
def motto(b,c,x,z):b.push(Matrix.Translation((x,0,0))@Matrix.Diagonal((1.2,1,1,1)));text(b,c,0,0,z-.1,1.75,'gold',LI,.16);b.pop()
W0=(596.7,221.5,2.46);LW=87.2;CB=(-19.4,18.4)
def dongqu(s):
    """street front (west): low wings with an overhanging parapet, centre block with slab roof on 11 slanting brackets and the gold motto; press box above the seats"""
    c0,c1=CB;L=LW
    with loc(s,*W0) as b:
        # ground floor (ref/ground/東操.jpg): brown mosaic fascia over a recessed arcade with white posts, parapet and pointed rails, a glazed door in the 2nd and 9th bay; everything above is written LF m lower than it stands
        LF=3.3
        for a,c in((-L,c0),(c1,L)):b.box(-7.45,-6.4,a,c,0,LF+.01,'sp_grey','bens')
        with b.at(-10.4,c1,0,-90):
            l=c1-c0;bw=(l-1.9)/10;zf=2.55;RY=1.35;Q(b,[(-.02,-.05,zf),(l+.02,-.05,zf),(l+.02,-.05,LF+.02),(-.02,-.05,LF+.02)],'sp_mosaic',(0,-1,0));b.face([(0,-.05,LF+.02),(l,-.05,LF+.02),(l,1.3,LF+.02),(0,1.3,LF+.02)],'sp_c4');b.face([(0,-.05,zf),(0,RY,zf),(l,RY,zf),(l,-.05,zf)],'sp_grey')
            for x,e in((0,-1),(l,1)):Q(b,[(x,-.05,0),(x,3.0,0),(x,3.0,LF),(x,-.05,LF)],'sp_wall',(e,0,0));Q(b,[(x-e*.03,-.05,0),(x-e*.03,RY,0),(x-e*.03,RY,zf),(x-e*.03,-.05,zf)],'sp_wall',(-e,0,0))
            b.face([(0,RY,0),(l,RY,0),(l,RY,zf),(0,RY,zf)],'sp_grey')
            for i in range(10):
                x0,x1=.95+bw*i,.95+bw*(i+1);xm=(x0+x1)/2
                if i in(1,8):
                    b.box(x0,x1,.25,RY-.02,0,zf,'sp_wall','bt')
                    if LV>=0:
                        b.box(xm-1.9,xm+1.9,-1.5,.25,0,.30,'sp_step','bn');b.box(xm-2.2,xm+2.2,-1.85,-1.5,0,.15,'sp_step','bn');d=.35 if i==1 else -.35
                        b.face([(xm+d-.85,.22,.3),(xm+d+.85,.22,.3),(xm+d+.85,.22,2.45),(xm+d-.85,.22,2.45)],'glass')
                        for t in(-.85,-.02,.81):b.box(xm+d+t,xm+d+t+.05,.17,.22,.3,2.45,'white','nb')
                        for t in(.3,1.15,2.05,2.4):b.box(xm+d-.85,xm+d+.85,.175,.22,t,t+.05,'white','n')
                        if LV>0:b.box(xm-d*4.1-.32,xm-d*4.1+.32,.2,.25,1.55,2.0,'sp_dark','n')
                    continue
                b.box(x0-.2,x0+.2,-.02,RY,0,zf,'sp_wall','bnt');b.box(x1-.2,x1+.2,-.02,RY,0,zf,'sp_wall','bnt')
                b.face([(x0+.35,RY-.028,1.05),(x1-.35,RY-.028,1.05),(x1-.35,RY-.028,2.4),(x0+.35,RY-.028,2.4)],'glass')
                b.box(x0+.2,x1-.2,.05,.2,0,.95,'sp_wall','bew')
                if LV>0:
                    for k in range(4):x=x0+.35+(bw-.7)*k/3;b.box(x-.03,x+.03,RY-.1,RY-.04,1.05,2.4,'alu_dark','nbt')
                    n=17 if LV>1 else 9
                    for k in range(n):x=x0+.3+(bw-.6)*k/(n-1);b.box(x-.014,x+.014,.11,.14,.95,1.5,'white','b')
                    for z in(1.05,1.36):b.box(x0+.2,x1-.2,.10,.15,z,z+.03,'white','ew')
        b.push(Matrix.Translation((0,0,LF)))
        # wings: local wall frame facing west, x runs north -> south
        for ya,yb in((L,c1),(c0,-L)):
            l=ya-yb
            with b.at(-7.4,ya,0,-90):
                n=round(l/3.62);bw=l/n;b.face([(0,0,0),(l,0,0),(l,0,7.56),(0,0,7.56)],'sp_grey');z0,z1=4.7,6.3   # up to the soffit of the parapet: higher it would stand above the walkway behind
                for i in range(n):
                    a,c=i*bw+.35,(i+1)*bw-.35
                    if LV>0:
                        b.face([(a,-.03,z0),(c,-.03,z0),(c,-.03,z1),(a,-.03,z1)],'glass');b.box(a-.05,c+.05,-.1,0,z0-.1,z0,'sp_wall','n')
                        for k in range(5):x=a+(c-a)*k/4;b.box(x-.03,x+.03,-.08,-.03,z0,z1,'alu_dark','nbt')
                        b.box(a,c,-.075,-.03,z0+.5,z0+.55,'alu_dark','nwe')
                    else:b.face([(a,-.03,z0),(c,-.03,z0),(c,-.03,z1),(a,-.03,z1)],'glass')
                    for x in(i*bw+bw/2-.55,i*bw+bw/2+.55):b.face([(x-.27,-.03,1.4),(x+.27,-.03,1.4),(x+.27,-.03,3.4),(x-.27,-.03,3.4)],'glass')
                    if LV>=0:b.box(i*bw-.17,i*bw+.17,-.3,0,0,7.55,'sp_grey','nb');Q(b,[(i*bw-.17,-.3,6.6),(i*bw+.17,-.3,6.6),(i*bw+.17,-1.15,7.55),(i*bw-.17,-1.15,7.55)],'sp_grey',(0,-1,-1))
            b.box(-8.7,-8.4,yb,ya,7.55,9.7,'sp_grey');Q(b,[(-8.4,yb,7.55),(-7.4,yb,7.55),(-7.4,ya,7.55),(-8.4,ya,7.55)],'sp_grey',(0,0,-1))
            if LV>0:
                for i in range(1,int(l/5)):y=yb+i*l/int(l/5);b.face([(-8.71,y+.015,7.55),(-8.71,y-.015,7.55),(-8.71,y-.015,9.7),(-8.71,y+.015,9.7)],'sp_c4')
        # centre: x runs north -> south, 10 bays of 3.6
        l=c1-c0;xw=-10.4;m0=.95;bw=(l-2*m0)/10
        with b.at(xw,c1,0,-90):
            ops=[]
            for i in range(10):
                for d in(-.54,.54):ops.append(m0+bw*(i+.5)+d)
            q=0;z0,z1,zp=2.2,4.6,6.85
            for x in ops:
                b.face([(q,0,0),(x-.27,0,0),(x-.27,0,zp),(q,0,zp)],'sp_wall');b.face([(x-.27,0,0),(x+.27,0,0),(x+.27,0,z0),(x-.27,0,z0)],'sp_wall');b.face([(x-.27,0,z1),(x+.27,0,z1),(x+.27,0,zp),(x-.27,0,zp)],'sp_wall');q=x+.27
                win(b,x,z0,style(w=.54,h=z1-z0,cols=1,rows=2,fr='alu_dark',sm='sp_wall',lint=None,rev=.28,curt=.4,fw=.04),'sp_wall',LV,s.rng,.54,z1-z0)
            b.face([(q,0,0),(l,0,0),(l,0,zp),(q,0,zp)],'sp_wall');b.box(0,l,0,1.3,zp-.25,zp,'sp_wall','bs');
            for x,e in((0,-1),(l,1)):Q(b,[(x,0,0),(x,3.0,0),(x,3.0,zp),(x,0,zp)],'sp_wall',(e,0,0))
            # upper wall, ribbon windows, brackets, slab
            # the wall behind the top row carries the slab; its two end bays are open above the parapet level (sky seen through in 東操.jpg, the same opening from the track in web_grad26_stadium.jpg)
            yu=1.3;yi=2.1;zo=9.8;ox=((.45,3.35),(l-3.35,l-.45));b.face([(0,yu,zp-.3),(l,yu,zp-.3),(l,yu,zo),(0,yu,zo)],'sp_grey');b.face([(l,yi,0),(0,yi,0),(0,yi,zo),(l,yi,zo)],'sp_grey')
            for a,c in((0,.45),(3.35,l-3.35),(l-.45,l)):
                b.face([(a,yu,zo),(c,yu,zo),(c,yu,10.75),(a,yu,10.75)],'sp_grey');b.face([(c,yi,zo),(a,yi,zo),(a,yi,10.75),(c,yi,10.75)],'sp_grey')
                for x,e in((a,-1),(c,1)):
                    if .1<x<l-.1:Q(b,[(x,yu,zo),(x,yi,zo),(x,yi,10.75),(x,yu,10.75)],'sp_grey',(e,0,0))
            for a,c in ox:Q(b,[(a,yu,zo),(c,yu,zo),(c,yi,zo),(a,yi,zo)],'sp_c4',(0,0,1))
            for x,e in((0,-1),(l,1)):
                Q(b,[(x,yu,zp-.3),(x,yi,zp-.3),(x,yi,10.75),(x,yu,10.75)],'sp_grey',(e,0,0));b.box(x-.12 if e<0 else x-.13,x+.13 if e<0 else x+.12,8.2,8.45,5.0,10.75,'sp_louv','bt')
            if LV>=0:      # ribs under the slab, over the brackets
                for i in range(11):
                    x=m0+bw*i
                    for d in(-.15,.15):Q(b,[(x+d,yi,10.2),(x+d,8.55,10.6),(x+d,8.55,10.75),(x+d,yi,10.75)],'sp_grey',(d,0,0))
                    Q(b,[(x-.15,yi,10.2),(x+.15,yi,10.2),(x+.15,8.55,10.6),(x-.15,8.55,10.6)],'sp_grey',(0,0,-1));Q(b,[(x-.15,8.55,10.6),(x+.15,8.55,10.6),(x+.15,8.55,10.75),(x-.15,8.55,10.75)],'sp_grey',(0,1,0))
            for i in range(11):
                x=m0+bw*i
                if LV>=0:
                    P3=[(yu,7.0),(yu-.35,7.75),(-1.0,9.35),(-1.0,10.75),(yu,10.75)]
                    for d in(-.17,.17):Q(b,[(x+d,y,z) for y,z in P3],'sp_wall',(d,0,0))
                    for (a,z),(c,w) in zip(P3,P3[1:4]):Q(b,[(x-.17,a,z),(x+.17,a,z),(x+.17,c,w),(x-.17,c,w)],'sp_wall',(0,-1,-1))
                    Q(b,[(x-.17,-1,9.35),(x+.17,-1,9.35),(x+.17,-1,10.75),(x-.17,-1,10.75)],'sp_wall',(0,-1,0))
                if i<10:
                    a,c=x+.42,x+bw-.42;b.face([(a,yu-.03,7.0),(c,yu-.03,7.0),(c,yu-.03,7.85),(a,yu-.03,7.85)],'glass')
                    if LV>0:
                        for k in range(5):u=a+(c-a)*k/4;b.box(u-.035,u+.035,yu-.09,yu-.03,7.0,7.85,'alu_dark','nbt')
                        b.box(a,c,yu-.09,yu-.03,7.82,7.9,'alu_dark','nwe')
            b.box(-1.0,l+1.0,-1.35,8.6,10.75,12.2,'sp_grey');b.box(-1.03,l+1.03,-1.38,8.63,12.2,12.27,'sp_wall','b')
            if LV>0:
                for i in range(1,9):x=-1+(l+2)*i/9;b.face([(x-.015,-1.36,10.75),(x+.015,-1.36,10.75),(x+.015,-1.36,12.2),(x-.015,-1.36,12.2)],'sp_c4')
                bar(b,(-1,-1.2,12.55),(l+1,-1.2,12.55),.02,'iron')
                for i in range(36):x=-1+(l+2)*i/35;bar(b,(x,-1.2,12.25),(x,-1.2,12.55),.02,'iron')
            for i,c in enumerate('为祖国健康工作五十年'):
                if LV>=0:motto(b,c,m0+bw*(i+.5),5.12)
            b.box(-1.0,l+1.0,8.6,8.6,10.75,12.2,'sp_grey','stbwe')
        b.pop()
def wstand(s):
    """west stand towards the track. Camera solved on ref/people/web_grad26_stadium.jpg (2026): front wall 2.2 m with low window strips, 21 rows, back parapet 13.0;
    centre box between two sloping white walls: ten rows, a white band with rail, an upper block of eight rows that ends under the slab of dongqu, two hooded entries. The north half of the box (outside the picture) mirrors the south one."""
    L=LW;c0,c1=CB;zf=1.85;x0=7.2;n,t,r=21,.7,.47;WT=13.0;xe=x0-n*t;ze=zf+n*r;HW=2.2
    def strips(b,X,w=1.7,z0=.45,z1=1.1):
        for x in X:
            b.box(x-.06,x+w+.06,-.05,0,z0-.06,z0,'sp_wall','n');b.box(x-.06,x+w+.06,-.05,0,z1,z1+.06,'sp_wall','n');b.face([(x,-.02,z0),(x+w,-.02,z0),(x+w,-.02,z1),(x,-.02,z1)],'glass')
            if LV>0:
                for q in(-.06,w*.36,w):b.box(x+q,x+q+.06,-.05,0,z0,z1,'sp_wall','nbt')
    with loc(s,*W0) as b:
        # front wall to the track
        with b.at(8.5,-L,0,90):
            for a,c in((0,L+c0),(L+c1,2*L)):panels(b,a,c,0,HW-.1,'sp_wall',15,1,0,'sp_c4')
            b.box(0,L+c0,-.12,.12,HW-.1,HW,'sp_wall');b.box(L+c1,2*L,-.12,.12,HW-.1,HW,'sp_wall')
            if LV>=0:X=[1.06+4.57*i for i in range(15)];strips(b,X);strips(b,[2*L-x-1.7 for x in X])
        for ya,yb in((c1,L),(-L,c0)):
            rail(b,[(8.45,ya,HW),(8.45,yb,HW)],.75,'sp_green',2,2.5)
            V3=[v for v in(70,51.7,34.6,-33.4,-51.6,-69.5) if ya<v<yb]
            b.face([(x0,ya,zf),(8.4,ya,zf),(8.4,yb,zf),(x0,yb,zf)],'sp_c2');Q(b,[(8.4,ya,zf),(8.4,yb,zf),(8.4,yb,HW-.1),(8.4,ya,HW-.1)],'sp_wall',(-1,0,0))
            tier(s,b,ya,yb,x0,zf,n,t,r,[],-1);b.face([(-8.4,ya,ze),(xe,ya,ze),(xe,yb,ze),(-8.4,yb,ze)],'sp_c2')
            Q(b,[(-8.39,ya,ze),(-8.39,yb,ze),(-8.39,yb,WT),(-8.39,ya,WT)],'sp_wall',(1,0,0))
            for v in V3:     # vomitory boxes with a slanting painted hood
                xa,xb=1.6,-1.2;za=zf+(x0-xa)/t*r;zb=zf+(x0-xb)/t*r
                b.box(xb,xa,v-1.4,v-1.15,za-.6,za+1.0,'sp_wall','b');b.box(xb,xa,v+1.15,v+1.4,za-.6,za+1.0,'sp_wall','b');b.box(xb-.25,xb,v-1.4,v+1.4,za-.6,zb+1.3,'sp_wall','b');b.box(xb,xa,v-1.15,v+1.15,za-.5,za+.05,'ink','b')
                Q(b,[(xb-.3,v-1.6,zb+1.55),(xb-.3,v+1.6,zb+1.55),(xa-.6,v+1.6,za+1.05),(xa-.6,v-1.6,za+1.05)],'sp_purple',(1,0,2));Q(b,[(xb-.3,v-1.6,zb+1.5),(xb-.3,v+1.6,zb+1.5),(xa-.6,v+1.6,za+1.0),(xa-.6,v-1.6,za+1.0)],'sp_grey',(-1,0,-2))
            for v in range(1,5):y=ya+(yb-ya)*v/5;aisle(b,y,x0,zf,n,t,r,-1)
        # centre box: sloping white side walls with a green rail
        P3=[(9.1,0),(9.1,2.6),(7.6,2.6),(-7.4,12.6),(-8.3,12.6),(-8.3,0)]
        for y in(c0,c1):
            for d in(-.2,.2):Q(b,[(x,y+d,z) for x,z in P3],'sp_louv',(0,d,0))
            Q(b,[(-8.3,y-.2,0),(-8.3,y+.2,0),(-8.3,y+.2,12.6),(-8.3,y-.2,12.6)],'sp_louv',(-1,0,0));Q(b,[(9.1,y-.2,0),(9.1,y+.2,0),(9.1,y+.2,2.6),(9.1,y-.2,2.6)],'sp_louv',(1,0,0))
            for (a,z),(c,w) in zip(P3[1:],P3[2:5]):Q(b,[(a,y-.2,z),(a,y+.2,z),(c,y+.2,w),(c,y-.2,w)],'sp_louv',(.3,0,1))
            rail(b,[(9.0,y,2.6),(7.6,y,2.6),(-7.4,y,12.6)],.55,'sp_green',2,2.2)
        with b.at(9.1,c0,0,90):
            W=c1-c0;d0,d1=15.4,16.9;zd=2.0
            b.face([(0,0,0),(d0,0,0),(d0,0,HW),(0,0,HW)],'sp_louv');b.face([(d1,0,0),(W,0,0),(W,0,HW),(d1,0,HW)],'sp_louv');b.face([(d0,0,zd),(d1,0,zd),(d1,0,HW),(d0,0,HW)],'sp_louv')
            for x,e in((d0,1),(d1,-1)):Q(b,[(x,0,0),(x,.6,0),(x,.6,zd),(x,0,zd)],'sp_grey',(e,0,0))
            Q(b,[(d0,0,zd),(d1,0,zd),(d1,.6,zd),(d0,.6,zd)],'sp_grey',(0,0,-1));b.face([(d0,.6,0),(d1,.6,0),(d1,.6,zd),(d0,.6,zd)],'sp_dark');b.face([(d0,.02,zd+.03),(d1,.02,zd+.03),(d1,.62,zd+.03),(d0,.62,zd+.03)],'sp_c2');b.face([(d1,.62,1.8),(d0,.62,1.8),(d0,.62,zd+.03),(d1,.62,zd+.03)],'sp_c2');b.box(-.2,W+.2,-.06,.3,HW,HW+.14,'sp_louv')
            if LV>=0:strips(b,[1.2,11.8,18.9,22.6,33.0])
        rail(b,[(8.95,c0+.3,HW+.14),(8.95,c1-.3,HW+.14)],.6,'sp_green',2,2.5)
        b.face([(x0,c0,zf),(9.09,c0,zf),(9.09,c1,zf),(x0,c1,zf)],'sp_c2');n1=10;tier(s,b,c0+.2,c1-.2,x0,zf,n1,t,r,[],-1);xm=x0-n1*t;zm=zf+n1*r
        # white band in front of the upper block, in shadow below
        zu=7.5;a,c=c0+.2,c1-.2;Q(b,[(xm,a,zm),(xm,c,zm),(xm,c,7.6),(xm,a,7.6)],'sp_c4',(1,0,0));b.box(xm-.25,xm+.3,a,c,7.6,8.3,'sp_louv','');rail(b,[(xm,a,8.3),(xm,c,8.3)],.5,'sp_green',2,2.5)
        xu=xm-1.3;n2=8;b.face([(xu,a,zu),(xm-.25,a,zu),(xm-.25,c,zu),(xu,c,zu)],'sp_c2');Q(b,[(xm-.25,a,zu),(xm-.25,c,zu),(xm-.25,c,7.6),(xm-.25,a,7.6)],'sp_louv',(-1,0,0))
        VO=[(c0+3.6,c0+7.1),(c1-7.1,c1-3.6)];k=5;tier(s,b,a,c,xu,zu,n2,t,r,[(p-.25,q+.25,k) for p,q in VO],-1);xt=xu-n2*t;zt=zu+n2*r
        b.face([(-8.31,a,zt),(xt,a,zt),(xt,c,zt),(-8.31,c,zt)],'sp_c2')
        xk=xu-k*t;zk=zu+k*r
        for p,q in VO:       # entries: door wall with a deep lintel between two sloping cheeks
            b.face([(xk,p-.25,zu),(xu,p-.25,zu),(xu,q+.25,zu),(xk,q+.25,zu)],'sp_c2')
            b.box(xk-.25,xk,p-.25,q+.25,10.0,11.2,'sp_louv','');Q(b,[(xk-.02,p,zu),(xk-.02,q,zu),(xk-.02,q,10.0),(xk-.02,p,10.0)],'sp_dark',(1,0,0));Q(b,[(xk-.25,p-.25,zk-.1),(xk-.25,q+.25,zk-.1),(xk-.25,q+.25,10.0),(xk-.25,p-.25,10.0)],'sp_louv',(-1,0,0))
            for y0,y1 in((p-.25,p),(q,q+.25)):
                F=[(xu+.1,zu),(xu+.1,8.3),(xk,11.2),(xk,zu)]
                for y,e in((y0,-1),(y1,1)):Q(b,[(x,y,z) for x,z in F],'sp_louv',(0,e,0))
                for (u,z),(v,w) in zip(F,F[1:3]):Q(b,[(u,y0,z),(u,y1,z),(v,y1,w),(v,y0,w)],'sp_louv',(1,0,0) if u==v else (.5,0,1))
            if LV>0:
                for y in(p,(p+q)/2,q):b.box(xk-.02,xk+.04,y-.04,y+.04,zu,10.0,'sp_louv','bt')
        # seats: red at both ends and in the front rows, white above (satellite picture); red front rows and white behind in the upper block (photograph)
        def seats(X,Z,m,runs):
            if LV>0:
                for ya,yb in runs:
                    for j in range(int((yb-ya)/.56)):
                        y=ya+j*.56
                        if abs(y-(c0+c1)/2)<.8 or abs(abs(y-(c0+c1)/2)-10)<.6:continue
                        q='sp_seat' if m=='sp_seat' or (m=='e' and min(y-c0,c1-y)<7) else 'sp_seat2';b.box(X-.52,X-.14,y,y+.46,Z+.02,Z+.40,q,'b');b.box(X-.60,X-.52,y,y+.46,Z+.3,Z+.80,q,'b')
            else:
                for ya,yb in runs:
                    for u,v,q in([(ya,yb,'sp_seat')] if m=='sp_seat' else [(ya,yb,'sp_seat2')] if m!='e' else [(ya,c0+7,'sp_seat'),(c0+7,c1-7,'sp_seat2'),(c1-7,yb,'sp_seat')]):b.box(X-.55,X-.14,u,v,Z,Z+.5,q,'b')
        for i in range(n1-1):seats(x0-t*i,zf+r*(i+1),'sp_seat' if i<4 else 'e',[(c0+.5,c1-.5)])
        for i in range(n2):seats(xu-t*i,zu+r*(i+1),'sp_seat' if i<2 else 'w',[(c0+.5,VO[0][0]-.4),(VO[0][1]+.4,VO[1][0]-.4),(VO[1][1]+.4,c1-.5)] if i<=k else [(c0+.5,c1-.5)])
        for e in(-1,1):
            P3=[(-8.7,0),(8.5,0),(8.5,HW+.3),(x0,HW+.5),(xe,ze+1.0),(xe-.3,WT),(-8.7,WT)];y=e*L
            Q(b,[(x,y+e*.25,z) for x,z in P3],'sp_grey',(0,e,0));Q(b,[(x,y,z) for x,z in P3],'sp_wall',(0,-e,0))
            for (a,z),(c,w) in zip(P3[1:],P3[2:]+P3[:1]):Q(b,[(a,y,z),(a,y+e*.25,z),(c,y+e*.25,w),(c,y,w)],'sp_wall',(1,0,0) if a==c==8.5 else (-1,0,0) if a==c else (0,0,1))
        for y in(66,13.5+6.5,-13.5-6.5,-56):     # stairs up from the track (OSM steps)
            with b.at(8.6,y,0,0):
                k=10 if LV>0 else 1
                for i in range(k):z=HW*(i+1)/k;b.box(.02,1.3,-2.9+2.9*i/k,0,z-HW/k,z,'sp_c3','b')
                if LV>0:rail(b,[(1.25,-2.9,.1),(1.25,0,HW)],.95,'sp_green',2,1.4)
# ================================================================== 陈明游泳馆
def natat(s):
    lv=LV;P=4.9;D=44.6;PT=8.84;pw=1.34;zt,zl,zw=13.4,15.35,16.1
    with loc(s,630.0,413.5,2.75) as b:
        XW=-99.
        def bay(x0,x1,z0,stone=True,ov=1):
            """one bay facing -y: hourglass stone between two glass fields, transom strip above"""
            w=x1-x0;c=(x0+x1)/2
            b.face([(x0,0,zl),(x1,0,zl),(x1,0,zw),(x0,0,zw)],'sp_tile2');b.face([(x0,.18,z0),(x1,.18,z0),(x1,.18,zl),(x0,.18,zl)],'sp_dkglass')
            if lv<0:b.face([(c-w*.2,.05,z0),(c+w*.2,.05,z0),(c+w*.15,.05,zt),(c-w*.15,.05,zt)],'sp_tile2');return
            for x,e in((x0,1),(x1,-1)):Q(b,[(x,0,z0),(x,.18,z0),(x,.18,zl),(x,0,zl)],'sp_post',(e,0,0))
            b.box(x0,x1,-.02,.18,zt-.09,zt+.09,'sp_alu','nwe');b.box(x0,x1,.02,.18,zl-.07,zl,'sp_alu','nwe')
            for i in range(1,6):x=x0+w*i/6;b.box(x-.03,x+.03,.06,.18,zt,zl,'sp_alu','nbt')
            b.box(x0,x1,.07,.18,zt+.75,zt+.81,'sp_alu','nwe')
            k=8 if lv>0 else 4;hw=lambda v:w*(.145+.125*(1-v)**2.2);E=[[],[]]
            for i in range(k+1):v=i/k;z=z0+(zt-.09-z0)*v;E[0].append((c-hw(v),z));E[1].append((c+hw(v),z))
            for (a,z),(d,y),(a1,z1),(d1,y1) in zip(E[0],E[1],E[0][1:],E[1][1:]):
                b.face([(a,-.02,z),(d,-.02,z),(d1,-.02,z1),(a1,-.02,z1)],'sp_tile2');Q(b,[(a,-.02,z),(a,.18,z),(a1,.18,z1),(a1,-.02,z1)],'sp_alu',(-1,0,0));Q(b,[(d,-.02,z),(d,.18,z),(d1,.18,z1),(d1,-.02,z1)],'sp_alu',(1,0,0))
            n=9
            for i in range(1,n if lv>0 else 0):
                z=z0+(zt-z0)*i/n;h=hw((z-z0)/(zt-.09-z0));b.box(x0,c-h,.08,.18,z-.035,z+.035,'sp_alu','nwe');b.box(c+h,x1,.08,.18,z-.035,z+.035,'sp_alu','nwe')
            if lv>1:
                for i in range(1,22):
                    z=z0+(zt-z0)*i/22;h=hw((z-z0)/(zt-.09-z0))-.01;b.face([(c-h,-.027,z-.008),(c+h,-.027,z-.008),(c+h,-.027,z+.008),(c-h,-.027,z+.008)],'sp_joint')
            if lv>0:          # the small tilted vents
                for e in(-1,1):x=x0+w/12 if e<0 else x1-w/12;twin(b,[(x-w/13,-.45,zt+.95),(x+w/13,-.45,zt+.95),(x+w/13,.05,zl-.1),(x-w/13,.05,zl-.1)],'sp_dkglass',(0,-1,1)),[bar(b,(x+d,-.45,zt+.95),(x+d,.05,zl-.1),.03,'sp_alu') for d in(-w/13,w/13)],bar(b,(x-w/13,-.45,zt+.95),(x+w/13,-.45,zt+.95),.03,'sp_alu')
        def post(x0,x1,z0,y=-.55,z1=None):
            z1=z1 or zw;b.box(x0,x1,y,.2,z0,z1,'sp_post','nb')
            if lv>0:
                z=z0+1.9
                while z<z1:b.box(x0-.004,x1+.004,y-.006,.0,z-.02,z+.02,'alu_grey','nbt');z+=1.9
        def louvres(x0,x1,z=15.45,tip=16.75,o=4.1,first=.35):
            """white blades on tapered brackets, at every half bay"""
            n=13 if lv>0 else 5
            if lv<0:Q(b,[(x0,0,z+.4),(x1,0,z+.4),(x1,-o,tip),(x0,-o,tip)],'sp_louv',(0,0,1));Q(b,[(x0,0,z+.38),(x1,0,z+.38),(x1,-o,tip-.02),(x0,-o,tip-.02)],'sp_louv',(0,0,-1));return
            for i in range(n):
                f=(i+.5)/n;y=-first-(o-first)*f;zz=z+.55+(tip-z-.55)*f;w=1.5*(o-first)/n;b.box(x0,x1,y-w/2,y+w/2,zz-.02,zz+.02,'sp_louv','we') if lv<1 else [Q(b,[(x0,y-w/2,zz-.07-q*.008),(x1,y-w/2,zz-.07-q*.008),(x1,y+w/2,zz+.07-q*.008),(x0,y+w/2,zz+.07-q*.008)],'sp_louv',(0,1*q,-9*q)) for q in(-1,1)]
            b.box(x0,x1,-o-.06,-o+.06,tip-.1,tip+.1,'sp_louv')
            k=max(1,round((x1-x0)/(PT/2)))
            for i in range(k+1):
                x=x0+(x1-x0)*i/k
                for d in(-.07,.07):Q(b,[(x+d,0,z-.55),(x+d,-.35,z-.6),(x+d,-1.1,z+.2),(x+d,-o,tip-.12),(x+d,-o,tip+.12),(x+d,0,z+.6)],'sp_louv',(d,0,0))
                Q(b,[(x-.07,0,z+.6),(x+.07,0,z+.6),(x+.07,-o,tip+.12),(x-.07,-o,tip+.12)],'sp_louv',(0,0,1))
                for (y,h),(y1,h1) in(((-.35,z-.6),(-1.1,z+.2)),((-1.1,z+.2),(-o,tip-.12)),((0,z-.55),(-.35,z-.6))):Q(b,[(x-.07,y,h),(x+.07,y,h),(x+.07,y1,h1),(x-.07,y1,h1)],'sp_louv',(0,-1,-1))
        # ---- south front: three bays, the bowed glass hall, one bay
        xg=-3*PT-pw;xw=-90.
        for i in range(3):bay(-PT*(i+1),-pw-PT*i,P)
        for i in range(4):post(-pw-PT*i,-PT*i,P)
        bay(XW+pw,xw-.2,P);post(XW,XW+pw,P);post(xw-.4,xw+.8,P)
        louvres(XW,0.)
        b.face([(xw,.6,P),(xg,.6,P),(xg,.6,15),(xw,.6,15)],'sp_dkglass');b.face([(xw,.5,15),(xg,.5,15),(xg,.5,zw),(xw,.5,zw)],'sp_louv')
        Q(b,[(xw,.5,15.75),(xg,.5,15.75),(xg,-1.7,16.0),(xw,-1.7,16.0)],'sp_louv',(0,0,-1));Q(b,[(xw,.5,15.8),(xg,.5,15.8),(xg,-1.7,16.05),(xw,-1.7,16.05)],'sp_louv',(0,0,1));Q(b,[(xw,-1.7,16.0),(xg,-1.7,16.0),(xg,-1.7,16.05),(xw,-1.7,16.05)],'sp_louv',(0,-1,0))
        ap=-63.;off=lambda x:1.3+6.7*(math.cos(math.pi/2*(x-ap)/(xg-ap))**2 if x>ap else math.cos(math.pi/2*(ap-x)/(ap-xw)));nx,nz=((44,7) if lv>0 else (22,4) if lv>=0 else (10,1));ZT=14.7
        def GS(x,f,o=0):   # skirt shaped: bows out towards the foot
            q=off(min(max(x,xw),xg));y=-(q*(1-.62*max(f,0)**1.6)+o);return (x,y,P+(ZT-P-.9*(q-1.3)/6.7)*f)
        gx=[xw+(xg-xw)*i/nx for i in range(nx+1)]
        for i in range(nx):
            for j in range(nz):b.face([GS(gx[i],j/nz),GS(gx[i+1],j/nz),GS(gx[i+1],(j+1)/nz),GS(gx[i],(j+1)/nz)],'sp_teal2' if (i*7+j*3)%5 else 'sp_teal')
            a,c=GS(gx[i],1),GS(gx[i+1],1);b.face([a,c,(c[0],.6,ZT+.5),(a[0],.6,ZT+.5)],'sp_teal')
        for x,e in((xg,1),(xw,-1)):Q(b,[(x,.6,P)]+[GS(x,j/nz) for j in range(nz+1)]+[(x,.6,ZT+.5)],'sp_teal',(e,0,0))
        if lv>=0:
            for i in range(0,nx+1):
                for j in range(nz):
                    if lv>0 and i<nx:
                        p,q=GS(gx[i],j/nz,.04),GS(gx[i+1],j/nz,.04);bar(b,p,q,.018,'sp_alu')
                        if (i+j)%2==0:c=[GS(gx[i]+(gx[1]-gx[0])*u,(j+v)/nz,.42) for u,v in((-.18,-.16),(.18,.16),(-.18,.16),(.18,-.16))];bar(b,c[0],c[1],.03,'alu_dark');bar(b,c[2],c[3],.03,'alu_dark');bar(b,GS(gx[i],j/nz),GS(gx[i],j/nz,.44),.025,'alu_dark')   # the spider sits on an arm
                    if lv>0:bar(b,GS(gx[i],j/nz,.04),GS(gx[i],(j+1)/nz,.04),.018,'sp_alu')
            nt=9
            for i in range(nt):          # outer steel trusses
                x=xw+.3+(xg-xw-.6)*i/(nt-1)
                for j in range(nz):
                    a,c=GS(x,j/nz,.55),GS(x,(j+1)/nz,.55);a1,c1=GS(x,j/nz,1.15),GS(x,(j+1)/nz,1.0);bar(b,a,c,.05,'sp_alu');bar(b,a1,c1,.07,'sp_alu')
                    if lv>0:bar(b,a if j%2 else a1,c1 if j%2 else c,.035,'sp_alu')
                if i<nt-1:
                    x1=xw+.3+(xg-xw-.6)*(i+1)/(nt-1)
                    for o,f in((.55,.995),(1.0,.995),(.8,.9)):
                        m=4
                        for u in range(m):bar(b,GS(x+(x1-x)*u/m,f,o),GS(x+(x1-x)*(u+1)/m,f,o),.05,'sp_alu')
                    if lv>0:bar(b,GS(x,0,.5),GS(x1,.98,.6),.02,'steel');bar(b,GS(x1,0,.5),GS(x,.98,.6),.02,'steel')
        # ---- east, west and north sides
        def side(L,first,winz=True):
            k=max(2,round(L/PT));u=L/k
            b.face([(0,0,0),(L,0,0),(L,0,zw),(0,0,zw)],'sp_tile2');b.box(0,L,-.12,0,0,1.0,'sp_stone2','nb')
            for i in range(k+1):x=min(max(i*u,.55),L-.55);b.box(x-.55,x+.55,-.5,0,0,zw,'sp_post','nb')
            for i in range(k):
                a,c=i*u+.9,(i+1)*u-.9
                for q in range(3 if lv>=0 else 1):
                    n=3 if lv>=0 else 1;x0,x1=a+(c-a)*q/n+.2,a+(c-a)*(q+1)/n-.2;b.face([(x0,-.028,zt),(x1,-.028,zt),(x1,-.028,zl),(x0,-.028,zl)],'sp_dkglass')
                    if lv>0:
                        for d in(x0,(x0+x1)/2,x1):b.box(d-.035,d+.035,-.09,-.03,zt,zl,'sp_alu','nbt')
                        for z in(zt,zt+.75,zl):b.box(x0,x1,-.09,-.03,z-.035,z+.035,'sp_alu','nwe')
                if lv>0:
                    for i2 in range(1,10):z=zt*i2/10;b.face([(a-.3,-.008,z-.012),(c+.3,-.008,z-.012),(c+.3,-.008,z+.012),(a-.3,-.008,z+.012)],'sp_joint')
                if first and i<2 and lv>=0:m=(a+c)/2;bar(b,(m,-.25,zt-.2),(a,-.25,P),.13,'sp_blue');bar(b,(m,-.25,zt-.2),(c,-.25,P),.13,'sp_blue');[bar(b,(q,-.25,z),(q,0,z),.1,'sp_blue') for q,z in((m,zt-.25),(a,P+.1),(c,P+.1))]
        with b.at(0,0,0,90):side(D,True)
        with b.at(XW,D,0,-90):side(D,False)
        with b.at(0,D,0,180):
            n=11;u=99/n
            b.face([(0,0,0),(99,0,0),(99,0,P),(0,0,P)],'sp_stone2')
            for i in range(n):
                bay(i*u+pw/2,(i+1)*u-pw/2,P);b.face([(i*u,0,P),(i*u+pw/2,0,P),(i*u+pw/2,0,zw),(i*u,0,zw)],'sp_tile2');b.face([((i+1)*u-pw/2,0,P),((i+1)*u,0,P),((i+1)*u,0,zw),((i+1)*u-pw/2,0,zw)],'sp_tile2')
            for i in range(n+1):post(max(0,i*u-pw/2),min(99,i*u+pw/2),0)
            louvres(0,99)
        # ---- barrel roofs: west wing, main hall with a glass strip, east wing
        na=(24 if lv>0 else 14) if lv>=0 else 6
        def arcz(y,z0,rise):c=D/2;R=(c*c+rise*rise)/(2*rise);return z0+math.sqrt(R*R-(y-c)**2)-(R-rise)
        def barrel(x0,x1,z0,rise,m,th=.35,y0=0.,y1=None,ends=True):
            y1=D if y1 is None else y1;Y=[y0+(y1-y0)*i/na for i in range(na+1)];Z=[arcz(min(max(y,0),D),z0,rise)-(.0 if 0<=y<=D else .28*abs(y-(0 if y<0 else D))) for y in Y]
            for i in range(na):b.face([(x0,Y[i],Z[i]),(x1,Y[i],Z[i]),(x1,Y[i+1],Z[i+1]),(x0,Y[i+1],Z[i+1])],m,None,True)
            if lv>0 and m!='sp_skylight':
                k=int((x1-x0)/1.5)
                for j in range(1,k):
                    x=x0+(x1-x0)*j/k
                    for i in range(na):Q(b,[(x-.04,Y[i],Z[i]+.05),(x+.04,Y[i],Z[i]+.05),(x+.04,Y[i+1],Z[i+1]+.05),(x-.04,Y[i+1],Z[i+1]+.05)],'sp_nseam',(0,0,1))
                    for i,e in((0,-1),(na,1)):Q(b,[(x-.04,Y[i],Z[i]),(x+.04,Y[i],Z[i]),(x+.04,Y[i],Z[i]+.05),(x-.04,Y[i],Z[i]+.05)],'sp_nseam',(0,e,0))
            for y,z,e in((Y[0],Z[0],-1),(Y[-1],Z[-1],1)):Q(b,[(x0,y,z-th),(x1,y,z-th),(x1,y,z),(x0,y,z)],'sp_nseam',(0,e,0));Q(b,[(x0,y,z-th),(x1,y,z-th),(x1,0 if e<0 else D,zw),(x0,0 if e<0 else D,zw)],'sp_louv',(0,0,-1))
            for x,e in((x0,-1),(x1,1)):
                if ends:
                    for i in range(na):Q(b,[(x,Y[i],min(zw,Z[i])-.02 if 0<=Y[i]<=D else Z[i]-th),(x,Y[i+1],min(zw,Z[i+1])-.02 if 0<=Y[i+1]<=D else Z[i+1]-th),(x,Y[i+1],Z[i+1]),(x,Y[i],Z[i])],'sp_metal2',(e,0,0))
        barrel(XW,-83.6,zw+.1,4.0,'sp_nroof',.35,-.4,D+.4);barrel(-82.0,-50.8,zw+.45,4.6,'sp_nroof',.4,-1.6,D+1.6);barrel(-46.4,-17.2,zw+.45,4.6,'sp_nroof',.4,-1.6,D+1.6);barrel(-17.2,0,zw+.1,4.1,'sp_nroof',.35,-.4,D+.4)
        barrel(-50.8,-46.4,zw+.62,4.62,'sp_skylight',.4,-1.6,D+1.6);b.box(-83.6,-82.0,-.3,D+.3,zw-.3,zw+1.2,'sp_ringroof','b')
        if lv>0:
            for x in(-50.7,-48.6,-46.5):
                for i in range(na):y,y1=D*i/na,D*(i+1)/na;bar(b,(x,y,arcz(y,zw+.7,4.62)),(x,y1,arcz(y1,zw+.7,4.62)),.05,'sp_alu')
            for i in range(1,na*2):y=D*i/na/2;bar(b,(-50.7,y,arcz(y,zw+.7,4.62)),(-46.5,y,arcz(y,zw+.7,4.62)),.03,'sp_alu')
        # ---- hoops at the south-east and south-west corners, comb of bars along both ends
        for cx,e in((0,1),(XW,-1)):
            if lv<0:break
            for i,r in enumerate((.8,1.45,2.1,2.75,3.45,4.1)):
                z=15.95+.8*r/4.1;k=8 if lv>0 else 4
                for j in range(k):
                    a,c=[-math.pi/2+math.pi/2*q/k for q in(j,j+1)];bar(b,(cx+e*r*math.cos(a),r*math.sin(a),z),(cx+e*r*math.cos(c),r*math.sin(c),z),.07,'sp_louv')
                bar(b,(cx+e*r,0,z),(cx+e*r,17 if e>0 else D,z),.06,'sp_louv')
            y=0
            while y<(D+.1):
                bar(b,(cx,y,15.3),(cx+e*4.1,y,16.7),.1,'sp_louv');y+=PT/2 if e<0 or y<17 else PT/4
            bar(b,(cx+e*4.1,17 if e>0 else 0,16.7),(cx+e*4.1,D,16.7),.07,'sp_louv')
    # ---- podium, sign wall, fan stair, bowls (world directions of the satellite picture, turned 2.75)
    with loc(s,0,0,0) as b:
        def wx(x,y):
            a=math.radians(2.75);return (630+x*math.cos(a)-y*math.sin(a),413.5+x*math.sin(a)+y*math.cos(a))
        inn=[(590.65,397.39),(593.78,399.18),(597.58,401.35),(603.64,405.09),(610.87,407.85),(615.6,408.2)];out=[(594.6,386.6),(598.9,389.4),(603.2,392.4),(607.8,394.6),(612.4,396.4),(616.3,397.2)]
        n=32 if lv>0 else 16 if lv>=0 else 1
        if lv<0:
            for i in range(5):Q(b,[(*out[i],0),(*out[i+1],0),(*inn[i+1],P),(*inn[i],P)],'sp_stone',(0,-1,1))
        for k in range(n if lv>=0 else 0):
            f,g=k/n,(k+1)/n;z,z1=P*f,P*g;mx=lambda q,i:(out[i][0]+(inn[i][0]-out[i][0])*q,out[i][1]+(inn[i][1]-out[i][1])*q)
            for i in range(5):
                a,c,d,e=mx(f,i),mx(f,i+1),mx(g,i+1),mx(g,i);b.face([(*a,z),(*c,z),(*c,z1),(*a,z1)],'sp_stone2');b.face([(*a,z1),(*c,z1),(*d,z1),(*e,z1)],'sp_stone')
        Q(b,[(*out[0],0),(*inn[0],0),(*inn[0],P)],'sp_stone2',(-1,0,0));Q(b,[(*out[-1],0),(*inn[-1],0),(*inn[-1],P)],'sp_stone2',(1,0,0))
        for f in(.36,.72):
            j=int(f*5);g=f*5-j;o=[out[j][q]+(out[j+1][q]-out[j][q])*g for q in(0,1)];i_=[inn[j][q]+(inn[j+1][q]-inn[j][q])*g for q in(0,1)]
            for d in(-.35,.35):rail(b,[(o[0]+d,o[1],0),(i_[0]+d,i_[1],P)],.95,'steel',2,1.6)
        # deck in front of the glass hall
        dk=[wx(-99,.6),wx(-99,-3.0),(541,404),(541,399.8),(585,399.8),*inn,(615.6,407.5),wx(4.3,-5.8),wx(4.3,0),wx(0,.6)];b.fill([(*p,P) for p in dk],'sp_ter')
        for p,q in zip(dk[:3],dk[1:4]):b.face([(*p,0),(*q,0),(*q,P),(*p,P)],'sp_stone2')   # west end of the terrace, else one looks under it into the hall
        b.box(584.8,585.1,397.5,400.2,0,P+.9,'sp_stone','b');Q(b,[(585,399.8,0),(*inn[0],0),(*inn[0],P),(585,399.8,P)],'sp_stone',(0,-1,0))
        # stepped blocks with granite bowls, east edge of the stair
        for i in range(4):
            y1=408.2-i*2.8;z=6.1-i*1.35;b.box(615.35,618.6,y1-2.8,y1,0,z,'sp_stone','bn' if i==0 else 'b')
            if lv>=0:b.lathe([(.25,z),(.4,z+.06),(1.05,z+.42),(1.12,z+.48),(.98,z+.48),(0,z+.3)],'sp_stone2',20 if lv>0 else 10,617.15,y1-1.35)
    with loc(s,618.6,407.5,2.75) as b:
        WL=9.6;ZT=6.05       # sign wall, then the entrance block a little forward
        b.face([(0,0,0),(WL,0,0),(WL,0,.39),(0,0,.39)],'sp_stone');panels(b,0,WL,.39,5.29,'sp_stone',10,5,0,'sp_stone2',.008);panels(b,0,WL,5.29,ZT,'sp_stone',10,1,0,'sp_stone2',.008);b.box(0,WL,0,.35,ZT-.02,ZT,'sp_stone','ns');Q(b,[(0,.35,P),(WL,.35,P),(WL,.35,ZT),(0,.35,ZT)],'sp_stone',(0,1,0))
        b.box(-.3,0,-.02,.4,0,ZT,'sp_stone','b')
        # planter before the sign wall: low granite wall, an upper tier against the wall (清華大學陳明游泳館.jpg; green patch 618-627, 398-407 in the satellite); hedges and balls come from lay_props
        for (a,c,d,e),h in(((.05,8.7,-8.9,-3.6),.62),((.05,8.7,-3.6,-.02),1.15)):
            b.box(a,c,d,d+.35,0,h,'sp_stone','bn');b.box(c-.35,c,d+.35,e,0,h,'sp_stone','bns');Q(b,[(a,d+.35,h-.12),(c-.35,d+.35,h-.12),(c-.35,e,h-.12),(a,e,h-.12)],'sp_soil',(0,0,1));Q(b,[(a,d+.35,h-.12),(c-.35,d+.35,h-.12),(c-.35,d+.35,h),(a,d+.35,h)],'sp_stone2',(0,1,0));Q(b,[(c-.35,d+.35,h-.12),(c-.35,e,h-.12),(c-.35,e,h),(c-.35,d+.35,h)],'sp_stone2',(-1,0,0));Q(b,[(a,d,0),(a,e,0),(a,e,h),(a,d,h)],'sp_stone',(-1,0,0))
            if lv>0:
                for i in range(1,9):x=a+(c-a)*i/9;b.face([(x-.01,d-.006,0),(x+.01,d-.006,0),(x+.01,d-.006,h),(x-.01,d-.006,h)],'sp_stone2')
        x0,x1=WL,WL+8.7;o0,o1=WL+1.4,WL+5.6;y=-.5
        b.face([(x0,y,0),(o0,y,0),(o0,y,ZT+.1),(x0,y,ZT+.1)],'sp_stone');b.face([(o1,y,0),(x1,y,0),(x1,y,ZT+.1),(o1,y,ZT+.1)],'sp_stone');b.face([(o0,y,3.25),(o1,y,3.25),(o1,y,ZT+.1),(o0,y,ZT+.1)],'sp_stone')
        Q(b,[(x0,y,0),(x0,0,0),(x0,0,ZT+.1),(x0,y,ZT+.1)],'sp_stone',(-1,0,0));Q(b,[(x1,y,0),(x1,6.2,0),(x1,6.2,ZT+.1),(x1,y,ZT+.1)],'sp_stone',(1,0,0));b.box(x0,x1,y,y+.35,ZT+.08,ZT+.1,'sp_stone','bns');b.box(x1-.35,x1-.004,y+.35,6.2,0,ZT+.1,'sp_stone','b');b.box(x0+2,x1-.35,5.95,6.2,0,ZT+.1,'sp_stone','b')
        b.face([(x0,y+.35,P+.02),(x1,y+.35,P+.02),(x1,6.2,P+.02),(x0,6.2,P+.02)],'sp_ter');Q(b,[(x0,y+.35,P),(x1,y+.35,P),(x1,y+.35,ZT+.1),(x0,y+.35,ZT+.1)],'sp_stone',(0,1,0))
        for x,e in((o0,1),(o1,-1)):Q(b,[(x,y,0),(x,y+2.6,0),(x,y+2.6,3.25),(x,y,3.25)],'sp_stone2',(e,0,0))
        Q(b,[(o0,y,3.25),(o1,y,3.25),(o1,y+2.6,3.25),(o0,y+2.6,3.25)],'sp_stone2',(0,0,-1));b.box(o0,o1,y+2.6,y+2.7,0,3.25,'sp_dkglass','nb')
        if lv>=0:
            for i in range(5):x=o0+(o1-o0)*i/4;b.box(x-.05,x+.05,y+2.5,y+2.6,0,3.25,'alu_dark','nb')
            b.box(o0,o1,y+2.5,y+2.6,2.35,2.47,'alu_dark','n')
        if lv>0:
            for i in range(1,8):
                z=(ZT+.1)*i/8
                for a,c in((x0,o0),(o1,x1)) if z<3.25 else ((x0,x1),):b.face([(a,y-.008,z-.015),(c,y-.008,z-.015),(c,y-.008,z+.015),(a,y-.008,z+.015)],'sp_stone2')
            # joints, groove and lettering as in 陳明游泳館.jpg (2023): polished brass letters in 魏碑, the English line as wide as the Chinese one; the purple entrance sign of the 2019 photograph is gone
            b.box(.02,WL,-.006,0,5.55,5.59,'sp_joint','n');WB=(__import__('glob').glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/WeibeiSC-Bold.otf')+['/System/Library/Fonts/Supplemental/Songti.ttc'])[0]
            text(b,'清 华 大 学 陈 明 游 泳 馆',4.88,0,3.40,.70,'sp_brass',WB,.07,1.07);text(b,'THE CHEN MING NATATORIUM OF TSINGHUA UNIVERSITY',4.88,0,2.93,.43,'sp_brass','/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf',.05,1.0)
    # ---- low stone wing with half-round piers on the street side, open steel grid above it
    with loc(s,541,388.0,2.0) as b:
        L=50.;h=4.9;n=6;u=L/n;y1=11.8
        b.face([(0,0,0),(L,0,0),(L,0,.9),(0,0,.9)],'sp_stone2');b.face([(0,0,3.6),(L,0,3.6),(L,0,h+.5),(0,0,h+.5)],'sp_stone')
        for i in range(n):
            a=i*u;b.face([(a,0,.9),(a+1.2,0,.9),(a+1.2,0,3.6),(a,0,3.6)],'sp_stone');b.face([(a+u-1.2,0,.9),(a+u,0,.9),(a+u,0,3.6),(a+u-1.2,0,3.6)],'sp_stone')
            S=style(w=1.35,h=2.7,cols=2,rows=2,fr='alu_dark',sm='sp_stone2',lint=None,rev=.3,curt=.2);q=a+1.2
            for k in range(3):
                c=a+u/2+(k-1)*1.95;b.face([(q,0,.9),(c-.675,0,.9),(c-.675,0,3.6),(q,0,3.6)],'sp_stone');win(b,c,.9,S,'sp_stone',lv,s.rng);q=c+.675
            b.face([(q,0,.9),(a+u-1.2,0,.9),(a+u-1.2,0,3.6),(q,0,3.6)],'sp_stone')
            if lv>=0:b.lathe([(.75,0),(.75,h-.3),(0,h-.3)],'sp_stone',14 if lv>0 else 6,a,0,180,360)
        Q(b,[(0,0,0),(0,y1,0),(0,y1,h+.5),(0,0,h+.5)],'sp_stone',(-1,0,0));Q(b,[(L,0,0),(L-6.5,y1-2,0),(L-6.5,y1-2,h+.5),(L,0,h+.5)],'sp_stone',(1,1,0));b.fill([(0,0,h+.5),(L,0,h+.5),(L-6.5,y1-2,h+.5),(L-6.5,y1,h+.5),(0,y1,h+.5)],'sp_ter')
        b.box(-9.5,-6.5,-1,5.5,0,5.6,'sp_stone','b');b.box(-7.5,0,7.5,14.5,0,5.6,'sp_stone','b');b.box(-6.5,0,.8,7.4,4.2,4.7,'sp_louv')       # west pylons and entrance recess
        if lv>=0:
            b.lathe([(1.0,0),(1.0,5.4)],'sp_louv',10,0,0,180,270) if 0 else None
            Z=7.9
            for i in range(6):y=1.6+i*1.95;b.box(4,L-6.7,y-.12,y+.12,Z,Z+.3,'sp_louv')
            for i in range(4):
                x=4.2+i*(L-11.2)/3;b.box(x-.15,x+.15,1.2,11.6,Z-.32,Z,'sp_louv')
                for y in(1.7,11.2):bar(b,(x,y,h+.5),(x,y,Z-.3),.13,'sp_louv')
            if lv>0:
                for i in range(56):x=4.6+i*(L-12)/55;b.box(x-.03,x+.03,1.5,11.4,Z+.3,Z+.38,'alu_grey')
# ================================================================== 北体育馆
def beitu(s):
    lv=LV;T=4.6;SO=14.6;rg=s.rng
    with loc(s,742.5,440.4,2.6) as b:
        Xw,Ys,Yn=46.,-25.4,22.
        # ---- roof slab and barrel
        b.box(-51.7,51.7,-27,27,SO,SO+.65,'sp_soff','t');b.box(-51.75,51.75,-27.05,27.05,SO+.45,SO+.72,'alu_grey','t');b.face([(-51.75,-27.05,SO+.72),(51.75,-27.05,SO+.72),(51.75,27.05,SO+.72),(-51.75,27.05,SO+.72)],'roof_mid')
        if lv>0:
            for i in range(-12,13):b.box(i*4.2-.02,i*4.2+.02,-27,27,SO-.012,SO,'sp_dark','tns')
            for y in(-24.5,24.5):b.box(-51.7,51.7,y-.02,y+.02,SO-.012,SO,'sp_dark','twe')
        ya,yb=-19.7,24.7;rise=3.4;z0=SO+1.1;c=(ya+yb)/2;hw=(yb-ya)/2;Rr=(hw*hw+rise*rise)/(2*rise);Z=lambda y:z0+math.sqrt(Rr*Rr-(y-c)**2)-(Rr-rise);na=20 if lv>=0 else 6
        for x0,x1,d,m in((-42.5,42.5,.45,'sp_alu'),(-47.6,-42.5,0,'sp_alu'),(42.5,49,0,'sp_alu')):
            Y=[ya+(yb-ya)*i/na for i in range(na+1)]
            for y,y1 in zip(Y,Y[1:]):
                b.face([(x0,y,Z(y)+d),(x1,y,Z(y)+d),(x1,y1,Z(y1)+d),(x0,y1,Z(y1)+d)],m,None,True)
                for x,e in((x0,-1),(x1,1)):Q(b,[(x,y,SO+.7),(x,y1,SO+.7),(x,y1,Z(y1)+d),(x,y,Z(y)+d)],'sp_nwhite',(e,0,0))
            for y,e in((ya,-1),(yb,1)):Q(b,[(x0,y,SO+.7),(x1,y,SO+.7),(x1,y,z0+d),(x0,y,z0+d)],'sp_nwhite',(0,e,0))
            if lv>0 and d:
                for i in range(1,57):
                    x=x0+(x1-x0)*i/57
                    for y,y1 in zip(Y,Y[1:]):Q(b,[(x-.03,y,Z(y)+d+.05),(x+.03,y,Z(y)+d+.05),(x+.03,y1,Z(y1)+d+.05),(x-.03,y1,Z(y1)+d+.05)],'sp_metal2',(0,0,1))
                    for y,e in((ya,-1),(yb,1)):Q(b,[(x-.03,y,Z(y)+d),(x+.03,y,Z(y)+d),(x+.03,y,Z(y)+d+.05),(x-.03,y,Z(y)+d+.05)],'sp_metal2',(0,e,0))
        if lv>=0:
            for a,e,k in((-45.0,-9,19),(45.8,-2,14)):
                for i in range(k):y=e+i*1.15;b.box(a-1.9,a+1.9,y-.2,y+.2,Z(y)-.05,Z(y)+.3,'alu_grey','b')
        # ---- the screened facade: concrete posts, dark glass, timber boxes in five tiers
        def facade(L,nb,m0,strip=None,z0=0.):
            bw=(L-m0[0]-m0[1])/nb;pw=1.25;q=0;zt=13.7;zb=.5+z0;TM=('sp_w1','sp_w2','sp_w3','sp_w1','sp_w1')
            def conc(a,c,z=0,z1=SO):
                if c-a>.01:
                    b.face([(a,0,z),(c,0,z),(c,0,z1),(a,0,z1)],'sp_np')
                    if lv>0:
                        for h in(2.9,5.8,8.7,11.6):
                            if z<h<z1:b.face([(a,-.008,h-.015),(c,-.008,h-.015),(c,-.008,h+.015),(a,-.008,h+.015)],'sp_np2')
                        k=round((c-a)/2.3)
                        for i in range(1,k):x=a+(c-a)*i/k;b.face([(x-.015,-.009,z),(x+.015,-.009,z),(x+.015,-.009,z1),(x-.015,-.009,z1)],'sp_np2')
            if strip:
                a,c=strip;conc(0,a);b.face([(a,.12,z0),(c,.12,z0),(c,.12,zt-.7),(a,.12,zt-.7)],'glass_blue');conc(a,c,zt-.7);q=c
                for x,e in((a,1),(c,-1)):Q(b,[(x,0,z0),(x,.12,z0),(x,.12,zt-.7),(x,0,zt-.7)],'alu_dark',(e,0,0))
                if lv>=0:
                    for i in range(9):z=z0+2.5+i*1.2;b.box(a,c,.0,.12,z-.05,z+.05,'alu_dark','nwe') if z<zt-.7 else None
                    for x in(a+.05,c-.05,(a+c)/2):b.box(x-.05,x+.05,.0,.12,z0,zt-.7 if x!=(a+c)/2 else z0+2.5,'alu_dark','nb')
            for i in range(nb):
                a,c=m0[0]+i*bw+pw/2,m0[0]+(i+1)*bw-pw/2;conc(q,a);conc(a,c,zt);conc(a,c,0,zb) if zb>0 else None;q=c
                b.face([(a,.35,zb),(c,.35,zb),(c,.35,zt),(a,.35,zt)],'sp_dkglass')
                for x,e in((a,1),(c,-1)):Q(b,[(x,0,zb),(x,.35,zb),(x,.35,zt),(x,0,zt)],'sp_np2',(e,0,0))
                Q(b,[(a,0,zt),(c,0,zt),(c,.35,zt),(a,.35,zt)],'sp_np2',(0,0,-1));Q(b,[(a,0,zb),(c,0,zb),(c,.35,zb),(a,.35,zb)],'sp_np2',(0,0,1))
                if lv>0:
                    for k in range(1,6):x=a+(c-a)*k/6;b.box(x-.035,x+.035,.25,.35,zb,zt,'alu_dark','nbt')
                    for z in(zb+1.4,zb+2.6,zt-1.1):b.box(a,c,.25,.35,z-.035,z+.035,'alu_dark','nwe')
                x0,x1=a+.55,c-.02;h0,h1=3.5+z0,12.6;nt=5;t=(h1-h0)/nt
                b.box(x0+.03,x1-.03,-.42,.3,h0+.02,h1-.02,'alu_dark')
                for j in range(nt if lv>=0 else 1):
                    a0,a1=(h0+t*j+.06,h0+t*(j+1)-.06) if lv>=0 else (h0,h1);x=x0
                    while x<x1-.02:
                        w=rg.choice((.2,.2,.2,.38,.55)) if lv>0 else (.9 if lv==0 else 99);w=min(w,x1-x);b.face([(x,-.45,a0),(x+w,-.45,a0),(x+w,-.45,a1),(x,-.45,a1)],rg.choice(TM));x+=w
                    for x,e in((x0,-1),(x1,1)):Q(b,[(x,-.45,a0),(x,.3,a0),(x,.3,a1),(x,-.45,a1)],rg.choice(TM[:3]),(e,0,0))
            conc(q,L)
        with b.at(Xw,Yn,0,180):facade(2*Xw,12,(10.6,1.2),(7.4,9.2))
        with b.at(Xw,Ys,0,90):facade(Yn-Ys,6,(5.2,3.4))
        with b.at(-Xw,Yn,0,-90):facade(Yn-Ys,6,(3.4,5.2))
        # low concrete frame, ramp walls and light well edge before the north side
        for i in range(9):x=24-i*7.4;b.box(x-.3,x+.3,27.2,27.8,0,3.5,'sp_np','bt')
        b.box(-36,25,22,28,3.5,4.4,'sp_np');b.box(-36,24,28.4,28.7,0,1.1,'sp_np','b');b.box(4,16,23.6,27,0,2.4,'sp_dark','b');b.box(27,35,27.5,27.9,0,1.3,'sp_np','b')
        # ---- south side above the terrace
        def wallS(x0,x1,z0,z1,y=Ys,nx=None):panels(b,x0,x1,z0,z1,'sp_nwhite',nx or max(1,round((x1-x0)/2.4)),max(1,round((z1-z0)/3.4)),y,'sp_np')
        wallS(38,Xw,0,SO,nx=2);b.face([(36.2,Ys+.1,T),(38,Ys+.1,T),(38,Ys+.1,SO),(36.2,Ys+.1,SO)],'glass_blue')
        if lv>=0:
            for z in(T+2.6,T+5.2,T+7.8):b.box(36.2,38,Ys-.02,Ys+.1,z-.05,z+.05,'alu_dark','nwe')
        wallS(24.4,36.2,T,SO);wallS(14.5,24.4,T+2.7,SO);b.face([(14.5,Ys+.15,T),(24.4,Ys+.15,T),(24.4,Ys+.15,T+2.7),(14.5,Ys+.15,T+2.7)],'sp_dkglass');Q(b,[(14.5,Ys,T+2.7),(24.4,Ys,T+2.7),(24.4,Ys+.15,T+2.7),(14.5,Ys+.15,T+2.7)],'sp_np2',(0,0,-1))
        for i in range(5):x=14.5+i*1.9;b.box(x-.05,x+.05,Ys+.02,Ys+.15,T,T+2.7,'alu_dark','nbt')
        for i in range(12 if lv>0 else 0):b.box(21.4,24.3,Ys-.03,Ys+.1,T+.15+i*.21,T+.25+i*.21,'alu_dark','n')
        x0,x1,yr=-30.,14.5,Ys+5.6;b.box(x0,x1,Ys-.02,Ys+.5,T+4.7,T+6.4,'sp_nwhite','we')     # white band
        if lv>0:
            for i in range(1,18):x=x0+(x1-x0)*i/18;b.box(x-.015,x+.015,Ys-.03,Ys-.02,T+4.7,T+6.4,'sp_np','nbt')
        b.face([(x0,yr,T),(x1,yr,T),(x1,yr,T+4.7),(x0,yr,T+4.7)],'glass_green');Q(b,[(x0,Ys,T+4.7),(x1,Ys,T+4.7),(x1,yr,T+4.7),(x0,yr,T+4.7)],'sp_dark',(0,0,-1));Q(b,[(x0,Ys+.5,T+5.4),(x1,Ys+.5,T+5.4),(x1,yr,T+5.4),(x0,yr,T+5.4)],'sp_np2',(0,0,1));b.face([(x0,yr,T+5.4),(x1,yr,T+5.4),(x1,yr,SO),(x0,yr,SO)],'sp_dkglass')
        for x,e in((x0,1),(x1,-1)):Q(b,[(x,Ys,T),(x,yr,T),(x,yr,SO),(x,Ys,SO)],'sp_nwhite',(e,0,0))
        nf=27 if lv>=0 else 9
        for i in range(nf):
            x=x0+.6+(x1-x0-1.2)*i/(nf-1);b.box(x-.07,x+.07,yr-.65,yr,T,T+4.1,'alu_dark','nb')
            if lv>0:b.box(x,x+1.6,yr-.08,yr,T+1.35,T+1.45,'alu_dark','nwe') if i<nf-1 else None
        rail(b,[(x0,Ys+.25,T+6.4),(x1,Ys+.25,T+6.4)],.5,'steel',2,2.5)
        wallS(-Xw,x0,0,SO);b.box(-36,-31.4,Ys-.03,Ys,T,T+3,'ink','nb');b.face([(x0,Ys,0),(Xw-8,Ys,0),(Xw-8,Ys,T),(x0,Ys,T)],'sp_np')
        # climbing wall: folded planes, coloured holds, white head frame
        cx=[25.0,27.9,31.6,35.6];ZZ=[T,T+3.0,T+5.4,T+8.0,T+11.1];Y3=[[.6,1.0,.7,.5],[1.0,1.5,1.0,.7],[1.2,2.4,1.5,.8],[1.7,2.7,1.5,1.5],[2.0,2.6,1.95,1.95]];cl=('sp_cl1','sp_cl2','sp_cl3','sp_cl1');P3=lambda i,j:(cx[i],Ys-Y3[j][i],ZZ[j])
        for j in range(4):
            for i in range(3):
                a,q,d,e=P3(i,j),P3(i+1,j),P3(i+1,j+1),P3(i,j+1);k=(i*2+j*3)
                for t in((a,q,d),(a,d,e)) if (i+j)%2 else ((a,q,e),(q,d,e)):b.face(t,cl[(k+(t[1]==d))%4] if i<2 else 'sp_cl3')
            for i,e in((0,-1),(3,1)):a,d=P3(i,j),P3(i,j+1);Q(b,[(a[0],Ys,a[2]),a,d,(d[0],Ys,d[2])],'sp_cl1',(e,0,0))
        Q(b,[P3(i,4) for i in range(4)]+[(cx[3],Ys,ZZ[4]),(cx[0],Ys,ZZ[4])],'sp_cl2',(0,0,1))
        Q(b,[(cx[0],Ys,15.2),(cx[3],Ys,15.2),(cx[3],Ys,ZZ[4]),(cx[0],Ys,ZZ[4])],'sp_cl2',(0,1,0))
        for i in range(3):bar(b,(cx[i],P3(i,4)[1]-.25,ZZ[4]+.45),(cx[i+1],P3(i+1,4)[1]-.25,ZZ[4]+.45),.08,'white')
        for i in range(4):bar(b,(cx[i],P3(i,4)[1]-.25,ZZ[4]+.45),(cx[i],Ys,ZZ[4]),.06,'white')
        if lv>0:
            def hold(x,z,r,m):
                i=max(k for k in range(3) if cx[k]<=x);j=max(k for k in range(4) if ZZ[k]<=z);u=(x-cx[i])/(cx[i+1]-cx[i]);v=(z-ZZ[j])/(ZZ[j+1]-ZZ[j])
                if (i+j)%2:y=Y3[j][i]*(1-u)+Y3[j][i+1]*(u-v)+Y3[j+1][i+1]*v if u>v else Y3[j][i]*(1-v)+Y3[j+1][i+1]*u+Y3[j+1][i]*(v-u)
                else:y=Y3[j][i]*(1-u-v)+Y3[j][i+1]*u+Y3[j+1][i]*v if u+v<1 else Y3[j+1][i+1]*(u+v-1)+Y3[j][i+1]*(1-v)+Y3[j+1][i]*(1-u)
                y=Ys-y;k=6 if r>.2 else 5;t=rg.random()*6;R=[(x+r*rg.uniform(.7,1.25)*math.cos(t+6.283*q/k),y,z+r*rg.uniform(.6,1.)*math.sin(t+6.283*q/k)) for q in range(k)];h=(x,y-r*.55,z)
                for q in range(k):b.face([R[q],R[(q+1)%k],h],m,None,True)
            for _ in range(190 if lv>1 else 110):
                x,z=rg.uniform(25.3,35.3),rg.uniform(T+.3,ZZ[4]-.2);m='sp_h1' if x<27.9 else 'sp_h3' if x<31.6 else 'sp_h2';hold(x,z,rg.uniform(.06,.13),m)
            for x,z,r,m in((25.5,T+1.2,.34,'sp_h5'),(26.0,T+3.4,.32,'sp_h1'),(27.4,T+1.9,.3,'sp_h7'),(28.5,T+1.7,.34,'sp_h6'),(29.5,T+1.2,.42,'sp_h2'),(30.8,T+1.8,.45,'sp_h4'),(30.4,T+3.4,.46,'sp_h4'),(32.8,T+1.7,.4,'sp_h6'),(34.4,T+.7,.55,'sp_h2'),(35.3,T+1.6,.36,'sp_h5'),(27.0,T+1.5,.22,'ink'),(27.8,T+2.4,.24,'ink')):hold(x,z,r,m)
        # ---- terraces: along the hall, and round the rink
        def terr(x0,x1,y0,y1,sk=''):
            b.box(x0,x1,y0,y1,0,T,'sp_ter',sk+'b')
            if lv>0:
                for i in range(1,int((y1-y0)/1.8)):y=y0+i*1.8;b.box(x0,x1,y-.012,y+.012,T,T+.006,'sp_np2','bnsew')
                for i in range(1,int((x1-x0)/1.8)):x=x0+i*1.8;b.box(x-.012,x+.012,y0,y1,T,T+.0065,'sp_np2','bnsew')
        terr(-51.5,-Xw,-41,-20.5);terr(Xw,51.5,-43,-20.5);b.face([(-51.5,-20.5,0),(-59,-20.5,0),(-59,-20.5,T),(-51.5,-20.5,T)],'sp_ter');terr(-Xw,Xw,-43,Ys,'n');b.face([(x0,Ys,T),(x1,Ys,T),(x1,yr,T),(x0,yr,T)],'sp_ter');terr(-100.5,-51.5,-41,-20.5,'n');terr(-104.6,-100.5,-26.1,-20.5,'ne');terr(-104.6,-59,-20.5,26.5,'s')
        if lv>=0:
            b.box(-20,40,-35.2,-34.2,T,T+.011,'sp_ter2','b')
            for x0,x1,y in((-51.5,51.5,-42.9),(-100.5,-62,-40.9)):b.box(x0,x1,y,y+.25,T,T+.35,'sp_nwhite');rail(b,[(x0,y+.12,T+.35),(x1,y+.12,T+.35)],.75,'steel',3,2.2)
            b.box(-59.3,-59,-20.5,26.5,T,T+1.0,'sp_nwhite','b');b.box(-104.6,-104.3,-20,26.5,T,T+1.0,'sp_nwhite','b')
        steps(b,-61.5,-52,-53,-41,0,T,'sp_ter','sp_np');b.box(-62,-61.5,-53,-41,0,T+.9,'sp_nwhite','b');b.box(-100.5,-62,-44.6,-41,0,2.3,'sp_nwhite','bn');b.box(-100.1,-62.4,-44.2,-41,2.3,2.75,'sp_hedge','bn')
        if lv>=0:       # planters shaped like boats, timber blocks, concrete ledges
            for px,py in((1105,752),(1167,748),(1285,740),(1410,735),(1087,795),(1148,790),(1285,785),(1412,780)):
                x=(px-1025)/10;y=-(py-396)/10-.4;b.prism([(x-1.7,y-.6),(x-.9,y-.9),(x+.9,y-.9),(x+1.7,y-.6),(x+1.7,y+.6),(x+.9,y+.9),(x-.9,y+.9),(x-1.7,y+.6)],T,T+.6,'sp_nwhite');b.prism([(x-1.4,y-.45),(x+1.4,y-.45),(x+1.4,y+.45),(x-1.4,y+.45)],T+.6,T+.85,'sp_hedge')
            for x,y in((8,-33),(-8,-31.5),(-14,-34),(-24,-32)):
                b0=[(x-1.7,y-.9),(x+1.7,y-.9),(x+1.7,y+.9),(x-1.7,y+.9)];t0=[(x-1.1,y-.75),(x+1.1,y-.75),(x+1.1,y+.75),(x-1.1,y+.75)]
                for i in range(4):j=(i+1)%4;b.face([(*b0[i],T),(*b0[j],T),(*t0[j],T+.55),(*t0[i],T+.55)],'sp_deckw')
                b.face([(*p,T+.55) for p in t0],'sp_deckw')
                if lv>0:
                    for i in range(1,12):u=x-1.1+2.2*i/12;b.box(u-.012,u+.012,y-.74,y+.74,T+.55,T+.553,'ink','bnsew')
            for x0,x1,y in((12,20,-29.5),(-4,3,-28.5),(24,33,-36)):b.xz([(x0,T),(x1,T),(x1-1.6,T+.55),(x0+.0,T+.55)],y,y+.9,'sp_nwhite')
    # ---- roller rink under the ten-pointed tent
    with loc(s,662.0,430.8,2.6) as b:
        n=48 if lv>0 else 24;a0,b0=17.6,23.2;zc=T+11.;E=lambda k,o,z:((a0+o)*math.cos(2*math.pi*k/n),(b0+o)*math.sin(2*math.pi*k/n),z)
        b.fill([E(k,3.3,T+.02) for k in range(n)],'sp_np2');b.fill([E(k,0,T+.05) for k in range(n)],'sp_rink')
        if lv>=0:
            for k in range(n):
                for (o,z,o1,z1,m) in((0,T+.05,0,T+.28,'yellow'),(0,T+.28,0,T+1.15,'white'),(0,T+1.15,.12,T+1.18,'blue')):Q(b,[E(k,o,z),E(k+1,o,z),E(k+1,o1,z1),E(k,o1,z1)],m,(-math.cos(2*math.pi*k/n),-math.sin(2*math.pi*k/n),.3))
                Q(b,[E(k,.12,T),E(k+1,.12,T),E(k+1,.12,T+1.18),E(k,.12,T+1.18)],'white',(math.cos(2*math.pi*k/n),math.sin(2*math.pi*k/n),0));bar(b,E(k,.06,T+1.15),E(k,.06,T+2.6),.025,'steel')
            if lv>0:
                for r,w in((5.6,.08),):
                    for k in range(24):p,q=[(r*math.cos(2*math.pi*j/24),r*math.sin(2*math.pi*j/24)) for j in(k,k+1)];b.face([(p[0]*(1+w/max(r,.3)),p[1]*(1+w/max(r,.3)),T+.06),(q[0]*(1+w/max(r,.3)),q[1]*(1+w/max(r,.3)),T+.06),(*q,T+.06),(*p,T+.06)],'sp_rinkred')
                for x,w in((-2.5,'T'),(0,'H'),(2.5,'U')):
                    R_={'T':((-1,1,.55,1),(-.25,.25,-1,.55)),'H':((-1,-.45,-1,1),(.45,1,-1,1),(-.45,.45,-.22,.25)),'U':((-1,-.45,-1,1),(.45,1,-1,1),(-.45,.45,-1,-.5))}[w]
                    for p,q,u,v in R_:Q(b,[(-1.35*(x+i),2.2-1.5*j,T+.066) for i,j in((p,u),(q,u),(q,v),(p,v))],'sp_rinkred',(0,0,1))
                b.box(-17,17,-6,-5.75,T+.05,T+.062,'sp_rinkred','bnsew');b.box(-17,17,5.75,6,T+.05,T+.062,'sp_rinkred','bnsew')
        tips=[(654.5,455.5),(668.5,455.5),(678,447),(683.2,431.5),(680.5,416),(670.5,407),(656.5,406),(646.2,415.5),(643.8,430),(645,444.2)];A=math.radians(-2.6)
        tp=[((x-662)*math.cos(A)-(y-430.8)*math.sin(A),(x-662)*math.sin(A)+(y-430.8)*math.cos(A)) for x,y in tips][::-1];zt=T+5.4;nr,ns=((8,6) if lv>0 else (5,4) if lv>=0 else (2,2))
        for i in range(10):
            p,q=tp[i],tp[(i+1)%10]
            def M(f,g):      # f 0 centre .. 1 edge, g 0..1 between two ridges: hangs between the ridges, scalloped edge
                e=4*g*(1-g);r=f*(1-.13*e*f);x,y=(p[0]*(1-g)+q[0]*g)*r,(p[1]*(1-g)+q[1]*g)*r;return (x,y,zt+(zc-zt)*(1-f)**1.35-.9*e*f*(1-f)*2+.35*e*f*f)
            for j in range(nr):
                for k in range(ns):
                    f,f1,g,g1=j/nr,(j+1)/nr,k/ns,(k+1)/ns;L4=[M(f,g),M(f1,g),M(f1,g1),M(f,g1)];L4=L4[1:] if j==0 else L4
                    Q(b,L4,'membrane',(0,0,1),True);Q(b,[(x,y,z-.07) for x,y,z in L4],'sp_memb',(0,0,-1),True)
            for k in range(ns):u,v=M(1,k/ns),M(1,(k+1)/ns);Q(b,[(*u[:2],u[2]-.07),(*v[:2],v[2]-.07),v,u],'membrane',(u[0]+v[0],u[1]+v[1],0))   # hem
            r=1.0
            if lv>=0:
                for j in range(nr):u,v=j/nr,(j+1)/nr;f=lambda t:(p[0]*t,p[1]*t,zt+(zc-zt)*(1-t)**1.35+.06);bar(b,f(u),f(v),.05,'steel')
            d=math.hypot(*p);ux,uy=p[0]/d,p[1]/d;foot=(p[0]-ux*.6,p[1]-uy*.6,T);b.tube(foot,(p[0]+ux*.35,p[1]+uy*.35,zt+.25),.2,'white',8 if lv>=0 else 4,.11);bar(b,(p[0]-ux*.1,p[1]-uy*.1,zt),(p[0]+ux*.36,p[1]+uy*.36,zt+.12),.04,'steel')   # corner plate on the mast
            if lv>0:bar(b,(p[0]+ux*.3,p[1]+uy*.3,zt+.1),(p[0]+ux*1.8,p[1]+uy*1.8,T),.018,'steel');b.lathe([(0,T+2.55),(.55,T+2.55),(.62,T+2.6),(0,T+2.62)],'white',8,p[0]-ux*.2,p[1]-uy*.2)
        b.lathe([(.35,zc-.3),(.35,zc+.25),(0,zc+.7)],'steel',8)
# ================================================================== sheds
def hall_white(s):
    """white sheet hall in the wood north of 北体育馆 (roof seen on the satellite picture only)"""
    with loc(s,734.6,502.9,2.6) as b:
        x,y,h,r=15.3,7.3,3.8,1.7;b.box(-x,x,-y,y,0,h,'render_white','bt')
        for e in(-1,1):
            Q(b,[(-x-.3,e*(y+.4),h-.1),(x+.3,e*(y+.4),h-.1),(x+.3,0,h+r),(-x-.3,0,h+r)],'alu_white',(0,e,2));Q(b,[(e*x,-y,h),(e*x,y,h),(e*x,0,h+r-.1)],'render_white',(e,0,0));Q(b,[(-x-.3,e*(y+.4),h-.35),(x+.3,e*(y+.4),h-.35),(x+.3,e*(y+.4),h-.1),(-x-.3,e*(y+.4),h-.1)],'alu_grey',(0,e,0))
        b.box(-x-.3,x+.3,-.15,.15,h+r-.05,h+r+.06,'alu_grey','b')
        for e in(-1,1):         # underside of the roof and its verges
            Q(b,[(-x-.3,e*(y+.4),h-.35),(x+.3,e*(y+.4),h-.35),(x+.3,0,h+r-.25),(-x-.3,0,h+r-.25)],'alu_white',(0,-e,-2))
            for u in(-x-.3,x+.3):Q(b,[(u,e*(y+.4),h-.35),(u,0,h+r-.25),(u,0,h+r),(u,e*(y+.4),h-.1)],'alu_white',(u,0,0))
        for i in range(6):
            for e in(0,180):
                with b.at(0,0,0,e):c=-12.5+i*5;b.box(c-1,c+1,-y-.03,-y,1.4,2.7,'glass','nb');b.box(c-1.06,c+1.06,-y-.08,-y,1.3,1.4,'alu_white','n')
        with b.at(x,0,0,90):b.box(-1.5,1.5,-.05,0,0,2.7,'alu_grey','nb')
def kiosk(s):
    with loc(s,766.8,600.2,2.8) as b:
        x,y,h=7.3,1.9,2.9;b.box(-x,x,-y,y,0,h,'alu_white','bt');b.box(-x-.3,x+.3,-y-.6,y+.3,h,h+.25,'white')
        for i in range(6):c=-6+i*2.4;b.box(c-1.05,c+1.05,-y-.03,-y,.1 if i in(2,3) else .9,2.4,'glass_b','n');b.box(c-1.1,c-1.03,-y-.07,-y,.1,2.45,'alu_dark','n')
        b.box(-3.2,3.2,-y-.62,-y-.6,h-.05,h+.6,'sp_purple')
        if LV>0:text(b,'无障碍服务亭',0,-y-.62,h+.08,.44,'white','/System/Library/Fonts/STHeiti Medium.ttc',.03)
import b_gym                                                         # 综合体育馆 rebuilt from photos
SPEC={83799756:b_gym.gym,79699801:natat,1128216279:beitu,80716194:sheh,1341534350:estand,84832395:dongqu,1341534349:wstand,1115143047:hall_white,1150459878:kiosk}
def extra():
    """white concrete pergola between the west stand and the gymnasium (satellite 600-624, 115-134; photo from the west stand)"""
    b=B('sports_pergola');a=math.radians(2.5)
    with b.at(600,115.4,0,1.5):
        z=4.4
        for y in(0,6.3,12.5):b.box(0,24,y-.25,y+.25,z-.75,z,'white')
        for x in(0.3,5.6,11.7,17.7,23.7):
            b.box(x-.22,x+.22,.25,12.25,z-.65,z-.06,'white')
            for y in(0,6.3,12.5):b.box(x-.25,x+.25,y-.25,y+.25,0,z-.75,'white','bt')
        for y in(18.6,):b.box(0,5.8,y-.25,y+.25,z-.75,z,'white')
        for x in(.3,5.6):b.box(x-.22,x+.22,12.75,18.35,z-.65,z-.06,'white');b.box(x-.25,x+.25,18.35,18.85,0,z-.75,'white','bt')
    return [b.build(),runner_garden(),court_fences()]
FEN=[('sp_fblk',[(500.9,721.7),(500.2,789.9),(632.0,797.4),(636.4,710.6),(628,708.5),(508.7,704.0),(507.7,721.95),(500.9,721.7)]),('sp_fblk',[(508.5,723.5),(635.3,731.2)]),('sp_fblk',[(500.6,755.6),(634,761.5)]),('sp_fblk',[(500.5,761.4),(633.6,767.0)]),
     ('sp_fgrn',[(508.4,623.9),(507.9,690.8),(636.4,696.0),(636.9,683.8),(633.7,683.6),(633.8,678.2),(588.0,674.3),(588.3,662.2),(571.2,661.4),(572.8,627.3),(508.4,623.9)]),('sp_fgrn',[(646.2,713.2),(641.9,739.8),(641.3,781.8),(663.8,782.3),(664.1,774.1),(683.4,751.3),(685.5,715.3),(646.2,713.2)])]
def court_fences():
    """4 m chain-link fences on a concrete kerb round the ball courts east of 学堂路 (2021年清華大學女生節.jpg looks along the lane y 697 between two of them; 女生節條幅5.jpg; lines and post shadows in the satellite picture)"""
    if LV<0:return None
    b=B('sports_court_fences');H_=4.0;K=.25
    for m,P_ in FEN:
        for p,q in zip(P_,P_[1:]):
            L=math.dist(p,q)
            with edge(b,p,q):
                b.box(0,L,-.12,.12,0,K,'sp_conc','b');n=max(1,round(L/3.0));u=L/n
                for i in range(n+1):
                    x=min(max(u*i,.05),L-.05);b.box(x-.04,x+.04,-.04,.04,K,H_,m,'b')
                for z in(K+.12,1.5,2.7,H_-.05):b.box(0,L,-.025,.025,z-.025,z+.025,m,'ew')
                if LV>1:                                              # wires: wider mesh than the real 6 cm
                    d=.24;h=H_-.2-K;t=.006;k=int((L+h)/d)
                    for j in range(1,k):
                        a=j*d-h
                        for s_ in(1,-1):
                            x0,z0,x1,z1=a,0,a+h,h
                            if x0<0:z0=-x0;x0=0
                            if x1>L:z1-=x1-L;x1=L
                            if z1-z0<.05:continue
                            z0,z1=(K+.1+z0,K+.1+z1) if s_>0 else (K+.1+h-z0,K+.1+h-z1);b.face([(x0-t,-.004*s_,z0),(x0+t,-.004*s_,z0),(x1+t,-.004*s_,z1),(x1-t,-.004*s_,z1)],m)
    return b.build()
RG=(546.2,219.5,1.2)                                                 # centre and turn of the rose garden in front of the east field's stand (satellite x 522-571, y 211-228)
RGZ=[(-24.5,.50),(-20.2,.50),(-17.4,1.25),(5.5,1.25),(8.0,.80),(15.5,.80),(17.5,.35),(24.5,.30)]   # level of the beds along the axis: up from the road, down to the stand (seen)
def runner_garden():
    """raised rose garden with the runner on its pillar (ref/ground/Gymnasium_of_Tsinghua_University.JPG from the road, 東操.jpg from inside): stone wall and coping, axis path with three flights, beds; plants and statue come from lay_props"""
    b=B('sports_runner_garden');Y=8.6;w=1.0
    with b.at(RG[0],RG[1],0,RG[2]):
        for (x0,z0),(x1,z1) in zip(RGZ,RGZ[1:]):
            for sg in(-1,1):
                a,c=sorted((sg*w,sg*(Y-.3)));b.face([(x0,a,z0),(x1,a,z1),(x1,c,z1),(x0,c,z0)],'soil')
                Q(b,[(x0,sg*Y,0),(x1,sg*Y,0),(x1,sg*Y,z1),(x0,sg*Y,z0)],'sp_conc',(0,sg,0));a,c=sorted((sg*(Y-.32),sg*(Y+.05)));b.face([(x0,a,z0+.08),(x1,a,z1+.08),(x1,c,z1+.08),(x0,c,z0+.08)],'sp_step')
                Q(b,[(x0,sg*(Y+.05),z0-.02),(x1,sg*(Y+.05),z1-.02),(x1,sg*(Y+.05),z1+.08),(x0,sg*(Y+.05),z0+.08)],'sp_step',(0,sg,0));Q(b,[(x0,sg*(Y-.32),z0),(x1,sg*(Y-.32),z1),(x1,sg*(Y-.32),z1+.08),(x0,sg*(Y-.32),z0+.08)],'sp_step',(0,-sg,0))
                if LV>=0:                                         # low dark kerb along the path
                    a=sg*(w+.0);Q(b,[(x0,a,z0-.2),(x1,a,z1-.2),(x1,a,z1+.1),(x0,a,z0+.1)],'sp_dark',(0,-sg,0));p,q=sorted((a,a+sg*.12));b.face([(x0,p,z0+.1),(x1,p,z1+.1),(x1,q,z1+.1),(x0,q,z0+.1)],'sp_dark');Q(b,[(x0,a+sg*.12,z0),(x1,a+sg*.12,z1),(x1,a+sg*.12,z1+.1),(x0,a+sg*.12,z0+.1)],'sp_dark',(0,sg,0))
        for x,e,z in((-24.5,-1,.5),(24.5,1,.30)):
            for sg in(-1,1):
                a,c=sorted((sg*w,sg*(Y+.05)));Q(b,[(x,a,0),(x,c,0),(x,c,z),(x,a,z)],'sp_conc',(e,0,0));b.box(*sorted((x+e*.06,x-e*.32)),a,c,z-.02,z+.08,'sp_step','')
                if LV>0:
                    for k in range(1,8):y=a+(c-a)*k/8;b.face([p for p in ([(x+e*.004,y-.008,0),(x+e*.004,y+.008,0),(x+e*.004,y+.008,z-.02),(x+e*.004,y-.008,z-.02)][::e])],'sp_c4')
        def flat(x0,x1,z):b.face([(x0,-w,z),(x1,-w,z),(x1,w,z),(x0,w,z)],'sp_step')
        def flight(x0,x1,z0,z1,n):
            """n risers from z0 to z1"""
            for i in range(n):
                a,c=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;up=z1>z0;z=z0+(z1-z0)*(i+(1 if up else 0))/n;zn=z0+(z1-z0)*(i+(0 if up else 1))/n;flat(a,c,z);x=a if up else c;Q(b,[(x,-w,zn),(x,w,zn),(x,w,z),(x,-w,z)],'sp_step',(-1 if up else 1,0,0))
        flight(-24.9,-24.1,0,.40,2);flat(-24.1,-20.2,.40);flight(-20.2,-17.4,.40,1.15,5);flat(-17.4,5.5,1.15);flight(5.5,8.0,1.15,.70,3);flat(8.0,15.5,.70);flight(15.5,17.5,.70,.25,3);flat(17.5,24.4,.25);flight(24.4,24.9,.25,0,1)
        for y,e in((-w,-1),(w,1)):Q(b,[(-24.9,y,0),(-24.5,y,0),(-24.5,y,.2),(-24.9,y,.2)],'sp_step',(0,e,0));Q(b,[(24.5,y,0),(24.9,y,0),(24.9,y,.25),(24.5,y,.25)],'sp_step',(0,e,0))
        b.box(-1.7,1.7,-1.7,1.7,1.2,1.30,'sp_step','b')
    return b.build()
build=zone(SPEC,extra)
