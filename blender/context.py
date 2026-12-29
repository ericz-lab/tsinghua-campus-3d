"""Buildings around the old campus (everything that no other module owns), in world metres.
A building = masses (footprint polygon + storeys + window style + roof) in the building's own frame: origin = OSM
centroid, axes along its walls, so outlines read off the rectified satellite picture can be typed in directly.
Roofs are the upper envelope of convex pitched pieces, so hips, ridges and valleys always meet exactly."""
from kit import *
import json, random
PLACE=(0,0,0)
PLAIN.update(roof_pale=((.36,.35,.32),.85,0),roof_dark=((.085,.085,.085),.9,0),roof_mid=((.23,.225,.21),.9,0),roof_olive=((.13,.135,.11),.8,0),roof_rust=((.19,.105,.082),.6,.1),roof_slate=((.085,.095,.115),.45,.35),
  conc=((.42,.41,.38),.8,0),band=((.66,.63,.57),.7,0),glass_b=((.055,.075,.09),.06,0),glass_c=((.17,.165,.15),.2,0),skylight=((.16,.24,.30),.08,.1),frame_al=((.36,.37,.38),.4,.4),acbox=((.60,.60,.58),.5,0),grille=((.05,.05,.05),.7,0),
  paint_green=((.018,.105,.075),.5,0),paint_blue=((.02,.055,.19),.5,0),redcol=((.165,.022,.016),.42,0),redwood=((.115,.022,.016),.5,0),paper=((.30,.27,.22),.7,0),pipe=((.30,.29,.27),.5,0),greytrim=((.13,.132,.135),.85,0),lead=((.16,.165,.17),.6,.2))
class B(B):
    """kit builder with the end caps of open sweeps turned outwards"""
    _cap=False
    def fill(s,pts,m,holes=()):
        if s._cap is not None:super().fill(pts[::-1] if s._cap else pts,m,holes)
    def sweep(s,path,prof,m,closed=False,z=0,cap=True):s._cap=(not closed) if cap else None;super().sweep(path,prof,m,closed,z);s._cap=False   # cap=False: the ends stay open
D=json.load(open(ROOT+'/data/plan.json'));BLD={q['id']:q for q in D['buildings']}
NEAR=2  # detail levels: 2 near, 1 normal, 0 far
# ------------------------------------------------------------------ plane geometry
def angle(q):
    s=c=0
    for a,b in zip(q,q[1:]):
        l=math.hypot(b[0]-a[0],b[1]-a[1]);t=4*math.atan2(b[1]-a[1],b[0]-a[0]);s+=l*math.sin(t);c+=l*math.cos(t)
    return math.atan2(s,c)/4
def area(q): return sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))/2
def frame(i):
    """(cx,cy,angle deg, footprint in the building frame, CCW)"""
    q=BLD[i]['outer'][0];A=angle(q);cx,cy=BLD[i]['c'];c,s=math.cos(A),math.sin(A)
    r=[((x-cx)*c+(y-cy)*s,-(x-cx)*s+(y-cy)*c) for x,y in q[:-1]]
    return cx,cy,math.degrees(A),(r if area(r)>0 else r[::-1])
def ortho(q,tol=1.0):
    """snap a nearly rectangular outline to clean right angles"""
    def cl(v):
        v=sorted(v);g=[[v[0]]]
        for x in v[1:]: g[-1].append(x) if x-g[-1][-1]<tol else g.append([x])
        return {x:sum(k)/len(k) for k in g for x in k}
    X,Y=cl([p[0] for p in q]),cl([p[1] for p in q]);r=[(X[a],Y[b]) for a,b in q];o=[]
    for p in r:
        if not o or p!=o[-1]:o.append(p)
    if o[0]==o[-1]:o.pop()
    return [p for i,p in enumerate(o) if abs((p[0]-o[i-1][0])*(o[(i+1)%len(o)][1]-p[1])-(p[1]-o[i-1][1])*(o[(i+1)%len(o)][0]-p[0]))>1e-6]
def inside(q,x,y):
    r=False
    for i in range(len(q)):
        (a,b),(c,d)=q[i-1],q[i]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:r=not r
    return r
def R(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def maxrects(q):
    """all maximal rectangles inside a right-angled outline"""
    X=sorted({round(p[0],3) for p in q});Y=sorted({round(p[1],3) for p in q});n,m=len(X)-1,len(Y)-1
    C=[[inside(q,(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2) for j in range(m)] for i in range(n)]
    ok=lambda a,b,c,d:a>=0 and c>=0 and b<n and d<m and all(C[i][j] for i in range(a,b+1) for j in range(c,d+1))
    return [(X[a],X[b+1],Y[c],Y[d+1]) for a in range(n) for b in range(a,n) for c in range(m) for d in range(c,m) if ok(a,b,c,d) and not(ok(a-1,b,c,d) or ok(a,b+1,c,d) or ok(a,b,c-1,d) or ok(a,b,c,d+1))]
def partition(q):
    """split a right-angled outline into rectangles, longest wings first"""
    out=[]
    X=sorted({round(p[0],3) for p in q});Y=sorted({round(p[1],3) for p in q});left={(i,j) for i in range(len(X)-1) for j in range(len(Y)-1) if inside(q,(X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2)}
    while left:
        best=None
        for a,c in left:
            for b in range(a,len(X)-1):
                for d in range(c,len(Y)-1):
                    if all((i,j) in left for i in range(a,b+1) for j in range(c,d+1)):
                        w,h=X[b+1]-X[a],Y[d+1]-Y[c];k=(max(w*1.6,h)*min(1,min(w,h)/5)+.01*w*h,a,b,c,d);best=max(best,k) if best else k
        _,a,b,c,d=best;out.append((X[a],X[b+1],Y[c],Y[d+1]));left-={(i,j) for i in range(a,b+1) for j in range(c,d+1)}
    return out
def clip(q,h):
    """keep the part of convex polygon q where h=(a,b,c): a*x+b*y+c>=0"""
    o=[];v=[h[0]*x+h[1]*y+h[2] for x,y in q]
    for i in range(len(q)):
        p,r,a,b=q[i-1],q[i],v[i-1],v[i]
        if (a>=0)!=(b>=0):t=a/(a-b);o.append((p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t))
        if b>=0:o.append(r)
    return o if len(o)>2 and abs(area(o))>1e-4 else []
neg=lambda h:(-h[0],-h[1],-h[2])
sub=lambda f,g:(f[0]-g[0],f[1]-g[1],f[2]-g[2])
ev=lambda f,x,y:f[0]*x+f[1]*y+f[2]
class Pitch:
    """convex roof piece: every 'h' edge carries a plane rising inwards from height z, 'g' edges only bound it"""
    def __init__(s,q,z,slope,ends=None,over=0,gover=None):
        s.q=q;s.pl=[];s.ed=[];s.core=[];n=len(q);ends=ends or 'h'*n;gover=over if gover is None else gover;s.gable=[]
        for i in range(n):
            (a,b),(c,d)=q[i],q[(i+1)%n];l=math.hypot(c-a,d-b);nx,ny=-(d-b)/l,(c-a)/l;o=over if ends[i]=='h' else gover;h=(nx,ny,-(a*nx+b*ny)+o);s.ed.append(h);s.core.append(h if ends[i]=='h' else (nx,ny,h[2]-o))
            if ends[i]=='h':s.pl.append((nx*slope,ny*slope,h[2]*slope+z))
            else:s.gable.append(i)
        big=[(-999,-999),(999,-999),(999,999),(-999,999)]
        for h in s.ed:big=clip(big,h)
        s.plan=big
    def z(s,x,y): return min(ev(p,x,y) for p in s.pl) if all(ev(e,x,y)>=-1e-6 for e in s.ed) else -1e9
def roof(b,P,m,cap=.11,capm=None):
    """upper envelope of Pitch pieces: visible faces only, then ridge and hip caps"""
    capm=capm or m
    for i,p in enumerate(P):
        for k,f in enumerate(p.pl):
            q=p.plan
            for l,g in enumerate(p.pl):
                if l!=k and q:q=clip(q,sub(g,f))
            L=[q] if q else []
            for j,o in enumerate(P):
                if j==i:continue
                e=1e-5 if j<i else -1e-5;H=[(*(sub(g,f)[:2]),sub(g,f)[2]+e) for g in o.pl]+o.core;N=[]
                for q in L:
                    t=q
                    for h in H:t=clip(t,h) if t else t
                    if not t or area(t)<.004:N.append(q);continue
                    for h in H:
                        u=clip(q,neg(h))
                        if u and area(u)>.0005:N.append(u)
                        q=clip(q,h)
                        if not q:break
                L=N
            for q in L:b.face([(x,y,ev(f,x,y)) for x,y in q],m)
    seen=set();env=lambda x,y:max(p.z(x,y) for p in P)
    for p in P:
        for k,f in enumerate(p.pl):
            q=p.plan
            for l,g in enumerate(p.pl):
                if l!=k and q:q=clip(q,sub(g,f))
            for i in range(len(q)):
                A,C=q[i-1],q[i];mx,my=(A[0]+C[0])/2,(A[1]+C[1])/2;L=math.hypot(A[0]-C[0],A[1]-C[1])
                if L<.3 or not any(abs(ev(g,mx,my)-ev(f,mx,my))<1e-4 for g in p.pl[k+1:]):continue
                n=max(2,int(L/.4));dx,dy=(C[0]-A[0])/L,(C[1]-A[1])/L;run=None;S=[]
                for s in range(n):
                    t=(s+.5)/n;x,y=A[0]+(C[0]-A[0])*t,A[1]+(C[1]-A[1])*t;z=ev(f,x,y);key=(round(x*2),round(y*2),round(z*2))
                    ok=key not in seen and env(x,y)<z+1e-3 and max(env(x-dy*.12,y+dx*.12),z-9)+max(env(x+dy*.12,y-dx*.12),z-9)<2*z-.01
                    if ok:S.append(key);run=[s,s] if run is None else [run[0],s]
                    if (not ok or s==n-1) and run:
                        u,v=run[0]/n,(run[1]+1)/n;a=(A[0]+(C[0]-A[0])*u,A[1]+(C[1]-A[1])*u);c=(A[0]+(C[0]-A[0])*v,A[1]+(C[1]-A[1])*v)
                        ridge(b,(*a,ev(f,*a)),(*c,ev(f,*c)),cap,capm);run=None
                seen.update(S)
def ridge(b,a,c,r,m):
    """half-round cap along a ridge or hip, four sides"""
    a,c=V(a),V(c);d=(c-a);l=d.length
    if l<.25:return
    t=V((-d.y,d.x,0)).normalized();up=d.cross(t).normalized()*(-1)
    if up.z<0:up=-up
    pr=[(t*r*1.15-up*r*.35),(t*r*.75+up*r*.55),(-t*r*.75+up*r*.55),(-t*r*1.15-up*r*.35)]
    for p,q in zip(pr,pr[1:]):b.face([a+p,a+q,c+q,c+p],m)
    b.face([a+p for p in pr][::-1],m);b.face([c+p for p in pr],m)
# ------------------------------------------------------------------ parts, in the frame of one wall (x along the wall, -y outside)
def style(**k):
    d=dict(bay=3.4,w=1.5,h=2.0,sill=.9,cols=2,rows=3,fr='frame_white',sm='granite',lint='conc',arch=0,pier=0,pierm=None,ac=0,mg=.9,rev=.2,panel=None,ear=0,curt=.22,dbl=0,fw=.06,min=2.2);d.update(k);return d
def pane(b,x0,x1,z0,z1,y,S,lv,rng):
    """frame, glass and bars for a rectangular opening"""
    f=S['fw'];fm=S['fr'];a,c,e,g=x0+f,x1-f,z0+f,z1-f
    o=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)];i=[(a,y,e),(c,y,e),(c,y,g),(a,y,g)];G='glass_c' if rng.random()<S['curt'] else ('glass' if rng.random()<.8 else 'glass_b')
    for k in range(4):b.face([o[k],o[(k+1)%4],i[(k+1)%4],i[k]],fm)
    if lv: 
        for k in range(4):p,q=i[k],i[(k+1)%4];b.face([p,q,(q[0],y+.06,q[2]),(p[0],y+.06,p[2])],fm)
    d=.06 if lv else .01;b.face([(a,y+d,e),(c,y+d,e),(c,y+d,g),(a,y+d,g)] if lv else [(x0,y+d,z0),(x1,y+d,z0),(x1,y+d,z1),(x0,y+d,z1)],G)
    t=.024 if lv else .03
    for k in range(1,S['cols']):
        x=a+(c-a)*k/S['cols']
        if lv>1:b.box(x-t,x+t,y+.01,y+d,e,g,fm,'nbt')
        else:b.face([(x-t,y+d-.008,e),(x+t,y+d-.008,e),(x+t,y+d-.008,g),(x-t,y+d-.008,g)],fm)
    for k in range(1,S['rows']):
        z=e+(g-e)*(k/S['rows'] if S['rows']!=2 else .68);w=t if S['rows']<4 else t*.7
        if lv>1:b.box(a,c,y+.014,y+d,z-w,z+w,fm,'nwe')
        else:b.face([(a,y+d-.01,z-w),(c,y+d-.01,z-w),(c,y+d-.01,z+w),(a,y+d-.01,z+w)],fm)
def win(b,xc,z,S,m,lv,rng,w=None,h=None):
    w=w or S['w'];h=h or S['h'];x0,x1=xc-w/2,xc+w/2;r=S['rev'];rm=S.get('rm') or m
    b.face([(x0,0,z),(x0,r,z),(x0,r,z+h),(x0,0,z+h)],rm);b.face([(x1,0,z),(x1,r,z),(x1,r,z+h),(x1,0,z+h)][::-1],rm);b.face([(x0,0,z+h),(x0,r,z+h),(x1,r,z+h),(x1,0,z+h)],rm)
    if S['sm'] and lv:b.box(x0-.08,x1+.08,-.07,r,z-.11,z,S['sm'],'n')
    else:b.face([(x0,0,z),(x1,0,z),(x1,r,z),(x0,r,z)],S['sm'] or m)
    if S['lint'] and lv:
        q=[(x0-.14,-.03,z+h),(x1+.14,-.03,z+h),(x1+.14,-.03,z+h+.24),(x0-.14,-.03,z+h+.24)];b.face(q,S['lint']);b.face([(x0-.14,0,z+h),(x1+.14,0,z+h),q[1],q[0]],S['lint']);b.face([q[3],q[2],(q[2][0],0,q[2][2]),(q[3][0],0,q[3][2])],S['lint'])
        for e in(0,1):
            p,s=q[e],q[3-e];k=[(p[0],0,p[2]),p,s,(s[0],0,s[2])];b.face(k if e==0 else k[::-1],S['lint'])
    if S.get('jamb') and lv:
        for e in(x0-.2,x1):b.box(e,e+.2,-.04,.02,z,z+h,S['jamb'],'nbt')
    if S['dbl'] and w>1.6:
        k=.16;pane(b,x0,xc-k,z,z+h,r-.05,S,lv,rng);pane(b,xc+k,x1,z,z+h,r-.05,S,lv,rng);b.box(xc-k,xc+k,.02,r,z,z+h,m,'nbt')
    else:pane(b,x0,x1,z,z+h,r-.04,S,lv,rng)
    if S['panel'] and z-S['sill']>2:b.box(x0,x1,-.025,.02,z-S['sill']+.12,z-.18,S['panel'],'n')
    if lv and rng.random()<S['ac']:
        x=xc+rng.choice((-1,1))*(w/2+.1);q=z-.74;b.box(x-.42,x+.42,-.42,-.1,q,q+.56,'acbox','n');b.face([(x-.12+.22*math.cos(t*math.pi/4),-.424,q+.3+.22*math.sin(t*math.pi/4)) for t in range(8)],'grille');b.box(x-.45,x+.45,-.45,0,q-.05,q,'pipe','n')
def stairs(b,xc,w,z,land=1.3,m='granite',cheek=True):
    n=max(1,round(z/.15));r=z/n
    for i in range(n):y=-(land+(n-1-i)*.31);b.box(xc-w/2,xc+w/2,y,0,r*i,r*(i+1),m,'nb')
    if cheek and n>2:
        for e in(-1,1):b.box(xc+e*(w/2+.18)-.18,xc+e*(w/2+.18)+.18,-(land+n*.31-.05),0,0,z+.16,m,'nb')
def leafdoor(b,x0,x1,z0,z1,y,fm,n=2,fan=.5):
    """panelled, part-glazed leaves with a transom light"""
    zt=z1-fan;b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],'glass')
    b.box(x0,x1,y-.07,y,zt-.05,zt+.05,fm,'n')
    for i in range(n+1):x=x0+(x1-x0)*i/n;b.box(max(x-.06,x0),min(x+.06,x1),y-.06,y,z0,z1,fm,'nb')
    for i in range(n):
        a,c=x0+(x1-x0)*i/n+.06,x0+(x1-x0)*(i+1)/n-.06;b.box(a,c,y-.045,y,z0,z0+(zt-z0)*.4,fm,'nb');b.box(a,c,y-.045,y,z0+(zt-z0)*.72,z0+(zt-z0)*.76,fm,'n');b.box(a+.1,c-.1,y-.06,y-.04,z0+.15,z0+(zt-z0)*.4-.12,fm,'n')
        b.box(c-.06 if i%2==0 else a+.02,c-.02 if i%2==0 else a+.06,y-.12,y-.05,z0+.95,z0+1.25,'gold','n')
    b.box(x0,x1,y-.07,y,z1-.08,z1,fm,'n')
def door(b,xc,za,kind,w,h,m,fm,lv,mz):
    """opening is cut by walls(); everything around it is here"""
    r=.34;x0,x1=xc-w/2,xc+w/2;z1=za+h
    b.face([(x0,0,za),(x0,r,za),(x0,r,z1),(x0,0,z1)],m);b.face([(x1,0,za),(x1,r,za),(x1,r,z1),(x1,0,z1)][::-1],m);b.face([(x0,0,z1),(x0,r,z1),(x1,r,z1),(x1,0,z1)],m);b.face([(x0,0,za),(x1,0,za),(x1,r,za),(x0,r,za)],'granite')
    leafdoor(b,x0,x1,za,z1,r,fm,2 if w<2.8 else 4,min(.6,h*.2));stairs(b,xc,w+(2.1 if kind=='porch' else 1.1),za-mz,2.15 if kind=='porch' else 1.3) if mz==0 and kind!='flush' else None
    if kind=='canopy':
        b.box(xc-w/2-.7,xc+w/2+.7,-1.6,0,z1+.18,z1+.38,'conc','n');b.box(xc-w/2-.74,xc+w/2+.74,-1.64,-1.5,z1+.14,z1+.46,'band')
        for e in(-1,1):b.tube((xc+e*(w/2+.5),-1.4,z1+.4),(xc+e*(w/2+.5),0,z1+1.3),.025,'iron',5)
    if kind in('surround','flush'):
        for e in(-1,1):b.box(xc+e*(w/2+.27)-.27,xc+e*(w/2+.27)+.27,-.16,0,za,z1,'granite','nb');b.box(xc+e*(w/2+.27)-.33,xc+e*(w/2+.27)+.33,-.22,0,za,za+.35,'granite','nb')
        b.box(x0-.62,x1+.62,-.2,0,z1,z1+.5,'granite','n');b.box(x0-.8,x1+.8,-.42,0,z1+.5,z1+.66,'granite','n')
    if kind=='porch':
        for e in(-1,1):
            c=xc+e*(w/2+.35);b.box(c-.24,c+.24,-1.85,-1.37,za,za+.22,'granite','b');b.cyl(.17,za+.22,z1+.1,'marble',c,-1.61,14,False);b.box(c-.24,c+.24,-1.85,-1.37,z1+.1,z1+.25,'marble','')
        b.box(x0-.85,x1+.85,-2.0,0,z1+.25,z1+.62,'marble','n');b.box(x0-1.,x1+1.,-2.15,0,z1+.62,z1+.78,'marble','n')
class Bld:
    """collects masses, then builds walls (windows only where nothing stands in front), eaves and one shared roof"""
    def __init__(s,i,lv=1,name=None):
        s.id=i;s.cx,s.cy,s.A,s.fp=frame(i);nm=BLD[i]['name'];s.name=name or f"ctx_{i}"+(f"_{nm}" if nm else '');s.b=B(s.name);s.M=[];s.lv=lv;s.rng=random.Random(i);s.P={}
    def mass(s,q,st,mat_,S,roof_,doors=(),z=0,pl=.6,plm='granite',str_=(),strm='band',cor=None,noeave='',lv=None,brk=0,blank=''):
        """q outline CCW or (x0,x1,y0,y1); st storey heights; roof_ ('hip',slope,tile,over) ('gable',slope,tile,over,'x'|'y') ('flat',mat,parapet[,coping]); doors [(side,pos,kind,w,h)]"""
        q=R(*q) if not isinstance(q[0],tuple) else q
        if roof_ and roof_[0]=='gable':X=[p[0] for p in q];Y=[p[1] for p in q];q=R(min(X),max(X),min(Y),max(Y))
        s.M.append(dict(q=q,st=st,m=mat_,S=S if isinstance(S,(list,tuple)) else [S]*len(st),roof=roof_,doors=doors,z=z,pl=pl,plm=plm,str=str_,strm=strm,cor=cor,top=z+pl+sum(st),lv=s.lv if lv is None else lv,brk=brk,blank=blank));return s.M[-1]
    def hidden(s,m,x,y,z):
        return any(o is not m and o['z']-.1<=z<o['top']+(o['roof'][2]+.2 if o['roof'] and o['roof'][0]=='flat' else .3) and inside(o['q'],x,y) for o in s.M)
    def walls(s,m):
        b,q,lv,rng=s.b,m['q'],m['lv'],s.rng;ph=m['roof'][2] if m['roof'] and m['roof'][0]=='flat' else 0
        for i in range(len(q)):
            p,r=q[i],q[(i+1)%len(q)];L=math.hypot(r[0]-p[0],r[1]-p[1]);t=math.atan2(r[1]-p[1],r[0]-p[0]);dx,dy=math.cos(t),math.sin(t);side='s' if dx>.7 else 'n' if dx<-.7 else 'e' if dy>0 else 'w'
            with b.at(p[0],p[1],0,math.degrees(t)):
                za=m['z'];b.face([(0,0,za),(L,0,za),(L,0,za+m['pl']),(0,0,za+m['pl'])],m['m']) if m['pl'] else 0;za+=m['pl']
                for k,h in enumerate(m['st']):
                    S=m['S'][k];ops=[]
                    if S and k==len(m['st'])-1 and m['roof'] and m['roof'][0]!='flat' and S['sill']+S['h']>h-.92:S=dict(S,h=h-.92-S['sill'])
                    if k==0:
                        for d in m['doors']:
                            if d[0]!=side:continue
                            x=(d[1]-p[0])*dx if side in'sn' else (d[1]-p[1])*dy
                            if .3<x-d[3]/2 and x+d[3]/2<L-.3 and (len(d)<6 or abs((p[1] if side in'sn' else p[0])-d[5])<1):ops.append((x-d[3]/2,x+d[3]/2,za,za+d[4],d))
                    if S and L>S['min'] and side not in m['blank']:
                        n=max(1,round((L-2*S['mg'])/S['bay'])) if L-2*S['mg']>S['w']+.2 else (1 if L>S['w']+.7 else 0)
                        bw=(L-2*S['mg'])/n if n else 0;ww=min(S['w'],bw-.35) if n>1 else S['w']
                        for j in range(n):
                            x=S['mg']+bw*(j+.5)
                            if any(x+ww/2+.25>o[0] and x-ww/2-.25<o[1] for o in ops if len(o)==5 and o[4]):continue
                            z=za+S['sill']
                            if s.hidden(m,p[0]+dx*x+dy*.7,p[1]+dy*x-dx*.7,z+S['h']*.5):continue
                            ops.append((x-ww/2,x+ww/2,z,z+S['h'],None))
                    ops.sort(key=lambda o:o[0]);x=0;zb=za+h
                    if S and S['arch'] and any(o[4] is None for o in ops):
                        O=[arch(o[0],o[1],o[2],o[3],8,None if S['arch']==1 else S['arch']) if o[4] is None else rect(*o[:4]) for o in ops];wall(b,0,L,za,zb,m['m'],[],0) if not O else b.fill([(0,0,za),(L,0,za),(L,0,zb),(0,0,zb)],m['m'],[[(x,0,z) for x,z in o] for o in O])
                        for o,u in zip(O,ops):
                            if u[4] is None:
                                for e in range(len(o)):
                                    a,c=o[e],o[(e+1)%len(o)];b.face([(a[0],0,a[1]),(c[0],0,c[1]),(c[0],S['rev'],c[1]),(a[0],S['rev'],a[1])],m['m'])
                                window(b,o,S['rev']-.05,S['fr'],S['cols'],S['rows'],.07,.035);b.box(u[0]-.08,u[1]+.08,-.07,S['rev'],u[2]-.12,u[2],S['sm'],'n')
                    else:
                        for o in ops:
                            b.face([(x,0,za),(o[0],0,za),(o[0],0,zb),(x,0,zb)],m['m'])
                            if o[2]>za+1e-3:b.face([(o[0],0,za),(o[1],0,za),(o[1],0,o[2]),(o[0],0,o[2])],m['m'])
                            b.face([(o[0],0,o[3]),(o[1],0,o[3]),(o[1],0,zb),(o[0],0,zb)],m['m']);x=o[1]
                        b.face([(x,0,za),(L,0,za),(L,0,zb),(x,0,zb)],m['m'])
                        for o in ops:
                            if o[4] is None:win(b,(o[0]+o[1])/2,o[2],S,m['m'],lv,rng,o[1]-o[0])
                    for o in ops:
                        if o[4]:door(b,(o[0]+o[1])/2,za,o[4][2],o[1]-o[0],o[4][4],m['m'],S.get('dfr','frame_green') if S else 'frame_green',lv,m['z'])
                    za=zb
                S=m['S'][0]
                if S and S['pier'] and L>6 and side not in m['blank']:
                    n=max(1,round((L-2*S['mg'])/S['bay']));bw=(L-2*S['mg'])/n
                    for j in range(n+1):
                        x=S['mg']+bw*j;x=max(.22,min(L-.22,x))
                        if not s.hidden(m,p[0]+dx*x+dy*.7,p[1]+dy*x-dx*.7,m['z']+m['pl']+1):b.box(x-.2,x+.2,-S['pier'],0,m['z']+m['pl'],m['top']-.02,S['pierm'] or m['m'],'nbt');b.box(x-.24,x+.24,-S['pier']-.04,0,m['top']-.3,m['top']-.02,m['strm'],'n')
                if ph:b.face([(0,0,za),(L,0,za),(L,0,za+ph),(0,0,za+ph)],m['m'])
                if lv and L>14 and side not in m['blank']:
                    for x in(.45,L-.45):b.box(x-.05,x+.05,-.12,0,m['z']+.2,m['top']-.2,'pipe','nb')
        if m['pl'] and m['z']<.1:b.sweep(q,[(.1,0),(.1,m['pl']-.1),(0,m['pl'])],m['plm'],True)
        for z in m['str']:b.sweep(q,[(0,z),(.09,z+.04),(.09,z+.2),(0,z+.26)],m['strm'],True)
    def eaves(s,m):
        k,q,z=m['roof'],m['q'],m['top'];b=s.b;o=k[3]
        E=lambda w:[(0,z-.62),(.09,z-.56),(.09,z-.36),(.03,z-.34)] if w==0 else [(.03,z-.24),(o-.02,z-.18),(o-.02,z-.12),(o+.1,z-.12),(o+.1,z+.02),(o,z+.02),(o,z)]
        em=k[5] if len(k)>5 else 'wood_eave'
        if k[0]=='hip':
            for w,n in((0,m['strm']),(1,em)):b.sweep(q,E(w),n,True)
            b.sweep(q,[(.03,z-.36),(.03,z-.2)],m['m'],True)
            s.P.setdefault((k[2]),[]).extend([Pitch(R(*r),z,k[1],None,o) for r in maxrects(q)] if all(abs(q[i][0]-q[i-1][0])<1e-6 or abs(q[i][1]-q[i-1][1])<1e-6 for i in range(len(q))) else [Pitch(q,z,k[1],None,o)])
            edges=[(q[i],q[(i+1)%len(q)]) for i in range(len(q))]
        else:
            x0,x1,y0,y1=q[0][0],q[1][0],q[0][1],q[2][1];ax=k[4];g=min(o,.45)
            lines=[((x0-g,y0),(x1+g,y0)),((x1+g,y1),(x0-g,y1))] if ax=='x' else [((x1,y0-g),(x1,y1+g)),((x0,y1+g),(x0,y0-g))]
            for a in lines:
                u=((a[1][0]-a[0][0]),(a[1][1]-a[0][1]));l=math.hypot(*u);u=(u[0]/l*g,u[1]/l*g);wl=((a[0][0]+u[0],a[0][1]+u[1]),(a[1][0]-u[0],a[1][1]-u[1]))
                b.sweep(a,E(1),em,cap=False);b.sweep(wl,E(0),m['strm']);b.sweep(wl,[(.03,z-.36),(.03,z-.2)],m['m'])
            s.P.setdefault((k[2]),[]).append(Pitch(R(x0,x1,y0,y1),z,k[1],'hghg' if ax=='x' else 'ghgh',o,g))
            H=((y1-y0) if ax=='x' else (x1-x0))/2;W=(x1-x0) if ax=='x' else (y1-y0);e=o*k[1];zr=z+e+H*k[1]
            for sg in(-1,1):
                # local frame: x across the gable, -y outside
                c=((x1 if sg>0 else x0),(y0+y1)/2) if ax=='x' else ((x0+x1)/2,(y1 if sg>0 else y0));r=(90 if sg>0 else -90) if ax=='x' else (180 if sg>0 else 0)
                with b.at(c[0],c[1],0,r):
                    b.fill([(-H,0,z),(H,0,z),(H,0,z+e-.12),(0,0,zr-.12),(-H,0,z+e-.12)],m['m'])
                    for d in(-1,1):
                        # closed box end of the eave, then the rake board with its soffit up to the ridge; the tiles end exactly on their upper edge
                        F=lambda f:b.face([(d*x,y,w) for x,y,w in (f if d>0 else f[::-1])],em);h_=H+.03;zt=lambda x:z+(H+o-x)*k[1];t=.2;zi=max(zt(h_)-t,z-.24)
                        C_=[(d*x,-g,w) for x,w in((h_,z-.24),(H+o-.02,z-.18),(H+o-.02,z-.12),(H+o+.1,z-.12),(H+o+.1,z+.02),(H+o,z+.02),(H+o,z),(h_,zt(h_)))];b.fill(C_ if d>0 else C_[::-1],em)
                        F([(0,-g,zr-t),(h_,-g,zi),(h_,-g,zt(h_)),(0,-g,zr)]);F([(0,0,zr-t),(h_,0,zi),(h_,-g,zi),(0,-g,zr-t)])
                        if zi>z-.239:F([(h_,-g,z-.24),(h_,-g,zi),(h_,0,zi),(h_,0,z-.24)])
                    if m['lv'] and H>3.5:
                        zc=z+H*k[1]*.42;b.fill([(.5*math.cos(t*math.pi/6),-.006,zc+.5*math.sin(t*math.pi/6)) for t in range(12)],'grille')
                        for t in range(12):
                            a,c2=t*math.pi/6,(t+1)*math.pi/6;b.face([(.5*math.cos(a),-.012,zc+.5*math.sin(a)),(.68*math.cos(a),-.012,zc+.68*math.sin(a)),(.68*math.cos(c2),-.012,zc+.68*math.sin(c2)),(.5*math.cos(c2),-.012,zc+.5*math.sin(c2))],m['strm'])
                        for t in range(-3,4):b.box(-.42,.42,-.03,-.007,zc+t*.13-.02,zc+t*.13+.02,'pipe','n')
            edges=lines
        if m['brk']:
            for a,c in edges:
                L=math.hypot(c[0]-a[0],c[1]-a[1]);n=int(L/m['brk'])
                with b.at(a[0],a[1],0,math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))):
                    for i in range(n):x=L*(i+.5)/n;b.box(x-.07,x+.07,-(o-.12),-.03,z-.4,z-.2,em,'nt')
    def flat(s,m):
        k,q,z=m['roof'],m['q'],m['top'];b=s.b;ph=k[2];cm=k[3] if len(k)>3 else 'conc'
        b.fill([(x,y,z+.02) for x,y in q],k[1]);b.sweep(q,[(0,z+ph-.02),(.08,z+ph),(.08,z+ph+.14),(-.3,z+ph+.17),(-.3,z)],cm,True)
        if len(k)>4 and k[4]:b.sweep(q,[(0,z-.55),(.1,z-.5),(.1,z+ph)],cm,True)
    def ac(s,x,y,z,n=3,ax='x',m='acbox'):
        for i in range(n):
            u,v=(x+i*1.25,y) if ax=='x' else (x,y+i*1.25);s.b.box(u-.5,u+.5,v-.4,v+.4,z-.35,z+1.35,m,'b');s.b.lathe([(.36,z+1.37),(0,z+1.37)],'grille',8,u,v)
    def clutter(s,q,z,n=6):
        """plant on a flat roof: condensers, vents, hatches, ducts; everything reaches .35 below z, so that nothing hovers when z is a little too high"""
        X=[p[0] for p in q];Y=[p[1] for p in q];rg=s.rng;b=s.b
        for _ in range(n):
            x,y=rg.uniform(min(X)+2,max(X)-2),rg.uniform(min(Y)+2,max(Y)-2)
            if not all(inside(q,x+a,y+c) for a in(-1.6,1.6) for c in(-1.6,1.6)) or s.hidden(None,x,y,z+1.6):continue
            t=rg.random()
            if t<.5:s.ac(x-1,y,z,rg.randint(1,3),rg.choice('xy'))
            elif t<.75:b.box(x-.5,x+.5,y-.5,y+.5,z-.35,z+.7,'conc','b');b.box(x-.65,x+.65,y-.65,y+.65,z+.7,z+.8,'conc','')
            elif t<.9:b.cyl(.18,z-.35,z+1.1,'steel',x,y,8);b.lathe([(.18,z+1.05),(.34,z+1.05),(0,z+1.35)],'steel',8,x,y)
            else:b.box(x-1.4,x+1.4,y-.25,y+.25,z+.3,z+.75,'steel','');[b.box(x+e-.05,x+e+.05,y-.25,y+.25,z-.35,z+.3,'steel','tb') for e in(-1.1,0,1.1)]
    def head(s,x0,x1,y0,y1,z,h,m,rm='roof_pale'):
        """stair or lift head"""
        b=s.b;b.box(x0,x1,y0,y1,z-.35,z+h,m,'bt');b.box(x0-.2,x1+.2,y0-.2,y1+.2,z+h,z+h+.2,'conc','t');b.face([(x0-.2,y0-.2,z+h+.2),(x1+.2,y0-.2,z+h+.2),(x1+.2,y1+.2,z+h+.2),(x0-.2,y1+.2,z+h+.2)],rm)
        b.box((x0+x1)/2-.5,(x0+x1)/2+.5,y0-.03,y0,z+.15,z+2.2,'frame_green','n')
    def dormer(s,x,y,z,r,w,h,slope,tile,m='wood_eave',S=None,rs=.7,over=.18,louver=False):
        """gabled dormer; (x,y,z)=centre foot of its front on the main slope, r=rotation (front faces local -y)"""
        b=s.b;k=w/2;hr=(k+over)*rs;S=S or style(cols=2,rows=2)
        with b.at(x,y,z,r):
            yb=lambda q:q/slope
            b.face([(-k,0,-.15),(k,0,-.15),(k,0,h),(-k,0,h)],m);b.face([(-k,0,h),(k,0,h),(0,0,h+k*rs)],m)
            b.face([(-k,yb(h),h),(-k,0,-.15),(-k,0,h)][::1],m);b.face([(k,0,h),(k,0,-.15),(k,yb(h),h)],m)
            ze=h-over*rs;zt=h+k*rs
            for d in(-1,1):
                f=[(d*(k+over),-.25,ze),(0,-.25,zt),(0,yb(zt)+.05,zt),(d*(k+over),yb(ze)+.05,ze)];b.face(f if d<0 else f[::-1],tile);b.face([(p[0],p[1],p[2]-.09) for p in (f[::-1] if d<0 else f)],'wood_eave')
                f=[(d*(k+over),-.25,ze-.09),(0,-.25,zt-.09),(0,-.25,zt),(d*(k+over),-.25,ze)];b.face(f[::-1] if d>0 else f,'wood_eave')
                f=[(d*(k+over),-.25,ze-.09),(d*(k+over),yb(ze)+.05,ze-.09),(d*(k+over),yb(ze)+.05,ze),(d*(k+over),-.25,ze)];b.face(f if d>0 else f[::-1],'wood_eave')
            if louver:
                b.face([(-k+.12,-.01,.05),(k-.12,-.01,.05),(k-.12,-.01,h-.05),(-k+.12,-.01,h-.05)],'grille')
                for i in range(5):q=.1+(h-.2)*i/5;L=[(-k+.12,-.06,q),(k-.12,-.06,q),(k-.12,-.012,q+.12),(-k+.12,-.012,q+.12)];b.face(L,'pipe');b.face([(-k+.12,-.012,q),(k-.12,-.012,q),(k-.12,-.06,q),(-k+.12,-.06,q)],'pipe')
            else:pane(b,-k+.15,k-.15,.1,h-.05,-.03,S,1,s.rng)
    def chimney(s,x,y,z0,z1,m,w=.9,d=.6):
        b=s.b;b.box(x-w/2,x+w/2,y-d/2,y+d/2,z0,z1,m,'bt');b.box(x-w/2-.1,x+w/2+.1,y-d/2-.1,y+d/2+.1,z1,z1+.18,'conc','');b.box(x-w/2+.1,x+w/2-.1,y-d/2+.1,y+d/2-.1,z1+.18,z1+.3,'grille','b')
    def done(s,cap=.11):
        for m in s.M:
            s.walls(m);(s.flat if m['roof'][0]=='flat' else s.eaves)(m) if m['roof'] else None
        for t,P in s.P.items():roof(s.b,P,t,cap)
        return s.b.build((s.cx,s.cy,0),s.A)
# ------------------------------------------------------------------ traditional halls
def hall(b,W,D,he=2.9,kind='ying',nb=None,ver=0,doors=None,fancy=1,plat=.4,ends='ww',steps=1,cor=True):
    """grey-tile courtyard hall centred on the origin, front = -y. kind: 'xie' gable-and-hip, 'ying' hard gable with raised ridge, 'juan' hard gable with rolled ridge
    ver = veranda depth; wall behind it. he = height of the eave beam above the platform."""
    X,Y=W/2,D/2;z0=plat;zt=z0+he;xie=kind=='xie';ov=.85 if xie else .62;ox=.8 if xie else .06
    b.box(-X-.25,X+.25,-Y-.55,Y+.3,0,z0,'granite','b')
    nb=nb or max(3,2*round((W/3.3-1)/2)+1);nb=nb if W>7 else (3 if W>5.5 else 1);bw=W/nb;fy=-Y+.18;wy=fy+ver;mid=nb//2
    if steps:stairs(b.at(0,-Y-.55),0,min(bw,3)-.2,z0,0,'granite',False);b.pop()
    # columns and beams
    for i in range(1,nb): # the end ones are buried in the gable piers
        x=-X+bw*i
        for y in ({fy,wy} if ver else {fy}):b.lathe([(.23,z0),(.21,z0+.1),(.15,z0+.14)],'granite',8,x,y);b.lathe([(.135,z0+.12),(.13,zt-.1)],'redcol',8,x,y)
    b.box(-X+.2,X-.2,fy-.07,fy+.09,zt-.44,zt-.1,'paint_green','');b.box(-X+.2,X-.2,fy-.05,fy+.07,zt-.62,zt-.43,'redcol','')
    b.tube((-X,fy,zt+.04),(X,fy,zt+.04),.13,'redwood',8)
    if ver:b.face([(-X+.1,fy-.05,zt-.03),(-X+.1,wy+.1,zt-.03),(X-.1,wy+.1,zt-.03),(X-.1,fy-.05,zt-.03)],'redwood') # veranda ceiling
    for i in range(nb):
        a,c=-X+bw*i+.16,-X+bw*(i+1)-.16;y=fy-.078;w=c-a
        b.face([(a+w*.3,y,zt-.41),(a+w*.7,y,zt-.41),(a+w*.7,y,zt-.13),(a+w*.3,y,zt-.13)],'paint_blue')
        if fancy:
            for u in(.0,.1,.3,.7,.9,.985):b.face([(a+w*u,y-.004,zt-.43),(a+w*u+.035,y-.004,zt-.43),(a+w*u+.035,y-.004,zt-.11),(a+w*u,y-.004,zt-.11)],'gold')
            b.face([(a+w*.42,y-.004,zt-.27),(a+w*.5,y-.004,zt-.36),(a+w*.58,y-.004,zt-.27),(a+w*.5,y-.004,zt-.18)],'gold')
        # hanging fretwork (guaLuo) under the beam of a veranda
        if ver:
            b.box(a,c,fy-.02,fy+.02,zt-1.0,zt-.96,'paint_green','n')
            n=max(4,int(w/.32))
            for j in range(n+1):x=a+(c-a)*j/n;b.box(x-.015,x+.015,fy-.02,fy+.02,zt-.97,zt-.62,'paint_green','nbt')
            b.box(a,c,fy-.02,fy+.02,zt-.81,zt-.78,'redcol','n')
        # front joinery
        dr=(i==mid) if doors is None else i in doors;zs=z0+.12 if dr else z0+.85;zh=zt-.62
        if not dr:b.box(a-.05,c+.05,wy-.12,wy+.2,z0,z0+.82,'greybrick','b');b.box(a-.05,c+.05,wy-.17,wy+.2,z0+.82,z0+.88,'granite','nb')
        else:b.box(a,c,wy-.1,wy+.12,z0,z0+.12,'redwood','nb')
        ztr=zh-.5;b.face([(a-.05,wy+.03,zs),(c+.05,wy+.03,zs),(c+.05,wy+.03,zh),(a-.05,wy+.03,zh)],'glass_c')
        b.box(a-.05,c+.05,wy-.06,wy+.03,ztr-.05,ztr+.05,'redcol','n');b.box(a-.05,c+.05,wy-.06,wy+.03,zh-.06,zh+(.62 if ver else .02),'redcol','n')
        k=4
        for j in range(k+1):x=a+w*j/k;b.box(x-.05,x+.05,wy-.05,wy+.03,zs,zh,'redcol','nbt')
        for j in range(k):
            p,q=a+w*j/k+.05,a+w*(j+1)/k-.05;zl=zs+.75 if dr else zs
            if dr:b.box(p,q,wy-.02,wy+.03,zs,zl,'redwood','nb');b.box(p+.07,q-.07,wy-.035,wy-.02,zs+.1,zl-.12,'redcol','n')
            Lz=lambda a0,a1,c0,c1:b.face([(a0,wy+.012,c0),(a1,wy+.012,c0),(a1,wy+.012,c1),(a0,wy+.012,c1)],'redwood')
            for u in range(1,4):x=p+(q-p)*u/4;Lz(x-.012,x+.012,zl,ztr-.05)
            n=max(3,int((ztr-zl)/.24))
            for u in range(1,n):zz=zl+(ztr-.05-zl)*u/n;Lz(p,q,zz-.012,zz+.012)
            for u in(1,2,3):x=p+(q-p)*u/4;Lz(x-.012,x+.012,ztr+.05,zh-.06)
    # rear and end walls
    ye=Y-.02;b.box(-X+.002,X-.002,ye-.35,ye,z0,zt+.15,'greybrick','sb')
    b.sweep([(X,-Y+.05),(X,ye),(-X,ye),(-X,-Y+.05)],[(0,z0),(.05,z0),(.05,z0+.55),(0,z0+.6)],'granite')
    for i in range(nb):
        if i%2==mid%2 or nb==1:continue
        xc=-X+bw*(i+.5)
        with b.at(xc,ye,0,180):
            b.box(-.62,.62,-.05,0,z0+1.35,z0+2.35,'greytrim','n');b.box(-.5,.5,-.055,-.04,z0+1.47,z0+2.23,'glass','nbtwe')
            for t in(-.25,0,.25):b.box(t-.018,t+.018,-.075,-.05,z0+1.47,z0+2.23,'redwood','nbt')
            for t in(.25,.5):b.box(-.5,.5,-.07,-.05,z0+1.47+t-.018,z0+1.47+t+.018,'redwood','nwe')
    d=Y+ov;H=d*(.62 if xie else .60);zf=lambda t:zt+.12+H*(.70*t+.30*t*t);T=[0,.16,.34,.54,.76,1] if kind!='juan' else [0,.18,.38,.6,.8,.93,1]
    hz=(lambda t:zf(t)-(H*.075*max(0,(t-.8)/.2)**2 if kind=='juan' else 0))
    # gable walls follow the roof curve; xieshan gables are set in above the end skirt
    prof=[(-d*(1-t),hz(t)) for t in T]+[(d*(1-t),hz(t)) for t in reversed(T[:-1])]
    for e in(-1,1):
        with b.at(e*X,0,0,90*e):
            top=[(y,0,z-.06) for y,z in prof if abs(y)<Y-.03][::-1] if not xie else [(-Y+.05,0,zt)]
            pts=[(-Y+.05,0,z0),(Y-.02,0,z0),(Y-.02,0,zt+.05)]+(top if not xie else [])+[(-Y+.05,0,zt+.05)];b.fill(pts,'greybrick')
            if not xie:
                for (a,za),(c,zc) in zip(prof,prof[1:]):b.face([(a,-ox,za-.34),(c,-ox,zc-.34),(c,-ox,zc+.03),(a,-ox,za+.03)],'greytrim');b.face([(a,-ox,za-.34),(a,0,za-.34),(c,0,zc-.34),(c,-ox,zc-.34)],'greytrim')
    b.box(-X+.004,-X+.42,-Y+.05,wy+.1,z0,zt+.05,'greybrick','b');b.box(X-.42,X-.004,-Y+.05,wy+.1,z0,zt+.05,'greybrick','b')
    RX=X+ox;t1=.42;e1=d*t1 # end skirt depth for xieshan
    lift=lambda x,t:.30*max(0,(abs(x)-(RX-2.4))/2.4)**2*max(0,1-t/.42) if xie else 0
    U=[-1,-.93,-.84,-.7,.7,.84,.93,1] if xie else [-1,1]
    ext=lambda t:RX-min(t,t1)*d if xie else RX
    TT=sorted(set(T+[t1])) if xie else T
    for sg in(-1,1):
        for a,c in zip(TT,TT[1:]):
            ea,ec=ext(a),ext(c)
            if xie and a>=t1-1e-6:ea=ec=RX-e1+.35
            for u,v in zip(U,U[1:]):
                if xie and a>=t1-1e-6 and (u,v)!=(U[0],U[1]):continue
                if xie and a>=t1-1e-6:u,v=-1,1
                p=[(u*ea,a),(v*ea,a),(v*ec,c),(u*ec,c)];p=[(-ea,a)]+[(w*(RX-e1),a) for w in U]+[(ea,a),(ec,c),(-ec,c)] if xie and abs(a-t1)<1e-6 else p
                f=[(x*-sg,sg*d*(1-t),hz(t)+lift(x,t)) for x,t in p];b.face(f,'tile_grey') # shares every vertex of the skirt below
    if xie:
        for sg in(-1,1):
            S=[t for t in TT if t<=t1+1e-6]
            for a,c in zip(S,S[1:]):
                xa,xc=RX-a*d,RX-c*d;ya,yc=d*(1-a),d*(1-c);V2=[-1,-.85,-.6,.6,.85,1]
                for u,v in zip(V2,V2[1:]):
                    lf=lambda q,yy,t:.30*max(0,(abs(yy)-(d-2.4))/2.4)**2*max(0,1-t/.42) if d>2.4 else 0
                    b.face([(sg*xa,sg*u*ya,hz(a)+lf(0,u*ya,a)),(sg*xa,sg*v*ya,hz(a)+lf(0,v*ya,a)),(sg*xc,sg*v*yc,hz(c)+lf(0,v*yc,c)),(sg*xc,sg*u*yc,hz(c)+lf(0,u*yc,c))],'tile_grey')
            xg=RX-e1-.02;y1=d*(1-t1)
            with b.at(sg*xg,0,0,90*sg):
                g=[(y,z) for y,z in prof if abs(y)<y1-.01];b.fill([(-y1,0,hz(t1)),(y1,0,hz(t1))]+[(y,0,z-.03) for y,z in g[::-1]],'redcol')
                G=[(-y1,hz(t1))]+g+[(y1,hz(t1))]
                for (a,za),(c,zc) in zip(G,G[1:]):b.face([(a,-.37,za-.28),(c,-.37,zc-.28),(c,-.37,zc+.05),(a,-.37,za+.05)],'redwood');b.face([(a,-.37,za-.28),(a,0,za-.28),(c,0,zc-.28),(c,-.37,zc-.28)],'redwood')
                b.fill([(.3*math.cos(t*math.pi/4),-.03,hz(t1)+(hz(1)-hz(t1))*.42+.3*math.sin(t*math.pi/4)) for t in range(8)],'gold')
    # eave edge, soffit, rafter tails
    for sg in(-1,1):
        with b.at(0,0,0,0 if sg<0 else 180):
            for u,v in zip(U,U[1:]):
                a,c=(u*RX,hz(0)+lift(u*RX,0)),(v*RX,hz(0)+lift(v*RX,0))
                b.face([(a[0],-d,a[1]-.10),(c[0],-d,c[1]-.10),(c[0],-d,c[1]),(a[0],-d,a[1])],'greytrim')
                k=lambda x:max(-X,min(X,x)) if xie else x;b.face([(a[0],-d,a[1]-.10),(k(a[0]),-Y+.02,zt+.02),(k(c[0]),-Y+.02,zt+.02),(c[0],-d,c[1]-.10)],'redwood')
            n=int(2*(RX-.1)/(.30 if fancy else .45))
            for i in range(n):x=-RX+.15+(2*RX-.3)*(i+.5)/n;q=lift(x,0)*.5;xie and abs(x)>X or b.box(x-.045,x+.045,-d+.05,-Y+.1,hz(0)-.21+q,hz(0)-.11+q,'paint_green','n')
    if xie:
        for sg in(-1,1):
            with b.at(0,0,0,90*sg):
                V2=[-1,-.85,-.6,.6,.85,1];lf=lambda y:.30*max(0,(abs(y)-(d-2.4))/2.4)**2 if d>2.4 else 0
                for u,v in zip(V2,V2[1:]):
                    a,c=u*d,v*d;b.face([(a,-RX,hz(0)+lf(a)-.10),(c,-RX,hz(0)+lf(c)-.10),(c,-RX,hz(0)+lf(c)),(a,-RX,hz(0)+lf(a))],'greytrim');k=lambda y:max(-Y+.02,min(Y-.02,y));b.face([(a,-RX,hz(0)+lf(a)-.10),(k(a),-X,zt+.02),(k(c),-X,zt+.02),(c,-RX,hz(0)+lf(c)-.10)],'redwood')
                n=int(2*d/.4)
                for i in range(n):y=-d+.15+(2*d-.3)*(i+.5)/n;q=lf(y)*.5;abs(y)>Y or b.box(y-.045,y+.045,-RX+.05,-X,hz(0)-.21+q,hz(0)-.11+q,'paint_green','n')
    # ridges
    def rib(P,w,h,m='greytrim'):
        for p,q in zip(P,P[1:]):
            p,q=V(p),V(q);t=V((-(q-p).y,(q-p).x,0)).normalized()*w/2;u=V((0,0,h))
            b.face([p-t+u,q-t+u,q+t+u,p+t+u],m);b.face([p+t,q+t,q-t,p-t],m);b.face([p-t,q-t,q-t+u,p-t+u],m);b.face([q+t,p+t,p+t+u,q+t+u],m)
        for p,q,s in((V(P[0]),V(P[1]),1),(V(P[-1]),V(P[-2]),1)):t=V((-(q-p).y,(q-p).x,0)).normalized()*w/2;u=V((0,0,h));b.face([p+t,p-t,p-t+u,p+t+u],m)
    gx=(RX-e1+.2) if xie else X-.05
    if kind!='juan':
        zr=hz(1)-.08;rib([(-gx,0,zr),(gx,0,zr)],.24,.42);rib([(-gx,0,zr+.42),(gx,0,zr+.42)],.34,.08)
        for e in(-1,1):rib([(e*(gx-1.1),0,zr+.36),(e*(gx-.45),0,zr+.42),(e*gx,0,zr+.58),(e*(gx+.22),0,zr+.78)],.17,.2);b.box(e*gx-.12,e*gx+.12,-.2,.2,zr-.1,zr+.5,'greytrim')
    for e in(-1,1):
        for sg in(-1,1):
            Q=[t for t in TT if t>=(t1 if xie else 0)-1e-6];rib([(e*(gx-.06),sg*d*(1-t),hz(t)-.02) for t in Q],.2,.2)
            if xie:rib([(e*(RX-t*d-(0 if t else -.05)),sg*(d*(1-t)+(0 if t else .05)),hz(t)+lift(RX,t)*1.0-.02+(.10 if t==0 else 0)) for t in TT if t<=t1+1e-6],.18,.2)
def cwall(b,p,q,h=2.5,m='greybrick',gate=None):
    """courtyard wall with a tiled saddle coping; gate='moon' cuts a round opening in the middle"""
    L=math.hypot(q[0]-p[0],q[1]-p[1])
    with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
        if gate=='moon' and L>4:
            c=[(L/2+1.05*math.cos(-math.pi/2+math.pi/12+t*math.pi/12*1.0),1.12+1.05*math.sin(-math.pi/2+math.pi/12+t*math.pi/12)) for t in range(23)];b.xz(rect(0,L,0,h),-.17,.17,m,[c],'greytrim')
            for t in range(24):
                a,d=t*math.pi/12,(t+1)*math.pi/12
                for y,o in((-.2,1),(.2,-1)):f=[(L/2+r*math.cos(u),y,1.12+r*math.sin(u)) for r,u in((1.0,a),(1.22,a),(1.22,d),(1.0,d))];b.face(f if o>0 else f[::-1],'greytrim')
        else:b.box(0,L,-.17,.17,0,h,m,'bt')
        b.box(0,L,-.2,.2,0,.45,'granite','b')
        for s in(-1,1):f=[(0,-.36,h),(L,-.36,h),(L,0,h+.3),(0,0,h+.3)];f=f if s<0 else [(x,-y,z) for x,y,z in f][::-1];b.face(f,'tile_grey');g=[(0,s*.36,h),(0,s*.36,h-.07),(L,s*.36,h-.07),(L,s*.36,h)];b.face(g if s<0 else g[::-1],'greytrim');k=[(0,s*.36,h-.07),(0,0,h-.07),(L,0,h-.07),(L,s*.36,h-.07)];b.face(k if s<0 else k[::-1],'greytrim')
        b.box(0,L,-.09,.09,h+.2,h+.38,'greytrim','b')
        for x in(0,L):f=[(x,-.36,h-.07),(x,0,h+.3),(x,.36,h-.07)];b.face(f if x==0 else f[::-1],'greytrim')
# ------------------------------------------------------------------ the buildings
TB,TG,TR='tile_brown','tile_grey','tile_red'
OLD=style(bay=3.7,w=1.7,h=2.15,sill=.95,cols=3,rows=3,rev=.24,sm='conc',lint='conc',ac=.03)
OLDg=dict(OLD,h=2.35,sill=.8)
DORM=style(bay=3.3,w=1.35,h=1.75,sill=.95,cols=2,rows=2,fr='frame_white',ac=.35,sm='conc',lint='conc')
GREY=style(bay=3.3,w=1.35,h=1.95,sill=.9,cols=2,rows=3,fr='frame_green',sm='granite',lint='granite')
MOD=style(bay=3.6,w=2.4,h=1.9,sill=.9,cols=3,rows=2,fr='frame_al',sm='conc',lint=None,ac=.12,rev=.16)
RIB=style(bay=3.6,w=3.1,h=1.75,sill=.95,cols=3,rows=2,fr='frame_al',sm='band',lint='band',rev=.18,ac=.06)
CURT=style(bay=3.2,w=2.75,h=3.1,sill=.25,cols=3,rows=3,fr='frame_dark',sm=None,lint=None,rev=.22,curt=.05)
HIGH=style(bay=5,w=2.6,h=3.4,sill=2.6,cols=4,rows=5,fr='frame_green',sm='conc',lint='conc',rev=.24)
SMALL=style(bay=3.0,w=1.15,h=1.45,sill=1.0,cols=2,rows=2,fr='frame_green',sm='granite',lint='granite')
def shuili(s):  # Xin Shuiliguan: U plan, three hipped blocks (as the satellite shows) with flat links
    m='orangebrick';W=dict(OLD,panel='redbrick',ac=0);st=[4.1,3.9,3.9];S=[dict(OLDg,ac=0),W,W];rf=('hip',.47,TB,1.15);k=dict(pl=1.0,str_=(5.0,),brk=.95,lv=2)
    s.mass(R(-47.3,-26.6,-23.4,37.4),st,m,S,rf,[('s',-37,'porch',1.9,2.9),('w',5,'surround',1.8,2.8)],**k)
    s.mass(R(38.2,59.4,-21.2,37.4),st,m,S,rf,[('s',48.8,'porch',1.9,2.9),('e',5,'surround',1.8,2.8)],**k)
    s.mass(R(-21.6,33.4,13.2,37.4),st,m,S,rf,[('n',6,'surround',2.2,2.9)],**k)
    L=('flat','roof_mid',.55);s.mass(R(-26.6,-21.6,14.2,36.4),[4.1,3.9,3.1],m,S,L,pl=1.0,lv=1);s.mass(R(33.4,38.2,14.2,36.4),[4.1,3.9,3.1],m,S,L,pl=1.0,lv=1)
    s.ac(-25.6,17,12.1,3,'y');s.ac(-23,24,12.1,5,'y');s.ac(34.6,17,12.1,6,'y');s.ac(36.6,18,12.1,7,'y')
    # stone centre bay towards the courtyard, x -1 .. 13
    P=style(bay=3.8,w=1.9,h=2.4,sill=.75,cols=3,rows=3,fr='frame_green',sm='granite',lint=None,mg=1.3,rev=.34,min=1,dfr='frame_green',curt=.1)
    s.mass(R(-1,13,11.6,13.4),[4.3,3.9],'marble',[P,P],('flat','roof_pale',.75,'marble',True),[('s',6,'surround',2.3,3.2),('s',2.2,'plain',1.9,3.0),('s',9.8,'plain',1.9,3.0)],pl=1.0,lv=2,str_=(5.25,),strm='marble',blank='ew')
    b=s.b
    for x in(-.6,4.1,7.9,12.6):b.box(x-.32,x+.32,11.3,11.62,1.0,9.2,'marble','nb');b.box(x-.42,x+.42,11.22,11.62,1.0,1.5,'granite','nb');b.box(x-.42,x+.42,11.22,11.62,8.75,9.2,'marble','n')
def wenxi(s):  # Wenxilou: hipped roof, small louvred dormers, one big gable to the east
    m='redbrick';W=dict(OLD,panel=None,bay=3.5);sl=.60
    s.mass(R(-6.6,13.2,-32.7,26.4),[4.0,3.7,3.6],m,[OLDg,W,W],('hip',sl,TB,1.0),[('e',-5.5,'porch',2.0,2.9),('w',-2,'surround',1.8,2.8)],pl=.8,str_=(4.8,),brk=.95,lv=2)
    T=12.1;x=-6.6-1.0
    for y in(17,8,-5,-14.5,-24):s.dormer(-3.9,y,T+3.7*sl,-90,1.7,1.0,sl,TB,'lead',louver=True)
    s.dormer(10.8,16.5,T+3.4*sl,90,1.7,1.0,sl,TB,'lead',louver=True)
    s.dormer(13.3,-5.5,T-.2,90,6.2,2.6,sl,TB,'orangebrick',style(cols=5,rows=2),rs=.55,over=.4)
    s.chimney(4,-10,T+4,T+7.6,m,1.2,.8);s.chimney(4,12,T+4,T+7.6,m,1.2,.8)
def dongzhen(s): # Dongzhen Xiaolou: 2 low modern blocks behind Tsinghua Xuetang; the west roof is an open steel grid
    m='greybrick'
    s.mass(R(-18.5,-.5,-12.1,9.9),[3.9,3.7],m,[CURT,dict(CURT,h=2.6,sill=.6)],('flat','roof_mid',1.3,'band'),[('s',-9.5,'canopy',2.6,2.9)],pl=.45,lv=2,strm='band',str_=(4.35,))
    s.mass(R(-.5,18.5,-9.6,7.9),[3.9,3.5],m,[MOD,MOD],('flat','roof_pale',.45,'band'),pl=.45,lv=1,str_=(4.35,))
    b=s.b;z=8.05
    b.box(-15.2,-4.4,-7.6,7.6,z,z+.25,'roof_rust','b')
    for i in range(6):x=-15+i*2.1;b.box(x-.09,x+.09,-7.6,7.6,z+1.7,z+1.95,'steel','')
    for i in range(8):y=-7.5+i*2.12;b.box(-15.2,-4.4,y-.07,y+.07,z+1.95,z+2.12,'steel','')
    for x in(-15,-10.8,-4.6):
        for y in(-7.5,0,7.3):b.box(x-.08,x+.08,y-.08,y+.08,z,z+1.7,'steel','bt')
    for i in range(3):s.ac(-13.5+i*3.2,-4,z,4,'y');
    b.box(14.8,15.2,-9.3,7.6,7.85,8.5,'band','b')
def jiushuili(s): # old hydraulics laboratory: long gabled hall
    m='greybrick';H=style(bay=4.4,w=2.3,h=3.0,sill=1.0,cols=4,rows=4,fr='frame_green',sm='granite',lint='granite',rev=.26,pier=.16,pierm='greybrick',panel=None)
    s.mass(R(-21.2,30.6,-12.9,7.8),[4.6,4.2],m,[H,dict(H,h=2.2,sill=1.0)],('gable',.50,TB,.8,'x'),[('s',-4,'porch',2.4,3.0),('s',27.5,'surround',1.9,2.8),('n',5,'surround',2.2,2.9)],pl=.7,str_=(5.3,),brk=1.0,lv=2)
    z=9.5;s.dormer(-6,3.2,z+5.4*.5,180,1.3,.8,.5,TB,'lead',louver=True);s.chimney(-8,2.6,z+2.5,z+6,m)
def jiutumu(s): # old civil engineering building: grey, low pitched dark roofs, higher centre
    m='greybrick';G=dict(GREY,pier=0,bay=3.3)
    s.mass(R(-12,17.4,-12.4,10.7),[4.0,3.8],m,[G,G],('gable',.24,TG,.6,'x'),[('s',2,'porch',2.4,2.9),('n',2,'surround',2.0,2.8)],pl=.7,str_=(4.7,),lv=2)
    s.mass(R(-30.9,-12,-6.2,5),[4.0,2.9],m,[G,dict(G,h=1.5,sill=.7)],('gable',.24,TG,.6,'x'),pl=.7,str_=(4.7,))
    s.mass(R(17.4,30.5,-6.6,7.1),[4.0,2.9],m,[G,dict(G,h=1.5,sill=.7)],('gable',.24,TG,.6,'x'),pl=.7,str_=(4.7,))
    s.mass(R(30.5,34.8,-6.6,7.1),[3.4],m,[SMALL],('flat','roof_mid',.4),pl=.4);s.mass(R(10,21,-12.4,-6.6),[3.6],m,[SMALL],('flat','roof_pale',.4),pl=.4);s.ac(32,-4,3.8,5,'y');s.chimney(9.2,-9.6,8,12.2,m,.9,.9);s.ac(-3,-11,9.6,4,'x')
def jixie(s): # mechanical engineering building: long modern block by the gate road, stair tower, L wing
    m='greybrick';A=dict(RIB,bay=3.7,w=2.7,h=2.1,sm='stucco',lint='stucco',fr='frame_dark',cols=4,rows=3,ac=.05);k=dict(pl=.7,strm='stucco');F=('flat','roof_pale',.7,'stucco',True)
    s.mass(R(-55,5.8,-15.2,-1.2),[3.9,3.7,3.7],m,[A]*3,F,[('s',-46,'canopy',2.0,2.7),('n',-30,'canopy',2.0,2.7)],str_=(4.5,8.2),lv=2,**k)
    s.mass(R(5.8,21.9,-15,-1.2),[3.9,3.7],m,[A]*2,('flat','roof_mid',.6,'stucco'),[('s',14,'canopy',2.4,2.7)],str_=(4.5,),lv=2,**k)
    s.mass(R(21.9,38.6,-6.9,3.4),[3.9,3.7,3.9],m,[A]*3,F,[('s',30,'surround',2.2,2.8)],str_=(4.5,8.2),lv=2,**k)
    s.mass(R(22.6,38.2,3.4,34.9),[3.9,3.7,3.5],m,[A]*3,F,str_=(4.5,8.2),**k)
    T=style(bay=2.6,w=1.3,h=2.6,sill=.5,cols=2,rows=5,fr='frame_dark',sm='stucco',lint=None,mg=1.1,rev=.35,min=1)
    s.mass(R(-35.5,-18.5,-18,-14),[3.9,3.7,3.7],'stucco',[T]*3,('flat','roof_pale',1.0,'stucco',True),[('s',-27,'canopy',3.2,3.0)],lv=2,blank='ew',**k)
    b=s.b
    for i in range(7):x=-34.4+14.8*i/6;b.box(x-.26,x+.26,-18.45,-17.98,.7,12.9,'stucco','nb')
    s.mass(R(-30.5,-23.5,-17.5,-9.5),[3.2],'stucco',[style(bay=2.2,w=1.2,h=1.5,sill=.9,cols=2,rows=2,fr='frame_dark',lint=None)],('flat','roof_pale',.5,'stucco'),z=12,pl=0)
    s.clutter(R(-54,4,-14,-2),12.03,16);s.clutter(R(23,38,5,34),11.83,12);s.head(-9,-6,-9,-5,12.03,2.4,'stucco')
def zhaosheng_e(s): # postgraduate admissions, right behind the gate, U open to the south
    m='greybrick';G=dict(GREY,bay=3.0,w=1.3,h=1.9,fr='redwood',dfr='redwood')
    rf=('hip',.55,TB,.85);poly=[(-8,-15.3),(-1.4,-15.3),(-1.4,-3.6),(8,-3.6),(8,-15.3),(15.9,-15.3),(15.9,4.2),(-8,4.2)]
    s.mass(poly,[4.1],m,[G],rf,[('s',3.3,'porch',1.9,2.6,-3.6),('e',-6,'surround',1.6,2.5),('w',-1,'surround',1.6,2.5)],pl=.6,brk=.8,lv=2)
    s.mass(R(-3.9,15.9,4.2,9.5),[3.0],m,[SMALL],('gable',.3,TG,.45,'x'),pl=.35);s.chimney(12,-1,6,9.2,m)
def zhaosheng_w(s): # undergraduate admissions, U open to the south
    m='greybrick';G=dict(GREY,bay=3.0,w=1.3,h=1.9,fr='redwood',dfr='redwood')
    s.mass([(-15.5,-15.5),(-5.4,-15.5),(-5.4,.1),(10.8,.1),(10.8,-10.7),(19.7,-10.7),(19.7,8.6),(-15.5,8.6)],[4.1],m,[G],('hip',.55,TB,.85),[('s',2.6,'porch',1.9,2.6,.1),('n',8,'surround',1.6,2.5),('e',0,'surround',1.6,2.5)],pl=.6,brk=.8,lv=2)
    s.mass(R(-15.5,-2,8.6,11.7),[2.9],m,[SMALL],('flat','roof_mid',.35),pl=.35);s.chimney(-10,3.5,6.5,9.4,m)
def bingsuo(s):
    m='greybrick';G=dict(GREY,w=1.3);k=dict(pl=.5,brk=.9)
    s.mass(R(.1,25,1.9,15),[3.7,3.3],m,[G,G],('gable',.45,TG,.6,'x'),[('s',12,'porch',2.0,2.6)],lv=2,**k)
    s.mass(R(-10.9,.1,4,19.3),[3.7],m,[G],('gable',.42,TB,.6,'y'),[('n',-5,'surround',1.6,2.5)],**k)
    s.mass(R(-15,-10.6,-4.7,4),[3.2],m,[SMALL],('hip',.5,TB,.5),pl=.4);s.mass(R(-10.6,-3.5,-10.5,4),[3.2],m,[SMALL],('gable',.4,TB,.5,'y'),pl=.4)
    s.mass(R(-10.6,23.9,-22.2,-10.5),[3.7],m,[G],('gable',.45,TB,.6,'x'),[('s',6,'porch',2.0,2.6),('n',12,'surround',1.6,2.5)],lv=2,**k)
def jiasuo(s):
    m='orangebrick';G=dict(OLD,bay=3.3,w=1.6,h=1.8,fr='frame_dark',ac=.1);k=dict(pl=.5)
    s.mass(R(11.6,20.8,-4.2,23.1),[3.9,3.5],m,[G,G],('gable',.30,TB,.55,'y'),[('e',10,'canopy',2.4,2.7)],lv=2,**k)
    s.mass(R(-6.4,11.4,12,28.7),[3.7,3.2],m,[G,G],('gable',.38,TB,.55,'x'),**k);s.mass(R(-17.3,-6.4,12.1,23.8),[3.6],m,[G],('flat','roof_mid',.5),**k)
    s.mass(R(-30.8,-17.3,12.1,26.8),[3.7],m,[G],('hip',.45,TB,.6),**k);s.mass(R(10.2,39.7,-20.7,-4.2),[3.8,3.4],m,[G,G],('gable',.38,TB,.55,'x'),[('s',30,'canopy',2.4,2.7)],lv=2,**k)
    s.mass(R(-11,10.2,-14.2,-5.6),[3.8],m,[G],('gable',.42,TB,.55,'x'),**k);s.mass(R(-29.5,-11,-16.9,-1.5),[3.9],m,[G],('hip',.45,TB,.6),**k);s.mass(R(5.3,21.5,-31.6,-20.7),[3.4],m,[G],('flat','roof_mid',.5),pl=.4)
    s.ac(-16,14,4.2,5,'x');s.ac(7,-30,3.9,5,'x')
def yifu(s): # library west building (1991): flat corner blocks, brown metal mansard round a skylit well, tiled 2-storey court to the south
    m='orangebrick';W=style(bay=3.0,w=1.25,h=1.75,sill=1.05,cols=1,rows=2,fr='frame_dark',sm='conc',lint=None,rev=.3,ac=0);st=[4.0,3.5,3.5,3.4];F=('flat','roof_dark',.55,'band',True);k=dict(pl=.6,strm='band')
    ch=3.2
    for x0,x1,y0,y1,c in((-37,-21.5,-23.5,-4.6,'w'),(-37,-21.5,19.5,35,'w'),(5.2,20,-23.5,-4.6,'e'),(5.2,20,19.8,35.2,'e')):
        q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];q=[(x0,y0+ch),(x0+ch,y0),(x1,y0),(x1,y1),(x0+ch,y1),(x0,y1-ch)] if c=='w' else [(x0,y0),(x1-ch,y0),(x1,y0+ch),(x1,y1-ch),(x1-ch,y1),(x0,y1)]
        s.mass(q,st,m,[W]*4,F,**k);s.ac((x0+x1)/2-3,y0+3 if y0>0 else y0+2.4,14.95+.05,4,'x')
    H=style(bay=5.2,w=2.0,h=1.1,sill=1.1,cols=3,rows=1,fr='frame_dark',sm='conc',lint=None,rev=.5)
    s.mass(R(-32,-21.5,-4.6,19.5),[4.0,3.5,3.5,2.6],m,[W,W,None,H],('flat','roof_dark',.5,'band',True),**k)
    s.mass(R(5.2,16.5,-4.6,19.8),[4.0,3.5,3.5,2.6],m,[CURT,W,None,H],('flat','roof_dark',.5,'band',True),**k)
    s.mass(R(-21.5,5.2,-17.6,32.4),[4.0,3.5,3.5,2.9],m,[W,W,W,H],('flat','roof_dark',.5,'band',True),**k)
    b=s.b;cx,cy=-8.2,6.4;ox,oy=19.8,18.8;c=7.4;ix,iy=11.6,11.8;z0=14.6
    oc=lambda x,y,k:[(cx-x+k,cy-y),(cx+x-k,cy-y),(cx+x,cy-y+k),(cx+x,cy+y-k),(cx+x-k,cy+y),(cx-x+k,cy+y),(cx-x,cy+y-k),(cx-x,cy-y+k)]
    O=oc(ox,oy,c);I=oc(ix,iy,.05);dr=[(p[0]*.97+cx*.03,p[1]*.97+cy*.03) for p in O]
    b.prism(dr,z0-1,z0+1.15,'conc',False);
    for i in range(8):  # clerestory under the mansard
        p,q=dr[i],dr[(i+1)%8];L=math.hypot(q[0]-p[0],q[1]-p[1]);n=int(L/1.5)
        with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
            for j in range(n):x=L*(j+.5)/n;b.face([(x-.5,-.02,z0+.35),(x+.5,-.02,z0+.35),(x+.5,-.02,z0+.95),(x-.5,-.02,z0+.95)],'glass')
    b.sweep(O,[(-.6,z0+1.1),(0,z0+1.15),(0,z0+1.6)],'roof_rust',True);zt=z0+5.0
    for i in range(8):
        j=(i+1)%8;f=lambda P,t,i=i:tuple(O[P][e]+(I[P][e]-O[P][e])*t for e in(0,1));b.face([(*O[i],z0+1.6),(*O[j],z0+1.6),(*I[j],zt),(*I[i],zt)],'roof_rust')
        p,q=V((*O[i],z0+1.6)),V((*O[j],z0+1.6));u,v=V((*I[i],zt)),V((*I[j],zt));L=(q-p).length;n=int(L/1.2);N=(q-p).cross(u-p).normalized()*.07;t=(q-p).normalized()*.035
        for e in range(1,n):
            a=p+(q-p)*e/n;g=u+(v-u)*e/n if (v-u).length>.5 else None
            # standing seams run straight up the slope
            up=((u+v)/2-(p+q)/2).normalized() if True else None;lo=a;T=1.0
            hgt=zt-z0-1.6;top=a+up*(hgt/up.z);
            d1=(top-u).dot((q-p).normalized());w=(v-u).length;s0=(a-p).length
            if d1<0:T=s0/max(1e-3,(u-p).dot((q-p).normalized()))
            elif d1>w:T=(L-s0)/max(1e-3,(q-v).dot((q-p).normalized()))
            top=a+(top-a)*min(1,max(0,T));b.face([lo-t+N,lo+t+N,top+t+N,top-t+N],'lead')
    b.sweep(I,[(.12,zt-.1),(.12,zt+.35),(-.4,zt+.35),(-.4,z0+1.2)],'band',True);b.box(cx-ix-.2,cx+ix+.2,cy-iy-.2,cy+iy+.2,z0+1.1,z0+1.3,'roof_dark','b')
    for i in range(11):
        for j in range(9):
            x,y=cx-9.6+i*1.92,cy-9.2+j*2.05;b.box(x-.75,x+.75,y-.75,y+.75,z0+1.3,z0+2.75,'steel','bt');b.lathe([(1.0,z0+2.75),(.72,z0+3.15),(0,z0+3.35)],'skylight',4,x,y,45,405,smooth=False)
    for i in range(4): # recessed slots with stone sills on the plain west front
        with b.at(-32,16.5-i*6.0,0,-90):
            b.box(-1.5,1.5,-.35,0,10.3,11.0,'band','');b.box(-1.5,1.5,-.3,0,12.3,12.6,'band','');b.box(-1.3,1.3,-.05,0,11,12.3,'glass','n')
            for x in(-1.4,1.4,0):b.box(x-.1,x+.1,-.3,0,11,12.3,'conc','bt')
    s.mass(R(19.6,23.1,21,34.6),[4.0,3.5,1.4],m,[W,W,None],('flat','roof_dark',.45,'band',True),**k) # link to the old library
    # south court and east stub, tiled
    U=style(bay=3.0,w=1.5,h=1.9,sill=.95,cols=2,rows=2,fr='frame_dark',sm='conc',lint='conc',ac=0);T=('hip',.42,TB,1.0)
    s.mass([(-36.4,-50),(-22.6,-50),(-22.6,-46),(5.2,-46),(5.2,-49.8),(19.9,-49.8),(19.9,-23.4),(5,-23.4),(5,-31.4),(-23.8,-31.4),(-23.8,-23.4),(-36.4,-23.4)],[4.1,3.7],m,[U,U],T,[('s',-8.5,'canopy',2.4,2.7)],pl=.6,str_=(4.7,),brk=1.1)
    s.mass(R(20,34,-22.4,-7.2),[4.1,3.0],m,[dict(U,h=2.4,w=1.7),dict(U,h=1.4,sill=.8)],T,[('e',-15,'canopy',2.6,2.8)],pl=.6,brk=1.0,str_=(4.7,),lv=2)
def liwz(s): # library north building (2016)
    m='orangebrick';F=('flat','roof_pale',1.0,'band',True);k=dict(pl=.5,strm='band');b=s.b
    W=style(bay=4.2,w=1.0,h=2.6,sill=.7,cols=1,rows=2,fr='frame_dark',sm=None,lint=None,rev=.35);R3=style(bay=4.0,w=2.6,h=1.4,sill=1.5,cols=5,rows=1,fr='frame_dark',sm=None,lint=None,rev=.3)
    main=[(-10.5,-6.1),(38.5,-6.1),(38.5,32.4),(-10.5,32.4)]
    s.mass(main,[4.2,4.2,4.2,4.2],m,[W,W,W,R3],F,**k)
    s.mass(R(-15,-10.5,8.5,32.4),[4.2,4.2,4.2],m,[style(bay=4,w=1.3,h=2.4,sill=.8,cols=1,rows=1,fr='frame_dark',sm=None,lint=None),None,None],('flat','roof_pale',.6,'band',True),blank='',**k)
    for i in range(13): # tall fins and glass on the west porch
        y=9.2+i*1.86
        with b.at(-15,y,0,-90):b.box(-.32,.32,-.55,0,4.9,13.1,m,'nbt');b.box(.35,1.45,-.05,0,5.0,12.6,'glass_b','n') if i<12 else None
    s.mass([(38.5,-6.1),(47.5,-6.1),(47.5,22.4),(38.5,32.4)],[4.2,4.2,3.2],m,[W,W,W],('flat','roof_mid',.7,'band',True),[('e',2,'canopy',3,2.9)],**k)
    s.mass(R(35,47.5,-17.2,-6.1),[4.2,4.2],m,[CURT,CURT],('flat','roof_mid',.5,'band',True),**k)
    s.mass(R(-6.3,2.8,-16.2,-6.1),[4.2,4.2,3.6],m,[CURT]*3,('flat','roof_mid',.6,'band',True),**k);s.ac(-5,-14.8,12.55,6,'x')
    U=style(bay=3.4,w=1.6,h=2.0,sill=1.0,cols=2,rows=2,fr='frame_dark',sm='conc',lint=None)
    T=.62;s.mass(R(-36,-15,-8.5,5.9),[4.2,3.9],m,[U,U],('gable',T,TB,.9,'x'),pl=.5,str_=(4.7,),strm='band');s.mass(R(-51,-36,-18.2,8.6),[4.2,3.9],m,[U,U],('hip',T*14.4/15,TB,.9),[('w',-4,'canopy',2.4,2.8)],pl=.5,str_=(4.7,),strm='band')
    s.mass(R(-15,-10.5,-8.5,5.9),[4.2,3.9,2],m,[U,U,None],('flat','roof_pale',.5,'band'),**k)
    zr=8.6
    for i in range(7):
        x=-33.5+i*2.75
        for sg,y0 in((1,-8.5),(-1,5.9)):
            f=lambda y,o=.12:zr+(.9+abs(y-y0))*T+o
            a,c=y0+sg*2.0,y0+sg*4.0;q=[(x-.75,a,f(a)),(x+.75,a,f(a)),(x+.75,c,f(c)),(x-.75,c,f(c))];q=q if sg>0 else q[::-1];b.face(q,'skylight')
            for (p,r) in zip(q,q[1:]+q[:1]):b.face([(p[0],p[1],p[2]-.2),(r[0],r[1],r[2]-.2),r,p],'frame_dark')
    # metal mansard with a glazed flat top
    z=17.32;O=[(-3.5,-2.6),(31.5,-2.6),(35,.9),(35,25.5),(31.5,29),(-3.5,29),(-7,25.5),(-7,.9)];I=[(1.5,3.4),(29.5,3.4),(30,3.9),(30,22.6),(29.5,23),(1.5,23),(1,22.6),(1,3.9)];h=5.4
    for i in range(8):
        j=(i+1)%8;p,q,u,v=(V((*O[i],z)),V((*O[j],z)),V((*I[i],z+h)),V((*I[j],z+h)));b.face([p,q,v,u],'roof_slate');n=max(1,int((v-u).length/2.1));N=(q-p).cross(u-p).normalized()*.05
        for e in range(n+1):
            if n<3:break
            a,c=p.lerp(q,(u-p).dot((q-p).normalized())/(q-p).length+(v-u).length/(q-p).length*e/n),u.lerp(v,e/n);t=(q-p).normalized()*.06;b.face([a-t+N,a+t+N,c+t+N,c-t+N],'lead')
            if e<n:
                t=(q-p).normalized();a2=a+t*(v-u).length/n*.5;c2=c+t*(v-u).length/n*.5;g,l=a2.lerp(c2,.12),a2.lerp(c2,.5);b.face([g-t*.32+N,g+t*.32+N,l+t*.32+N,l-t*.32+N],'glass_b')
    b.fill([(*p,z+h) for p in I],'roof_mid');b.sweep(I,[(.1,z+h-.1),(.1,z+h+.4),(-.25,z+h+.4),(-.25,z+h)],'conc',True)
    b.box(10,20.6,7,18,z+h,z+h+.35,'conc','bt');b.box(9.8,20.8,6.8,18.2,z+h+.35,z+h+.5,'frame_dark','');b.face([(10,7,z+h+.52),(20.6,7,z+h+.52),(20.6,18,z+h+.52),(10,18,z+h+.52)],'skylight')
    for i in range(1,8):x=10+10.6*i/8;b.box(x-.05,x+.05,7,18,z+h+.52,z+h+.58,'frame_al','b')
    for i in range(1,6):y=7+11*i/6;b.box(10,20.6,y-.05,y+.05,z+h+.52,z+h+.58,'frame_al','b')
    s.ac(24,20,z+h,4,'x');s.ac(41,-3,12.2,9,'y');s.ac(44,-3,12.2,9,'y');s.ac(37,-15,9,7,'x');s.ac(37,-12,9,7,'x')
def flats(parts,m,S,rm='roof_mid',cop='band',ph=.7,lv=1,clut=8,base=.5,storey=3.5,str1=True,band=False,doors=()):
    """plain flat-roofed building: parts=[(outline or None for the footprint, storeys)]"""
    def f(s):
        for q,n in parts:
            q=q or ortho(s.fp);s.mass(q,[storey+.3]+[storey]*(n-1) if n else [3.6],m,S,('flat',rm,ph,cop,band),doors,pl=base,strm=cop,str_=((base+storey+.3,) if str1 and n>1 else ()),lv=lv)
        for q,n in parts:
            M=s.M[0] if q is None else next(o for o in s.M if o['q'] is q or o['q']==(R(*q) if not isinstance(q[0],tuple) else q));A=area(M['q']);k=min(clut,int(A/60)+1);s.clutter(M['q'],M['top']+.02,k)
        M=s.M[0];x=[p[0] for p in M['q']];y=[p[1] for p in M['q']]
        for _ in range(30):
            a,c=s.rng.uniform(min(x)+3,max(x)-3),s.rng.uniform(min(y)+3,max(y)-3)
            if n>1 and all(inside(M['q'],a+u,c+v) for u in(-3.2,3.2) for v in(-2.6,2.6)) and not s.hidden(None,a,c,M['top']+1.6):s.head(a-2.4,a+2.4,c-1.7,c+1.7,M['top'],2.6,m);break
    return f
def pitched(st,m,S,sl=.45,tile=TB,over=.7,ax=None,q=None,doors=(),lv=1,pl=.5,brk=0,str_=(),ch=(),flat=()):
    """one pitched roof over the footprint: hipped, or gabled when ax is given"""
    def f(s):
        q_=q or ortho(s.fp);s.mass(q_,st,m,S if isinstance(S,list) else [S]*len(st),('gable',sl,tile,over,ax) if ax else ('hip',sl,tile,over),doors,pl=pl,brk=brk,str_=str_,lv=lv)
        for r in flat:s.mass(R(*r),[3.2],m,[SMALL],('flat','roof_mid',.4),pl=.3)
        for x,y in ch:s.chimney(x,y,pl+sum(st)+.8,pl+sum(st)+5.0,m)
    return f
def dianhua(s): # telephone office
    m='greybrick';s.mass(R(.5,15,-17.7,1.5),[3.8,3.6],m,[GREY,GREY],('hip',.5,TB,.8),[('w',-8,'porch',2,2.7)],brk=1,str_=(4.4,));s.mass(R(-17.3,.5,.4,11.5),[3.6,3.2],m,[GREY,GREY],('flat','roof_dark',.5));s.mass(R(.5,17.2,1.5,11.5),[3.6],m,[GREY],('flat','roof_mid',.4));s.mass(R(15,22,-12,-8),[3.0],m,[SMALL],('flat','roof_mid',.3),pl=.3)
def nisha(s): # sediment laboratory: huge test hall
    m='orangebrick';s.mass(R(-5.5,23.9,-20.7,62.7),[9.6],m,[HIGH],('gable',.20,'roof_olive',.6,'y'),[('e',20,'canopy',4,3.6)],pl=.5,lv=1);s.mass(R(-17.6,-5.5,-30.7,62.7),[6.2],m,[dict(HIGH,h=2.4,sill=1.4)],('flat','roof_pale',.5));s.mass(R(-11.4,23.9,62.7,71.6),[4.0,3.6],m,[RIB,RIB],('flat','roof_olive',.6));s.mass(R(-5.5,16.7,-55.4,-20.7),[7.4],m,[dict(HIGH,h=2.8,sill=1.8)],('gable',.2,'roof_olive',.5,'y'))
    s.clutter(R(-16,-7,-28,60),6.75,10)
    for y in range(-14,60,9):s.b.box(8.6,9.8,y-.6,y+.6,13.0,14.2,'steel','b');s.b.box(8.3,10.1,y-.9,y+.9,14.2,14.35,'steel','')
def dongli(s):
    m='orangebrick';s.mass(R(-27.9,-14,-18.2,12.2),[7.4],m,[HIGH],('gable',.22,'roof_pale',.5,'y'));s.mass(R(28,42,-18.2,12.2),[7.4],m,[HIGH],('gable',.22,'roof_pale',.5,'y'));s.mass(R(-14,28,-16,10),[3.9,3.6],m,[RIB,RIB],('flat','roof_mid',.7,'band'));s.clutter(R(-13,27,-15,9),8.05,12)
def liangku(s):
    m='orangebrick';s.mass(R(-12.4,18.6,-8,19.2),[6.4],m,[dict(HIGH,h=1.6,sill=3.6)],('gable',.3,TR,.6,'x'));s.mass(R(-12.4,18.6,-28.7,-8),[3.8,3.6],m,[RIB,RIB],('flat','roof_mid',.6));s.clutter(R(-11,17,-27,-9),7.95,8)
def huanjing(s): # environment laboratories: big dark roof, green glazed strip, low white wing
    m='orangebrick';s.mass(R(-18,2,-16,20.5),[4.2,3.8,3.8],m,[CURT,RIB,RIB],('hip',.14,'roof_olive',.5),pl=.5);s.mass(R(-22,-18,-16,20.5),[4.2,3.8],m,[CURT,CURT],('flat','roof_mid',.4));s.b.face([(-22,-16,8.95),(-18,-16,11.9),(-18,20.5,11.9),(-22,20.5,8.95)][::-1] if False else [(-22,20.5,8.95),(-22,-16,8.95),(-18,-16,11.9),(-18,20.5,11.9)],'skylight')
    for y in range(-15,21,3):s.b.box(-22,-18,y-.05,y+.05,8.8,8.95,'steel','n')
    s.mass(R(2,28.4,3,10.5),[4.2,3.0],m,[RIB,None],('gable',.3,'roof_pale',.5,'x'));s.mass(R(2,17.4,15.7,22),[4.2],m,[RIB],('flat','roof_mid',.4));s.mass(R(2,28.4,10.5,15.7),[4.2],m,[RIB],('flat','roof_mid',.4));s.mass(R(-22,12.6,-20,-16),[4.0],m,[RIB],('flat','roof_mid',.4));s.mass(R(-25.4,-22,-10.7,22),[3.8],m,[SMALL],('flat','roof_mid',.4))
    s.ac(-24.5,-8,4.4,8,'y');s.ac(4,12,4.8,14,'x');s.ac(4,18,4.8,6,'x');s.ac(-10,-18,4.6,8,'x')
def xiti(s): # west gymnasium: brick, colonnade to the track (east)
    m='redbrick';A=style(bay=4.4,w=1.9,h=3.0,sill=1.0,cols=4,rows=4,fr='frame_green',arch=1,sm='granite',rev=.28);W=dict(OLD,fr='frame_green',ac=0)
    s.mass(R(13.1,30.6,-33.6,37.1),[4.3,4.6],m,[W,dict(A,h=2.0,sill=.9)],('hip',.45,TB,1.0),[('e',3,'flush',2.6,3.0),('e',-4,'flush',1.9,2.8),('e',10,'flush',1.9,2.8)],pl=.9,brk=1.1,str_=(5.2,),lv=1)
    s.mass(R(-11.9,13.1,-19.1,25.9),[4.3,3.2],m,[W,W],('flat','roof_mid',.7,'band'),pl=.9);s.mass(R(-46.6,-11.9,-16,21.5),[7.2],m,[HIGH],('gable',.30,TB,.7,'y'),pl=.9,brk=1.2)
    b=s.b;b.box(30.6,35,-12.1,18.1,0,.9,'granite','b');b.box(30.6,35.3,-12.4,18.4,5.3,6.1,'marble','');b.box(30.6,35.7,-12.8,18.8,6.1,6.35,'marble','')
    for i in range(10):b.lathe([(.42,.9),(.4,1.05),(.33,1.15),(.30,4.8),(.40,4.98),(.42,5.1),(.42,5.3)],'marble',12,34.5,-11.5+29*i/9)
    for i in range(6):b.box(35+i*.32,35.32+i*.32,-3,9,0,.75-i*.15,'granite','b')
    b.box(-6,8,-10,16,8.5,9.6,'conc','bt');b.box(-6.2,8.2,-10.2,16.2,9.6,9.75,'skylight','')
def mengmw(s): # student centre
    m='orangebrick';s.mass([(-28,-28),(-14.9,-28),(-14.9,-21.2),(19.2,-21.2),(19.2,18.7),(-10.3,18.7),(-10.3,16.8),(-22.9,16.8),(-28,11)],[4.4,3.9,3.9,3.9],m,[CURT,RIB,RIB,RIB],('flat','roof_mid',.9,'band',True),[('s',4,'canopy',4,3.2)],str_=(4.9,))
    s.b.box(-8,8,-14,2,16.65,18.0,'conc','bt');s.b.box(-8.2,8.2,-14.2,2.2,18.0,18.2,'skylight','');s.clutter(R(-26,18,-19,16),16.62,12)
def wujiao(s): # No.5 teaching building: staggered pale blocks
    m='redbrick';K=[(-23.4,-10,-5.1,8,4),(-14.6,-3.8,8,24,3),(-9,5.1,6.7,19,4),(5.1,24.8,11.6,23.4,4),(-14,-3,-17.5,8,3),(-9,12.1,-17.4,-3.9,4),(-22.5,-10.5,-29.9,-17.5,4),(-10.5,0,-32.8,-17.5,3)]
    for i,(a,c,d,e,n) in enumerate(K):s.mass(R(a,c,d,e),[3.9]+[3.5]*(n-1),m,RIB,('flat','roof_pale',.9+.05*(i%3),'stucco',True),[('w',-12,'canopy',2.6,2.8)] if i==4 else (),strm='stucco',str_=(4.4,));s.clutter(R(a+1,c-1,d+1,e-1),.6+3.9+3.5*(n-1)+.02,2)
    s.head(-20,-14,-2,3,18.6-3.5,2.4,'stucco')
def dorm(st,m,pieces=None,**k):
    """old student houses; chamfered plans get hand-made roof pieces"""
    def f(s):
        q=s.fp if pieces else ortho(s.fp);W=k.get('S',DORM);r=('hip',k.get('sl',.42),k.get('tile',TB),.8)
        s.mass(q,st,m,[W]*len(st),None if pieces else r,k.get('doors',()),pl=.8,str_=(.8+st[0],),brk=1.2)
        if pieces:
            M=s.M[0];z=M['top']
            for w,n in(([(0,z-.62),(.09,z-.56),(.09,z-.36),(.03,z-.34)],'band'),([(.03,z-.36),(.03,z-.24),(.78,z-.18),(.78,z-.12),(.9,z-.12),(.9,z+.02),(.8,z+.02)],'wood_eave')):s.b.sweep(q,w,n,True)
            hull=q
            for P in pieces(s.fp):s.P.setdefault(r[2],[]).append(Pitch(P,z,r[1],None,.8))
        for x,y in k.get('ch',()):s.chimney(x,y,.8+sum(st)+1,.8+sum(st)+5,m)
    return f
def mingzhai(q):
    """U plan with cut corners -> five overlapping convex strips of the outer hull"""
    hull=[(-40.5,15.5),(-40.5,-7.7),(-25,-19.4),(37.4,-19.4),(46,-11.3),(45.4,17.2),(-29.3,17.2)];hull=[(-40.5,15.5),(-40.5,-7.7),(-25,-19.4),(37.4,-19.4),(46,-11.3),(45.6,17.2),(33.9,17.2),(-29,15.5)]
    H=[(-40.5,15.5),(-40.5,-7.7),(-25,-19.4),(37.4,-19.4),(46,-11.3),(45.6,17.2)];w=lambda h:clip(H,h)
    n=lambda p,r:((-(r[1]-p[1]))/math.hypot(r[0]-p[0],r[1]-p[1]),(r[0]-p[0])/math.hypot(r[0]-p[0],r[1]-p[1]))
    def strip(p,r,d):a,c=n(p,r);return clip(H,(-a,-c,a*p[0]+c*p[1]+d))
    return [clip([(-40.5,15.5),(-40.5,-7.7),(-25,-19.4),(-28.9,-19.4),(-28.9,15.5)] if False else [(-40.5,-7.7),(-28.9,-16.4),(-28.9,15.5),(-40.5,15.5)],(0,0,1)),strip((-40.5,-7.7),(-25,-19.4),11),strip((-25,-19.4),(37.4,-19.4),11),strip((37.4,-19.4),(46,-11.3),11.3),[(34,-14.9-7.6),(37.4,-19.4),(46,-11.3),(45.6,17.2),(34,17.2)][1:]]
def compound(s,kinds={},face={},he=None,gap=.9):
    """wings of a courtyard outline as separate halls facing the court"""
    q=ortho(s.fp);P=partition(q);X=[p[0] for p in q];Y=[p[1] for p in q];ox,oy=(min(X)+max(X))/2,(min(Y)+max(Y))/2
    for i,(x0,x1,y0,y1) in enumerate(P):
        w,d=x1-x0,y1-y0;ew=w>=d or w>9.5
        if len(P)>1 and i and min(w,d)>2: # leave the usual narrow gap to the hall it would run into
            for a0,a1,c0,c1 in P[:i]:
                if ew and c0<(y0+y1)/2<c1:x0,x1=(x0+gap,x1) if abs(a1-x0)<.1 else (x0,x1-gap) if abs(a0-x1)<.1 else (x0,x1)
                if not ew and a0<(x0+x1)/2<a1:y0,y1=(y0+gap,y1) if abs(c1-y0)<.1 else (y0,y1-gap) if abs(c0-y1)<.1 else (y0,y1)
        w,d=x1-x0,y1-y0;cx,cy=(x0+x1)/2,(y0+y1)/2
        if min(w,d)<2.2:continue
        r=face.get(i,(180 if cy<oy-1.5 and len(P)>1 else 0) if ew else (-90 if cx>ox+1 else 90));kd=kinds.get(i,'ying' if i==0 else 'juan')
        W,Dp=(w,d) if r in(0,180) else (d,w);ov=.9 if kd=='xie' else .62
        with s.b.at(cx,cy,0,r):hall(s.b,W-.5,Dp-1.3,he or 2.65+.07*Dp,kd,ver=1.35 if Dp>7.2 else 0,plat=.5 if kd=='xie' else .35)
def gongzi(s):compound(s,{0:'xie',1:'xie',2:'juan'},{2:90},3.5)
def gate_hall(s): # Gongzi Hall's entrance range, with its name board
    compound(s,{0:'xie'},{0:0},3.5);b=s.b;q=s.fp;y=min(p[1] for p in q);x=(min(p[0] for p in q)+max(p[0] for p in q))/2
    b.box(x-1.15,x+1.15,y+.45,y+.6,3.02,3.86,'gold','');b.box(x-1.05,x+1.05,y+.42,y+.46,3.12,3.76,'ink','n')
def gutang(s): # Guyue Hall: two courts, reconstructed from the parts that show between the trees
    b=s.b;H=lambda x,y,w,d,r,k,he=3.0,**a:(hall(b.at(x,y,0,r),w,d,he,k,**a),b.pop())
    H(-8,7.2,22,7.6,0,'ying',3.3,ver=1.35);H(17.5,7.4,19,7,0,'ying',3.2,ver=1.3);H(-8,-13.6,22.5,5.8,180,'juan',2.9);H(17.5,-13.6,19,5.8,180,'juan',2.9)
    H(-17.4,-3.2,11.5,5.2,90,'juan',2.8);H(4.4,-3.2,11.5,5,-90,'juan',2.8);H(27.2,-3.2,12.5,5.2,-90,'juan',2.8)
    for p,q,g in(((-20.4,2.8),(-20.4,10.8),0),((4,-10.9),(8,-10.9),0),((3.4,10.8),(8,10.8),0),((3.6,3.6),(8.2,3.6),'moon'),((30.2,3),(30.2,10.8),0),((-20.4,-16.8),(-20.4,-9),0),((30.2,-16.8),(30.2,-9.4),0)):cwall(b,p,q,2.6,gate=g or None)
def row(st=(3.3,),m='greybrick',S=SMALL,sl=.55,tile=TG,ax='x',ch=()):return pitched(list(st),m,S,sl,tile,.5,ax=ax,pl=.35,ch=ch)
def gongjiao(s):
    m='greybrick';q=ortho(s.fp)
    s.mass(q,[3.6],m,[GREY],('hip',.5,TG,.6),pl=.4)
SPEC={85379557:shuili,85379553:wenxi,1337329588:dongzhen,83990425:jiushuili,83990426:jiutumu,83810378:jixie,937833952:zhaosheng_e,937833951:zhaosheng_w,937833948:bingsuo,937833947:jiasuo,20779764:yifu,852646108:liwz,
 408817713:dianhua,80341870:nisha,937833953:dongli,937833955:liangku,80716744:huanjing,226623363:xiti,80341746:mengmw,79701105:wujiao,856849934:gutang,659826161:gongzi,1059165167:gate_hall,
 408816988:flats([((-10.3,0,-8.7,8.9),2),((0,15.3,-4.8,8.9),2)],'greybrick',GREY,'roof_mid','conc',.5),937833954:pitched([3.8,3.4],'greybrick',GREY,.12,'roof_pale',.4,ax='y',doors=[('w',0,'canopy',2,2.6)]),
 1113711571:row(),84727246:flats([((-.7,19.5,-19.6,16.9),3),((-12.6,-.7,-3.4,4),3)],'redbrick',MOD),79700261:flats([((-31.3,17.5,-3.2,14),4),((5.8,23.5,-12.6,3.3),4)],'redbrick',RIB,band=True),
 79700258:flats([((-46,22.8,-7.5,7),4),((3.5,12.5,-10.1,-7.5),4),((1.8,10.1,7,13.9),3)],'redbrick',RIB,band=True),1067508253:flats([(None,2)],'greybrick',MOD),
 226670893:pitched([3.7,3.4],'redbrick',MOD,.35,TB,.6,ax='x'),1196722208:flats([((-9,13,-6,4),1)],'redbrick',MOD),226666792:flats([(None,2)],'redbrick',MOD),
 80813584:flats([((-26.2,19.4,-.9,16.2),3),((6.3,19.4,-17,-.9),3)],'redbrick',RIB),1060959370:flats([(None,3)],'redbrick',MOD),83892406:pitched([3.4],'greybrick',SMALL,.5,TG,.5,pl=.35),
 1150459899:row(ax='y'),1150459900:row(),80917040:flats([((-17.6,12.4,-.4,13.7),3),((-1.1,12.4,-20,-.4),3)],'orangebrick',MOD,'roof_mid','band',.8,band=True,clut=10),
 83810434:dorm([3.6,3.3,3.3],'redbrick',doors=[('s',5,'porch',2,2.7)]),83810503:dorm([3.7,3.4,3.4],'redbrick',mingzhai,doors=[('s',6,'porch',2.4,2.8)]),83810686:dorm([3.7,3.4,3.4],'redbrick',doors=[('s',1,'porch',2.4,2.8)],ch=((1,10),(1,-8))),
 84112040:dorm([3.6,3.3,3.3,3.3],'redbrick',sl=.36,doors=[('s',8,'canopy',2,2.7)]),84110336:dorm([3.6,3.3,3.3,3.3],'redbrick',sl=.36,doors=[('s',0,'canopy',2,2.7)]),84273994:dorm([3.6,3.4,3.3],'redbrick',doors=[('w',10,'porch',2,2.7)],ch=((1,10),)),
 84273997:flats([(None,2)],'redbrick',MOD),226666911:pitched([4.6],'greybrick',GREY,.4,TG,.6,ax='x',doors=[('s',4,'porch',2.2,2.8)]),84273996:pitched([3.6,3.4],'greybrick',GREY,.5,TB,.7,ax='y',brk=1.1),84273995:pitched([4.4],'greybrick',GREY,.42,TG,.6,ax='y'),
 1150469990:flats([((-7.7,11.5,-8.1,5.4),2)],'greybrick',MOD),937833949:flats([((-12.2,15.4,-2.6,6.8),2),((2.7,15.4,-7.7,-2.6),1)],'greybrick',MOD),937833950:pitched([3.4],'greybrick',SMALL,.5,TG,.5,pl=.35,ch=((2,1),)),
 1378009799:pitched([3.6],'greybrick',SMALL,.55,TG,.55,ch=((0,-2),(-10,-1),(11,-1))),1378009815:pitched([3.6],'greybrick',SMALL,.55,TG,.55,ch=((-2,-2),(9,0))),1378009800:pitched([3.6],'greybrick',SMALL,.55,TG,.55,ch=((-1,-2),(-11,2)),q=[(-15,-9.6),(-7.6,-9.6),(-7.6,-6.8),(11.8,-6.8),(11.8,-11.3),(17.8,-11.3),(17.8,3.7),(11.8,3.7),(11.8,-.6),(4.2,-.6),(4.2,7.2),(-4.9,7.2),(-4.9,-.6),(-8,-.6),(-8,12),(-15,12)]),
 451338305:flats([((-15.5,8.8,-15.4,10),2),((8.8,14.4,.3,10),1)],'redbrick',MOD)}
for i in(1378009827,1378009828,1378009829,1378009801,1378009802,1378009807,1378009808):SPEC[i]=row(ch=((-5,1.2),(5,1.2)))
FACE={1059165158:-90,1059165165:-90,1059165166:90,1059165163:180,1059165153:0}
NOTMINE={33457842,515228722,83805067,226633636,79701310,79701309,80716732,79701306,20779765}
def ids():return [i for i,q in BLD.items() if i not in NOTMINE and -290<q['c'][0]<280 and -380<q['c'][1]<290]
def walls_(b):
    for p,q,g in WALLS:cwall(b,p,q,2.4,gate=g)
WALLS=[((-129.6,-150.5),(-153,-151.8),0),((-153,-151.8),(-153.4,-139.4),'moon'),((-134,-134),(-131.7,-134),0),((-153.4,-118.6),(-153.2,-131.4),'moon'),((-133.6,-115),(-129.4,-115),0),((-105.4,-113),(-98.9,-112.6),'moon'),((-135.9,-88),(-131.8,-88),0),
 ((-139.7,-64),(-133.7,-67),'moon'),((-105.9,-70),(-101.6,-69.6),0),((-72,-78),(-75,-81),0),((-73.8,-111.2),(-73,-113.7),0),((-156,-122.8),(-155.9,-136.6),'moon'),((-174.2,-123.7),(-173.5,-137.6),0),((-156.7,-117),(-153.8,-117),0),((-159,-90.8),(-159.2,-93.6),0)]
def build():
    only=os.environ.get('CTX_ONLY');L=ids();O=[]
    if only:L=[int(x) for x in only.split(',')]
    for i in L:
        x,y=BLD[i]['c'];near=abs(x)<175 and -330<y<200;s=Bld(i,1 if near else 0);f=SPEC.get(i)
        if f:f(s)
        else:compound(s,face={0:FACE[i]} if i in FACE else {})
        O.append(s.done())
        if os.environ.get('CTX_STAT'):print('STAT',i,BLD[i]['name'],len(s.b.f),flush=True)
    if not only and WALLS:b=B('ctx_courtyard_walls');walls_(b);O.append(b.build())
    if os.environ.get('CTX_BACK'): # debugging: faces seen from behind turn red
        for m in list(bpy.data.materials):
            if not m.use_nodes:continue
            nt=m.node_tree;o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');p=nt.nodes['Principled BSDF'];g=nt.nodes.new('ShaderNodeNewGeometry');e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,0,0,1);e.inputs[1].default_value=8;x=nt.nodes.new('ShaderNodeMixShader');nt.links.new(g.outputs['Backfacing'],x.inputs[0]);nt.links.new(p.outputs[0],x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
    return O
