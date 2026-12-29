"""第二教学楼 (L-shaped, 1930), 西阶梯教室 (gabled lecture hall) and 第一教学楼 (1950s), in world coordinates.
OSM outlines are roof outlines (checked on the satellite picture), so the walls stand one eaves' width inside them."""
import os
from kit import *
import science as sc
from science import rq,soldier,slope,tilelip,ridgeline,text,yzx,voussoirs,leaf,XK,KAI
PLACE=(0,0,0)
PLAIN.update(tb_white=((.74,.74,.72),.75,0),door_dark=((.030,.030,.034),.45,0),stone_step=((.40,.34,.26),.85,0),stone_brick=((.36,.215,.155),.85,0),perron=((.28,.265,.24),.85,0),tb_wall=((.50,.39,.265),.82,0),tb_band=((.45,.35,.24),.8,0),tb_soffit=((.045,.036,.030),.8,0),tb_fascia=((.075,.055,.045),.7,0),tb_glass=((.020,.045,.090),.06,0),stone_warm=((.46,.44,.385),.75,0),stone_dk=((.36,.34,.30),.8,0),
  door_red=((.055,.013,.010),.42,0),lat_pane=((.20,.26,.24),.3,0),goldplate=((.62,.36,.05),.35,.35),door_brown=((.050,.020,.013),.45,0),redbrown=((.10,.028,.018),.5,0))
LV=int(os.environ.get('LV',2))
def thin(b):
    """middle and far versions: faces too small to be seen from there are dropped"""
    if LV>0:return
    lim=.004 if LV==0 else .05;K=[]
    for i,f in enumerate(b.f):
        P=[b.v[j] for j in f];n=V((0,0,0))
        for p,q in zip(P,P[1:]+P[:1]):n+=V(p).cross(V(q))
        if n.length/2>=lim:K.append(i)
    for k in('f','m','uv','sm'):setattr(b,k,[getattr(b,k)[i] for i in K])
def sides(x0,x1,y0,y1):
    """frames of the four walls of a block: name -> (at-args, x range)"""
    return dict(f=((0,y0,0,0),x0,x1),r=((x1,0,0,90),y0,y1),k=((0,y1,0,180),-x1,-x0),l=((x0,0,0,-90),-y1,-y0))
def pane(b,o,y,m,cols,rows,rev,arched=False,rail=None,glass='glass',fw=.06,bar=.03): window(b,o,y+rev-.07,m,cols,rows,fw,bar,.07,glass,rail)
def lvl(b,x0,x1,z0,z1,m,ops,rev=.26,sash='frame_dark',cols=4,rows=4,rail=None,glass='glass',sill=None,lintel=None,rm=None):
    """one storey strip of wall; ops: (xc,w,z0,z1) or (xc,w,z0,spring,'a')"""
    outs=[];cut=[]
    for o in ops:
        x,w=o[:2];a,c=x-w/2,x+w/2;q=arch(a,c,o[2],o[3],16) if len(o)>4 else rect(a,c,o[2],o[3]);outs.append(q)
        if len(o)>4:
            r=w/2+.24;n=26;cut.append([(a,o[2]),(c,o[2]),(c,o[3]),(x+r,o[3])]+[(x+r*math.cos(math.pi*i/n),o[3]+r*math.sin(math.pi*i/n)) for i in range(1,n)]+[(x-r,o[3]),(a,o[3])]);voussoirs(b,x,o[3],w/2,r,0,n)
        elif lintel:cut.append([(a,o[2]),(c,o[2]),(c,o[3]),(c+.12,o[3]),(c+.12,o[3]+.26),(a-.12,o[3]+.26),(a-.12,o[3]),(a,o[3])]);soldier(b,a-.12,c+.12,o[3],o[3]+.26,0,.07,False,m)
        else:cut.append(q)
    b.fill([(x,0,z) for x,z in rect(x0,x1,z0,z1)],m,[[(x,0,z) for x,z in q] for q in cut])
    for q,o in zip(outs,ops):
        for i in range(len(q)):p,s=q[i],q[(i+1)%len(q)];b.face([(p[0],0,p[1]),(s[0],0,s[1]),(s[0],rev,s[1]),(p[0],rev,p[1])],rm or m)
        c=o[5] if len(o)>5 else (cols,rows);pane(b,q,0,sash,*c,rev,rail=rail,glass=glass)
        if sill:b.box(q[0][0]-.08,q[1][0]+.08,-.07,.05,o[2]-.12,o[2],sill,'n')
def plinth(b,x0,x1,y0,y1,h,m='granite',o=.10,cap=.14):
    b.sweep([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(o,0),(o,h-cap-.03),(o-.03,h-cap),(o+.05,h-cap+.02),(o+.05,h-.04),(0,h)],m,True)
def band(b,x0,x1,z,h,o,m,ends=1): b.box(x0-o*ends,x1+o*ends,-o,0,z,z+h,m,'n')
def eave(b,x0,x1,y0,y1,ov,zs,zt,fas='tb_fascia',sof='tb_soffit',step=.75,rafters=True,gut=True):
    """flat boarded soffit, rafter tails, moulded fascia"""
    X0,X1,Y0,Y1=x0-ov,x1+ov,y0-ov,y1+ov
    for a,c,d,e in((X0,X1,Y0,y0),(X0,X1,y1,Y1),(X0,x0,y0,y1),(x1,X1,y0,y1)):b.face([(a,e,zs),(c,e,zs),(c,d,zs),(a,d,zs)],sof)
    b.sweep([(X0+.05,Y0+.05),(X1-.05,Y0+.05),(X1-.05,Y1-.05),(X0+.05,Y1-.05)],[(-.05,zs+.01),(0,zs-.05),(.02,zs-.05),(.02,zs+.07),(.035,zs+.09),(.05,zt-.03),(-.05,zt-.03)],fas,True)
    if rafters:
        for k,(at,a,c) in sides(x0,x1,y0,y1).items():
            with b.at(*at):
                n=round((c-a)/step)
                for i in range(n+1):
                    x=a+(c-a)*i/n;pr=[(0,-.24),(-.25,-.23),(-.55*ov,-.17),(-ov+.12,-.09),(-ov+.12,0),(0,0)]
                    for s in(-1,1):q=[(x+s*.055,y,zs+z) for y,z in pr];b.fill(q[::-1] if s>0 else q,sof)
                    for p,q in zip(pr[:3],pr[1:4]):b.face([(x-.055,p[0],zs+p[1]),(x-.055,q[0],zs+q[1]),(x+.055,q[0],zs+q[1]),(x+.055,p[0],zs+p[1])][::-1],sof)
                    b.face([(x-.055,pr[3][0],zs-.09),(x+.055,pr[3][0],zs-.09),(x+.055,pr[3][0],zs),(x-.055,pr[3][0],zs)],sof)
def hiproof(b,x0,x1,y0,y1,z,tan,skip='',ends='hh',m='tile_brown'):
    """x0.. eave outline; long side along x or y; real tile courses, hip and ridge tiles"""
    L=x1-x0>=y1-y0;run=(y1-y0 if L else x1-x0)/2;H=z+run*tan;S_=sides(x0,x1,y0,y1);long_='fk' if L else 'rl'
    e0,e1=ends # low / high end of the long axis: h hip, o open (runs into another roof)
    for k,(at,a,c) in S_.items():
        if k in skip:continue
        with b.at(*at):
            if k in long_:
                # local x grows along +x for f, -x for k, +y for r, -y for l
                lo,hi=(e0,e1) if k in 'fr' else (e1,e0);slope(b,a,c,run,z,tan,lo=='h',hi=='h',0,m)
            else:slope(b,a,c,run,z,tan,1,1,0,m)
            tilelip(b,a,c,0,z,m,tan=tan)
    if L:p,q=(x0+(run if e0=='h' else 0),(y0+y1)/2,H),(x1-(run if e1=='h' else 0),(y0+y1)/2,H)
    else:p,q=((x0+x1)/2,y0+(run if e0=='h' else 0),H),((x0+x1)/2,y1-(run if e1=='h' else 0),H)
    up=lambda v,h:(v[0],v[1],v[2]+h);ridgeline(b,up(p,.03),up(q,.03),.14,m=m,posts=False)
    C=[((x0,y0,z),p,e0),((x0,y1,z),p,e0),((x1,y0,z),q,e1),((x1,y1,z),q,e1)] if L else [((x0,y0,z),p,e0),((x1,y0,z),p,e0),((x0,y1,z),q,e1),((x1,y1,z),q,e1)]
    for c,t,e in C:
        if e=='h':ridgeline(b,up(c,.05),up(t,.05),.12,m=m,posts=False);b.ball(.14,c[0],c[1],z+.10,m,10);b.lathe([(0,z-.075),(.18,z-.07),(.19,z),(.13,z+.05),(0,z+.05)],m,12,c[0]+(.05 if c[0]<t[0] else -.05),c[1]+(.05 if c[1]<t[1] else -.05))
    return H
def stairs(b,x0,x1,y,n,h,t,m='granite',land=0):
    """n risers descending towards -y from height h; the landing is 'land' deep in front of plane y"""
    r=h/n
    for i in range(n):
        z=h-r*i;a=y-land-t*(i if land else i+1);b.box(x0,x1,a,y if i==0 else a+t,0,z,m,'nb')
def balustrade(b,p,q,h=.95,n=None,m='stone_warm',post=.2,panel=True):
    """stone posts with rounded heads, coping and pierced panels between two points (may slope)"""
    p,q=V(p),V(q);d=q-p;l=math.hypot(d.x,d.y);n=n or max(1,round(l/1.45));u=V((d.x,d.y,0)).normalized();s=V((u.y,-u.x,0));g=d.z/l
    def bar(a,c,z0,z1,w):
        A=p+u*a+V((0,0,g*a));C=p+u*c+V((0,0,g*c));P=[A-s*w,A+s*w,C+s*w,C-s*w]
        f=[(P[i].x,P[i].y,P[i].z+k) for k in(z0,z1) for i in range(4)];s2=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        for k in s2:b.face([f[i] for i in k],m)
    for i in range(n+1):
        a=l*i/n;c=p+u*a;z=c.z+g*a;b.box(c.x-post/2,c.x+post/2,c.y-post/2,c.y+post/2,z,z+h+.12,m);b.lathe([(post*.62,z+h+.12),(post*.62,z+h+.16),(post*.45,z+h+.2),(post*.5,z+h+.28),(post*.4,z+h+.36),(0,z+h+.40)],m,12,c.x,c.y)
        if i<n:
            a0,a1=a+post/2,l*(i+1)/n-post/2;bar(a0,a1,h-.12,h,.075);bar(a0,a1,.0,.14,.07);bar(a0,a1,.46,.54,.05);k=max(2,round((a1-a0)/.24))
            for j in range(1,k):x=a0+(a1-a0)*j/k;bar(x-.03,x+.03,.14,h-.12,.04)
def slabrail(b,p,q,h=.92,m='perron',post=.24,n=1):
    """parapet of the 一教 perron: square posts with stepped heads, slabs with one long opening (yijiao_step, yijiao_det)"""
    p,q=V(p),V(q);d=q-p;l=math.hypot(d.x,d.y);u=V((d.x,d.y,0))/l;s=V((u.y,-u.x,0));g=d.z/l
    def bar(a,c,z0,z1,w,g0=None):
        A=p+u*a+V((0,0,g*a));C=p+u*c+V((0,0,g*c));P=[A-s*w,A+s*w,C+s*w,C-s*w];f=[(P[i].x,P[i].y,P[i].z+k) for k in(z0,z1) for i in range(4)]
        for k in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):b.face([f[i] for i in k],m)
    for i in range(n+1):
        a=l*i/n;c=p+u*a;z=c.z+g*a;k=post/2;b.box(c.x-k,c.x+k,c.y-k,c.y+k,z-.25,z+h+.14,m,'b');b.box(c.x-k-.02,c.x+k+.02,c.y-k-.02,c.y+k+.02,z+h+.14,z+h+.27,m,'');b.box(c.x-k+.03,c.x+k-.03,c.y-k+.03,c.y+k-.03,z+h+.27,z+h+.33,m,'b')
        if i<n:
            a0,a1=a+k,l*(i+1)/n-k;w=a1-a0;bar(a0,a1,-.12,.20,.085);bar(a0,a1,.20,.30,.07);bar(a0,a0+w*.16,.30,h-.26,.07);bar(a1-w*.16,a1,.30,h-.26,.07);bar(a0,a1,h-.26,h,.085)
def lattice_door(b,x0,x1,z0,z1,y,m='door_red',leaves=2,cols=3,rows=8):
    """panelled lattice doors: thick stiles, small panes with rounded-off square frames"""
    x0+=.008;x1-=.008;b.box(x0,x0+.09,y-.06,y+.05,z0,z1,m,'nb');b.box(x1-.09,x1,y-.06,y+.05,z0,z1,m,'nb');b.box(x0+.09,x1-.09,y-.06,y+.05,z1-.1,z1,m);w=(x1-x0-.18)/leaves
    for i in range(leaves):
        a=x0+.09+w*i;rq(b,a,a+w,z0,z1-.1,y+.03,m);c=(w-.1)/cols;h=(z1-.1-z0-.12)/rows;b.box(a,a+.05,y-.02,y+.03,z0,z1-.1,m,'nb');b.box(a+w-.05,a+w,y-.02,y+.03,z0,z1-.1,m,'nb')
        for q in range(cols):
            for r in range(rows):
                X,Z=a+.05+c*q+.035,z0+.06+h*r+.04;W,H=c-.07,h-.08;solid=r<2
                b.box(X,X+W,y-.005,y+.03,Z,Z+H,m,'n')
                if not solid:b.box(X+.035,X+W-.035,y-.012,y-.005,Z+.035,Z+H-.035,'lat_pane','n')
                else:b.box(X+.04,X+W-.04,y-.02,y-.005,Z+.04,Z+H-.04,m,'n')
    b.tube((x0+(x1-x0)/2-.09,y-.06,z0+.95),(x0+(x1-x0)/2-.09,y-.06,z0+1.3),.016,'brass',6);b.tube((x0+(x1-x0)/2+.09,y-.06,z0+.95),(x0+(x1-x0)/2+.09,y-.06,z0+1.3),.016,'brass',6)
def pierced(b,x0,x1,z0,z1,y,m='stone_warm',d=.08):
    """stone grille of overlapping circles and crosses in a frame"""
    f=.09;b.box(x0,x1,y,y+d,z0,z0+f,m);b.box(x0,x1,y,y+d,z1-f,z1,m);b.box(x0,x0+f,y,y+d,z0+f,z1-f,m,'tb');b.box(x1-f,x1,y,y+d,z0+f,z1-f,m,'tb')
    h=z1-z0-2*f;n=max(1,round((x1-x0-2*f)/h));w=(x1-x0-2*f)/n
    for i in range(n):
        cx=x0+f+w*(i+.5);cz=(z0+z1)/2;b.box(x0+f+w*i-.03,x0+f+w*i+.03,y+.01,y+d-.01,z0+f,z1-f,m,'tb') if i else None
        for k in range(12):
            a,c=2*math.pi*k/12,2*math.pi*(k+1)/12;b.tube((cx+w*.36*math.cos(a),y+d/2,cz+h*.36*math.sin(a)),(cx+w*.36*math.cos(c),y+d/2,cz+h*.36*math.sin(c)),.028,m,5)
        for sx in(-1,1):
            for sz in(-1,1):b.tube((cx+sx*w*.12,y+d/2,cz+sz*h*.12),(cx+sx*w*.5,y+d/2,cz+sz*h*.5),.026,m,5)
        b.box(cx-w*.13,cx+w*.13,y+.015,y+d-.015,cz-h*.13,cz+h*.13,m)
def wall_lamp(b,x,z,y=0):
    b.box(x-.05,x+.05,y-.04,y,z-.18,z+.12,'iron','n');b.tube((x,y-.03,z),(x,y-.22,z+.04),.014,'iron',6);b.lathe([(0,z+.02),(.05,z+.02),(.07,z+.05),(.10,z+.3),(.12,z+.31),(.05,z+.40),(.015,z+.45),(0,z+.5)],'iron',6,x,y-.24);b.lathe([(.075,z+.06),(.103,z+.29)],'lamp_glass',6,x,y-.243)
BRK='orangebrick'
# ---------------------------------------------------------------- 第二教学楼
def archivolt(b,x,zs,r0,r1,m='stone_warm',y=0,n=22,steps=((0,.05),(.42,.10),(.78,.15)),a0=0,a1=180,rev=0):
    """moulded round arch lying on the wall plane y: steps (fraction of the width, projection); rev: depth of the inner face behind y"""
    A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)];C=lambda r,a,o:(x+r*math.cos(a),y-o,zs+r*math.sin(a));L=[]
    for k,(f,o) in enumerate(steps):
        ra=r0+(r1-r0)*f;rb=r0+(r1-r0)*(steps[k+1][0] if k+1<len(steps) else 1);L+=[(ra,o),(rb,o)]
    P=[(r0,-rev)]+L+[(r1,0)]
    for (ra,oa),(rb,ob) in zip(P,P[1:]):
        if abs(ra-rb)+abs(oa-ob)<1e-6:continue
        for p,q in zip(A,A[1:]):b.face([C(ra,q,oa),C(ra,p,oa),C(rb,p,ob),C(rb,q,ob)],m)
def scrollrail(b,x0,x1,z0,z1,y,m='stone_warm',d=.10):
    """parapet of paired C-scrolls between two rails (erjiao_e)"""
    b.box(x0,x1,y-.03,y+d+.03,z1-.11,z1,m);b.box(x0,x1,y,y+d,z0,z0+.08,m);a,c=z0+.08,z1-.11;h=c-a;n=max(2,round((x1-x0)/.30));w=(x1-x0)/n;r=min(w*.25,h*.17);yc=y+d/2
    def tube(P,k=.021):
        for p,q in zip(P,P[1:]):b.tube((p[0],yc,p[1]),(q[0],yc,q[1]),k,m,5)
    for i in range(n):
        cx=x0+w*(i+.5)
        for sx in(-1,1):
            for sz in(-1,1):                               # a scroll curling in from the middle axis, joined to its neighbour at mid height
                ox,oz=cx+sx*w*.25,(a+c)/2+sz*(h/2-r-.02);P=[]
                for j in range(13):t=math.radians(-90+sz*0+j*31);rr=r*(1-.055*j);P.append((ox-sx*rr*math.sin(t+math.pi/2)*1.0,oz+sz*rr*math.cos(t+math.pi/2)))
                tube(P);tube([(P[0][0],P[0][1]),(cx+sx*w*.44,(a+c)/2+sz*r*.55),(cx+sx*w*.5,(a+c)/2)])
def loggia(b,xc,F,K0,top):
    """二教 east front, metres above the ground: four pale stone columns through two storeys carry three round arches; white back walls, dark lattice doors, scroll balustrade (ref/z_old/erjiao_e.jpeg)"""
    M='stone_warm';X=[xc+d for d in(-3.375,-1.125,1.125,3.375)];w=.24;ZI=F+6.54;ZS=F+6.80;r=.885;R1=r+.46;D0=.38;D=1.75;W_='tb_white'
    # brick around the opening: jambs up to the impost, then the joined outer arcs
    x0,x1=X[0]-w,X[3]+w;C=[(X[i]+X[i+1])/2 for i in range(3)]
    def outer(rr):
        P=[];n=26
        for i,c in enumerate(C):
            t0=0. if i==2 else math.acos(1.125/rr);t1=math.pi if i==0 else math.pi-math.acos(1.125/rr)
            P.insert(0,[(c+rr*math.cos(t0+(t1-t0)*k/n),ZS+rr*math.sin(t0+(t1-t0)*k/n)) for k in range(n+1)])
        return [p for q in P for p in q]                    # from the right end to the left
    O=outer(R1);hole=[(x0,F),(x1,F),(x1,ZI)]+[(x1,ZS)]*0+O+[(x0,ZI)]
    # stone face of the three arches, .06 proud, with a raised outer and a small inner ring; intrados .5 deep
    n=24;I=[]
    for c in C:I+=[(c-r,ZI)]+[(c-r*math.cos(math.pi*k/n),ZS+r*math.sin(math.pi*k/n)) for k in range(n+1)]+[(c+r,ZI)]
    face=[(x0,ZI)]+I+[(x1,ZI)]+O;yf=-.06;b.fill([(x,yf,z) for x,z in face],M)
    for p,q in zip([(x1,ZI)]+O,O+[(x0,ZI)]):b.face([(p[0],0,p[1]),(p[0],yf,p[1]),(q[0],yf,q[1]),(q[0],0,q[1])][::-1],M)
    for i,c in enumerate(C):
        J=[(c-r,ZI)]+[(c-r*math.cos(math.pi*k/n),ZS+r*math.sin(math.pi*k/n)) for k in range(n+1)]+[(c+r,ZI)]
        for p,q in zip(J,J[1:]):b.face([(p[0],yf,p[1]),(q[0],yf,q[1]),(q[0],D0,q[1]),(p[0],D0,p[1])][::-1],M)
        t=math.degrees(math.acos(1.125/R1));archivolt(b,c,ZS,R1-.17,R1,M,yf,26,((0,.02),(.35,.05),(.7,.09)),0 if i==2 else t,180 if i==0 else 180-t);archivolt(b,c,ZS,r,r+.10,M,yf,24,((0,.03),))
    for x in X:                                             # columns: square shafts with base, astragal and carved capital
        e=lambda k:[(x-w-k,-.10-k),(x+w+k,-.10-k),(x+w+k,D0+k),(x-w-k,D0+k)]
        b.box(x-w,x+w,-.10,D0,F,F+6.0,M,'tb');b.sweep(e(0),[(.07,F),(.07,F+.16),(.05,F+.20),(.05,F+.27),(.015,F+.33),(0,F+.36)],M,True)
        zc=F+5.98;b.sweep(e(0),[(0,zc),(.03,zc+.02),(.03,zc+.06),(0,zc+.08),(.0,zc+.12),(.03,zc+.24),(.085,zc+.40),(.085,zc+.42),(.11,zc+.44),(.11,ZI),(-.2,ZI)],M,True)
        for a_,(px,py,l) in((0,(x,-.10,2*w)),(90,(x+w,(D0-.10)/2,D0+.10)),(-90,(x-w,(D0-.10)/2,D0+.10))):
            with b.at(px,py,0,a_):
                for j in range(4):                          # upright leaves curling out under the abacus
                    q=-l/2+l*(j+.5)/4;b.box(q-.045,q+.045,-.05,0,zc+.11,zc+.27,M,'nb');b.box(q-.035,q+.035,-.105,-.02,zc+.27,zc+.37,M,'n')
                for e_ in(-1,1):b.push(Matrix.Translation((e_*(l/2-.03),-.075,zc+.36))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.062,-.03),(.062,.03),(0,.04)],M,10);b.pop()
    # recess: floors, white walls, ceilings, balcony slab
    zg,zf=F+3.36,F+3.92;Y=D0+D
    for z0,z1 in((F,zg),(zf,F+8.3)):
        b.face([(x0+.1,Y,z0),(x1-.1,Y,z0),(x1-.1,Y,z1),(x0+.1,Y,z1)],W_);b.face([(x0+.1,0,z0),(x0+.1,Y,z0),(x0+.1,Y,z1),(x0+.1,0,z1)][::1],W_);b.face([(x1-.1,Y,z0),(x1-.1,0,z0),(x1-.1,0,z1),(x1-.1,Y,z1)],W_)
        b.face([(x0,0,z1),(x0,Y,z1),(x1,Y,z1),(x1,0,z1)],W_);b.face([(x0,-.12,z0+.004),(x1,-.12,z0+.004),(x1,Y,z0+.004),(x0,Y,z0+.004)],'granite')
    for i in range(3):
        l,q=X[i]+w,X[i+1]-w;b.box(l,q,.02,D0-.04,zg,zf,M,'n');b.box(l,q,-.03,.02,zg+.05,zg+.17,M,'n');b.box(l,q,-.06,.02,zf-.12,zf,M,'n');scrollrail(b,l,q,zf,F+4.79,.07)
        for sgn,e in((1,l),(-1,q)):                         # stepped corbels in the upper corners of the openings
            for k,(dx,dz) in enumerate(((.22,.09),(.13,.18),(.06,.27))):u=sorted((e,e+sgn*dx));b.box(u[0],u[1],.04,D0-.06,zg-dz,zg-(0 if k==0 else dz-.09),M,'nt')
        cx=xc+(i-1)*2.0;hw=(.60,.86,.60)[i]
        lattice_door(b,cx-hw,cx+hw,F+.02,F+3.22,Y-.05,'door_dark',2 if i==1 else 1,1,5);lattice_door(b,cx-hw,cx+hw,zf+.02,F+7.08,Y-.05,'door_dark',2 if i==1 else 1,1,5)
    for e in(-1,1):
        wall_lamp(b,xc+e*3.0,F+1.85,Y-.0);wall_lamp(b,xc+e*3.0,F+5.65,Y);b.box(xc+e*3.0-.2,xc+e*3.0+.2,Y-.03,Y,F+2.15,F+2.45,'goldplate','n')
    return hole
def steps_e(b,xc,F):
    """broad flight between two capped blocks"""
    G='granite';b.box(xc-4.7,xc+4.7,-.95,-.02,0,F,'stone_step','nbew');stairs(b,xc-4.7,xc+4.7,-.95,8,F-F/9,.34,'stone_step')
    for e in(-1,1):
        x0,x1=sorted((xc+e*4.7,xc+e*6.15));q=[(x0,-2.3),(x1,-2.3),(x1,-.02),(x0,-.02)];b.sweep(q,[(.05,0),(.05,.30),(.02,.34),(0,.36),(0,F-.10),(.03,F-.04),(.10,F+.02),(.10,F+.20),(.06,F+.24),(0,F+.30),(-.3,F+.33)],G,True);b.box(x0+.25,x1-.25,-2.05,-.2,F+.3,F+.331,G,'bnsew')
def teach2():
    K=.925                                                  # erjiao_e.jpeg: brick field .57 of the 13.8 m width, soffit 8.6 m above the portico floor: 7.5 % lower than first assumed
    b=B('teach2');b.at(-27.09,-176.06,0,92.61);b.push(Matrix.Scale(K,4,V((0,0,1))));zs,zt=10.95,11.30;P=1.6;OV=1.1
    A=(1.1,14.9,1.1,22.7);W=(14.9,40.4,2.0,13.1)
    # ---- south block
    S_=sides(*A);plinth(b,*A,P)
    def top(b,x0,x1):
        band(b,x0,x1,5.28,.10,.05,BRK);band(b,x0,x1,5.55,.16,.07,BRK);band(b,x0,x1,10.35,.10,.05,BRK)
    at,a,c=S_['l'];xc=-11.9 # south front (tb02 left): steps, french windows under a balcony
    with b.at(*at):
        ax=[xc-7.7,xc-2.85,xc+2.85,xc+7.7]
        lvl(b,a,c,P,5.28,BRK,[(x,1.9,1.66,4.62) for x in ax]+[(xc,1.62,P+.001,4.70,'',(2,5))][:0],.3,'redbrown',4,4,{3},'glass',None,True)
        # french door reaches down to the top step: stone surround laid over the wall
        for x in(xc-1.13,xc+1.13,xc-1.62,xc+1.62):b.box(x-.12,x+.12,-.10,0,.95 if abs(x-xc)<1.3 else P,4.95,'stone_warm','nb')
        for x in(xc-4.08,xc+4.08):b.box(x-.12,x+.12,-.10,0,P,4.95,'stone_warm','nb')
        b.box(xc-4.2,xc+4.2,-.12,0,4.74,4.95,'stone_warm','n');b.box(xc-1.01,xc+1.01,-.115,-.10,.95,4.74,'door_red','n');lattice_door(b,xc-1.0,xc+1.0,.95,4.72,-.14,cols=2,rows=9)
        # balcony
        b.box(xc-4.99,xc+4.99,-1.44,0,5.0,5.22,'stone_warm','n');b.sweep([(xc-5.0,0),(xc-5.0,-1.45),(xc+5.0,-1.45),(xc+5.0,0)],[(0,5.0),(.0,5.12),(.05,5.16),(.05,5.24),(.10,5.28),(.10,5.36),(0,5.38)],'stone_warm');b.box(xc-5,xc+5,-1.45,0,5.2,5.38,'stone_warm','bn')
        for i in range(5):x=xc-4.9+9.8*i/4;b.box(x-.14,x+.14,-1.47,-1.19,5.38,6.42,'stone_warm','b')
        for i in range(4):x=xc-4.9+9.8*i/4;pierced(b,x+.14,x+2.45-.14,5.42,6.3,-1.38)
        b.box(xc-5.05,xc+5.05,-1.52,-1.16,6.3,6.42,'stone_warm')
        for s in(-1,1):
            with b.at(xc+s*4.9,0,0,90*s):l,r=(-1.2,0) if s>0 else (0,1.2);pierced(b,l,r,5.42,6.3,-.07);b.box(l,r,-.1,.12,6.3,6.42,'stone_warm')
        lvl(b,a,c,5.28,zs,BRK,[(x,1.9,6.3 if abs(x-xc)>4 else 5.45,9.45) for x in ax[:2]+[xc]+ax[2:]],.3,'redbrown',4,6,{4},'glass',None,True);top(b,a,c)
        for x in(ax[0],ax[3]):b.box(x-1.05,x+1.05,-.09,.03,6.18,6.3,'stone_warm','n')
        # five broad steps between scroll cheeks
        y0=-.1;stairs(b,xc-3.6,xc+3.6,y0,5,.95,.36,'stone_warm',1.1)
        for x0,x1 in((xc-4.35,xc-3.6),(xc+3.6,xc+4.35)):
            pr=[(y0-3.3,0),(y0,0),(y0,P-.05),(y0-1.0,P-.05),(y0-1.2,P-.10)]+[(y0-1.2-1.2*q,.62+(P-.72)*(1-q)**1.8) for q in(.15,.3,.45,.6,.8,1)]+[(y0-3.2,.62),(y0-3.3,.55)];yzx(b,pr,x0,x1,'granite')
            b.push(Matrix.Translation((x0-.02,y0-3.05,.62))@Matrix.Rotation(math.pi/2,4,'Y'));b.lathe([(0,0),(.17,0),(.17,.79),(0,.79)],'granite',16);b.pop()
    at,a,c=S_['f'];xc=8.02 # east front (erjiao_e.jpeg), in real metres
    with b.at(*at):
        b.push(Matrix.Scale(1/K,4,V((0,0,1))));F=P*K;top_=zs*K;hole=loggia(b,xc,F,K,top_)
        op=[(2.80,.76,F+4.80,F+6.47,'a',(1,4)),(13.24,.76,F+4.80,F+6.47,'a',(1,4)),(2.80,.76,F+1.37,F+2.14),(13.24,.76,F+1.37,F+2.14)];outs=[]
        for o in op:
            x,w=o[:2];u,v=x-w/2,x+w/2;arc=len(o)>4;q=arch(u,v,o[2],o[3],16) if arc else rect(u,v,o[2],o[3]);outs.append(q)
            for k in range(len(q)):p,t=q[k],q[(k+1)%len(q)];b.face([(p[0],0,p[1]),(t[0],0,t[1]),(t[0],.22,t[1]),(p[0],.22,p[1])],BRK)
            pane(b,q,0,'frame_dark',2 if arc else 1,4 if arc else 1,.22);b.box(u-.10 if arc else u,v+.10 if arc else v,-.07,.05,o[2]-.08,o[2],BRK if arc else 'frame_dark','n')
        b.fill([(a,0,F),(c,0,F),(c,0,top_),(a,0,top_)],BRK,[[(x,0,z) for x,z in q] for q in outs+[hole]])
        for l,r in((a,xc-3.62),(xc+3.62,c)):
            n=round((r-l)/.075);b.box(l,r,-.035,0,F+3.57,F+3.60,BRK,'n');soldier(b,l,r,F+3.60,F+3.80,-.03,.075,False,BRK);b.box(l,r,-.0295,0,F+3.60,F+3.80,BRK,'sn');b.box(l,r,-.05,0,F+3.80,F+3.86,BRK,'n');b.box(l,r,-.03,0,F+3.36,F+3.42,BRK,'n')
        b.box(a-.06,c+.06,-.07,0,F+8.20,top_,'stone_dk','n');b.box(a-.10,c+.10,-.11,0,F+8.14,F+8.22,'stone_dk','n')
        b.box(3.42,3.98,-.05,0,F+1.56,F+2.10,'goldplate','n');text(b,'第二教学楼',XK,.10,3.70,F+1.90,-.05,'redbrown',.008,width=.46,res=1);text(b,'清华大学',KAI,.05,3.70,F+1.70,-.05,'redbrown',.006,width=.30,res=1)
        steps_e(b,xc,F);b.pop()
    for k in'rk':
        at,a,c=S_[k];n=5 if k=='k' else 3
        with b.at(*at):
            ax=[a+(c-a)*(i+.5)/n for i in range(n)];
            if k=='r':ax=[x for x in ax if x>13.6] # the wing joins here
            lvl(b,a,c,P,5.28,BRK,[(x,1.6,1.9,4.4) for x in ax],.26,'redbrown',4,4,{3},'glass','stone_warm',True);lvl(b,a,c,5.28,zs,BRK,[(x,1.6,6.3,9.2) for x in ax],.26,'redbrown',4,5,{4},'glass','stone_warm',True);top(b,a,c)
    eave(b,*A,OV,zs,zt,'eave_paint','eave_dark');TAN=.53;hiproof(b,A[0]-OV,A[1]+OV,A[2]-OV,A[3]+OV,zt,TAN)
    # ---- north wing
    S_=sides(*W);plinth(b,*W,P+.1)
    at,a,c=S_['f']
    with b.at(*at): # east side of the wing (erjiao_e.jpeg): five big arches over tall windows in framed panels, a narrow arch and a small square window at either end
        b.push(Matrix.Scale(1/K,4,V((0,0,1))));F=(P+.1)*K;zt_=zs*K;ax=[21.4+3.03*i for i in range(5)];nx=(17.5,37.6)
        lvl(b,a,c,F,F+3.35,BRK,[(x,2.0,F+.20,F+3.02,'',(3,4))[:4]+() for x in ax]+[(x,.78,F+1.40,F+2.12) for x in nx],.24,'frame_dark',3,4,{3},'glass',None)
        for x in ax:
            for e in(-1,1):b.box(x+e*1.26-.10,x+e*1.26+.10,-.06,0,F,F+3.35,BRK,'nb')
        for l,r in((ax[0]-1.55,ax[4]+1.55),):b.box(l,r,-.06,0,F+3.10,F+3.35,BRK,'n')
        for x in nx:                                        # small windows in shallow panels
            for u,v,p,q in((x-.72,x-.62,F+1.05,F+2.45),(x+.62,x+.72,F+1.05,F+2.45),(x-.72,x+.72,F+2.45,F+2.55),(x-.72,x+.72,F+.95,F+1.05)):b.box(u,v,-.05,0,p,q,BRK,'n')
        lvl(b,a,c,F+3.35,zt_,BRK,[(x,1.86,F+4.80,F+6.90,'a',(4,6)) for x in ax]+[(x,.78,F+4.95,F+6.62,'a',(1,4)) for x in nx],.28,'frame_dark')
        for x in ax:
            archivolt(b,x,F+6.90,.93,1.37,'stone_brick',0,24,((0,.05),(.5,.09),(.8,.14)))
            for e in(-1,1):b.box(x+e*1.15-.23,x+e*1.15+.23,-.10,0,F+6.74,F+6.90,'stone_brick','n')
            b.box(x-1.05,x+1.05,-.10,.05,F+4.68,F+4.80,'stone_brick','n')
        for x in nx:b.box(x-.5,x+.5,-.07,.05,F+4.85,F+4.95,BRK,'n')
        band(b,a,c,F+3.45,.10,.05,'stone_brick',0);band(b,a,c,F+3.55,.13,.13,'stone_brick',0)
        for i in range(9):x=a+1.2+(c-a-2.4)*i/8;b.box(x-.09,x+.09,-.11,0,F+3.28,F+3.45,'stone_brick','n')
        b.box(a,c+.06,-.07,0,F+8.10,zt_,'stone_dk','n');b.box(a,c+.10,-.11,0,F+8.04,F+8.12,'stone_dk','n');b.pop()
    at,a,c=S_['r'];xc=(a+c)/2 # north end: big arch between two narrow ones (sci07), door above a side stair
    with b.at(*at):
        lvl(b,a,c,P+.1,5.35,BRK,[(xc-3.9,.8,2.5,4.3),(xc+3.9,.8,2.5,4.3)],.24,'redbrown',2,4,None,'glass','stone_warm')
        lvl(b,a,c,5.35,zs,BRK,[(xc,2.7,5.85,7.75,'a',(5,6)),(xc-3.6,1.0,5.85,8.35,'a',(2,6)),(xc+3.6,1.0,5.85,8.35,'a',(2,6))],.28,'redbrown');band(b,a,c,5.5,.16,.09,'stone_dk');band(b,a,c,10.35,.10,.05,BRK)
        for x,w in((xc,3.1),(xc-3.6,1.3),(xc+3.6,1.3)):b.box(x-w/2,x+w/2,-.13,.05,5.72,5.85,'stone_warm','n')
        F=P+.35;b.box(xc-1.0,xc+1.0,-.10,0,F,4.75,'stone_warm','nb');lattice_door(b,xc-.8,xc+.8,F,4.5,-.14);b.box(xc-1.25,xc+1.25,-.75,0,4.85,4.98,'stone_warm','n')
        n=11;t=.37;x1=xc-1.5;x0=x1-t*(n-1);y0,y1=-2.6,0;h=F/n
        for i in range(n-1):b.box(x0+t*i,x1,y0,y1,h*i,h*(i+1),'granite','bew' if 0 else 'be')
        b.box(x1,xc+1.35,y0,y1,0,F,'granite','nb');cp=lambda z0,z1:[(x0-.5,.30+z0),(x0+.05,.30+z0),(x1+.05,F+.62+z0),(xc+1.65,F+.62+z0),(xc+1.65,F+.62+z1),(x1-.02,F+.62+z1),(x0+.0,.30+z1),(x0-.5,.30+z1)]
        b.xz([(x0-.45,0),(xc+1.6,0),(xc+1.6,F+.62),(x1+.05,F+.62),(x0+.05,.30),(x0-.45,.30)],y0-.24,y0,'granite');b.xz(cp(0,.13),y0-.31,y0+.06,'stone_warm')
        b.box(xc+1.35,xc+1.6,y0,y1,0,F+.62,'granite','nb');b.box(xc+1.3,xc+1.65,y0,y1+.1,F+.62,F+.75,'stone_warm')
    at,a,c=S_['k']
    with b.at(*at):
        ax=[a+(c-a)*(i+.5)/7 for i in range(7)];lvl(b,a,c,P+.1,5.28,BRK,[(x,1.5,2.35,4.45) for x in ax],.24,'redbrown',3,4,{3},'glass','stone_warm');lvl(b,a,c,5.28,zs,BRK,[(x,1.5,6.35,9.3) for x in ax],.26,'redbrown',3,5,{4},'glass','stone_warm',True);band(b,a,c,5.5,.14,.12,'stone_dk');band(b,a,c,10.35,.10,.05,BRK)
    eave(b,*W,OV,zs-.012,zt-.006,'eave_paint','eave_dark');X0,X1,Y0,Y1=W[0]-7.0,W[1]+OV,W[2]-OV,W[3]+OV;hiproof(b,X0,X1,Y0,Y1,zt,TAN,'l','oh')
    # small dormers (sci09 on the east slope, satellite on the west)
    for r,x,y in((180,-24.5,Y1),):                          # none on the east slope (erjiao_e.jpeg)
        with b.at(0,0,0,r):yy=(Y0 if r==0 else -Y1);sc.dormer(b,x-1.25,x+1.25,yy+2.1,0,1,lambda q:zt+(q-yy)*TAN,.12)
    b.pop();b.pop();thin(b);return b.build()
# ---------------------------------------------------------------- 西阶梯教室
def lecture():
    b=B('west_hall');b.at(-34.87,-59.97,0,95.33);U,Vv=17.98,25.67;OX,OY=.95,1.25;x0,x1,y0,y1=OX,U-OX,OY,Vv-OY;ze=6.35;zt=6.72;T_=.47;cx=U/2;P=.95;m='redbrick'
    plinth(b,x0,x1,y0,y1,P,'granite',.08)
    H=lambda x:zt-.30+T_*(x if x<cx else U-x) # underside of the roof slab
    S_=sides(x0,x1,y0,y1)
    for k in'fk':
        at,a,c=S_[k];sg=1 if k=='f' else -1;h=lambda x:H(x*sg)
        with b.at(*at):
            xm=cx*sg;ops=[]
            if k=='f':ops=[rect(xm-1.2,xm+1.2,P+.02,3.75)]+[rect(xm+d-.45,xm+d+.45,5.0,7.6) for d in(-1.35,0,1.35)]+[rect(xm+d-.7,xm+d+.7,2.3,5.0) for d in(-5.6,5.6)]
            else:ops=[rect(xm+d-.6,xm+d+.6,2.3,4.6) for d in(-5.6,0,5.6)]
            b.fill([(x,0,z) for x,z in[(a,P),(c,P),(c,h(c)),(xm,h(xm)),(a,h(a))]],m,[[(x,0,z) for x,z in o] for o in ops])
            for i,o in enumerate(ops):
                for j in range(4):p,q=o[j],o[(j+1)%4];b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],.3,q[1]),(p[0],.3,p[1])],m)
                if k=='f' and i==0:lattice_door(b,o[0][0],o[1][0],P,3.75,.24,'door_brown',2,3,7)
                else:window(b,o,.2,'frame_dark',3 if i>3 or k=='k' else 2,5,.06,.03,.07,'glass',{4});b.box(o[0][0]-.08,o[1][0]+.08,-.08,.04,o[0][1]-.12,o[0][1],'stone_warm','n')
                if not(k=='f' and i==0):soldier(b,o[0][0]-.1,o[1][0]+.1,o[2][1],o[2][1]+.25,-.012,.07,False,m);b.box(o[0][0]-.1,o[1][0]+.1,-.0118,0,o[2][1],o[2][1]+.25,m,'sn')
            for x,w in((a+.45,.9),(xm-3.3,1.0),(xm+3.3,1.0),(c-.45,.9)): # brick piers running up to the verge
                l,r=x-w/2,x+w/2;d=.32;f=lambda q:h(q)-.02
                b.face([(l,-d,0),(r,-d,0),(r,-d,f(r)),(l,-d,f(l))],m);b.face([(l,0,0),(l,-d,0),(l,-d,f(l)),(l,0,f(l))],m);b.face([(r,-d,0),(r,0,0),(r,0,f(r)),(r,-d,f(r))],m)
                b.box(l-.05,r+.05,-d-.06,0,0,P,'granite','nb')
            if k=='f':
                b.box(xm-1.55,xm-1.2,-.12,.02,P,3.95,'stone_warm','nb');b.box(xm+1.2,xm+1.55,-.12,.02,P,3.95,'stone_warm','nb');b.box(xm-1.7,xm+1.7,-.2,.02,3.75,4.15,'stone_warm','n');b.box(xm-2.0,xm+2.0,-1.35,.02,4.15,4.32,'stone_warm','n')
                b.box(xm-2.75,xm+2.75,-1.9,0,0,P,'granite','nb');stairs(b,xm-2.75,xm+2.75,-1.9,5,P-.16,.36)
                for s in(-1,1):wall_lamp(b,xm+s*2.0,2.75)
    for k in'rl':
        at,a,c=S_[k]
        with b.at(*at):
            n=5;w=(c-a)/n;ax=[a+w*(i+.5) for i in range(n)];lvl(b,a,c,P,ze+.1,m,[(x,1.7,2.4,5.1) for x in ax],.3,'frame_dark',4,5,{4},'glass','stone_warm',True)
            for i in range(n+1):
                x=min(max(a+w*i,a+.35),c-.35);b.box(x-.35,x+.35,-.28,0,0,ze,m,'nb');b.box(x-.40,x+.40,-.36,0,0,P,'granite','nb');b.box(x-.42,x+.42,-.34,0,ze-.32,ze-.18,m,'n')
            band(b,a,c,ze-.18,.2,.1,m,0)
    # roof slab: two tiled slopes, wide pale verge with rafters under it, boxed eaves
    for r,yy in((90,-U),(-90,0)):
        with b.at(0,0,0,r):
            a,c=(0,Vv) if r==90 else (-Vv,0);slope(b,a,c,U/2,zt,T_,0,0,yy);tilelip(b,a,c,yy,zt,tan=T_)
            b.box(a,c,yy,yy+.09,zt-.42,zt-.02,'eave_paint','n');b.box(a,c,yy-.10,yy,zt-.14,zt-.02,'cement','n') # gutter
            b.face([(a,yy+OX+.05,ze),(c,yy+OX+.05,ze),(c,yy+.05,zt-.42),(a,yy+.05,zt-.42)],'eave_dark')
            for i in range(35):x=a+.35+(c-a-.7)*i/34;b.box(x-.05,x+.05,yy+.1,yy+OX,zt-.50,zt-.28,'eave_brk','tn')
    for y,s in((0,-1),(Vv,1)):
        for t0,t1 in((0,cx),(cx,U)):
            f=lambda x,k:zt+T_*(x if x<=cx else U-x)+k;yo=y+s*.0;q=[(t0,yo,f(t0,-.52)),(t1,yo,f(t1,-.52)),(t1,yo,f(t1,.05)),(t0,yo,f(t0,.05))];b.face(q if s<0 else q[::-1],'eave_paint')
            y2=y+s*.05;q=[(t0,y2,f(t0,-.12)),(t1,y2,f(t1,-.12)),(t1,y2,f(t1,.07)),(t0,y2,f(t0,.07))];b.face(q if s<0 else q[::-1],'eave_paint')
            for zz,up in((.07,1),(-.12,0)):
                q=[(t0,y2,f(t0,zz)),(t1,y2,f(t1,zz)),(t1,y-s*.1,f(t1,zz)),(t0,y-s*.1,f(t0,zz))];b.face(q if (s<0)==bool(up) else q[::-1],'eave_paint')
            yi=y-s*OY;q=[(t0,yo,f(t0,-.52)),(t1,yo,f(t1,-.52)),(t1,yi,f(t1,-.30)),(t0,yi,f(t0,-.30))];b.face(q[::-1] if s<0 else q,'eave_dark')
            for i in range(14): # purlin ends
                x=t0+(t1-t0)*(i+.5)/14;a,c=sorted((yi,yo-s*.02));b.box(x-.06,x+.06,a,c,f(x,-.62),f(x,-.25),'eave_brk','t')
    for y0_ in(-.055,Vv-.30): # blocks where verge, gutter and tiles meet
        for xk in(-.12,U-.14):b.box(xk,xk+.26,y0_,y0_+.355,zt-.545,zt+.065,'eave_paint')
    for s in(0,1): # close the ends of the boxed eaves
        for y in(.01,Vv-OY-.02):
            X=lambda x:U-x if s else x;q=[(X(.06),zt-.42),(X(1.0),ze),(X(1.0),zt+T_*1.0-.28),(X(.06),zt+T_*.06-.28)];b.xz(q[::-1] if s else q,y,y+OY+.01,'eave_dark')
    ridgeline(b,(cx,-.05,zt+U/2*T_+.04),(cx,Vv+.05,zt+U/2*T_+.04),.15,posts=False)
    b.pop();thin(b);return b.build()
# ---------------------------------------------------------------- 第一教学楼
def teach1():
    b=B('teach1');b.at(-19.31,-278.68,0,92.47);OV=1.2;A=(OV,59.57-OV,OV,15.98-OV);P=1.75;m='tb_wall';zs,zt=12.15,12.52;g='tb_glass';S_=sides(*A)
    F=[(P+.1,4.05),(5.65,7.9),(9.4,11.65)]
    b.sweep([(A[0],A[2]),(A[1],A[2]),(A[1],A[3]),(A[0],A[3])],[(.08,0),(.08,P-.06),(.0,P)],'greywash' if 0 else 'granite',True)
    def bands(a,c):
        for z in(4.95,8.72):band(b,a,c,z,.16,.07,'tb_band');band(b,a,c,z+.16,.05,.03,'tb_band')
        band(b,a,c,zs-.30,.30,.05,'tb_band')
        for z in(5.32,9.1):pass
    def grid(at,a,c,ax,w=1.35,door=None):
        with b.at(*at):
            z=P
            for i,(s,h) in enumerate(F):
                W2=w if isinstance(w,(int,float)) else 0
                e=(F[i+1][0]-.35) if i<2 else zs
                o=[(x,W2 or w[i>0 and abs(x-sum(ax)/len(ax))<.1],s,h) for x in ax if not(i==0 and door is not None and abs(x-door)<.1)];lvl(b,a,c,z,e,m,o,.3,'frame_dark',2,3,{2},g,None)
                for q in o:b.box(q[0]-q[1]/2-.05,q[0]+q[1]/2+.05,-.05,.03,s-.09,s,'tb_band','n')
                z=e
            bands(a,c)
    n=15;at,a,c=S_['f'];ax=[a+(c-a)*(i+.5)/n for i in range(n)];grid(at,a,c,ax,1.4,ax[9])
    with b.at(*at): # east entrance: shallow porch on two posts
        x=ax[9];b.box(x-.85,x+.85,-.03,.0,P,4.3,'tb_band','nb');lattice_door(b,x-.75,x+.75,P,4.2,-.08,'door_brown',2,2,6);b.box(x-1.9,x+1.9,-2.3,0,4.35,4.6,'tb_band','n');b.box(x-2.0,x+2.0,-2.4,0,4.6,4.7,'tb_band','n')
        for s in(-1,1):b.box(x+s*1.6-.16,x+s*1.6+.16,-2.15,-1.83,P,4.35,'tb_wall','tb');b.box(x+s*1.6-.2,x+s*1.6+.2,-2.19,-1.79,P,P+.25,'tb_band','b')
        b.box(x-2.1,x+2.1,-2.4,0,0,P,'granite','nb');stairs(b,x-1.6,x+1.6,-2.4,9,P-.19,.32)
        for s in(-1,1):l,r=sorted((x+s*1.6,x+s*2.0));yzx(b,[(-5.2,0),(-2.4,0),(-2.4,P+.1),(-2.7,P+.1),(-4.9,.42),(-5.2,.42)],l,r,'granite')
    at,a,c=S_['l'];xc=(a+c)/2;ax=[xc-4.35,xc,xc+4.35];d=xc;grid(at,a,c,ax,(1.7,2.35),d) # south end: three bays, central door behind a two-armed perron
    with b.at(*at):
        b.box(d-.85,d+.85,-.04,0,P,4.25,'tb_band','nb');lattice_door(b,d-.72,d+.72,P,4.15,-.09,'door_brown',2,1,4)
        for s in(-1,1):wall_lamp(b,d+s*1.25,3.65)
        l,r=d-1.75,d+1.75;D_=2.1;b.box(l,r,-D_,0,0,P,'granite','nb');k=10;t=.30;h=P/k
        for s in(-1,1):
            for i in range(k-1):x0=(r if s>0 else l)+s*t*i;q0,q1=sorted((x0,x0+s*t));b.box(q0,q1,-D_,0,0,P-h*(i+1),'granite','nb'+('w' if s>0 else 'e'))
            e=(r if s>0 else l);f=e+s*t*(k-1);slabrail(b,(e,-D_+.1,P),(f,-D_+.1,h),n=2);b.box(*sorted((f,f+s*.5)),-D_-.05,-D_+.25,0,.5,'granite','b')
        slabrail(b,(l,-D_+.1,P),(r,-D_+.1,P),n=2)
    at,a,c=S_['k'];ax=[a+(c-a)*(i+.5)/n for i in range(n)];grid(at,a,c,ax,1.4)
    at,a,c=S_['r'];xc=(a+c)/2;grid(at,a,c,[xc-4.35,xc,xc+4.35],(1.7,2.35))
    eave(b,*A,OV,zs,zt,'tb_fascia','tb_soffit',.8);hiproof(b,A[0]-OV,A[1]+OV,A[2]-OV,A[3]+OV,zt,.5)
    # long single-storey annex with a flat roof on the west side (satellite only)
    x0,x1,y0,y1=11.5,43.5,A[3]-.05,A[3]+5.4;S2=sides(x0,x1,y0,y1);b.sweep([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(.06,0),(.06,.5),(0,.54)],'granite',True)
    for k in'rkl':
        at,a,c=S2[k];nn=8 if k=='k' else 1
        with b.at(*at):lvl(b,a,c,.5,4.3,m,[(a+(c-a)*(i+.5)/nn,1.8,1.5,3.4) for i in range(nn)],.2,'frame_dark',3,2,None,g,'tb_band');band(b,a,c,3.95,.35,.12,'tb_band')
    b.box(x0,x1,y0,y1,4.0,4.2,'cement','bnsew')
    b.pop();thin(b);return b.build()
import b_xijie as _bx                                                   # 西阶梯教室 and 第一教学楼 after photographs (replaces lecture() and teach1() above)
def build(): return [teach2(),*_bx.lecture(),_bx.teach1()]
