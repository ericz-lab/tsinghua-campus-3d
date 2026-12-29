"""科学馆 Science Building (1919). Written in "photo units" (sci12.jpg at 40 px per unit) and scaled by S to metres:
three photos solved together (sci01, sci05, sci09) give a front 64.8 units long with 1.3 units of eaves; the satellite roof is 61.4 m long, so S=.91."""
import random
from kit import *
PLACE=(-43.6,-97.4,94)
S=.91
L,D,P=32.4,10.85,1.30              # half length, half depth of the walls, projection of the entrance pavilion
PW=4.15;YF=-D-P;OV=1.2             # pavilion half width, its front plane, eaves
SOF=13.62;ZR=13.95;TAN=.586        # soffit, tile edge, roof pitch
PLAIN.update(eave_paint=((.36,.32,.215),.62,0),eave_brk=((.215,.195,.13),.7,0),eave_dark=((.050,.042,.033),.8,0),sash=((.020,.026,.026),.42,0),sash_in=((.33,.34,.33),.5,0),
  blind=((.15,.158,.155),.10,0),door_green=((.010,.040,.042),.30,0),door_deep=((.006,.022,.024),.4,0),sign_pat=((.13,.20,.165),.55,0),sign_gold=((.42,.29,.10),.42,.45),sign_brown=((.050,.032,.028),.45,.1),
  letter=((.62,.50,.30),.32,.7),shield_red=((.23,.045,.028),.5,0),plaque=((.24,.022,.022),.4,0),lamp_glass=((.52,.50,.44),.28,0),roundel=((.66,.65,.60),.6,0),cement=((.36,.34,.30),.85,0),
  tile_och=((.42,.25,.055),.4,0),tile_blk=((.020,.018,.016),.35,0),vest_wall=((.42,.36,.25),.8,0),vest_ceil=((.60,.60,.56),.7,0),brass=((.45,.30,.12),.3,.8),dorm=((.40,.37,.29),.7,0),floor_dk=((.16,.13,.11),.5,0),sign_or=((.62,.12,.02),.5,0))
BR='orangebrick';R=random.Random(7)
FD='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/';XK=FD+'13b8ce423f920875b28b551f9406bf1014e0a656.asset/AssetData/Xingkai.ttc';BK=FD+'5f4c23e4a0c7b70597730d79e252955e973ead7d.asset/AssetData/BiauKai.ttc';KAI=FD+'88d6cc32a907955efa1d014207889413890573be.asset/AssetData/Kaiti.ttc';BV='/System/Library/Fonts/Supplemental/Baskerville.ttc'
# ---------- single bricks cut out of the brick texture (8 x 30 per tile) ----------
def cell(n=30): r,c=R.randrange(n),R.randrange(8);u=(c-.5*(r%2))/8;v=1-(r+1)/n;return u,u+.125,v,v+1/n
def brk(b,a,B_,c,d,m=BR,half=False):
    """one brick: a->b across its height, b->c along its length"""
    u0,u1,v0,v1=cell(30 if m==BR else 32)
    if half:u1=u0+.066
    b.face([a,B_,c,d],m,[(u0,v0),(u0,v1),(u1,v1),(u1,v0)])
def soldier(b,x0,x1,z0,z1,y,w=.074,split=True,m=BR):
    n=max(1,round((x1-x0)/w));h=z1-z0
    for i in range(n):
        p,q=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;k=[z0,z1] if not split else ([z0,z0+h/3,z1] if i%2 else [z0,z1-h/3,z1])
        for e,f in zip(k,k[1:]):brk(b,(p,y,e),(q,y,e),(q,y,f),(p,y,f),m,half=f-e<h*.4 and split)
def voussoirs(b,cx,zc,r0,r1,y,n=66,a0=0,a1=180):
    for i in range(n):
        s,t=[math.radians(a0+(a1-a0)*k/n) for k in(i,i+1)];h=r1-r0;k=[r0,r0+h/3,r1] if i%2 else [r0,r1-h/3,r1]
        f=lambda r,a:(cx+r*math.cos(a),y,zc+r*math.sin(a))
        for e,g in zip(k,k[1:]):brk(b,f(e,t),f(e,s),f(g,s),f(g,t),half=g-e<h*.4)
def rq(b,x0,x1,z0,z1,y,m=BR): 
    if x1-x0>1e-4 and z1-z0>1e-4:b.face([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m)
# ---------- windows ----------
def win(b,x0,x1,z0,z1,y,cols=4,rows=4,rev=.27,fw=.055,bar=.024):
    """steel sash y..y+.07 behind a brick reveal, pale inner casing behind the glass line"""
    for q in([(x0,y,z0),(x1,y,z0),(x1,y+rev,z0),(x0,y+rev,z0)],[(x1,y,z0),(x1,y,z1),(x1,y+rev,z1),(x1,y+rev,z0)],[(x1,y,z1),(x0,y,z1),(x0,y+rev,z1),(x1,y+rev,z1)],[(x0,y,z1),(x0,y,z0),(x0,y+rev,z0),(x0,y+rev,z1)]):b.face(q,BR)
    soldier(b,x0,x1,z0-.13,z0,y-.012,.13,False);b.face([(x0,y-.012,z0),(x1,y-.012,z0),(x1,y+.02,z0+.002),(x0,y+.02,z0+.002)],BR);b.box(x0,x1,y-.0118,y,z0-.13,z0,BR,'sn')
    f=y+rev-.075;m='sash'
    b.box(x0,x0+fw,f,f+.075,z0,z1,m,'nbtw');b.box(x1-fw,x1,f,f+.075,z0,z1,m,'nbte');b.box(x0+fw,x1-fw,f,f+.075,z0,z0+fw*1.2,m,'nbew');b.box(x0+fw,x1-fw,f,f+.075,z1-fw*1.3,z1,m,'ntew')
    a0,a1,c0,c1=x0+fw,x1-fw,z0+fw*1.2,z1-fw*1.3;zm=c0+(c1-c0)*rows//2/rows if False else c0+(c1-c0)*.5
    for i in range(1,cols):
        x=a0+(a1-a0)*i/cols;b.box(x-bar/2,x+bar/2,f+.02,f+.06,c0,c1,m,'nbt')
    for j in range(1,rows):
        z=c0+(c1-c0)*j/rows;t=.052 if j*2==rows else bar;o=0 if j*2==rows else .012;b.box(a0,a1,f+o,f+.06,z-t/2,z+t/2,m,'new')
    g=f+.058;h=c1-(c1-c0)*R.choice([0,0,0,.09,.09,.26,.5]);G=lambda p,q,r,s,mm:b.face([(p,g,r),(q,g,r),(q,g,s),(p,g,s)],mm)
    k=.05;G(a0,a0+k,c0,c1,'sash_in');G(a1-k,a1,c0,c1,'sash_in');G(a0+k,a1-k,c1-k,c1,'sash_in')
    h=min(h,c1-k)
    if h<c1-k:G(a0+k,a1-k,h,c1-k,'blind')
    G(a0+k,a1-k,c0,h,'glass')
WW=1.2;T=lambda c:[c-1.8,c,c+1.8]
FLOORS=[(1.65,4.0),(5.75,8.2),(10.3,12.75)]
def facade(b,x0,x1,groups,y=0,skip=lambda f,x:False,door=None,ends=(0,0)):
    """brick front y=const facing -y; groups: lists of window axes. Returns openings"""
    ops=[]
    def strip(z0,z1,xs):
        e=x0
        for x in sorted(xs):rq(b,e,x-WW/2,z0,z1,y);e=x+WW/2
        rq(b,e,x1,z0,z1,y)
    zz=1.45
    for f,(s,h) in enumerate(FLOORS):
        xs=[x for g in groups for x in g if not skip(f,x)]
        z=max(zz,s-.13)
        rq(b,x0,x1,zz,z,y);strip(z,s,xs);strip(s,h,xs)
        for x in xs:win(b,x-WW/2,x+WW/2,s,h,y);ops.append((x-WW/2,x+WW/2,s,h))
        if f<2:
            t=h+.36;e=x0
            for g in groups:
                g=[x for x in g if not skip(f,x)]
                if not g:continue
                l,r=max(x0,g[0]-WW/2-.15),min(x1,g[-1]+WW/2+.15);rq(b,e,l,h,t,y);soldier(b,l,r,h,t,y);e=r
            rq(b,e,x1,h,t,y);zz=t
            if f==0: # string course: soldiers standing 4 cm proud over a shadow line
                rq(b,x0,x1,t,4.70,y);p=.045;a,c=x0-p*ends[0],x1+p*ends[1];soldier(b,a,c,4.70,5.06,y-p);b.face([(a,y,4.7),(c,y,4.7),(c,y-p,4.7),(a,y-p,4.7)],BR);b.face([(a,y-p,5.06),(c,y-p,5.06),(c,y,5.085),(a,y,5.085)],BR);zz=5.06
        else:soldier(b,x0,x1,h,h+.36,y)
    return ops
def frieze(b,x0,x1,brs,y=0):
    """diagonal brick between the brackets with a glazed diamond in every bay"""
    z0,z1=13.11,SOF;k=2;X=[x0]+[x for x in brs if x0+.05<x<x1-.05]+[x1]
    for i,(p,q) in enumerate(zip(X,X[1:])):
        c=(p+q)/2;zc=(z0+z1)/2-.02
        for u,v,s in((p,c,1),(c,q,-1)):
            pts=[(u,y,z0),(v,y,z0),(v,y,z1),(u,y,z1)];b.face(pts,BR,[((x*.7071+s*z*.7071)/k+.13*i,(-s*x*.7071+z*.7071)/k+.21*i) for x,_,z in pts])
        r=.13;d=[(c,zc-r),(c+r,zc),(c,zc+r),(c-r,zc)];b.xz(d,y-.02,y+.02,['tile_och','tile_blk','tile_blk'][i%3])
def bracket(b,x,y=0,ln=1.06,w=.2,z=SOF,pl=.13):
    """double scroll lookout; projects to -y"""
    pr=[(0,-.50),(.10,-.47),(.18,-.38),(.27,-.315),(.38,-.29),(.40,-.33),(.45,-.355),(.50,-.33),(.51,-.27),(.55,-.20),(.64,-.155),(.80,-.14),(.86,-.17),(.915,-.185),(.965,-.155),(.975,-.10),(ln-.06,-.05),(0,-.05)]
    m='eave_brk'
    for s in(-1,1):
        q=[(x+s*w/2,y-o,z+h) for o,h in pr];b.fill(q if s<0 else q[::-1],m)
    for (o0,h0),(o1,h1) in zip(pr[:-2],pr[1:-1]):b.face([(x+w/2,y-o0,z+h0),(x+w/2,y-o1,z+h1),(x-w/2,y-o1,z+h1),(x-w/2,y-o0,z+h0)],m)
    for o,h,r in((.455,-.322,.040),(.92,-.155,.036)): # the rolls of the two scrolls, a little wider than the bracket
        b.push(Matrix.Translation((x-w/2-.018,y-o,z+h))@Matrix.Rotation(math.pi/2,4,'Y'));b.lathe([(0,0),(r,0),(r,w+.036),(0,w+.036)],m,10);b.pop()
    b.box(x-w/2-.012,x+w/2+.012,y-pl,y,z-.55,z-.49,m);b.box(x-w/2-.03,x+w/2+.03,y-ln,y,z-.05,z,m,'tn')
def soffit(b,x0,x1,brs,y=0,ov=OV-.12):
    m='eave_dark';z=SOF;X=[x0]+[x for x in brs if x0+.05<x<x1-.05]+[x1]
    dn=lambda pts:b.face(pts,m) # callers give clockwise from above = facing down
    for p,q in zip(X,X[1:]):
        a,c,e,f=p+.16,q-.16,y-ov+.14,y-.12
        if c-a<.2:dn([(p,y,z),(q,y,z),(q,y-ov,z),(p,y-ov,z)][::1]);continue
        O=[(p,y,z),(q,y,z),(q,y-ov,z),(p,y-ov,z)];I=[(a,f,z),(c,f,z),(c,e,z),(a,e,z)];k=.05;J=[(a+k,f-k,z+.05),(c-k,f-k,z+.05),(c-k,e+k,z+.05),(a+k,e+k,z+.05)]
        for i in range(4):j=(i+1)%4;dn([O[i],O[j],I[j],I[i]]);dn([I[i],I[j],J[j],J[i]])
        dn(J)
# ---------- roof ----------
RT='tile_brown'
def slope(b,x0,x1,run,z0,tan,hipl,hipr,y=0,m=RT,cl=.36,lift=.042):
    """tiled slope: eave along x at y, rising to +y; hip ends cut at 45 degrees. Real tile courses"""
    ls=math.hypot(1,tan);n=round(run*ls/cl);dy=run/n;kc=1/9
    for i in range(n):
        o0,o1=dy*i,dy*(i+1);l0,l1=x0+hipl*o0,x0+hipl*o1;r0,r1=x1-hipr*o0,x1-hipr*o1;zf=z0+o0*tan+lift;zb=z0+o1*tan+.002
        uv=lambda x,v:(x/2.2,(v)*kc);b.face([(l0,y+o0,zf),(r0,y+o0,zf),(r1,y+o1,zb),(l1,y+o1,zb)],m,[uv(l0,i),uv(r0,i),uv(r1,i+.97),uv(l1,i+.97)])
        b.face([(l0,y+o0,zf-lift),(r0,y+o0,zf-lift),(r0,y+o0,zf),(l0,y+o0,zf)],m,[uv(l0,i),uv(r0,i),uv(r0,i+.05),uv(l0,i+.05)])
def tilelip(b,x0,x1,y,z,m=RT,p=.24,tan=TAN):
    """wavy ends of the pantiles at the eave"""
    n=round((x1-x0)/p);sg=6;f=lambda x:.034*math.cos(2*math.pi*(x-x0)/p*n*p/(x1-x0));X=[x0+(x1-x0)*i/(n*sg) for i in range(n*sg+1)];o=.05;L2=.34
    for a,c in zip(X,X[1:]):
        za,zc=z+f(a),z+f(c);b.face([(a,y-o,za-.055),(c,y-o,zc-.055),(c,y-o,zc),(a,y-o,za)],m);b.face([(a,y-o,za),(c,y-o,zc),(c,y+L2,z+.028+L2*tan+.012),(a,y+L2,z+.028+L2*tan+.012)],m,[(a/2.2,.01),(c/2.2,.01),(c/2.2,.1),(a/2.2,.1)])
        b.face([(c,y-o,zc-.055),(a,y-o,za-.055),(a,y+.12,z-.055),(c,y+.12,z-.055)],m)
def ridgeline(b,p,q,r=.13,step=.42,m=RT,posts=True):
    p,q=V(p),V(q);d=q-p;n=max(1,round(d.length/step));u=d.normalized();sd=u.cross(V((0,0,1))).normalized();up=sd.cross(u);A=[-.45]+[math.pi*k/6 for k in range(7)]+[math.pi+.45]
    for i in range(n):
        a,c=p+d*i/n,p+d*(i+1)/n;f=lambda o,rr,t:o+sd*math.cos(t)*rr+up*(math.sin(t)*rr-.075)
        for s,t in zip(A,A[1:]):
            b.face([f(a,r*1.12,s),f(c,r*.94,s),f(c,r*.94,t),f(a,r*1.12,t)][::1],m);b.face([f(a,r*.9,s),f(a,r*1.12,s),f(a,r*1.12,t),f(a,r*.9,t)],m)
        if posts and i%3==1:e=(a+c)/2+up*(r*.9);b.box(e.x-.012,e.x+.012,e.y-.012,e.y+.012,e.z-.05,e.z+.16,'iron','b')
    e=[p+sd*math.cos(t)*r*1.12+up*(math.sin(t)*r*1.12-.075) for t in A];b.fill(e,m);b.fill([q-p+v for v in e][::-1],m)
    if posts:b.tube(p+up*(r*.9+.15),q+up*(r*.9+.15),.009,'iron',4)
def dormer(b,x0,x1,yf,run0,nwin,roofz,tan2=.245):
    """long shed dormer on a slope that rises to +y; roofz(y) gives the main roof"""
    m='dorm';zb=roofz(yf);zt=18.02-16.75+zb;ye=yf
    while roofz(ye)<zt+(ye-yf)*tan2:ye+=.02
    for x,s in((x0,-1),(x1,1)):
        q=[(x,yf,zb-.05),(x,ye,roofz(ye)-.05),(x,yf,zt)];b.fill(q if s>0 else q[::-1],m)
    w=(x1-x0-.2-.16*(nwin-1))/nwin;sl=zb+.20;hd=zb+1.05
    rq(b,x0,x1,zb-.05,sl,yf,m);rq(b,x0,x1,hd,zt,yf,m);e=x0
    for i in range(nwin):
        a=x0+.1+(w+.16)*i;rq(b,e,a,sl,hd,yf,m);e=a+w;b.box(a-.02,a+w+.02,yf-.05,yf,sl-.06,sl,m,'n')
        o=rect(a,a+w,sl,hd)
        for q in range(4):
            s,t=o[q],o[(q+1)%4];b.face([(s[0],yf,s[1]),(t[0],yf,t[1]),(t[0],yf+.1,t[1]),(s[0],yf+.1,s[1])],m)
        window(b,o,yf+.05,'sash',1,1,.05,.03,.05)
        for t in(.27,.73):b.box(a+w*t-.03,a+w*t+.03,yf+.045,yf+.095,sl+.05,hd-.05,'sash','nbt')
    rq(b,e,x1,sl,hd,yf,m)
    # roof slab with painted verge
    o=.42;v=.32;X0,X1=x0-v,x1+v;y0=yf-o;z0=zt-o*tan2;th=.24;Y1=yf
    while roofz(Y1)<zt+(Y1-yf)*tan2+th:Y1+=.02
    f=lambda y,k=0:zt+(y-yf)*tan2+k
    slope(b,X0,X1,Y1-y0,f(y0,th),tan2,0,0,y0);tilelip(b,X0,X1,y0,f(y0,th),tan=tan2)
    b.face([(X0,y0,f(y0)),(X1,y0,f(y0)),(X1,y0,f(y0,th)),(X0,y0,f(y0,th))],'eave_paint');b.box(X0-.03,X1+.03,y0-.05,y0,f(y0)+.11,f(y0)+.2,'eave_paint','n')
    b.face([(X0,Y1,f(Y1)),(X1,Y1,f(Y1)),(X1,y0,f(y0)),(X0,y0,f(y0))],'eave_dark')
    for x,s in((X0,-1),(X1,1)):
        q=[(x,y0,f(y0)),(x,Y1,f(Y1)),(x,Y1,f(Y1,th+.03)),(x,y0,f(y0,th+.03))];b.face(q if s>0 else q[::-1],'eave_paint')
        x2=x+s*.05;q=[(x2,y0,f(y0,.12)),(x2,Y1,f(Y1,.12)),(x2,Y1,f(Y1,th+.03)),(x2,y0,f(y0,th+.03))];b.face(q if s>0 else q[::-1],'eave_paint');w0,w1=min(x,x2),max(x,x2)
        b.face([(w0,y0,f(y0,th+.03)),(w1,y0,f(y0,th+.03)),(w1,Y1,f(Y1,th+.03)),(w0,Y1,f(Y1,th+.03))],'eave_paint');b.face([(w0,Y1,f(Y1,.12)),(w1,Y1,f(Y1,.12)),(w1,y0,f(y0,.12)),(w0,y0,f(y0,.12))],'eave_paint');b.face([(w0,y0,f(y0,.12)),(w1,y0,f(y0,.12)),(w1,y0,f(y0,th+.03)),(w0,y0,f(y0,th+.03))],'eave_paint')
# ---------- lettering ----------
_txt={}
def text(b,s,font,size,x,z,y,m,ex=.02,space=1,width=None,height=None,res=2):
    """raised lettering facing -y, centred on (x,z)"""
    cu=bpy.data.curves.new('t','FONT');cu.body=s
    if font not in _txt:_txt[font]=bpy.data.fonts.load(font)
    cu.font=_txt[font];cu.size=size;cu.extrude=ex;cu.resolution_u=res;cu.space_character=space;o=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(o);bpy.context.view_layer.update()
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();P=[v.co.copy() for v in me.vertices]
    if P:
        x0,x1=min(p.x for p in P),max(p.x for p in P);y0,y1=min(p.y for p in P),max(p.y for p in P);sx=width/(x1-x0) if width else 1;sy=height/(y1-y0) if height else (sx if width else 1)
        q=lambda p:(x+(p.x-(x0+x1)/2)*sx,y-p.z,z+(p.y-(y0+y1)/2)*sy)
        for f in me.polygons:
            if f.normal.z>-.9:b.face([q(P[i]) for i in f.vertices],m)
    bpy.data.objects.remove(o)
def yzx(b,poly,x0,x1,m):
    """profile in (y,z) extruded along x; poly counter-clockwise seen from +x"""
    b.fill([(x1,y,z) for y,z in poly],m);b.fill([(x0,y,z) for y,z in poly][::-1],m)
    L_=0
    for i in range(len(poly)): # one block of stone: texture stretched so that no joint falls on it
        p,q=poly[i],poly[(i+1)%len(poly)];d=math.hypot(p[0]-q[0],p[1]-q[1]);w=(x1-x0)*.15;u=lambda k:(.33/2+k*.125-.16)
        b.face([(x1,*p),(x0,*p),(x0,*q),(x1,*q)],m,[(u(L_),w+.002),(u(L_),.002),(u(L_+d),.002),(u(L_+d),w+.002)]);L_+=d
# ---------- lantern ----------
def lantern(b,x,y0,z0):
    """black iron wall lantern; y0 wall face, z0 axis of the arm; hexagonal body stands on the arm .52 off the wall"""
    m='iron';out=.52
    oct=[(x+.095*a,z0-.02+.21*c) for a,c in((-.6,-1),(.6,-1),(1,-.72),(1,.72),(.6,1),(-.6,1),(-1,.72),(-1,-.72))]
    b.xz(oct,y0-.05,y0+.0,m);b.xz([(x+(p-x)*.72,z0-.02+(q-z0+.02)*.84) for p,q in oct],y0-.075,y0-.05,m)
    for i in range(8):
        p,q=oct[i],oct[(i+1)%8]
        for t in(.25,.75):b.ball(.016,p[0]+(q[0]-p[0])*t,y0-.05,p[1]+(q[1]-p[1])*t,m,6)
    b.box(x-.035,x+.035,y0-out-.03,y0-.05,z0+.10,z0+.155,m);b.box(x-.05,x+.05,y0-out-.05,y0-.05,z0+.15,z0+.17,m);b.box(x-.06,x+.06,y0-out-.06,y0-out+.06,z0+.09,z0+.18,m);b.ball(.04,x,y0-out,z0+.085,m,8)
    # S scroll under the arm with two rosettes
    pts=[(y0-.06,z0-.14),(y0-.13,z0-.12),(y0-.20,z0-.05),(y0-.27,z0+.01),(y0-.33,z0+.02),(y0-.38,z0+.05),(y0-.44,z0+.085)]
    for p,q in zip(pts,pts[1:]):b.tube((x,*p),(x,*q),.024,m,6)
    for yy,zz,r in((y0-.12,z0+.03,.062),(y0-.36,z0+.05,.036)):
        for k in(-1,1):b.push(Matrix.Translation((x,yy,zz))@Matrix.Rotation(k*math.pi/2,4,'Y'));b.lathe([(r,0),(r,.022),(r*.75,.03),(r*.6,.02),(r*.3,.034),(0,.038)],m,12);b.pop()
    cx,cy=x,y0-out;z=z0+.18
    b.lathe([(.055,z),(.04,z+.04),(.036,z+.07),(.075,z+.085),(.08,z+.105),(.055,z+.125),(.03,z+.14),(.035,z+.16),(.11,z+.2),(.0,z+.2)],m,12,cx,cy)
    zb=z+.255;zt=zb+.46;rb,rt=.205,.275
    H=lambda r,k:(cx+r*math.cos(math.radians(60*k+30)),cy+r*math.sin(math.radians(60*k+30)))
    def ring(pr):
        for (r0,h0),(r1,h1) in zip(pr,pr[1:]):
            for k in range(6):b.face([(*H(r0,k),h0),(*H(r0,k+1),h0),(*H(r1,k+1),h1),(*H(r1,k),h1)],m)
    ring([(.0,zb-.05),(rb+.0,zb-.05),(rb+.035,zb-.035),(rb+.035,zb-.02),(rb+.015,zb-.015),(rb+.015,zb+.03),(rb+.035,zb+.035),(rb+.035,zb+.05),(rb,zb+.055),(0,zb+.056)])
    ring([(rt-.03,zt-.03),(rt+.0,zt-.02),(rt+.01,zt+.02),(rt+.045,zt+.03),(rt+.045,zt+.06),(rt+.01,zt+.075),(rt-.05,zt+.085)])
    for k in range(6):
        (ax,ay),(ex,ey)=H(rb+.015,k),H(rb+.015,k+1)
        for i in range(1,9):t=i/9;b.tube((ax+(ex-ax)*t,ay+(ey-ay)*t,zb-.015),(ax+(ex-ax)*t,ay+(ey-ay)*t,zb+.03),.008,m,4)
        p,q=H(rb,k),H(rt,k);b.tube((*p,zb+.05),(*q,zt-.02),.021,m,6);mid=[p[i]+(q[i]-p[i])*.72 for i in(0,1)];b.ball(.032,*mid,zb+.05+(zt-zb-.07)*.72,m,6)
        # cup scrolls below, pendant tips, horns on the crown
        s,t,u=H(rb+.02,k),H(.14,k),H(.05,k);b.tube((*s,zb-.05),(*t,zb-.085),.013,m,5);b.tube((*t,zb-.085),(*u,z+.19),.013,m,5);b.tube((*s,zb-.03),(*H(rb+.03,k),zb-.10),.014,m,5,.002)
        h0,h1,h2=H(rt+.04,k),H(rt+.085,k),H(rt+.10,k);b.tube((*h0,zt+.04),(*h1,zt+.10),.024,m,6,.018);b.tube((*h1,zt+.10),(*h2,zt+.175),.018,m,6,.002)
        # frosted pane with arched head in iron
        A,Bq,C_,Dq=H(rb-.006,k),H(rb-.006,k+1),H(rt-.006,k+1),H(rt-.006,k);g0,g1=zb+.05,zt-.02
        def g(s,t,o=0):
            l=[A[i]+(Dq[i]-A[i])*t for i in(0,1)];r=[Bq[i]+(C_[i]-Bq[i])*t for i in(0,1)];e=[l[i]+(r[i]-l[i])*s for i in(0,1)];c=math.radians(60*k+60);return (e[0]+o*math.cos(c),e[1]+o*math.sin(c),g0+(g1-g0)*t)
        b.face([g(0,0),g(1,0),g(1,1),g(0,1)],'lamp_glass')
        ar=[(.5+.42*math.cos(math.pi*i/8),.74+.18*math.sin(math.pi*i/8)) for i in range(9)]
        for i in range(8):
            (s0,t0),(s1,t1)=ar[i],ar[i+1];b.face([g(s0,t0,.012),g(s0,1,.012),g(s1,1,.012),g(s1,t1,.012)],m);b.tube((*g(s0,t0,.008)[:2],g(s0,t0)[2]),(*g(s1,t1,.008)[:2],g(s1,t1)[2]),.011,m,5)
        for s0,s1 in((0,.08),(.92,1)):b.face([g(s0,.74,.012),g(s1,.74,.012),g(s1,1,.012),g(s0,1,.012)],m)
    zz=zt+.08;b.lathe([(.235,zz-.02),(.232,zz+.02),(.212,zz+.07),(.17,zz+.115),(.11,zz+.145),(.06,zz+.155),(.05,zz+.17),(.095,zz+.185),(.105,zz+.2),(.085,zz+.215),(.045,zz+.22),(.04,zz+.25),(.07,zz+.262),(.075,zz+.275),(.05,zz+.29),(.024,zz+.297),(.026,zz+.31),(.040,zz+.33),(.042,zz+.355),(.028,zz+.385),(0,zz+.405)],m,18,cx,cy)
    for r,h in((.223,.045),(.195,.09),(.145,.13)):
        for i in range(12):t=2*math.pi*(i+.5*(h==.09))/12;b.ball(.026,cx+r*.985*math.cos(t),cy+r*.985*math.sin(t),zz+h-.012,m,6)
def plaque(b,x,z0,z1,y,s,size,w=.29):
    """red board with a gilt edge, cusped top and pointed foot"""
    h=w/2;o=[(-h,z0+.10),(-h*.75,z0+.055),(-h*.35,z0+.05),(0,z0),(h*.35,z0+.05),(h*.75,z0+.055),(h,z0+.10),(h,z1-.02),(h*.93,z1),(h*.7,z1-.035),(h*.42,z1-.05),(h*.2,z1-.04),(0,z1-.02),(-h*.2,z1-.04),(-h*.42,z1-.05),(-h*.7,z1-.035),(-h*.93,z1),(-h,z1-.02)]
    b.xz([(x+a,c) for a,c in o],y-.045,y,'sign_gold');zc=(z0+z1)/2;b.xz([(x+a*.84,zc+(c-zc)*.965) for a,c in o],y-.055,y-.045,'plaque')
    n=len(s);a,c=z1-.13,z0+.16
    for i,ch in enumerate(s):text(b,ch,XK,size,x,a+(c-a)*(i+.5)/n,y-.055,'letter',.012,res=1)
# ---------- entrance ----------
AW,AS=1.875,6.72;LAND=1.45
def leaf(b,w,h,glass0,cols,rows,m='door_green',bar=True,side=1):
    """door leaf in x 0..w, z 0..h, front at y=0, .055 thick"""
    t=.055;st=.13;k=lambda *a:b.box(*a,m)
    b.box(0,st,0,t,0,h,m);b.box(w-st,w,0,t,0,h,m);b.box(st,w-st,0,t,0,.24,m);b.box(st,w-st,0,t,h-.14,h,m);b.box(st,w-st,0,t,glass0-.2,glass0,m)
    b.box(st,w-st,.018,t-.018,.24,glass0-.2,m,'bt');b.box(st+.09,w-st-.09,.006,.018,.33,glass0-.29,m,'n');b.box(st+.09,w-st-.09,t-.018,t-.006,.33,glass0-.29,m,'s')
    for y,s in((.004,'n'),(t-.018,'s')): # bolection round the panel and glass
        for z0,z1 in((.24,glass0-.2),(glass0,h-.14)):
            b.box(st,st+.03,y,y+.014,z0,z1,m);b.box(w-st-.03,w-st,y,y+.014,z0,z1,m);b.box(st+.03,w-st-.03,y,y+.014,z0,z0+.03,m);b.box(st+.03,w-st-.03,y,y+.014,z1-.03,z1,m)
    g0,g1=glass0,h-.14;b.box(st,w-st,t/2-.004,t/2+.004,g0,g1,'glass','btew')
    for i in range(1,cols):x=st+(w-2*st)*i/cols;b.box(x-.014,x+.014,.008,t-.008,g0,g1,m,'bt')
    for j in range(1,rows):z=g0+(g1-g0)*j/rows;b.box(st,w-st,.008,t-.008,z-.014,z+.014,m,'ew')
    if bar:
        for y in(-.05,t+.05):
            b.tube((.05,y,1.2),(w-.05,y,1.2),.017,'brass',8)
            for x in(.07,w-.07):b.tube((x,t/2,1.2),(x,y,1.2),.012,'brass',6)
def entrance(b):
    g='door_green';yb=YF+.52;fr=yb-.0          # face of the screen inside the arch
    # outer casing following the opening
    out=arch(-AW,AW,LAND,AS,28);inn=[(x*.968,(LAND if z<=LAND+1e-6 else (z if z<=AS else AS+(z-AS)*.968))) for x,z in out]
    for i in range(1,len(out)):
        p,q=out[i],out[(i+1)%len(out)];r,s=inn[i],inn[(i+1)%len(inn)]
        if i==len(out)-1 and False:continue
        b.face([(p[0],fr-.05,p[1]),(q[0],fr-.05,q[1]),(s[0],fr-.05,s[1]),(r[0],fr-.05,r[1])],g);b.face([(r[0],fr-.05,r[1]),(s[0],fr-.05,s[1]),(s[0],fr+.12,s[1]),(r[0],fr+.12,r[1])],g)
    w=AW*.968
    # fanlight
    zc=6.13;o=arch(-w,w,zc,AS,28,(AW)*.968);R0=w-.05
    top=lambda x:AS+math.sqrt(max(0,R0*R0-x*x));m='sash'
    b.fill([(x,fr+.075,z) for x,z in o],'glass')
    for i in range(len(o)):
        if i==0:continue
        p,q=o[i],o[(i+1)%len(o)];f=lambda a:(a[0]*.965,zc+(a[1]-zc)*.98 if a[1]>AS else a[1]);b.face([(p[0],fr+.0,p[1]),(q[0],fr,q[1]),(f(q)[0],fr,f(q)[1]),(f(p)[0],fr,f(p)[1])],g)
        b.face([(f(p)[0],fr,f(p)[1]),(f(q)[0],fr,f(q)[1]),(f(q)[0],fr+.075,f(q)[1]),(f(p)[0],fr+.075,f(p)[1])],g)
    mx=1.12
    for s in(-1,1):
        b.box(s*mx-.055,s*mx+.055,fr-.03,fr+.07,zc,top(mx),g,'nb');b.box(s*mx-.02,s*mx+.02,fr-.045,fr-.03,zc,top(mx+.02),g,'nb')
        x=s*(mx+w)/2;b.box(x-.013,x+.013,fr+.02,fr+.07,zc,top(x),m,'nb')
    n=6;sx=2*(mx-.055)/n
    for i in range(1,n):x=-mx+.055+sx*i;b.box(x-.013,x+.013,fr+.02,fr+.07,zc,top(x),m,'nb')
    for z in(6.56,7.0,7.46,7.92,8.32):
        if z<AS:h=R0
        else:h=math.sqrt(max(0,R0*R0-(z-AS)**2))
        b.box(-h,h,fr+.024,fr+.07,z-.013,z+.013,m,'new')
    a,c,z0,z1=-mx+.055+sx,mx-.055-sx,6.56,7.92 # pivoting ventilator frame
    b.box(a-.03,a+.03,fr-.02,fr+.06,z0,z1,m);b.box(c-.03,c+.03,fr-.02,fr+.06,z0,z1,m);b.box(a,c,fr-.02,fr+.06,z0-.03,z0+.03,m);b.box(a,c,fr-.02,fr+.06,z1-.03,z1+.03,m)
    # everything that runs across: profiles (out,z) swept from right to left so that 'out' is -y
    def run(x0,x1,pr,mm,y=fr):b.sweep([(x0,y),(x1,y)],pr,mm)
    run(-AW,AW,[(0,5.90),(.03,5.90),(.03,5.96),(.07,5.99),(.07,6.03),(.10,6.045),(.115,6.09),(.115,6.115),(.06,6.13),(0,6.135)],g)
    for i in range(62):x=-w+.03+(2*w-.06)*(i+.5)/62;b.box(x-.016,x+.016,fr-.123,fr-.10,6.052,6.088,g,'n') # egg and dart
    run(-w,w,[(0,5.83),(.02,5.83),(.02,5.90),(0,5.90)],'sign_gold')
    for i in range(58):x=-w+.02+(2*w-.04)*(i+.5)/58;b.box(x-.018,x+.018,fr-.055,fr-.02,5.845,5.89,'sign_gold','n')
    rq(b,-w,w,4.97,5.83,fr,'sign_pat')
    # sign: patinated frame, gilt egg moulding, brown field, letters
    X=1.70;z0,z1=5.42,5.80
    fw=lambda k,a,c:[(k,a),(k,c)]
    def ringbox(x,za,zb,t,y,mm):b.box(-x,x,y,fr,za,za+t,mm,'n');b.box(-x,x,y,fr,zb-t,zb,mm,'n');b.box(-x,-x+t,y,fr,za+t,zb-t,mm,'n');b.box(x-t,x,y,fr,za+t,zb-t,mm,'n')
    ringbox(X,z0,z1,.055,fr-.035,'sign_pat');ringbox(X-.045,z0+.045,z1-.045,.018,fr-.028,'sign_gold');rq(b,-X+.06,X-.06,z0+.06,z1-.06,fr-.012,'sign_brown')
    for i in range(76):
        x=-X+.03+(2*X-.06)*i/75
        for z in(z0+.028,z1-.028):b.ball(.013,x,fr-.036,z,'sign_gold',5)
    for z in(5.5,5.555,5.61,5.665,5.72):
        for s in(-1,1):b.ball(.013,s*(X-.028),fr-.036,z,'sign_gold',5)
    text(b,'SCIENCE  BVILDING',BV,.2,0,(z0+z1)/2,fr-.012,'letter',.022,1.35,width=3.02,height=.165,res=3)
    # panels with the two shields
    for s in(-1,1):
        x=s*1.50;h=[(x+.13*a,5.215+.165*c) for a,c in((0,-1.08),(.45,-.93),(.9,-.8),(1,-.55),(1,.75),(1.06,.95),(.8,1.0),(.45,.9),(.2,1.0),(0,.93),(-.2,1.0),(-.45,.9),(-.8,1.0),(-1.06,.95),(-1,.75),(-1,-.55),(-.9,-.8),(-.45,-.93))]
        b.xz(h,fr-.045,fr,'sign_gold');b.xz([(x+(p-x)*.82,5.215+(q-5.215)*.84) for p,q in h],fr-.055,fr-.045,'shield_red');text(b,'學' if s<0 else '科',BK if s<0 else XK,.2,x,5.225,fr-.055,'letter',.014,height=.20,width=.16,res=1)
        for a,c in((1.68,1.80),(.62,1.33)):
            l,r=sorted((s*a,s*c));b.box(l,r,fr-.02,fr,5.04,5.06,'sign_pat','n');b.box(l,r,fr-.02,fr,5.36,5.38,'sign_pat','n');b.box(l,l+.02,fr-.02,fr,5.06,5.36,'sign_pat','n');b.box(r-.02,r,fr-.02,fr,5.06,5.36,'sign_pat','n')
    # pediment on its own projection
    xp=1.36;ye=fr-.085;za,zp=4.97,5.375
    corn=[(0,4.78),(.03,4.78),(.03,4.84),(.07,4.86),(.12,4.865),(.12,4.905),(.145,4.915),(.165,4.955),(.165,4.975),(0,4.985)]
    run(-AW,-xp+.0,corn,g);run(xp,AW,corn,g);b.sweep([(-xp,fr),(-xp,ye),(xp,ye),(xp,fr)],corn,g)
    sl=(zp-za)/(xp+.12);tl=[(-xp-.14,za),(xp+.14,za),(0,za+(xp+.14)*sl)];hh=tl[2][1]
    b.fill([(x,ye+.02,z) for x,z in tl],g)
    def rake(t0,t1,yy):
        for s in(-1,1):
            p,q=(s*(xp+.16),za),(0,hh+.02);n=(-sl*s*-1,1);k=math.hypot(sl,1);nx,nz=(s*sl/k,1/k);P_=[(p[0]-0*nx,p[1]+t0*k),(q[0],q[1]+t0*k),(q[0],q[1]+t1*k),(p[0],p[1]+t1*k)]
            poly=P_ if s<0 else [P_[1],P_[0],P_[3],P_[2]];b.xz(poly,yy,fr,g)
    rake(-.045,.0,ye-.055);rake(0,.028,ye-.085);rake(.028,.062,ye-.115);rake(-.075,-.045,ye-.02)
    for s in(-1,1):
        for i in range(20): # dentils up the rake
            x=s*(.09+(xp-.30)*i/19);z=hh-abs(x)*sl-.118;b.box(x-.017,x+.017,ye-.035,ye+.02,z,z+.045,g,'n')
    for i in range(44):x=-xp+.02+(2*xp-.04)*(i+.5)/44;b.box(x-.017,x+.017,ye-.065,ye,4.79,4.835,g,'n')
    for s in(-1,1):
        for i in range(7):x=s*(xp+.10+(w-xp-.12)*(i+.5)/7);b.box(x-.017,x+.017,fr-.065,fr,4.79,4.835,g,'n')
    # fluted frieze and lintel
    for x0,x1,y,n in((-xp,xp,ye,54),(-w,-xp,fr,9),(xp,w,fr,9)):
        rq(b,x0,x1,4.40,4.78,y,g)
        for i in range(n):x=x0+(x1-x0)*(i+.5)/n;h=(x1-x0)/n*.30;b.box(x-h,x+h,y-.014,y,4.56,4.74,g,'n');b.box(x-h*1.25,x+h*1.25,y-.02,y,4.735,4.755,g,'n')
        b.sweep([(x0,y),(x1,y)],[(0,4.49),(.02,4.49),(.035,4.52),(.035,4.54),(0,4.545)],g)
    b.box(-xp,-xp+.001,ye,fr,4.4,4.78,g,'nsebt');b.box(xp-.001,xp,ye,fr,4.4,4.78,g,'nswbt')
    b.face([(-xp,fr+.3,4.40),(xp,fr+.3,4.40),(xp,ye,4.40),(-xp,ye,4.40)],g)
    # posts between door and side lights: small pilasters
    dx=1.06
    for s in(-1,1):
        x=s*(dx+.085);b.box(x-.085,x+.085,ye,fr+.12,LAND,4.40,g,'bt')
        for zz,o in((LAND,.03),(LAND+.12,.02),(4.18,.018),(4.24,.03),(4.30,.045)):b.box(x-.085-o,x+.085+o,ye-o,fr+.1,zz,zz+(.12 if zz==LAND else .05),g,'n')
        b.box(x-.05,x+.05,ye-.012,ye,LAND+.25,4.1,g,'n');b.box(x-.015,x+.015,ye-.02,ye-.012,LAND+.3,4.05,g,'n')
        l,r=sorted((s*(dx+.17),s*w));zs=2.62
        window(b,rect(l,r,zs,4.40),fr,g,2,4,.045,.022,.06)
        b.box(l,r,fr-.035,fr+.06,zs-.09,zs,g,'n');rq(b,l,r,LAND,zs-.09,fr,g);b.box(l,r,fr-.03,fr,LAND,LAND+.18,g,'n')
        for k,o in((.09,.02),(.13,.032)):b.box(l+k,r-k,fr-o,fr,LAND+.27+k*.3,zs-.17-k*.3,g,'n')
    # leaves standing open, inner porch and inner doors
    H=4.38-LAND-.01
    with b.at(-dx,ye+.03,LAND+.01,-74):leaf(b,dx-.01,H,1.32,1,1)
    b.push(Matrix.Translation((dx,ye+.03,LAND+.01))@Matrix.Rotation(math.radians(74+180),4,'Z'));b.at(0,-.055,0);leaf(b,dx-.01,H,1.32,1,1);b.pop();b.pop()
    vy=fr+1.75;vx=1.22;vz=4.40
    b.face([(-vx,vy,LAND),(-vx,fr+.06,LAND),(-vx,fr+.06,vz),(-vx,vy,vz)][::-1],'vest_wall');b.face([(vx,fr+.06,LAND),(vx,vy,LAND),(vx,vy,vz),(vx,fr+.06,vz)][::-1],'vest_wall')
    b.face([(-vx,vy,vz),(vx,vy,vz),(vx,fr,vz),(-vx,fr,vz)],'vest_ceil');b.face([(-vx,fr-.1,LAND+.004),(vx,fr-.1,LAND+.004),(vx,vy,LAND+.004),(-vx,vy,LAND+.004)],'floor_dk')
    rq(b,-vx,vx,3.98,vz,vy,'vest_wall');rq(b,-vx,-.98,LAND,3.98,vy,g);rq(b,.98,vx,LAND,3.98,vy,g);b.box(-1.02,1.02,vy-.05,vy,3.88,3.98,g,'n');b.box(-1.02,-.95,vy-.05,vy,LAND,3.9,g,'n');b.box(.95,1.02,vy-.05,vy,LAND,3.9,g,'n')
    for s in(-1,1):
        b.box(-.02,.02,vy-.01,vy,LAND,3.9,g,'n')
        with b.at(-.95 if s<0 else .003,vy-.03,LAND+.01):leaf(b,.947,2.42,1.0,2,3,bar=False);b.tube((.86 if s<0 else .09,-.05,1.0),(.86 if s<0 else .09,-.05,1.3),.014,'brass',6)
    b.lathe([(0,vz-.11),(.14,vz-.09),(.19,vz-.04),(.2,vz)],'globe',16,0,fr+.8)
    b.box(-w,w,ye-.05,fr+.1,LAND-.1,LAND+.012,'granite','b')
def pavilion(b):
    y=YF;by=-D;x=PW;p=.03
    up=[(-x,5.06),(x,5.06),(x,15.32),(x,15.12),(x-.67,15.12),(0,17.03),(-x+.67,15.12),(-x,15.12)]
    r=AW+.44;ops=[(cx-.475,cx+.475) for cx in(-1.38,0,1.38)];zs,zh,zl=10.42,12.98,13.42
    # upper wall: outline with one hole for windows+lintel and one for the archivolt, arch leg handled by a notch at the bottom
    n=33;A=[(r*math.cos(math.pi*i/n),AS+r*math.sin(math.pi*i/n)) for i in range(n+1)] # right to left
    outline=[(-x,5.06),(-AW,5.06),(-AW,AS),(-r,AS)]+A[::-1][1:-1]+[(r,AS),(AW,AS),(AW,5.06),(x,5.06),(x,15.12),(x-.67,15.12),(0,17.03),(-x+.67,15.12),(-x,15.12)]
    hole=[(-1.93,zh),(ops[0][0],zh),(ops[0][0],zs-.13),(ops[0][1],zs-.13),(ops[0][1],zh),(ops[1][0],zh),(ops[1][0],zs-.13),(ops[1][1],zs-.13),(ops[1][1],zh),(ops[2][0],zh),(ops[2][0],zs-.13),(ops[2][1],zs-.13),(ops[2][1],zh),(1.93,zh),(1.93,zl),(-1.93,zl)]
    b.fill([(a,y,z) for a,z in outline],BR,[[(a,y,z) for a,z in hole]]);soldier(b,-1.93,1.93,zh,zl,y);voussoirs(b,0,AS,AW,r,y,n=2*n)
    for a,c in ops:win(b,a,c,zs,zh,y,3,4)
    # lower wall stands 3 cm proud, soldier band above it
    for s in(-1,1):
        l,rr=sorted((s*AW,s*(x+p)));rq(b,l,rr,1.45,4.62,y-p);l,rr=sorted((s*AW,s*(x+p+.035)));soldier(b,l,rr,4.62,5.0,y-p-.035);b.face([(l,y-p-.035,4.62),(l,y-p,4.62),(rr,y-p,4.62),(rr,y-p-.035,4.62)],BR);b.face([(l,y-p-.035,5.0),(rr,y-p-.035,5.0),(rr,y,5.06),(l,y,5.06)],BR)
        q=[(s*AW,y+.0,4.62),(s*AW,y-p-.035,4.62),(s*AW,y-p-.035,5.0),(s*AW,y,5.06)];b.face(q if s>0 else q[::-1],BR)
    # reveals of the opening
    pts=[(AW,LAND)]+[(AW,4.62),(AW,5.06),(AW,AS)]+[(AW*math.cos(math.pi*i/28),AS+AW*math.sin(math.pi*i/28)) for i in range(1,28)]+[(-AW,AS),(-AW,5.06),(-AW,4.62),(-AW,LAND)];s_=0
    for a,c in zip(pts,pts[1:]):
        f=y-p-.001 if max(a[1],c[1])<5.07 else y;d=math.hypot(a[0]-c[0],a[1]-c[1]);b.face([(a[0],f,a[1]),(c[0],f,c[1]),(c[0],y+.60,c[1]),(a[0],y+.60,a[1])],BR,[(f/2,s_/1.95),(f/2,(s_+d)/1.95),((y+.6)/2,(s_+d)/1.95),((y+.6)/2,s_/1.95)]);s_+=d
    # sides, only the front metre rises above the eaves
    yb=y+.95
    def sidewin(s): # narrow first-floor window in the return of the pavilion (sci05, sci09)
        b.push(Matrix.Rotation(math.pi/2*s,4,'Z'));a,c=(y,by) if s>0 else (-by,-y);xm=by-.46 if s>0 else -by+.46;l,r=xm-.24,xm+.24;q=-x
        rq(b,a,c,5.06,5.62,q);rq(b,a,l,5.62,8.2,q);rq(b,r,c,5.62,8.2,q);win(b,l,r,5.75,8.2,q,2,4);rq(b,a,c,8.2,SOF+.5,q);b.pop()
    for s in(-1,1):
        def sd(y0,y1,z0,z1,o=0,m=BR):
            q=[(s*(x+o),y0,z0),(s*(x+o),y1,z0),(s*(x+o),y1,z1),(s*(x+o),y0,z1)];b.face(q if s>0 else q[::-1],m)
        sd(y-p,by,1.45,4.62,p);sidewin(s);sd(y,yb,SOF+.5,15.12);b.push(Matrix.Rotation(math.pi/2*s,4,'Z'));a,c=(y-p-.035,by) if s>0 else (-by,-y+p+.035);soldier(b,a,c,4.62,5.0,-x-p-.035);b.pop()
        for z,zz in((4.62,4.62),(5.0,5.06)):
            q=[(s*(x+p+.035),y-p-.035,z),(s*(x+p+.035),by,z),(s*(x+(p if z<4.9 else 0)),by,zz),(s*(x+(p if z<4.9 else 0)),y-(p if z<4.9 else 0),zz)];b.face(q if (s>0)==(z>4.9) else q[::-1],BR)
        l,rr=sorted((s*x,s*(x+.05)));b.box(l,rr,y+.40,yb+.25,13.9,14.95,'cement')
    b.face([(x,yb,13.8),(-x,yb,13.8),(-x,yb,15.12),(x,yb,15.12)],BR);b.face([(x-.67,yb,15.12),(-x+.67,yb,15.12),(0,yb,17.03)],BR)
    # coping: rowlock bricks on edge, 5 cm proud, following shoulders and rake
    o=.055;path=[(-x-.05,15.12),(-x+.67,15.12),(0,17.03),(x-.67,15.12),(x+.05,15.12)];t=.32
    nr=[];
    for i,q in enumerate(path):
        d=[]
        for a,c in((path[i-1],q) if i else None,(q,path[i+1]) if i<4 else None) if 0<i<4 else (((path[0],path[1]),) if i==0 else ((path[3],path[4]),)):
            l=math.hypot(c[0]-a[0],c[1]-a[1]);d.append((-(c[1]-a[1])/l,(c[0]-a[0])/l))
        nx,nz=sum(e[0] for e in d),sum(e[1] for e in d);k=2/(nx*nx+nz*nz)*len(d)/2 if len(d)>1 else 1;nr.append((nx*k,nz*k) if len(d)>1 else d[0])
    for i in range(4):
        a,c=path[i],path[i+1];na,nc=nr[i],nr[i+1];A0,A1=(a[0]+na[0]*t,a[1]+na[1]*t),(c[0]+nc[0]*t,c[1]+nc[1]*t);k=max(3,round(math.hypot(c[0]-a[0],c[1]-a[1])/.078));f=lambda p,q,j:(p[0]+(q[0]-p[0])*j/k,p[1]+(q[1]-p[1])*j/k)
        for yy,rev in((y-o,0),(yb+.05,1)):
            for j in range(k):
                p0,p1,q0,q1=f(a,c,j),f(a,c,j+1),f(A0,A1,j),f(A0,A1,j+1);h=[(p[0],yy,p[1]) for p in(p0,p1,q1,q0)]
                if rev:h=[h[1],h[0],h[3],h[2]]
                brk(b,*h)
        b.face([(a[0],yb+.05,a[1]),(c[0],yb+.05,c[1]),(c[0],y-o,c[1]),(a[0],y-o,a[1])],BR);b.face([(A0[0],y-o,A0[1]),(A1[0],y-o,A1[1]),(A1[0],yb+.05,A1[1]),(A0[0],yb+.05,A0[1])],'cement')
    for s in(-1,1):
        i=0 if s<0 else 4;a=path[i];q=[(a[0],y-o,a[1]),(a[0],yb+.05,a[1]),(a[0],yb+.05,a[1]+t),(a[0],y-o,a[1]+t)];b.face(q if s>0 else q[::-1],BR)
    # roundel
    b.push(Matrix.Translation((0,y,14.98))@Matrix.Rotation(math.pi/2,4,'X'));b.lathe([(.52,-.01),(.52,.035),(.49,.055),(.45,.05),(.435,.02),(0,.022)],'roundel',48);b.pop()
    b.tube((0,y+.55,17.2),(0,y+.55,23.3),.045,'steel',8,.028);b.ball(.055,0,y+.55,23.34,'steel',8);b.box(-.09,.09,y+.46,y+.64,17.2,17.5,'iron')
    # lanterns and boards
    for s in(-1,1):lantern(b,s*2.96,y-p,3.34)
    plaque(b,-2.23,2.86,4.32,y-p,'周培源应用数学研究中心',.13);plaque(b,2.29,2.86,4.32,y-p,'高等研究院',.19)
def steps(b):
    """eight granite risers between solid cheeks that sweep down in a hollow curve (sci04, sci05)"""
    y=YF-.07;n=8;h=LAND/n;t=.325;w=2.58;ld=.42;g='granite'
    for i in range(n): # tread i from the top
        z=LAND-h*i;a=y-ld-t*i;nx=y-ld-t*(i-1) if i else y+.12;W=w if i<n-1 else w+.02
        b.box(-W,W,a,nx,z-h if i<n-1 else 0,z-.012,g,'nbt');b.face([(-W,a+.012,z),(W,a+.012,z),(W,nx+.012,z),(-W,nx+.012,z)],g);b.face([(-W,a,z-.012),(W,a,z-.012),(W,a+.012,z),(-W,a+.012,z)],g)
        for k in range(3): # joints between the blocks
            x=-1.7+1.7*k+(.55 if i%2 else -.25);b.box(x-.004,x+.004,a-.0015,a,z-h,z-.012,'cement','nbt')
    for x0,x1 in((-w-1.06,-w),(w,w+1.06)):
        top=[(0,LAND),(.36,LAND),(.375,LAND-.09)]+[(.40+1.08*q,LAND-.09-.55*(1-(1-q)**1.75)) for q in(.0,.12,.24,.36,.48,.6,.72,.84,1.)][1:]+[(1.52,.795),(1.95,.795),(2.12,.78),(2.21,.74),(2.26,.66),(2.27,.56)]
        poly=[(y,0)]+[(y-o,z) for o,z in top]+[(y-2.27,0)];yzx(b,poly,x0,x1,g)
def eaves(b):
    fs=[(-.09,SOF+.02),(-.02,SOF-.02),(.0,SOF-.055),(.035,SOF-.055),(.045,SOF-.02),(.045,SOF+.03),(.03,SOF+.04),(.03,SOF+.075),(.045,SOF+.10),(.075,SOF+.17),(.12,SOF+.225),(.13,SOF+.23),(.13,SOF+.29),(.10,ZR-.03),(-.05,ZR-.03)]
    o=OV-.13;b.sweep([(-L-o,-D-o),(L+o,-D-o),(L+o,D+o),(-L-o,D+o)],fs,'eave_paint',True)
    ex,ey=L+OV,D+OV;run=ey;H=ZR+run*TAN;E=(ZR,TAN)
    for (r,hx,hy) in((0,ex,ey),(180,ex,ey)):
        with b.at(0,0,0,r):
            slope(b,-hx,hx,run,ZR,TAN,1,1,-hy)
            if r==0:tilelip(b,-hx,-PW+.02,-hy,ZR);tilelip(b,PW-.02,hx,-hy,ZR)
            else:tilelip(b,-hx,hx,-hy,ZR)
    for r in(90,-90):
        with b.at(0,0,0,r):slope(b,-ey,ey,run,ZR,TAN,1,1,-ex);tilelip(b,-ey,ey,-ex,ZR)
    rx=ex-run
    ridgeline(b,(-rx,0,H+.03),(rx,0,H+.03),.15)
    for sx in(-1,1):
        for sy in(-1,1):
            ridgeline(b,(sx*(ex+.02),sy*(ey+.02),ZR+.05),(sx*rx,0,H+.05),.13);b.ball(.17,sx*(ex+.0),sy*(ey+.0),ZR+.13,RT,12);b.lathe([(0,ZR-.075),(.19,ZR-.07),(.20,ZR),(.15,ZR+.06),(0,ZR+.06)],RT,14,sx*(ex-.05),sy*(ey-.05))
        b.ball(.2,sx*rx,0,H+.12,RT,12)
    zf=lambda y:ZR+(y+ey)*TAN;yd=-D+3.47
    for r in(0,180):
        with b.at(0,0,0,r):
            for a,c in((-17.6,-6.45),(6.45,17.6)):dormer(b,a,c,yd,0,3,zf)
    zf2=lambda y:ZR+(y+ex)*TAN
    for r in(90,-90):
        with b.at(0,0,0,r):dormer(b,-1.5,1.5,-L+3.47,0,1,zf2)
def corner_eave(b,sx,sy):
    """square soffit corner with a diagonal bracket and two triangular panels"""
    o=OV-.12;z=SOF;m='eave_dark';x0,y0=sx*L,sy*D;x1,y1=sx*(L+o),sy*(D+o)
    def dn(P):
        P=[V(p) for p in P];n=(P[1]-P[0]).cross(P[2]-P[0]);b.face(P if n.z<0 else P[::-1],m)
    for tri in([(x0,y0,z),(x1,y0,z),(x1,y1,z)],[(x0,y0,z),(x1,y1,z),(x0,y1,z)]):
        c=V((sum(p[0] for p in tri)/3,sum(p[1] for p in tri)/3,z));I=[V(p)+(c-V(p))*.55 for p in tri];J=[p+(c-p)*.14+V((0,0,.05)) for p in I]
        up=(V(tri[1])-V(tri[0])).cross(V(tri[2])-V(tri[0])).z>0;fc=lambda P:b.face(P[::-1] if up else P,m)
        for i in range(3):j=(i+1)%3;fc([tri[i],tri[j],I[j],I[i]]);fc([I[i],I[j],J[j],J[i]])
        dn(J)
    for h0,h1,q in((-.60,-.545,.02),(-.09,.02,.035)):b.box(min(x0-sx*.25,x0+sx*q),max(x0-sx*.25,x0+sx*q),min(y0-sy*.25,y0+sy*q),max(y0-sy*.25,y0+sy*q),z+h0,z+h1,'eave_brk' if h0<-.3 else m)
    ang={(1,-1):45,(1,1):135,(-1,1):225,(-1,-1):-45}[(sx,sy)]
    with b.at(x0,y0,0,ang):b.push(Matrix.Diagonal((1,1.38,1,1)));bracket(b,0,.11,1.15,pl=.27);b.pop()
def brs(x0,x1,step=1.18): n=round((x1-x0)/step);return [x0+(x1-x0)*i/n for i in range(n+1)]
def plinth(b):
    pr=[(.07,0),(.07,1.35),(.03,1.42),(0,1.45),(-.05,1.45)];q=PW+.03;y=YF-.03
    b.sweep([(-L,-D),(-q,-D),(-q,y),(q,y),(q,-D),(L,-D),(L,D),(-L,D)],pr,'granite',True)
WING=[T(7.6),[12.55],T(17.5),[22.45],T(27.4)]
SIDE=[[-7.28,-5.33],[0],[5.33,7.28]]
OPS={}
def layout():
    neg=[[-x for x in g[::-1]] for g in WING[::-1]]
    return dict(L=(0,-D,0,-L,-PW,neg,(1,0)),R=(0,-D,0,PW,L,WING,(0,1)),B=(0,D,180,-L,L,neg+[T(0)]+WING,(1,1)),S=(-L,0,-90,-D,D,SIDE,(1,1)),N=(L,0,90,-D,D,SIDE,(1,1)))
def skip_for(k): return (lambda f,x:f==0 and abs(x)<2.5) if k=='B' else (lambda f,x:False)
def openings(k):
    x,y,r,a,c,gr,_=layout()[k];s=skip_for(k);return [(w-WW/2,w+WW/2,*FLOORS[f]) for f in range(3) for g in gr for w in g if not s(f,w)]
def _patch(k,x0,x1,z0,z1,d,zs=()):
    """wall k, x0..x1 in that wall's own frame -> patch in metres in the module frame"""
    X,Y,r,*_=layout()[k];t=math.radians(r);f=lambda u:((X+math.cos(t)*u)*S,(Y+math.sin(t)*u)*S)
    H=[(max(0,a-x0)*S,(min(c,x1)-x0)*S,h0*S,h1*S) for a,c,h0,h1 in openings(k) if c>x0 and a<x1 and h1>z0 and h0<z1];return dict(a=f(x0),b=f(x1),z0=z0*S,z1=z1*S,holes=H,density=d)
IVY=[_patch('R',PW,8.6,4.4,13.3,.95),_patch('R',8.6,11.6,7.6,13.3,.9),_patch('R',11.6,16.5,9.0,13.3,.55),_patch('R',8.6,15.0,4.6,7.6,.35),_patch('R',PW,5.15,1.45,4.4,.7),
 _patch('L',-5.15,-PW,1.45,10.2,.95),_patch('L',-5.15,-PW,10.2,13.3,.6),
 dict(a=(1.0*S,YF*S),b=(PW*S,YF*S),z0=9.6*S,z1=14.9*S,holes=[(0,(1.855-1)*S,10.42*S,12.98*S)],density=.4),
 dict(a=(PW*S,YF*S),b=(PW*S,-D*S),z0=1.6*S,z1=13.3*S,holes=[((P-.70)*S,(P-.22)*S,5.75*S,8.2*S)],density=.7),
 _patch('N',7.9,D,6.5,13.3,.8),_patch('B',-L,-28.6,6.5,13.3,.8)]
def creeper(name):
    """Boston ivy of the photos (sci05), part of the building since the campus is assembled from baked modules"""
    import os,plants
    o=plants.ivy(IVY,7,{2:245000,1:70000,0:26000}.get(int(os.environ.get('LV',2)),2500));o.name='ivy_'+name;return o
def build():
    R.seed(7);b=B('science_walls');e=B('science_eaves');lay=layout()
    for k,(x,y,r,a,c,gr,en) in lay.items():
        for q in(b,e):q.at(x,y,0,r)
        facade(b,a,c,gr,0,skip_for(k),ends=en)
        X=brs(a+(.22 if k=='R' else 0)+(.16 if a in(-L,-D) else 0),c-(.22 if k=='L' else 0)-(.16 if c in(L,D) else 0));frieze(e,a,c,X)
        for u in X:bracket(e,u)
        soffit(e,a,c,X)
        for q in(b,e):q.pop()
    for sx in(-1,1):
        for sy in(-1,1):corner_eave(e,sx,sy)
    # back door (no photo; plain pair under the middle windows)
    with b.at(0,D,0,180):
        o=[(-1.0,1.0)];b.box(-1.25,1.25,-.12,0,1.45,4.35,'granite','n');b.box(-1.0,1.0,-.125,-.12,1.5,4.1,'door_deep','n')
        for s in(-1,1):
            with b.at(-.97 if s<0 else .01,-.18,1.5):leaf(b,.96,2.55,1.05,2,3,bar=False)
        for i in range(8):b.box(-1.9,1.9,-1.2-.32*(7-i),-1.2-.32*(6-i) if i<7 else 0,0,LAND/8*(i+1),'granite','bn')
        for s in(-1,1):l,r=sorted((s*1.9,s*2.25));b.box(l,r,-3.5,0,0,.5,'granite','b');b.box(l,r,-1.3,0,.5,LAND+.1,'granite','b')
    plinth(b)
    for x in(-8.0,8.0): # orange fire point plates on the plinth
        b.box(x-.27,x+.27,-D-.085,-D-.07,1.02,1.32,'sign_or','n')
    f=B('science_front');pavilion(f);entrance(f);steps(f);t=B('science_roof');eaves(t);O=[]
    for q in(b,e,f,t):
        q.v=[(x*S,y*S,z*S) for x,y,z in q.v];O.append(q.build())
    creeper('science');from thin import thin;return thin(O)
