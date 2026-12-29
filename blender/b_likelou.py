"""理科楼 (building 20710857) with its court, and 天文台 (1070554922) on its hill. Rebuilt from photographs; facts, measurements and what is inferred: research/b_likelou.md, photos ref/likelou and ref/bld_west.
likelou(s), observatory(s) take the place of the functions of the same name in z_sci_west.py, extra() returns amphitheatre, court furniture and hill. The small helpers (walls, windows, arches) are those of z_sci_west.py, fetched when a
function runs, because that module imports this one. Everything stands in the frame of its building; levels and outlines shared with the ground come from patch_likelou.py. Textures lk_*: blender/b_likelou_tex.py."""
from zkit import *
import patch_likelou as LKP
LK_SIZE=dict(lk_brick=2,lk_conc=4,lk_pave=7.8,lk_paved=2*1.95*2**.5,lk_stage=2.4,lk_ivy=1.6,lk_tower=3,lk_base=3,lk_crazy=4,lk_hill=8,lk_seam=3.6);SIZE.update(LK_SIZE);[SIZE.setdefault(k,4) for k in('g_lawn','g_lawn_dark','g_litter','g_soil')];SIZE.setdefault('g_slab_old',8)
_h=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(1,3,5)))
PLAIN.update(lk_ivy1=(_h('#304d1b'),.95,0),lk_ivy2=(_h('#3f6424'),.95,0),lk_ivy3=(_h('#527c30'),.95,0),lk_green=(_h('#3f9d74'),.55,.05),lk_greend=(_h('#2b7455'),.55,.05),lk_gran=(_h('#ada596'),.85,0),lk_barb1=(_h('#54222a'),.7,0),lk_barb2=(_h('#6d2c33'),.7,0),lk_wood=(_h('#a08464'),.7,0),lk_lamp=(_h('#3b3431'),.5,.3),lk_disc=(_h('#cfc4ae'),.5,0),
  lk_joint=(_h('#8f8674'),.9,0),lk_jointd=(_h('#5d5f5c'),.9,0),lk_door=((.045,.042,.042),.32,.6),lk_dome=(_h('#b4b8bd'),.33,.55),lk_rib=(_h('#6f7479'),.45,.4),lk_soff=(_h('#a39a86'),.9,0),lk_iron=(_h('#6a3a35'),.55,.1),lk_blue=(_h('#2563ae'),.4,0),lk_coping=(_h('#c3bbac'),.8,0),lk_step=(_h('#8f877b'),.85,0),lk_kerb=(_h('#d3cab9'),.8,0))
def _z():
    import z_sci_west as Z
    for k,v in vars(Z).items():
        if k not in globals():globals()[k]=v
# ------------------------------------------------------------------ Boston ivy, dense and dark: bulging sheet with ragged edges, single leaves on top of it when near
def vine(b,x0,x1,z0,z1,rng,holes=(),dens=1.,low=None,high=None,thick=.16,y=0,leaves=1.,edge_=None,ms=('lk_ivy','lk_ivy1','lk_ivy2','lk_ivy3'),lv=None):
    """on a wall frame. dens .5 half cover .. 1.3 closed; low(x)/high(x): ragged limits; holes (x0,x1,z0,z1) kept free; edge_: cover thins out towards edge_[0]"""
    lv=LV if lv is None else lv;c={2:.28,1:.48,0:.95,-1:3.2}[lv];nx=max(1,round((x1-x0)/c));nz=max(1,round((z1-z0)/c));dx,dz=(x1-x0)/nx,(z1-z0)/nz;n1,n2,n3=Noise(rng,1.7),Noise(rng,.55),Noise(rng,.9)
    lo=low or (lambda x:z0-9);hi=high or (lambda x:z1+9)
    def cov(x,z):
        v=(dens-.5)*1.5+(n1(x,z*.6)-.5)*1.5+(n2(x,z)-.5)*.5
        if edge_:v=min(v,(x-edge_[0])*.22-.35+(n1(x*1.3,z)-.5)*2.2)
        if lv>=0:
            v=min(v,(z-lo(x))*1.2+(n2(x*2.2,3)-.5)*1.3,(hi(x)-z)*1.4+(n2(x*1.7,9)-.5)*.8+.2)
            for a,d,e,g in holes:
                if a-1<x<d+1 and e-1<z<g+1:v=min(v,max(a-x,x-d,e-z,z-g)*4+.05+(n2(x*2,z*2)-.5)*.25)
        else:
            v=min(v,z-lo(x)+.5,hi(x)-z+.5)
        return v
    C=[[cov(x0+dx*(i+.5),z0+dz*(j+.5))>0 for j in range(nz)] for i in range(nx)];at=lambda i,j:0<=i<nx and 0<=j<nz and C[i][j];D={}
    def P(i,j):
        if (i,j) not in D:
            k=sum(at(i-p,j-q) for p in(0,1) for q in(0,1));x,z=x0+dx*i,z0+dz*j;d=.02+(thick*(.35+1.1*n3(x,z)) if k==4 else 0)
            if k<4 and lv>=0:x=min(max(x+rng.uniform(-.3,.3)*dx,x0),x1);z=min(max(z+rng.uniform(-.3,.3)*dz,z0),z1)
            D[i,j]=(x,y-d,z)
        return D[i,j]
    for i in range(nx):
        for j in range(nz):
            if C[i][j]:b.face([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],ms[0],None,lv>0)
    if lv<1 or not leaves:return
    n=int((x1-x0)*(z1-z0)*(40 if lv>1 else 6)*leaves);s0=.11 if lv>1 else .19;SH=[(0,.35),(-.62,.18),(-.5,-.35),(0,-1.05),(.5,-.35),(.62,.18)] if lv>1 else [(0,.4),(-.6,-.1),(0,-1.),(.6,-.1)]
    for _ in range(n):
        x,z=rng.uniform(x0,x1),rng.uniform(z0,z1);v=cov(x,z)
        if v<-.03 or z<.05:continue
        i,j=min(nx-1,int((x-x0)/dx)),min(nz-1,int((z-z0)/dz));d=.03+(thick*(.35+1.1*n3(x,z)) if C[i][j] and v>.12 else .03)+rng.uniform(0,.06);l=s0*rng.uniform(.8,1.4);a=rng.gauss(0,.45);t=rng.uniform(.12,.65);ca,sa=math.cos(a),math.sin(a);q=[]
        for u,w in SH:uu,ww=(u*ca-w*sa)*l,(u*sa+w*ca)*l;q.append((x+uu,y-d-(l*.3-ww)*t*.8,z+ww))
        b.face(q,ms[1] if rng.random()<.45 else rng.choice((ms[2],ms[2],ms[1],ms[3])))
# ------------------------------------------------------------------ 理科楼
def likelou(s):
    _z()
    b,lv,rng=s.b,s.lv,s.rng;BR='lk_brick';CC='lk_conc';GR='sw_seam';AX=8.6;ZP,ZT=13.8,15.2;AR=4.1;SL=(4.6,8.0,11.5);WH=1.9;YN,YM,HS,NY,PA,AH=2.,-7.4,30.8,38.4,8.75,4.55      # court face and south face of the south bar, half its length, north end of the wings, half width and height of the passage bay
    V0=len(b.v);EX=[]                                                                                                    # everything above the ground floor is lifted by .8 at the end, see `lift`
    def ac(*a):i_=len(b.v);acu(*a);EX.append((i_,len(b.v)))
    W=sty(cv=2,rh=(.70,),rm='sw_fr',rev=.16,half=.45);W3=sty(cv=(.33,.67),rh=(.70,),rm='sw_fr',rev=.16,half=.45);WN=sty(cv=(),rh=(.70,),rm='sw_fr',rev=.16,half=.4);WT=sty(cv=2,rh=(.12,.36,.5,.74),rm='sw_fr',rev=.16,half=0,g=(('sw_teal',3),('glass',1)))
    def spand(u,w,k):
        if lv<1 or not k:return
        z=SL[k]-.42;b.box(u-w/2+.06,u+w/2-.06,-.035,0,z-.86,z,BR,'n');b.box(u-w/2-.05,u+w/2+.05,-.05,0,z+.32,z+.41,'sw_brickd','n')
    def sq(u):
        if lv>0:
            for r,y,m in((.30,-.03,'sw_brickd'),(.23,-.034,BR)):Q(b,u-r,u+r,12.45-r,12.45+r,m,y)
    pipe=lambda u,z0=AR:b.box(u-.06,u+.06,-.16,-.03,z0,ZP+.1,'alu_white','') if lv>=0 else None
    CE,CW,DE,DW=(49,11.6),(-31.8,11.6),(AX+HS,YN),(AX-HS,YN);q=[(-43.6,8),(-43.6,-.8),(-33.6,-10),(AX-34,-10),(AX-34,YM),(AX+34,YM),(AX+34,-9.2),(57.9,-9.2),(60.6,-6.6),(60.6,10.2),(58.4,10.2),(58.4,NY),(49,NY),CE,DE,DW,CW,(-31.8,NY),(-41.2,NY),(-41.2,8)]
    # ---- wings to the court: narrow window, then four bays of window pairs
    def wing(p,r,flip):
        L=math.dist(p,r);U=lambda s_:L-s_ if flip else s_
        with edge(b,p,r):
            o=[]
            for k,z in enumerate(SL):
                g=[(1.0,.95,WN)]+[(4.75+6.12*i+e*1.42,1.75,W) for i in range(4) for e in(-1,1)]
                for u,w,S in g:u=U(u);o.append((u-w/2,u+w/2,z,z+WH,S));spand(u,w,k)
            wl(b,0,L,AR,ZP,BR,o,lv,rng)
            for u in(2.05,13.8,19.8):sq(U(u))
            for u in(8.1,L-.45):pipe(U(u))
            if lv>0:[b.box(U(u)-.09,U(u)+.09,-.24,0,5.55,5.95,'sw_black','n') for u in(2.05,7.4,13.8,19.8)]                                # wall lanterns
            # ground floor behind the arcade
            g=[(U(4.8+6*i)-1.5,U(4.8+6*i)+1.5,1.0,3.1,W3) for i in range(4)];wl(b,0,L,0,AR,BR,g,lv,rng)
            if lv>=0:
                for i in range(int(L/1.9)):
                    if rng.random()<.72:ac(b,1+1.9*i,AR+.05,-.05)
    wing(CW,(-31.8,NY),0);wing((49,NY),CE,1)
    # ---- court side of the south bar, u from the axis
    def sbar(y,rot,court):
        with b.at(AX,y,0,rot):
            o=[];HL=HS if court else 34
            for e in(-1,1):
                [o.append((*sorted((e*2.72,e*3.8)),z0_,z1_,sty(cv=(.5,),rh=r_,rm='sw_fr',rev=.12,half=h_,g=g_))) for z0_,z1_,r_,h_,g_ in((8.0,9.8,(),.5,(('sw_gl1',2),('glass',1))),(9.8,11.65,(),0,(('sw_teal',2),('sw_teal2',1))),(11.65,13.4,(.68,),.4,(('glass',2),('sw_gl2',1))))];o.append((*sorted((e*6.2,e*7.95)),SL[2],SL[2]+WH,W));[o.append((*sorted((e*6.2,e*7.95)),z0_,z1_,sty(cv=2,rh=r_,rm='sw_fr',rev=.16,half=h_,g=g_))) for z0_,z1_,r_,h_,g_ in((4.6,6.5,(.3,),.4,(('glass',2),('sw_gl2',1))),(6.5,8.4,(.5,),0,(('sw_teal2',1),('sw_teal',1))),(8.4,10.5,(.68,),.4,(('glass',2),('sw_gl2',1))))]
                for c in((12,18,24) if court else ()):
                    for d in(-1.55,0,1.55):o.append((e*(c+d)-.55,e*(c+d)+.55,SL[2],SL[2]+WH,WN if lv<1 else sty(cv=(.5,),rh=(.70,),rm='sw_fr',rev=.16,bar=.045,half=.4)));spand(e*(c+d),1.1,2)
                    for d in(-1.32,1.32):
                        for k in(0,1):o.append((e*(c+d)-.85,e*(c+d)+.85,SL[k],SL[k]+WH,W));spand(e*(c+d),1.7,k)
                    sq(e*(c+3));pipe(e*(c+3.3)) if c==18 else None
                    if lv>0:b.box(e*(c+3)-.09,e*(c+3)+.09,-.24,0,5.55,5.95,'sw_black','n')
                for k in range(3):o.append((e*28.2-.45,e*28.2+.45,SL[k],SL[k]+WH,WN)) if court else None
                pipe(e*9.15,AR if court else 11.5);pipe(e*(HL-.3)) if court else None;sq(e*4.9)
            o.append((-2.1,2.1,8.0,13.4,None))
            for x0,x1,z_ in((-HL,-PA,AR if court else 4.),(-PA,PA,AH),(PA,HL,AR if court else 4.)):wl(b,x0,x1,z_,ZP,BR,[w_ for w_ in o if x0<=w_[0]<x1],lv,rng)
            [b.box(*sorted((e*6.2,e*7.95)),.02,.16,z_-.04,z_+.04,'sw_fr','we') for e in(-1,1) for z_ in(6.5,8.4) if lv>=0]
            # glazing over the passage: flat panes at both sides, in the middle a square box of 2.2 m standing out .5 under a brick fascia; concrete balcony with a stepped front, balconettes [lk350 lk107 lk163]
            Y=-.5;X=1.09;BZ=((8.0,9.8,'sw_gl1'),(9.8,11.65,'sw_teal'),(11.65,13.4,'glass'))
            def pane(l,nx,cur):
                for z0_,z1_,m_ in BZ:Q(b,0,l,z0_,z1_,m_)
                if lv>0 and cur:
                    for z0_,z1_ in((8.05,9.7),(11.75,12.8)):Q(b,l*.06,l*(.30 if nx==2 else .5),z0_,z1_,'sw_curt',-.004);Q(b,l*.72,l*.95,z0_,z1_,'sw_curt',-.004) if nx==2 else None
                if lv<0:return
                for i in range(nx+1):x=l*i/nx;b.box(max(0,x-.05),min(l,x+.05),-.06,0,8.0,13.4,'sw_fr','nbt' if 0<i<nx else 'bt')
                for z in(8.05,9.8,11.65,12.85,13.36):b.box(0,l,-.05,0,z-.05,z+.05,'sw_fr','nwe')
            for p,r,nx,cu in(((-2.1,.12),(-X,.12),1,1),((-X,.12),(-X,Y),1,0),((-X,Y),(X,Y),2,1),((X,Y),(X,.12),1,0),((X,.12),(2.1,.12),1,1)):
                with edge(b,p,r):pane(math.dist(p,r),nx,cu)
            for e in(-1,1):f=[(e*2.1,0,8.0),(e*2.1,.12,8.0),(e*2.1,.12,13.4),(e*2.1,0,13.4)];b.face(f if e<0 else f[::-1],BR);f=[(e*2.1,0,13.4),(e*X,0,13.4),(e*X,.12,13.4),(e*2.1,.12,13.4)];b.face(f if e>0 else f[::-1],BR)
            b.box(-X-.04,X+.04,Y-.04,0,13.4,13.86,BR,'n');b.box(-3.9,3.9,-1.05,0,6.65,7.95,CC,'n');b.box(-2.1,2.1,-1.4,-1.05,6.65,7.95,CC,'n')
            for e in(-1,1):b.box(*sorted((e*5.75,e*8.4)),-.95,0,10.5,11.5,CC,'n')
            if court and lv>=0:
                for e in(-1,1):
                    for i in range(9):
                        if rng.random()<.8:ac(b,e*(9.9+1.95*i),AR+.05,-.05)
            if not court:return
            # creeper: closed from the arch up to the balcony and over the whole eastern half as high as the parapet, west of the axis thinning out [lk350 lk352 理科樓 蒙民偉理科館]
            H=[(a+.04,c-.04,z+.05,g-.04) for a,c,z,g,_ in o]+[(-1.2,1.2,8.0,14.2)];S_=[(-4.35,4.35,0,3.75),(-3.6,3.6,0,3.98),(-2.4,2.4,0,4.18),(-1.2,1.2,0,4.27),(-8.6,-6.4,0,2.75),(6.4,8.6,0,2.75)]
            vine(b,-3.95,-2.05,6.4,7.98,rng,(),1.3,y=-1.07,thick=.12);vine(b,-2.15,2.15,6.4,7.98,rng,(),1.3,y=-1.42,thick=.12);vine(b,2.05,3.95,6.4,7.98,rng,(),.95,y=-1.07,thick=.12);[vine(b,*sorted((e*5.7,e*8.45)),10.45,11.5,rng,(),1.15 if e<0 else .6,y=-.97,thick=.10) for e in(-1,1)]
            vine(b,-27.5,-8.7,AR,ZT-.05,rng,H,.92,None,lambda x:14.9+.7*math.sin(x*.8+1)-max(0,-x-21)*.8,thick=.13);vine(b,-8.8,8.8,2.7,ZT-.2,rng,H+S_,1.25,lambda x:2.75+.35*math.sin(x*2.3),lambda x:(12.9 if x<0 else 11.4)+1.1*math.sin(x*.7),thick=.18);vine(b,8.3,10.4,AR,ZT+.05,rng,H,1.1,thick=.14);vine(b,10.3,21,AR,ZP,rng,H,.74,None,lambda x:12.9-.62*(x-10),thick=.10)
            for e in(-1,1):
                for i in range(3 if lv>0 else 0):x=e*rng.uniform(2.6,8.);vine(b,x-.15,x+.15,rng.uniform(2.2,2.8),3.4,rng,(),1.2,thick=.1,y=.02,leaves=2)
    sbar(YN,180,True);sbar(YM,0,False)
    for (p,r) in(((-33.6,-10),(AX-34,-10)),((AX+34,-9.2),(57.9,-9.2))):      # ends of the bar, standing 2.2 m further south than its middle
        L=math.dist(p,r)
        with edge(b,p,r):wl(b,0,L,0,ZP,BR,[(L*(i+.5)/n-.85,L*(i+.5)/n+.85,z_,z_+WH,W) for n in [max(1,int(L/3.6))] for i in range(n) for z_ in(1.,)+SL],lv,rng)
    for x,e,yo in((AX-34,1,-10),(AX+34,-1,-9.2)):f=[(x,yo,0),(x,YM,0),(x,YM,ZP),(x,yo,ZP)];b.face(f if e>0 else f[::-1],BR)
    # ground floor of the south bar with the open passage
    with b.at(AX,YN,0,180):
        for e in(-1,1):x0,x1=sorted((e*PA,e*HS));wl(b,x0,x1,0,AR,BR,[(e*c-1.5,e*c+1.5,1.0,3.1,W3) for c in(12,18,24)],lv,rng)
    with b.at(AX,YM,0,0):[b.face([(x0,0,0),(x1,0,0),(x1,0,4.),(x0,0,4.)],BR) for x0,x1 in((-34,-PA),(PA,34))]
    b.face([(AX-PA,YN,AH-.1),(AX+PA,YN,AH-.1),(AX+PA,YM,AH-.1),(AX-PA,YM,AH-.1)],'sw_concw')
    # the passage bay is flush with the wall above it on both fronts: arch of 9 m between piers, a square-headed way through at either side on a floor two steps up [lk163 lk350 理科樓]
    AO=[(-4.5,4.5,0,3.15,1.15),(-8.7,-6.3,0,2.85,.01),(6.3,8.7,0,2.85,.01)]
    for e in(-1,1):
        x=AX+e*PA;f=[(x,YM,0),(x,YN,0),(x,YN,AH),(x,YM,AH)];b.face(f if e<0 else f[::-1],BR)
        for y0,y1 in((YM+.35,YM+1.5),(-3.4,-2.2),(YN-1.5,YN-.35)):
            x=AX+e*5.4;b.box(x-.88,x+.88,y0,y1,0,AH-.1,BR,'bt');b.box(x-.94,x+.94,y0-.06,y1+.06,0,1.0,'sw_gran','b') if y0<YM+1 or y0>0 else None
        x0,x1=sorted((AX+e*6.32,AX+e*8.73));b.box(x0,x1,YM-.05,YN+.05,0,.3,'sw_gran','b')
        if lv>=0:
            b.box(x0-.15,x1+.02,YM-.45,YM-.05,0,.15,'sw_gran','b');c_=(x0+x1)/2
            for r_,z_ in((1.75,.15),(1.35,.30)):b.prism([(c_+r_*math.cos(math.pi*j/10),YN+.05+r_*.8*math.sin(math.pi*j/10)) for j in range(11)],0,z_,'sw_gran')      # half-round steps to the court [off_likelou]
        if lv>0:
            with b.at(AX+e*(PA-.01),-3.2,0,90 if e<0 else -90):Q(b,-.6,.6,.3,2.5,'sw_fr',-.02);Q(b,-.52,.52,.32,2.42,'glass',-.03)
    for y,rot in((YM,0),(YN,180)):
        with b.at(AX,y,0,rot):
            archw(b,-PA,PA,0,AH,BR,AO,.42,True,n=12 if lv>0 else 5)
            for x0,x1 in((-6.36,-4.44),(4.44,6.36)):b.box(x0,x1,-.06,.5,0,1.0,'sw_gran','b')
            i_=len(b.v)
            if lv>0 and not rot:                                                                                       # soldier course round the arch
                w,h=4.5,1.15;Rr=(w*w+h*h)/(2*h);zc_=3.15-(Rr-h);a0_=math.asin(w/Rr);T=[-a0_+2*a0_*j/14 for j in range(15)]
                for t,u in zip(T,T[1:]):b.face([(Rr*math.sin(t),-.03,zc_+Rr*math.cos(t)),(Rr*math.sin(u),-.03,zc_+Rr*math.cos(u)),((Rr+.42)*math.sin(u),-.03,zc_+(Rr+.42)*math.cos(u)),((Rr+.42)*math.sin(t),-.03,zc_+(Rr+.42)*math.cos(t))],'sw_brickd');b.face([((Rr+.42)*math.sin(t),-.03,zc_+(Rr+.42)*math.cos(t)),((Rr+.42)*math.sin(u),-.03,zc_+(Rr+.42)*math.cos(u)),((Rr+.42)*math.sin(u),0,zc_+(Rr+.42)*math.cos(u)),((Rr+.42)*math.sin(t),0,zc_+(Rr+.42)*math.cos(t))],'sw_brickd')
            EX.append((i_,len(b.v)))
    # ---- arcade round the court: segmental arches on piers with pointed granite caps
    def arcade(p,r,ops,x0=0,x1=None,ivyd=1.35,both=False,piers=(),low=2.95,hh=2.45,iv=None):
        L=math.dist(p,r)
        if lv<0:                                                                                   # far: a band over plain piers
            x1_=L if x1 is None else x1;E_=[x0]+[v for c,w in sorted(ops) for v in(c-w/2,c+w/2)]+[x1_]
            with edge(b,p,r):
                b.box(x0,x1_,-.12 if ivyd else 0,.42,2.7,AR+.16,'lk_ivy' if ivyd else BR,'')
                for u,v in zip(E_[::2],E_[1::2]):b.box(u,v,0,.42,0,2.7,BR,'bt') if v-u>.05 else None
            return
        with edge(b,p,r):
            x1_=L if x1 is None else x1;archw(b,x0,x1_,0,AR,BR,[(c-w/2,c+w/2,0,2.35,.95) for c,w in ops],.42,True,n=10);b.box(x0,x1_,-.1,.52,AR,AR+.16,CC,'b');b.face([(x0,-.1,AR),(x0,0,AR),(x1_,0,AR),(x1_,-.1,AR)],CC)
            for u in piers:
                b.box(u-.42,u+.42,-.24,0,.95,2.65,BR,'nbt');b.box(u-.48,u+.48,-.30,0,0,.95,'sw_gran','nb');P=[(u-.46,-.28,2.65),(u+.46,-.28,2.65),(u,-.28,3.0)];b.face(P,'sw_gran');b.face([P[1],(u+.46,0,2.65),(u,0,3.0),P[2]],'sw_gran');b.face([(u-.46,0,2.65),P[0],P[2],(u,0,3.0)],'sw_gran')
                if both and lv>=0:b.box(u-.46,u+.46,.36,.5,0,.95,'sw_gran','b')
            if ivyd:vine(b,*(iv or (x0,x1_)),1.9,AR+.28,rng,[(c-w/2+.1,c+w/2-.1,0,hh) for c,w in ops],ivyd,lambda x:low+.35*math.sin(x*2.1)+(0 if any(abs(x-c)<w/2 for c,w in ops) else -.5*rng.random()),y=-.02,thick=.34,edge_=iv)
    
    # south arcade (seen from the court it runs right to left)
    i_=len(b.v)
    YA=YN+4;TA=4*math.tan(math.pi/8);p,r=(DE[0]-TA,YA),(DW[0]+TA,YA);L=math.dist(p,r);m=L/2;ops=[(m+e*c,4.7) for e in(-1,1) for c in(12.3,18.3,24.3)]
    for x0,x1,o_ in((0,m-PA,[q_ for q_ in ops if q_[0]<m]),(m+PA,L,[q_ for q_ in ops if q_[0]>m])):arcade(p,r,o_,x0,x1,piers=[m+e*c for e in(-1,1) for c in(9.3,15.3,21.3) if x0<m+e*c<x1],ivyd=1.5,low=.9,hh=1.7)
    for e in(-1,1):                                                                                                     # end walls of the arcades beside the passage, creeper hanging round the corner
        x=AX+e*PA;pp,rr=((x,YN),(x,YA)) if e<0 else ((x,YA),(x,YN))
        with edge(b,pp,rr):
            Q(b,0,4,0,AR,BR);b.box(0,4,-.1,.3,AR,AR+.16,CC,'b');b.box(0,4,-.06,0,0,.95,'sw_gran','nwe')
            if lv>=0:Q(b,1.5,2.5,.3,2.3,'sw_black',-.02);b.face([(1.5,-.02,2.3),(2.5,-.02,2.3),(2.0,-.02,2.85)],'sw_black')
            vine(b,0,4,1.6,AR+.35,rng,(),1.35,lambda u:2.9+.4*math.sin(u*3),y=-.02,thick=.26)
        f=[(x+e*.42,YN,0),(x+e*.42,YA-.42,0),(x+e*.42,YA-.42,AR),(x+e*.42,YN,AR)];b.face(f if e>0 else f[::-1],BR)
    for sg,(p,r),bl in((-1,((-27.8,13.26),(-27.8,54)),NY),(1,((45,56),(45,13.26)),NY)):
        L=math.dist(p,r);n=7;k=L/n;eo=lambda k,n:[((a+c)/2,c-a) for i in range(n) for a,c in [(k*i+(1.06 if i==0 else .525),k*(i+1)-(1.06 if i==n-1 else .525))]];ops=eo(k,n);arcade(p,r,ops,piers=[k*i if 0<i<n else (.55 if i==0 else L-.55) for i in range(n+1)],low=2.75,iv=(9.5,L) if sg>0 else None)
        # outer side north of the wing, and the flat roof
        X=-31.8 if sg<0 else 49;Y1=54 if sg<0 else 56;n=3;pp,rr=((X,Y1),(X,bl)) if sg<0 else ((X,bl),(X,Y1));L2=Y1-bl;k=L2/n
        arcade(pp,rr,eo(k,n),piers=[k*i if 0<i<n else (.55 if i==0 else L2-.55) for i in range(n+1)],ivyd=.9 if sg<0 else 0)
    zr=AR+.02;Rf=lambda *P:(b.face([(x,y,zr) for x,y in P],'sw_roof'),b.face([(x,y,AR-.12) for x,y in P[::-1]],'sw_concw'))
    Rf(CW,(-27.8,13.26),(-27.8,54),(-31.8,54));Rf((45,13.26),CE,(49,56),(45,56));Rf(DW,(AX-PA,YN),(AX-PA,YA),(DW[0]+TA,YA));Rf((AX+PA,YN),DE,(DE[0]-TA,YA),(AX+PA,YA))
    for x0,x1,y in((-31.8,-27.8,54),(45,49,56)):b.face([(x1,y,AR-.13),(x0,y,AR-.13),(x0,y,AR+.03),(x1,y,AR+.03)],CC)
    EX.append((i_,len(b.v)))
    # ---- cut corners: frontispieces 物理 (SE) and 數學 (SW) with their porches
    for (p,r,nm,arc) in((CE,DE,'物理',1),(DW,CW,'數學',0)):
        L=math.dist(p,r);M=L/2
        with edge(b,p,r):
            b.push(Matrix.Translation((M,0,0)));o=[(e*5.97-.5,e*5.97+.5,z,z+WH,WN) for e in(-1,1) for z in SL]
            wl(b,-M,M,AR,ZP,BR,o,lv,rng);[spand(e*5.97,1.0,k) for e in(-1,1) for k in(1,2)];dx0,dx1=(.35,2.25) if arc else (-2.25,-.35);wl(b,-M,M,0,AR,BR,[(dx0,dx1,.75,3.3,None)],lv,rng);None
            F=-1.5;HB=5.15
            body=[(-HB,AR),(HB,AR),(HB,15.15),(3.5,15.15),(3.5,15.75),(1.35,15.75),(1.35,14.55),(-1.35,14.55),(-1.35,15.75),(-3.5,15.75),(-3.5,15.15),(-HB,15.15)];rec=rect(-3.4,3.4,5.9,13.55)
            b.fill([(x,F,z) for x,z in body],BR,[[(x,F,z) for x,z in rec]])
            for e in(-1,1):
                f=[(e*HB,F,AR),(e*HB,0,AR),(e*HB,0,15.15),(e*HB,F,15.15)];b.face(f if e>0 else f[::-1],BR);f=[(e*3.4,F,5.9),(e*3.4,.15,5.9),(e*3.4,.15,13.55),(e*3.4,F,13.55)];b.face(f if e<0 else f[::-1],BR)
                x0,x1=sorted((e*3.42,e*(HB+.06)));b.box(x0,x1,F-.07,.25,15.15,15.72,CC,'');x0,x1=sorted((e*1.35,e*3.56));b.box(x0,x1,F-.07,.25,15.75,16.32,CC,'');f=[(e*3.5,F,15.7),(e*3.5,0,15.7),(e*3.5,0,15.8),(e*3.5,F,15.8)]
                f=[(e*1.35,F,14.55),(e*1.35,0,14.55),(e*1.35,0,15.75),(e*1.35,F,15.75)];b.face(f if e<0 else f[::-1],BR)
            for x0,x1,z0,z1 in((-HB,HB,ZT-.1,15.15),(1.35,3.5,15.1,15.75),(-3.5,-1.35,15.1,15.75)):b.face([(x1,.2,z0),(x0,.2,z0),(x0,.2,z1),(x1,.2,z1)],BR)
            b.box(-1.35,1.35,F,.2,14.4,14.55,CC,'b');b.box(-1.35,1.35,-.35,.15,15.05,15.45,CC,'we')
            if arc:
                k=12 if lv>0 else 5;seg=lambda w,zs,h:[(w*(2*i/k-1),zs-((w*w+h*h)/(2*h)-h)+math.sqrt(max(0,((w*w+h*h)/(2*h))**2-(w*(2*i/k-1))**2))) for i in range(k+1)]
                O=[(-1.95,16.32)]+seg(1.95,16.33,.62)+[(1.95,16.32)];I=[(-1.35,15.7)]+[(1.35*(2*i/k-1),16.02) for i in range(k+1)]+[(1.35,15.7)]      # a flat arch over a square opening, a curved green sheet behind it [off_likelou]
                g_=[(.55*math.sin(t),15.95-1.35*(t/1.5708)**.9) for t in [1.5708*i/5 for i in range(6)]]
                for (u,z),(v,w) in zip(g_,g_[1:]):b.face([(-1.35,F+.95-u,w if 0 else z),(-1.35,F+.95-v,w),(1.35,F+.95-v,w),(1.35,F+.95-u,z)],'lk_green')
            else:O=[(-1.95,16.32),(-1.95,16.55),(-1.5,16.55),(0,17.45),(1.5,16.55),(1.95,16.55),(1.95,16.32)];I=[(-1.35,15.7),(-1.35,16.0),(-1.05,16.1),(0,16.8),(1.05,16.1),(1.35,16.0),(1.35,15.7)]
            y0,y1=F-.07,.25
            for (a,c,d,e_) in zip(O,O[1:],I[1:],I):
                b.face([(e_[0],y0,e_[1]),(d[0],y0,d[1]),(c[0],y0,c[1]),(a[0],y0,a[1])],CC);b.face([(a[0],y1,a[1]),(c[0],y1,c[1]),(d[0],y1,d[1]),(e_[0],y1,e_[1])],CC);b.face([(a[0],y0,a[1]),(c[0],y0,c[1]),(c[0],y1,c[1]),(a[0],y1,a[1])],CC);b.face([(e_[0],y1,e_[1]),(d[0],y1,d[1]),(d[0],y0,d[1]),(e_[0],y0,e_[1])],CC)
            for e in(-1,1):f=[(e*1.95,y0,16.3),(e*1.95,y0,16.33)]
            # lintel, plaque, recess with two white columns and the canted glass bay
            b.box(-3.55,3.55,F-.14,.15,13.0,13.58,CC,'');b.box(-1.15,1.15,F-.85,F+.1,13.62,14.72,'sw_white','n');text(b,nm,0,F-.85,13.86,.72,'sw_ink',LB,.04,1.45) if lv>0 else None
            b.box(-3.4,3.4,F,.15,5.75,5.9,CC,'b');Q(b,-3.4,3.4,5.9,13.0,'sw_fr',.14)
            for e in(-1,1):
                b.cyl(.37,5.9,13.0,'white',e*2.95,F+.42,20 if lv>1 else 12 if lv>0 else 6,False)
                if lv>0:[b.lathe([(.374,z-.01),(.374,z+.01)],'sw_concj',16,e*2.95,F+.42) for z in(7.3,8.7,10.1,11.5)]
            G=[(-2.45,.13),(-1.62,F+.25),(1.62,F+.25),(2.45,.13)]
            for i,nx in((0,1),(1,3),(2,1)):
                a,c=G[i],G[i+1];l=math.dist(a,c)
                with edge(b,a,c):
                    Q(b,0,l,5.95,13.0,'sw_gl1');Q(b,.05,l-.05,8.75,10.35,'sw_teal',-.004);Q(b,.05,l-.05,10.4,12.9,'sw_gl2',-.003)
                    if nm=='數學':Q(b,.05,l-.05,6.5,8.7,'sw_curtr',-.004)
                    if lv>=0:
                        X=[0,l*.24,l*.76,l] if nx==3 else [0,l]
                        for x in X:b.box(x-.06,x+.06,-.07,0,5.95,13.0,'sw_fr','nbt')
                        for z in(6.02,8.1,8.72,10.38,12.3,12.94):b.box(0,l,-.055,0,z-.05,z+.05,'sw_fr','nwe')
                        if nx==3 and lv>0:
                            for z0,z1 in((6.05,8.05),(10.42,12.25)):b.box(l/2-.035,l/2+.035,-.05,0,z0,z1,'sw_fr','nbt')
                            for z in(6.5,6.75):b.tube((.05,-.1,z),(l-.05,-.1,z),.018,'steel',5)
            b.box(-1.95,1.95,F-.55,F+.3,4.95,5.92,CC,'');
            if lv>0:
                for e in(-1,1):b.tube((e*4.35,F-.15,6.1),(e*4.35,F-.15,6.45),.07,'bronze',6);b.box(e*4.35-.04,e*4.35+.04,F-.12,F,6.3,6.38,'bronze')
            i_=len(b.v)                                                                                                  # porch over the arcade line, all creeper; granite steps
            D=-5.35;PW=4.45;ZF=.75;archw_=[(-2.5,2.5,0,2.9,.95)]
            b.push(Matrix.Translation((0,D,0)));archw(b,-PW,PW,0,4.95,BR,archw_,.6,True)
            for e in(-1,1):
                x0,x1=sorted((e*2.85,e*PW));b.box(x0,x1,-.12,1.35,4.95 if lv<0 else 3.9,5.75,BR,'b');b.box(x0-.06,x1+.06,-.18,1.41,5.75,5.9,CC,'');b.box(*sorted((e*2.5,e*3.25)),-.06,.66,0,1.6,'sw_gran','b')
                f=[(e*PW,0,0),(e*PW,1.4,0),(e*PW,1.4,4.95),(e*PW,0,4.95)];b.face(f if e>0 else f[::-1],BR);xi=e*(PW-.04);f=[(xi,.6,0),(xi,1.4,0),(xi,1.4,4.3),(xi,.6,4.3)];b.face(f[::-1] if e>0 else f,BR)
            b.pop();b.box(-PW,PW,D-.06,D+.66,4.95,5.1,CC,'');b.face([(-PW,D+.6,4.97),(PW,D+.6,4.97),(PW,0,4.97),(-PW,0,4.97)],'sw_roof');b.face([(-PW,0,4.3),(PW,0,4.3),(PW,D+.6,4.3),(-PW,D+.6,4.3)],'sw_concw')
            for e in(-1,1):f=[(e*PW,D+1.4,AR),(e*PW,0,AR),(e*PW,0,4.97),(e*PW,D+1.4,4.97)];b.face(f if e>0 else f[::-1],BR);f=[(e*PW,D+.6,0),(e*PW,0,0),(e*PW,0,4.3),(e*PW,D+.6,4.3)];b.face(f[::-1] if e>0 else f,BR);xw=e*(PW+.03);f=[(xw,-3.58,0),(xw,0,0),(xw,0,AR),(xw,-3.58,AR)];b.face(f if e>0 else f[::-1],BR)
            b.box(-PW+.02,PW-.02,D+.62,0,0,ZF,'sw_gran','b');steps(b,-3.9,3.9,D+.3,ZF,'sw_gran',.36,.0);Q(b,dx0,dx1,ZF,3.3,'glass',.12);leafdoor(b,dx0,dx1,ZF,3.3,.1,'sw_fr',2) if lv>=0 else None
            if lv>0:board(b,-.25 if arc else .25,1.35,.42,2.1,'物理系' if arc else '数学科学系','sw_white','sw_ink',.06,.3)
            if lv>=0:
                for e in(-1,1):b.box(e*5.2-.7,e*5.2+.7,D-1.5,D-.85,.5,.98,'lk_coping','');b.box(e*5.2-.5,e*5.2+.5,D-1.4,D-.95,0,.5,BR,'bt')
            vine(b,-PW-.05,PW+.05,.1,6.1,rng,[(-2.3,2.3,0,2.95)]+([(-3.2,-2.2,0,2.2)] if arc else [(2.2,3.2,0,1.7)]),1.5,lambda x:.1 if abs(x)>3.1 else 1.6,lambda x:6.1 if abs(x)>2.9 else 5.3,thick=.40,y=D-.02);[vine(b,*sorted((e*2.85,e*(PW+.05))),3.4,6.05,rng,(),1.5,thick=.25,y=D-.2) for e in(-1,1)]
            for e in(-1,1):
                pp,rr=((-PW,0),(-PW,D)) if e<0 else ((PW,D),(PW,0))                                          # its sides, over the arcade roof
                with edge(b,pp,rr):u0,u1=(1.4,5.35) if e<0 else (0,3.95);vine(b,u0,u1,AR,5.9,rng,(),1.5,None,lambda u:5.4,thick=.22,y=-.02)
            for e in(-1,1):
                for i in range(4 if lv>0 else 0): # hanging sprays in the opening
                    x=e*rng.uniform(.2,2.2);vine(b,x-.16,x+.16,rng.uniform(1.9,2.6),3.8,rng,(),1.2,thick=.1,y=D+.25,leaves=2)
            b.push(Matrix.Translation((0,-4,0)))
            for e in(-1,1):x0,x1=sorted((e*PW,e*(M-TA)));wl(b,x0,x1,0,AR,BR);b.box(x0,x1,-.1,.52,AR,AR+.16,CC,'b');b.face([(x1,.42,0),(x0,.42,0),(x0,.42,AR),(x1,.42,AR)],BR);vine(b,x0,x1,.2,AR+.3,rng,(),1.4,y=-.02,thick=.30)
            b.pop()
            for e in(-1,1):f=[(e*PW,0,zr),(e*PW,-4,zr),(e*(M-TA),-4,zr),(e*M,0,zr)];b.face(f if e>0 else f[::-1],'sw_roof');f=[(x,y,AR-.12) for x,y,_ in f];b.face(f[::-1] if e>0 else f,'sw_concw')
            EX.append((i_,len(b.v)))
            if arc:vine(b,-HB,HB,AR,15.4,rng,[(-3.6,3.6,5.9,13.6),(-1.5,1.5,13.4,15.9),(-1.2,1.2,5.,5.9)],.95,None,lambda x:15.3-.5*(abs(x)<2.6),y=F,thick=.14);[vine(b,*sorted((e*HB,e*M)),AR,ZP,rng,[(e*5.97-.45,e*5.97+.45,z,z+WH) for z in SL],.95 if e>0 else .72,thick=.10) for e in(-1,1)]
            else:vine(b,-HB,HB,AR,6.6,rng,[(-1.9,1.9,4.9,6.7)],.6,None,lambda x:5.6+.9*math.sin(x*1.7),y=F,thick=.10)
            b.pop()
    # ---- outer walls, ends, parapet
    ow=lambda L:[(L*(i+.5)/n-.85,L*(i+.5)/n+.85,z,z+WH,W) for n in [max(1,int(L/3.25))] for i in range(n) for z in(.95,)+SL]
    for i in(0,1,7,8,9,10,11,17,18,19):
        p,r=q[i],q[(i+1)%20];L=math.dist(p,r)
        with edge(b,p,r):
            if i in(11,17):wl(b,0,L,0,ZP,BR,[(7.7,8.9,6.75,9.0,WN)] if i==17 else [(4.2,5.4,11.7,13.3,WN)],lv,rng)
            else:wl(b,0,L,0,ZP,BR,ow(L) if L>3.5 else [],lv,rng)
            if i in(9,19):pipe(L*.45,0)
            if i==11:vine(b,0,L,10.6,ZT+.02,rng,[(4.2,5.4,11.7,13.3)],1.2,thick=.2)
            if i==17:[(b.box(x-.45,x+.45,-.5,-.02,12.0,13.6,'acbox',''),[b.fill([(x+.3*math.cos(t*math.pi/5),-.505,z+.3*math.sin(t*math.pi/5)) for t in range(10)],'grille') for z in(12.42,13.18)]) for x in(5.0,6.65)] if lv>=0 else None
    cap(b,q,ZP,ZT,CC,.06,.32,ZP);flat(b,q,14.25,'sw_roof')
    # ivy hanging over the northern half of the east wing
    with edge(b,(49,NY),CE):H=[(26.8-u-.9,26.8-u+.9,z,z+WH) for z in SL for u in(24.53,21.69,18.41,15.57)];vine(b,0,8.2,AR,ZT+.1,rng,H,1.0,lambda x:4+x*.55,thick=.13);vine(b,7.5,14.5,ZP-1.0,ZT+.05,rng,H,.72,None,lambda x:15.2-max(0,x-10)*.25,thick=.10);vine(b,7,11,7,11,rng,H,.6,thick=.1)
    # ---- green metal roof, dormers
    zb=14.2;d_=lambda a,d:((a-d)/2,(a+d)/2);C1=[d_(-37.5,43.8),d_(-37.5,23.4),d_(-21.4,23.4),d_(-21.4,43.8)];C2=[(2*AX-x,y) for x,y in C1][::-1]
    W_=lambda x0,x1:Pitch([(x0,3.2),(x1,3.2),(x1,37.3),(x0,37.3)],zb,.55,'ghhh')                                             # the ridges of the wings and of the south bar run into the higher corner roofs
    roof(b,[W_(-40.5,-32.4),W_(2*AX+32.4,2*AX+40.5),Pitch([(-30.4,-6.4),(2*AX+30.4,-6.4),(2*AX+30.4,1.),(-30.4,1.)],zb,.73,'hghg'),Pitch(C1,zb,.77),Pitch(C2,zb,.77)],'lk_seam',.10,'lk_green')
    for e in(-1,1):x=AX+e*39;f=[(x,-6.4,zb),(x,1.,zb),(x,-2.7,zb+2.7)];b.face(f if e>0 else f[::-1],'lk_green')
    def dorm(x,y,rot,hw,sl):
        zR=zb+hw*sl
        with b.at(x,y,0,rot):
            f=-(hw-.75);zf=zb+.75*sl-.1;w=1.8;zt0,zt1=zR-.06,zb+1.98
            if lv<0:
                Q(b,-w,w,zf-.1,zt1,'sw_void',f);b.face([(-w,f,zt1),(w,f,zt1),(w,0,zt0),(-w,0,zt0)],'lk_seam')
                for e in(-1,1):v=[(e*w,f,zf-.1),(e*w,0,zR-.1),(e*w,f,zt1)];b.face(v if e>0 else v[::-1],'lk_green')
                return
            b.face([(-w,f,zf-.1),(w,f,zf-.1),(w,f,zt1),(-w,f,zt1)],'lk_green')
            for e in(-1,1):v=[(e*w,f,zf-.1),(e*w,0,zR-.1),(e*w,f,zt1)];b.face(v if e>0 else v[::-1],'lk_green')
            b.box(-w-.08,w+.08,f-.12,f,zt1-.02,zt1+.08,'lk_greend','n');b.face([(-w-.08,f-.12,zt1+.08),(w+.08,f-.12,zt1+.08),(w+.08,-.05,zt0+.1),(-w-.08,-.05,zt0+.1)],'lk_seam')
            for e in(-1,1):v=[(e*(w+.08),f-.12,zt1-.02),(e*(w+.08),-.05,zt0),(e*(w+.08),-.05,zt0+.1),(e*(w+.08),f-.12,zt1+.08)];b.face(v if e>0 else v[::-1],'lk_greend')
            Q(b,-1.3,1.3,zf+.22,zt1-.28,'sw_void' if lv<1 else 'sw_gl1',-.0+f-.01)
            if lv>0:
                for x_ in(-.43,.43):b.box(x_-.03,x_+.03,f-.05,f,zf+.22,zt1-.28,'sw_fr','nbt')
                b.box(-1.36,1.36,f-.07,f,zt1-.30,zt1-.22,'lk_greend','n')
    for e in(-1,1):
        for c in(12,18,24):
            for r in(0,180):dorm(AX+e*c,-2.7,r,3.7,.73)
        for y in(20.2,26.2,32.2):
            for r in(90,-90):dorm(AX+e*45.05,y,r,4.05,.55)
    # ---- lift: the upper storeys stand .8 m higher over the court than their storey numbers say (aerial and lk163 agree)
    J=0;EX.sort();LM={i for i,m_ in enumerate(b.mats) if m_[:6]=='lk_ivy' and len(m_)>6};LF=set();ex=[i for a,c in EX for i in range(a,c)];ex=set(ex)
    for f,m_ in zip(b.f,b.m):                                                                                            # single leaves are moved whole
        if m_ in LM and f[0]>=V0:
            LF.update(f);t=0 if f[0] in ex else .8*min(1,max(0,(sum(b.v[i][2] for i in f)/len(f)-4.33)/.22))
            for i in f:x,y,z=b.v[i];b.v[i]=(x,y,z+t)
    for i in range(V0,len(b.v)):
        while J<len(EX) and i>=EX[J][1]:J+=1
        if J<len(EX) and EX[J][0]<=i:continue
        if i in LF:continue
        x,y,z=b.v[i];b.v[i]=(x,y,z+.8*min(1,max(0,(z-4.33)/.22)))
    # ---- annexes: west (ivy, glass roof), east round a light court, L-wing to the south-east
    WA=sty(cv=2,rh=(.7,),rm='sw_fr',rev=.16,half=.4)
    ww,wb=(1.7,3.3) if lv>=0 else (3.4,6.6)
    zt=block(s,[(-64,7.9),(-41.25,7.9),(-41.25,NY),(-33.3,NY),(-33.3,41.8),(-64,41.8)],[3.7,3.5],BR,WA,ww,1.9,1.0,wb,pz=.9,blank=(1,2,3),cm=CC)
    for p,r,d in(((-33.3,NY),(-33.3,41.8),1.4),((-33.3,41.8),(-64,41.8),1.35),((-64,41.8),(-64,7.9),1.25),((-64,7.9),(-43.7,7.9),.9)):
        with edge(b,p,r):L=math.dist(p,r);vine(b,0,L,.1,8.0,rng,[(x-.95,x+.95,z,z+1.9) for n in [int((L-1.4)/3.3+.35) if L>5 else 0] for i in range(n) for x in [.7+(L-1.4)*(i+.5)/n] for z in(1.0,4.7)],d,thick=.2,leaves=.4)
    x0,x1,y0,y1=-57.0,-41.9,14.6,31;b.box(x0,x1,y0,y1,zt,zt+.75,'sw_conc','bt');top(b,x0,x1,y0,y1,zt+.75,'sw_glroof')
    if lv>=0:
        for i in range(8):x=x0+(x1-x0)*i/7;b.box(x-.05,x+.05,y0,y1,zt+.75,zt+.82,'frame_al','b')
        for i in range(8):y=y0+(y1-y0)*i/7;b.box(x0,x1,y-.05,y+.05,zt+.75,zt+.80,'frame_al','b')
        cond(b,-37.2,39.9,zt+.35,2,1.15);cond(b,-35.3,39.0,zt,1);b.box(-37.8,-35.5,39.4,40.4,zt+.25,zt+.35,'steel','');b.box(-37.7,-35.6,39.5,40.3,zt,zt+.06,'conc','b')
        if lv>0:[b.tube(P0,P1,.07,'alu_white',6) for P0,P1 in(((-38.9,38.3,zt+2.75),(-42.6,38.3,zt+2.45)),((-38.9,38.3,zt+2.75),(-38.9,38.3,zt+.3)),((-42.6,38.3,zt+2.45),(-43.6,38.7,zt+.4)))]
        cond(b,-61,17,zt,1);cond(b,-61,20,zt,1);cond(b,-56,10.5,zt,4,1.6);cond(b,-45.5,34,zt,2,1.4);b.box(-61.8,-59,23,28,zt,zt+1.1,'steel','b')
    EA=[(57.6,-5.2),(82.4,-5.2),(82.2,41.7),(50.6,41.7),(50.6,NY),(57.6,NY)];zt=block(s,EA,[3.5,3.3,3.2],BR,WA,ww,1.8,1.0,wb,pz=1.0,holes=[R(59.6,72.3,14.3,31.8)],blank=(3,4,5),cm=CC)
    with edge(b,EA[2],EA[3]):vine(b,0,31.6,.1,11.0,rng,(),1.4,thick=.2,leaves=.4)
    with edge(b,EA[3],EA[4]):vine(b,0,3.3,.1,11.0,rng,(),1.4,thick=.2,leaves=.4)
    if lv>=0:cond(b,64,36,zt,2,1.6);cond(b,52.6,40,zt,1);cond(b,76,20,zt,1);cond(b,77,33,zt,2,1.5);cond(b,63,5,zt,1);b.box(74.6,76.5,36,38,zt,zt+1.6,'conc','b')
    LW=[(47.8,-3),(48.3,-45.1),(84.2,-45.1),(84.1,-30.2),(57.9,-30.4),(57.6,-3)];zt=block(s,LW,[3.8,3.6],BR,WA,ww,1.9,1.0,wb,pz=1.0,blank=(5,),cm=CC)
    if lv>=0:cond(b,56,-26,zt,1);cond(b,68,-37,zt,4,1.8);cond(b,61,-41,zt,3,1.4);cond(b,76,-36,zt,2,1.6);b.box(50,52.5,-39,-36,zt,zt+2.2,'conc','b')
    # ---- octagonal lecture hall south-west with a short link
    cx,cy=-49.9,-18.3;O=[(cx+8.62*math.cos(math.radians(22.5+45*i)),cy+8.62*math.sin(math.radians(22.5+45*i))) for i in range(8)];I=[(cx+(x-cx)*.56,cy+(y-cy)*.56) for x,y in O];E=[(cx+(x-cx)*1.03,cy+(y-cy)*1.03) for x,y in O]
    for i,(p,r,L) in enumerate(edges(O)):
        with edge(b,p,r):wl(b,0,L,0,5.4,BR,[(L/2-1.5,L/2+1.5,1.2,3.8,W3)] if i%2 else [],lv,rng)
    b.sweep(O,[(0,5.4),(.22,5.4),(.22,6.3),(0,6.3)],CC,True)
    for i in range(8):
        j=(i+1)%8;b.face([(*E[i],6.3),(*E[j],6.3),(*I[j],8.7),(*I[i],8.7)],GR);ridge(b,(*E[i],6.32),(*I[i],8.72),.12,'sw_green')
    b.sweep(I,[(-.0,8.6),(.12,8.7),(.12,8.95),(-.25,8.95),(-.25,8.8)],'sw_greend',True);flat(b,I,8.82,GR);flat(b,E[::1],6.3,CC)
    with b.at(-38.7,-7.0,0,-46):b.box(-1.7,1.7,-7.2,1.5,0,3.7,BR,'bt');b.box(-1.8,1.8,-7.3,1.6,3.7,4.1,CC,'');[Q(b,-1.3,1.3,.5,3.0,'glass',-7.21)]
    south_pavilions(b,lv,rng,AX,BR,CC,YM)
    # ---- open pavilions at the north ends of the arcades
    for x,y in((-30.9,57.5),(48.1,59.5)):
        with b.at(x,y,0,0):
            h=3.5
            if lv<0:b.box(-h,h,-h,h,3.4,6.6,BR,'');[b.box(e*2.9-.6,e*2.9+.6,g*2.9-.6,g*2.9+.6,0,3.4,BR,'bt') for e in(-1,1) for g in(-1,1)];continue
            for a in range(4):
                b.push(Matrix.Rotation(math.pi/2*a,4,'Z')@Matrix.Translation((0,-h,0)));archw(b,-h,h,0,5.6,BR,[(-2.3,2.3,0,3.1,1.35)],.75,True,n=10);[b.box(e*2.9-.62,e*2.9+.62,-.07,0,0,1.0,'sw_gran','nb') for e in(-1,1)]
                if lv>0:Q(b,-3.0,3.0,4.95,5.1,'sw_brickd',-.01)
                b.pop()
            O=R(-h,h,-h,h);b.sweep(O,[(0,5.6),(.12,5.6),(.12,6.6),(-.8,6.6),(-.8,5.6),(0,5.6)],CC,True)
            for i in range(4):
                a=[(-2.7,-2.7),(2.7,-2.7),(2.7,2.7),(-2.7,2.7)];p,r=a[i],a[(i+1)%4];b.face([(*p,6.3),(*r,6.3),(0,0,8.0)],'sw_glroof');b.face([(*r,6.26),(*p,6.26),(0,0,7.96)],'sw_glroof');b.tube((*p,6.33),(0,0,8.05),.05,'sw_fr',5 if lv>0 else 3)
# ---- the two pavilions of the south front: ground floor and one tall floor of three bays, cut inner corner with a glazed strip [141 143 147 163]
def south_pavilions(b,lv,rng,AX,BR,CC,YM):
    ZB,ZC=11.5,13.15;F=-3.8;pk=(('sw_gl1',3),('glass',2),('sw_gl2',1));tl=(('sw_teal2',3),('sw_teal',1));K=dict(rm='sw_fr',rev=.18,bar=.055)
    lo=sty(cv=(.25,.5,.75),rh=(.72,),g=pk,half=.55,cm='sw_curtr',**K);top_=sty(cv=(.25,.5,.75),rh=(.70,),g=pk,half=.5,**K);te=sty(cv=(.33,.67),rh=(),g=tl,half=0,**K);mid=sty(cv=(.25,.5,.75),rh=(.72,),g=pk,half=.6,cm='sw_curtr',**K)
    def strip(a,c,e,n):                                                                                                # five bands, clear and teal in turn
        S=lambda g,cm,h:sty(cv=(.5,) if n>1 else (),rh=(),g=g,half=h,cm=cm,**K);r='sw_curtr' if e<0 else 'sw_curt';return [(a,c,1.1,3.85,S(pk,r,.9 if e<0 else .3)),(a,c,3.85,5.5,S(tl,r,0)),(a,c,5.5,7.35,S(pk,r,.9)),(a,c,7.35,9.35,S(tl,r,0)),(a,c,9.35,11.1,S(pk,'sw_curt',.9))]
    with b.at(AX,YM,0,0):
        for e in(-1,1):
            q=[(8.75,0),(8.75,-.35),(11.2,-1.15),(11.3,F),(34,F),(34,0)]
            if e<0:q=[(-x,y) for x,y in q][::-1]
            N_={0:'in',1:'face',2:'ret',3:'front',4:'end'}
            for i in range(5):
                p,r=q[i],q[i+1];L=math.dist(p,r);k=N_[i if e>0 else 4-i];ops=[]
                if k=='front':
                    for c in(18.8,25.0,30.9):x=c-11.3 if e>0 else 34-c;ops+=[(x-2.1,x+2.1,1.2,3.75,lo),(x-2.1,x+2.1,5.5,7.5,mid),(x-2.1,x+2.1,7.5,9.2,te),(x-2.1,x+2.1,9.2,11.0,top_)]
                if k=='face':ops=strip(*((L-1.25,L-.03) if e>0 else (.03,1.25)),e,2)
                if k=='ret':ops=strip(*((.03,1.9) if e>0 else (L-1.9,L-.03)),e,1)
                with edge(b,p,r):
                    wl(b,0,L,0,ZB,BR,ops,lv,rng);[b.box(o_[0],o_[1],.02,.18,o_[2]-.04,o_[2]+.04,'sw_fr','we') for o_ in ops if lv>=0 and any(abs(o_[2]-p_[3])<1e-6 for p_ in ops)];b.box(0,L,-.07,0,0,1.05,'sw_gran','nb')
                    free=[(0,L)] if k not in('face','ret') else [(0,ops[0][0]),(ops[0][1],L)]
                    if lv>=0:
                        for u,v in free:
                            if v-u>.1:b.box(u,v,-.05,0,4.86,4.98,BR,'nwe');b.box(u,v,-.03,0,11.05,11.12,'sw_brickd','nwe') if lv>0 and k=='front' else None
                    if k=='face' and lv>=0:                                                                           # downpipe with hopper beside the inner corner
                        x=.25 if e>0 else L-.25;b.box(x-.06,x+.06,-.17,-.05,.1,11.7,'sw_concw','n');b.box(x-.15,x+.15,-.22,0,11.7,12.05,'sw_concw','n')
                        for z in(3.,6.,9.) if lv>0 else ():b.box(x-.09,x+.09,-.19,-.03,z,z+.06,'sw_concw','n')
                    if lv>=0:[acu(b,x,.12,-.12) for x in((1.0,2.2,3.3,9.8) if e>0 and k=='front' else (.75,) if k=='face' and e>0 else (L-1.35,) if k=='face' else (14.,) if k=='front' else ())]
                    if e>0 and k=='front':vine(b,0,9.6,.1,7.6,rng,[(o[0]+.1,o[1]-.1,o[2]+.1,o[3]-.1) for o in ops],1.05,None,lambda x:3.2+4*math.exp(-((x-4.6)/2.6)**2)+.5*math.sin(x*3),thick=.14)
            cap(b,q,ZB,ZC,CC,.06,.32,ZB+.6);flat(b,q,ZB+.7,'sw_roof')
# ------------------------------------------------------------------ sunken amphitheatre: brick risers under pale copings, grass on every tread, five flights; needs the hole LKP.LK_HOLE in the ground
def _blocks(b,x0,x1,y0,y1,z0,z1,m='lk_brick',c=.08,t=.17,cm='lk_coping'):
    b.box(x0,x1,y0,y1,z0,z1,m,'bt');b.box(x0-c,x1+c,y0-c,y1+c,z1,z1+t,cm,'')
def amphi():
    _z();cx,cy,A,_=frame(20710857);b=B('b_likelou_amphitheatre');lv=LV;ZL=-2.0;GS='g_lawn';T=[LKP.lk_amp(k) for k in range(7)];Z=[0,-.25,-.6,-.95,-1.3,-1.65,ZL];NE,SW,BW,CX,AX=LKP.LK_NE,LKP.LK_SW,LKP.LK_BW,LKP.LK_CX,LKP.LK_MX;SX=LKP.LK_SX
    for k in range(6):
        a,c=T[k],T[k+1]
        for j in range(5):
            f=[a[j],a[j+1],c[j+1],c[j]];zo,zi=(-.02,Z[1]+.10) if k==0 else (Z[k+1]+.12,Z[k+1]+.12 if k<5 else ZL)       # turf stands a little above the coping
            b.face([(*f[0],zo),(*f[1],zo),(*f[2],zi),(*f[3],zi)],GS);p,r=c[j+1],c[j]
            if k<5:
                L=math.dist(p,r)
                with edge(b,p,r):
                    if lv<0:b.box(0,L,0,.36,Z[k+2],Z[k+1]+.05,'lk_coping','nbwe');continue
                    b.box(0,L,.04,.46,Z[k+2],Z[k+1]+.02,'sw_brick','nbwet');b.box(0,L,0,.46,Z[k+1]+.02,Z[k+1]+.14,'lk_kerb','nwe')
    b.fill([(*p,ZL) for p in T[6]],GS)
    # five flights: four on the corners, two more against the side walls; a strip of red pavers leads to each from the ring
    def flight(P,wd):
        if lv<0:
            u,v=P[0],P[6];l=math.dist(u,v)
            with b.at(u[0],u[1],0,math.degrees(math.atan2(v[1]-u[1],v[0]-u[0]))):b.face([(0,-wd,.012),(l,-wd,ZL+.1),(l,wd,ZL+.1),(0,wd,.012)],'lk_step')
            return
        for k in range(6):
            u,v=P[k],P[k+1];dx,dy=v[0]-u[0],v[1]-u[1];l=math.hypot(dx,dy);n=2 if k else 1
            with b.at(u[0],u[1],0,math.degrees(math.atan2(dy,dx))):
                if k==0:
                    f=[(-.05,-wd,.012),(l+.02,-wd,Z[1]+.13),(l+.02,wd,Z[1]+.13),(-.05,wd,.012)];b.face(f,'lk_pave')
                    for s_ in(-1,1):h=[(-.05,s_*wd,.012),(-.05,s_*wd,-.4),(l+.02,s_*wd,-.5),(l+.02,s_*wd,Z[1]+.13)];b.face(h if s_<0 else h[::-1],'lk_coping')
                else:
                    for h in range(n):b.box(l*h/n-.0,l*(h+1)/n+.04,-wd,wd,ZL-.05,Z[k]-(Z[k]-Z[k+1])*(h+1)/n+.13+(0 if k<5 else -.02),'lk_step','b')
    for j in(1,2,3,4):flight([T[k][j] for k in range(7)],1.0)
    for s_ in(0,5):flight([(T[k][s_][0],(NE+SW-.6)/2) for k in range(7)],(SW-.6-NE)/2)
    # rim: low granite planter with the clipped hedge (data/trees.json) on it, open at the flights
    for j in range(5):
        p,r=T[0][j],T[0][j+1];L=math.dist(p,r)
        with edge(b,p,r):
            ht=.78 if j==0 else .44                                                                                      # the western wall is the high one [蒙民偉理科館]
            x0,x1=(1.35 if j else .1),L-(1.35 if j<4 else .1);b.box(x0,x1,.10,1.45,-.3,ht,'lk_gran','bt');q=[(x0+.16,.26),(x1-.16,.26),(x1-.16,1.29),(x0+.16,1.29)];o=[(x0,.10),(x1,.10),(x1,1.45),(x0,1.45)]
            if lv<1:b.face([(*v,ht) for v in o],'lk_gran')
            else:
                b.fill([(*v,ht) for v in o],'lk_gran',[[(*v,ht) for v in q]]);b.face([(*v,ht-.06) for v in q],'g_soil')
                for i in range(4):u,v=q[i],q[(i+1)%4];b.face([(*v,ht-.06),(*u,ht-.06),(*u,ht),(*v,ht)],'lk_gran')
                for i in range(1,int((x1-x0)/1.2)):x=x0+1.2*i;Q(b,x-.006,x+.006,.02,ht-.02,'lk_joint',.096)
            if j in(1,2,3) and lv>=0:                                                                                 # brick posts with pale caps at the heads of the flights
                for x in(x0-.02,x1+.02):b.box(x-.22,x+.22,1.5,1.94,-.45,.05,'lk_brick','bt');b.box(x-.27,x+.27,1.45,1.99,.05,.17,'lk_coping','')
    # stage with cut corners, back wall, side walls stepping down to it, two corridors with steps from the ring
    SZ=ZL+.32;S_=[(AX-8.9,50.6),(AX-6.4,47.4),(AX+6.4,47.4),(AX+8.9,50.6)];ys=SW-.3
    b.prism(S_+[(AX+8.9,ys),(AX-8.9,ys)],ZL-.05,SZ,'lk_coping',False)
    I=[(AX-8.52,50.8),(AX-6.23,47.78),(AX+6.23,47.78),(AX+8.52,50.8)];O=S_
    for i in range(3):b.face([(*O[i],SZ),(*O[i+1],SZ),(*I[i+1],SZ),(*I[i],SZ)],'lk_coping')
    b.face([(*O[0],SZ),(*I[0],SZ),(AX-8.52,ys,SZ),(AX-8.9,ys,SZ)],'lk_coping');b.face([(*O[3],SZ),(AX+8.9,ys,SZ),(AX+8.52,ys,SZ),(*I[3],SZ)],'lk_coping');b.fill([(*p,SZ) for p in I+[(AX+8.52,ys),(AX-8.52,ys)]],'lk_stage');b.face([(AX-8.9,ys,SZ),(AX+8.9,ys,SZ),(AX+SX,ys,SZ),(AX+SX,BW,SZ),(AX-SX,BW,SZ),(AX-SX,ys,SZ)],'lk_stage')
    for e in(-1,1):f=[(AX+e*8.9,ys,ZL-.05),(AX+e*(SX+.1),ys,ZL-.05),(AX+e*(SX+.1),ys,SZ),(AX+e*8.9,ys,SZ)];b.face(f if e>0 else f[::-1],'lk_coping')
    ex=AX+T[6][5][0]-AX;b.face([(T[6][0][0],NE,ZL),(ex,NE,ZL),(ex,SW-.6,ZL),(T[6][0][0],SW-.6,ZL)],GS)
    for e in(-1,1):
        X=lambda a,c:sorted((AX+e*a,AX+e*c))
        _blocks(b,*X(SX,SX+.6),49.6,SW,ZL-.1,-.55)                                                                      # short wall beside the stage, square to the side wall [off_likelou]
        for a,c,z in((SX+.6,15.8,-.55),(15.8,20.9,-.1),(20.9,26.0,.35)):_blocks(b,*X(a,c),SW-.6,SW,ZL-.1,z)
        n=12 if lv>=0 else 3;w_=CX-SX-.35;sr=w_/n
        for i in range(n):a=SX+.25+sr*i;b.box(*X(a,a+sr+(.0 if i<n-1 else .1)),SW,BW,ZL-.1,SZ+(0-SZ)*(i+1)/n,'lk_step','b')
        b.face([(p_[0],p_[1],SZ) for p_ in ((X(SX-.02,SX+.25)[0],SW),(X(SX-.02,SX+.25)[1],SW),(X(SX-.02,SX+.25)[1],BW),(X(SX-.02,SX+.25)[0],BW))],'lk_stage')
    if lv>0:                                                                                                            # gratings along the foot of the lowest riser, the white letters behind the south-west hedge [off_likelou 全景圖 蒙民偉理科館]
        for x,y in((AX-4.5,T[5][2][1]+.75),(AX+5.5,T[5][2][1]+.75)):b.box(x-.75,x+.75,y-.2,y+.2,ZL,ZL+.02,'grille','b')
        for e in(-1,1):
            for y in(36.,46.):x=AX+e*(T[5][5][0]-AX-.7);b.box(x-.2,x+.2,y-.75,y+.75,ZL,ZL+.02,'grille','b')
    p,r=T[0][1],T[0][2]
    if lv>=0:
        with edge(b,p,r):
            c=math.dist(p,r)*.52;b.push(Matrix.Translation((c,3.05,-.12))@Matrix.Rotation(math.pi,4,'Z'));b.box(-1.25,1.25,-.22,.22,0,.12,'sw_white','b')
            if lv>0:
                text(b,'MATH',.18,0,.14,.66,'sw_white','/System/Library/Fonts/Supplemental/Arial Bold.ttf',.08,1.0);b.box(-1.2,-1.05,-.05,.05,.12,1.42,'sw_white','b')
                h=[(16*math.sin(t)**3/17*.32,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17*.32) for t in [math.pi*2*i/20 for i in range(20)]][::-1];z0=1.16
                b.fill([(-.55+u,-.05,z0+v) for u,v in h],'sw_red');b.fill([(-.55+u,.05,z0+v) for u,v in h[::-1]],'sw_red');[b.face([(-.55+u[0],.05,z0+u[1]),(-.55+u[0],-.05,z0+u[1]),(-.55+v[0],-.05,z0+v[1]),(-.55+v[0],.05,z0+v[1])][::-1],'sw_red') for u,v in zip(h,h[1:]+h[:1])];b.box(-.6,-.5,-.04,.04,.12,.95,'sw_white','bt')
            b.pop()
    _blocks(b,AX-CX+.6,AX+CX-.6,BW,BW+.6,ZL-.1,.62);[_blocks(b,*sorted((AX+e*(CX-.6),AX+e*(CX+.1))),BW-.05,BW+.65,ZL-.1,.78) for e in(-1,1)]
    if lv>0:
        for i in range(1,12):x=AX-CX+2.47*i;b.box(x-.02,x+.02,BW+.6,BW+.612,0,.62,'sw_brickd','sb');b.box(x-.02,x+.02,BW-.012,BW,SZ,.62,'sw_brickd','nb')
    return b.build((cx,cy,0),A)
# ------------------------------------------------------------------ what stands in the court and before the south front
def lamp(b,x,y,z=0):
    """black post 4.2 m with a flat pale disc on it [333 138 off_likelou]"""
    lv=LV;n=16 if lv>1 else 8 if lv>0 else 4
    if lv<0:return
    b.lathe([(.12,z),(.12,z+.04),(.075,z+.05),(.07,z+3.62)] if lv>0 else [(.08,z),(.07,z+3.62)],'lk_lamp',n,x,y);b.lathe([(.07,z+3.62),(.10,z+3.66),(.10,z+3.92),(.05,z+3.96),(.03,z+4.12)],'lk_lamp',n,x,y)
    b.lathe([(0,z+4.10),(.40,z+4.13),(.44,z+4.16),(.44,z+4.20),(0,z+4.23)],'lk_disc',24 if lv>1 else 12 if lv>0 else 6,x,y,smooth=False);b.lathe([(.104,z+3.72),(.104,z+3.88)],'globe',n,x,y) if lv>0 else None
def bench(b):
    """1.5 m slat bench on iron legs, sitting side -y [332 309]"""
    lv=LV
    if lv<1:b.box(-.75,.75,-.25,.22,.36,.44,'lk_wood','');b.box(-.75,.75,.20,.26,.44,.82,'lk_wood','b');return
    for i in range(5 if lv>1 else 3):
        d,w=(.10,.075) if lv>1 else (.165,.14);y=-.25+d*i;b.box(-.75,.75,y,y+w,.41,.445,'lk_wood','')
        if i<4:z=.52+(.095 if lv>1 else .125)*i;b.box(-.75,.75,.21+.018*i,.245+.018*i,z,z+(.07 if lv>1 else .10),'lk_wood','')
    for x in(-.55,.55):
        b.box(x-.02,x+.02,-.24,.24,.37,.41,'iron','');b.tube((x,-.20,0),(x,-.14,.38),.018,'iron',4);b.tube((x,.26,0),(x,.18,.38),.018,'iron',4);b.tube((x,.20,.38),(x,.30,.86),.018,'iron',4)
def court():
    _z();cx,cy,A,_=frame(20710857);b=B('b_likelou_court');lv=LV;rng=random.Random(7);AX=LKP.LK_AX
    # stone kerbs of the planting beds, brick pillars with pale stone boxes, benches before the clipped balls
    for k,q in LKP.LK_BED.items():
        n=len(q);c=(sum(p[0] for p in q)/n,sum(p[1] for p in q)/n)
        for i,(p,r) in enumerate(zip(q,q[1:]+q[:1])):
            if k!='n' and i==(1 if k=='e' else 3 if k=='w' else 0):continue
            with edge(b,p,r):b.box(0,math.dist(p,r),0,.13,0,.16,'lk_gran','b')
    def pillar(x,y):
        b.box(x-.29,x+.29,y-.29,y+.29,0,.62,'lk_brick','bt');b.box(x-.42,x+.42,y-.42,y+.42,.62,.95,'lk_coping','t')
        if lv<1:return b.box(x-.42,x+.42,y-.42,y+.42,.62,.95,'lk_coping','bnsew')
        o=[(-.42,-.42),(.42,-.42),(.42,.42),(-.42,.42)];i_=[(u*.8,v*.8) for u,v in o];b.fill([(x+u,y+v,.95) for u,v in o],'lk_coping',[[(x+u,y+v,.95) for u,v in i_]]);b.face([(x+u,y+v,.90) for u,v in i_],'g_soil');[b.face([(x+p[0],y+p[1],.95),(x+r[0],y+r[1],.95),(x+r[0],y+r[1],.90),(x+p[0],y+p[1],.90)],'lk_coping') for p,r in zip(i_,i_[1:]+i_[:1])]
        for _i in range(60 if lv>1 else 12):
            u,v=rng.uniform(-.3,.3),rng.uniform(-.3,.3);a=rng.uniform(0,6.3);s=rng.uniform(.06,.11)*(1 if lv>1 else 1.7);h=rng.uniform(.04,.24);ca,sa=math.cos(a)*s,math.sin(a)*s;b.face([(x+u-ca,y+v-sa,.9+h),(x+u+sa*.5,y+v-ca*.5,.9+h*.6),(x+u+ca,y+v+sa,.9+h),(x+u-sa*.5,y+v+ca*.5,.94+h)],rng.choice(('lk_ivy2','lk_ivy3','lk_ivy3')))
    if lv>=0:
        for i,y in enumerate(LKP.LK_BAY):
            pillar(41.75,y)
            with b.at(41.35,y+2.7,0,-90):bench(b)
            if i<5:
                pillar(-24.55,y)
                with b.at(-24.15,y+2.7,0,90):bench(b)
        for x in(19.4,24.6,30.2,-2.2,-7.4,-13.):pillar(x,9.1)
        for x,y,z in((38.8,30.,0),(38.8,48.3,0),(-15.9,31.,-.1),(-15.9,48.,-.1),(.6,14.3,0),(19.2,14.3,0)):lamp(b,x,y,z)
        for x,y in((-4.2,-17.6),(19.6,-17.4),(-24.,-17.6),(42.,-17.4)):lamp(b,x,y)
        # pale pointed bollards across the passage, bollards at the north edge of the court
        for x in(-3.3,-2.2,-1.1,1.1,2.2,3.3):b.lathe([(.17,0),(.165,.30),(.12,.50),(.05,.62),(0,.66)],'sw_concw',10 if lv>0 else 5,AX+x,-10.6)
        # blue notice boards [off_likelou, 143]
        for x,y,r in((-3.4,9.3,180),(19.1,-15.6,0)):
            with b.at(x,y,0,r):b.box(-.42,.42,-.02,.02,1.0,1.55,'lk_blue','');[b.box(u-.02,u+.02,-.015,.015,0,1.,'sw_fr','bt') for u in(-.36,.36)]
        # cream tent-shaped box and coping kerbs of the crazy paving
        L=LKP.LK_FAN
        for i in(0,1,2,4,5,6):
            p,r=L[i],L[i+1]
            with edge(b,p,r):b.box(0,math.dist(p,r),0,.14,-.02,.10,'lk_coping','b')
    # clipped red barberry before the west pavilion: a body with leaves standing off it
    x0,x1,y0,y1=LKP.LK_BARB;H=.85;m=('lk_barb1','lk_barb1','lk_barb2','lk_barb2')
    if lv<0:b.box(x0,x1,y0,y1,0,H,'lk_barb1','b')
    else:
        b.box(x0+.1,x1-.1,y0+.1,y1-.1,0,H-.08,'lk_barb1','b')
        for (p,r) in(((x0,y0+.12),(x1,y0+.12)),((x1-.12,y0),(x1-.12,y1)),((x1,y1-.12),(x0,y1-.12)),((x0+.12,y1),(x0+.12,y0))):
            with edge(b,p,r):vine(b,0,math.dist(p,r),0,H,rng,(),1.6,thick=.12,leaves=1.6,ms=m)
        b.push(Matrix.Translation((x0,y0,H-.12))@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Scale(-1,4,(0,0,1)) if 0 else Matrix.Translation((x0,y0,H-.10))@Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1))));vine(b,0,x1-x0,0,y1-y0,rng,(),1.6,thick=.12,leaves=1.6,ms=m);b.pop()
    return b.build((cx,cy,0),A)
def observatory(s):
    _z();b,lv,rng=s.b,s.lv,s.rng;W='lk_tower';TZ=LKP.OB_H;ZL=TZ+4.1;N=48 if lv>1 else 32 if lv>0 else 16 if lv==0 else 10
    b.push(Matrix.Rotation(math.radians(3.5-s.A),4,'Z'))
    SW=sty(cv=2,rh=(.74,),fr='sw_fr',rev=.12,half=.5,g=(('sw_gl1',3),('glass',2)));SL=sty(cv=2,rh=(.7,),fr='sw_fr',rev=.3,half=.3,g=(('glass',1),))
    # lower storey and its ledge
    O=octo(0,0,4.95)
    for i,(p,r,L) in enumerate(edges(O)):
        with edge(b,p,r):
            wl(b,0,L,TZ,ZL,W,[(L/2-.6,L/2+.6,TZ+.7,TZ+3.35,SL)],lv,rng)
            if lv>0:[jl(b,0,L,z,[(L/2-.6,L/2+.6,TZ+.7,TZ+3.35)]) for z in(TZ+.6,TZ+1.2,TZ+1.8,TZ+2.4,TZ+3.0,TZ+3.5)]
    b.sweep(O,[(0,ZL-.42),(.10,ZL-.38),(.16,ZL-.12),(.30,ZL-.08),(.30,ZL+.04),(-.05,ZL+.16),(-.32,ZL+.18)],W,True);b.sweep(O,[(.22,TZ),(.22,TZ+.45),(0,TZ+.55)],W,True)
    n0=len(b.v)
    # shaft: every face = two corner pilasters and a sunk middle strip; windows and balconies on alternate faces
    O=octo(0,0,4.30);H=17.2-4.4+.0;ZC=ZL+12.75;ZP=ZL+14.6;ZM=ZL+14.05
    for i,(p,r,L) in enumerate(edges(O)):
        wf=i%2==0;c=L/2;hw=.72
        with edge(b,p,r):
            if lv<0:
                Q(b,0,L,ZL,ZP,W)
                if wf:[Q(b,c-.5,c+.5,ZL+z0,ZL+z1,'sw_gl1',-.03) for z0,z1 in((1.9,4.15),(6.5,8.75),(10.05,12.2))]
                continue
            for x0,x1 in((0,c-hw),(c+hw,L)):Q(b,x0,x1,ZL,ZC,W)
            for x,e in((c-hw,0),(c+hw,1)):f=[(x,0,ZL),(x,.15,ZL),(x,.15,ZC),(x,0,ZC)];b.face(f if e==0 else f[::-1],W)
            b.push(Matrix.Translation((0,.15,0)));ops=[(c-.55,c+.55,ZL+z0,ZL+z1,SW) for z0,z1 in((1.9,4.15),(6.5,8.75),(10.05,12.2))] if wf else [];wl(b,c-hw,c+hw,ZL,ZC,W,ops,lv,rng);b.pop()
            if wf:
                for z in(1.9,6.5): # dentil sill and sunk panel under each window
                    b.box(c-.62,c+.62,.05,.15,ZL+z-.12,ZL+z,W,'n')
                    if lv>0:
                        for k in range(8):x=c-.56+1.12*(k+.5)/8;b.box(x-.035,x+.035,.07,.15,ZL+z-.25,ZL+z-.12,'lk_joint','nt')
                        for x0,x1,z0,z1 in((c-.5,c+.5,ZL+z-1.7,ZL+z-1.65),(c-.5,c+.5,ZL+z-.45,ZL+z-.4),(c-.5,c-.45,ZL+z-1.65,ZL+z-.45),(c+.45,c+.5,ZL+z-1.65,ZL+z-.45)):b.box(x0,x1,.12,.15,z0,z1,'lk_joint','n')
                # half-round balcony on a corbel, iron rail
                zb=ZL+9.95;k=10 if lv>0 else 6;A=[math.pi+math.pi*j/k for j in range(k+1)];b.push(Matrix.Translation((c,.15,0)))
                for r0,r1,z0,z1 in((1.02,1.02,zb-.14,zb),(.62,.98,zb-.42,zb-.14),(.22,.62,zb-.72,zb-.42),(.16,.22,zb-1.0,zb-.72)):
                    for u,v in zip(A,A[1:]):b.face([(r0*math.cos(u),r0*math.sin(u),z0),(r0*math.cos(v),r0*math.sin(v),z0),(r1*math.cos(v),r1*math.sin(v),z1),(r1*math.cos(u),r1*math.sin(u),z1)],W if r0>1 else 'lk_joint',None,r0<1)
                b.fill([(1.02*math.cos(u),1.02*math.sin(u),zb) for u in A],W)
                if lv>0:rail(b,[(.95*math.cos(u),.95*math.sin(u),zb) for u in A],.95,'lk_iron',.6,.016,.16)
                b.pop()
            elif lv>0:
                for x0,x1,z0,z1 in((c-.6,c+.6,ZL+12.1,ZL+12.16),(c-.6,c-.55,ZL+.9,ZL+12.1),(c+.55,c+.6,ZL+.9,ZL+12.1)):b.box(x0,x1,.12,.15,z0,z1,'lk_joint','n')
            if lv>0:
                for k in range(1,17):z=ZL+.75*k;Q(b,.0,c-hw,z-.008,z+.008,'lk_joint',-.004);Q(b,c+hw,L,z-.008,z+.008,'lk_joint',-.004)
            # stepped top: fascia, pilaster heads with chamfer, lower parapet between them with a sunk panel
            b.box(c-hw,c+hw,.04,.15,ZC,ZC+.38,W,'nwe');Q(b,c-hw,c+hw,ZC+.38,ZM,W,.15);b.face([(c-hw,.15,ZM),(c+hw,.15,ZM),(c+hw,.55,ZM),(c-hw,.55,ZM)],W);b.face([(c+hw,.55,ZC),(c-hw,.55,ZC),(c-hw,.55,ZM),(c+hw,.55,ZM)],W)
            if lv>0:b.box(c-.5,c+.5,.12,.15,ZC+.62,ZC+.68,'lk_joint','n');b.box(c-.5,c+.5,.12,.15,ZM-.32,ZM-.26,'lk_joint','n')
            for x0,x1 in((0,c-hw),(c+hw,L)):
                Q(b,x0,x1,ZC,ZP-.22,W);b.box(x0,x1,-.10,0,ZC+.02,ZC+.36,W,'nwe');b.face([(x0,0,ZP-.22),(x1,0,ZP-.22),(x1,.18,ZP),(x0,.18,ZP)],W);b.face([(x0,.18,ZP),(x1,.18,ZP),(x1,.6,ZP),(x0,.6,ZP)],W);b.face([(x1,.6,ZC),(x0,.6,ZC),(x0,.6,ZP),(x1,.6,ZP)],W)
            for x,e in((c-hw,1),(c+hw,0)):f=[(x,0,ZC),(x,.6,ZC),(x,.6,ZP),(x,.18,ZP),(x,0,ZP-.22)];b.face(f if e else f[::-1],W)
            if i==1 and lv>=0:b.box(c-hw-.22,c-hw-.08,-.18,-.04,TZ,ZC+.5,'sw_fr','b')
    # the shaft tapers by a twentieth [43 10 62]
    for i in range(n0,len(b.v)):x,y,z=b.v[i];k=1.055-.055*min(1,max(0,(z-ZL)/(ZC-ZL)));b.v[i]=(x*k,y*k,z)
    b.fill([(*p,ZC+.2) for p in octo(0,0,3.8)],'sw_conc')
    # added storey, gallery, dome
    zd=ZL+16.7;b.lathe([(3.28,ZC+.2),(3.28,zd-1.45)],W,N,smooth=True);b.lathe([(3.27,ZL+15.58),(3.32,ZL+15.6),(3.34,ZL+15.64),(3.34,ZL+15.7),(3.28,ZL+15.72)],W,N)
    for i in range(0,8,2):
        with b.at(0,0,0,90+45*i):
            y=-3.31;x0,x1=.62-.0,1.62;b.push(Matrix.Rotation(math.radians(0),4,'Z'));Q(b,-.5,.5,ZL+14.25,ZL+15.5,'sw_gl2',y-.03);[b.box(u,u+.06,y-.07,y+.05,ZL+14.2,ZL+15.55,'alu_white','n') for u in(-.55,-.03,.49) if lv>=0];[b.box(-.55,.55,y-.07,y+.05,z,z+.06,'alu_white','n') for z in(ZL+14.2,ZL+15.5) if lv>=0];b.pop()
    b.lathe([(3.28,zd-1.45),(3.40,zd-1.15),(3.66,zd-.82),(4.02,zd-.50),(4.20,zd-.36)],'lk_soff',N,smooth=True);b.lathe([(4.20,zd-.36),(4.30,zd-.33),(4.32,zd-.04),(4.27,zd),(0,zd)],W,N,smooth=False)
    if lv>=0:
        R0=4.18;n=72 if lv>1 else 40 if lv>0 else 12;P=[(R0*math.cos(2*math.pi*j/n),R0*math.sin(2*math.pi*j/n)) for j in range(n)]
        for j in range(n):
            p,q=P[j],P[(j+1)%n]
            for h,r in((.95,.028),(.82,.014),(.12,.014)):b.tube((*p,zd+h),(*q,zd+h),r,'lk_iron',5 if lv>1 else 3)
            if lv>0:b.tube((*p,zd),(*p,zd+.95),.02 if j%6==0 else .010,'lk_iron',4 if lv>1 else 3)
    RD=3.5;zc=zd+.95;K=10 if lv>0 else 6 if lv==0 else 4;a0=0;D=[(RD*math.cos(a0+(math.pi/2-a0)*j/K),zc+RD*math.sin(a0+(math.pi/2-a0)*j/K)) for j in range(K+1)];D[-1]=(0,zc+RD);D=[(RD-.02,zd-.02)]+D;b.lathe(D,'lk_dome',40 if lv>=0 else 12)
    if lv>=0:
        for i in range(40):
            t=2*math.pi*i/40;ca,sa=math.cos(t),math.sin(t);w=.016;g=lambda r,z,e,k:((r*k)*ca-e*w*sa,(r*k)*sa+e*w*ca,zc+(z-zc)*k)
            for (r0,z0),(r1,z1) in zip(D[:-2],D[1:-1]):
                k=1.011;b.face([g(r0,z0,-1,k),g(r0,z0,1,k),g(r1,z1,1,k),g(r1,z1,-1,k)],'lk_dome')
                if lv>0:b.face([g(r0,z0,1,k),g(r0,z0,1.5,.998),g(r1,z1,1.5,.998),g(r1,z1,1,k)],'lk_rib');b.face([g(r0,z0,-1.5,.998),g(r0,z0,-1,k),g(r1,z1,-1,k),g(r1,z1,-1.5,.998)],'lk_rib')
        b.lathe([(3.56,zd),(3.56,zd+.12),(3.53,zd+.2),(3.47,zd+.2)],'lk_rib',40)
    # slit shutter: broad band from the rail over the zenith, open side towards the south
    k=16 if lv>0 else 8;w=1.0;R1=RD+.36;A=[math.radians(9+97*j/k) for j in range(k+1)];b.push(Matrix.Rotation(math.radians(-76),4,'Z'))
    for u,v in zip(A,A[1:]):
        P=lambda r,t,y:(r*math.cos(t),y,zc+r*math.sin(t));b.face([P(R1,u,-w),P(R1,u,w),P(R1,v,w),P(R1,v,-w)],'lk_dome',None,True)
        for e in(-1,1):f=[P(RD-.05,u,e*w),P(R1,u,e*w),P(R1,v,e*w),P(RD-.05,v,e*w)];b.face(f[::-1] if e>0 else f,'lk_rib')
    for t,sg in((A[0],1),(A[-1],-1)):f=[(RD*.98*math.cos(t),-w,zc+RD*.98*math.sin(t)),(RD*.98*math.cos(t),w,zc+RD*.98*math.sin(t)),(R1*math.cos(t),w,zc+R1*math.sin(t)),(R1*math.cos(t),-w,zc+R1*math.sin(t))];b.face(f if sg<0 else f[::-1],'lk_rib')
    b.pop()
    # battered basement of the tower, standing in the hill; its narrow windows west and east of the door block [10 6 43]
    O0,O1=octo(0,0,5.75),octo(0,0,5.05)
    for i in range(8):
        j=(i+1)%8;b.face([(*O0[i],LKP.OB_ZD-1.),(*O0[j],LKP.OB_ZD-1.),(*O1[j],TZ-.1),(*O1[i],TZ-.1)],W)
    b.sweep(O1,[(0,TZ-.35),(.10,TZ-.30),(.10,TZ-.04),(-.35,TZ)],W,True)
    if lv>=0:
        for sg in(-1,1):
            with b.at(0,0,0,sg*45):Q(b,-.26,.26,TZ-2.2,TZ-1.0,'sw_gl1',-5.52);b.box(-.34,.34,-5.60,-5.3,TZ-1.0,TZ-.9,W,'n');b.box(-.34,.34,-5.62,-5.3,TZ-2.3,TZ-2.2,W,'n');[b.box(sg_*.30-.04,sg_*.30+.04,-5.58,-5.3,TZ-2.2,TZ-1.0,W,'nbt') for sg_ in(-1,1)]
    doorblock(b,lv,LKP.OB_ZD)
    b.pop()
def bal(b,p,q,z0,z1,lv,h=.95,m='lk_base',ends=(1,1),gap=1.8):
    """stone balustrade: square posts, thick rail, stub balusters over a kerb; z0,z1 = level at both ends"""
    L=math.dist(p,q);n=max(1,round(L/gap));sl=(z1-z0)/L
    with edge(b,p,q):
        b.push(Matrix(((1,0,0,0),(0,1,0,0),(sl,0,1,z0),(0,0,0,1))))
        if lv<0:b.box(0,L,-.12,.12,-.3,h*.85,m,'b');b.pop();return
        b.box(0,L,-.13,.13,-.45,.22,m,'bwe');b.box(0,L,-.15,.15,h-.32,h-.12,m,'we')
        if lv>0:
            for i in range(n):
                for k in range(1,4):x=L*(i+k/4)/n;b.box(x-.09,x+.09,-.09,.09,.22,h-.32,m,'bt')
        b.pop()
        for i in range(n+1):
            if ends[0]==0 and i==0 or ends[1]==0 and i==n:continue
            x=L*i/n;z=z0+sl*x;b.box(x-.2,x+.2,-.2,.2,z-.6,z+h,m,'bt');b.box(x-.23,x+.23,-.23,.23,z+h,z+h+.09,m,'')
def doorblock(b,lv,z):
    """narrow battered block of dark weathered stone with the arched door and the sunk panel 天文台; landing, front steps, side flights [6 10 67 43]"""
    G='lk_base';J='lk_jointd';HB=4.3;Y0=LKP.OB_Y0;BT=.32;w=lambda h:1.95-.21*h/HB
    with b.at(0,Y0,z,0):
        KX=1.2;f=lambda x,h,d=0:(x*w(h)/1.95*(KX if abs(x)>1.2 else 1),BT*h/HB-d,h);do=arch(-.54,.54,0,1.62,16 if lv>0 else 6);Y1=5.6
        P=[(-1.95,-.5),(1.95,-.5),(1.95,HB),(-1.95,HB)];ho=[(-.66,2.92),(.66,2.92),(.66,3.50),(-.66,3.50)]
        k=1.95/1.79;ho=[(x*k,h) for x,h in ho];OUT=[(-1.95,-.5),(-.54,-.5),(-.54,0)]+do[2:][::-1]+[(.54,0),(.54,-.5),(1.95,-.5),(1.95,HB),(-1.95,HB)];q=[];[q.append(p) for p in OUT if not q or math.dist(p,q[-1])>1e-5]
        b.fill([f(x,h) for x,h in q],G,[[f(x,h) for x,h in ho]] if lv>=0 else [])
        for e in(-1,1):v=[f(e*1.95,-.5),(e*KX*w(-.5),Y1,-.5),(e*KX*w(HB),Y1,HB),f(e*1.95,HB)];b.face(v if e>0 else v[::-1],G)
        b.face([f(-1.95,HB),f(1.95,HB),(KX*w(HB),Y1,HB),(-KX*w(HB),Y1,HB)],G)
        if lv<0:b.face([f(x,h,.03) for x,h in arch(-.54,.54,0,1.62,4)],'lk_door')
        else:
            b.box(-KX*w(HB)-.03,KX*w(HB)+.03,BT-.04,BT+.35,HB-.02,HB+.07,G,'')
            # sunk panel, raised frame, running-hand characters in gold
            I=[f(x,h,-.07) for x,h in ho];F=[f(x,h) for x,h in ho];b.face(I,G)
            for i in range(4):j=(i+1)%4;b.face([F[i],F[j],I[j],I[i]],G)
            for x0,x1,h0,h1 in((-.80,.80,2.84,2.92),(-.80,.80,3.50,3.58),(-.80,-.72,2.92,3.50),(.72,.80,2.92,3.50)):
                y=BT*h0/HB;b.box(x0,x1,y-.035,y+.03,h0,h1,G,'n')
            if lv>0:text(b,'天文台',0,BT*3.2/HB+.066,3.03,.47,'gold',XK,.04,1.2)
            # door and the ring of the arch
            for p,r in zip(do[1:],do[2:]+do[:1]):
                if math.dist(p,r)>1e-5:b.face([f(*p),f(*r),(r[0],.42,r[1]),(p[0],.42,p[1])],G)
            b.fill([(x,.40,h) for x,h in do],'lk_door');n=len(do);D=do[2:]
            if lv>0:
                k=14;R_=lambda r,t,d:f(r*math.cos(t),1.60+r*math.sin(t),d)
                for i in range(k):
                    t0,t1=math.pi*i/k,math.pi*(i+1)/k;b.face([R_(.60,t0,.03),R_(.80,t0,.03),R_(.80,t1,.03),R_(.60,t1,.03)],G);b.face([R_(.80,t0,.03),R_(.80,t0,0),R_(.80,t1,0),R_(.80,t1,.03)],G);b.face([R_(.60,t1,.03),R_(.60,t1,0),R_(.60,t0,0),R_(.60,t0,.03)],G)
                for e in(-1,1):
                    v=[f(e*.60,0,.03),f(e*.80,0,.03),f(e*.80,1.6,.03),f(e*.60,1.6,.03)];b.face(v if e>0 else v[::-1],G);v=[f(e*.80,0,.03),f(e*.80,0,0),f(e*.80,1.6,0),f(e*.80,1.6,.03)];b.face(v if e>0 else v[::-1],G);v=[f(e*.60,0,0),f(e*.60,0,.03),f(e*.60,1.6,.03),f(e*.60,1.6,0)];b.face(v if e>0 else v[::-1],G)
                # big joints: courses, uprights, voussoirs
                for h,xs in((1.15,((-1.95,-1.21),(1.21,1.95))),(2.72,((-1.95,1.95),)),(3.64,((-1.95,1.95),))):
                    for x0,x1 in xs:b.face([f(x0,h-.014,.004),f(x1,h-.014,.004),f(x1,h+.014,.004),f(x0,h+.014,.004)],J)
                for h0,h1,xs in((3.64,HB,(-1.15,0,1.15)),(2.72,3.64,(-1.35,1.35)),(1.15,2.72,()),(-.2,1.15,(-1.4,1.4))):
                    for x in xs:b.face([f(x-.012,h0,.004),f(x+.012,h0,.004),f(x+.012,h1,.004),f(x-.012,h1,.004)],J)
                for t in(22,50,90,130,158):
                    a=math.radians(t);c_,s_=math.cos(a),math.sin(a);r1=min((1.12)/max(s_,.01),1.95/max(abs(c_),.01)-.02);v=[f(.82*c_+s_*.012,1.6+.82*s_-c_*.012,.004),f(r1*c_+s_*.012,1.6+r1*s_-c_*.012,.004),f(r1*c_-s_*.012,1.6+r1*s_+c_*.012,.004),f(.82*c_-s_*.012,1.6+.82*s_+c_*.012,.004)];b.face(v,J)
                b.box(.36,.42,.35,.40,.98,1.16,'steel','n');b.box(-.2,.2,.38,.40,1.62,1.72,'steel','n')
                # brass plate 天体物理中心, floodlight on the edge
                y=BT*2.1/HB;b.box(1.12,1.86,y-.05,y+.04,1.90,2.46,'sw_board','');text(b,'清华大学',1.49,y-.05,2.27,.10,'sw_ink',XK,.01,1.15);text(b,'天体物理中心',1.49,y-.05,2.12,.092,'sw_ink',WB,.01,1.05);text(b,'Tsinghua Center for Astrophysics',1.49,y-.05,2.035,.036,'sw_ink','/System/Library/Fonts/Supplemental/Times New Roman.ttf',.01,1.0)
            b.box(-.13,.13,.42,.60,HB+.06,HB+.30,'sw_black','')
            # landing, posts, low balustrades to both sides, front steps with sloping cheeks
        YL=LKP.OB_L-Y0;n=11;rise=(LKP.OB_ZD-LKP.OB_ZS)/n;run=(LKP.OB_L-LKP.OB_YS)/n;b.box(-4.6,4.6,YL,.9,-.6,0,'lk_base','bn')
        if lv<0:b.prism([(-1.6,YL-run*n),(1.6,YL-run*n),(1.6,YL),(-1.6,YL)],-2.4,-.9,'lk_base');b.pop() if 0 else None
        else:
            for i in range(n):b.box(-1.45,1.45,YL-run*(i+1),YL-run*i,-rise*(i+1)-(.5 if lv>0 else .5),-rise*(i+1),'lk_base','bn');b.box(-1.45,1.45,YL-run*(i+1)-.012,YL-run*(i+1),-rise*(i+1)-.035,-rise*(i+1)+.002,'lk_jointd','n') if lv>0 else None
            for e in(-1,1):
                x0,x1=sorted((e*1.45,e*1.84));ya,yb=YL-run*n-.25,YL;za,zb=-rise*n,0.
                T_=[(ya,za-.6),(yb,za-.9),(yb,zb+.72),(ya,za+.42)];b.face([(x0,*T_[0]),(x0,*T_[3]),(x0,*T_[2]),(x0,*T_[1])],G);b.face([(x1,*T_[0]),(x1,*T_[1]),(x1,*T_[2]),(x1,*T_[3])],G);b.face([(x0,ya,za-.6),(x1,ya,za-.6),(x1,ya,za+.42),(x0,ya,za+.42)],G);b.face([(x0,ya,za+.42),(x1,ya,za+.42),(x1,yb,zb+.72),(x0,yb,zb+.72)],G)
                x0,x1=sorted((e*1.42,e*2.08));b.box(x0,x1,YL-.05,YL+.6,-.6,1.02,G,'bt');b.box(x0-.05,x1+.05,YL-.10,YL+.65,1.02,1.14,G,'')
                p,q=(e*2.08,YL+.28),(e*4.4,YL+.28);bal(b,*((p,q) if e>0 else (q,p)),0,0,lv,.95,G,(0,1) if e>0 else (1,0))
    # flights climbing on both sides of the block to the top of the hill
    (xa,ya),(xb,yb)=LKP.OB_STAIR;H=LKP.OB_H-z-.1;n=26 if lv>0 else 9;L=math.dist((xa,ya),(xb,yb));wd=.72
    for e in(-1,1):
        a=45 if e>0 else 135
        with b.at(e*xa,ya,z,a):
            for i in range(n):b.box(L*i/n,L*(i+1)/n,-wd,wd,max(-.4,H*(i+1)/n-1.1),H*(i+1)/n,'lk_base','b' if i else 'bw')
            y=-e*(wd+.17);p,q=(0,y),(L,y);bal(b,*((p,q) if e>0 else (q,p)),*((.1,H+.1) if e>0 else (H+.1,.1)),lv,.95,G,(1,1),2.2)
            y=e*(wd+.12);b.push(Matrix(((1,0,0,0),(0,1,0,0),(H/L,0,1,0),(0,0,0,1))));b.box(0,L,y-.12,y+.12,-.7,.28,G,'b');b.pop()
# ------------------------------------------------------------------ the hill, in world axes round the tower
def hill():
    _z();lv=LV;b=B('b_observatory_hill');cx,cy=LKP._lk9_HC;NR,NA={2:(40,132),1:(24,84),0:(12,40),-1:(6,18)}[lv];rng=random.Random(5);nz=Noise(rng,5.)
    def P(i,j):
        a=2*math.pi*j/NA;a+=.33*math.sin(2*a)*0+.45*math.sin(a+math.pi/2)*(1 if lv>=0 else 0);r=(i/NR)**.92;k=LKP.ob_edge(a);c,s_=math.cos(a),math.sin(a);m_=(abs(c)**2.4+abs(s_)**2.4)**(1/2.4);x=cx+37.5*r*k*c/m_;y=cy+31*r*k*s_/m_
        return (x,y,LKP.HILL_Z(x,y,raw=True) if i<NR else -.06)
    G=[[P(i,j) for j in range(NA)] for i in range(NR+1)]
    for i in range(NR):
        for j in range(NA):
            q=[G[i][j],G[i+1][j],G[i+1][(j+1)%NA],G[i][(j+1)%NA]];q=q if i else [q[0],q[1],q[2]]
            if all(math.hypot(p[0]-LKP.OB_C[0],p[1]-LKP.OB_C[1])<4.4 for p in q):continue
            x,y=q[0][0]+80+600,q[0][1];b.face(q,'lk_hill',[(p[0]/8,p[1]/8) for p in q],True)
    if lv>=0:                                                                                  # approach from the south and the small path to the north, laid on the ground (inferred)
        for y0,y1,w in((-33.6,LKP.OB_YS+.02,1.1),(6.,31.5,.8)):
            n=int((y1-y0)/(.7 if lv>1 else 1.1))
            for k in range(n):
                f=lambda u,t:(lambda p:(p[0],p[1],max(LKP.HILL_Z(*p,raw=True),0)+.045+(.02 if lv<1 else 0)))(LKP.obw(u,y0+(y1-y0)*t/n));b.face([f(-w,k),f(w,k),f(w,k+1),f(-w,k+1)],'g_slab_old')
    return b.build()
def extra():return [amphi(),court(),hill()]
