"""机械工程馆 (1934, 沈理源): south front on 清华路 as it stands after the refurbishment (photos of November 2025, ref/jixie_tongfang/jx_2025_*).
Replaces jixie() of z_old.py; that module imports this one, so its helpers (run, flatroof, lantern, plaque ...) are fetched at call time.
The front was solved from two photos taken square on (clean fit, 6 px on 2000 px) and scaled on the satellite: see research/b_jixie.md.  North, west and east sides and the later east wing: no photo, sober continuation."""
from zkit import *
SIZE.update(jt_brickl=2,jt_brick=2,jt_stone=3,zo_gran=4)
PLAIN.update(jt_wht=((.74,.73,.69),.75,0),jt_sash=((.225,.275,.30),.45,.1),jt_ochre=((.50,.315,.135),.85,0),jt_doorb=((.165,.245,.280),.45,0),jt_stj=((.085,.070,.050),.95,0),jt_cream=((.70,.62,.46),.8,0),jt_pipe=((.018,.016,.015),.5,.2),jt_plq=((.022,.024,.026),.3,.1),jt_brz=((.060,.036,.018),.35,.5),jt_slate=((.055,.070,.090),.4,.1),
  jt_au=((.55,.38,.12),.35,.6),jt_goldl=((.80,.64,.34),.4,.2),jt_corner=((.27,.285,.31),.7,0),jt_incise=((.30,.20,.075),.8,0),jt_red2=((.34,.055,.045),.75,0),jt_glb=((.88,.87,.82),.3,0),jt_lens2=((.33,.34,.31),.15,0),jt_canopy=((.055,.055,.055),.7,.1),jt_ink2=((.030,.028,.024),.7,0),jt_gdark=((.022,.028,.033),.05,0),jt_gblind=((.33,.34,.33),.35,0),
  jt_gsky=((.075,.105,.125),.05,0),jt_postg=((.33,.34,.35),.4,.5),jt_stpr=((.62,.03,.025),.5,0),jt_stpw=((.78,.77,.75),.5,0),jt_yel=((.70,.36,.02),.5,0))
M='jt_brickl';WT='jt_wht';GN='zo_gran';SH='jt_sash'
# heights solved from the photos (m over the pavement)
ZB=1.24;G0,G1=1.27,3.90;U0,U1=6.45,8.35;ZC=8.60;CH=.66;ZP=10.10            # plinth; ground and upper windows; underside of the white frieze, height of the cornice; coping of the brick parapet behind it
P0,P1,P2,P3=6.42,7.76,8.14,9.67;ZK=9.93;CK=.56;ZT=11.80                    # pavilion: two windows one over the other, cornice, top of the white blocking
XC=-22.;YF=-20.;WS=-16.7                                                   # axis, front of the projecting middle, front of the long wings
X1,X2,X3=2.74,4.50,8.50;Y1,Y2=YF-.45,YF-.25                                # half widths and fronts: pavilion, one-window strip, two-window strip
def Q(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def steel(cols=4,rows=8,cas=((1,3,1,3),(1,3,5,7)),rev=.17,sill=True,curt=.18):
    """steel window: thin bars, opening casements (col0,col1,row0,row1 counted from the sill) in heavier frames"""
    def f(s,xc,w,z,h,m):
        b=s.b;x0,x1=xc-w/2,xc+w/2;r=s.rng.random();G='jt_gdark' if r<.55 else 'jt_gsky' if r<.8 else 'glass';top=s.rng.random()<curt
        if LV<0:
            Q(b,x0,x1,z,z+h,0,G)
            return
        o=[(x0,z),(x1,z),(x1,z+h),(x0,z+h)]
        for (p,q),(u,v) in zip(o,o[1:]+o[:1]):b.face([(p,0,q),(u,0,v),(u,rev,v),(p,rev,q)],m if v!=q or q>z+.1 else (WT if sill else GN))
        Q(b,x0,x1,z,z+h,rev,G);fr=.05;t=.014;y=rev
        def bar(a,c,e,g,d=.03,sk='n'):
            if LV>1:b.box(a,c,y-d,y,e,g,SH,sk)
            else:Q(b,a,c,e,g,y-d,SH)
        bar(x0,x0+fr,z,z+h);bar(x1-fr,x1,z,z+h);bar(x0+fr,x1-fr,z,z+fr);bar(x0+fr,x1-fr,z+h-fr,z+h)
        if LV<1:
            for i in range(1,cols):x=x0+w*i/cols;Q(b,x-t,x+t,z+fr,z+h-fr,y-.02,SH)
            for j in range(2,rows,2):e=z+h*j/rows;Q(b,x0+fr,x1-fr,e-t,e+t,y-.021,SH)
        else:
            for i in range(1,cols):x=x0+w*i/cols;bar(x-t,x+t,z+fr,z+h-fr,.026)
            for j in range(1,rows):e=z+h*j/rows;bar(x0+fr,x1-fr,e-t,e+t,.027)
            for a,c,e,g in cas:
                a,c,e,g=x0+w*a/cols,x0+w*c/cols,z+h*e/rows,z+h*g/rows;k=.030
                for q in((a-k,a+k,e-k,g+k),(c-k,c+k,e-k,g+k),(a+k,c-k,e-k,e+k),(a+k,c-k,g-k,g+k)):bar(*q,.05)
            if top:e=z+h*3/rows;Q(b,x0+fr,x1-fr,e,e+h/rows*s.rng.choice((.7,1.,1.6)),y-.006,'jt_gblind')      # half-lowered white blind seen through the panes
        if sill:b.box(x0-.09,x1+.09,-.09,.02,z-.15,z,WT,'n')
    return f
GW=steel(4,8,sill=False);UW=steel(4,6,((1,3,0,3),),curt=.1);PW=steel(4,4,((1,3,0,2),),curt=.1);WG=steel(6,8,((2,4,1,3),(2,4,5,7)),sill=False);WU=steel(6,6,((2,4,0,3),),curt=.1)
def run(s,L,rows,m,x0=0):
    """wall with openings; far off: one wall face with the panes laid on it"""
    import z_old as Z
    if LV>=0:Z.run(s,L,rows,m,x0);return
    Q(s.b,x0,L,rows[0][0],rows[-1][1],0,m)
    for _,_,ops in rows:
        for xc,w,z,h,fn in ops:Q(s.b,xc-w/2,xc+w/2,z,z+h,-.04,'jt_doorb' if fn.__name__=='dr' else 'jt_gdark')
def wall_(s,L,g,u,wg=.76,wu=.76,G=GW,U=UW,z1=ZC,x0=0):
    run(s,L,[(0,5.2,[(x,wg,G0,G1-G0,G) for x in g]),(5.2,z1,[(x,wu,U0,U1-U0,U) for x in u])],M,x0)
def lint(b,x0,x1,z,h=.30):
    """bricks on end over an opening"""
    if LV<1:return
    k=SIZE[M];b.face([(x0-.1,-.006,z),(x1+.1,-.006,z),(x1+.1,-.006,z+h),(x0-.1,-.006,z+h)],M,[(.0,-(x0-.1)/k),(.0,-(x1+.1)/k),(h/k,-(x1+.1)/k),(h/k,-(x0-.1)/k)])
def top(s,path,closed,z=ZC,h=CH,out=.60,par=True):
    """white cornice with blocks; brick parapet with an ochre coping on it, set back from the edge"""
    import z_old as Z
    b=s.b;Z.boxcornice(s,path,z,WT,out,h,(.17,.30,.82),closed,fr=.42)
    if par:b.sweep(path,[(-.12,z+h-.02),(-.12,ZP-.13)],M,closed);b.sweep(path,[(-.12,ZP-.13),(-.06,ZP-.13),(-.06,ZP),(-.48,ZP),(-.48,z+h-.1)] if LV>=0 else [(-.12,ZP-.13),(-.12,ZP),(-.48,ZP),(-.48,z+h-.1)],'jt_ochre',closed)
def pipe(b,x,y,z1,z0=.1):
    if LV<0:return
    if LV<1:b.box(x-.055,x+.055,y-.11,y,z0,z1,'jt_pipe','nbt');return
    b.tube((x,y-.07,z0),(x,y-.07,z1),.068,'jt_pipe',7);b.box(x-.10,x+.10,y-.17,y,z1-.05,z1+.22,'jt_pipe','')
    for z in(1.5,3.9,6.3):
        if z<z1:b.box(x-.075,x+.075,y-.14,y,z,z+.05,'jt_pipe','n')
def jixie(s):
    import z_old as Z
    Z.dim(s,-4.2,2.9);b=s.b;W0,W1,WN=-54.3,10.3,-3.2;ZR=ZP-.55
    # ---- long block, windows of six panes every 2.87 m counted from the middle [2018 photo, west wing; 2025, east wing]
    off=[12.25+2.87*k for k in range(7)]
    def long_(k,L):
        if k in(0,2):
            if k==0:X=[XC+e*o-W0 for o in off for e in(-1,1)]
            else:X=[W1-(XC+e*o) for o in off for e in(-1,1)]+[W1-XC+d for d in(-8.6,-5.74,-2.87,0,2.87,5.74,8.6)]
        else:X=[L/2+d for d in(-4.3,0,4.3)]
        wall_(s,L,X,X,1.72,1.72,WG,WU)
        for x in X if k in(0,1,3) else ():lint(b,x-.86,x+.86,G1)
        if k==0:
            for o in(9.0,17.9+.06,26.6):
                for e in(-1,1):pipe(b,XC+e*o-W0,0,ZC-.05)
        elif k==2:
            for o in(1.2,22.,43.,L-1.2):pipe(b,o,0,ZC-.05)
        if k==0 and LV>0:                                       # split units between the west windows [2018, 2025]
            for x,z in((XC-off[1]-1.43-W0,2.75),(XC-off[1]-1.43-W0,1.95),(XC-off[4]-1.43-W0,2.3)):Z.acu(b,x,z,-.05)
    main=R(W0,W1,WS,WN);Z.walls(s,main,long_);Z.plinth(b,main,ZB,GN,.16);top(s,main,True);Z.flatroof(s,R(W0+.3,W1-.3,WS+.3,WN-.3),ZR,'roof_pale')
    # ---- projecting middle: two-window strips, one-window strips, pavilion
    for e in(-1,1):
        for h0,h1,yf,xs in((X2,X3,YF,(5.62,7.46)),(X1,X2,Y2,(3.57,))):
            a,c=sorted((XC+e*h0,XC+e*h1));P=[(a,WS),(a,yf),(c,yf),(c,WS)]
            for i,(p,q) in enumerate(zip(P,P[1:])):
                L=math.dist(p,q);out=(i==0)==(e<0)
                if i!=1 and not out:continue                    # hidden cheek
                with edge(b,p,q):
                    if i==1:
                        X=[XC+e*x-a for x in xs];wall_(s,L,X,X)
                        for x in X:lint(b,x-.38,x+.38,G1);lint(b,x-.38,x+.38,U1,.2)
                    else:Q(b,0,L,0,ZC,0,M)
            path=P if e>0 and 0 else (P[:3] if e<0 else P[1:])
            Z.plinth(b,path,ZB,GN,.16,False);top(s,path,False);b.fill([(x,y,ZR) for x,y in P],'roof_pale')
    for e in(-1,1):pipe(b,XC+e*(X2+.09),YF,ZC-.02);pipe(b,XC+e*(X3-.16),YF,ZC-.02) if 0 else None
    # ---- pavilion
    H=X1;P=R(XC-H,XC+H,Y1+.16,-14.5);PC=1.79                      # wall between the piers lies .16 back
    def pav(k,L):
        if k!=0:Q(b,0,L,0,ZK,0,M);return
        c=L/2
        def dr(s,xc,w,z,h,mm):door(b,xc-w/2,xc+w/2,z,z+h)
        lo=[(c+e*.61,.76,P0,P1-P0,PW) for e in(-1,1)];hi=[(c+e*.61,.76,P2,P3-P2,PWH) for e in(-1,1)]
        run(s,L,[(0,5.2,[(c,1.50,1.28,2.90,dr)]),(5.2,7.95,lo),(7.95,ZK,hi)],M)
        for e in(-1,1):lint(b,c+e*.61-.38,c+e*.61+.38,P1,.3)
        for e in(-1,1):
            x=c+e*(PC+H)/2;w=(H-PC)/2;b.box(x-w,x+w,-.16,0,0,ZK,M,'nbt')
            b.box(x-w-.02,x+w+.02,-.19,0,9.50,ZK+.05,WT,'n');Z.relief(b,x-.36,x+.36,9.78,10.05,-.195) if 0 else panel(b,x-.36,x+.36,9.70,9.98,-.19)
            Q(b,x-.12,x+.12,7.97,9.42,-.163,'jt_red2')
            if LV>0:
                b.box(x-.15,x+.15,-.21,-.16,9.40,9.47,'jt_red2','n')
                for i in range(4):b.box(x-.118+.062*i,x-.078+.062*i,-.205,-.16,7.97,9.40,'jt_red2','n')
            if LV>=0:lamp(b,x-e*.02,3.36,-.16)
        if LV>=0:
            x=c-(PC+H)/2;Q(b,x-(H-PC)/2,x+(H-PC)/2,ZB,2.58,-.1615,'jt_brick');plate(b,x-.44,x+.44,2.61,3.15,-.16,'jt_plq',(('能源与动力工程系',.112,.265,KAI(),'jt_goldl'),('Department of Energy and Power Engineering',.036,.175,ROM,'jt_stpw')))
            x=c+(PC+H)/2+.05
            for i in range(4):plate(b,x-.33,x+.33,1.35+.483*i,1.71+.483*i,-.16,'jt_brz',lines=3)
            x=c+4.23
            for i,mm in enumerate(('jt_slate','jt_slate','jt_slate','jt_brz','jt_plq')):plate(b,x-.26,x+.26,1.38+.485*i,1.72+.485*i,.20-(Y1+.16-Y1)-.0 if 0 else (Y2-(Y1+.16)),mm,lines=2)
        for e in(-1,1):pipe(b,c+e*(H+.09),Y2-(Y1+.16),ZC-.02)
    Z.walls(s,P,pav);pp=[(XC-H,WS),(XC-H,Y1),(XC-PC,Y1),(XC-PC,Y1+.16),(XC-1.55,Y1+.16)];Z.plinth(b,pp,ZB,GN,.16,False);Z.plinth(b,[(2*XC-x,y) for x,y in pp[::-1]],ZB,GN,.16,False)
    PP=R(XC-H,XC+H,Y1,-14.5);Z.boxcornice(s,PP,ZK,WT,.58,CK,(.15,.24,.60),True,fr=.34);b.box(XC-PC,XC+PC,Y1,Y1+.17,ZK,ZK+.3,WT,'nte')
    zb=ZK+CK;b.fill([(x,y,zb) for x,y in PP],'roof_pale')
    y0,y1=Y1+.12,Y1+.5;h=2.45;A=[(XC-h,zb),(XC+h,zb),(XC+h,ZT-.17),(XC+.95,ZT-.17),(XC+.88,ZT-.08),(XC+.72,ZT),(XC-.72,ZT),(XC-.88,ZT-.08),(XC-.95,ZT-.17),(XC-h,ZT-.17)]
    b.xz(A,y0,y1,WT)
    for e in(-1,1):b.box(XC+e*(h-.17)-.17,XC+e*(h-.17)+.17,y1,-14.7,zb,ZT-.3,WT,'bs')
    b.box(XC-h+.34,XC+h-.34,-15.04,-14.7,zb,ZT-.3,WT,'bwe')
    for a,c,z0,z1 in((-.64,.64,11.10,11.46),(-2.12,-1.74,11.02,11.28),(1.74,2.12,11.02,11.28)):panel(b,XC+a,XC+c,z0,z1,y0)
    if LV>0:
        b.tube((XC,Y1+.66,zb),(XC,Y1+.66,15.85),.045,'steel',7,.028);b.ball(.075,XC,Y1+.66,15.9,'steel',7);b.tube((XC-2.3,-17,zb),(XC-2.3,-17,zb+2.2),.02,'steel',5);b.tube((XC+5.6,-13,ZR),(XC+5.6,-13,ZR+2.2),.03,'steel',5)
        b.box(XC+5.36,XC+5.84,-13.03,-12.97,ZR+1.7,ZR+1.75,'steel','')
        for dx in(-.25,.25):b.box(XC+5.6+dx-.09,XC+5.6+dx+.09,-13.12,-12.96,ZR+1.5,ZR+2.1,'alu_white','')
    portico(s,b)
    if LV>0:cornerstone(b,XC-X3+.12,.42)
    rest(s,b,Z,ZR);shelter(b);barriers(b)
def KAI():
    import z_old as Z;return Z.KAI
ROM='/System/Library/Fonts/Supplemental/Arial.ttf'
PWH=steel(4,5,((1,3,0,2),),sill=False,curt=.1)
def panel(b,x0,x1,z0,z1,y):
    if LV<0:Q(b,x0,x1,z0,z1,y-.02,'jt_red2');return
    """red relief: raised rim, interlaced seal-like figures"""
    m='jt_red2';b.box(x0,x1,y-.02,y,z0,z1,m,'n')
    if LV<1:return
    w=.028
    for q in((x0,x1,z0,z0+w),(x0,x1,z1-w,z1),(x0,x0+w,z0+w,z1-w),(x1-w,x1,z0+w,z1-w)):b.box(q[0],q[1],y-.045,y-.02,q[2],q[3],m,'n')
    if LV<2:return
    r=random.Random(int((x1-x0)*977));n=max(1,round((x1-x0-.1)/.17));g=(x1-x0-.10)/n;h=z1-z0-.10
    for i in range(n):
        a=x0+.05+g*i;P=lambda u,v:(a+g*u,y-.036,z0+.05+h*v)
        L=[[(.15,.9),(.15,.5),(.5,.35),(.5,.0)],[(.85,.9),(.85,.5),(.5,.35)],[(.1,.1),(.3,.1),(.3,.3)],[(.9,.1),(.7,.1),(.7,.3)],[(.35,.95),(.5,.65),(.65,.95)]]
        for l in L[:3+r.randrange(3)]:
            for p,q in zip(l,l[1:]):b.tube(P(*p),P(*q),.011,m,4)
def lamp(b,x,z,y):
    """black lantern on a scrolled bracket"""
    m='zo_iron'
    if LV<1:b.box(x-.09,x+.09,y-.34,y-.12,z+.05,z+.42,m,'');return
    b.box(x-.04,x+.04,y-.03,y,z-.18,z+.10,m,'n');b.tube((x,y-.02,z-.12),(x,y-.22,z-.02),.018,m,5);b.lathe([(0,z-.05),(.03,z-.03),(.025,z+.04),(.075,z+.07),(.08,z+.09),(0,z+.09)],m,8,x,y-.22)
    b.lathe([(0,z+.399),(.135,z+.40),(.14,z+.415),(.05,z+.50),(.02,z+.53),(.02,z+.57),(0,z+.58)],m,6,x,y-.22,smooth=False)
    for i in range(6):
        a,c=math.pi*i/3,math.pi*(i+1)/3;P=lambda t,r,zz:(x+r*math.cos(t),y-.22+r*math.sin(t),zz);b.face([P(a,.076,z+.09),P(c,.076,z+.09),P(c,.125,z+.40),P(a,.125,z+.40)],'jt_lens2');b.tube(P(a,.078,z+.09),P(a,.128,z+.40),.008,m,4)
def plate(b,x0,x1,z0,z1,y,m,txt=(),lines=0):
    b.box(x0,x1,y-.03,y,z0,z1,m,'n')
    if LV<1:return
    for t,h,dz,f,tm in txt:text(b,t,(x0+x1)/2,y-.03,z0+dz,h,tm,f,.008,1.02)
    for i in range(lines):w=(x1-x0)*(.20,.36,.24)[i];xm=(x0+x1)/2;z=z1-(z1-z0)*(.30+.22*i);Q(b,xm-w,xm+w,z-.008,z+.008 if i else z+.016,y-.0335,'jt_au' if m!='jt_slate' else 'jt_postg')
def door(b,x0,x1,z0,z1):
    """steel-blue double door: each leaf one wide panel, two upright ones, one wide panel; long brass pulls; two lights with crossed bars above"""
    m='jt_doorb';d=.17;c=(x0+x1)/2
    for (p,q),(u,v) in zip([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],[(x1,z0),(x1,z1),(x0,z1),(x0,z0)]):b.face([(p,0,q),(u,0,v),(u,d,v),(p,d,q)],GN if q==v==z0 else M)
    if LV<0:Q(b,x0,x1,z0,z1,.05,m);return
    y=d-.04;zt=z1-.72;Q(b,x0,x1,z0,z1,y+.03,m);f=.07;bx=lambda a,e,g,h,o=.03:b.box(a,e,y-o,y+.03,g,h,m,'n')
    bx(x0,x0+f,z0,z1);bx(x1-f,x1,z0,z1);bx(x0+f,x1-f,z1-f,z1);bx(x0+f,x1-f,zt-.09,zt+.03,.045);bx(c-.045,c+.045,zt+.03,z1-f)
    for s in(-1,1):
        a,e=(x0+f,c-.045) if s<0 else (c+.045,x1-f);g,h=zt+.03,z1-f;Q(b,a,e,g,h,y+.02,'glass');cx,cz=(a+e)/2,(g+h)/2
        if LV>0:
            T=.016
            for p,q in(((a,g),(e,h)),((a,h),(e,g)),((a,cz),(e,cz)),((cx,g),(cx,h))):
                v=V((q[0]-p[0],q[1]-p[1])).normalized()*T;n=(-v.y,v.x);F=[(p[0]-n[0],p[1]-n[1]),(q[0]-n[0],q[1]-n[1]),(q[0]+n[0],q[1]+n[1]),(p[0]+n[0],p[1]+n[1])]
                if (F[1][0]-F[0][0])*(F[2][1]-F[0][1])-(F[1][1]-F[0][1])*(F[2][0]-F[0][0])<0:F=F[::-1]
                b.face([(u,y-.006,w) for u,w in F],m)
        a,e=(x0+f,c-.004) if s<0 else (c+.004,x1-f);g,h=z0+.01,zt-.09;b.box(a,e,y-.01,y+.03,g,h,m,'n')
        if LV>0:
            H=h-g;w=.10;pa=[(a+w,e-w,g+.17,g+H*.265),(a+w,e-w,g+H*.77,h-.10)];mid=(a+e)/2;pa+=[(a+w,mid-.055,g+H*.315,g+H*.72),(mid+.055,e-w,g+H*.315,g+H*.72)]
            for p,q,u,v in pa:
                t=.018
                for r in((p,p+t,u,v),(q-t,q,u,v),(p+t,q-t,u,u+t),(p+t,q-t,v-t,v)):b.box(r[0],r[1],y-.026,y-.01,r[2],r[3],m,'n')
                b.box(p+.045,q-.045,y-.018,y-.01,u+.045,v-.045,m,'n')
            hx=c+s*.055;b.tube((hx,y-.07,g+.98),(hx,y-.07,g+1.52),.014,'zo_iron',6)
            for zz in(1.02,1.48):b.tube((hx,y-.07,g+zz),(hx,y-.01,g+zz),.009,'zo_iron',5)
SEAL=dict(   # five characters in seal script, strokes in a 10 x 14 box, drawn from the photographs of the lintel
 館=[[(2.4,13.6),(.4,11.2)],[(2.4,13.6),(4.4,11.4)],[(1.2,10.6),(3.8,10.6),(3.8,7.),(1.2,7.),(1.2,10.6)],[(1.2,8.8),(3.8,8.8)],[(1.2,7.),(.8,1.)],[(3.8,7.),(2.4,4.4),(4.4,1.)],[(7.4,13.8),(7.4,12.4)],[(5.2,9.8),(5.2,12.),(9.6,12.),(9.6,9.8)],[(6.,1.),(6.,9.8),(8.8,9.8),(8.8,6.6),(6.,6.6)],[(6.,4.8),(9.,4.8),(9.,1.4),(6.,1.4)]],
 程=[[(3.6,13.4),(1.2,12.6)],[(2.4,13.),(2.4,.8)],[(.4,11.6),(1.,9.6),(2.4,8.8),(3.8,9.6),(4.4,11.6)],[(.4,4.),(1.,6.4),(2.4,7.4),(3.8,6.4),(4.4,4.)],[(5.8,13.),(9.2,13.),(9.2,9.4),(5.8,9.4),(5.8,13.)],[(5.4,7.4),(9.6,7.4)],[(7.5,7.4),(7.5,1.2)],[(5.8,4.4),(9.2,4.4)],[(5.2,1.2),(9.8,1.2)]],
 工=[[(1.6,12.6),(8.4,12.6)],[(5.,12.6),(5.,1.4)],[(1.2,1.4),(8.8,1.4)]],
 械=[[(2.2,13.4),(2.2,.8)],[(.2,11.6),(.8,9.6),(2.2,8.8),(3.6,9.6),(4.2,11.6)],[(.2,4.),(.8,6.4),(2.2,7.4),(3.6,6.4),(4.2,4.)],[(4.8,10.6),(9.8,10.6)],[(7.6,13.4),(8.,7.),(9.8,1.)],[(9.6,7.4),(6.4,1.4)],[(5.2,8.6),(5.2,4.)],[(6.6,8.6),(6.6,4.)],[(4.6,6.4),(7.2,6.4)],[(8.8,13.),(9.6,12.)]],
 機=[[(2.2,13.4),(2.2,.8)],[(.2,11.6),(.8,9.6),(2.2,8.8),(3.6,9.6),(4.2,11.6)],[(.2,4.),(.8,6.4),(2.2,7.4),(3.6,6.4),(4.2,4.)],[(5.6,13.4),(4.8,12.),(5.8,10.8),(4.8,9.4),(6.2,8.6)],[(8.8,13.4),(8.,12.),(9.,10.8),(8.,9.4),(9.6,8.6)],[(4.6,7.2),(9.9,7.2)],[(7.2,13.4),(7.6,6.),(9.8,1.)],[(9.2,5.6),(6.6,1.2)],[(5.6,7.2),(5.6,4.),(4.8,1.2)],[(5.6,4.),(6.6,3.)]])
def seal(b,ch,x,z,h,y,m,t=.0095):
    k=h/14;w=10*k
    for l in SEAL[ch]:
        for p,q in zip(l,l[1:]):
            P,q=V((x-w/2+p[0]*k,z+p[1]*k)),V((x-w/2+q[0]*k,z+q[1]*k));d=(q-P).normalized();n=V((-d.y,d.x))*t;P=P-d*t*.7;q=q+d*t*.7;F=[P-n,q-n,q+n,P+n]
            b.face([(v.x,y,v.y) for v in F],m)
def stones(b,x0,x1,y0,y1,z0,z1,r,cheeks=True):
    """one tread laid of long stones: each its own piece of the texture, dark open joints between them, worn front edges"""
    m='jt_stone'
    if LV<1:b.box(x0,x1,y0,y1,z0,z1,m,'nb');return
    n=max(1,round((x1-x0)/1.45));X=[x0]+[x0+(x1-x0)*(i+r.uniform(-.28,.28))/n for i in range(1,n)]+[x1];g=.005;k=SIZE[m]
    b.box(x0,x1,y0+.012,y1,z0,z1-.012,'jt_stj','nbwe')
    for i in range(n):
        a,c=X[i]+(g if i else 0),X[i+1]-(g if i<n-1 else 0);u,v=r.random(),r.random();e=.016 if LV>1 else 0
        b.face([(a,y0,z0),(c,y0,z0),(c,y0,z1-e),(a,y0,z1-e)],m,[(u+p/k,v+q/k) for p,q in((a,z0),(c,z0),(c,z1),(a,z1))])
        if e:b.face([(a,y0,z1-e),(c,y0,z1-e),(c,y0+e,z1),(a,y0+e,z1)],m)
        b.face([(a,y0+e,z1),(c,y0+e,z1),(c,y1,z1),(a,y1,z1)],m,[(u+p/k,v+.4+q/k) for p,q in((a,y0),(c,y0),(c,y1),(a,y1))])
    for x,d in((x0,-1),(x1,1)):
        f=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)];b.face(f if d>0 else f[::-1],m)
def portico(s,b):
    """two white columns on tall pedestals, entablature with the name panel, stepped blocking with the half disc; granite steps round three sides"""
    yw=Y1+.16;yc=yw-.48;w=WT
    for e in(-1,1):
        x=XC+e*1.24;b.box(x-.31,x+.31,yc-.31,yc+.31,.86,1.74 if LV>=0 else 1.81,w,'b')
        if LV>=0:b.box(x-.285,x+.285,yc-.285,yc+.285,1.74,1.81,w,'b')
        if LV<0:b.box(x-.21,x+.21,yc-.21,yc+.21,1.81,4.46,w,'bt');continue
        n=24 if LV>1 else 14 if LV>0 else 8
        b.lathe([(.285,1.81),(.30,1.85),(.29,1.91),(.25,1.93),(.235,1.98),(.232,2.6),(.222,3.25),(.195,4.13),(.215,4.14),(.215,4.18),(.197,4.19),(.197,4.25),(.255,4.32)],w,n,x,yc);b.box(x-.30,x+.30,yc-.30,yc+.30,4.32,4.46,w,'')
    a,c=XC-1.40,XC+1.40;yo=yc-.235;PT=[(a,yw),(a,yo),(c,yo),(c,yw)]
    b.box(a,c,yo,yw,4.46,5.12,w,'nt')
    if LV>=0:b.sweep(PT,[(0,4.52),(.045,4.52),(.045,4.58),(0,4.61)],w)
    b.sweep(PT,[(0,4.99),(.05,5.02),(.07,5.07),(.26,5.10),(.26,5.18),(.31,5.22),(.31,5.26),(-.1,5.28)],w)
    if LV>=0:
        Q(b,XC-.80,XC+.80,4.635,4.965,yo-.004,'jt_cream')
        if LV>0:
            for i,ch in enumerate('館程工械機'):seal(b,ch,XC-.41+.225*i,4.695,.205,yo-.0065,'jt_ink2')
            for i in range(5):Q(b,XC-.625,XC-.605,4.91-.036*i,4.933-.036*i,yo-.006,'jt_ink2')
            Q(b,XC-.70,XC-.655,4.70,4.80,yo-.006,'jt_incise')
    b.box(a+.05,c-.05,yo+.05,yw,5.24,5.43,w,'nb');b.box(a+.09,c-.09,yo+.08,yw,5.43,5.90,w,'nb')
    r=.31;b.xz([(XC-r,5.40),(XC+r,5.40)]+[(XC+r*math.cos(t*math.pi/14),5.84+r*math.sin(t*math.pi/14)) for t in range(15)],yo+.02,yw,w)
    if LV>0:b.tube((XC,yw-.30,4.46),(XC,yw-.30,4.40),.012,'zo_iron',5);b.lathe([(.045,4.35),(.05,4.41),(0,4.42)],'zo_iron',8,XC,yw-.30);b.ball(.115,XC,yw-.30,4.27,'jt_glb',12)
    n=6 if LV>=0 else 2;z=.86/n;yb=yc-.31-.12                                       # flight round three sides
    r=random.Random(1934)
    for i in range(n):g=.30*(n-1-i);h=.33*(n-1-i);stones(b,XC-1.72-h,XC+1.72+h,yb-g,Y1,z*i,z*(i+1),r)
    for i in range(3):stones(b,XC-.92,XC+.92,yw-.72+.26*i,yw+.17 if i==2 else yw,.86+.14*i,1.0+.14*i,r)
def cornerstone(b,x,z):
    """grey stone let into the west end of the plinth"""
    y=YF-.165;b.box(x,x+.88,y-.012,y+.05,z,z+.52,'jt_corner','n')
    if LV<2:
        for i in range(6):Q(b,x+.79-.125*i-.035,x+.79-.125*i+.035,z+.09,z+.43,y-.0135,'jt_incise') if 0 else None
        return
    for i,col in enumerate(('中華民國','二十三年','四月五日','國立清華','大學校長','梅貽琦立')):
        for j,ch in enumerate(col):text(b,ch,x+.76-.127*i,y-.012,z+.355-.088*j,.082,'jt_incise',KAI(),.003)
def rest(s,b,Z,ZR):
    """link and later east wing: seen only from above and as a sliver behind trees; plain"""
    A=W=Z.W((.5,),(.7,),'alu_grey',.18,'conc',.1,.05,.05,ac=.35)
    def plain(ns,st):
        def f(k,L):
            n=max(1,round(L/3.5));X=[L*(i+.5)/n for i in range(n)];run(s,L,[(0 if j==0 else .7+st*j,.7+st*(j+1),[(x,1.9,1.6+st*j,1.9,A) for x in X]) for j in range(ns)],M)
        return f
    for q,ns,st,rm in((R(10.3,22.4,-15.6,-3.4),2,3.7,'roof_rust'),(R(22.4,38.2,-10.8,-.4),3,3.75,'roof_pale'),(R(22.7,37.7,-.4,31.2),2,3.75,'roof_pale')):
        T=.7+ns*st;Z.walls(s,q,plain(ns,st));Z.plinth(b,q,.6,GN,.08);b.sweep(q,[(0,T),(0,T+.45),(.1,T+.5),(.1,T+.72),(-.28,T+.74),(-.28,T)],'conc',True);Z.flatroof(s,q,T+.05,rm);s.clutter(q,T+.05,8 if ns==2 and q[1][0]>30 else 3) if LV>=0 else None
    if LV<0:return
    s.ac(23.6,6,8.25,7,'y');s.ac(35.6,8,8.25,9,'y');s.ac(-41,-7,ZR,4,'x');s.ac(-41,-9,ZR,4,'x');s.clutter(R(-53,-32,-15,-5),ZR,5);s.clutter(R(-12,9,-15,-5),ZR,6)
def shelter(b):
    """bicycle shelter before the east wing: dark flat roof with a thin edge on two rows of posts [2018, 2025]"""
    if LV<0:return
    x0,x1,y0,y1=XC+X3+.7,8.6,WS-3.0,WS-.75;z=2.42;n=6;m='jt_canopy'
    b.box(x0,x1,y0-.35,y1+.3,z,z+.09,m,'')
    if LV>0:b.sweep(R(x0,x1,y0-.35,y1+.3),[(-.04,z-.05),(.04,z-.05),(.04,z+.12),(-.04,z+.12),(-.04,z-.05)],'jt_postg',True)
    for i in range(n):
        x=x0+.35+(x1-x0-.7)*i/(n-1)
        for y in(y0,y1):b.box(x-.05,x+.05,y-.05,y+.05,0,z,'jt_canopy','bt')
        if LV>0:b.box(x-.035,x+.035,y0+.05,y1-.05,z-.10,z,m,'tsn')
        if LV>0:
            for e in(-1,1):
                a,c=(x+e*.05,z-.42),(x+e*.62,z-.01);q=[(a[0],a[1]),(c[0],c[1]),(c[0]-e*.14,c[1]),(a[0],a[1]+.12)];b.xz(q if e>0 else q[::-1],y0-.03,y0+.03,m)
def barriers(b):
    """red and white folding barriers at the east end of the projecting middle: one folded, one across the way to the shelter [2025]"""
    if LV<1:return
    z0,z1=.18,1.02
    def fold(P,Q,n):
        D=V((Q[0]-P[0],Q[1]-P[1]));f=lambda t,z,o:(P[0]+D.x*t-o*D.y/D.length,P[1]+D.y*t+o*D.x/D.length,z)
        for p in(P,Q):b.box(p[0]-.03,p[0]+.03,p[1]-.03,p[1]+.03,0,1.16,'jt_yel','b')
        for i in range(n):
            for u,v,o in((z0,z1,.012),(z1,z0,-.012)):
                for j in range(4):b.tube(f((i+j/4)/n,u+(v-u)*j/4,o),f((i+j/4+.25)/n,u+(v-u)*(j+1)/4,o),.013,('jt_stpr','jt_stpw')[j%2],4)
    fold((XC+7.85,YF-.28),(XC+8.4,YF-.28),5);fold((XC+8.75,YF+.7),(XC+9.1,YF-1.3),5)
def _spec():return {83810378:jixie}
build=zone(_spec())
