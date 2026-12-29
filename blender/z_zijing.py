"""紫荆 student quarter: apartments 1-23, 紫荆园, 桃李园, 玉树园, 芝兰园, C楼, 气膜馆, 节水基地 and the sheds between them.
Plans: OSM outline + satellite; fronts: photos in ref/bld_student, ref/z_zijing, ref/bikes, ref/bld_center (see research/bld_student.md 1-3)."""
from zkit import *
def hx(h,k=1.):return tuple(min(1,k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
PLAIN.update(zj_white=(hx('E4E4DE'),.7,0),zj_joint=(hx('B9BAB6'),.8,0),zj_tan=(hx('BD8E5E'),.6,0),zj_tanj=(hx('A47C54'),.7,0),zj_band=(hx('8C8E8C'),.75,0),zj_slab=(hx('CFCEC6'),.8,0),zj_eave=(hx('BDBBB1'),.75,0),zj_under=(hx('55565A'),.9,0),
  zj_roofg=(hx('4A5058'),.55,.1),zj_roofr=(hx('643A37'),.65,0),zj_frame=(hx('23282A'),.4,.2),zj_rail=(hx('8F979C'),.4,.5),zj_door=(hx('3A3D3E'),.5,.2),zj_wall2=(hx('EBE8DE'),.75,0),zj_tray=(hx('DDD6C2'),.75,0),zj_louv=(hx('B4AD9C'),.7,0),zj_louvd=(hx('8E887B'),.8,0),zj_groove=(hx('77787A'),.8,0),
  zj_green=(hx('979C72'),.85,0),zj_greenl=(hx('C6C99C'),.8,0),zj_wmemb=(hx('D9D9D4'),.7,0),zj_steelw=(hx('DAD7CC'),.55,.1),zj_strip=(hx('B3BBC0'),.5,.2),zj_brick=(hx('975742'),.8,0),zj_brickd=(hx('72402F'),.8,0),zj_bluegl=(hx('2C4E80'),.06,.1),zj_tileg=(hx('7F878C'),.5,0),zj_tilel=(hx('A7AAA4'),.5,0),zj_tilej=(hx('6C7276'),.7,0),
  zj_reddoor=(hx('7C211D'),.5,0),zj_stone=(hx('CDCFCC'),.6,.05),zj_stonej=(hx('9C9F9D'),.8,0),zj_stoned=(hx('A9ABA9'),.7,0),zj_purple=(hx('482B74'),.15,0),zj_teal=(hx('46918A'),.12,0),zj_clear=(hx('8EA3A8'),.08,.1),zj_cream=(hx('E3DDCB'),.6,0),zj_membc=(hx('B9B19C'),.6,0),zj_dteal=(hx('2B4F5B'),.6,0),zj_timber=(hx('9A7A50'),.7,0),zj_ctblue=(hx('1E4DA0'),.5,0),zj_sheet=(hx('A9B4BA'),.5,.3),zj_shblue=(hx('3C5AA8'),.5,.1),
  zj_p0=(hx('2F1C55'),.4,0),zj_p1=(hx('33306A'),.4,0),zj_p2=(hx('2F4A7A'),.4,0),zj_p3=(hx('2A6285'),.4,0),zj_p4=(hx('26798C'),.4,0),zj_p5=(hx('2C8E93'),.4,0),zj_c1=(hx('B23A32'),.9,0),zj_c2=(hx('5E7FA8'),.9,0),zj_c3=(hx('D8CDB6'),.9,0),zj_c4=(hx('2F3540'),.9,0),zj_seam=(hx('C9C8BC'),.6,.1),zj_poster=(hx('3F857F'),.4,0))
# ------------------------------------------------------------------ helpers
def q(b,x0,x1,z0,z1,y,m):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,P,z,m):b.fill([(x,y,z) for x,y in P],m)
def under(b,P,z,m):b.fill([(x,y,z) for x,y in P][::-1],m)
def home(s,A=0):
    """building frame turned to angle A; returns world -> local"""
    s.A=A;c,n=math.cos(math.radians(A)),math.sin(math.radians(A));return lambda x,y:((x-s.cx)*c+(y-s.cy)*n,-(x-s.cx)*n+(y-s.cy)*c)
def ring(i):r=[tuple(p) for p in BLD[i]['outer'][0]][:-1];return r if area(r)>0 else r[::-1]
def lerp(p,r,t):return (p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t)
def gls(rng,c=.18):t=rng.random();return 'glass_c' if t<c else 'glass_b' if t<.5 else 'glass'
def pane2(b,x0,x1,z0,z1,y,lv,rng,fr='zj_frame',cols=2,tr=0,g=None,f=.055):
    g=g or gls(rng)
    if lv<=0:q(b,x0,x1,z0,z1,y,g);return
    if lv==1:
        q(b,x0,x1,z0,z1,y,fr);w=(x1-x0-f)/cols
        for i in range(cols):q(b,x0+f+w*i,x0+w*(i+1),z0+f,(z1-tr if tr else z1)-f,y-.028,g)
        if tr:q(b,x0+f,x1-f,z1-tr+f*.3,z1-f,y-.028,g)
        return
    q(b,x0,x1,z0,z1,y,g)
    for a,k in((x0,'w'),(x1-f,'e')):b.box(a,a+f,y-.06,y,z0,z1,fr,'nbt'+k)
    for a,k in((z0,'b'),(z1-f,'t')):b.box(x0+f,x1-f,y-.06,y,a,a+f,fr,'nwe'+k)
    for i in range(1,cols):x=x0+(x1-x0)*i/cols;b.box(x-f*.45,x+f*.45,y-.055,y,z0+f,z1-f,fr,'nbt')
    if tr:b.box(x0+f,x1-f,y-.05,y,z1-tr-f*.4,z1-tr+f*.4,fr,'nwe')
def hole(b,x0,x1,z0,z1,m,ops,lv,rng,rev=.15,fr='zj_frame',y=0):
    """wall strip with windows (xa,xb,za,zb,cols,transom)"""
    if lv<0:
        q(b,x0,x1,z0,z1,y,m)
        for o in ops:q(b,o[0],o[1],o[2],o[3],y-.04,gls(rng))
        return
    x=x0
    for o in sorted(ops):
        q(b,x,o[0],z0,z1,y,m);q(b,o[0],o[1],z0,o[2],y,m);q(b,o[0],o[1],o[3],z1,y,m);x=o[1];r=y+(rev if lv>0 else 0)
        if lv>0:
            b.face([(o[0],y,o[2]),(o[0],r,o[2]),(o[0],r,o[3]),(o[0],y,o[3])],m);b.face([(o[1],r,o[2]),(o[1],y,o[2]),(o[1],y,o[3]),(o[1],r,o[3])],m)
            b.face([(o[0],y,o[2]),(o[1],y,o[2]),(o[1],r,o[2]),(o[0],r,o[2])],m);b.face([(o[0],r,o[3]),(o[1],r,o[3]),(o[1],y,o[3]),(o[0],y,o[3])],m)
        pane2(b,o[0],o[1],o[2],o[3],r,lv,rng,fr,o[4] if len(o)>4 else 2,o[5] if len(o)>5 else 0)
    q(b,x,x1,z0,z1,y,m)
def acu(b,x,y,z,face=-1):
    """split unit, x centre, back at y"""
    b.box(x-.4,x+.4,y-.34,y-.02,z,z+.56,'acbox','n');b.face([(x-.1+.21*math.cos(t*math.pi/4),y-.345,z+.28+.21*math.sin(t*math.pi/4)) for t in range(8)],'grille')
def flatroof(b,P,z,m,ph=1.,wall='zj_wall2',cop='zj_slab',t=.25):
    """roof surface and parapet inside an outline whose walls stop at z+ph"""
    top(b,P,z,m);b.sweep(P,[(0,z+ph-.12),(.06,z+ph-.1),(.06,z+ph),(-t,z+ph),(-t,z)],cop,True)
def signplate(b,x,y,z,t,h,m='zj_p1',tm='white',w=None):
    w=w or len(t)*h*1.12+.3;b.box(x-w/2,x+w/2,y-.06,y,z,z+h*1.5,m,'n')
    if LV>0:text(b,t,x,y-.06,z+h*.35,h,tm,'/System/Library/Fonts/Hiragino Sans GB.ttc',.03,1.05)
# ------------------------------------------------------------------ Z1: zigzag blocks 1-13
Z0,H1,TW,TD=2.6,3.1,3.7,1.9
OV=.5
def loggia(b,xa,xb,k,z,H,solid,lv,rng,wm,k0,s0=0,s1=0):
    """recessed balcony between xa and xb, floor z"""
    a,c=z+.22,z+H-.22;r=1.35;G='zj_band'
    q(b,xa,xb,z-.22,a,0,G)
    if lv<1:
        q(b,xa,xb,a,c,0,'glass' if lv<0 else 'zj_door')
        if lv==0 and not k0:q(b,xa,xb,a,a+(.78 if solid else .3),-.05,G)
        return
    ya,yb=xa+s0*r,xb-s1*r;b.face([(xa,0,a),(xb,0,a),(yb,r,a),(ya,r,a)],G);b.face([(ya,r,c),(yb,r,c),(xb,0,c),(xa,0,c)],'zj_slab')
    # side walls 5 cm inside the bay line: they must not share a plane with the gable or the next loggia
    e=.05;b.face([(xa+e,0,a),(ya+e,r,a),(ya+e,r,c),(xa+e,0,c)],wm);b.face([(yb-e,r,a),(xb-e,0,a),(xb-e,0,c),(yb-e,r,c)],wm);q(b,xa,xa+e,a,c,0,wm);q(b,xb-e,xb,a,c,0,wm)
    q(b,ya,yb,a,c,r,wm);w=xb-xa;e=rng.choice((-1,1));e=1 if s0 else -1 if s1 else e;d=xa+.2 if e<0 else xb-1.75;pane2(b,d,d+1.55,a+.02,a+2.2,r-.05,min(lv,1),rng,'zj_frame',2,.45)
    if not k0:
        if solid:b.box(xa,xb,0,.12,a,a+.78,G,'bwe');b.box(xa,xb,-.02,.04,a+.86,a+.92,'zj_rail','nwe')
        else:
            for h in((.3,.52,.74,.95) if lv>1 else (.5,.95)):b.box(xa,xb,.0,.045 if h<.9 else .06,a+h-.02,a+h+.03,'zj_rail','nwe')
            for i in range(3 if lv>1 else 2):x=xa+.06+(w-.12)*i/(2 if lv>1 else 1);b.box(x-.025,x+.025,.0,.05,a,a+.95,'zj_rail','nbt')
    if rng.random()<.72 and lv>0:
        y=.75;s=xa+.02 if e>0 else xb-.36;b.box(s,s+.34,y-.4,y+.4,a+1.55,a+2.1,'acbox','')
    if rng.random()<.75 and lv>1:
        x=xa+.25;zt=c-.35;b.box(xa,xb,.42,.45,zt,zt+.03,'steel','nwe')
        while x<xb-.5:
            ww=rng.uniform(.22,.5);hh=rng.uniform(.5,.95)
            if rng.random()<.7:q(b,x,x+ww,zt-hh,zt,.43,rng.choice(('zj_c1','zj_c2','zj_c3','zj_c4','zj_c4','zj_c2','white')))
            x+=ww+.06
def facade1(b,x0,x1,ns,front,lv,rng,t0,nt,skip_top=False,H=H1,tall=False,mit=(0,0)):
    """one long side in its own frame: x along the wall from x0 to x1, -y outside. Returns the number of units"""
    n=max(1,round((x1-x0)/8.1));w=(x1-x0)/n;hv=(w-TW)/2;ze=Z0+ns*H+.25;fw=ns-(1 if skip_top else 0)
    for u in range(n):
        ty='a' if tall else 'ab'[(t0+u)%2];xs=x0+u*w
        with b.at(xs,0,0):
            for i,(p,r) in enumerate((((hv,0),(hv+TW/2,-TD)),((hv+TW/2,-TD),(hv+TW,0)))):
                L=math.dist(p,r)
                with edge(b,p,r):
                    zb=0 if front and ty=='a' else Z0-.42
                    if lv<0:
                        zt=Z0+min(nt,fw)*H;q(b,0,L,zb,zt,0,'zj_tan');q(b,0,L,zt,Z0+fw*H+(0 if skip_top else -.17),0,'zj_white')
                        for k in range(fw):z=Z0+k*H;q(b,L*.28,L*.72,z+.85,z+2.45,-.05,'glass')
                        continue
                    q(b,0,L,zb,Z0-.22,0,'zj_tan')
                    if zb==0:b.face([(L,.14,0),(0,.14,0),(0,.14,2.2),(L,.14,2.2)],'zj_slab');b.face([(0,.14,0),(0,0,0),(0,0,2.2),(0,.14,2.2)] if i==0 else [(L,0,0),(L,.14,0),(L,.14,2.2),(L,0,2.2)],'zj_tan')
                    for k in range(fw):
                        z=Z0+k*H;m='zj_tan' if k<nt else 'zj_white';q(b,0,L,z-.22,z+.22,0,'zj_band')
                        if ty=='a':ww,xc=1.2,L*.5
                        else:ww,xc=(.72,L*.62) if i==0 else (1.2,L*.4)
                        zs=.36 if tall and i==0 else .88;ze_=2.75 if tall and i==0 else 2.45;ww=1.5 if tall and i==0 else ww
                        hole(b,0,L,z+.22,z+H-.22,m,[] if tall and i else [(xc-ww/2,xc+ww/2,z+zs,z+ze_,2 if ww>1 else 1,.9 if tall and i==0 else .42)],lv,rng)
                        if lv>1 and not tall:
                            for g in(.72,1.68,2.66) if k>=nt else (.55,1.1,1.65,2.2,2.72):
                                for a,c in((0,xc-ww/2-.02),(xc+ww/2+.02,L)) if .88<g<2.45 else ((0,L),):q(b,a,c,z+g-.012,z+g+.012,-.006,'zj_joint' if k>=nt else 'zj_tanj')
                        if ty=='a' and k>=nt and lv>0 and not tall:b.box(xc-.85,xc+.85,-.42,0,z+.3,z+.62,'zj_slab','n')
                    if not skip_top:q(b,0,L,Z0+fw*H-.22,ze-.4,0,'zj_white')
            for sd in(0,1):
                xa,xb=(0,hv) if sd==0 else (hv+TW,w)
                if lv<0:
                    zt=Z0+min(nt,fw)*H;q(b,xa,xb,Z0-.42,zt,0,'zj_tan');q(b,xa,xb,zt,Z0+fw*H+(0 if skip_top else -.17),0,'zj_white')
                    for k in range(fw):z=Z0+k*H;q(b,xa+.1,xb-.1,z+(.9 if ty=='a' else .95),z+2.6 if ty=='a' else z+2.3,-.05,'glass') if ty=='a' else q(b,(xa+xb)/2-.4,(xa+xb)/2+.4,z+.95,z+2.3,-.05,'glass')
                    continue
                q(b,xa,xb,Z0-.42,Z0-.22,0,'zj_band')
                for k in range(fw):
                    z=Z0+k*H;m='zj_tan' if k<nt else 'zj_white'
                    if ty=='a':loggia(b,xa,xb,k,z,H,k<nt,lv,rng,m,k==0 and front,mit[0] if u==0 and sd==0 else 0,mit[1] if u==n-1 and sd==1 else 0);continue
                    q(b,xa,xb,z-.22,z+.22,0,'zj_band');wx=xa+.42 if sd==0 else xb-1.17;hole(b,xa,xb,z+.22,z+H-.22,m,[(wx,wx+.75,z+.95,z+2.4,1,.42)],lv,rng)
                    if lv>0:v=xb-.5 if sd==0 else xa+.3;q(b,v,v+.22,z+2.42,z+2.6,-.02,'grille')
                if not skip_top:q(b,xa,xb,Z0+fw*H-.22,ze-.4,0,'zj_white')
            # eave slab follows the zigzag
            if not skip_top:
                P=[(0,-OV),(hv-.3,-OV),(hv+TW/2,-TD-OV-.12),(hv+TW+.3,-OV),(w,-OV)]
                for p,r in zip(P,P[1:]):b.face([(*p,ze-.4),(*r,ze-.4),(*r,ze+.04),(*p,ze+.04)],'zj_eave')
                if lv>=0:
                    b.face([(*p,ze-.4) for p in P[1:4]][::-1],'zj_eave');b.face([(0,0,ze-.4),(w,0,ze-.4),(w,-OV,ze-.4),(0,-OV,ze-.4)],'zj_eave')
                b.face([(*p,ze+.04) for p in P[1:4]],'zj_eave')
                if u==0:b.face([(-.45,0,ze-.4),(-.45,-OV,ze-.4),(-.45,-OV,ze+.04),(-.45,0,ze+.3)],'zj_eave');b.face([(-.45,-OV,ze-.4),(0,-OV,ze-.4),(0,-OV,ze+.04),(-.45,-OV,ze+.04)],'zj_eave');b.face([(-.45,0,ze-.4),(0,0,ze-.4),(0,-OV,ze-.4),(-.45,-OV,ze-.4)],'zj_eave')
                if u==n-1:b.face([(w+.45,-OV,ze-.4),(w+.45,0,ze-.4),(w+.45,0,ze+.3),(w+.45,-OV,ze+.04)],'zj_eave');b.face([(w,-OV,ze-.4),(w+.45,-OV,ze-.4),(w+.45,-OV,ze+.04),(w,-OV,ze+.04)],'zj_eave');b.face([(w,0,ze-.4),(w+.45,0,ze-.4),(w+.45,-OV,ze-.4),(w,-OV,ze-.4)],'zj_eave')
            # terrace over the open ground floor
            if front:
                T=TD+.12;R=[(0,hv+TW/2-.42),(hv+TW/2+.42,w)] if ty=='a' else [(0,w)]
                for a,c in R:
                    q(b,a,c,2.15,3.2,-T,'zj_slab')
                    if lv<0:continue
                    b.face([(a,-T,3.2),(c,-T,3.2),(c,-T+.16,3.2),(a,-T+.16,3.2)],'zj_slab');b.face([(c,-T+.16,Z0),(a,-T+.16,Z0),(a,-T+.16,3.2),(c,-T+.16,3.2)],'zj_slab')
                    b.face([(a,-T,Z0-.42),(a,0,Z0-.42),(c,0,Z0-.42),(c,-T,Z0-.42)],'zj_under')
                    if a>0 or u==0:b.face([(a,-T+.16,2.15),(a,-T,2.15),(a,-T,3.2),(a,-T+.16,3.2)],'zj_slab')
                    if c<w or u==n-1:b.face([(c,-T,2.15),(c,-T+.16,2.15),(c,-T+.16,3.2),(c,-T,3.2)],'zj_slab')
                    if lv>0:
                        b.box(a+.1,c-.1,-T+.02,-T+.09,3.5,3.57,'zj_rail','')
                        m=max(2,int((c-a)/1.6))
                        for i in range(m+1):x=a+.12+(c-a-.3)*i/m;b.box(x,x+.05,-T+.03,-T+.08,3.2,3.5,'zj_rail','bt')
                top(b,[(0,-T+.16),(w,-T+.16),(w,0),(0,0)],Z0-.0,'zj_slab') if lv>=0 else None
                if lv>=0 and ty=='a':under(b,[(R[0][1],-T+.16),(R[1][0],-T+.16),(R[1][0],0),(R[0][1],0)],Z0-.42,'zj_under');q(b,R[0][1],R[1][0],Z0-.42,Z0,-T+.16,'zj_slab')
                g=-T+.16;zg=Z0
            else:
                T=TD+.45;b.face([(0,-T,2.18),(w,-T,2.18),(w,-T,2.55),(0,-T,2.55)],'zj_band');b.face([(0,-T,2.55),(w,-T,2.55),(w,0,2.55),(0,0,2.55)],'zj_band')
                if lv>=0:b.face([(0,0,2.18),(w,0,2.18),(w,-T,2.18),(0,-T,2.18)],'zj_under')
                g=-T;zg=2.55
            if lv>=0:
                if u==0:b.face([(0,0,2.18),(0,g,2.18),(0,g,zg),(0,0,zg)],'zj_slab' if front else 'zj_band')            # ends of the terrace slab
                if u==n-1:b.face([(w,g,2.18),(w,0,2.18),(w,0,zg),(w,g,zg)],'zj_slab' if front else 'zj_band')
                for x in((0.25,w-.25) if u==n-1 else (0.25,)):b.box(x-.25,x+.25,.02,.5,0,2.2,'zj_slab','bt')
                x=hv+TW/2;b.box(x-.22,x+.22,2.9,3.35,0,2.2,'zj_slab','bt')
    return n
def gable1(b,D,gr,ns,ze,zr,lv,rng,nt=2,H=H1,stair=True):
    """end wall in an edge frame, 0..D, ridge at gr; stair glazing in the middle opens like a Y into the gable"""
    e=ze-.1;sl=lambda x:zr-.3-(zr-ze)*(abs(x-gr)/((gr if x<gr else D-gr)+OV));F=2.1;s=1.0
    zt=Z0+nt*H-.22;f0=Z0+ns*H-.5;f1=min(sl(gr-F),sl(gr+F))-.05
    # white field left and right of the strip
    if stair:
        Lp=[(0,zt),(gr-s-.28,zt),(gr-s-.28,f0),(gr-F-.25,f1-.9),(gr-F-.25,sl(gr-F-.25)),(0,sl(0))];Rp=[(gr+s+.28,zt),(D,zt),(D,sl(D)),(gr+F+.25,sl(gr+F+.25)),(gr+F+.25,f1-.9),(gr+s+.28,f0)]
        fr=[(gr-s-.28,0),(gr-s,0),(gr-s,f0),(gr-F,f1-.9),(gr-F,sl(gr-F)-.25),(gr,zr-.6),(gr+F,sl(gr+F)-.25),(gr+F,f1-.9),(gr+s,f0),(gr+s,0),(gr+s+.28,0),(gr+s+.28,f0),(gr+F+.25,f1-.9),(gr+F+.25,sl(gr+F+.25)),(gr,zr-.3),(gr-F-.25,sl(gr-F-.25)),(gr-F-.25,f1-.9),(gr-s-.28,f0)]
        b.fill([(x,0,z) for x,z in fr],'zj_band')
    else:Lp=[(0,zt),(D,zt),(D,sl(D)),(gr,zr-.3),(0,sl(0))];Rp=None
    for P in(Lp,Rp):
        if P:b.fill([(x,0,z) for x,z in P],'zj_white')
    for a,c in((0,gr-s-.28),(gr+s+.28,D)) if stair else ((0,D),):
        q(b,a,c,zt-.42,zt,0,'zj_band');q(b,a,c,0,zt-.42,0,'zj_tan')
        if lv>=0:b.face([(c,.2,0),(a,.2,0),(a,.2,2.2),(c,.2,2.2)],'zj_slab')
        if lv>=0:
            for k in range(ns):
                z=Z0+k*H
                for i in range(3):
                    x=(a+c)/2+(i-1)*1.35+(.35 if a==0 else -.35)
                    if lv>0:b.box(x-.36,x+.36,-.06,0,z+1.25,z+1.97,'zj_band','n')
                    q(b,x-.25,x+.25,z+1.36,z+1.86,-.07,'glass')
    if stair:
        y=.12 if lv>0 else -.02
        if lv>=0:b.face([(gr+s+.28,.2,0),(gr-s-.28,.2,0),(gr-s-.28,.2,2.2),(gr+s+.28,.2,2.2)],'zj_door')
        b.fill([(gr-s,y,0),(gr+s,y,0),(gr+s,y,f0),(gr+F,y,f1-.9),(gr+F,y,sl(gr+F)-.25),(gr,y,zr-.6),(gr-F,y,sl(gr-F)-.25),(gr-F,y,f1-.9),(gr-s,y,f0)],'glass_b')
        if lv>0:
            for e in(-1,1):
                for A_,B_ in(((s,0),(s,f0)),((s,f0),(F,f1-.9)),((F,f1-.9),(F,sl(gr+e*F)-.25)),((F,sl(gr+e*F)-.25),(0,zr-.6))):
                    f=[(gr+e*A_[0],0,A_[1]),(gr+e*A_[0],.12,A_[1]),(gr+e*B_[0],.12,B_[1]),(gr+e*B_[0],0,B_[1])];b.face(f if e<0 else f[::-1],'zj_band')
        if lv>=0:
            for k in range(ns):
                z=Z0+k*H
                if z+.35<f0:b.box(gr-s,gr+s,y-.04,y,z-.35,z+.35,'zj_band','nwe')
                if lv>0:
                    for g in(1.1,1.85):b.box(gr-s,gr+s,y-.05,y,z+g-.03,z+g+.03,'zj_frame','nwe')
            if lv>0:
                b.box(gr-.03,gr+.03,y-.05,y,Z0,zr-.7,'zj_frame','nbt')
                for x in(-.55,.55):b.box(gr+x-.025,gr+x+.025,y-.05,y,Z0,f0+.5,'zj_frame','nbt')
                for z in(f0+.4,f0+1.3,f0+2.2):
                    ww=min(F,s+(z-f0)*(F-s)/max(.1,f1-.9-f0))
                    if z<f1:b.box(gr-ww,gr+ww,y-.05,y,z-.03,z+.03,'zj_frame','nwe')
def z1(num,ends=(0,0),red=False,annex=(0,0),h=7.8,NS=7,shift=0,seven=False):
    def f(s):
        W=home(s);b,lv,rng=s.b,s.lv,s.rng;P=[W(*p) for p in OUT1[s.id]];R='zj_roofr' if red else 'zj_roofg';mid=lambda p,r:((p[0]+r[0])/2,(p[1]+r[1])/2)
        C=[mid(P[0],P[3]),mid(P[1],P[2])] if len(P)==4 else [mid(P[0],P[5]),mid(P[1],P[4]),mid(P[2],P[3])]
        S=[(C[i],C[i+1]) for i in range(len(C)-1)];ang=[math.atan2(r[1]-p[1],r[0]-p[0]) for p,r in S];th=(ang[1]-ang[0]) if len(S)>1 else 0;tn=math.tan(th/2);cnt=0
        for i,(p,r) in enumerate(S):
            L=math.dist(p,r);first,last=i==0,i==len(S)-1;EA=ends[0] if first else 0;EB=ends[1] if last else 0
            f0=(lambda y:0.) if first else (lambda y:y*tn);f1=(lambda y:L) if last else (lambda y:L-y*tn)
            sec=[]
            if EA:sec.append((f0,(lambda y,e=EA:e),NS-1,True,False,-1.9))
            sec.append(((lambda y,e=EA:e) if EA else f0,(lambda y,e=L-EB:e) if EB else f1,NS,first and not EA,last and not EB,0))
            if EB:sec.append(((lambda y,e=L-EB:e),f1,NS-1,False,True,-1.9))
            with b.at(p[0],p[1],0,math.degrees(ang[i])):
                for a,c,ns,fa,fb,yr in sec:
                    ze=Z0+ns*H1+.25;Y=h+OV;zr=ze+.5*Y+(0 if yr else .1)
                    ba,bb=i>0 and a is f0,not last and c is f1;mf,mb=max(0,tn),max(0,-tn)
                    with b.at(0,-h,0):n=facade1(b,a(-h),c(-h),ns,True,lv,rng,cnt,2,seven,tall=bool(yr) and num in(1,4),mit=(ba*mf,bb*mf))
                    with b.at(0,h,0,180):facade1(b,-c(h),-a(h),ns,False,lv,rng,cnt+n-1,3,mit=(bb*mb,ba*mb))
                    cnt+=n
                    o0=.45 if (fa or (a(0)>0 and EA)) else 0;o1=.45 if (fb or EB) else 0
                    if yr:o0,o1=(.45,0) if fa else (0,.45)
                    x0=lambda y:a(y)-o0;x1=lambda y:c(y)+o1;zz=ze+.04
                    if not seven:b.face([(x0(-Y),-Y,zz),(x1(-Y),-Y,zz),(x1(yr),yr,zr),(x0(yr),yr,zr)],R)
                    else:seven_top(b,x0,x1,h,ze,zr,R,lv,rng,c(0)-a(0))
                    b.face([(x1(Y),Y,zz),(x0(Y),Y,zz),(x0(yr),yr,zr),(x1(yr),yr,zr)],R)
                    if lv>=0:ridge(b,(x0(yr),yr,zr),(x1(yr),yr,zr),.13,R)
                    if lv>0 and not seven: # standing seams
                        N=int((c(0)-a(0))/(1.2 if lv>1 else 2.4))
                        for sg,ya in((-1,-Y),(1,Y)):
                            for j in range(1,N):
                                t=j/N;pa=x0(ya)+(x1(ya)-x0(ya))*t;pr=x0(yr)+(x1(yr)-x0(yr))*t;k=.035
                                A,Bq=V((pa,ya,zz)),V((pr,yr,zr));up=V((0,0,.06));dx=V((k if sg<0 else -k,0,0))
                                b.face([A-dx,A+up,Bq+up,Bq-dx],R);b.face([A+up,A+dx,Bq+dx,Bq+up],R)
                    # ends: gable walls and verges
                    for on,x,sg in((o0,a(0),-1),(o1,c(0),1)):
                        if not on:continue
                        xo=x+sg*on
                        with edge(b,(x,h if sg<0 else -h),(x,-h if sg<0 else h)):
                            gr=(h-yr) if sg<0 else (h+yr)
                            if (sg<0 and fa) or (sg>0 and fb):gable1(b,2*h,gr,ns,ze,zr,lv,rng)
                            else:zl=Z0+(NS-1)*H1-.3;b.fill([(0,0,zl),(2*h,0,zl),(2*h,0,ze),(h,0,zr-.25),(0,0,ze)],'zj_white')
                            with b.at(0,-on,0):
                                for A,Bq in(((-OV,zz),(gr,zr)),((gr,zr),(2*h+OV,zz))):
                                    b.face([(A[0],0,A[1]-.4),(Bq[0],0,Bq[1]-.4),(Bq[0],0,Bq[1]+.03),(A[0],0,A[1]+.03)],'zj_eave');b.face([(A[0],on,A[1]-.4),(Bq[0],on,Bq[1]-.4),(Bq[0],0,Bq[1]-.4),(A[0],0,A[1]-.4)],'zj_eave')
                    # pair of long gabled dormers on the rear slope of the end sections
                    if yr:
                        xm=(a(0)+c(0))/2;sl=(zr-zz)/(Y-yr)
                        for dx in(-2.75,2.75):
                            y0,y1=h-1.6,yr+1.7;w2=1.75;zf=zz+(Y-y0)*sl;zd=zz+(Y-y1)*sl;zc=zd+.05
                            X=xm+dx;b.face([(X+w2,y0,zf-.2),(X-w2,y0,zf-.2),(X-w2,y0,zc-.7),(X,y0,zc),(X+w2,y0,zc-.7)],'zj_white')
                            for g in(-1,1):
                                e=[(X+g*w2,y0,zf-.2),(X+g*w2,y0,zc-.7),(X+g*w2,yr+3.2,zc-.7)];b.face(e if g>0 else e[::-1],'zj_white')
                                e=[(X+g*(w2+.2),y0+.25,zc-.76),(X,y0+.25,zc+.04),(X,y1,zc+.04),(X+g*(w2+.2),y1+1.5,zc-.76)];b.face(e if g>0 else e[::-1],R)
                            if lv>0:
                                with b.at(X,y0,0,180):q(b,-1.2,1.2,zf+.1,zc-.85,-.02,'zj_louvd')
                # open ground floor: ceiling, cores
                xa,xb=f0(-h),f1(-h);xc,xd=f1(h),f0(h);under(b,[(xa,-h),(xb,-h),(xc,h),(xd,h)],2.2,'zj_under')
                if lv<0:b.box(max(xa,xd)+1,min(xb,xc)-1,-h+3,h-3,0,2.2,'zj_under','bt')
                else:
                    x=max(xa,xd)+4;e=min(xb,xc)-3
                    while x<e-3:
                        y=min(e,x+rng.uniform(9,15));b.box(x,y,-2.7,2.7,0,2.2,'zj_slab','bt')
                        if lv>0:
                            for d in(x+1.5,(x+y)/2):b.box(d,d+1.5,-2.76,-2.7,0,2.05,'zj_door','nb');b.box(d,d+1.5,2.7,2.76,0,2.05,'zj_door','sb')
                        x=y+3.2
                # number plate and glazed entrance hall under the building, at the road-side end
                if (i==0 and ROAD.get(num,0)==0) or (last and ROAD.get(num,0)==1):
                    x=5.5 if ROAD.get(num,0)==0 else L-5.5
                    if lv>=0:
                        b.box(x-2.4,x+2.4,-h+.7,-2.7,0,2.2,'glass_b','bt')
                        if lv>0:
                            with b.at(x,-h+.7,0):
                                for t in(-2.4,-1.2,0,1.2,2.4):b.box(t-.04,t+.04,-.06,0,0,2.2,'zj_frame','nbt')
                                b.box(-2.4,2.4,-.07,0,1.95,2.2,'zj_frame','n')
                    if lv>=0:
                        with b.at(x,-h-TD-.12,0):signplate(b,0,0,2.38,'紫荆公寓%d号楼'%num,.42)
                # two-storey concrete balcony frame standing in front of the outer gable
                for on,x,sg in((annex[0] and first,0,-1),(annex[1] and last,L,1)):
                    if not on:continue
                    xo=x+sg*3.4;x_0,x_1=min(x,xo),max(x,xo);ya,yb=-h-TD-.3,-.4;kw='w' if sg>0 else 'e'
                    for k in range(3):
                        z=Z0+k*H1-.22;b.box(x_0,x_1,ya,yb,z,z+.24,'zj_band' if k else 'zj_slab','')
                        hh=.95 if k else .55;b.box(x_0,x_1,ya,ya+.14,z+.24,z+.24+hh,'zj_band' if k else 'zj_slab',kw+'b');b.box(*((xo-.14,xo) if sg>0 else (xo,xo+.14)),ya+.14,yb,z+.24,z+.24+hh,'zj_band' if k else 'zj_slab','b')
                        if lv>0:b.box(x_0,x_1,ya+.03,ya+.09,z+.24+hh+.25,z+.24+hh+.31,'zj_rail','')
                    for y in(ya,yb-.4):b.box(*((xo-.4,xo) if sg>0 else (xo,xo+.4)),y,y+.4,0,Z0+2*H1,'zj_band','b')
        if seven:seven_back(b,S[0],h,ang[0],NS,lv,rng)
    return f
def seven_top(b,x0,x1,h,ze,zr,R,lv,rng,L):
    """block 7, street side: the top storey steps back into four terraces, the roof comes down between them"""
    n=max(1,round(L/8.1));w=L/n;Y=h+OV;zz=ze+.04;sl=(zr-zz)/Y;d=3.4;zf=Z0+(round((ze-.25-Z0)/H1)-1)*H1;X=0.;k=0;T=[]
    while k+1<n:T.append((w*(k+.5)-.6,w*(k+1.5)+.6));k+=2
    x=x0(0)
    for a,c in T+[(x1(0),None)]:
        b.face([(x,-Y,zz),(a,-Y,zz),(a,0,zr),(x,0,zr)],R);b.face([(x,-Y,ze-.35),(a,-Y,ze-.35),(a,-Y,zz),(x,-Y,zz)],'zj_eave');b.face([(x,-h,ze-.35),(a,-h,ze-.35),(a,-Y,ze-.35),(x,-Y,ze-.35)],'zj_eave')
        for v,o in((x,1),(a,-1)):b.face([(v,-h,ze-.35),(v,-Y,ze-.35),(v,-Y,zz),(v,-h,zz+sl*OV)][::o],'zj_eave')
        p0,p1=max(x,0),min(a,L);hole(b,p0,p1,zf-.22,ze-.3,'zj_white',[((p0+p1)/2-1.1,(p0+p1)/2+1.1,zf+.9,zf+2.4,3,.4)] if p1-p0>3 else [],lv,rng,y=-h)
        if c is None:break
        yb=-h+d;zc=zz+sl*(d+OV);b.face([(a,yb-.4,zc-.4*sl),(c,yb-.4,zc-.4*sl),(c,0,zr),(a,0,zr)],R);b.face([(a,yb-.4,zc-.75),(c,yb-.4,zc-.75),(c,yb-.4,zc-.4*sl),(a,yb-.4,zc-.4*sl)],'zj_eave');b.face([(a,yb,zc-.75),(c,yb,zc-.75),(c,yb-.4,zc-.75),(a,yb-.4,zc-.75)],'zj_eave')
        m=(a+c)/2;hole(b,a,c,zf-.1,zc-.3,'zj_white',[(m-3,m-1,zf+.05,zf+2.3,2,.4),(m+1,m+3,zf+.05,zf+2.3,2,.4)],lv,rng,y=yb)
        b.face([(a,-h,zf),(a,yb,zf),(a,yb,zc),(a,-h,zz+sl*OV)],'zj_white');b.face([(c,yb,zf),(c,-h,zf),(c,-h,zz+sl*OV),(c,yb,zc)],'zj_white')
        x=c
    # terrace floor and the zigzag parapet
    hv=(w-TW)/2;P=[(0,-h)]
    for k in range(n):P+=[(w*k+hv,-h),(w*k+w/2,-h-TD),(w*k+hv+TW,-h)]
    P.append((L,-h));top(b,P+[(L,-h+d),(0,-h+d)],zf-.02,'zj_band')
    for p,r in zip(P,P[1:]):
        if math.dist(p,r)>.01:
            with edge(b,p,r):b.box(0,math.dist(p,r),0,.18,zf-.22,zf+.85,'zj_band','we')
def seven_back(b,sg,h,A,NS,lv,rng):
    """block 7, rear: two glazed stair towers with steep single-pitch roofs rising outwards"""
    p,r=sg;L=math.dist(p,r);ze=Z0+NS*H1+.25
    with b.at(p[0],p[1],0,math.degrees(A)):
        for x in(L*.18,L*.72):
            with b.at(x,h,0,180):
                w,o=1.9,3.1;zt=ze+3.0;zb=ze+1.0
                for k in range(NS+1):
                    z=Z0+k*H1;t=min(z+H1,ze+.9);
                    if k==NS:z=Z0+NS*H1;t=ze+1.
                    pv=[(-w,0),(-w,-o),(w,-o),(w,0)]
                    for a,c in zip(pv,pv[1:]):
                        ll=math.dist(a,c)
                        with edge(b,a,c):q(b,0,ll,z,min(z+1.25,t),0,'zj_white' if k%2 or k>2 else 'zj_tan');q(b,0,ll,min(z+1.25,t),t,0,'glass_b')
                b.face([(w,0,0),(-w,0,0),(-w,0,Z0),(w,0,Z0)],'zj_slab');q(b,-w,w,0,Z0,-o,'zj_slab');b.face([(-w,0,0),(-w,-o,0),(-w,-o,Z0),(-w,0,Z0)],'zj_slab');b.face([(w,-o,0),(w,0,0),(w,0,Z0),(w,-o,Z0)],'zj_slab')
                q(b,-w,w,ze+1,zt-.1,-o,'glass_b')
                for e in(-1,1):
                    f=[(e*w,-o,ze+1),(e*w,4,ze+1),(e*w,-o,zt-.1)];b.face(f if e>0 else f[::-1],'glass_b')
                a=[(-w-.5,-o-1.1,zt+.35),(w+.5,-o-1.1,zt+.35),(w+.5,4.2,ze+.95),(-w-.5,4.2,ze+.95)];b.face(a,'zj_roofr');b.face([(x_,y_,z_-.18) for x_,y_,z_ in a][::-1],'zj_eave')
                for i in range(4):A_,B_=a[i],a[(i+1)%4];b.face([(A_[0],A_[1],A_[2]-.18),(B_[0],B_[1],B_[2]-.18),B_,A_],'zj_eave')
                if lv>0:
                    for t in(-.95,0,.95):b.box(t-.04,t+.04,-o-.05,-o,Z0+1.25,zt-.1,'zj_frame','nbt')
        if lv>=0:
            for x in(L*.3,L*.85,L*.5):b.box(x,x+2,h-4.5,h-3.2,ze+1.2,ze+3.1,'zj_slab','b')
OUT1={i:ring(i) for i in(79696972,79696973,79696974,79696964,79696965,79696966,79696968,79696969,79696955,79696956,79696957,79696958,79696959)}
def order(i,sw):
    """start each outline at the corner nearest to sw (front corner of the west end), CCW"""
    P=OUT1[i];k=min(range(len(P)),key=lambda j:math.dist(P[j],sw));OUT1[i]=P[k:]+P[:k]
_a=lambda i:frame(i)
def _w(i,x,y):return world(i,x,y)
for i_,p_ in((79696972,(-68.2,-28.6)),(79696973,(-58.8,-20.3)),(79696974,(-31,-7.5)),(79696964,(-5.5,-66.9)),(79696965,(-2.4,-78.5)),(79696966,(-2,-78.4)),(79696968,(6.2,-26.1)),(79696969,(-43.7,-8.8)),(79696955,(-33.4,-12.5)),(79696956,(-24,-7.6)),(79696957,(-42.5,-8.6)),(79696958,(-30.4,-8.5)),(79696959,(-18.2,-7.9))):order(i_,_w(i_,*p_))
ROAD={1:1,2:1,3:1,4:0,5:0,6:0,7:0,8:1,9:1,10:1,11:0,12:0,13:0}
# ------------------------------------------------------------------ Z2: the white W, 14-17
G2,H2,N2=2.9,2.8,13;ZT2=G2+N2*H2
def chain(b,xc,lv,rng,n=N2,z0=G2,w=4.5,pr=.98):
    """vertical chain of faceted bay windows"""
    a,c=xc-w/2,xc+w/2;l,r=a+.92,c-.92;e=.14
    if lv<0:
        zt=z0+n*H2-.1
        for p,s in(((l,0),(xc,-pr)),((xc,-pr),(r,0))):
            b.face([(p[0],p[1]-.02,z0),(s[0],s[1]-.02,z0),(s[0],s[1]-.02,zt),(p[0],p[1]-.02,zt)],'zj_tray')
        for k in range(n):
            z=z0+k*H2
            for p,s in(((a,0),(xc,-pr)),((xc,-pr),(c,0))):b.face([(p[0],p[1]-.1,z+.95),(s[0],s[1]-.1,z+.95),(s[0],s[1]-.1,z+2.5),(p[0],p[1]-.1,z+2.5)],'glass')
        return
    T=[(l-.12,-.02),(l-.05,-.28),(xc,-pr-.16),(r+.05,-.28),(r+.12,-.02)];Q=[(l,-e),(xc,-pr),(r,-e)]
    for k in range(n+1):
        z=z0+k*H2;zb=z-.3;zt=z+.93 if k<n else z+.12
        # folded sill tray, battered towards the bottom
        k1=lambda p:(p[0]+(xc-p[0])*.06,p[1]*.8,zb)
        for p,s in zip(T,T[1:]):b.face([k1(p),k1(s),(*s,zt),(*p,zt)],'zj_tray')
        b.face([k1(p) for p in T][::-1],'zj_tray');b.face([(*p,zt) for p in T],'zj_tray')
        if k==n:continue
        # louvred boxes for the condensers beside the tray
        if lv>0:
            for u,v in((a,l-.12),(r+.12,c)):
                b.box(u,v,-.1,0,z+.02,z+.88,'zj_louv','n')
                if lv>1:
                    for j in range(2):q(b,u+.07,v-.07,z+.16+j*.36,z+.36+j*.36,-.105,'zj_louvd')
                else:q(b,u+.08,v-.08,z+.12,z+.8,-.13,'zj_louvd')
        z0g,z1g=z+.93,z+2.5
        for i,(p,s) in enumerate((((a,-e),Q[0]),(Q[0],Q[1]),(Q[1],Q[2]),(Q[2],(c,-e)))):
            L=math.dist(p,s)
            with edge(b,p,s):
                g=gls(rng,.1)
                if lv<1:q(b,0,L,z0g,z1g,0,g);continue
                if lv==1:
                    q(b,0,L,z0g,z1g,0,'zj_frame');m=2 if i in(1,2) else 1;ww=L/m
                    for j in range(m):q(b,ww*j+.05,ww*(j+1)-.05,z0g+.05,z1g-.05,-.028,g)
                else:
                    q(b,0,L,z0g,z1g,0,g)
                    for x in((0,L/2-.03,L-.06) if i in(1,2) else (0,L-.06)):b.box(x,x+.06,-.05,0,z0g,z1g,'zj_frame','nbt'+('w' if x==0 and i in(1,3) else 'e' if x>L-.07 and i in(0,2) else ''))
                    for zz,kk in((z0g,'b'),(z1g-.06,'t')):b.box(0,L,-.05,0,zz,zz+.06,'zj_frame','nwe'+(kk if i in(1,2) else ''))
                    if i in(1,2):x=(.06,L/2) if rng.random()<.5 else (L/2,L-.06);b.box(*x,-.05,0,z1g-.5,z1g-.45,'zj_frame','nwe')
        b.face([(a,0,z0g),(l,0,z0g),(l,-e,z0g),(a,-e,z0g)],'zj_wall2');b.face([(r,0,z0g),(c,0,z0g),(c,-e,z0g),(r,-e,z0g)],'zj_wall2');b.face([(l,0,z1g),(l,-e,z1g),(xc,-pr,z1g),(r,-e,z1g),(r,0,z1g)],'zj_wall2')
        b.box(a,l,-e,0,z1g,z1g+.12,'zj_wall2','n');b.box(r,c,-e,0,z1g,z1g+.12,'zj_wall2','n')
        for x,u in((a,0),(c,1)):f=[(x,0,z0g),(x,-e,z0g),(x,-e,z1g),(x,0,z1g)];b.face(f if u==0 else f[::-1],'zj_frame')
def grooves(b,spans,lv,z0=G2,n=N2):
    if lv<0:return
    for k in range(1,n,2):
        for j in range(3):
            z=z0+k*H2+.35+j*.24
            for a,c in spans:q(b,a,c,z,z+.09,-.012,'zj_groove')
def ribbons(b,xa,xb,lv,rng,n=N2,z0=G2,ac=True,cols=4):
    for k in range(n):
        z=z0+k*H2
        if lv<0:q(b,xa,xb,z+.95,z+2.45,-.05,'glass');continue
        if lv>0:b.box(xa-.08,xb+.08,-.1,0,z+.8,z+.92,'zj_tray','n')
        q(b,xa,xb,z+.95,z+2.45,-.028,'zj_frame') if lv<2 else None;pane2(b,xa,xb,z+.95,z+2.45,-.052 if lv<2 else -.01,lv,rng,'zj_frame',cols)
        if ac and lv>0 and rng.random()<.6:acu(b,rng.uniform(xa+.5,xb-.5),0,z+.15)
def narrow(b,X,lv,rng,n=N2,z0=G2,w=.95):
    for x in X:
        for k in range(n):z=z0+k*H2;q(b,x-w/2,x+w/2,z+.8,z+2.4,-.028 if lv>0 else -.03,'zj_frame' if lv>0 else 'glass');pane2(b,x-w/2,x+w/2,z+.8,z+2.4,-.05,min(lv,1),rng,'zj_frame',2) if lv>0 else None
def z2(num,roofs):
    def f(s):
        W=home(s);b,lv,rng=s.b,s.lv,s.rng;P=[W(*p) for p in RING2[s.id]];hi=ZT2+3.0;ph=1.0
        endw={14:'w',17:'e'}.get(num)
        HI={12,13,14,0} if endw=='w' else {5,6,7,8} if endw=='e' else set()
        for i in range(15):
            p,r=P[i],P[(i+1)%15];L=math.dist(p,r)
            if i==14 and endw!='w' or i==6 and endw!='e':continue  # party walls
            zt=(hi if i in HI else ZT2)+ph
            with edge(b,p,r):
                q(b,0,L,G2-.2,zt,0,'zj_wall2');q(b,0,L,0,G2-.2,0,'zj_slab')
                if lv>=0:
                    b.box(0,L,-.12,0,G2-.35,G2-.1,'zj_tray','nwe')
                    m=int(L/3.05)
                    for j in range(m):
                        x=L*(j+.5)/m
                        if i not in(2,3):q(b,x-.9,x+.9,.75,2.3,-.02,'zj_frame');pane2(b,x-.9,x+.9,.75,2.3,-.05,min(lv,1),rng,'zj_frame',3) if lv>0 else None
                if i in(1,4,9,11):
                    far=i in(1,11) # which end carries the plain ribbon column (next to the north link)
                    rb=(i in(1,9) and 0 or L);long=i in(1,4);ribb_at0=i in(1,) or i==9 and False
                    # north link lies at the start of edge 1 and 9?  edge 1: p1(N)->p2(S); 4: p4(S)->p5(N); 9: p9(N)->p10(S); 11: p11(S)->p12(N)
                    N0=i in(1,9);x0=4.9 if N0 else .7;x1=L-.7 if N0 else L-4.9;n=max(1,round((x1-x0)/6.05));w=(x1-x0)/n;X=[x0+w*(j+.5) for j in range(n)]
                    for x in X:chain(b,x,lv,rng)
                    ribbons(b,*((.35,4.3) if N0 else (L-4.3,L-.35)),lv,rng)
                    sp=[(x0,X[0]-2.27)]+[(a+2.27,c-2.27) for a,c in zip(X,X[1:])]+[(X[-1]+2.27,x1)];grooves(b,sp,lv)
                    if lv>1:
                        for a,c in zip(X,X[1:]):b.box((a+c)/2-.05,(a+c)/2+.05,-.13,-.03,G2,ZT2+.6,'zj_slab','b')
                elif i in(5,0):
                    if i==0 and num!=14:chain(b,L-2.5 if L>4.7 else L/2,lv,rng) if L>4.4 else ribbons(b,.3,L-.3,lv,rng)
                    elif L>3:ribbons(b,.35,L-.35,lv,rng,cols=5)
                elif i in(7,13,14,6):
                    m=3 if i in(14,6) else max(2,round(L/4.4));narrow(b,[L*(j+.5)/m if i in(7,13) else L*.5+(j-1)*2.7+1.2 for j in range(m)],lv,rng);grooves(b,[(0,L)],lv)
                elif i in(8,12):narrow(b,[L*.5],lv,rng)
        # roofs
        Rw=[P[1],P[2],P[3],P[10],P[11],P[12]];Re=[P[3],P[4],P[5],P[9],P[10]];Nw=[P[14],P[0],P[1],P[12],P[13]];Ne=[P[5],P[6],P[7],P[8],P[9]]
        for k,Q in enumerate((Rw,Re,Nw,Ne)):
            up=(k==2 and endw=='w') or (k==3 and endw=='e');top(b,Q,hi if up else ZT2,roofs[k])
            if up:
                a,c=(P[1],P[12]) if k==2 else (P[9],P[5]);L=math.dist(a,c)
                with edge(b,a,c):q(b,0,L,ZT2,hi+ph,0,'zj_wall2')
                b.sweep(Q,[(0,hi+ph-.02),(.07,hi+ph),(.07,hi+ph+.12),(-.28,hi+ph+.12),(-.28,hi)],'zj_slab',True)
        path=[P[k%15] for k in (range(6,16) if False else range(15))]
        op=[P[0],P[1],P[2],P[3],P[4],P[5],P[6]] if not endw else ([P[1],P[2],P[3],P[4],P[5],P[6]] if endw=='w' else [P[0],P[1],P[2],P[3],P[4],P[5]])
        on=[P[7],P[8],P[9],P[10],P[11],P[12],P[13],P[14]] if not endw else ([P[7],P[8],P[9],P[10],P[11],P[12]] if endw=='w' else [P[9],P[10],P[11],P[12],P[13],P[14]])
        for Q in(op,on):b.sweep(Q,[(0,ZT2+ph-.02),(.07,ZT2+ph),(.07,ZT2+ph+.12),(-.28,ZT2+ph+.12),(-.28,ZT2)],'zj_slab')
        # raised lift and stair heads at both ends of each link
        for side in(('w',),('e',),('w','e'))[0 if endw=='e' else 1 if endw=='w' else 2]:
            if side=='e':A_,B_=P[8],P[7];C_,D_=P[9],P[6]
            else:A_,B_=P[13],P[14];C_,D_=P[12],P[0]
            tt=min(.45,5.5/math.dist(A_,B_));u=lerp(A_,B_,tt);v=lerp(C_,u,.15);inn=.35;Q=[A_,u,(u[0]+(C_[0]-A_[0]),u[1]+(C_[1]-A_[1])),C_];Q=Q if area(Q)>0 else Q[::-1];Q=[lerp(x_,(sum(z_[0] for z_ in Q)/4,sum(z_[1] for z_ in Q)/4),.06) for x_ in Q]
            b.prism(Q,ZT2,ZT2+3.4,'zj_wall2',True,False,'roof_mid')
        # apex: tower, open steel blade, stacked balconies, entrance
        O=P[3];m=((P[10][0]+P[11][0])/2,(P[10][1]+P[11][1])/2);d=math.dist(O,m);ux,uy=(O[0]-m[0])/d,(O[1]-m[1])/d;ang=math.degrees(math.atan2(uy,ux))+90
        with b.at(O[0],O[1],0,ang):  # -y points out over the apex
            T=[(-5.2,.25),(5.2,.25),(8,7.2),(3.3,10.6),(0,7.6),(-3.3,10.6),(-8,7.2)];zt=ZT2+5.6
            b.prism(T,ZT2,zt,'zj_wall2',True,False,'roof_mid');b.sweep(T,[(0,zt),(.0,zt+.5),(-.25,zt+.5),(-.25,zt)],'zj_wall2',True)
            if lv>=0:
                for x in(-1.6,1.6):b.box(x-.6,x+.6,.2,.25,ZT2+.1,ZT2+2.2,'zj_frame','n')
                b.box(-1.3,1.3,5,6.4,zt+.05,zt+1.5,'zj_wall2','b')
            z=ZT2+3.3;tip=(0,-15.8);L_,R_=(-8.6,5.4),(8.6,5.4);bw=.16;bh=.38
            def beam(p,r,w=bw,h=bh):
                L=math.dist(p,r)
                with edge(b,p,r):b.box(0,L,-w,w,z-h,z,'zj_steelw','' if lv>0 else 'nb')
            beam(L_,tip,.2,.45);beam(R_,tip,.2,.45);[b.box(x,x+1.9,5.15,5.4,z-.4,z-.05,'zj_steelw','') for x in(-8.6,6.7)];beam(lerp(L_,tip,.0),lerp(L_,tip,.0),.1) if 0 else None
            if lv>=0:
                n=9 if lv>0 else 4
                l0,r0=lerp(L_,tip,.27),lerp(R_,tip,.27);beam(l0,r0)
                for j in range(1,n):
                    t=.27+.73*j/n;pr=lerp(L_,tip,t);rr=lerp(R_,tip,t);qx=lerp(l0,r0,j/n)
                    beam(pr,lerp(l0,r0,1-(1-j/n)) if 0 else (lerp(l0,r0,j/n)),.09,.26);beam(rr,lerp(r0,l0,j/n),.09,.26)
                b.cyl(.32,ZT2,z-.4,'zj_wall2',0,-1.6,10 if lv<2 else 16,False)
        # balconies standing in the notch
        for i,sg in((2,1),(3,-1)):
            p,r=P[i],P[i+1];L=math.dist(p,r)
            with edge(b,p,r):
                Q=[(2.3,0),(2.1,2.6),(7.0,5.2),(8.6,0)] if sg>0 else [(L-8.4,0),(L-6.4,4.4),(L-2.1,2.4),(L-2.3,0)]
                Q=[(x,-y) for x,y in Q];n=N2+1
                for k in range(1,n):
                    z=G2+k*H2;last=k==n-1;zz=z+(2.6 if last else 1.12)
                    F=list(zip(Q,Q[1:]))
                    for a,c in F:
                        LL=math.dist(a,c)
                        with edge(b,a,c):
                            q(b,0,LL,z-.18,zz,0,'zj_wall2')
                            if lv>=0:
                                if not last:b.face([(0,.12,zz),(0,0,zz),(LL,0,zz),(LL,.12,zz)][::-1] if 0 else [(0,0,zz),(LL,0,zz),(LL,.12,zz),(0,.12,zz)],'zj_wall2');b.face([(LL,.12,z),(0,.12,z),(0,.12,zz),(LL,.12,zz)],'zj_wall2')
                                if k%2==0 and not last:
                                    for j in range(3):q(b,0,LL,z+.12+j*.3,z+.24+j*.3,-.012,'zj_groove')
                    if last:
                        with edge(b,Q[3],Q[0]):q(b,0,math.dist(Q[3],Q[0]),z,zz,0,'zj_wall2')
                    if lv>=0:under(b,Q,z-.18,'zj_slab');top(b,Q,z if not last else zz,'zj_slab')
                    if lv>=0 and k<n-1:q(b,min(Q[0][0],Q[3][0])+1.2,min(Q[0][0],Q[3][0])+4.6,z+.02,z+2.25,-.03,'zj_door')
                if lv>=0: # dark openings of the lowest balcony and the way in
                    q(b,L*.5-2.3,L*.5+2.3,.15,2.4,-.03,'zj_frame')
                    if lv>0:
                        for j in range(4):q(b,L*.5-2.2+j*1.13,L*.5-1.17+j*1.13,.2,2.3,-.06,'glass_b')
                        b.box(L*.5-2.8,L*.5+2.8,-2.1,0,2.62,2.8,'zj_slab','n');b.box(L*.5-2.6,L*.5+2.6,-1.3,0,0,.14,'granite','nb')
                        for j in range(4):x=L*.5-1.3+j*1.13-(.18 if j%2==0 else -.0)+(.0 if j%2==0 else -.83);b.box(x,x+.04,-.13,-.06,.95,1.35,'zj_rail','n')
                        if sg>0:signplate(b,L*.5,-2.05,2.8,'紫荆公寓%d号楼'%num,.42)
        with b.at(O[0],O[1],0,ang):
            b.box(-2,2,-5,-4.4,2.4,2.62,'zj_tray','') if 0 else None
        # roof furniture
        if lv>=0:
            for Q0,Q1,Q2,Q3,rr in((P[1],P[2],P[11],P[12],roofs[0]),(P[5],P[4],P[10],P[9],roofs[1])):
                for j in range(1,8 if lv>0 else 1):
                    t=.1+.76*j/8;a,c=lerp(Q0,Q1,t),lerp(Q3,Q2,t)
                    if rr=='zj_green':
                        L=math.dist(a,c)
                        with b.at(a[0],a[1],0,math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))):b.face([(.4,-.07,ZT2+.03),(L-.4,-.07,ZT2+.03),(L-.4,.07,ZT2+.03),(.4,.07,ZT2+.03)],'zj_greenl')
                    elif rr=='roof_dark' and j%2 and lv>0:
                        for g in(.4,.62):
                            x,y=lerp(a,c,g)
                            with b.at(x,y,0,math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))):b.box(-.6,.6,-.7,.7,ZT2,ZT2+.35,'zj_slab','b');b.box(-.5,.5,-.6,.6,ZT2+.35,ZT2+.42,'skylight','b')
                    elif lv>0 and rng.random()<.8:
                        x,y=lerp(a,c,rng.uniform(.25,.75));s.ac(x,y,ZT2,rng.randint(1,2),'x') if rng.random()<.4 else b.cyl(.16,ZT2,ZT2+1.,'steel',x,y,6)
                if rr=='zj_green' and lv>0:
                    a,c=lerp(lerp(Q0,Q3,.5),lerp(Q1,Q2,.5),.08),lerp(lerp(Q0,Q3,.5),lerp(Q1,Q2,.5),.85);L=math.dist(a,c)
                    with b.at(a[0],a[1],0,math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))):b.face([(0,-.07,ZT2+.045),(L,-.07,ZT2+.045),(L,.07,ZT2+.045),(0,.07,ZT2+.045)],'zj_greenl')
    return f
RING2={i:ring(i) for i in(84644281,79698971,84644276,84644273)}
def _rot2():
    for i,P in RING2.items():
        # start at the south-west corner of the west half link: the vertex whose next edge is short and is followed by the long outer wing face
        n=len(P);k=max(range(n),key=lambda j:(P[(j+2)%n][1]-P[(j+1)%n][1]<-25)*1000-P[j][0]);RING2[i]=P[k:]+P[:k]
_rot2()
# ------------------------------------------------------------------ Z3: slanted slabs 18-23
Z3B,H3,N3=7.2,2.9,9
def fac3(b,L,lv,rng,xt=0,entry=None,num=0):
    """long side of a slab: louvred gallery bands and pairs of windows over a brick base; xt = where the wall stops short of the open tip (bands run on)"""
    zt=Z3B+N3*H3;n=max(1,round(L/8.3));w=L/n;X=[w*(j+.5)+e for j in range(n) for e in(-1.72,1.72)]
    q(b,0,L,Z3B-.35,Z3B+.95,0,'zj_wall2')
    for k in range(N3):
        z=Z3B+k*H3;ops=[(x-.7,x+.7,z+1.0,z+2.42,2,0) for x in X];hole(b,0,L,z+.95,z+H3+.95 if k<N3-1 else zt+.2,'zj_wall2',ops,lv,rng,.12)
        if lv<0:q(b,0,L,z-.35,z+.93,-.55,'zj_strip');continue
        b.box(0,L,-.62,0,z-.1,z+.02,'zj_strip','n')
        if lv==0:q(b,0,L,z-.35,z+.93,-.64,'zj_strip')
        else:
            m=6 if lv>1 else 4;st=1.3/m
            for j in range(m):b.box(0,L,-.68,-.62,z-.36+st*j,z-.36+st*j+st*.62,'zj_strip','n' if j<m-1 else 'n')
    if lv>0:
        for j in range(2*n+1):x=min(L-.04,max(.04,w*j/2));b.box(x-.035,x+.035,-.76,-.68,Z3B-.4,zt-.1,'zj_rail','nbt')
        for x in X:
            if rng.random()<.5:k=rng.randrange(N3);b.box(x-1.5,x-.8,-.5,-.1,Z3B+k*H3+.05,Z3B+k*H3+.62,'acbox','n')
    b.box(0,L,-.85,0,zt+.2,zt+.95,'zj_wall2','n')
    # base: brick piers and dark glazing, white canopy line
    q(b,0,L,Z3B-3.05,Z3B-.35,.35 if lv>0 else 0,'glass_b');q(b,0,L,3.75,Z3B-3.05,0,'zj_wall2')
    if lv>0:
        b.face([(0,0,Z3B-3.05),(L,0,Z3B-3.05),(L,.35,Z3B-3.05),(0,.35,Z3B-3.05)],'zj_wall2');b.face([(0,.35,Z3B-.35),(L,.35,Z3B-.35),(L,0,Z3B-.35),(0,0,Z3B-.35)],'zj_wall2')
        for x,o in((0,1),(L,-1)):b.face([(x,0,Z3B-3.05),(x,.35,Z3B-3.05),(x,.35,Z3B-.35),(x,0,Z3B-.35)][::o],'zj_wall2')     # ends of the glazed recess
        for j in range(4*n+1):x=L*j/(4*n);x=min(L-.05,max(.05,x));b.box(x-.05,x+.05,.2,.35,Z3B-3.05,Z3B-.35,'zj_frame','nbt')
        b.box(0,L,.24,.35,Z3B-1.4,Z3B-1.32,'zj_frame','nwe')
    b.box(0,L,-1.1,0,3.45,3.75,'zj_wall2','n')
    ops=[]
    for j in range(n):
        for e in(-2.05,2.05):
            x=w*(j+.5)+e
            if entry is not None and abs(x-entry)<4.2:continue
            ops.append((x-1.45,x+1.45,.95,3.0,4))
    if entry is not None:ops.append((entry-2.6,entry+2.6,.18,3.05,6,.55))
    hole(b,0,L,0,3.45,'zj_brick',ops,lv,rng,.25)
    if entry is not None and lv>=0:
        b.box(entry-3.6,entry+3.6,-3.2,0,3.2,3.45,'zj_wall2','n');b.box(entry-3.4,entry+3.4,-2.6,0,0,.17,'granite','nb')
        for x in(entry-3.2,entry+3.2):b.cyl(.12,.17,3.2,'zj_rail',x,-2.9,8,False)
        if num:signplate(b,entry,-3.2,3.2,'紫荆公寓%d号楼'%num,.42)
def z3(num):
    def f(s):
        P=ring(s.id);k=min(range(4),key=lambda j:P[j][0]);P=P[k:]+P[:k];A=math.degrees(math.atan2(P[2][1]-P[1][1],P[2][0]-P[1][0]));W=home(s,A);P=[W(*p) for p in P];b,lv,rng=s.b,s.lv,s.rng;zt=Z3B+N3*H3;hp=zt+.95;c=5.2
        on=lambda p,r,d:lerp(p,r,d/math.dist(p,r))
        a1,a2=on(P[0],P[1],c),on(P[0],P[3],c);e1,e2=on(P[2],P[3],c),on(P[2],P[1],c);body=[a1,P[1],e2,e1,P[3],a2]
        with edge(b,P[1],e2):fac3(b,math.dist(P[1],e2),lv,rng,0,math.dist(P[1],e2)*.3,num)
        with edge(b,P[3],a2):fac3(b,math.dist(P[3],a2),lv,rng,0,math.dist(P[3],a2)*.45,0)
        for p,r,t in((a1,P[1],0),(e1,P[3],0)):  # slanted end walls: two window columns right of the balconies
            L=math.dist(p,r)
            with edge(b,p,r):
                q(b,0,L,Z3B-.35,Z3B+.6,0,'zj_wall2');X=(L*.30,L*.68)
                for k in range(N3):z=Z3B+k*H3;hole(b,0,L,z+.6,z+H3+.6 if k<N3-1 else hp,'zj_wall2',[(x-.62,x+.62,z+.95,z+2.45,3) for x in X],lv,rng,.12)
                hole(b,0,L,0,Z3B-.35,'zj_brickd',[(x-.62,x+.62,zz,zz+1.6,3) for x in X[:1] for zz in(1.1,)],lv,rng)
        for tip,p,r in((P[0],a2,a1),(P[2],e2,e1)):
            L=math.dist(p,r)
            with edge(b,p,r):
                q(b,0,L,0,Z3B-.35,0,'zj_brickd');q(b,0,L,Z3B-.35,zt+.35,0,'zj_wall2')
                for k in range(N3):pane2(b,L*.5-.55,L*.5+.55,Z3B+k*H3+.02,Z3B+k*H3+2.2,-.05,min(lv,1),rng,'zj_frame',1)
            T=[p,tip,r]
            for k in range(N3+1):
                z=Z3B+k*H3;zz=z+(1.02 if k<N3-1 else H3+.95 if k==N3-1 else 0)
                if k==N3:continue
                if lv>=0:
                    under(b,[r,p,tip],z-.2,'zj_wall2');top(b,[r,p,tip],z,'zj_slab')
                    if k==N3-1:top(b,[r,p,tip],zz,'zj_wall2')
                for u,v in((p,tip),(tip,r)):
                    LL=math.dist(u,v)
                    with edge(b,u,v):
                        q(b,0,LL,z-.2,zz,0,'zj_wall2')
                        if lv>=0 and k<N3-1:b.face([(LL,.12,z),(0,.12,z),(0,.12,zz),(LL,.12,zz)],'zj_wall2');b.face([(0,0,zz),(LL,0,zz),(LL,.12,zz),(0,.12,zz)],'zj_wall2')
                        if lv>0 and k<N3-1:b.box(.1,LL-.1,.02,.08,zz+.16,zz+.21,'zj_rail','');[b.box(x,x+.05,.02,.08,zz,zz+.17,'zj_rail','bt') for x in(.1,LL-.15)]
        # flat roof, parapet, cores
        Q=[P[0],P[1],P[2],P[3]];top(b,Q,zt+.35,'roof_dark' if num!=20 else 'roof_mid');b.sweep(Q,[(0,hp),(-.3,hp),(-.3,zt+.35)],'zj_wall2',True)
        x0,x1=P[1][0]*.5+P[0][0]*.5,P[2][0]*.5+P[3][0]*.5;xc=x0+(x1-x0)*.555;ys,yn=P[1][1]+1.2,P[3][1]-.6;z=zt+.35
        b.box(xc-4.8,xc+4.8,ys+1.6,yn+1.4,z,z+4.8,'zj_wall2','bt');top(b,R(xc-4.8,xc+4.8,ys+1.6,yn+1.4),z+4.8,'roof_pale')
        b.box(xc-4.8,xc+4.8,yn-.6 if 0 else yn+.62,yn+1.4,Z3B-.35,z,'zj_wall2','bt') if 0 else None
        b.box(xc-10.4,xc-5.4,ys+2.2,yn-.4,z,z+3.1,'zj_wall2','b')
        x=P[3][0]-3.4;b.box(x-1.8,x+1.8,yn-7,yn-.1,z,z+4.8,'zj_wall2','b');x=P[0][0]+9.;b.box(x-1.8,x+1.8,yn-7,yn-.1,z,z+2.6,'zj_wall2','b')
        if lv>=0:
            x=P[3][0]-3.4;b.box(x-6.5,x-1.8,yn-6.5,yn-4.7,z+3.5,z+4.1,'zj_wall2','');b.box(x-1.2,x+9,yn-9,yn-7.4,z+3.2,z+3.8,'zj_wall2','') if 0 else None
            for x_ in(xc-3,xc+3):b.box(x_-.5,x_+.5,ys+1.55,ys+1.6,z+.1,z+2.2,'zj_door','n')
        if lv>0:
            for a,c_ in((x0+12,xc-12),(xc+7,x1-12)):
                if num in(19,21,22):b.box(a,c_,ys+2.5,ys+3.6,z+.25,z+.55,'zj_cream','');[b.box(x,x+.3,ys+2.6,ys+3.5,z,z+.26,'zj_cream','bt') for x in(a+.4,(a+c_)/2,c_-.7)]
                if num==20:
                    x=a
                    while x<c_:
                        for y in(ys+1.5,ys+5.5):b.box(x,x+2.2,y,y+2.6,z+.2,z+.75,'zj_sheet','');b.box(x+.5,x+1.7,y+.3,y+2.3,z,z+.21,'zj_sheet','bt')
                        x+=2.6
                if num in(18,23):
                    for j in range(5):x=a+(c_-a)*j/4;s.ac(x,ys+rng.uniform(2,7),z,2,'y')
    return f
# ------------------------------------------------------------------ canteens with the round front
def beamx(b,x0,z0,x1,z1,w,y0,y1,m):
    """flat bar in the x-z plane between two points"""
    L=math.hypot(x1-x0,z1-z0);nx,nz=-(z1-z0)/L*w/2,(x1-x0)/L*w/2;P=[(x0-nx,z0-nz),(x1-nx,z1-nz),(x1+nx,z1+nz),(x0+nx,z0+nz)];b.xz(P,y0,y1,m)
def drum(name,C,A,R_,yf,yb,rows,lev,tile,blocks,low,roofkit):
    """C centre of the round front (world), A frame angle, yf tower front, yb rear wall, rows = tower storeys, lev = bands (z0,z1,kind)"""
    def f(s):
        W=home(s,A);cx,cy=W(*C);b,lv,rng=s.b,s.lv,s.rng;F=.9;seg={2:56,1:40,0:24}.get(lv,14);b.at(cx,cy,0)
        arc=[(R_*math.cos(math.radians(180+180*i/seg)),R_*math.sin(math.radians(180+180*i/seg))) for i in range(seg+1)];path=[(-R_,yb)]+arc+[(R_,yb)];hd=lev[-1][1]
        ks=[(p,r) for p,r in zip(path,path[1:])]
        for z0,z1,kind in lev:
            if kind=='ground':
                b.sweep(path,[(-2.2,z0),(-2.2,z1)],'glass_b');b.sweep(path,[(-2.0,0),(-2.0,z0)],'zj_slab')
                if lv>=0:
                    for p,r in ks[::(2 if lv<2 else 1)] if 0 else ks:
                        L=math.dist(p,r)
                        with edge(b,p,r):
                            m=max(1,round(L/3))
                            for j in range(m):
                                x=L*j/m;b.box(x-.06,x+.06,2.08,2.2,z0,z1,'zj_frame','nbt')
                    n=11
                    for j in range(n+1):
                        t=math.radians(180+180*j/n);b.cyl(.36,0,z1,'zj_slab',(R_-.9)*math.cos(t),(R_-.9)*math.sin(t),14 if lv>1 else 8,False)
            elif kind=='band':b.sweep(path,[(-2.2 if z0<6 else -.3,z0),(.35,z0),(.42,z0+.12),(.3,z1-.1),(.3,z1),(-.3,z1)],'zj_cream')
            elif kind=='ribbon':
                b.sweep(path,[(-.1,z0),(-.1,z1)],'glass_b');zm=(z0+z1)/2
                if lv>=0:b.sweep(path,[(-.1,zm-.12),(.42,zm-.1),(.42,zm+.06),(-.1,zm+.1)],'zj_cream')
                if lv>0:
                    for z in(zm-.62,zm+.62):b.sweep(path,[(-.1,z-.02),(-.04,z-.02),(-.04,z+.02),(-.1,z+.02)],'zj_frame')
                    for p,r in ks:
                        L=math.dist(p,r);m=max(1,round(L/(.95 if lv>1 else 1.6)))
                        with edge(b,p,r):
                            for j in range(m):x=L*j/m;b.box(x-.045,x+.045,.0,.1,z0,z1,'zj_frame','nbt')
            elif kind=='louvre':
                b.sweep(path,[(-3.2,z0),(-3.2,z1)],'zj_cream')
                if lv>=0:
                    b.sweep(path,[(-3.15,z0+1.),(-3.15,z0+2.4)],'glass_b');m=6
                    for j in range(m):z=z0+.25+(z1-z0-.4)*j/(m-1);b.sweep(path,[(.25,z-.07),(.42,z-.07),(.42,z+.07),(.25,z+.07),(.25,z-.07)],'zj_cream')
                    for i,(p,r) in enumerate(ks):
                        if i%(2 if lv>1 else 1)==0:
                            with edge(b,p,r):b.box(-.13,.13,-.24,.1,z0,z1,'zj_door' if 1 else 'zj_frame','bt')
                else:b.sweep(path,[(.2,z0+.3),(.2,z1-.3)],'zj_louvd')
                zf=z0
            elif kind=='top':b.sweep(path,[(-3.4,z0),(.45,z0),(.5,z0+.1),(.5,z1),(-.6,z1),(-.6,z0+.35),(-3.4,z0+.35)],'zj_cream')
        zr=lev[-1][0]+.3;P=[(-R_+.6,yb)]+[(x*(R_-.6)/R_,y*(R_-.6)/R_) for x,y in arc]+[(R_-.6,yb)];top(b,P,zr,'roof_pale')
        # rear: plain wall with service windows, side blocks and the low kitchen strip
        n=int(2*R_/4.4)
        with edge(b,(R_,yb),(-R_,yb)):
            for k in range(int(hd/3.6)):hole(b,0,2*R_,k*3.6,(k+1)*3.6 if k<int(hd/3.6)-1 else hd,'zj_wall2',[(x-1,x+1,k*3.6+1.1,k*3.6+2.8,3) for x in [2*R_*(j+.5)/n for j in range(n)]] if k else [],min(lv,1),rng)
            b.box(0,2*R_,0,.3,min(hd-1.,zr),hd,'zj_wall2','bs')
        for x0,x1,y0,y1,h in blocks:
            q4=R(x0,x1,y0,y1);b.prism(q4,0,h,tile,False);flatroof(b,q4,h-.9,'roof_pale',.9)
            for p,r in edges4(q4):
                L=math.dist(p,r)
                with edge(b,p,r):
                    if lv>=0:
                        for k in range(1,int(h/3.3)):
                            for x in(L*.3,L*.7):pane2(b,x-.75,x+.75,k*3.3+1,k*3.3+2.7,-.028,min(lv,1),rng,'zj_frame',2)
        for x0,x1,y0,y1,h in low:
            b.prism(R(x0,x1,y0,y1),0,h,'zj_wall2',False);flatroof(b,R(x0,x1,y0,y1),h-.6,'roof_mid',.6)
            if lv>=0:
                with b.at(x1,y1,0,180):
                    n=int((x1-x0)/6)
                    for j in range(n):x=(x1-x0)*(j+.5)/n;q(b,x-1.3,x+1.3,.1,3.0,-.03,'zj_door');q(b,x-1.7,x+1.7,3.05,3.2,-.05,'zj_slab')
        # frontispiece
        HT=F+rows*2.95;TT=HT+2.7;xa,xb=3.9,9.05
        for sg in(-1,1):
            a,c=(xa,xb) if sg>0 else (-xb,-xa);yk=-R_+8;fl=.18
            for k in range(rows):
                z=F+k*2.95;z0=0 if k==0 else z;xm=(a+c)/2+sg*.55
                with b.at(0,yf,0):hole(b,a,c,z0,z+2.95,tile,[(xm-.98,xm+.98,z+.42 if k else z+.1,z+2.4 if k else z+2.45,2,1.05)],lv,rng,.12)
                if lv>0:b.box(a-.01,c+.01,yf-.012,yf,z+2.92,z+2.98,'zj_tilej','n')
            for e in(a,c):
                f=[(e,yf,0),(e,yk,0),(e,yk,HT),(e,yf,HT)];b.face(f if e==c else f[::-1],tile)
                f=[(e,yf,HT),(e,yk,HT),(e+(fl if e==c else -fl),yk,TT),(e+(fl if e==c else -fl),yf-fl,TT)];b.face(f if e==c else f[::-1],tile)
            b.face([(a,yf,HT),(c,yf,HT),(c+fl,yf-fl,TT),(a-fl,yf-fl,TT)],tile);b.face([(c,yk,0),(a,yk,0),(a,yk,HT),(c,yk,HT)],tile);b.face([(c,yk,HT),(a,yk,HT),(a-fl,yk,TT),(c+fl,yk,TT)],tile)
            b.face([(a-fl,yf-fl,TT),(c+fl,yf-fl,TT),(c+fl,yk,TT),(a-fl,yk,TT)],'zj_slab')
            if lv>1: # tile courses
                for k in range(rows):
                    for j in range(1,6):
                        z=F+k*2.95+j*.49;xm=(a+c)/2+sg*.55
                        for u,v in((a,xm-1),(xm+1,c)):q(b,u,v,z-.008,z+.008,yf-.004,'zj_tilej')
        yg=yf+1.7;zc=6.;zt=HT+.55
        q(b,-xa,xa,zc,zt-1.1,yg,'zj_bluegl');b.face([(xa,yg+.15,zc),(-xa,yg+.15,zc),(-xa,yg+.15,zt-1.1),(xa,yg+.15,zt-1.1)],'zj_under');b.box(-xa,xa,yf+.25,yf+5,zt-1.2,zt,'zj_cream','b' if 0 else '')
        if lv>=0:
            for j in range(1,int((zt-zc)/1.3)):z=zc+1.3*j;b.box(-xa,xa,yg-.05,yg,z-.03,z+.03,'zj_frame','nwe')
            for j in range(-3,4):b.box(j*1.12-.03,j*1.12+.03,yg-.05,yg,zc,zt-1.2,'zj_frame','nbt')
        y0,y1=yf+.12,yf+.62;WM='zj_cream'
        if name=='桃李园':
            zc_=zt-1.2-xa+.12;ro=xa;ri=xa-.46;n=48 if lv>1 else 28 if lv>=0 else 14;circ=lambda r:[(r*math.cos(2*math.pi*i/n),zc_+r*math.sin(2*math.pi*i/n)) for i in range(n)]
            b.xz(circ(ro),y0-.12,y1+.1,WM,[circ(ri)]);b.box(-.21,.21,y0,y1,zc,zt-1.2,WM,'bt')
            for sg in(-1,1):beamx(b,0,zc_,sg*ri*.74,zc_+ri*.68,.42,y0+.02,y1-.02,WM);b.box(sg*1.98-.2,sg*1.98+.2,y0+.01,y1-.01,zc,zc_-1.1,WM,'bt')
            b.box(-xa,xa,y0+.03,y1-.03,zc_-1.25,zc_-.85,WM,'we')
            for z in(zc+.15,zc+2.15,zc+4.1,zc+5.95):
                if z<zc_-2.2:b.box(-xa,xa,y0-.05,y1,z-.21,z+.21,WM,'we')
        else:
            b.box(-.24,.24,y0,y1,zc,zt-1.2,WM,'bt');zz=zt-1.2-2.2
            n=36 if lv>0 else 16;b.xz([(1.32*math.cos(2*math.pi*i/n),zz+1.32*math.sin(2*math.pi*i/n)) for i in range(n)],y0-.12,y1,WM)
            b.box(-xa,xa,y0+.03,y1-.02,zz-.22,zz+.22,WM,'we');z=zz-2.35;j=0;b.box(-xa,xa,y0-.02,y1+.6,z-.22,z+.22,WM,'we')
            while z>zc+.6:z-=(1.55,1.95)[j%2];j+=1;(b.box(-xa,xa,y0-.02,y1+.6,max(zc,z)-.2,max(zc,z)+.2,WM,'we') if z>zc-.3 else None)
        # doors, name on the dark glass, steps
        q(b,-xa,xa,F,zc,yg,'zj_door' if lv<0 else 'glass')
        b.box(-xa,xa,yf+.2,yg+.1,zc-.25,zc,WM,'n')
        if lv>=0:
            b.box(-xa,xa,yg-.12,yg-.0,F+2.75,F+2.95,'zj_frame','n')
            for j in range(9):x=-xa+.05+(2*xa-.1)*j/8;b.box(x-.05,x+.05,yg-.1,yg,F,zc-.25,'zj_frame','nbt')
            for j in range(8):
                x=-xa+.05+(2*xa-.1)*j/8;d=(2*xa-.1)/8;b.box(x+.07,x+d-.07,yg-.07,yg,F+.05,F+2.7,'zj_reddoor','n')
                if lv>0:q(b,x+.24,x+d-.24,F+1.25,F+2.4,yg-.09,'glass');b.box(x+(d-.14 if j%2==0 else .1),x+(d-.1 if j%2==0 else .14),yg-.14,yg-.07,F+.95,F+1.3,'steel','n')
        if lv>0:text(b,name,0,yg-.1,F+3.35,1.05,'gold','/System/Library/Fonts/Supplemental/Songti.ttc',.06,1.7)
        dp=6.2;b.box(-xb-.6,xb+.6,yf-dp,yf+2,0,F,'granite','b')
        for i in range(5):b.box(-xb+.6,xb-.6,yf-dp-.34*(5-i),yf-dp-.34*(4-i),0,.15*(i+1),'granite','b' if i==0 else 'bwe' if 0 else 'b')
        if lv>=0:
            for sg in(-1,1):b.box(sg*(xb+.05)-.55,sg*(xb+.05)+.55,yf-dp-1.6,yf-dp,0,F+.12,'zj_door','b');b.box(sg*11,sg*17.5,yf-dp+1.6,yf-dp+2.,0,.75,'zj_door','b')
        roofkit(s,b,zr,lv,rng);b.pop()
    return f
def edges4(P):return list(zip(P,P[1:]+P[:1]))
def panels(b,x0,x1,y0,y1,z,n,lv,tilt=.28):
    """row of solar panels leaning to the front, white dividers"""
    h=(y1-y0)*tilt;b.face([(x0,y0,z+.3),(x1,y0,z+.3),(x1,y1,z+.3+h),(x0,y1,z+.3+h)],'solar')
    if lv<0:return
    b.face([(x1,y1,z+.3+h),(x1,y0,z+.3),(x0,y0,z+.3),(x0,y1,z+.3+h)],'zj_under');b.face([(x1,y1,z),(x0,y1,z),(x0,y1,z+.3+h),(x1,y1,z+.3+h)],'zj_under')
    b.face([(x1,y0,z),(x1,y1,z),(x1,y1,z+.3+h),(x1,y0,z+.3)],'zj_under');b.face([(x0,y1,z),(x0,y0,z),(x0,y0,z+.3),(x0,y1,z+.3+h)],'zj_under');q(b,x0,x1,z,z+.3,y0,'zj_under')
    for i in range(n+1):x=x0+(x1-x0)*i/n;b.face([(x-.12,y0,z+.34),(x+.12,y0,z+.34),(x+.12,y1,z+.34+h),(x-.12,y1,z+.34+h)],'zj_steelw')
def ducts(b,X,y0,y1,z,lv):
    if lv<0:return
    for x,w in X:b.box(x-w/2,x+w/2,y0,y1,z+.4,z+1.5,'steel','');b.box(x-w/2-.1,x+w/2+.1,y1-1.4,y1,z,z+2.2,'acbox','b')
def kit_zj(s,b,z,lv,rng):
    panels(b,-18.5,18.5,-13,-3.2,z,11,lv);panels(b,-18.5,17.8,.6,5,z,11,lv);ducts(b,((-5.3,2.2),(-2.6,1.2),(-.8,1.2),(2.2,2.2),(8,1)),7.2,15,z,lv)
    for x,y,w,d,h in((-6,-19.5,16,6,3),(-14,9,6,5,2),(12,10,9,4,1.6)):b.box(x-w/2 if w<16 else -8.5,x+w/2 if w<16 else 8.5,y-d/2,y+d/2,z,z+h,'zj_wall2','b')
    if lv>0:s.b=b;[s.ac(rng.uniform(10,22),rng.uniform(-14,-5),z,2,'y') for _ in range(4)]
def kit_tl(s,b,z,lv,rng):
    for y in(-9.5,-4):panels(b,-13,12,y,y+3,z,7,lv)
    panels(b,-9,4,11.5,14.2,z,4,lv);b.box(-8.5,8.5,-22,-16.5,z,z+3,'zj_wall2','b');ducts(b,((14,1.6),(-15,1.2)),4,11,z,lv)
    if lv>0:[s.ac(rng.uniform(-22,20),rng.uniform(4,12),z,2,'y') for _ in range(5)]
# ------------------------------------------------------------------ C楼
def clou(s):
    W=home(s);b,lv,rng=s.b,s.lv,s.rng;C=W(335,685.7);RO,RI,H=36.8,20.,3.4;b.at(C[0],C[1],0);pt=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)));ST='zj_stone';F=.45
    def courses(L,z0,z1,holes_=(),y=-.006):
        if lv<1:return
        n=int((z1-z0)/.62)
        for j in range(1,n):
            z=z0+(z1-z0)*j/n;x=0
            for a,c in [(o[0]-.02,o[1]+.02) for o in sorted(holes_) if o[2]-.02<z<o[3]+.02]+[(L,L)]:q(b,x,a,z-.012,z+.012,y,'zj_stonej');x=c
    def wallarc(r,a0,a1,n,ns,ztop,inner):
        for j in range(n):
            u,v=a0+(a1-a0)*j/n,a0+(a1-a0)*(j+1)/n;p,k=(pt(r,v),pt(r,u)) if inner else (pt(r,u),pt(r,v));L=math.dist(p,k)
            with edge(b,p,k):
                q(b,0,L,0,F,0,'granite')
                for i in range(ns):
                    z=F+i*H;zt=z+H if i<ns-1 else ztop;o=(L/2-1.05,L/2+1.05,z+.9,z+2.65,3,0)
                    if i==0 and inner:o=(L/2-1.05,L/2+1.05,z+.15,z+2.7,2,.6)
                    hole(b,0,L,z,zt,ST,[o],lv,rng,.14)
                    if inner and i and (j+i)%4 in(0,1) and lv>=0:
                        b.box(.12 if (j+i)%4==0 else 0,L if (j+i)%4==0 else L-.12,-.75,0,z+.0,z+.12,'zj_stoned','n');b.box(.12 if (j+i)%4==0 else 0,L if (j+i)%4==0 else L-.12,-.75,-.68,z+.12,z+.85,'zj_stoned','b')
                    if inner:courses(L,z,zt,[o])
    zf=F+4*H;zt=zf+1.0;zl=F+3*H
    # middle: four storeys; both sides: three storeys with an open frame on top
    wallarc(RI,130,238,11,4,zt,True);wallarc(RO,130,238,19,4,zt,False)
    for a0,a1 in((80,130),(238,285)):wallarc(RI,a0,a1,5,3,zl+.9,True);wallarc(RO,a0,a1,8,3,zl+.9,False)
    def ringroof(a0,a1,r0,r1,z,m,n):
        for j in range(n):u,v=a0+(a1-a0)*j/n,a0+(a1-a0)*(j+1)/n;b.face([(*pt(r0,u),z),(*pt(r1,u),z),(*pt(r1,v),z),(*pt(r0,v),z)],m)
    ringroof(130,238,RI,RO,zf+.1,'roof_pale',11);ringroof(80,130,RI,RO,zl+.1,'roof_mid',5);ringroof(238,285,RI,RO,zl+.1,'roof_mid',5)
    def cope(a0,a1,r,z,out,n):
        P=[pt(r,a0+(a1-a0)*j/n) for j in range(n+1)];P=P if out else P[::-1];b.sweep(P,[(0,z-.1),(.08,z-.08),(.08,z),(-.3,z),(-.3,z-.9)],'zj_slab')
    for a0,a1,z in((130,238,zt),(80,130,zl+.9),(238,285,zl+.9)):cope(a0,a1,RO,z,True,12);cope(a0,a1,RI,z,False,10)
    for a,f in((130,1),(238,-1)): # radial ends of the high middle part
        p,k=(pt(RI,a),pt(RO,a)) if f>0 else (pt(RO,a),pt(RI,a))
        with edge(b,p,k):q(b,0,RO-RI,zl,zt,0,ST);q(b,RO*0+3,5,zl+.1,zl+2.3,-.03,'zj_door');b.box(0,RO-RI,0,.3,zt-1,zt,ST,'bs')
    # open roof frames
    zb=zf+.55
    for a0,a1 in((80,130),(238,285)):
        n=5
        for r,w in((RI+.35,.32),(RO-.35,.32),((RI+RO)/2,.2)):
            m=n*2 if lv>=0 else n
            for j in range(m):
                u,v=a0+(a1-a0)*j/m,a0+(a1-a0)*(j+1)/m;P=[pt(r-w,u),pt(r+w,u),pt(r+w,v),pt(r-w,v)];b.prism(P,zb-.65,zb,'zj_wall2',True,lv>=0)
        for j in range(n+1):
            a=a0+(a1-a0)*j/n
            with edge(b,pt(RI,a),pt(RO,a)):b.box(.5,RO-RI-.5,-.17,.17,zb-.55,zb-.02,'zj_wall2','')
            for r in(RI+.35,(RI+RO)/2,RO-.35):
                x,y=pt(r,a)
                with b.at(x,y,0,a):b.box(-.2,.2,-.25,.25,zl,zb-.6,'zj_wall2','bt')
    # end blocks
    for a0,a1,h,side in((53,80,16.4,'n'),(285,310.5,15.9,'s')):
        n=5;o=[pt(RO+.5,a0+(a1-a0)*j/n) for j in range(n+1)];i_=[pt(RI-.4,a0+(a1-a0)*j/n) for j in range(n+1)][::-1];P=o+i_
        for k,(p,r) in enumerate(edges4(P)):
            L=math.dist(p,r);face=(k==2*n+1) if side=='n' else (k==n)
            with edge(b,p,r):
                if not face:
                    ops=[(L/2-.95,L/2+.95,F+j*4.5+1.1,F+j*4.5+3.1,3) for j in range(3)] if k<n and k%2==1 else [];
                    if lv<0:hole(b,0,L,0,h,ST,ops,lv,rng)
                    elif ops:
                        for j in range(3):hole(b,0,L,F+j*4.5 if j else 0,F+(j+1)*4.5 if j<2 else h,ST,[ops[j]],lv,rng)
                    else:q(b,0,L,0,h,0,ST)
                    courses(L,.6,h,ops);continue
                # entrance front: canopy, tall windows with little balconies above it
                xc=L*.36 if side=='n' else L*.52;w=2.1;ops=[(xc-3.3,xc+3.3,F,F+3.0,6,.7),(xc-w,xc+w,F+4.6,F+8.0,4,1.1),(xc-w,xc+w,F+9.1,F+12.7,4,1.1)]
                for j,(z0,z1) in enumerate(((0,F+3.9),(F+3.9,F+8.6),(F+8.6,h))):hole(b,0,L,z0,z1,ST,[ops[j]],lv,rng,.35)
                courses(L,.6,h,ops)
                if lv>=0:
                    b.box(xc-4.2,xc+4.4,-2.6,0,F+3.35,F+3.6,'zj_stoned','n');b.box(xc-4.6,xc+4.6,-3.2,0,0,F*.5,'granite','nb');b.box(xc-4.6,xc+4.6,-2.8,0,F*.5,F,'granite','nb')
                    if lv>0:
                        for x in(xc-3.6,xc+3.8):b.tube((x,-2.4,F+3.6),(x,0,F+5.0),.03,'zj_rail',5)
                        for z in(F+9.0,F+4.55)[:1]:
                            b.box(xc-w-.5,xc+w+.5,-.95,0,z-.18,z,'zj_stoned','n')
                            for g in(.25,.5,.75,1.0):b.box(xc-w-.45,xc+w+.45,-.92,-.88,z+g-.02,z+g+.02,'zj_rail','n')
                            for x in(xc-w-.45,xc,xc+w+.42):b.box(x,x+.04,-.92,-.88,z,z+1.02,'zj_rail','n')
                        for j in(1,2):z=ops[j][3]+.12;b.box(xc-w-.6,xc+w+.6,-.7,-.64,z,z+.06,'zj_rail','');b.box(xc-w-.6,xc-w-.54,-.7,0,z,z+.06,'zj_rail','n');b.box(xc+w+.54,xc+w+.6,-.7,0,z,z+.06,'zj_rail','n')
        flatroof(b,P,h-.9,'roof_pale',.9,ST,'zj_stoned')
        # low glass porch at the inner corner and a set-back upper part
        if side=='n':
            m=[pt(r,a) for r,a in((RI+4,58),(RO-1.5,58),(RO-1.5,79),(RI+4,79))];b.prism(m,h-.9,h+1.7,ST,True,False,'roof_pale')
            Q=[pt(RI-.4,56),pt(RI-.4,70),pt(RI-4.8,70),pt(RI-4.8,56)];Q=Q if area(Q)>0 else Q[::-1];b.prism(Q,0,4.0,ST,True)
            for p,r in edges4(Q):
                L=math.dist(p,r)
                with edge(b,p,r):
                    if lv>=0:pane2(b,.5,L-.5,F,3.3,-.05,min(lv,1),rng,'zj_frame',3,.7)
    if lv>=0:
        for r,a,w,d,h in((29,150,4,2.4,1.6),(31,200,5,3,2.2),(28,226,4.4,3,2.4),(24,165,1.6,1.6,1.2)):
            x,y=pt(r,a)
            with b.at(x,y,0,a):b.box(-w/2,w/2,-d/2,d/2,zf+.1,zf+h,'zj_stoned','b')
        x,y=pt(28,182);b.cyl(.07,zf,zf+9,'zj_rail',x,y,8);b.face([(x,y,zf+7.2),(x,y+1.7,zf+6.9),(x,y+1.7,zf+8.1),(x,y,zf+8.8)],'flagred');b.face([(x,y,zf+8.8),(x,y+1.7,zf+8.1),(x,y+1.7,zf+6.9),(x,y,zf+7.2)],'flagred')
    b.pop()
# ------------------------------------------------------------------ 玉树园, 芝兰园: canteens between the slabs, with the coloured glass tube
def tube(b,x,y0,y1,lv,rng,zc=6.0,r=1.62,skew=0):
    L=y1-y0
    with b.at(x,y0,0,90+skew):
        n=max(6,round(L/1.55));A=[-22,8,38,64,90,116,142,172,202];pt=lambda a,k=1.:(-r*k*math.cos(math.radians(a)),zc+r*k*math.sin(math.radians(a)))
        A=A if lv>0 else [-22,8,64,116,172,202] if lv==0 else [-22,45,90,135,202];A=[-22,-7,8,23,38,51,64,77,90,103,116,129,142,157,172,187,202] if lv>1 else A;kl=4 if lv>1 else 2;w=L/n;cyc=('zj_purple','zj_clear','zj_teal','zj_clear','zj_purple','zj_teal')
        for i in range(n):
            for j,(a,c) in enumerate(zip(A,A[1:])):
                (ya,za),(yc,zc_)=pt(a),pt(c);low=j<kl or j>=len(A)-1-kl;m=cyc[(i+(3 if low else 0))%6]
                if low and i%3==1:m='glass_b'
                b.face([(w*i,ya,za),(w*(i+1),ya,za),(w*(i+1),yc,zc_),(w*i,yc,zc_)],m,None,True)
                if lv>0 and low and i%3==1:
                    for g in((0,1) if lv<2 else (1,) if j%2 else (0,)):
                        p,s=((ya,za),(yc,zc_));k=lerp(p,s,g);b.box(w*i,w*(i+1),k[0]-.04,k[0]+.04,k[1]-.03,k[1]+.03,'zj_frame','we')
            if lv>=0:
                for (a,c) in zip(A[::1 if lv>0 else 2],A[(1 if lv>0 else 2)::1 if lv>0 else 2]):
                    (ya,za),(yc,zc_)=pt(a,1.03),pt(c,1.03);b.face([(w*i-.05,ya,za),(w*i+.05,ya,za),(w*i+.05,yc,zc_),(w*i-.05,yc,zc_)],'zj_frame')
        Bq=[202,225,250,270,290,315,338]
        for a,c in zip(Bq,Bq[1:]):(ya,za),(yc,zc_)=pt(a,1.),pt(c,1.);b.face([(0,ya,za),(L,ya,za),(L,yc,zc_),(0,yc,zc_)],'zj_rail',None,True)
        if lv>=0:
            m=max(1,round(L/12))
            for i in range(m):
                xx=L*(i+.5)/m
                for d in(-.75,.75):b.cyl(.17,0,zc-1.3,'zj_rail',xx+d,0,10,False)
                b.box(xx-1.1,xx+1.1,-.12,.12,zc-2.1,zc-1.85,'zj_rail','')
def pylon(b,x,y,rot,t1,t2,en,lv):
    H=8.4;C=['zj_p0','zj_p1','zj_p2','zj_p3','zj_p4','zj_p5']
    with b.at(x,y,0,rot):
        b.box(-1.1,1.1,-1.1,1.1,0,.45,'granite','b')
        Z=[.45,3.2,4.6,5.7,6.7,7.6,H]
        for i in range(6):b.box(-.55,.55,-.45,.45,Z[i],Z[i+1],C[i],'b' if i==5 else 'bt')
        if lv>0:
            F='/System/Library/Fonts/Hiragino Sans GB.ttc'
            for i,c in enumerate(t1):text(b,c,0,-.45,7.25-i*.86,.6,'white',F,.05,1)
            text(b,en,0,-.45,7.25-len(t1)*.86+.35,.16,'white',F,.03,1)
            with b.at(.55,0,0,90):
                for i,c in enumerate(t2):text(b,c,0,0,6.3-i*.42,.3,'white',F,.04,1)
def canteen2(name,body,frame_,xt,yt,py,stair,t2,en):
    def f(s):
        W=home(s);b,lv,rng=s.b,s.lv,s.rng;P=[W(*p) for p in body];FR=[W(*p) for p in frame_];Hs=4.4;h=9.0;x=W(xt,0)[0]
        for k,(p,r) in enumerate(edges4(P)):
            L=math.dist(p,r)
            with edge(b,p,r):
                if k==0: # west front behind the tube
                    q(b,0,L,Hs+.3,h,0,'zj_wall2');hole(b,0,L,0,Hs+.3,'zj_stone',[(L*.3-2.6,L*.3+2.6,.45,3.5,4,.8),(L*.72-2.2,L*.72+2.2,.45,3.5,4,.8)],lv,rng,.4)
                    if lv>=0:b.box(0,L*.55,-2.4,0,3.75,4.0,'zj_wall2','n');b.box(0,L,-3.4,0,0,.22,'granite','nb');b.box(0,L,-3.,0,.22,.45,'granite','nb');pane2(b,L*.25,L*.75,Hs+1.2,h-1.3,-.05,min(lv,1),rng,'zj_frame',5)
                    if lv>0:text(b,name+'餐厅',L*.3,-2.4,4.02,.55,'zj_reddoor','/System/Library/Fonts/Hiragino Sans GB.ttc',.05,1.1)
                elif L>4:
                    n=max(1,round(L/4.2));w=L/n;south=k<len(P)-2
                    for g in range(2):
                        z=g*Hs+.0;hole(b,0,L,z if g else 0,z+Hs if g==0 else h,'zj_wall2',[(w*(j+.5)-1.55,w*(j+.5)+1.55,z+1.0,z+3.6,3,.8) for j in range(n)],lv,rng)
                        if south and lv>=0: # white louvred screens
                            for j in range(n):
                                if (j+g)%3==2:continue
                                m=9 if lv>1 else 5
                                for u in range(m):zz=z+.7+3.1*u/(m-1);b.box(w*j+.2,w*(j+1)-.2,-.62,-.5,zz-.05,zz+.05,'zj_wall2','n')
                                if lv>0:
                                    for xx in(w*j+.25,w*(j+1)-.3):b.box(xx,xx+.07,-.5,0,z+.6,z+3.9,'zj_rail','n')
                else:q(b,0,L,0,h,0,'zj_wall2')
        flatroof(b,P,h-.6,'roof_mid',.6)
        # white beam frame that runs round the building and out to the open tip
        zb=11.0
        for p,r in zip(FR,FR[1:]):
            L=math.dist(p,r)
            with edge(b,p,r):b.box(-.2,L+.2,-.25,.25,zb-.75,zb,'zj_wall2','')
        if lv>=0:
            for i in range(len(FR)):
                p=FR[i];dn=0 if i in(1,2) else h-.6
                with b.at(p[0],p[1],0,3):b.box(-.42,.42,-.42,.42,dn,zb-.75,'zj_wall2','bt')
        # roof: skylight grid in the west half, plant in the east half
        x0=P[0][0]+1.2;y1=P[0][1]-1.;y0=P[1][1]+1.5
        if lv>=0:
            for i in range(7):
                for j in range(3):
                    X=x0+.6+i*3.6;Y=y0+j*(y1-y0)/3
                    if i>4 and j==1:continue
                    b.box(X,X+2.9,Y+.3,Y+(y1-y0)/3-.4,h-.6,h-.1,'zj_wall2','bt');top(b,R(X,X+2.9,Y+.3,Y+(y1-y0)/3-.4),h-.1,'skylight')
            X=x0+27;b.box(X,X+9.5,y0+1,y0+7,h-.6,h+2.,'zj_sheet','b')
            for i in range(5 if lv>0 else 2):s.ac(X+12+rng.uniform(0,14),y0+rng.uniform(1,10),h-.6,2,'x')
            b.box(X+14,X+24,y0+4,y0+5.2,h-.3,h+.7,'steel','');[b.box(X+x,X+x+.3,y0+4.1,y0+5.1,h-.6,h-.29,'steel','bt') for x in(14.5,18.8,23.2)]
        a,c=W(xt,yt[0])[1],W(xt,yt[1])[1];tube(b,x,a,c,lv,rng)
        if stair and lv>=0: # glazed stair at the north end of the tube
            x0,x1,y0,y1=x-6.6,x-1.9,c-6.5,c-1.8;cm=('zj_clear','zj_teal','zj_clear','zj_purple','zj_clear','zj_clear','zj_teal','zj_clear')
            for e,(p,r) in enumerate(edges4(R(x0,x1,y0,y1))):
                L=math.dist(p,r)
                with edge(b,p,r):
                    for i in range(3):
                        for j in range(5):q(b,L*i/3,L*(i+1)/3,.1+j*1.5,1.6+j*1.5,0,cm[(i*3+j+e*2)%8])
                    if lv>0:
                        for i in range(4):b.box(L*i/3-.05,L*i/3+.05,-.07,0,0,7.6,'zj_frame','nbt')
                        for j in range(6):b.box(0,L,-.06,0,.1+j*1.5-.04,.1+j*1.5+.04,'zj_frame','nwe')
            b.box(x0-.2,x1+.2,y0-.2,y1+.2,7.6,7.8,'zj_wall2','');b.box(x1,x,y0+1.2,y1-1,4.3,4.5,'zj_rail','');b.box(x1,x,y0+1.2,y1-1,7.3,7.5,'zj_wall2','')
        p=W(*py);pylon(b,p[0],p[1],-62,name+'餐厅',t2,en,lv)
    return f
# ------------------------------------------------------------------ 节水基地: triangular house with a raised piece of roof, and the show-case canopy on the road
def jieshui(s):
    W=home(s);b,lv,rng=s.b,s.lv,s.rng;P=[W(*p) for p in((200.47,936.84),(243.25,938.88),(220.06,973.14))];ze=5.4;ov=.8
    G=(sum(p[0] for p in P)/3,sum(p[1] for p in P)/3);O=[]
    for i in range(3):p=P[i];d=math.dist(p,G);O.append((p[0]+(p[0]-G[0])/d*ov*2,p[1]+(p[1]-G[1])/d*ov*2))
    pk=(G[0]-.4,G[1]+1.2);zp=ze+3.1
    for i in range(3):
        p,r=O[i],O[(i+1)%3];b.face([(*p,ze+.12),(*r,ze+.12),(*pk,zp)],'zj_seam');L=math.dist(p,r)
        with edge(b,p,r):q(b,0,L,ze-.28,ze+.12,0,'zj_door')
        if lv>1:
            for j in range(1,34):
                t=j/34;a=lerp(p,r,t);u=1-abs(2*t-1);c=lerp(a,pk,0) if 0 else (a[0]+(pk[0]-lerp(p,r,.5)[0])*u,a[1]+(pk[1]-lerp(p,r,.5)[1])*u);z=ze+.12+(zp-ze-.12)*u;nx=(r[0]-p[0])/L*.03;ny=(r[1]-p[1])/L*.03
                b.face([(a[0]-nx,a[1]-ny,ze+.17),(a[0]+nx,a[1]+ny,ze+.17),(c[0]+nx,c[1]+ny,z+.04),(c[0]-nx,c[1]-ny,z+.04)],'zj_stonej')
    under(b,O,ze-.28,'zj_under')
    for i in range(3):
        p,r=P[i],P[(i+1)%3];L=math.dist(p,r)
        with edge(b,p,r):
            ops=[(L*.12+j*3.4,L*.12+j*3.4+1.6,1.6,3.0,2) for j in range(9)] if i else [(L*.13,L*.13+2.4,.15,2.7,2,.5)]+[(L*.3+j*3.6,L*.3+j*3.6+1.8,.9,2.6,2) for j in range(7)]
            hole(b,0,L,0,ze-.2,'zj_wall2',ops,lv,rng);
            if lv>=0:
                for z in(3.25,3.6):q(b,0,L,z,z+.07,-.012,'zj_groove')
                b.box(0,L,-.05,0,0,.5,'zj_stoned','nwe')
            if i==0 and lv>0:text(b,'清华大学节水科研教育基地',L*.73,0,3.9,.72,'zj_reddoor','/System/Library/Fonts/Supplemental/Songti.ttc',.08,1.1)
    # raised roof piece over the middle of the road side
    p,r=O[0],O[1];L=math.dist(p,r)
    with edge(b,p,r):
        D=((pk[0]-p[0])*-(r[1]-p[1])+(pk[1]-p[1])*(r[0]-p[0]))/L;m=(zp-ze-.12)/D;xc=((pk[0]-p[0])*(r[0]-p[0])+(pk[1]-p[1])*(r[1]-p[1]))/L;hh=1.5;zf=lambda y:ze+.12+m*y
        X=[xc-5.6,xc+5.6];Q=[(X[0],-.15),(X[1],-.15),(X[1],D-3.4),(xc,D-.2),(X[0],D-3.4)]
        b.face([(x,y,zf(y)+hh) for x,y in Q],'zj_seam')
        for a,c in edges4(Q):
            b.face([(*a,zf(a[1])-.1),(*c,zf(c[1])-.1),(*c,zf(c[1])+hh-.15),(*a,zf(a[1])+hh-.15)],'zj_wall2');b.face([(*a,zf(a[1])+hh-.15),(*c,zf(c[1])+hh-.15),(*c,zf(c[1])+hh),(*a,zf(a[1])+hh)],'zj_door')
    # exhibition canopy along the pavement
    p,r=W(204,929.6),W(238.5,931.2);L=math.dist(p,r)
    with edge(b,p,r):
        b.box(-.6,L+1.2,-1.6,2.6,3.05,3.35,'zj_steelw','');b.box(-.6,1.9,-1.3,2.4,0,3.05,'zj_stone','bt')
        if lv>=0:
            for j in range(12):
                x=3+(L-3.4)*j/11
                for y in(-1.1,2.1):b.box(x-.1,x+.1,y-.1,y+.1,0,3.05,'zj_steelw','bt')
            for a,c,y in((3.2,13.6,-.9),(16,25,-.9),(27,L-1.4,-.9),(12,30,1.7)):
                b.box(a,c,y,y+.35,.04,.85,'zj_rail','b');b.box(a,c,y+.02,y+.33,.85,2.45,'zj_frame','b');q(b,a+.1,c-.1,.98,2.32,y+.0,'zj_poster')
                if lv>0:
                    for k in range(int((c-a)/1.7)):
                        x=a+.4+k*1.7;q(b,x,x+rng.uniform(.5,1.2),1.15+rng.random()*.3,1.7+rng.random()*.45,y-.012,rng.choice(('zj_wmemb','zj_p3','zj_green','zj_p5','zj_clear')))
            q(b,.0,1.4,1.0,2.6,-1.33,'zj_poster')
# ------------------------------------------------------------------ 气膜馆
def qimo(s):
    q0=ring(s.id);W=home(s,1.9);b,lv,rng=s.b,s.lv,s.rng;P=[W(*p) for p in q0];x0,x1=min(p[0] for p in P)-.8,max(p[0] for p in P)+.8;y0,y1=min(p[1] for p in P)-.8,max(p[1] for p in P)+.8;h=9.6;Hw=(y1-y0)/2
    nx=int((x1-x0-9)/1.65);nx+=nx%2;ny=7;nc=5 if lv>=0 else 2
    if lv<0:nx,ny=(nx//2),3
    def out(d):
        a,c,e,f=x0+d,x1-d,y0+d,y1-d;r=max(.05,4.5-d*.42);O=[]
        for (cx,cy,t0,p,k) in((c-r,e+r,-90,None,0),(c-r,f-r,0,None,1),(a+r,f-r,90,None,2),(a+r,e+r,180,None,3)):
            for j in range(nc+1):t=math.radians(t0+90*j/nc);O.append((cx+r*math.cos(t),cy+r*math.sin(t),'c'))
            nxt=[(c,f-r),(a+r,f),(a,e+r),(c-r,e)][k];l=O[-1];m=(ny,nx,ny,nx)[k]
            for j in range(1,m):O.append((l[0]+(nxt[0]-l[0])*j/m,l[1]+(nxt[1]-l[1])*j/m,'s' if k in(1,3) else 'e',j))
        return O
    n=12 if lv>0 else 7 if lv==0 else 4;D=[Hw*(1-math.cos(math.pi/2*j/n))*.985 for j in range(n+1)];Z=[h*(1-(1-d/Hw)**2.5)**.5 for d in D];RG=[out(d) for d in D]
    for j in range(n):
        A,Bq=RG[j],RG[j+1];m=len(A)
        for i in range(m):
            k=(i+1)%m;c='zj_wmemb'
            if Z[j+1]<h*.93:
                side=A[i][2] if A[i][2]!='c' else A[k][2]
                if side=='s':
                    t=A[i][3] if len(A[i])>3 else 0
                    if (t//2)%2==1 if lv>=0 else t%2==1:c='zj_dteal'
                    else:c='zj_membc'
                else:c='zj_membc'
            b.face([(*A[i][:2],Z[j]),(*A[k][:2],Z[j]),(*Bq[k][:2],Z[j+1]),(*Bq[i][:2],Z[j+1])],c,None,True)
    top(b,[p[:2] for p in RG[-1]],Z[-1],'zj_wmemb')
    b.sweep([p[:2] for p in RG[0]],[(0,0),(.35,0),(.35,.35),(0,.35)],'zj_slab',True)
    # entrance house at the south-west corner, timber slats, on the road
    p=W(552.6,950.4)
    with b.at(p[0],p[1],0,0):
        L,Dp,hh=11.6,7.,4.4;b.box(0,L,0,Dp,0,hh,'zj_timber','bs');q(b,0,L,3.6,hh,-.25,'zj_wmemb');b.box(-.1,L+.1,-.25,0,3.6,hh+.05,'zj_wmemb','s')
        hole(b,0,L,0,3.6,'zj_timber',[(1.2,6.2,.12,3.05,4,.9)],lv,rng,.3)
        if lv>0:
            for j in range(1,24 if lv>1 else 12):
                z=3.6*j/(24 if lv>1 else 12)
                for a,c in((0,1.2),(6.2,L)) if z<3.1 else ((0,L),):q(b,a,c,z-.018,z+.018,-.01,'zj_door')
            F='/System/Library/Fonts/Hiragino Sans GB.ttc'
            for i,c in enumerate('气膜馆'):text(b,c,8.9,-.02,2.45-i*.95,.85,'white',F,.12,1)
            text(b,'中国电信',5.4,-.25,3.72,.55,'zj_ctblue',F,.04,1.1)
            b.box(.6,7.0,-2.1,-.0,2.95,3.02,'zj_rail','');
            for x in(.7,3.6,6.9):b.box(x-.04,x+.04,-2.1,-2.02,0,2.95,'zj_rail','bt')
        # black railing along the road side
        if lv>=0:
            x=L+.3;e=x+52
            for z in(.25,1.15,1.55):b.box(x,e,.6,.65,z,z+.05,'iron','')
            if lv>0:
                n=int((e-x)/(.16 if lv>1 else .3))
                for i in range(n+1):
                    u=x+(e-x)*i/n;big=i%16==0;w=.035 if big else .011
                    if big:b.box(u-w,u+w,.6,.67,0,1.95,'iron','b')
                    else:b.face([(u-w,.6,.1),(u+w,.6,.1),(u+w,.6,1.8),(u-w,.6,1.8)],'iron');b.face([(u+w,.603,.1),(u-w,.603,.1),(u-w,.603,1.8),(u+w,.603,1.8)],'iron')
# ------------------------------------------------------------------ small sheds
def shed(h,m,rf,S=None,door=('s',0,'flush',2.2,2.6),st=1,gable=None,ph=.4):
    def f(s):
        X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];S_=S or style(bay=3.6,w=1.6,h=1.5,sill=1.0,cols=2,rows=2,fr='zj_frame',lint=None);r=('flat',rf,ph) if not gable else ('gable',.3,rf,.5,gable)
        s.mass((min(X),max(X),min(Y),max(Y)),[h]*st,m,S_,r,[(door[0],(min(X)+max(X))/2 if door[1]==0 else door[1],*door[2:])] if door else (),pl=.3)
    return f
def express(s):
    """parcel station: sheet-metal hall with roller shutters and a sign"""
    b,lv=s.b,s.lv;X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];x0,x1,y0,y1=min(X),max(X),min(Y),max(Y);h=3.8;xm=(x0+x1)/2;hr=h+1.3
    for p,r in edges4(R(x0,x1,y0,y1)):
        L=math.dist(p,r)
        with edge(b,p,r):
            q(b,0,L,0,h,0,'zj_sheet')
            if L<17:b.face([(0,0,h),(L,0,h),(L/2,0,hr)],'zj_sheet')
            if lv>=0:
                n=int(L/4.6)
                for j in range(n):x=L*(j+.5)/n;q(b,x-1.6,x+1.6,.05,2.9,-.03,'zj_strip');[q(b,x-1.6,x+1.6,z,z+.03,-.04,'zj_rail') for z in ([.5+.4*k for k in range(6)] if lv>0 else [])]
                if L<17:b.box(1,L-1,-.15,0,3.05,3.9,'zj_shblue','n');(text(b,'学生区快递服务站',L/2,-.15,3.2,.55,'white','/System/Library/Fonts/Hiragino Sans GB.ttc',.04,1.1) if lv>0 else None)
    g=.5
    for sg in(-1,1):
        f=[(xm,y0-g,hr+.05),(xm,y1+g,hr+.05),(xm+sg*(xm-x0+g),y1+g,h-.05),(xm+sg*(xm-x0+g),y0-g,h-.05)];b.face(f[::-1] if sg>0 else f,'zj_shblue');b.face([(x,y,z-.08) for x,y,z in (f if sg>0 else f[::-1])],'zj_sheet')
        for A_,B_ in((f[1],f[2]),(f[2],f[3]),(f[3],f[0])):e=[(*A_[:2],A_[2]-.08),(*B_[:2],B_[2]-.08),B_,A_];b.face(e[::-1] if sg>0 else e,'zj_shblue')
def tent(s):
    b=s.b;r=5.2;b.lathe([(r,2.7),(r,3.0),(.0,4.6)],'zj_shblue',12);b.lathe([(0,4.5),(r,2.7)][::-1][::-1],'zj_shblue',12)
    for i in range(6):t=i*math.pi/3;b.cyl(.05,0,2.8,'steel',4.8*math.cos(t),4.8*math.sin(t),6,False)
    b.box(-1.6,1.6,-1.2,1.2,0,2.4,'zj_wall2','b')
SPEC={79696972:z1(1,(20,18),annex=(1,0)),79696973:z1(2,(20,0),annex=(1,0)),79696974:z1(3,(20,0),annex=(1,0)),79696964:z1(4,(18,22),True,(0,1)),79696965:z1(5,(0,22),True,(0,1)),79696966:z1(6,(0,22),True,(0,1)),79696968:z1(7,(0,0),True,h=6.4,NS=6,seven=True),
  79696969:z1(8,(20,20),annex=(1,1)),79696955:z1(9,(20,0),annex=(1,0)),79696956:z1(10,(20,0),annex=(1,0)),79696957:z1(11,(20,20),annex=(1,1)),79696958:z1(12,(0,20),annex=(0,1)),79696959:z1(13,(0,20),annex=(0,1))}
DK,GR,WM='roof_dark','zj_green','zj_wmemb'
SPEC.update({84644281:z2(14,(DK,DK,'roof_mid',WM)),79698971:z2(15,(WM,WM,WM,GR)),84644276:z2(16,(GR,GR,GR,GR)),84644273:z2(17,(GR,GR,GR,'roof_mid'))})
SPEC.update({79698988:z3(18),79698948:z3(19),79698950:z3(20),79698952:z3(21),79698956:z3(22),79698958:z3(23)})
from b_taoli_zijing import ZJY,TLY;SPEC[79696970]=ZJY                                     # 紫荆园, 桃李园: rebuilt from photos in b_taoli_zijing.py (was drum())
SPEC[79696971]=TLY
from b_clou import clou;SPEC[79697037]=clou                                        # C楼: rebuilt from photos in b_clou.py (the clou() above is the old one)
from b_zhilan_yushu import yushu,zhilan                    # 玉树园 and 芝兰园, rebuilt from photographs (blender/b_zhilan_yushu.py)
SPEC[226936600]=yushu
SPEC[226936599]=zhilan
from b_zijing_slab import fac3,Z3B,H3,N3                   # long fronts of 紫荆 18-23 behind the two canteens, measured from the same photographs; z3() above picks these up
SPEC[80342199]=jieshui;SPEC[83892658]=qimo;SPEC[354312341]=express;SPEC[1060946455]=tent
SPEC.update({83811670:shed(3.4,'render_grey','roof_mid',st=2),226936388:shed(3.8,'render_grey','roof_mid'),1060946454:shed(3.3,'zj_brick','roof_pale'),1060946456:shed(3.0,'zj_brick','zj_seam',gable='x',door=('s',0,'flush',1.4,2.3)),1113711577:shed(3.8,'zj_wall2','roof_pale'),1113711587:shed(3.0,'render_grey','roof_mid',door=('s',0,'flush',1.2,2.2))})
build=zone(SPEC)
