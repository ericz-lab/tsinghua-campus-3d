"""玉树园餐厅 (OSM 226936600) and 芝兰园餐厅 (226936599): twins between the slabs 紫18/19 and 紫21/22.  Facts, photo list and what is inferred: research/b_zhilan_yushu.md.
One local frame for both, solved from 10 photos (cameras in the research file): origin P = outer corner of the tip column of the white frame, on the terrace; u east along the south beam, v north, z up from the terrace
(terrace .5 m above the ground).  Seen: whole west side, tip, tube, stair, pergola, louvred south-west side.  East, north and the rear wing: outline from the satellite, walls inferred."""
from zkit import *
def hx(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
PLAIN.update(zy_white=(hx('E9E7DE'),.7,0),zy_cream=(hx('E6E2D0'),.7,0),zy_band=(hx('A3A39B'),.75,0),zy_base=(hx('6F706E'),.8,0),zy_cop=(hx('D6D4CA'),.7,0),zy_frame=(hx('23292A'),.4,.2),zy_steel=(hx('9CA5A6'),.4,.5),zy_blade=(hx('C3C6C2'),.5,.2),zy_belly=(hx('55564F'),.45,.4),
  zy_clear=(hx('4E6062'),.1,.1),zy_clear2=(hx('6F8180'),.1,.1),zy_low=(hx('37484A'),.1,.1),zy_teal=(hx('0E5450'),.14,0),zy_tealp=(hx('4A7A74'),.12,0),zy_purp=(hx('1F1D66'),.16,0),zy_purp2=(hx('6A6C88'),.16,0),zy_blue=(hx('123F5C'),.14,0),zy_bluep=(hx('3F6478'),.12,0),zy_olive=(hx('4A5648'),.2,0),zy_amber=(hx('56543C'),.2,0),
  zy_stair=(hx('46585A'),.09,.1),zy_stair2=(hx('5F7472'),.09,.1),zy_in=(hx('1A2424'),.12,0),zy_string=(hx('B9C2BF'),.5,.1),zy_green=(hx('2C5650'),.2,0),zy_dark=(hx('0B0D0D'),.7,0),zy_metal=(hx('8E9294'),.4,.3),zy_trim=(hx('B4A98F'),.35,.5),zy_panel=(hx('E2E6E4'),.45,.05),zy_joint=(hx('A9ACA8'),.7,0),zy_soff=(hx('A5A38B'),.6,0),
  zy_gold=(hx('A98226'),.4,.15),zy_letter=(hx('EDEFF0'),.5,0),zy_red=(hx('B4302A'),.6,0),zy_slat=(hx('4B463E'),.6,.2),zy_floor=(hx('7D796F'),.85,0),zy_floorj=(hx('5E5B54'),.9,0),zy_step=(hx('45433E'),.85,0),zy_brick=(hx('B7B2A2'),.85,0),zy_brickj=(hx('8E8A7E'),.9,0),zy_conc=(hx('8F8C82'),.85,0),
  zy_rock=(hx('777365'),.95,0),zy_tan=(hx('8F7D54'),.95,0),zy_sheet=(hx('7C96B8'),.5,.2),zy_curt=(hx('D9D3BF'),.8,0),zy_menu=(hx('A9BFD6'),.5,0),zy_yellow=(hx('D2A410'),.5,0),
zy_sign=(hx('B9C6B2'),.5,0),zy_violet=(hx('55356E'),.6,0),zy_sheet2=(hx('B9C0BE'),.5,.2))
PLAIN.update(zy_blind=(hx('6B6353'),.85,0),zy_orange=(hx('C2621E'),.6,0),zy_see=(hx('8C9A97'),.12,0),zy_see2=(hx('A9B3AE'),.12,0),zy_tint=(hx('1A3034'),.07,.1),zy_tint2=(hx('223E40'),.07,.1),zy_teals=(hx('0B4138'),.12,0),zy_paper=(hx('8D9290'),.8,0),zy_poster=(hx('8E1F1E'),.6,0),zy_plinth=(hx('3A3D3F'),.8,0),zy_leaf=(hx('2C4A1E'),.9,0))
SIZE.update(zyt_cream=4,zyt_white=4,zyt_floor=2,zyt_step=1,zyt_rock=2,zyt_rockt=2,zyt_perf=1.04);[SIZE.setdefault(k,v) for k,v in dict(g_lawn=4,g_brick_grey=4).items()]          # textures: b_zhilan_yushu_tex.py
_GS=((0,'1C1D62'),(1.5,'1F2569'),(3.,'223170'),(4.5,'2C4E86'),(6.,'41698F'),(8.,'668CA6'),(9.6,'97B6C4'),(11.3,'D6E0E0'))   # the fade of the pylon, measured on the 2026 photo
def fade(z):
    for (a,c),(e,g) in zip(_GS,_GS[1:]):
        if z<=e:return tuple(p+(r-p)*(z-a)/(e-a) for p,r in zip(hx(c),hx(g)))
NG=48
PLAIN.update({'zy_g%d'%i:(fade(11.27*(i+.5)/NG),.4,0) for i in range(NG)})
HEI='/System/Library/Fonts/STHeiti Medium.ttc';ARI='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
# ------------------------------------------------------------------ measured figures
ZF=.5;G=-ZF;ZFK=dict(yushu=.5,zhilan=.8);U,D=6.2,13.9;ZT,BD=11.0,.55;HP,WP=9.2,8.0;UE=42.5                     # terrace; west wall, depth; frame top, beam depth; parapets of the high part and of the wings; east end of the high part
TU,TZ,TR=2.94,4.95,1.5;RV,PI_=10.95,1.955                                          # tube: axis, radius, first ring, distance of the rings
_L=math.hypot(9.7,D);EX,EY=-9.7/_L,D/_L                                             # direction P -> R (north-west tip) of the slanted beam
def pt(t,o=0.):return (EX*t-EY*o,EY*t+EX*o)                                        # t along the slanted beam, o outwards (south-west)
OUT_=[(U,0),(7.5,0),(18.2,0),(24.2,-7.4),(30.,-7.4),(34.4,-12.5),(48.2,-12.5),(48.2,-6.5),(69.5,-6.5),(54.,D),(U,D)]
# ------------------------------------------------------------------ helpers (as in z_zijing)
def q(b,x0,x1,z0,z1,y,m):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,P,z,m):b.fill([(x,y,z) for x,y in P],m)
def under(b,P,z,m):b.fill([(x,y,z) for x,y in P][::-1],m)
def slab(b,P,z0,z1,m,mu=None,mt=None):
    b.prism(P,z0,z1,m,top=False);top(b,P,z1,mt or m);under(b,P,z0,mu or m)
def lerp(p,r,t):return (p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t)
def gls(rng):t=rng.random();return 'glass_c' if t<.18 else 'glass_b' if t<.5 else 'glass'
def hole(b,x0,x1,z0,z1,m,ops,lv,rng,rev=.14):
    """wall strip with windows (xa,xb,za,zb,cols)"""
    if lv<0:
        q(b,x0,x1,z0,z1,0,m)
        for o in ops:q(b,*o[:4],-.04,gls(rng))
        return
    x=x0;r=rev if lv>0 else 0
    for o in sorted(ops):
        a,c,e,g=o[:4];q(b,x,a,z0,z1,0,m);q(b,a,c,z0,e,0,m);q(b,a,c,g,z1,0,m);x=c
        if r:
            b.face([(a,0,e),(a,r,e),(a,r,g),(a,0,g)],m);b.face([(c,r,e),(c,0,e),(c,0,g),(c,r,g)],m);b.face([(a,0,e),(c,0,e),(c,r,e),(a,r,e)],m);b.face([(a,r,g),(c,r,g),(c,0,g),(a,0,g)],m)
        if lv<1:q(b,a,c,e,g,0,gls(rng));continue
        q(b,a,c,e,g,r,'zy_frame');n=o[4];w=(c-a-.05)/n;gl=gls(rng)
        for i in range(n):q(b,a+.05+w*i,a+w*(i+1),e+.05,g-.05,r-.025,gl)
    q(b,x,x1,z0,z1,0,m)
def inset(P,d):
    """points of a CCW outline moved d inwards (mitred)"""
    n=len(P);R=[]
    for i in range(n):
        a,c,e=P[i-1],P[i],P[(i+1)%n];u=[(c[0]-a[0]),(c[1]-a[1])];w=[(e[0]-c[0]),(e[1]-c[1])];lu,lw=math.hypot(*u),math.hypot(*w);n1=(-u[1]/lu,u[0]/lu);n2=(-w[1]/lw,w[0]/lw);k=1+n1[0]*n2[0]+n1[1]*n2[1]
        R.append((c[0]+(n1[0]+n2[0])*d/k,c[1]+(n1[1]+n2[1])*d/k))
    return R
def rail(b,p,r,z0,z1,lv,h=.85,bars=3,m='zy_steel'):
    """steel railing between two points, floor levels z0 and z1"""
    if lv<0:return
    L=math.dist(p,r);dz=(z1-z0)/L
    with edge(b,p,r):
        n=max(1,round(L/1.45))
        for i in range(n+1):x=min(max(L*i/n,.03),L-.03);b.box(x-.022,x+.022,-.022,.022,z0+dz*x-.02,z0+dz*x+h,m,'b')
        for k in range(bars+1 if lv>0 else 2):
            z=h-(h-.12)*k/(bars if lv>0 else 1);t=.026 if k==0 else .014;b.face([(0,-t,z0+z-t),(L,-t,z1+z-t),(L,-t,z1+z+t),(0,-t,z0+z+t)],m);b.face([(L,t,z1+z-t),(0,t,z0+z-t),(0,t,z0+z+t),(L,t,z1+z+t)],m);b.face([(0,-t,z0+z+t),(L,-t,z1+z+t),(L,t,z1+z+t),(0,t,z0+z+t)],m)
def beam(b,p,r,w,z0,z1,m,side=0.,ends=(0,0)):
    """box beam from p to r, outer face on the right-hand side of travel moved by side"""
    L=math.dist(p,r)
    with edge(b,p,r):b.box(-ends[0],L+ends[1],-side,w-side,z0,z1,m,'')
# ------------------------------------------------------------------ tube
def tube(b,v1,film,lv,low_rail=True):
    """film: lists (upper, lower) of the bays from the north, repeated"""
    A=[223,202,180,150,118,90,62,30,0,-22,-43] if lv>0 else [223,180,135,90,45,0,-43] if lv==0 else [223,180,90,0,-43];Bq=[223,248,270,292,317] if lv>=0 else [223,270,317]
    P=lambda a,r=TR:(TU+r*math.cos(math.radians(a)),TZ+r*math.sin(math.radians(a)))
    def patch(a0,a1,va,vb,m,r=TR,sm=True):
        (u0,z0),(u1,z1)=P(a0,r),P(a1,r);a0<a1 and None
        if a0>a1:(u0,z0),(u1,z1)=(u1,z1),(u0,z0)
        b.face([(u0,va,z0),(u1,va,z1),(u1,vb,z1),(u0,vb,z0)],m,None,sm)
    def shell(a0,a1,va,vb,m,dr=.05):
        """bar lying on the glass"""
        if a0>a1:a0,a1=a1,a0
        patch(a0,a1,va,vb,m,TR+dr,False)
        for a,f in((a0,0),(a1,1)):
            (u0,z0),(u1,z1)=P(a,TR-.02),P(a,TR+dr);K=[(u0,va,z0),(u1,va,z1),(u1,vb,z1),(u0,vb,z0)];b.face(K if f==0 else K[::-1],m)
        for v,f in((va,0),(vb,1)):
            K=[(P(a0,TR-.02)[0],v,P(a0,TR-.02)[1]),(P(a0,TR+dr)[0],v,P(a0,TR+dr)[1]),(P(a1,TR+dr)[0],v,P(a1,TR+dr)[1]),(P(a1,TR-.02)[0],v,P(a1,TR-.02)[1])];b.face(K if f else K[::-1],m)
    n=17;pi=PI_;ve=v1;v1=RV-n*pi
    for i in range(n):
        va,vb=RV-pi*i,RV-pi*(i+1);up,lo=film[i%len(film)];win=i%2==1
        for a0,a1 in zip(A,A[1:]):
            mid=(a0+a1)/2;s=mid if mid>90 else 180-mid                                # west and east side alike
            if win:m=(up if s>118 or lv<=0 else 'zy_clear2') if s<180 else ('zy_low' if s<202 else 'zy_clear')
            else:m=('zy_clear2' if s<118 and lv>0 else 'zy_clear') if s<180 else lo
            patch(a0,a1,va,vb,m)
        for a0,a1 in zip(Bq,Bq[1:]):patch(a0,a1,va,vb,'zy_belly')
        if lv<0:continue
        w=.03
        for a0,a1 in zip(A,A[1:]):
            if lv>0:shell(a0,a1,va+w if i else va,va-w,'zy_frame',.03) if a0>90+1e-6 or a1<90 or 1 else None
            else:patch(a0,a1,va+w,va-w,'zy_frame',TR+.02,False)
        for sgn in(0,1):
            f=(lambda a:a) if sgn==0 else (lambda a:180-a)
            if win:
                for a,t in((180,1.6),(202,1.6)):shell(f(a+t),f(a-t),va-w,vb+w,'zy_frame',.05) if lv>0 else patch(f(a+t),f(a-t),va,vb,'zy_frame',TR+.02,False)
                if lv>0:
                    vm=(va+vb)/2;shell(f(200.4),f(181.6),vm+.05,vm-.05,'zy_frame',.05)
                    for v in(va-w-.04,vb+w+.04):shell(f(200.4),f(181.6),v+.04,v-.04,'zy_frame',.05)
                    if low_rail:
                        for a in(208,214):patch(f(a+.45),f(a-.45),va-w,vb+w,'zy_steel',TR+.012,False)
            elif lv>0:
                patch(f(180.5),f(179.5),va-w,vb+w,'zy_frame',TR+.012,False)
                for a in(189,199,209) if low_rail else():patch(f(a+.16),f(a-.16),va-w,vb+w,'zy_frame',TR+.008,False)
            if lv>0:patch(f(150.35),f(149.65),va-w,vb+w,'zy_frame',TR+.012,False)
            shell(f(225),f(221),va,vb,'zy_frame',.035) if lv>0 else patch(f(225),f(221),va,vb,'zy_frame',TR+.02,False)
        if lv>0:                                                                      # seams of the sheet metal underside, one and a half per bay in the photos
            for v in(va-pi*.33,va-pi*.83):
                for a0,a1 in zip(Bq,Bq[1:]):patch(a0,a1,v+.012,v-.012,'zy_base',TR+.006,False)
    # north end: arch ring and light behind it; the south end stands in the wall of the dormitory
    E=[P(a) for a in A[::-1]+Bq[1:-1][::-1]];b.fill([(u,RV,z) for u,z in E][::-1],'zy_clear2');b.fill([(u,v1,z) for u,z in E],'zy_metal')
    K=[(TU+1.4*math.cos(math.radians(a)),TZ+1.4*math.sin(math.radians(a))) for a in range(0,360,30 if lv>0 else 45)]                 # collar into the wall
    for (u0,z0),(u1,z1) in zip(K,K[1:]+K[:1]):b.face([(u0,ve,z0),(u0,v1,z0),(u1,v1,z1),(u1,ve,z1)],'zy_metal')
    if lv>0:
        for a0,a1 in zip(A,A[1:]):
            K=[P(a0,TR+.03),P(a1,TR+.03),P(a1,TR-.12),P(a0,TR-.12)];b.face([(u,RV+.05,z) for u,z in K],'zy_cream')
    return v1
def posts(b,uu,v,z0,z1,lv,bar=None,r=.11):
    for u in uu:b.cyl(r,z0,z1,'zy_steel',u,v,12 if lv>0 else 6,False)
    if bar and lv>=0:b.tube((uu[0],v,bar),(uu[1],v,bar),r*.8,'zy_steel',10 if lv>0 else 6)
# ------------------------------------------------------------------ glazed stair
def slope(b,x0,z0,x1,z1,y0,y1,h,m):
    """inclined bar or flight, height h measured upwards"""
    if x1<x0:x0,z0,x1,z1=x1,z1,x0,z0
    b.face([(x0,y0,z0),(x1,y0,z1),(x1,y0,z1+h),(x0,y0,z0+h)],m);b.face([(x1,y1,z1),(x0,y1,z0),(x0,y1,z0+h),(x1,y1,z1+h)],m);b.face([(x0,y0,z0+h),(x1,y0,z1+h),(x1,y1,z1+h),(x0,y1,z0+h)],m);b.face([(x0,y1,z0),(x1,y1,z1),(x1,y0,z1),(x0,y0,z0)],m)
    b.face([(x0,y1,z0),(x0,y0,z0),(x0,y0,z0+h),(x0,y1,z0+h)],m);b.face([(x1,y0,z1),(x1,y1,z1),(x1,y1,z1+h),(x1,y0,z1+h)],m)
SW=(-5.,12.95,1.5)                                                                       # centre and radius of the west end
def stair(b,kind,lv):
    """steel and glass; the clear panes are left open (one sees the flights and the red wall behind, as in the photos), coloured films and the roof are there"""
    r=SW[2];cv=SW[1];n=6 if lv>0 else 3 if lv==0 else 2;ue,uw=0.,SW[0]
    zt=lambda u:7.95+.45*u
    E=[(ue+r*math.cos(math.radians(a)),cv+r*math.sin(math.radians(a))) for a in [-90+180*i/n for i in range(n+1)]];Wq=[(uw+r*math.cos(math.radians(a)),cv+r*math.sin(math.radians(a))) for a in [90+180*i/n for i in range(n+1)]]
    F=[(uw,cv-r),(-2.6,cv-r),(-.25,cv-r),(ue,cv-r)] if lv>=0 else [(uw,cv-r),(ue,cv-r)];Bk=[(-2.6,cv+r)] if lv>=0 else []
    P=Wq[:-1]+F[:-1]+E+Bk;H=1.08;tag={}
    if lv<0:
        for p,s in zip(P,P[1:]+P[:1]):b.face([(*p,0),(*s,0),(*s,zt(s[0])),(*p,zt(p[0]))],'zy_stair')
        b.fill([(x,y,zt(x)) for x,y in P],'zy_clear');films={}
    elif kind=='yushu':films={('b1',4):'zy_teals',('b1',1):'zy_teals',('b0',2):'zy_purp',('e',4):'zy_purp2',('e',6):'zy_tealp'}
    else:films={}
    if lv>=0:
        for i,(p,s) in enumerate(zip(F,F[1:])):tag[p]='b%d'%i
        for p in Wq[:-1]:tag[p]='w'
        for p in E[:-1]:tag[p]='e'
        tag[F[-2]]='e';rows=[H*j for j in range(8)]
        for k,(p,s) in enumerate(zip(P,P[1:]+P[:1])):
            L=math.dist(p,s);z0,z1=zt(p[0]),zt(s[0]);g=tag.get(p,'x');lo=min(z0,z1)
            with edge(b,p,s):
                for j,z in enumerate(rows):
                    if z>lo-.3:break
                    b.box(0,L,-.03,.03,max(0,z-.03),z+.035,'zy_frame','we');m=films.get((g,j)) or ((('zy_see','zy_see2') if kind=='yushu' else ('zy_stair2','zy_see'))[(j*5+k)%3==0] if (g=='x' or (g=='w' and k<n//2)) and j>=3 else ('zy_tint','zy_tint2')[(j+k)%3==0] if kind=='zhilan' and (j>=3 and g in('w','e') or g[0]=='b' and j>=4) else None)
                    if m:c=rows[j]+H-.035;zb=[min(c,z0-.1),min(c,z1-.1)];b.face([(0,-.012,z+.035),(L,-.012,z+.035),(L,-.012,zb[1]),(0,-.012,zb[0])],m);b.face([(L,.012,z+.035),(0,.012,z+.035),(0,.012,zb[0]),(L,.012,zb[1])],m)
                slope(b,0,z0-.12,L,z1-.12,-.045,.045,.14,'zy_steel')
                big=g[0]=='b' or g=='x' or k in(0,n,n//2)
                if lv>0 or big:b.box(-.03,.03,-.035,.035,0,z0-.1,'zy_frame','b') if big or k%2==0 else None
        b.fill([(x,y,zt(x)+.025) for x,y in P],'zy_clear');b.fill([(x,y,zt(x)-.0) for x,y in P][::-1],'zy_clear2')
        for v in(cv-.55,cv+.55):slope(b,uw-1.2,zt(uw-1.2)-.17,ue+1.2,zt(ue+1.2)-.17,v-.04,v+.04,.14,'zy_steel')
        # dog-leg stair: first flight at the back rising to the west, second at the front rising to the east; landing on two posts
        fl=((-.6,.0,-4.7,2.05,cv+.12,cv+1.25),(-4.7,2.05,-.55,3.95,cv-1.25,cv-.12))
        for x0,z0,x1,z1,y0,y1 in fl:
            for y in(y0,y1-.05):slope(b,x0,z0-.02 if z0 else 0.,x1,z1-.3,y,y+.05,.3,'zy_string')
            N=12 if lv>0 else 1
            if N==1:slope(b,x0,max(z0-.1,0),x1,z1-.12,y0+.05,y1-.05,.1,'zy_string')
            for i in range(N if N>1 else 0):x=x0+(x1-x0)*(i+.5)/N;z=z0+(z1-z0)*(i+1)/N;b.box(x-.17,x+.17,y0+.05,y1-.05,z-.05,z,'zy_metal','')
            for y in(y0+.025,y1-.025):
                for h in(.35,.62,.9) if lv>0 else(.9,):slope(b,x0,z0+h,x1,z1+h,y-.018,y+.018,.035,'zy_steel')
                if lv>=0:
                    for i in range(4) if lv>0 else (0,3):x=x0+(x1-x0)*(i+.1)/3.3;z=z0+(z1-z0)*(i+.1)/3.3;b.box(x-.016,x+.016,y-.016,y+.016,z,z+.92,'zy_steel','bt')
        b.box(-6.,-4.7,cv-1.25,cv+1.25,1.85,2.05,'zy_string','');b.box(-.55,1.0,cv-1.25,cv+.0,3.7,3.95,'zy_string','')
        for y in(cv-1.,cv+1.):b.cyl(.06,0,1.85,'zy_steel',-5.6,y,8 if lv>0 else 5,False)
        for y in(cv-1.,cv-.2):b.cyl(.09,0,3.7,'zy_string',.55,y,8 if lv>0 else 5,False)
    # landing between stair and tube
    z=3.62;Q=[(1.0,11.75),(1.45,11.0),(4.4,11.0),(4.4,13.5),(1.35,13.5)]
    slab(b,Q,3.3,z,'zy_metal')
    if lv>=0:
        slab(b,[(.9,11.6),(1.45,10.9),(4.5,10.9),(4.5,13.6),(1.0,13.6)],6.3,6.42,'zy_metal')
        for p,s in((Q[0],Q[1]),(Q[2],Q[3]),(Q[3],Q[4])):
            L=math.dist(p,s)
            with edge(b,p,s):
                q(b,0,L,z,6.3,0,'zy_see');b.face([(L,.012,z),(0,.012,z),(0,.012,6.3),(L,.012,6.3)],'zy_see')
                if lv>0:
                    for zz,t_,m_ in((z+.3,.02,'zy_steel'),(z+.6,.02,'zy_steel'),(z+.95,.04,'zy_steel'),(5.6,.05,'zy_frame')):b.box(0,L,-.03,0,zz,zz+t_,m_,'nwe')
                    for x in(0,L-.04):b.box(x,x+.04,-.04,0,z,6.3,'zy_frame','nbt')
    posts(b,(2.35,3.6),12.9,0,3.32,lv)
    if kind=='zhilan' and lv>0:                                                        # yellow film letters on the round end and on the first bay
        c=[(uw+(r+.05)*math.cos(math.radians(a)),cv+(r+.05)*math.sin(math.radians(a))) for a in(184,214,219,248,250,270)]
        with edge(b,c[0],c[1]):text(b,'2F',.42,-.02,2.36,.78,'zy_yellow',ARI,.02,1)
        for p,p2,t,x0,n_ in((c[2],c[3],'清青小',.40,3),(c[4],c[5],'火锅',.27,2)):
            with edge(b,p,p2):
                text(b,t,x0,-.03,2.74,.27,'zy_yellow',HEI,.02,1.0)
                for i in range(n_):x=.02+.26*i;b.face([(x,-.05,2.42),(x+.08,-.05,2.42),(x+.19,-.05,2.51),(x+.08,-.05,2.6),(x,-.05,2.6),(x+.11,-.05,2.51)],'zy_yellow')
    if kind=='yushu' and lv>0:                                                         # menu board behind the frame, 2026
        with b.at(0,cv-r):
            b.box(-3.85,-2.,-.075,-.02,.75,1.95,'zy_menu','');rg=random.Random(4)
            for i in range(7):
                for j in range(2):q(b,-3.75+.25*i,-3.57+.25*i,.9+.36*j,1.12+.36*j,-.08,rg.choice(('zy_red','zy_amber','zy_olive','zy_tan')))
            q(b,-3.55,-2.3,1.68,1.82,-.08,'zy_gold');q(b,-3.85,-2.,.75,.84,-.08,'zy_yellow')
# ------------------------------------------------------------------ frame, pergola
def column(b,p,z0,z1,m,a=.8,w=.62,mt=True):
    """parallelogram column: one face along the slanted beam, one along the south beam; p = outer corner"""
    P=[p,(p[0]+w,p[1]),(p[0]+w+EX*a,p[1]+EY*a),(p[0]+EX*a,p[1]+EY*a)];b.prism(P,z0,z1,m,top=mt);return P
def frame_(b,kind,lv):
    W='zyt_cream' if kind=='zhilan' else 'zyt_white';z0=ZT-BD;R_=pt(_L)
    if lv<0:
        for p,r in((R_,(0,0)),((0,0),(U+2,0)),((U+2,0),(UE,0)),((UE,D),R_)):beam(b,p,r,.5,z0,ZT,W)
        for p in((0,0),pt(10.7),R_)[1 if kind=='yushu' else 0:]:b.box(p[0]-.3,p[0]+.4,p[1],p[1]+.7,G if p==R_ else 0,z0,W,'bt')
        beam(b,(U,D),(U,0),.5,z0,ZT,W);beam(b,(UE,0),(UE,D),.5,z0,ZT,W)
        for u in(U,24.,UE-.8):
            for v in(0,D-.6):b.box(u,u+.8,v,v+.6,HP,z0,W,'bt')
        for c in((U,15.5,.6,D-.5),(15.75,36.8,10.75,D-.5)):slab(b,R(*c),ZT+.02,ZT+.12,'zy_slat')
        return
    beam(b,R_,pt(.0),.5,z0,ZT,W,0,(.0,.0));beam(b,(.3,0),(UE,0),.5,z0,ZT-.004,W);beam(b,(UE,D),(R_[0]+.3,D),.5,z0,ZT-.004,W);beam(b,(U,D-.5),(U,.5),.5,z0,ZT-.008,W);beam(b,(UE,.5),(UE,D-.5),.5,z0,ZT-.008,W)
    column(b,pt(10.65),0,z0+.01,W);column(b,(R_[0],D-.66),G,z0+.01,W)
    b.box(.1,.6,D-.55,D-.05,0,z0+.01,W,'bt')                                          # column in the north beam, beside the stair
    zr=8.55
    for v0,v1 in((.0,.65),(7.75,8.85),(D-.65,D)):b.box(U,U+.65,v0,v1,HP-.06,z0+.01,W,'bt')
    for v in(0,D-.6):
        for u in(12.6,19.4,26.2,33.,39.):b.box(u,u+.8,v,v+.6,HP-.06,z0+.01,W,'bt')
    for v in(5.,9.):b.box(UE-.55,UE,v,v+.55,zr,z0+.01,W,'bt')
    for v in(2.5,5.2,7.9,10.6):b.box(U+.5,UE-.5,v,v+.34,z0+.06,ZT-.02,W,'we')
    if lv>0:
        u=15.6
        while u<UE-1:b.box(u,u+.1,.5,D-.5,z0+.2,ZT-.05,'zy_blade','ns');u+=3.
        u=15.6
        for v in(1.4,3.9,6.6,9.3,12.1):b.box(15.6,UE-.5,v,v+.08,z0+.22,ZT-.07,'zy_blade','we')
    # slatted sun screens lying on the pergola: the west bays and a strip along the north side
    for u0,u1,v0,v1 in((U-.15,10.7,.7,D-.4),(10.95,15.5,.7,D-.4),(15.75,26.,10.75,D-.35),(26.25,36.8,10.75,D-.35)):
        if lv<1:slab(b,R(u0,u1,v0,v1),ZT+.02,ZT+.12,'zy_slat');continue
        v=v0;pch=.24 if lv==1 else .17
        while v<v1-.05:b.box(u0,u1,v,v+pch*.6,ZT+.07,ZT+.11,'zy_slat','');v+=pch
        for u in(u0+.35,(u0+u1)/2,u1-.45):b.box(u,u+.09,v0,v1,ZT-.03,ZT+.075,'zy_slat','')
    # sheet-metal housing in the grid (satellite)
    b.box(34.4,41.9,1.2,6.9,zr,10.35,'zy_sheet' if kind=='zhilan' else 'zy_sheet2','b')
# ------------------------------------------------------------------ main body
def louvres(b,p,r,pi,ri,lv,rng,purple,z0=.42,zt=7.55):
    """two storeys of glass behind horizontal blades: slabs reach out to the blades"""
    L=math.dist(p,r)
    for a,c in((z0-.2,z0),(3.72,3.98)):slab(b,[p,r,ri,pi],a,c,'zy_white')
    under(b,[p,r,ri,pi],zt,'zy_white')
    Li=math.dist(pi,ri);n=max(2,round(Li/1.7));w=Li/n
    with edge(b,pi,ri):
        q(b,0,Li,G,z0-.2,0,'zy_base')
        for a,c in((z0,3.72),(3.98,zt)):
            q(b,0,Li,a,c,0,'zy_frame' if lv>0 else 'glass')
            if lv>0:
                R_=[a+.06,a+.85,a+1.9,a+2.55,c-.06]
                for i in range(n):
                    cu=rng.random()<.12
                    for j,(e,g) in enumerate(zip(R_,R_[1:])):
                        m='zy_blind' if cu else 'glass'
                        if purple and j in(1,3) and rng.random()<.2:m=rng.choice(('zy_purp','zy_teal','zy_teal'))
                        q(b,w*i+.05,w*(i+1)-.03,e+.03,g-.03,-.03,m)
    if lv<0:
        with edge(b,p,r):
            for a,c in((z0,3.72),(3.98,zt)):
                for k in range(3):z=a+(c-a)*(k+.3)/3;q(b,0,L,z,z+.45,0,'zy_blade')
        return
    with edge(b,p,r):
        pc=.21 if lv>0 else .62
        for a,c in((z0,3.72),(3.98,zt)):
            z=a+.16
            while z<c-.06:
                b.box(.0,L,.0,.13,z,z+(.03 if lv>0 else .12),'zy_blade','we');z+=pc
        if lv>0:
            m=max(1,round(L/1.7))
            for i in range(m+1):x=min(max(L*i/m,.03),L-.03);b.box(x-.025,x+.025,.02,.11,z0,zt,'zy_steel','bt')
def body(s,b,kind,lv,rng):
    W='zyt_cream' if kind=='zhilan' else 'zyt_white';I=inset(OUT_,.95);H_=[(U,0),(UE,0),(UE,D),(U,D)]
    # west wall, above and below the tube
    with edge(b,(U,D),(U,0)):
        q(b,0,D,G,.45,0,'zy_base');q(b,0,D,.45,HP,0,W)
        if lv>=0:q(b,0,D,3.72,3.84,-.012,'zy_cop')
        q(b,0,D,7.8,8.,-.012,'zy_band')
        if lv>0:b.box(4.15,4.2,-.02,0,6.5,HP-.1,'zy_band','nbt')
    # short solid piece of the south side beside the corner, with the end of the louvre cage
    with edge(b,(U,0),(7.5,0)):
        q(b,0,1.3,G,.45,0,'zy_base');q(b,0,1.3,.45,HP,0,W);q(b,0,1.3,7.8,8.,-.012,'zy_band')
        if lv>0:
            z_=2.5 if kind=='zhilan' else G+.06;x_=.35 if kind=='zhilan' else 1.55;y_=-.36 if kind=='zhilan' else -.5
            b.box(x_,x_+.8,y_,y_+.34,z_,z_+.6,'acbox','' if kind!='zhilan' else 'n');q(b,x_+.15,x_+.6,z_+.1,z_+.5,y_-.005,'grille')
            if kind!='zhilan':b.box(x_+.02,x_+.78,y_+.02,y_+.3,G,z_,'zy_base','bt')
            b.box(1.32,1.38,-.1,-.04,G,7.5,'zy_steel','bt')                                      # rain pipe at the corner
    with edge(b,(7.5,0),(7.5,.95)):q(b,0,.95,G,7.55,0,W)
    for k in(1,2,3,4):louvres(b,OUT_[k],OUT_[k+1],I[k] if k>1 else (7.5,.95),I[k+1],lv,rng,kind=='yushu')
    b.face([(*OUT_[5],G),(*I[5],G),(*I[5],7.55),(*OUT_[5],7.55)][::-1],W)                    # end of the cage at the rear wing
    for k in(1,2,3,4):
        p,r=OUT_[k],OUT_[k+1]
        with edge(b,p,r):q(b,0,math.dist(p,r),7.55,WP if k>1 else HP,0,W);k==1 and q(b,0,math.dist(p,r),7.8,8.,-.012,'zy_band')
    # rear and north walls (inferred: plain white, windows in two rows, doors of the kitchen)
    def plain(p,r,h,doors=(),band=0,grl=0):
        L=math.dist(p,r)
        with edge(b,p,r):
            pb=G+.8;q(b,0,L,G,pb,0,'zy_base');n=max(1,int(L/4.4));w=L/n;X=[w*(i+.5) for i in range(n)]
            lo=[(x-1.,x+1.,pb+.01,min(2.35,pb+2.2),2) if i in doors else (x-1.25,x+1.25,1.15,2.95,3) for i,x in enumerate(X)]
            hole(b,0,L,pb,3.75,W,lo,lv,rng);hole(b,0,L,3.75,h,W,[(x-1.25,x+1.25,5.0,6.8,3) for x in X],lv,rng)
            if band:q(b,0,L,7.8,8.,-.012,'zy_band')
            if lv>0:
                for i,x in enumerate(X[:-1]):
                    b.box(x+w/2-.06,x+w/2+.06,-.12,0,G,h-.3,'zy_cop','nbt') if i%2==0 else None
                    if (i*7)%5==grl:b.box(x+w/2-.42,x+w/2+.4,-.36,-.02,3.1,3.7,'acbox','n');q(b,x+w/2-.28,x+w/2+.2,3.2,3.6,-.365,'grille')
                for i in doors:
                    x=X[i];b.box(x-1.2,x+1.2,-.9,0,2.6,2.72,'zy_cop','n');b.box(x-1.2,x+1.2,-.9,0,G,pb,'zy_step','nb');b.box(x-1.2,x+1.2,-1.2,-.9,G,(G+pb)/2,'zy_step','nb')
    plain(OUT_[5],OUT_[6],WP);plain(OUT_[6],OUT_[7],WP);plain(OUT_[7],OUT_[8],WP,(1,3));plain(OUT_[8],OUT_[9],WP,(2,),0,1)
    plain((54.,D),(UE,D),WP,(1,));plain((UE,D),(U,D),HP,(3,),1,2)
    # high part above the wings
    with edge(b,(18.2,0),(UE,0)):q(b,0,UE-18.2,7.55,HP,0,W);lv>=0 and q(b,0,UE-18.2,7.8,8.,-.012,'zy_band')
    with edge(b,(UE,0),(UE,D)):q(b,0,D,7.55,HP,0,W)
    # roofs and parapets
    top(b,OUT_[2:-1]+[(UE,D),(UE,0)],7.6,'roof_mid');top(b,H_,8.6,'roof_mid')
    cap=[(0,0),(.05,.0),(.05,.1),(-.25,.1),(-.25,-.6)]
    b.sweep(H_,[(o,HP-.0+z) for o,z in cap],'zy_cop',True)
    b.sweep(OUT_[2:-1]+[(UE,D)],[(0,WP),(.05,WP),(.05,WP+.1),(-.25,WP+.1),(-.25,7.6)],'zy_cop')
    if lv<0:return
    # kitchen plant on the rear roof (satellite: units, two long hoods, ducts)
    for x,y in((37.4,-6.8),(43.2,-6.6)):b.box(x-1.2,x+1.2,y-2.,y+2.,7.6,9.0,'zy_metal','b')
    b.box(47.6,50.6,1.4,4.2,7.6,10.0,'zy_sheet','b');b.box(60.2,60.9,-5.4,.2,7.95,8.75,'steel','');[b.box(60.3,60.8,y,y+.3,7.6,7.96,'steel','bt') for y in(-4.8,-2.4,-.4)]
    for i in range(6 if lv>0 else 3):s.ac(45.+i*2.3,9.4+(i%2)*1.6,7.95,1,'x')
    b.box(50.4,58.4,6.2,7.1,8.1,8.8,'steel','');[b.box(x,x+.3,6.3,7.,7.6,8.11,'steel','bt') for x in(51.,54.4,57.6)]
    for x,y in((26.,-3.8),(38.,-10.),(40.8,-10.),(21.2,-1.6)):s.ac(x,y,7.95,2,'x')
    for x,y in((52.5,1.),(55.2,-.6),(46.,-9.8)):b.cyl(.42,7.6,8.7,'steel',x,y,12 if lv>0 else 6);b.lathe([(.4,8.69),(.55,8.69),(.55,8.95),(0,8.95)],'steel',12 if lv>0 else 6,x,y)
# ------------------------------------------------------------------ terrace
def terrace(b,kind,lv):
    F0=G if kind=='yushu' else -.45;rs=-F0/3                                                    # level at the foot of the three steps
    t1=12.;a,c=pt(t1,.25),pt(.9,.25);ue=4.65;vs=-.35
    T=[(-8.1,11.2),a,c,(-.35,vs),(U,vs),(U,D),(U,15.2),(-8.1,15.2)]
    WE=[(-8.1,15.2),(-8.1,11.2),a]
    if kind=='zhilan':
        a=pt(11.3,.25);k_=6 if lv>0 else 3;WE=[(SW[0]+1.64*math.cos(math.radians(g)),SW[1]+1.64*math.sin(math.radians(g))) for g in [90+110*i/k_ for i in range(k_+1)]]+[a];T=WE+[c,(-.35,vs),(U,vs),(U,D),(U,SW[1]+1.64)]
    top(b,T,0,'zyt_floor')
    with edge(b,(U,WE[0][1]),WE[0]):q(b,0,U-WE[0][0],G,0,0,'zy_step')
    m='zy_brick' if kind=='zhilan' else 'zyt_step';ST='zy_step' if kind=='zhilan' else 'zyt_step'
    for p,r in zip(WE,WE[1:]):
        with edge(b,p,r):q(b,0,math.dist(p,r),G,0,0,m)
    if lv<0:
        with edge(b,a,c):b.box(0,math.dist(a,c),-.66,0,G,-.2,'zy_step','nb');q(b,0,math.dist(a,c),-.2,0,0,'zy_step')
        with edge(b,(-.35,vs),(U,vs)):q(b,0,U+.35,G,0,0,'zy_step')
    else:
        for (p,r) in((a,c),((.2,vs),(ue,vs))):
            L=math.dist(p,r)
            with edge(b,p,r):
                q(b,0,L,-rs,0,0,ST)
                for k in(1,2):b.box(0,L,-.33*k,-.33*(k-1),G,-rs*k,ST,'nb')
        with edge(b,(-.35,vs),(.2,vs)):q(b,0,.55,G,0,0,'zy_step')
        K=[(-1.3,.2),(-.7,-.95),(.25,-1.05),(.3,-.1),(-.4,.75)];b.prism(K,G,.012,'zy_plinth')          # plinth of the tip column
        if lv>0:
            if kind=='zhilan':
                for p,r in zip(WE,WE[1:]):
                    with edge(b,p,r):
                        L=math.dist(p,r)
                        for k in range(1,int(ZF/.071)):q(b,0,L,G+.071*k,G+.071*k+.01,-.004,'zy_brickj')
    # ramp along the west wall line to the south, with rails on both sides
    v1=-6.9
    b.face([(4.75,v1,F0),(U,v1,F0),(U,vs,0),(4.75,vs,0)],'zy_conc')
    for u0,u1 in((ue,4.75),(U,U+.1)):
        if lv<0:continue
        b.face([(u0,vs,G),(u0,v1,G),(u0,v1,F0+.06),(u0,vs,.06)],'zy_conc');b.face([(u1,v1,G),(u1,vs,G),(u1,vs,.06),(u1,v1,F0+.06)],'zy_conc');b.face([(u0,v1,F0+.06),(u1,v1,F0+.06),(u1,vs,.06),(u0,vs,.06)],'zy_conc');b.face([(u0,v1,G),(u1,v1,G),(u1,v1,F0+.06),(u0,v1,F0+.06)],'zy_conc')
    with edge(b,(ue,vs),(U,vs)):q(b,0,.1,G,.06,0,'zy_conc')
    if lv<0:return
    rail(b,(ue+.05,v1),(ue+.05,vs),F0+.06,.06,lv);rail(b,(U+.05,v1),(U+.05,vs-.1),F0+.06,.05,lv)
def vestibule(b,lv,name):
    """玉树园: grey panelled porch under the tube, doors to the west and to the south"""
    v0,v1,u0=2.6,7.3,2.4;h=3.62;L=v1-v0
    top(b,[(u0,v0),(U,v0),(U,v1),(u0,v1)],h,'zy_metal')
    with edge(b,(U,v1),(u0,v1)):q(b,0,U-u0,0,h,0,'zy_metal');lv>0 and q(b,1.2,3.2,.15,2.9,-.02,'zy_green')
    if lv<0:
        with edge(b,(u0,v1),(u0,v0)):q(b,0,L,0,h,0,'zy_metal');q(b,.75,4.,0,3.1,-.03,'zy_dark')
        with edge(b,(u0,v0),(U,v0)):q(b,0,U-u0,0,h,0,'zy_green')
        return
    with edge(b,(u0,v1),(u0,v0)):
        for a,c in((0,.75),(4.0,L)):b.box(a,c,0,.62,0,3.15,'zy_metal','bt')
        b.box(0,1.55,0,.62,3.15,h,'zy_metal','t');b.box(3.2,L,0,.62,3.15,h,'zy_metal','t');b.box(1.55,3.2,.12,.62,3.4,h,'zy_metal','twe')
        q(b,.75,4.,0,3.4,.6,'zy_dark')
        q(b,.8,2.15,.06,3.1,.57,'zy_green');q(b,2.25,3.45,2.15,3.1,.57,'zy_stair');q(b,3.5,3.96,.06,3.1,.57,'zy_green')
        for x in(2.27,2.87):q(b,x,x+.55,.08,2.05,.57,'zy_stair')
        if lv>0:
            for x in(2.2,2.83,3.45):b.box(x-.03,x+.03,.5,.6,0,3.12 if x!=2.83 else 2.1,'zy_steel','nbt')
            b.box(2.2,3.45,.5,.6,2.06,2.14,'zy_steel','nwe')
            for x in(2.74,2.92):b.box(x-.015,x+.015,.44,.47,.75,1.7,'steel','')
            for a,c in((0,.05),(.7,.75),(4.,4.05),(L-.05,L)):b.box(a,c,-.03,0,0,h,'zy_trim','nb')
            b.box(0,L,-.03,0,h-.06,h,'zy_trim','n');b.box(0,.75,-.025,0,3.12,3.18,'zy_trim','nwe');b.box(4.,L,-.025,0,3.12,3.18,'zy_trim','nwe')
            q(b,.2,.55,1.3,2.1,-.006,'zy_menu');q(b,.24,.51,1.72,2.02,-.01,'zy_red')
            text(b,name,2.86,.565,2.72,.26,'zy_letter',HEI,.01,1.15);text(b,'YU SHU YUAN',2.86,.565,2.5,.12,'zy_letter',ARI,.01,1.1)
    with edge(b,(u0,v0),(U,v0)):
        L=U-u0;q(b,0,L,0,h,0,'zy_metal')
        q(b,.12,1.55,.1,2.95,-.02,'zy_green');q(b,.12,1.55,3.0,h-.08,-.02,'zy_metal');q(b,1.75,L-.1,2.2,2.95,-.02,'zy_in');q(b,1.75,L-.1,3.,h-.08,-.02,'zy_metal')
        b.box(1.75,L-.25,-.1,0,.02,2.08,'zy_curt','nb')                                       # padded winter curtain with four small panes
        for i in range(4):q(b,1.98+.42*i,2.2+.42*i,1.25,1.7,-.106,'zy_dark')
        if lv>0:
            for a in(0,1.6,L-.1):b.box(a,a+.1,-.06,0,0,h,'zy_trim','nb')
            for z in(2.1,2.95):b.box(.1,L-.1,-.05,0,z,z+.06,'zy_trim','nwe') if z>2.5 else b.box(1.7,L-.1,-.05,0,z,z+.06,'zy_trim','nwe')
            text(b,'二层风味快餐',.83,-.02,2.55,.2,'zy_red',HEI,.008,1);text(b,'一层点餐包桌',.83,-.02,2.2,.2,'zy_red',HEI,.008,1)
def pavilion(b,lv):
    """芝兰园, state of 2026: white panelled entrance round the tip column, a funnel cut into it, gold letters on the edge"""
    FL,FR,BL,BR,P0=pt(8.9,.16),pt(1.25,.16),pt(6.1,-1.6),pt(2.72,-.7),pt(-.22,.16);S0=(.8,-.24);S1=(2.4,2.6);NE=(1.75,7.33);zc=3.78;m='zy_panel'
    zz=lambda o:zc+(2.15-zc)*(.16-o)/1.76
    zl,zr=zz(-1.6),zz(-.7)
    # canopy slab
    C=[pt(8.98,.2),pt(-.26,.2),(.85,-.28),(1.72,-.28),(1.72,7.37)];b.prism(C,zc,3.95,m,top=True)
    under(b,C,zc,m)
    def wl(p,r,a,c,mat_=m,n=0,z0=0.):
        L=math.dist(p,r)
        with edge(b,p,r):
            b.face([(0,0,z0),(L,0,z0),(L,0,c),(0,0,a)],mat_)
            if lv>0:
                for i in range(1,n):x=L*i/n;b.face([(x-.012,-.006,z0),(x+.012,-.006,z0),(x+.012,-.006,a+(c-a)*i/n-.01),(x-.012,-.006,a+(c-a)*i/n-.01)],'zy_joint')
    wl(NE,FL,zc,zc,m,6);wl(FL,BL,zc,zl,m,6);wl(BR,FR,zr,zc,m,2);wl(FR,P0,zc,zc,m,2);wl(P0,S0,zc,zc,m,1);wl(S0,S1,zc,zc,m,3);wl(S1,(U,2.6),3.62,3.62,'zy_metal')
    top(b,[S0,S1,(U,2.6),(U,7.33),NE,(1.72,-.2)],3.62,'zy_metal') if 0 else top(b,[(1.7,2.6),(U,2.6),(U,7.33),(1.7,7.33)],3.62,'zy_metal')
    with edge(b,(U,7.33),NE):q(b,0,U-NE[0],0,3.62,0,m)
    b.face([(*FR,zc),(*FL,zc),(*BL,zl)],'zy_soff');b.face([(*BR,zr),(*FR,zc),(*BL,zl)],'zy_soff')
    if lv>0:                                                                                    # joints of the soffit sheets, parallel to the front edge
        def jt(p,r):
            L=math.dist(p[:2],r[:2]);d=(-(r[1]-p[1])/L*.012,(r[0]-p[0])/L*.012);F_=[(p[0]-d[0],p[1]-d[1],p[2]-.007),(p[0]+d[0],p[1]+d[1],p[2]-.007),(r[0]+d[0],r[1]+d[1],r[2]-.007),(r[0]-d[0],r[1]-d[1],r[2]-.007)];b.face(F_,'zy_base')
        g3=lambda p,r,t:tuple(p[i]+(r[i]-p[i])*t for i in range(3));A3,B3,C3,D3=(*FL,zc),(*FR,zc),(*BL,zl),(*BR,zr)
        for t in(.2,.4,.6,.8):m3=g3(B3,C3,t);jt(m3,g3(A3,C3,t));jt(g3(B3,D3,t),m3)
        cx_,cy_=pt(1.9,.1);b.box(cx_-.05,cx_+.05,cy_-.05,cy_+.05,3.5,zc,'zy_panel','t');b.box(cx_-.22,cx_+.04,cy_-.05,cy_+.05,3.42,3.53,'zy_dark','')      # camera under the edge
    # glass front in the back of the funnel
    L=math.dist(BL,BR)
    with edge(b,BL,BR):
        tz=lambda x:zl+(zr-zl)*x/L
        if lv<1:b.face([(0,0,0),(L,0,0),(L,0,tz(L)),(0,0,tz(0))],'zy_dark')
        else:                                                                                  # the doorway is open: a dark lobby behind it
            for x0,x1,a in((0,.85,0),(.85,2.45,2.1),(2.45,L,0)):b.face([(x0,0,a),(x1,0,a),(x1,0,tz(x1)),(x0,0,tz(x0))],'zy_dark')
            for F_,m_ in(([(.85,0,0),(.85,2.,0),(.85,2.,2.1),(.85,0,2.1)],'zy_dark'),([(2.45,2.,0),(2.45,0,0),(2.45,0,2.1),(2.45,2.,2.1)],'zy_dark'),([(.85,2.,0),(2.45,2.,0),(2.45,2.,2.1),(.85,2.,2.1)],'zy_dark'),([(.85,0,2.1),(.85,2.,2.1),(2.45,2.,2.1),(2.45,0,2.1)],'zy_dark')):b.face(F_,m_)
        if lv>=0:
            for x0,x1 in((.05,.78),(2.52,L-.05)):b.face([(x0,-.02,.06),(x1,-.02,.06),(x1,-.02,tz(x1)-.06),(x0,-.02,tz(x0)-.06)],'zy_in');q(b,x0,x1,.92,.98,-.026,'zy_orange')
            b.face([(.85,-.02,2.2),(2.45,-.02,2.2),(2.45,-.02,tz(2.45)-.06),(.85,-.02,tz(.85)-.02)],'zy_in')
        if lv>0:
            for x in(0,.79,2.44,L-.06):b.box(x,x+.07,-.07,0,0,tz(x)-.03,'zy_panel','nbt')
            b.box(.8,2.5,-.07,0,2.08,2.17,'zy_panel','nwe');b.box(0,.8,-.06,0,0,.07,'zy_panel','nwe');b.box(2.5,L,-.06,0,0,.07,'zy_panel','nwe')
            for x,a in((.88,-104),(2.42,-76)):                                                       # the two leaves stand open
                with b.at(x,-.06,0,a):
                    b.box(0,.78,-.02,.02,.05,2.05,'zy_stair','')
                    for y0,y1 in((-.035,-.02),(.02,.035)):
                        b.box(0,.05,y0,y1,.04,2.06,'zy_panel','');b.box(.73,.78,y0,y1,.04,2.06,'zy_panel','');b.box(.05,.73,y0,y1,.04,.14,'zy_panel','');b.box(.05,.73,y0,y1,1.98,2.06,'zy_panel','')
                    for y in(-.09,.07):b.box(.62,.65,y,y+.02,.5,1.75,'steel','')
            q(b,1.36,1.68,.98,1.42,1.99,'zy_letter')
    if lv>=0:                                                                                   # side door towards the south, its white framed leaf stands open
        L=math.dist(S0,S1)
        with edge(b,S0,S1):
            q(b,.86,1.7,.03,2.1,-.02,'zy_dark')
            if lv>0:
                for x in(.8,1.7):b.box(x,x+.06,-.06,0,0,2.16,'zy_panel','nb')
                b.box(.8,1.76,-.06,0,2.1,2.17,'zy_panel','n')
                with b.at(.84,-.05,0,-104):b.box(.05,.75,-.012,.012,.1,2.,'zy_stair','');b.box(0,.06,-.03,.03,.03,2.1,'zy_panel','');b.box(.74,.8,-.03,.03,.03,2.1,'zy_panel','');b.box(.06,.74,-.03,.03,.03,.11,'zy_panel','');b.box(.06,.74,-.03,.03,2.02,2.1,'zy_panel','')
    if lv>=0:
        with edge(b,pt(8.98,.2),pt(-.26,.2)):
            for c,t in(('芝',6.65),('兰',5.3),('园',4.0)):
                x=8.98-t;text(b,c,x,.12,4.12,.92,'zy_gold',HEI,.1,1)
                if lv>0:
                    for d in(-.25,.25):b.box(x+d-.02,x+d+.02,.05,.09,3.94,4.2,'zy_gold','bt')
def pylon(b,lv):
    """玉树园: the tip column clad in sheets, pale blue fading to violet"""
    a,w=1.07,.8;K=[(-.04,-.06),(w-.04,-.06),(w-.04+EX*a,EY*a-.06),(-.04+EX*a,EY*a-.06)];h=ZT+.27;st=1 if lv>0 else 6 if lv==0 else 12
    for i in range(0,NG,st):b.prism(K,h*i/NG,h*(i+st)/NG,'zy_g%d'%(i+st//2),top=i+st>=NG)
    if lv<0:return
    L=a
    with edge(b,K[3],K[0]):
        for i,c in enumerate('玉树园餐厅'):text(b,c,L-.42,0,8.55-1.19*i,.56,'zy_letter',HEI,.07,1)
        if lv>0:
            for i,c in enumerate(('YU','SHU','YUAN','RESTAURANT')):
                wd={'YU':.15,'SHU':.23,'YUAN':.31,'RESTAURANT':.76}[c];text(b,c,.1+wd/2,0,3.1-.125*i,.125,'zy_letter',ARI,.03,1.2)
            [b.box(*q_,'zy_metal','n') for q_ in((.1,.95,-.008,0,1.93,1.945),(.1,.95,-.008,0,.25,.265),(.1,.112,-.008,0,.265,1.93),(.938,.95,-.008,0,.265,1.93))]      # maintenance flap
    if lv>0:
        with edge(b,K[0],K[1]):
            for i,c in enumerate('风味餐厅'):text(b,c,.5,0,6.35-.37*i,.32,'zy_letter',HEI,.05,1)
            for i,c in enumerate('︵二层︶'):text(b,c,.5,0,4.87-.33*i,.3,'zy_letter',HEI,.05,1)
            for i,c in enumerate(('SPECIALTY','RESTAURANT','(2F)')):text(b,c,.45,0,3.1-.1*i,.075,'zy_letter',ARI,.02,1)
def rock(b,x,y,z,rx,ry,h,m,seed,lv,turn=0,lean=(0,0),dip=0.,prof=(1,.98,.9,.82,.7,.45),beds=7):
    """field stone in beds: each bed keeps its outline and steps in or out against the next one; prof = half width from foot to top, dip = slope of the beds along x"""
    rg=random.Random(seed);n=19 if lv>0 else 7;k=beds if lv>0 else 3;ct,st_=math.cos(math.radians(turn)),math.sin(math.radians(turn))
    A=[1+.16*math.sin(3.1*i/n*2*math.pi+seed)*rg.uniform(.4,1)+rg.uniform(-.1,.1) for i in range(n)];P=[]
    def at_(u,v,t):zz=h*t;u,v=u+lean[0]*zz,v+lean[1]*zz;return (x+u*ct-v*st_,y+u*st_+v*ct,z+zz+(dip*u if t>0 else 0))
    def f_(t):q_=t*(len(prof)-1);i=min(int(q_),len(prof)-2);return prof[i]+(prof[i+1]-prof[i])*(q_-i)
    cut=[0]+sorted(min(.97,max(.05,(j+rg.uniform(-.28,.28))/k)) for j in range(1,k))+[1]
    for j in range(k):
        o=rg.uniform(-.05,.05);W_=[A[i]*(1+rg.uniform(-.035,.035)) for i in range(n)]
        for t in((cut[j],cut[j+1]) if lv>0 else (cut[j],)):
            f=f_(t)+o;P.append([at_(rx*f*W_[i]*math.cos(2*math.pi*i/n),ry*(f*.6+.4*f_(t*.5))*W_[i]*math.sin(2*math.pi*i/n),min(1.04,max(0,t+(rg.uniform(-.22,.22)/k if t>0 else 0)))) for i in range(n)])
    if lv<1:P.append([at_(rx*f_(1)*A[i]*math.cos(2*math.pi*i/n),ry*f_(1)*A[i]*math.sin(2*math.pi*i/n),1) for i in range(n)])
    for a,c in zip(P,P[1:]):
        for i in range(n):
            i2=(i+1)%n;U_=lambda p,i_:(2*math.pi*i_/n*(rx+ry)/2/2,(p[2]-dip*(p[0]-x))/2)                # one wrap of the picture round the stone, along the beds
            b.face([a[i],a[i2],c[i2]],m,[U_(a[i],i),U_(a[i2],i+1),U_(c[i2],i+1)],True);b.face([a[i],c[i2],c[i]],m,[U_(a[i],i),U_(c[i2],i+1),U_(c[i],i)],True)
    o=tuple(sum(p[q_] for p in P[-1])/n+(.03*h if q_==2 else 0) for q_ in range(3))
    for i in range(n):b.face([P[-1][i],P[-1][(i+1)%n],o],m)
ZYF_S=([(-19.9,-2.9,-.73),(-16.5,-1.9,-.7),(-12.9,-.75,-.55),(-8.5,.95,-.5),(-6.6,1.6,-.47),(-4.1,2.4,-.45),(-1.9,-.9,-.45),(-1.2,-2.2,-.45),(1.2,-2.6,-.45),(3.,-3.2,-.45),(3.,-7.9,-.45),(3.,-10.4,-.76)],
       [(-19.4,-4.2),(-17.9,-7.3),(-15.8,-9.8),(-13.3,-11.4),(-11.,-12.4),(-9.,-12.9),(-6.,-13.1),(-3.,-13.1),(-.6,-12.9),(.9,-12.4),(1.9,-11.8),(2.6,-11.2)])
ZYF_N=([(-6.9,9.1,-.45),(-8.16,8.2,-.45),(-7.07,6.64,-.45),(-6.1,5.3,-.46),(-9.8,3.9,-.5),(-13.7,2.5,-.55),(-17.3,1.25,-.7),(-20.9,.6,-.73)],[(-7.4,10.2),(-9.,10.2),(-10.4,10.),(-12.,9.4),(-13.8,8.2),(-16.,6.),(-18.8,3.4),(-21.,1.7)])
def bank(M,m):
    """lawn that falls from the kerb of the path to the street: rows of points"""
    I_,O_=M;P=[];hp=.42 if M is ZYF_S else .12                                                 # the south lawn swells nearly to the terrace where the stones lie [A D]
    for (x,y,z),(x1,y1) in zip(I_,O_):
        w=min(1,math.dist((x,y),(x1,y1))/7.);R_=[]
        for j in range(m+1):t=j/m;f=t*t*(3-2*t);R_.append((x+(x1-x)*t,y+(y1-y)*t,(z+.05)*(1-f)+(G+.02)*f+hp*w*math.sin(math.pi*t**.75)*(1 if j<m else 0)))
        P.append(R_)
    return P
def ground_z(u,v):
    return min((math.dist((u,v),p[:2]),p[2]) for M in(ZYF_S,ZYF_N) for R_ in bank(M,12) for p in R_)[1]
def forecourt(b,lv):
    """芝兰园: paved strip at the foot of the steps, one riser, path, two more steps down to the street, lawns banked up on both sides [A C D E]; levels are +-.1"""
    if lv<0:return
    pv='g_brick_grey';c='zy_conc'
    S=[pt(.8,.9),pt(11.45,.9),pt(11.45,2.),(-4.1,2.4),(-1.9,-.9),(-1.2,-2.2),(1.2,-2.6),(3.,-3.2),(3.,-7.9),(6.3,-7.9),(6.3,-6.9),(4.6,-6.9),(4.6,-1.),(-.4,-1.)];S=S[::-1]
    a=sum(p[0]*r_[1]-r_[0]*p[1] for p,r_ in zip(S,S[1:]+S[:1]));S=S if a>0 else S[::-1]
    b.prism(S,G,-.45,c,top=False);top(b,S,-.45,pv)
    b.face([(3.,-10.4,G+.02),(6.3,-10.4,G+.02),(6.3,-7.9,-.451),(3.,-7.9,-.451)],pv);b.face([(6.3,-7.9,G),(6.3,-7.9,-.451),(6.3,-10.4,G+.02)],c);b.face([(3.,-7.9,G),(3.,-7.9,-.451),(3.,-10.4,G+.02)][::-1],c)
    # path between its kerbs, .1 below the strip, two risers of about .12 near the street
    Rr=[(-3.95,2.1,-.55),(-6.6,1.6,-.56),(-8.5,.95,-.57),(-12.9,-.75,-.59)];Lr=[(-5.9,5.1,-.55),(-7.6,4.65,-.56),(-9.8,3.9,-.57),(-13.7,2.5,-.59)]
    for p,p2,l,l2 in zip(Rr,Rr[1:],Lr,Lr[1:]):b.face([l,l2,p2],pv);b.face([l,p2,p],pv)
    p,l=Rr[-1],Lr[-1];e=(-.36*.97,-.36*.24)
    Q2=[(p[0]+e[0],p[1]+e[1]),(l[0]+e[0],l[1]+e[1])]
    b.face([(l[0],l[1],-.70),(p[0],p[1],-.70),(p[0],p[1],p[2]),(l[0],l[1],l[2])],'zy_conc')
    b.face([(l[0],l[1],-.70),(Q2[1][0],Q2[1][1],-.70),(Q2[0][0],Q2[0][1],-.70),(p[0],p[1],-.70)],'zy_conc')
    b.face([(Q2[1][0],Q2[1][1],G),(Q2[0][0],Q2[0][1],G),(Q2[0][0],Q2[0][1],-.70),(Q2[1][0],Q2[1][1],-.70)],'zy_conc')
    # banks
    for M in(ZYF_S,ZYF_N):
        P=bank(M,6 if lv>0 else 3)
        for A_,B_ in zip(P,P[1:]):
            for j in range(len(A_)-1):
                for F_ in((A_[j],A_[j+1],B_[j+1]),(A_[j],B_[j+1],B_[j])):
                    n=(F_[1][0]-F_[0][0])*(F_[2][1]-F_[0][1])-(F_[1][1]-F_[0][1])*(F_[2][0]-F_[0][0]);b.face(F_ if n>0 else F_[::-1],'g_lawn',[(q_[0]/SIZE['g_lawn'],q_[1]/SIZE['g_lawn']) for q_ in (F_ if n>0 else F_[::-1])],True) if abs(n)>1e-6 else None
        for K_,N_ in((P[0],P[1]),(P[-1],P[-2])):                                                # ends of the banks, facing away from the next row
            for j,(p_,q_) in enumerate(zip(K_,K_[1:])):
                f_=[(*p_[:2],G),(*q_[:2],G),q_,p_];away=(q_[1]-p_[1])*(N_[j][0]-p_[0])-(q_[0]-p_[0])*(N_[j][1]-p_[1])<0
                b.face(f_ if away else f_[::-1],'g_lawn')
        for i_ in range(len(P)-1):                                                                  # inner edge: closed below the kerbs too
            p_,q_,n_=P[i_][0],P[i_+1][0],P[i_][1];f_=[(*p_[:2],G),(*q_[:2],G),q_,p_]
            b.face(f_ if (q_[1]-p_[1])*(n_[0]-p_[0])-(q_[0]-p_[0])*(n_[1]-p_[1])<0 else f_[::-1],'g_lawn')
        # kerb stones along the path and the strip
        I_=[(x,y,z+.07) for x,y,z in M[0]];I_=I_[1:] if M is ZYF_N else I_[:-2]
        for p_,q_ in zip(I_,I_[1:]):
            L=math.dist(p_[:2],q_[:2]);
            with edge(b,p_[:2],q_[:2]):
                w0,w1=-.07,.07;b.face([(0,w0,p_[2]),(L,w0,q_[2]),(L,w1,q_[2]),(0,w1,p_[2])],c);b.face([(0,w0,G),(L,w0,G),(L,w0,q_[2]),(0,w0,p_[2])],c);b.face([(L,w1,G),(0,w1,G),(0,w1,p_[2]),(L,w1,q_[2])],c)
                b.face([(0,w1,G),(0,w0,G),(0,w0,p_[2]),(0,w1,p_[2])],c);b.face([(L,w0,G),(L,w1,G),(L,w1,q_[2]),(L,w0,q_[2])],c)
def yard(b,lv):
    """芝兰园: kerbs of the way to the road, sign board and electric cabinet on the lawn (photo of 2020)"""
    forecourt(b,lv)
    with b.at(-13.6,-7.8,G+.08,-90):                                                                    # faces west, towards the road
        for x in(-.92,.86):b.box(x,x+.07,-.04,.04,-.1,2.95,'zy_trim','b')
        b.box(-.85,.86,-.04,.04,1.2,2.62,'zy_trim','we');q(b,-.79,.8,1.27,2.55,-.046,'zy_sign')
        with b.at(0,0,0,180):q(b,-.8,.79,1.27,2.55,-.046,'zy_metal')
        if lv>0:
            text(b,'清华大学',.02,-.05,2.36,.13,'zy_in',HEI,.006,1);text(b,'芝兰园餐厅',0,-.05,1.92,.28,'zy_violet',HEI,.008,1.02)
            text(b,'一层：明档窗口、快餐、零点宴会',-.14,-.05,1.63,.085,'zy_in',HEI,.006,1);text(b,'二层：清青小火锅',-.39,-.05,1.45,.085,'zy_in',HEI,.006,1)
            b.face([(.38,-.05,1.36),(.66,-.05,1.36),(.66,-.05,1.5),(.72,-.05,1.5),(.62,-.05,1.63),(.52,-.05,1.5),(.58,-.05,1.5),(.58,-.05,1.43),(.38,-.05,1.43)],'zy_violet')
    with b.at(-16.6,-6.2,ground_z(-16.6,-6.2)-.02,-78):
        for x in(-.24,.2):
            for y in(-.16,.12):b.box(x,x+.04,y,y+.04,0,.31,'zy_metal','bt')
        b.box(-.26,.26,-.18,.18,.3,1.32,'zy_panel','');b.box(-.31,.31,-.23,.23,1.32,1.38,'zy_panel','')
        if lv>0:q(b,-.08,.1,1.02,1.12,-.185,'zy_red')
def clutter_y(b):
    """玉树园, 2026: red poster by the glass stair, two white flower pots at the column, lamps under the white beams"""
    with b.at(1.75,12.0,0,-32):
        b.box(-.34,.34,-.03,.03,.04,1.98,'zy_poster','');q(b,-.28,.28,1.66,1.86,-.036,'zy_letter')
        for z,m in((1.02,'zy_amber'),(.4,'zy_tan')):b.lathe([(.0,0),(.2,.02),(.2,.03)],'zy_curt',14,0,0) if 0 else b.fill([(.21*math.cos(math.pi*i/7),-.036,z+.25*math.sin(math.pi*i/7)) for i in range(14)],m)
    for u,v,h in((-5.05,10.35,.95),(-4.45,10.75,.75)):
        b.lathe([(.0,0),(.12,0),(.19,.36),(.17,.36),(0,.33)],'zy_letter',12,u,v);rg=random.Random(int(u*100))
        for i in range(34):
            a,e,l=rg.uniform(0,2*math.pi),rg.uniform(.1,1.),rg.uniform(.75,1.);c=(u+.3*l*math.cos(a)*(1.1-e*.6),v+.3*l*math.sin(a)*(1.1-e*.6),.36+(h-.36)*e);d=(-math.sin(a)*.09,math.cos(a)*.09);t=(math.cos(a)*.11,math.sin(a)*.11,-.05)
            F_=[(c[0]-d[0],c[1]-d[1],c[2]),(c[0]+t[0],c[1]+t[1],c[2]+t[2]),(c[0]+d[0],c[1]+d[1],c[2]),(c[0]-t[0]*.6,c[1]-t[1]*.6,c[2]+.05)];b.face(F_,'zy_leaf');b.face([(p[0],p[1],p[2]-.004) for p in F_[::-1]],'zy_leaf')
        b.cyl(.012,.3,h-.1,'zy_leaf',u,v,5,False)
    for p,a in((pt(5.6,-.25),0),((5.,.25),0)):b.box(p[0]-.17,p[0]+.17,p[1]-.13,p[1]+.13,ZT-BD-.16,ZT-BD+.0,'zy_dark','t')
# ------------------------------------------------------------------ the two canteens
PLACE_ZY=dict(yushu=(622.3,890.7,2.8),zhilan=(760.8,729.1,2.8))                              # P in world metres, turn: satellite (beams of the white frame), 2.5-3.1 deg
VEND=dict(yushu=-23.3,zhilan=-23.6)                                                         # the tube ends in the north wall of 紫19 / 紫22
FILM=dict(                                                                                   # (upper, lower) bay by bay from the stair; window bays have the film above, whole bays below
  yushu=[('zy_clear','zy_purp'),('zy_tealp','zy_clear'),('zy_clear','zy_purp'),('zy_tealp','zy_clear'),('zy_clear','zy_teal'),('zy_tealp','zy_clear'),('zy_clear','zy_purp'),('zy_purp2','zy_clear'),('zy_clear','zy_teal'),('zy_purp2','zy_clear'),('zy_clear','zy_teal'),('zy_tealp','zy_clear')],
  zhilan=[('zy_clear','zy_teal'),('zy_clear','zy_clear'),('zy_clear','zy_olive'),('zy_amber','zy_clear'),('zy_clear','zy_amber'),('zy_tealp','zy_clear'),('zy_clear','zy_olive'),('zy_bluep','zy_clear'),('zy_clear','zy_blue'),('zy_bluep','zy_clear')])
def local(kind,x,y):
    """world -> u,v (for the ground patches)"""
    a,c,t=PLACE_ZY[kind];t=math.radians(t);x-=a;y-=c;return x*math.cos(t)+y*math.sin(t),-x*math.sin(t)+y*math.cos(t)
def canteen(kind):
    def f(s):
        global ZF,G
        ZF=ZFK[kind];G=-ZF                                                                    # terrace above the street: 芝兰园 stands higher (eye heights of the photos, brick skirt, five risers from the path)
        x,y,A=PLACE_ZY[kind];b,lv,rng=s.b,s.lv,s.rng;s.A=A;t=math.radians(A);dx,dy=x-s.cx,y-s.cy
        with b.at(dx*math.cos(t)+dy*math.sin(t),-dx*math.sin(t)+dy*math.cos(t),ZF):
            body(s,b,kind,lv,rng);frame_(b,kind,lv);terrace(b,kind,lv);stair(b,kind,lv);e=tube(b,VEND[kind],FILM[kind],lv)
            for v in(-4.73,-13.6):posts(b,(2.35,3.53),v,G,3.62,lv,1.6 if v>-5 else 1.6)
            if lv>=0:                                                                        # way from the tube to the first floor (hidden between tube and wall, inferred)
                b.box(4.2,U,1.2,3.4,3.7,3.9,'zy_metal','e');b.box(4.2,U,1.2,3.4,6.1,6.25,'zy_metal','e')
                with edge(b,(4.3,1.25),(U,1.25)):q(b,0,U-4.3,3.9,6.1,0,'zy_clear')
                with edge(b,(U,3.35),(4.3,3.35)):q(b,0,U-4.3,3.9,6.1,0,'zy_clear')
            if kind=='yushu':vestibule(b,lv,'玉树园');pylon(b,lv);lv>0 and clutter_y(b)
            else:
                pavilion(b,lv);column(b,(0,0),0 if lv<0 else 3.9,ZT+.02,'zyt_cream',.95,.68)
                if lv>=0:                                                                        # places and outlines read off the photo of 2026 [A], checked on E
                    zr=ground_z(-12.5,-3.6)-.1
                    rock(b,-12.35,-3.6,zr,.62,.8,1.02,'zyt_rock',3,lv,-64,(.26,0),-.3,(1.12,1.14,1.05,.98,.86,.5),8);rock(b,-12.7,-2.95,zr,.4,.45,.55,'zyt_rock',11,lv,-50,(.1,0),-.3,(1.15,1.1,1.,.8,.5),5)
                    rock(b,-12.75,-4.72,zr,.42,.5,.95,'zyt_rockt',8,lv,-60,(-.12,0),.1,(1.02,1.08,1.1,1.,.92,.6),6);rock(b,-13.75,-3.1,zr,.5,.4,.46,'zyt_rock',5,lv,-62,(0,0),.05,(1,1.02,1.,.92,.75),4);yard(b,lv)
    return f
yushu,zhilan=canteen('yushu'),canteen('zhilan')
def build():
    """preview: the two canteens alone"""
    O=[]
    for i,f in((226936600,yushu),(226936599,zhilan)):
        if os.environ.get('Z_ONLY') and str(i) not in os.environ['Z_ONLY']:continue
        s=Bld(i,LV);s.courts=[];f(s);print('STAT',i,len(s.b.f),flush=True);O.append(s.done())
    return O
