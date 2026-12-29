"""Zone jinchun: 生物学馆 (1929), 校医院, 近春园宾馆 + 餐厅, 近春园西楼 (丘成桐数学科学中心), 荷二楼, 荷园, 工会俱乐部, 强斋, 熙春园, 静斋, the garden pavilions 临漪榭 / 零零阁 / 荷塘月色亭,
the 西院 bungalows (1924 / 1933) and the building site west of them.  Photos: ref/bld_west, ref/bld_student/清華靜齋, ref/z_jinchun, ref/street/清華大學晗亭; the rest from the satellite picture."""
from zkit import *
def _capfoot(b,a,c,r,m,_r=context.ridge):
    """ridge cap with its underside: the edges stand clear of the tiles, from below one looked into the hollow"""
    _r(b,a,c,r,m);a,c=V(a),V(c);d=c-a
    if d.length<.25:return
    t=V((-d.y,d.x,0)).normalized();up=d.cross(t).normalized();up=up if up.z>0 else -up;p,q=t*r*1.15-up*r*.35,-t*r*1.15-up*r*.35;b.face([a+q,a+p,c+p,c+q],m)
ridge=context.ridge=_capfoot
import glob as _g
_X=_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Xingkai.ttc');SONG='/System/Library/Fonts/Supplemental/Songti.ttc';XING=_X[0] if _X else SONG
_K=_g.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Kaiti.ttc');KAI=_K[0] if _K else SONG
HEI='/System/Library/Fonts/STHeiti Medium.ttc';ARI='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
SIZE.update(jc_maroon=2,jc_rough=2,jc_pgran=4,jc_ggran=4,jc_pink=4,jc_beige=4,jc_white=4,jc_ptile=2.42,jc_gtile=2.42,jc_stile=2.42,jc_greyp=2,jc_oldgrey=2,jc_tan=2,jc_obr=2,jc_slim=2,jc_mesh=1.6,jc_net=9)
PLAIN.update(jc_string=((.36,.33,.27),.85,0),jc_brown=((.040,.028,.022),.45,.2),jc_dbrown=((.022,.015,.013),.4,.1),jc_cream=((.62,.55,.40),.55,0),jc_joint=((.30,.30,.29),.9,0),jc_door=((.52,.47,.35),.5,0),jc_plaq=((.25,.18,.075),.35,.5),jc_plaqd=((.028,.040,.050),.4,.1),jc_brass=((.27,.19,.085),.35,.6),
  jc_red=((.30,.034,.018),.38,0),jc_reds=((.55,.035,.03),.5,0),jc_redtile=((.36,.085,.06),.35,0),jc_green=((.014,.125,.078),.45,0),jc_sgreen=((.03,.30,.14),.5,0),jc_blue=((.020,.055,.20),.5,0),jc_wht=((.70,.69,.65),.6,0),jc_gold=((.60,.40,.10),.4,.4),jc_dred=((.13,.025,.018),.5,0),jc_tgreen=((.016,.060,.043),.28,0),jc_tgrey=((.24,.235,.215),.85,0),
  jc_vault=((.62,.60,.54),.45,.15),jc_steel=((.17,.18,.185),.45,.4),jc_awn=((.55,.58,.57),.25,.1),jc_black=((.018,.018,.019),.35,0),jc_slate=((.075,.085,.105),.6,0),jc_purple=((.16,.03,.32),.5,0),jc_hoard=((.50,.55,.58),.5,.1),jc_hoardb=((.05,.16,.36),.5,.1),jc_earth=((.27,.20,.13),.95,0),jc_mudw=((.10,.105,.075),.3,0),
  jc_cabin=((.60,.60,.57),.5,.1),jc_felt=((.17,.165,.15),.92,0),jc_feltg=((.27,.26,.23),.92,0),jc_terr=((.20,.115,.085),.9,0),jc_rust=((.13,.052,.034),.85,0),jc_red2=((.24,.05,.045),.6,.1),jc_trimg=((.155,.162,.168),.85,0),jc_marble=((.44,.39,.30),.75,0),jc_stone=((.36,.325,.265),.85,0),jc_greenlt=((.10,.21,.17),.6,0),jc_mossgl=((.10,.16,.09),.3,0),jc_alub=((.33,.32,.30),.4,.4))
def q4(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def disc(b,x,z,r,y,m,n=16):b.fill([(x+r*math.cos(2*math.pi*t/n),y,z+r*math.sin(2*math.pi*t/n)) for t in range(n)],m)
def cols(b,r,z0,z1,m,x,y,n=12):b.lathe([(r,z0),(r*.96,z1)],m,n if LV>0 else 6,x,y)
def sp(cols=2,tz=.66,tc=1,fr='jc_dbrown',rev=.18,sill='jc_string',lint=None,bars=0,ac=0,fw=.055,rm=None,gl=None,curt=.18,sh=.1):
    """window: `cols` casements below a transom at share tz of the height, tc lights above; bars = security grille, ac = chance of an air conditioner under it"""
    return dict(cols=cols,tz=tz,tc=tc,fr=fr,rev=rev,sill=sill,lint=lint,bars=bars,ac=ac,fw=fw,rm=rm,gl=gl,curt=curt,sh=sh)
def acu(b,x,z,s=1.):
    """split air conditioner, back at the wall y=0, centre x, underside z"""
    if LV<0:return
    b.box(x-.42*s,x+.42*s,-.42,-.10,z,z+.58*s,'acbox','n' if LV<2 else '')
    if LV>0:
        disc(b,x-.10*s,z+.29*s,.21*s,-.424,'grille',12 if LV>1 else 8);b.box(x-.43*s,x+.43*s,-.44,0,z-.05,z-.004,'pipe','n')
        if LV>1:b.tube((x+.34*s,-.12,z+.3),(x+.34*s,-.03,z+1.0),.022,'acbox',5)
def fill_win(b,x0,x1,z0,z1,S,m,rng):
    fr=S['fr'];g=S['gl'] or ('glass_c' if rng.random()<S['curt'] else 'glass' if rng.random()<.8 else 'glass_b')
    if LV<0:q4(b,x0,x1,z0,z1,-.012,g);return
    r=S['rev'];rm=S['rm'] or m
    b.face([(x0,0,z0),(x0,r,z0),(x0,r,z1),(x0,0,z1)],rm);b.face([(x1,0,z1),(x1,r,z1),(x1,r,z0),(x1,0,z0)],rm);b.face([(x0,0,z1),(x0,r,z1),(x1,r,z1),(x1,0,z1)],rm)
    if S['sill'] and LV>0:b.box(x0-.07,x1+.07,-.06,r,z0-S['sh'],z0,S['sill'],'n')
    else:b.face([(x0,0,z0),(x1,0,z0),(x1,r,z0),(x0,r,z0)],S['sill'] or rm)
    if S['lint']:b.box(x0-.12,x1+.12,-.03,.0,z1,z1+.22,S['lint'],'n')
    f=S['fw'];y=r-.05;d=.045;q4(b,x0,x1,z0,z1,r,g);zt=z0+(z1-z0)*S['tz'] if S['tz'] else z1
    B=[(x0,x0+f,z0,z1),(x1-f,x1,z0,z1),(x0+f,x1-f,z0,z0+f),(x0+f,x1-f,z1-f,z1)]
    if S['tz']:B.append((x0+f,x1-f,zt-f*.5,zt+f*.5))
    for i in range(1,S['cols']):x=x0+(x1-x0)*i/S['cols'];B.append((x-f*.55,x+f*.55,z0+f,zt-(f*.5 if S['tz'] else f)))
    for i in range(1,S['tc']):x=x0+(x1-x0)*i/S['tc'];B.append((x-f*.45,x+f*.45,zt+f*.5,z1-f))
    for a,c,e,h in B:
        if LV>0:b.box(a,c,y,r,e,h,fr,'n')
        else:q4(b,a,c,e,h,r-.01,fr)
    if S['bars'] and LV>0:
        n=max(3,int((x1-x0)/.19));c='iron' if S['bars']==1 else S['bars']
        for i in range(1,n):x=x0+(x1-x0)*i/n;b.box(x-.011,x+.011,-.05,-.03,z0-.03,z1+.03,c,'nbt')
        for k in range(3 if LV>1 else 2):z=z0+(z1-z0)*(k+.3)/(2.6 if LV>1 else 1.6);b.box(x0-.03,x1+.03,-.055,-.025,z-.013,z+.013,c,'n')
    if S['ac'] and rng.random()<S['ac']:acu(b,(x0+x1)/2+rng.choice((-1,1))*((x1-x0)/2+.05),z0-.85)
def wl(b,L,z0,z1,m,ops=(),x0=0.,rng=random):
    """wall facing -y from x0 to L with rectangular openings (x0,x1,z0,z1,spec|callable|None); spec None leaves a hole"""
    if L-x0<.02:return
    ops=[o for o in (ops or ()) if o and o[3]<=z1+.02]
    if LV<0:
        hol=[o for o in ops if o[4] is None or callable(o[4])];cut=hol
    else:cut=ops
    X=sorted({x0,L}|{max(x0,min(L,e)) for o in cut for e in o[:2]});run=None;runs=[]
    for a,c in zip(X,X[1:]):
        if c-a<1e-6:continue
        t=(a+c)/2;g=[];z=z0
        for o in sorted((o for o in cut if o[0]<t<o[1]),key=lambda o:o[2]):
            if o[2]>z+1e-6:g.append((z,o[2]))
            z=max(z,o[3])
        if z<z1-1e-6:g.append((z,z1))
        if run and run[2]==g:run[1]=c
        else:run=[a,c,g];runs.append(run)
    for a,c,g in runs:
        for u,v in g:q4(b,a,c,u,v,0,m)
    for o in ops:
        if callable(o[4]):o[4](b,*o[:4])
        elif o[4]:fill_win(b,*o[:4],o[4],m,rng)
def reg(L,n,w,Z,S,m0=0.,m1=None):
    """n windows of width w evenly over m0..L-m1 for every (z0,z1[,spec]) in Z"""
    m1=m0 if m1 is None else m1;k=(L-m0-m1)/n;return [(m0+k*(i+.5)-w/2,m0+k*(i+.5)+w/2,z[0],z[1],z[2] if len(z)>2 else S) for i in range(n) for z in Z]
def block(s,q,z0,z1,m,ops=None,roof='jc_felt',par=.5,cop='conc',base=None,joints=(),skip=()):
    """flat-roofed mass on outline q; ops[i] = openings of wall i (R(): 0 south, 1 east, 2 north, 3 west) or f(L); joints = scored lines (heights, spacing)"""
    q=R(*q) if not isinstance(q[0],tuple) else q;b=s.b;ops=ops or {}
    for i,(p,r,L) in enumerate(edges(q)):
        if i in skip:continue
        o=ops.get(i,ops.get('*'));o=o(L) if callable(o) else o
        with edge(b,p,r):
            wl(b,L,z0,z1,m,o,rng=s.rng)
            if base and LV>=0:
                hol=[u for u in (o or ()) if u and u[2]<base[1] and (callable(u[4]) or u[4] is None)];x=0.
                for u in sorted(hol,key=lambda u:u[0])+[(L,L,0,0,0)]:
                    if u[0]-x>.05:b.box(x,u[0],-.05,0,z0,base[1],base[0],'nb')
                    x=u[1]
            if joints and LV>0:
                hs,dx,jm=joints
                for z in hs:
                    x=0.
                    for u in sorted([u for u in (o or ()) if u and u[2]-.12<z<u[3]+.02],key=lambda u:u[0])+[(L,L,0,0,0)]:
                        if u[0]-x>.05:q4(b,x,u[0],z-.014,z+.014,-.004,jm)
                        x=max(x,u[1])
                n=int(L/dx)
                for k in range(1,n):
                    x=L*k/n;C=sorted([(u[2]-.1,u[3]) for u in (o or ()) if u and u[0]-.02<x<u[1]+.02]);z=z0
                    for c0,c1 in C+[(z1,z1)]:
                        if c0-z>.05:q4(b,x-.012,x+.012,z,c0,-.004,jm)
                        z=max(z,c1)
    if roof:
        b.fill([(x,y,z1-par) for x,y in q],roof);b.sweep(q,[(0,z1-.02),(.05,z1),(.05,z1+.09),(-.22,z1+.10),(-.22,z1-par)] if LV>=0 else [(0,z1),(-.22,z1+.02),(-.22,z1-par)],cop,True)
def steps(b,xc,w,z,m='granite',tr=.32,y=0.,n=None,sides=False,nose=None):
    """straight flight down to the front from the landing edge y; sides=True wraps the steps round both ends"""
    n=n or max(1,round(z/.155));r=z/n
    for i in range(n-1):
        d=tr*(n-1-i);e=d if sides else 0;b.box(xc-w/2-e,xc+w/2+e,y-d,y+.02 if not sides else y+3.,r*i,r*(i+1),m,'nb')
        if nose and LV>1:b.box(xc-w/2-e-.02,xc+w/2+e+.02,y-d-.02,y-d+.06,r*(i+1)-.03,r*(i+1)+.004,nose,'nb')
def pipe(b,x,z0,z1,m='pipe',y=-.09):
    if LV>0:b.box(x-.05,x+.05,y-.05,y+.05,z0,z1,m,'bt' if LV<2 else 'b')
def soffit(b,q,z,m):b.fill([(x,y,z) for x,y in q][::-1],m)
# ------------------------------------------------------------------ 生物学馆
def bio(s):
    b,rng=s.b,s.rng;BR='jc_obr';GR='jc_pgran';RE='jc_beige';c=3.85;HW=6.2;YS=-4.35;YN=13.5;F=-6.6;ZB,ZE=4.1,11.0;xE,xW=38.5,-30.8
    W1=sp(2,.66,2,'jc_dbrown',.24,None,curt=.3,ac=.0);WB=sp(2,.7,1,'jc_dbrown',.35,None,curt=.1)
    def panel(b,x0,x1,z0,z1):
        q4(b,x0,x1,z0,z1,-.02,RE)
        if LV>=0:
            b.box(x0,x1,-.05,0,z1-.09,z1,RE,'n');b.box(x0,x1,-.05,0,z0,z0+.08,RE,'n')
            if LV>0:
                for u,v,e,h in((x0+.16,x1-.16,z1-.32,z1-.27),(x0+.16,x1-.16,z0+.24,z0+.29),(x0+.16,x0+.21,z0+.29,z1-.32),(x1-.21,x1-.16,z0+.29,z1-.32)):b.box(u,v,-.05,-.02,e,h,RE,'n')
    def wing(L,first,b=b,door=None):
        """south/north wall of one wing, x from the centre block outwards when first else mirrored"""
        ops=[];base=[];pan=[];gap=[]
        for i in range(5):
            x=.55+5.42*i
            for k in(0,1):
                a=x+k*2.0;a=a if first else L-a-1.3
                ops+=[(a,a+1.3,ZB+.12,6.3,W1),(a,a+1.3,7.62,9.72,W1)];base.append((a+.05,a+1.2,.55,2.45,WB));pan.append((a,a+1.3))
            g=x+4.36;gap.append(g if first else L-g)
        wl(b,L,ZB,9.72,BR,ops,rng=rng);wl(b,L,9.72,ZE,RE)
        for a,d in pan:panel(b,a,d,6.42,7.62);LV>=0 and b.box(a-.02,d+.02,-.02,0,6.3,6.42,RE,'n')
        with b.at(0,-.16):
            wl(b,L,0,2.95,GR,base,rng=rng)
            if LV>=0:b.box(0,L,-.10,0,2.95,3.1,GR,'n')
        b.face([(0,-.16,2.95),(L,-.16,2.95),(L,-.08,3.1),(0,-.08,3.1)],GR);q4(b,0,L,3.1,ZB,-.08,GR);b.box(0,L,-.16,0,ZB-.14,ZB,GR,'n')
        b.box(0,L,-.10,0,9.72,9.84,RE,'n');b.box(0,L,-.05,0,10.72,10.8,RE,'n') if LV>0 else None
        for i,g in enumerate(gap):
            if i%2==0:pipe(b,g-.2,.1,ZE)
            if LV>=0 and rng.random()<.8:acu(b,g+rng.choice((-1.1,1.0)),rng.choice((2.95+.25,6.6,6.6,3.2)))
        return pan
    for sg in(1,-1):
        L=(xE-c-HW) if sg>0 else (c-HW-xW)
        with b.at(c+HW if sg>0 else xW,YS):wing(L,sg>0)
        with b.at(xE if sg>0 else c-HW,YN,0,180):wing(L,sg<0)
        # ends
        D=YN-YS
        with b.at(*((xE,YS,0,90) if sg>0 else (xW,YN,0,-90))):
            o=[];P=[(2.0,3.3),(4.6,5.9),(D-5.9,D-4.6),(D-3.3,D-2.0)];mid=(D/2-.75,D/2+.75)
            o+=[(a,e,ZB+.12,6.3,W1) for a,e in P]+[(a,e,7.62,9.72,W1) for a,e in P]+[(*mid,7.62,9.72,W1),(*mid,ZB+.12,6.3,W1)]
            wl(b,D,ZB,9.72,BR,o,rng=rng);wl(b,D,9.72,ZE,RE);[panel(b,a,e,6.42,7.62) for a,e in P+[mid]]
            with b.at(0,-.16):wl(b,D,0,2.95,GR,[(a+.05,e-.05,.55,2.45,WB) for a,e in P],rng=rng)
            b.face([(-.16,-.16,2.95),(D+.16,-.16,2.95),(D+.08,-.08,3.1),(-.08,-.08,3.1)],GR);q4(b,-.08,D+.08,3.1,ZB,-.08,GR);b.box(-.16,D+.16,-.16,0,ZB-.14,ZB,GR,'n');b.box(-.1,D+.1,-.10,0,9.72,9.84,RE,'n')
            for e in(-1,1): # little closers of the thicker base at the corners
                x=0 if e<0 else D;q4(b,min(x,x+e*.16),max(x,x+e*.16),0,2.95,-.16,GR);top_=(min(x,x+e*.16),max(x,x+e*.16));b.face([(top_[0],-.16,2.95),(top_[1],-.16,2.95),(top_[1],0,2.95),(top_[0],0,2.95)],GR);f=[(x+e*.16,-.16,0),(x+e*.16,-.16,2.95),(x+e*.16,0,2.95),(x+e*.16,0,0)];b.face(f if e<0 else f[::-1],GR)
    # wing roofs: hipped away from the centre block
    ex=.55;sl=.29;zr=ZE+.10
    for sg in(1,-1):
        X0=c+sg*(HW-.02);X1=(xE if sg>0 else xW)+sg*ex;y0,y1=YS-ex,YN+ex;h=(y1-y0)/2;ym=(y0+y1)/2;zt=zr+h*sl;rx=X1-sg*h
        A,Bq,C,D=(X0,y0,zr),(X1,y0,zr),(X1,y1,zr),(X0,y1,zr);P,Q=(X0,ym,zt),(rx,ym,zt)
        for f in([A,Bq,Q,P],[C,D,P,Q],[Bq,C,Q]):b.face(f if sg>0 else f[::-1],'jc_ptile')
        ridge(b,P,Q,.12,'jc_ptile');ridge(b,Bq,Q,.12,'jc_ptile');ridge(b,C,Q,.12,'jc_ptile')
        path=[(X0,y0),(X1,y0),(X1,y1),(X0,y1)];path=path if sg>0 else path[::-1]
        b.sweep(path,[(-ex,zr-.16),(-.02,zr-.12),(.03,zr-.02),(0,zr)],'jc_string')
        for fx in(9.5,19.6) : # flat-lidded roof lights
            x=c+sg*(HW+fx)
            for d in(1,-1):
                y=ym-d*4.6
                with b.at(x,y,0,0 if d>0 else 180):
                    z=zt-4.6*sl;w=.95;f0,f1=-1.0,1.7;top=z+.55
                    b.face([(-w,f0,z+f0*sl),(w,f0,z+f0*sl),(w,f0,top-.12),(-w,f0,top-.12)],'glass');b.face([(-w,f0,z+f0*sl),(-w,f0,top-.12),(-w,f1+1.,top)],'jc_wht');b.face([(w,f0,top-.12),(w,f0,z+f0*sl),(w,f1+1.,top)],'jc_wht')
                    b.face([(-w-.12,f0-.2,top-.13),(w+.12,f0-.2,top-.13),(w+.12,f1+1.,top+.02),(-w-.12,f1+1.,top+.02)],'jc_wht')
                    if LV>0:
                        b.box(-w-.12,w+.12,f0-.2,f0-.1,top-.24,top-.13,'jc_wht','t')
                        for x_ in(-w/3,w/3):b.box(x_-.03,x_+.03,f0-.03,f0,z+f0*sl,top-.12,'jc_wht','nbt')
    # centre block
    Tz=14.25;top=14.9;yN=YN+.55;q=R(c-HW,c+HW,F,yN);L=2*HW
    side=(1.42,2.52);tri=[(HW-2.35+i*1.6,HW-2.35+i*1.6+1.5-.0) for i in range(3)];tri=[(HW-.55+(i-1)*1.62,HW+.55+(i-1)*1.62) for i in range(3)]
    N3=sp(2,.7,2,'jc_dbrown',.26,None,curt=.3)
    def front(south):
        Os=[(side[0],side[1]),(L-side[1],L-side[0])]
        o=[(a,e,7.62,9.72,W1) for a,e in Os+tri]+[(a,e,ZB+.12,6.3,W1) for a,e in Os]+([] if south else [(a,e,ZB+.12,6.3,W1) for a,e in tri])
        bo=[(a,e,.55,2.45,WB) for a,e in Os+([] if south else tri)]
        wl(b,L,ZB,9.8,BR,o+([(HW-1.95,HW+1.95,ZB,6.95,None)] if south else []),rng=rng)
        t=[(a,e,11.1,13.35,N3) for a,e in tri]+[(a,e,11.1,13.35,N3) for a,e in Os];wl(b,L,9.8,Tz,RE,t,rng=rng)
        with b.at(0,-.16):wl(b,L,0,2.95,GR,bo+([(HW-1.95,HW+1.95,0,2.95,None)] if south else []),rng=rng)
        q4(b,-.16,0,0,2.95,-.16,GR);q4(b,L,L+.16,0,2.95,-.16,GR)
        for x0,x1 in(((-.16,HW-1.95),(HW+1.95,L+.16)) if south else ((-.16,L+.16),)):
            b.face([(x0,-.16,2.95),(x1,-.16,2.95),(x1,-.08,3.1),(x0,-.08,3.1)],GR);q4(b,x0,x1,3.1,ZB,-.08,GR);b.box(x0,x1,-.18,0,ZB-.14,ZB,GR,'n')
        for a,e in Os+([] if south else tri):panel(b,a,e,6.42,7.62)
        for a,e in tri+Os:panel(b,a,e,9.95,11.0)
        b.box(0,L,-.06,0,9.78,9.92,RE,'n')
        if LV>=0: # fins that rise through the parapet
            for x0,x1,zt,d in((0,1.15,top,.16),(L-1.15,L,top,.16),(HW-3.42,HW-2.42,top-.18,.14),(HW+2.42,HW+3.42,top-.18,.14)):
                b.box(x0,x1,-d,0,9.92,zt-.14,RE,'nb');b.box(x0,x1,0,.8,Tz,zt-.14,RE,'sb');b.box(x0-.06,x1+.06,-d-.06,.86,zt-.14,zt,'jc_string','')
            for x in(HW-1.62+.80,HW+.81):b.box(x-.12,x+.12,-.07,0,9.92,Tz-.35,RE,'nb')
    with b.at(c-HW,F):front(True)
    with b.at(c+HW,yN,0,180):front(False)
    Dp=yN-F
    for e in(-1,1):
        with b.at(*((c+HW,F,0,90) if e>0 else (c-HW,yN,0,-90))):
            wl(b,Dp,ZB,9.8,BR,[]);wl(b,Dp,9.8,Tz,BR);y0=0 if e>0 else 0
            q4(b,-.16,Dp+.16,0,2.95,-.16,GR);b.face([(-.16,-.16,2.95),(Dp+.16,-.16,2.95),(Dp+.08,-.08,3.1),(-.08,-.08,3.1)],GR);q4(b,-.08,Dp+.08,3.1,ZB,-.08,GR);b.box(-.18,Dp+.18,-.18,0,ZB-.14,ZB,GR,'n')
    b.fill([(x,y,Tz-.6) for x,y in q],'jc_feltg');b.sweep(q,[(0,Tz-.02),(.07,Tz),(.07,Tz+.1),(-.3,Tz+.1),(-.3,Tz-.6)],'jc_string',True)
    for i in range(5):s.ac(c-4.2+i*1.7,yN-3-1.8*(i%2),Tz-.6,2,'y')
    b.box(c-3,c+3,yN-6.6,yN-5.4,Tz-.6,Tz+.5,'steel','b')
    # ---- portal
    yb=F+.9
    yp=F-2.3;zf=3.1;PW=1.8;xi=1.95;pt=9.0;lt=8.25;lb=6.95
    for e in(-1,1):
        x0,x1=(c+xi,c+xi+PW) if e>0 else (c-xi-PW,c-xi)
        b.box(x0-.22,x1+.22,yp-.28,F-.05,0,ZB+.05,GR,'nb');b.box(x0-.12,x1+.12,yp-.16,F-.05,ZB+.05,ZB+.3,GR,'n')
        ch=.16;P=[(x0+ch,yp),(x1-ch,yp),(x1-ch,yp+ch),(x1,yp+ch),(x1,F),(x0,F),(x0,yp+ch),(x0+ch,yp+ch)];b.prism(P,ZB+.3,pt-.3,GR,False);b.box(x0-.10,x1+.10,yp-.10,F-.05,pt-.3,pt,GR,'n')
        xm=(x0+x1)/2
        def deco(b,w,zlo,plaq):
            """on a pier face: x centred 0, face at y=0"""
            if LV>0:
                n=20 if LV>1 else 12;zc=pt-1.02;R_=.44
                for t in range(n):
                    a,d=2*math.pi*t/n,2*math.pi*(t+1)/n;f=lambda r,u,y:(r*math.cos(u),y,zc+r*math.sin(u))
                    b.face([f(R_,a,-.05),f(R_+.06,a,-.05),f(R_+.06,d,-.05),f(R_,d,-.05)][::1],'jc_string');b.face([f(R_+.06,a,-.05),f(R_+.06,a,0),f(R_+.06,d,0),f(R_+.06,d,-.05)],'jc_string')
                b.push(Matrix.Translation((0,-.004,zc))@Matrix.Rotation(math.radians(90),4,'X'));b.lathe([(.38,0),(.36,.05),(.28,.09),(.15,.115),(0,.12)],GR,n);b.pop()
                for x in(-.34,0,.34):
                    if abs(x)>w/2-.15:continue
                    for z0,z1 in((6.35,7.35),(zlo,zlo+.55 if plaq else 6.35)):
                        q4(b,x-.045,x+.045,z0,z1,-.004,'jc_brown');m=int((z1-z0)/.16)
                        for k in range(m):z=z0+(z1-z0)*k/m;b.box(x-.042,x+.042,-.05,-.004,z+.012,z+.148,GR,'n')
            if plaq:
                for z0,z1,mm in((5.78,6.28,'jc_plaq'),(5.10,5.70,'jc_plaqd'),(4.46,5.02,'jc_plaqd')):
                    b.box(-.50,.50,-.09,0,z0,z1,mm,'n')
                    if LV>0:
                        for r_ in range(3):w_=(.20,.38,.30)[r_];h_=(.045,.025,.02)[r_];z=z1-.15-r_*.12;b.box(-w_,w_,-.093,-.09,z,z+h_,'jc_string','nb')
        with b.at(xm,yp):deco(b,PW-2*ch,ZB+.35,True)
        with b.at(*((x0,(yp+F)/2,0,-90) if e>0 else (x1,(yp+F)/2,0,90))):deco(b,1.4,ZB+.35,False)
        with b.at(*((x1,(yp+F)/2,0,90) if e>0 else (x0,(yp+F)/2,0,-90))):deco(b,1.4,ZB+.35,False)
        # urn: flattened granite ball on the left (west), planted bowl on the right
        b.lathe([(.42,pt),(.42,pt+.12),(.3,pt+.18),(.36,pt+.26),(.66,pt+.42),(.72,pt+.56),(.62,pt+.72),(.36,pt+.80),(0,pt+.82)],GR,20 if LV>1 else 10,xm,yp+.95)
        if e>0 and LV>0:
            for k in range(26 if LV>1 else 10):
                a=k*2.4;r=.15+.45*((k*37)%10)/10;b.face([(xm+r*math.cos(a)-.13,yp+.95+r*math.sin(a),pt+.78),(xm+r*math.cos(a)+.13,yp+.95+r*math.sin(a)-.05,pt+.80),(xm+r*1.2*math.cos(a),yp+.95+r*1.2*math.sin(a),pt+1.05+.02*(k%7))],'leafplain')
        # scroll bracket under the lintel
        if LV>=0:
            xo=c+e*xi;y0,y1=yp+.02,yp+.75;pr=[(0,lb),(0,lb-1.05),(.10,lb-1.05),(.22,lb-.98),(.30,lb-.85),(.31,lb-.68),(.40,lb-.52),(.62,lb-.42),(.80,lb-.26),(.84,lb)]
            Pq=[(xo-e*x,z) for x,z in pr];Pq=Pq if e>0 else Pq[::-1];Pq=Pq if area(Pq)>0 else Pq[::-1];b.xz(Pq,y0,y1,GR);b.tube((xo-e*.2,y0-.03,lb-.82),(xo-e*.2,y0+.02,lb-.82),.17,'jc_string',10)
    b.face([(c-xi,yb,lb-.01),(c+xi,yb,lb-.01),(c+xi,yp+.1,lb-.01),(c-xi,yp+.1,lb-.01)],GR)
    b.box(c-xi,c+xi,yp+.1,F,lb,lt-.2,GR,'ewt');b.box(c-xi,c+xi,yp-.02,F,lt-.2,lt,'jc_string','ew');b.box(c-xi,c+xi,yp+.02,yp+.1,lb,lb+.14,GR,'ewn')
    text(b,'館學物生',c,yp+.1,lb+.40,.60,'jc_plaqd',KAI,.09,1.95)
    # vestibule: side walls are the piers, back wall with a stepped architrave and the cream door
    yb=F+.9;b.box(c-xi,c+xi,yp+.2,yb,zf-.2,zf,GR,'nb')
    with b.at(c-xi,yb):
        wl(b,2*xi,zf,lb,GR,[(xi-1.12,xi+1.12,zf,zf+3.25,None)])
        for e in(-1,1):
            with b.at(xi+e*xi,-(yb-F)/2,0,-90 if e>0 else 90):wl(b,(yb-F)/2,zf,lb,GR,x0=-(yb-F)/2)
        for x0,x1,z0,z1,d in((xi-1.12-.32,xi-1.12,zf,zf+3.6,.1),(xi+1.12,xi+1.44,zf,zf+3.6,.1),(xi-1.12,xi+1.12,zf+3.25,zf+3.6,.1)):b.box(x0,x1,-d,0,z0,z1,GR,'nb')
        r=.35;w=1.12;D='jc_door';b.box(xi-w,xi-w+.02,0,r,zf,zf+3.25,GR,'wnb');b.box(xi+w-.02,xi+w,0,r,zf,zf+3.25,GR,'enb');b.face([(xi-w,0,zf+3.25),(xi-w,r,zf+3.25),(xi+w,r,zf+3.25),(xi+w,0,zf+3.25)],GR)
        q4(b,xi-w,xi+w,zf,zf+3.25,r,'glass');zt=zf+2.45
        for a,e,z0,z1 in((xi-w,xi-w+.10,zf,zf+3.25),(xi+w-.10,xi+w,zf,zf+3.25),(xi-w,xi+w,zt,zt+.14),(xi-w,xi+w,zf+3.13,zf+3.25),(xi-.05,xi+.05,zf,zt)):b.box(a,e,r-.12,r,z0,z1,D,'n')
        for i in range(1,6):x=xi-w+2*w*i/6;b.box(x-.02,x+.02,r-.07,r,zt+.14,zf+3.13,D,'nbt')
        for e in(-1,1):
            x0,x1=(xi+.05,xi+w-.1) if e>0 else (xi-w+.1,xi-.05);n=3;rw=[(zf+.0,zf+.28),(zf+.72,zf+.86),(zf+1.30,zf+1.42),(zf+1.86,zf+1.98),(zf+2.36,zt)]
            for z0,z1 in rw:b.box(x0,x1,r-.09,r,z0,z1,D,'n')
            for i in range(n+1):x=x0+(x1-x0)*i/n;b.box(max(x0,x-.07),min(x1,x+.07),r-.09,r,zf,zt,D,'nbt')
            if LV>0:b.tube((xi+e*.16,r-.16,zf+1.55),(xi+e*.55,r-.16,zf+1.0),.02,'jc_brown',6)
        if LV>0: # double lamps on both side walls
            for e in(-1,1):
                x=xi+e*1.68
                for k in(-.12,.12):b.lathe([(0,zf+1.95),(.06,zf+1.98),(.075,zf+2.1),(.05,zf+2.32),(0,zf+2.36)],'globe',10,x+k,-.16);b.tube((x+k,-.16,zf+1.96),(x,-.02,zf+1.8),.015,'iron',5)
    # stairs: narrow upper flight between sloping cheeks, wide lower flight round three sides
    zl=1.70;nU=9;tr=.33;yU=yp+.2;w=3.3;r_=(zf-zl)/nU
    for i in range(nU-1):d=tr*(nU-1-i);b.box(c-w/2,c+w/2,yU-d,yU,zl+r_*i,zl+r_*(i+1),'jc_ggran','nbew')
    yL=yU-tr*(nU-1)-.55;wL=9.6
    b.box(c-wL/2,c+wL/2,yL,F-.1,0,zl,'jc_ggran','nb')
    nL=11;rl=zl/nL
    for i in range(nL-1):d=.36*(nL-1-i);b.box(c-wL/2-d,c+wL/2+d,yL-d,F-.17,rl*i,rl*(i+1),'jc_ggran','nb')
    def cheek(x0,x1,ya,yb_,za,zb): # sloping cheek wall from (ya high) to (yb_ low)
        P=[(yb_-.55,zl if False else 0),(ya,0),(ya,za),(ya-.35,za),(yb_,zb),(yb_-.55,zb)]
        with b.at(0,0,0,0):
            for x,fl in((x0,1),(x1,0)):f=[(x,y,z) for y,z in P];b.fill(f if not fl else f[::-1],GR)
            for (y0,z0),(y1,z1) in zip(P[2:],P[3:]+P[:1]):b.face([(x0,y0,z0),(x0,y1,z1),(x1,y1,z1),(x1,y0,z0)],GR)
            if LV>0:
                for (y0,z0),(y1,z1) in((P[2],P[3]),(P[3],P[4]),(P[4],P[5])):
                    for a,e in((x0-.05,x0),(x1,x1+.05)):b.face([(a,y0,z0-.14),(a,y1,z1-.14),(a,y1,z1),(a,y0,z0)] if a<x0 else [(e,y1,z1-.14),(e,y0,z0-.14),(e,y0,z0),(e,y1,z1)],GR)
                    b.face([(x0-.05,y0,z0),(x0-.05,y1,z1),(x0,y1,z1),(x0,y0,z0)],GR);b.face([(x1,y0,z0),(x1,y1,z1),(x1+.05,y1,z1),(x1+.05,y0,z0)],GR)
    for e in(-1,1):
        xa,xb=(c+w/2,c+w/2+.42) if e>0 else (c-w/2-.42,c-w/2);cheek(xa,xb,yp-.26,yU-tr*(nU-1)-.1,zf+.42,zl+.42)
        # outer wall running along the front of the pier and down over the side steps
        ya,yb2=yp-.95,yp-.55;x0=c+e*(w/2+.42);x1=c+e*(wL/2-.1);x2=c+e*(wL/2+2.3);x3=c+e*(wL/2+2.8);P=[(x0,0),(x0,zl+.42),(x1,zl+.42),(x2,.95),(x3,.95),(x3,0)];P=P if e<0 else P[::-1];P=P if area(P)>0 else P[::-1]
        b.xz(P,ya,yb2,GR)
    # green sheet lean-to in front of the west wing
    if LV>=0:
        x0,x1=xW+6,c-HW-9.5
        b.face([(x0,YS-2.3,2.35),(x1,YS-2.3,2.35),(x1,YS-.2,2.8),(x0,YS-.2,2.8)],'jc_green');b.face([(x0,YS-2.3,2.33),(x0,YS-.2,2.78),(x1,YS-.2,2.78),(x1,YS-2.3,2.33)],'jc_green');b.box(x0,x1,YS-2.34,YS-2.28,2.1,2.36,'jc_green')
        for k in range(6):x=x0+.05+(x1-x0-.1)*k/5;b.box(x-.03,x+.03,YS-2.3,YS-2.24,0,2.33,'iron','b')
PLAIN['leafplain']=((.045,.10,.022),.7,0)
# ------------------------------------------------------------------ 校医院
def hosp(s):
    b,rng=s.b,s.rng;W='jc_white';J='jc_joint';A=sp(3,.68,3,'frame_white',.16,'jc_wht',curt=.3,ac=.42,sh=.08);Ab=dict(A,bars='steel',ac=.45);A2=sp(2,.68,2,'frame_white',.16,'jc_wht',curt=.3,ac=.45,sh=.08)
    def three(n,g=1,w=1.5):return lambda L:reg(L,n,w,[(1.25,3.05,dict(A2,bars='steel') if g else A2),(4.75,6.55),(8.25,10.05)],A2,.5)
    def two(n,w=1.5):return lambda L:reg(L,n,w,[(1.2,3.1,dict(A2,bars='steel')),(5.0,7.0)],A2,.45)
    jo=((.9,3.95,7.45),3.4,J);j2=((.9,4.05,7.5),2.8,J)
    # main 3-storey bar south of the inner yard; its south wall is the north side of the entrance court
    block(s,(-27.7,23.8,-11.7,1.1),0,12.2,W,{0:three(14),1:three(3),2:three(14),3:three(3)},'jc_feltg',.7,'jc_wht',('jc_ggran',.5),jo)
    block(s,(-1.2,10.4,-2.4,9.6),0,15.2,W,{1:lambda L:reg(L,2,1.5,[(4.75,6.55),(8.25,10.05)],A2,5.),2:three(3)},'jc_feltg',.8,'jc_wht')
    block(s,(-23.5,25.2,33.5,45.2),0,12.2,W,{0:three(13),1:three(3),2:three(13),3:three(2)},'jc_feltg',.7,'jc_wht',('jc_ggran',.5),jo)
    block(s,(-33.4,-23.5,38.3,45.2),0,8.4,W,{'*':two(2)},'jc_feltg',.5,'jc_wht')
    block(s,(13.6,25.2,21.3,33.5),0,8.4,W,{0:two(3),1:two(3),3:two(3)},'jc_feltg',.5,'jc_wht',('jc_ggran',.5),j2)
    block(s,(-30.3,-17.5,1.1,30.5),0,8.4,W,{1:two(7),3:two(8),2:two(3)},'jc_feltg',.5,'jc_wht')
    block(s,(5.8,9.6,16,33.5),0,3.6,W,{1:lambda L:reg(L,5,1.6,[(1,2.8)],A,.4)},'jc_wht',.2,'jc_wht')
    b.box(-11.5,-6.2,14.5,25,0,3.0,W,'bt');hip(b,-11.7,-6.0,14.3,25.2,3.0,.9,'jc_rust',.3,'gg')
    # south pavilion, 2 storeys: the left wing of the entrance court
    def nside(L): # north wall of the south pavilion as seen in the photograph: 4 tall windows upstairs
        x0=25.2-14.6;return [(25.2-11.9-k*3.3-1.5+10,25.2-11.9-k*3.3+10,z0,z1,S) for k in range(0) for z0,z1,S in((1.,3.,A2),)]+[(1.0+k*3.15,2.5+k*3.15,z0,z1,S) for k in range(4) for z0,z1,S in((1.1,3.1,dict(A2,bars='steel')),(4.95,7.15,A2))]
    block(s,(-8.7,25.2,-38,-24.4),0,8.7,W,{0:two(9),1:two(3),2:nside,3:two(3)},'jc_feltg',.45,'jc_wht',('jc_ggran',.5),j2)
    b.box(-7.5,6,-36.5,-31,8.25,8.75,'jc_cream','b')
    block(s,(-8.7,.4,-24.4,-11.7),0,4.2,W,{3:lambda L:reg(L,3,1.5,[(1.2,3.1)],A2,.45)},'jc_felt',.4,'jc_wht')
    for x0,x1,y0,y1,z,n in((-26,-3,-10,0,11.52,9),(-22,24,35,44,11.52,12),(-29,-19,3,29,7.92,6),(0,24,-37,-30,8.27,6)):s.clutter(R(x0,x1,y0,y1),z,n)
    # ---- entrance block: front x=12.2 facing the court (east)
    xf=12.2;y0,y1=-24.4,-11.7;L=y1-y0;H=10.6
    block(s,(.4,xf,y0,y1),0,7.7,W,None,'jc_feltg',.1,'jc_wht',skip=(1,))
    b.box(xf-3.2,xf+.10,y0+.012,y1-.012,7.65,H,'jc_wht','e');b.box(xf-.25,xf+.18,y0+.02,y1-.02,H-.08,H,'jc_alub','')
    with b.at(xf,y0,0,90):
        bw=L/3;P=sp(4,.6,4,'frame_white',.14,None,curt=.35,sh=.05);Pb=dict(P,bars='steel');o=[]
        for k in range(3):
            for e in(0,1):
                x=bw*k+(.42 if e==0 else bw/2+.12);
                if k!=1:o.append((x,x+1.55,1.75,3.45,Pb))
                o.append((x,x+1.55,5.05,6.5,P))
        o.append((bw+.3,2*bw-.3,.75,3.5,None));wl(b,L,0,7.7,W,o,rng=rng);b.face([(0,-.10,7.65),(0,0,7.65),(L,0,7.65),(L,-.10,7.65)],'jc_wht')
        for x in(bw,2*bw):b.box(x-.10,x+.10,-.16,0,.75,7.6,W,'nb')
        for x in(.05,L-.05):b.box(x-.05,x+.05,-.1,0,0,7.6,W,'nb')
        for z0,z1,d in((3.75,4.35,.35),(6.95,7.6,.22),(4.7,4.98,.08),(1.45,1.7,.08)):
            for k in range(3):
                if z0<2 and k==1:continue
                b.box(bw*k+.1,bw*(k+1)-.1,-d,0,z0,z1,W,'n')
        # sign wall
        q4(b,.02,L-.02,7.72,H-.08,-.104,'jc_wht')
        if LV>=0:
            text(b,'清华大学',L/2-.5,-.12,9.02,1.42,'jc_reds',XING,.05,1.0);text(b,'医院',L/2+3.3,-.12,9.04,1.38,'jc_reds',HEI,.05,1.05);text(b,'TSINGHUA UNIVERSITY HOSPITAL',L/2+1.0,-.12,8.28,.56,'jc_reds',ARI,.04,.98)
            cx,cz,r=L/2-4.05,9.18,.98;oct_=[(cx+u*r,cz+v*r) for u,v in((-.18,-1),(.18,-1),(.18,-.86),(.36,-.86),(.86,-.36),(.86,-.18),(1,-.18),(1,.18),(.86,.18),(.86,.36),(.36,.86),(.18,.86),(.18,1),(-.18,1),(-.18,.86),(-.36,.86),(-.86,.36),(-.86,.18),(-1,.18),(-1,-.18),(-.86,-.18),(-.86,-.36),(-.36,-.86),(-.18,-.86))]
            b.fill([(x,-.125,z) for x,z in oct_],'jc_reds');a,k=.20*r,.62*r;b.fill([(cx+x,-.132,cz+z) for x,z in((-a,-k),(a,-k),(a,-a),(k,-a),(k,a),(a,a),(a,k),(-a,k),(-a,a),(-k,a),(-k,-a),(-a,-a))],'jc_wht')
        # door
        x0,x1=bw+.3,2*bw-.3;q4(b,x0,x1,.75,3.5,.5,'glass')
        for a in(x0,x1):b.box(a-(0 if a==x0 else .02),a+(.02 if a==x0 else 0),0,.5,.75,3.5,W,'nbt'+('w' if a==x0 else 'e'))
        b.face([(x0,0,3.5),(x0,.5,3.5),(x1,.5,3.5),(x1,0,3.5)],W);b.face([(x0,0,.75),(x1,0,.75),(x1,.5,.75),(x0,.5,.75)],'granite')
        for i in range(5):x=x0+(x1-x0)*i/4;b.box(max(x0,x-.07),min(x1,x+.07),.40,.5,.75,3.5,'jc_brass','nb')
        for z in(.75,3.02,3.4):b.box(x0,x1,.41,.5,z,z+.1,'jc_brass','n')
        if LV>0:
            for x in(x0+(x1-x0)*q_ for q_ in(.22,.28,.47,.53,.72,.78)):b.tube((x,.34,1.45),(x,.34,2.6),.018,'steel',6)
            for x,m in((bw-.95,'jc_brass'),(2*bw+.85,'jc_brass')):b.box(x-.35,x+.35,-.14,-.08,2.55,2.95,m,'n')
        # canopy with the lettering
        b.box(bw-.75,2*bw+.75,-1.5,0,3.72,4.32,'jc_wht','');b.box(bw-.75,2*bw+.75,-1.52,-1.5,3.72,3.8,'jc_alub','n')
        if LV>=0:
            text(b,'Outpatient Department',L/2,-1.5,3.9,.32,'jc_reds',ARI,.04,1.08)
            for ch,x in(('门',L/2-.9),('诊',L/2+.9)):text(b,ch,x,-.75,4.52,.86,'jc_reds',HEI,.08);b.box(x-.02,x+.02,-.75,-.72,4.3,4.6,'steel','b')
            for x in(L/2-1.7,L/2-.3,L/2+.3,L/2+1.7):b.tube((x,-.74,4.55),(x*.6+L/2*.4,-.1,4.33),.02,'iron',5)
        # steps, flank walls and the two curved ramps
        b.box(x0-.4,x1+.4,-1.5,0,0,.75,'granite','nb');steps(b,L/2,x1-x0+.8,.75,'granite',.34,-1.5,5)
        for e in(-1,1):
            xa=L/2+e*((x1-x0)/2+.4);xb=L/2+e*(L/2-1.6);b.box(min(xa,xb),max(xa,xb),-1.95,0,0,1.05,'jc_ggran','nb')
            if LV>=0:
                for k in range(8):
                    u,v=k/8,(k+1)/8;f=lambda t:(xb+e*1.45*math.sin(t*1.2),-1.95-2.3*t,1.05-.62*t);p,r=f(u),f(v);w=.28
                    P=[(p[0]-w/2,p[1]),(p[0]+w/2,p[1]),(r[0]+w/2,r[1]),(r[0]-w/2,r[1])];b.face([(*P[3],r[2]),(*P[2],r[2]),(*P[1],p[2]),(*P[0],p[2])],'jc_ggran');b.face([(*P[1],0),(*P[1],p[2]),(*P[2],r[2]),(*P[2],0)],'jc_ggran');b.face([(*P[0],0),(*P[3],0),(*P[3],r[2]),(*P[0],p[2])],'jc_ggran')
                    if k==7:b.face([(*P[3],0),(*P[2],0),(*P[2],r[2]),(*P[3],r[2])],'jc_ggran')
        for x,z in((.95,.35),(2.5,.35),(L-2.6,.9),(L-1.3,.55),(1.1,4.4),(bw*2+.6,4.45),(bw*2+1.9,4.4)):acu(b,x,z,1.05)
    # cables strung round the court
    if LV>1:
        for (p,q_) in(((24.5,-24.52,4.1),(xf+.2,-24.52,3.95)),((xf+.2,-11.58-.24,3.95),(23.4,-11.82,4.25))):
            for d in(0,.07,.13):
                pr=None
                for k in range(9):
                    t=k/8;v=(p[0]+(q_[0]-p[0])*t,p[1]+(.06 if p[1]<-20 else -.0),p[2]+(q_[2]-p[2])*t-.5*math.sin(t*math.pi*3)**2*.5-d)
                    if pr:b.tube(pr,v,.016,'iron',4)
                    pr=v
# ------------------------------------------------------------------ garden pavilions: curved tile roofs, painted beams, lattices
def bar(b,p,q,w,h,m,top=False):
    """slanted timber from p to q (centre line of its top), w wide, h deep"""
    p,q=V(p),V(q);d=q-p;t=V((-d.y,d.x,0))
    if t.length<1e-6:return
    t=t.normalized()*w/2;u=V((0,0,-h));b.face([p-t+u,p-t,p+t,p+t+u],m);top and b.face([p-t,q-t,q+t,p+t],m);b.face([p-t,q-t,q-t+u,p-t+u][::-1],m);b.face([p+t,q+t,q+t+u,p+t+u],m);b.face([p-t+u,p+t+u,q+t+u,q-t+u],m)
    b.face([q-t+u,q+t+u,q+t,q-t],m)
def rib(b,P,w,h,m,round_=False,end=True):
    """raised moulding along a polyline lying on a roof"""
    P=[V(p) for p in P];S=[]
    pr=[(-1,0),(-.75,.72),(0,1),(.75,.72),(1,0)] if round_ and LV>1 else [(-1,0),(-.55,1),(.55,1),(1,0)] if LV>=1 else [(-1,0),(0,1),(1,0)]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);t=V((-d.y,d.x,0));t=t.normalized() if t.length>1e-6 else V((1,0,0));S.append([p+t*(a*w/2)+V((0,0,c*h)) for a,c in pr])
    for A,C in zip(S,S[1:]):
        for k in range(len(pr)-1):b.face([A[k+1],A[k],C[k],C[k+1]],m,smooth=round_)
        if w>.15:b.face([A[0],A[-1],C[-1],C[0]],m)
    if end:b.face([p for p in S[0]],m);b.face([p for p in S[-1]][::-1],m)
def slope(b,H,ap,run,zf,lift,out,m,sp_=.24,nu=8,nt=6,capm=None,t0=0.,reach=.62,rw=.13,rh=.065,fx=1.):
    """one curved tiled slope facing -y in the current frame: eave at y=-ap, depth run, half width H(t), height zf(t); corners rise by lift and flare by out"""
    if LV<1:nu,nt=(4,3) if LV==0 else (2,2)
    def G(u,t):return max(0.,(abs(u)-(1-reach))/reach)**2.1*(1-t)**2
    def S(u,t):g=G(u,t);return V((u*(H(t)+out*fx*g),-(ap-run*t)-out*g,zf(t)+lift*g))
    T=[t0+(1-t0)*k/nt for k in range(nt+1)];U=[-1+2*k/nu for k in range(nu+1)]
    if abs(zf(1)-zf(.99))<1e-9:pass
    for a,c in zip(T,T[1:]):
        for u,v in zip(U,U[1:]):
            q=[S(u,a),S(v,a),S(v,c),S(u,c)]
            if H(c)<1e-3:q=q[:3]
            b.face(q,m,smooth=True)
    if LV>=1:
        n=int(H(t0)/sp_)
        for k in range(-n,n+1):
            x=k*sp_
            # how far up this rib runs
            lo=1.
            for j in range(0,41):
                t=t0+(1-t0)*j/40
                if H(t)<abs(x)-.02:lo=max(t0,t-1/40);break
            if lo<t0+.04:continue
            ns=max(2,round((lo-t0)*(6 if LV>1 else 3)));P=[S(max(-1,min(1,x/max(H(t),1e-6))),t) for t in[t0+(lo-t0)*j/ns for j in range(ns+1)]];rib(b,P,rw,rh,capm or m,True)
            if t0==0 and LV>1:
                p=P[0];b.fill([(p.x+rw*.52*math.cos(a_),p.y-.015,p.z+.012+rw*.52*math.sin(a_)) for a_ in[2*math.pi*i/8 for i in range(8)]],capm or m)
    return S
def under(b,S,H,ap,ycol,zcol,lift,cols_=('jc_red','jc_green'),sp_=.21,nu=8,tilem='jc_tgrey',m='jc_dred'):
    """eave edge, soffit and two rows of rafters below a slope S; the wall/beam line is y=-ycol at height zcol"""
    if LV<1:nu=4 if LV==0 else 2
    U=[-1+2*k/nu for k in range(nu+1)];k_=ycol/ap
    for u,v in zip(U,U[1:]):
        p,q=S(u,0),S(v,0);d=lambda z:V((0,0,-z))
        b.face([p+d(.09),q+d(.09),q,p],tilem);e=lambda r,z,y:V((r.x,r.y+y,r.z-z))
        b.face([e(p,.17,.05),e(q,.17,.05),e(q,.09,.05),e(p,.09,.05)],cols_[0]);b.face([e(p,.09,0),e(p,.09,.05),e(q,.09,.05),e(q,.09,0)],tilem)
        b.face([e(p,.17,.05),V((u*H(0)*k_,-ycol,zcol)),V((v*H(0)*k_,-ycol,zcol)),e(q,.17,.05)],m)
    run=S(0,1).y-S(0,0).y;ti=(ap-ycol)/run if run else 1;k0=4 if LV>0 else 2   # board inside the eave and the underside of the tiles, seen by who stands in the pavilion
    if ti<.95:
        T=[ti+(1-ti)*k/k0 for k in range(k0+1)];U2=U[::2] if nu>3 else U;w=V((0,0,-.09))
        for u,v in zip(U2,U2[1:]):
            p,q=S(u,ti)+w,S(v,ti)+w;b.face([(q.x,-ycol,zcol-.07),(p.x,-ycol,zcol-.07),p,q],m)
            for a,c in zip(T,T[1:]):f=[S(u,a)+w,S(u,c)+w,S(v,c)+w,S(v,a)+w];b.face(f if H(c)>1e-3 else [f[0],f[1],f[3]],m)
    if LV<1:return
    n=int(2*H(0)/sp_)
    for i in range(n):
        x=-H(0)+(i+.5)*2*H(0)/n;u=x/H(0);p=S(u,0);w=V((x*k_ if abs(x)>ycol*.9 or True else x,-ycol+.05,zcol+.02))
        a=V((p.x,p.y+.07,p.z-.16));c=a.lerp(w,.98);mid=a.lerp(w,.42);bar(b,a,c,.075,.08,cols_[1])
        if LV>1:
            r=V((mid.x,mid.y,mid.z-.075));bar(b,r,V((c.x,c.y,c.z-.08)),.085,.085,cols_[1]);q=V((a.x,a.y-.004,a.z));b.face([q+V((-.03,0,-.07)),q+V((.03,0,-.07)),q+V((.03,0,-.012)),q+V((-.03,0,-.012))],'jc_gold')
def lattice(b,x0,x1,z0,z1,fr='jc_red',m='jc_green',y=0.,t=.045,step=.34):
    """步步锦 style panel"""
    for a,c,e,g in((x0,x1,z0,z0+t),(x0,x1,z1-t,z1),(x0,x0+t,z0,z1),(x1-t,x1,z0,z1)):b.box(a,c,y-t/2,y+t/2,e,g,fr,'')
    if LV<1:return
    w=.018;x0+=t;x1-=t;z0+=t;z1-=t;h=z1-z0
    for f in(.33,.67):b.box(x0,x1,y-w/2,y+w/2,z0+h*f-w/2,z0+h*f+w/2,m,'ew')
    n=max(2,int((x1-x0)/step))
    for k in range(n+1):
        x=x0+(x1-x0)*k/n
        if 0<k<n:b.box(x-w/2,x+w/2,y-w/2,y+w/2,z0,z0+h*.33,m,'tb');b.box(x-w/2,x+w/2,y-w/2,y+w/2,z0+h*.67,z1,m,'tb')
        if k<n:xm=x+(x1-x0)/n/2;b.box(xm-w/2,xm+w/2,y-w/2,y+w/2,z0+h*.33,z0+h*.67,m,'tb')
def beam(b,x0,x1,z0,z1,plain=False,y=-.09,th=.18,pic=True):
    """painted architrave between two columns: green ends, blue boxes with gold lines, a landscape in a scalloped frame (Suzhou style), or plain red"""
    if plain:b.box(x0,x1,y,y+th,z0,z1,'jc_red','ew');return
    h=z1-z0;a=z0+h*.40;c=z0+h*.62;L=x1-x0
    b.box(x0,x1,y,y+th,z0,a,'jc_green','ew');b.box(x0,x1,y+.03,y+th-.03,a,c,'jc_red','ewtb');b.box(x0,x1,y,y+th,c,z1,'jc_blue','ew')
    if LV<1:return
    for f,sg in((y-.003,1),(y+th+.003,-1)):
        def Q(u0,u1,v0,v1,m,o=0.):q=[(u0,f-o*sg,v0),(u1,f-o*sg,v0),(u1,f-o*sg,v1),(u0,f-o*sg,v1)];b.face(q if sg>0 else q[::-1],m)
        for z in(z0+.012,a-.03,c+.012,z1-.03):Q(x0,x1,z,z+.014,'jc_gold')
        for e in(0,1):
            for u,w_,m1,m2 in((.03,.05,'jc_blue','jc_green'),(.10,.05,'jc_gold','jc_gold'),(.18,.16,'jc_blue','jc_green')):
                p=x0+u if e==0 else x1-u-w_;Q(p,p+w_,z0+.03,a-.035,m1,.001);Q(p,p+w_,c+.03,z1-.035,m2,.001)
        if pic:
            r=min(h*.95,L*.24);xc=(x0+x1)/2;zt=z1
            for rr,m,o in((r,'jc_gold',.002),(r*.93,'jc_wht',.004),(r*.86,'jc_reds',.006),(r*.80,'jc_wht',.008),(r*.7,'jc_greenlt',.010)):
                P=[(xc+1.45*rr*math.cos(t_),f-o*sg,zt-rr*.98*abs(math.sin(t_))**.8) for t_ in[math.pi+math.pi*i/14 for i in range(15)]];P=[(p[0],p[1],max(p[2],z0+.002)) for p in P]
                b.fill(P if sg>0 else P[::-1],m)
def qti(b,x,z,sg,m='jc_green',y=0.):
    """carved spandrel under a hanging lattice"""
    P=[(0,0),(sg*.36,0),(sg*.36,-.05),(sg*.24,-.09),(sg*.2,-.15),(sg*.09,-.19),(sg*.05,-.30),(0,-.30)];P=[(x+a,z+c) for a,c in P];P=P if area(P)>0 else P[::-1]
    if LV>0:b.xz(P,y-.02,y+.02,m)
def seat(b,x0,x1,z,m='jc_red',lat='jc_green',h=.48,y=0.):
    b.box(x0,x1,y-.17,y+.17,z+h-.07,z+h,m,'');lattice(b,x0,x1,z+.05,z+h-.07,m,lat,y,.05,.3)
def finial(b,z,k=1.,m='jc_stone',seg=16):b.lathe([(.30*k,z-.15),(.30*k,z+.12*k),(.24*k,z+.16*k),(.24*k,z+.30*k),(.33*k,z+.36*k),(.34*k,z+.44*k),(.2*k,z+.50*k),(.17*k,z+.6*k),(.23*k,z+.95*k),(.22*k,z+1.0*k),(0,z+1.0*k)],m,seg if LV>0 else 6)
def polyroof(b,n,ap,rt,ze,zt,lift,out,m,ycol,zcol,rot=0.,k=.5,capm='jc_tgrey',tilem=None,cap=.17,colr=('jc_red','jc_green'),sof='jc_dred'):
    tn=math.tan(math.pi/n);run=ap-rt;H=lambda t:(ap-run*t)*tn;zf=lambda t:ze+(zt-ze)*(k*t+(1-k)*t*t)
    for i in range(n):
        with b.at(0,0,0,rot+360/n*i):
            S=slope(b,H,ap,run,zf,lift,out,m,capm=tilem,fx=tn);under(b,S,H,ap,ycol,zcol,lift,colr,tilem=capm,m=sof)
            ns=(7 if LV>0 else 3 if LV==0 else 2);P=[S(1,j/ns*.985) for j in range(ns+1)]
            d=(P[0]-P[1]).normalized();P=[P[0]+d*.10+V((0,0,.10 if LV>=0 else 0))]+P;rib(b,P,cap,cap*1.15,capm);LV>0 and rib(b,[p+V((0,0,cap*1.1)) for p in P[1:]],cap*.6,.05,capm)
def hetang(b):
    """荷塘月色亭: hexagon, 6 red columns, grey tiles with high corners, stone vase"""
    n=6;a=2.0;apc=a;tn=math.tan(math.pi/6);hs=a*tn+.0;zf=.46;zt=zf+3.3
    P=lambda ap:[(ap/math.cos(math.pi/6)*math.cos(math.radians(-90-30+60*i)),ap/math.cos(math.pi/6)*math.sin(math.radians(-90-30+60*i))) for i in range(6)]
    b.prism(P(3.0),0,zf-.14,'jc_ggran',False);b.prism(P(3.08),zf-.14,zf,'jc_stone')
    with b.at(0,-3.08):
        for k,(w,z,d) in enumerate(((2.0,.30,.42),(2.6,.15,.84))):b.box(-w/2,w/2,-d,-d+.44,0,z,'jc_stone','bn')
    for x,y in P(apc):cols(b,.155,zf+.04,zt+.25,'jc_red',x,y,14);b.lathe([(.24,zf),(.24,zf+.05),(.17,zf+.10)],'jc_stone',14 if LV>0 else 6,x,y)
    for i in range(6):
        with b.at(0,0,0,60*i):
            with b.at(0,-apc):
                w=hs-.13;b.box(-w,w,-.06,.06,zt-.02,zt+.52,'jc_dred','ew');lattice(b,-w,w,zt-.44,zt-.02,y=0,t=.055)
                for e in(-1,1):
                    qti(b,e*w,zt-.44,-e)
                    if LV>0: # painted post ends and cloud bracket at the column head
                        x=e*(w-.17);q4(b,x-.05,x+.05,zt,zt+.5,-.066,'jc_blue');q4(b,x-.09,x-.055,zt,zt+.5,-.066,'jc_green');q4(b,x+.055,x+.09,zt,zt+.5,-.066,'jc_gold')
                if i!=0 and i!=3:seat(b,-w,w,zf)
                else:
                    for e in(-1,1):seat(b,min(e*w,e*(w-.62)),max(e*w,e*(w-.62)),zf)
            r=apc/math.cos(math.pi/6)
            with b.at(r*math.sin(math.radians(30)),-r*math.cos(math.radians(30)),0,30):
                if LV>=0:
                    for z,l in((zt+.02,.34),(zt+.22,.5),(zt+.42,.72)):b.box(-.07,.07,-l,.1,z,z+.17,'jc_green','');LV>0 and b.box(-.072,.072,-l-.002,-l+.05,z+.03,z+.14,'jc_gold','')
    if LV>0:
        with b.at(0,apc):
            b.box(-.72,.72,-.12,-.06,zt-.30,zt+.14,'jc_black','');text(b,'色月塘荷',0,-.12,zt-.16,.27,'jc_gold',XING,.02,1.05)
    polyroof(b,6,3.0,.18,zt+.52,zt+1.75,.62,.32,'jc_stile',apc+.02,zt+.55,colr=('jc_dred','jc_green'),sof='jc_dred',cap=.2,capm='jc_stone',tilem='jc_stone');finial(b,zt+1.86,.95)
def railing(b,p,q,z,hp=1.32,step=1.55,m='jc_marble',ends=(1,1),dz=0.,panel=True):
    """carved stone balustrade: posts with bud heads, solid slabs with roundels"""
    L=math.dist(p,q);n=max(1,round(L/step))
    with b.at(p[0],p[1],0,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))):
        for i in range(n+1):
            x=L*i/n;zz=z+dz*i/n
            if (i==0 and not ends[0]) or (i==n and not ends[1]):continue
            b.box(x-.11,x+.11,-.11,.11,zz,zz+hp-.38,m,'b')
            if LV>=0:b.lathe([(.085,zz+hp-.38),(.085,zz+hp-.34),(.125,zz+hp-.31),(.135,zz+hp-.2),(.10,zz+hp-.06),(.07,zz+hp-.04),(.07,zz+hp-.01),(0,zz+hp)],m,10 if LV>0 else 6,x,0)
        for i in range(n):
            a,c=L*i/n+.11,L*(i+1)/n-.11;za,zc=z+dz*i/n,z+dz*(i+1)/n;h=.80
            f=[(a,-.055,za),(c,-.055,zc),(c,-.055,zc+h),(a,-.055,za+h)];b.face(f,m);b.face([(x,.055,y_) for x,_,y_ in f][::-1],m);b.face([(a,-.08,za+h),(c,-.08,zc+h),(c,.08,zc+h),(a,.08,za+h)],m)
            for s_ in(-1,1):g=[(a,s_*.08,za+h-.13),(c,s_*.08,zc+h-.13),(c,s_*.08,zc+h),(a,s_*.08,za+h)];b.face(g if s_<0 else g[::-1],m)
            if LV>0 and not dz:
                for s_ in(-1,1):
                    with b.at((a+c)/2,0,0,0 if s_<0 else 180):
                        w=(c-a)/2;zc_=za+.42;b.box(-w+.08,w-.08,-.075,-.055,za+.08,za+.15,m,'n')
                        for x0_ in((-w*.5,w*.5) if w>.5 else (0,)):
                            for t in range(16):
                                u,v=t*math.pi/8,(t+1)*math.pi/8;F=lambda r,o,y:(x0_+r*math.cos(o),y,zc_+r*math.sin(o));b.face([F(.15,u,-.08),F(.19,u,-.08),F(.19,v,-.08),F(.15,v,-.08)],m);b.face([F(.19,u,-.08),F(.19,u,-.055),F(.19,v,-.055),F(.19,v,-.08)],m)
def linglingge(s):
    """零零阁: octagon with green glazed tiles, white balcony, round green roof; stone terrace and carved balustrade; spiral stair inside"""
    b=s.b;b.push(Matrix.Translation((.4,-.5,0))@Matrix.Rotation(math.radians(6-s.A),4,'Z'));zf=1.45;ac=3.55;a_t=6.9;tn=math.tan(math.pi/8)
    oc=lambda ap,r0=22.5:[(ap/math.cos(math.pi/8)*math.cos(math.radians(-90-r0+45*i)),ap/math.cos(math.pi/8)*math.sin(math.radians(-90-r0+45*i))) for i in range(8)]
    b.prism(oc(a_t),0,zf-.18,'jc_ggran',False);b.prism(oc(a_t+.1),zf-.18,zf,'jc_marble');q=oc(a_t-.12);sw=1.55
    for i in range(8):
        p,r=q[i],q[(i+1)%8]
        if i==0:
            for e in(-1,1):A,Bq=((p,(-sw,p[1])) if e<0 else ((sw,p[1]),r));railing(b,A,Bq,zf,ends=(1,1))
        else:railing(b,p,r,zf,ends=(0,1) if i<7 else (0,0))
    # stair to the south with side rails
    n=8;r_=zf/n;y0=-a_t-.08
    for i in range(n-1):d=.33*(n-1-i);b.box(-sw+.12,sw-.12,y0-d,y0+.05,r_*i,r_*(i+1),'jc_marble','nb')
    for e in(-1,1):
        x=e*sw;yb=y0-.33*(n-1)-.1;P=[(0,yb),(zf-.0,y0)]
        f=[(x-.14,y0,0),(x-.14,y0,zf),(x-.14,yb,.12),(x-.14,yb,0)];b.face(f[::-1],'jc_marble');b.face([(p[0]+.28,p[1],p[2]) for p in f],'jc_marble');b.face([(x-.14,yb,.12),(x+.14,yb,.12),(x+.14,y0,zf),(x-.14,y0,zf)][::1],'jc_marble');b.face([(x-.14,yb,0),(x+.14,yb,0),(x+.14,yb,.12),(x-.14,yb,.12)],'jc_marble')
        L=y0-yb-.7;railing(b,(x,y0-.12),(x,yb+.62),zf-.02,1.32,1.2,dz=-(zf-.45),ends=(0,1))
        if LV>=0:b.box(x-.09,x+.09,yb,yb+.5,.1,.52,'jc_marble','b');b.tube((x-.1,yb+.12,.42),(x+.1,yb+.12,.42),.16,'jc_marble',10)
    # lower storey
    zc=zf+3.35;hs=ac*tn
    for x,y in oc(ac):cols(b,.18,zf+.04,zc+.55,'jc_red',x,y,16);b.lathe([(.27,zf),(.27,zf+.05),(.2,zf+.1)],'jc_marble',14 if LV>0 else 6,x,y)
    for i in range(8):
        with b.at(0,0,0,45*i):
            with b.at(0,-ac):
                w=hs-.15;b.box(-w,w,-.10,.10,zc-.02,zc+.42,'jc_red','ew');b.box(-w,w,-.05,.05,zc+.42,zc+.95,'jc_red','ew');lattice(b,-w,w,zc-.42,zc-.02,'jc_red','jc_green',0,.05,.3)
                for e in(-1,1):qti(b,e*w,zc-.42,-e)
                if i%4!=0:seat(b,-w,w,zf)
                else:
                    for e in(-1,1):seat(b,min(e*w,e*(w-.55)),max(e*w,e*(w-.55)),zf)
                if i==0 and LV>=0:b.box(-.66,.66,-.36,-.29,zc+.28,zc+.83,'jc_brass','');[b.box(x-.03,x+.03,-.30,-.05,zc+.6,zc+.66,'jc_red','n') for x in(-.45,.45)];text(b,'零零閣',0,-.36,zc+.42,.34,'jc_green',KAI,.02,1.12)
            r=ac/math.cos(math.pi/8)
            with b.at(r*math.sin(math.radians(22.5)),-r*math.cos(math.radians(22.5)),0,22.5):
                if LV>=0:
                    for z,l,w in((zc+.40,.42,.16),(zc+.62,.6,.14),(zc+.80,.85,.12)):b.box(-w/2,w/2,-l,.2,z,z+.15,'jc_red','')
                    for d in(-22.5,22.5):b.push(Matrix.Rotation(math.radians(d),4,'Z'));b.box(-.38,.38,-.11,.11,zc+.42,zc+.58,'jc_red','');b.pop()
    ze=zc+1.0;polyroof(b,8,5.0,2.75,ze,ze+1.05,.55,.28,'jc_gtile',ac+.05,zc+.98,colr=('jc_red','jc_red'),sof='jc_dred',capm='jc_tgreen',tilem='jc_tgreen',cap=.2)
    # balcony
    zb=ze+.75;b.prism(oc(2.55),zb-.3,zb+.38,'jc_wht',False);b.prism(oc(2.85),zb+.38,zb+.62,'jc_wht',False);soffit(b,oc(2.85),zb+.38,'jc_wht');b.prism(oc(2.98),zb+.62,zb+.86,'jc_wht',True);soffit(b,oc(2.98),zb+.62,'jc_wht');zd=zb+.86;q=oc(2.8)
    b.fill([(x,y,zc+.95) for x,y in oc(ac)][::-1],'jc_wht') # ceiling of the open storey
    for i in range(8):
        p,r=q[i],q[(i+1)%8];L=math.dist(p,r)
        b.box(p[0]-.10,p[0]+.10,p[1]-.10,p[1]+.10,zd,zd+1.12,'jc_wht','b')
        if LV>=0:
            with edge(b,p,r):
                b.box(.1,L-.1,-.07,.07,zd,zd+.52,'jc_wht','ewb');b.box(.1,L-.1,-.08,.08,zd+.78,zd+.95,'jc_wht','ew')
                for k in(-1,0,1):x=L/2+k*L*.36;w=.13 if k==0 else .1;b.box(x-w,x+w,-.06,.06,zd+.52,zd+.78,'jc_wht','tb')
    ru=1.75;zu=zd+2.45
    for i in range(8):t=math.radians(-90-22.5+45*i);cols(b,.115,zd,zu+.35,'jc_red',ru*math.cos(t),ru*math.sin(t),12)
    seg=32 if LV>0 else 16 if LV==0 else 8
    b.lathe([(ru-.07,zu),(ru+.09,zu),(ru+.09,zu+.38),(ru+.03,zu+.38),(ru+.03,zu+.7)],'jc_red',seg)
    b.lathe([(ru-.07,zu+.7),(ru-.07,zu)],'jc_red',seg)
    if LV>0:
        b.lathe([(ru+.02,zu-.05),(ru+.02,zu)],'jc_green',seg);b.lathe([(ru-.02,zu-.34),(ru+.02,zu-.34),(ru+.02,zu-.30),(ru-.02,zu-.30)],'jc_red',seg)
    Z0=zu+.60;pr=[(3.0,Z0),(2.45,Z0+.36),(1.85,Z0+.86),(1.2,Z0+1.36),(.6,Z0+1.72),(.2,Z0+1.86),(0,Z0+1.88)];b.lathe(pr,'jc_gtile',seg);b.lathe([(ru,zu+.68),(2.9,Z0-.16),(2.98,Z0-.10),(3.0,Z0)][::1],'jc_dred',seg)
    if LV>0:
        for i in range(60):
            t=2*math.pi*i/60;P=[(r*math.cos(t),r*math.sin(t),z+.004) for r,z in(pr[:5] if i%2==0 else pr[:3])];rib(b,P,.14,.07,'jc_tgreen',True)
            if LV>1:
                with b.at(3.0*math.cos(t),3.0*math.sin(t),0,math.degrees(t)+90):disc(b,0,Z0+.01,.075,-.02,'jc_tgreen',8)
                a=(2.86*math.cos(t),2.86*math.sin(t),Z0-.12);bar(b,a,(1.85*math.cos(t),1.85*math.sin(t),zu+.70),.07,.08,'jc_red')
    b.lathe([(.26,Z0+1.8),(.26,Z0+2.0),(.16,Z0+2.05),(.27,Z0+2.25),(.2,Z0+2.45),(.07,Z0+2.55),(.05,Z0+2.8),(0,Z0+2.85)],'jc_tgreen',12 if LV>0 else 6)
    # spiral stair
    cols(b,.07,zf,zd+.9,'jc_rust',0,0,10)
    if LV>0:
        N=22;pv=None
        for i in range(N):
            t=math.radians(200+i*27);z=zf+.18+(zd-zf-.2)*i/N;u=math.radians(13);P=[(.05*math.cos(t),.05*math.sin(t)),(1.0*math.cos(t-u),1.0*math.sin(t-u)),(1.0*math.cos(t+u),1.0*math.sin(t+u))]
            b.prism(P,z,z+.05,'jc_rust',True,True);o=(.98*math.cos(t),.98*math.sin(t));b.tube((*o,z),(*o,z+.9),.012,'iron',4);n_=(*o,z+.9)
            if pv:b.tube(pv,n_,.022,'iron',5)
            pv=n_
    b.pop()
def linyi(s):
    """临漪榭: square pavilion 晗亭 (N), five-bay gallery with green columns, xieshan hall on the water (S), stone platform. World positions from the satellite."""
    b=s.b;b.push(Matrix.Rotation(math.radians(-s.A),4,'Z')@Matrix.Translation((-s.cx,-s.cy,0))) # world coordinates from here
    b.push(Matrix.Translation((0,0,0)));zf=.62;rt=math.radians(4)
    ped=lambda q,z0,z1:(b.prism(q,z0,z1-.13,'jc_marble',False),b.sweep(q,[(0,z1-.13),(.06,z1-.13),(.06,z1),(0,z1)],'jc_stone',True),b.fill([(x,y,z1) for x,y in q],'jc_stone'))
    def colr(x,y,z1,m,r=.15,sq=False):
        if sq:b.box(x-.075,x+.075,y-.075,y+.075,zf+.06,z1,m,'b');LV>0 and b.box(x-.11,x+.11,y-.11,y+.11,zf,zf+.07,'jc_marble','b')
        else:cols(b,r,zf+.05,z1,m,x,y,14);b.lathe([(r*1.55,zf),(r*1.55,zf+.05),(r*1.1,zf+.09)],'jc_marble',12 if LV>0 else 6,x,y)
    # --- square pavilion
    with b.at(-437.4,-229.3,0,4):
        h=2.15;zc=zf+3.15;ped(R(-h-.75,h+.75,-h-.75,h+.75),-1.0,zf)
        for sx in(-1,1):
            for sy in(-1,1):
                colr(sx*h,sy*h,zc+.5,'jc_red',.16)
                if LV>=0:
                    with b.at(sx*h,sy*h,0,math.degrees(math.atan2(sy,sx))+90):
                        for z,l in((zc+.12,.42),(zc+.34,.7)):b.box(-.08,.08,-l,.15,z,z+.19,'jc_green','')
        for i in range(4):
            with b.at(0,0,0,90*i):
                with b.at(0,-h):
                    w=h-.15;beam(b,-w,w,zc-.02,zc+.55);lattice(b,-w,w,zc-.42,zc-.03,'jc_red','jc_green',0,.05);[qti(b,e*w,zc-.42,-e,'jc_blue') for e in(-1,1)]
                    if i in(1,3):seat(b,-w,w,zf)
                    else:
                        for e in(-1,1):seat(b,min(e*w,e*(w-1.1)),max(e*w,e*(w-1.1)),zf)
        if LV>0:
            with b.at(0,h):b.box(-.62,.62,-.16,-.10,zc-.02,zc+.50,'jc_black','');text(b,'亭晗',0,-.16,zc+.10,.3,'jc_gold',XING,.02,1.5)
        polyroof(b,4,3.55,.16,zc+.58,zc+2.55,.5,.3,'jc_stile',h+.05,zc+.60,capm='jc_stone',tilem='jc_tgrey',cap=.2);finial(b,zc+2.62,.95)
    # --- hall on the water: 4 x 2 red columns, hip-and-gable roof with rolled ridge
    with b.at(-425.6,-243.6,0,0):
        X,Y=3.75,2.75;zc=zf+3.35;ped(R(-X-.7,X+.7,-Y-.15,Y+.75),-1.0,zf);b.box(-X-.7,X+.7,-Y-.85,-Y-.15,zf-.28,zf,'jc_stone','n')
        for x in(-X-.4,-1.3,1.3,X+.4):b.box(x-.17,x+.17,-Y-.8,-Y-.45,-1.4,zf-.28,'jc_marble','bt')
        xs=(-X,-1.35,1.35,X)
        for x in xs:
            for y in(-Y,Y):colr(x,y,zc+.5,'jc_red',.16)
        for y,rr in((-Y,0),(Y,180)):
            with b.at(0,y,0,rr):
                for a,c in zip(xs,xs[1:]):
                    a_,c_=a+.15,c-.15;beam(b,a_,c_,zc-.02,zc+.55);lattice(b,a_,c_,zc-.42,zc-.03,'jc_red','jc_green',0,.05);[qti(b,x_,zc-.42,e,'jc_blue') for x_,e in((a_,1),(c_,-1))]
                    if not(rr==180 and a==-1.35):seat(b,a_,c_,zf)
        for x,rr in((-X,-90),(X,90)):
            with b.at(x,0,0,rr):
                beam(b,-Y+.15,Y-.15,zc-.02,zc+.55);lattice(b,-Y+.15,Y-.15,zc-.42,zc-.03,'jc_red','jc_green',0,.05)
                for e in(-1,1):seat(b,min(e*(Y-.15),e*.8),max(e*(Y-.15),e*.8),zf);qti(b,e*(Y-.15),zc-.42,-e,'jc_blue')
        EX,EY=X+1.25,Y+1.25;xg=X-.35;ze,zr=zc+.58,zc+2.75;zf_=lambda t:ze+(zr-ze)*(.62*t+.38*t*t)-(.16*max(0,(t-.86)/.14)**2);H=lambda t:max(EX-EY*t,xg);t1=(EX-xg)/EY
        for r in(0,180):
            with b.at(0,0,0,r):S=slope(b,H,EY,EY,zf_,.5,.28,'jc_stile',capm='jc_tgrey',nt=8);under(b,S,H,EY,Y+.05,zc+.60,.5,tilem='jc_stone')
            with b.at(0,0,0,r):
                P=[S(1,t) for t in((t1*k/3) for k in range(4))];P=[P[0]+(P[0]-P[1]).normalized()*.1+V((0,0,.1))]+P;rib(b,P,.2,.22,'jc_stone');P=[S(-1,t) for t in((t1*k/3) for k in range(4))];P=[P[0]+(P[0]-P[1]).normalized()*.1+V((0,0,.1))]+P;rib(b,P,.2,.22,'jc_stone')
                for e in(-1,1):rib(b,[S(e*.985,t1+(1-t1)*k/6) for k in range(7)],.22,.2,'jc_stone')
        for r in(90,-90):
            with b.at(0,0,0,r):
                He=lambda t:EY-(EX-xg+.32)*t;run=EX-xg+.32;zz=lambda t:zf_(t*run/EY)
                S=slope(b,He,EX,run,zz,.5,.28,'jc_stile',capm='jc_tgrey',nt=3);under(b,S,He,EX,X+.05,zc+.60,.5,tilem='jc_stone')
                yg=xg-.30;T=[t1+(1-t1)*k/6 for k in range(7)];g=[(-EY*(1-t),zf_(t)-.02) for t in T];g=g+[(-a,z) for a,z in g[::-1][1:]]
                b.fill([(a,-yg,z) for a,z in g] if area(g)>0 else [(a,-yg,z) for a,z in g][::-1],'jc_red');b.fill([(a,-yg+.03,z) for a,z in g][::-1] if area(g)>0 else [(a,-yg+.03,z) for a,z in g],'jc_red')
                for (a,z0_),(c,z1_) in zip(g,g[1:]):b.face([(a,-xg-.02,z0_-.24),(c,-xg-.02,z1_-.24),(c,-xg-.02,z1_+.05),(a,-xg-.02,z0_+.05)],'jc_dred');b.face([(a,-xg-.02,z0_-.24),(a,-yg,z0_-.24),(c,-yg,z1_-.24),(c,-xg-.02,z1_-.24)],'jc_dred')
                if LV>0:
                    for a,z in((0,zr-.75),(-.3,zr-1.1),(.3,zr-1.1)):disc(b,a,z,.14,-yg-.01,'jc_gold',8)
    # --- gallery: green square columns, five bays north-south, then a short east link
    def gallery(L,W,n,skip=(),seats=(1,1)):
        """runs along x from 0 to L in the current frame, open both sides"""
        zc=zf+2.55;w=W/2
        for i in range(n+1):
            for e in(-1,1):colr(L*i/n,e*w,zc+.4,'jc_green',sq=True)
        for e,rr in((-1,0),(1,180)):
            with b.at(L/2,e*w,0,rr):
                for i in range(n):
                    a,c=-L/2+L*i/n+.075,-L/2+L*(i+1)/n-.075;beam(b,a,c,zc,zc+.4,y=-.06,th=.12,pic=False)
                    for x_,g in((a,1),(c,-1)):qti(b,x_,zc,g,'jc_blue')
                    if (e,i) not in skip:lattice(b,a,c,zf+.12,zf+.5,'jc_green','jc_green',0,.05,.3);b.box(a,c,-.15,.15,zf+.5,zf+.56,'jc_red','')
        EY=w+.62;ze,zr=zc+.42,zc+1.28;zz=lambda t:ze+(zr-ze)*(.8*t+.2*t*t)-.13*max(0,(t-.75)/.25)**2;H=lambda t:L/2+.45
        for r in(0,180):
            with b.at(L/2,0,0,r):
                S=slope(b,H,EY,EY,zz,0,0,'jc_stile',capm='jc_tgrey',nu=2,nt=6);under(b,S,H,EY,w+.02,zc+.44,0,tilem='jc_stone',nu=2)
                for e in(-1,1):rib(b,[S(e*.985,k/5) for k in range(6)],.16,.14,'jc_stone')
        for x,r in((L+.45,90),(-.45,-90)):
            with b.at(x,0,0,r):
                T=[k/5 for k in range(6)];g=[(-EY*(1-t),zz(t)) for t in T];g=g+[(-a,z) for a,z in g[::-1][1:]];b.fill([(a,.4,z) for a,z in g],'jc_red');b.fill([(a,.43,z) for a,z in g][::-1],'jc_red')
                for (a,z0_),(c,z1_) in zip(g,g[1:]):b.face([(a,0,z0_-.2),(c,0,z1_-.2),(c,0,z1_+.02),(a,0,z0_+.02)],'jc_dred');b.face([(a,0,z0_-.2),(a,.4,z0_-.2),(c,.4,z1_-.2),(c,0,z1_-.2)],'jc_dred')
    ped(R(-439.0,-435.0,-243.0,-232.0),-1.0,zf);ped(R(-435.0,-429.95,-243.4,-240.6),-1.0,zf-.004)
    with b.at(-437.1,-232.0,0,-90):gallery(9.6,1.75,5,skip=((1,4),))
    with b.at(-436.0,-242.0,0,0):gallery(5.4,1.75,2,skip=((1,0),))
    # --- platform in the water with stone benches
    b.prism(R(-446.2,-439.0,-244.6,-229.8),-1.3,.16,'jc_marble',False);b.box(-446.3,-439.0,-244.7,-229.7,.16,.32,'jc_stone','')
    for k,z in enumerate((.22,)):b.box(-439.4,-439.0,-240,-237,.32,.47,'jc_stone','be')
    if LV>=0:
        for y in(-233.2,-236.4,-239.6,-242.6):
            b.box(-442.6,-442.15,y-.95,y+.95,.70,.82,'jc_marble','')
            for e in(-.75,0,.75):b.box(-442.55,-442.2,y+e-.09,y+e+.09,.32,.70,'jc_marble','tb')
    b.pop();b.pop()
def ruins(s):
    """preserved stones of 近春园 on the island: column bases, carved slabs and a round basin rim on a low rubble footing"""
    b,rg=s.b,s.rng;b.box(-5.2,7.6,-5.4,3.5,0,.18,'jc_stone','b')
    for x0,x1,y0,y1 in((-5.4,7.8,-5.6,-5.2),(-5.4,-5.0,-5.2,3.7),(-5.0,7.8,3.3,3.7),(7.4,7.8,-5.2,3.3)):b.box(x0,x1,y0,y1,0,.42,'jc_ggran','b')
    for x in(-3.6,-.6,2.4,5.4):
        for y in(-3.8,1.9):b.lathe([(.42,.18),(.42,.3),(.36,.36),(.33,.5),(.27,.54),(0,.54)],'jc_stone',14 if LV>0 else 6,x,y)
    n=16 if LV>0 else 8 # carved basin rim with the slab 一代楷证... inside
    b.lathe([(1.35,.18),(1.35,.52),(1.0,.52),(1.0,.18)],'jc_stone',n,1,-1);b.box(.45,1.55,-1.4,-.6,.18,.5,'jc_ggran','b')
    for k in range(9):
        x,y,w,d,h,r=rg.uniform(-4.4,6.8),rg.choice((-2.4,.6,2.7)),rg.uniform(.5,1.3),rg.uniform(.35,.6),rg.uniform(.25,.7),rg.uniform(-30,30)
        if abs(x-1)>1.6 or abs(y+1)>2:
            with b.at(x,y,0,r):b.box(-w/2,w/2,-d/2,d/2,.18,.18+h,'jc_marble','b')
def hetang_obj():
    b=B('jc_hetangyuese');hetang(b);return b.build((-336.4,-171.2,0),130)
# ------------------------------------------------------------------ helpers for the ordinary houses
PLAIN.update(jc_mgran=((.085,.034,.028),.35,0),jc_mjoint=((.035,.015,.013),.8,0),jc_ytile=((.60,.54,.39),.35,0),jc_wood=((.19,.045,.022),.4,0),jc_bronze=((.055,.047,.026),.35,.5),jc_gpane=((.16,.20,.19),.12,.1),jc_carpet=((.17,.03,.035),.9,0),jc_conc=((.30,.285,.255),.85,0),jc_dgrey=((.055,.056,.06),.6,0),jc_beigep=((.46,.41,.32),.7,0),jc_pot=((.33,.06,.035),.5,0),jc_ballt=((.030,.065,.016),.8,0),jc_blueplq=((.075,.13,.16),.5,0))
def gab(b,x0,x1,y0,y1,z,h,tile,over=.35,ver=.2,gm='jc_greyp',eave='wood_eave',band=None,hipped=False,vent=False,gl=None):
    """gable roof, ridge along x; gm = gable wall material (walls stop at z); band = stepped brick band under the verge"""
    ym=(y0+y1)/2;hw=(y1-y0)/2;s=h/hw;ze=z-over*s;X0,X1=x0-ver,x1+ver;Y0,Y1=y0-over,y1+over;zr=z+h;t=.12
    for f in([(X0,Y0,ze+t),(X1,Y0,ze+t),(X1,ym,zr+t),(X0,ym,zr+t)],[(X1,Y1,ze+t),(X0,Y1,ze+t),(X0,ym,zr+t),(X1,ym,zr+t)]):b.face(f,tile)
    b.face([(X0,Y0,ze),(X1,Y0,ze),(X1,Y0,ze+t),(X0,Y0,ze+t)],eave);b.face([(X1,Y1,ze),(X0,Y1,ze),(X0,Y1,ze+t),(X1,Y1,ze+t)],eave)
    b.face([(X1,Y0,ze),(X0,Y0,ze),(X0,ym,zr),(X1,ym,zr)],eave);b.face([(X0,Y1,ze),(X1,Y1,ze),(X1,ym,zr),(X0,ym,zr)],eave)
    for x,e in((X0,-1),(X1,1)):
        for f in([(x,Y0,ze),(x,Y0,ze+t),(x,ym,zr+t),(x,ym,zr)],[(x,ym,zr),(x,ym,zr+t),(x,Y1,ze+t),(x,Y1,ze)]):b.face(f if e<0 else f[::-1],band or tile)
        xx=x-e*ver;g=[(xx,y0,z),(xx,ym,zr),(xx,y1,z)];b.face(g if e<0 else g[::-1],gm)
        g=[(xx+e*.004,ym+a,zr-c) for a,c in((-.12,.85),(-.12,1.1),(.12,1.1),(.12,.85))]
        if vent and LV>0:b.face(g[::-1] if e>0 else g,'jc_black')
        if band and LV>0: # two projecting courses under the verge
            for k,(d,w) in enumerate(((.10,.16),(.05,.30))):
                q=[(Y0+over*.55,z-over*.45*s),(ym,zr),(Y1-over*.55,z-over*.45*s)]
                for (a,u),(c,v) in zip(q,q[1:]):f=[(xx+e*d,a,u-w),(xx+e*d,a,u),(xx+e*d,c,v),(xx+e*d,c,v-w)];b.face(f if e<0 else f[::-1],band);f=[(xx,a,u-w),(xx+e*d,a,u-w),(xx+e*d,c,v-w),(xx,c,v-w)];b.face(f if e<0 else f[::-1],band)
    ridge(b,(X0,ym,zr+t),(X1,ym,zr+t),.13,'jc_tgrey')
def spaced(L,items,z0,z1,S):return [(x-w/2,x+w/2,z0,z1,S) for x,w in items if w/2<x<L-w/2]
def plaque(b,x,z,w,h,m,s,tm,font,th,y=-.05,vert=False):
    b.box(x-w/2,x+w/2,y,0,z-h/2,z+h/2,m,'n')
    if LV<0:return
    if vert:
        n=len(s)
        for i,c in enumerate(s):text(b,c,x,y,z+h/2-h*(i+.5)/n-th*.42,th,tm,font,.012)
    else:text(b,s,x,y,z-th*.42,th,tm,font,.012,1.05)
def mans(b,L,z0,z1,run,m,wins=(),fins=(),fm='jc_rough',proj=.55,fw=.42,x0=0.,fdrop=0,back=1.2):
    """roof-wall leaning back by run over z0..z1; wins (xc,w,h,z) deep white boxes; fins = x positions of the cream blades"""
    k=run/(z1-z0);P=lambda x,z:(x,(z-z0)*k,z);X=x0
    for xc,w,h,z in sorted(wins):
        a,c=xc-w/2,xc+w/2;b.face([P(X,z0),P(a,z0),P(a,z1),P(X,z1)],m)
        if z>z0+.02:b.face([P(a,z0),P(c,z0),P(c,z),P(a,z)],m)
        b.face([P(a,z+h),P(c,z+h),P(c,z1),P(a,z1)],m);X=c
    b.face([P(X,z0),P(L,z0),P(L,z1),P(X,z1)],m)
    for xc,w,h,z in wins:
        a,c=xc-w/2,xc+w/2
        if LV<0:b.face([P(a,z),P(c,z),P(c,z+h),P(a,z+h)],'jc_wht');b.face([(x,y-.02,zz) for x,y,zz in(P(a+.2,z+.2),P(c-.2,z+.2),P(c-.2,z+h-.2),P(a+.2,z+h-.2))],'glass_b');continue
        f=.20 if w>1.6 else .12;yo=(z-z0)*k-.10;yb=(z+h-z0)*k+(.35 if w>1.6 else .15);W='jc_wht'
        ot=[P(a,z),P(c,z),P(c,z+h),P(a,z+h)];o2=[(x,y-.12,zz) for x,y,zz in ot];inn=[(a+f,o2[0][1]+.02,z+f),(c-f,o2[1][1]+.02,z+f),(c-f,o2[2][1]-.02,z+h-f),(a+f,o2[3][1]-.02,z+h-f)]
        for i in range(4):j=(i+1)%4;b.face([ot[i],ot[j],o2[j],o2[i]],W);b.face([o2[i],o2[j],inn[j],inn[i]],W)
        s_=.12 if w>1.6 else 0;ba=[(a+f+s_,yb,z+f),(c-f-s_,yb,z+f),(c-f-s_,yb,z+h-f-.1),(a+f+s_,yb,z+h-f-.1)]
        for i in range(4):j=(i+1)%4;b.face([inn[i],inn[j],ba[j],ba[i]],W)
        b.face(ba,'glass_b')
        if LV>=0:
            for q_ in((.0,.03),(.32,.36),(.64,.68),(.97,1)) if w>1.6 else ((0,.06),(.47,.53),(.94,1)):
                u=ba[0][0]+(ba[1][0]-ba[0][0])*q_[0];v=ba[0][0]+(ba[1][0]-ba[0][0])*q_[1];b.box(u,v,yb-.04,yb,z+f,z+h-f-.1,'frame_dark','nbt')
            for e_ in((z+f,z+f+.06),(z+h-f-.16,z+h-f-.1)):b.box(ba[0][0],ba[1][0],yb-.04,yb,*e_,'frame_dark','n')
    for x in fins:
        a,c=x-fw/2,x+fw/2;q=[(-proj,z0-fdrop),(-proj,z0+.45),(run-proj*.9,z1+.45),(run+.5,z1+.45),(run+.5,z1),(0,z0-fdrop)] if back is None else [(-proj,z0-fdrop),(-proj,z0+.45),(run-proj*.9,z1+.45),(run+.55,z1+.45),(run+.55,z1-.4),(.05,z0-fdrop)]
        b.fill([(a,y,z) for y,z in q],fm);b.fill([(c,y,z) for y,z in q][::-1],fm)
        for (y,z),(u,v) in zip(q,q[1:]+q[:1]):b.face([(a,y,z),(c,y,z),(c,u,v),(a,u,v)],fm)
def balcony(b,L,z,h,bay,m='jc_rough',d=1.1,rng=random):
    """one storey of recessed balconies: x along the wall, beam at floor level"""
    n=max(1,round(L/bay));w=L/n
    if LV<0:q4(b,0,L,z,z+h,0,m);[q4(b,w*i+.35,w*(i+1)-.35,z+.5,z+h-.55,-.02,'glass_b') for i in range(n)];return
    b.box(0,L,-.12,d,z-.16,z+.30,m,'n' if z>.5 else 'nb');b.box(0,L,-.02,d,z+h-.42,z+h-.16,m,'n')
    for i in range(n+1):x=w*i;b.box(max(0,x-.14),min(L,x+.14),-.05,d,z+.3,z+h-.42,m,'ntb')
    wl(b,L,z,z+h,m,[(w*i+.5,w*(i+1)-.5,z+.45,z+h-.6,sp(3,.7,3,'jc_brown',.12,None,curt=.4)) for i in range(n)],rng=rng) if False else None
    with b.at(0,d):wl(b,L,z,z+h,m,[(w*i+.45,w*(i+1)-.45,z+.42,z+h-.55,sp(3,.72,3,'jc_brown',.10,None,curt=.45)) for i in range(n)],rng=rng)
    for i in range(n):
        a,c=w*i+.14,w*(i+1)-.14
        for zz in((.55,.62),(.80,.86),(1.06,1.14)):b.box(a,c,-.03,.03,z+zz[0],z+zz[1],'jc_brown','ew')
        if LV>0:
            for k in(1,2):x=a+(c-a)*k/3;b.box(x-.03,x+.03,-.02,.02,z+.3,z+1.06,'jc_brown','nbt')
        if rng.random()<.45:acu(b,(a+c)/2+rng.uniform(-.8,.8),z+.32)
def potball(b,x,y,z,r=.42):
    b.lathe([(.18,z),(.27,z+.42),(.31,z+.42),(.31,z+.5),(.25,z+.5)],'jc_pot',16 if LV>0 else 8,x,y);b.lathe([(.255,z+.49),(0,z+.49)],'jc_earth',8,x,y);cols(b,.03,z+.45,z+.8,'trunk' if 'trunk' in PLAIN else 'jc_brown',x,y,6);b.ball(r,x,y,z+.95+r*.6,'jc_ballt')
# ------------------------------------------------------------------ 近春园宾馆
def hotel(s):
    b,rng=s.b,s.rng;C='jc_rough';M='jc_maroon';W=sp(3,.72,3,'jc_brown',.2,None,curt=.4,ac=.5);T='jc_terr'
    def ops(n,ws,Z):return lambda L:reg(L,n,ws,Z,W,.5)
    # --- east entrance block, seen from the forecourt: x runs south to north
    fl=1.0;L=18.3;w=L/3;zb0,zb1=4.75,6.0;zt=9.7;rn=1.9
    with b.at(33.0,3.5,0,90):
        d=1.15 # the ground floor stands back behind the beam
        b.box(0,L,-.05,d+.1,zb0,zb1,C,'n');b.box(-.0,.0+.01,0,0.01,0,0.01,C) if False else None
        mans(b,L,zb1,zt,rn,M,[(w*(i+.5),2.75,1.75,zb1+.02) for i in range(3)],[.0+.2,w,2*w,L-.2],C,.75,.46)
        for x in(.2,w,2*w,L-.2):b.box(x-.23,x+.23,-.75,0,zb0+.1,zb1+.02,C,'n');b.box(x-.23,x+.23,-.35,d,zb0-.35,zb0+.1,C,'nt')
        b.box(L-.22,L,0,d,0,zb0,C,'nebt');b.box(0,.22,0,d,0,zb0,C,'nwbt')
        # bay 1: maroon granite with the gold name
        with b.at(0,d):
            q4(b,.0,w-.05,0,zb0,0,'jc_mgran')
            if LV>0:
                for z in(1.55,2.5,3.45,4.4):q4(b,.02,w-.07,z-.008,z+.008,-.004,'jc_mjoint')
                for k,z in enumerate((1.03,1.99,2.94,3.89)):
                    for x in range(6):xx=.55+x*1.05+(k%2)*.5;xx<w-.2 and q4(b,xx-.007,xx+.007,z-.44,z+.5,-.004,'jc_mjoint')
            if LV>=0:text(b,'近春园',w*.52,0,3.02,.62,'jc_gold',XING,.06,1.9)
            # bay 2: glass front with sliding doors
            G='glass_b';x0,x1=w+.05,2*w-.32;q4(b,x0,x1,fl,zb0,.1,G);fd='frame_dark'
            for q_ in(0,.22,.40,.60,.80,1):x=x0+(x1-x0)*q_;b.box(x-.05,x+.05,0,.1,fl,zb0-(0 if q_ in(0,1,.22,.8) else .95),fd,'nbt')
            for z in(fl,zb0-1.0,zb0-.12):b.box(x0,x1,0,.1,z,z+.1,fd,'n')
            q4(b,x0+.05,x1-.05,fl+1.02,fl+1.16,.09,'jc_purple');b.box(w-.05,w+.05,0,.1,fl,zb0,C,'nbt');LV>0 and b.box((x0+x1)/2-.3,(x0+x1)/2+.3,-.04,0,zb0-.92,zb0-.82,'jc_wht','n')
            # bay 3: shop window over cream tiles
            x0,x1=2*w+.35,L-.35;q4(b,x0,x1,fl+.75,zb0-.25,.12,G);q4(b,2*w-.3,L,fl,fl+.62,0,'jc_ytile');b.box(x0-.05,x1+.05,-.04,.12,fl+.62,fl+.75,fd,'n')
            for x in(x0,(x0+x1)/2,x1):b.box(x-.04,x+.04,0,.12,fl+.75,zb0-.25,fd,'nbt')
            b.box(x0,x1,0,.12,zb0-.33,zb0-.25,fd,'n');q4(b,x1,L,fl+.62,zb0,0,C);q4(b,2*w-.3,x0,fl+.62,zb0,0,C);q4(b,x0,x1,zb0-.25,zb0,0,C);b.face([(2*w-.3,0,fl+.62),(L,0,fl+.62),(L,.12,fl+.62),(2*w-.3,.12,fl+.62)],C)
            if LV>0:
                for k in range(1,9):x=2*w-.3+k*(w+.3)/9;q4(b,x-.006,x+.006,fl,fl+.62,-.004,'jc_string')
            for x in(2*w,L-.15):cols(b,.27,fl,zb0,C,x,-.32,18)
            if LV>1: # interior seen through the glass is dark; two boards on easels stand in front
                b.box(w*1.55-.3,w*1.55+.3,-.75,-.72,fl+1.1,fl+1.55,'jc_wht','');b.tube((w*1.55,-.73,fl),(w*1.55,-.73,fl+1.1),.025,'jc_brass',6)
        # platform, steps, ramp block, planter
        xa=w+1.55;b.box(w+.0,L+.5,-1.55,d+.1,0,fl,'jc_stone','nb')
        for i in range(6):yy=-1.55-.34*(5-i)-.001*0;i<6 and b.box(xa,L+.5,-1.55-.34*(6-i),-1.5,fl/7*i,fl/7*(i+1),'jc_stone','nbw' if False else 'nb')
        b.box(w-1.7,w+.15,-2.9,-1.0,0,1.28,'jc_ggran','b');b.face([(w+.15,-3.7,.02),(xa,-3.7,.02),(xa,-1.5,fl),(w+.15,-1.5,fl)],'jc_stone')
        b.box(-1.2,w-1.7,-2.75,-2.5,0,.72,C,'b');b.box(-1.2,-.95,-2.5,d,0,.72,C,'b');b.fill([(-.95,-2.5,.6),(w-1.7,-2.5,.6),(w-1.7,d,.6),(-.95,d,.6)],'jc_earth')
        if LV>=0:
            for k in range(6):b.push(Matrix.Translation((-.45+k*.92,-1.75+.1*(k%2),.95))@Matrix.Scale(.82,4,(0,0,1)));b.ball(.55,0,0,0,'jc_ballt');b.pop()
    # block body behind (south, north, west walls and roof)
    q=R(19.7,33.0,3.5,21.8);
    for i,(p,r,Le) in enumerate(edges(q)):
        if i==1:continue
        with edge(b,p,r):
            wl(b,Le,0,zb1,C,reg(Le,3,1.8,[(1.6,3.4)],W,1.2) if i!=3 else [],rng=rng)
    for y in(3.5,21.8):
        P=[(19.7,zb1),(33.0,zb1),(33.0-rn,zt),(19.7,zt)];f=[(x,y,z) for x,z in P];b.face(f if y<10 else f[::-1],C)
    b.face([(19.7,21.8,zb1),(19.7,3.5,zb1),(19.7,3.5,zt),(19.7,21.8,zt)],C);b.fill([(19.7,3.5,zt-.35),(33-rn+.2,3.5,zt-.35),(33-rn+.2,21.8,zt-.35),(19.7,21.8,zt-.35)],'jc_feltg')
    b.box(33-rn,33-rn+.25,3.5,21.8,zt-.35,zt+.05,C,'b');b.box(19.72,19.95,3.75,21.55,zt-.35,zt+.03,C,'b');b.box(19.7,33-rn,3.5,3.75,zt-.35,zt+.05,C,'b');b.box(19.7,33-rn,21.55,21.8,zt-.35,zt+.05,C,'b')
    # --- north block, five storeys
    N=(1.2,19.7,2.4,29.5);zm=14.6;zn=18.6;Z4=[(1.1,2.9),(4.7,6.5),(8.2,10.0),(11.6,13.5)];q=R(*N)
    block(s,N,0,zm,C,{0:ops(4,1.9,Z4),1:ops(6,2.0,Z4),2:ops(4,1.9,Z4),3:ops(6,2.0,Z4)},None)
    for i,(p,r,Le) in enumerate(edges(q)):
        with edge(b,p,r):
            b.box(-.1,Le+.1,-.18,0,zm-.35,zm,C,'n')
            if i in(1,3):
                mans(b,Le,zm,zn,.7,M,[(3.3+k*(Le-6.6)/4,1.5,1.45,zm+.75) for k in range(5)],[.25,Le-.25],C,.5,.5)
                if i==1 and LV>0:
                    for k in range(5):acu(b,3.3+k*(Le-6.6)/4+1.25,zm+.10,1.05)
            else:
                f=[(0,0,zm),(Le,0,zm),(Le-.7,0,zn),(.7,0,zn)];b.face(f,C)
                for k in(1.6,Le-1.6):b.box(k-.45,k+.45,-.18,.4,zm,zn+.9,C,'b')
    x0,x1,y0,y1=1.9,19.0,2.4,29.5;b.fill([(x0,y0,zn-.3),(x1,y0,zn-.3),(x1,y1,zn-.3),(x0,y1,zn-.3)],'jc_felt')
    for f in((x0,x0+.3,y0,y1),(x1-.3,x1,y0,y1),(x0+.3,x1-.3,y0,y0+.3),(x0+.3,x1-.3,y1-.3,y1)):b.box(*f,zn-.3,zn+.08,C,'b')
    b.box(4.5,15,20.5,27.5,zn-.3,zn+1.4,C,'b');b.box(6.5,11,9,15,zn-.3,zn+1.1,'conc','b');b.box(x0,x0+1.1,y0+3,y0+4,zn,zn+1.3,'jc_ytile','b');b.box(13,14.2,16.5,17.8,zn-.3,zn+1.7,'jc_ytile','b');s.clutter(R(3,18,4,9),zn-.3,5)
    # --- south block: four storeys of balconies, maroon top
    zs,zt2=10.6,14.4;S1=(5.4,24.4,-17,2.4);q=R(*S1)
    for i,(p,r,Le) in enumerate(edges(q)):
        with edge(b,p,r):
            if i in(1,3):
                for k in range(3):balcony(b,Le,.25+3.45*k,3.45,3.9,C,rng=rng)
                q4(b,0,Le,0,.3,0,C);mans(b,Le,zs,zt2,.9,M,[(1.9+k*(Le-3.8)/4,1.5,1.4,zs+.55) for k in range(5)],[.2,Le*.5-.1 if False else Le-.2],C,.5,.42);b.box(0,Le,-.15,0,zs-.12,zs,C,'nt')
            else:
                if i==0:wl(b,Le,0,zs,C,rng=rng)
                else:q4(b,0,4.7,0,zs,0,C)   # north end beyond the higher block
                b.face([(0,0,zs),(Le,0,zs),(Le-.9,0,zt2),(.9,0,zt2)],M)
    b.fill([(6.3,-17,zt2-.05),(23.5,-17,zt2-.05),(23.5,2.4,zt2-.05),(6.3,2.4,zt2-.05)],T)
    for f in((6.3,6.5,-17,2.4),(23.3,23.5,-17,2.4),(6.5,23.3,-17,-16.8)):b.box(*f,zt2-.05,zt2+.35,C,'b')
    # glazed lantern in the slot between the two roofs
    b.box(12,17,-4,2.4,zt2-.05,zt2+.8,C,'b');b.box(12.6,16.4,-2.5,1.8,zt2+.8,zt2+2.3,'glass_b','bt');hip(b,12.4,16.6,-2.7,2.0,zt2+2.3,.5,'steel',.25,'gg',.08,'frame_dark')
    if LV>0:
        for x in(12.6,13.55,14.5,15.45,16.4):b.box(x-.04,x+.04,-2.55,-2.5,zt2+.8,zt2+2.3,'frame_dark','nbt')
        for y in(-2.5,-1.1,.3,1.8):
            for x in(12.55,16.4):b.box(x,x+.05,y-.04,y+.04,zt2+.8,zt2+2.3,'frame_dark','bt')
    # --- south wing with the restaurant
    zp=7.6;zq=11.2;q=(3.6,24.9,-32.9,-17);Le=21.3
    side=lambda L_:[(a-1.2,a+1.2,z0,z1,W) for a in(2.6,6.6,10.6,14.0) if a<L_-1.4 for z0,z1 in((1.6,3.5),(5.2,7.0))]
    ur=sp(3,.68,3,'jc_brown',.35,None,curt=.35)
    up=[(x,x+2.7,5.05,7.2,ur) for x in(.55,4.05,7.55,11.05,14.55,18.05) if x+2.45<Le]+[(x,x+2.2,1.55,3.4,W) for x in(.9,3.7,15.2,18.2)]
    xe=10.9;up+=[(xe-3.4,xe+3.4,.75,3.65,None)]
    block(s,q,0,zp,C,{0:up,1:side,3:side},None,skip=(2,))
    for i,(p,r,Lq) in enumerate(edges(R(*q))):
        if i==2:continue
        with edge(b,p,r):
            if i==0:b.box(-.3,Lq+.3,-.95,0,zp-.12,zp+.22,'jc_conc','n');b.push(Matrix.Translation((0,-.7,.22)));mans(b,Lq,zp,zq-.2,1.4,M,[],[.2,Lq/3,Lq*2/3,Lq-.2],C,.3,.45);b.pop()
            else:mans(b,Lq,zp,zq,.9,M,[(Lq*(k+.5)/3,1.5,1.4,zp+.7) for k in range(3)],[.2],C,.5,.42)
    for g in([(24.9,0),(23,0),(23,zq),(24,zq),(24.9,zp)],[(6.5,0),(3.6,0),(3.6,zp),(4.5,zq),(6.5,zq)]):b.fill([(x,-17,z) for x,z in g],C)   # north side where the wing is wider than the block
    b.fill([(4.5,-32.2,zq-.3),(24,-32.2,zq-.3),(24,-17,zq-.3),(4.5,-17,zq-.3)],T);b.box(3.6,24.9,-32.4,-32.1,zq-.35,zq+.1,C,'');b.box(4.4,4.7,-32.1,-17,zq-.3,zq+.05,C,'b');b.box(23.8,24.1,-32.1,-17,zq-.3,zq+.05,C,'b')
    for x,y in((8,-26),(13,-20),(19,-28)):b.box(x,x+1.6,y,y+1.2,zq-.3,zq+.6,C,'b')
    with b.at(3.6,-32.9): # restaurant porch: glass vestibule, corrugated maroon roof, gold characters on posts
        z0=.75;x0,x1=xe-3.75,xe+3.75;D=3.4;BZ='jc_bronze';zg=3.35;zt=4.25
        b.box(x0-.8,x1+.8,-D-1.1,0,0,z0,'jc_ggran','nb');steps(b,xe,x1-x0+1.2,z0,'jc_ggran',.36,-D-1.1,4,nose='jc_stone');b.fill([(x0,-D,z0+.012),(x1,-D,z0+.012),(x1,.4,z0+.012),(x0,.4,z0+.012)],'jc_carpet')
        # red timber doors at the back
        with b.at(0,.35):
            q4(b,xe-3.4,xe+3.4,z0,3.65,0,'jc_wood')
            if LV>0:
                for k in range(8):
                    x=xe-3.2+k*.8;b.box(x-.0+.06,x+.74,-.05,0,z0+.1,z0+.95,'jc_wood','n');q4(b,x+.12,x+.68,z0+1.1,3.3,-.012,'glass_b')
                    for z in(z0+1.1,z0+1.6,z0+2.1,3.25):b.box(x+.1,x+.70,-.05,0,z,z+.05,'jc_wood','n')
                    for v in(.12,.30,.48,.65):b.box(x+v,x+v+.03,-.04,0,z0+1.1,3.3,'jc_wood','nbt')
        b.box(xe-3.4,xe-3.38,0,.35,z0,3.65,C,'wnb');b.box(xe+3.38,xe+3.4,0,.35,z0,3.65,C,'enb')
        V_=[x0,x0+1.15,xe-1.35,xe,xe+1.35,x1-1.15,x1]
        def glz(L_,xs,b=b):
            q4(b,xs[0],xs[-1],zg+.1,zt,.03,'jc_gpane');b.face([(xs[-1],.05,zg+.1),(xs[0],.05,zg+.1),(xs[0],.05,zt),(xs[-1],.05,zt)],'jc_gpane')
            for x in xs:b.box(x-.055,x+.055,-.04,.05,z0,zt if x in(xs[0],xs[1],xs[-2],xs[-1]) else zg,BZ,'b')
            for z in(z0,zg,zt-.1):b.box(xs[0],xs[-1],-.04,.05,z,z+.12,BZ,'')
            [b.box(xs[0]+.06,xs[-1]-.06,.0,.01,u,v,'jc_purple','') for u,v in((z0+1.02,z0+1.10),(z0+1.14,z0+1.18))]
        with b.at(0,-D):
            glz(0,V_);LV>0 and [b.box(x-.02,x+.02,-.09,-.05,z0+.85,z0+1.45,'steel','') for x in(xe-.1,xe+.1)]
        with b.at(x1,0,0,90):glz(0,[-D,-D/2,-.0])
        with b.at(x0,0,0,-90):glz(0,[0,D/2,D])
        b.box(x0-.75,x1+.75,-D-.75,0,zt+.02,zt+.09,'jc_gpane','')
        for x in V_[::2]:b.box(x-.04,x+.04,-D-.7,0,zt-.06,zt+.02,BZ,'nt')
        yr=-D+.35;b.face([(x0+.15,yr,zt+.1),(x1-.15,yr,zt+.1),(x1-.15,yr+1.1,zt+.80),(x0+.15,yr+1.1,zt+.80)],M);b.fill([(x0,yr+1.1,zt+.8),(x1,yr+1.1,zt+.8),(x1,0,zt+.8),(x0,0,zt+.8)],'jc_felt')
        for x in(x0+.15,x1-.15):f=[(x,yr,zt+.1),(x,yr+1.1,zt+.8),(x,0,zt+.8),(x,0,zt+.1)];b.face(f if x<xe else f[::-1],C)
        for x in(x0+.1,xe-.3,x1-.1):
            P=[(yr-.1,zt+.09),(yr+.02,zt+.32),(yr+1.15,zt+1.05),(yr+1.5,zt+1.05),(yr+1.5,zt+.09)]
            for xx,fl_ in((x-.22,1),(x+.22,0)):f=[(xx,y,z) for y,z in P];b.fill(f if fl_ else f[::-1],C)
            for (y,z),(u,v) in zip(P,P[1:]+P[:1]):b.face([(x-.22,y,z),(x+.22,y,z),(x+.22,u,v),(x-.22,u,v)],C)
        if LV>=0:
            for k,c in enumerate('近春园餐厅'):
                x=xe-2.9+k*1.45;text(b,c,x,yr+1.0,zt+1.10,1.18,'jc_gold',XING,.12);[b.tube((x+e,yr+1.005,zt+.78),(x+e,yr+1.005,zt+1.25),.015,'iron',4) for e in(-.2,.2)]
        if LV>0: # rails on the steps
            for x in(x1+.75,x1-.6):
                pr=None
                for (y,z) in((-D-.3,z0+.92),(-D-1.2,z0+.92),(-D-2.35,1.0)):
                    b.tube((x,y,0 if y<-D-1.5 else z0),(x,y,z),.022,'alu_white',6)
                    if pr:b.tube(pr,(x,y,z),.026,'alu_white',6)
                    pr=(x,y,z)
    # --- low western parts
    block(s,(-9.2,1.2,2.4,27),0,4.2,C,{'*':lambda L:reg(L,max(2,int(L/4)),1.9,[(1.2,3.0)],W,.6)},'jc_feltg',.3,C)
    block(s,(-13,-2.5,-6.4,2.4),0,7.4,C,{'*':lambda L:reg(L,2,1.9,[(1.2,3.0),(4.7,6.5)],W,.6)},'jc_feltg',.6,C);block(s,(-2.5,5.4,-9.1,2.4),0,3.9,C,None,'jc_felt',.3,C,skip=(1,))
    block(s,(-18.3,3.6,-21.5,-9.1),0,7.6,C,{'*':lambda L:reg(L,max(2,int(L/4)),1.9,[(1.2,3.0),(4.7,6.5)],W,.6)},T,.5,C)
    b.box(-6,3.4,-13,-9.6,7.1,7.6,C,'b');[s.ac(x,-11.5,7.6,2,'x') for x in(-4.5,-2,.5)]
    # conservatory
    z=4.1;x0,x1,y0,y1=-18,-1.6,-29.8,-21.5;block(s,(x0,x1,y0,y1),0,.7,C,None,None,skip=(2,))
    for i,(p,r,Lq) in enumerate(edges(R(x0,x1,y0,y1))):
        if i!=2:
            with edge(b,p,r):curtain(b,0,Lq,.7,z,max(3,int(Lq/1.6)),2,0,'glass','alu_white')
    b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z+1.2),(x0,y1,z+1.2)],'jc_awn')
    for x in(x0,x1):f=[(x,y0,z),(x,y1,z),(x,y1,z+1.2)];b.face(f if x==x1 else f[::-1],'jc_wht')
    for k in range(5):x=x0+.15+(x1-x0-.3)*k/4;bar(b,(x,y0,z+.22),(x,y1,z+1.42),.3,.3,'jc_wht',True)
    for k in range(1,5):t=k/5;b.box(x0,x1,y0+(y1-y0)*t-.12,y0+(y1-y0)*t+.12,z+1.2*t-.02,z+1.2*t+.24,'jc_wht','b')
# ------------------------------------------------------------------ 近春园西楼
def xilou(s):
    b,rng=s.b,s.rng;B_='jc_slim';x0,x1,y0,y1=-16.4,24.5,-19.6,13.1;zb,zg=8.3,11.6;D=sp(3,.68,3,'jc_bronze',.4,'conc',curt=.15);W=sp(3,.68,3,'jc_bronze',.32,'conc',curt=.2)
    n=lambda L,k,w:reg(L,k,w,[(1.0,3.0),(4.9,6.9)],W,.6)
    Ls=x1-x0
    def south(L):
        o=[(a,a+2.3,z0,z1,W) for a in(1.2,5.0,8.8,12.6,16.4,20.2) for z0,z1 in((1.0,3.0),(4.9,6.9))];o+=[(L-7.0,L-4.4,4.5,6.9,D),(L-3.4,L-1.0,4.5,6.9,D),(L-6.6,L-5.0,1.1,3.1,D),(L-4.3,L-1.2,.3,3.3,None)];return o
    block(s,(x0,x1,y0,y1),0,zb,B_,{0:south,1:lambda L:n(L,7,2.3),2:lambda L:n(L,9,2.3),3:lambda L:n(L,7,2.3)},None)
    q=R(x0,x1,y0,y1);b.sweep(q,[(0,zb-.28),(.10,zb-.28),(.10,zb),(-.3,zb)],'jc_conc',True);qi=R(x0+.25,x1-.25,y0+.25,y1-.25)
    for p,r,L in edges(qi):
        with edge(b,p,r):
            k=max(4,round(L/1.9));curtain(b,0,L,zb,zg,k,2,0,'glass','alu_white')
            if LV>=0:
                for i in range(0,k+1,2):x=L*i/k;b.box(max(0,x-.22),min(L,x+.22),-.10,0,zb,zg,'jc_wht','nbt')
    # shallow vault along x, the south strip lower
    ya,yb=y0+3.1,y1+.55;n_=14 if LV>0 else 6;rise=2.9;xa,xc=x0-.5,x1+.5;pf=[(ya+(yb-ya)*i/n_,zg+.15+rise*(1-(2*i/n_-1)**2)**.8) for i in range(n_+1)]
    for (a,u),(c,v) in zip(pf,pf[1:]):b.face([(xa,a,u),(xc,a,u),(xc,c,v),(xa,c,v)],'jc_vault',smooth=True)
    if LV>0:
        m_=int((xc-xa)/.62)
        for i in range(m_+1):
            x=xa+(xc-xa)*i/m_
            for (a,u),(c,v) in zip(pf[::2],pf[2::2]):b.face([(x-.02,a,u+.035),(x+.02,a,u+.035),(x+.02,c,v+.035),(x-.02,c,v+.035)],'jc_vault')
    ym=pf[n_//2];b.box(xa,xc,ym[0]-.18,ym[0]+.18,ym[1]-.02,ym[1]+.10,'steel','b')
    for x,e in((x0+.0,-1),(x1-.0,1)):
        x=x-.5 if e<0 else x+.5;g=[(x,a,max(u-.02,zg)) for a,u in pf]+[(x,yb,zg),(x,ya,zg)];b.fill(g if e<0 else g[::-1],'jc_wht') if False else b.fill([(x,a,z) for _,a,z in(g if e<0 else g[::-1])],'jc_wht')
    b.face([(xa,y0-.6,zg+.15),(xc,y0-.6,zg+.15),(xc,ya,zg+.42),(xa,ya,zg+.42)],'jc_vault');b.face([(xc,ya,zg+.1),(xa,ya,zg+.1),(xa,ya,zg+.42),(xc,ya,zg+.42)],'jc_wht');q=R(xa,xc,y0-.6,yb);b.sweep(q,[(-.9,zg-.02),(0,zg-.02),(0,zg+.15),(-.05,zg+.15),(-.05,zg-.02)],'jc_wht',True);b.face([(xa,y0-.6,zg+.15),(xa,ya,zg+.42),(xa,ya,zg+.15)],'jc_wht');b.face([(xc,ya,zg+.42),(xc,y0-.6,zg+.15),(xc,ya,zg+.15)],'jc_wht')
    with b.at(x0,y0): # sign corner: cantilevered slab faced with header bricks
        u,v=Ls-15.2,Ls-6.9;z=3.45;b.box(u,v,-1.25,0,z,z+.14,'jc_wht','nt');b.box(u,v,-1.25,0,z+.14,z+.62,B_,'nb')
        if LV>0:
            for k in range(int((v-u)/.13)):x=u+.065+k*.13;q4(b,x-.006,x+.006,z+.14,z+.62,-1.254,'jc_joint')
        if LV>=0:
            for c,x,h in zip('近春園西樓',(8.9,10.15,11.3,12.4,13.35),(.72,.72,.78,.62,.68)):text(b,c,Ls-22.6+x,0,2.05,h,'jc_gold',XING,.06)
        b.box(Ls-15.0,Ls-14.0,-.05,0,1.95,2.65,'jc_brass','n');LV>0 and [text(b,t_,Ls-14.5,-.05,zz,hh,'jc_black',HEI,.006,1.02) for t_,zz,hh in(('丘成桐数学科学中心',2.32,.098),('Yau Mathematical Sciences Center',2.2,.055),('清华大学',2.04,.08))]
        # door with a steel and glass canopy
        a,c=Ls-4.3,Ls-1.2;q4(b,a,c,.3,3.3,.6,'glass_b');[b.box(x-.04,x+.04,.52,.6,.3,3.3,'frame_dark','nbt') for x in(a+.04,a+.8,(a+c)/2,c-.8,c-.04)];b.box(a,c,.52,.6,2.6,2.7,'frame_dark','n');b.box(a,a+.02,0,.6,.3,3.3,B_,'wnb');b.box(c-.02,c,0,.6,.3,3.3,B_,'enb');b.face([(a,0,3.3),(a,.6,3.3),(c,.6,3.3),(c,0,3.3)],B_);b.box(a-.5,c+.5,-1.6,.6,0,.3,'jc_ggran','nb');b.box(a-.5,c+.5,-1.95,-1.6,0,.15,'jc_ggran','nb')
        zc=4.05;b.box(a-1.7,c+.9,-3.0,0,zc+.24,zc+.27,'jc_gpane','')
        for x in(a-1.6,a-.2,c-.7,c+.8):b.box(x-.07,x+.07,-3.0,0,zc,zc+.24,'steel','n')
        for y in(-3.0,-1.5):b.box(a-1.7,c+.9,y-.06,y+.06,zc-.02,zc+.2,'steel','')
        if LV>0:
            for x in(a-1.6,c+.8):b.tube((x,-2.6,zc+.25),(x,0,zc+1.5),.03,'steel',6)
        q4(b,Ls-14,Ls-10.5,.0,.0+.9,-1.6,'jc_gpane') if False else None
# ------------------------------------------------------------------ 荷二楼
def he2(s):
    b,rng=s.b,s.rng;T='jc_tan';x0,x1,y0,y1=-22.6,28.8,-4.8,7.3;L=x1-x0;c=5.1-2-x0;ST='jc_conc';ZE=10.05;f=[(0,3.25),(3.5,6.75),(7.0,ZE)];W=sp(2,.68,2,'jc_brown',.2,'jc_string',curt=.35,ac=.5);WZ=[(1.15,3.0),(4.5,6.45),(7.8,9.7)]
    bw=(L-4.8)/6
    def fr(b,Le,front):
        o=[];cc=c if front else Le-c;xs=[cc-2.4-bw*k for k in range(4)]+[cc+2.4+bw*k for k in range(4)];xs=sorted(max(0,min(Le,x)) for x in xs)
        for a,e in zip(xs,xs[1:]):
            if e-a<1:continue
            w=e-a
            for k,(z0,z1) in enumerate(WZ):
                if abs((a+e)/2-cc)<1:
                    if k>0 or not front:o.append(((a+e)/2-.92,(a+e)/2+.92,z0,z1,W))
                    else:o.append((cc-1.62,cc+1.62,.45,3.1,None))
                else:o+=[(a+w*q_-.88,a+w*q_+.88,z0,z1,W) for q_ in(.27,.73)]
        for (z0,z1),k in zip(f,range(3)):wl(b,Le,z0,z1,T,[u for u in o if z0<=u[2]<z1],rng=rng)
        for z0,z1 in((3.25,3.5),(6.75,7.0)):b.box(0,Le,-.05,0,z0,z1,ST,'n')
        for x in xs:
            if .3<x<Le-.3:b.box(x-.14,x+.14,-.07,0,.45,ZE,ST,'nb');LV>0 and pipe(b,x+.28,.2,ZE)
        b.box(0,Le,-.06,0,0,.45,ST,'n') if not front else [b.box(a,e,-.06,0,0,.45,ST,'n') for a,e in((0,cc-1.62),(cc+1.62,Le))]
    with b.at(x0,y0):
        fr(b,L,True)
        # doors
        a,e=c-1.62,c+1.62;D='jc_dbrown';q4(b,a,e,.45,3.1,.35,'glass_b');b.box(a,a+.02,0,.35,.45,3.1,T,'wnb');b.box(e-.02,e,0,.35,.45,3.1,T,'enb');b.face([(a,0,3.1),(a,.35,3.1),(e,.35,3.1),(e,0,3.1)],ST)
        for i in range(5):x=a+(e-a)*i/4;b.box(max(a,x-.06),min(e,x+.06),.27,.35,.45,3.1,D,'nbt')
        for z,h in((.45,.22),(2.45,.12),(3.0,.1)):b.box(a,e,.27,.35,z,z+h,D,'n')
        b.box(c-2.75,c+2.75,-1.75,0,3.22,3.46,ST,'n')
        for x in(c-2.2,c+2.2):P=[(x-.12,-1.5,3.22),(x-.12,0,3.22),(x-.12,0,2.75),(x-.12,-1.5,3.02)];b.face(P,ST);b.face([(p[0]+.24,p[1],p[2]) for p in P][::-1],ST);b.face([(x-.12,-1.5,3.02),(x-.12,0,2.75),(x+.12,0,2.75),(x+.12,-1.5,3.02)],ST);b.face([(x-.12,-1.5,3.22),(x-.12,-1.5,3.02),(x+.12,-1.5,3.02),(x+.12,-1.5,3.22)],ST)
        b.box(c-1.9,c+1.9,-1.6,.35,0,.45,'jc_ggran','nb');steps(b,c,3.8,.45,'jc_ggran',.34,-1.6,3)
        for x in(c-2.35,c+2.35):b.box(x-.45,x+.45,-2.3,-.06,0,.55,'jc_ggran','nb')
        LV>=0 and b.box(c+1.95,c+2.4,-.06,0,1.75,2.45,'jc_brass','n')
    with b.at(x1,y1,0,180):fr(b,L,False)
    for x,r in((x0,-90),(x1,90)):
        with b.at(x,y1 if r<0 else y0,0,r):
            Le=y1-y0;o=[(Le/2-.7,Le/2+.7,z0,z1,W) for z0,z1 in WZ[1:]]
            for z0,z1 in f:wl(b,Le,z0,z1,T,[u for u in o if z0<=u[2]<z1],rng=rng)
            for z0,z1 in((3.25,3.5),(6.75,7.0)):b.box(-.05,Le+.05,-.05,0,z0,z1,ST,'n')
            b.box(-.06,Le+.06,-.06,0,0,.45,ST,'n')
    ov=.95;q=R(x0-.4,x1+.4,y0-ov,y1+ov);b.fill([(x,y,ZE) for x,y in q][::-1],ST);b.sweep(q,[(0,ZE),(0,ZE+.24),(-.1,ZE+.24)],'jc_brown',True)
    b.box(x0,x0+.1,y0,y1,ZE,ZE+.4,T,'be');b.box(x1-.1,x1,y0,y1,ZE,ZE+.4,T,'bw')
    gab(b,x0,x1,y0,y1,ZE+.4,1.85,'jc_ptile',ov+.05,.45,T,'jc_brown');ym=(y0+y1)/2;zr=ZE+2.25;xc=x0+c
    b.box(xc-1.0,xc+1.0,ym-1.1,ym+1.1,zr-.6,zr+1.15,T,'b');b.box(xc-1.35,xc+1.35,ym-1.45,ym+1.45,zr+1.15,zr+1.24,'jc_brown','')
    hip(b,xc-1.2,xc+1.2,ym-1.3,ym+1.3,zr+1.24,.4,'jc_ptile',.1,'hh',.05)
    if LV>0:
        for yy,r in((ym-1.1,0),(ym+1.1,180)):
            with b.at(xc,yy,0,r):q4(b,-.7,.7,zr+.25,zr+1.0,-.01,'jc_black');[b.box(-.7,.7,-.05,-.012,zr+.28+k*.12,zr+.33+k*.12,'jc_string','n') for k in range(6)]
# ------------------------------------------------------------------ 荷园
def heyuan(s):
    b,rng=s.b,s.rng;W='jc_white';G='jc_oldgrey';K='jc_mesh';w=sp(2,0,1,'frame_dark',.2,None,curt=.15,fw=.07);Z=[(1.0,2.8),(4.8,6.8)]
    H=8.2;yS=-13.6;yN=-3.8 # east entrance zone between these
    o=lambda L:reg(L,max(2,int(L/4.2)),1.7,Z,w,.5)
    block(s,(-19.6,8.5,-17.3,9.3),0,H,W,{0:o,2:lambda L:[u for u in o(L) if u[0]>12],3:o},'jc_feltg',.7,'jc_wht',('jc_ggran',.45),skip=(1,))
    block(s,(-4.9,16.3,9.3,16.6),0,H,W,{1:lambda L:reg(L,2,1.5,Z,w,.5),2:o,3:lambda L:reg(L,2,1.5,Z,w,.5)},'jc_feltg',.7,'jc_wht',('jc_ggran',.45),skip=(0,))
    block(s,(8.5,16.3,yN,9.3),0,H-.02,W,{1:lambda L:reg(L,4,1.7,Z,w,.5)},'jc_feltg',.68,'jc_wht',('jc_ggran',.45),skip=(2,3));block(s,(8.5,16.3,-17.3,yS),0,H-.02,W,{0:lambda L:reg(L,2,1.7,Z,w,.5),1:lambda L:[(1.2,2.6,4.8,6.8,w)]},'jc_feltg',.68,'jc_wht',('jc_ggran',.45),skip=(3,))
    with edge(b,(8.5,yS),(8.5,yN)):wl(b,yN-yS,5.2,H,W,[(3,7,5.9,7.4,sp(4,0,1,'frame_dark',.2,None))],rng=rng)
    b.fill([(8.5,yS,5.2),(16.2,yS,5.2),(16.2,yN,5.2),(8.5,yN,5.2)],'jc_feltg')
    with b.at(16.3,yS,0,90): # x south to north
        L=yN-yS;fl=.45;pw=.55;xm=3.55;xp=[xm,xm+5.35]
        b.box(0,xm,.0,.3,0,4.75,'jc_black','nb');q4(b,.04,xm-.04,.25,4.72,-.02,K)
        b.box(1.75,2.05,-.14,-.02,.8,4.2,'jc_wht','n');b.box(0,L,-.03,.35,4.75,5.45,'jc_beigep','n')
        for x in xp:b.box(x,x+pw,-1.25,.3,0,5.35 if x==xp[0] else 5.35,G,'nb')
        a,c=xm+pw,xp[1];q4(b,a,c,3.75,4.75,.10,'jc_black');q4(b,a,c,3.75,4.75,.09,K)
        # moon gate: white frame, stone panel, round opening
        yy=.12;cx=(a+c)/2;R_=1.62;zc=fl+1.48;n=28 if LV>0 else 12
        circ=[(cx+R_*math.cos(t),zc+R_*math.sin(t)) for t in[math.asin(-1.46/R_)+(math.pi-2*math.asin(-1.46/R_))*i/n for i in range(n+1)]]
        z1=3.72;P=[(a,fl),(circ[-1][0],fl)]+circ[::-1]+[(circ[0][0],fl),(c,fl),(c,z1),(a,z1)];b.fill([(x,yy,z) for x,z in P],'jc_beigep')
        for (x,z),(u,v) in zip(circ,circ[1:]):
            b.face([(x,yy-.06,z),(x,yy+.45,z),(u,yy+.45,v),(u,yy-.06,v)][::-1],'jc_black');k=1.07;f=lambda x,z:(cx+(x-cx)*k,yy-.06,zc+(z-zc)*k);b.face([(x,yy-.06,z),(u,yy-.06,v),f(u,v),f(x,z)][::-1],'jc_black')
        b.fill([(x,yy+.45,z) for x,z in circ],'glass_b')
        for d in(-1,0,1):b.box(cx+d*1.0-.05,cx+d*1.0+.05,yy+.36,yy+.45,fl,zc+(1.1 if d else 1.55),'jc_black','nb')
        if LV>0:
            for d in(-1,1):b.box(cx+d*.5-.28,cx+d*.5+.28,yy+.40,yy+.44,fl+1.35,fl+1.75,'jc_brass','n');b.lathe([(.10,0),(.10,.05),(0,.05)],'steel',10,0,0) if False else None;b.box(cx+d*.14-.08,cx+d*.14+.08,yy+.34,yy+.38,fl+1.0,fl+1.16,'steel','n')
        for u,v,z0,zz in((a,a+.10,fl,3.72),(c-.10,c,fl,3.72),(a,c,3.62,3.76)):b.box(u,v,yy-.10,yy,z0,zz,'jc_wht','n')
        for u,v,z0,zz in((a+.18,a+.23,fl,3.5),(c-.23,c-.18,fl,3.5),(a+.18,c-.18,3.45,3.5)):b.box(u,v,yy-.03,yy,z0,zz,'jc_black','n')
        # plaque with notched corners
        pz,ph,pwid=4.27,.42,.92;d=.10;Q=[(-pwid,-ph+d),(-pwid+d,-ph+d),(-pwid+d,-ph),(pwid-d,-ph),(pwid-d,-ph+d),(pwid,-ph+d),(pwid,ph-d),(pwid-d,ph-d),(pwid-d,ph),(-pwid+d,ph),(-pwid+d,ph-d),(-pwid,ph-d)]
        b.xz([(cx+x,pz+z) for x,z in Q],-.05,.09,'jc_beigep');LV>=0 and text(b,'荷园',cx,-.05,pz-.23,.52,'jc_gold',XING,.03,1.6)
        # black glass panel right of the gate, low plinth
        b.box(xp[1]+pw,L,0,.3,0,4.75,W,'nb');q4(b,xp[1]+pw+.4,L-.0-.15,.9,4.2,-.02,'glass_b')
        b.box(a-.2,c+.2,-1.9,yy,0,fl,'jc_ggran','nb');b.box(a-.2,c+.2,-2.25,-1.9,0,.3,'jc_ggran','nb');b.box(a-.2,c+.2,-2.6,-2.25,0,.15,'jc_ggran','nb')
        b.box(xp[1]+pw+.05,L,-1.2,0,0,.5,'jc_ggran','nb');b.box(-.0,xm-.05,-.6,0,0,.35,'jc_ggran','nb')
        # steel pergola
        zp=6.15;u,v=xm-.2,xp[1]+pw+.5
        for x in(xm+pw/2,xp[1]+pw/2):
            for y in(-1.0,.1):b.box(x-.06,x+.06,y-.06,y+.06,5.35,zp,'jc_steel','bt')
        for y in(-2.5,-.45,1.6):b.box(u,v,y-.07,y+.07,zp,zp+.22,'jc_steel','')
        for k in range(6):x=u+(v-u)*k/5;b.box(x-.05,x+.05,-2.5,1.6,zp+.02,zp+.2,'jc_steel','ns')
        b.box(u+.1,v-.1,-2.4,1.5,zp+.22,zp+.24,'jc_awn','')
    zr=H-.7;s.clutter(R(-18,-6,-15,-2),zr,9);s.clutter(R(-6,8,-1,8),zr,7);s.clutter(R(-3,14,10,16),zr,4)
    for x0,y0,l,ax in((-17,4.5,18,'x'),(-9,-6,12,'x'),(2,-13,14,'y'),(-14,-14,16,'y')): # duct runs
        b.box(x0,x0+(l if ax=='x' else .7),y0,y0+(l if ax=='y' else .7),zr+.4,zr+1.1,'steel','')
        if LV>0:
            for k in range(4):t=l*(k+.5)/4;b.box(x0+(t if ax=='x' else .1),x0+(t+.1 if ax=='x' else .6),y0+(.1 if ax=='x' else t),y0+(.6 if ax=='x' else t+.1),zr,zr+.4,'iron','bt')
    b.box(6.5,14.5,-3.2,.5,zr,zr+.5,'jc_wht','b');[b.face([(6.7+k*2,-3.0,zr+.52),(8.5+k*2,-3.0,zr+.52),(8.5+k*2,.3,zr+.9),(6.7+k*2,.3,zr+.9)],'skylight') for k in range(4)]
def club(s):
    """工会俱乐部: no exterior photo; long hall with a flat ribbed roof (satellite), grey brick, high windows between piers"""
    b=s.b;x0,x1,y0,y1=-18.5,18.4,-10.3,6.9;G='jc_oldgrey';W=sp(3,.6,3,'jc_brown',.22,'jc_string',curt=.2);L=x1-x0;n=6
    o=reg(L,6,3.2,[(1.4,4.4)],W);oe=lambda Le:[(2.2,4.4,1.4,4.4,W),(Le-4.4,Le-2.2,1.4,4.4,W),(Le/2-1.7,Le/2+1.7,.45,3.4,None)]
    block(s,(x0,x1,y0,y1),0,6.6,G,{0:o,2:o,1:oe,3:lambda Le:reg(Le,3,2.2,[(1.4,4.4)],W)},'jc_felt',.35,'jc_conc',('jc_ggran',.45))
    for p,r,Le in edges(R(x0,x1,y0,y1)):
        if Le>20:
            with edge(b,p,r):[b.box(max(0,Le*k/6-.25),min(Le,Le*k/6+.25),-.16,0,.45,6.3,G,'nb') for k in range(7)]
    for k in range(1,6):x=x0+L*k/6;b.box(x-.12,x+.12,y0+.25,y1-.25,6.25,6.5,'jc_felt','b')
    with b.at(x1,y0,0,90):
        c=(y1-y0)/2;q4(b,c-1.7,c+1.7,.45,3.4,.3,'glass_b');[b.box(x-.05,x+.05,.2,.3,.45,3.4,'jc_brown','nbt') for x in(c-1.65,c-.8,c,c+.8,c+1.65)];b.box(c-1.7,c+1.7,.2,.3,2.7,2.8,'jc_brown','n');b.box(c-1.7,c-1.68,0,.3,.45,3.4,G,'wnb');b.box(c+1.68,c+1.7,0,.3,.45,3.4,G,'enb')
        b.box(c-2.6,c+2.6,-1.8,0,3.5,3.75,'jc_conc','n');b.box(c-2.2,c+2.2,-1.4,.3,0,.45,'jc_ggran','nb');steps(b,c,4.4,.45,'jc_ggran',.34,-1.4,3)
# ------------------------------------------------------------------ 强斋, 熙春园, 静斋
def qiang(s):
    b,rng=s.b,s.rng;B_='jc_obr';x0,x1,y0,y1=-5.3,8,-15.2,10.2;ZE=6.7;W=sp(2,.7,2,'jc_brown',.2,'jc_string',curt=.35,bars=1,ac=.25);W2=dict(W,bars=0,ac=.6);L=y1-y0;ra,rb=9.3,13.2;Z=[(.95,2.85,W),(4.25,6.05,W2)]
    e=[(a,a+1.45,*z) for a in(1.0,3.9,6.8,14.4,17.3,20.2,23.0) for z in Z]
    with b.at(x1,y0,0,90):
        wl(b,L,0,ZE,B_,[u for u in e]+[(ra,rb,0,ZE,None)],rng=rng)
        D=1.4;w='render_white'
        with b.at(0,D):
            c=(ra+rb)/2-.1;wl(b,rb,0,2.9,w,[(c-.95,c+.95,.12,2.75,None)],x0=ra);wl(b,rb,2.9,ZE,B_,[(ra+.9,rb-.75,3.6,6.0,sp(3,.7,3,'jc_brown',.12,None,curt=.5))],x0=ra,rng=rng)
            S_='steel';q4(b,c-.95,c+.95,.12,2.75,.12,'glass_b')
            for x in(c-.90,c,c+.90):b.box(x-.05,x+.05,.04,.12,.12,2.75,S_,'nbt')
            for z in(.12,.95,2.05):b.box(c-.95,c+.95,.04,.12,z,z+.12,S_,'n')
            q4(b,c-.85,c+.85,.24,.95,.10,S_)
            if LV>0:
                for z in(2.28,2.45,2.62):b.box(c-.85,c+.85,.05,.11,z,z+.025,S_,'n')
                for k in range(7):x=c-.8+k*.26;b.box(x,x+.02,.05,.11,2.17,2.75,S_,'nbt')
                for d in(-.1,.1):b.tube((c+d,-.05,.9),(c+d,-.05,1.5),.018,'alu_white',6);acu(b,rb-.7,3.7)
        for x,sg in((ra,1),(rb,-1)):
            f=[(x,0,0),(x,D,0),(x,D,2.9),(x,0,2.9)];b.face(f if sg>0 else f[::-1],w);f=[(x,0,2.9),(x,D,2.9),(x,D,ZE),(x,0,ZE)];b.face(f if sg>0 else f[::-1],B_)
        b.box(ra,rb,.02,D,2.78,2.9,w,'nt');b.box(ra,rb,.02,.14,2.78,3.42,'jc_redtile','');b.face([(ra,.14,2.9),(rb,.14,2.9),(rb,D,2.9),(ra,D,2.9)],'jc_conc')
        if LV>0:
            for z in(2.99,3.2):q4(b,ra,rb,z-.004,z+.004,.016,'jc_string')
            for k in range(1,26):x=ra+(rb-ra)*k/26;q4(b,x-.004,x+.004,2.78,3.42,.016,'jc_string')
        b.box(ra-.3,rb+.3,-.8,D,0,.12,'jc_redtile','nb')
        plaque(b,rb+.55,2.15,.36,.80,'jc_black','强斋','jc_sgreen',XING,.32,-.05,True)
        # cables slung across the front
        if LV>0:
            for d in(0,.06,.12,.2):
                pr=None
                for k in range(13):
                    t=k/12;v=(ra-3+(rb+7-ra+3)*t,-.12-d*.3,3.75-d-.55*abs(math.sin(t*math.pi*2.5))-.9*t)
                    if pr:b.tube(pr,v,.013,'iron',4)
                    pr=v
            acu(b,rb+3.45,1.5,1.05)
            for d in(0,.12):b.box(rb+2.75+d,rb+2.83+d,-.12,-.04,0,2.4,'jc_conc','b')
    for i,(p,r,Le) in enumerate(edges(R(x0,x1,y0,y1))):
        if i==1:continue
        with edge(b,p,r):wl(b,Le,0,ZE,B_,([(a,a+1.45,*z) for a in(1.2,4.2,7.2,10.2,13.2,16.2,19.2,22.4) for z in Z] if i==3 else [(a,a+1.4,*z) for a in(2.2,Le-3.6) for z in Z]),rng=rng)
    with b.at(0,0,0,90):gab(b,y0,y1,-x1,-x0,ZE,1.75,'jc_ptile',.75,.35,B_,'jc_wht',B_)
def xichun(s):
    b,rng=s.b,s.rng;G='jc_oldgrey';x0,x1=-4.9,7.3;WH='jc_wht';W=sp(3,0,1,'frame_dark',.22,'jc_string',curt=.1,bars='frame_dark',rm=G)
    N=(x0,x1,1.5,30.5);Le=29.
    block(s,N,0,4.3,G,{1:lambda L:reg(L,7,1.75,[(.95,2.75)],W,.8),2:lambda L:reg(L,2,1.75,[(.95,2.75)],W,1),3:lambda L:reg(L,7,1.75,[(.95,2.75)],W,.8)},'jc_feltg',.35,'jc_dgrey',('jc_slate',.35))
    for i,(p,r,L) in enumerate(edges(R(*N))):
        with edge(b,p,r):b.box(-.05,L+.05,-.06,0,3.35,3.5,WH,'n') if i!=0 else None
    # south part: open yard with steel louvres over it
    block(s,(x0,x1,-20.4,-10.5),0,4.6,G,{0:lambda L:reg(L,3,1.75,[(.95,2.75)],W,.8),1:lambda L:reg(L,2,1.75,[(.95,2.75)],W,.8),3:lambda L:reg(L,2,1.75,[(.95,2.75)],W,.8)},'jc_felt',.4,'jc_dgrey',('jc_slate',.35))
    for y in(-20,-15.5,-11):b.box(x0+.3,x1-.3,y-.09,y+.09,6.3,6.55,'jc_steel','');[b.box(x-.07,x+.07,y-.07,y+.07,4.2,6.3,'jc_steel','bt') for x in(x0+.6,x1-.6)]
    n=46 if LV>0 else 12 if LV==0 else 4
    for k in range(n):x=x0+.4+(x1-x0-.8)*k/(n-1);w=.045 if n>12 else .2;b.box(x-w/2,x+w/2,-20.3,-10.7,6.55,6.68,'jc_steel','')
    # entrance range
    ya,yb=-10.5,1.5;block(s,(x0,x1-.02,ya,yb),0,5.0,'render_white',{3:lambda L:reg(L,2,1.75,[(.95,2.75)],W,.8)},'jc_feltg',.35,WH,skip=(1,0,2))
    for y,r in((ya,0),(yb,180)):
        with b.at(x0 if r==0 else x1,y,0,r):q4(b,0,x1-x0,4.2,5.0,0,'render_white')
    with b.at(x1,ya,0,90):
        L=yb-ya;c=L/2;fl=.95;hw=2.7;wb='render_white'
        sl=sp(1,0,1,'frame_dark',.16,None,curt=0);wl(b,L,0,5.0,wb,[(c-hw,c+hw,fl,3.65,None),(c-hw-.95,c-hw-.42,fl,3.55,sl),(c+hw+.42,c+hw+.95,fl,3.55,sl)],rng=rng)
        # wing walls stepping down with brick copings
        for e in(-1,1):
            x=c+e*(L/2-.2)
            for y0_,y1_,h in((-1.1,0,5.3),(-2.4,-1.1,4.45)):b.box(x-.19,x+.19,y0_,y1_,0,h-.42,wb,'b');b.box(x-.23,x+.23,y0_-.04,y1_+.0,h-.42,h,G,'n')
        # vestibule
        d=1.5;K='jc_black'
        for (a,yy,r,wd,k) in((c-hw,-d,0,2*hw,(0,.26,.74,1)),(c-hw,0,-90,d,(0,1)),(c+hw,-d,90,d,(0,1))):
            with b.at(a,yy,0,r):
                q4(b,0,wd,fl,3.65,.04,'glass_b')
                for t in k:x=wd*t;b.box(max(0,x-.05),min(wd,x+.05),-.02,.04,fl,3.65,K,'nbt')
                for z,h in((fl,.08),(3.5,.15)):b.box(0,wd,-.02,.04,z,z+h,K,'n')
                b.box(0,wd,-.02,.04,fl+1.02,fl+1.1,'alu_grey','n')
        LV>=0 and (b.box(c-.8,c+.8,-d+.0,-d+.035,3.02,3.4,'jc_black','n'),text(b,'園春熙',c,-d,3.1,.24,'jc_gold',XING,.012,1.5))
        # own little tiled roof: concave slope to the front, hipped ends
        ze,zt=3.72,4.72;H=lambda t:3.3-.55*t;zf=lambda t:ze+.14+(zt-ze)*(.55*t+.45*t*t)
        b.push(Matrix.Translation((c,0,0)));S=slope(b,H,2.25,2.2,zf,.06,.05,'jc_slate',.21,4,5,'jc_slate',rw=.12)
        b.box(-3.25,3.25,-2.2,0,ze-.04,ze+.05,'jc_wht','n');b.box(-3.32,3.32,-2.28,-2.2,ze-.02,ze+.12,'jc_dgrey','')
        for e in(-1,1):
            P=[S(e,k/5) for k in range(6)];f=[(e*3.3,0,ze)]+[tuple(p) for p in P];f=[(e*3.28,-2.2,ze)]+[tuple(p) for p in P]+[(e*2.75,0,ze)];[b.face([(u.x,u.y,ze+.02),tuple(u),tuple(v),(v.x,v.y,ze+.02)][::(1 if e<0 else -1)],'jc_slate') for u,v in zip(P,P[1:])];b.face([(e*3.24,-2.31,ze+.02),(P[0].x,-2.31,ze+.02),(P[0].x,0,ze+.02),(e*3.24,0,ze+.02)][::-e],'jc_slate')
        for k in range(4):p,q=S(-1+k*.5,0),S(-.5+k*.5,0);b.face([(p.x,p.y,ze+.02),(q.x,q.y,ze+.02),q,p],'jc_dgrey')   # front edge of the tiles
        b.box(-2.8,2.8,-.16,0,zt+.0,zt+.24,'jc_slate','n');b.pop()
        # plinths, steps, trees
        b.box(c-hw-.1,c+hw+.1,-d-.35,0,0,fl,'granite','nb');steps(b,c,2*hw+.2,fl,'granite',.34,-d-.35,5)
        for e in(-1,1):
            a=c+e*(hw+.1);z=c+e*(L/2-.42);b.box(min(a,z),max(a,z),-2.6,0,0,fl,'jc_black','nb');potball(b,c+e*(hw+1.0),-1.75,fl,.55)
            LV>0 and b.box(c+e*(hw+1.0)-.45,c+e*(hw+1.0)+.45,-.1,-.02,fl+.2,fl+1.1,'jc_conc','n')
    for k in range(5):y=ya+2+k*2.0;b.box(x0+.5,x1-3,y-.1,y+.1,5.0,5.35,WH,'');LV>=0 and [b.box(x-.1,x+.1,y-.1,y+.1,4.6,5.0,WH,'tb') for x in(x0+.6,x1-3.1)]
    b.box(x0+1,x1-3.2,ya+2.2,yb-1.8,4.66,5.0,'skylight','b')
def jing(s):
    b,rng=s.b,s.rng;PK='jc_pink';GR='jc_ggran';ZT=12.2;W=sp(2,.66,1,'jc_dbrown',.22,None,curt=.35);X0,X1,Y0,Y1=-4.6,6.9,-7,36;zp=1.6
    poly=[(-8.5,-14.6),(10.3,-14.6),(10.3,-7),(X1,-7),(X1,Y1),(X0,Y1),(X0,-7),(-8.5,-7)]
    G=[(1.68,3.6)];U=[(5.4,7.1),(8.85,10.5)]
    for p,r,L in edges(poly):
        with edge(b,p,r):
            east=L>30 and p[0]>0;o=[];dc=20.5 if east else None
            if L>30:
                n=int((L-1.4)/3.1);m0=(dc-1.55-3.1*int((dc-1.55-.8)/3.1)) if east else (L-(n-1)*3.1)/2;xs=[m0+3.1*k for k in range(n+1) if .8<m0+3.1*k<L-.8]
                o+=[(x-.68,x+.68,z0,z1,W) for x in xs for z0,z1 in U]
                gx=[x+d for x in xs for d in(-.78,.78)]
                if east:gx=[dc+e*(2.65+1.58*k) for e in(-1,1) for k in range(14)]
                o+=[(x-.5,x+.5,z0,z1,W) for x in gx for z0,z1 in G if .7<x<L-.7]
                if east:o.append((dc-1.05,dc+1.05,.45,3.45,None))
                gr=[(a+c)/2 for a,c in zip(xs,xs[1:])][::2]
            elif L>5:
                n=max(1,round(L/3.4));o+=reg(L,n,1.35,U,W,.5)+reg(L,n,1.35,G,W,.5);gr=[]
            else:gr=[]
            wl(b,L,zp,ZT,PK,[(u[0],u[1],max(zp,u[2]),u[3],u[4]) if u[4] is None else u for u in o],rng=rng)
            for a,c in(((0,dc-1.7),(dc+1.7,L)) if east else ((0,L),)):b.box(a,c,-.07,0,0,zp,GR,'nb')
            b.box(-.03,L+.03,-.04,0,ZT-.18,ZT,'jc_wht','n')
            if LV>0:
                for x in gr:
                    for d in(-.12,0,.12):q4(b,x+d-.017,x+d+.017,3.75,ZT-.2,-.004,'jc_dred' if False else 'jc_joint')
                for x in gr[::4]:pipe(b,x+.5,.2,ZT-.1)
            if east:
                D='jc_dbrown';q4(b,dc-1.05,dc+1.05,.45,3.45,.5,'glass_b')
                for x in(dc-1.0,dc-.32,dc+.32,dc+1.0):b.box(x-.055,x+.055,.4,.5,.45,3.45,D,'nbt')
                for z,h in((.45,.18),(2.55,.12),(3.33,.12)):b.box(dc-1.05,dc+1.05,.4,.5,z,z+h,D,'n')
                for e in(-1,1): # stone surround with a second, taller step at the wall
                    a,c=sorted((dc+e*1.05,dc+e*1.72));b.box(a,c,-.30,.5,0,3.45,GR,'nb')
                b.box(dc-1.72,dc+1.72,-.30,.5,3.45,3.95,GR,'n');b.box(dc-1.45,dc+1.45,-.24,0,3.95,4.25,GR,'nb');b.box(dc-1.1,dc+1.1,-.2,0,4.25,4.45,GR,'nb')
                # bowed glass awning
                N=10 if LV>0 else 4;P=[(dc-2.3+4.6*i/N,3.78+.62*(1-(2*i/N-1)**2)) for i in range(N+1)]
                for (a,u),(c,v) in zip(P,P[1:]):
                    b.face([(a,-1.45,u),(c,-1.45,v),(c,-.3,v+.02),(a,-.3,u+.02)],'jc_awn',smooth=True);b.face([(a,-.3,u-.02),(c,-.3,v-.02),(c,-1.45,v-.03),(a,-1.45,u-.03)],'jc_awn',smooth=True);b.face([(a,-1.47,u-.07),(c,-1.47,v-.07),(c,-1.47,v+.03),(a,-1.47,u+.03)],'alu_white')
                if LV>0:
                    for e in(-1,1):b.tube((dc+e*2.1,-1.4,3.86),(dc+e*1.6,-.3,3.45),.025,'iron',5);b.box(dc+e*1.95-.1,dc+e*1.95+.1,-.34,-.12,2.85,3.12,'jc_black','');b.lathe([(.14,3.12),(0,3.28)],'jc_black',6,dc+e*1.95,-.23);b.box(dc+e*1.95-.02,dc+e*1.95+.02,-.2,0,3.0,3.04,'iron','n')
                with b.at(0,-.30):plaque(b,dc+1.42,2.05,.42,1.05,'jc_blueplq','静斋','jc_slate',XING,.34,-.05,True)
                b.box(dc-1.75,dc+1.75,-1.35,.5,0,.45,GR,'nb') if False else b.box(dc-1.72,dc+1.72,-1.1,.5,0,.45,GR,'nb');steps(b,dc,3.0,.45,GR,.36,-1.1,3)
                for e in(-1,1):b.box(dc+e*1.95-.42,dc+e*1.95+.42,-1.9,-.07,0,.62,GR,'nb');b.box(dc+e*1.95-.47,dc+e*1.95+.47,-1.95,-.07,.62,.72,GR,'n')
    b.fill([(x,y,ZT-.4) for x,y in poly],'jc_feltg');b.sweep(poly,[(.04,ZT-.02),(.06,ZT),(.06,ZT+.1),(-.24,ZT+.1),(-.24,ZT-.4)],'jc_conc',True)
    b.box(-3.5,3,16,22,ZT-.4,ZT+2.4,PK,'b');b.box(-3.7,3.2,15.8,22.2,ZT+2.4,ZT+2.55,'jc_conc','');s.clutter(R(-3,5,-3,14),ZT-.4,8);s.clutter(R(-7,8,-13,-8),ZT-.4,3)
# ------------------------------------------------------------------ 西院, the courtyard houses
def xy_house(s,rects,lvh=3.05,tile=None):
    """grey-painted brick bungalow; rects = (x0,x1,y0,y1,axis) wings, first is the main range"""
    b,rng=s.b,s.rng;M='jc_greyp' if rng.random()<.72 else 'jc_oldgrey';tile=tile or rng.choice(('jc_ptile','jc_ptile','jc_stile'));fr=rng.choice(('jc_brown','jc_dred','jc_brown'));W=sp(3,.68,3,fr,.14,'jc_string',curt=.4,bars=1 if rng.random()<.4 else 0,ac=.22)
    for k,(x0,x1,y0,y1,ax) in enumerate(rects):
        z=lvh-(.0 if k==0 else .28);q=R(x0,x1,y0,y1);D='jc_trimg'
        for i,(p,r,L) in enumerate(edges(q)):
            m=((p[0]+r[0])/2,(p[1]+r[1])/2);n=(r[1]-p[1],p[0]-r[0]);o_=(m[0]+n[0]/L*.4,m[1]+n[1]/L*.4)
            if any(a-.01<o_[0]<c+.01 and e-.01<o_[1]<g+.01 for j,(a,c,e,g,_) in enumerate(rects) if j!=k):hide=True
            else:hide=False
            gable=(ax=='x' and i in(1,3)) or (ax=='y' and i in(0,2))
            with edge(b,p,r):
                o=[]
                if not hide and L>3:
                    if gable:o=[(L*t-.5,L*t+.5,1.25,2.3,dict(W,cols=2,tc=2,ac=0)) for t in((.3,.7) if L>5 else (.5,)) if rng.random()<.6]
                    else:
                        nn=max(1,round(L/3.1));w=1.45;o=reg(L,nn,w,[(1.0,2.55)],W,.3)
                        if i==0 and nn>1:
                            j=nn//2;a=o[j][0]+.2;o[j]=(a,a+1.05,.18,2.6,sp(1,.78,1,fr,.12,None,curt=.5))
                wl(b,L,0,z,M,o,rng=rng)
                if LV>=0 and not hide:
                    X=0.
                    for u in sorted([u for u in o if u[2]<.8],key=lambda u:u[0])+[(L,L,0,0,0)]:
                        if u[0]-X>.05:b.box(X,u[0],-.03,0,0,.85,D,'nb')
                        X=u[1]
                    if not gable and LV>0:
                        for d,za in((.06,z-.24),(.12,z-.12)):b.box(-.02,L+.02,-d,0,za,za+.12,M,'n')
                    if gable and LV>0 and rng.random()<.3:acu(b,L*.5+rng.uniform(-.3,.3),1.35,.95)
        h=(min(x1-x0,y1-y0)/2)*(.52 if k==0 else .48)
        if ax=='x':gab(b,x0,x1,y0,y1,z,h,tile,.42,.12,M,'wood_eave',M,vent=True)
        else:
            with b.at(0,0,0,90):gab(b,y0,y1,-x1,-x0,z,h,tile,.42,.12,M,'wood_eave',M,vent=True)
def lean(s,q,h,m,rf,dz=.35):
    """yard shed: low box with a single pitch falling south"""
    x0,x1,y0,y1=q;b=s.b;w=sp(3,.7,3,'jc_brown',.1,'jc_string',curt=.5)
    for i,(p,r,L) in enumerate(edges(R(*q))):
        with edge(b,p,r):wl(b,L,0,h,m,reg(L,max(1,round(L/3.4)),1.4,[(.95,h-.35)],w,.2) if L>2.6 and i==0 else [],rng=s.rng)
    b.face([(x0-.15,y0-.3,h+.02),(x1+.15,y0-.3,h+.02),(x1+.15,y1,h+dz),(x0-.15,y1,h+dz)],rf);b.face([(x0-.15,y0-.3,h-.04),(x0-.15,y1,h+dz-.06),(x1+.15,y1,h+dz-.06),(x1+.15,y0-.3,h-.04)],'jc_brown');b.face([(x0-.15,y0-.3,h-.04),(x1+.15,y0-.3,h-.04),(x1+.15,y0-.3,h+.02),(x0-.15,y0-.3,h+.02)],'jc_brown')
    for x,k in((x0-.15,1),(x1+.15,-1)):b.face([(x,y0-.3,h-.04),(x,y0-.3,h+.02),(x,y1,h+dz),(x,y1,h+dz-.06)][::k],'jc_brown')
    b.face([(x1,y1,h),(x0,y1,h),(x0,y1,h+dz),(x1,y1,h+dz)],m);b.face([(x0,y0,h),(x0,y0,h+.02),(x0,y1,h+dz),(x0,y1,h)],m);b.face([(x1,y0,h),(x1,y0,h+.02),(x1,y1,h+dz),(x1,y1,h)][::-1],m)
def yard(s,x0,x1,y0,y1,h=2.3,m='jc_greyp',gate=None,sides='wse'):
    """courtyard wall round x0..x1,y0..y1 (north side is the house); gate = (side, position along the wall, name)"""
    b=s.b;E=dict(s=((x0,y0),(x1,y0)),e=((x1,y0),(x1,y1)),w=((x0,y1),(x0,y0)))
    for k in sides:
        p,r=E[k];L=math.dist(p,r)
        with edge(b,p,r):
            g=gate if gate and gate[0]==k else None;P=[(0,L)] if not g else [(0,g[1]-1.05),(g[1]+1.05,L)]
            for a,c in P:
                if c-a>.1:b.box(a,c,0,.24,0,h,m,'b');b.box(a,c,-.05,.29,h,h+.08,m,'');LV>0 and b.box(a,c,-.03,0,0,.8,'jc_trimg','nb')
            if g:
                for e in(-1,1):
                    x=g[1]+e*1.3;b.box(x-.28,x+.28,-.1,.46,0,h+.15,'jc_trimg','b')
                    for t,w in((0,.34),(.08,.38),(.16,.30),(.24,.22)):b.box(x-w,x+w,.18-w,.18+w,h+.15+t,h+.23+t,m,'')
                if g[2]:
                    with b.at(0,-.10):b.box(g[1]-1.52,g[1]-1.08,-.015,0,h-.75,h-.42,'jc_brass','n');LV>=0 and (text(b,'西院',g[1]-1.3,-.015,h-.555,.085,'jc_black',HEI,.004,1.4),text(b,g[2],g[1]-1.3,-.015,h-.70,.095,'jc_black',HEI,.004,1.05))
                if LV>=0: # sheet-steel gate leaf standing open
                    a=g[1]+1.02;b.box(a-.03,a+.01,-1.5,-.0,.12,h-.15,'jc_steel','');LV>0 and [b.box(a-.05,a-.03,-1.5+.18*t,-1.45+.18*t,.12,h-.15,'jc_steel','ebt') for t in range(9)]
XY_H=[(-5.4,6.4,1.9,8.1,'x'),(-5.4,6.4,-9.4,-3.3,'x'),(-2.2,2.8,-3.3,1.9,'y')]
XY={**{i:XY_H for i in range(746,754)},**{i:[(-6.3,9.4,-4,2.7,'x')] for i in(754,755,756,757,758,759,762)},**{i:[(-7.4,11.2,-4.4,2.9,'x')] for i in(766,769,771,772)},760:[(-2.1,3.2,-5.9,3.9,'y')],761:[(-9,9.6,.7,7.7,'x'),(4,9.6,-8.8,.7,'y')],763:[(-9.1,9.2,-.1,6.9,'x'),(4.4,9.2,-10.4,-.1,'y')],764:[(-7,7.9,-1.1,4.9,'x'),(2.6,7.9,-6.2,-1.1,'y')],
  **{i:[(-7.3,8,-.8,4.5,'x'),(2.9,8,-6,-.8,'y')] for i in(765,767,768,770)},773:[(-6.3,10.5,1.6,8.2,'x'),(-6.3,-1.1,-6.6,1.6,'y')]}
XYN={767:'十一号',770:'十二号',772:'十三号',765:'十号',773:'十四号'}
def xiyuan(k):
    def f(s):
        r=XY[k];xy_house(s,r);x0=min(q[0] for q in r);x1=max(q[1] for q in r);y0=min(q[2] for q in r);y1=r[0][2];rg=s.rng
        rf=lambda:rg.choice(('jc_felt','jc_stile','jc_ptile','jc_conc','jc_slate'))
        if len(r)==1:
            w=x1-x0
            if w>10:
                lean(s,(x0+.1,x0+3.3,y0-4.6,y0-.55),2.3,'jc_greyp',rf());yard(s,x0,x1,y0-6.0,y0,2.2,gate=('e',3.2,XYN.get(k)) if k in(771,772) else ('s',w*.62,XYN.get(k)));lean(s,(x1-4.1,x1-1.0,y0-5.6,y0-3.2),2.2,'jc_oldgrey',rf())
        elif len(r)==2:
            a,c,e,g,_=r[1];left=a<=x0+.01
            if left:yard(s,c,x1,e,y1,2.25,gate=('s',2.6,XYN.get(k)),sides='se');lean(s,(x1-3.4,x1-.3,e+.4,e+3.4),2.25,'jc_greyp',rf())
            else:yard(s,x0,a,e,y1,2.25,gate=('s',a-x0-2.0,XYN.get(k)),sides='sw');lean(s,(x0+.3,x0+3.5,e+.35,e+3.2),2.25,'jc_greyp',rf())
            if y1-e>7:lean(s,(x0+.3 if not left else x1-3.6,x0+3.2 if not left else x1-.3,y1-3.6,y1-.6),2.4,'jc_oldgrey',rf())
        elif len(r)==3: # the narrow yards either side of the link
            for q in((-5.3,-2.4),(3.0,6.3)):
                if rg.random()<.75:lean(s,(q[0],q[1],-3.1,-.4),2.25,'jc_greyp',rf(),.3)
                b=s.b;x=q[0] if q[0]<0 else q[1]-.24;b.box(x,x+.24,-.4,1.85,0,2.2,'jc_greyp','b')
    return f
# ------------------------------------------------------------------ small buildings
def small(rects,m,st=1,roof='hip',tile='jc_ptile',h=3.3,flat=None):
    def f(s):
        b=s.b;W=sp(2,.68,2,'jc_brown',.15,'jc_string',curt=.35,ac=.3)
        for k,(x0,x1,y0,y1) in enumerate(rects):
            Z=[(1.0+h*i,2.6+h*i) for i in range(st)];g=lambda L:reg(L,max(1,round(L/3.2)),1.4,Z,W,.4) if L>2.4 else []
            def fr(L):
                o=g(L)
                if k==0 and L>4:j=len(Z)*(len(o)//len(Z)//2);u=o[j];o[j]=(u[0]+.1,u[1]-.1,.15,2.6,sp(1,.8,1,'jc_brown',.12,None))
                return o
            if roof=='flat':block(s,(x0,x1,y0,y1),0,h*st+.5,m,{0:fr,1:g,2:g,3:g},flat or 'jc_feltg',.35,'jc_conc',('jc_trimg',.4))
            else:
                z=h*st;block(s,(x0,x1,y0,y1),0,z,m,{0:fr,1:g,2:g,3:g},None,base=('jc_trimg',.5));hh=min(x1-x0,y1-y0)/2*.5
                if roof=='hip':hip(b,x0,x1,y0,y1,z,hh+.2,tile,.45,'hh' if k==0 else 'gg',ridge=.1);k and [b.face(f_,m) for f_ in([(x0,y0,z),(x1,y0,z),((x0+x1)/2,y0,z+hh)],)]
                elif x1-x0>=y1-y0:gab(b,x0,x1,y0,y1,z,hh,tile,.4,.15,m)
                else:
                    with b.at(0,0,0,90):gab(b,y0,y1,-x1,-x0,z,hh,tile,.4,.15,m)
    return f
def world_frame(s):s.b.push(Matrix.Rotation(math.radians(-s.A),4,'Z')@Matrix.Translation((-s.cx,-s.cy,0)))
def cabin(b,x0,x1,y0,y1,z0=0.,h=2.7,m='jc_cabin',rf='jc_wht',fr='y',st=1):
    """portable cabin with ribbed panel walls; doors and windows on both long sides"""
    for k in range(st):
        z=z0+k*h;b.box(x0,x1,y0,y1,z,z+h,m,'b' if k==st-1 else 'bt');L=(x1-x0) if fr=='y' else (y1-y0);n=max(1,round(L/3.3))
        for sd in(0,1):
            with b.at(*(((x0,y0,0,0) if sd==0 else (x1,y1,0,180)) if fr=='y' else ((x1,y0,0,90) if sd==0 else (x0,y1,0,-90)))):
                b.box(0,L,-.05,0,z+h-.18,z+h,'jc_hoardb','n')
                for i in range(n):
                    x=L*(i+.5)/n;q4(b,x-.95,x+.05,z+1.0,z+2.0,-.02,'glass_b')
                    if LV>0:
                        [b.box(a,c,-.05,0,e,g,'frame_white','n') for a,c,e,g in((x-1.0,x+.1,z+.95,z+1.0),(x-1.0,x+.1,z+2.0,z+2.05),(x-1.0,x-.95,z+1,z+2),(x+.05,x+.1,z+1,z+2),(x-.47,x-.43,z+1,z+2))]
                    if sd==0:b.box(x+.45,x+1.3,-.04,0,z+.08,z+2.1,'frame_white','n')
    b.box(x0-.12,x1+.12,y0-.12,y1+.12,z0+st*h,z0+st*h+.12,rf,'')
def yewu(s): # 1070554931: four white prefabricated units and a long brown shed south of the garden
    b=s.b;world_frame(s)
    for x0,y0 in((-467,-355),(-455.5,-355),(-467,-361),(-455.5,-361)):cabin(b,x0,x0+10,y0,y0+2.5)
    b.box(-449,-443,-381,-364,0,3.0,'jc_rust','bt');hip(b,-449,-443,-381,-364,3.0,.9,'jc_rust',.3,'gg');b.pop()
def heap(b,cx,cy,rx,ry,h,m,rng,n=18,k=6):
    """netted spoil heap: lumpy dome"""
    if LV<1:n,k=(10,3) if LV==0 else (6,2)
    ph=[rng.uniform(0,6.3) for _ in range(4)];r=lambda a:1+.13*math.sin(2*a+ph[0])+.09*math.sin(3*a+ph[1])+.05*math.sin(5*a+ph[2])
    def P(i,j):a=2*math.pi*i/n;t=j/k;R_=r(a)*math.cos(t*math.pi/2)**.8;return(cx+rx*R_*math.cos(a),cy+ry*R_*math.sin(a),h*(math.sin(t*math.pi/2)**1.3)*(1+.10*math.sin(3*a+ph[3])*(1-t)))
    for j in range(k):
        for i in range(n):q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)];b.face(q if j<k-1 else q[:3],m,smooth=True)
def hoard(b,pts,h=2.5):
    """blue-white steel hoarding with posts"""
    for p,q in zip(pts,pts[1:]):
        L=math.dist(p,q)
        with edge(b,p,q):
            b.box(0,L,-.03,.03,.25,h,'jc_hoard','bt');b.box(0,L,-.10,.10,0,.25,'jc_conc','b');b.box(0,L,-.05,.05,h,h+.10,'jc_hoardb','')
            if LV>0:
                n=max(1,round(L/3))
                for i in range(n+1):x=L*i/n;b.box(x-.05,x+.05,-.07,.07,.25,h,'jc_hoardb','bt')
def site(k):
    """the demolished houses west of the lane: since the survey the plot is an excavation behind hoarding, spoil under green nets, cabins"""
    def f(s):
        b,rg=s.b,s.rng;world_frame(s);N='jc_net'
        if k==0:heap(b,-756,-228,9,16,3.6,N,rg);heap(b,-748,-256,10,9,2.8,N,rg);heap(b,-762,-262,5,9,2.2,N,rg)
        elif k==1:heap(b,-713,-252,8,13,3.2,N,rg);heap(b,-722,-268,8,7,2.4,N,rg)
        elif k==2: # pit with sprayed slopes: berm ring and a dark water-logged bottom
            pts=[(-752,-366),(-731,-366),(-729,-324),(-754,-326)];c=(sum(p[0] for p in pts)/4,sum(p[1] for p in pts)/4)
            sc=lambda t:[(c[0]+(p[0]-c[0])*t,c[1]+(p[1]-c[1])*t) for p in pts];A,B_,C,D=sc(1.18),sc(1.08),sc(1.0),sc(.8)
            for i in range(4):
                j=(i+1)%4
                for u,v,z0,z1,m in((A,B_,0,.9,'jc_earth'),(B_,C,.9,.9,'jc_earth'),(C,D,.9,.06,'jc_beigep')):b.face([(*u[i],z0),(*u[j],z0),(*v[j],z1),(*v[i],z1)],m)
            b.fill([(*p,.06) for p in D],'jc_mudw')
            if LV>0:
                for i in range(4):
                    p,q=B_[i],B_[(i+1)%4];n=max(2,round(math.dist(p,q)/2.5))
                    for t in range(n):a=(p[0]+(q[0]-p[0])*t/n,p[1]+(q[1]-p[1])*t/n);b.tube((*a,.85),(*a,2.0),.03,'jc_reds',5)
                    for z in(1.4,1.95):b.tube((*p,z),(*q,z),.025,'jc_reds',4)
        elif k==3:cabin(b,-741,-728,-389,-386,fr='y');cabin(b,-741,-728,-383.6,-380.6,fr='y')
        elif k==4:heap(b,-728,-219,10,5,2.2,N,rg)
        elif k==5:cabin(b,-703,-683,-215,-209,0,2.8,st=2);hoard(b,[(-703.5,-204.5),(-768,-201)])
        elif k==6:cabin(b,-706.5,-703.3,-324,-300,0,2.7,fr='x')
        elif k==7:heap(b,-711,-288,4.5,7,2.0,N,rg)
        elif k==8:heap(b,-748,-289,13,8,3.4,N,rg);heap(b,-728,-291,7,7,2.4,N,rg)
        b.pop()
    return f
def fence_obj():
    b=B('jc_site_fence');hoard(b,[(-768,-201),(-768,-392),(-700.5,-392),(-700.5,-226)]);b.box(-701,-700,-226,-219,2.6,3.0,'jc_hoardb','');[b.box(-700.9,-700.3,y-.3,y+.3,0,2.6,'jc_hoardb','b') for y in(-226,-219)];return b.build((0,0,0),0)
#--TAIL--
import b_staff_canteens as _sc   # 荷园, 熙春园 rebuilt from photographs (heyuan, xichun above are the old versions)
SPEC={84106845:bio,80716519:hosp,1070554929:linglingge,1059178271:linyi,1359847314:ruins,80716523:hotel,226625358:xilou,84274080:he2,84273997:_sc.heyuan,226666911:club,84273996:qiang,84273995:_sc.xichunyuan,84273994:jing,
 226625357:small([(-14.5,6,-3,9),(-5.5,1,-7.5,-3)],'jc_oldgrey'),1070554930:small([(-6,9.1,-3.1,2.1)],'jc_greyp',1,'flat',h=2.6),1070554931:yewu,1150469990:small([(-7.6,11.5,-8.1,5.4)],'jc_oldgrey',2,'flat',h=3.5),
 1341538877:small([(-2.5,3.9,-4.4,2.9)],'jc_greyp',1,'flat',h=2.6),1341538878:small([(-3.4,5.1,-4,2.6)],'jc_greyp',1,'hip','jc_stile',h=2.9),1526557805:small([(-4.6,6.8,-4.3,2.8)],'jc_greyp',1,'flat',h=2.7),
 **{1524720000+k:xiyuan(k) for k in XY},**{i:site(k) for k,i in enumerate((1058893168,1058893169,1058893171,1065783252,1065783253,1065783254,1065783255,1065783256,1065783257))}}
import os
def extra():return [] if os.environ.get('Z_ONLY') else [hetang_obj(),fence_obj()]

build=zone(SPEC,extra)
