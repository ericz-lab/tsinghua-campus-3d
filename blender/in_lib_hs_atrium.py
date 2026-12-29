"""人文社科图书馆 (文科图书馆, Mario Botta 2011): the round atrium, 1F-4F.
Directions are compass degrees A as seen from the middle of the atrium; P(r,A,z) turns them into the room frame. The room frame: the entrance wall y=0 is the
radial glass wall between the west terrace and the lobby (compass 314), +y looks to compass 44, the middle of the atrium is at (XC,0).
Radii and heights come from a joint camera fit of the photos 01, 03, 10 and 11 (storey 4.35 m): slat cone R(z)=10.4 at 4F .. 12.5 at its foot, 12 columns at 13.25, west glass at 13.8, all other glass at 21.6."""
from inkit import *
import random
XC=18.5;A0=44.;J=4.35;RC=13.25;CE=3.25;RW=13.8;RG=21.6;RL=22.8
I='in_lib_hs_atrium_'
SLAT,CEIL,OAK,OAKD,PAD,FLO,TER,VEL,CAR,FELT,COL,STO,BOOK,TAPE=[I+n for n in'slat ceil oak oakd padauk floor terr velvet carpet felt colm stone books tape'.split()]
kit.SIZE.update({SLAT:1.2,CEIL:.5,OAK:1.,OAKD:1.,PAD:1.2,FLO:4.8,TER:2.4,VEL:.9,CAR:1.,FELT:.5,COL:2.4,STO:.5,BOOK:1.,TAPE:.4})
PLAIN.update(lha_white=((.70,.69,.66),.7,0),lha_ring=((.86,.86,.85),.55,0),lha_blk=((.012,.012,.013),.6,0),lha_vent=((.007,.007,.008),1.,0),lha_case=((.010,.010,.012),.46,.1),lha_steel=((.52,.53,.54),.28,.85),lha_sframe=((.62,.62,.60),.45,0),lha_dsteel=((.16,.17,.18),.45,.5),
  lha_door=((.62,.52,.36),.5,0),lha_fascia=((.50,.40,.26),.6,0),lha_wine=((.040,.005,.011),.8,0),lha_joint=((.05,.035,.02),.8,0),lha_louv=((.17,.21,.27),.6,0),lha_truss=((.74,.74,.73),.4,0),lha_blind=((.80,.72,.54),.85,0),lha_frost=((.56,.66,.62),.3,0),lha_well=((.42,.52,.49),.35,0),lha_paper=((.75,.73,.68),.8,0),
  lha_leaf1=((.075,.20,.035),.45,0),lha_leaf2=((.13,.30,.05),.45,0),lha_leaf3=((.045,.13,.03),.45,0),lha_trunk=((.16,.11,.07),.9,0),lha_under=((.018,.045,.012),.9,0),lha_soil=((.05,.035,.025),.95,0),lha_pot=((.60,.64,.68),.2,0),lha_potb=((.07,.13,.33),.2,0),
  lha_yel=((.68,.44,.03),.8,0),lha_bronze=((.05,.032,.024),.35,.5),lha_redp=((.17,.025,.022),.5,0),lha_red=((.45,.03,.03),.7,0),lha_rattan=((.38,.13,.05),.55,0),lha_rad=((.72,.71,.68),.35,0),lha_grey=((.33,.34,.35),.6,0),lha_pic1=((.36,.45,.33),.6,0),lha_pic2=((.62,.55,.40),.6,0),lha_scr=((.03,.045,.07),.15,0),lha_dark=((.03,.03,.032),.8,0))
EMIT.update(lha_lamp=((1.,.90,.72),9.),lha_exit=((.10,.85,.38),1.2),lha_spot=((1.,.95,.86),.7),lha_wash=((.95,.97,1.),1.4))
R_=lambda z:10.4-.21*(z-3*J)                      # inner face of the slats, a cone that widens downwards
def P(r,A,z=0):t=math.radians(A-A0);return (XC+r*math.sin(t),r*math.cos(t),z)
rot=lambda A:-(A-A0)                                # turns an object so that its +y points outwards at compass A
def fr(b,A):return b.at(XC,0,0,rot(A))              # frame at the middle: +y outwards at A, +x clockwise
def ring(b,prof,m,a0=0,a1=360,st=5.,flip=False,smooth=True):
    """profile [(r,z)] turned between two compass angles; going up faces the middle, going outwards faces up; r may be a function of A"""
    n=max(1,round((a1-a0)/st));k=SIZE.get(m.split('@')[0],1);f=lambda r,a:r(a) if callable(r) else r
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        rm=(f(r0,a0)+f(r1,a0))/2;fl=abs(z1-z0)<1e-6
        for i in range(n):
            a,c=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n;u0,u1=math.radians(a)*rm/k,math.radians(c)*rm/k;va,vb=((f(r0,a)/k,f(r1,a)/k) if fl else (z0/k,z1/k))
            q=[P(f(r0,a),a,z0),P(f(r0,c),c,z0),P(f(r1,c),c,z1),P(f(r1,a),a,z1)];uv=[(u0,va),(u1,va),(u1,vb),(u0,vb)]
            if flip:q,uv=q[::-1],uv[::-1]
            if f(r1,a)<1e-4:q,uv=q[:3],uv[:3]
            b.face(q,m,uv,smooth and not fl)
def poly24(r):return lambda A:r*math.cos(math.radians(7.5))/math.cos(math.radians(A%15-7.5))      # ring edge as a 24-sided polygon with corners on the axes
def radw(b,A,r0,r1,z0,z1,m,cw=True):
    """upright radial wall; cw: seen from the clockwise side"""
    q=[P(r0,A,z0),P(r1,A,z0),P(r1,A,z1),P(r0,A,z1)];b.face(q if not cw else q[::-1],m)
def bay(b,p,q,z0,z1,zt=2.42,m='lha_sframe',blind=None,strip=True,pane='in_sky',w=.07,door=False):
    """one window bay between two floor points p->q (room on the left-hand... inside is to the right of p->q seen from above when p->q runs clockwise)"""
    p,q=V((*p[:2],0)),V((*q[:2],0));t=(q-p);L=t.length;t.normalize();n=V((t.y,-t.x,0))     # n points into the room
    f=lambda u,d,z:tuple(p+t*u+n*d+V((0,0,z)))
    def bx(u0,u1,d,z0,z1,m,e=False):
        b.face([f(u0,d,z0),f(u1,d,z0),f(u1,d,z1),f(u0,d,z1)],m)
        if e:b.face([f(u0,0,z0),f(u0,d,z0),f(u0,d,z1),f(u0,0,z1)],m);b.face([f(u1,d,z0),f(u1,0,z0),f(u1,0,z1),f(u1,d,z1)],m)
        else:b.face([f(u0,d,z1),f(u1,d,z1),f(u1,0,z1),f(u0,0,z1)],m);b.face([f(u0,0,z0),f(u1,0,z0),f(u1,d,z0),f(u0,d,z0)],m)
    if pane:b.face([f(0,0,z0),f(L,0,z0),f(L,0,z1),f(0,0,z1)],pane)
    bx(0,w/2,.10,z0,z1,m,True);bx(L-w/2,L,.10,z0,z1,m,True)
    for z,h in((z0,.12),(zt,.07),(z1-.08,.08)):
        if not(door and z==z0):bx(w/2,L-w/2,.07,z,z+h,m)
    if strip and L>1.2:u0,u1=(w/2,L-w/2);b.face([f(u0,.006,1.10),f(u1,.006,1.10),f(u1,.006,1.10+(u1-u0)*.09375),f(u0,.006,1.10+(u1-u0)*.09375)],'ins_lib_hs_atrium_motto',[(0,0),(1,0),(1,1),(0,1)])
    if blind:b.face([f(.05,.13,blind),f(L-.05,.13,blind),f(L-.05,.13,z1-.02),f(.05,.13,z1-.02)],'lha_blind');bx(.05,L-.05,.145,blind,blind+.04,'lha_sframe');bx(0,L,.17,z1-.10,z1,'lha_sframe')
# ------------------------------------------------------------------ furniture, +y = outwards / the front unless said otherwise
def bk(b,x,y0,y1,z0,z1,row,u,s,top=True):
    """a row of books: spine face at x looking to s*x, and their tops"""
    L=y1-y0;v0,v1=1-(row+1)/8+.004,1-row/8-.006;q=[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)];uv=[(u,v0),(u+L/2,v0),(u+L/2,v1),(u,v1)]
    if s<0:q,uv=q[::-1],uv[::-1]
    b.face(q,BOOK,uv)
    if not top:return
    q=[(x,y0,z1),(x,y1,z1),(x-s*.13,y1,z1),(x-s*.13,y0,z1)];b.face(q if s>0 else q[::-1],'lha_paper')
def case(name,h,L,n,sh,w,rows,seed,pic=None):
    b=B(name);rg=random.Random(seed);c='lha_case';b.box(-w/2+.02,w/2-.02,.02,L-.02,0,.09,c,'b');b.box(-w/2-.01,w/2+.01,-.01,L+.01,h-.035,h,c)
    for i in range(n+1):
        y=L*i/n;y=min(max(y,.0175),L-.0175);b.box(-w/2,w/2,y-.0175,y+.0175,.09,h-.035,c,'bt')
    dz=(h-.125)/sh
    for k in range(sh):
        z=.09+k*dz
        b.box(-w/2+.01,w/2-.01,.0175,L-.0175,z,z+.02,c,'nsb' if k==0 or pic else 'ns')      # (the tall ones keep few level faces: the walking map looks through at most 40)
        for i in range(n):
            y0,y1=L*i/n+.03,L*(i+1)/n-.03
            for s in(-1,1):
                g=rg.random();e=y1-(0 if g<.72 else rg.uniform(.15,.7)*(y1-y0))
                if g<.96:bk(b,s*(w/2-.055),y0,e,z+.02,z+.02+min(.27,dz-.045),rows[(i//rg.choice((1,2,2))+k*(rg.random()<.3))%len(rows)],rg.random(),s,not pic)
        b.face([(.0,.02,z+.02),(.0,L-.02,z+.02),(.0,L-.02,z+dz),(.0,.02,z+dz)],c);b.face([(-.001,.02,z+.02),(-.001,L-.02,z+.02),(-.001,L-.02,z+dz),(-.001,.02,z+dz)][::-1],c)
    for y,s in((-.002,1),(L+.002,-1)):
        if pic:
            q=[(-w/2+.05,y-.002*s,.75),(w/2-.05,y-.002*s,.75),(w/2-.05,y-.002*s,1.75),(-w/2+.05,y-.002*s,1.75)];b.face(q[::s],pic);q=[(-w/2+.10,y-.004*s,1.35),(w/2-.10,y-.004*s,1.35),(w/2-.10,y-.004*s,1.62),(-w/2+.10,y-.004*s,1.62)];b.face(q[::s],'lha_paper')
        else:
            q=[(-.16*s,y-.004*s,h-.33),(.16*s,y-.004*s,h-.33),(.16*s,y-.004*s,h-.12),(-.16*s,y-.004*s,h-.12)];b.face(q,'ins_lib_hs_atrium_label',[(0,0),(1,0),(1,1),(0,1)])
            for z in(.35,.62):q=[(-.09,y-.004*s,z),(.09,y-.004*s,z),(.09,y-.004*s,z+.045),(-.09,y-.004*s,z+.045)];b.face(q[::s],'lha_blk')
    return b.build()
LOW=dict(h=1.2,L=4.2,n=4,sh=3,w=.46)
def shelf1():return case('shelf1',rows=(0,3),seed=1,**LOW)
def shelf2():return case('shelf2',rows=(1,4,3),seed=2,**LOW)
def shelf3():return case('shelf3',rows=(2,7),seed=3,**LOW)
def shelf4():return case('shelf4',rows=(5,3,2),seed=4,**LOW)
def shelf5():return case('shelf5',rows=(6,6,4),seed=5,**LOW)
def tallA():return case('tallA',2.15,3.0,3,6,.52,(6,3,6,0),6,'lha_pic1')
def tallB():return case('tallB',2.15,3.0,3,6,.52,(6,6,5,4),7,'lha_pic2')
def leg(b,x,y,z,r,m,dx=0,dy=0):b.tube((x+dx,y+dy,0),(x,y,z),r,m,6)
def armchair():
    """barrel armchair of dark oak: a bent band of wood runs round the back and falls to the arms, thick grey seat; the sitter looks to -y"""
    b=B('armchair');L=[(-.33,-.27,.665,.70),(-.335,-.12,.66,.70)]+[(.335*math.cos(math.radians(a)),.02+.31*math.sin(math.radians(a)),.655-.05*k,.705+.085*k) for a,k in((180,.05),(160,.25),(140,.7),(120,1),(100,1),(80,1),(60,1),(40,.7),(20,.25),(0,.05))]+[(.335,-.12,.66,.70),(.33,-.27,.665,.70)]
    o=lambda q,k,z:(q[0]*k,(q[1]-.02)*k+.02,z)
    for p,q in zip(L,L[1:]):
        for f in([o(q,.94,q[2]),o(p,.94,p[2]),o(p,.94,p[3]),o(q,.94,q[3])],[o(p,1.02,p[2]),o(q,1.02,q[2]),o(q,1.03,q[3]),o(p,1.03,p[3])],[o(p,1.03,p[3]),o(q,1.03,q[3]),o(q,.94,q[3]),o(p,.94,p[3])],[o(p,.94,p[2]),o(q,.94,q[2]),o(q,1.02,q[2]),o(p,1.02,p[2])]):b.face(f[::-1],OAKD)
    for q,e in((L[0],1),(L[-1],-1)):b.face([o(q,.94,q[2]),o(q,1.02,q[2]),o(q,1.03,q[3]),o(q,.94,q[3])][::e],OAKD)
    for x,y,z,dx,dy in((-.325,-.25,.67,0,-.03),(.325,-.25,.67,0,-.03),(-.25,.235,.62,-.05,.06),(.25,.235,.62,.05,.06)):b.tube((x+dx,y+dy,0),(x,y,z),.015,OAKD,6,.021)
    c=[(-.295,-.29),(.295,-.29),(.30,0)]+[(.30*math.cos(math.radians(a)),.02+.275*math.sin(math.radians(a))) for a in(20,45,70,90,110,135,160)]+[(-.30,0)];n=len(c)
    for z0,z1,k0,k1 in((.19,.43,.95,1.),(.43,.46,1.,.95)):
        for i in range(n):u,v=c[i],c[(i+1)%n];b.face([(u[0]*k0,u[1]*k0,z0),(v[0]*k0,v[1]*k0,z0),(v[0]*k1,v[1]*k1,z1),(u[0]*k1,u[1]*k1,z1)],FELT)
    b.fill([(x*.95,y*.95,.46) for x,y in c],FELT);b.fill([(x*.95,y*.95,.19) for x,y in c][::-1],'lha_blk');return b.build()
def rtable():
    b=B('rtable');b.lathe([(0,.70),(.33,.70),(.34,.715),(.33,.73)],OAK,24);b.fill([(.33*math.cos(t*math.pi/12),.33*math.sin(t*math.pi/12),.73) for t in range(24)],OAK);b.cyl(.035,.02,.70,'lha_blk',seg=8,cap=False);b.lathe([(.24,0),(.24,.02),(.05,.04)],'lha_blk',20);return b.build()
def pothos():
    b=B('pothos');rg=random.Random(4)
    for i in range(310):
        x,y=rg.uniform(-.33,.33),rg.uniform(-.30,.36);h=.20*(1-(y/.42)**2)*rg.uniform(.45,1.1)
        if y>.24 or y<-.22:h=rg.uniform(-.28,.10) if y>.24 else rg.uniform(-.12,.1)
        s=rg.uniform(.032,.062);a=rg.uniform(0,6.28);d=V((math.cos(a),math.sin(a),rg.uniform(-.5,.4))).normalized();u=V((-math.sin(a),math.cos(a),rg.uniform(-.3,.3)));p=V((x,y,h));m='lha_leaf'+rg.choice('1122233')
        b.face([p-d*s*.7,p+u*s*.62-V((0,0,.012)),p+d*s*1.1,p-u*s*.62-V((0,0,.012))],m)
    return b.build()
def pot(b,r,h,m='lha_pot',m2='lha_potb'):
    b.lathe([(r*.62,0),(r*.9,h*.35),(r,h*.7)],m,16);b.lathe([(r,h*.7),(r*.98,h*.9)],m2,16);b.lathe([(r*.98,h*.9),(r*1.1,h),(r*.95,h)],m,16);b.lathe([(r*.95,h*.93),(0,h*.93)],'lha_soil',16)
def palm():
    b=B('palm');rg=random.Random(9);pot(b,.27,.42)
    for i in range(17):
        a=i*2.4;l=rg.uniform(.9,1.45);e=rg.uniform(.7,1.35);q=[];d=V((math.cos(a),math.sin(a),0));p=V((0,0,.4));N=11
        for k in range(N+1):q.append(p.copy());an=e-1.5*(k/N)**1.4;p=p+(d*math.cos(an)+V((0,0,math.sin(an))))*l/N
        sd=V((-d.y,d.x,0))
        for k in range(1,N+1):
            if k<N:b.tube(q[k-1],q[k],.008,'lha_leaf1',3)
            w=.34*math.sin(math.pi*min(1,.18+.8*k/N))
            for s in(-1,1):
                for o in(0,.5):o_=q[k-1]+(q[k]-q[k-1])*o;tip=o_+sd*s*w+d*w*.55-V((0,0,w*.45));t=(q[k]-q[k-1]).normalized()*.017;b.face([o_-t,o_+t,tip],'lha_leaf'+('12'[(k+i)%2]))
    return b.build()
def bush():
    """dracaena in a porcelain pot"""
    b=B('bush');rg=random.Random(3);pot(b,.2,.36)
    for x,y,h in((0,0,1.35),(.06,.04,.95),(-.06,-.03,.65)):
        b.tube((x,y,.33),(x*1.6,y*1.6,h),.018,'lha_trunk',5)
        for i in range(26):
            a=i*2.4;l=rg.uniform(.35,.55);d=V((math.cos(a),math.sin(a),0));u=V((-d.y,d.x,0))*.022;p=V((x*1.6,y*1.6,h-.25+.012*i));m=p+d*l*.55+V((0,0,l*.42));t=p+d*l+V((0,0,l*.05));c='lha_leaf'+rg.choice('113');b.face([p-u*.6,p+u*.6,m+u,m-u],c);b.face([m-u,m+u,t],c)
    return b.build()
def cloth(b,w,d,z,drop,m,wave=.02,n=10):
    """table cloth with folds"""
    pts=[(-w/2+w*i/n,-d/2) for i in range(n)]+[(w/2,-d/2+d*i/n) for i in range(n)]+[(w/2-w*i/n,d/2) for i in range(n)]+[(-w/2,d/2-d*i/n) for i in range(n)];N=len(pts);b.fill([(x,y,z) for x,y in pts],m)
    def lo(i):x,y=pts[i%N];k=1.03+wave*(2 if i%2 else 0)+(.05 if i%n==0 else 0);return (x*k,y*k,z-drop-(.05 if i%n==0 else 0))
    for i in range(N):b.face([lo(i),lo(i+1),(*pts[(i+1)%N],z),(*pts[i],z)],m,None,True)
def glassbox(b,x0,x1,y0,y1,z0,z1):b.box(x0,x1,y0,y1,z0,z1,'in_glass','b')
def exhibit(k=0):
    b=B('exhibit%d'%k);rg=random.Random(k+2);b.box(-.29,.29,-.20,.20,0,.50,'lha_door','bt');cloth(b,.74,.56,.80,.47,'lha_wine',.02,8)
    y_=[(x*.31,y*.235) for x,y in((-1,-1),(.2,-1.05),(1,-.95),(1.05,.4),(.95,1),(-.3,1.03),(-1.04,.9))];b.fill([(x,y,.806) for x,y in y_],'lha_yel');b.lathe([(.27,.807),(.21,.83),(.17,.86),(0,.862)],'lha_yel',9)
    s=[((-.13,-.08),(.13,-.09),(.11,.07),(-.12,.08)),((-.16,-.05),(.15,-.06),(.13,.06),(-.14,.05)),((-.10,-.1),(.12,-.08),(.1,.1),(-.12,.07))][k];s=[(x*1.35,y*1.35) for x,y in s];h=(.32,.46,.27)[k];zs=[0,.35,.75,1];L=[]
    for z in zs:L.append([(x*(1-.12*z+rg.uniform(-.06,.06)),y*(1-.1*z+rg.uniform(-.06,.06)),.86+h*z) for x,y in s])
    for p,q in zip(L,L[1:]):
        for i in range(4):b.face([p[i],p[(i+1)%4],q[(i+1)%4],q[i]],STO)
    b.fill(L[-1],STO);b.box(-.05,.05,-.235,-.23,.81,.87,'lha_paper');glassbox(b,-.31,.31,-.22,.22,.81,1.42);return b.build()
def exA():return exhibit(0)
def exB():return exhibit(1)
def exC():return exhibit(2)
def dkchair():
    """thin black steel chair; the sitter looks to -y"""
    b=B('dkchair');c='lha_blk';b.box(-.21,.21,-.21,.20,.44,.465,c);b.box(-.20,.20,.205,.225,.62,.86,c)
    for x in(-.2,.2):leg(b,x,-.19,.44,.011,'lha_dsteel');leg(b,x,.21,.86,.011,'lha_dsteel')
    return b.build()
def sqtable():
    b=B('sqtable');b.box(-.45,.45,-.35,.35,.72,.75,OAK)
    for x in(-.42,.42):
        for y in(-.32,.32):b.box(x-.015,x+.015,y-.015,y+.015,0,.72,'lha_dsteel','bt')
    return b.build()
def desk():
    """upper-floor reading desk, pale top, screen board between the two sides"""
    b=B('desk');b.box(-.8,.8,-.65,.65,.72,.75,OAK);b.box(-.75,.75,-.012,.012,.75,1.05,'lha_frost','b')
    for x in(-.72,.72):b.box(x-.02,x+.02,-.6,.6,0,.72,'lha_sframe','bt')
    for x in(-.4,.4):
        for s in(-1,1):b.box(x-.2,x+.2,s*.75-.2,s*.75+.2,.42,.45,'lha_blk');b.box(x-.19,x+.19,s*.95-.012,s*.95+.012,.5,.85,'lha_blk');b.box(x-.02,x+.02,s*.75-.02,s*.75+.02,0,.42,'lha_dsteel','bt')
    return b.build()
def rattan():
    b=B('rattan');c='lha_rattan';b.lathe([(.25,.36),(.27,.40),(.24,.43),(0,.43)],c,14)
    for i in range(9):a=math.radians(-20+i*27.5);x,y=.27*math.cos(a),.27*math.sin(a);b.tube((x,y,.40),(x*1.12,y*1.12,.66+.16*math.sin(max(0,a))),.012,c,5)
    for i in range(8):
        a,e=[math.radians(-20+(i+j)*27.5) for j in(0,1)];f=lambda a:(.302*math.cos(a),.302*math.sin(a),.67+.16*math.sin(max(0,a)));b.tube(f(a),f(e),.018,c,5)
    for a in(45,135,225,315):x,y=.22*math.cos(math.radians(a)),.22*math.sin(math.radians(a));leg(b,x,y,.38,.014,c,x*.25,y*.25)
    return b.build()
def rattable():
    b=B('rattable');c='lha_rattan';b.lathe([(.26,.50),(.27,.53),(0,.53)],c,14);b.lathe([(.22,.2),(.22,.22),(0,.22)],c,12)
    for a in(45,135,225,315):x,y=.21*math.cos(math.radians(a)),.21*math.sin(math.radians(a));leg(b,x,y,.51,.014,c,x*.15,y*.15)
    return b.build()
def spot():
    """bell floodlight of the skylight ring, hangs from z=0 down, reaches in from +y"""
    b=B('spot');b.tube((0,.32,.02),(0,0,.0),.018,'lha_ring',6);b.box(-.05,.05,-.05,.05,-.22,.03,'lha_ring');b.lathe([(.05,-.20),(.07,-.30),(.12,-.36),(.165,-.52)][::-1],'lha_dsteel',16);b.lathe([(0,-.50),(.16,-.50)],'lha_spot',16);return b.build()
def kiosk():
    """catalogue screen on a slanting stand; the screen looks to -y"""
    b=B('kiosk');c='lha_blk';b.lathe([(.27,0),(.27,.015),(0,.02)],c,18);b.push(Matrix.Translation((0,.03,0))@Matrix.Rotation(-.12,4,'X'));b.box(-.05,.05,-.02,.02,.01,.88,c,'b');b.pop();b.push(Matrix.Translation((0,.12,.9))@Matrix.Rotation(-.18,4,'X'));b.box(-.28,.28,-.30,.02,-.02,.0,c);b.box(-.21,.21,-.02,.015,.10,.37,c);b.face([(-.19,-.022,.12),(.19,-.022,.12),(.19,-.022,.35),(-.19,-.022,.35)],'lha_scr');b.pop();return b.build()
def bin_():
    b=B('bin');b.lathe([(.13,0),(.15,.42),(.15,.44),(.12,.44)],'lha_steel',16);b.lathe([(.12,.42),(0,.42)],'lha_blk',16);return b.build()
def exitsign():
    b=B('exitsign');b.box(-.19,.19,-.02,.02,0,.142,'lha_dsteel')
    for s in(-1,1):q=[(-.185*s,-.022*s,.003),(.185*s,-.022*s,.003),(.185*s,-.022*s,.14),(-.185*s,-.022*s,.14)];b.face(q,'ins_lib_hs_atrium_exit',[(0,0),(1,0),(1,1),(0,1)])
    for x in(-.14,.14):b.tube((x,0,.14),(x,0,.32),.005,'lha_dsteel',4)
    return b.build()
def radiator():
    """long white convector on short feet (photo 03), back at y=0"""
    b=B('radiator');b.box(-.72,.72,-.15,-.03,.10,.50,'lha_rad');b.box(-.69,.69,-.13,-.05,.50,.504,'lha_ring','bnsew')
    for i in range(11):x=-.66+i*.12;b.face([(x,-.135,.505),(x+.1,-.135,.505),(x+.1,-.045,.505),(x,-.045,.505)],'lha_grey')
    b.face([(-.70,-.152,.135),(.70,-.152,.135),(.70,-.152,.145),(-.70,-.152,.145)],'lha_grey')
    for x in(-.6,.6):b.box(x-.02,x+.02,-.13,-.05,0,.10,'lha_rad','bt')
    return b.build()
def benchseat():
    """row of three white seats on a beam (4F); the sitter looks to -y"""
    b=B('benchseat');b.box(-.85,.85,.0,.06,.33,.38,'lha_dsteel')
    for i in(-1,0,1):
        x=i*.56;b.face([(x-.25,-.25,.42),(x+.25,-.25,.42),(x+.25,.17,.39),(x-.25,.17,.39)],'lha_white');b.face([(x-.25,-.25,.41),(x-.25,.17,.38),(x+.25,.17,.38),(x+.25,-.25,.41)],'lha_white');b.face([(x-.25,.17,.42),(x+.25,.17,.42),(x+.25,.31,.86),(x-.25,.31,.86)],'lha_white');b.face([(x+.25,.18,.42),(x-.25,.18,.42),(x-.25,.32,.86),(x+.25,.32,.86)],'lha_white')
    for x in(-.6,.6):b.box(x-.02,x+.02,-.2,.25,0,.03,'lha_steel','b');b.box(x-.02,x+.02,.01,.05,.03,.33,'lha_steel','bt')
    return b.build()
def sofa():
    b=B('sofa');w=.74
    b.box(-w,w,-.36,.36,.10,.26,'lha_red','b');b.box(-w,w,.20,.38,.26,.76,'lha_red','b');b.box(-w,-w+.14,-.36,.20,.26,.56,'lha_red','bn');b.box(w-.14,w,-.36,.20,.26,.56,'lha_red','bn')
    for x in(-.30,.30):b.box(x-.295,x+.295,-.38,.19,.265,.42,'lha_red','b')
    b.box(-w+.05,w-.05,-.30,.30,0,.10,'lha_blk','bt');return b.build()
def tree():
    b=B('tree');rg=random.Random(12);pot(b,.21,.34);b.tube((0,0,.3),(.03,.02,1.15),.02,'lha_trunk',6)
    for i in range(420):
        a=rg.uniform(0,6.28);r=.40*rg.random()**.5;z=1.45+rg.uniform(-.38,.38)*(1-r);p=V((r*math.cos(a),r*math.sin(a),z));a+=rg.uniform(-.7,.7);d=V((math.cos(a),math.sin(a),rg.uniform(-.9,.2))).normalized();u=V((-math.sin(a),math.cos(a),rg.uniform(-.3,.3)));k=rg.uniform(.035,.06);b.face([p-d*k,p+u*k*.42-d*k*.1,p+d*k*1.15,p-u*k*.42-d*k*.1],'lha_leaf'+rg.choice('11233'))
    for i in range(5):b.tube((.03,.02,1.1),(.25*math.cos(i*1.3),.25*math.sin(i*1.3),1.45),.008,'lha_trunk',4)
    return b.build()
ITEMS=dict(shelf1=shelf1,shelf2=shelf2,shelf3=shelf3,shelf4=shelf4,shelf5=shelf5,tallA=tallA,tallB=tallB,armchair=armchair,rtable=rtable,pothos=pothos,palm=palm,bush=bush,tree=tree,exA=exA,exB=exB,exC=exC,dkchair=dkchair,sqtable=sqtable,desk=desk,rattan=rattan,rattable=rattable,spot=spot,kiosk=kiosk,bin=bin_,exitsign=exitsign,radiator=radiator,benchseat=benchseat,sofa=sofa)
# ------------------------------------------------------------------ the shell
WA,SA,SB,NA=254.,149.,211.5,49.          # compass limits: SW glass ends / S core / W recess 254-314 / lobby and passage 314-49 / E glass 49-149
SY=14.8                                   # S service wall, metres south of the middle
def clip(q,f):
    """keep the part of polygon q (x,y) where f>=0"""
    o=[]
    for i in range(len(q)):
        a,c=q[i],q[(i+1)%len(q)];u,v=f(a),f(c)
        if u>=0:o.append(a)
        if (u>=0)!=(v>=0):t=u/(u-v);o.append((a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t))
    return o
def level1(b,r0,mat_,z,up,skip=None,row=.6,poly=False):
    """floor or ceiling of the ground floor in rings, cut to the plan"""
    k=SIZE[mat_];sd=(math.sin(math.radians(180-A0)),math.cos(math.radians(180-A0)));fs=lambda p:SY-((p[0]-XC)*sd[0]+p[1]*sd[1])
    n=144
    for i in range(n):
        a,c=314+2.5*i,316.5+2.5*i;am=(a+1.25)%360;rm=RL if am>314 or am<NA else RG if am<WA else RW;S=SA<am<SB;r=r0
        while r<rm-1e-6:
            r1=min(rm,r+row);q=[P(r,a)[:2],P(r,c)[:2],P(r1,c)[:2],P(r1,a)[:2]]
            if S:
                q=clip(q,fs)
                if len(q)<3 or r>SY/math.cos(math.radians(31.5)):r=r1;continue
            m=(r+r1)/2;uv=[];pts=[]
            for x,y in q:
                R=math.hypot(x-XC,y);t=math.degrees(math.atan2(x-XC,y));t+=360*round((a+1.25-A0-t)/360);uv.append((math.radians(t)*m/k,R/k));pts.append((x,y,z))
            b.face(pts if up else pts[::-1],mat_,uv if up else uv[::-1]);r=r1
def lampdisc(b,r,A,z,s=.12,m='lha_lamp'):
    x,y,_=P(r,A);b.face([(x+s*math.cos(-i*math.pi/5),y+s*math.sin(-i*math.pi/5),z) for i in range(10)],m)
def grille(b,A,r0,r1,w,z):
    with fr(b,A):b.face([(-w/2,r1,z),(w/2,r1,z),(w/2,r0,z),(-w/2,r0,z)],'lha_vent')
def slats(b):
    N=288;d=.12;w=.031
    def bar(A,z0,z1,r_=0):
        t=math.radians(A-A0);s,c=math.sin(t),math.cos(t);f=lambda x,y,z:(XC+(R_(z)+y)*s+x*c,(R_(z)+y)*c-x*s,z);q=[[f(x,y,z) for x,y in((-w,0),(w,0),(w,d),(-w,d))] for z in(z0,z1)];u=(A*7.31)%1;l=(z1-z0)/1.2;v=(A*3.7+z0)%1
        for i,e in((0,.05),(1,.1),(2,.05),(3,.1)):j=(i+1)%4;b.face([q[0][i],q[0][j],q[1][j],q[1][i]],SLAT,[(u,v),(u+e,v),(u+e,v+l),(u,v+l)])
        b.face(q[1],SLAT);b.face(q[0][::-1],SLAT)
    g=.03
    for i in range(N):
        A=i*360/N
        for z0,z1 in((3.2,J-g),(J+g,2*J-g),(2*J+g,3*J-g),(3*J+g,14.1)):bar(A,z0,z1)
        A+=180/N
        for k in(1,2,3):bar(A,J*k-1.15,J*k-g);bar(A,J*k+g,J*k+(1.05 if k==3 else 1.0))
def upper(b,k):
    """storeys 2F and 3F as seen through the slats"""
    z=J*k;zc=z+J-1.10;ro=20.5;ri=R_(z)+.17
    ring(b,[(ri,z),(16,z),(ro,z)],TER,st=7.5)
    rc=R_(zc)+.17;p=poly24
    ring(b,[(ro,zc),(p(rc+1.7),zc)],CEIL,st=5);ring(b,[(p(rc+1.7),zc+.05),(p(rc+1.0),zc+.05)],'lha_blk',st=5);ring(b,[(p(rc+1.0),zc),(rc,zc)],CEIL,st=5)
    for i in range(24):grille(b,7.5+15*i,rc+2.0,rc+3.3,.62,zc-.004)
    for i in range(48):
        for r in(rc+1.95,rc+4.4):lampdisc(b,r,3.75+7.5*i,zc-.006,.10)
    windows(b,ro,z,zc,58,315)
def windows(b,ro,z,zc,a0,a1,wood=SLAT,u=.42,zs=1.75):
    """outer wall of an upper storey: deep windows every 5 degrees, blind where the wing and the S core are"""
    core=lambda A:148<=A<212
    for i in range(72):
        A=i*5.;c=A+5
        if a0<=A+2.5<a1:
            if core(A+2.5):continue
            p=[P(ro,A),P(ro,A+2.5-u*2.5),P(ro,A+2.5+u*2.5),P(ro,c)]
            for q0,q1,e0,e1,m in((0,1,z,zc,wood),(2,3,z,zc,wood),(1,2,z,z+.35,wood),(1,2,zc-.15,zc,wood)):b.face([(*p[q0][:2],e0),(*p[q1][:2],e0),(*p[q1][:2],e1),(*p[q0][:2],e1)],m)
            f=lambda t,h,d:tuple(V((*p[1][:2],h)).lerp(V((*p[2][:2],h)),t)+(V((XC,0,0))-V((*p[1][:2],0))).normalized()*d)
            b.face([f(0,z+.35,0),f(1,z+.35,0),f(1,z+zs,0),f(0,z+zs,0)],'in_sky');b.face([f(0,z+zs,.02),f(1,z+zs,.02),f(1,zc-.15,.02),f(0,zc-.15,.02)],'lha_blind')
            for t0,t1,h0,h1 in((0,.05,z+.35,zc-.15),(.95,1,z+.35,zc-.15),(.05,.95,z+1.1,z+1.18),(.05,.95,z+zs-.03,z+zs+.03)):b.face([f(t0,h0,.03),f(t1,h0,.03),f(t1,h1,.03),f(t0,h1,.03)],'lha_dsteel')
        else:ring(b,[(ro,z),(ro,zc)],SLAT,A,c,5)
    y=16.5;h=math.radians(32);x=y*math.tan(h)
    with fr(b,180):
        ops=[rect(-5.4,-3.6,z,z+2.2),rect(4.2,5.2,z,z+2.2)];wall(b,-x,x,z,zc,'lha_white',ops,y,.1)
        for a,c,n in((-5.4,-3.6,2),(4.2,5.2,1)):
            for i in range(n):door(b,a+(c-a)*i/n,a+(c-a)*(i+1)/n,z,z+2.2,y+.08,i==0 and n==2)
        for q in(-2.2,2.4):b.box(q-.35,q+.35,y-.05,y,z+.3,z+1.7,'lha_dsteel','n');b.face([(q-.3,y-.052,z+.35),(q+.3,y-.052,z+.35),(q+.3,y-.052,z+1.65),(q-.3,y-.052,z+1.65)],'lha_redp')
    radw(b,148,y/math.cos(h),ro,z,zc,'lha_white',False);radw(b,212,y/math.cos(h),ro,z,zc,'lha_white',True)
def door(b,x0,x1,z0,z1,y,left=True,m='lha_door'):
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m);g=.012
    for a,c,e,f in((x0,x0+g,z0,z1),(x1-g,x1,z0,z1),(x0,x1,z1-g,z1)):b.face([(a,y-.003,e),(c,y-.003,e),(c,y-.003,f),(a,y-.003,f)],'lha_dark')
    x=x1-.09 if left else x0+.09;b.box(x-.02,x+.02,y-.02,y,z0+.95,z0+1.13,'lha_steel','n');b.box(min(x,x-.13*(1 if left else -1)),max(x,x-.13*(1 if left else -1)),y-.06,y-.045,z0+1.06,z0+1.08,'lha_steel')
def casing(b,x0,x1,z1,y,m='lha_white',w=.05):
    b.box(x0-w,x0,y-.03,y,0,z1+w,m,'nb');b.box(x1,x1+w,y-.03,y,0,z1+w,m,'nb');b.box(x0,x1,y-.03,y,z1,z1+w,m,'nwe')
def column(b,A,r,z0,z1,rr=.36,foot=True):
    x,y,_=P(r,A);b.lathe([(rr,z0+(.13 if foot else 0)),(rr,z1)],COL,24,x,y)
    if foot:b.lathe([(rr+.012,z0),(rr+.012,z0+.13),(rr,z0+.13)],'lha_steel',24,x,y)
def skylight(b):
    """shallow glass cone on eight lens-shaped trusses. Joint fit of photos 10 and 11: panes meet at r 1.85, 3.34, 4.97, 6.68, 8.55; a white ring slopes in from r 9.75 to the glass"""
    RR=[8.55,6.68,4.97,3.34,1.85,0];zg=lambda r:17.10+(8.55-r)*.076;zb=lambda r:16.02+.0145*r*r
    ring(b,[(9.78,16.3),(9.70,16.50)],'lha_ring');ring(b,[(9.72,16.50),(9.65,16.64)],'lha_grey');ring(b,[(9.63,16.64),(9.55,16.70),(8.72,17.06),(8.55,17.10)],'lha_ring');ring(b,[(9.72,16.50),(9.70,16.50)],'lha_ring',flip=True)
    ring(b,[(r,zg(r)) for r in RR],'in_sky',st=15,smooth=False)
    for i in range(24):                                                       # louvre bars over every pane
        a=i*15.
        for j in range(5):
            r1,r0=RR[j],RR[j+1];n=14 if j<4 else 12
            for k in range(n):
                e=r1-.10-(r1-r0-.15)*k/n;d=.092;m=.05/max(e,.4)*57.3
                if e-d<.35:continue
                b.face([P(e,a+m,zg(e)-.05),P(e,a+15-m,zg(e)-.05),P(e-d,a+15-m,zg(e-d)-.05),P(e-d,a+m,zg(e-d)-.05)],'lha_louv')
    T='lha_truss';q=lambda r,A,z:V(P(r,A,z))
    for r in RR[:5]:
        for i in range(24):b.tube(q(r-.02,i*15,zg(r)-.09),q(r-.02,i*15+15,zg(r)-.09),.045,T,5)
    for i in range(24):
        A=i*15.;m=i%3==0
        b.tube(q(8.6,A,zg(8.6)-.1),q(.2,A,zg(.2)-.12),.09 if m else .052,T,8 if m else 5)
        if m:
            c=[q(x,A,zb(x)) for x in(.1,2.6,4.6,6.4,7.8)]+[q(8.45,A,17.0)]
            for u,v in zip(c,c[1:]):b.tube(u,v,.125,T,10)
            for j in(1,2,3,4):
                x=RR[j];k=RR[j+1] or .3;b.tube(q(x,A,zb(x)),q(x,A,zg(x)-.12),.075,T,7);b.tube(q(x,A,zg(x)-.15),q(k,A,zb(k)+.05),.07,T,7)      # diagonals fall towards the middle
            for o in(-.8,.8):b.tube(q(7.7,A+o,zb(7.7)-.14),q(9.66,A+o,16.58),.018,T,5)
            b.box(*(lambda x:(x[0]-.09,x[0]+.09,x[1]-.09,x[1]+.09))(P(7.7,A)),zb(7.7)-.19,zb(7.7)-.11,'lha_grey')
    x,y,_=P(0,0);b.lathe([(0,15.80),(.26,15.82),(.28,15.88),(.28,16.20),(.17,16.24),(.17,17.62)],T,20,x,y)
    for dz in(.17,.27):                                                        # two conduits under the chord that runs north (photo 10)
        c=[q(x,.6,zb(x)-dz) for x in(.2,3.,6.,8.)]
        for u,v in zip(c,c[1:]):b.tube(u,v,.014,'lha_steel',5)
def draped_piano(b):
    """grand piano under wine-red velvet"""
    o=[(-.72,-.72),(-.3,-.76),(.2,-.76),(.72,-.72),(.75,-.3),(.74,.1),(.62,.42),(.35,.62),(.12,.85),(-.15,1.0),(-.45,1.02),(-.70,.85),(-.76,.4),(-.75,-.1)];o=[(x,y*.81) for x,y in o];N=len(o)*3;pts=[]
    for i in range(len(o)):
        a,c=V((*o[i],0)),V((*o[(i+1)%len(o)],0))
        for j in range(3):pts.append(a.lerp(c,j/3))
    def lv(z,k,w):return [(p.x*(k+w*math.sin(i*2.1)+w*.6*math.sin(i*.9+1)),p.y*(k+w*math.sin(i*2.1)+w*.6*math.sin(i*.9+1)),z+(.012*math.sin(i*1.7) if z<.9 and z>.1 else 0)) for i,p in enumerate(pts)]
    L=[lv(.02,1.10,.055),lv(.35,1.06,.04),lv(.72,1.02,.018),lv(.97,1.0,.004),lv(1.01,.95,.0)]
    for p,q in zip(L,L[1:]):
        for i in range(N):j=(i+1)%N;b.face([p[i],p[j],q[j],q[i]],VEL,None,True)
    b.fill(L[-1],VEL)
    for (x,y,h) in((.1,.1,.05),):b.box(x-.2,x+.2,y-.03,y+.03,1.01,1.012,'lha_blk','b');b.face([(x-.12,y+.02,1.012),(x+.12,y+.02,1.012),(x+.12,y+.09,1.20),(x-.12,y+.09,1.20)],'in_glass')
def middle(b):
    """glass square with the light well below, planter, carpet and the covered piano"""
    h=1.98;o=2.5
    with fr(b,45):
        n=48;C=[(3.6*math.sin(2*math.pi*i/n),3.6*math.cos(2*math.pi*i/n),0) for i in range(n)][::-1];b.fill(C,FLO,[[(-o,-o,0),(o,-o,0),(o,o,0),(-o,o,0)]])
        for s in range(4):
            with b.at(0,0,0,90*s):
                b.box(-o,o,-o,-o+.03,.0,.46,PAD,'bn');b.box(-o,o,-o,-o+.06,.46,.50,PAD,'b');b.box(-h,h,-h-.05,-h,.0,.46,PAD,'bs');b.box(-h-.05,h+.05,-h-.05,-h+.01,.46,.50,PAD,'b')
                for x in(-1.25,0,1.25):b.face([(x-.006,-o-.002,0),(x+.006,-o-.002,0),(x+.006,-o-.002,.46),(x-.006,-o-.002,.46)],'lha_dark')
                b.face([(-o+.06,-o+.06,.44),(o-.06,-o+.06,.44),(h+.05,-h-.05,.44),(-h-.05,-h-.05,.44)],'lha_under')
                b.box(-h,h,-h,-h+.07,-.05,.03,'lha_dsteel','bse')
                b.face([(-h,-h,-.28),(h,-h,-.28),(1.5,-1.5,-.62),(-1.5,-1.5,-.62)][::-1],'lha_well');b.face([(-h,-h,-.28),(h,-h,-.28),(h,-h,0),(-h,-h,0)][::-1],'lha_well')
                b.face([(-1.5,-1.5,-3.6),(1.5,-1.5,-3.6),(1.5,-1.5,-.62),(-1.5,-1.5,-.62)][::-1],'lha_grey')
                b.box(-.035,.035,-h+.07,-.02,-.10,.006,'lha_dsteel','nsb')
            with b.at(0,0,0,90*s+45):b.box(-.035,.035,-h*2**.5+.1,-.04,-.10,.007,'lha_ring','nsb')
        b.face([(-1.5,-1.5,-3.6),(1.5,-1.5,-3.6),(1.5,1.5,-3.6),(-1.5,1.5,-3.6)],TER);[b.box(-1.5,1.5,-1.45+.24*i,-1.41+.24*i,-.60,-.56,'lha_steel','ewb') for i in range(13)];b.face([(-h,-h,0),(h,-h,0),(h,h,0),(-h,h,0)],'in_glass')
        b.push(Matrix.Rotation(math.radians(-3),4,'Z'));b.box(-1.38,1.38,-1.38,1.38,.010,.022,CAR,'b');b.pop()
        with b.at(.10,.10,.022,312):draped_piano(b)
        with b.at(-1.2,1.2,0,45):b.lathe([(.12,.022),(.12,.035),(0,.04)],'lha_steel',14);b.tube((0,0,.03),(0,0,1.05),.01,'lha_steel',6);b.box(-.11,.11,-.012,.0,1.02,1.36,'lha_paper')
def ground(b):
    level1(b,3.6,FLO,0,True);level1(b,12.95,CEIL,CE,False,row=1.3)
    mg=lambda A:abs((A+15)%30-15)>1.6
    # ---- E glass 49-149 with cream blinds, SW glass 211.5-254, W glass 254-314
    rg=random.Random(5)
    for i in range(20):A=NA+5*i;bay(b,P(RG,A),P(RG,A+5),0,CE,blind=None if i in(4,9,17) else rg.choice((.85,.85,.95,1.1,.85)),strip=i in(4,9,17))
    for i in range(9):s=(WA-SB)/9;A=SB+s*i;bay(b,P(RG,A),P(RG,A+s),0,CE,blind=1.9 if i<3 else None)
    for i in range(8):A=WA+7.5*i;bay(b,P(RW,A),P(RW,A+7.5),0,CE)
    # ---- radial walls
    for i in range(4):r=[RG,19.6,17.7,15.7,RW+.12];bay(b,P(r[i],WA),P(r[i+1],WA),0,CE,strip=False)
    x,y,_=P(RW,WA);b.box(x-.11,x+.11,y-.11,y+.11,0,CE,'lha_sframe','bt')
    radw(b,SA,SY/math.cos(math.radians(31)),RG,0,CE,'lha_white',False);radw(b,SB,SY/math.cos(math.radians(31.5)),RG,0,CE,'lha_white',True);radw(b,NA,RG,RL,0,CE,'lha_white',False)
    # ---- entrance wall y=0, seen from the lobby (+y)
    X=[XC-RL,-3.0,-1.0,1.0,2.6,XC-RW-.12][::-1]
    for i in range(5):
        d=i==2;bay(b,(X[i],0),(X[i+1],0),0,CE,strip=not d,door=d)
    b.box(-.035,.035,.0,.09,0,2.42,'lha_sframe','sbt')
    for x in(-.12,.12):b.tube((x,.12,.85),(x,.12,1.45),.016,'lha_steel',8);[b.tube((x,.0,z),(x,.12,z),.01,'lha_steel',6) for z in(.92,1.38)]
    for x0,x1 in((-.93,-.05),(.05,.93)):b.box(x0,x1,.0,.05,0,.10,'lha_steel','sb')
    b.box(-1.1,1.1,.15,1.6,.0,.012,'lha_dark','b')                                   # door mat
    x,y,_=P(RW,314);b.box(x-.12,x+.10,.0,.22,0,CE,'lha_sframe','bts')
    # ---- lobby back wall with closed doors, glass door to the wing
    ring(b,[(RL,0),(RL,CE)],'lha_white',314,409,5)
    for A,w,n,g in((336,1.7,2,0),(4,1.,1,0),(29,2.0,2,1)):
        with fr(b,A):
            y=RL*math.cos(math.radians(2.6))-.09;b.box(-w/2-.09,w/2+.09,y,y+.12,0,2.36,'lha_sframe','nb')
            for i in range(n):
                x0,x1=-w/2+w*i/n,-w/2+w*(i+1)/n
                if g:b.face([(x0,y-.01,0),(x1,y-.01,0),(x1,y-.01,2.25),(x0,y-.01,2.25)],'lha_dark');b.box(x0,x0+.06,y-.04,y-.01,0,2.25,'lha_steel','nb');b.box(x1-.06,x1,y-.04,y-.01,0,2.25,'lha_steel','nb');b.box(x0+.06,x1-.06,y-.04,y-.01,2.17,2.25,'lha_steel','nwe');b.box(x0+.06,x1-.06,y-.04,y-.01,0,.1,'lha_steel','nweb')
                else:door(b,x0,x1,0,2.25,y-.012,i==0 and n==2)
    # ---- partition between lobby and atrium, opening 334-345
    for i in range(4):
        A=314+5*i;p,q=P(13.4,A),P(13.4,A+5);f=lambda r,A,z:P(r,A,z);b.face([f(13.38,A,.06),f(13.38,A+5,.06),f(13.38,A+5,1.05),f(13.38,A,1.05)],'lha_frost');b.face([f(13.41,A,.06),f(13.41,A+5,.06),f(13.41,A+5,1.05),f(13.41,A,1.05)][::-1],'lha_frost');b.face([f(13.38,A,1.05),f(13.38,A+5,1.05),f(13.41,A+5,1.05),f(13.41,A,1.05)],'lha_frost');b.face([f(13.395,A,1.05),f(13.395,A+5,1.05),f(13.395,A+5,2.85),f(13.395,A,2.85)],'in_glass')
        for z0,z1 in((.0,.06),(2.85,2.92)):
            b.face([f(13.36,A,z0),f(13.36,A+5,z0),f(13.36,A+5,z1),f(13.36,A,z1)],'lha_sframe');b.face([f(13.43,A,z0),f(13.43,A+5,z0),f(13.43,A+5,z1),f(13.43,A,z1)][::-1],'lha_sframe');b.face([f(13.36,A,z1),f(13.36,A+5,z1),f(13.43,A+5,z1),f(13.43,A,z1)],'lha_sframe')
            if z0>1:b.face([f(13.43,A,z0),f(13.43,A+5,z0),f(13.36,A+5,z0),f(13.36,A,z0)],'lha_sframe')
        for c in([A+5] if A+5!=330 else []):
            with fr(b,c):b.box(-.03,.03,13.35,13.44,0,2.92,'lha_sframe','b')
        ring(b,[(13.36,2.92),(13.36,CE)],'lha_white',A,A+5,5);ring(b,[(13.43,2.92),(13.43,CE)],'lha_white',A,A+5,5,flip=True)
    # ---- white wall at the north, column 0 stands in it
    with fr(b,0):b.box(-3.5,1.85,13.15,13.50,0,CE,'lha_white','bt');b.box(-3.5,1.85,13.135,13.15,0,.10,'lha_dark','nbwe')
    # ---- S service wall: doors, sign, washroom door, recesses
    with fr(b,180):
        x0,x1=-SY*math.tan(math.radians(31)),SY*math.tan(math.radians(31.5));y=SY;D=[(-8.0,-6.4,2),(-3.95,-2.35,2),(.42,1.38,0),(2.75,3.85,1)];rec=[(-5.35,-4.65),(5.0,5.7)]
        wall(b,x0,x1,0,CE,'lha_white',[rect(a,c,0,2.2) for a,c,n in D]+[rect(a,c,.35,1.95) for a,c in rec],y,.10)
        for a,c,n in D:
            casing(b,a,c,2.2,y,'lha_door')
            for i in range(n):door(b,a+(c-a)*i/n,a+(c-a)*(i+1)/n,0,2.2,y+.09,i==0)
        for a,c in rec:b.face([(a,y+.10,.35),(c,y+.10,.35),(c,y+.10,1.95),(a,y+.10,1.95)],'lha_redp');b.box(a+.06,c-.06,y+.07,y+.10,1.12,1.18,'lha_dsteel','n')
        b.box(-4.1,-1.55,y-.04,y,2.42,2.75,'lha_white','n');b.face([(-4.1,y-.042,2.42),(-1.55,y-.042,2.42),(-1.55,y-.042,2.75),(-4.1,y-.042,2.75)],'ins_lib_hs_atrium_band',[(0,0),(1,0),(1,1),(0,1)])
        b.box(-1.95,-1.35,y-.015,y,1.55,1.63,OAK,'n')
        # small lit room behind the open washroom door
        b.box(.1,1.7,y+.10,y+1.7,0,2.5,'lha_white','s');b.face([(.1,y+.1,0),(1.7,y+.1,0),(1.7,y+1.7,0),(.1,y+1.7,0)],'lha_grey')
        for a in(.18,.98):door(b,a,a+.66,0,2.05,y+1.68,a>.5,'lha_white');b.fill([(a+.33+.12*math.cos(-t*math.pi/8),y+1.672,1.5+.12*math.sin(t*math.pi/8)) for t in range(16)][::-1],'lha_scr')
        b.box(.5,1.3,y+.7,y+1.1,2.46,2.49,'lha_wash','t')
        for a,c in((x0,-8.05),(-6.35,-4.0),(-2.3,.37),(1.43,2.70),(3.9,x1)):b.box(a,c,y-.012,y,0,.10,'lha_dark','nbwe')
    # ---- ceiling: steel ring at the foot of the slats, grilles, lamps
    ring(b,[(12.95,CE-.02),(12.66,CE-.02)],'lha_dsteel');ring(b,[(12.95,CE),(12.95,CE-.02)],'lha_dsteel',flip=True)
    inside=lambda r,A:(r<RW-.3 or not WA<A<314) and not(SA-3<A<SB+3 and r*math.cos(math.radians(A-180))>SY-.3)
    for i in range(24):
        A=7.5+15*i
        if inside(16.6,A):grille(b,A,15.3,16.6,.62,CE-.004)
    for i in range(48):
        A=3.75+7.5*i
        for r in(13.35,14.7,17.4,20.):
            if (r>14 or not WA<A<314) and inside(r,A) and not(r==20. and i%2):lampdisc(b,r,A,CE-.006,.11)
def top(b):
    """4F: ring with rail, columns, ceiling panels"""
    z=3*J;ro=21.6;zc=16.3;p=poly24
    ring(b,[(11.25,z),(13,z),(16,z),(19,z),(ro,z)],TER,st=7.5)
    ring(b,[(R_(z)+.17,z+.07),(11.25,z+.07)],'lha_steel',st=7.5);ring(b,[(11.25,z),(11.25,z+.07)],'lha_steel',st=7.5,flip=True);ring(b,[(11.27,z+.004),(11.32,z+.004)],TAPE,st=7.5)
    ring(b,[(ro,zc),(17,zc),(p(11.95),zc)],CEIL,st=5);ring(b,[(p(11.95),zc),(p(11.95),zc+.10)],'lha_blk',st=5);ring(b,[(p(11.95),zc+.10),(p(11.15),zc+.10)],'lha_blk',st=5);ring(b,[(p(11.15),zc+.10),(p(11.15),zc)],'lha_blk',st=5,flip=True);ring(b,[(p(11.15),zc),(9.78,zc)],CEIL,st=5)
    for i in range(24):
        A=15.*i;grille(b,A+7.5,12.5,13.8,.62,zc-.004)
        with fr(b,A):b.face([(-.012,17,zc-.003),(.012,17,zc-.003),(.012,12.0,zc-.003),(-.012,12.0,zc-.003)],'lha_blk');b.face([(-.01,11.1,zc-.003),(.01,11.1,zc-.003),(.01,9.80,zc-.003),(-.01,9.80,zc-.003)],'lha_blk')
        with fr(b,A+7.5):b.face([(-.006,11.05,zc-.003),(.006,11.05,zc-.003),(.006,9.80,zc-.003),(-.006,9.80,zc-.003)],'lha_dsteel')
    for i in range(48):
        for r in(12.35,14.6,17.2,19.6):
            if r<18 or i%2:lampdisc(b,r,3.75+7.5*i,zc-.006,.125)
    # rail: posts every 7.5 degrees, two top rails
    n=48;rr=11.0
    for i in range(n):
        A=i*7.5;x,y,_=P(rr,A);b.tube((x,y,z+.07),(x,y,z+1.10),.022,'lha_steel',8);b.cyl(.05,z+.07,z+.085,'lha_steel',x,y,10)
    for h,r in((1.12,.026),(.98,.018)):ring(b,[(rr+r*math.cos(t*math.pi/5),z+h-r*math.sin(t*math.pi/5)) for t in range(11)],'lha_steel',st=3.75)
    windows(b,ro,z,zc,58,315,u=.5,zs=2.0)
def build():
    R=Room('lib_hs_atrium','文科图书馆中庭',spawn=(.9,1.9,0,55))
    b=B('slats');slats(b);R.add(b)
    b=B('edges')
    for k in(1,2,3):
        z=J*k;z0=z-1.10;ring(b,[(R_(z0)+.17,z0),(R_(z)+.17,z)],'lha_fascia');ring(b,[(R_(z-.05)+.155,z-.05),(R_(z+.05)+.155,z+.05)],'lha_joint')
        h=.90
        for r in(.135,):f=lambda d,e:(R_(z+h)+r+d,z+h+e);ring(b,[f(0,0),f(0,.028),f(.028,.028),f(.028,0),f(0,0)],'lha_steel',st=7.5,smooth=False)
    ring(b,[(12.66,CE-.02),(12.66,CE),(R_(CE)+.17,CE)],'lha_dsteel')
    for i in range(24):ring(b,[(R_(3.36)+.125,3.35),(R_(3.47)+.125,3.48)],'lha_dark',4.7+15*i,10.3+15*i,1.9)
    R.add(b)
    b=B('upper');upper(b,1);upper(b,2);R.add(b)
    b=B('ground');ground(b);middle(b)
    for i in range(12):
        A=30*i;column(b,A,RC,0,CE)
        for k in(1,2):column(b,A,RC,J*k,J*k+J-1.1)
        column(b,A,RC,3*J,16.3);
        if A!=180:column(b,A,18.6,3*J,16.3,.30)
    # single pieces: bust on its plinth, library model in a glass case, lobby counter
    with fr(b,4.6):
        with b.at(.05,12.62):
            b.box(-.52,.52,-.36,.36,0,.10,'lha_white','b');b.box(-.46,.46,-.30,.30,.10,1.02,'lha_white','bt');b.box(-.55,.55,-.39,.39,1.02,1.08,'lha_white');b.box(-.42,.42,-.27,.27,1.08,1.24,'lha_white','b')
            for s in(-1,1):
                x=s*.23;b.box(x-.17,x+.17,-.306,-.30,.25,.27,'lha_ring','n');b.box(x-.17,x+.17,-.306,-.30,.85,.87,'lha_ring','n');b.box(x-.17,x-.15,-.306,-.30,.27,.85,'lha_ring','ntb');b.box(x+.15,x+.17,-.306,-.30,.27,.85,'lha_ring','ntb')
            M='lha_bronze';b.lathe([(.17,1.24),(.20,1.30),(.155,1.40),(.085,1.45),(.075,1.52)],M,16)
            b.push(Matrix.Translation((0,-.01,1.65))@Matrix.Diagonal((.115,.14,.16,1)));b.ball(1,0,0,0,M,14);b.pop();b.push(Matrix.Translation((0,.035,1.71))@Matrix.Diagonal((.135,.14,.135,1)));b.ball(1,0,0,0,M,12);b.pop();b.box(-.018,.018,-.165,-.12,1.60,1.67,M);b.box(-.07,.07,-.135,-.08,1.52,1.56,M)
    with fr(b,349.5):
        with b.at(0,12.25,0,4):
            b.box(-.85,.85,-.40,.40,0,.40,'lha_door','bt');cloth(b,1.95,1.05,.72,.40,VEL,.008,12);b.box(-.82,.82,-.42,.42,.72,.735,'lha_yel','b');M=STO
            b.lathe([(.29,.735),(.36,1.0)],M,28,-.32,0);b.lathe([(.36,1.0),(.17,1.0)],M,28,-.32,0);b.lathe([(.17,1.0),(0,1.03)],'lha_scr',20,-.32,0);b.box(-.1,.70,.08,.36,.735,1.0,M,'b')
            for i in range(5):b.box(.02+i*.14,.09+i*.14,.075,.08,.80,.95,'lha_dark','n')
            glassbox(b,-.86,.86,-.45,.45,.735,1.25)
    with fr(b,349):
        with b.at(0,16.6):b.box(-1.5,1.5,-.35,.35,0,1.05,OAK,'b');b.box(-1.55,1.55,-.42,.38,1.05,1.09,'lha_white');b.box(-.5,-.05,.0,.06,1.12,1.42,'lha_blk');b.box(-.3,-.24,.02,.05,1.09,1.12,'lha_blk')
    R.add(b)
    b=B('top');top(b);skylight(b);R.add(b)
    # ------------------------------------------------ furniture
    S=['shelf1','shelf2','shelf3','shelf4','shelf5'];rg=random.Random(8);pat=[2,0,3,1,1,4,2,2,0,3,4,1,0,2,3,4,4,0,1,3,2,0,1,4,3,3,2,0,1,2]
    for i in range(30):A=6+12*i;R.put(S[pat[i]],*P(6.65,A),rot(A))
    out=[36,42,54,66,72,78,84,96,102,108,114,126,132,138,144,216,222,228,234,240,246]
    for i,A in enumerate(out):R.put('shelf5' if i%3==0 else S[(i*2+1)%5],*P(13.95 if A==240 else 13.75,A),rot(A))
    for A in(60,90,120):
        for s,rr in((-2.6,-70),(2.6,70)):R.put('rattan',*P(12.3 if A!=90 else 12.2,A+s),rot(A)+180+rr)
        R.put('rattable',*P(12.05,A),0)
    for i in range(20):                                                          # reading tables along the E glass
        A=NA+2.5+5*i
        if A in(51.5,):continue
        R.put('sqtable',*P(20.6,A),rot(A));R.put('dkchair',*P(20.6,A-2.0),rot(A)+90);R.put('dkchair',*P(20.6,A+2.0),rot(A)-90)
    for A in(218,226,234,242):R.put('sqtable',*P(20.6,A),rot(A));R.put('dkchair',*P(20.6,A-2.0),rot(A)+90);R.put('dkchair',*P(20.6,A+2.0),rot(A)-90)
    for A in(45,135,225,315):                                                    # round the planter: chair table chair, chair table chair on every side
        x0,y0,_=P(0,0);t=math.radians(A-A0);f=lambda u,v:(x0+u*math.cos(t)+v*math.sin(t),-u*math.sin(t)+v*math.cos(t),0)
        for c in(-1.28,1.22):
            R.put('rtable',*f(c,3.02),0);R.put('armchair',*f(c-.66,3.0+rg.uniform(-.05,.08)),rot(A)+90+rg.uniform(-4,20));R.put('armchair',*f(c+.66,3.0+rg.uniform(-.05,.08)),rot(A)-90-rg.uniform(-4,20))
        for k in range(9):u=-2.24+k*.56;R.put('pothos',*f(u,2.27)[:2],.47,rot(A)+rg.uniform(-6,6),rg.uniform(.92,1.08))
    for i,A in enumerate((257.7,265.2,276,286,295.1,305.8,313.3,327.2)):R.put(('exA','exB','exC')[i%3],*P(12.45,A),rot(A)+180*0+rg.uniform(-5,5))
    for A,r in((10.6,12.75),(30.9,21.2),(39,21.6),(17,21.6),(146.2,18.4),(324,21.6)):R.put('palm',*P(r,A),rg.uniform(0,360))
    for A,r in((188.6,14.35),(150.6,16.3),(20.5,16.9)):R.put('bush',*P(r,A),rg.uniform(0,360))
    for A,r in((44,13.0),(26,12.7),(212.5,16.5)):R.put('tree',*P(r,A),0)
    for x,A in((-6.0,0),(4.45,0),(-1.05,0)):
        t=math.radians(180-A0);R.put('kiosk',XC+x*math.cos(t)+14.35*math.sin(t),-x*math.sin(t)+14.35*math.cos(t),0,rot(180))
    for A,r in((177,13.2),(32.5,12.7),(253,14.4),(151.5,13.2)):R.put('bin',*P(r,A),0)
    for A,r in((255,12.9),):pass
    for A in(60,90,150,222,272,300,339.5,16):r=13.05 if A not in(222,339.5,16) else 14.2;R.put('exitsign',*P(r-(.6 if 254<A<314 else 0),A+3,CE-.32),rot(A+3))
    for r in(15.0,16.6,18.6):p=P(r,WA-.45);R.put('radiator',*p[:2],0,rot(WA)-90)
    for A in(321.5,326.6):p=P(13.34,A-.4);R.put('radiator',*p[:2],0,rot(A))
    for i in range(12):A=23+30*i;R.put('spot',*P(8.85,A,16.96),rot(A),1.35)      # every 30 degrees, 7 beside the truss (photo 11)
    for x in(-3.42,-1.88):R.put('sofa',x,.56,0,180)                              # red sofas behind the first two bays (outside photo)
    for A,r in((317.6,18.6),(326,14.6)):R.put('sqtable',*P(r,A),rot(A));R.put('dkchair',*P(r+.62,A),rot(A));R.put('dkchair',*P(r-.62,A),rot(A)+180)
    core=lambda A:145<A%360<215
    for k in(1,2):
        for i in range(36):
            A=5+10*i
            if not core(A):R.put('tallA' if i%2 else 'tallB',*P(16.9,A,J*k),rot(A));R.put('desk',*P(14.95,A,J*k),rot(A)+90)
    for i in range(48):
        A=3.75+7.5*i
        if not core(A):R.put('tallA' if i%4<2 else 'tallB',*P(16.4,A,3*J),rot(A))
    for i in range(12):A=-41+8.4*i;R.put('tallB' if i%2 else 'tallA',P(21.2,A,3*J)[0]-1.5*math.cos(math.radians(A-A0)),P(21.2,A,3*J)[1]+1.5*math.sin(math.radians(A-A0)),3*J,rot(A)-90)      # 4F north half: cases along the outer wall
    for A in(128,136,232):R.put('benchseat',*P(14.7,A,3*J),rot(A))
    for A in(60,150,215,300):R.put('exitsign',*P(14.2,A,16.3-.32),rot(A))
    for A in(171,191):R.put('bush',*P(15.9,A,3*J),30)
    # ------------------------------------------------ light
    L=lambda r,A,z,p,s=1.4,k=4400:R.lamp(P(r,A,z),p,(s,s),k,'area')
    for A in(18,42,62,85,108,132):L(17.4,A,CE-.06,250)
    for A in(222,243):L(17.4,A,CE-.06,250)
    for A,r in((322,17.8),(341,17.8),(0,18)):L(r,A,CE-.06,250)
    for A in(163,197):L(13.7,A,CE-.06,170)
    for A in(265,303):L(13.2,A,CE-.06,120,.9)
    for k in(1,2):
        for i in range(8):
            A=22.5+45*i;L(15.6 if not core(A) else 14.6,A,J*(k+1)-1.17,150,1.8)
    for i in range(12):A=15+30*i;L(14.0,A,16.22,200,1.3)
    for A in(30,80,120,240,290,340):L(18.8,A,16.22,170,1.2)
    for i in range(6):A=14+60*i;R.lamp(P(8.7,A,16.1),1500,.25,4300,'spot',tuple(V(P(3.5,A+180,0))-V(P(8.7,A,16.1))),angle=95)
    R.lamp((XC,0,-.35),50,(1.2,1.2),5000,'area')
    R.lamp(tuple(P(15.7,175.5,2.4)),12,(.5,.5),5000,'area')
    h=5.7;zz=16.98;c=[(XC-h,-h,zz),(XC-h,h,zz),(XC+h,h,zz),(XC+h,-h,zz)];R.window(c,.78)
    W=lambda r,a,e,z0,z1,s:R.window([P(r,a,z0),P(r,e,z0),P(r,e,z1),P(r,a,z1)],s)
    for i in range(5):W(20.95,NA+20*i,NA+20*i+20,.2,3.1,.22)
    for i in range(2):W(21.2,SB+21.2*i,SB+21.2*i+21.2,.2,3.1,.75)
    for i in range(4):W(13.55,WA+15*i,WA+15*i+15,.15,3.15,1.)
    R.window([(XC-RL,.2,.15),(XC-RW-.3,.2,.15),(XC-RW-.3,.2,3.15),(XC-RL,.2,3.15)],.8)
    for k,r in((1,20.3),(2,20.3),(3,21.4)):
        for a,e in((60,90),(105,140),(222,255),(270,310)):W(r-.6,a,e,J*k+.4,J*k+3.0,.28 if k==3 else .10)
    R.exit(-1.,1.,0,.6)
    # ------------------------------------------------ views
    p=lambda r,A,z:P(r,A,z)
    R.view('一层仰望',p(9.2,276,1.6),p(12,91,8.6),84)
    R.view('隔栅俯看',p(11.8,96.6,2*J+1.6),p(1.5,276,-.6),56)
    R.view('方井茶座',p(6.1,240,1.6),p(1.2,60,.55),62)
    R.view('格栅墙',p(12.2,204,1.6),p(12.6,82,7.0),80)
    R.view('四层环廊',p(14.8,316,3*J+1.6),p(9,137,3*J+1.45),64)
    R.view('门厅入口',(.9,1.9,1.6),p(9,341,1.75),62)
    return R
