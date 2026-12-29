"""Zone gongzi: 工字厅 (gate with the board 清华园, all courts, 水木清华 veranda and terrace over the pond), 古月堂, 甲所, 丙所, 教育工会, 后勤综合服务平台.
Sources: research/bld_west.md 20, 21, 27; photos ref/bld_west + ref/gongzi (Commons, tsinghua.edu.cn); a 1933-45 plan (ref/gongzi/w9.jpg) for wings and galleries; research/sat.jpg for ridges.
The terrace was measured from 水木清华堂.JPG by a camera fit: 17.7 m wide, 8.2 m in front of the veranda columns, panels 1.5 m, bays 3.7 / 4.05 / 3.7 m."""
from zkit import *
import glob
import b_shuimu
from b_shuimu_ting import paint as sheet,cell as _cell
_QT=_cell('queti')
SIZE.setdefault('g_brick_dark',4);SIZE.setdefault('g_brick_grey',4)
SIZE.setdefault('g_greybrick',4.8);SIZE.setdefault('g_concrete_smooth',8);GB='g_brick_grey';GK='g_greybrick'
def coursed(b):
    """the paving textures as wall brick: 24 cm stretchers in 7 cm courses"""
    for i in[k for k,n in enumerate(b.mats) if n in(GB,GK)]:
        for j,m in enumerate(b.m):
            if m==i:b.uv[j]=[(u*.9,v*1.8) for u,v in b.uv[j]]
    return b
def laid(fn):
    def f(s,*a):r=fn(s,*a);coursed(s.b);return r
    return f
def _f(n):q=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+n);return q[0] if q else '/System/Library/Fonts/Supplemental/Songti.ttc'
XING=_f('Xingkai.ttc');KAI=_f('Kaiti.ttc')
PLAIN.update(gz_tile=((.225,.22,.208),.8,0),gz_pan=((.085,.085,.083),.88,0),gz_tmid=((.165,.162,.155),.85,0),gz_ridge=((.145,.145,.14),.85,0),gz_red=((.155,.034,.027),.38,0),gz_wood=((.16,.02,.014),.45,0),gz_redb=((.40,.03,.02),.45,0),
  gz_lat=((.012,.05,.038),.45,0),gz_curt=((.40,.42,.40),.3,0),gz_pane=((.045,.075,.070),.06,0),gz_blind=((.235,.225,.205),.45,0),gz_latd=((.008,.030,.027),.42,0),gz_dark=((.03,.04,.042),.08,0),gz_blue=((.035,.062,.15),.55,0),gz_grn=((.04,.115,.10),.55,0),gz_spand=((.27,.37,.33),.6,0),gz_pic=((.40,.375,.31),.65,0),gz_floor=((.13,.132,.13),.7,0),gz_raft=((.02,.11,.08),.55,0),gz_gold=((.62,.40,.09),.4,.3),gz_yel=((.50,.42,.16),.6,0),
  gz_ivory=((.66,.62,.52),.55,0),gz_panel=((.60,.59,.56),.7,0),gz_brown=((.05,.018,.014),.45,0),gz_slate=((.10,.105,.115),.8,0),gz_pot=((.15,.022,.02),.42,0),gz_leaf=((.045,.10,.03),.7,0),gz_white=((.62,.62,.59),.8,0),gz_teal=((.02,.16,.17),.5,0),gz_marble=((.40,.41,.395),.6,0),gz_stone=((.27,.262,.24),.85,0),
  gy_brick=((.125,.16,.215),.7,0),gy_joint=((.085,.11,.15),.85,0),gy_red=((.165,.022,.024),.38,0),gy_grn=((.008,.13,.09),.4,0),gy_tile=((.24,.235,.22),.85,0),gy_froz=((.30,.42,.42),.3,0),
  js_conc=((.36,.33,.28),.9,0),js_slate=((.20,.22,.225),.6,0),js_black=((.018,.02,.022),.25,0),bs_conc=((.44,.40,.31),.8,0),bs_tile=((.30,.26,.215),.8,0),bs_rail=((.09,.11,.14),.4,.4),gz_carpet=((.22,.03,.05),.95,0),gz_flower=((.55,.02,.015),.8,0),lamp_y=((.75,.62,.33),.4,0))
GS=dict(paint=0,col='gz_red',w='gz_wood',lat='gz_lat',gl='gz_curt',dado=GK,wall=GK,frame='gz_wood',kind='g',tile='gz_tile',pan='gz_pan')
PSN=dict(GS,paint=1,lat='gz_latd')                                                   # the hall towards the pond: painted ends, heads and doors after dm_shuimu_front.jpg
YS=dict(paint=0,col='gy_red',w='gy_red',lat='gy_grn',gl='gz_curt',dado='gy_brick',wall='gy_brick',frame='gy_grn',kind='y',tile='gy_tile',pan='gy_tile')
def Q(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def bar(b,x0,x1,z0,z1,y,d,m,lv):
    """a bar in front of the plane y"""
    if lv>1:b.box(x0,x1,y-d,y,z0,z1,m,'n')
    else:Q(b,x0,x1,z0,z1,y-d,m)
# ------------------------------------------------------------------ roof
TT=[0,.14,.29,.44,.59,.73,.86,.92,.96,1.];TL=[0,.3,.6,.86,1.];TF=[0,.5,.9,1.]
def prof(t,H):
    f=lambda u:.62*u+.38*u*u
    if t<=.86:return H*f(t)/.9036
    s=.62+.76*.86;u=t-.86;return H*(f(.86)+s*u-s/.28*u*u)/.9036
def curve(yf,yb,ze,H,T):
    """points (y,z) from the front eave over the rolled top to the back eave"""
    c,d=(yf+yb)/2,(yb-yf)/2;return [(c-d*(1-t),ze+prof(t,H)) for t in T]+[(c+d*(1-t),ze+prof(t,H)) for t in T[-2::-1]]
def roofj(b,X,yf,yb,ze,H,S,lv,step=.265,tie=(1,1),rx=.12):
    """rolled-ridge (juanpeng) tube-tile roof over x -X..X; yf/yb eave lines, ze = eave height; tie: end ridges at left/right"""
    T=TT if lv>1 else TL if lv>0 else TF;yk=S['kind']=='y' and lv>1
    if yk:T=[i/15*.86 for i in range(15)]+[.86,.91,.96,1.];step=.23
    P=curve(yf,yb,ze,H,T)
    if yk:g=lambda p,q:(p[0]+(p[0]-q[0])*.07/math.dist(p,q),p[1]+(p[1]-q[1])*.07/math.dist(p,q));P=[g(P[0],P[1])]+P+[g(P[-1],P[-2])]
    X0,X1=-X-(rx if tie[0] else 0),X+(rx if tie[1] else 0);n0=len(b.f)
    for (y0,z0),(y1,z1) in zip(P,P[1:]):b.face([(X0,y0,z0),(X1,y0,z0),(X1,y1,z1),(X0,y1,z1)],S['pan'] if lv>0 else 'gz_tmid')
    if lv>=0:   # boarding under the tiles, seen from the courts through open ends and galleries
        for (y0,z0),(y1,z1) in zip(P,P[1:]):b.face([(X0,y1,z1-.045),(X1,y1,z1-.045),(X1,y0,z0-.045),(X0,y0,z0-.045)],'gz_wood')
    # eave board
    for y,s in((yf,-1),(yb,1)):f=[(X0,y,ze-.10),(X1,y,ze-.10),(X1,y,ze),(X0,y,ze)];b.face(f if s<0 else f[::-1],'gz_wood' if lv>0 else 'gz_slate')
    n=max(2,round((X1-X0-.5)/step));w,h=.066,.07
    if lv<1:n=0
    N=[]
    for i in range(len(P)):  # normals of the curve
        a,c=P[max(i-1,0)],P[min(i+1,len(P)-1)];l=math.hypot(c[0]-a[0],c[1]-a[1]);N.append((-(c[1]-a[1])/l,(c[0]-a[0])/l))
    for i in range(n+1 if n else 0):
        x=X0+.25+(X1-X0-.5)*i/n
        for k in range(len(P)-1):
            (y0,z0),(y1,z1),(a0,c0),(a1,c1)=P[k],P[k+1],N[k],N[k+1]
            sec=[(-w,0),(-w*.62,h*.85),(w*.62,h*.85),(w,0)] if lv>1 else [(-w*1.1,0),(0,h),(w*1.1,0)]
            if yk:
                u0,u1=(.03,.0) if k<len(P)//2 else (.0,.03);g=(X1-X0-.5)/n/2;sec=[(-g,0),(-g*.3,.035),(g*.3,.035),(g,0)]
                for (u,p),(v,q) in zip(sec,sec[1:]):b.face([(x+v,y0+a0*(q+u0),z0+c0*(q+u0)),(x+v,y1+a1*(q+u1),z1+c1*(q+u1)),(x+u,y1+a1*(p+u1),z1+c1*(p+u1)),(x+u,y0+a0*(p+u0),z0+c0*(p+u0))],S['tile'])
                f=[(x+u,(y0+a0*(p+.03) if u0 else y1+a1*(p+.03)),(z0+c0*(p+.03) if u0 else z1+c1*(p+.03))) for u,p in sec]+[(x+u,(y0+a0*p if u0 else y1+a1*p),(z0+c0*p if u0 else z1+c1*p)) for u,p in ((g,0),(-g,0))];b.face(f[::-1] if u0 else f,'gz_pan');continue
            for (u,p),(v,q) in zip(sec,sec[1:]):b.face([(x+v,y0+a0*q,z0+c0*q),(x+v,y1+a1*q,z1+c1*q),(x+u,y1+a1*p,z1+c1*p),(x+u,y0+a0*p,z0+c0*p)],S['tile'])
        if yk:continue
        for y,s in((yf,-1),(yb,1)):  # round tile ends and drip tiles
            r=.075;k=8 if lv>1 else 5;q=[(x+r*math.cos(2*math.pi*j/k),y+s*.025,ze+.012+r*math.sin(2*math.pi*j/k)) for j in range(k)];b.face(q if s<0 else q[::-1],'gz_ridge')
            if lv>1 and i<n:
                g=(X1-X0-.5)/n;q=[(x+.06,y+s*.02,ze+.0),(x+.075,y+s*.02,ze-.045),(x+g*.38,y+s*.02,ze-.085),(x+g/2,y+s*.02,ze-.105),(x+g*.62,y+s*.02,ze-.085),(x+g-.075,y+s*.02,ze-.045),(x+g-.06,y+s*.02,ze+.0)];b.face(q if s<0 else q[::-1],'gz_ridge')
    if lv<0:return P
    # end ridges running over the rolled top
    for e in(0,1):
        if not tie[e]:continue
        x=(X0+.13) if e==0 else (X1-.13);w2,h2=.13,.23
        for k in range(len(P)-1):
            (y0,z0),(y1,z1),(a0,c0),(a1,c1)=P[k],P[k+1],N[k],N[k+1];t=.02
            A=lambda u,h_,j:(x+u,(y0,y1)[j]+(a0,a1)[j]*h_,(z0,z1)[j]+(c0,c1)[j]*h_)
            sec=[(-w2,-t),(-w2,h2*.72),(-w2*.6,h2),(w2*.6,h2),(w2,h2*.72),(w2,-t)] if lv>1 else [(-w2,-t),(-w2,h2),(w2,h2),(w2,-t)]
            for (u,p),(v,q) in zip(sec,sec[1:]):b.face([A(v,q,0),A(v,q,1),A(u,p,1),A(u,p,0)],'gz_ridge')
        for k,s in((0,-1),(-1,1)):
            y,z=P[k];a,c=N[k];f=[(x-w2,y,z-.1),(x+w2,y,z-.1),(x+w2,y+a*h2,z+c*h2),(x-w2,y+a*h2,z+c*h2)];b.face(f if s<0 else f[::-1],'gz_ridge')
    return P
def rafters(b,X0,X1,y,ye,zp,ze,lv,s=-1,gold=1,step=.27):
    """soffit and two rows of square rafters between the purlin (y, zp) and the eave line ye; s=-1 front, 1 back"""
    f=[(X0,ye,ze-.10),(X0,y,zp),(X1,y,zp),(X1,ye,ze-.10)];b.face(f if s<0 else f[::-1],'gz_wood')
    if lv<1:return
    n=max(2,int((X1-X0)/(step if lv>1 else step*1.9)));L=ye-y;k=(ze-.10-zp)/L;zz=lambda u:zp+k*(u-y);ym=y+L*.52
    for i in range(n):
        x=X0+(X1-X0)*(i+.5)/n
        for a,c,h,w in((y,ym,.085,.042),(ym-L*.06,ye-L*.05,.07,.04)):
            za,zc=zz(a),zz(c);p=[(x-w,c,zc-h),(x+w,c,zc-h),(x+w,c,zc),(x-w,c,zc)];sheet(b,p if s<0 else [p[1],p[0],p[3],p[2]],'fly' if w<.041 else 'shou') if gold==3 else b.face(p if s<0 else p[::-1],('gz_ivory' if w<.041 else 'gz_blue') if gold==2 else 'gz_yel')
            if lv>1:
                for e in(-1,1):q=[(x+e*w,a,za-h),(x+e*w,c,zc-h),(x+e*w,c,zc),(x+e*w,a,za)];b.face(q if (e<0)==(s<0) else q[::-1],'gz_raft')
                q=[(x-w,a,za-h),(x+w,a,za-h),(x+w,c,zc-h),(x-w,c,zc-h)];b.face(q[::-1] if s<0 else q,'gz_raft')
def gable(b,e,X,yf,yb,wf,wb,z0,ze,H,m,lv,of=1,ob=1,th=.42,base=True):
    """hard gable wall with its forward piers (chitou). wf,wb: wall lines front/back; of/ob: open eave there (corbelled pier) or closed brick eave"""
    P=curve(yf,yb,ze,H,TL if lv>0 else TF);top=[(y,z-.12) for y,z in P if wf-.2<y<wb+.2][::-1]
    fr=[(wf-.24,z0),(wf-.24,ze-.62),(wf-.34,ze-.60),(wf-.36,ze-.48),(yf+.10,ze-.14),(yf+.10,ze-.05)] if of else [(wf,z0),(wf,ze-.3),(yf+.05,ze-.1),(yf+.05,ze-.05)]
    bk=[(wb+.24,z0),(wb+.24,ze-.62),(wb+.34,ze-.60),(wb+.36,ze-.48),(yb-.10,ze-.14),(yb-.10,ze-.05)] if ob else [(wb,z0),(wb,ze-.3),(yb-.05,ze-.1),(yb-.05,ze-.05)]
    q=[fr[0]]+bk+top+fr[1:][::-1]  # ccw seen from +x
    with b.at(e*X,0,0,90*e):
        q2=q if e>0 else [(-y,z) for y,z in q][::-1]
        if lv>=0:b.xz(q2,0,th,m)
        else:b.fill([(y,0,z) for y,z in q2],m)
        if lv<0:return
        # curved band (bofeng) under the tile edge, and the shoulder line
        for (a,za),(c,zc) in zip(P,P[1:]):
            if e<0:a,za,c,zc=-c,zc,-a,za
            f=lambda o,d0,d1:b.face([(a,-o,za-d1),(c,-o,zc-d1),(c,-o,zc-d0),(a,-o,za-d0)],'gz_slate')
            f(.05,-.0,.36);b.face([(a,0,za-.36),(c,0,zc-.36),(c,-.05,zc-.36),(a,-.05,za-.36)],'gz_slate');b.face([(a,-.05,za),(c,-.05,zc),(c,-.12,zc),(a,-.12,za)],'gz_slate');b.face([(a,-.12,za-.09),(c,-.12,zc-.09),(c,-.12,zc),(a,-.12,za)],'gz_ridge')
        y0,y1=(wf-.24*of,wb+.24*ob) if e>0 else (-wb-.24*ob,-wf+.24*of)
        if base:b.box(y0-.03,y1+.03,-.05,.0,z0,z0+.75,'granite' if m!='gy_brick' else 'gy_brick','nb')
# ------------------------------------------------------------------ joinery
def joints(b,x0,x1,z0,z1,y,m,lv):
    """courses of the blue-grey painted brick of 古月堂"""
    if lv<2 or m!='gy_brick':return
    n=round((z1-z0)/.085)
    for i in range(1,n):
        z=z0+(z1-z0)*i/n;Q(b,x0,x1,z-.004,z+.004,y-.002,'gy_joint');k=int((x1-x0)/.28)
        for j in range(k):x=x0+.28*(j+.5*(i%2))+.1;x+.004<x1 and Q(b,x-.003,x+.003,z-.081,z-.004,y-.002,'gy_joint')
def lattice(b,x0,x1,z0,z1,y,S,lv,rng,kind=None,mg=0,clear=None):
    """glazed light with lattice bars, in a hole of the frame; y = plane of the frame front; mg: how far the pane reaches behind the frame (level 1 has no reveals)"""
    k=kind or S['kind'];g=S['gl'] if rng.random()<.72 else 'gz_dark';g=clear if clear else g;mg=mg if lv==1 else 0;yg=y+(.028 if mg else .045) if lv>0 else y-.004
    Q(b,x0-mg,x1+mg,z0-mg,z1+mg,yg,g)
    if lv<1:return
    if lv>1:
        for f in([(x0,y,z0),(x0,yg,z0),(x0,yg,z1),(x0,y,z1)],[(x1,yg,z0),(x1,y,z0),(x1,y,z1),(x1,yg,z1)],[(x0,y,z0),(x1,y,z0),(x1,yg,z0),(x0,yg,z0)],[(x0,yg,z1),(x1,yg,z1),(x1,y,z1),(x0,y,z1)]):b.face(f,S['w'])
    w,h=x1-x0,z1-z0;t=.014 if S['paint'] else .011;m=S['lat'];V_=lambda x,a,c:bar(b,x-t,x+t,a,c,yg-.004,.022,m,lv);H_=lambda z,a,c:bar(b,a,c,z-t,z+t,yg-.004,.022,m,lv)
    if k=='g':
        i=.07*min(1,w/.7);xs=[x0+w*.36,x0+w*.64];zm=(z0+z1)/2
        if h<.6:
            H_(z0+i,x0,x1);H_(z1-i,x0,x1);V_(x0+i,z0,z1);V_(x1-i,z0,z1);H_(zm,x0+i,x0+w*.3);H_(zm,x1-w*.3,x1-i);V_(x0+w*.3,z0+i,z1-i);V_(x1-w*.3,z0+i,z1-i);return
        for x in(x0+i,x1-i):V_(x,z0+i*1.3,z1-i*1.3)
        for x in xs:V_(x,z0,z1)
        for z in(z0+i*1.5,z1-i*1.5,zm-.055,zm+.055):H_(z,x0,x1)
        for z in(z0+i*2.6,z1-i*2.6,zm-.13,zm+.13):
            H_(z,x0+i,xs[0]);H_(z,xs[1],x1-i)
        if S['paint'] and lv>1:                              # carved knots where the bars turn
            for x in(x0+i,x1-i,*xs):
                for z in(z0+h*.27,z1-h*.27):b.box(x-.030,x+.030,yg-.030,yg,z-.045,z+.045,m,'n')
            for z in(z0+i*2.05,z1-i*2.05,zm):
                for x in(x0+w*.21,x1-w*.21):b.box(x-.050,x+.050,yg-.030,yg,z-.028,z+.028,m,'n')
    else:
        fw=.06  # green frame, dense lattice above, clear pane with an edge lattice below
        for a,c,e,f in((x0,x1,z0,z0+fw),(x0,x1,z1-fw,z1),(x0,x0+fw,z0+fw,z1-fw),(x1-fw,x1,z0+fw,z1-fw)):bar(b,a,c,e,f,yg-.004,.04,m,lv)
        zm=z0+h*.46 if h>1.1 else z0
        if h>1.1:
            bar(b,x0,x1,zm-.04,zm+.04,yg-.004,.045,m,lv);q=.12
            H_(z0+q+.03,x0,x1);H_(zm-q-.03,x0,x1);V_(x0+q+.02,z0,zm);V_(x1-q-.02,z0,zm)
        a,e=x0+fw,zm+(.04 if h>1.1 else fw);W,Hh=x1-fw-a,z1-fw-e
        if W<.2:V_(a+W/2,e,e+Hh);H_(e+Hh*.3,a,a+W);H_(e+Hh*.7,a,a+W);return
        if Hh<.5:
            n=max(2,round(W/.2));H_(e+Hh/2,a,a+W)
            for i in range(1,n):V_(a+W*i/n,*((e,e+Hh/2) if i%2 else (e+Hh/2,e+Hh)))
            return
        r=max(1,round(Hh/.8));Hh/=r
        for j in range(r):  # stepped lattice: nested frames, broken bars, a clear field in the middle
            o=e+Hh*j;u=min(.11,W*.16);X=lambda t:a+W*t;Z=lambda t:o+Hh*t
            if j:H_(o,a,a+W)
            V_(a+u,o,o+Hh);V_(a+W-u,o,o+Hh);H_(o+u,a,a+W);H_(o+Hh-u,a,a+W)
            for f in(.36,.64):V_(X(f),o+u,o+Hh-u)
            for f in(.30,.70):H_(Z(f),a+u,a+W-u)
            for c,d in((a,X(.36)),(X(.64),a+W)):H_(Z(.5),c,d)
            V_(X(.5),o,Z(.18));V_(X(.5),Z(.82),o+Hh)
def joinery(b,x0,x1,y,z0,zt,kind,S,lv,rng):
    """one bay between columns, facing -y in the plane y, from the floor z0 to zt. kinds: win, door, ydoor, brick, bwin, pass, end"""
    m,W=S['w'],x1-x0
    if kind=='open':return
    if kind in('brick','ybrick'):
        Q(b,x0,x1,z0,zt,y,S['wall']);joints(b,x0,x1,z0,zt,y,S['wall'],lv)
        if kind=='ybrick' and lv>=0:joinery(b,(x0+x1)/2-.95,(x0+x1)/2+.95,y-.02,z0+.0,zt,'ywin',S,lv,rng)
        return
    if kind=='ywin':  # framed window in a painted brick wall
        b.box(x0,x1,y-.05,y+.03,z0+.95,z0+2.62,S['w'],'n') if lv>0 else bar(b,x0,x1,z0+.95,z0+2.62,y,.05,S['w'],lv);lattice(b,x0+.10,x1-.10,z0+1.05,z0+2.52,y-.05-(.05 if lv>0 else 0),S,lv,rng);return
    if kind=='bwin':  # brick wall with one framed window (rear walls)
        w=min(1.5,W*.5);xc=(x0+x1)/2;a,c=xc-w/2,xc+w/2;e,f=z0+1.15,min(z0+2.65,zt-.35)
        b.fill([(x0,y,z0),(x1,y,z0),(x1,y,zt),(x0,y,zt)],S['wall'],[[(a,y,e),(c,y,e),(c,y,f),(a,y,f)]] if lv>=0 else ())
        if lv<0:Q(b,a,c,e,f,y-.01,'gz_dark');return
        d=y+.12
        for q in([(a,y,e),(a,d,e),(a,d,f),(a,y,f)],[(c,d,e),(c,y,e),(c,y,f),(c,d,f)],[(a,y,e),(c,y,e),(c,d,e),(a,d,e)],[(a,d,f),(c,d,f),(c,y,f),(a,y,f)]):b.face(q,'gz_slate')
        if lv>0:b.box(a-.1,c+.1,y-.06,y,e-.12,e,'gz_slate','n');b.box(a-.1,c+.1,y-.04,y,f,f+.13,'gz_slate','n')
        n=2;t=.07;Q(b,a,c,e,f,d,m)
        for i in range(n):p=a+t+(c-a-2*t)*i/n+(t/2 if i else 0);q=a+t+(c-a-2*t)*(i+1)/n-(0 if i==n-1 else t/2);lattice(b,p,q,e+t,f-t,d-(.05 if lv>0 else .0),S,lv,rng)
        return
    door=kind in('door','ydoor');ztr=zt-(.52 if zt-z0>2.75 else .40);dado=.92
    if lv<0:
        Q(b,x0,x1,z0,zt,y,m)
        if door:Q(b,x0+.25,x1-.25,z0+.95,zt-.1,y-.02,S['gl'])
        else:Q(b,x0,x1,z0,z0+dado,y-.02,S['dado']);Q(b,x0+.2,x1-.2,z0+dado+.2,zt-.1,y-.02,S['gl'])
        return
    yf=y-.05  # face of the frames; the frame is a sheet with holes, glass behind it
    H=[]  # lights
    n=(4 if W>2.7 else 2) if door else max(1,round(W/(1.12 if S['kind']=='g' else 1.75)));fr=.10 if door else .15;zb=z0+(.12 if door else dado+.07)
    if kind=='ydoor':
        # fixed side leaves, single glazed door with a transom under the board (古月堂)
        a0,a1=x0+.12,x1-.12;dw=1.05;sw=.17;c=(x0+x1)/2;L=[(a0,c-dw/2-sw-.12),(c+dw/2+sw+.12,a1)]
        for p,q in L:H+=[(p+.06,q-.06,z0+1.05,z0+2.02),(p+.06,q-.06,z0+2.08,zt-.42)]
        H+=[(c-dw/2-sw+.03,c-dw/2-.05,z0+.85,z0+2.15),(c+dw/2+.05,c+dw/2+sw-.03,z0+.85,z0+2.15),(c-dw/2+.12,c+dw/2-.12,z0+.82,z0+2.05),(c-dw/2-sw+.04,c+dw/2+sw-.04,z0+2.27,z0+2.62)]
    else:
        w=(W-fr)/n
        for i in range(n):
            p,q=x0+fr/2+w*i+fr/2,x0+fr/2+w*(i+1)-fr/2
            zl=z0+1.05 if door else zb+.10
            if door and S['kind']=='y':p-=.01;q+=.01
            H.append((p,q,zl,ztr-.10 if S['kind']=='g' or door else zt-.14))
        if S['kind']=='g' or door:
            k=3 if W>2.4 else 2;w2=(W-fr)/k
            for i in range(k):H.append((x0+fr/2+w2*i+fr/2+.02,x0+fr/2+w2*(i+1)-fr/2-.02,ztr+.08,zt-.09))
    H=[h for h in H if h[1]-h[0]>.04 and h[3]-h[2]>.05];zs=z0 if door else z0+dado
    b.fill([(x0,yf,zs),(x1,yf,zs),(x1,yf,zt),(x0,yf,zt)],m,[[(p,yf,e),(q,yf,e),(q,yf,f),(p,yf,f)] for p,q,e,f in H])
    for j_,(p,q,e,f) in enumerate(H):lattice(b,p,q,e,f,yf,S,lv,rng,'g' if S['kind']=='g' else 'y',.045,('gz_pane' if door or j_%3==1 else 'gz_blind') if S['paint'] else None)
    if lv>0:
        b.box(x0,x1,yf-.035,yf,ztr-.05,ztr+.03,m,'n') if S['kind']=='g' or kind=='door' else None
        if door:b.box(x0,x1,yf-.06,yf,z0,z0+.12,m,'nb')
        else:b.box(x0-.02,x1+.02,yf-.08,yf,zs,zs+.07,m,'nb')
    if not door:  # brick dado below the windows
        b.box(x0,x1,y-.13,y,z0,z0+dado,S['dado'],'nb') if lv>0 else Q(b,x0,x1,z0,z0+dado,y-.06,S['dado'])
        joints(b,x0,x1,z0,z0+dado,y-.13,S['dado'],lv)
    elif kind=='door' and lv>0:
        w=(W-fr)/n
        for i in range(n):
            p,q=x0+fr/2+w*i+fr/2,x0+fr/2+w*(i+1)-fr/2;xl=x0+fr/2+w*i
            if i:b.box(xl-.006,xl+.006,yf-.012,yf-.001,z0+.12,ztr-.05,'gz_brown','nbt')
            if S['kind']=='g':
                for e,f in((z0+.17,z0+.235),(z0+.915,z0+.98)):Q(b,p,q,e,e+.016,yf-.004,'gz_gold');Q(b,p,q,f-.016,f,yf-.004,'gz_gold');Q(b,p,p+.016,e,f,yf-.004,'gz_gold');Q(b,q-.016,q,e,f,yf-.004,'gz_gold')
                e,f=z0+.29,z0+.865
                for a,c,u,v in((p,q,e,e+.018),(p,q,f-.018,f),(p,p+.018,e,f),(q-.018,q,e,f)):Q(b,a,c,u,v,yf-.004,'gz_gold')
                sheet(b,[(p,yf-.006,e),(q,yf-.006,e),(q,yf-.006,f),(p,yf-.006,f)],'ruyi')
            else:b.box(p+.02,q-.02,yf-.02,yf,z0+.2,z0+.85,m,'nb')
    elif kind=='ydoor' and lv>0:
        c=(x0+x1)/2
        for p,q in((x0+.18,c-.86),(c+.86,x1-.18)):b.box(p,q,yf-.018,yf,z0+.18,z0+.78,m,'nb');b.box(p,q,yf-.018,yf,z0+.84,z0+.98,m,'nb')
        for xc,w,z1_ in((x0+.18+(c-.86-x0-.18)/2,.30,.78),(x1-.18-(x1-.18-c-.86)/2,.30,.78),(c,.32,.70)):  # pointed arch carved on the panels
            for sg in(-1,1):
                A=[(xc+sg*w,z0+.24),(xc+sg*w,z0+.48),(xc+sg*w*.55,z0+.60),(xc,z0+z1_-.09)]
                for g,k in zip(A,A[1:]):b.tube((g[0],yf-.022,g[1]),(k[0],yf-.022,k[1]),.013,m,4)
        b.box(c-.42,c+.42,yf-.018,yf,z0+.16,z0+.70,m,'nb');b.box(c-.45,c-.41,yf-.07,yf,z0+.92,z0+1.12,'steel','n')
        for x in(c-.525,c+.525):b.box(x-.02,x+.02,yf-.03,yf,z0+.1,z0+2.2,m,'nb')
def fretwork(b,x0,x1,y,z0,z1,lv,sp=True):
    """hanging fretwork below the eave beam: bright red rim, blue and green bars, pale carved spandrels"""
    if lv<1:
        if lv==0:Q(b,x0,x1,z0,z1,y-.02,'gz_blue')
        return
    k='n' if lv<2 else '';r=.028
    for a,c in((z0,z0+2*r),(z1-2*r,z1)):b.box(x0,x1,y-.035,y+.035,a,c,'gz_redb')
    for x in(x0,x1-2*r):b.box(x,x+2*r,y-.035,y+.035,z0+2*r,z1-2*r,'gz_redb','tb')
    n=max(2,round((x1-x0)/.62));w=(x1-x0-4*r)/n;h=z1-z0-4*r;t=.011;D=lambda a,c,e,f,m:b.box(a,c,y-.018,y+.018,e,f,m)
    for i in range(n):
        a=x0+2*r+w*i;e=z0+2*r
        if i:D(a-t,a+t,e,e+h,'gz_grn')
        o=.10*w if lv>1 else 0;D(a+o,a+w-o,e+h*.28,e+h*.28+2*t,'gz_blue');D(a+o,a+w-o,e+h*.72-2*t,e+h*.72,'gz_blue')
        if lv>1:
            D(a,a+w*.10,e+h*.5-t,e+h*.5+t,'gz_grn');D(a+w*.90,a+w,e+h*.5-t,e+h*.5+t,'gz_grn')
            for x in(a+w*.10,a+w*.90):D(x-t,x+t,e,e+h,'gz_blue')
            for x in(a+w*.35,a+w*.65):D(x-t,x+t,e+h*.28+2*t,e+h*.72-2*t,'gz_grn')
    if sp:
        for x,s in((x0,1),(x1,-1)):
            q=[(0,0),(.52,0),(.52,-.05),(.40,-.05),(.40,-.10),(.28,-.10),(.28,-.16),(.14,-.16),(.14,-.24),(0,-.24)];q=[(x+s*u,z0+v) for u,v in q];b.xz(q[::-1] if s>0 else q,y-.022,y+.022,'gz_spand')
            for d in(-1,1):                                    # carved face
                u0,u1,v0,v1=_QT;P=[((x+s*u,y+d*.0235,z0+v),(u0+(u1-u0)*u/.52,v1+(v1-v0)*v/.24)) for u,v in((0,0),(.52,0),(.52,-.05),(.40,-.05),(.40,-.10),(.28,-.10),(.28,-.16),(.14,-.16),(.14,-.24),(0,-.24))]
                for g in((0,1,2,3),(0,3,4,5),(0,5,6,7),(0,7,8,9)):F=[P[i] for i in g];F=F if (s>0)==(d>0) else F[::-1];b.face([f[0] for f in F],'sh_paint',[f[1] for f in F])
def painted(b,x0,x1,y,z0,z1,lv,full=True):
    """Suzhou-style painted eave beams between two columns: green and blue ends with gold lines, red mat board, a pale picture field in the middle"""
    h=z1-z0;w=x1-x0;za,zb=z0+h*.40,z0+h*.58
    b.box(x0,x1,y-.10,y+.10,z0,za,'gz_grn','');b.box(x0,x1,y-.06,y+.06,za,zb,'gz_redb','tb');b.box(x0,x1,y-.10,y+.10,zb,z1,'gz_blue','')
    if lv<1:return
    f=y-.104
    for a,c in((z0,za),(zb,z1)):
        for u,v,m in((.0,.055,'gz_gold'),(.012,.045,'gz_blue' if a==z0 else 'gz_grn'),(.075,.155,'gz_ink2'),(.17,.27,'gz_blue' if a!=z0 else 'gz_grn'),(.285,.30,'gz_gold')):
            if lv<2 and (u,v)==(.0,.055):continue
            if m=='gz_ink2':m='gz_gold' if lv>1 else ('gz_blue' if a==z0 else 'gz_grn')
            for s in(0,1):
                p,q=x0+w*u,x0+w*v
                if s:p,q=x1-w*v,x1-w*u
                Q(b,p,q,a+.02,c-.02,f-(.004 if m=='gz_gold' else .008),m)
                if (u,v)==(.075,.155) and lv>1:
                    Q(b,p+.02,q-.02,a+.045,c-.045,f-.008,'gz_blue');xc,zc=(p+q)/2,(a+c)/2;b.fill([(xc+.05*math.cos(k*math.pi/4),f-.012,zc+.05*math.sin(k*math.pi/4)) for k in range(8)],'gz_ivory')
        for z in(a,c-.018):Q(b,x0,x1,z,z+.018,f-.003,'gz_gold')
    # picture field with a stepped border
    xc=(x0+x1)/2;W=min(w*.21,.95);S=[(W,z1),(W*.93,z0+h*.70),(W*.80,z0+h*.66),(W*.74,z0+h*.36),(W*.58,z0+h*.30),(W*.52,z0+.0)]
    for g,m,o in((1.16,'gz_slate',.012),(1.08,'gz_blue',.016),(1.0,'gz_pic',.020)):
        q=[(xc+u*g,f-o,max(z0,z)) for u,z in S[::-1]];p=[(xc-u*g,f-o,max(z0,z)) for u,z in S];b.fill(p+q,m)
    if lv>1:
        rg=random.Random(int(x0*10));L=[]
        for t in range(26):  # a spray of leaves and blossoms
            u=t/25;x=xc+W*(-.62+1.24*u);z=z0+h*(.50+.22*math.sin(u*5+x0));a=rg.uniform(-.9,.9);r=rg.uniform(.018,.05);z=max(z0+.10+r,min(z1-.05-r,z+rg.uniform(-.09,.09)));k=(math.cos(a),math.sin(a))
            if abs(x-xc)>W*.55 and z<z0+h*.42:continue
            q=[(x+k[0]*u_*r*1.7-k[1]*v_*r*.6,f-.023-.0006*t,z+k[1]*u_*r*1.7+k[0]*v_*r*.6) for u_,v_ in((-1,0),(-.2,-1),(1,0),(-.2,1))];b.fill(q,('gz_grn','gz_slate','gz_blue','gz_stone','gz_wood')[t%5])
def queti(b,x,s,y,z,lv,L=.62):
    """gold-edged blue spandrel bracket under the beam, at column face x going in direction s"""
    if lv<1:return
    q=[(0,0),(L,0),(L*.96,-.07),(L*.78,-.13),(L*.62,-.13),(L*.45,-.2),(L*.30,-.22),(L*.24,-.36),(.0,-.36)];k=lambda g,o:[(x+s*(o+u*g),z+(-o if v<0 else 0)*.0+v*g) for u,v in q]
    p=k(1,0);b.xz(p[::-1] if s>0 else p,y-.03,y+.03,'gz_gold')
    p=[(x+s*(.035+u*.86),z-.035+v*.80) for u,v in q];b.fill([(u,y-.034,v) for u,v in (p[::-1] if s>0 else p)],'gz_blue')
    if lv>1:
        for u,v,r in((.13,-.10,.05),(.30,-.10,.045),(.45,-.075,.03),(.09,-.24,.035)):b.fill([(x+s*u+r*math.cos(t*math.pi/3),y-.038,z+v+r*math.sin(t*math.pi/3)) for t in range(6)],'gz_gold' if r>.04 else 'gz_grn')
def column(b,x,y,z0,z1,m,lv,r=.15):
    n=16 if lv>1 else 8 if lv>0 else 5
    if lv>0:b.lathe([(r*1.55,z0),(r*1.55,z0+.05),(r*1.25,z0+.11)],'gz_stone',n,x,y);b.lathe([(r*1.02,z0+.10),(r,z0+1.2),(r*.94,z1)],m,n,x,y)
    else:b.lathe([(r,z0),(r,z1)],m,n,x,y)
def hang(b,xc,y,z,w,h,s,m,tm,size,font,tilt=.16,edge=None,lv=1):
    """name board leaning forward at the top; y = plane it hangs in front of, z = bottom"""
    b.push(Matrix.Translation((xc,y,z))@Matrix.Rotation(math.atan2(tilt,h),4,'X'))
    b.box(-w/2,w/2,-.05,.0,0,h,edge or m)
    if edge:b.box(-w/2+.05,w/2-.05,-.055,-.049,.05,h-.05,m,'nbtwe')
    if lv>0:text(b,s,0,-.056 if edge else -.05,h/2-size*.36,size,tm,font,.016,1.12)
    b.pop()
    if lv>0:
        for e in(-1,1):b.box(xc+e*w*.34-.025,xc+e*w*.34+.025,y-.02,y+.19,z+.02,z+.07,'gz_wood','n')   # iron rests that hold the board
# ------------------------------------------------------------------ halls
def bays(W,n=None):
    n=n or max(1,2*round((W/3.45-1)/2)+1)
    if n==1:return [W]
    if n%2==0:return [W/n]*n
    k=n-1+1.09;w=W/k;return [w*1.09 if i==n//2 else w for i in range(n)]
def hall2(b,W,D,S=GS,he=3.55,H=None,z0=.35,front=None,back=None,ver=None,bver=None,of=.95,ob=None,lv=None,rng=None,n=None,steps=(),tie=(1,1),fret=None,gab=(1,1),beam='gz_wood',bw=None,verb=None,base=True):
    """hard-gable hall with rolled ridge; centred on the origin, front -y (column line at -D/2, rear wall at D/2).
    he = eave tile height above the floor z0; front/back = one joinery kind per bay; ver/bver = (first bay, last bay, depth) set back behind a veranda"""
    lv=LV if lv is None else lv;rng=rng or random.Random(int(W*100+D*10));bb=bw or bays(W-.7,n);n=len(bb);X=W/2;yf,yb=-D/2,D/2;ze=z0+he;mid=n//2
    front=front or ['door' if i==mid else 'win' for i in range(n)];back=back or [('bwin' if i%2==mid%2 else 'brick') for i in range(n)]
    openb=bver is not None or any(k in('win','door','ydoor') for k in back);ob=(of if openb else .38) if ob is None else ob
    H=H or (D+of+ob)/2*.56;ef,eb=yf-of,yb+ob;zp=ze+.18;zb=ze-.16;xs=[-sum(bb)/2]
    for w in bb:xs.append(xs[-1]+w)
    # platform
    b.box(-X-.12,X+.12,yf-.62,yb+(.62 if openb else .12),0 if base else z0-.2,z0,'granite','b')
    roofj(b,X,ef,eb,ze,H,S,lv,tie=tie)
    for e,g,t in((-1,gab[0],tie[0]),(1,gab[1],tie[1])):
        if g:gable(b,e,X,ef,eb,yf,yb,z0,ze,H,S['wall'],lv,1,int(openb))
        elif lv>=0:   # end against another hall: closed too, its roof may be higher than what it meets
            with b.at(e*X,0,0,90*e):b.fill([(y*e,0,z-.02) for y,z in curve(ef,eb,ze,H,TL if lv>0 else TF)][::-e],S['wall'])
    for side in(0,1):
        # each side is drawn as a front facing -y; the rear is turned round
        K=front if side==0 else back[::-1];V_=ver if side==0 else bver;opn=side==0 or openb;o=of if side==0 else ob;B_=bb if side==0 else bb[::-1];X_=[-x for x in xs][::-1] if side else xs
        with b.at(0,0,0,180*side):
            y0=-D/2
            if opn:rafters(b,-X-.05,X+.05,y0,y0-o,zp,ze,lv,-1,3 if S['paint'] else 1);Q(b,-X,X,ze+.03,zp+.01,y0,'gz_wood')   # closes the slit over the eave beam
            else:
                f=[(-X,y0,ze-.34),(X,y0,ze-.34),(X,y0-o,ze-.10),(-X,y0-o,ze-.10)];b.face(f,'gz_slate');
            zt=ze-(.62 if V_ or opn else .34)
            for i in range(n):
                a,c=X_[i],X_[i+1];v=V_ and V_[0]<=i<=V_[1];y=y0+(V_[2] if v else 0)
                rc=.14 if opn else 0
                a2,c2=(a+rc*.6 if i else a-.0),(c-rc*.6 if i<n-1 else c)
                joinery(b,a if not opn else a2,c if not opn else c2,y+.02,z0,zt if opn else ze-.34,K[i],S,lv,rng)
                if not opn:continue
                # beams: eave beam between columns
                if beam=='paint':painted(b,a+.1,c-.1,y0,ze-.62,ze+.05,lv)
                else:
                    if lv>=0:b.box(a,c,y0-.07,y0+.09,ze-.62,ze-.30,beam);b.box(a,c,y0-.045,y0+.05,ze-.30,ze+.06,beam,'tb')
                    else:Q(b,a,c,ze-.62,ze+.05,y0-.05,beam)
                if v:
                    if fret and lv>=0:fretwork(b,a+.14,c-.14,y0,ze-.62-fret,ze-.62,lv)
                    # wall above the joinery, veranda ceiling
                    Q(b,a,c,zt,zp,y+.02,S['w']);b.face([(a,y0+.05,zp-.02),(a,y+.02,zp-.02),(c,y+.02,zp-.02),(c,y0+.05,zp-.02)],'gz_wood')
                    if lv<0:continue
                    for j,s in((i,1),(i+1,-1)):  # returns where the veranda ends against a closed bay
                        if (j==V_[0] and j>0 and s==1) or (j==V_[1]+1 and j<n and s==-1):
                            x=X_[j]+s*.02;ym=[(x,y0-.05,z0),(x,y+.02,z0),(x,y+.02,zp),(x,y0-.05,zp)];b.face(ym if s>0 else ym[::-1],S['wall'])
                            if True:  # door into the end bay, with a frosted panel above
                                yc=(y0+y)/2;f=[(x+s*.02,y0+.22,z0),(x+s*.02,y-.12,z0),(x+s*.02,y-.12,z0+2.15),(x+s*.02,y0+.22,z0+2.15)];b.face(f if s>0 else f[::-1],S['w']);f=[(x+s*.027,y0+.3,z0+2.25),(x+s*.027,y-.2,z0+2.25),(x+s*.027,y-.2,z0+3.0),(x+s*.027,y0+.3,z0+3.0)];b.face(f if s>0 else f[::-1],'gz_panel')
            if opn:
                b.tube((-X+.3,y0,ze-.04),(X-.3,y0,ze-.04),.12,beam if beam!='paint' else 'gz_wood',8 if lv>1 else 5) if lv>0 else None
                for i in range(n+1):
                    x=X_[i]
                    if lv>=0 or V_:column(b,x,y0,z0,ze-.30,S['col'],lv,.16 if D>7.6 else .135)
                    if V_ and V_[0]<=i<=V_[1]+1:column(b,x,y0+V_[2],z0,zt,S['col'],lv,.13) if lv>=0 else None
                    if lv>0 and S['paint']:  # painted heads: picture block on the beam end, collar round the column, key-pattern wings on both beams (ShuiMu_Tsinghua.jpg)
                        b.box(x-.20,x+.20,y0-.27,y0+.17,ze-.40,ze-.06,'gz_blue','s');sheet(b,[(x-.20,y0-.27,ze-.40),(x+.20,y0-.27,ze-.40),(x+.20,y0-.27,ze-.06),(x-.20,y0-.27,ze-.06)],'box1' if i%2 else 'box2')
                        N=16 if lv>1 else 8;b.lathe([(.158,ze-.60),(.164,ze-.59),(.164,ze-.41),(.158,ze-.40)],'gz_blue',N,x,y0)
                        for k in range(N//2):
                            t0,t1=[math.pi*(1+q/(N//2)) for q in(k,k+1)];c0,c1=[(x+.168*math.cos(t),y0+.168*math.sin(t)) for t in(t0,t1)];sheet(b,[(*c0,ze-.60),(*c1,ze-.60),(*c1,ze-.40),(*c0,ze-.40)],'collar',0,(k/(N//2),(k+1)/(N//2)))
                        for s in(-1,1):
                            for l,z0_,z1_,o in((.50,ze-.32,ze-.02,.128),(.42,ze-.625,ze-.345,.078)):q=[(x+s*.155,y0-o,z0_),(x+s*l,y0-o,z0_),(x+s*l,y0-o,z1_),(x+s*.155,y0-o,z1_)];sheet(b,q if s>0 else [q[1],q[0],q[3],q[2]],'wing',int(s<0));b.box(min(q[0][0],q[1][0]),max(q[0][0],q[1][0]),y0-o+.001,y0-.04,z0_,z1_,'gz_wood','ns')
                    elif lv>0:
                        b.box(x-.17,x+.17,y0-.2,y0+.17,ze-.42,ze-.14,'gz_blue');b.box(x-.12,x+.12,y0-.215,y0-.2,ze-.38,ze-.18,'gz_yel' if S['kind']=='g' else 'gz_grn','n')
                        for s in(-1,1):b.box(x+s*.18,x+s*.44,y0-.085,y0-.07,ze-.60,ze-.10,'gz_grn','n');b.box(x+s*.22,x+s*.40,y0-.092,y0-.085,ze-.56,ze-.36,'gz_yel' if S['kind']=='g' else 'gz_blue','n') if lv>1 else None
            for j in (steps if side==0 else (verb or ())):
                a,c=X_[j],X_[j+1];r=max(1,round(z0/.16))
                for k in range(r-1):h=z0*(k+1)/r;b.box(a+.2,c-.2,y0-.62-.32*(r-1-k),y0-.62,z0*k/r,h,'granite','nb')
    return dict(ze=ze,H=H,xs=xs,X=X,yf=yf,yb=yb)
# ------------------------------------------------------------------ placement in world coordinates
GA=3.9;GC=(-119.9,-77.6)   # axis frame of the compound: origin and turn
def inworld(s):
    """builder of building s switched to world coordinates (pop when done)"""
    s.b.push(Matrix.Rotation(-math.radians(s.A),4,'Z')@Matrix.Translation((-s.cx,-s.cy,0)));return s.b
def comp(s):b=inworld(s);b.push(Matrix.Translation((*GC,0))@Matrix.Rotation(math.radians(GA),4,'Z'));return b
def toC(x,y):c,s=math.cos(math.radians(GA)),math.sin(math.radians(GA));x-=GC[0];y-=GC[1];return x*c+y*s,-x*s+y*c
def toW(x,y):c,s=math.cos(math.radians(GA)),math.sin(math.radians(GA));return GC[0]+x*c-y*s,GC[1]+x*s+y*c
# ------------------------------------------------------------------ marble terrace
def post(b,x,y,z,lv,h=1.02):
    b.box(x-.10,x+.10,y-.10,y+.10,z,z+h,'gz_marble','b')
    if lv>0:b.lathe([(.07,z+h),(.10,z+h+.03),(.10,z+h+.045),(.072,z+h+.06),(.095,z+h+.08),(.098,z+h+.12),(.085,z+h+.13),(.10,z+h+.145),(.10,z+h+.19),(.088,z+h+.20),(.10,z+h+.215),(.10,z+h+.26),(.088,z+h+.27),(.098,z+h+.285),(.092,z+h+.32),(.05,z+h+.345),(0,z+h+.35)] if lv>1 else [(.09,z+h),(.105,z+h+.25),(0,z+h+.28)],'gz_marble',12 if lv>1 else 6,x,y)
def panel(b,p,q,z0,z1,lv):
    """balustrade panel between two post centres (world of b), z at both ends"""
    L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
    with b.at(p[0],p[1],0,a):
        x0,x1=.10,L-.10;zz=lambda x:z0+(z1-z0)*x/L;P=lambda u,v:(x0+(x1-x0)*u,zz(x0+(x1-x0)*u)+v)
        out=[P(0,.12),P(1,.12),P(1,.86),P(0,.86)];H=[]
        if lv>1:
            for c,w in((.22,.095),(.5,.12),(.78,.095)):
                H.append([P(c+w*math.cos(t*math.pi/5)*(1+.18*math.cos(5*t)),.49+.085*math.sin(t*math.pi/5)) for t in range(10)])
        elif lv>0:H=[[P(.16,.34),P(.84,.34),P(.84,.50),P(.16,.50)]]
        if lv>=0:b.xz(out,-.05,.05,'gz_marble',H)
        else:b.xz(out,-.05,.05,'gz_marble')
        if lv>0:
            for e,f,d in((0,.14,.09),(.78,.92,.075)):b.xz([P(0,e),P(1,e),P(1,f),P(0,f)],-d,d,'gz_marble')
        if lv>1:
            for s in(-1,1):
                for e,f in((.20,.215),(.33,.345),(.62,.635),(.72,.735)):
                    y=s*.054;g=[(*P(.06,e)[:1],y,P(.06,e)[1]),(P(.94,e)[0],y,P(.94,e)[1]),(P(.94,f)[0],y,P(.94,f)[1]),(P(.06,f)[0],y,P(.06,f)[1])];b.face(g if s<0 else g[::-1],'gz_stone')
def drum(b,p,d,z,lv,slope=0,L=1.0):
    """scroll and drum stone closing a balustrade; p = post centre, d = direction (degrees)"""
    if lv<0:return
    with b.at(p[0],p[1],0,d):
        n=14 if lv>1 else 7;f=lambda x,v:(x,z+slope*x+v);r=.27;cx=.42
        q=[f(.10,0),f(L,0),f(L,.16),f(L*.9,.22)]+[(cx+r*math.cos(t),z+slope*cx+.36+r*math.sin(t)) for t in [(-.25+1.0*i/n)*math.pi for i in range(n+1)]]+[f(.10,.62)];b.xz(q,-.075,.075,'gz_marble')
        if lv>1:
            for s in(-1,1):
                for rr,o in((.21,.095),(.10,.11)):
                    c=[(cx+rr*math.cos(t*math.pi/8),s*o,z+slope*cx+.36+rr*math.sin(t*math.pi/8)) for t in range(16)];b.fill(c if s<0 else c[::-1],'gz_marble')
                    for i in range(16):g=[(c[i][0],s*.075,c[i][2]),(c[(i+1)%16][0],s*.075,c[(i+1)%16][2]),c[(i+1)%16],c[i]];b.face(g if s<0 else g[::-1],'gz_marble')
def terrace(b,xc,yw,lv,D=8.4,zt=.42,zw=-.62):
    """white marble terrace over the pond; yw = front edge of the hall platform, +y = towards the water"""
    X,P=8.83,1.5;y1=yw+D;W=2.66/2+.17
    with b.at(xc,0,0,0):
        # body: granite courses under a projecting marble slab
        b.box(-X-.02,X+.02,yw,y1+.02,zw-.5,zt-.2,'granite','bt');b.box(-X-.16,X+.16,yw,y1+.16,zt-.2,zt,'gz_marble','')
        if lv>0:b.box(-X-.03,X+.03,yw,y1+.03,-.17,-.155,'gz_stone','tb')
        b.face([(-X+.25,yw+.02,zt+.006),(X-.25,yw+.02,zt+.006),(X-.25,y1-.25,zt+.006),(-X+.25,y1-.25,zt+.006)],'g_brick_dark' if lv>-1 else 'gz_floor')
        F=[(-X+.02+i*P,y1) for i in range(6)];G=[(X-.02-i*P,y1) for i in range(6)];S1=[(-X+.02,y1-1.42*i) for i in range(3)];S2=[(X-.02,y1-1.42*i) for i in range(3)]
        for L in(F,G,S1,S2):
            for i,(p,q) in enumerate(zip(L,L[1:])):panel(b,p,q,zt,zt,lv)
            for p in L[(1 if L in(S1,S2) else 0):]:post(b,*p,zt,lv)
        for L in(S1,S2):drum(b,L[-1],-90,zt,lv)
        # stair to the water
        n=6;r=(zt+.46)/n;t=.33;x0=abs(F[-1][0])-.12;y=y1+.16;run=n*t
        b.box(-x0-.5,x0+.5,y,y+run+.75,zw-.4,-.46,'gz_stone','b')
        for i in range(1,n):b.box(-x0+.1,x0-.1,y,y+t*(n-i),zt-r*(i+1),zt-r*i,'gz_stone','bs') if i<n else None
        for s in(-1,1):
            x=s*(x0+.12)
            with b.at(x,y,0,90 if s>0 else 90):b.xz([(0,-.46),(run+.12,-.46),(run+.12,-.40),(0,zt)],-.14,.14,'gz_marble')
            sl=-(zt+.42)/run;a,c=(x,y1),(x,y+run*.55);panel(b,a,c,zt,zt+sl*run*.55,lv);post(b,*c,zt+sl*run*.55-.05,lv,.98);drum(b,c,90,zt+sl*run*.55,lv,sl*.72,.95)
        # side steps down to the paths along the shore
        for s in(-1,1):
            ya,yb=yw+.15,yw+2.2;x=s*(X+.16)
            for i in range(2):b.box(x,x+s*.34*(2-i),ya,yb,0,zt*(i+1)/3,'gz_stone','b')
            q=(s*(X-.02),yw-.0+.12)
            if lv>0:post(b,q[0],q[1]+.05,zt,lv);drum(b,(q[0],q[1]+.05),0 if s>0 else 180,zt,lv,-.30,1.25)
def couplet(b,x,y,z0,z1,s,lv,r=.17):
    """white curved board on the front of a column, with a vertical line"""
    n=6;P=[(x+(r+.03)*math.sin(t)*1.12,y-(r+.03)*math.cos(t)) for t in [(-1+2*i/n)*1.25 for i in range(n+1)]]
    for p,q in zip(P,P[1:]):b.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],'gz_ivory')
    b.fill([(*p,z1) for p in P],'gz_ivory');b.fill([(*p,z0) for p in P][::-1],'gz_ivory')
    if lv>0:                                              # the page needs the words too
        h=(z1-z0-.24)/len(s)
        for i,c in enumerate(s):text(b,c,x,y-r-.036,z1-.13-h*(i+.86),h*.86,'ink',KAI,.012 if lv>1 else .004)
def gongzi(s):
    lv=s.lv;b=comp(s);rg=s.rng;ax=.8
    # ---- back hall: 7 bays, 5-bay veranda to the pond. Turned so that its front looks north
    D=9.6;yc=16.4-D/2;bw=[3.7,3.7,3.7,4.05,3.7,3.7,3.7];W=sum(bw)+.7;z0=.92      # floor two low steps above the terrace (b_shuimu)
    with b.at(ax,yc,0,180):
        h=hall2(b,W,D,PSN,4.35,3.45,z0,['win','win','win','door','win','win','win'],['bwin','win','win','door','win','win','bwin'],(1,5,1.75),None,1.15,.95,lv,rg,bw=bw,fret=.40)
        yv=-D/2;x=bw[3]/2
        if lv>=0:
            hang(b,0,yv-.20,z0+3.735,2.02,.58,'華清木水','gz_ivory','ink',.385,XING,.27,None,lv)
            couplet(b,-x,yv,z0+.18,z0+3.42,'檻外山光歷春夏秋冬萬千變幻都非凡境'[::1] if False else '窗中雲影任東西南北去來澹蕩洵是仙居',lv);couplet(b,x,yv,z0+.18,z0+3.42,'檻外山光歷春夏秋冬萬千變幻都非凡境',lv)
            if lv>0:
                for e in(-1,1):b.fill([(e*.67+u,yv-.262,z0+3.735+v) for u,v in((0,-.05),(.045,.0),(.02,.06),(0,.09),(-.02,.06),(-.045,.0))],'ink')      # leaf-shaped iron rests of the board
                for i in range(1,7):b.box(h['xs'][i]-.045,h['xs'][i]+.045,yv-.30,yv-.15,z0+3.47,z0+3.60,'gz_brown')                             # small lamps on the columns
                if lv>1:
                    for i,c in enumerate('殷兆鏞謹書'):text(b,c,-x-.135,yv-.158,z0+1.98-.085*i,.075,'ink',KAI,.004)
    b_shuimu.terrace(b,ax,16.4,lv)                       # terrace over the pond with its stairs: measured from four photos
    # ---- link and front hall
    ys=-7.9;Ds=9.8;yn=ys+Ds/2;ylk=yc-D/2
    with b.at(ax,(yn+ylk)/2,0,90):hall2(b,ylk-yn+.2,7.2,GS,3.75,2.5,.6,['win','win'],['win','win'],None,None,.8,.8,lv,rg,n=2,tie=(0,0),gab=(0,0))
    with b.at(ax,ys,0,0):h=hall2(b,26.2,Ds,GS,4.25,3.5,.6,['win','win','win','door','win','win','win'],['bwin','win','brick','brick','brick','win','bwin'],(1,5,1.7),None,1.1,.95,lv,rg,steps=(3,),bw=[3.6,3.6,3.6,3.9,3.6,3.6,3.6],fret=.38)
    # galleries of the middle court (1933-45 plan): side corridors from the front hall to the second row
    for x in(-13.6,15.2):gallery(b,(x,ys-Ds/2+3.4),(x,-37.2),lv)
    b.pop();b.pop()
def gallery(b,p,q,lv,w=2.0,he=2.75):
    """open covered way: red-green square posts on both sides, fretwork, low rolled roof"""
    L=math.dist(p,q);a=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));n=max(1,round(L/2.6));z0=.28;ze=z0+he
    with b.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,a):
        X=L/2;b.box(-X,X,-w/2-.3,w/2+.3,0,z0,'granite','b');roofj(b,X,-w/2-.55,w/2+.55,ze,1.05,GS,lv,tie=(0,0))
        for e in(-1,1):
            P=curve(-w/2-.55,w/2+.55,ze,1.05,TL)
            with b.at(e*X,0,0,90*e):b.fill([(y*e,0,z-.02) for y,z in P][::-1 if e>0 else 1],'gz_wood')
        for sd in(0,1):
            with b.at(0,0,0,180*sd):
                y=-w/2;rafters(b,-X,X,y,y-.55,ze+.14,ze,lv);b.box(-X,X,y-.05,y+.05,ze-.26,ze+.1,'gz_wood','')
                for i in range(n+1):
                    x=max(-X+.08,min(X-.08,-X+L*i/n));b.box(x-.07,x+.07,y-.07,y+.07,z0,ze-.26,'gz_grn','tb') if lv>=0 else None
                    if i<n and lv>0:
                        fretwork(b,-X+L*i/n+.08,-X+L*(i+1)/n-.08,y,ze-.60,ze-.26,lv,False)
                        b.box(-X+L*i/n+.08,-X+L*(i+1)/n-.08,y-.14,y+.14,z0+.44,z0+.5,'gz_redb','')
        b.face([(-X,-w/2,ze+.13),(-X,w/2,ze+.13),(X,w/2,ze+.13),(X,-w/2,ze+.13)],'gz_wood')
# ------------------------------------------------------------------ main gate
_lion={};LS='g_concrete_smooth'
def lionmesh(lv):
    """seated guardian lion, facing -y, feet on z=0, 1.62 m high; blended balls -> polygon list"""
    if lv in _lion:return _lion[lv]
    mb=bpy.data.metaballs.new('l');mb.resolution=mb.render_resolution=.045 if lv>1 else .075 if lv>0 else .13;mb.threshold=.55;o=bpy.data.objects.new('l',mb);bpy.context.collection.objects.link(o)
    def e(x,y,z,rx,ry,rz,neg=False):
        k=mb.elements.new(type='ELLIPSOID');k.co=(x,y,z);k.radius=1.0;k.size_x,k.size_y,k.size_z=rx*1.32,ry*1.32,rz*1.32;k.stiffness=3;k.use_negative=neg
    S=lambda *a:[e(s*a[0],*a[1:]) for s in(-1,1)]
    e(0,.30,.36,.38,.40,.36);e(0,.05,.62,.36,.33,.42);e(0,-.14,.80,.34,.26,.30)                 # rump, trunk, chest
    S(.29,.34,.24,.15,.32,.25);S(.33,.02,.07,.11,.22,.08)                                           # haunches, hind feet
    S(.24,-.27,.42,.135,.15,.42);S(.25,-.40,.075,.145,.18,.09)                                     # forelegs, paws
    e(0,-.08,1.24,.34,.31,.29);e(0,.02,1.06,.35,.29,.27);e(0,-.38,1.20,.21,.15,.075);e(0,-.30,1.02,.19,.17,.055);S(.10,-.46,1.17,.09,.075,.06);e(0,-.50,1.25,.095,.07,.05) # head, mane, muzzle, jaw, nose
    S(.13,-.37,1.375,.10,.06,.04);S(.31,-.14,1.38,.05,.05,.09);e(0,-.12,1.45,.20,.20,.12)          # brows, ears, crown
    e(-.24,-.50,.15,.15,.15,.15)                                                                    # ball under one paw
    bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(d))
    zs=[v.co.z for v in me.vertices];z0,z1=min(zs),max(zs);k=1.62/(z1-z0)
    F=[[(me.vertices[v].co.x*k,me.vertices[v].co.y*k,(me.vertices[v].co.z-z0)*k) for v in p.vertices] for p in me.polygons];bpy.data.objects.remove(o);bpy.data.meshes.remove(me);bpy.data.metaballs.remove(mb);_lion[lv]=F;return F
def lion(b,x,y,mir,lv,turn=0):
    """marble lion on its carved plinth"""
    m=LS
    with b.at(x,y,0,turn):
        a,c=.72,1.0
        for e,z0,z1 in((0,0,.16),(-.09,.24,.56),(0,.64,.80)):b.box(-a-e,a+e,-c-e,c+e,z0,z1,m,'b' if z0==0 else '')
        for z0,z1,p,q in((.16,.24,0,-.09),(.56,.64,-.09,0)):
            P=[(-a-p,-c-p),(a+p,-c-p),(a+p,c+p),(-a-p,c+p)];R_=[(-a-q,-c-q),(a+q,-c-q),(a+q,c+q),(-a-q,c+q)]
            for i in range(4):j=(i+1)%4;b.face([(*P[i],z0),(*P[j],z0),(*R_[j],z1),(*R_[i],z1)],m)
        if lv>0:  # cloth with hanging corners over the plinth
            for r,w,d in((0,a,c),(90,c,a),(180,a,c),(270,c,a)):
                with b.at(0,0,0,r):
                    y=-d-.012;b.fill([(-w*.52,y,.80),(0,y,.33),(w*.52,y,.80)],m);b.fill([(-w*.40,y-.012,.80),(0,y-.012,.45),(w*.40,y-.012,.80)],'gz_stone')
                    for s in(-1,1):
                        for u in(.62,.84):b.fill([(s*w*u+.075*math.cos(t*math.pi/4),-d+.082,.40+.075*math.sin(t*math.pi/4)) for t in range(8)],'gz_stone')
        with b.at(0,.10,.80,0):
            for f in lionmesh(max(-1,min(lv,2)) if lv>0 else 0):
                q=[(p[0]*mir,p[1],p[2]) for p in f];b.face(q if mir>0 else q[::-1],m,None,True)
            if lv<1:return
            n=10 if lv>1 else 5
            N=190 if lv>1 else 80;g=math.pi*(3-math.sqrt(5))
            for i in range(N):  # tight curls all over the mane, the face left free
                z=1-2*(i+.5)/N;r=math.sqrt(1-z*z);d=V((r*math.cos(i*g),r*math.sin(i*g),z))
                if d.y<-.30 and d.z<.62 or d.z<-.86 or d.y<-.62:continue
                p=V((d.x*.375,-.02+d.y*.36,1.20+d.z*.375));b.ball(.056 if lv>1 else .085,*p,m,7 if lv>1 else 5)
                if lv>1:q=p+d*.045;b.ball(.024,*q,m,5)
            for x,z,k in((0,.93,.062),(-.06,.98,.05),(.06,.98,.05),(0,.85,.045)):b.ball(k,x,-.455,z,m,7)
            for e in(-1,1):
                b.ball(.047,e*.125,-.405,1.305,m,n);b.ball(.022,e*.13,-.447,1.300,'gz_slate',6);b.ball(.034,e*.05,-.575,1.235,m,6)
                for x0,y0,z0,w in((.22*e,-.50,.055,.06),(.35*e,-.16,.05,.055)):
                    for t in range(4):b.ball(w*.72,x0+(t-1.5)*w*.95,y0-.055,z0,m,8 if lv>1 else 5)
            b.box(-.17,.17,-.47,-.30,1.075,1.115,'gz_dark','n')
            for t in range(6):x=-.125+.05*t;b.box(x-.017,x+.017,-.485,-.46,1.085,1.125,m,'n')
            for t in range(9):a=math.radians(200+140*t/8);b.ball(.034,.30*math.cos(a),-.10+.30*math.sin(a),.915-.05*abs(math.sin(a)),m,6)
            b.ball(.075,0,-.42,.80,m,n);b.box(-.05,.05,-.44,-.40,.55,.74,m)
def pot(b,x,y,z,rg,lv,R_=.50):
    """glazed ribbed jar with a round evergreen of long drooping leaves"""
    b.lathe([(.30,z),(.31,z+.03),(.21,z+.04),(.22,z+.09),(.28,z+.26),(.335,z+.40),(.345,z+.47),(.32,z+.50),(.35,z+.53),(.35,z+.56),(.29,z+.56),(.28,z+.50),(.0,z+.50)],'gz_pot',20 if lv>1 else 9,x,y)
    c=z+.54+R_*.72
    if lv<1:b.ball(R_*.95,x,y,c,'gz_leaf',6);return
    if lv>1:
        for k in range(20):a=k*math.pi/10;b.tube((x+.225*math.cos(a),y+.225*math.sin(a),z+.10),(x+.342*math.cos(a),y+.342*math.sin(a),z+.42),.012,'gz_pot',4)
    b.ball(R_*.72,x,y,c,'gz_leaf',8)
    for _ in range(1100 if lv>1 else 170):
        u,v=rg.uniform(-.92,1),rg.uniform(0,6.283);r=R_*rg.uniform(.74,1.0);k=math.sqrt(1-u*u);d=V((k*math.cos(v),k*math.sin(v),u*.85));p=V((x,y,c))+d*r;t=d.cross(V((rg.uniform(-1,1),rg.uniform(-1,1),rg.uniform(-1,1)))).normalized();t=(t*.55+d*.8+V((0,0,-.25))).normalized();w=t.cross(d+V((.01,.02,.03))).normalized()*(.030 if lv>1 else .07);l=.12 if lv>1 else .2
        q=[p,p+t*l*.45-w,p+t*l,p+t*l*.45+w];b.face(q if (q[1]-q[0]).cross(q[3]-q[0]).dot(d)>0 else q[::-1],'gz_leaf' if rg.random()<.55 else 'gz_leaf2')
def coping(b,L,h,lv,w=.42,rows=2):
    """tiled saddle on a wall that runs along x 0..L, with stepped brick courses below; both faces"""
    for i in range(rows):o=.20+.045*(i+1);b.box(0,L,-o,o,h-.08*(rows-i),h-.08*(rows-i-1),GK if i%2 else 'gz_slate','')
    H=.30;b.face([(0,-w,h),(L,-w,h),(L,0,h+H),(0,0,h+H)],'gz_pan');b.face([(L,w,h),(0,w,h),(0,0,h+H),(L,0,h+H)],'gz_pan')
    for s in(-1,1):f=[(0,s*w,h),(0,s*.25,h),(L,s*.25,h),(L,s*w,h)];b.face(f if s<0 else f[::-1],'gz_slate')
    for x in(0,L):f=[(x,-w,h),(x,0,h+H),(x,w,h)];b.face(f if x==0 else f[::-1],'gz_slate')
    if lv>0:
        n=max(2,round(L/.215));g=L/n
        for i in range(n):
            x=g*(i+.5);sec=[(-.055,0),(-.034,.05),(.034,.05),(.055,0)] if lv>1 else [(-.06,0),(0,.06),(.06,0)]
            for s in(-1,1):
                for (u,p),(v,q) in zip(sec,sec[1:]):
                    f=[(x+v,s*w,h+q),(x+v,0,h+H+q),(x+u,0,h+H+p),(x+u,s*w,h+p)];b.face(f if s<0 else f[::-1],'gz_tile')
                q=[(x+.06*math.cos(t*math.pi/4),s*(w+.015),h+.005+.06*math.sin(t*math.pi/4)) for t in range(8)];b.face(q if s<0 else q[::-1],'gz_ridge')
                if lv>1 and i<n-1:q=[(x+.05,s*(w+.01),h),(x+g/2,s*(w+.01),h-.085),(x+g-.05,s*(w+.01),h)];b.face(q if s<0 else q[::-1],'gz_ridge')
        if lv>1:
            for i in range(int(L/.13)):
                for s in(-1,1):x=.13*(i+.5);b.box(x-.035,x+.035,s*.20,s*(.235+.045*rows),h-.08*rows-.07,h-.08*rows,'gz_slate','')
    b.box(0,L,-.09,.09,h+H-.03,h+H+.12,'gz_ridge','b')
def ywall(b,p,q,h,lv,m=GK,gate=None,wins=(),low=None,door=None,t=.2):
    """yard wall from p to q with tiled coping. gate=(x,'moon'), wins=[(x,shape)], low=(height, material) other colour of the upper part, door=(x,w,h,mat)"""
    L=math.dist(p,q)
    with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
        H=[];up=low[1] if low else m
        if gate:H.append([(gate[0]+1.05*math.cos(-math.pi/2+math.pi/16+k*math.pi/16*15/15),1.13+1.05*math.sin(-math.pi/2+math.pi/16+k*math.pi/16)) for k in range(31)])
        for x,sh in wins:
            c=1.52
            if sh=='fan':P=[(x+r*math.cos(a),c-.55+r*math.sin(a)) for r,A in((.85,(60,75,90,105,120)),(.42,(120,90,60))) for a in map(math.radians,A)]
            elif sh=='gourd':P=[(x+(.24+.07*math.cos(2*a))*math.cos(a)*.95,c+.36*math.sin(a)) for a in [k*math.pi/8 for k in range(16)]]
            elif sh=='hex':P=[(x+.33*math.cos(a),c+.33*math.sin(a)) for a in [k*math.pi/3+math.pi/6 for k in range(6)]]
            elif sh=='peach':P=[(x+.33*math.cos(a)*(1 if math.sin(a)<.6 else .8),c+.33*math.sin(a)+(.07 if abs(math.sin(a)-1)<.01 else 0)) for a in [k*math.pi/7+math.pi/14 for k in range(14)]]
            else:P=[(x+.32*math.cos(a),c+.32*math.sin(a)) for a in [k*math.pi/8 for k in range(16)]]
            H.append(P)
        if lv<0:H=[]
        z=low[0] if low else 0
        if low:b.box(0,L,-t-.03,t+.03,0,z,m,'b')
        if gate:out=rect(0,L,0,h)
        b.xz(rect(0,L,z,h),-t,t,up,H,'gz_slate')
        if lv>0:
            for i,P in enumerate(H):  # moulded frames
                cx=sum(x for x,_ in P)/len(P);cz=sum(v for _,v in P)/len(P);k=1.10 if i or not gate else 1.10;O=[(cx+(x-cx)*k+(0),cz+(v-cz)*k) for x,v in P]
                for s in(-1,1):
                    y=s*(t+.03)
                    for a in range(len(P)):
                        c=(a+1)%len(P);f=[(*P[a][:1],y,P[a][1]),(P[c][0],y,P[c][1]),(O[c][0],y,O[c][1]),(O[a][0],y,O[a][1])];b.face(f[::-1] if s<0 else f,'gz_slate');g=[(O[a][0],y,O[a][1]),(O[c][0],y,O[c][1]),(O[c][0],s*t,O[c][1]),(O[a][0],s*t,O[a][1])];b.face(g[::-1] if s<0 else g,'gz_slate')
        if door:
            x,w,dh,dm=door
            for s in(-1,1):b.box(x-w/2-.12,x+w/2+.12,s*(t+.05),s*t,0,dh+.12,'gz_slate','b');b.box(x-w/2,x+w/2,s*(t+.07),s*(t+.05),0,dh,dm,'b')
        coping(b,L,h,lv)
def screen(b,p,q,h,lv,panels):
    """splayed screen wall: brick with framed fields of diagonal tiles; panels = [(x0,x1)]"""
    L=math.dist(p,q)
    with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
        b.box(0,L,-.24,.24,0,h,GK,'bt');b.box(-.02,L+.02,-.28,.28,0,.32,GK,'b')
        for x0,x1 in panels:
            y=-.24;z0,z1=.72,h-.42
            if lv>=0:
                Q(b,x0,x1,z0,z1,y-.005,'gz_field')
                for a,c,e,f in((x0-.13,x0,z0-.05,z1+.1),(x1,x1+.13,z0-.05,z1+.1),(x0-.13,x1+.13,z1,z1+.12)):b.box(a,c,y-.06,y,e,f,'gz_slate','n')
                for x in(x0-.065,x1+.065):b.box(x-.12,x+.12,y-.10,y,z0-.15,z0-.05,'gz_slate','n')
            if lv>0:
                s=.40;k=0;W=x1-x0;Hh=z1-z0
                for sg in(-1,1):  # joints of the diagonal tiles
                    u=-Hh if sg>0 else 0
                    while u<(W if sg>0 else W+Hh):
                        a=[u,0];c=[u+Hh,Hh] if sg>0 else [u-Hh,Hh]
                        def cut(p,q):
                            t0,t1=0,1;d=q[0]-p[0]
                            for lim,s_ in((0,1),(W,-1)):
                                f0,f1=s_*(p[0]-lim),s_*(q[0]-lim)
                                if f0<0 and f1<0:return None
                                if f0<0:t0=max(t0,f0/(f0-f1))
                                if f1<0:t1=min(t1,f0/(f0-f1))
                            return (t0,t1) if t1-t0>.02 else None
                        t=cut(a,c)
                        if t:
                            P=[(x0+a[0]+(c[0]-a[0])*v,z0+Hh*v) for v in t];n=.006*1.4;b.face([(P[0][0]-n,y-.009,P[0][1]),(P[0][0]+n,y-.009,P[0][1]),(P[1][0]+n,y-.009,P[1][1]),(P[1][0]-n,y-.009,P[1][1])],'gz_slate')
                        u+=s*1.414
        coping(b,L,h,lv,.46,3)
def wpanel(b,x0,x1,z0,z1,y,lv):
    """whitewashed field with a double black line"""
    Q(b,x0,x1,z0,z1,y-.006,'gz_panel')
    if lv<1:return
    for o,t in((0,.05),(.085,.02)):
        for a,c,e,f in((x0+o,x1-o,z0+o,z0+o+t),(x0+o,x1-o,z1-o-t,z1-o),(x0+o,x0+o+t,z0+o,z1-o),(x1-o-t,x1-o,z0+o,z1-o)):Q(b,a,c,e,f,y-.009,'ink')
def gate_hall(s):
    lv=s.lv;b=comp(s);rg=s.rng;S=GS;ax=.7;z0=.32;he=3.35;ze=z0+he;D=7.4;yf=-77.0;bw=[3.05,3.6,3.05];W=sum(bw)+1.5;X=W/2;H=2.45;of=1.0;ob=.95
    PLAIN['gz_leaf2']=((.115,.155,.085),.7,0);PLAIN['gz_field']=((.098,.095,.092),.9,0)
    with b.at(ax,yf+D/2,0,0):
        y0,y1=-D/2,D/2;xs=[-sum(bw)/2,-bw[1]/2,bw[1]/2,sum(bw)/2];zp=ze+.18;yd=y0+3.15
        b.box(-X-.1,X+.1,y0-.55,y1+.5,0,z0,'granite','b');b.box(-X-.35,X+.35,y0-.95,y0-.55,0,.16,'gz_stone','b')
        # stone ramp in the middle
        r=2.6;w=2.15;ya=y0-.55;b.face([(-w,ya-r,.012),(w,ya-r,.012),(w,ya,z0+.004),(-w,ya,z0+.004)],'granite')
        for e in(-1,1):f=[(e*w,ya-r,0),(e*w,ya,0),(e*w,ya,z0+.004),(e*w,ya-r,.012)];b.face(f if e>0 else f[::-1],'gz_stone')
        roofj(b,X,y0-of,y1+ob,ze,H,S,lv,.27)
        for e in(-1,1):gable(b,e,X,y0-of,y1+ob,y0,y1,z0,ze,H,GK,lv,1,1,.75)
        for sd in(0,1):
            with b.at(0,0,0,180*sd):
                rafters(b,-X-.05,X+.05,y0,y0-(of if sd==0 else ob),zp,ze,lv,gold=2)
                for i in range(3):
                    if lv>=0:painted(b,xs[i]+.13,xs[i+1]-.13,y0,ze-.62,ze+.06,lv) if sd==0 or lv>0 else b.box(xs[i],xs[i+1],y0-.1,y0+.1,ze-.62,ze+.06,'gz_grn','')
                    else:Q(b,xs[i],xs[i+1],ze-.62,ze+.06,y0-.1,'gz_grn')
                    if sd==1 and lv>0:fretwork(b,xs[i]+.14,xs[i+1]-.14,y0,ze-.98,ze-.62,lv)
                b.tube((-X+.8,y0,ze+.13),(X-.8,y0,ze+.13),.11,'gz_wood',6) if lv>0 else None
                for x in xs:
                    column(b,x,y0,z0,ze-.55,S['col'],lv,.155)
                    if lv>0:b.lathe([(.158,ze-.72),(.163,ze-.70),(.163,ze-.55),(.158,ze-.53)],'gz_blue',16,x,y0);b.box(x-.17,x+.17,y0-.19,y0+.17,ze-.55,ze-.16,'gz_blue');b.box(x-.12,x+.12,y0-.20,y0-.19,ze-.50,ze-.2,'gz_ivory','n')
        # inner door wall, 3.15 m behind the columns
        zt=zp-.02;A,C=xs[1],xs[2]
        for sd in(0,1):
            with b.at(0,yd,0,180*sd):
                for a,c in((-X+.74,A),(C,X-.74)):
                    Q(b,a,c,z0,zt,-.15,GK)
                    if sd==0:wpanel(b,a+.28,c-.24,z0+1.08,z0+2.72,-.15,lv)
        # red door frame with open leaves
        dw,dh=1.92,2.30;dz=z0+.30
        for sd in(0,1):
            with b.at(0,yd,0,180*sd):
                f=-.10;P=[(A,z0),(C,z0),(C,zt),(A,zt)];hole=[(-dw/2,dz),(dw/2,dz),(dw/2,dz+dh),(-dw/2,dz+dh)];b.fill([(x,f,z) for x,z in P],'gz_red',[[(x,f,z) for x,z in hole]])
                if lv>0:
                    for a,c in((A+.16,-dw/2-.20),(dw/2+.20,C-.16)):
                        for e,g in((z0+.30,z0+1.02),(z0+1.10,z0+1.32),(z0+1.40,z0+2.62)):
                            for p,q,u,v in((a,c,e,e+.018),(a,c,g-.018,g),(a,a+.018,e,g),(c-.018,c,e,g)):Q(b,p,q,u,v,f-.003,'gz_gold')
                    for x0,x1,e,g in((-dw/2-.15,-dw/2,z0,dz+dh+.15),(dw/2,dw/2+.15,z0,dz+dh+.15),(-dw/2,dw/2,dz+dh,dz+dh+.15),(A,C,dz+dh+.15,dz+dh+.28),(-dw/2,dw/2,z0,dz)):b.box(x0,x1,f-.05,f,e,g,'gz_wood','n')
                    for x in(A,C):b.box(x-.17 if x<0 else x-.02,x+.02 if x<0 else x+.17,f-.06,f,z0,zt,'gz_red','nbt')
        for q in([(-dw/2,-.10,dz),(-dw/2,.10,dz),(-dw/2,.10,dz+dh),(-dw/2,-.10,dz+dh)],[(dw/2,.10,dz),(dw/2,-.10,dz),(dw/2,-.10,dz+dh),(dw/2,.10,dz+dh)],[(-dw/2,-.10,dz),(dw/2,-.10,dz),(dw/2,.10,dz),(-dw/2,.10,dz)],[(-dw/2,.10,dz+dh),(dw/2,.10,dz+dh),(dw/2,-.10,dz+dh),(-dw/2,-.10,dz+dh)]):b.face([(x,yd+y,z) for x,y,z in q],'gz_wood')
        if lv>=0:
            for e in(-1,1):
                b.box(e*(dw/2+.01),e*(dw/2+.07),yd+.12,yd+.12+.95,z0+.04,dz+dh,'gz_red','');b.box(e*(dw/2+.18)-.14,e*(dw/2+.18)+.14,yd-.42,yd+.32,z0,z0+.22,'gz_stone','b')
            for i in range(4):
                x=(-.72+.48*i);q=[(x+.10*math.cos(t*math.pi/3),yd-.27,dz+dh+.24+.10*math.sin(t*math.pi/3)) for t in range(6)];b.fill(q,'gz_gold')
                for t in range(6):c,d=q[t],q[(t+1)%6];b.face([(c[0],yd-.1,c[2]),(d[0],yd-.1,d[2]),d,c],'gz_blue')
            hang(b,0,yd-.12,dz+dh+.36,1.9,.66,'園華清','ink','gz_gold',.60,XING,.07,'gz_brown',lv)
        # whitewashed fields on the inner faces of the gables; ceiling
        for e in(-1,1):
            with b.at(e*(X-.75),(y0+yd)/2,0,-90*e):wpanel(b,-1.15,1.05,z0+1.08,z0+2.72,-.004,lv)
        b.face([(-X+.7,y0+.1,zt),(-X+.7,y1-.1,zt),(X-.7,y1-.1,zt),(X-.7,y0+.1,zt)],'gz_wood')
        if lv>0:
            for x in xs[1:3]:b.box(x-.11,x+.11,y0+.1,yd-.1,ze-.55,ze-.22,'gz_red','');b.box(x-.11,x+.11,yd+.1,y1-.1,ze-.55,ze-.22,'gz_red','')
        for e in(-1,1):pot(b,e*(bw[1]/2+.05),y0-.42,z0,rg,lv)
        if lv>0:  # reading desk to the right of the door
            x=2.75;b.box(x-.75,x+.75,yd-1.0,yd-.45,z0+.72,z0+.76,'wood_eave')
            for u in(-.65,.65):
                for v in(-.95,-.5):b.box(x+u-.02,x+u+.02,yd+v-.02,yd+v+.02,z0,z0+.72,'iron','tb')
    # lower ranges on both sides, then the splayed screens and the lions
    for e in(-1,1):
        L=9.5
        with b.at(ax+e*(X+L/2-.02),yf+1.95+5.4/2,0,0):hall2(b,L,5.4,S,3.38,1.75,.32,['win']*3,['win','door','win'],None,None,.85,.7,lv,rg,n=3,gab=(int(e<0),int(e>0)),tie=(int(e<0),int(e>0)))
        p=(ax+e*(X-.02),yf-.30);q=(p[0]+e*2.05,p[1]-.02);r=(q[0]+e*4.35,q[1]-2.75)
        if e>0:screen(b,p,q,2.72,lv,[(.42,1.62)]);screen(b,q,r,2.72,lv,[(.55,4.55)])
        else:screen(b,q,p,2.72,lv,[(.42,1.62)]);screen(b,r,q,2.72,lv,[(.60,4.60)])
    b.pop();b.pop()
# ------------------------------------------------------------------ other halls of the compound
def rects(s):q=ortho(s.fp);X=[p[0] for p in q];Y=[p[1] for p in q];return min(X),max(X),min(Y),max(Y)
def put(s,x0,x1,y0,y1,face,front=None,back=None,he=3.15,z0=.35,**k):
    """hall over a footprint rectangle in the building frame; the eaves reach the footprint edge. face 0 S, 180 N, 90 E, -90 W"""
    w,d=(x1-x0,y1-y0) if face in(0,180) else (y1-y0,x1-x0);o=k.get('of',.8);W=w-.15;D=d-(1.0 if k.get('ver') is None else .7)
    b=s.b.at((x0+x1)/2,(y0+y1)/2,0,face);k.setdefault('steps',());n=len(front) if front else None
    r=hall2(b,W,D,k.pop('S',GS),he+.05*D,None,z0,front,back,lv=s.lv,rng=s.rng,n=n,**k);b.pop();return r
WN=['win','door','win'];W5=['win','win','door','win','win'];W7=['win']*3+['door']+['win']*3
def second(s):  # the hall between the front and the middle court: a way through with doors on both sides
    b=comp(s)
    with b.at(.8,-39.4,0,0):hall2(b,17.6,7.6,GS,3.65,2.5,.45,W5,W5,(1,3,1.3),(1,3,1.3),.95,.95,s.lv,s.rng,bw=[3.25,3.35,3.7,3.35,3.25],fret=.36,steps=(2,),verb=(2,))
    for x0,x1 in((-13.6,-8.1),(9.7,15.2)):gallery(b,(x0,-38.2),(x1,-38.2),s.lv)
    b.pop();b.pop()
def wing(face,y0=None,y1=None):
    def f(s):
        a,c,e,g=rects(s);e=e if y0 is None else y0;g=g if y1 is None else y1;put(s,a,c,e,g,face,W5,ver=(1,3,1.2),of=.85,fret=.34,steps=(2,),back=['brick','bwin','brick','bwin','brick'])
    return f
def row1(face,front=W5,back=None,**k):
    def f(s):a,c,e,g=rects(s);put(s,a,c,e,g,face,front,back,**k)
    return f
def pondhouse(s):  # beside the white wall: brick end bay, then red windows towards the pond (seen)
    x0,x1,y0,y1=rects(s);put(s,x0-1.0,x1,y0+.8,y1+1.0,180,['brick','win','win'],['bwin','door','bwin'],he=3.75,z0=.45,of=.95)
def ell154(s):
    k=dict(he=3.75,z0=.45,of=.95);put(s,-16.9,14.3,11.4,18.6,180,['win']*7,['bwin','win','win','door','win','win','bwin'],**k)
    put(s,-17.0,-11.2,-8.2,11.6,90,['win','win','door','win','win'],steps=(2,));put(s,-13.2,9.6,-16.1,-8.7,0,W5,['bwin','brick','bwin','brick','bwin'],ver=(1,3,1.2),fret=.34,steps=(2,))
def ell155(s):
    put(s,-14.2,6.0,-.5,6.6,0,W5,ver=(1,3,1.2),fret=.34,steps=(2,));put(s,6.3,15,-9.5,-.5,-90,WN);put(s,6.4,14.6,-.3,6.6,0,['win','win'],['bwin','brick'],tie=(1,1))
def ell156(s):
    put(s,-8.7,8.0,6.1,13.3,0,W5,ver=(1,3,1.2),fret=.34,steps=(2,));put(s,8.1,14.9,-8.6,5.6,-90,W5,steps=(2,));put(s,8.6,14.9,6.3,13.3,0,['win','win'],['brick','bwin']);put(s,-10,7.7,-16.8,-9.4,180,W5,['bwin','brick','bwin','brick','bwin'],steps=(2,));put(s,8.1,14.9,-16.8,-9.1,-90,['win','win'])
def ell159(s):
    put(s,6.6,14.1,-8.8,20.3,-90,['win','win','win','door','win','win','win','win']);put(s,-9.3,6.0,1.3,8.1,0,W5,['bwin','brick','bwin','brick','bwin'],steps=(2,));put(s,-11.9,14.1,-15.8,-9.2,180,W7,['bwin','brick','bwin','brick','bwin','brick','bwin'],steps=(3,))
# ------------------------------------------------------------------ yard walls (world coordinates)
MOON=[((-153,-151.8),(-153.4,-139.4)),((-153.4,-118.6),(-153.2,-131.4)),((-105.4,-113),(-98.9,-112.6))]
YW=[((-153,-151.8),(-129.8,-151.2)),((-134,-134),(-131.7,-134)),((-133.6,-115),(-130.6,-115)),((-135.9,-88),(-132.6,-87.6)),((-73.8,-111.2),(-73,-113.7)),((-174.2,-123.7),(-173.5,-137.6)),((-159,-90.8),(-159.2,-93.6)),((-155.2,-138),(-153.4,-139.4)),((-98.8,-150.6),(-96.4,-150.9)),((-155.2,-117),(-153.4,-118.6))]
def yards():
    b=B('gongzi_walls');lv=LV
    for p,q in MOON:L=math.dist(p,q);ywall(b,p,q,2.35,lv,gate=(L/2,1))
    for p,q in YW:ywall(b,p,q,2.35,lv)
    return coursed(b).build()
def pondwalls():
    b=B('gongzi_pond_walls');lv=LV
    ywall(b,toW(-18.6,15.0),toW(-12.62,15.0),2.3,lv,GK,low=(.72,'gz_white'),wins=[(1.0,'peach'),(2.2,'hex'),(3.45,'gourd'),(4.75,'fan')])
    ywall(b,toW(14.22,14.4),toW(49.2,14.4),2.25,lv,door=(6.2,1.0,2.0,'gz_teal'));ywall(b,toW(49.2,14.4),toW(49.2,10.5),2.25,lv)
    return coursed(b).build()
# ------------------------------------------------------------------ 古月堂
def gutang(s):
    lv=s.lv;b=s.b;rg=s.rng;S=YS
    def H_(x,y,W,D,r,**k):
        with b.at(x,y,0,r):return hall2(b,W,D,S,k.pop('he',3.35),k.pop('H',None),k.pop('z0',.30),lv=lv,rng=rg,n=len(k['front']),**k)
    # main court (east): five-bay hall with a three-bay veranda, wings with the same scheme
    v=dict(ver=(1,3,1.35),steps=(1,2,3),beam='gy_red');five=['win','win','ydoor','win','win']
    h=H_(18.2,7.3,21.6,7.4,0,front=['ybrick','win','ydoor','win','ybrick'],back=['bwin','brick','bwin','brick','bwin'],bw=[4.0,4.15,4.4,4.15,4.2],he=3.45,H=2.55,**v)
    with b.at(18.2,7.3-3.7+1.35,0,0):hang(b,0,-.16,.30+2.55,1.62,.62,'堂月古','ink','gz_gold',.50,XING,.05,None,lv)
    H_(4.6,-4.9,14.2,5.6,90,front=five,back=['brick','bwin','brick','bwin','brick'],he=3.15,**v);H_(28.0,-4.9,14.2,5.4,-90,front=five,back=['brick','bwin','brick','bwin','brick'],he=3.15,**v)
    # west court: narrow row, and the L of 1973 along its west and south sides
    H_(-10.2,7.6,20.4,6.6,0,front=['win','win','ydoor','win','win'],back=['bwin','brick','bwin','brick','bwin'],he=3.2,steps=(2,),beam='gy_red')
    H_(-16.2,-7.6,17.6,7.4,90,front=['win','win','ydoor','win','win'],back=['bwin']*5,he=3.25,steps=(2,),beam='gy_red');H_(-5.2,-14.2,13.6,5.0,180,front=['win','ydoor','win','win'],back=['bwin']*4,he=3.05,steps=(1,),beam='gy_red')
    # walls round the main court and the hanging-flower gate in the south wall
    y=-14.6;gx=17.0;m='gy_brick'
    for p,q in(((1.9,y),(gx-1.75,y)),((gx+1.75,y),(30.6,y)),((30.6,y),(30.6,-12.1)),((1.6,3.4),(6.6,3.4)),((7.2,2.6),(7.2,3.5))):ywall(b,p,q,2.3,lv,m)
    chuihua(b,gx,y,lv)
def chuihua(b,x,y,lv):
    """small gate with hanging lotus posts"""
    with b.at(x,y,0,0):
        z0=.3;b.box(-2.0,2.0,-1.35,1.35,0,z0,'granite','b');b.box(-1.2,1.2,-1.75,-1.35,0,.15,'granite','b');ze=z0+3.05;roofj(b,1.95,-1.55,1.55,ze,1.15,GS,lv,tie=(1,1))
        for e in(-1,1):
            with b.at(e*1.95,0,0,90*e):P=curve(-1.55,1.55,ze,1.15,TL);b.fill([(yy,0,z-.03) for yy,z in P][::-1],'gz_wood');b.fill([(yy,.03,z-.03) for yy,z in P],'gz_wood')
        for sd in(0,1):
            with b.at(0,0,0,180*sd):
                rafters(b,-1.9,1.9,-.95,-1.55,ze+.15,ze,lv);painted(b,-1.6,1.6,-.98,ze-.50,ze+.08,lv) if lv>=0 else None
                for e in(-1,1):
                    if lv>=0:b.box(e*1.62-.08,e*1.62+.08,-1.06,-.90,ze-.85,ze+.08,'gz_grn','');b.lathe([(.02,ze-1.18),(.10,ze-1.08),(.13,ze-.98),(.08,ze-.90),(.10,ze-.85)],'gz_redb',8,e*1.62,-.98)
        for e in(-1,1):b.box(e*1.45-.12,e*1.45+.12,-.12,.12,z0,ze+.1,'gy_red','b');b.box(e*1.62-.06,e*1.62+.06,-1.0,1.0,ze-.62,ze-.42,'gy_red','')
        b.box(-1.35,1.35,-.08,.08,z0+2.35,ze+.1,'gy_red','')
        for e in(-1,1):b.box(e*1.33 if e<0 else .80,-.80 if e<0 else 1.33,-.06,.06,z0,z0+2.35,'gy_red','');b.box(e*.86-.04,e*.86+.04,.06,.88,z0+.1,z0+2.3,'gy_grn','')
        b.box(-.80,.80,-.05,.05,z0,z0+.16,'gy_red','b')
# ------------------------------------------------------------------ 甲所, 丙所: tiled roofs with deep concrete fascias
PLAIN.update(js_tile=((.21,.195,.175),.85,0),js_conc2=((.40,.385,.35),.85,0),bs_brick=((.10,.105,.112),.85,0),bs_rock=((.36,.335,.28),.9,0))
CC='g_concrete_smooth'
def groof(b,x0,x1,y0,y1,z,sl,ov,ax,tile,fm,lv,fh=.48,ends=(1,1),wall=GB,go=.45):
    """gable roof on a rectangle with a deep fascia; z = underside of the eave, ridge along ax; ends: gable shown at low/high end"""
    r=0 if ax=='x' else 90;W,D=((x1-x0),(y1-y0)) if ax=='x' else ((y1-y0),(x1-x0))
    with b.at((x0+x1)/2,(y0+y1)/2,0,r):
        X,Y=W/2,D/2;e0=-X-(go if ends[0] else 0);e1=X+(go if ends[1] else 0);zt=z+fh;h=(Y+ov)*sl
        for s in(0,1):
            with b.at(0,0,0,180*s):
                a,c=(e0,e1) if s==0 else (-e1,-e0);yy=-Y-ov;b.face([(a,yy,zt),(c,yy,zt),(c,0,zt+h),(a,0,zt+h)],tile)
                b.face([(a,yy,z),(c,yy,z),(c,yy,zt+.02),(a,yy,zt+.02)],fm);b.face([(a,yy,z),(a,-Y,z),(c,-Y,z),(c,yy,z)],fm)
                if lv>0:
                    st=.225 if lv>1 else .55;n=int((c-a)/st);w=.075 if lv>1 else .16;hh=.055
                    for i in range(n):
                        x=a+(c-a)*(i+.5)/n;sec=[(-w,0),(-w*.5,hh),(w*.5,hh),(w,0)] if lv>1 else [(-w,0),(0,hh),(w,0)]
                        for (u,p),(v,q) in zip(sec,sec[1:]):b.face([(x+v,yy-.05,zt-.05*sl+q),(x+v,0,zt+h+q),(x+u,0,zt+h+p),(x+u,yy-.05,zt-.05*sl+p)],tile)
                        b.face([(x+u,yy-.05,zt-.05*sl+p) for u,p in sec],tile)
                    b.box(a,c,yy-.05,yy,zt-.12,zt-.02,fm,'n')
        for s,g in((-1,ends[0]),(1,ends[1])):
            if not g:   # end against another roof: plain closing wall
                with b.at(s*X,0,0,90*s):b.fill([(-Y-ov,0,z),(Y+ov,0,z),(Y+ov,0,zt),(0,0,zt+h),(-Y-ov,0,zt)],wall)
                continue
            with b.at(s*X,0,0,90*s):
                if lv>=0:
                    for d in(-1,1):   # closed end of the boxed eave: cheek and return
                        u,v=d*(Y+ov),d*Y;k=zt-.38;f=[(u,-go,z),(v,-go,z),(v,-go,k+ov*sl),(u,-go,k)];b.face(f if d<0 else f[::-1],fm);f=[(v,-go,z),(v,0,z),(v,0,k+ov*sl),(v,-go,k+ov*sl)];b.face(f if d<0 else f[::-1],fm)
                b.fill([(-Y,0,z-.02),(Y,0,z-.02),(Y,0,zt+ov*sl-.06),(0,0,zt+h-.06),(-Y,0,zt+ov*sl-.06)],wall)
                for d in(-1,1):  # sloping concrete barge
                    A=(d*(Y+ov),zt+.03);C=(0,zt+h+.03);t=.42;f=[(A[0],-go,A[1]-t),(C[0],-go,C[1]-t),(C[0],-go,C[1]),(A[0],-go,A[1])];b.face(f if d<0 else f[::-1],fm)
                    f=[(A[0],-go,A[1]-t),(A[0],0,A[1]-t),(C[0],0,C[1]-t),(C[0],-go,C[1]-t)];b.face(f if d<0 else f[::-1],fm)
                    f=[(A[0],-go,A[1]),(C[0],-go,C[1]),(C[0],-go+.16,C[1]),(A[0],-go+.16,A[1])];b.face(f if d<0 else f[::-1],fm)
        if lv>=0:b.tube((e0+.05,0,zt+h+.02),(e1-.05,0,zt+h+.02),.12,tile,6)
def pane2(b,x0,x1,z0,z1,y,fr,cols,lv,tr=None,glass='glass',t=.035):
    Q(b,x0,x1,z0,z1,y if lv>=0 else -.015,glass)
    if lv<0:return
    for i in range(cols+1):x=x0+(x1-x0)*i/cols;bar(b,max(x-t,x0),min(x+t,x1),z0,z1,y-.002,.05,fr,lv)
    for z in(z0+t,z1-t)+((z0+(z1-z0)*tr,) if tr else ()):bar(b,x0,x1,z-t,z+t,y-.002,.045,fr,lv)
def holed(b,x0,x1,z0,z1,ops,m,y=0,d=.18,rm=None):
    """wall strip with rectangular openings and reveals"""
    if LV<0:Q(b,x0,x1,z0,z1,y,m);return
    ops=sorted(o for o in ops if o[0]>x0 and o[1]<x1);x=x0
    for a,c,e,f in ops:
        Q(b,x,a,z0,z1,y,m);x=c
        if e>z0+1e-4:Q(b,a,c,z0,e,y,m)
        if f<z1-1e-4:Q(b,a,c,f,z1,y,m)
        for q in([(a,y,e),(a,y+d,e),(a,y+d,f),(a,y,f)],[(c,y+d,e),(c,y,e),(c,y,f),(c,y+d,f)],[(a,y+d,f),(c,y+d,f),(c,y,f),(a,y,f)],[(a,y,e),(c,y,e),(c,y+d,e),(a,y+d,e)]):b.face(q,rm or m)
    Q(b,x,x1,z0,z1,y,m)
def blocks(s,L,wallf):
    """L: rectangles (x0,x1,y0,y1,opts); wallf draws one wall in its own frame, told where windows are free"""
    for k,(x0,x1,y0,y1,o) in enumerate(L):
        for side,(px,py,r,W) in dict(s=(x0,y0,0,x1-x0),e=(x1,y0,90,y1-y0),n=(x1,y1,180,x1-x0),w=(x0,y1,-90,y1-y0)).items():
            a=math.radians(r);dx,dy=math.cos(a),math.sin(a);free=lambda x:not any(j!=k and q[0]-.3<px+dx*x+dy*.5<q[1]+.3 and q[2]-.3<py+dy*x-dx*.5<q[3]+.3 for j,q in enumerate(L))
            with s.b.at(px,py,0,r):wallf(s,W,o,side,free)
def jwall(s,W,o,side,free):
    b,lv,rg=s.b,s.lv,s.rng;n2=o.get('st',2);door=o.get('door') if o.get('door') and o['door'][0]==side else None;n=max(1,round((W-.8)/3.7));w=(W-.8)/n;cs=[.4+w*(i+.5) for i in range(n)];cs=[x for x in cs if free(x-1) and free(x+1)]
    dx=door[1] if door else -99;za=1.45;zb=3.72;ze=o['ze'];ok=lambda x:abs(x-dx)>3.1
    lo=[(x-min(1.25,w*.36),x+min(1.25,w*.36),za,zb) for x in cs if ok(x)] if W>3 else []
    if door:lo.append((dx-1.75,dx+1.75,.62,3.55))
    Q(b,0,W,0,.62,0,CC);holed(b,0,W,.62,za,[(a,c,e,f if f<za else za) for a,c,e,f in lo if e<za],CC,0,.2) if door else Q(b,0,W,.62,za,0,CC)
    holed(b,0,W,za,3.85,[(a,c,max(e,za),f) for a,c,e,f in lo],GB,0,.2)
    for a,c,e,f in lo:
        if e<1:continue
        pane2(b,a,c,e,f,.18,'frame_dark',2,lv,.62)
        if lv>0 and rg.random()<.5:Q(b,a+.1,a+.55,e+.1,f-.1,.172,'gz_curt')
    if n2==1:
        Q(b,0,W,3.85,ze,0,CC);return
    zs=4.55
    if lv>=0:
        b.box(0,W,-.16,0,3.85,4.18,CC,'n');b.box(-.0,W,-.34,0,4.18,zs-.28,CC,'n')
        f=[(0,-.34,zs-.28),(W,-.34,zs-.28),(W,-.30,zs+.04),(0,-.30,zs+.04)];b.face(f,'js_slate');b.face([(0,-.30,zs+.04),(W,-.30,zs+.04),(W,0,zs+.06),(0,0,zs+.06)],CC)
        for x,d in((0,1),(W,-1)):f=[(x,0,zs-.28),(x,-.34,zs-.28),(x,-.30,zs+.04),(x,0,zs+.06)];b.face(f if d>0 else f[::-1],CC)   # ends of the ledge
        if lv>1:
            k=int(W/.13)
            for i in range(k):
                x=W*i/k;t=rg.random();Q(b,x+.006,x+W/k-.006,zs-.27,zs+.03,-.343,('gz_slate','js_slate','gz_stone',CC)[int(t*4)])
        for i in range(n+1):
            x=.4+w*i
            if ok(x) and free(x):b.box(max(0,x-.17),min(W,x+.17),-.13,0,0,3.85,CC,'nbt')
    else:Q(b,0,W,3.85,zs,-.01,CC)
    up=[(x-.95,x+.95,zs+.06,zs+1.34) for x in cs];holed(b,0,W,zs,ze,up,GB,0,.18,'gz_white')
    for a,c,e,f in up:
        pane2(b,a,c,e,f,.15,'frame_dark',2,lv,None,'glass',.05)
        if lv>0:
            for p,q,u,v in((a-.15,a,e,f+.15),(c,c+.15,e,f+.15),(a,c,f,f+.15)):b.box(p,q,-.05,0,u,v,'white','n')
            if rg.random()<.45:x=c+.60;b.box(x-.38,x+.38,-.36,-.06,zs+.08,zs+.60,'acbox','n');b.face([(x-.08+.2*math.cos(t*math.pi/4),-.364,zs+.34+.2*math.sin(t*math.pi/4)) for t in range(8)],'grille')
    if lv>0:
        for x in(.3,W-.3):
            if free(x):b.tube((x,-.42,.1),(x,-.42,ze),.055,'pipe',6)
def jiasuo(s):
    lv=s.lv;b=s.b
    T=('js_tile',CC)
    L=[(11.7,21.1,3.2,23.4,dict(ze=6.55,ax='y',door=('e',8.0))),(-6.3,11.5,12.4,24.6,dict(ze=6.2,ax='x')),(10.2,39.7,-20.7,-7.0,dict(ze=6.55,ax='x')),(-10.9,10.0,-17.2,-6.3,dict(ze=6.2,ax='x')),(-29.5,-12.4,-7.9,-1.5,dict(ze=6.2,ax='x')),(-29.5,-11.1,-16.9,-10.6,dict(ze=6.2,ax='x'))]
    F=[(12.4,20.6,-7.0,3.2,4.2),(-29.3,-11.2,-10.6,-7.9,5.2),(-6.3,11.5,24.6,28.7,4.0),(-30.8,-17.3,12.4,26.8,4.3),(-17.3,-6.3,12.6,23.4,4.0),(-12.4,-11.0,-7.9,-6.3,4.2)]
    al=[(*q[:4],q[4]) for q in L]+[(*q[:4],dict(ze=q[4],st=1)) for q in F]
    blocks(s,al,jwall)
    for x0,x1,y0,y1,o in L:groof(b,x0,x1,y0,y1,o['ze'],.30,.85,o['ax'],*T,lv)
    for x0,x1,y0,y1,z in F:
        b.box(x0-.1,x1+.1,y0-.1,y1+.1,z-.05,z+.3,CC,'t');b.face([(x0-.1,y0-.1,z+.3),(x1+.1,y0-.1,z+.3),(x1+.1,y1+.1,z+.3),(x0-.1,y1+.1,z+.3)],'roof_pale')
        if lv>0:s.clutter(R(x0,x1,y0,y1),z+.3,3)
    # dark hipped kitchen block to the south
    s.mass(R(5.3,21.1,-31.6,-21.6),[3.5],GB,[style(bay=3.2,w=1.5,h=1.5,sill=1.0,cols=3,rows=1,fr='frame_dark',sm=CC,lint=None)],('hip',.28,'roof_dark',.6,None,CC),pl=.4)
    # entrance porch on the east side
    with b.at(21.1,3.2+8.0,0,90):
        z0=.62;D=2.75
        b.box(-3.6,3.6,-D-.35,0,0,z0,'granite','b');b.box(-1.7,1.7,-D+.1,-.02,z0,z0+.012,'gz_carpet','b')
        for i in range(3):b.box(-1.75,1.75,-D-.35-.33*(3-i),-D-.35,z0*i/4,z0*(i+1)/4,'gz_stone','nb')
        for e in(-1,1):
            x=e*2.1
            with b.at(x,-D-.35,0,90):b.xz([(-1.32,0),(0,0),(0,z0+.02),(-.12,z0+.02),(-1.32,.10)],-.34,.34,'gz_stone')
            b.box(e*2.12-.22,e*2.12+.22,-D-.05,-D+.42,z0,4.05,'js_black','b');b.box(e*2.12-.27,e*2.12+.27,-D+.42,0,3.72,4.3,CC,'')
            u,v=(-7.4,-3.6) if e<0 else (3.6,11.2)
            if lv>=0:b.box(u,v,-1.5,-1.34,0,.50,'granite','b');b.box(u,u+.16,-1.34,-.17,0,.50,'granite','b');b.box(v-.16,v,-1.34,-.17,0,.50,'granite','b');b.face([(u+.16,-1.34,.42),(v-.16,-1.34,.42),(v-.16,-.17,.42),(u+.16,-.17,.42)],'soil')
        b.box(-2.35,2.35,-D-.02,-D+.36,4.05,4.55,CC,'')
        for e in(-1,1):b.box(e*1.88 if e>0 else -1.88+0,e*1.05,-D+.0,-D+.2,3.62,3.78,CC,'');b.box(e*1.05-.08,e*1.05+.08,-D+.0,-D+.2,3.62,4.05,CC,'')
        b.box(-1.88,1.88,-D+.02,-D+.18,3.88,4.05,CC,'')
        # deep fascia, hipped tile roof
        X=2.95;Y=D+.80;z=4.45;fh=.62;b.box(-X,X,-Y,-.0,z,z+fh,CC,'t');h=.92;q=[(-X,-Y),(X,-Y),(X,0),(-X,0)];r=1.7
        zt=z+fh;P=[(-X,-Y,zt),(X,-Y,zt),(X,0,zt),(-X,0,zt)];A=(-X+r*1.2,-Y+r,zt+h);C=(X-r*1.2,-Y+r,zt+h);A2=(-X+r*1.2,0,zt+h);C2=(X-r*1.2,0,zt+h)
        b.face([P[0],P[1],C,A],'js_tile');b.face([P[1],P[2],C2,C],'js_tile');b.face([P[3],P[0],A,A2],'js_tile');b.face([A,C,C2,A2],'js_tile')
        if lv>0:
            n=30 if lv>1 else 15
            for i in range(n):
                x=-X+.1+(2*X-.2)*(i+.5)/n;yk=min(r,(X-abs(x))/1.2);
                for u,p,v,qq in((-.075,0,-.035,.06),(-.035,.06,.035,.06),(.035,.06,.075,0)):b.face([(x+v,-Y-.04,zt+qq),(x+v,-Y+yk,zt+h*yk/r+qq),(x+u,-Y+yk,zt+h*yk/r+p),(x+u,-Y-.04,zt+p)],'js_tile')
                b.face([(x-.09,-Y-.04,zt),(x+.09,-Y-.04,zt),(x+.045,-Y-.04,zt+.06),(x-.045,-Y-.04,zt+.06)],'js_tile')
            for g,k in((P[0],A),(P[1],C)):b.tube(g,k,.09,CC,6)
        b.box(-1.9,1.9,-.06,.0,3.55,4.05,'js_black','n');[b.box(e*1.83-.10,e*1.83+.10,-.06,0,z0,3.55,'js_black','nbt') for e in(-1,1)]
        # glass front with the round purple and gold seal
        Q(b,-1.75,1.75,z0,3.55,.18,'glass')
        for x in(-1.72,-.86,0,.86,1.72):b.box(x-.035,x+.035,.06,.18,z0,3.55,'frame_dark','nbt')
        for zz in(z0+.05,2.92,3.5):b.box(-1.75,1.75,.08,.18,zz-.05,zz+.05,'frame_dark','n')
        if lv>0:
            Q(b,-1.7,1.7,1.72,1.79,.172,'gz_purple')
            for t in range(24):a=t*math.pi/12;b.fill([(-.35+.455*math.cos(a)+.032*math.cos(k*math.pi/3),.166,2.1+.455*math.sin(a)+.032*math.sin(k*math.pi/3)) for k in range(6)],'gz_gold')
            for t in range(5):a=math.pi/2+t*math.pi*.4;b.fill([(-.35+.27*math.cos(a)+r_*math.cos(a+g_),.166,2.1+.27*math.sin(a)+r_*math.sin(a+g_)) for r_,g_ in((.075,0),(.03,1.2),(.075,2.4),(.075,3.9),(.03,5.1))],'gz_gold')
            for r0,r1,m in((.52,.55,'gz_gold'),(.37,.39,'gz_gold'),(.14,.0,'gz_gold')):
                for t in range(24):
                    a,c=t*math.pi/12,(t+1)*math.pi/12;b.face([(-.35+rr*math.cos(k),.165,2.1+rr*math.sin(k)) for rr,k in((r0,a),(r0,c),(r1,c),(r1,a))][::1 if r1<r0 else -1],m)
            b.box(2.12-.17,2.12+.17,-D-.09,-D-.05,2.15,3.05,'frame_dark','n');text(b,'甲',2.12,-D-.09,2.66,.27,'gz_ivory',XING,.012);text(b,'所',2.12,-D-.09,2.30,.27,'gz_ivory',XING,.012)
def bwall(s,W,o,side,free):
    b,lv,rg=s.b,s.lv,s.rng;gl=o.get('glass') and o['glass'][0]==side and o['glass'][1];blank=o.get('blank',{}).get(side,());n=max(1,round((W-.8)/3.2));w=(W-.8)/n;ze=o['ze']
    cs=[.4+w*(i+.5) for i in range(n)];cs=[x for x in cs if W>2.6 and free(x-.8) and free(x+.8) and not any(a<x<c for a,c in blank)];H=[(x-.72,x+.72,1.42,3.3) for x in cs]
    if gl:H.append((gl[0],gl[1],.62,3.55))
    b.box(0,W,-.09,0,0,.92,'bs_rock','nb') if not gl else [b.box(a,c,-.09,0,0,.92,'bs_rock','nb') for a,c in((0,gl[0]),(gl[1],W))]
    if lv>1:  # rock-faced courses of the base
        for r in range(3):
            x=-.2*(r%2)
            while x<W:
                w_=rg.uniform(.42,.72);p,q=max(x,0)+.008,min(x+w_,W)-.008;x+=w_
                if q-p<.08 or gl and q>gl[0] and p<gl[1]:continue
                o_=rg.uniform(.02,.055);z=.30*r+.012;Z=z+.285;m_=(p+q)/2;P=[(p,-.09,z),(q,-.09,z),(q,-.09,Z),(p,-.09,Z)];k=.05;R_=[(p+k,-.09-o_,z+k),(q-k,-.09-o_*.8,z+k),(q-k,-.09-o_,Z-k),(p+k,-.09-o_*.7,Z-k)]
                b.face(R_,'bs_rock')
                for i in range(4):j=(i+1)%4;b.face([P[i],P[j],R_[j],R_[i]],'bs_rock')
    holed(b,0,W,.0 if gl else .92,3.62,H,'greybrick',0,.2);Q(b,0,W,3.62,3.86,-.02,CC);Q(b,0,W,3.86,ze+.02,0,'greybrick')
    if lv>0:b.face([(0,0,3.62),(W,0,3.62),(W,-.02,3.62),(0,-.02,3.62)],CC);b.box(0,W,-.035,0,1.18,1.26,'gz_slate','n') if not gl else None
    for x in cs:
        a,c,e,f=x-.72,x+.72,1.42,3.3;pane2(b,a,c,e,f,.17,'frame_dark',2,lv,.7)
        if lv>=0:
            for p,q,u,v in((a-.17,a,e,f+.17),(c,c+.17,e,f+.17),(a,c,f,f+.17)):b.box(p,q,-.06,.0,u,v,CC,'n')
            b.box(a-.24,c+.24,-.11,.15,e-.16,e,CC,'n')
        if lv>1 and x+w/2<W-.5:
            z=2.75;y=-.012;xx=x+w/2
            for p,q,u,v in((-.16,.16,-.16,-.13),(-.16,.16,.13,.16),(-.16,-.13,-.13,.13),(.13,.16,-.13,.13)):Q(b,xx+p,xx+q,z+u,z+v,y,'gz_slate')
    if lv>0:
        for x in(.35,W-.35):
            if free(x):b.tube((x,-.14,.1),(x,-.14,ze),.05,'frame_dark',6)
        k=int(W/1.6)
        for i in range(k):
            x=W*(i+.5)/k
            if free(x):b.box(x-.09,x+.09,-.62,0,ze-.16,ze-.0,CC,'n')
def urn(b,x,y,rg,lv):
    PLAIN['bs_urn']=((.60,.60,.57),.6,0)
    b.lathe([(.36,0),(.37,.06),(.34,.12),(.30,.14),(.29,.40),(.34,.43),(.34,.50),(.24,.54),(.22,.62),(.30,.68),(.40,.74),(.42,.82),(.52,.88),(.64,.93),(.68,1.0),(.62,1.0),(.0,.97)],'bs_urn',24 if lv>1 else 10,x,y)
    if lv>1:
        for k in range(24):a=k*math.pi/12;b.tube((x+.295*math.cos(a),y+.295*math.sin(a),.15),(x+.295*math.cos(a),y+.295*math.sin(a),.40),.018,'bs_urn',4);b.ball(.075,x+.64*math.cos(a),y+.64*math.sin(a),.965,'bs_urn',6)
    b.lathe([(.58,.98),(.46,1.16),(.25,1.26),(0,1.29)],'gz_leaf',12,x,y)
    if lv>0:
        for _ in range(900 if lv>1 else 110):
            a,r=rg.uniform(0,6.283),.62*math.sqrt(rg.random());z=1.03+.27*math.cos(r/.62*1.45)+rg.uniform(-.02,.02);d=.036 if lv>1 else .09;t=rg.uniform(0,3)
            b.face([(x+r*math.cos(a)+d*math.cos(t+k*math.pi/2),y+r*math.sin(a)+d*math.sin(t+k*math.pi/2),z+rg.uniform(-.015,.015)) for k in range(4)],'gz_flower')
def bingsuo(s):
    lv=s.lv;b=s.b;rg=s.rng;ze=4.35;T=('bs_tile',CC)
    L=[(-10.7,.4,5.2,19.3,dict(ze=ze,ax='y',e=(1,1))),(.4,25,1.9,15,dict(ze=ze,ax='x',e=(0,1))),(-10.7,-2.6,-10.3,5.2,dict(ze=ze,ax='y',e=(1,0),glass=('w',(3.6,7.4)),blank=dict(w=((3.0,15.4),(0,3.2))))),(-10.7,23.9,-22.2,-10.3,dict(ze=ze,ax='x',e=(1,1)))]
    blocks(s,L,bwall)
    for x0,x1,y0,y1,o in L:groof(b,x0,x1,y0,y1,ze,.40,.85,o['ax'],*T,lv,.42,o['e'],'greybrick',.55)
    for x0,x1,y0,y1 in((12.5,24.2,-2.0,1.9),):b.box(x0,x1,y0,y1,0,3.0,'greybrick','btn');b.box(x0-.1,x1+.1,y0-.1,y1,3.0,3.2,CC,'n')
    # west porch: gable ends north and south, entrance to the west
    with b.at(-10.7,-.3,0,-90):
        z0=.62;D=3.55
        b.box(-3.0,3.0,-D-.5,-.09,0,z0,'granite','b');b.box(-1.5,1.5,-D+.0,-.3,z0,z0+.012,'gz_carpet','b')
        for i in range(3):b.box(-3.0-.0-.33*(3-i),2.3,-D-.5-.36*(3-i),-.6,z0*i/4,z0*(i+1)/4,'granite','bn')
        for e in(-1,1):
            x=e*2.15;b.box(x-.26,x+.26,-D-.02,-D+.50,z0,3.62,'gz_stone','b')
            if lv>=0:  # lanterns
                yl=-D-.02;b.box(x-.16,x+.16,yl-.20,yl-.02,2.45,3.12,'lamp_y','');
                for zz in(2.42,2.72,2.95,3.10):b.box(x-.18,x+.18,yl-.22,yl,zz,zz+.035,'frame_dark','')
                for u in(-.18,.15):b.box(x+u,x+u+.03,yl-.22,yl-.19,2.42,3.13,'frame_dark','')
        # beams and roof
        groof(b,-2.75,2.75,-D-.05,-.05,3.62,.40,.5,'x','bs_tile',CC,lv,.45,(1,1),'greybrick',.42)
        b.face([(-2.75,-D-.05,3.63),(-2.75,-.05,3.63),(2.75,-.05,3.63),(2.75,-D-.05,3.63)],'white')
        for e in(-1,1):b.box(e*3.05-.22,e*3.05+.22,-D-.62,-D-.18,3.42,4.12,CC,'');b.box(e*3.05-.15,e*3.05+.15,-D-.55,-D-.25,3.30,3.42,CC,'t')
        for e in(-1,1):b.box(e*3.05-.12,e*3.05+.12,-D-.18,0,3.64,3.95,CC,'')
        # dark glazed front
        zt=3.55;pane2(b,-1.9,1.9,z0,zt,.17,'frame_dark',4,lv,.78)
        if lv>0:
            for x in(-.10,.10):b.box(x-.02,x+.02,.03,.07,1.5,1.95,'steel')
            Q(b,-1.85,1.85,1.62,1.68,.16,'gz_purple')
        # ramp to the south with a blue-grey rail
        a,c=3.0,10.2;y0,y1=-D-.45,-D+1.1
        b.face([(a,y0,z0),(c,y0,.02),(c,y1,.02),(a,y1,z0)],'gz_stone');b.face([(a,y0,0),(c,y0,0),(c,y0,.02),(a,y0,z0)],'granite');b.face([(c,y1,0),(a,y1,0),(a,y1,z0),(c,y1,.02)],'granite')
        if lv>=0:
            zz=lambda x:z0+(.02-z0)*max(0,min(1,(x-a)/(c-a)));N=7 if lv>0 else 3
            for y in(y0+.08,y1-.08):
                xs=[2.35 if y<y0+.2 else 3.0]+[a+(c-a)*i/N for i in range(1,N+1)]
                for i,x in enumerate(xs):
                    b.box(x-.03,x+.03,y-.03,y+.03,zz(x),zz(x)+.98,'bs_rail','b')
                    if i:
                        p=xs[i-1]
                        for h,r in((1.0,.03),(.86,.016),(.16,.016)):b.tube((p,y,zz(p)+h),(x,y,zz(x)+h),r,'bs_rail',6)
                        if lv>1:
                            k=6
                            for t in range(1,k):u=p+(x-p)*t/k;b.box(u-.009,u+.009,y-.009,y+.009,zz(u)+.16,zz(u)+(.86 if t%2 else .5),'bs_rail','bt')
        # carved seal on the wall, projecting brick pier with a stone cap
        x=4.55;z=2.45;b.box(x-.62,x+.62,-.05,0,z-.68,z+.68,'stone_beige','n')
        if lv>0:
            n=24
            for r0,r1,y in((.56,.52,-.07),(.40,.37,-.07)):
                for t in range(n):
                    p,q=2*math.pi*t/n,2*math.pi*(t+1)/n;f=[(x+r*math.cos(k),y,z+r*math.sin(k)) for r,k in((r0,p),(r0,q),(r1,q),(r1,p))];b.face(f,CC);b.face([(x+r0*math.cos(p),-.05,z+r0*math.sin(p)),(x+r0*math.cos(q),-.05,z+r0*math.sin(q)),(x+r0*math.cos(q),y,z+r0*math.sin(q)),(x+r0*math.cos(p),y,z+r0*math.sin(p))],CC)
            for a,c,e,f in((-.27,.27,-.24,-.18),(-.23,-.15,-.18,.08),(.15,.23,-.18,.08),(-.08,-.03,-.18,.02),(.03,.08,-.18,.02),(-.27,.27,.08,.13),(-.17,.17,.13,.20),(-.10,.10,.20,.26)):b.box(x+a,x+c,-.075,-.05,z+e,z+f,CC,'n')  # the old gate inside the ring
            for t in range(30):p=2*math.pi*t/30;b.fill([(x+.46*math.cos(p)+.026*math.cos(k*math.pi/2+p),-.066,z+.46*math.sin(p)+.026*math.sin(k*math.pi/2+p)) for k in range(4)],'gz_stone')
        b.box(6.9,8.6,-.75,0,.0,3.35,'greybrick','nbt');b.box(6.85,8.65,-.80,0,3.35,3.72,'granite','n');b.box(6.85,8.65,-.84,0,0,.92,'bs_rock','nb')
        urn(b,-3.6,-D-2.2,rg,lv);urn(b,3.35,-D-1.75,rg,lv)
PLAIN['gz_purple']=((.12,.03,.20),.4,0)
# ------------------------------------------------------------------ small houses to the south (no photo found: roofs from the satellite)
SMG=style(bay=3.2,w=1.35,h=1.6,sill=.95,cols=2,rows=2,fr='frame_green',sm='granite',lint='granite')
def gonghui(s):  # 教育工会: long gabled range, hipped north wing, short south wing
    m=GK;k=dict(pl=.4,brk=.9)
    s.mass(R(-12.4,21.3,-4.6,2.6),[3.5],m,[SMG],('gable',.50,'tile_grey',.55,'x'),[('s',6,'canopy',1.8,2.5)],**k)
    s.mass(R(-6.8,9,2.6,10),[3.3],m,[SMG],('hip',.42,'tile_grey',.55),[('n',1,'surround',1.6,2.4)],**k);s.mass(R(-8,.4,-10.7,-4.6),[3.3],m,[SMG],('gable',.42,'tile_grey',.5,'y'),**k)
def pingtai(s):  # 后勤综合服务平台: flat west part, hipped east block with a glazed lantern, forecourt to the south
    m=GK;W=style(bay=3.1,w=2.1,h=1.9,sill=.8,cols=3,rows=2,fr='frame_dark',sm='conc',lint='conc',ac=.1);G=style(bay=2.6,w=2.2,h=2.6,sill=.15,cols=2,rows=2,fr='frame_dark',sm=None,lint='conc',curt=.05,dfr='frame_dark')
    s.mass(R(2.7,15.4,-7.7,6.8),[3.8,3.2],m,[G,W],('hip',.34,'roof_dark',.75),[('s',9.0,'canopy',2.6,2.8)],pl=.35,str_=(4.1,));s.mass(R(-12.2,2.7,-2.6,6.8),[3.8],m,[W],('flat','roof_mid',.6),[('s',-4,'canopy',2.0,2.6)],pl=.35);s.clutter(R(-11,2,-2,6),4.2,4)
    b=s.b;z=8.3;x0,x1,y0,y1=6.1,12.0,-3.6,2.8
    b.box(x0,x1,y0,y1,z,z+1.35,'conc','bt');b.box(x0-.15,x1+.15,y0-.15,y1+.15,z+1.35,z+1.47,'frame_dark','');b.face([(x0,y0,z+1.48),(x1,y0,z+1.48),(x1,y1,z+1.48),(x0,y1,z+1.48)],'skylight')
    if s.lv>0:
        for i in range(1,5):x=x0+(x1-x0)*i/5;b.box(x-.05,x+.05,y0,y1,z+1.48,z+1.55,'frame_al','b')
        for i in range(1,5):y=y0+(y1-y0)*i/5;b.box(x0,x1,y-.05,y+.05,z+1.48,z+1.55,'frame_al','b')
def hut(s):s.mass(ortho(s.fp),[3.4],GK,[SMG],('hip',.42,'tile_grey',.55),[('w',-1,'surround',1.5,2.4)],pl=.35)
SPEC={659826161:gongzi,1059165167:gate_hall,1059165164:second,1059165166:wing(90,-9.0,6.6),1059165165:wing(-90),1059165160:row1(0),1059165161:row1(180),1059165162:row1(180),1059165163:row1(0),1059165157:row1(0,steps=(2,)),1059165158:row1(90,W5),
 1059165153:pondhouse,1059165154:ell154,1059165155:ell155,1059165156:ell156,1059165159:ell159,1059165152:row1(0,W5),856849934:gutang,937833947:jiasuo,937833948:bingsuo,937833950:gonghui,937833949:pingtai,1178227002:hut}
def extra():return [yards(),pondwalls(),*b_shuimu.extra()]  # and rocks, hill, landing, pavilion walls of 水木清华
SPEC={k:laid(f) for k,f in SPEC.items()}
build=zone(SPEC,extra)
