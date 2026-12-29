"""罗姆楼 (清华-罗姆电子工程馆, OSM 155287911) with its forecourt stone, and 蒙民伟科技大楼 (OSM 451335314). Facts, sources and what is inferred: research/b_rohm_mengmw_tech.md.
Frames are those of context.Bld (origin = OSM centroid, x along the walls to the east). Heights in metres over the street. LV 2 stills, 1 web near, 0 middle, -1 far.
Wall facings rmt_tile / rmt_brick:  python (numpy, pillow) blender/b_rohm_mengmw_tech.py tex  -> tex/rmt_*"""
import sys,os
if __name__=='__main__' and 'tex' in sys.argv:
    import numpy as np
    from PIL import Image
    T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')+'/';N=1024;rg=np.random.default_rng(11)
    def noise(sig):
        f=np.fft.fft2(rg.standard_normal((N,N)));k=np.hypot(np.fft.fftfreq(N)[:,None],np.fft.fftfreq(N)[None]);a=np.fft.ifft2(f*np.exp(-2*(np.pi*k*sig)**2)).real;return a/a.std()
    def brick(n,nx,ny,bond,jx,jy,col,jcol,var,W=2.):
        """nx x ny units in W metres; jx, jy = half joints in mm; the level joint may be the wider one"""
        Y,X=np.mgrid[0:N,0:N]/N;row=(Y*ny).astype(int);x=X*nx+(row%2)*bond;i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=Y*ny-row;jx,jy=jx/(W*1000/nx),jy/(W*1000/ny)
        d=np.minimum(np.minimum(fx,1-fx)/jx,np.minimum(fy,1-fy)/jy);m=np.clip((d-1)*2.5+.5,0,1);R=rg.standard_normal((ny,nx))[row,i];g=noise(1.3)*.02+noise(14)*.018+noise(70)*.02
        c=np.array(col)/255*(1+var*R+g)[...,None]*m[...,None]+np.array(jcol)/255*(1+noise(3)*.05)[...,None]*(1-m)[...,None];h=np.clip((d-.6)*.8,0,1)*1.2+noise(1.5)*.03
        dx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.6;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*1.6;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
        Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+n+'_c.jpg',quality=90);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+n+'_n.png');Image.fromarray((np.clip(np.where(m>.5,.66+.03*R,.85),0,1)*255).astype('u1')).save(T+n+'_r.jpg',quality=88)
    brick('rmt_tile',20,5,0,2.6,5.,(137,60,48),(182,120,102),.035)          # terracotta tiles on end, 100 x 400 mm, the level joint reads as a pale line [034]
    brick('rmt_brick',8,25,.5,4.6,4.6,(140,70,48),(172,120,94),.05)         # 250 x 80 mm brick, pale joint [535] [997]
    # weathered boulder: warm grey, brown stains, dark upright fissures
    def flow(sx,sy,w):
        f=np.fft.fft2(rg.standard_normal((N,N)));a=np.fft.ifft2(f*np.exp(-2*np.pi**2*((np.fft.fftfreq(N)[None]*sx)**2+(np.fft.fftfreq(N)[:,None]*sy)**2))).real;a/=a.std();o=np.arange(N);d=(w*26).astype(int);return a[o[:,None],(o[None]+d)%N]
    sw=noise(60);vein=np.tanh(1.6*flow(7,90,sw));fine=flow(2.2,30,sw)                      # grey gneiss: pale and beige veins running up and down in soft folds [313]
    c=np.array((131,129,119))/255*(1+.05*noise(40)+.05*noise(2)+.055*fine)[...,None];k_=(np.clip(vein,0,1)*.55)[...,None];c=c*(1-k_)+np.array((163,146,119))/255*k_;st=np.clip(noise(55)*.5-.35,0,1)[...,None];c=c*(1-st*.3)+np.array((146,122,92))/255*st*.3
    X=np.arange(N)[None]/N;wob=noise(30)*.010+noise(8)*.003;fs=np.zeros((N,N))
    for x0,w in((.12,.004),(.31,.007),(.47,.003),(.63,.006),(.86,.004)):d=np.abs((X+wob-x0+.5)%1-.5);fs=np.maximum(fs,np.clip(1.4-d/w,0,1)*np.clip(noise(90)*.6+.7,0,1))
    c=c*(1-.34*fs[...,None]);h=noise(2)*.10+noise(7)*.35+vein*.35-fs*2.;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.9;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.9;v=np.stack([-dx,dy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
    Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save(T+'rmt_rock_c.jpg',quality=88);Image.fromarray(((v*.5+.5)*255).astype('u1')).save(T+'rmt_rock_n.png');Image.fromarray(np.full((N,N),232,'u1')).save(T+'rmt_rock_r.jpg',quality=80)
    sys.exit()
from zkit import *
import glob as _g
import patch_rohm_mengmw_tech as PG
SIZE.update(rmt_tile=2,rmt_brick=2,rmt_rock=2.6)
PLAIN.update(rm_cop=((.040,.043,.048),.42,.5),rm_louv=((.165,.045,.035),.6,.05),rm_louvd=((.060,.020,.017),.7,0),rm_fr=((.034,.034,.037),.42,.35),rm_shade=((.020,.021,.024),.45,.4),rm_brk=((.42,.43,.45),.4,.5),
  rm_gl=((.085,.135,.165),.05,.42),rm_gl1=((.110,.170,.200),.05,.42),rm_gl2=((.066,.105,.128),.05,.42),rm_glg=((.020,.027,.032),.10,.12),rm_blind=((.46,.48,.47),.35,.1),rm_curt=((.17,.235,.26),.22,.2),rm_band=((.215,.29,.30),.18,.3),rm_rail=((.44,.49,.50),.35,.3),rm_colw=((.33,.39,.41),.25,.15),rm_crown=((.30,.43,.53),.10,.3),
  rm_dg=((.150,.225,.300),.05,.45),rm_dg1=((.190,.275,.350),.05,.45),rm_dg2=((.120,.185,.250),.05,.45),rm_db=((.180,.265,.315),.10,.4),rm_dm=((.075,.085,.095),.35,.4),rm_dc=((.245,.335,.385),.14,.3),rm_drl=((.30,.38,.42),.3,.3),rm_slat=((.115,.118,.122),.5,.3),rm_blk=((.022,.023,.025),.7,.2),
  rm_soff=((0.092,0.092,0.089),.5,.2),rm_col=((.225,.222,.215),.7,0),rm_cj=((.13,.128,.124),.8,0),rm_ramp=((.27,.26,.245),.85,0),rm_plinth=((.60,.575,.53),.85,0),rm_hall=((.022,.030,.036),.05,.4),rm_dome=((.21,.34,.345),.14,.3),rm_gran=((.285,.28,.265),.8,0),rm_mesh=((.055,.058,.062),.6,.3),rm_plaq=((.52,.36,.11),.32,.7),
  rm_red=((.46,.035,.025),.6,0),rm_ac=((.52,.53,.52),.5,.2),rm_acd=((.10,.105,.11),.6,.2),
  mm_white=((.60,.57,.505),.85,0),mm_whitej=((.40,.385,.35),.9,0),mm_fr=((.026,.029,.032),.42,.35),mm_gl=((.050,.072,.098),.05,.42),mm_gl1=((.095,.140,.185),.05,.42),mm_gl2=((.030,.040,.050),.05,.4),mm_blind=((.42,.44,.44),.4,.1),
  mm_ug=((.285,.385,.325),.24,.12),mm_ug1=((.350,.460,.390),.24,.12),mm_ugl=((.47,.585,.50),.26,.08),mm_ugj=((.17,.24,.205),.35,.1),mm_soff=((.50,.50,.48),.6,.1),mm_pink=((.30,.17,.12),.7,0),mm_panel=((0.141,0.090,0.067),.6,.05),mm_lamp=((.80,.80,.77),.4,0),mm_door=((.070,.040,.026),.45,.25),mm_txt=((.80,.80,.77),.45,0),mm_ylt=((.62,.46,.20),.5,0),mm_dk=((.045,.030,.024),.8,0))
def _font(*n):
    for k in n:
        g=_g.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{k}.ttc')
        if g:return g[0]
    return '/System/Library/Fonts/Supplemental/Songti.ttc'
XK=_font('Xingkai','Kaiti');KT=_font('Kaiti','Xingkai');SONG='/System/Library/Fonts/Supplemental/Songti.ttc';ARI='/System/Library/Fonts/Supplemental/Arial.ttf'
def txt(b,*a,**k):
    if LV>0:text(b,*a,**k)
def vtxt(b,s,x,y,z,h,m,font,pitch):
    for i,c in enumerate(s):
        if c!=' ':txt(b,c,x,y,z-h*.86-i*pitch,h,m,font,.08)
# ------------------------------------------------------------------ walls (frame: x along the wall, -y outside)
def qz(b,x0,x1,z0,z1,y,m):b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
def rev(b,x0,x1,z0,z1,d,m,ms=None,y=0):
    b.face([(x0,y,z0),(x0,d,z0),(x0,d,z1),(x0,y,z1)],m);b.face([(x1,y,z1),(x1,d,z1),(x1,d,z0),(x1,y,z0)],m);b.face([(x0,y,z1),(x0,d,z1),(x1,d,z1),(x1,y,z1)],m);b.face([(x0,y,z0),(x1,y,z0),(x1,d,z0),(x0,d,z0)],ms or m)
def pan(b,x0,x1,z0,z1,y,fr,vs=(),hs=(),g=lambda i,j:'mm_gl',fw=.07,t=.03):
    """glazing at depth y, bars at fractions vs, hs; g(col,row) gives the pane material"""
    X=[x0]+[x0+(x1-x0)*v for v in vs]+[x1];Z=[z0]+[z0+(z1-z0)*h for h in hs]+[z1]
    if LV<=0:qz(b,x0,x1,z0,z1,y,g(len(vs)//2,len(hs)//2));return
    if LV<2: # one sheet in the frame colour, the panes laid on it
        qz(b,x0,x1,z0,z1,y,fr);e=lambda v,L:fw if v in(L[0],L[-1]) else t
        for i in range(len(X)-1):
            for j in range(len(Z)-1):qz(b,X[i]+e(X[i],X),X[i+1]-e(X[i+1],X),Z[j]+e(Z[j],Z),Z[j+1]-e(Z[j+1],Z),y-.02,g(i,j))
        return
    for i in range(len(X)-1):
        for j in range(len(Z)-1):qz(b,X[i],X[i+1],Z[j],Z[j+1],y,g(i,j))
    d=y-.07
    for v in X:t_=t if x0<v<x1 else fw;b.box(max(x0,v-t_),min(x1,v+t_),d,y,z0,z1,fr,'nbt')
    for h in Z:t_=t if z0<h<z1 else fw;b.box(x0,x1,d+.004,y,max(z0,h-t_),min(z1,h+t_),fr,'nwe')
def wal(b,L,z0,z1,m,rows=()):
    """wall 0..L with rows=[(za,zb,[(x0,x1,fn[,far material])])]; far level: one quad and the windows laid on it, narrow ones in pairs"""
    rows=sorted((r for r in rows if r[2]),key=lambda r:r[0])
    if LV<0:
        qz(b,0,L,z0,z1,0,m)
        for za,zb,ops in rows:
            ops=sorted(ops,key=lambda o:o[0]);g=1 if len(ops)<10 else 2 if len(ops)<20 else 3
            for i in range(0,len(ops),g):
                q=ops[i:i+g];w=sum(o[1]-o[0] for o in q)*(1.12 if g>1 else 1);c=(q[0][0]+q[-1][1])/2;f=q[0][3] if len(q[0])>3 else 'mm_gl'
                if f:qz(b,c-w/2,c+w/2,za,zb,-.05,f)
        return
    z=z0
    for za,zb,ops in rows:
        if za-z>1e-3:qz(b,0,L,z,za,0,m)
        x=0
        for o in sorted(ops,key=lambda o:o[0]):
            if o[0]-x>1e-3:qz(b,x,o[0],za,zb,0,m)
            o[2](b,o[0],o[1],za,zb);x=o[1]
        if L-x>1e-3:qz(b,x,L,za,zb,0,m)
        z=zb
    if z1-z>1e-3:qz(b,0,L,z,z1,0,m)
def ring(b,cx,cy,a0,a1,r,za,zb,m,n,inv=False,r1=None,sm=True):
    r1=r if r1 is None else r1
    for i in range(n):
        t0,t1=(math.radians(a0+(a1-a0)*(i+k)/n) for k in(0,1));q=[(cx+r*math.cos(t0),cy+r*math.sin(t0),za),(cx+r*math.cos(t1),cy+r*math.sin(t1),za),(cx+r1*math.cos(t1),cy+r1*math.sin(t1),zb),(cx+r1*math.cos(t0),cy+r1*math.sin(t0),zb)]
        b.face(q[::-1] if inv else q,m(i) if callable(m) else m,None,sm)
def fo(b,q,m,d):
    """face turned so that its normal goes along d"""
    n=V((0,0,0))
    for a,c in zip(q,q[1:]+q[:1]):n+=V(a).cross(V(c))
    b.face(q if n.dot(V(d))>0 else q[::-1],m)
def pol(cx,cy,t,r):t=math.radians(t);return cx+r*math.cos(t),cy+r*math.sin(t)
def rail(b,P,h=1.05,m='rm_rail',pitch=.13,post=1.8,z=None,bar=.013):
    """balustrade of upright bars along P=[(x,y,z)]"""
    if LV<0:return
    for a,c in zip(P,P[1:]):
        L=math.dist(a[:2],c[:2])
        if L<.05:continue
        A=lambda u,e:(a[0]+(c[0]-a[0])*u,a[1]+(c[1]-a[1])*u,a[2]+(c[2]-a[2])*u+e)
        for e,r in((h,.028),(.12,.016)) if LV>0 else ((h,.03),):b.tube(A(0,e),A(1,e),r,m,6 if LV>1 else 4)
        n=max(1,round(L/(pitch if LV>1 else .26 if LV>0 else 2.2)));dx,dy=(c[0]-a[0])/L,(c[1]-a[1])/L
        for i in range(n+1):
            p=A(i/n,0);w=bar if LV>1 else .02
            for s_ in(1,-1):o=s_*.0015;q=[(p[0]-dx*w+dy*o,p[1]-dy*w-dx*o,p[2]),(p[0]+dx*w+dy*o,p[1]+dy*w-dx*o,p[2]),(p[0]+dx*w+dy*o,p[1]+dy*w-dx*o,p[2]+h),(p[0]-dx*w+dy*o,p[1]-dy*w-dx*o,p[2]+h)];b.face(q if s_>0 else q[::-1],m)
def curve(P,k=6):
    """Catmull-Rom through points of any dimension"""
    P=[tuple(p) for p in P];Q=[tuple(2*a-c for a,c in zip(P[0],P[1]))]+P+[tuple(2*a-c for a,c in zip(P[-1],P[-2]))];o=[]
    for i in range(1,len(Q)-2):
        a,c,d,e=Q[i-1:i+3]
        for j in range(k):t=j/k;o.append(tuple(.5*(2*v1+(v2-v0)*t+(2*v0-5*v1+4*v2-v3)*t*t+(3*v1-v0-3*v2+v3)*t**3) for v0,v1,v2,v3 in zip(a,c,d,e)))
    return o+[P[-1]]
def acrow(b,x0,x1,y0,y1,z,n,ax='x',h=1.7):
    """n rows of condensers standing side by side"""
    for i in range(n):
        if ax=='x':p=(x1-x0)/n;q=(x0+p*(i+.12),x0+p*(i+.88),y0,y1)
        else:p=(y1-y0)/n;q=(x0,x1,y0+p*(i+.12),y0+p*(i+.88))
        b.box(*q,z,z+h,'rm_ac','b')
        if LV>0:
            L=(q[3]-q[2]) if ax=='x' else (q[1]-q[0]);m=max(2,int(L/1.1))
            for j in range(m): # fans
                c=(j+.5)*L/m;x,y=((q[0]+q[1])/2,q[2]+c) if ax=='x' else (q[0]+c,(q[2]+q[3])/2);b.lathe([(.36,z+h+.01),(0,z+h+.01)],'rm_acd',10 if LV>1 else 6,x,y)
# ================================================================== 罗姆楼
RS='rmt_tile';RF=.75;RP=3.72;RH=42.5                        # ground floor, storey, coping: court photo [061] scaled by the 7.7 m bay
RC=(3.7,-6.6);RR=15.3;RZ=RF+7.35                             # drum: centre, radius, underside [sat] [061]
def rglass(r):
    c=r.choice(('rm_gl','rm_gl1','rm_gl2'));k=r.random();return lambda i,j:'rm_blind' if (k<.16 and i==1 and j) or (k>.86 and i!=1 and j==1) else c
def runit(rg,d=.5,tall=False,half=False,flush=False):
    """one bay: two windows with the red louvred panel between; black sun shade on pale brackets a quarter down"""
    def f(b,x0,x1,z0,z1):
        G=rglass(rg);rev(b,x0,x1,z0,z1,d,RS);m=(x0+x1)/2;p=.40;W=[(x0,x1)] if half else [(x0,m-p),(m+p,x1)]
        if not half:
            b.box(m-p,m+p,.16,d,z0,z1,'rm_louv','nbt')
            if LV>0:
                n=int((z1-z0)/(.155 if LV>1 else .31))
                for i in range(n):z=z0+(z1-z0)*(i+.5)/n;h=(z1-z0)/n*.27;qz(b,m-p,m+p,z-h,z+h,.155,'rm_louvd')
        for a,c in W:pan(b,a,c,z0,z1,d,'rm_fr',(.24,.76),(.10,.30,.46,.56,.86) if tall else (.17,.78),G,.05,.03)
        z=z1-(.95 if tall else .62)
        if LV==0:b.face([(x0,-.45,z-.1),(x1,-.45,z-.1),(x1,d-.1,z+.05),(x0,d-.1,z+.05)],'rm_shade');return
        n=6 if LV>1 else 2
        for i in range(n):
            y=-.50+(d+.35)*i/n;w=.055 if LV>1 else .17;e=.10*(y+.5);b.box(x0+.03,x1-.03,y,y+w,z-.08+e,z-.05+e,'rm_shade','')
        b.box(x0+.03,x1-.03,-.55,-.52,z-.16,z+.0,'rm_shade','')
        for a,c in W:
            for k in(.27,.73):x=a+(c-a)*k;b.box(x-.045,x+.045,-.48,d-.04,z-.19,z-.10,'rm_brk','n')
    return f
def rground(rg,d):
    """two storeys behind the piers: dark glass, dark lintel, floor band at mid height"""
    def f(b,x0,x1,z0,z1):
        c=rg.choice(('rm_gl2','rm_glg','rm_gl'));k=rg.random();G=lambda i,j:('rm_curt' if j==0 and k<.6 else c) if d<1 else 'rm_glg';rev(b,x0,x1,z0,z1,d,RS,'rm_gran');pan(b,x0,x1,z0,z1-.35,d,'rm_fr',[i/8 for i in range(1,8)] if x1-x0>4 else (.33,.67),(.30,.50,.60),G,.06,.03);b.box(x0,x1,.04,d,z1-.35,z1,'rm_cop','nwet')
    return f
def rrows(op,rg,d,half=()):
    """rows for the bays op=[(x0,x1)]: double-height ground floor, seven ordinary rows, double-height top [061]"""
    H=[i in half for i in range(len(op))];r=[(RF+.15,RF+6.55,[(*q,rground(rg,d),'rm_gl2' if d<1 else 'rm_glg') for q in op])]
    for k in range(7):z=RF+8.1+RP*k;r.append((z,z+2.42,[(*q,runit(rg,half=h),'rm_gl') for q,h in zip(op,H)]))
    return r+[(RF+34.1,RF+40.4,[(*q,runit(rg,tall=True,half=h),'rm_gl1') for q,h in zip(op,H)])]
def rslit(rg,k):
    def f(b,x0,x1,z0,z1):
        rev(b,x0,x1,z0,z1,.3,RS);c=rg.choice(('rm_gl','rm_gl1','rm_gl2'))
        if LV<1:qz(b,x0,x1,z0,z1,.3,c);return
        pan(b,x0,x1,z0,z1,.3,'rm_fr',(),(.45,),lambda i,j:c if (k!=1 or j==0) else 'rm_louvd',.045,.025)
        if k==1 and LV>1:
            for i in range(7):z=z0+(z1-z0)*(.48+.5*i/7);qz(b,x0+.04,x1-.04,z,z+.05,.2,'rm_louv')
    return f
def rcourt(L,rg,far):
    """court side, x measured from the drum: three columns of slits, two bays, one half bay, blank tile [061]"""
    op=[(7.8,14.5),(15.5,22.2),(23.2,26.05)];S=[(1.95,2.65),(4.3,5.0),(6.25,6.95)];fl=lambda a,c:(L-c,L-a) if far else (a,c);R_=rrows([fl(*q) for q in op],rg,.5,(2,));o=[]
    if LV<0:return R_
    # the slits do not share the rows of the bays, so the wall is laid out in two parts by rcwall
    return R_,[(RF+.5+RP*k,RF+2.45+RP*k,[(*fl(*q),rslit(rg,i)) for i,q in enumerate(S)]) for k in range(11)]
def rcwall(b,L,rg,far):
    r=rcourt(L,rg,far);c=7.35
    if LV<0:wal(b,L,RF,RH,RS,r);return
    A,S=r
    if far: # drum at the far end of the wall frame
        wal(b,L-c,RF,RH,RS,A)
        with b.at(L-c,0):wal(b,c,RF,RH,RS,[(a,z,[(o[0]-L+c,o[1]-L+c,*o[2:]) for o in q]) for a,z,q in S])
    else:
        wal(b,c,RF,RH,RS,S)
        with b.at(c,0):wal(b,L-c,RF,RH,RS,[(a,z,[(o[0]-c,o[1]-c,*o[2:]) for o in q]) for a,z,q in A])
def rstair(b,x0,x1,z0,z1):
    """glass stair strip at the inner corner of an end wall, dark box and door at its foot [001] [394]"""
    b.box(x0,x1,-.55,0,z0,z1,'rm_gl1','n')
    if LV<0:return
    n=int((z1-z0)/1.24)
    if LV>0:
        for i in range(n+1):z=z0+(z1-z0)*i/n;b.box(x0-.02,x1+.02,-.60,0,z-.03,z+.03,'rm_fr','n')
    for x in(x0,(x0+x1)/2,x1):b.box(x-.03,x+.03,-.61,-.55,z0,z1,'rm_fr','n')
    b.box(x0-.35,x1+.35,-.95,0,z0-1.5,z0,'rm_cop','n');b.box(x0+.3,x1-.3,-.06,0,RF,RF+2.5,'rm_fr','n');b.box(x0+.0,x1-.0,-1.5,0,0,RF,'rm_gran','nb')
def bowl(r,t):
    """level of the court lawn at distance r from the drum centre: 2.6 m down by the terrace, up to the street level away from it [061] [199]"""
    return PG.bowl(r,t)
RBOWL=PG.RBOWL
def rohm(s):
    b=s.b;rg=s.rng;H=RH;cx,cy=RC;xe,ys=21.7,-24.6;xs0,xs1=-43.5,cx-.1;yn0,yn1=cy,41.
    op=[(1.05+7.7*i,7.75+7.7*i) for i in range(6)]
    # ---- west wing: street front, end with the step of the court half, court front
    with edge(b,(xs0,ys),(xs1,ys)):L=xs1-xs0;wal(b,L,0,H,RS,rrows([(L-q[1],L-q[0]) for q in op][::-1],rg,1.3))
    with edge(b,(xs1,ys),(xs1,cy)):qz(b,0,cy-ys-6,0,H,0,RS)
    with edge(b,(xs0,-15.2),(xs0,ys)):wal(b,ys*-1-15.2,0,H,RS);rstair(b,.6,4.0,RF+4.6,H-.6)
    with edge(b,(-47.5,-15.2),(xs0,-15.2)):qz(b,0,4.,0,H,0,RS)
    with edge(b,(-47.5,-5.8),(-47.5,-15.2)):qz(b,0,9.4,0,H,0,RS)
    with edge(b,(cx-RR+1.2,-5.8),(-47.5,-5.8)):
        L=cx-RR+1.2+47.5
        with b.at(1.2,0):rcwall(b,L-1.2,rg,False)
        qz(b,0,1.2,RF,H,0,RS);plinth(b,L,26.)
    # ---- north wing
    with edge(b,(xe,yn0),(xe,yn1)):wal(b,yn1-yn0,0,H,RS,rrows(op,rg,1.3))
    with edge(b,(cx+6,yn0),(xe,yn0)):qz(b,0,xe-cx-6,0,H,0,RS)
    with edge(b,(xe,yn1),(11.3,yn1)):wal(b,xe-11.3,0,H,RS);rstair(b,xe-11.3-4.0,xe-11.9,RF+4.6,H-.6)
    with edge(b,(11.3,yn1),(11.3,45.6)):qz(b,0,4.6,0,H,0,RS)
    with edge(b,(11.3,45.6),(2.9,45.6)):qz(b,0,8.4,0,H,0,RS)
    with edge(b,(2.9,45.6),(2.9,cy+RR-1.2)):
        L=45.6-cy-RR+1.2;rcwall(b,L-1.2,rg,True);qz(b,L-1.2,L,RF,H,0,RS);plinth(b,L,26.,True)
    # ---- roofs and copings
    W=[(cx-RR+1.5,-5.8),(-47.5,-5.8),(-47.5,-15.2),(xs0,-15.2),(xs0,ys),(xs1,ys),(xs1,cy-RR+1)];N=[(cx+RR-1,yn0),(xe,yn0),(xe,yn1),(11.3,yn1),(11.3,45.6),(2.9,45.6),(2.9,cy+RR-1.5)];zr=H-1.
    pr=[(0,H-.5),(.32,H-.42),(.32,H),(-.45,H),(-.45,zr)] if LV>=0 else [(0,H),(-.4,H),(-.4,zr)]
    for P in(W,N):b.sweep(P,pr,'rm_cop')
    ins=.3;b.fill([(x,y,zr+.01) for x,y in((xs1-.0,-6.),(-47.2,-6.),(-47.2,-14.9),(xs0+.3,-14.9),(xs0+.3,ys+ins),(xs1-ins,ys+ins))],'roof_mid');b.fill([(x,y,zr+.012) for x,y in((3.2,cy+.2),(xe-ins,cy+ins),(xe-ins,yn1-ins),(11.0,yn1-ins),(11.0,45.3),(3.2,45.3))],'roof_mid')
    # ---- drum: nine glazed storeys over an open hall, crown of glass above the copings
    K=[(-94,4),(86,184)];dn=(22 if LV>=0 else 6);sf=2 if LV>0 else 1;u=lambda z:RZ+z;ZT=RZ+RP*9
    PO=lambda t,r:pol(cx,cy,t,r)
    for e,(a0,a1) in enumerate(K):
        T=[[rg.random() for _ in range(dn)] for _ in range(9)];ring(b,cx,cy,a0,a1,RR,RZ-.55,RZ,'rm_cop',dn*sf)
        for k in range(9):
            z=u(RP*k)
            if LV<0:ring(b,cx,cy,a0,a1,RR,z,z+.8,'rm_db',dn);ring(b,cx,cy,a0,a1,RR,z+.8,z+RP,'rm_dg' if k%2 else 'rm_dg1',dn);continue
            def g(i,k=k):i//=sf;t=T[k][i];return ('rm_dc' if 3<i<18 or t<.4 else 'rm_dg1') if (e==0 and k<2) else 'rm_dc' if (k==4 and e==0 and 1<i<20) or (k==8 and e==0 and t<.35) else 'rm_dc' if t<.03 else 'rm_dg1' if t<.4 else 'rm_dg2' if t>.8 else 'rm_dg'
            ring(b,cx,cy,a0,a1,RR,z,z+.74,'rm_db',dn*sf);ring(b,cx,cy,a0,a1,RR,z+.74,z+RP,g,dn*sf)
        ring(b,cx,cy,a0,a1,RR,ZT,H+.15,'rm_db',dn*sf)
        if LV>0:
            for i in range(dn+1):
                with b.at(*PO(a0+(a1-a0)*i/dn,RR),0,a0+(a1-a0)*i/dn+90):b.box(-.027,.027,-.09,.0,RZ-.55,H+.15,'rm_dm','nbt')
            for z in[RZ-.55]+[u(RP*k+e_) for k in range(9) for e_ in(0,.74)]:ring(b,cx,cy,a0,a1,RR+.07,z-.026,z+.026,'rm_dm',dn*sf)
            for k in range(2,9): # rails and round white columns behind the glass
                z=u(RP*k)
                for q in((.80,1.50) if LV>1 else (1.50,)):ring(b,cx,cy,a0,a1,RR+.012,z+q,z+q+.035,'rm_drl',dn*sf)
                if LV>1:
                    for i in range(dn*7):t=a0+(a1-a0)*(i+.5)/dn/7;ring(b,cx,cy,t-.045,t+.045,RR+.013,z+.8,z+1.5,'rm_drl',1)
                for t in((a0+a1)/2-14,(a0+a1)/2+14):ring(b,cx,cy,t-1.5,t+1.5,RR+.02,z+.76,z+RP,'rm_colw',2)
            for t in((a0+4,a1-4) if e else ()): # louvred panels where the drum meets the wings on the court
                for k in range(9):ring(b,cx,cy,t-2.8,t+2.8,RR+.03,u(RP*k)+.0,u(RP*k)+.9,'rm_mesh',2)
        # hall below: soffit, glass set back behind splayed side bays, two round columns, doors [010] [407]; the frame looks along the axis of the entrance
        with b.at(cx,cy,0,(a0+a1)/2+90):
            zs=RZ-.55;H1=[(-10.5,-10.9),(-7.2,-9.),(7.2,-9.),(10.5,-10.9)];m=max(6,dn//2)
            A=[(RR*math.sin(math.radians(-49+98*i/m)),-RR*math.cos(math.radians(-49+98*i/m))) for i in range(m+1)]
            b.fill([(x,y,zs) for x,y in A+[(11.,-8.8),(-11.,-8.8)]][::-1],'rm_soff')
            if LV>0:
                for i in range(1,m):x=-10.5+21*i/m;y=-math.sqrt(RR*RR-x*x);b.box(x-.02,x+.02,y,-9.,zs-.025,zs,'rm_cop','t')
            for p,q in zip(H1,H1[1:]):
                L=math.dist(p,q);n=max(1,round(L/(1.3 if abs(p[0])>9 or q[0]>9 else 1.11)))
                with edge(b,p,q):
                    qz(b,0,L,RF,zs,0,'rm_glg')
                    if L<5 and LV>=0:qz(b,.05,L-.05,RF+.1,RF+2.75,-.02,'rm_curt' if p[0]>0 else 'rm_gl2');qz(b,.05,L-.05,RF+2.8,RF+3.6,-.02,'rm_gl2')
                    if LV<0:continue
                    for i in range(n+1):b.box(L*i/n-.035,L*i/n+.035,-.12,0,RF,zs,'rm_fr','nbt')
                    for z in((2.75,3.6,5.3) if LV>0 else (2.75,)):b.box(0,L,-.10,0,RF+z-.04,RF+z+.04,'rm_fr','n')
                    if L>5:
                        for c in(L/2-4.32,L/2,L/2+4.32):
                            b.box(c-1.42,c+1.42,-.16,0,RF,RF+2.75,'rm_fr','nb')
                            if LV>0:
                                y=-.17
                                for x in(c-1.30,c+.05):qz(b,x,x+1.25,RF+.1,RF+2.55,y,'rm_glg');k_=x+(1.1 if x<c else .1);b.box(k_,k_+.045,y-.07,y-.03,RF+.8,RF+1.8,'steel','')
            if LV>=0:
                for x in(-4.2,4.2):
                    b.lathe([(.66,RF-.02),(.66,RF+.10),(.57,RF+.14),(.57,zs+.01)],'rm_col',20 if LV>1 else 12,x,-13.25)
                    if LV>0:[ring(b,x,-13.25,0,360,.574,RF+z,RF+z+.02,'rm_cj',20 if LV>1 else 12) for z in(1.3,2.6,3.9,5.2,6.4)]        # drums of granite [092]
    # crown and roof of the drum
    cn=80 if LV>0 else 40 if LV==0 else 12;b.fill([(*PO(360*i/cn,RR-.02),H+.10) for i in range(cn)],'roof_mid');zc=H+2.65
    for q in(False,True):ring(b,cx,cy,0,360,RR-(.02 if q else 0)-.05,H+.1,zc,'rm_crown',cn,q)
    if LV>=0:
        ring(b,cx,cy,0,360,RR+.05,zc-.12,zc+.03,'rm_cop',cn);ring(b,cx,cy,0,360,RR-.12,zc-.12,zc+.03,'rm_cop',cn,True);ring(b,cx,cy,0,360,RR-.12,zc+.03,zc+.03,'rm_cop',cn,False,None) if 0 else None
        for i in range(cn):t0,t1=360*i/cn,360*(i+1)/cn;b.face([(*PO(t0,RR-.12),zc+.03),(*PO(t0,RR+.05),zc+.03),(*PO(t1,RR+.05),zc+.03),(*PO(t1,RR-.12),zc+.03)],'rm_cop')
        ring(b,cx,cy,0,360,RR+.01,H+1.0,H+1.06,'rm_cop',cn)
        for i in range(cn):
            t=360*i/cn
            with b.at(*PO(t,RR-.05),0,t+90):b.box(-.045,.045,-.10,.05 if LV<2 else .22,H+.1,zc,'rm_cop','b')
    # glazed roof light: low dome on a round wall, ribs run one way [010] [sat]
    ox,oy,rd=cx+.3,cy+1.,7.7;dn2=40 if LV>0 else 20 if LV==0 else 10;zd=H+.1;DP=[(rd,2.6),(rd*.8,2.85),(rd*.5,3.05),(rd*.2,3.14),(0,3.16)]
    b.lathe([(rd+.25,zd),(rd+.25,zd+2.6),(rd,zd+2.6)],'rm_dome',dn2,ox,oy);b.lathe([(r,zd+z) for r,z in DP],'rm_dome',dn2,ox,oy)
    if LV>0:
        for i in range(-8,9):
            q=i*.88;h=math.sqrt(max(0,(rd-.1)**2-q*q));L_=[]
            for j in range(11):
                v=-h+2*h*j/10;r=math.hypot(q,v);z=zd+.03+next(p[1]+(w[1]-p[1])*(p[0]-r)/(p[0]-w[0]) for p,w in zip(DP,DP[1:]) if r>=w[0]);c,s_=math.cos(math.radians(-48)),math.sin(math.radians(-48));L_.append((ox+q*c-v*s_,oy+q*s_+v*c,z))
            for a,c in zip(L_,L_[1:]):b.tube(a,c,.04,'alu_white',4)
    # roof plant and pent houses read from the satellite picture and the air photo
    if LV>=0:
        b.box(4.3,14.,9.6,21.2,zr,H+2.6,RS,'bt');b.box(4.,14.3,9.3,21.5,H+2.6,H+2.85,'rm_cop','');b.box(-15.6,-10.4,-17.2,-8.2,zr,H+2.6,RS,'bt');b.box(-15.9,-10.1,-17.5,-7.9,H+2.6,H+2.85,'rm_cop','')
        acrow(b,5.3,12.6,23.4,30.,zr,6);acrow(b,13.6,16.6,21.,31.,zr,2);acrow(b,-25.2,-17.2,-21.4,-9.6,zr,6,'y');acrow(b,-9.6,-3.6,-16.4,-1.,H+.1,7,'y',1.5);acrow(b,15.5,17.2,12.,20.,zr,1)
        b.box(-46.8,-44.6,-9.6,-7.2,zr,zr+2.,'rm_ac','b');b.box(-46.8,-44.,-14.6,-11.,zr,zr+1.5,'rm_ac','b');b.box(3.6,5.,31.5,39.5,zr,zr+1.6,'rm_ac','b')
        for i in range(4): # solar field at the north end
            x=6.2+3.3*i;b.box(x,x+2.9,31.2,39.4,H+.35,H+.42,'solar','');b.box(x+2.9,x+3.3 if i<3 else x+3.2,31.2,39.4,H+.36,H+.41,'rm_ac','')
            for y in(31.6,39.):b.box(x+1.4,x+1.5,y-.05,y+.05,zr,H+.35,'steel','tb')
        if LV>0:
            for x,y in((-30,-10.),(-34,-13.),(-38,-20.),(17.5,25.),(18.,33.),(-28,-22.5)):b.cyl(.25,zr,zr+1.1,'steel',x,y,8)
    rfront(b,rg);rback(b)
def plinth(b,L,l,far=False):
    """white rendered basement along the court: 2.6 m down near the drum, dying into the lawn; x of the wall frame"""
    q=lambda a,c:(L-c,L-a) if far else (a,c);g=lambda x0,x1,z0,z1,y,m:qz(b,*q(x0,x1),z0,z1,y,m)
    g(0,L,-2.75,RF,-.06,'rm_plinth');x0,x1=0,L;b.face([(x0,-.06,RF),(x1,-.06,RF),(x1,0,RF),(x0,0,RF)],'rm_plinth')
    if LV>0:
        for x in((3.2,5.55,7.5) if far else (2.8,7.0,28.4)):
            a,c=q(x,x+.6);b.box(a,c,-.10,-.06,-1.95,-.55,'rm_fr','n');qz(b,a+.06,c-.06,-1.89,-.61,-.105,'rm_gl2')
def rfront(b,rg):
    """terrace with five granite steps on the inner arc of the round forecourt, planter on the west, ramp with rails on the east, plaques [sat] [010] [407] [406]"""
    cx,cy=RC;k=32 if LV>0 else 14 if LV==0 else 5;n=PG.RPN if LV>=0 else 1;h=RF/n;A=PG.RPA;ph=[-A+2*A*i/k for i in range(k+1)];S=PG.rstep;ax=PG.ax;r1=PG.RPR+PG.RPT*(PG.RPN-1)
    edge_=[S(p,r1) for p in ph];b.fill([(*q,RF) for q in [(3.6,-24.6),ax(-11.2,18.),ax(-11.2,20.9)]+edge_+[ax(11.2,20.9),ax(11.2,18.),(21.7,-6.6),(cx+8,cy+.2),(cx-.2,cy-8)]],'rm_gran')
    for i in range(n):
        r=PG.RPR+PG.RPT*i;z=h*(i+1)
        for p,q in zip(ph,ph[1:]):
            b.face([(*S(p,r),z-h),(*S(q,r),z-h),(*S(q,r),z),(*S(p,r),z)],'rm_gran')
            if i<n-1:b.face([(*S(p,r),z),(*S(q,r),z),(*S(q,r+PG.RPT),z),(*S(p,r+PG.RPT),z)],'rm_gran')
    for s_ in(-1,1): # ends of the flight and the terrace edge beside it
        c0,c1=ax(0,20.),ax(s_*30,20.);out=(c1[0]-c0[0],c1[1]-c0[1],0);se=(1,-1,0);o=lambda a,c,z1,d:fo(b,[(*a,0),(*c,0),(*c,z1),(*a,z1)],'rm_gran',d);P=[S(s_*A,PG.RPR+PG.RPT*i) for i in range(PG.RPN)]
        o(P[-1],ax(s_*11.2,20.9),RF,se);o(ax(s_*11.2,20.9),ax(s_*11.2,13.),RF,out)
        for i in range(n-1):o(P[i],P[i+1],h*(i+1),se)
    for p,q in(((3.6,-24.6),ax(-11.2,18.)),(ax(11.2,18.),(21.7,-6.6))):fo(b,[(*p,0),(*q,0),(*q,RF),(*p,RF)],'rm_gran',(-1,-1,0) if p[0]<4 else (1,1,0))
    if LV<0:return
    with b.at(cx,cy,0,-45+90): # x = t, y = -d
        b.box(-15.6,-11.3,-17.8,-13.9,0,1.15,'rm_gran','b');b.box(-15.3,-11.6,-17.5,-14.2,1.15,1.18,'g_soil','b')          # planter wall left of the steps [406]
        y0,y1=-13.4,-21.8                                                                                                       # ramp parallel to the axis [S] [010]
        b.face([(11.4,y1,.02),(13.2,y1,.02),(13.2,y0,RF),(11.4,y0,RF)],'rm_gran');b.face([(13.2,y1,0),(13.2,y0,0),(13.2,y0,RF),(13.2,y1,.02)],'rm_gran');b.face([(13.2,y0,0),(11.4,y0,0),(11.4,y0,RF),(13.2,y0,RF)],'rm_gran');b.face([(11.4,y1,0),(13.2,y1,0),(13.2,y1,.02),(11.4,y1,.02)],'rm_gran')
        b.box(13.2,13.5,y1,y0,0,.95,'rm_gran','b');b.face([(11.4,y0,RF),(13.2,y0,RF),(13.2,y0+2.,RF),(11.4,y0+.4,RF)],'rm_gran')
        for x in(11.5,13.05):rail(b,[(x,y0,RF),(x,y1,.02)],.95,'steel',.9)
    with edge(b,(21.7,cy),(21.7,cy+3)):
        for x in(.12,.62):b.box(x,x+.38,-.04,0,RF+1.35,RF+1.95,'rm_plaq','n')
    with edge(b,(3.6,-24.6),(3.6,-20)):b.box(.25,.60,-.35,-.0,RF+5.6,RF+5.75,'alu_white','n') if LV>0 else None
    # slatted shelter for bicycles along the northern half of the street front [010]
    n=9;y0,y1=7.5,39.5;xa,xb=25.2,28.4
    for i in range(n):
        y=y0+(y1-y0)*i/(n-1)
        for x in(xa+.3,xb-.3):b.box(x-.05,x+.05,y-.05,y+.05,0,2.45,'rm_fr','bt')
        b.box(xa,xb,y-.05,y+.05,2.45,2.6,'rm_fr','')
    m=128 if LV>1 else 54 if LV>0 else 18
    for i in range(m):y=y0+(y1-y0)*(i+.5)/m;w=.16*(y1-y0)/m/.25 if LV<2 else .09;b.box(xa,xb,y-w,y+w,2.6,2.66,'rm_mesh','')
def rback(b):
    """court side: terrace just under the drum on a white basement, steel rails, a long flat stair to the north, a ramp bridge on two piers to the west, falling lawn [061] [199] [1000]"""
    cx,cy=RC;PO=lambda t,r:pol(cx,cy,t,r);A,Z=92.8,177.1;k=24 if LV>0 else 12 if LV==0 else 4;rt=15.95
    for i in range(k):
        t0,t1=(A+(Z-A)*(i+e)/k for e in(0,1));b.face([(*PO(t0,10.),RF),(*PO(t0,rt),RF),(*PO(t1,rt),RF),(*PO(t1,10.),RF)],'rm_gran')
    ring(b,cx,cy,A,Z,rt-.5,-2.75,RF-.7,'rm_plinth',k,sm=False);ring(b,cx,cy,A,Z,rt,RF-.7,RF,'rm_plinth',k,sm=False)
    if LV>=0:
        for i in range(k):t0,t1=(A+(Z-A)*(i+e)/k for e in(0,1));fo(b,[(*PO(t0,rt-.5),RF-.7),(*PO(t1,rt-.5),RF-.7),(*PO(t1,rt),RF-.7),(*PO(t0,rt),RF-.7)],'rm_plinth',(0,0,-1))
    # lawn: a grid laid out on rays from the drum centre, clipped to the two wings
    m,n=(30,16) if LV>0 else (16,8) if LV==0 else (6,3);cl=lambda x,y:(min(2.88,x),max(-5.78,y))
    def P(i,j):
        t=89.+(182-89)*i/m;ro=RBOWL(t);r=rt-.8+(ro-rt+.8)*j/n;x,y=PO(t,r);return (*cl(x,y),bowl(r,t))
    for i in range(m):
        for j in range(n):b.face([P(i,j),P(i,j+1),P(i+1,j+1),P(i+1,j)],'g_lawn',None,True)
    rlouv(b)
    if LV<0:return
    q=lambda a,c:[(*PO(a+(c-a)*i/8,rt-.12),RF) for i in range(9)];rail(b,q(A+.6,121.6));rail(b,q(129.4,161.6))
    for t,w in((102.,1.9),(137.,1.9),(150.,1.2)): # low basement lights under the terrace
        with b.at(*PO(t,rt-.5),0,t+90):b.box(-w,w,-.16,.1,-1.55,-.35,'rm_fr','n');[qz(b,-w+.06+(2*w-.12)*i/4+.03,-w+.06+(2*w-.12)*(i+1)/4-.03,-1.48,-.42,-.17,'rm_gl1') for i in range(4)]
    # long flat stair: top at the terrace, foot 11.7 m to the north and 1.9 m lower [061 fitted: foot (-4.6,17.9)]
    x0,y0=PO(125.5,rt-.05);L=11.7;zf=-1.13
    with b.at(x0,y0,0,175.7):
        n=12;h=(RF-zf)/n;w=1.12
        if LV>0:
            for i in range(n):y=-L*(i+1)/n;zt=RF-h*(i+1);b.box(-w,w,y,y+L/n,zt-.42,zt,'rm_gran','')
        else:b.face([(-w,-L,zf),(w,-L,zf),(w,0,RF),(-w,0,RF)],'rm_gran');b.face([(-w,0,RF-.45),(w,0,RF-.45),(w,-L,zf-.45),(-w,-L,zf-.45)],'rm_plinth')
        for s_ in(-1,1):fo(b,[(s_*(w+.03),.3,RF+.02),(s_*(w+.03),-L,zf+.12),(s_*(w+.03),-L,zf-.45),(s_*(w+.03),.3,RF-.62)],'rm_plinth',(s_,0,0));fo(b,[(s_*(w+.005),.0,RF+.02),(s_*(w+.005),-L,zf+.12),(s_*(w+.005),-L,zf-.45),(s_*(w+.005),.0,RF-.62)],'rm_plinth',(-s_,0,0)) if LV>0 else None;rail(b,[(s_*(w-.05),0,RF),(s_*(w-.05),-L,zf+.05)],1.05,'rm_rail',.14)
        b.box(-.8,.8,-6.3,-5.7,-2.6,RF-h*6-.3,'rm_plinth','bt')
    # ramp bridge along the west wing, arched underneath, brown-grey in the shade
    P_=curve([(*PO(165.,rt-.2),RF),(-16.4,-.9,RF+.02),(-22.5,.1,RF),(-28.4,-.4,.42),(-34.6,-2.4,-.45)],6);w=1.0;O=[];V_=(-15.4,-27.)
    for i,p in enumerate(P_):
        a,c=P_[max(0,i-1)],P_[min(len(P_)-1,i+1)];d=math.dist(a[:2],c[:2]);nx,ny=-(c[1]-a[1])/d,(c[0]-a[0])/d;O.append(((p[0]+nx*w,p[1]+ny*w,p[2]),(p[0]-nx*w,p[1]-ny*w,p[2])))
    dn=lambda p:(p[0],p[1],p[2]-.24-.62*max(math.exp(-(p[0]-v)**2/5.) for v in V_))
    for (a,c),(d,e) in zip(O,O[1:]):
        fo(b,[a,c,e,d],'rm_gran',(0,0,1));fo(b,[dn(d),dn(e),dn(c),dn(a)],'rm_ramp',(0,0,-1));s_=(a[0]-c[0],a[1]-c[1],0);fo(b,[dn(a),a,d,dn(d)],'rm_ramp',s_);fo(b,[dn(c),c,e,dn(e)],'rm_ramp',(-s_[0],-s_[1],0))
    a,c=O[-1];fo(b,[(a[0],a[1],-1.4),a,c,(c[0],c[1],-1.4)],'rm_ramp',(-1,0,0))
    rail(b,[p[0] for p in O]);rail(b,[p[1] for p in O])
    for v in V_:
        p=min(P_,key=lambda p:abs(p[0]-v))
        with b.at(p[0],p[1],0,0):b.box(-.55,.55,-.8,.8,-2.75,p[2]-.7,'rm_ramp','bt')
    if LV>0: # condensers at the basement wall, downpipes beside the drum
        for x in(-17.2,-18.5):
            b.box(x-.45,x+.45,-5.74,-5.35,-2.35,-.95,'rm_ac','bs')
            with b.at(x,-5.35,0,180):[qz(b,-.3,.3,z,z+.55,-.012,'rm_acd') for z in(-2.27,-1.62)]
        b.cyl(.06,-2.5,RH-.4,'steel',2.78,9.05,6,False);b.cyl(.06,-2.5,RH-.4,'steel',-11.75,-5.68,6,False)
def rlouv(b):
    """the two black louvred sheds: a low building west of the court with a strip of upright lights and roof lights [378] [sat], and a screened plant box at the foot of the north wing [1000]"""
    def shed(x0,x1,y0,y1,z0,z1,lit):
        if LV<0:b.box(x0,x1,y0,y1,z0,z1,'rm_blk','b');return
        b.box(x0,x1,y0,y1,z0,z1,'rm_blk','b' if lit else 'be')
        n=int((z1-z0-.2)/(.18 if LV>0 else .5));d=.05
        for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
            if not lit and p[0]==q[0]==x1:continue
            L=math.dist(p,q)
            with edge(b,p,q):
                for i in range(n):
                    z=z0+.1+(z1-z0-.2)*(i+.5)/n;h=.045 if LV>0 else .11;gaps=[(0,L)] if not(lit and p[0]==q[0]==x0 and .9<z<3.45) else [(0,4.6),(12.4,L)]
                    for a,c in gaps:
                        if LV>1:b.box(a-d,c+d,-d,0,z-h,z+h,'rm_slat','n')
                        else:qz(b,a,c,z-h,z+h,-d*.6,'rm_slat')
                if lit and p[0]==q[0]==x0: # seven upright lights
                    b.box(4.6,12.4,-.03,0,.9,3.45,'rm_fr','n')
                    for i in range(7):a=4.68+1.1*i;qz(b,a,a+.94,.98,3.37,-.04,'rm_gl1');LV>0 and b.box(a-.13,a-.03,-.22,0,.9,3.45,'rm_blk','n')
        if lit:
            b.box(x0+.3,x1-.3,y0+.3,y1-.3,z1,z1+.03,'roof_dark','b')
            for y in(17.4,11.2,5.):b.box(x0+.6,x1-.8,y-.32,y+.32,z1+.03,z1+.4,'rm_ac','b');qz_=[(x0+.8,y-.2,z1+.41),(x1-1.,y-.2,z1+.41),(x1-1.,y+.2,z1+.41),(x0+.8,y+.2,z1+.41)];b.face(qz_,'rm_gl1')
    shed(-55.,-47.6,-6.5,21.5,0.,4.2,True);shed(.4,2.86,30.4,36.2,-1.6,2.3,False)
def rock():
    """the grey stone on the oval lawn before the corner entrance [406] [009] [381]: 5.6 m long, 2.7 m high; 電子工程館 downwards in red, 清华罗姆 beside it, English lines below"""
    b=B('es_rohm_stone');rg=random.Random(7);n,K=(128,26) if LV>1 else (72,14) if LV>0 else (24,5) if LV==0 else (8,2)
    # outline of the front from [406]: left shoulder low, two humps, upright right end; u along the face to the right
    top=[(-1.,1.0),(-.93,1.65),(-.8,2.15),(-.62,2.5),(-.4,2.62),(-.28,2.56),(-.1,2.66),(.12,2.86),(.35,2.86),(.55,2.7),(.7,2.62),(.86,2.55),(.95,2.3),(1.,1.8)]
    def tz(u):
        for (a,p),(c,q) in zip(top,top[1:]):
            if u<=c:return p+(q-p)*max(0,(u-a)/(c-a))
        return top[-1][1]
    ph=[rg.uniform(0,6.28) for _ in range(12)];clefts=[(-.42,.060,.13,.06),(.28,.055,.24,-.05),(-.05,.05,.14,.08),(-.72,.06,.14,-.10)]          # place, width, depth, slant: the deep ones left of the lettering
    def rough(u,v,z):
        s_=.10*math.sin(5.1*u+1.7*z+ph[0])+.07*math.sin(9.3*u-2.6*z+3*v+ph[1])+.05*math.sin(17*u+3.1*z+ph[2])+.035*math.sin(6.3*z+7*u+ph[3])+.03*math.sin(29*u-5*z+ph[4])+.022*math.sin(13*z+11*u+ph[5])
        return s_-sum(d*math.exp(-((u-c-sl*(z-1.3)-.02*math.sin(4*z+c*9))/w)**2) for c,w,d,sl in clefts)*(1 if v<0 else .5)
    def pt(i,j):
        a=2*math.pi*i/n;c,s_=math.cos(a),math.sin(a);u=math.copysign(abs(c)**.60,c);v=math.copysign(abs(s_)**.70,s_);f=j/K;z=tz(u)*(1-(1-f)**1.0);k=1-.05*f-.10*f**6;q=rough(u,v,z);w=(max(0,min(1,(u-.50)/.08,(.97-u)/.05)) if v<-.3 else 0)*max(0,min(1,(1-f)/.14))
        return (2.8*u*k+.35*q*c*(1-w),(v*(1.12-.14*f-.42*f**7)-q*(1 if v<0 else -1))*(1-w)+(-1.09-.10*q)*w,-.12+z+.12*f+.10*q*f*(1-w))
    G=[[pt(i,j) for i in range(n)] for j in range(K+1)]
    with b.at(PG.RK[0],PG.RK[1],.0,PG.RK[2]):
        b.push(Matrix.Scale(1.09,4))                                  # 6.1 x 3.1 m, from the eye height and the walker in [009] and [406]
        for j in range(K):
            for i in range(n):
                b.face([G[j][i],G[j][(i+1)%n],G[j+1][(i+1)%n],G[j+1][i]],'rmt_rock',None,True)
        for i in range(n//2):
            a,c,d,e=G[K][i],G[K][i+1],G[K][n-1-i],G[K][(n-i)%n]
            b.face([a,c,d],'rmt_rock',None,True) if i==0 else b.face([a,c,e],'rmt_rock',None,True) if i==n//2-1 else b.face([a,c,d,e],'rmt_rock',None,True)
        if LV>0:
            y=-1.105;vtxt(b,'電子工程館',1.93,y,2.34,.35,'rm_red',XK,.36);vtxt(b,'清华罗姆',2.30,y,2.1,.20,'rm_red',XK,.23);LV>1 and txt(b,'TSINGHUA-ROHM',2.0,y,.50,.075,'rm_red',ARI,.03,1.);LV>1 and txt(b,'ELECTRONIC ENGINEERING HALL',2.0,y,.38,.055,'rm_red',ARI,.03,1.)
        b.pop()
    return b.build()
# ================================================================== 蒙民伟科技大楼
MB='rmt_brick';MW='mm_white';MP=3.9;HB,HW=47.2,43.5          # storey; brick halves and white halves [533]
MC=(29.5,.3);MR=11.4;MQ=15.3                                # drum over the street side, glass ring towards the court [sat] [534]
def ug(b,P,z0,z1,rails=(),rg=random.Random(3),lt=(.9,.55),ghost=3.1):
    """wall of U-channel glass along P (outside to the right of travel): upright strips, pale edge of the floors behind, dark rails"""
    S=0
    for p,q in zip(P,P[1:]):
        L=math.dist(p,q)
        if L<.02:continue
        with edge(b,p,q):
            if LV<0:qz(b,0,L,z0,z1,0,'mm_ug');continue
            n=max(1,round(L/(.27 if LV>1 else .80 if LV>0 else 9)));Z=[z0]+([z0+lt[1],z1-lt[0]] if LV>0 else [])+[z1]
            for i in range(n):
                x0,x1=L*i/n,L*(i+1)/n;g=(S+x0)%ghost<.42 and LV>0
                for k,(a,c) in enumerate(zip(Z,Z[1:])):qz(b,x0,x1,a,c,0,'mm_ugl' if g or (LV>0 and k!=1) else 'mm_ug1' if rg.random()<.4 else 'mm_ug')
                if LV>1:b.box(x0-.012,x0+.012,-.05,0,z0,z1,'mm_ugj','nbt')
                elif LV>0:qz(b,x0-.02,x0+.02,z0,z1,-.02,'mm_ugj')
            for z in(z0+.06,z1-.08,*rails):b.box(0,L,-.10,.0,z-.07,z+.07,'mm_fr','n')
        S+=L
def arcp(cx,cy,r,a0,a1,n):return [pol(cx,cy,a0+(a1-a0)*i/n,r) for i in range(n+1)]
def mglass(rg):
    c=rg.choice(('mm_gl','mm_gl','mm_gl1','mm_gl2'));k=rg.random();return lambda i,j:'mm_blind' if k<.12 and j else c
def mbw(rg,tilt=.10,rail_=.32):
    """window in the brick walls; now and then a light pushed open"""
    def f(b,x0,x1,z0,z1):
        w=x1-x0;rev(b,x0,x1,z0,z1,.28,MB)
        if LV<1:qz(b,x0,x1,z0,z1,.28,'mm_gl');return
        tall=z1-z0>5;pan(b,x0,x1,z0,z1,.28,'mm_fr',() if w<1.5 else (.5,),((.12,.44,.52,.86) if tall else (rail_,)),mglass(rg),.06,.03)
        if w<1.5 and rg.random()<tilt:
            a,c=x0+.02,x1-.02;z=z1-1.75 if tall else z0+(z1-z0)*rail_;q=[(a,-.38,z+.1),(c,-.38,z+.1),(c,.2,z1-.06),(a,.2,z1-.06)];b.face(q,'mm_gl1');b.face([(x,y+.03,z) for x,y,z in q[::-1]],'mm_gl2')
    return f
def mscreen(b,x0,x1,z0,z1,nx=8,nz=8):
    """pierced brickwork: square holes, dark behind [535] [542]"""
    rev(b,x0,x1,z0,z1,.3,MB);qz(b,x0,x1,z0,z1,.3,'mm_dk')
    if LV<1:return
    w=(x1-x0)/nx;h=(z1-z0)/nz;t=.036
    if LV<2 and nx>5:nx,nz,t=nx//2*1,nz//2*1,.075;w=(x1-x0)/nx;h=(z1-z0)/nz
    for i in range(1,nx):b.box(x0+w*i-t,x0+w*i+t,.04,.3,z0,z1,MB,'nbt')
    for j in range(1,nz):b.box(x0,x1,.05,.3,z0+h*j-t,z0+h*j+t,MB,'nwe')
def mopen(b,x0,x1,z0,z1):rev(b,x0,x1,z0,z1,.5,MB)
def mbig(rg,flip,b,x0,x1,z0,z1):
    """white grid, wide light: one large pane and a casement with a low sash, brick sill [536]"""
    d=.42;rev(b,x0,x1,z0,z1,d,MW)
    if LV<1:qz(b,x0,x1,z0,z1,d,'mm_gl');return
    b.box(x0,x1,.12,d,z0,z0+.24,MB,'nwe');v=.29 if flip else .71;pan(b,x0,x1,z0+.24,z1,d,'mm_fr',(v,),(),mglass(rg),.06,.035);m=x0+(x1-x0)*v;z=z0+1.45;a,c=(x0+.06,m) if flip else (m,x1-.06);b.box(a,c,d-.08,d,z-.035,z+.035,'mm_fr','nwe') if LV>1 else qz(b,a,c,z-.035,z+.035,d-.04,'mm_fr')
def mnar(rg,b,x0,x1,z0,z1):
    """white grid, narrow bay: two upright lights with a brick panel between"""
    d=.42;w=.72;rev(b,x0,x1,z0,z1,d,MW)
    if LV<1:qz(b,x0,x1,z0,z1,d,'mm_gl');b.box(x0+w,x1-w,.1,d,z0,z1,MB,'nbt');return
    b.box(x0,x1,.12,d,z0,z0+.24,MB,'nwe');b.box(x0+w,x1-w,.10,d,z0+.24,z1,MB,'nbt')
    for a in(x0,x1-w):pan(b,a,a+w,z0+.24,z1,d,'mm_fr',(),(.42,),mglass(rg),.05,.03)
def mgrid(b,L,zb,rg):
    """24 bays of the white front: wide, wide, narrow; rows of 3.9 m up to the coping"""
    n=24;a=.55;p=(L-2*a)/n;R_=[];big=lambda i:(lambda *q:mbig(rg,i%3==2,*q));nar=lambda *q:mnar(rg,*q)
    for k in range(int((HW-.9-zb)/MP+.01)):
        z=zb+.42+MP*k;R_.append((z,z+3.2,[(a+p*i+.31,L-.16 if i==n-1 else a+p*(i+1)-.31,nar if i%3==1 else big(i),'mm_gl') for i in range(n)]))
    wal(b,L,zb,HW,MW,R_)
    if LV>=0: # glazed corner post between the end light and the one round the corner
        for za,zc,_ in R_:b.box(L-.42,L-.155,.155,.42,za,zc,'mm_gl2','bt')
def grooves(b,L,zb,lv=1):
    if LV<1:return
    z=zb+.12
    while z<HW-.5:
        for e in(0.,.42):qz(b,0,L,z+e-.028,z+e+.028,-.006,'mm_whitej')
        z+=MP
def mslab(s,x0,xw,xb,y0,ym,y1,south):
    """x0..xw white half (y0..ym), x0..xb brick half (ym..y1)"""
    b=s.b;rg=s.rng;W=mbw(rg);zv=7.0;v=9.;zr=42.9;Lb=xb-x0;zb=7.5 if south else 11.4
    # ---- brick north wall: narrow windows, two lower floors joined, open frames at the top [web] [534] [539]
    a=3.6 if not south else 4.6;n=int((Lb-a-2.4)/2.02);C=[(a+2.02*i+.5,a+2.02*i+1.55) for i in range(n)];E=[(1.0,2.7,W)] if south else [];top=lambda i:W if (i<4 or n-9<i<n-4) else mopen
    hi=[(8.35+MP*k,11.1+MP*k,[(*q,W,'mm_gl') for q in C]+E) for k in range(9)]+[(43.45,46.2,[(q[0]-.1,q[1]+.1,top(i),'mm_gl' if top(i) is W else None) for i,q in enumerate(C)]+E)]
    def two(b,x0,x1,z0,z1): # the first three columns: two ordinary windows
        W(b,x0,x1,z0,z0+2.75);qz(b,x0,x1,z0+2.75,z1-2.75,0,MB);W(b,x0,x1,z1-2.75,z1)
    K_=[i for i,q in enumerate(C) if q[1]+.5<Lb-v];two=two if LV>=0 else W;lo=[(.45,zv-.05,([(*C[i],two,'mm_gl') for i in K_[:3]]+[(C[i][0]-.28,C[i][1]+.28,W,'mm_gl') for i in K_[3::2]] if not south else [(C[i][0]-.12,C[i][1]+.12,W,'mm_gl') for i in K_])+E)]        # then tall lights under every second column [web]
    with edge(b,(xb,y1),(x0,y1)):
        wal(b,Lb-v,0,zv,MB,lo);wal(b,Lb,zv,HB,MB,hi)
        if not south: # glass strip beside the corner
            b.box(.55,2.5,-.05,0,.3,HB-.9,'mm_gl2','n')
            if LV>0:
                for z in[.35]+[8.+MP*k+e for k in range(10) for e in(-.4,.75)]+[HB-.95]:b.box(.52,2.53,-.10,0,z-.05,z+.05,'mm_fr','n')
                for x in(.55,1.52,2.5):b.box(x-.03,x+.03,-.09,0,.3,HB-.9,'mm_fr','n')
    # ---- open plant yards behind the free top of that wall, closed boxes between and at the east end
    xa,xc,xo=x0+17.5,xb-9.,x0+9.;I=[(Lb-o[1],Lb-o[0]) for o in hi[-1][2] if o[2] is mopen];zp=HB-.8
    for u0,u1 in((x0+.35,xo),(xa,xc)):
        with edge(b,(u1,y1-.5),(u0,y1-.5)):
            o=[(x0+c0,x0+c1) for c0,c1 in I if x0+c0>u0+.05 and x0+c1<u1-.05]
            if LV>=0:wal(b,u1-u0,zr,HB,MB,[(43.45,46.2,[(u1-c1,u1-c0,lambda *_:None) for c0,c1 in o])]);b.push(Matrix.Translation((0,-.012,0)));b.pop()
            else:qz(b,0,u1-u0,zr,HB,0,MB)
        if LV>=0:
            with edge(b,(u0,y1-.52),(u1,y1-.52)):wal(b,u1-u0,zr,HB,MB,[(43.45,46.2,[(c0-u0,c1-u0,lambda *_:None) for c0,c1 in o])])
        b.face([(u0,ym+.35,zr),(u1,ym+.35,zr),(u1,y1-.52,zr),(u0,y1-.52,zr)],'roof_dark')
    b.face([(x0,y1-.52,HB),(xb,y1-.52,HB),(xb,y1,HB),(x0,y1,HB)],MB)
    for u0,u1 in((xo,xa),(xc,xb)):b.face([(u0,ym,zp),(u1,ym,zp),(u1,y1-.3,zp),(u0,y1-.3,zp)],'roof_pale');b.box(u0,u1,y1-.52,y1-.3,zp-.01,HB,MB,'bntwe')
    b.box(x0,xb,ym,ym+.35,HW-.95,HB,MB,'b')
    for x in(xo,xa-.35,xc):b.box(x,x+.35,ym+.35,y1-.52,zr if x!=xo else zr,HB,MB,'b')
    b.box(xb-.35,xb,ym+.35,y1-.52,zp-.01,HB,MB,'be');
    with edge(b,(x0+.5,ym+.35),(x0+.5,y1-.5)):u=y1-.5-ym-.35;wal(b,u,zr,HB,MB,[(43.5,46.2,[(u+.5-4.35,u+.5-1.75,lambda *_:None)])]) if LV>=0 else qz(b,0,u,zr,HB,0,MB)
    b.face([(x0,ym,HB),(x0+.5,ym,HB),(x0+.5,y1-.5,HB),(x0,y1-.5,HB)],MB)
    if LV>=0:
        for i in range(6):x=xa+(xc-xa)*i/5;b.box(x-.12,x+.12,ym+.3,y1-.4,HB-.55,HB-.25,'steel','')
        b.box(xa,xc,(ym+y1)/2-.1,(ym+y1)/2+.1,HB-.54,HB-.3,'steel','')
        for i in range(4):acrow(b,xa+2+i*10.2,xa+9+i*10.2,ym+1.6,ym+4.,zr,5);acrow(b,xa+2+i*10.2,xa+9+i*10.2,ym+5.6,ym+7.6,zr,5)
        b.box(xb-6.8,xb-1.5,y1-6.6,y1-1.6,HB-.8,HB+1.1,MB,'b');b.box(xb-7.,xb-1.3,y1-6.8,y1-1.4,HB+1.1,HB+1.3,'mm_fr','')
    # ---- east end, brick half: column of wide windows, two floors joined at the foot [533]
    D=y1-ym;w4=mbw(rg,0,.30)
    def wide(b,x0,x1,z0,z1):
        rev(b,x0,x1,z0,z1,.25,MB);t_=z1-z0>5
        if LV<1:qz(b,x0,x1,z0,z1,.25,'mm_gl');return
        pan(b,x0,x1,z0,z1,.25,'mm_fr',(.34,.67),(.10,.36,.46,.52,.80) if t_ else (.24,.74),mglass(rg),.07,.035)
    with edge(b,(xb,ym),(xb,y1)):
        wal(b,D,0,HB,MB,[(.35,7.3,[(D-4.9,D-2.1,wide,'mm_gl')])]+[(8.05+MP*k,11.25+MP*k,[(D-4.9,D-2.1,wide,'mm_gl')]) for k in range(10)])
        if not south:b.box(0.,.8,-.04,0,zb-4,HB-3.8,'mm_gl2','n')
        else:vtxt(b,'蒙民伟科技大楼',3.1,0,43.8,2.05,'mm_txt',XK,3.86)
        if LV>=0:b.box(4.25,5.25,-.05,0,0,2.55,'mm_fr','n');b.box(3.5,5.95,-1.25,0,2.78,2.92,'mm_fr','n')        # side door under a thin black canopy [533]
    # ---- west end, brick half: pierced panels, square opening at the top, glass slot; open foot on brick piers [106] [542] [997]
    with edge(b,(x0,y1),(x0,ym)):
        wal(b,D-1.45,zv,HB,MB,[(8.55+MP*k,11.1+MP*k,[(1.75,4.35,mscreen,'mm_dk')]) for k in range(9)]+[(43.5,46.2,[(1.75,4.35,mopen,'mm_gl1')])]);qz(b,D-1.45,D,HW-1.4,HB,0,MB)
        with b.at(D-1.45,.35):
            qz(b,0,1.45,zv,HW-1.4,0,'mm_gl2')
            if LV>=0:
                for k in range(9):z=8.05+MP*k;qz(b,.04,1.45,z+1.1,z+3.2,-.03,'mm_gl1');(b.box(0,1.45,-.10,0,z+.98,z+1.1,'mm_fr','nwe'),b.box(0,1.45,-.10,0,z+3.2,z+3.32,'mm_fr','nwe')) if LV>0 else None
        for x,s_,m in((D-1.45,1,MB),(D,-1,MW)):fo(b,[(x,0,zv),(x,.35,zv),(x,.35,HW-1.4),(x,0,HW-1.4)],m,(s_,0,0))
        b.face([(D-1.45,0,HW-1.4),(D-1.45,.35,HW-1.4),(D,.35,HW-1.4),(D,0,HW-1.4)],MB)
    b.face([(x0,y1,zv),(x0+v,y1,zv),(x0+v,ym,zv),(x0,ym,zv)],'mm_soff');b.face([(x0+v,y1,0),(x0+v,ym,0),(x0+v,ym,zv),(x0+v,y1,zv)],MB)
    if LV>=0:
        b.box(x0,x0+1.0,y1-1.35,y1,0,zv,MB,'bt');b.box(x0,x0+1.0,ym+1.45,ym+2.85,0,zv,MB,'bt')
        if LV>0:
            for i in range(1,8):b.box(x0+i*1.2-.012,x0+i*1.2+.012,ym,y1,zv-.01,zv,'mm_whitej','t')
    yk=ym+2.0;X=x0+1.75;V_=[(x0+v,y1-1.2),(X+3.2,y1-1.2)]+arcp(X+3.2,y1-4.4,3.2,90,180,8 if LV>0 else 4)[1:]+[(X,ym+.02)];ug(b,V_,.12,zv,(3.6,),rg,(.3,.3),2.2);ug(b,[(X,ym),(x0+.02,ym)],.0,zv,(3.6,),rg,(.3,.3),2.2)
    if LV>=0: # four-leaf door, plaque on the pier
        with edge(b,(X,ym+7.),(X,ym+3.2)):
            b.box(0,3.6,-.14,0,.1,3.55,'mm_fr','nb')
            if LV>0:
                for i in range(4):qz(b,.12+.87*i,.86+.87*i,.2,2.6,-.15,'mm_ylt' if i in(1,2) else 'mm_gl2');qz(b,.12+.87*i,.86+.87*i,2.75,3.4,-.15,'mm_gl1')
        if south and LV>0:
            with edge(b,(x0,ym+2.85),(x0,ym+1.45)):b.box(.25,1.15,-.05,0,1.7,2.25,'rm_plaq','n');LV>1 and txt(b,'蒙民伟科技大楼',.7,-.05,1.93,.10,'ink',XK)
    # ---- white half: ends with paired grooves, wide lights of the corner bays wrap round the east corner [533] [106]
    Dw=ym-y0;wr=[(zb+.42+MP*k,zb+3.62+MP*k,[(.16,1.75,lambda b,a,c,e,f:mbig(rg,True,b,a,c,e,f),'mm_gl')]) for k in range(int((HW-.9-zb)/MP+.01))]
    with edge(b,(xw,y0),(xw,ym)):wal(b,Dw,zb,HW,MW,wr);b.at(1.8,0);grooves(b,Dw-1.8,zb);b.pop()
    with edge(b,(x0,ym),(x0,y0)):qz(b,0,Dw,0,HW,0,MW);grooves(b,Dw,3.6)
    if south and xb>xw:
        with edge(b,(xw,ym),(xb,ym)):qz(b,0,xb-xw,0,HB,0,MB)
    with edge(b,(x0,y0),(xw,y0)):mgrid(b,xw-x0,zb,rg)
    b.sweep([(x0,ym),(x0,y0),(xw,y0),(xw,ym)],[(0,HW),(-.35,HW),(-.35,HW-.9)],MW);b.face([(x0+.34,y0+.34,HW-.89),(xw-.34,y0+.34,HW-.89),(xw-.34,ym,HW-.89),(x0+.34,ym,HW-.89)],'roof_pale')
    if LV>0:rail(b,[(x0+.2,ym-.2,HW),(x0+.2,y0+.2,HW),(xw-.2,y0+.2,HW),(xw-.2,ym-.2,HW)],.35,'steel',3.2,bar=.02)
    if LV>=0:
        if south:
            for i in range(8):acrow(b,x0+5+i*5.6,x0+9.2+i*5.6,y0+2.6,y0+5.6,HW-.89,3,h=2.)
        else:acrow(b,x0+3,x0+10,y0+2.6,y0+5.,HW-.89,3)
    # ---- foot of the white half
    if south: # blank white wall set back under the grid, U-glass in the west corner [106]
        yb=y0+.65;b.face([(x0,yb,zb),(xw,yb,zb),(xw,y0,zb),(x0,y0,zb)],MW);ug(b,[(x0+.8,yb),(x0+3.7,yb)],.1,zb,(3.7,),rg,(.3,.3))
        b.box(x0,x0+.25,y0,yb,0,zb,MW,'bwnt')
        with edge(b,(x0,yb),(xw,yb)):
            qz(b,0,.8,0,zb,0,MW);qz(b,3.7,xw-x0,0,zb,0,MW)
            if LV>0: # joints of the cladding below every pier [106]
                p=(xw-x0-1.1)/24
                for i in range(2,24):qz(b,.55+p*i-.02,.55+p*i+.02,.05,zb-.05,-.006,'mm_whitej')
                for z in(3.7,):qz(b,3.75,xw-x0-.05,z-.02,z+.02,-.006,'mm_whitej')
        with edge(b,(xw,yb),(xw,ym)):qz(b,0,ym-yb,0,zb,0,MW)
    else: # raised on white columns over a wall of U-glass two and a half metres back [536] [995] [996]
        yb=y0+2.6;xe=36.;b.face([(x0,ym,zb),(xw,ym,zb),(xw,y0,zb),(x0,y0,zb)],'mm_soff')
        with edge(b,(xe,ym),(xw,ym)):qz(b,0,xw-xe,0,zb,0,MB)
        b.box(x0,x0+.5,y0,ym,0,zb,MW,'bw')
        zz=-3.72 if LV>=0 else 0;g0,g1=PG.MY_BR;v0,v1=PG.MY_V;
        ug(b,[(x0+.5,yb),(v0+.1,yb)],.05,zb,(3.7,7.3),rg);ug(b,[(v0+.1,yb),(v1-.05,yb)],8.9,zb,(),rg,(.9,.1));ug(b,[(v1-.05,yb),(g0,yb)],zz,zb,(0.,3.7,7.3),rg);ug(b,[(g0,yb),(g1,yb)],.05,zb,(3.7,7.3),rg);ug(b,[(g1,yb),(24.9,yb)],zz,zb,(0.,3.7,7.3),rg);ug(b,[(24.9,yb),(xe,yb),(xe,ym)],.05,zb,(3.7,7.3),rg)
        for i in range(1,8):
            x=x0+.55+9.0*i-.4;yard=PG.MY_V[1]<x<PG.MY_BR[0] or PG.MY_BR[1]<x<24.9;b.box(x-.43,x+.43,y0+.35,y0+1.2,-3.72 if yard else 0,zb,MW,'bt')
            if LV>0:b.box(x-.2,x+.2,y0+1.2,yb,7.1,7.75,MW,'ns');b.box(x-.3,x+.3,yb-.12,yb,6.9,7.95,'mm_fr','n')
        with b.at(PG.MY_DOOR,yb): # tall bronze door frame, half way between the 4th and 5th column [536]
            b.box(-1.75,1.75,-.55,0,.0,5.8,'mm_door','nb')
            if LV>=0:qz(b,-1.55,1.55,.08,5.6,-.56,'mm_gl2')
            if LV>0:
                for x in(-1.55,-.72,.02,.72,1.55):b.box(x-.04,x+.04,-.62,-.55,.05,5.65,'mm_door','n')
                for z in(2.45,3.9):b.box(-1.55,1.55,-.61,-.55,z-.04,z+.04,'mm_door','n')
def mengmw_tech(s):
    b=s.b;rg=s.rng
    mslab(s,-31.,41.7,41.7,21.2,29.6,41.1,False);mslab(s,-29.7,39.6,42.4,-41.6,-33.1,-21.6,True)
    cx,cy=MC;n=64 if LV>1 else 48 if LV>0 else 24 if LV==0 else 6;zt=8.9;zu=3.9
    # ---- brick drum with a roof garden; two tall pierced panels to the street [533] [535]
    h=13.5;b.lathe([(MR,zt-.3 if LV>=0 else zu),(MR,h),(MR-.45,h),(MR-.45,h-1.)],MB,n,cx,cy);b.lathe([(MR-.45,h-.99),(0,h-.99)],'grass',n,cx,cy)
    ring(b,cx,cy,-62,62,MR,3.4,zt-.3,MB,max(4,n//3));ring(b,cx,cy,-62,62,MR+.03,3.4,3.52,'mm_pink',max(4,n//3))
    if LV>=0:
        o_,i_=[[pol(cx,cy,-62+124*i/max(4,n//3),r) for i in range(max(4,n//3)+1)] for r in(MR+.03,MR-.3)]
        for (a,c),(d,e) in zip(zip(o_,o_[1:]),zip(i_,i_[1:])):fo(b,[(*a,3.4),(*c,3.4),(*e,3.4),(*d,3.4)],'mm_pink',(0,0,-1));fo(b,[(*d,3.4),(*e,3.4),(*e,3.92),(*d,3.92)],'mm_pink',(cx-d[0],cy-d[1],0))
    if LV>=0:
        for i in range(-2,3):
            c=i*4.;w=math.sqrt((MR-.5)**2-(abs(c)+.3)**2);b.box(cx-w,cx+w,cy+c-.2,cy+c+.2,h-1.,h-.72,'paving','b');b.box(cx+c-.2,cx+c+.2,cy-w,cy+w,h-1.,h-.74,'paving','b')
        for t in(-42,42):
            with b.at(*pol(cx,cy,t,MR),0,t+90):
                b.box(-.86,.86,-.10,.35,4.15,9.35,'mm_dk','nb');x0,x1,z0,z1=-.86,.86,4.15,9.35;b.box(x0-.06,x0+.08,-.2,-.05,z0-.08,z1+.08,MB,'n');b.box(x1-.08,x1+.06,-.2,-.05,z0-.08,z1+.08,MB,'n')
                nx,nz=(5,14) if LV>0 else (3,6);w=.045 if LV>0 else .08
                for i in range(1,nx):x=x0+(x1-x0)*i/nx;b.box(x-w,x+w,-.19,-.1,z0,z1,MB,'nbt')
                for j in range(nz+1):z=z0+(z1-z0)*j/nz;b.box(x0,x1,-.185,-.1,z-w,z+w,MB,'nwe')
    # ---- brick wing along the street, narrow windows, over open ground floor
    e62=pol(cx,cy,62,MR);w62=pol(cx,cy,-62,MR);So=[(40.6,-21.6),(39.2,-18.),(37.1,-13.8),w62];No=[e62,(36.4,13.6),(37.8,17.6),(38.7,22.4),(39.1,29.55)]
    pw=mbw(rg,.0,.34)
    for P,sg in((So,1),(No,-1)):
        O=curve(P,4 if LV>=0 else 1);tot=sum(math.dist(a,c) for a,c in zip(O,O[1:]));k=7 if sg<0 else 5;S=0;pos=[(tot-2.8-2.05*i) if sg>0 else 2.6+2.05*i for i in range(k)]        # five and seven windows, counted from the drum [533]
        for p,q in zip(O,O[1:]):
            L=math.dist(p,q);ops=[(max(.03,u-S-.39),min(L-.03,u-S+.39),pw,'mm_gl') for u in pos if S<=u<S+L]
            with edge(b,p,q):
                wal(b,L,3.5,zt,MB,[(4.7,7.75,ops)] if ops else ());b.box(0,L,-.03,.3,3.4,3.52,'mm_pink','twe')
            S+=L
        if sg>0:SO=O
        else:NO=O
    # roofs and soffits of the two links, with the ring between them
    rs=arcp(cx,cy,MQ-.02,95,262,n//2) if LV>=0 else arcp(cx,cy,MQ,95,262,5)
    CW=curve([pol(cx,cy,226,MQ),(15.2,-13.2),(9.8,-16.4),(3.,-18.2),(-5.,-19.),(-11.5,-20.),(-16.,-21.58)],5 if LV>=0 else 1)                 # glass wall that sweeps from the ring along the foot of the south slab [537] [539]
    xl=25.4;a1=math.degrees(math.acos((xl-cx)/MQ));RG=arcp(cx,cy,MQ,a1,226,n//2 if LV>=0 else 5)
    for z,m,f in((zt-.05,'roof_pale',1),(zu-.0,'mm_soff',-1)):
        q=[(xl,23.75)]+RG+([(16.,-21.6)] if f<0 else CW[1:])+SO+arcp(cx,cy,MR-.02,-62,62,8)[1:-1]+NO+[(36.,29.55),(36.,23.75)]
        if f>0 or LV>=0:b.fill([(*p,z) for p in (q if f>0 else q[::-1])],m)
    ug(b,[(xl,23.75),RG[0]],zu,zt,(),rg,(1.5,.75));ug(b,RG,zu,zt,(),rg,(.75,.85));ug(b,CW,.1,zt,(3.55,),rg,(1.4,.3))
    # under the ring: clear glass set back towards the court, open car port with brick piers towards the street
    m=36 if LV>0 else 16 if LV==0 else 6;G=arcp(cx,cy,12.1,92,262,m)
    for i,(p,q) in enumerate(zip(G,G[1:])):
        L=math.dist(p,q)
        with edge(b,p,q):
            qz(b,0,L,.05,zu,0,'mm_gl2' if i%3 else 'mm_gl')
            if LV>=0:b.box(-.04,.04,-.12,.02,0,zu,'mm_fr','nbt')
            if LV>0:b.box(0,L,-.08,0,0,.12,'mm_fr','n');b.box(0,L,-.08,0,2.55,2.62,'mm_fr','n')
    BW=[(34.2,-21.6),(31.2,-12.6),(33.6,-6.),(34.6,.3),(33.6,6.6),(31.2,13.)]                # north of the ring the way through to the street is open [534] [996]
    for p,q in zip(BW,BW[1:]):
        L=math.dist(p,q)
        with edge(b,p,q):
            qz(b,0,L,0,zu,0,MB);b.face([(L,.25,0),(0,.25,0),(0,.25,zu),(L,.25,zu)],MB) if LV>=0 else None
            if LV>=0 and L>5:
                for x in(L*.3,L*.7):b.box(x-1.1,x+1.1,-.05,0,.05,2.7,'mm_fr','n');qz(b,x-1.,x+1.,.15,2.6,-.055,'mm_gl2')
    for p,q in((G[0],(31.2,13.)),((31.2,-12.6),G[-1])):
        with edge(b,q,p):qz(b,0,math.dist(p,q),0,zu,0,MB);b.face([(0,.02,0),(math.dist(p,q),.02,0),(math.dist(p,q),.02,zu),(0,.02,zu)][::-1],MB)
    if LV>=0:
        # few broad brick piers [533] [535]; white columns carry the open northern end
        for x,y,h in((37.95,-16.9,.5),(36.1,-13.3,.55),(33.9,-9.3,.8),(34.2,9.6,.6),(40.3,.3,.35)):b.box(x-.5,x+.5,y-h,y+h,0,3.4,MB,'bt')
        b.cyl(.36,0,3.92,MW,36.8,24.4,14 if LV>0 else 8,False);b.box(31.3,31.9,16.7,17.3,0,3.92,MB,'bt')
        for a,c in zip(SO[1:7:3],SO[4:10:3]):rail(b,[(a[0]-.6,a[1]+.4,0),(c[0]-.6,c[1]-.4,0)],1.05,'mm_fr',.13)
        with edge(b,SO[0],SO[4]): # guard room at the south end: brick below wide windows [535]
            L=math.dist(SO[0],SO[4]);b.box(.0,L*.75,.3,.6,0,.9,MB,'b');b.box(.0,L*.75,.32,.58,.9,3.4,'mm_fr','b')
            for x in(.2,L*.38):qz(b,x,x+L*.33,1.,3.2,.31,'mm_gl')
    # ---- curved clear pavilion before the west end of the north slab [106] [536]
    (px,py),pr=PG.MY_P,PG.MY_PR;t0_,t1_=PG.MY_PA;k=21 if LV>0 else 11 if LV==0 else 4;Q=arcp(px,py,pr,t0_,t1_,k)
    for i,(p,q) in enumerate(zip(Q,Q[1:])):
        L=math.dist(p,q)
        with edge(b,p,q):
            qz(b,0,L,.05,7.3,0,'mm_gl1' if i%4==1 else 'mm_gl')
            if LV>=0:b.box(-.035,.035,-.1,.02,0,7.3,'mm_fr','nbt')
            if LV>0:[b.box(0,L,-.08,0,z-.035,z+.035,'mm_fr','n') for z in(.1,2.6,3.9,5.7)]
    ug(b,arcp(px,py,pr+.12,t0_,t1_,k),7.3,9.,(),rg,(.2,.2));b.fill([(*p,8.95) for p in arcp(px,py,pr+.1,t0_,t1_,k)],'roof_pale');b.fill([(*p,8.9) for p in arcp(px,py,pr+.1,t0_,t1_,k)][::-1],'mm_soff')
    if LV>=0:
        with b.at(*pol(px,py,247,pr),0,247+90):b.box(-1.1,1.1,-.3,0,0,2.9,'mm_door','nb');qz(b,-1.,1.,.1,2.8,-.31,'mm_gl2')
    # ---- door in the sweeping U-glass wall towards the south slab [537] [538], lamps of the court
    if LV>=0:
        with b.at(4.6,-17.65,0,180+13):
            b.box(-2.,-1.5,-1.1,.5,0,7.,'mm_panel','b');b.box(1.5,2.,-1.1,.5,0,7.,'mm_panel','b');b.box(-1.5,1.5,-1.1,.5,6.3,7.,'mm_panel','we');qz(b,-1.5,1.5,0,6.3,-.35,'mm_gl2')
            if LV>0:
                for x in(-1.47,-.03,1.41):b.box(x,x+.06,-.42,-.35,0,6.3,'mm_fr','nbt')
                for z in(2.5,3.9):b.box(-1.5,1.5,-.41,-.35,z-.035,z+.035,'mm_fr','nwe')
        for x,y in PG.MY_LAMPS:b.cyl(.085,0,3.35,'mm_lamp',x,y,8 if LV>0 else 5)
    myard(b)
def myard(b):
    """sunken yard with a brick slope west of the bridge to the door, light well with a curved stair east of it, round the bed before the door; black rails [534] [536] [537] [995] [996], measured from the photos with the slabs as scale"""
    D=-3.7;A,Y=PG.MY_A,PG.MY_B;g0,g1=PG.MY_BR;yb=23.8;ys=PG.MY_S;cA=(-3.,18.5);cB=(17.5,18.)
    def wl(p,q,z0,z1,c,m=MB):fo(b,[(*p,z0),(*q,z1),(*q,0.),(*p,0.)],m,(c[0]-(p[0]+q[0])/2,c[1]-(p[1]+q[1])/2,0))
    a0,a1,a2,e,br=A[:5];f0,f1,f2=(a0[0],15.4),(a1[0],15.8),e;ze=D;arc=A[6:]
    b.fill([(*a0,-.02),(*a1,-.02),(*f1,D),(*f0,D)],'g_brick_red');b.fill([(*a1,-.02),(*a2,-.02),(*e,D),(*f1,D)],'g_brick_red')
    b.fill([(*p,D) for p in[f0,f1,e,br,(g0,yb)]+arc],'g_brick_red')
    wl(a0,f0,-.02,D,cA);wl(f0,arc[-1],D,D,cA);b.face([(*a2,0),(*e,0),(*e,ze)],MB);
    if LV<0:arc=arc[::5];wl(e,br,D,D,cA);Y=[Y[i] for i in(0,1,2,6,10,11,14,17,19,20)]
    for p,q in zip(arc,arc[1:]):wl(p,q,D,D,cA)
    if LV<0:b.box(g0,g1,br[1],yb,D,0,MB,'tbns')
    else: # bridge to the door: edge of brown panels, open underneath; it starts where the solid ground of the round bed ends
        q0=Y[2];U=[e,q0,(g1,yb),(g0,yb),br];b.fill([(*p,-.9) for p in U[::-1]],'mm_panel');b.fill([(*p,D) for p in U],'g_brick_red')
        for p,q,c in((br,e,cA),((g0,yb),br,cA),(q0,(g1,yb),cB)):fo(b,[(*p,-.9),(*q,-.9),(*q,-.02),(*p,-.02)],'mm_panel',(c[0]-(p[0]+q[0])/2,c[1]-(p[1]+q[1])/2,0))
        fo(b,[(*e,D),(*q0,D),(*q0,-.9),(*e,-.9)],MB,(0,1,0));fo(b,[(g0,yb,D),(g1,yb,D),(g1,yb,-.9),(g0,yb,-.9)],'mm_ug',(0,-1,0))
    b.fill([(*p,D) for p in Y],'g_brick_red')
    for i,(p,q) in enumerate(zip(Y,Y[1:])):
        if i>=(0 if LV<0 else 2):
            if LV>=0 and i==PG.MY_MOUTH:continue
            wl(p,q,D,D,cB)
    if LV<0:return
    # curved stair: enters at the south-west, turns round the bed down to the well
    (bx,by),r0,r1,t0,t1=PG.MY_ST;n=22 if LV>0 else 8;h=-D/n;an=lambda i:t0+(t1-t0)*i/n
    p,q=Y[PG.MY_MOUTH],Y[PG.MY_MOUTH+1];wl(p,q,D,D,cB)
    for i in range(n-1):
        z=-h*(i+1);Q=[pol(bx,by,an(i),r0),pol(bx,by,an(i),r1),pol(bx,by,an(i+1),r1),pol(bx,by,an(i+1),r0)];b.face([(*k,z) for k in Q],'rm_gran');fo(b,[(*Q[2],z-h),(*Q[3],z-h),(*Q[3],z),(*Q[2],z)],'rm_gran',(-math.sin(math.radians(an(i+1))),math.cos(math.radians(an(i+1))),0))        # faces of the risers look down the stair
        if an(i)>=PG.MY_T1-.5:fo(b,[(*Q[1],D),(*Q[2],D),(*Q[2],z),(*Q[1],z)],MB,(Q[1][0]-bx,Q[1][1]-by,0))
    z=lambda q:[(*p,0.) for p in q];M=PG.MY_MOUTH;R_=lambda P:rail(b,z(P),1.05,'mm_fr',.13)
    R_([(a0[0],arc[-1][1]+.05),a0,a1,a2,e,br,(g0,yb-.35)]);R_([(g1,yb-.35)]+Y[1:M+1]);R_(Y[M+1:-1]+[(Y[-1][0],yb-.4)])
    rail(b,[(*pol(bx,by,t0+(t1-t0)*i/8,r1-.12),D*i/8) for i in range(9)],1.0,'mm_fr',.13)
    if LV>1: # raised headers in lozenges: on the end wall [996] and on the slope [534]
        for a in(18.2,21.6):
            for i in range(-6,7):
                for j in range(-6,7):
                    if (abs(i)+abs(j))%3==0 and abs(i)+abs(j)<=6:y=a+i*.2;b.box(24.84,24.9,y-.06,y+.06,-1.85+j*.16-.035,-1.85+j*.16+.035,MB,'e')
        for a in(-9.6,-5.6):
            for i in range(-7,8):
                for j in range(-7,8):
                    if (abs(i)+abs(j))%3==0 and abs(i)+abs(j)<=7:
                        x=a+i*.2;t=.5+j*.05;y0=a0[1]+(a1[1]-a0[1])*(x-a0[0])/(a1[0]-a0[0]);y1=f0[1]+(f1[1]-f0[1])*(x-f0[0])/(f1[0]-f0[0]);y=y0+(y1-y0)*t;zz=D*t;b.box(x-.06,x+.06,y-.035,y+.035,zz-.04,zz+.055,MB,'b')
