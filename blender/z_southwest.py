"""South-west quarter: staff housing (西 1-47楼, 1-19公寓, 西南 1-20, 中 1-8楼, 胜因院 houses), 附小 (知行楼, 修远楼, 启程楼, 华韵楼, 博雅楼 ...), canteens 寓园 / 家园, sheds.
Evidence: research/bld_student.md (R3, R4, R5, R9, schools), ref/bld_student, ref/z_southwest, satellite (lift towers, stair vents, roof shapes read off research/sat.jpg)."""
from zkit import *
def _capfoot(b,a,c,r,m,_r=context.ridge):
    """ridge cap with its underside: the edges stand clear of the tiles, from below one looked into the hollow"""
    _r(b,a,c,r,m);a,c=V(a),V(c);d=c-a
    if d.length<.25:return
    t=V((-d.y,d.x,0)).normalized();up=d.cross(t).normalized();up=up if up.z>0 else -up;p,q=t*r*1.15-up*r*.35,-t*r*1.15-up*r*.35;b.face([a+q,a+p,c+p,c+q],m)
ridge=context.ridge=_capfoot
def hx(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in(0,2,4)])
PLAIN.update(swh_conc=(hx('A79F91'),.88,0),sw_concd=(hx('8A8377'),.9,0),sw_panel=(hx('9F9585'),.9,0),sw_joint=(hx('6F675B'),.9,0),sw_brown=(hx('5F4A3D'),.8,0),sw_brownd=(hx('4B392F'),.85,0),sw_beige=(hx('B9AE9C'),.85,0),sw_bgrey=(hx('8F9396'),.85,0),
  sw_pvc=(hx('DCDDDB'),.4,0),sw_alu=(hx('8E9394'),.4,.4),sw_oldst=(hx('5E6A63'),.6,0),sw_dark=(hx('2B2F31'),.45,.2),sw_lift=(hx('2B527F'),.04,.25),sw_liftf=(hx('9AA0A3'),.35,.6),swh_roof=(hx('77766D'),.95,0),sw_roofd=(hx('57584F'),.95,0),sw_roofl=(hx('B4B2A6'),.9,0),
  sw_shed=(hx('56749C'),.45,.15),sw_shedw=(hx('C9CDD0'),.5,.1),swh_cream=(hx('E4DDC9'),.8,0),swh_blue=(hx('4A78B8'),.45,0),swh_green=(hx('24453A'),.45,0),sw_cyan=(hx('3F8C8C'),.12,.1),sw_cyand=(hx('24605F'),.5,.1),swh_red=(hx('8F4A42'),.7,0),sw_redd=(hx('7C3C36'),.7,0),sw_plate=(hx('1F3F86'),.4,0),
  sw_reddoor=(hx('6A2E22'),.5,0),sw_gdoor=(hx('28473E'),.5,0),sw_verge=(hx('54302A'),.6,0),sw_wood=(hx('6B3A28'),.55,0),sw_wht=(hx('D8D6CE'),.8,0),sw_yel=(hx('D3C59C'),.85,0),sw_sage=(hx('77907C'),.8,0),sw_bar=(hx('3B3E40'),.5,.3),sw_barw=(hx('A7ABAB'),.5,.3),sw_tarp=(hx('5E8A62'),.6,0))
HEI='/System/Library/Fonts/Hiragino Sans GB.ttc'
# ------------------------------------------------------------------ elementary
def q(b,x0,x1,z0,z1,y,m):
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def under(b,P,z,m):b.fill([(x,y,z) for x,y in P][::-1],m)
def bbox(P):X=[p[0] for p in P];Y=[p[1] for p in P];return min(X),max(X),min(Y),max(Y)
def loc(s,x,y):
    A=math.radians(s.A);c,n=math.cos(A),math.sin(A);return (x-s.cx)*c+(y-s.cy)*n,-(x-s.cx)*n+(y-s.cy)*c
def home(s,A):s.A=A
def gls(r):t=r.random();return 'glass_c' if t<.2 else 'glass_b' if t<.42 else 'glass'
FR=['sw_pvc']*7+['sw_alu']*2+['sw_oldst']*2+['sw_dark']
def W(**k):
    d=dict(c=2,t=0,f=None,cage=0,ac=0,sill='swh_conc',lint=None,k='w',rev=.14,g=None);d.update(k);return d
def acu(b,x,z,m='acbox',y=0):
    b.box(x-.4,x+.4,y-.4,y-.08,z,z+.55,m,'');b.box(x-.42,x+.42,y-.42,y,z-.05,z,'sw_barw','n')
    b.face([(x-.1+.21*math.cos(t*math.pi/4),y-.405,z+.28+.21*math.sin(t*math.pi/4)) for t in range(8)],'grille')
def cage(b,x0,x1,z0,z1,m,lv,y=0,d=.32):
    """window grille standing off the wall"""
    n=max(3,int((x1-x0)/(.17 if lv>1 else .34)));t=.013
    for i in range(n+1):x=x0+(x1-x0)*i/n;q(b,x-t,x+t,z0,z1,y-d,m)
    for z in ((z0,(z0+z1)/2,z1) if lv>1 else (z0,z1)):
        if lv>1:b.box(x0,x1,y-d,y-d+.03,z-.015,z+.015,m,'n')
        else:q(b,x0,x1,z-.02,z+.02,y-d-.004,m)
    for x in(x0,x1):
        for z in(z0,z1):b.box(x-.012,x+.012,y-d,y,z-.012,z+.012,m,'nstb'[0:2]) 
        if lv>1:
            for u in(.33,.66):b.box(x-.01,x+.01,y-d*u-.01,y-d*u+.01,z0,z1,m,'tb')
def opening(b,o,m,lv,rng,y=0):
    x0,x1,z0,z1,S=o;F=S['f'] or rng.choice(FR);g=S['g'] or gls(rng);c,t=S['c'],S['t']
    if S['k']=='door':F,g=S['f'] or 'sw_gdoor',S['g'] or (S['f'] or 'sw_gdoor')
    if lv<0:q(b,x0,x1,z0,z1,y-.08,g);return
    if lv==0:q(b,x0,x1,z0,z1,y-.05,F);q(b,x0+.08,x1-.08,z0+.08,z1-.08,y-.1,g);return
    r=y+S['rev'];b.face([(x0,y,z0),(x0,r,z0),(x0,r,z1),(x0,y,z1)],m);b.face([(x1,r,z0),(x1,y,z0),(x1,y,z1),(x1,r,z1)],m);b.face([(x0,r,z1),(x1,r,z1),(x1,y,z1),(x0,y,z1)],m)
    if S['sill']:b.box(x0-.06,x1+.06,y-.07,r,z0-.09,z0,S['sill'],'n')
    else:b.face([(x0,y,z0),(x1,y,z0),(x1,r,z0),(x0,r,z0)],m)
    if S['lint']:b.box(x0-.18,x1+.18,y-.05,y+.01,z1,z1+.16,S['lint'],'n')
    f=.055;w=(x1-x0-f)/c;zt=z1-t if t else z1
    if S['k']=='door':
        q(b,x0,x1,z0,z1,r,F)
        for i in range(c):
            a,e=x0+f+w*i,x0+w*(i+1);q(b,a,e,z0+1.05,zt-.12,r-.015,'glass');q(b,a+.06,e-.06,z0+.15,z0+.9,r-.02,F)
            if lv>1:b.box((e-.07 if i%2==0 else a+.03),(e-.03 if i%2==0 else a+.07),r-.07,r-.02,z0+.95,z0+1.25,'steel','n')
        if t:q(b,x0+f,x1-f,zt+f,z1-f,r-.015,'glass')
    elif lv==1:
        q(b,x0,x1,z0,z1,r,F)
        for i in range(c):q(b,x0+f+w*i,x0+w*(i+1),z0+f,zt-(f*.5 if t else f),r-.025,g)
        if t:q(b,x0+f,x1-f,zt+f*.5,z1-f,r-.025,g)
    else:
        q(b,x0+f,x1-f,z0+f,z1-f,r,g)
        b.box(x0,x0+f,r-.05,r,z0,z1,F,'nbtw');b.box(x1-f,x1,r-.05,r,z0,z1,F,'nbte');b.box(x0+f,x1-f,r-.05,r,z0,z0+f,F,'nweb');b.box(x0+f,x1-f,r-.05,r,z1-f,z1,F,'nwet')
        for i in range(1,c):x=x0+(x1-x0)*i/c;b.box(x-f*.55,x+f*.55,r-.045,r,z0+f,(zt if t else z1-f),F,'nbt')
        if t:b.box(x0+f,x1-f,r-.045,r,zt-f*.45,zt+f*.45,F,'nwe')
    if S['cage']:cage(b,x0-.12,x1+.12,z0-.1,z1+.1,S['cage'] if isinstance(S['cage'],str) else rng.choice(('sw_bar','sw_bar','sw_barw')),lv,y)
    if S['ac'] and rng.random()<S['ac']:acu(b,(x0+x1)/2+rng.choice((-1,1))*((x1-x0)/2+.1),z0-.85,y=y)
def front(b,L,rows,ops,lv,rng,y=0,x0=0):
    """wall facing -y from x0 to L; rows [(z0,z1,material)], ops [(xa,xb,za,zb,S)] each inside one row"""
    if lv<=0:
        k=0
        while k<len(rows):
            j=k
            while j+1<len(rows) and rows[j+1][2]==rows[k][2]:j+=1
            q(b,x0,L,rows[k][0],rows[j][1],y,rows[k][2]);k=j+1
        for o in ops:
            if lv==0 or o[1]-o[0]>.65:opening(b,o,None,lv,rng,y)
        return
    for z0,z1,m in rows:
        x=x0
        for o in sorted([o for o in ops if z0-1e-3<=o[2]<z1],key=lambda o:o[0]):
            if o[0]<x-1e-6:continue
            q(b,x,o[0],z0,z1,y,m);q(b,o[0],o[1],z0,o[2],y,m);q(b,o[0],o[1],o[3],z1,y,m);x=o[1];opening(b,o,m,lv,rng,y)
        q(b,x,L,z0,z1,y,m)
def plate(b,x,z,name,num,lv,y=0,h=.62):
    """blue house plate: name on blue, number on white"""
    b.box(x-.95,x+.35,y-.05,y,z,z+h,'sw_plate','n');b.box(x+.35,x+.95,y-.05,y,z,z+h,'sw_pvc','n')
    if lv>0:
        text(b,num,x+.65,y-.05,z+.13,.42 if len(num)<2 else .34,'sw_plate',HEI,.012,1)
        if lv>1:text(b,'清华大学',x-.3,y-.05,z+.35,.17,'sw_pvc',HEI,.012,1);text(b,name,x-.3,y-.05,z+.1,.17,'sw_pvc',HEI,.012,1)
def flat(b,P,z,m='swh_roof',over=.35,rim=.14,sl='swh_conc',th=.2):
    """flat roof with a thin overhanging concrete slab"""
    b.fill([(x,y,z+rim-.06) for x,y in P],m);b.sweep(P,[(0,z-th),(over,z-th),(over,z+rim),(-.12,z+rim),(-.12,z+rim-.06)],sl,True)
def parapet(b,P,z,h,wm,m='swh_roof',cop='swh_conc',t=.24):
    """parapet: outer wall face up to z+h, coping, inner face"""
    b.fill([(x,y,z) for x,y in P],m);b.sweep(P,[(0,z),(0,z+h)],wm,True);b.sweep(P,[(0,z+h-.02),(.05,z+h),(.05,z+h+.08),(-t-.03,z+h+.08),(-t-.03,z+h),(-t,z+h),(-t,z)],cop,True)
def vents(b,z,L,lv):
    if lv<0:return
    for x,y in L:b.box(x-.32,x+.32,y-.32,y+.32,z,z+.75,'swh_conc','b');b.box(x-.42,x+.42,y-.42,y+.42,z+.75,z+.83,'sw_concd','')
def heater(b,x,y,z,lv):
    """domestic solar water heater facing south"""
    if lv<1:return
    b.face([(x-.9,y-1.,z+.1),(x+.9,y-1.,z+.1),(x+.9,y+.1,z+1.1),(x-.9,y+.1,z+1.1)],'solar');b.face([(x-.9,y+.1,z+1.07),(x+.9,y+.1,z+1.07),(x+.9,y-1.,z+.07),(x-.9,y-1.,z+.07)],'steel');b.tube((x-1,y+.2,z+1.2),(x+1,y+.2,z+1.2),.23,'sw_pvc',8 if lv>1 else 6)
    for e in(-.8,.8):b.box(x+e-.02,x+e+.02,y+.18,y+.22,z,z+1.,'steel','bt')
def pipe(b,x,z0,z1,m='sw_barw',lv=1):
    if lv>0:b.box(x-.055,x+.055,-.15,-.03,z0,z1,m,'b')
def tiled(s,P,z,slope,tile,over=.55,ax=None,em='wood_eave',strm='swh_conc',m='redbrick'):
    """pitched roof over an outline with the shared eaves"""
    if ax:x0,x1,y0,y1=bbox(P);P=R(x0,x1,y0,y1)
    s.eaves(dict(q=P,roof=('gable',slope,tile,over,ax,em) if ax else ('hip',slope,tile,over,None,em),top=z,strm=strm,m=m,lv=s.lv,brk=0))
def simple(b,x0,x1,y0,y1,z,h,tile,over=.4,ax='x',wall='greybrick',em='sw_concd',t=.12):
    """cheap gable roof: two slopes, verge thickness, gable triangles. walls end at z"""
    if ax=='y':
        with b.at(0,0,0,90):simple(b,y0,y1,-x1,-x0,z,h,tile,over,'x',wall,em,t)
        return
    c=(y0+y1)/2;d=(y1-y0)/2;k=h/d;ze=z-over*k;X0,X1=x0-over*.7,x1+over*.7
    b.face([(X0,y0-over,ze+t),(X1,y0-over,ze+t),(X1,c,z+h+t),(X0,c,z+h+t)],tile);b.face([(X1,y1+over,ze+t),(X0,y1+over,ze+t),(X0,c,z+h+t),(X1,c,z+h+t)],tile)
    b.face([(X0,c,z+h),(X1,c,z+h),(X1,y0-over,ze),(X0,y0-over,ze)],em);b.face([(X1,c,z+h),(X0,c,z+h),(X0,y1+over,ze),(X1,y1+over,ze)],em)
    q(b,X0,X1,ze,ze+t,y0-over,em);b.face([(X1,y1+over,ze),(X0,y1+over,ze),(X0,y1+over,ze+t),(X1,y1+over,ze+t)],em)
    for sg in(-1,1):
        with b.at(x1 if sg>0 else x0,c,0,90*sg):
            b.face([(-d,0,z),(d,0,z),(0,0,z+h)],wall)
            for e in(-1,1):
                f=[(e*(d+over),-over*.7,ze),(0,-over*.7,z+h),(0,-over*.7,z+h+t),(e*(d+over),-over*.7,ze+t)];b.face(f if e<0 else f[::-1],em)
# ------------------------------------------------------------------ walk-up slabs, 1960s-80s
PL=.5
def balcony(b,xc,w,n,H,lv,rng,d=1.25,pm='swh_conc',z0=PL,glazed=.92,first=0):
    """stack of balconies, nearly all glazed in by the tenants, each in his own frames"""
    x0,x1=xc-w/2,xc+w/2
    if lv<0:
        b.box(x0,x1,-d,0,z0+first*H,z0+n*H,pm,'nb')
        for k in range(first,n):q(b,x0+.08,x1-.08,z0+k*H+1.05,z0+k*H+2.5,-d-.07,'glass')
        return
    for k in range(first,n):
        z=z0+k*H;g=rng.random()<glazed;F=rng.choice(FR);b.box(x0,x1,-d,0,z-.12 if k else z-PL,z+1.02,pm if g or rng.random()<.6 else 'sw_concd','n'+('' if k else 'b'))
        if k==n-1:b.box(x0-.08,x1+.08,-d-.1,0,z+2.62,z+2.75,'swh_conc','n')
        if not g:
            if lv>0:
                q(b,x0+.05,x1-.05,z+1.02,z+2.6,-.02,'glass')
            continue
        zt=z+2.62 if k==n-1 else z+H-.12;za=z+1.02;G=gls(rng);nx=max(3,round(w/.75))
        q(b,x0,x1,za,zt,-d,F)
        for i in range(nx):
            w1=(w-.05)/nx;q(b,x0+.05+w1*i,x0+w1*(i+1),za+.05,zt-.05,-d-.02,G)
        for x,sg in((x0,-1),(x1,1)):
            f=[(x,-d,za),(x,0,za),(x,0,zt),(x,-d,zt)];b.face(f if sg>0 else f[::-1],F);e=x+sg*.02;f=[(e,-d+.06,za+.05),(e,-.06,za+.05),(e,-.06,zt-.05),(e,-d+.06,zt-.05)];b.face(f if sg>0 else f[::-1],G)
        if lv>1:
            b.box(x0,x1,-d-.045,-d-.015,zt-.5,zt-.45,F,'n')
            for i in range(1,nx):x=x0+w*i/nx;b.box(x-.03,x+.03,-d-.05,-d-.015,za,zt,F,'nbt')
            if rng.random()<.35:acu(b,x0+.6+rng.random()*(w-1.2),z+.2,y=-d)
def lift(b,u,n,H,lv,rng,rend='sw_beige',d0=2.1,w=2.5,dd=2.3,dirs=1):
    """rendered landing block and steel-and-blue-glass lift tower in front of a stair (seen: 西南15, 南7)"""
    zt=PL+n*H+1.2;zb=PL+n*H-.1;hw=1.35
    # landing block, open passage below
    for sg in(-1,1):
        with b.at(u+sg*hw,0,0,90*sg):
            # local x runs along the side wall, 0 at tower side for sg=1? keep symmetrical by using only the middle
            L0,L1=(-d0,0) if sg<0 else (0,d0)
            if sg<0:
                rows=[(2.7,zb,rend)];xa,xb=0,d0
            else:rows=[(2.7,zb,rend)];xa,xb=-d0,0
            c=(xa+xb)/2;ops=[(c-.45,c+.45,z,z+.85,W(c=2,f='sw_pvc',rev=.08,sill=None)) for z in [PL+H*k+1.0+H*.5 for k in range(n) if PL+H*k+1.9+H*.5<zb]]
            with b.at(0,0,0,0):
                if lv>0:
                    zs=2.7
                    for o in ops:lo=max(zs,o[2]-.6);lo>zs and q(b,xa,xb,zs,lo,0,rend);front(b,xb,[(lo,o[3]+.4,rend)],[o],lv,rng,0,xa);zs=o[3]+.4
                    q(b,xa,xb,zs,zb,0,rend)
                else:front(b,xb,rows,ops if lv==0 else [],lv,rng,0,xa)
    b.face([(u-hw,-d0,zb),(u+hw,-d0,zb),(u+hw,0,zb),(u-hw,0,zb)],'swh_roof');b.face([(u-hw,0,2.7),(u+hw,0,2.7),(u+hw,-d0,2.7),(u-hw,-d0,2.7)],rend)
    q(b,u-hw,u+hw,2.7,zb,-d0,rend)
    if lv>0:
        for e in(-1,1):b.box(u+e*hw-.12*(e+1),u+e*hw-.12*(e-1),-d0,-d0+.24,0,2.7,rend,'bt')
    # tower
    x0,x1,y0,y1=u-w/2,u+w/2,-d0-dd,-d0-.004;b.box(x0,x1,y0,y1,0,1.05,'sw_bgrey','bt')
    b.box(x0,x1,y0,y1,1.05,zt,'sw_lift','bt');b.box(x0-.3,x1+.3,y0-.3,y1+.3,zt,zt+.32,'sw_shedw','')
    if lv>=0:
        for x in(x0,x1):
            for y in(y0,y1):b.box(x-.07,x+.07,y-.07,y+.07,0,zt,'sw_liftf','bt')
    if lv>0:
        nz=round((zt-1.05)/1.45)
        for j in range(nz+1):
            z=1.05+(zt-1.05)*j/nz;t=.028
            q(b,x0,x1,z-t,z+t,y0-.012,'sw_liftf')
            for sg,x in((-1,x0),(1,x1)):f=[(x+sg*.012,y0,z-t),(x+sg*.012,y1,z-t),(x+sg*.012,y1,z+t),(x+sg*.012,y0,z+t)];b.face(f if sg>0 else f[::-1],'sw_liftf')
        q(b,u-.55,u+.55,.1,2.25,y0-.02,'steel') if dirs==2 else None
def slab(s,n=5,H=2.8,wm='redbrick',stairs=3,lifts=False,roof_='flat',rend=None,bal='pair',bw=3.1,cages=.35,name=None,num=None,trim='swh_conc',step=None,band=True,box=None,end='win',over=.32,rm='swh_roof',balm='swh_conc',deep=1.25):
    """E-W slab: stairs on the north, balconies on the south. stairs = count or list of world x"""
    b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=bbox(ortho(s.fp));L=x1-x0;D=y1-y0;zt=PL+n*H;P=R(x0,x1,y0,y1)
    if isinstance(stairs,int):st=[x0+L*(i+.5)/stairs for i in range(stairs)]
    else:st=sorted(loc(s,x,(BLD[s.id]['c'][1]))[0] for x in stairs)
    m=[x0]+[(a+c)/2 for a,c in zip(st,st[1:])]+[x1]
    zs=lambda k:PL+k*H
    rows=[(0,PL,'swh_conc')]+[(zs(k),zs(k+1),wm) for k in range(n)]
    # north: kitchens, baths and small rooms round every stair
    N=[]
    for i,t in enumerate(st):
        for sg,e in((-1,m[i]),(1,m[i+1])):
            hw=abs(e-t);hw=min(hw,9.5);col=[(.27,.95),(.52,1.5),(.82,1.5)] if hw>6.4 else [(.36,.95),(.74,1.5)] if hw>4.4 else [(.6,1.1)]
            for a,w in col:
                x=t+sg*max(hw*a,1.4+.3+w/2)
                for k in range(n):N.append((x1-x-w/2,x1-x+w/2,zs(k)+.95,zs(k)+(2.35 if w>1 else 2.25),W(c=2 if w<1.2 else rng.choice((2,3)),cage=1 if (k==0 and rng.random()<.85) or rng.random()<cages*.6 else 0,ac=.3,lint=trim if band else None,sill=trim)))
            if abs(e-t)>10.5:
                x=t+sg*(abs(e-t)-1.6)
                for k in range(n):N.append((x1-x-.7,x1-x+.7,zs(k)+.95,zs(k)+2.35,W(ac=.3,lint=trim,sill=trim)))
        if not lifts:
            for k in range(1,n):N.append((x1-t-.6,x1-t+.6,zs(k)-.25,zs(k)+.75,None))
            N.append((x1-t-.75,x1-t+.75,PL-.35,PL+1.95,None))
    # stair windows straddle the floors: cut the wall by columns instead
    with b.at(x1,y1,0,180):
        if lifts:front(b,L,rows,[o for o in N if o[4]],lv,rng)
        else:
            xs=0
            for t in sorted(x1-t for t in st):
                a,c=t-1.25,t+1.25;front(b,a,rows,[o for o in N if o[4] and xs<=o[0] and o[1]<=a],lv,rng,0,xs);xs=c
                rr=[(0,PL+2.0,wm)]+[(zs(k)-.8+(0 if k==1 else 0),zs(k)+H-.8,wm) for k in range(1,n)]+[(zs(n)-.8,zt,wm)];rr[0]=(0,zs(1)-.8,wm)
                oo=[(t-.7,t+.7,.15,2.0,W(k='door',c=2,f=rng.choice(('sw_gdoor','sw_reddoor','sw_dark')),sill=None))]+[(t-.6,t+.6,zs(k)-.35,zs(k)+.65,W(c=2,f=rng.choice(('sw_oldst','sw_pvc')),sill=trim)) for k in range(1,n)]
                front(b,c,rr,oo,lv,rng,-.12,a)
                if lv>=0:
                    for x,e in((a,-1),(c,1)):f=[(x,-.12,0),(x,0,0),(x,0,zt),(x,-.12,zt)];b.face(f if e>0 else f[::-1],wm)
                    b.box(t-1.15,t+1.15,-1.15,-.12,2.2,2.34,'swh_conc','n');b.box(t-.9,t+.9,-1.,-.12,0,.15,'swh_conc','nb')
            front(b,L,rows,[o for o in N if o[4] and o[0]>=xs],lv,rng,0,xs)
        if lifts:
            for t in st:lift(b,x1-t,n,H,lv,rng,rend or 'sw_beige')
        if lv>0:
            for i in range(1,len(m)-1):pipe(b,x1-m[i],.2,zt-.2)
            if lifts:b.box(.4,L-.4,-.12,0,zs(1)-.12,zs(1)+.02,trim,'n') if False else [b.box(p+.05,r-.05,-.28,0,zs(1)-.1,zs(1)-.02,trim,'n') for p,r in zip([0]+[x1-t+1.4 for t in reversed(st)],[x1-t-1.4 for t in reversed(st)]+[L])]
    # south: balcony pairs at the party walls, room windows by the stair axis
    S_=[];Bc=[]
    for i,t in enumerate(st):
        for sg,e in((-1,m[i]),(1,m[i+1])):
            hw=abs(e-t);w=min(bw,hw*.46)
            edge_=(i==0 and sg<0) or (i==len(st)-1 and sg>0)
            if bal=='pair':c=e-sg*(w/2+(.35 if edge_ else .12));Bc.append((c,w));fr=(hw-w-.35)
            elif bal=='mid':c=t+sg*hw*.52;Bc.append((c,w));fr=hw
            else:fr=hw
            xs=([t+sg*(fr*.5)] if fr<4.6 else [t+sg*fr*.27,t+sg*fr*.75]) if bal!='mid' else [t+sg*max(1.,(hw*.52-w/2)/2),e-sg*(hw-hw*.52-w/2)/2]
            for x in xs:
                w2=1.7 if fr<4.6 else 1.5
                if bal=='mid':w2=1.5 if hw>6 else 1.1
                for k in range(n):S_.append((x-x0-w2/2,x-x0+w2/2,zs(k)+.9,zs(k)+2.4,W(c=2 if w2<1.6 else 3,cage=1 if (k==0 and rng.random()<.8) or rng.random()<cages*.4 else 0,ac=.55,lint=trim if band else None,sill=trim)))
    with b.at(x0,y0):
        front(b,L,rows,S_,lv,rng)
        for c,w in Bc:balcony(b,c-x0,w,n,H,lv,rng,deep,balm)
        for x in m[1:-1]:pipe(b,x-x0,.2,zt-.2)
    for (px,py,r,e) in((x1,y0,90,1),(x0,y1,-90,-1)):
        with b.at(px,py,0,r):
            o=[]
            if end=='win' and D>9:
                for k in range(n):o.append((D/2-.5,D/2+.5,zs(k)+1.,zs(k)+2.2,W(c=2,ac=.2,lint=trim,sill=trim)))
            front(b,D,rows,o,lv,rng)
            if num:plate(b,(D-1.9 if e>0 else 1.9),zs(2)-.1 if n>3 else zs(1)+.4,name,num,lv)
    # roof
    if roof_=='flat':
        if rend and 0:pass
        flat(b,P,zt,rm,over,sl=trim)
        z=zt+.08;v=[(t+e*(1.9+rng.random()*.3),y1-1.6) for t in st for e in(-1,1)]+[(a,(y0+y1)/2+.6) for a in m[1:-1]];vents(b,z,v,lv)
        if step and lv>=0:
            xs=loc(s,step,BLD[s.id]['c'][1])[0];b.box(xs-.15,xs+.15,y0+.2,y1-.2,z,z+.55,trim,'b')
        for t in st:
            if rng.random()<.4:heater(b,t+rng.uniform(-3,3),y0+3.2,z,lv)
        if lv>0:
            for t in st:b.box(t-.45,t+.45,(y0+y1)/2-.45,(y0+y1)/2+.45,z,z+.5,'sw_concd','b')
    elif roof_=='par':   # 15-17公寓: tall parapet, party walls, stair heads on the north edge
        parapet(b,P,zt,.95,wm,rm,trim,.3);z=zt
        if lv>=0:
            for a in m[1:-1]:b.box(a-.15,a+.15,y0+.35,y1-.35,z,z+.7,trim,'b')
        for t in st:
            b.box(t-1.7,t+1.7,y1-4.6,y1-.32,z,z+2.5,wm,'bt');b.box(t-1.9,t+1.9,y1-4.8,y1-.12,z+2.5,z+2.68,trim,'')
            if lv>0:q(b,t-.45,t+.45,z+.1,z+2.1,y1-4.62,'sw_gdoor')
        vents(b,z,[(a+e*2.6,y1-2.2) for a in m[1:-1] for e in(-1,1)],lv)
    elif roof_[0]=='hip':tiled(s,P,zt,roof_[1],roof_[2],.6,strm=trim,m=wm)
    elif roof_[0]=='gable':tiled(s,P,zt,roof_[1],roof_[2],.5,'x',strm=trim,m=wm)
# ------------------------------------------------------------------ 3-8公寓 and 1, 2, 9-12公寓: 1950s three-storey blocks (seen: 5公寓)
def gongyu(s,num,roof_,parts=2,n=3,H=3.05,name='公寓'):
    b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=bbox(ortho(s.fp));pr=1.5 if y1-y0>14 else 0;Y1=y1-pr;L=x1-x0;D=Y1-y0;pl=.7;zt=pl+n*H;zs=lambda k:pl+k*H;wm='orangebrick';BN='sw_concd';bh=.34
    rows=[(0,.45,'swh_conc')]+[r for k in range(n) for r in ((zs(k)-(.25 if k==0 else 0),zs(k)+H-bh,wm),(zs(k)+H-bh,zs(k)+H,BN))];rowc=[(0,.45,'swh_conc')]+[r for k in range(n) for r in ((zs(k)-(.25 if k==0 else 0),zs(k)+.95,'swh_conc'),(zs(k)+.95,zs(k)+H-.45,'swh_conc'),(zs(k)+H-.45,zs(k)+H,'swh_conc'))]
    # north: brick ends, recessed bays with full-width white windows, projecting brick stairs
    e=7.2 if L>50 else 5.;st=4.6;k_=(L-2*e-parts*st)/(2*parts) if pr else 0
    segs=[('E',0,e)]
    if pr:
        x=e
        for i in range(parts):segs+=[('C',x,x+k_),('S',x+k_,x+k_+st),('C',x+k_+st,x+2*k_+st)];x+=2*k_+st
        segs.append(('E',L-e,L))
    else:
        segs=[('E',0,L)]
    with b.at(x1,Y1,0,180):
        for t,a,c in segs:
            if t=='E':
                o=[];w=c-a
                if w<9:
                    for k in range(n):
                        big,sm=(a+w*.72,a+w*.25) if a<1 else (a+w*.28,a+w*.75)
                        o+=[(big-.8,big+.8,zs(k)+.9,zs(k)+2.5,W(c=2,f='sw_pvc',cage='sw_brownd' if k<2 and rng.random()<.7 else 0,sill='swh_conc')),(sm-.42,sm+.42,zs(k)+1.05,zs(k)+2.15,W(c=1,f='sw_pvc',cage='sw_brownd' if k==0 else 0,ac=.2 if k==0 else 0))]
                else:
                    nb=round(w/3.4)
                    sts=[round(nb*(i+.5)/parts-.5) for i in range(parts)]
                    for j in range(nb):
                        c_=a+w*(j+.5)/nb
                        for k in range(n):
                            if j in sts:o+=[(c_-.8,c_+.8,.15,2.4,W(k='door',f='sw_gdoor',sill=None))] if k==0 else [(c_-.65,c_+.65,zs(k)+.25,zs(k)+1.6,W(c=2,f='sw_oldst'))]
                            else:o.append((c_-.75,c_+.75,zs(k)+.9,zs(k)+2.45,W(c=2,f='sw_pvc' if rng.random()<.7 else None,cage=k==0 and rng.random()<.7,ac=.2)))
                rr=list(rows)
                if w>=9 and lv>0:rr=[(0,2.6,wm),(2.6,zs(1)-bh,wm)]+rows[2:];rr=[(0,zs(1)-bh,wm)]+rows[2:]
                front(b,c,rr,o,lv,rng,0,a)
                if w>=9 and lv>=0:
                    for j in sts:c_=a+w*(j+.5)/nb;b.box(c_-1.2,c_+1.2,-1.2,0,2.6,2.76,'swh_conc','n');b.box(c_-1.1,c_+1.1,-1.3,0,0,.15,'granite','nb')
            elif t=='C':   # three wide lights between slender concrete posts, set back .45
                y=.45;m=max(2,round((c-a)/3.3));wv=(c-a)/m;o=[]
                for k in range(n):
                    for j in range(m):
                        if k==0 and False:continue
                        o.append((a+wv*j+.16,a+wv*(j+1)-.16,zs(k)+.95,zs(k)+H-.45,W(c=4,t=.62,f='sw_pvc',rev=.1,sill=None)))
                front(b,c,rowc,[(p,r,z0+.002,z1-.002,S) for p,r,z0,z1,S in o],lv,rng,y,a)
                for xx,sg in((a,1),(c,-1)):
                    if any(t2=='C' and abs((c2 if sg>0 else a2)-xx)<1e-6 for t2,a2,c2 in segs):continue
                    f=[(xx,0,0),(xx,y,0),(xx,y,zt),(xx,0,zt)];b.face(f if sg>0 else f[::-1],wm)
                b.face([(a,0,zt),(a,y,zt),(c,y,zt),(c,0,zt)],BN)
            else:
                y=-pr;o=[];xc=(a+c)/2;o.append((xc-.55,xc+.55,.35,2.55,W(k='door',c=1,t=.4,f='sw_gdoor',sill=None)))
                for k in range(1,n):o.append((xc-.65,xc+.65,zs(k)+.1-.0,zs(k)+1.5,W(c=2,f='sw_pvc')))
                rr=[(0,zs(1)-bh,wm)]+rows[2:];front(b,c,rr,o,lv,rng,y,a)
                for xx,sg in((a,-1),(c,1)):
                    f=[(xx,y,0),(xx,0,0),(xx,0,zt),(xx,y,zt)];b.face(f if sg>0 else f[::-1],wm)
                    if lv>=0:
                        for k in range(n):f=[(xx+sg*.015,y,zs(k)+H-bh),(xx+sg*.015,0,zs(k)+H-bh),(xx+sg*.015,0,zs(k)+H),(xx+sg*.015,y,zs(k)+H)];b.face(f if sg>0 else f[::-1],BN)
                if lv>=0:
                    b.box(xc-1.5,xc+1.3,y-1.3,y,2.72,2.86,'swh_conc','n');b.box(xc-1.1,xc+1.1,y-1.4,y,0,.33,'swh_conc','nb');b.box(xc-1.1,xc+1.1,y-1.75,y-1.4,0,.17,'swh_conc','nb')
                    if lv>0:   # side ramp with a steel rail
                        b.face([(xc-6.5,y-1.35,0),(xc-1.1,y-1.35,0),(xc-1.1,y-1.35,.33)],'swh_conc');b.face([(xc-6.5,y-1.35,0),(xc-1.1,y-1.35,.33),(xc-1.1,y-.1,.33),(xc-6.5,y-.1,0)],'swh_conc')
                        for h in(.55,.95):b.tube((xc-6.4,y-1.3,h),(xc-1.1,y-1.3,h+.33),.022,'steel',5)
                        for j in range(7):xx=xc-6.4+5.3*j/6;b.tube((xx,y-1.3,.33*j/6),(xx,y-1.3,.95+.33*j/6),.016,'steel',4)
                        b.box(xc+.85,xc+1.25,y-.04,y,1.2,2.2,'sw_pvc','n')
        if lv>0 and pr:
            for t,a,c in segs:
                if t=='E':pipe(b,(c if a<1 else a)+(-.25 if a<1 else .25),.3,zt-.3)
    # south: brick with the same string bands
    o=[];nb=max(3,round(L/3.6))
    for j in range(nb):
        c_=L*(j+.5)/nb;w=1.8 if j%3!=1 else 1.35
        for k in range(n):o.append((c_-w/2,c_+w/2,zs(k)+.9,zs(k)+2.5,W(c=3 if w>1.5 else 2,t=.45 if j%2 else 0,f='sw_pvc' if rng.random()<.75 else None,cage=k==0 and rng.random()<.6,ac=.35)))
    with b.at(x0,y0):
        front(b,L,rows,o,lv,rng)
        for x in(.35,L/2,L-.35):pipe(b,x,.3,zt-.3)
    for (px,py,r,ee) in((x1,y0,90,1),(x0,Y1,-90,-1)):
        with b.at(px,py,0,r):
            o=[]
            for k in range(n):
                for c_ in ((D*.3,D*.72) if D>9 else (D*.5,)):o.append((c_-.45,c_+.45,zs(k)+1.05,zs(k)+2.15,W(c=1,f='sw_pvc',cage='sw_brownd' if k==0 else 0)))
            front(b,D,rows,o,lv,rng);plate(b,(D-1.6 if ee>0 else 1.6),zs(1)+.55,name,num,lv)
    P=R(x0,x1,y0,Y1)
    if pr:
        for i in range(parts):   # little hipped roofs over the stairs merge with the main slope
            a=e+(2*k_+st)*i+k_;xa=x1-a-st;s.P.setdefault('tile_grey',[]).append(Pitch(R(xa,xa+st,Y1-3,y1),zt,roof_[1],'hhhh',.55))
        pp=[(x0,y0),(x1,y0),(x1,Y1),(x0,Y1)]
        for i in range(parts):
            a=x1-(e+(2*k_+st)*i+k_);b.box(a-st-.55,a+.55,Y1+.55,y1+.55,zt-.16,zt+.0,'swh_conc','s')
    tiled(s,P,zt,roof_[1],'tile_grey',.55,'x' if roof_[0]=='gable' else None,em='swh_conc',strm='swh_conc',m=wm)
    if lv>=0:
        zr=zt+(D/2)*roof_[1];
        for f in ((.5,) if L<40 else (.2,.5,.8)):s.chimney(x0+L*f,(y0+Y1)/2-1.2,zt+D/2*roof_[1]*.6,zr+1.,wm,.9,.6)
# ------------------------------------------------------------------ 中7, 中8: stepped concrete-panel houses (seen: 中7)
def panel(s,num,lowside=1):
    """17 x 14 m: eastern third four storeys, the rest five; ribs, brown top storeys, recessed entrance; north front"""
    b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=bbox(ortho(s.fp));L=x1-x0;H=2.8;PM='sw_panel';BR='sw_brown';p=.35
    zs=lambda k:p+k*H;a=L*.36;c=L*.80  # seen from the north: low part, middle with the stair, end part
    def body(u0,u1,v0,v1,n,no,so,blank=''):
        """u from the east end westwards, v from north to south"""
        X0,X1,Yb,Yt=x1-u1,x1-u0,y1-v1,y1-v0
        rr=[(0,p,'sw_concd')]+[(zs(k),zs(k+1),PM if k<n-1 else BR) for k in range(n)];zt=zs(n)
        with b.at(X1,Yt,0,180):front(b,u1-u0,rr,no,lv,rng);ribs(u1-u0,n,no)
        with b.at(X0,Yb,0,0):front(b,u1-u0,rr,so,lv,rng);ribs(u1-u0,n,so)
        for (px,py,r,k_) in((X1,Yb,90,'e'),(X0,Yt,-90,'w')):
            if k_ in blank and lv<0:continue
            with b.at(px,py,0,r):
                D=v1-v0;o=[(D/2-.5,D/2+.5,zs(k)+1,zs(k)+2.2,W(c=2,ac=.3)) for k in range(n)] if k_ not in blank else []
                front(b,D,rr,o,lv,rng);ribs(D,n,o)
        parapet(b,R(X0,X1,Yb,Yt),zt,.45,BR,'sw_roofd',PM,.2);return zt
    def ribs(w,n,o):
        if lv<0:return
        for x in(.14,w-.14):b.box(x-.14,x+.14,-.22,0,0,zs(n)+.62,PM,'nb')
        if lv>0:
            for k in range(1,n):q(b,.28,w-.28,zs(k)-.02,zs(k)+.02,-.012,'sw_joint')
            # corrugated top storey: thin upright battens
            nx=int((w-.6)/.3)
            if lv>1:
                for i in range(nx):
                    x=.4+i*(w-.8)/max(1,nx-1);zz=zs(n-1)
                    seg=[(zz+.05,zz+H+.4)]
                    for u in o:
                        if u[0]-.1<x<u[1]+.1 and u[2]>zz:seg=[(zz+.05,u[2]-.12),(u[3]+.05,zz+H+.4)]
                    for g0,g1 in seg:q(b,x-.03,x+.03,g0,g1,-.014,'sw_brownd')
    D=y1-y0;w=lambda x,wd,z0,z1,**k:(x-wd/2,x+wd/2,z0,z1,W(f='sw_pvc',**k))
    A=[w(a*.72,1.7,zs(k)+.85,zs(k)+2.25,c=3,cage=1 if k in(0,1,3) else 0,ac=.8 if k==2 else 0) for k in range(4)]
    SA=[w(a*.5,1.8,zs(k)+.85,zs(k)+2.3,c=3,ac=.5) for k in range(4)]
    body(0,a,0,D,4,A,SA,'w')
    # middle: balcony column, stair, two window columns
    m=c-a;M=[w(m*.09,.9,zs(4)+.95,zs(4)+2.2,c=1),w(m*.165,1.5,zs(3)+.95,zs(3)+2.25,c=2)]
    M+=[w(m*.40,1.0,zs(k)+.6,zs(k)+1.9,c=2) for k in(1,2,3)]+[w(m*.72,.85,zs(k)+.95,zs(k)+2.2,c=2,cage=0) for k in range(5)]+[w(m*.86,.55,zs(k)+.95,zs(k)+2.2,c=1) for k in range(5)]+[(m*.31,m*.49,.02,2.3,W(k='door',f='sw_dark',sill=None))]
    M+=[w(m*.165,1.7,zs(k)+.8,zs(k)+2.25,c=3,cage=1) for k in(0,1)]
    # door opening crosses the plinth row: one common first row
    X0,X1=x1-c,x1-a;zt=zs(5)
    rr=[(0,zs(1),PM)]+[(zs(k),zs(k+1),PM if k<4 else BR) for k in range(1,5)]
    with b.at(X1,y1,0,180):
        front(b,m,rr,M,lv,rng);ribs(m,5,M)
        # one glazed loggia with a brown parapet on the third floor, caged windows below it (seen)
        zb=zs(2)-.1;xa,xb=.32,m*.30;b.box(xa,xb,-1.05,0,zb,zb+1.15,BR,'n');b.box(xa-.06,xb+.06,-1.12,0,zs(3)-.05,zs(3)+.05,'sw_plate','n');za=zb+1.15;zc=zs(3)-.05
        q(b,xa,xb,za,zc,-1.05,'sw_pvc');nx=5
        for i in range(nx):u=(xb-xa-.06)/nx;q(b,xa+.06+u*i,xa+u*(i+1),za+.06,zc-.06,-1.08,'glass_c' if i in(0,4) else 'glass_b')
        for x,sg in((xa,-1),(xb,1)):f=[(x,-1.05,za),(x,0,za),(x,0,zc),(x,-1.05,zc)];b.face(f if sg>0 else f[::-1],'sw_pvc');f=[(x+sg*.03,-.98,za+.07),(x+sg*.03,-.07,za+.07),(x+sg*.03,-.07,zc-.07),(x+sg*.03,-.98,zc-.07)];b.face(f if sg>0 else f[::-1],'glass_b')
        b.box(m*.27,m*.53,-1.0,-.0,2.45,2.62,'swh_conc','n');b.box(m*.31,m*.49,-1.3,0,0,.12,'swh_conc','nb')
    SM=[w(m*f,1.7,zs(k)+.85,zs(k)+2.3,c=3,ac=.4) for k in range(5) for f in(.25,.75)]
    with b.at(X0,y0,0,0):
        front(b,m,rr,SM,lv,rng);ribs(m,5,[])
    parapet(b,R(X0,X1,y0,y1),zt,.45,BR,'sw_roofd',PM,.2)
    with b.at(X1,y0,0,90):q(b,0,D,zs(4),zt+.45,0,BR)
    E_=[w((L-c)*.5,1.5,zs(k)+.85,zs(k)+2.25,c=3,ac=.8 if k in(0,2) else 0,cage=0) for k in range(5)]
    body(c,L,.6,D-.6,5,E_,[w((L-c)*.5,1.5,zs(k)+.85,zs(k)+2.25,c=3,ac=.4) for k in range(5)],'e')
    with b.at(X0,y1-.6,0,-90):pass
    # cheeks between the middle and the set-back end part
    for (px,py,r) in((X0,y1,-90),(X0,y0+.6,-90)):
        with b.at(px,py,0,r):front(b,.6,[(0,zt+.45,PM)],[],lv,rng)
    with b.at(x1,y1,0,180):plate(b,a*.30,zs(2)-.35,'中楼',num,lv)
    if lv>=0:heater(b,x1-c+2,y0+5,zt,lv);b.box(x1-c+m*.5,x1-c+m*.5+2.6,y1-5,y1-2.4,zt,zt+2.2,PM,'b');vents(b,zt,[(x1-c+1.2,y1-2)],lv)
    if lv>=0:   # light well seen from above
        b.box(x1-c+m*.25,x1-c+m*.25+2,y0+6,y0+9,zt,zt+.6,PM,'b')
# ------------------------------------------------------------------ 西45-47: brick point blocks, T-shaped roof
def point(s,num):
    b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=bbox(ortho(s.fp));H=2.8;n=5;ym=y0+(y1-y0)*.52;i=1.9;zs=lambda k:PL+k*H;zt=zs(n);wm='redbrick'
    P=[(x0+i,y0),(x1-i,y0),(x1-i,ym),(x1,ym),(x1,y1),(x0,y1),(x0,ym),(x0+i,ym)];rows=[(0,PL,'swh_conc')]+[(zs(k),zs(k+1),wm) for k in range(n)]
    for a,c,L in edges(P):
        with edge(b,a,c):
            o=[]
            if L>3:
                north=c[0]<a[0]-1;nb=4 if north else 3 if L>9 else 1
                for j in range(nb):
                    if not north and L>9 and j!=1:continue
                    x=L*(j+.5)/nb;w=1.5 if not north or j in(0,3) else 1.
                    for k in range(n):o.append((x-w/2,x+w/2,zs(k)+.95,zs(k)+2.35,W(c=2,cage=1 if k==0 and rng.random()<.8 or rng.random()<.15 else 0,ac=.4,lint='swh_conc')))
            front(b,L,rows,o,lv,rng)
            if L>9 and c[0]>a[0]:
                for x in(L*.19,L*.81):balcony(b,x,3.,n,H,lv,rng)
            if c[0]<a[0]-1 and lv>=0:
                b.box(L/2-1.3,L/2+1.3,-1.3,0,2.3,2.45,'swh_conc','n');b.box(L/2-.75,L/2+.75,-.05,0,.1,2.2,'sw_gdoor','n')
            if c[0]<a[0]-1:plate(b,1.6,zs(2)-.2,'西区',num,lv)
    flat(b,P,zt,over=.3);z=zt+.08;xc,yc=(x0+x1)/2,(y0+y1)/2;vents(b,z,[(xc-2.8,yc),(xc+2.8,yc),(xc,yc-1.4)],lv)
    if lv>=0:b.box(xc-.6,xc+.6,yc+1,yc+2.2,z,z+1.,'swh_conc','b')
# ------------------------------------------------------------------ 清华附小: grey brick, cream bands, dark green windows (seen: fuxiao_web1-4)
FH,FB=3.6,.85
SW=W(f='swh_green',c=2,t=.5,sill='swh_cream')
def fxrows(n,z0=0,top_=1.0):
    r=[]
    for k in range(n):r+=[(z0+k*FH-(0 if k else 0),z0+(k+1)*FH-FB+.0,'greybrick'),(z0+(k+1)*FH-FB,z0+(k+1)*FH,'swh_cream')]
    r[-1]=(r[-1][0],z0+n*FH+top_-.15,'swh_cream');return r
def band(b,P,n,lv,z0=0,top_=1.0):
    """bands stand 4 cm proud"""
    if lv<1:return
def fxwalls(s,P,n,win=lambda i,L:1,skip=(),z0=0,top_=1.0,ww=1.5,wh=1.75):
    b,lv,rng=s.b,s.lv,s.rng;rr=fxrows(n,z0,top_)
    for i,(a,c,L) in enumerate(edges(P)):
        if i in skip:continue
        with edge(b,a,c):
            o=[];m=win(i,L)
            for j in range(m):
                x=L*(j+.5)/m;w=min(ww,L/m-.7)
                if w<.5:continue
                for k in range(n):o.append((x-w/2,x+w/2,z0+k*FH+.85,z0+k*FH+.85+wh,SW))
            front(b,L,rr,o,lv,rng)
def fxroof(b,P,n,m='sw_roofl',z0=0,top_=1.0):
    z=z0+n*FH;b.fill([(x,y,z) for x,y in P],m);b.sweep(P,[(0,z+top_-.15),(.06,z+top_-.15),(.06,z+top_),(-.28,z+top_),(-.28,z)],'swh_cream',True)
def rail(b,L,z,h=.95,m='sw_bar',lv=1,x0=0,y=0,n=None):
    """bar rail along x at depth y, seen from both sides"""
    if lv<0:return
    if lv==0:b.box(x0,L,y-.015,y+.015,z+h-.05,z+h,m,'we');return
    b.box(x0,L,y-.02,y+.02,z+h-.05,z+h,m,'we');b.box(x0,L,y-.015,y+.015,z+.1,z+.14,m,'we');s_=.13 if lv>1 else .3;k=max(1,int((L-x0)/s_))
    for i in range(k+1):
        x=x0+(L-x0)*i/k
        if lv>1:b.box(x-.009,x+.009,y-.009,y+.009,z+.14,z+h-.05,m,'bt')
        else:
            T=((x-.011,y-.006),(x+.011,y-.006),(x,y+.011))   # three-sided bar, closed all round
            for p,r in zip(T,T[1:]+T[:1]):b.face([(*p,z+.14),(*r,z+.14),(*r,z+h-.05),(*p,z+h-.05)],m)
def zhixing(s):
    """知行楼: hexagonal classrooms in a saw-tooth row, three open galleries on blue columns towards the court; two-storey pair of hexagons at the east end"""
    b,lv,rng=s.b,s.lv,s.rng;W_=[tuple(p) for p in BLD[s.id]['outer'][0][:-1]];T=lambda p:loc(s,*p)
    E_=[(-129.94,-928.91),(-129.16,-934.22),(-124.69,-936.97),(-120.52,-934.42),(-117.37,-936.07),(-111.99,-933.59),(-112.53,-928.51),(-118.05,-925.6),(-120.34,-926.51),(-122.86,-925.3),(-122.9,-920.5),(-129.0,-920.8)]
    P2=[T(p) for p in E_];P2=P2 if area(P2)>0 else P2[::-1]
    n=3;gy=2.7
    # main body: gallery edge pushed in by 2.7 m
    main=[p for p in W_ if p not in [tuple(e) for e in E_[1:9]]]
    P=[T(p) for p in main];A,C=T((-154.97,-931.01)),T((-129.94,-928.91));dx,dy=C[0]-A[0],C[1]-A[1];l=math.hypot(dx,dy);nx,ny=-dy/l,dx/l
    if ny<0:nx,ny=-nx,-ny
    a2,c2=(A[0]+nx*gy,A[1]+ny*gy),(C[0]+nx*gy,C[1]+ny*gy)
    Q=[]
    for p in P:
        if math.dist(p,A)<.05:Q+=[A,a2]
        elif math.dist(p,C)<.05:Q+=[c2,C]
        else:Q.append(p)
    if area(Q)<0:Q=Q[::-1]
    gal=next(i for i,(p,r,_) in enumerate(edges(Q)) if {round(p[0],2),round(r[0],2)}=={round(a2[0],2),round(c2[0],2)})
    side=[i for i,(p,r,_) in enumerate(edges(Q)) if (math.dist(p,A)<.01 and math.dist(r,a2)<.01) or (math.dist(p,c2)<.01 and math.dist(r,C)<.01)]
    fxwalls(s,Q,n,lambda i,L:1 if L<6.2 else round(L/3.3),[gal]+side);
    for i in side:
        p_,r_,L_=edges(Q)[i]
        with edge(b,p_,r_):front(b,L_,fxrows(n,0,.15),[],lv,rng)
    full=P if area(P)>0 else P[::-1];fxroof(b,full,n)
    with edge(b,a2,c2):
        rr=[(k*FH,k*FH+FH,'sw_yel') for k in range(n)];o=[]
        nb=6
        for j in range(nb):
            x0=l*j/nb
            for k in range(n):o+=[(x0+.5,x0+1.45,k*FH+.02,k*FH+2.3,W(k='door',c=1,f='sw_wood',sill=None)),(x0+1.8,x0+l/nb-.3,k*FH+.95,k*FH+2.5,W(f='swh_green',c=3))]
        front(b,l,rr,o,lv,rng)
        for k in range(1,n+1):
            z=k*FH;zt=z+(1.0-.15 if k==n else 0)
            b.box(0,l,-gy,-gy+.18,z-FB,zt,'swh_cream','tb' if k==n else 'b')if k==n else b.box(0,l,-gy,-gy+.18,z-FB+.25,z+.12,'swh_cream','b')
            zb=z-FB if k==n else z-FB+.25
            b.face([(0,0,zb),(l,0,zb),(l,-gy,zb),(0,-gy,zb)],'swh_cream')
            if k<n:top(b,0,l,-gy+.18,0,z,'sw_roofl');b.push(Matrix.Translation((0,-gy+.09,0)));rail(b,l,z+.12,.95,'sw_bar',lv);b.pop()
        nc=6
        for i in range(nc):
            x=l*(i+.55)/nc
            for d in((-.55,.55) if i%2 else (0,)):
                for k in range(n):b.cyl(.17,k*FH+(0 if k else 0),(k+1)*FH-(FB if k==n-1 else FB-.25),'swh_blue',x+d,-gy+.45,12 if lv>0 else 6,False)
        top(b,0,l,-gy,0,.16,'granite');q(b,0,l,0,.16,-gy,'granite')
    # east hexagons, two storeys, corner windows
    def wn(i,L):
        p,r=P2[i],P2[(i+1)%len(P2)];mx,my=(p[0]+r[0])/2,(p[1]+r[1])/2
        return 0 if mx<c2[0]+1.5 and my>C[1]+2 else 1 if L<6.2 else 2
    fxwalls(s,P2,2,wn,ww=2.6,wh=1.75);fxroof(b,P2,2,'sw_sage')
    # white portal frames beside both ends
    x,y=T((-134.2,-933.8));px,py=T((-158,-939.3))
    for u,v,wd in((px,py,6.4),):
        with b.at(u,v,0,0):
            for e in(-wd/2,-.6,wd/2-.5):b.box(e,e+.5,0,.5,0,3.0,'sw_wht','b')
            b.box(-wd/2-.6,wd/2+.6,-.25,.75,3.0,3.5,'sw_wht','')
    u,v=T((-110.6,-937.2))
    with b.at(u,v,0,0):
        for e in(0,3.4):b.box(e,e+.55,0,.55,0,6.6,'sw_wht','b')
        b.box(-.5,4.45,-.2,.75,6.6,7.2,'sw_wht','')
def xiuyuan(s):
    """修远楼: three storeys, green steel-and-glass gable with the round clock over the middle, raised brick terrace with outside stairs at the east"""
    b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=bbox(s.fp);T=lambda x,y:loc(s,x,y);n=3;zt=n*FH
    P=ortho(s.fp,1.6);xt=T(-177.5,-960)[0];x0,x1,y0,y1=bbox(P);M=[(x0,y0),(xt,y0),(xt,y1),(x0,y1)]
    def cnt(i,L):return round(L/3.1)
    fxwalls(s,M,n,lambda i,L:round(L/3.2) if i in(0,2) else 5 if i==3 else 0,ww=1.9)
    # white full-height piers at the corners (seen at the east end)
    for y in(y0+.02,y1-1.42):b.box(xt-.3,xt+.35,y-.35 if y<0 else y,y+1.4 if y<0 else y+1.75,0,zt+1.25,'sw_wht','b')
    fxroof(b,M,n)
    # gabled green roof, ridge E-W, sat x -207..-174, y -957.5..-970.5
    ya,yc,yb=y0+6.1,y0+13.6,y0+19.2;zr=zt+4.6;ze=zt+1.15;xa,xb=x0+1.2,xt+3.4;G='sw_cyan'
    def pl(p,r,up,xb):   # sloped glazed plane with green ribs
        (yy0,z0),(yy1,z1)=p,r;b.face([(xa,yy0,z0),(xb,yy0,z0),(xb,yy1,z1),(xa,yy1,z1)] if up else [(xb,yy0,z0),(xa,yy0,z0),(xa,yy1,z1),(xb,yy1,z1)],G);
        b.face([(xb,yy0,z0-.12),(xa,yy0,z0-.12),(xa,yy1,z1-.12),(xb,yy1,z1-.12)] if up else [(xa,yy0,z0-.12),(xb,yy0,z0-.12),(xb,yy1,z1-.12),(xa,yy1,z1-.12)],'sw_cyan')
        f=[(xa,yy0,z0-.12),(xb,yy0,z0-.12),(xb,yy0,z0),(xa,yy0,z0)];b.face(f if up else f[::-1],'sw_cyand')
        f=[(xb,yy1,z1-.12),(xa,yy1,z1-.12),(xa,yy1,z1),(xb,yy1,z1)];b.face(f if up else f[::-1],'sw_cyand')
        for x,sg in((xb,1),(xa,-1)):f=[(x,yy0,z0-.12),(x,yy1,z1-.12),(x,yy1,z1),(x,yy0,z0)];b.face(f if (sg>0)==up else f[::-1],'sw_cyand')
        if lv<0:return
        for i in range(12 if lv<1 else 18):
            x=xa+(xb-xa)*i/(11 if lv<1 else 17);t=.05;b.push(Matrix());
            for dz,fl in((.02,up),(-.2,not up)):
                f=[(x-t,yy0,z0+dz),(x+t,yy0,z0+dz),(x+t,yy1,z1+dz),(x-t,yy1,z1+dz)];b.face(f if fl else f[::-1],'sw_cyand')
            f=[(x+t,yy0,z0-.2),(x+t,yy0,z0+.02),(x+t,yy1,z1+.02),(x+t,yy1,z1-.2)];b.face(f if not up else f[::-1],'sw_cyand');f=[(x-t,yy0,z0-.2),(x-t,yy0,z0+.02),(x-t,yy1,z1+.02),(x-t,yy1,z1-.2)];b.face(f if up else f[::-1],'sw_cyand');b.pop()
        for u in(0,.25,.5,.75,1):b.tube((xa,yy0+(yy1-yy0)*u,z0+(z1-z0)*u),(xb,yy0+(yy1-yy0)*u,z0+(z1-z0)*u),.07,'sw_cyand',5)
    pl((ya,ze),(yc,zr),True,xt+4.6);pl((yb,ze),(yc,zr),False,xt-2)   # the south slope reaches out over the terrace, one sees its underside from the north-east
    for x,r in((xt-2.2,90),(x0+1.5,-90)):
        with b.at(x,yc,0,r):
            u0,u1=(ya-yc,yb-yc) if r>0 else (yc-yb,yc-ya);b.face([(u0,0,zt),(u1,0,zt),(u1,0,ze-.15),(0,0,zr-.15),(u0,0,ze-.15)],'sw_wht')
    for (px,py,r_) in((x0+1.5,ya+.3,0),(xt-2.2,yb-.3,180)):
        with b.at(px,py,0,r_):q(b,0,xt-3.7-x0,zt,ze+.02,0,'sw_wht')
    # round clock hung under the overhanging end, facing the path in the north
    with b.at(xt+1.6,yc-.55,zr-1.75,180):
        b.push(Matrix.Rotation(math.radians(90),4,'X'));b.lathe([(0,-.12),(1.12,-.12),(1.12,.12),(1.0,.12)],'sw_dark',24);b.fill([(1.0*math.cos(t*math.pi/12),1.0*math.sin(t*math.pi/12),.1) for t in range(24)],'sw_pvc')
        for t in range(12):b.push(Matrix.Rotation(t*math.pi/6,4,'Z'));b.face([(-.035,.74,.115),(.035,.74,.115),(.035,.93,.115),(-.035,.93,.115)],'ink');b.pop()
        for a,L,w in((-60,.5,.05),(-300,.72,.035)):b.push(Matrix.Rotation(math.radians(a),4,'Z'));b.face([(-w,-.1,.12),(w,-.1,.12),(w,L,.12),(-w,L,.12)],'ink');b.pop()
        b.pop()
        for e in(-.7,.7):b.tube((e,.1,.8),(e,.1,1.6),.05,'sw_cyand',6)
    if lv>=0:
        for x in(xt+.9,xt+4.2):
            b.box(x-.1,x+.1,yc-.5,yc-.3,4.6,zr-.45,'sw_cyand','bt');b.box(x-.1,x+.1,ya+.4,ya+.6,4.6,ze+.1,'sw_cyand','bt')
        with b.at(xt,0,0,90):   # small square holes in the brick of the east wall
            for u,z in((yc+2.2,8.6),(yc+3.4,7.6),(yc+4.6,8.6),(yc+3.4,9.2),(yc+5.4,7.4)):b.box(u-.22,u+.22,-.03,0,z-.22,z+.22,'sw_dark','n')
    # terrace, one and a half storeys
    X=[p for p in P if p[0]>xt+.5];yt0=min(p[1] for p in X);yt1=max(p[1] for p in X);tz=4.6;TP=R(xt,x1,yt0,yt1)
    for a,c,L in edges(TP)[:3]:
        with edge(b,a,c):
            front(b,L,[(0,tz-.55,'greybrick'),(tz-.55,tz-.3,'swh_cream'),(tz-.3,tz+.25,'greybrick')],[(L*(j+.5)/4-.8,L*(j+.5)/4+.8,1.2,2.9,SW) for j in range(4)] if L>18 else [],lv,rng)
            rail(b,L-.2,tz+.33,.75,'sw_bar',lv,.2,.15)
    b.fill([(x,y,tz) for x,y in TP],'paving');b.sweep(TP,[(0,tz+.23),(.08,tz+.25),(.08,tz+.35),(-.35,tz+.35),(-.35,tz)],'swh_cream')
    # outside stair along the north side of the terrace, climbing east -> west (photo web2)
    ns=28;r=tz/ns;t=.3;w=2.6;xs=x1+1.0
    for i in range(ns):
        xx=xs-i*t;b.box(xx-t,xx,yt1+.02,yt1+w,0,r*(i+1),'granite','bsw')
    xe=xs-ns*t;b.box(xe-2.2,xe,yt1+.02,yt1+w,0,tz,'greybrick','bs');top(b,xe-2.2,xe,yt1+.02,yt1+w,tz,'granite')
    f=[(xs,yt1+w+.3,0),(xe-2.2,yt1+w+.3,0),(xe-2.2,yt1+w+.3,tz+.9),(xe,yt1+w+.3,tz+.9),(xs,yt1+w+.3,.9)];b.face(f,'greybrick');b.face([(x,yt1+w,z) for x,y,z in f][::-1],'greybrick')
    b.face([(xs,yt1+w,.9),(xs,yt1+w+.3,.9),(xe,yt1+w+.3,tz+.9),(xe,yt1+w,tz+.9)],'swh_cream');b.face([(xe,yt1+w,tz+.9),(xe,yt1+w+.3,tz+.9),(xe-2.2,yt1+w+.3,tz+.9),(xe-2.2,yt1+w,tz+.9)],'swh_cream')
    yq=yt1+w+.36;b.face([(xs,yq,.55),(xe,yq,tz+.55),(xe,yq,tz+.92),(xs,yq,.92)],'swh_cream');b.face([(xe,yq,tz+.55),(xe-2.2,yq,tz+.55),(xe-2.2,yq,tz+.92),(xe,yq,tz+.92)][::1],'swh_cream')
    for p_,r_ in(((xs,.92),(xe,tz+.92)),((xe,tz+.92),(xe-2.2,tz+.92))):b.face([(p_[0],yq,p_[1]),(r_[0],yq,r_[1]),(r_[0],yq-.36,r_[1]),(p_[0],yq-.36,p_[1])][::1],'swh_cream')
    b.box(xs-.02,xs,yt1+w,yt1+w+.3,0,.9,'greybrick','bt');b.box(xe-2.22,xe-2.2,yt1+w,yt1+w+.3,0,tz+.9,'greybrick','bt')
    if lv>=0:
        for xx in(-3,4,11):s.ac(xx-8,y0+2.6,zt,1)
        vents(b,zt,[(x0+5,y1-2.5),(x0+12,y1-2.6),(x0+21,y1-2.5)],lv)
def qicheng(s):
    """启程楼 (grades 1-2): a stepped row of gables, ridges N-S, red roofs (satellite; gable shadows on the ground)"""
    b,lv,rng=s.b,s.lv,s.rng;T=lambda x,y:loc(s,x,y);n=2;H=3.3;zt=2*H+.2
    U=[(-172.6,-163.6,-995.2,-983.2),(-163.6,-154.8,-995.4,-982.9),(-154.8,-146.2,-995.0,-980.7),(-146.2,-138.5,-990.7,-977.2),(-138.5,-130.0,-987.4,-974.5),(-130.0,-121.4,-983.6,-972.3)]
    V=[]
    for a,c,ys,yn in U:u0,v0=T(a,ys);u1,v1=T(c,yn);V.append([u0,u1,v0,v1])
    V=[[v[0] if i==0 else (V[i-1][1]+v[0])/2,v[1] if i==len(V)-1 else (V[i+1][0]+v[1])/2,v[2],v[3]] for i,v in enumerate(V)]
    for i,(u0,u1,v0,v1) in enumerate(V):
        L=u1-u0;h=2.7+(.25 if i%2 else 0);rr=[(0,H-.55,'greybrick'),(H-.55,H,'swh_cream'),(H,zt-.35,'greybrick'),(zt-.35,zt,'swh_cream')]
        for north in(0,1):
            with b.at(*((u1,v1,0,180) if north else (u0,v0,0,0))):
                o=[(L*f-.8,L*f+.8,k*H+.85,k*H+.85+1.6,SW) for k in range(2) for f in((.27,.73) if L<9.5 else (.2,.5,.8))]
                if north and i==2:o=[o_ for o_ in o if o_[2]>2 or o_[0]>L*.5]+[(L*.2,L*.2+1.9,.02,2.5,W(k='door',f='swh_green',sill=None))]
                front(b,L,rr,o,lv,rng)
                if lv>=0:   # round window in the gable
                    b.fill([(L/2+.62*math.cos(t*math.pi/8),-.03,zt+h*.36+.62*math.sin(t*math.pi/8)) for t in range(16)],'swh_green');b.fill([(L/2+.5*math.cos(t*math.pi/8),-.06,zt+h*.36+.5*math.sin(t*math.pi/8)) for t in range(16)],'glass_b')
        simple(b,u0+.01,u1-.01,v0,v1,zt,h,'tile_red',.02,'y','swh_cream','sw_redd')
        for sg,e,j in((-1,u0,i-1),(1,u1,i+1)):
            o_=V[j] if 0<=j<len(V) else None;sp=[(v0,v1)] if not o_ else [(min(v0,o_[2]),o_[2])]*(v0<o_[2]-.05)+[(o_[3],v1)]*(v1>o_[3]+.05)
            for p,r in sp:
                if r-p<.05:continue
                with b.at(e,(p if sg>0 else r),0,90*sg):front(b,r-p,rr,[(( r-p)/2-.7,(r-p)/2+.7,k*H+.9,k*H+2.4,SW) for k in range(2)] if r-p>3.5 else [],lv,rng)
    # low porch with a red canopy on the south
    u,v=T(-150,-995.6);b.box(u-3,u+3,v-2.4,v,2.7,2.9,'swh_red','n')
    for e in(-2.7,2.7):b.cyl(.12,0,2.7,'swh_blue',u+e,v-2.1,10,False)
def huayun(s):
    P=ortho(s.fp,.9);b=s.b;n=3
    fxwalls(s,P,n,lambda i,L:0 if L<3 else max(1,round(L/3.4)),ww=1.9);fxroof(b,P,n)
    x0,x1,y0,y1=bbox(P);vents(b,n*FH,[(x0+9,y1-1.6),(x0+15,y1-1.7),(x0+26,y1-1.6),(x1-3,y1-1.6)],s.lv)
def boya(s):
    P=ortho(s.fp,.9);b=s.b;n=2;x0,x1,y0,y1=bbox(P)
    fxwalls(s,P,n,lambda i,L:0 if L<3 else max(1,round(L/3.3)),ww=1.8);fxroof(b,P,n,'sw_roofd')
    if s.lv>=0:
        for i in range(6):x=x0+4.4+i*4.;b.box(x-.12,x+.12,y1-2.6,y1-.3,n*FH,n*FH+.55,'swh_cream','b')
def walkway(s):
    """two-level covered link between 华韵楼, 丁香书苑 and 博雅楼; red slats over its south end (satellite)"""
    b,lv=s.b,s.lv;T=lambda x,y:loc(s,x,y);A=T(-93.0,-932.3);C=T(-86.9,-998.0);l=math.dist(A,C);w=3.6;r=math.degrees(math.atan2(C[1]-A[1],C[0]-A[0]))
    with b.at(A[0],A[1],0,r):
        for z,h in((FH,.75),(2*FH,.55)):
            b.box(0,l,-w/2,w/2,z-h+.12,z+.12,'swh_cream','')
        for sd in(-1,1):
            nb=round(l/4.4)
            for i in range(nb+1):
                x=.25+(l-.5)*i/nb
                for z0,z1 in((0,FH-.63),(FH+.12,2*FH-.43)):b.box(x-.17,x+.17,sd*(w/2-.2)-.17,sd*(w/2-.2)+.17,z0,z1,'sw_wht','bt')
            rail(b,l-.4,FH+.12,1.,'sw_bar',lv if lv<2 else 1,.4,sd*(w/2-.08))
    if lv>=0:
        x0,y0=T(-93.3,-998.2);
        for i in range(9):b.box(x0+.4+i*1.25,x0+.65+i*1.25,y0-.4,y0+8.6,2*FH+.75,2*FH+1.0,'swh_red','')
        for yy in(y0+.2,y0+7.8):b.box(x0,x0+11,yy-.12,yy+.12,2*FH+.5,2*FH+.75,'swh_cream','')
        for xx in(x0+.3,x0+10.7):
            for yy in(y0+.2,y0+7.8):b.box(xx-.16,xx+.16,yy-.16,yy+.16,0,2*FH+.5,'sw_wht','bt')
def pergola(s):
    """七叶树大道: flat cream slab walk on portal frames"""
    b=s.b;P=ortho(s.fp,.6);b.fill([(x,y,3.3) for x,y in s.fp],'swh_cream');under(b,s.fp,2.95,'swh_cream');b.sweep(s.fp,[(0,2.95),(0,3.3)],'swh_cream',True)
    for a,c,L in edges(s.fp):
        k=max(1,round(L/4)) if L>2 else 0
        for i in range(k):
            t=(i+.5)/k;d=((c[0]-a[0])/L,(c[1]-a[1])/L);x,y=a[0]+(c[0]-a[0])*t-d[1]*.35,a[1]+(c[1]-a[1])*t+d[0]*.35;b.box(x-.2,x+.2,y-.2,y+.2,0,2.95,'swh_cream','bt')
def drum(s):
    """鸣鼓亭: small square pavilion"""
    b,lv=s.b,s.lv;x0,x1,y0,y1=bbox(s.fp);b.box(x0,x1,y0,y1,0,.45,'granite','b')
    for x in(x0+.55,x1-.55):
        for y in(y0+.55,y1-.55):b.lathe([(.2,.45),(.2,.62),(.14,.66),(.14,3.2)],'redcol' if lv>-9 else 'redcol',10 if lv>0 else 6,x,y)
    b.box(x0+.35,x1-.35,y0+.35,y1-.35,2.85,3.2,'paint_green','t');s.P['tile_grey']=[Pitch(R(x0+.4,x1-.4,y0+.4,y1-.4),3.35,.62,None,.8)]
    under(b,R(x0-.4,x1+.4,y0-.4,y1+.4),3.2,'redwood');b.sweep(R(x0-.4,x1+.4,y0-.4,y1+.4),[(0,3.2),(0,3.36)],'redwood',True)
    if lv>0:b.lathe([(.55,.95),(.72,1.25),(.72,1.65),(.55,1.95)],'redpaint',16,0,0);b.lathe([(.55,1.95),(0,1.96)],'swh_cream',16,0,0);[b.box(e-.05,e+.05,-.05,.05,.45,1.1,'redwood','bt') for e in(-.6,.6)]
def shed_room(s,h=3.4,wall='greybrick',tile='sw_roofl',k=.32):
    b=s.b;x0,x1,y0,y1=bbox(ortho(s.fp));L,D=x1-x0,y1-y0
    for (px,py,r,l) in((x0,y0,0,L),(x1,y0,90,D),(x1,y1,180,L),(x0,y1,-90,D)):
        with b.at(px,py,0,r):
            m=max(1,round(l/3.6));o=[(l*(j+.5)/m-.7,l*(j+.5)/m+.7,1.,2.5,W(f='swh_green',c=2)) for j in range(m) if not(r==0 and j==m//2)]
            if r==0:o.append((l*(m//2+.5)/m-.75,l*(m//2+.5)/m+.75,.02,2.3,W(k='door',f='swh_green',sill=None)))
            front(b,l,[(0,h,wall)],o,s.lv,s.rng)
    simple(b,x0,x1,y0,y1,h,D/2*k,tile,.45,'x' if L>=D else 'x',wall)
def fushou(s):
    """福寿之园: U-shaped single-storey courtyard range open to the south, pale grey roof (satellite)"""
    s.mass(ortho(s.fp,1.),[3.9],'greybrick',style(bay=3.3,w=1.6,h=2.,sill=.75,cols=3,rows=2,fr='redwood',lint='swh_cream',sm='granite'),('hip',.55,'roof_pale',.7,None,'sw_reddoor'),[('s',loc(s,-154,-791)[0],'canopy',1.8,2.5,loc(s,-154,-791)[1])],pl=.35,str_=() )
# ------------------------------------------------------------------ canteens and service buildings
def metal(b,t,x,y,z,h,m='sw_pvc',sp=1.3):
    if LV>=0:text(b,t,x,y,z,h,m,HEI,.05,sp)
def yuyuan(s):
    """寓园: hall under five barrel vaults (satellite), front to the north: tan render, arched light over a canted glass porch, wide steps"""
    b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=bbox(ortho(s.fp));xm=x0+19.6;T_='swh_tan';fl=1.05;zw=5.55;n=5;p=(y1-y0)/n
    N=[(0,fl,T_),(fl,4.95,T_),(4.95,zw+.55,'sw_wht')]
    def side(px,py,r,L,xs,w=2.,skip=None):
        with b.at(px,py,0,r):
            o=[(x-w/2,x+w/2,fl+.75,4.65,W(c=2,t=.95,f='sw_dark',sill='swh_conc')) for x in xs];front(b,L,N,o,lv,rng)
            if lv>=0:
                for x in xs:
                    for e in(-1,1):b.box(x+e*(w/2+.32)-.2,x+e*(w/2+.32)+.2,-.1,0,0,4.95,T_,'b' if min(x,L-x)<w/2+.55 else 'nb')
                b.box(0,L,-.12,0,4.92,5.05,'swh_conc','n')
    side(xm,y1,180,xm-x0,[9.2,12.4,15.6,18.2],1.9);side(x0,y0,0,xm-x0,[2.4,5.6,8.8,12,15.2,18.2]);side(x0,y1,-90,y1-y0,[p*(i+.5) for i in range(n)],3.2)
    # vaults, axis E-W
    seg=10 if lv>0 else 6;rz=1.75;ze=zw+.55;over=.5
    for i in range(n):
        ya,yb=y0+p*i,y0+p*(i+1);yc=(ya+yb)/2;R_=(p*p/4+rz*rz)/(2*rz);A=math.asin(p/2/R_);pts=[(yc+R_*math.sin(-A+2*A*k/seg),ze+rz-R_+R_*math.cos(-A+2*A*k/seg)) for k in range(seg+1)]
        for (u,zu),(v,zv) in zip(pts,pts[1:]):
            b.face([(x0-over,u,zu+.1),(xm+over,u,zu+.1),(xm+over,v,zv+.1),(x0-over,v,zv+.1)],'sw_vault')
            if lv>=0:
                for xx in(xm,x0-over):b.face([(xx,v,zv-.12),(xx+over,v,zv-.12),(xx+over,u,zu-.12),(xx,u,zu-.12)],'sw_dark')
                b.face([(xm+over,u,zu-.12),(xm+over,v,zv-.12),(xm+over,v,zv+.1),(xm+over,u,zu+.1)],'sw_dark');b.face([(x0-over,v,zv-.12),(x0-over,u,zu-.12),(x0-over,u,zu+.1),(x0-over,v,zv+.1)],'sw_dark')
        for x,sg in((xm,1),(x0,-1)):
            f=[(x,u,z) for u,z in pts];b.fill(f[::-1] if sg>0 else f,'sw_wht')
    b.box(x0-over,xm+over,y1,y1+.45,ze-.12,ze+.12,'sw_dark','s');b.box(x0-over,xm+over,y0-.45,y0,ze-.12,ze+.12,'sw_dark','n')
    # lower kitchen range in the east, flat, crowded with silver ducts
    zk=4.0;KP=R(xm,x1,y0,y1);rows=[(0,.5,'swh_conc'),(.5,zk,T_)]
    for (px,py,r,L) in((x1,y1,180,x1-xm),(xm,y0,0,x1-xm),(x1,y0,90,y1-y0)):
        with b.at(px,py,0,r):front(b,L,rows,[(x-.8,x+.8,1.7,3.1,W(c=2,f='sw_dark')) for x in [L*(j+.5)/max(1,round(L/4.6)) for j in range(max(1,round(L/4.6)))]],lv,rng)
    flat(b,KP,zk,'sw_roofl',.35,.12,'sw_dark')
    with b.at(xm,y0,0,90):q(b,0,y1-y0,zk,zw+.55,0,'sw_wht')
    if lv>=0:
        for i,(x,y,L) in enumerate(((xm+3,y1-3,7),(xm+9,y1-6,9),(xm+15,y1-4,6),(xm+5,y0+14,9),(xm+12,y0+10,8),(xm+16,y0+18,5))):
            b.box(x-L*.3,x+L*.3,y-.35,y+.35,zk+.7,zk+1.4,'steel','');b.lathe([(.45,zk+.05),(.45,zk+2.1),(.6,zk+2.3),(0,zk+2.5)],'steel',12 if lv>0 else 8,x+L*.3+.5,y)
            if lv>0:
                for e in(-.25,.25):b.box(x+L*e-.05,x+L*e+.05,y-.3,y+.3,zk+.04,zk+.7,'pipe','bt')
        for y in(y1-9,y1-14):s.ac(xm+6,y,zk+.1,3)
    # porch: arched window over a canted glass box, five-sided steps
    with b.at(xm-3.6,y1,0,180):
        out=arch(-1.6,1.6,fl+2.5,fl+3.0,14 if lv>0 else 8);b.push(Matrix.Translation((0,-.2,0)));b.fill([(x,0,z) for x,z in out],'glass')
        for i in range(2,len(out)-1):
            a,c=out[i],out[i+1];k=1.12;f=lambda p,kk:(p[0]*kk,(p[1]-fl-3)*kk+fl+3)
            A_,C_=f(a,k),f(c,k);b.face([(c[0],-.12,c[1]),(C_[0],-.12,C_[1]),(A_[0],-.12,A_[1]),(a[0],-.12,a[1])][::-1],'sw_gframe');b.face([(A_[0],-.12,A_[1]),(C_[0],-.12,C_[1]),(C_[0],.2,C_[1]),(A_[0],.2,A_[1])][::-1],'sw_gframe')
        b.pop()
        for a in(45,90,135):t=math.radians(a);b.tube((0,-.24,fl+3),(1.6*math.cos(t),-.24,fl+3+1.6*math.sin(t)),.035,'sw_gframe',4) if lv>0 else None
        metal(b,'寓园',0,-.3,fl+3.35,.62)
        PP=[(-2.1,0),(-2.1,-1.3),(-1.1,-2.3),(1.1,-2.3),(2.1,-1.3),(2.1,0)]
        for a,c in zip(PP,PP[1:]):
            L=math.dist(a,c)
            with edge(b,a,c):
                q(b,0,L,fl,fl+2.75,0,'glass_b');m=max(1,round(L/.75))
                if lv>=0:
                    for i in range(m+1):x=L*i/m;b.box(max(0,x-.05),min(L,x+.05),-.06,0,fl,fl+2.75,'sw_gframe','nb')
                    for z in(fl+.05,fl+1.15,fl+2.15):b.box(0,L,-.05,0,z-.04,z+.04,'sw_gframe','n')
                b.box(-.1,L+.1,-.12,0,fl+2.75,fl+2.95,'sw_gframe','n')
        b.fill([(x*1.04,y*1.04,fl+2.95) for x,y in PP],'sw_gframe')
        if lv>=0:b.box(-.95,-.05,-2.42,-2.3,fl+.05,fl+2.1,'sw_concd','n');b.box(.35,1.0,-2.38,-2.3,fl+1.3,fl+1.75,'sw_exit','n')
        ns=7
        for i in range(ns):
            e=.32*(ns-1-i);S=[(-2.6-e,0),(-2.6-e,-1.6-e*.4),(-1.6-e*.5,-3.0-e),(1.6+e*.5,-3.0-e),(2.6+e,-1.6-e*.4),(2.6+e,0)]
            h0,h1=fl*i/ns,fl*(i+1)/ns
            for a,c in zip(S,S[1:]):b.face([(*a,h0),(*c,h0),(*c,h1),(*a,h1)],'granite')
            b.fill([(x,y,h1) for x,y in S],'granite')
        if lv>0:   # ramp rail along the wall to the west
            with b.at(2.8,-1.6,0):rail(b,9,.45,.95,'sw_bar',1)
def jiayuan(s):
    """家园: low brick-pier dining room with a concrete fascia and glass porch on the south; taller hall in pale stone panels to the east"""
    b,lv,rng=s.b,s.lv,s.rng;T=lambda x,y:loc(s,x,y);P=ortho(s.fp,1.3);x0,x1,y0,y1=bbox(P);xm=T(-175.4,-1006)[0];ye=T(-150,-1001.2)[1];F_='sw_agg'
    A=R(x0,xm,y0,y1);h0,h1,h2=1.2,5.05,6.5
    for i,(a,c,L) in enumerate(edges(A)):
        with edge(b,a,c):
            m=round(L/4.05);p=L/m;o=[]
            for j in range(m):
                x=p*(j+.5)
                if i==0 and j==m-2:x_door=x
                o+=[(x-1.35,x+1.35,h0+.02,h0+2.45,W(c=3,t=.8,f='sw_dframe',sill=None,rev=.18)),(x-1.35,x+1.35,h0+2.78,h1-.03,W(c=3,f='sw_dframe',sill=None,rev=.18))]
            front(b,L,[(0,h0-.02,'granite'),(h0-.02,h0+2.6,'orangebrick'),(h0+2.6,h1,'orangebrick'),(h1,h2,F_)],o,lv,rng)
            if lv>=0:
                for j in range(m):
                    x=p*(j+.5);b.box(x-1.5,x+1.5,-.05,.0,h0+2.47,h0+2.76,F_,'n')
                    for e in(-1,1):b.box(x+e*1.42-.07,x+e*1.42+.07,-.05,0,h0,h1,F_,'nb')
                for j in range(1,2*m):
                    if lv>0:q(b,p*j/2-.012,p*j/2+.012,h1+.02,h2-.02,-.005,'sw_joint')
                b.box(0,L,-.06,0,h1-.02,h1+.12,F_,'n')
    parapet(b,A,h2-.4,.4,F_,'swh_roof',F_)
    if lv>=0:
        for i in range(6):b.box(x0+4.5+i*3.,x0+6.3+i*3.,y1-10,y1-5,h2-.4,h2+.25,'skylight','b')
        s.ac(xm-6,y0+3,h2-.4,3);s.ac(xm-6,y0+5,h2-.4,3)
    H2=7.9;C=R(xm+.002,x1,y0+.9,ye)
    for i,(a,c,L) in enumerate(edges(C)):
        with edge(b,a,c):
            m=max(1,round(L/4.2));o=[(L*(j+.5)/m-1.2,L*(j+.5)/m+1.2,1.6,4.2,W(c=3,t=.7,f='sw_dframe')) for j in range(m)] if i in(0,2) else []
            front(b,L,[(0,.6,'granite'),(.6,H2,'sw_agg2')],o,lv,rng)
            if lv>0:
                for z in(1.55,4.35,6.0):q(b,0,L,z-.01,z+.01,-.005,'sw_joint')
                for j in range(1,m):q(b,L*j/m-.01,L*j/m+.01,.6,H2,-.006,'sw_joint')
    parapet(b,C,H2,.5,'sw_agg2','sw_roofw','sw_agg2')
    xb=T(-145,-1005)[0];b.box(xb-.15,xb+.15,y0+1.2,ye-.3,H2,H2+.35,'sw_agg2','b')
    # porch
    with b.at(x0+(xm-x0)/round((xm-x0)/4.05)*(round((xm-x0)/4.05)-1.5),y0,0):
        w=1.95;d=1.7;z0=.32;b.box(-w-.35,w+.35,-d-.4,0,0,z0*.5,'granite','nb');b.box(-w-.1,w+.1,-d-.1,0,z0*.5,z0,'granite','nb')
        b.box(-w,w,-d,0,z0,z0+3.35,'glass_b','nb')
        for x in(-w,-1.05,1.05,w):b.box(x-.06,x+.06,-d-.05,-d+.05,z0,z0+3.35,'sw_dframe','b')
        for z in(z0+.05,z0+2.35,z0+3.3):b.box(-w,w,-d-.05,-d,z-.05,z+.05,'sw_dframe','n')
        for x in(-w,w):
            for z in(z0+2.35,z0+3.3):b.box(x-.05,x+.05,-d,0,z-.05,z+.05,'sw_dframe','n')
        b.box(-w-.5,w+.5,-d-.55,0,z0+3.4,z0+3.52,'sw_dframe','n');b.box(-1.0,1.0,-d-.09,-d-.03,z0+.02,z0+2.3,'sw_curtain','n')
        if lv>0:
            for x in(-.62,0,.62):q(b,x-.14,x+.14,z0+1.35,z0+1.9,-d-.1,'glass')
        metal(b,'家 园',0,-d-.07,z0+2.72,.42,sp=1.1);metal(b,'餐厅',.0,-d-.07,z0+2.42,.22,sp=1)
        if lv>0:
            for h in(.55,.95):b.tube((-w-.5,-1.2,h+.25),(-w-6,-1.2,h),.022,'steel',5)
            for j in range(7):xx=-w-.5-5.5*j/6;b.tube((xx,-1.2,.25-.25*j/6),(xx,-1.2,1.2-.25*j/6),.016,'steel',4)
            b.face([(-w-6,-1.25,0),(-w-.35,-1.25,0),(-w-.35,-1.25,z0)],'granite');b.face([(-w-6,-1.25,0),(-w-.35,-1.25,z0),(-w-.35,0,z0),(-w-6,0,0)],'granite')
def pub(s,P,hs,wm,sty,bandm='swh_conc',roofm='swh_roof',par=.6,plinth=.45,doors=(),fill=True,sign=None,bh=.35,skip=(),z0=0):
    """plain public block: storeys hs, windows sty=(pitch,w,sill,h,W-dict), floor bands"""
    b,lv,rng=s.b,s.lv,s.rng;P=R(*P) if not isinstance(P[0],tuple) else P;pit,w,si,h,S=sty;zt=z0+plinth+sum(hs)
    for i,(a,c,L) in enumerate(edges(P)):
        if i in skip:continue
        with edge(b,a,c):
            rows=[(z0,z0+plinth,'sw_concd')];z=z0+plinth;o=[];m=max(1,round(L/pit)) if L>2.4 else 0
            for k,H in enumerate(hs):
                rows+=[(z,z+H-bh,wm),(z+H-bh,z+H,bandm)]
                for j in range(m):
                    x=L*(j+.5)/m
                    if any(d[0]==i and abs(d[1]*L-x)<(d[2]+min(w,L/m-.5))/2+.2 for d in doors) and k==0:continue
                    ww=min(w,L/m-.5);o.append((x-ww/2,x+ww/2,z+si,min(z+si+h,z+H-bh-.05),S))
                z+=H
            rows[-1]=(rows[-1][0],zt+(par if fill else 0),bandm)
            for d in doors:
                if d[0]==i:o.append((d[1]*L-d[2]/2,d[1]*L+d[2]/2,z0+plinth+.01,z0+plinth+d[3],W(k='door',c=max(2,round(d[2]/.9)),t=.5,f='sw_dframe',sill=None)))
            front(b,L,rows,o,lv,rng)
            for d in doors:
                if d[0]==i and lv>=0:
                    x=d[1]*L;b.box(x-d[2]/2-.8,x+d[2]/2+.8,-1.7,0,z0+plinth+d[3]+.2,z0+plinth+d[3]+.42,bandm,'n');b.box(x-d[2]/2-.5,x+d[2]/2+.5,-1.6,0,0,plinth*.5,'granite','nb');b.box(x-d[2]/2-.4,x+d[2]/2+.4,-1.25,0,plinth*.5,plinth,'granite','nb')
            if sign and sign[0]==i:metal(b,sign[1],sign[2]*L,-.04,sign[3],sign[4],sign[5] if len(sign)>5 else 'gold')
    if fill:parapet(b,P,zt,par,bandm,roofm,bandm)
    return zt
BIGW=lambda **k:W(**{**dict(c=3,t=.7,f='sw_dframe',sill='swh_conc'),**k})
def shops(s):   # 65 x 18 m, flat pale roof
    x0,x1,y0,y1=bbox(ortho(s.fp));z=pub(s,(x0,x1,y0,y1),[4.0,3.5],'sw_beige',(4.6,3.0,.7,2.3,BIGW()),'sw_wht','sw_roofl',.7,doors=((0,.2,2.8,2.6),(0,.52,2.8,2.6),(0,.83,2.8,2.6)))
    if s.lv>=0:
        for f in(.12,.3,.45,.58,.7,.86):s.ac(x0+(x1-x0)*f,y0+4+s.rng.random()*8,z,2)
        with s.b.at(x0,y0):s.b.box(1,x1-x0-1,-.14,0,3.45,4.35,'sw_signred','n')
def kiosk(s):
    x0,x1,y0,y1=bbox(ortho(s.fp));z=pub(s,(x0,x1,y0,y1),[4.2],'sw_beige',(3.6,2.6,.6,2.3,BIGW()),'sw_wht','swh_roof',.4,doors=((0,.5,2.6,2.6),))
    if s.lv>=0:s.b.box(x0+4,x1-4,y0-2.2,y0,3.0,3.12,'sw_wht','n')
def bakery(s):
    P=ortho(s.fp,1.);z=pub(s,P,[4.1,3.4],'swh_tan',(4.2,2.0,1.,1.9,BIGW()),'swh_conc','swh_roof',.5,doors=((next(i for i,e in enumerate(edges(P)) if e[1][1]>e[0][1]+20),.6,2.4,2.5),))
    s.clutter(P,z,4) if s.lv>=0 else None
def huodong(s):
    """教工活动中心: hall in the south, lower link with a lean-to roof, small north head (plan and roofs from the satellite; walls inferred)"""
    P=ortho(s.fp,1.);x0,x1,y0,y1=bbox(P);b=s.b;yn=min(p[1] for p in P if p[1]>y0+5 and p[1]<y1-5);X=[p[0] for p in P if p[1]>y1-2];a,c=min(X),max(X);sty=(4.2,2.6,.9,2.0,BIGW())
    z=pub(s,(x0,x1,y0,yn),[4.2,3.8],'orangebrick',sty,'swh_conc','swh_roof',.6,doors=((0,.5,3.4,2.8),),sign=(0,'教工活动中心',.5,8.1,.62))
    if s.lv>=0:
        for f in(.36,.68):b.box(x0+(x1-x0)*f-.12,x0+(x1-x0)*f+.12,y0+.4,yn-.4,z,z+.35,'swh_conc','b')
    ym=y1-8.6;pub(s,(a,c,yn+.001,ym),[3.9],'orangebrick',sty,'swh_conc','swh_roof',.1,skip=(0,2),fill=False)
    zl=4.35;b.face([(a-.4,yn,zl+2.0),(c+.4,yn,zl+2.0),(c+.4,ym,zl+.05),(a-.4,ym,zl+.05)][::1],'roof_slate');b.face([(a-.4,yn,zl+1.88),(a-.4,ym,zl-.07),(c+.4,ym,zl-.07),(c+.4,yn,zl+1.88)],'swh_conc')
    for x,sg in((a,-1),(c,1)):f=[(x,yn,zl),(x,ym,zl),(x,yn,zl+2.0)];b.face(f if sg>0 else f[::-1],'orangebrick')
    for x,sg in((a-.4,-1),(c+.4,1)):f=[(x,yn,zl+1.88),(x,ym,zl-.07),(x,ym,zl+.05),(x,yn,zl+2.0)];b.face(f if sg>0 else f[::-1],'swh_conc')
    pub(s,(a,c,ym+.001,y1),[4.0],'orangebrick',sty,'swh_conc','swh_roof',.5,doors=((2,.5,2.4,2.5),))
def works(s,barrels=0):
    """long tan service wing; its south end under small barrel roofs"""
    P=ortho(s.fp);x0,x1,y0,y1=bbox(P);b=s.b;ys=y0+(26 if barrels else 0);z=pub(s,(x0,x1,ys,y1),[3.9,3.2] if not barrels else [4.4],'swh_tan',(4.,1.7,1.1,1.8,BIGW(c=2)),'swh_conc','sw_roofl' if barrels else 'swh_roof',.4,doors=((3,.5,2.2,2.5),) )
    if barrels:
        pub(s,(x0,x1,y0,ys-.002),[4.0],'swh_tan',(5.2,2.2,1.1,1.8,BIGW()),'swh_conc','swh_roof',0,skip=(2,),fill=False);n=5;p=26/n;seg=8 if s.lv>0 else 4;rz=1.2
        for i in range(n):
            pts=[(y0+p*i+p*k/seg,4.45+rz*math.sin(math.pi*k/seg)**.8) for k in range(seg+1)]
            for (u,zu),(v,zv) in zip(pts,pts[1:]):b.face([(x0-.3,u,zu),(x1+.3,u,zu),(x1+.3,v,zv),(x0-.3,v,zv)],'sw_vault')
            for x,sg in((x1,1),(x0,-1)):f=[(x,u,zz) for u,zz in pts];b.fill(f[::-1] if sg>0 else f,'swh_tan')
    elif s.lv>=0:s.ac(x0+3,(y0+y1)/2,z,3)
def service(s):
    x0,x1,y0,y1=bbox(ortho(s.fp));z=pub(s,(x0,x1,y0,y1),[3.3,3.1],'redbrick',(3.5,1.6,.95,1.6,W(c=2,f='sw_pvc')),'swh_conc','swh_roof',.4,doors=((0,.18,1.8,2.3),(0,.62,1.8,2.3)))
    vents(s.b,z,[(x0+10,y1-3),(x0+26,y1-3),(x0+44,y1-3)],s.lv)
def emergency(s):
    """院前急救工作站: one tall white storey, U of white roofs round a sunk plant deck with collector rows (satellite)"""
    b,lv=s.b,s.lv;x0,x1,y0,y1=bbox(ortho(s.fp));xe=x1-5.6
    z=pub(s,(x0,xe,y0,y1),[4.6],'sw_wht',(3.6,2.,1.1,1.8,W(c=2,f='sw_alu')),'sw_wht','sw_roofd',.9,doors=((0,.5,2.6,2.6),),skip=(1,))
    z2=pub(s,(xe+.001,x1,y0,y1),[3.7],'sw_wht',(3.6,2.,1.1,1.8,W(c=2,f='sw_alu')),'sw_wht','sw_roofl',.35,skip=(3,),doors=((1,.35,3.,2.6),(1,.65,3.,2.6)))
    with b.at(xe,y0,0,90):q(b,0,y1-y0,z2-.4,z+.9,0,'sw_wht')
    if lv<0:return
    for a in(x0+.3,xe-2.9):b.box(a,a+2.6,y0+.3,y1-.3,z,z+.92,'sw_wht','b')
    for i in range(4):
        for a in(x0+3.4,x0+11.5):y=y0+2.4+i*5;b.face([(a,y-1.2,z+.4),(a+6.5,y-1.2,z+.4),(a+6.5,y+1.,z+1.5),(a,y+1.,z+1.5)],'solar');b.face([(a,y+1.,z+1.5),(a+6.5,y+1.,z+1.5),(a+6.5,y+1.,z+.1),(a,y+1.,z+.1)],'steel')
        for a in(x0+3.4,x0+11.5):   # sheet ends, back and feet
            y=y0+2.4+i*5;b.face([(a+6.5,y-1.2,z+.36),(a,y-1.2,z+.36),(a,y+.97,z+1.45),(a+6.5,y+.97,z+1.45)],'steel');b.face([(a,y+.97,z+.1),(a+6.5,y+.97,z+.1),(a+6.5,y+.97,z+1.45),(a,y+.97,z+1.45)],'steel')
            for e in(.3,3.25,6.2):b.box(a+e-.04,a+e+.04,y+.93,y+1.,z,z+1.4,'steel','t');b.box(a+e-.04,a+e+.04,y-1.18,y-1.1,z,z+.42,'steel','t')
    with b.at(x1,y0,0,90):
        L=y1-y0;b.box(0,L,-.03,0,3.35,3.75,'sw_signred','n');metal(b,'院前急救工作站',L*.5,-.05,3.4,.3,sp=1.15)
def bikeshed(s):
    """open bicycle shed, blue corrugated roof on steel posts"""
    b,lv=s.b,s.lv;x0,x1,y0,y1=bbox(ortho(s.fp));c=(y0+y1)/2;he,hr=2.35,3.05;d=(y1-y0)/2;t=.07
    for sg in(-1,1):
        e=c+sg*d;f=[(x0,e,he),(x1,e,he),(x1,c,hr),(x0,c,hr)];b.face([(x,y,z+t) for x,y,z in (f if sg<0 else f[::-1])],'sw_shed');b.face(f[::-1] if sg<0 else f,'sw_shedw')
        f=[(x0,e,he),(x1,e,he),(x1,e,he+t),(x0,e,he+t)];b.face(f if sg<0 else f[::-1],'sw_shed')
        if lv>0:   # ribs
            n=int((x1-x0)/1.0)
            for i in range(n+1):
                x=min(max(x0+(x1-x0)*i/n,x0+.03),x1-.03);f=[(x-.03,e,he+t+.03),(x+.03,e,he+t+.03),(x+.03,c,hr+t+.03),(x-.03,c,hr+t+.03)];b.face(f if sg<0 else f[::-1],'sw_shedd')
    for x,sg in((x0,-1),(x1,1)):
        f=[(x,y0,he),(x,y1,he),(x,y1,he+t),(x,c,hr+t),(x,y0,he+t)];b.fill(f if sg>0 else f[::-1],'sw_shed');f=[(x-sg*.03,y,z) for x,y,z in(f[0],f[1],f[3])];b.face(f[::-1] if sg>0 else f,'sw_shedw')   # and the sheet's inside
    if lv<0:return
    n=max(2,round((x1-x0)/4))
    for i in range(n+1):
        x=x0+.3+(x1-x0-.6)*i/n
        for y in(y0+.7,y1-.7):b.box(x-.05,x+.05,y-.05,y+.05,0,he+.25,'sw_bar' if 0 else 'sw_shedp','bt')
        if lv>0:b.box(x-.03,x+.03,y0+.2,y1-.2,he-.02,he+.06,'sw_shedp','')
    if lv>0:
        for y in(y0+.7,y1-.7):b.box(x0+.3,x1-.3,y-.03,y+.03,he-.02,he+.08,'sw_shedp','')
# ------------------------------------------------------------------ 胜因院 (seen: nos 22, 25, 26)
def flip(b):
    """mirror in x for what follows; faces keep pointing outwards"""
    F=b.face
    def g(p,m,uv=None,smooth=False):
        p=list(p);F(p[::-1],m,list(uv)[::-1] if uv else None,smooth)
    b.push(Matrix.Scale(-1,4,(1,0,0)));b.face=g
def unflip(b):b.pop();del b.face
def shengyin(b,lv,rng,num=None,W_=12.):
    """two-storey gable to the front (south) with a cat-slide on its left, low wings on both sides; origin = front left corner, front at y=0, depth 9.6"""
    BR,TL,VG='swh_brick','tile_brown','sw_verge';k=W_/12;a,d,e=4.0*k,5.1*k,10.1*k;w=W_;fr='sw_wood'
    S=lambda c,t:W(c=c,t=t,f=fr,sill='sw_bsill',lint='sw_bsill',rev=.16)
    def wl(px,py,r,L,h,ops,z0=0):
        with b.at(px,py,0,r):front(b,L,[(z0,h,BR)],ops,lv,rng)
    # two-storey part x d..e, y -.0..8; cat-slide strip x a..d behind the door, y 1.4..8
    zt=5.8;h=1.55;Ye=8.2
    wl(d,0,0,e-d,zt,[]) if lv<0 else None
    o1=[((e-d)*.55-.8,(e-d)*.55+.8,1.25,2.95,S(3,.55))];o2=[((e-d)*.55-.8,(e-d)*.55+.8,3.95,5.55,S(3,.55))]
    with b.at(d,0,0):
        front(b,e-d,[(0,3.1,BR),(3.1,zt,BR)],o1+o2,lv,rng)
        if lv>=0:
            b.box(0,e-d,-.05,0,3.12,3.38,'sw_bsill','n');b.box(0,e-d,-.05,0,1.02,1.14,'sw_bsill','n')
            for i in range(3 if lv>0 else 1):b.box(-.0,e-d,-.1+.03*i,0,(.45*i/3 if lv>0 else 0),.15*(i+1) if lv>0 else .45,BR,'nb')
            b.box((e-d)*.55-.2,(e-d)*.55+.2,-.02,0,6.3,6.72,'grille','n');b.box((e-d)*.55-.3,(e-d)*.55+.3,-.07,0,6.16,6.27,'sw_bsill','n')
    wl(e,0,90,Ye,zt,[(5.,6.4,3.95,5.4,S(2,.5))]);wl(e,Ye,180,e-d,zt,[((e-d)*.3-.7,(e-d)*.3+.7,3.95,5.4,S(2,.5)),((e-d)*.72-.5,(e-d)*.72+.5,1.2,2.8,S(2,.5))]);wl(d,Ye,-90,Ye,zt,[])
    simple(b,d,e,0,Ye,zt,h,TL,.62,'y',BR,VG,.26)
    ks=h/((e-d)/2)
    # cat-slide: lower roof beside the main one, with the little square window in the front of the strip
    zc=5.0;yf=1.25;xa=d-1.55*k;q0=zc-(d-xa+.55)*ks+.0
    zl=lambda x:zc+.25-(d-x)*ks
    with b.at(xa,yf,0):
        L=d-xa;b.face([(0,0,2.6),(L,0,2.6),(L,0,zl(d)),(0,0,zl(xa))],BR)
        if lv>=0:b.box(L*.55-.32,L*.55+.32,-.06,0,3.62,4.18,'sw_bsill','n');q(b,L*.55-.2,L*.55+.2,3.7,4.1,-.075,fr);q(b,L*.55-.14,L*.55+.14,3.76,4.04,-.09,'glass')
    b.face([(xa,Ye-.6,0),(xa,yf,0),(xa,yf,zl(xa)),(xa,Ye-.6,zl(xa))],BR);b.face([(d,Ye-.6,0),(xa,Ye-.6,0),(xa,Ye-.6,zl(xa)),(d,Ye-.6,zl(d))],BR)
    xo=xa-.55;y_0,y_1=yf-.45,Ye-.15;t=.24
    b.face([(xo,y_0,zl(xo)+t),(d,y_0,zl(d)+t),(d,y_1,zl(d)+t),(xo,y_1,zl(xo)+t)],TL);b.face([(d,y_0,zl(d)),(xo,y_0,zl(xo)),(xo,y_1,zl(xo)),(d,y_1,zl(d))],VG)
    b.face([(xo,y_0,zl(xo)),(d,y_0,zl(d)),(d,y_0,zl(d)+t),(xo,y_0,zl(xo)+t)],VG);b.face([(d,y_1,zl(d)),(xo,y_1,zl(xo)),(xo,y_1,zl(xo)+t),(d,y_1,zl(d)+t)],VG);b.face([(xo,y_1,zl(xo)),(xo,y_0,zl(xo)),(xo,y_0,zl(xo)+t),(xo,y_1,zl(xo)+t)],VG)
    # left wing, ridge E-W
    z1=2.95;yb=6.2;y0=.55
    wl(0,y0,0,a,z1,[(a*.52-.95,a*.52+.95,.95,2.7,S(3,.55))]);wl(0,yb,-90,yb-y0,z1,[(1.,1.9,1.,2.5,S(1,.5)),(3.2,4.1,1.,2.5,S(1,.5))]);wl(d,yb,180,d,z1,[(d*.4-.8,d*.4+.8,1.,2.5,S(2,.5))])
    simple(b,0,xa+.002,y0,yb,z1,1.35,TL,.55,'x',BR,VG,.22)
    # door recess under the lower strip of tiles
    yd=1.25;b.face([(a,y0,0),(a,yd,0),(a,yd,z1),(a,y0,z1)],BR);wl(a,yd,0,d-a,z1+.35,[(.12,d-a-.08,.3,2.55,W(k='door',c=1,t=.35,f=rng.choice(('sw_reddoor','sw_brownd','sw_golddoor')),sill=None))])
    zz=lambda y:2.72+(y-.05)*.46
    b.face([(xa-.55,.05,zz(.05)+.2),(d,.05,zz(.05)+.2),(d,1.45,zz(1.45)+.2),(xa-.55,1.45,zz(1.45)+.2)],TL);b.face([(d,.05,zz(.05)),(xa-.55,.05,zz(.05)),(xa-.55,1.45,zz(1.45)),(d,1.45,zz(1.45))],VG);q(b,xa-.55,d,zz(.05),zz(.05)+.2,.05,VG);b.face([(xa-.55,1.45,zz(1.45)),(xa-.55,.05,zz(.05)),(xa-.55,.05,zz(.05)+.2),(xa-.55,1.45,zz(1.45)+.2)],VG)
    if lv>=0:
        b.box(a-.2,d,-.35,yd,0,.15,'granite','b');b.box(a,d,.05,yd,.15,.3,'granite','b')
        if num:
            b.box(a-.62,a-.28,y0-.05,y0,1.6,2.0,'ink','n')
            if not isinstance(b.__dict__.get('face'),type(None)):pass
            elif lv>0:text(b,num,a-.45,y0-.05,1.67,.17,'gold',HEI,.01,1);text(b,'胜因院',a-.45,y0-.05,1.87,.09,'gold',HEI,.01,1)
    # right wing, set back
    yw=2.3;wl(e,yw,0,w-e,z1,[((w-e)*.5-.6,(w-e)*.5+.6,1.15,2.65,S(3,.5))]);wl(w,yw,90,yb+1-yw,z1,[(1.6,2.8,1.1,2.6,S(2,.5))]);wl(w,yb+1,180,w-e,z1,[])
    simple(b,e+.002,w,yw,yb+1,z1,1.3,TL,.5,'x',BR,VG,.22)
def sy_single(num=None,mir=False):
    def f(s):
        b=s.b;x0,x1,y0,y1=bbox(ortho(s.fp));w=x1-x0
        if mir:
            b.push(Matrix.Translation((x1,y0+.6,0)));flip(b);shengyin(b,s.lv,s.rng,num,w);unflip(b);b.pop()
        else:
            with b.at(x0,y0+.6):shengyin(b,s.lv,s.rng,num,w)
    return f
def sy_double(s):
    b=s.b;x0,x1,y0,y1=bbox(ortho(s.fp));w=(x1-x0)/2
    with b.at(x0,y0+.6):shengyin(b,s.lv,s.rng,None,w)
    b.push(Matrix.Translation((x1,y0+.6,0)));flip(b);shengyin(b,s.lv,s.rng,None,w);unflip(b);b.pop()
def siheyuan(gate=None):
    """十四所 and its neighbours: red-brown brick wings, tan tile gables with dark red boards (seen), yard wall with a steel gate"""
    def f(s):
        b,lv=s.b,s.lv;P=ortho(s.fp,1.3)
        st=style(bay=3.4,w=1.6,h=1.6,sill=.95,cols=3,rows=2,fr='sw_pvc',lint='sw_bsill',sm='sw_bsill',ac=.25)
        s.mass(P,[3.05],'redbrick',st,('hip',.52,'tile_brown',.6,None,'sw_verge2'),pl=.35,plm='swh_conc') if lv>=0 else s.mass(P,[3.4],'redbrick',st,('hip',.52,'tile_brown',.6,None,'sw_verge2'),pl=0)
    return f
PLAIN.update(swh_tan=(hx('AE9279'),.85,0),sw_vault=(hx('8D8C82'),.5,.25),sw_agg=(hx('B3AA9A'),.9,0),sw_agg2=(hx('CFC9BB'),.8,0),sw_roofw=(hx('CFCEC4'),.8,0),sw_gframe=(hx('2E403E'),.4,.3),sw_dframe=(hx('2F2A28'),.45,.2),sw_exit=(hx('1D8A5A'),.5,0),sw_curtain=(hx('A81F26'),.7,0),sw_signred=(hx('9C2A24'),.5,0),
  sw_shedd=(hx('44608A'),.5,.15),sw_shedp=(hx('9DA3A8'),.5,.4),sw_bsill=(hx('8A6551'),.9,0),sw_verge2=(hx('6E2A22'),.6,0),sw_golddoor=(hx('8E6426'),.45,.2),sw_vbrick=(hx('8B7D70'),.85,0),sw_louv=(hx('6E5B4C'),.7,0),swh_stone=(hx('8E8577'),.9,0),sw_stone2=(hx('756C60'),.9,0))
def courthouse(main,wings=(),flats=(),h=3.0,wall='redbrick',tile='tile_brown',sl=.52):
    """single-storey brick house: main range E-W, wings N-S running into it. rectangles in world metres"""
    def f(s):
        b,lv,rng=s.b,s.lv,s.rng
        def rc(r):a=loc(s,r[0],r[2]);c=loc(s,r[1],r[3]);return a[0],c[0],a[1],c[1]
        S=W(c=3,f='sw_pvc',sill='sw_bsill',lint='sw_bsill',ac=.25,t=.45);RR=[rc(main)]+[rc(w) for w in wings];FF=[rc(w) for w in flats];zt=h+.35
        def box(r,h1,others):
            x0,x1,y0,y1=r
            for (px,py,rr,L,dx,dy) in((x0,y0,0,x1-x0,0,-1),(x1,y0,90,y1-y0,1,0),(x1,y1,180,x1-x0,0,1),(x0,y1,-90,y1-y0,-1,0)):
                m=max(1,round(L/3.5));o=[];t=math.radians(rr)
                for j in range(m):
                    x=L*(j+.5)/m;X_,Y_=px+math.cos(t)*x,py+math.sin(t)*x
                    if any(q0-.4<X_+dx*.5<q1+.4 and q2-.4<Y_+dy*.5<q3+.4 for q0,q1,q2,q3 in others):continue
                    if rr==0 and j==m//2:o.append((x-.65,x+.65,.02,2.4,W(k='door',c=2,t=.4,f='sw_reddoor',sill=None)))
                    elif L>5 or rng.random()<.6:o.append((x-.8,x+.8,1.15,2.75,S))
                with b.at(px,py,0,rr):front(b,L,[(0,h1,wall)],o,lv,rng)
        for i,r in enumerate(RR):
            box(r,zt,[o for j,o in enumerate(RR+FF) if j!=i]);ax='x' if i==0 else 'y'
            s.eaves(dict(q=R(*r),roof=('gable',sl,tile,.5,ax,'sw_verge2'),top=zt,strm='sw_bsill',m=wall,lv=min(lv,1) if lv>=0 else 0,brk=0))
        for i,r in enumerate(FF):box(r,2.9,RR);flat(b,R(*r),2.9,'sw_roofl',.25)
    return f
# ------------------------------------------------------------------ white villas of 陈赛蒙斯楼 and its neighbours (seen from both ends)
def villa(b,lv,rng,x0,x1,y0,y1,z0,h,m='sw_wht',S=(),back=True,par=.35,roofm='swh_roof',sides='ew'):
    """box from z0 to h with windows S=[(xc,w,z,hh,shutter)] on the south front"""
    SW_=lambda c:W(c=c,f='sw_dframe',sill=None,rev=.22)
    with b.at(x0,y0,0,0):
        o=[(x-x0-w/2,x-x0+w/2,z,z+hh,SW_(2 if w<2.4 else 3)) for x,w,z,hh,sh in S];front(b,x1-x0,[(z0,h,m)] if not any(o_[2]>z0+3 for o_ in o) else [(z0,3.35,m),(3.35,h,m)],o,lv,rng)
        for x,w,z,hh,sh in S:
            for e in ((-1,1) if sh==2 else (sh,) if sh else ()):
                a=x-x0+e*(w/2+.47);b.box(a-.42,a+.42,-.05,0,z,z+hh,'sw_dframe','n')
                if lv>0:
                    n=16 if lv>1 else 8
                    for i in range(n):zz=z+.05+(hh-.1)*i/n;q(b,a-.36,a+.36,zz,zz+(hh-.1)/n*.72,-.062,'sw_louv')
                else:q(b,a-.36,a+.36,z+.06,z+hh-.06,-.09,'sw_louv')
            if hh>1.9 and lv>1:rail(b,x-x0+w/2,z,.8,'sw_dframe',1,x-x0-w/2,.04)
    for (px,py,r,L,k) in((x1,y0,90,y1-y0,'e'),(x1,y1,180,x1-x0,'n'),(x0,y1,-90,y1-y0,'w')):
        with b.at(px,py,0,r):
            n=round(L/4.2) if (k in sides or k=='n') and back else 0;o=[(L*(j+.5)/n-.65,L*(j+.5)/n+.65,z,z+1.7,SW_(2)) for j in range(n) for z in (([z0+.9] if h-z0<4.6 else [z0+.9,z0+4.2]))]
            front(b,L,[(z0,h,m)] if h-z0<4.6 else [(z0,z0+3.3,m),(z0+3.3,h,m)],o,lv,rng)
    parapet(b,R(x0,x1,y0,y1),h-par,par,m,roofm,m,.22)
def frameb(b,x0,x1,y0,y1,z0,h,m,ops,t=.35):
    """thick wall plane y0..y1 with cut openings, everything visible in depth"""
    b.xz(rect(x0,x1,z0,h),y0,y1,m,[rect(*o)[::-1] if 0 else rect(*o) for o in ops])
def chensimons(rev=False):
    def f(s):
        b,lv,rng=s.b,s.lv,s.rng;x0,x1,y0,y1=bbox(ortho(s.fp));w=x1-x0;k=w/35.4;B_='greybrick'
        if rev:b.push(Matrix.Translation((x1,0,0)));flip(b)
        else:b.push(Matrix.Translation((x0,0,0)))
        X=[0,5.4*k,11.2*k,14.6*k,20.*k,21.*k,25.4*k,30.*k,w];Y0,Y1=y0+1.4,y1-.4
        villa(b,lv,rng,X[0],X[1],Y0,Y1,0,6.5,S=[(X[1]*.42,1.7,.75,2.1,2),(X[1]*.42,1.7,3.95,2.1,2)],sides='w')
        # brick frame volume with deep loggias
        c=(X[1]+X[2])/2;ho=[(X[1]+.55,X[1]+2.3,.35,2.75),(X[2]-2.4,X[2]-.6,.35,2.75),(X[1]+.55,X[1]+2.3,3.5,5.5),(X[2]-2.4,X[2]-.6,3.5,5.5)]
        ya=Y0-1.1;frameb(b,X[1]+.001,X[2],ya,ya+.35,0,6.2,B_,ho)
        for x,sg in((X[1]+.001,-1),(X[2],1)):
            f_=[(x,ya+.35,0),(x,Y0+.5,0),(x,Y0+.5,6.2),(x,ya+.35,6.2)];b.face(f_ if sg>0 else f_[::-1],B_);xi=x-sg*.03;f_=[(xi,ya+.35,0),(xi,Y0+.5,0),(xi,Y0+.5,6.1),(xi,ya+.35,6.1)];b.face(f_[::-1] if sg>0 else f_,'sw_wht')
        top(b,X[1],X[2],ya,Y0+.51,3.42,'swh_conc') ;b.face([(X[1],ya+.35,6.05),(X[1],Y0+.5,6.05),(X[2],Y0+.5,6.05),(X[2],ya+.35,6.05)],'sw_wht');b.face([(X[1],ya+.3,3.2),(X[1],Y0+.5,3.2),(X[2],Y0+.5,3.2),(X[2],ya+.3,3.2)],'sw_wht');top(b,X[1],X[2],ya+.3,Y0+.5,6.2,'swh_roof')
        villa(b,lv,rng,X[1]+.002,X[2],Y0+.5,Y1,0,6.45,S=[((h_[0]+h_[1])/2,1.5,z,2.2,0) for h_ in ho[:2] for z in(.3,3.5)],sides='')
        for h_ in ho[2:]:rail(b,h_[1],h_[2],.85,'sw_dframe',lv,h_[0],ya+.12)
        # entrance tower: white portal open at the top
        yt=Y0-1.6;a,c=X[2]+.002,X[3];H=7.9
        frameb(b,a,c,yt,yt+.4,0,H,'sw_wht',[(a+1.0,c-.45,5.0,H-.75)] if 0 else [(a+1.3,c-.4,4.9,H-.45)])
        for x,sg in((a,-1),(c,1)):
            f_=[(x,yt+.4,0),(x,Y0+3.2,0),(x,Y0+3.2,H),(x,yt+.4,H)];b.face(f_ if sg>0 else f_[::-1],'sw_wht');xi=x-sg*.35;f_=[(xi,yt+.4,4.7),(xi,Y0+2.9,4.7),(xi,Y0+2.9,H),(xi,yt+.4,H)];b.face(f_[::-1] if sg>0 else f_,'sw_wht')
            top(b,min(x,xi),max(x,xi),yt+.4,Y0+3.2,H,'sw_wht')
        top(b,a+.35,c-.35,yt+.4,Y0+2.9,4.7,'swh_roof');q(b,a+.35,c-.35,4.7,H,Y0+2.9,'sw_wht');top(b,a+.35,c-.35,Y0+2.9,Y0+3.2,H,'sw_wht');b.face([(c,Y0+3.2,6.4),(a,Y0+3.2,6.4),(a,Y0+3.2,H),(c,Y0+3.2,H)],'sw_wht')
        if lv>=0:
            for i in range(4):b.box(a+.35,c-.35,yt+.75+i*.75,yt+.9+i*.75,H-.4,H-.12,'sw_wht','we')
        b.box(a+.7,a+1.9,yt-.03,yt+.0,.3,2.7,'sw_dframe','nb');b.box(a+.3,a+2.4,yt-1.4,yt,0,.3,'swh_conc','nb');villa(b,lv,rng,a,c,Y0+3.2,Y1,0,6.4,back=True,sides='')
        # glazed living room under a terrace, upper floor set back
        a,c=X[3]+.002,X[4];villa(b,lv,rng,a,c,Y0,Y0+3.6,0,3.6,S=[((a+c)/2,3.8*k,.3,2.6,0)],back=False);villa(b,lv,rng,a,c,Y0+3.602,Y1,0,6.3,S=[((a+c)/2,2.4,3.9,2.0,2)],sides='');rail(b,c,3.6,.7,'sw_dframe',lv,a,Y0+.1)
        b.box(X[4]+.002,X[5]-.002,Y0-.55,Y0+4,0,6.7,B_,'b')
        villa(b,lv,rng,X[5],X[6],Y0-.9,Y1,0,6.6,S=[((X[5]+X[6])/2,1.1,.8,1.7,2),((X[5]+X[6])/2,1.1,3.95,1.7,2)],sides='')
        # brick ground floor with a terrace, white floor behind
        a,c=X[6]+.002,X[7];frameb(b,a,c,Y0-.3,Y0+.05,0,3.7,B_,[(a+.6,a+1.9,.3,2.7),(c-2.,c-.6,.3,2.7)]);villa(b,lv,rng,a,c,Y0+.3,Y0+2.2,0,3.4,S=[(a+1.25,1.3,.3,2.4,0),(c-1.3,1.4,.3,2.4,0)],back=False,par=.05);villa(b,lv,rng,a,c,Y0+2.202,Y1,0,6.5,S=[(a+1.4,2.3,3.7,2.1,0),(c-1.05,.9,3.7,2.1,2 if k>1.2 else 0)],sides='')
        rail(b,c,3.72,.8,'sw_dframe',lv,a,Y0-.1);top(b,a,c,Y0-.3,Y0+.31,3.7,'swh_conc')
        a,c=X[7]+.002,X[8];x=(a+c)/2;villa(b,lv,rng,a,c,Y0-.6,Y1,0,7.0,S=[(x,1.9,.8,2.2,2),(x,1.9,4.1,2.2,2)],sides='e')
        # low garden wall in front
        b.box(0,X[2]-.5,y0-1.2,y0-.95,0,.95,'sw_wht','b')
        if rev:unflip(b);b.pop()
        else:b.pop()
    return f
def villa91(s):
    """courtyard house north of them: two parallel ranges, a west gallery and a south pavilion (satellite), same white and brick manner (inferred)"""
    b,lv,rng=s.b,s.lv,s.rng;T=lambda a,c,d,e:(loc(s,a,d)[0],loc(s,c,e)[0],loc(s,a,d)[1],loc(s,c,e)[1])
    a=T(-109,-96,-551.5,-546.8);villa(b,lv,rng,*a,0,6.4,S=[(a[0]+2.4,1.8,.8,2.1,2),(a[1]-2.6,1.8,.8,2.1,2),(a[0]+2.4,1.8,4.,1.9,2),(a[1]-2.6,1.8,4.,1.9,2)])
    c=T(-125.6,-110,-566.6,-560.5);villa(b,lv,rng,*c,0,6.6,'greybrick',S=[(c[0]+2.5,2.1,.5,2.4,0),(c[0]+7.6,2.6,.5,2.4,0),(c[1]-2.4,2.1,.5,2.4,0),(c[0]+2.5,1.6,4.,1.9,2),(c[0]+7.6,1.6,4.,1.9,2),(c[1]-2.4,1.6,4.,1.9,2)])
    d=T(-124.6,-121.4,-577.5,-566.9);villa(b,lv,rng,*d,0,3.5,S=())
    e=T(-124,-113.6,-583.6,-577.8);villa(b,lv,rng,*e,0,3.7,S=[(e[0]+2.4,2.2,.4,2.4,0),(e[1]-2.6,2.2,.4,2.4,0)])
    x0,x1,y0,y1=T(-108.6,-108.3,-584.5,-566.5);b.box(x0,x1,y0,y1,0,2.3,'sw_wht','b')
def villa92(s):
    b=s.b;x0,x1,y0,y1=bbox(ortho(s.fp,.6));m=(y0+y1)/2
    villa(b,s.lv,s.rng,x0,x1,y0,y0+5.6,0,3.8,S=[(x0+2.6,2.,.5,2.4,2),(x0+7.7,2.4,.5,2.4,0),(x1-2.6,2.,.5,2.4,2)],roofm='sw_sage');villa(b,s.lv,s.rng,x1-8.2,x1,y0+5.602,y1,0,6.2,roofm='swh_roof')
# ------------------------------------------------------------------ the old bungalow yard west of the kindergarten: every roof from the satellite
def yard(s):
    b,lv,rng=s.b,s.lv,s.rng
    H=[(-191.5,-178.5,-717.8,-709.8,'g',2.9,'tile_brown',0),(-187.5,-178.2,-731,-719.6,'f',2.9,'swh_roof',0),(-179,-167.5,-710.2,-705.2,'f',2.7,'sw_roofl',0),(-148,-130.6,-702.6,-696.6,'g',3.0,'sw_roofl',0),(-191,-178.6,-750.3,-739.4,'g',3.1,'tile_brown',0),
       (-188.6,-167.4,-775.6,-766,'g',3.1,'tile_grey',0),(-166,-154.2,-737.6,-729.6,'g',3.0,'tile_brown',0),(-150.4,-138.6,-737.8,-730.2,'h',3.1,'tile_brown',0),(-153,-143.4,-748.2,-739,'g',3.0,'tile_brown',0),(-139,-132.6,-757.4,-750.4,'f',2.8,'sw_tarp',0),(-139.8,-133.6,-767,-760.4,'f',2.8,'sw_tarp',0),
       (-132,-126,-768.4,-760,'f',2.8,'sw_roofl',0),(-153,-143,-768.8,-760.4,'g',2.9,'tile_grey',0),(-162.6,-157.4,-774.8,-764.6,'f',2.7,'sw_shedw',0),(-168,-161,-762.8,-758.4,'f',2.6,'sw_roofl',0),(-169.5,-169.5,-716,-716,'r',2.9,'tile_brown',38)]
    for a,c,d,e,k,h,tile,rot in H:
        if k=='r':x,y=loc(s,a,d);r=(-5.6,5.6,-3.1,3.1);ctx=b.at(x,y,0,rot)
        else:x,y=loc(s,(a+c)/2,(d+e)/2);r=(-(c-a)/2,(c-a)/2,-(e-d)/2,(e-d)/2);ctx=b.at(x,y,0,0)
        with ctx:
            wm='greybrick' if rng.random()<.6 else 'redbrick'
            for (px,py,rr,L) in((r[0],r[2],0,r[1]-r[0]),(r[1],r[2],90,r[3]-r[2]),(r[1],r[3],180,r[1]-r[0]),(r[0],r[3],-90,r[3]-r[2])):
                with b.at(px,py,0,rr):
                    m=max(1,round(L/3.4));o=[]
                    for j in range(m):
                        u=L*(j+.5)/m
                        if rr==0 and j==m//2:o.append((u-.5,u+.5,.02,2.15,W(k='door',c=1,f=rng.choice(('sw_reddoor','sw_gdoor','sw_wood')),sill=None)))
                        elif rr in(0,180) and k!='f' or rng.random()<.4:o.append((u-.65,u+.65,1.,2.3,W(c=2,f=rng.choice(('sw_wood','sw_pvc','sw_oldst')),ac=.2)))
                    front(b,L,[(0,h,wm)],o,lv,rng)
            d_=(r[3]-r[2])/2
            if k=='f':flat(b,R(*r),h,tile,.25,.08,'sw_concd',.14)
            else:simple(b,*r,h,d_*(.5 if tile!='tile_grey' else .36),tile,.4,'x',wm,'sw_concd',.12)
# ------------------------------------------------------------------ things outside the footprints
def arches():
    """arch row and the badge arch on the south edge of the school field (seen fuxiao_web4; places from their shadows on the satellite)"""
    b=B('sw_arches');lv=LV;ns=10 if lv>0 else 5
    def ar(x,y,w,h,dp,t,mt='greybrick'):
        with b.at(x,y,0,4):
            r=w/2;ri=r-t;zs=h-r;o=[(r*math.cos(math.pi*i/ns),zs+r*math.sin(math.pi*i/ns)) for i in range(ns+1)];n=[(ri*math.cos(math.pi*i/ns),zs+ri*math.sin(math.pi*i/ns)) for i in range(ns+1)]
            O=[(r,0)]+o+[(-r,0)];N=[(ri,0)]+n+[(-ri,0)]
            for k in range(len(O)-1):
                a,c,d,e=O[k],O[k+1],N[k+1],N[k]
                b.face([(a[0],-dp/2,a[1]),(c[0],-dp/2,c[1]),(d[0],-dp/2,d[1]),(e[0],-dp/2,e[1])],mt);b.face([(a[0],dp/2,a[1]),(e[0],dp/2,e[1]),(d[0],dp/2,d[1]),(c[0],dp/2,c[1])],mt)
                b.face([(a[0],dp/2,a[1]),(c[0],dp/2,c[1]),(c[0],-dp/2,c[1]),(a[0],-dp/2,a[1])],mt)
                wh=a[0]<=.01 and c[1]>1 and a[1]>1 or a[0]<=.01 and k<len(O)-2
                b.face([(e[0],-dp/2,e[1]),(d[0],-dp/2,d[1]),(d[0],dp/2,d[1]),(e[0],dp/2,e[1])],'swh_cream' if wh else mt)
            b.box(-.16,.16,-dp/2-.03,dp/2+.03,h-.02,h+.16,'swh_cream','b')
            b.box(-ri-.001,-ri+.05,-dp/2+.12,dp/2-.12,1.2,zs,'swh_cream','w')
    for i in range(11):ar(-129.6+i*2.15,-896.2+i*.11,1.5,4.1,1.5,.3)
    with b.at(-95.6,-888.6,0,4):b.box(-5.8,5.8,-1.7,1.7,0,1.05,'granite','b');b.box(-5.95,5.95,-1.85,1.85,1.05,1.17,'swh_conc','')
    M=b.M[-1];b.push(Matrix.Translation((0,0,1.17)));ar(-97.4,-888.7,3.3,6.4,1.2,.42);
    with b.at(-97.4,-888.7,4.45,4):
        for sg in(0,180):
            with b.at(0,0,0,sg):
                b.fill([(.82*math.cos(t*math.pi/12),-.06,.82*math.sin(t*math.pi/12)) for t in range(24)],'sw_dark');b.fill([(.74*math.cos(t*math.pi/12),-.075,.74*math.sin(t*math.pi/12)) for t in range(24)],'sw_plate2')
                for j in range(4):
                    cx,cz=.27*math.cos(math.pi/4+j*math.pi/2),.27*math.sin(math.pi/4+j*math.pi/2);b.fill([(cx+.25*math.cos(t*math.pi/8),-.09-.004*j,cz+.25*math.sin(t*math.pi/8)) for t in range(16)],'sw_pvc')
        for sg in(-1,1):b.tube((sg*.8,0,.2),(sg*1.25,0,.35),.03,'sw_dark',5)
    b.pop();return b.build()
PLAIN.update(sw_plate2=(hx('4A4B50'),.5,0))
def yardwalls():
    """brick yard wall with the steel gate at 十四所, stone name wall of 胜因院"""
    b=B('sw_walls');lv=LV
    def wal(p,r,h=2.25,gate=None):
        L=math.dist(p,r)
        with edge(b,p,r):
            for a,c in([(0,L)] if not gate else [(0,gate),(gate+2.5,L)]):b.box(a,c,-.13,.13,0,.25,'swh_conc','b');b.box(a,c,-.12,.12,.25,h-.15,'redbrick','tb');b.box(a-.02,c+.02,-.19,.19,h-.15,h,'sw_bsill','')
            if gate:
                for g in(gate,gate+2.1):b.box(g,g+.4,-.24,.24,0,h+.25,'redbrick','b');b.box(g-.05,g+.45,-.29,.29,h+.25,h+.37,'sw_bsill','')
                b.box(gate+.4,gate+2.1,-.05,.05,.05,h,'sw_dark','');b.box(gate+1.24,gate+1.26,-.06,.06,.05,h,'sw_bar','')
    wal((-287.0,-895.9),(-287.6,-882.4),gate=5.5);wal((-285.0,-922.6),(-285.6,-908.4),gate=8.)
    # dry-laid schist wall of 胜因院 (seen; its place, by the path crossing east of the houses, is from the photo position)
    with b.at(-168.6,-690.0,0,3.5):
        rg=random.Random(5);L=9.
        for z0,z1,d in((0,.42,.36),(.52,1.42,.25)):
            if lv<1:b.box(-L/2,L/2,-d,d,z0,z1,'swh_stone','bt');continue
            z=z0
            while z<z1-.01:
                hh=min(z1-z,rg.uniform(.06,.13))
                if z1-z-hh<.05:hh=z1-z
                for sd in(0,180):
                    with b.at(0,0,0,sd):
                        x=-L/2
                        while x<L/2-.01:
                            w=min(L/2-x,rg.uniform(.25,.75));e=rg.uniform(0,.05);b.box(x,x+w,-d-e,-d+.1,z,z+hh-.008,rg.choice(('swh_stone','sw_stone2','swh_stone','sw_concd')),'n');x+=w
                b.box(-L/2,L/2,-d+.02,d-.02,z,z+hh,'sw_stone2','bt');z+=hh
        b.box(-L/2-.05,L/2+.05,-.44,.44,.42,.52,'swh_conc','');b.box(-L/2-.05,L/2+.05,-.34,.34,1.42,1.52,'swh_conc','')
        if lv>=0:
            with b.at(0,0,0,0):
                b.box(-2.0,-1.5,-.36,-.28,.62,1.12,'sw_rust','n');text(b,'胜 因 院',-.35,-.34,.86,.3,'sw_rust','/System/Library/Fonts/Supplemental/Songti.ttc',.05,1.1);text(b,'Shengyin Yuan',-.42,-.34,.6,.21,'sw_rust','/System/Library/Fonts/Supplemental/Arial.ttf',.05,1)
    return b.build()
SIZE.update(swh_brick=2);PLAIN.update(sw_rust=(hx('6B3A2C'),.8,.2))
def extra():return [arches(),yardwalls()]
# ------------------------------------------------------------------ the list
K=lambda **k:(lambda s:slab(s,**k))
LX={226669349:[-297.6,-284.6],409376797:[-238,-224.3],226669361:[-254.9,-241.9,-228.8],226668710:[-260.9,-245,-229,-213.2],226668707:[-263.1,-247.4,-231.6,-215.6],226668704:[-265.9,-250.1,-234.1,-218],226668705:[-268.5,-252.7,-236.7,-220.8],226668703:[-252,-236,-220]}
def xn(num,stairs,**k):
    """西南小区: red-brown brick, five storeys (seen: 15)"""
    return K(name='西南小区',num=str(num),stairs=stairs,wm='orangebrick',**k)
RB=dict(wm='redbrick',trim='sw_concd');OB=dict(wm='orangebrick',trim='swh_conc')
import b_staff_canteens as _sc   # 寓园 rebuilt from photographs (yuyuan above is the old version)
SPEC={
 226669348:xn(3,2,lifts=False),226669351:xn(4,2),226669349:xn(5,LX[226669349],lifts=True),226669350:xn(6,2),409376796:xn(2,2),409376797:xn(1,LX[409376797],lifts=True),
 226669354:xn(7,5,step=-225),226669363:xn(8,5,step=-227.6),226669358:xn(13,5,step=-132),226669362:xn(14,5,step=-135.5),945068569:xn(12,5),226669356:xn(9,3),226669359:xn(10,3),226669361:xn(11,LX[226669361],lifts=True),
 226668710:xn(15,LX[226668710],lifts=True),226668707:xn(16,LX[226668707],lifts=True),226668704:xn(17,LX[226668704],lifts=True,rm='sw_roofd'),226668705:xn(18,LX[226668705],lifts=True),226668703:xn(19,[-267.5]+LX[226668703],lifts=True,step=-260.5),226668711:xn(20,3),
 226668647:K(name='西区',num='1',stairs=4,**RB),226668646:K(name='西区',num='2',stairs=4,**RB),226668642:K(name='西区',num='8',stairs=4,bal='mid',bw=2.6,**RB),226668674:K(name='西区',num='9',stairs=3,**RB),226668678:K(name='西区',num='10',stairs=4,**RB),226668675:K(name='西区',num='11',stairs=4,**RB),
 226668676:K(name='西区',num='12',stairs=3,**RB),226668679:K(name='西区',num='13',stairs=4,roof_=('hip',.5,'tile_grey'),**RB),226668677:K(name='西区',num='14',stairs=4,**RB),226668645:K(name='西区',num='41',stairs=4,bal='mid',**OB),226668644:K(name='西区',num='42',stairs=4,bal='mid',**OB),
 226668641:K(name='西区',num='43',stairs=3,**OB),226668635:K(name='西区',num='44',stairs=3,**OB),226669497:lambda s:point(s,'45'),915703020:lambda s:point(s,'46'),915703021:lambda s:point(s,'47'),
 226668638:K(n=6,name='公寓',num='15',stairs=[-517,-499.4,-480.9],roof_='par',bal='mid',bw=3.4,wm='orangebrick'),226668636:K(n=6,name='公寓',num='16',stairs=[-514.5,-496.6,-478.4],roof_='par',bal='mid',bw=3.4,wm='orangebrick'),226668639:K(n=6,name='公寓',num='17',stairs=[-609,-590.6,-572.6],roof_='par',bal='mid',bw=3.4,wm='orangebrick'),
 226668640:K(name='公寓',num='18',stairs=4,bal='mid',bw=2.6,**RB),226668637:K(name='公寓',num='19',stairs=4,bal='mid',bw=2.6,**RB),
 226668659:K(name='中楼',num='1',stairs=3,**RB),226668658:K(name='中楼',num='2',stairs=[-139.4,-126.3,-113.1,-100.2],lifts=True,**RB),226668660:K(name='中楼',num='3',stairs=3,**RB),226668657:K(name='中楼',num='4',stairs=3,**RB),226668656:K(name='中楼',num='5',stairs=[-190.2,-173.7,-157.4],lifts=True,**RB),226668655:K(name='中楼',num='6',stairs=[-130,-113.6,-97],lifts=True,**RB),
 1377419090:lambda s:panel(s,'7'),1348056238:lambda s:panel(s,'8'),
 **{i:(lambda n:lambda s:gongyu(s,n,('hip',.42)))(n) for i,n in ((226668698,'3'),(226668696,'4'),(226668699,'5'),(226668700,'6'),(226668697,'7'),(226668695,'8'))},
 409380285:lambda s:gongyu(s,'9',('hip',.46),4),409381514:lambda s:gongyu(s,'1',('gable',.36),4),409381513:lambda s:gongyu(s,'2',('gable',.36),4),226668709:lambda s:gongyu(s,'10',('gable',.5),2),226668706:lambda s:gongyu(s,'11',('gable',.5),2),226668708:lambda s:gongyu(s,'12',('gable',.5),2),
 226625472:_sc.yuyuan,916062407:jiayuan,915703017:shops,915703018:kiosk,915703019:bakery,409381512:huodong,1178227010:lambda s:works(s,1),1178227011:works,1526559604:service,1557580910:emergency,
 1031396019:zhixing,1059201723:qicheng,1059201724:xiuyuan,1059201725:huayun,1059885284:boya,1341538879:walkway,1344805319:pergola,1341538889:drum,1344805316:lambda s:shed_room(s,3.6,'sw_wht','sw_roofl',.2),1344805317:lambda s:shed_room(s,3.0,'sw_wht','sw_roofl',.4),1061382587:fushou,
 1377419078:sy_double,1377419089:sy_double,1377419079:sy_single('22'),1377419080:sy_single('23',True),1377419085:sy_single('26'),1377419086:sy_single('25'),1377419081:sy_single(),1377419082:sy_single(None,True),1377419083:sy_single(),1377419084:sy_single(None,True),
 1377419087:chensimons(),1377419088:chensimons(True),1377419091:villa91,1377419092:villa92,1377428496:yard,
 1526559607:courthouse((-322.4,-290.8,-884.0,-876.6),[(-322.3,-315.3,-880.3,-873.2),(-294.8,-287.9,-880.6,-870.0)]),1526559608:courthouse((-317.3,-301.1,-905.8,-900.0),[(-317.3,-313.0,-911.9,-903)]),
 1526559606:courthouse((-298.1,-285.7,-908.6,-902.0),[(-291.4,-285.9,-905.4,-896.5)]),1526559605:courthouse((-314.2,-284.0,-938.0,-930.2),[(-314.8,-309.8,-934.2,-924.4)],[(-299.6,-285.2,-930.0,-923.6)]),
}
for i in(1527971830,1527971831,1527971832,1527971833,1527971834,1527971835,1527971836,1527971837,1527971838,1527971839,1527971841,1527971842):SPEC[i]=bikeshed
build=zone(SPEC,extra)
