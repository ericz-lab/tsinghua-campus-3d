"""逸夫馆 (西馆, Guan Zhaoye, 1991) with its entrance court: rebuilt from the architects' plan and elevations and from photos whose cameras were solved. Evidence, measures, faults of the old model: research/b_yifu.md.
yifu(s) replaces the function of the same name in z_old.py. It builds the main house, the tiled north wing with its gate passage, the loggia wall of the east wing, the south pavilion, the southern tiled wings and the raised court
(terrace, two flights of steps, T-shaped tiled pool, planters, beds, paving). library.py leaves out the walls l, h, k, n and the north roof. Trees, fountain, benches and the flat ground outside: patch_yifu.py.
Frame: building 20779764 (origin (-63.3,137.9), 4.076 deg), z = 0 on the lower walk before the east wing. North wing: its own line, see wl()."""
import os,sys,math,random
from zkit import *
import glob as _g
_P={};exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'patch_yifu.py')).read(),'patch_yifu.py','exec'),_P)
YM,YT,YA,YPOOL,YOCT_N,YOCT_S,wl=_P['YM'],_P['YT'],_P['YA'],_P['YPOOL'],_P['YOCT_N'],_P['YOCT_S'],_P['yfwl']
SONG='/System/Library/Fonts/Supplemental/Songti.ttc'
SIZE.update(yf_brick=2,yf_brickr=2,yf_conc=4,yf_cope=3,yf_court=5.4,g_granite=SIZE.get('g_granite',3),g_lawn=SIZE.get('g_lawn',4))        # yf_*: blender/b_yifu_tex.py
PLAIN.update(yf_white=((.66,.63,.55),.8,0),yf_frame=((.018,.017,.019),.5,.3),yf_rib=((.37,.265,.205),.55,.25),yf_brown=((.075,.047,.043),.55,.3),yf_joint=((.27,.26,.235),.9,0),yf_purple=((.098,.068,.090),.7,0),yf_purpl2=((.052,.028,.045),.7,0),yf_bronze=((.026,.031,.029),.38,.55),yf_bronzl=((.075,.082,.074),.6,.3),yf_slate=((.040,.047,.043),.45,0),yf_slatej=((.075,.072,.060),.8,0),yf_gold=((.50,.31,.075),.4,.5),yf_goldd=((.20,.145,.055),.6,.3),yf_redb=((.29,.062,.036),.7,0),yf_mort=((.42,.36,.28),.9,0),yf_bench=((.20,.105,.055),.7,0),yf_board=((.72,.74,.76),.5,0),yf_boardb=((.10,.16,.42),.5,0),yf_steel=((.42,.43,.43),.35,.7),yf_col=((.24,.245,.24),.6,0),
  yf_letter=((.045,.034,.032),.45,.3),yf_alu=((.50,.51,.50),.45,.4),yf_soff=((.50,.48,.43),.85,0),yf_beam=((.115,.11,.10),.85,0),yf_tile=((.66,.67,.65),.25,0),yf_tileg=((.27,.275,.265),.4,0),
  yf_water=((.165,.185,.10),.06,0),yf_waterl=((.27,.285,.185),.07,0),yf_soil=((.10,.075,.05),.95,0),yf_post=((.014,.014,.015),.45,.3),yf_dark=((.012,.012,.014),.7,0))
BR='yf_brick';C='yf_conc';D='yf_frame';WH='yf_white';TL='tile_brown'
# ------------------------------------------------------------------ small helpers, copied from z_old.py (that module imports this one)
def Q(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def bars(b,x0,x1,z0,z1,y,us,vs,fm,t=.028,d=.055):
    """glazing bars at fractions us (upright) / vs (level); a tuple (f,g0,g1) gives a bar that only runs from g0 to g1"""
    if LV<0 or LV<1 and t<.03:return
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
def acu(b,x,z,y=-.12,k=1.):
    if LV<1:return
    b.box(x-.42*k,x+.42*k,y-.32,y,z,z+.6*k,'acbox','n');b.face([(x-.1*k+.22*k*math.cos(t*math.pi/4),y-.325,z+.3*k+.22*k*math.sin(t*math.pi/4)) for t in range(8)],'grille');b.box(x-.45*k,x+.45*k,y-.34,0,z-.05,z,'pipe','n')
def W(us=(.5,),vs=(.5,),fm='yf_frame',rev=.2,sill=None,sh=.14,so=.07,sx=.08,soldier=None,curt=.22,g='glass',t=.028,rm=None,ac=0,jamb=None):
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
def _h(i,j,k=0):
    v=math.sin(i*127.1+j*311.7+k*74.7)*43758.5453;return v-math.floor(v)
def noise(x,z,k=0):
    i,j=math.floor(x),math.floor(z);u,v=x-i,z-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return (_h(i,j,k)*(1-u)+_h(i+1,j,k)*u)*(1-v)+(_h(i,j+1,k)*(1-u)+_h(i+1,j+1,k)*u)*v
def ivy(s,L,mask,holes=(),z1=12,seed=1,m='sw_ivy',th=.16,base=.13):
    """climbing vine on the wall 0..L (facing -y): mask(x,z)>0 where it grows; holes=(x0,x1,z0,z1) stay free"""
    SIZE.setdefault('sw_ivy',1.6);b=s.b;c={2:.22,1:.45,0:1.1}.get(LV,4.5);nx=int(L/c)+1;nz=int(z1/c)+1;cx=L/nx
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
def walls(s,poly,f,skip=()):
    """call f(k,L) inside the frame of every edge k of a CCW outline"""
    for k,(p,q,L) in enumerate(edges(poly)):
        if k in skip:continue
        with edge(s.b,p,q):f(k,L)
def plinth(b,path,h,m='yf_conc',out=.12,closed=True):b.sweep(path,[(out,0),(out,h-.12),(0,h)] if LV>=0 else [(out,0),(out,h)],m,closed)
def holes(s,L,z0,z1,H,m):
    """H=[(x0,x1,za,zb,fn or None)]: one flat wall 0..L, solid parts merged between the levels"""
    if LV<0:                                              # far model: whole wall, one dark quad per window
        Q(s.b,0,L,z0,z1,0,m)
        for a,c,e,f,g in H:
            if g and (c-a)*(f-e)>2.4:Q(s.b,a,c,e,f,-.03,G_(s,.1))
        return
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
def pre(s,path,z0,z1,m='yf_conc',out=.08,back=.35,low=.6,closed=False,joint=1.25,bot=None):
    """precast parapet band with open joints"""
    b=s.b;b.sweep(path,[(0 if bot is None else -bot,z0),(out,z0),(out,z1),(-back,z1),(-back,z1-low)] if LV>=0 else [(out,z0),(out,z1),(-back,z1),(-back,z1-low)],m,closed)
    if LV>1:
        P=list(path)+([path[0]] if closed else [])
        for p,q in zip(P,P[1:]):
            L=math.dist(p,q);n=int(L/joint)
            with edge(b,p,q):
                for i in range(1,n):x=L*i/n;Q(b,x-.009,x+.009,z0,z1,-out-.004,'yf_joint')
                Q(b,0,L,(z0+z1)/2-.007,(z0+z1)/2+.007,-out-.004,'yf_joint') if z1-z0>1.6 else None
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
            if True and (v-u).length>.05:a,c=p.lerp(u,f)+n*.03,q.lerp(v,f)+n*.03;h=(u-p).normalized()*.03;b.face([a-h,c-h,c+h,a+h],seam)
def orna(b,x,z,y=0,h=.2):
    """square of herringbone brick in the frieze [C] [S]"""
    b.box(x-h,x+h,y-.018,y,z-h,z+h,BR,'n')
    if LV<2:return
    for x0,x1,z0,z1 in((x-h-.03,x+h+.03,z+h,z+h+.03),(x-h-.03,x+h+.03,z-h-.03,z-h),(x-h-.03,x-h,z-h,z+h),(x+h,x+h+.03,z-h,z+h)):Q(b,x0,x1,z0,z1,y-.004,'yf_slatej')
    for k in range(5):                                       # chevrons
        c=z-h+.02+.075*k
        for sg in(-1,1):
            e=[(x,c),(x+sg*h*.94,c+h*.94*.8),(x+sg*h*.94,c+h*.94*.8+.022),(x,c+.022)];e=[(u,min(v,z+h)) for u,v in e]
            if e[2][1]-e[1][1]>.004:b.face([(u,y-.021,v) for u,v in(e if sg>0 else e[::-1])],'yf_slatej')
def octo(cx,cy,x,y,k):return [(cx-x+k,cy-y),(cx+x-k,cy-y),(cx+x,cy-y+k),(cx+x,cy+y-k),(cx+x-k,cy+y),(cx-x+k,cy+y),(cx-x,cy+y-k),(cx-x,cy-y+k)]
def drape(b,x0,x1,z0,z1,y):
    """mauve curtain behind glass: folds of two tones"""
    n=max(2,round((x1-x0)/.11)) if LV>1 else 1
    for i in range(n):Q(b,x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n,z0,z1,y,'yf_purple' if i%2==0 else 'yf_purpl2')
def pipe(b,x,z,m='yf_alu',z0=.2):
    if LV<1:return
    b.cyl(.055,z0,z-.5,m,x,-.12,6,False);b.box(x-.12,x+.12,-.24,0,z-.5,z-.15,m,'n')
    for k in range(int(z/2.5)):b.box(x-.08,x+.08,-.14,0,1+k*2.5,1.05+k*2.5,m,'n')
def _font(n,d=SONG):
    L=_g.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{n}.ttc');return L[0] if L else d
LI=_font('Libian');XK=_font('Xingkai')
def scal(b,x,z,h,n,p=1.43,w=1.40,y=.10,m=WH):
    """n separate precast lintels of width w at pitch p, centred on x; each has a segmental lower edge"""
    if LV<0:Q(b,x-n*p/2,x+n*p/2,z,z+h,-.02,m);return
    K={2:7,1:5}.get(LV,2);a0=x-(n-1)*p/2
    if LV<1:w=p
    for i in range(n):
        c=a0+p*i;a,e=c-w/2,c+w/2;r=.51;P=[(a,z)]+[(c-r*math.cos(math.pi*k/K),z+.27*math.sin(math.pi*k/K)**.75) for k in range(K+1)]+[(e,z)]
        b.fill([(u,-y,v) for u,v in P]+[(e,-y,z+h),(a,-y,z+h)],m)
        for (u,v),(u2,v2) in zip(P,P[1:]):
            if u2-u>1e-4:b.face([(u,-y,v),(u,.12,v),(u2,.12,v2),(u2,-y,v2)],m)
        b.face([(a,-y,z+h),(e,-y,z+h),(e,0,z+h),(a,0,z+h)],m)
        if LV>0 or i==0:b.face([(a,-y,z+h),(a,0,z+h),(a,0,z),(a,-y,z)],m)
        if LV>0 or i==n-1:b.face([(e,-y,z),(e,0,z),(e,0,z+h),(e,-y,z+h)],m)
TALL=(5.25,8.12);UP=(9.75,11.72);LOWW=(2.0,3.18)
WT=W((),(.17,.70),D,.32,WH,.09,.05,.04,curt=.25);WU=W((.5,),(.70,),D,.25,None,curt=.2);WB=W((.22,.5,.78),(),D,.28,C,.08,.03,.0,curt=.1);W1=W((.5,),(.7,),D,.25,C,.08,.03,.0,curt=.15);WS=W((),(),D,.25,C,.08,.03,.0,curt=.1)
def tri(X,up=True,low=True,p=1.43):
    """holes of a group of three tall lights at every centre X: library floor, triplet under the eave, wide light of the ground floor"""
    if LV<0:return [(x-1.8,x+1.8,*TALL,WT) for x in X]+([(x-1.8,x+1.8,*UP,WU) for x in X] if up else [])
    H=[(x+d*p-.51,x+d*p+.51,*TALL,WT) for x in X for d in(-1,0,1)]
    if up:H+=[(x+d*p-.49,x+d*p+.49,*UP,WU) for x in X for d in(-1,0,1)]
    if low:H+=[(x-1.62,x+1.62,*LOWW,WB) for x in X]
    return H
def dress(s,X,L,up=True,seed=0,box=.5):
    """scalloped lintels, white lintel of the low light, precast boxes for coolers"""
    b=s.b;r=random.Random(seed+7)
    for x in X:
        scal(b,x,7.80,.70,3)
        if LV>0:
            b.box(x-1.70,x+1.70,-.05,.03,LOWW[1],LOWW[1]+.13,WH,'n')
            if r.random()<box or x==X[-1]:c=x+(-1 if x==X[-1] else r.choice((-1,0,0,1)))*1.43;b.box(c-.42,c+.42,-.42,0,4.42,5.02,C,'n')
def courses(b,L,x0=0,up=True,z1=12.1):
    """brick string over the ground floor, soldier course under the upper lights, line below the eave, small brackets of brick"""
    if LV<1:
        return
    b.box(x0,L,-.045,0,3.40,3.56,BR,'n');b.box(x0,L,-.03,0,3.62,3.72,BR,'n')
    if up:b.box(x0,L,-.04,0,9.45,9.72,BR,'n');b.box(x0,L,-.03,0,UP[1]+.02,UP[1]+.10,BR,'n')
def frieze(b,X,z,y=0,k=.24):
    if LV<2:return
    for x in X:
        for i,e in enumerate((-.16,0,.16)):b.box(x+e-.03,x+e+.03,y-.05,y,z-k,z+k,BR,'n')
def eave(b,path,z,o=1.1,h=.48,every=1.21,closed=False):
    """1991 eave: pale coffers between dark cross ribs, precast fascia, gutter edge"""
    if LV<0:b.sweep(path,[(0,z),(o,z)],'yf_soff',closed);b.sweep(path,[(o,z),(o,z+h)],C,closed);return
    b.sweep(path,[(0,z),(o-.1,z)],'yf_soff',closed);b.sweep(path,[(o-.1,z-.04),(o,z-.04),(o,z+h*.55),(o+.05,z+h*.58),(o+.05,z+h)],C,closed);b.sweep(path,[(o-.1,z),(o-.1,z-.04)],C,closed)
    b.sweep(path,[(o+.05,z+h),(o-.07,z+h-.01)],TL,closed)
    if LV<1:return
    P=list(path)+([path[0]] if closed else [])
    for p,q in zip(P,P[1:]):
        L=math.dist(p,q);n=max(1,round(L/every))
        with edge(b,p,q):
            b.box(0,L,-.16,0,z-.08,z,'yf_beam','n')
            for i in range(n):
                x=L*(i+.5)/n
                for e in((-.13,.13) if i%2 else (0,)):b.box(x+e-.05,x+e+.05,-o+.1,-.16,z-.09,z,'yf_beam','nst')
def caps(b,A,Bq,r=.11):
    """ridge or hip roll"""
    if LV>=0:b.tube(A,Bq,r,TL,6 if LV>0 else 4)
def paving(b,x0,x1,y0,y1,z,skip=()):
    """red tiles in a grid of pale stone strips; the texture yf_court holds the grid and starts at the origin of the frame"""
    b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],'yf_court')
def curbbed(b,P,z,m='g_lawn',k=.11,w=.14,stone='yf_cope'):
    """bed with a low granite edge, P CCW"""
    if LV<0:b.fill([(x,y,z+.03) for x,y in P],m);return
    b.sweep(P,[(0,z),(0,z+k),(-w,z+k),(-w,z+k-.05)],stone,True)
    if LV>=0:
        n=len(P);O=[]
        for i in range(n):
            a,c,d=V(P[i-1]),V(P[i]),V(P[(i+1)%n]);u,v=(c-a).normalized(),(d-c).normalized();N=V((-u.y,u.x))+V((-v.y,v.x));O.append(tuple(c+N*(w*2/max(N.length_squared,.2))/1.0))
        b.fill([(x,y,z+k-.05) for x,y in O],m)
    else:b.fill([(x,y,z+k-.05) for x,y in P],m)
def lamp(b,x,y,z,a=0,h=2.95,base=.45,bw=.55):
    """four black posts on a granite block, one pale globe on a stem between them [C] [P1] [T]"""
    with b.at(x,y,0,a):
        b.box(-bw,bw,-bw,bw,0,z+base,'yf_cope','b');z+=base
        for e in(-.24,.24):
            for g in(-.13,.13):b.box(e-.06,e+.06,g-.045,g+.045,z,z+h,'yf_post','b')
        if LV>0:
            for q in(z+.10,z+h-.30):b.box(-.2,.2,-.16,.16,q,q+.07,'yf_post','')
        b.cyl(.03,z+h-.3,z+h+.42,'yf_post',0,0,6,False);b.lathe([(.05,z+h+.36),(.13,z+h+.42),(.13,z+h+.46)],'yf_post',10,0,0);b.ball(.235,0,0,z+h+.64,'globe',{2:20,1:12}.get(LV,6))
def brickarch(b,xc,y0,y1,z0,top,ro,ri,m='yf_brickr'):
    """free-standing round arch: front at y0 (outside), back at y1"""
    N={2:24,1:16,0:8}.get(LV,4);zs=top-ro;P=lambda r:[(xc-r,z0)]+[(xc-r*math.cos(math.pi*i/N),zs+r*math.sin(math.pi*i/N)) for i in range(N+1)]+[(xc+r,z0)];A,I=P(ro),P(ri)
    for p,q,r,t in zip(A,A[1:],I,I[1:]):
        b.face([(p[0],y0,p[1]),(r[0],y0,r[1]),(t[0],y0,t[1]),(q[0],y0,q[1])],m);b.face([(p[0],y1,p[1]),(q[0],y1,q[1]),(t[0],y1,t[1]),(r[0],y1,r[1])],m)
        b.face([(p[0],y1,p[1]),(p[0],y0,p[1]),(q[0],y0,q[1]),(q[0],y1,q[1])],m);b.face([(r[0],y0,r[1]),(r[0],y1,r[1]),(t[0],y1,t[1]),(t[0],y0,t[1])],m)
# ================================================================== main house
def main(s):
    b=s.b;m=BR;g=W((),(.18,.70),D,.3,WH,.09,.05,.04,curt=.2);g1=W((.5,),(.7,),D,.25,C,.08,.03,0,curt=.15);gs=WS;TZ=16.1;TP=17.2;TW=17.85;X0=19.6;yS,yN=-4.9,19.75
    P=[(5.2,-23.5),(19.7,-23.5),(22.9,-20.3),(22.9,-5.9),(X0,yS),(X0,yN),(22.9,20.75),(22.9,33),(19.7,35.2),(5.2,35.2),(5.2,32.4),(-21.5,32.4),(-21.5,35),(-33.8,35),(-37,33.7),(-37,19.8),(-33.8,18.5),(-32,18.5),(-32,-7.3),(-33.8,-7.3),(-37,-8.6),(-37,-22.2),(-33.8,-23.5),(-21.5,-23.5),(-21.5,-17.6),(5.2,-17.6)]
    BAY={0:2.9,2:2.9,6:2.9} if LV>=0 else {};BD=.75      # south and east faces of the two eastern towers: the middle stands .75 m forward, corner windows at its ends [A] [S] [P1]
    BO=.6;BA,BC=.227,.784          # both western corner blocks: the middle of the west wall stands .6 m forward (aerial photograph, as in the old model)
    def bulged(I):
        O=[]
        for i in I:
            i%=len(P);O.append(P[i])
            if i in BAY and i!=I[-1]%len(P):
                p,q=V(P[i]),V(P[(i+1)%len(P)]);L=(q-p).length;t=(q-p)/L;n=V((t.y,-t.x));a,c=BAY[i],L-BAY[i];O+=[tuple(v) for v in(p+t*a,p+t*a+n*BD,p+t*c+n*BD,p+t*c)]
            if i in(14,20):
                (x,y0),(_,y1)=P[i],P[i+1];ya,yc=y0+(y1-y0)*BA,y0+(y1-y0)*BC;O+=[(x,ya),(x-BO,ya),(x-BO,yc),(x,yc)]
        return O
    Z4=((2.0,1.18,gs),(4.75,3.35,g),(9.65,1.75,g1),(13.5,1.75,g1))
    def pairs(X,L,dw=.75,w=1.02,four=True):
        if LV<0:return [(x-dw-w/2,x+dw+w/2,z,z+h,f) for x in X for z,h,f in Z4[1:4 if four else 3]]
        return [(x+d-w/2,x+d+w/2,z,z+h,f) for x in X for d in(-dw,dw) for z,h,f in Z4[:4 if four else 3]]
    def slot(L,w=.82,z0=3.4,z1=15.45):return (L/2-w/2,L/2+w/2,z0,z1,W((),[i/9 for i in range(1,9)],D,.16,None,curt=0))
    def front(L):
        u=lambda y:y-yS;nine=[.78,2.25,3.73,5.85,7.33,8.84,10.98,12.48,13.98]       # window centres in building y [A]
        H=pairs([u(-2.76),u(17.63)],L)+([(u(y)-.52,u(y)+.52,13.5,15.25,g1) for y in nine] if LV>=0 else [(u(y)-2.,u(y)+2.,13.5,15.25,g1) for y in nine[1::3]]);holes(s,L,0,TZ,H,m)
        for y in(-2.76,17.63):
            scal(b,u(y),7.76,.70,2,1.50,1.42)
            if LV>0:
                for d in(-.75,.75):b.box(u(y)+d-.5,u(y)+d+.5,-.16,0,3.78,4.62,C,'n');b.box(u(y)+d-.55,u(y)+d+.55,-.04,.02,3.18,3.28,WH,'n')
        a,c=u(-.77),u(15.43);d0,d1=u(3.27),u(11.38);yb,yg=-2.6,-.8;zt=YT
        if LV>0:
            b.box(0,a,-.045,0,3.40,3.56,m,'n');b.box(c,L,-.045,0,3.40,3.56,m,'n');b.box(0,L,-.035,0,15.42,15.54,m,'n');b.box(0,L,-.035,0,15.98,16.1,m,'nt')
            for y in(-3.4,-.09,2.53,4.75,7.34,10.1,12.8,15.2,18.3):orna(b,u(y),15.76)
            for x in(.06,u(-.95),u(15.9),L-.06):pipe(b,x,16.95,'yf_alu',YT)
        # brick piers with concrete caps, glass wall set back between them [A] [B] [D]
        for x0,x1 in((a,d0),(d1,c)):b.box(x0,x1,yb,0,0,9.25,m,'nbt');b.box(x0-.02,x1+.02,yb-.03,0,9.25,9.60,C,'n')
        b.box(d0,d1,yb+.35,0,8.45,9.60,D,'n')
        for y0,y1 in((3.72,5.80),(5.99,8.59),(8.78,10.94)):b.box(u(y0),u(y1),yb-.18,yb+.35,8.45,9.56,C,'n')
        for y0,y1 in((3.27,3.72),(10.94,11.38)):b.box(u(y0),u(y1),yb+.18,yb+.35,8.62,9.56,C,'n')
        if LV<0:Q(b,d0,d1,zt,8.45,yg,'glass')
        else:
            zz=8.45-zt;glazed(b,d0,d1,zt,8.45,yg,[.07,.22,.36,.5,.64,.78,.93],((3.71-zt)/zz,(5.23-zt)/zz,(6.83-zt)/zz),D,'glass',.035)
            if LV>0:
                for x in(d0+1.62,d1-1.62):b.box(x-.28,x+.28,yg-.03,yg,3.8,8.45,'yf_col','nb')           # pale lining of the two columns behind the glass
                b.box(d0,d1,yg-.12,yg,3.62,3.82,D,'n')
                for x in(d0+2.2,d0+4.05,d1-2.2):b.box(x-.9,x+.9,yg-.5,yg,3.45,3.62,'yf_alu','n');b.box(x-.03,x+.03,yg-.09,yg,zt,3.45,'yf_alu','nb')
        # ribbon window and blank precast band
        ra,rc=u(-.48),u(15.11);y=yb+.3;mu=[1.02,1.62,3.47,4.07,5.77,6.46,8.23,8.83,10.54,11.23,13.07,13.63]
        glazed(b,ra,rc,9.60,11.39,y,[(u(v)-ra)/(rc-ra) for v in mu] if LV>=0 else (),(),D,'glass',.04)
        if 1:
            for v0,v1 in((-.3,.9),(1.75,3.3),(4.2,4.7),(6.55,8.1),(8.95,9.6),(11.4,12.9)):drape(b,u(v0),u(v1),9.72,11.3,y-.004)
        for e_,sg in((ra,-1),(rc,1)):f=[(e_,y,9.6),(e_,0,9.6),(e_,0,11.39),(e_,y,11.39)];b.face(f if sg>0 else f[::-1],'glass_b')
        fa,fc=u(-.70),u(15.45);b.box(fa,fc,yb-.12,0,11.39,13.75,C,'n')
        if LV>0:
            for v in(.93,2.05,3.4,4.0,5.15,6.3,8.1,9.2,10.2,11.2,12.45,13.8):Q(b,u(v)-.009,u(v)+.009,11.39,13.75,yb-.124,'yf_joint')
        brickarch(b,u(7.31),yb-.32,yb+1.0,zt,8.02,1.585,1.27)
        if LV>=0:
            if LV>0:text(b,'逸夫館',u(12.79),yb,4.13,.70,'yf_letter',LI,.07,1.03)
        # shrub boxes left and right of the door are plants: patch_yifu.py
    def tower(L):
        if LV>0:b.box(0,L,-.035,0,15.42,15.54,m,'n');b.box(0,L,-.035,0,15.98,16.1,m,'nt');orna(b,L/2,15.76)
    def side(k,L):
        if k==4:front(L);return
        if k in(3,5):holes(s,L,0,TZ,[slot(L)],m);tower(L);return
        if k in(1,7):holes(s,L,0,TZ,[slot(L)],m);tower(L);return
        if k in BAY:           # above the tiled wings: window | bay with corner windows and a triplet | window [A] [U] [P1]
            a=BAY[k];zl=9.0;w=L-2*a
            if k:Q(b,0,L,0,zl,0,m)
            else:
                n=3;X=[L*(i+.5)/n for i in range(n)];holes(s,L,0,zl,[h for h in pairs(X,L) if h[3]<zl],m)
                for x in X:scal(b,x,7.76,.70,2,1.5,1.42)
            one=lambda x,z:(x-.475,x+.475,z,15.3,g1)
            holes(s,a,zl,TZ,[one(1.65,13.5)],m)
            with b.at(L-a,0):holes(s,a,zl,TZ,[one(a-1.65,13.5)],m)
            with b.at(a,-BD):
                cw=.74;cd=.62;H=[one(w/2+d*1.38,14.1) for d in((-1,0,1) if w>7.5 else (0,))]
                holes(s,w,zl,TZ,H+([(0,cw,13.5,15.3,None),(w-cw,w,13.5,15.3,None)] if LV>=0 else [(0,cw,13.5,15.3,WS),(w-cw,w,13.5,15.3,WS)]),m)
                for x,sg in((0,1),(w,-1)):
                    def sidef(y0,y1,z0,z1):f=[(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)];b.face(f if sg>0 else f[::-1],m)
                    if LV<0:sidef(0,BD,zl,TZ);continue
                    sidef(0,BD,zl,13.5);sidef(0,BD,15.3,TZ);sidef(cd,BD,13.5,15.3)
                    u=lambda e,f:(min(x+sg*e,x+sg*f),max(x+sg*e,x+sg*f))
                    b.box(*u(.05,cw),.05,cd,13.5,15.3,'glass','tb')
                    if LV>0:
                        b.box(*u(0,.09),0,.09,13.5,15.3,D,'tb');b.box(*u(cw-.07,cw),.0,.05,13.5,15.3,D,'tb');b.box(*u(0,.05),cd-.07,cd,13.5,15.3,D,'tb')
                        for z0,z1 in((13.5,13.58),(14.68,14.74),(15.22,15.3)):b.box(*u(.02,cw),.02,cd,z0,z1,D,'')
                    b.box(*u(-.05,cw+.05),-.05,cd+.04,13.36,13.5,C,'')
            if LV>0:
                for x0,x1,y in((0,a,0),(a,L-a,-BD),(L-a,L,0)):
                    b.box(x0,x1,y-.035,y,15.42,15.54,m,'n');b.box(x0,x1,y-.035,y,15.98,16.1,m,'nt')
                for x,y in((1.65,0),(a+.6,-BD),(a+w/2-2.,-BD),(a+w/2,-BD),(a+w/2+2.,-BD),(L-a-.6,-BD),(L-1.65,0)):orna(b,x,15.76,y)
            return
        if L<1.9:Q(b,0,L,0,TZ,0,m);return
        if k in(13,15,19,21):holes(s,L,0,TZ,[(L/2-.5,L/2+.5,z,z+h,g1) for z,h in((2.0,1.2),(5.2,2.0),(9.65,1.75),(13.7,1.3))],m);return
        if k in(14,20): # west walls of the two corner blocks: one | narrow, three together, narrow | one (An_Aerial_View_of_the_Main_Library.jpg)
            xa,xc=L*BA,L*BC;V4=((2.0,1.18,gs),(4.75,3.35,g),(9.65,1.75,g1),(13.7,1.3,g1));C3=[(.247,.6),(.392,.92),(.492,.92),(.588,.92),(.755,.6)]
            hs=lambda X,o=0:[(L*u-w/2-o,L*u+w/2-o,z,z+h,f) for u,w in X for z,h,f in V4]
            HA,HB,HC=hs([(.119,.92)]),hs(C3,xa),hs([(.867,.92)],xc);holes(s,xa,0,TZ,HA,m)
            with b.at(xa,-BO,0,0):holes(s,xc-xa,0,TZ,HB,m);scal(b,L*.492-xa,7.76,.70,3,1.33,1.3)
            with b.at(xc,0,0,0):holes(s,L-xc,0,TZ,HC,m)
            b.face([(xa,0,0),(xa,-BO,0),(xa,-BO,TZ),(xa,0,TZ)],m);b.face([(xc,-BO,0),(xc,0,0),(xc,0,TZ),(xc,-BO,TZ)],m);cut=lambda H:[h[:4] for h in H]
            if k==14:      # north-west block: creeper over the north end with its parapet
                ivy(s,xa,lambda x,z:1.5-max(0,x-1.9)*1.6-max(0,9-z)*.35,cut(HA),15.4,71)
                with b.at(0,-.13,0,0):ivy(s,xa,lambda x,z:2.0-max(0,15.4-z)*20,(),17.7,72)
                with b.at(xa,-BO-.13,0,0):ivy(s,xc-xa,lambda x,z:1.5-max(0,15.4-z)*20-max(0,x-6.4)*1.6-max(0,1.1-x)*1.6,(),17.6,73)
            else:
                ivy(s,xa,lambda x,z:1.3-max(0,10.5-z)*.5-max(0,z-15.1)*4,cut(HA),15.4,75)
                with b.at(xa,-BO,0,0):ivy(s,2.4,lambda x,z:.7-x*1.1-abs(z-11.4)*.55,cut([h for h in HB if h[1]<2.4]),14.0,76)
            return
        if k==17: # west front with four recessed slots high up
            H=[(L/2-9+6*i-1.35,L/2-9+6*i+1.35,11.4,12.8,W((.5,),(),D,.35,C,.5,.3,.12,curt=0)) for i in range(4)]+[(L/2-9+6*i+d-.51,L/2-9+6*i+d+.51,z,z+h,f) for i in range(4) for d in(-.75,.75) for z,h,f in Z4[:2]];holes(s,L,0,TZ,H,m)
            for i in range(4):b.box(L/2-9+6*i-1.5,L/2-9+6*i+1.5,-.3,0,12.8,13.15,C,'n');scal(b,L/2-9+6*i,7.76,.70,2,1.5,1.42)
            return
        n=max(1,round(L/4.4));X=[L*(i+.5)/n for i in range(n)];O=pairs(X,L);holes(s,L,0,TZ,O,m)
        for x in X:scal(b,x,7.76,.70,2,1.5,1.42)
        if k in(8,10,12):ivy(s,L,lambda x,z:1.4-abs(z-5)*.25+.8*math.sin(x*.7+k),[o[:4] for o in O],13,50+k)
        if LV>1 and k in(10,22,24):
            for x in X[::2]:acu(b,x+1.9,5.6);acu(b,x+1.9,10.0)
    PB=bulged(range(len(P)));walls(s,P,side);plinth(b,[p for p in PB],1.0,C,.08);b.fill([(x,y,16.4) for x,y in PB],'roof_dark')
    # parapets: precast band, the four corner blocks stand .65 m higher than the parts between them [A] [B] [elevation]
    n=len(P);corner=[(0,1,2,3,4),(5,6,7,8,9,10),(11,12,13,14,15,16,17),(18,19,20,21,22,23,24)]
    for I in corner:
        q=([P[25]] if I[0]==0 else [])+bulged(I)
        pre(s,q,TZ,TW,C,.12,.4,TW-16.3,False,1.8);b.sweep(q,[(.12,TW),(.17,TW),(.17,TW+.08),(-.42,TW+.08),(-.42,TW)],C) if LV>0 else None
    for I in((4,5),(10,11),(17,18),(24,25)):pre(s,[P[i] for i in I],TZ,TP,C,.12,.4,TP-16.3,False,1.35)
    # drum and mansard; centre and size from the axis photo [B] and the elevation
    cx,cy=-6.5,6.9;O=octo(cx,cy,19.8,18.8,6.6);z0,z1,z2=16.4,20.6,24.6;IN=[(cx-11.6,cy-12.6),(cx+11.6,cy-12.6),(cx+11.6,cy-12.6),(cx+11.6,cy+12.6),(cx+11.6,cy+12.6),(cx-11.6,cy+12.6),(cx-11.6,cy+12.6),(cx-11.6,cy-12.6)]
    def band(i,L):
        Q(b,0,L,z0,z1,0,'yf_brown');k=int(L/.42)
        for j in range(k+1 if LV>1 else 0):x=L*j/max(1,k);b.box(max(0,x-.03),min(L,x+.03),-.05,0,18.75,z1-.1,'yf_brown','nbt')
        k=max(1,int(L/1.45))
        for j in range(k):x=L*(j+.5)/k;b.box(x-.36,x+.36,-.03,0,17.25,18.35,'glass_b','n');(b.box(x+.5,x+.58,-.35,-.27,16.4,18.6,'yf_alu','b') if LV>1 and j%2 else None)
        b.box(0,L,-.14,0,z1-.12,z1+.02,'yf_brown','n')
    mansard(b,O,IN,z0,z1,z2,'yf_brown','yf_rib','yf_rib',.62 if LV>1 else .9,band)
    q=R(cx-11.6,cx+11.6,cy-12.6,cy+12.6);b.sweep(q,[(.05,z2-.05),(.05,z2+.1),(-.4,z2+.1),(-.4,21.0)],'yf_rib',True);b.fill([(x,y,21.05) for x,y in q],'roof_dark')
    if LV==0:b.fill([(x,y,22.4) for x,y in R(cx-10.6,cx+10.6,cy-10.4,cy+10.4)],'skylight')
    if LV>0:
        for i in range(11):
            for j in range(9):
                x,y=cx-9.6+i*1.92,cy-9.2+j*2.05;b.box(x-.75,x+.75,y-.75,y+.75,21.05,22.3,'steel','bt');b.lathe([(1.08,22.3),(.72,22.7),(0,22.9)],'skylight',4,x,y,45,405,smooth=False)
    b.box(9.6,14.0,19.4,25.1,16.4,21.3,'yf_brown','b')                      # plant room right of the mansard [A] [B] [U]
    if LV>1:
        for i in range(14):y=19.6+.41*i;b.box(14.0,14.05,y-.03,y+.03,16.4,21.3,'yf_brown','bw')
    if LV>0:b.cyl(.09,16.3,19.6,D,20.4,26.6,8);b.lathe([(.05,19.5),(.16,19.5),(.2,19.6),(0,19.8)],D,8,20.4,26.6)
    if LV<0:return
    s.ac(8,-20.5,16.4,5,'x');s.ac(-32,-21.5,16.4,5,'x');s.ac(-19,-15.6,16.4,8,'x');s.ac(-19,-13.4,16.4,8,'x');s.clutter(R(-35,-23,21,33),16.4,4);s.clutter(R(7,18,26,33),16.4,3)
# ================================================================== tiled wings south of the house (reading rooms round a garden court): pattern of the photographed fronts carried on
def tiled(s,q,ze=9.3,doors=(),skip=(),slope=.55):
    """two storeys, triplets of tall lights under scalloped lintels, wide lights below, hip roof; q CCW"""
    b=s.b
    for k,(p,r,L) in enumerate(edges(q)):
        if k in skip:continue
        with edge(b,p,r):
            n=int((L-.7)/4.85);X=[L/2+(i-(n-1)/2)*4.85 for i in range(n)];H=tri(X,False)
            for d in doors:
                if d[0]==k:H=[h for h in H if not(h[2]<3.3 and h[0]<d[1]+1.7 and h[1]>d[1]-1.7)]+[(d[1]-1.2,d[1]+1.2,.15,3.1,W((.25,.5,.75),(.74,),D,.4,C,.1,.0,0,curt=0))]
            if n<1 and L>2.5:H=[(L/2-.51,L/2+.51,*TALL,WT)]
            holes(s,L,0,ze,H,BR);dress(s,X,L,False,k*13+int(abs(p[0])));courses(b,L,0,False)
            if n<1 and L>2.5:scal(b,L/2,7.8,.7,1)
            frieze(b,X,ze-.45)
    b.sweep(q,[(.07,0),(.07,1.1),(0,1.14)],C,True);eave(b,q,ze,closed=True)
    s.P.setdefault(TL,[]).extend([Pitch(R(*r),ze+.48-.0,slope,None,1.05) for r in maxrects(q)])
def south(s):
    tiled(s,[(-35.3,-48.9),(-23.7,-48.9),(-23.7,-44.9),(6.3,-44.9),(6.3,-48.7),(18.8,-48.7),(18.8,-24.0),(6.1,-24.0),(6.1,-32.5),(-24.9,-32.5),(-24.9,-24.0),(-35.3,-24.0)],doors=((2,15.0),))
def garden(s):
    """paved court between the house and the southern wing: a second free-standing arch, planters and benches [arch_courtyard]"""
    b=s.b;z=.12;st='yf_cope';b.fill([(x,y,z) for x,y in((-21.4,-32.4),(5.9,-32.4),(5.9,-23.6),(5.1,-23.6),(5.1,-17.7),(-21.4,-17.7))],st)
    with b.at(-6.,-25.2,0,90):brickarch(b,0,-.26,.26,z,3.2,.97,.71)          # sizes by the benches beside it: 1.9 m wide, 3.1 m high, one brick thick
    with b.at(-16.2,-24.6,0,0):brickarch(b,0,-.26,.26,z,3.2,.97,.71)         # its twin further on, seen edge-on in the photo
    if LV<1:return
    for x0,x1,y0,y1 in((-13.6,-11.6,-26.3,-24.1),(-3.,2.4,-31.8,-30.2),(-14.,-3.,-31.8,-30.2),(-17.,-8.,-20.2,-18.6),(-4.,3.,-20.2,-18.6)):
        ring(b,R(x0,x1,y0,y1),z,z+.62,.14,z+.45,C);b.face([(x0+.14,y0+.14,z+.5),(x1-.14,y0+.14,z+.5),(x1-.14,y1-.14,z+.5),(x0+.14,y1-.14,z+.5)],'yf_soil')
    for x,y in((-9.5,-29.6),(-7.4,-29.6),(-1.,-29.6)):b.box(x-.9,x+.9,y-.2,y+.2,z+.38,z+.46,'yf_bench','');[b.box(x+e-.1,x+e+.1,y-.17,y+.17,z,z+.38,C,'bt') for e in(-.65,.65)]
def pavilion(s):
    """hip-roofed reading room at the mouth of the court [C] [P1] [P2]"""
    b=s.b;x0,x1,y0,y1=22.9,33.0,-21.4,-8.2;ze=9.3;q=R(x0,x1,y0,y1)
    for p,r in(((x0,y0),(x1,y0)),((x1,y1),(x0,y1))):
        with edge(b,p,r):
            L=x1-x0;X=[L-2.75,L-7.45] if p[0]==x0 else [2.75,7.45];holes(s,L,0,ze,tri(X,False),BR);dress(s,X,L,False,int(p[1]*10),.8);courses(b,L,0,False);frieze(b,[X[0],X[1]],ze-.42)
            if LV>1:
                for x in X:b.box(x-.22,x+.22,-.012,0,8.62,9.0,'yf_dark','n')                  # small vents over each group
    with edge(b,(x1,y0),(x1,y1)):
        L=y1-y0;c=L/2;a,e=c-2.62,c+2.62;zb,zt=4.15,8.62;d=1.35;g0=YM+.15
        Q(b,0,L,zt,ze,0,BR);Q(b,0,a,zb,zt,0,BR);Q(b,e,L,zb,zt,0,BR);Q(b,0,c-1.2,0,zb,0,BR);Q(b,c+1.2,L,0,zb,0,BR)
        if LV<0:Q(b,a,e,zb,zt,.02,'glass_b');Q(b,c-1.2,c+1.2,0,zb,.02,D);brickarch(b,c,-.35,.02,YM,7.55,1.45,1.17)
        else:
            for x,f in((a,0),(e,1)):h=[(x,0,zb),(x,d,zb),(x,d,zt),(x,0,zt)];b.face(h if not f else h[::-1],BR)
            b.face([(a,0,zt),(a,d,zt),(e,d,zt),(e,0,zt)],C)
            for x0_,x1_ in((a,c-1.2),(c+1.2,e)):b.face([(x0_,0,zb),(x1_,0,zb),(x1_,d,zb),(x0_,d,zb)],BR)
            for x,f in((c-1.2,0),(c+1.2,1)):h=[(x,0,0),(x,d,0),(x,d,zb),(x,0,zb)];b.face(h if not f else h[::-1],BR)
            b.box(a,e,.45,d,8.14,zt,C,'nwet');zz=8.14-zb
            glazed(b,a,e,zb,8.14,d,(.16,.38,.62,.84),(.38,.70),D,'glass',.035);glazed(b,c-1.2,c+1.2,g0,zb,d,(.28,.72),(.80,),D,'glass_b',.03)
            brickarch(b,c,-.42,.75,YM,7.55,1.45,1.17)
            b.box(c-1.17,c+1.17,-.62,.5,3.50,4.14,C,'');b.box(c-2.2,c+2.2,-1.25,d,YM-.2,g0,'yf_cope','nb')
            if LV>0:
                for u0,u1 in((0,c-1.45),(c+1.45,L)):b.box(u0,u1,-.05,0,3.42,3.60,BR,'n');b.box(u0,u1,-.03,0,3.66,4.1,BR,'n')
                b.box(0,L,-.035,0,8.66,8.78,BR,'n')
                for x in(1.6,3.5,L/2,L-3.5,L-1.6):orna(b,x,9.03,0,.18)
    c=(y0+y1)/2
    for p in([(x0,y0),(x1,y0),(x1,c-1.5)],[(x1,c+1.5),(x1,y1),(x0,y1)]):b.sweep(p,[(.07,0),(.07,1.35),(0,1.40)],C)
    eave(b,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],ze);sl=.55;o=1.05;z=ze+.48;h=(y1-y0)/2+o;zr=z+h*sl;X=x1+o
    E0,E1,A,F0,F1,Z=(X,y0-o,z),(X,y1+o,z),(X-h,c,zr),(x0,y0-o,z),(x0,y1+o,z),(x0,c,zr)
    b.face([E0,E1,A],TL);b.face([F0,E0,A,Z],TL);b.face([E1,F1,Z,A],TL);b.face([F1,F0,Z],TL);b.face([(x0,y1,0),(x0,y0,0),(x0,y0,ze+.5),(x0,y1,ze+.5)],BR);[caps(b,*t) for t in((E0,A),(E1,A),(A,Z))]
# ================================================================== north wing with the gate passage, east wing front
XR0,XR1,GP=22.9,96.6,4.85
def north(s):
    b=s.b;ze=12.1;p,q=(XR0,wl(XR0)),(XR1,wl(XR1));L=math.dist(p,q);u=lambda x:(x-XR0)*L/(XR1-XR0);yk=33.9
    cx=[63.0-GP*i-2.145 for i in range(8)];T1=(64.0,67.9);T2=(74.6,78.2);pr=.35
    with edge(b,p,q):
        a=u(T1[0]);X=[u(x) for x in cx][::-1];H=tri(X)+[(u(23.86)-.51,u(23.86)+.51,*TALL,WT),(u(23.86)-.30,u(23.86)+.30,*UP,WS)];holes(s,a,0,ze,H,BR);dress(s,X,a,True,5);scal(b,u(23.86),7.80,.70,1);courses(b,a)
        frieze(b,[x+d for x in X for d in(-2.42,)]+[X[-1]+2.42],ze-.26,0,.12);pipe(b,.12,11.6,'yf_alu',YT)
        for x0,x1 in(T1,T2):          # the two towers beside the passage [A] [F]
            i,j=u(x0),u(x1);c=(j-i)/2+(.25 if x0==T1[0] else -.15)
            with b.at(i,-pr):holes(s,j-i,0,ze,[(c-.5,c+.5,*UP,WU),(c-.52,c+.52,5.0,7.85,WT),(c-.52,c+.52,*LOWW,WS)],BR);courses(b,j-i);frieze(b,[c-1.2,c+1.2] if j-i>3.8 else [c],ze-.26,0,.12)
            b.face([(i,0,0),(i,-pr,0),(i,-pr,ze),(i,0,ze)],BR) if x0==T1[0] else b.face([(i,0,8.15),(i,-pr,8.15),(i,-pr,ze),(i,0,ze)],BR);b.face([(j,-pr,0),(j,0,0),(j,0,ze),(j,-pr,ze)],BR) if x0==T2[0] else b.face([(j,-pr,8.15),(j,0,8.15),(j,0,ze),(j,-pr,ze)],BR)
        i,j=u(T1[1]),u(T2[0]);c=(i+j)/2;w=j-i              # bridge over the passage
        with b.at(i,0):holes(s,w,8.77,ze,[(w/2+d*1.43-.49,w/2+d*1.43+.49,*UP,WU) for d in(-1,0,1)],BR);courses(b,w)if LV<1 else (b.box(0,w,-.04,0,9.45,9.72,BR,'n'),b.box(0,w,-.03,0,UP[1]+.02,UP[1]+.10,BR,'n'))
        dp=wl(T1[1])-0;b.box(i,j,-.10,0,8.15,8.77,C,'nwe')
        j0=u(T2[1]);Q(b,j0,L,0,ze,0,BR) if LV<0 else holes(s,L-j0,0,ze,[],BR) if False else [Q(b,j0,L,0,ze,0,BR)]
        if LV>0:b.box(j0,L,-.04,0,9.45,9.72,BR,'n')
        if LV>=0:ivy(s,1.0,lambda x,z:-1,(),2,1) if False else None
    # inside of the passage: walls, soffits, open gallery at the middle floor [F] [plan]
    y0=lambda x:wl(x);xa,xb=T1[1],T2[0];yb=yk
    b.face([(xa,yb,0),(xa,y0(xa)-pr,0),(xa,y0(xa)-pr,8.15),(xa,yb,8.15)][::-1],BR);b.face([(xb,y0(xb)-pr,0),(xb,yb,0),(xb,yb,8.15),(xb,y0(xb)-pr,8.15)][::-1],BR)
    b.face([(xa,y0(xa)-.1,8.15),(xa,yb,8.15),(xb,yb,8.15),(xb,y0(xb)-.1,8.15)],'yf_soff')
    ya,yc=y0(xa)+2.5,yb-2.5
    b.face([(xa,ya,3.7),(xa,yc,3.7),(xb,yc,3.7),(xb,ya,3.7)],'yf_soff');b.face([(xa,ya,4.15),(xb,ya,4.15),(xb,yc,4.15),(xa,yc,4.15)],C)
    for y,r in((ya,0),(yc,180)):
        with b.at(xa if r==0 else xb,y,0,r):
            w=xb-xa;Q(b,0,w,3.7,4.15,0,C);b.box(0,w,0,.25,4.15,5.2,BR,'bwe');n=4
            for k in range(3):b.box(.95+1.7*k,2.55+1.7*k,-.45,0,4.45,5.2,C,'n')
            for k in range(n):x=(k+.5)*w/n;(b.box(x-.22,x+.22,0,.45,5.2,8.15,BR,'bt') if k else None)
            if LV>0:
                for k in range(n):b.box(k*w/n+(.0 if k==0 else 0),(k+1)*w/n,.02,.3,7.75,8.15,C,'twe')
    # north side: same rhythm, two stair towers with canted ends stand out (plan); no photo
    with edge(b,(XR1,yk),(XR0,yk)):
        v=lambda x:XR1-x;Lk=XR1-XR0;zz=ze
        i,j=v(78.2),v(74.6);X=[v(93.6),v(88.75),v(83.9)];holes(s,i,0,ze,tri(X),BR);dress(s,X,i,True,8,.7);courses(b,i)
        i,j=v(T2[0]),v(T1[1]);w=j-i
        with b.at(i,0):holes(s,w,8.77,ze,[(w/2+d*1.43-.49,w/2+d*1.43+.49,*UP,WU) for d in(-1,0,1)],BR)
        b.box(i,j,-.10,0,8.15,8.77,C,'nwe')
        i=v(T1[0]);X=[v(x) for x in cx]
        with b.at(i,0):
            X=[x-i for x in X];holes(s,Lk-i,0,ze,tri(X)+[(v(23.86)-i-.3,v(23.86)-i+.3,*UP,WS)],BR);dress(s,X,Lk-i,True,9,.7);courses(b,Lk-i)
    for x0,x1 in(T1,T2):
        q=[(x1,yk),(x1,yk+1.0),(x1-.8,yk+1.8),(x0+.8,yk+1.8),(x0,yk+1.0),(x0,yk)]
        for a,c in zip(q,q[1:]):
            l=math.dist(a,c)
            with edge(b,a,c):holes(s,l,0,12.7,[(l/2-.45,l/2+.45,1.8,11.6,W((),[i/8 for i in range(1,8)],D,.16,None,curt=0))] if l>2 else [],BR)
        b.fill([(x,y,12.7) for x,y in q],'roof_mid');b.sweep(q,[(0,12.4),(.1,12.4),(.1,12.95),(-.2,12.95),(-.2,12.7)],C)
    with edge(b,(XR1,wl(XR1)),(XR1,yk)):l=yk-wl(XR1);X=[l/2-2.5,l/2+2.5];holes(s,l,0,ze,tri(X),BR);dress(s,X,l,True,3);courses(b,l)
    # concrete plinth, eaves, roof
    b.sweep([(XR0,wl(XR0)),(T1[0],wl(T1[0]))],[(.07,0),(.07,1.55),(0,1.6)],C);b.sweep([(T2[1],wl(T2[1])),(80.,wl(80.))],[(.07,0),(.07,.9),(0,.95)],C)
    for x0,x1 in(T1,T2):b.sweep([(x0,wl(x0)-pr),(x1,wl(x1)-pr)],[(.07,0),(.07,.9),(0,.95)],C)
    P=[(XR0,wl(XR0)),(XR1,wl(XR1)),(XR1,yk),(XR0,yk)];eave(b,P,ze);o=1.05;z=ze+.48;S0,S1,N1,N0=(XR0,wl(XR0)-o),(XR1+o,wl(XR1)-o),(XR1+o,yk+o),(XR0,yk+o);hw=(N0[1]-S0[1])/2;zr=z+hw*.55
    hE=(N1[1]-S1[1])/2;A=(XR0,(S0[1]+N0[1])/2,zr);E=(XR1+o-hE,(S1[1]+N1[1])/2,zr);v=lambda t:(*t,z)
    b.face([v(S0),v(S1),E,A],TL);b.face([v(N1),v(N0),A,E],TL);b.face([v(S1),v(N1),E],TL);b.face([v(N0),v(S0),A],TL);b.face([(XR0,yk,0),(XR0,wl(XR0),0),(XR0,wl(XR0),ze+.5),(XR0,yk,ze+.5)],BR);[caps(b,*t) for t in((A,E),(E,v(S1)),(E,v(N1)))]
def eastwing(s):
    """west front of the east wing on the library's wall line h: open gallery behind five round arches [N] [K] [F], porch with two flights (plan)"""
    b=s.b;yt=wl(80.)+.05;p,q=(80.0,yt),(79.68,-6.35);L=math.dist(p,q);v=lambda y:yt-y;ze=9.0;R_=1.38;zs,z0=6.50,4.62;dp=2.3;zf=4.05;X=[v(YA+3.8*k) for k in(2,1,0,-1,-2)]
    with edge(b,p,q):
        if LV<0:
            Q(b,0,L,0,ze,0,BR)
            for x in X:b.fill([(u,-.03,z) for u,z in arch(x-R_,x+R_,z0,zs,8)],'yf_dark')
        else:
            N={2:20,1:12}.get(LV,6);O=[arch(x-R_,x+R_,z0,zs,N) for x in X];hx=v(17.6)
            H=[(hx-.55,hx+.55,4.55,6.55,W1),(v(16.1)-.2,v(16.1)+.2,1.2,2.8,WS)]+[(X[k]-.85,X[k]+.85,1.0,2.95,W1) for k in(0,1,3,4)]
            holes(s,L,0,3.8,[h for h in H if h[2]<3.8],BR)
            b.fill([(x,0,z) for x,z in rect(0,L,3.8,ze)],BR,[[(x,0,z) for x,z in o] for o in O]+[[(x,0,z) for x,z in rect(*H[0][:4])]])
            W1(s,hx,1.1,4.55,2.0,BR)
            for x,o in zip(X,O):
                for a,c in zip(o[1:],o[2:]+o[:1]):b.face([(a[0],0,a[1]),(c[0],0,c[1]),(c[0],.42,c[1]),(a[0],.42,a[1])],BR)
                b.face([(x-R_,0,z0),(x+R_,0,z0),(x+R_,.42,z0),(x-R_,.42,z0)],WH)
                if LV>0:
                    P=arch(x-R_,x+R_,z0,zs,N)[2:]
                    for a,c in zip(P,P[1:]):f=lambda t,r:(x+(t[0]-x)*r,-.012,zs+(t[1]-zs)*r);b.face([f(c,1.0),f(a,1.0),f(a,1.17),f(c,1.17)],BR)
            a,c=X[0]-R_-.35,X[-1]+R_+.35;b.box(a,c,-.09,.0,z0-.13,z0,WH,'n')
            # gallery: floor, ceiling, back wall with blind arches and dark doors
            b.face([(a,.42,zf),(c,.42,zf),(c,dp,zf),(a,dp,zf)],C);b.face([(a,.42,8.35),(a,dp,8.35),(c,dp,8.35),(c,.42,8.35)],'yf_soff');b.face([(a,.42,zf),(a,dp,zf),(a,dp,8.35),(a,.42,8.35)],BR);b.face([(c,.42,8.35),(c,dp,8.35),(c,dp,zf),(c,.42,zf)],BR)
            b.fill([(x,.42,z) for x,z in rect(a,c,zf,8.35)][::-1],BR,[[(x,.42,z) for x,z in o] for o in O]);Q(b,a,c,zf,8.35,dp,BR)
            for k,x in enumerate(X):
                P=arch(x-.95,x+.95,zf,6.75,10 if LV>0 else 6);b.fill([(u,dp-.02,z) for u,z in P],BR)
                if LV>0:
                    for g,h in zip(P[1:],P[2:]):f=lambda t,r:(x+(t[0]-x)*r,dp-.05,6.75+(max(t[1],6.75)-6.75)*r if t[1]>6.75 else t[1]);b.face([f(h,1.0),f(g,1.0),f(g,1.09),f(h,1.09)],BR)
                if k in(0,2,4):Q(b,x-.75,x+.75,zf,6.15,dp-.06,'yf_dark')
            if LV>0:b.box(0,L,-.04,0,3.40,3.72,BR,'n');b.box(0,L,-.03,0,8.45,8.56,BR,'n')
            b.sweep([(0,0),(v(YA+2.3),0)],[(.07,0),(.07,.85),(0,.9)],C);b.sweep([(v(YA-2.3),0),(L,0)],[(.07,0),(.07,.85),(0,.9)],C)
            ho=[(o[0],o[1],o[2],o[3]) for o in H]+[(x-R_,x+R_,z0,zs+R_) for x in X]
            ivy(s,6.6,lambda x,z:1.9-x*.55-max(0,z-6.8)*.9+(.8 if abs(z-3.9)<.6 else 0)-max(0,1.2-z)*.3,ho,8.5,31)
    # porch: stone-clad box with a pale coping, a flight along the wall on either side [T] [plan]. The two globe lamps of the 1990s photo [T] are gone in the later one [A]
    x0,x1=75.9,79.8;a,c=YA-2.25,YA+2.25
    for f,r in(((x0,c),(x0,a)),((x0,a),(x1,a)),((x1,c),(x0,c))):
        l=math.dist(f,r)
        with edge(b,f,r):holes(s,l,0,2.75,[(l/2-.4,l/2+.4,1.1,2.2,WS)] if l<4.2 and LV>=0 else [],'yf_cope')
    b.box(x0-.12,x1,a-.12,c+.12,2.75,2.95,'yf_cope','')
    if LV>=0:
        for sg in(-1,1):
            y0=c+.12 if sg>0 else a-.12
            for k in range(8 if LV>0 else 4):
                h=2.0*(1-(k)/(8 if LV>0 else 4));dy=.46*(1 if LV>0 else 2);b.box(77.9,79.8,y0+sg*dy*k,y0+sg*dy*(k+1),0,h,'yf_cope','b')
            f=[(0,0),(0,2.75),(.6,2.75),(4.0,.75),(4.0,0)]
            for xx in((77.7,77.9),):
                q=[(y0+sg*u,z) for u,z in f];q=q if sg>0 else q[::-1]
                b.fill([(xx[1],y,z) for y,z in q][::-1],'yf_cope');b.fill([(xx[0],y,z) for y,z in q],'yf_cope')
                for (y1_,z1_),(y2_,z2_) in zip(q,q[1:]+q[:1]):b.face([(xx[0],y2_,z2_),(xx[0],y1_,z1_),(xx[1],y1_,z1_),(xx[1],y2_,z2_)],'yf_cope')
def tower2ivy(s):
    b=s.b
    with edge(b,(74.6,wl(74.6)-.35),(78.2,wl(78.2)-.35)):ivy(s,3.6,lambda x,z:1.2-abs(z-4.1)*.75-max(0,1.6-x)*.7,[(1.1,2.3,4.9,7.9),(1.1,2.3,1.9,3.2)],6.5,33)
    with edge(b,(78.2,wl(78.2)),(80.0,wl(80.0))):ivy(s,1.8,lambda x,z:1.4+x*.8-max(0,z-6.5)*.8,[],9.2,34)
# ================================================================== the court
def ring(b,P,z0,z1,w,zin,m,cap=None):
    """closed wall on the outline P (CCW, outer face), top z1, inner face down to zin"""
    b.sweep(P,[(0,z0),(0,z1)],m,True);b.sweep(P,[(0,z1),(-w,z1)],cap or m,True);b.sweep(P,[(-w,z1),(-w,zin)],m,True)
def inset(P,w):
    n=len(P);O=[]
    for i in range(n):
        a,c,d=V(P[i-1]),V(P[i]),V(P[(i+1)%n]);u,v=(c-a).normalized(),(d-c).normalized();N=V((-u.y,u.x))+V((-v.y,v.x));q=c+N*(2*w/N.length_squared);O.append((q.x,q.y))
    return O
def court(s):
    b=s.b;M,T=YM,YT;X0=19.6;st='yf_cope'
    ys,yn=YA-7.35,YA+7.3                                    # ends of the upper flight
    paving(b,X0,31.4,-8.2,wl(26),T,[(X0,22.2,-.5,3.2),(X0,22.2,11.5,15.3)])
    for a,c in((-8.2,ys),(yn,wl(33))):paving(b,31.4,33.6,a,c,T)
    NS,TR=(5,.55) if LV>=0 else (1,2.2)
    if LV<0:b.face([(31.4,yn,T),(31.4,ys,T),(33.6,ys,M),(33.6,yn,M)],st)                                     # far model: one slope
    else:                                                    # upper flight: 5 risers of 11 cm, .55 m treads [B] [A]
        for i in range(5):
            x=31.4+.55*i;z=T-(T-M)*i/5;b.face([(x,ys,z-(T-M)/5),(x,yn,z-(T-M)/5),(x,yn,z),(x,ys,z)],st)
            if i<4:z-=(T-M)/5;b.face([(x,ys,z),(x+.55,ys,z),(x+.55,yn,z),(x,yn,z)],st)
    # planters at both ends of the flight and the parapet of the terrace [A] [U] [B]
    for P in(YOCT_N,YOCT_S):
        ring(b,P,0,2.0,.17,1.62,C);b.fill([(x,y,1.66) for x,y in inset(P,.17)],'yf_soil')
        if LV>1:
            for p,q in zip(P,P[1:]+P[:1]):
                l=math.dist(p,q)
                if l>2.2:
                    with edge(b,p,q):
                        for k in range(1,int(l/1.7)+1):x=l*k/(int(l/1.7)+1);Q(b,x-.012,x+.012,M,1.98,-.004,'yf_joint')
    for y0,y1 in((-8.2,YOCT_S[0][1]+.0),(YOCT_N[3][1],wl(33.6))):
        b.box(33.43,33.6,y0,y1,0,2.0,C,'bns')
        if LV>1:
            for k in range(1,int((y1-y0)/1.7)+1):y=y0+(y1-y0)*k/(int((y1-y0)/1.7)+1);b.face([(33.604,y-.012,M),(33.604,y+.012,M),(33.604,y+.012,1.98),(33.604,y-.012,1.98)],'yf_joint')
    b.box(32.95,33.6,-8.36,-8.2,0,2.0,C,'bn')                 # its return to the pavilion
    # middle court
    (px0,px1,px2),(pb,pa)=YPOOL;b0,b1,a0,a1=YA-pb,YA+pb,YA-pa,YA+pa;yN=16.9;xE=61.7;yS=-6.3
    bN=[(33.6,yN),(64.0,yN)];NB=(34.4,41.0,12.8,16.9);SW=(33.7,40.6,-8.1,-2.0);SE=(52.6,61.7,-6.3,-1.4);sk=[NB,SW,SE]
    paving(b,33.6,px0,yS,yN,M,sk);paving(b,px0,px1,b1,yN,M,sk);paving(b,px0,px1,yS,b0,M,sk)
    ne,nw=YA+6.6,YA-6.6
    paving(b,px1,xE,a1,ne,M,sk);paving(b,px1,xE,nw,a0,M,sk);paving(b,px1,61.0,ne,yN,M,sk);paving(b,px1,xE,yS,nw,M,sk)
    paving(b,33.0,57.62,-21.4,yS,M,sk+[(55.6,57.7,-21.4,yS)]);paving(b,41.6,52.7,-23.2,-21.4,M)
    # beds: juniper strip along the north wing, spreading juniper by the steps, cedars by the pavilion, slopes beside the lower steps
    n0=[(33.6,yN),(58.2,yN),(58.2,wl(58.2)+.02),(33.6,wl(33.6)+.02)];curbbed(b,n0,M,'yf_soil')
    curbbed(b,[(34.4,14.6),(36.0,13.1),(40.6,12.8),(41.0,yN),(34.4,yN)],M,'yf_soil');curbbed(b,[(33.7,-8.1),(40.6,-8.1),(40.6,-4.0),(39.0,-2.7),(33.7,-2.7)],M,'yf_soil');curbbed(b,[(35.2,-2.3),(36.6,-2.3),(36.6,-1.0),(35.2,-1.0)],M,'yf_soil')
    curbbed(b,[(55.7,-21.3),(57.55,-21.3),(57.55,yS-.05),(55.7,yS-.05)],M)
    curbbed(b,[(52.7,yS),(61.6,yS),(61.6,-.4),(59.6,-.5),(57.6,-1.4),(52.7,-1.4)],M)
    g='g_lawn';zz=M+.06;w=lambda x:wl(x)+.02
    for sg in(1,-1):
        e=ne if sg>0 else nw
        if sg>0:F=[[(58.2,yN,zz),(60.2,ne+.1,zz),(61.5,ne+.35,zz),(61.5,w(61.5),zz),(58.2,w(58.2),zz)],[(61.5,ne+.35,zz),(63.2,ne+.9,.12),(64.4,ne+1.6,.12),(64.4,w(64.4),.12),(61.5,w(61.5),zz)]]
        else:F=[[(61.6,yS,zz),(64.3,yS,.12),(64.3,nw-1.5,.12),(63.2,nw-.9,.12),(61.6,nw-.35,zz)]]
        for f in F:
            b.fill(f,g)
            for (x0,y0,z0),(x1,y1,z1) in zip(f,f[1:]+f[:1]):b.face([(x0,y0,0),(x1,y1,0),(x1,y1,z1),(x0,y0,z0)],st)                      # its edge down to the paving
        # granite cheek, oblique, stepping down with the bank [A] [T]
        K=[(60.1,e-.0*sg,M+.16),(61.4,e+.02*sg,M+.16),(63.1,e+.62*sg,.30)];o=.26*sg
        for (x0,y0,z0),(x1,y1,z1) in zip(K,K[1:]):
            t=[(x0,y0,z0),(x1,y1,z1),(x1,y1+o,z1),(x0,y0+o,z0)];b.face(t if sg>0 else t[::-1],st)
            i=[(x0,y0,0),(x1,y1,0),(x1,y1,z1),(x0,y0,z0)];b.face(i if sg>0 else i[::-1],st);i=[(x1,y1+o,0),(x0,y0+o,0),(x0,y0+o,z0),(x1,y1+o,z1)];b.face(i if sg>0 else i[::-1],st)
        x,y,z=K[-1];i=[(x,y,0),(x,y+o,0),(x,y+o,z),(x,y,z)];b.face(i if sg>0 else i[::-1],st)
    b.sweep([(64.4,ne+1.6),(64.4,wl(64.4))],[(0,0),(0,.12)],st) if 0 else b.face([(64.4,ne+1.6,0),(64.4,w(64.4),0),(64.4,w(64.4),.12),(64.4,ne+1.6,.12)],st);b.face([(64.3,yS,0),(64.3,nw-1.5,0),(64.3,nw-1.5,.12),(64.3,yS,.12)],st)
    for (x0,y0),(x1,y1) in(((63.2,ne+.9),(64.4,ne+1.6)),((64.3,nw-1.5),(63.2,nw-.9))):b.face([(x0,y0,0),(x1,y1,0),(x1,y1,.12),(x0,y0,.12)],st)
    # lower flights, 5 risers of 13 cm, left and right of the pool arm
    for y0,y1 in((a1,ne),(nw,a0)):
        if LV<0:b.face([(xE,y1,M),(xE,y0,M),(xE+1.2,y0-(.4 if y0==nw else 0),0),(xE+1.2,y1+(.4 if y1==ne else 0),0)],st);continue
        for i in range(5):
            x=xE+.30*i;z=M-M*i/5;e=.55*min(1,max(0,(x+.3-61.4)/1.7));ya,yb=(y0,y1+e) if y0==a1 else (y0-e,y1);b.face([(x,ya,z-M/5),(x,yb,z-M/5),(x,yb,z),(x,ya,z)],st)
            if i:b.face([(x-.30,ya,z),(x,ya,z),(x,yb,z),(x-.30,yb,z)],st)
    # pool: granite coping, white and grey tiles inside, shallow water
    P=[(px0,b0),(px1,b0),(px1,a0),(px2,a0),(px2,a1),(px1,a1),(px1,b1),(px0,b1)];zr=M+.45;gm='yf_cope';w_=.42
    I=inset(P,w_);zw=M-.12
    b.sweep(P,[(0,0),(0,zr-.15)],gm,True);b.sweep(P,[(0,zr-.15),(.04,zr-.15),(.04,zr),(-w_-.03,zr),(-w_-.03,zr-.13),(-w_,zr-.13)],st,True);b.sweep(P,[(-w_,zr-.13),(-w_,zr-.42)],'yf_tile',True);b.sweep(P,[(-w_,zr-.42),(-w_,zw-.02)],'yf_tileg',True)
    b.fill([(x,y,zw) for x,y in I],'yf_water')
    if LV>0:
        for p,q in zip(I,I[1:]+I[:1]):                      # tile joints: this edge runs the other way round for someone in the pool
            l=math.dist(p,q);n=int(l/(.27 if LV>1 else .54))
            with edge(b,q,p):
                for k in range(1,n):x=l*k/n;Q(b,x-.007,x+.007,zr-.42,zr-.13,-.004,'yf_dark')
        for p,q in zip(I,I[1:]+I[:1]):
            l=math.dist(p,q);n=max(1,round(l/1.08))
            with edge(b,q,p):
                for k in range(n):x=l*(k+.5)/n;Q(b,x-.135,x+.135,zw+.01,zr-.42,-.003,'yf_tile')
        for p,q in zip(P,P[1:]+P[:1]):
            l=math.dist(p,q);n=max(1,round(l/.92))
            with edge(b,p,q):
                for k in range(1,n):x=l*k/n;Q(b,x-.007,x+.007,0 if p[0]==px2==q[0] else M,zr-.15,-.004,'yf_joint')
        wx0,wx1,wx2,h1,h2=px0+w_,px1-w_,px2-w_,pb-w_,pa-w_              # pale strips of the tiled floor seen through the shallow water [K] [U]
        for y in(-3.3,-2.2,-1.1,0,1.1,2.2,3.3):b.face([(wx0,YA+y-.11,zw+.004),(wx1 if abs(y)>1.2 else wx2,YA+y-.11,zw+.004),(wx1 if abs(y)>1.2 else wx2,YA+y+.11,zw+.004),(wx0,YA+y+.11,zw+.004)],'yf_waterl')
        for i in range(1,17):
            x=px0+1.08*i-.1;h=h1 if x+.11<wx1 else h2
            if x+.11<wx2 and not wx1-.01<x+.11<wx1+.3:b.face([(x-.11,YA-h,zw+.006),(x+.11,YA-h,zw+.006),(x+.11,YA+h,zw+.006),(x-.11,YA+h,zw+.006)],'yf_waterl')
        for x,y in((37.6,YA-1.6),(37.6,YA+1.1),(37.6,YA+4.4),(41.6,15.0),(46.0,16.1),(50.6,16.0),(55.2,15.9),(59.9,13.3),(37.6,YA-4.6)):b.box(x-.2,x+.2,y-.42,y+.42,M,M+.006,'yf_dark','b')      # drains
    if LV>=0:fountain(b,48.2,YA,M-.32)
    # outer edges of the raised ground towards the south and its steps
    k=4;b.sweep([(33.0,-21.4),(41.6,-21.4),(41.6,-23.2-.36*(k-1))],[(0,0),(0,M)],st);b.sweep([(52.7,-23.2-.36*(k-1)),(52.7,-21.4),(57.62,-21.4)],[(0,0),(0,M)],st)
    b.face([(57.62,-21.4,0),(57.62,yS,0),(57.62,yS,M),(57.62,-21.4,M)],st)
    if LV<0:b.face([(41.6,-23.2,M),(41.6,-24.28,0),(52.7,-24.28,0),(52.7,-23.2,M)],st)
    for i in range(k if LV>=0 else 0):
        y=-23.2-.36*i;z=M-M*i/k;b.face([(41.6,y,z-M/k),(52.7,y,z-M/k),(52.7,y,z),(41.6,y,z)],st)
        if i:b.face([(41.6,y,z),(52.7,y,z),(52.7,y+.36,z),(41.6,y+.36,z)],st)
    if LV>0:
        for x0 in(41.6,52.7):
            y1,y0=-23.2,-23.2-.36*(k-1);f=[(x0,y0,M),(x0,y1,M)]
            b.box(x0-.16,x0+.16,y0-.1,-21.4,0,M+.14,st,'b')
    if LV>=0:
        lamp(b,40.4,-9.5,M,0);[lamp(b,x,-24.35,M,0) for x in(41.35,52.95)]
        details(b)
        for y in(YA+3.0,YA-2.3):                             # planted strips before the piers of the entrance [A] [D]
            c=(1.05,) ;yy=y+(2.6 if y>YA else -2.6);b.box(22.35,23.5,yy-1.7,yy+1.7,T,T+.06,'yf_soil','b')
def fountain(b,x,y,z):
    """bronze fountain of the class of 1922 on its chamfered slate pedestal; sizes from [A] (solved) and the dry front view [O]: 3.67 m from the floor of the pool to the rim of the upper bowl"""
    S='yf_slate';BZ='yf_bronze';n={2:40,1:20}.get(LV,8);zp=z+1.23
    def oc(h,c):return [(h,-h+c),(h,h-c),(h-c,h),(-h+c,h),(-h,h-c),(-h,-h+c),(-h+c,-h),(h-c,-h)]
    with b.at(x,y):
        A,B_=oc(.66,.17),oc(.60,.155)
        for k in range(8):
            p,q,r,t=A[k],A[(k+1)%8],B_[(k+1)%8],B_[k];b.face([(*p,z),(*q,z),(*r,zp),(*t,zp)],S)
            if LV>1:                                        # joints of the slabs
                f=lambda u,v,o=.004:(V((*p,z)).lerp(V((*q,z)),u)).lerp(V((*t,zp)).lerp(V((*r,zp)),u),v)+V((q[1]-p[1],p[0]-q[0],0)).normalized()*o
                for v in(.24,.49,.74):b.face([f(0,v-.004),f(1,v-.004),f(1,v+.004),f(0,v+.004)],'yf_slatej')
                if k%2==0:
                    for u in(.33,.67):b.face([f(u-.005,0),f(u+.005,0),f(u+.005,1),f(u-.005,1)],'yf_slatej')
                if k==0:                                    # three short lines of gilt inscription, only hinted at
                    for j in range(3):
                        for i in range(6 if j else 4):u=.42+.055*(i-(1 if j else 0));b.face([f(u-.02,.66-.045*j,.006),f(u+.02,.66-.045*j,.006),f(u+.02,.68-.045*j,.006),f(u-.02,.68-.045*j,.006)],'yf_goldd')
        b.fill([(*p,zp) for p in B_],S);q=lambda L:[(r,zp+h) for r,h in L]
        b.lathe(q([(.38,0),(.405,.035),(.405,.075),(.37,.105),(.30,.115),(.30,.145),(.255,.165),(.20,.24),(.175,.36),(.158,.60),(.165,.66),(.21,.68),(.215,.74),(.19,.765)] if LV>0 else [(.40,0),(.38,.11),(.22,.2),(.16,.6),(.2,.76)]),BZ,n)
        b.lathe(q([(.19,.765),(.30,.82),(.48,.93),(.66,1.06),(.72,1.085),(.79,1.10),(.80,1.14),(.785,1.185),(.74,1.19),(.70,1.165),(.40,1.13),(.15,1.13)] if LV>0 else [(.2,.76),(.7,1.08),(.8,1.14),(.74,1.19),(.15,1.13)]),BZ,n)
        b.lathe(q([(.15,1.13),(.165,1.20),(.155,1.27),(.165,1.36),(.150,1.46),(.115,1.50),(.118,1.54),(.155,1.60),(.195,1.72),(.198,1.80),(.165,1.94),(.105,2.03),(.092,2.08),(.115,2.115)] if LV>0 else [(.15,1.13),(.16,1.4),(.12,1.5),(.2,1.76),(.1,2.06)]),BZ,n)
        b.lathe(q([(.115,2.115),(.22,2.16),(.35,2.24),(.425,2.33),(.44,2.36),(.465,2.37),(.468,2.41),(.45,2.435),(.42,2.43),(.30,2.39),(0,2.37)] if LV>0 else [(.1,2.06),(.36,2.24),(.465,2.4),(0,2.37)]),BZ,n)
        if LV>1:
            for i in range(28):                              # gadroons of the upper bowl, flutes of the lower one, acanthus round the vase
                a=2*math.pi*i/28;c,d=math.cos(a),math.sin(a);R_=lambda r,h:(r*c,r*d,zp+h)
                for (r0,h0),(r1,h1) in zip([(.22,2.155),(.35,2.235)],[(.35,2.235),(.43,2.33)]):b.tube(R_(r0,h0),R_(r1,h1),.017,BZ,5)
                if i%2==0:b.tube(R_(.30,.815),R_(.48,.925),.012,BZ,4);b.tube(R_(.48,.925),R_(.65,1.05),.012,BZ,4)
            for i in range(10):
                a=2*math.pi*i/10;c,d=math.cos(a),math.sin(a);R_=lambda r,h:(r*c,r*d,zp+h);b.tube(R_(.158,1.60),R_(.197,1.74),.020,BZ,5);b.tube(R_(.197,1.74),R_(.168,1.93),.018,BZ,5);b.tube(R_(.166,1.21),R_(.166,1.37),.016,BZ,5)
def details(b):
    """small things of the photographs: notice board at the door, steel bin by the planter, black path light in the bed [J] [A] [S]"""
    M,T=YM,YT;b.cyl(.19,M,M+.78,'yf_steel',34.15,-3.0,14)
    if LV<1:return
    b.lathe([(.19,M+.70),(.20,M+.70),(.20,M+.73),(.19,M+.73)],'yf_post',14,34.15,-3.0)
    with b.at(25.2,10.7,0,80):
        b.box(-.32,.32,-.29,-.03,T,T+.06,'yf_steel','b')                              # its foot: ties both boards and the ground together
        for g_ in(-1,1):                                   # two leaning boards, each a closed slab
            q=[(-.32,g_*.28,T+.05),(.32,g_*.28,T+.05),(.32,g_*.02,T+1.55),(-.32,g_*.02,T+1.55)][::-g_];r=[(x,y-g_*.03,z) for x,y,z in q];b.face(q,'yf_board');b.face(r[::-1],'yf_board')
            for i in range(4):j=(i+1)%4;b.face([q[i],r[i],r[j],q[j]],'yf_board')
        for z0,z1 in((.95,1.42),(.30,.80)):b.face([(-.26,-.28+.26*(z0-.05)/1.5-.006,T+z0),(.26,-.28+.26*(z0-.05)/1.5-.006,T+z0),(.26,-.28+.26*(z1-.05)/1.5-.006,T+z1),(-.26,-.28+.26*(z1-.05)/1.5-.006,T+z1)],'yf_boardb')
    b.box(37.6,37.74,-3.55,-3.41,M+.05,M+.62,'yf_post','b');b.box(37.63,37.71,-3.52,-3.44,M+.62,M+.72,'yf_board','bt');b.box(37.6,37.74,-3.55,-3.41,M+.72,M+.80,'yf_post','')
def namestone(s):
    """清华大学图书馆: granite slab of four pieces with engraved gilt letters before a wall of red glazed brick, slanting relief plan before its right end; on the lawn by the road south of the library (sizes from the 1990s photo, letters and joints from the 2018 one; place from the solved photo camera, within about 3 m)"""
    b=s.b;x,y,a=_P['YSTONE'];L=2.75;H=1.78
    with b.at(x,y,0,a):
        b.box(-L,L,0,.85,0,H,'yf_redb','b');b.box(-L+.05,L-.42,-.05,0,.16,1.60,'yf_cope','n')
        if LV>1:                                             # courses at the ends, soldier bricks along the top
            for k in range(1,48):x=-L+2*L*k/48;Q(b,x-.005,x+.005,1.625,H,-.003,'yf_mort');b.face([(x-.005,0,H+.003),(x+.005,0,H+.003),(x+.005,.85,H+.003),(x-.005,.85,H+.003)],'yf_mort')
            for k in range(1,22):
                z=.077*k;Q(b,L-.42,L,z-.005,z+.005,-.003,'yf_mort')
                for x,f in((L+.003,1),(-L-.003,-1)):q=[(x,0,z-.005),(x,.85,z-.005),(x,.85,z+.005),(x,0,z+.005)];b.face(q if f>0 else q[::-1],'yf_mort')
        if LV>0:
            for x in(-1.60,-.42,1.02):Q(b,x-.006,x+.006,.16,1.60,-.053,'yf_joint')
            text(b,'清華大學圖書館',-.72,-.044,.92,.50,'yf_gold',XK if LV>1 else _font('Kaiti'),.014,1.36)
            for k,w in((0,2.5),(1,2.7),(2,2.9)):                # the three lines of dates, only hinted at
                for i in range(int(w/.072)):
                    if LV>1 and (i*7+k)%13:x=-L+.55+.072*i;Q(b,x,x+.042,.61-.12*k,.648-.12*k,-.0535,'yf_goldd')
        X0,X1=1.35,3.0;f=[(X0,-1.05,.05),(X1,-1.05,.05),(X1,-1.05,.42),(X0,-1.05,.42)];b.face(f,'yf_cope');b.face([(X0,-1.05,.42),(X1,-1.05,.42),(X1,-.2,.78),(X0,-.2,.78)],'yf_cope');b.face([(X1,-.2,0),(X0,-.2,0),(X0,-.2,.78),(X1,-.2,.78)],'yf_cope')
        b.fill([(X0,-.2,0),(X0,-1.05,0),(X0,-1.05,.42),(X0,-.2,.78)],'yf_cope');b.fill([(X1,-1.05,0),(X1,-.2,0),(X1,-.2,.78),(X1,-1.05,.42)],'yf_cope');b.face([(X0,-1.05,0),(X1,-1.05,0),(X1,-1.05,.05),(X0,-1.05,.05)],'yf_cope')
        if LV>0:
            g=lambda u,v:(X0+u*(X1-X0),-1.05+.85*v,.42+.36*v+.012)
            for u0,u1,v0,v1 in((.12,.88,.62,.72),(.12,.2,.2,.62),(.4,.48,.35,.62),(.48,.7,.35,.45),(.8,.88,.25,.62),(.2,.4,.2,.3)):b.face([g(u0,v0),g(u1,v0),g(u1,v1),g(u0,v1)],'yf_letter')
def yifu(s):
    namestone(s);main(s);south(s);garden(s);pavilion(s);north(s);eastwing(s);court(s)
    if LV>=0:tower2ivy(s)
