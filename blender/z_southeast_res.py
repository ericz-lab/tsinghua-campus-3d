"""Zone "southeast_res": staff slabs 东1-16 and 南0-13, 南园 canteen, 洁华幼儿园, 科技服务楼, 余维薇楼, 照澜院 nos 7-10 with the bungalow rows behind them, seven 新林院 houses.
Photos: ref/z_southeast_res (東樓 = no 13 from the north-west, 南樓南七樓 = no 7 from the north, 食堂南園 = east front, 照瀾院6/7/9/10, 普吉院); everything else is read off the satellite picture. 'inferred' marks what no photo shows."""
from zkit import *
def _capfoot(b,a,c,r,m,_r=context.ridge):
    """ridge cap with its underside: the edges stand clear of the tiles, from below one looked into the hollow"""
    _r(b,a,c,r,m);a,c=V(a),V(c);d=c-a
    if d.length<.25:return
    t=V((-d.y,d.x,0)).normalized();up=d.cross(t).normalized();up=up if up.z>0 else -up;p,q=t*r*1.15-up*r*.35,-t*r*1.15-up*r*.35;b.face([a+q,a+p,c+p,c+q],m)
ridge=context.ridge=_capfoot
SIZE.update(sr_brick=2,sr_brickd=2,sr_red=2,sr_tile=2,sr_conc=4)
PLAIN.update(sr_concd=((.27,.25,.215),.92,0),sr_joint=((.15,.135,.115),.95,0),sr_link=((.205,.215,.225),.88,0),sr_lift=((.065,.165,.32),.04,.45),sr_steel=((.50,.51,.51),.35,.6),sr_cap=((.60,.61,.60),.45,.3),
  sr_pvc=((.66,.67,.66),.4,0),sr_alu=((.30,.315,.32),.4,.4),sr_old=((.085,.075,.065),.6,.1),sr_brown=((.060,.032,.022),.4,.1),sr_white=((.70,.69,.65),.7,0),sr_soffit=((.52,.50,.45),.85,0),sr_felt=((.215,.215,.195),.95,0),sr_feltd=((.085,.085,.08),.95,0),sr_pale=((.54,.49,.395),.9,0),
  sr_cage=((.115,.075,.05),.6,.2),sr_cagew=((.50,.50,.48),.5,.2),sr_blue=((.025,.06,.25),.45,0),sr_gold=((.72,.42,.06),.4,.4),sr_grand=((.10,.10,.105),.45,0),sr_cream=((.66,.57,.40),.8,0),sr_coral=((.50,.17,.10),.7,0),sr_yellow=((.62,.42,.11),.7,0),sr_green=((.21,.33,.15),.7,0),
  sr_shed=((.20,.28,.42),.5,.15),sr_sheet=((.33,.36,.36),.55,.2),sr_rust=((.27,.155,.105),.6,.2),sr_tan=((.46,.37,.26),.85,0),sr_glassroof=((.12,.33,.37),.12,.1),sr_glasslit=((.62,.72,.74),.15,.1),sr_plate=((.62,.64,.62),.5,0),sr_door=((.05,.055,.055),.45,.2),sr_reddoor=((.105,.022,.016),.45,0),sr_eave=((.11,.105,.095),.7,0),sr_paint=((.50,.49,.45),.85,0),sr_tarp=((.045,.075,.15),.7,0))
HEI='/System/Library/Fonts/STHeiti Medium.ttc'
import glob as _g
_X=_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Xingkai.ttc');XING=_X[0] if _X else '/System/Library/Fonts/Supplemental/Songti.ttc'
# ------------------------------------------------------------------ elementary parts, in the frame of one wall (x along it, -y outside)
def Q(b,x0,x1,z0,z1,m,y=0):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def gl(r):t=r.random();return 'glass_c' if t<.24 else 'glass_b' if t<.45 else 'glass'
def fr(r):t=r.random();return 'sr_pvc' if t<.72 else 'sr_alu' if t<.86 else 'sr_old'
def O(x,z,w,h,**k):
    """opening: centre x, sill z, width, height; c lights, t transom height, f frame, cage/ac chance, s sill, su white surround width, d door"""
    return (x,z,w,h,k)
def cage(b,x0,x1,z0,z1,lv,m,y=0,d=.38):
    n=max(3,int((x1-x0)/(.15 if lv>1 else .3)));t=.011 if lv>1 else .016
    for i in range(n+1):x=x0+(x1-x0)*i/n;Q(b,x-t,x+t,z0,z1,m,y-d)
    for z in((z0,z0+(z1-z0)*.5,z1) if lv>1 else(z0,z1)):b.box(x0,x1,y-d-.012,y-d+.012,z-.014,z+.014,m,'n')
    for x in(x0,x1):
        for z in(z0,z1):b.box(x-.012,x+.012,y-d,y,z-.012,z+.012,m,'nsb')
        if lv>1:
            for u in(.25,.5,.75):b.box(x-.009,x+.009,y-d*u-.009,y-d*u+.009,z0,z1,m,'tb')
def acu(b,x,z,lv,y=0):
    if lv<0:return
    b.box(x-.42,x+.42,y-.42,y-.10,z,z+.56,'acbox','n')
    if lv>0:b.face([(x-.1+.21*math.cos(t*math.pi/4),y-.424,z+.29+.21*math.sin(t*math.pi/4)) for t in range(8)],'grille');b.box(x-.45,x+.45,y-.45,y,z-.05,z,'pipe','n')
def opening(b,o,m,lv,rng,y=0):
    xc,z,w,h,k=o;x0,x1,z1=xc-w/2,xc+w/2,z+h;F=k.get('f') or fr(rng);g=k.get('g') or gl(rng);c=k.get('c',2);t=k.get('t',0);su=k.get('su',0)
    if lv<0:Q(b,x0,x1,z,z1,g,y-.05);return
    r=y+k.get('rev',.13);rm=k.get('rm') or m
    b.face([(x0,y,z),(x0,r,z),(x0,r,z1),(x0,y,z1)],rm);b.face([(x1,r,z),(x1,y,z),(x1,y,z1),(x1,r,z1)],rm);b.face([(x0,r,z1),(x1,r,z1),(x1,y,z1),(x0,y,z1)],rm)
    if k.get('s','sr_conc') and lv>0:b.box(x0-.07,x1+.07,y-.07,r,z-.08,z,k.get('s','sr_conc'),'n')
    else:b.face([(x0,y,z),(x1,y,z),(x1,r,z),(x0,r,z)],rm)
    f=.055;zt=z1-t
    if k.get('d'):
        Q(b,x0,x1,z,z1,F,r)
        for i in range(c):
            a,e=x0+(x1-x0)*i/c+f,x0+(x1-x0)*(i+1)/c-f;Q(b,a,e,z+(1.0 if k['d']==1 else .1),zt-.12,'glass',r-.012)
            if lv>1:b.box((e-.05 if i%2==0 else a),(e if i%2==0 else a+.05),r-.07,r-.012,z+.9,z+1.25,'sr_steel','n')
        if t:Q(b,x0+f,x1-f,zt,z1-f,'glass',r-.012)
        return
    if lv<2:
        Q(b,x0,x1,z,z1,F,r)
        for i in range(c):Q(b,x0+(x1-x0)*i/c+f*.8,x0+(x1-x0)*(i+1)/c-f*.8,z+f,zt-f*(.6 if t else 1),g,r-.012)
        if t:Q(b,x0+f,x1-f,zt+f*.6,z1-f,g,r-.012)
    else:
        Q(b,x0,x1,z,z1,g,r)
        for a,e in((x0,x0+f),(x1-f,x1)):b.box(a,e,r-.05,r,z,z1,F,'nbt')
        for a,e in((z,z+f),(z1-f,z1)):b.box(x0+f,x1-f,r-.05,r,a,e,F,'nwe')
        for i in range(1,c):x=x0+(x1-x0)*i/c;b.box(x-f*.55,x+f*.55,r-.045,r,z+f,(zt if t else z1-f),F,'nbt')
        if t:b.box(x0+f,x1-f,r-.045,r,zt-f*.5,zt+f*.5,F,'nwe')
    if rng.random()<k.get('cage',0):cage(b,x0-.14,x1+.14,z-.12,z1+.1,lv,'sr_cage' if rng.random()<.6 else 'sr_cagew',y)
    elif rng.random()<k.get('ac',0):acu(b,xc+rng.choice((-1,1))*(w*.35),z-.75,lv,y)
def wall(b,x0,x1,z0,z1,m,ops,lv,rng,y=0):
    """wall field with openings; openings above each other must share xc and w"""
    if lv<0 or not ops:
        Q(b,x0,x1,z0,z1,m,y)
        for o in ops:opening(b,o,m,lv,rng,y)
        return
    C={}
    for o in ops:C.setdefault((round(o[0]-o[2]/2,3),round(o[0]+o[2]/2,3)),[]).append(o)
    x=x0
    for (a,c),L in sorted(C.items()):
        if a-x>1e-3:Q(b,x,a,z0,z1,m,y)
        z=z0
        for o in sorted(L,key=lambda o:o[1]):
            if o[1]-z>1e-3:Q(b,a,c,z,o[1],m,y)
            opening(b,o,m,lv,rng,y);z=o[1]+o[3]
        if z1-z>1e-3:Q(b,a,c,z,z1,m,y)
        x=c
    if x1-x>1e-3:Q(b,x,x1,z0,z1,m,y)
def pipe(b,x,z0,z1,lv,m='pipe',y=0):
    if lv>0:b.box(x-.05,x+.05,y-.13,y-.03,z0,z1,m,'b')
def bay(b,a,c,d,zf,H,lv,rng,left=True,right=True,conc='sr_conc',ground=0,cg=.2,cols=None):
    """one storey of an enclosed balcony box: concrete parapet, framed glazing round the front and the free ends"""
    F=fr(rng);g=gl(rng);z0=0 if ground else zf-.12;zs=zf+.92;ze=zf+H-.34;z1=zf+H-.12;t=rng.random();y=-d
    if ground and rng.random()<.25:zs=zf+.35
    Q(b,a,c,z0,zs,conc,y);Q(b,a,c,ze,z1,conc,y);n=cols or max(2,round((c-a)/.85))
    if lv<1:Q(b,a,c,zs,ze,g,y)
    else:
        Q(b,a,c,zs,ze,g,y+.05);tz=ze-.42 if t<.7 else None;f=.032
        if lv==1:top(b,a,c,y,y+.05,zs,conc);b.face([(a,y+.05,ze),(c,y+.05,ze),(c,y,ze),(a,y,ze)],conc)   # sill and lintel up to the glass
        for i in range(n+1):
            x=a+(c-a)*i/n;w=f*1.6 if i in(0,n) else f;x=min(max(x,a+w),c-w)
            if lv>1:b.box(x-w,x+w,y,y+.05,zs,ze,F,'nbt')
            else:Q(b,x-w,x+w,zs,ze,F,y+.02)
        for z,w in((zs+.035,.035),(ze-.035,.035))+(((tz,.03),) if tz else ()):
            if lv>1:b.box(a,c,y-.004,y+.05,z-w,z+w,F,'nwe')
            else:Q(b,a,c,z-w,z+w,F,y+.015)
        if lv>1:b.box(a-.03,c+.03,y-.05,y,zs-.07,zs,conc,'n')
    for e,on in((a,left),(c,right)):
        if not on:continue
        fl=lambda p,m:b.face(p if e==a else p[::-1],m);s=lambda u,v,p,q,m,o=0:fl([(e+(o if e==c else -o),u,p),(e+(o if e==c else -o),u,q),(e+(o if e==c else -o),v,q),(e+(o if e==c else -o),v,p)][::1],m)
        s(y,0,z0,zs,conc);s(y,0,ze,z1,conc);s(y,0,zs,ze,g)
        if lv>0 and d>.5:
            for u in(y+.03,y/2,-.05):s(u-.03,u+.03,zs,ze,F,.012)
            s(y,0,ze-.07,ze,F,.013);s(y,0,zs,zs+.07,F,.013)
            if t<.7:s(y,0,ze-.45,ze-.39,F,.013)
    if lv>0:
        r=rng.random()
        if r<cg:cage(b,a-.04,c+.04,zs-.1,ze+.05,lv,'sr_cage' if rng.random()<.5 else 'sr_cagew',y,.16)
        elif r<cg+.16 and not ground:acu(b,rng.uniform(a+.6,c-.6),zf+.12,lv,y)
def bays(b,a,c,d,n,H,pl,lv,rng,left=True,right=True,conc='sr_conc',cg=.2,topz=None,cols=None):
    """a stack of them with its own little roof"""
    zt=pl+n*H-.12
    if lv<0:
        b.box(a,c,-d,0,0,zt,conc,'nb')
        for k in range(n):Q(b,a+.08,c-.08,pl+k*H+.92,pl+k*H+H-.34,gl(rng),-d-.05)
        return
    for k in range(n):bay(b,a,c,d,pl+k*H,H,lv,rng,left,right,conc,k==0,cg*(2 if k==0 else 1),cols)
    b.box(a-.08,c+.08,-d-.12,0,zt,zt+.12,conc,'n')
def joints(b,L,Z,X,lv,z1,m='sr_joint',y=-.006):
    """dark open joints of large concrete panels"""
    if lv<0:return
    for z in Z:Q(b,0,L,z-.014,z+.014,m,y)
    for x in X:Q(b,x-.014,x+.014,0,z1,m,y)
def numplate(b,x,z,part,num,lv):
    """white plate and the blue street plate of the staff estates (photo 東樓)"""
    if lv<1:return
    b.box(x-.48,x+.48,-.05,0,z+.95,z+1.5,'sr_plate','n');b.box(x-.62,x+.12,-.05,0,z,z+.6,'sr_blue','n');b.box(x+.12,x+.62,-.05,0,z,z+.6,'sr_plate','n')
    if lv>1:text(b,f'{part}{num}',x,-.05,z+1.08,.34,'sr_link',HEI,.01);text(b,'清华大学',x-.25,-.05,z+.36,.15,'sr_plate',HEI,.01);text(b,part+'楼',x-.25,-.05,z+.12,.15,'sr_plate',HEI,.01);text(b,str(num),x+.37,-.05,z+.13,.40,'sr_blue',HEI,.01)
def vents(s,x0,x1,y0,y1,z,n,lv):
    """pairs of small concrete flue heads"""
    if lv<0:return
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n+s.rng.uniform(-.8,.8)
        for y in(y1-1.6,y0+2.6):
            for e in((-.9,.9) if s.rng.random()<.7 else (0,)):s.b.box(x+e-.28,x+e+.28,y-.22,y+.22,z,z+.62,'sr_concd','bt');s.b.box(x+e-.36,x+e+.36,y-.3,y+.3,z+.62,z+.70,'sr_conc','')
def well(b,x,y,w,d,z,lv):
    """light well: raised rim, dark shaft"""
    X0,X1,Y0,Y1=x-w/2,x+w/2,y-d/2,y+d/2;t=.22;zz=z+.75;b.box(X0-t,X1+t,Y0-t,Y1+t,z,zz,'sr_conc','bt')
    if lv<0:top(b,X0-t,X1+t,Y0-t,Y1+t,zz,'sr_feltd');return
    b.fill([(X0-t,Y0-t,zz),(X1+t,Y0-t,zz),(X1+t,Y1+t,zz),(X0-t,Y1+t,zz)],'sr_conc',[[(X0,Y0,zz),(X1,Y0,zz),(X1,Y1,zz),(X0,Y1,zz)]])
    zb=z-5;b.face([(X0,Y0,zb),(X0,Y0,zz),(X0,Y1,zz),(X0,Y1,zb)][::-1],'sr_concd');b.face([(X1,Y0,zb),(X1,Y0,zz),(X1,Y1,zz),(X1,Y1,zb)],'sr_concd');b.face([(X0,Y0,zb),(X1,Y0,zb),(X1,Y0,zz),(X0,Y0,zz)][::-1],'sr_concd');b.face([(X0,Y1,zb),(X1,Y1,zb),(X1,Y1,zz),(X0,Y1,zz)],'sr_concd');top(b,X0,X1,Y0,Y1,zb,'grille')
def lift(b,c,H,n,pl,lv,rng,d0=2.9):
    """blue glass lift tower on a grey rendered landing block (photo 南七樓): x=c, wall at y=0, outside -y"""
    zt=pl+n*H-.15;w=1.45;m='sr_link'
    for sg in(-1,1):   # landing block: side walls with one two-light window per floor and the way in at the bottom
        with b.at(c+sg*w,0 if sg>0 else -d0,0,-90 if sg<0 else 90) if 0 else b.at(c+sg*w,-d0 if sg>0 else 0,0,90 if sg>0 else -90):
            ops=[O(d0*.52,pl+k*H+.55,1.15,1.05,f='sr_pvc',s=None) for k in range(1,n)]
            wall(b,0,d0,0,zt,m,ops,lv,rng)
            if lv>=0:Q(b,.75 if sg>0 else .5,d0-(.5 if sg>0 else .75),0,2.35,'sr_door',-.02)
    Q(b,c-w,c+w,0,zt,m,-d0);top(b,c-w,c+w,-d0,0,zt,'sr_felt')
    if lv>0:b.sweep([(c-w,0),(c-w,-d0),(c+w,-d0),(c+w,0)],[(0,zt-.1),(.09,zt-.1),(.09,zt+.12),(-.12,zt+.12),(-.12,zt)],'sr_concd')
    a,e,y1,y0=c-1.28,c+1.28,-d0-.02,-d0-2.3;Z=pl+n*H+3.0;b.box(a-.06,e+.06,y0-.06,y1,0,.85,m,'nb')
    b.box(a,e,y0,y1,.85,Z,'sr_lift','bt')
    if lv>=0:
        p=.075
        for x in(a,e):b.box(x-p,x+p,y0-p,y0+p,.85,Z,'sr_steel','tb')
        for x in(a,e):b.box(x-p*.8,x+p*.8,y1-p*2,y1,.85,Z,'sr_steel','tb')
        k=int((Z-.85)/1.3)
        if lv>0:
            for i in range(1,k+1):
                z=.85+(Z-.85)*i/(k+1);h=.013;Q(b,a+p,e-p,z-h,z+h,'sr_alu',y0-.015)
                for x,q in((a-.015,[(y0+p,z-h),(y0+p,z+h),(y1,z+h),(y1,z-h)]),(e+.015,[(y1,z-h),(y1,z+h),(y0+p,z+h),(y0+p,z-h)])):b.face([(x,u,v) for u,v in q],'sr_alu')
    v=.24;b.box(a-v,e+v,y0-v,y1+.1,Z+.1,Z+.55,'sr_cap','');b.box(a+.03,e-.03,y0+.03,y1-.03,Z-.02,Z+.12,'sr_old','tb');
    if lv>0:b.box(a-v-.07,e+v+.07,y0-v-.07,y1+.17,Z+.42,Z+.62,'sr_cap','')
def canopy(b,c,w,d,z,lv,board=True,rib=True):
    """stair entrance: ribbed concrete cheek walls and slab with rounded corners, blue notice board"""
    r=.5;P=[(c-w/2,0),(c-w/2,-d+r),(c-w/2+r*.3,-d+r*.3),(c-w/2+r,-d),(c+w/2-r,-d),(c+w/2-r*.3,-d+r*.3),(c+w/2,-d+r),(c+w/2,0)] if lv>0 else [(c-w/2,0),(c-w/2,-d),(c+w/2,-d),(c+w/2,0)]
    b.prism(P,z,z+.55,'sr_conc',True,True)
    if lv<0:return
    if lv>1 and rib:
        for (p,q) in zip(P,P[1:]):
            L=math.dist(p,q);n=int(L/.16)
            with edge(b,p,q):
                for i in range(n):x=L*(i+.5)/n;Q(b,x-.025,x+.025,z+.06,z+.5,'sr_concd',-.006)
    x=c+w/2-1.5;b.box(x,x+1.3,-d+.45,-d+.65,0,z,'sr_conc','bt')
    if board:b.box(x+.12,x+1.18,-d+.40,-d+.45,1.15,1.95,'sr_blue','n');Q(b,x+.2,x+1.1,1.3,1.72,'sr_plate',-d+.394)
def entrance(b,c,lv,y=0,w=1.5,h=2.3):
    Q(b,c-w/2,c+w/2,.15,h,'sr_door',y-.03)
    if lv>0:Q(b,c-w/2+.12,c-.05,1.1,h-.25,'glass',y-.036);Q(b,c+.05,c+w/2-.12,1.1,h-.25,'glass',y-.036);b.box(c-w/2-.3,c+w/2+.3,y-1.0,y,0,.15,'conc','nb')
# ------------------------------------------------------------------ slabs
def slab(num,part,P,brick,end='conc',plate='w',lifts=None,wells=0,pale=(),n=5,H=2.8,pl=.55):
    """P: parts (u0,u1,units,ys,yn,north) along the length, u from the west end; ys/yn wall lines; north: 'bay' projecting glazed bays both sides of the stair, 'strip' stair flush in the wall"""
    def f(s):
        b,lv,rng=s.b,s.lv,s.rng;X0=min(p[0] for p in s.fp);Zr=pl+n*H
        for i,(u0,u1,nu,ys,yn,north) in enumerate(P):
            L=u1-u0;U=L/nu;x0,x1=X0+u0,X0+u1;first,last=i==0,i==len(P)-1;over=.0 if end=='conc' else .5;zp=Zr+(.85 if end=='conc' else .12)
            frame=lambda xs,ops=None:None
            def beams(xa,xb):   # concrete ring beams and columns that frame the brick
                if lv<0:return
                for k in range(1,n):Q(b,xa,xb,pl+k*H-.24,pl+k*H,'sr_conc',-.012)
            def field(xa,xb,wins,colm=True,cg=.28):
                """brick field xa..xb with windows [(xc,w,h,lights)] on each floor"""
                if xb-xa<.05:return
                ops=[O(xc,pl+k*H+.92,w,h,c=c,cage=(.75 if k==0 else cg),ac=.35,t=.36 if h>1.35 and w>1 else 0) for k in range(n) for xc,w,h,c in wins]
                wall(b,xa,xb,0,Zr,brick,ops,lv,rng);beams(xa,xb)
                if colm and lv>=0:
                    for x in(xa+.12,xb-.12):Q(b,x-.12,x+.12,pl,Zr,'sr_conc',-.014)
            # ---- north, x runs from the east end
            with b.at(x1,yn,0,180):
                x=0;bw=3.1
                for j in range(nu):
                    c=U*(j+.5);a,e=U*j,U*(j+1)
                    if north=='bay':
                        w0=c-1.35-bw-a
                        for q0,q1 in((a,a+w0),(e-w0,e)):field(q0,q1,[((q0+q1)/2+(.0 if w0>1.5 else 0),min(.95,w0-.5),1.35,1)] if w0>1.15 else [],False)
                        for q0,q1,l,r in((a+w0,c-1.35,True,True),(c+1.35,e-w0,True,True)):
                            bays(b,q0,q1,1.15,n,H,pl,lv,rng,l,r,cg=.16);Q(b,q0,q1,Zr-.12,Zr,'sr_conc')
                        d=.35;ops=[O(c,pl+k*H-.35,.95,1.05,s=None) for k in range(1,n)]
                        wall(b,c-1.35,c+1.35,0,Zr,'sr_conc',ops,lv,rng,-d)
                        if lv>=0:
                            b.box(c-1.6,c+1.6,-d-.12,2.2,Zr,Zr+2.0,'sr_conc','t');top(b,c-1.6,c+1.6,-d-.12,2.2,Zr+2.0,'sr_felt')   # stair head above the parapet
                        canopy(b,c,4.6,1.95,2.62,lv);entrance(b,c-.35,lv,-d)
                    else:
                        lf=lifts and (lifts is True or j in lifts);wide=U/2-1.4;w1,w2=c-1.4,c+1.4
                        for q0,q1,sg in((a,w1,-1),(w2,e,1)):
                            near,far=(q1,q0) if sg<0 else (q0,q1);WN=[(near+sg*1.0,1.1,1.35,2),(near+sg*2.15,.6,1.35,1)] if wide>4 else [(near+sg*1.0,1.1,1.35,2)]
                            WN.append((far-sg*(1.75 if wide>5 else 1.25),1.5 if wide>5 else 1.2,1.45,2));field(q0,q1,WN,True)
                        if lf:Q(b,w1,w2,0,Zr,'sr_link');lift(b,c,H,n,pl,lv,rng)
                        else:
                            ops=[O(c,pl+k*H-(.40 if k>1 else .0),1.15,1.1 if k>1 else .8,s=None) for k in range(1,n)];d=.12;wall(b,w1,w2,0,Zr,'sr_conc',ops,lv,rng,-d)
                            for sg in(-1,1):xq=c+sg*1.4;b.face([(xq,-d,0),(xq,0,0),(xq,0,Zr),(xq,-d,Zr)][::sg],'sr_conc')
                            canopy(b,c,3.0,1.45,2.55,lv);entrance(b,c-.4,lv,-d)
                    if j:pipe(b,a,.2,Zr,lv)
                if end=='conc':
                    Q(b,0,L,Zr,zp,'sr_conc')
            # ---- south: glazed balcony stacks in pairs at the party walls, windows at the stair axis (inferred; positions from the satellite picture)
            with b.at(x0,ys,0,0):
                bw=min(4.3,U*.29)
                deep=part=='东' and north!='bay'
                for j in range(nu):
                    a,e=U*j,U*(j+1);c=(a+e)/2;g=.35
                    if deep:   # sat: wide projections on the stair axis, narrow ones between
                        hw=min(4.7,U*.31);bays(b,c-hw,c-.12,1.35,n,H,pl,lv,rng,True,False);bays(b,c+.12,c+hw,1.35,n,H,pl,lv,rng,False,True);Q(b,c-.12,c+.12,0,Zr-.0,'sr_conc',-1.45);b.box(c-.12,c+.12,-1.45,0,0,Zr,'sr_conc','nsb')
                        for q0,q1 in((a,c-hw),(c+hw,e)):field(q0,q1,[((q0+q1)/2,min(1.6,q1-q0-.6),1.5,2)])
                        Q(b,c-hw,c+hw,Zr-.12,Zr,'sr_conc')
                    else:
                        for q0,q1,l,r in((a+(g if j==0 else .12),a+g+bw,j==0,True),(e-g-bw,e-(g if j==nu-1 else .12),True,j==nu-1)):bays(b,q0,q1,1.2,n,H,pl,lv,rng,l,r);Q(b,q0,q1,Zr-.12,Zr,'sr_conc')
                        if j==0:Q(b,a,a+g,0,Zr,'sr_conc')
                        else:b.box(a-.12,a+.12,-1.3,0,0,Zr-.02,'sr_conc','nb')
                        if j==nu-1:Q(b,e-g,e,0,Zr,'sr_conc')
                        w=e-a-2*(g+bw);field(a+g+bw,e-g-bw,[(c-w*.25,min(1.7,w*.5-.7),1.5,2),(c+w*.25,min(1.7,w*.5-.7),1.5,2)] if w>4 else [(c,min(1.7,w-.7),1.5,2)])
                if end=='conc':Q(b,0,L,Zr,zp,'sr_conc')
            # ---- ends
            W=yn-ys
            for sd in(0,1):
                other=P[i+(1 if sd else -1)] if (sd and not last) or (not sd and not first) else None
                with b.at(x1 if sd else x0,ys if sd else yn,0,90 if sd else -90):
                    if other:Q(b,-.014,W+.014,0,zp,'sr_conc' if end=='conc' else brick);continue
                    fx=lambda t:t if sd else W-t      # measured from the south corner
                    xw=fx(W*.42);sig=(plate=='e')==bool(sd)
                    if end=='conc':
                        ops=[O(xw,pl+k*H+.75,1.35,1.6,c=3 if k%2 else 2,cage=.9 if k==0 else .1,ac=0,s=None) for k in range(n)]
                        wall(b,0,W,0,zp,'sr_conc',ops,lv,rng)
                        if lv>=0:Q(b,-.014,0,0,zp,'sr_conc');Q(b,W,W+.014,0,zp,'sr_conc')   # covers the edges of the corner columns
                        joints(b,W,[pl+k*H-.12 for k in range(1,n+1)],[W*.23,W*.73] ,lv,zp)
                        if lv>0:
                            for k in range(1,n):   # little ledges under the windows, some with awnings
                                z=pl+k*H+.75;b.box(xw-.95,xw+.95,-.5,0,z-.14,z,'sr_conc','n');b.box(xw-.95,xw+.95,-.5,-.44,z,z+.14,'sr_concd','b');cz=z+1.72
                                if k!=2:b.box(xw-.85,xw+.85,-.45,0,cz,cz+.1,'sr_conc','n')
                                if rng.random()<.5:acu(b,xw+.2,z-.82,lv)
                        if sig:numplate(b,fx(W*.14),pl+2*H-.4,part,num,lv)
                    else:
                        Q(b,-.014,W+.014,0,Zr,brick)   # covers the edges of the corner columns
                        if lv>=0:
                            for k in range(1,n):Q(b,0,W,pl+k*H-.24,pl+k*H,'sr_conc',-.012)
                        if sig:numplate(b,fx(W*.2),pl+2*H+.3,part,num,lv)
                        if lv>0:b.box(fx(W*.8)-.35,fx(W*.8)+.35,-.28,0,1.2,2.2,'sr_plate','n');pipe(b,.25,.2,Zr,lv)
            # ---- roof
            hy=yn-2.6;holes=[];zz=Zr+.12
            if end=='conc':
                t=.2;top(b,x0,x1,ys,yn,zz,'sr_felt') if not wells or north!='bay' and not wells else None
                rim=[(x0,ys),(x1,ys),(x1,yn),(x0,yn)];b.sweep(rim,[(0,zp),(-t,zp),(-t,zz)],'sr_conc',True)
            else:
                rim=[(x0-(over if first else 0),ys-over),(x1+(over if last else 0),ys-over),(x1+(over if last else 0),yn+over),(x0-(over if first else 0),yn+over)]
                b.sweep(rim,[(-over-.05,Zr),(0,Zr),(0,Zr+.30),(-.12,Zr+.30),(-.12,zz)],'sr_conc',True) if lv>=0 else b.sweep(rim,[(-over,Zr),(0,Zr),(0,Zr+.30),(-.2,zz)],'sr_conc',True)
                top(b,rim[0][0]+.1,rim[1][0]-.1,rim[0][1]+.1,rim[2][1]-.1,zz,'sr_felt') if not wells else None
            if wells:
                wx=[x0+U*(j+.5) for j in range(nu)] if north=='bay' else [x0+U*(j+1) for j in range(nu-1)]
                rx0,rx1,ry0,ry1=(x0+.1,x1-.1,ys+.1,yn-.1) if end=='conc' else (rim[0][0]+.1,rim[1][0]-.1,rim[0][1]+.1,rim[2][1]-.1);w,d=2.2,3.2;wy=yn-(3.9 if north=='bay' else 2.6)
                if lv<0:top(b,rx0,rx1,ry0,ry1,zz,'sr_felt')
                else:b.fill([(rx0,ry0,zz),(rx1,ry0,zz),(rx1,ry1,zz),(rx0,ry1,zz)],'sr_felt',[[(x-w/2,wy-d/2,zz),(x+w/2,wy-d/2,zz),(x+w/2,wy+d/2,zz),(x-w/2,wy+d/2,zz)] for x in wx])
                for x in wx:well(b,x,wy,w,d,zz,lv)
            vents(s,x0,x1,ys,yn,zz,nu*2 if not wells else nu,lv) if not wells else [b.box(x-.28,x+.28,ys+2.4,ys+2.9,zz,zz+.65,'sr_concd','b') for j in range(nu) for x in(x0+U*j+1.6,x0+U*j+3.2,x0+U*(j+1)-2.2) if lv>=0]
            if i in pale and lv>=0:top(b,x1-U*.42,x1-.3,ys+.3,yn-.3,zz+.02,'sr_pale')
    return f
def S_(num,L,n,y0,y1,lifts=None,split=None,plate='w',brick='sr_brick',nn=5):
    """南 slabs: brick between concrete beams, projecting concrete eave"""
    ys,yn=y0+1.0,y1-.4
    P=[(0,L,n,ys,yn,'strip')] if not split else [(0,split[0],split[1],ys,yn-.5,'strip'),(split[0],L,n-split[1],ys+.5,yn,'strip')]
    return slab(num,'南',P,brick,'brick',plate,lifts)
SPEC={226668734:S_(0,63.9,4,-4.7,7.1,True),226668733:S_(1,60.3,4,-4.7,7.2,True),226668731:S_(2,65.9,4,-4.3,6.4),226668732:S_(3,68,4,-4.1,6.2),226668735:S_(4,67.4,4,-4.1,6.1),
  226669006:S_(5,79.1,5,-5.4,7.8,True,(47.5,3)),226669003:S_(6,78.9,5,-7.0,4.6,None,(47.5,3)),226669004:S_(7,78.8,5,-5.0,7.6,True,(47.3,3)),226669008:S_(8,62.7,4,-4.6,6.9,True),226669007:S_(9,62.2,5,-4.5,6.7),226669005:S_(10,40,3,-4.3,6.6,None,None,'e'),
  226668898:S_(11,68.4,5,-4.0,7.9,True,None,'e'),226668897:S_(12,68.3,5,-4.7,7.2,True,None,'e'),226668899:S_(13,63.8,5,-3.9,7.9,True,None,'e')}
B_='sr_brickd'
SPEC.update({226669018:slab(11,'东',[(0,38.4,3,-3.2,7.0,'bay'),(38.4,69.2,2,-4.1,5.0,'strip')],B_,wells=1),226669021:slab(13,'东',[(0,38.4,3,-3.2,7.0,'bay'),(38.4,69.2,2,-4.1,5.0,'strip')],B_,wells=1,pale=(0,)),
  226669019:slab(15,'东',[(0,38.0,3,-3.6,6.1,'bay'),(38.0,81,3,-3.6,5.4,'strip')],B_,wells=1),226669020:slab(16,'东',[(0,37.0,3,-3.8,6.1,'bay'),(37.0,87.2,4,-3.8,6.3,'bay')],B_,wells=1),
  226669059:slab(8,'东',[(0,39.5,3,-4.2,6.0,'bay'),(39.5,67.7,2,-3.8,7.1,'bay')],B_,plate='e',wells=1),226669061:slab(9,'东',[(0,51.6,4,-4.3,6.4,'strip')],B_,plate='e',lifts=True,wells=1),
  226669016:slab(6,'东',[(0,35.0,2,-3.3,7.0,'strip'),(35.0,69.0,2,-3.9,6.0,'strip')],B_,plate='e'),226669017:slab(7,'东',[(0,35.0,2,-3.9,7.6,'strip'),(35.0,69.1,2,-4.4,6.8,'strip')],B_,plate='e'),
  226669062:slab(1,'东',[(0,29.5,2,-4.0,7.9,'strip')],B_,plate='e'),226669057:slab(2,'东',[(0,29.5,2,-4.0,7.9,'strip')],B_,plate='e'),226669060:slab(3,'东',[(0,28.5,2,-3.9,7.6,'strip')],B_,plate='e',lifts=True),
  226669063:slab(4,'东',[(0,28.5,2,-3.3,6.8,'strip')],B_,plate='e',lifts=True,pale=(0,)),226669058:slab(5,'东',[(0,28.5,2,-3.9,7.6,'strip')],B_,plate='e',lifts=True,wells=1)})
# ------------------------------------------------------------------ helpers for the single buildings
def ring(b,q,z0,z1,m,ops,lv,rng):
    """walls round a CCW outline; ops(i,L,p,r) -> openings of edge i"""
    for i,(p,r,L) in enumerate(edges(q)):
        with edge(b,p,r):wall(b,0,L,z0,z1,m,ops(i,L,p,r) if ops else [],lv,rng)
def even(L,bay,w,mg=.6):
    n=max(0,int((L-2*mg)/bay+.25)) if L>w+1.2 else 0;u=(L-2*mg)/n if n else 0;return [mg+u*(i+.5) for i in range(n)]
def rows(L,Z,bay,w,h,**k):return [O(x,z,w,h,**k) for x in even(L,bay,w) for z in Z]
def flatroof(b,q,z,m='sr_felt',ph=.6,cop='sr_conc',wm=None,t=.22,lv=1):
    if wm:
        for p,r,L in edges(q):
            with edge(b,p,r):Q(b,0,L,z,z+ph,wm)
    b.fill([(x,y,z+.02) for x,y in q],m);b.sweep(q,[(0,z+ph),(.05,z+ph),(.05,z+ph+.12),(-t,z+ph+.12),(-t,z+.02)] if lv>=0 else [(0,z+ph),(-t,z+ph),(-t,z+.02)],cop,True)
def slabroof(b,q,z,over=.6,m='sr_felt',edgem='sr_feltd',soff='sr_soffit',th=.28,lv=1):
    """thin projecting roof slab"""
    b.sweep(q,[(-.02,z),(over,z),(over,z+th*.45)],soff,True);b.sweep(q,[(over,z+th*.45),(over+.02,z+th*.45),(over+.02,z+th),(over-.15,z+th),(over-.15,z+th-.06)],edgem,True)
    b.push(Matrix());g=big(q,over-.15);b.fill([(x,y,z+th-.06) for x,y in g],m);b.pop()
def big(q,o):
    """outline moved outwards by o"""
    n=len(q);R_=[]
    for i in range(n):
        a,p,c=V(q[i-1]),V(q[i]),V(q[(i+1)%n]);u=(p-a).normalized();v=(c-p).normalized();k=V((u.y,-u.x))+V((v.y,-v.x));k=k*2/max(k.length_squared,.2);R_.append((p.x+k.x*o,p.y+k.y*o))
    return R_
def pitched(s,q,z,slope,tile,over=.5,ax=None,em='sr_eave',wm='sr_brickd'):
    """hip roof over a right-angled outline, or gable (ax) over a rectangle"""
    b=s.b;lv=s.lv
    if ax is None:
        b.sweep(q,[(0,z-.12),(over,z-.10),(over,z+.04),(over-.05,z+.04),(over-.05,z)],em,True);s.P.setdefault(tile,[]).extend([Pitch(R(*r),z,slope,None,over) for r in maxrects(q)])
    else:
        X=[p[0] for p in q];Y=[p[1] for p in q];x0,x1,y0,y1=min(X),max(X),min(Y),max(Y);g=min(over,.35);s.P.setdefault(tile,[]).append(Pitch(R(x0,x1,y0,y1),z,slope,'hghg' if ax=='x' else 'ghgh',over,g))
        H=((y1-y0) if ax=='x' else (x1-x0))/2;e=over*slope;zr=z+e+H*slope
        for sg in(-1,1):
            c=((x1 if sg>0 else x0),(y0+y1)/2) if ax=='x' else ((x0+x1)/2,(y1 if sg>0 else y0));r=(90 if sg>0 else -90) if ax=='x' else (180 if sg>0 else 0)
            with b.at(c[0],c[1],0,r):
                b.face([(-H,0,z),(H,0,z),(H,0,z+e-.02),(0,0,zr-.02),(-H,0,z+e-.02)],wm)
                if lv>=0:
                    for d in(-1,1):
                        A=(d*(H+over),z-.01);C=(0,zr-.01);t=.2;f=[(A[0],-g,A[1]-t),(C[0],-g,C[1]-t),(C[0],-g,C[1]),(A[0],-g,A[1])];b.face(f if d<0 else f[::-1],em);f=[(A[0],-g,A[1]-t),(A[0],0,A[1]-t),(C[0],0,C[1]-t),(C[0],-g,C[1]-t)];b.face(f if d<0 else f[::-1],em)
        for sg in(-1,1):   # eaves board and soffit
            a=((x0-g,y0),(x1+g,y0)) if ax=='x' else ((x1,y0-g),(x1,y1+g))
            if sg>0:a=((x1+g,y1),(x0-g,y1)) if ax=='x' else ((x0,y1+g),(x0,y0-g))
            b.sweep(a,[(0,z-.12),(over,z-.10),(over,z+.03),(over-.05,z+.03),(over-.05,z)],em)
def door1(b,c,lv,z=0,w=.95,h=2.1,m='sr_reddoor',y=0):
    if lv<0:return
    b.box(c-w/2-.07,c+w/2+.07,y-.05,y,z,z+h+.07,m,'nb')
    if lv>0:Q(b,c-w/2+.1,c+w/2-.1,z+.15,z+.9,'sr_old',y-.055);Q(b,c-w/2+.1,c+w/2-.1,z+1.05,z+h-.12,'glass',y-.055)
# ------------------------------------------------------------------ 南园教工食堂 (photo 食堂南園: two-storey east front with the exit door)
def nanyuan(s):
    b,lv,rng=s.b,s.lv,s.rng;W='sr_red';x0,x1,y0,y1=-10.9,13.6,-20.6,13.6;H=7.35
    main=[(5.2,y0+.8),(x1,y0+.8),(x1,y1),(-7.6,y1),(-7.6,3.4),(5.2,3.4)]     # two storeys: north block and the street wing (sat)
    wn=dict(f='sr_brown',s=None,rm='sr_white',rev=.16)
    def pairs(L,zs,h,start=2.0,pitch=3.95):
        P=[];x=start+1.9
        while x+1.8<L-.6:P.append(x);x+=pitch
        return P
    dc=20.6-7.3   # door, measured from the south end of the east front: 7 m from the north corner
    for i,(p,r,L) in enumerate(edges(main)):
        with edge(b,p,r):
            ops=[];SU=[]
            def pair(xm,z,h,n=2,w=1.12,g=.62):
                xs=[xm-(w+g)/2,xm+(w+g)/2] if n==2 else [xm]
                for x in xs:ops.append(O(x,z,w,h,c=1,**wn))
                SU.append((xs[0]-w/2-.24,xs[-1]+w/2+.24,z-.26,z+h+.2,xs,w,z,h))
            if i==1:
                dc=L-6.6
                pair(L-4.35,4.68,1.95,1);[pair(dc-1.05-3.95*j,4.68,1.95) for j in range(int((dc-3)/3.95)+1)]
                pair(L-4.2,1.15,1.6,1,.95);pair(dc-2.2,1.15,1.6,1,.95);[pair(dc-4.85-3.95*j,1.15,1.6) for j in range(int((dc-7)/3.95)+1)]
            elif L>9:
                for j in range(int((L-1.5)/3.95)):
                    c=(L-3.95*int((L-1.5)/3.95))/2+3.95*(j+.5);pair(c,4.68,1.95);pair(c,1.15,1.6)
            elif L>5:pair(L/2,4.68,1.95)
            # brick with the openings; white plaster surrounds stand 3 cm proud
            wall(b,0,L,0,H,W,[(o[0],o[1],o[2],o[3],dict(o[4],c=1)) for o in ops] if lv<0 else [],lv,rng) if lv<0 else None
            if lv>=0:
                C={};X=sorted({0,L}|{e for u in SU for e in u[:2]})
                for a,c in zip(X,X[1:]):
                    z=0
                    for u in sorted((u for u in SU if u[0]<(a+c)/2<u[1]),key=lambda u:u[2]):Q(b,a,c,z,u[2],W);z=u[3]
                    Q(b,a,c,z,H,W)
                for a,c,z0,z1,xs,w,z,h in SU:
                    d=-.035;wall(b,a,c,z0,z1,'sr_white',[O(x,z,w,h,c=1,**wn) for x in xs],1 if lv else 0,rng,d)
                    if lv>0:
                        for f in([(a,0,z0),(a,d,z0),(a,d,z1),(a,0,z1)],[(c,0,z0),(c,d,z0),(c,d,z1),(c,0,z1)][::-1],[(a,d,z1),(c,d,z1),(c,0,z1),(a,0,z1)],[(a,0,z0),(c,0,z0),(c,d,z0),(a,d,z0)]):b.face(f,'sr_white')
                        for x in xs:   # fixed light over and under the casements
                            for zz in(z+h*.28,z+h*.73):b.box(x-w/2,x+w/2,.05,.12,zz-.035,zz+.035,'sr_brown','nwe')
                            b.box(x-.04,x+.04,.055,.12,z+h*.28,z+h*.73,'sr_brown','nbt')
                if L>5:
                    for x in(.45,L-.45):b.box(x-.45,x+.45,-.14,0,0,H,W,'nbt') if i in(1,) else None
            if i==1:
                # white portal, dark steel, brown doors, gold lettering on a frame
                w,h,pz=1.42,3.62,.45;b.box(dc-w-.02,dc-w+.32,-.75,0,0,h,'sr_white','nbt');b.box(dc+w-.32,dc+w+.02,-.75,0,0,h,'sr_white','nbt');b.box(dc-w-.02,dc+w+.02,-.75,0,h-.42,h,'sr_white','n')
                a,c=dc-w+.32,dc+w-.32;Q(b,a,c,pz,h-.42,'sr_brown',-.25);b.box(a,c,-.75,-.25,0,pz,'sr_grand','nb')
                if lv>=0:
                    zt=2.95;Q(b,a+.07,c-.07,zt+.07,h-.5,'glass',-.262)
                    for u,v in((a+.07,a+.33),(c-.33,c-.07),(a+.45,dc-.06),(dc+.06,c-.45)):Q(b,u,v,pz+.12,1.62,'glass',-.262);Q(b,u,v,1.74,zt-.08,'glass',-.262)
                    for k in range(3):b.box(dc-w-.1-.3*k,dc+w+.1+.3*k,-1.05-.33*k,-.75,.15*(2-k) if 0 else 0,.45-.15*k,'sr_grand','nb')
                    if lv>0:
                        for x in(dc-.1,dc+.1):b.box(x-.02,x+.02,-.33,-.27,1.35,1.75,'sr_steel','n')
                if lv>0:
                    for x,ch in((dc-.72,'南'),(dc+.72,'园')):
                        text(b,ch,x,-.48,h+.16,.56,'sr_gold',XING,.05)
                        for e in(-.21,.21):b.box(x+e-.012,x+e+.012,-.46,-.435,h,h+.62,'sr_old','b')
                        for z in(h+.12,h+.62):b.box(x-.21,x+.21,-.46,-.435,z-.012,z+.012,'sr_old','')
                    b.box(L-.95,L-.5,-.35,-.14,3.75,4.0,'sr_old','')
    slabroof(b,main,H,.75,'sr_felt',lv=lv)
    if lv>=0:   # three smoke domes on the north block, plant (sat)
        for i in range(3):
            b.push(Matrix.Translation((2.3+i*3.3,8.6,H+.2))@Matrix.Diagonal((1.05,1.9,1,1)));b.lathe([(1,0),(.95,.5),(.75,.85),(.4,1.05),(0,1.12)],'sr_pvc',12);b.pop()
        for x,y in((-5,9),(9,0),(10,-6),(9.4,-14)):s.ac(x,y,H+.22,2)
    # single-storey kitchens filling the yard and the west strip
    def low(q,h,m,rm='sr_felt',ops=True):
        ring(b,q,0,h,m,(lambda i,L,p,r:rows(L,[1.1],3.2,1.3,1.4,cage=.4)) if ops else None,lv,rng);flatroof(b,q,h,rm,.25,'sr_conc',m,lv=lv)
    low([(-7.6,-8.0),(5.2,-8.0),(5.2,3.4),(-7.6,3.4)],3.9,W);low([(-2.6,-19.6),(5.2,-19.6),(5.2,-8.0),(-2.6,-8.0)],3.7,W,'sr_pale');low([(x0,2.2),(-7.6,2.2),(-7.6,12.6),(x0,12.6)],3.3,'sr_paint','sr_felt')
    if lv>=0:
        for x,y,w,d,h in((-5,-1,3.2,1.6,1.1),(1,1.2,2.2,3.2,1.5),(3.2,-4,2,2,1.2),(-1,-6,4.5,1.2,.9)):b.box(x-w/2,x+w/2,y-d/2,y+d/2,3.92,3.92+h,'sr_steel','b')
        for x in(-.4,3.0):b.box(x-1.9,x+1.9,-11.2,-9.4,3.72,4.5,'sr_pvc','b')
        b.box(1.6,2.3,.6,1.3,3.92,8.6,'sr_steel','b')
import b_staff_canteens as _sc   # 南园 rebuilt from photographs (nanyuan above is the old version)
SPEC[226629272]=_sc.nanyuan
def loc(s,x,y):A=math.radians(s.A);dx,dy=x-s.cx,y-s.cy;return dx*math.cos(A)+dy*math.sin(A),-dx*math.sin(A)+dy*math.cos(A)
def arc(cx,cy,r,a0,a1,n):return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def sideof(p,r):
    dx,dy=r[0]-p[0],r[1]-p[1];return ('s' if dx>0 else 'n') if abs(dx)>abs(dy) else ('e' if dy>0 else 'w')
# ------------------------------------------------------------------ 洁华幼儿园 (outlines and roofs from the satellite picture; storeys, colours and windows inferred)
ACC=('sr_coral','sr_yellow','sr_green')
def kblock(s,q,n,H=3.4,pl=.45,skip=lambda p,r:False,ph=.75,roofm='sr_felt',z0=0,bay=3.6,ww=2.3,acc=True,hall=False):
    """rendered block: white floor bands, wide white windows, a few coloured fields under them"""
    b,lv,rng=s.b,s.lv,s.rng;Z=pl+n*H
    for i,(p,r,L) in enumerate(edges(q)):
        with edge(b,p,r):
            if skip(p,r) or L<1.1:Q(b,0,L,z0,Z+ph,'sr_cream');continue
            xs=even(L,bay,ww) or [L/2];w=ww if L>ww+1 else L-.7 if L>2 else L-.42
            ops=[O(x,pl+k*H+(.75 if not hall else 1.2),w,1.9 if not hall else 2.6,c=3 if w>1.6 else 2,t=.55,f='sr_pvc',s='sr_white') for x in xs for k in range(n)]
            wall(b,0,L,z0,Z+ph,'sr_cream',ops,lv,rng)
            if lv>0 and acc:
                for x in xs:
                    for k in range(n):
                        if (int(x*7)+k*2+i)%3==0:Q(b,x-w/2,x+w/2,pl+k*H+.08,pl+k*H+.66,ACC[(k+int(x))%3],-.012)
            if lv>0 and L>8:pipe(b,.3,.1,Z,lv,'sr_pvc')
    if lv>=0:
        for k in range(1,n+1):b.sweep(q,[(0,pl+k*H-.2),(.05,pl+k*H-.18),(.05,pl+k*H+.02),(0,pl+k*H+.04)],'sr_white',True)
        b.sweep(q,[(.05,z0),(.05,pl-.05),(0,pl)],'sr_link',True)
    flatroof(b,q,Z,roofm,ph,'sr_white',None,lv=lv);return Z
def kentry(b,c,w,lv,h=3.0,d=2.2):
    """glazed entrance under a white canopy"""
    if lv<0:return
    b.box(c-w/2-.6,c+w/2+.6,-d,0,h,h+.3,'sr_white','n');Q(b,c-w/2,c+w/2,.3,h-.15,'sr_pvc',-.03)
    for i in range(4):x=c-w/2+w*(i+.5)/4;Q(b,x-w/8+.05,x+w/8-.05,.4,2.4,'glass',-.045);Q(b,x-w/8+.05,x+w/8-.05,2.48,h-.22,'glass',-.045)
    for k in(0,1):b.box(c-w/2-.4,c+w/2+.4,-1.3-.33*k,0,.15*(1-k),.15*(2-k),'granite','nb')
    for e in(-1,1):b.cyl(.09,0,h,'sr_white',c+e*(w/2+.35),-d+.2,8,False)
def kinderA(s):   # north-west house round the play yard: pale-roofed class bar, stair and hall block, covered way to the main house
    b,lv,rng=s.b,s.lv,s.rng;q=[(-50.8,19.9),(1.1,19.9),(1.1,31.9),(-50.8,31.9)];Z=kblock(s,q,3,skip=lambda p,r:sideof(p,r)=='e' and p[0]>0,roofm='sr_pale')
    with b.at(-50.8,19.9,0,0):   # white access balconies on the yard side (the pale line on the picture)
        for k in range(3):
            z=.45+(k+1)*3.4
            b.box(.2,51.7,-1.5,0,z-.22,z,'sr_white','n')
            if lv>=0 and k<2:
                b.box(.2,51.7,-1.48,-1.43,z+1.0,z+1.06,'sr_white','')
                for i in range(int(51.5/(.22 if lv>1 else .5 if lv else 2.4))+1):x=.25+i*(.22 if lv>1 else .5 if lv else 2.4);Q(b,x-.015,x+.015,z,z+1.0,'sr_white',-1.46)
        if lv>=0:
            for i in range(11):b.box(.2+5.13*i,.42+5.13*i,-1.5,-1.28,0,.45+3*3.4-.2,'sr_white','bt')
    c=[(1.1,4.0),(2.0,-.8),(4.6,-5.4),(8,-7.6),(11,-8.3),(18.9,-8.3),(18.9,32),(1.1,32),(1.1,19.9)]
    if lv>0:c=arc(11,1.7,9.9,180,270,8)+[(18.9,-8.3),(18.9,32),(1.1,32),(1.1,19.9)]
    kblock(s,c,3,skip=lambda p,r:sideof(p,r)=='w' and p[1]>25,bay=3.8)
    zt=.45+10.2
    ring(b,[(9.0,-5),(18.2,-5),(18.2,24.5),(9.0,24.5)],zt,zt+3.0,'sr_cream',lambda i,L,p,r:[O(x,zt+1.4,1.5,1.0,f='sr_pvc') for x in even(L,4.2,1.5)],lv,rng);flatroof(b,[(9.0,-5),(18.2,-5),(18.2,24.5),(9.0,24.5)],zt+3.0,'sr_felt',.4,'sr_white','sr_cream',lv=lv)
    if lv>=0:b.box(2.6,6.8,25.5,30.5,zt,zt+.9,'sr_glasslit','b');s.ac(2.8,12,zt+.02,3,'y');s.ac(3,3,zt+.02,2)
    # covered way
    P=[(16.0,-31),(21.5,-31),(21.5,-26.3),(19.1,-26.3),(18.9,-8.3),(15.9,-8.3)];ring(b,P,0,3.7,'sr_cream',lambda i,L,p,r:[O(x,.8,1.9,2.0,c=3,f='sr_pvc') for x in even(L,2.6,1.9)] if L>7 else [],lv,rng);flatroof(b,P,3.7,'sr_felt',.3,'sr_white','sr_cream',lv=lv)
    with b.at(18.9,6,0,90):kentry(b,6,4.4,lv)
def kinderB(s):   # main house: bar with three small round bays, quarter ring, east bar, long wing with the round-ended hall
    b,lv,rng=s.b,s.lv,s.rng;na=12 if lv>0 else 6
    bar=[(-51.4,8.7),(-44.6,8.7),(-44.6,6.1),(-34.1,6.1),(-34.1,4.0),(-15.8,4.0),(-15.8,1.3),(-.9,1.3),(-.9,20.8),(-33.6,20.8),(-33.6,24.3),(-51.4,24.3)]
    Z=kblock(s,bar,3,skip=lambda p,r:p[0]>-1 and r[0]>-1)
    for x,y in((-46.9,8.7),(-34.1,5.2),(-19.6,4.0)):   # round bays with bands of windows
        r=2.1;n=14 if lv>0 else 8
        for k in range(3):
            z=.45+k*3.4;b.lathe([(r,z-(.45 if k==0 else 0)),(r,z+.8),(r-.04,z+.8)],'sr_cream',n,x,y,180,360);b.lathe([(r-.04,z+.8),(r-.04,z+2.7)],'glass_b',n,x,y,180,360,smooth=False);b.lathe([(r-.04,z+2.7),(r,z+2.7),(r,z+3.4)],'sr_cream',n,x,y,180,360)
            if lv>0:
                for i in range(n+1):
                    a=math.radians(180+180*i/n);b.box(x+r*math.cos(a)-.035,x+r*math.cos(a)+.035,y+r*math.sin(a)-.035,y+r*math.sin(a)+.035,z+.8,z+2.7,'sr_pvc','bt')
                b.lathe([(r,z+3.2),(r+.05,z+3.22),(r+.05,z+3.42),(r,z+3.44)],'sr_white',n,x,y,180,360)
        b.lathe([(r,Z),(r,Z+.75),(r-.2,Z+.75),(r-.2,Z+.02),(0,Z+.02)],'sr_white',n,x,y,180,360)
        for e in(-1,1):pass
    cx,cy=-1.,28.;inn=arc(cx,cy,12.4,-18,-89.5,na);out=arc(cx,cy,26.5,-72.5,-36,na);rg=[(-.9,1.3+0),(4.1,8.3)][:0]+[(-.9,8.0),(4.1,8.3)]+out+[(21.6,19.9),(16.1,22.0)]+inn[:-1]+[(-.9,15.6)]
    if area(rg)<0:rg=rg[::-1]
    kblock(s,rg,3,skip=lambda p,r:p[0]<-.5 and r[0]<-.5 or (p[0]>20 and r[0]>20 and max(p[1],r[1])>13),bay=2.4,ww=1.9)
    e3=[out[-1],(24.8,9.0),(31.7,8.6),(31.7,5.5),(38.7,5.4),(38.7,19.9),(21.6,19.9)];kblock(s,e3,3,skip=lambda p,r:p[0]<22 and r[0]<22 or min(p[0],r[0])>38.6)
    kblock(s,[(38.7,5.4),(45.8,5.2),(45.8,2.4),(55,2.4),(55,15.4),(44.5,15.7),(44.4,19.9),(38.7,19.9)],2,skip=lambda p,r:p[0]<39 and r[0]<39,roofm='sr_feltd')
    # wing to the south: two storeys, one-storey middle with a glazed court, hall with the round end
    kblock(s,[(-9.8,-14.3),(-1.0,-14.3),(-1.0,1.3),(-9.8,1.3)],2,skip=lambda p,r:sideof(p,r) in'n')
    mid=[(-18.6,-43),(-1.5,-43),(-1.1,-14.3),(-9.8,-14.3),(-18.4,-23)];kblock(s,mid,1,3.6,skip=lambda p,r:sideof(p,r) in'sn' and p[1]<-40)
    zt=.45+3.6
    x0,x1,y0,y1=-9.6,-3.2,-38,-22;b.box(x0,x1,y0,y1,zt,zt+1.2,'sr_white','bt')
    b.face([(x0,y0,zt+1.2),(x1,y0,zt+1.2),(x1,(y0+y1)/2,zt+3.0),(x0,(y0+y1)/2,zt+3.0)],'sr_glassroof');b.face([(x1,y1,zt+1.2),(x0,y1,zt+1.2),(x0,(y0+y1)/2,zt+3.0),(x1,(y0+y1)/2,zt+3.0)],'sr_coral')
    for x,f in((x0,1),(x1,-1)):b.face([(x,y1,zt+1.2),(x,y0,zt+1.2),(x,(y0+y1)/2,zt+3.0)][::f],'sr_white')
    if lv>0:
        for i in range(6):x=x0+(x1-x0)*i/5;b.tube((x,y0,zt+1.25),(x,(y0+y1)/2,zt+3.05),.05,'sr_pvc',4)
    hall=[(-18.8,-43)]+arc(-10.3,-58.6,8.5,180,360,14 if lv>0 else 8)+[(-1.8,-43)];kblock(s,hall,2,3.4,skip=lambda p,r:sideof(p,r)=='n',bay=2.9,ww=1.7)
    if lv>0:   # free rim round the end (light ring on the picture)
        P=arc(-10.3,-58.6,9.5,180,360,14);b.sweep(P,[(0,6.5),(.3,6.5),(.3,6.8),(0,6.8),(0,6.5)],'sr_white')
        for p in P[::2]:b.cyl(.1,0,6.5,'sr_white',p[0]*1+.0,p[1],8,False)
    with b.at(-1.0,-14.3,0,90):kentry(b,8,4.8,lv)
def kinderC(s):q=[(-26.8,-5.8),(9.2,-5.8),(9.2,-10.8),(21.5,-10.8),(21.5,5.0),(9.2,5.0),(9.2,7.8),(-26.8,7.8)];kblock(s,q,2,roofm='sr_pale');s.clutter([(-25,-4),(8,-4),(8,6),(-25,6)],8.0-.7,3) if s.lv>=0 else None
def kinderD(s):   # low hall with one glazed gable roof across it, single-storey bar to the east
    b,lv,rng=s.b,s.lv,s.rng;q=[(-15.9,-21.6),(-1.8,-21.6),(-1.8,23.2),(-15.9,23.2)];kblock(s,q,1,5.0,hall=True,bay=4.2);q2=[(-1.8,-21.6),(25.7,-21.6),(25.7,-13.1),(-1.8,-13.1)];kblock(s,q2,1,3.4,skip=lambda p,r:sideof(p,r)=='w')
    _,y=loc(s,176,-822.4);z=5.45;x0,x1,h=-16.6,-1.1,3.0
    for sg,m in((-1,'sr_glasslit'),(1,'sr_glassroof')):
        f=[(x0,y+sg*5.4,z+.75),(x1,y+sg*5.4,z+.75),(x1,y,z+h),(x0,y,z+h)];b.face(f if sg<0 else f[::-1],m);b.face([(p[0],p[1],p[2]-.03) for p in (f[::-1] if sg<0 else f)],m)
        if lv>0:
            for i in range(11):x=x0+(x1-x0)*i/10;b.tube((x,y+sg*5.4,z+.78),(x,y,z+h+.03),.045,'sr_pvc',4)
    for x,f in((x0,1),(x1,-1)):b.face([(x,y+5.4,z+.75),(x,y-5.4,z+.75),(x,y,z+h)][::f],'sr_glassroof');b.face([(x+f*.03,y+5.35,z+.75),(x+f*.03,y-5.35,z+.75),(x+f*.03,y,z+h-.03)][::-f],'sr_glassroof')
def office(s):   # 办公楼: two storeys, pale tiled hip roof (sat)
    b,lv,rng=s.b,s.lv,s.rng;q=[(-12.4,-7.6),(18.7,-7.6),(18.7,5.0),(-12.4,5.0)]
    def ops(i,L,p,r):
        E=rows(L,[1.15,4.55],3.3,1.6,1.7,c=2,t=.45,f='sr_pvc')
        return [o for o in E if not(i==0 and abs(o[0]-15.5)<1.7 and o[1]<3)]
    ring(b,q,0,7.0,'sr_cream',ops,lv,rng);b.sweep(q,[(0,3.6),(.06,3.62),(.06,3.85),(0,3.87)],'sr_white',True) if lv>=0 else None;pitched(s,q,7.0,.5,'sr_tile',.7)
    with b.at(-12.4,-7.6,0,0):kentry(b,15.5,2.8,lv,2.9,1.8)
SPEC.update({1060190347:kinderA,1060190345:kinderB,1060190346:kinderC,1060190344:kinderD,1060190348:office})
# ------------------------------------------------------------------ 科技服务楼, 余维薇楼, market hall (roofs from the satellite picture, walls inferred)
def keji(s):   # the outline in OSM lies 5 m too far east; the roofs are placed where the picture shows them
    b,lv,rng=s.b,s.lv,s.rng;(x0,_),(x1,_)=loc(s,309.8,-658),loc(s,321.0,-658);_,yn=loc(s,315,-640.0);_,ym=loc(s,316,-673.0);_,ys=loc(s,317,-690.6);_,yk=loc(s,317,-678.0)
    H=3.5;n=4;pl=.6;q=[(x0,ym),(x1,ym),(x1,yn),(x0,yn)];Z=pl+n*H
    def ops(i,L,p,r):
        if L>20:
            E=[O(x,pl+k*H+.95,1.9,1.85,c=3,t=.5,f='sr_alu',ac=.12) for x in even(L,3.3,1.9) for k in range(n)];return [o for o in E if not(i==1 and o[1]<3 and abs(o[0]-L*.5)<3.0)]
        return [O(L/2,pl+k*H+.95,1.6,1.85,c=2,t=.5,f='sr_alu') for k in range(n)]
    ring(b,q,0,Z,'tile_beige',ops,lv,rng);flatroof(b,q,Z,'sr_felt',.9,'sr_conc','tile_beige',lv=lv)
    if lv>=0:
        for k in range(1,n):b.sweep(q,[(0,pl+k*H-.1),(.05,pl+k*H-.08),(.05,pl+k*H+.14),(0,pl+k*H+.16)],'sr_white',True)
        b.sweep(q,[(.06,0),(.06,pl-.05),(0,pl)],'granite',True);s.head(x0+1.5,x0+5.5,yn-8,yn-3,Z,2.8,'tile_beige','sr_felt')
        for y in(yn-14,yn-27):b.box(x0-1.1,x0,y-1.7,y+1.7,0,Z-1.2,'sr_conc','eb')
    with b.at(x1,ym,0,90):
        c=(yn-ym)/2;kentry(b,c,4.2,lv,3.3,2.6)
    q2=[(x0,ys),(x1+4.4,ys),(x1+4.4,yk),(x0,yk)];ring(b,q2,0,7.4,'tile_beige',lambda i,L,p,r:[O(x,z,2.1,1.9,c=3,t=.5,f='sr_alu') for x in even(L,3.4,2.1) for z in(1.2,4.8)],lv,rng);flatroof(b,q2,7.4,'sr_felt',.7,'sr_conc','tile_beige',lv=lv);s.clutter([(x0+1,ys+1),(x1+3,ys+1),(x1+3,yk-1),(x0+1,yk-1)],7.4,4) if lv>=0 else None
    lx=[(x0+4,ym-5.1),(x0+8,ym-5.1),(x0+8,ym+.0),(x0+4,ym)];ring(b,[(x0+4,yk),(x0+8,yk),(x0+8,ym),(x0+4,ym)],0,3.4,'tile_beige',None,lv,rng);top(b,x0+4,x0+8,yk,ym,3.4,'sr_felt')
def yuweiwei(s):   # long two-storey house under a tiled gable, cross wing to the south, terrace in the corner
    b,lv,rng=s.b,s.lv,s.rng;f=lambda x,y:loc(s,x,y);x0,_=f(252.6,-424);x1,_=f(282.6,-424);_,y1=f(267,-415.6);_,y0=f(267,-431.0);w0,_=f(270.8,-431);w1,_=f(281.8,-431);_,yw=f(276,-441.5);z=6.6
    P=[(x0,y0),(w0,y0),(w0,yw),(w1,yw),(w1,y0),(x1,y0),(x1,y1),(x0,y1)]
    def ops(i,L,p,r):
        E=rows(L,[1.1,4.2],3.1,1.6,1.65,c=2,t=.45,f='sr_brown');return [o for o in E if not(i==2 and o[1]<3 and abs(o[0]-L/2)<2.1)]
    ring(b,P,0,z,'greybrick',ops,lv,rng);pitched(s,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,.55,'sr_tile',.6,'x',wm='greybrick');pitched(s,[(w0,yw),(w1,yw),(w1,y0+2),(w0,y0+2)],z,.55,'sr_tile',.6,'y',wm='greybrick')
    if lv>=0:b.sweep(P,[(0,3.45),(.05,3.47),(.05,3.7),(0,3.72)],'sr_conc',True);b.sweep(P,[(.06,0),(.06,.45),(0,.5)],'granite',True)
    q=[(x0,y0-4.6),(x0+9.5,y0-4.6),(x0+9.5,y0),(x0,y0)];ring(b,q,0,3.3,'greybrick',lambda i,L,p,r:[O(x,.9,2.2,1.9,c=3,f='sr_brown') for x in even(L,3,2.2)] if i<2 else [],lv,rng);flatroof(b,q,3.3,'sr_felt',.5,'sr_conc','greybrick',lv=lv)
    with b.at(w0,yw,0,0):kentry(b,(w1-w0)/2,2.8,lv,3.0,2.0)
def market(s):   # ribbed metal gable hall with flat lean-tos on the south and east
    b,lv,rng=s.b,s.lv,s.rng;f=lambda x,y:loc(s,x,y);x0,_=f(257.2,-358);x1,_=f(276.4,-358);_,y1=f(266,-348.2);_,y0=f(266,-367.6);q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];W='sr_paint'
    ring(b,q,0,4.6,W,lambda i,L,p,r:rows(L,[2.2],3.8,2.0,1.5,c=3,f='sr_alu'),lv,rng);pitched(s,q,4.6,.27,'sr_rust',.45,'x','sr_steel',W)
    if lv>0:
        Y=(y0+y1)/2;h=.45*.27
        for i in range(24):
            x=x0-.2+(x1-x0+.4)*i/23
            for sg in(-1,1):
                a=(x,(y0-.45) if sg<0 else (y1+.45),4.63);c=(x,Y,4.63+((y1-y0)/2+.45)*.27);b.tube(a,c,.03,'sr_rust' if i%4 else 'sr_plate',4)
    x2,_=f(286,-360);_,ys=f(270,-379);q2=[(x0,ys),(x2,ys),(x2,y1-6),(x1,y1-6),(x1,y0),(x0,y0)]
    def ops(i,L,p,r):return [O(x,.15,2.6,2.5,c=4,d=2,t=.5,f='sr_alu') if i==0 else O(x,1.1,1.6,1.5,f='sr_pvc') for x in even(L,3.9,2.6 if i==0 else 1.6)] if L>4 and i in(0,1) else []
    ring(b,q2,0,3.6,W,ops,lv,rng);flatroof(b,q2,3.6,'sr_felt',.35,'sr_conc',W,lv=lv);s.clutter(q2,3.62,5) if lv>=0 else None
    if lv>=0:b.box(x0+1,x0+10,y0-3.2,y0-1.8,3.62,4.5,'sr_pvc','b');b.box(x0+14,x0+18.5,y0-3.2,y0-1.6,3.62,4.5,'sr_pvc','b')
SPEC.update({226669002:keji,915703016:yuweiwei,451338305:market})
# ------------------------------------------------------------------ single-storey houses
HW=dict(c=3,t=.45,f='sr_brown',s='sr_conc')
def sheds(s,x0,x1,y0,lv,n=3,dep=4.6):
    """lean-to kitchens and stores built into the yard on the south side (sat: a patchwork of grey, tan and blue sheets)"""
    b,rng=s.b,s.rng
    if lv<0:return
    x=x0+rng.uniform(.3,1.5)
    for i in range(n):
        w=rng.uniform(2.6,5.2);d=rng.uniform(2.2,dep-1.2)
        if x+w>x1:break
        far=rng.random()<.6;a,c=(y0-dep,y0-dep+d) if far else (y0-d,y0-.02);h=rng.uniform(2.15,2.45);W=rng.choice(('greybrick','sr_brickd','sr_paint','sr_paint'));M=rng.choice(('sr_sheet','sr_sheet','sr_felt','sr_rust','sr_shed','sr_pale'))
        ring(b,[(x,a),(x+w,a),(x+w,c),(x,c)],0,h,W,lambda i,L,p,r:[O(L*.65,1.0,.9,.95,f='sr_pvc',s=None)] if i==(2 if far else 0) and L>2.4 else [],lv,rng)
        zf,zb=(h+.08,h+.42) if not far else (h+.42,h+.08);o=.22;P=[(x-o,a-o,zf),(x+w+o,a-o,zf),(x+w+o,c+(o if far else 0),zb),(x-o,c+(o if far else 0),zb)];b.face(P,M);b.face([(p[0],p[1],p[2]-.06) for p in P[::-1]],'sr_sheet')
        for p,r in zip(P,P[1:]+P[:1]):b.face([(p[0],p[1],p[2]-.06),(r[0],r[1],r[2]-.06),r,p],'sr_sheet')
        for e,k in((x,1),(x+w,-1)):b.face([(e,c,h),(e,a,h),(e,a,zf-.02),(e,c,zb-.02)][::k],W)
        if far:Q(b,x,x+w,h,zf-.04,W,0) if 0 else b.face([(x,a,h),(x+w,a,h),(x+w,a,zf-.04),(x,a,zf-.04)],W)
        else:b.face([(x+w,c,h),(x,c,h),(x,c,zb-.04),(x+w,c,zb-.04)],W)
        yl=c if far else a;b.face([(x,yl,h),(x+w,yl,h),(x+w,yl,h+.06),(x,yl,h+.06)][::-1 if far else 1],W)   # low side up to the sheet
        with b.at(x+w,c,0,180) if far else b.at(x,a,0,0):door1(b,w*.25,lv,0,.8,1.95,rng.choice(('sr_reddoor','sr_old','sr_shed')))
        x+=w+rng.uniform(.4,2.8)
def rowhouse(W='greybrick',eave=2.95,slope=.48,shed=4,dep=4.6,bay=3.35):
    """row of bungalow flats: tiled gable, doors and wide windows on the south, small high windows on the north"""
    def f(s):
        b,lv,rng=s.b,s.lv,s.rng;X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];x0,x1,y0,y1=min(X),max(X),min(Y)+.35,max(Y)-.35;q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];L=x1-x0;n=max(2,round(L/bay));U=L/n;D=[(j+.5)*U for j in range(n) if j%3==1 or n<3 and j==0]
        def ops(i,l,p,r):
            if i==0:return [O((j+.5)*U+(.0 if j%3!=1 else .55),1.0,1.7 if j%3!=1 else 1.0,1.4,**HW) if j%3!=1 else O((j+.5)*U+.75,1.0,.95,1.4,c=2,f='sr_brown') for j in range(n)]
            if i==2:return [O((j+.5)*U,1.45,1.1,.95,c=2,f='sr_brown',ac=.25) for j in range(n)]
            return []
        ring(b,q,0,eave,W,ops,lv,rng);pitched(s,q,eave,slope,'sr_tile',.5,'x',wm=W)
        with b.at(x0,y0,0,0):
            for j in range(n):
                if j%3==1:door1(b,(j+.5)*U-.45,lv,.1,.9,2.15,rng.choice(('sr_reddoor','sr_brown','sr_old')))
        if lv>=0:
            for j in range(n//3+1):s.chimney(x0+U*min(n-.6,3*j+1.3),(y0+y1)/2+.9,eave+.8,eave+2.5,W,.5,.5)
        if shed:sheds(s,x0,x1,y0,lv,shed,dep)
    return f
for i in(1378009801,1378009802,1378009803,1378009804,1378009805,1378009806):SPEC[i]=rowhouse(shed=6,dep=5.4)
for i in(1378009807,1378009808,1378009809,1378009810,1378009812):SPEC[i]=rowhouse(shed=5,dep=5.0)
SPEC.update({1378009811:rowhouse(shed=0),1378009824:rowhouse('sr_paint',2.9,.4,0),1378009826:rowhouse(shed=4,dep=6),1378009827:rowhouse(shed=4,dep=5),1378009828:rowhouse(shed=4,dep=5),1378009829:rowhouse(shed=4,dep=5.5),
  1377421131:rowhouse('sr_brickd',shed=3,dep=5),1377421132:rowhouse('sr_brickd',shed=3,dep=5),1377421135:rowhouse('sr_brickd',shed=3,dep=4),1377421136:rowhouse('sr_brickd',shed=3,dep=4),1377421137:rowhouse('sr_brickd',shed=3,dep=4)})
def yardwall(b,q,h,m,lv,gate=None,cap='sr_conc',t=.24):
    """wall along a CCW outline, plaster base, cap; gate (edge, position, width): red brick piers with a brown steel door (photo 新林院8號)"""
    for i,(p,r,L) in enumerate(edges(q)):
        with edge(b,p,r):
            G=[(0,L)]
            if gate and gate[0]==i:c,w=gate[1]*L,gate[2];G=[(0,c-w/2),(c+w/2,L)]
            for a,c1 in G:
                if lv<0:b.box(a,c1,0,t,0,h,m,'b')
                else:b.box(a,c1,0,t,.45,h,m,'bt');b.box(a,c1,-.04,t+.04,0,.45,'sr_paint','b');b.box(a-.0,c1,-.07,t+.07,h,h+.12,cap,'')
            if gate and gate[0]==i:
                for e in(-1,1):b.box(c+e*(w/2-.0)-.24*(1),c+e*(w/2)+.24,-.10,t+.1,0,h+.5,'sr_brick','b')
                b.box(c-w/2+.2,c+w/2-.2,-.02,t,2.35,h+.5,'sr_conc','')
                b.box(c-w/2+.2,c+w/2-.2,.08,.14,0.02,2.35,'sr_reddoor','')
                if lv>0:
                    for k in range(4):
                        x=c-w/2+.2+(w-.4)*(k+.5)/4
                        for z0,z1 in((.25,1.0),(1.15,2.15)):Q(b,x-.18,x+.18,z0,z1,'sr_brown',.075)
                    f=[(c-w/2-.4,-.8,2.42),(c+w/2+.4,-.8,2.42),(c+w/2+.4,0,2.6),(c-w/2-.4,0,2.6)];b.face(f,'sr_sheet');b.face([(p[0],p[1],p[2]-.03) for p in f[::-1]],'sr_sheet')
                    for p_,r_ in zip(f,f[1:]+f[:1]):b.face([(p_[0],p_[1],p_[2]-.03),(r_[0],r_[1],r_[2]-.03),r_,p_],'sr_sheet')
def villa(q,yard=None,mir=False,W='sr_brickd',eave=3.3,slope=.78,gate=(0,.3,2.4),off=(0,0),door=None):
    """新林院: one-storey house under steep crossing hips, chimneys, walled yard"""
    def f(s):
        b,lv,rng=s.b,s.lv,s.rng;P=[((-x if mir else x)+off[0],y+off[1]) for x,y in q];P=P[::-1] if area(P)<0 else P
        def ops(i,L,p,r):
            sd=sideof(p,r)
            if L<2.4:return [O(L/2,1.0,.8,1.4,c=1,f='sr_brown')] if L>1.7 else []
            xs=even(L,3.3,1.6) or [L/2];O_=[O(x,.95,1.6 if L>3.4 else 1.1,1.55,**HW) for x in xs]
            if sd=='s' and L>12:O_.pop(len(O_)//2)
            return O_
        ring(b,P,0,eave,W,ops,lv,rng);pitched(s,P,eave,slope,'sr_tile',.6)
        if lv>=0:
            b.sweep(P,[(.07,0),(.07,.42),(0,.48)],'sr_paint',True);X=[p[0] for p in P];Y=[p[1] for p in P]
            for i,(p,r,L) in enumerate(edges(P)):
                if sideof(p,r)=='s' and L>12:
                    with edge(b,p,r):
                        n=len(even(L,3.3,1.6));c=even(L,3.3,1.6)[n//2];door1(b,c,lv,.3,1.2,2.2,'sr_reddoor');b.box(c-1,c+1,-1.1,0,0,.15,'sr_conc','nb');b.box(c-1,c+1,-.75,0,.15,.3,'sr_conc','nb');b.box(c-1.1,c+1.1,-1.2,0,2.75,2.9,'sr_conc','n')
            for x,y in((min(X)*.55+max(X)*.45,min(Y)+3.8),(min(X)*.2+max(X)*.8,min(Y)+3.4)):s.chimney(x,y,eave+1.2,eave+4.3,W,.75,.55)
        if yard:yardwall(b,yard,2.05,W,lv,gate)
    return f
XQ=[(-8.7,-7.8),(10.4,-7.8),(10.4,-.8),(6.7,-.8),(6.7,2.9),(4.2,2.9),(4.2,4.9),(-2.5,4.9),(-2.5,2.9),(-5.4,2.9),(-5.4,-1.6),(-8.7,-1.6)]
YD=[(-7.4,-13.8),(11.1,-13.8),(11.1,9.1),(-7.4,9.1)];XS=[(x*.93+1.0,y*.95-1.4) for x,y in XQ]
SPEC.update({k:villa(XQ) for k in(1348018221,1348018222,1348018224,1377421133)});SPEC.update({1337334020:villa(XS,YD,gate=(0,.25,2.4)),1337334022:villa(XS,YD,True,off=(3.7,0),gate=(0,.7,2.4)),1337334025:villa(XS,YD,gate=(1,.3,2.4)),1337334026:villa(XS,YD,True,off=(3.7,0),gate=(1,.3,2.4))})
def house23(s):   # long gable along the north side of the yard with a narrow wing to the south (sat)
    b,lv,rng=s.b,s.lv,s.rng;q=[(-7.0,1.8),(11.0,1.8),(11.0,8.6),(-7.0,8.6)];w=[(1.0,-8.5),(4.2,-8.5),(4.2,1.8),(1.0,1.8)]
    ring(b,q,0,3.2,'sr_brickd',lambda i,L,p,r:[o for o in rows(L,[.95],3.2,1.6,1.5,**HW) if i or not 6.5<o[0]<12.7] if L>8 else [],lv,rng);pitched(s,q,3.2,.55,'sr_tile',.5,'x');ring(b,w,0,2.7,'sr_paint',lambda i,L,p,r:rows(L,[.95],3,1.3,1.3,c=2,f='sr_pvc'),lv,rng);pitched(s,w,2.7,.4,'sr_tile',.35,'y',wm='sr_paint')
    with b.at(-7.0,1.8,0,0):door1(b,12.4,lv,.1)
    yardwall(b,YD,2.05,'sr_brickd',lv,(0,.7,2.4))
SPEC[1337334023]=house23
def court34(s):   # two gabled rows and a low link round a small yard
    b,lv,rng=s.b,s.lv,s.rng
    for q,e in(([(-7.8,-10.8),(9.3,-10.8),(9.3,-3.7),(-7.8,-3.7)],3.1),([(-7.8,2.6),(5.5,2.6),(5.5,7.3),(-7.8,7.3)],2.9)):ring(b,q,0,e,'sr_brickd',lambda i,L,p,r:rows(L,[.95],3.2,1.5,1.45,**HW) if L>8 else [],lv,rng);pitched(s,q,e,.5,'sr_tile',.45,'x')
    q=[(-7.8,-3.7),(-3.0,-3.7),(-3.0,2.6),(-7.8,2.6)];ring(b,q,0,2.7,'sr_paint',lambda i,L,p,r:[O(L/2,.95,1.4,1.4,c=2)] if i in(1,3) else [],lv,rng);top(b,-7.8,-3.0,-3.7,2.6,2.7,'sr_felt')
SPEC[1377421134]=court34
def zhaolan(north):
    """照澜院 nos 7-9 (north) and 10: long tiled hip roof along the lane with two wings to the east; grey brick, brown eaves, yard buildings on the lane (photos 照瀾院7/9/10號)"""
    def f(s):
        b,lv,rng=s.b,s.lv,s.rng;q=ortho(s.fp,.5);W='greybrick';e=3.55
        def ops(i,L,p,r):
            sd=sideof(p,r)
            if L<2.2:return []
            return [O(x,1.0,1.25,1.6,c=2,t=.45,f='sr_brown',ac=.3) for x in even(L,3.1,1.25) or [L/2]]
        ring(b,q,0,e,W,ops,lv,rng);pitched(s,q,e,.62,'sr_tile',.75)
        if lv>=0:
            for p,r,L in edges(q):   # rafter ends under the eaves
                if lv>1 and L>3:
                    with edge(b,p,r):
                        for i in range(int(L/.6)):b.box(.3+i*.6-.04,.3+i*.6+.04,-.68,0,e-.24,e-.14,'sr_eave','nt')
            for x,y in((-6,6),(-6,-7),(5,-1.5)):s.chimney(x,y,e+1.2,e+4.4,W,.8,.6)
        x=min(p[0] for p in q);Y0,Y1=min(p[1] for p in q),max(p[1] for p in q)
        with b.at(x-1.7,Y1-.3 if north else Y0+9.2,0,-90):   # lean-to on the lane: dark glazed door, one big window, sheet roof with condensers
            L=8.6;R0=[(0,0),(L,0),(L,1.65),(0,1.65)]
            ring(b,R0,0,2.45,W if north else 'sr_paint',lambda i,l,p,r:[O(1.9,.12,1.7,2.1,c=2,d=2,f='sr_door',s=None),O(4.6,.95,2.0,1.45,c=1,f='sr_pvc',g='glass_c'),O(7.3,.95,1.2,1.4,c=2,f='sr_pvc')] if i==0 else [],lv,rng)
            P=[(-.2,-.35,2.5),(L+.2,-.35,2.5),(L+.2,1.65,2.85),(-.2,1.65,2.85)];b.face(P,'sr_sheet');b.face([(p[0],p[1],p[2]-.07) for p in P[::-1]],'sr_sheet');b.face([(-.2,-.35,2.43),(L+.2,-.35,2.43),P[1],P[0]],'sr_alu');Q(b,0,L,2.45,2.5,W)
            for u,k in((0,1),(1,-1)):q_=[P[3],P[0]] if u==0 else [P[2],P[1]];b.face([(*q_[0][:2],q_[0][2]-.07),(*q_[1][:2],q_[1][2]-.07),q_[1],q_[0]][::k],'sr_alu')
            for e_,k in((0,1),(L,-1)):b.face([(e_,1.65,2.45),(e_,0,2.45),(e_,0,2.5),(e_,1.65,2.8)][::k],W)
            for c in(1.2,4.2,6.4):
                if lv>0:b.box(c-.42,c+.42,.55,.88,2.72,3.28,'acbox','b')
        # yard wall with a sloping cap, white pickets in the gap (no 9)
        with b.at(x-2.0,(Y1-10.6) if north else Y0+20,0,-90):
            L=13.5 if north else 9;G=(6.2,8.7) if north else (4,5.4)
            for a,c in((0,G[0]),(G[1],L)):b.box(a,c,0,.24,0,1.95,W,'bt');b.box(a-.05,c+.05,-.1,.34,1.95,2.07,'sr_sheet','')
            if north:
                b.box(G[0],G[1],0,.24,0,1.0,W,'b')
                if lv>0:
                    for i in range(17):u=G[0]+.08+i*.146;b.box(u,u+.09,-.03,0,.85,1.75,'sr_pvc','n');
                    for z in(1.05,1.5):b.box(G[0],G[1],0,.03,z,z+.06,'sr_pvc','')
            else:   # gate of no 10: painted brick, tiled hood, red couplets
                b.box(3.5,4,-.12,.5,0,2.5,'sr_paint','b');b.box(5.4,5.9,-.12,.5,0,2.5,'sr_paint','b');b.box(3.5,5.9,-.12,.5,2.15,2.5,'sr_paint','b');P=[(3.2,-.45,2.5),(6.2,-.45,2.5),(6.2,.2,2.85),(3.2,.2,2.85)];b.face(P,'sr_tile');b.face([(6.2,.85,2.5),(3.2,.85,2.5),(3.2,.2,2.85),(6.2,.2,2.85)],'sr_tile');b.face([(3.2,.85,2.5),(3.2,-.45,2.5),(3.2,.2,2.85)],'sr_tile');b.face([(6.2,-.45,2.5),(6.2,.85,2.5),(6.2,.2,2.85)],'sr_tile');b.box(3.2,6.2,-.45,.85,2.42,2.5,'sr_conc','')
                b.box(4.05,5.35,.1,.16,0,2.15,'sr_reddoor','')
                if lv>0:
                    for u in(3.75,5.65):b.box(u-.09,u+.09,-.13,-.12,.5,2.0,'flagred','n')
                    b.box(4.3,5.1,-.13,-.12,2.24,2.42,'flagred','n')
    return f
SPEC.update({1378009813:zhaolan(True),1378009814:zhaolan(False)})
def shop30(s):   # wide low house with a pale sheet roof at the bend of the lane
    b,lv,rng=s.b,s.lv,s.rng;q=[(-6.6,-7.6),(10,-7.6),(10,5),(-6.6,5)];ring(b,q,0,3.3,'sr_paint',lambda i,L,p,r:[O(x,.15,2.4,2.4,c=4,d=2,t=.5,f='sr_alu') for x in even(L,3.8,2.4)] if i==1 else rows(L,[1.1],3.6,1.4,1.3,f='sr_pvc'),lv,rng);pitched(s,q,3.3,.17,'sr_sheet',.5,'x','sr_steel','sr_paint')
def service(s):   # flat single-storey plant house (sat: dark roof, one roof box)
    b,lv,rng=s.b,s.lv,s.rng;q=[(-5.2,-12.9),(5.7,-12.9),(5.7,.1),(2.3,.1),(2.3,8.6),(-5.2,8.6)];ring(b,q,0,3.9,'sr_brickd',lambda i,L,p,r:rows(L,[1.3],3.4,1.5,1.5,f='sr_alu')+([] if i!=5 else []) if L>5 else [],lv,rng);flatroof(b,q,3.9,'sr_feltd',.45,'sr_conc','sr_brickd',lv=lv);s.head(0,3.6,-4,-.5,3.9,2.3,'sr_brickd') if lv>=0 else None
    with b.at(-5.2,8.6,0,-90):door1(b,10.8,lv,.1,1.6,2.3,'sr_shed')
def kshed(s):
    b,lv,rng=s.b,s.lv,s.rng;q=[(-2.9,-8.8),(4.4,-8.8),(4.4,5.8),(-2.9,5.8)];ring(b,q,0,3.2,'sr_cream',lambda i,L,p,r:rows(L,[1.0],3.4,1.5,1.4,f='sr_pvc'),lv,rng);flatroof(b,q,3.2,'sr_felt',.3,'sr_white','sr_cream',lv=lv)
SPEC.update({1378009830:shop30,1527971829:service,1377426184:kshed})
# ------------------------------------------------------------------ buildings and bicycle roofs that the satellite picture shows and OSM lacks
def bikeroof(x,y,L,w,rot,m='sr_shed'):
    b=B('sr_bikeroof');n=max(2,round(L/3.6));k=8 if LV>0 else 4;h=2.25;r=.55;arcp=[(w/2*math.cos(math.pi*i/k)*1.06,h+r*math.sin(math.pi*i/k)) for i in range(k+1)]
    for (a,z),(c,z2) in zip(arcp,arcp[1:]):b.face([(-L/2,a,z),(-L/2,c,z2),(L/2,c,z2),(L/2,a,z)],m);b.face([(-L/2,a,z-.03),(-L/2,c,z2-.03),(L/2,c,z2-.03),(L/2,a,z-.03)][::-1],m);b.face([(L/2,a,z-.03),(L/2,a,z),(L/2,c,z2),(L/2,c,z2-.03)][::-1],m);b.face([(-L/2,a,z-.03),(-L/2,a,z),(-L/2,c,z2),(-L/2,c,z2-.03)],m)
    he=h+r*math.sqrt(1-((w/2-.15)/(w/2*1.06))**2)-.03   # posts and edge beams reach the vault
    for e in(-1,1):b.face([(-L/2*e,e*w*.53,h),(L/2*e,e*w*.53,h),(L/2*e,e*w*.53,h-.03),(-L/2*e,e*w*.53,h-.03)],m)
    if LV>=0:
        for i in range(n+1):
            u=-L/2+.2+(L-.4)*i/n
            for e in(-1,1):b.tube((u,e*(w/2-.15),0),(u,e*(w/2-.15),he),.045,'sr_alu',6)
            b.tube((u,-w/2+.15,h),(u,w/2-.15,h),.03,'sr_alu',5)
        for e in(-1,1):b.box(-L/2,L/2,e*(w/2-.15)-.03,e*(w/2-.15)+.03,he-.06,he,'sr_alu','')
    return b.build((x,y,0),rot)
def flats():
    b=B('sr_flats');rng=random.Random(3);G='greybrick'
    def bl(x0,x1,y0,y1,h,m=G,rm='sr_felt',w=True):
        with b.at((x0+x1)/2,(y0+y1)/2,0,-3.3):
            a,c=(x1-x0)/2,(y1-y0)/2;q=[(-a,-c),(a,-c),(a,c),(-a,c)];ring(b,q,0,h,m,(lambda i,L,p,r:rows(L,[1.05],3.4,1.5,1.45,c=2,f='sr_alu')) if w else None,LV,rng);flatroof(b,q,h,rm,.4,'sr_conc',m,lv=LV)
    bl(253.2,285.8,-386.8,-380.0,3.6);bl(252.4,261.8,-402.8,-393.8,3.8,'sr_paint','sr_pale');bl(262.2,272.8,-404.0,-391.2,4.2);bl(252.4,283.6,-411.6,-404.4,3.8);bl(276.4,282.6,-403.0,-393.2,3.2,'sr_paint')
    with b.at(296,-824,0,3.5):   # long store between 南5 and 南4
        q=[(-15.5,-3.7),(15.5,-3.7),(15.5,3.7),(-15.5,3.7)];ring(b,q,0,3.4,'sr_paint',lambda i,L,p,r:rows(L,[1.1],3.8,1.6,1.4,f='sr_pvc'),LV,rng);flatroof(b,q,3.4,'sr_pale',.25,'sr_conc','sr_paint',lv=LV)
    return b.build()
def extra():
    L=[(213.7,-485,26,4.4,-87),(209,-525.5,25,3.6,-87),(274.8,-662,21.5,3.6,2.5),(281.5,-698.5,28,5.2,2.8),(210.3,-935.4,18.5,3.6,4),(236.3,-934,22.5,3.6,4),(214.1,-970.8,15,3.6,4),(188.7,-462.0,17.5,3.4,-5)]
    return [flats()]+[bikeroof(*a) for a in L]
build=zone(SPEC,extra)
