"""工字厅西厅, the reception room. Sizes from a joint camera fit of photos 04, 05, 06, 07, 12 (rms 1.5 px at 1400 px), scale set by the 3.6 m bays of the outside model.
x = north (the columns are on the right when one faces the hanging), y = west; the lattice wall with the small door is y=0, the wall with the hanging y=L.
Seen in photos: hanging wall, lattice wall, both window walls, ceiling, carpet, chairs, screen, desk. Not seen: the middle bay behind the small door, the room behind the west door (both closed)."""
from inkit import *
import random
L=10.6;XS,XN=-3.02,3.93;H=3.54                      # length, window walls, underside of the white ceiling panels
CX=2.78;BY=(L-3.6,L-7.2);HW=.26                      # free columns, bay lines, half width of the wall posts
G='in_gongzi_west_'
for n,s in dict(wood=1.1,mid=1.1,dark=1.1,black=1.1,lac=.9,desk=1.2,stone=1.2,fab=.24,lace=.52,net=.16).items():SIZE[G+n]=s
WD,MD,DK,BK,LC,DE,ST,FB,LA,NE=[G+n for n in('wood','mid','dark','black','lac','desk','stone','fab','lace','net')]
PLAIN.update(gw_white=((.74,.73,.70),.75,0),gw_ceil=((.76,.75,.72),.8,0),gw_blind=((.60,.585,.54),.8,0),gw_wall=((.66,.67,.66),.7,0),gw_teal=((.055,.13,.145),.4,0),gw_handle=((.03,.022,.018),.35,.6),gw_brass=((.42,.26,.075),.3,.9),
  gw_cup=((.80,.80,.79),.08,0),gw_seal=((.24,.12,.30),.4,0),gw_leaf=((.075,.19,.045),.32,0),gw_leaf2=((.14,.29,.07),.32,0),gw_leaf3=((.04,.115,.028),.32,0),gw_pole=((.03,.035,.02),.9,0),gw_soil=((.03,.02,.014),.95,0),gw_rad=((.70,.71,.71),.4,0),
  gw_plate=((.72,.72,.70),.4,0),gw_grille=((.52,.52,.50),.5,0),gw_slot=((.03,.03,.03),.8,0),gw_chain=((.62,.60,.55),.4,.2),gw_open=((.012,.010,.009),.5,.3),gw_fringe=((.72,.67,.52),.9,0),gw_void=((.02,.018,.016),.9,0))
EMIT.update(in_sky=((.80,.90,1.),2.6),gw_tray=((1.,.97,.90),3.6),gw_warm=((1.,.80,.50),1.5),gw_down=((1.,.90,.74),14.),gw_frost=((.56,.56,.52),.17),gw_frost2=((.72,.86,.80),.55),gw_blue=((.40,.48,.72),.30))
# ------------------------------------------------------------------ small helpers
def bx(b,x0,x1,y0,y1,z0,z1,m,skip='',ax=None):
    """box whose wood grain runs along its longest side"""
    a,c=(min(x0,x1),min(y0,y1),min(z0,z1)),(max(x0,x1),max(y0,y1),max(z0,z1));d=[c[i]-a[i] for i in range(3)];ax=d.index(max(d)) if ax is None else ax;k=SIZE.get(m,1);o=(b.v and len(b.v)%97 or 0)*.137
    P=lambda i,j,l:(c[0] if i else a[0],c[1] if j else a[1],c[2] if l else a[2])
    for s,q in dict(b=(P(0,1,0),P(1,1,0),P(1,0,0),P(0,0,0)),t=(P(0,0,1),P(1,0,1),P(1,1,1),P(0,1,1)),s=(P(0,0,0),P(1,0,0),P(1,0,1),P(0,0,1)),e=(P(1,0,0),P(1,1,0),P(1,1,1),P(1,0,1)),n=(P(1,1,0),P(0,1,0),P(0,1,1),P(1,1,1)),w=(P(0,1,0),P(0,0,0),P(0,0,1),P(0,1,1))).items():
        if s in skip:continue
        nx=dict(b=2,t=2,s=1,n=1,e=0,w=0)[s];r=[i for i in(0,1,2) if i!=nx];v=ax if ax in r else r[1];u=r[0] if r[1]==v else r[1]
        b.face(q,m,[(p[u]/k+o,p[v]/k+o*.7) for p in q])
def seg(b,p,q,w,y0,y1,m):
    """a bar in the x-z plane from p to q, front at y0, back at y1 (no back face)"""
    dx,dz=q[0]-p[0],q[1]-p[1];l=math.hypot(dx,dz);n=(-dz/l*w/2,dx/l*w/2);c=[(p[0]-n[0],p[1]-n[1]),(q[0]-n[0],q[1]-n[1]),(q[0]+n[0],q[1]+n[1]),(p[0]+n[0],p[1]+n[1])];uv=[(0,0),(0,l),(w,l),(w,0)]
    b.face([(x,y0,z) for x,z in c],m,uv)
    for i in(0,2):a,e=c[i],c[i+1];b.face([(a[0],y1,a[1]),(e[0],y1,e[1]),(e[0],y0,e[1]),(a[0],y0,a[1])],m,[(0,0),(0,l),(y1-y0,l),(y1-y0,0)])
def frame(b,x0,x1,z0,z1,w,y0,y1,m,inner=True):
    """picture frame moulding, front at y0"""
    bx(b,x0,x0+w,y0,y1,z0,z1,m,'n');bx(b,x1-w,x1,y0,y1,z0,z1,m,'n');bx(b,x0+w,x1-w,y0,y1,z0,z0+w,m,'nwe');bx(b,x0+w,x1-w,y0,y1,z1-w,z1,m,'nwe')
def Qd(b,x0,x1,z0,z1,y,m):
    k=SIZE.get(m,1);b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m,[(x/k,z/k) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))])
def panel(b,x0,x1,z0,z1,y,m,w=.03,d=.018):
    """sunk wood field with a moulding round a raised middle"""
    Qd(b,x0,x1,z0,z1,y,m);frame(b,x0+.045,x1-.045,z0+.045,z1-.045,w,y-d,y,m)
def lat(b,X0,Z0,w,l,n,m,y0,y1,bar=.016,swap=False,e=None,mid=None):
    """the 'square and rhomb' lattice of the old doors, read from photos 05, 09 and 11: squares left and right, slanted bars between them. w across, l along, n rhomb zones; e / mid = length of the squares at the ends / between two zones (mid None: two squares with a line through); swap turns it by 90 degrees"""
    s=w*.335;e=s if e is None else e;q=2*s if mid is None else mid;z_=(l-2*e-(n-1)*q)/n/2
    T=(lambda a,c:(X0+c,Z0+a)) if swap else (lambda a,c:(X0+a,Z0+c));S=lambda p,q:seg(b,T(*p),T(*q),bar,y0,y1,m)
    for i in range(n):
        c=e+z_+i*(2*z_+q)
        for a0,a1,x in((0,s,s),(w-s,w,w-s)):
            for t in(-1,1):S((a0,c+t*z_),(a1,c+t*z_))
            if i==0:S((x,0),(x,e))
            S((x,c+z_),(x,c+z_+(q if i<n-1 else e)))
        if i<n-1 and mid is None:S((0,c+z_+q/2),(w,c+z_+q/2))
        k=2*z_*.93/(w*.735);h=min(z_*.72*.84,e*.75,q*.45)
        for sg in(-1,1):
            f=lambda a,t:(a if sg>0 else w-a,c+t)
            t0=-z_-h;S(f(s,t0),f(w,t0+k*(w-s)));S(f(w-s,-t0),f(0,-t0-k*(w-s)))
            a=w*.27;S(f(a,-z_),f(w,-z_+k*(w-a)));S(f(w-a,z_),f(0,z_-k*(w-a)))
def rbox(b,x0,x1,y0,y1,z0,z1,r,m,ns=3,nr=3,k=None,shear=0,tp=0):
    """soft box (cushions). shear moves the top along y, tp narrows it"""
    k=k or SIZE.get(m,1);cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2;hx,hy,hz=(x1-x0)/2-r,(y1-y0)/2-r,(z1-z0)/2-r;V_=[]
    an=[math.pi/2*(q+(i+.5-.5)/(ns-1)) for q in range(4) for i in range(ns)];ph=[-math.pi/2+math.pi/2*i/(nr-1) for i in range(nr)]+[math.pi/2*i/(nr-1) for i in range(nr)]
    for j,p in enumerate(ph):
        R=[]
        for i,a in enumerate(an):
            q=i//ns;sx=1 if q in(0,3) else -1;sy=1 if q in(0,1) else -1;sz=-1 if j<nr else 1;z=cz+sz*hz+r*math.sin(p);R.append((cx+(sx*hx+r*math.cos(p)*math.cos(a))*(1-tp*(z-z0)/(z1-z0)),cy+sy*hy+r*math.cos(p)*math.sin(a)+shear*(z-z0)/(z1-z0),z))
        V_.append(R)
    n=len(an);f=lambda P,ax:[(P_[ax[0]]/k,P_[ax[1]]/k) for P_ in P]
    for A,B_ in zip(V_,V_[1:]):
        for i in range(n):
            q=[A[i],A[(i+1)%n],B_[(i+1)%n],B_[i]]
            if (V(q[0])-V(q[1])).length<1e-6:q=[q[0],q[2],q[3]]
            if len(q)==4 and (V(q[2])-V(q[3])).length<1e-6:q=q[:3]
            if len(q)>2:nn=(V(q[1])-V(q[0])).cross(V(q[-1])-V(q[0]));a=max(range(3),key=lambda t:abs(nn[t]));b.face(q,m,f(q,[(1,2),(0,2),(0,1)][a]),True)
    b.face(V_[-1],m,f(V_[-1],(0,1)),True);b.face(V_[0][::-1],m,f(V_[0][::-1],(0,1)),True)
# ------------------------------------------------------------------ furniture
def armchair():
    """0.94 wide, front towards -y; cream cloth, dark front posts, lace over arms and back (02, 03, 07)"""
    b=B('armchair')
    for s in(-1,1):
        x=lambda a,c:(min(s*a,s*c),max(s*a,s*c))
        rbox(b,*x(.30,.465),-.36,.36,.20,.605,.05,FB)                       # arm
        a,c=x(.345,.40);bx(b,a,c,-.415,-.355,0,.60,LC,'',2);a,c=x(.40,.455);bx(b,a,c,-.41,-.36,.555,.60,LC,'e' if s<0 else 'w');bx(b,*x(.40,.425),-.41,-.36,.525,.555,LC,'t')
        bx(b,*x(.35,.40),.33,.39,0,.24,LC);bx(b,*x(.36,.395),-.355,.33,.15,.21,LC,'sn')
        # lace over the arm: a saddle with a scalloped edge
        yy=(-.335,.12);prof=[(.285,.47),(.283,.56),(.31,.612),(.3825,.622),(.455,.612),(.482,.56),(.48,.45)];P=[(s*u,z) for u,z in prof];u0=0
        for (p,q) in zip(P,P[1:]):
            l=math.dist(p,q);
            for ya,yc,m in((yy[0],yy[0]+.04,NE),(yy[0]+.04,yy[1]-.04,LA),(yy[1]-.04,yy[1],NE)):
                k=SIZE[m];f=[(p[0],ya,p[1]),(p[0],yc,p[1]),(q[0],yc,q[1]),(q[0],ya,q[1])];uv=[(ya/k,u0/k),(yc/k,u0/k),(yc/k,(u0+l)/k),(ya/k,(u0+l)/k)];b.face(f if s<0 else f[::-1],m,uv if s<0 else uv[::-1],True)
            u0+=l
        for e,z in((.285,.47),(.48,.45)):        # net border and points along both lower edges
            q=[(s*e,yy[0],z),(s*(e+(.002 if e>.4 else -.002)),yy[0],z-.035),(s*(e+(.002 if e>.4 else -.002)),yy[1],z-.035),(s*e,yy[1],z)];b.face(q if (s>0)!=(e>.4) else q[::-1],NE,[(p[1]/.16,p[2]/.16) for p in(q if (s>0)!=(e>.4) else q[::-1])]);z-=.035
            for i in range(20):y=yy[0]+(yy[1]-yy[0])*(i+.5)/20;w=(yy[1]-yy[0])/40;q=[(s*e,y-w,z),(s*e,y,z-.022),(s*e,y+w,z)];b.face(q if (s>0)!=(e<.4) else q[::-1],'gw_fringe')
        q=[(s*u,yy[0]-.001,z) for u,z in prof];q2=[(s*u,yy[0]-.001,z-.028) for u,z in prof]
        for (p,q_),(r,t) in zip(zip(q,q[1:]),zip(q2,q2[1:])):f=[p,q_,t,r];b.face(f if s<0 else f[::-1],'gw_fringe')
    bx(b,-.345,.345,-.40,-.355,.15,.215,LC,'we');bx(b,-.35,.35,.34,.38,.15,.21,LC,'we');bx(b,-.36,.36,-.355,.35,.212,.30,FB,'',0)
    rbox(b,-.30,.30,-.375,.24,.27,.455,.055,FB);rbox(b,-.340,.340,.10,.30,.34,.985,.075,FB,4,4,shear=.13,tp=.115)
    # lace on the back: over the top, coming down to a point in front
    fy=lambda z:.10+.13*(z-.34)/.645-.006
    n=12;hw=.292;T_=[(-hw+2*hw*i/n) for i in range(n+1)];zb=lambda x:.875-.20*max(0,1-abs(x)/.27);k=SIZE[LA];Kn=SIZE[NE]
    for i in range(n):
        a,c=T_[i],T_[i+1];za,zc=zb(a),zb(c)
        q=[(a,fy(za)-.001,za),(c,fy(zc)-.001,zc),(c,fy(zc+.042)-.001,zc+.042),(a,fy(za+.042)-.001,za+.042)];b.face(q,NE,[(p[0]/Kn,p[2]/Kn) for p in q],True)
        q=[(a,fy(za+.042),za+.042),(c,fy(zc+.042),zc+.042),(c,fy(.935),.935),(a,fy(.935),.935)];b.face(q,LA,[(p[0]/k,p[2]/k) for p in q],True)
        q=[(a,fy(.935),.935),(c,fy(.935),.935),(c,.258,.985),(a,.258,.985)];b.face(q,LA,[(p[0]/k,(p[2]+.0)/k) for p in q],True)
        q=[(a,.258,.985),(c,.258,.985),(c,.30,.994),(a,.30,.994)];b.face(q,LA,[(p[0]/k,(.985+p[1]-.258)/k) for p in q],True)
        q=[(a,.30,.994),(c,.30,.994),(c,.415,.985),(a,.415,.985)];b.face(q,LA,[(p[0]/k,(.985+p[1]-.258)/k) for p in q],True)
        q=[(a,.415,.985),(c,.415,.985),(c,.443,.80),(a,.443,.80)];b.face(q,LA,[(p[0]/k,(1.15+.985-p[2])/k) for p in q],True)
        for j in(0,1,2):
            u=a+(c-a)*j/3;w=(c-a)/3;z0,z1=zb(u),zb(u+w);b.face([(u,fy(z0)-.002,z0),(u+w/2,fy(z0-.022)-.004,(z0+z1)/2-.022),(u+w,fy(z1)-.002,z1)],'gw_fringe')
    for s in(-1,1):         # the ends hang down over the rounded shoulders
        E=[(fy(.875)-.001,.875),(fy(.935),.935),(.258,.985),(.30,.994),(.415,.985),(.443,.80)];o=[(s*hw,y,z) for y,z in E];m=[(s*.310,y+(.012 if i<2 else 0),z-(.012 if 1<i<5 else 0)) for i,(y,z) in enumerate(E)];l=[(s*.314,.250,.845),(s*.314,.275,.845),(s*.314,.30,.845),(s*.314,.33,.845),(s*.314,.38,.840),(s*.312,.44,.80)]
        for A,B_,mt in((o,m,LA),(m,l,NE)):
            for i in range(5):
                q=[A[i],B_[i],B_[i+1],A[i+1]];q=q if s<0 else q[::-1];kk=SIZE[mt];b.face(q,mt,[((p[1] if mt==NE else p[0])/kk,p[2]/kk) for p in q],True)
        for i in range(8):y=.262+.165*i/8;w=.165/8;q=[(s*.314,y,.845),(s*.315,y+w/2,.823),(s*.314,y+w,.845)];b.face(q if s>0 else q[::-1],'gw_fringe')
    return b.build()
def _table(w,d,h=.585):
    b=B('table');x,y=w/2,d/2;bx(b,-x,x,-y,y,h-.03,h,LC,'',0);bx(b,-x+.015,x-.015,-y+.015,y-.015,h-.045,h-.03,LC,'t',0)
    for s in(-1,1):
        for t in(-1,1):bx(b,s*(x-.02),s*(x-.07),t*(y-.02),t*(y-.07),0,h-.045,LC,'t')
        bx(b,-x+.07,x-.07,s*(y-.03),s*(y-.055),h-.115,h-.062,LC,'we');bx(b,s*(x-.03),s*(x-.055),-y+.07,y-.07,h-.115,h-.062,LC,'sn')
    return b.build()
def table_c():return _table(.74,.52,.60)
def table_r():return _table(.58,.60,.58)
def cup():
    b=B('cup');b.lathe([(0,.002),(.026,0),(.030,.004),(.036,.03),(.042,.075),(.043,.088)],'gw_cup',14);b.lathe([(.045,.088),(.043,.094),(.026,.106),(.008,.110),(.006,.118),(.010,.124),(.006,.131),(0,.133)],'gw_cup',14)
    P=[(.041+.030*math.sin(i*math.pi/8)**.8,.076-.050*i/8) for i in range(9)]
    for p,q in zip(P,P[1:]):b.tube((p[0],0,p[1]),(q[0],0,q[1]),.0048,'gw_cup',6)
    b.face([(.0085*math.cos(i*math.pi/6),-.0432,.060+.0085*math.sin(i*math.pi/6)) for i in range(12)],'gw_seal');b.face([(.0045*math.cos(i*math.pi/4),-.0434,.060+.0045*math.sin(i*math.pi/4)) for i in range(8)],'gw_cup');b.box(-.015,.015,-.0420,-.0400,.040,.044,'gw_seal','n');return b.build()
def plant():
    """pothos on a moss pole in a blue and white pot on a dark stand, 1.75 m"""
    b=B('plant');rg=random.Random(6)
    for i in range(4):a=i*math.pi/2+.78;b.tube((.17*math.cos(a),.17*math.sin(a),0),(.14*math.cos(a),.14*math.sin(a),.13),.014,LC,5)
    b.cyl(.185,.115,.15,LC,seg=20)
    P=[(.13,.15),(.165,.17),(.205,.26),(.222,.36),(.215,.44),(.205,.47),(.225,.475),(.225,.495),(.195,.495),(.19,.46)];S=[0]
    for p,q in zip(P,P[1:]):S.append(S[-1]+math.dist(p,q))
    for i,(p,q) in enumerate(zip(P,P[1:])):
        for j in range(24):
            t0,t1=[j_*math.pi/12 for j_ in(j,j+1)];f=[(p[0]*math.cos(t0),p[0]*math.sin(t0),p[1]),(p[0]*math.cos(t1),p[0]*math.sin(t1),p[1]),(q[0]*math.cos(t1),q[0]*math.sin(t1),q[1]),(q[0]*math.cos(t0),q[0]*math.sin(t0),q[1])];va,vc=min(1,S[i]/S[5]),min(1,S[i+1]/S[5]);b.face(f,G+'china',[(j/24,va),((j+1)/24,va),((j+1)/24,vc),(j/24,vc)],True)
    b.fill([(.19*math.cos(i*math.pi/8),.19*math.sin(i*math.pi/8),.462) for i in range(16)],'gw_soil');b.cyl(.035,.46,1.62,'gw_pole',seg=8)
    for i in range(235):
        t=(i+.5)/235;z=.56+1.20*t**1.08;R=(.47-.20*t-.20*max(0,.16-t)/.16)*(.35+.75*rg.random()**.8);a=i*2.39996+rg.uniform(-.4,.4);s=rg.uniform(.11,.215)*(1.05-.22*t);c,q=math.cos(a),math.sin(a);dr=rg.uniform(-.25,1.15);o=V((R*c*.72,R*q*.72,z));f=V((c*math.cos(dr),q*math.cos(dr),-math.sin(dr)));sd=V((-q,c,0));sd=(sd+V((0,0,rg.uniform(-.65,.65)))).normalized();u=f.cross(sd).normalized()*-1
        if u.z<0:u=-u
        W=lambda l,w,h:tuple(o+f*(l*s)+sd*(w*s)+u*(h*s));m=rg.choice(('gw_leaf','gw_leaf','gw_leaf2','gw_leaf3'));mid=[W(.0,0,-.04),W(.5,0,-.02),W(1.12,0,-.16)]
        for e in(-1,1):
            side=[W(-.10,.24*e,.05),W(.12,.46*e,.08),W(.52,.42*e,.05),W(.86,.20*e,-.05)]
            for f_ in([mid[0],side[0],side[1],mid[1]],[mid[1],side[1],side[2]],[mid[1],side[2],side[3],mid[2]]):n_=(V(f_[1])-V(f_[0])).cross(V(f_[2])-V(f_[0]));b.face(f_ if n_.dot(u)>0 else f_[::-1],m,smooth=True)
        if i%3==0:b.tube((.03*c,.03*q,z-.05),tuple(o),.004,'gw_leaf3',4)
    return b.build()
def fern():
    """tall plant stand with a small arching pot plant (10, right edge)"""
    b=B('fern');x=.17
    for s in(-1,1):
        for t in(-1,1):bx(b,s*x,s*(x-.03),t*x,t*(x-.03),0,1.0,DE)
        for z in(.12,.86):bx(b,-x+.03,x-.03,s*(x-.006),s*(x-.024),z,z+.05,DE,'we');bx(b,s*(x-.006),s*(x-.024),-x+.03,x-.03,z,z+.05,DE,'sn')
    bx(b,-x-.02,x+.02,-x-.02,x+.02,1.0,1.03,DE,'',0);b.lathe([(.07,1.03),(.10,1.10),(.115,1.2),(.10,1.2),(.095,1.17),(0,1.17)],'gw_cup',16);rg=random.Random(3)
    for i in range(74):
        a=i*2.4;l=rg.uniform(.28,.50);e=rg.uniform(.5,1.35);c,q=math.cos(a),math.sin(a);P=[]
        for k in range(5):t=k/4;P.append(V((c*l*t*math.cos(e),q*l*t*math.cos(e),1.17+l*(t*math.sin(e)-.55*t*t))))
        for k in range(4):
            w0,w1=[.017*(1-abs(j/4-.35)) if j<4 else .001 for j in(k,k+1)];n=V((-q,c,0));f=[P[k]-n*w0,P[k]+n*w0,P[k+1]+n*w1,P[k+1]-n*w1];b.face(f,'gw_leaf2' if i%3 else 'gw_leaf',smooth=True)
    return b.build()
def rib():
    """one crane-neck bracket of the cove: foot at the origin, rising towards +y"""
    return _rib(1.)
def rib_d():return _rib(1.414)
def _rib(kx,w=.088):
    b=B('rib');lo=[(.03,.030),(.10,.040),(.18,.078),(.25,.135),(.305,.21),(.338,.30),(.345,.375)];up=[(.0,.10),(.07,.108),(.135,.138),(.19,.185),(.236,.25),(.262,.32),(.27,.375)];h=w/2;s0=0
    for (p,q),(r,t) in zip(zip(lo,lo[1:]),zip(up,up[1:])):
        p,q,r,t=[(a*kx,c) for a,c in(p,q,r,t)];l=math.dist(p,q);uv=lambda *z:[(a,c) for a,c in z]
        b.face([(-h,p[0],p[1]),(-h,q[0],q[1]),(h,q[0],q[1]),(h,p[0],p[1])],MD,[(0,s0),(0,s0+l),(w,s0+l),(w,s0)],True)
        b.face([(h,p[0],p[1]),(h,q[0],q[1]),(h,t[0],t[1]),(h,r[0],r[1])],MD,[(0,s0),(0,s0+l),(.08,s0+l),(.08,s0)]);b.face([(-h,p[0],p[1]),(-h,r[0],r[1]),(-h,t[0],t[1]),(-h,q[0],q[1])],MD,[(0,s0),(.08,s0),(.08,s0+l),(0,s0+l)]);s0+=l
    b.box(-h-.006,h+.006,-.004,.055*kx,-.045,.045,MD,'s');b.box(-h-.018,h+.018,.275*kx,.375*kx,.36,.402,MD,'t');return b.build()
def winlat():
    """casement lattice .74 x 1.72, front -y (06 and the enlarged 04): two pairs of uprights, boxes with carved round flowers, ladders at the sides; the outer lattice behind the glass is painted blue-green"""
    b=B('winlat');w,h=.74,1.72;X=lambda a:(a-.5)*w;Z=lambda t:t*h;D=(0,.022);bw=.017;S=lambda a,c,e,f:seg(b,(X(a),Z(c)),(X(e),Z(f)),bw,*D,MD)
    xl=(.13,.44,.57,.87)
    for z0,z1 in((.10,.415),(.545,.90)):
        for x in xl:S(x,z0,x,z1)
    for t in(.10,.415,.545,.90):S(0,t,1,t)
    for t,e in((.10,-.032),(.90,.032),(.415,.034),(.545,-.034)):
        for a,c in((.13,.44),(.57,.87)):S(a,t+e,c,t+e);S(a,t,a,t+e);S(c,t,c,t+e)
    for a in(.285,.72):
        for z0,z1 in((0,.068),(.932,1),(.449,.511)):b.box(X(a)-.034,X(a)+.034,D[0]+.002,D[1],Z(z0),Z(z1),DK,'n')
        for t in(.084,.916,.432,.528):b.push(Matrix.Translation((X(a),D[1],Z(t)))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.024,0),(.024,.016),(.010,.022),(0,.022)],DK,8);b.pop()
    for c in(.26,.72):
        for q in(-.030,0,.030):
            for a,e in((0,.13),(.87,1)):S(a,c+q,e,c+q)
        for a in(.065,.935):b.box(X(a)-.02,X(a)+.02,.008,D[1],Z(c-.024),Z(c+.024),DK,'n')
    for x in(.17,.48,.61,.91):Qd(b,X(x)-.011,X(x)+.011,0,h,.055,'gw_teal')
    for t in(.09,.43,.53,.89):Qd(b,X(0),X(1),Z(t)-.009,Z(t)+.009,.056,'gw_teal')
    return b.build()
LEAF=(.415,1.46)
def leaflat():
    b=B('leaflat');w,h=LEAF;lat(b,-w/2,0,w,h,3,BK,0,.022,.017);return b.build()
def friezelat():   # 1/4 turn of the same pattern above the leaves
    b=B('friezelat');lat(b,-.41,0,.42,.82,2,BK,0,.022,.017,True,.128,.122);return b.build()
def frieze_w():
    """white panel with the simple bar pattern above the hanging, .76 x .305 (05 enlarged)"""
    b=B('frieze_w');w,h=.76,.305;Qd(b,-w/2,w/2,0,h,.02,'gw_white');X=lambda a:(a-.5)*w;Z=lambda t:t*h;S=lambda a,c,e,f:seg(b,(X(a),Z(c)),(X(e),Z(f)),.017,.0,.02,DK)
    for t in(.22,.78):S(.085,t,.915,t)
    for a in(.085,.915):S(a,.19,a,.81)
    for a in(.19,.81):S(a,0,a,1)
    for a in(.46,.54):S(a,0,a,.22);S(a,.78,a,1)
    for t in(.42,.58):S(0,t,.085,t);S(.915,t,1,t)
    return b.build()
def radiator():
    """white column radiator below the north windows"""
    b=B('radiator')
    for i in range(20):x=-.76+i*.08;b.box(x-.031,x+.031,-.05,.05,.12,.52,'gw_rad')
    for z in(.15,.47):b.tube((-.80,0,z),(.80,0,z),.02,'gw_rad',6)
    for x in(-.7,.7):b.box(x-.02,x+.02,-.03,.03,0,.12,'gw_rad','tb')
    return b.build()
def coat():
    """brass coat stand by the column (09)"""
    b=B('coat');b.cyl(.15,0,.025,'gw_brass',seg=18);b.cyl(.015,.025,1.72,'gw_brass',seg=8);b.ball(.026,0,0,1.74,'gw_brass',8)
    for i in range(4):
        a=i*math.pi/2;c,q=math.cos(a),math.sin(a);P=[(.0,1.50),(.07,1.47),(.14,1.50),(.165,1.57)]
        for p,r in zip(P,P[1:]):b.tube((c*p[0],q*p[0],p[1]),(c*r[0],q*r[0],r[1]),.008,'gw_brass',6)
        b.ball(.014,c*.165,q*.165,1.575,'gw_brass',6)
    return b.build()
def desk():
    """signing desk with three drawers and black openwork rosettes (01, 11); drawers face -y"""
    b=B('desk');w,d,h=1.62,.50,.80;x,y=w/2,d/2;bx(b,-x,x,-y,y,h-.055,h,DE,'',0)
    for s in(-1,1):bx(b,s*(x-.015),s*(x-.085),-y+.015,y-.015,0,h-.055,DE,'t')
    X0=x-.085;bx(b,-X0,X0,-y+.035,y-.03,h-.265,h-.055,DE,'twe',0);k=2*X0/3
    for i in range(3):
        a=-X0+i*k;frame(b,a+.004,a+k-.004,h-.255,h-.062,.016,-y+.020,-y+.036,DE);c=a+k/2;z=h-.16
        b.push(Matrix.Translation((c,-y+.0345,z))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.068,0),(.068,.006),(.058,.007)],'gw_open',20)
        for j in range(8):t=j*math.pi/4;b.lathe([(.017,.004),(.012,.006)],'gw_open',7,.040*math.cos(t),.040*math.sin(t))
        b.lathe([(.022,.004),(.018,.007),(0,.008)],'gw_open',10);b.pop()
    return b.build()
def screen():
    """six leaves of old gold in black edges, 1.9 m high, standing in a zigzag (01, 09, 11)"""
    b=B('screen');w=.385;h=1.90;t=math.radians(17);x=-3*w*math.cos(t);y=0
    for i in range(6):
        s=1 if i%2 else -1;x1=x+w*math.cos(t);y1=y+s*w*math.sin(t);n=(-(y1-y)/w*.010,(x1-x)/w*.010)
        F=[(x-n[0],y-n[1]),(x1-n[0],y1-n[1])];K=[(x+n[0],y+n[1]),(x1+n[0],y1+n[1])]
        b.face([(*F[0],.02),(*F[1],.02),(*F[1],h),(*F[0],h)],'ins_gongzi_west_screen',[(i/6,0),((i+1)/6,0),((i+1)/6,1),(i/6,1)]);b.face([(*K[1],.02),(*K[0],.02),(*K[0],h),(*K[1],h)],'ink');b.face([(*F[0],h),(*F[1],h),(*K[1],h),(*K[0],h)],'ink')
        for p,q,r in((F[0],K[0],0),(F[1],K[1],1)):f=[(*p,.02),(*q,.02),(*q,h),(*p,h)];b.face(f[::-1] if r==0 else f,'ink')
        x,y=x1,y1
    return b.build()
def downlight():
    b=B('downlight');b.push(Matrix.Rotation(math.pi,4,'X'));b.lathe([(.058,-.004),(.055,.006),(.040,.004),(.036,-.02)],'gw_white',16);b.pop();b.fill([(.038*math.cos(-i*math.pi/6),.038*math.sin(-i*math.pi/6),-.003) for i in range(12)],'gw_down');return b.build()
ITEMS=dict(armchair=armchair,table_c=table_c,table_r=table_r,cup=cup,plant=plant,fern=fern,rib=rib,rib_d=rib_d,winlat=winlat,leaflat=leaflat,friezelat=friezelat,frieze_w=frieze_w,radiator=radiator,coat=coat,desk=desk,screen=screen,downlight=downlight)
# ------------------------------------------------------------------ walls. Local frame of a wall: x to the right, y into the wall, seen from -y
def collar(b,r,x,y,a0=0,a1=360,seg_=40,zt=H,m=WD):
    """turned column with two fine grooves below the top"""
    P=[(r,0),(r,2.80),(r-.006,2.805),(r-.006,2.812),(r,2.817),(r,2.90),(r-.006,2.905),(r-.006,2.912),(r,2.917),(r,zt)];b.lathe(P,m,seg_,x,y,a0,a1)
def west(b,R):
    W=1;y=0
    # floor strip, dado with raised panels, cap
    X=[(-3.02,-2.84),(-1.98,-1.88),(1.865,1.965),(2.82,2.93)]
    bx(b,XS,2.93,-.030,0,0,.11,DK,'nbwe');bx(b,XS,2.93,-.035,0,.755,.80,DK,'nwe');bx(b,XS,2.93,-.075,0,.80,.862,DK,'nwe')
    ps=[(-3.0,-1.93),(-1.93,-.645),(-.645,.645),(.645,1.915),(1.915,2.91)]
    for a,c in ps:panel(b,a,c,.11,.755,-.006,MD,.028,.016)
    for a,c in((XS,-3.0),(2.91,2.93)):Qd(b,a,c,.11,.755,-.006,DK)
    for a,c in X:bx(b,a,c,-.045,0,.862,2.93,MD if a<-3 else DK,'ntb')
    for a,c in((-2.84,-1.98),(1.965,2.82)):
        Qd(b,a,c,.862,2.93,-.004,'gw_white')
        for q in(.125,.28):frame(b,a+q,c-q,.862+q,2.93-q,.022,-.014,-.004,DK)
    # hanging: two halves of one woven picture, a pale edge round it
    a,m,c,z0,z1=-1.872,-.004,1.864,.868,2.924
    b.face([(a,-.03,z0),(m,-.03,z0),(m,-.03,z1),(a,-.03,z1)],G+'hangl',[(0,0),(1,0),(1,1),(0,1)]);b.face([(m,-.03,z0),(c,-.03,z0),(c,-.03,z1),(m,-.03,z1)],G+'hangr',[(0,0),(1,0),(1,1),(0,1)])
    bx(b,a-.008,c+.001,-.034,-.0301,z1,2.93,'gw_white','n');bx(b,a-.008,a,-.034,-.0301,.862,z1,'gw_white','n')
    # rail and frieze
    bx(b,XS,2.93,-.040,0,2.93,2.985,DK,'nwe');bx(b,XS,2.93,-.070,0,2.985,3.03,DK,'nwe');bx(b,XS,2.93,-.030,0,3.03,3.112,DK,'nwe',0);bx(b,XS,2.93,-.030,0,3.417,H-.07,DK,'nwe',0);bx(b,XS,2.93,-.085,0,H-.07,H,DK,'nwe',0)
    E=[-2.795,-1.84,-.87,.095,1.07,2.03];p=XS
    for e in E:
        bx(b,p,e,-.030,0,3.112,3.417,DK,'ntb');p=e+.76;R.put('frieze_w',e+.38,L-.022,3.112)
        if e>-2.7:bx(b,e-.13,e-.07,-.05,-.03,3.05,H-.07,DK,'ntb')
    bx(b,p,2.93,-.030,0,3.112,3.417,DK,'ntb')
    b.box(-2.23,-2.15,-.016,-.004,1.20,1.32,'gw_plate','n');b.box(2.50,2.58,-.016,-.004,1.20,1.32,'gw_plate','n');b.box(-.05,.03,-.012,-.006,.34,.42,'gw_plate','n')
    # the section with the small west door stands .155 forward of the rest
    F=-.155;x0,x1=2.93,XN;o0,o1=3.085,3.745;zo=1.97
    Qs=lambda z0,z1:b.face([(x0,0,z0),(x0,F,z0),(x0,F,z1),(x0,0,z1)],MD,[(0,z0),(.155,z0),(.155,z1),(0,z1)]);Qs(0,H)
    bx(b,x0,x1,F-.05,F,H-.07,H,DK,'nwe',0);Qd(b,x0,x1,3.41,H-.07,F,DK);Qd(b,x0,3.02,3.085,3.41,F,DK);Qd(b,3.843,x1,3.085,3.41,F,DK);Qd(b,3.02,3.843,3.085,3.41,F+.0225,DK);R.put('frieze_w',3.4315,L+F-.0005,3.0855,0,1.0635);Qd(b,x0,x1,3.03,3.085,F,DK);bx(b,x0,x1,F-.045,F,2.95,3.03,DK,'ne',0)
    Qd(b,x0,x1,2.22,2.95,F,MD);frame(b,x0+.13,x1-.13,2.33,2.84,.035,F-.018,F,MD);bx(b,x0,x1,F-.05,F,2.17,2.22,DK,'ne',0);bx(b,x0,x1,F-.022,F,2.10,2.17,MD,'ne',0)
    bx(b,x0,o0,F-.03,F,0,2.10,MD,'nt');bx(b,o1,x1,F-.03,F,0,2.10,MD,'nt');bx(b,o0,o1,F-.03,F,zo,2.10,MD,'nwe',0)
    D=.10                                                                    # leaf set back
    b.face([(o0,F,0),(o0,D,0),(o0,D,zo),(o0,F,zo)],MD,[(0,0),(.25,0),(.25,2),(0,2)]);b.face([(o1,D,0),(o1,F,0),(o1,F,zo),(o1,D,zo)],MD,[(0,0),(.25,0),(.25,2),(0,2)]);b.face([(o0,F,zo),(o1,F,zo),(o1,D,zo),(o0,D,zo)][::-1],MD)
    b.face([(o0,F-.03,.0005),(o1,F-.03,.0005),(o1,D,.0005),(o0,D,.0005)],ST)
    c=(o0+o1)/2;bx(b,o0,o1,D-.02,D,1.86,zo,BK,'nwet',0);bx(b,o0,o1,D-.02,D,.80,.93,BK,'nwe',0);bx(b,o0,o0+.09,D-.02,D,.93,1.86,BK,'ntb');bx(b,o1-.09,o1,D-.02,D,.93,1.86,BK,'ntb');bx(b,c-.014,c+.014,D-.02,D,.93,1.86,BK,'ntb')
    Qd(b,o0+.09,o1-.09,.93,1.86,D,'gw_blue');panel(b,o0,o1,0,.80,D-.012,BK)
    for a in(o0+.09,c+.014):lat(b,a,.93,c-.014-o0-.09,.93,2,BK,D-.018,D-.002,.012,False,.09,.18)
    for s in(-1,1):b.box(c+s*.014,c+s*.088,D-.026,D-.0185,1.385,1.455,'gw_brass','n')
    b.tube((o1-.13,D-.06,1.0),(o1-.13,D-.06,1.10),.009,'gw_handle',6)
def longwall(b,R,side):
    """window wall: 3 bays of 3 casements, honey wood, blinds rolled up at the top, sill, white wall below. Local x: distance from the painting wall (north) or from the lattice wall (south)"""
    ln=[L-y for y in BY] if side=='n' else sorted(BY);P=[(0,.10 if side=='n' else .30)]+[(c-HW,c+HW) for c in ln]+[(L-(.30 if side=='n' else .10),L)]
    if side=='n':P[-1]=(L-.10,L)
    zs,z0,z1=.66,.90,2.62;hd=2.86
    W=lambda u,y:(XN+y,L-u) if side=='n' else (XS-y,u);rot=-90 if side=='n' else 90
    # wall below, sill
    for (a,c),(e,f) in zip(P,P[1:]):
        A,B_=c,e;w=(B_-A)/3
        Qd(b,A,B_,0,zs-.10,0,'gw_wall');bx(b,A,B_,-.02,0,0,.10,DK,'nb');bx(b,A,B_,-.13,0,zs,zs+.05,WD,'n',0);bx(b,A,B_,-.10,0,zs-.045,zs,MD,'nt',0);bx(b,A,B_,-.05,0,zs-.10,zs-.045,DK,'nt',0)
        bx(b,A,B_,-.012,0,zs+.05,z0-.12,MD,'nbtwe',0);bx(b,A,B_,-.035,0,2.75,hd,MD,'n',0);Qd(b,A,B_,hd,H,0,DK)
        for i in range(4):
            x=A+i*w
            if 0<i<3:bx(b,x-.045,x+.045,-.035,0,z0-.12,2.75,DK,'ntb')
            else:bx(b,x-(0 if i==0 else .035),x+(.035 if i==0 else 0),-.02,0,z0-.12,2.75,DK,'ntb')
        for i in range(3):
            c_=A+(i+.5)*w;s0,s1=A+i*w+(.045 if i else .035),A+(i+1)*w-(.045 if i<2 else .035);p,q=c_-.37,c_+.37
            bx(b,s0,p,-.012,.03,z0-.12,2.75,MD,'ntbw');bx(b,q,s1,-.012,.03,z0-.12,2.75,MD,'ntbe');bx(b,p,q,-.012,.03,z0-.12,z0,MD,'nbwe',0);bx(b,p,q,-.012,.03,z1,2.75,MD,'ntwe',0)
            for z,u in((z0,1),(z1,-1)):b.face([(p,.03,z),(p,.11,z),(q,.11,z),(q,.03,z)][::-u],DK)
            for x_,u in((p,1),(q,-1)):b.face([(x_,.03,z0),(x_,.11,z0),(x_,.11,z1),(x_,.03,z1)][::u],DK)
            Qd(b,p,q,z0,z1,.11,'in_sky');b.face([(p,.105,z0),(q,.105,z0),(q,.105,z1),(p,.105,z1)],'ins_gongzi_west_garden_'+side,[(i/3,0),((i+1)/3,0),((i+1)/3,1),(i/3,1)]);X,Y=W(c_,.012);R.put('winlat',X,Y,z0,rot)
            # handle, blind with its bar, chain
            hx=s1-.045 if i<2 else s0+.045;b.box(hx-.012,hx+.012,-.03,-.012,1.66,1.78,'gw_handle','n');b.box(hx-.10,hx+.012,-.045,-.03,1.755,1.78,'gw_handle')
            zb=2.80;y=-.075;Qd(b,s0-.030,s1+.030,zb,H-.075,y,'gw_blind');bx(b,s0-.030,s1+.030,y-.010,y,zb-.03,zb,'gw_blind','n');b.face([(s0-.03,y+.004,zb-.03),(s0-.03,y+.004,H-.1),(s1+.03,y+.004,H-.1),(s1+.03,y+.004,zb-.03)],'gw_blind')
            if i!=1:
                x=(A+.055) if i==0 else (B_-.055)
                for u in(0,.035):b.box(x+u-.0025,x+u+.0025,y-.02,y-.015,1.15,H-.08,'gw_chain','tb')
                b.box(x-.0025,x+.0375,y-.02,y-.015,1.145,1.15,'gw_chain')
        cs=[A+(i+.5)*w for i in range(3)]
        for c_ in cs:
            q=[(*W(c_-.36,-.02),z0),(*W(c_+.36,-.02),z0),(*W(c_+.36,-.02),z1),(*W(c_-.36,-.02),z1)];R.window(q,.62)
        if side=='n':X,Y=W((A+B_)/2,-.085);R.put('radiator',X,Y,0,rot)
        else:b.box((A+B_)/2-.04,(A+B_)/2+.04,-.008,0,.28,.36,'gw_plate','n')
        bx(b,A,B_,-.075,0,H-.075,H,DK,'nt',0)
    # posts: shallow round pilasters on the bay lines, squared strips in the corners
    for c in ln:
        rr=.36;t=math.degrees(math.asin(HW/rr));collar(b,rr,c,rr*math.cos(math.radians(t))-.004,270-t,270+t,12)
    a,c=P[0];bx(b,a,c,-.03,0,0,H,WD,'nbtw');a,c=P[-1];bx(b,a,c,-.03,0,0,H,WD,'nbte')
def east(b,R):
    """lattice wall seen from inside (09): x grows to the south. Column line at -CX; ten leaves between the column and the south wall"""
    a0=-CX+.25;a1=2.70;w=(a1-a0)/10;D=0
    bx(b,a0,-XS,-.05,0,0,.11,BK,'nbwe');bx(b,a0,-XS,-.05,0,2.73,2.95,BK,'nwe',0);bx(b,a0,-XS,-.02,0,3.40,H-.07,BK,'nwe',0);bx(b,a0,-XS,-.07,0,H-.07,H,DK,'nwe',0)
    for i in range(10):
        x=a0+i*w;c=x+w/2;s=(w-LEAF[0])/2;y=-.028
        for p,q in((x+.003,c-LEAF[0]/2),(c+LEAF[0]/2,x+w-.003)):bx(b,p,q,y,0,.11,2.73,BK,'ntb')
        b.face([(x-.003,-.004,.11),(x+.003,-.004,.11),(x+.003,-.004,2.73),(x-.003,-.004,2.73)],'gw_void')
        p,q=c-LEAF[0]/2,c+LEAF[0]/2;bx(b,p,q,y,0,2.68,2.73,BK,'ntwe',0);bx(b,p,q,y,0,1.16,1.22,BK,'nwe',0);Qd(b,p,q,1.22,2.68,-.002,'gw_frost2' if i in(8,9) else 'gw_frost');R.put('leaflat',-c,.026,1.22,180)
        panel(b,p,q,.97,1.16,-.010,BK,.02,.012);bx(b,p,q,y,0,.93,.97,BK,'nwe',0);panel(b,p,q,.32,.93,-.010,BK,.022,.012);bx(b,p,q,y,0,.28,.32,BK,'nwe',0);panel(b,p,q,.11,.28,-.010,BK,.018,.012)
    # frieze of five panels, clock on the third
    n=5;pw=.82;W_=(-XS-.30-a0);g=(W_-n*pw)/n
    p=a0
    for i in range(n):
        x=a0+g*.35+i*(pw+g);bx(b,p,x,-.035,0,2.95,3.40,BK,'ntb');Qd(b,x,x+pw,2.97,3.39,-.002,'gw_frost');bx(b,x,x+pw,-.02,0,2.95,2.97,BK,'nwe',0);bx(b,x,x+pw,-.02,0,3.39,3.40,BK,'nwe',0);R.put('friezelat',-(x+pw/2),.026,2.97,180);p=x+pw
    bx(b,p,-XS,-.035,0,2.95,3.40,BK,'nte');Qd(b,a1,-XS-.0,.11,2.73,-.004,BK)
    x=.08;bx(b,x-.27,x+.27,-.085,-.035,2.93,3.49,BK,'n');b.face([(x-.23,-.0855,2.98),(x+.23,-.0855,2.98),(x+.23,-.0855,3.44),(x-.23,-.0855,3.44)],'ins_gongzi_west_clock',[(0,0),(1,0),(1,1),(0,1)])
    # north end: the small door by which one comes in, two lattice fields above it
    e0,e1=-XN,-CX-.25;o0,o1=-3.80,-3.10;zo=1.98
    bx(b,e0,e1,-.05,0,H-.07,H,DK,'nwe',0);Qd(b,e0,e1,3.42,H-.07,-.02,BK);bx(b,e0,e1,-.045,0,2.80,2.95,BK,'nwe',0);bx(b,e0,e1,-.045,0,zo,2.10,BK,'nwe',0)
    for z0,z1,k in((2.95,3.42,2),(2.10,2.80,2)):
        bx(b,e0,o0-.02,-.02,0,z0,z1,BK,'ntb');bx(b,o1+.02,e1,-.02,0,z0,z1,BK,'ntb');Qd(b,o0-.02,o1+.02,z0,z1,-.002,'gw_frost')
        lat(b,o0-.02,z0,z1-z0,o1-o0+.04,2,BK,-.022,-.003,.016,True,.12,.115)
    bx(b,e0,o0,-.045,0,0,zo,BK,'nbt');bx(b,o1,e1,-.045,0,0,zo,BK,'nbt')
    c=(o0+o1)/2;y=-.018;s=.11;bx(b,o0,o1,y,0,1.90,zo,BK,'ntwe',0);bx(b,o0,o0+s,y,0,0,1.90,BK,'ntb');bx(b,o1-s,o1,y,0,0,1.90,BK,'ntb');bx(b,o0+s,o1-s,y,0,.85,.98,BK,'nwe',0);Qd(b,o0+s,o1-s,.98,1.90,-.002,'gw_frost');lat(b,o0+s,.98,o1-o0-2*s,.92,2,BK,-.02,-.003,.015,False,.10,.20)
    panel(b,o0+s,o1-s,.68,.85,-.006,BK,.018,.01);bx(b,o0+s,o1-s,y,0,.63,.68,BK,'nwe',0);panel(b,o0+s,o1-s,.10,.63,-.006,BK,.02,.01);bx(b,o0+s,o1-s,y,0,0,.10,BK,'nbwe',0)
    b.box(o0+.03,o0+.075,-.03,y,.94,1.12,'gw_brass','n');b.tube((o0+.052,-.055,1.03),(o0+.17,-.055,1.03),.009,'gw_brass',6);b.tube((o0+.052,-.03,1.03),(o0+.052,-.06,1.03),.009,'gw_brass',6)
    # engaged columns: at the column line and in the south corner
    collar(b,.26,-CX,.03,180+6,360-6,26);collar(b,.26,-XS-.09,.03,180+6,270+30,18);b.box(-CX+.10,-CX+.18,-.243,-.232,1.18,1.30,'gw_plate','n')
def ceiling(b,R):
    ox0,ox1,oy1,oy0=-2.30,2.705,L-1.44,L-8.73;z=H;bd,bw=.085,.095
    # white field round the opening, beams under it
    for a,c,e,f in((XS,XN,oy1,L),(XS,XN,0,oy0),(XS,ox0,oy0,oy1),(ox1,XN,oy0,oy1)):b.face([(a,f,z),(c,f,z),(c,e,z),(a,e,z)],'gw_ceil')
    xs=[.205+.55*k for k in range(-5,6)];B1=lambda x,y0,y1:bx(b,x-bw/2,x+bw/2,y0,y1,z-bd,z,DK,'tsn',1);B2=lambda y,x0,x1:bx(b,x0,x1,y-bw/2,y+bw/2,z-bd,z,DK,'twe',0)
    for x in xs:B1(x,oy1+.10,L-.03);B1(x,.03,oy0-.10)
    ys=[oy1-.05-.52*k for k in range(0,15)]
    for y in ys:
        if y>oy0-.05:B2(y,XS+.03,ox0-.10)
        if y>oy0-.05 and min(abs(y-q) for q in BY)>.16:B2(y,ox1+.10,XN-.03)
    # ring beam of the opening and the cove behind the brackets
    path=[(ox0,oy0),(ox0,oy1),(ox1,oy1),(ox1,oy0)];b.sweep(path,[(-.13,z),(-.13,z-.115),(-.10,z-.135),(.0,z-.135),(.0,z-.075)],DK,True);b.sweep(path,[(0,3.465),(0,3.542),(.07,3.55),(.142,3.585),(.205,3.64),(.252,3.71),(.278,3.79),(.285,3.862),(.375,3.862)],DK,True)
    r=.375;b.sweep(path,[(r,3.862),(r+.05,3.862),(r+.05,3.842),(r+.20,3.842),(r+.20,3.862),(r+.345,3.862)],DK,True)
    # tray: 3 x 5 luminous panels
    tx=[-1.58+k*1.27 for k in range(3)];ty=[oy1-.72-.93-k*1.22 for k in range(5)];gw,gl=.98,.93;zt=3.862;zg=3.945
    for i in range(2):
        a=tx[i]+gw;c=tx[i+1];y0,y1=ty[-1],ty[0]+gl;b.face([(a,y1,zt),(c,y1,zt),(c,y0,zt),(a,y0,zt)],DK,[(p/1.1,q/1.1) for p,q in((a,y1),(c,y1),(c,y0),(a,y0))]);bx(b,a+.075,c-.075,y0,y1,zt-.05,zt,DK,'tsn',1)
    for j in range(4):
        y1,y0=ty[j],ty[j+1]+gl
        for i in range(3):a,c=tx[i],tx[i]+gw;b.face([(a,y1,zt),(c,y1,zt),(c,y0,zt),(a,y0,zt)],DK,[(p/1.1,q/1.1) for p,q in((y1,a),(y1,c),(y0,c),(y0,a))])
        A=[tx[0]]+[v for i in range(2) for v in(tx[i]+gw+.075,tx[i+1]-.075)]+[tx[2]+gw]
        for a,c in zip(A[::2],A[1::2]):bx(b,a,c,y0+.075,y1-.075,zt-.05,zt,DK,'twe',0)
    # outer margin between the ring and the panels
    x0,x1,y0,y1=tx[0],tx[2]+gw,ty[-1],ty[0]+gl;X0,X1,Y0,Y1=ox0+.72,ox1-.72,oy0+.72,oy1-.72
    for a,c,e,f in((X0-.01,X1+.01,y1,Y1+.01),(X0-.01,X1+.01,Y0-.01,y0),(X0-.01,x0,y0,y1),(x1,X1+.01,y0,y1)):
        if c-a>.002 and f-e>.002:b.face([(a,f,zt),(c,f,zt),(c,e,zt),(a,e,zt)],DK)
    for i,x in enumerate(tx):
        for j,y in enumerate(ty):
            a,c,e,f=x,x+gw,y,y+gl;b.face([(a,f,zg),(c,f,zg),(c,e,zg),(a,e,zg)],'gw_tray')
            for p,q in(((a,e),(c,e)),((c,e),(c,f)),((c,f),(a,f)),((a,f),(a,e))):b.face([(*q,zt),(*p,zt),(*p,zg),(*q,zg)],'gw_warm')
            if (i,j)==(2,0):      # air outlet in the panel at the right of the far row (05)
                b.box(a+.22,a+.72,e+.10,e+.30,zg-.012,zg,'gw_grille','t')
                for k in range(16):b.box(a+.24+k*.03,a+.252+k*.03,e+.115,e+.285,zg-.0135,zg-.012,'gw_slot','t')
        R.lamp((x+gw/2,L-2.185-.93/2-1.22*2,zt-.09),72,(gw*.9,5.6),5600,'area')
    # brackets
    for k in range(-7,8):R.put('rib',.2025+.285*k,oy1,3.455,180);R.put('rib',.2025+.285*k,oy0,3.455,0)
    n=23;p=(oy1-oy0-.86)/(n-1)
    for k in range(n):y=oy0+.43+k*p;R.put('rib',ox0,y,3.455,-90);R.put('rib',ox1,y,3.455,90)
    for x,y,r in((ox0,oy0,-45),(ox1,oy0,45),(ox1,oy1,135),(ox0,oy1,-135)):R.put('rib_d',x,y,3.455,r)
    # beams from the free columns to the wall posts, and along the column line at the ends
    for y in BY:bx(b,CX+.2,XN,y-.10,y+.10,3.20,z,MD,'twe',0);bx(b,CX+.2,XN,y-.125,y+.125,3.42,z-.001,DK,'twe',0)
    # air grille in the north-west corner field (05), downlights over the walls
    b.box(3.12,3.74,L-1.05,L-.45,z-.012,z,'gw_grille','t');
    for k in range(9):b.box(3.15,3.71,L-1.0+k*.062,L-.985+k*.062,z-.0135,z-.012,'gw_slot','t')
    D=[(x,L-.80) for x in(-2.27,-.62,1.03,2.60)]+[(x,.80) for x in(-2.27,-.62,1.03,2.68)]+[(-2.68,y) for y in(L-2.27,L-3.83,L-5.39,L-6.95)]+[(3.40,y) for y in(L-2.27,L-4.35,L-5.91,L-7.99)]
    for x,y in D:R.put('downlight',x,y,z-.004);R.lamp((x,y,z-.03),34,.04,3000,'spot',(0,0,-1) if 1<y<L-1 else (0,.22 if y>5 else -.22,-1),None,82)
def build():
    R=Room('gongzi_west','工字厅西厅',spawn=(3.35,1.82,0,-64),ev=0.,door=(-117.97,-93.5,176))
    b=B('floor');cx,cy=-.055,L-5.44;cw,cl=2.55,4.05;a,c,e,f=cx-cw,cx+cw,cy-cl,cy+cl
    for p in((XS,XN,0,e),(XS,XN,f,L),(XS,a,e,f),(c,XN,e,f)):b.face([(p[0],p[2],0),(p[1],p[2],0),(p[1],p[3],0),(p[0],p[3],0)],ST)
    for sx in(-1,1):
        for sy in(-1,1):
            q=[(cx,cy,.012),(cx+sx*cw,cy,.012),(cx+sx*cw,cy+sy*cl,.012),(cx,cy+sy*cl,.012)];uv=[(0,1),(1,1),(1,0),(0,0)];b.face(q if sx*sy>0 else q[::-1],G+'carpet',uv if sx*sy>0 else uv[::-1])
    b.box(a,c,e,f,0,.012,'gw_fringe','tb');R.add(b)
    b=B('west');b.at(0,L,0,0);west(b,R);b.pop();R.add(b)
    b=B('east');b.at(0,0,0,180);east(b,R);b.pop();R.add(b)
    b=B('north');b.at(XN,L,0,-90);longwall(b,R,'n');b.pop();R.add(b)
    b=B('south');b.at(XS,0,0,90);longwall(b,R,'s');b.pop();R.add(b)
    b=B('columns')
    for y in BY:collar(b,.26,CX,y,zt=H-.12);b.lathe([(.262,3.38),(.285,3.40),(.285,H-.10),(0,H-.10)],DK,40,CX,y)
    R.add(b);b=B('ceiling');ceiling(b,R);R.add(b)
    # furniture. Two chairs of honour in front of the hanging, six on each long side with tables between
    R.put('armchair',-.80,L-1.70,.012,3);R.put('armchair',.80,L-1.70,.012,-3);R.put('table_c',0,L-1.86,.012)
    for s in(-1,1):R.put('cup',s*.17,L-1.84,.612,-90+s*70)
    s0=2.32;seq='CTCCTCCTC';y=s0
    for q in seq:
        l=.905 if q=='C' else .60;c=y+l/2;y+=l
        if q=='C':R.put('armchair',2.02,L-c,.012,-90);R.put('armchair',-2.12,L-c,.012,90)
        else:
            for x,r in((1.98,-90),(-2.08,90)):
                R.put('table_r',x,L-c,.012,r)
                for t in(-1,1):R.put('cup',x-(.12 if x>0 else -.12),L-c+t*.15,.592,r+t*25)
    R.put('plant',-2.27,L-.42,0,20);R.put('plant',2.10,L-.42,0,160);
    R.put('screen',-.05,.52,0,180);R.put('desk',-.05,1.02,0,180);R.put('fern',-2.62,.42,0,0);R.put('coat',2.36,.42,0,30)
    R.exit(3.08,3.82,0,.6)
    R.view('壁挂',(-.014,L-8.55,1.6),(0,L,1.62),58.4);R.view('全厅',(.95,1.75,1.6),(-2.3,L,1.5),66);R.view('格扇墙',(-.05,L-3.6,1.6),(-.1,0,1.55),50);R.view('柱廊',(3.2,5.2,1.6),(3.0,L,1.45),60);R.view('主位',(-1.2,L-4.2,1.6),(.75,L,1.35),52)
    return R
