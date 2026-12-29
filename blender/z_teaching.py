"""Zone "teaching": 三教, 四教 (真维斯楼), 五教 (郑年锦楼), 六教 (裕元楼) A/B/C with its bridges, 文南楼 (黄松益楼), 文北楼 (松山金炯珠楼), 泥沙实验室, 环境实验楼 and the small houses between them.
Walls are written edge by edge: wl() cuts openings into one wall plane, pn() glazes them, rows() lays window grids out. 六教 is typed in world metres (see W6)."""
from zkit import *
def _l(h):return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
PLAIN.update(zt_render=(_l('#CFC2AF'),.8,0),zt_render_d=(_l('#B9AB97'),.8,0),zt_conc=(_l('#C6BBAA'),.85,0),zt_conc_g=(_l('#A8A192'),.88,0),zt_conc_w=(_l('#C9C4B8'),.8,0),zt_terra=(_l('#87483A'),.72,0),zt_terra_d=(_l('#7C4034'),.75,0),zt_spand=(_l('#66362F'),.75,0),
  zt_joint=((.17,.15,.125),.9,0),zt_brk5=(_l('#70504A'),.85,0),zt_brk5j=(_l('#5B423D'),.9,0),zt_tile=(_l('#915A49'),.8,0),zt_tilej=(_l('#834C3B'),.85,0),zt_rock=(_l('#A29C90'),.9,0),zt_joint_t=((.13,.047,.035),.9,0),zt_fr=((.035,.028,.026),.45,.1),zt_frb=((.075,.028,.022),.45,.1),zt_gl1=((.045,.065,.075),.05,0),zt_gl2=((.10,.14,.165),.08,0),zt_curt=((.07,.11,.22),.35,0),zt_curtb=((.20,.26,.34),.4,0),zt_curtw=((.36,.37,.36),.35,0),
  zt_alu=((.56,.58,.59),.32,.35),zt_louv=((.70,.71,.71),.35,.3),zt_glroof=((.10,.21,.24),.12,.1),zt_ink=((.035,.030,.028),.5,.3),zt_wood=((.42,.20,.05),.45,0),zt_white=((.74,.73,.69),.6,0),zt_brown=((.17,.125,.085),.85,0),zt_stone=((.30,.245,.18),.85,0),zt_purple=((.13,.02,.22),.5,0),
  zt_plinth=((.33,.30,.26),.85,0),zt_brickd=((.20,.085,.055),.85,0),zt_pbrick=(_l('#A5574E'),.85,0),zt_green=((.30,.42,.38),.5,.2))
import glob as _g
_ft=lambda n:next(iter(_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/'+n)),'/System/Library/Fonts/Supplemental/Songti.ttc')
XK,WB,LB=_ft('Xingkai.ttc'),_ft('WeibeiSC-Bold.otf'),_ft('Libian.ttc')
_text=text
def text(b,*a,**k): # lettering is far too heavy for the far level
    if LV>=0:_text(b,*a,**k)
# ------------------------------------------------------------------ glazing and walls (x along the wall, -y outside)
def sty(**k):
    d=dict(cv=(.5,),rh=(.68,),fr='zt_fr',fw=.06,bar=.045,rev=.22,sill=None,g=(('glass',4),('zt_gl1',4),('zt_gl2',1),('zt_curtw',1)),ex=());d.update(k);d['cv']=tuple(i/d['cv'] for i in range(1,d['cv'])) if isinstance(d['cv'],int) else d['cv'];return d
def pick(rng,g):
    t=rng.random()*sum(w for _,w in g)
    for n,w in g:
        t-=w
        if t<=0:return n
    return g[0][0]
def pn(b,x0,x1,z0,z1,y,S,lv,rng):
    fm,f,bw=S['fr'],S['fw'],S['bar']/2;G=pick(rng,S['g']);a,c,e,g=(x0+f,x1-f,z0+f,z1-f) if lv>=0 else (x0,x1,z0,z1);d=.05 if lv>1 else .012
    if lv>=0:
        o=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)];i=[(a,y,e),(c,y,e),(c,y,g),(a,y,g)]
        for k in range(4):b.face([o[k],o[(k+1)%4],i[(k+1)%4],i[k]],fm)
        if lv>1:
            for k in range(4):p,q=i[k],i[(k+1)%4];b.face([p,q,(q[0],y+d,q[2]),(p[0],y+d,p[2])],fm)
    b.face([(a,y+d,e),(c,y+d,e),(c,y+d,g),(a,y+d,g)] if lv!=1 and lv!=0 else [(x0,y+d,z0),(x1,y+d,z0),(x1,y+d,z1),(x0,y+d,z1)],G)
    if lv<0:return
    if lv>1 and S.get('half') and rng.random()<S['half']: # a drawn curtain behind part of the pane
        t=rng.choice((.25,.35,.5));u,v=(a,a+(c-a)*t) if rng.random()<.5 else (c-(c-a)*t,c);b.face([(u,y+d-.004,e),(v,y+d-.004,e),(v,y+d-.004,g),(u,y+d-.004,g)],S.get('cm','zt_curtw'))
    X=lambda t:a+(c-a)*t;Z=lambda t:e+(g-e)*t
    B_=[('v',t,0,1) for t in S['cv']]+[('h',t,0,1) for t in S['rh']]+(list(S['ex']) if lv>0 else [])
    for k,t,u,v in B_:
        if k=='v':q=(X(t)-bw,X(t)+bw,Z(u),Z(v));sk='nbt'
        else:q=(X(u),X(v),Z(t)-bw,Z(t)+bw);sk='nwe'
        yf=y+(.008 if k=='v' else .014) if lv>1 else y+d-(.006 if k=='v' else .009)
        if lv>1:b.box(q[0],q[1],yf,y+d,q[2],q[3],fm,sk)
        else:b.face([(q[0],yf,q[2]),(q[1],yf,q[2]),(q[1],yf,q[3]),(q[0],yf,q[3])],fm)
def wl(b,xa,xb,z0,z1,m,ops=(),lv=LV,rng=random):
    """one wall plane with openings (x0,x1,z0,z1,style or None for a bare hole)"""
    F=lambda a,c,e,g,mm,y=0:b.face([(a,y,e),(c,y,e),(c,y,g),(a,y,g)],mm)
    if lv<0:
        H=[o for o in ops if o[4] is None];ops=[o for o in ops if o[4]]
        for o in ops:pn(b,o[0],o[1],o[2],o[3],-.04,o[4],-1,rng)
        ops_=H
    else:ops_=ops
    xs=sorted({xa,xb}|{o[k] for o in ops_ for k in(0,1)});P=None;runs=[]
    for a,c in zip(xs,xs[1:]):
        if c-a<1e-4:continue
        k=tuple(sorted({(o[2],o[3]) for o in ops_ if o[0]<(a+c)/2<o[1]}));
        if runs and runs[-1][2]==k:runs[-1][1]=c
        else:runs.append([a,c,k])
    for a,c,k in runs:
        z=z0
        for e,g in k:
            if e>z+1e-4:F(a,c,z,e,m)
            z=max(z,g)
        if z<z1-1e-4:F(a,c,z,z1,m)
    if lv<0:return
    if m in('zt_brk5','zt_tile') and lv>1:
        dz=.15 if m=='zt_brk5' else .3;zc=z0+dz
        while zc<z1-.1:
            Q=[(xa,xb)]
            for o in ops:
                if o[2]-.02<zc<o[3]+.02:Q=[p for a,c in Q for p in((a,min(c,o[0])),(max(a,o[1]),c)) if p[1]-p[0]>.02]
            for a,c in Q:b.face([(a,-.004,zc-.009),(c,-.004,zc-.009),(c,-.004,zc+.009),(a,-.004,zc+.009)],m+'j')
            zc+=dz
    for x0,x1,e,g,S in ops:
        if S is None:continue
        r=S['rev'];rm=S.get('rm') or m
        if r>.01:
            b.face([(x0,0,e),(x0,r,e),(x0,r,g),(x0,0,g)],rm);b.face([(x1,0,g),(x1,r,g),(x1,r,e),(x1,0,e)],rm);b.face([(x0,0,g),(x0,r,g),(x1,r,g),(x1,0,g)],rm);b.face([(x0,0,e),(x1,0,e),(x1,r,e),(x0,r,e)],S.get('sm') or rm)
        pn(b,x0,x1,e,g,max(r-.05,0),S,lv,rng)
        if S['sill'] and lv>0:b.box(x0-.06,x1+.06,-.07,0,e-.1,e,S['sill'],'n')
def rows(x0,x1,n,w,zs,h,S,skip=()):
    """n equal bays between x0 and x1, a window w wide in the middle of each, one row per z"""
    k=(x1-x0)/n;return [(x0+k*(i+.5)-w/2,x0+k*(i+.5)+w/2,z,z+h,S) for z in zs for i in range(n) if i not in skip]
def plate(b,T,t,m,zb=None):
    """closed plate: T = upper face, anticlockwise from above; t thick, or flat underneath at zb"""
    U=[(x,y,z-t if zb is None else zb) for x,y,z in T];b.face(T,m);b.face(U[::-1],m)
    for i in range(len(T)):j=(i+1)%len(T);b.face([U[i],U[j],T[j],T[i]],m)
def shell(b,q,z0,z1,m,E={},lv=LV,rng=random,skip=()):
    for i,(p,r,L) in enumerate(edges(q)):
        if i in skip:continue
        with edge(b,p,r):wl(b,0,L,z0,z1,m,E.get(i,()),lv,rng)
def jh(b,x0,x1,z,m='zt_joint',t=.014,y=-.012):
    if LV>0:b.face([(x0,y,z-t),(x1,y,z-t),(x1,y,z+t),(x0,y,z+t)],m)
def jv(b,x,z0,z1,m='zt_joint',t=.014,y=-.012):
    if LV>0:b.face([(x-t,y,z0),(x+t,y,z0),(x+t,y,z1),(x-t,y,z1)],m)
def jg(b,x0,x1,z0,z1,dx,dz,m='zt_joint'):
    if LV<1:return
    n=max(1,round((x1-x0)/dx)) if dx else 0;k=max(1,round((z1-z0)/dz)) if dz else 0
    for i in range(1,n):jv(b,x0+(x1-x0)*i/n,z0,z1,m)
    for i in range(1,k):jh(b,x0,x1,z0+(z1-z0)*i/k,m,y=-.014)
def rf(b,q,z,zp,m='roof_mid',cop='conc',t=.3,o=.04,inner=None):
    """flat roof at z behind a parapet that ends at zp"""
    b.fill([(*p,z) for p in q],m)
    if zp-z<.02:return
    if LV<0:b.sweep(q,[(0,zp),(-t,zp),(-t,z)],cop,True)
    else:b.sweep(q,[(0,zp-.02),(o,zp),(o,zp+.07),(-t,zp+.09),(-t,z)],cop,True)
def acu(b,x,z,y=0,w=.82):
    """split air conditioner on brackets"""
    if LV<1:return
    b.box(x-w/2,x+w/2,y-.42,y-.1,z,z+.56,'acbox','n');r=.21;b.face([(x-.12+r*math.cos(t*math.pi/4),y-.424,z+.28+r*math.sin(t*math.pi/4)) for t in range(8)],'grille')
    for e in(-.3,.3):b.box(x+e-.02,x+e+.02,y-.44,y,z-.05,z,'pipe','n')
def vtext(b,s,x,z,h,m='gold',font=XK,step=1.18,y=0,dep=.05,far=False):
    """vertical lettering, first character centred at x with its top at z"""
    if LV<1 and not far:return
    for i,c in enumerate(s):text(b,c,x,y,z-h*(.9+step*i),h,m,font,dep)
def st(b,x0,x1,y,z,m='granite',tr=.32,side=True):
    """straight flight down to the ground in front of (−y of) y"""
    n=max(1,round(z/.15));r=z/n
    if LV<0:return b.box(x0,x1,y-n*tr*.6,y,0,z*.7,m,'nb')
    for i in range(n):b.box(x0,x1,y-(n-1-i)*tr-tr,y,r*i,r*(i+1),m,'nb')
def rail(b,P,h=1.0,m='steel',n=3,gap=1.6,r=.025):
    """tube railing along points (x,y,z)"""
    if LV<1:return
    for p,q in zip(P,P[1:]):
        L=math.dist(p,q);k=max(1,round(L/gap))
        for i in range(k+1):
            t=i/k;c=[p[j]+(q[j]-p[j])*t for j in range(3)];b.tube(c,(c[0],c[1],c[2]+h),r,m,6)
        for j in range(n):b.tube((p[0],p[1],p[2]+h*(1-j/n)),(q[0],q[1],q[2]+h*(1-j/n)),r if j==0 else r*.6,m,6)
def cols(q,n=6):return [i for i in range(n)]
# ================================================================== 三教
W3=sty(cv=3,rh=(.74,),rev=.24,half=.55,cm='zt_curtw',sill=None);W3t=sty(cv=2,rh=(.42,),rev=.2,half=.3);W3g=sty(cv=3,rh=(.74,),rev=.2,g=(('glass',5),('zt_gl1',2)))
def sanjiao3(s): # section 3: five storeys, main door under a long canopy near the west end of the south front (photos 2015, 2023)
    b,lv,rg=s.b,s.lv,s.rng;m='zt_render';Z=[1.6,5.62,9.22,12.82];X0,X1,Y0,Y1=-28.5,36,-6.7,10;L=X1-X0;n=8;bw=L/n;top=20.4;q=R(X0,X1,Y0,Y1)
    def front(ent):
        ops=[]
        for i in range(n):
            a=bw*i+.42;w=bw-.84
            if not(ent and i in(1,2)):ops+=rows(a,a+w,3,2.0,[Z[0]],1.95,W3g)
            ops+=rows(a,a+w,3,2.02,Z[1:],1.9,W3)+rows(a,a+w,6,.95,[16.45],1.85,W3t)
        if ent:ops+=[(bw+.3,3*bw-.3,.75,4.0,None)]
        wl(b,0,L,0,top,m,ops,lv,rg)
        b.box(0,L,-.32,0,18.55,top,m,'n')
        for i in range(n+1):
            x=max(.21,min(L-.21,bw*i));b.box(x-.21,x+.21,-.22,0,.6,18.55,m,'nbt')
        for i in range(n):
            a=bw*i+.42;w=bw-.84
            for j in range(1,6):b.box(a+w*j/6-.07,a+w*j/6+.07,-.3,0,16.2,18.55,m,'nt') if lv>0 else None
            for z in(4.95,8.6,12.2,15.85):jh(b,a-.2,a+w+.2,z)
            if lv>0:
                for j in(1,2):jv(b,a+w*j/3,3.95,5.55);jv(b,a+w*j/3,7.6,9.15);jv(b,a+w*j/3,11.2,12.75)
                if i%2==0:b.tube((bw*i+.32,-.05,.3),(bw*i+.32,-.05,18.55),.05,'zt_render_d',6)
            for z in(5.62,9.22,12.82,16.45):
                for j in range(3):
                    if rg.random()<(.42 if z>12 else .16):acu(b,a+w*(j+.5)/3+rg.choice((-.6,.6)),z-.72)
            if lv>1:
                for j in range(3): # window guards on the ground floor
                    if ent and i in(1,2):continue
                    c=a+w*(j+.5)/3
                    for t in range(9):b.box(c-.98+t*.245-.01,c-.98+t*.245+.01,-.05,-.03,1.6,3.55,'iron','bt')
                    for z in(1.62,3.5):b.box(c-1,c+1,-.055,-.03,z,z+.03,'iron','')
        for k in range(1,round(L/2.7)):jv(b,L*k/round(L/2.7),18.6,top,y=-.332)
        if ent: # recessed porch, two granite piers, canopy 16 m long, five steps
            a,c=bw+.3,3*bw-.3;y=2.2;b.face([(a,0,.75),(c,0,.75),(c,y,.75),(a,y,.75)],'granite');b.face([(a,0,4.0),(a,y,4.0),(c,y,4.0),(c,0,4.0)],'zt_white');b.face([(a,0,.75),(a,y,.75),(a,y,4),(a,0,4)],'zt_plinth');b.face([(c,0,4),(c,y,4),(c,y,.75),(c,0,.75)],'zt_plinth')
            with b.at(0,y,0):
                wl(b,a,c,.75,4,'zt_plinth',[(a+4.2,a+10.4,.8,3.7,sty(cv=(.25,.5,.75),rh=(.78,),rev=.1,g=(('glass',1),)))],lv,rg)
                text(b,'第三教学楼',a+12.2,-.02,2.3,.3,'gold',XK);b.box(a+11.3,a+13.1,-.06,0,2.12,2.75,'zt_wood','n') if lv>0 else None
            for x in(a+3.4,a+11.4):b.box(x-.38,x+.38,-1.5,-.8,.75,4.0,'zt_brickd','b')
            b.box(a-1.4,c+1.6,-3.2,-.24,3.95,4.85,'zt_conc','');b.box(a-2,c-.5,-3.4,0,0,.75,'granite','nb');st(b,a+1.4,c-1.5,-3.4,.75)
            for x in(a-.9,c+.4):
                if lv>0:b.box(x-.35,x+.35,-4.9,-4.2,0,2.2,'granite','b');b.box(x-.45,x+.45,-5,-4.1,2.2,2.4,'granite','');b.cyl(.09,2.4,2.62,'iron',x,-4.55,8);b.ball(.24,x,-4.55,2.84,'globe',12)
    with edge(b,(X0,Y0),(X1,Y0)):front(True)
    with edge(b,(X1,Y1),(X0,Y1)): # north front: plain with two-light windows, big windows in the end bays (photo from the road)
        ops=[]
        for z in(1.6,5.62,9.22,12.82,16.4):
            for i in range(n):
                a=bw*i+.42;w=bw-.84;ops+=rows(a,a+w,2,2.3,[z],1.9,W3) if i in(0,n-1) else rows(a,a+w,3,1.9,[z+.35],1.3,sty(cv=2,rh=(),rev=.2))
        wl(b,0,L,0,top,m,ops,lv,rg);b.box(0,L,-.2,0,18.7,top,m,'n')
        for i in range(n+1):x=max(.21,min(L-.21,bw*i));b.box(x-.21,x+.21,-.18,0,0,18.7,m,'nbt')
        for i in range(n):
            for z in(4.95,8.6,12.2,15.85):jh(b,bw*i+.22,bw*(i+1)-.22,z)
            for z in(9.22,12.82,16.4):
                if rg.random()<.45:acu(b,bw*(i+.27),z-.72)
    for p,r in(((X1,Y0),(X1,Y1)),((X0,Y1),(X0,Y0))):
        with edge(b,p,r):wl(b,0,Y1-Y0,0,top,m,(),lv,rg);jg(b,0,Y1-Y0,0,top,2.8,1.8)
    rf(b,R(X0,X1,Y0,Y1),19.3,top,'roof_pale');s.clutter(R(X0+2,X1-4,Y0+2,Y1-2),19.3,9);s.head(-12,-7,-5,-1,19.3,2.2,m)
    if lv>0:
        for i in range(5):b.box(4+i*2.6,6+i*2.6,5.2,7.6,19.3,21,'steel','b')
    # west stair annex and lower east end with its projecting concrete boxes
    sh=sty(cv=2,rh=(),rev=.2)
    shell(b,R(-33.1,X0,-2.5,Y1),0,18.6,m,{0:rows(.5,4.1,1,1.6,[2.5,6,9.6,13.2],1.3,sh),3:rows(1,11,2,1.4,[2.5,6,9.6,13.2],1.5,sh)},lv,rg,(1,));rf(b,R(-33.1,X0,-2.5,Y1),18,18.6,'roof_pale')
    q=R(X1,49.6,-4.4,Y1);shell(b,q,0,16.4,m,{0:rows(.5,13.1,4,2.0,[1.6,5.62,9.22,12.82],1.9,W3),2:rows(.5,13.1,4,1.9,[1.9,5.9,9.5,13.1],1.3,sh)},lv,rg,(3,));rf(b,q,15.7,16.4,'roof_pale')
    with edge(b,(49.6,-4.4),(49.6,Y1)):
        jg(b,0,14.4,0,16.4,2.9,1.8)
        for z in(5.2,8.8,12.4):b.box(3.2,6.2,-.9,0,z,z+1.5,m,'n');b.box(8.4,11.4,-.9,0,z+1.0,z+2.5,m,'n')
    b.box(42,44.4,2,5,15.7,18.2,'acbox','b')
def fins(b,x0,x1,z0,z1,n,dep,m,rg,lv):
    """deep full-height blades with dark glazing and thin red-brown panels between them (west front of 三教)"""
    k=(x1-x0)/n
    with b.at(0,dep,0):
        ops=[]
        for i in range(n):
            a=x0+k*i+.3
            for z in(z0+.9,z0+5.2,z0+9.5):ops.append((a+.35,a+k-.95,z,z+3.0,sty(cv=2,rh=(.7,),rev=.12)))
        wl(b,x0,x1,z0,z1,m,ops,lv,rg)
        if lv>0:
            for i in range(n):b.box(x0+k*i+.3,x0+k*i+.6,-.12,0,z0,z1,'zt_brickd','nb')
    for i in range(1,n):b.box(x0+k*i-.26,x0+k*i+.26,0,dep,z0,z1,m,'nbt')
def sanjiao12(s): # sections 1 and 2: three tall storeys round a court open to the east; motto on the west end wall
    b,lv,rg=s.b,s.lv,s.rng;m='zt_render';T=15.6;X0,X1=-28.5,30.7;S0,S1,N0,N1,XC=-26,-7.8,4.7,19.3,-18.2;ym=-10.0;dep=1.25
    Z=(2.0,6.3,10.6);ws=sty(cv=3,rh=(.72,),rev=.2,half=.3)
    # west front to the plaza, running north -> south: blank end, frame of nine deep bays, motto wall (photos 2015 and 2023)
    with edge(b,(X0,N1),(X0,S0)):
        L=N1-S0;xa,xm=5.2,L-7.8;pj=.75;wl(b,xm,L,0,T-.55,m,(),lv,rg);wl(b,0,xa,0,T-.55,m,(),lv,rg);jg(b,xm,L,0,T-.55,2.6,1.62);jg(b,0,xa,0,T-.55,2.6,1.62)
        for u,v in((0,xa),(xm,L)):b.face([(u,0,T-.55),(v,0,T-.55),(v,.25,T-.55),(u,.25,T-.55)],'zt_render_d');b.face([(u,.25,T-.55),(v,.25,T-.55),(v,.25,T),(u,.25,T)],m)
        for u in(0,L-.05):b.box(u,u+.05,0,.25,T-.55,T,m,'nb')
        for i,(c,zt) in enumerate((('严谨勤奋',13.2),('求实创新',11.7))):vtext(b,c,L-2.7-i*2.5,zt,1.3,'zt_ink',XK,1.42,0,.12,True)
        n=9;pw=.62;k=(xm-xa-pw)/n;zc=13.75;sp='zt_spand';wo=sty(fr='zt_frb',cv=(.33,.66),rh=(.62,),rev=.1,half=.35,cm='zt_curt',bar=.06)
        b.box(xa,xm,-pj,.36,zc,T,m,'n');[jv(b,xa+k*i+pw/2,zc,T,y=-pj-.012) for i in range(1,n)]
        O=[(xa+pw+k*i+.42,xa+k*(i+1)-.06,z,z+h,wo) for i in range(n) for z,h in((2.0,2.5),(6.3,2.55),(10.55,2.6))]
        with b.at(0,.35,0):
            wl(b,xa,xm,0,zc,m,O,lv,rg)
            for i in range(n):
                u,v=xa+pw+k*i+.42,xa+k*(i+1)-.06
                for z0,z1 in((.35,2.0),(4.5,6.3),(8.85,10.55),(13.15,zc)):
                    b.box(u,v,-.03,0,z0,z1,sp,'n')
                    for t in range(14 if lv>1 else 0):x=u+(v-u)*(t+.5)/14;b.box(x-.035,x+.035,-.06,-.03,z0,z1,sp,'nbt')
        for i in range(n+1):
            x=xa+k*i;b.box(x,x+pw,-pj,.35,0,zc,m,'nbt')
            for z in(1.6,3.2,4.8,6.4,8.0,9.6,11.2,12.8):jh(b,x,x+pw,z,y=-pj-.012)
        # porch: rough tile walls, three pairs of doors, long canopy, four steps
        c0,c1=xa+k*3-.3,xa+k*8+1.0;z0=.6;ye=2.9;b.box(c0-.9,c1+.9,-ye-1.9,-pj-.01,3.75,4.75,'zt_conc_w','n');b.box(c0,c1,-ye,-pj-.01,3.7,3.76,'zt_conc_w','n')
        b.box(c0-.5,c1+1.6,-ye-1.2,0,0,z0,'granite','nb')
        for i in range(3 if lv>=0 else 0):b.box(c0+2.3,c1+.4,-ye-1.2-.34*(3-i),-ye-1.2,i*.15,(i+1)*.15,'granite','nb')
        with b.at(0,-ye,0):
            wd=c1-c0;d0,d1=c0+3.6,c1-3.0;dw=(d1-d0)/3;D=[(d0+dw*i+.28,d0+dw*(i+1)-.28,z0+.02,3.45,sty(cv=(.25,.5,.75),rh=(.76,),rev=.35,g=(('glass',1),))) for i in range(3)]
            wl(b,c0,d0,z0,3.75,'zt_plinth',(),lv,rg);wl(b,d1,c1,z0,3.75,'zt_plinth',(),lv,rg);wl(b,d0,d1,z0,3.75,'zt_conc_g',D,lv,rg)
            for u,v in((c0,d0),(d1,c1)):
                nx=round((v-u)/.42)
                for i in range(nx if lv>1 else 0):
                    for j in range(7):
                        x=u+(v-u)*i/nx;z=z0+.45*j+(.2 if i%2 else 0);t=.03+.05*((i*7+j*3)%4)/3
                        b.box(x+.02,x+(v-u)/nx-.02,-t,0,z+.02,min(z+.43,3.74),'zt_conc_g' if (i+j)%3 else 'zt_plinth','n')
            for x in(c0+1.9,c1-1.4):b.box(x-.55,x+.55,-.14,0,2.0,2.7,'zt_wood','n');text(b,'第三教学楼',x,-.14,2.35,.2,'zt_ink',XK) if lv>0 else None
            if lv>0:b.box(d0+.3,d1-.3,.26,.28,1.55,1.67,'zt_purple','n')
        for e,r in((c0,-90),(c1,90)):
            with b.at(e,0,0,r):wl(b,-ye if r>0 else pj,(-pj if r>0 else ye),z0,3.75,'zt_plinth',(),lv,rg)
        rail(b,[(c1-1.2,-ye-1.2,z0),(c1-1.2,-ye-2.2,0)],.95,'steel',2)
    def south(x0,x1,n,zz=Z,cs=.9,rec=.5,flip=0): # windows sit behind a frame of corner strip and parapet
        b.face([(x0,0,0),(x0+cs,0,0),(x0+cs,0,T),(x0,0,T)],m);b.face([(x1-cs,0,0),(x1,0,0),(x1,0,T),(x1-cs,0,T)],m);b.face([(x0+cs,0,13.9),(x1-cs,0,13.9),(x1-cs,0,T),(x0+cs,0,T)],m)
        b.face([(x0+cs,0,0),(x0+cs,rec,0),(x0+cs,rec,13.9),(x0+cs,0,13.9)],m);b.face([(x1-cs,0,13.9),(x1-cs,rec,13.9),(x1-cs,rec,0),(x1-cs,0,0)],m);b.face([(x0+cs,0,13.9),(x0+cs,rec,13.9),(x1-cs,rec,13.9),(x1-cs,0,13.9)],m)
        with b.at(0,rec,0):
            wl(b,x0+cs,x1-cs,0,13.9,m,rows(x0+cs+.05,x1-cs-.05,n,2.65,zz,2.15,ws),lv,rg);k=(x1-x0-2*cs-.1)/n
            for z in(1.0,5.2,9.5):jh(b,x0+cs,x1-cs,z)
            for i in range(1,n):
                for z in(.0,4.2,8.5):jv(b,x0+cs+.05+k*i,z+.05,z+2.0)
            if lv>0:
                for z in(5.0,9.3):b.box(x0+cs,x1-cs,-.12,0,z-.55,z+.85,m,'nwe')
    with edge(b,(X0,S0),(X1,S0)):south(0,X1-X0,17);jg(b,.9,X1-X0-.9,13.9,T,3.4,0)
    with edge(b,(X1,N1),(X0,N1)):south(0,X1-X0,16)
    ce=rows(.6,48.3,14,2.5,Z,2.1,ws)
    with edge(b,(X1,S1),(XC,S1)):wl(b,0,X1-XC,0,T,m,ce,lv,rg)
    with edge(b,(XC,N0),(X1,N0)):wl(b,0,X1-XC,0,T,m,ce,lv,rg)
    with edge(b,(XC,S1),(XC,N0)):wl(b,0,N0-S1,0,T,m,rows(.6,N0-S1-.6,3,2.6,Z,2.1,ws),lv,rg)
    for y0,y1 in((S0,S1),(N0,N1)): # blind east ends with stacked concrete boxes (photo between 三教 and 六教)
        with edge(b,(X1,y0),(X1,y1)):
            L=y1-y0;wl(b,0,L,0,T,m,[(L/2-1.1,L/2+1.1,1.0,3.4,sty(cv=2,rh=(.8,),rev=.3))] ,lv,rg);jg(b,0,L/2-1.2,0,T,2.8,1.62);jg(b,L/2+1.2,L,0,T,2.8,1.62)
            for i,z in enumerate((5.1,8.3,11.5)):b.box(L/2-3.4,L/2-.2,-1.0,0,z,z+1.9,m,'n');b.box(L/2+.4,L/2+3.2,-1.6,0,z+1.0,z+2.9,m,'n')
            st(b,L/2-1.6,L/2+1.6,-.9,1.0);b.box(L/2-1.6,L/2+1.6,-.9,0,0,1.0,'granite','nb')
    P=[(X0,S0),(X1,S0),(X1,S1),(XC,S1),(XC,N0),(X1,N0),(X1,N1),(X0,N1)];b.fill([(*p,14.5) for p in P],'roof_pale');b.sweep(P,[(-.3,T),(.04,T),(.04,T+.09),(-.32,T+.1),(-.32,14.5)],'conc',True)
    for x,w in((-23.5,5),(-1.5,9),(21,9.5)): # pale blue lights over the lecture rooms of section 2
        b.box(x,x+w,12.4 if x<0 else 9,18.6,14.5,15.5,'zt_alu','b');b.box(x+.3,x+w-.3,12.7 if x<0 else 9.3,18.3,15.5,15.62,'skylight','b')
    s.clutter(R(-27,-20,-22,15),14.5,9)
    if lv>0:
        for i in range(6):
            for j in range(3):b.box(13+i*2.6,14.9+i*2.6,-21+j*3.2,-18.7+j*3.2,14.5,16.3,'acbox','b');b.lathe([(.62,16.32),(0,16.32)],'grille',8,13.95+i*2.6,-19.85+j*3.2)
# ================================================================== 四教 (真维斯楼)
def si_top(b,q,z0,z1,o,m,rm='roof_mid'):
    """projecting parapet or storey box: outline q grown by o"""
    g=lambda t:[(x+(t if x>cx else -t),y+(t if y>cy else -t)) for x,y in q];cx=sum(p[0] for p in q)/len(q);cy=sum(p[1] for p in q)/len(q)
    Q=g(o);b.sweep(q,[(0,z0),(o,z0)],m,True);b.sweep(Q,[(0,z0),(0,z1)],m,True);rf(b,Q,z1-.75,z1,rm);return Q
W4=sty(cv=4,rh=(.7,),rev=.24,half=.2,g=(('zt_gl1',4),('glass',3),('zt_gl2',2)));W4n=sty(cv=1,rh=(.7,),rev=.24,g=W4['g']);W4t=sty(cv=2,rh=(.62,),rev=.2,g=W4['g'])
def sijiao(s):
    b,lv,rg=s.b,s.lv,s.rng;m='zt_conc';br='zt_brk5';Fz=(4.75,8.35,11.95);H=1.95
    # west bar: four storeys, ribbon of big windows between slim piers
    q=R(-31.3,17.5,-3.2,14);A=rows(.4,36.7,9,3.35,(1.5,)+Fz,H,W4);nn=rows(.4,48.4,12,3.35,(1.5,)+Fz,H,W4)
    with edge(b,(-31.3,-3.2),(5.8,-3.2)):
        wl(b,0,37.1,0,15.2,m,A,lv,rg)
        for z in(3.95,4.45,7.55,8.05,11.15,11.65):jh(b,0,37.1,z) if z in(4.45,8.05,11.65) else None
        for i in range(10):b.box(.4+i*4.033-.18,.4+i*4.033+.18,-.12,0,.5,14.6,m,'nbt') if lv>=0 else None
        for i in range(9):
            for z in Fz:
                if rg.random()<.3:acu(b,.4+4.033*(i+.5)+rg.uniform(-1,1),z-.8)
    with edge(b,(17.5,14),(-31.3,14)):
        wl(b,0,48.8,0,15.2,m,nn,lv,rg)
        for i in range(13):b.box(.4+i*4-.18,.4+i*4+.18,-.12,0,.5,14.6,m,'nbt') if lv>=0 else None
    with edge(b,(-31.3,14),(-31.3,-3.2)):wl(b,0,17.2,0,15.2,m,[(7.2,9.6,.5,3.2,sty(cv=2,rh=(.75,)))]+rows(7,9.8,1,1.6,Fz,1.6,W4t),lv,rg);jg(b,0,6.8,0,15.2,2.3,1.8);jg(b,10,17.2,0,15.2,2.4,1.8)
    with edge(b,(17.5,3.3),(17.5,14)): # blind east end with a ladder of small stair windows
        wl(b,0,10.7,0,15.2,m,[(1.0,1.9,z,z+.75,sty(cv=1,rh=(),rev=.18)) for z in(1.3,2.9,4.9,6.5,8.5,10.1,12.1)],lv,rg);jg(b,2.3,10.7,0,15.2,2.8,1.8);b.tube((.35,-.1,.2),(.35,-.1,15),.06,'zt_conc_g',6) if lv>0 else None
    Q=si_top(b,q,14.75,16.3,.45,m);jj=3.4
    # tower: brick corner piers, narrow-wide-wide-narrow windows, fifth storey as an overhanging box
    X0,X1,Y0,Y1=5.8,23.5,-12.6,3.3;L=Y1-Y0;pz=1.35
    def bay(L,wn=1.55):
        ww=(L-2*pz-2*wn-3*.42)/2;x=pz;O=[]
        for w,S in((wn,W4n),(ww,W4),(ww,W4),(wn,W4n)):O.append((x,x+w,S));x+=w+.42
        return O
    B4=bay(L)
    with edge(b,(X1,Y0),(X1,Y1)):
        wl(b,0,L,0,3.75,br,[(a,c,1.45,3.1,dict(S,rh=())) for a,c,S in B4],lv,rg)
        for a,c in((0,pz),(L-pz,L)):wl(b,a,c,3.75,15.2,br,(),lv,rg)
        with b.at(0,.12,0):wl(b,pz,L-pz,3.75,15.2,m,[(a,c,z,z+H,S) for z in Fz for a,c,S in B4],lv,rg)
        jam(b,(pz,L-pz,3.75,15.2),.12,m)
        for z in Fz:
            b.box(pz,L-pz,-.04,.12,z-1.0,z-.02,m,'n' if lv>=0 else 'nbt');jv(b,L/2,z-1,z-.05,y=-.055)
        for i,(a,c,S) in enumerate(B4):
            if i in(0,1,2,3):acu(b,(a+c)/2-(.9 if S is W4 else 0),Fz[2]-.8,-.04)
        acu(b,B4[1][1]-.7,Fz[2]-.8,-.04)
        with b.at(0,-.95,0):
            wl(b,-.95,L+.95,15.2,20.2,m,rows(1.6,L-1.6,6,1.25,(16.55,),2.0,W4t),lv,rg);jv(b,L*.33,15.25,20.1);jv(b,L*.67,15.25,20.1)
    with edge(b,(X0,Y0),(X1,Y0)): # south side above the porch block
        L2=X1-X0;wl(b,0,L2,0,15.2,m,(),lv,rg);b.box(L2-pz,L2+.004,-.03,.0,0,15.2,br,'nbt');jg(b,11.5,L2-pz,0,15.2,2.6,1.8)
        with b.at(0,-.95,0):wl(b,-.95,L2+.95,15.2,20.2,m,rows(5,14,3,1.25,(16.55,),2.0,W4t),lv,rg)
    with edge(b,(X1,Y1),(X0,Y1)):
        L2=X1-X0;wl(b,0,6,0,15.2,m,(),lv,rg);wl(b,6,L2,15.2,15.21,m,(),-1,rg);b.box(-.004,pz,-.03,0,0,15.2,br,'nbt')
        with b.at(0,-.95,0):wl(b,-.95,L2+.95,15.2,20.2,m,rows(1.5,L2-1.5,4,1.25,(16.55,),2.0,W4t),lv,rg)
    with edge(b,(X0,Y1),(X0,Y0)):
        wl(b,0,L,0,15.2,m,(),lv,rg)
        with b.at(0,-.95,0):wl(b,-.95,L+.95,15.2,20.2,m,rows(1.5,L-1.5,4,1.25,(16.55,),2.0,W4t),lv,rg)
    o=.95;b.sweep(R(X0,X1,Y0,Y1),[(0,15.2),(o,15.2)],m,True);T_=R(X0-o,X1+o,Y0-o,Y1+o);rf(b,T_,19.3,20.2,'roof_mid')
    s.head(9,15,-6,-1,19.3,2.4,m);s.clutter(R(9,22,-11,2),19.3,5)
    if lv>0:
        for x,y in((19.5,-7),(19.5,-10),(19.6,-3.6)):b.cyl(.06,19.3,20.6,'steel',x,y,6);b.lathe([(0,20.55),(.5,20.7),(.85,21.05),(.5,20.74),(0,20.6)],'zt_white',12,x,y)
    # porch block: four storeys, open ground-floor corner, gold 真维斯楼 on the brick pier
    x0,x1,y0,y1=6.6,17.6,-19.4,Y0;zt=15.2;zc=3.85
    with edge(b,(x0,y0),(x1,y0)):
        w=x1-x0;ww=w-1.3-.5;wl(b,0,w-1.3,zc,zt,m,[(.35,.35+ww,z,z+H+.1,sty(cv=7,rh=(.72,),rev=.24,half=.2,g=W4['g'])) for z in Fz],lv,rg);wl(b,w-1.3,w,zc,zt,br,(),lv,rg)
        for z in Fz:jh(b,0,w-1.3,z-1.1);jv(b,w*.42,z-1.1,z-.05)
        for x in(1.2,3.4):acu(b,x,Fz[1]-.8)
        for x in(1.0,2.6):acu(b,x,Fz[2]-.8)
        wl(b,0,4.6,0,zc,br,(),lv,rg);b.box(w-.9,w,0,.9,.6,zc,br,'bt')
        text(b,'第四教学楼',2.2,0,2.55,.34,'zt_ink',XK);text(b,'JEANSWEST BUILDING',2.2,0,2.2,.16,'zt_ink','/System/Library/Fonts/Helvetica.ttc') if lv>0 else None
    with edge(b,(x1,y0),(x1,y1)):
        w=y1-y0;wl(b,0,1.35,zc,zt,br,(),lv,rg);wl(b,1.35,w,zc,zt,m,(),lv,rg);jg(b,1.35,w,zc,zt,1.8,1.85);wl(b,4.4,w,0,zc,br,(),lv,rg);b.tube((w-.3,-.1,.2),(w-.3,-.1,15),.06,'zt_conc_g',6) if lv>0 else None
        vtext(b,'真维斯楼',.68,8.3,.62,'gold',WB,1.35,0,.06,True)
    with edge(b,(x0,y1),(x0,y0)):wl(b,0,y1-y0,0,zt,m,(),lv,rg);jg(b,0,y1-y0,0,zt,2.3,1.85)
    # porch interior
    P=[(x0+4.6,y0),(x1,y0),(x1,y0+4.4),(x0+4.6,y0+4.4)];b.face([(*p,.6) for p in P],'granite');b.face([(*p,zc) for p in P[::-1]],'zt_white')
    with edge(b,(x0+4.6,y0+4.4),(x1,y0+4.4)):wl(b,0,x1-x0-4.6,.6,zc,br,[(1.0,4.2,.65,3.2,sty(cv=(.25,.5,.75),rh=(.8,),rev=.12,g=(('glass',1),)))],lv,rg);b.box(4.7,5.9,-.05,0,1.9,2.6,'zt_wood','n')
    with edge(b,(x0+4.6,y0+4.4),(x0+4.6,y0)):pass
    with edge(b,(x0+4.6,y0),(x0+4.6,y0+4.4)):b.face([(0,0,.6),(4.4,0,.6),(4.4,0,zc),(0,0,zc)],br)
    b.box(x0+.4,x1+1.2,y0-1.5,y1,0,.6,'granite','nb')
    for i in range(3 if lv>=0 else 0):t=.34*(3-i);b.box(x0+1.4,x1+1.2+t,y0-1.5-t,y1-.6,i*.15,(i+1)*.15,'granite','nb')
    rail(b,[(x0+.6,y0-.1,.6),(x0+.6,y0-1.4,.6),(x0-2,y0-1.4,0)])
    Q=R(x0-.5,x1+.5,y0-.5,y1);b.sweep(R(x0,x1,y0,y1),[(0,14.7),(.5,14.7)],m,True);b.sweep(Q,[(0,14.7),(0,16.4)],m,True);rf(b,Q,15.7,16.4,'roof_mid')
# ================================================================== 文南楼 (黄松益楼)
WN=sty(cv=3,rh=(.40,),rev=.32,half=.45,bar=.05,g=(('glass',5),('zt_gl1',4),('zt_gl2',1)))
def wennan(s):
    b,lv,rg=s.b,s.lv,s.rng;m='zt_conc';br='zt_tile';Fz=(5.05,8.7,12.35);H=2.15;gz=3.95
    def ribs(L,n,z1=15.0,ac=.25,ground=None): # precast front: ribs run through, panels between the windows
        k=L/n;wl(b,0,L,gz,z1,m,rows(0,L,n,k-.38,Fz,H,WN),lv,rg)
        if lv>=0:
            for i in range(n+1):x=min(max(k*i,.13),L-.13);b.box(x-.13,x+.13,-.13,0,gz,z1,m,'nt')
        for i in range(n if lv>0 else 0):
            for z in(gz,7.2,10.85):jh(b,k*i+.13,k*(i+1)-.13,z+.95 if z>gz else z+.02);jv(b,k*i+.16,z+.02,z+1.0);jv(b,k*(i+1)-.16,z+.02,z+1.0)
            for z in Fz:
                if rg.random()<ac:acu(b,k*(i+.5),z-.78,-.02)
        wl(b,0,L,0,gz,br,ground if ground is not None else rows(.2,L-.2,max(1,round(L/3.8)),2.2,(1.35,),1.8,sty(cv=3,rh=(.6,),rev=.2)),lv,rg);b.box(0,L,-.16,0,gz-.12,gz+.02,m,'n')
        b.box(0,L,-.2,0,z1,16.6,m,'n')
        for i in range(1,n):jv(b,k*i,z1,16.6,y=-.212)
        jh(b,0,L,15.8,y=-.214)
    q=[(-46,-7.5),(-46,7.4)]
    with edge(b,(-46,-7.5),(3.5,-7.5)):ribs(49.5,26,ac=.45)
    with edge(b,(1.8,7.4),(-46,7.4)):ribs(47.8,25,ac=.1)
    with edge(b,(-46,7.4),(-46,-7.5)):wl(b,0,14.9,0,16.6,m,rows(6,9,1,1.5,Fz,1.6,WN),lv,rg);jg(b,0,5.8,0,16.6,1.95,1.85);jg(b,9.2,14.9,0,16.6,1.9,1.85)
    # east block, main front to 学堂路
    X=18.6;ya,yb=-9.2,2.2;L=yb-ya
    with edge(b,(X,ya),(X,yb)):
        ribs(L,6,ac=.45,ground=[(4.2,8.3,.45,3.55,None)])
        if lv>=0:
            b.face([(4.2,0,3.55),(4.2,1.6,3.55),(8.3,1.6,3.55),(8.3,0,3.55)],'zt_white');b.face([(4.2,0,.45),(4.2,1.6,.45),(4.2,1.6,3.55),(4.2,0,3.55)],br);b.face([(8.3,0,3.55),(8.3,1.6,3.55),(8.3,1.6,.45),(8.3,0,.45)],br);b.face([(4.2,0,.45),(8.3,0,.45),(8.3,1.6,.45),(4.2,1.6,.45)],'granite')
        with b.at(0,1.6 if lv>=0 else -.03,0):pn(b,4.2,8.3,.45,3.55,0,sty(cv=(.25,.5,.75),rh=(.8,),g=(('glass',1),)),lv,rg)
        b.box(-.4,L+3,-1.5,0,0,.3,'granite','nb');b.box(-.1,L+2.4,-1.1,0,.3,.45,'granite','nb')
        if lv>0:
            text(b,'黄松益楼',2.3,0,3.2,.27,'zt_ink',XK);text(b,'Huang Song Yik Building',2.3,0,2.95,.15,'zt_ink','/System/Library/Fonts/Helvetica.ttc')
            b.box(1.3,2.0,-.04,0,1.9,2.4,'zt_brown','n');b.box(2.05,2.75,-.04,0,1.9,2.4,'gold','n');b.box(2.8,3.9,-.04,0,1.85,2.45,'zt_brown','n');b.box(.25,.6,-.04,0,2.1,3.0,'ink','n');b.box(9.2,10.2,-.04,0,1.9,2.55,'gold','n')
    # stair tower: chamfered brick pier, blank concrete, brick edge, overhanging head with three small windows
    x1=X+1.5;y1=yb;y2=yb+5.6;zt=20.4;zb=16.3
    P=[(X,y1),(X+.55,y1),(x1,y1+.75),(x1,y1+1.55),(x1-.12,y1+1.55),(x1-.12,y1+4.1),(x1,y1+4.1),(x1,y2),(X-3.5,y2)]
    for i,(p,r,LL) in enumerate(edges(P)[:-1]):
        with edge(b,p,r):wl(b,0,LL,0,zb,m if i==4 else br,(),lv,rg);jg(b,0,LL,0,zb,1.3,2.0) if i==4 else None
    p,r=P[1],P[2]
    with edge(b,p,r):vtext(b,'黄松益楼',math.dist(p,r)/2,4.6,.52,'gold',XK,1.25,0,.05,True)
    q=R(X-7,x1+.75,y1-.65,y2+.3);b.face([(q[0][0],q[0][1],zb),(q[3][0],q[3][1],zb),(q[2][0],q[2][1],zb),(q[1][0],q[1][1],zb)],m);shell(b,q,zb,zt,m,{1:[(2.2+i*.95,2.75+i*.95,17.6,18.75,sty(cv=1,rh=(),rev=.2)) for i in range(3)]},lv,rg);rf(b,q,zt-.7,zt)
    with edge(b,q[1],q[2]):jg(b,0,q[2][1]-q[1][1],zb,zt,2.0,1.35)
    # rest of the east block
    zz=16.6
    with edge(b,(3.5,-10.1),(12.5,-10.1)):wl(b,0,9,0,zz,m,rows(.5,8.5,3,1.5,(1.4,)+Fz,1.9,WN),lv,rg);jg(b,0,9,14.6,zz,1.9,0)
    with edge(b,(3.5,-7.5),(3.5,-10.1)):wl(b,0,2.6,0,zz,m,(),lv,rg)
    with edge(b,(12.5,-10.1),(12.5,ya)):wl(b,0,.9,0,zz,m,(),lv,rg)
    with edge(b,(12.5,ya),(X,ya)):wl(b,0,X-12.5,0,zz,m,rows(.6,5.4,2,1.5,Fz,1.9,WN),lv,rg);b.box(0,X-12.5,-.03,0,0,gz,br,'nbt')
    with edge(b,(X-3.5,y2),(X-3.5,13.9)):wl(b,0,13.9-y2,gz,zz,m,[(1.2,2.9,z,z+1.6,WN) for z in Fz],lv,rg);wl(b,0,13.9-y2,0,gz,br,[(1.0,2.5,1.6,3.1,sty(cv=2,rh=()))],lv,rg);jg(b,0,13.9-y2,14.2,zz,2,1.2)
    with edge(b,(X-3.5,13.9),(1.8,13.9)):wl(b,0,X-5.3,gz,zz,m,rows(.5,X-5.8,4,2.0,Fz,1.9,WN),lv,rg);wl(b,0,X-5.3,0,gz,br,rows(.5,X-5.8,4,2.0,(1.4,),1.7,WN),lv,rg)
    with edge(b,(1.8,13.9),(1.8,7.4)):wl(b,0,6.5,0,zz,m,(),lv,rg)
    Q=[(-46,-7.5),(3.5,-7.5),(3.5,-10.1),(12.5,-10.1),(12.5,ya),(X,ya),(X,y1),(X-3.5,y1+.1),(X-3.5,13.9),(1.8,13.9),(1.8,7.4),(-46,7.4)];rf(b,Q,15.7,zz,'roof_mid')
    s.clutter(R(-44,0,-6,6),15.7,8);b.box(-30,-22,1,6,15.7,17.2,'zt_brown','b')
    for x in(-31,-21.5):b.cyl(.5,15.7,17.6,'zt_white',x,1,10)
    b.box(-44.5,-24,-13.5,-9.6,0,3.0,'zt_conc_w','b');plate(b,[(-44.8,-13.8,3.08),(-23.8,-13.8,3.08),(-23.8,-9.4,3.3),(-44.8,-9.4,3.3)],0,'zt_white',2.98);b.box(-23.8,-3,-13.2,-9.8,0,2.9,'zt_conc_w','b');plate(b,[(-23.8,-13.5,2.97),(-2.8,-13.5,2.97),(-2.8,-9.6,3.25),(-23.8,-9.6,3.25)],0,'zt_green',2.88)
# ================================================================== 文北楼 (松山金炯珠楼)
def wenbei(s):
    b,lv,rg=s.b,s.lv,s.rng;br='zt_tile';wh='zt_white';F0=2.4;h=3.4;top=23.4;S=sty(cv=2,rh=(.42,),rev=.2,sill=None,half=.3);X0,X1,Y0,Y1=-.7,19.5,-19.6,-2.5;L=Y1-Y0;Fl=[F0+h*i for i in range(6)]
    def corners(L):
        for a in(0,L-.55):b.box(a,a+.55,-.05,0,0,top+.02,wh,'nbt')
        if lv>0:
            for a in(.75,L-.75):b.tube((a,-.1,1),(a,-.1,top-.8),.055,wh,6);b.box(a-.16,a+.16,-.22,0,top-.8,top-.5,wh,'n')
    # east front: one bay of three windows, balcony under a round Dutch gable on top
    with edge(b,(X1,Y0),(X1,Y1)):
        c=(11.1,13.1,15.1);w=.66;ops=[(x-w,x+w,Fl[k]+.85,Fl[k]+2.75,S) for k in(1,2,3,4) for x in c]+[(x-w,x+w,Fl[5]+.1,Fl[5]+2.35,S) for x in(c[0],c[2])]
        wl(b,0,L,0,top,br,ops,lv,rg);corners(L);a,e=9.3,16.6
        for k in(2,3,4):
            for x in c:b.box(x-w-.05,x+w+.05,-.05,0,Fl[k]+2.75,Fl[k]+2.9,'zt_conc','n')
        for x,k in((c[0]-.7,2),(c[2]+.4,2),(c[0]-.6,3),(c[2]-.1,3),(c[0]-.3,4),(c[2]-.1,4),(c[1],5)):acu(b,x,Fl[k]+(.05 if k<5 else 2.0))
        # stone surround of the porch, white panel round the first-floor windows
        for x0,x1,z0,z1 in((a,a+.75,F0-.2,Fl[2]-.05),(e-.75,e,F0-.2,Fl[2]-.05),(a+.75,e-.75,Fl[2]-.75,Fl[2]-.05)):b.box(x0,x1,-.14,0,z0,z1,'zt_stone','n')
        for z in(3.6,5.0,6.4,7.8):jh(b,a,a+.75,z,y=-.152);jh(b,e-.75,e,z,y=-.152)
        for i in range(1,5):jv(b,a+.75+(e-a-1.5)*i/5,Fl[2]-.75,Fl[2]-.05,y=-.152)
        for x0,x1,z0,z1 in((a+.75,c[0]-w,5.75,8.45),(c[0]+w,c[1]-w,5.75,8.45),(c[1]+w,c[2]-w,5.75,8.45),(c[2]+w,e-.75,5.75,8.45),(c[0]-w,c[2]+w,Fl[1]+2.75,8.45),(c[0]-w,c[2]+w,5.75,Fl[1]+.85)):b.box(x0,x1,-.1,0,z0,z1,wh,'n')
        # door, canopy on brackets
        with b.at(0,-.1,0):pn(b,a+.95,e-.95,F0+.02,5.1,0,sty(cv=(.17,.33,.5,.67,.83),rh=(.72,),g=(('glass',1),)),lv,rg)
        b.box(a+.75,a+.95,-.1,0,F0,5.75,wh,'nb');b.box(e-.95,e-.75,-.1,0,F0,5.75,wh,'nb');b.box(a+.95,e-.95,-.1,0,5.1,5.75,wh,'n')
        plate(b,[(a+.3,-1.9,5.55),(e-.3,-1.9,5.55),(e-.3,-.05,6.0),(a+.3,-.05,6.0)],.08,'zt_brown')
        for i in range(6 if lv>0 else 0):x=a+.4+(e-a-.8)*i/5;b.tube((x,-1.9,5.45),(x,-.1,5.9),.05,wh,5);b.tube((x,-1.7,5.45),(x,-.12,4.9),.04,wh,5)
        if lv>=0:
            z=Fl[5]-.55;b.box(a+.2,e-.2,-1.35,0,z,z+.35,wh,'n');b.box(a+.2,a+1.5,-1.35,-1.2,z+.35,z+1.35,wh,'b');b.box(e-1.5,e-.2,-1.35,-1.2,z+.35,z+1.35,wh,'b')
            for y in(a+.2,e-.32):b.box(y,y+.12,-1.2,0,z+.35,z+1.35,wh,'nb')
            if lv>0:
                for i in range(23):x=a+1.55+(e-a-3.1)*i/22;b.box(x-.012,x+.012,-1.29,-1.265,z+.38,z+1.25,'iron','bt')
                b.box(a+1.5,e-1.5,-1.3,-1.25,z+1.25,z+1.3,'iron','')
            n=14;cx=(a+e)/2;rr=2.9;zs=Fl[5]+1.7
            ar=[(cx+rr*math.cos(math.pi*i/n),zs+2.05*math.sin(math.pi*i/n)) for i in range(n+1)];gz=top+.75
            O=[(e,zs),(e,gz),(a,gz),(a,zs)]
            for (p,q),(u,v) in [((ar[i],ar[i+1]),((e if i<n/2 else a),0)) for i in range(n)]:pass
            poly=[(e-.1,zs),(e-.1,gz-.75),(e-.6,gz),(a+.6,gz),(a+.1,gz-.75),(a+.1,zs)]+ar[::-1]
            b.xz(poly,-.22,.3,'zt_stone')
            wp=[(c[0]+w,Fl[5]+.1),(c[2]-w,Fl[5]+.1),(c[2]-w,Fl[5]+2.35),(c[2]+w,Fl[5]+2.35),(c[2]+w,Fl[5]+.1)]
            for x0,x1,z0,z1 in((cx-rr,c[0]-w,Fl[5]-.2,zs),(c[0]+w,c[2]-w,Fl[5]-.2,Fl[5]+2.35),(c[2]+w,cx+rr,Fl[5]-.2,zs)):b.box(x0,x1,-.08,0,z0,z1,wh,'nb')
            b.fill([(x,-.085,z) for x,z in ar],wh,[[(x,-.085,z) for x,z in rect(c[0]-w,c[0]+w,zs+.001,Fl[5]+2.35)],[(x,-.085,z) for x,z in rect(c[2]-w,c[2]+w,zs+.001,Fl[5]+2.35)]]) if 0 else b.xz([(cx-rr,zs)]+[(c[0]-w,zs),(c[0]-w,Fl[5]+2.35),(c[0]+w,Fl[5]+2.35),(c[0]+w,zs),(c[2]-w,zs),(c[2]-w,Fl[5]+2.35),(c[2]+w,Fl[5]+2.35),(c[2]+w,zs)]+ar[:-1],-.08,-.001,wh)
        vtext(b,'松山金炯珠楼',8.55,7.75,.5,'gold',LB,1.18,0,.05,True);b.box(3.1,3.7,-.05,0,3.4,4.9,'zt_brown','n');vtext(b,'文北楼',3.4,4.8,.36,'zt_conc',LB,1.15,-.05,.03)
        for i in range(3 if lv>0 else 0):b.box(5.4+i*1.15,6.45+i*1.15,-.05,0,3.7,4.35,'zt_brown','n')
        # terrace, brown slab walls, five steps from the south
        t=3.4;b.box(4.9,17.0,-t,0,0,F0,'zt_stone','nb');b.box(8.9,17.0,-t,-t+.2,F0,F0+.15,'zt_stone','b')
        n=9
        for i in range(8 if lv>=0 else 2):k=8 if lv>=0 else 2;b.box(4.9-1.6*0-(i+1)*.34 if lv>=0 else 3,4.9,-t+.25,-.3,0,F0*(k-i-1)/k+.02 if i<k-1 else .02,'granite','b') if i<k-1 else None
        q=[(1.9,0),(17.0,0),(17.0,F0+.95),(8.7,F0+.95),(4.9,1.75),(1.9,1.75)];b.xz(q,-t-.25,-t,'zt_stone')
        if lv>0:
            for x0,x1 in((9.2,12.2),(13.2,16.4)):
                for z in(1.35+.1,3.0):jh(b,x0,x1,z,y=-t-.262)
                for x in(x0,x1):jv(b,x,1.45,3.0,y=-t-.262)
            b.box(8.9,16.9,-t-.28,-t-.25,.75,1.1,'pipe','n')
        b.box(-1.2,1.9,-t-.25,-t+.05,0,1.1,'zt_stone','b')
        for i in range(5 if lv>=0 else 1):b.box(2.6+i*.28,18.5,-t-.25-(5-i)*.34,-t-.25,i*.13,(i+1)*.13,'granite','nb')
    # west front: blank brick, one narrow bay with white surround
    with edge(b,(X0,Y1),(X0,Y0)):
        x=9.4;wl(b,0,L,0,top,br,[(x-.65,x+.65,z+.85,z+2.7,S) for z in Fl],lv,rg);corners(L);b.box(x-1.5,x-.65,-.08,0,F0,top,wh,'nb');b.box(x+.65,x+1.5,-.08,0,F0,top,wh,'nb')
        for i in range(6):b.box(x-.65,x+.65,-.08,0,Fl[i]+2.7 if i>=0 else 0,(Fl[i+1]+.85) if i<5 else top,wh,'n')
        b.box(x-1.7,x+1.7,-.2,.3,top-.9,top+.7,'zt_stone','');b.box(0,L,-.06,0,0,F0,wh,'nb');acu(b,x+.4,Fl[5]+.1)
    with edge(b,(X0,Y0),(X1,Y0)): # south
        k=X1-X0;wl(b,0,k,0,top,br,rows(1,k-1,6,1.9,Fl,1.9,sty(cv=3,rh=(.42,),rev=.2,half=.3)),lv,rg);corners(k)
        for z in Fl:b.box(.6,k-.6,-.06,0,z-.25,z+.05,wh,'n')
    with edge(b,(X1,Y1),(X0,Y1)): # north: white gallery front
        k=X1-X0;wl(b,0,k,0,top,wh,rows(1,k-1,6,1.9,Fl,1.9,sty(cv=3,rh=(.42,),rev=.2)),lv,rg)
        for i in range(7):b.box(max(0,1+(k-2)*i/6-.2),1+(k-2)*i/6+.2,-.3,0,0,top,wh,'nbt')
    q=R(X0,X1,Y0,Y1);rf(b,q,22.5,top,'roof_mid','zt_conc');s.clutter(R(X0+2,X1-2,Y0+3,Y1-2),22.5,8)
    if lv>0:
        for x,y in((X1-1,Y0+6),(X1-1,Y0+7.5),(X0+1,Y0+5),(X0+1,Y0+6)):b.cyl(.07,22.5,24.6,'steel',x,y,6);b.box(x-.18,x+.18,y-.1,y+.1,24.0,25.4,'zt_white','')
    # stacked concrete escape stair at the north-west corner
    x0,x1,y0,y1=-4.2,-.7,-2.4,2.6;c='zt_stone'
    for i,z in enumerate(Fl[1:] if lv>=0 else Fl[1::2]):
        b.box(x0,x1+3,y0,y0+1.7,z-.25,z,'zt_conc','');b.box(x0,x1,y0-.12,y0,z-.3,z+1.0,'zt_conc','');b.box(x0-.12,x0,y0-.12,y1,z-.3,z+1.0,'zt_conc','');b.box(x0,x1+3,y1-1.5,y1,z-1.95,z-1.7,'zt_conc','')
        if lv>0:
            for k in range(9):b.box(x0+.05,x0+1.6,y0+1.7+k*.2,y0+1.9+k*.2,z-.45-k*.19,z-.19*k-.2,'zt_conc','')
            for k in range(9):b.box(x0+1.7,x1-.1,y0+1.7+k*.2,y0+1.9+k*.2,z-3.4+k*.19,z-3.15+k*.19,'zt_conc','')
            rail(b,[(x0-.06,y0-.06,z+1.0),(x1,y0-.06,z+1.0)],.35,'iron',1,.6,.015)
    for y in(y0,y1-.3):b.box(x1-.3,x1,y,y+.3,0,Fl[5],'zt_conc','b')
    # low north wing: brick piers, white panels, upper gallery and big outside stair to the west, brown tiled roof
    X2=.2;Yn=16.9;sw=sty(cv=2,rh=(.6,),rev=.2,half=.4)
    with edge(b,(X2,Yn),(X2,Y1)):
        k=Yn-Y1;wl(b,0,k,0,11.0,br,rows(.6,k-.6,6,2.1,(1.2,4.9),2.1,sw)+rows(.6,k-.6,6,2.1,(8.3,),1.5,sty(cv=1,rh=(),rev=.1,g=(('zt_gl2',1),('zt_curtw',1)))),lv,rg)
        for i in range(6):
            x=.6+(k-1.2)*(i+.5)/6
            for z in(7.0,9.8):b.box(x-1.05,x+1.05,-.05,0,z,z+.75,wh,'n')
        b.box(3.2,k,-2.6,0,3.85,4.1,'zt_stone','n');b.box(3.2,k,-2.72,-2.6,3.4,5.0,'zt_stone','');rail(b,[(3.2,-2.66,5.0),(k-3,-2.66,5.0)],.3,'iron',1,.5,.012)
        for x in(4,9,14):b.box(x-.18,x+.18,-2.4,-2.04,0,3.85,'zt_stone','b')
        n=20 if lv>0 else 3
        for i in range(n):b.box(3.2+6.4*i/n,3.2+6.4*(i+1)/n,-4.4,-2.75,max(0,4.1*(1-i/n)-.5) if i<n-1 else 0,4.1*(1-(i+1)/n)+.02,'zt_stone','')
        b.xz([(3.2,3.55),(9.6,-.0),(9.9,0),(9.9,.6),(3.2,5.0)],-4.55,-4.4,'zt_stone')
    with edge(b,(X1,Y1),(X1,Yn)):k=Yn-Y1;wl(b,0,k,0,11,br,rows(.6,k-.6,6,2.1,(1.2,4.9,8.2),1.9,sw),lv,rg);b.box(k-.5,k,-.05,0,0,11,wh,'nbt')
    with edge(b,(X1,Yn),(X2,Yn)):k=X1-X2;wl(b,0,k,0,11,br,rows(.6,k-.6,6,1.9,(1.2,4.9,8.2),1.9,sw),lv,rg)
    s.P.setdefault('tile_brown',[]).append(Pitch(R(X2,X1,Y1+.3,Yn),11.0,.30,'ghhh',.5));b.sweep(R(X2,X1,Y1,Yn),[(0,10.5),(.5,10.8),(.5,11.0)],wh,True)
    b.box(-12.6,-4.6,-3.2,4,0,4.38,'zt_stone','bt');rf(b,R(-12.6,-4.6,-3.2,4),3.92,4.4,'roof_mid')
# ================================================================== 泥沙实验室
WS=sty(cv=(.09,.33,.42,.58,.67,.91),rh=(),rev=.18,half=.35,cm='zt_curtw',ex=(('h',.55,0,.09),('h',.55,.33,.42),('h',.55,.58,.67),('h',.55,.91,1)))
def nisha(s):
    b,lv,rg=s.b,s.lv,s.rng;m='zt_conc_g';w='zt_conc_w';X1=23.9;Yn,Ys=71.6,61.0;top=12.0
    # north-east head: three storeys, canopy, bronze lattice door, facing 学堂路
    with edge(b,(X1,Ys),(X1,Yn)):
        L=Yn-Ys;wl(b,.55,L-.7,0,top,m,[(.75,L-.85,5.0,6.75,WS),(.75,L-.85,8.75,10.5,WS),(1.15,3.35,1.35,3.45,sty(cv=(.62,),rh=(),rev=.15,half=0,g=(('glass',1),))),(4.55,6.65,.62,3.5,None),(7.75,9.75,1.2,3.5,sty(cv=(.1,),rh=(),rev=.15,g=(('glass',1),)))],lv,rg)
        b.box(0,.55,-.28,0,0,top,w,'nbt');b.box(L-.7,L,-.28,0,0,top+.02,w,'nbt')
        with b.at(0,.0,0):
            if lv>=0:
                for f in([(4.55,0,.62),(4.55,.4,.62),(4.55,.4,3.5),(4.55,0,3.5)],[(6.65,0,3.5),(6.65,.4,3.5),(6.65,.4,.62),(6.65,0,.62)],[(4.55,0,3.5),(4.55,.4,3.5),(6.65,.4,3.5),(6.65,0,3.5)]):b.face(f,'zt_brown')
            y=.4 if lv>=0 else -.02;b.face([(4.55,y,.62),(6.65,y,.62),(6.65,y,3.5),(4.55,y,3.5)],'glass')
            if lv>0:
                for x in(4.55,5.55,6.55):b.box(x,x+.1,y-.08,y,.62,2.75,'bronze','n')
                for z in(.62,2.7,3.4):b.box(4.55,6.65,y-.08,y,z,z+.1,'bronze','n')
                for i in range(9):
                    for x0 in(4.65,5.65):
                        b.box(x0,x0+.9,y-.05,y-.01,.85+i*.21,.875+i*.21,'bronze','n')
                        if i<7:b.box(x0+.08+i*.12,x0+.105+i*.12,y-.055,y-.012,.72,2.7,'bronze','n')
                    b.box(4.65+i*.22,4.68+i*.22,y-.05,y-.01,2.8,3.4,'bronze','n')
                for x0,x1,z0,z1 in((3.55,4.15,2.0,2.45),(3.55,4.15,1.45,1.9),(6.8,7.6,2.1,2.55),(6.8,7.6,1.5,1.98)):b.box(x0,x1,-.05,0,z0,z1,'gold' if x0>5 else 'zt_brown','n')
        # wedge canopy
        a,c,d=.35,L-1.0,2.6
        F=[(a,-d,4.05),(c,-d,4.05),(c,-d,4.42),(a,-d,4.42)];b.face(F,'zt_white');b.face([(a,-d,4.42),(c,-d,4.42),(c,0,4.55),(a,0,4.55)],'zt_white');b.face([(a,0,3.72),(c,0,3.72),(c,-d,4.05),(a,-d,4.05)],'zt_white');b.face([(a,0,3.72),(a,-d,4.05),(a,-d,4.42),(a,0,4.55)],'zt_white');b.face([(c,0,4.55),(c,-d,4.42),(c,-d,4.05),(c,0,3.72)],'zt_white')
        if lv>0:
            for x in(2.2,5.2,8.2):b.push(Matrix.Translation((x,-1.4,3.88))@Matrix.Rotation(math.radians(180)-math.atan2(.33,d),4,'X'));b.lathe([(.26,0),(.24,.07),(0,.09)],'globe',12);b.pop()
        b.box(1.6,8.2,-2.0,0,0,.6,'granite','nb');b.box(.2,1.6,-2.2,0,0,.75,'granite','nb');b.box(8.2,9.6,-1.4,0,0,.75,'granite','nb')
        for i in range(3 if lv>=0 else 0):b.box(1.6,8.2,-2.0-.34*(3-i),-2.0,i*.15,(i+1)*.15,'granite','nb')
        acu(b,8.6,4.7);jh(b,.55,L-.7,4.2);jh(b,.55,L-.7,7.9);jv(b,L*.5,7.9,8.7)
    with edge(b,(X1,Yn),(-11.4,Yn)): # north side
        L=X1+11.4;sm=sty(cv=1,rh=(),rev=.2);o=[(3.2,3.95,z,z+.6,sm) for z in(1.4,3.1,5.0,6.7,8.6,10.0)]+rows(5.4,L-1,8,1.5,(1.2,4.8,8.4),1.9,sty(cv=2,rh=(.6,),rev=.2))
        wl(b,0,L,0,top,m,o,lv,rg);jg(b,.2,3.1,0,top,1.45,1.75);jh(b,4.2,L,4.2);jh(b,4.2,L,7.9)
        b.tube((.35,-.06,.2),(.35,-.06,top-.8),.07,'zt_brown',6) if lv>0 else None
        for x,z in((9.0,9.2),(9.0,5.4),(12.6,8.0),(16.3,5.0),(20,8.2)):acu(b,x,z)
    with edge(b,(-11.4,Yn),(-11.4,Ys)):wl(b,0,Yn-Ys,0,top,m,rows(.5,Yn-Ys-.5,3,1.8,(1.2,4.8,8.4),1.9,sty(cv=2,rh=(.6,))),lv,rg)
    with edge(b,(-11.4,Ys),(X1,Ys)):wl(b,0,X1+11.4,0,top,m,rows(2,X1+6,6,1.8,(8.9,),1.5,sty(cv=2,rh=())),lv,rg)
    rf(b,R(-11.4,X1,Ys,Yn),11.4,top,'roof_mid',w);s.clutter(R(-9,X1-2,Ys+1.5,Yn-1.5),11.4,6)
    # long hall: slanting fins every 6 m carry the roof edge
    Y0=-20.7;L=Ys-Y0;n=14;k=L/n;zt=7.6;d=1.5
    with edge(b,(X1-d,Y0),(X1-d,Ys)):
        ops=[];G=sty(cv=(.5,),rh=(.72,),rev=.15,g=(('glass',5),('zt_gl1',2),('zt_curt',1)));U=sty(cv=(.33,.66),rh=(),rev=.15,g=(('glass',4),('zt_gl1',2)))
        for i in range(n):a=k*i;ops+=[(a+.6,a+k-.5,1.2,3.15,G),(a+.7,a+k-.6,5.35,7.0,U)]
        wl(b,0,L,0,zt,m,ops,lv,rg)
        for z in(3.95,4.6):jh(b,0,L,z)
        for i in range(n):jv(b,k*(i+.5),3.2,5.3);acu(b,k*i+1.3,4.5) if rg.random()<.3 else None
        for i in range(n+1):
            x=min(max(k*i,.2),L-.2);P=[(-1.0,0),(0,0),(0,zt),(-d-.1,zt)] # wider at the top
            for e,sg in((x-.17,-1),(x+.17,1)):f=[(e,y,z) for y,z in P];b.face(f[::-1] if sg<0 else f,w)
            b.face([(x-.17,-1.0,0),(x+.17,-1.0,0),(x+.17,-d-.1,zt),(x-.17,-d-.1,zt)],w)
        b.box(-.3,L,-d-.4,0,zt,8.35,w,'')
    H=R(-6,X1-d,Y0,Ys);b.fill([(*p,8.2) for p in H],'zt_brown')
    b.box(-6.3,-6,Y0,Ys,7.2,8.6,w,'b');b.box(-6,X1,Y0-.02,Y0+.35,7.2,8.7,w,'b');b.box(-6,X1-d,22.3,22.7,8.2,8.5,w,'b')
    with edge(b,(-6,Ys),(-6,Y0)):wl(b,0,L,4.9,8.2,m,rows(1,L-1,16,3.6,(6.2,),1.3,sty(cv=4,rh=())),lv,rg)
    with edge(b,(-6,Y0),(X1-d,Y0)):wl(b,0,X1-d+6,0,8.2,m,(),lv,rg)
    # south hall, blank panels with a slightly raised middle
    Q=R(-7.6,16.7,-55.4,Y0);hh=9.0
    with edge(b,(-7.6,-55.4),(16.7,-55.4)):
        wl(b,0,24.3,0,hh,m,[(9.8,14.5,.1,4.2,sty(cv=4,rh=(.5,),rev=.25,g=(('zt_green',1),)))],lv,rg);b.xz([(0,hh),(24.3,hh),(12.15,hh+1.3)],0,.25,m);jg(b,0,9.6,0,hh,2.4,1.8);jg(b,14.7,24.3,0,hh,2.4,1.8)
    with edge(b,(16.7,-55.4),(16.7,Y0)):wl(b,0,34.7,0,hh,m,rows(1,33.7,6,3.4,(5.9,),1.7,sty(cv=4,rh=()))+rows(1,33.7,6,2.4,(1.3,),1.9,sty(cv=3,rh=(.6,)),(2,)),lv,rg);[b.box(1+32.7*i/6-.18,1+32.7*i/6+.18,-.25,0,0,hh,w,'nbt') for i in range(7)]
    with edge(b,(-7.6,Y0),(-7.6,-55.4)):wl(b,0,34.7,0,hh,m,rows(1,33.7,6,3.4,(5.9,),1.7,sty(cv=4,rh=())),lv,rg)
    with edge(b,(16.7,Y0),(-7.6,Y0)):wl(b,0,24.3,7.4,hh,m,(),lv,rg);b.fill([(0,0,hh),(24.3,0,hh),(12.15,0,hh+1.3)],m)
    plate(b,[(4.55,-55.7,hh+1.4),(4.55,Y0+.1,hh+1.4),(-7.9,Y0+.1,hh+.04),(-7.9,-55.7,hh+.04)],.14,'zt_brown');plate(b,[(17.0,-55.7,hh+.04),(17.0,Y0+.1,hh+.04),(4.55,Y0+.1,hh+1.4),(4.55,-55.7,hh+1.4)],.14,'zt_brown')
    # white-roofed west aisle and plant bay
    zz=5.0
    with edge(b,(-17.6,42),(-17.6,-30.7)):wl(b,0,72.7,0,zz,m,rows(1,71.7,14,3.0,(2.4,),1.5,sty(cv=3,rh=())),lv,rg)
    with edge(b,(-17.6,-30.7),(-7.6,-30.7)):wl(b,0,10,0,zz,m,(),lv,rg)
    with edge(b,(-6,42),(-17.6,42)):wl(b,0,11.6,0,zz,m,(),lv,rg)
    plate(b,[(-17.9,-31,zz+.02),(-11.5,-31,zz+.57),(-11.5,42.2,zz+.57),(-17.9,42.2,zz+.02)],.12,'zt_white');plate(b,[(-11.5,-31,zz+.57),(-6,-31,zz+.02),(-6,42.2,zz+.02),(-11.5,42.2,zz+.57)],.12,'zt_white');G_=[(-17.6,zz-.02),(-6,zz-.02),(-11.5,zz+.53)];b.fill([(x,-30.7,z) for x,z in G_],m);b.fill([(x,42,z) for x,z in G_[::-1]],m)
    with edge(b,(-17.6,Ys+1),(-17.6,42)):wl(b,0,Ys-41,0,4.2,m,rows(1,Ys-42,3,2.4,(1.4,),1.8,sty(cv=3,rh=())),lv,rg)
    with edge(b,(-11.4,Ys+1),(-17.6,Ys+1)):wl(b,0,6.2,0,4.2,m,(),lv,rg)
    b.fill([(*p,4.2) for p in R(-17.6,-6,42,Ys+1)],'roof_mid')
    for i in range(3):b.box(-15,-12.4,44+i*4.6,46.4+i*4.6,4.2,6.4,'acbox','b')
# ================================================================== 五教 (郑年锦楼)
W5=sty(cv=3,rh=(.62,),rev=.24,half=.7,cm='zt_curtb');W5g=sty(cv=3,rh=(.35,),rev=.24,half=.3,cm='zt_curt')
def cutr(x0,x1,y0,y1,sw=0,se=0,ne=0,nw=0):
    """rectangle with 45° corners"""
    P=[]
    for (x,y),c,(ax,ay),(bx,by) in(((x0,y0),sw,(0,1),(1,0)),((x1,y0),se,(-1,0),(0,1)),((x1,y1),ne,(0,-1),(-1,0)),((x0,y1),nw,(1,0),(0,-1))):P+=[(x,y)] if not c else [(x+ax*c,y+ay*c),(x+bx*c,y+by*c)]
    return P
def wujiao(s): # two-storey pavilions of brown brick and concrete under white parapets along a spine; tall entrance pavilion at the south end
    b,lv,rg=s.b,s.lv,s.rng;br='zt_brk5';m='zt_conc';wh='zt_white';F1=4.35;zt=8.0;tp=9.7
    def pav(q,blank=(),par=.45,shut=()):
        for i,(p,r,L) in enumerate(edges(q)):
            if i in shut:continue
            with edge(b,p,r):
                n=int((L-1.2)//3.6) if i not in blank and L>4.6 else 0;a=(L-n*3.6)/2
                wl(b,0,L,0,F1,br,rows(a,L-a,n,2.7,(1.35,),1.9,W5g) if n else (),lv,rg)
                if n:
                    wl(b,0,a-.1,F1,zt,br,(),lv,rg);wl(b,L-a+.1,L,F1,zt,br,(),lv,rg)
                    for x_,f_ in((a-.1,0),(L-a+.1,1)):Q_=[(x_,0,F1),(x_,-.08,F1),(x_,-.08,zt),(x_,0,zt)];b.face(Q_[::-1] if f_ else Q_,m)
                    with b.at(0,-.08,0):
                        wl(b,a-.1,L-a+.1,F1,zt,m,rows(a,L-a,n,2.9,(F1+1.45,),1.9,W5),lv,rg)
                        for k in range(n+1):jv(b,min(max(a+3.6*k,a),L-a),F1,F1+1.4);
                        jh(b,a,L-a,F1+.06);jh(b,a,L-a,F1+1.4)
                    if lv>0:
                        for k in range(n):b.box(a+3.6*k+.35,a+3.6*k+3.25,-.03,0,3.25,3.35,wh,'n');b.box(a+3.6*k+.3,a+3.6*k+3.3,-.11,-.08,zt-.42,zt-.36,wh,'n')
                        b.box(a-.1,L-a+.1,-.08,0,F1-.02,F1,m,'')
                else:wl(b,0,L,F1,zt,br,(),lv,rg)
        b.sweep(q,[(0,zt),(par,zt)],m,True);b.sweep(q,[(par,zt),(par,tp-.35),(.12,tp)],wh,True);g=Pitch(q,0,1,'g'*len(q),par,par).plan;b.fill([(*p,8.9) for p in q],'roof_pale');b.sweep(q,[(.12,tp),(-.2,tp),(-.2,8.9)],wh,True)
        if lv>0:
            for p,r,L in edges(q):
                with edge(b,p,r):[jv(b,x,zt+.02,tp-.4,y=-par-.012,m='pipe',t=.008) for x in(L*.33,L*.67)] if L>6 else None
    # spine first, then the pavilions west and east of it
    sp=[(-14,-19),(-1.1,-19),(-1.1,8.2),(-14,8.2)];pav(sp,(0,2),0.0,(0,2))
    pav(cutr(-23.4,-10.5,-5.1,8,0,2.2,2.2,0));pav(cutr(-14.7,-3.9,8.2,24,0,0,0,0));pav(cutr(-4.6,5.1,6.7,19.6,1.5,0,0,2));pav(cutr(-5,12.1,-17.4,-3.9,2.4,0,0,2.2));pav(cutr(-22.5,-10.5,-29.9,-17.5,0,0,2.4,0))
    ne=[(5.1,11.6),(17.8,11.6),(24.8,17.6),(24.8,23.4),(5.1,23.4)];pav(ne,(1,))
    # glazed lantern set at 45 degrees on the north-east corner
    with b.at(23.2,13.4,0,40):
        shell(b,R(-2.6,2.6,-2.6,2.6),0,F1,br,{},lv,rg)
        for r in range(4):
            with b.at(0,0,0,90*r):
                with b.at(0,-2.6,0):curtain(b,-2.6,2.6,F1,9.4,4,4,0,'glass','zt_fr')
        shell(b,R(-2.75,2.75,-2.75,2.75),9.3,10.4,wh,{},lv,rg);b.face([(-2.75,-2.75,9.3),(-2.75,2.75,9.3),(2.75,2.75,9.3),(2.75,-2.75,9.3)],wh);rf(b,R(-2.75,2.75,-2.75,2.75),10.0,10.4,'skylight',wh)
    b.box(5.2,20,6.8,11.5,0,.5,'granite','b')
    # link along the court and glazed bridge towards 四教 (its other half is in extra())
    # entrance pavilion: bay window on a white tray, brown brick, gold 郑年锦楼
    x0,x1,y0,y1=-12.9,-.5,-35.6,-26;L=x1-x0;zw=10.1;ztp=12.8
    q=cutr(x0,x1,y0,y1,0,1.3,0,0)
    with edge(b,(x0,y0),(x1-1.3,y0)):
        LL=L-1.3;a,c=1.35,6.15;wl(b,0,LL,0,zw,br,[(a+.1,c-.05,.3,3.62,None),(a+.1,c-.1,5.05,9.5,None)] if lv>=0 else (),lv,rg)
        for z in(4.35,5.4):
            if lv>0:b.box(c+.1,LL,-.012,0,z,z+.42,'zt_brk5j','n');b.box(0,a-.1,-.012,0,z,z+.42,'zt_brk5j','n')
        # door recess
        if lv>=0:
            for f in([(a+.1,0,.3),(a+.1,1.8,.3),(a+.1,1.8,3.62),(a+.1,0,3.62)],[(c-.05,0,3.62),(c-.05,1.8,3.62),(c-.05,1.8,.3),(c-.05,0,.3)]):b.face(f,br)
            b.face([(a+.1,0,3.62),(a+.1,1.8,3.62),(c-.05,1.8,3.62),(c-.05,0,3.62)],wh);b.face([(a+.1,0,.3),(c-.05,0,.3),(c-.05,1.8,.3),(a+.1,1.8,.3)],'zt_brickd')
            with b.at(0,1.8,0):pn(b,a+.1,c-.05,.3,3.62,0,sty(cv=(.25,.5,.75),rh=(.74,),g=(('glass',1),)),lv,rg)
            if lv>0:
                b.box(a+.4,c-.4,1.74,1.76,1.3,1.42,'zt_purple','n')
                for x in(a+1.2,c-1.3):b.box(x-.03,x+.03,.75,1.75,.32,2.6,'zt_fr','')
        # polygonal bay window
        pr=1.5;ch=1.25;B=[(a,0),(a+ch*.55,-pr),(c-ch*.55,-pr),(c,0)]
        for z0,z1,mm,o in((3.62,5.05,wh,.06),(9.5,11.9,wh,.06)):
            Q=[(B[0][0]-o,0),(B[1][0]-o*.5,-pr-o),(B[2][0]+o*.5,-pr-o),(B[3][0]+o,0)]
            for p,r in zip(Q,Q[1:]):
                with edge(b,p,r):wl(b,0,math.dist(p,r),z0,z1,mm,(),lv,rg)
            b.face([(*p,z1) for p in Q],mm);b.face([(*p,z0) for p in Q[::-1]],mm)
        for p,r,n in zip(B,B[1:],(2,3,2)):
            with edge(b,p,r):curtain(b,0,math.dist(p,r),5.05,9.5,n,4,0,'glass','zt_fr',.09,.1)
        for x in(a+1.2,(a+c)/2,c-1.2):b.box(x-.06,x+.06,-pr+.3,-pr+.45,3.42,3.62,'zt_brown','t') if lv>0 else None
        vtext(b,'郑年锦楼',8.85,7.95,.66,'gold',WB,.92,0,.06,True);b.box(7.25,8.3,-.07,0,2.55,3.3,'zt_wood','n')
        text(b,'第五教学楼',7.78,-.07,2.9,.19,'zt_ink',XK) if lv>0 else None
        b.box(0,LL,-.45,0,zw,ztp,wh,'nb');b.face([(0,-.45,zw),(0,0,zw),(LL,0,zw),(LL,-.45,zw)],wh)
        jv(b,LL*.55,zw,ztp,y=-.462,m='pipe')
    P=[(x1-1.3,y0),(x1,y0+1.3)] # chamfered corner: tall glass slot with white fins above
    with edge(b,*P):
        k=math.dist(*P);wl(b,0,k,0,zw-1.6,br,[(.3,k-.3,1.0,8.0,sty(cv=(),rh=(.2,.4,.6,.8),rev=.2,g=(('glass',1),)))],lv,rg);b.box(-.1,k+.1,-.35,0,zw-1.6,zw-1.35,wh,'n');wl(b,0,k,zw-1.35,ztp,wh,(),lv,rg)
        for i in range(8 if lv>0 else 0):b.box(k*i/7-.04,k*i/7+.04,-.35,0,zw-1.35,zw+.6,wh,'n')
    with edge(b,(x1,y0+1.3),(x1,y1)):wl(b,0,y1-y0-1.3,0,zw,br,rows(2.4,6.9,1,2.7,(1.35,5.8),1.9,W5),lv,rg);b.box(0,y1-y0-1.3,-.3,0,zw,ztp,wh,'n')
    with edge(b,(x1,y1),(x0,y1)):wl(b,0,L,0,ztp,wh,(),lv,rg)
    with edge(b,(x0,y1),(x0,y0)):wl(b,0,y1-y0,0,zw,br,(),lv,rg);b.box(0,y1-y0,-.3,0,zw,ztp,wh,'n')
    rf(b,q,12.0,ztp,'roof_pale',wh);b.box(x0+3,x0+7,y1-5,y1-1.5,12,14.2,wh,'b')
    b.box(-10.5,-1.1,y1,-19,0,8.0,br,'');b.fill([(*p,8.02) for p in R(-10.5,-1.1,y1,-19)],'roof_mid')
    # red-tiled terrace between low white walls
    b.box(x0-.2,x1+.2,y0-3.4,y0,0,.3,'zt_brickd','nb');b.box(x0+.4,x1-1.2,y0-3.75,y0-3.4,0,.15,'zt_brickd','nb')
    for a,c in((x0-6.4,x0-.2),(x1+.2,x1+7.5)):
        b.box(a,c,y0-1.2,y0-.95,0,1.2,wh,'b');b.box(a,c,y0+1.2,y0+1.4,0,1.2,wh,'b');b.face([(a,y0-.95,.05),(c,y0-.95,.3 if a<x0 else .3),(c,y0+1.2,.3),(a,y0+1.2,.05)],'zt_plinth')
    b.box(x0-.35,x0-.1,y0-3.4,y0-.95,0,1.2,wh,'b');b.box(x1+.1,x1+.35,y0-3.4,y0-.95,0,1.2,wh,'b');rail(b,[(x1+.7,y0-1.4,0),(x1+6.8,y0-1.4,0)],.9,'steel',2)
# ================================================================== 六教 (裕元楼), typed in world metres
F6=lambda k:2.1+3.9*k
TE='zt_terra'
_g6=(('zt_gl1',5),('glass',4),('zt_gl2',2),('zt_curtw',1))
IR=[sty(fr='zt_frb',cv=(.2,.4,.6,.8),rh=(.26,.8),rev=.28,bar=.07,g=_g6,half=.25,ex=(('v',.1,.26,.8),('v',.5,.26,.8),('h',.55,0,.2),('h',.62,.4,.6))),
    sty(fr='zt_frb',cv=(.25,.5,.75),rh=(.26,.8),rev=.28,bar=.07,g=_g6,half=.25,ex=(('v',.375,.26,.8),('v',.88,.26,.8),('h',.55,.5,.75))),
    sty(fr='zt_frb',cv=(.17,.33,.5,.67,.83),rh=(.24,.78),rev=.28,bar=.07,g=_g6,half=.25,ex=(('h',.52,.17,.5),('v',.25,.24,.78),('v',.75,.24,.78)))]
SQ=sty(fr='zt_white',cv=(.5,),rh=(),rev=.22,g=(('zt_gl1',2),('zt_gl2',1)));DV=sty(fr='zt_fr',cv=(),rh=(),rev=.3,g=(('glass',1),))
def jam(b,o,t,m):
    """the four inner faces of a hole (x0,x1,z0,z1) through a wall t thick"""
    a,c,e,g=o
    for f in([(a,0,e),(a,t,e),(a,t,g),(a,0,g)],[(c,0,g),(c,t,g),(c,t,e),(c,0,e)],[(a,0,g),(a,t,g),(c,t,g),(c,0,g)],[(a,0,e),(c,0,e),(c,t,e),(a,t,e)]):b.face(f,m)
def slab(b,p,r,z0,z1,t=.45,m=None):
    """back, top, soffit and ends of a free-standing screen wall whose front runs p->r (outside on the right)"""
    L=math.dist(p,r);m=m or TE
    with edge(b,p,r):
        for f in([(L,t,z0),(0,t,z0),(0,t,z1),(L,t,z1)],[(0,0,z1),(L,0,z1),(L,t,z1),(0,t,z1)],[(0,t,z0),(0,0,z0),(0,0,z1),(0,t,z1)],[(L,0,z0),(L,t,z0),(L,t,z1),(L,0,z1)]):b.face(f,m)
        if z0>.05:b.face([(0,0,z0),(0,t,z0),(L,t,z0),(L,0,z0)],m)
class W6:
    """with W6(s): everything inside is in world coordinates"""
    def __init__(w,s):w.s=s
    def __enter__(w):w.s.b.push(Matrix.Rotation(math.radians(-w.s.A),4,'Z')@Matrix.Translation((-w.s.cx,-w.s.cy,0)));return w.s.b
    def __exit__(w,*a):w.s.b.pop()
def jt(b,xa,xb,z0,z1,ops=(),dz=.975,m='zt_joint_t'):
    """level joints of the terracotta courses, cut at the openings"""
    if LV<1:return
    n=int((z1-z0)/dz)
    for i in range(1,n+1):
        z=z0+dz*i;R_=[(xa,xb)]
        if z>z1-.1:break
        for o in ops:
            if o[2]-.03<z<o[3]+.03:R_=[p for a,c in R_ for p in((a,min(c,o[0])),(max(a,o[1]),c)) if p[1]-p[0]>.02]
        for a,c in R_:jh(b,a,c,z,m,.016)
def tw(b,xa,xb,z0,z1,ops=(),lv=LV,rg=random,dz=.975):wl(b,xa,xb,z0,z1,TE,ops,lv,rg);jt(b,xa,xb,z0,z1,ops,dz)
def louv(b,x0,x1,z,d0=.25,d1=1.05,n=5,back=.24,w0=None,w1=None):
    """white horizontal sunshade: blades on arms that run back to the window frame at y=back; w0..w1 = the part of the wall that can carry arms"""
    if LV<0:return
    if LV<1:return b.box(x0,x1,-d1,back,z-.04,z+.03,'zt_louv','n')
    n=n if LV>1 else 2;w=(d1-d0)/(n*1.7) if LV>1 else .22;w0=x0 if w0 is None else w0;w1=x1 if w1 is None else w1
    for i in range(n):y=-d0-(d1-d0-w)*i/(n-1);b.box(x0,x1,y-w,y,z-.02,z+.025,'zt_louv','')
    k=max(1,round((w1-w0)/1.6));e=.025
    for i in range(k+1):
        x=w0+.08+(w1-w0-.16)*i/k;P=[(-d1,z-.03),(back,z-.13),(back,z-.015),(-d1,z-.015)] # tapered arm, thick at the wall
        b.face([(x-e,y,q) for y,q in P[::-1]],'zt_louv');b.face([(x+e,y,q) for y,q in P],'zt_louv')
        for (y,q),(t,u) in zip(P,P[1:]+P[:1]):b.face([(x+e,y,q),(x-e,y,q),(x-e,t,u),(x+e,t,u)],'zt_louv')
def street(b,L,x0,x1,fl,w=4.3,bay=5.3,h=2.9,off=.55,rg=random,lv=LV,shade=True,skip=()):
    """windows and sunshades of a street wall between x0 and x1"""
    n=max(1,round((x1-x0)/bay));k=(x1-x0)/n;O=[]
    for f in fl:
        for i in range(n):
            if (f,i) in skip:continue
            a=x0+k*(i+.5)-w/2;O.append((a,a+w,F6(f)+off,F6(f)+off+h,IR[(i+f)%3]))
            if shade:louv(b,a-.1,a+w+.1,F6(f)+off+h*.80)
            if shade and lv>1 and f<2:louv(b,a-.1,a+w+.1,F6(f)+off+h*.3)
    return O
UA=(432.69,-143.56);UB=(513.71,-52.55);ST=math.degrees(math.atan2(UB[1]-UA[1],UB[0]-UA[0]));ua=(math.cos(math.radians(ST)),math.sin(math.radians(ST)));LA=math.dist(UA,UB)
Sp=lambda t,o=0:(UA[0]+ua[0]*t-ua[1]*o,UA[1]+ua[1]*t+ua[0]*o)   # t along A's street wall from the south-west tip, o into the street (north-west)
TD=63.2;RD=9.3                                                    # the round court bites a half circle out of A at t=TD
def liu_a(s):
    b_,lv,rg=s.b,s.lv,s.rng;RZ=F6(5);PZ=RZ+.85
    with W6(s) as b:
        seg=20 if lv>0 else 10;ce=Sp(TD);arc=[(ce[0]+RD*math.cos(math.radians(ST-180+180*i/seg)),ce[1]+RD*math.sin(math.radians(ST-180+180*i/seg))) for i in range(seg+1)] # SW end -> through A -> NE end
        S0,S1,E0,E1=UA,(499.88,-141.71),(515.99,-123.62),UB
        tn=LA-15.5;ts=17.0 # open pergola tips
        Pn=Sp(tn);Pe=(514.2,-68.0);Pw=Sp(ts);Pw2=(450.0,-143.08)
        # wells behind the round wall
        W=[]
        ha=9 if lv>0 else 18;rs,ws=RD*math.cos(math.radians(ha)),RD*math.sin(math.radians(ha))
        for da in(-36,36):
            t=math.radians(ST-90+da);c0,s0=math.cos(t),math.sin(t);q=[(ce[0]+c0*r-s0*w,ce[1]+s0*r+c0*w) for r,w in((rs,-ws),(RD+6,-ws-1),(RD+6,ws+1),(rs,ws))];W.append(q)
        out=[Pw2,(495.0,-141.84),(495.0,-126.5),(502.2,-118.0),(515.9,-117.6),Pe,Pn]+arc[::-1]+[Pw]
        b.fill([(*p,RZ) for p in out],'roof_mid',[[(w[0][0]+(w[1][0]-w[0][0])*.12,w[0][1]+(w[1][1]-w[0][1])*.12,RZ),(*w[1],RZ),(*w[2],RZ),(w[3][0]+(w[2][0]-w[3][0])*.12,w[3][1]+(w[2][1]-w[3][1])*.12,RZ)] for w in W] if lv>=0 else ())
        for w in W if lv>=0 else ():
            for p,r,L in edges(w)[:3]:
                b.face([(r[0],r[1],0),(p[0],p[1],0),(p[0],p[1],RZ),(r[0],r[1],RZ)],TE)
        # round court wall with two ladders of open holes
        for i in range(seg):
            p,r=arc[i],arc[i+1];ang=-90+180*(i+.5)/seg;hole=lv>=0 and min(abs(ang-39),abs(ang+39))<180/seg*1.02
            with edge(b,r,p):
                L=math.dist(p,r);O=[(0,L,F6(f)+.5,F6(f)+3.1,None) for f in(2,3,4)] if hole else ()
                wl(b,0,L,0,PZ,TE,O,lv,rg);jt(b,0,L,0,PZ,O)
                if hole:
                    c_=.6*math.tan(math.radians(90/seg)) # the outer face of the 60 cm wall is a little wider
                    with b.at(L,.6,0,180):wl(b,-c_,L+c_,0,RZ,TE,[(-c_,L+c_,q[2],q[3],None) for q in O],lv,rg)
                for _,_,a,c,_2 in O:b.face([(0,0,c),(-c_,.6,c),(L+c_,.6,c),(L,0,c)],TE);b.face([(0,0,a),(L,0,a),(L+c_,.6,a),(-c_,.6,a)],TE)
        b.sweep(arc,[(.6,RZ),(.6,PZ),(0,PZ)],TE)
        # sloping blue-green glass ring over the inner hall
        cx,cy=ce[0]+.4,ce[1]-1.2;r1=20.0;N=[(cx+r1*math.cos(math.radians(a)),cy+r1*math.sin(math.radians(a))) for a in range(-127,38,11 if lv>0 else 27)]
        zi,zo=RZ+2.6,RZ+.35;Ex,Sy=503.0,-125.8
        def outer(p):
            dx,dy=p[0]-cx,p[1]-cy;k=min((Ex-cx)/dx if dx>1e-6 else 99,(Sy-cy)/dy if dy<-1e-6 else 99);return (cx+dx*k,cy+dy*k)
        Q=[outer(p) for p in N]
        for i in range(len(N)-1):
            a,c,d,e=N[i],N[i+1],Q[i+1],Q[i];pts=[(*e,zo)]
            if abs(e[1]-Sy)<.01 and abs(d[0]-Ex)<.01:pts.append((Ex,Sy,zo))
            pts+=[(*d,zo),(*c,zi),(*a,zi)];b.fill(pts,'zt_glroof');b.face([(*c,RZ),(*a,RZ),(*a,zi),(*c,zi)],'zt_terra_d')
            if lv>0:
                for t in(0,.5):u=[a[j]+(c[j]-a[j])*t for j in(0,1)];v=[e[j]+(d[j]-e[j])*t for j in(0,1)];b.tube((*u,zi+.04),(*v,zo+.04),.06,'zt_alu',4)
                for t in(.33,.66):b.tube([e[j]+(a[j]-e[j])*t for j in(0,1)]+[zo+(zi-zo)*t+.03],[d[j]+(c[j]-d[j])*t for j in(0,1)]+[zo+(zi-zo)*t+.03],.04,'zt_alu',4)
        for a,e in((N[0],Q[0]),(Q[-1],N[-1])):
            za,ze=(zi,zo) if a is N[0] else (zo,zi);b.face([(*a,RZ),(*e,RZ),(*e,ze),(*a,za)],'zt_terra_d')
        O_=[(p,r) for p,r in zip(Q,Q[1:])]
        for p,r in O_:
            L=[p]+([(Ex,Sy)] if abs(p[1]-Sy)<.01 and abs(r[0]-Ex)<.01 else [])+[r]
            for u,v in zip(L,L[1:]):b.face([(*u,RZ),(*v,RZ),(*v,zo),(*u,zo)],'zt_alu')
        # ---- street front, seen from the north-west: x runs from the north-east tip to the south-west tip
        with edge(b,UB,UA):
            e0,e1=LA-TD-RD,LA-TD+RD;xs=LA-ts;xb0,xb1=LA-29.4,LA-18.9;xc0,xc1=LA-90.6,LA-79.2
            Os=street(b,LA,15.8,e0-.6,(0,1,2,3,4),4.2,5.0,rg=rg,lv=lv)
            tw(b,0,e0,0,PZ,Os,lv,rg)
            On=[o for o in street(b,LA,e1+.8,LA-21,(1,2,3,4),4.2,5.1,rg=rg,lv=lv)]+street(b,LA,e1+.8,LA-32,(0,),4.2,5.1,rg=rg,lv=lv)
            dr=(LA-28.5,LA-22.0);wn=[(LA-16,LA-10.5,F6(f)+.5,F6(f)+3.4,IR[f%3]) for f in(1,2,3)]
            On.append((*dr,F6(0),F6(0)+3.2,None));tw(b,e1,LA,0,26.0,On+wn,lv,rg)
            if lv>=0:
                a,c=dr;z0,z1=F6(0),F6(0)+3.2
                b.face([(a,0,z0),(a,1.6,z0),(a,1.6,z1),(a,0,z1)],TE);b.face([(c,0,z1),(c,1.6,z1),(c,1.6,z0),(c,0,z0)],TE);b.face([(a,0,z1),(a,1.6,z1),(c,1.6,z1),(c,0,z1)],'zt_white');b.face([(a,0,z0),(c,0,z0),(c,1.6,z0),(a,1.6,z0)],'granite')
                with b.at(0,1.6,0):pn(b,a,c,z0,z1,0,sty(cv=(.2,.4,.6,.8),rh=(.72,),fr='zt_frb',bar=.09,g=(('glass',1),)),lv,rg)
                if lv>0:b.box(a+.2,c-.2,1.575,1.63,z0+1.0,z0+1.14,'zt_purple','n')
            if lv>0:
                b.push(Matrix.Translation((dr[1]+1.5,0,F6(0)+2.4)));b.box(-.95,.95,-.08,0,-.6,.6,'zt_wood','n');text(b,'第六教学楼',0,-.08,.1,.32,'zt_ink',XK);text(b,'No.6 Teaching Building',0,-.08,-.15,.13,'zt_ink','/System/Library/Fonts/Helvetica.ttc');text(b,'A 区',0,-.08,-.42,.16,'zt_ink');b.pop()
                text(b,'A区',3.4,0,4.2,.85,'zt_white','/System/Library/Fonts/STHeiti Medium.ttc')
                for x in(xb1+.35,xb0-.3,e0-1.0):b.tube((x,-.06,0),(x,-.06,PZ),.07,'zt_white',6)
            # entrance terrace: stone walls, flight towards the street end, steel railings
            z=F6(0);a,c=LA-29.2,LA-21.2;b.box(a,c,-3.4,0,0,z,'zt_plinth','nb');k=14 if lv>=0 else 3
            for i in range(k-1):b.box(a-.33*(i+1)*14/k,a-.33*i*14/k,-3.0,-.3,0,z*(1-(i+1)/k),'granite','bn')
            b.xz([(a-.33*14,0),(a,0),(a,z+.25),(a-.33*14,.25)],-3.4,-3.0,'zt_plinth')
            rail(b,[(a-4.6,-3.2,.25),(a,-3.2,z+.25),(c-.1,-3.2,z+.05),(c-.1,-.1,z+.05)],1.0,'steel',4,1.5)
        thick=lambda *q:slab(b,*q)
        thick(UB,Sp(LA-15.5),0,PZ);thick(Sp(TD-RD),UA,RZ,26.0);thick(Sp(ts),UA,0,RZ);thick(Sp(LA-15.5),Sp(TD+RD),RZ,PZ)
        # ---- closing walls and pergolas of the two open tips
        for p,r in((Pe,Pn),(Pw,Pw2)):
            with edge(b,p,r):
                L=math.dist(p,r);sw=p is Pw;zc_=F6(1)-1.9 if sw else 0;tw(b,0,L,zc_,PZ,[(L*.25,L*.75,F6(f)+.6,F6(f)+3.3,IR[f%3]) for f in range(sw,5)],lv,rg);fl_=math.dist(S0,S1);dp=((S1[0]-S0[0])*(Pw[1]-S0[1])-(S1[1]-S0[1])*(Pw[0]-S0[0]))/fl_;tw(b,0,L*(1-2.32/dp),0,zc_,(),lv,rg) if sw else None
        thick(Pe,Pn,RZ,PZ);thick(Pw,Pw2,RZ,PZ)
        for i in range(5 if lv>=0 else 2):
            t=LA-14+i*2.2;p=Sp(t);xe=514.0;b.box(p[0]+.2,max(p[0]+1,513.9),p[1]-.25,p[1]+.25,PZ-1.0,PZ-.2,TE,'')
            t=4+i*2.6;p=Sp(t);b.box(p[0]-.25,p[0]+.25,min(-142.9,p[1]-1),p[1]-.3,24.6,25.6,TE,'')
        with edge(b,Pe,UB):
            L=math.dist(Pe,UB);tw(b,0,L,PZ-1.2,PZ,(),lv,rg);tw(b,0,L,0,1.2,(),lv,rg)
            for x in(0,L/2,L-.35):b.box(x,x+.35,-.0,.4,1.2,PZ-1.2,TE,'')
        thick(Pe,UB,PZ-1.2,PZ);thick(Pe,UB,0,1.2)
        # ---- south front: 8 m bays, flat ones with white panels between louvred grilles, bowed glass ones between them
        x0=S0[0];
        with edge(b,S0,S1):
            L=62.3;a0=17.3;zt=26.0;z1,z2=F6(1)-.5,F6(4)+.1
            tw(b,0,L,z2+3.2,zt,(),lv,rg);wl(b,0,L,z2-.0,z2+3.2,TE,[(a0+8*i+.35,min(a0+8*i+7.65,L-.6),z2+.9,z2+3.2,sty(fr='zt_white',cv=(.09,.18,.33,.48,.62,.77,.91),rh=(.2,),rev=.3,g=(('zt_gl2',2),('zt_gl1',2),('zt_curtw',2)))) for i in range(6)]+[(8,16.4,z2+.9,z2+3.2,None)],lv,rg)
            tw(b,0,L,z1-1.4,z1+.35,(),lv,rg);tw(b,0,a0,z1+.35,z2,[(4,a0-1,F6(f)+.6,F6(f)+3.2,None) for f in(1,2,3)],lv,rg)
            for i in range(7):
                a=a0+8*i;c=min(a+8,L)
                if c-a<1:break
                if i%2==0 or i==6: # flat bay
                    O=[]
                    for f in(1,2,3):
                        if c-a>7:O+=[(a+2.05,a+5.95,F6(f)+.75,F6(f)+3.15,sty(fr='zt_white',cv=(.25,.5,.75),rh=(.72,),rev=.3,half=.4,cm='zt_curt',g=(('zt_gl2',2),('zt_gl1',3))))]
                    wl(b,a,c,z1+.35,z2,TE,O,lv,rg)
                    for f in(1,2,3):
                        if c-a>7:
                            b.box(a+2.05,a+5.95,-.06,0,F6(f)-.72 if f>1 else F6(f)-.1,F6(f)+.72,'zt_alu','n')
                            for g in(a+.35,a+6.25):
                                b.box(g,g+1.4,-.05,0,F6(f)+.75,F6(f)+3.15,'zt_white','n');b.face([(g+.08,-.056,F6(f)+.83),(g+1.32,-.056,F6(f)+.83),(g+1.32,-.056,F6(f)+3.07),(g+.08,-.056,F6(f)+3.07)],'zt_brown')
                                for k in range(9 if lv>1 else 0):b.box(g+.08,g+1.32,-.10,-.057,F6(f)+.9+k*.25,F6(f)+1.0+k*.25,'zt_stone','n')
                else: # bowed bay
                    k=7 if lv>0 else 3;mx=(a+c)/2;hw=(c-a)/2-.25;h=1.55*hw/3.75;Rb=(hw*hw+h*h)/(2*h);al=math.asin(hw/Rb);pt=[(mx+Rb*math.sin(-al+2*al*j/k),Rb-h-Rb*math.cos(-al+2*al*j/k)) for j in range(k+1)]
                    for (p,r) in zip(pt,pt[1:]):
                        with edge(b,p,r):
                            w=math.dist(p,r);wl(b,0,w,z1+.35,z2,'zt_alu',[(0,w,F6(f)+.75,F6(f)+3.15,sty(fr='zt_white',cv=(.5,) if lv>0 else (),rh=(),rev=.0,fw=.03,bar=.05,half=.35,cm='zt_curt',g=(('zt_gl1',3),('zt_curt',2),('zt_gl2',1)))) for f in(1,2,3)],lv,rg)
                            for f in(1,2,3) if lv>=0 else ():b.box(-.02,w+.02,-.55,-.0,F6(f)+2.45,F6(f)+2.52,'zt_white','n')
                    for z,flip in((z1+.35,1),(z2,0)):P=[(x,y,z) for x,y in pt];b.fill(P[::-1] if flip else P,'zt_alu')
                    wl(b,a,a+.26,z1+.35,z2,TE,(),lv,rg);wl(b,c-.26,c,z1+.35,z2,TE,(),lv,rg)
            # ground floor set back behind white columns
            zg=z1-1.4;d=2.0
            b.face([(7.7,0,zg),(7.7,d,zg),(L,d,zg),(L,0,zg)],'zt_white');b.face([(7.7,.3,zg),(17.3,.3,zg),(17.3,d+.3,zg),(7.7,d+.3,zg)],TE)
            with b.at(0,d,0):tw(b,8,L,0,zg,[(a0+8*i+.6,min(a0+8*i+7.4,L-.5),2.2,zg-.35,IR[i%3]) for i in range(6)]+[(a0+8*i+.6,min(a0+8*i+7.4,L-.5),.25,1.1,DV) for i in range(6)],lv,rg)
            for i in range(6):b.box(a0+8*i-.38,a0+8*i+.38,-.1,.66,0,zg,'zt_white','b')
            wl(b,0,8,0,zg,TE,(),lv,rg);b.face([(8,0,0),(8,d,0),(8,d,zg),(8,0,zg)],TE);b.face([(7.7,d,0),(7.7,0,0),(7.7,0,zg),(7.7,d,zg)],TE);b.face([(17.3,d+.3,0),(7.7,d+.3,0),(7.7,d+.3,zg),(17.3,d+.3,zg)],TE);b.face([(7.7,d+.3,0),(7.7,d,0),(7.7,d,zg),(7.7,d+.3,zg)],TE)
        thick((S0[0]+.5,S0[1]),(494.5,-141.86),RZ,26.0,.5)
        with edge(b,S0,S1): # inner side of the open frame
            for o in [(4,16.3,F6(f)+.6,F6(f)+3.2) for f in(1,2,3)]+[(8,16.4,F6(4)+1.0,F6(4)+3.3)]:jam(b,o,.5,TE)
            with b.at(17.3,.5,0,180):wl(b,0,16.8,F6(1)-1.9,RZ,TE,[(1.0,13.3,F6(f)+.6,F6(f)+3.2,None) for f in(1,2,3)]+[(.9,9.3,F6(4)+1.0,F6(4)+3.3,None)],lv,rg);wl(b,9.3,16.8,0,F6(1)-1.9,TE,(),lv,rg)
            X_=62.3;zz=F6(1)-1.9;b.face([(X_,2,0),(X_,0,0),(X_,0,zz),(X_,2,zz)],TE);b.face([(X_+.02,0,0),(X_+.02,2,0),(X_+.02,2,zz),(X_+.02,0,zz)],TE)
        # ---- south-east entrance block
        BZ=F6(4)+.95;W3_=F6(3)+3.2;HX=[(495.0,-141.84),S1,E0,(515.9,-117.6),(502.2,-118.0),(495.0,-126.5)];tz=F6(6)+.4
        LE=math.dist(S1,E0)
        gl=sty(fr='zt_fr',cv=(.17,.33,.5,.67,.83),rh=(),rev=.25,bar=.04,half=.35,cm='zt_curtw',g=(('zt_gl1',3),('glass',2),('zt_gl2',2)));gr=dict(gl,g=(('glass',4),('zt_curt',1)))
        with edge(b,S1,E0):
            O=[]
            for f in(1,2,3):
                O+=[(.02,8.1,F6(f)+.85,F6(f)+3.15,gl),(16.8,LE-.02,F6(f)+.85,F6(f)+3.15,gr)]
                louv(b,-.7,8.2,F6(f)+2.35,.2,1.0,back=.21,w0=.05,w1=8.1);louv(b,17.0,LE+.7,F6(f)+2.35,.2,1.0,back=.21,w0=17.0,w1=LE-.05)
            b0=F6(1)-.75;tw(b,0,LE,b0,BZ,O,lv,rg);O=[(0,LE,F6(f)+.85,F6(f)+3.15) for f in(1,2,3)] if lv>=0 else []
            for _,_,u,v in O:b.box(0,.09,-.005,.26,u,v,'zt_fr','tb');b.box(LE-.09,LE,-.005,.26,u,v,'zt_fr','tb')
            if lv>0:
                for f in(1,2,3):b.box(6.9,8.1,-.03,.0,F6(f)+.9,F6(f)+2.3,'zt_gl2','n')
            text(b,'第六教学楼',16.9,-.0,F6(1)+.12,.56,'gold',XK,.07);text(b,'裕元楼',18.0,-.0,F6(1)-.5,.5,'gold',XK,.07)
            # glazed ground floor behind two steel columns
            z0=2.4;b.face([(0,0,b0),(0,3.2,b0),(LE,3.2,b0),(LE,0,b0)],'zt_white')
            for x in(8.9,15.3):b.cyl(.44,z0,b0,'zt_white',x,.6,20 if lv>0 else 8,False)
            fr=((0,.25),(7.2,.25),(8.5,3.0),(15.7,3.0),(17.0,.25),(LE,.25))
            for i,(p,r) in enumerate(zip(fr,fr[1:])):
                with edge(b,p,r):
                    w=math.dist(p,r)
                    if i==2:pn(b,0,w,z0,b0,0,sty(cv=(.2,.5,.8),rh=(.62,),bar=.09,g=(('glass',1),)),lv,rg);b.box(.2,w-.2,-.025,.03,z0+1.05,z0+1.2,'zt_purple','n') if lv>0 else None
                    else:pn(b,0,w,z0,b0,0,sty(cv=max(1,round(w/1.45)),rh=(.5,),half=.6,cm='zt_curt',g=(('glass',2),('zt_gl1',1))),lv,rg)
            if lv>0:
                for i in range(3):
                    for x in(1.6,3.2,4.8):
                        if i:continue
                        b.push(Matrix.Translation((7.2+x+.6,1.4,b0)));b.lathe([(0,-.13),(.2,-.12),(.17,-.03),(.17,0)],'globe',10);b.pop()
            # the two set-back storeys in white metal under the big red roof slab
            y=1.5;_f=lambda p,q,t:(lambda l:((p[0]-(q[1]-p[1])/l*t,p[1]+(q[0]-p[0])/l*t),((q[0]-p[0])/l,(q[1]-p[1])/l)))(math.dist(p,q))
            def meet(A,B):
                (p,u),(q,v)=A,B;t=((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/(u[0]*v[1]-u[1]*v[0]);return t
            Fr=_f(S1,E0,y);X0,X1=meet(Fr,_f(HX[0],S1,1.2)),meet(Fr,_f(E0,HX[3],1.2));RT={0:meet(_f(HX[0],S1,1.2),Fr),1:meet(_f(E0,HX[3],1.2),Fr)}
            with b.at(X0,y,0):
                n=5;k=(X1-X0)/n
                for i in range(n):
                    a,c=k*i,k*(i+1);pn(b,a,c,BZ-.9,BZ+.75,0,sty(cv=4,rh=(),g=(('zt_gl1',2),('zt_gl2',1))),lv,rg);b.box(a,c,-.08,0,BZ+.75,BZ+2.55,'zt_alu','n');jh(b,a,c,BZ+1.65,'pipe',y=-.092);pn(b,a,c,BZ+2.55,tz,0,sty(cv=4,rh=(.5,),g=(('glass',3),('zt_gl1',1))),lv,rg)
            for i in range(6):x=min(max(X0+(X1-X0)*i/5,.3),LE-.3);b.box(x-.22,x+.22,.1,y,BZ-.9,tz,'zt_white','n')
            b.face([(0,0,BZ),(LE,0,BZ),(LE,y,BZ-.0),(0,y,BZ)],TE)
            # stairs the full width, stone cheeks, ramps with steel rails
            q0,q1=1.2,LE-.4;n=16;b.box(-2.0,LE+2,-1.6,3.2,0,z0,'zt_plinth','nb')
            for i in range(n if lv>=0 else 4):
                N_=n if lv>=0 else 4;b.box(q0+1.8,q1-1.2,-1.6-(N_-1-i)*.35*n/N_-.35*n/N_ if i<N_ else 0,-1.6,z0*i/N_,z0*(i+1)/N_,'granite','nb')
            for a,c in((-7.6,3.02),(LE-1.62,LE+5.8)):b.box(a,c,-4.6,-1.6,0,z0*.92 if a<0 else z0*.8,'zt_plinth','b');b.box(a+(0 if a<0 else 1.5),c-(1.6 if a<0 else 0),-6.4,-4.6,0,z0*.5,'zt_plinth','nb')
            rail(b,[(-7.4,-4.4,1.4),(-2,-4.4,z0),(2.4,-4.4,z0),(2.4,-1.8,z0)],1.0,'steel',4);rail(b,[(-7.4,-6.2,.5),(.9,-6.2,z0*.5+.2)],1.0,'steel',4);rail(b,[(LE-1.2,-1.8,z0),(LE-1.2,-4.4,z0*.8),(LE+5.6,-4.4,1.4)],1.0,'steel',4)
        # returns: the red bands run on round both corners in front of recessed walls
        for p,r,flip in((HX[0],S1,0),(E0,HX[3],1)):
            with edge(b,p,r):
                L=math.dist(p,r);
                for f in(0,1,2,3):b.box(0,L,0,.35 if f<3 else 1.2,F6(f+1)-.75 if f<3 else F6(4)-.75,(F6(f+1)+.85) if f<3 else BZ,TE,'')
                w0,w1=((0,.06),(1.25,1.22)) if flip else ((L-1.25,1.22),(L,.06))
                for u,v,e in((w0,w1,0),(w1,w0,-.02)):
                    with edge(b,u,v):b.face([(0,e,0),(1.705,e,0),(1.705,e,BZ-.3),(0,e,BZ-.3)],'glass')
                with b.at(0,1.2,0):
                    u0,u1=(RT[1],L) if flip else (0,RT[0]);xe_=L-.05 if flip else .05;b.face([(xe_,0,0),(xe_,-1.2,0),(xe_,-1.2,tz),(xe_,0,tz)] if flip else [(xe_,-1.2,0),(xe_,0,0),(xe_,0,tz),(xe_,-1.2,tz)],TE);b.face([(q_,-1.2,z_) for q_,z_ in((min(xe_,L if flip else -.06),0),(max(xe_,L if flip else 0),0),(max(xe_,L if flip else 0),tz),(min(xe_,L if flip else -.06),tz))],TE);wl(b,0,L,0,BZ-.3,'zt_terra_d',[(.3,L-.3,F6(f)+.85,F6(f)+3.15,gr) for f in(0,1,2,3)],lv,rg);wl(b,u0,u1,BZ-.3,tz,'zt_terra_d',[(u0+.3,u1-.3,F6(f)+.95,F6(f)+3.15,gr) for f in(4,5)],lv,rg)
        with edge(b,(495.0,-126.5),HX[0]):wl(b,0,15.3,RZ,tz,TE,(),lv,rg)
        with edge(b,HX[3],HX[4]):wl(b,0,math.dist(HX[3],HX[4]),RZ-.0,tz,TE,(),lv,rg)
        with edge(b,HX[4],HX[5]):wl(b,0,math.dist(HX[4],HX[5]),RZ,tz,TE,(),lv,rg)
        b.prism(HX,tz,tz+.75,TE,True,True,'roof_mid');jj=.0
        LQ=[(498.5,-134.5),(500.4,-137.6),(511.8,-124.6),(510.5,-121.6),(503.5,-121.6),(498.5,-127.5)]
        b.prism(LQ,tz+.75,tz+2.9,'alu_grey',True,False,'roof_mid')
        if lv>0:
            for p,r,L in edges(LQ):
                with edge(b,p,r):
                    for i in range(int(L/.8)+1):b.box(i*.8-.03,i*.8+.03,-.06,0,tz+.75,tz+2.9,'zt_joint','nb')
                    b.box(0,L,-.05,0,tz+2.2,tz+2.26,'zt_joint','n')
        # ---- east front, blind strips and ribbon windows (no close photo)
        with edge(b,(515.9,-117.6),Pe):
            L=math.dist((515.9,-117.6),Pe);n=6;k=L/n;O=[(k*i+.7,k*(i+1)-.7,F6(f)+.75,F6(f)+3.3,IR[(i+f)%3]) for f in range(5) for i in range(n)];tw(b,0,L,0,PZ,O,lv,rg)
            for f in(1,2,3,4):[louv(b,k*i+.6,k*(i+1)-.6,F6(f)+2.7) for i in range(n)]
        thick((515.9,-117.6),Pe,RZ,PZ)
        for x,y,n in((486,-86,4),(492,-98,3),(484,-112,3),(470,-119,4)):
            if lv>0:
                for i in range(n):b.box(x+i*1.6,x+1.2+i*1.6,y-.5,y+.5,RZ,RZ+1.4,'acbox','b')
def liu_c(s):
    lv,rg=s.lv,s.rng;RZ=F6(5);T=RZ+1.5
    P0,P1,P2=(438.37,-120.03),(460.21,-96.02),(435.63,-73.67);cc=(453.9,-99.4)
    with W6(s) as b:
        a0=math.atan2(P2[1]-cc[1],P2[0]-cc[0])%(2*math.pi);a1=math.atan2(P0[1]-cc[1],P0[0]-cc[0])%(2*math.pi);n=30 if lv>0 else 12;Rr=lambda t:math.dist(P2,cc)+(math.dist(P0,cc)-math.dist(P2,cc))*t
        arc=[(cc[0]+Rr(i/n)*math.cos(a0+(a1-a0)*i/n),cc[1]+Rr(i/n)*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
        g0=round(n*.2);g1=round(n*.93);zb=F6(4)-.35 # glazed part of the curve
        for i in range(n):
            with edge(b,arc[i],arc[i+1]):
                L=math.dist(arc[i],arc[i+1]);small=(i%4 in(1,2) if lv>0 else i%2==0) and 0<i<n-1;c=L/2
                O=[(c-.6,c+.6,z,z+.62,dict(SQ,rev=.2)) for z in(F6(4)+.95,F6(4)+1.95)] if small else []
                with b.at(0,-.35,0):tw(b,-.01,L+.01,zb,T,O,lv,rg)
                if lv>=0:b.face([(0,-.35,zb),(0,.3,zb),(L,.3,zb),(L,-.35,zb)],TE)
                if i==0:b.face([(0,.3,zb),(0,-.35,zb),(0,-.35,T),(0,.3,T)],TE)
                if i==n-1:b.face([(L,-.35,zb),(L,.3,zb),(L,.3,T),(L,-.35,T)],TE)
                O=[(c-.75,c+.75,.9,2.9,sty(cv=(.5,),rh=(.7,),rev=.2))] if i%3==1 else []
                tw(b,0,L,0,F6(1)-.4,O,lv,rg)
                if g0<=i<g1:
                    post=(i-g0)%4==0
                    wl(b,0,L,F6(1)-.4,zb,'zt_white',[(0,L,F6(f)+.75,F6(f)+3.45,sty(fr='zt_fr',cv=(.35,.68) if lv>0 else (.5,),rh=(.32,),rev=0,fw=.05,bar=.07,half=.3,g=(('zt_gl2',3),('zt_gl1',2),('zt_curtw',3)))) for f in(1,2,3)],lv,rg)
                    if lv>=0 and post:b.box(-.18,.18,-.3,0,F6(1)-.4,zb,TE,'n')
                    if i%2==0:louv(b,0,L,F6(3)+3.6,0,.55,3,0)
                else:tw(b,0,L,F6(1)-.4,zb,[(c-.5,c+.5,F6(f)+.9,F6(f)+3.0,sty(fr='zt_white',cv=(.5,),rh=(.7,),rev=.25)) for f in(1,2,3)] if i%3==1 else (),lv,rg)
        with edge(b,arc[g0-0],arc[g0+1]):b.box(-.25,.25,-.35,0,0,zb,TE,'n')
        # street side and alley side
        with edge(b,P0,P1):
            L=math.dist(P0,P1);O=street(b,L,.8,L-.8,(0,1,2,3,4),4.4,5.2,rg=rg,lv=lv);tw(b,0,L,0,T,O,lv,rg)
            for x in(L*.36,L*.71):b.tube((x,-.06,0),(x,-.06,T-.5),.07,'zt_white',6) if lv>0 else None
        with edge(b,P1,P2):
            L=math.dist(P1,P2);tw(b,0,L,0,T,street(b,L,2.5,8.5,(3,4),4.2,6,rg=rg,lv=lv)+street(b,L,18.6,L-1.2,(1,2,3,4),4.6,6,rg=rg,lv=lv)+[(L-9,L-3,.9,2.6,IR[1])],lv,rg)
            b.tube((L-.6,-.06,0),(L-.6,-.06,T-.5),.07,'zt_white',6) if lv>0 else None
        Q=[P0,P1,P2]+[(cc[0]+(x-cc[0])*(1+.35/Rr(i/n)),cc[1]+(y-cc[1])*(1+.35/Rr(i/n))) for i,(x,y) in enumerate(arc)][0:]
        Q=[P1,P2]+Q[3:]+[P0];b.fill([(*p,RZ) for p in Q],'roof_mid');b.sweep([P1,P2]+arc[1:-1]+[P0],[(0,T),(-.45,T),(-.45,RZ)],TE,True)
        b.sweep(arc,[(.35,T),(0,T)],TE)
        inn=[(cc[0]+24.6*math.cos(a0+.13+(a1-a0-.26)*i/n),cc[1]+24.6*math.sin(a0+.13+(a1-a0-.26)*i/n)) for i in range(n+1)];I=[(458.2,-96.2)]+inn;b.prism(I,RZ,RZ+1.3,'zt_render_d',True,False,'roof_pale')
        for x,y in((434.6,-79.5),(434,-82),(437,-117)):b.box(x-.9,x+.9,y-.7,y+.7,RZ,RZ+1.5,'acbox','b') if lv>0 else None
def bridge(b,L,w,lv,rg,fl=(1,3),z_top=None):
    """street bridge along +x (0..L), width w (y 0..w): glazed tubes with canted ends, slits, open deck between; red posts to the ground"""
    c=2.1;d=.85;irr=sty(fr='zt_frb',cv=(1/6,2/6,3/6,4/6,5/6),rh=(.27,.78),rev=.2,bar=.09,g=(('zt_gl2',3),('zt_gl1',2)),ex=(('v',.083,.27,.78),('v',.42,.27,.78),('v',.58,.27,.78),('v',.92,.27,.78),('h',.5,0,.083),('h',.6,.5,.67)));sl=sty(fr='zt_frb',cv=(),rh=(.45,),rev=.15,g=(('zt_gl2',1),))
    pl=[(0,0),(c,-d),(L-c,-d),(L,0)]
    for r in(0,1):
        with b.at(L if r else 0,w if r else 0,0,180*r):
            for p,q in zip(pl,pl[1:]):
                with edge(b,p,q):
                    k=math.dist(p,q)
                    for f in fl:
                        z0=F6(f)-.6;z1=F6(f)+4.35;O=[(.25,k-.25,F6(f)+.15,F6(f)+3.15,irr)] if k>3 else [(k/2-.3,k/2+.3,F6(f)+.2,F6(f)+3.0,sl)];tw(b,0,k,z0,z1,O,lv,rg)
                        b.face([(0,.3,z1),(0,0,z1),(k,0,z1),(k,.3,z1)],TE);b.face([(k,.3,F6(f)+3.4),(0,.3,F6(f)+3.4),(0,.3,z1),(k,.3,z1)],TE)
            for x in(c,L-c):b.box(x-.38,x+.38,-d+.02,-d+.8,0,F6(fl[-1])-.6,TE,'bt')
    Q=pl+[(L-x,w-y) for x,y in pl]
    for f in fl:b.fill([(*p,F6(f)-.6) for p in Q[::-1]],'zt_white');b.fill([(*p,F6(f)+3.4) for p in Q],'roof_mid')
def brd(cut):
    def f(s):
        with W6(s) as b:
            p,r,w=cut
            l=math.dist(p,r);u=((r[0]-p[0])/l*.2,(r[1]-p[1])/l*.2);p,r=(p[0]-u[0],p[1]-u[1]),(r[0]+u[0],r[1]+u[1])
            with edge(b,p,r):bridge(b,math.dist(p,r),w,s.lv,s.rng)
    return f
def liu_link(s): # C-B link: three storeys, two rows of big windows over the alley door
    lv,rg=s.lv,s.rng
    with W6(s) as b:
        p,r=(434.9+13.4,-72.9-11.0),(450.87,-80.69);p=(447.16,-84.6);w=17.2;T=F6(3)+1.1
        with edge(b,(450.87,-80.69),(447.16,-84.6)):
            L=math.dist((450.87,-80.69),(447.16,-84.6))
            O=[(.45,L-.35,F6(1)+.2,F6(2)-.35,IR[2]),(.45,L-.35,F6(2)+.4,F6(3)-.35,IR[1]),(.4,L-.3,F6(0),F6(0)+3.0,None)]
            tw(b,0,L,0,T,O,lv,rg);rail(b,[(0,.2,T),(L,.2,T)],1.0,'steel',2)
            if lv>=0:
                z0,z1=F6(0),F6(0)+3.0;b.face([(.4,0,z0),(.4,1.5,z0),(.4,1.5,z1),(.4,0,z1)],TE);b.face([(L-.3,0,z1),(L-.3,1.5,z1),(L-.3,1.5,z0),(L-.3,0,z0)],TE);b.face([(.4,0,z1),(.4,1.5,z1),(L-.3,1.5,z1),(L-.3,0,z1)],'zt_white');b.face([(.4,0,z0),(L-.3,0,z0),(L-.3,1.5,z0),(.4,1.5,z0)],'granite')
                with b.at(0,1.5,0):pn(b,.4,L-.3,z0,z1,0,sty(cv=(.25,.5,.75),rh=(.75,),fr='zt_frb',g=(('glass',1),)),lv,rg)
            b.box(.1,L,-1.4,0,F6(0)+3.05,F6(0)+4.5,TE,'n')
            z=F6(0);b.box(-.2,L+.2,-2.2,0,0,z,'zt_plinth','nb');st(b,L-2.6,L,-2.2,z,'granite',.33);b.box(-.2,L-2.7,-4.6,-2.2,0,z*.9,'zt_plinth','nb');rail(b,[(-.1,-4.5,z),(L-2.8,-4.5,z),(L-2.8,-6.8,0)],1.0,'steel',3)
        F_,G_=((450.87,-80.69),(447.16,-84.6)),((460.21,-96.02),(463.45,-91.89));slab(b,*F_,F6(3)+.2,T);slab(b,*G_,F6(3)+.2,T)
        with edge(b,*F_):
            L=math.dist(*F_);zc=F6(1)-.5
            with b.at(L+.6,1.75,0,180):wl(b,0,L+1.2,0,zc,TE,[(1.2,L+.1,F6(0),F6(0)+3.0,sty(cv=(.25,.5,.75),rh=(.75,),fr='zt_frb',rev=.1,g=(('glass',1),)))],lv,rg);b.box(1.0,L+.3,-1.2,0,0,F6(0),'zt_plinth','nb');st(b,1.2,L+.1,-1.2,F6(0),'granite',.32)
        q=[(450.87,-80.69),(447.16,-84.6),(460.21,-96.02),(463.45,-91.89)];b.fill([(*p,F6(3)+.2) for p in q],'roof_mid')
        with edge(b,(460.21,-96.02),(463.45,-91.89)):
            L=math.dist((460.21,-96.02),(463.45,-91.89));tw(b,0,L,F6(1)-.5,T,[(.3,L-.3,F6(f)+.4,F6(f)+3.3,IR[f]) for f in(1,2)],lv,rg);b.box(0,.6,0,.6,0,F6(1)-.5,TE,'bt');b.box(L-.6,L,0,.6,0,F6(1)-.5,TE,'bt')
            b.fill([(0,0,F6(1)-.5),(-1,17.4,F6(1)-.5),(L+1,17.4,F6(1)-.5),(L,0,F6(1)-.5)],'zt_white')
        if lv>0:
            for i in range(3):b.box(452+i*2.6,454+i*2.6,-84.5-i*2.2,-83-i*2.2,F6(3)+.2,F6(3)+1.7,'acbox','b')
BH=44.0
FB=lambda k:2.1+4.15*k
def liu_b(s):
    lv,rg=s.lv,s.rng;N0,N1,S_,K=(426.16,-58.18),(496.88,-54.21),(463.45,-91.89),(450.87,-80.69);AR=FB(9)
    nl=lambda x:N0[1]+(x-N0[0])*(N1[1]-N0[1])/(N1[0]-N0[0]);xl,xr=446.0,479.4;ap=(465.0,-71.0)
    A1=(xl,nl(xl));A2=(xr,nl(xr));wp=lambda t:(N0[0]+(S_[0]-N0[0])*t,N0[1]+(S_[1]-N0[1])*t);ep=lambda t:(S_[0]+(N1[0]-S_[0])*t,S_[1]+(N1[1]-S_[1])*t)
    H1,H2=(xl+3.6,-64.4),wp(.485);G1,G2=(xr+1.0,-61.5),ep(.655)
    small=lambda x,z:[(x-.55,x+.55,z,z+.55,DV),(x-.55,x+.55,z+.95,z+1.5,DV)]
    rm=sty(fr='zt_white',cv=(.125,.25,.375,.5,.625,.75,.875),rh=(.2,),rev=.3,bar=.05,g=(('zt_gl1',3),('zt_gl2',2)))
    with W6(s) as b:
        # west head: the sharp 40 m blade
        LN=math.dist(N0,A1)
        with edge(b,A1,N0): # x runs from the inner corner to the tip
            O=[o for k in range(9) for o in small(LN-6.6,FB(k)+1.6)]+[(1.4,6.6,FB(k)+1.0,FB(k)+3.4,rm) for k in(5,6,7,8)]
            tw(b,0,LN,0,BH,O,lv,rg)
            for k,x in((8,1.2),(8,5.2),(7,5.0),(6,5.3)):acu(b,x,FB(k)+.35)
            text(b,'B区',LN-3.1,0,5.6,.85,'zt_ink','/System/Library/Fonts/STHeiti Medium.ttc')
        LS=math.dist(N0,S_);kh=LS*.485
        with edge(b,N0,S_): # alley side with sunshades; the wall stands as a screen above the roof
            O=street(b,LS,4.2,LS-1.5,tuple(range(3,9)),4.4,5.4,rg=rg,lv=lv)+street(b,LS,4.2,LS-23,(0,1,2),4.4,5.4,rg=rg,lv=lv);tw(b,0,LS,0,BH,O,lv,rg)
        for p,r in((H1,A1),(H2,H1)):
            with edge(b,p,r):L=math.dist(p,r);tw(b,0,L,FB(5) if p==H1 else AR-.1,BH,[(.6,min(L-.5,5.2),FB(k)+1.0,FB(k)+3.4,rm) for k in(5,6,7,8)] if p==H1 else (),lv,rg)
        with edge(b,H2,S_):
            L=math.dist(H2,S_);t=2.6 # broad terracotta top of the alley wall, as the satellite shows
            P=[(0,0),(L,0),(L-t*.35,t*.4),(L-t*1.0,t),(0,t)];b.fill([(x,y,BH) for x,y in P],TE)
            for (x0,y0),(x1,y1) in zip(P[1:],P[2:]+P[:1]):b.face([(x0,y0,AR),(x1,y1,AR),(x1,y1,BH),(x0,y0,BH)],TE)
        b.fill([(*p,BH-.6) for p in(N0,H2,H1,A1)],'roof_mid');b.sweep([N0,H2,H1,A1],[(0,BH),(-.35,BH),(-.35,BH-.6)],TE,True)
        # east head
        LM=math.dist(A2,N1)
        with edge(b,N1,A2):
            O=[(LM-6.4,LM-1.4,FB(k)+1.0,FB(k)+3.4,rm) for k in(5,6,7,8)]+[(LM-6.4,LM-1.4,FB(k)+1.0,FB(k)+3.4,rm) for k in(0,1,2,3,4)]+[o for k in range(9) for o in small(LM-9.3,FB(k)+1.6)];tw(b,0,LM,0,BH,O,lv,rg)
            for k in(6,7,8):acu(b,LM-6.8,FB(k)+.3);acu(b,LM-2.0,FB(k)+.35) if k!=7 else None
        for p,r in((A2,G1),(G1,G2)):
            with edge(b,p,r):L=math.dist(p,r);tw(b,0,L,FB(5) if p==A2 else AR-.1,BH,(),lv,rg)
        b.fill([(*p,BH-.6) for p in(A2,G1,G2,N1)],'roof_mid');b.sweep([A2,G1,G2,N1],[(0,BH),(-.35,BH),(-.35,BH-.6)],TE,True);b.cyl(.85,BH-.6,BH+1.2,'zt_white',488.5,-59.3,14)
        LE=math.dist(S_,N1)
        with edge(b,S_,N1): # street side
            c=LE*.655;O=street(b,LE,1.2,LE-4,tuple(range(0,9)),4.4,5.3,rg=rg,lv=lv);tw(b,0,c,0,AR+.9,[o for o in O if o[1]<c-.1],lv,rg);tw(b,c,LE,0,BH,[o for o in O if o[0]>c+.1],lv,rg)
            # roof-top frame with open bays
            n=5;k=c/n
            for i in range(n+1):x=min(k*i,c-.7);b.box(x,x+.7,0,.7,AR+.9,BH-.9,TE,'bt')
            b.box(0,c,0,.7,BH-.9,BH,TE,'');b.face([(c,.7,AR),(0,.7,AR),(0,.7,AR+.9),(c,.7,AR+.9)],TE);b.face([(0,0,AR+.9),(c,0,AR+.9),(c,.7,AR+.9),(0,.7,AR+.9)],TE)
        # arms of the V: court fronts with ribbon windows between projecting slabs, frame above the terrace
        rb=sty(fr='zt_white',cv=6,rh=(.3,),rev=.15,g=(('zt_gl1',3),('zt_gl2',2)))
        for p,r in((G1,ap),(ap,H1)):
            with edge(b,p,r):
                L=math.dist(p,r);n=max(1,round(L/7));k=L/n;tw(b,0,L,FB(5),AR+.6,[(k*i+.4,k*(i+1)-.4,FB(f)+1.0,FB(f)+3.0,rb) for f in(5,6,7,8) for i in range(n)],lv,rg)
                for f in(6,7,8,9):b.box(-.3,L+.0,-.9,0,FB(f)-.35,FB(f),TE,'n') if lv>=0 else None
                rail(b,[(.1,-.8,AR+.02),(L-.1,-.8,AR+.02)],1.1,'zt_fr',2,2)
                for i in range(n+1):x=min(max(k*i,.3),L-.3);b.box(x-.3,x+.3,-.0,.6,AR+.6,BH-.9,TE,'bt')
                b.box(0,L,0,.6,BH-.9,BH,TE,'');b.face([(L,.3,AR),(0,.3,AR),(0,.3,AR+.6),(L,.3,AR+.6)],TE);b.face([(0,0,AR+.6),(L,0,AR+.6),(L,.3,AR+.6),(0,.3,AR+.6)],TE)
        b.fill([(*p,AR) for p in(H1,H2,S_,G2,G1,ap)],'roof_mid')
        for t in range(5 if lv>0 else 0):b.box(456+t*1.7,457.3+t*1.7,-79.5-t*1.3,-78.4-t*1.3,AR,AR+1.6,'acbox','b')
        # silver teaching block in front of the court, on open parking
        dl=(math.cos(math.radians(3.2)),math.sin(math.radians(3.2)));off=5.6;xw,xe=435.0,481.6;M=lambda x,o:(x-dl[1]*o,nl(x)+dl[0]*o);Ls=(xe-xw)/dl[0];zb=FB(1)-.95;zt=FB(5)-.35
        Ws=sty(fr='zt_frb',cv=(.5,),rh=(.33,),rev=.28,rm='zt_louv',g=(('zt_gl1',2),('zt_gl2',2),('zt_curtw',1)))
        with edge(b,M(xe,off),M(xw,off)): # north front, x from east to west
            n=6;k=(Ls-1.6)/n;O=[];
            for i in range(n):
                for f in(1,2,3,4):
                    for j in(-1.55,0,1.55):x=1.0+k*(i+.5)+j;O.append((x-.46,x+.46,FB(f)+.75,FB(f)+3.2,Ws))
            wl(b,0,Ls,zb,zt,'zt_alu',O,lv,rg)
            if lv>0:
                for z in [zb+1.02*q for q in range(1,18) if zb+1.02*q<zt-.1]:
                    R_=[(0,Ls)]
                    for o in O:
                        if o[2]<z<o[3]:R_=[p for a,c in R_ for p in((a,min(c,o[0])),(max(a,o[1]),c)) if p[1]-p[0]>.02]
                    for a,c in R_:jh(b,a,c,z,'pipe',.012)
                for i in range(n+1):
                    x=1.0+k*i
                    for dx in(-1.3,0,1.3):jv(b,x+dx,zb,zt,'pipe',.012) if 0<x+dx<Ls else None
                for i,f in((5,3),(4,4),(3,4),(2,2),(5,4)):acu(b,1.0+k*(i+.5)+.78,FB(f)+.55)
            b.box(0,Ls,-.0,.9,zt,zt+.03,'zt_louv','')
            # glazed ground floor between red posts, dark parking under it
            with b.at(0,.8,0):
                O=[(1+k*i+.4,1+k*(i+1)-.4,FB(0)+.35,zb-.05,sty(fr='zt_frb',cv=5,rh=(.36,),rev=.05,half=.3,g=_g6)) for i in range(n)];wl(b,0,Ls,1.9,zb,'zt_terra_d',O,lv,rg);b.box(0,Ls,-.35,0,1.75,2.4,'zt_alu','n')
                for i in range(n+1):b.box(1+k*i-.35,1+k*i+.35,-.5,.4,0,zb,TE,'b')
            b.face([(0,.8,1.9),(0,6.5,1.9),(Ls-1.2,6.5,1.9),(Ls-1.2,.8,1.9)],'conc_dark');b.face([(0,6.5,0),(Ls,6.5,0),(Ls,6.5,1.9),(0,6.5,1.9)],'grille');b.face([(Ls-1.6,0,0),(Ls-1.2,0,0),(Ls-1.2,0,zb),(Ls-1.6,0,zb)],TE);b.box(Ls-1.2,Ls,.8,1.15,1.9,zb,'zt_terra_d','ts');b.face([(0,0,zb),(0,.8,zb),(Ls,.8,zb),(Ls,0,zb)],'zt_alu')
            for i in range(1,n):b.box(k*i+.2,k*i+.6,3,3.4,0,1.9,'zt_terra_d','bt')
        with edge(b,M(xw,off),M(xw,0)): # west end: silver edge, red wall, door under a steel canopy at the head of the stairs
            b.face([(0,0,zb),(.95,0,zb),(.95,0,zt),(0,0,zt)],'zt_louv')
            z=FB(0)
            with b.at(0,.5,0):tw(b,.9,off,zb,zt-.6,(),lv,rg)
            b.face([(.95,0,zb),(.95,.5,zb),(.95,.5,zt),(.95,0,zt)],'zt_louv')
            with b.at(0,1.2,0):wl(b,0,off,0,zb,TE,[(3.3,7.6,z,z+2.9,sty(cv=(.25,.5,.75),rh=(.8,),fr='zt_fr',rev=.1,g=(('glass',1),))),(.6,2.6,.9,1.5,DV)],lv,rg)
            b.face([(.9,.5,zb),(.9,1.2,zb),(off,1.2,zb),(off,.5,zb)],TE);b.box(2.2,off,-1.6,.5,zb+.05,zb+.22,'zt_louv','')
            b.box(2.6,off,-.6,1.2,0,z,'zt_plinth','nb');b.box(2.6,2.95,-5.0,-.6,0,z*.62,'zt_plinth','b')
            k=14 if lv>=0 else 3
            for i in range(k-1):b.box(3.0,off,-.6-.33*(i+1)*14/k,-.6-.33*i*14/k,0,z*(1-(i+1)/k),'granite','bn')
            for x in(2.8,off-.25):rail(b,[(x,1.0,z),(x,-.6,z),(x,-5.0,0)],1.0,'zt_frb',4,1.4)
        with edge(b,M(xe,0),M(xe,off)):tw(b,0,off,0,zt-.6,(),lv,rg);b.box(off-.9,off,-.05,0,zb,zt,'zt_louv','nb')
        with edge(b,A2,A1):wl(b,0,math.dist(A2,A1),zt-.8,FB(5)+.1,TE,(),lv,rg)
        with edge(b,M(xe,off),M(xw,off)):b.face([(.03,off,0),(.03,.04,0),(.03,.04,zb),(.03,off,zb)][::-1],'zt_terra_d');b.face([(Ls-1.6,6.5,0),(Ls-1.6,0,0),(Ls-1.6,0,zb),(Ls-1.6,6.5,zb)],'zt_terra_d')
        # roof of the silver block and the dark glass over the triangular atrium
        q=[M(xw+.5,0),M(xe,0),M(xe,off-.32),M(xw+.5,off-.32)];b.fill([(*p,zt-.75) for p in q],'roof_mid');b.sweep([M(xe,off),M(xw,off)],[(0,zt),(-.5,zt),(-.5,zt-.75)],'zt_louv')
        b.fill([(*p,FB(5)+.1) for p in(A1,H1,ap,G1,A2)],'glass_b')
        if lv>0:
            for t in range(1,9):
                x=xl+4+(xr-xl-4)*t/9;y=-64.4+(x-xl-3.6)*(ap[1]+64.4)/(ap[0]-xl-3.6) if x<ap[0] else ap[1]+(x-ap[0])*(G1[1]-ap[1])/(G1[0]-ap[0]);b.box(x-.05,x+.05,y+.1,nl(x),FB(5)+.1,FB(5)+.22,'zt_louv','b')
            for y in(-60.5,-64.5):b.box(xl+4 if y>-62 else 450,480 if y>-62 else 473,y-.05,y+.05,FB(5)+.1,FB(5)+.2,'zt_louv','b')
# ================================================================== small houses and laboratories
BR=dict(MOD,fr='zt_fr',cols=3,sill=.95);GW=dict(GREY,ac=.12);HA=dict(HIGH,fr='zt_fr')
def dianhua(s): # telephone office: hipped east house, low north range, both between trees on the satellite
    s.mass(R(8.7,17.2,-17.7,3.5),[3.8,3.4],'greybrick',GW,('hip',.5,'tile_brown',.7),[('w',-8,'canopy',1.8,2.5)],brk=1.2,str_=(4.4,));s.mass(R(-17.3,8.7,.4,11.5),[3.6,3.2],'greybrick',GW,('flat','roof_mid',.5));s.mass(R(8.7,17.2,3.5,11.5),[3.6],'greybrick',GW,('flat','roof_mid',.4));s.mass(R(17.2,27,-9.5,-5.2),[3.0],'greybrick',SMALL,('flat','roof_pale',.3),pl=.3);s.clutter(R(-16,8,1,11),7.4,5)
def zichan(s):
    s.mass([(-10.3,-8.7),(0,-8.7),(0,-4.8),(15.3,-4.8),(15.3,8.9),(-10.3,8.9)],[3.7,3.4],'greybrick',GW,('flat','roof_mid',.55),[('s',7,'canopy',2,2.6)],str_=(4.2,));s.clutter(R(-9,14,-4,8),7.6,7);s.b.box(-9,-6.5,-6,1,7.6,8.7,'grille','b')
def box954(s):s.mass(R(-6.5,9.7,-11.2,7.5),[3.9,3.4],'orangebrick',BR,('flat','roof_pale',.35),[('s',0,'canopy',2,2.6)]);s.mass(R(9.7,11.2,-4,6),[3.2],'orangebrick',None,('flat','roof_mid',.2),pl=.3);s.ac(8.0,5,7.8,2,'y')
def baowei(s): # security office: long gabled two-storey range, flat west head
    s.mass(R(-18.6,43.4,-8,5.3),[3.6,3.3],'redbrick',dict(BR,cols=2,w=1.6,bay=3.3,ac=.25),('gable',.42,'tile_brown',.6,'x'),[('s',-6,'canopy',2.2,2.6),('s',25,'canopy',2,2.6)],str_=(4.1,));s.mass(R(-31.8,-18.6,-8,5.3),[3.6,3.4],'redbrick',BR,('flat','roof_pale',.6),[('s',-25,'canopy',2.4,2.7)]);s.mass(R(43.4,47.6,-8,5.3),[3.2],'redbrick',SMALL,('flat','roof_mid',.4))
def dongli(s): # power machinery institute: two gabled test halls round a yard with a low glasshouse and sheds
    m='orangebrick'
    s.mass(R(-27.9,-14.5,-18.3,12.2),[7.2],m,HA,('gable',.24,'roof_pale',.5,'y'),[('s',-21,'flush',3,3.4)]);s.mass(R(28.2,42,-18.2,12.2),[7.2],m,HA,('gable',.24,'roof_pale',.5,'y'),[('s',35,'flush',3,3.4)])
    s.mass(R(-14.5,-12,5,12),[3.2],m,SMALL,('flat','roof_mid',.3),pl=.3);s.mass(R(-6,7,-9,5),[3.4],m,BR,('gable',.22,'zt_green',.3,'y'),pl=.3);s.mass(R(13,21,-4,6),[3.3],m,SMALL,('flat','roof_mid',.4),pl=.3);s.clutter(R(13,21,-4,6),3.6,2)
def liangku(s): # underground grain store: red metal roof in the middle, flat brick wings north and south, blue canopy
    m='orangebrick';s.mass(R(-12.4,13,-8,10.4),[5.6],m,dict(HA,h=1.4,sill=3.3),('gable',.26,'roof_rust',.5,'x'),[('w',0,'flush',2.6,3)]);s.mass(R(-12.4,16.5,10.4,19.2),[3.8,3.2],m,BR,('flat','roof_dark',.6));s.mass(R(-12.4,16.5,-26.5,-8),[3.8,3.4],m,BR,('flat','roof_mid',.6),[('s',2,'canopy',2.4,2.7)]);s.clutter(R(-11,15,-25,-9),7.82,8);s.clutter(R(-11,15,11,18),7.62,3)
    b=s.b;b.box(-10,-3,-17.5,-10.5,7.82,9.9,'zt_white','b');plate(b,[(-12.4,-30.4,4.0),(18.6,-30.4,4.0),(18.6,-26.5,4.5),(-12.4,-26.5,4.5)],.08,'paint_blue')
    for i in range(7):b.box(-12.2+i*5.1,-12.05+i*5.1,-30.3,-30.15,0,3.95,'paint_blue','b')
    s.mass(R(-17.5,12.5,19.2,27),[3.6],m,SMALL,('gable',.2,'roof_rust',.3,'x'),pl=.3)
def huanjing(s): # environment laboratories: photo-free walls, roofs from the satellite
    b=s.b;m='zt_render';s.mass(R(-17.6,2.2,-15.2,20),[4.2,3.8,3.8],m,dict(RIB,sm='conc',lint=None,fr='zt_fr',ac=.12),('hip',.13,'roof_olive',.55),[('s',-8,'canopy',3.4,3)],pl=.5,str_=(4.7,8.5))
    s.mass(R(-22,-17.6,-15.2,20),[4.2,3.8],m,dict(CURT,fr='zt_fr'),('flat','roof_mid',.3));b.face([(-22,20,8.85),(-22,-15.2,8.85),(-17.62,-15.2,11.9),(-17.62,20,11.9)],'zt_glroof');b.fill([(-22,-15.2,8.85),(-17.6,-15.2,8.85),(-17.6,-15.2,11.9)],m);b.fill([(-22,20,8.85),(-17.6,20,8.85),(-17.6,20,11.9)][::-1],m)
    for y in range(-15,21,2):b.tube((-22,y,8.9),(-17.65,y,11.95),.05,'steel',4) if s.lv>0 else None
    W=dict(RIB,sm='conc',lint=None,fr='zt_fr')
    s.mass(R(2.2,28.4,3,10.5),[4.2,3.0],m,[W,None],('gable',.22,'zt_white',.4,'x'));s.mass(R(2.2,28.4,10.5,15.7),[4.2],m,W,('flat','roof_mid',.4));s.mass(R(2.2,17.4,15.7,22),[4.2],m,W,('flat','roof_mid',.4));huanold(s);s.mass(R(-25.4,-22,-10.7,22),[3.8],m,dict(SMALL,fr='zt_fr'),('flat','roof_mid',.4))
    if s.lv<0:return
    s.ac(-24.6,-8,4.35,8,'y');s.ac(4,12,4.75,14,'x');s.ac(4,18,4.75,5,'x');s.ac(-10,-18,4.55,7,'x');b.box(12.5,16.5,16.5,20.5,4.7,6.6,'zt_white','b')
def huanold(s):
    """south range of the environment laboratory: painted brick between concrete piers, slab cornice, brick parapet with diamonds, timber pergola (photo 清華大學環境工程實驗樓.jpg)"""
    b,lv,rg=s.b,s.lv,s.rng;br='zt_pbrick';c='zt_conc_g';x0,x1,y0,y1=-22,12.6,-20,-15.2;zc=4.9;zp=5.95;L=x1-x0;n=9;k=(L-2.4)/n
    S=sty(fr='zt_fr',cv=(.25,.5,.75),rh=(.7,),rev=.18,half=.7,cm='zt_curtw');O=[(1.2+k*i+.75,1.2+k*(i+1)-.75,1.45,3.95,S) for i in range(n)]
    with edge(b,(x0,y0),(x1,y0)):
        wl(b,0,L,1.35,zc,br,O,lv,rg);b.box(0,L,-.06,0,0,1.35,c,'nb')
        for i in range(n+1):
            for d in((-.62,.12) if i in(0,n) else (-.25,)):x=1.2+k*i+d;b.box(x,x+.5,-.35,0,.55,zc,c,'n');b.box(x-.06,x+.56,-.42,0,0,.55,c,'nb');[jh(b,x,x+.5,z,y=-.362) for z in(1.5,2.6,3.7)]
        if lv>1:
            for a,e,z0,z1,_ in O:
                for i in range(9):x=a+(e-a)*i/8;b.box(x-.012,x+.012,-.16,-.136,z0,z1,'zt_fr','nbt')
                for z in(z0+.1,(z0+z1)/2,z1-.1):b.box(a-.02,e+.02,-.165,-.13,z-.015,z+.015,'zt_fr','n')
    with edge(b,(x1,y1),(x0,y1)):wl(b,0,L,0,zc,br,(),lv,rg)
    for p,r in(((x1,y0),(x1,y1)),((x0,y1),(x0,y0))):
        with edge(b,p,r):w=math.dist(p,r);wl(b,0,w,1.35,zc,br,[(w/2-1,w/2+1,1.45,3.95,S)],lv,rg);b.box(0,w,-.06,0,0,1.35,c,'nb')
    q=R(x0,x1,y0,y1);b.sweep(q,[(0,zc),(.75,zc),(.75,zc+.38),(.05,zc+.45)],c,True);b.sweep(q,[(.05,zc+.45),(.05,zp-.12)],br,True);b.sweep(q,[(.05,zp-.12),(.12,zp-.12),(.12,zp),(-.3,zp),(-.3,zp-.6)],c,True);b.fill([(x,y,zp-.6) for x,y in q],'roof_mid')
    if lv>0:
        for i in range(n+1):
            x=x0+1.2+k*i;z=(zc+.45+zp-.12)/2
            for h,mm,d in((.27,'zt_wood',.062),(.17,br,.074)):b.face([(x-h,y0-d,z),(x,y0-d,z-h),(x+h,y0-d,z),(x,y0-d,z+h)],mm)
    # pergola
    w='zt_wood';ya,yb=y0-4.6,y0-1.5;m=10;d=(L-2)/m
    if lv<0:b.box(x0+1,x1-1,ya,yb,2.7,2.95,w,'');return
    for i in range(m+1):
        x=x0+1+d*i
        for y in(ya,yb):b.box(x-.09,x+.09,y-.09,y+.09,0,2.95,w,'b')
        if lv>1 and i<m:
            for y in(ya,):
                for z in(2.25,2.7):b.box(x,x+d,y-.03,y+.03,z-.04,z+.04,w,'')
                for j in range(12):u=x+d*j/12;b.tube((u,y-.015,2.26),(u+d/12*1.4,y-.015,2.7),.018,w,4);b.tube((u+d/12*1.4,y+.015,2.26),(u,y+.015,2.7),.018,w,4)
            if i%2==0:b.box(x+.5,x+d-.5,ya+.1,ya+.5,.42,.5,w,'')
            for u in(x+.7,x+d-.7):b.box(u-.06,u+.06,ya+.2,ya+.4,0,.42,w,'bt') if i%2==0 else None
    for y in(ya,yb):b.box(x0+.6,x1-.6,y-.05,y+.05,2.95,3.12,w,'')
    for i in range(4*m+1 if lv>0 else m+1):
        x=x0+1+(L-2)*i/(4*m if lv>0 else m);b.box(x-.035,x+.035,ya-.6,yb+.6,3.12,3.27,w,'')
def baogao(s):s.mass(R(-5.7,8.5,-7.2,4.8),[5.4],'redbrick',dict(HA,w=1.4,h=2.6,sill=1.3,bay=3.2,cols=2,rows=3),('flat','roof_mid',.7,'band',True),[('w',-1,'canopy',2.4,2.8)])
def shuniu(s):s.mass(R(-10.4,7,-4,2.7),[3.6],'greybrick',SMALL,('gable',.5,'tile_grey',.5,'x'),[('s',-2,'flush',1.6,2.4)],pl=.35)
def shed208(s):s.mass(R(-9.1,9.5,-6.2,4.2),[3.6,3.2],'redbrick',dict(BR,ac=.3),('flat','roof_mid',.5),[('s',2,'canopy',2,2.5)],str_=(4.1,));s.clutter(R(-8,8,-5,3),7.4,4);s.mass(R(9.5,13,-5.5,4),[3.0],'redbrick',SMALL,('flat','roof_pale',.3),pl=.3)
def extra():
    b=B('teaching_links');lv,rg=LV,random.Random(5)
    # white glazed bridge from 五教 to 四教 at first-floor level
    x0,x1,y0,y1=206.0,227.0,-139.8,-134.6;z0,z1=3.7,7.3
    with b.at(x0,(y0+y1)/2,0,3.3):
        L=x1-x0;w=(y1-y0)/2
        for r in(0,1):
            with b.at(L if r else 0,w if r else -w,0,180*r):
                b.box(0,L,-.05,.2,z0-.5,z0+.9,'zt_white','');b.box(0,L,-.05,.2,z1-.3,z1+.25,'zt_white','')
                with b.at(0,.08,0):curtain(b,0,L,z0+.9,z1-.3,12,1,0,'zt_gl1','zt_white',.07,.08)
        b.box(0,L,-w,w,z0-.5,z0-.45,'zt_white','');b.face([(0,-w,z1+.2),(L,-w,z1+.2),(L,0,z1+1.0),(0,0,z1+1.0)],'zt_glroof');b.face([(L,w,z1+.2),(0,w,z1+.2),(0,0,z1+1.0),(L,0,z1+1.0)],'zt_glroof')
        for x in(3,10.5,18):
            for y in(-w+.3,w-.3):b.cyl(.2,0,z0-.45,'zt_white',x,y,10,False)
        for i in range(13 if lv>0 else 0):b.tube((L*i/12,-w,z1+.24),(L*i/12,0,z1+1.04),.04,'zt_white',4);b.tube((L*i/12,w,z1+.24),(L*i/12,0,z1+1.04),.04,'zt_white',4)
    # inscribed rock in front of the 六教 stairs
    c=B('liujiao_rock')
    with edge(c,(499.88,-141.71),(515.99,-123.62)):
        with c.at(17.2,-11.2,0):
            sh=[(-2.9,0),(2.95,0),(3.05,.9),(2.5,1.55),(1.3,1.95),(-.1,2.05),(-1.3,1.8),(-2.2,1.25),(-2.75,.6)]
            ly=[(-.62,.90,0),(-.45,1,.0),(.35,.97,0),(.75,.72,0)];rr=random.Random(3);Rg=[[(x*k+rr.uniform(-.08,.08),y+rr.uniform(-.1,.1)*(j>1 and y>-.5),z*k+(rr.uniform(-.07,.07) if z else 0)) for j,(x,z) in enumerate(sh)] for y,k,_ in ly]
            if lv<1:Rg=[Rg[0],Rg[3]]
            c.face(Rg[0],'zt_rock');c.face(Rg[-1][::-1],'zt_rock')
            for u,v in zip(Rg,Rg[1:]):
                for i in range(1,len(sh)):j=(i+1)%len(sh);c.face([u[j],u[i],v[i],v[j]],'zt_rock')
            if lv>0:text(c,'第六教学楼',.35,-.62,.92,.52,'zt_ink',XK);text(c,'裕元楼',1.35,-.62,.42,.44,'zt_ink',XK);[c.box(*q,'zt_seal','n') for q in((-1.75,-1.715,-.63,-.62,.45,1.05),(-1.385,-1.35,-.63,-.62,.45,1.05),(-1.715,-1.385,-.63,-.62,.45,.485),(-1.715,-1.385,-.63,-.62,1.015,1.05))];text(c,'清',-1.55,-.62,.78,.27,'zt_seal',XK);text(c,'华',-1.55,-.62,.52,.27,'zt_seal',XK)
            c.box(-3.6,3.6,-1.5,1.3,0,.12,'granite','b')
    return [b.build(),c.build()]
SPEC={79701097:sanjiao3,79701125:sanjiao12,79700261:sijiao,79701105:wujiao,79701106:liu_a,79701107:liu_c,83690464:liu_b,
 83689879:brd(((481.64,-71.42),(490.03,-78.88),11.0)),83689881:brd(((443.79,-114.02),(451.56,-121.93),10.2)),83689880:liu_link,
 79700258:wennan,84727246:wenbei,80341870:nisha,80716744:huanjing,226670893:baowei,408816988:zichan,408817713:dianhua,937833953:dongli,937833954:box954,937833955:liangku,1067508253:baogao,1113711571:shuniu,1196722208:shed208}
PLAIN.update(zt_seal=((.30,.045,.03),.8,0))
build=zone(SPEC,extra)
