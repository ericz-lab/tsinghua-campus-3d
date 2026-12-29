"""Zone fit: FIT, Lee Shau Kee building, Building 9003, Mingli building (law), Energy science A-D, two sheds, plus the LCD building and
the triangular tower north-east of the main gate (missing in OSM, outlines read off the satellite picture).
Facades are explicit: fac() lays rows of openings in a wall, blk() is an extruded block with one row set per side."""
from zkit import *
from zkit import _ins
def hx(h,k=.86):
    r=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(k*(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in r)
PLAIN['zfit_lskstone']=(hx('#E6DFD3'),.62,0);PLAIN['zfit_lskjoint']=(hx('#A79F92'),.8,0);PLAIN['zfit_fitstone']=(hx('#B5B3AF',.74),.5,0);PLAIN['zfit_fitjoint']=(hx('#7E7A74'),.8,0)
PLAIN['zfit_blade']=(hx('#8E9498'),.35,.5);PLAIN['zfit_steel']=(hx('#6F7577'),.42,.45);PLAIN['zfit_steeldk']=(hx('#4A5054'),.42,.4);PLAIN['zfit_tile']=(hx('#D0D1CD',.76),.4,0);PLAIN['zfit_tilejoint']=(hx('#B3B5B3',.76),.6,0)
PLAIN['zfit_col']=(hx('#A0A3A4',.72),.42,0);PLAIN['zfit_ped']=(hx('#5E6163'),.7,0);PLAIN['zfit_beige']=(hx('#BBB4A6',.75),.7,0);PLAIN['zfit_wash']=(hx('#B5B1A8',.82),.9,0);PLAIN['zfit_ochre']=(hx('#BC9A66',.8),.85,0)
PLAIN['zfit_brown']=((.045,.026,.018),.45,0);PLAIN['zfit_9003']=(hx('#C6BFB2'),.85,0);PLAIN['zfit_lcd']=(hx('#E2E1DC'),.35,0);PLAIN['zfit_lcdjoint']=(hx('#B4B3AE'),.7,0);PLAIN['zfit_stripe']=(hx('#C9A08C'),.5,0)
PLAIN['zfit_blueroof']=((.03,.15,.42),.4,0);PLAIN['zfit_roofbeige']=(hx('#B9AF9E'),.9,0);PLAIN['zfit_letter']=((.05,.045,.04),.4,.5);PLAIN['zfit_brass']=((.27,.20,.10),.42,.6);PLAIN['zfit_canglass']=((.13,.20,.20),.12,0);PLAIN['zfit_canunder']=((.42,.60,.58),.5,0);PLAIN['zfit_sky']=((.075,.13,.19),.05,0)
PLAIN['zfit_bronze']=((.075,.055,.035),.45,.4);PLAIN['zfit_conc']=(hx('#B9B4AA'),.85,0);PLAIN['zfit_whitemetal']=(hx('#E4E5E3'),.45,.1);PLAIN['zfit_greyband']=(hx('#A3A3A0'),.6,0);PLAIN['zfit_panel']=(hx('#8F8C84'),.6,0)
HEI='/System/Library/Fonts/STHeiti Medium.ttc';SONG='/System/Library/Fonts/Supplemental/Songti.ttc';LAT='/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
rnd=random.Random(5)
def st(**k):
    d=dict(rev=.35,fr='frame_dark',nx=2,tz=(),g=('zfit_sky','glass_b','glass_b','glass','zfit_sky','glass_b','glass_b','glass_c'),lou=0,fw=.06,ld=.10,sill=None,bar=.045,rm=None);d.update(k);return d
def glaze(b,x0,x1,z0,z1,y,S,g=None):
    g=g or rnd.choice(S['g']);b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],g)
    if LV<0:return
    f=S['fw'];fr=S['fr'];t=S['bar']/2;d=.07
    V_=[(x0,x0+f),(x1-f,x1)]+[(x0+(x1-x0)*i/S['nx']-t,x0+(x1-x0)*i/S['nx']+t) for i in range(1,S['nx'])];H_=[(z0,z0+f),(z1-f,z1)]+[(z0+(z1-z0)*k-t,z0+(z1-z0)*k+t) for k in S['tz']]
    if LV<1:
        if x1-x0>1:
            for a,c in V_[2:]:b.face([(a,y-.03,z0),(c,y-.03,z0),(c,y-.03,z1),(a,y-.03,z1)],fr)
        return
    for a,c in V_:
        if LV>1:b.box(a,c,y-d,y,z0,z1,fr,'nbt')
        else:b.face([(a,y-.03,z0),(c,y-.03,z0),(c,y-.03,z1),(a,y-.03,z1)],fr)
    for a,c in H_:
        if LV>1:b.box(x0,x1,y-d*.8,y,a,c,fr,'nwe')
        else:b.face([(x0,y-.029,a),(x1,y-.029,a),(x1,y-.029,c),(x0,y-.029,c)],fr)
    n=S['lou']
    for i in range(n):z=z0+(z1-z0)*(i+.5)/n;b.box(x0,x1,.04,.04+S['ld'],z-.035,z+.035,'zfit_blade' if S['fr']!='frame_dark' else 'zfit_steeldk','n' if LV>1 else 'nwe')
def opening(b,xa,xb,za,zb,S,m):
    """reveal and glazing (or S['fn'] draws it)"""
    r=S['rev'];rm=S['rm'] or m
    if LV<0 and 'fn' not in S and r<1:b.face([(xa,0,za),(xb,0,za),(xb,0,zb),(xa,0,zb)],rnd.choice(S['g']));return
    b.face([(xa,0,za),(xa,r,za),(xa,r,zb),(xa,0,zb)],rm);b.face([(xb,0,zb),(xb,r,zb),(xb,r,za),(xb,0,za)],rm);b.face([(xa,0,zb),(xa,r,zb),(xb,r,zb),(xb,0,zb)],rm);b.face([(xa,0,za),(xb,0,za),(xb,r,za),(xa,r,za)],S['sill'] or rm)
    if S['sill'] and LV>0:b.box(xa-.06,xb+.06,-.06,0,za-.1,za,S['sill'],'n')
    if 'fn' in S:S['fn'](b,xa,xb,za,zb,r)
    else:glaze(b,xa,xb,za,zb,r,S)
def fac(b,L,z0,z1,rows,m,joint=None,x0=0,bands=()):
    """wall x0..L, z0..z1 facing -y. rows=[(za,zb,[(xa,xb,style)])]; joint=(row height, slab width, material)"""
    sol=[];z=z0
    for za,zb,ops in sorted(rows,key=lambda r:r[0]):
        if za<z-1e-6 or zb>z1+1e-6 or not ops:continue
        if za>z+1e-6:sol.append((x0,L,z,za))
        x=x0
        for xa,xb,S in sorted(ops,key=lambda o:o[0]):
            if xa>x+1e-6:sol.append((x,xa,za,zb))
            opening(b,xa,xb,za,zb,S,m);x=xb
        if x<L-1e-6:sol.append((x,L,za,zb))
        z=zb
    if z<z1-1e-6:sol.append((x0,L,z,z1))
    for a,c,e,g in sol:b.face([(a,0,e),(c,0,e),(c,0,g),(a,0,g)],m)
    if LV>=0:
        for za,zb,bm in bands:
            for a,c,e,g in sol:
                u,v=max(e,za),min(g,zb)
                if v>u+.01:b.face([(a,-.012,u),(c,-.012,u),(c,-.012,v),(a,-.012,v)],bm)
    if joint and LV>0:
        jh,jw,jm=joint;t=.012 if LV>1 else .016;y=-.008
        for a,c,e,g in sol:
            k=math.floor(e/jh)+1
            while k*jh<g-.02:
                q=k*jh
                if q>e+.02:b.face([(a,y,q-t),(c,y,q-t),(c,y,q+t),(a,y,q+t)],jm)
                k+=1
            if LV>1 and jw:
                k=math.floor(a/jw)+1
                while k*jw<c-.05:
                    q=k*jw
                    if q>a+.05:b.face([(q-t*.8,y-.001,e),(q+t*.8,y-.001,e),(q+t*.8,y-.001,g),(q-t*.8,y-.001,g)],jm)
                    k+=1
def reg(L,za,h,w,pitch,S,mg=1.0,n=None):
    n=n or max(1,int((L-2*mg)/pitch+.5));p=(L-2*mg)/n;return (za,za+h,[(mg+p*(j+.5)-w/2,mg+p*(j+.5)+w/2,S) for j in range(n)])
def sd(p,q):
    dx,dy=q[0]-p[0],q[1]-p[1];return ('e' if dy>0 else 'w') if abs(dy)>abs(dx) else ('s' if dx>0 else 'n')
def coping(b,q,zt,zr,m,over=.05,t=.35):b.sweep(q,[(0,zt-.16),(over,zt-.16),(over,zt),(-t,zt),(-t,zr)] if LV>0 else [(0,zt),(-t,zt),(-t,zr)],m,True)
def blk(b,q,z0,zt,m,face=None,rz=None,rm='roof_mid',joint=None,low={},skip=(),cap=None,roofon=True,bands=()):
    """face(side,L,i)->rows; low={edge index: z where the wall starts (neighbour roof below)}; skip=edges not drawn"""
    q=R(*q) if not isinstance(q[0],(tuple,list)) else q;rz=zt-1.1 if rz is None else rz
    for i,(p,r,L) in enumerate(edges(q)):
        if i in skip or L<.02:continue
        with edge(b,p,r):fac(b,L,low.get(i,z0),zt-(.16 if LV>0 else 0),(face(sd(p,r),L,i) or []) if face else [],m,joint if L>1 else None,0,bands)
    if roofon:b.fill([(x,y,rz) for x,y in q],rm);coping(b,q,zt,rz,cap or m)
def units(b,x0,x1,y0,y1,z,nx,ny,m='acbox',h=1.7):
    if LV<0:return
    w,d=(x1-x0)/nx,(y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            x,y=x0+w*(i+.5),y0+d*(j+.5);b.box(x-w*.36,x+w*.36,y-d*.36,y+d*.36,z,z+h,m,'b')
            if LV>0:b.lathe([(min(w,d)*.28,z+h+.02),(0,z+h+.02)],'grille',8,x,y)
def pent(b,x0,x1,y0,y1,z,h,m,rm='roof_mid'):b.box(x0,x1,y0,y1,z,z+h,m,'bt');b.face([(x0,y0,z+h),(x1,y0,z+h),(x1,y1,z+h),(x0,y1,z+h)],rm)
def steps(b,x0,x1,z,n,m='granite',tread=.32,y=0,side=True):
    """flight down towards -y; top riser at y"""
    r=z/n
    for i in range(n):b.box(x0,x1,y-(n-1-i)*tread-(0 if i<n-1 else 0),y+.001 if i==n-1 else y-(n-2-i)*tread,0,r*(i+1),m,'nb' if i<n-1 else 'b')
_text=text
def text(b,s_,xc,y,z,h,m='gold',font=SONG,dep=.06,sp=1.08):
    """lettering; from the middle distance on only signs at least 0.8 m high; below level 2 only the front faces"""
    if LV<0 or LV==0 and h<.8:return
    t=B('t');_text(t,s_,0,0,0,h,m,font,dep,sp)
    for f in t.f:
        q=[t.v[i] for i in f];front=all(p[1]<-dep*.9 for p in q)
        if front:   # overlapping strokes give a few flipped caps
            if sum(q[i-1][0]*q[i][2]-q[i][0]*q[i-1][2] for i in range(len(q)))<0:q=q[::-1]
        elif LV<2 or all(p[1]>-dep*.1 for p in q):continue
        b.face([(xc+p[0],y+p[1],z+p[2]) for p in q],m)
def vtext(b,t,x,y,ztop,h,pitch,m,font=SONG,dep=.08):
    for i,c in enumerate(t):text(b,c,x,y,ztop-h-i*pitch,h,m,font,dep)
def doors(b,x0,x1,z0,z1,y,n,fr='bronze',g='glass',fan=.75):
    b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],g)
    if LV<1:return
    for i in range(n+1):x=x0+(x1-x0)*i/n;b.box(max(x0,x-.05),min(x1,x+.05),y-.09,y,z0,z1,fr,'nb')
    b.box(x0,x1,y-.08,y,z1-fan-.04,z1-fan+.04,fr,'nwe');b.box(x0,x1,y-.08,y,z1-.08,z1,fr,'nwe');b.box(x0,x1,y-.07,y,z0,z0+.14,fr,'nwe')
    for i in range(1,n,2):
        x=x0+(x1-x0)*i/n
        for e in(-.14,.14):b.box(x+e-.018,x+e+.018,y-.15,y-.11,z0+.75,z0+1.75,'steel','')
# ------------------------------------------------------------------ Lee Shau Kee building
import patch_lsk as LK
from a_groundtex import G_SIZE as _gs
import kit as _kit
_kit.SIZE.update(_gs)
PLAIN['zfit_rib']=(hx('#CFC7B9'),.75,0);PLAIN['zfit_tim']=((.078,.038,.024),.6,0);PLAIN['zfit_timtop']=((.115,.082,.062),.7,0);PLAIN['zfit_col4']=((.020,.022,.024),.45,.3);PLAIN['zfit_ggrey']=(hx('#C9C7C1'),.7,0);PLAIN['zfit_soffit']=((.045,.045,.047),.6,0)
PLAIN['zfit_k1']=((.20,.36,.32),.25,0);PLAIN['zfit_k2']=((.12,.27,.25),.25,0);PLAIN['zfit_k3']=((.27,.42,.35),.25,0);PLAIN['zfit_k4']=((.19,.17,.10),.3,0);PLAIN['zfit_chill']=(hx('#A9AAA8'),.5,.1);PLAIN['zfit_louw']=(hx('#D6D7D5'),.5,0);PLAIN['zfit_purple']=((.23,.06,.42),.5,0)
PLAIN['zfit_pl1']=((.022,.008,.009),.95,0);PLAIN['zfit_pl2']=((.040,.013,.013),.95,0);PLAIN['zfit_pl3']=((.026,.022,.011),.95,0);PLAIN['zfit_gr1']=((.085,.190,.030),.6,0);PLAIN['zfit_gr2']=((.135,.240,.050),.6,0);PLAIN['zfit_gold']=((.60,.37,.12),.35,.2);PLAIN['zfit_lg1']=((.026,.052,.068),.06,0);PLAIN['zfit_lg2']=((.042,.082,.106),.06,0);PLAIN['zfit_lg3']=((.074,.132,.172),.06,0);PLAIN['zfit_riser']=(hx('#9C9A94'),.8,0);PLAIN['zfit_hallgl']=((.105,.175,.172),.07,0);PLAIN['zfit_canlit']=((.40,.46,.43),.4,0);PLAIN['zfit_bark']=((.10,.075,.06),.9,0);PLAIN['zfit_rock']=((.034,.037,.037),.75,0);PLAIN['zfit_rock2']=((.150,.155,.150),.7,0);PLAIN['zfit_redtx']=((.17,.010,.012),.6,0);PLAIN['zfit_roseg']=((.045,.075,.022),.8,0)
def flat(b,q,z,m,holes=()):
    """level (z a number) or sloping (z a function of x,y) floor; faces up whichever way its outline runs"""
    if sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))<0:q=q[::-1]
    f=z if callable(z) else lambda x,y:z
    b.fill([(x,y,f(x,y)) for x,y in q],m,[[(x,y,f(x,y)) for x,y in h] for h in holes])
def rbx(b,x0,x1,y0,y1,z0,z1,m,skip='b'):b.box(x0,x1,y0,y1,z0,z1,m,skip)
def chain(b,pts,z,zr,m,closed=False):
    """parapet top along walls whose outside is on the right of travel"""
    b.sweep(pts,[(0,z-.16),(.05,z-.16),(.05,z),(-.35,z),(-.35,zr)] if LV>0 else [(0,z),(-.35,z),(-.35,zr)],m,closed)
def lampcol(b,x,y,z=0.):
    """dark square lamp column, 4.1 m [E] [NE] [SW]"""
    if LV<0:return
    b.box(x-.17,x+.17,y-.17,y+.17,z,z+4.1,'zfit_col4','b')
    if LV>0:
        b.box(x-.28,x+.28,y-.28,y+.28,z,z+.05,'zfit_col4','b')
        for r in(0,90,180,270):
            with b.at(x,y,z,r):b.face([(-.11,-.175,3.45),(.11,-.175,3.45),(.11,-.175,3.85),(-.11,-.175,3.85)],'globe')
def sqbin(b,x,y,z,r=0):
    """dark square litter bin at the ends of the landings [W1] [G]"""
    if LV<0:return
    with b.at(x,y,z,r):
        b.box(-.17,.17,-.17,.17,0,.05,'zfit_col4','b');b.box(-.15,.15,-.15,.15,.05,.58,'zfit_steeldk','b');b.box(-.175,.175,-.175,.175,.58,.64,'zfit_steel','')
        if LV>0:
            for y_ in(-.155,.155):b.box(-.09,.09,min(y_,y_*1.03),max(y_,y_*1.03),.40,.50,'zfit_col4','')
def ptree(b,x,y,z,h,rn,wd=2.0):
    """purple-leaved plum with several stems beside the porch [W1] [G]"""
    if LV<0:return
    n=(6,4,3)[2-LV];St=[]
    for i in range(n):
        a=2*math.pi*(i+rn.random()*.6)/n;r1=wd*(.35+.3*rn.random());k=(x+r1*math.cos(a),y+r1*math.sin(a),z+h*(.58+.2*rn.random()));m_=(x+r1*.28*math.cos(a),y+r1*.28*math.sin(a),z+h*.26);b.tube((x+.09*math.cos(a),y+.09*math.sin(a),z-.05),m_,.05,'zfit_bark',5 if LV>1 else 3,.04);b.tube(m_,k,.04,'zfit_bark',5 if LV>1 else 3,.012);St.append((m_,k))
        if LV>1:
            for j in range(4):
                t=.2+.2*j;p=[m_[q]+(k[q]-m_[q])*t for q in range(3)];a2=a+rn.uniform(-1.4,1.4);l=wd*rn.uniform(.4,.75);b.tube(p,(p[0]+l*math.cos(a2)*.8,p[1]+l*math.sin(a2)*.8,p[2]+l*.9),.018,'zfit_bark',4,.006)
    N,sz=((11000,.078),(1300,.21),(170,.55))[2-LV]
    for i in range(N):
        t=rn.random()**.8;zz=z+h*(.2+.8*t);R_=wd*(math.sin(math.pi*min(.97,.16+.84*t))**.7)*(.86+.24*math.sin(9*t+x));a=rn.random()*6.283;r=R_*(.45+.55*rn.random()**.5);r*=.8+.2*math.sin(3*a+7*t);c=(x+r*math.cos(a),y+r*math.sin(a),zz)
        u=(math.cos(a+1.57+rn.uniform(-.8,.8)),math.sin(a+1.57+rn.uniform(-.8,.8)),rn.uniform(-.5,.5));w=(math.cos(a)*rn.uniform(-.6,.6),math.sin(a)*rn.uniform(-.6,.6),rn.uniform(.6,1.));s_=sz*rn.uniform(.6,1.15)
        q=[tuple(c[j]+s_*(e*u[j]*.5+g*w[j]*.62) for j in range(3)) for e,g in((-1,-.4),(0,-1),(1,.4),(0,1))];b.face(q,('zfit_pl1','zfit_pl2','zfit_pl3')[i%3 if i%7 else 1])
        
def boulder(b,x,y,z,r=0):
    """grey stone with white veins, 4.7 m long, 1.5 m high, red inscription towards 学堂路; outline read off [B] (left end steep, right end sloping)"""
    n,k=((110,26),(26,7),(9,3))[2-LV] if LV>=0 else (6,2);L=2.35;H=1.5;rn=random.Random(3)
    C=[(-1,.0),(-.985,.42),(-.95,.66),(-.88,.80),(-.72,.89),(-.4,.96),(-.15,1.0),(.1,.96),(.3,.97),(.55,.91),(.72,.78),(.86,.55),(.96,.28),(1,0)]
    def top(u):
        for (a,p),(c,q) in zip(C,C[1:]):
            if u<=c:return H*(p+(q-p)*(u-a)/(c-a)+(.018*math.sin(17*u)+.012*math.sin(41*u+1) if abs(u)<.93 else 0))
        return 0.
    rough=lambda u,v:.055*math.sin(5*u+4*v)+.045*math.sin(12*u-3.5*v+1)+.030*abs(math.sin(19*u+2.2*math.sin(3*v)))+.026*abs(math.sin(27*u+9*v))+.016*math.sin(47*u-21*v)
    def P(u,v,s_,out=0.):
        t=max(0.,1-abs(u)**5)**.5;d=(.60-.26*v**2)*t+(rough(u,v)*(.45 if s_<0 else 1)*t);return (u*L,s_*(d+out),top(u)*v-.08*(1-v))
    good=lambda q:[p for a,p in enumerate(q) if math.dist(p,q[a-1])>1e-4]
    with b.at(x,y,z,r):
        for i in range(n):
            u,w=-1+2*i/n,-1+2*(i+1)/n
            for j in range(k):
                v,t=j/k,(j+1)/k
                for s_ in(-1,1):
                    q=good([P(u,v,s_),P(w,v,s_),P(w,t,s_),P(u,t,s_)])
                    if len(q)>2:b.face(q if s_<0 else q[::-1],'zfit_rock',None,True)
            q=good([P(u,1,-1),P(w,1,-1),P(w,1,1),P(u,1,1)])
            if len(q)>2:b.face(q,'zfit_rock',None,True)
        if LV>0:
            for i in range(260 if LV>1 else 40):              # veins run down the stone, some across
                s_=-1 if i%3 else 1;u=rn.uniform(-.96,.9);v=1. if i%4==0 else rn.uniform(.2,.98);v0=v;w=rn.uniform(.0025,.010);dr=rn.choice((-1,1))*rn.uniform(.0,.13);m=7 if LV>1 else 3;end=max(0,v-rn.uniform(.08,.45));l=[]
                for j in range(m+1):l.append((max(-.97,min(.97,u)),max(0,v)));u+=dr/m*2+rn.uniform(-.022,.022);v-=(v0-end)/m*rn.uniform(.4,1.6)
                for j in range(m):
                    a,c=l[j],l[j+1];wa,wc=w*(1-.8*j/m),w*(1-.8*(j+1)/m);q=[P(c[0]-wc,c[1],s_,.004),P(c[0]+wc,c[1],s_,.004),P(a[0]+wa,a[1],s_,.004),P(a[0]-wa,a[1],s_,.004)];b.face(q if s_<0 else q[::-1],'zfit_rock2',None,True)
            t=B('t')
            _text(t,'清华大学机械工程系',.05,0,.80,.36,'zfit_redtx',SONG,.05,1.0);_text(t,'Department of Mechanical Engineering, Tsinghua University',.05,0,.52,.16,'zfit_redtx',LAT,.05,1.0)
            for f in t.f:
                q=[t.v[i] for i in f]
                if all(p[1]<-.04 for p in q):
                    Q=[]
                    for p in q:u=max(-.95,min(.95,p[0]/L));Q.append((p[0],P(u,min(1,(p[2]+.08)/(top(u)+.08)),-1)[1]-.012,p[2]))
                    b.face(Q,'zfit_redtx')
def grass(b,pts,h,rn,blades):
    """tufts of long arching grass [G] [W1]"""
    if LV<1:return
    for x,y,z in pts:
        for i in range(blades if LV>1 else max(4,blades//4)):
            a=rn.random()*6.283;l=h*rn.uniform(.7,1.1);o=rn.uniform(.0,.16);t=rn.uniform(.15,.55)*l;w=.009 if LV>1 else .028;ca,sa=math.cos(a),math.sin(a);p=(x+o*ca,y+o*sa,z);m_=(p[0]+t*.35*ca,p[1]+t*.35*sa,z+l*.68);e=(p[0]+t*ca,p[1]+t*sa,z+l*.95)
            m='zfit_gr1' if i%3 else 'zfit_gr2';q=[(p[0]-w*sa,p[1]+w*ca,z),(p[0]+w*sa,p[1]-w*ca,z),(m_[0]+w*sa,m_[1]-w*ca,m_[2]),(m_[0]-w*sa,m_[1]+w*ca,m_[2])];b.face(q,m);b.face([q[3],q[2],e],m)
def vent(b,x0,x1,y0,y1,h):
    """louvred shaft with a thin pale roof slab [NE] [E]"""
    b.box(x0,x1,y0,y1,0,h-.45,'zfit_steeldk','b');b.box(x0-.35,x1+.35,y0-.35,y1+.35,h-.3,h,'zfit_whitemetal','');b.box(x0+.2,x1-.2,y0+.2,y1-.2,h-.45,h-.3,'zfit_col4','bt')
    if LV<0:return
    b.box(x0-.06,x1+.06,y0-.06,y1+.06,0,1.0,'granite','b')
    n=16 if LV>0 else 5
    for j in range(n):z=1.12+(h-1.7)*j/(n-1);b.box(x0-.07,x1+.07,y0-.07,y1+.07,z-.035 if LV>0 else z-.12,z+.035 if LV>0 else z+.12,'zfit_steel','' if LV>1 else 'b')
def skybox(b,x,y,z):
    """seat round a skylight of the basement: dark boards, glass top [C]"""
    a=1.65
    if LV<0:b.box(x-a,x+a,y-a,y+a,z,z+.5,'zfit_tim','b');return
    if LV>0:
        for j in range(4):b.box(x-a,x+a,y-a,y+a,z+.05+.112*j,z+.05+.112*j+.100,'zfit_tim','bt')
        b.box(x-a+.03,x+a-.03,y-a+.03,y+a-.03,z,z+.49,'zfit_col4','bt')
    else:b.box(x-a,x+a,y-a,y+a,z,z+.5,'zfit_tim','bt')
    b.sweep([(x-a,y-a),(x+a,y-a),(x+a,y+a),(x-a,y+a)],[(0,z+.45),(0,z+.5),(-.55,z+.5),(-.55,z+.46)],'zfit_timtop',True);b.face([(x-a+.55,y-a+.55,z+.46),(x+a-.55,y-a+.55,z+.46),(x+a-.55,y+a-.55,z+.46),(x-a+.55,y+a-.55,z+.46)],'zfit_sky')
    if LV>0:
        c=a-.55
        for e in(-c/3,c/3):b.box(x+e-.02,x+e+.02,y-c,y+c,z+.46,z+.475,'zfit_col4','b');b.box(x-c,x+c,y+e-.02,y+e+.02,z+.46,z+.474,'zfit_col4','b')
def ramp(b,x0,x1,y0,y1):
    """garage ramp going down to the west under a shelter of dark steel trusses, white panels and a glass roof [SP] [S]"""
    dz=-4.4;h=3.3;f=lambda x:dz*(x1-x)/(x1-x0-4) if x>x0+4 else dz;q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    b.face([(x0+4,y0,dz),(x1,y0,0),(x1,y1,0),(x0+4,y1,dz)],'g_concrete');b.face([(x0,y0,dz),(x0+4,y0,dz),(x0+4,y1,dz),(x0,y1,dz)],'g_concrete')
    for y,s_ in((y0,1),(y1,-1)):
        w=[(x0,y,dz),(x0+4,y,dz),(x1,y,0),(x0,y,0)];b.face(w[::-1] if s_>0 else w,'conc')
        y2=y-.22*s_;b.box(x0-.22,x1,min(y,y2),max(y,y2),0,.95,'granite' if LV>0 else 'conc','b')
    b.box(x0-.22,x0,y0,y1,dz,.95,'conc','bns');b.face([(x0+.005,y0,dz),(x0+.005,y1,dz),(x0+.005,y1,.95),(x0+.005,y0,.95)],'zfit_soffit')
    b.box(x0-.4,x1+.2,y0-.4,y1+.4,h,h+.12,'zfit_canglass','b');b.face([(x0-.4,y1+.4,h),(x1+.2,y1+.4,h),(x1+.2,y0-.4,h),(x0-.4,y0-.4,h)],'zfit_canunder')
    if LV<0:return
    n=max(3,round((x1-x0)/2.6))
    for y in(y0-.11,y1+.11):
        s_=-1 if y<y0 else 1;b.box(x0,x1,y-.02,y+.02,.95,h-.2,'zfit_whitemetal','btew')
        for z in(.98,h-.12):b.box(x0,x1,y-.07,y+.07,z-.05,z+.07,'zfit_steeldk','')
        for i in range(n+1):
            x=x0+(x1-x0)*i/n;x=min(max(x,x0+.06),x1-.06);b.box(x-.06,x+.06,y-.075,y+.075,.95,h,'zfit_steeldk','bt')
            if i<n and LV>0:
                a,c=(x,x0+(x1-x0)*(i+1)/n) if i%2 else (x0+(x1-x0)*(i+1)/n,x);b.tube((a,y+s_*.05,1.0),(c,y+s_*.05,h-.2),.045,'zfit_steeldk',5)
    for i in range(n+1):x=min(max(x0+(x1-x0)*i/n,x0+.06),x1-.06);b.box(x-.05,x+.05,y0-.3,y1+.3,h-.22,h-.02,'zfit_steeldk','')
def planter(b,x,y,r=0):
    """dark timber flower box on the FIT side of the road [E]"""
    if LV<0:return
    with b.at(x,y,0,r):
        P=[(-1.7,-.5),(-1.3,-.85),(1.3,-.85),(1.7,-.5),(1.7,.5),(1.3,.85),(-1.3,.85),(-1.7,.5)]
        for j in range(3 if LV>0 else 1):b.prism(P,.04+.15*j if LV>0 else 0,.04+.15*j+.13 if LV>0 else .47,'zfit_tim')
        rn=random.Random(int(x*7+y))
        for i in range((70,26,0)[2-LV]):
            u,v=rn.uniform(-1.45,1.45),rn.uniform(-.65,.65);c=('zfit_roseg','zfit_roseg','yellow','flagred','zfit_roseg')[i%5];s_=.13;h=.52+.16*rn.random();b.face([(u-s_,v-s_,h-.05),(u+s_,v-s_,h),(u+s_,v+s_,h-.04),(u-s_,v+s_,h+.03)],c)
        b.box(-1.4,1.4,-.7,.7,.46,.53,'zfit_roseg','b')
def lsk(s):
    """150 m x 86 m, six storeys round a court with passages north and south, ten storeys along the south, a hall over the east road to FIT. Plan: ref/lsk/plan_site.jpg; heights solved from the photos (research/lsk.md)"""
    b=s.b;M='zfit_lskstone';J=(.6,1.2,'zfit_lskjoint');RF='zfit_roofbeige';F=LK.L_FL;CZ=LK.L_CZ;G='g_granite';rn=random.Random(11)
    T5,T6,T10=24.6,29.5,45.9;TP=lambda k:22.0+4.1*(k-5);PX0,PX1=LK.L_PASS;PZ=9.9              # TP = window heads of storey k, 4.1 m apart
    st=lambda **k:globals()['st'](**{'g':('zfit_lg1','zfit_lg2','zfit_lg1','zfit_lg3','zfit_lg2','zfit_lg1','zfit_lg3','zfit_lg2','glass_c'),**k})        # greenish blue glass [ED] [E] [W1]
    X0,XR,XE,Y0,Y1=-43.3,-26.1,107.9,-34.9,51.4;YA,YB=-8.7,33.5;CX1,CY0,CY1=73.2,-8.5,33.4;S0,S1=7.7,99.4
    W2=st(nx=2,tz=(.32,),rev=.5);W1=st(nx=1,tz=(.32,),rev=.5);W3=st(nx=3,tz=(.32,),rev=.5);GR=st(nx=3,tz=(.75,),rev=.5);GN=st(nx=1,tz=(.75,),rev=.5)
    def rail_(xa,xb,za,y,n=3,h=.95):
        if LV<1:return
        for j in range(n):b.box(xa,xb,y-.02,y+.02,za+h*(j+1)/n-.025,za+h*(j+1)/n+.015,'zfit_steeldk','' if LV>1 else 'n')
    def railed(S,d=.12):
        def f(b,xa,xb,za,zb,r):glaze(b,xa,xb,za,zb,r,S);rail_(xa,xb,za,d)
        return dict(S,fn=f)
    RB=railed(st(nx=6,tz=(.32,),rev=.5));RC=railed(st(nx=4,tz=(.32,),rev=.5));BAL=railed(st(nx=3,tz=(.3,),rev=1.25),.10)
    LO=st(nx=4,tz=(.5,),lou=6,rev=.45,ld=.12)
    BD=[(z,z+.2,'zfit_rib') for k in range(2,11) for z in(TP(k)+.18,TP(k)+.86)] if LV>0 else []                      # two fluted courses in every storey band [SP] [NE]
    def E(p,q,z0,zt,rows=(),cop=True,joint=True):
        """wall from p to q (outside on the right); openings in frame coordinates along the wall, [(za,zb,[(centre,width,style)])]"""
        ax=0 if abs(q[0]-p[0])>abs(q[1]-p[1]) else 1;L=math.dist(p,q);o=lambda c:abs(c-p[ax])
        with edge(b,p,q):fac(b,L,z0,zt-(.16 if cop and LV>0 else 0),[(za,zb,[(o(c)-w/2,o(c)+w/2,S) for c,w,S in L_ if min(p[ax],q[ax])<c<max(p[ax],q[ax])]) for za,zb,L_ in rows],M,J if joint and L>1 else None,0,[q_ for q_ in BD if q_[0]>z0+.3 and q_[1]<zt-.4])
    R_=lambda k,L_,h=2.9:(TP(k)-h,TP(k),L_)
    each=lambda c0,c1,p:[c0+p*i for i in range(int(round(abs(c1-c0)/abs(p)))+1)]
    # ================= west: recess with the entrance, 5 storeys, glass attic behind it [W1] [W2] [O]
    yc=12.7;dbl=[yc+e*o for e in(-1,1) for o in(6.3,10.5,14.7)];sng=[yc-18.9,yc+18.9]
    rowW=[R_(k,[(c,2.75,W2) for c in dbl]+[(c,1.45,W1) for c in sng],2.85) for k in(2,3,4)]+[R_(5,[(yc+2.1*(j-8.5),1.36,W1) for j in range(18)],2.85),(2.0,5.0,[(c,2.75,GR) for c in dbl]+[(c,1.45,GN) for c in sng])]
    pit=[(-2.7,.5,[(c,3.3,GR) for c in dbl])]
    E((XR,YB),(XR,yc+4.2),-3.0,T5,rowW+pit);E((XR,yc-4.2),(XR,YA),-3.0,T5,rowW+pit)
    cen=st(nx=4,rev=.28,fn=lambda b,xa,xb,za,zb,r:glaze(b,xa,xb,za,zb,r,st(nx=4,tz=(.10,.26,.36,.44,.62,.72,.80)),'zfit_sky'))
    def entry(b,xa,xb,za,zb,r):
        b.box(xa,xb,.5,r,3.95,zb,'zfit_beige','net');b.face([(xa,r,za),(xb,r,za),(xb,r,3.95),(xa,r,3.95)],'glass');doors(b,xa+.7,xb-.7,F,3.95,r-.02,6,'frame_dark')
        if LV>0:
            text(b,'清华大学机械工程系',(xa+xb)/2+.4,.5,4.35,.36,'zfit_brass',HEI,.04);b.at(0,.5,0);b.fill([((xa+xb)/2-2.0+.2*math.cos(t*math.pi/6),-.02,4.52+.2*math.sin(t*math.pi/6)) for t in range(12)],'zfit_brass');b.pop()
    E((XR,yc+4.2),(XR,yc-4.2),-3.0,T5,[(F+.001,5.35,[(yc,7.0,st(rev=1.6,fn=entry,rm='zfit_beige',sill=G))]),(TP(2)-1.0,TP(4),[(yc,7.0,cen)]),rowW[3]])
    if LV>0:                                                 # bronze plates of the institutes on both sides of the doors [W2]
        with edge(b,(XR,YB),(XR,YA)):
            for e in(-1,1):
                for j in range(6 if e>0 else 5):x=YB-yc-.15+e*4.15;b.box(x-.38,x+.38,-.05,0,2.25+.43*j,2.55+.43*j,'zfit_brass','n')
    chain(b,[(XR,YB),(XR,YA)],T5,T5-1.1,M);flat(b,R(XR,-22.6,YA,YB),T5-1.1,RF)
    ZG=29.3
    with edge(b,(-22.6,YB),(-22.6,YA)):
        L=YB-YA;b.face([(0,0,T5-1.1),(L,0,T5-1.1),(L,0,ZG),(0,0,ZG)],'glass_b');n=21
        if LV>=0:
            for i in range(n+1):x=min(max(L*i/n,.05),L-.05);b.box(x-.03,x+.03,-.08,0,T5-1.1,ZG,'frame_al','nbt') if LV>0 else 0
            b.box(0,L,-.1,0,27.2,27.32,'frame_al','n');b.box(0,L,-.16,.05,T6-1.2,T6+.25,'zfit_steel','bs');z0,z1=T6+.25,T6+.95
            for i in range(43 if LV>0 else 11):x=min(max(L*i/(42 if LV>0 else 10),.05),L-.05);b.box(x-.04,x+.04,-3.3,.3,z0+.12,z0+.24,'zfit_steel','')
            for i in range(11 if LV>0 else 3):x=min(max(L*i/(10 if LV>0 else 2),.1),L-.1);b.box(x-.05,x+.05,-.05,.05,T6+.2,z0+.13,'zfit_steel','bt')
            for j in range(10 if LV>0 else 3):y=-3.35+3.5*j/(9 if LV>0 else 2);b.box(0,L,y-.05,y+.05,z0+.24,z0+.31,'zfit_steel','')
        else:b.box(0,L,-3.3,0,T6+.3,T6+.4,'zfit_steel')
    # ================= two arms of six storeys
    side=[-28.0-2.72*i for i in range(6)];sw=[R_(k,[(c,1.45,W1) for c in side]) for k in range(2,7)]+[(2.0,5.0,[(c,1.45,GN) for c in side])]
    E((X0,YB),(XR,YB),-3.0,T6,sw);E((XR,YB),(-22.6,YB),T5-1.1,T6)
    WD,GD=st(nx=1,tz=(.32,),rev=1.25),st(nx=1,tz=(.75,),rev=1.25)     # the column next to the blank end sits deep in the wall [SW]
    wf=lambda L_:[R_(k,[(c,1.35,W1) for c in L_[:3]]+[(c,1.8,WD) for c in L_[3:]]) for k in range(2,7)]+[(1.9,5.0,[(c,1.35,GN) for c in L_[:3]]+[(c,1.8,GD) for c in L_[3:]])]
    E((X0,Y1),(X0,YB),0,T6,wf([YB+d for d in(1.6,4.2,6.8,9.8)]))
    # north side of the arm, with the door of iCenter [IC]
    dn=[X0+4.2+8.4*j for j in range(5)];xi=-30.7;W6,G6=st(nx=6,tz=(.32,),rev=.5),st(nx=6,tz=(.75,),rev=.5);           # windows a whole bay wide, seen in icenter_door_painted.jpg
    ice=st(rev=.6,fn=lambda b,xa,xb,za,zb,r:(doors(b,xa,xb,F,3.75,r,6,'frame_al'),b.box(xa,xb,.0,r,3.75,zb,'zfit_whitemetal','net')))
    rN=[R_(k,[(c,7.2,W6) for c in dn]) for k in range(2,6)]+[R_(6,[(X0+1.05+2.1*j,1.3,W1) for j in range(20)])]
    E((0,Y1),(-26.5,Y1),0,T6,rN+[(2.0,5.0,[(c,7.2,G6) for c in dn])]);E((-26.5,Y1),(-34.9,Y1),0,T6,rN+[(F+.001,5.0,[(xi,5.6,ice)])]);E((-34.9,Y1),(X0,Y1),0,T6,rN+[(2.0,5.0,[(c,7.2,G6) for c in dn])]);E((0,Y1-3.),(0,Y1),T5-1.1,T6)
    with edge(b,(0,Y1),(X0,Y1)):
        xc=-xi
        if LV>=0:
            for i in range(7):b.box(xc-3.9,xc+2.9,-1.6-.36*(7-i),-1.6-.36*(6-i),0,F-.2*(7-i)+.0 if i<6 else F-.2,G,'nb')
            b.box(xc-3.9,xc+2.9,-1.6,0,0,F,G,'nb')
            b.box(xc+2.9,xc+3.2,-4.1,0,0,F+.25,'zfit_ggrey','nb');b.box(xc-4.2,xc-3.9,-4.1,0,0,F-.2,'zfit_ggrey','nb')
            # canopy: glass on steel arms, rising outwards [IC]
            c0,c1,zi,zo=xc-3.6,xc+3.5,5.25,5.75;b.face([(c0,0,zi+.1),(c0,-2.7,zo+.1),(c1,-2.7,zo+.1),(c1,0,zi+.1)],'zfit_canglass');b.face([(c0,0,zi+.06),(c0,-2.7,zo+.06),(c1,-2.7,zo+.06),(c1,0,zi+.06)][::-1],'zfit_canlit')
            for i in range(5):x=c0+.1+(c1-c0-.2)*i/4;b.tube((x,0,zi-.05),(x,-2.7,zo-.05),.075,'zfit_steeldk',5)
            b.box(c0,c1,-2.78,-2.66,zo-.1,zo+.14,'zfit_steeldk','');b.box(c0,c1,-1.4,-1.3,zi+.17,zi+.27,'zfit_steeldk','')
            # wing wall with the plates of the centre, facing the door
            b.box(xc+2.95,xc+3.2,-1.75,0,F+.25,5.15,'zfit_ggrey','bn')
            if LV>0:
                text(b,'清华大学',xc-.85,-.0,4.15,.5,'zfit_purple',SONG,.04);text(b,'iCenter',xc+1.12,-.0,4.14,.44,'zfit_purple',HEI,.04)
                for u,n,r0,r1 in((xc-2.25,16,.20,.32),(xc+2.3,6,.19,.33)):
                    for q in range(n):
                        if n==6 and q==0:continue
                        a0,a1=[2*math.pi*(q+e)/n+math.pi/6 for e in(0,1)];b.face([(u+r1*math.cos(a0),-.03,4.36+r1*math.sin(a0)),(u+r1*math.cos(a1),-.03,4.36+r1*math.sin(a1)),(u+r0*math.cos(a1),-.03,4.36+r0*math.sin(a1)),(u+r0*math.cos(a0),-.03,4.36+r0*math.sin(a0))][::-1],'zfit_purple')
                for u in range(3):
                    for v in range(5):b.box(xc+2.93,xc+2.95,-.55-.54*u,-.08-.54*u,2.0+.42*v,2.36+.42*v,('zfit_brass','zfit_louw','zfit_gold','zfit_louw')[(u+2*v)%4],'e')
                b.box(xc-3.5,xc-3.1,-.06,0,1.75,4.7,'zfit_louw','n');vtext(b,'清华大学基础工业训练中心',xc-3.3,-.06,4.3,.15,.19,'zfit_letter',SONG,.01)
                for z in(.55,.95):b.tube((xc+3.05,-4.0,F+.25+z),(xc+3.05,-1.8,F+.25+z),.025,'steel',6)
                for y in(-4.0,-2.9,-1.85):b.tube((xc+3.05,y,F+.25),(xc+3.05,y,F+1.2),.025,'steel',6)
            # ramp with a steel rail on the west side
            b.face([(xc+3.2,-3.9,F),(xc+4.7,-3.9,F),(xc+4.7,0,F),(xc+3.2,0,F)],G);b.face([(xc+4.7,-1.6,F),(xc+11.5,-1.6,0),(xc+11.5,-.1,0),(xc+4.7,-.1,F)],G);b.face([(xc+4.7,-1.6,0),(xc+11.5,-1.6,0),(xc+4.7,-1.6,F)],'zfit_ggrey');b.face([(xc+3.2,-3.9,0),(xc+4.7,-3.9,0),(xc+4.7,-3.9,F),(xc+3.2,-3.9,F)],'zfit_ggrey');b.face([(xc+4.7,-3.9,0),(xc+4.7,-1.6,0),(xc+4.7,-1.6,F),(xc+4.7,-3.9,F)],'zfit_ggrey')
            if LV>0:
                for z in(.5,.95):b.tube((xc+4.7,-1.5,F+z),(xc+11.4,-1.5,z),.025,'steel',6);b.tube((xc+4.6,-3.8,F+z),(xc+4.6,-1.5,F+z),.025,'steel',6)
                for t in range(6):x=xc+4.7+6.7*t/5;b.tube((x,-1.5,F*(1-t/5.07)),(x,-1.5,F*(1-t/5.07)+.95),.025,'steel',6)
    # south-west arm and the notch [SW]
    E((XR,YA),(X0-.1,YA),-3.0,T6,sw);E((-22.6,YA),(XR,YA),T5-1.1,T6);E((X0-.1,YA),(X0-.1,-25.9),0,T6,wf([YA-d for d in(1.6,4.2,6.8,9.8)]))
    E((X0-.1,-25.9),(-34.7,-25.9),0,T6,wf([-41.3,-38.2,-35.5]));E((-34.7,-25.9),(-34.7,Y0),0,T6,wf([-27.0,-29.9,-32.8]))
    ds=[36.7+4.2*j for j in range(-16,15) if j!=-7];rS=lambda n:[R_(k,[(c,2.75,W2) for c in ds]) for k in range(2,n)]+[R_(n,[(c+e*1.05,1.3,W1) for c in ds for e in(-1,1)])]+[(2.0,5.0,[(c,2.75,GR) for c in ds])]
    E((-34.7,Y0),(S0,Y0),0,T6,rS(6))
    if LV>=0:
        with edge(b,(X0-.1,YA),(X0-.1,-25.9)):               # name on the blank end [SW]
            vtext(b,'李兆基科技大楼',16.0,0,26.65,.90,1.12,'zfit_letter',SONG)
            for t,z,w in(('Lee Shau Kee',16.75,2.9),('Science and Technology',16.05,5.4),('Building',15.35,1.85)):text(b,t,16.65-w/2,0,z,.55,'zfit_letter',LAT,.08,1.0)
    # ================= ten storeys along the south; deep balcony grid towards the court [C]
    up=[q for q in rS(10) if q[0]>PZ];E((S0,Y0),(PX0,Y0),0,T10,rS(10));E((PX0,Y0),(PX1,Y0),PZ,T10,up);E((PX1,Y0),(S1,Y0),0,T10,rS(10))
    gx=[36.7+4.2*j+(.5 if j==9 else 0) for j in range(-6,15)];gr=[R_(k,[(c,3.5,BAL) for c in gx],3.15) for k in range(3,11)];g12=[R_(2,[(c,3.5,RC) for c in gx],3.0),(1.7,5.0,[(c,3.5,GR) for c in gx])]
    E((CX1,CY0),(PX1,CY0),0,T10,gr+g12);E((PX1,CY0),(PX0,CY0),PZ,T10,gr);E((PX0,CY0),(S0,CY0),0,T10,gr+g12);E((S1,CY0),(CX1,CY0),T6-1.2,T10,gr[4:])
    n4=[-30.5,-27.8,-16.9,-14.0];E((S1,Y0),(S1,CY0),T6-1.2,T10,[R_(k,[(c,1.3,W1) for c in n4],2.6) for k in(8,9,10)]);E((S0,CY0),(S0,Y0),T6-1.2,T10,[R_(k,[(-12.-4.2*j,2.6,W2) for j in range(6)]) for k in(8,9,10)])
    q=R(S0,S1,Y0,CY0);flat(b,q,T10-1.3,RF);chain(b,q,T10,T10-1.3,M,True)
    # ================= east front towards FIT [E] [NE]
    grp=lambda c,n,S,g=0:[(c+4.2*(j-(n-1)/2),3.3,S) for j in range(n)]+[(c-2.1*n-.5,1.4,W1 if S is W2 else GN),(c+2.1*n+.5,1.4,W1 if S is W2 else GN)]
    rE=[R_(6,[(yc+2.1*(j-6.5),1.3,W1) for j in range(14)]+[(-14.+-2.1*j,1.3,W1) for j in range(9)],3.0)]
    for k in range(2,6):rE.append(R_(k,grp(yc,6,W2)+([(-15.4-4.2*j,3.3,W2) for j in range(4)] if k>3 else [])+[(37.5,7.0,LO),(43.45,1.9,W1)],3.2))
    rE1=[(1.8,5.0,grp(yc,6,GR)+[(37.5,7.0,GR),(43.45,1.9,GN)]+[(-15.4-4.2*j,3.3,GR) for j in range(4)])]
    E((XE,Y0),(XE,33.1),0,T6,rE+rE1);E((XE,33.1),(XE,Y1),0,T5,[q for q in rE if q[1]<T5]+rE1);E((XE,33.1),(101.6,33.1),T5-1.1,T6);E((S1,Y0),(XE,Y0),0,T6,[R_(k,[(103.6,2.75,W2)]) for k in range(3,7)])
    with edge(b,(XE,Y0),(XE,Y1)):
        e=lambda y:y-Y0
        if LV>=0:
            vtext(b,'李兆基科技大楼',e(50.2),0,20.75,.80,.98,'zfit_letter',SONG)
            for t,z,w in(('Lee Shau Kee',13.35,2.9),('Science and Technology',12.65,5.2),('Building',11.95,1.75)):text(b,t,e(50.75)-w/2,0,z,.55,'zfit_letter',LAT,.08,1.0)
        # portal: 9.1 m wide, stone, deep recess with a black soffit [ED]
        a,c=e(8.55),e(17.65);D=3.0;zt=10.85;i0,i1=a+1.15,c-1.15;zb=9.3;FL=.75
        b.face([(a,-D,0),(i0,-D,0),(i0,-D,zb),(a,-D,zb)],M);b.face([(i1,-D,0),(c,-D,0),(c,-D,zb),(i1,-D,zb)],M);b.face([(a,-D,zb),(c,-D,zb),(c,-D,zt),(a,-D,zt)],M);b.face([(a,-D,zt),(c,-D,zt),(c,0,zt),(a,0,zt)],M)
        b.face([(a,0,0),(a,-D,0),(a,-D,zt),(a,0,zt)],M);b.face([(c,-D,0),(c,0,0),(c,0,zt),(c,-D,zt)],M);r0,r1=i0+.06,i1-.06
        b.face([(i0,-D,0),(r0,-.05,0),(r0,-.05,zb),(i0,-D,zb)],M);b.face([(r1,-.05,0),(i1,-D,0),(i1,-D,zb),(r1,-.05,zb)],M);b.face([(i0,-D,zb),(r0,-.05,zb),(r1,-.05,zb),(i1,-D,zb)],'zfit_soffit')
        b.face([(r0,-.05,FL),(r1,-.05,FL),(r1,-.05,zb),(r0,-.05,zb)],'zfit_lg2')
        if LV>=0:
            for i in range(9):x=r0+(r1-r0)*i/8;x=min(max(x,r0+.05),r1-.05);b.box(x-.04,x+.04,-.14,-.05,FL,zb,'frame_dark','nbt') if LV>0 or i%2==0 else 0
            for z in(3.75,4.0,5.3,6.7,8.1,8.7):b.box(r0,r1,-.15,-.05,z-.04,z+.04,'frame_dark','n')
            doors(b,r0+1.7,r1-1.7,FL,3.7,-.07,4,'frame_al')
            for x in(r0+.75,r1-.75):b.box(x-.55,x+.55,-.2,-.1,2.45,3.2,'zfit_brass','n') if LV>0 else 0
            if LV>0:
                for j in range(1,9):                         # joints of the stone
                    z=1.2*j
                    for u,v in((a,i0),(i1,c)) if z<zb else((a,c),):b.box(u,v,-D-.008,-D,z-.008,z+.008,'zfit_lskjoint','n')
                    if z<zb:
                        for x in(i0,i1):b.box(x-.008,x+.008,-D,-.1,z-.008,z+.008,'zfit_lskjoint','sn')
                        for x in(a,c):b.box(x-.008,x+.008,-D,0,z-.008,z+.008,'zfit_lskjoint','sn')
                for x in((i0+a)/2,(i1+c)/2):b.box(x-.008,x+.008,-D-.008,-D,0,zt,'zfit_lskjoint','btn')
                for t in(.25,.5,.75):b.lathe([(.16,zb-.03),(0,zb-.03)][::-1],'globe',10,i0+(i1-i0)*t,-1.5)
            text(b,'李兆基科技大楼',(a+c)/2,-D,10.02,.60,'zfit_letter',SONG,.08,1.72);text(b,'Lee Shau Kee Science and Technology Building',(a+c)/2,-D,9.5,.42,'zfit_letter',LAT,.08,1.0)
        for i in range(4):b.box(i0-.35,i1+.35,-D-.38*(4-i),-D-.38*(3-i),0,.15*(i+1),G,'nb')
        b.box(i0,i1,-D,0,0,FL,G,'nbew')
        # low dark kerb of the bed towards the bicycles
        for y0_,y1_ in((-6.6,7.7),(17.9,52.6)):
            b.box(e(y0_),e(y1_),-9.2,-8.9,0,.42,'granite' if LV>0 else 'conc','b')
    # canopy of slats on the set-back roof beside the tall part [E] [NE] [S]
    if LV>=0:
        for j in range(12 if LV>0 else 5):x=S1+.3+7.*j/(11 if LV>0 else 4);b.box(x-.09,x+.09,-33.4,-9.6,31.5,31.62,'zfit_steeldk','')
        for j in range(9 if LV>0 else 4):y=-33.2+23.4*j/(8 if LV>0 else 3);b.box(S1,S1+7.3,y-.07,y+.07,31.3,31.5,'zfit_steeldk','');b.box(S1+7.0,S1+7.14,y-.07,y+.07,T6-1.2,31.3,'zfit_steeldk','bt')
    # ================= north front: louvred glass bands, dark ground floor, set-back attic with the slatted canopy [NE]
    OP=st(rev=2.2,fn=lambda b,xa,xb,za,zb,r:glaze(b,xa,xb,za,zb,r,st(nx=4,tz=(.7,)),'glass'),rm=M)
    seg=[(XE,PX1,0),(PX1,PX0,PZ),(PX0,0,0)]
    for a,c,z0 in seg:
        rows=[]
        for k in range(3,6) if z0 else range(2,6):
            ops=[]
            for x0,x1 in((75.3,106.7),(PX1+.9,74.1),(PX0+.01,PX1-.01),(.9,PX0-.9)):
                if min(a,c)<(x0+x1)/2<max(a,c):ops.append(((x0+x1)/2,x1-x0,st(nx=max(4,round((x1-x0)/1.35)),tz=(),lou=6,rev=.5,ld=.14)))
            rows.append((TP(k)-3.35,TP(k)-.05,ops))
        if not z0:rows.append((1.9,5.0,[(X0+8.4*i+4.2,7.3,OP) for i in range(5,18) if not(X0+8.4*i<PX1 and X0+8.4*i+8.4>PX0) and X0+8.4*i+.5>0]))
        E((a,Y1),(c,Y1),z0,T5,rows)
    YG=48.4;at=[(101.6,33.1),(101.6,YG),(0.,YG)]
    for p,q_ in zip(at,at[1:]):
        with edge(b,p,q_):
            L=math.dist(p,q_);b.face([(0,0,T5-1.1),(L,0,T5-1.1),(L,0,T6),(0,0,T6)],'glass_b');n=round(L/2.1)
            if LV>0:
                for i in range(n+1):x=min(max(L*i/n,.05),L-.05);b.box(x-.04,x+.04,-.09,0,T5-1.1,T6,'frame_al','nbt')
            if LV>=0:b.box(0,L,-.1,0,26.6,26.75,'frame_al','n');b.box(0,L,-.14,0,T6-.35,T6+.02,'zfit_steel','n');b.box(0,L,0,.12,T6-1.3,T6+.02,'zfit_steel','bs')
    chain(b,[(XE,33.1),(XE,Y1),(0,Y1)],T5,T5-1.1,M);flat(b,[(0,YG),(101.6,YG),(101.6,33.1),(XE,33.1),(XE,Y1),(0,Y1)],T5-1.1,RF)
    if LV>=0:
        z=T5;x1=105.6
        for i in range(0,71 if LV>0 else 18):x=1.+(x1-1.1)*i/(70 if LV>0 else 17);b.box(x-.05,x+.05,YG,52.6,z+1.45,z+1.58,'zfit_steel','')
        for y in(49.0,50.2,51.4,52.55) if LV>0 else(50.2,52.55):b.box(.8,x1,y-.06,y+.06,z+1.58,z+1.7,'zfit_steel','')
        for i in range(16):x=1.+(x1-1.2)*i/15;b.box(x-.08,x+.08,50.95,51.1,z-1.1,z+1.45,'zfit_steel','bt')
        # glazed slope over the light well at the foot of the wall [NE]
        for x0,x1 in((PX1+.8,106.8),(1.,PX0-.8)):
            y0,y1,zh,zl=Y1,Y1+1.75,1.85,1.0;b.box(x0,x1,y0,y1,0,zl-.06,G if LV>0 else 'granite','bts');b.face([(x0,y1,zl),(x0,y0,zh),(x1,y0,zh),(x1,y1,zl)],'skylight');b.box(x0,x1,y1-.12,y1+.04,zl-.06,zl+.02,'zfit_steeldk','')
            for x,s_ in((x0,1),(x1,-1)):t=[(x,y0,0),(x,y1,0),(x,y1,zl),(x,y0,zh)];b.face(t if s_<0 else t[::-1],G if LV>0 else 'granite')
            if LV>0:
                n=round((x1-x0)/1.4)
                for i in range(n+1):x=min(max(x0+(x1-x0)*i/n,x0+.03),x1-.03);b.face([(x-.03,y1,zl+.015),(x-.03,y0,zh+.015),(x+.03,y0,zh+.015),(x+.03,y1,zl+.015)],'zfit_steeldk')
    # ================= court walls, six storeys flush [C]
    wy=[27.8-4.3*j for j in range(8)];cw=[R_(k,[(c,3.4,W2) for c in wy]) for k in range(2,7)]+[(CZ+.35,4.95,[(c,3.4,GR) for c in wy])]
    E((0,CY0),(0,CY1),0,T6,cw);E((CX1,CY1),(CX1,CY0),0,T6,cw)
    half=[(29.0,5.2,RC),(22.6,3.2,W2),(18.1,3.2,W2),(13.85,1.3,W1),(9.4,3.4,W2),(4.6,2.4,W2)];mir=[(PX0+PX1-c,w,S) for c,w,S in half];cN=lambda k:R_(k,half+mir+[(36.7,7.6,RB)],3.05);lowN=lambda k:[(c,w,S) for c,w,S in half+mir if not PX0<c<PX1]
    r36=[cN(k) for k in range(3,7)];r12=[R_(2,lowN(2),3.05),(CZ+.35,4.95,[(c,w,GR if w>2 else GN) for c,w,S in lowN(1)])]
    E((0,CY1),(PX0,CY1),0,T6,r36+r12);E((PX0,CY1),(PX1,CY1),PZ,T6,r36);E((PX1,CY1),(CX1,CY1),0,T6,r36+r12);E((S0,CY0),(0,CY0),0,T6,[R_(k,[(3.8,3.4,W2)]) for k in range(2,7)])
    chain(b,[(S0,CY0),(0,CY0),(0,CY1),(CX1,CY1),(CX1,CY0)],T6,T6-1.2,M)
    chain(b,[(0,YG),(0,Y1),(X0,Y1),(X0,YB),(-22.6,YB)],T6,T6-1.2,M);chain(b,[(-22.6,YA),(X0-.1,YA),(X0-.1,-25.9),(-34.7,-25.9),(-34.7,Y0),(S0,Y0)],T6,T6-1.2,M);chain(b,[(S1,Y0),(XE,Y0),(XE,33.1),(101.6,33.1)],T6,T6-1.2,M)
    flat(b,[(X0,Y1),(X0,YB),(-22.6,YB),(-22.6,YA),(X0-.1,YA),(X0-.1,-25.9),(-34.7,-25.9),(-34.7,Y0),(S0,Y0),(S0,CY0),(0,CY0),(0,CY1),(CX1,CY1),(CX1,CY0),(S1,CY0),(S1,Y0),(XE,Y0),(XE,33.1),(101.6,33.1),(101.6,YG),(0,YG),(0,Y1)],T6-1.2,RF)
    if LV>=0:                                                # plant on the roofs, read off the satellite
        z=T6-1.2;units(b,-29,-18,-26,-17,z,5,4);units(b,-28,-13,39.5,44.5,z,6,2);pent(b,-16,-6,-32,-27,z,2.4,M,RF);units(b,80,97,35,45,z,6,4);pent(b,10.5,16.5,36,45,z,3,M,RF);pent(b,54,58.5,35,45,z,3,M,RF);units(b,90,99,0,14,z,3,5)
        z=T10-1.3;units(b,84,95,-25,-11,z,4,6);pent(b,60,78,-24,-20,z,2.2,M,RF);pent(b,40,46,-27,-24,z,2.8,M,RF);units(b,20,28,-20,-14,z,4,2)
    # ================= passages through the north and south bars [P] [C] [SP]
    LX=LK.L_LANE;lz=LK.l_z;YS=[(CY1,Y1,62.9),(Y0,CY0,-49.9)]
    for y0,y1,yo in YS:
        north=y0>0;b.face([(PX0,y0,PZ),(PX0,y1,PZ),(PX1,y1,PZ),(PX1,y0,PZ)],'zfit_soffit')
        solid=(y0,y0+9.) if not north else (y1-6.5,y1)
        for x,s_ in((PX0,1),(PX1,-1)):                       # flanks: stone, dark glazing with the doors beside it
            p,q_=((x,y0),(x,y1)) if s_>0 else ((x,y1),(x,y0))
            with edge(b,p,q_):
                L=y1-y0;o=lambda y:abs(y-p[1]);g=sorted((o(solid[1] if not north else y0+1.2),o(y1-1.2 if not north else solid[0])))
                fac(b,L,0,PZ,[(CZ,7.6,[(g[0],g[1],st(nx=max(3,round((g[1]-g[0])/1.35)),tz=(.28,.5,.75),rev=.35))])],M,J,0,BD);m_=(g[0]+g[1])/2;doors(b,m_-2.,m_+2.,CZ,3.7,.27,4,'frame_dark')
                if LV>0 and not north:b.box(*((.02,8.95) if s_>0 else (L-8.95,L-.02)),-.012,0,5.75,5.97,'zfit_rib','n')      # fluted course [SP]
                if not north and s_>0 and LV>=0:text(b,'车辆与运载学院',4.6,0,CZ+3.05,.72,'zfit_gold',SONG,.08,1.12);text(b,'SCHOOL OF VEHICLE AND MOBILITY',4.6,0,CZ+2.45,.40,'zfit_gold',HEI,.07,1.0)
        for y in(50.9,42.6,34.0) if north else(-34.3,-25.8,-17.2,-9.1):
            for x in(32.5,40.9):b.box(x-.5,x+.5,y-.5,y+.5,0,PZ,M,'bt')
        # floor: lane sloping from the street up to the court, a step up to the doors along the flanks
        P=sorted([y0,y1,yo]+([42.] if north else []));FM=G if north else 'g_brick_grey'
        for u,v in zip(P,P[1:]):b.face([(LX[0],u,lz(u)),(LX[1],u,lz(u)),(LX[1],v,lz(v)),(LX[0],v,lz(v))],'g_brick_grey')
        a,c=y0,y1
        for x0,x1,s_ in((PX0,LX[0],1),(LX[1],PX1,-1)):b.face([(x0,a,CZ),(x1,a,CZ),(x1,c,CZ),(x0,c,CZ)],FM)
        for x,s_ in((LX[0],1),(LX[1],-1)):                   # face of that ledge, and the kerbs outside
            for u,v in zip(P,P[1:]):
                if u>=a-.01 and v<=c+.01:t=[(x,u,lz(u)),(x,v,lz(v)),(x,v,CZ),(x,u,CZ)];b.face(t if s_>0 else t[::-1],G) if CZ-min(lz(u),lz(v))>.02 else 0
        ye=c if north else a
        with edge(b,(PX1,ye),(PX0,ye)) if north else edge(b,(PX0,ye),(PX1,ye)):
            for x0,x1 in((0,1.9),(PX1-PX0-1.9,PX1-PX0)):b.face([(x0,-.0,0),(x1,-.0,0),(x1,-.0,CZ),(x0,-.0,CZ)],G)
        if not north and LV>=0:
            for x0,x1 in((PX0,LX[0]-.15),(LX[1]+.15,PX1)):
                for i in range(7):b.box(x0,x1,y0-.36*(i+1),y0-.36*i,0,CZ-.15*(i+1),G,'nb')
                if LV>0:
                    for x in(x0+.08,x1-.08):
                        for z in(.5,.95):b.tube((x,y0,CZ+z),(x,y0-2.5,.15+z),.022,'steel',6)
                        for q in(0,.5,1):b.tube((x,y0-2.5*q,CZ-1.05*q-.1),(x,y0-2.5*q,CZ-1.05*q+.95),.022,'steel',6)
        u,v=sorted((ye,yo))
        for x,s_ in((LX[0],-1),(LX[1],1)):
            t=[(x,u,-.05),(x,v,-.05),(x,v,lz(v)+.14),(x,u,lz(u)+.14)];w_=x+.15*s_;t2=[(w_,y,z) for _,y,z in t]
            b.face(t[::-1] if s_>0 else t,G);b.face(t2 if s_>0 else t2[::-1],G);b.face([t[3],t[2],t2[2],t2[3]] if s_<0 else [t[2],t[3],t2[3],t2[2]],G)
    # ================= court floor and furniture [P] [C] [CK]
    flat(b,R(0,CX1,CY0,CY1),CZ,'g_slab_cool') if LV<0 else None
    if LV>=0:
        CS='g_slab_granite';rowsY=sorted(LK.L_BY);qd=lambda x0,x1,y0,y1,m,z=CZ:b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)          # bands from west to east, measured in [C]: boards 3.1 m, pale slabs 1.5 m on both sides
        for x0,x1 in((0,1.5),(71.7,CX1),(34.4,38.9)):qd(x0,x1,CY0,CY1,CS)
        for x0,x1 in((1.5,34.4),(38.9,71.7)):
            qd(x0,x1,CY0,rowsY[0]-1.6,CS);qd(x0,x1,rowsY[-1]+1.6,CY1,CS)
            for k,yb in enumerate(rowsY):
                a,c=yb-1.6,yb+1.6;qd(x0,x1,a,c,'g_wood_deck')
                if k==4:continue
                d=rowsY[k+1]-1.6
                if k in(0,3):qd(x0,x1,c,c+1.5,CS);qd(x0,x1,c+1.5,d-1.5,'g_lawn');qd(x0,x1,d-1.5,d,CS)          # lawn with the row of trees
                else:                                        # slab, then strips of slabs with grass between them, ends staggered
                    qd(x0,x1,c,c+1.6,CS);qd(x0,x1,c+1.6,d,'g_lawn')
                    if LV>0:
                        n=5;w=(d-c-1.6)/n
                        for j in range(n):
                            y=c+1.6+w*j+.16;x=x0+(j*1.7)%4.6;g=0
                            while x<x1-1.5:
                                l=min((6.2,4.4,7.8)[(j+g)%3],x1-x);b.box(x,x+l,y,y+w-.2,CZ-.02,CZ+.03,CS,'b');x+=l+(1.6 if (j+g)%4==2 else .0)+.05;g+=1
        for x,y in LK.L_BOX:skybox(b,x,y,CZ)
        for x,y in((50.7,1.9),(29.4,1.9)):lampcol(b,x,y,CZ)
        # escape kiosk of striped channel glass and the chiller enclosure beside it
        kr=random.Random(4)
        for (x0,x1,y0,y1),zt,ms in((LK.L_KIOSK,CZ+4.6,('zfit_k1','zfit_k2','zfit_k3','zfit_k1','zfit_k4','zfit_k3')),(LK.L_EXIT,CZ+3.2,('zfit_k1','zfit_k3','zfit_k2'))):
            q=R(x0,x1,y0,y1)
            for i,(p,r,L) in enumerate(edges(q)):
                with edge(b,p,r):
                    dr=(L/2-1.2,L/2+1.2) if i==1 else None
                    n=round(L/(.42 if LV>0 else 1.6));w=L/n
                    for j in range(n):
                        z0=CZ+2.5 if dr and dr[0]<w*(j+.5)<dr[1] else CZ;b.face([(w*j,0,z0),(w*j+w,0,z0),(w*j+w,0,zt),(w*j,0,zt)],kr.choice(ms))
                    if dr:
                        x0_=[w*j for j in range(n) if dr[0]<w*(j+.5)<dr[1]];a,c=x0_[0],x0_[-1]+w;b.face([(a,.4,CZ),(c,.4,CZ),(c,.4,CZ+2.5),(a,.4,CZ+2.5)],'glass');b.face([(a,0,CZ),(a,.4,CZ),(a,.4,CZ+2.5),(a,0,CZ+2.5)],'zfit_steeldk');b.face([(c,.4,CZ),(c,0,CZ),(c,0,CZ+2.5),(c,.4,CZ+2.5)],'zfit_steeldk');b.face([(a,.4,CZ+2.5),(c,.4,CZ+2.5),(c,0,CZ+2.5),(a,0,CZ+2.5)],'zfit_steeldk')
            b.box(x0-.06,x1+.06,y0-.06,y1+.06,zt,zt+.14,'zfit_steel','')
        x0,x1,y0,y1=LK.L_CHILL;b.box(x0,x1,y0,y1,CZ,CZ+6.4,'zfit_chill','b');b.box(x0-.03,x1+.03,y0-.03,y1+.03,CZ+.15,CZ+1.6,'zfit_louw','bt')
        if LV>0:
            for j in range(1,5):b.box(x0-.02,x1+.02,y0-.02,y1+.02,CZ+1.6+.96*j-.012,CZ+1.6+.96*j+.012,'zfit_col4','')
            for q in(0,1/3,2/3,1):
                for w in(x0,x1):y=y0+(y1-y0)*q;b.box(w-.03,w+.03,y-.02,y+.02,CZ+1.6,CZ+6.4,'zfit_col4','b')
            for j in range(13):b.box(x0-.05,x1+.05,y0-.05,y1+.05,CZ+.22+.105*j,CZ+.25+.105*j,'zfit_chill','')
    # ================= hall over the east road, 2 floors on columns [E] [P]
    hx0,hx1,hy0,hy1,zb,zt=XE,142.2,Y0,-7.8,7.0,16.0
    b.face([(hx0,hy1,zb),(hx1,hy1,zb),(hx1,hy0,zb),(hx0,hy0,zb)],'zfit_soffit');b.face([(hx0,hy0,zt),(hx1,hy0,zt),(hx1,hy1,zt),(hx0,hy1,zt)],'roof_pale')
    for p,q_ in(((hx0,hy0),(hx1,hy0)),((hx1,hy1),(hx0,hy1)),((hx1,hy0),(hx1,hy1))):
        with edge(b,p,q_):
            L=math.dist(p,q_);b.face([(0,0,zb),(L,0,zb),(L,0,zb+.9),(0,0,zb+.9)],'zfit_steeldk');b.face([(0,0,zb+.9),(L,0,zb+.9),(L,0,zt-.7),(0,0,zt-.7)],'zfit_hallgl');b.face([(0,0,zt-.7),(L,0,zt-.7),(L,0,zt),(0,0,zt)],'zfit_steeldk')
            if LV>=0 and p[1]==q_[1]:
                n=round(L/2.1)
                for i in range(n+1) if LV>0 else range(0,n+1,3):
                    x=min(max(L*i/n,.12),L-.12);b.box(x-.12,x+.12,-.62,0,zb-.25,zt+.35,'zfit_steel','n' if LV>0 else 'nbt')
                for z in((zb+.9,zb+3.0,zb+4.4,zb+6.2,zt-.7) if LV>0 else (zb+4.4,)):b.box(0,L,-.14,0,z-.06,z+.06,'zfit_steeldk','n')
                b.box(0,L,-.5,0,zb-.05,zb+.18,'zfit_steel','n');b.box(0,L,-.5,0,zt-.05,zt+.18,'zfit_steel','n')
    for x in(112.,120.5,129.5,138.5):
        for y in(-34.,-25.,-16.6,-8.6) if x in(120.5,129.5) else(-34.,-25.):b.box(x-.6,x+.6,y-.45,y+.45,0,zb,M,'bt')
    for x0,x1 in((110.4,116.2),(135.6,140.8)):
        q=R(x0,x1,-16.4,-8.8)
        for p,r,L in edges(q):
            with edge(b,p,r):fac(b,L,0,zb,[(.05,3.1,[(L/2-1.,L/2+1.,st(nx=2,tz=(.8,),rev=.3))])] if p[1]==-16.4 and r[1]==-16.4 else [],M,J)
    # ================= garage ramps, vent shafts, columns of light, flower boxes, bins, stone
    for r in LK.L_RAMPS:ramp(b,*r)
    for v in LK.L_VENT:vent(b,*v)
    for x,y in LK.L_LAMPS:lampcol(b,x,y,.87 if x<-44 and y>-30 and x>-48 else 0)
    for x,y in((126.9,8.5),(126.9,27.3)):planter(b,x,y,90)
    # ================= west forecourt: bridge, platform, two flights, two steps to the pavement; terraces and garden courts at the sides [W1] [W2] [G] [B]
    y0,y1=LK.L_STEP;yb0,yb1=LK.L_PITS[0][3],LK.L_PITS[1][2];GS='g_granite';h=.145;SL='g_slab_granite'
    if LV<0:
        for (a,c),z in(((-45.7,-41.4),F),((-49.,-47.),.87),((-54.,-50.4),.29)):b.face([(a,y0,z),(c,y0,z),(c,y1,z),(a,y1,z)],'granite')
        for a,c,z0,z1 in((-47.,-45.7,.87,F),(-50.4,-49.,.29,.87),(-54.5,-54.,0,.29)):b.face([(a,y0,z0),(c,y0,z1),(c,y1,z1),(a,y1,z0)],'granite')
    else:
        N=[]                                                 # (x of the riser, level above it) from the pavement up
        for i in range(2):N.append((-54.42+.42*i,h*(i+1)))
        for i in range(4):N.append((-50.35+.45*i,h*(i+3)))
        for i in range(4):N.append((-46.96+.42*i,h*(i+7)))
        for i,(x,z) in enumerate(N):
            xn=N[i+1][0] if i<9 else -41.4;m=SL if xn-x>1 else GS;b.face([(x,y1,z-h),(x,y0,z-h),(x,y0,z),(x,y1,z)],'zfit_riser')
            if xn-x>1 and LV>0:b.face([(x,y0,z),(x+.36,y0,z),(x+.36,y1,z),(x,y1,z)],GS);b.face([(x+.36,y0,z),(xn,y0,z),(xn,y1,z),(x+.36,y1,z)],m)
            else:b.face([(x,y0,z),(xn,y0,z),(xn,y1,z),(x,y1,z)],m)
            for y,s_ in((y0,-1),(y1,1)):t=[(x,y,-.05),(xn,y,-.05),(xn,y,z),(x,y,z)];b.face(t if s_<0 else t[::-1],GS)
            if LV>1:b.face([(x-.004,y1,z-.03),(x-.004,y0,z-.03),(x-.004,y0,z-.022),(x-.004,y1,z-.022)],'zfit_lskjoint')
    b.face([(-59.3,y0,.002),(-54.0,y0,.002),(-54.0,y1,.002),(-59.3,y1,.002)],SL)            # foot of the steps
    b.face([(-41.4,yb0,F),(XR,yb0,F),(XR,yb1,F),(-41.4,yb1,F)],SL)
    # raised garden: level .87 along the wall, sloping down to the pavement; walls and slab path [G]; ends fall to the ground
    gz=lambda x:.87 if x>-48.5 else .87-(-48.5-x)*.078
    def garden(ya,yb_,yend):
        """strips from y=ya (at the steps) to yb_, then sloping to nothing at yend"""
        s_=1 if yb_>ya else -1;xs=[-59.3,-52.5,-49.1,-48.5,-47.35,-45.9,-45.0,-44.4];Zs=[.03,gz(-52.5),gz(-49.1),.87,.87,.87,.87,.87]
        for i in range(7):
            m='g_slab_granite' if i==4 else 'g_lawn';a,c=xs[i],xs[i+1];za,zc=Zs[i],Zs[i+1]
            for u,v,k in((ya,yb_,1.),(yb_,yend,0.)):
                q=[(a,u,za),(c,u,zc),(c,v,zc if k else .03),(a,v,za if k else .03)];b.face(q if (v>u) else q[::-1],m)
        for i in range(7):                                   # the garden's edge above the steps
            q=[(xs[i],ya,-.05),(xs[i+1],ya,-.05),(xs[i+1],ya,Zs[i+1]),(xs[i],ya,Zs[i])];b.face(q if s_>0 else q[::-1],GS if LV>=0 else 'granite')
        if LV>=0:
            for x,z in((-52.55,gz(-52.5)),(-49.1,gz(-49.1))):b.box(x-.07,x+.07,min(ya,yb_),max(ya,yb_),z-.2,z+.05,GS,'b')      # granite edgings in the lawn
            yw=YB if s_>0 else YA
            b.box(-45.12,-44.92,min(ya,yw),max(ya,yw),.6,1.05,GS,'b');b.box(-44.5,-44.3,min(ya,yw),max(ya,yw),.6,1.3,GS,'b')                                    # two low walls
        # bed between the walls and the edge of the garden court, roses on it
        yw=YB if s_>0 else YA;xw=-44.5 if LV>=0 else -44.3;q=[(-44.92,ya,1.0),(xw,ya,1.0),(xw,yw,1.0),(-44.92,yw,1.0)];b.face(q if s_>0 else q[::-1],'g_lawn');xb=-41.4
        q=[(-44.3,ya,1.25),(-43.25,ya,1.42),(-43.25,yw,1.42),(-44.3,yw,1.25)];b.face(q if s_>0 else q[::-1],'g_lawn');q=[(-43.25,ya,1.42),(xb,ya,1.42),(xb,yw,1.42),(-43.25,yw,1.42)];b.face(q if s_>0 else q[::-1],'g_soil')
        # beyond the court the lawn meets the wall of the arm
        for u,v,k in((yw,yb_,1),(yb_,yend,0)):q=[(-44.4,u,.87),(X0,u,.87),(X0,v,.87 if k else .03),(-44.4,v,.87 if k else .03)];b.face(q if v>u else q[::-1],'g_lawn')
        e=(-45.12,X0) if LV>=0 else (-44.92,X0);t=[(e[0],yw,.8),(e[1],yw,.8),(e[1],yw,1.42),(-44.3,yw,1.3),(e[0],yw,1.0)];b.face(t if s_<0 else t[::-1],GS)
    garden(y0,-27.,-33.);garden(y1,45.,51.)
    for a,c,e,g in LK.L_PITS:                                # planted steps going down to the windows of the basement
        lev=[(a,-38.9,-.1),(-38.9,-36.2,-1.05),(-36.2,-33.4,-2.0),(-33.4,c,-3.0)];zp=1.45
        for i,(x0,x1,z) in enumerate(lev):
            m='g_lawn_dark' if i<3 else SL;b.face([(x0,e,z),(x1,e,z),(x1,g,z),(x0,g,z)],m)
            w=-1 if i==0 else x0;b.face([(x0,e,z),(x0,g,z),(x0,g,zp),(x0,e,zp)],'conc' if i==0 else GS);zp=z+.0
            if i<3 and LV>=0:b.box(x1-.25,x1,e,g,z,z+.18,GS,'bsn')
        ib=g if g<yc else e                                  # the bridge side
        q=[(a,ib,-3.),(c,ib,-3.),(c,ib,F),(a,ib,F)];b.face(q if ib==g else q[::-1],'zfit_ggrey')
        b.box(a-.3,a,e,g,F-.05,F+.12,GS,'b') if LV>=0 else None
    with b.at(XR,yc+.15,0,-90):porch(b,F)
    if LV>=0:
        for x,y,z in((-47.7,19.85,.87),(-47.7,5.6,.87),(-52.2,5.6,.5),(-52.2,19.85,.5)):sqbin(b,x,y,z,8)
        sqbin(b,-42.9,8.1,F,0)
        for a,c in((5.95,7.75),(17.75,19.45)):          # beds with the clipped balls at both ends of the platform [W1] [W2]
            b.box(-45.0,-42.6,a,c,F-.1,F+.10,GS,'b');b.face([(-44.88,a+.12,F+.11),(-42.72,a+.12,F+.11),(-42.72,c-.12,F+.11),(-44.88,c-.12,F+.11)],'g_lawn')
        for y,h_,w_ in((19.5,5.6,1.15),(23.4,6.2,1.7),(6.0,5.6,1.5),(2.2,6.2,1.7)):ptree(b,-43.5,y,1.38,h_,rn,w_)
        grass(b,[(-47.95-.45*(i%2)+rn.uniform(-.12,.12),4.9-.33*i,.87) for i in range(54)]+[(-47.95-.45*(i%2),20.7+.35*i,.87) for i in range(12)],1.15,rn,34)      # long grass beside the path [G] [W1]
        grass(b,[(58.+.62*i,62.6-.55*(i%2)+rn.uniform(-.15,.15),.05) for i in range(78)],.62,rn,20)                    # iris in the verge [NE]
        boulder(b,-55.6,-.3,gz(-55.6)-.02,-90+1.)
def porch(b,F):
    """steel entrance porch in the frame of the west wall: 17.7 m long, 8.8 m wide, eaves 6.5 m and ridge 8.4 m above the street, solved from both photos [W1] [W2]"""
    Ln=17.7;W=4.4;S,D='zfit_steel','zfit_steeldk';zs=F+5.05
    for i,y in enumerate((-17.0,-12.55,-8.1,-3.65)):
        for e in(-1,1):b.box(e*4.13-.27,e*4.13+.27,y-.4,y+.4,F,zs+.1,D,'bt')
    # fascia ring with a bevelled lower edge
    ring=[(-W,-Ln),(W,-Ln),(W,-.05),(-W,-.05)];b.sweep(ring,[(-.55,zs),(-.1,zs),(0,zs+.18),(0,zs+.82),(-.12,zs+.86),(-.55,zs+.86),(-.55,zs)],S,True)
    # shallow pitched ribbed glass roof
    zr=zs+.82;h=1.0;a,c=-W+.5,W-.5
    for e in(-1,1):
        q=[(0,-Ln+.4,zr+h),(0,-.1,zr+h),(e*(W-.5),-.1,zr+.02),(e*(W-.5),-Ln+.4,zr+.02)];b.face(q if e<0 else q[::-1],'zfit_canglass');b.face([(x,y,z-.04) for x,y,z in (q[::-1] if e<0 else q)],'zfit_canlit')
        f=[(0,-Ln+.4,zr+h-.04),(e*(W-.5),-Ln+.4,zr-.02),(e*(W-.5),-Ln+.4,zr+.02),(0,-Ln+.4,zr+h)];b.face(f if e>0 else f[::-1],S)
        if LV>0:
            n=62 if LV>1 else 24
            for j in range(n):
                y=-Ln+.5+(Ln-.7)*j/n;p=(0,zr+h-.1);r=(e*(W-.5),zr-.1);t=.045
                f=[(p[0],y,p[1]),(p[0],y+t*2,p[1]),(r[0],y+t*2,r[1]),(r[0],y,r[1])];b.face(f[::-1] if e<0 else f,S)
    if LV>=0:
        for j in range(9 if LV>0 else 0):
            y=-Ln+1.3+(Ln-1.9)*j/8;n=6 if LV>1 else 3;A=[(a+(c-a)*k/n,zs+.12+.42*math.sin(math.pi*k/n)) for k in range(n+1)];U=[(x,zr+h*(1-abs(x)/(W-.5))-.13) for x,_ in A]          # deep cross beams with an arched lower edge [W1]
            for s_ in(-1,1):
                for k in range(n):
                    g=[(A[k][0],y+s_*.09,A[k][1]),(A[k+1][0],y+s_*.09,A[k+1][1]),(U[k+1][0],y+s_*.09,max(U[k+1][1],A[k+1][1])),(U[k][0],y+s_*.09,max(U[k][1],A[k][1]))];b.face(g if s_<0 else g[::-1],D)
            for k in range(n):b.face([(A[k][0],y+.09,A[k][1]),(A[k+1][0],y+.09,A[k+1][1]),(A[k+1][0],y-.09,A[k+1][1]),(A[k][0],y-.09,A[k][1])],D)
        # gable truss over the front fascia
        for e in(-1,1):
            q=[(e*3.7,-Ln+.13,zs+.86),(e*3.3,-Ln+.13,zs+.86),(0,-Ln+.13,zs+1.77),(0,-Ln+.13,zs+1.92)];b.face(q if e<0 else q[::-1],S);b.face([(x,-Ln+.3,z) for x,_,z in (q[::-1] if e<0 else q)],S);u=[q[0],q[3],(0,-Ln+.3,zs+1.92),(e*3.7,-Ln+.3,zs+.86)];b.face(u if e<0 else u[::-1],S);w_=[q[1],q[2],(0,-Ln+.3,zs+1.77),(e*3.3,-Ln+.3,zs+.86)];b.face(w_ if e>0 else w_[::-1],S)
            for k in range(1,13 if LV>0 else 5):x=e*3.2*k/(13 if LV>0 else 5);z=zs+1.77-.91*abs(x)/3.3;b.box(x-.03,x+.03,-Ln+.16,-Ln+.28,zs+.86,z,S,'bt')
        b.box(-.06,.06,-Ln+.14,-Ln+.3,zs+.86,zs+1.82,S,'b')
        text(b,'李兆基科技大楼',0,-Ln,zs+.47,.38,'zfit_bronze',SONG,.05,1.6);text(b,'Lee Shau Kee Science and Technology Building',0,-Ln,zs+.17,.27,'zfit_bronze',LAT,.04,1.0)
        if LV>0:
            for x in(-2.95,2.95):b.box(x-.015,x+.015,-Ln-.03,-Ln,zs+.12,zs+.78,D,'n')
        vtext(b,'清华大学机械工程学院',-4.13,-17.41,F+4.35,.34,.40,'zfit_brass',SONG,.04);vtext(b,'材料学院材料加工技术研究所',4.13,-17.41,F+4.35,.28,.33,'zfit_brass',SONG,.04)
        for e in(-1,1):   # glass balustrades between the piers
            for y in(-14.78,-10.33,-5.88):b.box(e*4.13-.02,e*4.13+.02,y-1.8,y+1.8,F+.12,F+.95,'glass_c','');b.box(e*4.13-.05,e*4.13+.05,y-1.82,y+1.82,F+.98,F+1.06,S,'')
# ------------------------------------------------------------------ FIT
def fit(s):
    b=s.b;M='zfit_fitstone';J=(.62,1.12,'zfit_fitjoint');G0=3.6;H=3.8;BA=1.2;T=G0+5*H+1.9;T4=G0+4*H+1.9
    main=[(-42.6,-1.7),(-42.6,-34.7),(31,-34.7),(31,-24.7),(38.9,-24.7),(38.9,-17),(47.9,-17),(47.9,-9.5),(55.4,-9.5),(55.4,54.6),(-42.6,54.6),(-42.6,32.5),(41.7,32.5),(41.7,-1.7)]
    ends=([(-50.1,-1.7),(-50.1,-23.1),(-42.6,-23.1),(-42.6,-1.7)],[(-50.1,54.6),(-50.1,32.5),(-42.6,32.5),(-42.6,54.6)])
    def bands(q,n,top,skip=()):
        E=edges(q)
        for i,(p,r,L) in enumerate(E):
            if i in skip:continue
            tn=lambda a,c,d:(c[0]-a[0])*(d[1]-c[1])-(c[1]-a[1])*(d[0]-c[0])>0;e0=.3 if tn(q[i-1],p,r) else -.3;e1=L-.3 if tn(p,r,q[(i+2)%len(q)]) else L+.3
            if abs(p[1]-r[1])<.01:   # flush joints between the main bar and its lower west ends
                if abs(p[0]+42.6)<.01 and p[1]>-34:e0=0
                if abs(r[0]+42.6)<.01 and r[1]>-34:e1=L
            if q is main and i in(0,10):continue
            with edge(b,p,r):
                sp=[(G0+k*H,G0+k*H+BA) for k in range(n)]+[(G0+n*H,top-(.16 if LV>0 else 0))]
                for a,c in sp:fac(b,L,a,c,[],M,(((c-a)/3 if c-a>1.5 else 50),J[1],J[2]))
                for k in range(n):
                    a,c=G0+k*H+BA,G0+(k+1)*H;y=.3;b.face([(e0,y,a),(e1,y,a),(e1,y,c),(e0,y,c)],rnd.choice(('zfit_sky','zfit_sky','glass_b')))
                    b.face([(0,0,a),(L,0,a),(e1,y,a),(e0,y,a)],M);b.face([(0,0,c),(e0,y,c),(e1,y,c),(L,0,c)],M)
                    if LV>0:
                        m_=max(1,round(L/2.24))
                        for j in range(m_+1):x=min(e1-.03,max(e0+.03,e0+(e1-e0)*j/m_));b.box(x-.03,x+.03,y-.06,y,a,c,'frame_dark','nbt') if LV>1 else b.face([(x-.03,y-.02,a),(x+.03,y-.02,a),(x+.03,y-.02,c),(x-.03,y-.02,c)],'frame_dark')
                        b.face([(e0,y-.025,a+.62),(e1,y-.025,a+.62),(e1,y-.025,a+.68),(e0,y-.025,a+.68)],'frame_dark')
                if LV>=0:
                    # bracket fins that carry the blades
                    nb=5 if LV>0 else 3
                    for k in range(n):
                        for j in range(nb):
                            z=G0+k*H+BA+(H-BA)*(j+.5)/nb
                            b.box(-.02 if LV>0 else 0,L+.02 if LV>0 else L,-.16,.14 if LV>0 else -.05,z-.035 if LV>0 else z-.05,z+.035 if LV>0 else z+.05,'zfit_blade','' if LV>0 else 'nwe')
        b.fill([(x,y,top-1.25) for x,y in q],'zfit_roofbeige');coping(b,q,top,top-1.25,M)
        # ground floor: dark glass set back behind square granite piers, granite soffit
        b.fill([(x,y,G0) for x,y in q][::-1],M)
        for i,(p,r,L) in enumerate(E):
            if i in skip or (q is main and i in(0,10)):continue
            with edge(b,p,r):
                # the glass line runs between the set-back lines of the neighbours
                def turn(a,c,d):return (c[0]-a[0])*(d[1]-c[1])-(c[1]-a[1])*(d[0]-c[0])>0
                k=len(q);d=1.3;xa=d if turn(q[i-1],p,r) else -d;xb=L-d if turn(p,r,q[(i+2)%k]) else L+d
                if abs(p[0]+42.6)<.01 and p[1]>-34:xa=0
                if abs(r[0]+42.6)<.01 and r[1]>-34:xb=L
                b.face([(xa,d,0),(xb,d,0),(xb,d,G0),(xa,d,G0)],'glass')
                if LV>0:
                    m_=max(1,round((xb-xa)/2.4))
                    for j in range(m_+1):x=xa+(xb-xa)*j/m_;b.box(x-.04,x+.04,d-.08,d,0,G0,'frame_dark','nbt')
                    b.box(xa,xb,d-.08,d,2.5,2.6,'frame_dark','nwe');b.box(xa,xb,d-.12,d,0,.45,M,'nb')
                n_=max(1,round(L/8.2))
                for j in range(n_+1):x=min(L-.55,max(.55,L*j/n_));b.box(x-.55,x+.55,.002,1.1,0,G0,M,'bt') if j<n_ or not turn(p,r,q[(i+2)%k]) else 0
    bands(main,5,T);bands(ends[0],4,T4,(2,));bands(ends[1],4,T4,(2,))
    for ya,yb in((-23.1,-1.7),(32.5,54.6)):   # wall of the main bar above the lower west ends
        with edge(b,(-42.6,yb),(-42.6,ya)):fac(b,yb-ya,T4-1.25,T-.16,[(G0+4*H+BA,G0+5*H,[(1,yb-ya-1,st(nx=8,rev=.3,g=('zfit_sky',)))])],M)
    # west side of the south bar beyond the end block, x=-42.6, y -34.7..-23.1
    with edge(b,(-42.6,-23.1),(-42.6,-34.7)):
        L=11.6
        b.face([(L,.01,0),(L-1.3,.01,0),(L-1.3,.01,G0),(L,.01,G0)],M)
        for k in range(5):b.face([(L+.01,0,G0+k*H+BA),(L+.01,.3,G0+k*H+BA),(L+.01,.3,G0+(k+1)*H),(L+.01,0,G0+(k+1)*H)],M)
        fac(b,L,0,T-.16,[(G0+k*H+BA,G0+(k+1)*H,[(0,L,st(nx=5,rev=.3,g=('zfit_sky','glass_b'),lou=5 if LV>0 else 0,fr='frame_al',ld=.2))]) for k in range(5)],M,J)
    # roof: north bar well and head, south atrium pergola, plant deck
    z=T-1.25
    pent(b,-40,-30,33.5+1,40,z,3.2,M,'zfit_roofbeige')
    if LV>=0:
        b.box(-34.6,24.8,-15,-3.2,z,z+.5,'zfit_fitstone','bt');b.face([(-34.6,-15,z+.5),(6,-15,z+.5),(6,-3.2,z+.5),(-34.6,-3.2,z+.5)],'skylight');b.face([(6,-15,z+.5),(24.8,-15,z+.5),(24.8,-3.2,z+.5),(6,-3.2,z+.5)],'roof_dark')
        zp=z+3.4
        for i in range(11):x=-34.3+4.0*i;b.box(x-.16,x+.16,-15,-3.4,zp,zp+.4,'zfit_conc','');[b.box(x-.16,x+.16,y-.16,y+.16,z+.5,zp,'zfit_conc','bt') for y in(-14.8,-3.6)]
        for y in(-14.84,-11,-7.2,-3.56):b.box(-34.5,5.9,y-.15,y+.15,zp+.02,zp+.38,'zfit_conc','')
        for x in(9.5,17):b.box(x-2.4,x+2.4,-11.5,-6,z+.5,z+2.6,'acbox','b');b.cyl(1.0,z+2.6,z+3.0,'grille',x,-8.7,12)
        b.box(-42,-34.8,-15,-3.2,z,z+3.8,M,'b')
        units(b,45,50,-6,2,z,2,3)
    # glazed entrance hall towards Xuetang Road with a white flat roof, oval roof light above it
    x0,x1,y0,y1=-58.7,-31.1,-1.7,29.1;zh=8.0
    W='zfit_whitemetal';b.box(x0-1.6,x1,y0+.02,y1,zh,zh+.7,W,'b');b.face([(x0-1.6,y1,zh),(x1,y1,zh),(x1,y0,zh),(x0-1.6,y0,zh)],W)
    L=y1-y0
    with edge(b,(x0+1.2,y1-.6),(x0+1.2,y0)):
        S=st(nx=12,tz=(.35,.68));glaze(b,0,L-.6,.45,zh,0,S,'glass_b')
        c=L/2;b.box(c-4.2,c+4.2,-2.4,0,3.55,3.95,W,'n');b.box(c-3.6,c+3.6,-1.8,-.02,.45,3.55,'glass_b','nbt') if LV>=0 else 0;doors(b,c-2.4,c+2.4,.45,3.0,-1.83,4,'frame_al')
        for j in range(6):x=.8+(L-2.2)*j/5;b.cyl(.35,.45,zh,W,x,-1.9,12 if LV>0 else 6,False)
        b.box(-.6,L-.6,-3.2,.0,0,.45,'granite','nb');steps(b,c-7,c+7,.45,3,'granite',.34,-3.2-.34)
    with edge(b,(x0+1.2,y0),(-50.1,y0)):glaze(b,0,-51.3-x0,0,zh,.02,st(nx=3,tz=(.4,.7)),'glass_b')
    with edge(b,(x1,y1),(x0+1.2,y1)):glaze(b,0,x1-x0-1.2,.0,zh,.6,st(nx=11,tz=(.4,.7)),'glass_b')
    with edge(b,(x1,y0),(x1,y1)):glaze(b,0,L,0,zh,0,st(nx=12,tz=(.4,.7)),'glass_b')
    cx,cy,ra,rb=-27.4,15.0,13.8,9.2;n=48 if LV>1 else 32 if LV>0 else 16;E_=[(cx+ra*math.cos(2*math.pi*i/n),cy+rb*math.sin(2*math.pi*i/n)) for i in range(n)];zo=13.2
    for i in range(n):
        p,q=E_[i],E_[(i+1)%n];b.face([(*p,0),(*q,0),(*q,zo-1.6),(*p,zo-1.6)],'glass_b',smooth=True);b.face([(*p,zo-1.6),(*q,zo-1.6),(*q,zo),(*p,zo)],W,smooth=True)
        if LV>0:
            with edge(b,p,q):b.box(-.04,.04,-.08,.02,0,zo-1.6,'frame_al','nbt')
    if LV>=0:[b.sweep(E_,[(0,zz),(.09,zz),(.09,zz+.12),(0,zz+.12)],'frame_al',True) for zz in(3.9,zh+.7,)]
    b.sweep(E_,[(0,zo),(-.5,zo),(-.5,zo-.5)],W,True);b.fill([(x,y,zo-.5) for x,y in E_],'skylight')
    if LV>=0:
        for y in(-5.4,-1.8,1.8,5.4):w=ra*math.sqrt(1-(y/rb)**2)-.3;b.box(cx-w,cx+w,cy+y-.3,cy+y+.3,zo-.5,zo+.05,'zfit_conc','b')
        for x in(-10.5,-7,-3.5,0,3.5,7,10.5):w=rb*math.sqrt(1-(x/ra)**2)-.3;b.box(cx+x-.25,cx+x+.25,cy-w,cy+w,zo-.5,zo+.0,'zfit_conc','b')
# ------------------------------------------------------------------ Mingli building (law school)
def mingli(s):
    b=s.b;M='zfit_tile';J=(.35,.35,'zfit_tilejoint') if LV>1 else (1.0,0,'zfit_tilejoint');P='zfit_col';DK='frame_dark'
    def lint(nx,**k):  # window with the deep concrete bar that cuts off the top lights
        def fn(b,xa,xb,za,zb,r):
            zt=za+(zb-za)*.76;glaze(b,xa,xb,za,zt-.1,r,st(nx=nx));glaze(b,xa,xb,zt+.12,zb,r,st(nx=nx),'glass')
            b.box(xa,xb,.03,r,zt-.1,zt+.12,'zfit_conc','n' if LV>0 else 'nbtwe')
        return st(rev=.42,fn=fn,**k) if LV>=0 else st()
    N,WI,W3=lint(1),lint(2),lint(3)
    Y0,Y1=-29.2,15.8;cy=-6.7;F=1.35;XF=28.8;XR=24.2;SO=11.2;T=21.5
    G=lambda side,L,i:[reg(L,z,1.9,1.7,3.6,WI) for z in(2.2,5.8,9.4,13,16.2)[:4 if L else 5]]
    def plain(ztop,zs):return lambda side,L,i:[reg(L,z,1.9,1.8,3.4,WI) for z in zs if z+2.2<ztop]
    # lower part of the centre and the recessed front wall
    b.box(5,XR,Y0,Y1,0,SO,M,'bte')
    # upper two storeys, front towards the axis
    def emb(b,xa,xb,za,zb,r):
        c=(xa+xb)/2;b.face([(xa,r,za),(xb,r,za),(xb,r,zb),(xa,r,zb)],'zfit_sky')
        if LV>=0:
            for x in(-3.6,-2.2,2.2,3.6,-4.9,4.9):b.box(c+x-.04,c+x+.04,r-.08,r,za,zb,DK,'nbt')
            for z in(za+.75,za+2.9,zb-.75):b.box(xa,xb,r-.07,r,z-.04,z+.04,DK,'nwe')
            for x in(-3,-1.2,0,1.2,3):b.box(c+x-.03,c+x+.03,r-.07,r,zb-.75,zb,DK,'nbt');b.box(c+x-.03,c+x+.03,r-.07,r,za,za+.75,DK,'nbt')
            z=(za+zb)/2;n=32 if LV>1 else 16
            def ring(r0,r1,y,m):
                for i in range(n):
                    a,d=2*math.pi*i/n,2*math.pi*(i+1)/n;f=lambda q,t:(c+q*math.cos(t),y,z+q*math.sin(t));b.face([f(r0,a),f(r1,a),f(r1,d),f(r0,d)],m)
            ring(2.02,2.12,r-.1,DK)
            b.fill([(c+1.22*math.cos(2*math.pi*i/n),r-.22,z+1.22*math.sin(2*math.pi*i/n)) for i in range(n)],'white')
            with b.at(c,r-.22,0):b.push(Matrix.Translation((0,0,z))@Matrix.Rotation(math.radians(90),4,'X'));b.lathe([(1.22,-.2),(1.22,0)],DK,n);b.pop()
            y=r-.225;ring(1.12,1.22,y-.002,'ink');ring(.80,.86,y-.002,'ink')
            if LV>0:
                for i in range(18):a=2*math.pi*(i+.5)/18;q=[(.90,a-.07),(1.06,a-.07),(1.06,a+.07),(.90,a+.07)];b.face([(c+u*math.cos(t),y-.002,z+u*math.sin(t)) for u,t in q],'ink')
            B_=lambda x0,x1,z0,z1:b.face([(c+x0,y-.003,z+z0),(c+x1,y-.003,z+z0),(c+x1,y-.003,z+z1),(c+x0,y-.003,z+z1)],'ink')
            B_(-.035,.035,-.45,.55);B_(-.5,.5,.32,.38);B_(-.3,.3,-.52,-.44)
            for e in(-1,1):
                b.face([(c+e*.45-.18,y-.003,z-.08),(c+e*.45+.18,y-.003,z-.08),(c+e*.45,y-.003,z+.32)],'ink');b.face([(c+e*.45-.2,y-.003,z-.08),(c+e*.45-.12,y-.003,z-.2),(c+e*.45+.12,y-.003,z-.2),(c+e*.45+.2,y-.003,z-.08)],'ink')
                B_(e*.62-.1,e*.62+.1,-.52,-.3)
        for e in(-1,1):b.cyl(.62,za,zb,P,c+e*4.1,.72,24 if LV>1 else 12 if LV>=0 else 6,False)
    c0=Y1-Y0;h=c0/2;OF=[(-21,.55),(-19.35,.55),(-17.7,.55),(-15.3,.55),(-13.65,.55),(-12,.55),(-9.6,.55),(-7.9,.55)];O1=[(-20.45,.95),(-18.0,.95),(-14.75,.95),(-12.35,.95),(-8.6,1.3)]
    sym=lambda O,S:[(h+x-w,h+x+w,S(w)) for x,w in O]+[(h-x-w,h-x+w,S(w)) for x,w in O]
    E_=st(rev=1.5,fn=emb)
    # rows with the big emblem opening have to be cut around it, so the wall is built in three pieces
    with edge(b,(XF,Y0),(XF,Y1)):
        r1=(13.3,15.5,None);r2=(16.7,18.7,None);a,c=h-5.9,h+5.9
        for xa,xb in((0,a),(c,c0)):fac(b,xb,SO,T-.16,[(13.3,15.5,[o for o in sym(O1,lambda w:W3 if w>1 else WI) if xa<o[0]<xb]),(16.7,18.7,[o for o in sym(OF,lambda w:N) if xa<o[0]<xb])],M,J,xa)
        fac(b,c,SO,T-.16,[(13.2,19.0,[(a,c,E_)])],M,J,a)
        b.box(a-.3,c+.3,-.08,0,19.0,19.25,'zfit_conc','n')
        b.box(0,c0,-.04,0,SO,SO+.2,M,'n')
    for q,side in(((Y0),'s'),((Y1),'n')):
        p,r=((5,Y0),(XF,Y0)) if side=='s' else ((XF,Y1),(5,Y1));L=XF-5
        with edge(b,p,r):fac(b,L,SO,T-.16,[(16.7,18.7,[(L-3.4,L-2.2,N),(L-1.9+.4,L-.4,N)] if side=='s' else [(.4,1.5,N),(2.2,3.4,N)])],M,J)
    with edge(b,(5,Y1),(5,Y0)):fac(b,c0,SO,T-.16,[reg(c0,14,2,1.8,3.5,WI)],M,J)
    q=R(5,XF,Y0,Y1);b.fill([(x,y,T-1.2) for x,y in q],'roof_mid');coping(b,q,T,T-1.2,M)
    # soffit, coffers, columns, pedestals, steps
    b.face([(XR,Y1,SO),(XF,Y1,SO),(XF,Y0,SO),(XR,Y0,SO)],M)
    if LV>0:
        for y in[cy+v for v in range(-22,23,2)]:b.box(XR,XF-.5,y-.12,y+.12,SO-.28,SO,'zfit_conc','t')
        for x in(XR+1.2,XR+2.4,XR+3.6):b.box(x-.1,x+.1,Y0,Y1,SO-.24,SO,'zfit_conc','t')
    b.box(XF-.6,XF,Y0,Y1,SO-.45,SO+.0,M,'t');C=[-21.6,-15.7,-9.9,-4.1,4.1,9.9,15.7,21.6]
    with b.at(XF-.75,cy,0,90):     # x along the front (north = +x), -y towards the axis
        sg=36 if LV>1 else 18 if LV>0 else 8
        for x in C:
            b.box(x-1.0,x+1.0,-2.75,.9,0,F+.06,'zfit_ped','b');b.lathe([(.80,F+.06),(.80,F+.2),(.74,F+.24),(.76,F+.32),(.72,F+.42),(.60,SO-1.0),(.60,SO-.98),(.66,SO-.93),(.66,SO-.84),(.61,SO-.8),(.61,SO-.62),(.67,SO-.58),(.67,SO-.45)],P,sg,x,0)
        for xa,xb in zip([-22.6]+C,C+[22.6]):
            xa+=1.0;xb-=1.0
            if xb-xa<.8:continue
            for i in range(9):b.box(xa,xb,-3.35+.34*i,-3.35+.34*(i+1) if i<8 else 3.85,0,F*(i+1)/9,'granite','nb')
        b.box(-22.5,22.5,.9,3.85,0,F,'granite','nb')
        for e in(-1,1):b.box(e*22.5-.01,e*22.5+.01,-3,3.85,0,.3,'granite','b')
    # recessed wall: pedimented windows, small twins above, tall glazed entrance
    with edge(b,(XR,Y0),(XR,Y1)):
        big=st(nx=4,tz=(.25,.5,.75),rev=.35);tw=lint(1);ent=st(rev=.45,fn=lambda b,xa,xb,za,zb,r:mentry(b,xa,xb,za,zb,r,F));W_=[]
        for o in(-18.6,-12.8,-7.0,7.0,12.8,18.6):W_.append((h+o-1.7,h+o+1.7,big))
        tops=[(h+o+e-.68,h+o+e+.68,tw) for o in(-18.6,-12.8,-7.0,7.0,12.8,18.6) for e in(-.85,.85)]
        for xa,xb in((0,h-3.7),(h+3.7,c0)):
            fac(b,xb,F,SO,[(F+.45,F+5.9,[o for o in W_ if xa<o[0]<xb]),(F+7.35,F+8.85,[o for o in tops if xa<o[0]<xb])],M,J,xa)
        fac(b,h+3.7,F,SO,[(F+.001,F+6.6,[(h-3.7,h+3.7,ent)])],M,J,h-3.7)
        for o in(-18.6,-12.8,-7.0,7.0,12.8,18.6):segped(b,h+o,F+5.95,1.95,.85,.16)
        segped(b,h,F+8.0,3.1,1.25,.42,True)
        b.box(h-2.55,h+2.55,-.22,0,F+6.65,F+7.75,'zfit_beige','n');b.box(h-2.8,h+2.8,-.34,0,F+7.75,F+8.0,'zfit_beige','n')
        if LV>=0:
            text(b,'明理楼',h-.2,-.22,F+6.95,.62,'zfit_letter',"/System/Library/Fonts/Supplemental/Songti.ttc",.05,1.7)
            for e,w in((-1,.36),(1,.5)):b.box(h+e*4.05-w/2,h+e*4.05+w/2,-.05,0,F+1.6,F+2.2,'zfit_brass','n')
    # the free-standing ring on its square frame
    K='zfit_conc';xa,xb=XF-22.4,XF-.35;ya,yb=cy-11,cy+11;zt=T+2.9
    for p in((xa,xa+.9,ya,yb),(xb-.9,xb,ya,yb)):b.box(*p,zt-1.0,zt,K,'')
    for y in(ya,yb-.9):b.box(xa+.9,xb-.9,y,y+.9,zt-1.0,zt,K,'we')
    for i in range(4):
        v=(yb-ya-.9)*i/3
        for x in(xa,xb-.9):b.box(x,x+.9,ya+v,ya+v+.9,T-1.2,zt-1.0,K,'bt')
        if 0<i<3:
            for y in(ya,yb-.9):q=xa+(xb-xa-.9)*i/3;b.box(q,q+.9,y,y+.9,T-1.2,zt-1.0,K,'bt')
    cx=(xa+xb)/2;n=72 if LV>1 else 48 if LV>0 else 24;b.lathe([(9.95,zt-.9),(10.45,zt-.9),(10.45,zt+1.25),(9.95,zt+1.25),(9.95,zt-.9)],K,n,cx,cy,smooth=False)
    if LV>1:
        g=random.Random(3)    # relief ornament on the outer face
        for i in range(150):
            a=math.radians(i*2.4);z=zt-.75
            while z<zt+1.0:
                w=g.uniform(.10,.19);k=g.uniform(.12,.3);b.push(Matrix.Translation((cx,cy,0))@Matrix.Rotation(a+g.uniform(-.008,.008),4,'Z'));b.box(10.42,10.47+.05*g.random(),-w,w,z,z+k,'zfit_greyband' if g.random()<.45 else K,'w');b.pop();z+=k+g.uniform(.03,.12)
    b.box(8,14,-10,-3,T-1.2,T+1.6,M,'b')
    if LV>0:b.tube((XF-9,cy-4,T-1.2),(XF-9,cy-4,T+12),.05,'steel',6)
    # side blocks and west parts
    blk(b,R(5,25,Y1,31.3),0,20.6,M,plain(20,(1.8,5.4,9,12.6,16.2)),joint=J);blk(b,R(5.5,25,-48,Y0),0,19.4,M,plain(18.4,(1.8,5.4,9,12.6)),joint=J)
    blk(b,R(-1,5,17.5,30.5),0,9,M,plain(9,(1.8,5.4)),skip=(1,3));blk(b,R(-21.3,-1,16.9,31.3),0,13.4,M,plain(13.4,(1.8,5.4,9)),joint=J)
    blk(b,R(-4.3,5,-20.4,4.4),0,12.5,M,plain(12.5,(1.8,5.4,9)),joint=J,skip=(1,),rz=11.6)
    b.box(-3.2,2.6,-19.6,3.6,11.6,12.9,'frame_al','bt');b.face([(-3.2,-19.6,12.9),(2.6,-19.6,12.9),(2.6,3.6,12.9),(-3.2,3.6,12.9)],'skylight')
    if LV>=0:
        for i in range(1,12):y=-19.6+23.2*i/12;b.box(-3.2,2.6,y-.05,y+.05,12.9,12.98,'frame_al','b')
        for x in(-1.7,-.3,1.2):b.box(x-.05,x+.05,-19.6,3.6,12.9,12.97,'frame_al','b')
        pent(b,8,11,21,26,18.9,2.6,'white','roof_pale');s.ac(9,19,18.9,2)
def segped(b,xc,z,hw,rise,dep,big=False):
    """segmental pediment: raised beige arch slab with stepped rim"""
    if LV<0:return
    n=18 if LV>1 else 10;R_=(hw*hw+rise*rise)/(2*rise);A=math.asin(min(1,hw/R_));arc=lambda k:[(xc+(R_+k)*math.sin(A-2*A*i/n),z+rise-R_+(R_+k)*math.cos(A-2*A*i/n)) for i in range(n+1)]
    a=arc(0);y=-dep*.45
    b.fill([(x,y,q) for x,q in [(xc-hw,z),(xc+hw,z)]+a[1:-1]],'zfit_beige')
    for k0,k1,y in((-.0,.18,-dep*.75),(.18,.36,-dep)):
        p,q=arc(k0),arc(k1)
        for i in range(n):
            b.face([(p[i+1][0],y,p[i+1][1]),(p[i][0],y,p[i][1]),(q[i][0],y,q[i][1]),(q[i+1][0],y,q[i+1][1])],'zfit_beige');b.face([(p[i][0],y,p[i][1]),(p[i+1][0],y,p[i+1][1]),(p[i+1][0],0,p[i+1][1]),(p[i][0],0,p[i][1])],'zfit_beige')
            b.face([(q[i+1][0],y,q[i+1][1]),(q[i][0],y,q[i][1]),(q[i][0],0,q[i][1]),(q[i+1][0],0,q[i+1][1])],'zfit_beige')
        for u,v,e in((p[0],q[0],1),(p[-1],q[-1],-1)):f=[(u[0],y,u[1]),(u[0],0,u[1]),(v[0],0,v[1]),(v[0],y,v[1])];b.face(f if e>0 else f[::-1],'zfit_beige')
    b.box(xc-hw-.25,xc+hw+.25,-dep,0,z-.14,z,'zfit_beige','n')
def mentry(b,xa,xb,za,zb,r,F):
    c=(xa+xb)/2;D='frame_dark'
    for x0,x1 in((xa,c-2.75),(c+2.75,xb)):glaze(b,x0,x1,F,zb,r,st(nx=1,tz=(.25,.5,.75)),'glass')
    # grey stone frame around the glazed doorway
    b.box(c-2.75,c-2.3,-.12,r,F,zb,'zfit_col','nb');b.box(c+2.3,c+2.75,-.12,r,F,zb,'zfit_col','nb');b.box(c-2.3,c+2.3,-.12,r,zb-.4,zb,'zfit_col','nwe')
    glaze(b,c-2.3,c+2.3,F,zb-.4,r-.05,st(nx=4,tz=(.40,.54,.68,.83)),'glass')
    if LV>=0:
        for x in(c-.05,):b.box(c-1.15,c+1.15,r-.2,r-.05,F,F+2.45,D,'nb');b.face([(c-1.05,r-.21,F+.08),(c+1.05,r-.21,F+.08),(c+1.05,r-.21,F+2.35),(c-1.05,r-.21,F+2.35)],'glass')
        b.box(c-.04,c+.04,r-.25,r-.2,F,F+2.4,D,'nb')
        for e in(-1,1):b.box(c+e*.2-.02,c+e*.2+.02,r-.3,r-.26,F+.8,F+1.6,'steel','')
# ------------------------------------------------------------------ Energy science buildings
def nk_style(**k):return style(**{**dict(bay=3.4,w=1.9,h=2.1,sill=.85,cols=3,rows=2,fr='zfit_brown',sm='conc',lint=None,ac=.22,rev=.2,curt=.2),**k})
def nengkeA(s):
    b=s.b;M='zfit_wash';H=[3.7,3.6,3.6,3.6];S=nk_style();xc=-7.4;w=3.65;yb=-9.0-1.0
    s.mass(R(-24.2,36.2,-9,6),H,M,S,('flat','roof_mid',.7,'conc'),pl=.6,plm='zfit_wash',str_=(),doors=[])
    T=15.1
    # entrance bay: door, ochre arch with the three plaques, plain window bay above (photo)
    s.M.append(dict(q=R(xc-w,xc+w,yb,-9.0+.01),z=0,top=T+.7,roof=None,m=M,st=[],S=[None],pl=0,lv=s.lv,doors=(),str=(),strm='conc',plm='conc',brk=0,blank='nsew',cor=None))
    with b.at(xc,yb,0):
        D=1.0;Fz=.6
        def dr(b,xa,xb,za,zb,r):
            doors(b,xa,xb,za,zb,r,6,'zfit_brown','glass',1.1)
        fac(b,w,0,4.05,[(Fz,3.95,[(-2.2,2.2,st(rev=.55,fn=dr,sill=None))])],M,None,-w)
        for e in(-1,1):b.box(e*w-.0 if e<0 else w-.0,e*w,0,D,0,T,M) if 0 else b.face([(e*w,0,0),(e*w,D,0),(e*w,D,T+.7),(e*w,0,T+.7)][::e],M)
        # ochre slab 0.35 proud with round arch
        y=-.35;z0,z1=4.05,9.5;zs=5.15;n=20 if LV>1 else 12 if LV>=0 else 6;ar=arch(-2.12,2.12,z0+.001,zs,n);O='zfit_ochre'
        L=[(-w-.12,z0),(-2.12,z0)]+[p for p in ar[2:]][::-1]+[(2.12,z0),(w+.12,z0),(w+.12,z1),(-w-.12,z1)]
        b.fill([(x,y,z) for x,z in L],O)
        for p,q in zip(L[1:-3],L[2:-3]):b.face([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],.45,q[1]),(p[0],.45,p[1])][::-1],O)
        b.box(-w-.12,w+.12,y,0,z1-.001,z1,O,'nbswe');b.face([(-w-.12,y,z0),(-w-.12,0,z0),(-2.12,0,z0),(-2.12,y,z0)],O);b.face([(2.12,y,z0),(2.12,0,z0),(w+.12,0,z0),(w+.12,y,z0)],O)
        for e in(-1,1):b.face([(e*(w+.12),y,z0),(e*(w+.12),.95,z0),(e*(w+.12),.95,z1),(e*(w+.12),y,z1)][::e],O)
        wz=z0+.65;aw=arch(-2.0,2.0,wz,zs,n);b.box(-2.12,2.12,-.15,.44,z0-.1,wz,M,'nwe')
        if LV>=0:window(b,aw,.32,'zfit_brown',4,3,.07,.05,.07,'glass_b')
        else:b.fill([(x,.3,z) for x,z in aw],'glass')
        # upper bay
        rows=[(9.9,11.9,[(-1.9,1.9,st(nx=4,tz=(.68,),fr='zfit_brown',rev=.25))]),(12.7,14.5,[(-1.9,1.9,st(nx=4,tz=(.68,),fr='zfit_brown',rev=.25))])]
        fac(b,w,z1,T+.7,rows,M,None,-w);b.face([(-w,0,T+.7),(w,0,T+.7),(w,D+.3,T+.7),(-w,D+.3,T+.7)],'conc')
        if LV>=0:
            for t,x,z,r in(('能',-2.05,7.25,-32),('科',0,8.0,0),('楼',2.05,7.25,32)):
                b.push(Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(r),4,'Y'));b.box(-.36,.36,-.05,0,-.6,.6,'white','');text(b,t,0,-.05,-.33,.72,'gold','/System/Library/Fonts/STHeiti Medium.ttc',.04)
                if LV>1:
                    for u in(-.29,.29):
                        for v in(-.53,.53):b.box(u-.025,u+.025,-.075,-.05,v-.025,v+.025,'steel','n')
                b.pop()
            for e in(-1,1):b.box(e*2.95-.42,e*2.95+.42,-.05,0,1.65,3.1,'zfit_brass','n');b.box(e*3.45-.07,e*3.45+.07,-.14,0,2.5,3.0,'white','n')
        for i in range(4):b.box(-3.9-.3*(3-i),3.9+.3*(3-i),-1.6-.36*(3-i),-1.6-.36*(2-i) if i<3 else -.0,0,Fz*(i+1)/4,'granite','nb' if i==3 else 'b')
    s.head(-13.5,-2.6,-2.5,5,T,3.2,M,'roof_mid')
    if LV>=0:s.clutter(R(4,34,-7,4),T,4)
def nengkeBC(s):
    """block B and the ring segment C round a glazed rotunda (no photo: storeys and windows assumed)"""
    b=s.b;M='zfit_wash';S=nk_style();H=[3.6]*3
    s.mass(R(-33.7,-7,-5.7,10.9),H,M,S,('flat','roof_mid',.7,'conc'),pl=.5,plm=M,doors=[('s',-20,'canopy',2.4,2.6)]);T=.5+10.8;s.head(-26,-14,1.5,9,T,2.8,M,'roof_mid')
    cx,cy=5.6,-2.2;ro,ri=16.4,9.4;a0,a1=-54,142;n=28 if LV>0 else 14;P_=lambda r,a:(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)));o=[P_(ro,a0+(a1-a0)*i/n) for i in range(n+1)];q=o+[P_(ri,a1-(a1-a0)*i/n) for i in range(n+1)]
    W=st(nx=2,tz=(.68,),fr='zfit_brown',rev=.2);tp=T+.7
    blk(b,q,0,tp,M,lambda side,L,i:[(1.4+3.6*k,3.5+3.6*k,[(L*.5-.72,L*.5+.72,W)]) for k in range(3)] if i<n and (LV>0 or 1) else [],rz=T,cap='conc')
    blk(b,R(-7,-3.6,1,8.5),0,8,M,lambda side,L,i:[(1,7,[(.4,L-.4,st(nx=2,tz=(.33,.66),fr='zfit_brown'))])] if side in'sn' else [],skip=(1,3))
    zd=8.6;sg=40 if LV>1 else 24 if LV>=0 else 12
    b.lathe([(8.6,0),(8.6,zd-1)],'glass_b',sg,cx,cy);b.lathe([(8.6,zd-1),(8.95,zd-1),(8.95,zd),(8.4,zd),(8.4,zd-.1)],'zfit_whitemetal',sg,cx,cy,smooth=False);b.lathe([(8.4,zd-.1),(6,zd+.7),(3,zd+1.2),(0,zd+1.4)],'skylight',sg,cx,cy)
    if LV>0:
        for i in range(24):
            a=2*math.pi*i/24;b.push(Matrix.Translation((cx,cy,0))@Matrix.Rotation(a,4,'Z'));b.box(8.58,8.68,-.05,.05,0,zd-1,'frame_al','wbt')
            for (r0,z0),(r1,z1) in zip([(8.4,zd-.06),(6,zd+.74),(3,zd+1.24)],[(6,zd+.74),(3,zd+1.24),(.2,zd+1.44)]):b.face([(r1,-.04,z1),(r0,-.04,z0),(r0,.04,z0),(r1,.04,z1)],'frame_al')
            b.pop()
def nengkeD(s):
    s.mass(ortho(s.fp),[3.6,3.5],'zfit_wash',nk_style(),('flat','roof_mid',.6,'conc'),pl=.4,plm='zfit_wash',doors=[('e',-3,'canopy',2.2,2.5)])
    if LV>=0:s.clutter(ortho(s.fp),7.5,3)
def shed1(s):
    M='render_grey';S=style(bay=4.2,w=2.2,h=1.4,sill=2.2,cols=3,rows=1,fr='frame_al',lint=None,sm=None)
    s.mass(R(-23.2,20.4,-18.6,-5),[5.6],M,S,('flat','roof_mid',.4,'conc'),pl=.3,plm='conc',doors=[('e',-12,'flush',3,3.2)]);s.mass(R(-23.2,8,-5,3.7),[4.4],M,S,('flat','roof_mid',.4,'conc'),pl=.3,plm='conc');s.mass(R(-4.1,18.4,3.7,15.9),[5.6],M,S,('flat','roof_mid',.4,'conc'),pl=.3,plm='conc')
    s.mass(R(8,18.4,-5,3.7),[4.4],M,S,('flat','roof_mid',.3,'conc'),pl=.3,plm='conc')
def shed2(s):
    M='render_grey';S=style(bay=4.2,w=2.2,h=1.4,sill=2.2,cols=3,rows=1,fr='frame_al',lint=None,sm=None);b=s.b
    s.mass(R(-22.1,6,-10.2,6.8),[4.8],M,S,('flat','roof_mid',.4,'conc'),pl=.3,plm='conc',doors=[('s',-10,'flush',2.6,3)]);s.mass(R(6,20.5,-10.2,6.8),[5.6],M,S,('flat','roof_mid',.4,'conc'),pl=.3,plm='conc');s.mass(R(20.5,33.1,-10.2,6.8),[4.8],M,S,('flat','membrane',.3,'conc'),pl=.3,plm='conc')
    b.box(-22.1,6,-13.2,-10.2,3.2,3.3,'zfit_blueroof','n')       # blue sheet-metal lean-to
    if LV>=0:[b.cyl(.06,0,3.2,'steel',x,-13,6,False) for x in(-21.8,-15,-8,-1,5.7)];s.ac(9,-3,5.92,3);b.box(14,20,-1,-.4,6.2,6.8,'steel','')
# ------------------------------------------------------------------ Building 9003 (no photo: skin assumed, plan and roofs from the satellite)
def b9003(s):
    b=s.b;M='zfit_9003';H=[4.4]+[4.1]*4;S=style(bay=3.6,w=2.0,h=2.1,sill=1.0,cols=2,rows=2,fr='frame_al',sm='conc',lint=None,rev=.22,ac=.12);W=dict(pl=.9,plm='granite');F=('flat','roof_mid',.7,'conc')
    if LV<0:
        w=st();f=lambda n:(lambda side,L,i:[reg(L,z,2.1,2.0,3.6,w,.9) for z in [1.9+(4.4+4.1*(k-1) if k else 0) for k in range(n)]] if L>4 else []);T=22.4
        blk(b,[(-79.4,-13.6),(-59.1,-13.6),(-59.1,21.8),(-76.7,21.8),(-76.7,1.2),(-79.4,1.2)],0,T,M,f(5));blk(b,[(58.5,-11.9),(80.3,-11.9),(80.3,4.2),(76.9,4.2),(76.9,28.7),(58.5,28.7)],0,T,M,f(5))
        blk(b,R(-59.1,-22.4,-18.9,-.7),0,T,M,f(5),skip=(1,3));blk(b,R(23.9,58.5,-18.9,-.7),0,T,M,f(5),skip=(1,3));blk(b,R(-22.4,23.9,-21.7,-.7),0,T+3.9,M,f(6));b.box(-20,18,-13,-4,T+2.8,T+5.8,M,'b');b.box(-11.3,1.5,-25.5,-21.7,4.7,5.3,'zfit_conc','n');return
    s.mass([(-79.4,-13.6),(-59.1,-13.6),(-59.1,21.8),(-76.7,21.8),(-76.7,1.2),(-79.4,1.2)],H,M,S,F,**W)
    s.mass([(58.5,-11.9),(80.3,-11.9),(80.3,4.2),(76.9,4.2),(76.9,28.7),(58.5,28.7)],H,M,S,F,**W)
    s.mass(R(-59.1,-22.4,-18.9,-.7),H,M,S,F,**W);s.mass(R(23.9,58.5,-18.9,-.7),H,M,S,F,**W)
    c=s.mass(R(-22.4,23.9,-21.7,-.7),H+[3.9],M,S,F,doors=[('s',-4.9,'flush',7.6,3.3)],**W)
    T=c['top'];s.head(-20,18,-13,-4,T,3,M,'roof_mid')
    # wide steps, flat canopy on two pairs of columns
    with b.at(-4.9,-21.7,0):
        n=6;[b.box(-7-.0,7,-3.6-.34*(n-1-i),-3.6-.34*(n-2-i) if i<n-1 else 0,0,.9*(i+1)/n,'granite','nb') for i in range(n)]
        b.box(-6.4,6.4,-3.8,0,4.7,5.3,'zfit_conc','n')
        for x in(-5.6,-2.9,2.9,5.6):b.box(x-.3,x+.3,-3.5,-2.9,.9,4.7,'zfit_conc','bt')
    if LV>=0:
        for x in(-48,-44.5,-41,-37.5):b.box(x-.6,x+.6,-17,-14,s.M[2]['top'],s.M[2]['top']+1.1,'acbox','b')
        for x in(36,39,42,45,48,51):b.box(x-.7,x+.7,-6,-3.5,s.M[3]['top'],s.M[3]['top']+1.2,'acbox','b')
        for k,q in((0,R(-75,-61,-10,18)),(1,R(61,75,-8,25))):s.clutter(q,s.M[k]['top'],4)
# ------------------------------------------------------------------ not in OSM: LCD building and the triangular tower
def lcd():
    b=B('x_lcd_building');M='zfit_lcd';J=(.6,.6,'zfit_lcdjoint') if LV>1 else (1.2,0,'zfit_lcdjoint');X,Y=770,-735;S5=4.05;G0=5.0;RM='roof_mid'
    BIG=st(nx=5,tz=(.35,),fr='zfit_whitemetal',rev=.22,g=('bronze','glass','bronze'));SL=st(nx=1,tz=(.7,),rev=.25);TA=st(nx=1,rev=.25,g=('glass','bronze'));PR=st(nx=2,tz=(.7,),fr='frame_white',rev=.2);LOG=st(rev=2.2,fn=lambda b,xa,xb,za,zb,r:(glaze(b,xa,xb,za,zb,r,st(nx=3),'glass'),b.box(xa,xb,.1,.16,za+.95,za+1.02,'steel','')) and None)
    z=lambda k:G0+S5*(k-1)        # floor of storey k (ground=0)
    def BD(zz):return [(a+d,a+d+w,'zfit_stripe') for a in zz for d,w in(((0,.12),(.2,.07),(.34,.12)) if LV>0 else ((0,.46),))]
    with b.at():
        L_=lambda x,y:(x-X,y-Y);RR=lambda x0,x1,y0,y1:R(x0-X,x1-X,y0-Y,y1-Y)
        # NW tower on the crossing
        T=G0+4*S5+2.0
        def nw(side,L,i):
            if side=='w':   # north end at x=0
                r=[(z(k)+.6,z(k)+3.2,[(1.3,6.6,BIG),(8.9,9.5,SL),(12.2,12.8,SL)]) for k in range(1,5)]
                r.append((.5,3.9,[(.9,6.6,st(nx=1,rev=.15,g=('glass_c',))),(10.4,13.6,st(nx=3,tz=(.72,),rev=.15,fr='frame_al'))]));return r
            if side=='n':return [(z(k)+.6,z(k)+3.0,[(12.6,13.8,PR)]) for k in range(1,5)]+[(.4,4.2,[(8.2,14.6,st(nx=1,rev=.12,g=('glass_green',)))])]
            return [reg(L,z(k)+.9,2,1.6,3.4,PR) for k in range(1,5)] if side=='s' and 0 else []
        q=RR(739,754.6,-711.3,-693);blk(b,q,0,T,M,nw,joint=J,cap='zfit_stripe',rm=RM,low={0:0},bands=BD([z(k)+1.15 for k in range(1,5)]+[z(1)-.4]))
        with edge(b,L_(739,-693),L_(739,-711.3)):
            b.box(10.2,13.8,-1.3,0,3.95,4.15,'steel','n');b.box(7.4,9.4,-.06,0,2.4,3.0,'zfit_beige','n')
            if LV>0:text(b,'液晶大楼',8.4,-.06,2.55,.34,'zfit_letter',SONG,.03)
        q=RR(740,756,-721,-711.3);blk(b,q,0,T+.9,M,lambda side,L,i:[(z(k)+.3,z(k)+3.4,[(.3,2.6,TA),(3.4,7.3,TA)]) for k in range(1,5)] if side=='w' else [],joint=J,cap='zfit_stripe',rm=RM,bands=BD([z(k)+1.15 for k in range(1,5)]))
        reg3=lambda ks:(lambda side,L,i:[(z(k)+.8,z(k)+3.0,o) for k in ks for o in[[(a+d-.55,a+d+.55,PR) for a in[2+5.2*j for j in range(int((L-2)/5.2)+1)] for d in(0,1.5) if a+d<L-.8]]])
        # north range and the two-storey block along the bicycle shed
        q=RR(756,805.5,-719.5,-703.5);blk(b,q,0,z(4)+1.6,M,reg3((1,2,3)),joint=J,cap='zfit_stripe',rm=RM,bands=BD([z(k)+1.15 for k in(1,2,3)]))
        q=RR(754.6,800,-703.5,-693);blk(b,q,0,z(2)-.2,M,lambda side,L,i:reg3((1,))(side,L,i)+[reg(L,1.2,1.5,1.0,2.6,PR)] if side in'ne' else [],joint=J,skip=(0,3),rm=RM)
        # west side between the towers: glass drum, loggias
        q=RR(741.5,756,-733,-721);blk(b,q,0,z(5)-.6,M,None,joint=J,rm=RM,skip=(2,),bands=BD([z(k)+1.15 for k in(1,2,3)]))
        b.lathe([(2.7,0),(2.7,z(5)+.2)],'bronze',24 if LV>0 else 10,741.8-X,-730-Y)
        for k in range(1,6):b.lathe([(2.72,z(k)-.5),(2.85,z(k)-.5),(2.85,z(k)+.35),(2.72,z(k)+.35)],M,24 if LV>0 else 10,741.8-X,-730-Y,smooth=False)
        b.lathe([(2.7,z(5)+.1),(3.0,z(5)+.1),(3.0,z(5)+1.6),(0,z(5)+1.6)],M,24 if LV>0 else 10,741.8-X,-730-Y,smooth=False)
        q=RR(740.4,747.6,-755,-733);blk(b,q,0,z(4)+.7,M,lambda side,L,i:[(z(3)+.5,z(3)+3.2,[(1+6.8*j,6.6+6.8*j,LOG) for j in range(3)])]+[(z(k)+.8,z(k)+2.8,[(1.2+3.4*j,2.4+3.4*j,PR) for j in range(6)]) for k in(1,2)]+[(1,3.4,[(1.2+3.4*j,2.4+3.4*j,PR) for j in range(6)])] if side=='w' else [],joint=J,rm=RM,skip=(1,),bands=BD([z(k)+1.15 for k in(1,2)]))
        if LV>=0:
            for j in range(4):b.box(740.2-X,740.8-X,-755-Y+6.9*j+.2,-755-Y+6.9*j+.9,z(4)-1.5,z(4)+1.5,M)
        q=RR(747.6,757,-757,-733);blk(b,q,0,z(5)+.8,M,None,joint=J,rm=RM,low={3:z(4)-.4})
        # south range: tall blank tiled block over the forecourt (height solved on Main_gate_of_Tsinghua_University.JPG: 33 m, stripes every 5 m), a slightly lower slab west of it
        T2=33.0;zz=[9.0+4.95*k for k in range(5)];q=RR(745.2,806,-772,-755)
        blk(b,q,0,T2,M,lambda side,L,i:[(z_-1.0,z_+1.2,[(a+d-.55,a+d+.55,PR) for a in[2+5.2*j for j in range(int((L-2)/5.2)+1)] for d in(0,1.5) if a+d<L-.8]) for z_ in zz] if side=='n' else [(z_-1.0,z_+1.2,[(4,5.2,PR),(9,10.2,PR)]) for z_ in zz] if side=='e' else [(.8,4.0,[(14+5*j,17.6+5*j,st(nx=3,tz=(.7,))) for j in range(9)])] if side=='s' else [],joint=J,cap='zfit_stripe',rm=RM,bands=BD([z_-.2 for z_ in zz]))
        q=RR(741.5,745.2,-766,-755);blk(b,q,0,T2-1.8,M,lambda side,L,i:[(z_+.9,z_+2.6,[(3.2,4.0,SL)]) for z_ in zz[1:]] if side=='w' else [],joint=J,cap='zfit_stripe',rm=RM,skip=(1,),bands=BD([z_-.2 for z_ in zz]))
        q=RR(790,805.5,-755,-719.5);blk(b,q,0,z(4)+1.6,M,reg3((1,2,3)),joint=J,rm=RM,skip=(0,2),bands=BD([z(k)+1.15 for k in(1,2,3)]))
        # low hall with the rounded south-east corner
        P=[L_(777,-772),L_(777,-798)]+[L_(x,y) for x,y in((791,-798.5),(796,-796.5),(799.5,-792.5),(801.5,-786),(803,-780),(804,-775.5),(804,-772))];blk(b,P,0,7.2,M,lambda side,L,i:[(1,5.4,[(.4,L-.4,st(nx=max(2,round(L/1.6)),tz=(.6,)))])] if 0<i<8 and L>2 else [],joint=J,rm=RM,skip=(8,))
        # bicycle shed: blue corrugated barrel bays on white T posts
        x0,x1,y0,y1=735-X,787-X,-690.6-Y,-685.8-Y;n=16;w=(x1-x0)/n;k=6 if LV>0 else 3 if LV==0 else 1
        for i in range(n):
            f=[(x0+w*(i+j/k),2.65+.42*math.sin(math.pi*j/k)) for j in range(k+1)]
            for p,q in zip(f,f[1:]):b.face([(p[0],y0,p[1]),(q[0],y0,q[1]),(q[0],y1,q[1]),(p[0],y1,p[1])],'zfit_blueroof',smooth=True);b.face([(q[0],y0,q[1]-.04),(p[0],y0,p[1]-.04),(p[0],y1,p[1]-.04),(q[0],y1,q[1]-.04)],'zfit_whitemetal')
            for p,q in zip(f,f[1:]):b.face([(p[0],y0,p[1]-.04),(q[0],y0,q[1]-.04),(q[0],y0,q[1]),(p[0],y0,p[1])],'zfit_blueroof');b.face([(q[0],y1,q[1]-.04),(p[0],y1,p[1]-.04),(p[0],y1,p[1]),(q[0],y1,q[1])],'zfit_blueroof')
            if LV>=0 and i%2==0:
                xm=x0+w*i+.1;b.cyl(.09,0,2.5,'zfit_whitemetal',xm,(y0+y1)/2,8,False);b.box(xm-.05,xm+.05,y0+.1,y1-.1,2.5,2.72,'zfit_whitemetal','')
    return b.build((X,Y,0),1.2)
def tri():
    b=B('x_triangle_tower');M='zfit_lcd';J=(.6,0,'zfit_lcdjoint');W=st(nx=2,tz=(.68,),fr='frame_white',rev=.2,sill='conc');X,Y=860,-705;L_=lambda P:[(x-X,y-Y) for x,y in P];H=3.4;n=10
    def ws(k0,k1,z0=1.2,p=3.9,w=1.5,mg=1.6):return lambda side,L,i:[reg(L,z0+H*k,1.75,w,p,W,mg) for k in range(k0,k1)] if L>5 else []
    def band(q,ks,dz=0):
        for i,(p,r,L) in enumerate(edges(q)):
            with edge(b,p,r):
                for k in ks:b.face([(0,-.012,H*k+.35+dz),(L,-.012,H*k+.35+dz),(L,-.012,H*k+.62+dz),(0,-.012,H*k+.62+dz)],'zfit_greyband')
    T=H*n+1.9
    q=L_([(833,-717.5),(850,-714),(906,-688.5),(832,-689.5)]);q=q[:3]+[q[3]]
    def main(side,L,i):
        if side=='w':
            r=ws(0,n,p=3.4)(side,L,i);return [(a,c,o[:-1]) for a,c,o in r]
        return ws(0,n)(side,L,i)
    blk(b,q,0,T,M,main,joint=J,cap='zfit_greyband');band(q,range(1,n+1))
    a,c=q[3],q[0]
    p=L_([(837,-699),(858,-699),(858,-691),(837,-691)]);blk(b,p,T-1.1,T+3.4,M,None,cap='zfit_greyband')
    # lower lens-shaped part along the curved south-east front
    P=L_([(846,-716),(858,-717.6),(868,-717),(877,-714.4),(885,-710),(892,-704),(898,-698),(906,-688.6)]);blk(b,P,0,T-2*H,M,ws(0,n-2,p=3.2,w=2.2,mg=.6),cap='zfit_greyband');band(P,range(1,n-1))
    # three-storey annexes
    for x0,x1,y0,y1,k in((817,832,-700,-691,3),(893,907,-688.5,-674,3)):
        q=L_([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]);blk(b,q,0,H*k+2.2,M,ws(0,k),joint=J,cap='zfit_greyband');band(q,range(1,k+1))
    # pentagonal low building by the ring road (satellite only)
    q=L_([(822,-750),(836,-763),(850,-746.5),(839,-735),(824,-737)]);blk(b,q,0,7.6,M,ws(0,2),cap='zfit_greyband')
    if LV>=0:
        z=6.5;units(b,-28,-20,-49,-42,z,3,2);units(b,-20,-10,3,9,T-1.1,4,2)
        for x,y in((-20,8),(-4,10)):b.cyl(.05,T,T+7,'steel',x,y,5)
    return b.build((X,Y,0),0)
SPEC={15536989:fit,10327870:lsk,80320310:b9003,80341983:mingli,84720894:nengkeA,83785990:nengkeBC,1060192245:nengkeD,85553747:shed1,1066880985:shed2}
def extra():return [lcd(),tri()]
build=zone(SPEC,extra)
