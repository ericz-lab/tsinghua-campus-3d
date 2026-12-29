"""艺术博物馆: public hall and great stair of the Tsinghua University Art Museum (Mario Botta), 1F to 4F.
Frame: y = metres WEST of the entrance glass (W in research/in_tam_lobby.md), x = metres NORTH of the axis.  Plan sizes from the museum's own floor plans, heights by perspective on photo 01."""
from inkit import *
import random
T_='in_tam_lobby_'
kit.SIZE.update({T_+'slat':1,T_+'slatc':1,T_+'slatd':1,T_+'oak':1,T_+'floor':3,T_+'floor4':3,T_+'step':1.6,T_+'conc':3,T_+'band':1.5376})
SL,SC,SD,OAK,FL,FL4,ST,CO,BA=[T_+k for k in('slat','slatc','slatd','oak','floor','floor4','step','conc','band')]
PLAIN.update(tl_white=((.78,.775,.75),.55,0),tl_par=((.80,.795,.77),.5,0),tl_coff=((.76,.75,.73),.6,0),tl_blk=((.018,.020,.022),.42,.2),tl_gloss=((.008,.009,.010),.08,0),tl_dark=((.045,.044,.043),.6,0),tl_cream=((.66,.63,.56),.65,0),tl_jamb=((.115,.13,.155),.5,.1),tl_louv=((.10,.10,.10),.6,0),
  tl_door=((.030,.037,.047),.45,.2),tl_groove=((.12,.12,.12),.6,0),tl_bronze=((.035,.028,.022),.28,.6),tl_pot=((.16,.055,.03),.6,0),tl_leaf=((.075,.145,.035),.5,0),tl_leaf2=((.105,.165,.050),.5,0),tl_trunk=((.22,.20,.10),.7,0),tl_grey=((.30,.30,.30),.5,0),
  tl_red=((.40,.03,.025),.5,0),tl_bench=((.055,.032,.020),.45,0),tl_steel=((.55,.55,.54),.3,.9),tl_soff=((.27,.23,.165),.7,0),tl_pave=((.17,.165,.155),.8,0),tl_neck=((.12,.125,.13),.5,.3),tl_paper=((.70,.72,.74),.6,0),tl_ash=((.56,.475,.38),.5,0),tl_nose=((.050,.051,.054),.45,0),tl_court=((.10,.10,.10),.8,0),tl_shelf=((.66,.63,.52),.6,0),tl_vest=((.022,.022,.023),.5,0))
EMIT.update(tl_lamp=((1,.88,.70),16.),tl_spot=((1,.86,.66),12.),tl_step=((1,.96,.88),.8),tl_exit=((.05,1.,.32),1.6),tl_scr=((.45,.62,.85),1.2),tl_pend=((1,.80,.52),6.))
Z2,Z3,Z4=5.45,10.90,16.35;ZC=14.1;ZT=21.5;RS=16.35/102   # floors, lobby ceiling, 4F ceiling, riser
HX=15.75;WW=24.2;NX=7.8                                  # half width of the hall, west wall, half width of the 4F nave
FLT=[(19.35,24.55),(27.1,32.3),(36.1,41.3),(43.4,48.6),(52.1,57.3),(59.5,64.7)]
_P=np.polynomial.Polynomial.fit([8.,11.3,14.6,18,19.05,21.3,24.2,27.9,31.2,34.5,37.8,41.1,44.4,47.8,51.1,54.4,57.7,61,64.9],[1.55,2.2,2.8,3.33,3.48,3.70,3.95,4.20,4.40,4.54,4.60,4.57,4.44,4.20,3.90,3.50,2.98,2.42,1.68],6)
ci=lambda w:float(_P(w))           # clear half width of the lens
co=lambda w:ci(w)+.57              # outside of the slat wall
def span(a,z,n):return [a+(z-a)*i/n for i in range(n+1)]
def zf(w):
    """level of the stair at w (nosing line)"""
    z=0
    for a,e in FLT:
        if w<=a:return z
        if w<e:return z+17*RS*(w-a)/(e-a)
        z+=17*RS
    return z
def q4(b,a,c,z0a,z1a,z0b,z1b,m,u0,du,V_=2.4,U=.6):
    """upright quad over plan line a->c, slats upright"""
    b.face([(*a,z0a),(*c,z0b),(*c,z1b),(*a,z1a)],m,[(u0/U,z0a/V_),((u0+du)/U,z0b/V_),((u0+du)/U,z1b/V_),(u0/U,z1a/V_)])
def wood(b,pts,m=OAK,ax=2,U=.9,V_=2.4):
    """oak face, grain along axis ax (0,1,2)"""
    P=[V(p) for p in pts];n=(P[1]-P[0]).cross(P[2]-P[0]).normalized();g=V([1. if i==ax else 0. for i in range(3)]);g=(g-n*g.dot(n)).normalized();t=g.cross(n);b.face(P,m,[(p.dot(t)/U,p.dot(g)/V_) for p in P])
def wbox(b,x0,x1,y0,y1,z0,z1,m=OAK,ax=2,skip='',U=.9):
    a,c,d,e,f,g,h,i=(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)
    for k,q in dict(b=(e,d,c,a),t=(f,g,h,i),s=(a,c,g,f),e=(c,d,h,g),n=(d,e,i,h),w=(e,a,f,i)).items():
        if k not in skip:wood(b,q,m,ax if not(ax==2 and k in 'bt') else 0,U)
def lid(b,x0,x1,y0,y1,z,m,along='x'):
    """slatted ceiling; along = direction the slats run"""
    P=[(x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z)];b.face(P,m,[((p[1]/.6,p[0]/2.4) if along=='x' else (p[0]/.6,p[1]/2.4)) for p in P])
def sign(b,n,p,w,h,face,d=0):
    """sign centred at p, seen when looking along `face` (0 = +y, 90 = +x: clockwise)"""
    with b.at(p[0],p[1],p[2],-face):b.face([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],'ins_tam_lobby_'+n,[(0,0),(1,0),(1,1),(0,1)])
# ------------------------------------------------------------------ the glass walls: black tube trusses
def steel(b,u0,u1,n,doors,top=ZC,strong=False,ends=(.09,.09)):
    """local frame: u along the wall, y inwards; doors: list of (ua,ub,leaves)"""
    B_='tl_blk';w=(u1-u0)/n
    for k in range(n+1):
        u=u0+w*k;s=ends[0] if k==0 else -ends[1] if k==n else 0;u+=s
        for d in(.10,.68):b.tube((u,d,0),(u,d,top),.078,B_,8)
        m=22;
        for i in range(m):
            z0,z1=.1+(top-.2)*i/m,.1+(top-.2)*(i+1)/m;d0,d1=(.12,.66) if i%2 else(.66,.12);b.tube((u,d0,z0),(u,d1,z1),.034,B_,5)
        b.box(u-.09,u+.09,-.06,.06,0,top,B_,'nb')
    for z,h in((.04,.08),(2.2,.10),(3.37,.13),(5.40,.08),(8.72,.12),(9.73,.08),(10.85,.10),(top-.05,.10)):
        if z<.1:continue
        if z in(3.37,5.40,10.85):b.tube((u0,.005,z),(u1,.005,z),h*.72,B_,4)      # edge up: a flat top here would count as a floor in the walking map
        else:b.box(u0,u1,-.05,.06,z-h/2,z+h/2,B_,'ew')
    for k in range(n):
        a,e=u0+w*k,u0+w*(k+1);c=(a+e)/2
        for z0,z1 in((5.44,8.66),(10.90,top-.1)):b.box(c-.03,c+.03,-.04,.03,z0,z1,B_,'nbt')
        b.tube((a+.05,.10,3.42),(e-.05,.10,8.68),.042,B_,6);b.tube((e-.05,.19,3.42),(a+.05,.19,8.68),.042,B_,6)
        b.face([(a,-.02,0),(e,-.02,0),(e,-.02,top),(a,-.02,top)],'in_glass')
        if strong:         # the side walls carry a second, lying truss at door height
            b.tube((a,.68,3.37),(e,.68,3.37),.05,B_,6)
            for i in range(6):p,q=a+w*i/6,a+w*(i+1)/6;b.tube((p,.12 if i%2 else .66,3.37),(q,.66 if i%2 else .12,3.37),.022,B_,5)
    U=[]
    for a,e,m in doors:
        lw=(e-a)/m;U.append((a,e))
        for i in range(m+1):b.box(a+lw*i-(.075 if i%2==0 else .05),a+lw*i+(.075 if i%2==0 else .05),-.05,.05,0,2.15,B_,'nbt')
        b.box(a,e,-.04,.04,0,.24,B_,'bew');b.box(a,e,-.04,.04,1.04,1.13,B_,'ew')
        for i in range(1,m,2):
            c=a+lw*i;R=.17;P=[(c+R*math.sin(t),.075,1.08+R*math.cos(t)) for t in [2*math.pi*j/12 for j in range(12)]]
            for j in range(12):b.tube(P[j],P[(j+1)%12],.012,'tl_steel',4)
            b.box(c-.17,c+.17,.02,.05,2.22,2.34,'tl_exit','n' if 0 else '')
    return U
def nozzle(b):
    """round air jet, looking to -y"""
    M=Matrix.Rotation(math.radians(90),4,'X');b.push(M);b.lathe([(.35,0),(.35,.05),(.31,.10),(.255,.13),(.255,.20),(.20,.22)],'tl_white',24);b.lathe([(.20,.22),(.15,.12)],'tl_blk',24);b.lathe([(.15,.12),(0,.12)],'tl_gloss',24);b.pop()
def shell_hall(R):
    b=B('hall')
    # floor of the hall, flush up to the passages; two corner boxes stay out
    for x0,x1,y0,y1 in((-7.9,7.9,0,8.3),(-HX,HX,8.3,WW)):b.face([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],FL)
    W=[8.0]+[8.3+(WW-8.3)*i/20 for i in range(21)]
    lid(b,-7.9,7.9,0,8.0,ZC,SC)
    for w0,w1 in zip(W,W[1:]):           # ceiling left and right of the boat-shaped slot
        X=HX if w0>=8.3-.01 else 7.9
        for s in(1,-1):
            P=[(s*ci(w0),w0,ZC),(s*ci(w1),w1,ZC),(s*X,w1,ZC),(s*X,w0,ZC)][::s];b.face(P,SC,[(p[1]/.6,p[0]/2.4) for p in P])
    for s in(1,-1):
        b.box(s*7.9,s*HX,8.3,8.31,0,ZC,'tl_white','nbtew');b.face([(s*7.9,0,0),(s*7.9,8.3,0),(s*7.9,8.3,ZC),(s*7.9,0,ZC)],'tl_white');b.box(s*7.9,s*HX,8.3,8.315,0,.10,'tl_grey','sbew');b.box(s*7.885,s*7.9,.1,8.3,0,.10,'tl_grey','b')
        for z in(3.44,5.03,6.5):
            with b.at(s*9.45,8.31,z,180):nozzle(b)
            with b.at(s*7.9,5.7,z,90 if s<0 else -90):nozzle(b)
        # camera, loudspeakers
        b.box(s*10.7-.09,s*10.7+.09,8.31,8.44,2.35,2.62,'tl_white');b.box(s*8.2-.07,s*8.2+.07,8.31,8.36,2.5,2.62,'tl_white');b.ball(.10,s*7.72,4.9,4.55,'tl_white',10);b.box(s*7.72,s*7.9,4.86,4.94,4.6,4.68,'tl_white')
        # dark screens on the inner faces
        for y0,y1 in ((4.3,6.0),(1.2,2.6)) if s>0 else ((1.3,2.3),(2.5,4.4),(4.6,6.5)):
            b.box(s*7.84,s*7.9,y0,y1,.75,2.35,'tl_gloss','w' if s<0 else 'e');sign(b,'disp',(s*7.835,(y0+y1)/2,1.6),y1-y0-.14,1.4,90*s)
    # west wall: white above, glazed fronts below, banners
    for s in(1,-1):
        x0,x1=s*8.05,s*HX;b.box(x0,x1,WW,WW+.02,2.55,ZC,'tl_white','nbew');b.box(x0,x1,WW,WW+.4,2.43,2.55,'tl_blk','new')
    bn=[('s1',-15.35,-13.62),('s2',-13.46,-10.36),('s3',-10.20,-8.50),('n1',8.50,10.22),('n2',10.42,13.52),('n3',13.70,15.42)]
    for n,x0,x1 in bn:
        zm=2.2+11.8/2;y=WW-.05
        for k,z0,z1 in(('a',zm,14.0),('b',2.2,zm)):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],f'ins_tam_lobby_{n}{k}',[(0,0),(1,0),(1,1),(0,1)])
        b.box(x0,x1,y,y+.03,2.18,2.2,'tl_blk')
    # columns .82 m thick; round their heads the slats stop short: a serrated black hole
    for w in(16.3,WW):
        for s in(1,-1):
            b.lathe([(.41,0),(.41,ZC-.004)],CO,40,s*8.1,w)
            for i in range(-7,8 if w<20 else 0):
                y=i*.075;h=math.sqrt(max(.0,.545**2-y*y));h>.05 and b.face([(s*8.1-h,w+y,ZC-.004),(s*8.1-h,w+y+.075,ZC-.004),(s*8.1+h,w+y+.075,ZC-.004),(s*8.1+h,w+y,ZC-.004)],'tl_gloss')
    # downlights on the third points of the 8.1 m bays (photos 01 and 02)
    for k in range(9):
        w=23.25-2.62*k
        for i in range(6):
            x=1.35+2.7*i
            if x>(HX if w>8.5 else 7.9)-.3 or (w>7.7 and x<ci(max(8,w))+.42):continue
            for s in(1,-1):
                b.box(s*x-.13,s*x+.13,w-.13,w+.13,ZC-.012,ZC-.002,'tl_blk','t');b.lathe([(.095,ZC-.02),(0,ZC-.02)],'tl_lamp',12,s*x,w)
                if (k,i) in((1,4),(4,1),(7,1),(4,4),(7,4)):b.box(s*(x+.45)-.13,s*(x+.45)+.13,w-.13,w+.13,ZC-.012,ZC-.002,'tl_blk','t')   # loudspeaker beside the lamp
    for x in(-4.3,4.3):
        b.lathe([(.07,ZC),(.07,ZC-.13),(.125,ZC-.15),(.135,ZC-.36),(.11,ZC-.40)],'tl_white',14,x,16.35);b.lathe([(.11,ZC-.40),(.10,ZC-.47),(.05,ZC-.52),(0,ZC-.53)],'tl_gloss',14,x,16.35)
    R.add(b);g=B('glasswalls')
    with g.at(0,0,0,0):
        steel(g,-7.9,7.9,4,[(-7.9+3.95*k+.12+1.86*j,-7.9+3.95*k+.12+1.86*(j+1),2) for k in range(4) for j in(0,1)])
    with g.at(HX,0,0,90):steel(g,8.3,WW,4,[(14.15,18.35,4)],strong=True,ends=(.09,.48))
    with g.at(-HX,0,0,-90):steel(g,-WW,-8.3,4,[(-18.35,-14.15,4)],strong=True,ends=(.48,.09))
    R.add(g)
def shops(R):
    """what one sees through the glass under the banners: café (south), shop (north); inside only roughly known"""
    b=B('shops');y0,y1=WW,WW+3.6
    for s in(1,-1):
        x0,x1=(8.6,HX) if s>0 else (-HX,-8.6);b.face([(x0,y0,.005),(x1,y0,.005),(x1,y1,.005),(x0,y1,.005)],FL);b.face([(x0,y0,2.5),(x0,y1,2.5),(x1,y1,2.5),(x1,y0,2.5)],'tl_white')
        for x in(x0,x1):b.face([(x,y0,0),(x,y1,0),(x,y1,2.5),(x,y0,2.5)],'tl_white')
        for i in range(6):b.box(x0+(x1-x0)*i/5-.03,x0+(x1-x0)*i/5+.03,y0+.0,y0+.06,0,2.43,'tl_blk','nbt')
        b.box(x0,x1,y0,y0+.06,0,.08,'tl_blk','bew');b.face([(x0,y0+.03,.08),(x1,y0+.03,.08),(x1,y0+.03,2.43),(x0,y0+.03,2.43)],'in_glass')
        if s<0:
            q4(b,(x0,y1),(x1,y1),0,2.5,0,2.5,SL,0,x1-x0);wbox(b,x0+1.2,x1-1.6,y0+1.9,y0+2.4,0,1.05,SL,2,'b',.6)
            for x in(-14.6,-13.0,-11.4):b.lathe([(.11,1.95),(.03,2.12)],'tl_blk',12,x,y0+2.1);b.tube((x,y0+2.1,2.12),(x,y0+2.1,2.5),.006,'tl_blk',4);b.lathe([(.07,1.96),(0,1.96)],'tl_pend',10,x,y0+2.1)
        else:
            b.face([(x0,y1,0),(x1,y1,0),(x1,y1,2.5),(x0,y1,2.5)],'tl_shelf')
            for i in range(13):x=x0+(x1-x0)*i/12;b.box(x-.012,x+.012,y1-.3,y1-.002,.1,2.3,'tl_shelf','n')
            for z in(.1,.65,1.2,1.75,2.3):b.box(x0,x1,y1-.3,y1-.002,z-.012,z+.012,'tl_shelf','n')
            rr=random.Random(3)
            for i in range(12):
                for z in(.112,.662,1.212,1.762):
                    if rr.random()<.72:x=x0+(x1-x0)*(i+.5)/12;w=rr.uniform(.08,.2);b.box(x-w,x+w,y1-.24,y1-.06,z,z+rr.uniform(.12,.38),rr.choice(('tl_paper','tl_grey','tl_red','tl_bench','tl_cream','tl_door')),'b')
        b.box(x0+.5,x1-.5,y0+1.0,y0+1.08,2.47,2.495,'tl_lamp','t');R.lamp(((x0+x1)/2,y0+1.3,2.4),32,(5,.4),4000,'area')
    R.add(b)
# ------------------------------------------------------------------ the slat lens
DR=[(33.3,35.1,Z2),(49.45,51.25,Z3)]        # doors in the slat walls: y0,y1,sill
def lens(R):
    b=B('lens')
    W=sorted(set([round(v,3) for v in span(WW,64.9,60)]+[v for d in DR for v in d[:2]]+[33.9,38.0,53.5]));E=span(8.0,WW,22)
    for s in(1,-1):
        u=0
        for w0,w1 in zip(E,E[1:]):                 # beam over the hall
            du=w1-w0;a,c=(s*ci(w0),w0),(s*ci(w1),w1);q4(b,a,c,ZC,Z4+1.06,ZC,Z4+1.06,SL,w0,du);a,c=(s*co(w0),w0),(s*co(w1),w1);q4(b,a,c,Z4,Z4+1.06,Z4,Z4+1.06,SL,w0,du)
            b.face([(s*ci(w0),w0,ZC+.002),(s*ci(w1),w1,ZC+.002),(s*(ci(w1)+.02),w1,ZC+.002),(s*(ci(w0)+.02),w0,ZC+.002)],'tl_blk') if 0 else None
        for w0,w1 in zip(W,W[1:]):
            du=w1-w0;m=(w0+w1)/2;top=Z4+1.06;a,c=(s*ci(w0),w0),(s*ci(w1),w1);z0=zf(m)-.35 if m<64.7 else Z4-.2;z0=max(z0,0) if m<27 else z0
            D=next((d for d in DR if d[0]-.01<m<d[1]+.01),None);q4(b,a,c,D[2]+3.0 if D else z0,top,D[2]+3.0 if D else z0,top,SL,w0,du)
            A,C=(s*co(w0),w0),(s*co(w1),w1);q4(b,A,C,Z4,top,Z4,top,SL,w0,du)
            for f0,f1,lim in((0,3.3,33.9),(Z2,Z2+3.3,38.0),(Z3,ZC,53.5)):          # outside, seen from the passages
                if m<lim:
                    z=f0
                    if D and abs(D[2]-f0)<.1:z=f0+3.0
                    q4(b,A,C,z,f1,z,f1,SL,w0,du)
        for d0,d1,z in DR:
            for w in(d0,d1):b.face([(s*ci(w),w,z),(s*co(w),w,z),(s*co(w),w,z+3),(s*ci(w),w,z+3)],'tl_blk')
            b.face([(s*ci(d0),d0,z+3),(s*ci(d1),d1,z+3),(s*co(d1),d1,z+3),(s*co(d0),d0,z+3)],'tl_blk');b.face([(s*ci(d0),d0,z),(s*ci(d1),d1,z),(s*co(d1),d1,z),(s*co(d0),d0,z)],ST)
            c=s*(ci(d0)+co(d0))/2;b.box(c-.10,c+.10,d0,d0+.012,z+1.40,z+1.70,'tl_white');b.box(c-.06,c+.06,d0+.012,d0+.015,z+1.52,z+1.65,'tl_red')
        # broad oak top of the parapet
        A=E+W[1:]
        for w0,w1 in zip(A,A[1:]):
            wood(b,[(s*(ci(w0)-.02),w0,Z4+1.12),(s*(ci(w1)-.02),w1,Z4+1.12),(s*(co(w1)+.02),w1,Z4+1.12),(s*(co(w0)+.02),w0,Z4+1.12)][::s],OAK,1)
            for f,e in((ci,-.02),(co,.02)):b.face([(s*(f(w0)+e),w0,Z4+1.085),(s*(f(w1)+e),w1,Z4+1.085),(s*(f(w1)+e),w1,Z4+1.12),(s*(f(w0)+e),w0,Z4+1.12)],OAK);b.face([(s*f(w0),w0,Z4+1.06),(s*f(w1),w1,Z4+1.06),(s*(f(w1)+e),w1,Z4+1.085),(s*(f(w0)+e),w0,Z4+1.085)],'tl_blk')
        # end blocks: at the stair head and at the mouth
        w=64.9;x0,x1=sorted((s*(ci(w)-.02),s*(co(w)+.02)));wbox(b,x0,x1,w,w+.12,Z4-.0,Z4+1.12,OAK,2,'b')
        w=8.0;x0,x1=sorted((s*(ci(w)-.0),s*(co(w)+.02)));wbox(b,x0,x1,w-.06,w,Z4,Z4+1.12,OAK,2,'b')
        x0,x1=sorted((s*ci(WW),s*co(WW)));wbox(b,x0,x1,WW-.04,WW,3.40,ZC,OAK,2,'bn')
        # low wall along the first flight: slats, sloping oak top, block at the foot
        L=span(19.05,WW,8);tz=lambda w:1.09+2.36*(w-19.05)/(WW-19.05)
        for w0,w1 in zip(L,L[1:]):
            for f in(ci,co):q4(b,(s*f(w0),w0),(s*f(w1),w1),0,tz(w0),0,tz(w1),SL,w0,w1-w0)
            wood(b,[(s*ci(w0),w0,tz(w0)),(s*ci(w1),w1,tz(w1)),(s*co(w1),w1,tz(w1)),(s*co(w0),w0,tz(w0))][::s],OAK,1)
        wood(b,[(s*ci(19.05),19.05,0),(s*co(19.05),19.05,0),(s*co(19.05),19.05,1.09),(s*ci(19.05),19.05,1.09)][::s])
    # east end of the slot: black glass, clear guard above
    x=ci(8.0);b.face([(-x,8.0,ZC),(x,8.0,ZC),(x,8.0,Z4),(-x,8.0,Z4)],'tl_gloss');b.box(-.012,.012,7.99,8.02,ZC,Z4,'tl_grey','s')
    b.face([(-x,8.0,Z4),(x,8.0,Z4),(x,8.0,Z4+1.06),(-x,8.0,Z4+1.06)],'in_glass');b.box(-x,x,7.98,8.02,Z4+1.06,Z4+1.10,'tl_blk','ew')
    for ys in(8.012,):
        for sx in(-1.05,-.35,.35,1.05):
            for z in(ZC+.75,Z4-.2):[b.box(sx+e-.05,sx+e+.05,ys,ys+.02,z-.006,z+.006,'tl_grey','s') for e in(-.06,.06)]
    R.add(b)
def rail(b,P,side_brackets=None,r=.040):
    """thick oak rail with a flattened section"""
    for a,c in zip(P,P[1:]):
        b.tube((a[0],a[1],a[2]+.036),(c[0],c[1],c[2]+.036),r,OAK,8);b.tube((a[0],a[1],a[2]-.036),(c[0],c[1],c[2]-.036),r,OAK,8)
def stair(R):
    b=B('stair');XC=1.80      # outside of the inner cheeks
    lv=0
    for k,(a,e) in enumerate(FLT):
        t=(e-a)/16;z=lv
        for i in range(17):
            w0=a+t*i;w1=w0+t if i<16 else w0;z1=z+RS
            for s in(1,-1):
                x0=XC if k in(0,2) else 0;f=lambda w:s*(ci(w)+.02)
                [b.face([(s*x0,w0,za),(f(w0),w0,za),(f(w0),w0,zb),(s*x0,w0,zb)][::s],mm) for za,zb,mm in((z,z1-.022,ST),(z1-.022,z1,'tl_nose'))]
                n0,n1=w0+.055,w0+.075
                if i<16:
                    if s*x0==0:
                        if s>0:
                            for y0,y1,m in((w0,n0,ST),(n0,n1,'tl_groove'),(n1,w1,ST)):b.face([(-ci(y0)-.02,y0,z1),(ci(y0)+.02,y0,z1),(ci(y1)+.02,y1,z1),(-ci(y1)-.02,y1,z1)],m)
                    else:
                        for y0,y1,m in((w0,n0,ST),(n0,n1,'tl_groove'),(n1,w1,ST)):b.face([(s*x0,y0,z1),(f(y0),y0,z1),(f(y1),y1,z1),(s*x0,y1,z1)][::s],m)
                # the slats end on a saw-tooth (photo 02): a deep black notch with a marker light on every second tread, a small one between
                if i<16:
                    L,h,w=(.31,.32,w0+.004) if i%2 else (.13,.13,w0+.004);g=lambda y:s*(ci(y)-.006);b.face([(g(w),w,z1),(g(w+L),w+L,z1),(g(w),w,z1+h)],'tl_blk')
                    if i%2:x=ci(w0+.07);b.box(s*(x-.012),s*(x-.007),w0+.03,w0+.11,z1+.06,z1+.12,'tl_step')
            z=z1
        lv=z
        nx=FLT[k+1][0] if k<5 else None
        if nx:
            g=span(e,nx,max(2,int((nx-e)/.6)))
            for y0,y1 in zip(g,g[1:]):
                for s in(1,-1):
                    if not any(d[0]-.3<(y0+y1)/2<d[1]+.3 for d in DR):b.face([(s*(ci(y0)-.005),y0,lv),(s*(ci(y1)-.005),y1,lv),(s*(ci(y1)-.005),y1,lv+.05),(s*(ci(y0)-.005),y0,lv+.05)],'tl_blk')
                b.face([(-ci(y0)-.02,y0,lv),(ci(y0)+.02,y0,lv),(ci(y1)+.02,y1,lv),(-ci(y1)-.02,y1,lv)],ST)
    b.face([(-ci(64.7)-.02,64.7,Z4),(ci(64.7)+.02,64.7,Z4),(ci(65.02)+.02,65.02,Z4),(-ci(65.02)-.02,65.02,Z4)],FL4)
    # cheeks and panels of the two openings
    for a,e,f in((FLT[0][0]-.25,FLT[0][1],0.),(FLT[2][0]-.0,FLT[2][1],Z2)):
        z1=f+17*RS+1.07;z0=f+1.09
        for s in(1,-1):
            for x in(1.375,XC):q4(b,(s*x,a),(s*x,e+.35),f,z0,f,z1,SL,a,e+.35-a) if 0 else b.face([(s*x,a,f),(s*x,e,f),(s*x,e,z1),(s*x,a,z0)],SL,[(a/.6,0),(e/.6,0),(e/.6,(z1-f)/2.4),(a/.6,(z0-f)/2.4)])
            wood(b,[(s*1.375,a,z0),(s*XC,a,z0),(s*XC,e,z1),(s*1.375,e,z1)][::s],OAK,1);wood(b,[(s*1.375,a,f),(s*XC,a,f),(s*XC,a,z0),(s*1.375,a,z0)][::s])
            rail(b,[(s*(XC+.09),a+.12,f+.90),(s*(XC+.09),e+.05,f+17*RS+.90)])
            for j in range(4):w=a+.5+(e-a-1)*j/3;zz=f+17*RS*(w-a)/(e-a)+.86;b.box(s*XC,s*(XC+.09),w-.015,w+.015,zz-.05,zz-.02,'tl_blk')
        y0,y1=e,e+.36;zb=f+2.42
        # panel of real slats on black, oak top, black lintel
        for yy,d,lo in((y0,-1,zb),(y1,1,f+17*RS)):
            b.face([(-XC,yy,lo),(XC,yy,lo),(XC,yy,z1-.04),(-XC,yy,z1-.04)],'tl_blk')
            n=36;p=2*(XC if d>0 else 1.375)/n
            for i in range(n):x=-(XC if d>0 else 1.375)+p*(i+.5);b.box(x-.024,x+.024,min(yy,yy+d*.035),max(yy,yy+d*.035),lo,z1-.04,'tl_ash',('s' if d>0 else 'n')+'bt')
        wbox(b,-XC-.02,XC+.02,y0-.05,y1+.05,z1-.04,z1,OAK,0)
        for s in(1,-1):b.face([(s*XC,y0,f+17*RS),(s*XC,y1,f+17*RS),(s*XC,y1,z1-.04),(s*XC,y0,z1-.04)],SL,[(0,0),(.6,0),(.6,.5),(0,.5)])
        b.box(-1.375,1.375,y0-.02,y0+.45,f+2.02,f+2.42,'tl_blk','ewn')
    sign(b,'toilet',(0,FLT[0][1]-.026,2.22),1.24,.18,0)
    # behind the 1F opening: down to the basement stair
    y0,y1=FLT[0][1],32.4
    b.face([(-1.375,18.9,.004),(1.375,18.9,.004),(1.375,27,.004),(-1.375,27,.004)],FL)
    for i in range(11):w=27+.32*i;b.face([(-1.375,w,-.16*i),(1.375,w,-.16*i),(1.375,w,-.16*(i+1)),(-1.375,w,-.16*(i+1))][::-1],ST);b.face([(-1.375,w,-.16*(i+1)),(1.375,w,-.16*(i+1)),(1.375,w+.32 if i<10 else y1,-.16*(i+1)),(-1.375,w+.32 if i<10 else y1,-.16*(i+1))],ST)
    for s in(1,-1):
        b.face([(s*1.375,y0,-1.8),(s*1.375,y1,-1.8),(s*1.375,y1,2.45),(s*1.375,y0,2.45)],SD,[(y0/.6,-.7),(y1/.6,-.7),(y1/.6,1),(y0/.6,1)]);rail(b,[(s*1.29,27,.9),(s*1.29,30.3,-.75)])
    q4(b,(-1.375,y1),(1.375,y1),-1.8,2.45,-1.8,2.45,SD,0,2.75);lid(b,-1.375,1.375,y0+.45,y1,2.42,SD)
    for w in(26.3,29.3):b.box(-.09,.09,w-.09,w+.09,2.40,2.415,'tl_spot','t');R.lamp((0,w,2.3),16,.3,4200,'area')
    # behind the 2F opening: glass front and a closed dark room with two rows of small lamps
    y0,y1=FLT[2][1],49.2;f=Z2;b.face([(-1.375,36.1,f+.002),(1.375,36.1,f+.002),(1.375,y0,f+.002),(-1.375,y0,f+.002)],ST);b.face([(-1.375,y0,f),(1.375,y0,f),(1.375,y1,f),(-1.375,y1,f)],FL4)
    for s in(1,-1):b.face([(s*1.375,y0,f),(s*1.375,y1,f),(s*1.375,y1,f+2.45),(s*1.375,y0,f+2.45)],'tl_dark');b.box(s*1.375,s*.62,y0+.42,y0+.43,f,f+2.02,'in_glass','nbtew');b.box(s*.62-.03,s*.62+.03,y0+.40,y0+.45,f,f+2.02,'tl_blk','bt');b.box(s*.05,s*.62,y0+.44,y0+.45,f,f+2.02,'in_glass','nbtew');b.box(s*.03-.012,s*.03+.012,y0+.36,y0+.40,f+.8,f+1.35,'tl_steel')
    b.face([(-1.375,y1,f),(1.375,y1,f),(1.375,y1,f+2.45),(-1.375,y1,f+2.45)],'tl_dark');b.face([(-1.375,y0,f+2.44),(-1.375,y1,f+2.44),(1.375,y1,f+2.44),(1.375,y0,f+2.44)],'tl_blk')
    for s in(1,-1):
        for i in range(6):b.box(s*.7-.05,s*.7+.05,y0+1.2+i*1.1-.05,y0+1.3+i*1.1,f+2.415,f+2.43,'tl_spot','t')
    R.lamp((0,45,f+2.3),80,(1.2,5),5500,'area')
    # rails on the slat walls: follow flights and landings, stop at the doors
    K=[(19.3,19.3-19.35)]
    for s in(1,-1):
        segs=[];cur=[]
        w=19.25
        brk=[d[:2] for d in DR]
        P=sorted(set([19.25]+[q for a,e in FLT for q in(a,e)]+span(19.25,64.6,38)+[d[0]-.15 for d in DR]+[d[1]+.15 for d in DR]))
        for w in P:
            if any(d0-.1<w<d1+.1 for d0,d1 in brk):
                if cur:segs.append(cur);cur=[]
                continue
            cur.append((s*(ci(w)-.10),w,zf(w)+.92))
        segs.append(cur)
        for q in segs:
            rail(b,q)
            for p in q[::2]:b.box(p[0],p[0]+s*.10,p[1]-.015,p[1]+.015,p[2]-.09,p[2]-.06,'tl_blk')
        for w,z in((25.3,17*RS+.45),(35.6,Z2+.45),(42.6,Z2+17*RS+.45),(51.7,Z3+.45),(58.4,Z3+17*RS+.45)):
            an=math.degrees(math.atan2(ci(w+.2)-ci(w-.2),.4));sign(b,'exit',(s*(ci(w)-.03),w,z),.34,.107,90*s+(an if s>0 else -an))
        for w,z in((25.5,6.3),(38.5,10.3),(46.5,13.6)):      # wall cameras
            b.box(s*(ci(w)-.10),s*ci(w),w-.03,w+.03,z,z+.05,'tl_white');b.tube((s*(ci(w)-.14),w+.12,z+.03),(s*(ci(w)-.10),w-.20,z-.02),.05,'tl_white',10)
    R.add(b)
def passages(R):
    """1F, 2F and 3F beside the stair, balconies to the hall"""
    b=B('pass');X=7.95
    for s in(1,-1):
        for f,h,lim,wm,fm,cm in((0,3.3,39.8,'tl_dark',FL4,SD),(Z2,3.3,38.0,'tl_cream',FL4,SD),(Z3,3.2,53.5,'tl_white',FL4,SD)):
            G=sorted(set(span(WW,lim,int((lim-WW)/.75))+([33.9] if f==0 else [])))
            for w0,w1 in zip(G,G[1:]):
                a0,a1=(co(w0),co(w1)) if not(f==0 and w0>=33.9) else (0,0);P=[(s*a0,w0),(s*X,w0),(s*X,w1),(s*a1,w1)][::s]
                Y=lambda y,on:y+.275 if y==WW and on else y      # the balcony fronts stand on the first 28 cm
                b.face([(p[0],Y(p[1],f>0),f) for p in P],fm);b.face([(p[0],Y(p[1],f<Z3),f+h) for p in P[::-1]],cm,[(Y(p[1],f<Z3)/.6,p[0]/2.4) for p in P[::-1]])
                b.face([(p[0],p[1]-(.015 if p[1]==WW else 0),f+h+1.70) for p in P],'tl_blk') if f+h+1.70<Z4-.5 and w1<53.6 else None    # closes the ceiling void (never seen)
            b.face([(s*X,WW,f),(s*X,lim,f),(s*X,lim,f+h),(s*X,WW,f+h)][::-s],wm);b.box(s*X,s*(X-.015),WW,lim,f,f+.1,'tl_grey' if f else 'tl_blk','b')
            a=co(lim) if f else 0;b.face([(s*a,lim,f),(s*X,lim,f),(s*X,lim,f+h),(s*a,lim,f+h)][::s],wm)
            for w in ((26.5,29.5,32.5,36.5) if f==0 else (26,29,32,35.5) if f==Z2 else (26,30,34,38,42,46,50.4)):
                b.box(s*6.55-.12,s*6.55+.12,w-.12,w+.12,f+h-.012,f+h-.002,'tl_blk','t');b.lathe([(.085,f+h-.02),(0,f+h-.02)],'tl_spot',12,s*6.55,w)
        # balcony fronts
        x0,x1=sorted((s*(co(WW)+.004),s*8.05))
        for z0,z1 in((3.3,6.55),(8.75,12.0)):
            b.box(x0,x1,WW-.02,WW+.28,z0,z1-.05,'tl_par','ewt');wbox(b,x0,x1,WW-.03,WW+.30,z1-.05,z1,OAK,0,'ew')
        b.box(x0,x1,WW,WW+.1,13.75,ZC,'tl_blk','new')
        # hall 2/3 lifts closed at the opening, plan only
        b.box(s*(X-.02),s*X,34.0,38.6,0,2.6,'tl_door','b')
        for w in(34.0,35.15,36.3,37.45):b.box(s*(X-.03),s*(X-.02),w-.01,w+.01,0,2.6,'tl_blk','b')
        # doors to halls 5/6 and lifts
        for w0,w1 in((28.5,32.0),(36.4,40.2)):
            b.box(s*(X-.03),s*X,w0,w1,Z3,Z3+2.7,'tl_door','b')
            for w in span(w0,w1,8):b.box(s*(X-.045),s*(X-.03),w-.012,w+.012,Z3,Z3+2.7,'tl_blk','bt')
        a=co(38.0);b.box(s*(a+.4),s*(X-.4),37.97,38.0,Z2,Z2+2.5,'tl_door','nb');b.box(s*(a+X)/2-.01,s*(a+X)/2+.01,37.955,37.97,Z2,Z2+2.5,'tl_blk','nb')
        sign(b,'num',(s*(X-.03),25.9,1.98),.94,.40,90*s)
        b.box(s*6.3-.21,s*6.3+.21,26.9,26.95,2.99,3.13,'tl_blk');sign(b,'exit',(s*6.3,26.894,3.06),.40,.126,0)
    # corridor behind the stair, hall 2 closed
    b.face([(-co(33.9),33.9,0),(co(33.9),33.9,0),(co(33.9),33.9,3.3),(-co(33.9),33.9,3.3)],SL,[(0,0),(2*co(33.9)/.6,0),(2*co(33.9)/.6,1.4),(0,1.4)])
    b.box(-3.4,3.4,39.76,39.8,0,2.9,'tl_door','nb')
    for x in span(-3.4,3.4,15):b.box(x-.012,x+.012,39.745,39.76,0,2.9,'tl_blk','nb')
    R.add(b)
# ------------------------------------------------------------------ 4F nave
OPN=[(57.2,64.9,4.4),(44.1,48.2,3.45),(35.7,39.9,4.4),(24.8,31.9,4.4),(11.7,15.8,3.45),(68.2,69.8,2.3),(3.3,4.95,2.3)]
def nave(R):
    b=B('nave');WE=72.9
    G=sorted(set(span(8.0,64.9,64)))
    b.face([(-NX,0,Z4),(NX,0,Z4),(NX,8.0,Z4),(-NX,8.0,Z4)],FL4);b.face([(-NX,64.9,Z4),(NX,64.9,Z4),(NX,WE,Z4),(-NX,WE,Z4)],FL4)
    for w0,w1 in zip(G,G[1:]):
        for s in(1,-1):b.face([(s*co(w0),w0,Z4),(s*NX,w0,Z4),(s*NX,w1,Z4),(s*co(w1),w1,Z4)][::s],FL4)
    for s in(1,-1):
        with b.at(s*NX,0,Z4,-90 if s>0 else 90):
            f=(lambda a,e:(-e,-a)) if s>0 else (lambda a,e:(a,e));u0,u1=f(0,WE);H=5.18
            ops=[rect(*f(a,e),0.0001,h) for a,e,h in OPN]
            # wall in pieces between the openings, no T-junction trouble
            X=sorted([f(a,e)+(h,) for a,e,h in OPN]);p=u0
            for a,e,h in X:
                b.face([(p,0,0),(a,0,0),(a,0,H),(p,0,H)],'tl_white');b.face([(a,0,h),(e,0,h),(e,0,H),(a,0,H)],'tl_white');b.box(p,a,-.012,0,0,.10,'tl_grey','nb');p=e
                d=.55 if h>3 else .3
                for u in(a,e):b.face([(u,0,0),(u,d,0),(u,d,h),(u,0,h)],'tl_door' if h>3 else 'tl_white')
                b.face([(a,0,h),(e,0,h),(e,d,h),(a,d,h)],'tl_door' if h>3 else 'tl_white');b.face([(a,0,.0),(e,0,.0),(e,d,.0),(a,d,.0)],FL4)
                b.face([(a,d,0),(e,d,0),(e,d,h),(a,d,h)],'tl_door' if h>3 else 'tl_grey')
                if h>3:
                    n=round((e-a)/.45)
                    for i in range(1,n):u=a+(e-a)*i/n;b.box(u-.02,u+.02,d-.035,d,0,h,'tl_blk' if i%2 else 'tl_door','nbt')
                    if h>4:
                        for u in(a-.42,e):b.box(u,u+.42,-.10,0,0,h+.1,'tl_jamb','nb')
                        b.box(a-.42,e+.42,-.10,0,h,h+.1,'tl_jamb','new')
                    c=(a+e)/2;b.box(c-.10,c-.06,d-.07,d-.035,.95,1.45,'tl_steel');b.box(c+.06,c+.10,d-.07,d-.035,.95,1.45,'tl_steel')
                else:b.box((a+e)/2-.01,(a+e)/2+.01,d-.012,d,0,h-.05,'tl_blk','nb');b.box((a+e)/2+.06,(a+e)/2+.16,d-.05,d,1.0,1.03,'tl_steel')
            b.face([(p,0,0),(u1,0,0),(u1,0,H),(p,0,H)],'tl_white')
            for (a,e,h),n in zip(OPN[:5],('14','14',None,'13','13') if s>0 else ('7','8',None,'9','9')):
                if n:p,q=f(a,e);sign(b,'n'+n,(p+(q-p)*.25,.508,1.75),.42,.336,0)
            p=f(20.4,20.4)[0];sign(b,'wall',(p,-.006,1.80),2.1,1.18,0)      # wall lettering, gallery photo 01
            for a in(23.9,42.5,55.5):p=f(a,a)[0];b.box(p-.09,p+.09,-.03,0,1.2,1.38,'tl_paper');b.box(p+.25,p+.36,-.05,0,1.25,1.36,'tl_red')
    # ceiling: flat bands, 9 bays x 2 pyramids with louvred lanterns, hanging panels
    m='tl_coff'
    for k in range(9):
        y0,y1=8.1*k,8.1*(k+1);by=.42
        b.face([(-NX,y0,ZT),(-NX,y0+by,ZT),(NX,y0+by,ZT),(NX,y0,ZT)],m);b.face([(-NX,y1-by,ZT),(-NX,y1,ZT),(NX,y1,ZT),(NX,y1-by,ZT)],m);b.face([(-.42,y0+by,ZT),(-.42,y1-by,ZT),(.42,y1-by,ZT),(.42,y0+by,ZT)],m)
        for s in(1,-1):
            xa,xb=sorted((s*.42,s*NX));ya,yb=y0+by,y1-by;cx,cy=(xa+xb)/2,(ya+yb)/2;zt=ZT+1.05;r=1.5
            O=[(xa,ya,ZT),(xb,ya,ZT),(xb,yb,ZT),(xa,yb,ZT)];I=[(cx-r,cy-r,zt),(cx+r,cy-r,zt),(cx+r,cy+r,zt),(cx-r,cy+r,zt)]
            for i in range(4):j=(i+1)%4;b.face([O[j],O[i],I[i],I[j]],m)
            r2=1.12;h=.62;n=5
            for i in range(n):
                for t0,t1,mm in((i/n,(i+.38)/n,'in_sky'),((i+.38)/n,(i+1)/n,'tl_louv')):
                    ra,rb=r+(r2-r)*t0,r+(r2-r)*t1;za,zb=zt+h*t0,zt+h*t1;L=[[(cx-q,cy-q,zz),(cx+q,cy-q,zz),(cx+q,cy+q,zz),(cx-q,cy+q,zz)] for q,zz in((ra,za),(rb,zb))]
                    for a in range(4):c=(a+1)%4;b.face([L[0][c],L[0][a],L[1][a],L[1][c]],mm)
            for i in range(9):
                yy=cy-r2+2*r2*i/9;ym,ye=yy+.38*2*r2/9,yy+2*r2/9
                for q0,q1,mm in((yy,ym,'in_sky'),(ym,ye,'tl_louv')):b.face([(cx-r2,q0,zt+h),(cx-r2,q1,zt+h),(cx+r2,q1,zt+h),(cx+r2,q0,zt+h)],mm)
            R.window([(cx-1.2,cy-1.2,zt+.10),(cx-1.2,cy+1.2,zt+.10),(cx+1.2,cy+1.2,zt+.10),(cx+1.2,cy-1.2,zt+.10)][::-1],.42)
            zp=ZT-.12;b.box(cx-1.78,cx+1.78,cy-1.78,cy+1.78,zp,zp+.12,m)
            for g in(-1.3,1.3):b.box(cx-1.3,cx+1.3,cy+g-.012,cy+g+.012,zp-.004,zp-.002,'tl_blk','t');b.box(cx+g-.012,cx+g+.012,cy-1.3,cy+1.3,zp-.004,zp-.002,'tl_blk','t')
            b.cyl(.02,zp-.05,zp,'tl_steel',cx,cy,8)
            for dx,dy in((-s*2.6,-1.1),(-s*2.6,1.1)):       # air nozzles on the slopes
                x,y=cx+dx,cy+dy;z=ZT+1.05*(abs(x)-.42)/((abs(cx)-r)-.42);b.push(Matrix.Translation((x,y,z))@Matrix.Rotation(-s*math.atan2(1.05,abs(cx)-r-.42),4,'Y'));b.lathe([(.12,0),(.12,-.05),(.085,-.055),(.075,-.03)],'tl_white',14);b.lathe([(.075,-.03),(0,-.03)],'tl_blk',14);b.pop()
        for i in range(4):y=y0+1.0+2.03*i;b.lathe([(.11,ZT-.006),(.075,ZT-.012)],'tl_white',12,0,y);b.lathe([(.075,ZT-.014),(0,ZT-.014)],'tl_lamp',12,0,y)
        for x in(-7.1,-4.25,-1.42,1.42,4.25,7.1):b.lathe([(.11,ZT-.006),(.075,ZT-.012)],'tl_white',12,x,y0+.0 if k else .2);b.lathe([(.075,ZT-.014),(0,ZT-.014)],'tl_lamp',12,x,y0 if k else .2)
    # west window with balustrade
    y=WE
    for x0,x1 in((-NX,-4.75),(4.75,NX)):b.face([(x0,y,Z4),(x1,y,Z4),(x1,y,ZT),(x0,y,ZT)],'tl_white')
    b.face([(-4.75,y,Z4+4.4),(4.75,y,Z4+4.4),(4.75,y,ZT),(-4.75,y,ZT)],'tl_white')
    b.face([(-4.75,y+.05,Z4),(4.75,y+.05,Z4),(4.75,y+.05,Z4+4.4),(-4.75,y+.05,Z4+4.4)],'in_glass')
    yc=y+14.6;b.face([(-NX,yc,14.2),(NX,yc,14.2),(NX,yc,23.5),(-NX,yc,23.5)],BA);b.face([(-NX,y+.12,14.2),(NX,y+.12,14.2),(NX,yc,14.2),(-NX,yc,14.2)],'tl_pave');b.face([(-NX,y+.12,23.5),(-NX,yc+.5,23.5),(NX,yc+.5,23.5),(NX,y+.12,23.5)],'tl_court')
    for s in(1,-1):b.face([(s*NX,y+.12,14.2),(s*NX,yc,14.2),(s*NX,yc,23.5),(s*NX,y+.12,23.5)],BA)
    R.window([(-7,y+.6,23.2),(-7,yc-.4,23.2),(7,yc-.4,23.2),(7,y+.6,23.2)],.13);R.window([(4.7,y-.02,Z4+.1),(-4.7,y-.02,Z4+.1),(-4.7,y-.02,Z4+4.3),(4.7,y-.02,Z4+4.3)][::-1],.30)
    for i in range(9):x=-4.75+9.5*i/8;w=.05 if i%2 else .085;b.box(x-w/2,x+w/2,y-.05,y+.08,Z4,Z4+4.4,'tl_blk','nb')
    for z in(0,2.35,3.05,3.62,4.4):b.box(-4.75,4.75,y-.04,y+.08,Z4+z-.045,Z4+z+.045,'tl_blk','new')
    for i in range(9):x=-4.75+9.5*i/8;b.box(x-.02,x+.02,y-.42,y-.38,Z4,Z4+1.02,'tl_blk','b')
    b.tube((-4.9,y-.42,Z4+1.05),(4.9,y-.42,Z4+1.05),.022,'tl_steel',6);[b.tube((-4.75,y-.40,Z4+z),(4.75,y-.40,Z4+z),.004,'tl_steel',4) for z in(.18,.34,.50,.66,.82)]
    for s in(1,-1):
        b.box(s*6.3-.45,s*6.3+.45,y-.02,y,Z4,Z4+2.3,'tl_dark','nb');b.box(s*5.25-.3,s*5.25+.3,y-.32,y,Z4,Z4+.5,'tl_red','nb');b.box(s*7.3-.12,s*7.3+.12,y-.16,y,Z4+.5,Z4+1.25,'tl_white')
        for z in(0,):b.box(s*7.2-.3,s*7.2+.1,y-.4,y-.1,Z4,Z4+.72,'tl_dark','b')
    # east end: window over the entrance, walkways closed after 6 m (not photographed)
    b.box(-4.2,-3.4,-.3,0,Z4,ZT,'tl_white','sbt');b.box(3.4,4.2,-.3,0,Z4,ZT,'tl_white','sbt')
    b.face([(-3.4,-.15,Z4),(3.4,-.15,Z4),(3.4,-.15,Z4+4.95),(-3.4,-.15,Z4+4.95)],'in_glass');b.face([(-3.4,0,Z4+4.95),(3.4,0,Z4+4.95),(3.4,0,ZT),(-3.4,0,ZT)],'tl_coff');b.face([(-3.4,-.15,Z4+4.95),(3.4,-.15,Z4+4.95),(3.4,0,Z4+4.95),(-3.4,0,Z4+4.95)],'tl_blk')
    b.face([(-3.4,-.3,Z4),(3.4,-.3,Z4),(3.4,0,Z4),(-3.4,0,Z4)],FL4)
    for x in(-3.38,0,3.38):b.box(x-.04,x+.04,-.22,-.06,Z4,Z4+4.95,'tl_blk','bt')
    for x in(-1.7,1.7):b.box(x-.03,x+.03,-.21,-.08,Z4,Z4+2.35,'tl_blk','bt')
    for z in(.04,2.35,3.55,4.91):b.box(-3.4,3.4,-.21,-.07,Z4+z-.04,Z4+z+.04,'tl_blk','ew')
    for s in(1,-1):
        x0,x1=s*4.2,s*NX;b.face([(x0,-6,Z4),(x1,-6,Z4),(x1,0,Z4),(x0,0,Z4)][::s],FL4);b.face([(x0,-6,Z4+4.3),(x1,-6,Z4+4.3),(x1,0,Z4+4.3),(x0,0,Z4+4.3)][::-s],m);b.face([(x0,0,Z4+4.3),(x1,0,Z4+4.3),(x1,0,ZT),(x0,0,ZT)],m)
        b.face([(x0,-6,Z4),(x0,-.3,Z4),(x0,-.3,Z4+4.3),(x0,-6,Z4+4.3)],'tl_white');b.face([(x1,-6,Z4),(x1,0,Z4),(x1,0,Z4+4.3),(x1,-6,Z4+4.3)],'tl_white');b.box(x0,x1,-6.02,-6,Z4,Z4+4.3,'tl_door','sbt')
        for i in range(1,8):x=x0+(x1-x0)*i/8;b.box(x-.02,x+.02,-6,-5.97,Z4,Z4+4.3,'tl_blk','sbt')
    R.add(b)
# ------------------------------------------------------------------ what stands outside the glass
def outside(R):
    b=B('outside');YE,XE=-31.,28.;ZS=ZC+.15
    for s in(1,-1):
        X0,X1=s*(HX+.15),s*XE;b.face([(X0,0,ZS),(X0,27.8,ZS),(X1,27.8,ZS),(X1,0,ZS)][::s],'tl_soff')
        b.face([(s*3.4,YE,ZS),(s*3.4,-.3,ZS),(s*XE,-.3,ZS),(s*XE,YE,ZS)][::s],'tl_soff');b.face([(s*XE,-.3,ZS),(s*XE,0,ZS),(X0,0,ZS),(X0,-.3,ZS)],'tl_soff')
        b.face([(s*3.4,YE,ZS),(s*3.4,-.3,ZS),(s*3.4,-.3,24.5),(s*3.4,YE,24.5)][::s],BA)
        # outer face of the corner boxes: striped stone; facade of the shops beyond the side glass
        b.face([(s*7.9,-.12,0),(s*HX,-.12,0),(s*HX,-.12,ZS),(s*7.9,-.12,ZS)],BA) if 0 else None
        b.face([(X0,24.6,0),(X1,24.6,0),(X1,24.6,ZS),(X0,24.6,ZS)][::s],'glass')
        for x in span(abs(X0),XE,6):b.box(s*x-.04,s*x+.04,24.5,24.6,0,ZS,'tl_blk','nbt')
        for z in(.05,3.3,5.4,8.7,10.8):b.box(X0,X1,24.52,24.6,z-.04,z+.04,'tl_blk','new')
        for x,y in((24.5,16.2),(24.5,8.1),(24.5,0),(24.5,-8.1),(24.5,-16.2),(8.1,-8.0),(8.1,-16.1)):
            b.lathe([(.9,0),(.9,12.2)],BA,28,s*x,y);b.lathe([(.9,12.2),(0,12.2)],'tl_pave',28,s*x,y);b.lathe([(.46,12.2),(.46,ZS)],'tl_neck',20,s*x,y)
        x0,x1=sorted((s*8.0,s*16.6));b.box(x0,x1,-30.9,-23.8,0,ZS,BA,'sbt')
        # sky and trees
        for k in range(4):R.put('sky',s*XE,YE+7.35+14.7*k,0,-90*s)
        for k in range(3):R.put('trees',s*(XE-.4),-22+17.5*k,0,-90*s)
        R.window([(s*(XE-.5),-6 if s>0 else 24.4,.3),(s*(XE-.5),24.4 if s>0 else -6,.3),(s*(XE-.5),24.4 if s>0 else -6,13.8),(s*(XE-.5),-6 if s>0 else 24.4,13.8)][::-1],1.5)
    # sky, trees and paving are furniture: that keeps them out of the light map
    for k in range(4):R.put('sky',-22.05+14.7*k,YE,0,180)
    R.put('sky',0,YE,14.2,180)
    for x in(-13.2,13.2):R.put('trees',x,YE+.4,0,180,1.45)
    R.put('tower',0,YE+.2,3.0,180)
    for i in range(4):
        for j in range(4):
            if not(j==3 and i in(1,2)):R.put('pave',-22.05+14.7*i,YE+7.35+14.7*j,-.03)
    b.face([(-3.4,YE,24.5),(3.4,YE,24.5),(3.4,-.3,24.5),(-3.4,-.3,24.5)],'in_sky')
    # second glass front in the slot
    b.box(-3.4,3.4,-24.0,-23.6,ZS-.3,ZS+.1,'tl_blk','ew');b.box(-3.4,3.4,-24.0,-23.6,18.9,19.1,'tl_blk','ew')
    for x,z,X,Z in((-3.4,ZS,-1.7,19),(-1.7,19,0,ZS),(0,ZS,1.7,19),(1.7,19,3.4,ZS)):b.tube((x,-23.7,z),(X,-23.7,Z),.07,'tl_white',6)
    R.window([(-7.5,-22,.3),(7.5,-22,.3),(7.5,-22,13.8),(-7.5,-22,13.8)][::-1] if 0 else [(7.6,-6.6,4.6),(-7.6,-6.6,4.6),(-7.6,-6.6,13.6),(7.6,-6.6,13.6)][::-1],4.2)
    R.window([(3.2,-2.5,Z4+.3),(-3.2,-2.5,Z4+.3),(-3.2,-2.5,Z4+5),(3.2,-2.5,Z4+5)][::-1],2.0)
    for s in(1,-1):b.face([(s*4.2,-6,15.4),(s*NX,-6,15.4),(s*NX,-.02,15.4),(s*4.2,-.02,15.4)],'tl_blk')     # inside the slab, never seen: keeps the walking map from counting the void as a floor
    # vestibule: low black glazed box with round holes in its top
    V0,V1=-6.4,-.12;X=7.85;b.face([(-X,V0,0),(X,V0,0),(X,V1,0),(-X,V1,0)],ST);b.face([(-X,V0,3.42),(-X,V1,3.42),(X,V1,3.42),(X,V0,3.42)],'tl_vest');b.face([(-X,V0,4.45),(X,V0,4.45),(X,V1-.6,4.45),(-X,V1-.6,4.45)],'tl_grey')
    b.face([(-X,V1-.6,3.44),(X,V1-.6,3.44),(X,V1-.6,4.45),(-X,V1-.6,4.45)],'tl_gloss');b.box(-X,X,V0,V0+.2,4.45,4.62,'tl_blk','b')
    for i in range(8):b.lathe([(.62,4.45),(.62,4.56),(.52,4.56),(.50,4.46),(0,4.456)],'tl_blk',20,-X+1.0+i*1.96,-3.0)
    for s in(1,-1):b.face([(s*X,V0,0),(s*X,V1,0),(s*X,V1,3.42),(s*X,V0,3.42)],'tl_vest')
    for i in range(9):x=-X+2*X*i/8;b.box(x-.05,x+.05,V0,V0+.1,0,3.42,'tl_blk','sbt')
    for z in(.06,1.08,2.2,3.36):b.box(-X,X,V0,V0+.09,z-.05,z+.05,'tl_blk','sew')
    for s in(1,-1):b.face([(s*2.95,V0+.05,0),(s*X,V0+.05,0),(s*X,V0+.05,2.2),(s*2.95,V0+.05,2.2)],'glass')
    for x in(-2.94,-.98,.98,2.94):b.box(x-.17,x+.17,V0+.12,V0+.15,2.3,2.42,'tl_exit')
    for x in(-6.2,6.2):b.box(x-.7,x+.7,-4.4,-3.2,0,1.0,'tl_grey','b');b.box(x-.25,x+.25,-3.6,-3.55,1.0,1.36,'tl_gloss')
    for x in(-3.6,3.6):b.box(x-.45,x-.38,-3.4,-2.9,0,2.1,'tl_grey');b.box(x+.38,x+.45,-3.4,-2.9,0,2.1,'tl_grey');b.box(x-.45,x+.45,-3.4,-2.9,2.1,2.25,'tl_grey')
    for i in range(6):b.box(-6.3+i*2.5-.4,-5.9+i*2.5+.4,-2.0,-1.9,3.405,3.415,'tl_lamp','t')
    R.lamp((0,-3,3.3),30,(12,2),4000,'area');R.add(b)
# ------------------------------------------------------------------ furniture
def desks(R):
    b=B('desk')
    for s in(1,-1):
        with b.at(s*7.85,16.1,0,0):
            A,E_=1.72,2.5;P=lambda t,o=0:((A+o)*math.sin(t),-(E_+o)*math.cos(t));n=150;t0=math.radians(152);T=[-t0+2*t0*i/n for i in range(n+1)]
            for a,c in zip(T,T[1:]):
                p,q=P(a),P(c)
                for z0,z1 in((.06,.64),(.74,1.06)):
                    # one slat per step, black in the gap
                    m=(a+c)/2;h=(c-a)*.29;p1,q1=P(m-h),P(m+h);p2,q2=P(m-h,-.03),P(m+h,-.03);wood(b,[(*p1,z0),(*q1,z0),(*q1,z1),(*p1,z1)]);b.face([(*p2,z0),(*p1,z0),(*p1,z1),(*p2,z1)],OAK);b.face([(*q1,z0),(*q2,z0),(*q2,z1),(*q1,z1)],OAK)
            m=60;TT=[-t0+2*t0*i/m for i in range(m+1)]
            for a,c in zip(TT,TT[1:]):
                g=lambda o,z:[(*P(a,o),z),(*P(c,o),z)]
                x,y=g(-.03,0);X,Y=g(-.03,1.06);b.face([x,y,Y,X],'tl_blk')
                x,y=g(.015,1.06);X,Y=g(.015,1.10);b.face([x,y,Y,X],OAK);x,y=g(.015,1.10);X,Y=g(-.34,1.10);wood(b,[x,y,Y,X],OAK,0);x,y=g(-.34,.74);X,Y=g(-.34,1.10);b.face([x,y,Y,X],OAK);x,y=g(-.34,.74);X,Y=g(-.95,.74);wood(b,[x,y,Y,X],OAK,0);x,y=g(-.95,.70);X,Y=g(-.95,.74);b.face([x,y,Y,X],OAK);x,y=g(-.40,0);X,Y=g(-.40,.74);b.face([x,y,Y,X],'tl_cream')
            for t in(-t0,t0):
                q=[P(t,o) for o in(.015,-.34,-.95)];b.face([(*q[0],0),(*q[1],0),(*q[1],1.10),(*q[0],1.10)],OAK);b.face([(*q[1],.70),(*q[2],.70),(*q[2],.74),(*q[1],.74)],OAK)
            for d in(-100,-40,38,96):       # monitors
                t=math.radians(d);x,y=P(t,-.62)
                with b.at(x,y,.74,math.degrees(math.atan2(-y/E_/E_,-x/A/A))-90 if 0 else -d+0):b.box(-.26,.26,-.015,.02,.12,.45,'tl_blk');b.box(-.24,.24,.021,.024,.14,.43,'tl_scr','swebt');b.box(-.02,.02,-.01,.02,0,.12,'tl_blk');b.box(-.1,.1,-.07,.09,0,.012,'tl_blk');b.box(-.2,.2,.16,.30,0,.02,'tl_blk','b')
            for d in(-24,-8,12,30):         # leaflets and a clear rack
                t=math.radians(d);x,y=P(t,-.17)
                with b.at(x,y,1.10,-d):b.face([(-.12,-.06,.0),(.10,-.06,.0),(.10,.04,.24),(-.12,.04,.24)],'tl_red' if d==12 else 'tl_paper');b.box(-.14,.12,-.07,.09,0,.015,'tl_steel','b')
            t=math.radians(-3 if s<0 else 3);x,y=P(t,-.12);b.box(x-.17,x+.17,y,y+.01,1.10,1.225,'tl_blk','b');sign(b,'info',(x,y-.004,1.163),.33,.122,0)
    R.add(b)
def odds(R):
    b=B('odds')
    for s in(1,-1):
        x=s*10.5;b.box(x-.32,x+.32,9.0,9.10,0,1.95,'tl_blk','b');b.box(x-.40,x+.40,8.9,9.2,0,.04,'tl_blk','b');sign(b,'totem',(x,9.106,1.32),.50,1.12,180)
        x=s*8.35;b.box(x-.21,x+.21,8.75,9.17,0,1.05,'tl_white','b')
        if s>0:                   # openwork bronze bowl
            for j in range(16):
                a=2*math.pi*j/16;c=2*math.pi*(j+2)/16
                P=[(x+r*math.cos(a+(c-a)*k/4),8.96+r*math.sin(a+(c-a)*k/4)*.7,z) for k,(r,z) in enumerate(((.06,1.17),(.24,1.22),(.38,1.32),(.45,1.42),(.47,1.50)))]
                for p,q in zip(P,P[1:]):b.tube(p,q,.017,'tl_bronze',5)
                p=[(x+.47*math.cos(t),8.96+.33*math.sin(t),1.50) for t in(a,2*math.pi*(j+1)/16)];b.tube(*p,.02,'tl_bronze',5)
            b.cyl(.06,1.05,1.18,'tl_bronze',x,8.96,10)
        else:                     # small tower
            b.lathe([(.13,1.05),(.12,1.10),(.07,1.16),(.05,1.32),(.075,1.36),(.03,1.45),(.012,1.62),(0,1.66)],'tl_bronze',10,x,8.96)
            for a in range(4):b.tube((x+.12*math.cos(a*1.57),8.96+.12*math.sin(a*1.57),1.08),(x,8.96,1.40),.014,'tl_bronze',5)
        # torso on a plinth before the column at the passage
        x=s*7.55;y=22.75;b.box(x-.24,x+.24,y-.24,y+.24,0,.98,'tl_white','b')
        prof=[(.11,.98),(.115,1.05),(.095,1.16),(.12,1.25),(.165,1.34),(.17,1.40),(.125,1.52),(.12,1.58),(.165,1.72),(.18,1.80),(.12,1.87),(.055,1.90),(.05,1.95),(0,1.96)]
        i0=len(b.v);b.lathe(prof,'tl_bronze',18,0,0)
        for i in range(i0,len(b.v)):p=b.v[i];b.v[i]=(x+p[0]*1.12+.05*math.sin((p[2]-.98)*6),y+p[1]*.72+.03*math.sin((p[2]-.98)*4),p[2])
        b.ball(.10,x-.05,y-.02,1.16,'tl_bronze',10);b.ball(.09,x+.09,y-.03,1.20,'tl_bronze',10);b.tube((x-.19,y,1.80),(x-.26,y+.02,1.60),.05,'tl_bronze',8);b.tube((x+.17,y,1.82),(x+.23,y-.03,1.68),.05,'tl_bronze',8)
        if s>0:b.cyl(.10,0,.95,'tl_steel',13.7,20.4,14)        # steel post beside the north desk (photo 01)
    # 4F: benches at the west window, low benches along the walls, two small bronzes
    for x in(-3.75,-1.25,1.25,3.75):
        for i in range(4):b.box(x-1.05,x+1.05,71.05+.135*i,71.05+.135*i+.125,Z4+.38,Z4+.45,'tl_bench')
        for e in(-.85,.85):b.box(x+e-.06,x+e+.06,71.08,71.56,Z4,Z4+.38,'tl_bench','b')
    for s in(1,-1):
        for y in(53.0,):b.box(s*7.45,s*6.95,y-1,y+1,Z4+.34,Z4+.42,'tl_bench');[b.box(s*7.4,s*7.0,y+e-.05,y+e+.05,Z4,Z4+.34,'tl_bench','b') for e in(-.85,.85)]
        x=s*7.2
        for y in(22.9,42.4):b.box(x-.2,x+.2,y-.2,y+.2,Z4,Z4+1.05,'tl_white','b');b.ball(.13,x,y,Z4+1.2,'tl_bronze',10);b.lathe([(.08,Z4+1.05),(.05,Z4+1.1)],'tl_bronze',10,x,y)
        b.box(s*7.7-.1,s*7.7+.1,65.4,65.9,Z4+.0,Z4+1.3,'tl_white','b')
    R.add(b)
def palm():
    """areca palm in a clay pot, about 3.6 m: 44 arching fronds with fine hanging leaflets"""
    b=B('palm');r=random.Random(8);b.lathe([(.20,0),(.28,.42),(.31,.44),(.31,.50),(.26,.50),(.25,.44),(0,.44)],'tl_pot',14);up=V((0,0,1))
    for i in range(44):
        a=i*2.39996+r.uniform(-.3,.3);d=r.uniform(.02,.17);o=(i+.5)/44;c,s_=math.cos(a),math.sin(a);h=.35+1.85*(1-o)**.8+r.uniform(-.1,.15);L=r.uniform(1.25,1.75);out=V((c,s_,0));p=V((d*c,d*s_,.44));q=p+out*(.10+.12*h)+up*h
        for u in(V((.012,0,0)),V((0,.012,0))):b.face([p-u,p+u,q+u*.8,q-u*.8],'tl_trunk')
        ln=.22+.75*o+r.uniform(-.08,.08);P=[]
        for k in range(7):t=k/6;P.append(q+out*(L*t*(.24+ln*.58))+up*(L*(1.05-.35*o)*t-L*(.42+.50*o)*t*t))
        n=V((-s_,c,0))
        for k in range(6):b.face([P[k]-n*.007,P[k]+n*.007,P[k+1]+n*.005,P[k+1]-n*.005],'tl_leaf2')
        for k in range(1,23):
            t=k/22.5*6;j=min(5,int(t));m=P[j].lerp(P[j+1],t-j);f=(P[j+1]-P[j]).normalized();l=.50*math.sin(math.pi*min(1,.20+k/27))+.05
            for sg in(1,-1):
                g=(n*sg*.80+f*.55+up*-.12).normalized();e=m+g*l*.55;e2=e+(g+up*-.55).normalized()*l*.5;w=f*.015;b.face([m-w*.5,m+w*.5,e+w,e-w],'tl_leaf' if (k+i)%3 else 'tl_leaf2') if 0 else b.face([m-w,m+w,e+w,e2,e-w],'tl_leaf' if (k*7+i)%3 else 'tl_leaf2')
    return b.build()
def sky():b=B('sky');b.face([(-7.36,0,0),(7.36,0,0),(7.36,0,14.26),(-7.36,0,14.26)],'in_sky');return b.build()
def trees():b=B('trees');b.face([(-9.2,0,0),(9.2,0,0),(9.2,0,6.9),(-9.2,0,6.9)],'ins_tam_lobby_trees',[(0,0),(1,0),(1,1),(0,1)]);return b.build()
def tower():b=B('tower');b.face([(-8,0,0),(8,0,0),(8,0,10),(-8,0,10)],'ins_tam_lobby_tower',[(0,0),(1,0),(1,1),(0,1)]);return b.build()
def pave():b=B('pave');b.face([(-7.35,-7.35,0),(7.35,-7.35,0),(7.35,7.35,0),(-7.35,7.35,0)],'tl_pave');return b.build()
ITEMS={'palm':palm,'sky':sky,'trees':trees,'tower':tower,'pave':pave}
def build():
    R=Room('tam_lobby','艺术博物馆',spawn=(0,2.6,0,0))
    shell_hall(R);shops(R);lens(R);stair(R);passages(R);nave(R);outside(R);desks(R);odds(R)
    for s in(1,-1):R.put('palm',s*14.35,21.7,0,40+s*50,1.15);R.put('palm',s*7.0,70.4,Z4,20+s*70,.72)
    # lamps: grouped downlights
    for s in(1,-1):
        for w in(12.0,17.4,21.8):R.lamp((s*9.8,w,ZC-.15),300,(9,1.2),5500,'area')
        R.lamp((s*4.6,4.0,ZC-.15),150,(3,5),5500,'area')
        for f,L in((0,(27.5,31.5,36.8)),(Z2,(27.5,33.5)),(Z3,(27.5,35,42.5,50.4))):
            for w in L:R.lamp((s*6.5,w,f+3.12),26 if w<28 else 62 if f else 34,(.8,2.2),5600,'area')
    for k in range(9):R.lamp((0,8.1*k+4.05,ZT-.12),95,(1.0,6.5),5600,'area')
    for s in(1,-1):          # wall washers: the walls of the 4F are bright, the stair void stays darker
        for w in(7,22,37,52,66):R.lamp((s*6.6,w,ZT-.12),170,(.5,10),5200,'area',dir=(s*.35,0,-1))
    for k in(1,3,5,7):R.lamp((0,8.1*k,ZT-.12),45,(13,.4),5500,'area')
    R.exit(-7.6,7.6,0,1.0,0)
    R.view('大厅',(0,1.75,1.40),(0,24.2,4.95),62)
    R.view('回望正门',(0,32.4,Z2+1.6),(0,0,7.0),62)
    R.view('梯下',(0,13.2,1.6),(0,30,6.9),70)
    R.view('服务台',(3.6,9.6,1.6),(-9.5,19.5,2.2),58)
    R.view('四层俯瞰',(0,7.55,Z4+1.7),(0,40,Z4+.6),52)
    R.view('梯顶东望',(0,66.4,Z4+1.6),(0,40,Z4-.9),62)
    R.view('三层回廊',(6.3,24.78,Z3+1.65),(-5,6,6.8),62)
    return R
