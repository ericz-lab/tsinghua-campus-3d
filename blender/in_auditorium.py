"""Tsinghua Grand Auditorium, inside, state of 2021 to now: foyer behind the three bronze doors, hall with stage, U-shaped balcony and its two stairs.
Written in the survey frame of research/in_auditorium.md (origin under the dome centre, main front at -y, z=0 = foyer floor); everything is shifted by D so that the middle bronze door stands in y=0.
Arms are written once in a frame whose +y runs outwards (N: rot 0, E: -90, S: 180, W = the E arm mirrored)."""
from inkit import *
import random
D=21.7
T_='in_auditorium_'
BR,HB,AB,WB,OAK,STG,MAH,PLY,VEN,PUR,CAR,TER,CRE,GRE,WAL,REL,CAV,SLA,FCR=[T_+n for n in 'brick herring archb white oak stage maho ply veneer purple carpet terrazzo cream green wall relief carve slat fcream'.split()]
for n,k in((BR,2.4),(HB,2.6),(AB,2.6),(WB,1.6),(OAK,2.4),(STG,2.),(MAH,1.2),(PLY,.9),(VEN,.9),(PUR,1.),(CAR,1.2),(TER,1.6),(CRE,5.),(GRE,7.),(WAL,4.),(REL,1.4),(CAV,.5),(SLA,1.),(FCR,5.)):kit.SIZE[n]=k
PLAIN.update({'aud_bal':((.29,.35,.31),.45,0),'aud_bald':((.17,.21,.185),.45,0),'aud_panel':((.74,.74,.76),.6,0),'aud_soffit':((.70,.70,.67),.7,0),'aud_beam':((.56,.60,.52),.55,0),
 'aud_steel':((.018,.02,.022),.45,.3),'aud_black':((.012,.012,.013),.6,0),'aud_led':((.013,.017,.023),.75,0),'aud_mesh':((.02,.02,.021),.9,0),'aud_grey':((.42,.42,.42),.5,.1),
 'aud_pink':((.37,.235,.20),.9,0),'aud_pinkd':((.31,.19,.16),.9,0),'aud_orange':((.29,.155,.075),.9,0),'aud_tan':((.27,.215,.15),.9,0),'aud_yellow':((.80,.67,.17),.85,0),'aud_tand':((.17,.125,.075),.9,0),'aud_tarp':((.02,.024,.032),.45,0),'aud_cover':((.16,.008,.016),.85,0),
 'aud_door':((.024,.015,.017),.42,0),'aud_doorp':((.088,.066,.073),.5,0),'aud_oval':((.30,.33,.33),.25,0),'aud_seam':((.09,.028,.06),.9,0),'aud_frost':((.36,.40,.40),.3,0),'aud_wood':((.23,.075,.032),.3,0),'aud_nose':((.17,.062,.024),.28,0),
 'aud_pot':((.78,.78,.76),.35,0),'aud_leaf':((.05,.15,.03),.5,0),'aud_leafd':((.03,.085,.025),.5,0),'aud_soil':((.03,.02,.015),.9,0),'aud_glassf':((.012,.055,.055),.06,0),'aud_joint':((.30,.33,.33),.35,.6),
 'aud_tape':((.62,.48,.05),.6,0),'aud_tag':((.02,.16,.08),.5,0),'aud_stone':((.20,.18,.155),.8,0),'aud_bronze':((.032,.028,.028),.42,.3),'aud_darkin':((.02,.018,.016),.9,0),'aud_mat':((.30,.025,.02),.95,0),'aud_disc':((.75,.74,.72),.5,0),'aud_red':((.28,.02,.03),.5,0),'aud_rail':((.055,.022,.014),.35,0),'aud_desk':((.50,.27,.11),.4,0),'aud_screen':((.34,.34,.34),.7,0)})
EMIT.update({'aud_warm':((1,.80,.50),14.),'aud_down':((1,.80,.52),9.),'aud_flat':((.93,.97,1.),10.),'aud_globe':((1,.88,.68),6.),'aud_exit':((.05,.9,.35),2.2),'aud_lit':((1,.88,.68),.8)})
FAN={}
R_=random.Random(3)
FL=-2.09;ZS=4.58;RA,RO,RV=9.12,10.22,9.37   # stalls floor, spring line, arch intrados, arch extrados, vaults
Y0,YB,LE,LN=9.12,10.37,14.225,14.43         # arch front, arch back, end wall E/W, end wall N/S
AW=.56                                      # half width of the centre aisle
SP=.575                                     # pitch of the stalls chairs
STF=-1.13                                   # stage floor
rowy=lambda k:2.74-.94*k
rowz=lambda k:FL+max(0,k-1)*2.09/15
class BB(B):
    """builder in the survey frame; faces stay turned the right way when a frame is mirrored"""
    def __init__(s,n):B.__init__(s,n);s.push(Matrix.Translation((0,D,0)));s.ch={}
    def face(s,pts,m,uv=None,smooth=False):
        if s.M[-1].determinant()<0:pts=list(pts)[::-1];uv=list(uv)[::-1] if uv else None
        if smooth:   # curved surfaces are kept apart (by key), so that their normals do not bend at the edges to flat faces
            k=int(smooth);c=s.ch.get(k) or s.ch.setdefault(k,B(f'{s.name}_{k}'));c.M=[s.M[-1]];c.face(pts,m,uv,True)
        else:B.face(s,pts,m,uv,False)
    def all(s):return [q for q in(s,*s.ch.values()) if q.f]
    def mir(s):s.push(Matrix.Scale(-1,4,(1,0,0)));return s
def guard(b,p,q,m='aud_steel'):
    """line without area (nothing to see) that the walk map takes for a rail: a floor near a wall is stored as floor+.9, so an unguarded drop of .66-1.5 m would let the visitor step out over the furniture below"""
    p,q=V(p),V(q);n=max(1,math.ceil((q-p).length/1.5))
    for i in range(n):a,c=p.lerp(q,i/n),p.lerp(q,(i+1)/n);b.face([a,c,(a+c)/2],m,[(0,0),(1,0),(.5,0)])
def quad(b,x0,x1,z0,z1,y,m,uv=None):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,uv)
def sign(b,x,z,w,h,y,m):quad(b,x-w/2,x+w/2,z-h/2,z+h/2,y,m,[(0,0),(1,0),(1,1),(0,1)])
def hor(b,x0,x1,y0,y1,z,m,up=True):
    p=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)];b.face(p if up else p[::-1],m)
def disc(b,x,z,rx,rz,y,m,n=20):b.fill([(x+rx*math.cos(2*math.pi*i/n),y,z+rz*math.sin(2*math.pi*i/n)) for i in range(n)],m)
def ring(b,x,z,r0,r1,y,m,a0=0,a1=180,n=20,dep=0):
    P=lambda r,i:(x+r*math.cos(math.radians(a0+(a1-a0)*i/n)),z+r*math.sin(math.radians(a0+(a1-a0)*i/n)))
    for i in range(n):
        a,c,d,e=P(r0,i),P(r1,i),P(r1,i+1),P(r0,i+1);b.face([(q[0],y,q[1]) for q in(a,c,d,e)],m)
        if dep:b.face([(a[0],y,a[1]),(e[0],y,e[1]),(e[0],y+dep,e[1]),(a[0],y+dep,a[1])],m)
def ext(b,prof,x0,x1,m,caps=True):
    """profile (out,z) seen from its x0 end, 'out' = towards the room (-y), extruded along x; listed top to bottom on the room side"""
    for (o0,z0),(o1,z1) in zip(prof,prof[1:]):b.face([(x0,-o1,z1),(x1,-o1,z1),(x1,-o0,z0),(x0,-o0,z0)],m)
def drape(b,u0,u1,zt,zb,y,m,amp=.07,pitch=.24,nz=3,flare=.0,seg=6):
    """pleated cloth hanging in the plane y; zt, zb = functions of u or numbers"""
    f=lambda q,u:q(u) if callable(q) else q;n=max(4,round((u1-u0)/pitch)*seg);ph=0;L=[]
    for i in range(n+1):
        u=u0+(u1-u0)*i/n;L.append((u,math.sin(ph)*(.75+.25*math.sin(i*.37+1.3))+.22*math.sin(2.3*ph+.6)));ph+=2*math.pi/seg*(1+.22*math.sin(i*.113))
    P=[]
    for j in range(nz+1):
        t=j/nz;P.append([(u,y+amp*w*(.55+(.45+flare)*t),f(zt,u)+(f(zb,u)-f(zt,u))*t) for u,w in L])
    for j in range(nz):
        for i in range(n):b.face([P[j+1][i],P[j+1][i+1],P[j][i+1],P[j][i]],m,None,True)
def leaf(b,x0,x1,z0,z1,y,m='aud_door',oval='aud_oval',h=1,t=.05,both=False):
    """one door leaf in the wall plane, h=+1: handle on its right edge"""
    b.box(x0,x1,y,y+t,z0,z1,m,'' if both else 'n');c=(x0+x1)/2;w=x1-x0
    for (yy,s) in((y,1),)+(((y+t,-1),) if both else ()):
        F=lambda q:q if s>0 else q[::-1];zc=z0+1.52
        N=20;P=lambda rx,rz,yo:[(c+rx*math.cos(2*math.pi*i/N),yy-s*yo,zc+rz*math.sin(2*math.pi*i/N)) for i in range(N)]
        o,i_=P(.125,.215,.012),P(.095,.18,.012)
        for k in range(N):b.face(F([i_[k],o[k],o[(k+1)%N],i_[(k+1)%N]]),'aud_rail')
        b.fill(F(P(.096,.181,.004)),oval)
        hx=(x1-.09) if h>0 else (x0+.09);b.box(hx-.018,hx+.018,min(yy-s*.075,yy-s*.045),max(yy-s*.075,yy-s*.045),z0+.88,z0+1.42,'aud_steel')
        for zz in(.93,1.37):b.box(hx-.014,hx+.014,min(yy,yy-s*.05),max(yy,yy-s*.05),z0+zz-.02,z0+zz+.02,'aud_steel','ns')
def fan(b,c,z,r,y,glass,fr='aud_rail',bars=7,dep=.05):
    """half-round fanlight with sunburst bars"""
    ring(b,c,z,r-.07,r,y,fr,n=24,dep=dep);b.box(c-r,c+r,y,y+dep,z-.04,z+.03,fr,'n')
    n=24;b.fill([(c+(r-.05)*math.cos(math.pi*i/n),y+dep,z+(r-.05)*math.sin(math.pi*i/n)) for i in range(n+1)],glass)
    for q in(.30,.62):ring(b,c,z,r*q-.012,r*q+.012,y+.015,fr,n=16)
    for i in range(1,bars+1):
        a=math.pi*i/(bars+1);p=(c+r*.30*math.cos(a),z+r*.30*math.sin(a));q=(c+(r-.06)*math.cos(a),z+(r-.06)*math.sin(a));dx,dz=-math.sin(a)*.011,math.cos(a)*.011
        b.face([(p[0]-dx,y+.015,p[1]-dz),(q[0]-dx,y+.015,q[1]-dz),(q[0]+dx,y+.015,q[1]+dz),(p[0]+dx,y+.015,p[1]+dz)][::-1],fr)
def dbl(b,c,w,z0,z1,y,m='aud_door',oval=None):
    """plain closed double door"""
    b.box(c-w/2,c-.006,y,y+.05,z0,z1,m,'n');b.box(c+.006,c+w/2,y,y+.05,z0,z1,m,'n')
    for s in(-1,1):
        x0,x1=sorted((c+s*.09,c+s*(w/2-.09)))
        for a,e in((.18,.95),(1.1,z1-z0-.14)):
            for p in((x0,x1,z0+a,z0+a+.025),(x0,x1,z0+e-.025,z0+e),(x0,x0+.025,z0+a,z0+e),(x1-.025,x1,z0+a,z0+e)):b.box(p[0],p[1],y-.012,y,p[2],p[3],m,'n')
        b.box(c+s*.06-.015,c+s*.06+.015,y-.05,y-.02,z0+.95,z0+1.2,'aud_grey')
    b.box(c-.006,c+.006,y+.03,y+.04,z0,z1,'aud_black','nsbt') if 0 else quad(b,c-.007,c+.007,z0,z1,y+.03,'aud_black')
# ================================================================ furniture
def seat():
    """tip-up chair of the stalls, faces +y, SP pitch; carries its left armrest"""
    b=B('seat');W=.248
    def slab(pts,y0,z0,t,m,mb,lean=0,sm=False):   # outline (x,h) in a plane leaning back
        c,s=math.cos(lean),math.sin(lean);F=lambda x,h,d:(x,y0-h*s+d*c,z0+h*c+d*s);A=[F(x,h,t) for x,h in pts];Bk=[F(x,h,0) for x,h in pts]
        b.fill(A[::-1],m);b.fill(Bk,mb)
        for i in range(len(pts)):j=(i+1)%len(pts);b.face([Bk[i],Bk[j],A[j],A[i]][::-1],m if mb==PLY and t>.05 else mb)
    def rr(w,h0,h1,r,n=3):return [(-w,h0),(w,h0)]+[(w-r+r*math.cos(math.pi/2*i/n),h1-r+r*math.sin(math.pi/2*i/n)) for i in range(n+1)]+[(-w+r-r*math.sin(math.pi/2*i/n),h1-r+r*math.cos(math.pi/2*i/n)) for i in range(n+1)]
    slab(rr(W,-.10,.50,.045),-.17,.42,.022,PLY,PLY,.20);slab(rr(W-.016,.0,.478,.045),-.148,.424,.07,PUR,PUR,.20)
    c,s=math.cos(.2),math.sin(.2)
    for h in(.24,.33,.42):b.face([(W-.02,-.148-h*s+.0712*c,.424+h*c+.0712*s),(-W+.02,-.148-h*s+.0712*c,.424+h*c+.0712*s),(-W+.02,-.148-(h+.006)*s+.0712*c,.424+(h+.006)*c+.0712*s),(W-.02,-.148-(h+.006)*s+.0712*c,.424+(h+.006)*c+.0712*s)],'aud_seam')
    # tipped-up seat: perforated plywood to the front, narrower at the foot, cushion behind it
    slab([(-.175,0),(.175,0),(.238,.34),(-.238,.34)],.17,.205,.014,PLY,PLY,-.10);slab([(-.17,.03),(.17,.03),(.236,.365),(-.236,.365)],.075,.215,.092,PUR,PUR,-.10)
    for sx in(-1,1):
        for i in range(2):
            for j in range(5):h=.07+.05*j;x=sx*(.135+.035*i+.09*(h-.07));y=.17+h*.0998+.0155;z=.205+h*.995;b.face([(x+.006,y,z-.008),(x-.006,y,z-.008),(x-.006,y+.0016,z+.008),(x+.006,y+.0016,z+.008)],'aud_black')
    y=.205;b.box(-.06,.06,.16,.202,.17,.30,'aud_black','b')
    b.face([(.012,-.17-.445*s-.003,.42+.445*c),(-.012,-.17-.445*s-.003,.42+.445*c),(-.012,-.17-.47*s-.003,.42+.47*c),(.012,-.17-.47*s-.003,.42+.47*c)][::-1],'aud_red')
    side(b,-SP/2)
    b.lathe([(.125,0),(.125,.018),(.06,.035),(.055,.22)],'aud_black',10,0,.04);b.box(-W+.02,W-.02,-.10,.10,.20,.235,'aud_black')
    return b.build()
def gseat():
    """compact chair of the balconies, faces +y: the tipped-up plywood seat hides most of the back, only a purple rim shows above it (photo 04)"""
    b=B('gseat');W=.235
    b.box(-W,W,-.17,-.15,.30,.84,PLY);b.box(-W+.008,W-.008,-.15,-.075,.34,.855,PUR,'s')
    b.box(-W+.01,W-.01,-.07,.02,.27,.70,PUR);b.box(-W+.004,W-.004,.02,.036,.25,.715,PLY,'')
    b.box(-W-.02,-W-.004,-.16,.03,.42,.52,'aud_black')
    for x in(-.17,.17):b.box(x-.02,x+.02,-.12,-.05,0,.30,'aud_black','b')
    return b.build()
def tarp():
    """equipment under a black sheet, as it stands at the north ends of the side balconies"""
    b=B('tarp');r=random.Random(7);n=18;Z=[(0,.80,.42),(.45,.74,.40),(.95,.78,.42),(1.3,.62,.33),(1.46,.32,.16)];P=[]
    for z,a,c in Z:P.append([(a*math.copysign(abs(math.cos(2*math.pi*i/n))**.55,math.cos(2*math.pi*i/n))*(1+r.uniform(-.09,.07)),c*math.copysign(abs(math.sin(2*math.pi*i/n))**.55,math.sin(2*math.pi*i/n))*(1+r.uniform(-.1,.08)),z+(r.uniform(-.05,.05) if z else 0)) for i in range(n)])
    for A,Q in zip(P,P[1:]):
        for i in range(n):j=(i+1)%n;b.face([A[i],A[j],Q[j]],'aud_tarp');b.face([A[i],Q[j],Q[i]],'aud_tarp')
    b.fill(P[-1],'aud_tarp');return b.build()
def covered():
    """instrument under a dark red cover on the west wing of the stage (photo 04)"""
    b=B('covered');r=random.Random(2);n=28;P=[]
    for z,k in((0,1.05),(.5,1.0),(.98,.97),(1.04,.93)):
        L=[]
        for i in range(n):
            a=2*math.pi*i/n;f=lambda q:math.copysign(abs(q)**.28,q);w=1+(.035*math.sin(i*2.4) if z<.9 else 0);L.append((.42*k*w*f(math.cos(a)),.62*k*w*f(math.sin(a)),z+(.0 if z<.9 else .06*math.cos(a))))
        P.append(L)
    for A,Q in zip(P,P[1:]):
        for i in range(n):j=(i+1)%n;b.face([A[i],A[j],Q[j],Q[i]],'aud_cover',None,True)
    b.fill(P[-1],'aud_cover');return b.build()
def side(b,x):
    q=[(-.17,.13),(.13,.13),(.22,.30),(.24,.60),(-.20,.60)];e=.030
    for s in(-1,1):p=[(x+s*e,y,z) for y,z in q];b.fill(p if s>0 else p[::-1],PUR)
    for (y0,z0),(y1,z1) in zip(q,q[1:]+q[:1]):b.face([(x-e,y0,z0),(x+e,y0,z0),(x+e,y1,z1),(x-e,y1,z1)][::-1],PLY)
    b.box(x-.036,x+.036,-.22,.26,.60,.64,PLY)
def arm():
    b=B('arm');side(b,0);b.lathe([(.0,0),(.03,0),(.03,.003),(0,.003)],'aud_disc',8,0,-5) if 0 else None
    for s in(-1,1):
        p=[(s*.0315,.13+.028*math.cos(i*math.pi/4),.25+.028*math.sin(i*math.pi/4)) for i in range(8)];b.fill(p if s>0 else p[::-1],'aud_disc')
    b.box(-.02,.02,-.10,.06,0,.14,'aud_black','b');return b.build()
def pot():
    b=B('pot');r=random.Random(4);b.lathe([(.07,0),(.105,.17),(.115,.17),(.115,.19),(.1,.19),(.098,.165),(0,.165)],'aud_pot',12)
    for i in range(34):
        a=r.uniform(0,6.28);e=r.uniform(.25,1.35);l=r.uniform(.12,.24);w=r.uniform(.025,.045);d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));p=V((d.x*.03,d.y*.03,.165));t=V((-math.sin(a),math.cos(a),0))*w;m=p+d*l*.55;q=p+d*l-V((0,0,.05))
        b.face([p-t*.3,m-t,q,m+t,p+t*.3],'aud_leaf' if i%3 else 'aud_leafd')
    return b.build()
def palm():
    b=B('palm');r=random.Random(9);b.lathe([(.15,0),(.2,.38),(.21,.38),(.21,.42),(.18,.42),(.18,.38),(0,.38)],'aud_pot',16)
    for i in range(24):
        a=i*2.4+r.uniform(-.2,.2);L=r.uniform(1.0,1.75);e0=r.uniform(1.15,1.55);P=[];p=V((.03*math.cos(a),.03*math.sin(a),.38));e=e0
        for k in range(7):P.append((p.copy(),e));p=p+V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*L/6;e-=(e0+.1)/9
        for k in range(6):
            p,q=P[k][0],P[k+1][0];t=V((-math.sin(a),math.cos(a),0));b.face([p-t*.008,p+t*.008,q+t*.006,q-t*.006],'aud_leaf')
            if k<2:continue
            for g in(0,.5):
                c=p.lerp(q,g);d=(q-p).normalized();l=.34*(1-abs(k+g-3)/6)
                for s in(-1,1):
                    v=(t*s+d*.75-V((0,0,.35))).normalized();m=c+v*l*.45;b.face([c,m+d*.03,c+v*l,m-d*.03],'aud_leaf' if (k+i)%3 else 'aud_leafd')
    return b.build()
def lantern():
    """hexagonal iron lantern, origin at the hook of the rod (z=0), hangs down"""
    b=B('lantern');I='aud_steel';h=lambda r,z,k:(r*math.cos(math.pi/3*k),r*math.sin(math.pi/3*k),z)
    b.lathe([(0,-1.36),(.03,-1.33),(.035,-1.27),(.012,-1.24),(.02,-1.2),(.16,-1.14),(.17,-1.1)],I,6)
    for k in range(6):
        b.face([h(.165,-1.09,k),h(.165,-1.09,k+1),h(.27,-.52,k+1),h(.27,-.52,k)],'aud_frost')
        b.tube(h(.172,-1.1,k),h(.278,-.5,k),.012,I,5);b.tube(h(.17,-1.0,k),h(.17,-1.0,k+1),.009,I,4)
    b.lathe([(.28,-.53),(.30,-.51),(.30,-.47),(.25,-.45),(.12,-.33),(.10,-.24),(.13,-.2),(.05,-.12),(.02,0)],I,6)
    b.box(-.13,.13,-.06,.06,-.12,.1,'aud_pot');b.box(-.36,-.14,-.07,.07,.0,.13,'aud_pot');b.box(.14,.36,-.07,.07,.0,.13,'aud_pot');return b.build()
def spk():
    """small wall speaker, back at y=0, looks to -y and down"""
    b=B('spk');b.push(Matrix.Translation((0,-.16,0))@Matrix.Rotation(-.22,4,'X'));b.box(-.17,.17,-.13,.13,-.16,.16,'aud_black');b.face([(-.15,-.133,-.14),(.15,-.133,-.14),(.15,-.133,.14),(-.15,-.133,.14)],'aud_mesh');b.pop();b.box(-.03,.03,-.06,0,-.03,.03,'aud_grey');return b.build()
def par():
    """stage lamp hanging from its clamp at z=0, beam towards -y and down"""
    b=B('par');K='aud_black';b.box(-.02,.02,-.03,.03,-.08,.03,K);b.box(-.14,-.125,-.02,.02,-.34,-.08,K);b.box(.125,.14,-.02,.02,-.34,-.08,K);b.box(-.14,.14,-.02,.02,-.09,-.075,K)
    b.push(Matrix.Translation((0,0,-.3))@Matrix.Rotation(math.radians(62),4,'X'));b.lathe([(0,-.28),(.07,-.28),(.085,-.1),(.085,.05),(.12,.1),(.125,.24),(.105,.24),(.1,.2),(0,.2)],K,10);b.lathe([(.1,.215),(0,.225)][::-1] if 0 else [(.103,.215),(0,.222)],'aud_oval',10);b.pop();return b.build()
def flat():
    """white panel light of the stage rig"""
    b=B('flat');b.box(-.36,.36,-.2,.2,.02,.12,'aud_black','b');b.face([(-.33,.17,.018),(.33,.17,.018),(.33,-.17,.018),(-.33,-.17,.018)],'aud_flat');b.box(-.36,.36,-.2,-.17,0,.02,'aud_black','t');b.box(-.36,.36,.17,.2,0,.02,'aud_black','t');b.box(-.015,.015,-.015,.015,.12,.42,'aud_black');return b.build()
def tower():
    """black lighting tower beside the stage opening: 1.8 x 1 x 6.5 m; the side towards -y looks at the hall"""
    b=B('tower');K='aud_steel';w,d,H=.9,.5,6.5;n=5;e=.045
    for x in(-w,0,w):
        for y in(-d,d):b.box(x-e,x+e,y-e,y+e,0,H,K,'b')
    for k in range(n+1):
        z=min(H-.09,k*H/n)
        for y in(-d,d):b.box(-w,w,y-.03,y+.03,z,z+.08,K,'ew')
        for x in(-w,w):b.box(x-.03,x+.03,-d,d,z,z+.08,K,'ns')
    for k in range(n):
        z0,z1=k*H/n+.08,(k+1)*H/n
        for y in(-d,):b.tube((-w,y,z0 if k%2 else z1),(0,y,z1 if k%2 else z0),.022,K,4)
        for x in(-w,w):b.tube((x,-d,z0),(x,d,z1),.022,K,4)
    for k in(2,3):   # four lamps on the inner half
        for i in range(2):
            for j in range(3):
                x=.27+.36*i;z=k*H/n+.3+.36*j;b.push(Matrix.Translation((x,-.1,z))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.11,-.2),(.13,.12),(.12,.12),(.11,.06),(0,.05)],'aud_black',10);b.lathe([(.108,.07),(0,.075)],'aud_oval',10);b.pop()
    b.box(-.72,-.25,-.35,.2,.02,1.2,'aud_black');b.box(-.7,-.22,-.3,.2,1.4,2.3,'aud_black');b.box(-.7,-.22,-.3,.2,3.95,5.1,'aud_black');b.box(.12,.75,-.3,.25,.1,1.0,'aud_black');return b.build()
def rack():
    """two bars with stage lamps under the side galleries; the bars run along x, the lamps look along +x"""
    b=B('rack');K='aud_black'
    for z in(0,-.5):b.tube((-.85,0,z),(.85,0,z),.022,K,6)
    for x in(-.85,.85):b.tube((x,0,.45),(x,0,-.52),.022,K,6)
    for z,X in((0,(-.6,-.2,.2,.6)),(-.5,(-.55,-.05,.45))):
        for i,x in enumerate(X):
            b.box(x-.012,x+.012,-.10,-.09,z-.2,z,K);b.box(x-.012,x+.012,.09,.10,z-.2,z,K);b.box(x-.02,x+.02,-.1,.1,z-.03,z+.02,K)
            b.push(Matrix.Translation((x,0,z-.19))@Matrix.Rotation(math.radians(98+7*(i%2)),4,'Y'));b.lathe([(0,-.16),(.06,-.15),(.08,-.04),(.08,.06),(.105,.08),(.105,.18),(.09,.18),(.085,.12),(0,.11)],K,10);b.pop()
    return b.build()
def lectern():
    b=B('lectern');b.box(-.36,.36,-.26,.26,0,.1,MAH);b.box(-.24,.24,-.16,.16,.1,.86,MAH);b.box(-.33,.33,-.24,.24,.86,.94,MAH);b.face([(-.38,-.28,1.0),(.38,-.28,1.0),(.38,.28,1.18),(-.38,.28,1.18)],MAH);b.box(-.38,.38,-.28,.28,.94,1.0,MAH,'t')
    for x in(-.38,.38):b.face([(x,-.28,1.0),(x,.28,1.0),(x,.28,1.18)] if x>0 else [(x,.28,1.0),(x,-.28,1.0),(x,.28,1.18)],MAH)
    b.face([(.38,.28,1.0),(-.38,.28,1.0),(-.38,.28,1.18),(.38,.28,1.18)],MAH);disc(b,0,.52,.12,.12,-.165,'aud_disc');return b.build()
def desk():
    b=B('desk');b.box(-.8,.8,-.35,.35,.06,.78,'aud_desk');b.box(-.84,.84,-.4,.4,.78,.82,'aud_desk');b.box(-.55,.45,-.25,.2,.82,.94,'aud_black');b.box(.5,.72,-.1,0,.82,1.2,'aud_black');return b.build()
def rail_plate():
    b=B('plate');b.face([(-.42,-.14,.0),(.42,-.14,.0),(.42,.13,.09),(-.42,.13,.09)],'aud_bal');b.face([(-.42,.13,.085),(.42,.13,.085),(.42,-.14,-.005),(-.42,-.14,-.005)],'aud_bald');return b.build()
def globe():
    b=B('globe_');b.lathe([(.16*math.sin(math.pi*i/12),-.16*math.cos(math.pi*i/12)) for i in range(13)],'aud_globe',18);b.lathe([(.06,.145),(.07,.17),(.02,.2),(.012,.55),(.06,.57),(.06,.6)],'aud_bronze',10);return b.build()
def lamp2():
    """round warm lamp on the piers"""
    b=B('lamp2');b.ball(.11,0,0,0,'aud_warm',10);b.lathe([(.0,-.15),(.05,-.14),(.115,-.05),(.12,-.02)],'aud_steel',10);b.box(-.02,.02,-.02,.02,-.4,-.14,'aud_steel');return b.build()
def down():
    b=B('down');n=14
    P=lambda r,z:[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    a,c=P(.13,-.012),P(.095,-.012)
    for i in range(n):j=(i+1)%n;b.face([a[j],a[i],c[i],c[j]],'aud_pot')
    b.fill(P(.096,-.008)[::-1],'aud_down');return b.build()
ITEMS=dict(seat=seat,gseat=gseat,tarp=tarp,covered=covered,arm=arm,pot=pot,palm=palm,lantern=lantern,spk=spk,par=par,flat=flat,tower=tower,rack=rack,lectern=lectern,desk=desk,plate=rail_plate,globe=globe,lamp2=lamp2,down=down)
# ================================================================ the four arms
TH0=math.acos(RA/RO);NT=48
THS=[TH0+(math.pi-2*TH0)*i/NT for i in range(NT+1)]
def band(b):
    """brick arch between dome and vault, with the piers' flanks below it"""
    lo=[TH0*i/7 for i in range(8)]
    A=lo[:-1]+THS+[math.pi-t for t in lo[:-1]][::-1]
    def o(t):
        c,s=math.cos(t),math.sin(t);return (RO*c,ZS+RO*s) if abs(RO*c)<=RA+1e-6 else (math.copysign(RA,c),ZS+RA*abs(s/c))
    I=lambda t,r=RA:(r*math.cos(t),ZS+r*math.sin(t))
    for a,c in zip(A,A[1:]):
        p,q,r,s=I(a),I(c),o(c),o(a);u0,u1=a*RA/2.6,c*RA/2.6;h=lambda k,l:math.dist(k,l)/2.6
        b.face([(p[0],Y0,p[1]),(s[0],Y0,s[1]),(r[0],Y0,r[1]),(q[0],Y0,q[1])],AB,[(0,u0),(h(p,s),u0),(h(q,r),u1),(0,u1)])
        b.face([(p[0],Y0,p[1]),(q[0],Y0,q[1]),(q[0],YB,q[1]),(p[0],YB,p[1])],AB,[(0,u0),(0,u1),((YB-Y0)/2.6,u1),((YB-Y0)/2.6,u0)],True)
        s,r=I(a,RV),I(c,RV);b.face([(q[0],YB,q[1]),(r[0],YB,r[1]),(s[0],YB,s[1]),(p[0],YB,p[1])],AB)
    for s in(-1,1):
        q=[(s*RA,Y0,FL-.02),(s*RA,YB,FL-.02),(s*RA,YB,ZS),(s*RA,Y0,ZS)];b.face(q if s<0 else q[::-1],BR)
        q=[(s*RA,YB,FL-.02),(s*RV,YB,FL-.02),(s*RV,YB,ZS),(s*RA,YB,ZS)];b.face(q[::-1] if s>0 else q,BR)
ZN,NO,NI=8.4,1.5,1.2   # spring line and half widths of the niches
def vault(b,L,n0,n1):
    """barrel vault of an arm; n0,n1 = niche on the -x / +x side: None or (centre, 'open'|'door')"""
    zz=[ZS,4.925]+[4.925+(ZN-4.925)*i/5 for i in range(1,6)]+[ZN+NO*math.sin(math.pi/2*i/9) for i in range(1,10)];t9=math.asin((zz[-1]-ZS)/RV);zz+=[ZS+RV*math.sin(t9+(math.pi/2-t9)*i/14) for i in range(1,15)]
    X=lambda z:math.sqrt(max(0,RV*RV-(z-ZS)**2));w=lambda z,r:0 if z>=ZN+r-1e-6 else r if z<=ZN else math.sqrt(r*r-(z-ZN)**2)
    for s,nn in((-1,n0),(1,n1)):
        for a,c in zip(zz,zz[1:]):
            xa,xc=X(a)*s,X(c)*s;la,lc=[math.atan2(z-ZS,X(z))*RV/5 for z in(a,c)]
            def Q(ya,yc,ye,yf):
                q=[(xa,ya,a),(xa,ye,a),(xc,yf,c),(xc,yc,c)];uv=[(ya/5,la),(ye/5,la),(yf/5,lc),(yc/5,lc)];b.face(q[::-1] if s>0 else q,CRE,uv[::-1] if s>0 else uv,True)
            if nn and a>=4.92 and c<=ZN+NO+1e-6:
                yc=nn[0];wa,wc=w(a,NO),w(c,NO);Q(YB,YB,yc-wa,yc-wc);Q(yc+wa,yc+wc,L,L)
                for k in(-1,1):   # tan reveal between the vault and the wall face
                    q=[(xa,yc+k*wa,a),(s*RV,yc+k*wa,a),(s*RV,yc+k*wc,c),(xc,yc+k*wc,c)];b.face(q if k*s>0 else q[::-1],CRE,None,5)
            else:Q(YB,YB,L,L)
        if nn:
            yc,kind=nn
            with b.at(s*RV,yc,0,-90*s):     # niche back: brick ring, opening, reveal
                N=16;o,i_=[arch(-r,r,4.925,ZN,N) for r in(NO,NI)]
                b.fill([(x,0,z) for x,z in o],AB,[[(x,0,z) for x,z in i_]]);dp=.73 if kind=='open' else .5
                for k in range(1,len(i_)):p,q=i_[k],i_[(k+1)%len(i_)];b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],dp,q[1]),(p[0],dp,p[1])],AB)
                hor(b,-NI,NI,0,dp,4.925,OAK)
                if kind=='door':
                    b.fill([(x,dp,z) for x,z in i_],BR);b.box(-.62,.62,dp-.05,dp,4.925,7.1,'aud_stone','nb');quad(b,-.52,.52,4.925,7.02,dp-.06,'aud_darkin');b.box(-.52,-.02,dp-.10,dp-.065,4.93,6.55,'aud_door')
def endwall(b,L,ops,rm,rev=.45,m=BR,z0=FL-.02):
    out=[(-RV,z0),(RV,z0)]+[(RV*math.cos(math.pi*i/56),ZS+RV*math.sin(math.pi*i/56)) for i in range(57)]
    wall(b,-RV,RV,z0,ZS,m,ops,L,rev,rm,out)
def sidewall(b,s,L,z0,ops,m=BR,rev=.73,rm=None):
    """flank of an arm below its vault: local u runs so that the room is at -y"""
    b.push(Matrix.Translation((s*RV,0,0))@Matrix.Rotation(math.radians(-90*s),4,'Z'));a,c=(-L,-YB) if s>0 else (YB,L);wall(b,a,c,z0,ZS,m,ops,0,rev,rm)
    return b
def seg(u0,u1,z0,r=7.7,zc=4.6,n=6):
    """window light under the big segmental head"""
    f=lambda u:zc+math.sqrt(r*r-u*u);return [(u0,z0),(u1,z0)]+[(u1+(u0-u1)*i/n,f(u1+(u0-u1)*i/n)) for i in range(n+1)]
def midbar(b,o,L):
    c=(o[0][0]+o[1][0])/2;z=min(q[1] for q in o);h=min(max(q[1] for q in o if abs(q[0]-c)<.45),1e9) if len(o)>4 else o[2][1];b.box(c-.04,c+.04,L+.292,L+.302,z+.06,h-.05,'aud_steel','nbt')
BAYS=[-4.4,-2.2,0,2.2,4.4]
def sidearm(b):
    """E arm: big window, gallery, planter; -x = north, +x = south"""
    L=LE;band(b);vault(b,L,(11.95,'door'),(11.95,'open'))
    lo=[rect(c-.85,c+.85,6.2,9.0) for c in BAYS];up=[seg(c-.85,c+.85,9.5) for c in BAYS];gr=[rect(c-.85,c+.85,1.2,3.5) for c in BAYS]
    endwall(b,L,lo+up+gr,BR)
    for o in lo:window(b,o,L+.3,'aud_steel',4,5,.075,.03,.06,'in_sky',{2});midbar(b,o,L)
    for o in up:window(b,o,L+.3,'aud_steel',4,4,.075,.03,.06,'in_sky');midbar(b,o,L)
    for o in gr:window(b,o,L+.3,'aud_steel',4,4,.075,.03,.06,'in_sky',{2});midbar(b,o,L)
    ring(b,0,ZS,RV-.36,RV-.004,L-.03,AB,0,180,48,.03);b.sm[-1]=False
    b.box(-5.35,5.35,L-.05,L,6.08,6.2,'aud_stone','n')
    # hangings: arch drape, transom pelmet, ground pelmet
    drape(b,-5.25,5.25,lambda u:ZS+math.sqrt((RV+.03)**2-u*u),lambda u:11.15-.064*u*u+.05*math.sin(u*2.1),12.96,'aud_pink',.13,.30,4,-.45)
    for i in range(24):   # curved rail it hangs from
        a,c=[math.acos(5.3/9.3)+(math.pi-2*math.acos(5.3/9.3))*q/24 for q in(i,i+1)];b.tube((9.3*math.cos(a),13.14,ZS+9.3*math.sin(a)),(9.3*math.cos(c),13.14,ZS+9.3*math.sin(c)),.03,'aud_steel',5)
    drape(b,-6.35,6.35,9.5,lambda u:8.88+.03*math.sin(u*5),L-.2,'aud_pinkd',.085,.17,1,.0)
    b.box(-6.35,6.35,L-.2,L-.12,9.46,9.52,'aud_stone')
    drape(b,-6.25,6.25,3.78,lambda u:3.2+.02*math.sin(u*4),L-.22,'aud_orange',.075,.17,1,.0)
    for c in(-4.4,0,4.4):   # louvred panels
        b.box(c-.85,c+.85,L-.04,L,-.32,1.06,'aud_door','n');b.face([(c-.78,L-.043,-.26),(c+.78,L-.043,-.26),(c+.78,L-.043,1.0),(c-.78,L-.043,1.0)],SLA,[(0,0),(0,1.6),(1.3,1.6),(1.3,0)])
    # flanks
    sidewall(b,-1,L,FL-.02,[rect(11.02,12.42,FL-.02,.74)],BR,.3,'aud_stone')
    b.box(10.86,11.02,-.05,.0,FL,.9,'aud_stone','n');b.box(12.42,12.58,-.05,0,FL,.9,'aud_stone','n');b.box(11.02,12.42,-.05,0,.74,.9,'aud_stone','n')
    dbl(b,11.72,1.4,FL,.12,.2);b.box(11.02,12.42,.16,.24,.1,.2,'aud_door','n');quad(b,11.06,12.38,.2,.72,.22,'aud_black');b.box(11.70,11.74,.18,.22,.2,.72,'aud_door','n');sign(b,11.72,1.12,.40,.15,-.03,'ins_auditorium_exit');b.pop()
    sidewall(b,1,L,FL-.02,[rect(-12.85,-11.25,FL-.02,2.65)],BR,.73,BR);b.pop()
    for i in range(4):   # steps up into the corner room
        z=rowz(13)+(0-rowz(13))*i/3;y0=RV+[-.0,.18,.44,.70][i];y1=RV+[.18,.44,.70,.73][i];hor(b,y0,y1,-12.85,-11.25,z,OAK) if 0 else None
    b.push(Matrix.Translation((RV,0,0))@Matrix.Rotation(math.radians(-90),4,'Z'))
    for i in range(3):
        z=rowz(13)*(1-(i+1)/3);b.box(-12.85,-11.25,.02+.24*i,.73 if i==2 else .02+.24*(i+1),FL,z,OAK,'bnew')
    b.pop()
    # planter along the wall, top steps up to the south
    st=[(-9.37,-1.1,-1.09),(-1.1,1.1,-.83),(1.1,3.3,-.54),(3.3,5.45,-.27),(5.45,9.37,0)]
    for u0,u1,z in st:
        f=FL if u0<0 else rowz(min(16,int((2.74+u1+.6)/.94)))-.2
        quad(b,u0,u1,FL,z-.05,13.8,WB);b.box(u0-(.03 if u0>-9 else 0),u1,13.76,L,z-.05,z,'aud_wood','n' if u0>-9 else 'nw')
    # conduits and pipes
    for u in(-7.4,7.4,6.75):b.tube((u,L-.03,FL if u<0 else -.2),(u,L-.03,3.7),.015,'aud_grey',5)
    b.tube((-9.2,L-.12,FL),(-9.2,L-.12,3.8),.05,'aud_stone',7);b.tube((9.2,L-.12,0),(9.2,L-.12,3.8),.05,'aud_stone',7)
    quad(b,-7.55,-7.25,6.9,7.45,L-.06,'aud_black');b.box(-7.58,-7.22,L-.05,L,6.86,7.49,'aud_black','n')
    balcony(b,L,3.85,[9.95,11.23,12.09,12.95],side=True)
def balcony(b,L,zs,T,side):
    """T = front edges of the four terraces"""
    X=RA-.001;G='aud_bal';F=9.62
    # front: mouldings, top cornice
    pr=[(-F-.30,4.36),(-F+.10,4.36),(-F+.10,4.31),(-F+.05,4.26),(-F+.05,4.19),(-F,4.14),(-F,4.05)]
    ext(b,pr,-X,X,G);pr=[(-F,3.47),(-F+.03,3.44),(-F+.03,3.37),(-F-.02,3.33),(-F-.02,3.24),(-F+.02,3.21),(-F+.02,3.11),(-F-.42,3.11)];ext(b,pr,-X,X,G)
    P=[]
    for c0,c1,n in((-X,-4.1,3),(-3.75,3.75,3),(4.1,X,3)):
        w=(c1-c0-.12*(n+1))/n;P+=[(c0+.12+(w+.12)*i,c0+.12+(w+.12)*i+w) for i in range(n)]
    hol=[rect(a,c,3.555,3.965) for a,c in P];wall(b,-X,X,3.47,4.05,G,hol,F,.03,'aud_bald')
    for a,c in P:
        quad(b,a,c,3.555,3.965,F+.03,'aud_panel')
        for q in((a-.03,c+.03,3.525,3.55),(a-.03,c+.03,3.97,3.995),(a-.03,a-.005,3.55,3.97),(c+.005,c+.03,3.55,3.97)):b.box(q[0],q[1],F-.014,F,q[2],q[3],'aud_bald','n')
    for s in(-1,1):   # bracket posts
        c=s*3.925;b.box(c-.17,c+.17,F-.10,F+.05,3.15,4.31,G,'nt');b.box(c-.20,c+.20,F-.13,F+.1,3.03,3.15,G,'n');b.box(c-.2,c+.2,F-.13,F+.05,4.25,4.37,G,'n')
    hor(b,-X,X,F+.28,T[0]+.02,4.45,G) if 0 else None
    q=[(-X,F+.30,3.873),(X,F+.30,3.873),(X,F+.30,4.36),(-X,F+.30,4.36)];b.face(q[::-1],G)
    # rail
    for z,r in((4.51,.018),(4.68,.022)):b.tube((-X,F+.12,z),(X,F+.12,z),r,'aud_bal',6)
    n=12
    for i in range(n+1):x=-X+.05+(2*X-.1)*i/n;b.tube((x,F+.12,4.36),(x,F+.12,4.68),.014,'aud_bal',5)
    # soffit between the cross beams, rising to the wall
    Y=[F+.40,YB,L];Z=lambda y:3.14+(zs-3.14)*(y-F-.4)/(L-F-.4)
    for y0,y1,x in((Y[0],YB,RA),(YB,L,RV)):b.face([(-x,y0,Z(y0)),(-x,y1,Z(y1)),(x,y1,Z(y1)),(x,y0,Z(y0))],'aud_soffit')
    for c in(-8.9,-3.925,3.925,8.9):
        for x0,x1 in((c-.17,c+.17),):
            zb=lambda y:min(Z(y)-.16,3.05+.55*(y-F-.4)/(L-F-.4));A=[(F+.38,zb(F+.4)),(11.4,zb(11.4)-.0),(L,zb(L))]
            for (ya,za),(yb,zz) in zip(A,A[1:]):
                b.face([(x0,ya,za),(x0,yb,zz),(x1,yb,zz),(x1,ya,za)],'aud_beam');b.face([(x0,ya,Z(ya)),(x0,yb,Z(yb)),(x0,yb,zz),(x0,ya,za)],'aud_beam');b.face([(x1,ya,za),(x1,yb,zz),(x1,yb,Z(yb)),(x1,ya,Z(ya))],'aud_beam')
    b.box(-RA,RA,F+.40,F+.62,3.06,3.2,'aud_beam','t');b.box(-RV,RV,L-.18,L,zs-.24,zs,'aud_beam','nt')
    # terraces
    E=T+[L];H=[3.87,4.222,4.573,4.925]
    for k in range(4):
        y0,y1=(F+.28 if k==0 else E[k]),E[k+1]
        for a,c,x in((y0,min(y1,YB),RA),(max(y0,YB),y1,RV)):
            if c>a+.001:hor(b,-x,x,a,c,H[k],OAK)
        if k:quad(b,-RV,RV,H[k-1],H[k],y0,OAK);b.box(-RV,RV,y0-.012,y0+.03,H[k]-.03,H[k]+.004,'aud_nose','nb')
    # half steps in the gangways
    for u0,u1 in GANG[side]:
        for k in range(3):e=E[k+1];b.box(u0,u1,e-.28,e,H[k],H[k]+.176,OAK,'nb');b.box(u0,u1,e-.285,e-.25,H[k]+.16,H[k]+.18,'aud_tape','nb')
    if side:   # stair in the southern end gangway, from the corner passage down to the front row
        for y0,y1,z in((12.40,12.95,4.925),(12.09,12.40,4.749),(11.80,12.09,4.573),(11.50,11.80,4.397),(11.23,11.50,4.222),(10.95,11.23,4.046)):b.box(8.30,RV,y0,y1,3.87 if y0<11.2 else 4.222 if y0<12.05 else 4.573,z,OAK,'b')
        b.box(RV-.03,RV+.03,10.75,12.3,5.80,5.84,'aud_steel');[b.box(RV-.012,RV+.012,y-.012,y+.012,4.5,5.8,'aud_steel','bt') for y in(10.8,11.1,11.4,11.7,12.0,12.28)]
    else:
        for s in(-1,1):
            b.box(s*RV-.03,s*RV+.03,11.2,12.72,5.80,5.84,'aud_steel');[b.box(s*RV-.012,s*RV+.012,y-.012,y+.012,4.5,5.8,'aud_steel','bt') for y in(11.25,11.6,11.95,12.3,12.7)]
# gangways of the balcony: S arm and side galleries
GANG={False:[(-9.1,-8.72),(-3.72,-2.86),(2.86,3.72),(8.72,9.1)],True:[(-9.1,-8.30),(-4.1,-3.2),(3.2,4.1)]}
def southarm(b):
    L=LN;band(b);vault(b,L,(12.4,'open'),(12.4,'open'));DO=(-3.8,0,3.8)
    li=[(-5.25,-3.63),(-3.12,-1.43),(-.93,.93),(1.43,3.12),(3.63,5.25)]
    win=[seg(a,c,9.5) for a,c in li];prj=[rect(c-.40,c+.40,6.35,7.15) for c in(-2.1,0,2.1)];upd=[rect(s*7.6-.8,s*7.6+.8,4.925,7.35) for s in(-1,1)]
    drs=[arch(c-.95,c+.95,0,2.45,16) for c in DO];cu=[arch(s*7.6-.875,s*7.6+.875,0,2.47,16) for s in(-1,1)]
    endwall(b,L,win+prj+upd+drs+cu,BR,.40,z0=-.02)
    for o in win:window(b,o,L+.28,'aud_steel',4,4,.06,.028,.06,'in_sky')
    for o in prj:
        c=(o[0][0]+o[1][0])/2;b.box(c-.47,c+.47,L-.04,L+.02,6.28,6.35,'aud_door','n');b.box(c-.47,c+.47,L-.04,L+.02,7.15,7.22,'aud_door','n');b.box(c-.47,c-.40,L-.04,L+.02,6.35,7.15,'aud_door','n');b.box(c+.40,c+.47,L-.04,L+.02,6.35,7.15,'aud_door','n');quad(b,c-.4,c+.4,6.35,7.15,L+.3,'aud_frost' if c==0 else 'aud_black')
    for s in(-1,1):   # doors to the stair halls: outer leaf shut, inner leaf open into the stair hall
        c=s*7.6;b.box(c-.87,c-.8,L-.03,L+.4,4.925,7.35,'aud_door','nb');b.box(c+.8,c+.87,L-.03,L+.4,4.925,7.35,'aud_door','nb');b.box(c-.87,c+.87,L-.03,L+.4,7.35,7.43,'aud_door','n')
        b.box(c-.8,c+.8,L+.3,L+.36,7.02,7.08,'aud_door');b.box(c-.8,c+.8,L+.32,L+.34,7.08,7.35,'aud_frost','ewbt')
        x0,x1=sorted((c+s*.02,c+s*.8));b.box(x0,x1,L+.3,L+.35,4.925,7.02,'aud_door');sign(b,c,7.62,.40,.15,L-.03,'ins_auditorium_exit')
    # ground floor: three doors to the foyer; only the middle one stands open
    for c in DO:
        y=L+.16;fan(b,c,2.45,.95,y,'aud_black');b.box(c-.95,c+.95,y-.02,y+.08,2.36,2.42,'aud_door','')
        for s in(-1,1):b.box(c+s*.92-.03,c+s*.92+.03,y-.02,y+.08,0,2.36,'aud_door','bt')
        if c:leaf(b,c-.89,c-.004,.01,2.36,y,h=1);leaf(b,c+.004,c+.89,.01,2.36,y,h=-1)
        sign(b,c,2.62,.42,.155,y-.05,'ins_auditorium_exit')
    for s in(-1,1):   # recesses with a pleated curtain
        c=s*7.6;b.fill([(x,L+.39,z) for x,z in arch(c-.875,c+.875,0,2.47,16)],'aud_darkin');drape(b,c-.86,c+.86,lambda u:2.47+math.sqrt(max(.0,.86**2-(u-c)**2)),.03,L+.2,'aud_tand',.07,.17,3)
        drape(b,c-.95,c+.95,3.62,lambda u:2.6+.55*max(0,1-((u-c)/.95)**2),L-.06,'aud_tan',.045,.15,2)
    # light herringbone panels between the straight-bonded strips of the upper wall
    for u0,u1 in((-6.45,-5.6),(-4.9,-2.75),(2.75,4.9),(5.6,6.45)):quad(b,u0,u1,5.2,9.1,L-.006,HB)
    quad(b,-1.35,1.35,7.35,8.9,L-.006,HB)
    # plaque 人文日新, spot bar, drape
    b.box(-1.22,1.22,L-.16,L-.06,7.46,8.26,'aud_black','n');quad(b,-1.22,1.22,7.46,8.26,L-.163,'ins_auditorium_plaque',[(0,0),(1,0),(1,1),(0,1)])
    for z in(9.02,9.18):b.tube((-5.95,L-.42,z),(5.95,L-.42,z),.028,'aud_black',6)
    for u in(-5.9,-3.4,3.4,5.9):b.box(u-.02,u+.02,L-.42,L,9.08,9.12,'aud_black','ns')
    drape(b,-6.05,6.05,lambda u:ZS+math.sqrt((RV+.03)**2-u*u),lambda u:9.72+2.15*(1-(u/6.05)**2),L-.44,'aud_pink',.13,.30,4,-.45)
    for s in(-1,1):
        for u in(6.05,6.35):b.tube((s*u,L-.03,4.95),(s*u,L-.03,8.9),.014,'aud_grey',5)
        sidewall(b,s,L,-.02,[rect(-13.7,-11.7,-.02,2.9) if s>0 else rect(11.7,13.7,-.02,2.9)],BR,.73,BR);hor(b,*((-13.7,-11.7) if s>0 else (11.7,13.7)),0,.73,0,OAK);b.pop()
        b.tube((s*9.2,L-.12,0),(s*9.2,L-.12,3.8),.05,'aud_stone',7)
    balcony(b,L,3.9,[9.95,11.1,11.95,12.8],side=False)
def northarm(b):
    L=LN;band(b);vault(b,L,None,None);endwall(b,L,[],BR,z0=STF-.02)
    disc(b,0,12.78,1.12,1.12,L-.05,'aud_stone',40);ring(b,0,12.78,1.09,1.13,L-.06,'aud_stone',0,360,40,.06);sign(b,0,12.78,2.18,2.18,L-.056,'ins_auditorium_seal')
    for s in(-1,1):
        u0,u1=(-13.35,-11.95) if s>0 else (11.95,13.35);c=(u0+u1)/2
        sidewall(b,s,L,STF-.02,[rect(u0,u1,STF-.02,1.45)],BR,.3,'aud_stone');dbl(b,c,1.4,STF,.98,.2);b.box(u0,u1,.16,.24,.98,1.06,'aud_door','n');quad(b,u0,u1,1.06,1.45,.22,'aud_black');sign(b,c,1.72,.40,.15,-.03,'ins_auditorium_exit');b.pop()
# ================================================================ dome
PRF=[(0,19.65),(1.9,19.47),(3.7,18.98),(5.9,17.86),(7.1,16.93),(8.2,15.86),(9.12,14.81)]
def dome(b):
    P=[(r,z) for r,z in PRF]+[(r,ZS+math.sqrt(13.7**2-r*r)) for r in(9.8,10.6,11.4,12.2,12.9)]
    def zf(r):   # monotone cubic through the drawing's points; exact sphere outside the arches
        if r>=9.12:return ZS+math.sqrt(max(0,RO*RO+RA*RA-r*r))
        k=next(i for i in range(len(P)-1) if P[i+1][0]>=r);(x0,y0),(x1,y1)=P[k],P[k+1];sl=lambda i:0 if i==0 else (P[i+1][1]-P[i-1][1])/(P[i+1][0]-P[i-1][0]);h=x1-x0;t=(r-x0)/h;a,c=sl(k)*h,sl(k+1)*h
        return (2*t**3-3*t*t+1)*y0+(t**3-2*t*t+t)*a+(3*t*t-2*t**3)*y1+(t**3-t*t)*c
    G=[RO*math.cos(t) for t in THS][::-1];n=len(G);G[0],G[-1]=-RA,RA
    Z=[[zf(math.hypot(x,y)) if max(abs(x),abs(y))<RA-1e-6 else ZS+math.sqrt(max(0,RO*RO-min(abs(x),abs(y))**2)) for x in G] for y in G]
    for j in range(n-1):
        for i in range(n-1):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];b.face([(G[a],G[c],Z[c][a]) for a,c in q],GRE,[(G[a]/7,G[c]/7) for a,c in q],True)
# ================================================================ floors, stage
def floors(b):
    def strip(x0,x1,y0,y1,z):hor(b,x0,x1,y0,y1,z,OAK)
    W=13.8
    # flat part in front of the stage, glass floor over the old ruin in the north-east corner
    gx0,gx1,gy0,gy1=9.15,13.6,4.1,8.6
    strip(-W,W,1.5,gy0,FL);strip(-W,8.02,gy0,6.02,FL);strip(-W,-7.98,6.02,7.02,FL);strip(-W,-9.1,7.02,RV,FL)
    strip(8.02,gx0,gy0,7.02,FL);strip(9.1,gx0,7.02,gy1,FL);strip(9.1,W,gy1,RV,FL);strip(gx1,W,gy0,gy1,FL)
    b.box(gx0,gx1,gy0,gy1,FL-.02,FL-.004,'aud_glassf','bnsew')
    for i in range(4):x=gx0+(gx1-gx0)*i/3;b.box(x-.02,x+.02,gy0,gy1,FL-.01,FL,'aud_joint','bns')
    for i in range(5):y=gy0+(gy1-gy0)*i/4;b.box(gx0,gx1,y-.02,y+.02,FL-.01,FL+.001,'aud_joint','bew')
    # terraces of the rows, centre ramp with grey-green carpet
    for k in range(1,17):
        y0,y1=rowy(k)-.30,rowy(k)+.64;z=rowz(k)
        if k>1:
            for a,c in((-W,-AW),(AW,W)) if k<14 else ((-9.4,-AW),(AW,9.4)):
                p=[(-9.4 if a<0 else a),(c if a<0 else 9.4)] if k>=14 else [a,c]
                if k==13:
                    strip(a,c,-RV,y1,z);q=(-9.4,c) if a<0 else (a,9.4);strip(*q,y0,-RV,z)
                else:strip(*p,y0,y1,z)
                pp=[a,c] if k<14 else p
                b.face([(pp[1],y1,rowz(k-1)),(pp[0],y1,rowz(k-1)),(pp[0],y1,z),(pp[1],y1,z)],OAK)
                for u0,u1 in((-7.40,-6.42),(-W+.04,-12.72)) if a<0 else ((6.42,7.40),(12.72,W-.04)):
                    if abs(u0)>9 and k>13:continue
                    b.box(u0,u1,y1-.03,y1+.003,z-.02,z+.004,'aud_tape','sbew')
        if k<14:
            for s in(-1,1):b.box(min(s*13.775,s*W),max(s*13.775,s*W),y0 if k<13 else -RV,y1,z,z+.15,PLY,'bns'+('e' if s>0 else 'w'))
        ra=lambda y:max(FL,min(0,FL+(1.97-y)*2.09/14.1))
        for s in(-1,1):   # the terraces' cheeks along the ramp, with their pale metal nosings
            x=s*AW;lo=min(ra(y1),ra(y0))-.02;q=[(x,y0,lo),(x,y1,lo),(x,y1,z),(x,y0,z)];b.face(q[::-1] if s>0 else q,OAK)
            b.box(min(x,x+s*.03),max(x,x+s*.03),y0,y1,z,z+.006,'aud_grey','b')
    for s in(-1,1):   # wooden skirting of the planters on the level floor
        b.box(min(s*13.775,s*W),max(s*13.775,s*W),rowy(1)+.64,RV,FL,FL+.15,PLY,'bns'+('e' if s>0 else 'w'))
    # rear cross aisle
    ye=rowy(16)-.30;strip(-9.4,-AW,-LN-.42,ye,0);strip(AW,9.4,-LN-.42,ye,0);strip(-AW,AW,-LN-.42,-12.13,0)
    n=8
    b.face([(-AW,1.97,FL+.005),(-AW,-12.13,.005),(AW,-12.13,.005),(AW,1.97,FL+.005)][::1][::-1] if 0 else [(-AW,-12.13,.006),(AW,-12.13,.006),(AW,1.97,FL+.006),(-AW,1.97,FL+.006)],CAR)
    hor(b,-AW,AW,1.97,2.2,FL+.006,CAR);b.box(-AW,AW,2.2,2.23,FL,FL+.012,'aud_grey','b');hor(b,-.17,.17,2.26,2.36,FL+.003,'aud_tag')
    for s in(-1,1):   # cheeks of the ramp where it stands above the terraces
        q=[(s*AW,-12.13,-.09),(s*AW,1.97,FL-.09),(s*AW,1.97,FL+.006),(s*AW,-12.13,.006)];b.face(q if s>0 else q[::-1],OAK)
    # row lamps in the side aisles
    for k in range(1,17,1):
        for x in(-6.55,6.55):hor(b,x-.035,x+.035,rowy(k)+.25,rowy(k)+.32,rowz(k)+.004,'aud_joint')
def stage(b):
    A,Bx=8.0,9.12;ym,yw=6.0,7.0;zb=STF-.15
    b.fill([(-A,ym,STF),(A,ym,STF),(A,yw,STF),(Bx,yw,STF),(Bx,YB,STF),(RV,YB,STF),(RV,LN,STF),(-RV,LN,STF),(-RV,YB,STF),(-Bx,YB,STF),(-Bx,yw,STF),(-A,yw,STF)],STG)
    path=[(-Bx,Y0),(-Bx,yw),(-A,yw),(-A,ym),(A,ym),(A,yw),(Bx,yw),(Bx,Y0)]
    for (x0,y0),(x1,y1) in zip(path,path[1:]):b.face([(x0,y0,FL),(x1,y1,FL),(x1,y1,zb),(x0,y0,zb)],WB)
    b.sweep(path,[(0,-.15),(.035,-.15),(.035,-.01),(.025,0),(0,0)],'aud_nose',z=STF)
    for z in(STF+.5,STF+.95):   # nobody walks off the stage beside the steps
        for p,q in zip(path,path[1:]):
            if p[1]==ym==q[1]:guard(b,(p[0],ym,z),(-.95,ym,z));guard(b,(.95,ym,z),(q[0],ym,z))
            else:guard(b,(*p,z),(*q,z))
        for x in(-.77,.77):guard(b,(x,ym,z-.16),(x,ym-.42,z-.16))
    for x in(-5.75,-3.2,3.2,5.75):
        b.box(x-.13,x+.13,ym-.015,ym,FL+.28,FL+.70,'aud_nose','n');quad(b,x-.095,x+.095,FL+.315,FL+.665,ym-.018,'aud_black')
    for i in range(1,6):   # five wooden treads
        z=STF-.16*i;y=ym-.28*i;b.box(-.72,.72,y,y+.28 if i>1 else ym,FL,z-.035,'aud_wood','nbt');b.box(-.75,.75,y-.03,y+.28,z-.035,z,'aud_wood','n')
    b.box(-Bx,Bx,Y0,Y0+.001,FL,FL+.001,'aud_black') if 0 else None
    # curtain, white screen casing, borders and bars above
    drape(b,-6.7,.12,4.85,STF+.015,13.05,'aud_yellow',.085,.17,5,.25);drape(b,-.12,6.7,4.85,STF+.015,13.22,'aud_yellow',.085,.17,5,.25)
    for s in(-1,1):b.box(s*6.74-.02,s*6.74+.02,13.1,LN,STF,4.9,'aud_mesh','bn')   # black legs close the space behind the curtain
    b.box(-6.9,6.9,12.98,13.3,4.83,4.93,'aud_black');b.box(-4.2,4.2,12.35,12.6,4.98,5.2,'aud_screen')
    b.box(-RV+.3,RV-.3,13.5,13.52,4.6,9.0,'aud_mesh','n')
    for y in(7.6,8.3,9.0,9.7,10.4,11.1,11.8,12.5):b.box(-7.7,7.7,y-.03,y+.03,6.22,6.28,'aud_steel','ew');b.box(-7.7,7.7,y-.03,y+.03,6.55,6.60,'aud_steel','ew');[b.box(x-.02,x+.02,y-.02,y+.02,6.28,6.55,'aud_steel','bt') for x in range(-7,8,2)]
    for y in(8.65,10.75,12.15):b.box(-7.6,7.6,y,y+.03,5.75,7.2,'aud_mesh','')
    b.box(-8.3,8.3,7.3,13.5,7.62,7.66,'aud_mesh','nsew')
    for x in(-8.2,-6.9,6.9,8.2):b.box(x-.06,x+.06,7.0,13.4,7.5,7.62,'aud_steel','ns')
    # LED strip and the truss that carries it
    b.box(-7.7,7.7,6.7,6.82,5.98,7.95,'aud_led');b.box(-7.72,7.72,6.69,6.83,5.93,5.98,'aud_black');b.box(-7.85,7.85,7.0,7.06,5.5,8.0,'aud_mesh')
    for z in(8.02,8.34):
        for y in(6.65,7.25):b.box(-8.0,8.0,y-.03,y+.03,z-.03,z+.03,'aud_steel')
    for i in range(21):
        x=-7.95+15.9*i/20
        for y in(6.65,7.25):b.box(x-.02,x+.02,y-.02,y+.02,8.05,8.31,'aud_steel','bt')
        if i%2==0 and i<20:b.tube((x,6.65,8.05),(x+.79,6.65,8.31),.015,'aud_steel',4)
    b.box(-8.0,8.0,6.65,7.25,8.36,8.38,'aud_steel')
    for x,w,h,m in((-3.3,.95,.46,'aud_black'),(-1.95,.85,.5,'aud_black'),(1.75,.85,.5,'aud_black'),(3.15,1.0,.46,'aud_black')):b.box(x-w/2,x+w/2,6.62,7.2,8.38,8.38+h,m);b.box(x-w/2+.05,x+w/2-.05,6.612,6.62,8.43,8.33+h,'aud_mesh','n')
    b.lathe([(0,8.42),(.56,8.42),(.58,8.5),(.58,9.1),(.5,9.16),(0,9.18)],'aud_black',20,0,6.95);b.tube((0,6.95,9.18),(0,10.4,13.6),.012,'aud_steel',5)
    for s in(-1,1):   # posts from the towers to the truss, wooden balustrades beside the curtain
        for x,y in((8.1,8.0),(8.1,9.0),(6.3,8.0),(6.3,9.0)):b.box(s*x-.045,s*x+.045,y-.045,y+.045,5.37,7.6,'aud_steel','bt')
        b.tube((s*6.3,8.0,5.4),(s*5.0,8.0,7.5),.03,'aud_steel',5);b.tube((s*8.1,8.0,5.4),(s*6.3,8.0,7.5),.03,'aud_steel',5)
        b.box(min(s*7.25,s*8.75),max(s*7.25,s*8.75),11.6,11.68,STF+.86,STF+.93,'aud_wood');b.box(min(s*7.25,s*8.75),max(s*7.25,s*8.75),11.61,11.67,STF+.1,STF+.15,'aud_wood')
        for i in range(9):x=s*(7.3+.175*i);w=.05 if i in(0,8) else .02;b.box(x-w,x+w,11.64-w,11.64+w,STF,STF+(.98 if i in(0,8) else .86),'aud_wood','b' if i in(0,8) else 'bt')
# ================================================================ corner rooms, foyer, stairs
def corner(b):
    """south-east corner block, ground floor passage and upper passage"""
    x0,x1,y0,y1=RV+.73,14.0,-14.2,-RV-.73
    def shell(z0,z1,aN,aW,wn,m,hole=None,gl='in_sky'):
        with b.at(0,y1,0,0):wall(b,x0,x1,z0,z1,m,[aN],0,.001)
        with b.at(x0,0,0,90):wall(b,y0,y1,z0,z1,m,[aW],0,.001)
        w=rect(-.62,.62,wn[0],wn[1])
        with b.at(x1,-12.4,0,-90):wall(b,y1*-1-12.4,-y0-12.4,z0,z1,m,[w],0,.3,WAL);window(b,w,.2,'aud_steel',3,5,.05,.025,.05,gl,{3})
        with b.at(12.05,y0,0,180):wall(b,12.05-x1,12.05-x0,z0,z1,m,[w],0,.3,WAL);window(b,w,.2,'aud_steel',3,5,.05,.025,.05,gl,{3})
        b.fill([(x0,y0,z1),(x0,y1,z1),(x1,y1,z1),(x1,y0,z1)],WAL)
        b.fill([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],OAK,[hole] if hole else ())
    sx=13.05;sy=-13.15
    shell(4.925,9.95,arch(11.95-NI,11.95+NI,4.925,ZN,16),arch(-12.4-NI,-12.4+NI,4.925,ZN,16),(6.0,7.8),BR,None,'aud_tan')
    shell(0,3.65,rect(11.25,12.85,0,2.65),rect(-13.7,-11.7,0,2.9),(1.1,3.0),BR,[(sx,sy,0),(x1-.001,sy,0),(x1-.001,y1-.001,0),(sx,y1-.001,0)])
    # stair down to the basement: a few steps into the dark, closed off by a rail
    for i in range(9):b.box(sx,x1,sy+.27*i,sy+.27*(i+1),-.17*(i+1)-.2,-.17*(i+1),TER,'bns') if 0 else (hor(b,sx,x1,sy+.27*i,sy+.27*(i+1),-.17*(i+1),TER),b.face([(x1,sy+.27*i,-.17*(i+1)),(sx,sy+.27*i,-.17*(i+1)),(sx,sy+.27*i,-.17*i),(x1,sy+.27*i,-.17*i)],TER))
    b.face([(sx,y1,-1.9),(x1,y1,-1.9),(x1,y1,0),(sx,y1,0)],'aud_darkin');b.face([(sx,sy,-1.9),(sx,y1,-1.9),(sx,y1,0),(sx,sy,0)],WAL);b.face([(x1,y1,-1.9),(x1,sy,-1.9),(x1,sy,0),(x1,y1,0)],WAL);hor(b,sx,x1,sy+2.43,y1,-1.53,'aud_darkin')
    K='aud_steel'
    for z in(.12,.98):b.box(sx-.05,sx-.01,sy-.05,y1,z,z+.045,K,'n');b.box(sx-.05,x1,sy-.05,sy-.01,z,z+.045,K,'e')
    for i in range(24):y=sy-.03+(y1-sy)*i/24;b.box(sx-.04,sx-.02,y-.01,y+.01,0,.98,K,'bt')
    for i in range(1,8):x=sx+(x1-sx)*i/8;b.box(x-.01,x+.01,sy-.04,sy-.02,0,.98,K,'bt')
FX,FN,FS=5.78,-15.2,-20.55     # foyer
VZ,VC=3.07,4.13                # spring and crown of its vault
def foyer(b):
    DO=(-3.8,0,3.8);cy=(FN+FS)/2;hw=(FN-FS)/2;R=(hw*hw+(VC-VZ)**2)/(2*(VC-VZ));mv=lambda y:VC-R+math.sqrt(R*R-(y-cy)**2);LR=.97
    lun=lambda x:max([VZ+math.sqrt(max(0,LR*LR-(x-c)**2)) for c in DO])
    b.box(-FX,FX,FS,FN,-.1,0,TER,'bnsew')
    # vault: every column of the grid runs flat along the lunette and then up over the barrel, so the groins are true curves
    xs=set([-FX,FX,-1.9,1.9])
    for c in DO:xs|={round(c-LR*math.cos(math.pi*i/18),5) for i in range(19)}
    xs=sorted(xs)
    def col(x):
        zl=lun(x);d=math.sqrt(max(0,R*R-(zl-VC+R)**2));return zl,min(hw,d)
    for x0,x1 in zip(xs,xs[1:]):
        (z0,d0),(z1,d1)=col(x0),col(x1)
        for s in(-1,1):
            if d0<hw-1e-4 or d1<hw-1e-4:
                q=[(x0,cy+s*hw,z0),(x1,cy+s*hw,z1),(x1,cy+s*d1,z1),(x0,cy+s*d0,z0)];b.face(q if s>0 else q[::-1],FCR,None,2)
            for i in range(8):
                p=lambda x,d,k:(x,cy+s*d*(1-k/8),mv(cy+s*d*(1-k/8)));q=[p(x0,d0,i),p(x1,d1,i),p(x1,d1,i+1),p(x0,d0,i+1)];b.face(q if s>0 else q[::-1],FCR,None,True)
    al=math.asin(hw/R)
    for c in(-1.9,1.9,-5.27,5.27):   # relief bands
        w=.50 if abs(c)<3 else .44;n=22
        for i in range(1,n-1):
            t0,t1=-al+2*al*i/n,-al+2*al*(i+1)/n;r=R-.012;P=lambda x,t:(x,cy+r*math.sin(t),VC-R+r*math.cos(t));b.face([P(c-w,t1),P(c+w,t1),P(c+w,t0),P(c-w,t0)],REL,[(t1*R/(2*w),0),(t1*R/(2*w),1),(t0*R/(2*w),1),(t0*R/(2*w),0)],3)
        for s in(-1,1):   # half-round rosette and blocks at the foot of the band
            t=s*(al-.20);y,z=cy+(R-.02)*math.sin(t),VC-R+(R-.02)*math.cos(t);b.push(Matrix.Translation((c,y,z))@Matrix.Rotation(-t,4,'X'))
            f=lambda r,h,a:(r*math.cos(math.pi*a),(-s)*r*math.sin(math.pi*a),-h);F=lambda q,m=FCR:b.face(q if s>0 else q[::-1],m)
            for i in range(14):
                u0,u1=i/14,(i+1)/14;F([f(0,.012,u0),f(.27,.012,u0),f(.27,.012,u1)])
                for r0,h0,r1,h1 in((.20,.014,.21,.036),(.21,.036,.235,.036),(.235,.036,.245,.014)):F([f(r0,h0,u0),f(r1,h1,u0),f(r1,h1,u1),f(r0,h0,u1)])
            for i in range(9):   # petals with a ridge
                u=(i+.5)/9;du=.047;A_,B_,C_,D_=f(.055,.02,u),f(.15,.014,u-du),f(.19,.030,u),f(.15,.014,u+du);M_=f(.14,.036,u);F([A_,B_,M_]);F([B_,C_,M_]);F([C_,D_,M_]);F([D_,A_,M_])
            for i in range(8):F([f(0,.045,0),f(.055,.02,i/8),f(.055,.02,(i+1)/8)])
            for x in(-w+.1,w-.1):(b.box(x-.085,x+.085,-.11,.06,-.018,.0,FCR,'t'),b.box(x-.055,x+.055,-.08,.03,-.036,-.018,FCR,'t'))
            b.pop()
    def long(S):
        ops=[rect(c-.95,c+.95,0,2.55) for c in DO];wall(b,-FX,FX,0,VZ,MAH,ops,0,.10,'aud_rail')
        g='in_sky' if S else 'aud_frost'
        for c in DO:
            fan(b,c,VZ,.90,.02,g);ring(b,c,VZ,.90,LR,-.03,'aud_rail',n=24,dep=.05);b.box(c-1.12,c+1.12,-.035,0,2.60,3.02,'aud_rail','n');b.face([(c-1.1,-.038,2.63),(c+1.1,-.038,2.63),(c+1.1,-.038,2.99),(c-1.1,-.038,2.99)],CAV,[(0,0),(0,6),(1,6),(1,0)])
            for x in(-1,1):b.box(c+x*1.03-.08,c+x*1.03+.08,-.05,0,0,2.58,'aud_rail','nb')
            b.box(c-1.11,c+1.11,-.06,0,2.545,2.60,'aud_rail','n')
            if S:sign(b,c,3.22,.44,.16,-.07,'ins_auditorium_exit')
        # projecting bays: two carved pilasters, veneer panel, grille
        for x0,x1 in((-FX,-4.92),(-2.68,-1.12),(1.12,2.68),(4.92,FX)):
            d=.16;b.box(x0,x1,-d,0,.18,2.72,MAH,'n');b.box(x0-.03,x1+.03,-d-.04,0,0,.14,MAH,'nb');b.box(x0-.015,x1+.015,-d-.02,0,.14,.18,'aud_rail','nb')
            full=x1-x0>1.2;pl=[(x0+.05,x0+.31),(x1-.31,x1-.05)] if full else ([(x1-.31,x1-.05)] if x0<-5 else [(x0+.05,x0+.31)])
            for a,c in pl:
                b.box(a,c,-d-.045,-d,.18,2.72,'aud_rail','n');b.face([(a+.035,-d-.048,.55),(c-.035,-d-.048,.55),(c-.035,-d-.048,2.28),(a+.035,-d-.048,2.28)],CAV,[(.28,0),(.72,0),(.72,3.4),(.28,3.4)])
                for z0,z1,o in((2.32,2.40,.03),(2.40,2.62,.055),(2.62,2.72,.085)):b.box(a-o*.4,c+o*.4,-d-.045-o,-d-.02,z0,z1,CAV if z0==2.40 else 'aud_rail','n')
                b.box(a-.015,c+.015,-d-.07,-d-.02,.18,.42,'aud_rail','n')
            if full:
                a,c=x0+.36,x1-.36;quad(b,a,c,.24,2.62,-d-.004,VEN)
                for q in((a,c,2.57,2.62),(a,c,.22,.27),(a,a+.05,.27,2.57),(c-.05,c,.27,2.57)):b.box(q[0],q[1],-d-.03,-d-.004,q[2],q[3],'aud_rail','n')
                if not S:b.box(a+.05,c-.05,-d-.02,-d-.004,.27,1.20,'aud_black','n');quad(b,a+.07,c-.07,.29,1.17,-d-.022,SLA)
        # cornice with dentils
        for x0,x1,o in((-FX,-4.92,.16),(-4.92,-2.68,.0),(-2.68,-1.12,.16),(-1.12,1.12,.0),(1.12,2.68,.16),(2.68,4.92,.0),(4.92,FX,.16)):
            if not o:b.box(x0,x1,-.07,0,3.02,VZ+.012,MAH,'n');continue
            e=.04;a,c=max(-FX,x0-e),min(FX,x1+e);b.box(a,c,-o-.05,0,2.84,2.92,'aud_rail','n' if o else 'nb');b.box(a,c,-o-.14,0,2.98,3.03,MAH,'n');b.box(a,c,-o-.17,0,3.03,VZ+.012,MAH,'n');b.box(a,c,-o-.05,0,2.92,2.98,'aud_rail','nbt')
            k=int((c-a)/.085)
            for i in range(k):x=a+(c-a)*(i+.5)/k;b.box(x-.022,x+.022,-o-.10,-o-.05,2.925,2.98,'aud_rail','nt')
        for c in DO:
            if c:quad(b,c-.95,c+.95,0,2.55,.13,'aud_darkin')
            if S:
                if c:leaf(b,c-.90,c-.004,.01,2.55,.05,'aud_doorp',h=1);leaf(b,c+.004,c+.90,.01,2.55,.05,'aud_doorp',h=-1)
            elif c:leaf(b,c-.90,c-.004,.01,2.55,.05,'aud_doorp',h=1);leaf(b,c+.004,c+.90,.01,2.55,.05,'aud_doorp',h=-1)
        for s in(-1,1):   # the middle pair stands open into the foyer
            b.push(Matrix.Translation((s*.90,-.02,0))@Matrix.Rotation(math.radians(s*96),4,'Z'));leaf(b,min(0,-s*.88),max(0,-s*.88),.01,2.52,-.025,'aud_doorp',h=-s,both=True);b.pop()
    with b.at(0,FN,0,0):long(False)
    with b.at(0,FS,0,180):long(True)
    # passage through the hall wall, and the porch to the bronze door
    y0,y1=FN,-LN-.16
    for s in(-1,1):
        q=[(s*.95,y0+.1,0),(s*.95,y1,0),(s*.95,y1,2.55),(s*.95,y0+.1,2.55)];b.face(q[::-1] if s<0 else q,MAH) if 0 else b.face(q if s<0 else q[::-1],MAH)
        q=[(s*.95,-D+.0,0),(s*.95,FS-.1,0),(s*.95,FS-.1,2.84),(s*.95,-D,2.84)];b.face(q if s<0 else q[::-1],'aud_stone')
        b.push(Matrix.Translation((0,-D,0))@Matrix.Rotation(math.pi,4,'Z'));x0,x1=sorted((s*.008,s*.95));b.box(x0,x1,0,.05,.0,2.84,'aud_bronze','nb')
        c=(x0+x1)/2
        for z in(.66,1.205,1.75,2.295):
            for e,yy in((.215,-.022),(.17,-.012)):
                for q in((c-e,c+e,z-e,z-e+.03),(c-e,c+e,z+e-.03,z+e),(c-e,c-e+.03,z-e+.03,z+e-.03),(c+e-.03,c+e,z-e+.03,z+e-.03)):b.box(q[0],q[1],yy,0,q[2],q[3],'aud_bronze','n')
        b.box(s*.08-.015,s*.08+.015,-.07,-.04,1.05,1.45,'bronze');b.pop()
    hor(b,-.95,.95,y0+.1,y1,2.36+.19,MAH,False);hor(b,-.95,.95,FN,-LN-.42,0,TER);hor(b,-.95,.95,-D,FS,0,TER);hor(b,-.95,.95,-D,FS-.1,2.84,'aud_stone',False);b.box(-.95,.95,FS-.1,FS-.099,2.55,2.84,'aud_stone','nbtew')
    b.box(-.85,.85,-D+.12,FS+.35,0,.012,'aud_mat','b')
    # end walls, mirrored: passage to the stairs, columns with a small arch, plain door
    for s in(-1,1):
        if s<0:b.mir()
        with b.at(FX,cy,0,-90):   # u runs south: N end is -u
            u=lambda y:cy-y;ar=arch(u(-17.10),u(-18.55),0,VZ,14);ps=rect(u(-15.36),u(-16.74),0,2.45);dr=rect(u(-19.35),u(-20.15),0,2.05)
            out=[(-hw,0),(hw,0)]+[(R*math.sin(al-2*al*i/24),VC-R+R*math.cos(al-2*al*i/24)) for i in range(25)]
            wall(b,-hw,hw,0,VC,WAL,[ps,ar,dr],0,.30,MAH,out)
            # wood facing up to the cornice
            for a,c in((-hw+.0,ps[0][0]),(ps[1][0],ar[0][0]),(ar[1][0],dr[0][0]),(dr[1][0],hw)):b.box(a,c,-.03,0,0,2.84,MAH,'nb')
            for o in(ps,dr):b.box(o[0][0],o[1][0],-.03,0,o[2][1],2.84,MAH,'n')
            for a,c in((-hw,ar[0][0]),(ar[1][0],hw)):b.box(a,c,-.12,0,2.84,2.94,'aud_rail','n');b.box(a,c,-.18,0,2.94,VZ,MAH,'n')
            c0=(ar[0][0]+ar[1][0])/2;b.fill([(x,.30,z) for x,z in ar],MAH);b.box(c0-.43,c0+.43,.24,.30,.92,2.18,'aud_rail','n');quad(b,c0-.35,c0+.35,1.0,2.1,.235,'aud_oval');b.box(c0-.012,c0+.012,.21,.235,1.0,2.1,'aud_rail','n');b.box(c0-.35,c0+.35,.21,.235,1.54,1.565,'aud_rail','n')
            for x in(ar[0][0]+.02,ar[1][0]-.02):
                b.box(x-.15,x+.15,-.22,.04,0,.22,'aud_rail','b');b.lathe([(.12,.22),(.135,.26),(.12,.32),(.105,.36),(.10,1.4),(.09,2.62),(.10,2.66),(.095,2.72),(.14,2.86)],'aud_rail',14,x,-.09);b.box(x-.16,x+.16,-.25,.05,2.86,2.94,'aud_rail')
            ring(b,c0,VZ,.725,.84,-.02,'aud_rail',n=18,dep=.02)
            dbl(b,(dr[0][0]+dr[1][0])/2,.8,0,2.05,.1) if 0 else (b.box(dr[0][0],dr[1][0],.1,.15,0,2.05,'aud_door','nb'),b.box(dr[1][0]-.12,dr[1][0]-.09,.05,.1,.95,1.15,'aud_grey','n'))
        if s<0:b.pop()
def stairs(b):
    """east stair hall (inferred finish; run of the flights from plan 07): flight outwards, quarter landing, flight south along the outer wall, half landing, flight back north to the balcony door"""
    x0,x1,yn,ys=6.1,9.6,-15.2,-21.35;r=4.925/29;ZC=8.9;f1=-16.9
    # walls
    dr=rect(6.8,8.4,4.925,7.35)
    with b.at(0,yn,0,0):wall(b,x0,x1,0,ZC,WAL,[dr],0,.42,WAL)
    with b.at(x0,0,0,90):wall(b,ys,yn,0,ZC,WAL,[rect(-16.74,-15.36,0,2.45)],0,.001)
    w=[rect(15.55,16.75,2.0,3.9),rect(15.7,16.9,6.0,7.9),rect(18.9,20.0,5.0,6.9)]
    with b.at(x1,0,0,-90):
        wall(b,-yn,-ys,0,ZC,WAL,w,0,.35,WAL)
        for o in w:window(b,o,.25,'aud_steel',4,5,.05,.025,.05,'in_sky',{3})
    with b.at(0,ys,0,180):wall(b,-x1,-x0,0,ZC,WAL,[],0)
    hor(b,x0,x1,ys,yn,ZC,WAL,False);hor(b,x0-.32,6.7,f1,yn,0,TER)
    S=TER
    def step(xa,xb,ya,yb,z0,z1,skip):b.box(xa,xb,ya,yb,z0,z1,S,skip)
    for i in range(1,6):step(6.7+.28*(i-1),6.7+.28*i,f1,yn,0,r*i,'bens')
    xq=8.1;z=r*6;step(xq,x1,f1,yn,0,z,'bens')
    xw=8.2;g=.27;yh=f1-12*g
    for i in range(1,13):step(xw,x1,f1-g*i,f1-g*(i-1),0,z+r*i,'bsew')   # rises to the south
    for i in range(1,14):yy=f1-g*(i-1);b.face([(x1,yy,z+r*(i-1)),(xw,yy,z+r*(i-1)),(xw,yy,z+r*i),(x1,yy,z+r*i)][::1],S)
    zh=z+r*13;hor(b,x0,x1,ys,yh,zh,S)
    xi=7.55;m=10
    for i in range(1,m):
        yy=yh+g*(i-1);hor(b,x0,xi,yy,yy+g,zh+r*i,S)
    for i in range(1,m+1):yy=yh+g*(i-1);b.face([(x0,yy,zh+r*(i-1)),(xi,yy,zh+r*(i-1)),(xi,yy,zh+r*i),(x0,yy,zh+r*i)],S)
    yt=yh+g*(m-1);hor(b,x0,x1,yt,yn,4.925,S);b.box(x0,x1,yt,yn,4.68,4.925,WAL,'tnew')
    # hand rails
    K='aud_rail'
    def rail(p,q,posts):
        b.tube((*p[:2],p[2]+.9),(*q[:2],q[2]+.9),.028,K,7)
        for i in range(posts+1):t=i/posts;c=[p[k]+(q[k]-p[k])*t for k in range(3)];b.box(c[0]-.012,c[0]+.012,c[1]-.012,c[1]+.012,c[2]-.15,c[2]+.9,'aud_steel','bt')
    # closed cheeks under the flights
    b.face([(x0,f1,0),(xq,f1,0),(xq,f1,5.0),(x0,f1,5.0)][::1],WAL) if 0 else None
    b.face([(x0,f1,0),(xw,f1,0),(xw,f1,4.68),(x0,f1,4.68)][::-1],WAL)
    b.face([(xw,yh,0),(xw,f1,0),(xw,f1,4.68),(xw,yt,4.68),(xw,yt,4.925),(xw,yh,zh)][::-1],WAL) if 0 else None
    n=12   # wall between the flights, up to the upper flight
    zu=lambda y:zh+r*max(0,(y-yh)/g+1)
    b.face([(xw,f1,0),(xw,yh,0),(xw,yh,zh),(xw,yt,zh),(xw,yt,4.68),(xw,f1,4.68)][::-1],WAL);rail((xw-.04,yh,zh),(xw-.04,yt-.05,zh),10);b.face([(xi,yh,zh),(xi,yt,zh+r*(m-1)),(xw,yt,4.68),(xw,yh,zh)][::1],WAL) if 0 else None
    hor(b,xi,xw,yh,yt,zh,S);b.face([(xi,yh,zh),(xi,yt,zh),(xi,yt,4.925),(xi,yh,zh+r)],WAL);b.face([(xi,yt,zh),(xw,yt,zh),(xw,yt,4.68),(xi,yt,4.68)],WAL)
    rail((xi-.04,yh,zh+r),(xi-.04,yt,4.925),12);rail((xi,yt+.05,4.925),(x1,yt+.05,4.925),10);rail((xw+.05,yh,zh),(xw+.05,yt-.1,z+r*4.2),12) if 0 else None
    b.tube((x1-.06,f1,z+.95),(x1-.06,yh,zh+.95),.025,K,7);b.tube((x0+.06,yh,zh+1.05),(x0+.06,yt,4.925+.9),.025,K,7)
    b.box(x0+.02,x0+.06,-19.5,-18.6,6.2,6.9,'aud_grey') if 0 else None
# ================================================================ room
def wp(*p):return (p[0],p[1]+D,p[2])
def build():
    R=Room('auditorium','大礼堂',spawn=(0,2.55,0,0))
    put=lambda n,x,y,z=0,r=0,k=1:R.put(n,x,y+D,z,r,k)
    N=lambda n:BB(n)
    b=N('north');northarm(b);R.add(*b.all())
    b=N('east');b.push(Matrix.Rotation(math.radians(-90),4,'Z'));sidearm(b);R.add(*b.all())
    b=N('west');b.mir();b.push(Matrix.Rotation(math.radians(-90),4,'Z'));sidearm(b);R.add(*b.all())
    b=N('south');b.push(Matrix.Rotation(math.pi,4,'Z'));southarm(b);R.add(*b.all())
    b=N('dome');dome(b);R.add(*b.all());b=N('floor');floors(b);R.add(*b.all());b=N('stage');stage(b);R.add(*b.all())
    b=N('corner');corner(b);stairs(b);b.mir();corner(b);stairs(b);R.add(*b.all());b=N('foyer');foyer(b);R.add(*b.all())
    # ---- stalls: 17 rows, four blocks
    P=SP
    def row(x0,n,y,z,r=0,ax=1):   # n chairs from x0 along +x, facing +y
        for i in range(n):put('seat',x0+P*(i+.5),y,z)
        put('arm',x0+P*n,y,z)
    for k in range(17):
        y,z=rowy(k),rowz(k);row(.60,10,y,z);row(-.60-10*P,10,y,z)
        n=8 if k in(11,12) else 9 if k<13 else 2;row(7.45,n,y,z);row(-7.45-P*n,n,y,z)
    # ---- balcony
    H=[3.87,4.222,4.573,4.925]
    for k,y in enumerate((-10.76,-11.61,-12.46,-13.24)):
        for x0,n in((-8.72,9),(-2.86,10),(3.72,9)):
            if k==3 and n==10:continue
            [put('gseat',x0+.555*(i+.5),y,H[k]) for i in range(n)]
    for x in(-1.75,0,1.75):put('desk',x,-13.35,4.925,180)
    for k,x in enumerate((10.88,11.74,12.60,13.70)):
        for y0,n in((-3.18,12),(4.12,4 if k==3 else 8),(-8.28,8)):
            for s in(-1,1):
                for i in range(n):put('gseat',s*x,y0+.53*(i+.5) if n==12 else y0+.52*(i+.5),H[k],90*s)
    for s in(-1,1):put('tarp',s*13.45,7.35,4.925,90)
    put('covered',-8.55,7.72,STF,0)
    # ---- fittings
    for s in(-1,1):
        put('tower',s*7.2,8.5,STF,0) if s>0 else R.put('tower',-7.2,8.5+D,STF,0)
        for x,y in((8.95,-8.95),(8.95,8.95)):put('lamp2',s*x,y,8.5)
        put('rack',s*10.45,.2,2.85,90);put('lantern',s*11.7,0,9.5,30);put('palm',s*10.3,8.55,FL,40*s,.88);put('palm',s*13.25,8.75,FL,100*s,.72);put('palm',s*8.85,-13.9,0,70)
        for y,z in((5.9,2.4),(-6.1,2.35),(-8.0,2.45),(-3.3,2.4),(1.1,2.4)):put('spk',s*(LE-.02),y,z,-90*s)
        for y,z in((-6.1,6.9),(-8.1,6.6),(-3.3,7.3),(3.3,7.3)):put('spk',s*(LE-.02),y,z,-90*s)
        for x,z in((6.25,2.62),(1.9,2.62)):put('spk',s*x,-LN+.02,z,180)
        for x,z in((5.6,7.75),(2.95,7.75)):put('spk',s*x,-LN+.02,z,180)
        for y in(8.4,7.0,5.6,4.2,2.8,1.6):put('pot',s*14.0,y+.13*s,-1.09,37*y,1.35)
        for y,z in((.4,-.83),(-.6,-.83),(-1.7,-.54),(-2.8,-.54),(-3.75,-.27),(-4.9,-.27),(-6.0,0),(-7.0,0),(-7.9,0)):put('pot',s*14.0,y,z,51*y,1.35)
        b=N('psign');b.push(Matrix.Translation((s*13.79,4.9,FL+.55))@Matrix.Rotation(math.radians(-90*s),4,'Z'));sign(b,0,0,.30,.11,0,'ins_auditorium_exit');R.add(*b.all())
    put('lectern',-12.4,8.45,FL,150);put('lantern',0,-12.4,9.9,0)
    for x in(-4.6,-3.35,-2.2,-1.15,0,1.15,2.2,3.35,4.6):put('par',x,-14.01,9.02,180)
    for j,y in enumerate((8.3,9.7,11.8)):
        for x in(-5.4,-2.7,0,2.7,5.4):put('flat',x,y,5.80)
    for y in(7.6,9.0,10.4,11.1,12.5):
        for i in range(12):put('par',-6.9+1.25*i,y,6.22,R_.choice((0,20,-20,160)))
    a=9.76-.14
    for i in range(9):
        x=-8.2+2.05*i;put('plate',x,-a-.12,4.72,180)
        for s in(-1,1):put('plate',s*(a+.12),x,4.72,90*s)
    Zs=lambda y,L,zs:3.14+(zs-3.14)*(y-10.02)/(L-10.02)
    for x in(-6.4,0,6.4):
        for q in((11.3,-1),(13.2,1)):
            for dx in((-1.3,1.3) if x else (-2.2,0,2.2)):
                put('down',x+dx,-q[0],Zs(q[0],LN,3.9)-.002)
                for s in(-1,1):put('down',s*q[0],x+dx,Zs(q[0],LE,3.85)-.002)
    b=N('rods')
    for x,y,z in((11.7,0,9.5),(-11.7,0,9.5),(0,-12.4,9.9)):b.tube((x,y,z),(x,y,13.93),.012,'aud_steel',5)
    R.add(*b.all())
    # ---- light: daylight through all windows, warm spots under the balcony, stage rig
    def win(b0,pts):R.window([wp(*p) for p in pts])
    for s in(-1,1):
        x=s*(LE-.02)
        for z0,z1,h,k in((6.2,8.85,5.25,1.),(9.55,11.3,4.4,1.),(1.2,3.15,5.25,.9)):
            q=[(x,s*h,z0),(x,-s*h,z0),(x,-s*h,z1),(x,s*h,z1)];R.window([wp(*p) for p in q],k)
        # corner rooms and stair halls
        x=s*13.98;q=[(x,-12.4+s*.6,6.0),(x,-12.4-s*.6,6.0),(x,-12.4-s*.6,7.8),(x,-12.4+s*.6,7.8)];R.window([wp(p[0],p[1],p[2]-4.85) for p in q],.05)
        q=[(s*12.05+.6,-14.18,6.0),(s*12.05-.6,-14.18,6.0),(s*12.05-.6,-14.18,7.8),(s*12.05+.6,-14.18,7.8)];R.window([wp(p[0],p[1],p[2]-4.85) for p in q],.05)
        x=s*9.58
        for yc,z in((-16.15,2.0),(-16.3,6.0),(-19.45,5.0)):R.window([wp(x,yc+s*.58,z),wp(x,yc-s*.58,z),wp(x,yc-s*.58,z+1.9),wp(x,yc+s*.58,z+1.9)])
    y=-LN+.02;R.window([wp(5.2,y,9.55),wp(-5.2,y,9.55),wp(-5.2,y,11.0),wp(5.2,y,11.0)],1.)
    y=FS+.05
    for c in(-3.8,0,3.8):R.window([wp(c+.75,y,VZ+.05),wp(c-.75,y,VZ+.05),wp(c-.75,y,VZ+.65),wp(c+.75,y,VZ+.65)],2.)
    lamp=lambda p,*a,**k:R.lamp(wp(*p),*a,**k)
    for x in(-6.4,0,6.4):
        lamp((x,-12.2,3.05),44,(2.6,1.6),2900,'area');lamp((x,-12.2,2.75),34,.3,2800)
        for s in(-1,1):lamp((s*12.1,x,3.1),36,(1.4,2.6),2900,'area');lamp((s*11.9,x,2.75),24,.3,3000)
    for s in(-1,1):
        for q in(-1,1):lamp((s*8.6,q*8.6,8.45),16,.12,2900)
        lamp((s*11.95,-12.3,3.3),3,.15,3200);lamp((s*11.95,-12.3,8.2),9,.2,3200);lamp((s*7.6,-17.0,8.3),28,.2,3800);lamp((s*7.9,-16.2,3.9),16,.15,3400);lamp((s*8.0,-20.7,5.6),18,.15,3400)
    for y in(8.3,9.7,11.8):lamp((0,y,5.74),150,(11,.4),4800,'area')
    for s in(-1,1):lamp((s*11.6,0,6.6),90,(1.,9.),3600,'area',dir=(-s*.75,0,1))   # soft fill for the evening: no such fitting is seen in the photos
    lamp((0,0,8.6),170,(6.,6.),3800,'area',dir=(0,0,1))   # the same towards the dome
    for x in(-2.5,2.5):lamp((x,-13.6,8.7),2300,.1,4600,'spot',(-x*.6-x*.4,24.5,-8.6),angle=34)
    for x in(-3.8,0,3.8):R.put('globe',x,(FN+FS)/2+D,3.52);lamp((x,(FN+FS)/2,3.28),85,.16,4700)
    R.exit(-.9,.9,.08,.68,0)
    v=lambda n,c,l,f:R.view(n,wp(*c),wp(*l),f)
    v('回望大厅',(-.2,10.2,.55),(-.1,-14.4,5.9),73);v('望舞台',(.1,-11.5,1.52),(.1,9,2.6),64);v('二层正中',(0,-10.12,5.45),(.1,12,3.5),72)
    v('门厅',(-2.6,-19.6,1.6),(1.6,-15.2,1.95),62);v('人文日新',(0,.9,-.32),(.0,-14.4,7.9),34);v('楼座侧廊',(-11.6,-7.9,6.6),(6,3.5,6.0),66);v('台口',(-4.3,4.3,-.49),(1.5,12.5,1.8),66)
    return R
