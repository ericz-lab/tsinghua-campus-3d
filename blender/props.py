"""Street furniture of the old campus. Every function builds one object at the origin (front -y) and returns it; build() lays them out in rows."""
from kit import *
import numpy as np, random
from gate import inscription,cbox,gface,white,_paint
PLACE=(0,0,0)
for k,v in dict(p_black=((.012,.012,.013),.42,.1),p_lampblue=((.17,.24,.33),.55,.1),p_yellowglobe=((.82,.68,.30),.3,0),p_leaf=((.050,.115,.022),.6,0),p_leafdark=((.022,.055,.013),.65,0),p_leaflight=((.15,.25,.030),.55,0),
  p_flowerred=((.62,.018,.020),.55,0),p_flowerpink=((.68,.10,.22),.55,0),p_flowerpurple=((.12,.018,.13),.6,0),p_railwhite=((.66,.68,.69),.35,.1),p_railblue=((.012,.035,.22),.3,0),p_orange=((.75,.13,.015),.4,0),
  p_purple=((.085,.012,.13),.75,0),p_red=((.33,.010,.010),.75,0),p_flag=((.33,.004,.006),.95,0),p_wood=((.095,.046,.022),.55,0),p_bingreen=((.012,.055,.034),.4,.1),p_signblue=((.012,.075,.30),.4,0),p_star=((.80,.56,.03),.7,0),p_chrome=((.62,.63,.65),.22,1),
  p_paint_blue=((.02,.09,.30),.3,.2),p_paint_red=((.36,.02,.02),.3,.2),p_paint_green=((.015,.12,.07),.3,.2),p_paint_silver=((.45,.46,.48),.3,.6),p_paint_black=((.012,.012,.014),.3,.2),p_paint_purple=((.12,.03,.17),.3,.2),p_paint_yellow=((.70,.42,.02),.3,.1),
  p_reflector=((.55,.01,.01),.2,0)).items():PLAIN.setdefault(k,v)
W='stucco@white';G='granite';OLD='stucco@old'
def old_marble():
    """weathered white marble: warm grey, dirt in the carving (Cycles; the web build falls back to 'stucco')"""
    import kit
    if OLD in kit._m:return
    m=mat(OLD);nt=m.node_tree;p=nt.nodes['Principled BSDF'];s=p.inputs['Base Color'].links[0].from_socket;N=nt.nodes.new;L=nt.links.new
    t=N('ShaderNodeMix');t.data_type='RGBA';t.blend_type='MULTIPLY';t.inputs[0].default_value=1;t.inputs[7].default_value=(.60,.58,.52,1);L(s,t.inputs[6])
    a=N('ShaderNodeAmbientOcclusion');a.samples=8;a.inputs['Distance'].default_value=.06;q=N('ShaderNodeMapRange');[setattr(q.inputs[i],'default_value',v) for i,v in((1,.30),(2,.92),(3,0),(4,1))];L(a.outputs['AO'],q.inputs[0])
    d=N('ShaderNodeMix');d.data_type='RGBA';d.inputs[6].default_value=(.105,.092,.068,1);L(q.outputs[0],d.inputs[0]);L(t.outputs[2],d.inputs[7])
    g=N('ShaderNodeTexNoise');g.inputs['Scale'].default_value=7;g.inputs['Detail'].default_value=8;g.inputs['Roughness'].default_value=.7;c=N('ShaderNodeTexCoord');L(c.outputs['Object'],g.inputs['Vector'])
    k=N('ShaderNodeMapRange');[setattr(k.inputs[i],'default_value',v) for i,v in((1,.35),(2,.68),(3,.72),(4,1.12))];L(g.outputs[0],k.inputs[0]);x=N('ShaderNodeVectorMath');x.operation='SCALE';L(d.outputs[2],x.inputs[0]);L(k.outputs[0],x.inputs['Scale']);L(x.outputs[0],p.inputs['Base Color'])
# ---------------------------------------------------------------- helpers
def matte(*names):
    """cloth has no sheen (Cycles)"""
    for n in names:mat(n).node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08
def pipe(b,pts,r,m,seg=8,closed=False,cap=True,r2=None):
    """bent round bar through pts (parallel transport frames)"""
    P=[V(p) for p in pts];n=len(P);T=[]
    for i in range(n):
        a=P[i-1] if closed or i>0 else P[i];c=P[(i+1)%n] if closed or i<n-1 else P[i];T.append((c-a).normalized())
    u=T[0].orthogonal().normalized();R=[]
    for i in range(n):
        if i:u=T[i-1].rotation_difference(T[i])@u
        w=T[i].cross(u).normalized();q=r if r2 is None else r+(r2-r)*i/(n-1);R.append([P[i]+(u*math.cos(2*math.pi*j/seg)+w*math.sin(2*math.pi*j/seg))*q for j in range(seg)])
    tw=0
    if closed:
        f=T[-1].rotation_difference(T[0])@u;w=T[0].cross(u)  # close the frame with the nearest shift
        d=[(R[0][k]-P[0]).normalized() for k in range(seg)];tw=max(range(seg),key=lambda k:d[k].dot(f.normalized()))
    for i in range(n if closed else n-1):
        A,C=R[i],R[(i+1)%n];t=tw if closed and i==n-1 else 0
        for j in range(seg):b.face([A[j],A[(j+1)%seg],C[(j+1+t)%seg],C[(j+t)%seg]],m,None,True)
    if cap and not closed:b.face(R[0][::-1],m);b.face(R[-1],m)
def ringpts(c,r,n,axis='x'):
    c=V(c);f={'x':lambda a:V((0,math.cos(a),math.sin(a))),'y':lambda a:V((math.cos(a),0,math.sin(a))),'z':lambda a:V((math.cos(a),math.sin(a),0))}[axis]
    return [c+f(2*math.pi*i/n)*r for i in range(n)]
def disc(b,c,axis,r,h,m,seg=16,prof=None):
    """lathe about any axis: solid disc of radius r, length h along axis from c"""
    q=V(axis).to_track_quat('Z','Y').to_matrix().to_4x4();b.push(Matrix.Translation(c)@q);b.lathe(prof or [(0,0),(r,0),(r,h),(0,h)],m,seg);b.pop()
def ngon(r,n=8,off=.5): return [(r*math.cos(2*math.pi*(i+off)/n),r*math.sin(2*math.pi*(i+off)/n)) for i in range(n)]
def sq(h,c=0):
    return [(-h,-h),(h,-h),(h,h),(-h,h)] if not c else [(-h+c,-h),(h-c,-h),(h,-h+c),(h,h-c),(h-c,h),(-h+c,h),(-h,h-c),(-h,-h+c)]
def globe(b,x,y,z,r,m='globe',seg=28):b.ball(r,x,y,z,m,seg)
# ---------------------------------------------------------------- sundial
def _ridge(U,Z,pts,w,h):
    """height of a rounded rope along a polyline, for a relief grid in metres"""
    pts=np.array(pts,float);H=np.zeros_like(U)
    for p,q in zip(pts,pts[1:]):
        d=q-p;L=(d*d).sum()+1e-12;t=np.clip(((U-p[0])*d[0]+(Z-p[1])*d[1])/L,0,1);e=np.hypot(U-p[0]-t*d[0],Z-p[1]-t*d[1]);H=np.maximum(H,h*np.sqrt(np.clip(1-(e/w)**2,0,1)))
    return H
def _spiral(cx,cz,r,turns,a0,s,n=46):
    return [(cx+s*r*(1-.86*i/n)*math.cos(a0+2*math.pi*turns*i/n),cz+r*(1-.86*i/n)*math.sin(a0+2*math.pi*turns*i/n)) for i in range(n+1)]
def _bez(p,n=22):
    p=np.array(p,float);o=[]
    for k in range(0,len(p)-1,3):
        a,c,d,e=p[k:k+4];t=np.linspace(0,1,n)[:,None];o+=list((1-t)**3*a+3*(1-t)**2*t*c+3*(1-t)*t*t*d+t**3*e)
    return o
def sundial(detail=1.3):
    """行勝於言 sundial, 2.6 m; detail scales the relief grid (1.3 = about 86k faces, .7 = about 27k)"""
    old_marble();_paint();b=B('sundial');M=OLD
    # stepped square base with carved mouldings
    P=lambda h:sq(h)
    b.sweep(P(.60),[(.12,0),(.12,.135),(.105,.150),(.07,.160),(.055,.175)],M,True)
    nP=44  # lotus band
    for r in range(4):
        with b.at(0,0,0,90*r):
            for i in range(nP//4+4):
                w=1.31/(nP//4+4);x=-.655+w*(i+.5);A=[(x+w*.48*math.cos(t),.215+.105*math.sin(t)) for t in np.linspace(0,math.pi,7)]
                y0,y1=-.655,-.690;o=[(x-w*.48,.180),(x+w*.48,.180)]+A;b.fill([(p,y1+.02*((q-.18)/.14)**2,q) for p,q in o],M)
                for k in range(1,len(o)):
                    p,q=o[k],o[(k+1)%len(o)];b.face([(p[0],-.62,p[1]),(q[0],-.62,q[1]),(q[0],y1+.02*((q[1]-.18)/.14)**2,q[1]),(p[0],y1+.02*((p[1]-.18)/.14)**2,p[1])],M)
    b.sweep(P(.60),[(.055,.175),(.055,.330),(.035,.345),(0,.350),(0,.500),(.02,.505),(.02,.52),(.045,.545),(.045,.560),(.07,.585),(.07,.600),(.075,.605),(.075,.715),(.065,.725),(-.60,.725)],M,True)
    for r in range(4):   # small beads under the cornice
        with b.at(0,0,0,90*r):
            for i in range(26):b.box(-.640+i*.0496,-.640+i*.0496+.030,-.665,-.60,.562,.582,M,'n')
    # die with cut corners
    d=sq(.455,.10);b.sweep(d,[(0,.725),(0,1.015),(-.012,1.03),(-.045,1.055),(-.45,1.055)],M,True)
    # carved pedestal: each face is a relief grid on a concave bell; the four share their corner edges
    z0,z1=1.05,2.10;nu,nz=int(92*detail)//2*2,int(150*detail);half=lambda t:.245+.205*(1-t)**2.5-.055*np.clip((.10-t)/.10,0,1)**2
    u=np.linspace(-1,1,nu+1);t=np.linspace(0,1,nz+1);Uu,Tt=np.meshgrid(u,t);Hf=half(Tt);X=Uu*Hf;Z=z0+(z1-z0)*Tt
    h=np.zeros_like(X);add=lambda p,w,k:np.maximum(h,_ridge(np.abs(X),Z,p,w,k))
    side=[(float(half(q))-.030,z0+(z1-z0)*q) for q in np.linspace(.17,.97,30)];h=add(side,.026,.026)             # corner rib
    side2=[(float(half(q))*.80-.012*math.sin(q*9),z0+(z1-z0)*q) for q in np.linspace(.20,.90,30)];h=add(side2,.014,.015)
    h=add(_spiral(.300,1.175,.098,2.0,math.pi*.35,1),.022,.030);h=np.maximum(h,_ridge(np.abs(X),Z,[(.300,1.175),(.301,1.175)],.034,.034))  # big foot volutes
    h=add(_bez([(.215,1.235),(.20,1.33),(.285,1.36),(.25,1.52)]),.016,.018);h=add(_bez([(.10,1.12),(.18,1.16),(.23,1.26),(.215,1.40)]),.014,.016)
    e=np.hypot(X/.185,(Z-1.535)/.262);h=np.maximum(h,np.where(e<1,.012,0));h=np.maximum(h,.018*np.sqrt(np.clip(1-((e-1.04)/.075)**2,0,1)))       # oval medallion
    h=add(_spiral(.072,2.035,.050,1.6,math.pi*.8,-1),.014,.022);h=np.maximum(h,_ridge(np.abs(X),Z,[(.072,2.035),(.073,2.035)],.020,.026))           # small top volutes
    h=add(_bez([(.10,2.075),(.17,2.09),(.20,2.02),(.185,1.93),(.17,1.86),(.215,1.82),(.20,1.74)]),.014,.017)
    q=np.hypot(X/.068,(Z-1.925)/.060);fl=.030*np.sqrt(np.clip(1-q**2,0,1))*(.80+.20*np.abs(np.cos(X/.068*math.pi*2.4)));h=np.maximum(h,fl)               # lotus bud
    h=add(_bez([(.0,1.838),(.05,1.835),(.095,1.86),(.098,1.92),(.10,1.96),(.075,1.985),(.06,1.965)]),.014,.022);h=add(_bez([(.03,1.83),(.06,1.80),(.07,1.79),(.085,1.80)]),.010,.014)
    for x in(0,.062):h=np.maximum(h,_ridge(np.abs(X),Z,[(x,1.170),(x+.0005,1.170)],.027,.032))                                                       # three beads
    h=add([(0,1.128),(.13,1.128)],.013,.018);h=np.maximum(h,np.where((np.abs(X)<.135)&(Z<1.118)&(Z>1.062),.016*np.abs(np.sin(X*math.pi/.030))**.5,0))  # fringe
    h=h*np.clip((1-np.abs(Uu))/.05,0,1)*np.clip((Tt)/.02,0,1)*np.clip((1-Tt)/.012,0,1)
    F=np.stack([X,-(Hf+h),Z],-1)
    for r in range(4):
        with b.at(0,0,0,90*r):
            for j in range(nz):
                for i in range(nu):b.face([F[j,i],F[j,i+1],F[j+1,i+1],F[j+1,i]],M,None,True)
            if r==0:
                # letters lie flat on the medallion, tilted with the bell
                y=lambda z:-(float(half((z-z0)/(z1-z0)))+.0125);za,zb=1.365,1.705;a=math.atan2(y(zb)-y(za),zb-za)
                b.push(Matrix.Translation((0,y(za)-.003,za))@Matrix.Rotation(-a,4,'X'));c=B('t');inscription(c,'ins_sundial.png',-.135,.135,0,.345,0,.0018)
                for f,uv in zip(c.f,c.uv):b.face([c.v[k] for k in f],'p_carved',uv)
                b.pop()
    # slab, stone cloud, tilted dial, needle
    cbox(b,-.315,.315,-.315,.315,2.10,2.215,M,.010)
    lat=40;b.push(Matrix.Translation((0,.02,2.215)));bl=[(.17,0),(.165,.03),(.13,.10),(.105,.17),(.10,.24)]
    b.lathe(bl,M,20);b.pop()
    for s in(1,-1):disc(b,(.0+s*.10,-.115,2.262),(s,0,0),.05,.055,M,18,[(0,0),(.048,0),(.052,.01),(.048,.024),(.040,.026),(.040,.034),(.026,.036),(.024,.05),(0,.052)])
    disc(b,(-.10,-.115,2.262),(1,0,0),.045,.2,M,18)
    c=V((0,-.015,2.475));ax=V((0,-math.cos(math.radians(lat)),math.sin(math.radians(lat))));q=ax.to_track_quat('Z','Y').to_matrix().to_4x4()
    b.push(Matrix.Translation(c)@q);R=.255;b.lathe([(0,-.040),(R-.012,-.040),(R,-.030),(R,.030),(R-.012,.040),(R-.03,.040),(R-.034,.036),(R-.075,.036),(R-.078,.040),(.05,.040),(.048,.044),(0,.044)],M,56)
    for i in range(24):   # hour marks
        a=2*math.pi*i/24;b.push(Matrix.Rotation(a,4,'Z'))
        for z,s in((.0375,1),(-.0415,-1)):b.box(R-.066,R-.040,-.003,.003,min(z,z-.003*s),max(z,z+.0015),'p_carved')
        b.pop()
    b.lathe([(.009,-.25),(.012,0),(.009,.02),(.0008,.26)],'p_chrome',10);b.lathe([(.0008,-.27),(.009,-.03)],'p_chrome',10);b.pop()
    return b.build()
PLAIN.setdefault('p_carved',((.235,.22,.185),.8,0))
# ---------------------------------------------------------------- flagpole
def _star(cx,cy,r,a):return [(cx+(r if i%2==0 else r*.382)*math.cos(a+math.pi*i/5),cy+(r if i%2==0 else r*.382)*math.sin(a+math.pi*i/5)) for i in range(10)]
def flagpole(h=14,flag=True):
    matte('p_flag','p_star');b=B('flagpole');cbox(b,-1.25,1.25,-1.25,1.25,0,.14,G,.015,'b');cbox(b,-.98,.98,-.98,.98,.14,.30,G,.015,'b')
    c=.12;L=[(.62,.30),(.62,.42),(.55,.47),(.40,1.30),(.40,1.36),(.46,1.40),(.46,1.50),(.40,1.56),(.33,1.60),(.33,1.74),(.27,1.80),(0,1.80)]
    for (r0,z0),(r1,z1) in zip(L,L[1:]):
        A,C=ngon(r0*1.08),ngon(r1*1.08)
        for i in range(8):
            j=(i+1)%8;q=[(*A[i],z0),(*A[j],z0),(*C[j],z1),(*C[i],z1)];gface(b,q if r1>1e-6 else q[:3],G)
    b.lathe([(.16,1.80),(.16,1.84),(.115,1.87),(.11,2.0),(.098,2.02)],'p_railwhite',20)
    b.lathe([(.085,1.8),(.075,h*.45),(.073,h*.45),(.050,h-.18),(.072,h-.17),(.072,h-.13),(.02,h-.12),(.02,h-.06)],'p_railwhite',20);b.ball(.11,0,0,h+.03,'p_star',18)
    pipe(b,[(.10,0,2.9),(.085,0,h-.2)],.004,'p_railwhite',4);b.box(.075,.12,-.012,.012,2.86,2.94,'p_black')
    if flag:
        w,H=2.88,1.92;x0,z0=.10,h-.32-H
        def S(u,v,o=0):   # u,v in 0..1 of the cloth -> point, moved o along the normal
            a=lambda u,v:V((x0+w*u*(.93-.03*v),(.17*math.sin(u*7.2+v*1.1)+.05*math.sin(u*15+v*2.6))*min(1,u*2.6),z0+H*v-.30*u*u-.03*math.sin(u*6)))
            p=a(u,v);n=(a(u+.004,v)-p).cross(a(u,v+.004)-p).normalized();return p+n*o
        n,k=48,28
        for i in range(n):
            for j in range(k):
                q=[(i/n,j/k),((i+1)/n,j/k),((i+1)/n,(j+1)/k),(i/n,(j+1)/k)];b.face([S(*p,.0015) for p in q],'p_flag',None,True);b.face([S(*p,-.0015) for p in q[::-1]],'p_flag',None,True)
        C=lambda gx,gy:(gx/30,gy/20);stars=[(*C(5,15),3,math.pi/2)]+[(*C(gx,gy),1,math.atan2(15-gy,5-gx)) for gx,gy in((10,18),(12,16),(12,13),(10,11))]
        for sx,sy,r,a in stars:
            P=[(sx+(x)/30,sy+(y)/20) for x,y in _star(0,0,r,a)];K=6 if r>1 else 3
            for i in range(10):
                p,q=P[i],P[(i+1)%10];cen=(sx,sy)
                for g in range(K):     # fan split into strips so the star follows the folds
                    f0,f1=g/K,(g+1)/K;mix=lambda e,f:(cen[0]+(e[0]-cen[0])*f,cen[1]+(e[1]-cen[1])*f);Q=[mix(p,f0),mix(p,f1),mix(q,f1),mix(q,f0)];Q=Q[1:] if g==0 else Q;Q=[mix(p,0),mix(p,f1),mix(q,f1)] if g==0 else Q
                    b.face([S(*e,.006) for e in Q],'p_star',None,True);b.face([S(*e,-.006) for e in Q[::-1]],'p_star',None,True)
    return b.build()
# ---------------------------------------------------------------- lamps
def _pole(b,h=4.2,m='p_black'):
    b.lathe([(.16,0),(.16,.02),(.085,.03),(.078,.05),(.078,1.18),(.092,1.19),(.092,1.24),(.070,1.27),(.052,1.30),(.048,h-.04),(.040,h),(0,h)],m,18)
    for i in range(4):a=math.pi/4+i*math.pi/2;b.cyl(.013,.02,.045,m,.125*math.cos(a),.125*math.sin(a),6)
def _swan(b,s,h,m='p_black',gm='globe',r=.205,reach=.46,top=None):
    """goose-neck arm with a hanging globe on side s (+1 = +x)"""
    zt=top or h-.10;R=reach/2;pts=[(s*.045,0,zt-.42),(s*.10,0,zt-.42),(s*.115,0,zt-.38),(s*.115,0,zt-.10)]
    pts+=[(s*(.115+R*.86-R*.86*math.cos(a)),0,zt-.10+R*1.0*math.sin(a)) for a in np.linspace(.12,math.pi*.98,14)];xe=pts[-1][0];ze=zt-.24;pts+=[(xe,0,ze+.06)]
    pipe(b,pts,.017,m,8);pipe(b,[(s*.045,0,zt-.14),(s*.115,0,zt-.14)],.014,m,6)
    b.lathe([(.0,ze-.055),(.098,ze-.055),(.098,ze-.03),(.05,ze),(.034,ze+.03),(.034,ze+.07),(.0,ze+.075)],m,18,xe,0);globe(b,xe,0,ze-.03-r*.90,r,gm)
def lamp_post():
    b=B('lamp_post');_pole(b);_swan(b,1,4.2);return b.build()
def twin_lamp():
    b=B('twin_lamp');_pole(b);[_swan(b,s,4.2,gm='p_yellowglobe',reach=.54) for s in(1,-1)];return b.build()
def banner_lamp(colour='purple'):
    """colour: 'purple', 'red' or 'both' (purple left, red right)"""
    matte('p_purple','p_red');b=B('banner_lamp');_pole(b);_swan(b,-1,4.2);cs=dict(both=('p_purple','p_red')).get(colour,('p_'+colour,)*2);zt,H,w=3.05,1.55,.60
    for s,m in zip((-1,1),cs):
        pipe(b,[(0,0,zt),(s*(w+.12),0,zt)],.011,'p_railwhite',8);pipe(b,[(0,0,zt-H),(s*(w+.12),0,zt-H)],.011,'p_railwhite',8);n,k=8,18
        f=lambda i,j:(s*(.085+w*i/n),.018*math.sin(i/n*4+j/k*2.4+s)*math.sin(math.pi*j/k)+.010*math.sin(i*1.1),zt-H*j/k)
        for i in range(n):
            for j in range(k):
                q=[f(i,j+1),f(i+1,j+1),f(i+1,j),f(i,j)];q=q if s>0 else q[::-1];mm=m
                b.face([(x,y-.0015,z) for x,y,z in q],mm,None,True);b.face([(x,y+.0015,z) for x,y,z in q[::-1]],mm,None,True)
        # plain lighter band and roundel, no lettering
        for sg in(-1,1):
            c=(s*(.085+w/2),zt-.33);N=28;e=[(c[0]+.13*math.cos(2*math.pi*a/N),c[1]+.13*math.sin(2*math.pi*a/N)) for a in range(N)];g=[(c[0]+.115*math.cos(2*math.pi*a/N),c[1]+.115*math.sin(2*math.pi*a/N)) for a in range(N)]
            y=lambda x,z:sg*.007+f((abs(x)-.085)/w*n,(zt-z)/H*k)[1]
            for a in range(N):
                a2=(a+1)%N;q=[(p[0],y(*p),p[1]) for p in(e[a],e[a2],g[a2],g[a])];b.face(q if sg<0 else q[::-1],'white')
    return b.build()
def library_lamp():
    m='p_lampblue';b=B('library_lamp')
    for sx in(-1,1):
        for sy in(-1,1):b.lathe([(.03,0),(.062,.012),(.072,.035),(.062,.058),(.03,.066)],m,14,sx*.15,sy*.15)
    b.sweep(sq(.19,.055),[(-.19,.062),(.025,.062),(.035,.07),(.035,.215),(.02,.23),(.0,.235),(-.005,.25),(-.19,.25)],m,True)
    for r in range(4):       # base: sunk panels, leaf blocks, sloping foot
        with b.at(0,0,0,90*r):
            for q in(rect(-.115,.115,.095,.19),):b.xz([(-.125,.085),(.125,.085),(.125,.20),(-.125,.20)],-.232,-.22,m,[q])
            b.xz([(-.07,.245),(.07,.245),(.05,.325),(0,.345),(-.05,.325)],-.175,-.12,m)
            for i in range(5):x=(i-2)*.024;pipe(b,[(x,-.178,.255),(x*.6,-.168,.325)],.007,m,5)
            for s in(-1,1):b.box(s*.10,s*.175,-.18,-.13,.245,.32,m)
    b.sweep(sq(.085,.02),[(.075,.245),(.075,.27),(.055,.30),(.028,.36),(.012,.43),(.01,.45),(.045,.455),(.05,.47),(.05,.505),(.035,.515),(.012,.52),(.012,.54),(0,.545),(0,1.20),(.012,1.205),(.03,1.225),(.03,1.245),(.012,1.25)],m,True)
    for r in range(4):       # shaft edges with a chain of rings
        with b.at(0,0,0,90*r):
            for s in(-1,1):
                for i in range(17):c=V((s*.058,-.086,.575+i*.0375));pipe(b,[c+V((.016*math.cos(a),0,.0185*math.sin(a))) for a in np.linspace(0,2*math.pi,9)[:-1]],.0052,m,4,True)
            b.xz([(-.03,.56),(.03,.56),(.03,1.19),(-.03,1.19)],-.092,-.084,m)
    b.lathe([(.10,1.245),(.115,1.27),(.10,1.32),(.13,1.36),(.17,1.385),(.17,1.41),(.12,1.425),(.085,1.45),(.062,1.50),(.055,1.56),(.075,1.60),(.092,1.615),(.092,1.64),(.07,1.655),(.10,1.675),(.112,1.70),(.112,1.715),(0,1.72)],m,28)
    for i in range(3):       # three arms at 120 degrees (front pair and one behind, as in lib05)
        with b.at(0,0,0,-90+60+120*i):
            b.xz([(.05,1.34),(.27,1.375),(.27,1.44),(.05,1.42)],-.04,.04,m);b.sweep([(.05,-.045),(.285,-.045),(.285,.045),(.05,.045)],[(0,1.425),(.018,1.432),(.022,1.45),(.022,1.462),(0,1.468)],m);b.box(.05,.285,-.045,.045,1.42,1.466,m)
            pipe(b,[(.09,0,1.27),(.14,0,1.265),(.19,0,1.30),(.215,0,1.35)],.018,m,8,r2=.022)
            b.lathe([(0,1.205),(.022,1.215),(.045,1.25),(.052,1.31),(.045,1.345),(.06,1.36),(.06,1.38),(.05,1.39)],m,14,.215,0)
            for a in range(8):t=2*math.pi*a/8;pipe(b,[(.215+.044*math.cos(t),.044*math.sin(t),1.245),(.215+.056*math.cos(t),.056*math.sin(t),1.31),(.215+.05*math.cos(t),.05*math.sin(t),1.345)],.007,m,4)
            b.lathe([(.05,1.46),(.044,1.48),(.056,1.51),(.078,1.53),(.082,1.55),(.082,1.565),(0,1.57)],m,20,.215,0);globe(b,.215,0,1.565+.098,.112)
    globe(b,0,0,1.715+.155,.172);return b.build()
# ---------------------------------------------------------------- planter
def planter(color='red',seed=1):
    """color: 'red' (salvia with a pink edge), 'purple' (ornamental kale), 'yellow' (sweet potato vine, no flowers)"""
    white();b=B('planter');r=random.Random(seed);m=W
    b.sweep(ngon(.30),[(-.29,0),(0,0),(0,.085),(-.012,.095),(-.29,.095)],m,True)
    b.lathe([(.255,.095),(.268,.11),(.268,.13),(.245,.145),(.235,.15),(.235,.165),(.225,.172),(.18,.172)],m,40)
    # fluted waist
    N=80;pr=[(.215,.172),(.190,.215),(.168,.27),(.155,.33),(.152,.385),(.158,.42)]
    for (r0,z0),(r1,z1) in zip(pr,pr[1:]):
        for j in range(N):
            f=lambda q,j,z:(q*(1-.085*(abs(math.sin(math.pi*j/N*20))**.6)*(1 if .18<z<.40 else .0))*math.cos(2*math.pi*j/N),q*(1-.085*(abs(math.sin(math.pi*j/N*20))**.6)*(1 if .18<z<.40 else 0))*math.sin(2*math.pi*j/N),z)
            b.face([f(r0,j,z0),f(r0,j+1,z0),f(r1,j+1,z1),f(r1,j,z1)],m,None,True)
    b.lathe([(.158,.42),(.172,.43),(.172,.445),(.150,.45),(.150,.50),(.19,.515),(.19,.53)],m,40)
    for i in range(4):     # Ionic volutes on the diagonals plus a shell between
        with b.at(0,0,0,45+90*i):
            for s in(-1,1):disc(b,(.185,s*.005,.462),(0,s,0),.062,.05,m,20,[(0,0),(.062,0),(.062,.034),(.050,.040),(.046,.028),(.034,.028),(.030,.040),(.020,.040),(.018,.030),(.010,.046),(0,.048)])
            b.box(.10,.20,-.045,.045,.495,.528,m)
        with b.at(0,0,0,90*i):
            for k in range(5):a=(k-2)*.24;pipe(b,[(.155,0,.44),(.176,.085*math.sin(a)*1.0,.44+.07*math.cos(a))],.010,m,5)
    # bowl with a lotus-petal relief and bosses
    prof=[(.17,.528),(.26,.545),(.36,.585),(.44,.64),(.492,.70),(.508,.745),(.508,.79),(.500,.815)];q=np.array(prof);L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];nz,N=30,192;ts=np.linspace(0,L[-1],nz+1);Rr=np.interp(ts,L,q[:,0]);Zz=np.interp(ts,L,q[:,1])
    def relief(j,k):
        a=(j/N*16)%1-.5;t=k/nz;e=.80-.55*abs(a)**1.5 if abs(a)<.34 else .70-1.2*(abs(a)-.42)**2;d=0
        if t<e:d=.010+.016*max(0,1-(e-t)/.10)-.006*(abs(a)<.34 and abs(abs(a)-.17)<.05)
        o=math.hypot(a*.195*1.0*1.9,(t-.885)*L[-1]*1.0);d=max(d,.022*math.sqrt(max(0,1-(o/.030)**2)));return d*min(1,t/.05)*min(1,(1-t)/.03)
    P=[[((Rr[k]+relief(j%N,k))*math.cos(2*math.pi*j/N),(Rr[k]+relief(j%N,k))*math.sin(2*math.pi*j/N),Zz[k]) for j in range(N+1)] for k in range(nz+1)]
    for k in range(nz):
        for j in range(N):b.face([P[k][j],P[k][j+1],P[k+1][j+1],P[k+1][j]],m,None,True)
    b.lathe([(.500,.815),(.518,.82),(.518,.835),(.508,.842),(.520,.862),(.545,.875),(.560,.89),(.560,.91),(.545,.922),(.50,.925),(.485,.90),(.485,.86),(0,.86)],m,64)
    # planting: dark core, leaves, flower heads
    hh=dict(red=.27,purple=.16,yellow=.34).get(color,.25);b.lathe([(.47,.88)]+[(.47*math.cos(t),.89+hh*.80*math.sin(t)) for t in np.linspace(.1,math.pi/2,7)],'p_leafdark',20)
    def leaf(p,n,l,w,mt):
        n=V(n).normalized();a=n.orthogonal().normalized();a=Matrix.Rotation(r.uniform(0,6.283),3,n)@a;c=n.cross(a);p=V(p);k=n*l*r.uniform(.15,.5);t=p+a*l+k*.3
        b.face([p,p+a*l*.45+c*w-k*.0+n*l*.18,t],mt);b.face([p,t,p+a*l*.45-c*w+n*l*.18],mt)
    def dome_pt(tmin=0,grow=1):
        a=r.uniform(0,2*math.pi);s=math.sqrt(r.uniform(tmin**2,1));t=math.acos(min(1,s));x=.52*grow*s;return V((x*math.cos(a),x*math.sin(a),.89+hh*grow*math.sin(t))),V((s*math.cos(a),s*math.sin(a),.35+math.sin(t)))
    for i in range(1500):p,n=dome_pt(0,r.uniform(.86,1.05));leaf(p,n+V((r.gauss(0,.5),r.gauss(0,.5),r.gauss(0,.3))),r.uniform(.045,.075),r.uniform(.014,.022),r.choice(['p_leaf']*4+['p_leafdark','p_leaflight']) if color!='yellow' else r.choice(['p_leafdark','p_leafdark','p_leaf']))
    if color=='yellow':
        for i in range(520):
            a=r.uniform(0,2*math.pi);d=r.uniform(0,1);x=.50+.13*math.sin(d*2.2)+r.gauss(0,.02);z=.98-.30*d**1.4+r.gauss(0,.02);leaf((x*math.cos(a),x*math.sin(a),z),(math.cos(a),math.sin(a),r.uniform(.2,1)),r.uniform(.07,.11),r.uniform(.028,.045),r.choice(['p_leaflight']*5+['p_leaf']))
    def flower(p,n,s,mt,k=5):
        n=V(n).normalized();a=n.orthogonal().normalized();c=n.cross(a);o=r.uniform(0,6)
        for i in range(k):
            t=o+2*math.pi*i/k;d=a*math.cos(t)+c*math.sin(t);e=a*math.cos(t+.62)+c*math.sin(t+.62);f=a*math.cos(t-.62)+c*math.sin(t-.62);b.face([p,p+f*s*.62+n*s*.25,p+d*s+n*s*.42,p+e*s*.62+n*s*.25],mt)
    if color=='red':
        for i in range(210):     # salvia spikes: a red core with four tiers of florets
            p,n=dome_pt(0,.98);d=(n.normalized()*.35+V((r.gauss(0,.12),r.gauss(0,.12),1))).normalized();h=r.uniform(.055,.085);p=V(p);a=d.orthogonal().normalized();c=d.cross(a);R=[p+(a*math.cos(t)+c*math.sin(t))*.011 for t in(0,2.09,4.19)]
            for k in range(3):b.face([R[k],R[(k+1)%3],p+d*h],'p_flowerred')
            for k in range(4):flower(p+d*h*(.1+.23*k),d,.030-.0045*k,'p_flowerred',5)
        for i in range(120):
            a=r.uniform(0,6.283);q=r.uniform(0,1);x=.545-.05*q+r.gauss(0,.008);flower(V((x*math.cos(a),x*math.sin(a),.925+.06*q)),(math.cos(a),math.sin(a),.5+r.gauss(0,.3)),r.uniform(.018,.026),'p_flowerpink',5)
    if color=='purple':
        for i in range(60):
            p,n=dome_pt(0,1.0)
            for j in range(4):flower(V(p)+n*(.02*j),n+V((r.gauss(0,.2),r.gauss(0,.2),.4)),.075-.013*j,'p_flowerpurple' if i%4 else 'p_leaflight',7)
    return b.build()
# ---------------------------------------------------------------- bollard, chain, rail
def bollard():
    """tapered granite post with pyramid head, as beside the gate; chain eyes at z=.56 on +-x"""
    b=B('bollard');cbox(b,-.235,.235,-.235,.235,0,.13,G,.022,'b')
    L=[(.205,.13),(.150,.70),(.140,.715),(.0,.845)]
    for (r0,z0),(r1,z1) in zip(L,L[1:]):
        for i in range(4):
            A,C=sq(r0),sq(r1);j=(i+1)%4;q=[(*A[i],z0),(*A[j],z0),(*C[j],z1),(*C[i],z1)];gface(b,q if r1>1e-6 else q[:3],G)
    for s in(-1,1):pipe(b,[(s*.15,0,.56),(s*.185,0,.56)],.011,'iron',6);pipe(b,[V((s*.205,0,.56))+V((.024*math.cos(a),0,.024*math.sin(a))) for a in np.linspace(0,2*math.pi,11)[:-1]],.008,'iron',5,True)
    return b.build()
def chain(a,b_,sag=.16):
    """iron chain hanging between two points; the object sits at the origin, so a and b_ are positions in its frame"""
    b=B('chain');a,c=V(a),V(b_);D=(c-a).length;L=.105;n=60;P=[a.lerp(c,i/n)-V((0,0,sag*D/2.6*4*(i/n)*(1-i/n))) for i in range(n+1)];S=[0]
    for p,q in zip(P,P[1:]):S.append(S[-1]+(q-p).length)
    k=max(2,round(S[-1]/(L*.80)));at=lambda s:next((P[i].lerp(P[i+1],(s-S[i])/(S[i+1]-S[i])) for i in range(n) if s<=S[i+1]+1e-9),P[-1])
    for i in range(k):
        m0=at(S[-1]*i/k);m1=at(S[-1]*(i+1)/k);m=(m0+m1)/2;t=(m1-m0).normalized();side=t.cross(V((0,0,1))).normalized();w=side if i%2 else side.cross(t);h=L/2-.022
        pts=[m+t*(h+.024*math.cos(x))+w*.026*math.sin(x) for x in np.linspace(-math.pi/2,math.pi/2,5)]+[m-t*(h+.024*math.cos(x))-w*.026*math.sin(x) for x in np.linspace(-math.pi/2,math.pi/2,5)];pipe(b,pts,.0085,'iron',6,True)
    return b.build()
def rail(length=3.6):
    """white and blue road railing along x from 0 to length; posts on black rubber feet"""
    b=B('rail');n=max(1,round(length/3.6));w=length/n;m='p_railwhite'
    for i in range(n+1):
        x=i*w;Lv=[(.21,.17,0),(.21,.17,.025),(.085,.075,.115),(.07,.062,.125),(.07,.062,.19)]
        for (a0,c0,z0),(a1,c1,z1) in zip(Lv,Lv[1:]):
            A,C=[(x-a0,-c0),(x+a0,-c0),(x+a0,c0),(x-a0,c0)],[(x-a1,-c1),(x+a1,-c1),(x+a1,c1),(x-a1,c1)]
            for j in range(4):k=(j+1)%4;b.face([(*A[j],z0),(*A[k],z0),(*C[k],z1),(*C[j],z1)],'rubber')
        b.box(x-.07,x+.07,-.062,.062,.185,.19,'rubber','b');cbox(b,x-.045,x+.045,-.045,.045,.12,1.03,m,.006,'b')
        b.box(x-.052,x+.052,-.052,.052,1.025,1.045,m);b.lathe([(.050,1.045),(.050,1.058),(.044,1.075),(.028,1.088),(0,1.092)],'p_orange',14,x,0)
        for s in(-1,1):b.box(x-.015,x+.015,s*.046,s*.052,.78,.90,'p_orange')
    for i in range(n):
        x0,x1=i*w+.045,(i+1)*w-.045
        for z,h,d in((.845,.032,.024),(.30,.026,.022)):cbox(b,x0,x1,-d,d,z-h,z+h,m,.010,'ew')
        k=max(3,round((x1-x0)/.292));
        for j in range(k):
            x=x0+(j+.5)*(x1-x0)/k;b.box(x-.026,x+.026,-.013,.013,.32,.82,m,'tb')
            for s in(-1,1):b.box(x-.019,x+.019,s*.0128,s*.0155,.44,.73,'p_railblue')
        for x in(x0,x1):
            for z in(.845,.30):b.box(x-.02,x+.02,-.034,.034,z-.045,z+.045,m)
    return b.build()
# ---------------------------------------------------------------- bicycle
def bicycle(color='blue'):
    """city bike, front wheel towards -y, leaning slightly on its side stand"""
    f='p_paint_'+color if 'p_paint_'+color in PLAIN else color;b=B('bicycle');R=.328;b.push(Matrix.Rotation(math.radians(-5),4,'Y'))
    fw,rw=V((0,-.53,R)),V((0,.53,R));bbk=V((0,.10,.285));ht,hb=V((0,-.325,.80)),V((0,-.362,.645));st=V((0,.255,.755))
    for c in(fw,rw):
        pipe(b,ringpts(c,R-.017,30),.0175,'rubber',6,True);pipe(b,ringpts(c,R-.040,30),.0095,'p_chrome',4,True);disc(b,c-V((.045,0,0)),(1,0,0),.02,.09,'p_chrome',8)
        for i in range(20):
            a=2*math.pi*i/20;o=(.03 if i%2 else -.03);d=V((0,math.cos(a),math.sin(a)));e=V((0,math.cos(a+1.1*(1 if i%4<2 else -1)),math.sin(a+1.1*(1 if i%4<2 else -1))))
            pipe(b,[c+V((o,0,0))+e*.018,c+d*(R-.045)],.0014,'p_chrome',3,cap=False)
    t=lambda p,q,r,m=f,s=8,**k:pipe(b,[p,q],r,m,s,**k)
    pipe(b,[hb+V((0,.01,.02)),(0,-.20,.52),(0,-.06,.40),bbk],.0165,f,8);pipe(b,[ht-V((0,-.01,.06)),(0,-.17,.62),(0,-.02,.50),(0,.165,.475)],.0135,f,8)    # low step-through frame
    t(bbk,st,.0155);t(hb,ht+V((0,.004,.02)),.0185);t(st,st+V((0,.035,.115)),.0125,'p_chrome')
    for s in(-1,1):
        t(bbk+V((s*.02,0,0)),rw+V((s*.055,0,0)),.0095);t(st+V((s*.015,-.02,-.06)),rw+V((s*.055,0,0)),.008)
        pipe(b,[hb+V((s*.030,-.005,-.01)),hb+V((s*.050,-.022,-.10)),fw+V((s*.052,.02,.05)),fw+V((s*.052,0,0))],.0105,f,7)
    t(hb+V((-.045,-.005,-.012)),hb+V((.045,-.005,-.012)),.012)
    # mudguards
    for c,a0,a1 in((fw,-.15,2.55),(rw,.30,3.45)):
        P=[c+V((0,-math.cos(a) if c is fw else math.cos(a),math.sin(a)))*(R+.022) for a in np.linspace(*((.95,2.95) if c is fw else (-.05,2.85)),16)]
        for p,q in zip(P,P[1:]):
            for (x0,d0),(x1,d1) in(((-.028,-.014),(-.012,0)),((-.012,0),(.012,0)),((.012,0),(.028,-.014))):
                u=lambda p,d:p+(p-c).normalized()*d;e=[u(p,d0)+V((x0,0,0)),u(p,d1)+V((x1,0,0)),u(q,d1)+V((x1,0,0)),u(q,d0)+V((x0,0,0))]
                n=(e[1]-e[0]).cross(e[2]-e[0]);e=e if n.dot(p-c)>0 else e[::-1];b.face(e,f,None,True);b.face([v-(v-c).normalized()*.002 for v in e[::-1]],f,None,True)
        t(P[-3]+V((.024,0,-.01)),c+V((.055,0,0)),.003,'p_chrome',4);t(P[-3]+V((-.024,0,-.01)),c+V((-.055,0,0)),.003,'p_chrome',4)
    # stem, bars, grips, brakes, bell
    top=ht+V((0,.03,.16));t(ht,top,.012,'p_chrome')
    pipe(b,[top+V((-.285,.20,.045)),top+V((-.265,.10,.055)),top+V((-.20,.01,.05)),top+V((-.08,-.03,.01)),top+V((.08,-.03,.01)),top+V((.20,.01,.05)),top+V((.265,.10,.055)),top+V((.285,.20,.045))],.011,'p_chrome',8);t(top+V((0,.0,-.01)),top+V((0,-.03,.01)),.016,'p_chrome')
    for s in(-1,1):
        t(top+V((s*.268,.105,.055)),top+V((s*.286,.215,.044)),.0165,'rubber',9);pipe(b,[top+V((s*.235,.05,.045)),top+V((s*.275,.09,.022)),top+V((s*.292,.17,.018))],.005,'p_chrome',5)
        pipe(b,[top+V((s*.23,.04,.045)),top+V((s*.12,-.09,.04)),ht+V((s*.02,-.045,.0)),hb+V((0,-.03,0))],.003,'rubber',4)
    b.lathe([(.022,top.z+.066),(.026,top.z+.075),(.02,top.z+.09),(0,top.z+.096)],'p_chrome',10,.17,top.y)
    # saddle on springs
    s0=st+V((0,.035,.115));Y=[(-.135,.018,.0),(-.09,.024,.008),(-.02,.040,.006),(.05,.080,.010),(.10,.100,.022),(.135,.085,.026)];rg=[]
    for y,w,z in Y:rg.append([s0+V((w*math.cos(a),y,.045+z+.026*math.sin(a)*(1 if math.sin(a)>0 else 1.0))) for a in np.linspace(0,2*math.pi,11)[:-1]])
    for A,C in zip(rg,rg[1:]):
        for i in range(10):j=(i+1)%10;b.face([A[i],C[i],C[j],A[j]],'rubber',None,True)
    b.face(rg[0],'rubber');b.face(rg[-1][::-1],'rubber')
    for s in(-1,1):b.push(Matrix.Translation(s0+V((s*.05,.08,.005))));b.lathe([(.016,-.01),(.016,.05)],'p_chrome',8);b.pop()
    # crank, chain guard, pedals
    disc(b,bbk-V((.055,0,0)),(1,0,0),.014,.11,'p_chrome',8);disc(b,bbk+V((.040,0,0)),(1,0,0),.088,.004,'p_chrome',20)
    cg=[bbk+V((0,-.115,0)),bbk+V((0,-.08,.085)),bbk+V((0,0,.112)),rw+V((0,-.05,.062)),rw+V((0,.03,.045)),rw+V((0,.045,0)),rw+V((0,-.02,.012)),bbk+V((0,.05,.04)),bbk+V((0,-.03,.03))]
    b.fill([p+V((.062,0,0)) for p in cg][::-1],f);b.fill([p+V((.050,0,0)) for p in cg],f)
    for p,q in zip(cg,cg[1:]+cg[:1]):b.face([p+V((.050,0,0)),p+V((.062,0,0)),q+V((.062,0,0)),q+V((.050,0,0))],f)
    for s in(-1,1):
        d=V((0,-.115*s,.115*.6*s));p=bbk+V((s*.072,0,0));t(p,p+d,.009,'p_chrome',6);e=p+d+V((s*.012,0,0));b.box(min(e.x,e.x+s*.085),max(e.x,e.x+s*.085),e.y-.032,e.y+.032,e.z-.012,e.z+.012,'rubber')
    # rear carrier
    for s in(-1,1):pipe(b,[st+V((s*.02,.02,-.09)),(s*.055,.40,.71),(s*.055,.80,.71)],.005,'p_chrome',5);t(V((s*.055,.60,.71)),rw+V((s*.058,0,0)),.005,'p_chrome',5)
    for y in(.42,.55,.68,.80):t(V((-.055,y,.71)),V((.055,y,.71)),.004,'p_chrome',4)
    b.box(-.028,.028,.802,.814,.69,.735,'p_reflector')
    t(rw+V((-.06,-.03,-.01)),V((-.16,.49,.012)),.007,'p_chrome',6)
    # wire basket
    bc=V((0,-.555,.80));lv=[(.150,.095,.0),(.165,.108,.085),(.180,.122,.20)]
    for w,d,z in lv+[(.172,.115,.14)]:pipe(b,[bc+V(p) for p in((-w,-d,z),(w,-d,z),(w,d,z),(-w,d,z))],.0035 if z<.2 else .005,'p_black',4,True)
    for k in range(9):
        u=-1+2*k/8
        for s in(-1,1):t(bc+V((.150*u,s*.095,0)),bc+V((.180*u,s*.122,.20)),.0016,'p_black',3,cap=False)
        t(bc+V((.150*u,-.095,0)),bc+V((.150*u,.095,0)),.0016,'p_black',3,cap=False)
    for k in range(6):
        u=-1+2*k/5
        for s in(-1,1):t(bc+V((s*.150,.095*u,0)),bc+V((s*.180,.122*u,.20)),.0016,'p_black',3,cap=False)
    t(bc+V((0,.115,.17)),ht+V((0,-.02,.09)),.007,'p_black',5);t(bc+V((-.05,.09,0)),fw+V((-.056,0,0)),.004,'p_black',4);t(bc+V((.05,.09,0)),fw+V((.056,0,0)),.004,'p_black',4)
    b.pop();return b.build()
# ---------------------------------------------------------------- bench, bin, stone, sign
def bench():
    b=B('bench');L=1.62
    for x in(-L/2+.16,L/2-.16):
        for r in(0,):
            pipe(b,[(x,-.27,.0),(x,-.235,.14),(x,-.245,.30),(x,-.255,.405)],.020,'iron',8);pipe(b,[(x,.27,0),(x,.215,.16),(x,.185,.33),(x,.20,.43),(x,.265,.66),(x,.300,.84)],.020,'iron',8)
            pipe(b,[(x,-.255,.405),(x,-.10,.395),(x,.10,.385),(x,.20,.40)],.018,'iron',8);pipe(b,[(x,-.235,.14),(x,-.10,.235),(x,.06,.24),(x,.215,.16)],.013,'iron',6)
            pipe(b,[(x,-.255,.40),(x,-.30,.50),(x,-.285,.60),(x,-.20,.635),(x,-.02,.625),(x,.235,.60)],.018,'iron',8);pipe(b,[(x,-.10,.235),(x,-.13,.31),(x,-.06,.345),(x,-.02,.30),(x,-.06,.275)],.010,'iron',6)
            for y in(-.27,.27):b.box(x-.04,x+.04,y-.04,y+.04,0,.015,'iron')
    for i in range(5):y=-.235+i*.092;cbox(b,-L/2,L/2,y-.038,y+.038,.412-.004*i,.442-.004*i,'p_wood',.006)
    for i in range(4):
        z=.50+i*.092;y=.205+(z-.43)*.245;b.push(Matrix.Translation((0,y,z))@Matrix.Rotation(math.radians(-14),4,'X'));cbox(b,-L/2,L/2,-.040,-.012,-.038,.038,'p_wood',.006);b.pop()
        for x in(-L/2+.16,L/2-.16):b.push(Matrix.Translation((x,y-.042,z)));disc(b,(0,0,0),(0,-1,0),.009,.005,'steel',8);b.pop()
    return b.build()
def bin():
    """green litter bin with gilt lines (aud11)"""
    b=B('bin');m='p_bingreen';b.sweep(sq(.18),[(-.17,.0),(.0,.0),(.0,.055),(-.02,.06),(-.02,.075)],'p_black',True);w=.215;d=.17
    P=[(-w,-d),(w,-d),(w,d),(-w,d)];b.sweep(P,[(-.03,.07),(0,.075),(0,.70),(.012,.705),(.012,.735),(0,.74)],m,True)
    for y,rot in((-d,0),(d,180)):
        with b.at(0,0,0,rot):
            q=rect(-w+.03,w-.03,.11,.67);q2=rect(-w+.042,w-.042,.122,.658);b.xz(q,-d-.004,-d,'gold',[q2])
            op=arch(-.135,.135,.775,.84,10,.045);b.xz(rect(-w,w,.735,.93),-d,-d+.03,m,[op]);b.fill([(x,-d+.05,z) for x,z in rect(-w+.02,w-.02,.74,.92)],'p_black')
            b.xz(op,-d-.003,-d+.002,'gold',[[(x*.95,.775+(z-.775)*.93+.003) for x,z in op]])
    for s in(-1,1):
        q=[(s*w,-d,.735),(s*w,d,.735),(s*w,d,.93),(s*w,-d,.93)];b.face(q if s>0 else q[::-1],m)
    b.sweep(P,[(-.02,.925),(.018,.925),(.022,.935),(.022,.95),(.0,.965),(-.05,1.0),(-.10,1.02),(-.17,1.03)],m,True);b.box(-w+.16,w-.16,-.01,.01,1.02,1.032,m,'b')
    return b.build()
def heritage_stone(text=True):
    """protection stone in front of the First Teaching/Tsinghua Xuetang lawn (xt03)"""
    old_marble();_paint();b=B('heritage_stone');M=OLD
    b.sweep([(-.80,-.24),(.80,-.24),(.80,.24),(-.80,.24)],[(.06,0),(.06,.10),(.045,.115),(0,.30),(0,.36),(-.05,.37),(-.06,.375),(-.23,.375)],M,True)
    q=rect(-.74,.74,.37,1.70);h=rect(-.60,.60,.52,1.52);h2=rect(-.575,.575,.545,1.495);b.xz(q,-.17,.17,M,[h]);b.xz(h,-.145,.15,M)
    cbox(b,-.775,.775,-.20,.20,1.70,1.78,M,.012);b.box(-.575,.575,-.150,-.14,.545,1.495,'tablet','n')
    if text:inscription(b,'ins_heritage.png',-.575,.575,.545,1.495,-.150,.012)
    return b.build()
def signpost():
    """finger post with blank blue plates (no photo; plain campus type)"""
    b=B('signpost');b.lathe([(.13,0),(.13,.015),(.045,.02),(.038,.04),(.038,2.62),(.05,2.63),(.05,2.66),(.0,2.70)],'p_black',18)
    for i in range(4):a=math.pi/4+i*math.pi/2;b.cyl(.011,.015,.035,'steel',.10*math.cos(a),.10*math.sin(a),6)
    for z,rot,s in((2.42,8,1),(2.18,8,-1),(1.94,-38,1)):
        with b.at(0,0,0,rot):
            o=[(.05,z-.085),(.80,z-.085),(.89,z),(.80,z+.085),(.05,z+.085)];i=[(.062,z-.073),(.795,z-.073),(.873,z),(.795,z+.073),(.062,z+.073)];g=lambda L:L if s>0 else [(-x,q) for x,q in L[::-1]]
            b.xz(g(o),-.012,.012,'white');b.xz(g(i),-.0135,.0135,'p_signblue')
            for y in(z-.05,z+.05):b.lathe([(.040,y-.014),(.047,y-.014),(.047,y+.014),(.040,y+.014)],'steel',18)
            b.box(*sorted((s*.03,s*.12)),-.016,.016,z-.06,z+.06,'steel')
    return b.build()
def build():
    O=[];x=0
    def put(o,x,y,r=0):o.location=(x,y,0);o.rotation_euler.z=math.radians(r);O.append(o)
    put(sundial(),0,0);put(planter('red'),2.0,0);put(planter('yellow'),3.5,0);put(planter('purple'),5.0,0);put(library_lamp(),6.4,0);put(heritage_stone(),8.0,0)
    put(bollard(),0,-3);put(bollard(),2.6,-3);put(chain((.21,0,.55),(2.39,0,.55)),0,-3);put(bicycle('blue'),3.6,-3,-60);put(bicycle('red'),4.9,-3,-60);put(bench(),6.9,-3);put(bin(),8.5,-3)
    put(rail(7.2),0,-5)
    put(flagpole(),0,5);put(lamp_post(),3.4,5);put(twin_lamp(),5.2,5);put(banner_lamp('both'),7.2,5);put(signpost(),9.4,5)
    for o in O:print('PROP',o.name,len(o.data.polygons))
    return O
