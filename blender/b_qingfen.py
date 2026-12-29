"""清芬园 (central canteen, SUP Atelier + School of Architecture, 2015), rebuilt from the architects' plans, elevations and photos. Evidence and measures: research/b_qingfen.md.
qingfen(s) replaces the old function of z_dorms.py. Frame Q, levels and outlines come from patch_qingfen.py: origin at the south-west corner of the west wall, x along the south walls, y north, z = 0 before the west door.
The building stands on a slope: west street 0, east and south squares 2.6. The rest of the campus is flat, so the raised squares, banks, steps, mound and exit houses belong to this object."""
import os,sys,math,runpy
from zkit import *
from mathutils import Matrix
_P=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'patch_qingfen.py'))
globals().update({k:_P[k] for k in('Q_O','Q_A','QF_FP','QF_EXA','QF_EXB','QF_MOUND','QF_POSTS','QF_CURL','QF_WN','QF_G1','QF_G2','QF_G3','QF_FL','QF_SQ','qf_road','qf_pathn','qf_paths','qf_green','qf_h','qf_mz','qf_mwall','qf_south')})
PLAIN.update(q_hole=((.011,.007,.005),.95,0),q_latt=((.205,.098,.064),.9,0),q_fin=((.034,.035,.038),.55,.2),q_steel=((.046,.047,.051),.5,.3),q_beam=((.118,.125,.138),.45,.4),q_post=((.082,.068,.061),.5,.3),q_glass=((.36,.44,.54),.07,.72),q_glassd=((.15,.18,.215),.07,.65),q_louv=((.052,.046,.042),.6,.1),q_duct=((.36,.355,.33),.6,.2),q_rust=((.20,.135,.09),.85,0),q_bed=((.115,.088,.055),.95,0),q_roof=((.135,.14,.13),.9,0),q_rise=((.17,.17,.165),.85,0),q_frost=((.74,.78,.80),.35,0),q_bal=((.075,.083,.095),.12,.35),q_perf=((.075,.055,.048),.7,.1),q_cap=((.060,.062,.068),.5,.3),q_wall=((.47,.375,.265),.9,0),q_wallj=((.27,.21,.145),.95,0),
  q_wcap=((.43,.40,.345),.8,0),q_cwin=((.27,.275,.28),.4,.3),q_b3=((.48,.24,.19),.5,0),q_b2=((.32,.025,.10),.5,0),q_b1=((.075,.018,.045),.5,0),q_b0=((.022,.03,.13),.5,0),q_sign=((.78,.77,.73),.4,.2),q_boardr=((.33,.03,.08),.5,0),q_boardg=((.02,.26,.10),.5,0),q_rock=((.44,.41,.36),.9,0),q_yel=((.62,.36,.02),.5,0),q_blk=((.015,.015,.016),.6,0),q_pole=((.235,.170,.115),.9,0),q_deck=((.40,.165,.055),.7,0),q_conc=((.31,.32,.315),.75,0),q_solar=((.015,.024,.05),.15,.2),q_sill=((.60,.58,.54),.8,0))
RB='qf_brick';SIZE.update(qf_brick=2,qf_latt=2,qf_block=1.6);HEI='/System/Library/Fonts/STHeiti Medium.ttc';LAT='/System/Library/Fonts/HelveticaNeue.ttc';LATB='/System/Library/Fonts/Supplemental/Arial Bold.ttf';TOP,LOW=19.05,16.57      # qf_brick: blender/b_qingfen_tex.py
SCAN='scan' in sys.argv                                   # lay_props.py looks for solid things: raised ground is not one
# ================================================================== small helpers (seg, op, reveal as in z_dorms)
def q4(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def op(x0,x1,z0,z1,f=None,far='glass'):return dict(x0=x0,x1=x1,z0=z0,z1=z1,f=f,far=far)
def seg(b,L,z0,z1,m,ops=(),x0=0):
    if L-x0<1e-3 or z1-z0<1e-3:return
    ops=[o for o in ops if o['x1']>x0+.01 and o['x0']<L-.01]
    if LV<0:
        q4(b,x0,L,z0,z1,0,m)
        for o in ops:
            if o.get('far'):q4(b,o['x0'],o['x1'],o['z0'],o['z1'],-.05,o['far'])
        return
    Z=sorted({z0,z1}|{min(max(o[k],z0),z1) for o in ops for k in('z0','z1')});rows=[]
    for a,c in zip(Z,Z[1:]):
        if c-a<1e-4:continue
        mid=(a+c)/2;h=sorted((max(o['x0'],x0),min(o['x1'],L)) for o in ops if o['z0']<mid<o['z1']);x=x0;s=[]
        for p,q in h:
            if p>x+1e-4:s.append((x,p))
            x=max(x,q)
        if x<L-1e-4:s.append((x,L))
        if rows and rows[-1][2]==s:rows[-1][1]=c
        else:rows.append([a,c,s])
    for a,c,s in rows:
        for p,q in s:q4(b,p,q,a,c,0,m)
    for o in ops:
        if o.get('f'):o['f'](b,o)
def reveal(b,o,d,m,sill=None):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    b.face([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],m);b.face([(x1,0,z1),(x1,d,z1),(x1,d,z0),(x1,0,z0)],m);b.face([(x0,0,z1),(x0,d,z1),(x1,d,z1),(x1,0,z1)],m);b.face([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],sill or m)
def bars(b,x0,x1,z0,z1,y,X,Z,fr='q_steel',w=.03,dep=.06):
    """glazing bars on the glass plane y, standing dep before it"""
    if LV<0:return
    for x in X:
        a,c=max(x0,x-w),min(x1,x+w)
        if LV>1:b.box(a,c,y-dep,y,z0,z1,fr,'nbt')
        else:q4(b,a,c,z0,z1,y-.02,fr)
    for z in Z:
        a,c=max(z0,z-w),min(z1,z+w)
        if LV>1:b.box(x0,x1,y-dep*.85,y,a,c,fr,'nwe')
        else:q4(b,x0,x1,a,c,y-.022,fr)
def lin(a,c,n):return [a+(c-a)*i/n for i in range(n+1)]
def pane(nx,nz,d=.38,rm=RB,glass='q_glassd',fr='q_steel',w=.035,inner=False):
    """deep window; nz: number of rows or list of fractions; inner: light casement frames as on the west front"""
    def f(b,o):
        x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];reveal(b,o,d,rm);q4(b,x0,x1,z0,z1,d,glass);X=lin(x0,x1,nx);Z=lin(z0,z1,nz) if isinstance(nz,int) else [z0+(z1-z0)*t for t in nz];bars(b,x0,x1,z0,z1,d,X,Z,fr,w)
        if inner and LV>1:
            casement(b,X,Z,d,{4:(1,2),3:(1,),2:(0,1),1:(0,)}[nx])
    return f
def casement(b,X,Z,d,I):
    """opening lights: lighter frames in the middle fields"""
    u,v=Z[1]+.03,Z[-2]-.03
    for i in I:
        p,q=X[i]+.05,X[i+1]-.05
        for k in((p,p+.075,u,v),(q-.075,q,u,v),(p+.075,q-.075,u,u+.075),(p+.075,q-.075,v-.075,v)):q4(b,*k,d-.065,'q_cwin')
def group(items,d=.38,nz=(0,.25,.77,1)):
    """one long opening under a steel lintel: windows (w), sunk brick panels (b), glass boxes flush with the wall (g) [g06 g07]"""
    def f(b,o):
        x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];reveal(b,o,d,RB,'q_sill');Z=[z0+(z1-z0)*t for t in nz]
        if LV>=0:b.box(x0-.07,x1+.07,-.035,0,z1,z1+.075,'q_steel','n');b.box(x0,x1,-.03,0,z0-.05,z0+.012,'q_sill','n')
        for k,a,c,n in items:
            if k=='b':q4(b,a,c,z0,z1,d,RB)
            elif k=='w':
                q4(b,a,c,z0,z1,d,'q_glassd');X=lin(a,c,n);bars(b,a,c,z0,z1,d,X,Z,'q_steel',.035)
                if LV>1:casement(b,X,Z,d,{4:(1,2),1:(0,)}[n])
            else:gbox(b,a,c,z0+.02,z1-.02,.46,n,list(nz),y=d)
    return f
def dark(d=.5,m='q_hole',rm=None):
    def f(b,o):reveal(b,o,d,rm or RB);q4(b,o['x0'],o['x1'],o['z0'],o['z1'],d,m)
    return f
def latt(b,x0,x1,z0,z1,y=0,ends='lr',sill=False):
    """perforated brickwork: half-brick holes in quincunx, narrower towards the ends (l, r) of the panel"""
    if sill and LV>=0:b.box(x0-.12,x1+.12,y-.06,y,z0-.11,z0-.02,'q_sill','n')
    if LV<0:return
    if LV==0:q4(b,x0,x1,z0,z1,y-.012,'qf_latt');return
    k=1 if LV>1 else 1.3;nx,nz=max(2,round((x1-x0)/(.185*k))),max(2,round((z1-z0)/(.136*k)));cx,cz=(x1-x0)/nx,(z1-z0)/nz;T=min(1.6 if len(ends)>1 else 4.5,(x1-x0)*(.42 if len(ends)>1 else .75))
    for j in range(nz):                                                                    # [photo 2020]: holes 12 x 12 cm in rows of two courses, every second row shifted by half
        for i in range(j%2,nx,2):
            xc=x0+cx*(i+.5);d=min(xc-x0 if 'l' in ends else 99,x1-xc if 'r' in ends else 99);w=cx*(.26+.42*min(1,d/T))*.5;e=z0+cz*(j+.06)
            q4(b,xc-w,xc+w,e,e+cz*.9,y-.008,'q_hole')
def slats(b,o):
    """louvred opening"""
    reveal(b,o,.42,RB);q4(b,o['x0'],o['x1'],o['z0'],o['z1'],.42,'q_hole')
    if LV>0:
        n=11 if LV>1 else 6;h=(o['z1']-o['z0'])/n
        for i in range(n):z=o['z0']+h*i;b.face([(o['x0'],.34,z),(o['x1'],.34,z),(o['x1'],.41,z+h*.86),(o['x0'],.41,z+h*.86)],'q_louv')
    else:q4(b,o['x0'],o['x1'],o['z0'],o['z1'],.40,'q_louv')
def lattop(ends='lr'):
    return lambda b,o:latt(b,o['x0'],o['x1'],o['z0'],o['z1'],0,ends)
def poly(b,P,y,m,holes=()):b.fill([(x,y,z) for x,z in P],m,[[(x,y,z) for x,z in h] for h in holes])
def gbox(b,x0,x1,z0,z1,d,nx,nz,y=0,back=None,sides=1):
    """glass box standing d before the wall, steel floor and roof"""
    b.box(x0,x1,y-d,y,z0-.16,z0,'q_steel','n');b.box(x0,x1,y-d,y,z1,z1+.12,'q_steel','n');b.box(x0,x1,y-d,y,z0,z1,'q_glass','nbt')
    if LV>=0:
        X,Z=lin(x0,x1,nx),lin(z0,z1,nz) if isinstance(nz,int) else [z0+(z1-z0)*t for t in nz];bars(b,x0-.02,x1+.02,z0,z1,y-d,X,Z,'q_steel',.028,.045)
        if d>.5 and LV>0:
            for xx,r in((x0,-90),(x1,90)):
                with b.at(xx,y-d if r==90 else y,0,r):bars(b,0,d,z0,z1,0,(d/2,),Z[1:-1],'q_steel',.026,.04)
def stairs(b,x0,x1,y0,y1,za,zb,m,n=None,ax='y'):
    """solid flight rising from (y0,za) to (y1,zb) along y, or along x"""
    n=n or max(1,round(abs(zb-za)/.155))
    for i in range(n):
        t0,t1=i/n,(i+1)/n;h=za+(zb-za)*(i+1)/n
        if ax=='y':a,c=y0+(y1-y0)*t0,y1;b.face([(x0,a,h-(zb-za)/n),(x1,a,h-(zb-za)/n),(x1,a,h),(x0,a,h)] if y1>y0 else [(x1,a,h-(zb-za)/n),(x0,a,h-(zb-za)/n),(x0,a,h),(x1,a,h)],m);e=y0+(y1-y0)*t1;b.face([(x0,a,h),(x1,a,h),(x1,e,h),(x0,e,h)] if e>a else [(x0,e,h),(x1,e,h),(x1,a,h),(x0,a,h)],m)
        else:a,e=x0+(x1-x0)*t0,x0+(x1-x0)*t1;b.face([(a,y1,h-(zb-za)/n),(a,y0,h-(zb-za)/n),(a,y0,h),(a,y1,h)] if x1>x0 else [(a,y0,h-(zb-za)/n),(a,y1,h-(zb-za)/n),(a,y1,h),(a,y0,h)],m);p,q=min(a,e),max(a,e);b.face([(p,y0,h),(q,y0,h),(q,y1,h),(p,y1,h)],m)
def wallpath(b,P,z0,tops,w=.34,m='qf_block',cap='q_wcap',c=.09,joints=False):
    """split-block wall along the line P (right side = face), level steps; tops: height or list per segment"""
    if LV<0:
        for i,(p,q) in enumerate(zip(P,P[1:])):
            t=tops if not isinstance(tops,(list,tuple)) else tops[i]
            with edge(b,p,q):q4(b,0,math.dist(p,q),z0,t,0,m)
        return
    if not isinstance(tops,(list,tuple)):
        b.sweep(P,[(0,z0),(0,tops-c)],m,False,cap=False);b.sweep(P[::-1],[(w,z0),(w,tops-c)],m,False,cap=False);b.sweep(P,[(.04,tops-c),(.04,tops),(-w-.04,tops),(-w-.04,tops-c),(.04,tops-c)],cap,False)
        for e,o in((0,1),(-1,-2)):                                                        # end faces
            p,q=(P[e],P[o]);d=math.dist(p,q);ux,uy=(q[0]-p[0])/d,(q[1]-p[1])/d;s=1 if e==0 else -1;n=(uy*s,-ux*s);r=(p[0]-n[0]*w,p[1]-n[1]*w);F=[(*r,z0),(*p,z0),(*p,tops-c),(*r,tops-c)];b.face(F if e==0 else F[::-1],m)
    else:
        for i,(p,q) in enumerate(zip(P,P[1:])):
            with edge(b,p,q):b.box(-.02,math.dist(p,q)+.02,0,w,z0,tops[i]-c,m,'b');b.box(-.06,math.dist(p,q)+.06,-.04,w+.04,tops[i]-c,tops[i],cap,'')
    if LV>0 and joints:                                                                  # courses 0.2 high, blocks 0.45 long
        for i,(p,q) in enumerate(zip(P,P[1:])):
            t=tops if not isinstance(tops,(list,tuple)) else tops[i];L=math.dist(p,q)
            with edge(b,p,q):
                n=max(1,round((t-c-z0)/.2))
                for j in range(1,n):z=z0+(t-c-z0)*j/n;q4(b,0,L,z-.012,z+.012,-.006,'q_wallj')
                if LV>1:
                    for j in range(n):
                        z=z0+(t-c-z0)*j/n;x=.22 if j%2 else .02
                        while x<L-.05:q4(b,x,x+.02,z+.012,z+(t-c-z0)/n-.012,-.006,'q_wallj');x+=.45
def terr(b,X,Y,h,m,sk='swen',ms='qf_block',zb=-.06):
    """piece of raised ground over the grid X x Y with level h(x,y); skirts on the sides sk reach down to zb"""
    Z=[[max(.012,h(x,y)) for y in Y] for x in X]
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            a,c,d,e=(X[i],Y[j],Z[i][j]),(X[i+1],Y[j],Z[i+1][j]),(X[i+1],Y[j+1],Z[i+1][j+1]),(X[i],Y[j+1],Z[i][j+1])
            if max(a[2],c[2],d[2],e[2])<.02:continue
            if abs((a[2]+d[2])-(c[2]+e[2]))<2e-4:b.face([a,c,d,e],m)
            else:b.face([a,c,d],m);b.face([a,d,e],m)
    def side(P):
        for p,q in zip(P,P[1:]):
            if max(p[2],q[2])>.05:b.face([(p[0],p[1],zb),(q[0],q[1],zb),q,p],ms)
    n,k=len(X),len(Y)
    if 's' in sk:side([(X[i],Y[0],Z[i][0]) for i in range(n)])
    if 'e' in sk:side([(X[-1],Y[j],Z[-1][j]) for j in range(k)])
    if 'n' in sk:side([(X[i],Y[-1],Z[i][-1]) for i in range(n)][::-1])
    if 'w' in sk:side([(X[0],Y[j],Z[0][j]) for j in range(k)][::-1])
def rng_(a,c,st):n=max(1,math.ceil((c-a)/st));return [a+(c-a)*i/n for i in range(n+1)]
# ================================================================== west front: x' = 65.2-y runs south
W1=lambda p:(p-1131)/30.1+.05
W2=lambda p:(p+629)/30.1+.05
YN,NS=65.2,11.6
BAYS=[(65.2,55.65),(53.26,43.49),(41.10,31.56),(29.14,19.0),(12.23,2.13)]                  # dormer strips: north end, south end
PIERS=[(55.65,53.62),(43.49,41.46),(31.56,29.53),(18.97,12.73),(2.13,.07)]                 # full height, perforated
D6=6.2;PL=lambda x:16.22+.34*x                                                            # sunken roofs behind the strips: rise eastward
def westfront(b):
    with edge(b,(0,YN),(0,0)):
        O=[]
        for a,c in BAYS:O.append(op(YN-a+(.3 if a==YN else 0),YN-c,13.62,15.81,strip,'q_hole'))
        def G(z,*L):O.append(op(L[0][1],L[-1][2],*z,group(L) if LV>=0 else None,'q_glass'))
        z=(8.77,12.06);G(z,('w',W1(1417),W1(1530),4));G(z,('w',W1(1567),W1(1601),1),('b',W1(1601),W1(1630),0),('g',W1(1630),W1(1780),5),('b',W1(1780),W1(1856),0),('w',W1(1856),W1(1894),1));G(z,('w',W2(171),W2(290),4));G(z,('w',W2(322),W2(437),4))
        z=(3.98,7.27);G(z,('w',W1(1417),W1(1450),1),('b',W1(1450),W1(1480),0),('g',W1(1480),W1(1601),4));G(z,('w',W1(1630),W1(1668),1));G(z,('w',W1(1705),W1(1825),4));G(z,('w',W1(1856),W1(1976),4));G(z,('g',W2(246),W2(322),3),('b',W2(322),W2(404),0),('w',W2(404),W2(437),1))
        O.append(op(W2(980),W2(1196),2.79,7.27,pane(6,[0,.18,.55,1],.45,RB,'q_glass'),'q_glass'))
        for i in range(12):
            a=W1(1254+75.1*i);louv=i in(1,10,11)
            O.append(op(a,a+1.5,.62,2.93,slats if louv else (lambda b,o:(reveal(b,o,.42,RB),q4(b,o['x0'],o['x1'],o['z0'],o['z1'],.42,RB),latt(b,o['x0'],o['x1'],o['z0'],o['z1'],.4,'')) and None) if i==0 else pane(2,[0,.1,1],.42),'q_glass'))
        O.append(op(38.7,46.4,0,2.85,portal,'q_hole'))
        for a,c in((927,962),(987,1058),(1152,1188)):O.append(op(W2(a),W2(c),1.35,2.5,pane(2 if c-a<50 else 4,1,.25),'q_glass'))
        O=[o for o in O if o['x1']-o['x0']>.05]
        # below the strips' parapet all along, piers above
        piers=[(YN-a,YN-c) for a,c in PIERS]
        seg(b,YN,0,LOW,RB,O);x=0
        gaps=[(YN-55.65,YN-53.26),(YN-43.49,YN-41.10),(YN-31.56,YN-29.14),(YN-19.0,YN-12.23),(YN-2.13,YN)]
        for a,c in gaps:q4(b,a,c,LOW,TOP,0,RB)
        for i,(a,c) in enumerate(piers):
            g=gaps[i];latt(b,a+.12,c-(.12 if i<4 else .3),8.77 if i==3 else 13.55,18.23,0,'' if i!=3 else 'l')
        for a,c,z0,z1,e in((.25,7.55,8.77,12.06,'r'),(.25,3.05,3.98,7.27,'r'),(6.1,9.5,3.98,7.27,'l'),(W2(437),W2(661),8.77,12.06,'r'),(W2(976),64.95,8.77,12.06,'l'),(W2(437),W2(691),3.98,7.27,'r'),(W2(835),W2(979),3.98,7.27,'l'),(W2(1196),64.95,3.98,7.27,'')):latt(b,a,c,z0,z1,0,e,True)
        if LV>=0:
            b.box(-.02,38.6,-.07,0,0,.52,'granite','n')
            for i in range(12):a=W1(1254+75.1*i);b.box(a-.06,a+1.56,-.035,0,2.93,3.0,'q_steel','n');b.box(a-.03,a+1.53,-.09,0,.52,.62,'granite','n')
            b.box(W2(1071),W2(1143),-.9,0,.7,3.3,'q_steel','n');q4(b,W2(1080),W2(1134),1.75,2.65,-.91,'q_louv')
            for i in range(5):q4(b,W2(1080),W2(1134),1.8+.17*i,1.86+.17*i,-.93,'acbox') if LV>1 else None
            b.box(W2(532),W2(773),-2.75,0,2.9,3.2,'q_beam','n');b.box(W2(532)+.05,W2(773)-.05,-2.7,-.02,2.84,2.9,'q_steel','nt')          # entrance canopy
            b.box(36.25,37.47,-.1,-.03,.62,2.62,'q_steel','n')                                         # floor directory left of the door [photo 2020]
            if LV>0:
                for i,(m,f_,t) in enumerate((('q_b3','3F',''),('q_b2','2F','学生餐厅'),('q_b1','1F','风味小吃'),('q_b0','B1',''))):
                    z0=2.1-.485*i;q4(b,36.31,37.41,z0,z0+.46,-.105,m)
                    if LV>1:text(b,f_,37.2,-.105,z0+.29,.16,'d_sign',LAT,.01);text(b,t,36.68,-.105,z0+.13,.15,'d_sign',HEI,.01) if t else None
            # name on legs on the front edge of the canopy
            if LV>0:
                xs=(41.6,42.95,44.3)
                for c,x in zip('清芬园',xs):text(b,c,x,-2.45,3.99,1.0,'q_sign',HEI,.08)
                for c,x in zip(('QING','FEN','YUAN'),xs):text(b,c,x,-2.46,3.42,.44,'q_sign',LATB,.06,1.04)
                for x in xs:
                    for e in(-.3,.3):b.box(x+e-.016,x+e+.016,-2.42,-2.39,3.2,4.25,'q_steel','b');b.tube((x+e,-2.40,4.0),(x+e,-1.7,3.2),.014,'q_steel',5) if LV>1 else None
            else:
                for x in(41.6,42.95,44.3):q4(b,x-.42,x+.42,4.15,5.0,-2.45,'q_sign')
def strip(b,o):
    """long strip of black upright blades before the glass of the top floor"""
    reveal(b,o,.62,'q_steel');x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];q4(b,x0,x1,z0,z1,.62,'q_glass');bars(b,x0,x1,z0,z1,.62,lin(x0,x1,8),[z0+.75],'q_steel',.03) if LV>0 else None;n=round((x1-x0)/.36)
    b.box(x0,x1,.02,.1,z0,z0+.07,'q_fin','nb');b.box(x0,x1,.02,.1,z1-.1,z1,'q_fin','nt')
    for i in range(1,n):
        x=x0+(x1-x0)*i/n
        if LV>0:b.box(x-.024,x+.024,.05,.27,z0,z1,'q_fin','nbt')
        elif i%2==0:q4(b,x-.08,x+.08,z0,z1,.1,'q_fin')
def portal(b,o):
    """west door: glazed box under the canopy, directory wall to the left"""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];d=.9;reveal(b,o,d,'q_steel','granite');q4(b,x0,x1,z0,z1,d,'q_bal');bars(b,x0,x1,z0,z1,d,[x0,x0+1.15,x0+2.3,x0+3.45,x0+4.1,x0+4.95,x0+5.8,x0+6.65,x1],[z0,2.35,z1],'q_steel',.05,.09)
    if LV>0:
        for a in(x0+4.7,x0+6.9):b.box(a-.33,a+.33,-1.3,-1.22,2.1,2.55,'q_boardg','');text(b,'入口' if a<x0+5 else '出口',a,-1.3,2.2,.27,'d_sign',HEI,.02);[b.box(a+e-.008,a+e+.008,-1.27,-1.25,2.55,2.86,'q_steel','bt') for e in(-.2,.2)]
        for x in(x0+4.95,x0+6.65):
            for e in(-.09,.09):b.box(x+e-.015,x+e+.015,d-.14,d,.85,1.55,'q_cwin','')
# ================================================================== north-west: rounded tip, sloping glass wall, outside stair
DP=(31.31,91.85);DQ=(11.6,65.2);DL=math.dist(DP,DQ);DS=(DP[1]-DQ[1])/DL                    # line of the glass front, from the tip to the north face
XD=lambda px:(DP[1]-(65.15-(px-1131)/30.1))/DS
ZD=lambda py:3.95+(511-py)/30.1
BT=[(502,215),(595,281),(645,281),(747,354),(797,354),(897,426),(948,426),(1045,494),(1131,494)]
BB=[(502,251),(590,314),(641,314),(741,386),(793,386),(893,459),(944,459),(1043,528),(1131,528)]
PT=[(502,343),(587,407),(640,404),(740,479),(790,479),(890,551),(942,549),(1022,607)]
def pw(T,x):
    if x<=T[0][0]:return T[0][1]
    for (a,u),(c,v) in zip(T,T[1:]):
        if x<=c:return u+(v-u)*(x-a)/(c-a)
    return T[-1][1]
def northwest(b):
    bt,bb,pt=([(XD(x),ZD(z)) for x,z in T] for T in(BT,BB,PT));g=bt[0][0];e=DL;bt[-1]=(e,bt[-1][1]);bb[-1]=(e,bb[-1][1]);pt=[(x,max(z,1.05)) for x,z in pt];xf=pt[-1][0]
    with edge(b,DP,DQ):
        if LV<0:
            q4(b,0,g,0,TOP,0,RB);q4(b,g,e,18.57,TOP,0,RB);poly(b,[(g,bt[0][1]),*bt[1:],(e,18.57),(g,18.57)],0,'q_glass');poly(b,[(g,0),(e,0),*[(x,z) for x,z in reversed(bt)]],0,'q_beam');poly(b,[(g,0),(xf,0),*pt[::-1]],-.05,RB);return
        seg(b,g,0,TOP,RB,[op(XD(460),XD(501),ZD(518),ZD(438),dark(.7),'q_hole')]);q4(b,g,e,18.57,TOP,0,RB)
        G=.55;q4_=lambda P,y,m:poly(b,P,y,m)
        # glass with deep blades
        poly(b,[*bt,(e,18.57),(g,18.57)],G,'q_glass');b.face([(g,0,18.57),(g,G,18.57),(e,G,18.57),(e,0,18.57)],'q_beam')
        b.face([(g,0,bt[0][1]),(g,G,bt[0][1]),(g,G,18.57),(g,0,18.57)],RB);b.face([(e,0,18.57),(e,G,18.57),(e,G,bt[-1][1]),(e,0,bt[-1][1])],RB)
        n=21
        for i in range(n+1):
            x=min(max(g+(e-g)*i/n,g+.03),e-.03);z=pw(bt,x)
            if LV>0:b.box(x-.05,x+.05,.02,G,z,18.57,'q_beam','nbt')
            else:q4(b,x-.09,x+.09,z,18.57,G-.05,'q_beam')
            if LV>1 and i<n:xm=x+(e-g)/n/2;b.box(xm-.02,xm+.02,G-.05,G,pw(bt,xm),18.57,'q_steel','nbt')
        for z in(16.9,15.1,13.4,11.7,10.0,8.3,6.6,5.2):
            xa=g
            while xa<e-.05 and pw(bt,xa)>z:xa+=.05
            if LV>0:b.box(xa,e,G-.03,G,z-.018,z+.018,'q_steel','nwe')
        # beam of the stair: perforated metal
        P=[*bb,*bt[::-1]];poly(b,P,-.12,'q_beam')
        for (a,u),(c,v) in zip(bt,bt[1:]):b.face([(a,-.12,u),(c,-.12,v),(c,G,v),(a,G,u)],'q_beam')
        for (a,u),(c,v) in zip(bb,bb[1:]):b.face([(a,2.6,u),(c,2.6,v),(c,-.12,v),(a,-.12,u)],'q_steel')
        b.face([(g,0,bb[0][1]),(g,-.12,bb[0][1]),(g,-.12,bt[0][1]),(g,0,bt[0][1])],'q_beam');b.face([(e,-.12,bb[-1][1]),(e,0,bb[-1][1]),(e,0,bt[-1][1]),(e,-.12,bt[-1][1])],'q_beam')
        if LV>1:
            x=g+1.2
            while x<e:q4(b,x-.008,x+.008,pw(bb,x)+.02,pw(bt,x)-.02,-.128,'q_steel');x+=1.2
        # recess behind: back wall 2.6 m inside, perforated along the flights
        DD=2.6;xg=e-3.3;poly(b,[(g,0),(xg,0),*[(x,z) for x,z in [(xg,pw(bb,xg))]+[p for p in bb[::-1] if p[0]<xg]]],DD,RB)
        b.face([(g,0,0),(g,DD,0),(g,DD,bb[0][1]),(g,0,bb[0][1])],RB);b.face([(e,DD,0),(e,0,0),(e,0,bb[-1][1]),(e,DD,bb[-1][1])],RB)
        x=g+.4
        while x<xg-1.:
            z0,z1=max(pw(pt,x),pw(pt,x+1.12))-.75,min(pw(bb,x),pw(bb,x+1.12))-.12
            if x>=xf-.6:z0=.35
            if z1-z0>.4 and not XD(800)<x+.6<XD(838) and not XD(513)<x+.6<XD(540):latt(b,x,x+1.14,z0,z1,DD,'')
            x+=1.14
        for a,c in((XD(799),XD(838)),(XD(515),XD(537))):z=pw(bb,(a+c)/2)-.05;b.box(a,c,DD-.06,DD,z-2.6,z,'q_hole','n')
        z=pw(bb,xg+.1);q4(b,xg,e,0,z,DD,'q_bal');bars(b,xg,e,0,z,DD,lin(xg,e,3),(0,2.4,z),'q_steel',.045,.08)                      # hall door at the foot
        b.face([(xg,DD-.001,0),(xg,DD-.001,z),(xg,DD-.12,z),(xg,DD-.12,0)],RB)
        # brick wing wall of the stair with sloping light coping, flights behind it
        poly(b,[(g,0),(xf,0),*pt[::-1]],0,RB);poly(b,[(xf,0),(g,0),*pt],.24,RB) if LV>0 else None
        for (a,u),(c,v) in zip(pt,pt[1:]):b.face([(a,-.04,u),(c,-.04,v),(c,.28,v),(a,.28,u)],RB);b.face([(a,-.04,u-.12),(c,-.04,v-.12),(c,-.04,v),(a,-.04,u)],RB);b.face([(a,0,u-.12),(c,0,v-.12),(c,-.04,v-.12),(a,-.04,u-.12)][::-1],'q_hole');b.tube((a,.2,u+.14),(c,.2,v+.14),.022,'q_steel',5) if LV>0 else None
        b.face([(xf,0,0),(xf,.24,0),(xf,.24,pt[-1][1]),(xf,0,pt[-1][1])],RB)
        fl=[(x,max(z-1.02,.0)) for x,z in pt];k=1 if LV>0 else 0
        for (a,u),(c,v) in zip(fl,fl[1:]):
            m=max(1,round((u-v)/.16)) if k and u-v>.2 else 1
            for i in range(m):
                xa,xc=a+(c-a)*i/m,a+(c-a)*(i+1)/m;zt=u+(v-u)*i/m;zn=u+(v-u)*(i+1)/m
                if m==1 and u-v>.2:b.face([(a,.24,u),(c,.24,v),(c,DD,v),(a,DD,u)],'granite')
                else:b.face([(xa,.24,zt),(xc,.24,zt),(xc,DD,zt),(xa,DD,zt)],'granite');b.face([(xc,.24,zn),(xc,DD,zn),(xc,DD,zt),(xc,.24,zt)],'granite')
        b.box(xg-.0,e,-.0,DD,.0,.03,'granite','bn')
        if LV>0:
            for i in range(3):b.box(xf+.3,e-.4,-1.35+.45*i,0,.0,.0+.02+.0*i,'granite','bn') if i==0 else None
    # north face of the west block: its top falls to the street front, the perforated panels turn the corner
    with edge(b,(NS,YN),(0,YN)):
        poly(b,[(0,0),(NS,0),(NS,LOW),(NS-D6,TOP),(0,TOP)],0,RB);latt(b,7.0,11.42,8.77,12.06,0,'l',True);latt(b,4.55,11.42,3.98,7.27,0,'l',True)
        if LV>=0:b.box(.02,NS+.05,-.07,0,0,.52,'granite','n')
def tip(b):
    L=[(34.2,65.9),*[(32.6+1.6*math.cos(math.radians(a)),90.9+1.6*math.sin(math.radians(a))) for a in(range(0,144,12) if LV>0 else (0,48,96,143.5))],DP]
    S=0
    for k,(p,q) in enumerate(zip(L,L[1:])):
        d=math.dist(p,q)
        with edge(b,p,q):
            if 0<k<len(L)-1 or LV<0:                                                        # the round end: smooth, brick running on
                z=TOP;b.face([(0,0,0),(d,0,0),(d,0,z),(0,0,z)],RB,[(S/2,0),((S+d)/2,0),((S+d)/2,z/2),(S/2,z/2)],True)
            else:seg(b,d,0,TOP,RB)
            if k==0:                                                                       # service side: three rows of perforated brick
                for z0,z1,R in((4.86,6.66,((.15,12.9),(14.6,18.6))),(9.65,11.44,((.9,8.7),(9.3,12.9),(15.,18.3))),(14.5,16.2,((1.,5.9),(6.9,11.7),(14.6,18.2)))):
                    for u,v in R:latt(b,u,v,z0,z1)
            if LV>=0:b.box(-.0,d,-.05,0,0,qf_h(36,80)+.55 if k==0 else .0,'granite','nb') if k==0 else None
        S+=d
# ================================================================== south: portico with the cut-out letters
def portico(b):
    WD=16.75;X=lambda p:(p-18)/55.05;Z=lambda p:2.7+(1050-p)/55.05
    zs=Z(768)
    with edge(b,(11.85,-3.3),(28.6,-3.3)):
        O=[]
        def awn(b,o):
            """deep slot: steel head, black hopper awning (flat perforated underside 1 m deep, sloping back), open casement, pierced brick foot, brick sill [g18 g21 g53]"""
            x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];reveal(b,o,.55,RB);q4(b,x0,x1,z0+.45,z1-.55,.55,'q_glassd');q4(b,x0,x1,z1-.55,z1,.5,RB);b.face([(x0,.5,z1-.55),(x0,.55,z1-.55),(x1,.55,z1-.55),(x1,.5,z1-.55)],'q_steel');b.face([(x0,0,z1-.012),(x0,.5,z1-.012),(x1,.5,z1-.012),(x1,0,z1-.012)],'q_steel')
            bars(b,x0,x1,z0+.45,z1-.55,.55,(x0,x0+.1,x1),(z0+.5,z1-1.2),'q_steel',.03,.05);latt(b,x0,x1,z0,z0+.45,.12,'')
            q4(b,x0,x1,z0,z0+.45,.13,RB);b.face([(x0,.13,z0+.45),(x1,.13,z0+.45),(x1,.55,z0+.45),(x0,.55,z0+.45)],'q_steel');b.box(x0-.05,x1+.05,-.05,.12,z0-.075,z0,RB,'n')
            a,c,zb,P=x0-.07,x1+.07,z1-1.1,-.72;b.face([(a,.0,zb),(c,.0,zb),(c,P,zb),(a,P,zb)],'q_perf');b.face([(a,P,zb+.05),(c,P,zb+.05),(c,.0,zb+.42),(a,.0,zb+.42)],'q_fin');b.face([(a,P,zb),(c,P,zb),(c,P,zb+.05),(a,P,zb+.05)],'q_fin')
            for x in(a,c):F=[(x,.0,zb),(x,P,zb),(x,P,zb+.05),(x,.0,zb+.42)];b.face(F if x==a else F[::-1],'q_fin')
            if LV>0:
                for u,v,p,q in((a,a+.05,P,0),(c-.05,c,P,0),(a+.05,c-.05,P,P+.06),(a+.05,c-.05,-.07,0)):b.face([(u,q,zb-.012),(v,q,zb-.012),(v,p,zb-.012),(u,p,zb-.012)],'q_fin')
                k=int(x0*10)%7;t=(0,62,74,38,82,68,0)[k] if z0>10 else (70,66,80,64,72,0,58)[k]
                if t:
                    with b.at(x0+.1,.5,0,-t):b.box(0,.5,-.02,.02,z0+.5,z1-1.24,'q_glassd','bt');[b.box(u,v,-.03,.03,z0+.5,z1-1.24,'q_cwin','bt') for u,v in((0,.04),(.46,.5))]
        for i in range(12):
            a=X(82+72*i)
            for z0,z1 in((13.65,17.56),(8.78,12.78)):O.append(op(a,a+.66,z0,z1,awn if LV>=0 else None,'q_glass'))
        H=[(18,58,810,1050),(108,150,810,1050),(198,242,768,877),(198,242,945,1050),(345,388,812,1010),(388,441,878,947),(490,532,812,1010),(532,583,880,947),(583,892,768,1050)]
        for a,c,u,v in H:O.append(op(X(a),X(c),Z(v),Z(u),None,'q_hole'))
        seg(b,WD,2.55,TOP,RB,O)
    if LV>=0:
      with edge(b,(11.85,-3.3),(28.6,-3.3)):
        # the front is a wall 1.2 m thick: reveals of the cut shapes, back face
        T=1.2;rev=lambda x0,x1,z0,z1,k:[b.face(F,RB) for n,F in dict(l=[(x0,0,z0),(x0,T,z0),(x0,T,z1),(x0,0,z1)],r=[(x1,0,z1),(x1,T,z1),(x1,T,z0),(x1,0,z0)],t=[(x0,0,z1),(x0,T,z1),(x1,T,z1),(x1,0,z1)],b=[(x0,0,z0),(x1,0,z0),(x1,T,z0),(x0,T,z0)]).items() if n in k]
        R=lambda a,c,u,v,k:rev(X(a),X(c),Z(v),Z(u),k)
        R(18,58,810,1050,'rt');R(108,150,810,1050,'lrt');R(198,242,768,877,'lrtb');R(198,242,945,1050,'lrt');R(345,388,812,1010,'ltb');R(388,388.01,812,878,'r');R(388,388.01,947,1010,'r');R(388,441,878,947,'rtb')
        R(490,532,812,1010,'ltb');R(532,532.01,812,880,'r');R(532,532.01,947,1010,'r');R(532,583,880,947,'tb');R(583,583.01,768,880,'l');R(583,583.01,947,1050,'l');R(583,892,768,1050,'r');b.face([(X(583),0,zs),(X(583),T,zs),(X(892),T,zs),(X(892),0,zs)],'q_steel')
        with b.at(WD,T,0,180):
            f=lambda p:WD-X(p);seg(b,WD,2.55,zs,RB,[op(f(c),f(a),Z(v),Z(u)) for a,c,u,v in H])
        if LV>0:
            for p in(295,440):q4(b,X(p)-.05,X(p)+.05,2.7 if p==295 else Z(870),zs,-.01,'q_hole')
        # ceiling and inner walls
        W=WD;b.face([(0,4.3,zs),(W,4.3,zs),(W,T,zs),(0,T,zs)],'q_steel');q4(b,0,X(540),2.6,zs,4.3,RB);XE=X(859);q4(b,X(540),XE,2.6,zs,4.3,'q_glassd');q4(b,XE,W,2.6,zs,4.3,RB);bars(b,X(540),XE,2.6,zs,4.3,lin(X(540),XE,7),(2.66,5.75,zs-.04),'q_steel',.05,.08);b.box(X(583),X(892),-.015,0,zs-.0,zs+.07,'q_cwin','n')
        if LV>0:
            for k in(2,4):xm=X(540)+(XE-X(540))*(k+.0)/7+.0;[b.box(xm+e-.018,xm+e+.018,4.2,4.24,3.25,4.35,'q_cwin','') for e in(-.1,.1)];b.box(xm-.8,xm+.8,4.12,4.3,5.8,5.98,'q_fin','n')
    # sides of the block
    with edge(b,(28.6,-3.3),(28.6,4.1)):                                                    # east side: glass bay above, opening to the portico below
        O=[op(1.2,4.05,2.74,7.82,None,'q_hole'),op(1.0,4.05,8.45,13.04,None,'q_glass')];seg(b,7.4,1.8,TOP,RB,O)
        if LV>=0:
            o=O[0];reveal(b,o,.5,RB);q4(b,5.1,7.4,2.74,7.8,-.0,RB) if False else None;gbox(b,1.0,4.05,8.45,13.04,.5,3,[0,.3,.72,1])
    with edge(b,(11.85,2.9),(11.85,-3.3)):
        O=[op(1.9,5.0,2.55,7.8,None,'q_hole'),op(5.0,6.2,2.55,7.06,None,'q_hole')];seg(b,6.2,2.55,TOP,RB,O)        # the corner is open, its block hangs [g17 g20]
        if LV>=0:b.face([(1.9,0,2.55),(1.9,.6,2.55),(1.9,.6,7.8),(1.9,0,7.8)],RB)
    with edge(b,(8.3,2.9),(11.85,2.9)):
        O=[op(1.3,2.5,2.74,5.0,dark(.3),'q_hole')];seg(b,3.55,2.4,TOP,RB,O)
        if LV>=0:b.box(.9,2.9,-1.0,0,5.15,5.27,'q_beam','n')
    with edge(b,(8.3,0),(8.3,2.9)):seg(b,2.9,1.8,TOP,RB)
    with edge(b,(0,0),(8.3,0)):
        seg(b,8.3,0,TOP,RB);latt(b,.2,4.55,8.77,12.06,0,'r',True);latt(b,.2,6.4,3.98,7.27,0,'r',True)
        if LV>=0:b.box(-.05,8.3,-.07,0,2.0,2.75,'granite','n')
# ================================================================== south-east: hall behind the plane trees, east front with the steel colonnade
def southeast(b):
    with edge(b,(28.6,4.1),(43.15,4.1)):                                                    # x' = x-28.6
        O=[op(.35,2.7,2.74,7.7,pane(3,[0,.52,1],.15),'q_glass'),op(5.6,11.4,2.74,7.7,pane(6,[0,.52,1],.15),'q_glass')]
        seg(b,14.55,1.8,TOP,RB,O)
        if LV>=0:
            latt(b,1.2,8.6,14.55,16.9,0)                                                    # terrace wall of the top floor
            b.box(0,14.55+3.4,-2.35,0,7.78,8.06,'q_steel','n')                                # steel edge that runs into the colonnade roof
        gbox(b,1.2,10.2,8.2,13.4,2.3,9,[0,.2,.52,.8,1])
        if LV>=0:
            b.box(1.15,10.25,-2.30,-2.24,13.52,14.5,'q_bal','b');b.box(1.1,10.3,-2.33,-2.2,14.5,14.56,'q_cap','')
            if LV>0:[b.box(x-.03,x+.03,-2.35,-2.2,13.52,14.5,'q_steel','bt') for x in lin(1.18,10.22,8)]
            for x in(1.15,10.19):b.box(x,x+.06,-2.2,0,13.52,14.5,'q_bal','bn')
            
            for x in lin(1.45,9.95,7):b.tube((x,0,17.72),(x,-2.38,18.29),.055,'q_steel',4 if LV<2 else 6)
            for y,z in((-.06,17.72),(-1.2,17.99),(-2.38,18.29)):b.box(1.35,10.05,y-.05,y+.05,z-.06,z+.03,'q_steel','')
            b.face([(1.4,0,17.78),(1.4,-2.35,18.34),(10.,-2.35,18.34),(10.,0,17.78)][::1],'q_frost');b.face([(1.4,0,17.77),(1.4,-2.35,18.33),(10.,-2.35,18.33),(10.,0,17.77)][::-1],'q_frost')
        if LV>0:letters(b,'TSIN',11.55,.0)
    with edge(b,(43.15,4.1),(43.15,34.1)):                                                   # x' = y-4.1
        O=[op(11.5,12.8,8.45,13.04,None,'q_glass'),op(14.5,18.2,8.45,13.04,None,'q_glass'),op(19.9,21.8,8.45,13.04,None,'q_glass'),op(23.5,28.1,8.45,13.04,None,'q_glass')]
        G=[op(12.3,30.0,3.1,7.75,pane(14,[0,.5,.62,1],.12,'q_steel'),'q_glass')]
        L=[op(*q,dark(.3)) for q in WINL[:5]] if LV>0 else []
        seg(b,30.,1.8,TOP,RB,O+G+L)
        latt(b,5.4,15.5,14.47,16.22);latt(b,17.5,26.6,14.47,16.22)
        for (a,c,d,n) in((11.5,12.8,.9,1),(14.5,18.2,.95,4),(19.9,21.8,1.5,2),(23.5,28.1,.95,5)):gbox(b,a,c,8.45,13.04,d,n,[0,.3,.72,1])
        if LV<0:q4(b,-.7,30.6,7.82,8.08,-3.6,'q_steel');b.face([(-.7,-3.6,8.08),(30.6,-3.6,8.08),(30.6,0,8.08),(-.7,0,8.08)],'q_steel');return
        if LV>0:letters(b,'GHUA',0,0)
        # colonnade: 14 double steel posts, thin roof
        b.box(-3.0,30.75,-3.5,0,7.84,8.06,'q_steel','n');b.box(-3.05,30.8,-3.62,-3.5,7.80,7.98,'q_post','');b.box(-3.08,30.83,-3.7,-3.44,7.98,8.1,'q_post','')
        for i in range(14):                                                                 # each post: a brown steel plate, two thin rods outside it, a shoe [g05 g14]
            x=-.7+2.405*i
            if LV>0:
                b.box(x-.045,x+.045,-3.44,-3.2,2.62,7.84,'q_post','bt');b.box(x-.1,x+.1,-3.46,-3.42,2.62,7.84,'q_post','bt');b.box(x-.05,x+.05,-3.2,0,7.6,7.84,'q_steel','nt');b.box(x-.13,x+.13,-3.75,-3.15,2.74,2.8,'q_post','b')
                for e in(-.075,.075):b.box(x+e-.02,x+e+.02,-3.70,-3.66,2.8,8.02,'q_fin','bt') if LV<2 else b.cyl(.022,2.8,8.02,'q_fin',x+e,-3.68,8,False)
            else:b.box(x-.12,x+.12,-3.6,-3.36,2.62,7.82,'q_post','bt')
    with edge(b,(43.15,34.1),(38.8,34.1)):                                                   # north end: two perforated panels over a glazed corner
        O=[op(.12,4.1,3.3,7.75,pane(4,[0,.52,1],.12,'q_steel'),'q_glass')];seg(b,4.35,1.2,TOP,RB,O);latt(b,1.65,4.0,14.1,16.5);latt(b,1.65,4.0,9.0,11.3)
        if LV>=0:b.box(-3.7,4.35,-.75,0,7.82,8.08,'q_steel','n')
    with edge(b,(38.8,34.1),(38.8,31.7)):seg(b,2.4,1.2,TOP,RB)
    with edge(b,(38.8,31.7),(37.2,31.7)):
        seg(b,1.6,1.2,17.9,RB,[op(.3,1.3,13.2,15.4,pane(2,1,.2),'q_glass')]);q4(b,0,1.6,17.9,TOP,0,RB)
WINL=[(2.7,3.9,4.95,5.73),(2.7,3.9,2.85,3.85),(5.9,7.05,3.4,5.73),(9.95,10.45,4.35,4.95),(9.65,10.75,2.8,3.45),(12.2,30,2.7,7.8)]     # openings in the letter wall
def letters(b,w,x,dy):
    """letters 3 m high in the brick wall, set off by 5 cm and darker joints [g56]"""
    z0,H=2.76,2.97;Z=lambda t:z0+H*t;m=RB
    def P(poly_,holes=()):b.xz([(a,Z(t)) for a,t in poly_],-.05,-.001,m,[[(a,Z(t)) for a,t in h] for h in holes])
    if w=='GHUA':
        P([(.02,0),(1.35,0),(1.35,.47),(.6,.47),(.6,.30),(.85,.30),(.85,.17),(.02,.17)]);P([(.02,.8),(1.35,.8),(1.35,1),(.02,1)])
        a=1.95;P([(a,0),(a+.72,0),(a+.72,.39),(a+1.98,.39),(a+1.98,0),(a+2.7,0),(a+2.7,1),(a+1.98,1),(a+1.98,.71),(a+.72,.71),(a+.72,1),(a,1)])
        a=5.3;P([(a,0),(a+2.35,0),(a+2.35,1),(a+1.8,1),(a+1.8,.19),(a+.55,.19),(a+.55,1),(a,1)])
        a=8.9;P([(a,0),(a+.62,0),(a+.8,.25),(a+1.8,.25),(a+1.98,0),(a+2.6,0),(a+1.62,1),(a+.98,1)],[[(a+.93,.5),(a+1.67,.5),(a+1.45,.78),(a+1.15,.78)]] if False else ())
    else:
        a=x+.35;P([(a+.0,0),(a+.6,0),(a+.6,.8),(a+1.05,.8),(a+1.05,1),(a-.0,1)]);P([(a+1.35,0),(a+2.55,0),(a+2.55,.2),(a+1.9,.2),(a+1.9,.8),(a+2.55,.8),(a+2.55,1),(a+1.35,1)])
    if LV<1:return
    import random as R;r=R.Random(len(w)*7);W=12.2 if w=='GHUA' else 3.;xs=0 if w=='GHUA' else x
    for i in range((170 if w=='GHUA' else 60) if LV>1 else (60 if w=='GHUA' else 20)):                # single headers pushed out of the wall, dense at the top
        u=xs+.1+(W-.4)*r.random();t=1-r.random()**1.6*.75;z=2.9+4.7*t;z=round(z/.0675)*.0675;d=.09+.06*r.random()
        if w=='GHUA' and any(a-.12<u<c and e-.06<z<g for a,c,e,g in WINL):continue
        b.box(u,u+.115,-d,0,z,z+.055,RB,'n')
# ================================================================== kitchen wall on the service road
def kitchen(b):
    with edge(b,(37.2,31.7),(37.2,65.9)):                                                     # x' = y-31.7
        O=[];S=[(9.7,6.42),(17.2,8.85),(24.7,11.2),(34.5,13.6)]
        for i in range(21):
            a=2.95+1.5*i;z0=next(z for u,z in S if a+.4<u);O.append(op(a,a+.76,z0,17.65,pane(1,max(2,round((17.65-z0)/1.75)),.5),'q_glass'))
        seg(b,34.2,0,TOP,RB,O)
        if LV<0:return
        x=2.3
        for u,z in S:b.box(x,u,-.07,0,z-.14,z-.02,'d_pier' if False else RB,'n');x=u
        latt(b,30.,33.2,4.86,6.66) if False else None
        for u,v in((13.3,19.2),(19.9,29.5),(30.1,34.1)):latt(b,u,v,4.86,6.66)
        latt(b,32.5,33.9,9.65,11.44)
        b.box(0,34.2,-.05,0,.0,2.35,'granite','n') if False else None
    with edge(b,(37.2,65.9),(34.2,65.9)):seg(b,3.,0,TOP,RB,[op(.45,2.7,12.,16.,pane(3,[0,.5,1],.25),'q_glass')]);[latt(b,.5,2.6,z,z+1.75) for z in(4.86,9.65)]
    if LV<0:return
    # light wells: low brick wall with grilled and perforated openings on a granite foot [g05 g14]
    with edge(b,(38.75,34.4),(38.75,51.5)):
        O=[]
        for i in range(13):
            a=.35+1.3*i;O.append(op(a,a+.9,2.5,3.35,(lambda b,o:(reveal(b,o,.16,RB),q4(b,o['x0'],o['x1'],o['z0'],o['z1'],.16,RB),latt(b,o['x0'],o['x1'],o['z0'],o['z1'],.15,'')) and None) if i%3==1 or i>9 else dark(.16,'q_louv'),'q_hole'))
        seg(b,17.1,.0,3.62,RB,O);b.box(-.05,17.1,-.06,0,0,1.75,'granite','n');b.box(-.1,17.15,-.06,1.6,3.62,3.74,RB,'')
    with edge(b,(38.75,51.5),(37.2,51.5)):q4(b,0,1.55,0,3.62,0,RB)
    with edge(b,(37.2,34.4),(38.75,34.4)):q4(b,0,1.55,0,3.62,0,RB)
    # ramp to the basement: outer brick wall with pushed-out bricks and 1911, steel and glass roof [g10 g16]
    x=43.05;zt=lambda y:3.84 if y<66.8 else 3.32
    for y0,y1 in((51.8,66.8),(66.8,81.7)):b.box(x-.3,x,y0,y1,0,zt(y0+.1),RB,'b'+('n' if y0<60 else ''));b.box(x-.34,x+.04,y0-.02,y1+.02,zt(y0+.1)-.1,zt(y0+.1)+.08,'q_cap','')
    with edge(b,(x,51.8),(x,81.7)):
        for u,v,z in((0,7.6,2.15),(7.6,15,1.85),(15,22.5,1.45),(22.5,29.9,1.05)):b.box(u,v,-.07,0,0,z,'granite','n')
        if LV>0:
            import random as R;r=R.Random(11)
            for i in range(260 if LV>1 else 90):
                u,z=.2+29.4*r.random(),.0;zz=zt(51.8+u);z0=max(qf_road(51.8+u)+.6,.1+(2.15 if u<7.7 else 1.85 if u<15 else 1.45 if u<22.5 else 1.05));z=z0+(zz-.2-z0)*r.random();z=round(z/.0675)*.0675
                if 10.6<u<15.:continue
                b.box(u,u+.115,-.1,0,z,z+.055,RB,'n')
            # numerals of stretchers in every second course, 14 rows [g16]
            for x1,c in((11.4,'1'),(12.82,'9'),(13.62,'1'),(14.63,'1')):
                for j in range(14):
                    z=3.74-.127*j
                    if c=='1':S_=[(x1-.40,x1)] if j<3 else [(x1-.52,x1+.14)] if j==13 else [(x1-.25,x1)]
                    else:S_=[(x1-.88,x1)] if j in(0,1,7,8,13) else [(x1-.88,x1-.63),(x1-.25,x1)] if j<7 else [(x1-.25,x1)]
                    for u,v in S_:b.box(u,v,-.1,0,z-.055,z,RB,'n')
    # roof on steel posts
    RZ=4.24;X0,X1,Y0,Y1=34.5,42.95,56.8,79.3;X0b=37.25
    b.face([(X0b,Y0,RZ),(X1,Y0,RZ),(X1,65.9,RZ),(X0b,65.9,RZ)],'q_frost');b.face([(X0b,65.9,RZ-.02),(X1,65.9,RZ-.02),(X1,Y0,RZ-.02),(X0b,Y0,RZ-.02)],'q_frost')
    b.face([(X0,65.95,RZ),(X1,65.95,RZ),(X1,Y1,RZ),(X0,Y1,RZ)],'q_frost');b.face([(X0,Y1,RZ-.02),(X1,Y1,RZ-.02),(X1,65.95,RZ-.02),(X0,65.95,RZ-.02)],'q_frost')
    for y in lin(Y0,Y1,10):b.box(X0b if y<65.9 else X0,X1,y-.05,y+.05,RZ-.2,RZ-.03,'q_steel','')
    b.box(X1-.05,X1+.08,Y0,Y1,RZ-.18,RZ+.06,'q_steel','')
    if LV>0:
        for y in lin(Y0+.3,Y1-.3,7):b.box(42.85,42.97,y-.06,y+.06,zt(y)+.05,RZ-.1,'q_steel','bt')
        for x_ in(36.,38.6,40.4):b.box(x_-.03,x_+.03,Y0 if x_>37.25 else 65.95,Y1,RZ-.15,RZ-.03,'q_steel','')
    # grey plant house with louvres at the end of the ramp [g10]
    b.box(34.2,40.6,83.3,87.6,0,2.45,'q_conc','bws');b.box(34.2,40.6,81.7,83.3,0,3.0,'q_conc','bw')
    b.box(34.35,40.45,83.6,87.45,2.45,3.7,'q_frost','b')
    with edge(b,(40.6,81.7),(40.6,87.6)):
        q4(b,.25,1.15,.2,2.5,-.02,'q_hole');q4(b,2.0,5.4,1.25,2.0,-.02,'q_louv');q4(b,1.3,1.8,1.45,2.2,-.02,'acbox')
        b.box(1.9,5.5,-.16,0,2.0,2.07,'q_cwin','n')
        if LV>0:[b.box(x-.025,x+.025,-.1,-.05,1.2,2.0,'q_cwin','bt') for x in lin(2.05,5.35,16)]
    with edge(b,(34.2,81.7),(40.6,81.7)):q4(b,4.4,6.,.25,2.5,-.02,'q_hole')
    if LV>0:                                                                                  # thin frames of the translucent box
        for y in lin(83.6,87.45,3):b.box(40.45,40.49,y-.03,y+.03,2.45,3.7,'q_post','bw')
        for z in(2.48,3.68):b.box(40.45,40.49,83.6,87.45,z-.03,z+.03,'q_post','w')
# ================================================================== roof
def upper():
    """outline of the parts that rise to 19.05, CCW"""
    P=[(0,0),(8.3,0),(8.3,2.9),(11.85,2.9),(11.85,-3.3),(28.6,-3.3),(28.6,4.1),(43.15,4.1),(43.15,34.1),(38.8,34.1),(38.8,31.7),(37.2,31.7),(37.2,65.9),(34.2,65.9)]
    P+=[(32.6+1.6*math.cos(math.radians(a)),90.9+1.6*math.sin(math.radians(a))) for a in(range(0,144,12) if LV>0 else (0,48,96,143.5))]+[DP,DQ]
    for i,(yn,ys) in enumerate(BAYS):
        P+=[(D6,yn)] if i==0 else [(0,yn),(D6,yn)]
        P+=[(D6,yn-1.5),(0,ys)]
    return P
def roofs(b):
    P=upper();ZR=18.6;b.fill([(*p,ZR) for p in P],'q_roof')
    # sunken triangular roofs behind the strips of the west front, brick walls round them
    for i,(yn,ys) in enumerate(BAYS):
        b.fill([(0,ys,PL(0)),(D6,yn-1.5,PL(D6)),(D6,yn,PL(D6)),(0,yn,PL(0))],'q_roof')
        for p,q in(((0,ys),(D6,yn-1.5)),((D6,yn-1.5),(D6,yn)))+((((D6,yn),(0,yn)),) if i else ()):
            b.face([(*q,PL(q[0])),(*p,PL(p[0])),(*p,TOP),(*q,TOP)],RB)
        if LV>=0:b.box(.0,.3,ys,yn,PL(0),LOW,RB,'bws');b.box(-.04,.34,ys,yn+.04 if i==0 else yn,LOW,LOW+.07,'q_cap','')
        if i==0 and LV>=0:b.face([(D6,yn-.3,PL(D6)),(0,yn-.3,PL(0)),(0,yn-.3,LOW),(D6,yn-.3,TOP)][::-1],RB);b.face([(0,yn+.03,LOW+.05),(D6,yn+.03,TOP+.05),(D6,yn-.33,TOP+.05),(0,yn-.33,LOW+.05)][::-1],'q_cap');b.face([(D6,yn+.03,TOP-.03),(D6,yn+.03,TOP+.05),(0,yn+.03,LOW+.05),(0,yn+.03,LOW-.03)][::-1],'q_cap')
    if LV<0:
        b.box(7,31,5.5,18,ZR,TOP+.2,'skylight','b')
        return
    b.sweep(P,[(-.0,TOP-.03),(.035,TOP-.03),(.035,TOP+.06),(-.3,TOP+.06),(-.3,ZR)],'q_cap',True)
    # court roof: white steel grid with glass; the east end is an open dark well with one machine in it [S, g38 g40]
    b.box(7,24,5.6,18,ZR,18.95,'d_white','bt');q4_=lambda x0,x1,y0,y1,z,m:b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
    q4_(7,24,5.6,18,18.95,'skylight');q4_(24.2,31.5,5.8,17.8,ZR+.02,'q_hole')
    for a in((24,24.2,5.6,18),(31.5,31.7,5.6,18),(24.2,31.5,5.6,5.8),(24.2,31.5,17.8,18)):b.box(*a,ZR,19.,'q_conc','b')
    b.box(26.6,29.2,15.2,16.8,ZR,19.5,'d_white','b')
    if LV>0:
        for x in lin(7,24,9):b.box(x-.06,x+.06,5.6,18,18.95,19.07,'d_white','b')
        for y in lin(5.6,18,7):b.box(7,24,y-.05,y+.05,18.95,19.05,'d_white','b')
    # seven light shafts, solar rows, kitchen exhaust
    for i,x in enumerate((9.4,14.4,18.15,22,24.8,28.7,31.8)):
        z=20.3 if i in(0,6) else 19.55;b.box(x-.65,x+.65,20.4,21.8,ZR,z,'q_conc','b');b.box(x-.75,x+.75,20.3,21.9,z,z+.1,'q_cap','')
    b.box(37.4,38.9,24.2,25.7,ZR,19.6,'q_conc','b');b.box(37.3,39.,24.1,25.8,19.6,19.7,'q_cap','')
    for i in range(5):
        y=28.5+7.*i;x0=8.6
        for (y0,z0,y1,z1) in((y,ZR+.35,y+2.0,ZR+1.15),):
            b.face([(x0,y0,z0),(x0+11.6,y0,z0),(x0+11.6,y1,z1),(x0,y1,z1)],'q_solar');b.face([(x0,y1,z1-.05),(x0+11.6,y1,z1-.05),(x0+11.6,y0,z0-.05),(x0,y0,z0-.05)],'q_beam');b.box(x0,x0+11.6,y1-.01,y1+.03,z1-.07,z1+.02,'q_beam','');b.box(x0,x0+11.6,y0-.03,y0+.01,z0-.07,z0+.02,'q_beam','')
            if LV>0:
                for k in range(7):x=x0+.1+1.9*k;b.box(x-.04,x+.04,y1-.1,y1-.02,ZR,z1-.05,'q_beam','bt');b.box(x-.04,x+.04,y0+.02,y0+.1,ZR,z0-.03,'q_beam','bt')
    for i in range(5):b.box(33.8+1.55*i,34.8+1.55*i,10.,19.8,ZR,ZR+.6,'d_louvre','b')
    # [S]: long exhaust ducts side by side in the north, machines south of them, one on the north tip
    for i in range(5):
        x=25.6+1.85*i;b.box(x,x+1.15,47.6,59.6 if i<4 else 57.,ZR+.25,ZR+1.35,'q_duct' if i%2 else 'q_rust','')
        if LV>0:
            for y in(48.6,53.,57.8 if i<4 else 56.4):b.box(x-.1,x+1.25,y,y+.16,ZR,ZR+1.42,'q_beam','b')
    b.box(25.2,34.,46.4,47.6,ZR,ZR+1.7,'q_conc','b')
    for x,y,w,d,h,m in((27.4,38.6,1.3,4.2,1.5,'q_duct'),(29.1,38.6,1.3,4.2,1.5,'q_duct'),(31.4,40.4,1.8,2.6,1.9,'q_conc'),(28.6,30.6,4.2,1.7,1.3,'q_duct'),(31.6,33.2,1.8,2.2,1.6,'q_conc'),(24.4,43.4,1.5,1.5,1.2,'d_louvre'),(28.8,73.6,2.4,1.5,1.2,'q_duct')):b.box(x,x+w,y,y+d,ZR,ZR+h,m,'b')
    if LV>0:b.box(30.0,30.7,42.8,46.4,ZR,ZR+1.2,'q_duct','b');b.box(30.7,33.,44.4,45.1,ZR,ZR+1.2,'q_duct','b');b.box(27.6,27.8,71.6,76.6,ZR,ZR+1.6,'q_conc','b')
    if LV>0:                                                                                # small lamps under the parapet
        for p,q in(((43.15,4.1),(43.15,34.1)),((37.2,31.7),(37.2,65.9)),((34.2,65.9),(34.2,90.)),((28.6,-3.3),(28.6,4.1))):
            L=math.dist(p,q)
            with edge(b,p,q):
                for i in range(max(1,int(L/12))):x=L*(i+.5)/max(1,int(L/12));b.box(x-.22,x+.22,-.14,0,18.42,18.5,'q_cap','n')
# ================================================================== raised ground, walls, steps
def ground(b):
    GR,LW,AS='g_qf_sett','g_lawn','g_asphalt';far=LV<1;st=(lambda v:v*2.2) if far else (lambda v:v)
    H=lambda x,y:qf_h(x,y) or 0.
    # square east of the building, slope and road
    Y=sorted(set(rng_(-28,0,st(4))+rng_(0,8,st(2))+rng_(8,32,24)+rng_(32,37.6,st(1.9))));terr(b,[43.2,49.4],Y,lambda x,y:qf_road(y),GR,'');Yb=sorted(set(rng_(37.6,90,st(4.4))+[45.]))
    terr(b,[43.2,49.4],Yb,lambda x,y:qf_road(y),AS,'n');terr(b,[34.2,43.2],sorted(set(rng_(34.1,90,st(4.4)))),lambda x,y:qf_road(y),GR,'n')
    terr(b,[49.4,51.4],[y for y in Yb if y>41.3]or[45,90],lambda x,y:qf_road(y)*(1-(x-49.4)/2),LW,'s')
    Ys=sorted(set(rng_(0,8,st(2))+[32.]+rng_(32,37.6,st(1.9))));terr(b,[49.4,51.2,53.,77.6],Ys,lambda x,y:qf_road(y)+(QF_SQ if y>=6 else 2.2+.4*y/6)*0+((_P['_tb'](_P['_SQZ'],y)-qf_road(y))*max(0,min(1,(x-49.4)/3.6))),GR,'sen')
    # south road down to the flat ground, bank on its east side
    Yr=rng_(-28,-9.8,st(4));terr(b,[49.4,52.],Yr,lambda x,y:qf_road(y)*(1-(x-49.4)/2.6),LW,'')
    # footways to the east on both sides of the square
    terr(b,rng_(49.4,72,st(3.8)),[37.6,41.4],lambda x,y:qf_pathn(x),GR,'n');terr(b,rng_(49.4,72,st(3.8)),[41.4,45.],lambda x,y:qf_pathn(x) if y<42 else 0.,LW,'w')
    terr(b,[49.4,58.9,69.9],[-5.2,-2.4],lambda x,y:qf_paths(x),GR,'')
    terr(b,[49.4,58.9],[-2.4,0],lambda x,y:qf_paths(x)+(2.2-qf_paths(x))*(y+2.4)/2.4,GR,'e');terr(b,[49.4,52.,58.9,69.9],[-9.8,-5.2],lambda x,y:qf_paths(x) if y>-6 else (qf_road(y)*max(0,(1-(x-49.4)/2.6))),LW,'')
    b.box(58.9,77.6,-2.55,-2.2,0,3.2,RB,'b') if False else None
    wallpath(b,[(59.,-2.4),(77.6,-2.4)][::1],0,2.95,.34);terr(b,[59.,77.6],[-2.06,0],lambda x,y:2.2,LW,'w')
    wallpath(b,[(77.6,37.95),(53.,37.95)],0,3.05,.34)
    # lawn beyond the square
    terr(b,rng_(77.6,103.6,st(4.4)),sorted(set(rng_(-2.2,2.2,st(2.2))+[20.]+rng_(37.4,41.6,st(2.1)))),qf_green,LW,'w')
    # south square, its bank to the flat ground and the way down
    Xs=[-1.4,8.3,28.6]+rng_(28.6,43.2,st(2.9))[1:];Yq=rng_(-20.5,-13.4,st(3.))+rng_(-13.4,-3.3,st(3.4))[1:];terr(b,Xs,Yq,qf_south,GR,'n');terr(b,Xs,[-28.,-26.8,-24.7,-22.6,-20.5],qf_south,LW,'');terr(b,rng_(-12.4,-1.4,st(2.75)),[-26.8,-24.7,-22.6,-20.5,-17.,-13.4],qf_south,LW,'n')
    terr(b,[8.3,11.85],[-3.3,2.9],lambda x,y:2.62,GR,'');terr(b,[-1.4,8.3],[-3.3,-.07],lambda x,y:2.55,'q_bed','w');b.face([(11.85,-3.3,2.62),(28.6,-3.3,2.62),(28.6,1.,2.62),(11.85,1.,2.62)],GR)
    terr(b,[28.6,43.2],[-3.3,4.1],lambda x,y:2.0,GR,'')
    # timber terrace among the plane trees [g03 g19]
    def dk(x0,x1,y0,y1):b.box(x0,x1,y0,y1,1.6,QF_FL,'q_deck','bt');b.face([(x0,y0,QF_FL),(x1,y0,QF_FL),(x1,y1,QF_FL),(x0,y1,QF_FL)],'q_deck');[b.face([(x0,y-.008,QF_FL+.004),(x1,y-.008,QF_FL+.004),(x1,y+.008,QF_FL+.004),(x0,y+.008,QF_FL+.004)],'q_pole') for y in (rng_(y0,y1,.145)[1:-1] if LV>1 else ())]
    dk(28.62,43.8,-.4,4.1);dk(28.62,32.1,-3.3,-.4);dk(32.1,41.6,-3.3,-1.9);b.face([(32.1,-1.9,2.06),(48.6,-1.9,2.06),(48.6,-.4,2.06),(32.1,-.4,2.06)],'g_gravel')
    if LV>0:
        n=130 if LV>1 else 44
        for i in range(n):x=28.62+13.*i/n;q4(b,x-.012,x+.012,1.6,QF_FL,-3.306,'q_hole')
    stairs(b,-3.3,-1.9,43.8,41.6,1.9,QF_FL,'q_deck',5,'x') if False else None
    for i in range(5):b.box(41.6,43.9-.42*i,-3.3,-1.9,1.5,1.9+.168*(i+1),'q_deck','bw')
    # brick steps at the south-east corner and along the colonnade
    b.box(43.15,47.5,7.,34.9,1.2,QF_FL,RB,'bwt');b.face([(43.15,4.1,QF_FL),(47.5,4.1,QF_FL),(47.5,34.9,QF_FL),(43.15,34.9,QF_FL)],GR)
    for i in range(4):b.box(43.8,47.5-.0*i,4.1-.38*(4-i),7.,1.5,2.05+.172*(i+0),RB,'bw')
    b.box(43.8,47.5,4.1,7.,1.4,QF_FL,RB,'bwt');b.box(47.5,47.9,2.5,8.,1.5,3.0,RB,'b')
    for i in range(4):b.box(38.8,47.5,34.9,34.9+.4*(4-i),1.2,2.05+.172*i,RB,'bs')
    b.box(38.8,43.15,34.1,34.9,1.2,QF_FL,RB,'bs');b.box(47.1,47.5,34.9,36.6,1.2,2.86,RB,'bs')
    # broad steps from the garden to the south square [g02]
    n=17 if LV>0 else 9;W=10.7/n
    for i in range(n):
        x0,x1,z=-12.1+W*i,-1.4 if i==n-1 else -12.1+W*(i+1),2.6*(i+1)/n;b.box(x0,x1,-13.,-3.6,0,z,'q_rise','bnet');b.face([(x0-.03,-13.,z),(x1,-13.,z),(x1,-3.6,z),(x0-.03,-3.6,z)],'granite')
        if LV>0:b.face([(x0-.03,-3.6,z-.05),(x0-.03,-13.,z-.05),(x0-.03,-13.,z),(x0-.03,-3.6,z)],'granite')
    if LV>0:                                                                                  # hand rail beside the planters [g02]
        P=[(-12.0+W*i,-6.75,2.6*i/n+.95) for i in range(0,n+1,4)]
        for p,q in zip(P,P[1:]):b.tube(p,q,.022,'q_cwin',6);b.tube((p[0],p[1],p[2]-.4),(q[0],q[1],q[2]-.4),.016,'q_cwin',5)
        for p in P:b.cyl(.02,p[2]-.95,p[2],'q_cwin',p[0],p[1],6)
    for y,s in((-3.6,1),(-13.4,1)):
        for k in range(4):b.box(-12.1+2.7*k,-12.1+2.7*(k+1),y,y+.4,0,min(3.1,.95+.65*k),'qf_block','b');b.box(-12.15+2.7*k,-12.05+2.7*(k+1),y-.04,y+.44,min(3.1,.95+.65*k),min(3.1,.95+.65*k)+.09,'q_wcap','')
    if LV>0:
        for i in range(4):b.box(-11.2+2.65*i,-9.6+2.65*i,-6.4-.0*i,-4.3,.0,.75+.65*i,'qf_block','b');b.face([(-11.1+2.65*i,-6.3,.76+.65*i),(-9.7+2.65*i,-6.3,.76+.65*i),(-9.7+2.65*i,-4.4,.76+.65*i),(-11.1+2.65*i,-4.4,.76+.65*i)],'q_bed')
def westgarden(b):
    """split-block walls and planted terraces before the west door [g07 g46, photo 2020]"""
    LW='q_bed'
    def bed(P,m):                                                                             # soil with closed sides: seen from the street the terraces must not float
        P=P if sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]))>0 else P[::-1];b.prism([p[:2] for p in P],-.02 if P[0][2]<1 else P[0][2]-.5 if P[0][2]<1.5 else P[0][2]-.85,P[0][2],'qf_block' if m==LW else m,mt=m)
    if LV<0:
        b.fill([(*p,.95) for p in ([(-.05,-3.4)]+[(-.05,19.1)]+QF_G1[1:])],'g_lawn');wallpath(b,QF_G1,0,1.);return
    wallpath(b,QF_G1,0,1.0);wallpath(b,QF_WN,0,1.0)
    A=[(-.05,-3.4),(-.05,19.0),(-2.7,18.7),(-4.4,16.8),(-5.9,14.8),(-7.6,15.1),(-10.8,18.9),(-12.2,19.6),(-13.5,19.2),(-14.6,17.7),(-14.6,10.3),(-14.4,6.2),(-11.7,-3.4)];bed([(*p,.86) for p in A],LW)
    bed([(-.05,27.1,.78),(-.05,32.7,.78),(-14.6,32.7,.78),(-14.4,30.8,.78),(-13.3,30.,.78),(-10.4,30.7,.78),(-7.7,31.4,.78),(-6.2,31.2,.78),(-4.6,30.1,.78),(-1.,27.2,.78)],LW);b.sweep([(-.05,32.7),(-14.6,32.7)],[(0,0),(0,.86),(-.0,.86)],'q_wall',False) if False else b.box(-14.7,-.05,32.7,33.0,0,.9,'qf_block','b')
    wallpath(b,QF_G2,.5,1.35);B_=[(-.05,-3.4),(-.05,16.7),(-4.6,16.7),(-4.8,14.2),(-6.5,12.6),(-9.,12.4),(-11.8,12.5),(-13.5,11.4),(-14.4,9.4),(-14.3,6.2),(-11.6,-3.4)];bed([(*p,1.24) for p in B_],LW)
    wallpath(b,QF_G3+[(-8.2,-3.4)],1.,2.1);bed([(*p,2.0) for p in [(-.05,-3.4),(-.05,5.4),(-3.5,5.6),(-4.9,6.7),(-6.5,7.1),(-7.5,6.5),(-7.9,5.3),(-8.,-3.4)]],LW)
    if LV>0:                                                                                  # low planting: clumps, hand rail of the ramp
        P=[(-10.4,31.),(-14.9,28.8)];wl=[(-3.2,20.4),(-6.,18.4),(-8.6,20.),(-11.4,21.4)]
        for p,q in zip(wl,wl[1:]):
            for z in(.55,.95):b.tube((*p,z),(*q,z),.022,'q_cwin',6)
        for p in wl:b.cyl(.025,0,.95,'q_cwin',*p,6)
        b.box(-7.6,-7.48,19.95,20.65,.0,2.15,'d_sign','b');b.box(-7.6,-7.48,20.65,20.69,0,2.15,'q_b2','b')
        with edge(b,(-7.6,20.65),(-7.6,19.95)):
            for i,(m,t) in enumerate((('q_b2','3F'),('q_b2','2F'),('q_b1','1F'),('q_b0','B1'))):
                z=1.62-.155*i;q4(b,0,.7,z,z+.15,-.008,m);text(b,t,.56,-.008,z+.03,.1,'d_sign',LAT,.01) if LV>1 else None
            text(b,'清芬园',.35,-.0,1.95,.12,'ink',HEI,.01) if LV>1 else None
    for x,y in QF_POSTS:
        for i in range(5):b.cyl(.085,.17*i,.17*(i+1),'q_yel' if i%2 else 'q_blk',x,y,12 if LV>0 else 6,i==4)
    if LV>0:                                                                                  # poles that stay the young trees of the west square [g06]
        for k,x,y,h,z,_ in _P['_QT']:
            if k=='ash#1' and x<-12:
                for a in range(4):t=math.radians(45+90*a);b.tube((x+1.3*math.cos(t),y+1.3*math.sin(t),0),(x+.1*math.cos(t),y+.1*math.sin(t),2.5),.045,'q_pole',6 if LV>1 else 4)
    wallpath(b,QF_CURL,0,.66);C=[(-.1,65.7),(-.2,69.1),(-1.5,70.6),(-4.6,71.4),(-8.,71.8),(-9.1,71.1),(-8.9,69.8),(-7.4,69.),(-3.4,66.4)];bed([(*p,.55) for p in C],'g_lawn')
def mound(b):
    """grass mound with block wall round the north tip [g08 g09 g10 g12 g13]"""
    M=QF_MOUND;n=len(M)
    if LV>=0:
        wallpath(b,M[:13][::-1],0,.85);T=[qf_mwall(k) for k in range(12,n-1)];Q=[(p,q) for p,q in zip(M[12:],M[13:])]
        for (p,q) in Q:                                                                       # steps along the service road
            k=max(1,round(math.dist(p,q)/1.6))
            for i in range(k):
                a,c=[(p[0]+(q[0]-p[0])*t/k,p[1]+(q[1]-p[1])*t/k) for t in(i,i+1)];y=(a[1]+c[1])/2;z=_P['_tb']([(88.6,3.55),(96.,2.45),(101.4,1.45),(106.,.9)],y);wallpath(b,[c,a],0,[z])
    # surface: from the wall to the foot of the building
    O=[];N=30 if LV>0 else 14;S=[0]
    for p,q in zip(M,M[1:]):S.append(S[-1]+math.dist(p,q))
    def at(P,S,t):
        d=t*S[-1]
        for i in range(len(P)-1):
            if d<=S[i+1]+1e-9:u=(d-S[i])/(S[i+1]-S[i]);return P[i][0]+(P[i+1][0]-P[i][0])*u,P[i][1]+(P[i+1][1]-P[i][1])*u
        return P[-1]
    I=[(16.6,72.0),(22.,79.3),(27.,86.),(31.2,91.6),(31.31,91.9),(31.9,92.35),(32.7,92.5),(33.5,92.25),(34.1,91.5),(34.25,88.9)];SI=[0]
    for p,q in zip(I,I[1:]):SI.append(SI[-1]+math.dist(p,q))
    K=7 if LV>0 else 3
    def pt(i,j):
        o,q=at(M,S,i/N),at(I,SI,(i/N)**.82);t=j/K;x,y=o[0]+(q[0]-o[0])*t,o[1]+(q[1]-o[1])*t
        zo=max(.74,_P['_tb']([(80.,.74),(101.,.8)],y) if i<N*.66 else _P['_tb']([(88.6,3.4),(96.,2.3),(101.4,1.35),(106.,.78)],o[1]));zi=max(.6,qf_mz(*q)) if q[1]<84 else 3.6;u=t*t*(3-2*t);return x,y,zo+(max(zi,zo)-zo)*u
    for i in range(N):
        for j in range(K):
            a,c,d,e=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1);b.face([d,c,a],'g_lawn');b.face([e,d,a],'g_lawn')
    if LV<1:return
    import random as R;r=R.Random(3)
    def rock(x,y,z,s):
        k=7;L=[[(x+s*m*(1+.35*r.random())*math.cos(2*math.pi*i/k+h)*1.5,y+s*m*(1+.3*r.random())*math.sin(2*math.pi*i/k+h),z+s*h_) for i in range(k)] for m,h_,h in((1.,-.35,0),(1.05,.25,.2),(.6,.62,.1))]
        for A_,B_ in zip(L,L[1:]):
            for i in range(k):j=(i+1)%k;b.face([A_[i],A_[j],B_[j]],'q_rock');b.face([A_[i],B_[j],B_[i]],'q_rock')
        b.fill(L[-1],'q_rock')
    for x,y,s in((12.6,80.6,.75),(13.8,81.6,.5),(18.4,87.,.8),(19.6,87.6,.5),(26.,99.6,.6),(15.,85.2,.35)):rock(x,y,surf(pt,N,K,x,y),s)
    if LV>1:                                                                                  # poles that stay the young pines
        for k,x,y,h,z,_ in _P['_QT']:
            if k.startswith('redpine'):
                for a in range(4):t=math.radians(45+90*a);b.tube((x+1.5*math.cos(t),y+1.5*math.sin(t),z),(x+.12*math.cos(t),y+.12*math.sin(t),z+2.7),.045,'q_pole',6)
def surf(pt,N,K,x,y):
    P=[pt(i,j) for i in range(N+1) for j in range(K+1)];return min(P,key=lambda p:(p[0]-x)**2+(p[1]-y)**2)[2]
def exits(b):
    """two exits of the basement on the east square: rounded brick walls with bands of bricks set at an angle [g52 g15]"""
    import random as R
    for k,P in enumerate((QF_EXA,QF_EXB)):
        z0,zt=2.2,QF_SQ+(3.05 if k==0 else 3.0);b.prism(P,z0 if SCAN else 1.8,zt,RB,mt='q_roof')
        if LV<0:continue
        b.sweep(P,[(.03,zt-.1),(.03,zt+.02),(-.22,zt+.02),(-.22,zt)],'q_cap',True)
        r=R.Random(4+k);n=len(P);s=0
        i=max(range(n),key=lambda i:math.dist(P[i],P[(i+1)%n]))
        for i in range(n):
            p,q=P[i],P[(i+1)%n];L=math.dist(p,q)
            if LV>0:
                dr=i==(n-1 if k==0 else 7)
                with edge(b,p,q):                                                              # slanting swarms of pushed-out bricks
                    for u in range(int(L/.24)):
                        x=u*.24+.04
                        if dr and L*.42-.3<x<L*.42+2.:continue
                        for c in range(22 if LV>1 else 11):
                            z=QF_SQ+.45+c*(.108 if LV>1 else .216);ph=(s+x)*1.15+1.5*math.sin((s+x)*.33+k)-(z-2.6)*1.5
                            if math.sin(ph)>.12 and x+.2<L:b.face([(x,-.004,z),(x+.2,-.085,z),(x+.2,-.085,z+.055),(x,-.004,z+.055)],RB);b.face([(x+.2,-.085,z),(x+.21,0,z),(x+.21,0,z+.055),(x+.2,-.085,z+.055)],'q_hole');b.face([(x,-.004,z+.055),(x+.2,-.085,z+.055),(x+.21,0,z+.055)],RB);b.face([(x,-.004,z),(x+.21,0,z),(x+.2,-.085,z)],RB)
            s+=L
        # door openings towards the building side
        p,q=(P[-1],P[0]) if k==0 else (P[7],P[8]);L=math.dist(p,q)
        with edge(b,p,q):q4(b,L*.42,L*.42+1.9,QF_SQ,QF_SQ+2.4,-.02,'q_hole')
# ==================================================================
def qingfen(s):
    b=s.b;A=math.radians(s.A);c,n=math.cos(A),math.sin(A);dx,dy=Q_O[0]-s.cx,Q_O[1]-s.cy
    b.push(Matrix.Translation((dx*c+dy*n,-dx*n+dy*c,0))@Matrix.Rotation(math.radians(Q_A)-A,4,'Z'))
    westfront(b);northwest(b);tip(b);portico(b);southeast(b);kitchen(b);roofs(b);exits(b);westgarden(b)
    if not SCAN:ground(b);mound(b)
    b.pop()
