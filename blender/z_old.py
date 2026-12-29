"""Zone "old": the houses between the gate and the library that round one did not own: old and new hydraulics (Jiu/Xin Shuili Guan), civil (Jiu Tumu Guan) and mechanical engineering (Jixie Guan),
Wenxi Lou, Dongzhen Xiaolou, the west (Yifu, 1991) and north (Li Wenzheng, 2016) library buildings, the archive, the two admission offices, dormitory No.4.
Evidence: research/bld_west.md 22-25, ref/bld_west/*, ref/z_old/* (measured elevations of the library, listed-building photo set, Commons), research/sat.jpg.
Coordinates are in each building's own frame (Bld).  OSM draws Jixie, Tumu and the postgraduate office 3-5 m east of the roofs in the picture: MOVE puts them back."""
import context
from zkit import *
SONG='/System/Library/Fonts/Supplemental/Songti.ttc'
SIZE.update(zo_grey=2,zo_greyd=2,zo_xin=1.4,zo_yifu=1.6,zo_liw=1.5,zo_gpaint=1.5,zo_wenxi=1.5,zo_gran=4,zo_wash=4,g_granite=3,g_slab_plaza=12,g_lawn=4,g_lawn_dark=4)
PLAIN.update(zo_handrail=((.115,.055,.032),.55,0),zo_rend=((.30,.215,.155),.88,0),zo_rendd=((.225,.16,.115),.88,0),zo_bronze=((.030,.026,.024),.4,.4),zo_wood=((.05,.018,.014),.45,0),zo_steelred=((.105,.036,.026),.55,0),zo_white=((.66,.62,.54),.7,0),zo_red=((.38,.062,.03),.7,0),zo_teal=((.035,.115,.15),.45,0),
  zo_quilt=((.42,.42,.41),.6,0),zo_plaque=((.02,.022,.025),.35,.2),zo_brass=((.42,.29,.09),.35,.7),zo_cream=((.86,.76,.50),.3,0),zo_pre=((.40,.385,.36),.85,0),zo_pale=((.60,.58,.53),.75,0),zo_cast=((.62,.59,.53),.75,0),zo_joint=((.30,.29,.27),.85,0),zo_metal=((.40,.29,.225),.55,.15),zo_rib=((.29,.205,.16),.6,.15),
  zo_black=((.016,.015,.017),.5,.3),zo_verge=((.42,.50,.52),.7,0),zo_felt=((.075,.073,.068),.95,0),zo_iron=((.012,.012,.013),.45,.3),zo_letter=((.05,.032,.028),.45,.3),zo_glass=((.045,.065,.080),.05,0),zo_glassl=((.13,.19,.23),.07,0),zo_louvre=((.035,.036,.038),.6,.2),
  zo_rock=((.23,.235,.245),.9,0),zo_beam=((.33,.32,.30),.8,0),zo_zinc=((.135,.15,.165),.4,.4),zo_reddoor=((.21,.045,.03),.5,0),zo_ink=((.03,.025,.02),.6,0),zo_purple=((.09,.02,.14),.5,0))
# ================================================================== helpers
def Q(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def run(s,L,rows,m,x0=0,bot=None):
    """wall x0..L facing -y at y=0; rows=[(za,zb,[ (xc,w,z,h,fn), ...])]; the openings are cut out and fn(s,xc,w,z,h,m) fills them"""
    b=s.b
    for za,zb,ops in rows:
        ops=sorted((o for o in ops if x0+.02<o[0]-o[1]/2 and o[0]+o[1]/2<L-.02),key=lambda o:o[0]);x=x0
        for xc,w,z,h,fn in ops:
            a,c=xc-w/2,xc+w/2
            if a>x+1e-4:Q(b,x,a,za,zb,0,m)
            if z>za+1e-4:Q(b,a,c,za,z,0,m)
            if z+h<zb-1e-4:Q(b,a,c,z+h,zb,0,m)
            x=c
        if L>x+1e-4:Q(b,x,L,za,zb,0,m)
        for o in ops:o[4](s,*o[:4],m)
def bars(b,x0,x1,z0,z1,y,us,vs,fm,t=.028,d=.055):
    """glazing bars at fractions us (upright) / vs (level); a tuple (f,g0,g1) gives a bar that only runs from g0 to g1"""
    if LV<0:return
    for k,L in enumerate((us,vs)):
        for e in L:
            f,g0,g1=e if isinstance(e,tuple) else (e,0,1)
            if k==0:a,c,e0,g=x0+(x1-x0)*f-t,x0+(x1-x0)*f+t,z0+(z1-z0)*g0,z0+(z1-z0)*g1
            else:a,c,e0,g=x0+(x1-x0)*g0,x0+(x1-x0)*g1,z0+(z1-z0)*f-t,z0+(z1-z0)*f+t
            if LV>1:b.box(a,c,y-d+(.004 if k else 0),y,e0,g,fm,'nbt' if k==0 else 'nwe')
            else:Q(b,a,c,e0,g,y-.02-(.003 if k else 0),fm)
def glazed(b,x0,x1,z0,z1,y,us,vs,fm,G,t=.028,f=.055):
    if LV<0:Q(b,x0,x1,z0,z1,y,G);return
    Q(b,x0,x1,z0,z1,y,G);o=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)];i=[(x0+f,z0+f),(x1-f,z0+f),(x1-f,z1-f),(x0+f,z1-f)];yf=y-.06
    for k in range(4):
        p,q,r,w=o[k],o[(k+1)%4],i[(k+1)%4],i[k];b.face([(p[0],yf,p[1]),(q[0],yf,q[1]),(r[0],yf,r[1]),(w[0],yf,w[1])],fm)
        if LV>1:b.face([(w[0],yf,w[1]),(r[0],yf,r[1]),(r[0],y,r[1]),(w[0],y,w[1])],fm)
    bars(b,x0+f,x1-f,z0+f,z1-f,y,us,vs,fm,t)
def G_(s,curt=.22,g='glass'):
    r=s.rng.random();return 'glass_c' if r<curt else (g if r<.8 else 'glass_b')
def reveal(b,x0,x1,z0,z1,d,m,sm=None,top=True):
    b.face([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],m);b.face([(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)],m)
    if top:b.face([(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],m)
    b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],sm or m)
def W(us=(.5,),vs=(.5,),fm='zo_bronze',rev=.2,sill=None,sh=.14,so=.07,sx=.08,soldier=None,curt=.22,g='glass',t=.028,rm=None,ac=0,jamb=None):
    """ordinary window"""
    def f(s,xc,w,z,h,m):
        b=s.b;x0,x1=xc-w/2,xc+w/2
        if LV<0:Q(b,x0,x1,z,z+h,0,G_(s,curt,g));return
        reveal(b,x0,x1,z,z+h,rev,rm or m,sill);glazed(b,x0,x1,z,z+h,rev,us,vs,fm,G_(s,curt,g),t)
        if LV<1:return
        if sill:b.box(x0-sx,x1+sx,-so,.02,z-sh,z,sill,'n')
        if soldier and LV>1:b.box(x0-.12,x1+.12,-.035,0,z+h,z+h+soldier,m,'n')
        if ac and s.rng.random()<ac:acu(b,xc+s.rng.choice((-1,1))*(w/2-.25),z-.9)
    return f
def acu(b,x,z,y=-.12,k=1.):
    if LV<1:return
    b.box(x-.42*k,x+.42*k,y-.32,y,z,z+.6*k,'acbox','n');b.face([(x-.1*k+.22*k*math.cos(t*math.pi/4),y-.325,z+.3*k+.22*k*math.sin(t*math.pi/4)) for t in range(8)],'grille');b.box(x-.45*k,x+.45*k,y-.34,0,z-.05,z,'pipe','n')
def arcpts(xc,zs,r,n):return [(xc+r*math.cos(math.pi*i/n),zs+r*math.sin(math.pi*i/n)) for i in range(n+1)]
def archfill(b,xc,w,zs,zt,m,n=14):
    """wall between a round head (spring zs) and the level zt"""
    P=arcpts(xc,zs,w/2,n)
    for p,q in zip(P,P[1:]):b.face([(q[0],0,q[1]),(p[0],0,p[1]),(p[0],0,zt),(q[0],0,zt)],m)
def archivolt(b,xc,zs,r0,r1,m,prof=((0,.05),(.35,.12),(.7,.07),(1,.14)),n=16,y=0):
    """moulded ring in front of the wall; prof (fraction of the ring width, projection)"""
    for i in range(n):
        a,c=math.pi*i/n,math.pi*(i+1)/n;P=lambda r,t,d:(xc+r*math.cos(t),y-d,zs+r*math.sin(t));R=[(r0,0)]+[(r0+(r1-r0)*f,d) for f,d in prof]+[(r1,0)]
        for (ra,da),(rb,db) in zip(R,R[1:]):
            if abs(ra-rb)+abs(da-db)>1e-6:b.face([P(ra,c,da),P(ra,a,da),P(rb,a,db),P(rb,c,db)],m)
def archglass(b,xc,w,zs,z0,y,fm,G,n=14,spokes=0,inner=0,us=(),vs=(),t=.03):
    """window with a round head: rectangular part z0..zs plus the half disc"""
    r=w/2;P=arcpts(xc,zs,r-.06,n);O=arcpts(xc,zs,r,n);b.face([(xc-r,y,z0),(xc+r,y,z0)]+[(x,y,z) for x,z in O],G);yf=y-.06
    for p,q,u,v in zip(O,O[1:],P,P[1:]):b.face([(q[0],yf,q[1]),(v[0],yf,v[1]),(u[0],yf,u[1]),(p[0],yf,p[1])],fm)
    Q(b,xc-r,xc-r+.06,z0,zs,yf,fm);Q(b,xc+r-.06,xc+r,z0,zs,yf,fm);Q(b,xc-r+.06,xc+r-.06,z0,z0+.06,yf,fm)
    if LV<0:return
    bars(b,xc-r+.06,xc+r-.06,z0+.06,zs,y,us,vs,fm,t);Q(b,xc-r+.06,xc+r-.06,zs-.05,zs+.05,yf-.002,fm)
    if inner:
        A,C=arcpts(xc,zs,inner,n),arcpts(xc,zs,inner+.06,n)
        for p,q,u,v in zip(A,A[1:],C,C[1:]):b.face([(q[0],yf,q[1]),(p[0],yf,p[1]),(u[0],yf,u[1]),(v[0],yf,v[1])],fm)
    for i in range(spokes):
        a=math.pi*(i+1)/(spokes+1);c,q=math.cos(a),math.sin(a);b.face([(xc+ra*c+e*q*t,yf,zs+ra*q-e*c*t) for ra,e in((inner,1),(r-.05,1),(r-.05,-1),(inner,-1))],fm)
def archrev(b,xc,w,zs,z0,d,m,n=14,sm=None):
    P=arcpts(xc,zs,w/2,n);x0,x1=xc-w/2,xc+w/2;b.face([(x0,0,z0),(x0,d,z0),(x0,d,zs),(x0,0,zs)],m);b.face([(x1,0,zs),(x1,d,zs),(x1,d,z0),(x1,0,z0)],m);b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],sm or m)
    for p,q in zip(P,P[1:]):b.face([(p[0],0,p[1]),(q[0],0,q[1]),(q[0],d,q[1]),(p[0],d,p[1])],m)
def along(b,path,closed=True):
    n=len(path)
    for i in range(n if closed else n-1):
        p,q=path[i],path[(i+1)%n]
        yield p,q,math.dist(p,q)
def blocks(b,path,z0,z1,d,w,every,m,closed=True,y=0,inset=.25,skip='n'):
    """modillions / dentils / brackets along a path (outside = right of travel)"""
    for p,q,L in along(b,path,closed):
        n=max(1,round((L-2*inset)/every))
        with edge(b,p,q):
            for i in range(n+1):x=inset+(L-2*inset)*i/n;b.box(x-w/2,x+w/2,y-d,y,z0,z1,m,skip)
def flatroof(s,q,z,m='zo_felt'):s.b.fill([(x,y,z) for x,y in q],m)
def steps(b,xc,w,z,n,m,tread=.32,land=.0,y=0,wide=0.):
    """n risers up to z, landing depth land; wide: each lower step is so much wider on both sides"""
    r=z/n
    for i in range(n):e=wide*(n-1-i);b.box(xc-w/2-e,xc+w/2+e,y-(land+(n-1-i)*tread),y,r*i,r*(i+1),m,'nb')
def lantern(b,x,z,y=0,m='zo_iron'):
    if LV<1:return
    b.box(x-.03,x+.03,y-.06,y,z-.35,z+.25,m,'n');b.box(x-.02,x+.02,y-.34,y-.04,z-.22,z-.18,m,'n');b.box(x-.02,x+.02,y-.36,y-.32,z-.2,z-.02,m,'')
    b.lathe([(.06,z-.02),(.12,z+.26),(.15,z+.27),(.04,z+.42),(0,z+.48)],m,6,x,y-.34,smooth=False)
    for i in range(6):
        a=math.pi*(i+.5)/3;b.push(Matrix.Translation((x,y-.34,0))@Matrix.Rotation(a+math.pi/2,4,'Z'));b.face([(-.035,-.075,z+.03),(.035,-.075,z+.03),(.05,-.115,z+.23),(-.05,-.115,z+.23)],'zo_cream');b.pop()
def plaque(b,x0,x1,z0,z1,m='zo_plaque',txt=None,th=.12,tm='zo_brass',y=0):
    if LV<1:return
    b.box(x0,x1,y-.04,y,z0,z1,m,'n')
    if txt and LV>1:text(b,txt,(x0+x1)/2,y-.04,(z0+z1)/2-th*.4,th,tm,SONG,.01)
    elif LV>1:
        for i in range(3):Q(b,x0+(x1-x0)*(.15+.05*i),x1-(x1-x0)*(.15+.05*i),z1-(z1-z0)*(.35+.2*i),z1-(z1-z0)*(.27+.2*i),y-.043,'ink' if m=='zo_brass' else 'zo_brass')
def panel_door(b,x0,x1,z0,z1,y,fm,trans=.7,n=2,glass=(.42,.92),G='glass',tr=2):
    """leaves with glass above and a sunk panel below, transom light"""
    zt=z1-trans
    if LV<0:Q(b,x0,x1,z0,z1,y,fm);return
    Q(b,x0,x1,z0,z1,y,G);b.box(x0,x1,y-.08,y,zt-.05,zt+.05,fm,'n');b.box(x0,x0+.09,y-.08,y,z0,z1,fm,'nb');b.box(x1-.09,x1,y-.08,y,z0,z1,fm,'nb');b.box(x0,x1,y-.08,y,z1-.07,z1,fm,'n')
    for i in range(1,tr):x=x0+(x1-x0)*i/tr;b.box(x-.03,x+.03,y-.07,y,zt,z1,fm,'nbt')
    for i in range(n):
        a,c=x0+.09+(x1-x0-.18)*i/n,x0+.09+(x1-x0-.18)*(i+1)/n;H=zt-.05-z0
        b.box(a,a+.1,y-.06,y,z0,zt-.05,fm,'nb');b.box(c-.1,c,y-.06,y,z0,zt-.05,fm,'nb');b.box(a+.1,c-.1,y-.06,y,z0,z0+H*glass[0],fm,'nbwe');b.box(a+.1,c-.1,y-.06,y,z0+H*glass[1],zt-.05,fm,'nwe')
        if LV>1:b.box(a+.2,c-.2,y-.075,y-.06,z0+.2,z0+H*glass[0]-.12,fm,'n');b.box(c-.07 if i%2==0 else a+.03,c-.03 if i%2==0 else a+.07,y-.12,y-.06,z0+.9,z0+1.3,'zo_brass','n')
def hoods(s,q,z,n,sz=(1.6,1.1,1.0)):s.clutter(q,z,n)
def _h(i,j,k=0):
    v=math.sin(i*127.1+j*311.7+k*74.7)*43758.5453;return v-math.floor(v)
def noise(x,z,k=0):
    i,j=math.floor(x),math.floor(z);u,v=x-i,z-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return (_h(i,j,k)*(1-u)+_h(i+1,j,k)*u)*(1-v)+(_h(i,j+1,k)*(1-u)+_h(i+1,j+1,k)*u)*v
def ivy(s,L,mask,holes=(),z1=12,seed=1,m='sw_ivy',th=.16,base=.13):
    """climbing vine on the wall 0..L (facing -y): mask(x,z)>0 where it grows; holes=(x0,x1,z0,z1) stay free"""
    SIZE.setdefault('sw_ivy',1.6);b=s.b;c={2:.22,1:.45,0:.9}.get(LV,1.4);nx=int(L/c)+1;nz=int(z1/c)+1;cx=L/nx
    def ok(i,j):
        if i<0 or j<0 or i>=nx or j>=nz:return False
        x,z=(i+.5)*cx,(j+.5)*c;n=(noise(x*.55,z*.55,seed)-.5)*2.2+(noise(x*2.1,z*2.1,seed+3)-.5)*1.0
        return mask(x,z)+n>0 and not any(h[0]-.02<x<h[1]+.02 and h[2]-.05+.1*noise(x*3,z,seed)<z<h[3] for h in holes)
    O={(i,j) for i in range(nx) for j in range(nz) if ok(i,j)}
    def P(i,j):
        full=all((a,d) in O for a in(i-1,i) for d in(j-1,j));x=i*cx;z=j*c;d=(.05+th*noise(x*1.7,z*1.7,seed+7)) if full else .012
        if not full and LV>0:x+=(noise(x*5,z*5,seed+1)-.5)*c*.9;z+=(noise(x*5,z*5,seed+2)-.5)*c*.9
        return (min(max(x,0),L),-d-(base*max(0,min(1,(1.75-z)/.4)) if full or z<1.2 else 0),max(z,.02))
    for i,j in O:b.face([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],m,None,True)
    if LV>1:
        r=random.Random(seed)
        for i,j in O:
            if r.random()<.5:
                p=V(P(i,j))+V((r.uniform(-.1,.1),-.05,r.uniform(-.1,.1)));a=r.uniform(0,6.3);k=r.uniform(.06,.11);u=V((math.cos(a),-.35,math.sin(a)))*k;w=V((-math.sin(a),-.35,math.cos(a)))*k;f=[p-u*.9-w*.4,p-w*.9,p+u-w*.2,p+u*.4+w,p-u*.6+w*.7]
                n=(f[1]-f[0]).cross(f[2]-f[0]);b.face(f if n.y<0 else f[::-1],m)
def boxcornice(s,path,z,m,out=.9,h=.85,mod=(.16,.30,.75),closed=True,fr=.45):
    """white 1930s cornice: frieze band, modillion blocks under a thin projecting slab; z = underside of the frieze, top = z+h"""
    b=s.b;zm=z+fr;b.sweep(path,[(0,z),(.05,z+.02),(.05,zm)],m,closed)
    b.sweep(path,[(.05,zm+.0),(out-.06,zm+.12),(out-.06,zm+.2),(out,zm+.22),(out+.05,z+h),(0,z+h+.03)],m,closed)
    if LV>0:blocks(b,path,zm-mod[1]*.55,zm+.12,out*.72,mod[0],mod[2],m,closed,y=-.05,inset=.3,skip='n')
def dim(s,dx,dy):s.cx+=dx;s.cy+=dy
def walls(s,poly,f,skip=()):
    """call f(k,L) inside the frame of every edge k of a CCW outline"""
    for k,(p,q,L) in enumerate(edges(poly)):
        if k in skip:continue
        with edge(s.b,p,q):f(k,L)
import glob as _g
def _font(n,d=SONG):
    L=_g.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{n}.ttc');return L[0] if L else d
KAI=_font('Kaiti');XING=_font('Xingkai');LI=_font('Libian')
ROMAN='/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
GB='zo_grey';GR='zo_gran'
def parapet(s,path,z0,z1,m,cap='zo_gran',every=1.9,closed=True,t=.35):
    """brick parapet, dressed-stone blocks let into its top course"""
    b=s.b;b.sweep(path,[(0,z0),(0,z1-.16),(.05,z1-.15),(.05,z1),(-t,z1),(-t,z0)],m,closed)
    if LV>0:blocks(b,path,z1-.2,z1+.02,.08,1.62,every,cap,closed,inset=.95,skip='n')
def plinth(b,path,h,m=GR,out=.12,closed=True):b.sweep(path,[(out,0),(out,h-.12),(0,h)],m,closed)
def granite_door(s,xc,w,za,h,txt,bw=.42,eh=.95,over=.55,m=GR,font=None,hg=.36,dent=True,fm='zo_wood',trans=.75,open_=0,tr=2):
    """dressed granite surround, inscribed lintel, dentilled cornice; the hole itself is cut by run()"""
    def f(s,x,w_,z,h_,mm):
        b=s.b;x0,x1=x-w/2,x+w/2;zt=za+h
        if LV<0:
            Q(b,x0-bw,x1+bw,z,z+h_,0,m);Q(b,x0,x1,za,zt,-.03,fm);b.box(x0-bw-.35,x1+bw+.35,-.4,0,z+h_-.2,z+h_,m,'n');return
        for e in(-1,1):
            a=x+e*(w/2+bw/2);b.box(a-bw/2,a+bw/2,-.2,.3,z,zt,m,'nbt');b.box(a-bw/2+.09,a+bw/2-.09,-.225,-.2,za+.5,zt-.25,m,'n') if LV>1 else None
        b.box(x0-bw,x1+bw,-.2,.3,zt,zt+eh,m,'n');b.face([(x0,.3,za),(x0,-.2,za),(x1,-.2,za),(x1,.3,za)][::-1],m)
        c=zt+eh;P=[(x0-bw,0),(x0-bw,-.2),(x1+bw,-.2),(x1+bw,0)]
        b.sweep(P,[(0,c-.34),(.06,c-.32),(.06,c-.2),(.12,c-.18),(over-.1,c-.06),(over-.1,c+.02),(over,c+.1),(over,c+.17),(-.2,c+.2)],m)
        if LV>1 and dent:blocks(b,P,c-.31,c-.2,.12,.07,.14,m,False,y=0,inset=.05)
        if LV>0:
            b.sweep([(x0-.06,-.2),(x0-.06,-.2)][:0] or [(x0-bw+.1,-.2),(x1+bw-.1,-.2)],[(0,zt+.06),(.03,zt+.07),(.03,zt+.11),(0,zt+.12)],m)
            if txt:text(b,txt,x,-.19,zt+.24,hg,'zo_ink',font or KAI,.03,1.9)
        panel_door(b,x0,x1,za,zt,.3,fm,trans,tr=tr)
    return (xc,w+2*bw,0,za+h+eh-.02,f)
# ------------------------------------------------------------------ 旧土木馆 (north front from three photos, west end from one)
def tumu(s):
    dim(s,-4.6,.5);b=s.b;m=GB;D='zo_bronze'
    n1=W((.5,),(.5,),D,.24,GR,.16,.07,.12);n0=W((.5,),(.34,.7),D,.24,GR,.16,.07,.12);w3=W((.27,.73),(.5,),D,.24,GR,.16,.07,.12);g3=W((.27,.73),(.34,.7),D,.24,GR,.16,.07,.12);w2=W((.5,),(.5,),D,.24,GR,.16,.07,.12,ac=.3)
    C=R(-12.3,14.4,-12.2,10.6);ZC,ZT=10.95,12.55
    def arch_(s,xc,w,z,h,mm):
        zs=z+h-w/2
        if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h-.4,0,'glass');Q(b,xc-w/2,xc+w/2,z+h-.4,z+h,0,mm);return
        archfill(b,xc,w,zs,z+h,mm);archrev(b,xc,w,zs,z,.24,mm,sm=GR);archglass(b,xc,w,zs,z,.24,D,'glass_b',us=(.24,.76),vs=(.32,.68))
        r=w/2
        for e in(-1,1): # the outer lights run on into the arch
            x=xc+e*(r-.06)*.52;b.box(x-.03,x+.03,.18,.24,zs,zs+math.sqrt(r*r-(x-xc)**2)-.05,D,'nbt') if LV>0 else None
            b.box(xc+e*(r+.42)-.42,xc+e*(r+.42)+.42,-.05,.05,zs-.3,zs+.12,GR,'n')
        b.box(xc-.27,xc+.27,-.07,.05,zs+r-.02,ZC+.03,GR,'n')
        if LV>1: # soldier-course ring
            archivolt(b,xc,zs,r+.0,r+.5,mm,((0,.015),(1,.015)),18)
    def north(L):
        c=L/2;up=[];lo=[]
        for e in(-1,1):
            for o,w,f,g in((3.45,1.35,n1,n0),(6.35,2.3,w3,g3),(9.2,1.25,n1,n0),(11.6,1.75,w2,W((.5,),(.34,.7),D,.24,GR,.16,.07,.12))):up.append((c+e*o,w,7.35,2.85,f));lo.append((c+e*o,w,1.6,3.6,g))
        dr=granite_door(s,c,1.95,.62,3.45,'館程工木土',.45,1.0)
        run(s,L,[(0,5.72,lo+[dr]),(5.72,ZC,up+[(c,2.9,5.85,4.45,arch_)])],m)
        steps(b,c,3.0,.62,4,GR,.33,.75,0,.0)
        if LV>=0:
            for e in(-1,1):b.box(c+e*2.0-.5,c+e*2.0+.5,-1.45,-.12,0,.62,GR,'nb');b.box(c+e*2.15-.55,c+e*2.15+.55,-2.1,-1.45,0,.32,GR,'nb')
        for e in(-1,1):lantern(b,c+e*2.1,3.35)
        plaque(b,c+1.75,c+2.75,2.4,3.0,'zo_brass');plaque(b,c-2.75,c-1.75,2.3,3.05,'zo_brass')
        plaque(b,c-2.6,c-1.75,1.75,2.2,'zo_brass')
        pipe(b,.55,ZC)
        H=[(o[0]-o[1]/2,o[0]+o[1]/2,o[2],o[2]+o[3]) for o in lo+up]+[(c-1.45,c+1.45,5.75,10.4),(c-2.3,c+2.3,0,6.0)]
        ivy(s,L,lambda x,z:(7.0+(1.5 if x>c+1.2 else 0)-(.6 if x<3 else 0)-z)*.9 if x>.8 else -1,H,9.4,3)
    def side(k,L):
        if k==2:north(L);return
        n=max(1,round((L-1.5)/3.4));X=[.75+(L-1.5)*(i+.5)/n for i in range(n)]
        run(s,L,[(0,5.72,[(x,2.1,1.6,3.45,g3) for x in X]),(5.72,ZC,[(x,2.1,7.35,2.6,w3) for x in X])],m)
    walls(s,C,side);plinth(b,C,1.25);boxcornice(s,C,ZC,'zo_white');parapet(s,C,ZC+.8,ZT,m);flatroof(s,C,ZT-.5)
    for x0,x1,y0,y1,A in((-31,-12.3,-6,4.8,'w'),(14.4,33,-6.4,6.9,'e')):
        P=[(x1,y1),(x0,y1),(x0,y0),(x1,y0)] if A=='w' else [(x0,y0),(x1,y0),(x1,y1),(x0,y1)];zc=9.95
        for k,(p,q) in enumerate(zip(P,P[1:])):
            L=math.dist(p,q)
            with edge(b,p,q):
                if k==1: # gable end: three bays, the middle one a red goods door (photo, west end)
                    X=[L/2-3.55,L/2,L/2+3.55]
                    def rd(s,xc,w,z,h,mm):
                        if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'zo_reddoor');return
                        for e in(-1,1):b.box(xc+e*(w/2-.17)-.17,xc+e*(w/2-.17)+.17,-.1,.3,z,z+h-.34,GR,'nb')
                        b.box(xc-w/2,xc+w/2,-.12,.3,z+h-.34,z+h,GR,'n');a,c=xc-w/2+.34,xc+w/2-.34;Q(b,a,c,z,z+h-.34,.3,'zo_reddoor');zt=z+h*.62;Q(b,a,c,zt,z+h-.34,.29,'glass')
                        for i in range(9):x=a+(c-a)*(i+.5)/9;b.box(x-.015,x+.015,.2,.23,zt,z+h-.34,'iron','nbt')
                        b.box(a,c,.2,.3,zt-.06,zt+.06,'zo_reddoor','n');b.box((a+c)/2-.03,(a+c)/2+.03,.24,.3,z,zt,'zo_reddoor','nb')
                        for e in(-1,1):Q(b,(a+c)/2+e*.42-.32,(a+c)/2+e*.42+.32,z+1.5,z+2.5,.28,'glass_b')
                    run(s,L,[(0,5.7,[(X[0],2.2,1.6,3.4,g3),(X[1],2.75,.25,5.05,rd),(X[2],2.2,1.6,3.4,g3)]),(5.7,zc,[(x,2.1,7.0,2.15,W((.27,.73),(.5,),D,.24,GR,.16,.07,.2,ac=.6)) for x in X])],m);steps(b,X[1],3.0,.25,2,GR,.3,.6)
                    for e in(-1,1):lantern(b,X[1]+e*1.7,3.7)
                else:
                    n=round((L-1.2)/3.4);X=[.6+(L-1.2)*(i+.5)/n for i in range(n)];run(s,L,[(0,5.7,[(x,2.1,1.6,3.4,g3) for x in X]),(5.7,zc,[(x,2.1,7.0,2.15,W((.27,.73),(.5,),D,.24,GR,.16,.07,.2,ac=.35)) for x in X])],m)
                    if k==(0 if A=='w' else 2):ivy(s,L,lambda x,z:(4.2-z)*.8+1.4*math.sin(x*.4),[(x-1.05,x+1.05,1.55,5) for x in X],7,11+k)
        plinth(b,P,1.25,closed=False);boxcornice(s,P,5.62,'zo_white',.75,.78,closed=False);boxcornice(s,P,zc,'zo_white',.85,.8,closed=False);parapet(s,P,zc+.78,zc+1.35,m,closed=False);b.fill([(x,y,zc+.95) for x,y in R(x0,x1,y0,y1)],'zo_felt')
    # low lean-tos on the south side and the yard deck of the east end (satellite)
    for x0,x1,y0,y1,h,r in((-30,-13,-11.5,-6.05,3.3,'roof_mid'),(15,22.5,-11.4,-6.45,3.4,'roof_pale'),(33.02,37.6,-6,6.2,3.6,'roof_mid')):
        q=R(x0,x1,y0,y1)
        def low(k,L):
            n=max(1,round(L/3.6));run(s,L,[(0,h,[(L*(i+.5)/n,1.5,1.1,1.5,W((.5,),(.7,),'frame_white',.15,'conc')) for i in range(n)] if L>5 else [])],m)
        walls(s,q,low);b.sweep(q,[(0,h),(.1,h+.02),(.1,h+.18),(-.2,h+.2),(-.2,h-.1)],'conc',True);flatroof(s,q,h-.02,r)
    s.ac(34.2,-4,3.62,6,'y');s.ac(36.2,-4,3.62,5,'y');s.ac(-9,-10.5,ZT-.48,5,'x');s.chimney(9.6,-9.4,ZT-.5,ZT+2.6,m,.9,.9)
    if LV>0:
        for i in range(5):b.box(4+i*2.1,5.2+i*2.1,8.6,9.5,ZT-.5,ZT+.35,'steel','b')
def pipe(b,x,z,m='zo_cast',z0=.2):
    if LV<1:return
    b.cyl(.055,z0,z-.5,m,x,-.12,6,False);b.box(x-.12,x+.12,-.24,0,z-.5,z-.15,m,'n')
    for k in range(int(z/2.5)):b.box(x-.08,x+.08,-.14,0,1+k*2.5,1.05+k*2.5,m,'n')
# ------------------------------------------------------------------ roofs of our own
def eave(s,q,top,slope,over,m,strm='zo_rend',em='wood_eave',brk=.95,tile=TB):
    s.eaves(dict(q=q,roof=('hip',slope,tile,over,0,em),top=top,strm=strm,m=m,lv=LV,brk=brk if LV>0 else 0))
def gable(s,x0,x1,y0,y1,z,slope,tile,ov,gv,vm,m,th=.34,purl=True):
    """gabled roof, ridge along x, deep verge with boards and purlin ends; z = wall top on the long sides"""
    b=s.b;c=(y0+y1)/2;hw=(y1-y0)/2;zr=z+hw*slope+.16;ze=z+.16-ov*slope;a,e=x0-gv,x1+gv
    for sg in(-1,1):
        f=[(a,c+sg*(hw+ov),ze),(e,c+sg*(hw+ov),ze),(e,c,zr),(a,c,zr)];b.face(f if sg<0 else f[::-1],tile);u=[(x,y,k-th*.5) for x,y,k in f];b.face(u[::-1] if sg<0 else u,'zo_cast')
        g=[(a,c+sg*(hw+ov+.02),ze-th*.5-.02),(e,c+sg*(hw+ov+.02),ze-th*.5-.02),(e,c+sg*(hw+ov+.02),ze+.03),(a,c+sg*(hw+ov+.02),ze+.03)];b.face(g if sg<0 else g[::-1],vm)
        k=ov-.04/slope;g=[(a,c+sg*(hw+ov+.02),ze+.03),(e,c+sg*(hw+ov+.02),ze+.03),(e,c+sg*(hw+k),ze+.03),(a,c+sg*(hw+k),ze+.03)];b.face(g if sg<0 else g[::-1],vm)   # top of the eave board, back into the tiles
        for x,d in((a-.02,-1),(e+.02,1)):
            g=[(x,c+sg*(hw+ov+.02),ze-th),(x,c,zr-th),(x,c,zr+.05),(x,c+sg*(hw+ov+.02),ze+.05)];b.face(g if sg*d<0 else g[::-1],vm)
            g=[(x,c+sg*(hw+ov+.02),ze-th),(x,c,zr-th),(x-d*.12,c,zr-th),(x-d*.12,c+sg*(hw+ov+.02),ze-th)];b.face(g if sg*d>0 else g[::-1],vm)
            g=[(x,c+sg*(hw+ov+.02),ze+.05),(x,c,zr+.05),(x-d*.12,c,zr-.01),(x-d*.12,c+sg*(hw+ov+.02),ze-.01)];b.face(g if sg*d<0 else g[::-1],vm)   # top of the board, down into the tiles
            if purl and LV>0:
                for t in(.12,.5,.86):
                    y=c+sg*hw*t;k=z+.16+hw*slope*(1-t)-th*.5;b.box(min(x-d*.1,x0 if d<0 else x1),max(x-d*.1,x0 if d<0 else x1),y-.13,y+.13,k-.34,k-.02,'zo_cast','')
    context.ridge(b,(a,c,zr),(e,c,zr),.13,tile)
# ------------------------------------------------------------------ 旧水利馆 = 水力实验馆 (1933, third storey 1952): west gable from three photos
def jiushui(s):
    b=s.b;m=GB;D='zo_bronze';x0,x1,y0,y1=-20.3,29.7,-12.0,7.1;q=R(x0,x1,y0,y1);ZE=14.75;SL=.40
    w2=W((1/3,2/3),(.62,),D,.2,m,.12,.05,.06,ac=.12);w3=W((1/3,2/3),(.5,),D,.2,m,.12,.05,.06,ac=.3);gt=W((.5,),(.27,.52,.77),D,.2,GR,.14,.07)
    def side(k,L):
        if k in(3,1):X=[L/2+3.7*i for i in(-2,-1,0,1,2)]
        else:n=13;X=[.9+(L-1.8)*(i+.5)/n for i in range(n)]
        lo=[(x,1.6 if k in(1,3) else 2.0,1.35,3.4,gt) for x in X]
        if k==3:lo=[(o[0]+.35*(i>2),)+o[1:] for i,o in enumerate(lo) if i!=2]+[granite_door(s,L/2+.35,1.95,.25,3.45,'館驗實力水',.38,.85,.5)]
        if k==0:
            i=3;xd=X[i]
            def dd(s,xc,w,z,h,mm):
                if LV<0:Q(s.b,xc-w/2,xc+w/2,z,z+h,0,'zo_wood');return
                reveal(s.b,xc-w/2,xc+w/2,z,z+h,.3,GR);panel_door(s.b,xc-w/2,xc+w/2,z,z+h,.3,'zo_wood')
            lo[i]=(xd,2.0,.3,3.3,dd)
        up=[(x,2.05,7.55,2.0,w2) for x in X];top=[(x,2.05,11.75,2.3,w3) for x in X]
        if k==2:
            xa=L-11.2;up=[o for o in up if abs(o[0]-xa)>1.6]+[(xa,1.3,6.15,2.6,dd2)]
            lo=[o for o in lo if o[0]<L-12.3]+[(o[0],2.0,1.35,1.1,W((.5,),(),D,.2,GR,.14,.07)) for o in lo if o[0]>=L-4]
        run(s,L,[(0,5.6,lo),(5.6,10.4,up),(10.4,ZE,top)],m)
        if k in(1,3):b.face([(0,0,ZE),(L,0,ZE),(L/2,0,ZE+L/2*SL)],m);b.box(0,L,-.07,0,14.42,14.6,'zo_verge','n');b.box(L/2-.32,L/2+.32,-.05,0,ZE+1.9,ZE+2.6,'zo_cast','n');Q(b,L/2-.22,L/2+.22,ZE+2.0,ZE+2.5,-.055,'grille')
        if k==3:
            xd=L/2+.35;steps(b,xd,2.9,.25,2,GR,.34,.5)
            for i,(a,z) in enumerate(((1.72,2.55),(1.72,2.05),(1.72,1.55),(2.42,2.55),(2.42,2.05))):plaque(b,xd+a-.31,xd+a+.31,z-.2,z+.2,'zo_brass' if i!=3 else 'zo_plaque')
            for e in(-1,1):# red palace lanterns
                if LV>0:b.box(xd+e*1.62-.03,xd+e*1.62+.03,-.3,0,3.9,3.95,'zo_red','');b.lathe([(.05,3.0),(.16,3.08),(.14,3.12)],'zo_red',6,xd+e*1.62,-.25,smooth=False);b.lathe([(.13,3.12),(.16,3.62)],'zo_glassl',6,xd+e*1.62,-.25,smooth=False);b.lathe([(.16,3.62),(.24,3.68),(.2,3.8),(.05,3.92)],'zo_red',6,xd+e*1.62,-.25,smooth=False)
            pipe(b,L-.3,10.4)
        if k==2:
            ivy(s,L,lambda x,z:min((x-(L-8.5))*.4,1.3)-.35-abs(z-8)*.16 if x>L-11 else -9,[(o[0]-o[1]/2,o[0]+o[1]/2,o[2],o[2]+o[3]) for o in up+top],14,5)
        if k==0:b.box(X[3]-1.7,X[3]+1.7,-1.9,0,3.75,3.95,'zo_cast','n');steps(b,X[3],2.6,.3,2,GR,.34,1.2)
    def dd2(s,xc,w,z,h,mm):
        if LV<0:Q(s.b,xc-w/2,xc+w/2,z,z+h,0,'zo_zinc');return
        reveal(s.b,xc-w/2,xc+w/2,z,z+h,.2,mm);panel_door(s.b,xc-w/2,xc+w/2,z,z+h,.2,'zo_zinc',.5)
    walls(s,q,side);plinth(b,q,1.2);boxcornice(s,q,10.38,'zo_white',.75,.85);gable(s,x0,x1,y0,y1,ZE,SL,TB,.95,1.0,'zo_verge',m)
    b.cyl(.35,ZE+2.2,ZE+3.4,'zo_cast',-7,2.2,10)
    # outside stair on the north side: from the west corner up to the first floor, white tube rails
    n=39;w=1.35;ya=y1+.02;yb=ya+w;xs=x0-.9;zt=6.1;t=.27
    if LV>=0:
        r=zt/n
        for i in range(n):b.box(xs+i*t,xs+(i+1)*t,ya,yb,max(0,r*(i+1)-.55),r*(i+1),'conc','s' if i%1 else 's')
        b.box(xs+n*t,xs+n*t+2.2,ya,yb,zt-.25,zt,'conc','s');xl=xs+n*t+2.2
        for x in(xs+n*t+.2,xl-.2):b.box(x-.15,x+.15,yb-.35,yb-.05,0,zt-.25,'conc','bt')
        b.box(xs+9*t,xs+n*t,ya,yb-.25,0,.01,'conc','b')
        for h in(.55,1.0):b.tube((xs,yb-.05,h+r),(xs+n*t,yb-.05,zt+h),.028,'frame_white',5);b.tube((xs+n*t,yb-.05,zt+h),(xl,yb-.05,zt+h),.028,'frame_white',5);b.tube((xl,yb-.05,zt+h),(xl,ya,zt+h),.028,'frame_white',5)
        if LV>0:
            for i in range(0,n+1,4):b.tube((xs+i*t,yb-.05,r*i),(xs+i*t,yb-.05,r*i+1.03),.022,'frame_white',5)
    else:b.face([(xs,yb,0),(xs+n*t,yb,zt-.3),(xs+n*t,yb,zt),(xs,yb,.3)][::-1],'conc');b.face([(xs,ya,.3),(xs,yb,.3),(xs+n*t,yb,zt),(xs+n*t,ya,zt)][::-1],'conc')
# ------------------------------------------------------------------ 机械工程馆 (1934)
def jixie(s):
    dim(s,-4.2,2.9);b=s.b;m='zo_greyd';D='zo_steelred';XC=-22.0
    g=W((.33,.67),(.16,.33,.5,.66,.83),D,.2,'zo_gran',.1,.06,.05,curt=.3,t=.018);u=W((.33,.67),(.25,.5,.75),D,.2,'zo_gran',.14,.09,.08,curt=.3,t=.018,ac=.06)
    ZC=9.35;ZR=10.2;k=dict(m='zo_white')
    def bays(X):return [(x,.86,1.78,2.95,g) for x in X],[(x,.86,7.05,2.05,u) for x in X]
    def wallof(L,X,z1=ZC):
        lo,up=bays(X);run(s,L,[(0,5.6,lo),(5.6,z1,up)],m)
    # long block: groups of three windows between shallow piers
    def longw(k,L):
        if k in(0,2):
            n=round((L-1.4)/5.5);B_=(L-1.4)/n;X=[.7+B_*(i+.5)+d*1.72 for i in range(n) for d in(-1,0,1)]
            if k==0:X=[x for x in X if not(XC-9.2+54.3<x<XC+9.2+54.3)]
            wallof(L,X)
            if LV>=0:
                for i in range(n+1):
                    x=.7+B_*i
                    if k==0 and XC-8.8+54.3<x<XC+8.8+54.3:continue
                    b.box(max(0,x-.36),min(L,x+.36),-.16,0,0,ZC,m,'nbt')
        else:wallof(L,[L/2+d for d in(-4.6,-2.9,0,2.9,4.6)])
    main=R(-54.3,10.3,-16.7,-3.2);walls(s,main,longw);plinth(b,main,1.6,'zo_gran',.2);boxcornice(s,main,ZC,'zo_white',.95,.82);flatroof(s,main,ZR-.02,'roof_pale')
    # projecting centre: two-window bays, one-window bays, pavilion
    for e in(-1,1):
        a,c=sorted((XC+e*4.55,XC+e*8.5));P=[(a,-16.7),(a,-20.0),(c,-20.0),(c,-16.7)] if e>0 else [(a,-16.7),(a,-20.0),(c,-20.0),(c,-16.7)]
        for i,(p,q) in enumerate(zip(P,P[1:])):
            L=math.dist(p,q)
            with edge(b,p,q):wallof(L,[L/2-.92,L/2+.92] if i==1 else [L/2])
        plinth(b,P,1.6,'zo_gran',.2,False);boxcornice(s,P,ZC,'zo_white',.95,.82,closed=False);b.fill([(x,y,ZR) for x,y in P],'roof_pale')
        a,c=sorted((XC+e*2.85,XC+e*4.55));P=[(a,-16.7),(a,-20.35),(c,-20.35),(c,-16.7)]
        with edge(b,P[1],P[2]):wallof(1.7,[.85],ZC-.1)
        for p,q in((P[0],P[1]),(P[2],P[3])):
            with edge(b,p,q):Q(b,0,math.dist(p,q),0,ZC-.1,0,m)
        plinth(b,P,1.6,'zo_gran',.2,False);boxcornice(s,P,ZC-.1,'zo_white',1.0,.86,closed=False);b.fill([(x,y,ZR-.03) for x,y in P],'roof_pale')
    # pavilion
    zc,zt=10.65,12.75;yf=-20.9;H=2.9;P=R(XC-H,XC+H,yf,-14.5)
    def pav(k,L):
        if k!=0:run(s,L,[(0,zc,[(L/2,.9,10.4-.75,.0001,lambda *a:0)][:0])],m);return
        c=L/2;pr=W((.33,.67),(.33,.67),D,.2,'zo_gran',.14,.09,.05,curt=.3,t=.018)
        def dr(s,xc,w,z,h,mm):
            x0,x1=xc-w/2,xc+w/2
            if LV<0:Q(b,x0,x1,z,z+h,0,'zo_teal');return
            reveal(b,x0,x1,z,z+h,.45,m,'zo_gran');panel_door(b,x0,x1,z,z+h,.45,'zo_teal',.85,2,(.5,.9),'glass')
            for i in range(2):
                a=x0+w/2*i+.06;e=a+w/2-.12;zl,zh=z+h-.78,z+h-.1
                if LV>0:
                    for p,q in(((a,zl),(e,zh)),((a,zh),(e,zl))):
                        d=V((q[0]-p[0],0,q[1]-p[1])).normalized()*.02;n=V((-d.z,0,d.x));A,C=V((p[0],.4,p[1])),V((q[0],.4,q[1]));b.face([A-n,C-n,C+n,A+n],'zo_teal')
        run(s,L,[(0,5.6,[(c,1.95,1.5,3.45,dr)]),(5.6,zc,[(c+e*.62,.78,7.1,1.35,pr) for e in(-1,1)])],m) if LV<0 else run(s,L,[(0,5.6,[(c,1.95,1.5,3.45,dr)]),(5.6,8.6,[(c+e*.62,.78,7.1,1.35,pr) for e in(-1,1)]),(8.6,zc,[(c+e*.62,.78,8.82,1.4,pr) for e in(-1,1)])],m)
        for e in(-1,1): # corner piers with red fluted strips and seal panels
            x=c+e*(H-.48);b.box(x-.48,x+.48,-.16,0,0,zc,m,'nbt')
            Q(b,x-.13,x+.13,8.75,10.1,-.165,'zo_red')
            if LV>0:
                for i in range(4):b.box(x-.13+.075*i,x-.095+.075*i,-.215,-.16,8.75,10.1,'zo_red','n')
            b.box(x-.48,x+.48,-.175,0,zc-.42,zc+.05,'zo_white','n');relief(b,x-.36,x+.36,zc-.3,zc-.06,-.18)
        if LV>=0:
            for e in(-1,1):lantern(b,c+e*2.45,4.55,-.16)
        plaque(b,c-2.92,c-1.92,3.2,3.85,'zo_plaque','能源与动力工程系',.115,y=-.16)
        for i in range(4):plaque(b,c+1.95,c+2.65,1.95+.52*i,2.37+.52*i,'zo_plaque' if i!=2 else 'zo_brass',y=-.16)
    walls(s,P,pav);plinth(b,P,1.6,'zo_gran',.22);boxcornice(s,P,zc,'zo_white',.82,.86,(.15,.28,.62),fr=.42)
    zb=zc+.86;b.fill([(x,y,zb) for x,y in P],'roof_pale')
    # stepped white parapet over the pavilion
    y0,y1=yf+.1,yf+.45;A=[(XC-H+.12,zb),(XC+H-.12,zb),(XC+H-.12,zt-.28),(XC+1.65,zt-.28),(XC+1.55,zt-.12),(XC+1.15,zt-.12),(XC+1.0,zt),(XC-1.0,zt),(XC-1.15,zt-.12),(XC-1.55,zt-.12),(XC-1.65,zt-.28),(XC-H+.12,zt-.28)]
    b.xz(A,y0,y1,'zo_white')
    for e in(-1,1):b.box(XC+e*(H-.3)-.17,XC+e*(H-.3)+.17,y1,-14.7,zb,zt-.4,'zo_white','b')
    for a,c,z0,z1 in((-.72,.72,zt-.62,zt-.24),(-2.5,-2.08,zt-.72,zt-.42),(2.08,2.5,zt-.72,zt-.42)):relief(b,XC+a,XC+c,z0,z1,y0-.005)
    if LV>0:b.cyl(.03,zt-1.4,zt+3.2,'steel',XC,-16,6);b.cyl(.03,zt-.6,zt+1.6,'steel',XC-2.4,-17,6)
    # portico
    yc=yf-1.0
    for e in(-1,1):
        x=XC+e*1.32;b.box(x-.34,x+.34,yc-.34,yc+.34,1.05,2.4,'zo_white','b');b.box(x-.38,x+.38,yc-.38,yc+.38,1.05,1.25,'zo_white','b');b.box(x-.3,x+.3,yc-.3,yc+.3,2.4,2.5,'zo_white','b')
        b.lathe([(.33,2.5),(.31,2.58),(.275,2.62),(.275,3.4),(.235,5.0),(.25,5.02),(.25,5.07),(.235,5.09),(.235,5.15),(.3,5.24)],'zo_white',18 if LV>1 else 10,x,yc);b.box(x-.3,x+.3,yc-.3,yc+.3,5.24,5.34,'zo_white','')
    X0,X1=XC-1.62,XC+1.62;b.box(X0,X1,yc-.27,yf,5.34,6.12,'zo_white','n');b.sweep([(X0,yf),(X0,yc-.27),(X1,yc-.27),(X1,yf)],[(0,5.5),(.03,5.5),(.03,5.56),(0,5.58)],'zo_white')
    PT=[(X0,yf),(X0,yc-.27),(X1,yc-.27),(X1,yf)];b.sweep(PT,[(0,6.06),(.07,6.08),(.09,6.16),(.3,6.2),(.3,6.3),(.36,6.34),(-.1,6.4)],'zo_white')
    if LV>1:blocks(b,PT,6.09,6.17,.13,.06,.11,'zo_white',False,inset=.05)
    b.box(X0+.1,X1-.1,yc-.2,yf,6.36,6.6,'zo_white','nb');b.box(X0+.25,X1-.25,yc-.14,yf,6.6,6.92,'zo_white','nb')
    b.push(Matrix.Translation((XC,0,0)));b.xz([(-.32,6.55),(.32,6.55)]+[(.32*math.cos(t*math.pi/12),6.85+.32*math.sin(t*math.pi/12)) for t in range(13)],yc-.21,yf,'zo_white');b.pop()
    if LV>0:text(b,'館程工械機',XC,yc-.265,5.68,.27,'zo_joint',LI,.02,1.75);b.ball(.13,XC,yc+.2,5.22,'globe',10)
    for i in range(7):
        r=.15;d=.33*(6-i);b.box(XC-1.85-.27*(6-i),XC+1.85+.27*(6-i),yc-.75-d,yf,r*i,r*(i+1),'zo_gran','nb')
    for i in range(3):b.box(XC-.98,XC+.98,yf-.75+.28*i,yf+.45,1.05+.15*i,1.2+.15*i,'zo_gran','nb')
    # link and later east wing
    A=W((.5,),(.7,),'alu_grey',.18,'conc',.1,.05,.05,ac=.35)
    def plain(ns,st,z0=.0):
        def f(k,L):
            n=max(1,round(L/3.5));X=[L*(i+.5)/n for i in range(n)];run(s,L,[(0 if j==0 else .7+st*j,.7+st*(j+1),[(x,1.9,1.6+st*j,1.9,A) for x in X]) for j in range(ns)],m)
        return f
    for q,ns,st,rm in((R(10.3,22.4,-15.6,-3.4),2,3.7,'roof_rust'),(R(22.4,38.2,-10.8,-.4),3,3.75,'roof_pale'),(R(22.7,37.7,-.4,31.2),2,3.75,'roof_pale')):
        T=.7+ns*st;walls(s,q,plain(ns,st));plinth(b,q,.6,'zo_gran',.08);b.sweep(q,[(0,T),(0,T+.45),(.1,T+.5),(.1,T+.72),(-.28,T+.74),(-.28,T)],'conc',True);flatroof(s,q,T+.05,rm)
        s.clutter(q,T+.05,8 if ns==2 and q[1][0]>30 else 3)
    s.ac(23.6,6,8.25,7,'y');s.ac(35.6,8,8.25,9,'y');s.ac(-41,-7,ZR,4,'x');s.ac(-41,-9,ZR,4,'x');s.clutter(R(-53,-32,-15,-5),ZR,5);s.clutter(R(-12,9,-15,-5),ZR,6)
def relief(b,x0,x1,z0,z1,y):
    """red seal-character relief"""
    b.box(x0,x1,y-.02,y+.02,z0,z1,'zo_red','n')
    if LV<1:return
    w=.035;b.box(x0,x1,y-.045,y-.02,z0,z0+w,'zo_red','n');b.box(x0,x1,y-.045,y-.02,z1-w,z1,'zo_red','n');b.box(x0,x0+w,y-.045,y-.02,z0+w,z1-w,'zo_red','ntb');b.box(x1-w,x1,y-.045,y-.02,z0+w,z1-w,'zo_red','ntb')
    if LV>1:
        r=random.Random(int((x0+z0)*100));n=max(2,int((x1-x0)/.09))
        for i in range(n):
            x=x0+.07+(x1-x0-.14)*(i+.5)/n;h=(z1-z0-.12);a=z0+.06+r.random()*h*.3;c=z1-.06-r.random()*h*.3;b.box(x-.012,x+.012,y-.05,y-.02,a,c,'zo_red','nb')
            if r.random()<.7:k=a+(c-a)*r.random()*.8;b.box(x-.04,x+.045,y-.048,y-.02,k,k+.022,'zo_red','n')
# ------------------------------------------------------------------ 新水利馆 (1950s; four storeys in the middle, three in the wings)
BX='zo_xin'
def raised(b,x0,x1,z0,z1,m,g=.22,d=.05):
    """raised brick border round a window"""
    if LV<1:return
    for a,c,e,f in((x0-g-.1,x0-g,z0-g-.1,z1+g+.1),(x1+g,x1+g+.1,z0-g-.1,z1+g+.1)):b.box(a,c,-d,0,e,f,m,'nb')
    for e in(z0-g-.1,z1+g):b.box(x0-g,x1+g,-d,0,e,e+.1,m,'nwe')
def spand(m='zo_rend',d=.06,frame=True):
    def f(s,xc,w,z,h,mm):
        b=s.b;x0,x1=xc-w/2,xc+w/2
        if LV<0:Q(b,x0,x1,z,z+h,0,m);return
        b.face([(x0,0,z),(x0,d,z),(x0,d,z+h),(x0,0,z+h)],mm);b.face([(x1,0,z+h),(x1,d,z+h),(x1,d,z),(x1,0,z)],mm);Q(b,x0,x1,z,z+h,d,m)
        if frame and LV>1 and h>.7:
            g=.12;P=[(x0+g,z+g),(x1-g,z+g),(x1-g,z+h-g),(x0+g,z+h-g)];b.sweep([(p[0],p[1]) for p in P][:0] or [(0,0),(0,0)][:0],[],m) if 0 else None
            for a,c,e,q in((x0+g,x1-g,z+g,z+g+.03),(x0+g,x1-g,z+h-g-.03,z+h-g)):b.box(a,c,d-.02,d,e,q,'zo_rendd','nwe')
            for a in(x0+g,x1-g-.03):b.box(a,a+.03,d-.02,d,z+g+.03,z+h-g-.03,'zo_rendd','nbt')
    return f
def scroll(b,xc,w,z,h,y,m='zo_rendd'):
    """cast grille of paired spirals"""
    if LV<1:Q(b,xc-w/2,xc+w/2,z,z+h,y,m);return
    n=max(2,round(w/(h*.8)));p=w/n;st=(18 if LV>1 else 7);t=h*.05
    for i in range(n):
        for sg in(-1,1):
            c=xc-w/2+p*(i+.5)
            for up in(0,1):
                cx=c+sg*p*.235;cz=z+h*(.27 if not up else .73);L=[]
                for k in range(st+1):a=k/st;r=min(h*.25,p*.25)*(1-.8*a);th=math.pi/2*(3 if up else 1)+sg*(-1 if up else 1)*a*3.4*math.pi;L.append((cx+r*math.cos(th),cz+r*math.sin(th)))
                for q,e in zip(L,L[1:]):
                    d=V((e[0]-q[0],e[1]-q[1]));l=max(d.length,1e-6);nx,nz=-d.y/l*t,d.x/l*t;f=[(q[0]-nx,y,q[1]-nz),(e[0]-nx,y,e[1]-nz),(e[0]+nx,y,e[1]+nz),(q[0]+nx,y,q[1]+nz)];b.face(f,m)
def lamp5(b,x,y,z,m='zo_iron'):
    """bronze standard with five cream globes"""
    b.lathe([(.16,z),(.14,z+.06),(.05,z+.12),(.045,z+.45),(.07,z+.5),(.03,z+.56),(.03,z+.64),(0,z+.64)],m,8,x,y);r=.27
    for i in range(4):a=math.pi/4+i*math.pi/2;c,q=x+r*math.cos(a),y+r*math.sin(a);b.tube((x,y,z+.38),(c,q,z+.46),.022,m,5);b.lathe([(.03,z+.44),(.08,z+.5)],m,6,c,q);bud(b,c,q,z+.5)
    bud(b,x,y,z+.62)
def bud(b,x,y,z,k=1.):b.lathe([(.07*k,z),(.125*k,z+.09*k),(.115*k,z+.17*k),(.05*k,z+.25*k),(0,z+.27*k)],'zo_cream',10 if LV>1 else 6,x,y)
def sconce2(b,x,z,y=0):
    if LV<1:return
    b.box(x-.06,x+.06,y-.06,y,z-.16,z+.02,'zo_iron','n')
    for e in(-1,1):b.tube((x,y-.05,z-.1),(x+e*.11,y-.16,z-.1),.018,'zo_iron',4);b.lathe([(0,z-.12),(.035,z-.12),(.06,z-.05),(.07,z+.12),(.045,z+.26),(0,z+.3)],'zo_cream',8,x+e*.11,y-.17)
def xinshui(s):
    b=s.b;m=BX;D='zo_bronze';ST='zo_rend'
    side=((.22,0,1),(.78,0,1),(.5,.17,.84));V3=(.17,.84)
    w1=W(side,V3,D,.17,None,curt=.3,t=.025);w4=W((.25,.5,.75),(.2,.8),D,.17,None,curt=.3,t=.03);ws=W((.24,.76),(.27,.73),D,.16,m,.1,.05,.05,curt=.1,t=.022)
    F=3.75;SILL=[1.5,5.25,9.0,12.75];HH=[2.45,2.4,2.4,2.2]
    def bay(X,w,ns,L,skip=(),extra=()):
        """rows for window columns X with rendered panels between the storeys; extra=[(k,op)] replaces whole-storey items"""
        rows=[];z=0
        for k in range(ns):
            zs=SILL[k];h=HH[k] if k<ns-1 else HH[k]-(.1 if ns==3 else 0);ops=[(x,w,zs,h,w4 if w>1.8 else w1) for x in X];ex=[o for kk,o in extra if kk==k]
            rows.append((z,zs+h,ops,ex));z2=zs+h
            if k<ns-1:rows.append((z2,SILL[k+1],[(x,w,z2+.001,SILL[k+1]-z2-.002,spand(ST)) for x in X],[]));z=SILL[k+1]
            else:z=z2
        return rows,z
    def emit(L,X,w,ns,top,extra=(),x0=0):
        rows,z=bay(X,w,ns,L,(),extra);out=[]
        for za,zb,ops,ex in rows:
            for e in ex:ops=[o for o in ops if abs(o[0]-e[0])>(o[1]+e[1])/2]+[e]
            out.append((za,zb,ops))
        run(s,L,out+[(z,top,[])],m)
    BASE=lambda P,cl=True:b.sweep(P,[(.14,0),(.14,1.05),(.06,1.1),(.06,1.28),(0,1.34)],'zo_wash',cl)
    # ---- wings
    TW=12.45;AN=8.95
    for x0,x1,ys,yn,ya in((-46.3,-27.0,-22.6,33.8,41.9),(39.9,58.4,-20.8,35.0,42.0)):
        q=R(x0,x1,ys,yn)
        def wing(k,L):
            if k==0: # south end: three columns, white marble door in the middle
                c=L/2
                def dr(s,xc,w,z,h,mm):
                    if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'glass');return
                    for e in(-1,1):b.box(xc+e*(w/2-.13)-.13,xc+e*(w/2-.13)+.13,-.12,.35,z,z+h-.28,'marble','nb')
                    b.box(xc-w/2,xc+w/2,-.12,.35,z+h-.28,z+h,'marble','n');b.box(xc-w/2-.07,xc+w/2+.07,-.2,0,z+h,z+h+.09,'marble','n');panel_door(b,xc-w/2+.26,xc+w/2-.26,z,z+h-.28,.35,'zo_black',.6,2,(.12,.95),'glass')
                def bal(s,xc,w,z,h,mm):
                    w4(s,xc,w,z,h,mm)
                    if LV>=0:b.box(xc-w/2-.2,xc+w/2+.2,-.16,.1,z-.17,z,ST,'n');[b.box(xc+e*(w/2)-.09,xc+e*(w/2)+.09,-.13,0,z-.5,z-.17,ST,'n') for e in(-1,1)]
                rows,z=bay([c-3.6,c+3.6],2.0,3,L);rr=[]
                add={0:(c,2.55,.45,3.35,dr),1:(c,1.95,SILL[1],HH[1],w4),2:(c,1.85,SILL[2],2.1,bal)};k_=0
                for za,zb,ops,_ in rows:
                    if ops and ops[0][4] is w4:ops=ops+[add[k_]];k_+=1
                    rr.append((za,zb,ops))
                run(s,L,rr+[(z,TW,[])],m);steps(b,c,2.9,.45,3,'zo_wash',.34,.5)
                if LV>=0:b.box(c-1.0,c+1.0,-.35,0,SILL[0]+2.7,SILL[0]+2.7+.001,ST,'') if 0 else None
            elif k==2:run(s,L,[(0,TW,[])],m) # its lower part stands behind the annexe
            else:
                n=round((L-1.6)/3.75);X=[.8+(L-1.6)*(i+.5)/n for i in range(n)]
                if (k==1 and x1<0) or (k==3 and x0>0): # sides towards the court / the links
                    emit(L,X,2.0,3,TW)
                else:
                    def sd(s,xc,w,z,h,mm):
                        if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'zo_wood');return
                        reveal(b,xc-w/2,xc+w/2,z,z+h,.3,'zo_wash');panel_door(b,xc-w/2,xc+w/2,z,z+h,.3,'zo_black',.6)
                    i=n//2;emit(L,X,2.0,3,TW,[(0,(X[i],2.0,.45,3.3,sd))]);b.box(X[i]-1.6,X[i]+1.6,-1.3,0,3.95,4.15,ST,'n');steps(b,X[i],2.4,.45,3,'zo_wash',.33,.8)
            for x in(.35,L-.35):pipe(b,x,TW,'zo_iron') if LV>1 and k in(1,3) else None
        walls(s,q,wing);BASE(q);eave(s,q,TW,.47,1.15,m,strm=ST)
        # two-storey annexe on the north end: flat roof, stone cornice, round-headed window
        qa=R(x0+.5,x1-.5,yn+.01,ya);P=[(x1-.5,yn),(x1-.5,ya),(x0+.5,ya),(x0+.5,yn)]
        def big(s,xc,w,z,h,mm):
            w4(s,xc,w,z,h,mm)
            if LV>=0:b.box(xc-w/2-.2,xc+w/2+.2,-.18,.05,z-.2,z,ST,'n');[b.box(xc+e*w*.36-.1,xc+e*w*.36+.1,-.13,0,z-.45,z-.2,ST,'n') for e in(-1,1)]
        def rd(s,xc,w,z,h,mm):
            zs=z+h-w/2
            if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'glass');return
            archfill(b,xc,w,zs,z+h,mm);archrev(b,xc,w,zs,z,.2,mm,sm=ST);archglass(b,xc,w,zs,z,.2,D,'glass_b',us=(.25,.75),vs=(.5,),inner=.45,spokes=2);archivolt(b,xc,zs,w/2,w/2+.32,ST)
        for k,(p,q2) in enumerate(zip(P,P[1:])):
            L=math.dist(p,q2)
            with edge(b,p,q2):run(s,L,[(0,AN-1.0,[(L/2,2.1,2.9,3.4,rd),(L/2-5,1.5,2.9,2.9,w1),(L/2+5,1.5,2.9,2.9,w1)] if k==1 else [(L/2,2.6,2.9,2.9,big)]),(AN-1.0,AN,[])],m)
        BASE(P,False);b.sweep(P,[(0,AN-.95),(.08,AN-.9),(.08,AN-.45),(.3,AN-.35),(.38,AN-.18),(.38,AN),(-.35,AN+.03),(-.35,AN-.5)],ST,False);flatroof(s,qa,AN-.45,'roof_mid')
    # ---- middle block
    x0,x1,y0,y1=-19.8,33.9,14.0,34.6;TC=16.0;C=R(x0,x1,y0,y1)
    def arc3(s,xc,w,z,h,mm):
        """door below, stone panel with rosette, round-headed window above, one tall recess"""
        zd,zw,zs=3.85,5.7,z+h-w/2;d=.34
        if LV<0:Q(b,xc-w/2,xc+w/2,z,zd,0,'glass');Q(b,xc-w/2,xc+w/2,zd,zw,0,ST);Q(b,xc-w/2,xc+w/2,zw,z+h,0,'glass');return
        archfill(b,xc,w,zs,z+h,ST);archrev(b,xc,w,zs,z,d,ST,sm='zo_wash');panel_door(b,xc-w/2,xc+w/2,z,zd,d,'zo_black',.72,2,(.12,.95),'glass')
        b.box(xc-w/2,xc+w/2,d-.12,d,zd,zd+.12,ST,'nwe');Q(b,xc-w/2,xc+w/2,zd+.12,zw,d-.02,ST);b.box(xc-w/2,xc+w/2,d-.2,d-.02,zd+.42,zd+.52,ST,'nwe');b.box(xc-w/2,xc+w/2,d-.14,d-.02,zd+.52,zd+.6,ST,'nwe')
        b.box(xc-w/2,xc+w/2,d-.1,d,zw-.1,zw,ST,'nwe')
        if LV>0:
            zr=5.0;yy=d-.03
            for r0,r1,dd in((.29,.23,.05),(.12,0,.08)):
                P=[(xc+r0*math.cos(t*math.pi/8),yy-dd,zr+r0*math.sin(t*math.pi/8)) for t in range(16)];b.face(P,'zo_rend')
                for p,q in zip(P,P[1:]+P[:1]):b.face([(p[0],yy,p[2]),(q[0],yy,q[2]),q,p],'zo_rendd')
            if LV>1:
                for t in range(16):a=t*math.pi/8;b.box(xc+.19*math.cos(a)-.02,xc+.19*math.cos(a)+.02,yy-.065,yy-.05,zr+.19*math.sin(a)-.02,zr+.19*math.sin(a)+.02,'zo_rendd','n')
        archglass(b,xc,w,zs,zw,d,D,'glass_c',us=(.2,.5,.8),vs=(((.62,0,.2)),(.62,.8,1),(.3,0,.2),(.3,.8,1)),inner=w/2*.62,spokes=3)
    def south(L):
        c=L/2;PT=3.2;aw=2.1;a3=[c-PT,c,c+PT];XB=[7.05+5.8*i for i in range(0,3)];zA=8.0
        rows=[];pairs=[]
        for e in(-1,1):
            for i in range(3):
                x=c+e*(10.45+5.75*i);pairs+=[x-1.12,x+1.12]
        sx=c+6.95;lx=c-6.95
        ar=[(x,aw,.75,zA-.75,arc3) for x in a3]
        stair=[(sx,.98,z,1.22,ws) for z in(1.95,4.72,7.5,10.25,13.0)];left=[(lx,1.5,z,1.95,w1) for z in(1.85,5.55,9.3,13.0)]
        # horizontal strips cut at every change
        solid=[]
        for k in range(4):
            solid+=[(x,1.72,SILL[k],HH[k],w1) for x in pairs]
            if k<3:zt=SILL[k]+HH[k];solid+=[((pairs[i]+pairs[i+1])/2,3.96,zt,SILL[k+1]-zt,spand(ST)) for i in range(0,len(pairs),2)]
        up=[(x,1.45,9.0,2.35,W(side,V3,D,.17,m,.12,.07,.1,curt=.4,t=.025)) for x in a3]
        def bal(s,xc,w,z,h,mm):
            w1(s,xc,w,z,h,mm)
            if LV>=0:
                for e in(-1,1):b.box(xc+e*(w/2+.12)-.12,xc+e*(w/2+.12)+.12,-.05,.02,z,z+h,ST,'nb');b.box(xc+e*(w/2)-.09,xc+e*(w/2)+.09,-.2,0,z-.5,z-.2,ST,'n')
                b.box(xc-w/2-.42,xc+w/2+.42,-.26,.05,z-.2,z,ST,'n')
        up+=[(x,1.45,12.75,2.2,bal) for x in a3]
        cols={}
        for o in ar+stair+left+solid+up:cols.setdefault((round(o[0],3)),[]).append(o)
        # merge pair columns with their spandrels: build by vertical strips
        X=[(c+e*(10.45+5.75*i)-1.98,c+e*(10.45+5.75*i)+1.98,'p') for e in(-1,1) for i in range(3)]+[(x-1.05,x+1.05,'a') for x in a3]+[(sx-.49,sx+.49,'s'),(lx-.75,lx+.75,'l')];X.sort();x=0
        for a,e,t in X:
            Q(b,x,a,0,TC,0,m);xm=(a+e)/2
            L_=[o for o in ar+stair+left+solid+up if a-.01<=o[0]-o[1]/2 and o[0]+o[1]/2<=e+.01]
            Z=sorted({0,TC}|{o[2] for o in L_}|{o[2]+o[3] for o in L_})
            for z0,z1 in zip(Z,Z[1:]):
                if z1-z0<1e-4:continue
                here=sorted((o for o in L_ if o[2]<=z0+1e-4 and o[2]+o[3]>=z1-1e-4),key=lambda o:o[0]);p=a
                for o in here:
                    if o[0]-o[1]/2>p+1e-4:Q(b,p,o[0]-o[1]/2,z0,z1,0,m)
                    p=o[0]+o[1]/2
                if e>p+1e-4:Q(b,p,e,z0,z1,0,m)
            for o in L_:o[4](s,*o[:4],m)
            x=e
        Q(b,x,L,0,TC,0,m)
        if LV>=0:
            for z in(1.95,4.72,7.5,10.25,13.0):raised(b,sx-.49,sx+.49,z,z+1.22,m)
            for z in(1.85,5.55,9.3,13.0):raised(b,lx-.75,lx+.75,z,z+1.95,m,.18)
            zs=zA-aw/2
            for x in a3:archivolt(b,x,zs,aw/2,PT/2+.02,ST,((0,.04),(.3,.05),(.34,.1),(.62,.12),(.66,.07),(1,.08)),18)
            for x in(c-1.5*PT,c-PT/2,c+PT/2,c+1.5*PT): # brick piers: granite foot, carved impost
                hw=PT/2-aw/2;x0_,x1_=(x-hw,x+hw);b.box(x0_,x1_,-.1,0,.75,1.75,'zo_wash','nb');b.box(x0_,x1_,-.05,0,1.75,zs-.72,m,'nbt')
                for g,(e0,e1,d) in enumerate(((zs-.72,zs-.6,.08),(zs-.6,zs-.2,.06),(zs-.2,zs-.08,.12),(zs-.08,zs,.17))):b.box(x0_-(.03 if g>1 else 0),x1_+(.03 if g>1 else 0),-d,0,e0,e1,ST,'n')
                if LV>1:
                    for i in range(6):xx=x0_+.08+(2*hw-.16)*i/5;b.box(xx-.035,xx+.035,-.085,-.06,zs-.56,zs-.24,'zo_rend','n')
            for e in(-1,1):sconce2(b,c+e*5.35,3.1)
            plaque(b,c-PT/2-.42,c-PT/2+.42,2.55,2.95,'zo_brass',y=-.05);plaque(b,c-PT/2-.42,c-PT/2+.42,1.95,2.45,'zo_plaque',None,y=-.05);plaque(b,c+PT/2-.36,c+PT/2+.36,2.5,2.85,'zo_brass',y=-.05);plaque(b,c+PT/2-.36,c+PT/2+.36,2.0,2.4,'zo_brass',y=-.05)
            for i in range(3):plaque(b,c-6.0,c-5.35-.02,1.7+.45*i,2.05+.45*i,'zo_brass');
        # five granite steps between stone blocks with bronze lamps
        steps(b,c,11.0,.75,5,'zo_wash',.36,1.9)
        for e in(-1,1):
            x=c+e*6.45;b.box(x-.95,x+.95,-3.4,-.15,0,.78,'zo_wash','nb');b.box(x-1.0,x+1.0,-3.45,-.15,.78,.92,'zo_wash','n')
            b.box(x-.28,x+.28,-2.1,-1.54,.92,2.35,ST,'b');b.box(x-.35,x+.35,-2.17,-1.47,.92,1.12,ST,'b');b.box(x-.35,x+.35,-2.17,-1.47,2.35,2.5,ST,'')
            if LV>0:
                for g in(-.17,0,.17):b.box(x+g-.03,x+g+.03,-2.13,-2.1,1.2,2.25,'zo_rendd','n')
                lamp5(b,x,-1.82,2.5)
        if LV>0: # ramp with rails on the east side
            xa,xb=c+7.5,c+13.2;b.face([(xa,-2.9,.75),(xb,-2.9,0.02),(xb,-1.5,.02),(xa,-1.5,.75)],'zo_wash');b.face([(xa,-2.9,0),(xb,-2.9,0),(xb,-2.9,.02),(xa,-2.9,.75)],'zo_wash')
            for y in(-2.85,-1.55):
                for h in(.5,.9):b.tube((xa,y,.75+h),(xb,y,h),.022,'zo_brass',5)
                for i in range(6):f=i/5;b.tube((xa+(xb-xa)*f,y,.75*(1-f)),(xa+(xb-xa)*f,y,.75*(1-f)+.92),.02,'zo_brass',5)
    def north(L):
        c=L/2;X=[c+e*(4.4+3.85*i) for e in(-1,1) for i in range(6)];za=8.2;w=2.9
        def ar(s,xc,w,z,h,mm):
            zs=z+h-w/2;d=.3
            if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'glass');return
            archfill(b,xc,w,zs,z+h,ST);archrev(b,xc,w,zs,z,d,ST,sm='zo_wash');P=3.95
            Q(b,xc-w/2,xc+w/2,z,P,d,'glass_b');bars(b,xc-w/2,xc+w/2,z,P,d,(.02,.21,.5,.79,.98),(.72,.985,(.4,0,.21),(.4,.79,1)),'zo_black',.035)
            if LV>1:
                for e in(-1,1):b.tube((xc+e*.1,d-.1,z+.8),(xc+e*.1,d-.1,z+1.7),.018,'steel',5)
            b.box(xc-w/2,xc+w/2,d-.2,d,P,P+.3,ST,'nwe');b.box(xc-w/2,xc+w/2,d-.12,d,P+.3,P+.55,ST,'nwe');Q(b,xc-w/2,xc+w/2,P+.55,P+1.35,d,'zo_joint');scroll(b,xc,w,P+.6,.7,d-.02);b.box(xc-w/2,xc+w/2,d-.14,d,P+1.35,P+1.5,ST,'nwe')
            archglass(b,xc,w,zs,P+1.5,d,D,'glass_c',us=(.18,.5,.82),spokes=3)
        def tri(s,xc,w,z,h,mm):
            w1(s,xc,w,z,h,mm)
        rows=[(0,za,[(x,1.95,1.5,2.45,w4) for x in X]+[]),]
        out=[]
        # strips by storey; the porch arch crosses two of them, so it gets its own vertical strip
        a,e=c-w/2,c+w/2
        def half(x0,x1,ox):
            Xs=[x for x in X if x0<x<x1]
            for k in range(4):
                zs=SILL[k];z0=0 if k==0 else zs;run(s,x1,[(z0,zs+HH[k],[(x,1.95,zs,HH[k],w4) for x in Xs])],m,x0);zt=zs+HH[k]
                if k<3:run(s,x1,[(zt,SILL[k+1],[(x,1.95,zt+.001,SILL[k+1]-zt-.002,spand(ST)) for x in Xs])],m,x0)
            Q(b,x0,x1,zt,TC,0,m)
        half(0,a,0);half(e,L,0);Q(b,a,e,0,.75,0,m);ar(s,c,w,.75,za-.75,m);Q(b,a,e,za,9.0,0,m);T=[(c+d,.86,9.0,2.3,W((.5,),V3,D,.17,None)) for d in(-.98,0,.98)];T2=[(c+d,.86,12.75,2.2,W((.5,),V3,D,.17,None)) for d in(-.98,0,.98)]
        run(s,e,[(9.0,12.75,T),(12.75,TC,T2)],m,a)
        if LV>=0:
            archivolt(b,c,za-w/2,w/2,w/2+.55,ST,((0,.05),(.3,.06),(.34,.11),(.7,.12),(.75,.07),(1,.08)),20)
            for g in(-1,1):x=c+g*(w/2+.28);b.box(x-.28,x+.28,-.07,0,0.75,za-w/2-.16,ST,'nb');b.box(x-.33,x+.33,-.16,0,za-w/2-.16,za-w/2,ST,'n');sconce2(b,c+g*2.9,3.1)
            b.box(c-1.85,c+1.85,-.42,.05,8.7,8.95,ST,'n');[b.box(c+d-.1,c+d+.1,-.34,0,8.3,8.7,ST,'n') for d in(-1.6,-.55,.55,1.6)]
        steps(b,c,4.4,.75,5,'zo_wash',.36,1.2)
        for g in(-1,1):b.box(c+g*3.2-.9,c+g*3.2+.9,-2.9,-.14,0,.95,'zo_wash','nb')
    def mid(k,L):
        if k==0:south(L)
        elif k==2:north(L)
        else:
            n=4;X=[L*(i+.5)/n for i in range(n)];run(s,L,[(0,12.2,[]),(12.2,TC,[(x,1.95,12.75,2.2,w4) for x in X])],m)
    walls(s,C,mid);BASE([(x1,y0),(x1,y1),(x0+26.85+2.2,y1)],False);BASE([(x0+26.85-2.2,y1),(x0,y1),(x0,y0),(x0+26.85-7.5,y0)],False);BASE([(x0+26.85+7.4,y0),(x1,y0)],False);eave(s,C,TC,.47,1.2,m,strm=ST)
    # ---- flat links
    for a,c in((-27.0,-19.8),(33.9,39.9)):
        TL=11.6
        for p,q in(((a,15.4),(c,15.4)),((c,33.0),(a,33.0))):
            L=math.dist(p,q)
            with edge(b,p,q):emit(L,[L/2],2.0,3,TL)
        for y,o in((15.4,1),(33.0,-1)):
            pa=[(a,y),(c,y)] if o>0 else [(c,y),(a,y)];b.sweep(pa,[(0,TL),(.2,TL+.06),(.25,TL+.3),(-.3,TL+.32),(-.3,TL-.2)],ST);BASE(pa,False)
        b.fill([(a,15.4,TL),(c,15.4,TL),(c,33,TL),(a,33,TL)],'roof_mid')
        s.ac(a+1,18,TL,8,'y');s.ac(c-1.2,19,TL,7,'y')
# ------------------------------------------------------------------ wall with any rectangular holes
def holes(s,L,z0,z1,H,m):
    """H=[(x0,x1,za,zb,fn or None)]: one flat wall 0..L, solid parts merged between the levels"""
    b=s.b;H=[(max(0,a),min(L,c),max(z0,e),min(z1,f),g) for a,c,e,f,g in H];Z=sorted({z0,z1}|{round(h[2],3) for h in H}|{round(h[3],3) for h in H});rows=[]
    for a,c in zip(Z,Z[1:]):
        if c-a<1e-3:continue
        x=0;S=[]
        for h in sorted((h for h in H if h[2]<a+2e-3 and h[3]>c-2e-3),key=lambda h:h[0]):
            if h[0]>x+1e-3:S.append((round(x,3),round(h[0],3)))
            x=max(x,h[1])
        if x<L-1e-3:S.append((round(x,3),round(L,3)))
        if rows and rows[-1][2]==S:rows[-1][1]=c
        else:rows.append([a,c,S])
    for a,c,S in rows:
        for e,f in S:Q(b,e,f,a,c,0,m)
    for a,c,e,f,g in H:
        if g:g(s,(a+c)/2,c-a,e,f-e,m)
def pre(s,path,z0,z1,m='zo_pale',out=.08,back=.35,low=.6,closed=False,joint=1.25,bot=None):
    """precast parapet band with open joints"""
    b=s.b;b.sweep(path,[(0 if bot is None else -bot,z0),(out,z0),(out,z1),(-back,z1),(-back,z1-low)],m,closed)
    if LV>1:
        P=list(path)+([path[0]] if closed else [])
        for p,q in zip(P,P[1:]):
            L=math.dist(p,q);n=int(L/joint)
            with edge(b,p,q):
                for i in range(1,n):x=L*i/n;Q(b,x-.009,x+.009,z0,z1,-out-.004,'zo_joint')
                Q(b,0,L,(z0+z1)/2-.007,(z0+z1)/2+.007,-out-.004,'zo_joint') if z1-z0>1.6 else None
def mansard(b,O,I,z0,z1,z2,mb,ms,seam,step=1.0,band=None,skip=()):
    """drum O from z0 to z1, slope from O to I up to z2 with standing seams; band(i,L) may dress the drum"""
    N=len(O)
    for i in range(N):
        j=(i+1)%N;p,q,u,v=V((*O[i],z1)),V((*O[j],z1)),V((*I[i],z2)),V((*I[j],z2));L=(q-p).length;t=(q-p).normalized();n=(q-p).cross(u-p).normalized()
        if i not in skip:
            if band and LV>0:
                with edge(b,O[i],O[j]):band(i,L)
            else:b.face([(*O[i],z0),(*O[j],z0),(*O[j],z1),(*O[i],z1)],mb)
        b.face([p,q,v,u] if (v-u).length>.05 else [p,q,u],ms)
        if LV<1:continue
        K=max(1,round(L/step));a0=(u-p).dot(t);w=(v-u).length;up=(u-p)-t*a0;w_=t*(.03 if LV>1 else .05);k_=.05 if LV>1 else .025
        for e in range(0,K+1):
            x=L*e/K;T=1.
            if w<.05:g=u;lo=p+t*x
            else:
                if x<a0:T=x/max(a0,1e-3)
                elif x>a0+w:T=(L-x)/max(L-a0-w,1e-3)
                if T<.06:continue
                lo=p+t*x;g=lo+up*T
            b.face([lo-w_+n*k_,lo+w_+n*k_,g+w_*(.2 if w<.05 else 1)+n*k_,g-w_*(.2 if w<.05 else 1)+n*k_],seam)
        for f in(.5,):
            if ms!='zo_pinkroof' and (v-u).length>.05:a,c=p.lerp(u,f)+n*.03,q.lerp(v,f)+n*.03;h=(u-p).normalized()*.03;b.face([a-h,c-h,c+h,a+h],seam)
def octo(cx,cy,x,y,k):return [(cx-x+k,cy-y),(cx+x-k,cy-y),(cx+x,cy-y+k),(cx+x,cy+y-k),(cx+x-k,cy+y),(cx-x+k,cy+y),(cx-x,cy+y-k),(cx-x,cy-y+k)]
PLAIN.update(zo_pinkroof=((.27,.175,.14),.5,.3),zo_brown=((.075,.045,.04),.55,.3),zo_alu=((.26,.27,.28),.45,.5),zo_slate=((.13,.15,.165),.45,.5),zo_seam=((.075,.085,.095),.45,.5),zo_gpaintd=((.17,.178,.19),.85,0),zo_terr=((.36,.33,.31),.7,0),zo_maroon=((.085,.012,.012),.4,0))
# ------------------------------------------------------------------ 李文正馆 (Kwan & Associates, 2016): from the measured elevations, section and plans of the architects and eight photos
BL='zo_liw'
def pane(us=1,vs=(.28,.73),rev=.42,fm='zo_black',curt=.12,t=.024):
    u=tuple(i/us for i in range(1,us))
    def f(s,xc,w,z,h,m):
        b=s.b;x0,x1=xc-w/2,xc+w/2;v=vs if h<4.5 else (.14,.35,.48,.52,.65,.86)
        if h<1.3:v=()
        if LV<0:Q(b,x0,x1,z,z+h,0,'glass_b' if s.rng.random()<.5 else 'glass');return
        r=s.rng.random();reveal(b,x0,x1,z,z+h,rev,m);glazed(b,x0,x1,z,z+h,rev,u,v,fm,'glass_c' if r<curt else ('glass_b' if r<.55 else 'glass'),t,.045)
    return f
def liwz(s):
    b=s.b;m=BL;FM='zo_black';P1,P2,P3,P4=pane(1),pane(2),pane(3),pane(4);WF=4.0
    def hl(rows,x0,k,zz):
        """rows=[(px0,px1,panes)] of the drawing -> holes at the levels zz"""
        return [((a-x0)/k,(c-x0)/k,zz[0],zz[1],{1:P1,2:P2,3:P3,4:P4}[n]) for a,c,n in rows]
    ZT=12.0;ZP=13.15
    # --- east front
    def east(L):
        k=33.5;x=209;H=hl([(232,271,1),(279,318,1),(326,411,2),(435,475,1),(498,584,2),(592,632,1),(639,678,1),(701,740,1),(764,850,2),(857,896,1),(904,943,1),(967,1006,1),(1030,1069,1),(1077,1115,1),(1123,1209,2),(1232,1271,1)],x,k,(8.1,11.7))
        H+=hl([(232,271,1),(279,365,2),(372,411,1),(435,475,1),(498,537,1),(545,584,1),(592,678,2),(701,740,1),(764,803,1),(811,850,1),(857,943,2),(967,1006,1)],x,k,(4.1,7.75))+hl([(1030,1115,2),(1123,1162,1),(1170,1209,1),(1232,1271,1)],x,k,(5.2,7.75))
        H+=hl([(498,537,1),(545,632,2),(639,740,3),(764,850,2),(1030,1069,1),(1077,1162,2),(1170,1271,3)],x,k,(.18,3.8))
        def door(s,xc,w,z,h,mm):
            if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'glass');return
            reveal(b,xc-w/2,xc+w/2,z,z+h,.42,mm);glazed(b,xc-w/2,xc+w/2,z,z+h,.42,(.3,.5,.7),(.73,),FM,'glass',.03);b.box(xc-w/2,xc+w/2,-.7,.42,2.72,2.86,FM,'')
        H+=[((232-x)/k,(365-x)/k,.05,3.8,door),((857-x)/k,(1006-x)/k,.05,3.8,door)]
        holes(s,L,0,ZT,H,m)
        if LV>0:b.box((435-x)/k,(475-x)/k,-.04,0,2,3.8,'zo_pale','n');b.box(.6,5.3,-1.3,0,0,.05,'zo_gran','b')
    # --- north front, seen from the forecourt; local x runs from the east end
    def north(L):
        k=24.35;x=361;d=lambda px:max(.12,(px-862)/278*4.0)
        H=hl([(378,453,3),(458,487,1),(492,555,2),(572,635,2),(640,669,1),(674,703,1),(720,748,1),(767,795,1),(800,829,1),(834,863,1),(868,942,3)],x,k,(8.05,11.7))
        H+=hl([(378,407,1),(424,453,1),(458,487,1),(492,555,2),(767,795,1),(800,829,1)],x,k,(4.05,7.7))+hl([(378,407,1),(424,453,1),(767,795,1),(800,829,1),(1188,1217,1),(1257,1285,1)],x,k,(.12,3.72))
        H+=hl([(458,487,1),(492,555,2)],x,k,(.12,1.05))
        H+=[h for a,c,n in((834,897,2),(914,942,1)) for h in hl([(a,c,n)],x,k,(d((a+c)/2),7.7))]+[h for a,c,n in((960,1023,2),(1028,1057,1),(1062,1091,1),(1109,1137,1)) for h in hl([(a,c,n)],x,k,(d((a+c)/2),11.7))]
        H+=hl([(1155,1183,1),(1188,1217,1),(1222,1285,2),(1303,1331,1),(1348,1377,1),(1382,1411,1)],x,k,(WF+.05,11.7))
        def hall(s,xc,w,z,h,mm):
            x0,x1=xc-w/2,xc+w/2
            if LV<0:Q(b,x0,x1,z,z+h,0,'glass');return
            reveal(b,x0,x1,z,z+h,1.1,mm);glazed(b,x0,x1,z,z+h,1.1,[i/8 for i in range(1,8)],(.4,.52,.76),FM,'glass',.035)
            b.box(x0+.75,x1-.75,-2.3,1.1,2.95,3.2,FM,'');b.box(x0+.75,x1-.75,-2.2,1.1,2.9,2.95,'zo_alu','t')
            for i in(0,1):a=xc+(-1.6 if i==0 else .1);b.box(a,a+.06,.98,1.1,.0,2.9,FM,'b');b.box(a+1.44,a+1.5,.98,1.1,.0,2.9,FM,'b')
            if LV>1:
                for i in range(12):px=x0+1.0+(w-2)*i/11;b.box(px-.02,px+.02,-2.25,-2.2,2.95,3.2,'zo_alu','')
        def dr(s,xc,w,z,h,mm):
            if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'zo_louvre');return
            reveal(b,xc-w/2,xc+w/2,z,z+h,.5,mm);glazed(b,xc-w/2,xc+w/2,z,z+h,.5,(.5,),(.72,),FM,'glass',.035)
        def louv(s,xc,w,z,h,mm):
            x0,x1=xc-w/2,xc+w/2
            if LV<1:Q(b,x0,x1,z,z+h,0,'zo_louvre');return
            reveal(b,x0,x1,z,z+h,.4,mm);Q(b,x0,x1,z,z+h,.4,'zo_louvre');n=int(h/.16)
            for i in range(n if LV>1 else 0):b.box(x0,x1,.3,.4,z+h*i/n+.03,z+h*i/n+.09,'zo_alu','nwe')
            for i in range(5):px=x0+w*i/4;b.box(max(x0,px-.04),min(x1,px+.04),.27,.4,z,z+h,'zo_louvre','nb')
        H+=[((572-x)/k,(748-x)/k,.02,7.7,hall),((1303-x)/k,(1331-x)/k,.02,3.0,dr),((1348-x)/k,(1445-x)/k,.02,3.7,louv),((1416-x)/k,L,WF,11.85,None)]
        holes(s,L,0,ZT,H,m);b.box((1295-x)/k,(1340-x)/k,-1.2,0,3.05,3.2,FM,'n')
        if LV>0:text(b,'李文正馆',(507-x)/k,-.02,2.05,.92,'zo_letter',XING,.06,1.12);text(b,'MOCHTAR RIADY LIBRARY',(507-x)/k,-.02,1.62,.23,'zo_letter',ROMAN,.03,1.0)
        g0=(1416-x)/k;reveal(b,g0,g0+.001,WF,11.85,.5,m,top=False) if 0 else None
        if LV>=0:b.face([(g0,0,WF),(g0,.55,WF),(g0,.55,11.85),(g0,0,11.85)],m);glazed(b,g0,L-.55,WF,11.85,.55,(.5,),(.14,.35,.48,.52,.65,.86),FM,'glass_b',.03)
        else:Q(b,g0,L,WF,11.85,0,'glass_b')
    # --- west front: local x runs from the north end
    def west(L):
        k=34.2;x=60;H=hl([(146,185,1),(192,232,1),(257,297,1),(322,407,2),(417,456,1),(464,503,1)],x,k,(WF+.05,11.75))+[((527-x)/k,(800-x)/k,8.4,11.75,pane(7))]
        H+=hl([(527,567,1),(592,631,1),(639,679,1),(687,726,1),(734,773,1)],x,k,(4.1,7.8))+hl([(192,232,1),(257,297,1),(417,456,1),(464,503,1),(592,679,2),(687,726,1),(734,773,1)],x,k,(.2,3.8))+hl([(257,297,1),(322,361,1),(417,456,1),(527,567,1),(592,773,4)],x,k,(-3.9,-.15))+[(0,2.28,WF,11.85,None)]
        holes(s,L,-4.15,ZT,H,m)
        if LV>=0:b.face([(2.28,0,11.85),(2.28,.55,11.85),(2.28,.55,WF),(2.28,0,WF)],m);glazed(b,.55,2.28,WF,11.85,.55,(.5,),(.14,.35,.48,.52,.65,.86),FM,'glass_b',.03)
        else:Q(b,0,2.28,WF,11.85,0,'glass_b')
    X0,YN,XE,YS=-11.2,32.4,47.6,-13.0;XG=34.4;YW=10.4
    with edge(b,(XE,YS),(XE,19.5)):east(19.5-YS)
    with edge(b,(XG,YN),(X0,YN)):north(XG-X0)
    with edge(b,(X0,YN),(X0,YW)):west(YN-YW)
    b.face([(X0,YN,11.85),(X0+2.4,YN,11.85),(X0+2.4,YN-2.4,11.85),(X0,YN-2.4,11.85)],'zo_pale');b.face([(X0,YN,WF),(X0,YN-2.4,WF),(X0+2.4,YN-2.4,WF),(X0+2.4,YN,WF)],m)
    for p,q in(((XE,19.5),(46.4,19.5)),((XG,31.3),(XG,YN))):
        with edge(b,p,q):Q(b,0,math.dist(p,q),0,ZT,0,m)
    # glass corners beside the brick tower
    def cw(p,q,z0,z1,n,vs,g='glass_b',fm=FM):
        with edge(b,p,q):
            L=math.dist(p,q);glazed(b,0,L,z0,z1,0,[i/n for i in range(1,n)],vs,fm,g,.03,.05)
    VS=[z/ZP for z in(1.05,2.75,3.8,4.1,5.1,6.8,7.8,8.1,9.1,10.8,11.8,12.1)]
    for p,q,n in(((46.4,19.5),(46.4,23.7),4),((46.4,23.7),(42.8,23.7),3),((38.7,27.6),(38.7,31.3),3),((38.7,31.3),(34.4,31.3),4)):cw(p,q,0,ZP,n,VS)
    for P in([(46.4,19.5),(46.4,23.7),(42.8,23.7)],[(38.7,27.6),(38.7,31.3),(34.4,31.3)]):b.sweep(P,[(.0,ZP),(.07,ZP),(.07,ZP+.1),(-.3,ZP+.1),(-.3,12.4)],FM)
    slot=pane(1,(.2,.4,.6,.8),.25)
    def tower(k,L):
        H=[]
        if k==0:H=[(L-1.25,L-.55,z,z+3.6,P1) for z in(.15,4.1,8.05,11.75)]
        if k==1:H=[(.75,1.45,z,z+3.6,P1) for z in(.15,4.1,8.05,11.75)]
        holes(s,L,0,15.6,H,m)
    for k,(p,q) in enumerate((((42.8,23.7),(42.8,27.6)),((42.8,27.6),(38.7,27.6)))):
        with edge(b,p,q):tower(k,math.dist(p,q))
    # --- set-back fourth floor
    A0,A1,C0,C1=-6.2,42.8,-5.2,27.6;g4=pane(1,(.45,),.3,curt=.2);E0,E1=18.8,25.7;GW0,GW1=6.2,33.6;MS=-1.06
    def w4(p,q,z,xs,zb=13.1,zt=15.2,z1=15.6,extra=()):
        with edge(b,p,q):holes(s,math.dist(p,q),z,z1,[(a,c,zb,zt,g4) for a,c in xs]+list(extra),m)
    ku=lambda px:(38.7-47.6)+(px-43)/24.35 if 0 else (px-43)/24.35-(47.6-38.7)
    w4((38.7,27.6),(E1,27.6),12.0,[(ku(a),ku(c)) for a,c in((293,316),(328,350),(378,400),(412,435))]);ke=lambda px:(px-43)/24.35-(47.6-E0)
    w4((E0,27.6),(A0,27.6),12.0,[(ke(a),ke(c)) for a,c in((802,825),(836,858),(869,891),(903,925),(997,1019),(1031,1053),(1064,1086),(1097,1119),(1191,1213),(1225,1247),(1320,1337))])
    kn=lambda px:(px-467)/33.5+(-9.5+4.3+0);w4((42.8,C0),(42.8,23.7),12.0,[((a-467)/33.5,(c-467)/33.5) for a,c in((548,578),(594,624),(639,669),(685,716),(814,846),(860,892),(905,938),(951,983),(1080,1112),(1126,1158),(1172,1204),(1218,1249))])
    w4((A0,27.6),(A0,C0),8.2,[((a-225)/34.2,(c-225)/34.2) for a,c in((250,273),(548,582),(596,629),(643,675),(689,722),(821,853),(867,899),(914,946))])
    with edge(b,(A0,C0),(GW0,C0)):holes(s,GW0-A0,0,15.6,[(3.0,3.95,13.0,15.1,g4),(4.4,5.35,12.0,15.1,g4),(5.8,6.75,13.0,15.1,g4),(9.8,10.8,12.0,15.1,g4)],m)
    with edge(b,(GW1,C0),(A1,C0)):Q(b,0,A1-GW1,12.0,15.6,0,m)
    for p,q in(((GW0,C0),(GW0,MS)),((GW1,MS),(GW1,C0))):
        with edge(b,p,q):Q(b,0,math.dist(p,q),0,15.6,0,m)
    with edge(b,(GW1,C0),(GW1,YS)):holes(s,C0-YS,0,ZT,[(.6+2.4*i,2.5+2.4*i,z,z+3.5,P2) for i in range(3) for z in(.2,4.15,8.1)],m)
    U=[(GW1,MS),(GW1,C0),(A1,C0),(A1,23.7),(42.8,27.6),(E1,27.6)];U2=[(E0,27.6),(A0,27.6),(A0,C0),(GW0,C0),(GW0,MS)]
    for P in(U,U2):pre(s,P,15.6,17.3,joint=1.3)
    b.fill([(GW0,MS),(GW0,C0),(A0,C0),(A0,27.6),(E0,27.6),(E0,23.4),(E1,23.4),(E1,27.6),(A1,27.6),(A1,C0),(GW1,C0),(GW1,MS)][::-1],'zo_felt') if 0 else b.fill([(x,y,16.75) for x,y in[(GW0,MS),(GW0,C0),(A0,C0),(A0,27.6),(E0,27.6),(E0,23.4),(E1,23.4),(E1,27.6),(A1,27.6),(A1,C0),(GW1,C0),(GW1,MS)][::-1]],'roof_mid')
    # sloping glass over the entrance, between raked precast cheeks
    for x,sg in((E0,1),(E1,-1)):
        f=[(x,27.6,12.4),(x,23.4,12.4),(x,23.4,19.3),(x,24.2,19.0),(x,27.6,15.9)];b.face(f[::-1] if sg>0 else f,'zo_pale');g=[(x-sg*.35,y,z) for _,y,z in f];b.face(g if sg>0 else g[::-1],'zo_pale');b.face([(x,24.2,19.0),(x,27.6,15.9),(x-sg*.35,27.6,15.9),(x-sg*.35,24.2,19.0)][::sg],'zo_pale');b.face([(x,27.6,12.4),(x,27.6,15.9),(x-sg*.35,27.6,15.9),(x-sg*.35,27.6,12.4)][::-sg],'zo_pale')
    Fz=[(27.25,12.4),(27.25,15.6),(24.0,18.7),(23.45,19.3)]
    for (y0,z0),(y1,z1) in zip(Fz,Fz[1:]):
        b.face([(E1,y0,z0),(E0,y0,z0),(E0,y1,z1),(E1,y1,z1)],'glass_b')
        if LV>0:
            for i in range(8):
                x=E0+(E1-E0)*i/7;b.tube((x,y0+.02,z0+.02),(x,y1+.02,z1+.02),.035,FM,4)
            b.tube((E0,y0+.02,z0+.02),(E1,y0+.02,z0+.02),.035,FM,4)
    # drum of metal and glass, sloping metal roof
    cx,cy=18.22,11.17;O=octo(cx,cy,20.27,12.23,4.1);I=[(2.1,3.1),(34.3,3.1)];x0,x1,y0,y1=2.1,34.35,3.1,19.3;IN=[(x0,y0),(x1,y0),(x1,y0),(x1,y1),(x1,y1),(x0,y1),(x0,y1),(x0,y0)]
    def band(i,L):
        n=max(3,round(L/1.35));w=L/n;lo=16.7
        for j in range(n):
            g=j%3!=1
            a,c=w*j,w*(j+1)
            if g:Q(b,a+.04,c-.04,lo,19.2,0,'glass_b')
            else:Q(b,a,c,lo,19.3,-.05,'zo_slate')
            b.box(max(0,a-.04),min(L,a+.04),-.08,0,lo,19.3,FM,'nbt')
        b.box(0,L,-.1,0,19.18,19.34,FM,'n')
    mansard(b,O,IN,16.7,19.3,22.1,'glass','zo_slate','zo_seam',1.35,band,skip=(0,))
    for p,q in((O[0],(GW0,O[0][1])),((GW1,O[0][1]),O[1])): # drum beside the leaning glass wall
        with edge(b,p,q):band(0,math.dist(p,q)) if LV>0 else Q(b,0,math.dist(p,q),16.7,19.3,0,'glass_b')
    if LV>=0: # inner side of the two ends of the metal roof, seen past the leaning glass
        for i in(1,7):j=(i+1)%8;p,q,v,u=(V((*O[i],19.3)),V((*O[j],19.3)),V((*IN[j],22.1)),V((*IN[i],22.1)));k=(q-p).cross(((v+u)/2-p)).normalized()*-.02;F=[p+k,q+k,v+k,u+k] if (v-u).length>.05 else [p+k,q+k,u+k];b.face(F[::-1],'zo_slate')
    b.sweep([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(.05,22.05),(.05,22.2),(-.3,22.2),(-.3,19.8)],'zo_alu',True);b.fill([(x0,y0,19.85),(x1,y0,19.85),(x1,y1,19.85),(x0,y1,19.85)],'roof_mid')
    if LV>=0:
        for i in range(4):
            a=12.6+2.65*i;K=6;Pz=[(a+1.25-1.25*math.cos(math.pi*k/K),20.35+.75*math.sin(math.pi*k/K)) for k in range(K+1)]
            for (u,z),(v,w) in zip(Pz,Pz[1:]):b.face([(u,4.8,z),(v,4.8,w),(v,17.6,w),(u,17.6,z)][::-1] if 0 else [(u,17.6,z),(u,4.8,z),(v,4.8,w),(v,17.6,w)],'skylight',None,False)
            b.face([(u,4.8,z) for u,z in Pz][::-1],'zo_alu');b.face([(u,17.6,z) for u,z in Pz],'zo_alu');b.box(a-.03,a+2.53,4.8,17.6,19.85,20.35,'zo_alu','bt')
            if LV>0:
                for j in range(1,8):
                    y=4.8+1.6*j
                    for (u,z),(v,w) in zip(Pz,Pz[1:]):b.tube((u,y,z+.02),(v,y,w+.02),.03,'zo_alu',4)
        b.box(28.6,33.9,9.5,17.8,19.85,21.5,'zo_alu','b')
    # south court: the long leaning glass wall, dark and glass strips above
    zt=13.0;yb=-5.5;n=20;W_=(GW1-GW0)/n;ZR=(1.1,2.9,4.0,5.2,6.9,8.0,9.2,10.9,12.0);fy=lambda z:yb+(MS-yb)*z/zt
    b.face([(GW0,yb,0),(GW1,yb,0),(GW1,MS,zt),(GW0,MS,zt)],'glass_b');U_=V((0,zt,-(MS-yb))).normalized() # outward is -y, down is seen by the ground
    N=V((0,-zt,(MS-yb))).normalized()
    if LV>=0:
        for i in range(n+1):
            x=GW0+W_*i;d=.05 if i%2 else .08;b.face([(x-d/2,yb+N.y*.06,N.z*.06),(x+d/2,yb+N.y*.06,N.z*.06),(x+d/2,MS+N.y*.06,zt+N.z*.06),(x-d/2,MS+N.y*.06,zt+N.z*.06)],FM)
            if LV>1:b.face([(x+d/2,yb,0),(x+d/2,yb+N.y*.06,N.z*.06),(x+d/2,MS+N.y*.06,zt+N.z*.06),(x+d/2,MS,zt)][::-1],FM);b.face([(x-d/2,yb,0),(x-d/2,yb+N.y*.06,N.z*.06),(x-d/2,MS+N.y*.06,zt+N.z*.06),(x-d/2,MS,zt)],FM)
        for z in ZR:y=fy(z);b.face([(GW0,y+N.y*.05-.0,z-.035),(GW1,y+N.y*.05,z-.035),(GW1,fy(z+.07)+N.y*.05,z+.035),(GW0,fy(z+.07)+N.y*.05,z+.035)],FM)
    for sx,sg in((GW0,1),(GW1,-1)):f=[(sx,yb,0),(sx,C0,0),(sx,C0,(C0-yb)/(MS-yb)*zt)];b.face(f if sg<0 else f[::-1],m)
    with edge(b,(GW0,MS),(GW1,MS)):
        L=GW1-GW0;n=26
        for j in range(n):
            a,c=L*j/n,L*(j+1)/n;Q(b,a,c,zt,19.3,0,'glass_b' if j%3!=1 else 'zo_slate')
            if LV>0:b.box(max(0,a-.03),a+.03,-.06,0,zt,19.3,FM,'nbt')
        b.box(0,L,-.12,0,zt-.05,zt+.18,FM,'n');b.box(0,L,-.1,0,19.18,19.34,FM,'n')
        if LV>0:b.box(0,L,-.07,0,16.0,16.08,FM,'n')
    if LV>0: # glass canopies over the garden doors
        for x in(9.5,17.4,25.3):
            b.box(x-2.6,x+2.6,yb-2.2,yb+1.02,2.9,2.93,'skylight','');[b.box(x+e*2-.05,x+e*2+.05,yb-2.2,yb+.95,2.65,2.9,FM,'') for e in(-1,0,1)]
    # third-floor roof and parapet
    b.fill([(x,y,12.45) for x,y in[(XE,YS),(XE,19.5),(46.4,19.5),(46.4,23.7),(42.8,23.7),(42.8,27.6),(38.7,27.6),(38.7,31.3),(XG,31.3),(XG,YN),(X0,YN),(X0,YW),(A0,YW),(A0,27.0),(E0,27.0),(E0,24),(E1,24),(E1,27.0),(42.2,27.0),(42.2,C0),(GW1,C0),(GW1,YS)]],'roof_mid')
    pre(s,[(GW1,C0),(GW1,YS),(XE,YS),(XE,19.5),(46.6,19.5)],ZT,ZP);pre(s,[(XG,31.5),(XG,YN),(X0,YN),(X0,YW),(A0,YW)],ZT,ZP,out=.12)
    with edge(b,(GW1,YS),(XE,YS)):Q(b,0,XE-GW1,0,ZT,0,m)
    with edge(b,(X0,YW),(A0,YW)):Q(b,0,A0-X0,8.2,ZT,0,m)
    # low piece between the west front and the wing
    with edge(b,(X0,YW),(X0,5.95)):k=34.2;holes(s,YW-5.95,-4.15,8.0,[(h[0]-22,h[1]-22,h[2],h[3],h[4]) for h in hl([(799+13,838+9,1),(855,932,2)],60,k,(4.1,7.8))+hl([(815,884,2),(892,932,1)],60,k,(.2,3.8))+hl([(815,884,2),(892,932,1)],60,k,(-3.9,-.15))],m)
    b.fill([(X0,5.0,8.05),(A0,5.0,8.05),(A0,YW,8.05),(X0,YW,8.05)],'roof_mid');pre(s,[(X0,YW),(X0,5.95)],8.0,8.6,joint=9)
    # --- west wing: tiled gabled roof with roof lights, two storeys and the court floor
    Y0,Y1=-5.7,5.95;SL=.585;ZW=9.77;WX=-36.3;pat=(1,2,1,1,1,2,1,1)
    def wing(L,rows,base):
        H=[];x=.45;i=0
        while x<L-1.3:
            n=pat[i%8];w=1.17 if n==1 else 2.45
            if x+w>L-.3:break
            H+=[(x,x+w,za,zb,(P1 if n==1 else P2)) for za,zb in rows];x+=w+(.24 if i%4!=2 else .75);i+=1
        holes(s,L,base,ZW,H,m)
    with edge(b,(X0,Y1),(WX,Y1)):wing(X0-WX,((4.1,7.75),(.2,3.8),(-3.9,-.15)),-4.15)
    with edge(b,(WX,Y0),(A0,Y0)):wing(A0-WX,((4.1,7.75),(.2,3.8)),0)
    for P in([(X0,Y1),(WX,Y1)],[(WX,Y0),(A0,Y0)]):b.sweep(P,[(0,8.2),(.45,8.2),(.45,8.62),(0,8.66)],'zo_pale')
    gable(s,WX,A0-1.0,Y0,Y1,ZW,SL,TB,1.4,1.0,'zo_pale',m,purl=False);b.face([(WX,Y1,ZW),(WX,Y0,ZW),(WX,(Y0+Y1)/2,ZW+(Y1-Y0)/2*SL+.1)],m)
    for sg in(-1,1):
        for i in range(7):
            x=-33.2+3.85*i;yc=(Y0+Y1)/2;hw=(Y1-Y0)/2;f=lambda o:(x,yc+sg*o,ZW+.16+(hw-o)*SL)
            nz=V((0,sg*SL,1)).normalized()*.14;P=[V(f(o))+V((dx,0,0))+nz for dx,o in((-.7,3.9),(.7,3.9),(.7,2.2),(-.7,2.2))];P=P if sg<0 else P[::-1];b.face(P,'skylight')
            if LV>0:
                for p,q in zip(P,P[1:]+P[:1]):b.face([p-nz,q-nz,q,p],'zo_alu')
    # the west block belongs to the wing of 1991: red brick, hipped, half under creeper
    WQ=R(-48.8,-36.3,-16.8,8.6);y2=W((.5,),(.3,),'zo_black',.25,'zo_pre',.12,.05,.05)
    def old(k,L):
        n=max(1,round(L/4.2));X=[L*(i+.5)/n for i in range(n)];lo=[(x+d,1.0,1.2,2.2,y2) for x in X for d in(-.62,.62)];up=[(x+d,1.0,5.1,2.3,y2) for x in X for d in(-.62,.62)];run(s,L,[(0,4.4,lo),(4.4,9.2,up)],'zo_yifu')
        for x in X:scallop(b,x,2.35,7.4,.75,2)
        if k in(2,3):ivy(s,L,lambda x,z:1.1-abs(z-8.6)*.22+(.9 if k==2 else (1-x*.12)),[(o[0]-o[1]/2,o[0]+o[1]/2,o[2],o[2]+o[3]) for o in lo+up],9.1,31+k)
    walls(s,WQ,old);plinth(b,WQ,.5,'zo_pre',.06);eave(s,WQ,9.2,.56,1.1,'zo_yifu',strm='zo_pre')
    # --- south links to the 1991 building
    q=[(-4.8,-5.2),(-4.8,-15.2),(1.7,-15.2),(1.7,-5.2)]
    for p,r in((q[0],q[1]),(q[2],q[3])):
        with edge(b,p,r):holes(s,10,0,12.0,[(.5+3.1*i,3.2+3.1*i,z,z+3.5,P3) for i in range(3) for z in(.15,4.1,8.05)],m)
    with edge(b,q[1],q[2]):Q(b,0,6.5,0,12,0,m)
    pre(s,q,12.0,12.9);b.fill([(x,y,12.3) for x,y in q],'roof_mid')
    if LV>0:b.lathe([(.35,12.3),(.35,13.6),(.5,13.65),(0,13.8)],'steel',10,-2.5,-13);b.lathe([(.35,12.3),(.35,13.6),(.5,13.65),(0,13.8)],'steel',10,-1,-13)
    q=[(35,YS),(35,-18),(46.4,-18),(46.4,YS)]
    for p,r in zip(q,q[1:]):cw(p,r,0,11.4,max(3,round(math.dist(p,r)/1.4)),[z/11.4 for z in(1.05,2.75,3.8,4.1,5.1,6.8,7.8,8.1,9.1,10.7)])
    b.sweep(q,[(0,11.4),(.06,11.4),(.06,11.5),(-.3,11.5),(-.3,11.2)],FM);b.fill([(x,y,11.3) for x,y in q],'roof_pale')
    s.ac(36,YS+1.5,12.45,8,'x');s.ac(36,YS+4.5,12.45,8,'x');court(s);s.clutter(R(-9.5,-7,14,26),12.45,3);s.clutter(R(-4,5,-4.5,-2),16.75,3)
def court(s):
    """sunken west court of 李文正馆, floor at -4.15 (B1 plan lz_p1.jpg; lz_sunk.jpg, lz_sunk2.jpg, lz_nw.jpg): rock-faced granite walls, two stairs from a brick pavilion on the cut corner, lawn bed, dark rail with a wooden handrail"""
    b=s.b;F=-4.15;G='g_granite';RK='g_granite'
    O=[(-9.7,42.),(-37.5,42.),(-40.6,38.8),(-40.6,14.),(-32.2,14.),(-32.2,5.95)]
    b.fill([(x,y,F) for x,y in O+[(-11.2,5.95),(-11.2,32.4),(-9.7,32.4)]],'g_slab_plaza')
    r=random.Random(5)
    def wall(p,q,z0=F,z1=0.,zz=None):
        """facing the right hand side of p->q; zz(x): sloping top"""
        with edge(b,p,q):
            L=math.dist(p,q);top=zz or(lambda x:z1);P=[(0,0,z0),(L,0,z0),(L,0,top(L)),(0,0,top(0))]
            b.face(P,'zo_joint' if LV>0 else RK)
            if LV<1:return
            h=.415
            for k in range(round((z1-z0)/h)):
                x=-(k%2)*.45;u,v=z0+k*h+.008,z0+(k+1)*h-.008
                while x<L:
                    w=.9+r.uniform(-.06,.06);a,c=max(0,x+.007),min(L,x+w-.007);x+=w
                    if c-a<.05:continue
                    va,vc=min(v,top(a)),min(v,top(c))
                    if min(va,vc)<u+.03:continue
                    d=-.035-r.uniform(0,.03);e=.03;m=[(a+e,d,u+e),(c-e,d,u+e),(c-e,d,vc-e),(a+e,d,va-e)];o=[(a,-.012,u),(c,-.012,u),(c,-.012,vc),(a,-.012,va)]
                    b.face(m,RK)
                    for i in range(4):j=(i+1)%4;b.face([o[i],o[j],m[j],m[i]],RK)
    for p,q in zip(O,O[1:]):wall(q,p)
    wall((-11.2,32.4),(-9.7,32.4)) if 0 else None;wall((-9.7,42.),(-9.7,32.4))
    b.box(-11.2,-9.7,32.4-.02,32.4,F,0,'zo_liw','b')
    def rail(P,z=lambda p:0.,h=1.1):
        for p,q in zip(P,P[1:]) if LV>=0 else ():
            L=math.dist(p,q);n=max(1,round(L/2.1));A=V((*p,z(p)));C=V((*q,z(q)));t=(C-A)/L;ang=math.atan2(q[1]-p[1],q[0]-p[0]);g=t.z
            with b.at(p[0],p[1],0,math.degrees(ang)):
                Z=lambda x:A.z+g*x
                def bar(x0,x1,y,z0,z1,m):
                    v=[(x0,-y,Z(x0)+z0),(x1,-y,Z(x1)+z0),(x1,y,Z(x1)+z0),(x0,y,Z(x0)+z0),(x0,-y,Z(x0)+z1),(x1,-y,Z(x1)+z1),(x1,y,Z(x1)+z1),(x0,y,Z(x0)+z1)]
                    for k in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):b.face([v[i] for i in k],m)
                for i in range(n+1):x=L*i/n;b.box(x-.045,x+.045,-.045,.045,Z(x)-.1,Z(x)+h+.05,'zo_black','b')
                for i in range(n):
                    x0,x1=L*i/n+.045,L*(i+1)/n-.045;bar(x0,x1,.045,h-.07,h-.01,'zo_handrail');bar(x0,x1,.02,h-.11,h-.07,'zo_black');bar(x0,x1,.018,.10,.14,'zo_black')
                    if LV>0:
                        k=round((x1-x0)/.125)
                        for j in range(1,k):x=x0+(x1-x0)*j/k;b.box(x-.009,x+.009,-.009,.009,Z(x)+.14,Z(x)+h-.11,'zo_black','tb') if LV>1 else b.prism([(x-.01,-.008),(x+.01,-.008),(x,.01)],Z(x)+.14,Z(x)+h-.11,'zo_black',False)
    def kerb(P,z=lambda p:0.):
        for p,q in zip(P,P[1:]):
            with edge(b,p,q):b.box(-.02,math.dist(p,q)+.02,-.06,.30,-.02,.13,G,'b')
    # rim: granite coping and rail, open where the pavilion stands
    for P in([(-9.7,32.4),(-9.7,42.),(-35.9,42.)],[(-40.6,36.9),(-40.6,14.),(-32.2,14.),(-32.2,6.3)]):kerb(P[::-1]) if 0 else None;Pc=P;[b.sweep(P,[(.32,0),(.32,.13),(-.03,.13),(-.03,0)],G)];rail([(x,y) for x,y in P],lambda p:.12)
    # head platform and the two flights
    T=[(-35.9,42.),(-37.5,42.),(-40.6,38.8),(-40.6,36.9),(-38.4,36.9),(-35.9,39.8)];b.fill([(x,y,.004) for x,y in T],'g_slab_plaza');wall((-38.4,36.9),(-35.9,39.8));rail([(-38.4,36.9),(-35.9,39.8)])
    n=26;R_=-F/n;D=.33
    def flight(ox,oy,ang):
        """stair going down along local +x, 2.2 m wide between y 0 and 2.2; the open side is y=0"""
        with b.at(ox,oy,0,ang):
            x=0;z=0.;half=n//2;pts=[(0,0.)]
            for i in range(n):
                if i==half:b.box(x,x+1.4,0,2.2,F,z,'g_granite','be');x+=1.4;pts+=[(x-1.4,z),(x,z)]
                z-=R_;b.face([(x,0,z+R_),(x,0,z),(x,2.2,z),(x,2.2,z+R_)][::1],'g_granite');b.face([(x,0,z),(x+D,0,z),(x+D,2.2,z),(x,2.2,z)],'g_granite')
                b.face([(x,0,z+R_-.03),(x+.02,0,z+R_-.03),(x+.02,2.2,z+R_-.03),(x,2.2,z+R_-.03)],'g_granite') if LV>1 else None
                x+=D
            pts+=[(x,F)]
            for (a,u),(c,v) in zip(pts,pts[1:]):                    # cheek wall with a sloping granite cap
                if c-a<.01:continue
                q=[(a,F),(c,F),(c,v+.16),(a,u+.16)];b.face([(X,-.22,Z) for X,Z in q],RK);b.face([(X,0,Z) for X,Z in q[::-1]],'g_granite');b.face([(a,-.26,u+.17),(c,-.26,v+.17),(c,.02,v+.17),(a,.02,u+.17)],'g_granite');b.face([(a,-.26,u+.09),(c,-.26,v+.09),(c,-.26,v+.17),(a,-.26,u+.17)],'g_granite')
            b.box(x,x+.05,-.26,.02,F,F+.17,'g_granite','b')
            M=b.M[-1];return [(a,u) for a,u in pts],x
    for ox,oy,a in((-38.4,36.9,-90),(-35.9,39.8,0)):
        if a==-90:                                                  # west flight: the wall is on the west side
            b.push(Matrix.Translation((ox,oy,0))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Scale(-1,4,V((0,1,0))));k=len(b.f);pts,x=flight(0,0,0);b.pop()
            for i in range(k,len(b.f)):b.f[i]=b.f[i][::-1];b.uv[i]=b.uv[i][::-1]
            W=lambda t:(ox-.0+.12,oy-t)
        else:pts,x=flight(ox,oy,0);W=lambda t:(ox+t,oy-.12)
        for (p,u),(q,v) in zip(pts,pts[1:]):
            if q-p>.01:A_,C_=W(p),W(q);rail([A_,C_],lambda c,A_=A_,u=u,v=v:(u if c==A_ else v)+.17,1.0)
    # lawn bed with a kerb, and the terrace of plants under the south wall
    P=[(-26,21),(-13.2,21),(-13.2,35.2),(-23,35.2),(-26,32.2)];b.sweep(P,[(.12,F),(.12,F+.12),(-.02,F+.12),(-.02,F)],G,True);b.fill([(x,y,F+.09) for x,y in P],'g_lawn')
    b.box(-32.2,-28.6,8.3,13.9,F,F+1.05,RK,'bt');b.fill([(x,y,F+1.0) for x,y in((-32.2,8.3),(-28.6,8.3),(-28.6,13.9),(-32.2,13.9))],'g_lawn_dark');b.box(-28.75,-28.55,8.3,13.9,F+1.0,F+1.1,G,'b')
    # pavilion: four brick piers, flat arches, pale beam, stepped louvre pyramid
    with b.at(-38.95,39.75,0,45):
        H=2.2;p=.74
        for sx in(-1,1):
            for sy in(-1,1):x0,x1=sorted((sx*H,sx*(H-p)));y0,y1=sorted((sy*H,sy*(H-p)));b.box(x0-.03,x1+.03,y0-.03,y1+.03,0,.36,G,'b');b.box(x0,x1,y0,y1,.36,3.05,'zo_liw','b')
        a=H-p
        for k in range(4):
            b.push(Matrix.Rotation(k*math.pi/2,4,'Z'));q=[(-a,2.12)]+[(-a+2*a*i/12,2.12+.42*(1-(2*i/12-1)**2)) for i in range(1,12)]+[(a,2.12)]
            pf=[(-a,3.05)]+q+[(a,3.05)]
            b.face([(x,-H,z) for x,z in pf],'zo_liw');b.face([(x,-H+p,z) for x,z in pf[::-1]],'zo_liw')
            for u,v in zip(q,q[1:]):b.face([(u[0],-H+p,u[1]),(v[0],-H+p,v[1]),(v[0],-H,v[1]),(u[0],-H,u[1])],'zo_liw')
            b.pop()
        b.sweep([(-H,-H),(H,-H),(H,H),(-H,H)],[(0,3.05),(.03,3.05),(.03,3.47),(-.5,3.47),(-.5,3.05),(0,3.05)],'zo_pale',True)
        for i in range(5):
            h=1.72-.2*i;z=3.52+.21*i
            for k in range(4):b.push(Matrix.Rotation(k*math.pi/2,4,'Z'));b.box(-h,h,-h,-h+.10,z,z+.17,'zo_black','');b.pop()
        b.box(-.95,.95,-.95,.95,4.55,4.62,'zo_black','')
        for sx in(-1,1):
            for sy in(-1,1):b.tube((sx*1.75,sy*1.75,3.47),(sx*.9,sy*.9,4.56),.05,'zo_black',6)
def scallop(b,x,w,z,h,n,m='zo_pre'):
    """white precast lintel with a segmental head over each light"""
    if LV<0:Q(b,x-w/2,x+w/2,z,z+h,-.02,m);return
    p=w/n;K=5 if LV>1 else 3;y=-.1
    for i in range(n):
        a=x-w/2+p*i;P=[(a+p*k/K,z+.30*math.sin(math.pi*k/K)**.8) for k in range(K+1)];b.face([(u,y,v) for u,v in P]+[(a+p,y,z+h),(a,y,z+h)],m)
        for (u,v),(u2,v2) in zip(P,P[1:]):b.face([(u,y,v),(u,0,v),(u2,0,v2),(u2,y,v2)],m)
    b.face([(x-w/2,y,z+h),(x+w/2,y,z+h),(x+w/2,0,z+h),(x-w/2,0,z+h)],m)
    for e in(-1,1):f=[(x+e*w/2,y,z),(x+e*w/2,0,z),(x+e*w/2,0,z+h),(x+e*w/2,y,z+h)];b.face(f if e>0 else f[::-1],m)
# ------------------------------------------------------------------ 逸夫馆 (Guan Zhaoye, 1991): east front from three photos, height from the 2016 drawings
def yifu(s):
    b=s.b;m='zo_yifu';C='zo_pre';D='zo_black';g=W((),(.72,),D,.25,C,.12,.05,.0,curt=.15);g1=W((),(),D,.25,C,.1,.05,0,curt=.1);TZ=15.6;TP=16.7
    P=[(5.2,-23.5),(16.8,-23.5),(20,-20.3),(20,-7.8),(16.8,-4.6),(16.5,-4.6),(16.5,19.8),(16.8,19.8),(20,23),(20,32),(16.8,35.2),(5.2,35.2),(5.2,32.4),(-21.5,32.4),(-21.5,35),(-33.8,35),(-37,33.7),(-37,19.8),(-33.8,18.5),(-32,18.5),(-32,-7.3),(-33.8,-7.3),(-37,-8.6),(-37,-22.2),(-33.8,-23.5),(-21.5,-23.5),(-21.5,-17.6),(5.2,-17.6)]
    # both corner blocks: the middle of the west wall, parapet included, stands .6 m forward (aerial photograph: its parapet and windows lie lower in the picture than those of the ends; same step in the roof edge)
    BO=.6;BA,BC=.227,.784
    def bulged(I):
        O=[]
        for i in I:
            i%=len(P);O.append(P[i])
            if i in(16,22):
                (x,y0),(_,y1)=P[i],P[i+1];ya,yc=y0+(y1-y0)*BA,y0+(y1-y0)*BC;O+=[(x,ya),(x-BO,ya),(x-BO,yc),(x,yc)]
        return O
    def col(X,L,four=True):
        """pairs of lights: low basement light, tall library floor with white scalloped lintel, two upper floors"""
        r=[(x+d,1.0,z,h,f) for x in X for d in(-.62,.62) for z,h,f in((1.5,1.25,g1),(4.3,3.2,g),(9.3,1.75,g1))+(((13.6,1.2,g1),) if four else ())];return r
    def front(L):
        e=((1.2,.0),);X=[1.55,L-1.55];U=[4.85+.0,6.4,7.95,10.0,11.55,13.1,15.2,16.75,18.3];ops=col(X,L)+[(x+ (.0),1.02,13.75,1.15,g1) for x in U]
        holes(s,L,0,TZ,[(o[0]-o[1]/2,o[0]+o[1]/2,o[2],o[2]+o[3],o[4]) for o in ops],m)
        for x in X:scallop(b,x,2.4,7.35,.75,2);b.box(x-1.12,x+1.12,-.05,0,3.2,3.75,C,'n') if LV>0 else None
        for x in(3.05,L-3.05):pipe(b,x,TZ,'zo_white')
        # projecting entrance block
        a,c=3.45,L-3.45;d0,d1=7.7,L-7.7;y=-2.3;xc=(d0+d1)/2
        for u,v in((a,d0),(d1,c)):b.box(u,v,y,0,0,8.95,m,'nbt');b.box(u-.0,v+.0,y-.06,0,8.95,9.25,C,'n')
        b.box(d0,d1,-2.0,0,8.05,9.25,D,'n');w=(d1-d0)/3
        for i in range(3):b.box(d0+w*i+.06,d0+w*(i+1)-.06,y-.55,-2.0,8.2,9.2,C,'n')
        glazed(b,a+.1,c-.1,9.25,11.0,-1.9,[i/18 for i in range(1,18)],(),D,'glass',.03);[Q(b,xx-.45,xx+.45,9.35,10.95,-1.903,'zo_purple') for xx in(a+3,a+5.6,a+8.2,a+11.0)] if LV>0 else None
        b.box(a,c,y-.45,0,11.0,13.55,C,'n');b.box(a+.1,a+.101,-1.9,0,9.25,11.0,D,'') if 0 else None
        for e_,sg in((a+.1,-1),(c-.1,1)):f=[(e_,-1.9,9.25),(e_,0,9.25),(e_,0,11),(e_,-1.9,11)];b.face(f if sg>0 else f[::-1],'glass')
        if LV>1:
            for i in range(1,8):xx=a+(c-a)*i/8;Q(b,xx-.008,xx+.008,11.0,13.55,y-.455,'zo_joint')
        glazed(b,d0,d1,0,8.05,-.5,(.1,.32,.5,.68,.9),(.33,.55,.78),D,'glass',.04)
        # free-standing round arch of brick
        ro,ri=1.72,1.36;zs=7.75-ro;N=18 if LV>0 else 8;A=[(xc-ro,0)]+[(xc-ro*math.cos(math.pi*i/N),zs+ro*math.sin(math.pi*i/N)) for i in range(N+1)]+[(xc+ro,0)];B_=[(xc-ri,0)]+[(xc-ri*math.cos(math.pi*i/N),zs+ri*math.sin(math.pi*i/N)) for i in range(N+1)]+[(xc+ri,0)];ya,yb=y-.35,y+.55
        for (p,q,r,t) in zip(A,A[1:],B_,B_[1:]):
            b.face([(p[0],ya,p[1]),(r[0],ya,r[1]),(t[0],ya,t[1]),(q[0],ya,q[1])],m);b.face([(p[0],yb,p[1]),(q[0],yb,q[1]),(t[0],yb,t[1]),(r[0],yb,r[1])],m);b.face([(p[0],yb,p[1]),(p[0],ya,p[1]),(q[0],ya,q[1]),(q[0],yb,q[1])],m);b.face([(r[0],ya,r[1]),(r[0],yb,r[1]),(t[0],yb,t[1]),(t[0],ya,t[1])],m)
        if LV>0:text(b,'逸夫館',d1+1.5,y-.02,3.6,.62,'zo_letter',LI,.07,1.2)
        r_=.15
        for i in range(5):b.box(a-1.2-.0,c+1.2,y-3.2-.36*(4-i),0,r_*i-.75,r_*(i+1)-.75,C,'nb') if 0 else None
        for e_ in(-1,1):K=[((a if e_<0 else c)+2.3*math.cos(t*math.pi/4+math.pi/8),y-1.6+1.9*math.sin(t*math.pi/4+math.pi/8)) for t in range(8)];b.prism(K,0,.75,C,False);b.fill([(u,v,.68) for u,v in K],'soil');b.sweep(K,[(0,.75),(-.18,.75),(-.18,.66)],C,True)
    def side(k,L):
        if k==5+1-1 or k==6-0:pass
        if k==5:front(L);return
        if L<1.9 and k not in(18,20):Q(b,0,L,0,TZ,0,m);return
        if k in(15,17,21,23):holes(s,L,0,TZ,[(L/2-.5,L/2+.5,z,z+h,g1) for z,h in((1.5,1.2),(5.2,2.0),(9.3,1.75),(13.2,1.2))],m);return
        if k in(16,22): # west walls of the two corner blocks, alike: one | narrow, three together, narrow | one (An_Aerial_View_of_the_Main_Library.jpg)
            xa,xc=L*BA,L*BC;V=((1.5,1.25,g1),(4.3,3.2,g),(9.3,1.75,g1),(13.2,1.25,g1));C3=[(.247,.6),(.392,.92),(.492,.92),(.588,.92),(.755,.6)]
            hs=lambda X,o=0:[(L*u-w/2-o,L*u+w/2-o,z,z+h,f) for u,w in X for z,h,f in V]
            HA,HB,HC=hs([(.119,.92)]),hs(C3,xa),hs([(.867,.92)],xc);holes(s,xa,0,TZ,HA,m)
            with b.at(xa,-BO,0,0):holes(s,xc-xa,0,TZ,HB,m);scallop(b,L*.492-xa,3.7,7.35,.75,3)
            with b.at(xc,0,0,0):holes(s,L-xc,0,TZ,HC,m)
            b.face([(xa,0,0),(xa,-BO,0),(xa,-BO,TZ),(xa,0,TZ)],m);b.face([(xc,-BO,0),(xc,0,0),(xc,0,TZ),(xc,-BO,TZ)],m)
            cut=lambda H:[h[:4] for h in H]
            if k==16:      # north-west block: creeper over the north end with its parapet, and over the parapet of the middle
                ivy(s,xa,lambda x,z:1.5-max(0,x-1.9)*1.6-max(0,9-z)*.35,cut(HA),14.8,71)
                with b.at(0,-.13,0,0):ivy(s,xa,lambda x,z:2.0-max(0,14.8-z)*20,(),16.7,72)
                with b.at(xa,-BO-.13,0,0):ivy(s,xc-xa,lambda x,z:1.5-max(0,14.8-z)*20-max(0,x-6.4)*1.6-max(0,1.1-x)*1.6,(),16.6,73)
            else:          # south-west block: creeper hanging at the north end, below the parapet
                ivy(s,xa,lambda x,z:1.3-max(0,10.5-z)*.5-max(0,z-14.6)*4,cut(HA),14.8,75)
                with b.at(xa,-BO,0,0):ivy(s,2.4,lambda x,z:.7-x*1.1-abs(z-11.4)*.55,cut([h for h in HB if h[1]<2.4]),14.0,76)
            return
        if L<5: # short returns and east chamfers: one tall dark slot
            holes(s,L,0,TZ,[(L/2-.35,L/2+.35,1.5,14.0,W((),(.2,.4,.6,.8),D,.2,None,curt=0))],m);return
        if k==19: # plain west front with four recessed slots high up
            H=[(L/2-9+6*i-1.35,L/2-9+6*i+1.35,11.0,12.4,W((.5,),(),D,.35,C,.5,.3,.12,curt=0)) for i in range(4)]+[(L/2-9+6*i+d-.5,L/2-9+6*i+d+.5,4.3,7.5,g) for i in range(4) for d in(-.62,.62)]+[(L/2-9+6*i+d-.5,L/2-9+6*i+d+.5,1.5,2.75,g1) for i in range(4) for d in(-.62,.62)];holes(s,L,0,TZ,H,m)
            for i in range(4):b.box(L/2-9+6*i-1.5,L/2-9+6*i+1.5,-.3,0,12.4,12.75,C,'n');scallop(b,L/2-9+6*i,2.4,7.35,.75,2)
            return
        n=max(1,round(L/3.9));X=[L*(i+.5)/n for i in range(n)];O=col(X,L);holes(s,L,0,TZ,[(o[0]-o[1]/2,o[0]+o[1]/2,o[2],o[2]+o[3],o[4]) for o in O],m)
        for x in X:scallop(b,x,2.4,7.35,.75,2)
        if k in(10,12,14):ivy(s,L,lambda x,z:1.4-abs(z-5)*.25+.8*math.sin(x*.7+k),[(o[0]-o[1]/2,o[0]+o[1]/2,o[2],o[2]+o[3]) for o in O],13,50+k)
        if LV>1 and k in(12,24,26,0):
            for x in X[::2]:acu(b,x+1.6,5.1);acu(b,x+1.6,9.6)
    PB=bulged(range(len(P)));skip=[k for k,(p,q,L) in enumerate(edges(P)) if L<.35]
    walls(s,P,side,skip);walls(s,P,lambda k,L:Q(b,0,L,0,TZ,0,m),[k for k in range(len(P)) if k not in skip]);plinth(b,PB,.9,C,.08);pre(s,PB,TZ,TP,C,.12,.4,.7,True,1.8);[pre(s,bulged(I),14.75,TZ-.01,C,.12,.1,.1,joint=1.8) for I in((0,1,2,3,4),(7,8,9,10,11),(14,15,16,17,18),(21,22,23,24,25))];b.fill([(x,y,15.98) for x,y in PB],'roof_mid');b.sweep(PB,[(0,TP),(.16,TP),(.16,TP+.1),(-.42,TP+.1),(-.42,TP)],'zo_cast',True) if LV>0 else None
    cx,cy=-8.2,6.4;O=octo(cx,cy,19.8,18.8,7.4);IN=[(cx-11.6,cy-11.8),(cx+11.6,cy-11.8),(cx+11.6,cy-11.8),(cx+11.6,cy+11.8),(cx+11.6,cy+11.8),(cx-11.6,cy+11.8),(cx-11.6,cy+11.8),(cx-11.6,cy-11.8)]
    def band(i,L):
        Q(b,0,L,15.98,19.0,0,'zo_brown');n=int(L/.6)
        for j in range(n+1 if LV>1 else 0):x=L*j/max(1,n);b.box(max(0,x-.03),min(L,x+.03),-.05,0,17.35,19.0,'zo_brown','nbt')
        k=max(1,int(L/1.5))
        for j in range(k):x=L*(j+.5)/k;b.box(x-.5,x+.5,-.03,0,16.55,17.1,'glass','n')
        b.box(0,L,-.16,0,18.9,19.05,'zo_brown','n')
    mansard(b,O,IN,15.98,19.05,22.1,'zo_brown','zo_pinkroof','zo_pinkroof',.8,band)
    q=R(cx-11.6,cx+11.6,cy-11.8,cy+11.8);b.sweep(q,[(.08,22.05),(.08,22.3),(-.4,22.3),(-.4,18.7)],'zo_pre',True);b.fill([(x,y,18.75) for x,y in q],'roof_dark')
    if LV>=0:
        for i in range(11):
            for j in range(9):
                x,y=cx-9.6+i*1.92,cy-9.2+j*2.05;b.box(x-.75,x+.75,y-.75,y+.75,18.75,20.0,'steel','bt');b.lathe([(1.08,20.0),(.72,20.4),(0,20.6)],'skylight',4,x,y,45,405,smooth=False)
    b.box(8.5,13,17.2,22.6,15.98,20.0,'zo_brown','b') # plant room beside the mansard, seen from the forecourt
    s.ac(8,-21.5,15.98,5,'x');s.ac(-32,-21.5,15.98,5,'x');s.ac(-19,-15.6,15.98,8,'x');s.ac(-19,-13.4,15.98,8,'x');s.clutter(R(-35,-23,21,33),15.98,4);s.clutter(R(7,18,22,33),15.98,4)
    # tiled two-storey court to the south, eastern pavilion
    U=style(bay=3.4,w=1.5,h=2.3,sill=.95,cols=2,rows=2,fr='frame_dark',sm='conc',lint='conc',ac=0);k=dict(strm=C,pl=.6);T=('hip',.42,TB,1.0)
    s.mass([(-36.4,-50),(-22.6,-50),(-22.6,-46),(5.2,-46),(5.2,-49.8),(19.9,-49.8),(19.9,-23.4),(5,-23.4),(5,-31.4),(-23.8,-31.4),(-23.8,-23.4),(-36.4,-23.4)],[4.1,3.9],m,[U,U],T,[('s',-8.5,'canopy',2.4,2.7)],str_=(4.7,),brk=1.1,**k)
    s.mass(R(20,34,-22.4,-7.2),[4.1,3.4],m,[dict(U,h=2.6,w=1.7),dict(U,h=1.7,sill=.8)],T,[('e',-15,'canopy',2.6,2.8)],brk=1.0,str_=(4.7,),lv=LV,**k)
    s.mass(R(19.6,23.1,21,34.6),[4.0,3.9,3.6],m,[U,U,U],('flat','roof_mid',.45,C,True),**k)
# ------------------------------------------------------------------ admission offices: grey-painted cottages of the 1910s; the gable with the white porch from two photos
def office_gable(s,L,H,SL):
    """south gable end: brick kneelers, stepped verge, pierced cross, white concrete porch"""
    b=s.b;c=L/2;m='zo_gpaint';ap=H+L/2*SL
    def dr(s,xc,w,z,h,mm):
        if LV<0:Q(b,xc-w/2,xc+w/2,z,z+h,0,'zo_maroon');return
        reveal(b,xc-w/2,xc+w/2,z,z+h,.35,mm);Q(b,xc-w/2,xc+w/2,z,z+h,.35,'zo_ink');b.box(xc-w/2+.08,xc+w/2-.08,.29,.35,z,z+h-.08,'zo_maroon','nb');b.box(xc-.008,xc+.008,.27,.3,z,z+2.2,'zo_ink','nb');b.box(xc-w/2+.08,xc+w/2-.08,.27,.3,z+2.2,z+2.24,'zo_ink','n')
        for e in(-1,1):b.box(xc+e*.12-.03,xc+e*.12+.03,.22,.29,z+.85,z+1.2,'steel','n')
    holes(s,L,0,H,[(c-.92,c+.92,.36,2.95,dr)],m);b.face([(0,0,H),(L,0,H),(c,0,ap)],m)
    if LV>0:
        for i,j in((0,2),(-1,1),(0,1),(1,1),(-1,0),(1,0),(0,-1),(-1,-1),(1,-1),(0,-2)):
            if (i+j)%2==0 or i==0:b.box(c+.17*i-.075,c+.17*i+.075,-.004,0,ap-1.35+.14*j-.055,ap-1.35+.14*j+.055,'grille','n')
        plaque(b,c+2.1,c+2.75,1.75,2.2,'zo_brass')
        for sg in(-1,1): # stepped verge and kneelers
            for d,o,w in((.09,.0,.2),(.17,.2,.16)):
                P=[(c+sg*(L/2+.25),H-.25*SL-.05+o),(c,ap-.05+o),(c,ap-.05+o+w*1.1),(c+sg*(L/2+.25),H-.25*SL-.05+o+w*1.1)]
                f=[(u,-d,v) for u,v in P];b.face(f if sg<0 else f[::-1],'zo_gpaintd' if d<.1 else m);g=[P[0],P[1]];f=[(P[0][0],-d,P[0][1]),(P[0][0],0,P[0][1]),(P[1][0],0,P[1][1]),(P[1][0],-d,P[1][1])];b.face(f if sg<0 else f[::-1],m)
                f=[(P[3][0],-d,P[3][1]),(P[3][0],.3,P[3][1]),(P[2][0],.3,P[2][1]),(P[2][0],-d,P[2][1])];b.face(f[::-1] if sg<0 else f,m)
                if d>.1: # back of the verge above the tiles and its lower end
                    f=[(u,.3,v) for u,v in P];b.face(f[::-1] if sg<0 else f,m);x_,za_,zb_=P[0][0],P[0][1]-.2,P[3][1];f=[(x_,-d,za_),(x_,.3,za_),(x_,.3,zb_),(x_,-d,zb_)];b.face(f if sg>0 else f[::-1],m)
            for i in range(4):x=0 if sg<0 else L;w=.12+.09*i;b.box(min(x,x+sg*w)-(0 if sg<0 else .5),max(x,x+sg*w)+(.5 if sg<0 else 0),-.05-.03*i,.0,H-.95+.17*i,H-.95+.17*(i+1),m,'')
    for i in range(2):b.box(c-2.0-.2*(1-i),c+2.0+.2*(1-i),-2.2-.3*(1-i),0,.18*i,.18*(i+1),'zo_terr','nb')
    for e in(-1,1):b.box(c+e*1.72-.15,c+e*1.72+.15,-1.95,-1.65,.36,3.05,'zo_white','bt')
    b.box(c-2.25,c+2.25,-2.15,0,3.05,3.32,'zo_white','n')
    if LV>0:b.lathe([(0,2.72),(.07,2.76),(.07,2.95),(.03,3.05)],'zo_white',8,c-1.5,-2.0)
GP=dict(GREY,bay=3.0,w=1.25,h=1.8,fr='redwood',dfr='redwood')
def benke(s): # undergraduate admissions, west of the gate: U open to the south, the east arm ends in the gable by the gate square
    m='zo_gpaint';H=3.9;x0,x1,y0,y1=11.6,18.9,-10.7,8.6
    s.mass([(-15.5,-15.5),(-5.4,-15.5),(-5.4,.1),(13,.1),(13,8.6),(-15.5,8.6)],[3.9],m,[GP],('hip',.5,TB,.75),[('s',2.6,'porch',1.9,2.6,.1),('n',8,'surround',1.6,2.5)],pl=.45,brk=.8,lv=LV);s.mass(R(-15.5,-2,8.6,11.7),[2.7],m,[SMALL],('flat','roof_mid',.35),pl=.35)
    b=s.b;L=x1-x0
    with edge(b,(x0,y0),(x1,y0)):office_gable(s,L,H,.5)
    w=W((.5,),(.62,),'zo_maroon',.18,m,.1,.05,.05)
    with edge(b,(x1,y0),(x1,y1)):run(s,y1-y0,[(0,H,[(2+3.05*i,1.25,1.05,1.8,w) for i in range(6)])],m)
    with edge(b,(x0,y0),(x0,.1)):pass
    with edge(b,(x0,.1),(x0,y0)):run(s,.1-y0,[(0,H,[(2+3.2*i,1.25,1.05,1.8,w) for i in range(3)])],m)
    with edge(b,(x1,y1),(x0,y1)):Q(b,0,L,0,H,0,m);b.face([(0,0,H),(L,0,H),(L/2,0,H+L/2*.5)],m)
    with b.at(0,0,0,90):gable(s,y0+.05,y1,-x1,-x0,H,.5,TB,.55,.12,'zo_gpaintd',m,.2,False)
    # courtyard wall with a tiled top running on towards the gate
    b.box(x1,x1+4.6,y0+1.2,y0+1.5,0,2.35,m,'b');b.box(x1,x1+4.7,y0+1.05,y0+1.65,2.35,2.5,'zo_gpaintd','');b.box(x1,x1+4.7,y0+1.2,y0+1.5,2.5,2.65,TB,'b')
    s.chimney(-10,3.5,5.9,8.6,m)
def yanzhao(s): # postgraduate admissions, east of the gate, U open to the south (roof plan only)
    dim(s,.2,1.0);m='zo_gpaint'
    s.mass([(-8,-15.3),(-1.4,-15.3),(-1.4,-3.6),(8,-3.6),(8,-15.3),(15.9,-15.3),(15.9,4.2),(-8,4.2)],[3.9],m,[GP],('hip',.55,TB,.85),[('s',3.3,'porch',1.9,2.6,-3.6),('e',-6,'surround',1.6,2.5),('w',-1,'surround',1.6,2.5)],pl=.45,brk=.8,lv=LV)
    s.mass(R(-3.9,15.9,4.2,9.5),[2.9],m,[SMALL],('gable',.3,TG,.45,'x'),pl=.35);s.chimney(12,-1,5.8,8.8,m)
def dangan(s): # archive: flat L-shaped roof with water tanks; fronts not photographed
    m='zo_yifu';F=('flat','roof_mid',.8,'band',True);k=dict(pl=.5,strm='band',str_=(4.3,))
    s.mass([(-17.6,-.4),(-1.1,-.4),(-1.1,-20),(12.45,-20),(12.45,13.7),(-17.6,13.7)],[3.8,3.5,3.5],m,[MOD]*3,F,[('w',5,'canopy',2.4,2.7),('e',2,'canopy',2.2,2.6)],**k)
    s.head(-15.5,-10.5,2,7.5,10.8+.5,2.6,m);s.ac(-6,8,11.35,6,'x');s.ac(-6,4.5,11.35,6,'x');s.ac(4,-14,11.35,7,'y');s.ac(6.5,-12,11.35,5,'y');s.clutter(R(1,11,-6,12),11.35,6)
def lattice(s,xc,w,z,h,m):
    """dark casement with Chinese lattice bars"""
    b=s.b;x0,x1=xc-w/2,xc+w/2
    if LV<0:Q(b,x0,x1,z,z+h,0,'glass');return
    reveal(b,x0,x1,z,z+h,.22,m);glazed(b,x0,x1,z,z+h,.22,(.5,(.14,0,1),(.36,.12,.88),(.64,.12,.88),(.86,0,1)) if LV>1 else (.5,),((.12,0,1),(.88,0,1),(.36,.14,.36),(.64,.36,.5),(.36,.64,.86),(.64,.5,.64)) if LV>1 else (),'zo_bronze',G_(s,.25),.018)
    if LV>0:b.box(x0-.06,x1+.06,-.05,.02,z-.12,z,m,'n')
def wenxi(s): # Wenxi Lou, the Omnicom building: plan and roof from the satellite, doorcase, lattice windows and brick from one night photo; which side the door is on is a guess (road side)
    b=s.b;m='zo_wenxi';sl=.60;x0,x1,y0,y1=-6.6,13.2,-32.7,26.4;q=R(x0,x1,y0,y1);H=11.5;YD=-5.5
    def door(s,xc,w,z,h,mm):
        x0,x1=xc-w/2,xc+w/2;D='zo_ddoor'
        if LV<0:Q(b,x0,x1,z,z+h,0,D);return
        reveal(b,x0,x1,z,z+h,.22,mm);zt=z+2.35;Q(b,x0,x1,z,z+h,.22,'glass_c');us=[(0,.23),(.23,.5),(.5,.77),(.77,1)]
        b.box(x0,x1,.1,.22,zt-.05,zt+.06,D,'n');b.box(x0,x1,.1,.22,z+h-.08,z+h,D,'n')
        for f in(0,.23,.77,1):x=x0+w*f;b.box(max(x0,x-.06),min(x1,x+.06),.08,.22,z,z+h,D,'nb')
        for i in range(1,10):x=x0+w*i/10;b.box(x-.015,x+.015,.16,.22,zt+.06,z+h-.08,D,'nbt')
        for a,c in us:
            a,c=x0+w*a+.06,x0+w*c-.06;b.box(a,c,.13,.22,z,z+1.05,D,'nb');b.box(a+.1,c-.1,.11,.13,z+.15,z+.9,D,'n')
            if c-a<.62:b.box((a+c)/2-.012,(a+c)/2+.012,.16,.22,z+1.05,zt,D,'nbt');[b.box(a,c,.17,.22,z+1.05+k-.012,z+1.05+k+.012,D,'nwe') for k in(.42,.84)]
            else:b.box(a,a+.1,.14,.22,z+1.05,zt,D,'nbt');b.box(c-.1,c,.14,.22,z+1.05,zt,D,'nbt')
        # doorcase: consoles, frieze with gilt letters, broken swan-neck pediment
        zf=z+h+.02
        for e in(-1,1):b.box(xc+e*(w/2+.14)-.12,xc+e*(w/2+.14)+.12,-.2,0,zf-.5,zf,D,'n');b.box(xc+e*(w/2+.14)-.09,xc+e*(w/2+.14)+.09,-.11,0,zf-.68,zf-.5,D,'n')
        a,c=xc-w/2-.32,xc+w/2+.32;b.box(a,c,-.24,0,zf,zf+.72,D,'n');P=[(a,0),(a,-.24),(c,-.24),(c,0)];b.sweep(P,[(0,zf+.72),(.05,zf+.74),(.12,zf+.86),(.16,zf+.88),(.16,zf+.95),(-.1,zf+.96)],D);b.box(a,c,-.24,0,zf+.72,zf+.94,D,'n')
        n=10;W2=(c-a)/2
        for e in(-1,1):
            top=[];[top.append((u,zf+.95+.62*math.sin(min(1,max(0,(u-.08)/.78))*math.pi/2)**1.5)) for u in[k/n*.86 for k in range(n+1)]]
            pts=[(xc+e*W2*(1-u),v) for u,v in top];f=[(p[0],-.2,p[1]) for p in pts]+[(xc+e*W2*.14,-.2,zf+.95+.3),(xc,-.2,zf+.95+.16),(xc,-.2,zf+.95)]
            b.face(f if e<0 else f[::-1],D) if 0 else b.face(f[::-1] if e<0 else f,D)
            for p,r in zip(pts,pts[1:]):
                g=[(p[0],-.3,p[1]),(p[0],0,p[1]),(r[0],0,r[1]),(r[0],-.3,r[1])];g2=[(x,y,v+.09) for x,y,v in g];b.face(g2 if e>0 else g2[::-1],D);b.face(g[::-1] if e>0 else g,D);k=[g[0],g[3],g2[3],g2[0]];b.face(k if e<0 else k[::-1],D)
        if LV>0:
            text(b,'新闻与传播学院',xc,-.245,zf+.34,.25,'zo_gilt',KAI,.02,1.45);text(b,'SCHOOL OF JOURNALISM AND COMMUNICATION',xc,-.245,zf+.12,.12,'zo_gilt',ROMAN,.012,1.0)
            Q(b,xc-3.45,xc-2.4,z+.95,z+2.85,-.03,'zo_plaque');b.box(xc-3.47,xc-2.38,-.028,0,z+.93,z+2.87,'zo_plaque','');[text(b,ch,xc-2.92,-.032,z+2.3-.5*i,.36,'zo_white',XING,.01,1) for i,ch in enumerate('宏盟楼')]
            for e in(-1,1):lantern(b,xc+e*2.12-(.0),z+2.05)
        steps(b,xc,w+1.4,z,4,'zo_wash',.33,1.2)
    def side(k,L):
        n=round(L/4.5);X=[L*(i+.5)/n for i in range(n)];tr=[(x+d,1.12,f) for x in X for d in(-1.32,0,1.32) for f in(0,)]
        lo=[(x,w,1.55,2.1,lattice) for x,w,_ in tr];mid=[(x,w,5.2,2.0,lattice) for x,w,_ in tr];up=[(x,w,8.7,1.9,lattice) for x,w,_ in tr]
        if k==1:
            c=YD-y0;lo=[o for o in lo if abs(o[0]-c)>3.9]+[(c,3.1,.6,2.85,door)]
        if k==3:
            c=y1+2;lo=[o for o in lo if abs(o[0]-c)>1.7]+[(c,1.8,.6,2.6,lambda s,xc,w,z,h,mm:(reveal(b,xc-w/2,xc+w/2,z,z+h,.25,mm),panel_door(b,xc-w/2,xc+w/2,z,z+h,.25,'zo_ddoor')) if LV>=0 else Q(b,xc-w/2,xc+w/2,z,z+h,0,'zo_ddoor'))];b.box(c-1.5,c+1.5,-1.2,0,3.45,3.62,'zo_wash','n');steps(b,c,2.6,.6,4,'zo_wash',.32,.9)
        run(s,L,[(0,4.5,lo),(4.5,8.1,mid),(8.1,H,up)],m)
        if LV>0:b.box(0,L,-.045,0,4.35,4.55,m,'n');b.box(0,L,-.045,0,8.05,8.2,m,'n')
        pipe(b,.4,H);pipe(b,L-.4,H)
        if k==1:ivy(s,L,lambda x,z:2.1-abs(abs(x-(YD-y0))-9)*.75-max(0,z-6)*.35,[(o[0]-o[1]/2,o[0]+o[1]/2,o[2],o[2]+o[3]) for o in lo+mid+up],10,91)
    walls(s,q,side);plinth(b,q,1.0,'zo_wash',.08);eave(s,q,H,sl,1.0,m,brk=.95);T=H+.1
    for y in(17,8,-5,-14.5,-24):s.dormer(-3.9,y,T+3.7*sl,-90,1.7,1.0,sl,TB,'lead',louver=True)
    s.dormer(10.8,16.5,T+3.4*sl,90,1.7,1.0,sl,TB,'lead',louver=True);s.dormer(13.3,YD,T-.2,90,6.2,2.6,sl,TB,m,style(cols=5,rows=2),rs=.55,over=.4)
    s.chimney(4,-10,T+4,T+7.6,m,1.2,.8);s.chimney(4,12,T+4,T+7.6,m,1.2,.8)
PLAIN.update(zo_ddoor=((.045,.024,.019),.45,0),zo_gilt=((.55,.38,.12),.4,.6))
def dongzhen(s): # Dongzhen Xiaolou: 2 low modern blocks behind Tsinghua Xuetang; the west roof is an open steel grid
    m='greybrick'
    s.mass(R(-18.5,-.5,-12.1,9.9),[3.9,3.7],m,[CURT,dict(CURT,h=2.6,sill=.6)],('flat','roof_mid',1.3,'band'),[('s',-9.5,'canopy',2.6,2.9)],pl=.45,lv=LV,strm='band',str_=(4.35,))
    s.mass(R(-.5,18.5,-9.6,7.9),[3.9,3.5],m,[MOD,MOD],('flat','roof_pale',.45,'band'),pl=.45,lv=LV,str_=(4.35,))
    b=s.b;z=8.05
    b.box(-15.2,-4.4,-7.6,7.6,z,z+.25,'roof_rust','b')
    for i in range(6 if LV>=0 else 0):x=-15+i*2.1;b.box(x-.09,x+.09,-7.6,7.6,z+1.7,z+1.95,'steel','')
    for i in range(8 if LV>=0 else 0):y=-7.5+i*2.12;b.box(-15.2,-4.4,y-.07,y+.07,z+1.95,z+2.12,'steel','')
    for x in(-15,-10.8,-4.6):
        for y in(-7.5,0,7.3):b.box(x-.08,x+.08,y-.08,y+.08,z,z+1.7,'steel','bt')
    for i in range(3):s.ac(-13.5+i*3.2,-4,z,4,'y');
    b.box(14.8,15.2,-9.3,7.6,7.85,8.5,'band','b')
from z_dorms import lou4
from b_jixie import jixie                                            # 机械工程馆 rebuilt from the photographs (replaces jixie above)
from b_yifu import yifu                                              # 逸夫馆 and its court rebuilt from the photographs (replaces yifu above)
#@@END
SPEC={83990426:tumu,83990425:jiushui,83810378:jixie,85379557:xinshui,852646108:liwz,20779764:yifu,85379553:wenxi,1337329588:dongzhen,80917040:dangan,937833951:benke,937833952:yanzhao,84110336:lou4}
build=zone(SPEC)
