"""Ground materials g_* and flat road furniture.
  python (numpy+PIL) blender/a_groundtex.py [names]   -> writes tex/g_<name>_{c.jpg,n.png,r.jpg}, 2048 px, tileable
  import a_groundtex  (inside Blender)                -> registers kit.SIZE['g_*'] (metres per tile) and ASSETS
Evidence for modules and colours: research/ground.md; W-tile sizes are whole multiples of the paving module.
UVs: kit's default planar UV (metres / SIZE) is right for all of them; rotate the UV with the street for rows that follow a street."""
import os,sys,math
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# metres per tile
G_SIZE=dict(g_asphalt=6,g_asphalt_old=8,g_concrete=6,g_concrete_slab=10,g_concrete_smooth=8,
  g_brick_red=4,g_brick_redband=6,g_brick_grey=4,g_brick_dark=4,g_brick_brown=4.8,g_brick_walk=4,g_brick_pale=6,g_permeable=6,
  g_slab_granite=12,g_slab_pink=12,g_slab_rose=7.2,g_slab_plaza=12,g_slab_axis=9.6,g_slab_sundial=7.2,g_slab_old=8,g_slab_hall=9.6,g_slab_cool=9.6,g_granite=3,g_granite_dark=3,g_granite_pink=3,
  g_greybrick=4.8,g_crazy=6,g_slate_path=6,g_pebble=2.4,g_gravel=3,g_resin_beige=4,
  g_soil=4,g_litter=4,g_sand=4,g_lawn=4,g_lawn_dark=4,g_lawn_dry=4,
  g_track_red=5,g_track_purple=5,g_track_blue=5,g_track_slate=5,g_turf=4,g_turf_light=4,
  g_court_blue=5,g_court_green=5,g_court_light=5,g_court_red=5,g_court_grey=5,
  g_tactile=2.4,g_tactile_dot=2.4,g_wood_deck=4.2,g_paint_white=3,g_paint_yellow=3,g_paint_lattice=3,w_brick_gate=2,w_brick_xt=2,w_brick_hall=2,g_slab_gym=7.36,w_rubble_buff=3)
# ------------------------------------------------------------------ assets (Blender side)
try:
    import bpy
except ImportError: bpy=None
if bpy:
    import kit
    from kit import B,PLAIN,SIZE
    SIZE.update(G_SIZE)
    PLAIN.update(g_cast_iron=((.075,.068,.060),.62,.25),g_cast_iron_hi=((.13,.12,.108),.5,.35),g_iron_red=((.20,.036,.028),.65,0),g_iron_red_hi=((.25,.055,.042),.6,0),g_hole=((.006,.006,.006),.9,0),
      g_rubber_black=((.022,.022,.023),.75,0),g_rubber_yellow=((.42,.235,.03),.65,0),g_crack=((.045,.042,.038),.95,0),g_stud=((.6,.58,.5),.25,.2))
    ZP=.006 # paint sits this far above the road so that it never z-fights on the web
    def slab(n):
        def f(lod=2):
            b=B(n);b.box(-3,3,-3,3,0,.02,n,'b' if lod else 'bnsew');return b.build()
        return f
    def ngon(r,k,a=0):return [(r*math.cos(2*math.pi*i/k+a),r*math.sin(2*math.pi*i/k+a)) for i in range(k)]
    def ring(b,r0,r1,z,m,k,z0=None):
        A,C=ngon(r0,k),ngon(r1,k)
        for i in range(k):
            j=(i+1)%k;b.face([(*A[i],z),(*C[i],z),(*C[j],z),(*A[j],z)],m)
            if z0 is not None:b.face([(*C[i],z0),(*C[j],z0),(*C[j],z),(*C[i],z)],m)
    def cover_round(name,m='g_cast_iron',hi='g_cast_iron_hi',collar=False,r=.35):
        def f(lod=2):
            b=B(name);k=[14,28,48][lod]
            if collar:                                                    # pale cement patch round the frame, seen in the dormitory paving
                P=[(p[0]*q,p[1]*q) for i,p in enumerate(ngon(r+.15,k)) for q in[1+.05*math.sin(4*math.pi*i/k+1)+.035*math.sin(6*math.pi*i/k)+.02*math.cos(14*math.pi*i/k)]];R=ngon(r,k)
                for i in range(k):j=(i+1)%k;b.face([(*R[i],.003),(*P[i],.003),(*P[j],.003),(*R[j],.003)],'g_concrete')
            if lod==0:ring(b,0,r,.006,m,k,0);return b.build()
            ring(b,r-.028,r,.008,hi,k,0);ring(b,r-.036,r-.028,.003,'g_hole',k);b.face([(*p,.005) for p in ngon(r-.036,k)],m)
            # raised lugs in rows of alternating direction, a plain centre boss and two lifting slots
            s=.046 if lod==2 else .07;n=int(r/s)+1;R=r-.055
            for i in range(-n,n+1):
                for j in range(-n,n+1):
                    x,y=i*s,j*s;rr=math.hypot(x,y)
                    if rr>R or rr<.075:continue
                    if abs(y)<.02 and abs(abs(x)-.23)<.04:continue
                    a,c=(.017,.0085) if (i+j)%2 else (.0085,.017)
                    if lod==1:a*=1.5;c*=1.5
                    b.box(x-a,x+a,y-c,y+c,.005,.009,hi,'b' if lod==2 else 'bnsew')
            if lod==2:
                ring(b,.045,.062,.009,hi,24,.005);ring(b,0,.03,.008,hi,16,.005)
                for x in(-.23,.23):b.face([(x-.02,-.009,.0056),(x+.02,-.009,.0056),(x+.02,.009,.0056),(x-.02,.009,.0056)],'g_hole')
            return b.build()
        return f
    def cover_square(lod=2,w=.62):
        b=B('manhole_square');h=w/2;m,hi='g_cast_iron','g_cast_iron_hi'
        if lod==0:b.box(-h,h,-h,h,0,.006,m,'b');return b.build()
        f=.03
        for q in((-h,h,-h,-h+f),(-h,h,h-f,h),(-h,-h+f,-h+f,h-f),(h-f,h,-h+f,h-f)):b.box(*q,0,.008,hi,'b')
        g=h-f-.007;b.face([(-h+f,-h+f,.002),(h-f,-h+f,.002),(h-f,h-f,.002),(-h+f,h-f,.002)],'g_hole');b.box(-g,g,-g,g,.002,.005,m,'b')
        n=9 if lod==2 else 6;s=2*(g-.02)/n
        for i in range(n):
            for j in range(n):
                x=-g+.02+s*(i+.5);y=-g+.02+s*(j+.5);a,c=(s*.38,s*.17) if (i+j)%2 else (s*.17,s*.38);b.box(x-a,x+a,y-c,y+c,.005,.009,hi,'b' if lod==2 else 'bnsew')
        return b.build()
    def drain_grate(lod=2,L=.70,D=.40):
        """road gully: iron frame, two leaves with cross slots; long side along x (= along the kerb)"""
        b=B('drain_grate');m='g_cast_iron';h,d=L/2,D/2;f=.03
        b.face([(-h,-d,.002),(h,-d,.002),(h,d,.002),(-h,d,.002)],'g_hole')
        for q in((-h,h,-d,-d+f),(-h,h,d-f,d),(-h,-h+f,-d+f,d-f),(h-f,h,-d+f,d-f),(-.016,.016,-d+f,d-f)):b.box(*q,.002 if q[2]>-d or q[0]>-h else 0,.012,'g_cast_iron_hi' if lod else m,'b')
        n=[4,8,11][lod]
        for s in(-1,1):
            x0,x1=(-h+f,-.016) if s<0 else (.016,h-f);p=(x1-x0)/n
            for i in range(n):b.box(x0+p*(i+.28),x0+p*(i+.80),-d+f,d-f,.002,.010,m,'bns' if lod==2 else 'bnsew')
            if lod==2:b.box(x0,x1,-.011,.011,.010,.0115,m,'b')
        return b.build()
    def quad(b,x0,x1,y0,y1,m,z=None):z=ZP if z is None else z;b.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m)
    def poly(b,P,m,z=None):b.fill([(x,y,ZP if z is None else z) for x,y in P],m)
    def zebra(lod=2,road=7.5,L=4.0,bar=.45,gap=.60):
        """road runs along y; bars 4 m long, 0.45 wide, 0.60 apart, centred on the road (seen at 二校门 and 新民路)"""
        b=B('zebra_crossing');n=int((road-.3+gap)//(bar+gap));w=n*bar+(n-1)*gap
        for i in range(n):x=-w/2+i*(bar+gap);quad(b,x,x+bar,-L/2,L/2,'g_paint_white')
        return b.build()
    def arrow(kind):
        def f(lod=2):
            b=B('arrow_'+kind);m='g_paint_white';sh=.075;hw=.225;hl=1.2;L=3.0;y0=-L/2
            def head(y):poly(b,[(-hw,y),(hw,y),(0,y+hl)],m)
            def side(s,y,xb):    # branch leaving the shaft at height y and pointing sideways
                P=[(sh,y),(.33,y+.42),(.33,y+.18),(.72,y+.62),(.33,y+1.06),(.33,y+.80),(sh,y+.36)];P=[(s*p[0],p[1]) for p in P];poly(b,P if s>0 else P[::-1],m)
            if kind=='straight':quad(b,-sh,sh,y0,y0+L-hl,m);head(y0+L-hl)
            elif kind in('left','right'):
                s=-1 if kind=='left' else 1;quad(b,-sh,sh,y0,y0+2.1,m);side(s,y0+1.74,0)
            else:
                s=-1 if kind.endswith('left') else 1;quad(b,-sh,sh,y0,y0+L-hl,m);head(y0+L-hl);side(s,y0+.55,0)
            return b.build()
        return f
    def stroke(b,p,q,w,m):
        dx,dy=q[0]-p[0],q[1]-p[1];l=math.hypot(dx,dy);nx,ny=-dy/l*w/2,dx/l*w/2;poly(b,[(p[0]-nx,p[1]-ny),(q[0]-nx,q[1]-ny),(q[0]+nx,q[1]+ny),(p[0]+nx,p[1]+ny)],m)
    def bike_mark(lod=2,ky=1.25):
        """stencilled bicycle, 1.5 wide x ~1.3 long, read by a rider travelling +y; stencil bridges keep the pieces apart"""
        b=B('bike_mark');m='g_paint_white';k=[12,20,32][lod];w=.06
        def T(p):return (p[0],(p[1]-.52)*ky)
        for cx in(-.46,.46):
            A=[T((cx+x,.29+y)) for x,y in ngon(.23,k)];C=[T((cx+x,.29+y)) for x,y in ngon(.29,k)]
            for i in range(k):j=(i+1)%k;b.face([(*A[i],ZP),(*C[i],ZP),(*C[j],ZP),(*A[j],ZP)],m)
        S=lambda p,q,ww=w:stroke(b,T(p),T(q),ww,m)
        r,bb,s,h,fr=(-.46,.29),(-.08,.29),(-.20,.73),(.27,.70),(.46,.29)
        def cut(p,q,a,c):l=math.dist(p,q);return (p[0]+(q[0]-p[0])*a/l,p[1]+(q[1]-p[1])*a/l),(q[0]-(q[0]-p[0])*c/l,q[1]-(q[1]-p[1])*c/l)
        S(*cut(r,bb,.32,.05));S(*cut(r,s,.32,.06));S(*cut(bb,s,.03,.05));S(*cut(s,h,.055,.055));S(*cut(bb,h,.10,.07));S(*cut(h,fr,.0,.31))
        S((-.32,.80),(-.10,.80),.065);S((.245,.79),(.215,.90),.05);S((.20,.955),(.38,.955),.055);return b.build()
    def yield_triangle(lod=2):
        """减速让行 triangle: outline, point towards the driver (-y); 1.2 x 3.0 (GB), seen on 新民路"""
        b=B('yield_triangle');m='g_paint_white';O=[(-.6,1.5),(0,-1.5),(.6,1.5)];cx=(0,.5);I=[(-.36,1.25),(0,-.62),(.36,1.25)]
        for i in range(3):j=(i+1)%3;poly(b,[O[i],O[j],I[j],I[i]],m)
        return b.build()
    def giveway(lod=2,L=3.6):
        """two rows of white dashes 0.60 x 0.20, gap 0.30, across one lane"""
        b=B('giveway_line')
        for y in(-.2,.2):
            for i in range(int((L+.3)//.9)):x=-L/2+i*.9+.15;quad(b,x,x+.6,y-.1,y+.1,'g_paint_white')
        return b.build()
    def dash(lod=2):b=B('lane_dash_yellow');quad(b,-.075,.075,-2,2,'g_paint_yellow');return b.build()
    def speed_hump(lod=2,n=14,s=.25,D=.35,H=.045):
        """rubber hump across one lane (3.5 m along x), black and yellow blocks, round end pieces"""
        b=B('speed_hump');w=n*s;pr=[(-D/2,0),(-D/2,.008),(-D/2+.055,H*.68),(-.07,H),(.07,H),(D/2-.055,H*.68),(D/2,.008),(D/2,0)]
        if lod==0:pr=[(-D/2,0),(-.07,H),(.07,H),(D/2,0)]
        for i in range(n):
            x0=-w/2+i*s+(.002 if lod==2 else 0);x1=-w/2+(i+1)*s-(.002 if lod==2 else 0);m='g_rubber_yellow' if i%2==0 else 'g_rubber_black'
            for (a,za),(c,zc) in zip(pr,pr[1:]):b.face([(x0,a,za),(x1,a,za),(x1,c,zc),(x0,c,zc)],m)
            if lod==2:
                for sg in(-1,1):                                         # anti-slip ribs on the slopes, a bolt on every black block, a reflector on every yellow one
                    for t in range(4):
                        xa=x0+.03+t*.052;Y=[-D/2+.062,-.078];Z=[H*.68+.0035,H+.0015]
                        q=[(xa,sg*Y[0],Z[0]+.0035),(xa+.024,sg*Y[0],Z[0]+.0035),(xa+.024,sg*Y[1],Z[1]+.0025),(xa,sg*Y[1],Z[1]+.0025)];b.face(q if sg>0 else q[::-1],m)
                xc=(x0+x1)/2
                if i%2:b.face([(xc+x,y,H+.001) for x,y in ngon(.022,10)],'g_hole');b.face([(xc+x,y,H+.002) for x,y in ngon(.013,8)],'g_cast_iron_hi')
                else:b.box(xc-.035,xc+.035,-.012,.012,H,H+.006,'g_stud','b')
        k=[4,8,12][lod]
        for sg in(-1,1):
            x=sg*w/2;P=[(x+sg*D/2*math.sin(math.pi*i/k),-D/2*math.cos(math.pi*i/k)) for i in range(k+1)];Q=[(x+sg*.07*math.sin(math.pi*i/k),-.07*math.cos(math.pi*i/k)) for i in range(k+1)]
            for i in range(k):
                q=[(*P[i],0.0),(*P[i+1],0.0),(*Q[i+1],H),(*Q[i],H)];b.face(q if sg>0 else q[::-1],'g_rubber_black',smooth=True)
            t=[(*p,H) for p in Q];b.fill(t if sg>0 else t[::-1],'g_rubber_black')
            if lod<2 or 1:
                v=[(x,y,z) for y,z in pr]                                 # closes the step between the block profile and the round end
                b.fill(v if sg>0 else v[::-1],'g_rubber_black')
        return b.build()
    def strip(name,m,w,L,lift=.004):
        """one-piece strip along y with UVs that follow the strip"""
        def f(lod=2):b=B(name);k=SIZE[m];b.face([(-w/2,-L/2,lift),(w/2,-L/2,lift),(w/2,L/2,lift),(-w/2,L/2,lift)],m,[(0,0),(w/k,0),(w/k,L/k),(0,L/k)]);return b.build()
        return f
    def crack(name,seed,L,wd,joint=False):
        """dark crack / open concrete joint along y: thin ribbon, random walk"""
        def f(lod=2):
            import random
            r=random.Random(seed);n=[6,14,40][lod];r2=[r.gauss(0,1) for _ in range(41)];b=B(name);P=[];x=v=0
            for i in range(41):v=v*.7+r2[i]*(.0015 if joint else .028);x+=v;P.append((x,-L/2+L*i/40))
            P=[P[round(i*40/n)] for i in range(n+1)];wds=[wd*(.55+.9*r.random())*(1 if joint else math.sin(math.pi*min(max(i/n,.04),.96))**.5) for i in range(n+1)]
            for i in range(n):(x0,y0),(x1,y1)=P[i],P[i+1];a,c=wds[i]/2,wds[i+1]/2;b.face([(x0-a,y0,.003),(x0+a,y0,.003),(x1+c,y1,.003),(x1-c,y1,.003)],'g_crack')
            return b.build()
        return f
    def patch(lod=2):
        """square-cut asphalt repair 2.4 x 1.6 with a dark sealed edge"""
        b=B('asphalt_patch');x,y=1.2,.8;e=.025;quad(b,-x+e,x-e,-y+e,y-e,'g_asphalt',.003)
        for q in((-x,x,-y,-y+e),(-x,x,y-e,y),(-x,-x+e,-y+e,y-e),(x-e,x,-y+e,y-e)):quad(b,*q,'g_crack',.003)
        return b.build()
    FLAT=dict(manhole_round=cover_round('manhole_round'),manhole_round_collar=cover_round('manhole_round_collar',collar=True),manhole_fire=cover_round('manhole_fire','g_iron_red','g_iron_red_hi',collar=True),manhole_square=cover_square,drain_grate=drain_grate,
      zebra_crossing=zebra,arrow_straight=arrow('straight'),arrow_left=arrow('left'),arrow_right=arrow('right'),arrow_straight_left=arrow('straight_left'),arrow_straight_right=arrow('straight_right'),speed_hump=speed_hump,bike_mark=bike_mark,
      yield_triangle=yield_triangle,giveway_line=giveway,lane_dash_yellow=dash,tactile_strip=strip('tactile_strip','g_tactile',.30,2.4),tactile_warning=strip('tactile_warning','g_tactile_dot',.60,.60),
      conc_joint=crack('conc_joint',3,5.0,.016,True),crack_a=crack('crack_a',5,3.2,.011),crack_b=crack('crack_b',11,1.8,.007),asphalt_patch=patch)
    ASSETS={**FLAT,**{n:slab(n) for n in G_SIZE}}
    def _lod():return int(os.environ.get('LV',2))
    def build():
        """flat assets on asphalt in the front, sample slabs behind in rows of ten"""
        O=[];x=0
        for n,f in FLAT.items():
            o=f(_lod());w=max(o.dimensions.x,.5);o.location.x=x+w/2;x+=w+(.6 if w<1 else 1.);O.append(o)
        b=B('base');b.box(-2,x+1,-3.2,3.2,-.05,-.001,'g_asphalt','b');O.append(b.build())
        for i,n in enumerate(G_SIZE):o=ASSETS[n](_lod());o.location=(3+(i%10)*6.6,9+(i//10)*6.6,0);O.append(o)
        return O
    def flats():
        """close-up of the small covers"""
        b=B('base');b.box(-2,9,-3,3,-.05,-.001,'g_asphalt','b');b.build()
        for i,n in enumerate(os.environ.get('G_TEX','manhole_round,manhole_round_collar,manhole_fire,manhole_square,drain_grate').split(',')):o=FLAT[n](_lod());o.location.x=i*1.1
    def field():
        """G_TEX=name[,name]: 60 x 60 m of one texture (repetition test), next one 62 m further east"""
        for i,n in enumerate(os.environ['G_TEX'].split(',')):b=B(n);x=i*62;b.box(x-30,x+30,-30,30,-.05,0,n,'b');b.build()
    def strips():
        """G_TEX=list: strips 12 m wide and 60 m deep side by side, for repetition tests from eye height and from above"""
        for i,n in enumerate(os.environ['G_TEX'].split(',')):b=B(n);x=i*12;b.box(x,x+11.8,0,60,-.05,0,n,'b');b.build()
    def sheet():
        """G_TEX=list: 3 x 3 m swatches side by side, 4 per row, on asphalt"""
        for i,n in enumerate(os.environ['G_TEX'].split(',')):
            b=B(n);x,y=(i%4)*3.1,-(i//4)*3.1;b.box(x,x+3,y-3,y,-.05,0,n,'b');b.build()
# ------------------------------------------------------------------ textures (numpy side)
def _gen():
    import numpy as np,time
    from PIL import Image,ImageDraw
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from textures import fft_noise as N,blur
    OUT=ROOT+'/tex/';n=2048
    hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)])/255.
    G={}
    ALB=.74   # the hex values in ground.md are sunlit photo pixels; this linear factor makes a sunlit render (preview.py, ev -1) land on them
    def dim(t,k=ALB):l=np.where(t<=.04045,t/12.92,((t+.055)/1.055)**2.4)*k;return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)
    def tex(f):G[f.__name__]=f;return f
    clip=np.clip
    def ss(x,a,b):t=clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
    def save(name,a,h,ro,W,target=None,flat=.9,fl=.35,slope=1.):
        """fl: metres; brightness swings longer than this are flattened by `flat` so that the tile never shows at a distance"""
        px=n/W
        if flat:
            L=a.mean(-1);b=blur(L,fl*px);a=a*((b.mean()/b)**flat)[...,None]
            for c in range(3):q=blur(a[...,c],fl*2.5*px);a[...,c]*=(q.mean()/q)**(flat*.6)
            h=h-blur(h,fl*px)*.8
        m0=a.reshape(-1,3).mean(0);a=a*(dim(hx(target) if target is not None else m0)/m0)
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*px/2*slope;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*px/2*slope
        v=np.stack([-gx,gy,np.ones_like(h)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
        q=lambda x:Image.fromarray((clip(x,0,1)*255+.5).astype('uint8'))
        q(a).save(f'{OUT}{name}_c.jpg',quality=91);v=v*.5+.5;v[...,2]=np.round(v[...,2]*32)/32;v[...,:2]=np.round(v[...,:2]*127.5)/127.5;q(v).save(f'{OUT}{name}_n.png');q(ro).save(f'{OUT}{name}_r.jpg',quality=88)
        print(name,W,'mean',(a.reshape(-1,3).mean(0)*255).round().astype(int),'slope',round(float(np.sqrt((gx**2+gy**2).mean())),3),flush=True)
    def recol(src,name,frm,to,W):
        """same relief, other colour"""
        import shutil
        a=np.asarray(Image.open(f'{OUT}{src}_c.jpg')).astype(float)/255;m=a.reshape(-1,3).mean(0);a=clip(a*(dim(hx(to))/m),0,1);Image.fromarray((a*255+.5).astype('uint8')).save(f'{OUT}{name}_c.jpg',quality=91)
        for s in('n.png','r.jpg'):shutil.copyfile(f'{OUT}{src}_{s}',f'{OUT}{name}_{s}')
        print(name,'from',src,flush=True)
    def grid(W):
        c=(np.arange(n)+.5)/n*W;return np.meshgrid(c,c)
    # ---- unit layouts: each returns x0,y0,w,h,typ per pixel (metres, x0/y0 may be outside [0,W))
    def bond(w,h,shift=.5,jit=None):
        def f(x,y,W):
            r=np.floor(y/h);s=(r*shift)%1
            if jit is not None:s=s+np.random.default_rng(jit).uniform(-.12,.12,round(W/h))[r.astype(int)%round(W/h)]
            c=np.floor(x/w-s);return (c+s)*w,r*h,w,h,0
        return f
    def basket(l,k=2):
        def f(x,y,W):
            i,j=np.floor(x/l),np.floor(y/l);o=((i+j)%2)==0;t=l/k
            return np.where(o,i*l,np.floor(x/t)*t),np.where(o,np.floor(y/t)*t,j*l),np.where(o,l,t),np.where(o,t,l),0
        return f
    def herring(u):
        def f(x,y,W):
            i,j=np.floor(x/u),np.floor(y/u);k=(i-j)%4;H=k<2
            return np.where(H,i-(k==1),i)*u,np.where(H,j,j-(k==3))*u,np.where(H,2*u,u),np.where(H,u,2*u),0
        return f
    def banded(mod,band,inner,sl):
        """grid of stone bands; between them panels of `inner` paving. typ 1 = band"""
        def f(x,y,W):
            X,Y=np.floor(x/mod)*mod,np.floor(y/mod)*mod;u,v=x-X,y-Y;p=mod-band
            a=inner(u,v,p);bx=u>=p;by=v>=p
            x0=np.where(bx,X+p,np.where(by,X+np.floor(u/sl)*sl,X+a[0]));y0=np.where(bx,np.where(by,Y+p,Y+np.floor(v/sl)*sl),np.where(by,Y+p,Y+a[1]))
            w=np.where(bx,band,np.where(by,sl,a[2]));h=np.where(bx,np.where(by,band,sl),np.where(by,band,a[3]));return x0,y0,w,h,(bx|by).astype(int)
        return f
    def packed(W,g,sizes,seed):
        """random ashlar on a g-metre grid, periodic"""
        r=np.random.default_rng(seed);k=round(W/g);L=-np.ones((k,k),int);R=[]
        for q in range(k*k):
            j,i=divmod(q,k)
            if L[j,i]>=0:continue
            for a,c in [sizes[t] for t in r.permutation(len(sizes))]+[(1,1)]:
                J=(np.arange(c)+j)%k;I=(np.arange(a)+i)%k
                if (L[np.ix_(J,I)]<0).all():L[np.ix_(J,I)]=len(R);R.append((i,j,a,c));break
        R=np.array(R,float)*g
        def f(x,y,W_):
            q=R[L[np.floor(y/g).astype(int)%k,np.floor(x/g).astype(int)%k]];x0=q[...,0]+np.where(x<q[...,0]-1e-9,-W,0)+np.floor(x/W)*W*0;y0=q[...,1]+np.where(y<q[...,1]-1e-9,-W,0)
            x0=np.where(x>=q[...,0]+W-1e-9,q[...,0]+W,x0);y0=np.where(y>=q[...,1]+W-1e-9,q[...,1]+W,y0);return x0,y0,q[...,2],q[...,3],0
        return f
    def panel18(x,y,W):
        """1.8 m panel of the 主楼 square: rows of 0.6 m stones cut 0.6+0.6+0.6 or 0.9+0.9 (chosen by the caller through floor)"""
        raise NotImplementedError
    # ---- paved surface
    def paved(name,lay,cols,wts,joint,jd,sand,target,seed,W=None,bev=.004,rnd=.004,jit=.05,grain=.05,speck=.0,stain=.05,moss=0.,rough=.85,tilt=.004,step=.0007,chip=.35,band=None,edge=.14,flat=.9,fl=.35,pit=.0005,wob=.0012,tint=.012,spots=0,relief=None,shade=.3):
        W=W or G_SIZE[name];px=W/n;x,y=grid(W);r=np.random.default_rng(seed)
        nx,ny=N(n,2.2,seed+1,4*W,140*W/4),N(n,2.2,seed+2,4*W,140*W/4)
        x0,y0,w,h,typ=lay(x+nx*wob*.4,y+ny*wob*.4,W);typ=np.broadcast_to(typ,x.shape);w=np.broadcast_to(w,x.shape);h=np.broadcast_to(h,x.shape)
        K=round(W/.02);ix=np.round((x0%W)/.02).astype(int)%K;iy=np.round((y0%W)/.02).astype(int)%K
        T=lambda f:f((K,K))[iy,ix]
        rot=T(lambda s:r.normal(0,1,s))*wob*.5;ex=np.abs(x-x0-w/2+nx*wob*.4)-w/2+joint/2+rot*(y-y0-h/2)/np.maximum(h,.05);ey=np.abs(y-y0-h/2+ny*wob*.4)-h/2+joint/2+rot*(x-x0-w/2)/np.maximum(w,.05)
        qx,qy=np.maximum(ex+rnd,0),np.maximum(ey+rnd,0);d=rnd-np.hypot(qx,qy)-np.minimum(np.maximum(ex+rnd,ey+rnd),0)
        f1,f2,f3=N(n,1.7,seed+3,6*W),N(n,.8,seed+4,60*W/2),N(n,.2,seed+5,n/6);mid=N(n,2.6,seed+6,1.2*W,40*W)
        d=d-chip*.003*clip(N(n,1.6,seed+7,30*W)-1.3,0,3)
        m=ss(d,-px*.6,px*.6);bz=clip(d/bev,0,1)
        ids=T(lambda s:r.choice(len(cols),s,p=wts));C=np.array([hx(c) for c in cols])[ids]
        if band:
            bi=T(lambda s:r.integers(0,len(band),s));C=np.where((typ==1)[...,None],np.array([hx(c) for c in band])[bi],C)
        J=T(lambda s:clip(r.normal(0,1,s),-2,2));t=T(lambda s:r.normal(0,1,s))
        a=C*(1+jit*J+grain*(.5*f1+.6*f2+.7*f3)+stain*clip(mid,-2,2))[...,None];a[...,0]*=1+tint*t;a[...,2]*=1-tint*t
        if speck:
            s1=N(n,0,seed+8,n/9,n/2.6);s2=N(n,0,seed+9,n/8,n/2.5);sp=speck*np.where(typ==1,1,1)
            a=a*(1-(sp*ss(s1,1.1,1.9)*1.7))[...,None];a=a*(1+(sp*ss(s2,1.2,2.)*1.1))[...,None]
        a*=(1-edge*np.exp(-np.maximum(d,0)/.007)*(1+.5*f1*.6))[...,None]
        if spots:                                                                          # chewing gum and drip marks
            S=np.zeros((n,n));q=r.uniform(0,W,(int(spots*W*W),2));rr=r.uniform(.008,.022,len(q))
            for (sx,sy),R in zip(q,rr):
                k=int(R*2/px)+2;ii=(np.arange(-k,k+1)+int(sy/px));jj=(np.arange(-k,k+1)+int(sx/px));dd=np.hypot(*np.meshgrid(np.arange(-k,k+1)*px,np.arange(-k,k+1)*px));S[np.ix_(ii%n,jj%n)]=np.maximum(S[np.ix_(ii%n,jj%n)],ss(-dd,-R,-R*.5))
            a*=(1-.16*S)[...,None]
        mo=np.ones((n,n,3))*hx(sand)*(1+.10*f3+.09*f1)[...,None]
        if moss:mo=mo+(hx('5a6238')-mo)*(moss*ss(N(n,2.2,seed+10,3*W),.1,1.5))[...,None]
        a=mo+(a-mo)*m[...,None]
        tx,ty=T(lambda s:r.normal(0,tilt,s)),T(lambda s:r.normal(0,tilt,s));z=T(lambda s:clip(r.normal(0,step,s),-2*step,2*step))
        H=-jd*(1-m)*(1+.15*f1)-bev*.45*(1-bz)**2+m*(z+tx*(x-x0-w/2)+ty*(y-y0-h/2)+pit*(.5*f2+.6*f3)+pit*f1)
        if relief is not None:q=relief(x,y,f1);H=H+m*q;q=(q-q.min())/(q.max()-q.min());a*=(1+shade*(q-q.mean())*m)[...,None]
        ro=rough+.05*f2*.6+.06*(1-m)+.03*J*m;save(name,a,H,ro,W,target,flat,fl)
    @tex
    def g_brick_grey(): paved('g_brick_grey',bond(.2,.1),['9a978f','86857c','b1ada3','8f897f'],[.42,.28,.16,.14],.004,.004,'6b665c','908c83',101,moss=.25,spots=1.)
    @tex
    def g_brick_dark(): paved('g_brick_dark',bond(.2,.1),['77706a','6a6562','837b73','5f5b59'],[.4,.3,.15,.15],.005,.005,'4c4845','6f6964',111,spots=1.2,stain=.06)
    @tex
    def g_brick_walk(): paved('g_brick_walk',bond(.2,.1,0),['8a8378','7f786d','968e82','8d7d6e'],[.4,.3,.2,.1],.005,.0045,'59534a','847c71',121,moss=.2,spots=1.5,jit=.045)
    @tex
    def g_permeable(): paved('g_permeable',bond(.24,.12,.5,7),['a09d90','6f6e66','8b897e','b0ada0'],[.36,.30,.20,.14],.004,.004,'5d5a50','85837a',131,pit=.0011,grain=.075,speck=.12,rough=.92,jit=.05)
    @tex
    def g_brick_pale(): paved('g_brick_pale',bond(.3,.15),['cfcac0','c3bdb1','d6d1c7','bab3a6'],[.4,.3,.18,.12],.004,.004,'8f887a','c4beb2',141,moss=.12,spots=.8,jit=.035,pit=.0008,rough=.9)
    @tex
    def g_brick_red(): paved('g_brick_red',basket(.2),['8c6d64','7e5e55','957a70','70534c','846d66'],[.36,.27,.17,.12,.08],.005,.005,'5b5048','84665e',151,moss=.15,spots=.8,jit=.06)
    @tex
    def g_brick_redband(): paved('g_brick_redband',banded(2.0,.4,basket(.2),.8),['8c6d64','7e5e55','957a70','70534c','846d66'],[.36,.27,.17,.12,.08],.005,.005,'5b5048','9c867d',161,band=['c6beb1','bdb5a7','cdc6ba'],jit=.05,spots=.8,moss=.1,fl=1.5,flat=.45)
    @tex
    def g_brick_brown():
        # old brick under the trees: running rows with herringbone repairs
        A,Bh=bond(.2,.1),herring(.1);W=G_SIZE['g_brick_brown'];sel=N(24,2.4,5,1,6);sel=sel>.55
        def lay(x,y,W_):
            q=sel[np.floor(y/.2).astype(int)%24,np.floor(x/.2).astype(int)%24];a=A(x,y,W);b=Bh(x,y,W);x0,y0,w,h=[np.where(q,b[i],a[i]) for i in range(4)]
            bx0,by0=np.floor(x/.2)*.2,np.floor(y/.2)*.2                          # cut bricks at the seam between both bonds
            def Q(X,Y):return sel[np.floor(Y/.2+1e-6).astype(int)%24,np.floor(X/.2+1e-6).astype(int)%24]
            L=np.where(Q(x-.2,y)!=q,np.maximum(x0,bx0),x0);R=np.where(Q(x+.2,y)!=q,np.minimum(x0+w,bx0+.2),x0+w);D=np.where(Q(x,y-.2)!=q,np.maximum(y0,by0),y0);U=np.where(Q(x,y+.2)!=q,np.minimum(y0+h,by0+.2),y0+h);return L,D,R-L,U-D,0
        paved('g_brick_brown',lay,['8a7f74','7a6d62','8b695f','9a8f84','6c6157'],[.40,.30,.07,.12,.11],.006,.006,'4a4238','7e7267',171,moss=.45,stain=.11,step=.0014,tilt=.008,chip=.6,spots=2,fl=.45,flat=.8)
    @tex
    def g_greybrick(): paved('g_greybrick',bond(.24,.12),['7d7d79','6f706e','8a8a84','67686a','7f7a70'],[.36,.28,.16,.12,.08],.006,.006,'56534a','75756f',181,moss=.55,stain=.09,step=.0016,tilt=.010,chip=.9,pit=.0009,rnd=.007,bev=.006,fl=.4,flat=.85)
    @tex
    def g_slab_granite(): paved('g_slab_granite',bond(1.2,.6),['d8c8b0','cbb99f','b8ac9a','d2c3a8','c4b49a'],[.3,.27,.15,.16,.12],.004,.003,'9b8d78','ccbca2',191,bev=.002,rnd=.002,jit=.025,grain=.03,speck=.13,stain=.02,rough=.62,tilt=.0012,step=.0003,edge=.05,pit=.0003,chip=.2,wob=.0004,spots=.4,fl=.9)
    @tex
    def g_slab_pink(): paved('g_slab_pink',bond(1.2,.6),['c99f88','c39679','d0a890','bd9280'],[.4,.25,.2,.15],.004,.003,'937462','c69a83',201,bev=.002,rnd=.002,jit=.03,grain=.03,speck=.13,stain=.02,rough=.62,tilt=.0012,step=.0003,edge=.05,pit=.0003,chip=.2,wob=.0004,spots=.4,fl=.9)
    @tex
    def g_slab_rose(): paved('g_slab_rose',bond(.9,.45),['b9a08c','a68d7b','c2ab97','ab968a'],[.4,.28,.18,.14],.005,.003,'7c6c60','b09784',211,bev=.003,rnd=.003,jit=.035,grain=.06,speck=.30,stain=.03,rough=.75,tilt=.002,edge=.09,pit=.0010,chip=.3,wob=.0006,spots=.6,fl=.8)
    @tex
    def g_slab_axis(): paved('g_slab_axis',bond(.6,.6,0),['cfc1ab','c8b9a1','d6c9b5','c0b29c'],[.42,.28,.18,.12],.004,.003,'95897a','cbbda6',221,bev=.002,rnd=.002,jit=.028,grain=.035,speck=.15,stain=.025,rough=.66,tilt=.0014,step=.0004,edge=.07,pit=.0004,chip=.2,wob=.0004,spots=.5,fl=.7)
    @tex
    def g_slab_gym(): paved('g_slab_gym',bond(.92,.46,0),['cbbba8','c3b3a1','d2c2ae','baac9d'],[.4,.3,.18,.12],.005,.003,'8a7d70','c6b7a4',281,bev=.002,rnd=.002,tint=.006,jit=.018,grain=.045,speck=.26,stain=.035,rough=.72,tilt=.0014,step=.0004,edge=.08,pit=.0006,chip=.25,wob=.0005,spots=.8,fl=.8)      # 綜合體育館.jpg
    @tex
    def w_rubble_buff():
        # retaining wall of 清华路 west (web_qinghualu_ginkgo_pine_slope.jpg): flat buff field stones, raised pointing between them
        W=G_SIZE['w_rubble_buff'];x,y=grid(W);r=np.random.default_rng(291);P=[]
        for j in range(12):                                                                # rows of stones .25 high, .2 to .5 wide, periodic
            u=np.cumsum(r.uniform(.2,.5,20));u=u[u<W-.12];P+=[(a+r.normal(0,.03),(j+.5)*W/12+r.normal(0,.045)) for a in u]
        P=np.array(P);wx,wy=x+N(n,2.6,292,2*W,10*W)*.020,y+N(n,2.6,293,2*W,10*W)*.020;d1=np.full((n,n),9.);d2=d1.copy();I=np.zeros((n,n),int)
        for i,(px_,py_) in enumerate(P):
            dx=np.abs(wx-px_)%W;dy=np.abs(wy-py_)%W;d=np.hypot(np.minimum(dx,W-dx)*.72,np.minimum(dy,W-dy)*1.15);k=d<d1;d2=np.where(k,d1,np.minimum(d2,d));I=np.where(k,i,I);d1=np.minimum(d1,d)
        e=(d2-d1)/2;f1,f2=N(n,1.8,294,5*W),N(n,.8,295,60*W/2);m=ss(e,.011,.019);ed=np.exp(-((e-.019)/.006)**2)
        C=np.array([hx(c) for c in('b09a6c','a08a60','bda97e','94825f','a7946f')])[r.integers(0,5,len(P))][I]*(1+.07*r.normal(0,1,len(P))[I]+.08*f1+.06*f2)[...,None]
        a=np.array(hx('b3a486'))*(1+.05*f1+.06*f2)[...,None];a=a+(C-a)*m[...,None];a=a*(1-.34*ed)[...,None]
        tl=r.normal(0,.035,(len(P),2))[I];h=np.where(m>.5,.010*f1*.5+.0016*f2+.012*ss(e,.015,.06),.016+.001*f2)-.010*ed;save('w_rubble_buff',a,h,.88+.04*f2*.5,W,'9a8b6c',.6,.8,slope=.3)
    @tex
    def g_slab_sundial(): paved('g_slab_sundial',bond(.6,.6,0),['cbc4b0','c4bda9','d0c9b6','bdb5a1'],[.36,.34,.16,.14],.004,.003,'8d8778','c7c0ac',231,bev=.002,rnd=.002,jit=.02,grain=.045,speck=.10,stain=.035,rough=.72,tilt=.0012,step=.0004,edge=.07,pit=.0004,chip=.25,wob=.0005,spots=.3,fl=.7)
    @tex
    def g_slab_plaza():
        # 主楼 square: dark lines on an exact 2.00 m grid (measured on the satellite: 20.1 px at 0.1 m), 0.2 m wide, 1.8 m panels of 0.6 / 0.9 m stones between them
        r=np.random.default_rng(3);K=6;V=r.integers(0,2,(K,K));cut=r.integers(0,2,(K,K,3))
        def inner_xy(X,Y,u,v):
            i,j=np.round(X/2).astype(int)%K,np.round(Y/2).astype(int)%K;t=V[j,i]==1;uu,vv=np.where(t,v,u),np.where(t,u,v)
            row=clip(np.floor(vv/.6),0,2).astype(int);w=np.where(cut[j,i,row]==1,.9,.6);a=np.minimum(np.floor(uu/w)*w,1.8-w);b=row*.6
            return np.where(t,b,a),np.where(t,a,b),np.where(t,.6,w),np.where(t,w,.6)
        def lay(x,y,W):
            X,Y=np.floor(x/2)*2,np.floor(y/2)*2;u,v=x-X,y-Y;a=inner_xy(X,Y,u,v);bx=u>=1.8;by=v>=1.8
            return (np.where(bx,X+1.8,np.where(by,X+np.floor(u/.9)*.9,X+a[0])),np.where(bx,np.where(by,Y+1.8,Y+np.floor(v/.9)*.9),np.where(by,Y+1.8,Y+a[1])),
              np.where(bx,.2,np.where(by,.9,a[2])),np.where(bx,np.where(by,.2,.9),np.where(by,.2,a[3])),(bx|by).astype(int))
        paved('g_slab_plaza',lay,['d3c5af','cbbca4','dacdb9','c4b69f'],[.4,.28,.18,.14],.005,.003,'8f8474','c3b6a2',241,band=['8a867e','85817a','8f8b83'],bev=.002,rnd=.002,jit=.028,grain=.035,speck=.15,stain=.025,rough=.66,tilt=.0014,step=.0004,edge=.07,pit=.0004,chip=.2,wob=.0004,spots=.5,fl=1.5,flat=.45)
    @tex
    def g_slab_old():
        W=G_SIZE['g_slab_old'];paved('g_slab_old',packed(W,.2,[(4,2),(3,2),(2,2),(4,3),(3,3),(2,3),(5,2)],8),['8d8a80','7c7a71','96938a','857f74'],[.38,.27,.2,.15],.010,.007,'57534a','87847a',251,bev=.010,rnd=.012,jit=.05,grain=.07,speck=.05,stain=.10,rough=.8,tilt=.006,step=.002,edge=.16,pit=.0011,chip=1.2,wob=.004,moss=.5,fl=.8,flat=.8)
    @tex
    def g_concrete_slab():
        W=G_SIZE['g_concrete_slab'];paved('g_concrete_slab',bond(5,5,0),['c4beb4'],[1.],.014,.008,'6f6a62','bdb7ad',261,bev=.008,rnd=.004,jit=.02,grain=.05,speck=.14,stain=.03,rough=.86,tilt=.0004,step=.0008,edge=.12,pit=.0012,chip=2.,wob=.0015,fl=.5,flat=.9)
    @tex
    def g_wood_deck():
        W=G_SIZE['g_wood_deck'];s=N(n,1.5,271,10,ax=(1,1));fib=N(n,1.6,272,40,ax=(9,1));fib2=N(n,.8,273,120,ax=(12,1))
        cols=['a99c88','9c8e79','b5a994','8f8373'];paved('g_wood_deck',bond(2.1,.14,.37),cols,[.36,.28,.2,.16],.007,.012,'2b2621','9f927e',274,bev=.004,rnd=.002,jit=.05,grain=.03,stain=.04,rough=.8,tilt=.003,step=.0008,edge=.12,pit=.0002,chip=.3,wob=.0006,fl=.5,flat=.85,
            relief=lambda x,y,f1:-.0011*(np.abs(((y%.14)/.14*7)%1-.5)<.17)+.0004*fib+.0002*fib2)
    # ---- continuous surfaces
    def aggregate(seed,W,mm,frac=1.):
        """stone tips about `mm` across: noise band-limited to that size"""
        k=n/(mm/1000/(W/n))/1.;return N(n,0,seed,min(k*.45,n*.30),min(k*.95,n*.5))
    def tarmac(name,W,seed,col,lo,light,frac,mm,rl,rough,mid_a,dust=0,ck=0):
        """bitumen with stones that show at the surface: Voronoi stones, some proud and light, some sunk"""
        p=stones(W,mm/1000,seed,.95,0.);d=p[1];r_=per(p,seed+1,lambda r,s:r.random(s));f=N(n,0,seed+2,n*.25,n*.5);mid=N(n,2.3,seed+3,3*W,50*W);b=N(n,1.2,seed+4,30*W);up=ss(r_,1-frac,1-frac*.55);m=ss(d,.0002,mm/1000*.28)
        a=np.ones((n,n,3))*hx(col)*(1+.07*(r_-.5)*2*m+.05*f+mid_a*mid+.035*b)[...,None];a=a+(hx(light)-a)*(up*m*per(p,seed+5,lambda r,s:r.uniform(.2,.6,s)))[...,None];sunk=ss(-r_,-.16,-.02);a=a+(hx(lo)-a)*(.34*(1-m)+.35*sunk*m)[...,None]
        k=cracks(seed+6,90,.9,.35)*ck if ck else 0;du=ss(mid,.2,1.8)*dust;a=a+(hx('b0a690')-a)*(.35*du)[...,None] if dust else a
        if ck:a=a*(1-.28*k)[...,None]
        h=(.35*r_+.65)*rl*np.sqrt(clip(d/(mm/1000*.4),0,1))*(1-.8*sunk)*(1-.5*du)+.0003*f+.0006*b-.003*k;save(name,a,h,rough-.06*up*m+.03*b,W,col)
    @tex
    def g_asphalt():tarmac('g_asphalt',6,301,'626364','454648','a9a295',.20,12,.0016,.87,.03)
    @tex
    def g_asphalt_old():tarmac('g_asphalt_old',8,311,'8b857b','615d56','bbb4a6',.30,15,.0020,.9,.05,1,1)
    def cracks(seed,k,thin,pr):
        """hairline net: zero lines of smooth noise, kept only in places"""
        c=N(n,3.0,seed,2,k);g=np.hypot((np.roll(c,-1,1)-np.roll(c,1,1))/2,(np.roll(c,-1,0)-np.roll(c,1,0))/2)+1e-6;return np.exp(-(np.abs(c)/g/thin)**2)*ss(N(n,2.6,seed+1,3,30),pr,pr+.5)
    @tex
    def g_asphalt_old():
        W=8;s=aggregate(311,W,14);f=N(n,0,312,n*.28,n*.5);mid=N(n,2.4,313,3*W,40*W);b=N(n,1.2,314,30*W);k=cracks(315,90,.9,.35)
        a=np.ones((n,n,3))*hx('8f897f')*(1+.12*clip(s,-1.6,2.2)+.05*f+.05*mid+.04*b)[...,None];t=ss(s,1.1,2.);a=a+(hx('b9b2a4')-a)*(.5*t)[...,None];a*=(1-.32*ss(-s,1.,2.))[...,None]
        du=ss(mid,.2,1.8);a=a+(hx('b0a690')-a)*(.35*du)[...,None];a*=(1-.42*k)[...,None];save('g_asphalt_old',a,.0014*clip(s,-1.8,1.1)*(1-.5*du)+.0004*b-.003*k,.9-.02*t+.02*b,W,'8b857b')
    def conc(name,W,seed,col,pits,sp,rough,ck=.0,trowel=0,target=None):
        s=aggregate(seed,W,13);p=N(n,.4,seed+1,n*.10,n*.38);mid=N(n,2.4,seed+2,3*W,40*W);b=N(n,1.5,seed+3,20*W);st=N(n,1.8,seed+4,10*W,ax=(1,.25));f=N(n,0,seed+7,n*.25,n*.5)
        a=np.ones((n,n,3))*hx(col)*(1+.03*f+.035*mid+.035*b+.02*st)[...,None];q=ss(p,2.0,2.7)*pits;a*=(1-.5*q)[...,None];g=ss(s,1.7,2.4)*sp;a=a+(hx('6f6b66')-a)*(.6*g)[...,None];g2=ss(-s,1.8,2.5)*sp;a=a+(hx('e4dccc')-a)*(.45*g2)[...,None]
        w=trowel*ss(N(n,2.4,seed+9,1.5*W,12*W),.3,1.6);a*=(1-.10*w)[...,None];k=(cracks(seed+5,40,.8,.9)*ck if ck else 0.);a=a*(1-.45*k)[...,None] if ck else a
        save(name,a,-.0022*q+.0005*b+.00035*f*(1-trowel*.7)+.0002*st-.003*k,rough+.05*b-.08*w,W,target or col)
    @tex
    def g_concrete():conc('g_concrete',6,321,'c4beb4',1.,1.,.86,0)
    @tex
    def g_concrete_smooth():conc('g_concrete_smooth',8,331,'b3aa9b',.35,.25,.62,0,1.)
    @tex
    def g_resin_beige():
        W=4;p=stones(W,.011,341);c=pick(p,['c9b48f','b89c74','d8c8a8','a5865f','cdbda6'],[.34,.24,.2,.12,.1],342);d=p[1];m=ss(d,-.0004,.0018);a=hx('7d6a4c')+(c-hx('7d6a4c'))*(.45+.55*m)[...,None];h=.003*np.sqrt(clip(d/.0045,0,1));save('g_resin_beige',a,h,.72-.1*m,W,'c2ae8c')
    # ---- stones: periodic Voronoi
    def stones(W,size,seed,jit=.82,warp=.022):
        """returns id(i,j), distance to the cell wall [m], centre offset"""
        k=round(W/size);r=np.random.default_rng(seed);P=(r.uniform(-.5,.5,(k,k,2))*jit+.5).astype('f4');x,y=[(q/W*k).astype('f4') for q in grid(W)];wx=N(n,2.4,seed+50,k*.8,k*4).astype('f4')*warp;wy=N(n,2.4,seed+51,k*.8,k*4).astype('f4')*warp;x=x+wx;y=y+wy
        I,J=np.floor(x).astype(int),np.floor(y).astype(int);b=np.full(x.shape,9e9,'f4');BI=np.zeros_like(I);BJ=np.zeros_like(J);BX=np.zeros_like(x);BY=np.zeros_like(y)
        for dj in(-1,0,1):
            for di in(-1,0,1):
                i,j=I+di,J+dj;q=P[j%k,i%k];cx=i+q[...,0]-x;cy=j+q[...,1]-y;d=cx*cx+cy*cy;m=d<b;b=np.where(m,d,b);BI=np.where(m,i,BI);BJ=np.where(m,j,BJ);BX=np.where(m,cx,BX);BY=np.where(m,cy,BY)
        e=np.full(x.shape,9e9,'f4')
        for dj in(-2,-1,0,1,2):
            for di in(-2,-1,0,1,2):
                if di==0 and dj==0:continue
                i,j=BI+di,BJ+dj;q=P[j%k,i%k];cx=i+q[...,0]-x;cy=j+q[...,1]-y;vx,vy=cx-BX,cy-BY;l=np.sqrt(vx*vx+vy*vy)+1e-6;e=np.minimum(e,((cx+BX)*.5*vx+(cy+BY)*.5*vy)/l)
        return (BI%k,BJ%k,k),e*W/k,BX*W/k,BY*W/k
    def pick(p,cols,w,seed,jit=.08):
        (i,j,k),*_=p;r=np.random.default_rng(seed);C=np.array([hx(c) for c in cols])[r.choice(len(cols),(k,k),p=w)]*(1+jit*r.normal(0,1,(k,k)))[...,None];return C[j,i]
    def per(p,seed,f):(i,j,k),*_=p;return f(np.random.default_rng(seed),(k,k))[j,i]
    @tex
    def g_gravel():
        W=3;H=np.full((n,n),-9.);A=np.zeros((n,n,3));E=np.zeros((n,n));x=N(n,.5,350,n*.15)
        for q,(sz,z) in enumerate([(.019,0),(.026,.001),(.023,.0)]):
            p=stones(W,sz,351+q,.9);d=p[1];tx,ty=per(p,q,lambda r,s:r.normal(0,.28,s)),per(p,q+9,lambda r,s:r.normal(0,.28,s));z0=per(p,q+20,lambda r,s:r.uniform(-.008,.008,s));keep=per(p,q+30,lambda r,s:r.random(s)<(1 if q==0 else .45))
            h=np.where(keep&(d>.0008),z+z0+.007*np.sqrt(clip(d/.007,0,1))+tx*p[2]+ty*p[3],-1);c=pick(p,['8f9496','a0a5a5','b0b3b2','7b8185','9c968c'],[.38,.25,.10,.18,.09],360+q,.07);m=h>H;H=np.where(m,h,H);A=np.where(m[...,None],c,A)
        H=np.maximum(H,-.016);o=clip((H-blur(H,.012/(W/n)))/.010,-1,1);A=np.where((H<-.0155)[...,None],hx('4a4a48'),A)*(1+.45*o+.05*x)[...,None];save('g_gravel',A,H,.88+.03*x,W,'8f9496',slope=.75,fl=.25)
    @tex
    def g_pebble():
        W=2.4;p=stones(W,.034,371,.75);d=p[1]-.0016;x=N(n,.8,372,n*.08);m=ss(d,-.0008,.0008);c=pick(p,['8d8478','a59b8b','6f6a64','b9ae9b','94796a','7c8280'],[.28,.22,.16,.14,.1,.1],373,.09);h=.0085*np.sqrt(clip(d/.011,0,1));mo=hx('a29a8b')*(1+.06*x)[...,None]
        a=mo+(c*(1+.05*x)[...,None]-mo)*m[...,None];a*=(1-.28*np.exp(-np.abs(d)/.0022)*(1-m*.4))[...,None];save('g_pebble',a,h+.0003*x,.8-.28*m,W,'938a7d',slope=.8,fl=.3)
    @tex
    def g_crazy():
        W=6;p=stones(W,.36,381,.85);wv=N(n,2.2,384,8*W,60*W)*.004;jw=.015+.005*N(n,2.4,385,3*W,20*W);d=p[1]+wv-jw;x=N(n,1.4,382,8*W);f=N(n,.6,383,n*.1);m=ss(d,-.002,.002);c=pick(p,['3f4a50','4a545a','363f45','55595a'],[.4,.27,.2,.13],386,.06)*(1+.09*x+.05*f)[...,None]
        mo=hx('a89f8e')*(1+.05*x+.05*f)[...,None];a=mo+(c-mo)*m[...,None];lay=np.round(x*2)/2;h=m*(.004+.0012*lay)-.003*(1-m)+.0004*f;save('g_crazy',a,h,.86-.26*m,W,'66696a',fl=.5,flat=.85,slope=.8)
    @tex
    def g_slate_path():
        W=6;p=stones(W,.67,391,.8);wv=N(n,2.2,394,6*W,60*W)*.007;d=p[1]+wv-.013;x=N(n,1.5,392,5*W);f=N(n,.6,393,n*.1);m=ss(d,-.003,.003);c=pick(p,['8e948f','a9a69a','9a9c94','7f8582'],[.36,.26,.22,.16],396,.05)*(1+.06*x+.05*f)[...,None]
        ru=ss(N(n,2.2,397,3*W,40*W),1.,2.2);c=c+(hx('b08a5c')-c)*(.45*ru)[...,None];mo=hx('77705c')*(1+.12*x)[...,None];mo=mo+(hx('5f6b38')-mo)*(.7*ss(N(n,2,398,3*W),0,1.2))[...,None];a=mo+(c-mo)*m[...,None]
        lay=np.round(x*1.6)/1.6;h=m*(.012*np.sqrt(clip(d/.03,0,1))+.0016*lay)+.0006*f+.0008*x;save('g_slate_path',a,h,.9-.2*m,W,'8d8f86',fl=.8,flat=.8,slope=.8)
    def granite(name,seed,col,dark,W=3,rough=.72):
        s=N(n,.2,seed,n*.06,n*.35);t=N(n,.2,seed+1,n*.06,n*.35);b=N(n,1.8,seed+2,4*W);f=N(n,0,seed+3,n*.3,n*.5);a=np.ones((n,n,3))*hx(col)*(1+.05*f+.03*b+.05*clip(t,-2,2))[...,None];q=ss(s,.75,1.4);a=a+(hx(dark)-a)*(.62*q)[...,None];w=ss(t,1.1,1.9);a*=(1+.16*w)[...,None]
        save(name,a,.0003*f+.0002*t+.0003*b,rough+.04*f-.05*q,W,col)
    @tex
    def g_granite():granite('g_granite',401,'aba9a3','6f6e6c')
    @tex
    def g_granite_dark():granite('g_granite_dark',411,'5b5a59','343434')
    @tex
    def g_granite_pink():granite('g_granite_pink',421,'c9b0a6','85625a')            # platform of the sundial: pinkish, dark speckles
    @tex
    def w_brick_gate(): paved('w_brick_gate',bond(.25,.0625),['5d6166','53575c','686b6e','4a4e54'],[.38,.3,.18,.14],.0052,.0035,'b4b4ae','66696c',461,bev=.002,rnd=.002,jit=.05,grain=.05,stain=.05,rough=.82,tilt=.004,step=.0007,chip=.3,wob=.0012,fl=.35)      # 二校门: dark blue-grey, pale pointing (gate00)
    @tex
    def w_brick_xt(): paved('w_brick_xt',bond(.25,.0625),['6c6e74','63656b','777a7e','595c62'],[.38,.3,.18,.14],.0036,.004,'67676a','6d6f74',471,bev=.003,rnd=.003,jit=.04,grain=.05,stain=.025,rough=.88,tilt=.006,step=.0012,chip=.5,wob=.0016,fl=.35)      # 清华学堂 (xt02)
    @tex
    def w_brick_hall(): paved('w_brick_hall',bond(.25,.0625),['946c5e','8a6356','9d7566','7e594e','4e3e3b'],[.36,.28,.2,.12,.04],.0040,.005,'83726a','92705f',481,bev=.003,rnd=.003,jit=.05,grain=.05,stain=.02,rough=.88,tilt=.006,step=.0012,chip=.6,wob=.0018,fl=.35)      # 大礼堂: pinkish brown with scattered dark headers (aud13, aud24)
    @tex
    def g_slab_hall(): paved('g_slab_hall',bond(1.2,.6),['b4ab9f','afa699','b9b0a4','aca296'],[.36,.3,.18,.16],.003,.002,'8f867b','b1a89b',255,bev=.0015,rnd=.002,jit=.012,grain=.04,speck=.16,stain=.03,rough=.42,tilt=.0009,step=.0003,edge=.05,pit=.0002,chip=.2,wob=.0004,spots=.3,fl=.9)
    @tex
    def g_slab_cool(): paved('g_slab_cool',bond(1.2,.6),['a3a6a8','9a9da0','abadae','92969a'],[.36,.3,.18,.16],.004,.003,'777a7c','9ea1a3',266,bev=.0015,rnd=.002,jit=.02,grain=.04,speck=.16,stain=.03,rough=.6,tilt=.0009,step=.0003,edge=.05,pit=.0002,chip=.2,wob=.0004,spots=.3,fl=.9)          # flamed grey granite before 建华楼 (web_sem1, 2, 9)
    # ---- vegetation and earth, drawn stroke by stroke at double size
    def strokes(W,cnt,L,wd,seed,cols,wts,clump=.25,aim=None,layers=5,S=2,tone=(.45,1.12),spread=6.3,bg='2f3318',tip=1.18):
        M=n*S;k=M/W;im=Image.new('RGB',(M,M),tuple(int(c*255) for c in hx(bg)));hi=Image.new('L',(M,M),0);D,E=ImageDraw.Draw(im),ImageDraw.Draw(hi);r=np.random.default_rng(seed);cl=N(256,1.6,seed+1,W*1.5,W*22);C=np.array([hx(c) for c in cols])
        for q in range(layers):
            m=cnt//layers;p=r.uniform(0,M,(m,2));th=(r.uniform(0,6.283,m) if aim is None else r.normal(aim,spread,m));l=r.uniform(L[0],L[1],m)*k;t=tone[0]+(tone[1]-tone[0])*(q/(layers-1))
            cc=cl[(p[:,1]/M*256).astype(int)%256,(p[:,0]/M*256).astype(int)%256];keep=cc>-9 if q<layers-2 else cc>r.normal(-.35,.8,m)
            col=C[r.choice(len(cols),m,p=wts)]*(t*(1+clump*clip(cc,-1.6,1.6)*.45+.10*r.normal(0,1,m)))[:,None];bend=th+r.normal(0,.45,m);ex,ey=np.cos(th)*l/2,np.sin(th)*l/2;fx,fy=ex+np.cos(bend)*l/2,ey+np.sin(bend)*l/2;ww=np.maximum(1,r.uniform(wd[0],wd[1],m)*k)
            c1=(clip(col*.86,0,1)*255).astype(int);c2=(clip(col*tip,0,1)*255).astype(int);z=(40+200*q/(layers-1)+r.integers(-22,22,m)).astype(int)
            for i in np.nonzero(keep)[0]:
                x,y=p[i];w=int(round(ww[i]))
                for ox in((0,) if 60<x<M-60 else (0,-M,M)):
                    for oy in((0,) if 60<y<M-60 else (0,-M,M)):
                        a=(x+ox,y+oy);b=(a[0]+ex[i],a[1]+ey[i]);c=(a[0]+fx[i],a[1]+fy[i]);D.line([a,b],fill=tuple(c1[i]),width=w);D.line([b,c],fill=tuple(c2[i]),width=max(1,w-1));E.line([a,b],fill=int(max(z[i]-14,0)),width=w);E.line([b,c],fill=int(min(z[i]+8,255)),width=max(1,w-1))
        return np.asarray(im.resize((n,n),Image.BOX)).astype(float)/255,np.asarray(hi.resize((n,n),Image.BOX)).astype(float)/255
    @tex
    def g_lawn():
        a,h=strokes(4,520000,(.018,.05),(.0018,.0034),501,['6c8a2c','5a7d22','7d9438','4f7020','93983f'],[.33,.3,.17,.15,.05],clump=.15);save('g_lawn',a,h*.013,.92-.06*h,4,'627f22',slope=.8,fl=.22,flat=.95)
    @tex
    def g_lawn_dark():
        a,h=strokes(4,520000,(.012,.035),(.0016,.003),511,['517120','466622','5f7d2a','3f5c1e','7f8238'],[.36,.28,.18,.14,.04],clump=.12);save('g_lawn_dark',a,h*.010,.92-.06*h,4,'517120',slope=.8,fl=.22,flat=.95)
    @tex
    def g_lawn_dry():
        W=4;e,eh=earth(W,521);a,h=strokes(W,330000,(.02,.055),(.0016,.003),522,['a89a5e','8f8a4a','b9a972','7b8238','6c7a30'],[.32,.24,.18,.15,.11],clump=.5,bg='000000');m=ss(a.sum(-1),.03,.2);cov=ss(N(n,2.2,523,W*2,W*12),-1.6,-.4)
        m=m*(.25+.75*cov);a=e+(a-e)*m[...,None];save('g_lawn_dry',a,eh+h*.011*m,np.full((n,n),.94),W,'86814f',slope=.8,fl=.3,flat=.9)
    def earth(W,seed,col='9a8464',lo='7d684b'):
        f=N(n,2.0,seed,2*W);g=N(n,1.1,seed+1,20*W);k=N(n,0,seed+2,n*.18,n*.45);c=hx(lo)+(hx(col)*1.05-hx(lo))*clip(.55+.25*f+.2*g,0,1.2)[...,None];c=c*(1+.05*k)[...,None];p=stones(W,.028,seed+3,.9);on=per(p,seed+4,lambda r,s:r.random(s)<.07);d=np.where(on,p[1]*per(p,seed+6,lambda r,s:r.uniform(.6,1,s))-.007+.0012*g,-1);m=ss(d,0,.0015);sc=pick(p,['a1937c','87796a','ada089'],[.4,.35,.25],seed+5)
        c=c+(sc-c)*m[...,None];return c,.0014*g+.003*f+.0004*k+m*.004*np.sqrt(clip(d/.008,0,1))
    @tex
    def g_soil():
        a,h=earth(4,531);t,_=strokes(4,2200,(.02,.07),(.0016,.004),536,['5f4a30','b09a70','40331f'],[.5,.3,.2],bg='000000',layers=2,tone=(.9,1.),clump=0);m=ss(t.sum(-1),.05,.3);a=a+(t-a)*m[...,None];save('g_soil',a,h+.002*m,np.full((n,n),.95),4,'93826a',slope=.8,fl=.35)
    @tex
    def g_sand():
        f=N(n,1.8,541,8);k=N(n,0,542,n*.2,n*.5);s=ss(N(n,.3,543,n*.08,n*.3),1.9,2.5);a=np.ones((n,n,3))*hx('c2a176')*(1+.04*f+.05*k-.2*s)[...,None];save('g_sand',a,.002*f+.0003*k,np.full((n,n),.95),4,'c2a176')
    @tex
    def g_litter():
        # earth under pines and groves: brown needles, twigs, dead leaves, a few green sprouts
        W=4;a,h=earth(W,551,'8f7755','6d573b');t,z=strokes(W,120000,(.03,.09),(.0010,.0016),552,['7c6244','8f6f48','5e472e','a08457'],[.36,.28,.2,.16],clump=.6,bg='000000',tone=(.65,1.05));m=ss(t.sum(-1),.05,.3)*.85;a=a+(t-a)*m[...,None];h=h+.004*z*m
        p=stones(W,.075,556,.95);on=per(p,557,lambda r,s:r.random(s)<.24);an=per(p,558,lambda r,s:r.uniform(0,6.28,s));sc=per(p,559,lambda r,s:r.uniform(.6,1.15,s));u=(p[2]*np.cos(an)+p[3]*np.sin(an))/sc;v=(-p[2]*np.sin(an)+p[3]*np.cos(an))/sc
        d=np.where(on,1-(np.abs(u)/.034)**1.6-(np.abs(v)/.017)**2,-1);m=ss(d,0,.12)*(p[1]>.001);c=pick(p,['8a6b45','a88a58','6f5236','b39a62','7f7a3c'],[.33,.25,.2,.12,.1],560,.12)*(1-.18*np.exp(-(v/.0012)**2))[...,None];a=a+(c-a)*m[...,None];h=h+m*(.003+.10*v*per(p,561,lambda r,s:r.normal(0,1,s))+.003*(1-np.exp(-(v/.003)**2)))
        g,gz=strokes(W,3800,(.02,.055),(.002,.004),565,['5f7a2a','74893a'],[.6,.4],bg='000000',layers=2,tone=(.85,1.),clump=0);q=ss(g.sum(-1),.05,.3);a=a+(g-a)*q[...,None];save('g_litter',a,h+.004*q,np.full((n,n),.94),W,'77684f',slope=.8,fl=.35)
    @tex
    def g_turf():
        a,h=strokes(4,560000,(.010,.026),(.0016,.0026),571,['3f7a3c','48863f','35692f','5b9449'],[.4,.28,.22,.10],clump=.05,aim=1.57,spread=.55,tone=(.72,1.05),tip=1.06,bg='2a4226');k=N(n,0,572,n*.25,n*.5);c=ss(k,2.0,2.6);a=a+(hx('232622')-a)*(.5*c)[...,None];save('g_turf',a,h*.007,.8-.05*h,4,'3f7a3c',slope=.7,fl=.2,flat=.97)
    @tex
    def g_turf_light():recol('g_turf','g_turf_light',None,'4f8d47',4)
    # ---- sports floors
    def rubber(name,seed,col,W=5,target=None):
        s=N(n,0,seed,n*.22,n*.5);t=N(n,.6,seed+1,n*.10,n*.35);mid=N(n,2.4,seed+2,3*W,30*W);b=N(n,1.4,seed+3,16*W);a=np.ones((n,n,3))*hx(col)*(1+.09*s+.05*t+.03*mid)[...,None];l=ss(s,1.7,2.5);a=a+(a*.4+.42-a)*(.22*l)[...,None];d=ss(-t,1.5,2.4);a*=(1-.22*d)[...,None]
        w=ss(mid,.6,2.);g=a.mean(-1,keepdims=True);a=a+(g*1.05-a)*(.16*w)[...,None];save(name,a,.0009*s+.0006*t+.0004*b,.86+.03*b-.04*w,W,target or col)
    @tex
    def g_track_red():rubber('g_track_red',601,'8f4c3b')
    @tex
    def g_track_purple():recol('g_track_red','g_track_purple',None,'5358a6',5)
    @tex
    def g_track_blue():recol('g_track_red','g_track_blue',None,'2c4a86',5)
    @tex
    def g_track_slate():recol('g_track_red','g_track_slate',None,'5f7391',5)
    @tex
    def g_court_blue():
        W=5;s=N(n,0,611,n*.25,n*.5);mid=N(n,2.6,612,2*W,30*W);b=N(n,1.6,613,10*W);st=N(n,1.6,614,20*W,ax=(1,.12));sc=ss(st,1.4,2.6);a=np.ones((n,n,3))*hx('2f4f96')*(1+.035*s+.04*mid+.03*b)[...,None];a=a+(hx('7d86a0')-a)*(.10*sc+.05*ss(mid,.6,2))[...,None];
        save('g_court_blue',a,.00035*s+.0003*b,.66+.05*b+.05*sc,W,'2f4f96')
    for nm,c in dict(g_court_green='3f7d5a',g_court_light='6fa9d3',g_court_red='b8513f',g_court_grey='7f8792').items():G[nm]=(lambda nm=nm,c=c:recol('g_court_blue',nm,None,c,5))
    # ---- tactile paving: 0.30 m tiles
    def tactile(name,rel,seed):paved(name,bond(.3,.3,0),['b79a52','ae9049','c0a45e','a78a4c'],[.4,.28,.2,.12],.004,.004,'6b5f48','ab9560',seed,bev=.003,rnd=.003,jit=.045,grain=.05,stain=.08,rough=.85,tilt=.004,edge=.12,chip=.5,spots=1.5,fl=.25,relief=rel)
    @tex
    def g_tactile():
        def rel(x,y,f):  # four bars per tile, running along v
            u=(x%.3)/.075;c=np.abs(u-np.floor(u)-.5)*.075;v=y%.3;L=np.maximum(np.abs(v-.15)-.125,0);return .0045*(1-ss(np.hypot(np.maximum(c-.006,0),L),.004,.012))
        tactile('g_tactile',rel,701)
    @tex
    def g_tactile_dot():
        def rel(x,y,f):u=(x%.06)-.03;v=(y%.06)-.03;return .0045*(1-ss(np.hypot(u,v),.010,.0165))
        tactile('g_tactile_dot',rel,711)
    # ---- road paint, worn down to the asphalt
    def paint(name,seed,col,wear):
        W=3;s=aggregate(seed,W,11);f=N(n,0,seed+1,n*.2,n*.45);p=N(n,1.5,seed+2,10*W);mid=N(n,2.,seed+3,2*W,20*W);t=ss(.75*p+.45*s+.45*mid,wear,wear+.5);a=np.ones((n,n,3))*hx(col)*(1+.03*f+.05*p+.05*mid)[...,None];r=np.ones((n,n,3))*hx('62615f')*(1+.12*s)[...,None]
        a=a+(r-a)*t[...,None];save(name,a,.0002*s+.0012*(1-t),.62+.2*t+.03*f,W,None,fl=.4,flat=.8)
    @tex
    def g_paint_white():paint('g_paint_white',801,'c9c5b8',1.15)
    @tex
    def g_paint_yellow():paint('g_paint_yellow',811,'c78e3a',1.2)
    @tex
    def g_paint_lattice():paint('g_paint_lattice',821,'a8875a',.55)          # box junction before 二校门: worn, half faded into the asphalt (gate00)
    return G
def _run(k):
    import time
    t=time.time();_gen()[k]();return k,round(time.time()-t,1)
if __name__=='__main__' and not bpy:
    import concurrent.futures as cf
    G=_gen();want=[a for a in sys.argv[1:]] or list(G);miss=[k for k in G_SIZE if k not in G]
    if miss:print('NO GENERATOR',miss)
    dep=[k for k in want if k in('g_turf_light','g_track_purple','g_track_blue','g_track_slate','g_court_green','g_court_light','g_court_red','g_court_grey')]
    with cf.ProcessPoolExecutor(3) as ex:
        for r in ex.map(_run,[k for k in want if k not in dep]):print(r,flush=True)
    for k in dep:G[k]()
