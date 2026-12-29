"""老图书馆 普通阅览室 (第三阅览室), the long reading room of 1931 in the west wing, 2nd floor, as it is since November 2023.
Walk in along +y = west; x > 0 is the north side. Lengths along the room from the window pitch of the outside model (4.67 m), widths and heights from a camera fit of ref 03, 05, 20.
Y: door 0, windows 7.36+4.67k (4), pilaster 23.3-24.1, three free pillars, pilaster 40.4-41.2, windows 43.13+4.67k (5), end wall 64.1."""
from inkit import *
import random
P_='in_lib_old_reading_'
OAK,DK,FL,KB,VE,DN,BK,BD=[P_+n for n in('oak','dark','floor','kerb','velvet','dentil','books','bookd')]
kit.SIZE.update({OAK:1.2,DK:1.2,FL:1.28,KB:1.,VE:.9,DN:.24,BK:2.,BD:2.})
S_='ins_lib_old_reading_'
PLAIN.update(lor_wall=((.80,.785,.745),.8,0),lor_ceil=((.83,.82,.79),.85,0),lor_black=((.016,.014,.014),.3,0),lor_sash=((.020,.023,.030),.35,0),lor_glass=((.012,.21,.045),.10,0),lor_brass=((.27,.15,.052),.36,.75),lor_brassd=((.19,.105,.042),.42,.7),lor_bin=((.085,.088,.080),.45,.3),lor_rad=((.075,.040,.028),.42,.3),
  lor_white=((.75,.75,.74),.4,0),lor_grey=((.26,.27,.27),.5,.3),lor_red=((.36,.035,.03),.35,0),lor_frost=((.60,.63,.62),.5,0),lor_dark=((.006,.006,.006),.9,0),lor_ink=((.03,.03,.03),.5,0),lor_redd=((.17,.018,.016),.35,0),lor_note=((.45,.05,.04),.6,0))
EMIT.update(lor_tube=((1.,.97,.90),7.),lor_bulb=((1.,.80,.50),3.))
NG=9
for _i in range(NG):   # lit green glass, from the bulb outwards
    _t=_i/(NG-1);EMIT[f'lor_g{_i}']=((.56*(1-_t)**1.35+.09,.95-.53*_t,.012),.95-.21*_t)
H=6.8;L=64.1;ZC=6.55;ZB=5.7;ZX=5.27      # half width, length, ceiling, soffit of the beams, soffit of the long beams of the crossing
XP=6.4                                   # inner face of pilasters and pillars
PIT=4.67
WN=[7.36+PIT*k for k in range(4)];WF=[43.13+PIT*k for k in range(5)]
PN=[WN[0]-PIT/2-PIT*k for k in(0,)]+[w+PIT/2 for w in WN[:3]];PF=[w+PIT/2 for w in WF[:4]]
YA,YB=23.3,41.2                          # crossing with its pilasters
PIL=[27.4,32.3,37.2];BAY=[25.18,29.85,34.52];XS=10.6;XN=10.2;BY0,BY1=23.5,41.;ZS=.17;ZCB=5.68
BEAM=PN+[23.7,29.4,35.1,40.8]+PF;BW=.24
R0,RI,RG,SPR,SIL=1.5,1.33,1.135,3.65,.97 # casing outside, inside, glass; springing line; window board
def side(s):
    """frame of a side wall: u along the wall, -v into the room"""
    return Matrix(((0,-1,0,-H),(1,0,0,0),(0,0,1,0),(0,0,0,1))) if s<0 else Matrix(((0,1,0,H),(-1,0,0,0),(0,0,1,0),(0,0,0,1)))
# ================= parts of the walls =================
def half(r,z0=0,n=18):return [(r,z0)]+[(r*math.cos(math.pi*i/n),SPR+r*math.sin(math.pi*i/n)) for i in range(n+1)]+[(-r,z0)]
def ribbon(b,A,Bb,m,smooth=False):
    for i in range(len(A)-1):b.face([A[i],A[i+1],Bb[i+1],Bb[i]],m,None,smooth)
def win(b,u,z0=0,key=True,view=1):
    """arched window with black casing, splayed reveal and steel sash, centre u, wall plane v=0"""
    P3=lambda r,v,zz:[(u+x,v,z) for x,z in half(r,zz)]
    prof=[(R0,0),(R0,-.05),(1.46,-.085),(1.42,-.085),(1.40,-.05),(1.36,-.05),(RI,-.02),(RI,.02),(1.30,.03),(1.18,.36),(RG,.40),(RG,.46)]
    for (r,v),(q,w) in zip(prof,prof[1:]):ribbon(b,P3(r,v,z0),P3(q,w,z0),DK,abs(r-q)>.05)
    for s in(-1,1):   # panels of the reveal
        for a,c in((1.12,2.1),(2.2,3.5)):
            f=lambda d,z:(u+s*(1.30-.12*(d-.03)/.33-.012),d,z);b.face([f(.08,a),f(.31,a),f(.31,c),f(.08,c)][::-s],'lor_black')
    b.box(u-RI+.01,u+RI-.01,-.06,.45,SIL-.05,SIL,DK,'w' if 0 else '');b.box(u-RI,u+RI,.12,.14,z0,SIL-.05,DK,'tbnew');b.box(u-RI,u+RI,.10,.12,z0,z0+.14,DK,'bnew')
    b.face([(u-R0,0,z0),(u+R0,0,z0),(u+R0,.14,z0),(u-R0,.14,z0)],KB)
    if key:   # scrolled keystone, wider and further out at the top (ref 11)
        T=[(4.95,.082,.092),(5.03,.080,.105),(5.13,.084,.112),(5.21,.094,.135),(5.26,.104,.165),(5.295,.110,.180),(5.325,.106,.172),(5.335,.092,.150)];X=[(-1,-.09),(-1,-.012),(-.72,0),(-.40,-.012),(-.22,-.012),(-.14,.006),(.14,.006),(.22,-.012),(.40,-.012),(.72,0),(1,-.012),(1,-.09)]
        G=[[(u+w*q,min(0,-d-e) if e>-.05 else 0,z) for q,e in X] for z,w,d in T]
        for g,h in zip(G,G[1:]):
            for i in range(len(X)-1):b.face([g[i],g[i+1],h[i+1],h[i]],DK)
        b.face(G[-1],DK);b.face(G[0][::-1],DK)
    # what one sees outside: a painted bent card in a niche of its own; at night little light of the room falls on it
    v=.44;N=12;Q=[(u-1.36*math.cos(math.pi*i/N),v+.03+.95*math.sin(math.pi*i/N)) for i in range(N+1)];m=S_+f'view{view}';za,zb=SIL-.35,5.35
    for i in range(N):b.face([(*Q[i],za),(*Q[i+1],za),(*Q[i+1],zb),(*Q[i],zb)],m,[(i/N,0),((i+1)/N,0),((i+1)/N,1),(i/N,1)],True)
    b.face([(x,y,zb) for x,y in Q],'in_sky');b.face([(x,y,za) for x,y in Q][::-1],'lor_dark')
    top=lambda x:SPR+math.sqrt(max(0,RG*RG-x*x))
    zz=lambda y:SIL+(620-y)/141.
    bar=lambda x0,x1,a,c,d=.035:b.box(u+x0,u+x1,v-d,v+.04,a,c,'lor_sash','n')
    for x in(-.49,.49):bar(x-.045,x+.045,SIL,top(abs(x)+.045),.06)
    for x in(-.81,.81):bar(x-.012,x+.012,SIL,top(abs(x)))
    for x in(-.15,.15):bar(x-.012,x+.012,SIL,top(x))
    for y,h in((540,.03),(452,.045),(360,.05),(277,.03),(192,.03)):
        z=zz(y);w=math.sqrt(max(.1,RG*RG-max(0,z-SPR)**2))
        for s in(-1,1):bar(min(s*.53,s*w),max(s*.53,s*w),z-h/2,z+h/2,.045)
    for y,h in((540,.03),(452,.05),(360,.06),(332,.05),(283,.03),(222,.05),(192,.05)):bar(-.45,.45,zz(y)-h/2,zz(y)+h/2,.045)
    for x0,x1 in((-RG,-.53),(-.45,.45),(.53,RG)):bar(x0,x1,SIL,SIL+.05,.045)
def curtain(b,u,rs):
    """two dark red halves hung in the arch and tied to brass knobs"""
    n=rs.choice([8,9]);NS=n*5;ZT=1.95+rs.uniform(-.04,.04);ph=rs.uniform(0,6)
    for sd in(-1,1):
        rows=[]
        for j in range(17):
            row=[]
            for i in range(NS+1):
                s=i/NS;fo=math.sin(2*math.pi*n*s+ph+.5*math.sin(5*s+sd));a=math.pi*(1-s*.5);tx,tz=1.365*math.cos(a),SPR-.02+1.35*math.sin(a) if s>0 else SPR
                kx=-1.37+.20*s
                if j<=11:
                    t=(j/11)**1.05;z=tz+(ZT-tz)*t;x=tx+(kx-tx)*(t**(1.55+.5*s));am=(.016+.050*min(1,t*4)*(1-t**3*.75))*(1-.25*s);v=-.07-.05*s*math.sin(math.pi*min(1,t*1.1))+am*fo
                    if j<1:v+=.012*math.sin(2*math.pi*n*3*s)
                else:
                    t=(j-11)/5;zb=.86+.30*(s-.55)**2*(1 if s>.55 else 0)+.12*s;z=ZT+(zb-ZT)*t;x=kx-.02*t+(.02+.19*s)*t**.8;v=-.075+(.014+.040*min(1,t*2))*fo
                row.append((u-sd*x if sd>0 else u+x,v,z))
            rows.append(row)
        for j in range(16):
            for i in range(NS):
                q=[rows[j+1][i],rows[j+1][i+1],rows[j][i+1],rows[j][i]];uv=[((i+d)/NS*1.6,(16-j-e)*.2) for d,e in((0,1),(1,1),(1,0),(0,0))]
                b.face(q if sd<0 else q[::-1],VE,uv if sd<0 else uv[::-1],True)
        kx=-1.27*sd*-1 if sd>0 else -1.27;b.box(u+kx-.12,u+kx+.12,-.155,-.02,ZT-.05,ZT+.035,VE,'n')
        k=1.415*sd;b.ball(.032,u+k,-.135,ZT+.12,'lor_brass',8);b.tube((u+k,0,ZT+.12),(u+k,-.12,ZT+.12),.011,'lor_brass',6)
def case(b,u0,u1,nd,dep,rs,ends='we',cor=.075,zt=3.05,bk=None):
    """bookcase, wall plane v=0: panelled base, two tiers of glazed doors, cornice"""
    f=-dep;sk=lambda *q:''.join(c for c in 'we' if c not in ends)+''.join(q)
    b.box(u0-.03,u1+.03,f-.07,0,0,.10,DK,sk('b','n','t'));b.box(u0,u1,f-.05,0,.10,.93,DK,sk('b','n','t'));b.box(u0-.03,u1+.03,f-.09,0,.93,.98,DK,sk('n'))
    w=(u1-u0)/nd
    for i in range(nd):b.box(u0+i*w+.05,u0+(i+1)*w-.05,f-.058,f-.05,.20,.85,'lor_black','n');b.box(u0+i*w+.085,u0+(i+1)*w-.085,f-.064,f-.058,.24,.81,DK,'n')
    # carcass
    for e,x,s in(('w',u0,-1),('e',u1,1)):
        if e in ends:
            q=[(x,0,.98),(x,f,.98),(x,f,zt),(x,0,zt)];b.face(q if s<0 else q[::-1],DK)
            for a,c in((1.10,1.92),(2.04,zt-.12)):b.box(x if s>0 else x-.008,x+.008 if s>0 else x,f+.09,-.10,a,c,'lor_black','w' if s>0 else 'e')
    for a,c,d in((zt,zt+.06,.02),(zt+.06,zt+.15,cor*.5),(zt+.15,zt+.20,cor)):b.box(u0-(d if 'w' in ends else 0),u1+(d if 'e' in ends else 0),f-d,0,a,c,DK,sk('n'))
    # doors
    zm=2.0;T=[(.98,zm),(zm,zt)]
    for z0,z1 in T:
        ph=(z1-z0-.10)/3
        b.box(u0,u1,f,f+.03,z0,z0+.045,DK,'nwe');b.box(u0,u1,f,f+.03,z1-.045,z1,DK,'nwe')
        for i in range(nd+1):x=u0+i*w;b.box(max(u0,x-.045),min(u1,x+.045),f,f+.03,z0+.045,z1-.045,DK,'ntb')
        for k in(1,2):b.box(u0,u1,f+.004,f+.03,z0+.05+ph*k-.014,z0+.05+ph*k+.014,DK,'nwe')
        for k in range(3):
            r=rs.randrange(6);o=rs.random();za,zb=z0+.05+ph*k,z0+.05+ph*(k+1);b.face([(u0,f+.13,za),(u1,f+.13,za),(u1,f+.13,zb),(u0,f+.13,zb)],bk or BK,[(o,r/6),(o+(u1-u0)/2,r/6),(o+(u1-u0)/2,(r+.97)/6),(o,(r+.97)/6)])
            if k:b.box(u0,u1,f+.03,f+.13,za-.012,za+.012,DK,'nwe')
        for i in range(1,nd,2):
            for s in(-1,1):b.box(u0+i*w+s*.026-.011,u0+i*w+s*.026+.011,f-.022,f,(z0+z1)/2-.05,(z0+z1)/2+.05,'lor_ink','n')
    b.box(u1-.035 if 'e' in ends else u1-.02,u1-.005,f-.004,f,1.55,1.63,'lor_white','n') if ends=='we' else None
def screen(b,y0,y1,s):
    """low glazed oak-black cabinet between two pillars of the bay (ref 05, 18, 20); s side, front plane x=6.62"""
    b.push(side(s));u0,u1=(y0,y1) if s<0 else(-y1,-y0);f=-.12;d=.42
    b.box(u0,u1,f-.34,f+d,0,.92,DK,'b');b.box(u0-.0,u1+.0,f-.38,f+d,.92,.97,DK);b.box(u0,u1,f,f+d,.97,2.45,DK,'b')
    for a,c,e in((2.45,2.53,.03),(2.53,2.60,.08),(2.60,2.65,.13)):b.box(u0,u1+(e if s<0 else 0),f-e,f+d,a,c,DK)
    n=max(3,round((u1-u0)/.42));w=(u1-u0-.16)/n
    for i in range(n):
        x=u0+.08+i*w;b.box(x+.06,x+w-.06,f-.006,f,1.12,2.32,'lor_frost','n')
        for q in((x+.02,x+.06),(x+w-.06,x+w-.02)):b.box(q[0],q[1],f-.022,f,1.06,2.38,'lor_black','n')
        for q in((1.06,1.12),(2.32,2.38)):b.box(x+.06,x+w-.06,f-.022,f,q[0],q[1],'lor_black','n')
        b.box(x+.05,x+w-.05,f-.352,f-.34,.16,.82,'lor_black','n')
    b.pop()
def rect_ring(b,x0,x1,y0,y1,prof,m):
    """moulding round the inside of a rectangle, prof (out from the wall, z)"""
    b.sweep([(x0,y0),(x0,y1),(x1,y1),(x1,y0)],prof,m,closed=True)
CORN=[(0,6.16),(.03,6.16),(.03,6.21),(.055,6.225),(.055,6.245)];CORN2=[(.055,6.305),(.10,6.335),(.10,6.37),(.115,6.40),(.16,6.44),(.20,6.45),(.20,6.49),(.23,6.50),(.23,ZC)]
def cornice(b,x0,x1,y0,y1,dz=0):
    rect_ring(b,x0,x1,y0,y1,[(o,z+dz) for o,z in CORN],'lor_ceil');rect_ring(b,x0,x1,y0,y1,[(o,z+dz) for o,z in CORN2],'lor_ceil');o=.055;X0,X1,Y0,Y1=x0+o,x1-o,y0+o,y1-o
    for p,q in(((X0,Y0),(X0,Y1)),((X0,Y1),(X1,Y1)),((X1,Y1),(X1,Y0)),((X1,Y0),(X0,Y0))):
        l=math.dist(p,q)/.24;b.face([(*p,6.245+dz),(*q,6.245+dz),(*q,6.305+dz),(*p,6.305+dz)],DN,[(0,0),(l,0),(l,1),(0,1)])
def capital(b,x0,x1,y0,y1,sides='nsew'):
    """square moulded capital under the long beam"""
    for e,a,c in((.02,4.86,4.90),(.02,4.98,5.02),(.05,5.02,5.08),(.10,5.08,5.16),(.15,5.16,ZX)):b.box(x0-e*('w' in sides),x1+e*('e' in sides),y0-e*('s' in sides),y1+e*('n' in sides),a,c,'lor_wall','t')
# ================= furniture =================
def table():
    """4.3 x 1.3 m, long axis x, the end with the seal at -x"""
    b=B('table');X,Y=2.15,.65;b.box(-X,X,-Y,Y,.715,.76,OAK,'b');b.box(-X+.02,X-.02,-Y+.02,Y-.02,.68,.715,OAK,'t');b.box(-X+.42,X-.42,-.42,.42,.60,.68,OAK,'t')
    out=[(-.54,0),(.54,0),(.54,.10),(.50,.13),(.43,.15),(.41,.20),(.41,.50),(.435,.53),(.435,.60),(.54,.66),(.54,.68),(-.54,.68),(-.54,.66),(-.435,.60),(-.435,.53),(-.41,.50),(-.41,.20),(-.43,.15),(-.50,.13),(-.54,.10)]
    pan=[(-.31,.17),(.31,.17),(.31,.62),(-.31,.62)]
    for s in(-1,1):
        x=s*(X-.36);d=.07;P=lambda q,v:[(x+v,y,z) for y,z in q]
        for k in(-1,1):
            f,i=P(out,k*d),P(pan,k*d);b.fill(f if k>0 else f[::-1],OAK,[i]);r=P(pan,k*(d-.02));b.face(r if k>0 else r[::-1],OAK)
            for a in range(4):q=[i[a],i[(a+1)%4],r[(a+1)%4],r[a]];b.face(q[::-1] if k<0 else q,OAK)
        for a in range(len(out)):q=[(x-d,*out[a]),(x+d,*out[a]),(x+d,*out[(a+1)%len(out)]),(x-d,*out[(a+1)%len(out)])];b.face(q[::-1],OAK)
        b.box(x-.10,x+.10,-.60,.60,0,.05,OAK,'b')
        b.box(min(x,x-s*.45),max(x,x-s*.45),-.07,.07,.52,.60,OAK,'t')
    x=-(X-.36)-.052;b.face([(x,.105,.19),(x,-.105,.19),(x,-.105,.60),(x,.105,.60)],S_+'seal',[(0,0),(1,0),(1,1),(0,1)])
    b.box(-X+.4,X-.4,-.035,.035,.24,.34,OAK);return b.build()
def chair():
    """oak barrel chair, back towards -y"""
    b=B('chair')
    seat=[(.235*math.cos(math.radians(a)),.225*math.sin(math.radians(a))) for a in range(180,361,30)]+[(.24,.20),(-.24,.20)];b.prism(seat,.41,.45,OAK,True,True)
    NR=18
    def rail(i):   # along the bent rail: the two ends are the front ends of the arms
        a=-1+2*i/NR;c=abs(a);t=math.radians(-90+a*118);e=max(0,1-(c/.70)**2.2);x=.268*math.cos(t);y=.262*math.sin(t)-.005+(.06*(c-.8)/.2 if c>.8 else 0);w=.012+.018*max(0,min(1,(c-.45)/.4))
        z0=.665+.065*e;z1=.70+.155*min(1,e*1.35);l=math.hypot(x,y);return[(x*(1+o/l),y*(1+o/l),z) for o,z in((-w,z0),(w,z0),(w+.006*e,z1),(-w+.006*e,z1))]
    S=[rail(i) for i in range(NR+1)]
    for i,(p,q) in enumerate(zip(S,S[1:])):   # grain follows the bend
        for k in range(4):u0,u1=i*.047/1.2,(i+1)*.047/1.2;v0,v1=(p[0][2]/1.2,p[3][2]/1.2) if k==3 else (p[1][2]/1.2,p[2][2]/1.2) if k==1 else (0,.03);b.face([p[k],q[k],q[(k+1)%4],p[(k+1)%4]],OAK,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)] if k!=3 else [(u0,v1),(u1,v1),(u1,v0),(u0,v0)],k%2==1)
    b.face(S[0][::-1],OAK);b.face(S[-1],OAK)
    def stick(p,q,wx,wy):
        A=[(p[0]+a*wx,p[1]+c*wy,p[2]) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))];C_=[(q[0]+a*wx,q[1]+c*wy,q[2]) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in range(4):b.face([A[k],A[(k+1)%4],C_[(k+1)%4],C_[k]],OAK)
    for i in range(7):t=math.radians(-90+(i-3)*14);m=(.215*math.cos(t),.208*math.sin(t),.58);stick((.205*math.cos(t),.195*math.sin(t),.45),m,.0115,.007);stick(m,(.268*math.cos(t),.262*math.sin(t)-.005,.73),.0115,.007)
    for s in(-1,1):
        stick((s*.215,.185,0),(s*.20,.165,.41),.018,.018);stick((s*.225,-.245,0),(s*.185,-.15,.43),.019,.019);stick((s*.185,-.15,.43),(s*.195,-.19,.735),.019,.014);stick((s*.235,.05,.43),(s*.262,.075,.675),.014,.022)
        b.box(s*.21-.009,s*.21+.009,-.19,.17,.17,.20,OAK)
    b.box(-.20,.20,-.012,.012,.172,.198,OAK)
    for i in range(6,12):   # engraved line, follows the bend
        p,q=S[i],S[i+1];f=lambda P,u:tuple(P[1][n]+(P[2][n]-P[1][n])*u+(0,-.003,0)[n] for n in range(3));u0,u1=(i-6)/6,(i-5)/6;b.face([f(p,.28),f(q,.28),f(q,.72),f(p,.72)],S_+'gift',[(u0,0),(u1,0),(u1,1),(u0,1)])
    return b.build()
def lamp():
    return _lamp(True)
def lampoff():
    return _lamp(False)
def _lamp(lit):
    """brass foot, two green glass shades back to back, long axis x, .48 m high"""
    b=B('lamp');b.lathe([(.104,0),(.104,.013),(.094,.018)],'lor_brass',8,a0=22.5,a1=382.5,smooth=False);b.lathe([(.094,.018),(.082,.036),(.058,.044)],'lor_brass',36,flute=(18,.10));b.lathe([(.058,.044),(.050,.052),(.030,.062),(.018,.082),(.0115,.09)],'lor_brass',10);b.lathe([(.0115,.09),(.0115,.365)],'lor_brassd',8);b.lathe([(.0115,.365),(.026,.385),(.032,.402),(.012,.414),(.018,.432),(.008,.452),(0,.47)],'lor_brass',10)
    for s in(-1,1):
        for x in(-1,1):b.tube((x*.02,0,.396),(x*.150,s*.03,.386),.005,'lor_brass',4);b.tube((x*.150,s*.03,.386),(x*.150,s*.112,.380),.005,'lor_brass',4)
        b.tube((-.162,s*.112,.380),(.162,s*.112,.380),.007,'lor_brass',5)
        N,M=14,8;G=[]
        for i in range(N+1):
            a=-math.pi/2+math.pi*i/N;x=.138*math.copysign(abs(math.sin(a))**.62,math.sin(a));k=.16+.84*abs(math.cos(a))**.42 if 0<i<N else .16;row=[]
            for j in range(M+1):
                h=math.radians(4+168*j/M);row.append((x,s*(.108-.080*math.cos(h)*(.80+.20*k)),.372-.018*j/M+.092*max(0,math.sin(h))**.85*k))
            G.append(row)
        for i in range(N):
            for j in range(M):
                q=[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]];d=max(abs(i+.5-N/2)/(N/2),abs(j+.5-M/2)/(M/2)*.9);b.face(q if s>0 else q[::-1],f'lor_g{min(NG-1,int(d*NG*1.03))}' if lit else 'lor_glass',None,True)
        for i,o in((0,1),(N,0)):q=G[i][:];b.fill(q if (s>0)==bool(o) else q[::-1],f'lor_g{NG-1}' if lit else 'lor_glass')
        z=.374;q=[(-.118,s*.042,z),(.118,s*.042,z),(.118,s*.180,z-.015),(-.118,s*.180,z-.015)];b.face(q[::-1] if s>0 else q,'lor_bulb' if lit else 'lor_white')
        b.tube((.10,s*.16,.36),(.10,s*.16,.20),.0022,'lor_brass',3);b.box(.095,.105,s*.16-.005,s*.16+.005,.185,.20,'lor_brass')
    return b.build()
def radiator():
    """cast iron, 1.05 m, stands before v=0 (back at y=0, front -y)"""
    b=B('rad');n=17
    for i in range(n):
        x=-.51+i*1.02/(n-1)
        for y0,y1 in((-.20,-.125),(-.085,-.01)):b.box(x-.02,x+.02,y0,y1,.12,.80,'lor_rad','tb')
        b.xz([(x-.02,.78),(x+.02,.78),(x+.02,.83),(x+.012,.848),(x-.012,.848),(x-.02,.83)],-.205,-.005,'lor_rad');b.box(x-.02,x+.02,-.205,-.005,.09,.14,'lor_rad')
    for z in(.15,.79):b.tube((-.55,-.105,z),(.57,-.105,z),.022,'lor_rad',6)
    for x in(-.47,.47):b.box(x-.02,x+.02,-.19,-.02,0,.10,'lor_rad','b')
    return b.build()
def bin_():
    b=B('bin');b.lathe([(.105,0),(.137,.335)],'lor_bin',32,flute=(32,.03));b.lathe([(.139,.335),(.146,.342),(.146,.362),(.134,.362),(.103,.03),(0,.03)],'lor_bin',20);return b.build()
def camera():
    """white camera on a bracket, wall at y=0, looks along +x"""
    b=B('cam');b.box(-.045,.045,-.03,0,-.05,.05,'lor_white','n');b.tube((0,0,0),(0,-.12,-.01),.012,'lor_white',6);b.push(Matrix.Translation((0,-.14,-.03))@Matrix.Rotation(math.radians(14),4,'Y'));b.box(-.10,.16,-.04,.04,-.035,.045,'lor_white','e');b.box(.158,.16,-.036,.036,-.03,.04,'lor_ink');b.pop();return b.build()
def hung(seed):
    """pair of curtains as furniture; its origin (where the light is sampled) stands .45 m in front of the wall, behind the daylight lamp"""
    def f():
        b=B(f'curtain{seed}');b.push(Matrix.Translation((0,.45,0)));curtain(b,0,random.Random(seed));b.pop();return b.build()
    return f
def stood(seed):
    """bookcase between two windows, origin .95 m in front of the wall for the same reason"""
    def f():
        b=B(f'case{seed}');b.push(Matrix.Translation((0,.95,0)));case(b,-1.02,1.02,4,.58,random.Random(seed));b.pop();return b.build()
    return f
ITEMS=dict(curtaina=hung(1),curtainb=hung(2),casea=stood(4),caseb=stood(5),table=table,chair=chair,lamp=lamp,lampoff=lampoff,radiator=radiator,bin=bin_,camera=camera)
TY=[3.0+2.84*k for k in range(21)]       # rows of tables
AX=1.1                                    # half width of the middle aisle
VK=.40                                    # daylight on what is seen through the windows
def build():
    R=Room('lib_old_reading','老图书馆阅览室',spawn=(0,1.45,0,0));rs=random.Random(1931)
    b=B('shell');b2=B('spots')
    # ---- floors
    b.face([(-H,0,0),(H,0,0),(H,YA,0),(-H,YA,0)],FL);b.face([(-6.95,YA,0),(6.95,YA,0),(6.95,YB,0),(-6.95,YB,0)],FL);b.face([(-H,YB,0),(H,YB,0),(H,L,0),(-H,L,0)],FL)
    b.box(-XS,-6.95,BY0,BY1,0,ZS,KB,'bwsn');b.box(6.95,XN,BY0,BY1,-.3,-ZS,KB,'bwesn');b.face([(6.95,BY1,-ZS),(6.95,BY0,-ZS),(6.95,BY0,0),(6.95,BY1,0)][::-1],KB)
    # ---- long walls
    for s in(-1,1):
        b.push(side(s));U=lambda y:s*-y
        for a,c,W in((0,YA,WN),(YB,L,WF)):
            u0,u1=sorted((U(a),U(c)));b.fill([(x,0,z) for x,z in rect(u0,u1,0,ZC)],'lor_wall',[[(x,0,z) for x,z in arch(U(w)-R0,U(w)+R0,0.0001,SPR,18)] for w in W])
            for w in W:win(b,U(w),view=(3,2,3,1,2,3,1)[(round(w)+(2 if s>0 else 0))%7]);R.put('curtain'+'ab'[(round(w)+(s>0))%2],s*(H-.45),w,0,90 if s<0 else -90)
        for p in PN+PF:
            u=U(p);b.box(u-.27,u+.27,-(H-XP),0,0,ZB,'lor_wall','nbt')
            if p!=PN[0]:R.put('case'+'ab'[(round(p)+(s>0))%2],s*(H-.95),p,0,90 if s<0 else -90)
        for a,c in((0,WN[0]-R0),):   # plain wall by the door
            for x,y in((a,PN[0]-.27),(PN[0]+.27,c)):q=sorted((U(x),U(y)));b.box(q[0],q[1],-.02,0,0,.16,KB,'nb')
        b.pop()
        for w in WN+WF:
            for d in(-.56,.56):R.put('radiator',s*(H-.0),w+d,0,90 if s<0 else -90)
    # ---- pillars, pilasters and long beams of the crossing
    for s in(-1,1):
        q=lambda a,c:(min(s*a,s*c),max(s*a,s*c));o='e' if s<0 else 'w'
        for y0,y1,sd in((YA,YA+.8,'s'),(YB-.8,YB,'n')):
            b.box(*q(XP,7.1),y0,y1,-ZS if s>0 else 0,ZX,'lor_wall','b'+('t'));capital(b,*q(XP,H),y0,y1,'ns'+o)
        for y in PIL:
            b.box(*q(XP,XP+.6),y-.3,y+.3,-ZS if s>0 else 0,ZX,'lor_wall','bt');capital(b,*q(XP,XP+.6),y-.3,y+.3)
            b.box(*q(XP-.014,XP+.614),y-.314,y+.314,-ZS if s>0 else 0,.13,KB,'b')
        b.box(*q(6.12,7.12),YA-.06,YB+.06,ZX,5.95,'lor_wall','')
        b.face([(s*H,YA,5.95),(s*H,YB,5.95),(s*H,YB,ZC),(s*H,YA,ZC)][::-s],'lor_wall')
        # side bays
        X=XS if s<0 else XN;zf=ZS if s<0 else -ZS
        for y,n in((BY0,1),(BY1,-1)):
            f=[(s*7.1,y,zf),(s*X,y,zf),(s*X,y,ZCB),(s*7.1,y,ZCB)];b.face(f if (s>0)==(n<0) else f[::-1],'lor_wall')
        f=[(s*7.12,BY0,ZCB),(s*X,BY0,ZCB),(s*X,BY1,ZCB),(s*7.12,BY1,ZCB)];b.face(f if s<0 else f[::-1],'lor_ceil');b.face([(s*7.12,BY0,ZB),(s*7.12,BY1,ZB),(s*7.12,BY1,ZCB),(s*7.12,BY0,ZCB)][::-s],'lor_wall')
        cornice(b,*q(7.12,X),BY0,BY1,ZCB-ZC)
        for y in PIL:b.box(*q(7.12,X),y-.2,y+.2,ZCB-.45,ZCB,'lor_wall','tew')
    # south bay: three windows, platform one step up, glazed cabinets between the pillars, dark partition with a door
    b.push(Matrix.Translation((-(XS-H),0,0))@side(-1));b.fill([(x,0,z) for x,z in rect(BY0,BY1,ZS,ZCB)],'lor_wall',[[(x,0,z) for x,z in arch(w-R0,w+R0,ZS+.0001,SPR,18)] for w in BAY])
    for w,q in zip(BAY,(3,1,2)):win(b,w,ZS,view=q)
    for a,c in((BAY[0]+R0,BAY[1]-R0),(BAY[1]+R0,BAY[2]-R0),(BAY[2]+R0,BY1)):b.box(a,c,-.02,0,ZS,ZS+.16,KB,'nb')
    b.tube((26.72,-.06,.95),(28.33,-.06,.95),.02,'lor_ink',6);b.box(27.0,27.35,-.09,-.0,2.0,2.22,'lor_grey','n');b.box(26.90,26.98,-.05,0,2.85,2.97,'lor_red','n');b.tube((26.94,-.012,2.2),(26.94,-.012,5.0),.009,'lor_white',5)
    b.face([(27.0,-.012,1.25),(27.6,-.012,1.25),(27.6,-.012,1.47),(27.0,-.012,1.47)],S_+'exit',[(0,0),(1,0),(1,1),(0,1)]);b.pop()
    for w in BAY:
        for d in(-.56,.56):R.put('radiator',-XS,w+d,ZS,90)
    screen(b,YA+.8,26.6,-1);screen(b,32.6,36.9,-1)
    # partition from the second pillar to the outer wall with a half glazed door standing open
    y=32.22;b.box(-9.0,-7.0,y,y+.06,ZS,2.6,DK,'b');b.box(-XS+.02,-9.95,y,y+.06,ZS,2.6,DK,'bw');b.box(-9.95,-9.0,y,y+.06,2.35,2.6,DK);b.box(-XS+.02,-7.0,y-.05,y+.11,2.6,2.68,DK,'w');b.box(-9.95,-9.0,y+1.2,y+1.22,ZS,2.35,'lor_dark','bewt')
    for x0,x1 in((-8.9,-8.0),(-7.95,-7.1)):b.box(x0+.08,x1-.08,y-.012,y,ZS+.15,2.45,'lor_black','n')
    b.push(Matrix.Translation((-9.0,y,ZS))@Matrix.Rotation(math.radians(-90),4,'Z'));b.box(0,.92,0,.045,.02,2.15,DK);
    for v,sg in((-.004,'n'),(.045,'s')):b.box(.14,.78,v,v+.004,.98,2.0,'lor_frost',sg);b.box(.14,.78,v,v+.004,.18,.80,'lor_black',sg)
    b.ball(.03,.85,-.05,1.0,'lor_brass',8);b.ball(.03,.85,.09,1.0,'lor_brass',8);b.pop()
    # north bay: gallery one step down behind the iron railing, white wall with a red double door
    x=XN;b.face([(x,BY0,-ZS),(x,BY1,-ZS),(x,BY1,ZCB),(x,BY0,ZCB)][::-1],'lor_wall');dy=29.85
    b.box(x-.02,x,BY0,dy-1.15,-ZS,0,KB,'be');b.box(x-.02,x,dy+1.15,BY1,-ZS,0,KB,'be')
    for y0,y1 in((dy-1.15,dy-1.0),(dy+1.0,dy+1.15)):b.box(x-.08,x,y0,y1,-ZS,2.85,DK,'be')
    b.box(x-.08,x,dy-1.0,dy+1.0,2.2,2.32,DK,'e');b.box(x-.08,x,dy-1.15,dy+1.15,2.85,2.98,DK,'e');b.box(x-.03,x,dy-1.0,dy+1.0,2.32,2.85,'lor_frost','etbns')
    for y0,y1 in((dy-1.0,dy-.005),(dy+.005,dy+1.0)):
        b.box(x-.045,x,y0,y1,-ZS+.01,2.2,'lor_red','e')
        for a,c in((.12,.78),(.92,1.95)):b.box(x-.055,x-.045,y0+.14,y1-.14,a,c,'lor_red','e');b.box(x-.049,x-.045,y0+.10,y1-.10,a-.04,c+.04,'lor_redd','e')
    for y in(dy-.10,dy+.10):b.box(x-.10,x-.085,y-.012,y+.012,.95,1.25,'lor_brass');b.box(x-.085,x-.055,y-.01,y+.01,.97,1.0,'lor_brass');b.box(x-.085,x-.055,y-.01,y+.01,1.2,1.23,'lor_brass')
    b.box(x-.015,x,33.6,34.5,1.05,1.65,'lor_note','e')
    for y0,y1 in((YA+.8,PIL[0]-.3),(PIL[1]+.3,PIL[2]-.3),(PIL[2]+.3,YB-.8)):
        X=7.02
        for z in(.06,.98):b.box(X-.02,X+.02,y0,y1,z,z+.03,'lor_ink')
        n=round((y1-y0)/.22);w=(y1-y0)/n
        for i in range(n):
            c=y0+(i+.5)*w
            for d in(-.062,.050):b.box(X-.008,X+.008,c+d,c+d+.012,.12,.92,'lor_ink','tb')
            for z in(.12,.908):b.box(X-.008,X+.008,c-.05,c+.05,z,z+.012,'lor_ink')
            if i:b.push(Matrix.Translation((X-.02,c-w/2,.45))@Matrix.Rotation(math.pi/2,4,'Y'));b.cyl(.036,0,.04,'lor_brassd',seg=10);b.pop()
    # ---- wall with the door
    D0,D1,DT=1.05,2.45,3.10
    b.fill([(H,0,0),(-H,0,0),(-H,0,ZC),(H,0,ZC)],'lor_wall',[[(D0+.18,0,.0001),(-D0-.18,0,.0001),(-D0-.18,0,DT+.18),(D0+.18,0,DT+.18)]])
    b.push(Matrix.Rotation(math.pi,4,'Z'))
    for x0,x1 in((-D0-.18,-D0),(D0,D0+.18)):b.box(x0,x1,-.05,.12,0,DT+.18,DK,'b')
    b.box(-D0,D0,-.05,.12,DT,DT+.18,DK,'we');b.box(-D0-.26,D0+.26,-.10,0,DT+.18,DT+.28,DK,'n');b.box(-D0,D0,-.03,.12,D1,D1+.12,DK,'we')
    b.box(-D0,D0,.05,.07,D1+.12,DT,'lor_frost','nwetb')
    for x in(-.38,.38):b.box(x-.03,x+.03,-.01,.07,D1+.12,DT,DK,'ntb')
    for s in(-1,1):
        x0,x1=(-D0,-.004) if s<0 else(.004,D0);b.box(x0,x1,.02,.07,.01,D1,DK,'n')
        b.box(x0+.15,x1-.15,.014,.02,1.10,2.28,'lor_frost','n')
        for q in((x0+.11,x0+.15,1.06,2.32),(x1-.15,x1-.11,1.06,2.32),(x0+.15,x1-.15,1.06,1.10),(x0+.15,x1-.15,2.28,2.32)):b.box(*q[:2],.004,.02,*q[2:],DK,'n')
        b.box(x0+.12,x1-.12,.012,.02,.22,.92,'lor_black','n');b.box(x0+.17,x1-.17,.006,.012,.27,.87,DK,'n');b.ball(.032,s*.075,-.04,1.02,'lor_brass',10);b.tube((s*.075,.02,1.02),(s*.075,-.03,1.02),.012,'lor_brass',6)
    for x0,x1 in((-H,-D0-.18),(D0+.18,H)):b.box(x0,x1,-.02,0,0,.16,KB,'nb')
    b.face([(-1.9,-.012,2.2),(-1.4,-.012,2.2),(-1.4,-.012,2.4),(-1.9,-.012,2.4)],S_+'exit',[(0,0),(1,0),(1,1),(0,1)]);b.box(1.45,1.62,-.012,0,1.25,1.45,'lor_white','n');b.pop()
    # ---- end wall: glazed cases over the full width, one window
    b.push(Matrix.Translation((0,L,0)));b.fill([(x,0,z) for x,z in rect(-H,H,0,ZC)],'lor_wall',[[(x,0,z) for x,z in arch(-R0,R0,.0001,SPR,18)]]);win(b,0,view=3);R.put('curtaina',0,L-.45,0,0)
    case(b,-H,-R0-.02,10,.40,rs,'e',bk=BD);case(b,R0+.02,H,10,.40,rs,'w',bk=BD);b.pop()
    for d in(-.56,.56):R.put('radiator',d,L,0,0)
    # ---- ceiling: panels between the beams
    E_=[0]+BEAM+[L]
    for i in range(len(E_)-1):
        y0=E_[i]+(BW if i else 0);y1=E_[i+1]-(BW if i<len(E_)-2 else 0);b.face([(-H,y0,ZC),(-H,y1,ZC),(H,y1,ZC),(H,y0,ZC)],'lor_ceil');cornice(b,-H,H,y0,y1);c=(y0+y1)/2;q=min(1.0,(y1-y0)/2-.6)
        for x in(-5.45,-2.75,2.75,5.45):
            b.box(x-.71,x+.71,c+q-.12,c+q+.12,ZC-.03,ZC,'lor_white','t');b.box(x-.67,x+.67,c+q-.085,c+q+.085,ZC-.034,ZC-.03,'lor_tube','t')
        R.lamp((0,c+q,ZC-.06),185,(12.4,.2),6300,'area')
        if i in(1,3,6,9,11):
            b.box(-.48,.48,c-.75,c-.27+.48,ZC-.04,ZC,'lor_white','t');b.box(-.30,.30,c-.57,c+.03,ZC-.045,ZC-.04,'lor_grey','t')
            for k in range(5):b.box(-.30,.30,c-.53+k*.11,c-.49+k*.11,ZC-.055,ZC-.045,'lor_white','t')
        for x in(-1.75,1.75):b.box(x-.17,x+.17,c-.40,c-.06,ZC-.02,ZC,'lor_white','t');b.box(x-.12,x+.12,c-.35,c-.11,ZC-.024,ZC-.02,'lor_grey','t')
        for x in(-3.4,3.4):b.lathe([(.0,ZC-.05),(.045,ZC-.045),(.055,ZC-.0)],'lor_white',10,x,c-.3)
    for y in BEAM:
        w=6.12 if YA<y<YB else H;b.box(-H,H,y-BW,y+BW,ZB,ZC,'lor_ceil','twe')
    b.tube((0,21.2,3.75),(0,21.2,ZC),.013,'lor_white',6);b.cyl(.028,3.62,3.80,'lor_ink',0,21.2,10)
    # ---- small things
    for s in(-1,1):
        for y in(PIL[0],PIL[1]):   # no smoking, on the aisle face of the pillars
            x=s*(XP-.006);f=[(x,y+.15,1.72),(x,y-.15,1.72),(x,y-.15,1.87),(x,y+.15,1.87)];b.face(f if s>0 else [(x,y-.15,1.72),(x,y+.15,1.72),(x,y+.15,1.87),(x,y-.15,1.87)],S_+'smoke',[(0,0),(1,0),(1,1),(0,1)])
        x0,x1=sorted((s*(XP+.07),s*(H-.03)));b.box(x0,x1,YA-.012,YA,.95,1.95,'lor_ceil','n')
        for y,r in((YA+.25,1),(YB-.25,1),(PF[1]+.0,1)):R.put('camera',s*XP,y,3.55 if y<30 else 3.7,90 if s<0 else -90)
        x0,x1=sorted((s*(XP-.012),s*XP))
    b.box(-XP,-XP+.24,40.45,41.1,1.05,2.05,'lor_red','w');b.box(-XP+.24,-XP+.244,40.53,41.02,1.13,1.97,'lor_ink','w');b.face([(-XP+.247,40.53,1.13),(-XP+.247,41.02,1.13),(-XP+.247,41.02,1.97),(-XP+.247,40.53,1.97)],'in_glass')
    for x,y in((-XP+.02,YA-.35),(XP-.02,YA-.35)):b.box(x-.10,x+.10,y-.12,y+.12,0,.60,'lor_red','b');b.box(x-.08,x+.08,y-.125,y-.12,.12,.5,'lor_white','n')
    R.add(b)
    # ---- furniture
    for j,y in enumerate(TY):
        for s in(-1,1):
            cx=s*(AX+2.15);R.put('table',cx,y,0,0 if s>0 else 180)
            for k in range(4):
                x=cx+(k-1.5)*1.03;R.put('lamp' if rs.random()<.6 else 'lampoff',x,y,.76,rs.uniform(-4,4),1.04)
                for d in(-1,1):R.put('chair',x+rs.uniform(-.04,.04),y+d*(.72+rs.choice([0,0,.03,.10])),0,(0 if d<0 else 180)+rs.uniform(-7,7))
            if j%3==(2 if s<0 else 1):R.put('bin',s*(AX+.10),y-.86,0,0)
        R.lamp((0,y,1.13),8,(9.6,.5),3000,'area')
    # ---- daylight
    for s in(-1,1):
        for w in WN+WF:
            x=s*(H-.62);f=[(x,w-1.05,SIL+.05),(x,w+1.05,SIL+.05),(x,w+1.05,4.45),(x,w-1.05,4.45)];f=f if s<0 else [f[1],f[0],f[3],f[2]];R.window(f,.85 if s<0 else .7);g=[(s*(H+.47),y,z) for _,y,z in f];R.window([g[1],g[0],g[3],g[2]],VK)
    for w in BAY:
        for x,a,k in((-XS+.3,1.05,.9),(-XS-.47,-1.05,VK)):R.window([(x,w-a,SIL+.05),(x,w+a,SIL+.05),(x,w+a,4.5),(x,w-a,4.5)],k)
    for y,a,k in((L-.62,-1.05,1.1),(L+.47,1.05,VK)):R.window([(a,y,SIL+.05),(-a,y,SIL+.05),(-a,y,4.45),(a,y,4.45)],k)
    R.lamp((8.7,32.3,5.35),170,(1.2,14),6300,'area');R.lamp((-8.9,30,5.35),130,(1.2,12),6300,'area')
    for s in(-1,1):   # small lamps in the ceiling, the scallops on the long beams (ref 05, 20)
        for c in(26.55,32.25,37.95):
            for d in(-1.3,1.3):R.lamp((s*5.93,c+d,6.45),45,.05,4200,'spot',angle=75);b2.lathe([(0,ZC-.012),(.05,ZC-.012),(.06,ZC)],'lor_tube',10,s*5.93,c+d)
    R.add(b2)
    R.exit(-1.1,1.1,0,.6)
    R.view('中间走道',(0,1.7,1.6),(0,31.7,-.35),40);R.view('入门',(0,.35,1.6),(0,30,1.95),50);R.view('南窗',(3.0,4.42,1.7),(-6.8,14.2,2.25),46);R.view('窗与灯',(-.3,42.3,1.55),(-6.8,53.5,2.2),44);R.view('中段',(.95,29.85,1.6),(-10.6,29.85,2.25),42);R.view('回望',(0,62.6,1.6),(0,30,1.9),50)
    return R
