"""蒙民伟音乐厅, building 226671400. Building frame: origin = south-west corner of the tall hall, u east, v north, z above the street (the raised square is at Zp = 2.7).
Facts, camera solutions and what is inferred: research/b_yinyue.md; photos ref/mengmw and ref/bld_center (CREDITS.txt). Cladding helpers come from z_humanities, whose other halls use the same terracotta."""
from zkit import *
HW,XS,YS,XE,Y0,YN,YNN,XN,XNE=16.2,5.8,-7.5,39.2,-1.3,21.0,28.5,5.2,38.0          # wing roof edge; south wing west end, front, east end; hall south and north face; north wing north face, west and east end
XH=34.0;HT=lambda u:20.1-1.95*u/XH                                          # east end of the hall; its roof edge falls to the east
ZT,ZA,ZB,DV,PB,PW=14.4,12.45,6.18,.38,1.955,1.36                           # window pits: top, apex, foot, depth, pitch, width
def pit(b,x,Zz):
    """an inverted pyramid cut into the wall: window triangle leaning in above, two flanks, one face leaning out below"""
    cla=Zz.cla;A,Bb,C,D,P=V((x,0,ZT)),V((x+PW,0,ZT)),V((x+PW,0,ZB)),V((x,0,ZB)),V((x+PW/2,DV,ZA))
    if LV<0:b.face([D,C,P],'zh_y0');b.face([A,D,P],'zh_y1');b.face([C,Bb,P],'zh_y1');b.face([P,Bb,A],'zh_glassd');return
    cla(b,[D,C,P],'Y');cla(b,[A,D,P],'Y');cla(b,[C,Bb,P],'Y');b.face([P,Bb,A],'zh_wing')
    n=(Bb-P).cross(A-P).normalized();n=n if n.y<0 else -n;o=n*.02
    def bar(p,q,w):
        """flat bar in the window plane from p to q, w to the inner side"""
        r=[p+o,q+o,q+w+o,p+w+o];nn=(r[1]-r[0]).cross(r[2]-r[0]);r=r if nn.dot(n)>0 else r[::-1];b.face(r,'zh_fr')
        if LV>1:
            for i in range(4):e,f=r[i],r[(i+1)%4];b.face([e,e-o,f-o,f],'zh_fr')
    c=(A+Bb+P)/3
    for p,q in((A,Bb),(Bb,P),(P,A)):t=(q-p).normalized();w=(c-p)-t*(c-p).dot(t);bar(p,q,w.normalized()*.055)
    dn=(P-(A+Bb)/2);L=dn.length;dn/=L;ex=V((1,0,0));zt=.62*L                    # transom and the two uprights of the casement
    f=lambda s:PW/2*(1-s/L)
    m=A+ex*(PW/2);bar(m+dn*zt-ex*f(zt),m+dn*zt+ex*f(zt),dn*.035)
    for s in(-1,1):bar(m+ex*s*.36,m+ex*s*.36+dn*min(zt,(1-.36/(PW/2))*L),ex*-s*.035)
def cam(b,x,y,z,ax=(0,-1)):
    """white dome camera on a bracket"""
    if LV<1:return
    ux,uy=ax;e=(x+ux*.45,y+uy*.45);b.tube((x,y,z),(*e,z),.03,'zh_cam',6);r=.13
    b.at(e[0],e[1],0);b.lathe([(.05,z+.04),(r,z-.02),(r,z-.2),(.09,z-.32),(0,z-.36)],'zh_cam',10);b.pop()
PLAIN.update(zh_y0=((.196,.055,.032),.66,0),zh_y1=((.184,.050,.029),.66,0),zh_y2=((.207,.060,.036),.66,0),zh_hole=((.012,.015,.018),.35,0),zh_yg=((.045,.016,.012),.85,0),zh_fr=((.014,.017,.019),.6,0),zh_cang=((.085,.105,.10),.25,.2),zh_cam=((.72,.72,.70),.4,0),zh_wing=((.022,.042,.047),.06,0),zh_ledge=((.255,.205,.17),.8,0),zh_plat=((.30,.29,.27),.85,0),zh_board=((.26,.05,.30),.5,0))
def yinyue(s):
    import z_humanities as Zz
    cla,wal,rev,gl,rf,edge_,Zp,GA=Zz.cla,Zz.wal,Zz.rev,Zz.gl,Zz.rf,edge,Zz.Zp,Zz.GA
    T1,TJ='zh_t1','zh_tj'
    if 'Y' not in Zz.K:Zz.K['Y']=dict(h=.3,L=1.3,j=.016,t=('zh_y0','zh_y1','zh_y0','zh_y2'),m='zh_tj',up=0,sub=0)      # the courses of this hall measured on the photographs: 0.30 m
    with Zz.W(s) as w:
        b=w.at(330.66,-214.25,0,GA)
        # ---------------------------------------------------------------- tall hall. West front: six pleats that step out of the wall under the roof edge, a narrow dark groove between two pleats
        L=YN-Y0;Wt=HT(0);zt,zp0=Wt-.35,14.75;av=[Y0+2.1+3.68*k for k in range(6)];sv=[v+2.1 for v in av[:-1]];pr,e=.56,.07
        with edge_(b,(0,YN),(0,Y0)):
            X=lambda v:YN-v;sl=[(X(v)-.15,X(v)+.15,4.4,zt) for v in sv] if LV>=0 else []
            lo=(.3,L-.3,.18,.92);wal(b,'Y',0,L,1.2,Wt,sl);wal(b,T1,0,L,0,1.2,[lo] if LV>0 else ())
            for q in sl:rev(b,*q,0,.42,'Y');b.face([(q[0],.42,q[2]),(q[1],.42,q[2]),(q[1],.42,q[3]),(q[0],.42,q[3])],'zh_yg')
            for k,v in enumerate(av):                # each pleat is a ridge at the roof edge that dies out downwards; long flank on its north side, short one on its south side
                xa=X(v);xl=X(sv[k])+.2 if k<5 else 0;xr=X(sv[k-1])-.2 if k else L;f=e/pr
                F,R_,S,P_,Fl,Sr=(xl,0,zt),(xa,-pr,zt),(xr,0,zt),(xa,-e,zp0),(xa-(xa-xl)*f,0,zp0),(xa+(xr-xa)*f,0,zp0)
                cla(b,[F,Fl,P_,R_],'Y');cla(b,[R_,P_,Sr,S],'Y');b.face([F,R_,S],T1);b.face([Fl,Sr,P_],TJ)
            if LV>0:
                rev(b,*lo,0,.12,T1);b.face([(lo[0],.12,lo[2]),(lo[1],.12,lo[2]),(lo[1],.12,lo[3]),(lo[0],.12,lo[3])],'zh_yg')
                for i in range(6 if LV>1 else 0):b.box(lo[0],lo[1],.06,.115,lo[2]+.06+i*.115,lo[2]+.1+i*.115,'zh_steel','ewn')
                for i in range(1,11):x=lo[0]+(lo[1]-lo[0])*i/11;b.box(x-.03,x+.03,.05,.12,lo[2],lo[3],'zh_steel','ntb')
            if LV>=0:b.box(-.02,L+.02,-.24,0,1.06,1.2,'zh_t2','n')
        c0=18.0
        with edge_(b,(0,Y0),(XH,Y0)):                  # south side beside the glass slot, and above the south wing
            wal(b,'Y',0,XS+.42,0,HW);wal(b,'Y',XS+.42,XH,HW-.9,HW);wal(b,'Y',0,XH,HW,c0) if LV<0 else wal(b,'Y',0,XH,HW,c0);cla(b,[(0,0,c0),(XH,0,c0),(XH,0,HT(XH)),(0,0,Wt)],'Y');cam(b,.6,0,3.0)
        with edge_(b,(XH,YN),(0,YN)):
            wal(b,'Y',XH-XN-.47,XH,0,HW);wal(b,'Y',0,XH-XN-.47,HW-.9,HW);wal(b,'Y',0,XH,HW,c0);cla(b,[(0,0,c0),(XH,0,c0),(XH,0,Wt),(0,0,HT(XH))],'Y');cam(b,XH-.6,0,3.0)
        with edge_(b,(XH,Y0),(XH,YN)):wal(b,'Y',0,YN-Y0,HW-.9,HT(XH))
        us=16.0;zE=17.2                               # roof: the west part climbs with the edge, the east part lies about two metres below it
        zr=lambda u:HT(u)-.12-.33*u/us if u<=us else zE
        if LV<0:b.face([(0,Y0,Wt),(XH,Y0,HT(XH)),(XH,YN,HT(XH)),(0,YN,Wt)],'zh_roofg')
        else:
            t=.3
            for (p,q) in(((0,Y0),(XH,Y0)),((XH,Y0),(XH,YN)),((XH,YN),(0,YN)),((0,YN),(0,Y0))):
                i=lambda c:(min(max(c[0],t),XH-t),min(max(c[1],Y0+t),YN-t));a,c=i(p),i(q);b.face([(*p,HT(p[0])),(*q,HT(q[0])),(*c,HT(c[0])),(*a,HT(a[0]))],T1)
                r=[a,c]
                if p[1]==q[1]:r=[a,(us,a[1]),c]
                for g,h in zip(r,r[1:]):
                    zz=(lambda u:zr(min(u,us))) if max(g[0],h[0])<=us+.01 else (lambda u:zE);b.face([(*h,zz(h[0])),(*g,zz(g[0])),(*g,HT(g[0])),(*h,HT(h[0]))],T1)
            s=Y0+t;n=YN-t
            b.face([(t,s,zr(t)),(us,s,zr(us)),(us,n,zr(us)),(t,n,zr(t))],'zh_roofg');b.face([(us,s,zE),(XH-t,s,zE),(XH-t,n,zE),(us,n,zE)],'zh_roofg');b.face([(us,s,zE),(us,n,zE),(us,n,zr(us)),(us,s,zr(us))],'zh_beige')
            if LV>0:b.box(us-.14,us+.1,s,n,zr(us)-.02,zr(us)+.1,'zh_beige','b')
        # ---------------------------------------------------------------- south wing: fifteen window pits, four times three doors on the square
        def front(L,x0,PI,DR):
            """a wall of the wing with pits PI and doors DR (indices of the 1.945 m grid from x0)"""
            Xp=[x0+i*PB for i in PI];ops=[(x0+i*PB,x0+i*PB+PW,Zp,Zp+2.7) for i in DR] if LV>=0 else []
            wal(b,'Y',0,L,0,HW,ops+[(x,x+PW,ZB,ZT) for x in Xp])
            for x in Xp:pit(b,x,Zz)
            for a,c,e,f in ops:
                rev(b,a,c,e,f,0,.95,'Y','b');b.face([(a,0,e+.01),(c,0,e+.01),(c,.95,e+.01),(a,.95,e+.01)],'zh_step');gl(b,a,c,e+.01,f,.95,1,1,'zh_glassd',zs=[e+.05,e+2.12,f-.04])
                if LV>0:
                    m=(a+c)/2;b.box(m-.03,m+.03,.88,.95,e,e+2.12,'zh_fr','nbt')
                    for q in(-1,1):b.tube((m+q*.1,.84,e+.85),(m+q*.1,.84,e+1.35),.016,'steel',6)
        with edge_(b,(XS,YS),(XE,YS)):
            front(XE-XS,2.55,range(15),[i for i in range(15) if i%4!=3]);cam(b,.42,0,5.45)
            Zz.vtext(b,'蒙民伟音乐厅',1.12,12.0,.8,'zh_gold',sp=1.05)
        with edge_(b,(XE,YS),(XE,12.1)):front(12.1-YS,1.4,(0,1,2,5,6,7),(0,1,2,5,6,7));cam(b,.5,0,5.45)
        with edge_(b,(XE,12.1),(XE,YN)):wal(b,'Y',0,YN-12.1,13.2,HW)
        with edge_(b,(XS,Y0),(XS,YS)):              # west end: tall glass slot in the corner to the hall, below it a door under a small canopy
            g=1.8;zg=HW-.85;wal(b,'Y',0,Y0-YS,0,HW,[(0,g,2.95,zg),(.25,1.55,0,2.35),(4.6,5.8,0,2.2)]);rev(b,0,g,2.95,zg,0,.4,'Y','l');gl(b,0,g,2.95,zg,.4,2,1,'zh_wing',zs=[2.95+(zg-2.95)*i/8 for i in range(9)])
            for x0,x1,z in((.25,1.55,2.35),(4.6,5.8,2.2)):
                rev(b,x0,x1,0,z,0,.45,'Y','b');b.face([(x0,.45,0),(x1,.45,0),(x1,.45,z),(x0,.45,z)],'zh_red' if x0<1 else 'zh_glassd')
                if LV>0:b.box((x0+x1)/2-.02,(x0+x1)/2+.02,.41,.45,0,z,'zh_fr','nbt')
            if LV>=0:
                b.box(-.02,2.1,-1.9,0,2.72,2.8,'zh_cang','n')
                for y in(-1.85,-1.2,-.55):b.box(-.02,2.1,y-.05,y+.05,2.56,2.72,'zh_steel','t')
                b.box(3.85,4.4,-.03,0,1.35,2.0,'zh_board','n')
        # ---------------------------------------------------------------- north wing: ten columns of seven small square windows, a low row beneath
        with edge_(b,(XNE,YNN),(XN,YNN)):
            L=XNE-XN;ops=[];lx=lambda i:L-4.6-i*2.55
            for i in range(10):
                x=lx(i)
                for r in range(7):z=4.75+r*1.55;ops.append((x-.34,x+.34,z-.29,z+.29))
                if i in(0,2,3,4,5):ops.append((x-.3,x+.3,1.8 if i<4 else 2.2,2.85))
            d=(lx(1)-.5,lx(1)+.5,.42,2.85)
            gs=(.0,2.2,4.0,HW-1.5)                  # upright glazing in the corner to the porch of the 校史馆
            if LV<0:ops=[]
            wal(b,'Y',0,L,0,HW,ops+([d,gs] if LV>=0 else []))
            for o in ops:rev(b,*o,0,.16,'Y');b.face([(o[0],.16,o[2]),(o[1],.16,o[2]),(o[1],.16,o[3]),(o[0],.16,o[3])],'zh_hole')
            if LV>=0:
                rev(b,*gs,0,.3,'Y');gl(b,*gs,.3,2,6,'zh_wing');rev(b,*d,0,.3,'Y');gl(b,*d,.3,1,1,'zh_glassd');b.box(d[0]-.5,d[1]+.25,-1.15,0,0,.42,'zh_ledge','nb');b.box(d[0]-.9,d[0]-.5,-1.15,0,0,.21,'zh_ledge','nb')
            cam(b,L-.5,0,3.5)
            if LV>=0:b.box(.3,L+.1,-.95,0,-.03,.03,'zh_plat','bn')                 # paved strip along the foot of the wall
        with edge_(b,(XN,YNN),(XN,YN)):
            L=YNN-YN;q0=L-3.4;zc=4.8;zg=HW-.95
            wal(b,'Y',0,q0,1.2,HW);wal(b,'Y',q0,L,zg,HW);wal(b,T1,0,q0,0,1.2,[(.35,q0-.45,.2,.92)] if LV>0 else ())
            if LV>0:rev(b,.35,q0-.45,.2,.92,0,.12,T1);b.face([(.35,.12,.2),(q0-.45,.12,.2),(q0-.45,.12,.92),(.35,.12,.92)],'zh_yg')
            for i in range(6 if LV>1 else 0):b.box(.35,q0-.45,.06,.115,.26+i*.115,.3+i*.115,'zh_steel','ewn')
            if LV>=0:b.box(-.02,q0-.02,-.24,0,1.06,1.2,'zh_t2','n')
            rev(b,q0,L,.5,zg,0,.45,'Y','rb');Zc=[zc+(zg-zc)*f for f in(0,.16,.2,.375,.41,.58,.77,1)];gl(b,q0,L,zc,zg,.45,3,1,'zh_wing',zs=Zc);b.face([(q0,.45,.5),(L,.45,.5),(L,.45,zc),(q0,.45,zc)],'zh_t1')
            if LV>=0:
                m=(q0+L)/2-.1;b.box(q0+.15,L-.15,.40,.45,.5,zc-.25,'zh_red','nb')
                for x in(m,):b.box(x-.015,x+.015,.385,.40,.5,zc-.25,TJ,'nb')
                for x in(m-.16,m+.16):b.tube((x,.33,1.3),(x,.33,2.9),.025,'zh_steel',6)
                b.box(q0-.35,L,-4.7,.45,0,.5,'zh_plat','bn' if 0 else 'b')
                for i in range(3):b.box(q0-.35-(i+1)*.36,q0-.35-i*.36,-4.7,0,0,.5-(i+1)*.125,'zh_plat','be')
                z=zc+.12;xa,xb=q0-.25,L;ya=-4.5;b.box(xa,xb,ya,.0,z,z+.06,'zh_cang','n')      # glass canopy on a steel grid, hung from two rods
                for i in range(8):y=ya+.08+i*(-ya-.16)/7;b.box(xa+.05,xb-.02,y-.05,y+.05,z-.2,z,'zh_steel','t')
                if LV>0:
                    for i in range(5):x=xa+.2+i*(xb-xa-.4)/4;b.box(x-.04,x+.04,ya+.1,-.05,z-.3,z-.2,'zh_steel','t')
                for x in(q0+.85,q0+1.95):b.tube((x+.1,ya+.5,z+.03),(x,.42,9.3),.055,'zh_steel',8)
        with edge_(b,(XNE,YN),(XNE,YNN)):wal(b,'Y',0,YNN-YN,0,HW)
        with edge_(b,(XE,YN),(XNE,YN)):wal(b,'Y',0,XE-XNE,0,HW)
        rq=[(XS,Y0),(XS,YS),(XE,YS),(XE,YN),(XNE,YN),(XNE,YNN),(XN,YNN),(XN,YN),(XH,YN),(XH,Y0)]     # one L-shaped roof round the hall
        if LV<0:b.fill([(x,y,HW) for x,y in rq],'zh_roof')
        else:
            b.fill([(x,y,HW-.6) for x,y in rq],'zh_roof');o=rq[:8]
            b.sweep([(x,y) for x,y in o],[(0,HW),(.03,HW+.01),(.03,HW+.06),(-.3,HW+.06),(-.3,HW-.6)],T1)
        if LV>0:
            for x,y,l,h in((24.5,26.0,2.6,1.3),(26.4,24.4,1.2,.9),(28.6,26.4,1.0,.8)):b.box(x,x+l,y,y+1.2,HW-.6,HW-.6+h,'acbox','b')
        w.pop()
PLAIN.update(zh_roofg=((.33,.32,.275),.9,0))
