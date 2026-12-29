"""四教 (第四教学楼, 真维斯楼): red stair hall, galleries, study areas and corridors, 1F-4F, as rebuilt 2018-2019. Facts: research/in_sijiao_hall.md, photos and plans: ref/in_sijiao_hall/ (corridor: ref/in_sijiao_classroom/).
Frame = the grid of the plans: x=0 is grid 10, y=0 is grid B, x east, y north; the entrance is the inner pair of double doors in the south wall of the hall. Storeys at 0 / 4.2 / 8.1 / 12.0 / 15.9."""
from inkit import *
I='in_sijiao_hall_';BR,WB,FL,TR,OF,OK,GR,PF,SL,CP=[I+n for n in('brick','wbrick','floor','tread','oakf','oak','grain','perf','slat','cperf')]
kit.SIZE.update({BR:1.2,WB:1.2,FL:4,TR:2,OF:1.8,OK:1.8,GR:1.2,PF:.32,SL:1.,CP:.3});S_='ins_sijiao_hall_'
_l=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
PLAIN['in_glass']=((.16,.18,.18),.04,0)   # darker than the default, else red walls behind it turn pink
PLAIN.update(sj_white=((.735,.728,.765),.75,0),sj_cream=((.70,.65,.57),.75,0),sj_red=((.275,.0155,.0125),.5,0),sj_rail=((.32,.026,.017),.42,0),sj_yel=((.66,.44,.005),.65,0),sj_desk=((.66,.44,.001),.42,0),sj_black=((.014,.015,.018),.55,0),sj_blk2=((.028,.032,.040),.5,0),
  sj_frame=((.016,.017,.019),.4,.2),sj_top=((.030,.025,.024),.3,0),sj_nose=((.30,.285,.28),.6,0),sj_grey=((.30,.30,.31),.5,0),sj_skirt=((.030,.032,.036),.5,0),sj_clear=((.085,.115,.145),.10,0),sj_louv=((.80,.80,.80),.55,0),sj_dark=((.10,.10,.11),.8,0),sj_panel=((.62,.62,.62),.45,0),
  sj_steel=((.55,.55,.56),.3,.85),sj_leather=((.25,.036,.021),.34,0),sj_blind=((.62,.63,.64),.9,0),sj_door=((.50,.51,.52),.5,0),sj_dglass=((.045,.066,.085),.10,0),sj_joint=((.80,.80,.80),.5,0),sj_taupe=((.27,.215,.175),.55,0),sj_wchair=((.72,.72,.71),.45,0),sj_blue=((.02,.13,.30),.9,0),sj_wool=((.42,.42,.43),.95,0),sj_lime=((.17,.42,.005),.45,0),sj_table=((.80,.80,.79),.3,0),sj_rad=((.76,.76,.74),.4,0),
  sj_seat=((.36,.16,.045),.6,0),sj_leaf=((.035,.13,.018),.45,0),sj_leaf2=((.06,.20,.03),.5,0),sj_pot=((.62,.66,.72),.2,0),sj_potb=((.03,.07,.30),.2,0),sj_soil=((.03,.02,.014),.9,0),sj_bing=((.05,.30,.06),.4,0),sj_binb=((.04,.16,.42),.4,0),sj_binr=((.30,.05,.22),.4,0),sj_dome=((.40,.055,.022),.4,0),sj_plate=((.74,.74,.73),.4,0),sj_boiler=((.40,.41,.42),.3,.8))
EMIT.update(sj_led=((1,.97,.93),9.),sj_down=((1,.93,.82),12.),sj_strip=((1,.98,.95),6.),sj_exit=((.75,1,.8),.9),sj_warm=((1,.86,.64),9.))
W=-3.9;PX0,PX1=-.30,.15;SX0,SX1=-2.11,-1.93;XE=11.3;L2,L3,L4,L5=4.2,8.1,12.,15.9;C1,C2,C3,C4=2.83,7.05,10.95,14.85   # floors and ceilings
CY0,CY1=14.55,16.95   # corridor
RD,WH,YE,DK='sj_red','sj_white','sj_yel','sj_desk'
# ------------------------------------------------------------------ small tools
def F(b,pts,m,n,uv=None):
    p=[V(q) for q in pts];c=V((0,0,0))
    for i in range(len(p)):c+=p[i].cross(p[(i+1)%len(p)])
    if c.dot(V(n))<0:pts=pts[::-1];uv=uv[::-1] if uv else None
    b.face(pts,m,uv)
def fl(b,z,m,*R):
    for x0,x1,y0,y1 in R:b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def ce(b,z,m,*R):
    for x0,x1,y0,y1 in R:b.face([(x0,y1,z),(x1,y1,z),(x1,y0,z),(x0,y0,z)],m)
def wx(b,x,y0,y1,z0,z1,m,s,holes=(),rev=0,rm=None):
    """wall in the plane x, facing s*x, with openings (y0,y1,z0,z1)"""
    _w(b,lambda a,z,d=0:(x-s*d,a,z),(s,0,0),y0,y1,z0,z1,m,holes,rev,rm,lambda q:(0,q,0))
def wy(b,y,x0,x1,z0,z1,m,s,holes=(),rev=0,rm=None):
    _w(b,lambda a,z,d=0:(a,y-s*d,z),(0,s,0),x0,x1,z0,z1,m,holes,rev,rm,lambda q:(q,0,0))
def _w(b,P,n,a0,a1,z0,z1,m,H,rev,rm,T):
    A=sorted({a0,a1,*[q for h in H for q in h[:2]]});Z=sorted({z0,z1,*[q for h in H for q in h[2:4]]})
    for a,c in zip(A,A[1:]):
        r=None
        for e,g in zip(Z,Z[1:]):
            if any(h[0]<(a+c)/2<h[1] and h[2]<(e+g)/2<h[3] for h in H):
                if r is not None:F(b,[P(a,r),P(c,r),P(c,e),P(a,e)],m,n)
                r=None
            elif r is None:r=e
        if r is not None:F(b,[P(a,r),P(c,r),P(c,z1),P(a,z1)],m,n)
    if rev:
        for a,c,e,g in (h[:4] for h in H):
            k=rm or m;F(b,[P(a,e),P(a,g),P(a,g,rev),P(a,e,rev)],k,T(1));F(b,[P(c,e),P(c,g),P(c,g,rev),P(c,e,rev)],k,T(-1));F(b,[P(a,g),P(c,g),P(c,g,rev),P(a,g,rev)],k,(0,0,-1))
            if e>z0+.01:F(b,[P(a,e),P(c,e),P(c,e,rev),P(a,e,rev)],k,(0,0,1))
def sg(b,name,x,y,z,w,h,n,uv=(0,0,1,1)):
    """sign centred on x,y,z in a wall that looks along n (2d)"""
    r=(-n[1],n[0]);u0,v0,u1,v1=uv;P=lambda a,c:(x+r[0]*a+n[0]*.005,y+r[1]*a+n[1]*.005,z+c)
    b.face([P(-w/2,-h/2),P(w/2,-h/2),P(w/2,h/2),P(-w/2,h/2)],S_+name,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
def digs(b,s,x,y,z,h,n,step=None,white=False,sheet=None):
    """figures one below the other, top one centred on z"""
    for i,q in enumerate(s):k='0123456789研'.index(q);c,r=k%6,k//6;sg(b,sheet or ('digw' if white else 'dig'),x,y,z-i*(step or h*1.02),h*.8,h,n,(c/6,(1-r)/2,(c+1)/6,(2-r)/2))
def down(b,z,*P):
    for x,y in P:
        c=lambda r,k:[(x+r*math.cos(math.pi*i/k),y-r*math.sin(math.pi*i/k),0) for i in range(2*k)];o,i=c(.085,6),c(.062,6)
        for k in range(12):q=(k+1)%12;b.face([(*o[k][:2],z-.006),(*o[q][:2],z-.006),(*i[q][:2],z-.006),(*i[k][:2],z-.006)],'sj_plate')
        b.face([(p[0],p[1],z-.004) for p in i],'sj_down')
def sky(b,R,x0,x1,y0,y1,z0,z1,n,k=1.,off=.1,pane=True):
    """bright pane behind an opening; n: direction into the room"""
    if n[0]:P=[(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)]
    else:P=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)]
    q=(V(P[1])-V(P[0])).cross(V(P[3])-V(P[0]))
    if q.dot(V((*n,0)))<0:P=[P[1],P[0],P[3],P[2]]
    if pane:b.face(P,'in_sky')
    if k:R.window([(p[0]+n[0]*off,p[1]+n[1]*off,p[2]) for p in P],k)
def vista(b,R,along,c,a0,a1,z0,z1,v0,s,blinds=(),d=1.5,k=.55,u0=.0,W_=11.):
    """the trees outside: a drawn picture d behind the plane c, lit by daylight of its own that shines outwards (s: direction to the outside); blinds (a0,a1,z0,z1) hang close behind the frames"""
    P=(lambda a,z,q:(a,q,z)) if along=='x' else (lambda a,z,q:(q,a,z));N=(0,-s,0) if along=='x' else (-s,0,0);q=c+s*d;a=a0;f=(a0-0)/W_+u0+9;dv=(z1-z0)/(W_/2)
    while a<a1-1e-6:
        t=f-math.floor(f);e=min(a1,a+(1-t)*W_);u=t+(e-a)/W_;F(b,[P(a,z0,q),P(e,z0,q),P(e,z1,q),P(a,z1,q)],S_+'view',N,[(t+.0005,v0),(u-.0005,v0),(u-.0005,v0+dv),(t+.0005,v0+dv)]);f+=(e-a)/W_+1e-9;a=e
    g=c+s*.10;L=[P(a0+.2,z0+.1,g),P(a1-.2,z0+.1,g),P(a1-.2,z1-.1,g),P(a0+.2,z1-.1,g)]
    if (V(L[1])-V(L[0])).cross(V(L[3])-V(L[0])).dot(V(N))>0:L=[L[1],L[0],L[3],L[2]]
    R.window(L,k)
    for x0,x1,y0,y1 in blinds:F(b,[P(x0,y0,c+s*.16),P(x1,y0,c+s*.16),P(x1,y1,c+s*.16),P(x0,y1,c+s*.16)],'sj_blind',N);F(b,[P(x0,y0-.03,c+s*.155),P(x1,y0-.03,c+s*.155),P(x1,y0,c+s*.155),P(x0,y0,c+s*.155)],'sj_skirt',N)
def frame(b,along,c,a0,a1,z0,z1,V_=(),H_=(),m='sj_frame',w=.06,d=.07):
    """window or door frame: along 'x' (plane y=c) or 'y' (plane x=c), bars at V_ and H_"""
    bx=(lambda p,q,e,g:b.box(p,q,c-d/2,c+d/2,e,g,m)) if along=='x' else (lambda p,q,e,g:b.box(c-d/2,c+d/2,p,q,e,g,m))
    bx(a0,a0+w,z0,z1);bx(a1-w,a1,z0,z1);bx(a0+w,a1-w,z1-w,z1);bx(a0+w,a1-w,z0,z0+w)
    for v in V_:bx(v-w/2,v+w/2,z0+w,z1-w)
    for h in H_:bx(a0+w,a1-w,h-w/2,h+w/2)
def skx(b,x,y0,y1,z,s,h=.09):b.box(x,x+s*.012,y0,y1,z,z+h,'sj_skirt','b'+('w' if s>0 else 'e'))
def sky_(b,y,x0,x1,z,s,h=.09):b.box(x0,x1,y,y+s*.012,z,z+h,'sj_skirt','b'+('s' if s>0 else 'n'))
# ------------------------------------------------------------------ parapets: zigzag walls in the y-z plane, any number of overlapping shapes made one
def at(P,y):
    for (a,p),(c,q) in zip(P,P[1:]):
        if a-1e-9<=y<=c+1e-9 and c-a>1e-9:return p+(q-p)*(y-a)/(c-a)
    return P[0][1] if y<P[0][0] else P[-1][1]
def zig(b,shapes,x0,x1,m=RD,cap=True):
    """shapes: (top, bottom), each [(y,z)] with rising y"""
    T=[t for t,_ in shapes]+[u for _,u in shapes];Y={y for t,u in shapes for y,_ in (*t,*u)};L=sorted(Y)
    for a,c in zip(L,L[1:]):
        for i,p in enumerate(T):
            for q in T[i+1:]:
                d0,d1=at(p,a)-at(q,a),at(p,c)-at(q,c)
                if d0*d1<-1e-9:Y.add(a+(c-a)*d0/(d0-d1))
    L=sorted(Y);L=[y for i,y in enumerate(L) if i==0 or y-L[i-1]>1e-5];S=[]
    for a,c in zip(L,L[1:]):
        k=(a+c)/2;R=sorted([(at(u,k),at(t,k),t,u) for t,u in shapes if t[0][0]-1e-6<=k<=t[-1][0]+1e-6 and at(t,k)-at(u,k)>1e-4],key=lambda r:r[0]);O=[]
        for lo,hi,t,u in R:
            if O and lo<=O[-1][1]+1e-4:
                if hi>O[-1][1]:O[-1]=[O[-1][0],hi,t,O[-1][3]]
            else:O.append([lo,hi,t,u])
        S.append([(at(u,a),at(t,a),at(u,c),at(t,c)) for _,_,t,u in O])
    for (a,c),O in zip(zip(L,L[1:]),S):
        for p,q,r,s in O:
            F(b,[(x0,a,p),(x0,a,q),(x0,c,s),(x0,c,r)],m,(-1,0,0));F(b,[(x1,a,p),(x1,a,q),(x1,c,s),(x1,c,r)],m,(1,0,0));F(b,[(x0,a,p),(x1,a,p),(x1,c,r),(x0,c,r)],m,(0,0,-1))
            e=.012 if cap else 0;F(b,[(x0-e,a,q),(x1+e,a,q),(x1+e,c,s),(x0-e,c,s)],'sj_rail' if cap else m,(0,0,1))
            if cap:
                for x,g in((x0-e,-1),(x1+e,1)):F(b,[(x,a,q-.035),(x,a,q),(x,c,s),(x,c,s-.035)],'sj_rail',(g,0,0))
    def ends(A,Bq,y,n):   # parts of A not covered by B
        for lo,hi in A:
            P=[(lo,hi)]
            for u,v in Bq:P=[r for p,q in P for r in((p,min(q,u)),(max(p,v),q)) if r[1]-r[0]>1e-3]
            for p,q in P:F(b,[(x0,y,p),(x1,y,p),(x1,y,q),(x0,y,q)],m,(0,n,0))
    for i,y in enumerate(L):
        A=[(o[2],o[3]) for o in S[i-1]] if i else [];C=[(o[0],o[1]) for o in S[i]] if i<len(S) else [];ends(A,C,y,1);ends(C,A,y,-1)
def hrail(b,x0,x1,P,h=.085):
    """box handrail between x0 and x1 along P [(y,z)]"""
    for (a,p),(c,q) in zip(P,P[1:]):
        F(b,[(x0,a,p),(x1,a,p),(x1,c,q),(x0,c,q)],'sj_rail',(0,0,1));F(b,[(x0,a,p-h),(x1,a,p-h),(x1,c,q-h),(x0,c,q-h)],'sj_rail',(0,0,-1));F(b,[(x0,a,p-h),(x0,a,p),(x0,c,q),(x0,c,q-h)],'sj_rail',(-1,0,0));F(b,[(x1,a,p-h),(x1,a,p),(x1,c,q),(x1,c,q-h)],'sj_rail',(1,0,0))
    for (y,z),n in((P[0],-1),(P[-1],1)):F(b,[(x0,y,z-h),(x1,y,z-h),(x1,y,z),(x0,y,z)],'sj_rail',(0,n,0))
def flight(b,x0,x1,y,z,n,d):
    """n risers of .15 from (y,z), going d along y"""
    for i in range(n):
        a=y+d*.3*i;h=z+.15*i;F(b,[(x0,a,h),(x1,a,h),(x1,a,h+.115),(x0,a,h+.115)],TR,(0,-d,0));o=a-d*.018;F(b,[(x0,o,h+.115),(x1,o,h+.115),(x1,o,h+.15),(x0,o,h+.15)],'sj_nose',(0,-d,0));F(b,[(x0,o,h+.115),(x1,o,h+.115),(x1,a,h+.115),(x0,a,h+.115)],TR,(0,0,-1))
        c=a+d*(.3 if i<n-1 else .02);F(b,[(x0,o,h+.15),(x1,o,h+.15),(x1,c,h+.15),(x0,c,h+.15)],TR,(0,0,1))
def soffit(b,x0,x1,P,led=None):
    for (a,p),(c,q) in zip(P,P[1:]):
        F(b,[(x0,a,p),(x1,a,p),(x1,c,q),(x0,c,q)],RD,(0,0,-1) if abs(c-a)>1e-3 else (0,-1 if q>p else 1,0))
        if led and abs(c-a)>.4:
            for w,e,m in((.075,.004,'sj_plate'),(.045,.008,'sj_led')):F(b,[(led-w,a,p-e),(led+w,a,p-e),(led+w,c,q-e),(led-w,c,q-e)],m,(0,0,-1))
# ------------------------------------------------------------------ the double stair
def stairs(b,R):
    E0,E1=SX1,PX0;W0,W1=W,SX0
    lon=lambda L:([(.1,L+4.85),(.26,L+4.85),(5.2,L+2.38),(5.25,L+2.38)],[(.1,L+2.93),(.3,L+2.93),(4.86,L+.65),(5.25,L+.65)])
    lonN=lambda L:([(7.55,L+2.38),(7.66,L+2.38),(12.6,L+4.85),(12.74,L+4.85)],[(7.55,L+.65),(8.0,L+.65),(12.56,L+2.93),(12.74,L+2.93)])
    for L in(.3,L2,L3,L4):
        one,top=L<1,L==L4;yk,ye,yq=(8.5,11.36,11.65) if one else (10.0,12.86,13.98 if L==L3 else 13.0)
        # parapet towards the hall
        T=[(yk,L+2.38),(ye,L+.95),(yq,L+.95)]
        if top:zig(b,[([(4.9,L+2.38)]+T,[(4.9,L),(yq,L)])],PX0,PX1)
        else:
            T=[(0,L+4.85),(.26,L+4.85),(5.2,L+2.38)]+T;S0=[(0,L+2.93),(.3,L+2.93)]
            zig(b,[([t for t in T if t[0]<4.86]+[(4.86,L+2.55)],S0+[(4.86,L+.65 if not one else 1.31)]),([(4.86,L+2.55)]+[t for t in T if t[0]>4.86],[(4.86,0),(yq,0)] if one else [(4.86,L+.65),(9.88,L+.65),(9.8801,L),(yq,L)])],PX0,PX1)
        hr=[(5.0,L+2.29),(yk-.02,L+2.2),(ye-.1,L+.82)] if top else [(.3,L+4.65),(5.2,L+2.2),(yk-.02,L+2.2),(ye-.1,L+.82)]
        cut=lambda P,a,c:[(a,at(P,a))]*(P[0][0]<a)+[q for q in P if a<=q[0]<=c]+[(c,at(P,c))]*(P[-1][0]>c)
        for a,c in((-9,6.78),(7.62,99)):
            q=[t for t in cut(hr,a,c) if abs(t[0])<50]
            if len(q)>1:hrail(b,PX0-.10,PX0-.045,q)
        # wall between the lanes, north
        sT=[(7.55,L+2.38),(yk-.02,L+2.38),(ye+.02,L+.95),(12.74 if not one else 11.65,L+.95)];sB=[(7.55,0),(11.65,0)] if one else [(7.55,L+.65),(10.4,L+.65),(11.7,L-.02),(12.74,L-.02)]
        zig(b,[lonN(L),(sT,sB)],SX0,SX1);hrail(b,SX1+.045,SX1+.10,[(7.62,L+2.2),(yk-.02,L+2.2),(ye-.1,L+.82)]);hrail(b,SX0-.10,SX0-.045,[(7.62,L+2.2),(7.7,L+2.2),(12.6,L+4.65)])
        # and south
        if not top:
            if one:sT,sB=[(2.65,1.73+.3),(2.75,2.03),(4.05,2.68),(5.25,2.68)],[(2.65,0),(5.25,0)]
            else:sT,sB=[(.1,L+.95),(.14,L+.95),(3.0,L+2.38),(5.25,L+2.38)],[(.1,L-.02),(1.0,L-.02),(2.3,L+.65),(5.25,L+.65)]
            zig(b,[lon(L),(sT,sB)],SX0,SX1);hrail(b,SX1+.045,SX1+.10,[(.3,L+4.65),(5.2,L+2.2)]);hrail(b,SX0-.10,SX0-.045,[(2.75,1.85),(4.05,2.5),(5.2,2.5)] if one else [(.25,L+.82),(3.0,L+2.2),(5.2,L+2.2)])
        # flights and landing
        Z=L+1.35;yn=11.16 if one else 12.5
        flight(b,E0,E1,yn,L,9,-1);flight(b,W0,W1,7.7,Z,17,1);ye1=yn-2.42;ys=5.16 if not top else 4.9;yw=(3.62 if one else 2.62) if not top else 4.9
        fl(b,Z,FL,(W0,W1,yw,7.7),(E0,E1,ys,ye1),(SX0,SX1,5.25 if not top else 4.9,7.55))
        if not top:
            flight(b,E0,E1,5.16,Z,17,-1);flight(b,W0,W1,2.72 if one else .22,1.05 if one else L,4 if one else 9,1)
        # undersides with their line of light
        if not one:
            soffit(b,E0-.002,E1+.002,([(.3,L+2.93),(4.86,L+.65)] if not top else [(4.9,L+.65)])+[(10.1,L+.65),(12.5,L-.55),(12.55,L-1.05)],-1.42)
            soffit(b,W0,W1+.002,([(.22,L-.95),(.22,L-.55),(2.6,L+.65)] if not top else [(4.9,L+.65)])+[(8.0,L+.65),(12.5,L+2.9)],-3.25)
            if top:F(b,[(W,4.9,L+.65),(PX0,4.9,L+.65),(PX0,4.9,Z),(W,4.9,Z)],RD,(0,-1,0))
            ce(b,L+.65,RD,(SX0,SX1,5.25 if not top else 4.9,7.55))
        else:soffit(b,E0-.002,E1+.002,[(.1,3.69),(4.86,1.31)],-1.42);soffit(b,W0,W1+.002,[(8.0,.95),(12.5,3.2)],-3.25);F(b,[(W0,8.0,.3),(W1,8.0,.3),(W1,8.0,.95),(W0,8.0,.95)],RD,(0,1,0))
        # white beam across the stair on grid E
        z=L-.0 if not one else None
        if z:b.box(W,PX0,7.04,7.36,z-.62,z,WH,'we')
    # 1F south: seven steps west from the hall, landing at 1.05, their red cheek and the cupboard door under the stair
    for i in range(7):
        x=.09-.3*i;h=.15*i;F(b,[(x,.1,h),(x,2.65,h),(x,2.65,h+.115),(x,.1,h+.115)],TR,(1,0,0));o=x+.018;F(b,[(o,.1,h+.115),(o,2.65,h+.115),(o,2.65,h+.15),(o,.1,h+.15)],'sj_nose',(1,0,0));F(b,[(o,.1,h+.115),(o,2.65,h+.115),(x,2.65,h+.115),(x,.1,h+.115)],TR,(0,0,-1))
        c=x-.3 if i<6 else x-.02;F(b,[(o,.1,h+.15),(o,2.65,h+.15),(c,2.65,h+.15),(c,.1,h+.15)],TR,(0,0,1))
    fl(b,1.05,FL,(W,-1.73,.1,2.65),(W,SX0,2.65,2.72))
    A=[(SX1,0),(.15,0),(.15,.95),(.05,.95),(-1.75,1.88),(SX1,1.88)];b.fill([(x,2.65,z) for x,z in A],RD);b.fill([(x,2.83,z) for x,z in A[::-1]],RD);F(b,[(.15,2.65,0),(.15,2.83,0),(.15,2.83,.95),(.15,2.65,.95)],RD,(1,0,0))
    for (p,q) in zip(A[2:],A[3:]):F(b,[(p[0],2.638,p[1]),(p[0],2.842,p[1]),(q[0],2.842,q[1]),(q[0],2.638,q[1])],'sj_rail',(0,0,1))
    fl(b,0,FL,(SX1,PX1,2.83,4.86));F(b,[(SX1,4.86,0),(PX0,4.86,0),(PX0,4.86,1.31),(SX1,4.86,1.31)],RD,(0,-1,0))
    for y in(3.55,4.45):b.box(SX1,SX1+.004,y-.005,y+.005,0,1.55,'sj_skirt','bw')
    b.box(SX1,SX1+.05,4.33,4.36,.93,1.0,'sj_steel','w');b.box(SX1+.04,SX1+.055,4.2,4.36,.96,.98,'sj_steel')
    # 4F: guards round the open south-west lane; 5F landing glimpsed at the top
    zig(b,[([(.02,L4+.95),(.1,L4+.95)],[(.02,L4-1.05),(.1,L4-1.05)])],W,SX1);b.box(W,PX0,4.8,4.9,L4+.6,L4+2.38,RD,'we');b.box(W,PX0,4.79,4.91,L4+2.38,L4+2.41,'sj_rail','we')
    ce(b,L5-.3,WH,(E0-.18,PX1,4.9,12.6),(W,SX0,4.9,7.6));wy(b,7.6,W,SX1,L5-.3,18.7,WH,1);wx(b,SX0,7.6,12.7,L5-.3,18.7,WH,-1);zig(b,[([(7.6,L5+.95),(12.74,L5+.95)],[(7.6,L5-.3),(12.74,L5-.3)])],SX0-.06,SX0-.002)
    fl(b,L5,FL,(W,3.9,12.5,14.2));ce(b,18.7,WH,(W,3.9,7.6,14.2));wx(b,3.9,12.4,14.2,L5,18.7,WH,-1);wy(b,12.7,SX0,3.9,L5,18.7,WH,1);b.box(W,PX1,12.52,12.58,L5-1.05,L5,WH,'we')
    wy(b,14.2,W,3.9,L5,18.7,WH,-1,[(-3.2,-.4,L5+.9,L5+2.6),(.4,3.2,L5+.9,L5+2.6)],.15)
    for x0,x1 in((-3.2,-.4),(.4,3.2)):frame(b,'x',14.3,x0,x1,L5+.9,L5+2.6,((x0+x1)/2,),(L5+2.1,));sky(b,R,x0,x1,14.36,14.36,L5+.9,L5+2.6,(0,-1))
    # brick back wall with the small south-west windows
    H=[(.45,1.5,L+z,L+z+.27) for L in(L2,L3,L4) for z in(1.62,2.5)]
    wx(b,W,-2.7,14.4,0,L5+.02,BR,1,H,.22,WH);wx(b,W,7.6,14.4,L5+.02,18.7,WH,1)
    for y0,y1,z0,z1 in H:sky(b,R,W-.25,0,y0,y1,z0,z1,(1,0),1.)
    # belt across the last flight: 5F is not part of the model
    for x in(-3.72,-2.28):b.cyl(.16,L4+1.35,L4+1.37,'sj_black',x,7.3,16);b.cyl(.03,L4+1.37,L4+2.3,'sj_black',x,7.3,10)
    b.box(-3.72,-2.28,7.297,7.303,L4+2.18,L4+2.23,'sj_leather')
# ------------------------------------------------------------------ balustrades and beams
def rail(b,p,q,z,ends=(1,1),over=0,over2=0):
    """glass balustrade from p to q (2d): black foot, posts, dark flat top"""
    d=V((q[0]-p[0],q[1]-p[1],0));l=d.length;b.push(Matrix.Translation((*p,z))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'))
    b.box(0,l,-.03,.03,0,.05,'sj_black','b');b.box(-.06-over,l+.06+(over2 or 0),-.06,.06,1.02,1.06,'sj_top');b.face([(0,0,.05),(l,0,.05),(l,0,1.02),(0,0,1.02)],'in_glass');k=max(1,round(l/1.5))
    for i in range(k+1):
        if (i or ends[0]) and (i<k or ends[1]):x=l*i/k;b.box(x-.008,x+.008,-.032,.032,.05,1.02,'sj_black','tb')
    b.pop()
def galleries(b):
    # 2F void x .5-6.5, y 2.35-9.88; 3F void x 1.03-4.45, y .2-14.3
    for z,zc,x0,x1,y0,y1,zb in((L2,C1,.5,6.5,2.35,9.88,3.22),(L3,C2,.74,4.45,.42,14.0,7.1)):
        wy(b,y0,x0,x1,zc,z,WH,1);wy(b,y1,x0,x1,zc,z,WH,-1);wx(b,x1,y0,y1,zc,z,WH,-1)
        ya,yb=(-.25,14.65) if z==L2 else (y0,y1);b.box(PX1,x0,y0,y1,zb,z,WH,'nsb');ce(b,zb,WH,(PX1,x0,y0,y1))
        b.box(x0,x1,7.04,7.36,z-.80,z-.004,WH,'we')
        F(b,[(PX1,y0,zc),(x0,y0,zc),(x0,y0,zb),(PX1,y0,zb)],WH,(0,1,0));F(b,[(PX1,y1,zc),(x0,y1,zc),(x0,y1,zb),(PX1,y1,zb)],WH,(0,-1,0))
        if z==L2:rail(b,(.22,y0-.05),(x1+.05,y0-.05),z,over=.40);rail(b,(x1+.05,y0-.05),(x1+.05,y1+.05),z,(0,0));rail(b,(x1+.05,y1+.05),(.22,y1+.05),z,over2=.40)
        else:rail(b,(1.12,y0-.05),(x1+.05,y0-.05),z);rail(b,(x1+.05,y0-.05),(x1+.05,y1+.05),z,(0,0));rail(b,(x1+.05,y1+.05),(1.12,y1+.05),z)
    # columns
    for x,m in((0,WH),(6.85,WH)):
        for z0,z1 in((0,C1 if x else 3.22),(L2,C2 if x else 7.1),(L3,C3)):b.box(x-(.31 if x<1 else .3),x+.3,6.9,7.5,z0,z1,m,'tb')
        b.box(x-.312,x+.312,6.888,7.512,0,.08,'sj_skirt','tb')
    b.box(-.31,.3,6.9,7.5,L4,L4+2.35,YE,'tb')
    for y in(0,14.4):
        for z0,z1 in(((0,C1),) if y else ())+((L2,C2),):b.box(-.27,.27,y-.27,y+.27,z0,z1,WH,'tb')
        b.box(-.28,1.03,y-.42,y+.42,L3,C3,WH,'tb')
        for g in(.35,.7):b.box(1.03,1.034,y-.42+.25,y-.42+.255,L3,C3,'sj_grey','w')
    b.box(-.27,.27,14.13,14.67,L4,C4,YE,'tb')
def louvre(b,R):
    """slat ceiling over the hall, under the 4F floor"""
    x0,x1,y0,y1,z=.74,4.45,.42,14.0,9.78
    ce(b,10.45,'sj_dark',(x0,x1,y0,y1));w=.24
    for a,c in((x0,x0+.05),(x1-w,x1)):ce(b,z,'sj_panel',(a,c,y0,y1));xi=c if a==x0 else a;wx(b,xi,y0,y1,z,10.45,'sj_panel',1 if a==x0 else -1)
    for y,s in((y0,1),(y1,-1)):wy(b,y,x0,x1,z,10.45,'sj_white',s)
    n=84;p=(y1-y0)/n;a,c=x0+.05,x1-w
    for i in range(n):
        y=y0+(i+.5)*p
        if i%4==1:b.box(a,c,y-.035,y+.035,z+.02,z+.12,'sj_louv','btwe');ce(b,z+.02,'sj_led',(a,c,y-.035,y+.035))
        else:b.box(a,c,y-.022,y+.022,z,z+.12,'sj_louv','twe')
    # bulkhead towards the 3F galleries and towards the stair
    wx(b,x1,y0,y1,z,C3,'sj_panel',1);wx(b,x0,y0,y1,9.5,11.05,WH,-1);wx(b,x0+.02,y0,y1,9.5,z,WH,1);ce(b,9.5,WH,(x0,x0+.02,y0,y1));wy(b,y0,x0,x1,z,C3,WH,-1);wy(b,y1,x0,x1,z,C3,WH,1);ce(b,11.05,WH,(PX1,x0,y0,y1))
    for y in(2.42,9.2,11.5,4.6):b.box(x1,x1+.004,y,y+.012,z,C3,'sj_grey','w')
    for y in(3.9,10.6):R.lamp(((x0+x1)/2,y,z-.03),330,(2.8,6.5),6200,'area')
# ------------------------------------------------------------------ east side
WE=((12.65,11.65),(10.9,7.65),(6.75,3.4),(2.75,1.75))   # windows 2F-4F
def eastwall(b,R,L,C,m=WH,holes=None,sill=.8,head=2.62,k=1.,y0=.3,y1=14.1):
    H=[(c,a,L+sill,L+head) for a,c in(holes or WE)];wx(b,XE,y0+1.2,y1-1.2,L,C,m,-1,H,.2,'sj_frame' if L else WH)
    for a,c,e,g in H:
        w=c-a;frame(b,'y',XE+.16,a,c,e,g,[a+w*t for t in((.5,) if w<2 else (.27,.73))],(g-.55,));sky(b,R,XE+.2,0,a,c,e,g,(-1,0),k,.3,False)
    n=int(L/3.9);vista(b,R,'y',XE+.2,-1.6,16.,L+.3,L+3.2,(.02,.12,.24,.34)[n],1,[(a,c,g-(0,.42,.95,.62,.30,0,.8)[(i*3+n*2)%7]-.02,g) for i,(a,c,e,g) in enumerate(H) if (0,.42,.95,.62,.30,0,.8)[(i*3+n*2)%7]] if L else (),u0=.37*n)
    F(b,[(10.1,y1,L),(XE,y1-1.2,L),(XE,y1-1.2,C),(10.1,y1,C)],m,(-1,-1,0));F(b,[(10.1,y0,L),(XE,y0+1.2,L),(XE,y0+1.2,C),(10.1,y0,C)],m,(-1,1,0))
def leaf(b,along,c0,c1,a0,a1,z0,z1,g):
    """oak door leaf (thickness c0..c1) with an upright glass strip g"""
    X=(lambda p,q,e,h,m,k='':b.box(p,q,c0,c1,e,h,m,k)) if along=='x' else (lambda p,q,e,h,m,k='':b.box(c0,c1,p,q,e,h,m,k))
    e,h=z0+.78,z1-.16;X(a0,g[0],z0,z1,GR);X(g[1],a1,z0,z1,GR);X(g[0],g[1],z0,e,GR);X(g[0],g[1],h,z1,GR);c=(c0+c1)/2;P=(lambda a,z:(a,c,z)) if along=='x' else (lambda a,z:(c,a,z));b.face([P(g[0],e),P(g[1],e),P(g[1],h),P(g[0],h)],'in_glass')
    for p,q,u,v in((g[0]-.012,g[0],e-.012,h+.012),(g[1],g[1]+.012,e-.012,h+.012),(g[0],g[1],e-.012,e),(g[0],g[1],h,h+.012)):
        (b.box(p,q,c0-.003,c1+.003,u,v,'sj_frame') if along=='x' else b.box(c0-.003,c1+.003,p,q,u,v,'sj_frame'))
def rooms(b,R,L):
    """four seminar rooms behind brick and clerestory (3F, 4F)"""
    C=L+2.85;x=6.85;P=[14.1,11.26,7.2,3.18,.3];n='34'[L>10]
    D=[(11.42,12.42),(10.06,11.06),(3.36,4.36),(2.02,3.02)]
    for y in(P[0]-.12,*P[1:4],P[4]+.02):b.box(x-.12,x+.12,y-.16,y+.16,L,C,WH,'tbe')
    for (a,c) in D:
        frame(b,'y',x,a-.07,c+.07,L-.06,C,(),(L+2.2,),'sj_frame',.07,.16);b.face([(x,a,L+2.23),(x,c,L+2.23),(x,c,C-.07),(x,a,C-.07)],'in_glass')
    B_=[(12.49,P[0]-.28),(7.36,9.99),(4.43,7.04),(.48,1.95)]
    for a,c in B_:
        b.box(x-.07,x+.07,a,c,L,L+2.2,BR,'tbns');b.box(x-.08,x+.08,a,c,L+2.2,L+2.26,'sj_frame','ns');b.box(x-.08,x+.08,a,c,C-.06,C,'sj_frame','nst');b.face([(x,a,L+2.26),(x,c,L+2.26),(x,c,C-.06),(x,a,C-.06)],'in_glass')
        if c-a>2:m=(a+c)/2;b.box(x-.04,x+.04,m-.03,m+.03,L+2.26,C-.06,'sj_frame','tb')
        b.box(x-.082,x-.07,a,c,L,L+.09,'sj_skirt','be')
    for i,(a,c) in enumerate(D):
        op=L==L4 and i==1
        if op:
            leaf(b,'x',a+.01,a+.05,x+.05,x+.95,L+.01,L+2.15,(x+.22,x+.37));b.box(x+.88,x+.90,a-.05,a+.11,L+1.04,L+1.06,'sj_steel');b.box(x+.76,x+.90,a+.09,a+.11,L+1.04,L+1.06,'sj_steel')
        else:
            leaf(b,'y',x-.03,x+.02,a,c,L+.005,L+2.16,(a+.17,a+.32) if i in(1,3) else (c-.32,c-.17));h=a+.09 if i in(1,3) else c-.09
            b.box(x-.055,x-.03,h-.02,h+.02,L+.93,L+1.13,'sj_black','e');b.box(x-.075,x-.055,*sorted((h,h+(.13 if i in(1,3) else -.13))),L+1.06,L+1.08,'sj_black')
        q=(a-.27) if i in(1,3) else (c+.27);digs(b,'研'+n+'0'+str(i+1),x-.07,q,L+1.93,.11,(-1,0),.108,True)
    # inside
    for i in range(4):
        y1,y0=P[i]-.06,P[i+1]+.06;fl(b,L,FL,(x+.07,XE,y0,y1));ce(b,C,WH,(x+.08,XE,y0,y1));wy(b,y1,x+.07,XE,L,C,WH,-1)
        wy(b,y0,x+.07,XE,L,C,SL,1);b.box(7.8,11.0,y0,y0+.03,L+.95,L+2.25,'sj_table','s');b.box(7.9,11.0,y0,y0+.07,L+.86,L+.95,'sj_desk','s');xc,yc=9.2,(y0+y1)/2+.1
        if i in(0,3):yc=(max(y0,.9)+min(y1,13.6))/2
        for z in(L+C-L-.004,):b.face([(8.0,yc+.15,z),(10.4,yc+.15,z),(10.4,yc-.15,z),(8.0,yc-.15,z)],'sj_strip')
        R.lamp((9.2,yc,C-.03),70,(2.4,.4),4300,'area')
        b.box(xc-1.2,xc+1.2,yc-.55,yc+.55,L+.71,L+.74,'sj_table')
        for q in(-.85,.85):b.box(xc+q-.03,xc+q+.03,yc-.35,yc+.35,L+.02,L+.71,'sj_steel','tb')
        for q in(-.8,0,.8):R.put('gchair',xc+q,yc-.78,L,180);R.put('gchair',xc+q,yc+.78,L,0)
        if i==1:sg(b,'clock',8.2,y0+.005,L+2.5,.34,.34,(0,1))
    for y in(12.1,9.3,5.1,2.2):R.put('radiator',XE-.05,y,L,90)
    eastwall(b,R,L,C,WH,k=.7);b.box(XE-.02,XE,1.5,12.9,L,L+.8,'sj_blk2','be')
# ------------------------------------------------------------------ corridor to the classrooms
G=[-4.63,-10.48,-16.33,-22.18,-28.03,-33.88,-38.53]
def corridor(b,R,L,f):
    x0,x1=-38.9,W;C=L+2.8;ym=(CY0+CY1)/2;fl(b,L,FL,(x0,x1,CY0,CY1))
    for a,c in((CY0,ym-.2),(ym+.2,CY1)):za,zc=(C-.1,C) if a==CY0 else (C,C-.1);b.face([(x0,c,zc),(x1,c,zc),(x1,a,za),(x0,a,za)],'sj_panel')
    for y,s in((ym-.2,1),(ym+.2,-1)):wy(b,y,x0,x1,C-.02,C+.08,'sj_plate',s)
    k=0;x=x1
    while x>x0+.1:
        q=max(x0,x-1.5);b.face([(q+.04,ym+.2,C+.04),(x-.04,ym+.2,C+.04),(x-.04,ym-.2,C+.04),(q+.04,ym-.2,C+.04)],'sj_strip');b.box(x-.04,x+.04 if x<x1 else x,ym-.2,ym+.2,C-.015,C+.04,'sj_plate','tns');x=q
    for g in G:
        for y,s in((CY0,1),(CY1,-1)):b.box(g-.28,g+.28,y,y+s*.14,L,C-.09,WH,'tb'+('s' if s>0 else 'n'))
    for g in G[1:-1]:b.box(g-.17,g+.17,CY0,CY1,C-.17,C+.08,WH,'tns')   # a flat beam at every pair of columns
    for y0,y1,z0,z1 in((CY0,ym-.2,C-.1,C),(CY1,ym+.2,C-.1,C)):   # joints of the metal panels
        q=lambda t:(y0+(y1-y0)*t,z0+(z1-z0)*t-.002)
        for t in(.31,.66):F(b,[(x0,*q(t-.004)),(x1,*q(t-.004)),(x1,*q(t+.004)),(x0,*q(t+.004))],'sj_joint',(0,0,-1))
        x=x1-1.5
        while x>x0:F(b,[(x-.004,*q(0)),(x+.004,*q(0)),(x+.004,*q(1)),(x-.004,*q(1))],'sj_joint',(0,0,-1));x-=1.5
    for i in range(3):
        gE,gW=G[2*i],G[2*i+2];mid=G[2*i+1]
        for y,s in((CY0,1),(CY1,-1)):
            D=[(gE-1.62,gE-.28),(gW+.28,gW+1.62)];num=f'4{f}0{(6 if s<0 else 5)-2*i}'
            wy(b,y,gW+.28,gE-.28,L+2.2,C-.05,'sj_clear',s)
            for z in(L+2.2,C-.13):b.box(gW+.28,gE-.28,y,y+s*.05,z-.03,z+.03,'sj_frame','we'+('s' if s>0 else 'n'))
            for q in(gW+1.62,(mid+gW)/2+.6,mid-.28,mid+.28,(mid+gE)/2-.6,gE-1.62):b.box(q-.03,q+.03,y,y+s*.045,L+2.23,C-.16,'sj_frame','tb'+('s' if s>0 else 'n'))
            for j,(a,c) in enumerate(D):
                b.box(a,a+.06,y,y+s*.05,L,L+2.17,'sj_frame','tb'+('s' if s>0 else 'n'));b.box(c-.06,c,y,y+s*.05,L,L+2.17,'sj_frame','tb'+('s' if s>0 else 'n'))
                R.put('cdoor' if (s<0)==(j==0) else 'cdoor2',(a+c)/2,y+s*.02,L,0 if s<0 else 180);digs(b,num,(a+c)/2+(.38 if j else -.38),y+s*.052,L+1.64,.30,(0,s),.325,sheet='digb')
            a,c=D[1][1],D[0][0]
            if s<0:b.box(a,c,y-.12,y,L,L+2.19,WB,'bn')
            else:
                wy(b,y,a,c,L,L+2.17,'sj_clear',s);R.put('booth',mid,y,L)
                for q in((mid-1.67+a)/2,(mid+1.67+c)/2):R.put('slats',q,y,L)
    # west end: plain grey double door with two small lights
    wx(b,x0,CY0,CY1,L,C,WH,1,[(CY0+.35,CY1-.35,L,L+2.3)],.12);frame(b,'y',x0-.08,CY0+.35,CY1-.35,L-.05,L+2.3,(ym,),(),m='sj_door');q=.62
    wx(b,x0-.10,CY0+.35,CY1-.35,L,L+2.3,'sj_door',1,[(ym-.42,ym-.26,L+1.25,L+1.7),(ym+.26,ym+.42,L+1.25,L+1.7)],.02);sky(b,R,x0-.13,0,ym-.5,ym+.5,L+1.2,L+1.75,(1,0),0)
    for q in(-.09,.09):b.box(x0-.10,x0-.05,ym+q-.015,ym+q+.015,L+.9,L+1.2,'sj_steel','w')
    for i in range(3):R.lamp((-7-i*11.4,ym,C-.02),150,(10.5,.35),6300,'area')
# ------------------------------------------------------------------ corridor in front of the stair: doors, hot water, lift
def lobby(b,R,L,C,f):
    x1=7.0;fl(b,L,FL,(W,x1,14.4,17.1));m=OK if f!='4' else WH
    H=[(-1.25,-.3,L,L+2.15),(1.6,4.45,L,L+2.45),(4.75,5.7,L,L+2.15)]
    wy(b,17.1,W,-1.55,L,C,'sj_cream' if f in'14' else OK,-1);wy(b,17.1,-1.55,1.5,L,C,OK if f!='4' else YE,-1,H[:1],.1,'sj_frame');wy(b,17.1,1.5,x1,L,C,OK,-1,H[1:],.1,'sj_frame')
    for a,c in((-1.25,-.3),(4.75,5.7)):F(b,[(a,17.2,L),(c,17.2,L),(c,17.2,L+2.15),(a,17.2,L+2.15)],GR,(0,-1,0));b.box(a+.08,a+.11,17.12,17.2,L+1.0,L+1.03,'sj_steel','n');b.box(a+.08,a+.22,17.115,17.13,L+1.0,L+1.03,'sj_steel')
    # hot water niche
    wx(b,1.6,17.2,17.95,L,L+2.45,'sj_plate',1);wx(b,4.45,17.2,17.95,L,L+2.45,'sj_plate',-1);wy(b,17.95,1.6,4.45,L,L+2.45,'sj_plate',-1);ce(b,L+2.45,WH,(1.6,4.45,17.2,17.95));fl(b,L,FL,(1.6,4.45,17.1,17.95));b.box(2.9,4.3,17.45,17.95,L,L+1.55,'sj_boiler','bn')
    for q in(3.2,3.6,4.0):b.box(q-.03,q+.03,17.38,17.45,L+1.0,L+1.08,'sj_black')
    b.box(2.95,4.25,17.4,17.45,L+.72,L+.76,'sj_steel')
    # east end: lift
    wx(b,x1,14.55,17.1,L,C,WH,-1,[(15.0,16.1,L,L+2.2)],.1,'sj_frame');F(b,[(x1+.1,15.0,L),(x1+.1,16.1,L),(x1+.1,16.1,L+2.2),(x1+.1,15.0,L+2.2)],'sj_steel',(-1,0,0));b.box(x1+.09,x1+.1,15.545,15.555,L,L+2.2,'sj_black','e');b.box(x1-.012,x1,16.3,16.42,L+1.0,L+1.25,'sj_steel','e')
    sg(b,'a'+f,-2.65,17.1,L+2.02,1.16,.34,(0,-1));sg(b,'n'+f,-2.55,17.1,L+1.2,.62,.88,(0,-1))
    sky_(b,17.1,W,-1.3,L,-1);sky_(b,17.1,-.25,1.55,L,-1);sky_(b,17.1,5.75,x1,L,-1);skx(b,x1,14.6,14.95,L,-1)
    down(b,C,*[(x,15.75) for x in(-2.6,-.9,.8,2.5,4.2,5.9)]);R.lamp((1.6,15.75,C-.03),135,(9.5,1.4),5000,'area')
    # wall end between the two corridors
    wy(b,14.4,-38.9,W+.02,L,L+.01,WH,-1);b.box(W-.7,W+.0,14.13,14.55,L,C,WH,'tbws');b.box(-4.63+.28,W,CY1,17.1,L,C,WH,'tbwn');wx(b,W,CY0,CY1,min(C,L+2.7),max(C,L+2.95),WH,1)
    b.box(W+.004,W+.014,13.3,13.62,L+1.25,L+1.34,'sj_plate','w')
# ------------------------------------------------------------------ south bay behind the grey corridor
def bay(b,R,L,C,m,x0=-3.75,top=2.7,k=1.,me=None):
    """window front and splayed corners of the south bay"""
    a,c=-2.4,5.2;wx(b,6.7,-5.0,-2.7,L,C,me or m,-1);F(b,[(6.7,-5.0,L),(c,-6.35,L),(c,-6.35,C),(6.7,-5.0,C)],m,(-1,1,0))
    if x0<-3:wx(b,x0,-5.0,-2.7,L,C,m,1);F(b,[(x0,-5.0,L),(a,-6.35,L),(a,-6.35,C),(x0,-5.0,C)],m,(1,1,0))
    x=max(a,x0);wy(b,-6.35,x,c,L,C,'sj_blk2',1,[(x+.06,c-.06,L+.86,L+top)],.12,'sj_frame');w=c-x-.12;n=round(w/1.25)
    frame(b,'x',-6.44,x+.06,c-.06,L+.86,L+top,[x+.06+w*i/n for i in range(1,n)],(L+2.1,));sky(b,R,x+.06,c-.06,-6.5,-6.5,L+.86,L+top,(0,1),k,.25,False);h=int(L/3.9);vista(b,R,'x',-6.5,-5.4,8.4,L+.3,L+3.3,(.02,.12,.24,.34)[h],-1,[(x+.06+w*i/n,x+.06+w*(i+1)/n,L+top-q,L+top) for i in range(n) for q in((.52,.52,.95,.40,.40,.75,.52)[(i+h)%7],)],u0=.2*h+.5);b.box(x,c,-6.35,-6.13,L+.80,L+.86,'sj_black','s')
def sofa2(b,x,y,z,d):
    """two blue seats with grey backs, looking d (+1 east, -1 west)"""
    for j in(0,1):b.box(x-.45,x+.45,y+j*.93,y+j*.93+.9,z+.04,z+.42,'sj_blue','b');s=x-d*.45;b.box(*sorted((s,s+d*.24)),y+j*.93+.02,y+j*.93+.88,z+.42,z+.80,'sj_wool','b')
def lounge2(b,R):
    """2F: teachers' lounge behind the slats"""
    L,C=L2,L2+2.62;y=-2.68;fl(b,L,OF,(-3.75,6.7,-6.35,-2.7));ce(b,C+.1,'sj_dark',(-3.75,6.7,-6.35,-2.7));bay(b,R,L,C+.1,WH,me=BR)
    for i in range(64):yy=-6.3+i*.056;b.box(-3.7,6.65,yy,yy+.03,C,C+.07,GR,'twe') if yy<-2.75 else None
    b.box(W,.3,-2.80,-2.62,L,C2,OK,'tbwe');wy(b,-2.8,W,.3,L,C2,SL,-1);sky_(b,-2.62,W,.3,L,1);sg(b,'a2s',-1.65,-2.62,L+2.02,1.5,.44,(0,1));sg(b,'n2',-1.5,-2.62,L+1.2,.62,.88,(0,1))
    b.box(.3,5.25,-2.75,-2.62,L+2.62,C2,WH,'twe');b.box(5.25,6.3,-2.75,-2.62,L+2.62,C2,WH,'twe');b.face([(.3,-2.7,L),(5.2,-2.7,L),(5.2,-2.7,L+2.62),(.3,-2.7,L+2.62)],'in_glass')
    for i in range(42):x=.33+i*.118;b.box(x,x+.04,-2.68,-2.60,L+.02,L+2.60,GR,'tb')
    frame(b,'x',-2.68,5.25,6.3,L-.06,L+2.62,(),(L+2.15,),'sj_frame',.08,.12);b.box(6.17,6.21,-3.6,-2.72,L+.01,L+2.1,GR,'b')
    b.box(-.25,.25,-5.2,-4.7,L,C,WH,'tb');b.box(-.55,.75,-5.3,-4.6,L+1.0,L+1.05,'sj_black');b.box(-.62,-.55,-5.3,-4.6,L+1.0,L+1.05,'sj_black','e')
    for x,s in((-.95,90),(1.15,-90)):R.put('wstool',x,-4.95,L,s)
    b.prism([(-2.55+.55*math.cos(math.pi*i/16),-4.95+.55*math.sin(math.pi*i/16)) for i in range(32)],L+1.0,L+1.03,'sj_table',True,True);b.cyl(.04,L+.03,L+1.0,'sj_black',-2.55,-4.95,10,False);b.cyl(.26,L,L+.03,'sj_black',-2.55,-4.95,16)
    for q in(60,180,300):t=math.radians(q);R.put('wstool',-2.55+.82*math.cos(t),-4.95+.82*math.sin(t),L,q-90)
    sofa2(b,2.7,-5.75,L,1);sofa2(b,4.75,-5.75,L,-1)
    b.box(3.46,3.98,-5.40,-4.30,L+.42,L+.44,OK)   # low table on bent steel legs (photo 16)
    for y0,y1 in((-5.30,-4.95),(-4.40,-4.75)):
        for x in(3.52,3.92):b.tube((x,y0,L+.42),(x,y0,L+.02),.008,'sj_steel',6)
        for x in(3.52,3.92):b.tube((x,y0,L+.02),(3.72,y1,L+.02),.008,'sj_steel',6)
    for x in(-2.55,-1.0,.9):b.cyl(.008,L+2.05,C,'sj_black',x,-5.55,5,False);b.lathe([(.25,L+1.83),(.235,L+1.94),(.17,L+2.02),(.05,L+2.06),(0,L+2.06)],'sj_dome',18,x,-5.55);b.face([(x+.24*math.cos(math.pi*i/9),-5.55-.24*math.sin(math.pi*i/9),L+1.835) for i in range(18)],'sj_warm')
    b.box(-3.7,-1.6,-3.35,-2.8,L,L+.86,'sj_black','bn');b.box(-3.7,-1.6,-3.37,-2.8,L+.86,L+.9,'sj_table','bn');R.lamp((1.2,-4.4,C-.05),150,(8,2),3900,'area')
def lounge3(b,R):
    """3F: oak lounge with the red bench that hangs askew from the ceiling"""
    L,C=L3,L3+2.62;fl(b,L,OF,(W,6.7,-6.35,-1.8));ce(b,C,OK,(W,6.7,-6.35,-1.8));b.box(W,6.3,-1.8,-1.79,C,C3,WH,'twes');bay(b,R,L,C,OK,.2);b.box(.12,.2,-6.35,-4.66,L,C,OK,'tbs')
    P=[(W,-2.28),(-2.1,-2.28),(.22,-4.6)]
    for p,q in zip(P,P[1:]):
        F(b,[(*p,L),(*q,L),(*q,C),(*p,C)],OK,(1,1,0));d=(V(q)-V(p)).normalized();n=(.01,.01) if d.y else (0,.012);F(b,[(p[0]+n[0],p[1]+n[1],L),(q[0]+n[0],q[1]+n[1],L),(q[0]+n[0],q[1]+n[1],L+.09),(p[0]+n[0],p[1]+n[1],L+.09)],'sj_skirt',(1,1,0))
    with b.at(-1.5,-2.88,L,-45):   # door of the switch room, flush in the oak
        b.box(-.45,.45,0,.02,.005,2.1,GR,'sb')
        for x in(-.47,.45):b.box(x,x+.02,0,.024,0,2.12,'sj_frame','sb')
        b.box(-.47,.47,0,.024,2.1,2.12,'sj_frame','s');b.box(.36,.38,.02,.06,.98,1.0,'sj_steel');b.box(.26,.38,.05,.065,.98,1.0,'sj_steel')
    b.box(-.25,.2,-5.2,-4.7,L,C,OK,'tbw')
    with b.at(.72,-3.5,L,45):   # x along the bench (towards the north-east), y across
        l=1.22
        for x in(-l-.06,l+.0):   # hanging frames: two uprights and a slot
            for y0,y1 in((-.5,-.16),(.16,.5)):b.box(x,x+.07,y0,y1,.28,2.62,'sj_blk2','t')
            b.box(x,x+.07,-.16,.16,.28,1.35,'sj_blk2','ns');b.box(x,x+.07,-.16,.16,2.25,2.62,'sj_blk2','tns')
        b.box(-l,l,-.5,.5,.28,.34,'sj_blk2','we');b.box(-l+.1,l-.1,-.46,.46,.36,.44,'sj_black','b');b.box(-l+.1,l-.1,-.09,.09,.44,.93,'sj_black','bwe')
        pad=[(.02,.97),(.06,.985),(.105,.965),(.12,.92),(.115,.86),(.15,.60),(.17,.53),(.19,.515),(.42,.525),(.475,.505),(.495,.46),(.49,.40),(.47,.35)]
        for s in(-1,1):
            for x0,x1 in((-l+.10,l-.10),):
                for (y,z),(p,q) in zip(pad,pad[1:]):F(b,[(x0,s*y,z),(x1,s*y,z),(x1,s*p,q),(x0,s*p,q)],'sj_leather',(0,s*.6,.8) if y<.4 else (0,s,.2))
            for x0,x1 in((-l+.01,-l+.10),(l-.10,l)):
                R0=[(.0,.36),(.0,.95),(.03,.985),(.44,.985),(.485,.95),(.495,.90),(.495,.36)];m=(x0+x1)/2;t=1 if m<0 else -1;xi=x1 if m<0 else x0
                F(b,[(xi,s*y,z) for y,z in R0],'sj_leather',(t,0,0))
                for (y,z),(p,q) in zip(R0,R0[1:]):F(b,[(x0,s*y,z),(x1,s*y,z),(x1,s*p,q),(x0,s*p,q)],'sj_leather',(0,s*.7,.7) if y>.01 or z>.9 else (0,-s,0))
    b.box(.2,5.6,-6.12,-5.53,L+.80,L+.86,'sj_black');b.box(.2,5.6,-6.35,-6.12,L,L+.86,'sj_blk2','s')
    for x in(1.6,3.4,5.2):b.box(x,x+.05,-6.1,-5.6,L,L+.80,'sj_black','tb')
    b.box(6.1,6.7,-4.7,-2.4,L+.72,L+.77,'sj_black');b.box(5.25,6.7,-2.45,-2.3,L,C,OK,'tb');b.box(5.25,6.7,-4.85,-4.7,L,L+1.1,'sj_blk2','b');b.box(5.12,5.25,-2.47,-2.28,L,C,'sj_blk2','tb')
    for x in(1.3,2.4,3.6,4.6):R.put('chair',x,-5.25,L,180)
    for y in(-3.0,-4.0):R.put('chair',5.75,y,L,-90)
    down(b,C,*[(x,y) for x in(-1.6,.4,2.4,4.4) for y in(-2.35,-3.6,-5.2) if x>0 or y>-3]);b.box(1.9,2.9,-4.45,-4.25,C-.008,C,'sj_plate','t');R.lamp((2.8,-3.9,C-.03),170,(5.5,3),4200,'area')
def lounge4(b,R):
    """4F: study area with the oval table round the column (plan 26 only)"""
    L,C=L4,L4+2.75;fl(b,L,OF,(-3.75,6.7,-6.35,-2.3));ce(b,C,WH,(W,6.7,-6.35,-2.3));wx(b,W,-2.75,-2.3,L,C,WH,1);b.box(W,6.3,-2.3,-2.29,C,C4,WH,'twes');bay(b,R,L,C,WH);b.box(W-.0,-2.5,-2.5,-2.38,L,C,'sj_blk2','tbw')
    b.box(-.28,.28,-5.23,-4.67,L,C,'sj_blk2','tb')
    c,s=math.cos(math.radians(62)),math.sin(math.radians(62));o=[(.55+1.55*math.cos(t)*c-.72*math.sin(t)*s,-3.85+1.55*math.cos(t)*s+.72*math.sin(t)*c) for t in[math.pi*i/20 for i in range(40)]];b.prism(o,L+.70,L+.75,'sj_black',True,True);b.cyl(.3,L,L+.7,'sj_blk2',1.0,-3.0,20,False)
    for a in(-35,10,60,105,150,185):
        t=math.radians(a);x,y=1.95*math.cos(t),1.12*math.sin(t);X,Y=.55+x*c-y*s,-3.85+x*s+y*c;R.put('chair',X,Y,L,math.degrees(math.atan2(Y+3.85,X-.55))-90)
    b.box(-3.75,-3.15,-4.9,-2.5,L+1.0,L+1.05,'sj_black');b.box(-3.75,-3.7,-4.9,-2.5,L,L+1.0,'sj_blk2');b.box(-3.75,-2.5,-4.95,-4.88,L,L+1.05,'sj_blk2')
    for y in(-3.0,-3.9):R.put('stool',-2.95,y,L,90)
    A=[(3.45,-3.85),(4.95,-2.42),(6.7,-2.42)]
    for p,q in zip(A,A[1:]):
        d=V((q[0]-p[0],q[1]-p[1],0));b.push(Matrix.Translation((*p,L))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'));b.box(0,d.length,0,.1,0,1.25,'sj_blk2','b');b.box(0,d.length-.3,-.5,0,.70,.75,'sj_black','n');b.pop()
    b.box(6.2,6.7,-5.0,-2.5,L+.70,L+.75,'sj_black');b.box(2.6,5.4,-6.13,-5.65,L+.70,L+.75,'sj_black')
    for x,y,r in((4.75,-3.6,45),(5.55,-3.25,0),(5.8,-4.2,-90),(3.6,-5.35,180),(4.7,-5.3,180)):R.put('chair',x,y,L,r)
    down(b,C,*[(x,y) for x in(-1.8,.6,3,5.2) for y in(-3.0,-5.3)]);R.lamp((1.4,-4.2,C-.03),150,(7,2.6),5000,'area')
def shaft(b,L,C,m):
    b.box(6.28,6.85,-2.7,-.05,L,C,m,'tbe');sky_(b,-.05,6.28,7.0,L,1);skx(b,6.28,-2.6,-.05,L,-1)
# ------------------------------------------------------------------ storeys
def f1(b,R):
    b2=b;fl(b,0,FL,(PX1,XE,0,14.4));z=C1
    ce(b,z,WH,(PX1,XE,-.1,2.35),(PX1,XE,9.88,14.55),(6.5,XE,2.35,9.88),(W,PX1,12.55,14.55),(W,PX1,-.3,.1),(W,7.0,14.55,17.1))
    b.box(W,PX1,12.55,12.56,C1,3.2,WH,'nt');ce(b,3.7,WH,(W,PX1,.1,.4))
    # raised floor .3 before the stair
    fl(b,.3,FL,(W,SX0,8.0,14.12),(SX0,.27,11.65,14.12),(SX1,PX0,11.16,11.65),(PX1,.27,10.9,11.65));fl(b,.15,FL,(.27,.57,10.9,14.42),(W,.27,14.12,14.42))
    F(b,[(.27,10.9,.15),(.27,14.12,.15),(.27,14.12,.3),(.27,10.9,.3)],TR,(1,0,0));F(b,[(.57,10.9,0),(.57,14.42,0),(.57,14.42,.15),(.57,10.9,.15)],TR,(1,0,0));F(b,[(PX1,10.9,0),(.57,10.9,0),(.57,10.9,.15),(PX1,10.9,.15)],TR,(0,-1,0));F(b,[(PX1,10.9,.15),(.27,10.9,.15),(.27,10.9,.3),(PX1,10.9,.3)],TR,(0,-1,0))
    F(b,[(W,14.12,.15),(.27,14.12,.15),(.27,14.12,.3),(W,14.12,.3)],TR,(0,1,0));F(b,[(W,14.42,0),(.57,14.42,0),(.57,14.42,.15),(W,14.42,.15)],TR,(0,1,0))
    for p in([(.255,10.9),(.27,14.12)],[(.555,10.9),(.57,14.42)]):h=.301 if p[0][0]<.4 else .151;fl(b,h,'sj_nose',(p[0][0]-.02,p[1][0],p[0][1],p[1][1]))
    # south wall
    wy(b,.1,W,PX1,0,3.7,BR,1);b.box(.18,1.62,0,.62,0,C1,'sj_blk2','tb');b.box(.5,1.3,.62,.626,.08,2.05,'sj_black','sb');b.box(1.2,1.23,.626,.65,1.0,1.1,'sj_steel')
    b.box(1.62,1.72,-1.7,.5,0,C1,'sj_grey','tb');b.box(5.22,5.32,-1.7,.5,0,C1,'sj_grey','tb');b.box(5.32,10.1,0,.3,0,C1,OK,'tbse');b.box(7.0,8.3,.3,.312,.15,.75,'sj_black','s')
    for i in range(9):b.box(7.05,8.25,.312,.32,.19+i*.062,.22+i*.062,'sj_blk2','s')
    sky_(b,.3,5.32,10.1,0,1);b.box(5.32,5.33,.3,.5,0,C1,'sj_grey','tbn')
    # glass doors: two pairs, porch and outer doors behind
    for y,zt in((0,C1),(-4.95,C1)):
        for a,c in((1.72,3.44),(3.5,5.22)):
            frame(b,'x',y,a,c,-.05,zt,((a+c)/2,),(2.25,),'sj_frame',.07,.08);b.face([(a,y,.02),(c,y,.02),(c,y,zt-.07),(a,y,zt-.07)],'in_glass')
            for h in((a+c)/2-.13,(a+c)/2+.13):b.tube((h,y+.07,.85),(h,y+.07,1.45),.014,'sj_steel',6)
        b.box(3.44,3.5,y-.05,y+.05,0,zt,'sj_frame','tb')
    fl(b,0,'sj_grey',(.27,6.8,-4.95,0));fl(b,-.01,'granite',(-1,8.4,-8.6,-4.95));ce(b,C1,WH,(.27,6.8,-7.5,-.1));wx(b,.27,-4.95,-1.7,0,C1,BR,1);wy(b,-1.7,.27,1.62,0,C1,BR,-1);wy(b,-1.7,5.32,6.8,0,C1,BR,-1);wx(b,6.8,-4.95,-1.7,0,C1,'sj_clear',-1)
    wy(b,-4.95,.27,1.72,0,C1,BR,1);wy(b,-4.95,5.22,6.8,0,C1,BR,1);vista(b,R,'x',-8.0,-1,8.4,-.2,3.4,.0,-1,d=.6,k=.7,u0=.1);wx(b,-1,-8.6,-4.95,0,3.4,'sj_white',1);wx(b,8.4,-8.6,-4.95,0,3.4,'sj_white',-1);R.window([(5.2,.12,.1),(1.75,.12,.1),(1.75,.12,2.7),(5.2,.12,2.7)],.45)
    # east and north
    eastwall(b,R,0,C1,WH,[(12.05,10.85),(10.34,9.18),(8.63,7.47),(6.9,5.75),(5.24,4.08),(3.53,2.35)],1.0,2.5);skx(b,XE,1.5,12.9,0,-1)
    for y in(11.45,9.76,8.05,6.33,4.66,2.94):R.put('radiator',XE-.05,y,0,90)
    b.box(3.74,10.1,14.13,14.6,0,C1,OK,'tbe');b.box(3.95,6.75,13.85,14.13,0,.42,'sj_table','bn');sky_(b,14.13,6.75,10.1,0,-1);b.box(7.2,8.3,14.10,14.13,.15,.75,'sj_black','n')
    # directory: black casing round the column of grid 11
    b.box(6.5,7.4,6.82,7.62,0,C1,'sj_black','tb');b.box(6.49,6.505,6.82,7.62,0,C1,WH,'tbe');b.box(7.395,7.41,6.82,7.62,0,C1,WH,'tbw');sg(b,'dir',6.95,6.82,1.4,.86,2.6,(0,-1))
    for y in(12.08,9.37,5.03,2.32):R.put('xseat',9.4,y,0,0)
    for x,y,k in((7.7,13.5,1.5),(10.2,12.9,1.35),(9.6,1.0,1.3),(5.75,.85,1.15)):R.put('palm',x,y,0,x*77,k)
    for i,m in enumerate(('sj_bing','sj_grey','sj_binb','sj_binr')):x=.1+i*.36;b.box(x,x+.33,16.72,17.05,0,.62,m,'b');b.box(x+.05,x+.28,16.715,16.72,.42,.54,'sj_black','n')
    down(b,C1,*[(x,y) for x in(1.6,3.6,5.6,7.6,9.6) for y in(1.3,11.2,13.0)],*[(x,y) for x in(7.7,9.7) for y in(3.2,5.2,7.2,9.2)],(-1.1,13.4),(-3,13.4))
    R.lamp((9.0,7.0,C1-.03),150,(3.2,9.5),5500,'area');R.lamp((3.4,12.3,C1-.03),110,(5.5,2.6),5500,'area');R.lamp((4.4,1.2,C1-.03),75,(5,1.5),5500,'area');R.lamp((-2.0,13.4,C1-.03),40,(2.6,.9),5500,'area')
    sg(b,'exit',3.47,.055,2.45,.42,.15,(0,1));lobby(b,R,0,C1,'1');corridor(b,R,0,'1')
def desk(b,P,z,h=1.05,t=.09,m=DK):
    """box desk: slab over the outline P (CCW)"""
    b.prism(P,z+h-t,z+h,m,True,True)
def slab(b,x0,x1,y0,y1,z,h=.96,m=DK):b.box(x0,x1,y0,y1,z,z+h,m,'tb')
def f2(b,R):
    L,C=L2,C2;fl(b,L,FL,(W,PX1,12.5,14.4),(PX1,XE,9.88,14.4),(6.5,XE,0,9.88),(W,SX1,-2.7,.22),(SX1,PX1,-2.7,.36),(PX1,6.5,-2.7,2.35),(6.5,6.9,-2.7,0));F(b,[(W,12.5,L-.6),(SX1,12.5,L-.6),(SX1,12.5,L),(W,12.5,L)],WH,(0,-1,0))
    ce(b,C,WH,(PX1,6.85,-2.7,.42),(PX1,8.3,14.0,14.55),(4.45,8.3,.42,14.0),(W,PX1,12.55,14.55),(W,PX1,-2.7,.22),(PX0,PX1,.22,.42),(W,7.0,14.55,17.1),(6.85,8.3,.1,.42));b.box(W,PX1,12.55,12.56,C,L3-.55,WH,'nt');b.box(W,PX1,.215,.22,C,L3-.55,WH,'st')
    ce(b,L+2.62,OK,(8.3,XE,.1,14.3));wx(b,8.3,.1,14.3,L+2.62,C,OK,-1)
    eastwall(b,R,L,L+2.62,OK,sill=.78,head=2.5);b.box(4.55,10.1,14.13,14.6,L,C,OK,'tbe');b.box(6.9,10.1,0,.3,L,C,OK,'tbse');sky_(b,14.13,4.55,10.1,L,-1);sky_(b,.3,6.9,10.1,L,1);skx(b,XE,1.5,12.9,L,-1)
    for a,c in WE:   # radiator covers
        b.box(XE-.10,XE,c-.1,a+.1,L+.08,L+.74,'sj_blk2','be')
        for i in range(8):b.box(XE-.115,XE-.10,c-.05,a+.05,L+.13+i*.075,L+.17+i*.075,'sj_black','e')
    b.box(XE-.12,XE,1.6,12.8,L+.74,L+.78,'sj_black','e')
    # long table: north half at bar height
    for y0,y1,h in((7.0,12.15,1.02),(2.2,6.95,.75)):
        b.box(9.56,10.36,y0,y1,L+h-.05,L+h,'sj_black')
        for i in range(4):y=y0+.06+(y1-y0-.24)*i/3;b.box(9.68,10.24,y,y+.10,L,L+h-.05,'sj_blk2','tb')
        for i in range(6):
            y=y0+.55+i*(y1-y0-1.1)/5
            for x,r in((9.28,90),(10.66,-90)):R.put('stool' if h>1 else 'chair',x-(.04 if r>0 else -.04),y,L,r)
    for x in(9.75,10.15):
        b.tube((x,2.4,L+1.92),(x,11.9,L+1.92),.03,'sj_black',8);b.box(x-.02,x+.02,2.42,11.88,L+1.884,L+1.888,'sj_strip','t')
        for i in range(7):b.box(x-.003,x+.003,2.7+i*1.48,2.706+i*1.48,L+1.95,L+2.62,'sj_black','tb')
    R.lamp((9.95,7.15,L+1.86),130,(.4,9.4),5500,'area');shaft(b,L,C,BR)
    # yellow desks, north of the void
    q=[(.7,10.18),(6.74,10.18)]+[(5.30+1.44*math.cos(t),11.05+1.12*math.sin(t)) for t in[math.radians(a) for a in range(0,91,6)]]+[(4.36,12.17),(4.36,11.80),(5.30,11.80)]+[(5.30+1.06*math.cos(t),11.05+.75*math.sin(t)) for t in[math.radians(a) for a in range(90,-1,-6)]]+[(6.36,10.55),(3.0,10.55),(3.0,12.56),(1.36,12.56),(1.36,12.18),(2.45,12.18),(2.45,10.55),(.7,10.55)]
    desk(b,q,L);
    for r in((.70,.80,10.19,10.54),(2.46,2.99,10.6,10.7),(1.37,1.47,12.19,12.55),(2.46,2.99,12.05,12.15),(4.37,4.47,11.81,12.16),(6.37,6.73,10.6,10.7),(4.55,4.65,10.19,10.54),(5.9,6.0,11.45,11.85)):slab(b,*r,L)
    desk(b,[(1.14,.28),(4.07,.28),(4.07,.92),(1.14,.92)],L)
    for x in(1.15,2.55,3.96):slab(b,x,x+.10,.29,.91,L)
    down(b,C,*[(x,y) for x in(1.5,3.2,4.9,6.6) for y in(-1.4,)],*[(5.6,y) for y in(11.2,13.0)],*[(5.6,y) for y in(2.2,4.2,6.2,8.6)],*[(7.6,y) for y in(1.2,3.2,5.2,7.2,9.2,11.2,13.0)],(-1,-1.4),(-3,-1.4),(-1.1,13.4),(-3,13.4));down(b,L+2.62,*[(x,y) for x in(8.8,) for y in(1.8,4.4,7.0,9.6,12.2)])
    R.lamp((5.8,12.2,C-.03),120,(2.4,3.2),5500,'area');R.lamp((6.6,6.5,C-.03),130,(2.6,9),5500,'area');R.lamp((1.8,-1.2,C-.03),130,(8.5,2.2),5500,'area')
    lobby(b,R,L,C,'2');corridor(b,R,L,'2');lounge2(b,R)
def f3(b,R):
    L,C=L3,C3;fl(b,L,FL,(W,PX1,12.5,14.4),(PX1,1.03,14.0,14.4),(1.03,6.9,14.0,14.4),(4.45,6.9,-.0,14.0),(W,SX1,-1.8,.22),(SX1,PX1,-1.8,.36),(PX1,4.45,-1.8,.42),(4.45,6.9,-1.8,0));F(b,[(W,12.5,L-.6),(SX1,12.5,L-.6),(SX1,12.5,L),(W,12.5,L)],WH,(0,-1,0))
    ce(b,C,WH,(PX1,6.85,-1.8,.42),(4.45,6.85,.42,14.0),(PX1,6.85,14.0,14.55),(W,PX1,12.55,14.55),(W,PX1,-1.8,.22),(PX0,PX1,.22,.42),(W,7.0,14.55,17.1));b.box(W,PX1,12.55,12.56,C,L4-.55,WH,'nt');b.box(W,PX1,.215,.22,C,L4-.55,WH,'st')
    rooms(b,R,L);b.box(6.86,7.0,14.0,14.6,L,C,WH,'tbe');b.box(6.86,7.0,-.1,.3,L,C,WH,'tbe');shaft(b,L,C,WH);sg(b,'exit',6.28,-.42,L+.70,.34,.13,(-1,0));R.put('lily',5.85,-1.15,L,30)
    down(b,C,*[(5.7,y) for y in(-.9,.9,2.9,4.9,6.9,8.9,10.9,12.9)],*[(x,-1.0) for x in(-3,-1.2,.8,2.4,4.1)],(-1.1,13.4),(-3,13.4))
    R.lamp((5.6,7,C-.03),190,(1.6,12),5500,'area');R.lamp((1.2,-.9,C-.03),90,(8.5,1.2),5500,'area');lobby(b,R,L,C,'3');corridor(b,R,L,'3');lounge3(b,R)
def f4(b,R):
    L,C=L4,C4;Y=L+2.62;S=L+2.32;fl(b,L,FL,(W,PX1,12.5,14.4),(PX1,6.9,-.0,14.4),(W,6.9,-2.3,.02),(PX0,PX1,.02,.36),(SX1,PX0,.02,.36));F(b,[(W,12.5,L-.6),(SX1,12.5,L-.6),(SX1,12.5,L),(W,12.5,L)],WH,(0,-1,0))
    # yellow ceiling over desks and niche, white over the corridor
    x0,x1=1.95,4.85;ce(b,Y,YE,(x0,x1,-.15,14.55));wx(b,x1,-.15,14.55,Y,C,WH,1);wx(b,x0,4.95,14.55,S,Y,YE,1);ce(b,S,YE,(PX1,x0,4.95,14.55));wx(b,PX1,4.95,14.55,S,L5-.3,WH,-1);wy(b,-.15,x0,x1,Y,C,WH,-1);wy(b,14.55,PX1,x1,S,C,WH,1);wy(b,14.55,x0,x1,Y,C,WH,1)
    ce(b,C,WH,(x1,6.85,-.15,14.55),(W,6.85,-2.3,-.15),(W,PX0,-.15,4.8),(PX0,PX1,-.15,.0),(W,PX1,12.6,14.55),(W,7.0,14.55,17.1));b.box(W,PX1,12.6,12.61,C,L5-.3,WH,'nt');b.box(W,PX1,4.8,4.82,C,L5-.3,WH,'nt')
    # yellow store block
    wx(b,3.07,-.15,4.97,L,Y,YE,1);wy(b,4.97,PX1,3.07,L,Y,YE,1);wy(b,-.15,-.28,3.07,L,C,YE,-1);wx(b,PX0,-.15,4.8,L,C,WH,-1);sky_(b,4.97,1.2,3.07,L,1);skx(b,3.07,-.15,4.97,L,1);sky_(b,-.15,-.28,3.07,L,-1);ce(b,Y,YE,(PX1,x0,-.15,4.97));b.box(1.0,1.9,-.17,-.15,L+.005,L+2.1,'sj_yel','nb')
    for x in(.99,1.9):b.box(x,x+.012,-.174,-.15,L,L+2.1,'sj_skirt','nb')
    b.box(PX1,1.02,12.9,12.95,L,L+.94,'sj_blk2','bew')   # closes the slot behind the desk
    # black desk along the stair: worktop, upstand, cheeks
    a,c=4.97,14.3;b.box(1.02,1.85,a,c,L+.70,L+.75,'sj_blk2','s');b.box(1.02,1.10,a,c,L+.75,L+1.0,'sj_blk2','bs');b.box(1.02,1.08,a,c,L,L+.70,'sj_black','bts')
    for i in range(6):y=a+.02+(c-a-.1)*i/5;b.box(1.08,1.75,y,y+.06,L,L+.70,'sj_blk2','bt')
    for i in range(5):b.box(1.10,1.115,a+1.0+i*1.85,a+1.16+i*1.85,L+.80,L+.88,'sj_black','w')
    for i in range(13):R.put('bchair',2.15,a+.5+i*.70,L,-90+(i*37%5-2)*5)
    b.box(PX1,.95,13.95,14.35,L,S,YE,'tb');b.box(.95,1.0,13.95,14.35,L,S,'sj_black','tb')
    # three yellow desks in line, each hung from the ceiling at one end
    d0,d1=4.0,4.48
    desk(b,[(3.04,13.4),(4.5,13.4),(4.5,13.9),(3.04,13.9)],L);slab(b,3.05,3.15,13.41,13.89,L);slab(b,4.39,4.49,13.41,13.89,L)
    for y0,y1 in((7.36,11.4),(1.7,5.7)):
        desk(b,[(d0,y0),(d1,y0),(d1,y1),(d0,y1)],L);b.box(d0,d1,y0-.10,y0,L+.96,Y,DK,'t');b.box(d0,d1,y1,y1+.10,L,L+1.05,DK,'b');slab(b,d0+.01,d1-.01,y0+1.25,y0+1.35,L)
    rooms(b,R,L);b.box(6.86,7.0,14.0,14.6,L,C,WH,'tbe');b.box(6.86,7.0,-.1,.3,L,C,WH,'tbe');shaft(b,L,C,WH)
    down(b,C,*[(5.75,y) for y in(-1.2,1,3,5,7,9,11,13)],*[(x,-1.2) for x in(-3,-1,1,3)],(-1.1,13.4),(-3,13.4));down(b,Y,*[(3.45,y) for y in(.8,3,5.4,7.4,9.4,11.4,13.2)]);down(b,S,*[(1.45,y) for y in(6,8,10,12,13.4)])
    for y in(2.2,4.4,6.6,8.8,11.0):   # square double spots
        x=4.2;b.box(x-.09,x+.09,y-.17,y+.17,Y-.008,Y,'sj_plate','t')
        for q in(-.075,.075):b.box(x-.05,x+.05,y+q-.05,y+q+.05,Y-.012,Y-.008,'sj_down','t')
    b.box(3.2,3.9,9.95,10.65,Y-.015,Y,'sj_plate','t')
    R.lamp((3.4,7,Y-.04),270,(2.2,13),5000,'area');R.lamp((1.35,9.6,S-.03),150,(.8,8.5),4800,'area');R.lamp((5.8,7,C-.03),200,(1.4,13),5500,'area');R.lamp((.5,-1.2,C-.03),90,(8,1.4),5500,'area')
    lobby(b,R,L,C,'4');corridor(b,R,L,'4');lounge4(b,R)
# ------------------------------------------------------------------ furniture
def cdoor(k=1,mir=False):
    """classroom door, leaf and a half; origin at the wall, looks -y"""
    b=B('cdoor');b0=b.box
    if mir:b.box=lambda x0,x1,*a:b0(-x0,-x1,*a)
    b.box(-.61,.61,-.03,-.0,.01,2.15,GR,'nb');b.box(-.145,-.14,-.033,-.03,.01,2.15,'sj_black','nbt')
    b.box(.285,.455,-.034,-.03,.735,1.965,'sj_frame','n');b.box(.30,.44,-.036,-.034,.75,1.95,'sj_dglass','n');b.box(-.09,-.03,-.045,-.03,.92,1.16,'sj_steel','n');b.box(-.085,.08,-.085,-.07,1.05,1.075,'sj_steel');b.box(-.075,-.045,-.07,-.045,1.05,1.075,'sj_steel');return b.build()
def cdoor2():return cdoor(1,True)
def slats():
    b=B('slats')
    for i in range(22):x=-1.16+i*.106;b.box(x,x+.045,.02,.14,.02,2.13,GR,'s')
    return b.build()
def booth():
    b=B('booth');w,h,d=1.67,2.32,.42;b.box(-w,-w+.30,0,d,0,h,'sj_blk2','bs');b.box(w-.30,w,0,d,0,h,'sj_blk2','bs');b.box(-.22,.22,0,d,0,h,'sj_blk2','bs');b.box(-w,w,0,d,h-.10,h,'sj_blk2','s')
    for a,c in((-w+.3,-.22),(.22,w-.3)):b.box(a,c,.02,.03,.45,h-.1,PF,'sbtwe');b.box(a,c,.03,d-.03,.40,.45,'sj_blk2','bwes');b.box(a,c,.03,d-.05,.02,.40,'sj_black','tbwes')
    return b.build()
def _legs(b,w0,w1,h,m,r=.013,yf=-.21,yb=.22):
    for s in(-1,1):b.tube((s*w1,yf-.02,0),(s*w0,yf+.02,h),r,m,6);b.tube((s*w1,yb+.04,0),(s*w0,yb-.02,h),r,m,6)
def _shell(b,m,z,w=.23,back=.38,n=8):
    """one-piece plastic shell with rounded corners, looks -y (the sitter faces -y)"""
    P=[(-.225,-.008),(-.19,.0),(-.10,-.012),(.03,-.018),(.14,-.012),(.195,.02),(.228,.09),(.245,back*.42),(.258,back*.68),(.266,back*.84),(.271,back*.95),(.273,back)];K=len(P)-1;X=[-1+2*j/n for j in range(n+1)]
    wd=lambda i:w*(.90 if i==0 else .975 if i==1 else 1. if i<8 else (.985,.93,.80,.56)[i-8])
    f=lambda i,j,t=0:(X[j]*wd(i),P[i][0]+t*(0 if i<5 else .016)-(.022*X[j]**2 if i>5 else 0),z+P[i][1]+(.022*X[j]**2 if 1<i<7 else 0)-t*(.018 if i<6 else 0))
    for i in range(K):
        for j in range(n):b.face([f(i,j),f(i,j+1),f(i+1,j+1),f(i+1,j)],m,None,True);b.face([f(i+1,j,1),f(i+1,j+1,1),f(i,j+1,1),f(i,j,1)],m,None,True)
        for j,g in((0,1),(n,-1)):q=[f(i,j),f(i+1,j),f(i+1,j,1),f(i,j,1)];b.face(q[::g],m)
    for i,g in((0,1),(K,-1)):
        for j in range(n):q=[f(i,j),f(i,j,1),f(i,j+1,1),f(i,j+1)];b.face(q[::g],m)
def chair():
    b=B('chair');_shell(b,CP,.45,.235,.40);_legs(b,.18,.215,.45,'sj_taupe',.014);return b.build()
def stool():
    b=B('stool');_shell(b,CP,.74,.20,.27);_legs(b,.16,.21,.74,'sj_taupe',.014)
    for y,x,z in((-.215,.19,.28),(.235,.19,.28)):b.box(-x,x,y-.01,y+.01,z,z+.028,'sj_taupe')
    for x in(-.195,.195):b.box(x-.01,x+.01,-.21,.23,.36,.388,'sj_taupe')
    return b.build()
def wstool():
    b=B('wstool');_shell(b,'sj_wchair',.70,.23,.18);b.box(-.18,.18,-.18,.14,.715,.74,'sj_blue','b');_legs(b,.17,.22,.70,'sj_wchair',.009);b.box(-.2,.2,-.225,-.21,.25,.265,'sj_wchair');return b.build()
def bchair():
    b=B('bchair');_shell(b,'sj_blk2',.46,.23,.36);b.cyl(.025,.09,.44,'sj_steel',0,0,8,False)
    for i in range(5):t=math.radians(i*72+18);b.tube((0,0,.10),(.27*math.cos(t),.27*math.sin(t),.065),.014,'sj_steel',5);b.box(.27*math.cos(t)-.022,.27*math.cos(t)+.022,.27*math.sin(t)-.022,.27*math.sin(t)+.022,0,.055,'sj_black')
    return b.build()
def gchair():
    b=B('gchair');_shell(b,'sj_lime',.46,.25,.42);b.cyl(.03,.12,.44,'sj_steel',0,0,8,False);b.lathe([(.27,.10),(.25,.125),(.05,.14)],'sj_grey',14)
    for i in range(5):t=math.radians(i*72+18);b.tube((0,0,.13),(.27*math.cos(t),.27*math.sin(t),.065),.016,'sj_grey',5);b.box(.27*math.cos(t)-.024,.27*math.cos(t)+.024,.27*math.sin(t)-.024,.27*math.sin(t)+.024,0,.055,'sj_black')
    return b.build()
def radiator():
    """white column radiator, back at y=0, looks +y when turned by 0 ... stands along x"""
    b=B('radiator')
    for i in range(12):x=-.44+i*.08;b.box(x-.03,x+.03,.02,.13,.16,.62,'sj_rad','')
    b.box(-.46,.46,.05,.10,.20,.24,'sj_rad');b.box(-.46,.46,.05,.10,.55,.59,'sj_rad');return b.build()
def xseat():
    b=B('xseat');b.box(-.6,.6,-.6,.6,.05,.42,'sj_seat','b');b.box(-.55,.55,-.55,.55,0,.05,'sj_black','tb')
    for r in(32,122):
        with b.at(0,0,0,r):b.box(-.46,.46,-.05,.05,.42,.424 if r<90 else .426,'sj_blk2','b')
    return b.build()
def _pot(b):
    b.lathe([(.14,.0),(.15,.05),(.13,.09)],'sj_black',14);b.lathe([(.12,.09),(.15,.11),(.19,.22),(.21,.36),(.20,.42),(.23,.45),(.23,.47),(.19,.47),(.185,.43),(0,.43)],'sj_pot',18);b.lathe([(.148,.105),(.162,.14)],'sj_potb',18);b.lathe([(.2065,.32),(.2125,.36)],'sj_potb',18);b.lathe([(.232,.452),(.232,.468)],'sj_potb',18)
    for i in range(9):   # blue flowers round the belly
        t=i*math.tau/9;c,s=math.cos(t),math.sin(t);P=[(.185,.20,0),(.198,.245,.035),(.2085,.29,0),(.198,.245,-.035)];b.face([(r*c-w*s,r*s+w*c,z) for r,z,w in P],'sj_potb');b.face([(r*c-w*s,r*s+w*c,z) for r,z,w in P[::-1]],'sj_potb')
def palm():
    """bushy areca palm in a blue and white pot"""
    import random;r=random.Random(5);b=B('palm');_pot(b)
    for k in range(34):
        a=k*2.39996+r.uniform(-.3,.3);q=(k+.5)/34;l=.22+.62*q+r.uniform(-.05,.05);h=(1.52-.72*q)+r.uniform(-.1,.1);c,s=math.cos(a),math.sin(a);P=[(.03+l*t**1.7,.44+h*(1.35*t-.42*t*t*(1+q))) for t in[i/7 for i in range(8)]];m='sj_leaf' if k%3 else 'sj_leaf2'
        for i,((p,z),(u,w)) in enumerate(zip(P,P[1:])):
            t=(i+.5)/7
            if i<2:b.face([(p*c-.006*s,p*s+.006*c,z),(p*c+.006*s,p*s-.006*c,z),(u*c+.006*s,u*s-.006*c,w),(u*c-.006*s,u*s+.006*c,w)],m)
            else:
                g=.19*math.sin(math.pi*min(1,(i-1.2)/6.2))**.7+.03
                for f in(0,.25,.5,.75):
                    X,Z=p+(u-p)*f,z+(w-z)*f;e=(u-p)*.8
                    for sd in(-1,1):b.face([(X*c,X*s,Z),((X+.02)*c,(X+.02)*s,Z+.012),((X+e+.05)*c-sd*g*s,(X+e+.05)*s+sd*g*c,Z+(w-z)*.5-.05*g/.19)],m)
    return b.build()
def lily():
    """broad-leaved plant of the 3F"""
    import random;r=random.Random(11);b=B('lily');_pot(b)
    for k in range(38):
        a=k*2.39996+r.uniform(-.3,.3);q=(k+.5)/38;lean=.10+.42*q;top=.44+(1.0-.72*q)+r.uniform(-.05,.05);c,s=math.cos(a),math.sin(a);x0=.02+.05*q;x1=x0+lean*.55;m='sj_leaf' if k%4 else 'sj_leaf2'
        b.face([(x0*c-.006*s,x0*s+.006*c,.42),(x0*c+.006*s,x0*s-.006*c,.42),(x1*c+.004*s,x1*s-.004*c,top-.06),(x1*c-.004*s,x1*s+.004*c,top-.06)],m)
        L=r.uniform(.36,.48);wd=r.uniform(.055,.075);e=.25+.9*q;P=[];x,z,g=x1,top-.06,1.15-.75*q
        for i in range(8):P.append((x,z,wd*math.sin(math.pi*min(1,.06+i/7*.94))**.75));x+=L/7*math.cos(g);z+=L/7*math.sin(g);g-=(.10+.22*q)
        for (x,z,w),(X,Z,W1) in zip(P,P[1:]):
            for sd in(-1,1):f=[(x*c,x*s,z),(X*c,X*s,Z),(X*c-sd*W1*s,X*s+sd*W1*c,Z+.25*W1),(x*c-sd*w*s,x*s+sd*w*c,z+.25*w)];b.face(f if sd<0 else f[::-1],m,None,True)
    return b.build()
ITEMS=dict(cdoor=cdoor,cdoor2=cdoor2,slats=slats,booth=booth,chair=chair,stool=stool,wstool=wstool,bchair=bchair,gchair=gchair,radiator=radiator,xseat=xseat,palm=palm,lily=lily)
def build():
    R=Room('sijiao_hall','四教红楼梯',spawn=(3.4,2.1,0,-32));b=B('stair');stairs(b,R);R.add(b)
    b=B('hall');galleries(b);louvre(b,R);R.add(b)
    for i,f in enumerate((f1,f2,f3,f4)):b=B(f'f{i+1}');f(b,R);R.add(b)
    # light of the lines in the stair, one lamp per flight
    for L in(L2,L3,L4):
        R.lamp((-3.0,6.3,L+.62),100,(1.4,3.4),4500,'area');R.lamp((-1.1,7.6,L+.62),88,(1.2,4),4500,'area')
        if L<L4:R.lamp((-1.1,2.6,L+1.74),85,(1.2,4),4500,'area',(0,-.45,-.9))
        R.lamp((-3.0,10.3,L+1.74),80,(1.4,4),4500,'area',(0,.45,-.9))
    R.lamp((-1.1,2.0,2.45),40,(1.2,1.6),3600,'area');R.lamp((-3.0,1.3,3.45),52,(1.4,1.8),4000,'area');R.lamp((-2.2,2.5,C4-.05),60,(2.5,3.5),5500,'area');R.lamp((-1.1,9,L5-.36),45,(1.2,5),5500,'area');R.lamp((0,13.3,18.6),130,(5,1),5500,'area')
    for l in R.lamps:l['power']*=.72
    R.exit(1.8,5.1,0,.6)
    # photos 01, 02, 04, 07, 19, 17 and corridor 01, from their own standpoints
    R.view('红楼梯',(6.2,5.4,1.6),(0,5.4,4.0),84);R.view('二层黄桌',(1.3,14.0,5.8),(1.45,4,5.85),68);R.view('隔空望梯',(8.7,4.9,5.8),(0,5.4,5.75),50);R.view('梯间',(-1.1,13.4,5.8),(-1.1,5,6.8),76)
    R.view('三层红椅',(-1.7,-1.0,9.7),(3.2,-3.8,9.35),62);R.view('四层黄廊',(2.9,15.3,13.6),(4.75,8,13.25),52);R.view('走廊',(-3.7,15.75,9.7),(-20,15.75,9.4),64)
    return R
