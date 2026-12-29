"""Zone "north": staff slabs 西北小区 / 荷清苑 / 19-23宿舍, 清华附中, the new physics building, the power-plant yard, north bath house.
Evidence: research/bld_student.md, bld_west.md; photos ref/z_north (fz_*.jpg = the high school's own pictures), ref/bld_west/phys_*, ref/bld_student. What no photo shows is marked 'inferred'."""
from zkit import *
SIZE.update(nt_red=2,nt_orange=2,nt_dred=2)
PLAIN.update(nt_beige=((.56,.51,.40),.85,0),nt_brown=((.047,.039,.034),.85,0),nt_mansard=((.10,.125,.14),.55,.1),nt_panel=((.45,.40,.325),.9,0),nt_joint=((.16,.14,.115),.95,0),nt_ochre=((.30,.165,.080),.85,0),nt_grey=((.31,.31,.30),.85,0),nt_pale=((.60,.59,.56),.8,0),
  nt_mesh=((.045,.040,.036),.6,.3),nt_white=((.74,.73,.70),.55,0),nt_cream=((.70,.64,.52),.6,0),nt_black=((.020,.024,.028),.35,.4),nt_glass=((.022,.036,.050),.05,0),nt_glass2=((.05,.09,.13),.06,0),nt_brick=((.33,.115,.062),.8,0),nt_orangered=((.52,.115,.03),.5,0),
  nt_granite=((.36,.345,.315),.7,0),nt_grandark=((.20,.185,.165),.7,0),nt_metal=((.40,.47,.45),.45,.3),nt_beigeroof=((.48,.40,.29),.6,.1),nt_mauve=((.225,.195,.178),.85,0),nt_bronze=((.125,.098,.085),.5,.3),nt_redpanel=((.29,.075,.055),.45,.05),nt_steelblue=((.22,.27,.34),.35,.5),
  nt_membrane=((.80,.79,.75),.5,0),nt_truss=((.62,.56,.42),.5,.1),nt_seatb=((.020,.105,.27),.4,0),nt_seaty=((.68,.40,.02),.4,0),nt_seatr=((.50,.035,.03),.4,0),nt_door=((.02,.10,.075),.5,0),nt_blueroof=((.05,.12,.33),.5,.1),nt_shed=((.42,.45,.48),.5,.2),nt_purple=((.13,.04,.21),.5,0),nt_atrium=((.10,.19,.19),.08,.1),nt_sign=((.80,.80,.78),.4,0),nt_slit=((.20,.27,.27),.12,0),nt_pinkgr=((.30,.19,.145),.75,0),nt_ash1=((.30,.265,.205),.95,0),nt_ash2=((.24,.215,.17),.95,0),nt_ash3=((.36,.325,.26),.95,0),nt_led=((.55,.09,.02),.3,0))
W2=style(w=1.5,h=1.5,fr='frame_white',cols=2,rows=2,rev=.12,sm='conc',lint=None,curt=.14,fw=.05)
def sty(S,**k):return dict(S,**k)
WS=sty(W2,cols=2,rows=1);WD=sty(W2,fr='nt_black');F3=sty(W2,cols=3)
# ------------------------------------------------------------------ helpers, all in the frame of one wall (x along it, -y outside)
def Q(b,x0,x1,z0,z1,m,y=0):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def top(b,x0,x1,y0,y1,z,m):b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
def panel(b,x0,x1,z0,z1,m,ops,lv,rng):
    """wall field with openings (xc,z,w,h,S); openings standing above each other must share xc and w"""
    if lv<0 or not ops:
        Q(b,x0,x1,z0,z1,m)
        for xc,z,w,h,S in ops:Q(b,xc-w/2,xc+w/2,z,z+h,S.get('gl') or 'glass',-.03)
        return
    C={}
    for o in ops:C.setdefault((round(o[0]-o[2]/2,3),round(o[0]+o[2]/2,3)),[]).append(o)
    x=x0
    for (a,c),L in sorted(C.items()):
        if a-x>1e-3:Q(b,x,a,z0,z1,m)
        z=z0
        for o in sorted(L,key=lambda o:o[1]):
            if o[1]-z>1e-3:Q(b,a,c,z,o[1],m)
            win(b,o[0],o[1],o[4],m,lv,rng,o[2],o[3]);z=o[1]+o[3]
        if z1-z>1e-3:Q(b,a,c,z,z1,m)
        x=c
    if x1-x>1e-3:Q(b,x,x1,z0,z1,m)
def side(p,q):
    dx,dy=(q[0]-p[0]),(q[1]-p[1]);return ('s' if dx>0 else 'n') if abs(dx)>abs(dy) else ('e' if dy>0 else 'w')
def skin(s,q,z0,st,mat,ops,pl=.5,plm='nt_grey',hid=()):
    """walls of an outline: mat=name or f(side,k), ops(side,k,L,p)->openings with z above the floor; hid: outlines that cover parts"""
    b,lv=s.b,s.lv;mf=mat if callable(mat) else (lambda sd,k:mat)
    for p,r,L in edges(q):
        sd=side(p,r)
        with edge(b,p,r):
            z=z0+pl;run=None
            for k,h in enumerate(st):
                O=ops(sd,k,L,p) or [];m=mf(sd,k)
                if hid and O:
                    t=math.atan2(r[1]-p[1],r[0]-p[0]);O=[o for o in O if not any(H[1]<=z+o[1]<H[2] and inside(H[0],p[0]+math.cos(t)*o[0]+math.sin(t)*.5,p[1]+math.sin(t)*o[0]-math.cos(t)*.5) for H in hid)]
                O=[(o[0],z+o[1],*o[2:]) for o in O if o[0]-o[2]/2>.05 and o[0]+o[2]/2<L-.05]
                if lv<0:
                    if run and run[1]==m:run[2]=z+h
                    else:
                        if run:Q(b,0,L,run[0],run[2],run[1])
                        run=[z if k else z0,m,z+h]
                    for xc,zz,w,hh,S in O:Q(b,xc-w/2,xc+w/2,zz,zz+hh,S.get('gl') or 'glass',-.03)
                else:panel(b,0,L,z,z+h,m,O,lv,s.rng)
                z+=h
            if run:Q(b,0,L,run[0],run[2],run[1])
            elif pl and lv>=0:Q(b,0,L,z0,z0+pl,mf(sd,0))
    if pl and lv>=0:b.sweep(q,[(.08,z0),(.08,z0+pl-.06),(0,z0+pl)],plm,True)
    return z0+pl+sum(st)
def flat(s,q,z,m='roof_mid',ph=.8,cop='conc',wall=None,t=.25,o=.06,h=.16):
    """flat roof with parapet: outer face in wall, coping band of height h"""
    b=s.b;b.fill([(x,y,z+.02) for x,y in q],m)
    if ph<=0:return
    if wall:b.sweep(q,[(0,z),(0,z+ph-h)],wall,True)
    b.sweep(q,[(0,z+ph-h),(o,z+ph-h),(o,z+ph),(-t,z+ph),(-t,z)] if s.lv>=0 else [(0,z+ph-h),(0,z+ph),(-t,z+ph),(-t,z)],cop,True)
def bands(s,q,Z,m='nt_white',h=.4,d=.05):
    for z in Z:
        s.b.sweep(q,[(0,z),(d,z),(d,z+h),(0,z+h)] if s.lv>=0 else [(.03,z),(.03,z+h)],m,True)
def rowc(L,bay,mg=.8):
    n=max(1,round((L-2*mg)/bay));w=(L-2*mg)/n;return [mg+w*(i+.5) for i in range(n)]
def rect4(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def bay3(b,x0,x1,d,z0,z1,m,lv,rng,gz=None,S=None,cols=4,skins='bt',sidecol=1):
    """box projecting d from the wall (faces -y,w,e and top/bottom) with one glazed band gz=(za,zb) wrapped round the three sides"""
    b.box(x0,x1,-d,0,z0,z1,m,'n'+('' if gz is None else 'swe'))
    if gz is None:return
    a,c=gz
    if a>z0+1e-3:b.box(x0,x1,-d,0,z0,a,m,'nbt')
    if c<z1-1e-3:b.box(x0,x1,-d,0,c,z1,m,'nbt')
    if lv<0:
        Q(b,x0,x1,a,c,'glass_b',-d)
        with b.at(x0,0,0,-90):Q(b,0,d,a,c,'glass_b')
        with b.at(x1,0,0,90):Q(b,-d,0,a,c,'glass_b')
        return
    pane(b,x0,x1,a,c,-d,sty(S,cols=cols),lv,rng)
    with b.at(x0,0,0,-90):pane(b,0,d,a,c,0,sty(S,cols=sidecol),lv,rng)
    with b.at(x1,0,0,90):pane(b,-d,0,a,c,0,sty(S,cols=sidecol),lv,rng)
def acu(b,x,z,lv,y=0,shelf=None,w=.84):
    """split air conditioner outdoor unit on a bracket or white shelf"""
    if lv<1:return
    if shelf:b.box(x-shelf/2,x+shelf/2,y-.55,y,z-.1,z,'nt_white','n')
    else:b.box(x-.4,x+.4,y-.42,0 if -.2<y<0 else y,z-.05,z,'pipe','n')   # the bracket reaches the wall
    b.box(x-w/2,x+w/2,y-.42,y-.1,z,z+.58,'acbox','n' if lv<2 else '')
    b.face([(x-.12+.23*math.cos(t*math.pi/4),y-.424,z+.3+.23*math.sin(t*math.pi/4)) for t in range(8)],'grille')
def pipe(b,x,z0,z1,lv,m='nt_white',y=0):
    if lv>0:b.box(x-.055,x+.055,y-.13,y-.02,z0,z1,m,'nb')
def rail(b,x0,x1,y,z0,h=1.05,m='steel',lv=1,step=.14,bars=True):
    if lv<0:return
    b.box(x0,x1,y-.03,y+.03,z0+h-.05,z0+h,m)
    b.box(x0,x1,y-.02,y+.02,z0+.08,z0+.12,m)
    n=max(1,int((x1-x0)/(step if lv>1 and bars else 1.2)))
    for i in range(n+1):
        x=x0+(x1-x0)*i/n;r=.012 if i%8 and lv>1 and bars else .025;b.box(x-r,x+r,y-r,y+r,z0,z0+h-.05,m,'bt')
def vtext(b,st,xc,y,ztop,h,m='nt_sign',dep=.08,gap=1.25,font='/System/Library/Fonts/Supplemental/Songti.ttc'):
    for i,c in enumerate(st):text(b,c,xc,y,ztop-h*gap*i-h,h,m,font,dep)
def solarrows(b,x0,x1,y0,y1,z,lv,pitch=2.6,ax='x',m='solar'):
    """rows of tilted collectors, rows run along x, facing -y"""
    n=max(1,int((y1-y0)/pitch))
    for i in range(n):
        y=y0+(y1-y0)*(i+.15)/n;b.face([(x0,y,z+.35),(x1,y,z+.35),(x1,y+1.3,z+1.35),(x0,y+1.3,z+1.35)],m)
        b.face([(x1,y+.02,z+.33),(x0,y+.02,z+.33),(x0,y+1.32,z+1.33),(x1,y+1.32,z+1.33)],'steel')   # back, 2 cm behind the glass: build() drops a face that coincides with another
        if lv>0:
            k=int((x1-x0)/2)
            for j in range(k+1):x=x0+(x1-x0)*j/max(1,k);b.box(x-.03,x+.03,y+1.25,y+1.3,z,z+1.34,'steel','bt')
def plant(s,q,z,n=8,big=False):
    if s.lv<0:return
    s.clutter(q,z,n)
# ------------------------------------------------------------------ 清华大学物理楼 (BIAD, 2023): photos phys_001/003/010/020, published 17.85 m, module 3.3 m
P0,P1,P2,P3,PT=4.2,8.2,12.2,17.0,17.85   # top of the lower beam, fin zones between the thin brick slabs, roof
FL=[(4.2,7.8,(0,1.1,2.2,4.4),-1.1),(8.2,11.85,(0,2.2,3.3,4.4),0),(12.2,17.0,(0,1.1,3.3,5.5),0)]
def fins(b,L,lv,x0=0,rows=(0,1,2),phase=0,skip=(),turn=None,step=None,gl='nt_glass'):
    """three storeys of brick fins in front of a glass wall 0.95 m back; skip: [(row,xa,xb)] left open for the glass box"""
    BR='nt_orange';d=.95
    for r in rows:
        za,zb,pt,sh=FL[r];sk=[(a,c) for k,a,c in skip if k==r]
        seg=[];x=x0
        for a,c in sorted(sk):seg.append((x,a));x=c
        seg.append((x,L))
        for a,c in seg:
            if c-a<.3:continue
            Q(b,a,c,za,zb,gl,d)
            if lv>=0:
                n=max(1,round((c-a)/1.1))
                for i in range(n+1):
                    x=a+(c-a)*i/n
                    if lv>0:b.box(x-.03,x+.03,d-.08,d,za,zb,'nt_black','nbt')
                    else:Q(b,x-.03,x+.03,za,zb,'nt_black',d-.02)
                if lv>0:
                    b.box(a,c,d-.08,d,za,za+.12,'nt_black','nbwe');b.box(a,c,d-.08,d,zb-.12,zb,'nt_black','nbwe')
                    for i in range(1,n,3):   # narrow opening sash with its own dark frame
                        x=a+(c-a)*i/n;b.box(x+.03,x+.73,d-.12,d-.08,za+.15,za+(zb-za)*.42,'nt_black','n');Q(b,x+.1,x+.66,za+.22,za+(zb-za)*.42-.07,gl,d-.125)
                        rail(b,x-.9,x+.0,d-.2,za,.95,'nt_black',lv,.12) if lv>1 else 0
        X=[]
        if step:
            n=round((L-x0)/step);X=[(x0+.22+(L-x0-.44)*i/n,(turn or 0)*i/n) for i in range(n+1)]
        else:
            k=-1
            while k*6.6+phase<L:
                X+=[(k*6.6+phase+sh+p,0) for p in pt];k+=1
            X=[(x,0) for x,_ in X if x0+.6<x<L-.6]+[(x0+.225,0),(L-.225,0)]
        for x,t in X:
            if any(a-.1<x<c+.1 for a,c in sk):continue
            if t:
                with b.at(x,.42,0,t):b.box(-.2,.2,-.42,.42,za,zb,BR,'bt')
            else:b.box(x-.225,x+.225,0,d-.1,za,zb,BR,'btn')
def beams(b,L,lv,x0=0,rows=(0,1,2,3),skip=()):
    """brick horizontals: 1.4 m lower beam, two thin slabs, top beam with a dark coping"""
    H=[(2.8,4.2),(7.8,8.2),(11.85,12.2),(17.0,17.65)]
    for r in rows:
        x=x0
        for a,c in sorted([(a,c) for k,a,c in skip if k==r])+[(L,L)]:
            if a-x>.05:b.box(x,a,0,.95,*H[r],'nt_orange','n')
            x=c
def perf(b,x0,x1,z0,z1,lv,y=0):
    """field of half-brick openings in chequer order"""
    if lv<1:
        if lv==0:
            for i in range(int((x1-x0)/.5)):Q(b,x0+i*.5,x0+i*.5+.13,z0,z1,'nt_brown',y-.015)
        return
    n=int((x1-x0)/.29);m=int((z1-z0)/.19)
    for j in range(m):
        for i in range(n):
            x=x0+(i+.5*(j%2))*.29;z=z0+j*.19;Q(b,x,x+.14,z,z+.10,'grille',y-.008)
def physics(s):
    b,lv,rng=s.b,s.lv,s.rng;BR='nt_orange';XW,XE,YS,YN=-79.2,5.3,-20.3,27.0;ex0,ex1=36.2,51.5;ly=-12.6
    # ---- west box, south front
    with b.at(XW,YS,0,0):
        L=XE-XW;g0,g1=26.6,55.4;w1=60.0                      # glass box, solid wall right of it
        sk=[(0,g0-.0,w1),(1,g0,g0)]
        fins(b,L,lv,0,(1,2),36.9-6.6*5);fins(b,L,lv,0,(0,),36.9-6.6*5,[(0,g0,w1)])
        beams(b,L,lv,0,(1,2,3));beams(b,L,lv,0,(0,),[(0,g0,w1)])
        # glass box on the 1st floor
        Q(b,g0,g1,2.8,7.5,'nt_glass2',0);n=26
        b.box(g0,g1,0,.95,7.5,7.8,'nt_black','nt')
        for i in range(n+1):
            x=g0+(g1-g0)*i/n;b.box(x-.03,x+.03,-.06,0,2.8,7.5,'nt_black','nbt') if lv>=0 else 0
        for z in(2.84,4.2,7.42):b.box(g0,g1,-.07,0,z-.04,z+.04,'nt_black','n') if lv>=0 else 0
        if lv>=0:
            Q(b,g0,g1,2.85,4.15,'nt_black',-.012)
            for i in range(3,n,3):b.box(g0+(g1-g0)*i/n,g0+(g1-g0)*(i+1)/n,-.075,-.0,6.1,6.18,'nt_black','nb')
        b.face([(g1,-.0,2.8),(g1,.95,2.8),(g1,.95,7.5),(g1,0,7.5)],'nt_black');b.face([(g0,.95,2.8),(g0,0,2.8),(g0,0,7.5),(g0,.95,7.5)],'nt_black')
        # solid brick right of it with perforated field and splayed soffit
        Q(b,g1,w1,2.8,7.8,BR);perf(b,g1+1.2,g1+3.3,4.3,7.6,lv)
        gl,gr=29.0,48.9
        b.face([(gr,0,0),(w1,0,0),(w1,0,2.8),(gr+.001,0,2.8)],BR)
        b.face([(gr,2.6,0),(gr,0,0),(gr,0,2.8),(gr,2.6,2.8)],BR)
        # lobby glass and soffit
        yl=2.6;curtain(b,gl,gr,0,2.8,18,1,yl,'nt_glass','nt_black',.07,.1,lv=lv)
        b.face([(0,0,2.8),(0,3.2,2.8),(L,3.2,2.8),(L,0,2.8)],BR)
        if lv>0:
            for i in range(4):x=gl+9.4+i*1.1;b.box(x-.03,x+.03,yl-.16,yl-.1,.9,1.7,'steel')
        b.box(26.6,gl,0,.12,0,2.8,'nt_orangered','nw');b.face([(gl,.12,0),(gl,yl,0),(gl,yl,2.8),(gl,.12,2.8)],'nt_orangered');b.face([(gl,.12,0),(gl,.12,2.8),(gl,yl,2.8),(gl,yl,0)][::1] if 0 else [(26.6,yl,0),(26.6,0,0),(26.6,0,2.8),(26.6,yl,2.8)],BR)
        # recessed ground floor left and right
        for a,c in((2.8,26.6),(w1,L-1.2)):
            curtain(b,a,c,0,2.8,round((c-a)/1.3),1,1.6,'nt_glass','nt_black',.06,.08,lv=lv)
            if lv>0:
                for i in range(int((c-a)/6)+1):x=a+.4+i*6;b.box(x-.3,x+.3,1.1,1.6,0,2.8,'nt_grey','bnt')
        Q(b,0,2.8,0,2.8,'nt_black',2.6);b.face([(.02,0,0),(.02,2.6,0),(.02,2.6,2.8),(.02,0,2.8)],'nt_black');b.face([(2.8,2.6,0),(2.8,1.6,0),(2.8,1.6,2.8),(2.8,2.6,2.8)],'nt_black');b.face([(w1,0,0),(w1,1.6,0),(w1,1.6,2.8),(w1,0,2.8)],BR)
        b.box(L-1.2,L,1.6,2.4,0,2.8,'nt_black','nbt')
    # ---- west front (inferred: brick with grouped narrow openings, phys_014 axonometry)
    def slit(L,n,k):return [(x,.55,.75,2.6,sty(WD,cols=1,rows=2,gl='nt_glass')) for i in range(n) for x in(3.4+i*(L-6.8)/(n-1)-.65,3.4+i*(L-6.8)/(n-1)+.65)]
    ST=[4.2,4.0,4.0,5.45]
    def wall_(p,q,n,skipk=()):
        with edge(b,p,q):
            L=math.dist(p,q);z=0
            for k,h in enumerate(ST):panel(b,0,L,z,z+h,BR,[(o[0],o[1]+z,*o[2:]) for o in slit(L,n,k)] if k not in skipk else [],lv,rng);z+=h
    wall_((XW,YN),(XW,YS),6);wall_((ex1,YN),(-53.6+38.6,YN),9);wall_((-53.6,YN),(XW,YN),4)
    # north terrace cut into the top floor with a free brick frame
    with b.at(-15.0,YN,0,180):
        L=38.6;z=0
        for k,h in enumerate(ST[:3]):panel(b,0,L,z,z+h,BR,[(o[0],o[1]+z,*o[2:]) for o in slit(L,6,k)],lv,rng);z+=h
        b.box(0,L,0,.9,16.9,17.65,BR,'');
        for i in range(6):x=.0+(L-.45)*i/5;b.box(x,x+.45,0,.9,12.2,16.9,BR,'bt')
        b.box(0,L,0,.25,12.2,13.0,BR,'')
    top(b,-53.6,-15,17.6,YN,12.2,'paving');b.face([(-15,17.6,12.2),(-53.6,17.6,12.2),(-53.6,17.6,17.65),(-15,17.6,17.65)],'nt_glass')   # faces the terrace, north
    if lv>=0:
        for i in range(24):x=-53.6+38.6*i/23;b.box(x-.03,x+.03,17.6,17.68,12.2,17.6,'nt_black','sbt')
    b.face([(-53.6,17.6,12.2),(-53.6,YN,12.2),(-53.6,YN,17.65),(-53.6,17.6,17.65)],BR);b.face([(-15,YN,12.2),(-15,17.6,12.2),(-15,17.6,17.65),(-15,YN,17.65)],BR)
    # ---- east front: fins that turn a little more one after the other (phys_001), stair block at the north end
    with b.at(ex1,-19.7,0,90):
        L=33.5;fins(b,L,lv,0,step=1.62,turn=52);beams(b,L,lv)
        b.face([(L,1.0,0),(L,0,0),(L,0,2.8),(L,1.0,2.8)],BR);curtain(b,1.0,L,0,2.8,26,1,1.0,'nt_glass','nt_black',.06,.08,lv=lv);b.face([(0,0,2.8),(0,1.0,2.8),(L,1.0,2.8),(L,0,2.8)],BR)
        Q(b,L,46.7,0,17.65,BR,-.6);b.face([(L,0,0),(L,-.6,0),(L,-.6,17.65),(L,0,17.65)],BR);b.face([(46.7,-.6,0),(46.7,0,0),(46.7,0,17.65),(46.7,-.6,17.65)],BR);perf(b,L+2.2,46.2,5,16.6,lv,-.6);b.face([(L,-.6,17.65),(46.7,-.6,17.65),(46.7,0,17.65),(L,0,17.65)],BR)
        b.box(L+.4,L+1.3,-.64,-.6,1.2,2.3,'nt_black','n')
    # east box: south front, west side (solid, perforated), splayed wall on the ground
    with b.at(ex0,-19.7,0,0):
        L=ex1-ex0;fins(b,L,lv,0,phase=1.6);beams(b,L,lv)
        curtain(b,5.6,L-1.0,0,2.8,8,1,1.0,'nt_glass','nt_black',.06,.08,lv=lv);Q(b,0,5.6,0,2.8,BR,0);b.face([(5.6,0,0),(5.6,1.0,0),(5.6,1.0,2.8),(5.6,0,2.8)],BR);b.face([(5.6,0,2.8),(5.6,1.0,2.8),(L,1.0,2.8),(L,0,2.8)],BR)
    def slab_side(p,q,pf,slot):
        with edge(b,p,q):
            L=math.dist(p,q);Q(b,0,L,0,17.65,BR)
            for z in(4.6,8.5,12.6):perf(b,pf[0],pf[1],z,z+2.8,lv)
            if slot is not None:
                for z0,z1 in((4.3,7.7),(8.3,11.8),(12.4,16.9)):Q(b,slot,slot+.5,z0,z1,'nt_black',-.012)
    b.face([(XE-.03,YS+1.6,0),(XE-.03,YS,0),(XE-.03,YS,2.8),(XE-.03,YS+1.6,2.8)],BR)   # inner side of the corner over the recessed ground floor
    slab_side((ex0,ly),(ex0,-19.7),(1.0,5.0),6.0);slab_side((XE,YS),(XE,ly),(2.4,7.2),1.0)
    # ---- glazed link: open ground floor, dark glass 2.8-16.95 m
    for y,r,c in((ly,0,1),(-3.6,180,0)):
        with b.at(XE if r==0 else ex0,y,0,r):
            L=ex0-XE;Q(b,0,L,2.8,16.95,'nt_glass',0)
            if lv>=0:
                for i in range(20):x=L*i/19;b.box(x-.035,x+.035,-.1,0,2.8,16.95,'nt_black','nbt') if lv>0 else Q(b,x-.04,x+.04,2.8,16.95,'nt_black',-.02)
                for k in range(9):z=2.8+14.15*k/8;b.box(0,L,-.07,0,z-.03,z+.03,'nt_black','nwe') if lv>0 else Q(b,0,L,z-.03,z+.03,'nt_black',-.021)
    b.face([(XE,ly,2.8),(XE,-3.6,2.8),(ex0,-3.6,2.8),(ex0,ly,2.8)],'nt_pale');top(b,XE,ex0,ly,-3.6,16.95,BR)
    for p,q in(((ex0,-3.6),(ex0,ly)),((XE,ly),(XE,-3.6))):       # end walls of the open ground floor
        with edge(b,p,q):Q(b,0,math.dist(p,q),0,2.8,BR)
    b.box(XE,XE+16,ly+1.4,-4.4,0,2.8,'nt_glass','b');b.box(XE+16,XE+22,ly+1.4,-4.4,0,2.8,BR,'b')
    if lv>0:
        for i in range(13):x=XE+16*i/12;b.box(x-.035,x+.035,ly+1.33,ly+1.4,0,2.8,'nt_black','nbt')
    # ---- inner court (phys_020): north side brick grid over an arcade, glass at the two ends
    with b.at(XE,7.0,0,0):            # faces the court, south
        L=ex0-XE;fins(b,L,lv,0,phase=2);beams(b,L,lv);Q(b,0,L,0,2.8,'nt_glass',3.0);b.face([(0,0,2.8),(0,3,2.8),(L,3,2.8),(L,0,2.8)],BR)
        for i in range(10):x=(L-.9)*i/9;b.box(x,x+.9,0,.95,0,2.8,BR,'bt')
    for x,r in((XE,90),(ex0,-90)):
        with b.at(x,-3.6 if r==90 else 7.0,0,r):curtain(b,0,10.6,0,17.65,7,9,0,'nt_glass','nt_black',.07,.1,lv=lv)
    # ---- roofs, parapet coping, skylight, plant
    q1=[(XW,YS),(XE,YS),(XE,7.0),(ex0,7.0),(ex0,-19.7),(ex1,-19.7),(ex1,YN),(-15,YN),(-15,17.6),(-53.6,17.6),(-53.6,YN),(XW,YN)]
    b.fill([(x,y,17.05) for x,y in q1],'roof_pale');b.sweep(q1,[(0,17.65),(.05,17.65),(.05,17.85),(-.3,17.85),(-.3,17.05)],'nt_black',True)
    x0,x1,y0,y1=-54,-24,-9.5,8.5;b.box(x0,x1,y0,y1,17.05,18.0,'alu_grey','bt');n=9     # saw-tooth atrium rooflight
    for i in range(n):
        a,c=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;b.face([(a,y0,18),(c,y0,18.75),(c,y1,18.75),(a,y1,18)],'nt_atrium');b.face([(c,y0,18),(c,y1,18),(c,y1,18.75),(c,y0,18.75)],'alu_grey')
        b.face([(a,y0,18),(c,y0,18),(c,y0,18.75)],'alu_grey');b.face([(c,y1,18),(a,y1,18),(c,y1,18.75)],'alu_grey')
    if lv>=0:
        rg=random.Random(4)
        for (a,c,d,e,k) in((-77,-57,-18,24,30),(-20,3,-16,24,26),(6,34,10,25,24),(38,50,-15,24,18),(-52,-24,-17,-11,10),(-52,-18,10,16,8)):
            for _ in range(k if lv>0 else k//3):
                x,y=rg.uniform(a,c),rg.uniform(d,e);t=rg.random();x=max(x,-11) if y>16 and x>-54 else x      # not above the terrace
                if t<.35:s.ac(min(x,c-3),y,17.05,rg.randint(1,3))
                elif t<.6:w,g=rg.uniform(1,3),rg.uniform(.8,2);b.box(x-w/2,x+w/2,y-g/2,y+g/2,17.05,17.05+rg.uniform(.8,1.8),'nt_shed','b')
                elif t<.85:w=rg.uniform(3,7);b.box(max(a,x-w/2),min(c,x+w/2),y-.3,y+.3,17.45,18.0,'steel','');[b.box(x+q*w*.3-.08,x+q*w*.3+.08,y-.25,y+.25,17.05,17.46,'steel','bt') for q in(-1,1)]
                else:b.cyl(.25,17.05,18.6,'steel',x,y,8)
SPEC={20823205:physics}
#==2==
# ------------------------------------------------------------------ 西北小区 1-16 (R2; photo 清華大學西北小區 = no 15 from the south-west)
def porch(b,x,lv,m='nt_grey',door='nt_door',w=2.9,h=2.9,d=1.1):
    """stair entrance: concrete frame, recessed steel door, two steps"""
    b.box(x-w/2,x-w/2+.45,-d,0,0,h,m,'nb');b.box(x+w/2-.45,x+w/2,-d,0,0,h,m,'nb');b.box(x-w/2,x+w/2,-d,0,h-.5,h,m,'nwe' if 0 else 'n')
    Q(b,x-w/2+.45,x+w/2-.45,0,h-.5,'nt_black',-.04)
    if lv>=0:b.box(x-.65,x+.65,-.12,-.04,.3,2.35,door,'nb');b.box(x-w/2+.45,x+w/2-.45,-d-.35,-.04,0,.15,'conc','nb');b.box(x-w/2+.45,x+w/2-.45,-d+.1,-.04,.15,.3,'conc','nb')
    if lv>0:Q(b,x-.4,x+.4,1.45,2.1,'glass',-.125)
def nwslab(num,roofm='roof_pale',stairbay=False):
    def f(s):
        b,lv,rng=s.b,s.lv,s.rng;q=ortho(s.fp);H=2.8;st=[H]*6;pl=.6;col=lambda k:'nt_beige' if k>3 else 'nt_brown'
        def lay(L):   # balcony stacks along a south front: (x0,x1,panes)
            n=max(1,round((L-5)/14.6));U=(L-5.0)/n;S=[]
            for i in range(n):x=1.7+i*U;S+=[(x,x+3.3,4),(x+4.7,x+11.3,8)]
            return S+[(L-5.0,L-1.7,4)]
        def ops(sd,k,L,p):
            O=[]
            if sd=='s' and L>14:
                S=lay(L);g=[(a[1]+c[0])/2 for a,c in zip(S,S[1:])]+[.85,L-.85];O=[(x,.95,.62,1.4,sty(W2,cols=1)) for x in g]
            elif sd=='n' and L>14:
                n=max(1,round(L/14.6));U=L/n
                for i in range(n):
                    c=U*(i+.5);O+=[(c+d,.95,w,1.4,W2) for d,w in((-5.6,1.5),(-3.2,1.1),(3.2,1.1),(5.6,1.5)) if .4<c+d-w/2 and c+d+w/2<L-.4]
                    if k:O.append((c,.05,1.0,1.05,W2))
            elif sd in 'sn':O=[(x,.95,1.5,1.4,W2) for x in rowc(L,3.6)] if L>4 else []
            elif L>13:O=[(x,.95,1.4,1.4,W2) for x in rowc(L,3.5)]
            elif L<11 and k and lv>=0 and sd=='e' and num%2:O=[(L/2,.95,.9,1.3,W2)]
            return O
        z=skin(s,q,0,st,lambda sd,k:col(k),ops,pl)
        for p,r,L in edges(q):
            sd=side(p,r)
            with edge(b,p,r):
                if sd=='s' and L>14:
                    S=lay(L)
                    for a,c,n in S:
                        d=1.25;zz=pl
                        for k in range(6):
                            m='nt_beige' if k==5 else 'nt_brown';z0=zz-.12 if k else 0;zt=zz+H
                            bay3(b,a,c,d,z0,zz+2.68,m,lv,rng,(zz+.95,zz+2.62),W2,n,'bt',1)
                            if k==5:b.box(a-.05,c+.05,-d-.12,0,zz+2.68,zz+H+.02,'nt_white','n')
                            if lv>0 and rng.random()<.75:acu(b,rng.choice((a+.5,c-.5)) if n>4 else a+.5,zz+.25,lv,-d)
                            zz=zt
                    if lv>0:   # white louvred racks for condensers in the gaps
                        for a,c in list(zip(S,S[1:]))+[((0,0,0),S[0])]:
                            w0,w1=a[1]-.05,c[0]+.05
                            for k in range(1,6):
                                zz=pl+k*H-.35
                                for j in range(5 if lv>1 else 3):b.box(w0,w1,-.75,-.70,zz+j*(.16 if lv>1 else .3),zz+j*(.16 if lv>1 else .3)+.05,'nt_white','nwe')
                                if k%2:acu(b,(w0+w1)/2,zz+.05,lv,-.1)
                if sd=='n' and L>14:
                    n=max(1,round(L/14.6));U=L/n
                    for i in range(n):
                        c=U*(i+.5);porch(b,c,lv,'nt_beige','nt_door',2.6,2.75,1.0)
                        if stairbay and lv>=0:b.box(c-1.5,c-1.3,-.5,0,2.8,z,'nt_beige','nb');b.box(c+1.3,c+1.5,-.5,0,2.8,z,'nt_beige','nb')
                        if lv>0:
                            for d in(-5.6,5.6):
                                for k in range(6):
                                    if rng.random()<.45:acu(b,c+d+1.05,pl+k*H+.3,lv)
                if sd!='n' and lv>0 and L>5:pipe(b,L-.35,.4,z-.2,lv,'nt_pale')
                if sd=='w' and 8<L<18 and lv>=0:  # blue number plate high on the end wall
                    y=5.6;b.box(L-2.2,L-.7,-.05,0,y,y+.8,'blue','n')
                    if lv>0:text(b,str(num),L-1.0,-.05,y+.15,.5,'nt_sign','/System/Library/Fonts/Helvetica.ttc',.03);text(b,'清华大学',L-1.7,-.05,y+.42,.2,'nt_sign',dep=.03);text(b,'西北小区',L-1.7,-.05,y+.12,.2,'nt_sign',dep=.03)
        b.fill([(x,y,z+.05) for x,y in q],roofm)
        b.sweep(q,[(0,z),(.5,z),(.5,z+.2),(.42,z+.2),(-.25,z+1.35),(-.5,z+1.35),(-.5,z)][:7],'nt_white',True) if lv<0 else None
        if lv>=0:b.sweep(q,[(0,z),(.5,z),(.5,z+.2),(.42,z+.2)],'nt_white',True);b.sweep(q,[(.42,z+.2),(-.25,z+1.35)],'nt_mansard',True);b.sweep(q,[(-.25,z+1.35),(-.5,z+1.35),(-.5,z)],'nt_pale',True)
        else:b.sweep(q,[(.43,z+.21),(-.22,z+1.37)],'nt_mansard',True)
        if lv>1:   # ribs of the tile skirt
            for p,r,L in edges(q):
                with edge(b,p,r):
                    for i in range(int(L/.45)):x=.3+i*.45;b.face([(x,-.45,z+.2),(x+.09,-.45,z+.2),(x+.09,.22,z+1.36),(x,.22,z+1.36)],'greytrim')
        if lv>=0:
            for p,r,L in edges(q):
                if side(p,r)!='n' or L<14:continue
                n=max(1,round(L/14.6))
                with edge(b,p,r):
                    for i in range(n):x=L*(i+.5)/n;b.box(x-.4,x+.4,3.5,4.3,z,z+.9,'nt_pale','b');b.box(x+2.3,x+2.6,3.6,3.9,z,z+1.3,'nt_grey','b');b.box(x-3.6,x-3.3,3.6,3.9,z,z+1.3,'nt_grey','b')
    return f
def nwpoint(num):
    """little point houses 西北5, 8, 11 (no photo: same finish, inferred)"""
    def f(s):
        q=ortho(s.fp,1.3);b,lv=s.b,s.lv;st=[2.8]*6
        z=skin(s,q,0,st,lambda sd,k:'nt_beige' if k>3 else 'nt_brown',lambda sd,k,L,p:[(x,.95,1.5 if sd!='n' else 1.1,1.4,W2) for x in rowc(L,3.4,.6)] if L>4 else [],.6)
        b.fill([(x,y,z+.05) for x,y in q],'roof_pale');b.sweep(q,[(0,z),(.45,z),(.45,z+.2),(.38,z+.2)],'nt_white',True);b.sweep(q,[(.38,z+.2),(-.25,z+1.2)],'nt_mansard',True);b.sweep(q,[(-.25,z+1.2),(-.45,z+1.2),(-.45,z)],'nt_pale',True)
        e=max((e for e in edges(q) if side(*e[:2])=='s'),key=lambda e:e[2])
        with edge(b,e[0],e[1]):
            for x in(2.4,e[2]-2.4):
                for k in range(6):bay3(b,x-1.6,x+1.6,1.2,(.6+2.8*k-.12) if k else 0,.6+2.8*k+2.68,'nt_beige' if k==5 else 'nt_brown',lv,s.rng,(1.55+2.8*k,3.22+2.8*k),W2,4)
        e=max((e for e in edges(q) if side(*e[:2])=='n'),key=lambda e:e[2])
        with edge(b,e[0],e[1]):porch(b,e[2]/2,lv,'nt_beige','nt_door',2.6,2.75,1.0)
    return f
# ------------------------------------------------------------------ 19-23宿舍 (R1): raw concrete panels, photo 清華大學青年公寓21宿舍 = north side and west face of the arm
def panelhouse(s):
    b,lv,rng=s.b,s.lv,s.rng;q=ortho(s.fp,1.3);H=2.9;st=[H]*6;pl=.9;M='nt_panel';zt=pl+6*H
    WB=sty(W2,fr='bronze',sm='nt_panel',rows=1);WW=sty(W2,sm='nt_panel',rows=1);pick=lambda:WB if rng.random()<.42 else WW
    stair=lambda L:[L*(i+.5)/n for n in [max(1,round(L/9.3))] for i in range(n)]
    Cx=(min(p[0] for p in q)+max(p[0] for p in q))/2
    def isstair(sd,L,p):return (sd=='n' and L>14) or (sd=='w' and 10<L<17 and p[0]>Cx)
    def ops(sd,k,L,p):
        O=[]
        if isstair(sd,L,p):
            for c in stair(L):
                U=L/len(stair(L))
                O+=[(c-2.35,.95,.72,1.45,pick()),(c-3.75,.95,1.5,1.45,pick()),(c+2.35,.95,.72,1.45,pick()),(c+3.65,.95,1.0,1.45,pick())]
                if k:O.append((c,-.0+.1,.95,.85,WW))
        elif sd=='s' and L>14:
            for c in stair(L):O+=[(c-3.3,.95,1.5,1.45,pick()),(c,.95,.7,1.45,pick()),(c+1.0,.1,.0,.0,WW)][:2]
        elif L>5:O=[(x,.95,1.5,1.45,pick()) for x in rowc(L,4.2,1.2)]
        return O
    skin(s,q,0,st,M,ops,pl,'nt_panel')
    for p,r,L in edges(q):
        sd=side(p,r)
        with edge(b,p,r):
            if lv>0:   # panel joints
                for k in range(0,7):b.box(.02,L-.02,-.012,0,pl+k*H-.02,pl+k*H+.02,'nt_joint','nwe')
                n=max(1,round(L/3.1))
                sc=stair(L) if isstair(sd,L,p) else []
                for i in range(1,n):
                    if all(abs(L*i/n-c)>1.8 for c in sc):Q(b,L*i/n-.018,L*i/n+.018,pl,zt,'nt_joint',-.011)
            if isstair(sd,L,p):
                for c in stair(L):
                    w=1.5
                    if lv>=0:   # raised stair field: two ribs and the blind arch
                        for e in(-1,1):b.box(c+e*w-.16,c+e*w+.16,-.16,0,2.9,zt-.45,M,'n')
                        O=[(c-w+.16,zt-2.0),(c+w-.16,zt-2.0)];A=[(c+(w-.16)*math.cos(t*math.pi/10),zt-2.0+(w-.16)*math.sin(t*math.pi/10)) for t in range(11)]
                        b.fill([(x,-.16,z) for x,z in [(c+w-.16,zt-2.0),(c+w-.16,zt-.45),(c-w+.16,zt-.45)]+A[::-1][0:]],M)
                        for a,d in zip(A,A[1:]):b.face([(d[0],0,d[1]),(a[0],0,a[1]),(a[0],-.16,a[1]),(d[0],-.16,d[1])],M)
                        b.face([(c-w+.16,-.16,zt-.45),(c+w-.16,-.16,zt-.45),(c+w-.16,0,zt-.45),(c-w+.16,0,zt-.45)],M)
                    porch(b,c,lv,M,'nt_door',3.3,3.15,.9);pipe(b,c-2.95,.2,zt+.4,lv,'pipe');pipe(b,c+4.4,.2,zt+.4,lv,'pipe') if c+4.5<L else 0
                    if lv>0:
                        for k in range(6):
                            z=pl+k*H
                            if rng.random()<.4:acu(b,c+3.65,z+.25,lv)
                            if rng.random()<.35:acu(b,c-3.75,z+.25,lv)
                            if (k==0 or rng.random()<.12):   # window cages
                                for x,ww in((c-3.75,1.5),(c+3.65,1.0)):
                                    d=.12 if k==0 else .5
                                    for j in range(int(ww/.13)+1):xx=x-ww/2+j*.13;b.box(xx-.008,xx+.008,-d-.016,-d,z+.9,z+2.45,'steel','bt')
                                    for j in range(3):
                                        b.box(x-ww/2,x+ww/2,-d-.02,-d+.0,z+.92+j*.72,z+.95+j*.72,'steel','')
                                        if j!=1:[b.box(q-.012,q+.012,-d,0,z+.92+j*.72,z+.945+j*.72,'steel','sn') for q in(x-ww/2+.012,x+ww/2-.012)]   # arms to the wall
            if sd=='s' and L>14:    # south: enclosed balconies between recesses (site plan and satellite; look inferred)
                for c in stair(L):
                    a,e=c+.85,c+4.15
                    if e>L-.2:e=L-.2
                    for k in range(6):
                        z=pl+k*H;bay3(b,a,e,1.2,z-.15 if k else 0,z+2.75,M,lv,rng,(z+1.0,z+2.6),pick(),4)
                        if lv>0 and rng.random()<.6:acu(b,a+.6,z+.2,lv,-1.2)
                    a=c-1.6;b.box(a-.0,a+.15,-1.2,0,pl,zt,M,'nb') if lv>=0 else 0
    flat(s,q,zt,'roof_pale',1.15,'nt_panel',M,.22,.03,.12)
    if lv>=0:
        for p,r,L in edges(q):
            if isstair(side(p,r),L,p):
                with edge(b,p,r):
                    for c in stair(L):b.box(c-1.2,c+1.2,3.2,5.8,zt,zt+1.9,M,'b');b.box(c+2.6,c+3.2,4,4.6,zt,zt+1.3,'nt_grey','b');b.box(c-3.2,c-2.6,4,4.6,zt,zt+1.3,'nt_grey','b')
# ------------------------------------------------------------------ 荷清苑 1-14号楼 (R8): photo 清華大學荷清苑小區, seven storeys counted
def heqing(s,low=None,ends='',cut=None):
    b,lv,rng=s.b,s.lv,s.rng;q=ortho(s.fp,1.6);H=2.8;N=7;st=[H]*N;pl=.75;zt=pl+N*H;G='nt_grey'
    if low:
        lo=low;q=cut
    WB=sty(W2,w=1.5,h=1.7)
    def lay(L):n=max(1,round((L-1)/13.0));U=(L-1.0)/n;return [(.5+U*i+3.2,.5+U*i+3.2+6.4) for i in range(n)],U
    def ops(sd,k,L,p):
        O=[]
        if sd=='s' and L>12:
            S,U=lay(L)
            for a,c in S:O+=[(a-1.65,.65,1.5,1.75,WS),(c+1.65,.65,1.5,1.75,WS)]
        elif sd=='n' and L>12:
            S,U=lay(L)
            for a,c in S:
                m=(a+c)/2;O+=[(m+d,.8,w,1.5,W2) for d,w in((-4.7,1.5),(-2.6,.9),(2.6,.9),(4.7,1.5))]
                if k:O.append((m,.1,1.2,1.0,W2))
        elif sd in'ew' and L>9:O=[(L/2,.8,1.2,1.5,W2)]
        elif L>4 and sd in 'sn':O=[(L/2,.8,1.8,1.5,W2)]
        return O
    skin(s,q,0,st,lambda sd,k:G if k==N-1 or sd in 'ew' else 'nt_ochre',ops,pl)
    for p,r,L in edges(q):
        sd=side(p,r)
        with edge(b,p,r):
            if sd=='s' and L>12:
                S,U=lay(L)
                for a,c in S:
                    d=1.35
                    for k in range(N):
                        z=pl+k*H
                        # grey bands, long glazing with a lower row of small lights in the middle
                        b.box(a,c,-d,0,z-.35 if k else 0,z+.3,G,'n');b.box(a,a+.9,-d,0,z+.3,z+.72,G,'nbt');b.box(c-.9,c,-d,0,z+.3,z+.72,G,'nbt')
                        if lv>=0:
                            b.box(a+.9,c-.9,-d+.04,0,z+.3,z+.72,'glass','nbtwe') if lv<1 else None
                            m=(a+c)/2;pane(b,a,m-.06,z+.72,z+2.45,-d,sty(W2,cols=4,rows=1,curt=.15),lv,rng);pane(b,m+.06,c,z+.72,z+2.45,-d,sty(W2,cols=4,rows=1,curt=.15),lv,rng);b.box(m-.06,m+.06,-d,0,z+.72,z+2.45,'nt_white','nbtwe')
                            if lv>0:pane(b,a+.9,m-.06,z+.3,z+.72,-d,sty(W2,cols=3,rows=1,curt=0),lv,rng);pane(b,m+.06,c-.9,z+.3,z+.72,-d,sty(W2,cols=3,rows=1,curt=0),lv,rng);b.box(m-.06,m+.06,-d,0,z+.3,z+.72,'nt_white','nbtwe')
                            for x,rr,u in((a,-90,(0,d)),(c,90,(-d,0))):
                                with b.at(x,0,0,rr):pane(b,u[0],u[1],z+.72,z+2.45,0,sty(W2,cols=1,rows=1,curt=0),lv,rng)
                        else:
                            Q(b,a,c,z+.3,z+2.45,'glass_b',-d+.01)
                            with b.at(a,0,0,-90):Q(b,0,d,z+.72,z+2.45,'glass')
                            with b.at(c,0,0,90):Q(b,-d,0,z+.72,z+2.45,'glass')
                    b.box(a-.04,c+.04,-d-.04,0,zt-.35,zt+.55,G,'n')
                    for x in(a-1.65,c+1.65):      # condenser ledges with dark mesh rails
                        for k in range(N):
                            z=pl+k*H+.12;x0,x1=(x-1.0,a) if x<a else (c,x+1.0)
                            if lv>=0:
                                b.box(x0,x1,-.8,0,z-.18,z,'nt_pale','n');b.box(x0,x1,-.8,-.76,z,z+.5,'nt_mesh','b')
                                e=x0 if x<a else x1-.04;b.box(e,e+.04,-.76,0,z,z+.5,'nt_mesh','bn')
                                if lv>0 and rng.random()<.6:acu(b,(x0+x1)/2,z+.02,lv,-.1)
                            elif k%2:Q(b,x0,x1,z-.18,z+.45,'nt_grey',-.8)
                    pipe(b,a-.25,.5,zt,lv,'nt_pale');pipe(b,c+.25,.5,zt,lv,'nt_pale')
            if sd=='n' and L>12:
                S,U=lay(L)
                for a,c in S:
                    m=(a+c)/2;porch(b,m,lv,G,'nt_door',3.0,2.9,1.4)
                    if lv>0:
                        for k in range(N):
                            for d in(-4.7,4.7):
                                if rng.random()<.45:acu(b,m+d+1.1,pl+k*H+.3,lv)
    flat(s,q,zt,'roof_mid',.65,'nt_pale',G,.22,.04,.12)
    for p,r,L in edges(q):    # stair heads, attic boxes and terraces along the north side (sat)
        if side(p,r)!='n' or L<12:continue
        S,U=lay(L)
        with edge(b,p,r):
            for a,c in S:
                m=(a+c)/2;D=5.4
                for x0,x1,h,mm in((m-5.9,m+5.9,2.8,'nt_pale'),) if lv<0 else ((m-1.4,m+1.4,3.4,G),(m-5.9,m-1.9,2.7,'nt_pale'),(m+1.9,m+5.9,2.7,'nt_pale')):
                    x0=max(.3,x0);x1=min(L-.3,x1);y0=.3 if h>3 else .9;b.box(x0,x1,y0,y0+D,zt,zt+h,mm,'bt');top(b,x0-.0,x1+.0,y0,y0+D,zt+h,'roof_pale' if h>3 else 'nt_shed')
                    if lv>=0 and h<3:
                        with b.at(x1,y0+D,0,180):Q(b,.4,x1-x0-.4,zt+.3,zt+2.3,'glass_b',-.03);b.box(.4,x1-x0-.4,-.06,-.03,zt+1.3,zt+1.36,'nt_white','n') if lv>0 else 0
                if lv>0:b.box(m-.6,m+.6,7.4,8.4,zt,zt+1.0,G,'b')
    if low:
        z=skin(s,lo,0,[3.6,3.4],G,lambda sd,k,L,p:[(x,.9,2.0,1.8,W2) for x in rowc(L,3.6)] if L>6 else [],.4);flat(s,lo,z,'roof_dark',.7,'nt_pale',G);plant(s,lo,z,6)
def heq8(s):heqing(s,[(-19.0,-39.5),(-3.4,-39.5),(-3.4,6.2),(-19.0,6.2)],cut=[(-19.5,6.2),(42.2,6.2),(42.2,20.3),(-19.5,20.3)])
def heq1(s):
    q=s.fp;heqing(s,None) if 0 else None
    b=s.b;A=[(-55.1,-9.8),(23.5,-9.8),(23.5,3.2),(-55.1,3.2)];s.fp=A;heqing(s)
    with b.at(24.2,-4.0,0,9):s.fp=[(0,0),(27.2,0),(27.2,13.6),(0,13.6)];heqing(s)
SPEC.update({k:nwslab(n,'roof_dark' if n in(9,15,16) else 'roof_pale',n in(12,13,14)) for n,k in {1:298030531,2:298030530,3:298030524,4:298030523,6:298030533,7:298030522,9:298030539,10:298030521,12:298030540,13:298030528,14:298030520,15:298030529,16:298030519}.items()})
SPEC.update({1337326785:nwpoint(5),298030535:nwpoint(8),1337326786:nwpoint(11)})
SPEC.update({k:panelhouse for k in(226936439,226936504,226936505,226936506,453690543)})
SPEC.update({k:heqing for k in(451306292,451306300,451306293,451306294,451306308,451306291,451306307,451306295,451306297,451306296,451306302,451306298)});SPEC.update({451306309:heq8,451306299:heq1})
#==2=/
#==3==
import os as _os
TCF=next((f for f in(_os.path.expanduser('~/Library/Fonts/SongtiTC-Bold.ttf'),'/System/Library/Fonts/STHeiti Medium.ttc') if _os.path.exists(f)),'/Library/Fonts/Arial Unicode.ttf')   # traditional characters
# ------------------------------------------------------------------ 清华附中: glazed red tile brick, white bands, white frames (photos fz_*.jpg)
RB='nt_red';DB='nt_dred';WH='nt_white'
W3=sty(W2,w=1.75,h=2.2,cols=3,rows=2,curt=.12)
SL=sty(W2,cols=2,rows=1,gl='nt_slit',sm=None,rev=.18);SQ=sty(SL,cols=1)
def slits(x,z,w=1.95,q=.72,g=.42,h=.62,n=3,dz=.98,only=''):
    """the school's trademark: three rows of [small square | long slit | small square]"""
    O=[]
    for j in range(n):
        zz=z+j*dz
        if 'l' not in only:O.append((x-w/2-g-q/2,zz,q,h,SQ))
        O.append((x,zz,w,h,SL))
        if 'r' not in only:O.append((x+w/2+g+q/2,zz,q,h,SQ))
    return O
def school(s,q,n,h=3.6,pl=.45,bay=3.5,S=W3,ph=1.0,z0=0,band=True,roof_='roof_dark',ops=None,hid=(),mat=RB,sill=.9,cop=.5,acp=.35,blank='',top_=0):
    """plain block in the school look: white band at every floor, white coping, window units with condensers"""
    b,lv,rng=s.b,s.lv,s.rng;st=[h]*n
    def o(sd,k,L,p):
        if ops:
            r=ops(sd,k,L,p)
            if r is not None:return r
        return [] if sd in blank or L<3.4 else [(x,sill,min(S['w'],(L-1.6)/max(1,round((L-1.6)/bay))-.5),min(S['h'],h-1.25),S) for x in rowc(L,bay)]
    z=skin(s,q,z0,st,mat,o,pl if z0==0 else 0,'nt_granite',hid)
    if band:bands(s,q,[z0+(pl if z0==0 else 0)+h*k-.38 for k in range(1,n)],WH,.36,.05)
    flat(s,q,z,roof_,ph,WH,mat,.25,.07,cop)
    if lv>0 and acp:
        for p,r,L in edges(q):
            if L<6 or side(p,r) in blank:continue
            t=math.atan2(r[1]-p[1],r[0]-p[0])
            with edge(b,p,r):
                X=rowc(L,bay)
                for i,x in enumerate(X):
                    if hid and any(inside(H[0],p[0]+math.cos(t)*x+math.sin(t)*.6,p[1]+math.sin(t)*x-math.cos(t)*.6) for H in hid):continue
                    for k in range(n):
                        if rng.random()<acp:acu(b,x+S['w']/2+.45 if (L/len(X))>S['w']+1.4 else x,z0+pl+k*h+.12,lv)
    return z
# ---- C 华远楼: photo fz_huayuan (south front, scaled by the 25 m centre block)
def huayuan(s):
    b,lv,rng=s.b,s.lv,s.rng;H=3.85;G='nt_granite';Y0=-7.7
    def bayfront(x0,n,bw,y,st,z0=.3,ph_=0):
        """pilasters with recessed windows between, white strip or condenser shelf under every window"""
        with b.at(x0,y,0,0):
            L=n*bw;zt=z0+len(st)*H;dp=.42
            for k in range(len(st)):
                z=z0+k*H;panel(b,0,L,z,z+H,RB,[(bw*(i+.5),z+.95,1.72,2.25,W3) for i in range(n)],lv,rng)
                for i in range(n):
                    x=bw*(i+.5)
                    if lv<0:
                        if k:Q(b,x-1.05,x+1.05,z-.25,z+.05,WH,-.04)
                        continue
                    if (i+ph_)%2==0 or k==0:
                        if k:b.box(x-1.03,x+1.03,-.4,0,z-.02,z+.16,WH,'n');acu(b,x+rng.choice((0,-.2,.15)),z+.17,lv,-.0)
                    else:b.box(x-1.05,x+1.05,-.1,0,z-.12,z+.16,WH,'n')
            for i in range(n+1):
                x=bw*i;w=.46;a,c=max(0,x-w),min(L,x+w)
                b.box(a,c,-dp,0,0,zt,RB,'nbt')
            Q(b,0,L,0,z0,RB)
    # centre block: 7 bays, 6 storeys, flared white crown
    cx,W,bw=18.9,23.8,3.4;x0=cx-W/2;yf=-10.2;zc=.3+6*H
    bayfront(x0,7,bw,yf,[H]*6)
    q=rect4(x0,x0+W,yf,10.5)
    def back(sd,k,L,p):return [] if sd=='s' else [(x,.95,1.72,2.2,W3) for x in rowc(L,3.4)]
    ring=[(x0+W,yf),(x0+W,10.5),(x0,10.5),(x0,yf)]
    for p,r in zip(ring,ring[1:]):
        with edge(b,p,r):
            L=math.dist(p,r);sd=side(p,r)
            for k in range(6):
                z=.3+k*H if k else 0;zz=.3+k*H
                O=[(x,zz+.95,1.72,2.2,W3) for x in rowc(L,3.4)] if sd=='n' else ([] if k<5 or lv<0 else [(L/2,zz+.95,1.72,2.2,W3)])
                panel(b,0,L,z,zz+H,RB,O,lv,rng)
    e=.42;q2=rect4(x0,x0+W,yf-e,10.5);b.box(x0,x0+W,yf-e,yf,zc-.02,zc,WH,'nt')
    b.sweep(q2,[(0,zc),(0,zc+1.25),(1.3,zc+2.35),(1.3,zc+2.95),(-.3,zc+2.95),(-.3,zc+2.2)],WH,True);b.fill([(x,y,zc+2.2) for x,y in rect4(x0+.2,x0+W-.2,yf-e+.2,10.3)],'nt_shed')
    if lv>0:
        with b.at(x0,yf-e,0,0):
            for i in range(1,28):x=W*i/28;b.box(x-.015,x+.015,-.008,0,zc+.05,zc+1.2,'nt_grey','nbt')
    # wings of five storeys with a white attic band
    for a,c,ph_ in((-29.4,x0,1),(x0+W,58.2,0)):
        n=max(1,round((c-a)/3.05));bayfront(a,n,(c-a)/n,Y0,[H]*5,ph_=ph_);z=.3+5*H
        for p,r in (((c,2.6),(a,2.6)),):
            with edge(b,p,r):
                L=c-a
                for k in range(5):panel(b,0,L,(.3+k*H) if k else 0,.3+k*H+H,RB,[(x,.3+k*H+.95,1.72,2.2,W3) for x in rowc(L,3.05)],lv,rng)
        b.sweep([(a,Y0-.42),(c,Y0-.42)],[(0,z),(.02,z+1.05),(.12,z+1.05),(.12,z+1.35),(-.3,z+1.35),(-.3,z+.02)],WH);b.sweep([(c,2.6),(a,2.6)],[(0,z),(.05,z),(.05,z+1.35),(-.3,z+1.35),(-.3,z+.02)],WH)
        top(b,a,c,Y0-.42,2.6,z+.02,'roof_mid');b.box(a,c,Y0-.42,Y0,z-.02,z,WH,'nt')
        if lv>0:
            for x in(a+(c-a)*(.32 if a<0 else .4),):
                with b.at(0,Y0-.42,0,0):pipe(b,x,.2,z,lv)
    # west part (three blocks, sat) and east head: school look, storeys inferred
    school(s,[(58.2,-11.2),(68.7,-11.2),(68.7,3.0),(58.2,3.0)],5,H,.3,3.3,W3,1.3,cop=.9,blank='w')
    school(s,[(-63.9,-10.4),(-29.4,-10.4),(-29.4,6.3),(-63.9,6.3)],5,H,.3,3.3,W3,1.3,cop=.9,blank='e')
    school(s,[(-87.0,-10.4),(-68.5,-10.4),(-68.5,9.9),(-87.0,9.9)],5,3.6,.3,3.4,W3,1.0)
    school(s,[(-68.5,-6),(-63.9,-6),(-63.9,6),(-68.5,6)],3,3.6,.3,3.4,W3,.8,blank='ew')
    # granite portico: 8 piers, relief frieze, steps
    X0,X1=cx-13.2,cx+13.2;yb=yf-.42;yo=yb-4.6;b.box(X0,X1,yo,yb,4.35,6.25,G,'n');b.box(X0-.12,X1+.12,yo-.12,yb,6.0,6.35,'nt_pale','n')
    for i in range(8):
        x=X0+.6+(X1-X0-1.2)*i/7;b.box(x-.6,x+.6,yo+.1,yo+1.3,.3,4.35,G,'bt')
        if lv>0:
            for z in(1.3,2.3,3.3):b.box(x-.61,x+.61,yo+.09,yo+1.31,z,z+.02,'nt_grandark','bt')
    b.box(X0-.2,X1+.2,yo-.5,yb,.15,.3,G,'nb');b.box(X0-.6,X1+.6,yo-.9,yb,0,.15,G,'nb')
    b.box(cx-8.6,cx+8.6,yo-.06,yo,4.85,5.75,'nt_cream','n')
    if lv>0:
        rg=random.Random(2)
        for i in range(46 if lv>1 else 20):   # low relief: heads, bodies, limbs of the frieze
            x=cx-8.3+16.6*(i+.5)/(46 if lv>1 else 20)+rg.uniform(-.1,.1);h=rg.uniform(.35,.6);b.box(x-.1,x+.1,yo-.12,yo-.06,4.95,4.95+h,'nt_cream','n');b.box(x-.07,x+.07,yo-.13,yo-.06,4.97+h,5.11+h,'nt_cream','n');b.box(x-.2,x+.18,yo-.10,yo-.06,4.95+h*.6,5.02+h*.7,'nt_cream','n')
    for x in(-3.4,0,3.4):Q(b,cx+x-1.0,cx+x+1.0,.3,3.5,'nt_black',yf-.45);b.box(cx+x-1.0,cx+x+1.0,yf-.5,yf-.45,2.7,2.8,WH,'n')
# ---- A 华辰楼: fz_huachen, fz_spring0 (south wall), fz_summer2 (west end)
def huachen(s):
    b,lv,rng=s.b,s.lv,s.rng;H=3.6;q=[(-33.9,-5.7),(55.7,-5.7),(55.7,14.5),(-33.9,14.5)];wide=sty(W2,cols=4,rows=2)
    def ops(sd,k,L,p):
        if sd=='s':
            O=[(14+i*5.0,.85,3.7,2.1,wide) for i in range(12) if i not in(4,)]
            return O+[(x,.85,1.35,2.1,W2) for x in(3.0,6.5,79.0,83.0,87.0)]
        if sd=='w':return [(L-1.8,.4,1.0,2.4,W2)]+[(x,.8,1.0,2.1,sty(W2,cols=2)) for x in(2.2,5.0,7.8,10.8,13.6)]
        if sd=='n':return [(x,.85,2.0,2.0,W2) for x in rowc(L,3.7)]
    z=skin(s,q,0,[H]*5,RB,ops,.45,'nt_granite');flat(s,q,z,'roof_mid',1.0,WH,RB,.25,.07,.45)
    with b.at(-33.9,-5.7,0,0):
        for i in range(13):    # brick piers with white sill beams between them
            x=11.5+i*5.0
            if lv>=0:b.box(x-.5,x+.5,-.35,0,0,z,RB,'nbt')
            if i<12 and i!=4 and lv>=0:
                for k in range(1,5):b.box(x+.5,x+4.5,-.22,0,.45+k*H+.45,.45+k*H+.75,WH,'n')
        xa=11.5+20
        for k in range(1,6):Q(b,xa+.5,xa+4.5,.45+k*H-.65,.45+k*H-.2,WH,-.03);b.box(xa+5.5,xa+5.5,0,0,0,0,WH) if 0 else 0
        if lv>=0:
            for x in(xa+.75,71.6):pipe(b,x,.2,z,lv)
            vtext(b,'华辰楼',xa+2.1,-.03,10.5,.80,'nt_sign',.09)
            if lv>0:
                with b.at(xa+3.2,-.03,0,0):pass
        for x0,x1 in((0,11.0),(72.0,89.6)):
            for k in range(1,5):b.box(x0,x1,-.05,0,.45+k*H-.55,.45+k*H-.15,WH,'n')
    for sg,p,r in((1,(55.7,-5.7),(55.7,14.5)),(1,(55.7,14.5),(-33.9,14.5))):
        with edge(b,p,r):
            for k in range(1,5):b.box(0,math.dist(p,r),-.05,0,.45+k*H-.55,.45+k*H-.15,WH,'n')
    # roof: raised block, glazed strip, row of condensers (sat)
    b.box(-25,-4,-2.6,3.6,z,z+2.8,RB,'bt');top(b,-25,-4,-2.6,3.6,z+2.8,'roof_dark');b.box(47,51,2,11,z,z+3,RB,'bt');top(b,47,51,2,11,z+3,'roof_dark')
    b.face([(-9,8.2,z+.4),(38,8.2,z+.4),(38,12.6,z+1.9),(-9,12.6,z+1.9)],'skylight');b.box(-9,38,12.6,12.9,z,z+1.95,WH,'b');b.face([(-9,12.6,z),(-9,8.2,z+.4),(-9,12.6,z+1.9)][::-1],WH);b.face([(38,8.2,z),(38,12.6,z),(38,12.6,z+1.9),(38,8.2,z+.4)],WH)
    if lv>=0:
        for i in range(22 if lv else 8):s.ac(6+i*(1.7 if lv else 4.6),3.8+.05*i,z,1);
    if lv>0:
        for i in range(22):s.ac(6+i*1.7,6.0,z,1)
# ---- B 华茂楼: fz_huamao (成志书院 drum towards the court), fz_summer2 (west wall with the roof sign)
def huamao(s):
    b,lv,rng=s.b,s.lv,s.rng;H=3.9;q=[(-13.7,-41.8),(6.2,-41.8),(6.2,-3.2),(-13.7,-3.2)]
    def ops(sd,k,L,p):
        if sd=='w':
            n=7;return [o for i in range(n) for o in slits(L*(i+.5)/n,.75)] if k else []
        if sd=='e':return [(x,.8,3.4,1.9,sty(W2,cols=4)) for x in rowc(L-2,4.6)]
        if sd=='n':return [(3.2,.8,1.6,1.8,W2),(L-3.2,.8,1.6,1.8,W2)] if k>1 else []
        return [(x,.8,1.6,1.8,W2) for x in rowc(L,3.6)]
    z=skin(s,q,0,[H]*4,RB,ops,.45,'nt_granite');flat(s,q,z,'roof_dark',1.0,WH,RB,.25,.07,.5);plant(s,q,z,8)
    # taller brick block at the north end carrying the round badge
    b.box(-13.7,-4.5,-11,-3.2,z,z+4.6,RB,'bt');flat(s,rect4(-13.7,-4.5,-11,-3.2),z+4.6,'roof_dark',.6,WH,RB,.2,.06,.5)
    if lv>=0:
        with b.at(-13.7,-3.2,0,-90):    # west facade frame: x runs south
            y=-.15;C=(6.6,z+3.0);R=2.55
            for r,m,yy in((R,'nt_purple',-.42),(R*.95,'nt_sign',-.45),(R*.72,'nt_purple',-.47),(R*.69,'nt_sign',-.49)):b.fill([(C[0]+r*math.cos(t*math.pi/16),yy,C[1]+r*math.sin(t*math.pi/16)) for t in range(32)],m)
            rim=[(C[0]+R*math.cos(t*math.pi/16),C[1]+R*math.sin(t*math.pi/16)) for t in range(32)]
            b.fill([(x,-.02,z_) for x,z_ in rim][::-1],'iron')
            for u,v in zip(rim,rim[1:]+rim[:1]):b.face([(u[0],-.02,u[1]),(v[0],-.02,v[1]),(v[0],-.42,v[1]),(u[0],-.42,u[1])],'iron',smooth=True)   # drum of the badge
            vtext(b,'清华',C[0],-.49,C[1]+1.0,.8,'nt_purple',.03)
            if lv>0:text(b,'附中',C[0],-.49,C[1]-1.55,.5,'nt_purple',dep=.03);text(b,'TSINGHUA HIGHSCHOOL',C[0],-.46,C[1]+R*.78,.28,'nt_purple','/System/Library/Fonts/Helvetica.ttc',.02)
            x0=10.2;w=2.9;KT='/System/Library/Fonts/Supplemental/Songti.ttc'
            for i,c in enumerate('清华大学附属中学'):
                text(b,c,x0+w*(i+.5),.31,z+3.1,2.45,'nt_sign',KT,.16)
            text(b,'TSINGHUA HIGH SCHOOL',x0+w*4,.31,z+1.75,1.35,'nt_sign','/System/Library/Fonts/Supplemental/Times New Roman.ttf',.12)
            if lv>0:
                for i in range(9):
                    x=x0+w*i;b.tube((x,.35,z-.02),(x,.35,z+5.4),.05,'nt_brown',5);b.tube((x,2.6,z-1.0),(x,.35,z+4.6),.045,'nt_brown',5)
                    if i<8:b.tube((x,.35,z+.4),(x+w,.35,z+1.6),.03,'nt_brown',4);b.tube((x+w,.35,z+.4),(x,.35,z+1.6),.03,'nt_brown',4)
                for zz in(.5,1.6,3.0,4.6):b.tube((x0,.33,z+zz),(x0+w*8,.33,z+zz),.045,'nt_brown',5)
    # link to A with the round entrance drum on the court side
    q2=[(-13.7,-3.2),(2.0,-3.2),(2.0,17.2),(-13.7,17.2)];zl=school(s,q2,3,3.6,.45,3.6,W3,.9,ops=lambda sd,k,L,p:[(x,1.0,2.6,1.9,sty(W2,cols=3)) for x in((2.2,L-2.2) if sd=='e' else rowc(L,4.4))] if sd in'ew' else [])
    hq=rect4(-13.7,-5.5,-3.2,14.4);b.box(-13.7,-5.5,-3.2,14.4,zl,zl+3.9,RB,'bt');flat(s,hq,zl+3.9,'roof_dark',.8,WH,RB,.25,.07,.45)
    with edge(b,(-5.5,-3.2),(-5.5,14.4)):
        window(b,rect(5.0,14.6,zl+1.5,zl+3.2),-.04,'frame_white',9,2,.07,.04,glass='nt_glass2') if lv>=0 else Q(b,5,14.6,zl+1.5,zl+3.2,'nt_glass2',-.03);b.box(4.8,14.8,-.1,0,zl+1.35,zl+1.5,WH,'n')
        for i in range(3):Q(b,1.0+i*1.2,1.4+i*1.2,zl+2.9,zl+3.3,WH,-.02)
    cx,cy,R=1.2,6.6,6.6;z0,z1=3.6,12.0;N=40 if lv>=0 else 16
    b.lathe([(R,z0),(R,z1-.9)],RB,N,cx,cy,-100,100,smooth=True);b.lathe([(R+.06,z1-.9),(R+.06,z1),(R-.35,z1),(R-.35,z1-.7)],WH,N,cx,cy,-100,100)
    b.fill([(cx+R*math.cos(math.radians(-100+200*i/N)),cy+R*math.sin(math.radians(-100+200*i/N)),z1-.7) for i in range(N+1)],'nt_redpanel');b.fill([(cx+R*math.cos(math.radians(-100+200*i/N)),cy+R*math.sin(math.radians(-100+200*i/N)),z0) for i in range(N+1)][::-1],RB)
    b.lathe([(R-1.6,0),(R-1.6,z0)],'glass',N,cx,cy,-90,90)
    with b.at(cx+R,cy,0,90):      # portal, front plane 1.7 m before the drum
        y=-1.9;w=4.2;PB=RB;zt=8.1
        for e in(-1,1):
            b.box(e*3.55-.6,e*3.55+.6,y,1.6,.6,6.3,PB,'nbt');b.box(e*3.55-.63,e*3.55+.63,y-.03,1.6,0,.6,'nt_grandark','nb')
            if lv>0:
                for k in range(1,9):b.box(e*3.55-.605,e*3.55+.605,y-.006,1.6,.6+k*.62,.6+k*.62+.05,'nt_brown','nbt')
                for d in(-.25,.25):b.box(e*3.55+d-.1,e*3.55+d+.1,y-.3,y,6.1,7.2,WH,'nt')
            b.box(e*3.55-.68,e*3.55+.68,y-.1,1.6,6.3,6.5,WH,'n');b.box(e*3.55-.55,e*3.55+.55,y+.02,1.6,6.5,7.2,WH,'nbt')
            if lv>=0:b.lathe([(.18,3.8),(.16,4.0),(.14,5.8),(.2,6.0)],WH,12,e*2.55,y-.12)
        # white middle: segmental arch below, two windows above
        ar=arch(-2.35,2.35,0,3.0,12,.42);b.xz([(-2.95,0),(-2.35,0)]+ar[2:][::-1]+[(2.35,0),(2.95,0),(2.95,3.8),(-2.95,3.8)],y,y+.5,WH)
        wins=[arch(e*1.15-.6,e*1.15+.6,4.4,5.75,8,.18) for e in(-1,1)] if lv>=0 else []
        b.xz(rect(-2.95,2.95,3.8,7.2),y,y+.4,WH,wins)
        for o in wins:window(b,o,y+.2,'frame_white',2,2,.06,.03,glass='nt_glass2')
        b.box(-2.95,2.95,y-.12,y,3.62,3.82,WH,'n');b.box(-.15,.15,y-.12,y,3.0,3.5,WH,'n') if lv>0 else 0
        Q(b,-2.35,2.35,0.45,3.45,'nt_black',1.0);b.face([(-2.35,y+.5,3.42),(-2.35,1.0,3.42),(2.35,1.0,3.42),(2.35,y+.5,3.42)],WH)
        if lv>0:
            for x in(-1.05,0,1.05):b.box(x-.04,x+.04,.94,1.0,.45,3.4,'nt_shed','nb')
            b.box(-2.3,2.3,y-.03,y,6.42,6.98,'nt_cream','n')
        if lv>=0:text(b,'院書志成',0,y-.03,6.5,.42,'ink',TCF,.03,2.6)
        b.box(-4.6,4.6,y-.55,2.4,7.45,7.7,WH,'');b.box(-4.3,4.3,y-.3,2.4,7.2,7.45,WH,'nt');b.box(-3.9,3.9,y-.05,2.4,7.7,8.35,WH,'b')
        for e in(-1,1):b.box(e*3.55-.38,e*3.55+.38,y-.15,.5,7.7,8.5,WH,'b')
        b.face([(-3.4,y+.3,8.35),(3.4,y+.3,8.35),(2.2,1.4,8.95),(-2.2,1.4,8.95)],'nt_redpanel')
        for i in range(4):b.box(-2.35,2.35,y-.3*(3-i)+.0,1.0,.1125*i,.1125*(i+1),'nt_granite','nb')
        # steep little gable window breaking the drum edge
        b.box(-1.0,1.0,-.35,2.2,10.0,12.2,WH,'bts') if lv>=0 else b.box(-1.0,1.0,-.35,2.2,10.0,12.8,WH,'b')
        if lv>=0:
            pane(b,-.85,.85,10.05,12.15,-.36,sty(W2,cols=2,rows=2,curt=0),lv,rng);b.face([(-.85,-.36,12.25),(.85,-.36,12.25),(0,-.36,13.0)],'nt_glass2')
            b.face([(-1.0,-.35,12.2),(1.0,-.35,12.2),(0,-.35,13.15)],WH);[b.box(e*.92-.08,e*.92+.08,-.36,-.3,10.0,12.2,WH,'nbt') for e in(-1,1)];Q(b,-1,1,10.0,10.06,WH,-.355)
            for e in(-1,1):
                f=[(e*1.3,-.6,12.0),(0,-.6,13.25),(0,2.6,13.25),(e*1.3,2.6,12.0)];b.face(f if e<0 else f[::-1],'nt_grandark');f=[(p[0],p[1],p[2]-.12) for p in f];b.face(f[::-1] if e<0 else f,'nt_pale')
                f=[(e*1.3,-.6,11.88),(0,-.6,13.13),(0,-.6,13.25),(e*1.3,-.6,12.0)];b.face(f if e<0 else f[::-1],'nt_pale')
SPEC.update({453690525:huayuan,453690523:huachen,1086339221:huamao})
#==3=/
#==4==
# ---- D 华实楼, 90540 (水木讲堂, flight academy), S 华阳楼: photo fz_huashi = west front
def huashi(s):
    b,lv=s.b,s.lv;H=3.45
    def ops(sd,k,L,p):
        if sd=='w':return [o for x in rowc(L,4.6,.6) for o in slits(x,[.75,.55,.5,.5][k],1.72,.58,.28,.53,3,.86)] if L>8 else []
        return [(x,.9,1.7,2.0,W3) for x in rowc(L,3.8)] if L>5 else []
    A=[(-23.8,9.3),(-20.3,9.3),(-20.3,-17.3),(-6.5,-17.3),(-6.5,20.0),(-23.8,20.0)];z=skin(s,A,0,[4.2,3.7,3.7,3.9],RB,ops,.45,'nt_granite');flat(s,A,z,'roof_dark',1.1,WH,RB,.25,.07,.5);plant(s,A,z,9)
    hid=[(A,0,z)];E=[(-6.5,-24.8),(32.5,-24.8),(32.5,18.9),(-6.5,18.9)]
    z=school(s,E,4,H,.45,3.8,W3,.8,band=False,hid=hid);b.box(-4,28,-20.5,11,z,z+1.2,'alu_grey','bt')
    # atrium roof: shallow glass gable 32 x 31 m (sat)
    b.face([(-4,-20.5,z+1.2),(12,-20.5,z+2.7),(12,11,z+2.7),(-4,11,z+1.2)],'nt_atrium');b.face([(12,-20.5,z+2.7),(28,-20.5,z+1.2),(28,11,z+1.2),(12,11,z+2.7)],'nt_atrium')
    b.face([(-4,-20.5,z+1.2),(28,-20.5,z+1.2),(12,-20.5,z+2.7)],'alu_grey');b.face([(28,11,z+1.2),(-4,11,z+1.2),(12,11,z+2.7)],'alu_grey')
    if lv>=0:
        for i in range(1,16):y=-20.5+31.5*i/16;b.box(-4,28,0,0,0,0,'steel') if 0 else [b.face([(a,y-.04,za),(c,y-.04,zc),(c,y+.04,zc),(a,y+.04,za)],'alu_grey') for a,c,za,zc in((-4,12,z+1.23,z+2.73),(12,28,z+2.73,z+1.23))]
        for i in range(1,16):
            x=-4+2*i;zz=z+1.23+1.5*(1-abs(x-12)/16);b.box(x-.035,x+.035,-20.5,11,zz-.03,zz,'alu_grey','b')
        for x in(-1,5,12,19,26):b.box(x-.5,x+.5,12.5,17,z,z+.9,'nt_shed','b')
def shuimu(s):
    b,lv,rng=s.b,s.lv,s.rng;W='nt_white';q=[(-9.7,-9.0),(9.4,-9.0),(9.4,7.4),(-9.7,7.4)];H=3.3
    def ops(sd,k,L,p):
        if sd=='w' and k>1:
            return [o for x,w,only in((1.6,1.75,'l'),(6.5,1.75,''),(11.4,1.75,'')) for o in slits(x,1.6,w,.58,.28,.53,3,.88,only)] if k==2 else []
        return [(x,.8,1.6,1.9,W3) for x in rowc(L,3.7)] if sd!='w' else []
    z=skin(s,q,0,[3.6,3.6,4.2,1.4],RB,ops,.45,'nt_granite');flat(s,q,z,'roof_mid',.7,W,RB,.25,.07,.45)
    # white penthouse with glass-block panels
    b.box(-8.6,6,-7,6.8,z,z+3.7,W,'bt');top(b,-8.6,6,-7,6.8,z+3.7,'roof_dark')
    with edge(b,(-8.6,6.8),(-8.6,-7)):
        for x0,x1 in((.4,4.9),(5.5,9.8),(10.4,12.9)):
            Q(b,x0,x1,z+.8,z+2.1,'glass_c',-.01)
            if lv>0:
                for i in range(int((x1-x0)/.2)):Q(b,x0+i*.2,x0+i*.2+.03,z+.8,z+2.1,W,-.016)
                for i in range(7):Q(b,x0,x1,z+.8+i*.2,z+.83+i*.2,W,-.018)
            b.box(x0+.4,x1-.4,-.08,0,z+.72,z+1.35,W,'n');Q(b,x0+.5,x1-.5,z+.8,z+1.3,'nt_glass2',-.09)
        if lv>=0:text(b,'波音·牛顿飞行学院',7,0,z+2.75,.72,'copper_green',dep=.05)
        if lv>0:text(b,'newton  Flight Academy',7.4,0,z+2.25,.42,'copper_green','/System/Library/Fonts/Helvetica.ttc',.04)
    with edge(b,(-9.7,7.4),(-9.7,-9.0)):
        if lv>=0:vtext(b,'华实楼',14.3,0,z-.6,.72,'nt_sign',.07);vlat(b,'Hua Shi Building',15.1,z-1.75,.36)
    # white lecture hall wrapped round the west and south side, terrace on top
    h=7.7;hq=[(-12.7,-14.8),(13.0,-14.8),(13.0,-9.0),(-9.7,-9.0),(-9.7,7.4),(-12.7,7.4)];b.prism(hq,0,h,W,False);b.fill([(x,y,h-.05) for x,y in hq],'nt_pale')
    lo=rect4(-12.7,-4,-18.2,-14.8);b.prism(lo,0,5.1,W,True)
    with edge(b,(-12.7,7.4),(-12.7,-18.2)):
        L=22.2;rail(b,.1,L,.12,h,.55,'nt_white',lv,1.2,False)
        for x0,x1 in((.7,4.9),(11.7,16.2)):Q(b,x0,x1,4.1,5.7,'nt_grey',-.012)
        Q(b,17.6,20.7,.95,4.1,'nt_cream',-.03);b.box(17.45,20.85,-.06,0,4.1,4.2,W,'n');b.box(17.45,20.85,-.06,0,.8,.95,W,'n')
        Q(b,23.0,24.6,0.15,2.75,'nt_black',-.02)
        if lv>0:
            for i in range(26):   # lotus relief: faint strokes in the lower half
                x=17.8+rng.random()*2.7;zz=1.05+rng.random()**2*1.6;b.box(x,x+rng.uniform(.05,.4),-.05,-.03,zz,zz+rng.uniform(.05,.3),'nt_cream','n')
            for x in(23.8,):b.box(x-.03,x+.03,-.05,-.02,.15,2.4,'alu_grey','n');b.box(23,24.6,-.05,-.02,2.35,2.45,'alu_grey','n')
        # classical portal: 8.25 m axis, paired columns, arched door, raised attic
        c=8.25;D=1.0;G='nt_grandark'
        for e in(-1,1):
            for x0,x1,hh in((c+e*2.0,c+e*3.35,7.0),):
                a,d=sorted((x0,x1));b.box(a,d,-D,0,0,.9,'nt_black','nb');b.box(a+.05,d-.05,-D+.45,0,.9,5.2,G,'nbt')
                b.box(a-.1,d+.1,-D-.05,0,5.2,5.5,W,'n');b.box(a,d,-D+.1,0,5.5,6.1,G,'nbt');b.box(a-.15,d+.15,-D-.1,0,6.1,6.4,W,'n');b.box(a+.05,d-.05,-D+.1,0,6.4,7.2,W,'n');b.box(a-.05,d+.05,-D,0,7.2,7.5,W,'n');b.box(a+.05,d-.05,-D+.15,0,7.5,7.9,W,'n')
                if lv>=0:
                    for x in(a+.36,d-.36):b.lathe([(.27,.9),(.27,1.0),(.2,1.1),(.2,3.0),(.17,4.9),(.27,5.05),(.27,5.2)],W,14 if lv else 8,x,-D+.27)
            # side pavilion with door
            a,d=sorted((c+e*3.35,c+e*8.6));b.box(a,d,-.45,0,0,3.75,W,'nb');b.box(a-.08,d+.08,-.62,0,3.75,4.1,W,'n');xd=c+e*4.45;Q(b,xd-.72,xd+.72,.35,3.1,'nt_black',-.47)
            b.box(min(c+e*6.6,c+e*8.55),max(c+e*6.6,c+e*8.55),-.5,-.44,.75,3.7,G,'n');b.box(min(c+e*6.9,c+e*7.8),max(c+e*6.9,c+e*7.8),-.53,-.5,.9,3.2,W,'n');Q(b,min(c+e*7.0,c+e*7.7),max(c+e*7.0,c+e*7.7),1.1,2.9,'nt_grey',-.535)
            [b.box(u,v,-.56,-.45,0,.55,'nt_black','nb') for u,v in((a,xd-.86),(xd+.86,d)) if v>u];[b.box(xd+k*.8-.07,xd+k*.8+.07,-.56,-.45,.55,3.4,'nt_grandark','b') for k in(-1,1)];b.box(xd-.85,xd+.85,-1.1,-.45,0,.17,'nt_redpanel','nb');b.box(xd-.85,xd+.85,-.8,-.45,.17,.34,'nt_redpanel','nb')
            if lv>=0:
                n=8;P=[(c+e*3.3,5.3)]+[(c+e*(3.3+2.3*i/n),5.3-1.2*math.sin(math.pi/2*(i/n))**.8) for i in range(1,n+1)]+[(c+e*3.3,4.1)]
                b.xz(P if e<0 else P[::-1],-.4,0,W) if e<0 else b.xz(P[::-1] if area(P[::-1])>0 else P,-.4,0,W)
                b.ball(.2,c+e*6.1,-.3,4.3,'nt_cream',10)
                if lv>0:b.box(xd-.03,xd+.03,-.52,-.47,.35,2.5,'alu_grey','nb');b.box(xd-.72,xd+.72,-.52,-.47,2.45,2.55,'alu_grey','n')
        O=arch(c-1.35,c+1.35,.35,3.45,16) if lv>=0 else rect(c-1.35,c+1.35,.35,4.6)
        b.xz(rect(c-2.0,c+2.0,0,6.6),-.55,0,W,[O]);window(b,O,-.3,'alu_grey',4,5,.09,.03,glass='nt_glass2') if lv>=0 else Q(b,c-1.35,c+1.35,.35,4.6,'nt_glass2',-.3)
        b.box(c-2,c+2,-.7,0,6.6,6.9,W,'n');b.box(c-2,c+2,-.6,0,6.9,7.9,W,'n');b.box(c-1.0,c+1.0,-.65,0,7.9,8.15,W,'nb');b.box(c-1.6,c+1.6,-.62,-.55,5.6,6.3,'nt_cream','n')
        if lv>=0:text(b,'堂講木水',c,-.62,5.72,.48,'ink',TCF,dep=.03,sp=1.5)
        for i in range(2):b.box(c-1.6,c+1.6,-1.35+.35*i,-.3,.175*i,.175*(i+1),'nt_redpanel','nb')
        b.box(17,22.2,-1.2,0,0,.16,'nt_redpanel','nb')
def vlat(b,st,x,ztop,h):   # ztop: height of the middle of the word
    """latin name turned 90 degrees clockwise beside the vertical characters"""
    if LV<1:return
    b.push(Matrix.Translation((x-h*.35,0,ztop))@Matrix.Rotation(math.radians(90),4,'Y'))
    with b:text(b,st,0,0,0,h,'nt_sign','/System/Library/Fonts/Supplemental/Arial.ttf',.04)
def huayang(s):   # six storeys counted on fz_huashi (rows 3.7 m apart), windows in pairs with a pipe and condenser shelves between
    b,lv,rng=s.b,s.lv,s.rng;q=[(-9.4,-24.8),(15.8,-24.8),(15.2,16.9),(-9.8,16.9)];H=3.7;W4=sty(W2,w=2.45,h=2.1,cols=4,curt=.4)
    pairs=lambda L:[c+d for c in rowc(L,8.1,.5) for d in(-1.7,1.7)] if L>30 else rowc(L,4.2)
    z=skin(s,q,0,[H]*6,RB,lambda sd,k,L,p:[(x,.95,2.45,2.1,W4) for x in pairs(L)],.45,'nt_granite');flat(s,q,z,'roof_dark',1.2,WH,RB,.25,.08,.65)
    for p,r,L in edges(q):
        if L<30 or lv<1:continue
        with edge(b,p,r):
            for i,c in enumerate(rowc(L,8.1,.5)):
                e=c+4.05
                if e>L-1:continue
                pipe(b,e,.4,z+.3,lv)
                for k in range(6):b.box(e-.75,e+.75,-.6,0,.45+k*H+2.75,.45+k*H+2.9,WH,'n');acu(b,e-.1,.45+k*H+2.92,lv,-.05) if rng.random()<.6 else 0
    with edge(b,q[3],q[0]):
        if lv>=0:vtext(b,'华阳楼',1.0,0,z+.2,.8,'nt_sign',.06)
    plant(s,q,z,6);b.box(-4,9,12,16,z,z+1.6,'nt_blueroof','b')
# ---- G 成志楼 with its drum and the office range behind (fz_autumn3, fz_spring1)
def chengzhi(s):
    b,lv,rng=s.b,s.lv,s.rng;N=40 if lv>=0 else 16;cx,cy=2.0,1.5;z1=12.2
    b.lathe([(7.0,0),(7.0,z1)],RB,N,cx,cy)
    for z in(3.2,6.4,9.6,z1-.35):b.lathe([(7.0,z),(7.08,z),(7.08,z+.35),(7.0,z+.35)],WH,N,cx,cy,smooth=False)
    b.lathe([(6.75,z1),(0,z1+2.0)] if lv<0 else [(6.6*math.cos(t*math.pi/16),z1+3.2*math.sin(t*math.pi/16)) for t in range(9)],'nt_atrium',N,cx,cy)
    b.lathe([(7.0,z1),(6.55,z1)],WH,N,cx,cy,smooth=False)      # ledge between drum and glass dome
    if lv>=0:
        for z in(.8,1.7,2.6,3.5):b.lathe([(6.9,z1+z-.18),(7.15,z1+z-.18),(7.15,z1+z+.12),(6.9,z1+z+.12),(6.9,z1+z-.18)],WH,24,cx,cy,-60,100)
        for t in(-60,-20,20,60,100):b.box(cx+7*math.cos(math.radians(t))-.12,cx+7*math.cos(math.radians(t))+.12,cy+7*math.sin(math.radians(t))-.12,cy+7*math.sin(math.radians(t))+.12,z1,z1+3.6,WH,'b')
        for k in range(3):   # deep window slots in the drum
            for t in(20,50,120,160):
                with b.at(cx+7.0*math.cos(math.radians(t)),cy+7.0*math.sin(math.radians(t)),0,t+90):Q(b,-.7,.7,1.0+3.2*k,2.8+3.2*k,'nt_glass2',-.06);b.box(-.85,.85,-.12,0,.85+3.2*k,1.0+3.2*k,WH,'n')
    # lower orange drum hanging over the ground floor, with the screen, north-west
    with b.at(-3.0,6.0,0,0):
        b.lathe([(4.9,2.9),(4.9,7.6)],RB,N,0,0,60,330);b.lathe([(4.98,2.9),(4.98,3.3)],WH,N,0,0,60,330);b.lathe([(4.98,6.4),(4.98,6.8)],WH,N,0,0,60,330)
        b.fill([(4.9*math.cos(math.radians(a)),4.9*math.sin(math.radians(a)),7.6) for a in range(60,331,10)],'nt_redpanel')
        with edge(b,(4.9*math.cos(math.radians(330)),4.9*math.sin(math.radians(330))),(4.9*math.cos(math.radians(60)),4.9*math.sin(math.radians(60)))):Q(b,0,9.8*math.sin(math.radians(45)),2.9,7.6,RB)      # closes the open quarter
        b.fill([(4.9*math.cos(math.radians(a)),4.9*math.sin(math.radians(a)),2.9) for a in range(60,331,10)][::-1],WH);b.lathe([(3.6,0),(3.6,2.9)],'glass',N,0,0)
        with b.at(4.9*math.cos(math.radians(130)),4.9*math.sin(math.radians(130)),0,220):b.box(-1.9,1.9,-.35,.6,3.4,6.6,'nt_shed','');Q(b,-1.75,1.75,3.55,6.45,'nt_led',-.36)
    # brick entrance porch with a gable and the white fan plaque
    school(s,[(-10.6,-9.6),(4.6,-9.6),(4.6,-3.0),(-10.6,-3.0)],3,3.2,.3,3.4,W2,.8)
    with b.at(cx+6.6,cy-2.4,0,80):
        A=arch(-1.5,1.5,0,2.3,10,.7);b.xz([(-2.6,0),(2.6,0),(2.6,3.9),(0,5.0),(-2.6,3.9)],-2.4,.6,'nt_redpanel',[A] if lv>=0 else ());Q(b,-1.5,1.5,0,2.9,'nt_black',-.5)
        for e in(-1,1):f=[(e*2.9,-2.7,3.8),(0,-2.7,5.15),(0,.6,5.15),(e*2.9,.6,3.8)];b.face(f if e<0 else f[::-1],'nt_redpanel');f=[(x,y,z-.05) for x,y,z in f];b.face(f[::-1] if e<0 else f,'nt_redpanel')
        if lv>=0:
            fan=[(1.15*math.cos(math.radians(a))*1.3,-2.43,2.55+1.5*math.sin(math.radians(a))) for a in range(40,141,10)]+[(.75*math.cos(math.radians(a))*1.3,-2.43,2.55+.95*math.sin(math.radians(a))) for a in range(140,39,-10)];b.fill(fan,WH);text(b,'楼志成' if 0 else '成志楼',0,-2.43,3.4,.42,'ink',dep=.02,sp=1.25)
def offices(s):   # 90544: long range behind the drum, 4 storeys
    school(s,[(-26.4,-8.2),(25.7,-8.2),(25.7,2.6),(-16.5,2.6),(-16.5,6.1),(-26.4,6.1)],4,3.4,.4,3.4,W3,.9);plant(s,[(-24,-7),(24,-7),(24,2),(-24,2)],14.0,4)
def block538(s):school(s,[(-0.7,-9.8),(13.1,-9.8),(13.1,13.1),(-8.4,13.1),(-8.4,-2.3),(-.7,-2.3)],3,3.6,.4,3.4,W3,1.0,roof_='nt_steelblue')
# ---- 1316913387: six storeys with white window grids (centre of photo 清華大學附屬中學)
def dormblock(s):
    b,lv,rng=s.b,s.lv,s.rng;q=[(-26.0,-10.4),(39.0,-10.4),(39.0,7.0),(-26.0,7.0)];H=3.3;S=sty(W2,w=3.3,h=1.65,cols=6,rows=2)
    z=skin(s,q,0,[H]*6,DB,lambda sd,k,L,p:[(x,.9,3.35,1.7,S) for x in rowc(L,4.3,1.0)] if sd in'sn' else [(L/2,.9,1.6,1.7,W2)],.45,'nt_granite');flat(s,q,z,'roof_pale',.8,WH,DB,.25,.07,.4)
    for p,r,L in edges(q):
        if side(p,r) not in'sn':continue
        with edge(b,p,r):
            for i in range(17 if L>60 else 4):
                n=round((L-2)/4.3);
                if i<=n and lv>=0:x=1.0+(L-2)*i/n;b.box(x-.22,x+.22,-.12,0,.45,z,'nt_cream','nbt')
            for k in range(1,6):b.box(.8,L-.8,-.1,0,.45+k*H-.2,.45+k*H+.1,'nt_cream','n') if lv>=0 else 0
            if lv>0:
                for x in rowc(L,4.3,1.0):
                    for k in range(6):
                        if rng.random()<.5:acu(b,x+rng.choice((-.9,.9)),.45+k*H+.2,lv,-.1)
    b.box(6,13,-6,-1,z,z+2.8,DB,'bt');flat(s,rect4(6,13,-6,-1),z+2.8,'roof_dark',.3,WH,DB,.2,.06,.3);b.box(-20,-14,-3,4,z,z+2.2,'nt_pale','b')
    with b.at(-26,-10.4,0,-90):   # open steel escape stair at the west end
        if lv>=0:
            for k in range(6):
                b.box(-7,-1.5,-2.8,0,.45+k*H+2.9,.45+k*H+3.05,'conc','n');rail(b,-7,-1.5,-2.75,.45+k*H+3.05 if k<5 else z,1.0,'steel',lv)
            for x in(-7,-1.6):b.box(x,x+.12,-2.8,-2.68,0,z+2,'iron','b')
            b.box(-7.2,-1.3,-3,.0,z+2,z+2.15,'nt_shed','n')
# ---- small gate-side blocks: photo 清華大學附屬中學 (left) three storeys, the next one five
def gateblock(n,name=None):
    def f(s):
        X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];q=rect4(min(X),max(X),min(Y),max(Y));b=s.b
        z=school(s,q,n,3.3,.3,4.2,sty(W2,w=1.95,h=1.75),.95,cop=.55,acp=.75,mat=DB,blank='e')
        with edge(b,q[1],q[2]):    # east wall: a slim projecting stair field without windows, raised name
            L=q[2][1]-q[1][1];b.box(L*.3,L*.75,-.35,0,0,z+.95,DB,'nb');[b.box(L*.3-.03,L*.75+.03,-.4,0,.3+3.3*k-.38,.3+3.3*k-.02,WH,'n') for k in range(1,n)];b.box(L*.3-.05,L*.75+.05,-.42,0,z+.4,z+.97,WH,'n')
            if s.lv>0:vtext(b,name or '明德楼',L*.5,-.35,z-1.0,.6,'nt_grandark',.05) if name else 0
        plant(s,q,z,3)
    return f
def musichall(s):   # 华韵楼, the building right of the gate: granite corner pier, big dark window, white bands (gate photo 2021)
    b,lv=s.b,s.lv;q=[(-6.6,-21.2),(9.8,-21.2),(9.8,9.8),(5.6,14.1),(-6.6,14.1)];S=sty(W2,w=2.4,h=2.5,cols=3,fr='nt_black')
    z=skin(s,q,0,[4.2,3.9],DB,lambda sd,k,L,p:[(x,.9,2.4,2.5,S) for x in rowc(L,4.4)] if L>6.2 else [],.4,'nt_granite');bands(s,q,[4.1],WH,.6,.06);flat(s,q,z,'roof_dark',.9,WH,DB,.25,.07,.6)
    for x,y in q:
        if lv>=0:b.box(x-.45,x+.45,y-.45,y+.45,0,z+.05,'nt_pinkgr','bt')
    h=rect4(-4,4,-6,8);b.box(-4,4,-6,8,z,z+4,DB,'bt');flat(s,h,z+4,'roof_dark',.6,WH,DB);plant(s,q,z,5)
def gatehouse(s):   # 13393: two-storey brick building left of the gate, chamfered corner, granite pilasters
    b,lv=s.b,s.lv;q=[(-5.6,-18.6),(-1.6,-22.0),(8.4,-22.0),(8.4,14.6),(-5.6,14.6)];S=sty(W2,w=1.0,h=2.1,cols=1,rows=2,fr='nt_black',sm=None);B=sty(W2,w=3.2,h=2.0,cols=4,rows=2,fr='nt_black',sm=None)
    def ops(sd,k,L,p):
        if L<6:return [(L/2,1.1 if k else .1,3.2,2.0 if k else 2.9,B)]
        return [(x,1.0,1.0,2.2,S) for x in rowc(L,2.5,1.2)]
    z=skin(s,q,0,[4.0,3.8],DB,ops,.3,'nt_granite');bands(s,q,[3.95],'nt_pinkgr',.6,.05);flat(s,q,z,'roof_dark',.9,WH,DB,.25,.07,.32);plant(s,q,z,4)
    if lv>=0:
        for x,y in q:b.box(x-.42,x+.42,y-.42,y+.42,0,z+.05,'nt_pinkgr','bt')
        with edge(b,q[0],q[1]):b.box(.2,5,-1.6,0,3.55,3.75,'nt_shed','n')
def plainblock(n,**k):
    def f(s):
        X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];q=rect4(min(X),max(X),min(Y),max(Y));z=school(s,q,n,mat=DB,**k);plant(s,q,z,3)
    return f
# ---- 体育馆: fz_gym (corner with the round column), roof from the satellite
def gym(s):
    b,lv,rng=s.b,s.lv,s.rng;X0,X1,Y0,Y1=-17.2,25.9,-47.0,31.4;H=14.0;ym=15.5;P='nt_redpanel';M='nt_steelblue'
    q=rect4(X0+3.2,X1-3.2,Y0+1.2,ym);b.prism(rect4(X0+1.2,X1-1.2,Y0+1.2,ym-9),0,11.6,RB,False)
    # fascia all round: red panels over a blue-grey metal strip
    F=rect4(X0,X1,Y0,Y1);b.sweep(F,[(0,11.45),(0,12.0)],M,True);b.sweep(F,[(0,12.0),(.04,12.0),(.04,H-.08),(0,H)],P,True);b.sweep(F,[(.04,H-.08),(.08,H-.08),(.08,H+.03),(-.5,H+.03),(-.5,H-.6)],M,True)
    if lv>=0:b.sweep([(X1,ym),(X1,Y1),(X0,Y1),(X0,ym)],[(-.5,H-.6),(-.5,11.45),(0,11.45)],P)      # inner side of the frame round the north porch
    if lv>0:
        for z in(12.5,13.0,13.5):b.sweep(F,[(.045,z),(.045,z+.02)],'nt_brown',True)
        for p,r,L in edges(F):
            with edge(b,p,r):
                for i in range(int(L/2.4)):b.box(1.2+i*2.4,1.22+i*2.4,-.046,-.04,12.0,H-.08,'nt_brown','nbt')
    b.box(X0,X1,Y0,ym,11.43,11.45,'nt_grey','tnswe')
    # roof: low metal gable with seams and rooflight strips; glazed grid over the north porch
    xm=(X0+X1)/2;z=H-.6
    for a,c,za,zc in((X0+.5,xm,z,z+1.5),(xm,X1-.5,z+1.5,z)):
        b.face([(a,Y0+.5,za),(c,Y0+.5,zc),(c,ym,zc),(a,ym,za)],'nt_metal')
    b.face([(X1-.5,ym,z),(X0+.5,ym,z),(xm,ym,z+1.5)],'nt_metal');b.face([(X0+.5,Y0+.5,z),(X1-.5,Y0+.5,z),(xm,Y0+.5,z+1.5)],'nt_metal')
    if lv>0:
        for i in range(1,52):
            y=Y0+.5+(ym-Y0-.5)*i/52
            for a,c,za,zc in((X0+.5,xm,z,z+1.5),(xm,X1-.5,z+1.5,z)):b.face([(a,y,za+.03),(c,y,zc+.03),(c,y+.06,zc+.03),(a,y+.06,za+.03)],'steel')
        for y0,y1 in((-40,-37),(-27,-24)):b.face([(xm+.5,y0,z+1.51),(X1-3,y0,z+.24),(X1-3,y1,z+.24),(xm+.5,y1,z+1.51)],'nt_white')
    # porch: louvred beam ceiling, big beams, two round red columns, glass front with fins
    yb=ym+.2;top(b,X0+.5,X1-.5,ym,Y1-.5,H-.3,'nt_atrium');b.face([(X0+.5,Y1-.5,H-.5),(X1-.5,Y1-.5,H-.5),(X1-.5,ym,H-.5),(X0+.5,ym,H-.5)],'nt_pale')
    b.face([(X1-.5,ym,11.44),(X0+.5,ym,11.44),(X0+.5,ym,H-.35),(X1-.5,ym,H-.35)],'nt_pale');top(b,X0+3.4,X1-3.4,ym-9,ym+3.5,11.45,'nt_grey')
    if lv>=0:
        for i in range(1,34 if lv else 9):x=X0+(X1-X0)*i/(34 if lv else 9);b.box(x-.05,x+.05,ym,Y1-.5,12.1,12.6,'nt_white','')
        for i in range(1,8):y=ym+(Y1-ym)*i/8;b.box(X0+.5,X1-.5,y-.05,y+.05,H-.3,H-.2,'alu_grey','b')
        for i in range(1,22):x=X0+(X1-X0)*i/22;b.box(x-.05,x+.05,ym,Y1-.5,H-.29,H-.19,'alu_grey','b')
    for e,x in((-1,X0+4.2),(1,X1-4.2)):
        b.cyl(.95,0.5,10.9,P,x,Y1-4.2,28 if lv>=0 else 10,False);b.cyl(.7,10.9,11.5,'conc',x,Y1-4.2,16,False)
        if lv>0:
            for k in range(1,18):b.lathe([(.955,.5+k*.6),(.955,.53+k*.6)],'nt_brown',28,x,Y1-4.2,smooth=False)
        b.box(x-.45,x+.45,ym-6,Y1-.5,11.1,12.3,'nt_cream','')
    b.box(X0+.5,X1-.5,Y1-4.6,Y1-3.8,11.1,12.3,'nt_cream','')
    gx0,gx1,gy=X0+3.4,X1-3.4,ym+3.5
    for p,r in(((gx1,gy),(gx0,gy)),((gx0,gy),(gx0,ym-9)),((gx1,ym-9),(gx1,gy))):
        with edge(b,p,r):
            L=math.dist(p,r);curtain(b,0,L,.6,10.4,round(L/1.15),4,0,'nt_glass2','nt_steelblue',.07,.3,lv=lv);Q(b,0,L,10.4,11.45,'nt_grey');Q(b,0,L,0,.6,'nt_pale')
    for i in range(4):b.box(X0+1.0+.4*i,X1-1.0-.4*i,gy,Y1-.6-.4*i,.15*i,.15*(i+1),'nt_pale','b')
    # brick hall behind: pilasters, high windows (inferred)
    for p,r in(((X0+1.2,ym-9),(X0+1.2,Y0+1.2)),((X1-1.2,Y0+1.2),(X1-1.2,ym-9)),((X0+1.2,Y0+1.2),(X1-1.2,Y0+1.2))):
        with edge(b,p,r):
            L=math.dist(p,r);n=round(L/6)
            for i in range(n+1):x=min(max(.35,L*i/n),L-.35);b.box(x-.35,x+.35,-.35,0,0,11.43,RB,'nbt') if lv>=0 else 0
            for i in range(n):
                x=L*(i+.5)/n;Q(b,x-1.9,x+1.9,7.6,10.2,'nt_glass2',-.02);Q(b,x-1.9,x+1.9,.9,2.6,'nt_glass2',-.02)
                if lv>0:
                    for d in(-1.9,-.63,.63,1.9):b.box(x+d-.04,x+d+.04,-.06,-.02,7.6,10.2,WH,'nbt')
                    for zz in(7.55,8.9,10.2):b.box(x-1.95,x+1.95,-.06,-.02,zz,zz+.08,WH,'n')
            b.box(0,L,-.05,0,3.5,3.9,WH,'n');b.box(0,L,-.05,0,6.6,7.0,WH,'n')
    if lv>=0:
        for (x,y,r) in((X1,Y1,180),(X0,Y1,-90),(X0,Y1,180),(X1,Y1,90)):
            with b.at(x,y,0,r):
                k=3.6 if (r==180 and x==X1) or r==-90 else -3.6;text(b,'体育馆',k,-.04,12.75,.95,'nt_sign',dep=.09,sp=1.15)
                if lv>0:text(b,'Gymnasium',k,-.04,12.28,.45,'nt_sign','/System/Library/Fonts/Helvetica.ttc',.06)
        with b.at(X0+4.2,Y1-4.2,0,180):b.box(-.45,.45,-1.06,-.9,.75,5.9,'redpaint','');vtext(b,'體育館',0,-1.06,4.9,.66,'ink',.03,1.9,TCF)
# ---- grandstand: 22 membrane umbrellas on trusses, raked seats over a brick undercroft (fz_field)
def stand(s):
    b,lv,rng=s.b,s.lv,s.rng;y0,y1=-67.2,99.2;n=22;d=(y1-y0-2)/n;BR='nt_brick'
    b.box(-7.9,9.8,-81.6,y0,0,.9,'nt_redpanel','b')
    if lv>=0:rail(b,-7.9,9.8,-81.5,.9,1.0,'steel',lv,.2)
    # undercroft and terraces; section runs x: front +1.9 -> back -7.9
    rows=9;x0=.6;rx=.78;zf=3.3;rz=.40
    with b.at(1.9,y0,0,90):
        L=y1-y0;Q(b,0,L,0,3.0,BR,.0);b.box(0,L,-.9,0,3.0,3.3,'nt_cream','n')
        m=2*n
        for i in range(m+1):
            x=.0+(L-.3)*i/m;b.box(x,x+.3,-.25,0,0,3.0,'nt_cream','nbt')
            if i<m and lv>=0:
                a,c=x+.45,x+(L-.3)/m-.15
                if i%5==2:Q(b,a,c,0,2.6,'nt_black',-.02)
                elif i%5==4:b.box(a,c,-.03,0,0,1.1,'nt_granite','nb')
                else:Q(b,a,c,1.25,2.6,'glass_b',-.03);b.box(a,c,-.03,0,0,1.05,'nt_granite','nb');[Q(b,a+(c-a)*j/6-.03,a+(c-a)*j/6+.03,1.25,2.6,'nt_cream',-.05) for j in range(7)] if lv>0 else 0;Q(b,a,c,1.9,1.97,'nt_cream',-.052)
        rail(b,0,L,-.85,3.3,1.05,'steel',lv,.16)
    b.face([(1.9,y0,3.3),(1.9,y1,3.3),(x0,y1,3.3),(x0,y0,3.3)],'conc')
    for r in range(rows):
        xa,xb,z=x0-r*rx,x0-(r+1)*rx,zf+(r+1)*rz
        if lv>=0:b.face([(xa,y0,z-rz),(xa,y1,z-rz),(xa,y1,z),(xa,y0,z)],'conc');top(b,xb,xa,y0,y1,z,'conc')
    zb=zf+rows*rz;xb=x0-rows*rx
    if lv<0:b.face([(x0,y0,zf),(x0,y1,zf),(xb,y1,zb),(xb,y0,zb)],'conc')
    b.face([(xb,y0,zb),(xb,y1,zb),(-7.9,y1,zb),(-7.9,y0,zb)],'conc')
    with b.at(-7.9,y1,0,-90):
        L=y1-y0;Q(b,0,L,0,zb+.9,BR);b.box(0,L,-.05,0,3.0,3.4,'nt_cream','n');b.box(0,L,0,.2,zb-.05,zb+.9,BR,'sb')
        if lv>=0:
            for i in range(n):x=L*(i+.5)/n;Q(b,x-1.6,x+1.6,1.2,2.6,'glass',-.02);Q(b,x-1.6,x+1.6,4.2,5.8,'glass',-.02)
    for y,sg in((y0,1),(y1,-1)):
        f=[(-7.9,y,0),(1.9,y,0),(1.9,y,3.3),(x0,y,3.3),(xb,y,zb),(-7.9,y,zb+.9)];b.fill(f if sg>0 else f[::-1],BR)
    # seats: blue - yellow - red centre - yellow - blue
    def col(t):return 'nt_seatr' if abs(t-.5)<.06 else 'nt_seaty' if abs(t-.5)<.2 else 'nt_seatb'
    blocks=n
    for i in range(blocks):
        a,c=y0+1+d*i+.7,y0+1+d*(i+1)-.7;m=col((i+.5)/blocks)
        if i==11:continue
        if lv<0:b.face([(x0-.1,a,zf+.75),(x0-.1,c,zf+.75),(xb+.1,c,zb+.45),(xb+.1,a,zb+.45)],m);continue
        for r in range(rows):
            x,z=x0-r*rx-.42,zf+(r+1)*rz
            if lv<1:b.face([(x+.25,a,z+.42),(x+.25,c,z+.42),(x-.2,c,z+.42),(x-.2,a,z+.42)],m);b.face([(x-.2,a,z+.42),(x-.2,c,z+.42),(x-.28,c,z+.8),(x-.28,a,z+.8)],m);continue
            k=int((c-a)/.5)
            for j in range(k):
                ya=a+j*.5;yb_=ya+.44;b.face([(x+.25,ya,z+.44),(x+.25,yb_,z+.44),(x-.38,yb_,z+.38),(x-.38,ya,z+.38)],m);b.face([(x-.2,ya,z+.40),(x-.2,yb_,z+.40),(x-.3,yb_,z+.80),(x-.3,ya,z+.80)],m);b.face([(x+.25,ya,z+.32),(x+.25,yb_,z+.32),(x+.25,yb_,z+.44),(x+.25,ya,z+.44)],m)
                if lv>1:b.face([(x-.3,yb_,z+.4),(x-.3,ya,z+.4),(x-.3,ya,z+.8),(x-.3,yb_,z+.8)],m)
        if lv>0:   # aisle steps
            for r in range(rows):xa,z=x0-r*rx,zf+r*rz;b.box(xa-.0,xa+.36,c+.1,c+1.3,z,z+.2,'nt_cream','bw')
    a=y0+1+d*11;b.box(-4.2,-.6,a+.8,a+d-.8,zf,zf+4.0,BR,'b');b.box(-4.4,-.3,a+.6,a+d-.6,zf+4.0,zf+4.25,'nt_cream','');
    with b.at(-.6,a+.8,0,90):Q(b,.3,d-1.9,zf+1.6,zf+3.6,'glass',-.02)
    # umbrellas
    K='nt_truss';xc,xf,xk=-3.6,5.6,-8.6;zt,zr,zl=12.6,9.3,8.0
    def edgez(x):t=(x-xc)/(xf-xc);return 9.2+3.6*t-1.0*t*(t-1)*1.2 if t>=0 else 9.2+(xc-x)*.12
    for i in range(n+1):   # curved lattice trusses between the umbrellas, on pairs of posts
        y=y0+1+d*i;m=8 if lv>0 else 3
        P=[(xk+(xf-xk)*j/m,edgez(xk+(xf-xk)*j/m)) for j in range(m+1)]
        if lv>=0:
            for (a,za),(c,zc) in zip(P,P[1:]):
                b.tube((a,y,za),(c,y,zc),.09,K,6)
                da=.55*max(0,1-abs(a-xc)/8.5);dc=.55*max(0,1-abs(c-xc)/8.5);b.tube((a,y,za-da-.1),(c,y,zc-dc-.1),.07,K,5)
                if lv>0:b.tube((a,y,za-da-.1),(c,y,zc),.035,K,4)
        for x in(xc,xc-2.4):b.tube((x,y,zf+.5),(x,y,edgez(x)-.1),.15,K,10 if lv>0 else 5)
    if lv>=0:
        for i in range(n):
            ya,yc=y0+1+d*i,y0+1+d*(i+1);ym_=(ya+yc)/2
            for x,z in((xf-2.6,edgez(xf-2.6)-.25),(xc,zl-.3)):b.tube((x,ya,z),(x,yc,z),.07,K,6)
            b.tube((xc,ya,zl-1.3),(xc,ym_,zl-.3),.06,K,5);b.tube((xc,yc,zl-1.3),(xc,ym_,zl-.3),.06,K,5)
            if lv>0 and i%3==1:b.box(xf-2.3,xf-1.9,ym_-.8,ym_+.8,edgez(xf-2.6)-.75,edgez(xf-2.6)-.35,'nt_pale','')
    mm=6 if lv>0 else 3 if lv==0 else 2;rr=5 if lv>0 else 3 if lv==0 else 1
    for i in range(n):
        ya,yc=y0+1+d*i,y0+1+d*(i+1);ym_=(ya+yc)/2;xl=xc+1.2;P=[]
        for j in range(mm):x=xk+(xf-xk)*j/mm;P.append((x,ya,edgez(x)))
        for j in range(mm):t=j/mm;q=4*t*(1-t);P.append((xf-1.0*q,ya+(yc-ya)*t,edgez(xf)-1.0*q))
        for j in range(mm):x=xf-(xf-xk)*j/mm;P.append((x,yc,edgez(x)))
        for j in range(mm):t=j/mm;q=4*t*(1-t);P.append((xk+.7*q,yc-(yc-ya)*t,edgez(xk)-.4*q))
        G=lambda p,t:(xl+(p[0]-xl)*(.05+.95*t),ym_+(p[1]-ym_)*(.05+.95*t),zl+(p[2]-zl)*t**.62)
        for k in range(rr):
            t0,t1=k/rr,(k+1)/rr
            for u,v in zip(P,P[1:]+P[:1]):
                f=[G(u,t0),G(u,t1),G(v,t1),G(v,t0)];b.face(f,'nt_membrane',smooth=True);b.face([(p[0],p[1],p[2]-.03) for p in f][::-1],'nt_membrane',smooth=True)
        if lv>0:b.lathe([(.55,zl-.18),(.6,zl-.02),(.5,zl+.05)],K,12,xl,ym_)
def tent(s):  # basketball hall: white membrane gable, ridge E-W, glazed low walls (sat; walls inferred)
    b,lv=s.b,s.lv;x0,x1,y0,y1=-14.5,21.9,-19.7,13.2;ym=(y0+y1)/2;ze,zr=6.0,9.6;M='nt_membrane'
    for a,c,za,zc in((y0-.5,ym,ze-.1,zr),(ym,y1+.5,zr,ze-.1)):b.face([(x0-.4,a,za),(x1+.4,a,za),(x1+.4,c,zc),(x0-.4,c,zc)],M);b.face([(x0-.4,c,zc-.08),(x1+.4,c,zc-.08),(x1+.4,a,za-.08),(x0-.4,a,za-.08)],M);y,z_,o=(a,za,1) if za<zc else (c,zc,-1);b.face([(x0-.4,y,z_-.08),(x1+.4,y,z_-.08),(x1+.4,y,z_),(x0-.4,y,z_)][::o],M);b.face([(x0-.4,c,zc-.08),(x0-.4,a,za-.08),(x0-.4,a,za),(x0-.4,c,zc)],M);b.face([(x1+.4,a,za-.08),(x1+.4,c,zc-.08),(x1+.4,c,zc),(x1+.4,a,za)],M)
    for p,r,L in edges(rect4(x0,x1,y0,y1)):
        with edge(b,p,r):
            Q(b,0,L,0,1.0,RB);Q(b,0,L,1.0,3.6,'nt_glass2');Q(b,0,L,3.6,ze,M);n=round(L/4)
            if side(p,r) in'ew':b.face([(0,0,ze),(L,0,ze),(L/2,0,zr)],M)
            if lv>=0:
                for i in range(n+1):x=min(max(.12,L*i/n),L-.12);b.box(x-.12,x+.12,-.12,0,0,ze,'steel','nb')
                if lv>0:
                    for i in range(3*n):x=L*(i+.5)/(3*n);b.box(x-.03,x+.03,-.05,0,1.0,3.6,'nt_white','nbt')
    if lv>=0:
        for i in range(1,9):x=x0+(x1-x0)*i/9;[b.face([(x-.05,a,za+.03),(x+.05,a,za+.03),(x+.05,c,zc+.03),(x-.05,c,zc+.03)],'nt_pale') for a,c,za,zc in((y0-.5,ym,ze-.1,zr),(ym,y1+.5,zr,ze-.1))]
def qingyan(s):   # 清晏楼 canteen + lecture hall: beige metal roof, white box, dark service strip (sat); brick walls as in phys_001
    b,lv=s.b,s.lv;S=sty(W2,w=3.0,h=2.2,cols=4,fr='nt_black')
    z=school(s,rect4(-18.2,20.5,-20.2,8.5),3,4.2,.4,4.6,S,.9,roof_='nt_beigeroof',acp=0,blank='n',hid=[(rect4(20.5,37.2,-20.2,22.3),0,14),(rect4(-18.2,8,8.5,19.5),0,16)])
    school(s,rect4(20.5,37.2,-20.2,22.3),3,4.0,.4,4.4,S,.9,acp=0,blank='w');z2=school(s,rect4(-18.2,8,8.5,19.5),3,4.9,.4,4.6,S,.9,roof_='nt_white',acp=0,mat=WH,band=False,blank='s')
    school(s,rect4(8,20.5,8.5,16),1,4.2,.4,4.6,S,.8,acp=0,blank='sew')
    if lv>=0:
        s.head(23,30,8,15,12.4,3.0,'nt_pale');plant(s,rect4(21,37,-19,6),12.4,12)
        for i in range(1,13):x=-18.2+38.7*i/13;b.box(x-.04,x+.04,-19.5,8,z+.02,z+.08,'nt_beige','b')
        with b.at(-4,-20.2,0,0):b.box(-4,4,-2.6,0,3.6,3.9,'nt_black','n');Q(b,-3.2,3.2,.4,3.5,'nt_glass2',-.03)
def solarblock(s):
    z=school(s,[(-30.9,-9.5),(25.8,-9.5),(25.8,4.3),(20.6,4.3),(20.6,10.2),(-30.9,10.2)],4,3.5,.4,3.6,W3,.8,mat=DB);solarrows(s.b,-28,16,-8,9,z,s.lv,3.0) if s.lv>=0 else s.b.face([(-28,-8,z+.6),(16,-8,z+.6),(16,9,z+.8),(-28,9,z+.8)],'solar')
# ---- 国际部: published 5 F, 20.0 m; photo 清華大學附屬中學 (right): notched brick wall, dark stair strip
def guojibu(s):
    b,lv,rng=s.b,s.lv,s.rng;H=3.75;D=sty(W2,w=2.6,h=2.0,cols=3,rows=2,fr='nt_black',sm=None)
    q=[(-36,-24.4),(39.9,-24.4),(39.9,24.9),(16.8,24.9),(16.8,-2.7),(-29.1,-2.7),(-29.1,-10.1),(-36,-10.1)];st=[H]*5
    def ops(sd,k,L,p):
        if L<9:return []
        if sd=='w' and L<16:return [(L*.62,.7,.95,H-.75,sty(D,cols=1,rows=3))]+([(L*.25,.9,.55,.55,SQ)] if k else [])
        return [(x,.95,2.6,2.05,D) for x in rowc(L,4.8,1.2)]
    z=skin(s,q,0,st,DB,ops,.45,'nt_granite');flat(s,q,z,'nt_pale',.9,WH,DB,.25,.06,.3);plant(s,[(-20,-22),(38,-22),(38,-4),(-20,-4)],z,8)
    for p,r,L in edges(q):
        if L<9 or lv<0:continue
        with edge(b,p,r):   # brick parapet bands standing proud under each window, condenser beside it
            if side(p,r)=='w' and L<16:continue
            for x in rowc(L,4.8,1.2):
                for k in range(5):
                    zz=.45+k*H;b.box(x-1.75,x+1.75,-.55,0,zz-.55 if k else 0,zz+.85,DB,'n' if k else 'nb');top(b,x-1.75,x+1.75,-.55,0,zz+.852,'nt_grey');acu(b,x-1.3 if x<L/2 else x+1.3,zz+.92,lv,-.02)
    s.head(28,35,8,16,z,3.2,DB)
    # one-storey gate lodge with a white fascia, west end
    b.box(-37.6,-28.4,-30.4,-25.2,0,3.0,DB,'bt');b.box(-38.6,-27.9,-31.3,-24.6,3.0,3.5,WH,'')
    with b.at(-37.6,-30.4,0,0):
        for x in(2.6,6.6):Q(b,x-.95,x+.95,.95,2.75,'glass',-.02);b.box(x-1,x+1,-.06,0,.85,.95,WH,'n');b.box(x-.03,x+.03,-.05,-.02,.95,2.75,WH,'n') if lv>0 else 0
SPEC.update({453690524:huashi,453690540:shuimu,1316917843:huayang,1316913394:chengzhi,453690544:offices,453690538:block538,1316913387:dormblock,1316917845:gateblock(3),1316917846:gateblock(5),1316917847:plainblock(3,h=3.6,roof_='nt_white'),1316917848:plainblock(3,h=3.5),1316913395:musichall,1316913393:gatehouse,1316913386:gym,453690534:stand,453690532:tent,1059162680:qingyan,1059162681:solarblock,915707512:guojibu})
#==4=/
#==5==
# ------------------------------------------------------------------ 北园 staff canteen: photos 北园.jpg (glass porch), 清華大學食堂_北園.jpg (second door)
def beiyuan(s):
    b,lv,rng=s.b,s.lv,s.rng;M='nt_mauve';x0,x1,y0,y1=-9.2,13.8,-12.5,8.3;h=3.75;SH='nt_shed';D=.62;ST=sty(W2,w=1.5,h=1.9,cols=2,rows=1,sm=None)
    q=rect4(x0,x1,y0,y1);H=dict(s=[(x,1.0,1.5,1.9,ST) for x in(2.2,14.6,18.6)],w=[],n=[(x,1.2,1.5,1.7,ST) for x in(3,7,11.5,16,20)],e=[(x,1.2,1.5,1.7,ST) for x in(3,7.5,12,17)])
    skin(s,q,0,[h],M,lambda sd,k,L,p:H[sd],0,M);top(b,x0,x1,y0,y1,h+.72,'roof_dark')
    # metal mansard skirt with standing ribs, upstand ring behind it
    b.sweep(q,[(0,h),(.75,h-.02),(.78,h-.02),(.78,h+.16),(-.55,h+1.0),(-.55,h+1.25),(-.75,h+1.25),(-.75,h+.7)],'nt_grey',True);b.sweep(q,[(.80,h+.155),(-.54,h+1.01)],'nt_bronze',True);b.sweep(q,[(-.54,h+1.01),(-.54,h+1.3),(-.8,h+1.3),(-.8,h+.72)],'nt_black',True)
    if lv>0:
        for p,r,L in edges(q):
            with edge(b,p,r):
                n=int((L-1.6)/.34)
                for i in range(n+1):
                    x=.8+i*.34;b.face([(x,-.80,h+.17),(x+.05,-.80,h+.17),(x+.05,.54,h+1.03),(x,.54,h+1.03)],'nt_brown');b.face([(x+.05,-.80,h+.17),(x+.05,.54,h+1.03),(x+.05,.54,h+1.09),(x+.05,-.80,h+.23)],'nt_bronze');b.face([(x,-.80,h+.23),(x,.54,h+1.09),(x,.54,h+1.03),(x,-.80,h+.17)],'nt_bronze');b.face([(x,-.80,h+.23),(x+.05,-.80,h+.23),(x+.05,.54,h+1.09),(x,.54,h+1.09)],'nt_bronze')
    # corner fins with stepped corbels (photo: left of the porch)
    if lv>=0:
        for x in(x0,x1-.55):
            for z,d in((3.0,.35),(3.25,.6),(3.5,.95)):b.box(x,x+.55,y0-d,y0,z,z+.25,M,'n')
            b.face([(x,y0-.95,3.75),(x+.55,y0-.95,3.75),(x+.55,y0+.4,5.2),(x,y0+.4,5.2)],M);b.face([(x,y0,3.75),(x,y0-.95,3.75),(x,y0+.4,5.2)][::-1],M);b.face([(x+.55,y0-.95,3.75),(x+.55,y0,3.75),(x+.55,y0+.4,5.2)],M);b.face([(x+.55,y0+.4,3.7),(x,y0+.4,3.7),(x,y0+.4,5.2),(x+.55,y0+.4,5.2)],M);b.box(x,x+.55,y0-.18,y0,0,3.0,M,'n')
    # glass porch 4.6 x 2.6, grey metal fascia, 4 granite steps, two ramps
    with b.at(-3.4,y0,0,0):
        w=2.35;d=2.6;F='alu_grey';G='nt_glass2'
        for p,r in(((-w,-d),(w,-d)),((w,-d),(w,0)),((-w,0),(-w,-d))):
            with edge(b,p,r):
                L=math.dist(p,r);Q(b,0,L,D,3.55,G,-.02)
                V=[0,.62,1.5,2.35,3.2,4.08,4.7] if L>3 else [0,L/2,L]
                if lv>=0:
                    for v in V:a=min(max(0,v-.04),L-.08);b.box(a,a+.08,-.07,.02,D,3.55,F,'nbt')
                    for zz in(D,2.72,3.47):b.box(0,L,-.065,-.0,zz,zz+.08,F,'n')
                    if L>3:
                        b.box(0,L,-.03,-.021,D+1.15,D+1.27,'nt_purple','n')
                        if lv>0:
                            for v in(1.42,2.28,2.43,3.28):b.box(v-.02,v+.02,-.13,-.08,D+.75,D+1.65,'steel','')
        b.box(-w-.15,w+.15,-d-.22,0,3.55,4.1,F,'n');text(b,'北园',0,-d-.22,3.63,.42,'gold','/System/Library/Fonts/STHeiti Medium.ttc' if lv>=0 else '/System/Library/Fonts/STHeiti Medium.ttc',.05,1.25) if lv>=0 else 0
        b.box(-w,w,-d,0,0,D,'nt_granite','nb')
        for i in range(4):b.box(-w-.1,1.55,-d-.1-.34*(4-i),-d,i*.155,(i+1)*.155-.04,'nt_grandark','nb');b.box(-w-.12,1.56,-d-.14-.34*(4-i),-d,(i+1)*.155-.04,(i+1)*.155,'nt_granite','n')
        b.face([(1.75,-d-5.6,0.02),(3.2,-d-5.6,0.02),(3.2,-d,D),(1.75,-d,D)],'nt_granite');b.face([(3.2,-d-5.6,0),(3.2,-d,0),(3.2,-d,D)],'nt_granite');b.face([(1.75,-d,0),(1.75,-d-5.6,0),(1.75,-d,D)],'nt_granite');b.box(1.55,3.2,-d,0,0,D,'nt_granite','nb')
        if lv>=0:
            for x in(-w-.05,1.62):
                b.tube((x,-d-1.6,.95),(x,-d-.1,1.55),.03,'steel',6);b.tube((x,-d-.1,1.55),(x,-d+.1,1.55),.03,'steel',6)
                for i in range(8 if lv>0 else 2):t=i/(7 if lv>0 else 1);b.tube((x,-d-1.6+1.5*t,.02+.55*t),(x,-d-1.6+1.5*t,.95+.6*t),.018,'steel',5)
            for x in(1.85,3.12):
                b.tube((x,-d-5.6,.98),(x,-d,1.62),.03,'steel',6);n=24 if lv>0 else 4
                for i in range(n+1):t=i/n;b.tube((x,-d-5.6+5.6*t,.02+D*t),(x,-d-5.6+5.6*t,.98+.62*t),.014,'steel',4)
    # second door on the west side with chamfered dark steps, bay windows left and right
    with b.at(x0,y1,0,-90):
        c=9.6;Q(b,c-1.15,c+1.15,.55,3.0,'nt_glass2',-.02)
        if lv>=0:
            for x in(-1.15,-.78,0,.78,1.11):b.box(c+x-.0,c+x+.05,-.07,-.02,.55,3.0,'alu_grey','nb')
            for z in(.55,2.45,2.95):b.box(c-1.15,c+1.15,-.065,-.02,z,z+.06,'alu_grey','n')
            b.box(c-1.15,c+1.15,-.03,-.02,1.75,1.86,'nt_purple','n');b.box(c-1.5,c+1.5,-.22,0,3.0,3.22,M,'n');text(b,'北园',c,0,3.28,.42,'gold','/System/Library/Fonts/STHeiti Medium.ttc',.05,1.35)
            for e in(-1,1):b.box(c+e*1.95-.22,c+e*1.95+.22,-.35,0,.55,h,M,'nbt');b.box(c+e*2.6-.35,c+e*2.6+.35,-1.3,0,0,.7,'nt_black','nb')
        for k,(r,z) in enumerate(((1.75,.18),(1.4,.36),(1.05,.54))):
            o=[(c-2.3-.1*(2-k),0),(c-2.3-.1*(2-k),-r+.6),(c-1.6-.1*(2-k),-r),(c+1.6+.1*(2-k),-r),(c+2.3+.1*(2-k),-r+.6),(c+2.3+.1*(2-k),0)];b.prism(o,0,z,'nt_black')
        for x in(3.0,5.8,13.6,17.0):
            o=[(x-1.1,0),(x-.75,-.55),(x+.75,-.55),(x+1.1,0)]
            for a,z_,m in((0.75,1.2,M),(3.05,3.3,M)):b.prism(o,a,z_,m,True,True)
            for p,r in zip(o,o[1:]):
                with edge(b,p,r):
                    L=math.dist(p,r)
                    if lv>=0:window(b,rect(0,L,1.2,3.05),.0,'frame_white',3 if L>1 else 1,2,.07,.05,glass='nt_glass2')
                    else:Q(b,0,L,1.2,3.05,'nt_glass2')
        pipe(b,c+2.75,.7,h,lv,'nt_grey')
    plant(s,q,h+.75,4)
# ---- 底商: two-storey shop row to the west road (roof from the satellite; shopfronts inferred)
def shops(s):
    b,lv,rng=s.b,s.lv,s.rng;q=rect4(-7.8,11.7,-54.4,36.2);z=7.6;SG=['redpaint','nt_seatb','nt_door','nt_purple','nt_orangered','nt_white','nt_seaty'];names=['水果蔬菜','便利店','洗衣','药店','理发','打印社','面馆','小吃','五金','眼镜','鲜花','超市','修车']
    H=dict(e=lambda L:[(x,1.0,1.7,1.7,W2) for x in rowc(L,4.5)],n=lambda L:[(x,1.0,1.7,1.7,W2) for x in rowc(L,4.5)],s=lambda L:[(x,1.0,1.7,1.7,W2) for x in rowc(L,4.5)])
    skin(s,q,0,[4.1,3.5],'nt_beige',lambda sd,k,L,p:H[sd](L) if sd!='w' else ([(x,.8,4.2,1.9,sty(W2,cols=4)) for x in rowc(L,6.0)] if k else []),0,'nt_grey');flat(s,q,z,'roof_dark',.8,'nt_brown','nt_beige',.25,.08,.3)
    with b.at(-7.8,36.2,0,-90):
        X=rowc(90.6,6.0)
        for i,x in enumerate(X):
            Q(b,x-2.6,x+2.6,.15,2.9,'nt_glass2',-.02);m=SG[(i*3+i//4)%len(SG)];b.box(x-2.85,x+2.85,-.35,0,2.95,3.85,m,'n')
            if lv>=0:
                for d in(-2.6,-1.3,-.5,.5,1.4,2.52):b.box(x+d,x+d+.08,-.07,-.02,.15,2.9,'alu_grey','nb')
                b.box(x-2.6,x+2.6,-.07,-.02,2.3,2.38,'alu_grey','n');text(b,names[i%len(names)],x,-.35,3.12,.55,'nt_sign' if m not in('nt_white','nt_seaty') else 'redpaint','/System/Library/Fonts/STHeiti Medium.ttc',.05,1.2);b.box(x-1.3,x+1.3,-1.0,0,0,.15,'conc','nb')
            b.box(x+2.85,x+3.17,-.12,0,0,z-.2,'nt_brown','nb') if i<len(X)-1 else 0
            if lv>0:acu(b,x+rng.choice((-2.6,2.6)),4.2,lv,-.12)
    plant(s,q,z,12)
# ---- plain service buildings. All storeys and elevations inferred, roofs and heights from the satellite and its shadows
def mono(z,m,rm,q=None,S=None,bay=4.0,ph=.35,doors=(),slope=0,ax='x',base='nt_grey',sill=1.1,n=1,ops=None,vents=0):
    """hall with flat or gable roof; doors [(side,pos 0-1,w,h)]"""
    def f(s):
        b,lv=s.b,s.lv;SS=S or sty(W2,w=1.8,h=1.5);X=[p[0] for p in s.fp];Y=[p[1] for p in s.fp];o=q or rect4(min(X),max(X),min(Y),max(Y));H=z/n
        def op(sd,k,L,p):
            O=[(x,sill,min(SS['w'],L*.6),min(SS['h'],H-sill-.35),SS) for x in rowc(L,bay)] if L>3 else []
            return [w for w in O if k or not any(d[0]==sd and abs(w[0]-d[1]*L)<d[2]/2+w[2]/2+.1 for d in doors)]
        skin(s,o,0,[H]*n,m,op,0 if n==1 else .3,base)
        zt=z if n==1 else z+.3
        if slope:
            x0,x1,y0,y1=min(p[0] for p in o),max(p[0] for p in o),min(p[1] for p in o),max(p[1] for p in o);e=.35
            if ax=='x':
                c=(y0+y1)/2;r=(c-y0)*slope;d=e*slope;A=[[(x0-e,y0-e,zt-d),(x1+e,y0-e,zt-d),(x1+e,c,zt+r),(x0-e,c,zt+r)],[(x1+e,y1+e,zt-d),(x0-e,y1+e,zt-d),(x0-e,c,zt+r),(x1+e,c,zt+r)]];b.face([(x0,y1,zt),(x0,y0,zt),(x0,c,zt+r)],m);b.face([(x1,y0,zt),(x1,y1,zt),(x1,c,zt+r)],m)
            else:
                c=(x0+x1)/2;r=(c-x0)*slope;d=e*slope;A=[[(x0-e,y1+e,zt-d),(x0-e,y0-e,zt-d),(c,y0-e,zt+r),(c,y1+e,zt+r)],[(x1+e,y0-e,zt-d),(x1+e,y1+e,zt-d),(c,y1+e,zt+r),(c,y0-e,zt+r)]];b.face([(x0,y0,zt),(x1,y0,zt),(c,y0,zt+r)],m);b.face([(x1,y1,zt),(x0,y1,zt),(c,y1,zt+r)],m)
            for g in A:
                g=[(p[0],p[1],p[2]+.1) for p in g];b.face(g,rm);b.face([(p[0],p[1],p[2]-.1) for p in g][::-1],'nt_shed')
                for u,v in zip(g,g[1:]):b.face([(u[0],u[1],u[2]-.1),(v[0],v[1],v[2]-.1),v,u],rm) if u[2]<v[2]+9 and lv>=0 else 0
                if lv>0:
                    N=int(math.dist(g[0],g[1])/.9)
                    for i in range(1,N):
                        t=i/N;P=[g[0][k]+(g[1][k]-g[0][k])*t for k in range(3)];R_=[g[3][k]+(g[2][k]-g[3][k])*t for k in range(3)];U=[(g[1][k]-g[0][k])/math.dist(g[0],g[1])*.05 for k in range(3)]
                        b.face([(P[0],P[1],P[2]+.05),(P[0]+U[0],P[1]+U[1],P[2]+.05),(R_[0]+U[0],R_[1]+U[1],R_[2]+.05),(R_[0],R_[1],R_[2]+.05)],'nt_shed' if rm!='nt_shed' else 'nt_grey');b.face([tuple(P),(P[0]+U[0],P[1]+U[1],P[2]),(P[0]+U[0],P[1]+U[1],P[2]+.05),(P[0],P[1],P[2]+.05)],'nt_shed' if rm!='nt_shed' else 'nt_grey')
        else:flat(s,o,zt,rm,ph,'conc',m,.2,.05,.15);plant(s,o,zt,vents) if vents else 0
        for sd,t,w,h in doors:
            for p,r,L in edges(o):
                if side(p,r)==sd and L>w+1:
                    with edge(b,p,r):
                        x=L*t;b.box(x-w/2-.08,x+w/2+.08,-.06,0,0,h+.08,'nt_shed','nb');Q(b,x-w/2,x+w/2,.02,h,'nt_door' if w<2 else 'nt_shed',-.075)
                        if lv>0:
                            for i in range(1,int(h/.4)):b.box(x-w/2,x+w/2,-.085,-.075,i*.4,i*.4+.02,'nt_grey','n') if w>=2 else 0
                    break
        return zt
    return f
def multi(*F):
    def f(s):
        for g in F:g(s)
    return f
def bath(s):
    b,lv=s.b,s.lv;SM=sty(W2,w=2.4,h=.9,cols=3,rows=1,sm='conc');G='nt_grey'
    mono(7.2,'nt_pale','roof_mid',rect4(-33.1,-5.7,-22.6,-1.2),SM,4.4,.7,[('s',.3,2.6,2.6),('s',.7,2.6,2.6)],n=2,sill=1.9,vents=7)(s)
    mono(4.5,'nt_pale','roof_mid',rect4(-5.6,15.8,-22.5,-1.35),SM,4.4,.5,[('s',.5,1.5,2.3)],sill=2.4,vents=4)(s);mono(4.2,G,'nt_shed',rect4(-33.1,-5.75,-1.1,7.2),SM,4.6,.4,[('n',.3,1.4,2.2)],sill=2.3)(s)
    mono(4.0,G,'nt_metal',rect4(9.2,30.7,1.1,11.8),SM,4.6,0,[('n',.6,3,2.8)],.12,'x',sill=2.2)(s)
    with b.at(-33.1,-22.6,0,0):   # canopy and name over the two doors
        L=27.4;b.box(6,21.5,-1.6,0,2.9,3.1,'nt_white','n');b.box(6,21.5,-1.65,-1.6,2.75,3.35,'nt_purple','n')
        if lv>=0:text(b,'北区浴室',13.7,0,4.0,.8,'redpaint','/System/Library/Fonts/STHeiti Medium.ttc',.06,1.3);b.box(6,21.5,-1.7,0,0,.12,'conc','nb')
    if lv>=0:
        for x in(-28,-22,-16):b.cyl(1.0,7.6,10.0,'alu_grey',x,-6,16);b.box(x-1.1,x+1.1,-7.1,-4.9,7.52,7.65,'nt_shed','')
        solarrows(b,-31,-8,-21,-9,7.55,lv,2.8)
def leaf(s):   # low-carbon lab: white-roofed hall with a clerestory row
    mono(8.0,'nt_pale','nt_white',rect4(-8.6,12.9,-7.7,5.1),sty(W2,w=2.6,h=1.7,cols=3,fr='nt_black'),3.6,.7,[('s',.5,3.2,3.2)],n=2,sill=1.2,vents=5)(s)
    b=s.b
    if s.lv>=0:text(b,'低碳能源实验室',2.1,-7.7,7.85,.55,'nt_purple','/System/Library/Fonts/STHeiti Medium.ttc',.05,1.15);b.box(-.4,4.6,-9.2,-7.7,3.6,3.75,'nt_shed','n')
def boiler(s):
    b,lv=s.b,s.lv;mono(15.0,'redbrick','roof_mid',rect4(-7.1,10.7,-11.1,7.35),sty(W2,w=1.6,h=2.4,cols=2,rows=3),3.4,.8,[('s',.3,3.4,3.6)],n=3,sill=1.4,vents=5)(s)
    b.box(-3,3,-6,0,15.3,18.6,'redbrick','b');top(b,-3,3,-6,0,18.62,'roof_dark')
    if lv>=0:
        for x in(6.5,8.6):b.tube((x,4.5,15.3),(x,4.5,24.0),.45,'steel',14);b.lathe([(.5,20),(.5,20.2)],'iron',14,x,4.5);b.lathe([(.5,23.8),(.5,24.05),(.3,24.05)],'iron',14,x,4.5)
        with b.at(10.7,-11.1,0,90):
            if lv>0:
                for k in range(5):z=2.9*(k+1);b.box(2,6,-1.0,0,z-.06,z,'iron','n');rail(b,2,6,-1.0,z,1.0,'iron',1,.2,False)
def longhall(s):  # 453690527 hall with roof-light strips
    b=s.b;mono(8.2,'redbrick','nt_shed',None,sty(W2,w=2.2,h=2.6,cols=3,rows=3),4.4,0,[('w',.5,3.6,4.0),('s',.5,3.6,4.0)],.16,'y',sill=2.2)(s);r=9.45*.16
    if s.lv>=0:
        for i in range(8):y=-21+i*4.7;[b.face([(1.85+e*2.0,y,8.2+r-2.0*.16+.17),(1.85+e*7.6,y,8.2+r-7.6*.16+.17),(1.85+e*7.6,y+1.1,8.2+r-7.6*.16+.17),(1.85+e*2.0,y+1.1,8.2+r-2.0*.16+.17)][::e],'nt_white') for e in(1,-1)]
VEG=multi(mono(4.4,'nt_beige','nt_blueroof',None,sty(W2,w=2.4,h=1.5,cols=3),4.4,0,[('w',.25,3.4,2.9),('w',.6,3.4,2.9)],.18,'y',sill=1.2),lambda s:vegsign(s))
def vegsign(s):
    b,lv=s.b,s.lv
    with b.at(-5.35,18.0,0,-90):
        b.box(4,34,-1.5,0,3.0,3.12,'nt_blueroof','n');b.box(6,32,-.2,0,3.2,4.2,'nt_door','n')
        if lv>=0:text(b,'清华北区便民果蔬超市',19,-.2,3.38,.72,'nt_sign','/System/Library/Fonts/STHeiti Medium.ttc',.05,1.35)
from b_beiyuan import beiyuan as beiyuan2             # 北园, rebuilt from photographs: research/b_beiyuan.md
SPEC.update({451304710:beiyuan2,453690539:shops,915707513:bath,1061664025:mono(4.6,'nt_grey','nt_shed',None,sty(W2,w=1.8,h=1.3),4.4,.5,[('e',.4,3.4,3.2)],vents=5),226936383:leaf,453690527:longhall,
 453690528:mono(6.6,'redbrick','roof_mid',None,None,3.6,.6,[('s',.2,1.5,2.3),('s',.7,1.5,2.3)],n=2,vents=6),453690529:boiler,453690530:mono(8.4,'redbrick','nt_shed',None,sty(W2,w=2.0,h=2.0,cols=3),3.8,.7,[('s',.5,3.4,3.4)],n=2,vents=6),
 453690531:VEG,453690533:mono(4.6,'nt_beige','nt_blueroof',None,None,4.2,0,[('e',.3,3.2,3),('e',.7,3.2,3)],.18,'y'),453690535:mono(3.0,'redbrick','roof_mid',None,sty(W2,w=1.4,h=1.2),3.6,.3,[('s',.3,1.0,2.1)]),
 453690536:mono(4.6,'nt_grey','nt_blueroof',None,None,4.2,0,[('s',.3,3.2,3),('s',.75,3.2,3)],.18,'x'),453690537:mono(4.4,'redbrick','nt_shed',None,None,4.0,0,[('s',.4,2.8,2.8)],.15,'x')})
# ------------------------------------------------------------------ extra(): west gate of the high school, its court pieces, gate of the 附属实验学校 (world coordinates)
def ashlar(b,x0,x1,y0,y1,z0,z1,lv,seed,row=.62,ln=1.5):
    """rough stone block work: courses of cushions with small random offsets"""
    if lv<0:b.box(x0,x1,y0,y1,z0,z1,'nt_ash1','b');return
    b.box(x0+.06,x1-.06,y0+.06,y1-.06,z0,z1-.02,'nt_ash2','b');R=random.Random(seed);n=max(1,round((z1-z0)/row));h=(z1-z0)/n
    for (p,r) in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        with edge(b,p,r):
            L=math.dist(p,r)
            for k in range(n):
                x=0
                while x<L-.02:
                    w=min(L-x,ln*R.uniform(.5,1.15));w=L-x if L-x-w<.35 else w;d=R.uniform(.0,.13)
                    b.box(x+.012,x+w-.012,-d,.07,z0+k*h+.012,z0+(k+1)*h-.012,R.choice(('nt_ash1','nt_ash1','nt_ash2','nt_ash3')),'n');x+=w
    top(b,x0,x1,y0,y1,z1,'nt_ash1')
def foldgate(b,x0,x1,lv,h=1.55):
    """stainless folding gate along x"""
    n=int((x1-x0)/(.55 if lv>0 else 2.2));w=(x1-x0)/n
    for i in range(n+1):
        x=x0+i*w
        for y in(-.3,.3):b.box(x-.025,x+.025,y-.025,y+.025,.08,h,'steel','b')
        b.tube((x,-.3,h),(x,.3,h),.025,'steel',6) if lv>0 else 0
        if i<n and lv>0:
            for y in(-.3,.3):b.tube((x,y,.2),(x+w,y,h-.1),.014,'steel',4);b.tube((x+w,y,.2),(x,y,h-.1),.014,'steel',4)
    for y in(-.3,.3):b.box(x0,x1,y-.015,y+.015,.12,.17,'steel','');b.box(x0,x1,y-.015,y+.015,h-.06,h-.01,'steel','')
def schoolgate():
    b=B('north_fz_westgate');lv=LV
    ashlar(b,-439.1,-436.9,592.9,595.1,0,10.7,lv,5)
    with b.at(-439.1,594,0,-90):      # round gold emblem on the pylon, facing the road
        b.lathe([(0,0),(0,0)],'gold',3) if 0 else 0
        for r,y,m in((.80,-.10,'gold'),(.66,-.13,'nt_bronze'),(.60,-.15,'gold')):b.fill([(r*math.cos(t*math.pi/12),y,6.2+r*math.sin(t*math.pi/12)) for t in range(24)],m)
        if lv>=0:text(b,'清华',0,-.15,5.98,.5,'nt_brown',dep=.03)
    b.box(-439.5,-436.5,592.5,595.5,0,.35,'nt_granite','b')
    ashlar(b,-438.8,-437.2,574.4,584.1,0,2.7,lv,6,.9,2.4)
    with b.at(-438.8,584.1,0,-90):
        if lv>=0:text(b,'清华大学附属中学',4.85,-.06,.95,.92,'gold','/System/Library/Fonts/Supplemental/Songti.ttc',.10,1.1)
    with b.at(-438,584.2,0,90):foldgate(b,0,8.6,lv)
    b.box(-439.2,-436.8,565.2,567.4,0,2.7,'nt_brick','b') if 0 else 0
    # low walls with railings to both sides of the gate
    for y0,y1 in((595.6,611.0),(560.0,574.3)):
        with b.at(-438,y1,0,-90):
            L=y1-y0;b.box(0,L,-.15,.15,0,.6,DB,'b');b.box(0,L,-.2,.2,.6,.7,'nt_white','');n=max(1,round(L/3.6))
            for i in range(n+1):x=min(max(.22,L*i/n),L-.22);b.box(x-.22,x+.22,-.22,.22,0,2.2,DB,'b');b.box(x-.28,x+.28,-.28,.28,2.2,2.32,'nt_white','')
            rail(b,0,L,0,.7,1.3,'iron',lv,.15)
    return b.build()
def dougong():
    """white stone sculpture in the high school court: a split shaft carrying stacked bracket beams (fz_autumn3)"""
    b=B('north_fz_dougong');W='white'
    with b.at(-399,602,0,20):
        b.box(-1.6,1.6,-1.6,1.6,0,.3,'nt_granite','b')
        for e in(-1,1):b.box(e*.42-.32,e*.42+.32,-.55,.55,.3,2.6 if e<0 else 2.9,W,'b');b.box(e*.42-.28,e*.42+.28,-.45,.45,2.6 if e<0 else 2.9,4.35,W,'b')
        z=4.35
        for w,h,g in((.95,.32,.0),(1.35,.32,.1),(1.75,.34,.12)):b.box(-w,w,-.42,.42,z,z+h,W,'');b.box(-.42,.42,-w,w,z+.01,z+h-.01,W,'');z+=h+g
        b.box(-.36,.36,-.36,.36,4.4,z+.05,W,'bt')      # core that carries the beams
        b.box(-1.95,1.95,-.6,.6,z,z+.45,W,'');b.box(-.6,.6,-1.95,1.95,z+.01,z+.44,W,'')
        for r in(0,90,180,270):
            with b.at(0,0,0,r):b.box(-.3,.3,-2.0,-1.93,z-.05,z+.5,'nt_purple','n')
        z+=.45;b.box(-1.7,1.7,-1.7,1.7,z,z+.3,W,'');z+=.3
        for i in range(4):
            for j in range(4):
                if i in(0,3) or j in(0,3):x,y=-1.45+i*.967,-1.45+j*.967;b.box(x-.2,x+.2,y-.2,y+.2,z,z+.28,W,'b');b.box(x-.28,x+.28,y-.28,y+.28,z+.28,z+.55,W,'')
    return b.build()
def sundial():
    b=B('north_fz_sundial')
    with b.at(-401.5,620,0,0):
        b.box(-1.3,1.3,-1.3,1.3,0,.25,'nt_granite','b')
        P=[(1.0,.25),(1.02,.55),(.86,.75),(.66,1.2),(.58,1.75),(.60,2.05)];q=lambda r:rect4(-r,r,-r,r)
        for (r0,z0),(r1,z1) in zip(P,P[1:]):
            for i in range(4):a,c=q(r0)[i],q(r0)[(i+1)%4];d,e=q(r1)[(i+1)%4],q(r1)[i];b.face([(*a,z0),(*c,z0),(*d,z1),(*e,z1)],'white')
        b.box(-.72,.72,-.72,.72,2.05,2.3,'white','')
        if LV>=0:
            for r in(0,90,180,270):
                with b.at(0,0,0,r):
                    for e in(-1,1):b.ball(.13,e*.82,-.98,.45,'white',10);b.ball(.1,e*.5,-.66,1.95,'white',8)
                    b.fill([(.42*math.cos(t*math.pi/10),-.80,1.2+.5*math.sin(t*math.pi/10)) for t in range(20)],'nt_pale')
        n=V((0,-.64,.77));u=V((1,0,0));v=n.cross(u);c=V((0,0,2.72));K=28
        for d,s_ in((.06,1),(-.06,-1)):b.fill([tuple(c+n*d+(u*math.cos(t*2*math.pi/K)+v*math.sin(t*2*math.pi/K))*.52) for t in range(K)][::s_],'white')
        for t in range(K):A=[c+(u*math.cos(k*2*math.pi/K)+v*math.sin(k*2*math.pi/K))*.52 for k in(t,t+1)];b.face([tuple(A[0]-n*.06),tuple(A[1]-n*.06),tuple(A[1]+n*.06),tuple(A[0]+n*.06)],'white')
        b.tube(tuple(c-n*.35),tuple(c+n*.55),.012,'iron',6);b.box(-.16,.16,-.12,.12,2.3,2.5,'white','b')
    return b.build()
def expgate():
    """gate of 清华大学附属实验学校 beside building 915707512 (photo 清華大學附屬中學): brick piers with white caps, folding gate, slogan wall, vertical board"""
    b=B('north_syxx_gate')
    A=5.2
    def fence(x0,x1):
        L=x1-x0;n=max(1,round(L/3.0));b.box(x0,x1,-.13,.13,0,.7,DB,'b')
        for i in range(n+1):x=x0+(L-.5)*i/n;b.box(x,x+.5,-.25,.25,0,2.35,DB,'b');b.box(x-.06,x+.56,-.31,.31,2.35,2.5,'nt_pale','')
        rail(b,x0,x1,0,.75,1.35,'iron',LV,.14)
    with b.at(*world(915707512,-47.5,-29.0),0,A):
        for x in(0,9.0):b.box(x-.38,x+.38,-.38,.38,0,2.75,DB,'b');b.box(x-.48,x+.48,-.48,.48,2.75,2.95,'nt_pale','')
        with b.at(.4,0,0,0):foldgate(b,0,8.2,LV,1.75)
        fence(-6.2,-.4);b.box(8.82,9.18,-.46,-.39,.4,2.7,'nt_white','')
        if LV>0:vtext(b,'清华大学附属实验学校',9.0,-.46,2.64,.17,'ink',.02)
        with b.at(1.4,13,0,0):   # slogan wall inside the gate
            b.box(0,6.4,-.12,.12,0,2.5,'redpaint','b')
            for x in(-.3,6.7):b.box(x-.3,x+.3,-.3,.3,0,2.8,DB,'b');b.box(x-.38,x+.38,-.38,.38,2.8,2.95,'nt_pale','')
            if LV>=0:text(b,'身体好 学习好 工作好',3.2,-.12,1.2,.52,'nt_sign','/System/Library/Fonts/STHeiti Medium.ttc',.04,1.05)
    with b.at(*world(915707512,-37.9,-32.4),0,A):fence(0,46)
    return b.build()
def extra():return [schoolgate(),dougong(),sundial(),expgate()]
#==5=/
#--TAIL--
build=zone(SPEC,extra)
