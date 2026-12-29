"""Old library, marble stair hall behind the main door (Yang Tingbao, 1931), state of 2018 (photos 01, 02) with the grille and doors of 2023 (03-05).
Numbers are rebuilt from the photos with one camera model; the scale is the arch pitch S=4.0 m (exit sign, rope posts, chairs and the risers agree).
Order from the door: door - landing - flight of 17 risers in an open pit - arcade - square hall - back wall with grille. z=0 is the door sill, ZH the hall floor."""
import random
from inkit import *
I_='in_lib_old_hall_';N_='ins_lib_old_hall_'
for n,s in dict(buff=1.2,ash=1.36,vein=2.5,brec=1.5,floor=3.,step=1.5,terr=.8,desk=.8,dark=.8,grille=.16,louvre=.10).items():kit.SIZE[I_+n]=s
BU,AS,VE,BR,FL,ST,TE,DK,DW,GR,LO=[I_+n for n in 'buff ash vein brec floor step terr desk dark grille louvre'.split()]
PLAIN.update(lho_plaster=((.76,.735,.68),.85,0),lho_white=((.74,.73,.70),.8,0),lho_bal=((.70,.675,.62),.38,0),lho_bal2=((.52,.495,.45),.5,0),lho_steel=((.012,.013,.015),.42,.1),lho_door=((.018,.014,.013),.36,0),lho_gilt=((.58,.36,.075),.34,.55),
  lho_iron=((.013,.012,.012),.45,.2),lho_curt=((.17,.008,.022),.85,0),lho_curt2=((.10,.004,.013),.85,0),lho_case=((.013,.0075,.006),.25,0),lho_blue=((.006,.014,.080),.18,0),lho_leaf=((.050,.18,.018),.6,0),lho_leaf2=((.11,.30,.03),.6,0),lho_stem=((.12,.17,.05),.6,0),lho_soil=((.05,.033,.022),.9,0),
  lho_oak=((.40,.235,.085),.45,0),lho_brass=((.15,.10,.04),.45,.5),lho_grey=((.33,.34,.34),.5,0),lho_black=((.012,.012,.013),.4,0),lho_red=((.42,.02,.015),.35,0),lho_down=((.16,.145,.125),.9,0),lho_joint=((.20,.15,.105),.8,0),lho_dark=((.02,.02,.02),.8,0),lho_paper=((.72,.68,.58),.8,0),lho_card=((.45,.29,.13),.8,0),lho_chrome=((.55,.55,.56),.25,.8),lho_belt=((.45,.015,.02),.6,0),lho_ac2=((.46,.39,.25),.6,0),lho_ac=((.66,.60,.47),.5,0))
EMIT.update(lho_pane=((1.,.93,.80),2.3),lho_pane2=((.95,.94,.79),1.8),lho_pane3=((.86,.90,.70),1.35),lho_lat=((.46,.60,.92),1.1),lho_opal=((1.,.95,.86),.85),lho_lglass=((1.,.94,.84),.5),lho_tube=((1.,.97,.90),9.),lho_led=((1.,.05,.06),2.),lho_curl=((.55,.012,.03),.22))
COVE=(1.,.905,.74);PI=math.pi;S=4.;ZH=2.6;W=6.5
YW,YA,YH,YT,YB=.25,4.62,4.92,6.05,13.55       # window wall, gallery face and hall face of the arcade, top riser, back wall
YC=(YH+YB)/2;NR=17;YL,ZL=3.0,3.20;RI=ZH/NR;TR=.27
ZS=3.08;R0=1.16;PW=.275;WT=.36;R1,R2,R3=1.43,1.574,1.72   # spring of all arches above the hall floor, half clear width, pier, rings
ZM=4.68;ZF=4.88;ZG=4.95;ZC=6.05               # top of the marble, foot of the plaster frieze, gallery ceiling, hall ceiling
# ================= small tools; all elevations are drawn in a frame with the wall in y=0, seen from -y, z from the hall floor
def q(b,x0,x1,z0,z1,m,y=0,uv=None):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,uv)
def ring4(b,o,i,m,y=0):
    """flat frame between two rectangles (x0,x1,z0,z1), mitred"""
    O=rect(*o);I=rect(*i)
    for k in range(4):a,c=O[k],O[(k+1)%4];d,e=I[(k+1)%4],I[k];b.face([(a[0],y,a[1]),(c[0],y,c[1]),(d[0],y,d[1]),(e[0],y,e[1])],m)
def book(b,x0,x1,z0,z1,m,y=0,u0=.13):
    """panel of matched slabs: the veins mirror at the middle lines"""
    k=kit.SIZE[m];xm,zm=(x0+x1)/2,(z0+z1)/2
    if x1-x0<.9:return q(b,x0,x1,z0,z1,m,y,[(u0,.1),(u0+(x1-x0)/k,.1),(u0+(x1-x0)/k,.1+(z1-z0)/k),(u0,.1+(z1-z0)/k)])
    for a,c in((x0,xm),(xm,x1)):
        for d,e in((z0,zm),(zm,z1)):q(b,a,c,d,e,m,y,[(u0+abs(x-xm)/k,.1+abs(z-zm)/k) for x,z in rect(a,c,d,e)])
def panel(b,x0,x1,z0,z1,w=(.15,.15,.15,.14),g=.13,m=VE,y=0,u=.13):
    """white marble border (left,right,bottom,top), buff band, field"""
    o=(x0,x1,z0,z1);i=(x0+w[0],x1-w[1],z0+w[2],z1-w[3]);j=(i[0]+g,i[1]-g,i[2]+g,i[3]-g);ring4(b,o,i,VE,y);ring4(b,i,j,BU,y);(book if m==VE else q)(b,*j,m,y,**(dict(u0=u) if m==VE else {}))
def side(c,x,r,z0,z1,s,n=32):
    """one edge of a spandrel from z0 up to z1: an arc about centre c (s=+1: to the right of it) or the upright x"""
    if c is None:return [(x,z0),(x,z1)]
    a0=math.asin(z0/r);a1=math.asin(min(1,z1/r));A=[a0]+[PI*k/(2*n) for k in range(n+1) if a0+1e-3<PI*k/(2*n)<a1-1e-3]+[a1];P=[(c+s*r*math.cos(a),r*math.sin(a)) for a in A]
    if z1>r+1e-6:P.append((c,z1))
    return P
def spandrel(b,L,R,z=ZS,top=ZM-ZS+.0,inset=.2,m=BR):
    """wall field above the spring line between two arches; L and R are ('c',centre) or ('x',edge)"""
    f=lambda E,s,r,d,z0,z1:side(E[1] if E[0]=='c' else None,E[1]+s*d,r,z0,z1,s)
    def poly(r,d,z0,z1):
        l=f(L,1,r,d,z0,z1);t=f(R,-1,r,d,z0,z1);return [(x,0,z+h) for x,h in [l[0]]+t+l[1:][::-1]]
    w=poly(R1,0,0,top);u=poly(R2,inset,.14,top-.11);p=poly(R3,inset+.13,.27,top-.24);b.fill(w,VE,[u]);b.fill(u,BU,[p]);b.fill(p,m)
def bow(b,c,z,prof,m,n=16,a0=0,a1=180):
    """moulding (r,y) turned about the arch centre"""
    k=kit.SIZE.get(m,1);t=[0]
    for p,s in zip(prof,prof[1:]):t.append(t[-1]+math.dist(p,s))
    for j in range(2*n):
        A,C=[math.radians(a0+(a1-a0)*i/(2*n)) for i in(j,j+1)]
        for i in range(len(prof)-1):
            (r,y),(r2,y2)=prof[i],prof[i+1];P=lambda r,y,a:(c+r*math.cos(a),y,z+r*math.sin(a));b.face([P(r,y,A),P(r2,y2,A),P(r2,y2,C),P(r,y,C)],m,[(A*1.3/k,t[i]/k),(A*1.3/k,t[i+1]/k),(C*1.3/k,t[i+1]/k),(C*1.3/k,t[i]/k)])
def archivolt(r0,back=0.):
    w=R1-r0;P=[(r0,-.045),(r0+.26*w,-.045),(r0+.27*w,-.058),(r0+.55*w,-.058),(r0+.56*w,-.072),(r0+.80*w,-.072),(r0+.86*w,-.092),(R1,-.090),(R1,0)];return ([(r0,back)] if back else [(r0,0)])+P
def keystone(b,c,z,r0,r1=None,back=0):
    r1=r1 or ZM-ZS-.10;y0=-.17
    for x0,x1,d in((-1,-.72,0),(-.72,-.22,.018),(-.22,.22,0),(.22,.72,.018),(.72,1,0)):
        w0,w1=.062,.085;zb,zt=r0-.035,r1;yb,yt=y0+.045+d,y0+d
        a=[(c+x0*w0,yb,z+zb),(c+x1*w0,yb,z+zb),(c+x1*w1,yt,z+zt),(c+x0*w1,yt,z+zt)];b.face(a,VE)
        b.face([(a[0][0],-.03,z+zb),(a[1][0],-.03,z+zb),a[1],a[0]],VE);b.face([a[3],a[2],(a[2][0],0,z+zt),(a[3][0],0,z+zt)],VE)
    for x,n in((-.72,1),(-.22,-1),(.22,1),(.72,-1)):      # cheeks between the raised and the sunk strips; n = side the face looks to
        zb,zt=z+r0-.035,z+r1;f=[(c+x*.062,y0+.045,zb),(c+x*.062,y0+.063,zb),(c+x*.085,y0+.018,zt),(c+x*.085,y0,zt)];b.face(f if n>0 else f[::-1],VE)
    for s in(-1,1):p=[(c+s*.062,y0+.045,z+r0-.035),(c+s*.062,0,z+r0-.035),(c+s*.085,0,z+r1),(c+s*.085,y0,z+r1)];b.face(p if s>0 else p[::-1],VE)
    b.box(c-.10,c+.10,y0-.03,0,z+r1,z+r1+.05,VE,'n');b.box(c-.062,c+.062,y0+.02,-.03,z+r0-.075,z+r0-.035,VE,'n');back and b.box(c-.062,c+.062,-.03,back,z+r0-.075,z+r0,VE,'tsn')
ENT=[(0,-.20),(.014,-.20),(.014,-.135),(.027,-.13),(.027,-.065),(.048,-.052),(.078,-.026),(.095,-.022),(.095,0),(0,0)]
CAP=[(0,-.385),(.018,-.385),(.018,-.365),(0,-.355),(0,-.285),(.014,-.278),(.040,-.245),(.052,-.228),(.052,-.20),(0,-.20)]
BASE=[(.045,0),(.045,.085),(.034,.088),(.044,.108),(.034,.132),(.012,.148),(.012,.163),(0,.17)]
def around(b,x0,x1,y0,y1,prof,m,z=0):b.sweep([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],prof,m,True,z)
def rosette(b,x,y,z):b.push(Matrix.Translation((x,y,z))@Matrix.Rotation(PI/2,4,'X'));b.lathe([(.030,0),(.026,.012),(.012,.006),(0,.012)],BU,8,smooth=False);b.pop()
def pier(b,x0,x1,y0,y1,z0=.17):
    b.box(x0,x1,y0,y1,z0,ZS-.385,BU,'tb');around(b,x0,x1,y0,y1,CAP,BU,ZS);around(b,x0,x1,y0,y1,BASE,BU)
    for y,r in((y0,0),(y1,180)):
        with b.at((x0+x1)/2,y,0,r):rosette(b,0,0,ZS-.32)
def pil(b,x0,x1,p=.05,z0=0,base=True,T=0):
    """flat pilaster on the wall"""
    q(b,x0,x1,z0+(.17 if base else 0),ZS-.385,BU,-p);[b.face(f,BU) for f in([(x0,0,z0),(x0,-p,z0),(x0,-p,ZS-.385),(x0,0,ZS-.385)],[(x1,-p,z0),(x1,0,z0),(x1,0,ZS-.385),(x1,-p,ZS-.385)])]
    j=lambda x:T if T and abs(min((abs(abs(x-c)-R0) for c in(-S,0,S) if T!=WT or c==0),default=9))<1e-3 else 0      # at an opening the mouldings run back along the jamb
    o=[(x0,j(x0)),(x0,-p),(x1,-p),(x1,j(x1))];b.sweep(o,CAP[:4]+CAP[4:],BU,False,ZS)
    if base:b.sweep(o,BASE,BU,False,z0);e=.045;b.face([(x0-e,0,z0),(x1+e,0,z0),(x1+e,-p-e,z0),(x0-e,-p-e,z0)],BU)
    rosette(b,(x0+x1)/2,-p,ZS-.32)
def ent(b,x0,x1,P,p=.05,z=ZS,T0=0,T1=0):
    """entablature along the wall, breaking forward over the pilasters P"""
    o=[(x0,0)]
    for a,c in P:
        L=[(a-.012,0),(a-.012,-p),(c+.012,-p),(c+.012,0)]
        if a-.012<=x0+.02:o=[];L=L[(1 if a<=x0+1e-3 else 0):]
        o+=L
    if o[-1][0]<x1-.02:o.append((x1,0))
    if T0:o=[(o[0][0],T0)]+(o if o[0][1]<0 else o[1:])
    if T1:o=(o if o[-1][1]<0 else o[:-1])+[(o[-1][0],T1)]
    b.sweep(o,ENT,BU,False,z)
def plinth(b,x0,x1):b.sweep([(x0,0),(x1,0)],[(.022,0),(.022,.155),(.008,.17),(0,.17)],BU)
def ceiling_cornice(b,x0,x1,y0,y1,prof,m,z=0):b.sweep([(x0,y0),(x0,y1),(x1,y1),(x1,y0)],prof,m,True,z)    # clockwise: the profile points into the room
# ================= furniture
def bal():
    """vase baluster of white marble with carved leaves on both bellies, .66 m [02]"""
    b=B('bal');h=.70;b.box(-.068,.068,-.068,.068,0,.055,'lho_bal','bt');b.box(-.068,.068,-.068,.068,h-.055,h,'lho_bal','t')
    P=[(.066,.055),(.064,.070),(.050,.080),(.040,.098),(.036,.125),(.043,.19),(.055,.26),(.064,.31),(.063,.342),(.050,.360),(.047,.368),(.058,.378),(.067,.405),(.067,.432),(.058,.470),(.044,.52),(.035,.575),(.036,.594),(.047,.602),(.047,.614),(.058,.628),(.061,h-.055)];n=24
    def r(R,z,j):
        t=math.tau*j/n;f=abs(math.cos(4*t/2*1));f=abs(math.cos(3*t))
        if .24<z<.345:return R+.007*f*(1 if z>.28 else .5)
        if .37<z<.46:return R+.007*f*(1-(z>.42)*.6)
        return R
    for (a,z0),(c,z1) in zip(P,P[1:]):
        for j in range(n):
            g=lambda R,z,k:(r(R,z,k)*math.cos(math.tau*k/n),r(R,z,k)*math.sin(math.tau*k/n),z)
            b.face([g(a,z0,j),g(a,z0,j+1),g(c,z1,j+1),g(c,z1,j)],'lho_bal2' if .25<z0<.33 and j%4==0 or .37<z0<.41 and j%4==2 else 'lho_bal',None,True)
    return b.build()
def vitrine():
    """glass show case, 1.05 m [01]: dark body on two sides and a back, glass box with a sloping top"""
    b=B('vitrine');w,d=.525,.36;m='lho_case';b.box(-w,-w+.06,-d,d,0,.70,m);b.box(w-.06,w,-d,d,0,.70,m);b.box(-w+.06,w-.06,d-.03,d,.05,.70,m);b.box(-w,w,-d,d,.70,.78,m);b.box(-w+.06,w-.06,-d+.02,-d+.05,.62,.70,m,'t')
    b.face([(-w+.03,-d+.03,.787),(w-.03,-d+.03,.787),(w-.03,d-.03,.787),(-w+.03,d-.03,.787)],N_+'case',[(0,0),(1,0),(1,1),(0,1)]);t=.022;zf,zb=.90,1.06
    for x in(-w,w-t):
        b.box(x,x+t,-d,-d+t,.78,zf,m);b.box(x,x+t,d-t,d,.78,zb,m);b.face([(x,-d,zf),(x+t,-d,zf),(x+t,d,zb),(x,d,zb)],m);X=x if x<0 else x+t;p=[(X,-d,zf-t),(X,-d,zf),(X,d,zb),(X,d,zb-t)];b.face(p if x<0 else p[::-1],m)
    b.box(-w,w,-d,-d+t,zf-t,zf,m);b.box(-w,w,d-t,d,zb-t,zb,m)
    b.face([(-w+t,-d,.78),(w-t,-d,.78),(w-t,-d,zf-t),(-w+t,-d,zf-t)],'in_glass');b.face([(-w+t,-d+t,zf-.004),(w-t,-d+t,zf-.004),(w-t,d-t,zb-.012),(-w+t,d-t,zb-.012)],'in_glass')
    for s in(-1,1):p=[(s*w*.995,-d+t,.78),(s*w*.995,d-t,.78),(s*w*.995,d-t,zb-t*1.5),(s*w*.995,-d+t,zf-t)];b.face(p if s>0 else p[::-1],'in_glass')
    return b.build()
def lf(b,p,d,L,w,m,n=2,droop=.4):
    """one leaf: a folded strip from p in direction d"""
    d=V(d).normalized();s=d.cross(V((0,0,1)));s=s.normalized() if s.length>.01 else V((1,0,0));p=V(p);Q=[]
    for i in range(n+1):
        t=i/n;c=p+d*L*t-V((0,0,droop*L*t*t));k=w*(4*t*(1-t))**.6*(1.15-.5*t)+.0015;Q.append((c-s*k,c,c+s*k))
    for a,c in zip(Q,Q[1:]):b.face([a[0],a[2],c[2],c[0]],m,None,True)
def palm():
    """areca palm in a tall dark blue pot [01 pot, 02 fronds], 2.3 m"""
    b=B('palm');rd=random.Random(6);b.lathe([(.17,0),(.19,.02),(.235,.62),(.25,.66),(.25,.70),(.225,.70),(.22,.64)],'lho_blue',20);b.lathe([(.22,.64),(0,.655)],'lho_soil',20)
    for i in range(20):
        a=i*2.39996+rd.uniform(-.2,.2);t=(i+.5)/20;H=1.66-.72*t+rd.uniform(-.08,.08);R=.16+.62*t;p0=V((.07*math.cos(a*1.7),.07*math.sin(a*1.7),.64));o=V((math.cos(a),math.sin(a),0));Q=[]
        for k in range(9):u=k/8;Q.append(p0+o*R*u**1.7+V((0,0,H*(1.32*u-(.32+.28*t)*u**2.6))))
        for g,e in zip(Q,Q[1:]):b.tube(g,e,.0055,'lho_stem',3)
        for k in range(2,8):
            g,e=Q[k],Q[k+1];h=(e-g).normalized();s=h.cross(V((0,0,1)));s=s.normalized() if s.length>.05 else V((-o.y,o.x,0))
            for j in range(3):
                for sg in(-1,1):lf(b,g.lerp(e,j/3),h*.95+s*sg*.85,.38*(1-.10*abs(k-4)),.0175,rd.choice(('lho_leaf','lho_leaf2','lho_leaf')),2,.30)
    return b.build()
def pothos():
    """creeping plant in a white pot on the newel posts [01]"""
    b=B('pothos');rd=random.Random(11);b.lathe([(.075,0),(.095,.17),(.10,.175),(.10,.19),(.088,.19),(.085,.165),(0,.165)],'lho_white',16)
    def heart(p,d,L,m):
        d=V(d).normalized();s=d.cross(V((0,0,1)));s=s.normalized() if s.length>.05 else V((1,0,0));p=V(p);dn=V((0,0,-.45*L));b.face([p,p+d*L*.12+s*L*.42,p+d*L*.55+s*L*.36+dn*.5,p+d*L+dn,p+d*L*.55-s*L*.36+dn*.5,p+d*L*.12-s*L*.42],m)
    for i in range(250):
        a=rd.random()*6.283;e=rd.uniform(-.25,1.5);r=rd.uniform(.08,.27);p=(r*math.cos(a)*math.cos(e*.6)*1.15,r*math.sin(a)*math.cos(e*.6),.19+r*math.sin(max(e,-.1))*.9);heart(p,(math.cos(a+rd.uniform(-.8,.8)),math.sin(a+rd.uniform(-.8,.8)),rd.uniform(-.75,.45)),rd.uniform(.075,.12),rd.choice(('lho_leaf','lho_leaf2','lho_leaf2')))
    p=V((-.14,-.10,.16))
    for i in range(16):n=p+V((-.012+rd.uniform(-.015,.015),-.010 if i<4 else 0,-.034));b.tube(p,n,.003,'lho_stem',3);heart(n,(rd.uniform(-1,1),-.7,.05),rd.uniform(.06,.10),rd.choice(('lho_leaf','lho_leaf2')));p=n
    return b.build()
def lantern():
    """black iron lantern, four frosted panes, flaring upwards [01 04]; origin at the foot of the glass"""
    b=B('lantern');m='lho_iron';h=.44;w0,w1=.135,.195
    for k in range(4):
        with b.at(0,0,0,90*k+45*0):
            b.face([(-w0+.02,-w0,.03),(w0-.02,-w0,.03),(w1-.02,-w1,h),(-w1+.02,-w1,h)],'lho_lglass')
            for s in(-1,1):b.tube((s*w0,-w0,0),(s*w1,-w1,h),.017,m,6)
            b.box(-w0,w0,-w0-.012,-w0+.012,0,.035,m);b.box(-w1-.01,w1+.01,-w1-.014,-w1+.014,h-.02,h+.025,m)
            b.face([(-w1-.035,-w1-.035,h+.02),(w1+.035,-w1-.035,h+.02),(.075,-.075,h+.15),(-.075,-.075,h+.15)],m);b.face([(-w1-.035,-w1-.035,h+.02),(-w1,-w1,h+.02),(w1,-w1,h+.02),(w1+.035,-w1-.035,h+.02)],m)
            b.face([(-w0,-w0,0),(0,0,-.11),(w0,-w0,0)],m)
            for i in range(5):b.box(-w1+.05+i*.083,-w1+.09+i*.083,-w1-.045,-w1-.030,h+.03,h+.065,m,'n')
    b.lathe([(.075,h+.15),(.10,h+.17),(.10,h+.20),(.05,h+.22),(.06,h+.25),(.10,h+.29),(.10,h+.32),(.05,h+.36),(.02,h+.38)],m,12);b.lathe([(0,-.26),(.02,-.25),(.026,-.20),(.012,-.16),(.012,-.10)],m,8);return b.build()
def urn():
    """white opal glass urn on an iron bracket; the wall is at y=0, light towards -y [02]"""
    b=B('urn');c=-.22;g='lho_opal';b.lathe([(.055,0),(.10,.02),(.135,.06),(.150,.12),(.152,.175),(.165,.178),(.172,.19),(.165,.205),(.12,.235),(.05,.255),(0,.26)],g,20,0,c)
    m='lho_iron';b.lathe([(0,-.23),(.018,-.22),(.03,-.19),(.024,-.16),(.045,-.15),(.05,-.10),(.03,-.09),(.03,-.055),(.09,-.03),(.115,-.012),(.115,.003),(0,.003)],m,12,0,c);b.box(-.03,.03,c,-.02,-.14,-.10,m);b.box(-.07,.07,-.02,0,-.26,.02,m,'n');return b.build()
def post():
    """two rope posts with a red belt [05], 1.58 m along x"""
    b=B('post');b.lathe([(.17,0),(.17,.015),(.05,.035),(.022,.04),(.022,.86),(.03,.87),(.03,.95),(0,.955)],'lho_chrome',14);b.box(.03,1.55,-.003,.003,.885,.935,'lho_belt');b.lathe([(.17,0),(.17,.015),(.05,.035),(.022,.04),(.022,.86),(.03,.87),(.03,.95),(0,.955)],'lho_chrome',14,1.58,0);return b.build()
def ext():
    b=B('ext');b.lathe([(.075,.02),(.08,.04),(.08,.42),(.055,.48),(.025,.50),(.025,.54),(0,.54)],'lho_red',14);b.lathe([(.085,0),(.085,.03),(0,.03)],'lho_black',14);b.box(-.07,.03,-.012,.012,.54,.565,'lho_black');b.tube((-.03,-.02,.52),(-.10,-.02,.35),.009,'lho_black',5);b.tube((-.10,-.02,.35),(-.10,-.02,.18),.009,'lho_black',5);b.box(-.05,.05,-.083,-.079,.20,.34,'lho_paper','n');return b.build()
def monitor():
    b=B('monitor');b.box(-.12,.12,-.08,.10,0,.012,'lho_black');b.box(-.025,.025,.02,.05,.012,.14,'lho_black');b.box(-.27,.27,0,.035,.10,.44,'lho_black');b.face([(-.15,-.004,.14),(.15,-.004,.14),(.15,-.004,.35),(-.15,-.004,.35)],N_+'note',[(0,0),(1,0),(1,1),(0,1)]);return b.build()
def smoke():
    b=B('smoke');b.lathe([(0,-.045),(.03,-.045),(.05,-.02),(.055,0)],'lho_white',14);return b.build()
def cassette():
    """ceiling air outlet, .95 m, four slots [02]"""
    b=B('cassette');w=.475;b.box(-w,w,-w,w,-.03,0,'lho_ac','t')
    for k in range(4):
        with b.at(0,0,0,90*k):b.box(-.33,.33,-w+.05,-w+.12,-.032,-.03,'lho_black','t')
    ring=[(-.31,-.31,-.034),(-.31,.31,-.034),(.31,.31,-.034),(.31,-.31,-.034)];b.face(ring,'lho_ac2');return b.build()
def cam():
    b=B('cam');b.box(-.04,.04,-.06,0,-.02,.05,'lho_white','n');b.tube((0,-.04,-.01),(0,-.17,-.05),.032,'lho_white',10);b.tube((0,-.165,-.049),(0,-.19,-.057),.026,'lho_black',10);return b.build()
ITEMS=dict(bal=bal,vitrine=vitrine,palm=palm,pothos=pothos,lantern=lantern,urn=urn,post=post,ext=ext,monitor=monitor,smoke=smoke,cassette=cassette,cam=cam)
# ================= the window wall
def steel_window(b,c,pic):
    """black steel, lights of 2+3+2, six rows [06]; frame at y=.13"""
    z0,r=.80,1.025;y=.13;m='lho_steel';O=arch(c-r,c+r,z0,ZS,20)
    k=.965;i=[(c+(x-c)*k,ZS+(z-ZS)*k if z>ZS else z) for x,z in O];i[0]=(i[0][0],z0+.035);i[1]=(i[1][0],z0+.035);b.fill([(x,y,z) for x,z in O],m,[[(x,y,z) for x,z in i]])
    for a,d in zip(i,i[1:]+i[:1]):b.face([(a[0],y,a[1]),(d[0],y,d[1]),(d[0],y+.05,d[1]),(a[0],y+.05,a[1])],m)
    top=lambda x:ZS+math.sqrt(max(0,(r*k)**2-(x-c)**2));zb=z0+.035
    for x,w,d in((-.76,.022,.012),(-.458,.085,-.02),(-.146,.022,.012),(.146,.022,.012),(.458,.085,-.02),(.76,.022,.012)):b.box(c+x-w/2,c+x+w/2,y+d,y+.05,zb,top(c+x),m,'nbt')
    for n in range(1,6):
        z=z0+.55*n;h=(r*k) if z<=ZS else math.sqrt((r*k)**2-(z-ZS)**2)
        for a,d in((-h,-.50),(-.415,.415),(.50,h)):b.box(c+a,c+d,y+(.0 if n in(1,2) else .010),y+.05,z-(.026 if n in(1,4) else .013),z+(.026 if n in(1,4) else .013),m,'new')
    b.box(c-.003,c+.003,y-.02,y-.014,z0+.25,z0+2.75,'lho_iron','btn')
    b.fill([(x,y+.045,z) for x,z in O],'in_glass');q(b,c-1.3,c+1.3,.70,4.36,N_+pic,.30,[(0,0),(1,0),(1,1),(0,1)])
def outside(b,R):
    """garden trees 1.3 m behind the windows (frame as in window_wall), open sky above and beside them; lit by a daylight lamp of its own that shines away from the room"""
    Y=1.3;x0,x1,z0,z1=-7.5,7.5,-.5,4.9
    with b.at(0,YW,ZH,180):
        for i in range(3):q(b,x0+5*i,x0+5*i+5,z0,z1,N_+'park'+'abc'[i],Y,[(0,0),(1,0),(1,1),(0,1)])
        b.face([(x0,Y,z1),(x1,Y,z1),(x1,.05,5.9),(x0,.05,5.9)],'in_sky')
        for x in(x0,x1):b.face([(x,.05,z0),(x,Y,z0),(x,Y,z1),(x,.05,5.9)],'in_sky')
    R.window([(-W,YW-.22,ZH+.3),(W,YW-.22,ZH+.3),(W,YW-.22,ZH+4.5),(-W,YW-.22,ZH+4.5)],.21)
def joints(b,c,z,prof,m,A,y=.0015,w=.0022):
    """butt joints of an arch ring: hair lines across the moulding at the angles A"""
    for a in A:
        a=math.radians(a);t=(-math.sin(a)*w,math.cos(a)*w)
        for (r,d),(r2,d2) in zip(prof,prof[1:]):
            n=math.hypot(r2-r,d2-d) or 1;o,e=(d2-d)/n*y,-(r2-r)/n*y       # lifted off the surface, towards the viewer
            P=lambda r,d,s:(c+(r+o)*math.cos(a)+s*t[0],d+e,z+(r+o)*math.sin(a)+s*t[1]);b.face([P(r,d,-1),P(r2,d2,-1),P(r2,d2,1),P(r,d,1)],m)
def marble_jamb(b,c):
    P=[(1.0,.136),(1.03,.136),(1.045,.115),(1.205,.012),(1.222,.012),(1.222,-.02)];bow(b,c,ZS,P,VE);k=kit.SIZE[VE]
    for s in(-1,1):
        for (r,y),(r2,y2) in zip(P,P[1:]):p=[(c+s*r,y,.80),(c+s*r2,y2,.80),(c+s*r2,y2,ZS),(c+s*r,y,ZS)];b.face(p if s>0 else p[::-1],VE)
def radiator(b,c,half=1.07,z0=.07,z1=.59):
    b.box(c-half,c+half,-.022,0,z1-.03,z1,'lho_brass','n');b.box(c-half,c+half,-.022,0,z0,z0+.03,'lho_brass','n')
    for s in(-1,1):b.box(c+s*half,c+s*(half-.03),-.022,0,z0+.03,z1-.03,'lho_brass','ntb')
    q(b,c-half+.03,c+half-.03,z0+.03,z1-.03,GR,-.006)
def bay_fields(b,cs,xe,back=0.,r0=R0,pw=.32,win=False,lowz=.17):
    """rings, spandrels, pilasters and panels of a wall with arches at cs, ends at +-xe"""
    for c in cs:
        A=archivolt(r0,back);bow(b,c,ZS,A,BU);keystone(b,c,ZS,r0,None,back);joints(b,c,ZS,A,'lho_joint',(29,58,122,151));joints(b,c,ZS,[(R1,0),(R2,0)],'lho_joint',(17,45,70,110,135,163))
    E=[('x',-xe)]+[('c',c) for c in cs]+[('x',xe)]
    for L,R in zip(E,E[1:]):spandrel(b,L,R)
def window_wall(b):
    cs=(-S,0,S);p0,p1=1.21,1.48
    with b.at(0,YW,ZH,180):
        bay_fields(b,cs,W,0,1.21)
        P=[]
        for c in cs:P+=[(c-p1,c-p0),(c+p0,c+p1)]
        P=[(-W,-W+.22)]+P+[(W-.22,W)]
        for a,c in P:pil(b,a,c)
        for c,pic in zip(cs,('ivya','ivyb','ivyc')):
            marble_jamb(b,c);steel_window(b,c,pic)
            b.sweep([(c-1.24,0),(c+1.24,0)],[(0,.665),(.02,.665),(.03,.70),(.055,.715),(.055,.735),(.075,.75),(.075,.79),(.06,.80),(-.13,.80)],VE)
            ring4(b,(c-p0,c+p0,0,.68),(c-1.07,c+1.07,.07,.59),VE);radiator(b,c)
        # entablature stops at the marble rings
        for a,c in((-W,-S-p0),(-S+p0,-p0),(p0,S-p0),(S+p0,W)):ent(b,a,c,[(max(x,a),min(y,c)) for x,y in P if x>=a-.03 and y<=c+.03])
        for a,c in((-W+.22,-S-p1),(-S+p1,-p1),(p1,S-p1),(S+p1,W-.22)):
            panel(b,a,c,.17,ZS-.20,(.13,.13,.15,.14) if c-a>.9 else (.08,.08,.15,.14),.13 if c-a>.9 else .11,VE,0,.37 if a>0 else .62);plinth(b,a,c)
        # down in the pit: band, ashlar, pilaster strips, door
        X=2.84;q(b,-X,X,-.06,0,BU,-.03);[b.face([(x0,0,0),(x0,-.03,0),(x1,-.03,0),(x1,0,0)],BU) for x0,x1 in((-X,X),)];b.face([(-X,-.03,-.06),(-X,0,-.06),(X,0,-.06),(X,-.03,-.06)],BU);q(b,-X,X,-.22,-.06,BU,0);b.face([(-X,0,-.22),(-X,.012,-.22),(X,.012,-.22),(X,0,-.22)],BU)
        for s in(-1,1):
            a,c=sorted((s*p0,s*p1));q(b,a,c,-ZH,-.22,AS,-.03);[b.face(f,AS) for f in([(a,.012,-ZH),(a,-.03,-ZH),(a,-.03,-.22),(a,.012,-.22)],[(c,-.03,-ZH),(c,.012,-ZH),(c,.012,-.22),(c,-.03,-.22)],[(a,-.03,-.22),(c,-.03,-.22),(c,.0,-.22),(a,.0,-.22)])]
            a,c=sorted((s*p1,s*X));q(b,a,c,-ZH,-.22,AS,.012);a,c=sorted((s*.92,s*p0));q(b,a,c,-ZH,-.22,AS,.012)
        # stone surround .165 wide, opening 1.51 x 2.16
        zt=-ZH+2.16;h=.755;o=.92
        for s in(-1,1):
            for x0,x1,y in((h,h+.05,-.02),(h+.05,h+.12,-.032),(h+.12,o,-.048)):a,c=sorted((s*x0,s*x1));b.box(a,c,y,.012,-ZH,zt+(x0-h),BU,'nbt')
            a,c=s*h,s*h;f=[(a,-.02,-ZH),(a,.20,-ZH),(a,.20,zt),(a,-.02,zt)];b.face(f if s<0 else f[::-1],BU)
        for x0,x1,y in((0,.05,-.02),(.05,.12,-.032),(.12,.165,-.048)):b.box(-h-x1,h+x1,y,.012,zt+x0,zt+x1,BU,'n')
        b.face([(-h,-.02,zt),(-h,.20,zt),(h,.20,zt),(h,-.02,zt)],BU);q(b,-.92,.92,zt+.165,-.22,AS,.012)
        # small lit exit sign over the door [04]
        b.box(-.17,.17,-.05,-.03,-.20,-.06,'lho_grey','n');b.face([(-.165,-.052,-.197),(.165,-.052,-.197),(.165,-.052,-.063),(-.165,-.052,-.063)],N_+'exit',[(0,0),(1,0),(1,1),(0,1)])
        # leaves
        y=.15;m='lho_door'
        for s in(-1,1):
            xa,xb=.004,.752;X=lambda u,v:tuple(sorted((s*u,s*v)));z0=-ZH+.012;g0,g1=zt-.56,zt-.14;cx=(xa+xb)/2+.0;gw=.21
            for x0,x1,za,zb in((xa,cx-gw,z0,zt),(cx+gw,xb,z0,zt),(cx-gw,cx+gw,g1,zt),(cx-gw,cx+gw,z0,g0)):q(b,*X(x0,x1),za,zb,m,y)
            for i,(e,d) in enumerate(((.022,-.008),)):
                a,c=X(cx-gw+e,cx+gw-e)
                ring4(b,(a,c,g0+e,g1-e),(a+.022,c-.022,g0+e+.022,g1-e-.022),m,y+d)
            a,c=X(cx-gw,cx+gw);[b.box(*t,m,'n') for t in((a,c,y-.02,y,g1-.02,g1),(a,c,y-.02,y,g0,g0+.02),(a,a+.02,y-.02,y,g0,g1),(c-.02,c,y-.02,y,g0,g1))]
            q(b,a+.03,c-.03,g0+.03,g1-.03,'lho_lat',y+.044);zc=(g0+g1)/2;xc=(a+c)/2;L=.18
            for i in(-1,0,1):b.box(xc+i*L-.008,xc+i*L+.008,y+.005,y+.03,zc-L,zc+L,m,'n');b.box(xc-L,xc+L,y+.005,y+.03,zc+i*L-.008,zc+i*L+.008,m,'n')
            for i in(-1,0):
                for j in(-1,0):
                    for t in(0,1):
                        x0,x1=xc+i*L,xc+i*L+L;za,zb=(zc+j*L,zc+j*L+L) if t else (zc+j*L+L,zc+j*L);n=V((-(zb-za),0,x1-x0)).normalized()*.010;P0,P1=V((x0,y+.012,za)),V((x1,y+.012,zb));b.face([P0-n,P1-n,P1+n,P0+n],m)
            for za,zb in((z0+.98,g0-.12),(z0+.16,z0+.84)):
                a,c=X(cx-gw-.01,cx+gw+.01);[b.box(*t,m,'n') for t in((a,c,y-.016,y,zb-.025,zb),(a,c,y-.016,y,za,za+.025),(a,a+.025,y-.016,y,za+.025,zb-.025),(c-.025,c,y-.016,y,za+.025,zb-.025))]
            b.box(*X(.055,.09),y-.045,y-.03,z0+.95,z0+1.20,'lho_iron');b.box(*X(.065,.08),y-.03,y,z0+.97,z0+.99,'lho_iron');b.box(*X(.065,.08),y-.03,y,z0+1.16,z0+1.18,'lho_iron')
        q(b,-h,h,-ZH,zt,'lho_door',.20)
# ================= arcade
def arcade(b):
    T=YH-YA;PR=[(R0,R0+PW),(S-R0-PW,S-R0),(S+R0,S+R0+PW)]
    for y,r in((YA,0),(YH,180)):
        with b.at(0,y,ZH,r):
            bay_fields(b,(-S,0,S),W,T/2)
    with b.at(0,0,ZH):
        for s in(-1,1):
            for a,c in PR:a,c=sorted((s*a,s*c));pier(b,a,c,YA,YH)
            for a,c in((R0,S-R0),(S+R0,W)):
                a,c=sorted((s*a,s*c));around(b,a,c,YA,YH,ENT,BU,ZS);b.face([(a,YA,ZS-.2),(a,YH,ZS-.2),(c,YH,ZS-.2),(c,YA,ZS-.2)],BU)
            # response on the side wall
            X=W-.12;f=[(s*X,YA,0),(s*X,YH,0),(s*X,YH,ZS-.2),(s*X,YA,ZS-.2)];b.face(f[::-1] if s>0 else f,BU)
            for y in(YA,YH):f=[(s*X,y,0),(s*W,y,0),(s*W,y,ZS-.2),(s*X,y,ZS-.2)];b.face(f if (y==YA)==(s>0) else f[::-1],BU)
            pth=[(s*W,YH),(s*X,YH),(s*X,YA),(s*W,YA)];pth=pth if s>0 else pth[::-1];b.sweep(pth,BASE,BU);b.sweep(pth,CAP,BU,False,ZS)
# ================= side walls
def spandrel_side(b):
    """field over the single arch of a side wall: the buff frame touches the archivolt, no white ring [03]"""
    r=1.35;z=ZS;A=lambda zz:math.sqrt(r*r-zz*zz);n=24;arc=lambda z0,z1:[(r*math.cos(a),r*math.sin(a)) for a in [math.asin(z0/r)+(math.asin(min(1,z1/r))-math.asin(z0/r))*i/n for i in range(n+1)]]
    xi,xo,xw=1.31,1.445,1.585;zi,zo,zw=1.33,1.46,1.60
    for s in(-1,1):
        F=lambda P,m:b.fill([(s*x,0,z+h) for x,h in (P if s>0 else P[::-1])],m)
        lo=arc(0,.15);F([(lo[0]),(xw,0),(xw,.15)]+lo[1:][::-1],VE);zc=math.sqrt(r*r-xi*xi);a=arc(.15,zc);F([a[0],(xo,.15),(xo,zo),(xi,zi)]+a[1:][::-1],BU)
        F([(xo,.15),(xw,.15),(xw,zw),(0,zw),(0,zo),(xo,zo)],VE);g=arc(zi,r);F([g[0],(xi,zi),(xo,zo),(0,zo)]+g[1:][::-1],BU);h=arc(zc,zi);F([h[0],(xi,zi)]+h[1:][::-1],BR)
def side_walls(b):
    L=YB-YH;T=WT;top=ZM
    for s in(-1,1):
        with b.at(s*W,YC,ZH,-90*s):
            w=1.35-R0;bow(b,0,ZS,[(R0,T),(R0,-.045),(R0+.30*w,-.045),(R0+.31*w,-.058),(R0+.60*w,-.058),(R0+.61*w,-.072),(R0+.85*w,-.085),(1.35,-.085),(1.35,0)],BU);keystone(b,0,ZS,R0,1.44);spandrel_side(b)
            h=L/2;P=[(-h,-h+.30),(-1.86,-1.585),(-1.445,-R0),(R0,1.445),(1.585,1.86),(h-.30,h)]
            for a,c in P:pil(b,a,c,T=T)
            for a,c in((-1.585,-1.445),(1.445,1.585)):q(b,a,c,.17,ZS-.20,VE);plinth(b,a,c)
            ent(b,-h,-R0,P[:3],T1=T);ent(b,R0,h,P[3:],T0=T)
            for sg in(-1,1):
                a,c=sorted((sg*1.86,sg*(h-.30)));panel(b,a,c,.17,ZS-.20,u=.37 if sg>0 else .8);plinth(b,a,c)
                panel(b,a,c,ZS,ZM,(.13,.13,.15,.15),.13,BR)
                for a,c in((1.585,1.86),(h-.30,h)):a,c=sorted((sg*a,sg*c));b.box(a,c,-.02,0,ZS,ZM,VE,'nbt')
                f=[(sg*R0,0,0),(sg*R0,T,0),(sg*R0,T,ZS-.2),(sg*R0,0,ZS-.2)];b.face(f if sg<0 else f[::-1],BU);f=[(sg*R0,-.05,0),(sg*R0,0,0),(sg*R0,0,ZS-.2),(sg*R0,-.05,ZS-.2)]
                f=[(sg*R0,0,ZS-.2),(sg*R0,T,ZS-.2),(sg*R0,T,ZS),(sg*R0,0,ZS)];b.face(f if sg<0 else f[::-1],BU)
        # gallery part: panel with the green cover beside the arcade, plain panel, corner pilaster [05]
        l=YA-YW
        with b.at(s*W,(YA+YW)/2,ZH,-90*s):
            k=-s        # local +x runs to the arcade on the left wall (s=-1), to the window on the right one
            f=lambda a,c:tuple(sorted((k*a,k*c)));h=l/2;P=sorted([f(-h,-h+.24),f(.30,.56)])
            for a,c in P:pil(b,a,c);b.box(a,c,-.02,0,ZS,ZM,VE,'nbt')
            ent(b,-h,h,P)
            for a,c in(f(-h+.24,.30),f(.56,h)):
                panel(b,a,c,.17,ZS-.20,(.13,.13,.15,.14),.12,VE,0,.2);plinth(b,a,c);panel(b,a,c,ZS,ZM,(.13,.13,.15,.13),.12,BR)
            a,c=f(.76,1.92);b.box(a,c,-.03,0,.60,1.62,'lho_dark','n');q(b,a+.02,c-.02,.62,1.60,LO,-.034)
# ================= back wall
def back_wall(b):
    p0,p1=R0,1.48
    with b.at(0,YB,ZH):
        bay_fields(b,(-S,0,S),W,.30,R0);P=[]
        for c in(-S,0,S):P+=[(c-p1,c-p0),(c+p0,c+p1)]
        P=[(-W,-W+.22)]+P+[(W-.22,W)]
        for a,c in P:pil(b,a,c,T=.30)
        for a,c in((-W,-S-p0),(-S+p0,-p0),(p0,S-p0),(S+p0,W)):ent(b,a,c,[t for t in P if t[0]>=a-.03 and t[1]<=c+.03],T0=.30 if a>-W else 0,T1=.30 if c<W else 0)
        for a,c in((-W+.22,-S-p1),(-S+p1,-p1),(p1,S-p1),(S+p1,W-.22)):panel(b,a,c,.17,ZS-.20,(.13,.13,.15,.14) if c-a>.8 else (.08,.08,.15,.14),.13 if c-a>.8 else .11,VE,0,.1 if a>0 else .55);plinth(b,a,c)
        for c in(-S,0,S):
            for sg in(-1,1):f=[(c+sg*R0,-.05,0),(c+sg*R0,.30,0),(c+sg*R0,.30,ZS),(c+sg*R0,-.05,ZS)];b.face(f if sg<0 else f[::-1],BU)
        # outer arches are blind: marble tympanum in a buff ring [02], a plain dark door under it (not seen in any photo)
        for c in(-S,S):
            n=24;A=lambda r,z0=0:[(c+r*math.cos(PI*i/n),.30,ZS+z0+r*math.sin(PI*i/n)) for i in range(n+1)]
            b.fill(A(R0),VE,[A(1.00,.05)[::1]]);b.fill(A(1.00,.05),BU,[A(.86,.12)]);b.fill(A(.86,.12),BR)
            with b.at(0,.30,0):
                b.sweep([(c-R0,0),(c+R0,0)],ENT,BU,False,ZS);w=.78;zt=2.45
                for a,d,e,f in((c-R0,c-w-.16,0,ZS-.2),(c+w+.16,c+R0,0,ZS-.2),(c-w-.16,c+w+.16,zt+.16,ZS-.2)):q(b,a,d,e,f,VE)
                for x0,x1,y in((0,.06,-.02),(.06,.16,-.04)):
                    for s in(-1,1):a,d=sorted((c+s*(w+x0),c+s*(w+x1)));b.box(a,d,y,.02,0,zt+x0,BU,'nbt')
                    b.box(c-w-x1,c+w+x1,y,.02,zt+x0,zt+x1,BU,'n')
                q(b,c-w,c+w,0,zt,DW,.015);b.box(c-.006,c+.006,.004,.015,0,zt,'lho_black','nbt')
                for s in(-1,1):
                    for za,zb in((.16,.95),(1.10,zt-.14)):
                        a,d=sorted((c+s*.12,c+s*.66));[b.box(*t,DW,'n') for t in((a,d,-.005,.015,zb-.03,zb),(a,d,-.005,.015,za,za+.03),(a,a+.03,-.005,.015,za+.03,zb-.03),(d-.03,d,-.005,.015,za+.03,zb-.03))]
                    b.ball(.024,c+s*.055,-.02,1.02,'lho_gilt',8)
        # iron grille of the middle arch [02 04]: cells .515 m with X and cross, open above the spring line
        y=.20;m='lho_iron';cw=.515;zz=[0,.10,.62,1.13,1.27,1.79,2.33,2.87,3.05]
        for i in range(-2,3):b.box(i*cw-cw*0-.022-(.0),i*cw+.022,y-.03,y+.03,0,3.08,m,'tb')
        xs=[-R0]+[i*cw for i in range(-2,3)]+[R0]
        for z in(.05,1.20,1.33+.46,2.33,2.87,3.06):b.box(-R0,R0,y-.025,y+.025,z-.022,z+.022,m,'we')
        for x0,x1 in zip(xs,xs[1:]):
            e=x0==-R0 or x1==R0
            for z0,z1 in((.07,.62),(.62,1.18),(1.22,1.77),(1.81,2.31),(2.35,2.85)):
                xm=(x0+x1)/2;zm=(z0+z1)/2
                if e:
                    X0,X1=(x1-cw,x1) if x0==-R0 else (x0,x0+cw);D=[]
                    for za,zb in((z0,z1),(z1,z0)):
                        t=lambda x:za+(zb-za)*(x-X0)/cw;D.append(((x0,t(x0)),(x1,t(x1))))
                else:D=[((x0,z0),(x1,z1)),((x0,z1),(x1,z0)),((xm,z0),(xm,z1))]
                D.append(((x0,zm),(x1,zm)))
                for p,r in D:
                    v=V((r[0]-p[0],0,r[1]-p[1]));n=V((-v.z,0,v.x)).normalized()*.010;a,c=V((p[0],y-.008,p[1])),V((r[0],y-.008,r[1]));b.face([a-n,c-n,c+n,a+n],m);b.face([a+n,c+n,c+n+V((0,.016,0)),a+n+V((0,.016,0))],m)
        # first shelves of the stacks behind it, dim, two tubes
        X,Y=2.3,4.6;Zc=4.55
        q(b,-X,X,0,Zc,'lho_white',Y);b.face([(-X,.30,Zc),(X,.30,Zc),(X,Y,Zc),(-X,Y,Zc)][::1],'lho_white');b.face([(-X,.30,0),(X,.30,0),(X,Y,0),(-X,Y,0)],TE)
        for s in(-1,1):
            f=[(s*X,.30,0),(s*X,Y,0),(s*X,Y,Zc),(s*X,.30,Zc)];b.face(f if s<0 else f[::-1],'lho_white');f=[(s*R0,.30,0),(s*X,.30,0),(s*X,.30,Zc),(s*R0,.30,Zc)];b.face(f if s<0 else f[::-1],'lho_white')
        n=24;pts=[(R0*math.cos(PI*i/n),.30,ZS+R0*math.sin(PI*i/n)) for i in range(n+1)]
        for y0 in(1.3,2.4,3.5):
            for s in(-1,1):
                x0,x1=sorted((s*.55,s*2.1))
                for z in(.12,.52,.92,1.32,1.72,2.12):q(b,x0,x1,z,z+.4,I_+'books',y0,[(.1*z+.07*y0,0 if int(z*2.5)%2 else .5),(.1*z+.07*y0+(x1-x0)/2,0 if int(z*2.5)%2 else .5),(.1*z+.07*y0+(x1-x0)/2,.5 if int(z*2.5)%2 else 1),(.1*z+.07*y0,.5 if int(z*2.5)%2 else 1)])
                b.box(x0-.02,x1+.02,y0-.02,y0+.4,2.52,2.56,'lho_grey','');b.box(s*.55-.02,s*.55+.02,y0-.02,y0+.4,0,2.52,'lho_grey','tb');b.box(x0,x1,y0-.02,y0,.0,.12,'lho_grey','tb')
        for y0 in(1.0,2.9):b.box(-.62,.62,y0-.05,y0+.05,Zc-.10,Zc-.05,'lho_tube','t');b.box(-.64,.64,y0-.07,y0+.07,Zc-.05,Zc,'lho_white','t')
kit.SIZE[I_+'books']=2.
# ================= stair, pit, balustrades, floors
def stairs(b,R):
    X=S-R0;zc=ZH            # half width of the pit
    # hall floor and galleries
    F=lambda x0,x1,y0,y1:b.face([(x0,y0,ZH),(x1,y0,ZH),(x1,y1,ZH),(x0,y1,ZH)],FL)
    F(-W,W,YT,YB)
    for s in(-1,1):
        a,c=sorted((s*R0,s*W));F(a,c,YA,YT);a,c=sorted((s*X,s*W));F(a,c,YW,YA)
        a,c=sorted((s*W,s*(W+WT)));F(a,c,YC-R0,YC+R0)
    F(-R0,R0,YB,YB+.30);[F(c-R0,c+R0,YB,YB+.315) for c in(-S,S)]
    # flight: 9 risers between the side walls, then 8 wide ones in front of the end blocks
    yr=[YT-TR*i for i in range(NR)];zt=[ZH-RI*i for i in range(NR+1)];YK=yr[8]
    for i in range(NR):
        hw=R0;y=yr[i];n=.022;zu,zl=zt[i],zt[i+1];hi=hw
        b.face([(-hi,y,zl),(hi,y,zl),(hi,y,zu-.035),(-hi,y,zu-.035)],ST);b.face([(-hi,y-n,zu-.035),(hi,y-n,zu-.035),(hi,y-n,zu),(-hi,y-n,zu)],ST);b.face([(-hi,y,zu-.035),(hi,y,zu-.035),(hi,y-n,zu-.035),(-hi,y-n,zu-.035)],ST)
        yb=yr[i-1] if i else YT;w=hw
        if i:b.face([(-w,y-n,zu),(w,y-n,zu),(w,yb,zu),(-w,yb,zu)],ST)
        else:b.face([(-w,y-n,zu),(w,y-n,zu),(w,y,zu),(-w,y,zu)],ST)
        if 0:
            for s in(-1,1):f=[(s*w,y-n,zu-.035),(s*w,yb,zu-.035),(s*w,yb,zu),(s*w,y-n,zu)];b.face(f if s>0 else f[::-1],ST);f=[(s*w,y,-1.5),(s*w,yb,-1.5),(s*w,yb,zu-.035),(s*w,y,zu-.035)];b.face(f if s>0 else f[::-1],AS)
    # end blocks
    zb=ZH-1.07
    for s in(-1,1):
        a,c=sorted((s*R0,s*1.72));b.box(a,c,YK,YA,zb-.07,zb,BU,'nbwe' if 0 else 'nb');b.box(a+.015*(s<0),c-.015*(s>0),YK+.015,YA,-1.5 if 0 else zt[9],zb-.07,AS,'nbt');b.box(a,c,YK,YA,-1.5,zt[9],AS,'tbn')
        # stepped cheek blocks beside the lower steps, two treads each (this part is below the edge of photo 02)
        a,c=sorted((s*R0,s*1.42));e=.02
        for k in range(4):
            y0,y1=yr[10+2*k]-.022 if k<3 else yr[16]-.22,YK+.02 if k==0 else yr[8+2*k]-.022;t_=zb-2*RI*k;b.box(a,c,y0,y1,-1.5,t_-.07,AS,'tb');b.box(a-e,c+e,y0-e,y1,t_-.07,t_,BU)
        x=s*R0;f=[(x,yr[6],zb-.02),(x,YA,zb-.02),(x,YA,zt[6]),(x,yr[6],zt[6])];b.face(f if s>0 else f[::-1],ST);f=[(x,yr[6]-.022,zt[6]-.035),(x,yr[6],zt[6]-.035),(x,yr[6],zt[6]),(x,yr[6]-.022,zt[6])];b.face(f if s>0 else f[::-1],ST)      # open end of the one tread above the end block
        # side walls of the flight under the arcade and in the hall
        x=s*R0;P=[(YK,zt[9]-.2),(YT,zt[9]-.2),(YT,ZH-.16),(YA,ZH-.16),(YA,zb),(YK,zb)];P=[(YA,zb-.6),(YT,zb-.6),(YT,ZH-.16),(YA,ZH-.16)];f=[(x,y,z) for y,z in P];b.face(f if s<0 else f[::-1],AS)
        f=[(x,YA,ZH-.16),(x,YT,ZH-.16),(x,YT,ZH-.03),(x,YA,ZH-.03)];b.face(f if s<0 else f[::-1],BU)
        # wall under the arcade beside the flight, opening to the way down
        a,c=sorted((s*R0,s*1.72));q(b,a,c,zb,ZH-.16,AS,YA);a,c=sorted((s*1.72,s*X));q(b,a,c,1.43,ZH-.16,AS,YA)
        a,c=sorted((s*R0,s*X));b.box(a,c,YA-.004,YA,ZH-.16,ZH-.03,BU,'nwe')
        # pit side walls
        for p,(y0,y1) in((s*X,(YW-.03,YA+.01)),):
            f=lambda z0,z1,m,x=p:(lambda t:b.face(t if s<0 else t[::-1],m))([(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]);f(-1.5,ZH-.16,AS);f(ZH-.16,ZH-.03,BU,p-s*.004)
        # moulding at floor level and curb: pit side, front between the piers, along the flight
        CU=[(0,-.03),(.03,-.03),(.03,0),(.012,.02),(.012,.03)]
        o=[(s*X,YW),(s*X,YA),(s*R0,YA),(s*R0,YT)];o=[(x,y) for x,y in o];b.sweep(o if s<0 else o[::-1],[(-.0,-.03),(.03,-.03),(.03,-.005),(.012,.012),(0,.012)],BU,False,ZH)
        cz=.18;a,c=sorted((s*X,s*(X+.26)));b.box(a,c,YW,YA,ZH,ZH+cz+.03,BU,'bns');a,c=sorted((s*(R0+PW),s*(X-PW)));b.box(a,c,YA+.0,YH-.06,ZH,ZH+cz,BU,'bwe')
        a,c=sorted((s*(R0+.07),s*(R0+.36)));b.box(a,c,YH,YT-.24,ZH,ZH+cz,BU,'bs')
        # cap rails
        RA=[(0,.88),(.012,.88),(.012,.90),(.035,.918),(.045,.93),(.045,.970),(.035,.98),(0,.98)]
        def rail(x0,x1,y0,y1,along,dz=0):
            zh=ZH;ZH_=zh+dz
            x0,x1=sorted((x0,x1));b.face([(x0,y0,ZH_+.88),(x0,y1,ZH_+.88),(x1,y1,ZH_+.88),(x1,y0,ZH_+.88)],BU);b.face([(x0,y0,ZH_+.98),(x1,y0,ZH_+.98),(x1,y1,ZH_+.98),(x0,y1,ZH_+.98)],BU)
            for p in(([(x0,y1),(x0,y0)],[(x1,y0),(x1,y1)]) if along=='y' else ([(x0,y0),(x1,y0)],[(x1,y1),(x0,y1)])):b.sweep(p,RA,BU,False,ZH_)
        rail(s*(X+.0),s*(X+.20),YW,YA,'y',.03);rail(s*(R0+PW),s*(X-PW),YA+.05,YA+.25,'x');rail(s*(R0+.12),s*(R0+.32),YH,YT-.24,'y')
        n=27;gw=S-2*R0-2*PW;[R.put('bal',s*(X+.10),YW+(YA-YW)*(i+.5)/n,ZH+cz+.03) for i in range(n)];[R.put('bal',s*(R0+PW+gw*(i+.5)/7),YA+.15,ZH+cz) for i in range(7)];[R.put('bal',s*(R0+.22),YH+.03+(YT-.24-YH-.03)*(i+.5)/6,ZH+cz) for i in range(6)]
        # newel with sunk panels
        a,c=sorted((s*(R0+.10),s*(R0+.34)));y0,y1=YT-.24,YT;b.box(a,c,y0,y1,ZH+.16,ZH+.93,BU,'tb');around(b,a,c,y0,y1,[(.025,0),(.025,.13),(.010,.15),(0,.16)],BU,ZH);around(b,a,c,y0,y1,[(0,.90),(.012,.90),(.012,.93),(.035,.95),(.045,.97),(.045,1.015),(.032,1.03),(0,1.035)],BU,ZH);b.face([(a,y0,ZH+1.035),(c,y0,ZH+1.035),(c,y1,ZH+1.035),(a,y1,ZH+1.035)],BU)
        with b.at((a+c)/2,y1,ZH,180):
            for t in((-.075,.075,-.006,0,.80,.812),(-.075,.075,-.006,0,.25,.262),(-.075,-.063,-.006,0,.262,.80),(.063,.075,-.006,0,.262,.80)):b.box(*t,'lho_bal2','n')
        R.put('pothos',(a+c)/2,(y0+y1)/2,ZH+1.035,0 if s<0 else 200)
        # landing and the way down: 9 steps to a plain door (only the dark openings are in the photo)
        a,c=sorted((s*1.42,s*X));ys=2.30;n=9;rr,tt=.165,.25
        b.face([(a,YW,0),(c,YW,0),(c,ys,0),(a,ys,0)],ST)
        for i in range(n):
            y=ys+tt*i;z=-rr*i;b.face([(c,y,z-rr),(a,y,z-rr),(a,y,z),(c,y,z)],ST);ye=y+tt if i<n-1 else 6.2;b.face([(a,y,z-rr),(c,y,z-rr),(c,ye,z-rr),(a,ye,z-rr)],ST)
        z=-rr*n;f=[(s*X,YA,z),(s*X,6.2,z),(s*X,6.2,1.43),(s*X,YA,1.43)];b.face(f if s<0 else f[::-1],'lho_down');f=[(s*1.72,YA,z),(s*1.72,6.2,z),(s*1.72,6.2,1.43),(s*1.72,YA,1.43)];b.face(f if s>0 else f[::-1],'lho_down')
        a,c=sorted((s*1.72,s*X));b.face([(a,YA,1.43),(a,6.2,1.43),(c,6.2,1.43),(c,YA,1.43)],'lho_down');q(b,a,c,z,1.43,'lho_down',6.2);b.box(a+.14,c-.14,6.17,6.2,z,z+2.1,DW,'nb')
        R.put('urn',s*X,YA-1.87,ZH-.65,-90*s,.93)
        # cover strip in the corner of the pit
        b.box(*sorted((s*(X-.035),s*X)),YA-.035,YA,1.43 if 0 else -1.0,ZH-.17,AS,'nb'+('e' if s>0 else 'w'))
    b.face([(-1.42,.0,0),(1.42,.0,0),(1.42,yr[16],0),(-1.42,yr[16],0)],ST);b.box(-.62,.62,.42,1.22,0,.012,'lho_dark','b')
# ================= ceilings
def ceilings(b,R):
    with b.at(0,0,ZH):
        # marble moulding, plaster frieze, dentils and cornice of the hall [03]
        M_=[(0,ZM),(.022,ZM),(.022,ZM+.05),(.032,ZM+.06),(.032,ZM+.13),(.05,ZM+.17),(.05,ZF),(0,ZF)];ceiling_cornice(b,-W,W,YH,YB,M_,VE)
        ceiling_cornice(b,-W,W,YH,YB,[(0,ZF),(0,5.13)],'lho_plaster');ceiling_cornice(b,-W,W,YH,YB,[(0,5.13),(.02,5.13),(.03,5.155),(.03,5.21),(.055,5.225),(.055,5.30),(.20,5.31),(.20,5.36),(.225,5.375),(.26,5.43),(.30,5.47),(.30,5.50),(.27,5.50),(.27,5.44),(0,5.44)],'lho_plaster')
        def teeth(x0,x1,z0,z1,out,back,pitch,w):
            per=[((-W,YH),(0,1),YB-YH,(1,0)),((-W,YB),(1,0),2*W,(0,-1)),((W,YB),(0,-1),YB-YH,(-1,0)),((W,YH),(-1,0),2*W,(0,1))]
            for (px,py),(dx,dy),L,(nx,ny) in per:
                L2=L-2*back;n=round(L2/pitch)
                for i in range(n):
                    t=back+L2*(i+.5)/n;P=[]
                    for u,v in((-w/2,back),(w/2,back),(w/2,out),(-w/2,out)):P.append((px+dx*(t+u)+nx*v,py+dy*(t+u)+ny*v))
                    A,B_,C,D=P;b.face([(*D,z0),(*C,z0),(*C,z1),(*D,z1)],'lho_plaster') if 0 else None
                    F=lambda a,c:b.face([(*a,z0),(*c,z0),(*c,z1),(*a,z1)],'lho_plaster');F(C,D);F(B_,C);F(D,A);b.face([(*A,z0),(*B_,z0),(*C,z0),(*D,z0)],'lho_plaster')
        teeth(0,0,5.235,5.31,.165,.055,.265,.11);teeth(0,0,5.16,5.208,.055,.03,.088,.05)
        # cove
        n=10;P=[(1.15*(1-math.cos(PI/2*i/n)),5.44+(ZC-5.44)*math.sin(PI/2*i/n)) for i in range(n+1)];k=len(b.sm);ceiling_cornice(b,-W,W,YH,YB,P,'lho_white');b.sm[k:]=[True]*(len(b.sm)-k)
        # laylight 7.35 x 3.05 m: 2+6+2+6+2 by 2+3+2 panes [02 03]
        LX,LY=3.68,1.525;x0,x1,y0,y1=-LX,LX,YC-LY,YC+LY;A=(-W+1.15,W-1.15,YH+1.15,YB-1.15)
        for a,c,d,e in((A[0],A[1],A[2],y0),(A[0],A[1],y1,A[3]),(A[0],x0,y0,y1),(x1,A[1],y0,y1)):b.face([(a,d,ZC),(a,e,ZC),(c,e,ZC),(c,d,ZC)],'lho_white')
        ceiling_cornice(b,x0,x1,y0,y1,[(-.10,ZC-.0),(-.10,ZC-.03),(-.06,ZC-.045),(-.02,ZC-.045),(-.0,ZC-.02)],'lho_white')
        gx=[2,6,2,6,2];gy=[2,3,2];B_=.075;px=(2*LX-6*B_)/18;py=(2*LY-4*B_)/7;zg=ZC+.03;rd=random.Random(3);g='lho_gilt'
        def bar(a,c,d,e,z0,z1):b.box(a,c,d,e,z0,z1,g,'t')
        yy=y0
        ceiling_cornice(b,x0,x1,y0,y1,[(0,ZC-.02),(0,zg)],g)
        cx=x0;XS=[]
        for i,n_ in enumerate(gx):
            bar(cx,cx+B_,y0,y1,ZC-.035,zg);cx+=B_;XS.append((cx,cx+n_*px,n_));cx+=n_*px
        bar(cx,cx+B_,y0,y1,ZC-.035,zg);cy=y0;YS=[]
        for n_ in gy:bar(x0,x1,cy,cy+B_,ZC-.030,zg);cy+=B_;YS.append((cy,cy+n_*py,n_));cy+=n_*py
        bar(x0,x1,cy,cy+B_,ZC-.030,zg)
        for i,(a,c,nx_) in enumerate(XS):
            for j,(d,e,ny_) in enumerate(YS):
                for u in range(nx_):
                    for v in range(ny_):b.face([(a+u*px,d+v*py,zg),(a+u*px,d+(v+1)*py,zg),(a+(u+1)*px,d+(v+1)*py,zg),(a+(u+1)*px,d+v*py,zg)],'lho_pane3' if i==0 or i==1 and (u<2 or j==0 and u<4) else 'lho_pane2' if i==1 and u<5 or (u*7+v*5+i*3+j)%13==0 or i==4 else 'lho_pane')
                for u in range(1,nx_):b.box(a+u*px-.009,a+u*px+.009,d,e,ZC+.005,zg,g,'tns')
                for v in range(1,ny_):b.box(a,c,d+v*py-.009,d+v*py+.009,ZC+.008,zg,g,'twe')
                if nx_==2 and ny_==2:
                    for p,r in(((a,d),(c,e)),((a,e),(c,d))):
                        t=V((r[0]-p[0],r[1]-p[1],0)).normalized();n=V((-t.y,t.x,0))*.009;P0,P1=V((*p,ZC+.002)),V((*r,ZC+.002));b.face([P0-n,P0+n,P1+n,P1-n],g)
        for s in(-1,1):R.put('cassette',s*2.65,YB-1.75,ZH+ZC)
        R.put('smoke',0,YC-LY-.75,ZH+ZC)
        # gallery ceiling: plain, white cornice, a shallow band over each pit edge [05]
        b.face([(-W,YW,ZG),(-W,YA,ZG),(W,YA,ZG),(W,YW,ZG)],'lho_white');ceiling_cornice(b,-W,W,YW,YA,[(0,ZM),(.02,ZM),(.02,ZM+.05),(.05,ZM+.07),(.05,ZM+.12),(.12,ZM+.17),(.16,ZM+.22),(.16,ZG)],'lho_white')
        for s in(-1,1):b.box(*sorted((s*2.9,s*3.35)),YW+.16,YA-.16,ZG-.06,ZG,'lho_white','tns')
        # chain of the lantern
        yl=YL;b.lathe([(.055,ZG-.05),(.05,ZG-.02),(.02,ZG)][::1],'lho_iron',10,0,yl)
        z=ZL+.80
        while z<ZG-.05:
            i=round((z-ZL)/.05);d=(.013,0) if i%2 else (0,.013)
            for s in(-1,1):b.box(s*d[0]-.004,s*d[0]+.004,yl+s*d[1]-.004,yl+s*d[1]+.004,z,z+.055,'lho_iron','tb')
            z+=.05
# ================= rooms behind the side arches (only what 03 shows through them)
def beyond(b,R):
    for s in(-1,1):
        with b.at(s*(W+WT),YC,ZH,-90*s):
            w,D,h=3.1,7.0,5.0;b.face([(-w,0,0),(w,0,0),(w,D,0),(-w,D,0)],TE);b.face([(-w,0,h),(-w,D,h),(w,D,h),(w,0,h)],'lho_white')
            for a in(-1,1):
                f=[(a*w,0,0),(a*w,D,0),(a*w,D,h),(a*w,0,h)];b.face(f if a<0 else f[::-1],'lho_white')
            n=24;arc_=[(R0*math.cos(PI*i/n),ZS+R0*math.sin(PI*i/n)) for i in range(n+1)];o=[(-w,0),(-R0,0)]+arc_[::-1]+[(R0,0),(w,0),(w,h),(-w,h)];b.fill([(x,0,z) for x,z in o][::-1],'lho_white')
            b.sweep([(-w,0),(-w,D),(w,D),(w,0)],[(0,h-.42),(.03,h-.42),(.03,h-.30),(.10,h-.25),(.10,h-.18),(.22,h-.08),(.25,h)],'lho_white')
            # end wall: window with drawn curtain, near-black cases on both sides
            rr=1.05;zs=3.05;y=D;A=[(rr*math.cos(PI*i/n),zs+rr*math.sin(PI*i/n)) for i in range(n+1)];O=[((rr+.16)*math.cos(PI*i/n),zs+(rr+.16)*math.sin(PI*i/n)) for i in range(n+1)]
            b.fill([(x,y,z) for x,z in [(-w,0),(-rr-.16,0)]+O[::-1]+[(rr+.16,0),(w,0),(w,h),(-w,h)][::1]][::1][::-1],'lho_white');b.at(0,D,0);bow(b,0,zs,[(rr,0),(rr,-.06),(rr+.16,-.06),(rr+.16,0)],'lho_door');b.pop()
            for a in(-1,1):b.box(*sorted((a*rr,a*(rr+.16))),y-.06,y,0,zs,'lho_door','ntb')
            with b.at(0,D-.08,0):
                m=56;P=[]
                for i in range(m+1):u=-1+2*i/m;x=u*rr*1.0;P.append((x,.035*math.sin(i*1.35)+.02*math.sin(i*.6),.62+.05*math.sin(i*.35)+(.06 if abs(u)<.06 else 0),zs+math.sqrt(max(0,rr*rr-x*x))))
                for i in range(m):
                    p,r=P[i],P[i+1];lit=.18<abs(p[0])<.80
                    if lit:zm=3.75-abs(p[0])*.5;zl=1.05+.1*math.sin(i);[b.face([(p[0],p[1],g0),(r[0],r[1],g0),(r[0],r[1],g1),(p[0],p[1],g1)],mm,None,True) for g0,g1,mm in((p[2],zl,'lho_curt'),(zl,zm,'lho_curl' if i%5 in(0,1) else 'lho_curt'))];b.face([(p[0],p[1],zm),(r[0],r[1],zm),(r[0],r[1],r[3]),(p[0],p[1],p[3])],'lho_curt',None,True)
                    else:b.face([(p[0],p[1],p[2]),(r[0],r[1],r[2]),(r[0],r[1],r[3]),(p[0],p[1],p[3])],'lho_curt' if i%3 else 'lho_curt2',None,True)
            q(b,-rr,rr,0,.75,DW,D-.03)
            for a in(-1,1):
                x0,x1=sorted((a*(rr+.16),a*w));q(b,x0,x1,0,3.0,DW,D-.35);b.face([(x0,D-.35,3.0),(x1,D-.35,3.0),(x1,D,3.0),(x0,D,3.0)],DW);f=[(a*(rr+.16),D-.35,0),(a*(rr+.16),D,0),(a*(rr+.16),D,3.0),(a*(rr+.16),D-.35,3.0)];b.face(f if a>0 else f[::-1],DW);b.sweep([(x0,D-.35),(x1,D-.35)],[(0,2.86),(.03,2.88),(.06,2.95),(.06,3.0),(0,3.0)],'lho_door')
                n_=4;p=(x1-x0)/n_
                for i in range(n_):
                    for z0,z1 in((.15,.52),(.55,.92),(1.05,1.36),(1.40,1.72),(1.76,2.08),(2.12,2.42),(2.46,2.76)):q(b,x0+i*p+.04,x0+i*p+p/2-.015,z0,z1,'lho_black' if z0>1 else 'lho_door',D-.356);q(b,x0+i*p+p/2+.015,x0+(i+1)*p-.04,z0,z1,'lho_black' if z0>1 else 'lho_door',D-.356)
            for i in range(14):b.box(-.40+i*.058,-.36+i*.058,D-.20,D-.08,.08,.66,'lho_case','b')
            for y in(2.2,5.0):b.box(-.62,.62,y-.06,y+.06,h-.12,h-.07,'lho_tube','t');b.box(-.64,.64,y-.08,y+.08,h-.07,h,'lho_white','t');x_=(s*(W+WT+y));R.lamp((x_,YC,ZH+h-.16),85,(.12,1.2),4900,'area')
        # rope posts across the arch: the reading rooms are scenes of their own
        R.put('post',s*(W+.18),YC-.79,ZH,90)
def desk(b,R):
    """service desk with round ends before the grille [02]"""
    yf,yb,hw,h=YB-1.45,YB-.95,1.45,.80;m=DK;n=10;P=[(-hw+(-1)*(yb-yf)/1*math.sin(PI*i/n),yb-(yb-yf)*(1-math.cos(PI*i/n))/2*2 if 0 else (yf+yb)/2+(yb-yf)/2*math.cos(PI*i/n)) for i in range(n+1)]
    r=(yb-yf)/2;cy=(yf+yb)/2;P=[(-hw-r*1.3*math.sin(PI*i/n),cy+r*math.cos(PI*i/n)) for i in range(n+1)]+[(hw+r*1.3*math.sin(PI*i/n),cy-r*math.cos(PI*i/n)) for i in range(n+1)]
    b.prism(P,ZH+.08,ZH+h-.04,m,False);b.prism([(x*.985,cy+(y-cy)*.93) for x,y in P],ZH,ZH+.08,'lho_black',False);b.prism([(x*1.012,cy+(y-cy)*1.05) for x,y in P],ZH+h-.04,ZH+h,'lho_case',True)
    b.box(-hw+.1,hw-.1,yf-.012,yf,ZH+.14,ZH+h-.09,'lho_black','n');b.face([(.62,yf-.016,ZH+.36),(1.20,yf-.016,ZH+.36),(1.20,yf-.016,ZH+.62),(.62,yf-.016,ZH+.62)],N_+'led',[(0,0),(1,0),(1,1),(0,1)])
    z=ZH+h;R.put('monitor',-.42,cy-.02,z,0);b.box(-1.05,-.70,cy-.10,cy-.09,z,z+.26,'lho_paper');b.box(.02,.34,cy-.08,cy+.12,z,z+.10,'lho_card');b.box(.08,.30,cy-.06,cy+.10,z+.10,z+.13,'lho_paper')
    b.box(.46,.70,cy-.12,cy+.08,z,z+.13,'lho_card');b.box(.74,.92,cy-.10,cy+.08,z,z+.22,'lho_card');b.box(1.18,1.40,cy-.08,cy+.10,z,z+.04,'lho_paper')
    b.box(-2.55,-2.02,yf+.02,yf+.50,ZH,ZH+.62,'lho_oak','tb');b.face([(-2.55,yf+.02,ZH+.60),(-2.02,yf+.02,ZH+.60),(-2.02,yf+.50,ZH+.60),(-2.55,yf+.50,ZH+.60)],'lho_soil');R.put('pothos',-2.36,yf+.26,ZH+.50,40,1.25);R.put('pothos',-2.18,yf+.28,ZH+.50,170,1.15)
def build():
    R=Room('lib_old_hall','老图书馆中厅',spawn=(0,1.87,.153,0))
    for n,f in(('window_wall',window_wall),('arcade',arcade),('side',side_walls),('back',back_wall)):b=B(n);f(b);R.add(b)
    for n,f in(('outside',outside),('stair',stairs),('ceil',ceilings),('beyond',beyond),('desk',desk)):b=B(n);f(b,R);R.add(b)
    b=B('door_floor');b.face([(-.755,-.0,.0),(.755,0,0),(.755,.001,0),(-.755,.001,0)],ST);R.add(b)
    R.put('lantern',0,YL,ZH+ZL)
    for s in(-1,1):
        R.put('vitrine',s*2.02,YH+.47,ZH,180);R.put('vitrine',s*4.0,YW+.50,ZH,180);R.put('palm',s*2.86,YH+.40,ZH,70 if s>0 else 200)
    R.put('ext',1.10,.62,0,20);R.put('ext',1.32,.60,0,-15);R.put('cam',-W+.0,YH+.32,ZH+4.98,90);R.put('cam',W,YB-.32,ZH+4.98,-90)
    # light: cove strips, laylight, lantern, urns, stacks
    zl=ZH+5.52
    for s in(-1,1):R.lamp((s*(W-.16),YC,zl),150,(YB-YH-.5,.12),3700,'area',(-s*.55,0,1),COVE)
    R.lamp((0,YB-.16,zl),225,(2*W-.5,.12),3700,'area',(0,-.55,1),COVE);R.lamp((0,YH+.16,zl),225,(2*W-.5,.12),3700,'area',(0,.55,1),COVE)
    R.lamp((0,YC,ZH+ZC-.06),230,(7.2,2.9),4700,'area',color=(1.,.95,.85))
    R.lamp((0,YL,ZH+ZL+.14),16,.12,3000)
    for s in(-1,1):R.lamp((s*(S-R0-.25),YA-1.87,ZH-.53),6,.12,3300)
    for y in(1.0,2.9):R.lamp((0,YB+y,ZH+4.40),20,(1.2,.1),4300,'area')
    for c in(-S,0,S):R.window([(c+1.0,YW-.02 if 0 else YW+.02,ZH+.82),(c-1.0,YW+.02,ZH+.82),(c-1.0,YW+.02,ZH+3.95),(c+1.0,YW+.02,ZH+3.95)],.62)
    R.exit(-.75,.75,0,.62,0)
    # views
    R.view('梯下仰望',(0,.55,1.6),(0,6.2,3.5),74);R.view('回望大门',(0,10.62,ZH+1.6),(0,YW,ZH+1.6),35);R.view('大厅',(-2.9,YB-.75,ZH+1.6),(1.2,YW,ZH+2.2),66);R.view('侧拱',(-W+.75,YC,ZH+1.6),(W,YC,ZH+2.2),62);R.view('服务台',(1.9,YH+1.9,ZH+1.6),(-.6,YB,ZH+1.7),60);R.view('廊上',(-4.9,1.35,ZH+1.6),(2.6,7.5,ZH+2.1),66)
    return R
